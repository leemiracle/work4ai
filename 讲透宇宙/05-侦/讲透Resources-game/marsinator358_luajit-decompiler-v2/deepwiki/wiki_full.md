# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)
- [main.h](main.h)

</details>



This document provides an introduction to the LuaJIT Decompiler v2, a tool designed to convert LuaJIT bytecode back into readable Lua source code. This overview explains the purpose, architecture, and key components of the decompiler system. For more detailed information about the decompilation process, see [Decompilation Pipeline](#2).

## Purpose and Scope

LuaJIT Decompiler v2 is a replacement for older Python-based decompilers that addresses their limitations and bugs. The decompiler offers comprehensive support for:

- Converting LuaJIT bytecode files to human-readable Lua source code
- Full support for goto statements
- Handling stripped bytecode including recovery of local variables and upvalues
- Preserving code structure while optimizing for readability

Sources: [README.md:1-5](), [main.h:31]()

## System Architecture

The LuaJIT Decompiler v2 is structured around three core components that form a decompilation pipeline:

```mermaid
graph TD
    subgraph "Input/Output"
        User["User Input"]
        Output["Output Lua Files"]
    end
    
    subgraph "Core Components"
        Bytecode["Bytecode Parser"]
        AST["Abstract Syntax Tree"]
        LuaGen["Lua Code Generator"]
    end
    
    User -->|"Provides bytecode files"| Main["Main System"]
    Main -->|"Reads bytecode"| Bytecode
    Bytecode -->|"Supplies instruction data"| AST
    AST -->|"Provides code structure"| LuaGen
    LuaGen -->|"Writes"| Output
    
    Main -->|"Coordinates components"| Bytecode
    Main -->|"Manages pipeline"| AST
    Main -->|"Controls output"| LuaGen
```

**Diagram: High-Level Architecture of LuaJIT Decompiler v2**

Sources: [main.cpp:74-87](), [main.h:45-51]()

## Core Components

### 1. Main System

The main system handles user interface, file operations, and coordinates the decompilation pipeline:

- Processes command-line arguments
- Discovers files to decompile recursively
- Coordinates the bytecode parsing, AST construction, and Lua generation phases
- Manages error handling and reporting

```mermaid
classDiagram
    class "Main" {
        +arguments: struct
        +parse_arguments()
        +find_files_recursively()
        +decompile_files_recursively()
    }
    
    class "Arguments" {
        +showHelp: bool
        +silentAssertions: bool
        +forceOverwrite: bool
        +ignoreDebugInfo: bool
        +minimizeDiffs: bool
        +unrestrictedAscii: bool
        +inputPath: string
        +outputPath: string
        +extensionFilter: string
    }
    
    "Main" --> "Arguments" : uses
    "Main" --> "Bytecode" : creates
    "Main" --> "Ast" : creates
    "Main" --> "Lua" : creates
```

**Diagram: Main System and Argument Handling**

Sources: [main.cpp:17-27](), [main.cpp:65-120](), [main.cpp:225-373]()

### 2. Bytecode Parser

The bytecode parser reads and interprets LuaJIT bytecode files:

- Parses bytecode header information
- Extracts function prototypes from the bytecode
- Decodes instructions and constants
- Organizes the data into a structure usable by the AST builder

For detailed information on bytecode parsing, see [Bytecode System](#3).

Sources: [main.cpp:76-82]()

### 3. Abstract Syntax Tree (AST)

The AST component converts the low-level bytecode into a high-level code representation:

- Builds function representations
- Constructs statements and expressions
- Optimizes the structure through several passes:
  - Eliminating temporary slots (variables)
  - Eliminating redundant conditions
  - Building structured control flow (if statements, loops)

For more details on the AST system, see [Abstract Syntax Tree](#4).

Sources: [main.cpp:77-84](), [main.h:46]()

### 4. Lua Code Generator

The Lua generator converts the AST into readable Lua source code:

- Transforms AST nodes into Lua syntax
- Formats the code with proper indentation
- Handles special cases and language features
- Writes the final output to files

For detailed information about code generation, see [Lua Code Generation](#5).

Sources: [main.cpp:78-86](), [main.h:47]()

## Decompilation Pipeline

The complete decompilation process flows through several stages:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["Input Files"] --> Args["Parse Arguments"]
        Args --> Find["Find Files"]
    end
    
    subgraph "Decompilation Core"
        Find --> BC["Bytecode Parsing"]
        BC --> AST["AST Construction"]
        AST --> LuaGen["Lua Generation"]
    end
    
    subgraph "Output"
        LuaGen --> Write["Write .lua Files"]
    end
    
    BC --> |"1. Read Header"| BC1["Parse Header"]
    BC --> |"2. Extract Prototypes"| BC2["Parse Prototypes"]
    BC --> |"3. Process Instructions"| BC3["Decode Instructions"]
    
    AST --> |"1. Build Functions"| AST1["Function Building"]
    AST --> |"2. Process Instructions"| AST2["Instruction Processing"]
    AST --> |"3. Optimize Structure"| AST3["Structural Optimization"]
    
    LuaGen --> |"1. Format Code"| LuaGen1["Code Formatting"]
    LuaGen --> |"2. Generate Syntax"| LuaGen2["Syntax Generation"]
    LuaGen --> |"3. Ensure Readability"| LuaGen3["Readability Optimization"]
```

**Diagram: Decompilation Pipeline Flow**

Sources: [main.cpp:76-86](), [README.md:7-13]()

## Command-Line Interface

The decompiler provides a command-line interface with various options:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-h`, `-?` | `--help` | Show usage information |
| `-o` | `--output OUTPUT_PATH` | Override default output directory |
| `-e` | `--extension EXTENSION` | Only decompile files with specified extension |
| `-s` | `--silent_assertions` | Disable assertion error pop-ups and auto-skip failing files |
| `-f` | `--force_overwrite` | Always overwrite existing files |
| `-i` | `--ignore_debug_info` | Ignore bytecode debug info |
| `-m` | `--minimize_diffs` | Optimize output formatting to help minimize diffs |
| `-u` | `--unrestricted_ascii` | Disable default UTF-8 encoding and string restrictions |

For more detailed information about the command-line interface, see [Command Line Interface](#2.1).

Sources: [main.cpp:122-214](), [main.cpp:248-261]()

## Key Features

LuaJIT Decompiler v2 includes several notable features:

1. **Goto Statement Support** - Full support for decompiling goto statements, unlike previous tools
2. **Stripped Bytecode Handling** - Can recover information even from bytecode with debug information removed
3. **Local and Upvalue Recovery** - Reconstructs local variable names and upvalue references
4. **Recursive Directory Processing** - Can process entire directory structures
5. **Error Recovery** - Options for handling decompilation failures and continuing with other files
6. **Formatting Options** - Controls for output format, including diff-friendly options

Sources: [README.md:1-5](), [README.md:16-21](), [main.cpp:17-27]()

## Future Development

Areas planned for future development include:

- Bytecode big endian support
- Improved decompilation logic for conditional assignments

Sources: [README.md:17-21]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.h](ast/ast.h)
- [bytecode/bytecode.h](bytecode/bytecode.h)
- [lua/lua.h](lua/lua.h)
- [main.cpp](main.cpp)

</details>



The Decompilation Pipeline is the core process that transforms LuaJIT bytecode files into human-readable Lua source code. This document describes the end-to-end flow of the decompilation process, including how the three main components (Bytecode Parser, AST Builder, and Lua Code Generator) are orchestrated to achieve this transformation.

For details about the command-line interface that invokes this pipeline, see [Command Line Interface](#2.1).

## Pipeline Overview

```mermaid
flowchart TD
    Input["LuaJIT Bytecode File"] --> Main["decompile_files_recursively()"]
    Main --> B["Bytecode()"]
    B --> A["Ast()"]
    A --> L["Lua()"]
    L --> Output["Lua Source File (.lua)"]

    subgraph "Stage 1: Bytecode Parsing"
        B --> B1["read_header()"]
        B --> B2["read_prototypes()"]
    end

    subgraph "Stage 2: AST Construction"
        A --> A1["build_functions()"]
        A --> A2["build_instructions()"]
        A --> A3["eliminate_slots()"]
        A --> A4["eliminate_conditions()"]
        A --> A5["build_if_statements()"]
    end

    subgraph "Stage 3: Lua Generation"
        L --> L1["write_header()"]
        L --> L2["write_block()"]
        L --> L3["write_function_definition()"]
        L --> L4["write_expression()"]
    end
```

Sources: [main.cpp:66-120](), [bytecode/bytecode.h:18-19](), [ast/ast.h:33-34](), [lua/lua.h:7-8]()

## Pipeline Implementation

The decompilation pipeline is coordinated by the `decompile_files_recursively` function in main.cpp. This function processes each file found in the input directory structure:

```mermaid
sequenceDiagram
    participant Main as "decompile_files_recursively()"
    participant BC as "Bytecode"
    participant AST as "Ast"
    participant Lua as "Lua"
    participant FS as "File System"
    
    Main->>BC: "Create Bytecode object (input path)"
    Main->>AST: "Create Ast object (bytecode, options)"
    Main->>Lua: "Create Lua object (bytecode, ast, output path, options)"
    
    Main->>BC: "bytecode()"
    BC->>FS: "Read bytecode file"
    BC-->>Main: "Return with parsed bytecode data"
    
    Main->>AST: "ast()"
    AST->>BC: "Access bytecode data"
    AST-->>Main: "Return with constructed AST"
    
    Main->>Lua: "lua()"
    Lua->>AST: "Access AST data"
    Lua->>BC: "Access bytecode data"
    Lua->>FS: "Write Lua source file"
    Lua-->>Main: "Return with generated Lua code"
```

Sources: [main.cpp:75-88]()

### Pipeline Initialization Code

The core pipeline execution happens in the following code section:

```
Bytecode bytecode(arguments.inputPath + directory.path + directory.files[i]);
Ast ast(bytecode, arguments.ignoreDebugInfo, arguments.minimizeDiffs);
Lua lua(bytecode, ast, arguments.outputPath + directory.path + outputFile, 
        arguments.forceOverwrite, arguments.minimizeDiffs, arguments.unrestrictedAscii);

try {
    print("--------------------\nInput file: " + bytecode.filePath + "\nReading bytecode...");
    bytecode();
    print("Building ast...");
    ast();
    print("Writing lua source...");
    lua();
    print("Output file: " + lua.filePath);
} catch (const Error& error) {
    // Error handling code
}
```

Sources: [main.cpp:76-88]()

## Detailed Component Breakdown

### Stage 1: Bytecode Parsing (`Bytecode::operator()`)

The bytecode parsing stage is responsible for:

1. Opening the LuaJIT bytecode file
2. Reading and validating the header
3. Reading prototype information, which includes:
   - Functions
   - Instructions
   - Constants
   - Debug information (when available)

This stage transforms raw bytecode into structured data that can be processed by the AST builder.

Sources: [bytecode/bytecode.h:15-19]()

### Stage 2: AST Construction (`Ast::operator()`)

The AST construction stage performs the most complex part of decompilation:

1. Building function representations from prototypes
2. Constructing statements and expressions from instructions
3. Performing multiple optimization and transformation passes:
   - Eliminating temporary slots and variables
   - Converting condition codes to logical expressions
   - Building control flow structures (if statements, loops)
   - Reconstructing complex expressions

The AST stage is critical as it transforms the low-level, linear bytecode instructions into a hierarchical structure that resembles the original source code.

Sources: [ast/ast.h:30-34](), [ast/ast.h:47-64]()

### Stage 3: Lua Code Generation (`Lua::operator()`)

The Lua code generation stage:

1. Creates the output file
2. Traverses the AST to generate human-readable Lua code
3. Handles proper formatting with correct indentation
4. Writes the final source code to the output file

This stage transforms the abstract syntax tree into concrete Lua syntax.

Sources: [lua/lua.h:4-8](), [lua/lua.h:16-28]()

## Data Flow Through the Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        BytecodeFile["Bytecode File (.luac)"]
    end
    
    subgraph "Bytecode Parser"
        Header["Header"]
        Proto["Prototypes"]
        Instr["Instructions"]
        Const["Constants"]
        DebugInfo["Debug Info"]
    end
    
    subgraph "AST Builder"
        Functions["Functions"]
        Statements["Statements"]
        Expressions["Expressions"]
        ControlFlow["Control Flow"]
    end
    
    subgraph "Lua Generator"
        Format["Formatting"]
        Output["Output Code"]
    end
    
    subgraph "Result"
        LuaFile["Lua Source (.lua)"]
    end
    
    BytecodeFile --> Header & Proto & Instr & Const & DebugInfo
    Proto & Instr & Const & DebugInfo --> Functions & Statements & Expressions
    Functions & Statements & Expressions --> ControlFlow
    ControlFlow --> Format --> Output --> LuaFile
```

Sources: [main.cpp:76-88](), [bytecode/bytecode.h](), [ast/ast.h](), [lua/lua.h]()

## Pipeline Configuration Options

The pipeline's behavior can be modified with several options passed during object construction:

| Option | Description | Affects |
|--------|-------------|---------|
| `ignoreDebugInfo` | Ignores bytecode debug information | AST Builder |
| `minimizeDiffs` | Optimizes output formatting to help minimize diffs | AST Builder, Lua Generator |
| `forceOverwrite` | Always overwrites existing output files | Lua Generator |
| `unrestrictedAscii` | Disables default UTF-8 encoding and string restrictions | Lua Generator |

Sources: [main.cpp:76-78](), [ast/ast.h:30](), [lua/lua.h:4]()

## Error Handling

The pipeline implements a robust error handling mechanism through a try-catch block in the `decompile_files_recursively` function. When an error occurs:

1. The progress bar (if active) is erased
2. If running in silent mode, the error is logged and the file is skipped
3. If running in interactive mode, a message box displays with options to:
   - Cancel: Abort the entire decompilation process
   - Retry: Retry decompiling the current file
   - Continue: Skip the current file and continue with the next one

Error objects contain detailed information about the source, function, line number, and error message to help diagnose issues.

Sources: [main.cpp:88-109]()

## Pipeline Execution Flow

The complete flow of the decompilation pipeline for multiple files is:

1. Parse command-line arguments
2. Find files to decompile (recursively if needed)
3. For each file:
   - Create the Bytecode, Ast, and Lua objects
   - Execute the three-stage pipeline
   - Handle any errors that occur
4. Report statistics about the decompilation process

Sources: [main.cpp:66-120](), [main.cpp:225-373]()

## Related Components

- For details on the bytecode parsing system, see [Bytecode System](#3)
- For details on the AST construction and optimization, see [Abstract Syntax Tree](#4)
- For details on the Lua code generation system, see [Lua Code Generation](#5)
- For command-line options that affect the pipeline, see [Command Line Interface](#2.1)

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



This document provides detailed information about the command-line interface of the LuaJIT Decompiler v2. It covers the available command-line arguments, their functionality, and how to effectively use the decompiler from a terminal or command prompt. For information about the overall decompilation process, see [Decompilation Pipeline](#2).

## Overview

The LuaJIT Decompiler v2 can be operated either through a graphical drag-and-drop interface or via command-line arguments. Command-line operation provides additional flexibility, allowing for batch processing and customization of the decompilation process.

```mermaid
flowchart TD
    A["User"] --> B["Command Line\nInterface"]
    B --> C["parse_arguments()"]
    C --> D["Arguments Structure"]
    B --> E["Decompilation\nPipeline"]
    E --> F["find_files_recursively()"]
    E --> G["decompile_files_recursively()"]
    
    subgraph "Command Parsing Flow"
        C
        D
    end
    
    subgraph "Execution Flow"
        F
        G
    end
```

Sources: [main.cpp:122-214](), [main.cpp:225-373]()

## Basic Usage

The basic syntax for using the decompiler via command line is:

```
luajit-decompiler-v2.exe INPUT_PATH [options]
```

Where `INPUT_PATH` can be either:
- A path to a specific LuaJIT bytecode file
- A directory containing LuaJIT bytecode files (including subdirectories)

```mermaid
graph TD
    A["Command Line Entry"] --> B{"Is INPUT_PATH\na directory?"}
    B -->|"Yes"| C["Process all files\nin directory"]
    B -->|"No"| D["Process single file"]
    C --> E["find_files_recursively()"]
    D --> F["decompile_files_recursively()"]
    E --> F
    F --> G["Final output in\noutput directory"]
```

Sources: [main.cpp:325-356](), [main.cpp:46-64](), [main.cpp:66-120]()

## Command-line Arguments

The decompiler supports the following command-line options:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-h`, `-?` | `--help` | Show usage help message |
| `-o PATH` | `--output PATH` | Specify custom output directory |
| `-e EXT` | `--extension EXT` | Only decompile files with specified extension |
| `-s` | `--silent_assertions` | Disable error pop-ups and auto-skip failing files |
| `-f` | `--force_overwrite` | Always overwrite existing output files |
| `-i` | `--ignore_debug_info` | Ignore bytecode debug information |
| `-m` | `--minimize_diffs` | Optimize output formatting to minimize diffs |
| `-u` | `--unrestricted_ascii` | Disable default UTF-8 encoding restrictions |

Sources: [main.cpp:248-261](), [main.cpp:17-27]()

### Argument Handling

The command-line interface processes arguments through the `parse_arguments` function, which populates an arguments structure used throughout the program.

```mermaid
classDiagram
    class "arguments struct" {
        bool showHelp
        bool silentAssertions
        bool forceOverwrite
        bool ignoreDebugInfo
        bool minimizeDiffs
        bool unrestrictedAscii
        string inputPath
        string outputPath
        string extensionFilter
    }
    
    class "parse_arguments()" {
        +Processes command line args
        +Sets values in arguments struct
        +Returns invalid arg or nullptr
    }
    
    "parse_arguments()" --> "arguments struct" : Populates
```

Sources: [main.cpp:17-27](), [main.cpp:122-214]()

## Detailed Options Description

### Help Option (-h, -?, --help)

Displays usage information and available options.

```
-h, -?, --help
```

When specified, the program will print the help message and exit without performing any decompilation.

Sources: [main.cpp:185-187](), [main.cpp:153-155](), [main.cpp:247-263]()

### Output Directory (-o, --output)

Specifies a custom directory where decompiled Lua files will be saved.

```
-o OUTPUT_PATH, --output OUTPUT_PATH
```

If not specified, the decompiler creates an `output` folder in the same directory as the executable and places all decompiled files there, preserving the original directory structure.

Sources: [main.cpp:195-199](), [main.cpp:162-167](), [main.cpp:290-318]()

### Extension Filter (-e, --extension)

Filters input files by extension, only processing files with the specified extension.

```
-e EXTENSION, --extension EXTENSION
```

If provided, the decompiler will only process files with the specified extension. The extension is case-insensitive and will be automatically prefixed with a dot (`.`) if not provided.

Sources: [main.cpp:177-181](), [main.cpp:144-149](), [main.cpp:320-323]()

### Silent Assertions (-s, --silent_assertions)

Disables error pop-up windows and automatically skips files that fail to decompile.

```
-s, --silent_assertions
```

By default, the decompiler shows a dialog box when errors occur, allowing the user to retry, skip, or abort. With this option, errors are only logged to the console and failing files are automatically skipped.

Sources: [main.cpp:200-202](), [main.cpp:168-170](), [main.cpp:91-108]()

### Force Overwrite (-f, --force_overwrite)

Forces the decompiler to overwrite existing output files.

```
-f, --force_overwrite
```

Without this option, the decompiler may prompt or skip files if they already exist in the output directory.

Sources: [main.cpp:182-184](), [main.cpp:150-152](), [main.cpp:78]()

### Ignore Debug Info (-i, --ignore_debug_info)

Instructs the decompiler to ignore debug information in the bytecode.

```
-i, --ignore_debug_info
```

When enabled, the decompiler will not use any debug information present in the bytecode (such as variable names or line numbers), which can be useful for stripped bytecode or when debug info is inaccurate.

Sources: [main.cpp:189-191](), [main.cpp:156-158](), [main.cpp:77]()

### Minimize Diffs (-m, --minimize_diffs)

Optimizes output formatting to help minimize differences when comparing decompiled code with original source.

```
-m, --minimize_diffs
```

This option affects how the output Lua code is formatted and can be useful when comparing decompiled code against original source code or between different decompilations.

Sources: [main.cpp:192-194](), [main.cpp:159-161](), [main.cpp:77-78]()

### Unrestricted ASCII (-u, --unrestricted_ascii)

Disables default UTF-8 encoding and string restrictions.

```
-u, --unrestricted_ascii
```

By default, the decompiler applies certain restrictions to ensure well-formed output. This option disables those restrictions.

Sources: [main.cpp:203-205](), [main.cpp:171-173](), [main.cpp:78]()

## Input Processing Behavior

The decompiler processes input paths differently depending on whether they point to a file or directory:

1. **Single File**: When a single file is provided, it's decompiled directly
2. **Directory**: When a directory is provided, the decompiler:
   - Recursively searches for all files (or files matching the extension filter)
   - Preserves the directory structure in the output
   - Processes each file individually

```mermaid
flowchart TD
    A["main()\nEntry Point"] --> B["parse_arguments()"]
    B --> C{"path type?"}
    C -->|"File"| D["Setup single file\ndecompilation"]
    C -->|"Directory"| E["find_files_recursively()"]
    E --> F["Build directory\nstructure"]
    D --> G["decompile_files_recursively()"]
    F --> G
    G --> H["For each file:"]
    H --> I["Bytecode(path)"]
    I --> J["Ast(bytecode)"]
    J --> K["Lua(bytecode, ast, outputPath)"]
    K --> L["Write .lua file"]
```

Sources: [main.cpp:325-356](), [main.cpp:46-64](), [main.cpp:66-120](), [main.cpp:76-87]()

## Examples

### Basic Usage

Decompile a single bytecode file:
```
luajit-decompiler-v2.exe path/to/bytecode.luac
```

Decompile all bytecode files in a directory:
```
luajit-decompiler-v2.exe path/to/directory
```

### Using Options

Decompile only files with `.luajit` extension:
```
luajit-decompiler-v2.exe path/to/directory -e .luajit
```

Save output to a custom directory:
```
luajit-decompiler-v2.exe path/to/bytecode.luac -o path/to/output
```

Ignore debug information and force overwrite:
```
luajit-decompiler-v2.exe path/to/bytecode.luac -i -f
```

Silent mode for batch processing:
```
luajit-decompiler-v2.exe path/to/directory -s
```

Sources: [main.cpp:225-373](), [README.md:7-15]()

## Error Handling

By default, when an error occurs during decompilation, the program shows a dialog box with options to:
- Cancel: Abort the entire process
- Try Again: Retry decompiling the current file
- Continue: Skip the current file and continue with the next one

With the `-s` (silent assertions) option, these dialog boxes are suppressed, and failing files are automatically skipped.

Sources: [main.cpp:88-112]()

---

# Page: Bytecode System

# Bytecode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode.cpp](bytecode/bytecode.cpp)
- [bytecode/bytecode.h](bytecode/bytecode.h)
- [bytecode/constants.h](bytecode/constants.h)

</details>



## Purpose and Scope

The Bytecode System is the foundational component of the LuaJIT Decompiler v2, responsible for reading and parsing LuaJIT bytecode files. This system extracts the bytecode structure, instructions, constants, and metadata needed for decompilation. The parsed data serves as input for the [Abstract Syntax Tree](#4) system, which transforms it into a higher-level representation.

For details about specific components, see [Bytecode Prototypes](#3.1) and [Bytecode Instructions](#3.2).

## LuaJIT Bytecode Structure

LuaJIT bytecode follows a specific format that must be parsed systematically for successful decompilation.

### File Format Overview

```mermaid
graph TD
    BFile["Bytecode File"] --> Header["Header Section"]
    Header --> Prototypes["Prototypes Section"]
    Prototypes --> MainProto["Main Prototype"]
    MainProto --> ChildProto1["Child Prototype 1"]
    MainProto --> ChildProto2["Child Prototype 2"]
    MainProto --> ChildProtoN["Child Prototype N"]
```

Sources: [bytecode/bytecode.cpp:25-40](), [bytecode/bytecode.cpp:42-59]()

### Header Format

The bytecode header contains vital validation and configuration information:

| Field | Type | Description | Code Reference |
|-------|------|-------------|----------------|
| Magic Bytes | 3 bytes | `\x1B`, `L`, `J` | [bytecode/constants.h:1]() |
| Version | 1 byte | 1 or 2 | [bytecode/constants.h:2-3]() |
| Flags | 1 byte | Bit flags for properties | [bytecode/constants.h:4-7]() |
| Chunk name | string | Name of the chunk (if not stripped) | [bytecode/bytecode.h:25]() |

Sources: [bytecode/constants.h:1-7](), [bytecode/bytecode.h:22-26]()

The header flags include:

| Flag | Value | Description |
|------|-------|-------------|
| BC_F_BE | 0x01 | Big endian byte order |
| BC_F_STRIP | 0x02 | Debug information is stripped |
| BC_F_FFI | 0x04 | Contains FFI information |
| BC_F_FR2 | 0x08 | Uses FR2 (only for version 2) |

Sources: [bytecode/constants.h:4-7]()

## Bytecode Parsing Process

The bytecode parsing process follows a systematic approach:

```mermaid
flowchart TD
    Start["Bytecode::operator()"] --> OpenFile["open_file()"]
    OpenFile --> ReadHeader["read_header()"]
    ReadHeader --> CalcSize["Calculate prototypesTotalSize"]
    CalcSize --> ReadProto["read_prototypes()"]
    ReadProto --> CloseFile["close_file()"]
    CloseFile --> CleanBuffer["Clear fileBuffer"]
    CleanBuffer --> End["Parsing Complete"]
    
    subgraph "read_prototypes()"
        RP1["Initialize unlinkedPrototypes"] --> RP2["Loop while buffer_next_block()"]
        RP2 --> RP3["Create new Prototype"]
        RP3 --> RP4["Process prototype"]
        RP4 --> RP5["Update progress bar"]
        RP5 --> RP2
        RP2 -- "When done" --> RP6["Set main prototype"]
        RP6 --> RP7["Validate main prototype"]
    end
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/bytecode.cpp:42-59]()

The parsing process is orchestrated by the `Bytecode::operator()` method, which:

1. Displays a progress bar
2. Opens the bytecode file
3. Reads and validates the header
4. Calculates the total size of prototypes
5. Reads all function prototypes from the file
6. Closes the file and cleans up resources
7. Updates the progress bar

During prototype reading, each prototype is read as a block of data, parsed, and linked to its parent prototype if applicable.

## Key Components

### Bytecode Class

The `Bytecode` class is the central component of the Bytecode System:

```mermaid
classDiagram
    class Bytecode {
        +string filePath
        +struct header
        +Prototype* main
        +uint64_t prototypesTotalSize
        +vector~Prototype*~ prototypes
        +Bytecode(string filePath)
        +~Bytecode()
        +operator()()
        -read_header()
        -read_prototypes()
        -open_file()
        -close_file()
        -read_file(uint32_t byteCount)
        -read_uleb128()
        -buffer_next_block()
    }
```

Sources: [bytecode/bytecode.h:1-49](), [bytecode/bytecode.cpp:3-112]()

### Constant Types

The system handles various constant types found in LuaJIT bytecode:

```mermaid
classDiagram
    class Constant {
        +BC_KGC type
        +Prototype* prototype
        +vector~TableConstant~ array
        +vector~TableNode~ table
        +uint64_t cdata
        +string string
    }
    
    class NumberConstant {
        +BC_KNUM type
        +union integerOrNumber
    }
    
    class TableConstant {
        +BC_KTAB type
        +union integerOrNumber
        +string string
    }
    
    class TableNode {
        +TableConstant key
        +TableConstant value
    }
    
    Constant o-- TableNode
    TableNode o-- TableConstant
```

Sources: [bytecode/constants.h:14-69]()

Constants can be of the following types:

| Constant Type | Enum | Description |
|---------------|------|-------------|
| Primitive | BC_KTAB_NIL, BC_KTAB_FALSE, BC_KTAB_TRUE | Basic Lua values |
| Integer | BC_KTAB_INT | Integer value |
| Number | BC_KTAB_NUM | Floating-point value |
| String | BC_KTAB_STR | String value |
| Child Prototype | BC_KGC_CHILD | Nested function |
| Table | BC_KGC_TAB | Lua table |
| C data | BC_KGC_I64, BC_KGC_U64, BC_KGC_COMPLEX | C data types |

Sources: [bytecode/constants.h:14-46]()

### Variable Information

If debug information is available (not stripped), the bytecode contains details about local variables:

```mermaid
classDiagram
    class VariableInfo {
        +BC_VAR type
        +string name
        +bool isParameter
        +uint32_t scopeBegin
        +uint32_t scopeEnd
    }
```

Sources: [bytecode/constants.h:71-88]()

Variable types include:

| Variable Type | Description |
|---------------|-------------|
| BC_VAR_STR | Standard local variable |
| BC_VAR_FOR_IDX | For loop index |
| BC_VAR_FOR_STOP | For loop limit |
| BC_VAR_FOR_STEP | For loop step |
| BC_VAR_FOR_GEN | Generic for loop generator |
| BC_VAR_FOR_STATE | Generic for loop state |
| BC_VAR_FOR_CTL | Generic for loop control |

Sources: [bytecode/constants.h:71-80]()

## File Reading Utilities

The Bytecode System includes several utility methods for reading data from bytecode files:

```mermaid
flowchart TD
    OpenFile["open_file()"] --> Validate["Validate file handle"]
    Validate --> GetSize["Get file size"]
    GetSize --> ValidateSize["Validate minimum size"]
    
    ReadFile["read_file(byteCount)"] --> CheckSpace["Check bytesUnread"]
    CheckSpace --> AllocBuffer["Resize fileBuffer"]
    AllocBuffer --> ActualRead["ReadFile API call"]
    ActualRead --> UpdateUnread["Update bytesUnread"]
    
    ReadULEB["read_uleb128()"] --> ReadOneByte["Read one byte"]
    ReadOneByte --> CheckMSB["Check if MSB set"]
    CheckMSB -- "MSB set" --> ContinueReading["Continue reading bytes"]
    CheckMSB -- "MSB not set" --> ReturnValue["Return value"]
    ContinueReading --> ReturnValue
    
    BufferBlock["buffer_next_block()"] --> ReadSize["Read block size"]
    ReadSize -- "Size > 0" --> ReadBlock["Read block"]
    ReadSize -- "Size = 0" --> ValidateEnd["Validate end of file"]
    ReadBlock --> ReturnTrue["Return true"]
    ValidateEnd --> ReturnFalse["Return false"]
```

Sources: [bytecode/bytecode.cpp:61-112]()

These utilities handle:
- Opening and validating the bytecode file
- Reading specified byte counts from the file
- Parsing ULEB128 (Unsigned Little Endian Base 128) encoded values
- Buffering blocks of data for processing

## Integration with Decompilation Pipeline

The Bytecode System sits at the beginning of the decompilation pipeline and provides the foundation for subsequent stages:

```mermaid
flowchart LR
    BytecodeFile["LuaJIT Bytecode File"] --> BytecodeSystem["Bytecode System"]
    
    subgraph "Bytecode System"
        direction TB
        Parser["Bytecode::operator()"] --> ReadHeader["read_header()"]
        ReadHeader --> ReadProto["read_prototypes()"]
        ReadProto --> Validate["Validate structures"]
    end
    
    BytecodeSystem --> PrototypeData["Prototype Data"]
    PrototypeData --> Instructions["Instructions"]
    PrototypeData --> Constants["Constants"]
    PrototypeData --> DebugInfo["Debug Info"]
    
    Instructions --> ASTSystem["AST System"]
    Constants --> ASTSystem
    DebugInfo --> ASTSystem
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/bytecode.cpp:42-59]()

This diagram shows how the Bytecode System extracts structured data from the raw bytecode file and prepares it for the AST Construction stage, which is the next step in the decompilation pipeline.

## Error Handling

The Bytecode System employs assertion-based error handling to ensure valid bytecode processing:

| Assertion Check | Purpose | Code Reference |
|-----------------|---------|----------------|
| Magic bytes validation | Verify file is LuaJIT bytecode | [bytecode/bytecode.cpp:27-30]() |
| Version validation | Ensure supported version (1 or 2) | [bytecode/bytecode.cpp:32]() |
| Flags validation | Check for valid flag combinations | [bytecode/bytecode.cpp:34]() |
| Big endian check | Currently not supported | [bytecode/bytecode.cpp:35]() |
| Prototype size | Ensure prototype meets minimum size | [bytecode/bytecode.cpp:46]() |
| Main prototype link | Ensure main prototype is properly linked | [bytecode/bytecode.cpp:52]() |
| Main prototype validation | Verify main prototype has expected properties | [bytecode/bytecode.cpp:54-57]() |
| File size validation | Ensure minimum file size | [bytecode/bytecode.cpp:66]() |
| Read boundary check | Prevent reading beyond file end | [bytecode/bytecode.cpp:77]() |
| Read success | Verify file read operation succeeded | [bytecode/bytecode.cpp:80]() |
| File end check | Verify all data was read | [bytecode/bytecode.cpp:106]() |

Sources: [bytecode/bytecode.cpp:27-106]()

These assertions provide early detection of invalid bytecode files or unsupported formats, preventing decompilation of files that cannot be properly processed.

---

# Page: Bytecode Prototypes

# Bytecode Prototypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/constants.h](bytecode/constants.h)
- [bytecode/prototype.cpp](bytecode/prototype.cpp)
- [bytecode/prototype.h](bytecode/prototype.h)

</details>



## Purpose and Scope

This document explains how LuaJIT function prototypes are parsed and represented within the LuaJIT Decompiler v2. Bytecode prototypes are the fundamental building blocks that encapsulate compiled Lua functions, containing instructions, constants, variable information, and other metadata essential for the decompilation process. 

For information about bytecode instructions specifically, see [Bytecode Instructions](#3.2).

## Prototype Structure Overview

The `Prototype` class encapsulates a single function prototype from LuaJIT bytecode. Each prototype contains complete information needed to reconstruct a function during decompilation.

```mermaid
classDiagram
    class "Prototype" {
        +header: struct
        +instructions: vector<Instruction>
        +upvalues: vector<uint16_t>
        +constants: vector<Constant>
        +numberConstants: vector<NumberConstant>
        +lineMap: vector<uint32_t>
        +upvalueNames: vector<string>
        +variableInfos: vector<VariableInfo>
        +prototypeSize: uint32_t
        +operator()
        -read_header()
        -read_instructions()
        -read_upvalues()
        -read_constants()
        -read_number_constants()
        -read_debug_info()
    }
```

Sources: [bytecode/prototype.h:1-41]()

## Parsing Process

The prototype parsing process follows a sequential approach to extract all required data from the bytecode buffer. Each prototype is initialized with a reference to its parent `Bytecode` instance and incrementally reads its components.

```mermaid
flowchart TD
    subgraph "Prototype Parsing Flow"
        Start["Prototype()"] --> Read["operator()"]
        Read --> H["read_header()"]
        H --> I["read_instructions()"]
        I --> UV["read_upvalues()"]
        UV --> KC["read_constants()"]
        KC --> KN["read_number_constants()"]
        KN --> DI["read_debug_info()"]
        DI --> End["Add to unlinkedPrototypes"]
    end
```

Sources: [bytecode/prototype.cpp:3-14]()

The main parsing function `operator()` coordinates this process and ensures all components are properly read from the bytecode buffer.

### Header Information

The prototype header contains flags and key metadata about the function:

```
- flags: Indicates properties like CHILD, VARARG, FFI
- parameters: Number of parameters the function accepts
- framesize: Size of the function's activation frame
- hasDebugInfo: Indicates if debug information is available
- firstLine: First line number in the source file
- lineCount: Number of lines in the source
```

Sources: [bytecode/prototype.cpp:16-30](), [bytecode/prototype.h:8-15]()

### Reading Instructions

Instructions are the actual executable operations in the function. Each instruction consists of:
- An operation type (opcode)
- Operands (A, and either B+C for ABC format, or D for AD format)

The decompiler reads each instruction sequentially, validating its type and format before storing it.

Sources: [bytecode/prototype.cpp:32-70]()

### Upvalues

Upvalues represent references to variables from outer scopes. Each upvalue has:
- A 16-bit identifier
- Flags indicating whether it's mutable and if it's local

Sources: [bytecode/prototype.cpp:72-77](), [bytecode/constants.h:11-12]()

### Constants

Constants include various data types: strings, numbers, tables, and child function prototypes. The parsing process handles each constant based on its type.

```mermaid
classDiagram
    class "Constant" {
        +BC_KGC type
        +const Prototype* prototype
        +vector<TableConstant> array
        +vector<TableNode> table
        +uint64_t cdata
        +string string
    }
    
    class "TableConstant" {
        +BC_KTAB type
        +uint32_t integer
        +uint64_t number
        +string string
    }
    
    class "TableNode" {
        +TableConstant key
        +TableConstant value
    }
    
    class "NumberConstant" {
        +BC_KNUM type
        +uint32_t integer
        +uint64_t number
    }
    
    Constant "1" *-- "many" TableConstant: contains
    Constant "1" *-- "many" TableNode: contains
    TableNode "1" *-- "2" TableConstant: key/value
```

Sources: [bytecode/constants.h:14-69](), [bytecode/prototype.cpp:79-146]()

### Debug Information

When available, debug information includes:
- Line mapping for instructions
- Upvalue names
- Variable information (parameters, locals, loop variables)

The variable information is particularly important for reconstructing named local variables in the decompiled code.

Sources: [bytecode/prototype.cpp:141-197](), [bytecode/constants.h:71-88]()

## Prototype Hierarchy and Child Linking

Prototypes can contain child prototypes (nested functions), which are linked through the constants table.

```mermaid
graph TD
    subgraph "Prototype Hierarchy"
        MainProto["Main Prototype"] --> ChildProto1["Child Prototype 1"]
        MainProto --> ChildProto2["Child Prototype 2"]
        ChildProto1 --> NestedProto["Nested Prototype"]
    end
    
    subgraph "Linking Process"
        Parsing["Parse Child Prototype"] --> Unlinked["Add to unlinkedPrototypes"]
        Unlinked --> Parent["Parent reads constants"]
        Parent --> Link["Link child via BC_KGC_CHILD"]
    end
```

During parsing, child prototypes are first added to an `unlinkedPrototypes` vector. When a parent prototype encounters a `BC_KGC_CHILD` constant, it takes the most recently parsed child prototype from the vector and links it.

Sources: [bytecode/prototype.cpp:79-91]()

## Utility Functions for Reading Bytecode

The prototype parser includes several utility functions to read data from the bytecode buffer:

- `get_next_byte()`: Reads a single byte from the buffer
- `get_uleb128()`: Reads a ULEB128-encoded integer (variable length)
- `get_uleb128_33()`: Reads a special variant of ULEB128 encoding
- `get_string()`: Reads a null-terminated string
- `get_table_constant()`: Reads a constant for table keys/values

These functions handle the low-level details of extracting correctly formatted data from the byte stream.

Sources: [bytecode/prototype.cpp:199-280]()

## Complete Prototype Data Structure

The following table summarizes the main components of a bytecode prototype:

| Component | Description | Source Reference |
|-----------|-------------|------------------|
| Header | Contains flags, parameter count, frame size | [prototype.h:8-15]() |
| Instructions | Vector of bytecode instructions | [prototype.h:17]() |
| Upvalues | External variable references | [prototype.h:18]() |
| Constants | Global constants (strings, child prototypes, tables) | [prototype.h:19]() |
| Number Constants | Integer and floating-point constants | [prototype.h:20]() |
| Line Map | Maps instructions to source code lines | [prototype.h:21]() |
| Upvalue Names | Names of referenced upvalues | [prototype.h:22]() |
| Variable Info | Information about local variables | [prototype.h:23]() |

Sources: [bytecode/prototype.h:1-41]()

## Function Prototype Flags

The prototype header includes flags that indicate special properties of the function:

- `BC_PROTO_CHILD` (0x01): Function is a child function 
- `BC_PROTO_VARARG` (0x02): Function accepts variable arguments
- `BC_PROTO_FFI` (0x04): Function uses FFI (Foreign Function Interface)

These flags help the decompiler correctly reconstruct function signatures and behavior.

Sources: [bytecode/constants.h:8-10]()

## Role in the Decompilation Pipeline

Within the overall decompilation process, prototypes serve as the intermediate representation of functions between raw bytecode and AST construction. The prototype parsing stage:

1. Extracts all function information from bytecode
2. Builds a hierarchical representation of nested functions
3. Preserves relationships between functions (parent-child)
4. Provides the necessary data for AST construction

This structured representation forms the foundation for reconstructing the high-level Lua code.

Sources: [bytecode/prototype.cpp:1-281]()

---

# Page: Bytecode Instructions

# Bytecode Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode.cpp](bytecode/bytecode.cpp)
- [bytecode/instructions.h](bytecode/instructions.h)

</details>



This document details the bytecode instruction format, types, and processing in the LuaJIT Decompiler v2. It explains how LuaJIT bytecode instructions are represented and processed during the decompilation process. For information about bytecode prototypes (functions), see [Bytecode Prototypes](#3.1).

## 1. Instruction Format

LuaJIT uses a compact, fixed-size instruction format optimized for efficient VM execution. Each instruction is 32 bits (4 bytes) with specific bit fields for operation type and operands.

### Instruction Structure

```mermaid
flowchart LR
    subgraph "LuaJIT Instruction Format (32 bits)"
        A["Opcode (8 bits)"] --> B["A field (8 bits)"]
        B --> CD["CD field (16 bits)<br>Split into B(8) and C(8) for ABC format<br>or used as D(16) for AD format"]
    end
```

Sources: [bytecode/instructions.h:104-110]()

The instruction structure is represented in the codebase as:

```mermaid
classDiagram
    class "Bytecode::Instruction" {
        +BC_OP type
        +uint8_t a
        +uint8_t b
        +uint8_t c
        +uint16_t d
    }
```

Sources: [bytecode/instructions.h:104-110]()

### Instruction Formats

LuaJIT bytecode uses two main instruction formats:

1. **ABC Format**: Uses all three 8-bit fields (A, B, C)
2. **AD Format**: Uses A field (8 bits) and D field (16 bits)

The format used depends on the instruction type:

```mermaid
flowchart TD
    I["Instruction"] --> F{"Format?"}
    F -->|"ABC Format"| ABC["A(8 bits), B(8 bits), C(8 bits)<br>Used for operations with multiple operands<br>Example: ADDVV (add two variables)"]
    F -->|"AD Format"| AD["A(8 bits), D(16 bits)<br>Used for operations with constants or jumps<br>Example: JMP (jump to target)"]
```

Sources: [bytecode/instructions.h:116-152]()

## 2. Instruction Types

LuaJIT has a comprehensive set of bytecode instructions that implement various operations. The decompiler recognizes and processes these instructions to reconstruct higher-level Lua code.

### Instruction Categories

The instructions can be categorized by function:

1. **Comparison and Conditional Jump Instructions**: Test conditions and branch accordingly
   - `ISLT`, `ISGE`, `ISLE`, `ISGT`, `ISEQV`, `ISNEV`, etc.

2. **Basic Operations**: Perform arithmetic and other basic operations
   - `MOV`, `NOT`, `UNM`, `LEN`, etc.

3. **Arithmetic Operations**: Perform calculations on variables and constants
   - `ADDVV`, `SUBVV`, `MULVV`, `DIVVV`, `MODVV`, `POW`, etc.

4. **Table Operations**: Manipulate Lua tables
   - `TNEW`, `TDUP`, `TGETV`, `TGETS`, `TSETV`, etc.

5. **Function Call Instructions**: Manage function calls and returns
   - `CALL`, `CALLM`, `RET`, `RETM`, etc.

6. **Loop Instructions**: Implement various loop constructs
   - `FORI`, `FORL`, `ITERC`, `ITERL`, `LOOP`, etc.

7. **Jump Instructions**: Control flow
   - `JMP`

8. **Constant Loading**: Load constants into registers
   - `KSTR`, `KNUM`, `KPRI`, etc.

9. **Upvalue Operations**: Access closure variables
   - `UGET`, `USETV`, etc.

Sources: [bytecode/instructions.h:3-102]()

### Complete Instruction Set

The decompiler supports over 100 instructions defined in the `BC_OP` enum. Here's a truncated representation of the instruction set:

| Instruction | Description |
|-------------|-------------|
| `ISLT`      | if A\<VAR\> < D\<VAR\> then JMP |
| `ISGE`      | if not (A\<VAR\> < D\<VAR\>) then JMP |
| `MOV`       | A\<DST\> = D\<VAR\> |
| `NOT`       | A\<DST\> = not D\<VAR\> |
| `ADDVV`     | A\<DST\> = B\<VAR\> + C\<VAR\> |
| `SUBVV`     | A\<DST\> = B\<VAR\> - C\<VAR\> |
| `KSTR`      | A\<DST\> = D\<STR\> |
| `TNEW`      | A\<DST\> = {} |
| `TGETV`     | A\<DST\> = B\<VAR\>[C\<VAR\>] |
| `CALL`      | Function call with fixed arguments and results |
| `RET`       | Return from function |
| `FORI`      | Setup numeric for loop |
| `FORL`      | End of numeric for loop |
| `JMP`       | Unconditional jump |

Sources: [bytecode/instructions.h:3-102]()

## 3. Instruction Processing

The decompiler processes bytecode instructions in several stages, from initial parsing to final code generation.

### Instruction Parsing Flow

```mermaid
flowchart TD
    Read["Read Bytecode File"] --> Parse["Parse Header"]
    Parse --> Proto["Extract Prototypes"]
    Proto --> Inst["Parse Instructions<br>in each Prototype"]
    Inst --> AST["Convert to AST"]
    AST --> Output["Generate Lua Code"]
    
    subgraph "Instruction Parsing"
        I["Read 4-byte instruction"] --> Op["Decode opcode"]
        Op --> F{"Determine format<br>(ABC or AD)"}
        F -->|"ABC Format"| ABC["Extract A, B, C fields"]
        F -->|"AD Format"| AD["Extract A, D fields"]
        ABC --> SI["Store in Instruction struct"]
        AD --> SI
    end
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/instructions.h:112-114]()

### Version Handling

The decompiler supports two versions of LuaJIT bytecode (version 1 and version 2), with slight differences in instruction encoding:

```mermaid
flowchart LR
    V{"Bytecode Version"} -->|"Version 1"| V1["Adjust opcode mapping<br>for specific instructions"]
    V -->|"Version 2"| V2["Use direct opcode mapping"]
    V1 --> Decode["Decode instruction type"]
    V2 --> Decode
```

Sources: [bytecode/instructions.h:112-114](), [bytecode/bytecode.cpp:31-33]()

The version handling logic is implemented in the `get_op_type` function, which maps raw bytecode opcode values to the internal `BC_OP` enum values, adjusting for version differences.

## 4. Instruction Operand Types

LuaJIT bytecode instructions use different types of operands, indicated by placeholders in the instruction comments:

| Placeholder | Meaning |
|-------------|---------|
| \<VAR\>     | Register containing a variable |
| \<DST\>     | Destination register |
| \<NUM\>     | Numeric constant |
| \<STR\>     | String constant |
| \<PRI\>     | Primitive value (nil, boolean) |
| \<LIT\>     | Literal value |
| \<RBASE\>   | Register base for range operations |
| \<BASE\>    | Base register for calls or returns |
| \<JUMP\>    | Jump target (relative offset) |
| \<FUNC\>    | Function prototype |
| \<TAB\>     | Table template |
| \<UV\>      | Upvalue |

Sources: [bytecode/instructions.h:3-102]()

## 5. Instruction Format Determination

The decompiler needs to know whether an instruction uses the ABC or AD format. This is determined by the `is_op_abc_format` function:

```mermaid
flowchart TD
    I["Instruction"] --> T{"Check instruction type<br>with is_op_abc_format()"}
    T -->|"True"| ABC["Process as ABC format<br>A, B, C fields"]
    T -->|"False"| AD["Process as AD format<br>A, D fields"]
```

Sources: [bytecode/instructions.h:116-152]()

The function checks if the instruction type is one of the specific opcodes that use the ABC format, such as arithmetic operations, concatenation, table access/modification, and certain function calls.

## 6. Jump Instructions and Control Flow

Jump instructions are critical for control flow structures such as loops, conditionals, and function calls. The decompiler handles jumps with special care:

```mermaid
flowchart LR
    J["Jump Instructions"] --> C["Conditional Jumps<br>(ISLT, ISGE, etc.)"]
    J --> U["Unconditional Jumps<br>(JMP)"]
    J --> L["Loop Jumps<br>(FORL, ITERL, etc.)"]
    
    C --> IF["Converted to if statements<br>in AST construction"]
    U --> GOTO["Converted to goto or<br>used for loop/if structures"]
    L --> LOOP["Used to identify and<br>reconstruct loop boundaries"]
```

Sources: [bytecode/instructions.h:3-102]()

Jump targets in LuaJIT bytecode are stored as relative offsets. The decompiler applies a bias constant (`BC_OP_JMP_BIAS` = 0x8000) to correctly interpret these values:

```
static constexpr uint16_t BC_OP_JMP_BIAS = 0x8000;
```

Sources: [bytecode/instructions.h:1]()

## 7. Integration with Decompilation Pipeline

Bytecode instructions are a critical part of the overall decompilation process:

```mermaid
flowchart TD
    BC["Bytecode File"] --> Parser["Bytecode Parser"]
    Parser --> Proto["Prototype Extraction"]
    Proto --> Inst["Instruction Parsing"]
    Inst --> AST["AST Construction"]
    AST --> Opt["AST Optimization"]
    Opt --> Gen["Lua Code Generation"]
    
    subgraph "Instruction Processing"
        Inst --> Dec["Decode Instructions"]
        Dec --> Map["Map to High-Level Constructs"]
        Map --> Flow["Identify Control Flow"]
        Flow --> Exp["Build Expressions"]
    end
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/instructions.h:3-102]()

## Summary

LuaJIT bytecode instructions form the foundation of the decompilation process. The decompiler parses these fixed-format 32-bit instructions, identifies their types and operands, and transforms them into higher-level AST constructs that can be converted back to readable Lua code.

Understanding the bytecode instruction set and format is essential for developing and maintaining the decompiler, as it is the first stage in reconstructing the original source code structure.

---

# Page: Abstract Syntax Tree

# Abstract Syntax Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.cpp](ast/ast.cpp)
- [ast/ast.h](ast/ast.h)

</details>



The Abstract Syntax Tree (AST) is a core component of the LuaJIT Decompiler v2, serving as the intermediate representation between bytecode parsing and Lua code generation. This document details the AST's structure, construction process, and optimization techniques. For information about how the AST is constructed from bytecode, see [AST Construction](#4.1), and for details about the specific data structures used, see [AST Data Structures](#4.2).

## Overview

The AST transforms low-level LuaJIT bytecode instructions into a hierarchical structure that represents the logical organization of the original Lua source code. This transformation is critical for producing readable Lua code that resembles the original source code rather than the optimized bytecode.

```mermaid
graph TD
    subgraph "AST Process Flow"
        Bytecode["Bytecode Input"] --> AstConstruction["AST Construction"]
        AstConstruction --> ExpressionBuilding["Build Expressions"]
        ExpressionBuilding --> Optimization["AST Optimization"]
        Optimization --> FinalAST["Optimized AST"]
        FinalAST --> LuaGen["Lua Code Generator"]
    end

    subgraph "Key Optimizations"
        Optimization --> SlotElimination["Eliminate Slots"]
        Optimization --> ConditionElimination["Eliminate Conditions"]
        Optimization --> IfStatementBuilding["Build If Statements"]
    end

    class AstConstruction,Optimization important
```

Sources: [ast/ast.cpp:31-42](), [ast/ast.cpp:63-64]()

## AST Class Structure

The `Ast` class is the primary container for all AST-related functionality, coordinating the creation and optimization of the syntax tree.

```mermaid
classDiagram
    class Ast {
        +Function* chunk
        -vector<Statement*> statements
        -vector<Function*> functions
        -vector<Expression*> expressions
        -bool ignoreDebugInfo
        -bool minimizeDiffs
        +operator()()
        -build_functions()
        -build_instructions()
        -build_expressions()
        -eliminate_slots()
        -eliminate_conditions()
        -build_if_statements()
    }
    
    class Function {
        +vector<Statement*> block
        +vector<Function*> childFunctions
        +SlotScopeCollector slotScopeCollector
        +Prototype prototype
        +vector<Variable> upvalues
    }
    
    class Statement {
        +AST_STATEMENT type
        +vector<Statement*> block
        +Assignment assignment
        +Condition condition
        +Instruction instruction
        +Function* function
    }
    
    class Expression {
        +AST_EXPRESSION type
        +Variable* variable
        +Constant* constant
        +Function* function
        +FunctionCall* functionCall
        +BinaryOperation* binaryOperation
        +UnaryOperation* unaryOperation
    }
    
    Ast "1" *-- "1" Function : contains chunk
    Ast "1" *-- "many" Statement : manages
    Ast "1" *-- "many" Expression : manages
    Ast "1" *-- "many" Function : manages
    Function "1" *-- "many" Statement : has block
    Function "1" *-- "many" Function : has child functions
    Statement "1" o-- "0..1" Function : may contain
```

Sources: [ast/ast.h:1-90](), [ast/ast.cpp:1-17]()

## Key Data Types

The AST system uses various data types to represent different elements of the Lua code structure:

| Type | Description | Key Properties |
|------|-------------|---------------|
| Expression | Represents any value-producing code | Can be variables, constants, operations, function calls |
| Statement | Represents executable code units | Includes assignments, conditions, loops, function declarations |
| Function | Represents function definitions | Contains a block of statements, parameters, local variables |
| Variable | Represents a storage location | Can be slots, table indices, globals, or upvalues |
| Constant | Represents literal values | Numbers, strings, booleans, nil |
| BinaryOperation | Represents operations with two operands | Addition, subtraction, comparison, etc. |
| UnaryOperation | Represents operations with one operand | Negation, length operator, etc. |

Sources: [ast/ast.h:17-29]()

## AST Construction Process

The AST is built through a multi-step process that transforms bytecode instructions into a structured representation of the program.

```mermaid
flowchart TD
    Start["Ast::operator()"] --> BuildFunctions["build_functions()"]
    BuildFunctions --> BuildInstructions["build_instructions()"]
    BuildInstructions --> AssignDebugInfo["assign_debug_info()"]
    AssignDebugInfo --> GroupJumps["group_jumps()"]
    GroupJumps --> BuildLoops["build_loops()"]
    BuildLoops --> BuildLocalScopes["build_local_scopes()"]
    BuildLocalScopes --> BuildExpressions["build_expressions()"]
    BuildExpressions --> BuildSlotScopes["build_slot_scopes()"]
    BuildSlotScopes --> Optimization["Optimization Phase"]
    
    Optimization --> EliminateSlots["eliminate_slots()"]
    EliminateSlots --> EliminateConditions["eliminate_conditions()"]
    EliminateConditions --> BuildIfStatements["build_if_statements()"]
    BuildIfStatements --> CleanUp["clean_up()"]
```

Sources: [ast/ast.cpp:31-63](), [ast/ast.cpp:449-453]()

### Function Building

The decompiler begins by creating a representation of all functions in the LuaJIT bytecode. The main chunk is treated as a top-level function.

1. Each bytecode prototype is converted to an AST `Function`
2. Function prototypes are processed recursively, starting with the main chunk
3. Child functions are identified and added to their parent functions

Sources: [ast/ast.cpp:44-63]()

### Instruction Processing

Bytecode instructions are converted to AST statements, capturing their operational semantics rather than their exact implementation details.

1. Instructions are processed sequentially
2. Special handling is provided for different instruction types:
   - Function creation (`FNEW`)
   - Control flow (`LOOP`, `JMP`, `FORI`, etc.)
   - Returns (`RET`, `RETM`, etc.)

Sources: [ast/ast.cpp:65-124]()

## AST Statement Types

The AST represents different types of code structures through specialized statement types:

```mermaid
graph TD
    Statement["Statement Types"] --> Assignment["Assignment"]
    Statement --> Condition["Condition"]
    Statement --> Return["Return"]
    Statement --> Goto["Goto"]
    Statement --> ForLoop["For Loops"]
    Statement --> Loop["Loop"]
    Statement --> Break["Break"]
    Statement --> FunctionCall["Function Call"]
    Statement --> Declaration["Declaration"]
    
    ForLoop --> NumericFor["Numeric For"]
    ForLoop --> GenericFor["Generic For"]
    
    Assignment --> SingleAssign["Single Assignment"]
    Assignment --> MultiAssign["Multiple Assignment"]
    Assignment --> TableAssign["Table Assignment"]
```

Sources: [ast/ast.cpp:445-953]()

### Expression Building

After statements are created, expressions are built to represent computations:

1. Instructions like `MOV`, `ADD`, `SUB` are converted to assignment statements with expressions
2. Binary operations are constructed from instruction operands
3. Constant values are extracted from bytecode
4. Variables are identified (slots, upvalues, table indices, globals)

Sources: [ast/ast.cpp:444-953]()

## Optimization Techniques

The AST undergoes several optimization passes to produce more natural Lua code.

### Slot Scope Collection

The decompiler tracks the scope of each variable slot to properly determine variable lifetimes:

1. Upvalue references are recorded
2. Loop constructs are identified
3. Jump targets are analyzed to determine control flow
4. Local variable scopes are established

Sources: [ast/ast.cpp:955-1422]()

### Slot Elimination

One of the most important optimizations is slot elimination, which reduces temporary variables and simplifies expressions:

1. Slot assignments that are only used once are inlined at their usage site
2. Assignment chains are collapsed into direct expressions
3. Method calls are reconstructed from separate table access and function call operations

```mermaid
flowchart LR
    subgraph "Before Optimization"
        A["temp1 = table"] --> B["temp2 = temp1['method']"] --> C["temp3 = temp2(temp1, args)"]
    end
    
    subgraph "After Optimization"
        D["result = table:method(args)"]
    end
```

Sources: [ast/ast.cpp:1424-1677](), [ast/ast.cpp:1678-1933]()

### Condition Building

The AST optimizes conditional expressions by:

1. Analyzing condition patterns in bytecode
2. Reconstructing complex boolean expressions
3. Merging related conditions into higher-level constructs
4. Converting condition sequences into if-then-else structures

Sources: [ast/ast.cpp:1934-4363]()

## Integration with Other Systems

The AST serves as the bridge between bytecode parsing and Lua code generation.

```mermaid
graph LR
    subgraph "Decompilation Pipeline"
        Bytecode["Bytecode System"] --> |"Parse & Extract"| AST["AST System"]
        AST --> |"Transform & Optimize"| LuaGen["Lua Code Generator"]
    end
    
    subgraph "AST Internal Flow"
        Instructions["Bytecode Instructions"] --> Statements["AST Statements"]
        Statements --> Expressions["AST Expressions"]
        Expressions --> OptimizedStructure["Optimized Structure"]
        OptimizedStructure --> LuaCode["Lua Source Code"]
    end
    
    Bytecode -.-> Instructions
    LuaGen -.-> LuaCode
```

Sources: [ast/ast.cpp:31-42](), [ast/ast.h:30-33]()

## Code Structure to AST Mapping

The following diagram illustrates how Lua code constructs are represented in the AST:

```mermaid
graph TD
    subgraph "Lua Code"
        LFunction["function foo(a, b)"] --> LBody["function body"]
        LBody --> LIf["if condition then"]
        LBody --> LLoop["for i=1,10 do"]
        LBody --> LAssign["x = a + b"]
        LBody --> LReturn["return result"]
    end
    
    subgraph "AST Representation"
        AFunction["Function node"] --> AParams["Parameter list"]
        AFunction --> ABlock["Statement block"]
        ABlock --> AIfStatement["If statement"]
        ABlock --> AForLoop["Numeric for loop"]
        ABlock --> AAssignment["Assignment statement"]
        ABlock --> AReturn["Return statement"]
        
        AIfStatement --> ACondition["Condition expression"]
        AIfStatement --> AThenBlock["Then block"]
        
        AForLoop --> ALoopVar["Loop variable"]
        AForLoop --> ALoopStart["Start expression"]
        AForLoop --> ALoopEnd["End expression"]
        AForLoop --> ALoopBlock["Loop block"]
        
        AAssignment --> ALValue["Left value (variable)"]
        AAssignment --> ARValue["Right value (expression)"]
        
        AReturn --> AReturnExpr["Return expressions"]
    end
    
    LFunction -.-> AFunction
    LIf -.-> AIfStatement
    LLoop -.-> AForLoop
    LAssign -.-> AAssignment
    LReturn -.-> AReturn
```

Sources: [ast/ast.h:1-90](), [ast/ast.cpp:65-304]()

## AST Implementation Details

### Memory Management

The AST manages memory through vectors of pointers to dynamically allocated objects:

- `statements`: Contains all statement objects
- `functions`: Contains all function objects
- `expressions`: Contains all expression objects

The AST constructor takes a reference to the bytecode, and its destructor properly cleans up all allocated objects.

Sources: [ast/ast.cpp:1-17](), [ast/ast.h:86-89]()

### Function Creation

Functions are created with the `new_function` method, which adds a new Function object to the functions vector and returns a reference to it. The Function constructor receives:

- A bytecode prototype
- The function nesting level
- A flag indicating whether to ignore debug information

Sources: [ast/ast.cpp:19-21](), [ast/ast.h:47]()

### Statement Creation

Statements are created with the `new_statement` method, which adds a new Statement object to the statements vector and returns a reference to it. Each statement has a type from the `AST_STATEMENT` enum.

Sources: [ast/ast.cpp:23-25](), [ast/ast.h:48]()

### Expression Creation

Expressions are created with the `new_expression` method, which adds a new Expression object to the expressions vector and returns a reference to it. Each expression has a type from the `AST_EXPRESSION` enum.

Sources: [ast/ast.cpp:27-29](), [ast/ast.h:49]()

## Conclusion

The AST system is a critical component of the LuaJIT Decompiler v2, serving as the intermediate representation that bridges the gap between bytecode and human-readable Lua code. Through a series of construction and optimization steps, it transforms the flat, sequential bytecode instructions into a hierarchical structure that reflects the logical organization of the original code.

The system employs sophisticated analysis techniques to recover control structures, variable scopes, and expression relationships, resulting in more natural and readable decompiled code.

---

# Page: AST Construction

# AST Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.cpp](ast/ast.cpp)
- [ast/ast.h](ast/ast.h)

</details>



This document explains how the LuaJIT Decompiler v2 constructs an Abstract Syntax Tree (AST) from bytecode. The AST is the central data structure that bridges between the low-level bytecode and the high-level Lua source code. For information about the AST's data structures, see [AST Data Structures](#4.2).

## Overview of AST Construction Process

The AST construction is a multi-stage process that transforms bytecode prototypes into a hierarchical representation of the program's structure. This process begins after the bytecode parsing is complete and serves as the foundation for the eventual Lua code generation.

```mermaid
flowchart TB
    subgraph "AST Construction Pipeline"
        direction TB
        BC["Bytecode Prototypes"] --> BF["Build Functions"]
        BF --> BI["Build Instructions"]
        BI --> BJ["Group Jumps/Control Flow"]
        BJ --> BL["Build Loops"]
        BL --> BS["Build Local Scopes"]
        BS --> BE["Build Expressions"]
        BE --> |"Optimization"| SE["Eliminate Slots"]
        SE --> CE["Eliminate Conditions"]
        CE --> BIF["Build If Statements"]
    end
    BIF --> CU["Clean Up"]
    CU --> AST["Complete AST"]
```

Sources: [ast/ast.cpp:31-42](), [ast/ast.cpp:44-63]()

## Core Components

The AST Construction system is centered around the `Ast` class, which manages the transformation of bytecode into a structured representation.

```mermaid
classDiagram
    class Ast {
        -vector<Statement*> statements
        -vector<Function*> functions
        -vector<Expression*> expressions
        +Function* chunk
        +operator()()
        -build_functions()
        -build_instructions()
        -eliminate_slots()
        -eliminate_conditions()
        -build_if_statements()
    }
    
    class Function {
        +vector<Statement*> block
        +vector<Function*> childFunctions
        +SlotScopeCollector slotScopeCollector
    }
    
    class Statement {
        +AST_STATEMENT type
        +vector<Statement*> block
    }
    
    class Expression {
        +AST_EXPRESSION type
        +union of expression types
    }
    
    Ast "1" --* "many" Function
    Ast "1" --* "many" Statement
    Ast "1" --* "many" Expression
    Function "1" --* "many" Statement
    Function "1" --* "many" Function: childFunctions
```

Sources: [ast/ast.h:1-90](), [ast/ast.cpp:1-30]()

## Function Building

The AST construction begins with the creation of functions, which form the foundation of the AST structure. Each bytecode prototype is converted into an AST function.

```mermaid
flowchart TB
    subgraph "Function Building Process"
        direction TB
        B["Bytecode Prototype"] --> F["Create AST Function"]
        F --> I["Build Instructions"]
        I --> L["Local Variables/Scopes"]
        L --> S["Optimize Structure"]
        S --> R["Process Child Functions"]
    end
    
    subgraph "Function Object Structure"
        direction TB
        Func["Function"] --> Proto["Prototype"]
        Func --> Block["Block (Statements)"]
        Func --> Child["Child Functions"]
        Func --> Upval["Upvalues"]
        Func --> Scope["SlotScopeCollector"]
    end
```

The function building process works recursively, starting with the main function (chunk) and processing all nested function definitions. Each function maintains its own block of statements and a collection of child functions.

Sources: [ast/ast.cpp:44-63](), [ast/ast.cpp:19-21]()

## Instruction Building

Bytecode instructions are translated into appropriate AST statements. This is one of the most complex parts of the AST construction, as it must interpret the various instruction types and their semantics.

```mermaid
flowchart LR
    subgraph "Instruction Building"
        direction TB
        I["Bytecode Instruction"] --> ID["Identify Type"]
        ID --> |"Function Creation"| FN["FNEW"]
        ID --> |"Control Flow"| CF["JMP/FORI/LOOP/etc."]
        ID --> |"Operations"| OP["MOV/ADD/SUB/etc."]
        ID --> |"Returns"| RT["RET/RETM/etc."]
        ID --> |"Table Operations"| TB["TGETV/TSETV/etc."]
        
        FN --> Stmt["Create AST Statement"]
        CF --> Stmt
        OP --> Stmt
        RT --> Stmt
        TB --> Stmt
    end
```

The instruction building phase:
1. Creates a statement for each bytecode instruction
2. Preserves instruction properties (type, operands)
3. Sets up initial statement types and structures
4. Establishes relationships between instructions (e.g., jumps)
5. Creates special statement types for function definitions

Sources: [ast/ast.cpp:65-124]()

## Control Flow Construction

After building basic instructions, the system constructs higher-level control flow structures by analyzing jump patterns in the bytecode.

### Group Jumps

The first step in control flow construction is to identify and group related jumps, which forms the basis for conditional statements and loops.

```mermaid
flowchart TD
    subgraph "Jump Processing"
        direction TB
        BC["Bytecode Jumps"] --> ID["Identify Jump Patterns"]
        ID --> CM["Convert to Conditions"]
        ID --> LB["Label Targets"]
        CM --> GR["Group Related Jumps"]
        LB --> GR
        GR --> BC
    end
```

Sources: [ast/ast.cpp:201-304]()

### Loop Construction

The system identifies different types of loops (numeric for, generic for, while) by analyzing jump patterns and constructs appropriate loop statement structures.

```mermaid
flowchart TD
    subgraph "Loop Construction"
        direction TB
        JMP["Jump Instructions"] --> ID["Identify Loop Type"]
        ID --> |"Numeric For"| NF["FORI/FORL"]
        ID --> |"Generic For"| GF["ITERL/JMP"]
        ID --> |"While Loop"| WL["LOOP"]
        
        NF --> BS["Build Loop Structure"]
        GF --> BS
        WL --> BS
        BS --> BB["Build Loop Body"]
        BB --> BR["Handle Break Statements"]
    end
```

Sources: [ast/ast.cpp:306-404]()

## Scope and Variable Management

One of the most critical aspects of AST construction is the management of variable scopes and slots (registers).

### Local Scope Building

The decompiler reconstructs local variable scopes from debug information when available, or infers them from the code structure.

```mermaid
flowchart TD
    subgraph "Local Scope Building"
        direction TB
        D["Debug Info Available?"] -- "Yes" --> DI["Use Debug Information"]
        D -- "No" --> IN["Infer from Code Structure"]
        DI --> VN["Retrieve Variable Names"]
        IN --> CP["Create Anonymous Variables"]
        VN --> SC["Build Scope Structures"]
        CP --> SC
        SC --> NE["Nest Scopes Appropriately"]
    end
```

Sources: [ast/ast.cpp:406-442]()

### Slot Scope Collector

A specialized system tracks the lifespan and usage of slots (registers) throughout the code to correctly determine variable scopes.

```mermaid
flowchart TD
    subgraph "Slot Scope Management"
        direction TB
        IN["Instruction"] --> |"Define"| BS["Begin Scope"]
        IN --> |"Use"| ES["Extend Scope"]
        IN --> |"Last Use"| MS["Merge Scopes"]
        IN --> |"Out of Scope"| CS["Close Scope"]
        
        BS --> SSC["SlotScopeCollector"]
        ES --> SSC
        MS --> SSC
        CS --> SSC
    end
```

Sources: [ast/ast.cpp:955-1422]()

## Expression Building

After the basic structure is established, the system builds expressions from the instructions, which represent the actual computation logic.

```mermaid
flowchart TB
    subgraph "Expression Building"
        direction TB
        I["Instruction"] --> T["Determine Expression Type"]
        T --> |"Variable"| V["SLOT/UPVALUE/GLOBAL"]
        T --> |"Constant"| C["NUMBER/STRING/NIL/BOOL"]
        T --> |"Operation"| O["BINARY/UNARY"]
        T --> |"Function Call"| FC["CALL/CALLM"]
        T --> |"Table Access"| TA["TABLE_INDEX"]
        
        V --> E["Create Expression"]
        C --> E
        O --> E
        FC --> E
        TA --> E
    end
```

The expression building process converts various instruction types into appropriate expressions:
- Arithmetic operations become binary expressions
- Boolean operations become conditional expressions
- Table operations become table index expressions
- Function calls are reconstructed with arguments

Sources: [ast/ast.cpp:444-953]()

## Optimization Phases

After the basic AST structure is built, several optimization phases refine it to produce cleaner, more idiomatic Lua code.

### Slot Elimination

This phase eliminates unnecessary temporary variables (slots) by replacing references to them with their actual expressions.

```mermaid
flowchart LR
    subgraph "Slot Elimination"
        direction TB
        F["For each statement"] --> S["Find slot assignments"]
        S --> U["Identify single-use slots"]
        U --> R["Replace references with expression"]
        R --> E["Eliminate assignment statement"]
    end
```

Slot elimination focuses on:
1. Finding variables used only once
2. Substituting the variable's value directly where it's used
3. Removing the original assignment statement
4. Handling special cases like method calls and table constructors

Sources: [ast/ast.cpp:1424-1677]()

### Condition Elimination

The condition elimination phase identifies patterns of code that represent higher-level conditional constructs and reconstructs them.

```mermaid
flowchart TD
    subgraph "Condition Elimination"
        direction TB
        F["For each statement"] --> C["Identify condition patterns"]
        C --> B["Build condition tree"]
        B --> R["Replace with optimized condition"]
        R --> S["Simplify boolean logic"]
    end
    
    subgraph "Condition Builder"
        direction TB
        N["Collect condition nodes"] --> L["Link nodes"]
        L --> BL["Build boolean logic"]
        BL --> O["Optimize expressions"]
    end
```

This phase uses the `ConditionBuilder` to:
1. Identify patterns of comparisons and jumps
2. Reconstruct complex boolean expressions
3. Eliminate redundant conditions
4. Handle short-circuit boolean operations

Sources: [ast/ast.cpp:955-1422]()

### If Statement Construction

The final optimization phase builds high-level if-then-else and if-elseif-else structures from the simplified conditions.

```mermaid
flowchart TD
    subgraph "If Statement Construction"
        direction TB
        C["Condition Statements"] --> I["Create If Statement"]
        I --> T["Build Then Block"]
        I --> E["Build Else Block"]
        E --> EI["Build ElseIf Conditions"]
        T --> N["Nest If Statements"]
        EI --> N
    end
```

This phase:
1. Identifies if-then-else patterns
2. Groups related condition statements
3. Builds proper hierarchical structures
4. Handles nested conditions
5. Resolves elseif chains

Sources: [ast/ast.cpp:62]()

## Transformations During Construction

The AST construction applies several key transformations to convert low-level bytecode into high-level constructs:

| Bytecode Pattern | Transformed To | Description |
|------------------|----------------|-------------|
| FORI + FORL | Numeric For Loop | Converts numeric for loop instructions to a for structure |
| ITERC + JMP | Generic For Loop | Converts iterator-based loops to a generic for structure |
| LOOP + JMP | While Loop | Converts basic loops to while structures |
| IS* + JMP | Condition | Converts test and jump patterns to if conditions |
| Multiple assignments to same slot | Expression | Collapses sequences of operations into expressions |
| CALLM/CALL | Function Call | Restructures calls with arguments |
| UCLO + jumps | Block Scopes | Reconstructs block scoping from upvalue closures |

Sources: [ast/ast.cpp:306-404](), [ast/ast.cpp:444-953]()

## AST Construction Challenges

The AST construction must solve several complex problems to produce clean, idiomatic Lua code:

1. **Variable Scope Inference**: When debug information is missing, the decompiler must infer variable scopes from usage patterns.

2. **Expression Reconstruction**: Multiple bytecode instructions often represent a single Lua expression, requiring pattern recognition.

3. **Control Flow Recovery**: High-level control structures like if-else chains and loops are represented as jumps in bytecode.

4. **Optimization Balance**: Excessive optimization can make the code harder to understand, while insufficient optimization leaves unnecessary variables.

5. **Function Boundary Handling**: Upvalues and closures require special handling to correctly identify variable scopes across function boundaries.

Sources: [ast/ast.cpp:955-1422](), [ast/ast.cpp:1424-1677]()

## Complete AST Construction Pipeline

```mermaid
flowchart TB
    BC["Bytecode"] --> |"Operator()"| AST["AST Instance"]
    AST --> CHUNK["Create Main Function (chunk)"]
    CHUNK --> BF["build_functions()"]
    BF --> BI["build_instructions()"]
    BI --> DI["assign_debug_info()"]
    DI --> GJ["group_jumps()"]
    GJ --> BL["build_loops()"]
    BL --> BLS["build_local_scopes()"]
    BLS --> BE["build_expressions()"]
    BE --> BSS["build_slot_scopes()"]
    BSS --> ES["eliminate_slots()"]
    ES --> EC["eliminate_conditions()"]
    EC --> BIF["build_if_statements()"]
    BIF --> CU["clean_up()"]
    CU --> FIN["Final AST"]
```

This flowchart shows the complete AST construction pipeline, from bytecode to final AST representation. The process follows a logical sequence of transformations, each building on the previous step to produce increasingly higher-level constructs.

Sources: [ast/ast.cpp:31-42](), [ast/ast.cpp:44-63]()

---

# Page: AST Data Structures

# AST Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.h](ast/ast.h)
- [ast/building_blocks.h](ast/building_blocks.h)

</details>



This page documents the core data structures used to represent code in the Abstract Syntax Tree (AST) system of the LuaJIT Decompiler v2. The AST serves as an intermediate representation between the parsed bytecode and the generated Lua source code. For information about how the AST is constructed from bytecode, see [AST Construction](#4.1).

## Overview

The AST is organized as a hierarchical structure that represents the syntactic structure of the decompiled Lua program. At the top level, we have the `chunk` (the main program), which is represented as a `Function`. Functions contain statements, which in turn may contain expressions or nested blocks of statements.

```mermaid
graph TD
    AST["Ast"] --> Function["Function (chunk)"]
    Function --> Statements["Statements[]"]
    Function --> ChildFunctions["Child Functions[]"]
    Statements --> Expressions["Expressions[]"]
    Statements --> NestedBlocks["Nested Blocks[]"]
    NestedBlocks --> MoreStatements["More Statements[]"]
```

Sources: [ast/ast.h:1-90](), [ast/function.h]()

## Core AST Classes

The AST system is comprised of several key structures that represent different elements of a Lua program.

### The Ast Class

The `Ast` class is the main container for the entire abstract syntax tree. It provides methods for building and manipulating the tree.

```mermaid
classDiagram
    class Ast {
        +Function* chunk
        -vector~Statement*~ statements
        -vector~Function*~ functions
        -vector~Expression*~ expressions
        +operator()()
        -build_functions()
        -build_instructions()
        -eliminate_slots()
        -eliminate_conditions()
        -build_if_statements()
    }
```

Sources: [ast/ast.h:1-90]()

### Expression Structure

Expressions represent values or operations that produce values in the Lua code. The `Expression` structure uses a tagged union to represent different types of expressions.

```mermaid
classDiagram
    class Expression {
        +AST_EXPRESSION type
        +union {
            Constant* constant
            Function* function
            Variable* variable
            FunctionCall* functionCall
            Table* table
            BinaryOperation* binaryOperation
            UnaryOperation* unaryOperation
            uint8_t returnCount
        }
        +set_type(AST_EXPRESSION)
        +delete_type()
    }
```

Sources: [ast/building_blocks.h:12-94]()

### Statement Structure

Statements represent actions or control flow in the Lua program. The `Statement` structure contains different fields depending on its type.

```mermaid
classDiagram
    class Statement {
        +AST_STATEMENT type
        +instruction struct
        +Function* function
        +vector~Statement*~ block
        +Local* locals
        +condition struct
        +assignment struct
    }
```

Sources: [ast/building_blocks.h:197-263]()

## Expression Types

The AST supports multiple expression types, each represented by a value in the `AST_EXPRESSION` enumeration.

### Expression Type Hierarchy

```mermaid
graph TD
    Expression["Expression"] --> Constant["Constant"]
    Expression --> Vararg["Vararg"]
    Expression --> Function["Function"]
    Expression --> Variable["Variable"]
    Expression --> FunctionCall["Function Call"]
    Expression --> Table["Table"]
    Expression --> BinaryOp["Binary Operation"]
    Expression --> UnaryOp["Unary Operation"]
```

Sources: [ast/building_blocks.h:1-10](), [ast/building_blocks.h:12-94]()

### Constants

Constants represent literal values in the code. The `Constant` structure can represent different types of literals.

```mermaid
classDiagram
    class Constant {
        +AST_CONSTANT type
        +union {
            double number
            int64_t signed_integer
            uint64_t unsigned_integer
        }
        +string string
        +bool isName
    }
```

Constants can be of the following types:
- `AST_CONSTANT_NIL`: Nil value
- `AST_CONSTANT_FALSE`: Boolean false
- `AST_CONSTANT_TRUE`: Boolean true
- `AST_CONSTANT_NUMBER`: Numeric value
- `AST_CONSTANT_CDATA_SIGNED`: Signed integer (FFI)
- `AST_CONSTANT_CDATA_UNSIGNED`: Unsigned integer (FFI)
- `AST_CONSTANT_CDATA_IMAGINARY`: Complex number (FFI)
- `AST_CONSTANT_STRING`: String value

Sources: [ast/building_blocks.h:96-118]()

### Variables

Variables represent named values in the code. The `Variable` structure can represent different types of variables.

```mermaid
classDiagram
    class Variable {
        +AST_VARIABLE type
        +uint8_t slot
        +SlotScope** slotScope
        +string name
        +Expression* table
        +Expression* tableIndex
        +bool isMultres
        +uint32_t multresIndex
    }
```

Variable types include:
- `AST_VARIABLE_SLOT`: Local variable by slot
- `AST_VARIABLE_UPVALUE`: Upvalue reference
- `AST_VARIABLE_GLOBAL`: Global variable
- `AST_VARIABLE_TABLE_INDEX`: Table index (e.g., `table[key]`)

Sources: [ast/building_blocks.h:120-136]()

### Function Calls

Function calls represent invocations of functions. The `FunctionCall` structure contains the function being called and its arguments.

```mermaid
classDiagram
    class FunctionCall {
        +Expression* function
        +vector~Expression*~ arguments
        +Expression* multresArgument
        +bool isMethod
        +uint8_t returnCount
    }
```

Sources: [ast/building_blocks.h:137-144]()

### Tables

Tables represent table constructors. The `Table` structure contains the fields of the table.

```mermaid
classDiagram
    class Table {
        +struct {
            vector~Expression*~ list
            vector~Field~ fields
        } constants
        +vector~Field~ fields
        +uint32_t multresIndex
        +Expression* multresField
    }
    
    class Field {
        +Expression* key
        +Expression* value
    }
    
    Table --> Field
```

Sources: [ast/building_blocks.h:146-160]()

### Operations

Operations represent computational expressions. The AST supports both binary and unary operations.

#### Binary Operations

Binary operations involve two operands. The `BinaryOperation` structure represents these operations.

```mermaid
classDiagram
    class BinaryOperation {
        +AST_BINARY_OPERATION type
        +Expression* leftOperand
        +Expression* rightOperand
    }
```

Binary operation types include:
- Arithmetic: addition, subtraction, multiplication, division, exponentiation, modulo
- String: concatenation
- Comparison: less than, less equal, greater than, greater equal, equal, not equal
- Logical: and, or

Sources: [ast/building_blocks.h:162-184]()

#### Unary Operations

Unary operations involve a single operand. The `UnaryOperation` structure represents these operations.

```mermaid
classDiagram
    class UnaryOperation {
        +AST_UNARY_OPERATION type
        +Expression* operand
    }
```

Unary operation types include:
- Arithmetic: negation
- Logical: not
- Length: length operator (#)

Sources: [ast/building_blocks.h:186-195]()

## Statement Types

The AST supports multiple statement types, each represented by a value in the `AST_STATEMENT` enumeration.

### Statement Type Hierarchy

```mermaid
graph TD
    Statement["Statement"] --> Empty["Empty"]
    Statement --> Instruction["Instruction"]
    Statement --> Return["Return"]
    Statement --> Condition["Condition"]
    Statement --> Goto["Goto"]
    Statement --> NumericFor["Numeric For"]
    Statement --> GenericFor["Generic For"]
    Statement --> Loop["Loop"]
    Statement --> Break["Break"]
    Statement --> Declaration["Declaration"]
    Statement --> Assignment["Assignment"]
    Statement --> FunctionCall["Function Call"]
    Statement --> If["If"]
    Statement --> Else["Else"]
    Statement --> While["While"]
    Statement --> Repeat["Repeat"]
    Statement --> Do["Do"]
    Statement --> Label["Label"]
```

Sources: [ast/building_blocks.h:197-216]()

### Control Flow Statements

Control flow statements direct the flow of execution in the program. These include:

- Conditional statements (`AST_STATEMENT_IF`, `AST_STATEMENT_ELSE`)
- Loop statements (`AST_STATEMENT_WHILE`, `AST_STATEMENT_REPEAT`, `AST_STATEMENT_NUMERIC_FOR`, `AST_STATEMENT_GENERIC_FOR`, `AST_STATEMENT_LOOP`)
- Jump statements (`AST_STATEMENT_GOTO`, `AST_STATEMENT_BREAK`)
- Block statements (`AST_STATEMENT_DO`, `AST_STATEMENT_LABEL`)

Each control flow statement typically has a block of statements that it controls.

Sources: [ast/building_blocks.h:197-216](), [ast/building_blocks.h:217-263]()

### Assignment and Declaration Statements

Assignment statements represent value assignments to variables. Declaration statements declare new local variables.

The `assignment` field in the `Statement` structure contains information about assignments:

```mermaid
classDiagram
    class AssignmentField {
        +bool isPotentialMethod
        +bool isTableConstructor
        +bool forwardDeclaration
        +CONSTANT_TYPE allowedConstantType
        +vector~Variable~ variables
        +vector~Expression*~ expressions
        +vector~Expression**~ openSlots
        +Expression* multresReturn
        +register_slots()
    }
```

Sources: [ast/building_blocks.h:242-262]()

## Hierarchical Relationships

The AST forms a tree-like structure where nodes are connected through parent-child relationships. Here's a diagram illustrating these relationships:

```mermaid
graph TD
    Ast["Ast"] --> Chunk["Function (chunk)"]
    Chunk --> FunBlock["Block (statements)"]
    Chunk --> NestedFun["Nested Functions"]
    FunBlock --> Stmt1["Statement 1"]
    FunBlock --> Stmt2["Statement 2"]
    FunBlock --> StmtN["Statement N"]
    
    Stmt1 --> Expr1["Expression"]
    Stmt2 --> NestedBlock["Block"]
    NestedBlock --> NestedStmt1["Nested Statement 1"]
    NestedBlock --> NestedStmt2["Nested Statement 2"]
    
    Expr1 --> SubExpr1["Sub-Expression 1"]
    Expr1 --> SubExpr2["Sub-Expression 2"]
    
    NestedFun --> NFBlock["Nested Function Block"]
    NFBlock --> NFStmt1["Nested Function Statement 1"]
```

Sources: [ast/ast.h:1-90](), [ast/building_blocks.h:1-264](), [ast/function.h]()

## Memory Management

The AST system uses manual memory management. The `Ast` class maintains vectors of all statements, functions, and expressions created during AST construction:

```
std::vector<Statement*> statements;
std::vector<Function*> functions;
std::vector<Expression*> expressions;
```

These vectors are used for memory management, with the `Ast` destructor responsible for cleaning up all allocated objects.

For expression types that use a union, the `set_type` and `delete_type` methods ensure proper allocation and deallocation of the appropriate union member.

Sources: [ast/ast.h:86-88](), [ast/building_blocks.h:21-80]()

## Expression Type Safety

The `Expression` structure uses a tagged union pattern to ensure type safety. Each expression has a `type` field that indicates which union member is active. The `set_type` method handles proper cleanup and initialization when changing an expression's type.

```
void set_type(const AST_EXPRESSION& type) {
    delete_type();
    this->type = type;
    // Initialize the appropriate union member based on type
}
```

Sources: [ast/building_blocks.h:21-48]()

This approach allows for a flexible representation of different expression types while maintaining type safety and proper memory management.

---

# Page: Function Representation

# Function Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.cpp](ast/ast.cpp)
- [ast/function.h](ast/function.h)

</details>



This page documents how Lua functions are represented in the Abstract Syntax Tree (AST) of the LuaJIT Decompiler v2. It explains the internal structures and processes involved in constructing and managing function representations during decompilation. For information about how AST data structures work more generally, see [AST Data Structures](#4.2).

## Core Function Structure

The `Function` class is the primary data structure for representing Lua functions within the AST. It maintains the structure and state of a function, encapsulating all its components from the bytecode level to the logical representation that will become the final Lua output.

```mermaid
classDiagram
    class Function {
        +Bytecode::Prototype prototype
        +bool isVariadic
        +bool hasDebugInfo
        +uint32_t level
        +uint32_t id
        +bool assignmentSlotIsUpvalue
        +vector~Local~ locals
        +vector~Upvalue~ upvalues
        +vector~Label~ labels
        +vector~string~ parameterNames
        +vector~Statement*~ block
        +vector~Function*~ childFunctions
        +vector~string*~ usedGlobals
        +SlotScopeCollector slotScopeCollector
    }
    
    class Local {
        +vector~string~ names
        +uint8_t baseSlot
        +uint32_t scopeBegin
        +uint32_t scopeEnd
        +bool excludeBlock
    }
    
    class Upvalue {
        +uint8_t slot
        +SlotScope** slotScope
        +bool local
    }
    
    class Label {
        +string name
        +uint32_t target
        +vector~uint32_t~ jumpIds
    }
    
    class SlotScopeCollector {
        +vector~UpvalueInfo~ upvalueInfos
        +vector~UpvalueScope~ upvalueScopes
        +vector~SlotInfo~ slotInfos
        +vector~SlotScope*~ slotScopes
        +uint32_t previousId
    }
    
    Function *-- Local
    Function *-- Upvalue
    Function *-- Label
    Function *-- SlotScopeCollector
    Function *-- "0..*" Function : childFunctions
```

### Key Components:

1. **Basic Properties**:
   - `prototype`: The bytecode prototype this function was built from
   - `isVariadic`: Whether the function accepts variable arguments
   - `hasDebugInfo`: Whether debug information is available
   - `level`: Nesting level of the function (0 for main chunk)
   - `id`: Unique identifier assigned during decompilation

2. **Variable Management**:
   - `locals`: Information about local variables defined in the function
   - `upvalues`: Variables captured from outer scopes
   - `parameterNames`: Names of function parameters (if debug info is available)

3. **Control Flow**:
   - `labels`: Jump targets within the function
   - `block`: The body of the function, represented as statements

4. **Hierarchical Structure**:
   - `childFunctions`: Nested function definitions
   - `usedGlobals`: Global variables referenced by the function

5. **Scope Management**:
   - `slotScopeCollector`: Tracks and manages variable scopes

Sources: [ast/function.h:18-386]()

## Function Construction Process

Functions are built from bytecode prototypes in a recursive process that starts with the main chunk and processes all nested functions. The construction happens in several steps:

```mermaid
flowchart TD
    A["Ast::operator()"] --> B["new_function (Create Root Function)"]
    B --> C["build_functions (Start Processing)"]
    C --> D["build_instructions (Process Bytecode)"]
    D --> E["assign_debug_info (If Available)"]
    E --> F["group_jumps (Process Control Flow)"]
    F --> G["build_loops (Identify Loop Structures)"]
    G --> H["build_local_scopes (Set Variable Scopes)"]
    H --> I["build_expressions (Convert to AST)"]
    C --> J["Recursive Call for Child Functions"]
    J --> C
```

### Construction Steps:

1. **Initialization**: The function is created with its prototype, level, and debug info flag
2. **Instruction Processing**: Bytecode instructions are processed into AST statements
3. **Debug Info Assignment**: If available, debug information is used to name variables and set scopes
4. **Control Flow Processing**: Jumps are grouped and control flow structures identified
5. **Loop Construction**: Loop structures are identified and built
6. **Scope Building**: Local variable scopes are constructed
7. **Expression Building**: Low-level instructions are converted to higher-level expressions
8. **Recursive Processing**: The process repeats for all child functions

Sources: [ast/ast.cpp:19-29](), [ast/ast.cpp:31-42](), [ast/ast.cpp:44-63](), [ast/ast.cpp:65-124]()

## Local Variables and Scopes

Local variables are a crucial aspect of function representation. The decompiler tracks their scopes and names (when available) to produce readable code.

```mermaid
classDiagram
    class Local {
        +vector~string~ names
        +uint8_t baseSlot
        +uint32_t scopeBegin
        +uint32_t scopeEnd
        +bool excludeBlock
    }
    
    class SlotScope {
        +SlotScope* slotScope
        +vector~SlotScope**~ mergedScopes
        +string name
        +uint32_t scopeBegin
        +uint32_t scopeEnd
        +uint32_t usages
    }
    
    Function "1" *-- "many" Local
    Function "1" *-- "many" SlotScope
```

### Local Variable Management:

1. **Scope Tracking**:
   - `baseSlot`: Starting register slot for the variables
   - `scopeBegin`/`scopeEnd`: Instruction IDs where the scope starts and ends
   - Multiple variables can share a scope when declared together

2. **Debug Information**:
   - When debug info is available, variable names are pulled from the prototype
   - Without debug info, register slots are used as variable identifiers

3. **Scopes and Blocks**:
   - Variables are organized into blocks based on their scopes
   - Declaration statements are inserted at the beginning of scopes

Sources: [ast/function.h:1-7](), [ast/function.h:9-16](), [ast/ast.cpp:126-199](), [ast/ast.cpp:406-442]()

## Upvalues and Closures

Upvalues represent variables captured from outer scopes. They are a key component of closures in Lua.

```mermaid
flowchart TD
    subgraph "Outer Function"
        LocalVar["Local Variable"]
    end
    
    subgraph "Inner Function"
        Upvalue["Upvalue Reference"]
    end
    
    LocalVar --> Upvalue
    
    subgraph "Function Structure"
        F["Function"] --> UP["upvalues[]"]
        UP --> UV1["Upvalue {slot, slotScope, local}"]
        UP --> UV2["Upvalue {...}"]
    end
```

### Upvalue Handling:

1. **Creation**:
   - Created during function instruction processing ([ast/ast.cpp:79-102]())
   - Each upvalue references a slot in either the parent function or an ancestor

2. **Properties**:
   - `slot`: The register slot or upvalue index being referenced
   - `slotScope`: Reference to the scope of the variable
   - `local`: Whether it's a local variable in the parent (true) or another upvalue (false)

3. **Scope Collection**:
   - The `SlotScopeCollector` tracks upvalues with the `add_upvalues` method
   - Upvalue scopes are built with `build_upvalue_scopes` for functions without debug info

Sources: [ast/function.h:18-25](), [ast/ast.cpp:79-102](), [ast/function.h:242-290]()

## Slot Scope Collection System

The `SlotScopeCollector` is a sophisticated system that tracks and manages variable scopes throughout a function. It's essential for correctly representing local variables and upvalues in the decompiled code.

```mermaid
classDiagram
    class SlotScopeCollector {
        +vector~UpvalueInfo~ upvalueInfos
        +vector~UpvalueScope~ upvalueScopes
        +vector~SlotInfo~ slotInfos
        +vector~SlotScope*~ slotScopes
        +uint32_t previousId
        +new_slot_scope()
        +begin_scope()
        +close_scope()
        +extend_scope()
        +merge_scopes()
        +build_upvalue_scopes()
    }
    
    class SlotInfo {
        +bool isParameter
        +SlotScope** activeSlotScope
        +uint32_t minScopeBegin
        +vector~SlotScope**~ slotScopes
    }
    
    class UpvalueInfo {
        +TYPE type
        +uint32_t id
        +uint32_t target
        +vector~uint8_t~ upvalues
        +uint8_t baseSlot
    }
    
    SlotScopeCollector *-- SlotInfo
    SlotScopeCollector *-- UpvalueInfo
```

### Core Functionality:

1. **Scope Tracking Methods**:
   - `begin_scope`: Starts a new variable scope
   - `close_scope`: Ends a variable scope
   - `extend_scope`: Extends a scope to include earlier instructions
   - `merge_scopes`: Combines overlapping scopes

2. **Upvalue Management**:
   - `add_upvalues`: Records upvalue usage
   - `add_upvalue_close`: Marks where upvalues are closed
   - `build_upvalue_scopes`: Constructs scopes for upvalues without debug info

3. **Control Flow Integration**:
   - `add_jump`: Records jumps for scope analysis
   - `add_loop`: Records loop structures for scope analysis

The system ensures that variable scopes are correctly identified even with complex control flow, enabling accurate local variable reconstruction.

Sources: [ast/function.h:153-386](), [ast/ast.cpp:955-1421]()

## Variable Scope Resolution Process

Resolving variable scopes is a complex process that happens during AST construction. The system must track when variables come into and go out of scope, considering complex control flow.

```mermaid
flowchart TD
    A["build_slot_scopes"] --> B["Process Each Statement"]
    B --> C{"Statement Type?"}
    
    C -->|"Loop/For"| D["Create Scopes for Loop Variables"]
    D --> E["Process Loop Body"]
    
    C -->|"Declaration"| F["Create Scopes for Declared Variables"]
    F --> G["Process Declaration Block"]
    
    C -->|"Other"| H["Process Open Slots"]
    
    E --> I["merge_scopes at Loop End"]
    G --> J["close_scope at Declaration End"]
    
    H --> K["begin_upvalue_scopes"]
    K --> L["Process Variable Assignments"]
    L --> M["Track Referenced Variables"]
```

### Key Processes:

1. **Scope Building**:
   - Analyzes statements to determine when variables are used
   - Creates scopes for loop variables and declarations
   - Tracks variable assignments and references

2. **Upvalue Resolution**:
   - Determines which variables are captured by inner functions
   - Sets up proper upvalue references
   - Ensures closure semantics are preserved

3. **Scope Optimization**:
   - Merges overlapping scopes
   - Eliminates unnecessary variable slots
   - Handles complex control flow like jumps and conditions

Sources: [ast/ast.cpp:955-1421](), [ast/ast.cpp:1424-1976]()

## Control Flow Representation

Functions include sophisticated control flow tracking through the `Label` structure and related methods.

```mermaid
classDiagram
    class Label {
        +string name
        +uint32_t target
        +vector~uint32_t~ jumpIds
    }
    
    class Function {
        +vector~Label~ labels
        +add_jump()
        +remove_jump()
        +get_label_from_id()
        +is_valid_label()
        +get_scope_begin_from_label()
        +get_scope_end_from_label()
        +is_valid_block_range()
    }
    
    Function *-- Label
```

### Control Flow Management:

1. **Labels and Jumps**:
   - `add_jump`: Records a jump from one instruction to another
   - `remove_jump`: Removes a recorded jump
   - `get_label_from_id`: Finds the label for a specific instruction ID

2. **Scope Analysis with Control Flow**:
   - `get_scope_begin_from_label`: Determines where a labeled scope begins
   - `get_scope_end_from_label`: Determines where a labeled scope ends
   - `is_valid_block_range`: Checks if a block of code is valid for restructuring

3. **Control Flow Transformations**:
   - During `group_jumps` and `build_loops`, control flow structures are identified
   - Simple jumps are transformed into structured constructs (loops, if statements)
   - Complex jumps are preserved as goto statements

Sources: [ast/function.h:25-30](), [ast/function.h:57-138](), [ast/ast.cpp:201-304](), [ast/ast.cpp:306-404]()

## Function and Prototype Relationship

The relationship between bytecode prototypes and AST functions is fundamental to the decompilation process.

```mermaid
flowchart LR
    subgraph "Bytecode Representation"
        Proto["Bytecode::Prototype"]
        Instructions["Instructions[]"]
        Constants["Constants[]"]
        Upvalues["Upvalues[]"]
        VarInfo["VariableInfos[]"]
        Header["Header {parameters, framesize, etc}"]
        
        Proto --> Instructions
        Proto --> Constants
        Proto --> Upvalues
        Proto --> VarInfo
        Proto --> Header
    end
    
    subgraph "AST Representation"
        Func["Ast::Function"]
        Block["block[] (Statements)"]
        Locals["locals[] (Local Variables)"]
        Ups["upvalues[] (Upvalue References)"]
        Params["parameterNames[]"]
        ScopeCol["slotScopeCollector"]
        ChildFuncs["childFunctions[]"]
        
        Func --> Block
        Func --> Locals
        Func --> Ups
        Func --> Params
        Func --> ScopeCol
        Func --> ChildFuncs
    end
    
    Proto -.-> Func
    Instructions -.-> Block
    Constants -.-> Func
    Upvalues -.-> Ups
    VarInfo -.-> Locals
    VarInfo -.-> Params
    Header -.-> Func
```

### Conversion Process:

1. **Function Creation**:
   - Created from a bytecode prototype via `new_function`
   - Initial properties set from prototype header

2. **Instruction Processing**:
   - Instructions are processed in `build_instructions`
   - Converted into AST statements
   - Function instructions (FNEW) create child functions

3. **Debug Information**:
   - If available, debug info is used for variable naming and scope determination
   - Parameter names are extracted from the first variable infos

4. **Prototype Access**:
   - `get_constant`: Retrieves constants from the prototype
   - `get_number_constant`: Retrieves number constants specifically

Sources: [ast/ast.cpp:19-29](), [ast/ast.cpp:65-124](), [ast/ast.cpp:126-199](), [ast/function.h:141-152]()

## Nested Function Management

Functions can contain nested functions (closures), which are managed in the `childFunctions` vector.

```mermaid
flowchart TD
    F0["Function (Main Chunk)"] --> B0["block[]"]
    F0 --> CF0["childFunctions[]"]
    
    CF0 --> F1["Function (Level 1)"]
    CF0 --> F2["Function (Level 1)"]
    
    F1 --> B1["block[]"]
    F1 --> CF1["childFunctions[]"]
    
    CF1 --> F3["Function (Level 2)"]
    
    F2 --> B2["block[]"]
```

### Nested Function Handling:

1. **Discovery Process**:
   - Identified during `build_instructions` when a FNEW instruction is found
   - Created via `new_function` and added to `childFunctions`

2. **Recursive Processing**:
   - Each function is processed recursively through `build_functions`
   - Complete hierarchy is maintained with proper parent-child relationships

3. **Upvalue Resolution**:
   - When a nested function references variables from its parent, upvalues are created
   - Proper scoping ensures closures work correctly in the decompiled code

Sources: [ast/ast.cpp:19-29](), [ast/ast.cpp:44-63](), [ast/ast.cpp:79-102]()

## Notable Implementation Details

Several interesting aspects of the function representation system are worth highlighting:

1. **Merged Scopes**:
   The system can merge variable scopes when control flow causes them to overlap, reducing unnecessary variable redeclarations.

2. **Upvalue Close Tracking**:
   The bytecode's UCLO instruction triggers `add_upvalue_close`, which is used to determine when upvalues go out of scope.

3. **Level Tracking**:
   Each function tracks its nesting level (starting at 0 for the main chunk), which helps with formatting and upvalue resolution.

4. **Global Variable Tracking**:
   When debug info is available, global variable usage is tracked in the `usedGlobals` vector.

5. **Assignment Slot Upvalue Detection**:
   The `assignmentSlotIsUpvalue` flag helps optimize cases where a function references a variable that was just assigned.

Sources: [ast/function.h:141-152](), [ast/ast.cpp:79-102](), [ast/ast.cpp:207-212](), [ast/ast.cpp:655-656]()

## Integration with Other AST Components

The Function representation system integrates with other components of the AST:

1. **Expression System**:
   - Functions appear as expressions when used in assignments or as arguments
   - Function calls are a distinct expression type

2. **Statement System**:
   - Function blocks are sequences of statements
   - Return statements include special handling for functions

3. **Variable System**:
   - Local variables, parameters, and upvalues all interact with the variable system
   - Slot management ensures variables are properly declared and used

These interconnections ensure that functions are correctly integrated into the larger structure of the decompiled code.

Sources: [ast/ast.cpp:639-642](), [ast/ast.cpp:726-764](), [ast/ast.cpp:795-844]()

## Summary

The Function Representation system in LuaJIT Decompiler v2 is a sophisticated component that translates bytecode function prototypes into structured Lua functions with proper variable scoping, upvalue handling, and control flow. It's essential for producing readable decompiled code that maintains the semantics of the original bytecode.

Key features include:
- Comprehensive variable scope tracking
- Upvalue management for closures
- Debug information integration when available
- Hierarchical function structure preservation
- Control flow reconstruction

The system demonstrates the decompiler's ability to recover high-level language constructs from low-level bytecode, making the decompiled code both functional and readable.

---

# Page: Condition Building

# Condition Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.cpp](ast/ast.cpp)
- [ast/conditionBuilder.h](ast/conditionBuilder.h)

</details>



## Purpose and Scope

This page documents the condition building system in the LuaJIT Decompiler v2, which is responsible for reconstructing high-level conditional expressions from low-level bytecode control flow instructions. The condition builder analyzes patterns of jumps and conditional instructions to synthesize complex boolean expressions that would have existed in the original Lua source code.

For information about how these conditions are used to construct if statements, see [AST Construction](#4.1). For details on how expressions are represented in the AST, see [AST Data Structures](#4.2).

Sources: [ast/conditionBuilder.h:1-372]()

## Overview

The condition building system transforms sequences of conditional jumps and branch instructions in bytecode into logical expressions with operators like AND, OR, and NOT. This transformation is essential for generating readable Lua code rather than goto-based control flow.

```mermaid
flowchart TD
    subgraph "Condition Building Process"
        bytecode["Bytecode Conditional Jumps"] --> nodes["Node Construction"]
        nodes --> graph["Directed Graph Creation"]
        graph --> logic["Boolean Logic Analysis"]
        logic --> ast["AST Expression Generation"]
    end
```

Sources: [ast/conditionBuilder.h:6-54](), [ast/conditionBuilder.h:67-128]()

## Core Components

The condition building system is centered around the `ConditionBuilder` class, which manages the process of analyzing and transforming conditional code.

```mermaid
classDiagram
    class ConditionBuilder {
        +TYPE type
        -std::vector~Node*~ nodes
        -std::vector~Node*~ conditionNodes
        -Node* endTarget
        -Node* trueTarget
        -Node* falseTarget
        +add_node()
        +link_nodes()
        +build_boolean_logic()
        +build_condition()
    }
    
    class Node {
        +TYPE type
        +uint32_t nodeLabel
        +uint32_t targetLabel
        +Node* targetNode
        +uint32_t incomingNodes
        +bool inverted
        +std::vector~Expression*~* expressions
        +Node* leftNode
        +Node* rightNode
    }
    
    ConditionBuilder "1" *-- "many" Node : contains
```

The `ConditionBuilder` works with two types of operations:
- `ASSIGNMENT`: Building a condition for variable assignments
- `STATEMENT`: Building a condition for control flow statements (e.g., if statements)

Sources: [ast/conditionBuilder.h:1-54](), [ast/conditionBuilder.h:366-372]()

## Condition Node Types

The `Node` class represents a single logical operation or condition in the directed graph. Each node has a specific type that determines how it should be interpreted and transformed.

| Node Type | Description | Operation |
|-----------|-------------|-----------|
| Comparison types | Less than, greater than, equals, etc. | Binary comparisons |
| Negative comparison types | NOT less than, NOT equals, etc. | Inverted binary comparisons |
| TRUTHY_TEST | Tests if value is truthy | Implicit boolean conversion |
| FALSY_TEST | Tests if value is falsy | Implicit negative boolean conversion |
| UNCONDITIONAL | Always evaluates to a specific result | Constant condition |
| AND, OR | Logical operations | Combines left and right nodes |
| NOT_AND, NOT_OR | Negated logical operations | Combines and negates operations |
| END_TARGET, TRUE_TARGET, FALSE_TARGET | Terminating nodes | Mark endpoints for conditions |

Sources: [ast/conditionBuilder.h:7-53]()

## Condition Building Process

The condition building process follows several key steps:

### 1. Node Construction

When the decompiler identifies conditional patterns in the bytecode, it calls the `add_node` method to create node objects that represent individual conditional operations.

```mermaid
flowchart LR
    bytecode["Bytecode Instructions"] --> |"get_node_type()"| types["Condition Node Types"]
    types --> |"add_node()"| nodes["Condition Nodes"]
```

Sources: [ast/conditionBuilder.h:89-127]()

### 2. Node Linking

The `link_nodes` method establishes connections between condition nodes based on their jump targets, creating a directed graph that represents the program's control flow.

```mermaid
flowchart TD
    n1["Node A"] --> |"targetNode"| n2["Node B"]
    n1 --> |"targetNode"| n3["Node C"]
    n2 --> |"targetNode"| n4["TRUE_TARGET"]
    n3 --> |"targetNode"| n5["FALSE_TARGET"]
```

Sources: [ast/conditionBuilder.h:129-158]()

### 3. Boolean Logic Reconstruction

The system uses sophisticated algorithms to transform the directed graph into boolean expressions. This includes:

1. Identifying common patterns (AND, OR relationships)
2. Inverting nodes when necessary
3. Merging nodes to form complex expressions
4. Simplifying the graph to a single expression tree

```mermaid
flowchart LR
    subgraph "Boolean Logic Analysis"
        direction TB
        analyze["Analyze Node Relationships"] --> invert["Invert Nodes if Needed"]
        invert --> merge["Merge Connected Nodes"]
        merge --> simplify["Simplify to Expression Tree"]
    end
```

Sources: [ast/conditionBuilder.h:198-230](), [ast/conditionBuilder.h:231-266]()

### 4. AST Expression Construction

The final step transforms the logical structure into AST expression nodes that represent the original source code's boolean expressions.

```mermaid
flowchart TD
    node["Condition Node"] --> |"build_expression()"| expr["AST Expression"]
    expr --> |Binary conditions| binary["Binary Operation Node"]
    expr --> |Unary conditions| unary["Unary Operation Node"]
    binary --> left["Left Operand"]
    binary --> right["Right Operand"]
    unary --> operand["Operand"]
```

Sources: [ast/conditionBuilder.h:267-355]()

## Integration with AST System

The condition builder is integrated into the AST building pipeline through the `eliminate_conditions` method, which is called during AST optimization. This method identifies patterns of conditional code in the AST and calls the condition builder to transform them.

The processed output is then used to:
1. Simplify complex sequences of conditions
2. Reconstruct high-level control structures like if-statements
3. Reduce the number of temporary variables in the decompiled output

Sources: [ast/ast.cpp:53-54]()

## Condition Builder Algorithm

The core algorithm for building conditions follows these steps:

```mermaid
flowchart TD
    start["Start build_condition()"] --> link["link_nodes()"]
    link --> |"Success"| fix["fix_return_nodes()"]
    fix --> build["build_boolean_logic()"]
    build --> |"Success"| expr["build_expression()"]
    expr --> return["Return Expression"]
    
    link --> |"Failure"| fail["Return nullptr"]
    build --> |"Failure"| fail
```

The `build_condition` method is the entry point that orchestrates the entire process:

1. `link_nodes()` connects condition nodes into a directed graph
2. `fix_return_nodes()` adjusts terminating nodes and handles special cases
3. `build_boolean_logic()` reconstructs high-level boolean expressions
4. `build_expression()` generates the final AST expression tree

If any step fails, the system returns `nullptr` to indicate that the condition couldn't be built.

Sources: [ast/conditionBuilder.h:357-364]()

## Type Preferences and Node Inversion

A key component of the condition builder is the type preference system, which guides the inversion of nodes to produce more natural boolean expressions.

The `TYPE_PREFERENCE` table specifies how each node type should be handled when constructing boolean expressions:

```
0 = Never invert
1 = Prefer not to invert
2 = Neutral
3 = Prefer to invert
```

This optimization ensures that expressions like `not (a < b)` are transformed into the more readable `a >= b` when possible.

Sources: [ast/conditionBuilder.h:33-53](), [ast/conditionBuilder.h:231-249]()

## Example Transformations

The condition builder performs transformations such as:

1. Converting sequences of conditional jumps into AND/OR expressions:
   - `if (a) goto L1; if (b) goto L2;` → `if (a and b) goto L2;`

2. Inverting conditions when appropriate:
   - `if not (a < b) goto L1;` → `if (a >= b) goto L1;`

3. Recognizing complex patterns like boolean short-circuit evaluation:
   - `if (a) { if not (b) goto L1; } goto L2;` → `if (a and b) goto L2; else goto L1;`

4. Handling special cases like truthy/falsy tests:
   - `if (x) goto L1;` → Testing if x is truthy

Sources: [ast/conditionBuilder.h:267-355]()

## Usage in AST Construction

The condition builder is primarily used during two phases of AST construction:

1. During the `eliminate_conditions` step (called from `build_functions`), which identifies and transforms conditional patterns in the AST
   
2. During the `build_if_statements` step, which uses the transformed conditions to construct proper if-statement blocks

This provides a crucial link between the low-level bytecode representation and the high-level Lua source code output.

Sources: [ast/ast.cpp:53-54]()

---

# Page: Lua Code Generation

# Lua Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/lua.cpp](lua/lua.cpp)
- [lua/lua.h](lua/lua.h)

</details>



## Purpose and Overview

The Lua Code Generation system is the final stage in the decompilation pipeline, responsible for transforming the Abstract Syntax Tree (AST) constructed during the previous phase into human-readable Lua source code. This component carefully formats the code according to Lua syntax rules, handles operator precedence, and produces the final .lua files that users can read and modify.

For information about the AST construction that precedes this stage, see [Abstract Syntax Tree](#4).

Sources: [lua/lua.h:1-45](), [lua/lua.cpp:3-21]()

## System Architecture

The Lua code generation system operates as the final component in the decompilation pipeline, taking the optimized Abstract Syntax Tree and producing Lua source code files.

```mermaid
flowchart LR
    subgraph "Decompilation Pipeline"
        BC["Bytecode System"] --> AST["AST System"]
        AST --> LuaGen["Lua Code Generation"]
    end
    
    subgraph "Lua Generation System"
        LuaGen --> Init["Initialize"]
        Init --> WriteHeader["Write Header"]
        WriteHeader --> WriteBlocks["Write Function Blocks"]
        WriteBlocks --> WriteFile["Create & Write File"]
    end
    
    AST --> |"Provides"| Tree["AST Data Structure"]
    Tree --> WriteBlocks
    
    BC --> |"Provides"| Meta["Metadata (chunk name, etc)"]
    Meta --> WriteHeader
```

Sources: [lua/lua.cpp:10-21](), [lua/lua.cpp:23-29]()

## Core Components

The Lua generation system is built around the `Lua` class, which contains methods for generating different components of Lua code.

```mermaid
classDiagram
    class Lua {
        -bytecode: Bytecode
        -ast: Ast
        -filePath: string
        -forceOverwrite: bool
        -minimizeDiffs: bool
        -unrestrictedAscii: bool
        -writeBuffer: string
        -indentLevel: uint32_t
        +operator()()
        -write_header()
        -write_block()
        -write_expression()
        -write_prefix_expression()
        -write_variable()
        -write_function_call()
        -write_assignment()
        -write_expression_list()
        -write_function_definition()
        -write_number()
        -write_string()
        -get_operator_precedence()
        -create_file()
        -write_file()
    }
```

Sources: [lua/lua.h:1-45]()

## Code Generation Process

The main workflow of the Lua code generator follows these steps:
1. Initialize and prepare for code generation
2. Write file header with chunk name if available
3. Generate code for the main chunk (top-level function)
4. Write generated code to file

```mermaid
sequenceDiagram
    participant Main as "Main System"
    participant LuaGen as "Lua Generator"
    participant AST as "AST"
    participant FS as "File System"
    
    Main->>LuaGen: Create Lua Generator
    LuaGen->>LuaGen: operator()
    LuaGen->>LuaGen: write_header()
    LuaGen->>AST: Access chunk function
    loop For each statement in chunk
        LuaGen->>LuaGen: write_block()
    end
    LuaGen->>FS: create_file()
    LuaGen->>FS: write_file()
```

Sources: [lua/lua.cpp:10-21](), [lua/lua.cpp:23-29]()

## Block and Statement Generation

The `write_block` method is one of the most important functions in the Lua generator. It processes blocks of statements in the AST and generates the corresponding Lua code. This includes handling:

- Statement separation with appropriate newlines
- Indentation based on nesting level
- Different statement types (return, goto, loops, conditionals, etc.)

```mermaid
flowchart TD
    Start["write_block()"] --> Empty{"Empty block?"}
    Empty -->|"Yes"| WriteEmpty["Write comment: block empty"]
    Empty -->|"No"| Loop["For each statement in block"]
    
    Loop --> HandleNewline["Handle newlines between statements"]
    HandleNewline --> SwitchType["Switch on statement type"]
    
    SwitchType --> Return["Return Statement"]
    SwitchType --> Goto["Goto Statement"]
    SwitchType --> For["For Loops"]
    SwitchType --> If["If Statement"]
    SwitchType --> While["While Loop"]
    SwitchType --> Repeat["Repeat Loop"]
    SwitchType --> Declaration["Variable Declaration"]
    SwitchType --> Assignment["Assignment"]
    SwitchType --> FunctionCall["Function Call"]
    SwitchType --> Other["Other Statement Types"]
    
    Return --> WriteStatement["Write formatted statement"]
    Goto --> WriteStatement
    For --> WriteStatement
    If --> WriteStatement
    While --> WriteStatement
    Repeat --> WriteStatement
    Declaration --> WriteStatement
    Assignment --> WriteStatement
    FunctionCall --> WriteStatement
    Other --> WriteStatement
    
    WriteStatement --> LoopNext["Next statement"]
    LoopNext --> |"More statements"| Loop
    LoopNext --> |"Done"| End["End"]
```

Sources: [lua/lua.cpp:31-323]()

## Expression Generation

Expressions are the building blocks of Lua code. The `write_expression` method handles different types of expressions:

- Constants (nil, booleans, numbers, strings)
- Variables and table indexes
- Function calls
- Tables
- Binary operations (with proper precedence handling)
- Unary operations

The system carefully manages operator precedence to ensure correct parentheses placement.

| Expression Type | Handling Method |
|-----------------|-----------------|
| Constants | Direct writing with type-specific formatting |
| Variables | Resolving slot/upvalue/global names |
| Function Calls | Writing function expression + arguments |
| Tables | Handling array part and hash part separately |
| Binary Operations | Checking precedence for parentheses |
| Unary Operations | Adding appropriate operator prefix |

Sources: [lua/lua.cpp:325-671](), [lua/lua.cpp:955-988]()

## Operator Precedence Handling

One of the more complex aspects of Lua code generation is maintaining correct operator precedence. The code uses a numeric system to represent operator precedence:

```mermaid
graph TD
    subgraph "Operator Precedence (low to high)"
        OP0["0: or"]
        OP1["1: and"]
        OP2["2: Comparison Operators"]
        OP3["3: Concatenation (..)"]
        OP4["4: Addition/Subtraction"]
        OP5["5: Multiplication/Division/Modulo"]
        OP6["6: Unary Operations"]
        OP7["7: Exponentiation (^)"]
        OP8["8: Primary expressions"]
    end
```

The `get_operator_precedence` method determines the precedence level of an expression, which is then used to decide whether parentheses are needed when writing nested expressions.

Sources: [lua/lua.cpp:554-671](), [lua/lua.cpp:955-988]()

## Variable and Function Call Writing

The system handles different types of variables:
- Local variables (slots)
- Upvalues 
- Global variables
- Table indexes

Function calls are specially processed to handle:
- Regular function calls
- Method calls (with colon syntax)
- Multiple return values

```mermaid
flowchart LR
    subgraph "Variable Types"
        VSlot["Slot"]
        VUpvalue["Upvalue"]
        VGlobal["Global"]
        VTable["Table Index"]
    end
    
    subgraph "Function Call Types"
        FNormal["Normal Call: func(args)"]
        FMethod["Method Call: obj:method(args)"]
    end
    
    Write["write_variable()"] --> VSlot
    Write --> VUpvalue
    Write --> VGlobal
    Write --> VTable
    
    CallWrite["write_function_call()"] --> FNormal
    CallWrite --> FMethod
```

Sources: [lua/lua.cpp:673-724]()

## Special Formatting Considerations

The Lua generator includes several specialized formatting functions:

1. `write_number` - Properly formats floating-point numbers to ensure they're precisely represented
2. `write_string` - Handles string escaping and UTF-8 encoding
3. `write_assignment` - Formats variable assignments with proper separators
4. `write_function_definition` - Formats function definitions with parameters and body

The code also handles newlines between different statement types based on Lua's common formatting conventions.

Sources: [lua/lua.cpp:814-954](), [lua/lua.cpp:726-813]()

## File Output System

The final stage of code generation is writing the output to a file:

```mermaid
flowchart TD
    Generate["Code Generation"] --> Buffer["Write to Buffer"]
    Buffer --> CreateFile["create_file()"]
    CreateFile --> WriteFile["write_file()"]
    WriteFile --> CloseFile["close_file()"]
    
    subgraph "File Handling"
        CreateFile
        WriteFile
        CloseFile
    end
```

The system includes safety checks to prevent accidental overwriting of existing files unless explicitly requested. It also supports optional UTF-8 BOM (Byte Order Mark) and handles progress reporting during the generation process.

Sources: [lua/lua.cpp:989-1031]()

## Configuration Options

The Lua generator supports several configuration options:

| Option | Description |
|--------|-------------|
| forceOverwrite | Overwrites existing files without confirmation |
| minimizeDiffs | Adds trailing commas to table definitions for improved diff handling |
| unrestrictedAscii | Controls how non-ASCII characters are handled in strings |

These options can be specified when creating the `Lua` object to customize the output.

Sources: [lua/lua.h:36-40](), [lua/lua.cpp:3-4]()

---

# Page: Expression Writing

# Expression Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/building_blocks.h](ast/building_blocks.h)
- [lua/lua.cpp](lua/lua.cpp)

</details>



## Purpose and Scope

This document details the Expression Writing subsystem within the Lua Code Generation component of the LuaJIT Decompiler v2. It explains how different expression types from the Abstract Syntax Tree (AST) are formatted and written as human-readable Lua code. For information about statement and block writing, see [Statement and Block Writing](#5.2). For function definition writing, see [Function Definition Writing](#5.3).

Sources: [lua/lua.cpp:325-671]()

## Expression Types Overview

The Expression Writing subsystem handles the conversion of AST expression nodes into syntactically correct Lua code. The system supports all expression types defined in the AST:

```mermaid
classDiagram
    class "Expression" {
        +AST_EXPRESSION type
        +union expressionData
    }
    
    "Expression" <|-- "Constant"
    "Expression" <|-- "Vararg"
    "Expression" <|-- "Function"
    "Expression" <|-- "Variable"
    "Expression" <|-- "FunctionCall"
    "Expression" <|-- "Table"
    "Expression" <|-- "BinaryOperation"
    "Expression" <|-- "UnaryOperation"
    
    class "Constant" {
        +AST_CONSTANT type
        +number/integer/string value
        +isName
    }
    
    class "Variable" {
        +AST_VARIABLE type
        +slot
        +slotScope
        +name
        +table
        +tableIndex
    }
    
    class "BinaryOperation" {
        +AST_BINARY_OPERATION type
        +leftOperand
        +rightOperand
    }
    
    class "UnaryOperation" {
        +AST_UNARY_OPERATION type
        +operand
    }
```

Sources: [ast/building_blocks.h:1-10](), [ast/building_blocks.h:12-94]()

## Expression Writing Process

The main entry point for writing expressions is the `write_expression` function, which receives an expression object and a boolean flag indicating whether to wrap the expression in parentheses.

```mermaid
flowchart TD
    A["write_expression(expression, useParentheses)"] --> B{"Check expression type"}
    
    B -->|"Constant"| C["Write constant value\nFormat depends on type:\n- nil, true, false\n- numbers\n- strings"]
    B -->|"Vararg"| D["Write \"...\""]
    B -->|"Function"| E["Write function definition"]
    B -->|"Variable"| F["Call write_variable"]
    B -->|"FunctionCall"| G["Call write_function_call"]
    B -->|"Table"| H["Write table constructor"]
    B -->|"BinaryOperation"| I["Process binary operation"]
    B -->|"UnaryOperation"| J["Process unary operation"]
    
    I --> K["Determine operator precedence"]
    I --> L["Apply parentheses if needed"]
    I --> M["Write left operand"]
    I --> N["Write operator"]
    I --> O["Write right operand"]
    
    J --> P["Determine if parentheses needed"]
    J --> Q["Write operator"]
    J --> R["Write operand"]
```

Sources: [lua/lua.cpp:325-671]()

## Operator Precedence Handling

When writing expressions involving operators, proper parenthesization is essential to maintain the correct evaluation order. The system uses the `get_operator_precedence` function to determine when parentheses are needed.

### Precedence Levels

Lua operators have different precedence levels, from highest (7) to lowest (0):

| Precedence | Operators | Description |
|------------|-----------|-------------|
| 7 | `^` | Exponentiation |
| 6 | Unary operators: `-`, `not`, `#` | Negation, logical not, length |
| 5 | `*`, `/`, `%` | Multiplication, division, modulo |
| 4 | `+`, `-` | Addition, subtraction |
| 3 | `..` | Concatenation |
| 2 | `<`, `<=`, `>`, `>=`, `==`, `~=` | Comparison operators |
| 1 | `and` | Logical AND |
| 0 | `or` | Logical OR |

The system determines when parentheses are needed based on comparing the precedence of the current expression with its operands.

Sources: [lua/lua.cpp:553-667](), [lua/lua.cpp:956-988]()

## Writing Specific Expression Types

### Constants

Constants are the simplest expression type. Their representation depends on their specific type:

- `nil`, `true`, `false`: Written as is
- Numbers: Converted to strings with proper precision
- Strings: Written with proper escaping of special characters
- Complex data types (CDATA): Properly formatted with appropriate suffixes

Sources: [lua/lua.cpp:332-361]()

### Variables

Variables are written using the `write_variable` function, which handles:

- Local variables (slots)
- Upvalues
- Global variables
- Table index expressions (e.g., `table.field` or `table[index]`)

Table indices are written differently depending on whether they are named fields (using dot notation) or computed indices (using bracket notation).

Sources: [lua/lua.cpp:688-711]()

### Function Calls

Function calls are written using the `write_function_call` function, which handles:

- Regular function calls: `func(args)`
- Method calls: `obj:method(args)`
- Multiple return values

Sources: [lua/lua.cpp:713-724]()

### Tables

Table constructors are written with special handling for:

- Array-like elements (numeric indices)
- Key-value pairs with string keys
- Key-value pairs with expression keys
- Mixed tables with both array elements and key-value pairs
- Tables with multres (multiple results) fields

The formatting includes proper indentation and handling of nested structures.

Sources: [lua/lua.cpp:378-552]()

## Binary and Unary Operations

### Binary Operations

Binary operations require careful handling of operator precedence to ensure the correct order of evaluation. The system:

1. Determines the precedence of the current operation
2. Checks if the left operand needs parentheses
3. Writes the left operand (with parentheses if needed)
4. Writes the operator
5. Checks if the right operand needs parentheses
6. Writes the right operand (with parentheses if needed)

```mermaid
flowchart TD
    A["Binary Operation"] --> B["Get operator precedence"]
    B --> C["Check left operand needs parentheses"]
    C -->|"Yes"| D["Write left operand with parentheses"]
    C -->|"No"| E["Write left operand without parentheses"]
    D --> F["Write operator"]
    E --> F
    F --> G["Check right operand needs parentheses"]
    G -->|"Yes"| H["Write right operand with parentheses"]
    G -->|"No"| I["Write right operand without parentheses"]
```

Sources: [lua/lua.cpp:553-646]()

### Unary Operations

Unary operations are handled similarly to binary operations, but with only one operand. The system:

1. Determines if the operand needs parentheses
2. Writes the operator
3. Writes the operand (with parentheses if needed)

Sources: [lua/lua.cpp:647-667]()

## Special Cases and Optimizations

### Multiple Return Values

The system handles expressions that can return multiple values (varargs and function calls) in contexts where:

- Only the first return value is needed
- All return values are needed (in assignments or as the last argument of a function call)

Sources: [lua/lua.cpp:764-784]()

### String Formatting

String constants require special handling for:

- Escaping special characters (`"`, `\`, etc.)
- Representing non-printable ASCII characters as escape sequences
- Handling UTF-8 encoded characters properly
- Converting binary data to hexadecimal escape sequences

Sources: [lua/lua.cpp:849-954]()

### Number Precision

Number constants are formatted with careful attention to precision, ensuring that:

- The string representation can be converted back to the exact same number
- Special values like infinity and NaN are handled properly
- Different representations are tried to find the most compact yet precise format

Sources: [lua/lua.cpp:815-847]()

## Integration with Other Components

The Expression Writing subsystem is used by higher-level components of the Lua Code Generation system:

```mermaid
flowchart TD
    A["Lua Code Generator"] --> B["Block Writing\n(write_block)"]
    A --> C["Function Definition Writing\n(write_function_definition)"]
    
    B --> D["Statement Writing"]
    D --> E["Expression Writing\n(write_expression)"]
    C --> E
    
    E --> F["Variable Writing\n(write_variable)"]
    E --> G["Function Call Writing\n(write_function_call)"]
    E --> H["Expression List Writing\n(write_expression_list)"]
    E --> I["Assignment Writing\n(write_assignment)"]
```

The Expression Writing subsystem is a foundational component that enables the correct representation of Lua's rich expression syntax in the decompiled output.

Sources: [lua/lua.cpp:10-21](), [lua/lua.cpp:31-323](), [lua/lua.cpp:786-813]()

---

# Page: Statement and Block Writing

# Statement and Block Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/building_blocks.h](ast/building_blocks.h)
- [lua/lua.cpp](lua/lua.cpp)

</details>



## Purpose and Scope

This document details how the LuaJIT Decompiler v2 formats and writes statements and blocks of code during the Lua code generation phase. It focuses on the mechanisms used to convert Abstract Syntax Tree (AST) statement structures into properly formatted Lua code that preserves the original program's semantics and maintains readable formatting. For information about expression writing, see [Expression Writing](#5.1). For function definition writing, see [Function Definition Writing](#5.3).

Sources: [lua/lua.cpp:31-323]()

## Statement Types and Block Structure

The decompiler handles multiple statement types defined in the AST structure, each corresponding to a specific Lua language construct. These statement types are rendered with appropriate syntax, spacing, and indentation to produce readable Lua code.

```mermaid
classDiagram
    class "Lua" {
        +write_block()
        -write_indent()
        -indentLevel: int
    }
    
    class "Ast::Statement" {
        +AST_STATEMENT type
        +vector~Statement*~ block
        +assignment
        +instruction
    }
    
    class "AST_STATEMENT" {
        <<enumeration>>
        RETURN
        GOTO
        BREAK
        DECLARATION
        ASSIGNMENT
        FUNCTION_CALL
        IF
        ELSE
        WHILE
        REPEAT
        DO
        NUMERIC_FOR
        GENERIC_FOR
        LABEL
    }
    
    "Lua" --> "Ast::Statement" : writes
    "Ast::Statement" --> "AST_STATEMENT" : has type
```

Sources: [lua/lua.cpp:31-323](), [ast/building_blocks.h:197-216]()

## Block Writing Process

The primary method for writing code blocks is `write_block()`, which iterates through a vector of statement pointers and handles each statement type according to its specific formatting requirements. This method manages indentation, statement separation, and the recursive traversal of nested blocks.

```mermaid
flowchart TD
    Start["write_block()"] --> EmptyCheck{"Is block empty?"}
    EmptyCheck -- "Yes" --> EmptyComment["Write comment: -- block empty"]
    EmptyCheck -- "No" --> IterateStatements["Iterate through statements"]
    
    IterateStatements --> CheckSpacing["Check if empty line needed\nbefore current statement"]
    CheckSpacing --> StatementSwitch{"Switch on statement type"}
    
    StatementSwitch --> Return["Handle RETURN"]
    StatementSwitch --> Goto["Handle GOTO"]
    StatementSwitch --> NumericFor["Handle NUMERIC_FOR"]
    StatementSwitch --> GenericFor["Handle GENERIC_FOR"]
    StatementSwitch --> Break["Handle BREAK"]
    StatementSwitch --> Declaration["Handle DECLARATION"]
    StatementSwitch --> Assignment["Handle ASSIGNMENT"]
    StatementSwitch --> FunctionCall["Handle FUNCTION_CALL"]
    StatementSwitch --> If["Handle IF"]
    StatementSwitch --> While["Handle WHILE"]
    StatementSwitch --> Repeat["Handle REPEAT"]
    StatementSwitch --> Do["Handle DO"]
    StatementSwitch --> Label["Handle LABEL"]
    
    If --> WriteIfCondition["Write 'if' and condition"]
    WriteIfCondition --> WriteIfBlock["Recursively write if block"]
    WriteIfBlock --> CheckElse{"Has ELSE?"}
    CheckElse -- "Yes" --> ProcessElse["Process ELSE block"]
    CheckElse -- "No" --> EndIf["Write 'end'"]
    
    ProcessElse --> CheckElseIf{"Is ELSEIF?"}
    CheckElseIf -- "Yes" --> WriteElseIf["Write 'elseif' and condition"]
    CheckElseIf -- "No" --> WriteElse["Write 'else'"]
    
    WriteElseIf --> WriteElseIfBlock["Recursively write elseif block"]
    WriteElseIfBlock --> CheckMoreElse{"More ELSE?"}
    CheckMoreElse -- "Yes" --> ProcessElse
    CheckMoreElse -- "No" --> EndIf
    
    WriteElse --> WriteElseBlock["Recursively write else block"]
    WriteElseBlock --> EndIf
    
    NumericFor --> WriteForLoop["Write 'for' loop header"]
    WriteForLoop --> WriteForBlock["Recursively write loop body"]
    WriteForBlock --> EndFor["Write 'end'"]
    
    Return --> NextStatement["Continue to next statement"]
    Goto --> NextStatement
    GenericFor --> NextStatement
    Break --> NextStatement
    Declaration --> NextStatement
    Assignment --> NextStatement
    FunctionCall --> NextStatement
    EndIf --> NextStatement
    EndFor --> NextStatement
    While --> NextStatement
    Repeat --> NextStatement
    Do --> NextStatement
    Label --> NextStatement
    
    NextStatement --> MoreStatements{"More statements?"}
    MoreStatements -- "Yes" --> IterateStatements
    MoreStatements -- "No" --> End["End"]
```

Sources: [lua/lua.cpp:31-323]()

## Statement Type Handling

### Control Flow Statements

The decompiler handles the following control flow statements, each with its own formatting rules:

| Statement Type | Description | Lua Syntax |
|----------------|-------------|------------|
| IF/ELSEIF/ELSE | Conditional execution | `if condition then ... elseif condition then ... else ... end` |
| WHILE | Conditional loop | `while condition do ... end` |
| REPEAT | Loop with condition at end | `repeat ... until condition` |
| DO | Block scope | `do ... end` |
| NUMERIC_FOR | Numeric loop | `for var = start, end, step do ... end` |
| GENERIC_FOR | Iterator loop | `for vars in exprs do ... end` |
| BREAK | Loop exit | `break` |
| GOTO/LABEL | Non-local jumps | `goto label` and `::label::` |

Control flow statements are written with their condition expressions and nested blocks appropriately indented. For `if` statements, the system also detects and properly formats chains of `elseif` and `else` blocks.

Sources: [lua/lua.cpp:78-316]()

### Function Definition and Declaration Statements

The system handles function definitions specially, detecting when they appear in assignment or declaration statements. It has special formatting for:

1. Local function definitions: `local function name(...) ... end`
2. Regular function definitions: `function name(...) ... end`
3. Method definitions: `function table:method(...) ... end`

These are detected and formatted based on assignment patterns in the AST.

Sources: [lua/lua.cpp:133-222]()

### Assignment and Declaration Statements

The system handles variable declarations and assignments, including:

1. Local variable declarations: `local var = expr`
2. Variable assignments: `var = expr`
3. Multiple assignments: `var1, var2 = expr1, expr2`

Special handling is applied when the right-hand side of an assignment is a function definition.

Sources: [lua/lua.cpp:133-228](), [lua/lua.cpp:726-763]()

## Formatting and Whitespace Management

The `write_block` method includes sophisticated whitespace management to ensure readable code output. This includes:

1. Adding blank lines between different statement types for better readability
2. Proper indentation using the `indentLevel` variable
3. Special handling for consecutive statements of the same type

```mermaid
flowchart TD
    StartBlock["Start write_block()"]
    --> CheckPrevious["Check previous statement type"]
    --> NeedsNewline{"Needs blank line?"}
    
    NeedsNewline -- "Yes" --> WriteNewline["Write newline"]
    NeedsNewline -- "No" --> SkipNewline["Continue"]
    
    WriteNewline --> WriteStatement["Write current statement"]
    SkipNewline --> WriteStatement
    
    WriteStatement --> Indentation["Apply correct indentation"]
    --> WriteContent["Write statement content"]
    --> NextStatement["Move to next statement"]
    
    NextStatement --> MoreStatements{"More statements?"}
    MoreStatements -- "Yes" --> CheckPrevious
    MoreStatements -- "No" --> EndBlock["End block writing"]
    
    subgraph "New line insertion rules"
        Return["RETURN followed by non-RETURN"]
        Goto["GOTO/BREAK followed by other types"]
        Declaration["DECLARATION followed by non-DECLARATION"]
        Assignment["ASSIGNMENT followed by non-ASSIGNMENT"]
        FunctionCall["FUNCTION_CALL followed by non-FUNCTION_CALL"]
        Label["LABEL followed by non-LABEL"]
        BlockEnd["After IF/FOR/WHILE/REPEAT/DO blocks"]
    end
```

Sources: [lua/lua.cpp:33-76]()

## Block Nesting and Recursion

Block writing is inherently recursive, as many statement types contain nested blocks. The `write_block` method handles this by:

1. Incrementing `indentLevel` for nested blocks
2. Recursively calling itself to write the nested block
3. Decrementing `indentLevel` after the nested block is written

This ensures proper indentation and structure for complex nested control flows.

```mermaid
graph TD
    subgraph "Block Writing System"
        wb["write_block()"]
        indentLevel["indentLevel variable"]
        wi["write_indent()"]
        
        wb --> |"uses"| indentLevel
        wb --> |"calls"| wi
        wb --> |"recursively calls"| wb
        indentLevel --> |"determines indent"| wi
    end
    
    subgraph "AST Structure"
        Function["Ast::Function"]
        Statement["Ast::Statement"]
        Block["vector<Statement*>"]
        
        Function --> |"has"| Block
        Statement --> |"may have"| Block
    end
    
    wb --> |"processes"| Block
```

Sources: [lua/lua.cpp:109-124](), [lua/lua.cpp:238-311]()

## Expression Integration

While statements define the structure of the code, they often contain expressions that require careful formatting. The `write_block` method integrates with the expression writing subsystem by calling:

1. `write_expression` for general expressions
2. `write_variable` for variable references
3. `write_function_call` for function call expressions
4. `write_assignment` for assignment expressions
5. `write_expression_list` for lists of expressions

This integration ensures that the expressions within statements are properly formatted.

Sources: [lua/lua.cpp:82-101](), [lua/lua.cpp:235-237]()

## Special Cases and Edge Case Handling

The statement writing system includes numerous special cases to handle edge cases in Lua syntax and to produce more readable output:

1. Ensuring that `return` and `break` statements at the end of a block are written normally, but wrapped in `do...end` blocks when they appear elsewhere
2. Properly handling function definitions that appear in assignments
3. Detecting and handling method syntax for functions (`table:method()` vs `table.method()`)
4. Properly formatting complex `if-elseif-else` chains

These special cases help ensure that the generated Lua code is both syntactically correct and stylistically appropriate.

Sources: [lua/lua.cpp:79-85](), [lua/lua.cpp:133-222](), [lua/lua.cpp:243-277]()

## Integration with the Lua Generation Pipeline

Statement and block writing is a key component of the Lua code generation pipeline. It sits between the AST construction phase and the final file output phase.

```mermaid
flowchart LR
    AST["AST System"] --> |"provides statements"| BlockWriter["Block Writer"]
    BlockWriter --> |"feeds into"| Output["File Output"]
    
    subgraph "Block Writer Components"
        write_block["write_block()"]
        write_statement["Statement Type Handlers"]
        write_indent["write_indent()"]
        
        write_block --> write_statement
        write_block --> write_indent
    end
    
    subgraph "Expression Writers"
        write_expression["write_expression()"]
        write_variable["write_variable()"]
        write_function_call["write_function_call()"]
        write_assignment["write_assignment()"]
    end
    
    BlockWriter --> Expression["Expression Writer"]
    
    write_statement --> write_expression
    write_statement --> write_variable
    write_statement --> write_function_call
    write_statement --> write_assignment
```

Sources: [lua/lua.cpp:10-21]()

## Summary

The Statement and Block Writing subsystem in the LuaJIT Decompiler v2 is responsible for converting AST statement structures into properly formatted Lua code. It handles all Lua statement types, manages indentation and whitespace, and integrates with the expression writing subsystem to produce the final code output. The system uses a recursive approach to handle nested blocks and includes special case handling to ensure proper formatting for various Lua syntax constructs.

---

# Page: Function Definition Writing

# Function Definition Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/function.h](ast/function.h)
- [lua/lua.cpp](lua/lua.cpp)

</details>



This document describes how the LuaJIT Decompiler v2 formats and writes function definitions in the generated Lua source code. Function definitions are a critical part of the decompilation output, converting the internal bytecode representation of functions into human-readable Lua syntax.

For information about how statements and blocks within function bodies are written, see [Statement and Block Writing](#5.2). For details on writing expressions that might appear within functions, see [Expression Writing](#5.1).

## Overview of Function Definition Writing

The function definition writing component converts the AST representation of functions into properly formatted Lua code with the correct syntax for parameters, function bodies, and method definitions.

```mermaid
flowchart TD
    subgraph "Function Definition Process"
        A["AST Function"] --> B["Write Parameter List"]
        B --> C["Write Function Body"]
        C --> D["Write End Statement"]
        
        B1["Process Parameters"] --> |"Regular Function"| B2["Write All Parameters"]
        B1 --> |"Method"| B3["Skip 'self' Parameter"]
        B1 --> |"Variadic Function"| B4["Add '...' at End"]
        
        C1["Function Body Processing"] --> |"Has Body"| C2["Write Block Statements"]
        C1 --> |"Empty Body"| C3["Write Simple Return"]
    end
    
    A ---> E["Update Progress Bar"]
    D ---> E
```

Sources: [lua/lua.cpp:786-813]()

## Function Definition Structure

The function definition writing process handles three main components:

1. **Parameter list**: The parameters a function accepts, formatted according to Lua syntax
2. **Function body**: The block of statements that make up the function's implementation
3. **Closing syntax**: The proper `end` keyword to terminate the function

### Parameter List Handling

The parameter list is written with these considerations:

- For regular functions, all parameters are included
- For methods, the first parameter (`self`) is omitted in the output
- For variadic functions, `...` is added after the last named parameter
- Parameters are separated by commas

```mermaid
flowchart LR
    subgraph "Parameter Writing Logic"
        direction LR
        Start["Start"] --> Check["Is Method?"]
        Check --> |"Yes"| Skip["Skip First Parameter"]
        Check --> |"No"| Write["Write All Parameters"]
        Skip --> Loop["For Each Parameter"]
        Write --> Loop
        Loop --> |"Write Name"| Comma["Add Comma?"]
        Comma --> |"Yes"| Loop
        Comma --> |"No"| Variadic["Is Variadic?"]
        Variadic --> |"Yes"| AddDots["Add '...'"]
        Variadic --> |"No"| End["End"]
        AddDots --> End
    end
```

Sources: [lua/lua.cpp:786-795]()

### Function Body Writing

The function body is written as a block of statements with the appropriate indentation:

- Indentation level is increased inside the function body
- If the function has statements, they are written using the block writing functionality
- If the function has no statements, a simple `return` statement is written
- Debug information is included in debug builds

Sources: [lua/lua.cpp:796-807]()

## Function Declaration Contexts

Functions can be written in different contexts within Lua code, and the decompiler handles each case:

| Context | Syntax Format | Example |
|---------|---------------|---------|
| Local Function | `local function name(...)` | `local function foo(a, b)`|
| Global Function | `function name(...)` | `function foo(a, b)` |
| Method Definition | `function table:name(...)` | `function obj:method(a, b)` |
| Anonymous Function | `function(...)` | `function(a, b)` |

The same `write_function_definition` method is used in all these contexts, but the surrounding syntax differs.

### Local Function Declarations

Local function declarations are identified when a local variable is assigned a function value. The decompiler optimizes this case to use the more concise `local function name(...)` syntax instead of `local name = function(...)`.

```mermaid
flowchart TD
    subgraph "Local Function Detection"
        A["Statement"] --> B{"Is Local Declaration?"}
        B --> |"Yes"| C{"Single Variable?"}
        C --> |"Yes"| D{"Single Expression?"}
        D --> |"Yes"| E{"Is Function?"}
        E --> |"Yes"| F{"Not Referenced in Function?"}
        F --> |"Yes"| G["Write as Local Function"]
        
        B --> |"No"| Z["Other Statement Type"]
        C --> |"No"| Z
        D --> |"No"| Z
        E --> |"No"| Z
        F --> |"No"| Z
    end
```

Sources: [lua/lua.cpp:135-169]()

### Global Function Declarations

Similarly, global function declarations and method definitions are identified when a global variable or table field is assigned a function value.

```mermaid
flowchart TD
    subgraph "Global Function Detection"
        A["Statement"] --> B{"Is Assignment?"}
        B --> |"Yes"| C{"Single Variable?"}
        C --> |"Yes"| D{"Single Expression?"}
        D --> |"Yes"| E{"Is Function?"}
        E --> |"Yes"| F["Analyze Variable Type"]
        
        F --> G{"Table Index?"}
        G --> |"Yes"| H{"Self Parameter?"}
        H --> |"Yes"| I["Write as Method"]
        H --> |"No"| J["Write as Table Function"]
        
        G --> |"No"| K["Write as Global Function"]
    end
```

Sources: [lua/lua.cpp:177-222]()

## Implementation Details

### Parameter List Generation

The function definition writer must handle a variety of parameter list formats:

```
# Regular function
function name(param1, param2, param3)

# Method
function obj:name(param1, param2)

# Variadic function
function name(param1, ...)

# No parameters
function name()
```

The implementation iterates through the parameter names stored in `function.parameterNames`, writing them with commas and special handling for methods and variadic functions.

Sources: [lua/lua.cpp:786-795]()

### Function Body and Closing

After writing the parameter list, the function body is written with proper indentation, and the function is closed with the `end` keyword. Progress information is also updated to reflect the amount of bytecode that has been processed.

```
function name(params)
    -- function body statements here
end
```

Sources: [lua/lua.cpp:796-813]()

### The Ast::Function Structure

The `Ast::Function` class provides the data needed for writing function definitions:

- `parameterNames`: Array of parameter names
- `isVariadic`: Flag indicating if the function uses varargs
- `block`: The statements making up the function body
- `prototype`: Reference to the bytecode prototype
- `labels`, `upvalues`, and other internal structures

This class handles scoping, variable tracking, and label management within the function.

Sources: [ast/function.h:1-386]()

## Function Writing in Context

Function definition writing is part of the larger code generation process:

```mermaid
flowchart TD
    subgraph "Function Writing in Decompilation Pipeline"
        direction LR
        A["AST System"] --> |"Function Nodes"| B["Lua Generator"]
        
        subgraph "Lua Generator"
            B1["Function Definition Writing"] --> B2["Block Writing"]
            B2 --> B3["Statement Writing"]
            B3 --> B4["Expression Writing"]
        end
        
        B --> C["Output Lua Files"]
    end
    
    subgraph "Function Types"
        D1["Global Functions"]
        D2["Local Functions"]
        D3["Methods"]
        D4["Anonymous Functions"]
    end
    
    D1 --> B1
    D2 --> B1
    D3 --> B1
    D4 --> B1
```

The function writing mechanism is triggered from several places in the code:

1. During the writing of declaration statements for local functions
2. During the writing of assignment statements for global functions or methods
3. During the writing of expressions for anonymous functions

Each context calls the same core `write_function_definition` method but with different preparations and syntax.

Sources: [lua/lua.cpp:158-169](), [lua/lua.cpp:201-222](), [lua/lua.cpp:367-370]()

## Special Cases and Optimizations

### Method Syntax Detection

The decompiler recognizes when a function is assigned to a table field and has `self` as its first parameter, which allows it to use the method syntax `function table:field(...)` instead of `function table.field(self, ...)`.

```mermaid
flowchart TD
    subgraph "Method Detection"
        A["Assignment Statement"] --> B{"Variable is Table Index?"}
        B --> |"Yes"| C{"Function has Parameters?"}
        C --> |"Yes"| D{"First Parameter is 'self'?"}
        D --> |"Yes"| E["Write as Method"]
        D --> |"No"| F["Write as Table Function"]
        
        B --> |"No"| G["Write as Regular Function"]
        C --> |"No"| F
    end
```

Sources: [lua/lua.cpp:205-215]()

### Progress Tracking

The function definition writer updates a progress counter as it processes function prototypes, which allows the decompiler to display a progress bar to the user:

```cpp
prototypeDataLeft -= function.prototype.prototypeSize;
print_progress_bar(bytecode.prototypesTotalSize - prototypeDataLeft, bytecode.prototypesTotalSize);
```

This helps users understand how much of the decompilation process has been completed, especially for large files.

Sources: [lua/lua.cpp:811-812]()

## Conclusion

The Function Definition Writing component is a critical part of the LuaJIT Decompiler's Lua code generation system. It handles the proper formatting of function definitions in various contexts, ensuring that the decompiled code maintains the appropriate syntax and structure for parameters, function bodies, and method definitions.

By carefully analyzing the bytecode and AST representation, the decompiler can recreate function definitions that closely match the original source code, making the decompiled output more readable and maintainable.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



This guide provides comprehensive instructions for using the LuaJIT Decompiler v2, a tool designed to convert LuaJIT bytecode files back into readable Lua source code. For information about the internal decompilation pipeline, see [Decompilation Pipeline](#2).

## 1. Installation and Setup

The LuaJIT Decompiler v2 is a standalone executable that requires no installation process.

1. Download the latest release from the project's GitHub repository
2. Place the executable in any location on your system
3. No additional dependencies are required

Sources: [README.md:9-11]()

## 2. Basic Usage

There are two primary ways to use the decompiler:

### 2.1 GUI Mode (Drag and Drop)

The simplest way to use the decompiler is through the drag-and-drop interface:

1. Locate your LuaJIT bytecode file(s) or folder in your file explorer
2. Drag and drop the file or folder onto the `luajit-decompiler-v2.exe` executable
3. If no file is provided, a file selection dialog will appear
4. Decompiled Lua files will be created in the `output` folder located in the same directory as the executable

### 2.2 Command Line Mode

For more control over the decompilation process, you can use the command line interface:

```
luajit-decompiler-v2.exe INPUT_PATH [options]
```

Where `INPUT_PATH` can be either:
- A single LuaJIT bytecode file
- A directory containing LuaJIT bytecode files (will be processed recursively)

Sources: [README.md:9-13](), [main.cpp:248-261]()

## 3. Command Line Options

The decompiler supports several command line options to customize its behavior:

| Option | Short | Long | Description |
|--------|-------|------|-------------|
| Help | `-h`, `-?` | `--help` | Display usage information |
| Output Path | `-o` | `--output` | Specify custom output directory |
| Extension Filter | `-e` | `--extension` | Only process files with specified extension |
| Silent Assertions | `-s` | `--silent_assertions` | Skip error dialogs and auto-skip failed files |
| Force Overwrite | `-f` | `--force_overwrite` | Always overwrite existing files |
| Ignore Debug Info | `-i` | `--ignore_debug_info` | Ignore debug information in bytecode |
| Minimize Diffs | `-m` | `--minimize_diffs` | Optimize output formatting to help minimize diffs |
| Unrestricted ASCII | `-u` | `--unrestricted_ascii` | Disable default UTF-8 encoding restrictions |

Sources: [main.cpp:175-207](), [main.cpp:248-261]()

## 4. Decompilation Workflow

The following diagram illustrates the basic workflow when using the decompiler:

```mermaid
flowchart TD
    subgraph "Input Methods"
        A1["Command Line Usage"] --> B
        A2["Drag and Drop"] --> B
        A3["File Dialog"] --> B
    end
    
    B["Input Processing"] --> C
    
    subgraph "Input Types"
        C["Determine Input Type"] --> D1["Single File"]
        C --> D2["Directory"]
        
        D2 --> E["Find Files Recursively"]
        E --> F["Filter by Extension"]
    end
    
    D1 --> G
    F --> G["Decompile Files"]
    
    G --> H["Output .lua Files"]
    
    subgraph "Error Handling"
        G --> ERR["Error Detection"]
        ERR --> E1["Cancel"]
        ERR --> E2["Retry"]
        ERR --> E3["Continue/Skip"]
    end
```

Sources: [main.cpp:46-64](), [main.cpp:66-120](), [main.cpp:225-373]()

## 5. Example Usage Scenarios

### 5.1 Decompiling a Single File

To decompile a single bytecode file:

```
luajit-decompiler-v2.exe path/to/bytecode_file
```

The decompiled Lua file will be written to `./output/bytecode_file.lua`.

### 5.2 Decompiling Multiple Files

To decompile all bytecode files in a directory and its subdirectories:

```
luajit-decompiler-v2.exe path/to/directory
```

The decompiled files will maintain the same directory structure in the output folder.

### 5.3 Filtering by Extension

To decompile only files with a specific extension:

```
luajit-decompiler-v2.exe path/to/directory -e .ljbc
```

### 5.4 Using a Custom Output Directory

To specify a custom output directory:

```
luajit-decompiler-v2.exe path/to/directory -o path/to/output
```

Sources: [main.cpp:122-214](), [main.cpp:248-261]()

## 6. Decompilation Process

When you run the decompiler, it performs the following operations on each file:

```mermaid
sequenceDiagram
    participant U as "User"
    participant DC as "Decompiler"
    participant BC as "Bytecode Parser"
    participant AST as "AST Builder"
    participant LG as "Lua Generator"
    participant FS as "File System"
    
    U->>DC: Provide input path and options
    DC->>FS: Read input file(s)
    DC->>BC: Process bytecode
    Note over BC: Parse header, prototypes, instructions
    BC-->>DC: Bytecode data structure
    
    DC->>AST: Build AST
    Note over AST: Create syntax tree, optimize structure
    AST-->>DC: Abstract syntax tree
    
    DC->>LG: Generate Lua code
    Note over LG: Format and write source code
    LG->>FS: Write output .lua file
    
    DC-->>U: Report success/failure
```

Sources: [main.cpp:76-87](), [main.cpp:66-120]()

## 7. Internal Command-Line Argument Handling

The following diagram illustrates how the decompiler processes command-line arguments:

```mermaid
flowchart TD
    CmdArgs["Command-Line Arguments"] --> Parse["parse_arguments()"]
    
    Parse --> InputCheck["Check Input Path"]
    InputCheck --> |"Valid"| PathType["Determine Path Type"]
    InputCheck --> |"Invalid"| Fail["Fail with Error"]
    
    PathType --> |"Directory"| RecursiveFind["find_files_recursively()"]
    PathType --> |"File"| SingleFile["Process Single File"]
    
    RecursiveFind --> FileList["List of Files to Process"]
    SingleFile --> FileList
    
    FileList --> Decompile["decompile_files_recursively()"]
    Decompile --> Output["Write Output Files"]
    
    subgraph "Argument Processing"
        ArgHelp["--help / -h / -?"]
        ArgOutput["--output / -o"]
        ArgExt["--extension / -e"]
        ArgSilent["--silent_assertions / -s"]
        ArgForce["--force_overwrite / -f"]
        ArgIgnore["--ignore_debug_info / -i"]
        ArgMin["--minimize_diffs / -m"]
        ArgAscii["--unrestricted_ascii / -u"]
    end
    
    Parse --> Argument["Check Each Argument"]
    Argument --> ArgHelp
    Argument --> ArgOutput
    Argument --> ArgExt
    Argument --> ArgSilent
    Argument --> ArgForce
    Argument --> ArgIgnore
    Argument --> ArgMin
    Argument --> ArgAscii
```

Sources: [main.cpp:122-214](), [main.cpp:225-373]()

## 8. Error Handling

The decompiler provides different error handling approaches depending on the execution mode and options:

1. **GUI Mode (Default)**: When an error occurs, a dialog box appears with options to:
   - Cancel: Abort the entire decompilation process
   - Retry: Try to decompile the current file again
   - Continue: Skip the current file and continue with the next

2. **Silent Mode** (with `-s` option): Errors are printed to the console without dialog boxes, and problematic files are automatically skipped.

3. **Command Line Mode**: Errors are printed to the console and the decompiler proceeds according to the option selected.

Sources: [main.cpp:88-112]()

## 9. Advanced Usage

### 9.1 Working with Stripped Bytecode

By default, the decompiler attempts to use debug information present in bytecode files to recover local variable names and line numbers. When working with stripped bytecode (bytecode with debug information removed), use the `-i` option:

```
luajit-decompiler-v2.exe stripped_bytecode.bin -i
```

This instructs the decompiler to ignore missing debug information and generate placeholder variable names.

### 9.2 Minimizing Diffs

When comparing decompiled code with original sources, the `-m` option helps produce output that's more likely to match the original formatting:

```
luajit-decompiler-v2.exe bytecode.bin -m
```

### 9.3 Working with Non-ASCII Text

For bytecode containing non-standard characters, the `-u` option disables default UTF-8 encoding restrictions:

```
luajit-decompiler-v2.exe international_bytecode.bin -u
```

Sources: [main.cpp:175-207](), [main.cpp:248-261]()

## 10. Troubleshooting

### Common Error Cases

1. **Invalid Bytecode**: If the input file is not valid LuaJIT bytecode, the decompiler will report an error.
2. **File Access Issues**: Ensure you have read access to the input files and write access to the output directory.
3. **Missing Directories**: The decompiler creates output directories as needed, but parent directories must exist.

### Addressing Decompilation Failures

If a file fails to decompile:

1. Try using the `-i` option to ignore debug information
2. Check that the file is valid LuaJIT bytecode
3. Run with the `-s` option to automatically skip problematic files in batch operations

Sources: [main.cpp:88-112](), [main.cpp:175-207]()

---

# Page: License and Contribution

# License and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms under which the LuaJIT Decompiler v2 is distributed and provides guidance on how to contribute to the project. For information about using the decompiler, see [Usage Guide](#6).

## License Information

The LuaJIT Decompiler v2 is released under the MIT License, which is a permissive open-source license that allows for almost unrestricted use, modification, and distribution of the software.

### License Overview

```mermaid
flowchart TD
    subgraph "MIT License"
        Rights["Rights Granted:
        - Use
        - Copy
        - Modify
        - Merge
        - Publish
        - Distribute
        - Sublicense
        - Sell"]
        
        Conditions["Conditions:
        - License notice must be included
        - Copyright notice must be preserved"]
        
        Disclaimer["Disclaimer:
        - No warranty
        - No liability"]
    end
    
    subgraph "Copyright Holders"
        Main["LuaJIT Decompiler v2
        Copyright (C) 2023 marsinator358"]
        
        LuaJIT["LuaJIT
        Copyright (C) 2005-2023 Mike Pall"]
        
        Lua["Lua
        Copyright (C) 1994-2023 Lua.org, PUC-Rio"]
    end
    
    Main --- Rights
    LuaJIT --- Rights
    Lua --- Rights
```

The MIT License is one of the most permissive open-source licenses available, granting users extensive rights while imposing minimal obligations. The full license text can be found in the LICENSE file in the project repository.

Sources: [LICENSE:1-28]()

### Key License Terms

| Permission | Description |
|------------|-------------|
| Use | You can use the software for any purpose, including commercial applications |
| Modify | You can modify the source code to suit your needs |
| Distribute | You can distribute original or modified versions of the software |
| Sublicense | You can apply a different license to your own versions |

| Requirement | Description |
|-------------|-------------|
| License Notice | The MIT license notice must be included in all copies or substantial portions of the software |
| Copyright Notice | The copyright notices must be preserved |

| Limitation | Description |
|------------|-------------|
| No Warranty | The software is provided "as is" without any warranty |
| No Liability | The authors are not liable for any damages arising from the use of the software |

Sources: [LICENSE:12-28]()

## How to Contribute

The LuaJIT Decompiler v2 welcomes contributions from the community. Here's how you can participate in the project's development.

### Contribution Workflow

```mermaid
graph TD
    User["User/Developer"] --> Issue["Report an Issue"]
    User --> Feature["Suggest a Feature"]
    User --> Code["Contribute Code"]
    
    Issue --> GitHub["GitHub Issue Tracker"]
    Feature --> GitHub
    
    Code --> Fork["Fork Repository"]
    Fork --> Implement["Implement Changes"]
    Implement --> Test["Test Changes"]
    Test --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    subgraph "Project Repository"
        GitHub
        Review
        Merge
    end
    
    subgraph "Contributor Environment"
        Fork
        Implement
        Test
        PR
    end
```

Sources: [README.md:15-15]()

### Reporting Issues

If you encounter a problem with the decompiler or have a suggestion for improvement, you can report it through the GitHub issue tracker. The project maintainers encourage users to provide:

1. A clear description of the issue
2. Steps to reproduce the problem
3. Information about your environment (OS, version of the decompiler)
4. Sample bytecode files that demonstrate the issue (if applicable)

To report an issue, use the link provided in the README: [report any issues](https://github.com/marsinator358/luajit-decompiler-v2/issues/new).

Sources: [README.md:15-15]()

### Contributing Code

While no explicit contributing guidelines are provided in the repository, the standard open-source contribution process can be followed:

1. Fork the repository
2. Create a branch for your changes
3. Implement and test your changes
4. Submit a pull request

When contributing code, it's good practice to:

- Follow the existing code style
- Add appropriate comments
- Test your changes thoroughly
- Provide a clear description of what your change accomplishes

```mermaid
sequenceDiagram
    participant "Contributor" as C
    participant "GitHub" as G
    participant "Project Maintainer" as P
    
    C->>G: Fork repository
    C->>C: Create branch
    C->>C: Make changes
    C->>C: Test changes
    C->>G: Push changes
    C->>G: Create pull request
    G->>P: Notify of pull request
    P->>G: Review code
    P->>G: Request changes or approve
    alt Changes requested
        G->>C: Notify of requested changes
        C->>C: Make additional changes
        C->>G: Update pull request
        G->>P: Review again
    end
    P->>G: Merge pull request
    G->>C: Notify of merge
```

Sources: [.gitignore:1-402](), [.gitattributes:1-3]()

## Future Development

The project has several planned improvements identified in the README's TODO section:

### Current TODO Items

- Bytecode big endian support
- Improved decompilation logic for conditional assignments

These areas present good opportunities for contributors who want to help advance the project.

Sources: [README.md:17-21]()

## Technical References

The project documentation acknowledges the use of a boolean expression decompilation algorithm based on an academic paper:

"This project uses a boolean expression decompilation algorithm that is based on this paper: [www.cse.iitd.ac.in/~sak/reports/isec2016-paper.pdf](https://www.cse.iitd.ac.in/~sak/reports/isec2016-paper.pdf)"

When contributing to the condition building aspects of the decompiler, it may be helpful to review this academic reference.

Sources: [README.md:24-25]()

## Development Environment

The repository includes standard configuration files for Git and Visual Studio, indicating that the project is primarily developed using Visual Studio on Windows. Contributors should set up their development environment accordingly.

```mermaid
graph LR
    subgraph "Development Setup"
        VS["Visual Studio"] --> Project["LuaJIT Decompiler v2 Project"]
        Git["Git"] --> Project
    end
    
    subgraph "Version Control"
        Project --> GitIgnore[".gitignore
        (Standard VS/C++ exclusions)"]
        Project --> GitAttr[".gitattributes
        (Line ending normalization)"]
    end
    
    Project --> Build["Build Process"]
    Build --> Output["Decompiler Executable"]
```

Sources: [.gitignore:1-402](), [.gitattributes:1-3]()

## Relationship to Original Works

The LuaJIT Decompiler v2 is built upon the work of multiple projects, including:

1. LuaJIT - A Just-In-Time Compiler for Lua
2. Lua - The programming language

The copyright of these original works is acknowledged in the license, and the decompiler itself is designed to work with bytecode generated by LuaJIT.

```mermaid
graph TD
    Lua["Lua
    (Programming Language)"] --> LuaJIT["LuaJIT
    (JIT Compiler)"]
    
    LuaJIT --> Bytecode["LuaJIT Bytecode Files"]
    
    Bytecode --> Decompiler["LuaJIT Decompiler v2"]
    
    Decompiler --> Output["Decompiled Lua Source Code"]
```

Sources: [LICENSE:6-10](), [README.md:3-5]()
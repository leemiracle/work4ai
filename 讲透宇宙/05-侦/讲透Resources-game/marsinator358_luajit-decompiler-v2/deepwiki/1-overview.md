<!-- source: DeepWiki mcp.deepwiki.com · repo marsinator358/luajit-decompiler-v2 · page 1 Overview · fetched 2026-11-16 -->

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


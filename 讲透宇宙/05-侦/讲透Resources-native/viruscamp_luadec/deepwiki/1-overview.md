<!-- source: DeepWiki mcp.deepwiki.com · repo viruscamp/luadec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [ReadMe.md](ReadMe.md)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)

</details>



LuaDec is a Lua decompiler that converts compiled Lua bytecode back into readable Lua source code. It supports multiple Lua versions with its primary focus on Lua 5.1, and experimental support for Lua 5.2 and Lua 5.3.

This document provides a high-level introduction to the LuaDec project, its purpose, architecture, and main components. For installation and usage instructions, see [Installation & Usage](#1.2).

## Purpose and Functionality

LuaDec takes compiled Lua bytecode files (typically `.luac` files) as input and produces the equivalent Lua source code that, when compiled, would generate the same bytecode. This enables:

- Recovery of source code from compiled Lua modules
- Analysis of Lua programs where only bytecode is available
- Verification of compiled Lua code
- Educational insights into how Lua compiles and represents code

The decompiler works by analyzing the bytecode instructions, reconstructing the control flow, guessing variable names, and rebuilding expressions and statements that would produce equivalent code.

## Project History

LuaDec builds upon previous work:
- Originally based on Hisham Muhammad's luadec (for Lua 5.0.x)
- Further developed through LuaDec51 by Zsolt Sz. Sztupak for Lua 5.1
- Extended to provide experimental support for Lua 5.2 and 5.3

Sources: [ReadMe.md:4-7]()

## System Architecture

### High-Level Architecture Diagram

```mermaid
graph TD
    A["Lua Bytecode (.luac)"] --> B["LuaDec Core"]
    B --> C["Decompiled Lua Source"]
    
    subgraph "Core Decompilation Process"
        D["ProcessCode Function"] --> E["AST Builder"]
        E --> F["Expression System"]
        F --> G["Statement System"]
        H["Local Variable Guesser"] --> D
    end
    
    subgraph "Command-Line Tools"
        I["luadec (Main Decompiler)"]
        J["luaopswap (Opcode Swapper)"]
        K["luareplace (Function Replacer)"]
    end
    
    subgraph "Support Systems"
        L["Lua Compatibility Layer"]
        M["ChunkSpy (Bytecode Analyzer)"]
    end
    
    B --- D
    I --- B
    L --- B
```

Sources: [decompile.c:703-715](), [decompile.c:1-45]()

### Core Components and Data Flow

```mermaid
graph LR
    A["Lua Bytecode"] --> B["ProcessCode Function"]
    B --> C["Control Flow Analysis"]
    C --> D["Local Variable Resolution"]
    D --> E["Expression Construction"]
    E --> F["Statement Assembly"]
    F --> G["Source Code Generation"]
    
    subgraph "Key Data Structures"
        H["Function struct"] --- I["Proto struct"]
        J["Expression struct"] --- K["AstStatement struct"]
    end
    
    B --- H
    E --- J
    F --- K
```

Sources: [decompile.c:1038-1100](), [decompile.h:36-99]()

## Main Components

### Function Structure

The `Function` structure is the central data structure that maintains the state of the decompilation process. It contains:

- Reference to the Lua function prototype (`Proto* f`)
- Virtual registers (`R[]`) that track variables and expressions
- State tracking for tables, boolean operations, and control flow
- Abstract syntax tree (AST) components for the decompiled code
- Tracking for loops, breaks, and other control structures

Sources: [decompile.h:36-99]()

### Core Process Flow

1. **Bytecode Analysis**: The bytecode is loaded and analyzed instruction by instruction
2. **Control Flow Reconstruction**: Branches, loops, and conditions are identified
3. **Variable Resolution**: Local variable names are extracted or guessed
4. **Expression Building**: Register values are combined into expressions
5. **Statement Construction**: Expressions are organized into statements
6. **Code Generation**: The final decompiled source code is produced

Sources: [decompile.c:182-185]()

## Tools and Utilities

LuaDec provides several command-line tools:

| Tool | Description | Primary Function |
|------|-------------|------------------|
| luadec | Main decompiler | Converts Lua bytecode to source code |
| luaopswap | Opcode swapper | Modifies opcodes in Lua bytecode |
| luareplace | Function replacer | Replaces functions in Lua bytecode |

For detailed usage of these tools, see [Tools & Utilities](#3).

Sources: [ReadMe.md:29-57]()

## Lua Version Compatibility

LuaDec aims to support multiple Lua versions through a compatibility layer:

```mermaid
graph TD
    A["lua-compat.h"] --> B{"Lua Version"}
    B -->|"5.1"| C["Lua 5.1 Support"]
    B -->|"5.2"| D["Lua 5.2 Support (Experimental)"]
    B -->|"5.3"| E["Lua 5.3 Support (Experimental)"]
    
    C & D & E --> F["Common Decompiler Interface"]
    F --> G["Core Decompilation Logic"]
    
    subgraph "Version-Specific Handling"
        H["Instruction Set Differences"]
        I["API Variations"]
        J["Table Implementation Changes"]
    end
    
    C --- H & I & J
    D --- H & I & J
    E --- H & I & J
```

Sources: [decompile.c:15-18](), [ReadMe.md:4-6]()

## Basic Usage

LuaDec can be used in several ways:

- Decompile a Lua bytecode file: `luadec file.luac`
- Decompile a Lua source file (for testing): `luadec file.lua`
- Disassemble bytecode: `luadec -dis file.lua`
- Decompile specific nested functions: `luadec -f 0_1 file.lua`
- Compare decompiled functions with originals: `luadec -fc file.lua`

For comprehensive usage instructions, see [luadec Command-Line Interface](#3.1).

Sources: [ReadMe.md:29-57](), [bin/test-long.bat:1-42]()

## Development and Testing

The project includes a testing framework to verify the correctness of the decompilation process:

- Function comparison tests ensure the decompiled code matches the original
- Disassembly tests verify the correct interpretation of bytecode
- Nested function tests check proper handling of inner functions

For build instructions and testing procedures, see [Build System](#5) and [Testing & Verification](#6).

Sources: [bin/test-long.bat:1-42](), [.travis.yml:1-17]()

---


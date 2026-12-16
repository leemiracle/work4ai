# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [bin/issue41_gen_large_table.lua](bin/issue41_gen_large_table.lua)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)
- [luadec/disassemble.c](luadec/disassemble.c)
- [luadec/disassemble.h](luadec/disassemble.h)
- [luadec/expression.c](luadec/expression.c)
- [luadec/guess.c](luadec/guess.c)
- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)
- [luadec/proto.c](luadec/proto.c)
- [luadec/proto.h](luadec/proto.h)
- [luadec/statement.c](luadec/statement.c)
- [luadec/statement.h](luadec/statement.h)
- [test/issues/issue41_most_const_51.lua](test/issues/issue41_most_const_51.lua)
- [test/issues/issue42_function_local_scope.lua](test/issues/issue42_function_local_scope.lua)
- [test/issues/issue42_local_scope.lua](test/issues/issue42_local_scope.lua)
- [test/issues/issue43_local_func_as_upval.lua](test/issues/issue43_local_func_as_upval.lua)

</details>



This page provides a comprehensive overview of the LuaDec architecture, explaining the system's core components and how they interact to decompile Lua bytecode back into readable Lua source code. LuaDec supports multiple Lua versions (5.1, 5.2, and 5.3) through a cross-version compatibility layer, allowing it to handle the differences in bytecode formats and opcodes between versions.

For installation and usage instructions, see [Installation & Usage](#1.2).

## High-Level System Architecture

The LuaDec system is organized into several interconnected components that work together to analyze Lua bytecode and reconstruct equivalent source code. The following diagram shows the main components and their relationships:

```mermaid
graph TD
    A["Lua Bytecode"] --> B["LuaDec System"]
    B --> C["Decompiled Lua Source"]
    
    subgraph "Core Decompilation Process"
        D["ProcessCode - decompile.c"] --> |"Analyze instructions"| E["AST Builder"]
        E --> |"Create expressions"| F["Expression System"]
        F --> |"Build statements"| G["Statement System"]
        G --> |"Generate source"| H["StringBuffer Output"]
        
        I["Local Variable Guesser - guess.c"] --> D
        J["Proto Handler - proto.c/h"] --> D
        K["Lua Compatibility Layer"] --> D
    end
    
    subgraph "Command-Line Tools"
        L["luadec - Main Decompiler"]
        M["luaopswap - Opcode Swapper"]
        N["luareplace - Function Replacer"]
        O["disassemble.c - Bytecode Disassembler"]
    end
    
    L --> D
    M --> J
    N --> J
    O --> J
```

Sources: [luadec/decompile.c](), [luadec/statement.c](), [luadec/expression.c](), [luadec/guess.c](), [luadec/proto.c](), [luadec/luadec.c](), [luadec/luaopswap.c](), [luadec/luareplace.c](), [luadec/disassemble.c]()

## Core Components and Data Structures

LuaDec's architecture is centered around several key data structures that represent different aspects of Lua code:

```mermaid
classDiagram
    class Function {
        Proto* f
        int pc
        char* R[MAXARG_A]
        int Rprio[MAXARG_A]
        int Rtabl[MAXARG_A]
        int Rvar[MAXARG_A]
        AstStatement* funcBlock
        AstStatement* currStmt
        StringBuffer* decompiledCode
    }
    
    class AstStatement {
        StatementType type
        char* code
        List* sub
        int line
        AstStatement* parent
    }
    
    class LogicExp {
        LogicExp* parent
        LogicExp* next
        LogicExp* subexp
        char* op1
        char* op2
        OpCode op
        int dest
        int neg
    }
    
    class BoolOp {
        char* op1
        char* op2
        OpCode op
        int neg
        int pc
        int dest
    }
    
    class LoopItem {
        LoopItem* parent
        LoopItem* child
        StatementType type
        int prep
        int start
        int body
        int end
        int out
        AstStatement* block
    }

    Function --> AstStatement : "builds"
    Function --> LogicExp : "creates for conditionals"
    Function --> BoolOp : "stores in bools list"
    Function --> LoopItem : "tracks loops"
```

Sources: [luadec/decompile.h:36-99](), [luadec/statement.h:28-38](), [luadec/decompile.c:137-148](), [luadec/decompile.c:8-18](), [luadec/decompile.c:19-35]()

### Function Structure

The `Function` structure is the central data structure in the decompilation process. It maintains the state of the decompilation, including:

- The original bytecode (`Proto* f`)
- The program counter (`int pc`)
- Register values (`char* R[MAXARG_A]`)
- Register priorities (`int Rprio[MAXARG_A]`)
- Register tables (`int Rtabl[MAXARG_A]`)
- Register variables (`int Rvar[MAXARG_A]`)
- Abstract syntax tree nodes (`AstStatement* funcBlock`, `AstStatement* currStmt`)
- Output buffer (`StringBuffer* decompiledCode`)

This structure effectively maintains the state machine that tracks the decompilation process.

## Decompilation Process Flow

The decompilation process follows a multi-stage pipeline, starting with bytecode analysis and ending with source code generation:

```mermaid
flowchart TD
    A["Lua Bytecode Input"] --> B["ProcessCode Function"]
    B --> C["Parse Bytecode Instructions"]
    C --> D["Build Control Flow Graph"]
    D --> E["Resolve Local Variables"]
    E --> F["Construct Expressions"]
    F --> G["Build Statements"]
    G --> H["Generate Source Code"]
    H --> I["Decompiled Lua Source Output"]
    
    subgraph "Local Variable Analysis"
        J["Analyze Register Usage"] --> K["Guess Variable Names"]
        K --> L["Recreate Variable Scopes"]
    end
    
    subgraph "Expression Building"
        M["Decode Instructions"] --> N["Create Basic Expressions"]
        N --> O["Combine Into Complex Expressions"]
    end
    
    subgraph "Statement Assembly"
        P["Identify Control Structures"] --> Q["Build Statement Tree"]
        Q --> R["Nest Blocks Properly"]
    end
    
    E --> J
    F --> M
    G --> P
```

Sources: [luadec/decompile.c:182-570](), [luadec/guess.c:93-588](), [luadec/statement.c:46-278]()

The core of the decompilation happens in the `ProcessCode` function in [luadec/decompile.c](), which orchestrates the entire decompilation workflow. It:

1. Analyzes bytecode instructions one by one
2. Tracks register states and values
3. Identifies control flow structures (if/else, loops, etc.)
4. Builds expressions and statements
5. Assembles the final source code

## Key Algorithms

### Local Variable Guessing

One of the most critical parts of the decompilation process is the local variable guessing algorithm in [luadec/guess.c]():

```mermaid
flowchart TD
    A["Input: Proto Structure"] --> B["Analyze Register Usage Patterns"]
    B --> C["Track Register Assignment Points"]
    C --> D["Determine Variable Lifetimes"]
    D --> E["Create Local Variable Entries"]
    E --> F["Assign Meaningful Names"]
    F --> G["Output: Enhanced Proto with Locals"]
    
    H["For Each Instruction"] --> I["Track Which Registers Are Read"]
    I --> J["Track Which Registers Are Written"]
    J --> K["Determine Register Lifespans"]
    
    C --> H
```

Sources: [luadec/guess.c:93-95](), [luadec/guess.c:210-559]()

The variable guessing algorithm:

1. Analyzes the bytecode to determine when registers are assigned and used
2. Reconstructs the likely scopes of local variables
3. Creates appropriate `LocVar` entries in the Proto structure
4. Helps recreate the original variable structure of the code

### Boolean Expression Reconstruction

Boolean expressions are reconstructed using a specialized algorithm in `MakeBoolean` and related functions:

```mermaid
flowchart TD
    A["Input: List of BoolOp"] --> B["Analyze Jump Destinations"]
    B --> C["Build Logic Expression Tree"]
    C --> D["Reconstruct Complex Conditions"]
    D --> E["Handle Short-Circuit Evaluation"]
    E --> F["Output: LogicExp Tree"]
    
    G["For Each Boolean Operator"] --> H["Link Related Conditions"]
    H --> I["Build Expression Hierarchy"]
    I --> J["Apply Correct Operators"]
    
    C --> G
```

Sources: [luadec/decompile.c:345-544](), [luadec/decompile.c:137-148]()

The boolean expression reconstruction:

1. Takes conditional jumps in the bytecode
2. Reconstructs the logical expressions that would have produced those jumps
3. Handles complex nested conditions and short-circuit evaluation
4. Outputs a tree of logical expressions that can be converted to source code

## Control Flow Analysis

Control flow structures like loops and conditionals are identified and handled by the loop detection system:

```mermaid
flowchart TD
    A["Input: Function Structure"] --> B["Identify Jump Instructions"]
    B --> C["Analyze Jump Patterns"]
    C --> D["Build Loop Tree"]
    D --> E["Identify Loop Types"]
    E --> F["Output: Structured Control Flow"]
    
    G["LoopItem Creation"] --> H["Parent-Child Relationship"]
    H --> I["Determine Loop Boundaries"]
    I --> J["Generate Loop Statements"]
    
    D --> G
```

Sources: [luadec/decompile.c:146-197](), [luadec/decompile.c:632-692]()

The control flow analysis:

1. Identifies jump instructions and their destinations
2. Recognizes patterns corresponding to different control structures (while, repeat, for)
3. Builds a hierarchical tree of nested loops and conditionals
4. Maintains correct scope boundaries and nesting

## Statement Assembly System

The statement assembly system builds an abstract syntax tree (AST) from the expressions and control flow information:

```mermaid
classDiagram
    class AstStatement {
        StatementType type
        char* code
        List* sub
        int line
        AstStatement* parent
    }

    class StatementType {
        <<enumeration>>
        SIMPLE_STMT
        BREAK_STMT
        RETURN_STMT
        FUNCTION_STMT
        DO_STMT
        WHILE_STMT
        REPEAT_STMT
        FORLOOP_STMT
        TFORLOOP_STMT
        IF_STMT
        IF_THEN_STMT
        IF_ELSE_STMT
        JMP_DEST_STMT
    }

    AstStatement --> StatementType : "has type"
    AstStatement --> AstStatement : "has parent"
    AstStatement "1" --> "*" AstStatement : "contains in sub"
```

Sources: [luadec/statement.h:9-24](), [luadec/statement.h:28-38](), [luadec/statement.c:46-72]()

The statement system:

1. Creates different types of statements based on the decompiled instructions
2. Builds a hierarchical structure of nested statements
3. Handles special cases like breaks, returns, and jumps
4. Provides methods for printing the final source code

## Cross-Version Compatibility

LuaDec supports multiple Lua versions through a compatibility layer:

```mermaid
flowchart TD
    A["Input: Lua Bytecode"] --> B["Detect Lua Version"]
    B --> C{Version?}
    C -->|"5.1"| D["Use Lua 5.1 Opcodes"]
    C -->|"5.2"| E["Use Lua 5.2 Opcodes"]
    C -->|"5.3"| F["Use Lua 5.3 Opcodes"]
    D --> G["Common Decompilation Process"]
    E --> G
    F --> G
    G --> H["Output: Lua Source Code"]
    
    I["lua-compat.h"] --> J["Abstract Version Differences"]
    J --> K["Provide Common Interface"]
    K --> G
```

Sources: [luadec/luadec.c:257-288](), [luadec/lua-compat.h]()

The compatibility layer:

1. Detects the Lua version of the input bytecode
2. Provides appropriate opcode definitions and handling for that version
3. Abstracts away version-specific differences in bytecode formats
4. Enables a common decompilation pipeline across versions

## Command-Line Tools

LuaDec provides three main command-line tools:

```mermaid
graph TD
    A["Lua Bytecode"] --> B["luadec"]
    A --> C["luaopswap"]
    A --> D["luareplace"]
    
    B --> E["Decompiled Lua Source"]
    C --> F["Modified Lua Bytecode"]
    D --> G["Patched Lua Bytecode"]
    
    subgraph "luadec Tool"
        H["Load Bytecode"] --> I["Process Functions"]
        I --> J["Generate Source"]
    end
    
    subgraph "luaopswap Tool"
        K["Load Bytecode"] --> L["Map Opcodes"]
        L --> M["Swap Instructions"]
    end
    
    subgraph "luareplace Tool"
        N["Load Source & Target"] --> O["Extract Functions"]
        O --> P["Replace Functions"]
    end
```

Sources: [luadec/luadec.c](), [luadec/luaopswap.c](), [luadec/luareplace.c]()

### luadec

The main decompiler tool that converts Lua bytecode to source code. It:
- Loads and parses Lua bytecode files
- Processes each function in the bytecode
- Applies the decompilation algorithms
- Outputs readable Lua source code

### luaopswap

A utility for manipulating opcodes in Lua bytecode. It:
- Takes a mapping between opcodes
- Swaps opcodes in the bytecode according to the mapping
- Useful for dealing with obfuscated bytecode

### luareplace

A tool for replacing functions in Lua bytecode. It:
- Takes source and destination functions
- Replaces the destination function with the source
- Preserves the bytecode structure
- Useful for patching or modifying Lua bytecode without recompiling

## Data Flow in the Decompilation Process

The following diagram illustrates the data flow during the decompilation process:

```mermaid
flowchart LR
    A["Proto Structure"] --> B["Function State"]
    B --> C["Register Tracking"]
    C --> D["Expression Building"]
    D --> E["Statement Assembly"]
    E --> F["AST Construction"]
    F --> G["Source Generation"]
    
    H["Bytecode Instructions"] --> I["Instruction Analysis"]
    I --> J["Control Flow Graph"]
    J --> K["Local Variable Information"]
    
    B --> H
    I --> C
    J --> E
    K --> B
```

Sources: [luadec/decompile.c:1038-1065](), [luadec/decompile.c:720-781]()

The decompilation process maintains state in the `Function` structure, tracking:

1. Register values and their sources
2. Control flow information (loops, conditions)
3. Variables and their scopes
4. Expression and statement structures

This state is continually updated as the bytecode is processed, eventually resulting in a complete AST that can be converted to source code.

## Summary

LuaDec employs a sophisticated multi-stage process to transform Lua bytecode back into readable source code:

1. **Bytecode Analysis**: Parses and interprets Lua bytecode instructions
2. **Register Tracking**: Follows the flow of values through virtual registers
3. **Variable Recovery**: Attempts to restore original local variable names and scopes
4. **Control Flow Reconstruction**: Rebuilds loops, conditionals, and other control structures
5. **Expression Building**: Reconstructs expressions from register operations
6. **Statement Assembly**: Groups expressions into meaningful statements
7. **Source Generation**: Produces formatted Lua source code

The modular architecture allows for different components to be improved or extended independently, and the cross-version compatibility layer enables handling of different Lua versions.

Sources: [luadec/decompile.c](), [luadec/statement.c](), [luadec/guess.c](), [luadec/proto.c](), [luadec/luadec.c]()

---

# Page: Installation & Usage

# Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/Makefile](luadec/Makefile)
- [luadec/expression.h](luadec/expression.h)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



This page covers the installation process and basic usage of the LuaDec suite of tools. It provides step-by-step instructions for building LuaDec on Linux/Unix and Windows platforms, as well as comprehensive documentation of the command-line options and usage patterns for each of the tools. For information about the internal architecture of the decompilation system, see [Core Decompilation System](#2).

## Overview of LuaDec Tools

LuaDec consists of three main command-line tools that serve different purposes within the decompilation workflow:

```mermaid
graph LR
    A["Lua Bytecode (.luac)"] --> B["LuaDec Tools"]
    B --> C1["luadec<br/>(Main Decompiler)"]
    B --> C2["luaopswap<br/>(Opcode Swapper)"]
    B --> C3["luareplace<br/>(Function Replacer)"]
    C1 --> D1["Decompiled<br/>Lua Source (.lua)"]
    C2 --> D2["Modified<br/>Bytecode"]
    C3 --> D3["Modified<br/>Bytecode"]
    
    style A fill:white
    style B fill:white
    style C1 fill:white
    style C2 fill:white
    style C3 fill:white
    style D1 fill:white
    style D2 fill:white
    style D3 fill:white
```

Sources: [ReadMe.md:30-48]()

## Installation

LuaDec supports Lua 5.1 (full support), as well as Lua 5.2 and 5.3 (experimental support). The installation process varies slightly depending on your platform and which Lua version you want to target.

### Prerequisites

Before installing LuaDec, you need to ensure you have:

1. Git (to clone the repository)
2. A C compiler (GCC on Linux/Unix, Visual Studio on Windows)
3. Make (for Linux/Unix builds)

### Linux/Unix Installation

To build LuaDec on Linux/Unix systems:

1. Clone the repository and initialize the Lua submodule:

```
git clone https://github.com/viruscamp/luadec
cd luadec
git submodule update --init lua-5.1
```

2. Build the Lua library:

```
cd lua-5.1
make linux
cd ..
```

3. Build the LuaDec tools:

```
cd luadec
make LUAVER=5.1
```

To build for a different Lua version (5.2 or 5.3), replace "5.1" with the desired version in the commands above.

Sources: [ReadMe.md:11-23](), [luadec/Makefile:1-50]()

### Windows Installation

For Windows systems, LuaDec provides Visual Studio project files:

1. Clone the repository and initialize the Lua submodule:

```
git clone https://github.com/viruscamp/luadec
cd luadec
git submodule update --init lua-5.1
```

2. Open the appropriate solution file in Visual Studio:
   - Use `vcproj-5.1/luadec.sln` for Lua 5.1
   - Use `vcproj-5.2/luadec.sln` for Lua 5.2
   - Use `vcproj-5.3/luadec.sln` for Lua 5.3

3. Build the solution using Visual Studio

The build system architecture is illustrated below:

```mermaid
graph TB
    subgraph "Build System"
        A["Source Code"] --> B["Build Process"]
        B --> C["Executables"]
        
        subgraph "Linux/Unix Build"
            D["Makefile"]
            E["make LUAVER=5.1"]
            F["make LUAVER=5.2"]
            G["make LUAVER=5.3"]
        end
        
        subgraph "Windows Build"
            H["Visual Studio Projects"]
            I["vcproj-5.1/luadec.sln"]
            J["vcproj-5.2/luadec.sln"]
            K["vcproj-5.3/luadec.sln"]
        end
    end
    
    D --> E & F & G
    H --> I & J & K
    
    E & F & G & I & J & K --> B
```

Sources: [ReadMe.md:24-26](), [vcproj-5.1/luadec.vcproj:1-279](), [vcproj-5.2/luadec.vcproj:1-279](), [vcproj-5.3/luadec.vcproj:1-279]()

## Usage

### LuaDec (Main Decompiler)

The primary tool, `luadec`, decompiles Lua bytecode files (`.luac`) back into readable Lua source code (`.lua`). It can also be used to decompile Lua source files for testing and comparison purposes.

#### Basic Usage

```
luadec [options] filename.luac
```

#### Command-Line Options

| Option | Description |
|--------|-------------|
| `-dis` | Disassemble instead of decompile |
| `-pn` | Print nested functions structure |
| `-f <name>` | Decompile only specific nested function |
| `-ns` | Do not process sub-functions |
| `-fc` | Perform instruction-by-instruction comparison for each function |
| `-h` | Display help and all available options |

Sources: [ReadMe.md:30-48]()

### LuaOpSwap (Opcode Swapper)

The `luaopswap` tool allows for manipulation of Lua opcodes in bytecode files. This can be useful for tweaking bytecode before decompilation or for analyzing bytecode structures.

```
luaopswap [options] filename.luac
```

### LuaReplace (Function Replacer)

The `luareplace` tool is used to replace functions in Lua bytecode files. This utility is helpful when you need to modify specific functions without recompiling the entire file.

```
luareplace source.lua destination.lua function_name
```

## Usage Workflow

The following diagram illustrates the typical workflow when using the LuaDec tools:

```mermaid
flowchart TD
    A["Lua File (.lua/.luac)"] --> B{"File Type?"}
    
    B -->|"Bytecode (.luac)"| C["luadec"]
    B -->|"Source (.lua)"| D["luadec (test mode)"]
    
    C --> E["View Nested Functions"]
    C --> F["Decompile Full File"]
    C --> G["Decompile Specific Function"]
    C --> H["Disassemble"]
    
    E --> I["luadec -pn file.luac"]
    F --> J["luadec file.luac"]
    G --> K["luadec -f 0_1 file.luac"]
    H --> L["luadec -dis file.luac"]
    
    subgraph "Advanced Tools"
        M["Modify Opcodes"] --> N["luaopswap file.luac"]
        O["Replace Functions"] --> P["luareplace source.lua dest.lua function"]
    end
```

Sources: [ReadMe.md:30-58](), [bin/test-long.bat:1-42]()

## Usage Examples

### Decompiling a Lua Binary File

```
luadec example.luac
```

This will decompile the Lua bytecode file `example.luac` and output the source code to the console.

### Decompiling a Lua Source File (For Testing)

```
luadec example.lua
```

This will compile the Lua source file `example.lua` into bytecode and then decompile it back, which is useful for testing the accuracy of the decompilation process.

### Disassembling a Lua File

```
luadec -dis example.lua
```

This will output a disassembly of the bytecode instructions rather than decompiling to source code.

### Viewing Nested Function Structure

```
luadec -pn example.lua
```

Output example:
```
0
  0_0
    0_0_0
  0_1
```

This shows the nested function structure where `0` is the main function, `0_0` and `0_1` are first-level nested functions, and `0_0_0` is a second-level nested function.

### Decompiling a Specific Nested Function

```
luadec -f 0_1 example.lua
```

This will decompile only the function `0_1` from the file.

### Function Comparison

```
luadec -fc example.lua
```

This performs an instruction-by-instruction comparison between the original code and the decompiled code, which is useful for verifying the accuracy of the decompilation.

Sources: [ReadMe.md:30-58](), [bin/test-long.bat:1-42]()

## Command-Line Options Reference Table

The following table provides a comprehensive reference for all command-line options available in the LuaDec tools:

| Tool | Option | Description |
|------|--------|-------------|
| luadec | `-dis` | Disassemble the Lua file instead of decompiling |
| luadec | `-pn` | Print nested functions structure |
| luadec | `-f <name>` | Decompile only specific nested function |
| luadec | `-ns` | Do not process sub-functions |
| luadec | `-fc` | Perform instruction-by-instruction comparison |
| luadec | `-h` | Display help information |
| luaopswap | (varies) | Manipulate opcodes in Lua bytecode |
| luareplace | (source) (dest) (function) | Replace function in bytecode |

Sources: [ReadMe.md:30-58](), [bin/test-long.bat:1-42]()

## Troubleshooting

If you encounter issues with the decompilation process, try the following:

1. For functions that fail to decompile, use the `-dis` option to view the bytecode instructions
2. Use the `-fc` option to identify specific instructions that cause issues
3. For specific functions, use the `-f` option to focus on just that function

For more complex decompilation challenges, refer to the [Core Decompilation System](#2) documentation for details on how the decompilation process works.

Sources: [ReadMe.md:49-58](), [bin/test-long.bat:1-42]()

---

# Page: Core Decompilation System

# Core Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)

</details>



The Core Decompilation System is the heart of luadec, responsible for converting Lua bytecode back into readable Lua source code. This document explains the architecture, components, and processes involved in the decompilation of Lua bytecode. It focuses specifically on the internal mechanisms that analyze bytecode instructions and rebuild them into a syntactically correct and logically equivalent Lua source representation.

For installation and usage information, see [Installation & Usage](#1.2). For a high-level overview of the entire system, see [Architecture Overview](#1.1).

## System Architecture

The Core Decompilation System consists of several interconnected components that work together to transform Lua bytecode into source code. At its center is the `ProcessCode` function, which orchestrates the entire decompilation process.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Decompilation System"
        A["ProcessCode Function"] --> B["Control Flow Analysis"]
        B --> C["AST Builder"]
        C --> D["Expression System"]
        D --> E["Statement System"]
        E --> F["Source Code Generator"]
        
        G["Local Variable Guesser"] --> B
        H["Boolean Expression Builder"] --> D
        I["Table Handler"] --> D
        J["Loop Structure Analyzer"] --> C
    end
    
    K["Lua Bytecode Input"] --> A
    A --> L["Decompiled Source Output"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J component;
```

Sources: [luadec/decompile.c:1785-1645](), [luadec/decompile.h:182-183]()

### Component Responsibilities

| Component | Responsibility | Key Functions |
|-----------|----------------|---------------|
| ProcessCode Function | Main orchestrator of decompilation | `ProcessCode()` |
| Control Flow Analysis | Identifies loops, conditionals, and jumps | `GetJmpAddr()`, `NewLoopItem()` |
| AST Builder | Constructs abstract syntax tree | `MakeBlockStatement()`, `RawAddAstStatement()` |
| Expression System | Builds expressions from bytecode operations | `MakeBoolean()`, `PrintTable()` |
| Statement System | Assembles statements from expressions | `AddStatement()`, `RawAddStatement()` |
| Local Variable Guesser | Infers variable names and scopes | `GetLocVarIndex()`, `DeclareLocals()` |
| Source Code Generator | Produces final Lua source | `PrintFunction()` |

Sources: [luadec/decompile.c:1784-1353](), [luadec/decompile.c:718-700](), [luadec/decompile.c:626-630]()

## Decompilation Process

The decompilation process transforms Lua bytecode into source code through several distinct phases. The system uses a symbol-tracking approach where it maintains the state of each register and constructs higher-level representations as it processes bytecode instructions.

### Decompilation Flow Diagram

```mermaid
flowchart TD
    A["Initialize Function Context"] --> B["First Pass: Build Loop Tree"]
    B --> C["Second Pass: Process Instructions"]
    C --> D["Construct Expressions"]
    D --> E["Build Statements"]
    E --> F["Generate Source Code"]
    
    C --> G["Handle Special Instructions"]
    G --> H["Table Construction"]
    G --> I["Function Calls"]
    G --> J["Control Flow"]
    H & I & J --> D
    
    subgraph "Register Tracking"
        K["Register Allocation"]
        L["Variable Declaration"]
        M["Register State Maintenance"]
    end
    
    K & L & M <--> C
```

Sources: [luadec/decompile.c:1784-1983](), [luadec/decompile.c:1984-2155]()

### Key Steps in Decompilation

1. **Initialization**: A new `Function` structure is created to track the decompilation state.
   ```
   Function* F = NewFunction(f);
   ```

2. **First Pass (Build Loop Tree)**: The system scans all instructions to identify control flow structures.
   ```
   for (pc = n - 1; pc >= 0; pc--) {
       // Identify loops, conditionals, and jumps
   }
   ```

3. **Second Pass (Process Instructions)**: Each instruction is processed sequentially.
   ```
   for (pc = 0; pc < n; pc++) {
       // Process each instruction
   }
   ```

4. **Register Tracking**: Throughout processing, the system maintains the state of each register.
   ```
   AssignReg(F, a, value, priority, mayTest);
   ```

5. **AST Construction**: Instructions are converted into an Abstract Syntax Tree representation.
   ```
   RawAddAstStatement(F, stmt);
   ```

6. **Source Generation**: The AST is converted to readable Lua source code.
   ```
   PrintFunction(F);
   ```

Sources: [luadec/decompile.c:1038-1064](), [luadec/decompile.c:1784-1973](), [luadec/decompile.c:1984-2155](), [luadec/decompile.c:1336-1353]()

## Key Data Structures

The decompilation process relies on several key data structures that represent different aspects of the code being analyzed.

### Function Structure

The `Function` structure is the core data structure that maintains the state during decompilation.

```mermaid
classDiagram
    class Function {
        +Proto* f
        +int pc
        +char* R[MAXARG_A]
        +int Rprio[MAXARG_A]
        +int Rtabl[MAXARG_A]
        +int Rvar[MAXARG_A]
        +int Rpend[MAXARG_A]
        +LoopItem* loop_tree
        +LoopItem* loop_ptr
        +List tables
        +List breaks
        +List continues
        +List bools
        +AstStatement* funcBlock
        +AstStatement* currStmt
        +StringBuffer* decompiledCode
    }
```

Sources: [luadec/decompile.h:36-99](), [luadec/decompile.c:1038-1064]()

### LoopItem Structure

The `LoopItem` structure represents a loop or control flow construct in the code.

```mermaid
classDiagram
    class LoopItem {
        +LoopItem* parent
        +LoopItem* child
        +LoopItem* prev
        +LoopItem* next
        +StatementType type
        +int prep
        +int start
        +int body
        +int end
        +int out
        +AstStatement* block
    }
```

Sources: [luadec/decompile.h:19-35](), [luadec/decompile.c:146-165]()

### LogicExp Structure

The `LogicExp` structure represents a logical expression or condition.

```mermaid
classDiagram
    class LogicExp {
        +LogicExp* parent
        +LogicExp* next
        +LogicExp* prev
        +LogicExp* subexp
        +int is_chain
        +char* op1
        +char* op2
        +OpCode op
        +int dest
        +int neg
    }
```

Sources: [luadec/decompile.h:136-148](), [luadec/decompile.c:222-248]()

### Register State Tracking

The system tracks register states through several arrays in the `Function` structure:

- **R[MAXARG_A]**: Current value in each register
- **Rprio[MAXARG_A]**: Priority of operation that stored the value
- **Rtabl[MAXARG_A]**: Whether register holds a table
- **Rvar[MAXARG_A]**: Whether register represents a local variable
- **Rpend[MAXARG_A]**: Whether register has pending code to be flushed

Sources: [luadec/decompile.h:44-57](), [luadec/decompile.c:727-781]()

## Control Flow Analysis

One of the most complex aspects of decompilation is reconstructing control flow structures like loops, conditionals, and function calls from linear bytecode.

### Loop Detection and Reconstruction

The system identifies loop structures through a multi-pass approach:

1. First pass identifies jump targets and potential loop boundaries
2. Second pass builds a tree of nested loop structures
3. During instruction processing, loops are reconstructed into while, repeat, and for constructs

```mermaid
graph TD
    A["Identify Jump Targets"] --> B["Build Loop Tree"]
    B --> C["Process Loops During Execution"]
    C --> D["Generate Loop Statements"]
    
    subgraph "Loop Types"
        E["WHILE_STMT"]
        F["REPEAT_STMT"]
        G["FORLOOP_STMT"]
        H["TFORLOOP_STMT"]
    end
    
    C --> E & F & G & H
    E & F & G & H --> D
```

Sources: [luadec/decompile.c:146-165](), [luadec/decompile.c:1895-1970](), [luadec/decompile.c:2102-2150]()

### Boolean Expression Construction

Boolean expressions require special handling as they often span multiple instructions and involve complex control flow:

1. Identify test operations and their targets
2. Build boolean operation chains
3. Construct logical expressions from these chains
4. Output expressions as conditions for if statements or loops

```mermaid
flowchart TD
    A["Collect Boolean Operations"] --> B["MakeBoolean()"]
    B --> C["Build Expression Tree"]
    C --> D["PrintLogicExp()"]
    D --> E["Generate Code"]
    
    subgraph "Expression Operators"
        F["AND"]
        G["OR"]
        H["NOT"]
        I["Comparisons (EQ, LT, LE)"]
    end
    
    C --> F & G & H & I
```

Sources: [luadec/decompile.c:345-544](), [luadec/decompile.c:546-585](), [luadec/decompile.c:304-319]()

## Expression and Statement Generation

The system builds expressions and statements incrementally as it processes bytecode instructions.

### Expression Building Process

Expressions are built from register values and operations:

```mermaid
flowchart LR
    A["Register Values"] --> B["Basic Expressions"]
    B --> C["Compound Expressions"]
    D["Constants"] --> B
    E["Operations"] --> C
    
    subgraph "Expression Types"
        F["Function Calls"]
        G["Table Access"]
        H["Arithmetic/Logic"]
        I["Concatenation"]
    end
    
    C --> F & G & H & I
```

Sources: [luadec/decompile.c:727-781](), [luadec/decompile.c:1132-1177]()

### Statement Construction

Statements are assembled from expressions based on the instruction type:

1. Assignment statements from MOVE, LOADK instructions
2. If statements from test and jump instructions
3. Loop statements from loop-related instructions
4. Return statements from RETURN instructions

Statements are added to the AST structure through the `AddStatement` and `RawAddStatement` functions.

Sources: [luadec/decompile.c:704-715](), [luadec/decompile.c:626-630](), [luadec/decompile.c:587-693]()

## Table Handling

Lua tables require special handling during decompilation.

### Table Construction Process

```mermaid
flowchart TD
    A["NEWTABLE Instruction"] --> B["StartTable()"]
    B --> C["Track Table in Registers"]
    C --> D1["SETLIST Instructions"]
    C --> D2["SETTABLE Instructions"]
    D1 & D2 --> E["Complete Table Structure"]
    E --> F["PrintTable()"]
    F --> G["Generate Table Literal"]
    
    subgraph "Table Components"
        H["Array Part"]
        I["Hash Part"]
    end
    
    E --> H & I
```

Sources: [luadec/decompile.c:787-897](), [luadec/decompile.c:911-930](), [luadec/decompile.c:932-988]()

## Local Variable Management

The system attempts to reconstruct local variable declarations and scopes from the bytecode.

### Variable Declaration and Tracking

```mermaid
flowchart TD
    A["Identify Variable Declarations"] --> B["DeclareLocals()"]
    B --> C["Track Variable Scope"]
    C --> D["ReleaseLocals()"]
    
    E["Function Parameters"] --> F["Initial Register Assignment"]
    F --> G["Variable Name Resolution"]
    G --> H["Generate Local Declarations"]
```

Sources: [luadec/decompile.c:1214-1331](), [luadec/decompile.c:1178-1213](), [luadec/decompile.c:1112-1131]()

## Integration with Other Systems

The Core Decompilation System interfaces with other components of the luadec project.

### System Integration Diagram

```mermaid
graph TD
    subgraph "Core Decompilation System"
        A["ProcessCode()"]
    end
    
    subgraph "Command Line Tools"
        B["luadec"]
        C["luaopswap"]
        D["luareplace"]
    end
    
    subgraph "Support Systems"
        E["Proto Handler"]
        F["Lua Compatibility Layer"]
        G["ChunkSpy"]
    end
    
    B --> A
    A --> E
    A --> F
    G --> A
```

Sources: [luadec/decompile.c:1784-1983](), [luadec/decompile.h:182-183]()

## Conclusion

The Core Decompilation System is a complex mechanism that employs sophisticated analysis techniques to reconstruct Lua source code from bytecode. By maintaining register states, building AST representations, and carefully analyzing control flow, it produces human-readable source code that closely resembles the original code.

For more detailed information about specific components, see:
- [ProcessCode Function](#2.1)
- [AST Builder](#2.2)
- [Expression System](#2.3)
- [Statement System](#2.4)
- [Local Variable Guessing](#2.5)

---

# Page: ProcessCode Function

# ProcessCode Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)

</details>



The ProcessCode function is the core decompilation engine within the luadec system, responsible for transforming Lua bytecode (Proto structures) into human-readable Lua source code. It processes a single Lua function prototype at a time, handling both the main function and any nested functions contained within it. For information about the overall decompilation process, see [Core Decompilation System](#2).

## Purpose and Function Signature

```c
char* ProcessCode(Proto* f, int indent, int func_checking, char* funcnumstr)
```

The ProcessCode function takes four parameters:
- `Proto* f`: Pointer to the Lua function prototype containing bytecode to decompile
- `int indent`: Indentation level for the output code
- `int func_checking`: Flag to control function validation
- `char* funcnumstr`: String identifier for the current function (used for debugging and naming)

It returns a dynamically allocated string containing the decompiled Lua source code.

Sources: [luadec/decompile.h:182](), [luadec/decompile.c:1782-1784]()

## Multi-Pass Decompilation Algorithm

The ProcessCode function implements a multi-pass algorithm to reconstruct Lua source code from bytecode:

### Processing Flow Diagram

```mermaid
flowchart TD
    A["Input: Lua Bytecode (Proto)"] --> B["Initialization"]
    B --> C["Fix Local Names"]
    C --> D["First Pass: Bottom-Up\nControl Flow Analysis"]
    D --> E["Build Loop Tree"]
    E --> F["Second Pass: Top-Down\nInstruction Processing"]
    F --> G["Output: Decompiled Lua Source"]
    
    subgraph "Initialization Phase"
        B1["Create Function Structure"] --> B2["Initialize Registers"]
        B2 --> B3["Setup Function Parameters"]
    end
    
    subgraph "First Pass Details"
        D1["Scan Instructions Bottom-Up"] --> D2["Identify Control Structures"]
        D2 --> D3["Build Loop Tree Structure"]
        D3 --> D4["Mark Jump Destinations"]
    end
    
    subgraph "Second Pass Details"
        F1["Process Instructions Sequentially"] --> F2["Track Register Values"]
        F2 --> F3["Build Expressions & Statements"]
        F3 --> F4["Handle Control Structures"]
    end
    
    B --> B1
    D --> D1
    F --> F1
```

Sources: [luadec/decompile.c:1782-1981](), [luadec/decompile.c:1982-2074]()

## Initialization Phase

The ProcessCode function begins by initializing the decompilation state:

1. Creates a new `Function` structure to maintain state during decompilation
2. Initializes tracking for variables, registers, and control flow
3. Sets up function parameters in registers
4. Fixes local variable names using `FixLocalNames`
5. Creates function header comments

```mermaid
flowchart LR
    A["Proto* f"] --> B["NewFunction()"]
    B --> C["Function* F"]
    C --> D1["Initialize Registers (F->R)"]
    C --> D2["Initialize Control Flow (F->loop_tree)"]
    C --> D3["Initialize Variable Tracking (F->vpend, F->tpend)"]
    C --> D4["Setup Function Parameters"]
    C --> D5["Fix Local Names"]
```

Sources: [luadec/decompile.c:1782-1833]()

## Function State Management

The decompilation process maintains state through the `Function` structure, which contains:

| Component | Purpose |
|-----------|---------|
| `Proto* f` | Original Lua function prototype with bytecode |
| `int pc` | Current program counter during processing |
| `char* R[MAXARG_A]` | Register values as strings |
| `int Rprio[MAXARG_A]` | Operation priorities for registers |
| `int Rtabl[MAXARG_A]` | Flags indicating if register holds a table |
| `int Rvar[MAXARG_A]` | Flags indicating if register is a variable |
| `int Rpend[MAXARG_A]` | Flags indicating pending operations |
| `LoopItem* loop_tree` | Hierarchical structure of control flow |
| `AstStatement* funcBlock` | AST root for the function |
| `AstStatement* currStmt` | Current statement being built |
| `StringBuffer* decompiledCode` | Buffer for final output |

Sources: [luadec/decompile.h:36-99]()

## First Pass: Control Flow Analysis

The first pass through the bytecode analyzes control flow structures from bottom to top (end to beginning):

```c
for (pc = n - 1; pc >= 0; pc--) {
    // Analyze instruction at pc
    // Identify loops, conditionals, jumps
    // Build control flow structures
}
```

This pass:

1. Identifies jump instructions and destinations
2. Detects loop structures (WHILE, REPEAT, FOR, TFOR)
3. Builds a hierarchical tree of nested control structures
4. Maps each instruction to its containing control structure

```mermaid
classDiagram
    class LoopItem {
        StatementType type
        int prep
        int start
        int body
        int end
        int out
        LoopItem* parent
        LoopItem* child
        LoopItem* next
        AstStatement* block
    }
    
    LoopItem "1" *-- "0..n" LoopItem : contains
    
    note for LoopItem "Loop types:\n- WHILE_STMT\n- REPEAT_STMT\n- FORLOOP_STMT\n- TFORLOOP_STMT\n- FUNCTION_STMT"
```

Sources: [luadec/decompile.c:1851-1980](), [luadec/decompile.h:19-35]()

## Second Pass: Instruction Processing

The second pass processes instructions sequentially from top to bottom, converting bytecode to source code:

```c
for (pc = 0; pc < n; pc++) {
    // Get instruction at pc
    // Update current position in loop tree
    // Declare/release local variables
    // Process instruction based on opcode
    // Build appropriate statements
}
```

This pass:

1. Tracks the current control structure context
2. Manages local variable declarations and scopes
3. Processes each instruction according to its opcode
4. Builds expressions and statements in the AST
5. Handles register assignments and operations

Sources: [luadec/decompile.c:1982-2621]()

## Opcode Processing

The ProcessCode function handles different Lua bytecode opcodes using a large switch statement:

```mermaid
flowchart TD
    A["Instruction i = code[pc]"] --> B["OpCode o = GET_OPCODE(i)"]
    B --> C{"switch(o)"}
    
    C -->|"OP_MOVE"| D1["Handle Register Move"]
    C -->|"OP_LOADK"| D2["Handle Load Constant"]
    C -->|"OP_LOADBOOL"| D3["Handle Load Boolean"]
    C -->|"OP_GETUPVAL"| D4["Handle Get Upvalue"]
    C -->|"OP_GETTABLE"| D5["Handle Table Access"]
    C -->|"OP_CALL"| D6["Handle Function Call"]
    C -->|"OP_JMP"| D7["Handle Jump/Branch"]
    C -->|"OP_FORLOOP"| D8["Handle For Loop"]
    
    D1 --> E["Update Register State"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    D7 --> F["Update Control Flow"]
    D8 --> F
    
    E --> G["Build Expressions"]
    F --> G
    G --> H["Generate Statements"]
```

Each opcode handler:
1. Interprets the instruction parameters
2. Updates the register state
3. Generates appropriate expressions or statements
4. Manages control flow when needed

Sources: [luadec/decompile.c:2154-2621]()

## Register and Variable Management

ProcessCode maintains a virtual machine-like state by tracking register values and variables:

1. **Register Tracking**:
   - Stores string representations of register values
   - Tracks variable assignments to registers
   - Manages register dependencies and priorities

2. **Variable Handling**:
   - Maps local variables to registers
   - Tracks variable declarations and scopes
   - Manages upvalues and global variables

```mermaid
flowchart TD
    A["Instruction Processing"] --> B{"Register or Variable?"}
    
    B -->|"Register"| C["Update Register Value"]
    C --> D["Track via F->R[reg]"]
    D --> E["Set PENDING flag"]
    
    B -->|"Variable"| F["Declare Variable"]
    F --> G["Set F->Rvar[reg]"]
    G --> H["Update Variable Scope"]
    
    E --> I["Output Assignment When Ready"]
    H --> I
```

Sources: [luadec/decompile.c:1082-1120](), [luadec/decompile.c:1096-1110](), [luadec/decompile.c:1213-1331]()

## Boolean Expression Construction

A complex part of ProcessCode is the reconstruction of boolean expressions from bytecode instructions. This involves:

1. Collecting boolean operations in a list
2. Building a tree of logical expressions
3. Handling complex conditional structures
4. Outputting proper Lua boolean expressions

The system uses the following components:

```mermaid
classDiagram
    class BoolOp {
        char* op1
        char* op2
        OpCode op
        int neg
        int pc
        int dest
    }
    
    class LogicExp {
        LogicExp* parent
        LogicExp* subexp
        LogicExp* next
        char* op1
        char* op2
        OpCode op
        int dest
        int neg
        int is_chain
    }
    
    BoolOp --> LogicExp : converted to
```

When test/comparison opcodes are encountered, they're collected in the Function's bools list. Later, these are processed by `MakeBoolean` and `WriteBoolean` to create proper conditional expressions.

Sources: [luadec/decompile.c:345-585](), [luadec/decompile.h:8-17](), [luadec/decompile.h:136-148]()

## Table Construction

ProcessCode reconstructs Lua tables from a series of bytecode instructions:

1. `OP_NEWTABLE` starts table construction
2. `OP_SETLIST` and related opcodes add elements
3. Tables are tracked through the `DecTable` structure

```mermaid
flowchart LR
    A["OP_NEWTABLE"] --> B["StartTable()"]
    B --> C["Track via F->tables"]
    C --> D["Process Table Elements"]
    D --> E1["Array Elements"]
    D --> E2["Keyed Elements"]
    E1 --> F["OP_SETLIST"]
    E2 --> G["OP_SETTABLE"]
    F --> H["PrintTable()"]
    G --> H
```

Sources: [luadec/decompile.c:787-897](), [luadec/decompile.h:101-118]()

## Statement Generation

As instructions are processed, ProcessCode generates statements using several helper functions:

1. `AddStatement` - Adds a new statement to the current block
2. `RawAddStatement` - Adds a statement without flushing pending operations
3. `DeclareLocalsAddStatement` - Adds local variable declarations

Each statement is represented by an `AstStatement` structure, which forms a tree of statements and blocks.

```mermaid
flowchart TD
    A["Process Instruction"] --> B{"Statement Type?"}
    
    B -->|"Simple"| C["Create Simple Statement"]
    B -->|"If/Then"| D["Create If Statement"]
    B -->|"Loop"| E["Create Loop Statement"]
    B -->|"Block"| F["Create Block Statement"]
    
    C --> G["AddStatement()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Update F->currStmt"]
```

Sources: [luadec/decompile.c:587-715]()

## Output Generation

The final output is generated by walking the AST and building the decompiled code:

1. `PrintFunction` traverses the function's statement tree
2. Format includes function parameters, body, and closing
3. Resulting string is returned as the function's output

Sources: [luadec/decompile.c:1336-1353]()

## Cross-Version Compatibility

ProcessCode handles different Lua versions (5.1, 5.2, 5.3) through conditional compilation:

```mermaid
flowchart TD
    A["ProcessCode"] --> B{"Lua Version?"}
    
    B -->|"5.1"| C["5.1 Specific Opcodes"]
    B -->|"5.2"| D["5.2 Specific Opcodes"]
    B -->|"5.3"| E["5.3 Specific Opcodes"]
    
    C --> F["Common Processing Logic"]
    D --> F
    E --> F
```

Different versions use different opcode sets and have different bytecode semantics that ProcessCode must handle appropriately.

Sources: [luadec/decompile.c:1880-1904](), [luadec/decompile.c:2183-2194](), [luadec/decompile.c:2266-2273]()

## Error Handling

ProcessCode includes extensive error handling to manage inconsistencies in the decompilation process:

1. Uses the `SET_ERROR` macro to report errors
2. Maintains state in the `error` variable
3. Uses `TRY` macro for potentially error-generating operations
4. Provides informative error messages in the output

Sources: [luadec/decompile.c:119-120](), [luadec/decompile.c:1507]()

## Integration with Other Components

ProcessCode interfaces with several other components in the luadec system:

```mermaid
flowchart TB
    A["ProcessCode"] --> B["AST Builder"]
    A --> C["Expression System"]
    A --> D["Statement System"]
    A --> E["Local Variable Guesser"]
    A --> F["Proto Handler"]
    
    B --> G["AST to Source"]
    C --> G
    D --> G
    
    G --> H["Decompiled Source"]
```

The function serves as the orchestrator of the decompilation process, utilizing these components to transform bytecode into source code.

Sources: [luadec/decompile.c:1782-2621]()

## Conclusion

The ProcessCode function is the central component of the luadec system, implementing a sophisticated multi-pass algorithm to reverse-engineer Lua bytecode into readable source code. It maintains complex state through the decompilation process, handling control flow structures, register tracking, variable management, and expression building to produce accurate decompiled output.

---

# Page: AST Builder

# AST Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)

</details>



The AST Builder component in LuaDec is responsible for constructing an Abstract Syntax Tree (AST) from Lua bytecode instructions. This is a critical step in the decompilation process, as it transforms linear bytecode instructions into a hierarchical representation of the program structure. The AST Builder works between the bytecode analysis phase (see [ProcessCode Function](#2.1)) and the expression/statement generation phases (see [Expression System](#2.3) and [Statement System](#2.4)).

## Core Data Structures

The AST Builder relies on several key data structures to represent different elements of the code structure.

### Logical Expression Representation

Logical expressions in the AST are built using the `LogicExp` structure, which forms a tree representing logical operations in the original code.

```mermaid
classDiagram
    class LogicExp {
        LogicExp* parent
        LogicExp* next
        LogicExp* prev
        LogicExp* subexp
        int is_chain
        char* op1
        char* op2
        OpCode op
        int dest
        int neg
    }
    LogicExp --> LogicExp : parent
    LogicExp --> LogicExp : next/prev
    LogicExp --> LogicExp : subexp
    note for LogicExp "Represents boolean/logical expressions\nlike 'a and b or c'"
```

Sources: [luadec/decompile.h:136-148](), [luadec/decompile.c:222-257]()

### Boolean Operations

Boolean operations are represented by the `BoolOp` structure, which captures information about a single boolean operation in the bytecode.

```mermaid
classDiagram
    class BoolOp {
        ListItem super
        char* op1
        char* op2
        OpCode op
        int neg
        int pc
        int dest
    }
    note for BoolOp "Represents a single boolean operation\nfrom bytecode instructions"
```

Sources: [luadec/decompile.h:8-17](), [luadec/decompile.c:994-1002]()

### Loop Structures

Loop constructs are tracked using the `LoopItem` structure, which maintains a tree of nested loops and their boundaries.

```mermaid
classDiagram
    class LoopItem {
        LoopItem* parent
        LoopItem* child
        LoopItem* prev
        LoopItem* next
        StatementType type
        int prep
        int start
        int body
        int end
        int out
        int indent
        AstStatement* block
    }
    LoopItem --> LoopItem : parent
    LoopItem --> LoopItem : child
    LoopItem --> LoopItem : next/prev
    LoopItem --> AstStatement : block
    note for LoopItem "Represents loop structures like\nwhile, repeat, for"
```

Sources: [luadec/decompile.h:19-35](), [luadec/decompile.c:146-165]()

### Function Context

The decompilation state is maintained in the `Function` structure, which holds all information about the function being decompiled, including registers, variables, and control flow structures.

```mermaid
flowchart TB
    subgraph "Function Structure"
        F["Function"]
        R["Registers (R)"]
        VAR["Variables (Rvar)"]
        PRIO["Priorities (Rprio)"]
        LOOP["Loop Tree"]
        AST["AST Statements"]
        BOOL["Boolean Operations"]
        TABLES["Tables"]
    end

    F --> R
    F --> VAR
    F --> PRIO
    F --> LOOP
    F --> AST
    F --> BOOL
    F --> TABLES
```

Sources: [luadec/decompile.h:37-99](), [luadec/decompile.c:1038-1092]()

## AST Construction Process

The AST construction process is incremental and follows the bytecode instructions in the order they would be executed.

### AST Building Pipeline

```mermaid
flowchart LR
    BC["Lua Bytecode"] --> PROC["ProcessCode"]
    PROC --> LOOP["Loop Structure\nAnalysis"]
    PROC --> BOOL["Boolean Expression\nConstruction"]
    PROC --> STMT["Statement\nGeneration"]
    
    LOOP --> TREE["Loop Tree\nConstruction"]
    BOOL --> LOGEXP["Logical Expression\nBuilding"]
    STMT --> AST["AST Construction"]
    
    TREE --> AST
    LOGEXP --> AST
    
    AST --> OUT["Decompiled Code"]
```

Sources: [luadec/decompile.c:1782-1982]()

### Control Flow Analysis

The AST Builder first analyzes the control flow of bytecode instructions to identify loops, conditionals, and jumps. This is crucial for reconstructing the structure of the original code.

```mermaid
flowchart TD
    JMP["Jump Instructions"] --> |"Analyze targets"| DEST["Jump Destinations"]
    COND["Conditional Instructions"] --> |"Build expression tree"| BOOL["Boolean Expressions"]
    LOOP["Loop Instructions"] --> |"Create loop items"| TREE["Loop Tree"]
    
    DEST --> |"Identify"| IF["If Statements"]
    DEST --> |"Identify"| WHILE["While Loops"]
    DEST --> |"Identify"| REPEAT["Repeat Loops"]
    DEST --> |"Identify"| FOR["For Loops"]
    
    BOOL --> IF
    TREE --> WHILE
    TREE --> REPEAT
    TREE --> FOR
```

Sources: [luadec/decompile.c:903-972](), [luadec/decompile.c:1782-1982]()

### AST Node Creation

Different types of AST nodes are created based on the bytecode instructions and their analysis:

1. **Boolean Expressions** - Created from test and comparison instructions
2. **Loop Structures** - Built from loop and jump instructions
3. **Block Statements** - Generated for code blocks and scopes
4. **Variable Declarations** - Created from register operations

The `RawAddAstStatement` function is responsible for adding statements to the AST:

Sources: [luadec/decompile.c:587-630]()

## Key Functions

### Boolean Expression Construction

The `MakeBoolean` function is central to building logical expressions from bytecode:

```mermaid
flowchart LR
    BOOL["BoolOp List"] --> |"MakeBoolean"| EXP["LogicExp Tree"]
    EXP --> |"WriteBoolean"| STR["String Representation"]
    STR --> |"OutputBoolean"| CODE["Boolean Code"]
    
    BOOL --> |"1. Find first/last ops"| RANGE["Expression Range"]
    RANGE --> |"2. Build initial node"| FIRST["First Expression Node"]
    FIRST --> |"3. Process remaining ops"| CHAIN["Expression Chain"]
    CHAIN --> |"4. Organize into tree"| EXP
```

Sources: [luadec/decompile.c:345-544](), [luadec/decompile.c:546-585]()

### Loop Tree Construction

The loop tree is built by analyzing jump instructions and their targets:

```mermaid
flowchart TD
    JMP["Jump Instructions"] --> |"Analyze target"| TARGET["Jump Target"]
    TARGET --> |"Compare with current position"| COND{"Jump direction?"}
    COND --> |"Forward"| FWD["Potential loop end"]
    COND --> |"Backward"| BWD["Potential loop start"]
    
    FWD --> |"NewLoopItem"| ITEM["Loop Item"]
    BWD --> |"NewLoopItem"| ITEM
    
    ITEM --> |"AddToLoopTree"| TREE["Loop Tree"]
```

Sources: [luadec/decompile.c:146-197](), [luadec/decompile.c:1782-1982]()

### Statement Generation

Statements are generated and added to the AST as bytecode is processed:

```mermaid
flowchart LR
    INSTR["Bytecode Instruction"] --> |"Analyze"| ACTION["Determine Action"]
    
    ACTION --> |"Variable assignment"| ASSIGN["AssignReg/AssignGlobalOrUpvalue"]
    ACTION --> |"Control flow"| FLOW["FlushBoolean/Loop handling"]
    ACTION --> |"Function call"| CALL["Process call/return"]
    
    ASSIGN --> |"RawAddStatement"| AST["Add to AST"]
    FLOW --> |"AddAstStatement"| AST
    CALL --> |"RawAddAstStatement"| AST
```

Sources: [luadec/decompile.c:625-715](), [luadec/decompile.c:1782-1982]()

## Integration with Other Systems

### AST Builder in the Decompilation Pipeline

The AST Builder sits between bytecode analysis and code generation:

```mermaid
flowchart LR
    subgraph "Decompilation Pipeline"
        direction LR
        BC["Lua Bytecode"] --> PROC["ProcessCode\ndecompile.c"]
        PROC --> AST["AST Builder\nast.c/decompile.c"]
        AST --> EXP["Expression System\nexpression.c"]
        EXP --> STMT["Statement System\nstatement.c"]
        STMT --> CODE["Decompiled Code"]
    end
    
    subgraph "AST Builder Components"
        direction TB
        LOGIC["Logical Expression\nBuilding"]
        LOOP["Loop Structure\nAnalysis"]
        BLOCK["Block Statement\nGeneration"]
        VAR["Variable Tracking"]
    end
    
    AST --- LOGIC
    AST --- LOOP
    AST --- BLOCK
    AST --- VAR
```

Sources: [luadec/decompile.c:1782-1982]()

### Register and Variable Tracking

The AST Builder tracks registers and variables throughout the decompilation process:

```mermaid
flowchart LR
    REG["Register Operations"] --> TRACK["Register Tracking"]
    TRACK --> PEND["Pending Assignments"]
    TRACK --> VAR["Variable Declarations"]
    
    VAR --> |"DeclareVariable"| AST["AST Variables"]
    PEND --> |"OutputAssignments"| AST
    
    LOCAL["Local Variables"] --> |"DeclareLocals"| AST
    UPVAL["Upvalues"] --> |"Direct Access"| AST
```

Sources: [luadec/decompile.c:717-781](), [luadec/decompile.c:1112-1130](), [luadec/decompile.c:1177-1330]()

## Challenges and Edge Cases

The AST Builder must handle several challenges when reconstructing the original code structure:

1. **Register Reuse** - The same register may be used for different variables
2. **Jump Resolution** - Determining the correct control flow from jumps
3. **Boolean Logic** - Reconstructing complex boolean expressions
4. **Local Variable Scoping** - Identifying variable scopes correctly
5. **Loop Nesting** - Properly nesting loops and control structures

To handle these challenges, the AST Builder uses techniques like:

- Symbolic execution to track register values
- Loop tree analysis to identify nested structures
- Boolean expression tree building for complex conditionals
- Variable release tracking for scope determination

Sources: [luadec/decompile.c:345-544](), [luadec/decompile.c:1177-1330]()

## Summary

The AST Builder component in LuaDec transforms Lua bytecode into an Abstract Syntax Tree by:

1. Analyzing control flow to identify loops, conditionals, and other structures
2. Building logical expressions from boolean operations
3. Tracking register values and variable assignments
4. Constructing a hierarchical representation of statements and blocks
5. Managing scope through variable declaration and release

This AST is then used by the Expression and Statement Systems to generate the final decompiled Lua code. The AST Builder acts as the bridge between the low-level bytecode analysis and the high-level code structure needed for readable source code generation.

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/Makefile](luadec/Makefile)
- [luadec/expression.c](luadec/expression.c)
- [luadec/expression.h](luadec/expression.h)
- [luadec/statement.c](luadec/statement.c)
- [luadec/statement.h](luadec/statement.h)
- [test/issues/issue41_most_const_51.lua](test/issues/issue41_most_const_51.lua)
- [test/issues/issue42_function_local_scope.lua](test/issues/issue42_function_local_scope.lua)
- [test/issues/issue42_local_scope.lua](test/issues/issue42_local_scope.lua)
- [test/issues/issue43_local_func_as_upval.lua](test/issues/issue43_local_func_as_upval.lua)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



## Purpose and Scope

The Expression System in luadec is responsible for representing Lua expressions during the decompilation process. It serves as the bridge between the AST Builder (see [AST Builder](#2.2)) and the Statement System (see [Statement System](#2.4)). This system defines the structure and types of expressions that can be represented, provides functions for creating and manipulating expressions, and manages their memory lifecycle.

The Expression System converts low-level bytecode operations into a hierarchical expression tree that can be more easily translated into readable Lua source code.

Sources: [luadec/expression.h:1-65](), [luadec/expression.c:1-115]()

## Expression Types Hierarchy

The Expression System categorizes expressions into several distinct types, which are defined in the `ExpressionType` enumeration in `expression.h`.

```mermaid
graph TD
    subgraph "Expression Type Hierarchy"
        E["Expression"] --> V["Variable Expressions"]
        E --> C["Constant Expressions"]
        E --> D["Definition Expressions"]
        E --> F["Function Call"]
        E --> O["Operation Expressions"]
        E --> T["Table Access"]
        
        V --> LV["LOCAL_VAR<br>(Local Variables)"]
        V --> GV["GLOBAL_VAR<br>(Global Variables)"]
        V --> UV["UPVAL_VAR<br>(Upvalue Variables)"]
        V --> VV["VARARG_VAR<br>(Vararg '...')"]
        
        C --> CV["CONST_VAL<br>(Numbers, Strings, etc.)"]
        
        D --> FD["FUNC_DEF<br>(Function Definitions)"]
        D --> TD["TABLE_DEF<br>(Table Definitions)"]
        
        T --> TR["TABLE_REF<br>(Table References t[k])"]
        
        F --> FC["FUNC_CALL<br>(Function Calls)"]
        
        O --> UE["UNARY_EXP<br>(not, -, #, etc.)"]
        O --> BE["BINARY_EXP<br>(+, -, *, /, etc.)"]
    end
```

Sources: [luadec/expression.h:10-28]()

## Expression Structure

Each expression in the system is represented by the `Expression` structure, which contains various fields to store essential information about the expression.

```mermaid
classDiagram
    class Expression {
        +ExpressionType type
        +OpCode op
        +int reg
        +int pc
        +int idx
        +Expression* left
        +Expression* right
        +List* args
    }
    
    note for Expression "struct Expression_ {
        ExpressionType type;  // Type of expression
        OpCode op;            // Lua VM operation code
        int reg;              // Register holding result
        int pc;               // Program counter position
        int idx;              // Index (context-dependent)
        Expression* left;     // Left sub-expression
        Expression* right;    // Right sub-expression
        List* args;           // Arguments for function calls
    }"
```

The fields of the `Expression` structure have the following purposes:

| Field | Purpose |
|-------|---------|
| `type` | Indicates the type of expression (from the `ExpressionType` enum) |
| `op` | The Lua virtual machine operation code associated with this expression |
| `reg` | The register where the result of this expression is stored |
| `pc` | The program counter (position in the bytecode) where this expression is located |
| `idx` | An index value with context-dependent meaning (e.g., constant table index) |
| `left` | Pointer to the left sub-expression (e.g., left operand in binary operations) |
| `right` | Pointer to the right sub-expression (e.g., right operand in binary operations) |
| `args` | List of argument expressions for function calls |

Sources: [luadec/expression.h:30-40]()

## Expression Creation System

The Expression System provides specialized functions for creating different types of expressions. Each function initializes an `Expression` structure with the appropriate type and other relevant information.

```mermaid
graph TD
    subgraph "Expression Creation Functions"
        ME["MakeExpression<br>(Base Function)"] --> MCV["MakeConstValExpression"]
        ME --> MLV["MakeLocalVarExpression"]
        ME --> MGV["MakeGlobalVarExpression"]
        ME --> MUV["MakeUpvalVarExpression"]
        ME --> MVV["MakeVarargVarExpression"]
        ME --> MFD["MakeFuncDefExpression"]
        ME --> MTD["MakeTableDefExpression"]
        ME --> MTR["MakeTableRefExpression"]
        ME --> MFC["MakeFuncCallExpression"]
        ME --> MUE["MakeUnaryExpression"]
        ME --> MBE["MakeBinaryExpression"]
    end
    
    MFC --> "args = NewList()"
    MUE --> "left = sub"
    MBE --> "left = leftExp<br>right = rightExp"
```

Here's a summary of the expression creation functions:

| Function | Purpose | Special Handling |
|----------|---------|-----------------|
| `MakeExpression` | Base function that all other creation functions call | Allocates and initializes common fields |
| `MakeConstValExpression` | Creates expressions for constant values | Sets type to `CONST_VAL` |
| `MakeLocalVarExpression` | Creates expressions for local variables | Sets type to `LOCAL_VAR` |
| `MakeGlobalVarExpression` | Creates expressions for global variables | Sets type to `GLOBAL_VAR` |
| `MakeUpvalVarExpression` | Creates expressions for upvalue variables | Sets type to `UPVAL_VAR` |
| `MakeVarargVarExpression` | Creates expressions for vararg (`...`) | Sets type to `VARARG_VAR` |
| `MakeFuncDefExpression` | Creates expressions for function definitions | Sets type to `FUNC_DEF` |
| `MakeTableDefExpression` | Creates expressions for table definitions | Sets type to `TABLE_DEF` |
| `MakeTableRefExpression` | Creates expressions for table references | Sets type to `TABLE_REF` |
| `MakeFuncCallExpression` | Creates expressions for function calls | Sets type to `FUNC_CALL` and initializes args list |
| `MakeUnaryExpression` | Creates expressions for unary operations | Sets type to `UNARY_EXP` and assigns sub-expression to left |
| `MakeBinaryExpression` | Creates expressions for binary operations | Sets type to `BINARY_EXP` and assigns operands to left and right |

Sources: [luadec/expression.c:16-87](), [luadec/expression.h:42-57]()

## Expression Tree Structure

Expressions in luadec form a hierarchical tree structure, where complex expressions are composed of simpler sub-expressions. This tree structure closely mirrors the structure of Lua expressions in source code.

```mermaid
graph TD
    subgraph "Example Expression Tree"
        BE["Binary Expression<br>(+)"] --> LV["Local Variable<br>(a)"]
        BE --> FC["Function Call<br>(func)"]
        FC --> GV["Global Variable<br>(func)"]
        FC --> A1["Argument 1<br>(b)"]
        FC --> A2["Argument 2<br>(c)"]
    end
```

This example represents the Lua expression `a + func(b, c)`, where:
- The root of the tree is a binary expression (addition)
- The left operand is a local variable reference (`a`)
- The right operand is a function call (`func(b, c)`)
- The function call has a global variable reference (`func`) and two arguments (`b` and `c`)

Sources: [luadec/expression.h:30-40](), [luadec/expression.c:70-87]()

## Memory Management

The Expression System includes functions for managing the memory lifecycle of expressions:

```mermaid
graph TD
    subgraph "Expression Memory Management"
        CE["ClearExpression"] --> CL["Clear left sub-expression"]
        CE --> CR["Clear right sub-expression"]
        CE --> CA["Clear args list"]
        
        DE["DeleteExpression"] --> CE
        DE --> FR["Free expression memory"]
    end
```

The memory management functions have the following responsibilities:

1. `ClearExpression`: 
   - Recursively clears sub-expressions (left and right)
   - Clears the arguments list if present
   - Sets all pointers to NULL to prevent double-free issues

2. `DeleteExpression`:
   - Calls `ClearExpression` to clean up sub-expressions
   - Frees the memory allocated for the expression itself

This system ensures that complex expression trees are properly deallocated without memory leaks or dangling pointers.

Sources: [luadec/expression.c:92-114](), [luadec/expression.h:62-63]()

## Integration with the Decompilation Process

The Expression System is a crucial component in the decompilation pipeline of luadec. It fits between the AST Builder and the Statement System, transforming low-level bytecode operations into structured expression trees that can be used to generate Lua source code.

```mermaid
graph LR
    subgraph "Decompilation Process"
        BC["Lua Bytecode"] --> AST["AST Builder"]
        AST --> EXP["Expression System"]
        EXP --> STMT["Statement System"]
        STMT --> SRC["Lua Source Code"]
    end
    
    subgraph "Expression System Tasks"
        EXP1["Parse Opcodes"] --> EXP2["Create Expression Tree"]
        EXP2 --> EXP3["Link Sub-expressions"]
        EXP3 --> EXP4["Optimize Expressions"]
    end
```

During the decompilation process:

1. The AST Builder analyzes bytecode instructions and identifies patterns that can be translated into expressions
2. The Expression System creates appropriate expression nodes and links them together
3. The Statement System incorporates these expressions into higher-level statement structures
4. The final step generates readable Lua source code from these statements

Sources: [luadec/expression.h:1-65](), [luadec/expression.c:1-115]()

## Limitations and Future Improvements

The Expression System in its current state has a few limitations:

1. The `PrintExpression` function in `expression.c` has an empty implementation, suggesting that direct serialization of expressions to text is not supported.

2. Expression optimization or simplification functionality appears to be limited, which could affect the readability of the decompiled Lua code.

3. Complex expressions resulting from certain bytecode patterns might not be reconstructed optimally.

Potential future improvements could include:
- Implementing expression pretty-printing
- Adding expression optimization passes
- Enhancing support for newer Lua versions and their specific expression features
- Improving handling of complex expressions like closures and table constructors

Sources: [luadec/expression.c:89-90]()

---

# Page: Statement System

# Statement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/expression.c](luadec/expression.c)
- [luadec/statement.c](luadec/statement.c)
- [luadec/statement.h](luadec/statement.h)
- [test/issues/issue41_most_const_51.lua](test/issues/issue41_most_const_51.lua)
- [test/issues/issue42_function_local_scope.lua](test/issues/issue42_function_local_scope.lua)
- [test/issues/issue42_local_scope.lua](test/issues/issue42_local_scope.lua)
- [test/issues/issue43_local_func_as_upval.lua](test/issues/issue43_local_func_as_upval.lua)

</details>



The Statement System in LuaDec is responsible for representing and generating Lua statements from the decompiled bytecode. It works closely with the Expression System (described in [Expression System](#2.3)) to convert the abstract syntax tree (AST) into readable Lua source code. This page documents the structure, components, and operation of the Statement System.

## 1. Overview

The Statement System defines a hierarchical representation of Lua statements and provides mechanisms to construct, manipulate, and print these statements. It sits at a crucial point in the decompilation pipeline, transforming expression trees into structured control flow statements like loops, conditionals, and function definitions.

```mermaid
graph TD
    subgraph "Decompilation Pipeline"
        A["Bytecode Analysis"] --> B["Control Flow Analysis"]
        B --> C["Expression Construction"]
        C --> D["Statement Assembly"]
        D --> E["Source Code Generation"]
    end

    subgraph "Statement System"
        F["AstStatement Structure"] --> G["Statement Type Hierarchy"]
        G --> H["Simple Statements"]
        G --> I["Block Statements"]
        G --> J["Control Flow Statements"]
        F --> K["Statement Tree Construction"]
        K --> L["Parent-Child Relationships"]
        F --> M["Statement Printing"]
    end

    C -.-> F
    D -.-> K
    M -.-> E
```

Sources: [luadec/statement.h:1-59](), [luadec/statement.c:1-278]()

## 2. Statement Types

The Statement System defines various types of statements that correspond to different Lua language constructs. These are enumerated in the `StatementType_` enum.

```mermaid
classDiagram
    class StatementType {
        SIMPLE_STMT
        BREAK_STMT
        RETURN_STMT
        FUNCTION_STMT
        DO_STMT
        WHILE_STMT
        REPEAT_STMT
        FORLOOP_STMT
        TFORLOOP_STMT
        IF_STMT
        IF_THEN_STMT
        IF_ELSE_STMT
        JMP_DEST_STMT
    }

    class AstStatement {
        StatementType type
        char* code
        List* sub
        AstStatement* parent
        int line
        int sub_print_count
        int comment_print_count
    }
```

The statement types can be broadly categorized as:

1. **Simple Statements**: Single statements like assignments, function calls
   - `SIMPLE_STMT`: Basic statements (assignments, expressions)
   - `BREAK_STMT`: Break statements for loop termination
   - `RETURN_STMT`: Return statements with optional values

2. **Block Statements**: Statements that contain other statements
   - `DO_STMT`: Do blocks encapsulating statements
   - `FUNCTION_STMT`: Function definitions with parameters and body

3. **Control Flow Statements**: Statements that control execution flow
   - `WHILE_STMT`: While loops with condition and body
   - `REPEAT_STMT`: Repeat-until loops with body and condition
   - `FORLOOP_STMT`: Numeric for loops with variable, range, and body
   - `TFORLOOP_STMT`: Generic for loops with iterator function
   - `IF_STMT`: Conditional statements with branches

4. **Special Purpose**:
   - `JMP_DEST_STMT`: Marks destinations for jumps (used in Lua 5.2/5.3 labels)

Sources: [luadec/statement.h:9-24]()

## 3. AstStatement Structure

The `AstStatement` structure is the core data structure in the Statement System. It represents a single statement in the abstract syntax tree.

### Structure Fields

| Field | Type | Purpose |
|-------|------|---------|
| super | ListItem | Base struct for list inclusion |
| parent | AstStatement* | Parent statement in the hierarchy |
| type | StatementType | Type of the statement |
| code | char* | Statement code or condition expression |
| sub | List* | List of child statements |
| line | int | Line number in bytecode |
| sub_print_count | int | Counter for printed sub-statements |
| comment_print_count | int | Counter for printed comments |

The hierarchical nature of statements is maintained through the `parent` pointer and the `sub` list, which contains child statements. This allows for complex nested statement structures like if-else blocks, loops with nested statements, and function definitions with statement bodies.

Sources: [luadec/statement.h:28-38]()

## 4. Statement Creation

The Statement System provides several functions to create different types of statements. These functions allocate memory for a new `AstStatement` structure and initialize its fields based on the statement type.

```mermaid
graph TD
    A["MakeStatement"] --> B["MakeSimpleStatement"]
    A --> C["MakeBlockStatement"]
    A --> D["MakeIfStatement"]

    C --> E["DO_STMT"]
    C --> F["FUNCTION_STMT"]
    C --> G["WHILE_STMT"]
    C --> H["REPEAT_STMT"]
    C --> I["FORLOOP_STMT"]
    C --> J["TFORLOOP_STMT"]

    D --> K["Creates If with Then/Else blocks"]
```

### Key Creation Functions

1. **MakeStatement**: Base function that allocates and initializes a statement
   ```c
   AstStatement* MakeStatement(StatementType type, char* code);
   ```

2. **MakeSimpleStatement**: Creates a simple statement with the provided code
   ```c
   AstStatement* MakeSimpleStatement(char* code);
   ```

3. **MakeBlockStatement**: Creates a block statement that can contain sub-statements
   ```c
   AstStatement* MakeBlockStatement(StatementType type, char* code);
   ```

4. **MakeIfStatement**: Creates an if statement with then/else branches
   ```c
   AstStatement* MakeIfStatement(char* test);
   ```

5. **AddToStatement**: Adds a sub-statement to a parent statement
   ```c
   void AddToStatement(AstStatement* stmt, AstStatement* sub);
   ```

Sources: [luadec/statement.h:40-43](), [luadec/statement.c:46-78](), [luadec/statement.c:273-278]()

## 5. Statement Hierarchy and Nesting

Statements in Lua can be nested within other statements, forming a hierarchical structure. The Statement System represents this hierarchy using parent-child relationships between `AstStatement` objects.

```mermaid
graph TD
    A["Function Statement"] --> B["Block of Statements"]
    B --> C["If Statement"]
    B --> D["Simple Statement"]
    B --> E["Loop Statement"]
    C --> F["Then Branch"]
    C --> G["Else Branch"]
    F --> H["Simple Statement"]
    F --> I["Nested If"]
    G --> J["Simple Statement"]
    E --> K["Loop Body"]
    K --> L["Simple Statement"]
    K --> M["Break Statement"]
```

### Management of Statement Hierarchy

1. **Parent-Child Relationships**: Each statement keeps a reference to its parent, and block statements keep a list of their child statements in the `sub` field.

2. **Special Handling for If Statements**: If statements have a specific structure with then/else branches stored in the `sub` list:
   - The first item in the `sub` list is the then branch
   - The second item is the else branch
   - Helper macros `ThenStmt`, `ElseStmt`, `ThenStart`, and `ElseStart` provide easy access to these branches

3. **Recursive Traversal**: When printing or manipulating the statement tree, it is traversed recursively to handle nested statements correctly

Sources: [luadec/statement.h:45-48](), [luadec/statement.c:32-44](), [luadec/statement.c:180-217]()

## 6. Statement Printing

The Statement System includes functions to print statements as Lua source code. Different statement types require specialized printing logic to generate the correct syntax.

### Printing Functions

1. **PrintIndent**: Adds proper indentation to the output
2. **PrintAstStatement**: Main function for printing a statement based on its type
3. **PrintAstSub**: Recursively prints sub-statements of a block statement
4. **Type-specific printing functions**:
   - `PrintSimpleStatement`: For simple statements
   - `PrintBreakStatement`: For break statements
   - `PrintReturnStatement`: For return statements
   - `PrintBlockStatement`: For block statements (do, function, while, etc.)
   - `PrintIfStatement`: For if statements with then/else branches
   - `PrintJmpDestStatement`: For jump destination statements (labels in Lua 5.2/5.3)

### Special Cases in Printing

1. **Break and Return Handling**: If a break or return statement is not the last statement in a block, it is wrapped in a `do...end` block to prevent unreachable code errors
   ```lua
   -- Instead of:
   break
   x = 1  -- Unreachable

   -- It generates:
   do break end
   x = 1
   ```

2. **If-ElseIf Chains**: The system detects if-elseif chains by checking if the else branch contains only a single if statement, and prints them appropriately
   ```lua
   if condition1 then
     -- then part
   elseif condition2 then
     -- elseif part
   else
     -- else part
   end
   ```

3. **Label Handling in Lua 5.2/5.3**: For Lua 5.2 and 5.3, jump destinations can be printed as labels (`::label::`)

4. **Comment Handling**: Comments are treated as special simple statements and tracked separately

Sources: [luadec/statement.c:25-31](), [luadec/statement.c:98-231](), [luadec/statement.c:240-271]()

## 7. Integration with Other Components

The Statement System integrates with other components of the LuaDec decompiler to transform bytecode into structured Lua source code.

```mermaid
graph TD
    A["Bytecode"] --> B["ProcessCode (decompile.c)"]
    B --> C["Control Flow Analysis"]
    C --> D["Expression System"]
    D --> E["Expression Trees"]
    E --> F["Statement System"]
    F --> G["Statement Trees"]
    G --> H["Source Code Generation"]
    H --> I["Decompiled Lua Code"]

    subgraph "Statement System"
        J["Statement Creation"] --> K["Statement Hierarchy"]
        K --> L["Statement Printing"]
    end

    E --> J
    L --> H
```

### Key Integration Points

1. **Expression System to Statement System**: The Expression System builds expression trees that are encapsulated in statements. For example, a function call expression becomes a simple statement, and a condition expression becomes part of an if statement.

2. **Statement Hierarchy Building**: During decompilation, the system builds a hierarchical statement tree by analyzing the control flow of the bytecode and creating appropriate statement structures.

3. **Source Code Generation**: The Statement System's printing functions are used to generate the final decompiled Lua source code by traversing the statement tree.

4. **Debug Information**: The Statement System can incorporate line number information and other debug data when available in the bytecode.

Sources: [luadec/statement.c:1-278]()

## 8. Memory Management

The Statement System includes functions for proper memory management of statement structures.

1. **ClearAstStatement**: Frees resources associated with a statement and its sub-statements
   ```c
   void ClearAstStatement(AstStatement* stmt, void* dummy);
   ```

2. **DeleteAstStatement**: Calls ClearAstStatement and then frees the statement itself
   ```c
   void DeleteAstStatement(AstStatement* stmt);
   ```

These functions ensure proper recursive cleanup of the statement hierarchy, preventing memory leaks when the decompiler is finished with a function or when errors occur during decompilation.

Sources: [luadec/statement.c:74-96]()

## 9. Lua Version Compatibility

The Statement System includes special handling for different Lua versions, particularly for Lua 5.2 and 5.3 which introduced new language features like labels. This is primarily handled in the `PrintJmpDestStatement` function which can output Lua 5.2/5.3 labels for jump destinations.

```c
#if LUA_VERSION_NUM == 502 || LUA_VERSION_NUM == 503
if (stmt->code != NULL) {
    PrintIndent(buff, indent);
    StringBuffer_addPrintf(buff, "::pc_%d::\n", stmt->line);
}
#endif
```

This compatibility layer allows the decompiler to generate appropriate code for different Lua versions while maintaining a consistent internal representation.

Sources: [luadec/statement.c:232-238]()

---

# Page: Local Variable Guessing

# Local Variable Guessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/issue41_gen_large_table.lua](bin/issue41_gen_large_table.lua)
- [luadec/disassemble.c](luadec/disassemble.c)
- [luadec/disassemble.h](luadec/disassemble.h)
- [luadec/guess.c](luadec/guess.c)
- [luadec/proto.c](luadec/proto.c)
- [luadec/proto.h](luadec/proto.h)

</details>



## Purpose and Scope

The Local Variable Guessing system is a core component of the LuaDec decompiler that infers the names, positions, and scopes of local variables when this information is missing from Lua bytecode. This is critical for producing readable decompiled code, as Lua programs rely heavily on local variables. Without this system, the decompiler would have to use generic register references (like R0, R1) instead of meaningful variable names.

This document explains how LuaDec reconstructs local variable information by analyzing register usage patterns in Lua bytecode instructions. For information about how these local variables are used in expression building, see [Expression System](#2.3).

Sources: [luadec/guess.c:1-4]()

## Why Local Variables Need to Be Guessed

When Lua code is compiled to bytecode, debug information including local variable names and scopes is optionally included. However, when this debug information is stripped (common in production or obfuscated code), the decompiler must infer this information from the bytecode itself.

```mermaid
flowchart TD
    A["Lua Source Code"] --> B["Lua Compiler"]
    B --> C["Lua Bytecode\nwith Debug Info"]
    B --> |"Debug info stripped"| D["Lua Bytecode\nwithout Debug Info"]
    
    C --> E["Decompiler\n(Direct Route)"]
    D --> F["Local Variable Guesser"] --> G["Decompiler\nwith Synthetic Locals"]
    
    E --> H["High-quality\nDecompiled Code"]
    G --> I["Readable but\nless precise code"]
```

The local variable guessing system creates synthetic local variables by analyzing:
1. Register assignments and usage
2. Control flow structures
3. Instruction patterns that indicate variable scopes

Sources: [luadec/guess.c:93-111]()

## Core Algorithm

The local variable guessing process is implemented in the `luaU_guess_locals` function, which processes a Lua function prototype (`Proto`) and creates synthetic local variable entries.

### Algorithm Workflow

```mermaid
flowchart TD
    A["Start luaU_guess_locals"] --> B{"Debug info\nalready exists?"}
    B -->|"Yes"| C["Return\n(no guessing needed)"]
    B -->|"No"| D["Initialize tracking arrays"]
    
    D --> E["Process parameters\nand varargs"]
    E --> F["Handle nil optimizations\n(Lua 5.1 only)"]
    F --> G["Begin instruction analysis loop"]
    
    G --> H["Analyze next instruction"]
    H --> I["Determine register\nreads/writes"]
    I --> J["Update register\nusage counters"]
    J --> K["Update block list"]
    K --> L["Update local variable list"]
    
    L --> M{"More instructions?"}
    M -->|"Yes"| H
    M -->|"No"| N["Create LocVar entries\nwith synthetic names"]
    
    N --> O["Process sub-functions\nrecursively"]
    O --> P["Return success"]
```

Sources: [luadec/guess.c:93-140](), [luadec/guess.c:209-563]()

### Data Structures Used

The algorithm maintains several critical data structures:

| Data Structure | Purpose |
|----------------|---------|
| `blocklist` (intArray) | Tracks block end positions (loop end, if-statement end) |
| `locallist` (LocVarArray) | Accumulates local variable entries (start/end positions) |
| `regassign[MAXARG_A+1]` | For each register, tracks the position where it's assigned |
| `regusage[MAXARG_A+1]` | For each register, counts usage (incremented when written, decremented when read) |
| `regblock[MAXARG_A+1]` | For each register, notes the block end where it goes out of scope |

The algorithm analyzes bytecode instructions sequentially to build and maintain these structures accurately.

Sources: [luadec/guess.c:94-121]()

## Register Usage Analysis

The core of the local variable guessing algorithm relies on tracking how registers are used throughout the function. This analysis determines when variables come into scope and when they go out of scope.

### Register Tracking Model

```mermaid
stateDiagram-v2
    [*] --> Unused
    Unused --> InUse: Register assigned
    InUse --> Unused: Last usage in block
    InUse --> InUse: Register read/written

    state InUse {
        [*] --> Used
        Used --> MultipleUses: Used again
    }
```

For each instruction, the algorithm:

1. Determines which registers are read (loadreg/loadreg2/loadreg3) and which are written to (setreg/setreg2)
2. Updates usage counters (increment for writes, decrement for reads)
3. Tracks the instruction position where registers are assigned
4. Tracks the block end where registers go out of scope

Sources: [luadec/guess.c:217-528]()

### Instruction Analysis Example

When analyzing an instruction like `OP_ADD`:
- The A register is marked as written to (result)
- The B and C registers are marked as read (operands)
- The A register's assignment position is recorded
- Block information is updated if the instruction affects control flow

Sources: [luadec/guess.c:323-340]()

## Special Cases

The algorithm includes special handling for various instruction types and patterns:

### Parameters and Varargs

Function parameters and varargs are treated as special cases. They are considered to be in scope from the very beginning of the function (startpc = 0) to the end of the function.

```mermaid
flowchart LR
    subgraph "Function Scope"
        A["Parameters\n(R0...Rn)"] -->|"startpc=0"| B["..."]
        B --> C["End of function\n(endpc)"]
    end
```

Sources: [luadec/guess.c:124-141]()

### For Loops

For loops receive special treatment because they have a specific register usage pattern. The algorithm detects the `OP_FORPREP` instruction and marks the loop variable and its control variables.

```mermaid
flowchart TD
    A["OP_FORPREP detection"] --> B["Mark loop variables\n(a, a+1, a+2)"]
    B --> C["Mark index variable\n(a+3)"]
    C --> D["Determine loop end\nfrom sBx field"]
    D --> E["Record block end\nfor these registers"]
```

Sources: [luadec/guess.c:442-462]()

### Table Creation and Filling

The `OP_SETLIST` instruction has special handling to account for large table initialization patterns. The algorithm tracks when table registers are filled with values.

Sources: [luadec/guess.c:425-435]()

### Nil Optimizations in Lua 5.1

Lua 5.1 has specific optimization patterns for nil values that require special handling. The algorithm checks the first instruction and determines if there's a nil optimization pattern.

Sources: [luadec/guess.c:144-206]()

## Variable Scoping

Determining when a variable goes out of scope is a critical part of the algorithm. The system maintains a list of block endings (typically jump targets or function ends) to determine variable scopes.

```mermaid
flowchart TD
    A["Instruction Analysis"] -->|"Jump/Branch detected"| B["Calculate jump target"]
    B --> C["Add to blocklist\n(sorted by position)"]
    C --> D["Associate registers\nwith appropriate block end"]
    
    E["Variable Creation"] --> F["Create local variable entry"]
    F --> G["startpc = regassign[reg]\n(instruction where assigned)"]
    G --> H["endpc = regblock[reg]\n(block where it goes out of scope)"]
```

As blocks are entered and exited during instruction analysis, the algorithm tracks which registers are freed up, allowing for variable scope determination.

Sources: [luadec/guess.c:500-562]()

## Creating Synthetic Variables

Once the algorithm has processed all instructions and determined register usages and scopes, it creates actual `LocVar` entries in the function prototype:

1. For each identified local variable, it:
   - Creates a synthetic name (e.g., "l_0_0", "l_1_3") based on function and variable number
   - Sets the startpc and endpc based on the analysis
   - Adds it to the function's locvars array

These synthetic variables allow the decompiler to produce readable variable names even without original debug information.

```mermaid
flowchart LR
    A["Register Usage Analysis"] --> B["Create LocVar entries"]
    B --> C["name = 'l_' + function_id + '_' + var_index"]
    C --> D["startpc = regassign[reg]"]
    D --> E["endpc = regblock[reg]"]
    E --> F["Add to f->locvars array"]
```

Sources: [luadec/guess.c:567-581]()

## Integration with the Decompiler

The local variable guessing system integrates with the rest of the decompiler by providing local variable information that's used during the decompilation process:

1. The main decompiler calls `luaU_guess_locals` if needed
2. The guessed local variables become part of the function prototype
3. Other parts of the decompiler (like expression building) use these variables as if they were original debug information

The system is also recursive - after processing the current function, it calls itself for each sub-function within the current function.

Sources: [luadec/guess.c:583-587]()

## Limitations

The local variable guessing system has several limitations to be aware of:

1. **Naming Quality**: Generated names (l_1_0, l_1_1, etc.) are not as meaningful as original variable names
2. **Scope Accuracy**: In complex control flows, scope determination may not perfectly match the original code
3. **Type Information**: No attempt is made to guess variable types (Lua being dynamically typed)
4. **Register Reuse**: When a register is reused for different variables, the algorithm may not correctly separate them

Despite these limitations, the system significantly improves the readability of decompiled code compared to showing raw register operations.

Sources: [luadec/guess.c:93-588]()

## Technical Implementation Details

The core algorithm relies on two arrays defined at the top of `guess.c`: `op_regassign` and `op_regusage`. These define which registers are assigned or used by each opcode.

```
op_regassign[] = {
    0100,0100,0100,0100,0000,
    0100,0100,0000,0000,0000,
    0100,0000,0100,0100,0100,
    ...
}
```

This encodes which registers (a, b, c) are assigned by each opcode. For example, 0100 means register A is assigned.

```
op_regusage[] = {
    0010,0000,0000,0000,0000,
    0000,0011,0100,0100,0011,
    ...
}
```

This encodes which registers are used (read) by each opcode. For example, 0011 means registers B and C are read.

The algorithm examines each instruction and applies these masks to determine register usage patterns.

Sources: [luadec/guess.c:53-79]()

## Cross-Version Compatibility

The local variable guessing algorithm includes special handling for differences between Lua versions (5.1, 5.2, and 5.3). This includes:

1. Different handling of nil initialization (`OP_LOADNIL`)
2. Different opcodes for global access
3. Version-specific instructions like `OP_LOADKX` in Lua 5.2/5.3

The `#if LUA_VERSION_NUM == 501` and similar preprocessor directives throughout the code ensure that the correct logic is applied for each Lua version.

Sources: [luadec/guess.c:143-206](), [luadec/guess.c:261-303](), [luadec/guess.c:437-496]()

---

# Page: Tools & Utilities

# Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChunkSpy/ChunkSpy51.lua](ChunkSpy/ChunkSpy51.lua)
- [ChunkSpy/ChunkSpy52.lua](ChunkSpy/ChunkSpy52.lua)
- [ChunkSpy/ChunkSpy53.lua](ChunkSpy/ChunkSpy53.lua)
- [bin/ChunkSpy-Test.bat](bin/ChunkSpy-Test.bat)
- [bin/ChunkSpy51.bat](bin/ChunkSpy51.bat)
- [bin/ChunkSpy52.bat](bin/ChunkSpy52.bat)
- [bin/ChunkSpy53.bat](bin/ChunkSpy53.bat)
- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



This page provides an overview of the various command-line tools and utilities included in the luadec repository. These tools work together to manipulate and analyze Lua bytecode files, enabling decompilation, disassembly, and targeted modifications of Lua programs.

For details on the core decompilation process, see [Core Decompilation System](#2). For build instructions, see [Build System](#5).

## Tool Overview

The luadec repository contains four main command-line tools:

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| luadec | Decompiles Lua bytecode to source code | .luac file | .lua file |
| luaopswap | Swaps opcodes in Lua bytecode | .luac file + mapping | Modified .luac file |
| luareplace | Replaces functions in Lua bytecode | Dest .luac + Src .luac | Modified .luac file |
| ChunkSpy | Disassembles and analyzes Lua bytecode | .luac file | Detailed bytecode listing |

## Tool Interaction Diagram

```mermaid
graph TD
    subgraph "Input Files"
        LuaSource["Lua Source (.lua)"]
        LuaBytecode["Lua Bytecode (.luac)"]
        OpcodesMapping["Opcodes Mapping (.txt)"]
    end

    subgraph "Tools"
        Luadec["luadec\nDecompiler"]
        LuaOpSwap["luaopswap\nOpcode Swapper"]
        LuaReplace["luareplace\nFunction Replacer"]
        ChunkSpy["ChunkSpy\nBytecode Analyzer"]
    end

    subgraph "Output Files"
        DecompiledLua["Decompiled Lua Source (.lua)"]
        ModifiedBytecode["Modified Bytecode (.luac)"]
        DisassemblyListing["Disassembly Listing (.txt)"]
    end

    LuaBytecode --> Luadec
    Luadec --> DecompiledLua
    
    LuaBytecode --> LuaOpSwap
    OpcodesMapping --> LuaOpSwap
    LuaOpSwap --> ModifiedBytecode
    
    LuaBytecode -- "Destination" --> LuaReplace
    LuaBytecode -- "Source" --> LuaReplace
    LuaReplace --> ModifiedBytecode
    
    LuaBytecode --> ChunkSpy
    LuaSource --> ChunkSpy
    ChunkSpy --> DisassemblyListing
```

Sources: [luadec/luadec.c:1-491](), [luadec/luaopswap.c:1-352](), [luadec/luareplace.c:1-359](), [ChunkSpy/ChunkSpy51.lua:1-100](), [ChunkSpy/ChunkSpy52.lua:1-100](), [ChunkSpy/ChunkSpy53.lua:1-100]()

## luadec - Main Decompiler

luadec is the main decompilation tool that converts compiled Lua bytecode back into readable Lua source code. It supports multiple Lua versions (5.1, 5.2, and 5.3).

### Command-line Options

```
usage: luadec [options] [filename].  Available options are:
  -        process stdin
  -d       output information for debugging the decompiler
  -dis     don't decompile, just disassemble
  -f num   decompile only specific function, use -pn option to get available num
  -ns      donot process sub functions
  -pn      print all sub function numbers and exit
  -l LDS   declare locals as defined by LDS
  -l2 LDS2 declare locals as defined by LDS2
  -dg      disable built-in local guessing
  -pg      don't run just print out the LDS2 string used
  -s       strip compiled code before decompiling
  -a       always declare all register as locals
  -fc      compile decompiled function and compare
  -se      output strings using selected encoding
  --       stop handling options
```

Sources: [luadec/luadec.c:69-95]()

### Usage Flow

```mermaid
flowchart TD
    A["Lua Bytecode (.luac)"] --> B["luadec"]
    B --> C{"Command Options"}
    C -- "-dis" --> D["Disassembled Bytecode"]
    C -- "Default" --> E["Decompiled Lua Source"]
    C -- "-f num" --> F["Specific Function Only"]
    C -- "-pn" --> G["Function Structure Map"]
    
    subgraph "Internal Process"
        H["ProcessCode - Parse Bytecode"]
        I["Local Variable Guessing"]
        J["Expression Construction"]
        K["Statement Assembly"]
        L["Source Code Generation"]
    end
    
    B --> H --> I --> J --> K --> L
    L --> E
    L --> F
```

Sources: [luadec/luadec.c:380-490]()

## luaopswap - Opcode Swapper

luaopswap is a utility for swapping opcodes in Lua bytecode. This is particularly useful for working with bytecode that has non-standard opcode mappings or for obfuscated Lua code.

### Command-line Options

```
usage: luaopswap [options] <input.luac> [opcodes.txt]
 Swap the opcodes in <input.luac> using method in [opcodes.txt]
 Default [opcodes.txt] is 'luaopswap.txt'.
 Available options are:
  -template output luaopswap.txt template to stdout and exit
  -lua      output allopcodes.lua to stdout and exit
  -o name   output to file 'name' (default is "luaopswap.out")
  -gs       compare <input.luac> with x86-standard allopcodes.luac to generate a luaopswap.txt
  -gf       compare <input.luac> with a fresh compiled allopcodes.lua to generate a luaopswap.txt
  -v        show version information
  --        stop handling options
```

Sources: [luadec/luaopswap.c:66-87]()

### Usage Workflow

```mermaid
flowchart TD
    A["Lua Bytecode (.luac)"] --> B["luaopswap"]
    C["Opcodes Mapping (.txt)"] --> B
    
    B --> D{"Operation Mode"}
    
    D -- "Standard" --> E["Swap Opcodes"]
    E --> F["Modified Bytecode"]
    
    D -- "-gs/-gf" --> G["Generate Mapping"]
    G --> H["Opcodes Mapping (.txt)"]
    
    D -- "-template" --> I["Output Template"]
    
    subgraph "Internal Process"
        J["Parse Opcodes Mapping"]
        K["Generate op2op Array"]
        L["Traverse Proto Structure"]
        M["Swap OpCodes in Instructions"]
    end
    
    E --> J --> K --> L --> M
    M --> F
```

Sources: [luadec/luaopswap.c:160-209](), [luadec/luaopswap.c:293-351]()

## luareplace - Function Replacer

luareplace is a utility for replacing specific functions in Lua bytecode with functions from another bytecode file. This allows for targeted modifications of Lua programs without full decompilation and recompilation.

### Command-line Options

```
usage: luareplace [options] <dest.lua> <dest num> <src.lua> <src num> 
 Replace function <dest num> of <dest.lua> with function <src num> of <src.lua> .
 Available options are:
  -o name  output to file 'name' (default is "luareplace.out")
  -pn      print all sub function numbers of <dest.lua> and exit
  -ls      turn strip mode off, try to replacing incompatible function with different numparams nups or is_vararg
  -rs      replace sub functions of dest function with those of src function
  -v       show version information
  --       stop handling options
```

Sources: [luadec/luareplace.c:62-83]()

### Function Replacement Process

```mermaid
flowchart TD
    A["Destination Bytecode"] --> B["luareplace"]
    C["Source Bytecode"] --> B
    D["Dest Function Number"] --> B
    E["Src Function Number"] --> B
    
    B --> F{"Operation Mode"}
    
    F -- "Standard" --> G["Replace Single Function"]
    F -- "-rs" --> H["Replace All Subfunctions"]
    F -- "-pn" --> I["Print Function Structure"]
    
    G --> J["Check Compatibility"]
    H --> J
    
    J -- "Compatible\nor -ls Flag" --> K["Perform Replacement"]
    J -- "Incompatible\n& Strict Mode" --> L["Error - Stop"]
    
    K --> M["Modified Bytecode"]
    
    subgraph "Internal Process"
        N["Find Parent Functions"]
        O["Compare Proto Structures"]
        P["Swap Function/Upvalues"]
        Q["Dump Modified Bytecode"]
    end
    
    G --> N --> O --> P --> Q
    H --> N --> O --> P --> Q
    Q --> M
```

Sources: [luadec/luareplace.c:126-238](), [luadec/luareplace.c:248-358]()

## ChunkSpy - Bytecode Analyzer

ChunkSpy is a Lua bytecode disassembler and analyzer that provides detailed information about the structure and content of Lua bytecode files. It supports multiple Lua versions with separate implementations:

- ChunkSpy51.lua - For Lua 5.1 bytecode
- ChunkSpy52.lua - For Lua 5.2 bytecode
- ChunkSpy53.lua - For Lua 5.3 bytecode

### Command-line Options

```
usage: ChunkSpy [options] [filenames]

options:
  -h, --help        prints usage information
  --stats           prints some statistical information
  --brief           generate assembly-style brief listing
  --auto            auto detects binary chunk profile
  -o <file>         specify file name to write output listing
  --source <file>   generate listing from a Lua source file
  --rewrite "plat"  generate binary chunk using given profile;
                    use "local" for local binary chunk format
  --run             convert to local format, load and execute
  --test            perform internal tests only
  --sample          generate sample listing only
  --interact        *interactive mode*, output brief listings
  --                stop handling arguments
```

Sources: [ChunkSpy/ChunkSpy51.lua:36-60](), [ChunkSpy/ChunkSpy52.lua:36-60](), [ChunkSpy/ChunkSpy53.lua:36-60]()

### ChunkSpy Architecture

```mermaid
flowchart TD
    A["Input Files"] --> B{"File Type"}
    B -- ".lua Source" --> C["Compile to Bytecode"]
    B -- ".luac Bytecode" --> D["Load Bytecode"]
    
    C --> D --> E["Parse Header"]
    E --> F["Decode Functions"]
    F --> G["Decode Instructions"]
    G --> H{"Output Mode"}
    
    H -- "--brief" --> I["Brief Assembly Listing"]
    H -- "--stats" --> J["Statistical Information"]
    H -- "Default" --> K["Full Detailed Listing"]
    H -- "--rewrite" --> L["Converted Bytecode"]
    
    subgraph "Internal Components"
        M["Configuration System"]
        N["Number Conversion System"]
        O["Display Formatter"]
        P["Instruction Decoder"]
    end
    
    M --> E
    N --> D
    P --> G
    O --> I
    O --> J
    O --> K
```

Sources: [ChunkSpy/ChunkSpy51.lua:1-900](), [ChunkSpy/ChunkSpy52.lua:1-900](), [ChunkSpy/ChunkSpy53.lua:1-900]()

## Utility Batch Files

The repository includes several batch files in the `bin` directory to simplify using the tools:

### ChunkSpy Batch Files

Three batch files are provided for running the different versions of ChunkSpy:

- **ChunkSpy51.bat** - Runs ChunkSpy with Lua 5.1
- **ChunkSpy52.bat** - Runs ChunkSpy with Lua 5.2
- **ChunkSpy53.bat** - Runs ChunkSpy with Lua 5.3

These batch files simply invoke the appropriate ChunkSpy version with the `--auto` flag to automatically detect the bytecode format.

Sources: [bin/ChunkSpy51.bat:1-2](), [bin/ChunkSpy52.bat:1-2](), [bin/ChunkSpy53.bat:1-2]()

### ChunkSpy-Test.bat

A comprehensive test script that runs ChunkSpy through various functions and options to verify its operation. This is useful for developers to ensure ChunkSpy works properly after changes.

Sources: [bin/ChunkSpy-Test.bat:1-64]()

## Use Cases Table

| Tool | Common Use Cases |
|------|-----------------|
| luadec | - Recovering source code from compiled Lua programs<br>- Analyzing obfuscated Lua code<br>- Understanding how compiled Lua works |
| luaopswap | - Working with non-standard Lua bytecode<br>- Analyzing obfuscated Lua with remapped opcodes<br>- Creating compatible bytecode for different Lua implementations |
| luareplace | - Patching specific functions in Lua programs<br>- Injecting modified code into existing programs<br>- Testing alternative implementations of functions |
| ChunkSpy | - Low-level analysis of Lua bytecode<br>- Understanding instruction sequences<br>- Cross-version bytecode compatibility checking |

## Cross-Tool Integration

The tools can be used together in a workflow:

1. Use **ChunkSpy** to analyze and understand the structure of a Lua bytecode file
2. Use **luadec** to decompile the bytecode to readable source code
3. If opcodes are non-standard, use **luaopswap** to create a normalized version
4. For targeted modifications, use **luareplace** to update specific functions

For further details on cross-version compatibility issues, see [Cross-Version Compatibility](#4).

---

# Page: luadec Command-Line Interface

# luadec Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



This document provides a comprehensive guide to the main luadec command-line decompiler tool. The luadec tool is the primary utility for decompiling Lua bytecode back into readable Lua source code. It supports various options for controlling the decompilation process, selecting specific functions, and analyzing Lua bytecode files.

For information about related tools, see [luaopswap Utility](#3.2) and [luareplace Utility](#3.3).

## Overview

The luadec command-line interface allows users to:

- Decompile Lua bytecode (.luac) files to readable Lua source code
- Disassemble Lua bytecode to view the raw instructions
- Analyze and select specific functions within a Lua file
- Validate decompilation accuracy through function comparison
- Control the handling of local variables and string encoding

```mermaid
graph TD
    I["Input File (.lua/.luac)"] --> P["luadec Process"]
    CL["Command-Line Options"] --> P
    P --> D["Decompiled Output"]
    P --> A["Disassembly Output"]
    P --> F["Function Structure"]
    
    subgraph "Internal Processing"
        P --> L["Load Bytecode"]
        L --> G["Guess Locals (optional)"]
        G --> PR["Process Code"]
        PR --> OG["Output Generation"]
    end
```

**Diagram: High-level luadec command-line workflow**

Sources: [luadec/luadec.c:408-490](), [ReadMe.md:29-56]()

## Basic Usage

The basic command syntax for luadec is:

```
luadec [options] [filename]
```

Common usage patterns:

| Command | Description |
|---------|-------------|
| `luadec file.luac` | Decompile a Lua bytecode file |
| `luadec file.lua` | Decompile a Lua source file (useful for testing) |
| `luadec -dis file.lua` | Disassemble instead of decompiling |
| `luadec -pn file.lua` | Print nested function structure |
| `luadec -f 0_1 file.lua` | Decompile only function 0_1 |
| `luadec -fc file.lua` | Compile and compare decompiled functions |

By default, output is written to stdout, but can be redirected or specified with options.

Sources: [luadec/luadec.c:32-35](), [ReadMe.md:29-56]()

## Command-Line Options

luadec provides a variety of command-line options to control its behavior:

```mermaid
graph LR
    subgraph "Input Control"
        A["-"] --> |"Process stdin"| IC["Input Control"]
        INS["-ns"] --> |"Don't process sub functions"| IC
    end
    
    subgraph "Function Selection"
        F["-f num"] --> |"Decompile specific function"| FS["Function Selection"]
        PN["-pn"] --> |"Print function numbers"| FS
    end
    
    subgraph "Output Mode"
        DIS["-dis"] --> |"Disassemble only"| OM["Output Mode"]
        D["-d"] --> |"Debug output"| OM
    end
    
    subgraph "Local Variables"
        L["-l LDS"] --> |"Declare locals as defined"| LV["Local Variables"]
        L2["-l2 LDS2"] --> |"Declare locals as defined"| LV
        DG["-dg"] --> |"Disable local guessing"| LV
        PG["-pg"] --> |"Print LDS2 string used"| LV
        A["-a"] --> |"Declare all registers as locals"| LV
    end
    
    subgraph "Other Options"
        S["-s"] --> |"Strip debug info"| OO["Other Options"]
        FC["-fc"] --> |"Function comparison"| OO
        SE["-se"] --> |"String encoding"| OO
    end
```

**Diagram: luadec command-line options by category**

Sources: [luadec/luadec.c:69-95](), [luadec/luadec.c:232-316]()

### Complete Option List

| Option | Description | Usage Example |
|--------|-------------|---------------|
| `-` | Process stdin | `luadec - < file.lua` |
| `-d` | Output debugging information | `luadec -d file.lua` |
| `-dis` | Disassemble instead of decompile | `luadec -dis file.lua` |
| `-f num` | Decompile only specific function | `luadec -f 0_1 file.lua` |
| `-ns` | Don't process sub functions | `luadec -ns file.lua` |
| `-pn` | Print all sub function numbers and exit | `luadec -pn file.lua` |
| `-l LDS` | Declare locals as defined by LDS | `luadec -l "0,3,10;1,2,5" file.lua` |
| `-l2 LDS2` | Declare locals as defined by LDS2 | `luadec -l2 "0-3,2-5" file.lua` |
| `-dg` | Disable built-in local guessing | `luadec -dg file.lua` |
| `-pg` | Print out the LDS2 string used | `luadec -pg file.lua` |
| `-s` | Strip debug information before decompiling | `luadec -s file.lua` |
| `-a` | Always declare all registers as locals | `luadec -a file.lua` |
| `-fc` | Compile decompiled function and compare | `luadec -fc file.lua` |
| `-se encoding` | Output strings using selected encoding | `luadec -se UTF8 file.lua` |
| `--` | Stop handling options | `luadec -- -file.lua` (decompile a file starting with -) |

Sources: [luadec/luadec.c:69-95](), [luadec/luadec.c:232-316]()

## Working with Functions

Lua files often contain nested functions. luadec provides tools to identify and work with specific functions.

### Function Numbering

The function numbering system uses a hierarchical format:
- `0` - The main (root) function
- `0_0` - First subfunction of the main function
- `0_0_0` - First subfunction of the first subfunction
- `0_1` - Second subfunction of the main function

To view the function structure of a file:

```
luadec -pn test.lua
```

Example output:
```
0
  0_0
    0_0_0
  0_1
```

To decompile only a specific function:

```
luadec -f 0_1 test.lua
```

Sources: [luadec/luadec.c:382-391](), [ReadMe.md:37-47]()

## Local Variable Handling

luadec offers several options for handling local variables:

1. **Automatic guessing** (default behavior): luadec tries to guess local variable scopes.

2. **Manual specification** using `-l` or `-l2` options:
   - `-l` format: `startpc,endpc,startpc;startpc,endpc`
   - `-l2` format: `startpc-endpc,startpc-endpc;`

3. **Disabling guessing** with `-dg` option.

4. **Treating all registers as locals** with `-a` option.

The local variable guessing algorithm can be examined in the `luaU_guess_locals` function which is called in the main function if the `guess_locals` flag is enabled.

Sources: [luadec/luadec.c:99-183](), [luadec/luadec.c:185-230]()

## Validation and Testing

The `-fc` (function check) option is a powerful feature that compiles the decompiled function and compares it with the original bytecode. This helps validate the accuracy of the decompilation process.

Example output from function comparison:
```
-- function check pass 0
-- function check fail 0_0 : cannot compile
-- function check fail 0_1 : different code size; sizecode org: 66, decompiled: 67, same: 47;
```

This indicates:
- The main function (0) decompiled correctly
- Function 0_0 couldn't be recompiled after decompilation
- Function 0_1 decompiled but produced different bytecode

The test-long.bat script in the bin directory runs comprehensive tests using this feature.

Sources: [luadec/luadec.c:50](), [ReadMe.md:49-55](), [bin/test-long.bat:1-42]()

## Internal Processing Flow

```mermaid
flowchart TD
    A["main()"] --> B["Parse Command Line Options"]
    B --> C["Initialize Operators"]
    C --> D["Open Lua State"]
    D --> E["Load Files"]
    E --> F["Combine Functions"]
    
    F --> G{Decision Points}
    G --> |"printfuncnum=1"| H["Print Function Structure"]
    G --> |"stripping=1"| I["Strip Debug Info"]
    G --> |"guess_locals=1"| J["Guess Local Variables"]
    
    G --> K{Output Mode}
    K --> |"disassemble=1"| L["Disassemble"]
    K --> |"funcnumstr set"| M["Process Specific Function"]
    K --> |"default"| N["Decompile All"]
    
    L & M & N --> O["Output Results"]
    O --> P["Close Lua State"]
```

**Diagram: Internal processing flow of luadec**

Sources: [luadec/luadec.c:408-490]()

## Version Compatibility

luadec is designed to work with different Lua versions:

- Lua 5.1 (full support)
- Lua 5.2 (experimental support)
- Lua 5.3 (experimental support)

The output header includes the version information to indicate which Lua version was used:

```
-- Decompiled using luadec 2.2 rev: [revision] for [Lua version] from https://github.com/viruscamp/luadec
```

For version-specific compatibility details, see [Cross-Version Compatibility](#4).

Sources: [luadec/luadec.c:36-38](), [luadec/luadec.c:444-458]()

## Examples

### Basic Decompilation

```
luadec script.luac
```

### Decompile and Save to File

```
luadec script.luac > decompiled.lua
```

### Disassemble Instead of Decompile

```
luadec -dis script.luac
```

### Work with Specific Functions

```
# First identify functions
luadec -pn script.lua

# Then decompile a specific function
luadec -f 0_2 script.lua
```

### Debug Decompilation Process

```
luadec -d script.lua
```

### Test Decompilation Accuracy

```
luadec -fc script.lua
```

### Complex Example

```
luadec -fc -se UTF8 -f 0_1 -a script.luac
```
This decompiles only function 0_1, treats all registers as locals, uses UTF8 encoding for strings, and performs a function comparison check.

Sources: [ReadMe.md:29-56](), [luadec/luadec.c:232-316]()

## Relation to Other Tools

luadec is part of a suite of tools that includes:

1. **luadec** - Main decompiler (this document)
2. **luaopswap** - Utility for manipulating Lua opcodes ([luaopswap Utility](#3.2))
3. **luareplace** - Utility for replacing functions in Lua bytecode ([luareplace Utility](#3.3))
4. **ChunkSpy** - Disassembler integrated into the system ([ChunkSpy Disassembler](#3.4))

While luadec focuses on decompilation, the other tools provide complementary functionality for more advanced bytecode manipulation.

Sources: [luaopswap/luaopswap.c:29-30](), [luareplace/luareplace.c:29-30]()

## Summary

The luadec command-line interface provides a comprehensive set of tools for decompiling, disassembling, and analyzing Lua bytecode. With options ranging from simple decompilation to advanced function comparison and local variable handling, it offers flexibility to meet different bytecode analysis needs.

For complex Lua bytecode analysis tasks, consider using luadec in conjunction with the other tools in the suite to achieve your objectives.

---

# Page: luaopswap Utility

# luaopswap Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



## Purpose and Scope

The luaopswap utility is a specialized tool within the LuaDec ecosystem that manipulates Lua bytecode by swapping opcodes. This document covers the functionality, usage, and internal workings of the luaopswap utility. For information about the main decompiler functionality, see [luadec Command-Line Interface](#3.1). For information about function replacement, see [luareplace Utility](#3.3).

## Overview

luaopswap serves as a bytecode manipulation tool that allows users to replace opcodes in Lua bytecode files with different opcodes according to a mapping specification. This is particularly useful for:

1. Analyzing and manipulating obfuscated Lua bytecode
2. Reversing non-standard Lua implementations
3. Converting bytecode between different Lua environments with custom opcodes
4. Studying opcode-level differences between Lua implementations

```mermaid
graph TD
    A["Lua Bytecode File (.luac)"] --> B["luaopswap Utility"]
    B --> C["Modified Lua Bytecode File"]
    D["Opcode Mapping File"] --> B
    
    subgraph "Internal Processing"
        E["Parse Opcodes Mapping"]
        F["Load Bytecode"]
        G["Swap Opcodes"]
        H["Write Modified Bytecode"]
    end
    
    B --> E
    E --> F
    F --> G
    G --> H
    H --> C
```

Sources: [luadec/luaopswap.c:193-209]()

## Command-line Usage

The luaopswap utility supports several command-line options for different operations:

```
LuaOpSwap [options] <input.luac> [opcodes.txt]
```

| Option | Description |
|--------|-------------|
| `-template` | Output luaopswap.txt template to stdout and exit |
| `-lua` | Output allopcodes.lua to stdout and exit |
| `-o name` | Output to file 'name' (default is "luaopswap.luac") |
| `-gs` | Compare input.luac with x86-standard allopcodes.luac to generate opcodes.txt |
| `-gf` | Compare input.luac with a fresh compiled allopcodes.lua to generate opcodes.txt |
| `-v` | Show version information |
| `--` | Stop handling options |

Sources: [luadec/luaopswap.c:66-88]()

## Opcode Mapping Format

The opcode mapping file is a text file that defines how opcodes should be swapped. Each line contains two opcode identifiers:

```
<source_opcode> <target_opcode>
```

Where each opcode can be specified either by its numeric value or by its name as defined in the Lua VM. For example:

```
0 MOVE
1 LOADK
```

This example would swap opcode 0 with the MOVE opcode and opcode 1 with the LOADK opcode.

Sources: [luadec/luaopswap.c:143-156](), [luadec/luaopswap.c:161-194]()

## Internal Architecture

The luaopswap utility follows a simple pipeline architecture for processing bytecode:

```mermaid
flowchart LR
    A["Input LUAC File"] --> B["Load Proto"]
    B --> C["Generate Op2op Mapping"]
    C --> D["Swap OpCodes"]
    D --> E["Write Modified LUAC"]
    
    F["Opcodes.txt File"] --> C
    
    subgraph "Op2op Mapping"
        G["Parse Mapping File"]
        H["Build Opcode Translation Table"]
        I["Validate Opcodes"]
    end
    
    C --> G
    G --> H
    H --> I
    
    subgraph "Swap Implementation"
        J["Process Function Code"]
        K["Recursively Process Subfunctions"]
        L["Replace Opcode in Each Instruction"]
    end
    
    D --> J
    J --> K
    J --> L
```

Sources: [luadec/luaopswap.c:196-209](), [luadec/luaopswap.c:161-194]()

## Opcode Swapping Process

The core functionality of luaopswap is the opcode swapping process, which is implemented in the `swapOpCode` function. Here's how it works:

```mermaid
graph TD
    A["Proto Structure"] --> B["Iterate Through Code"]
    B --> C{"For Each Instruction"}
    C --> D["Extract Current Opcode"]
    D --> E["Look Up Replacement in op2op Table"]
    E --> F["Replace Opcode in Instruction"]
    F --> G["Store Modified Instruction"]
    C --> H["Recursively Process Subfunctions"]
    H --> I["Return Modified Proto"]
```

Key code entities involved:
- `Proto structure`: Represents a Lua function prototype including its bytecode
- `op2op array`: Maps source opcodes to target opcodes
- `SET_OPCODE/GET_OPCODE`: Macros for manipulating instruction opcodes

Sources: [luadec/luaopswap.c:196-209]()

## Opcode Mapping Generation

luaopswap can also automatically generate opcode mappings by comparing a target Lua bytecode file with reference bytecode:

```mermaid
graph LR
    A["Input LUAC File"] --> B["Load Input Proto"]
    C["Reference LUAC"] --> D["Load Reference Proto"]
    
    B --> E["Compare Proto Structures"]
    D --> E
    
    E --> F["Generate op2op Mapping"]
    F --> G["Print Mapping"]
    
    subgraph "Reference Sources"
        H["allopcodes.luac (Standard)"]
        I["Fresh Compiled allopcodes.lua"]
    end
    
    H --> C
    I --> C
```

Sources: [luadec/luaopswap.c:211-240](), [luadec/luaopswap.c:242-278]()

## Cross-Version Compatibility

The luaopswap utility maintains compatibility with different Lua versions (5.1, 5.2, and 5.3) through the compatibility layer defined in lua-compat.h. This includes handling differences in:

- Proto structure definitions
- Opcode format and limits
- Function upvalue handling
- Bytecode dump and load functions

Sources: [luadec/luaopswap.c:1-18]()

## Implementation Details

### Opcode Translation Table

The opcode translation is implemented using a simple array mapping:

```
int op2op[OP2OP_SIZE];
```

Where `OP2OP_SIZE` is defined as `(1<<SIZE_OP)`, which corresponds to the maximum number of possible opcodes in the Lua VM (typically 64 for SIZE_OP=6).

Sources: [luadec/luaopswap.c:158-159]()

### Function Processing

The `swapOpCode` function processes a Lua function prototype (`Proto` structure) recursively:

1. Iterates through all instructions in the function's bytecode
2. For each instruction, extracts the opcode
3. Looks up the replacement opcode in the op2op table
4. Replaces the opcode in the instruction
5. Recursively processes all subfunctions

Sources: [luadec/luaopswap.c:196-209]()

### Output Generation

After processing, the modified bytecode is written to an output file using the standard Lua dump function:

```
luaU_dump(L, f, writer, D, 0);
```

This ensures that the output file follows the proper Lua bytecode format.

Sources: [luadec/luaopswap.c:338-344]()

## Use Cases

### Analyzing Obfuscated Code

When dealing with Lua bytecode that has been obfuscated by swapping opcodes, luaopswap can be used to reverse the obfuscation by applying the inverse opcode mapping.

### Custom Lua Implementations

Some applications or games use modified Lua VMs with custom opcode assignments. luaopswap can help convert bytecode between standard Lua and these custom implementations.

### Educational Use

The tool is valuable for educational purposes, allowing users to understand how opcodes are used in Lua bytecode and how modifications affect execution.

## Integration with LuaDec

luaopswap is one of three main command-line tools in the LuaDec system:

```mermaid
graph TD
    A["Lua Bytecode"] --> B["LuaDec System"]
    B --> C["luadec"]
    B --> D["luaopswap"]
    B --> E["luareplace"]
    
    C --> F["Decompiled Lua Source"]
    D --> G["Modified Lua Bytecode"]
    E --> H["Function-replaced Lua Bytecode"]
    
    subgraph "Typical Workflow"
        I["1. Swap Opcodes if Needed"]
        J["2. Decompile Code"]
        K["3. Replace Functions if Needed"]
    end
    
    D --> I
    I --> J
    J --> K
    C --> J
    E --> K
```

Sources: [luadec/luaopswap.c:292-351]()

## Error Handling

luaopswap includes robust error handling for various scenarios:

- Invalid opcode mappings
- File I/O errors
- Invalid Lua bytecode format
- Proto structure compatibility checks

Error messages are displayed with appropriate context, and the program exits with a non-zero status code in case of errors.

Sources: [luadec/luaopswap.c:52-64](), [luadec/luaopswap.c:61-64]()

---

# Page: luareplace Utility

# luareplace Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



## Purpose and Overview

The luareplace utility is a specialized tool within the LuaDec system that allows you to replace a specific function in a Lua bytecode file with a function from another Lua bytecode file. This can be useful for patching or modifying compiled Lua code without having to recompile the entire file. Unlike the main decompiler ([luadec](#3.1)) or the opcode swapper ([luaopswap](#3.2)), luareplace focuses specifically on function replacement within compiled Lua bytecode.

The utility provides options to replace individual functions or entire hierarchies of functions, with safeguards to ensure compatibility between the source and destination functions.

Sources: [luadec/luareplace.c:1-37]()

## Command Line Interface

luareplace accepts the following command-line options:

```
Usage: luareplace [options] <dest.lua> <dest num> <src.lua> <src num>

Options:
  -o name  output to file 'name' (default is "luareplace.out")
  -pn      print all sub function numbers of <dest.lua> and exit
  -ls      turn strict mode off, try to replace incompatible functions
  -rs      replace sub functions of dest function with those of src function
  -v       show version information
```

The main parameters are:
- `<dest.lua>`: The destination Lua bytecode file that will be modified
- `<dest num>`: The function number in the destination file that should be replaced
- `<src.lua>`: The source Lua bytecode file containing the replacement function
- `<src num>`: The function number in the source file to use as replacement

Sources: [luadec/luareplace.c:62-83](), [luadec/luareplace.c:87-124]()

## Function Numbering System

luareplace uses a hierarchical numbering system to identify functions within Lua bytecode. The root function is always numbered `0`, and sub-functions are referenced using a path-like notation with underscores.

```
0       - The root function
0_0     - First sub-function of the root function
0_1     - Second sub-function of the root function
0_0_0   - First sub-function of the first sub-function of the root function
```

You can use the `-pn` option to print the function structure of a file to see all available function numbers:

```
$ luareplace -pn script.lua
0
  0_0
    0_0_0
    0_0_1
  0_1
```

Sources: [luadec/luareplace.c:126-135](), [luadec/luareplace.c:142-174]()

## Function Replacement Process

The function replacement process follows these steps:

1. Load the destination and source Lua bytecode files
2. Find the target function in each file using the provided function numbers
3. Check compatibility between the functions
4. Replace the function (and optionally its sub-functions)
5. Write the modified bytecode to the output file

The diagram below illustrates this process:

```mermaid
flowchart TD
    A["Parse Command Line Arguments"] --> B["Load Destination File"]
    B --> C["Find Target Function in Destination"]
    A --> D["Load Source File"]
    D --> E["Find Target Function in Source"]
    C --> F["Check Function Compatibility"]
    E --> F
    F --> G{"Strict Mode?"}
    G -->|"Yes and Incompatible"| H["Error: Incompatible Functions"]
    G -->|"No or Compatible"| I{"Replace Sub-functions?"}
    I -->|"Yes"| J["Replace All Sub-functions"]
    I -->|"No"| K["Replace Only Target Function"]
    J --> L["Write Output File"]
    K --> L
```

Sources: [luadec/luareplace.c:246-357](), [luadec/luareplace.c:208-217](), [luadec/luareplace.c:219-238]()

## Function Compatibility Checking

Before replacing a function, luareplace checks the compatibility between the source and destination functions. It examines:

1. Number of parameters (`numparams`)
2. Number of upvalues (`nups`)
3. Vararg flag (`is_vararg`)

By default, luareplace runs in strict mode, which prevents replacement if there are compatibility issues. You can disable strict mode with the `-ls` option, but note that replacing incompatible functions may lead to runtime errors.

```mermaid
flowchart TD
    A["checkProto Function"] --> B["Compare numparams"]
    B --> C["Compare nups"]
    C --> D["Compare is_vararg"]
    D --> E{"Any Differences?"}
    E -->|"Yes"| F["Generate Warning Message"]
    F --> G{"Strict Mode?"}
    G -->|"Yes"| H["Block Replacement"]
    G -->|"No"| I["Allow Replacement with Warning"]
    E -->|"No"| J["Allow Replacement"]
```

Note that for Lua 5.2 and 5.3, replacement will always fail if the number of upvalues differs, regardless of strict mode setting.

Sources: [luadec/luareplace.c:176-206]()

## Function Structure in Lua Bytecode

Understanding how functions are structured in Lua bytecode is essential for using luareplace effectively. Each function in Lua is represented by a `Proto` structure, which contains its bytecode, constants, upvalues, and sub-functions.

The relationship between functions is depicted in the diagram below:

```mermaid
graph LR
    A["Root Function (Proto)"] --> B["Sub-function 0 (Proto)"]
    A --> C["Sub-function 1 (Proto)"]
    A --> D["Sub-function n (Proto)"]
    B --> E["Sub-sub-function 0 (Proto)"]
    B --> F["Sub-sub-function 1 (Proto)"]
    
    subgraph "Function State"
        G["Bytecode (code)"]
        H["Constants (k)"]
        I["Upvalues (upvalues)"]
        J["Parameters (numparams)"]
        K["Vararg Flag (is_vararg)"]
    end
```

When replacing a function, luareplace maintains the upvalue references from the original function to preserve the closure environment.

Sources: [luadec/luareplace.c:137-141](), [luadec/luareplace.c:208-217]()

## Sub-function Replacement

With the `-rs` option, luareplace can replace all sub-functions of the target function with corresponding sub-functions from the source function. This is useful when you need to update an entire module or class that consists of multiple related functions.

The sub-function replacement process:

1. For each sub-function in the destination (up to the minimum of destination and source sub-function counts):
   - Check compatibility between corresponding sub-functions
   - Replace the sub-function, preserving upvalue references
2. If the source and destination have different numbers of sub-functions, a warning is displayed

Note that sub-function replacement can only replace existing sub-functions; it cannot add or remove sub-functions.

Sources: [luadec/luareplace.c:219-238]()

## Implementation Details

### Key Functions and Data Structures

| Function | Purpose |
|----------|---------|
| `findParentFunction` | Locates a function within the function hierarchy based on its number |
| `checkProto` | Verifies compatibility between two function prototypes |
| `replaceFunction` | Replaces a single function while preserving upvalue references |
| `replaceSubFunctions` | Replaces all sub-functions of a function |
| `printFuncStructure` | Outputs the function hierarchy for the `-pn` option |

The main data structure used throughout the code is the Lua `Proto` structure, which represents a function in Lua bytecode and contains:

- Bytecode instructions
- Constants
- Sub-functions (as an array of Proto pointers)
- Upvalues
- Debug information
- Function metadata (parameter count, vararg flag, etc.)

Sources: [luadec/luareplace.c:142-174](), [luadec/luareplace.c:176-206](), [luadec/luareplace.c:208-217](), [luadec/luareplace.c:219-238]()

### Cross-version Compatibility

luareplace handles differences between Lua versions (5.1, 5.2, and 5.3) through conditional compilation and the compatibility layer (`lua-compat.h`). This ensures that the utility works correctly across different Lua versions.

Some version-specific behaviors:
- In Lua 5.2 and 5.3, function replacement will fail if the number of upvalues differs, even in non-strict mode
- Upvalue handling differs between Lua 5.1 and later versions due to changes in the upvalue structure

Sources: [luadec/luareplace.c:198-204]()

## Usage Examples

### Basic Function Replacement

To replace function number `0_1` in `destination.luac` with function number `0_0` from `source.luac`:

```
luareplace destination.luac 0_1 source.luac 0_0
```

This will create a file named `luareplace.out` containing the modified bytecode.

### Custom Output File

To specify a different output file:

```
luareplace -o patched.luac destination.luac 0_1 source.luac 0_0
```

### Replacing Sub-functions

To replace function `0_1` and all its sub-functions:

```
luareplace -rs destination.luac 0_1 source.luac 0_0
```

### Viewing Function Structure

To view the function structure of a file:

```
luareplace -pn script.luac
```

### Lenient Mode for Incompatible Functions

To attempt replacement even if functions have compatibility issues:

```
luareplace -ls destination.luac 0_1 source.luac 0_0
```

Sources: [luadec/luareplace.c:246-357]()

---

# Page: ChunkSpy Disassembler

# ChunkSpy Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChunkSpy/ChunkSpy51.lua](ChunkSpy/ChunkSpy51.lua)
- [ChunkSpy/ChunkSpy52.lua](ChunkSpy/ChunkSpy52.lua)
- [ChunkSpy/ChunkSpy53.lua](ChunkSpy/ChunkSpy53.lua)
- [bin/ChunkSpy-Test.bat](bin/ChunkSpy-Test.bat)
- [bin/ChunkSpy51.bat](bin/ChunkSpy51.bat)
- [bin/ChunkSpy52.bat](bin/ChunkSpy52.bat)
- [bin/ChunkSpy53.bat](bin/ChunkSpy53.bat)

</details>



ChunkSpy is a Lua bytecode disassembler that provides detailed analysis of Lua compiled files. It enables developers to inspect, understand, and verify Lua bytecode across different Lua versions (5.1, 5.2, and 5.3). As a standalone tool in the LuaDec system, ChunkSpy provides bytecode analysis capabilities that complement the decompilation process. For the main decompiler functionality, see [Core Decompilation System](#2).

## 1. Overview

ChunkSpy translates binary Lua bytecode into a human-readable format, exposing all aspects of the compiled file:

- Header information (signature, version, format)
- Constants table (strings, numbers, booleans)
- Function prototypes and their relationships
- Instructions with detailed operand explanations
- Debug information (line numbers, local variables, upvalues)

The tool can process both source files (using the Lua compiler internally) and pre-compiled Lua bytecode files.

Sources: [ChunkSpy/ChunkSpy52.lua:1-34](), [ChunkSpy/ChunkSpy51.lua:1-34](), [ChunkSpy/ChunkSpy53.lua:1-34]()

## 2. Architecture

ChunkSpy's architecture is modular and organized around key bytecode processing components.

### 2.1 Component Structure

```mermaid
graph TD
    A["Input"] --> B["ChunkSpy"]
    B --> C["Output"]

    subgraph "ChunkSpy System"
        D["Configuration Layer"] --> E["Bytecode Parser"]
        E --> F["Instruction Decoder"]
        F --> G["Display Formatter"]
        
        H["Number Handler"] --> E
        I["Platform Detector"] --> D
    end

    subgraph "Input Types"
        J["Lua Source Files (.lua)"]
        K["Compiled Bytecode (.luac)"]
        L["Raw Input (Interactive)"]
    end

    subgraph "Output Formats"
        M["Detailed Listing"]
        N["Brief Assembly"]
        O["Statistical Analysis"]
        P["Rewritten Bytecode"]
    end

    J --> A
    K --> A
    L --> A
    B --> M
    B --> N
    B --> O
    B --> P
```

Sources: [ChunkSpy/ChunkSpy52.lua:70-126](), [ChunkSpy/ChunkSpy52.lua:396-510]()

### 2.2 Bytecode Processing Flow

The disassembly process follows a consistent parsing and interpretation sequence:

```mermaid
sequenceDiagram
    participant User
    participant ChunkSpy
    participant Parser
    participant Decoder
    participant Formatter

    User->>ChunkSpy: Input file or source
    ChunkSpy->>ChunkSpy: Configure environment
    ChunkSpy->>Parser: Pass input data
    
    Parser->>Parser: Read header
    Parser->>Parser: Parse constants
    Parser->>Parser: Extract function prototypes
    
    loop For each instruction
        Parser->>Decoder: Process instruction bytes
        Decoder->>Decoder: Decode fields (opcode, A, B, C, etc.)
        Decoder->>Decoder: Determine instruction format
        Decoder->>Formatter: Pass decoded instruction
        Formatter->>Formatter: Format with descriptions
        Formatter->>ChunkSpy: Return formatted output
    end
    
    ChunkSpy->>User: Display or save results
```

Sources: [ChunkSpy/ChunkSpy52.lua:528-685](), [ChunkSpy/ChunkSpy52.lua:693-1088]()

## 3. Key Components

### 3.1 Configuration System

ChunkSpy uses a flexible configuration system to handle different bytecode formats across Lua versions and platforms. The system includes:

| Configuration Category | Description | Example Settings |
|------------------------|-------------|------------------|
| Platform Profiles | Defines bytecode characteristics for different environments | Endianness, integer size, number format |
| Display Options | Controls output formatting and verbosity | Hex display, position format, indentation |
| Version Constants | Lua version-specific bytecode constants | Opcodes, type tags, instruction formats |
| Instruction Formats | Field sizes and layouts for different instruction types | SIZE_OP, SIZE_A, SIZE_B, SIZE_C |

Sources: [ChunkSpy/ChunkSpy52.lua:84-116](), [ChunkSpy/ChunkSpy52.lua:158-194]()

### 3.2 Instruction Decoder

The instruction decoder component extracts and interprets individual bytecode instructions. It supports multiple instruction formats:

```mermaid
graph TD
    subgraph "Instruction Formats"
        A["Raw Bytecode\n(4 bytes)"]
        
        B["iABC Format\n|  B  |  C  |  A  | Opcode |"]
        C["iABx Format\n|    Bx    |  A  | Opcode |"]
        D["iAsBx Format\n|   sBx    |  A  | Opcode |"]
        E["iAx Format\n|      Ax      | Opcode |"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end
    
    subgraph "Field Extraction"
        F["DecodeInst()"]
        G["DecodeInit()"]
        
        F --> H["Extract opcode"]
        F --> I["Extract operands"]
        F --> J["Determine format"]
        G --> K["Calculate masks"]
        G --> L["Set up field sizes"]
    end
    
    A --> F
    G --> F
```

Sources: [ChunkSpy/ChunkSpy52.lua:528-685](), [ChunkSpy/ChunkSpy52.lua:505-522]()

### 3.3 Number Handling

Lua bytecode represents numbers in platform-dependent formats. ChunkSpy includes specialized conversion functions to handle different number representations:

| Number Type | Conversion From | Conversion To | Description |
|-------------|----------------|---------------|-------------|
| double | convert_from_double | convert_to["double"] | IEEE754 double-precision (8 bytes) |
| single | convert_from_single | convert_to["single"] | IEEE754 single-precision (4 bytes) |
| int | convert_from_int | convert_to["int"] | Platform-dependent integer |
| long long | convert_from["long long"] | convert_to["long long"] | 64-bit integer (limited precision) |

Sources: [ChunkSpy/ChunkSpy52.lua:222-367](), [ChunkSpy/ChunkSpy53.lua:256-390]()

### 3.4 Display Formatter

The display formatter provides multiple ways to view the disassembled bytecode:

1. **Detailed Format**: Shows position, hex data, and descriptions
2. **Brief Format**: Assembly-style instruction listing
3. **Statistical Information**: Summary of bytecode characteristics

Source: [ChunkSpy/ChunkSpy52.lua:373-523]()

## 4. Version Support

ChunkSpy provides specific implementations for different Lua versions:

```mermaid
graph LR
    A["ChunkSpy Core"]
    
    subgraph "Version-Specific Implementations"
        B["ChunkSpy51.lua\n(Lua 5.1)"]
        C["ChunkSpy52.lua\n(Lua 5.2)"]
        D["ChunkSpy53.lua\n(Lua 5.3)"]
    end
    
    subgraph "Version Differences"
        E["Opcode Tables"]
        F["Instruction Formats"]
        G["Header Structure"]
        H["Type Representations"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    C --> E
    C --> F
    C --> G
    C --> H
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Each version supports specific bytecode formats and instruction sets:

| Version | File | Key Differences |
|---------|------|-----------------|
| Lua 5.1 | ChunkSpy51.lua | Original instruction set, no LUAC_TAIL in header |
| Lua 5.2 | ChunkSpy52.lua | Added LOADKX, GETTABUP, SETTABUP, EXTRAARG opcodes |
| Lua 5.3 | ChunkSpy53.lua | Added bit operations, integer division, improved number typing |

Sources: [ChunkSpy/ChunkSpy51.lua:556-565](), [ChunkSpy/ChunkSpy52.lua:563-572](), [ChunkSpy/ChunkSpy53.lua:586-597]()

## 5. Command-Line Interface

ChunkSpy offers a comprehensive command-line interface with multiple options:

```
usage: ChunkSpy[51|52|53].lua [options] [filenames]

options:
  -h, --help        prints usage information
  --stats           prints some statistical information
  --brief           generate assembly-style brief listing
  --auto            auto detects binary chunk profile
  -o <file>         specify file name to write output listing
  --source <file>   generate listing from a Lua source file
  --rewrite "plat"  generate binary chunk using given profile
  --run             convert to local format, load and execute
  --test            perform internal tests only
  --sample          generate sample listing only
  --interact        *interactive mode*, output brief listings
```

The batch files in the `bin` directory provide convenient shortcuts for running ChunkSpy with different Lua versions:
- ChunkSpy51.bat - For Lua 5.1
- ChunkSpy52.bat - For Lua 5.2
- ChunkSpy53.bat - For Lua 5.3

Sources: [ChunkSpy/ChunkSpy52.lua:36-60](), [bin/ChunkSpy51.bat:1-2](), [bin/ChunkSpy52.bat:1-2](), [bin/ChunkSpy53.bat:1-2]()

## 6. Integration with LuaDec

ChunkSpy serves as a complementary tool to the main LuaDec decompiler system. While LuaDec transforms bytecode back into source code, ChunkSpy provides detailed insights into the bytecode structure itself.

```mermaid
graph TD
    A["Lua Source (.lua)"] --> B["Lua Compiler (luac)"]
    B --> C["Bytecode (.luac)"]
    
    C --> D["ChunkSpy"] 
    C --> E["LuaDec Decompiler"]
    
    D --> F["Bytecode Analysis"]
    E --> G["Reconstructed Source"]
    
    F --> H["Understanding Bytecode"]
    F --> I["Debugging Decompilation"]
    F --> J["Performance Analysis"]
    
    subgraph "LuaDec System"
        E
        D
    end
```

ChunkSpy can help LuaDec users by:
1. Providing insights when decompilation produces unexpected results
2. Helping to understand the underlying bytecode structure
3. Supporting development of new decompilation techniques
4. Verifying correct bytecode generation and transformation

Sources: [ChunkSpy/ChunkSpy52.lua:1-17](), [bin/ChunkSpy-Test.bat:1-64]()

## 7. Usage Examples

### 7.1 Basic Disassembly

To disassemble a compiled Lua file:

```
> lua ChunkSpy52.lua example.luac
```

Output will include:
- File header information
- Constants table
- Function prototypes
- Line by line instruction decoding with comments

### 7.2 Assembly-Style Output

For a more compact, assembly-like representation:

```
> lua ChunkSpy52.lua --brief example.luac
```

### 7.3 Interactive Mode

For exploring and analyzing bytecode interactively:

```
> lua ChunkSpy52.lua --interact
```

This allows you to input code snippets directly and see the corresponding bytecode.

### 7.4 Cross-Version Analysis

To analyze bytecode across different Lua versions:

```
> lua ChunkSpy51.lua --auto example.luac
> lua ChunkSpy52.lua --auto example.luac
> lua ChunkSpy53.lua --auto example.luac
```

The `--auto` flag helps detect bytecode format automatically, enhancing cross-version compatibility.

Sources: [ChunkSpy/ChunkSpy52.lua:36-60](), [bin/ChunkSpy-Test.bat:13-32]()

## 8. Summary

ChunkSpy is a sophisticated Lua bytecode analysis tool that provides detailed insight into compiled Lua files. It supports multiple Lua versions (5.1, 5.2, and 5.3) and offers various output formats to suit different analysis needs. Within the LuaDec system, ChunkSpy serves as a valuable tool for understanding bytecode structure, aiding in debugging and enhancing decompilation techniques.

The modular design, with separate components for configuration, decoding, and formatting, allows for flexible adaptation to different bytecode formats and display preferences. With its comprehensive command-line interface and interactive mode, ChunkSpy provides both automated analysis capabilities and interactive exploration options.

---

# Page: Cross-Version Compatibility

# Cross-Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)

</details>



## Purpose and Scope

This document describes how LuaDec manages compatibility across different Lua versions (5.1, 5.2, and 5.3). LuaDec is designed to decompile Lua bytecode from various Lua versions while maintaining a unified codebase. This page covers the overall compatibility architecture, version detection mechanisms, and key differences that need to be addressed when supporting multiple Lua versions. For specific details on support for individual Lua versions, see [Lua 5.1 Support](#4.1), [Lua 5.2 Support](#4.2), and [Lua 5.3 Support](#4.3).

## Compatibility Layer Architecture

LuaDec implements a compatibility layer that abstracts away differences between Lua versions, allowing the core decompilation logic to function consistently across all supported versions. This layer handles variations in bytecode structure, opcode definitions, and API interfaces.

```mermaid
graph TD
    A["Lua Bytecode Input"] --> B["Version Detection"]
    B --> C{"Version-Specific Handling"}
    C -->|"Lua 5.1"| D["Lua 5.1 Compatibility Module"]
    C -->|"Lua 5.2"| E["Lua 5.2 Compatibility Module"]
    C -->|"Lua 5.3"| F["Lua 5.3 Compatibility Module"]
    D --> G["Common Interface"]
    E --> G
    F --> G
    G --> H["Core Decompilation Engine"]
    H --> I["Decompiled Lua Source Code"]

    subgraph "Compatibility Layer"
        B
        C
        D
        E
        F
        G
    end
```

The compatibility layer's primary function is to normalize the different Lua versions' bytecode structures and opcodes into a common interface that the core decompilation engine can process consistently.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Version-Specific Differences

Each Lua version introduces changes to bytecode format, opcodes, and language features that must be addressed in the decompiler. The following table summarizes the major differences between supported Lua versions:

| Feature | Lua 5.1 | Lua 5.2 | Lua 5.3 |
|---------|---------|---------|---------|
| Upvalue handling | Distinct GETUPVAL/SETUPVAL opcodes | Uses GETTABUP/SETTABUP | Same as 5.2 |
| Global variables | Direct GETGLOBAL/SETGLOBAL opcodes | Uses environment table (_ENV) | Same as 5.2 |
| Bitwise operations | None (requires external library) | None (requires external library) | Built-in bitwise operators |
| Integer/float division | Single division operator | Single division operator | Distinct operators (/ and //) |
| Number representation | Single number type | Single number type | Integer/float distinction |
| Yieldable operations | Limited | Expanded | Further expanded |
| Table constructor format | Original format | Enhanced format | Same as 5.2 |

These differences require version-specific handling in the decompiler to correctly interpret bytecode and generate appropriate Lua source code.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Opcode Mapping System

The opcode mapping system is a critical component of the cross-version compatibility layer. It translates between different opcode sets and ensures that the decompiler correctly interprets bytecode instructions across Lua versions.

```mermaid
graph TD
    A["Bytecode Instructions"] --> B["Opcode Identification"]
    B --> C{"Lua Version"}
    C -->|"5.1"| D["Lua 5.1 Opcode Map"]
    C -->|"5.2"| E["Lua 5.2 Opcode Map"]
    C -->|"5.3"| F["Lua 5.3 Opcode Map"]
    D --> G["Normalized Internal Opcode Representation"]
    E --> G
    F --> G
    G --> H["Instruction Interpreter"]
    H --> I["AST Builder"]
    
    subgraph "Version-Specific Components"
        D
        E
        F
    end
    
    subgraph "Common Components"
        G
        H
        I
    end
```

Each Lua version has its own set of opcodes, and some opcodes have been added, removed, or modified between versions. The mapping system ensures that these differences are abstracted away from the core decompilation logic.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Test Files for Cross-Version Validation

LuaDec includes test files that demonstrate all opcodes for each supported Lua version. These files serve as both examples of version-specific features and as test cases for verifying the decompiler's cross-version compatibility.

### Lua 5.1 Test File

The Lua 5.1 test file (allopcodes-5.1.lua) includes examples of all opcodes available in Lua 5.1, including the direct global variable access opcodes (GETGLOBAL/SETGLOBAL) that were removed in later versions.

### Lua 5.2 Test File

The Lua 5.2 test file (allopcodes-5.2.lua) demonstrates the changes introduced in Lua 5.2, including the new environment table (_ENV) approach to global variables and updated upvalue handling.

### Lua 5.3 Test File

The Lua 5.3 test file (allopcodes-5.3.lua) adds examples of the new features in Lua 5.3, particularly the bitwise operations (`&`, `|`, `~`, `<<`, `>>`) and integer division (`//`).

The test files are processed during build to generate header files that are incorporated into the codebase, ensuring that the decompiler can correctly handle all opcodes across all supported versions.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua, luadec/gen-allopcodes-h.cmd

## Build System Integration

The build system integrates version-specific components through header generation and conditional compilation. This approach allows the codebase to maintain a unified structure while accommodating version-specific differences.

```mermaid
graph TD
    A["Build Process"] --> B["Version Detection"]
    B --> C{"Generate Version-Specific Headers"}
    C -->|"Lua 5.1"| D["Generate Lua 5.1 Headers"]
    C -->|"Lua 5.2"| E["Generate Lua 5.2 Headers"]
    C -->|"Lua 5.3"| F["Generate Lua 5.3 Headers"]
    D --> G["Compile with Version-Specific Flags"]
    E --> G
    F --> G
    G --> H["Link with Corresponding Lua Library"]
    H --> I["Final Executable"]
    
    subgraph "Header Generation Scripts"
        J["gen-allopcodes-h.cmd"]
        K["gen-git-srcversion.cmd"]
    end
    
    J --> D
    J --> E
    J --> F
    K --> G
```

The header generation process converts the test files into C headers that are included in the build, providing version-specific opcode definitions and structures to the compiler.

Sources: luadec/gen-allopcodes-h.cmd, luadec/gen-git-srcversion.cmd

## Common Interface for Version-Specific Operations

The compatibility layer provides a common interface that normalizes version-specific operations. This allows the core decompilation code to remain version-agnostic while still correctly handling the differences between Lua versions.

| Operation | Common Interface | Implementation Details |
|-----------|------------------|------------------------|
| Global variable access | Access via environment table | Maps to direct access in 5.1, _ENV in 5.2/5.3 |
| Upvalue handling | Unified upvalue access functions | Maps to version-specific opcodes |
| Bytecode parsing | Standard function signatures | Accounts for format differences internally |
| Function prototype access | Common accessor functions | Handles structural differences between versions |
| Constant table access | Unified constant lookup | Manages different constant types (e.g., integers in 5.3) |
| Stack management | Common push/pop functions | Adjusts for stack differences between versions |

This common interface is the key to maintaining a single codebase that can handle multiple Lua versions without extensive code duplication.

## Control Flow Differences

Different Lua versions have distinct control flow mechanisms at the bytecode level, which the decompiler must account for:

```mermaid
graph LR
    subgraph "Lua 5.1"
        A1["FORLOOP<br>TFORLOOP"] --> B1["Loop Handling"]
        C1["JMP<br>Limited Range"] --> D1["Conditional Jumps"]
    end
    
    subgraph "Lua 5.2/5.3"
        A2["FORLOOP<br>TFORCALL<br>TFORLOOP"] --> B2["Loop Handling"]
        C2["JMP<br>Extended Range"] --> D2["Conditional Jumps"]
    end
    
    B1 --> E["Common Control<br>Flow Analysis"]
    B2 --> E
    D1 --> E
    D2 --> E
    E --> F["AST Construction"]
```

Control flow mechanisms are normalized through the compatibility layer to provide a consistent view to the AST construction phase, despite the underlying differences in bytecode representation.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## The Challenge of Language Features

One of the more complex aspects of cross-version compatibility is handling language features that exist in some Lua versions but not others. The decompiler must generate code appropriate for the original version:

| Feature | Challenge | Solution |
|---------|-----------|----------|
| Bitwise operations | Native in 5.3, not in 5.1/5.2 | Detect and generate correct syntax based on version |
| Numeric for loops | Different bytecode in each version | Version-specific loop reconstruction logic |
| Function calls | Parameter/result handling varies | Normalize call conventions through compatibility layer |
| Table constructors | Format differences | Version-aware table constructor generation |
| Error handling | Different mechanisms | Unified error representation with version-specific output |

The decompiler's ability to produce version-appropriate code is critical for accurately representing the original program's intent.

## Conclusion

LuaDec's cross-version compatibility system is a sophisticated layer that abstracts away the differences between Lua versions, allowing the core decompilation engine to function consistently across all supported versions. This approach minimizes code duplication and maintenance burden while ensuring accurate decompilation results for each Lua version.

The system relies on careful version detection, normalized interfaces, and version-specific handling of key differences in opcodes, bytecode format, and language features. The test files for each version serve both as examples and validation tools to ensure proper cross-version functionality.

For more detailed information on support for specific Lua versions, refer to the dedicated pages for [Lua 5.1 Support](#4.1), [Lua 5.2 Support](#4.2), and [Lua 5.3 Support](#4.3).

---

# Page: Lua 5.1 Support

# Lua 5.1 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)
- [luadec/lundump-5.1.c](luadec/lundump-5.1.c)

</details>



## Purpose and Scope

This document details the support for Lua 5.1 bytecode in the LuaDec decompiler. It covers the specific components, bytecode format, opcodes, and implementation details related to Lua 5.1 compatibility within LuaDec. For information about other Lua versions, see [Lua 5.2 Support](#4.2) and [Lua 5.3 Support](#4.3).

## Lua 5.1 Bytecode Format

Lua 5.1 bytecode has a specific format that LuaDec must parse correctly to perform decompilation. The bytecode begins with a header containing signature, version, format information, and platform-specific data followed by function blocks.

### Lua 5.1 Bytecode Header Structure

```mermaid
graph TD
    A["LuaBytecodeHeader"] --> B["LUA_SIGNATURE"]
    A --> C["LUAC_VERSION (0x51)"]
    A --> D["LUAC_FORMAT (0)"]
    A --> E["Endianness"]
    A --> F["sizeof(int)"]
    A --> G["sizeof(size_t)"]
    A --> H["sizeof(Instruction)"]
    A --> I["sizeof(lua_Number)"]
    A --> J["lua_Number type"]
```

Sources: [luadec/lundump-5.1.c:184-190](), [luadec/lundump-5.1.c:214-227]()

### Function Prototype Structure

```mermaid
graph TD
    A["Proto Structure"] --> B["source"]
    A --> C["linedefined"]
    A --> D["lastlinedefined"]
    A --> E["nups (# upvalues)"]
    A --> F["numparams"]
    A --> G["is_vararg"]
    A --> H["maxstacksize"]
    A --> I["code (instructions)"]
    A --> J["constants (k)"]
    A --> K["prototypes (p)"]
    A --> L["debug information"]
    
    L --> M["lineinfo"]
    L --> N["locvars"]
    L --> O["upvalues"]
```

Sources: [luadec/lundump-5.1.c:161-181]()

## Lua 5.1 Opcodes and Instruction Set

Lua 5.1 uses a register-based virtual machine with a fixed-size 32-bit instruction format. Each instruction contains an opcode field and operand fields that vary depending on the instruction type.

### Lua 5.1 Instruction Categories

```mermaid
graph TD
    A["Lua 5.1 Opcodes"] --> B["Assignment (MOVE, LOADK, LOADBOOL, LOADNIL)"]
    A --> C["Table Operations (NEWTABLE, GETTABLE, SETTABLE)"]
    A --> D["Arithmetic Operations (ADD, SUB, MUL, DIV, MOD, POW, UNM)"]
    A --> E["Bitwise Operations (not present in 5.1)"]
    A --> F["Comparison (EQ, LT, LE)"]
    A --> G["Logical Operations (NOT, TEST, TESTSET)"]
    A --> H["Jumps and Calls (JMP, CALL, TAILCALL, RETURN)"]
    A --> I["Loop Controls (FORPREP, FORLOOP, TFORLOOP)"]
    A --> J["Function Creation (CLOSURE)"]
    A --> K["Upvalue and Global Handling (GETUPVAL, SETUPVAL, GETGLOBAL, SETGLOBAL)"]
    A --> L["String Operations (CONCAT)"]
    A --> M["Table List Operations (SETLIST)"]
    A --> N["Vararg Handling (VARARG)"]
    A --> O["Closure Operation (CLOSE)"]
```

Sources: [bin/allopcodes-5.1.lua:1-38]()

### Key Differences from Later Lua Versions

Lua 5.1 opcodes differ significantly from later versions. Some key differences include:

| Feature | Lua 5.1 | Lua 5.2+ |
|---------|---------|----------|
| Global variables | Direct GETGLOBAL/SETGLOBAL opcodes | Uses upvalue "_ENV" with GETTABUP/SETTABUP |
| Bitwise operations | Not built-in | Native bitwise operations |
| Number representation | Single numeric type | Split into integer/float in 5.3 |
| Vararg handling | Simpler mechanism | Enhanced mechanism |
| Length operator | Simpler implementation | More consistent behavior |

Sources: [bin/allopcodes-5.1.lua:1-38](), [bin/allopcodes-5.2.lua:1-52](), [bin/allopcodes-5.3.lua:1-55]()

## Loading and Processing Lua 5.1 Bytecode

LuaDec processes Lua 5.1 bytecode through a series of structured steps, using specialized functions to extract and interpret each part of the bytecode.

```mermaid
sequenceDiagram
    participant "luaU_undump" as Undump
    participant "LoadHeader" as Header
    participant "LoadFunction" as Function
    participant "LoadCode" as Code
    participant "LoadConstants" as Constants
    participant "LoadDebug" as Debug

    Undump->>Header: Verify bytecode header
    Header-->>Undump: Header verified
    Undump->>Function: Load main function
    Function->>Code: Load instructions
    Code-->>Function: Return code array
    Function->>Constants: Load constants table
    Constants-->>Function: Return constants
    Function->>Function: Load nested functions (recursive)
    Function->>Debug: Load debug information
    Debug-->>Function: Return debug info
    Function-->>Undump: Return Proto structure
```

Sources: [luadec/lundump-5.1.c:195-209]()

## Implementation Details for Lua 5.1 Support

### Bytecode Loading System

The Lua 5.1 bytecode loading system in LuaDec is primarily implemented in `lundump-5.1.c`. This component provides functions to read and parse Lua 5.1 bytecode files, extracting the necessary information for decompilation.

```mermaid
graph TD
    A["LoadState Structure"] --> B["lua_State* L"]
    A --> C["ZIO* Z (input stream)"]
    A --> D["Mbuffer* b (buffer)"]
    A --> E["const char* name (source name)"]
    
    F["luaU_undump"] --> G["LoadHeader"]
    F --> H["LoadFunction"]
    
    H --> I["LoadCode"]
    H --> J["LoadConstants"]
    H --> K["LoadDebug"]
    
    J --> L["Load Constants (k)"]
    J --> M["Load Prototypes (p)"]
    
    K --> N["Load lineinfo"]
    K --> O["Load local variables"]
    K --> P["Load upvalues"]
    
    G --- A
    H --- A
```

Sources: [luadec/lundump-5.1.c:23-28](), [luadec/lundump-5.1.c:195-209]()

### Constant Handling

Lua 5.1 constants (k-table entries) are processed by the `LoadConstants` function, which handles different types of constants:

| Constant Type | Type Tag | Handling Function |
|---------------|----------|------------------|
| nil | LUA_TNIL | setnilvalue |
| boolean | LUA_TBOOLEAN | setbvalue |
| number | LUA_TNUMBER | setnvalue |
| string | LUA_TSTRING | setsvalue2n |

Sources: [luadec/lundump-5.1.c:100-135]()

### Test Coverage for Lua 5.1 Features

To ensure comprehensive support for Lua 5.1, LuaDec includes a test file `allopcodes-5.1.lua` that contains examples of all opcodes used in Lua 5.1. This file is used in the testing process to verify that all opcodes are correctly decompiled.

## Differences from Later Lua Versions

### Opcode Differences

```mermaid
graph LR
    subgraph "Lua 5.1"
        A1["GETGLOBAL/SETGLOBAL"]
        B1["No bitwise ops"]
        C1["Single number type"]
    end
    
    subgraph "Lua 5.2+"
        A2["GETTABUP/SETTABUP with _ENV"]
        B2["Some bitwise ops (5.2+)"]
        C2["Enhanced number types (5.3+)"]
    end
    
    A1 --- A2
    B1 --- B2
    C1 --- C2
```

Sources: [bin/allopcodes-5.1.lua:8-9](), [bin/allopcodes-5.2.lua:9-12](), [bin/allopcodes-5.3.lua:41-44]()

### Global Variable Handling

A significant difference between Lua 5.1 and later versions is how global variables are handled:

```mermaid
graph TD
    subgraph "Lua 5.1 Globals"
        A1["GETGLOBAL 'varname'"] --> B1["Direct access to global table"]
        C1["SETGLOBAL 'varname'"] --> D1["Direct write to global table"]
    end
    
    subgraph "Lua 5.2+ Globals"
        A2["GETTABUP _ENV, 'varname'"] --> B2["Access via _ENV upvalue"]
        C2["SETTABUP _ENV, 'varname'"] --> D2["Write via _ENV upvalue"]
    end
```

Sources: [bin/allopcodes-5.1.lua:8-9](), [bin/allopcodes-5.2.lua:10-12]()

## Testing and Verification

LuaDec verifies Lua 5.1 support through a comprehensive test suite that includes `allopcodes-5.1.lua`, a file containing all Lua 5.1 opcodes. The test process:

1. Compiles the test file using Lua 5.1
2. Decompiles the resulting bytecode with LuaDec
3. Compares the decompiled code with the original to verify correctness

The `gen-allopcodes-h.cmd` script is used to generate header files containing the bytecode for testing purposes.

Sources: [luadec/gen-allopcodes-h.cmd:1-13]()

## Limitations and Known Issues

While LuaDec provides comprehensive support for Lua 5.1 bytecode, there are some inherent limitations:

1. Variable names are lost during compilation and must be guessed during decompilation
2. Some control structures may be decompiled into equivalent but differently structured code
3. Comments are entirely lost in the compilation process
4. Highly optimized or obfuscated code may not decompile perfectly

## Integration with the Build System

Lua 5.1 support is integrated into the LuaDec build system, with version detection and appropriate file inclusion handled through the build process. The build system uses scripts like `gen-git-srcversion.cmd` to track the version information.

Sources: [luadec/gen-git-srcversion.cmd:1-14]()

---

# Page: Lua 5.2 Support

# Lua 5.2 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)
- [luadec/lundump-5.1.c](luadec/lundump-5.1.c)

</details>



This document details how LuaDec handles Lua 5.2 bytecode decompilation, covering the specific opcodes, bytecode format differences, and implementation details for supporting Lua 5.2 in the decompiler. For information about other Lua version support, see [Lua 5.1 Support](#4.1) and [Lua 5.3 Support](#4.3).

## Introduction to Lua 5.2 Features

Lua 5.2 introduced several significant changes from Lua 5.1 that affect the decompilation process. The most notable changes include:

1. Environment handling changes (replacing the global environment with the `_ENV` upvalue)
2. New opcodes for accessing upvalue tables (`gettabup`, `settabup`)
3. Changes to function calls and returns
4. Modifications to control structures
5. Removal of certain opcodes from Lua 5.1

Understanding these changes is crucial for properly decompiling Lua 5.2 bytecode into readable source code.

Sources: [bin/allopcodes-5.2.lua:1-51]()

## Lua 5.2 Bytecode Format

The Lua 5.2 bytecode format differs from Lua 5.1 in several ways that the decompiler must account for:

```mermaid
graph TD
    subgraph "Lua 5.2 Bytecode Structure"
        A["Header"] --> B["Function Block"]
        B --> C["Constants Table"]
        C --> D["Upvalues Table"]
        D --> E["Debug Information"]
        B --> F["Nested Functions"]
        
        B1["Function Block Contents"] --> B2["Source Name"]
        B1 --> B3["Line Numbers"]
        B1 --> B4["Number of Upvalues"]
        B1 --> B5["Number of Parameters"]
        B1 --> B6["Vararg Flag"]
        B1 --> B7["Max Stack Size"]
        B1 --> B8["Instruction Array"]
    end
```

The key differences in Lua 5.2 bytecode format compared to Lua 5.1 include:

1. Different header format to identify Lua 5.2 bytecode
2. Changes to how upvalues are stored and referenced
3. Modified instruction encoding for new opcodes
4. Different handling of environments

Sources: [bin/allopcodes-5.2.lua:1-51]()

## Lua 5.2 Opcodes

Lua 5.2 introduces new opcodes and removes some opcodes from Lua 5.1. Below is a comprehensive table of the key opcodes used in Lua 5.2 that LuaDec must handle:

| Opcode | Description | Example in Lua Source |
|--------|-------------|----------------------|
| `MOVE` | Copy a value between registers | `local l0 = a1` |
| `LOADK` | Load a constant into a register | `local l1 = 1` |
| `LOADBOOL` | Load a boolean into a register | `local l2 = true` |
| `LOADNIL` | Load nil values into registers | `local l3 = nil` |
| `GETTABUP` | Get a value from table in upvalue | `local l4 = u1[l3]` |
| `SETTABUP` | Set a table value in upvalue | `u1[l3] = l4` |
| `GETUPVAL` | Get an upvalue | `l2 = u2` |
| `SETUPVAL` | Set an upvalue | `u2 = l2` |
| `GETTABLE` | Get a table value | `l1 = l3[l2]` |
| `SETTABLE` | Set a table value | `l3[l2] = l1` |
| `NEWTABLE` | Create a new table | `local l5 = {}` |
| `SELF` | Prepare for method call | `l5:x()` |
| `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `POW` | Arithmetic operations | `(l0+l1-l2)*l3/l4%l5)^l6` |
| `UNM`, `NOT`, `LEN` | Unary operations | `-val`, `not val`, `#val` |
| `CONCAT` | Concatenate strings | `l7..l8` |
| `JMP` | Jump to another instruction | Used in control structures |
| `EQ`, `LT`, `LE` | Comparison operations | `l1==l2`, `l2<l3`, `l3<=l4` |
| `TEST`, `TESTSET` | Test a value | `l0 and l2`, `l4 = l5 or l6` |
| `CALL` | Call a function | `f2(k,v)` |
| `TAILCALL` | Tail call optimization | `return f1()` |
| `RETURN` | Return from function | `return f1()` |
| `FORLOOP`, `FORPREP` | Numeric for loops | `for i = 1, 10, 2 do` |
| `TFORCALL`, `TFORLOOP` | Generic for loops | `for k,v in ipairs(l5) do` |
| `SETLIST` | Set list of values in a table | In table constructors |
| `CLOSURE` | Create a closure | `local function f2()` |
| `VARARG` | Handle variable arguments | `local l21, l22 = ...` |

Note: Lua 5.2 replaces the Lua 5.1 opcodes `GETGLOBAL` and `SETGLOBAL` with `GETTABUP` and `SETTABUP`, using the `_ENV` upvalue to access global variables.

Sources: [bin/allopcodes-5.2.lua:4-51]()

## Implementation in LuaDec

```mermaid
graph LR
    subgraph "LuaDec Lua 5.2 Support Components"
        A["lua-compat.h"] --> |"Version detection"| B["Lua 5.2 Compatibility Layer"]
        B --> C["Opcode Handling"]
        B --> D["Proto Structure Compatibility"]
        B --> E["API Functions"]
        
        C --> F["ProcessCode"]
        D --> G["LoadFunction"]
        E --> H["luaU_undump"]
        
        F --> I["AST Builder"]
        I --> J["Decompiled Output"]
    end
```

LuaDec implements Lua 5.2 support through several key components:

1. **Version Detection**: The system identifies Lua 5.2 bytecode through its header signature.
2. **Compatibility Layer**: `lua-compat.h` provides abstraction for version-specific differences.
3. **Opcode Handlers**: Special handling for Lua 5.2-specific opcodes.
4. **Proto Structures**: Modified to account for changes in function prototype representation.
5. **Testing**: Uses examples like `allopcodes-5.2.lua` to verify correct decompilation.

The decompilation process for Lua 5.2 bytecode follows these general steps:

1. Identify bytecode version from header
2. Load bytecode using version-specific loading functions
3. Process function prototypes with appropriate opcode handlers
4. Build abstract syntax tree (AST) from instructions
5. Generate source code from AST

Sources: [bin/allopcodes-5.2.lua:1-51]()

## Key Differences from Lua 5.1

```mermaid
graph TB
    subgraph "Lua 5.1 to 5.2 Changes"
        A["Lua 5.1 Features"] --> B["Environments as Globals"]
        A --> C["getglobal/setglobal Opcodes"]
        A --> D["setfenv/getfenv Functions"]
        
        E["Lua 5.2 Features"] --> F["_ENV Upvalue"]
        E --> G["gettabup/settabup Opcodes"]
        E --> H["Lexical Scoping for _ENV"]
        
        B -.->|"Replaced by"| F
        C -.->|"Replaced by"| G
        D -.->|"Replaced by"| H
    end
```

The most significant differences between Lua 5.1 and Lua 5.2 that affect decompilation:

1. **Environment Handling**:
   - Lua 5.1 uses global environment tables
   - Lua 5.2 uses the `_ENV` upvalue (typically the first upvalue in a function)

2. **Opcode Changes**:
   - Lua 5.1: `GETGLOBAL` and `SETGLOBAL` access the global environment directly
   - Lua 5.2: `GETTABUP` and `SETTABUP` access table fields in upvalues, including `_ENV`

3. **Bytecode Format**:
   - Different header signature
   - Different function prototype format
   - Changes to constant pool handling

4. **Control Flow**:
   - Changes to how loops are implemented in bytecode
   - Different handling of closures and upvalues

LuaDec handles these differences through conditional compilation and version-specific code paths.

Sources: [bin/allopcodes-5.1.lua:1-37](), [bin/allopcodes-5.2.lua:1-51]()

## _ENV Handling in Lua 5.2

Lua 5.2's most significant change from a decompilation perspective is the introduction of the `_ENV` upvalue to replace the global environment:

```mermaid
graph TD
    subgraph "Lua 5.2 Global Access via _ENV"
        A["Global Variable Access"] --> B["Compiled to gettabup/settabup"]
        B --> C["Refers to _ENV Upvalue"]
        C --> D["Typically First Upvalue"]
        
        E["Example: g1 = l1"] --> F["Compiled to: settabup _ENV g1 R(1)"]
        G["Example: l1 = g1"] --> H["Compiled to: gettabup R(1) _ENV g1"]
    end
```

In Lua 5.2, what appears to be a global variable access in source code is actually implemented as table access to the `_ENV` upvalue. For example:

- `g1 = 5` in Lua source becomes `settabup _ENV "g1" 5` in bytecode
- `local x = g1` becomes `gettabup x _ENV "g1"` in bytecode

LuaDec must detect these operations and decompile them back to the more familiar global variable syntax instead of showing explicit `_ENV` table access.

Sources: [bin/allopcodes-5.2.lua:10-12]()

## Bytecode Loading Process

```mermaid
graph TD
    subgraph "LuaDec Bytecode Loading"
        A["luaU_undump"] --> B["LoadHeader"]
        B --> C["Check Lua Version"]
        C --> |"Lua 5.2"| D["Use Lua 5.2 Loader"]
        C --> |"Other versions"| E["Use Appropriate Loader"]
        
        D --> F["LoadFunction"]
        F --> G["LoadCode"]
        F --> H["LoadConstants"]
        F --> I["LoadDebug"]
        
        G --> J["Read Instructions"]
        H --> K["Read Constants Table"]
        I --> L["Read Line Numbers"]
        I --> M["Read Local Variables"]
        I --> N["Read Upvalues"]
    end
```

The bytecode loading process for Lua 5.2 follows these steps:

1. The header is read to identify the Lua version (5.2)
2. Function prototypes are loaded with the appropriate version handler
3. Constants, upvalues, and debug information are read according to Lua 5.2 format
4. Special handling is applied for Lua 5.2-specific structures

The loader uses version-specific functions to properly interpret the bytecode format differences between Lua versions.

Sources: [bin/allopcodes-5.2.lua:1-51]()

## Testing Lua 5.2 Support

LuaDec includes test files specifically for validating Lua 5.2 support:

1. **allopcodes-5.2.lua**: Contains examples of all Lua 5.2 opcodes for testing
2. **Test scripts**: Validate correct decompilation of Lua 5.2 bytecode

The test framework verifies that bytecode compiled with Lua 5.2 is correctly decompiled back to matching source code.

Sources: [bin/allopcodes-5.2.lua:1-51](), [luadec/gen-allopcodes-h.cmd:1-13]()

## Limitations and Known Issues

While LuaDec provides support for Lua 5.2 bytecode, there are some limitations to be aware of:

1. Some complex control structures may not decompile perfectly
2. Debug information may be limited compared to the original source
3. Variable names may be different from the original source if debug information is missing
4. Some optimizations in Lua 5.2 bytecode may result in less intuitive decompiled code

The decompiler makes best efforts to produce readable and functionally equivalent code, but the decompiled result may not match the original source code exactly in style or structure.

Sources: [bin/allopcodes-5.2.lua:1-51]()

## Building with Lua 5.2 Support

To build LuaDec with Lua 5.2 support, the system uses specific build scripts:

```
luadec/gen-allopcodes-h.cmd
```

This script generates header files from the Lua 5.2 example files, which are then used in the compilation process. The build system selects the appropriate version-specific code based on the configured Lua version.

Sources: [luadec/gen-allopcodes-h.cmd:1-13](), [luadec/gen-git-srcversion.cmd:1-14]()

## Comparison with Other Lua Versions

| Feature | Lua 5.1 | Lua 5.2 | Lua 5.3 |
|---------|---------|---------|---------|
| Environment Handling | Global environment | `_ENV` upvalue | `_ENV` upvalue |
| Global Access Opcodes | `GETGLOBAL`, `SETGLOBAL` | `GETTABUP`, `SETTABUP` | `GETTABUP`, `SETTABUP` |
| Bitwise Operations | Not built-in | Not built-in | Built-in opcodes (`BAND`, `BOR`, etc.) |
| Number Types | Single number type | Single number type | Integer and float types |
| Instruction Format | 32-bit fixed | 32-bit fixed | 32-bit fixed |
| `goto` Support | No | Yes | Yes |
| Yieldable `pcall`/`metamethods` | No | Yes | Yes |
| Length Operator Behavior | Undefined for invalid indices | Well-defined | Well-defined |

This table highlights the key differences between Lua versions that affect decompilation.

Sources: [bin/allopcodes-5.1.lua:1-37](), [bin/allopcodes-5.2.lua:1-51](), [bin/allopcodes-5.3.lua:1-54]()

---

# Page: Lua 5.3 Support

# Lua 5.3 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)
- [luadec/lundump-5.1.c](luadec/lundump-5.1.c)

</details>



This page documents how LuaDec implements support for Lua 5.3 bytecode decompilation, focusing on the specific features, opcodes, and implementation details relevant to Lua 5.3. For information about other Lua versions, see [Lua 5.1 Support](#4.1) and [Lua 5.2 Support](#4.2).

## Introduction to Lua 5.3 Support

Lua 5.3 introduced significant changes to the language, including integer arithmetic, bitwise operations, and modifications to the virtual machine. LuaDec has been extended to support these new features while maintaining compatibility with the decompilation workflow described in the [Core Decompilation System](#2).

Sources: [bin/allopcodes-5.3.lua:1-54]()

## Key Differences in Lua 5.3

### New Numeric Types and Operations

Lua 5.3 introduced a distinct integer type alongside the traditional floating-point number type. This change required additions to the bytecode format and new instructions to handle integer-specific operations.

The most significant additions include:

- Integer arithmetic operations
- Bitwise operations
- Separate handling for integer and floating-point constants

```mermaid
graph TD
    subgraph "Lua 5.3 New Operations"
        A["Integer Division (//)<br>Line 41"] 
        B["Bitwise AND (&)<br>Line 41"]
        C["Bitwise NOT (~)<br>Line 41"]
        D["Bitwise OR (|)<br>Line 41"]
        E["Bitwise XOR (~)<br>Line 41"]
        F["Shift Left (<<)<br>Line 41"]
        G["Shift Right (>>)<br>Line 41"]
    end
    
    subgraph "New Constant Types"
        H["Integer Constants<br>(NUMINT)<br>Line 42"]
        I["Float Constants<br>(NUMFLT)<br>Line 43"]
    end
    
    J["LuaDec Decompiler"] --> K["Version-Specific Processing"]
    K --> L["Lua 5.3 Opcode Handling"]
    L --> A & B & C & D & E & F & G & H & I
```

Title: Lua 5.3 New Operations and Constant Types

Sources: [bin/allopcodes-5.3.lua:41-43]()

### Comparison of Opcodes Across Lua Versions

The table below highlights the key differences in opcodes between Lua 5.3 and earlier versions:

| Feature | Lua 5.1 | Lua 5.2 | Lua 5.3 |
|---------|---------|---------|---------|
| Integer Division | Not present | Not present | `IDIV` opcode |
| Bitwise AND | Not present | Not present | `BAND` opcode |
| Bitwise OR | Not present | Not present | `BOR` opcode |
| Bitwise XOR | Not present | Not present | `BXOR` opcode |
| Bitwise NOT | Not present | Not present | `BNOT` opcode |
| Shift Left | Not present | Not present | `SHL` opcode |
| Shift Right | Not present | Not present | `SHR` opcode |
| Integer Constants | Not separate | Not separate | `NUMINT` type |
| Float Constants | Single number type | Single number type | `NUMFLT` type |

Sources: [bin/allopcodes-5.1.lua:1-38](), [bin/allopcodes-5.2.lua:1-52](), [bin/allopcodes-5.3.lua:1-54]()

## Implementation in LuaDec

### Cross-Version Compatibility System

LuaDec implements Lua 5.3 support through its cross-version compatibility layer, which detects the target Lua version and provides appropriate handling for version-specific features.

```mermaid
graph TD
    A["lua-compat.h"] --> B{"Lua Version Detection"}
    
    B -->|"5.1"| C["Lua 5.1 Handling"]
    B -->|"5.2"| D["Lua 5.2 Handling"]
    B -->|"5.3"| E["Lua 5.3 Handling"]
    
    E --> F["Integer Arithmetic Support"]
    E --> G["Bitwise Operations Support"]
    E --> H["Integer/Float Type Distinction"]
    
    F & G & H --> I["ProcessCode in decompile.c"]
    I --> J["AST Builder"]
    J --> K["Expression Generation"]
    K --> L["Statement Assembly"]
    L --> M["Decompiled Source"]
```

Title: LuaDec's Cross-Version Compatibility for Lua 5.3

Sources: [bin/allopcodes-5.3.lua:41-43]()

### Handling Lua 5.3 Specific Features

#### Integer and Bitwise Operations

LuaDec handles the new Lua 5.3 operations by extending the expression system to recognize and reconstruct bitwise and integer arithmetic expressions. The following operations are supported:

- Integer division (`//`)
- Bitwise AND (`&`)
- Bitwise OR (`|`)
- Bitwise XOR (`~`)
- Bitwise NOT (`~`)
- Left shift (`<<`)
- Right shift (`>>`)

These operations can be seen in the test file:

```mermaid
graph LR
    subgraph "LuaDec Expression System"
        A["Expression Parsing"] --> B["Opcode Recognition"]
        B --> C["AST Construction"]
        C --> D["Source Generation"]
    end
    
    subgraph "Lua 5.3 Bitwise Opcodes"
        E["BAND - Bitwise AND"]
        F["BOR - Bitwise OR"]
        G["BXOR - Bitwise XOR"]
        H["BNOT - Bitwise NOT"]
        I["SHL - Shift Left"]
        J["SHR - Shift Right"]
        K["IDIV - Integer Division"]
    end
    
    B --> E & F & G & H & I & J & K
```

Title: Lua 5.3 Bitwise Operation Handling in LuaDec

Sources: [bin/allopcodes-5.3.lua:41]()

#### Numeric Type Handling

Lua 5.3 separates numeric constants into integers and floats. LuaDec handles this distinction by:

1. Detecting the constant type during bytecode parsing
2. Preserving the type information through the decompilation process
3. Outputting appropriately formatted constants in the decompiled source

Examples from the test file show integer and float constants:

```
local l24 = 22136 -- numint 0x5678
local l25 = 370.5 -- numflt
```

Sources: [bin/allopcodes-5.3.lua:42-43]()

## Test Coverage for Lua 5.3 Features

To ensure correct decompilation of Lua 5.3 code, LuaDec includes a comprehensive test file (`allopcodes-5.3.lua`) that exercises all opcodes and features specific to Lua 5.3.

```mermaid
graph TD
    A["allopcodes-5.3.lua"] --> B["Compilation to Bytecode"]
    B --> C["luac compiler"]
    C --> D["allopcodes.luac"]
    D --> E["LuaDec Decompiler"]
    E --> F["Decompiled Source"]
    F --> G["Comparison with Original"]
    G --> H["Verification of 5.3 Features"]
    
    subgraph "Test Process Components"
        I["gen-allopcodes-h.cmd"]
        J["bin2c.lua"]
        K["allopcodes_lua.h"]
        L["allopcodes_luac.h"]
    end
    
    A --> I
    I --> J
    J --> K & L
```

Title: Lua 5.3 Test Coverage and Verification Process

Sources: [luadec/gen-allopcodes-h.cmd:1-12](), [bin/allopcodes-5.3.lua:1-54]()

## Example of Lua 5.3 Specific Code

The following example from the test file demonstrates Lua 5.3-specific operations:

```
local l23 = (l8 // l4) & (~l3) | (l5 << l2) ~ (l6 >> l1) -- idiv band bor bxor shl shr bnot
local l24 = 22136 -- numint 0x5678
local l25 = 370.5 -- numflt
```

This code exercises:
- Integer division (`//`)
- Bitwise AND (`&`), OR (`|`), XOR (`~`), and NOT (`~`)
- Shift operations (`<<`, `>>`)
- Integer and floating-point constants

Sources: [bin/allopcodes-5.3.lua:41-43]()

## Integration with Build System

The integration of Lua 5.3 support into the build system is handled through the command scripts that generate appropriate header files for the different Lua versions:

```mermaid
graph TD
    A["gen-allopcodes-h.cmd"] --> |"Processes"| B["allopcodes-5.3.lua"]
    B --> |"Compiled to"| C["allopcodes.luac"]
    
    A --> |"Generates"| D["allopcodes_lua.h"]
    A --> |"Generates"| E["allopcodes_luac.h"]
    
    D & E --> F["Included in Build"]
    F --> G["LuaDec Executable"]
    
    subgraph "Version Selection at Compile Time"
        H["Makefile / Project Files"]
        I["Compiler Flags"]
        J["LUA_VERSION_5_3 Define"]
    end
    
    H --> I
    I --> J
    J --> F
```

Title: Build System Integration for Lua 5.3 Support

Sources: [luadec/gen-allopcodes-h.cmd:1-12]()

## Limitations and Known Issues

While LuaDec supports the major features introduced in Lua 5.3, there are some limitations:

1. Complex combinations of bitwise operations may not always decompile with the exact same operator precedence as the original code
2. Some optimized bytecode patterns specific to Lua 5.3's implementation might result in slightly different source code structures

## Conclusion

Lua 5.3 support in LuaDec extends the decompiler to handle the significant changes introduced in this version of Lua, particularly integer arithmetic, bitwise operations, and the separation of numeric types. Through careful handling of the new opcodes and constant types, LuaDec provides a reliable decompilation solution for Lua 5.3 bytecode.

For details on supporting other Lua versions, see [Lua 5.1 Support](#4.1) and [Lua 5.2 Support](#4.2).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/Makefile](luadec/Makefile)
- [luadec/expression.h](luadec/expression.h)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



## Purpose and Scope

The build system in Luadec enables the compilation of the decompiler and its auxiliary tools across multiple platforms and Lua versions. This document covers the build configurations for Unix/Linux and Windows environments, as well as the specific adjustments needed for different Lua versions (5.1, 5.2, and 5.3). For information about the actual decompilation process, see [Core Decompilation System](#2).

## Cross-Platform Build Support

Luadec supports building on both Unix/Linux systems (using Makefile) and Windows systems (using Visual Studio project files). The build system automatically detects the environment and applies the appropriate settings.

### Build System Architecture

```mermaid
graph TD
    subgraph "LuadecBuildSystem"
        A["Makefile"] --> |"Unix/Linux"| B["Unix Build Chain"]
        C["Visual Studio Projects"] --> |"Windows"| D["Windows Build Chain"]
        
        B --> E["luadec Executable"]
        B --> F["luareplace Executable"]
        B --> G["luaopswap Executable"]
        
        D --> E
        D --> F
        D --> G
        
        H["Lua Version Selection"] --> B
        H --> D
        
        I["Source Files"] --> B
        I --> D
        
        J["Version Detection"] --> B
        J --> D
    end
    
    subgraph "VersionDetection"
        K["SVN Check"] --> L["Git Check"]
        L --> M["Source Version"]
    end
    
    subgraph "BuildConfigurations"
        N["Standard Build"]
        O["Debug Build"]
        P["Memwatch Build"]
    end
    
    N & O & P --> B
```

Sources: [luadec/Makefile:1-89](), [vcproj-5.1/luadec.vcproj:1-279]()

## Unix/Linux Build System

The Unix/Linux build system uses a Makefile that provides targets for building the main decompiler and the auxiliary tools. It also supports different build configurations and Lua versions.

### Key Makefile Variables

| Variable | Description | Default/Example |
|----------|-------------|----------------|
| LUAVER | Lua version to build against | 5.1 |
| LUASRC | Path to the Lua source directory | ../lua-$(LUAVER)/src |
| LIBDIR | Directory containing the Lua library | $(LUASRC) |
| BINDIR | Output directory for executables | ../bin |
| CC | C compiler to use | gcc |
| CFLAGS | Compiler flags | -O2 -Wall -DSRCVERSION=\"$(SRCVERSION)\" $(INCS) $(MYCFLAGS) |

Sources: [luadec/Makefile:3-22]()

### Makefile Targets

The Makefile provides the following main targets:

1. `all`: Builds all executables (luadec, luareplace, luaopswap)
2. `debug`: Builds with debugging symbols and debug flags
3. `memwatch`: Builds with memory monitoring support
4. `clean`: Removes all generated files

Sources: [luadec/Makefile:49-88]()

### Version Detection System

The build system automatically detects the source version from either SVN or Git version control systems, which is then embedded into the compiled executables.

```mermaid
flowchart TD
    A["Build Start"] --> B{"SVN Info Available?"}
    B -->|"Yes"| C["Use SVN Version"]
    B -->|"No"| D{"Git Log Available?"}
    D -->|"Yes"| E["Use Git Commit Hash"]
    D -->|"No"| F["Use 'UNKNOWN' as Version"]
    C & E & F --> G["Set SRCVERSION Variable"]
    G --> H["Include in CFLAGS"]
    H --> I["Build Process Continues"]
```

Sources: [luadec/Makefile:28-36]()

## Windows Build System

The Windows build system uses Visual Studio project files (.vcproj) to build the decompiler and its tools. There are separate project files for each supported Lua version.

### Visual Studio Project Structure

Each Visual Studio project file includes:

1. Debug and Release configurations
2. Pre-build events to generate source version information
3. Lists of source and header files
4. Include paths for the appropriate Lua version
5. Linking against the correct Lua library

### Build Configurations

Both Debug and Release configurations are available:

| Configuration | Description | Compiler Flags |
|---------------|-------------|---------------|
| Debug | Includes debugging symbols and enables debug mode | /Od, _DEBUG, _CONSOLE |
| Release | Optimized build for production use | /O2, NDEBUG, _CONSOLE |

Sources: [vcproj-5.1/luadec.vcproj:20-173](), [vcproj-5.2/luadec.vcproj:20-173](), [vcproj-5.3/luadec.vcproj:20-173]()

## Lua Version Compatibility

The build system supports compiling against different Lua versions (5.1, 5.2, and 5.3). Each version requires specific configurations due to differences in the Lua API and implementation.

### Lua Version Build Process

```mermaid
flowchart TB
    A["Select Lua Version"] --> B{"Which Version?"}
    
    B -->|"5.1"| C["Use lua-5.1/src"]
    B -->|"5.2"| D["Use lua-5.2/src"]
    B -->|"5.3"| E["Use lua-5.3/src"]
    
    C --> F["Include Path: lua-5.1/src"]
    D --> G["Include Path: lua-5.2/src"]
    E --> H["Include Path: lua-5.3/src"]
    
    F --> I["Link: liblua51.lib"]
    G --> J["Link: liblua52.lib"]
    H --> K["Link: liblua53.lib"]
    
    I & J & K --> L["Select Version-Specific Code"]
    
    L --> M["Build Final Executable"]
```

Sources: [luadec/Makefile:3-4](), [vcproj-5.1/luadec.vcproj:45-67](), [vcproj-5.2/luadec.vcproj:45-67](), [vcproj-5.3/luadec.vcproj:45-67]()

### Version-Specific Adjustments

The build system makes several adjustments depending on the Lua version:

1. **Include Paths**: Points to the appropriate Lua source directory
2. **Linked Libraries**: Links against the corresponding Lua library
3. **Conditional Compilation**: Special handling for Lua 5.1 in the `luaopswap` tool

For Lua 5.1 specifically, an additional object file `lundump-5.1.o` is included when building `luaopswap`:

```mermaid
flowchart TD
    A["luaopswap Build"] --> B{"Lua Version?"}
    B -->|"5.1"| C["Include lundump-5.1.o"]
    B -->|"Other"| D["Standard Build"]
    C & D --> E["Final luaopswap Executable"]
```

Sources: [luadec/Makefile:77-84]()

## Source Files and Dependencies

The build system compiles the following source files for the main decompiler:

| Source File | Purpose |
|-------------|---------|
| luadec.c | Main program entry point |
| decompile.c | Core decompilation logic |
| disassemble.c | Bytecode disassembly |
| guess.c | Local variable name guessing |
| proto.c | Function prototype handling |
| StringBuffer.c | String manipulation utilities |
| structs.c | Data structure implementations |
| statement.c | Lua statement generation |
| expression.c | Lua expression handling |
| macro-array.c | Dynamic array implementation |

Sources: [luadec/Makefile:44-45](), [vcproj-5.1/luadec.vcproj:183-222]()

For auxiliary tools, additional source files are used:
- `luareplace.c` for the function replacement tool
- `luaopswap.c` for the opcode swapping tool

## Build Process Flow

The complete build process flow is illustrated below:

```mermaid
flowchart TD
    A["Configure Lua Version"] --> B["Set Include Paths"]
    B --> C{"Platform?"}
    
    C -->|"Unix/Linux"| D["Make all"]
    C -->|"Windows"| E["Visual Studio Build"]
    
    D --> F["Compile Source Files"]
    E --> G["Pre-build: Get Source Version"]
    G --> H["Compile Source Files"]
    
    F & H --> I["Link with Lua Library"]
    
    I --> J["Generate luadec"]
    I --> K["Generate luareplace"]
    I --> L["Generate luaopswap"]
    
    M["Optional Debug Flags"] --> |"If selected"| F
    N["Optional Memory Watch"] --> |"If selected"| F
```

Sources: [luadec/Makefile:49-84](), [vcproj-5.1/luadec.vcproj:26-93]()

## Summary

The Luadec build system provides a flexible, cross-platform approach to compiling the decompiler and its auxiliary tools. It supports multiple Lua versions and various build configurations, making it adaptable to different development and production environments. The system detects the build environment and version control information automatically, simplifying the build process for users.

For platform-specific build instructions, see [Unix/Linux Build](#5.1) or [Windows Build](#5.2).

---

# Page: Unix/Linux Build

# Unix/Linux Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/Makefile](luadec/Makefile)
- [luadec/expression.h](luadec/expression.h)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



This document provides detailed instructions for building LuaDec tools on Unix and Linux operating systems using the provided Makefile. It covers the build process, configuration options, dependencies, and troubleshooting tips. For instructions on building LuaDec on Windows platforms, see [Windows Build](#5.2).

## Overview of the Build System

LuaDec's build system for Unix/Linux is based on a standard Makefile that supports building three main tools:

1. `luadec` - The main Lua decompiler
2. `luareplace` - A utility for replacing functions in Lua bytecode
3. `luaopswap` - A utility for manipulating Lua opcodes

The build system supports multiple Lua versions (5.1, 5.2, and 5.3) and includes different build configurations for debugging and memory tracking.

```mermaid
graph TD
    A["Makefile"] --> B["Configuration Settings"]
    B --> C["Lua Version Selection"]
    B --> D["Build Mode Selection"]
    B --> E["Compiler Options"]
    
    C --> |"LUAVER=5.1/5.2/5.3"| F["Version-Specific Source Files"]
    D --> |"Standard/Debug/Memwatch"| G["Build Configuration"]
    E --> |"CFLAGS, LDFLAGS"| H["Compiler Behavior"]
    
    F & G & H --> I["Build Process"]
    I --> J["luadec executable"]
    I --> K["luareplace executable"]
    I --> L["luaopswap executable"]
```

Sources: [luadec/Makefile:1-7](), [luadec/Makefile:43-49](), [luadec/Makefile:53-68](), [luadec/Makefile:83-84]()

## Build Prerequisites

Before building LuaDec, ensure you have:

1. **GCC or compatible C compiler**: The Makefile uses `gcc` by default.
2. **Make utility**: For processing the Makefile.
3. **Lua source code**: The build process requires access to the Lua source code for the desired version.
4. **Git or SVN** (optional): Used to detect the source version for versioning the build.

### Lua Source Code Setup

The Makefile is configured to look for Lua source code in a specific location relative to the LuaDec directory:

```
../lua-[VERSION]/src/
```

Where `[VERSION]` corresponds to the Lua version you're building for (5.1, 5.2, or 5.3).

Sources: [luadec/Makefile:3-6](), [luadec/Makefile:28-36]()

## Build Configuration

### Configuring Lua Version

The Lua version is controlled by the `LUAVER` variable at the top of the Makefile:

```
LUAVER=5.1
```

Change this value to `5.2` or `5.3` to build for different Lua versions. This setting affects:
- The path to the Lua source code
- Version-specific components used in the build (especially for `luaopswap`)

Sources: [luadec/Makefile:3-5](), [luadec/Makefile:77-82]()

### Directory Structure

The build system assumes the following directory structure:

```mermaid
graph TD
    A["Project Root"] --> B["luadec/"]
    A --> C["lua-5.1/src/"]
    A --> D["lua-5.2/src/"]
    A --> E["lua-5.3/src/"]
    A --> F["bin/"]
    
    B --> G["Makefile"]
    B --> H["Source Files"]
    F --> I["bin2c.lua"]
    
    C --> J["lua executable"]
    C --> K["luac executable"]
    C --> L["liblua.a"]
```

Sources: [luadec/Makefile:3-10]()

## Building LuaDec

### Standard Build

To perform a standard build of all tools (luadec, luareplace, and luaopswap):

```
cd luadec
make
```

This will compile all three executables with default optimization settings.

Sources: [luadec/Makefile:49]()

### Debug Build

To build with debug symbols and debug macros enabled:

```
cd luadec
make debug
```

This adds `-g -DDEBUG -D_DEBUG` flags to the compilation.

Sources: [luadec/Makefile:54-55]()

### Memory Tracking Build

To build with memory tracking using the Memwatch library:

```
cd luadec
make memwatch
```

This requires the Memwatch library in `../memwatch/` directory.

Sources: [luadec/Makefile:57-61]()

## Build Process Details

The build process follows these general steps:

1. Determine source version (from Git or SVN if available)
2. Compile Lua if the library isn't already built
3. Compile the LuaDec source files
4. Generate additional header files needed by `luaopswap`
5. Link the final executables

```mermaid
flowchart TD
    A["make command"] --> B["Version Detection"]
    B --> C["Compile Lua Library\nif needed"]
    C --> D["Compile LuaDec\nSource Files"]
    D --> E{"Build Target?"}
    
    E -->|"luadec"| F["Link luadec\nexecutable"]
    E -->|"luareplace"| G["Link luareplace\nexecutable"]
    E -->|"luaopswap"| H["Generate Header Files"]
    H --> I["Link luaopswap\nexecutable"]
    
    F & G & I --> J["Final Executables"]
```

Sources: [luadec/Makefile:49-84]()

### Compiling Specific Tools

You can build individual tools by specifying them as make targets:

- `make luadec`: Builds only the main decompiler
- `make luareplace`: Builds only the function replacer
- `make luaopswap`: Builds only the opcode swapper

Sources: [luadec/Makefile:51-52](), [luadec/Makefile:66-68](), [luadec/Makefile:83-84]()

## Source Files and Dependencies

The Makefile compiles the following source files for the main `luadec` executable:

| Source File | Purpose |
|-------------|---------|
| guess.c | Local variable guessing algorithms |
| luadec.c | Main program entry point |
| decompile.c | Core decompilation process |
| disassemble.c | Bytecode disassembly |
| proto.c | Proto structure handling |
| StringBuffer.c | String manipulation utilities |
| structs.c | Data structure implementations |
| statement.c | Statement system for code generation |
| macro-array.c | Array manipulation utilities |
| expression.c | Expression system for decompilation |

Sources: [luadec/Makefile:44-45]()

## Cleaning the Build

To clean up all generated files:

```
make clean
```

This removes all object files (*.o), executables, and generated header files.

Sources: [luadec/Makefile:86-88]()

## Cross-Platform Considerations

The Makefile includes some basic cross-platform support. It detects Windows environments (where `/dev/null` doesn't exist) and adjusts commands accordingly, though this functionality is primarily intended for MinGW or Cygwin environments on Windows.

```
ifeq ($(wildcard /dev/null),)
    DEV_NULL= NUL
    RM= cmd //c del //f //s //q
endif
```

Sources: [luadec/Makefile:12-14](), [luadec/Makefile:23-26]()

## Troubleshooting

### Common Build Issues

1. **Missing Lua sources**: Ensure Lua source code is present at the expected location (`../lua-[VERSION]/src/`).
   
2. **Compilation errors**:
   - Check you have the correct Lua version specified in `LUAVER`
   - Ensure all header files are properly installed
   
3. **Linking errors**:
   - Verify Lua was built successfully (check for `liblua.a` in the Lua source directory)
   
4. **Version detection failure**:
   - The version detection uses Git or SVN; failure here is non-critical and will use "UNKNOWN" as version

### Adjusting Compiler Options

You can override various build settings by modifying the Makefile or by providing values on the command line:

```
make CFLAGS="-O3 -Wall" LUAVER=5.3
```

Key variables that can be modified include:
- `CC`: Compiler to use
- `CFLAGS`: Compiler flags
- `LDFLAGS`: Linker flags
- `INCS`: Include paths

Sources: [luadec/Makefile:16-21](), [luadec/Makefile:38-43]()

## Relationship to LuaDec Components

The build system produces executables that correspond to the core components of the LuaDec system architecture:

```mermaid
flowchart LR
    subgraph "Build System"
        A["Makefile"] --> B["luadec executable"]
        A --> C["luareplace executable"]
        A --> D["luaopswap executable"]
    end
    
    subgraph "LuaDec System Architecture"
        E["Core Decompilation Engine"]
        F["Function Replacement Utility"]
        G["Opcode Manipulation Utility"]
    end
    
    B --> E
    C --> F
    D --> G
    
    E --> H["Decompiled Lua Code"]
    F --> I["Modified Lua Bytecode"]
    G --> J["Transformed Lua Bytecode"]
```

Sources: [luadec/Makefile:49](), [luadec/Makefile:44-45]()

---

# Page: Testing & Verification

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)

</details>



This document details the testing infrastructure and verification methods used in the LuaDec project to ensure decompilation accuracy across different Lua versions. It covers the test suite organization, function comparison methodology, opcode coverage testing, and result analysis processes.

For information about building the project, see [Build System](#5).

## 1. Overview of Testing Approach

LuaDec employs a comprehensive testing strategy to verify its decompilation accuracy across Lua versions 5.1, 5.2, and 5.3. The testing approach focuses on ensuring that decompiled code maintains functional equivalence with original bytecode through several key methods:

1. **Function Comparison Testing**: Validates that decompiled functions produce the same bytecode when recompiled
2. **Disassembly Verification**: Ensures accurate bytecode disassembly across various test cases
3. **Opcode Coverage Testing**: Verifies handling of all Lua opcodes through specialized test files

The core philosophy is to test both source-to-source and bytecode-to-source decompilation paths to ensure robust operation in all scenarios.

Sources: [ReadMe.md:30-56](), [bin/test-long.bat:1-42]()

## 2. Test Infrastructure

The LuaDec testing infrastructure consists of automated test scripts, test file directories, and specialized test cases designed to exercise all aspects of the decompiler.

```mermaid
graph TD
    subgraph "Test Script"
        A["test-long.bat"] -->|"Executes"| B["Function Tests"]
        A -->|"Executes"| C["Disassembly Tests"]
    end
    
    subgraph "Test Organization"
        D["test/ Directory"] -->|"Contains"| E["Source Lua Files"]
        F["test-compiled/ Directory"] -->|"Contains"| G["Compiled Lua Files"]
    end
    
    subgraph "Test Types"
        B -->|"Includes"| H["Full Function Comparison (-fc)"]
        B -->|"Includes"| I["No Subfunction Processing (-ns)"]
        B -->|"Includes"| J["Specific Function Testing (-f)"]
        C -->|"Includes"| K["Standard Disassembly"]
        C -->|"Includes"| L["Nested Function Disassembly"]
    end
    
    subgraph "Result Generation"
        H --> M["Summary Files"]
        H --> N["Error Logs"]
        C --> O["Disassembly Error Log"]
    end
```

The test infrastructure uses the following key components:

- **Test Directories**: Source files in `/test` and compiled bytecode in `/test-compiled`
- **Test Script**: `test-long.bat` automates the execution of all test types
- **Result Analysis**: Script `fun_check_count.lua` processes test summaries

Sources: [bin/test-long.bat:1-42]()

## 3. Function Comparison Testing

The function comparison test (`-fc` option) is the primary method for verifying decompilation accuracy. This test performs an instruction-by-instruction comparison between the original function and its decompiled version.

```mermaid
flowchart TD
    A["Original Lua Code"] -->|"Compile to Bytecode"| B["Original Bytecode"]
    B -->|"Decompile"| C["Decompiled Lua Code"]
    C -->|"Recompile"| D["Recompiled Bytecode"]
    
    B --> E["Instruction Comparison"]
    D --> E
    
    E -->|"Match"| F["Function Check Pass"]
    E -->|"Mismatch"| G["Function Check Fail"]
    
    G -->|"Records"| H["Differences:\n- Code Size\n- Instruction Count\n- Matching Instructions"]
```

The function comparison process works as follows:

1. The original Lua code is processed through LuaDec's decompiler
2. The resulting decompiled code is recompiled to bytecode
3. Both original and recompiled bytecode are compared instruction by instruction
4. Results are reported as either "pass" (exact match) or "fail" (with discrepancies noted)

Sample output from a function comparison test:
```
-- function check pass 0  
-- function check fail 0_0 : cannot compile  
-- function check fail 0_1 : different code size; sizecode org: 66, decompiled: 67, same: 47;
```

This output indicates that the main function (0) passed, a nested function (0_0) failed because it couldn't be compiled, and another nested function (0_1) had a size mismatch with 47 matching instructions.

Sources: [ReadMe.md:49-54](), [bin/test-long.bat:8-12]()

## 4. Test Execution Process

The test execution in LuaDec follows a structured process to verify functionality across different scenarios:

```mermaid
graph TD
    A["test-long.bat"] -->|"Executes 4 Test Types"| B["Standard Function Comparison"]
    A -->|"Executes 4 Test Types"| C["No Subfunction Processing"]
    A -->|"Executes 4 Test Types"| D["Specific Function Testing"]
    A -->|"Executes 4 Test Types"| E["Disassembly Testing"]
    
    subgraph "Test Files"
        F["Source Files\n(test/)"]
        G["Compiled Files\n(test-compiled/)"]
    end
    
    B --> F & G
    C --> F & G
    D --> F & G
    E --> F & G
    
    subgraph "Result Processing"
        H["fun_check_count.lua"] -->|"Processes"| I["Summary Files"]
    end
    
    B & C & D --> I
```

The execution process involves:

1. Running each test type against both source Lua files and compiled bytecode files
2. Generating summary files that capture "function check" results
3. Generating error logs with detailed information about test failures
4. Processing summaries to count pass/fail rates with `fun_check_count.lua`

The test script automatically deletes previous test outputs before generating new ones to ensure clean results.

Sources: [bin/test-long.bat:1-42]()

## 5. Testing with Nested Functions

Testing nested functions is a crucial aspect of LuaDec verification due to the complexity of handling function scopes and closure relationships.

The testing infrastructure provides several approaches for testing nested functions:

1. **Printing Nested Function Structure** (`-pn`): Displays the hierarchical structure of nested functions
   ```
   luadec -pn test.lua
   0
     0_0
       0_0_0
     0_1
   ```

2. **Testing Specific Functions** (`-f`): Targets tests at individual nested functions
   ```
   luadec -f 0_1 test.lua
   ```

3. **No Subfunction Processing** (`-ns`): Tests only the specified function without processing subfunctions
   ```
   luadec -ns -f 0_1 test.lua
   ```

The nested function testing validates LuaDec's ability to correctly handle lexical scoping, upvalues, and closure relationships in decompiled code.

Sources: [ReadMe.md:37-48](), [bin/test-long.bat:14-15]()

## 6. Opcode Coverage Testing

Complete opcode coverage is essential for ensuring LuaDec can properly handle all Lua instructions. The project includes specialized test files that exercise all opcodes for each supported Lua version.

```mermaid
graph LR
    subgraph "Opcode Test Files"
        A["allopcodes-5.1.lua"] -->|"Covers"| D["Lua 5.1 Opcodes"]
        B["allopcodes-5.2.lua"] -->|"Covers"| E["Lua 5.2 Opcodes"]
        C["allopcodes-5.3.lua"] -->|"Covers"| F["Lua 5.3 Opcodes"]
    end
    
    subgraph "Processing"
        G["gen-allopcodes-h.cmd"] -->|"Generates"| H["Header Files for Testing"]
    end
    
    A & B & C -->|"Used By"| G
    
    subgraph "Test Approach"
        I["Direct Decompilation"] -->|"Tests"| J["Opcode Handling"]
        K["Function Comparison"] -->|"Verifies"| L["Functional Equivalence"]
    end
```

The opcode coverage files include:

1. **[bin/allopcodes-5.1.lua]()**:
   - Covers Lua 5.1-specific opcodes: GETUPVAL, GETGLOBAL, etc.
   - Contains 37 lines targeting all Lua 5.1 instructions

2. **[bin/allopcodes-5.2.lua]()**:
   - Covers Lua 5.2-specific opcodes and changed behavior
   - Contains 54 lines with additional test cases for 5.2 features

3. **[bin/allopcodes-5.3.lua]()**:
   - Covers Lua 5.3-specific opcodes: IDIV, BAND, BOR, etc.
   - Contains extended testing for bitwise operations and numeric types

Each test file meticulously exercises every opcode supported by its respective Lua version, ensuring complete instruction coverage. A script (`gen-allopcodes-h.cmd`) converts these test files into header files used in the testing process.

Sources: [bin/allopcodes-5.1.lua:1-38](), [bin/allopcodes-5.2.lua:1-54](), [bin/allopcodes-5.3.lua:1-55](), [luadec/gen-allopcodes-h.cmd:1-13]()

## 7. Test Result Analysis

Test results are captured in several output files that provide different levels of information for analysis:

| File Type | Purpose | Content |
|-----------|---------|---------|
| Summary files | Quick overview of test results | Function check pass/fail status |
| Error logs | Detailed error information | Compilation errors and warnings |
| Disassembly error logs | Bytecode analysis issues | Problems during disassembly |

The result files follow a naming convention:
- `test_fc_summary.txt`: Standard function comparison summary
- `test_fc_error.txt`: Standard function comparison errors
- `test_fc_ns_summary.txt`: No-subfunction mode summary
- `test_fc_f_summary.txt`: Specific function testing summary
- `test_dis_error.txt`: Disassembly test errors

A helper script (`fun_check_count.lua`) analyzes the summary files to provide statistics on test pass/fail rates, facilitating quick evaluation of test results.

Sources: [bin/test-long.bat:3-6](), [bin/test-long.bat:38-41]()

## 8. Troubleshooting Failed Tests

When tests fail, LuaDec provides detailed diagnostics to help identify the root cause. Common failure patterns and their interpretations include:

1. **"cannot compile"**: Indicates the decompiled code couldn't be recompiled, often due to syntax errors in the decompiled output

2. **"different code size"**: Shows a mismatch between original and recompiled bytecode size, with details on how many instructions matched:
   ```
   different code size; sizecode org: 66, decompiled: 67, same: 47
   ```

3. **Disassembly errors**: Indicate problems in the bytecode parsing or instruction decoding process

When investigating test failures, developers should:

1. Examine the specific function that failed using the `-f` option
2. Check the disassembly of both original and decompiled versions
3. Look for differences in control flow or register usage
4. Review the error logs for compilation errors

The combination of different test types (standard, no-subfunction, specific function) helps isolate where problems occur in the decompilation process.

Sources: [ReadMe.md:49-57](), [bin/test-long.bat:20-35]()

## 9. Adding New Tests

To extend the test suite with new test cases, developers should follow these guidelines:

1. Place new Lua source files in the `/test` directory
2. Consider adding compiled versions in the `/test-compiled` directory
3. Ensure tests focus on specific decompilation challenges:
   - Complex control structures
   - Nested functions with closures
   - Edge cases in opcode handling
   - Version-specific Lua features

New tests should ideally be accompanied by documentation explaining what aspect of decompilation they're designed to verify. The test-long.bat script will automatically include new test files in its execution.

For version-specific tests, consider extending the relevant allopcodes file to include new opcodes or language features.

Sources: [bin/test-long.bat:8-25]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)

</details>



This page provides a comprehensive overview of the LuaDec test suite, which is essential for verifying the correctness and functionality of the LuaDec decompiler across various Lua versions. The test suite helps ensure that code decompilation produces accurate results and that changes to the codebase don't introduce regressions. For specific details about the function comparison testing approach, see [Function Comparison Tests](#6.2).

## Test Suite Structure

The LuaDec test suite consists of several components that work together to validate different aspects of the decompilation process:

```mermaid
flowchart TD
    subgraph "Test Suite Components"
        A["Function Comparison Tests"]
        B["Opcode Coverage Tests"]
        C["Disassembly Tests"]
        D["Nested Function Tests"]
    end

    subgraph "Test Input Files"
        E["Regular Lua Files (.lua)"]
        F["Compiled Lua Files (.luac)"]
        G["All-Opcode Test Files"]
    end

    subgraph "Test Infrastructure"
        H["test-long.bat Script"]
        I["fun_check_count.lua"]
    end

    E --> A
    F --> A
    E --> C
    F --> C
    G --> B
    E --> D
    H --> A & B & C & D
    A --> I
```

Sources: [bin/test-long.bat](), [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua]()

## Test Components

### Function Comparison Tests

Function comparison tests are the primary validation mechanism in the LuaDec test suite. These tests verify that decompiled functions match the original functions in terms of bytecode instructions.

The test process:
1. Decompile a Lua file or compiled Lua file using LuaDec
2. Recompile the decompiled code
3. Compare the bytecode instructions of the original and recompiled functions
4. Report matching and mismatching functions

The command-line option `-fc` is used to perform function comparison tests. The test results indicate whether functions passed or failed the comparison.

```
-- function check pass 0
-- function check fail 0_0 : cannot compile
-- function check fail 0_1 : different code size; sizecode org: 66, decompiled: 67, same: 47;
```

Sources: [ReadMe.md:49-54](), [bin/test-long.bat:8-9]()

### Opcode Coverage Tests

Opcode coverage tests ensure that the decompiler correctly handles all Lua opcodes for each supported Lua version. The test suite includes specialized Lua files that exercise all opcodes for each version:

| Test File | Purpose |
|-----------|---------|
| allopcodes-5.1.lua | Tests all Lua 5.1 opcodes |
| allopcodes-5.2.lua | Tests all Lua 5.2 opcodes |
| allopcodes-5.3.lua | Tests all Lua 5.3 opcodes |

Each file contains a single function that uses every opcode available in the respective Lua version. These files are used both as test inputs and for generating reference bytecode files during the build process.

Sources: [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua](), [luadec/gen-allopcodes-h.cmd]()

### Disassembly Tests

Disassembly tests verify that the bytecode disassembly functionality of LuaDec works correctly. These tests use the `-dis` command-line option to disassemble Lua files and compiled Lua files, checking for errors in the process.

The test-long.bat script runs disassembly tests with different options:
- Basic disassembly: `luadec -dis`
- Disassembly without processing subfunctions: `luadec -dis -ns`
- Disassembly of specific nested functions: `luadec -dis -f 0_3`

Disassembly errors are captured in a log file for further analysis.

Sources: [bin/test-long.bat:21-35](), [ReadMe.md:35-36]()

### Nested Function Tests

Nested function tests verify that the decompiler correctly handles nested function definitions within Lua code. The test suite examines the structure of nested functions and tests the decompilation of specific nested functions.

The command-line options used for these tests include:
- `-pn`: Print nested functions structure
- `-f`: Decompile only specific nested functions
- `-ns`: Do not process subfunctions

Example of nested function structure output:
```
0
  0_0
    0_0_0
  0_1
```

This output shows the hierarchical structure of functions, where `0` is the main function, `0_0` and `0_1` are its nested functions, and `0_0_0` is a function nested within `0_0`.

Sources: [ReadMe.md:37-48](), [bin/test-long.bat:14-15]()

## Test Execution Flow

The primary test execution is managed by the `test-long.bat` script, which runs various test cases and collects results:

```mermaid
sequenceDiagram
    participant TL as "test-long.bat"
    participant LD as "luadec executable"
    participant TF as "Test Files"
    participant FC as "fun_check_count.lua"
    participant LS as "Log Storage"
    
    TL->>LS: Clear previous test logs
    
    Note over TL,LD: Function Comparison Tests
    TL->>LD: Run -fc on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors and summaries
    
    TL->>LD: Run -fc -ns on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors and summaries
    
    TL->>LD: Run -fc -f 0_3 on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors and summaries
    
    Note over TL,LD: Disassembly Tests
    TL->>LD: Run -dis on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors
    
    TL->>LD: Run -dis -ns on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors
    
    TL->>LD: Run -dis -f 0_3 on .lua files
    LD->>TF: Process test files
    TF->>LD: Return results
    LD->>LS: Log errors
    
    Note over TL,FC: Results Analysis
    TL->>FC: Analyze test_fc_summary.txt
    FC->>TL: Return analysis
    TL->>FC: Analyze test_fc_summary_c.txt
    FC->>TL: Return analysis
```

Sources: [bin/test-long.bat]()

## Test Files Organization

The test files are organized into specific directories based on their purpose:

```mermaid
graph TD
    subgraph "Test Files Structure"
        A["../test"]
        B["../test-compiled"]
        C["bin/"]
    end
    
    subgraph "File Types"
        D["Lua Source Files (.lua)"]
        E["Compiled Lua Files (.luac)"]
        F["Test Scripts"]
        G["Opcode Test Files"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
    
    G --- G1["allopcodes-5.1.lua"]
    G --- G2["allopcodes-5.2.lua"]
    G --- G3["allopcodes-5.3.lua"]
    
    F --- F1["test-long.bat"]
    F --- F2["fun_check_count.lua"]
```

Sources: [bin/test-long.bat:8-35]()

## Test Results Analysis

The test suite generates several output files that capture test results and errors:

| File Pattern | Content |
|--------------|---------|
| test_fc_error*.txt | Function comparison errors |
| test_fc_summary*.txt | Function comparison summaries |
| test_dis_error.txt | Disassembly errors |

The `fun_check_count.lua` script analyzes the summary files to provide aggregated statistics about test results.

Sources: [bin/test-long.bat:3-6](), [bin/test-long.bat:38-41]()

## Opcode Coverage Validation

The "allopcodes" files serve a dual purpose within the LuaDec system. In addition to being used for testing, they are also incorporated into the build process to generate header files for reference bytecode:

```mermaid
flowchart LR
    subgraph "Opcode Files"
        A["allopcodes-5.1.lua"]
        B["allopcodes-5.2.lua"]
        C["allopcodes-5.3.lua"]
    end
    
    subgraph "Build Process"
        D["gen-allopcodes-h.cmd"]
        E["luac"]
        F["bin2c.lua"]
    end
    
    subgraph "Generated Files"
        G["allopcodes.lua"]
        H["allopcodes.luac"]
        I["allopcodes_lua.h"]
        J["allopcodes_luac.h"]
    end
    
    A & B & C --> D
    D --> G
    G --> E
    E --> H
    G --> F --> I
    H --> F --> J
```

These generated header files include the raw bytecode data needed by the decompiler for testing and validation purposes.

Sources: [luadec/gen-allopcodes-h.cmd]()

## Running Tests

To run the complete test suite on Windows:

1. Navigate to the `bin` directory
2. Execute `test-long.bat`
3. Examine the generated log files for errors and test summaries

For specific test cases, you can use the individual command-line options mentioned in the [Test Components](#test-components) section directly with the luadec executable.

Sources: [bin/test-long.bat](), [ReadMe.md:49-54]()

## Test Suite Extensions

When adding support for new Lua versions or modifying existing decompiler functionality, the test suite should be extended accordingly:

1. Create a new `allopcodes-X.Y.lua` file that exercises all opcodes for the new Lua version
2. Update the test scripts to include the new test files
3. Add new test cases for any specific edge cases or new functionality

For more information on adding support for new Lua versions, see the [Adding Support for New Lua Versions](#7.1) page.

Sources: [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua]()

---

# Page: Function Comparison Tests

# Function Comparison Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [bin/test-long.bat](bin/test-long.bat)
- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



## Purpose and Scope

Function Comparison Tests provide a mechanism for verifying the accuracy of the LuaDec decompilation process. These tests ensure that the decompiled Lua code maintains functional equivalence with the original bytecode by recompiling the decompiled code and comparing it instruction-by-instruction with the original. This page explains how these tests work, how to use them, and how to interpret their results.

For information about the general testing infrastructure, see [Test Suite](#6.1).

## Overview of Function Comparison Testing

Function Comparison Tests operate on a simple principle: decompile a Lua function, recompile it, and compare the resulting bytecode with the original. This process validates that decompilation preserves the semantics and structure of the original code.

```mermaid
flowchart TB
    A["Original Lua Bytecode"] --> B["LuaDec Decompiler"]
    B --> C["Decompiled Lua Source"]
    C --> D["Lua Compiler"]
    D --> E["Recompiled Bytecode"]
    A --> F["Comparison Logic"]
    E --> F
    F --> G["Test Results"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

The comparison focuses on:
- Function size (number of instructions)
- Opcode sequences
- Parameters, upvalues, and other function properties

Sources: [luadec/luadec.c:50-51](), [bin/test-long.bat:8-16]()

## Using Function Comparison Tests

### Command-Line Interface

To run function comparison tests, use the `-fc` flag with the luadec command:

```
luadec -fc input.lua
```

This will decompile each function in the input file, attempt to recompile it, and report if the comparison succeeds or fails.

Additional options can be combined with `-fc`:

- `-ns`: Don't process subfunctions
- `-f NUM`: Test only a specific function (e.g., `-f 0_3` tests function with ID 0_3)

Sources: [luadec/luadec.c:294-295](), [bin/test-long.bat:8-16]()

### Test Output Format

When running with `-fc`, LuaDec outputs comparison results in the following format:

```
-- function check pass FUNCTION_ID
```

Or in case of failure:

```
-- function check fail FUNCTION_ID : REASON
```

Where `REASON` may include details such as:
- `cannot compile`: The decompiled code has syntax errors
- `different code size; sizecode org: X, decompiled: Y, same: Z`: The original and recompiled functions have different numbers of instructions

Sources: [bin/test-long.bat:8-9]()

## Implementation Details

### Test Process Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant LD as "LuaDec (main)"
    participant DC as "Decompiler"
    participant LC as "Lua Compiler"
    participant CP as "Comparator"
    
    U->>LD: "luadec -fc input.lua"
    LD->>DC: Decompile functions
    DC-->>LD: Decompiled source
    LD->>LC: Compile decompiled source
    LC-->>LD: Compiled bytecode
    LD->>CP: Compare original with recompiled
    CP-->>LD: Comparison results
    LD-->>U: Report test results
```

Sources: [luadec/luadec.c:448-454]()

### Core Components in Function Comparison

The function comparison testing system consists of several key components:

1. **Test Flag Detection**: The `func_check` flag in luadec.c that activates comparison testing
2. **Bytecode Examination**: Functions that examine bytecode instruction by instruction
3. **Reporting Mechanism**: Output formatting for test results
4. **Test Automation Scripts**: Batch files that run tests across multiple files

Function comparison focuses on the bytecode level rather than source code text, ensuring functional equivalence regardless of formatting or variable name differences.

Sources: [luadec/luadec.c:50](), [luadec/luadec.c:449-454]()

## Automated Test Execution

LuaDec includes a batch script for running comprehensive function comparison tests:

```mermaid
flowchart LR
    A["test-long.bat"] --> B["Basic FC Tests"]
    A --> C["No Subfunctions Tests"]
    A --> D["Specific Function Tests"]
    
    B --> E["Summary Files"]
    C --> E
    D --> E
    
    E --> F["Analysis Scripts"]
    F --> G["Test Reports"]
```

The `test-long.bat` script executes luadec with various combinations of options:
- Standard `-fc` tests on all files
- `-fc -ns` tests (skipping subfunctions)
- `-fc -f 0_3` tests (testing specific functions)

Results are saved to summary files for analysis:
- `test_fc_summary.txt` for regular tests
- `test_fc_ns_summary.txt` for no-subfunctions tests
- `test_fc_f_summary.txt` for specific function tests

Sources: [bin/test-long.bat:1-16](), [bin/test-long.bat:38-41]()

## Interpreting Test Results

### Success Scenarios

When a function passes the comparison test, it indicates:
- The decompiler correctly reconstructed the function's logic
- The recompiled bytecode matches the original in structure and behavior
- Variables and control flow are properly reconstructed

### Failure Scenarios and Troubleshooting

Common reasons for test failures include:

| Failure Type | Description | Potential Causes |
|--------------|-------------|------------------|
| Cannot Compile | Syntax errors in decompiled code | Complex constructs not properly decompiled |
| Different Code Size | Instruction count mismatch | Optimization differences, expanded/condensed expressions |
| Partial Matching | Some instructions match, others don't | Control flow reconstruction issues |

When analyzing failures, look at the percentage of matching instructions to gauge how close the decompilation came to the original.

Sources: [bin/test-long.bat:8-9](), [bin/test-long.bat:38-41]()

## Integration with Development Workflow

Function Comparison Tests play a vital role in the development and improvement of LuaDec. They can be used to:

1. Validate changes to the decompiler
2. Identify patterns of code that cause decompilation issues
3. Measure improvements in decompilation accuracy over time
4. Determine compatibility with different Lua versions

Developers can use these tests to ensure their changes to the decompiler don't break existing functionality while improving support for problematic code patterns.

Sources: [luadec/luadec.c:448-454](), [bin/test-long.bat:1-16]()

## Limitations

While Function Comparison Tests are valuable, they have some inherent limitations:

1. **Non-deterministic Compilation**: Some Lua compilers may generate slightly different bytecode for equivalent code
2. **Functionally Equivalent Alternatives**: Different source code can produce identical behavior
3. **Debug Information**: Tests may be affected by presence or absence of debug info

The tests focus on functional equivalence rather than exact bytecode reproduction, which is sufficient for most use cases.

Sources: [luadec/luadec.c:287-288](), [bin/test-long.bat:17-18]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)

</details>



This page covers advanced topics for contributors and power users of the luadec system. It provides detailed information for those who want to extend or customize the decompiler by adding support for new Lua versions or modifying the decompilation process itself. For general information about using luadec, see [Installation & Usage](#1.2).

## Adding Support for New Lua Versions

Luadec supports multiple Lua versions (5.1, 5.2, and 5.3) through a compatibility layer that abstracts away version-specific differences. Adding support for a new Lua version (such as Lua 5.4) requires understanding both the Lua bytecode format changes and luadec's internal architecture.

### Lua Bytecode Version Differences

Each Lua version introduces changes to the bytecode format, instruction set, and internal data structures. The key differences include:

| Lua Version | Major Bytecode Changes |
|-------------|------------------------|
| 5.1         | Base version supported by luadec |
| 5.2         | Added new opcodes (e.g., SETTABUP), replaced SETGLOBAL/GETGLOBAL with GETTABUP/SETTABUP, changed upvalue format |
| 5.3         | Added bitwise operators, integer subtype, removed table length operator |
| 5.4         | New instruction format, to-be-closed variables, const-to-const assignments, etc. |

### Version Compatibility Architecture

The diagram below illustrates how luadec's compatibility layer handles different Lua versions:

```mermaid
graph TD
    A["lua-compat.h"] --> B{"LUA_VERSION_NUM?"}
    B -->|"501"| C["Lua 5.1 Definitions"]
    B -->|"502"| D["Lua 5.2 Definitions"]
    B -->|"503"| E["Lua 5.3 Definitions"]
    B -->|"New Version"| F["New Version Definitions"]
    
    C --> G["Common Interface"]
    D --> G
    E --> G
    F --> G["(API, Types, Constants)"]
    
    G --> H["ProcessCode()"]
    
    H --> I["Version-specific Opcode Handling"]
    
    I -->|"501"| J["5.1 Opcodes (OP_GETGLOBAL, etc.)"]
    I -->|"502/503"| K["5.2/5.3 Opcodes (OP_GETTABUP, etc.)"]
    I -->|"New Version"| L["New Version Opcodes"]
```

Sources: [.travis.yml:8-10](), [luadec/decompile.c:2018-2025]()

### Steps to Add Support for a New Lua Version

Follow these steps to add support for a new Lua version:

1. **Update the Compatibility Layer**:
   - Modify `lua-compat.h` to add preprocessor conditions for the new version
   - Provide appropriate mappings for changed data structures and API functions

2. **Add New Opcode Handlers**:
   - Add version-specific code in `ProcessCode()` for new or changed opcodes
   - Example for existing versioned code:

```
#if LUA_VERSION_NUM == 501
case OP_GETGLOBAL:
    /* Lua 5.1 specific code for GETGLOBAL */
    break;
#endif
#if LUA_VERSION_NUM == 502 || LUA_VERSION_NUM == 503
case OP_GETTABUP:
    /* Lua 5.2/5.3 specific code for GETTABUP */
    break;
#endif
```

3. **Handle Bytecode Format Changes**:
   - Update the Proto structure handling to accommodate format changes
   - Adjust how constants, upvalues, and local variables are processed

4. **Update the Build System**:
   - Modify the Makefile to support building with the new Lua version
   - Update CI configuration (`.travis.yml`) to test the new version

5. **Test Thoroughly**:
   - Create test cases covering all new opcodes and features
   - Ensure backwards compatibility is maintained

Sources: [luadec/decompile.c:2181-2195](), [luadec/decompile.c:2220-2236]()

## Customizing the Decompilation Process

The luadec decompilation process can be customized in various ways to change how bytecode is analyzed and translated into source code. This section explains the decompilation pipeline and provides guidance on how to modify it.

### Decompilation Pipeline Architecture

The diagram below shows the core components of the decompilation process:

```mermaid
graph TD
    A["ProcessCode()"] -->|"Instruction Analysis"| B["Symbolic Register Tracking"]
    B --> C["Control Flow Analysis"]
    C --> D["Boolean Expression Building"]
    D --> E["Statement Assembly"]
    E --> F["Source Code Generation"]
    
    subgraph "Key Internal Structures"
        G["Function struct"]
        H["LogicExp struct"] 
        I["BoolOp struct"]
        J["LoopItem struct"]
        K["AstStatement struct"]
    end
    
    G -.->|"state"| A
    H -.->|"expressions"| D
    I -.->|"operations"| D
    J -.->|"loops"| C
    K -.->|"AST"| E
```

Sources: [luadec/decompile.h:36-99](), [luadec/decompile.c:1038-1092]()

### Key Components and Extension Points

#### 1. Function State Structure

The `Function` structure maintains the entire state of the decompilation process, including register values, control structures, and scope information:

```mermaid
classDiagram
    class Function {
        +Proto* f
        +int pc
        +char* R[MAXARG_A]
        +int Rprio[MAXARG_A]
        +int Rtabl[MAXARG_A]
        +int Rvar[MAXARG_A]
        +LoopItem* loop_tree
        +List bools
        +AstStatement* funcBlock
        +AstStatement* currStmt
        +StringBuffer* decompiledCode
    }
    
    Function --> Proto : references
    Function --> LoopItem : tracks loops
    Function --> AstStatement : builds AST
```

Sources: [luadec/decompile.h:36-99]()

#### 2. Customizing Expression Construction

The expression system builds Lua expressions from bytecode instructions. The main extension points include:

- `MakeBoolean()` - Constructs logical expressions from conditional operations
- `AssignReg()` - Handles register assignment for creating expressions
- `PrintTable()` - Formats table construction expressions

Sources: [luadec/decompile.c:345-544](), [luadec/decompile.c:727-781]()

#### 3. Customizing Statement Generation

Statement generation converts sequences of operations into Lua statements:

- `AddStatement()` - Adds a statement to the AST
- `FlushBoolean()` - Converts pending boolean operations into if/while statements
- `DeclareLocals()` - Handles local variable declarations
- `ReleaseLocals()` - Manages the end of variable scope

Sources: [luadec/decompile.c:704-715](), [luadec/decompile.c:648-693]()

#### 4. Customizing Control Flow Analysis

The control flow analysis maps bytecode jump instructions to Lua control structures:

- `AddToLoopTree()` - Builds the loop hierarchy from jumps
- `GetJmpAddr()` - Resolves the true destination of jump instructions
- `LeaveBlock()` - Handles exiting control flow blocks

Sources: [luadec/decompile.c:176-197](), [luadec/decompile.c:127-141](), [luadec/decompile.c:1973-2150]()

### Example Customization: Enhancing Loop Detection

One common customization is improving loop detection to generate more readable control structures. The loop detection process is implemented in the `ProcessCode()` function with loop structure tracked through `LoopItem` objects:

```mermaid
graph TD
    A["ProcessCode() - First Pass"] -->|"Identify Jump Patterns"| B["Create LoopItem structs"]
    B --> C["Build Loop Tree"]
    C --> D["ProcessCode() - Second Pass"]
    D -->|"Traverse Loop Tree"| E["Generate Control Flow Statements"]
    
    F["OP_JMP"] -->|"Forward Jump"| G["if/then/else or break"]
    F -->|"Backward Jump"| H["while or repeat"]
    I["OP_FORLOOP"] --> J["numeric for loop"]
    K["OP_TFORLOOP"] --> L["generic for loop"]
```

To enhance loop detection:

1. Modify the loop structure identification in `ProcessCode()` first pass
2. Adjust the `AddToLoopTree()` function to handle more complex loop patterns
3. Customize the `FlushBoolean()` function to generate improved control flow statements

Sources: [luadec/decompile.c:1907-1971](), [luadec/decompile.c:146-165]()

### Extension Example: Adding Custom Optimizations

To add custom optimization passes to the decompiler:

1. Create a new function that operates on the `Function` structure after decompilation
2. Traverse the AST (`funcBlock` and nested statements) to identify optimization opportunities
3. Apply transformations to simplify or clarify the code
4. Hook your optimization into the `ProcessCode()` function before final output

Example optimization targets:
- Collapsing redundant if-statements
- Simplifying boolean expressions
- Converting while-loops with break to more idiomatic forms
- Improving variable name generation

Sources: [luadec/decompile.c:1782-1867](), [luadec/decompile.c:1334-1353]()

## Working with External Tools

Luadec can be integrated with other tools to enhance the decompilation process. This involves:

1. **Pre-processing Bytecode**: Using tools like ChunkSpy to analyze or modify bytecode before decompilation
2. **Post-processing Source Code**: Applying formatting, renaming, or other transformations to the decompiled output
3. **Integration with IDEs**: Creating plugins to provide seamless decompilation within development environments

### Build System Integration

To integrate custom modifications into the luadec build system:

1. Create a new source file for your customizations
2. Update the Makefile to include your source file in the build
3. Define appropriate preprocessor flags to conditionally include your modifications
4. Add test cases to verify your changes don't break existing functionality

Sources: [.travis.yml:12-16]()

## Troubleshooting Decompilation Issues

When extending luadec, you may encounter various challenges:

| Issue | Troubleshooting Approach |
|-------|--------------------------|
| Version incompatibility | Check preprocessor conditions in `lua-compat.h` and verify opcode handling |
| New opcodes not handled | Add cases in the main switch statement in `ProcessCode()` |
| Incorrect control flow | Examine the `LoopItem` tree construction and loop detection logic |
| Invalid expressions | Debug the `MakeBoolean()` and `PrintLogicExp()` functions |
| Missing local variables | Check `DeclareLocals()` and `ReleaseLocals()` functions |

For detailed debugging:

1. Enable debug output with `debug = 1`
2. Add additional print statements in key functions
3. Use the function check feature to compare original and decompiled functions

Sources: [luadec/decompile.c:1506-1507](), [luadec/decompile.c:413-421]()

## Future Directions

As Lua continues to evolve, luadec will need ongoing development to support new versions and improve decompilation quality. Potential areas for enhancement include:

1. Adding support for Lua 5.4 and beyond
2. Improving variable name recovery
3. Enhancing table construction representation
4. Better handling of coroutines and closures
5. Supporting LuaJIT's extended bytecode format

Contributors are encouraged to focus on these areas to keep luadec relevant and valuable to the Lua community.

Sources: [luadec/decompile.c:1546-1574]()

---

# Page: Adding Support for New Lua Versions

# Adding Support for New Lua Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)
- [luadec/lundump-5.1.c](luadec/lundump-5.1.c)

</details>



## Purpose and Scope

This document provides a comprehensive guide for extending LuaDec to support new versions of Lua beyond the currently supported ones (5.1, 5.2, and 5.3). It covers the process of identifying and implementing the necessary changes to handle differences in bytecode format, opcodes, and APIs across Lua versions.

For information on existing Lua version support, see [Cross-Version Compatibility](#4) and the specific version pages ([Lua 5.1 Support](#4.1), [Lua 5.2 Support](#4.2), [Lua 5.3 Support](#4.3)).

## Understanding Lua Version Differences

Before adding support for a new Lua version, it's essential to understand the key differences that affect decompilation:

### Bytecode Format Changes

Each Lua version may introduce changes to the bytecode format, including:
- Header structure
- Function prototype format
- Constant representation
- Debug information

### Opcode Changes

Lua versions commonly introduce new opcodes and modify or remove existing ones. For example:
- Lua 5.2 introduced the `LOADKX` opcode
- Lua 5.3 added bitwise operation opcodes (`BAND`, `BOR`, etc.)

### API and Internal Structure Changes

Changes to Lua's internal structures and APIs can affect how LuaDec interacts with Lua:
- Type system modifications
- Memory management differences
- Function calling conventions

Sources: [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua]()

## Key Components Requiring Modification

The following diagram illustrates the main components that require modification when adding support for a new Lua version:

```mermaid
graph TD
    A["New Lua Version"] --> B["Bytecode Format"]
    A --> C["Opcode Set"]
    A --> D["API & Types"]
    
    B --> E["Bytecode Loader<br>(lundump-X.Y.c)"]
    C --> F["Opcode Definitions"]
    D --> G["Compatibility Layer<br>(lua-compat.h)"]
    
    E --> H["Decompiler Core"]
    F --> H
    G --> H
    
    I["Test Files<br>(allopcodes-X.Y.lua)"] --> J["Verification"]
    H --> J
```

Title: Components Affected by Lua Version Changes

Sources: [luadec/lundump-5.1.c](), [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua]()

## Step-by-Step Implementation Process

### 1. Study the New Lua Version

First, thoroughly research the new Lua version's changes by:
- Reviewing the official Lua documentation and change logs
- Examining the Lua source code, particularly `lopcodes.h` and `lundump.c`
- Understanding new language features and their bytecode representation

### 2. Create Test Cases

Develop comprehensive test files that exercise all opcodes and language features:

1. Create an `allopcodes-X.Y.lua` file for the new version
2. Include examples of all language constructs and features
3. Ensure it covers both common and edge cases

```mermaid
graph LR
    A["Existing Test Cases"] --> B["Analysis of<br>Version Differences"]
    B --> C["Create New<br>allopcodes-X.Y.lua"]
    D["Lua Documentation"] --> B
    E["Lua Source Code"] --> B
    C --> F["Compile to<br>Bytecode"]
    F --> G["Test Bytecode<br>Disassembly"]
    G --> H["Iterate and<br>Refine"]
```

Title: Test Case Development Workflow

Sources: [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua](), [luadec/gen-allopcodes-h.cmd]()

### 3. Implement Bytecode Loader

Create a version-specific bytecode loader:

1. Study the existing loaders (e.g., `lundump-5.1.c`)
2. Create a new loader file `lundump-X.Y.c` for your version
3. Implement functions to read the new bytecode format
4. Handle any changes to function prototypes, constants, and debug information

### 4. Update Compatibility Layer

Modify the compatibility layer to support the new version:

1. Update `lua-compat.h` to detect and handle the new version
2. Add version-specific macros and functions
3. Implement abstractions for any API differences

### 5. Add Opcode Support

Update the opcode handling for the new version:

1. Define the new opcode set
2. Implement handlers for new opcodes
3. Modify existing handlers if opcode behavior has changed

### 6. Update Core Decompilation Logic

Adjust the core decompilation logic to handle version-specific differences:

1. Modify the AST builder to handle new language constructs
2. Update the expression and statement systems if needed
3. Ensure proper handling of new or modified control structures

### 7. Integrate with Build System

Update the build system to include the new version:

1. Modify Makefiles and project files
2. Add preprocessor directives for version detection
3. Update any version-specific build scripts

## Version Integration Architecture

The following diagram illustrates how version-specific components are integrated into the LuaDec system:

```mermaid
graph TD
    subgraph "Version Detection"
        A["Build-Time Detection<br>(Preprocessor Directives)"]
        B["Runtime Detection<br>(Header Analysis)"]
    end
    
    subgraph "Version-Specific Components"
        C["Bytecode Loaders"]
        C1["lundump-5.1.c"]
        C2["lundump-5.2.c"]
        C3["lundump-5.3.c"]
        C4["lundump-X.Y.c<br>(New Version)"]
        
        D["Opcode Definitions"]
        D1["Lua 5.1 Opcodes"]
        D2["Lua 5.2 Opcodes"]
        D3["Lua 5.3 Opcodes"]
        D4["Lua X.Y Opcodes<br>(New Version)"]
    end
    
    subgraph "Common Interface"
        E["Compatibility Layer<br>(lua-compat.h)"]
    end
    
    subgraph "Decompiler Core"
        F["ProcessCode<br>(decompile.c)"]
        G["AST Builder<br>(ast.c)"]
        H["Expression System<br>(expression.c)"]
        I["Statement System<br>(statement.c)"]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    
    C1 & C2 & C3 & C4 --> C
    D1 & D2 & D3 & D4 --> D
    
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
```

Title: Version-Specific Integration Architecture

Sources: [luadec/lundump-5.1.c]()

## Testing and Verification

### Create Version-Specific Test Suite

1. Compile test cases with the official Lua compiler
2. Validate bytecode loading and disassembly
3. Verify decompilation results against original source
4. Test edge cases and complex language features

### Test Automation

Use the existing test infrastructure to automate testing:

1. Adapt `test-long.bat` or similar scripts to include the new version
2. Create comparative tests between original and decompiled code
3. Implement regression tests to ensure existing versions still work

```mermaid
graph TD
    A["allopcodes-X.Y.lua"] --> B["Lua Compiler<br>(luac)"]
    B --> C["Bytecode File<br>(allopcodes.luac)"]
    C --> D["Bytecode Loader<br>Test"]
    C --> E["Decompiler<br>Test"]
    E --> F["Decompiled Source"]
    A --> G["Compare Original<br>vs Decompiled"]
    F --> G
    G --> H["Verification<br>Report"]
```

Title: Testing and Verification Process

Sources: [luadec/gen-allopcodes-h.cmd](), [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua]()

## Common Challenges and Solutions

### Handling Binary Incompatibilities

Lua versions may have binary incompatibilities in:
- Number representation
- Header structure
- String storage

**Solution**: Implement version-specific handling in the bytecode loader.

### Opcode Behavior Changes

Even opcodes with the same name might behave differently across versions.

**Solution**: Carefully document and implement version-specific behavior in the decompilation logic.

### New Language Features

New language features (e.g., bitwise operations in Lua 5.3) require support in the expression and statement systems.

**Solution**: Extend the AST, expression, and statement systems to represent the new constructs.

### Build System Complexity

Supporting multiple versions increases build system complexity.

**Solution**: Use conditional compilation and build configuration scripts to manage version-specific code.

## Version Compatibility Table

This table summarizes key differences between Lua versions that affect decompilation:

| Feature | Lua 5.1 | Lua 5.2 | Lua 5.3 | New Version |
|---------|---------|---------|---------|-------------|
| Bitwise operations | No | No | Yes | ? |
| Integer support | No | No | Yes | ? |
| Goto statement | No | Yes | Yes | ? |
| `_ENV` upvalue | No | Yes | Yes | ? |
| Yielding from pcall/metamethods | No | Yes | Yes | ? |
| UTF-8 library | No | No | Yes | ? |
| Number of opcodes | 38 | 39 | 47 | ? |

## Conclusion

Adding support for a new Lua version to LuaDec requires a systematic approach to handle bytecode format changes, opcode differences, and API modifications. By following the process outlined in this document and leveraging the existing architecture, you can successfully extend LuaDec to support new Lua versions as they are released.

Remember that thorough testing is crucial to ensure correct decompilation results, and maintaining backward compatibility with existing Lua versions is important for users of the tool.

Sources: [bin/allopcodes-5.1.lua](), [bin/allopcodes-5.2.lua](), [bin/allopcodes-5.3.lua](), [luadec/lundump-5.1.c](), [luadec/gen-allopcodes-h.cmd]()

---

# Page: Customizing the Decompilation Process

# Customizing the Decompilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [luadec/Makefile](luadec/Makefile)
- [luadec/decompile.c](luadec/decompile.c)
- [luadec/decompile.h](luadec/decompile.h)
- [luadec/expression.c](luadec/expression.c)
- [luadec/expression.h](luadec/expression.h)
- [luadec/statement.c](luadec/statement.c)
- [luadec/statement.h](luadec/statement.h)
- [test/issues/issue41_most_const_51.lua](test/issues/issue41_most_const_51.lua)
- [test/issues/issue42_function_local_scope.lua](test/issues/issue42_function_local_scope.lua)
- [test/issues/issue42_local_scope.lua](test/issues/issue42_local_scope.lua)
- [test/issues/issue43_local_func_as_upval.lua](test/issues/issue43_local_func_as_upval.lua)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



## Purpose and Scope

This document explains how to customize and extend LuaDec's decompilation process to suit specific needs. It covers modifying decompiler behavior, extending functionality, and configuring the output format. For information on adding support for new Lua versions, see [Adding Support for New Lua Versions](#7.1).

## Overview of the Decompilation System

Before diving into customization, it's important to understand the overall architecture of the decompilation process.

```mermaid
flowchart TD
    subgraph "Input"
        A["Lua Bytecode"]
    end
    
    subgraph "Core Decompilation"
        B["ProcessCode Function"] --> C["AST Construction"]
        C --> D["Variable Resolution"]
        D --> E["Expression Building"]
        E --> F["Statement Generation"]
        F --> G["Source Code Output"]
    end
    
    subgraph "Customization Points"
        H["Global Variables"]
        I["Function Structure"]
        J["Statement Formatting"]
        K["Variable Naming"]
        L["Build Options"]
    end
    
    A --> B
    H --> B
    I --> C
    J --> F
    K --> D
    L -.-> A
    G --> M["Decompiled Lua Code"]
```

Sources: [luadec/decompile.c:182-186](), [luadec/decompile.h:35-99]()

## Global Configuration Variables

LuaDec provides several global variables that can be modified to customize the decompilation process. These variables control various aspects of how the decompiler behaves.

| Variable | Type | Description | Default | File Location |
|----------|------|-------------|---------|---------------|
| `locals` | int | Controls local variable declarations | 1 | decompile.c |
| `process_sub` | int | Whether to process sub-functions | 1 | decompile.c |
| `func_check` | int | Test decompiled function by recompiling | 0 | decompile.c |
| `guess_locals` | int | Try to guess local variable names | 1 | decompile.c |
| `debug` | int | Output debug information | 0 | decompile.c |

To modify these variables, you'll need to change them in your custom build of LuaDec or set them programmatically before calling the decompilation functions.

Sources: [luadec/decompile.c:29-36]()

## Customizing Variable Names

### Local Variables

LuaDec tries to recover original variable names from debug information in the Lua bytecode. When this information is not available, it generates names like `l_0_1`. You can customize this naming convention by modifying the `FixLocalNames` function.

```mermaid
flowchart LR
    A["Input Bytecode"] --> B["Proto Structure"]
    B --> C["FixLocalNames()"]
    C --> D["getLocalName()"]
    D --> E["Decompilation"]
    
    subgraph "Customization"
        F["Modify naming pattern\nin FixLocalNames()"]
        G["Custom name generator"]
    end
    
    F --> C
    G --> C
```

The function `FixLocalNames` in decompile.c handles the creation and assignment of names to local variables. To change the naming pattern:

1. Locate the FixLocalNames function
2. Modify the sprintf call that generates variable names
3. Rebuild the decompiler

Sources: [luadec/decompile.c:47-79]()

### Upvalues

Similar to local variables, upvalue names can be customized by modifying the naming conventions used in the decompiler. The `getUpvalName` function handles upvalue name retrieval.

Sources: [luadec/decompile.c:93-101]()

## Customizing Statement Generation

The decompiler generates statements through several key functions:

| Function | Purpose | Customization Point |
|----------|---------|---------------------|
| `RawAddStatement` | Add a statement without handling pending booleans | Statement content format |
| `AddStatement` | Add a statement, handling pending booleans | Pre-statement operations |
| `AddAstStatement` | Add an AST statement node | AST structure |
| `PrintFunction` | Format the final function output | Output formatting |

### Modifying Statement Output Format

To customize how statements are printed in the output:

1. Modify the `PrintAstStatement` function in statement.c
2. Update the appropriate statement type handler (e.g., `PrintSimpleStatement`, `PrintBlockStatement`)
3. Rebuild the decompiler

```mermaid
flowchart TD
    A["AstStatement"] --> B{"Statement Type"}
    B -->|"SIMPLE_STMT"| C["PrintSimpleStatement()"]
    B -->|"BLOCK_STMT"| D["PrintBlockStatement()"]
    B -->|"IF_STMT"| E["PrintIfStatement()"]
    B -->|"Other"| F["Other handlers"]
    
    C --> G["StringBuffer"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Final Output"]
    
    subgraph "Customization Points"
        I["Formatting logic"]
        J["Indentation"]
        K["Statement separators"]
    end
    
    I -.-> C
    I -.-> D
    I -.-> E
    J -.-> G
    K -.-> G
```

Sources: [luadec/statement.c:25-278](), [luadec/statement.h:10-24]()

## Customizing Boolean Logic Handling

LuaDec has sophisticated handling for boolean expressions. You can customize how boolean expressions are constructed and formatted.

### Boolean Expression Construction

The `MakeBoolean` function builds a tree representation of boolean expressions. You can customize:

1. How complex expressions are nested
2. The handling of AND/OR operators
3. The simplification of boolean constructs

### Boolean Expression Formatting

The `PrintLogicExp` function formats boolean expressions as text. Customization points include:

1. Operator precedence rules
2. Parenthesization logic
3. Handling of negation

Sources: [luadec/decompile.c:344-544](), [luadec/decompile.c:570-585]()

## Customizing Table Handling

LuaDec reconstructs Lua tables from bytecode. To customize table handling:

1. Modify `StartTable`, `AddToTable`, and `PrintTable` functions
2. Customize array vs. hash part formatting
3. Adjust indentation and separator styles for nested tables

Sources: [luadec/decompile.c:787-897]()

## Build-Time Customization

### Debug Mode

Enable debug mode to get more information during decompilation:

```bash
make debug
```

This compiles LuaDec with the DEBUG and _DEBUG preprocessor symbols, enabling additional logging and diagnostic information.

### Custom Memory Management

The LuaDec build system supports customizing memory management with:

```bash
make memwatch
```

This integrates memwatch for memory leak detection and tracking.

### Custom Compiler Flags

You can add custom compiler flags to the build:

```bash
make MYCFLAGS="-DEXTRA_CHECKS -DCUSTOM_OPTION"
```

Sources: [luadec/Makefile:54-61]()

## Customizing the AST Structure

The Abstract Syntax Tree (AST) is central to the decompilation process. You can customize how the AST is built and traversed.

### Statement Types

LuaDec defines several statement types in the `StatementType` enum. To add a new statement type:

1. Add a new entry to the `StatementType` enum in statement.h
2. Add a string representation to the `stmttype` array
3. Create a handler function for printing the new statement type
4. Implement logic to generate this statement type during decompilation

```mermaid
classDiagram
    class AstStatement {
        +StatementType type
        +char* code
        +List* sub
        +int line
        +int sub_print_count
        +int comment_print_count
        +AstStatement* parent
    }
    
    class StatementType {
        <<enumeration>>
        SIMPLE_STMT
        BREAK_STMT
        RETURN_STMT
        FUNCTION_STMT
        DO_STMT
        WHILE_STMT
        REPEAT_STMT
        FORLOOP_STMT
        TFORLOOP_STMT
        IF_STMT
        IF_THEN_STMT
        IF_ELSE_STMT
        JMP_DEST_STMT
        CUSTOM_STMT(extension)
    }
    
    AstStatement --> StatementType
```

Sources: [luadec/statement.h:9-24](), [luadec/statement.c:9-23]()

## Customizing Loop Detection and Handling

LuaDec uses a tree structure to represent nested loops. You can customize how loops are detected and formatted:

1. Modify `NewLoopItem` to change loop item creation
2. Customize `AddToLoopTree` to change how nested loops are detected
3. Update statement generation to format loops differently

Sources: [luadec/decompile.c:146-165](), [luadec/decompile.c:176-197]()

## Function Structure Customization

The `Function` structure defined in decompile.h is the central data structure for the decompilation process. To customize the decompilation at a deeper level, you can modify this structure and its handling:

### Extending the Function Structure

1. Add new fields to the `Function` structure in decompile.h
2. Initialize these fields in `NewFunction`
3. Use these fields in the decompilation process
4. Clean up in `DeleteFunction`

```mermaid
classDiagram
    class Function {
        +Proto* f
        +int pc
        +char* R[MAXARG_A]
        +int Rprio[MAXARG_A]
        +int Rtabl[MAXARG_A]
        +int Rvar[MAXARG_A]
        +int Rpend[MAXARG_A]
        +int Rinternal[MAXARG_A]
        +int Rcall[MAXARG_A]
        +List tables
        +IntSet* tpend
        +LoopItem* loop_tree
        +List breaks
        +List continues
        +List jmpdests
        +List bools
        +AstStatement* funcBlock
        +AstStatement* currStmt
        +StringBuffer* decompiledCode
        +int indent
        +char* funcnumstr
        +CustomField(extension)
    }
```

Sources: [luadec/decompile.h:37-99](), [luadec/decompile.c:1038-1092]()

## Practical Example: Customizing Variable Naming

Here's a step-by-step example of customizing how local variables are named:

1. Locate the `FixLocalNames` function in decompile.c
2. Find the variable naming pattern (e.g., `sprintf(tmpname, "l_%s_%d", funcnumstr, i);`)
3. Modify the pattern to your preferred format (e.g., `sprintf(tmpname, "local_%s_%d", funcnumstr, i);`)
4. Rebuild LuaDec with `make`

This will change the naming pattern for all generated local variable names.

Sources: [luadec/decompile.c:73-76]()

## Practical Example: Adding Custom Statement Comments

To add custom comments to specific statement types:

1. Modify the appropriate statement printer function in statement.c
2. Add logic to include your custom comments
3. Rebuild LuaDec

For example, to add comments to all loop statements:

```c
// In statement.c, modify PrintBlockStatement
if (stmt->type == WHILE_STMT || stmt->type == REPEAT_STMT || stmt->type == FORLOOP_STMT) {
    StringBuffer_add(buff, "-- Custom loop comment\n");
}
```

Sources: [luadec/statement.c:137-179]()

## Advanced Customization: Extending Expression Handling

For more advanced customization, you can extend the expression system defined in expression.h and expression.c:

1. Add new expression types to the `ExpressionType` enum
2. Create new expression creation functions
3. Implement handling for your expression types in the decompilation process
4. Update the expression printer to output your custom expressions

```mermaid
classDiagram
    class Expression {
        +ExpressionType type
        +OpCode op
        +int reg
        +int pc
        +int idx
        +Expression* left
        +Expression* right
        +List* args
    }
    
    class ExpressionType {
        <<enumeration>>
        CONST_VAL
        LOCAL_VAR
        GLOBAL_VAR
        UPVAL_VAR
        VARARG_VAR
        FUNC_DEF
        TABLE_DEF
        TABLE_REF
        FUNC_CALL
        UNARY_EXP
        BINARY_EXP
        CUSTOM_EXP(extension)
    }
    
    Expression --> ExpressionType
```

Sources: [luadec/expression.h:10-27](), [luadec/expression.c:16-27]()

## Building and Testing Custom Modifications

After making customizations, it's important to test thoroughly:

1. Rebuild LuaDec with your changes
2. Test with a variety of Lua files
3. Compare the output with the original decompiler
4. Verify that your changes don't break existing functionality

LuaDec includes a testing framework that can be used to validate your customizations:

```bash
# Run the test suite
./test-long.bat
```

Sources: [.travis.yml:12-16]()

## Cross-Version Considerations

When customizing LuaDec, be mindful of differences between Lua versions. Customizations might need to account for version-specific behavior:

1. Use the compatibility layer in lua-compat.h
2. Check for version-specific code paths
3. Test your changes with all supported Lua versions

Sources: [vcproj-5.1/luadec.vcproj:45-46](), [vcproj-5.2/luadec.vcproj:45-46](), [vcproj-5.3/luadec.vcproj:45-46]()

## Summary

Customizing the LuaDec decompilation process allows you to tailor the output to your specific needs. The key areas for customization include:

1. Global configuration variables
2. Variable name generation
3. Statement formatting and generation
4. Boolean expression handling
5. Table reconstruction
6. AST structure and traversal
7. Build system options

By modifying these aspects of the decompiler, you can significantly alter its behavior and output format while maintaining its core functionality.
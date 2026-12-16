<!-- source: DeepWiki mcp.deepwiki.com · repo marsinator358/luajit-decompiler-v2 · page 2 Decompilation Pipeline · fetched 2026-11-16 -->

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


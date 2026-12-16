<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



ACWJ (A Compiler Writing Journey) is a self-compiling compiler for a subset of the C language. It was designed as a pedagogical project to demonstrate how compilers work through practical implementation rather than focusing solely on theory. This page introduces the compiler's purpose, architecture, key components, and development approach.

## Purpose and Goals

The primary purpose of ACWJ is to provide a practical demonstration of compiler construction techniques through incremental development. The project serves as a learning resource by showing how to build a working compiler from scratch that can ultimately compile its own source code.

Key goals of the project include:
- Building a self-compiling compiler for a subset of C
- Documenting the compiler construction process step-by-step
- Demonstrating practical compiler techniques with minimal theory
- Creating a codebase that's accessible for learning purposes

Sources: [Readme.md:1-11](), [61_What_Next/Readme.md:1-17]()

## System Architecture

The ACWJ compiler follows a traditional compiler architecture with distinct phases for processing source code into executable programs.

```mermaid
flowchart TB
    subgraph "Compilation Pipeline"
        direction LR
        Source["Source Code (.c)"] --> Scanner
        Scanner --> Parser
        Parser --> Semantic
        Semantic --> CodeGen
        CodeGen --> Assembly["Assembly Code (.s)"]
        Assembly --> Executable
    end
    
    subgraph "Front-End"
        Scanner["Scanner<br>(scan.c)"]
        Parser["Parser<br>(expr.c, decl.c, stmt.c)"]
    end
    
    subgraph "Middle-End"
        Semantic["Semantic Analysis<br>(types.c, sym.c)"]
    end
    
    subgraph "Back-End"
        CodeGen["Code Generation<br>(gen.c, cg.c, cgn.c)"]
    end
    
    subgraph "Build & Test"
        Makefile["Build System<br>(Makefile)"]
        Tests["Test Framework<br>(runtests)"]
        Driver["Compiler Driver<br>(main.c)"]
    end
    
    Makefile --> Driver
    Driver --> Scanner
    Tests --> Driver
```

Sources: [Readme.md:3-10](), [22_Design_Locals/Readme.md:7-11]()

## Core Data Structures

The compiler is built around three primary data structures that represent and process the source code.

```mermaid
classDiagram
    class token {
        +int token
        +char* tokstr
        +int intvalue
    }
    
    class ASTnode {
        +int op
        +int type
        +struct symtable* ctype
        +int rvalue
        +struct ASTnode* left
        +struct ASTnode* mid
        +struct ASTnode* right
        +struct symtable* sym
        +int a_size
    }
    
    class symtable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +struct symtable* next
        +struct symtable* member
    }
    
    ASTnode "1" --> "0..1" symtable : "references"
    ASTnode "1" --> "0..3" ASTnode : "has children"
    symtable "1" --> "0..1" symtable : "member"
    symtable "1" --> "0..1" symtable : "next"
    
    Scanner --> token : "produces"
    Parser --> ASTnode : "produces"
    SemanticAnalysis --> symtable : "manages"
    CodeGenerator --> ASTnode : "consumes"
```

Sources: [30_Design_Composites/Readme.md:139-152](), [30_Design_Composites/Readme.md:313-336]()

### Token System

The scanner reads source code character-by-character and produces tokens that represent the lexical elements of the program (identifiers, keywords, operators, constants, etc.). These tokens are passed to the parser for syntactic analysis.

### Abstract Syntax Tree (AST)

The parser builds an Abstract Syntax Tree that represents the hierarchical structure of the program. Each node in the tree corresponds to a construct in the source code (expressions, statements, declarations, etc.). The AST is the central data structure used throughout the compiler.

### Symbol Table

The symbol table stores information about identifiers in the program, including variables, functions, types, and their properties. It manages scope, type information, and memory locations for all symbols. The compiler uses multiple linked lists for different symbol categories (global symbols, local variables, parameters, struct/union types, and enum values).

Sources: [30_Design_Composites/Readme.md:132-184](), [23_Local_Variables/Readme.md:9-113]()

## Scopes and Variable Management

ACWJ implements two primary scopes for variables:

```mermaid
flowchart TB
    subgraph "Symbol Management"
        GlobalScope["Global Scope<br>Variables visible to all functions"]
        LocalScope["Local Scope<br>Variables visible only in one function"]
        
        GlobalSymbols["Global Symbol List<br>(Globhead, Globtail)"]
        LocalSymbols["Local Symbol List<br>(Loclhead, Locltail)"]
        ParamSymbols["Parameter Symbol List<br>(Parmhead, Parmtail)"]
        
        GlobalScope --> GlobalSymbols
        LocalScope --> LocalSymbols
        LocalScope --> ParamSymbols
    end
    
    subgraph "Memory Layout"
        GlobalSection["Global Section<br>Static Memory"]
        StackSection["Stack Section<br>Function-specific Memory"]
        
        GlobalVars["Global Variables"] 
        LocalVars["Local Variables"]
        Parameters["Function Parameters"]
        
        GlobalSection --> GlobalVars
        StackSection --> LocalVars
        StackSection --> Parameters
    end
    
    GlobalSymbols --> GlobalVars : "allocates"
    LocalSymbols --> LocalVars : "allocates"
    ParamSymbols --> Parameters : "allocates"
```

Sources: [22_Design_Locals/Readme.md:17-46](), [23_Local_Variables/Readme.md:9-36]()

The compiler supports two scopes (global and local) rather than implementing the full C language scope rules which would require a new scope for every compound statement. The design follows these principles:

1. **Global Variables**: Visible to all functions and stored in the global section of memory
2. **Local Variables**: Visible only within their function and stored on the stack
3. **Function Parameters**: Treated as local variables, stored on the stack

Function parameters and local variables are managed on the stack with a stack frame for each function call, enabling recursive function calls where each instance has its own local variables.

Sources: [22_Design_Locals/Readme.md:53-124](), [23_Local_Variables/Readme.md:177-275]()

## Incremental Development Approach

The compiler was built incrementally over 64 steps, with each step adding new functionality or enhancing existing features.

```mermaid
graph LR
    subgraph "Key Development Phases"
        Scanner["01-03: Scanner<br>& Basic Parsing"] --> CodeGen["04: Code<br>Generation"]
        CodeGen --> Statements["05-10: Statements<br>& Control Flow"]
        Statements --> Functions["11-13: Functions"]
        Functions --> Types["12, 15-19: Types<br>& Pointers"]
        Types --> Arrays["19-20: Arrays<br>& Strings"]
        Arrays --> CompositeTypes["30-34: Structs,<br>Unions, Enums"]
        CompositeTypes --> Preprocessor["35: Preprocessor"]
        Preprocessor --> Refinements["36-62: Features<br>& Optimizations"]
    end
    
    classDef milestone fill:#f6f6f6,stroke:#666,stroke-width:2px
    class CodeGen,Functions,CompositeTypes,Preprocessor milestone
```

Sources: [Readme.md:11-77]()

This incremental approach allows readers to follow the compiler's development process and understand how each component integrates with the others. The progression demonstrates how a complex system can be built by gradually adding functionality to a simple foundation.

## Features and Capabilities

The ACWJ compiler implements a substantial subset of the C language, including:

| Category | Supported Features |
|----------|-------------------|
| Types | `int`, `char`, `long`, pointers, arrays, structs, unions, enums |
| Control Flow | if-else, while, for, switch, break, continue |
| Functions | Function declarations, parameters, prototypes, return values |
| Variables | Global variables, local variables, static variables |
| Operators | Arithmetic, comparison, logical, bitwise, assignment, ternary |
| Memory | Address-of, dereferencing, array indexing, struct/union member access |
| Miscellaneous | Preprocessor directives, typedefs, sizeof |

While ACWJ implements a significant portion of C, it was designed primarily to be self-compiling rather than to support the entire C language specification. The goal was pedagogical rather than creating a production-ready compiler.

Sources: [61_What_Next/Readme.md:33-39](), [Readme.md:13-77]()

## Memory and Stack Management

Function calls and local variables are managed using stack frames. The x86-64 implementation follows standard conventions for stack frame layout:

```mermaid
flowchart TD
    subgraph "Stack Frame Layout"
        direction TB
        ReturnAddr["Return Address"]
        SavedRBP["Saved RBP<br>(Base Pointer)"]
        Params["Parameters<br>(if more than 6)"]
        LocalVars["Local Variables"]
        SpilledRegs["Spilled Registers"]
        
        ReturnAddr --> SavedRBP
        SavedRBP --> Params
        Params --> LocalVars
        LocalVars --> SpilledRegs
    end
    
    subgraph "Register Usage"
        ParamRegs["First 6 Parameters<br>in Registers<br>RDI, RSI, RDX, RCX, R8, R9"]
        ReturnReg["Return Value<br>in RAX/EAX"]
    end
    
    subgraph "Stack Management"
        Prologue["Function Prologue<br>- Save RBP<br>- Set up stack frame"]
        Epilogue["Function Epilogue<br>- Restore stack<br>- Restore RBP<br>- Return"]
    end
```

Sources: [22_Design_Locals/Readme.md:63-83](), [23_Local_Variables/Readme.md:198-223]()

The compiler implements register allocation and spilling:
1. **Register Allocation**: Assigns CPU registers to variables and temporary values
2. **Register Spilling**: Saves register contents to memory when more registers are needed
3. **Stack Management**: Creates and removes stack frames for function calls

Sources: [22_Design_Locals/Readme.md:96-114](), [55_Lazy_Evaluation/Readme.md:34-47]()

## Code Generation

The compiler's backend translates AST nodes into assembly code through a series of steps:

```mermaid
flowchart LR
    AST["Abstract Syntax Tree"] --> genAST["genAST()<br>Generic Code Generation"]
    
    genAST --> RegAlloc["Register Allocation"]
    genAST --> MemManage["Memory Management"]
    genAST --> ExprEval["Expression Evaluation"]
    
    RegAlloc --> CG["Target-Specific<br>Code Generation"]
    MemManage --> CG
    ExprEval --> CG
    
    CG --> x86["x86-64 Assembly"]
    CG --> ARM["ARM Assembly"]
    CG --> Other["Other Targets"]
```

Sources: [55_Lazy_Evaluation/Readme.md:37-51](), [61_What_Next/Readme.md:112-121]()

The compiler uses a modular approach to code generation, with platform-independent logic in `gen.c` and platform-specific implementations in files like `cg.c` (for x86-64). This design makes it easier to add support for new target architectures.

## Current Status and Limitations

As a pedagogical project rather than a production compiler, ACWJ has some limitations:

1. It implements a subset of C rather than the complete language
2. The register allocation strategy is relatively simple
3. Code optimization is minimal
4. Error reporting is basic

Despite these limitations, the compiler successfully compiles itself, demonstrating that it supports a sufficient subset of C to be self-hosting.

Future work on the compiler could include:
- Improved register allocation and spilling
- More code optimizations
- Support for additional C language features
- Enhanced error reporting and debugging

Sources: [61_What_Next/Readme.md:20-151]()

## Conclusion

The ACWJ compiler provides an excellent practical example of compiler construction, demonstrating the core techniques and components needed to build a self-compiling language implementation. Its incremental development approach makes it particularly valuable as a learning resource for those interested in understanding how compilers work.

---


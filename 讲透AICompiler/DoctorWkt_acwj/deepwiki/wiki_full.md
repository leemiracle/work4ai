# Page: Overview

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

# Page: Compiler Architecture

# Compiler Architecture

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
- [59_WDIW_pt1/cgn.c](59_WDIW_pt1/cgn.c)
- [59_WDIW_pt1/defs.h](59_WDIW_pt1/defs.h)
- [59_WDIW_pt1/main.c](59_WDIW_pt1/main.c)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)
- [Readme.md](Readme.md)

</details>



This page describes the high-level architecture of the ACWJ compiler, including its main components, data flow, and the compilation process. For specific details about the front-end components, see [Front-End: Scanner and Parser](#2.1), for the middle-end, see [Middle-End: Semantic Analysis](#2.2), and for the back-end, see [Back-End: Code Generation](#2.3).

## Overview

The ACWJ ("A Compiler Writing Journey") compiler implements a subset of the C language, capable of compiling itself (self-hosting). It follows a traditional multi-pass compilation approach, processing source code through several distinct phases before producing executable code.

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        Source["Source Code (.c)"] --> Preprocessor
        Preprocessor --> Scanner["Scanner (Lexical Analysis)"]
        Scanner --> Parser["Parser (Syntax Analysis)"]
        Parser --> SemanticAnalyzer["Semantic Analyzer"]
        SemanticAnalyzer --> CodeGenerator["Code Generator"]
        CodeGenerator --> AssemblyCode["Assembly Code (.s)"]
        AssemblyCode --> Assembler
        Assembler --> ObjectCode["Object Code (.o)"]
        ObjectCode --> Linker
        Linker --> Executable["Executable"]
    end
```

Sources: [main.c:40-91](), [59_WDIW_pt1/main.c:40-91]()

## Key Components

The compiler consists of three main components, each handling a specific phase of the compilation process:

```mermaid
flowchart LR
    subgraph "Front-End"
        Scanner["Scanner<br>(scan.c)"] --> Parser["Parser<br>(expr.c, stmt.c, decl.c)"]
    end
    
    subgraph "Middle-End"
        Parser --> Semantic["Semantic Analysis<br>(types.c, sym.c)"]
    end
    
    subgraph "Back-End"
        Semantic --> CodeGen["Code Generation<br>(gen.c, cg.c, cgn.c)"]
    end
    
    Source["Source Code"] --> Scanner
    CodeGen --> Assembly["Assembly Code"]
```

Sources: [Readme.md:13-77](), [62_Cleanup/main.c:42-91]()

### Compiler Driver

The compiler driver, implemented in `main.c`, orchestrates the compilation process:

1. It processes command-line arguments to determine compilation options
2. Invokes the C preprocessor on the input file
3. Sets up input and output file handles
4. Initializes the scanner and symbol table
5. Triggers parsing of global declarations
6. Handles assembly and linking phases

```mermaid
flowchart TD
    subgraph "Compiler Driver Flow"
        Start["main()"] --> ParseArgs["Parse Command Line Arguments"]
        ParseArgs --> CompileFiles["Compile Source Files"]
        CompileFiles --> Assemble["Assemble to Object Code (if needed)"]
        Assemble --> Link["Link Objects (if needed)"]
        
        subgraph "do_compile() Function"
            Preprocess["Run C Preprocessor"] --> InitCompiler["Initialize Scanner & Symbol Table"]
            InitCompiler --> GenPreamble["Generate Assembly Preamble"]
            GenPreamble --> ParseGlobals["Parse Global Declarations"]
            ParseGlobals --> GenPostamble["Generate Assembly Postamble"]
        end
        
        CompileFiles --> Preprocess
    end
```

Sources: [main.c:173-261](), [59_WDIW_pt1/main.c:173-261]()

## Core Data Structures

Three fundamental data structures form the backbone of the compiler:

### Token Structure

Tokens represent the lexical elements of the source code:

```mermaid
classDiagram
    class token {
        +int token
        +char* tokstr
        +int intvalue
    }
```

The token type is an enumerated value (T_EOF, T_ASSIGN, T_INT, etc.) defined in `defs.h`.

Sources: [62_Cleanup/defs.h:26-56](), [59_WDIW_pt1/defs.h:26-56]()

### Abstract Syntax Tree

The AST represents the syntactic structure of the program:

```mermaid
classDiagram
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
        +int linenum
    }
```

Each AST node has an operation code (A_ASSIGN, A_ADD, etc.), a type, and up to three child nodes.

Sources: [62_Cleanup/defs.h:130-143](), [59_WDIW_pt1/defs.h:130-143]()

### Symbol Table

The symbol table stores information about identifiers:

```mermaid
classDiagram
    class symtable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +int* initlist
        +struct symtable* next
        +struct symtable* member
    }
```

The symbol table tracks variables, functions, parameters, types, and other named entities.

Sources: [62_Cleanup/defs.h:110-127](), [59_WDIW_pt1/defs.h:110-127]()

## Memory Model and Stack Frames

The compiler implements a standard C memory model with distinct memory regions:

```mermaid
flowchart TD
    subgraph "Memory Layout"
        direction TB
        Text["Text Section<br>(Code)"]
        Data["Data Section<br>(Global Variables)"]
        Stack["Stack<br>(Local Variables & Function Parameters)"]
        
        subgraph "Stack Frame Structure"
            direction TB
            ReturnAddr["Return Address"]
            SavedFP["Saved Frame Pointer"]
            Parameters["Function Parameters<br>(beyond first 6)"]
            LocalVars["Local Variables"]
            SpilledRegs["Spilled Registers"]
        end
    end
```

The x86-64 implementation uses:
- First 6 parameters passed in registers (RDI, RSI, RDX, RCX, R8, R9)
- Additional parameters passed on the stack
- Stack frame aligned to 16-byte boundary
- RBP as the frame pointer

Sources: [62_Cleanup/cgn.c:118-294](), [22_Design_Locals/Readme.md:84-86]()

## Function Call Mechanism

The compiler implements the x86-64 calling convention:

```mermaid
sequenceDiagram
    participant Caller
    participant Callee
    
    Note over Caller: Prepare arguments
    Caller->>Caller: Place first 6 args in registers
    Caller->>Caller: Push remaining args on stack
    Caller->>Callee: call function
    
    Note over Callee: Function prologue
    Callee->>Callee: push rbp
    Callee->>Callee: mov rbp, rsp
    Callee->>Callee: Adjust rsp for local variables
    
    Note over Callee: Function body executes
    
    Note over Callee: Function epilogue
    Callee->>Callee: Restore rsp
    Callee->>Callee: pop rbp
    Callee->>Caller: ret
    
    Note over Caller: Handle return value in rax
```

Sources: [62_Cleanup/cgn.c:252-302](), [62_Cleanup/cgn.c:552-573]()

## Register Allocation

The compiler uses a simple register allocation strategy:

1. A fixed set of registers is available for general use
2. Registers are allocated on demand during code generation
3. When all registers are in use, registers are "spilled" to the stack
4. Prior to function calls, registers are saved

```mermaid
flowchart TD
    subgraph "Register Allocation"
        Request["Request Register"] --> Available{"Free Register<br>Available?"}
        Available -->|"Yes"| Allocate["Allocate Register"]
        Available -->|"No"| Spill["Spill Register to Stack"]
        Spill --> Allocate
        Allocate --> Return["Return Register Number"]
    end
```

Sources: [62_Cleanup/cgn.c:142-197](), [59_WDIW_pt1/cgn.c:135-186]()

## Variable Scopes and Storage

The compiler supports various variable scopes and storage classes:

| Storage Class | Description | Memory Location |
|---------------|-------------|----------------|
| C_GLOBAL      | Globally visible symbol | Data section |
| C_LOCAL       | Locally visible symbol | Stack frame |
| C_PARAM       | Function parameter | Register/stack frame |
| C_EXTERN      | External global symbol | Defined externally |
| C_STATIC      | File-scope symbol | Data section |
| C_STRUCT      | Struct definition | Type information only |
| C_UNION       | Union definition | Type information only |
| C_MEMBER      | Struct/union member | Offset within struct/union |
| C_ENUMTYPE    | Enum type | Type information only |
| C_ENUMVAL     | Enum value | Constant value |
| C_TYPEDEF     | Type alias | Type information only |

Sources: [62_Cleanup/defs.h:94-107](), [59_WDIW_pt1/defs.h:94-107](), [30_Design_Composites/Readme.md:166-399]()

## Type System

The compiler implements a subset of C's type system:

```mermaid
flowchart TD
    subgraph "Type System"
        PrimitiveTypes["Primitive Types<br>P_VOID, P_CHAR, P_INT, P_LONG"]
        DerivedTypes["Derived Types<br>Pointers, Arrays"]
        CompositeTypes["Composite Types<br>P_STRUCT, P_UNION"]
        
        PrimitiveTypes --- DerivedTypes
        PrimitiveTypes --- CompositeTypes
        
        subgraph "Type Storage"
            TypeValue["Type Value (32 bits)"]
            TypeValue --> BaseType["Base Type<br>(high 28 bits)"]
            TypeValue --> PtrLevel["Pointer Level<br>(low 4 bits)"]
        end
    end
```

Types are represented as 32-bit integers where:
- The top 28 bits indicate the base type (P_VOID, P_CHAR, etc.)
- The bottom 4 bits indicate the level of indirection (0-15)

Sources: [62_Cleanup/defs.h:81-87](), [59_WDIW_pt1/defs.h:81-87]()

## Incremental Development Approach

The compiler was built incrementally, with each step adding new features:

```mermaid
graph LR
    subgraph "Major Development Stages"
        Scanner["01: Scanner"] --> Parser["02-03: Parser"]
        Parser --> CodeGen["04: Code Generation"]
        CodeGen --> Statements["05: Statements"]
        Statements --> Variables["06: Variables"]
        Variables --> ControlFlow["07-10: Control Flow"]
        ControlFlow --> Functions["11-13: Functions"]
        Functions --> Types["12, 15-19: Types & Pointers"]
        Types --> Composite["30-34: Composite Types"]
        Composite --> Preprocessor["35: Preprocessor"]
        Preprocessor --> SelfHost["60: Self-Hosting"]
    end
```

Sources: [Readme.md:13-77]()

## Error Handling

The compiler uses a simple fatal error approach - when it encounters an error, it reports the issue and exits. Key error functions include:

- `fatal()` - General fatal error
- `fatals()` - Fatal error with string parameter
- `fatald()` - Fatal error with integer parameter
- `fatalc()` - Fatal error with character parameter

Error messages include the source file and line number where the error was detected.

## Conclusion

The ACWJ compiler demonstrates a complete, if minimal, implementation of a C compiler. Its architecture follows traditional compiler design principles, with separate front-end, middle-end, and back-end components processing source code in distinct phases. While supporting only a subset of C, it is nonetheless capable of compiling itself, the ultimate test of compiler correctness and completeness.

---

# Page: Front-End: Scanner and Parser

# Front-End: Scanner and Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_Scanner/Readme.md](01_Scanner/Readme.md)
- [01_Scanner/scan.c](01_Scanner/scan.c)
- [02_Parser/Readme.md](02_Parser/Readme.md)
- [02_Parser/scan.c](02_Parser/scan.c)
- [03_Precedence/Readme.md](03_Precedence/Readme.md)
- [03_Precedence/expr2.c](03_Precedence/expr2.c)
- [03_Precedence/scan.c](03_Precedence/scan.c)
- [04_Assembly/scan.c](04_Assembly/scan.c)
- [05_Statements/scan.c](05_Statements/scan.c)
- [06_Variables/Readme.md](06_Variables/Readme.md)
- [06_Variables/scan.c](06_Variables/scan.c)
- [07_Comparisons/Readme.md](07_Comparisons/Readme.md)
- [07_Comparisons/scan.c](07_Comparisons/scan.c)
- [08_If_Statements/Readme.md](08_If_Statements/Readme.md)
- [08_If_Statements/scan.c](08_If_Statements/scan.c)
- [09_While_Loops/Readme.md](09_While_Loops/Readme.md)
- [09_While_Loops/scan.c](09_While_Loops/scan.c)
- [10_For_Loops/Readme.md](10_For_Loops/Readme.md)
- [10_For_Loops/scan.c](10_For_Loops/scan.c)
- [12_Types_pt1/Readme.md](12_Types_pt1/Readme.md)
- [12_Types_pt1/types.c](12_Types_pt1/types.c)
- [15_Pointers_pt1/Readme.md](15_Pointers_pt1/Readme.md)
- [16_Global_Vars/Readme.md](16_Global_Vars/Readme.md)
- [17_Scaling_Offsets/Readme.md](17_Scaling_Offsets/Readme.md)
- [18_Lvalues_Revisited/Readme.md](18_Lvalues_Revisited/Readme.md)
- [19_Arrays_pt1/Readme.md](19_Arrays_pt1/Readme.md)
- [20_Char_Str_Literals/Readme.md](20_Char_Str_Literals/Readme.md)
- [21_More_Operators/Readme.md](21_More_Operators/Readme.md)

</details>



This document describes the scanner and parser components that make up the front-end of the ACWJ compiler. The scanner (lexical analyzer) transforms source code text into tokens, while the parser analyzes these tokens according to the language grammar to build an Abstract Syntax Tree (AST) representation of the program.

## Purpose and Scope

The front-end components covered in this document are responsible for:

1. Reading individual characters from source files
2. Recognizing lexical elements (tokens) in the language
3. Parsing these tokens according to the language grammar 
4. Building an Abstract Syntax Tree (AST) that represents the program structure
5. Performing basic error detection for syntax errors

For information about the semantic analysis phase that follows the parsing, see [Middle-End: Semantic Analysis](#2.2). For details about code generation, see [Back-End: Code Generation](#2.3).

## Scanner Overview

The scanner reads the input source code character by character and groups these characters into logical units called tokens. These tokens represent the fundamental elements of the language such as keywords, identifiers, literals, and operators.

```mermaid
flowchart LR
    subgraph "Scanner Process"
        direction LR
        Source["Source Code"] --> Reader["Character Reader"]
        Reader --> Tokenizer["Token Recognizer"]
        Tokenizer --> TokenStream["Token Stream"]
    end
    
    subgraph "Key Functions"
        next["next()"] 
        putback["putback()"]
        skip["skip()"]
        scan["scan()"]
        scanint["scanint()"]
        scanident["scanident()"]
        keyword["keyword()"]
    end
    
    Reader --- next
    Reader --- putback
    Reader --- skip
    Tokenizer --- scan
    Tokenizer --- scanint
    Tokenizer --- scanident
    Tokenizer --- keyword
    
    TokenStream --> Parser["Parser"]
```

Sources: [01_Scanner/Readme.md:35-69, 133-228](). [01_Scanner/scan.c:17-49]()

### Token Structure

Tokens in the ACWJ compiler are represented by a simple structure that holds the token type and, for integer literals, their value.

```c
struct token {
  int token;        // Token type
  int intvalue;     // For T_INTLIT, the integer value
};
```

For identifiers and string literals, the actual text is stored in a global buffer named `Text` rather than in the token structure itself.

As the language evolved, tokens were expanded to include:
- Mathematical operators (+, -, *, /)
- Comparison operators (==, !=, <, >, <=, >=)
- Keywords (if, else, while, for, int, char, etc.)
- Punctuation (semicolons, brackets, parentheses, etc.)
- Identifiers (variable and function names)
- Literals (integers, characters, strings)

Sources: [01_Scanner/Readme.md:13-21, 23-29](). [07_Comparisons/Readme.md:12-26]()

### Scanner Implementation

The scanner implementation is centered around the `scan()` function which returns the next token from the input stream. It's supported by several helper functions:

| Function | Purpose |
|----------|---------|
| `next()` | Retrieves the next character from the input file |
| `putback()` | Returns a character to the input stream if we've read too far |
| `skip()` | Skips whitespace characters |
| `scanint()` | Scans and converts integer literal values |
| `scanident()` | Scans identifier names |
| `keyword()` | Checks if an identifier is a reserved keyword |
| `scanch()` | Scans character literals |
| `scanstr()` | Scans string literals |

The scanner is incremental—it was initially designed to handle basic tokens and was expanded as new language features were added.

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Scanner as "scan()"
    participant CharReader as "Character Reader"
    
    Parser->>Scanner: Request next token
    Scanner->>CharReader: next()
    CharReader-->>Scanner: Return character
    
    alt Character is whitespace
        Scanner->>CharReader: skip() - read until non-whitespace
        CharReader-->>Scanner: Return character
    end
    
    alt Character is digit
        Scanner->>CharReader: scanint() - read digits
        CharReader-->>Scanner: Return characters
        Scanner->>Scanner: Convert to integer value
    else Character is alpha or underscore
        Scanner->>CharReader: scanident() - read identifier
        CharReader-->>Scanner: Return characters
        Scanner->>Scanner: keyword() - check if keyword
    else Character is operator or punctuation 
        Scanner->>Scanner: Identify token type
    end
    
    Scanner-->>Parser: Return token
```

Sources: [01_Scanner/scan.c:67-109](). [10_For_Loops/scan.c:122-221]()

## Parser Overview

The parser analyzes the sequence of tokens provided by the scanner according to the language grammar to build an Abstract Syntax Tree (AST). The AST represents the program's structure in a hierarchical form that's easier to analyze and transform in later stages of compilation.

```mermaid
flowchart TD
    subgraph "Parser"
        TokenStream["Token Stream"] --> ExprParser["Expression Parser"]
        TokenStream --> StmtParser["Statement Parser"]
        TokenStream --> DeclParser["Declaration Parser"]
        
        ExprParser --> ASTBuilder["AST Builder"]
        StmtParser --> ASTBuilder
        DeclParser --> ASTBuilder
        
        ASTBuilder --> AST["Abstract Syntax Tree"]
    end
    
    subgraph "Expression Parsing"
        primary["primary()"]
        postfix["postfix()"]
        prefix["prefix()"]
        binexpr["binexpr()"]
    end
    
    subgraph "Statement Parsing"
        compound_statement["compound_statement()"]
        if_statement["if_statement()"]
        while_statement["while_statement()"]
        for_statement["for_statement()"]
    end
    
    subgraph "Declaration Parsing"
        var_declaration["var_declaration()"]
        function_declaration["function_declaration()"]
    end
    
    ExprParser --- primary
    ExprParser --- postfix
    ExprParser --- prefix
    ExprParser --- binexpr
    
    StmtParser --- compound_statement
    StmtParser --- if_statement
    StmtParser --- while_statement
    StmtParser --- for_statement
    
    DeclParser --- var_declaration
    DeclParser --- function_declaration
```

Sources: [02_Parser/Readme.md:59-127](). [03_Precedence/Readme.md:283-322]()

### Abstract Syntax Tree (AST) Structure

The AST represents the structure of the program in a tree form. Each node in the tree represents a construct in the source code.

```c
struct ASTnode {
  int op;                       // Operation to be performed
  int type;                     // Type of any expression this tree generates
  int rvalue;                   // True if the node is an rvalue
  struct ASTnode *left;         // Left child
  struct ASTnode *mid;          // Mid child (for IF/ELSE)
  struct ASTnode *right;        // Right child
  union {
    int intvalue;               // For A_INTLIT
    int id;                     // For A_IDENT
  } v;
};
```

The `op` field indicates what kind of node it is (e.g., addition, multiplication, variable declaration). The `type` field stores the data type of the expression. The `left`, `mid`, and `right` fields point to child nodes, and the `v` union stores additional data specific to certain node types.

Sources: [18_Lvalues_Revisited/Readme.md:87-95]()

### Parsing Expressions

Expression parsing is a core component of the parser. The ACWJ compiler uses a combination of recursive descent and operator precedence parsing for expressions.

#### Recursive Descent Parsing

Recursive descent parsing is a top-down parsing technique that constructs the parse tree by recursively processing the grammar rules. The ACWJ compiler uses this approach for most of its parsing.

```mermaid
flowchart TD
    compound["compound_statement()"] --> statement["statement()"]
    statement --> if_statement["if_statement()"]
    statement --> while_statement["while_statement()"]
    statement --> for_statement["for_statement()"]
    statement --> expression["binexpr()"]
    
    if_statement --> expression
    if_statement --> compound
    while_statement --> expression
    while_statement --> compound
    for_statement --> statement
    for_statement --> expression
    for_statement --> statement
    for_statement --> compound
```

Sources: [08_If_Statements/Readme.md:303-350](). [09_While_Loops/Readme.md:47-67](). [10_For_Loops/Readme.md:129-185]()

#### Operator Precedence Parsing

For handling expressions with varying operator precedence (e.g., multiplication having higher precedence than addition), the compiler uses a Pratt parsing approach, which is an efficient method for parsing expressions with operator precedence.

```mermaid
flowchart LR
    subgraph "Expression Parsing Hierarchy"
        direction TB
        binexpr["binexpr() - All binary operators"] --> prefix["prefix() - Unary operators"]
        prefix --> postfix["postfix() - Array access, function calls"]
        postfix --> primary["primary() - Literals, identifiers, parenthesized expressions"]
    end
    
    subgraph "Operator Precedence"
        direction TB
        Assign["= (Assignment): 10"] --> 
        AddSub["+ - (Addition, Subtraction): 20"] -->
        MulDiv["* / (Multiplication, Division): 30"] -->
        Compare["== != (Equality): 40"] -->
        Relation["< > <= >= (Relational): 50"]
    end
```

The key function `binexpr()` takes a "precedence level" parameter and only processes operators with higher precedence than this level. When it encounters an operator of higher precedence, it recursively calls itself with the new precedence level, ensuring operators are processed in the correct order.

Sources: [03_Precedence/Readme.md:239-322](). [03_Precedence/expr2.c:47-119]()

### Special Language Features Parsing

As the language evolved, the parser was enhanced to handle more complex constructs.

#### Pointer and Address Operations

The parser handles pointer dereferencing (`*`) and address-of operations (`&`) in the `prefix()` function which processes unary operators that appear before an expression.

```c
// Simplified example of prefix() function
struct ASTnode *prefix(void) {
  switch (Token.token) {
    case T_AMPER:  // &
      // Get address of an identifier
    case T_STAR:   // *
      // Dereference a pointer
    default:
      // Proceed with normal expression parsing
  }
}
```

Sources: [15_Pointers_pt1/Readme.md:186-225]()

#### Array Access

Array access is handled in the `postfix()` function, which is called when an identifier is followed by an opening square bracket. The parser then evaluates the index expression between the brackets.

```c
// Simplified array access parsing
static struct ASTnode *array_access(void) {
  // Get the identifier (array name)
  // Parse the index expression in brackets
  // Scale the index by the size of the element type
  // Create an AST node representing array access
}
```

Sources: [19_Arrays_pt1/Readme.md:306-347]()

### Lvalues and Rvalues

The parser distinguishes between lvalues (expressions that can appear on the left side of an assignment) and rvalues (expressions that can only appear on the right side). This distinction is crucial for correct code generation.

```mermaid
flowchart TD
    subgraph "Expression Categories"
        direction LR
        
        subgraph "Lvalues (Assignable)"
            Var["Variables: a"]
            ArrElem["Array Elements: arr[i]"]
            PtrDeref["Pointer Dereferences: *ptr"]
        end
        
        subgraph "Rvalues (Non-Assignable)"
            Literal["Literals: 42, 'a', \"hello\""]
            BinOp["Binary Operations: a + b"]
            FuncCall["Function Calls: foo()"]
        end
    end
    
    Assignment["Assignment: lvalue = rvalue"]
    Lvalues -->|"Can be used as"| Assignment
    Rvalues -->|"Can be used as"| Assignment
    Lvalues -->|"Converted to"| Rvalues
```

The parser marks each AST node with an `rvalue` flag to indicate whether it represents an rvalue or an lvalue. This information is used during code generation to determine whether to generate code to load a value or to compute an address.

Sources: [18_Lvalues_Revisited/Readme.md:26-70, 87-119]()

## Type System in the Parser

The parser also implements basic type checking during the parsing phase. It tracks the types of expressions and ensures operations are performed on compatible types.

### Type Compatibility and Conversion

When operations are performed on expressions of different types, the parser determines if the types are compatible and, if necessary, inserts operations to convert one type to match the other.

```mermaid
flowchart LR
    subgraph "Type Compatibility and Conversion"
        direction TB
        
        expr1["Expression 1 (Type A)"] --> TypeCheck["Type Compatibility Check"]
        expr2["Expression 2 (Type B)"] --> TypeCheck
        
        TypeCheck -->|"Types compatible"| Op["Operation"]
        TypeCheck -->|"Needs widening"| Widen["Insert Widening Operation"]
        TypeCheck -->|"Needs scaling"| Scale["Insert Scaling Operation"]
        TypeCheck -->|"Incompatible types"| Error["Error"]
        
        Widen --> Op
        Scale --> Op
    end
```

For example, when adding a pointer and an integer, the integer is scaled by the size of the type pointed to.

Sources: [12_Types_pt1/Readme.md:222-246](). [17_Scaling_Offsets/Readme.md:71-100]()

## Evolution of the Scanner and Parser

The scanner and parser evolved significantly throughout the development of the compiler:

1. **Initial Version**: Simple scanner for integers and basic operators, with a recursive descent parser for expressions
2. **Operator Precedence**: Added Pratt parsing for handling operator precedence
3. **Statements**: Added support for print statements, variable declarations, and assignments
4. **Control Flow**: Added if statements, while loops, and for loops
5. **Functions**: Added function declarations and calls
6. **Types**: Added support for types including int, char, and pointers
7. **Arrays**: Added array declarations and access
8. **Strings**: Added string literals
9. **Advanced Operators**: Added compound operators, pre/post increment/decrement, etc.

Each stage involved enhancing both the scanner to recognize new tokens and the parser to understand new language constructs.

Sources: [21_More_Operators/Readme.md:24-48, 98-186]()

## Scanner and Parser In the Compilation Pipeline

The scanner and parser form the front-end of the compiler pipeline, transforming source code into an AST that can be processed by later stages.

```mermaid
flowchart LR
    subgraph "Compiler Pipeline"
        direction LR
        Source["Source Code"] --> Scanner["Scanner (scan.c)"]
        Scanner --> Parser["Parser (expr.c, stmt.c, decl.c)"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> SemanticAnalysis["Semantic Analysis"]
        SemanticAnalysis --> CodeGen["Code Generation"]
    end
    
    subgraph "Scanner Process"
        ReadChar["Read Character\nnext()"]
        RecognizeToken["Recognize Token\nscan()"]
        ReturnToken["Return Token"]
    end
    
    subgraph "Parser Process"
        ParseExpr["Parse Expression\nbinexpr()"]
        ParseStmt["Parse Statement\nstatement()"]
        ParseDecl["Parse Declaration\ndeclaration()"]
        BuildAST["Build AST\nmkastnode()"]
    end
    
    Scanner -.-> ReadChar
    ReadChar --> RecognizeToken
    RecognizeToken --> ReturnToken
    
    Parser -.-> ParseExpr
    Parser -.-> ParseStmt
    Parser -.-> ParseDecl
    ParseExpr --> BuildAST
    ParseStmt --> BuildAST
    ParseDecl --> BuildAST
```

Sources: Overall architecture from the high-level mermaid diagrams provided in the context.

## Conclusion

The scanner and parser are foundational components of the ACWJ compiler. The scanner transforms source code into tokens, while the parser transforms these tokens into an AST according to the language grammar. The design is incremental, starting with basic functionality and gradually adding support for more complex language features.

The key strengths of this implementation include:
- Clear separation between scanning and parsing
- Flexible and extensible design that evolved with the language
- Efficient operator precedence handling with Pratt parsing
- Type checking during parsing
- Distinguished handling of lvalues and rvalues

These components provide the foundation upon which the rest of the compiler is built, transforming human-readable source code into a structure that can be easily analyzed and translated into machine code.

---

# Page: Middle-End: Semantic Analysis

# Middle-End: Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15_Pointers_pt1/Readme.md](15_Pointers_pt1/Readme.md)
- [16_Global_Vars/Readme.md](16_Global_Vars/Readme.md)
- [17_Scaling_Offsets/Readme.md](17_Scaling_Offsets/Readme.md)
- [18_Lvalues_Revisited/Readme.md](18_Lvalues_Revisited/Readme.md)
- [19_Arrays_pt1/Readme.md](19_Arrays_pt1/Readme.md)
- [20_Char_Str_Literals/Readme.md](20_Char_Str_Literals/Readme.md)
- [21_More_Operators/Readme.md](21_More_Operators/Readme.md)
- [37_Switch/Readme.md](37_Switch/Readme.md)
- [41_Local_Var_Init/Readme.md](41_Local_Var_Init/Readme.md)
- [42_Casting/Readme.md](42_Casting/Readme.md)
- [46_Void_Functions/Readme.md](46_Void_Functions/Readme.md)
- [48_Static/Readme.md](48_Static/Readme.md)
- [50_Mop_up_pt1/Readme.md](50_Mop_up_pt1/Readme.md)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/Readme.md](51_Arrays_pt2/Readme.md)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [52_Pointers_pt2/Readme.md](52_Pointers_pt2/Readme.md)
- [54_Reg_Spills/Readme.md](54_Reg_Spills/Readme.md)
- [58_Ptr_Increments/Readme.md](58_Ptr_Increments/Readme.md)
- [58_Ptr_Increments/gen.c](58_Ptr_Increments/gen.c)

</details>



This page details the middle-end semantic analysis component of the ACWJ compiler, which is responsible for type checking, type conversion, and ensuring the semantic correctness of the program. While the front-end parser (see [Front-End: Scanner and Parser](#2.1)) validates syntax, the semantic analyzer ensures the code makes logical sense according to C language rules.

## Overview

Semantic analysis in ACWJ performs several crucial functions:

1. Type checking - verifying operations are performed on compatible types
2. Type conversion - automatically transforming types when needed (widening/casting)
3. Pointer arithmetic validation - ensuring pointer operations are semantically correct
4. Lvalue/rvalue distinction - tracking which expressions can be assigned to

```mermaid
flowchart TD
    subgraph "Semantic Analysis Process"
        direction LR
        AST[Abstract Syntax Tree] --> TypeCheck["Type Checking\nmodify_type()"]
        TypeCheck --> Conversion["Type Conversion\nA_WIDEN, A_CAST, A_SCALE"]
        Conversion --> LRValue["Lvalue/Rvalue\nMarking"]
        LRValue --> ValidatedAST["Validated AST"]
    end
```

Sources: [51_Arrays_pt2/defs.h:65-76](). [15_Pointers_pt1/Readme.md:58-90](). [17_Scaling_Offsets/Readme.md:74-83]().

## Type System

The type system is foundational to semantic analysis. The compiler encodes types using a numeric system where the base type and pointer indirection level are encoded in a single integer.

```mermaid
classDiagram
    class PrimitiveTypes {
        P_NONE = 0
        P_VOID = 16
        P_CHAR = 32
        P_INT = 48
        P_LONG = 64
        P_STRUCT = 80
        P_UNION = 96
    }
    
    class TypeRepresentation {
        "Base type (multiple of 16)"
        "Bottom 4 bits = indirection level"
        "e.g., int** = P_INT + 2"
    }
    
    PrimitiveTypes --> TypeRepresentation
    
    class TypeFunctions {
        pointer_to(type)
        value_at(type)
        inttype(type)
        ptrtype(type)
    }
    
    TypeRepresentation --> TypeFunctions
```

Sources: [51_Arrays_pt2/defs.h:79-84](). [15_Pointers_pt1/Readme.md:42-47]().

### Type Representation

Types are represented as integers, with the base type encoded as a multiple of 16, and the bottom 4 bits representing the level of pointer indirection. For example:

- `int` is represented as `P_INT` (48)
- `int*` is represented as `P_INT + 1` (49)
- `int**` is represented as `P_INT + 2` (50)

This encoding allows for efficient type checking and pointer operations.

Sources: [51_Arrays_pt2/defs.h:79-84]().

### Type Utility Functions

Several helper functions manipulate and check types:

| Function | Purpose |
|----------|---------|
| `pointer_to(type)` | Returns the type that is a pointer to the given type |
| `value_at(type)` | Returns the type that a pointer type points to |
| `inttype(type)` | Checks if a type is an integer type |
| `ptrtype(type)` | Checks if a type is a pointer type |

Sources: [15_Pointers_pt1/Readme.md:58-90]().

## Type Checking and Conversion

The `modify_type()` function is the cornerstone of semantic analysis. It examines an AST node against a required type and either:

1. Returns the original node if types are compatible
2. Creates a modified AST node with appropriate type conversion 
3. Returns NULL if the types are incompatible

```mermaid
flowchart TD
    Start[AST Node + Required Type] --> Compatible{"Types\nCompatible?"}
    Compatible -->|Yes| NoChange["Return Original Node"]
    Compatible -->|No| ConversionPossible{"Conversion\nPossible?"}
    ConversionPossible -->|Yes| Conversion["Add Conversion Node\n(A_WIDEN, A_SCALE, A_CAST)"]
    ConversionPossible -->|No| Error["Return NULL\n(Error)"]
    Conversion --> ReturnModified["Return Modified Node"]
```

Sources: [17_Scaling_Offsets/Readme.md:98-103]().

### Widening

When a smaller integer type must be converted to a larger type (e.g., `char` to `int`), the compiler inserts an `A_WIDEN` node into the AST. This ensures that the value is properly expanded to fill the larger type.

### Scaling Pointer Offsets

Pointer arithmetic requires special handling. When adding an integer to a pointer, the integer must be scaled by the size of the pointed-to type. For example, `ptr + 1` needs to advance the pointer by one complete element, not just one byte.

```c
int *ptr;
ptr + 3;  // Must advance by 3*sizeof(int) bytes, not just 3 bytes
```

The compiler handles this by inserting an `A_SCALE` AST node for pointer arithmetic operations.

Sources: [17_Scaling_Offsets/Readme.md:104-151](), [19_Arrays_pt1/Readme.md:318-348]().

## Lvalues and Rvalues

A fundamental concept in C is the distinction between lvalues (expressions that can appear on the left side of an assignment) and rvalues (expressions that can only appear on the right side).

```mermaid
flowchart TD
    subgraph "Lvalue vs Rvalue"
        direction LR
        Lvalue["Lvalues:\n- Variables\n- Dereferenced pointers\n- Array elements"] 
        Rvalue["Rvalues:\n- Constants\n- Expressions\n- Function calls"]
        
        Lvalue -->|"Can be used as"| Rvalue
        Lvalue -->|"Can be assigned to"| Assignment["a = expression"]
        Rvalue -->|"Cannot be assigned to"| InvalidAssignment["ERROR: expression = a"]
    end
```

Sources: [18_Lvalues_Revisited/Readme.md:26-44]().

### Implementation

The AST node structure includes an `rvalue` field that indicates whether the node represents an rvalue:

```
struct ASTnode {
  int op;                     // Operation to be performed
  int type;                   // Type of expression
  int rvalue;                 // True if node is an rvalue
  struct ASTnode *left;       // Left, middle and right child trees
  struct ASTnode *mid;
  struct ASTnode *right;
  ...
};
```

During parsing, nodes are assumed to be lvalues by default. As the parser encounters operations that create rvalues, it sets the `rvalue` field appropriately. This information is used during code generation to ensure proper behavior for assignments.

Sources: [18_Lvalues_Revisited/Readme.md:87-118]().

## Type Checking in Binary Operations

Binary operations (like `+`, `-`, `*`, etc.) require compatible operand types. The `modify_type()` function is used to ensure this compatibility.

```mermaid
flowchart TD
    subgraph "Binary Operation Type Checking"
        LeftOp[Left Operand] --> CheckLeft["Check/Modify\nLeft Type"]
        RightOp[Right Operand] --> CheckRight["Check/Modify\nRight Type"]
        
        CheckLeft --> Compatible{"Types\nCompatible?"}
        CheckRight --> Compatible
        
        Compatible -->|Yes| Operation["Perform\nOperation"]
        Compatible -->|No| Error["Type Error"]
        
        subgraph "Special Cases"
            PointerArith["Pointer + Integer\n(Scaling Required)"]
            IntegerComp["Integer Comparisons\n(Widening May Be Required)"]
        end
    end
```

Sources: [21_More_Operators/Readme.md:248-270]().

### Special Cases in Binary Operations

- **Pointer Arithmetic**: When adding/subtracting an integer to/from a pointer, the integer must be scaled by the size of the type pointed to by the pointer.
- **Mixed Integer Types**: When performing operations between different integer types, the smaller type is widened to match the larger type.
- **Pointer Comparisons**: Pointers can be compared with other pointers of the same type or with NULL.

Sources: [17_Scaling_Offsets/Readme.md:54-64](), [58_Ptr_Increments/Readme.md:8-33]().

## Integration with the Compiler Pipeline

The semantic analysis performed by `modify_type()` and related functions is integrated throughout the compiler pipeline, particularly during expression parsing and assignment handling.

```mermaid
flowchart LR
    subgraph "Compiler Pipeline"
        Parser["Parser\n(expr.c, stmt.c)"] --> SemanticAnalysis["Semantic Analysis\n(types.c)"]
        SemanticAnalysis --> CodeGeneration["Code Generation\n(gen.c, cg.c)"]
    end
    
    subgraph "Key Functions"
        direction TB
        Parser --> Primary["primary()"]
        Parser --> BinExpr["binexpr()"]
        Parser --> Prefix["prefix()"]
        
        Primary --> TypeCheck["modify_type()"]
        BinExpr --> TypeCheck
        Prefix --> TypeCheck
        
        TypeCheck --> Scale["Apply A_SCALE\nif needed"]
        TypeCheck --> Widen["Apply A_WIDEN\nif needed"]
        TypeCheck --> Cast["Apply A_CAST\nif needed"]
    end
```

Sources: [18_Lvalues_Revisited/Readme.md:366-419](), [19_Arrays_pt1/Readme.md:318-348]().

## Switch Statement Type Checking

In a switch statement, the compiler must ensure that:
1. The switch expression is of integer type
2. Each case value is an integer constant
3. No duplicate case values exist

These checks are performed during parsing of the switch statement, and appropriate errors are generated if the conditions are not met.

Sources: [37_Switch/Readme.md:16-29]().

## Casting

Type casting allows explicit conversion between types. The compiler supports casts with syntax like `(int)x` or `(char *)ptr`. 

The parser recognizes a cast when it sees a type name in parentheses followed by an expression. It creates an `A_CAST` AST node to represent the cast operation.

Sources: [42_Casting/Readme.md:23-26](), [42_Casting/Readme.md:40-52]().

## Handling Pointer Increments and Decrements

A special case in semantic analysis is handling increment and decrement operations on pointers. When incrementing a pointer, the address must be incremented by the size of the pointed-to type, not just by 1.

```c
int *ptr;
ptr++;  // Must advance by sizeof(int) bytes
```

This is implemented in `cgloadvar()` in `cg.c`, which calculates the appropriate offset when incrementing or decrementing pointers.

Sources: [58_Ptr_Increments/Readme.md:8-33](), [58_Ptr_Increments/Readme.md:78-96]().

## Conclusion

The semantic analysis phase of the ACWJ compiler ensures that programs are not only syntactically correct but also semantically meaningful. It handles type checking, type conversions, pointer arithmetic, and lvalue/rvalue distinctions, producing a validated AST that can be used by the code generator to produce correct assembly code.

The central function in semantic analysis is `modify_type()`, which handles type compatibility checking and type conversions. This function is used throughout the compiler to ensure type correctness and to insert appropriate conversion nodes (widening, scaling, casting) as needed.

Together with the symbol table (see [Symbol Table](#3.2)), the semantic analysis phase ensures that the generated code respects the type rules of the C language, preventing many potential runtime errors.

---

# Page: Back-End: Code Generation

# Back-End: Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00_Introduction/Readme.md](00_Introduction/Readme.md)
- [04_Assembly/Readme.md](04_Assembly/Readme.md)
- [05_Statements/Readme.md](05_Statements/Readme.md)
- [11_Functions_pt1/Readme.md](11_Functions_pt1/Readme.md)
- [13_Functions_pt2/Readme.md](13_Functions_pt2/Readme.md)
- [37_Switch/cgn.c](37_Switch/cgn.c)
- [38_Dangling_Else/cgn.c](38_Dangling_Else/cgn.c)
- [39_Var_Initialisation_pt1/cgn.c](39_Var_Initialisation_pt1/cgn.c)
- [40_Var_Initialisation_pt2/Makefile](40_Var_Initialisation_pt2/Makefile)
- [40_Var_Initialisation_pt2/cgn.c](40_Var_Initialisation_pt2/cgn.c)
- [40_Var_Initialisation_pt2/defs.h](40_Var_Initialisation_pt2/defs.h)
- [40_Var_Initialisation_pt2/tests/runtestsn](40_Var_Initialisation_pt2/tests/runtestsn)
- [57_Mop_up_pt3/Makefile](57_Mop_up_pt3/Makefile)
- [57_Mop_up_pt3/cgn.c](57_Mop_up_pt3/cgn.c)
- [57_Mop_up_pt3/defs.h](57_Mop_up_pt3/defs.h)
- [57_Mop_up_pt3/tests/nasmext.inc](57_Mop_up_pt3/tests/nasmext.inc)
- [57_Mop_up_pt3/tests/runtestsn](57_Mop_up_pt3/tests/runtestsn)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)

</details>



This document explains the back-end code generation system in the ACWJ compiler, which transforms the Abstract Syntax Tree (AST) into assembly code for the target architecture. The current implementation primarily targets x86-64 architecture, with the ability to support other architectures. For information about the front-end scanner and parser, see [Front-End: Scanner and Parser](#2.1).

## Code Generation Architecture

The code generation system is designed with a modular architecture that separates the generic AST traversal from the target-specific code generation. This design allows the compiler to potentially support multiple target architectures by swapping out the target-specific code generator.

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> genAST["genAST()\nGeneric AST Traversal"]
    genAST --> Arithmetic["Arithmetic Operations\ncgadd(), cgsub(), cgmul(), etc."]
    genAST --> Variables["Variable Operations\ncgloadvar(), cgstorglob(), etc."]
    genAST --> Control["Control Flow\ncgcompare_and_jump(), etc."]
    genAST --> Function["Function Operations\ncgcall(), cgreturn(), etc."]
    
    Arithmetic --> Target["Target-Specific\nAssembly Code (x86-64)"]
    Variables --> Target
    Control --> Target
    Function --> Target
    
    Target --> Output["Assembly Output"]
```

Sources: [62_Cleanup/cgn.c], [57_Mop_up_pt3/cgn.c]

## Register Allocation

The compiler uses a straightforward register allocation strategy, maintaining a list of available registers and allocating them as needed. When all registers are in use, a register spilling mechanism pushes register contents to the stack.

```mermaid
flowchart LR
    Request["Request Register"] --> Available{"Available\nRegisters?"}
    Available -->|"Yes"| Allocate["Allocate Register\nfreereg[r] = 0"]
    Available -->|"No"| Spill["Spill Register\npushreg(r)"]
    Spill --> Return["Return Register Number"]
    Allocate --> Return
    
    Free["Free Register\ncgfreereg()"] --> InUse{"Was\nSpilled?"}
    InUse -->|"Yes"| Unspill["Unspill Register\npopreg(r)"]
    InUse -->|"No"| Mark["Mark Available\nfreereg[r] = 1"]
```

The register allocation system uses three register lists:
- 64-bit registers (`r10`, `r11`, `r12`, `r13`, etc.)
- 32-bit registers (`r10d`, `r11d`, `r12d`, `r13d`, etc.)
- 8-bit registers (`r10b`, `r11b`, `r12b`, `r13b`, etc.)

The appropriate register size is selected based on the data type being processed.

Sources: [62_Cleanup/cgn.c:143-197], [57_Mop_up_pt3/cgn.c:100-179]

## Memory Management

The compiler manages memory at several levels:

### Global Variables and Constants

Global variables and string literals are stored in the data segment of the assembly output. The compiler generates appropriate declarations and initializations based on the variable type and size.

### Local Variables and Stack Frame

Local variables are allocated on the stack. The compiler calculates offsets from the base pointer (`rbp`) for each local variable, ensuring proper alignment based on the variable's type.

```mermaid
flowchart TD
    subgraph "Stack Frame Layout"
        direction TB
        SavedRBP["Saved RBP"] -->|"rbp+0"| Parameters["Function Parameters\n(>6th parameter)"]
        Parameters -->|"rbp+16+"| ReturnAddr["Return Address"]
        SavedRBP -->|"rbp-8-"| Locals["Local Variables"]
        Locals --> StackBottom["Stack Bottom\n(aligned to 16 bytes)"]
    end
```

The compiler manages the stack frame through:
- `newlocaloffset()` - Allocates space for local variables
- `cgalign()` - Ensures proper memory alignment for different data types
- `cgfuncpreamble()` - Sets up the stack frame at function start
- `cgfuncpostamble()` - Cleans up the stack frame at function end

Sources: [62_Cleanup/cgn.c:73-131], [57_Mop_up_pt3/cgn.c:73-84]

## Assembly Code Generation

The compiler generates assembly code for various operations by translating AST node operations into equivalent assembly instructions.

### Basic Operations

| Operation | AST Node | Assembly (x86-64) | Function |
|-----------|----------|-------------------|----------|
| Addition | A_ADD | `add reg1, reg2` | `cgadd()` |
| Subtraction | A_SUBTRACT | `sub reg1, reg2` | `cgsub()` |
| Multiplication | A_MULTIPLY | `imul reg1, reg2` | `cgmul()` |
| Division | A_DIVIDE | `idiv reg` | `cgdivmod()` |
| Bitwise AND | A_AND | `and reg1, reg2` | `cgand()` |
| Bitwise OR | A_OR | `or reg1, reg2` | `cgor()` |
| Bitwise XOR | A_XOR | `xor reg1, reg2` | `cgxor()` |
| Shift Left | A_LSHIFT | `shl reg, cl` | `cgshl()` |
| Shift Right | A_RSHIFT | `shr reg, cl` | `cgshr()` |
| Comparison | A_EQ, A_NE, etc. | `cmp` + `setX` | `cgcompare_and_set()` |
| Negation | A_NEGATE | `neg reg` | `cgnegate()` |
| Logical NOT | A_LOGNOT | `test`, `sete`, `movzx` | `cglognot()` |

### Variable Access

The compiler generates different code for accessing variables based on their scope (global or local) and type:

- Global variables are accessed via their names: `[variable_name]`
- Local variables are accessed via offsets from `rbp`: `[rbp+offset]`
- The proper register size (8-bit, 32-bit, or 64-bit) is used based on the variable's type

Sources: [62_Cleanup/cgn.c:320-417], [57_Mop_up_pt3/cgn.c:275-425]

## Function Handling

The compiler manages function declarations, calls, and returns through specialized code generation.

### Function Declaration

When a function is declared, the compiler:
1. Outputs the function label and global declaration
2. Generates the function preamble (saving `rbp`, setting up stack frame)
3. Allocates space for parameters and local variables
4. Emits the function body code
5. Generates the function postamble (restoring `rbp`, return)

```mermaid
flowchart TD
    FuncDecl["Function Declaration"] --> Preamble["Function Preamble\ncgfuncpreamble()"]
    Preamble --> ParamSetup["Parameter Setup\n(Copy to stack)"]
    ParamSetup --> LocalSetup["Local Variable Setup"]
    LocalSetup --> StackAlign["Stack Alignment\n(16-byte boundary)"]
    StackAlign --> Body["Function Body\n(Statement Code Generation)"]
    Body --> Postamble["Function Postamble\ncgfuncpostamble()"]
    Postamble --> CleanStack["Stack Cleanup"]
    CleanStack --> Return["Return\n(ret instruction)"]
```

### Function Calls

Function calls involve:
1. Evaluating and preparing arguments
2. Copying arguments to the appropriate registers (first 6 args) or pushing them onto the stack (remaining args)
3. Generating the `call` instruction
4. Managing the return value in `rax`

Sources: [62_Cleanup/cgn.c:549-573], [57_Mop_up_pt3/cgn.c:440-454]

## Target-Specific Assembly Output

The back-end emits assembly code specific to the target architecture. For x86-64, this includes:

### Segments and Sections

- Text segment: Contains executable code
- Data segment: Contains global variables and constants

```mermaid
flowchart TD
    subgraph "Assembly Output Structure"
        direction TB
        Preamble["Preamble\ncgpreamble()"] --> TextSeg["Text Segment\nsection .text"]
        TextSeg --> Functions["Function Definitions"]
        Functions --> DataSeg["Data Segment\nsection .data"]
        DataSeg --> Globals["Global Variables"]
        Globals --> Strings["String Literals"]
        Strings --> Postamble["Postamble\ncgpostamble()"]
    end
```

### Data Type Handling

The compiler generates appropriate assembly directives based on data types:
- `db` for char (1 byte)
- `dd` for int (4 bytes)
- `dq` for long/pointers (8 bytes)

The `cgprimsize()` function determines the size in bytes for each primitive type, which influences the assembly directives used.

Sources: [62_Cleanup/cgn.c:25-71], [57_Mop_up_pt3/cgn.c:25-71]

## Code Generation Process Flow

The overall process of code generation follows this flow:

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> GenAST["Generate AST\ngenAST()"]
    GenAST --> Expr["Expression Code\ncgXXX() functions"]
    GenAST --> Stmt["Statement Code\ncgXXX() functions"]
    GenAST --> FuncCall["Function Call Code\ncgcall()"]
    GenAST --> Return["Return Statements\ncgreturn()"]
    
    Expr --> RegAlloc["Register Allocation\ncgallocreg()"]
    Stmt --> RegAlloc
    FuncCall --> RegAlloc
    
    RegAlloc --> AsmOutput["Assembly Output"]
    
    subgraph "Register Lifecycle"
        Alloc["Allocate Register"] --> Use["Use Register"] --> Free["Free Register"]
    end
```

When generating code for an expression, the compiler:
1. Recursively generates code for subexpressions
2. Allocates registers for intermediate results
3. Emits appropriate assembly instructions
4. Returns the register containing the result

The register allocation system ensures efficient use of available registers, with a spilling mechanism for complex expressions that require more registers than available.

Sources: [62_Cleanup/cgn.c], [57_Mop_up_pt3/cgn.c], [39_Var_Initialisation_pt1/cgn.c]

## Special Feature Support

The code generator includes support for several specialized features:

### Switch Statements

Switch statements are implemented using a jump table approach. The compiler:
1. Generates a table of case values and their corresponding labels
2. Emits code to look up the correct jump target based on the switch expression
3. Uses an internal routine (`__switch`) to handle the lookup and jump

Sources: [62_Cleanup/cgn.c:862-894], [37_Switch/cgn.c:754-789]

### Composite Types

The code generator handles composite types (structs and unions) by:
1. Calculating appropriate memory offsets for each member
2. Generating the correct access code based on the member's type and offset
3. Supporting member access via both dot notation (`.`) and arrow notation (`->`)

## Summary

The back-end code generation system of the ACWJ compiler takes an AST and transforms it into x86-64 assembly code. It manages register allocation, memory management, function calls, and various operations through a modular design that separates generic AST traversal from target-specific code generation. This design facilitates potential future support for multiple target architectures.

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [60_TripleTest/cgn.c](60_TripleTest/cgn.c)
- [60_TripleTest/defs.h](60_TripleTest/defs.h)
- [60_TripleTest/main.c](60_TripleTest/main.c)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



This page documents the fundamental data structures that power the ACWJ compiler. These data structures form the backbone of the compiler, enabling it to transform C source code into executable assembly. The page focuses on the token system, abstract syntax tree (AST), and symbol table - the three core data structures that facilitate lexical analysis, parsing, semantic analysis, and code generation.

For information about how these data structures are used in the overall compiler architecture, see [Compiler Architecture](#2).

## Overview

The ACWJ compiler uses three primary data structures to represent and process source code:

```mermaid
classDiagram
    class Token {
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
        +int linenum
    }
    
    class SymTable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +int* initlist
        +struct symtable* next
        +struct symtable* member
    }
    
    Token --> ASTnode : parsed into
    ASTnode --> SymTable : references
    SymTable --> SymTable : links to
```

The compiler pipeline follows these major steps, each relying on these data structures:

```mermaid
flowchart LR
    subgraph "Lexical Analysis"
        direction LR
        source["Source Code"] --> scan["scan()"]
        scan --> Token["Tokens"]
    end
    
    subgraph "Parsing"
        direction LR
        Token --> parse["expr(), stmt(), decl()"]
        parse --> AST["Abstract Syntax Tree"]
    end
    
    subgraph "Semantic Analysis"
        direction LR
        AST --> sema["type checking, type conversion"]
        sema --> TypedAST["Typed AST"]
        SymbolTable["Symbol Table"] <--> sema
    end
    
    subgraph "Code Generation"
        direction LR
        TypedAST --> genAST["genAST()"]
        genAST --> cg["cg functions"]
        cg --> Assembly["Assembly Code"]
    end
    
    Lexical Analysis --> Parsing
    Parsing --> Semantic Analysis
    Semantic Analysis --> Code Generation
```

Sources: [51_Arrays_pt2/defs.h:57-63](), [51_Arrays_pt2/defs.h:124-136](), [51_Arrays_pt2/defs.h:108-122](), [Readme.md]()

## Token Structure

The token structure represents the fundamental lexical units of the input program after scanning:

```c
struct token {
  int token;            // Token type, from the enum list above
  char *tokstr;         // String version of the token
  int intvalue;         // For T_INTLIT, the integer value
};
```

The scanner (`scan.c`) processes the source code character by character, identifying and categorizing each token based on the language's lexical rules. The token types include:

- Binary operators (T_ASSIGN, T_PLUS, T_MINUS, etc.)
- Keywords (T_IF, T_WHILE, T_FOR, T_RETURN, etc.)
- Type specifiers (T_VOID, T_CHAR, T_INT, T_LONG)
- Structural tokens (T_INTLIT, T_STRLIT, T_IDENT, etc.)
- Punctuation (T_SEMI, T_COMMA, T_LPAREN, T_RPAREN, etc.)

### Token Type Organization

```mermaid
classDiagram
    class TokenTypes {
        <<enumeration>>
        T_EOF
        T_PLUS, T_MINUS, T_STAR, T_SLASH
        T_EQ, T_NE, T_LT, T_GT, T_LE, T_GE
        T_INTLIT, T_STRLIT, T_IDENT
        T_VOID, T_CHAR, T_INT, T_LONG
        T_IF, T_ELSE, T_WHILE, T_FOR, T_RETURN
        T_STRUCT, T_UNION, T_ENUM, T_TYPEDEF
        T_SEMI, T_LBRACE, T_RBRACE, T_LPAREN, T_RPAREN
        T_DOT, T_ARROW, T_COMMA
    }
    
    TokenTypes --> Token : categorizes
```

Sources: [51_Arrays_pt2/defs.h:25-55](), [51_Arrays_pt2/defs.h:57-63]()

## Abstract Syntax Tree (AST)

The Abstract Syntax Tree represents the syntactic structure of the source code after parsing. Each node in the tree corresponds to a construct in the source code:

```c
struct ASTnode {
  int op;               // "Operation" to be performed on this tree
  int type;             // Type of any expression this tree generates
  struct symtable *ctype; // If struct/union, ptr to that type
  int rvalue;           // True if the node is an rvalue
  struct ASTnode *left; // Left, middle and right child trees
  struct ASTnode *mid;
  struct ASTnode *right;
  struct symtable *sym; // Pointer to symbol in the symbol table
  int a_size;           // For A_SCALE, the size to scale by / For A_INTLIT, the integer value
  int linenum;          // Line number from where this node comes
};
```

### AST Node Operations

The `op` field specifies the operation (or purpose) of the node. These operations correspond to different language constructs and expression types:

```mermaid
classDiagram
    class ASTOperations {
        <<enumeration>>
        A_ASSIGN, A_ASPLUS, A_ASMINUS
        A_ADD, A_SUBTRACT, A_MULTIPLY, A_DIVIDE
        A_EQ, A_NE, A_LT, A_GT, A_LE, A_GE
        A_INTLIT, A_STRLIT, A_IDENT
        A_GLUE
        A_IF, A_WHILE, A_FOR, A_SWITCH
        A_FUNCTION, A_FUNCCALL
        A_RETURN
        A_WIDEN, A_SCALE, A_CAST
        A_DEREF, A_ADDR
        A_PREINC, A_PREDEC, A_POSTINC, A_POSTDEC
    }
    
    ASTOperations --> ASTnode : defines
```

### AST Construction

The parser builds the AST by creating nodes and connecting them according to the language grammar. For example:

- Binary expressions: Left and right operands connected by an operator node
- If statements: Condition expression, then-statements, and optional else-statements
- Function calls: Function name and argument expressions
- Declarations: Variable or function name, type, and initializers

### Example AST Structure

```mermaid
flowchart TD
    subgraph "x = a + b * 5;"
        assign["A_ASSIGN (=)"]
        id1["A_IDENT (x)"]
        add["A_ADD (+)"]
        id2["A_IDENT (a)"]
        mult["A_MULTIPLY (*)"]
        id3["A_IDENT (b)"]
        intlit["A_INTLIT (5)"]
        
        assign --> id1
        assign --> add
        add --> id2
        add --> mult
        mult --> id3
        mult --> intlit
    end
```

Sources: [51_Arrays_pt2/defs.h:124-136](), [51_Arrays_pt2/defs.h:66-77](), [60_TripleTest/defs.h:67-79]()

## Symbol Table

The symbol table stores information about all identifiers in the program, including variables, functions, types, and constants. The compiler maintains multiple linked lists of symbol table entries for different scopes and categories:

```c
struct symtable {
  char *name;           // Name of a symbol
  int type;             // Primitive type for the symbol
  struct symtable *ctype; // If struct/union, ptr to that type
  int stype;            // Structural type for the symbol
  int class;            // Storage class for the symbol
  int size;             // Total size in bytes of this symbol
  int nelems;           // Functions: # params. Arrays: # elements
  int st_posn;          // For locals, the negative offset from the stack base pointer
  int *initlist;        // List of initial values
  struct symtable *next; // Next symbol in one list
  struct symtable *member; // First member of a function, struct, union or enum
};
```

### Symbol Table Organization

The symbol table was initially designed as a single array but was later refactored to use multiple linked lists for different categories of symbols:

```mermaid
flowchart TD
    subgraph "Symbol Table Lists"
        Globals["Global Symbols\n(Variables & Functions)"]
        Locals["Local Variables\n(Current Function)"]
        Params["Parameters\n(Current Function)"]
        Structs["Struct Definitions"]
        Unions["Union Definitions"]
        Enums["Enum Definitions\nand Values"]
    end
    
    subgraph "Global Symbol Example"
        GlobalHead --> glob1["struct symtable\nname: 'a'\ntype: P_INT\nclass: C_GLOBAL"]
        glob1 --> glob2["struct symtable\nname: 'main'\ntype: P_INT\nstype: S_FUNCTION\nclass: C_GLOBAL"]
        glob2 --> glob3["struct symtable\nname: 'printf'\ntype: P_INT\nstype: S_FUNCTION\nclass: C_EXTERN"]
        
        glob2 --"member"--> param1["struct symtable\nname: 'argc'\ntype: P_INT\nclass: C_PARAM\nst_posn: -8"]
        param1 --> param2["struct symtable\nname: 'argv'\ntype: P_CHAR|2\nclass: C_PARAM\nst_posn: -16"]
    end
    
    subgraph "Local Symbol Example"
        LocalHead --> loc1["struct symtable\nname: 'x'\ntype: P_INT\nclass: C_LOCAL\nst_posn: -4"]
        loc1 --> loc2["struct symtable\nname: 'y'\ntype: P_INT\nclass: C_LOCAL\nst_posn: -8"]
    end
```

### Symbol Storage Classes

The `class` field in the symbol table indicates the storage class and scope of the symbol:

```mermaid
classDiagram
    class StorageClasses {
        <<enumeration>>
        C_GLOBAL: Globally visible symbol
        C_LOCAL: Locally visible symbol
        C_PARAM: Function parameter
        C_EXTERN: External global symbol
        C_STATIC: Static symbol
        C_STRUCT: A struct type
        C_UNION: A union type
        C_MEMBER: Member of struct/union
        C_ENUMTYPE: Named enum type
        C_ENUMVAL: Named enum value
        C_TYPEDEF: Named typedef
    }
    
    StorageClasses --> SymTable : categorizes
```

### Type System

The type system is encoded in several fields of the symbol table entry:

1. `type`: Primitive type (P_VOID, P_CHAR, P_INT, P_LONG, P_STRUCT, P_UNION)
2. `ctype`: For composite types, points to the struct/union definition
3. `stype`: Structural type (S_VARIABLE, S_FUNCTION, S_ARRAY)

Pointer indirection is encoded in the bottom 4 bits of the `type` field.

```mermaid
flowchart TB
    subgraph "Primitive Types"
        P_NONE["P_NONE: No type"]
        P_VOID["P_VOID: void type"]
        P_CHAR["P_CHAR: char type"]
        P_INT["P_INT: int type"]
        P_LONG["P_LONG: long type"]
        P_STRUCT["P_STRUCT: struct type"]
        P_UNION["P_UNION: union type"]
    end
    
    subgraph "Type Encoding Example"
        TypeVal["int**\ntype = P_INT | 2"]
        TypeVal --> TypeBase["Base Type\n(P_INT = 48)"]
        TypeVal --> PtrLevel["Pointer Level\n(2)"]
    end
```

### Symbol Table Access

The compiler uses several functions to manipulate the symbol table:

- `findsymbol()`: Searches for a symbol in both local and global lists
- `findlocl()`: Searches only in the local variables list
- `findglob()`: Searches only in the global symbols list 
- `addglob()`, `addlocl()`: Add symbols to global or local lists
- `updatesym()`: Updates a symbol's properties

Sources: [51_Arrays_pt2/defs.h:108-122](), [60_TripleTest/defs.h:110-127](), [51_Arrays_pt2/defs.h:92-104](), [23_Local_Variables/Readme.md:9-122](), [30_Design_Composites/Readme.md:107-457]()

## Stack Frame Management

The compiler uses the symbol table to manage stack frames for functions. Local variables and parameters are assigned positions in the stack frame:

```mermaid
flowchart TD
    subgraph "Stack Frame Layout"
        direction TB
        PrevBP["Previous Base Pointer (rbp)"]
        RetAddr["Return Address"]
        Param1["Parameter 1 (if > 6 params)"]
        Param2["Parameter 2 (if > 6 params)"]
        EmptySpace["..."]
        Local1["Local Variable 1 (at rbp-4)"]
        Local2["Local Variable 2 (at rbp-8)"]
        Local3["Local Variable 3 (at rbp-12)"]
        
        PrevBP --> RetAddr --> Param1 --> Param2 --> EmptySpace --> Local1 --> Local2 --> Local3
    end
```

Key aspects of stack frame management:

1. Function parameters 1-6 are passed in registers
2. Additional parameters are pushed on the stack
3. Local variable offsets are stored in the `st_posn` field (negative offsets from rbp)
4. The code generator uses these offsets to access variables

Sources: [22_Design_Locals/Readme.md:64-95](), [23_Local_Variables/Readme.md:73-234](), [60_TripleTest/cgn.c:73-267]()

## Register Management

The compiler manages registers for expression evaluation and variable access:

```mermaid
flowchart LR
    subgraph "Register Allocation"
        alloc_register["alloc_register()"] --> freereg["Register Pool\nr10, r11, r12, r13"]
        genAST["genAST()"] --> alloc_register
        
        cgfreereg["cgfreereg()"] --> freereg
        
        subgraph "Register Spilling"
            spillreg["spillreg counter"]
            pushreg["pushreg()"]
            popreg["popreg()"]
            
            spillreg --> pushreg
            spillreg --> popreg
        end
    end
```

Register allocation works as follows:

1. `alloc_register()` allocates a free register
2. If no registers are available, it "spills" a register by pushing it to the stack
3. `cgfreereg()` frees a register when it's no longer needed
4. Before function calls, all registers are spilled to preserve their values

Sources: [60_TripleTest/cgn.c:86-186](), [54_Reg_Spills/Readme.md]()

## Type Handling and Conversion

The compiler represents and manipulates types through several mechanisms:

1. Primitive types and pointer levels encoded in the `type` field
2. Composite types (structs/unions) referenced through the `ctype` field
3. Type checking functions that compare types for compatibility
4. Type conversion nodes (A_WIDEN, A_CAST) in the AST

```mermaid
flowchart LR
    subgraph "Type System Components"
        TypeEncoding["Type Encoding\nPrimitive type (16, 32, 48, 64)\nPointer level (0-15)"]
        
        TypeFunctions["Type Functions\nptrtype()\ntypesize()\nvalue_at()"]
        
        TypeOperations["Type Operations\nA_WIDEN\nA_CAST\nA_SCALE"]
        
        TypeChecks["Type Checking\nmodify_type()"]
    end
```

Sources: [51_Arrays_pt2/defs.h:79-85](), [60_TripleTest/defs.h:84-86]()

## Memory Model

The compiler's memory model encompasses different storage locations for program elements:

```mermaid
flowchart TB
    subgraph "Memory Regions"
        direction TB
        Text[".text segment\nCode"]
        Data[".data segment\nGlobal variables\nString literals"]
        Stack["Stack\nLocal variables\nFunction parameters\nReturn addresses"]
    end
    
    subgraph "Variable Access"
        GlobalAccess["Global variables\nDirect name reference\nvar(%rip)"]
        LocalAccess["Local variables\nStack offset\nN(%rbp)"]
        ParamAccess["Parameters\nStack offset or\nRegister access"]
    end
```

Sources: [60_TripleTest/cgn.c:8-23](), [60_TripleTest/cgn.c:583-668]()

## Data Flow in the Compiler

This diagram illustrates how data flows through the core data structures during compilation:

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant Scanner as "Scanner (scan.c)"
    participant Token as "Token Structure"
    participant Parser as "Parser (expr.c, stmt.c, decl.c)"
    participant AST as "AST Structure"
    participant SymTab as "Symbol Table"
    participant CodeGen as "Code Generator (gen.c, cg.c)"
    participant Assembly as "Assembly Output"
    
    Source->>Scanner: Characters
    Scanner->>Token: Create tokens
    Token->>Parser: Parse tokens
    
    Parser->>SymTab: Add symbols
    Parser->>AST: Build AST
    AST->>SymTab: Reference symbols
    
    AST->>CodeGen: Generate code
    SymTab->>CodeGen: Symbol information
    CodeGen->>Assembly: Emit assembly
```

Sources: [Readme.md](), [main.c]()

## Summary

The ACWJ compiler's core data structures provide a foundation for the entire compilation process:

1. **Token Structure**: Represents lexical elements of the source code
2. **AST Structure**: Represents the syntactic structure of the program
3. **Symbol Table**: Stores information about identifiers, their types, and attributes

These structures work together to enable the compiler to parse, analyze, and generate code from C source programs. Each structure serves a specific role in the compilation pipeline and is carefully designed to handle the complexities of the C language.

For more information about how these data structures are used in specific language features, see [Language Features Implementation](#4).

---

# Page: Abstract Syntax Tree (AST)

# Abstract Syntax Tree (AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15_Pointers_pt1/Readme.md](15_Pointers_pt1/Readme.md)
- [16_Global_Vars/Readme.md](16_Global_Vars/Readme.md)
- [17_Scaling_Offsets/Readme.md](17_Scaling_Offsets/Readme.md)
- [18_Lvalues_Revisited/Readme.md](18_Lvalues_Revisited/Readme.md)
- [19_Arrays_pt1/Readme.md](19_Arrays_pt1/Readme.md)
- [20_Char_Str_Literals/Readme.md](20_Char_Str_Literals/Readme.md)
- [21_More_Operators/Readme.md](21_More_Operators/Readme.md)
- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



The Abstract Syntax Tree (AST) is the central data structure in the ACWJ compiler, representing the hierarchical structure of parsed source code. It serves as the bridge between the parsing phase and code generation phase, capturing both the structure and semantics of the program in a form that can be easily traversed and transformed.

This document covers the structure of AST nodes, how they're created during parsing, and how they're used to generate assembly code. For information about the Symbol Table that AST nodes reference, see [Symbol Table](#3.2). For information about the Token System that feeds into the parser that builds the AST, see [Token System](#3.3).

## AST Structure

The AST is implemented as a tree of `ASTnode` structures, each representing a language construct such as an expression, statement, or control flow element.

### AST Node Definition

```mermaid
classDiagram
    class ASTnode {
        +int op
        +int type
        +int rvalue
        +struct ASTnode* left
        +struct ASTnode* mid
        +struct ASTnode* right
        +struct symtable* sym
        +int a_size
    }
    ASTnode "1" --> "0..3" ASTnode: "has children"
    ASTnode "1" --> "0..1" symtable: "references symbol"
```

Sources: [51_Arrays_pt2/defs.h:124-136]()

The fields of the `ASTnode` structure include:

- `op`: The operation or node type (e.g., A_ADD, A_IF)
- `type`: The primitive type of the expression (e.g., P_INT, P_CHAR)
- `rvalue`: A flag indicating if the node is an rvalue (right-hand value)
- `left`, `mid`, `right`: Pointers to child nodes
- `sym`: A pointer to a symbol table entry for identifiers, functions, etc.
- `a_size`: For A_INTLIT, stores integer value; for A_SCALE, stores scaling factor

### AST Node Types

The AST node types are defined as enums in [51_Arrays_pt2/defs.h:64-77](). They represent the various constructs in the C language:

| Category | Node Types | Description |
|----------|------------|-------------|
| Assignment | A_ASSIGN, A_ASPLUS, A_ASMINUS, A_ASSTAR, A_ASSLASH | Assignment operations |
| Logic | A_LOGOR, A_LOGAND, A_TOBOOL | Logical operations |
| Bitwise | A_OR, A_XOR, A_AND, A_LSHIFT, A_RSHIFT | Bitwise operations |
| Comparison | A_EQ, A_NE, A_LT, A_GT, A_LE, A_GE | Comparison operations |
| Arithmetic | A_ADD, A_SUBTRACT, A_MULTIPLY, A_DIVIDE | Arithmetic operations |
| Literals & IDs | A_INTLIT, A_STRLIT, A_IDENT | Constants and variables |
| Control Flow | A_IF, A_WHILE, A_SWITCH, A_CASE, A_BREAK, A_CONTINUE | Control flow |
| Functions | A_FUNCTION, A_RETURN, A_FUNCCALL | Function-related operations |
| Unary Ops | A_DEREF, A_ADDR, A_SCALE, A_NEGATE, A_INVERT, A_LOGNOT | Unary operations |
| Increment/Decrement | A_PREINC, A_PREDEC, A_POSTINC, A_POSTDEC | Pre/post increment/decrement |
| Type Operations | A_WIDEN, A_CAST | Type conversion operations |
| Structure | A_GLUE | Connects multiple statements |

Sources: [51_Arrays_pt2/defs.h:64-77]()

## AST in the Compilation Pipeline

The AST is a critical component in the compiler's workflow, serving as the bridge between parsing and code generation:

```mermaid
flowchart LR
    Source["Source Code"] --> Scanner["scan() - scan.c"]
    Scanner --> Parser["Parser Functions"]
    
    subgraph "Parser Functions"
        direction TB
        globalDecl["global_declarations() - decl.c"]
        funcDecl["function_declaration() - decl.c"]
        varDecl["var_declaration() - decl.c"]
        compStmt["compound_statement() - stmt.c"]
        singleStmt["single_statement() - stmt.c"]
        binExpr["binexpr() - expr.c"]
        
        globalDecl --> funcDecl
        globalDecl --> varDecl
        funcDecl --> compStmt
        compStmt --> singleStmt
        singleStmt --> binExpr
    end
    
    Parser --> ASTNodes["AST Nodes (tree.c)"]
    ASTNodes --> AST["Complete AST"]
    AST --> CodeGen["genAST() - gen.c"]
    CodeGen --> Assembly["Assembly Code"]
```

Sources: [16_Global_Vars/Readme.md:66-97](), [15_Pointers_pt1/Readme.md:166-225](), [18_Lvalues_Revisited/Readme.md:180-194](), [21_More_Operators/Readme.md:345-384]()

## AST Creation

The AST is built incrementally during parsing. Different types of language constructs are handled by specialized functions.

### Expression Parsing and AST Construction

```mermaid
flowchart TD
    binexpr["binexpr() - Binary expressions"] --> mkastnode["mkastnode() - Create AST nodes"]
    binexpr --> prefix["prefix() - Unary operators"]
    prefix --> mkastunary["mkastunary() - Create unary nodes"]
    prefix --> primary["primary() - Literals, identifiers"]
    primary --> mkastleaf["mkastleaf() - Create leaf nodes"]
    primary --> postfix["postfix() - Arrays, member access"]
```

Sources: [21_More_Operators/Readme.md:85-126](), [15_Pointers_pt1/Readme.md:166-225](), [19_Arrays_pt1/Readme.md:82-117]()

Binary expressions are handled by `binexpr()` which implements a Pratt parser to maintain operator precedence. Prefix operations like `*` (dereferencing) and `&` (address-of) are handled by `prefix()`. Primary expressions (identifiers, literals) and postfix operations (array indexing, member access) are handled by `primary()` and `postfix()`.

### Statement Parsing

Statements (like if, while, for) are handled by functions in `stmt.c`:

```c
// Compound statement: { ... }
struct ASTnode *compound_statement(void);

// Single statement
static struct ASTnode *single_statement(void);

// Various control flow statements
static struct ASTnode *if_statement(void);
static struct ASTnode *while_statement(void);
static struct ASTnode *for_statement(void);
```

### Declaration Parsing

Functions in `decl.c` handle global declarations, function definitions, and variable declarations, creating appropriate AST nodes.

## lvalues and rvalues

The AST structure uses the `rvalue` field to track whether nodes represent lvalues (locations that can be assigned to) or rvalues (values that can only be read):

```mermaid
classDiagram
    class "A_IDENT (lvalue)" {
        +op = A_IDENT
        +rvalue = 0
        +sym -> variable
    }
    
    class "A_IDENT (rvalue)" {
        +op = A_IDENT
        +rvalue = 1
        +sym -> variable
    }
    
    class "A_ASSIGN" {
        +op = A_ASSIGN
        +left -> expression (rvalue)
        +right -> identifier (lvalue)
    }
```

Sources: [18_Lvalues_Revisited/Readme.md:85-95](), [18_Lvalues_Revisited/Readme.md:366-404]()

This distinction is crucial for correctly handling assignments and pointer operations. When building the AST, the default assumption is that nodes are lvalues. The `rvalue` flag is set when a node is used in a context where its value is needed.

## AST Traversal and Code Generation

Once built, the AST is traversed by `genAST()` to generate assembly code:

```mermaid
flowchart TD
    genAST["genAST() - gen.c"] --> left["Process left subtree"]
    genAST --> right["Process right subtree"]
    genAST --> mid["Process middle subtree"]
    genAST --> codeGen["Generate code based on node type"]
    
    codeGen --> cgload["cgloadglob() - Load variable"]
    codeGen --> cgstore["cgstorglob() - Store variable"]
    codeGen --> cgadd["cgadd() - Addition"]
    codeGen --> cgsub["cgsub() - Subtraction"]
    codeGen --> cgmul["cgmul() - Multiplication"]
    codeGen --> cgdiv["cgdiv() - Division"]
    codeGen --> cgif["cgif() - If statement"]
    codeGen --> cgwhile["cgwhile() - While loop"]
    codeGen --> cgcall["cgcall() - Function call"]
```

Sources: [21_More_Operators/Readme.md:345-384](), [15_Pointers_pt1/Readme.md:266-279]()

The `genAST()` function recursively traverses the AST, generating code for each node according to its type. For binary operations, it first generates code for the operands, then combines them with the appropriate operation. For control flow statements, it generates the necessary labels and jumps.

## Example AST Structures

### Binary Expression

For the expression `a = b + c`:

```mermaid
graph TD
    assign["A_ASSIGN"] --> a["A_IDENT: a (lvalue)"]
    assign --> add["A_ADD"]
    add --> b["A_IDENT: b (rvalue)"]
    add --> c["A_IDENT: c (rvalue)"]
```

Sources: [18_Lvalues_Revisited/Readme.md:366-404]()

### If Statement with Comparison

For `if (x < 10) { y = 20; }`:

```mermaid
graph TD
    ifNode["A_IF"] --> condition["A_LT"]
    condition --> x["A_IDENT: x (rvalue)"]
    condition --> ten["A_INTLIT: 10"]
    ifNode --> thenBody["A_ASSIGN"]
    thenBody --> y["A_IDENT: y (lvalue)"]
    thenBody --> twenty["A_INTLIT: 20"]
```

### Array Access

For array access `array[index]`:

```mermaid
graph TD
    deref["A_DEREF"] --> add["A_ADD"]
    add --> addr["A_ADDR: array"]
    add --> scale["A_SCALE"]
    scale --> idx["A_IDENT: index (rvalue)"]
```

Sources: [19_Arrays_pt1/Readme.md:365-390]()

### Pointer Dereference and Assignment

For `*ptr = value`:

```mermaid
graph TD
    assign["A_ASSIGN"] --> deref["A_DEREF (lvalue)"]
    deref --> ptr["A_IDENT: ptr (rvalue)"]
    assign --> val["A_IDENT: value (rvalue)"]
```

Sources: [18_Lvalues_Revisited/Readme.md:398-404]()

## Special AST Handling Features

### Lazy Evaluation for Logical Operators

For logical operators (`&&` and `||`), the compiler implements lazy evaluation by generating jumps based on the first operand:

```mermaid
flowchart TD
    gen_logandor["gen_logandor() - For && and ||"] --> evalLeft["Evaluate left operand"]
    evalLeft --> checkLeft["Test result and jump if definitive"]
    checkLeft --> evalRight["Evaluate right operand if needed"]
    evalRight --> setResult["Set final result"]
```

Sources: [55_Lazy_Evaluation/Readme.md:62-104]()

### Type Conversion and Scaling

The AST includes specific nodes for handling type conversions and pointer arithmetic:

- `A_WIDEN`: Widens smaller integer types to larger ones
- `A_SCALE`: Scales an integer by a type's size for pointer arithmetic
- `A_CAST`: Explicit type casting

```mermaid
flowchart LR
    modify_type["modify_type() - types.c"] --> checkTypes["Check type compatibility"]
    checkTypes --> needsWiden["Needs widening?"]
    needsWiden -->|"Yes"| mkWidenNode["Create A_WIDEN node"]
    checkTypes --> needsScale["Needs scaling?"]
    needsScale -->|"Yes"| mkScaleNode["Create A_SCALE node"]
```

Sources: [17_Scaling_Offsets/Readme.md:98-146]()

## AST Optimizations

The compiler includes provision for AST-level optimizations like constant folding:

```mermaid
flowchart LR
    subgraph "Before Optimization"
        original["A_ASSIGN"] --> var1["A_IDENT: x"]
        original --> add["A_ADD"]
        add --> lit1["A_INTLIT: 2"]
        add --> lit2["A_INTLIT: 3"]
    end
    
    subgraph "After Constant Folding"
        optimized["A_ASSIGN"] --> var2["A_IDENT: x"]
        optimized --> lit3["A_INTLIT: 5"]
    end
    
    "Before Optimization" --> "After Constant Folding"
```

Sources: [61_What_Next/Readme.md:85-89]()

During optimization, the compiler can recognize that expressions with constant operands can be evaluated at compile time, reducing the generated code and improving runtime performance.

## AST Helper Functions

The AST implementation includes several helper functions for creating and manipulating nodes:

```c
// Create a node with left, middle and right children
struct ASTnode *mkastnode(int op, int type, struct ASTnode *left,
                         struct ASTnode *mid, struct ASTnode *right,
                         struct symtable *sym, int intvalue);

// Create a node with just one child
struct ASTnode *mkastunary(int op, int type, struct ASTnode *left,
                          struct symtable *sym, int intvalue);

// Create a leaf node with no children
struct ASTnode *mkastleaf(int op, int type, struct symtable *sym,
                         int intvalue);
```

These functions simplify the creation of AST nodes during parsing, ensuring that each node is properly initialized with the correct operation, type, and children.

## Conclusion

The Abstract Syntax Tree is the backbone of the ACWJ compiler, serving as the central representation that bridges parsing and code generation. Its hierarchical structure accurately captures the semantics of the source code, enabling proper code generation and providing opportunities for optimization. The AST's design, with explicit tracking of value types and lvalue/rvalue distinction, allows the compiler to generate correct and efficient assembly code that respects C language semantics.

Sources: [51_Arrays_pt2/defs.h:124-136](), [21_More_Operators/Readme.md:345-384](), [15_Pointers_pt1/Readme.md:166-225](), [19_Arrays_pt1/Readme.md:365-390](), [18_Lvalues_Revisited/Readme.md:85-95](), [55_Lazy_Evaluation/Readme.md:50-169](), [61_What_Next/Readme.md:85-89]()

---

# Page: Symbol Table

# Symbol Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [33_Unions/Makefile](33_Unions/Makefile)
- [33_Unions/cgn.c](33_Unions/cgn.c)
- [33_Unions/defs.h](33_Unions/defs.h)
- [33_Unions/tests/runtestsn](33_Unions/tests/runtestsn)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



The Symbol Table is a core data structure in our compiler that stores information about identifiers (variables, functions, types, etc.) in the source program. It provides a way to look up and manage details about these identifiers, including their type, scope, size, memory location, and other attributes. This page documents the Symbol Table implementation, its evolution, and how it's used throughout the compilation process.

For information about Abstract Syntax Tree, see [Abstract Syntax Tree (AST)](#3.1).

## Symbol Table Structure

The Symbol Table is implemented as a collection of linked lists of `symtable` structures. Each `symtable` node represents a single identifier and contains information about that identifier's properties.

### Symbol Table Entry

The `symtable` structure is defined in `defs.h` and contains the following fields:

```mermaid
classDiagram
    class symtable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +int* initlist
        +struct symtable* next
        +struct symtable* member
    }
```

Here's what each field represents:

| Field | Purpose |
|-------|---------|
| `name` | The identifier name (e.g., variable name, function name) |
| `type` | The primitive type (e.g., P_CHAR, P_INT, P_LONG, P_STRUCT, P_UNION) |
| `ctype` | For struct/union types, pointer to the composite type definition |
| `stype` | Structural type (S_VARIABLE, S_FUNCTION, S_ARRAY) |
| `class` | Storage class (C_GLOBAL, C_LOCAL, C_PARAM, etc.) |
| `size` | Total size in bytes of this symbol |
| `nelems` | For functions: # of parameters. For arrays: # of elements |
| `st_posn` | For locals: negative offset from stack base pointer |
| `initlist` | List of initial values (for initialized variables) |
| `next` | Pointer to next symbol in the current list |
| `member` | First member of a function, struct, union, or enum |

Sources: [51_Arrays_pt2/defs.h:107-122](), [33_Unions/defs.h:94-112]()

## Evolution of the Symbol Table

The Symbol Table has evolved from a single array to a set of linked lists:

```mermaid
flowchart TD
    subgraph "Original Array-Based Implementation"
        direction LR
        Array["Single Symbol Table Array"]
        GlobalSection["Global Symbols \n (from left)"]
        LocalSection["Local Symbols \n (from right)"]
        Array --> GlobalSection
        Array --> LocalSection
        GlobalSection --- Globs["Globs pointer"]
        LocalSection --- Locls["Locls pointer"]
    end

    subgraph "Current Linked-List Implementation"
        direction TD
        Lists["Multiple Linked Lists"]
        GlobList["Global Symbols List"]
        LocList["Local Symbols List"]
        ParamList["Parameter Symbols List"]
        StructList["Struct Types List"]
        UnionList["Union Types List"]
        EnumList["Enum Types List"]
        
        Lists --> GlobList
        Lists --> LocList
        Lists --> ParamList
        Lists --> StructList
        Lists --> UnionList
        Lists --> EnumList
    end

    Original["Original Implementation"] --> Current["Current Implementation"]
    Array --> Lists
```

The transition from an array to linked lists occurred to better support different variable scopes and composite types (structs and unions).

Sources: [23_Local_Variables/Readme.md:40-58](), [30_Design_Composites/Readme.md:131-146]()

## Storage Classes

The compiler uses different storage classes to categorize symbols based on their scope and usage:

```mermaid
graph TD
    Root["Storage Classes"] --> Global["C_GLOBAL: \n Globally visible symbol"]
    Root --> Local["C_LOCAL: \n Locally visible symbol"]
    Root --> Param["C_PARAM: \n Function parameter"]
    Root --> Extern["C_EXTERN: \n External global symbol"]
    Root --> Static["C_STATIC: \n Static symbol"]
    Root --> Struct["C_STRUCT: \n Struct definition"]
    Root --> Union["C_UNION: \n Union definition"]
    Root --> Member["C_MEMBER: \n Member of struct/union"]
    Root --> EnumType["C_ENUMTYPE: \n Enum type"]
    Root --> EnumVal["C_ENUMVAL: \n Enum value"]
    Root --> Typedef["C_TYPEDEF: \n Typedef name"]
```

Storage classes determine how a symbol is accessed, its visibility, and its lifetime. The storage class is stored in the `class` field of the `symtable` structure.

Sources: [51_Arrays_pt2/defs.h:92-105](), [30_Design_Composites/Readme.md:84-92]()

## Symbol Table Lists Organization

The Symbol Table is organized as multiple linked lists for different types of symbols:

```mermaid
graph LR
    subgraph "Symbol Table Lists"
        Globals["Globhead, Globtail: \n Global variables & functions"]
        Locals["Loclhead, Locltail: \n Local variables"]
        Params["Parmhead, Parmtail: \n Function parameters"]
    end
    
    Globals --> G1["Global Var/Func 1"] --> G2["Global Var/Func 2"] --> G3["..."]
    G2 -- "member" --> P1["Parameter 1"] --> P2["Parameter 2"] --> P3["..."]
    
    Locals --> L1["Local Var 1"] --> L2["Local Var 2"] --> L3["..."]
    
    Params --> PA1["Parameter 1"] --> PA2["Parameter 2"] --> PA3["..."]
```

This organization allows for efficient symbol lookup and management of different scopes. The global list contains all globally visible symbols, the local list contains variables local to the current function, and the parameter list contains parameters of the current function.

Sources: [23_Local_Variables/Readme.md:44-58](), [30_Design_Composites/Readme.md:338-345]()

## Local Variables and Parameters

Local variables and parameters are stored on the stack. The Symbol Table tracks their position relative to the base pointer:

```mermaid
graph TD
    subgraph "Stack Frame"
        BP["Base Pointer (RBP)"]
        
        subgraph "Parameters (positive offsets)"
            P1["Parameter 1: +16"] --> P2["Parameter 2: +24"] --> P3["..."]
        end
        
        subgraph "Local Variables (negative offsets)"
            L1["Local 1: -4"] --> L2["Local 2: -8"] --> L3["..."]
        end
        
        BP --> Parameters
        BP --> Locals
    end
```

For local variables, the `st_posn` field stores the negative offset from the base pointer. For x86-64, the code generator creates stack positions using these offsets:

```
        movl    %r8d, -12(%rbp)         # x is at offset -12
        movl    %r8d, -8(%rbp)          # y is at offset -8
        movb    %r8b, -4(%rbp)          # z is at offset -4
```

Sources: [23_Local_Variables/Readme.md:175-205](), [23_Local_Variables/Readme.md:297-333]()

## Symbol Table Operations

The compiler provides several operations for managing the Symbol Table:

### Symbol Lookup

- `findsymbol()`: Searches for a symbol in both local and global scopes
- `findglob()`: Searches for a symbol in the global scope only
- `findlocl()`: Searches for a symbol in the local scope only

### Symbol Addition

- `addglob()`: Adds a symbol to the global scope
- `addlocl()`: Adds a symbol to the local scope

### Symbol Management

- `updatesym()`: Updates a symbol's attributes
- `newglob()`: Gets a new global symbol slot
- `newlocl()`: Gets a new local symbol slot
- `appendsym()`: Appends a node to a symbol list

Sources: [23_Local_Variables/Readme.md:60-107]()

## Function Parameters

Function parameters are stored in the Symbol Table and are accessible through the `member` pointer of the function's symbol. This allows easy access to the parameter list when checking function calls.

For functions with many parameters, parameters are stored in registers (first six on x86-64) and on the stack (remaining parameters):

```mermaid
graph TB
    Function["Function Symbol"] -- "member pointer" --> P1["Parameter 1"]
    P1 --> P2["Parameter 2"]
    P2 --> P3["..."]
    
    subgraph "Parameter Storage"
        Registers["Register Parameters \n (first 6 on x86-64)"]
        Stack["Stack Parameters \n (remaining)"]
    end
```

When compiling a function call, the code generator uses these parameter symbols to generate appropriate register or stack operations.

Sources: [22_Design_Locals/Readme.md:179-213](), [51_Arrays_pt2/cgn.c:179-208]()

## Composite Types: Structs and Unions

Structs and unions are stored in the Symbol Table with their members accessible through the `member` pointer:

```mermaid
graph TD
    subgraph "Struct Definition"
        Struct["struct fred { \n  int x; \n  char y; \n  long z; \n}"]
    end
    
    subgraph "Symbol Table Representation"
        StructSym["struct symtable \n name: 'fred' \n type: P_STRUCT \n class: C_STRUCT"]
        
        MemberX["struct symtable \n name: 'x' \n type: P_INT \n class: C_MEMBER \n st_posn: 0"]
        MemberY["struct symtable \n name: 'y' \n type: P_CHAR \n class: C_MEMBER \n st_posn: 4"]
        MemberZ["struct symtable \n name: 'z' \n type: P_LONG \n class: C_MEMBER \n st_posn: 8"]
        
        StructSym -- "member" --> MemberX
        MemberX -- "next" --> MemberY
        MemberY -- "next" --> MemberZ
    end
```

Each member has an offset (`st_posn`) from the start of the struct. For member access (e.g., `var2.y`), the compiler adds this offset to the struct's base address to access the member:

```
        leaq    var2(%rip), %r11        # Get base address of var2 into %r11
        movq    $4, %r12                
        addq    %r11, %r12              # Add 4 to this base address (offset of y)
        movb    %r10b, (%r12)           # Write value into this new address
```

Sources: [32_Struct_Access_pt1/Readme.md:97-176](), [30_Design_Composites/Readme.md:387-416]()

## Symbol Table and Scoping

The Symbol Table implements two levels of scope: global and local. When looking up identifiers, the compiler first searches the local scope and then the global scope:

```mermaid
flowchart TD
    Lookup["findsymbol(name)"] --> Local["Search local symbols \n findlocl(name)"]
    Local -- "Not Found" --> Global["Search global symbols \n findglob(name)"]
    Local -- "Found" --> Return["Return symbol"]
    Global -- "Found" --> Return
    Global -- "Not Found" --> NotFound["Return NULL (symbol not found)"]
```

This allows local variables to shadow global variables with the same name, which is expected behavior in C.

Sources: [23_Local_Variables/Readme.md:97-107]()

## Conclusion

The Symbol Table is a fundamental component of the compiler that manages information about all identifiers in the program. Its implementation as linked lists provides flexibility for handling different scopes and types of symbols. The Symbol Table is used extensively throughout the compilation process, from parsing through code generation, to ensure correct handling of variables, functions, types, and other language constructs.

Sources: [22_Design_Locals/Readme.md](), [23_Local_Variables/Readme.md](), [30_Design_Composites/Readme.md](), [51_Arrays_pt2/defs.h]()

---

# Page: Token System

# Token System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_Scanner/Readme.md](01_Scanner/Readme.md)
- [01_Scanner/scan.c](01_Scanner/scan.c)
- [02_Parser/scan.c](02_Parser/scan.c)
- [03_Precedence/scan.c](03_Precedence/scan.c)
- [04_Assembly/scan.c](04_Assembly/scan.c)
- [05_Statements/scan.c](05_Statements/scan.c)
- [06_Variables/scan.c](06_Variables/scan.c)
- [07_Comparisons/scan.c](07_Comparisons/scan.c)
- [08_If_Statements/scan.c](08_If_Statements/scan.c)
- [09_While_Loops/scan.c](09_While_Loops/scan.c)
- [10_For_Loops/scan.c](10_For_Loops/scan.c)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)

</details>



## Purpose and Scope

The Token System is responsible for representing and processing the lexical elements (tokens) in the ACWJ compiler. It serves as the bridge between raw source code characters and the structured elements that the parser can process. This system defines how characters are grouped into meaningful units such as identifiers, keywords, operators, and literals.

For information about how tokens are used to build the Abstract Syntax Tree, see [Abstract Syntax Tree (AST)](#3.1).

## Token Structure

The token structure is defined as a C struct that encapsulates all information about a recognized lexical element:

```c
struct token {
  int token;        // Token type, from the enum list
  char *tokstr;     // String version of the token
  int intvalue;     // For T_INTLIT, the integer value
};
```

This structure contains:
- `token`: An integer value representing the token type (from the token type enumeration)
- `tokstr`: A string representation of the token
- `intvalue`: Used to store the numeric value when the token is an integer literal (T_INTLIT)

Sources: [51_Arrays_pt2/defs.h:57-62]()

## Token Types

The compiler recognizes a comprehensive set of token types defined as an enumeration in `defs.h`:

```mermaid
flowchart TD
    T["Token Types"]
    
    T --> BO["Binary Operators"]
    T --> OO["Other Operators"]
    T --> TK["Type Keywords"]
    T --> OK["Other Keywords"]
    T --> ST["Structural Tokens"]
    
    BO --> BO1["T_ASSIGN, T_PLUS, T_MINUS, T_STAR, etc."]
    OO --> OO1["T_INC, T_DEC, T_INVERT, T_LOGNOT"]
    TK --> TK1["T_VOID, T_CHAR, T_INT, T_LONG"]
    OK --> OK1["T_IF, T_ELSE, T_WHILE, T_FOR, etc."]
    ST --> ST1["T_INTLIT, T_STRLIT, T_IDENT, T_SEMI, etc."]
```

The token types include:
- **Binary operators**: `T_ASSIGN`, `T_PLUS`, `T_MINUS`, `T_STAR`, `T_SLASH`, etc.
- **Other operators**: `T_INC`, `T_DEC`, `T_INVERT`, `T_LOGNOT`
- **Type keywords**: `T_VOID`, `T_CHAR`, `T_INT`, `T_LONG`
- **Other keywords**: `T_IF`, `T_ELSE`, `T_WHILE`, `T_FOR`, `T_RETURN`, etc.
- **Structural tokens**: `T_INTLIT`, `T_STRLIT`, `T_IDENT`, `T_SEMI`, parentheses, braces, etc.

Sources: [51_Arrays_pt2/defs.h:24-55]()

## Token Processing Flow

### Scanning Components and Workflow

The token system uses several key functions to convert input characters into tokens:

```mermaid
flowchart TD
    Source["Source Code"] --> next["next() - Get next character"]
    next --> putback["putback() - Return character to input"]
    next --> skip["skip() - Skip whitespace"]
    skip --> scan["scan() - Identify token"]
    
    scan --> scanint["scanint() - Parse integer literals"]
    scan --> scanident["scanident() - Parse identifiers"]
    scanident --> keyword["keyword() - Check for keywords"]
    
    scanint --> Token["Token Structure"]
    keyword --> Token
    scan --> Token
```

Sources: 
- [01_Scanner/scan.c:21-34]() - `next()` function
- [01_Scanner/scan.c:37-39]() - `putback()` function 
- [01_Scanner/scan.c:44-52]() - `skip()` function
- [01_Scanner/scan.c:72-111]() - `scan()` function

### Character Acquisition

The `next()` function reads characters one at a time from the input file:

```c
static int next(void) {
  int c;

  if (Putback) {        // Use the character put
    c = Putback;        // back if there is one
    Putback = 0;
    return c;
  }

  c = fgetc(Infile);    // Read from input file
  if ('\n' == c)
    Line++;             // Increment line count
  return c;
}
```

This function:
- First checks if there's a character in the "putback buffer" (`Putback`)
- If not, reads a character from the input file
- Tracks line numbers for error reporting
- Returns the character for further processing

Sources: [01_Scanner/scan.c:21-34]()

### Token Identification and Scanning Process

The main scanning process occurs in the `scan()` function, which:
1. Skips whitespace using `skip()`
2. Reads a character using `next()`
3. Determines the token type based on the character
4. Handles special cases (integers, identifiers, multi-character operators)
5. Returns the token information in a `struct token`

```mermaid
flowchart LR
    Input["Input Character"] --> scan["scan()"]
    
    scan --> EOF["EOF → T_EOF"]
    scan --> Plus["'+' → T_PLUS"]
    scan --> Minus["'-' → T_MINUS"]
    scan --> Star["'*' → T_STAR"]
    scan --> Slash["'/' → T_SLASH"]
    scan --> Digit["Digit → scanint() → T_INTLIT"]
    scan --> Alpha["Letter/Underscore → scanident() → keyword()/T_IDENT"]
    scan --> Other["Other → Process or Error"]
```

Sources: [01_Scanner/scan.c:72-111](), [10_For_Loops/scan.c:124-221]()

## Special Token Handling

### Integer Literals

Integer literals are sequences of digits that are converted to their numeric value by the `scanint()` function:

```mermaid
flowchart LR
    Input["Input: 123"] --> scanint["scanint()"]
    scanint -->|"Digit '1'"| Calc1["val = 0*10 + 1 = 1"]
    Calc1 -->|"Digit '2'"| Calc2["val = 1*10 + 2 = 12"]
    Calc2 -->|"Digit '3'"| Calc3["val = 12*10 + 3 = 123"]
    Calc3 --> Result["Token: T_INTLIT, intvalue=123"]
```

The function reads digits one at a time, accumulating the numeric value, and returns when it encounters a non-digit character, which gets "put back" for later processing.

Sources: [01_Scanner/scan.c:53-68]()

### Identifiers and Keywords

Identifiers (variable names, function names) are recognized by the `scanident()` function:

```mermaid
flowchart TD
    Input["Input Text"] --> scanident["scanident(): Read identifier characters"]
    scanident --> isKeyword["keyword(): Check if keyword"]
    
    isKeyword -->|"Yes"| KeywordToken["Return specific keyword token"]
    isKeyword -->|"No"| IdentToken["Return T_IDENT"]
```

The process:
1. `scanident()` reads a sequence of letters, digits, and underscores
2. The string is stored in a buffer
3. `keyword()` checks if the identifier matches a known keyword
4. If it's a keyword, the corresponding token type is returned
5. Otherwise, it's treated as a regular identifier (`T_IDENT`)

Sources:
- [06_Variables/scan.c:69-88]() - `scanident()` function
- [06_Variables/scan.c:94-106]() - `keyword()` function

### Multi-character Operators

The scanner handles multi-character operators (like `==`, `!=`, `<=`, `>=`) by reading an additional character when needed:

```mermaid
flowchart LR
    Input["First Character"] --> CheckNext["Check next character"]
    
    CheckNext -->|"'=' followed by '='"| Equal["T_EQ (==)"]
    CheckNext -->|"'!' followed by '='"| NotEqual["T_NE (!=)"]
    CheckNext -->|"'<' followed by '='"| LessEqual["T_LE (<=)"]
    CheckNext -->|"'>' followed by '='"| GreaterEqual["T_GE (>=)"]
    
    CheckNext -->|"'=' not followed by '='"| Assign["T_ASSIGN (=)"]
    CheckNext -->|"'<' not followed by '='"| Less["T_LT (<)"]
    CheckNext -->|"'>' not followed by '='"| Greater["T_GT (>)"]
```

The algorithm:
1. Detect a character that could start a multi-character operator
2. Read the next character
3. If it forms a valid multi-character operator, return the appropriate token
4. Otherwise, put back the second character and return the token for the single character

Sources: [07_Comparisons/scan.c:119-168](), [10_For_Loops/scan.c:124-221]()

## Token System in the Compiler Architecture

The Token System's role in the overall compiler architecture:

```mermaid
flowchart LR
    SourceCode["Source Code"] --> Scanner["Lexical Scanner (scan.c)"]
    Scanner --> TokenSystem["Token System"]
    TokenSystem --> Parser["Parser (expr.c, stmt.c, decl.c)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> SemanticAnalysis["Semantic Analysis"]
    SemanticAnalysis --> CodeGeneration["Code Generation"]
    
    subgraph "Token System Components"
        TokenStruct["Token Structure (struct token)"]
        TokenTypes["Token Types (enum)"]
        ScanFunctions["Scanning Functions"]
    end
```

Sources: High-level compiler architecture diagrams

## Token System Evolution

The token system expands throughout the compiler's development stages:

```mermaid
flowchart LR
    Stage1["01: Basic Math"] --> Stage2["05-06: Variables"]
    Stage2 --> Stage3["07-10: Control Flow"] 
    Stage3 --> Stage4["11-15: Functions & Types"]
    Stage4 --> Stage5["30-42: Advanced Features"]
    
    Stage1 -->|"T_PLUS, T_MINUS, T_STAR, T_SLASH, T_INTLIT"| Types["Token Type System"]
    Stage2 -->|"T_IDENT, T_ASSIGN, T_SEMI, T_INT, T_PRINT"| Types
    Stage3 -->|"T_EQ, T_NE, T_LT, T_GT, T_LE, T_GE, T_IF, T_ELSE, T_WHILE, T_FOR"| Types
    Stage4 -->|"Function and type tokens"| Types
    Stage5 -->|"Struct, union, enum tokens"| Types
```

The token system evolution:

1. **Basic Math (01)**: Simple tokens for operators and integer literals
2. **Variables (05-06)**: Added identifiers, assignment, and variable-related tokens
3. **Control Flow (07-10)**: Added comparison operators and control flow keywords
4. **Functions & Types (11-15)**: Added function-related tokens and basic types
5. **Advanced Features (30-42)**: Added tokens for complex language features

This progression shows how the token system forms the foundation for implementing increasingly complex language features.

Sources: [01_Scanner/scan.c](), [05_Statements/scan.c](), [06_Variables/scan.c](), [07_Comparisons/scan.c](), [08_If_Statements/scan.c](), [09_While_Loops/scan.c](), [10_For_Loops/scan.c]()

## Interface with the Parser

The parser receives tokens from the scanner and uses them to build the Abstract Syntax Tree:

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant Scanner as "Scanner (scan.c)"
    participant Parser as "Parser"
    participant AST as "AST Builder"
    
    Source->>Scanner: Characters
    loop Until EOF
        Scanner->>Scanner: next(), skip()
        Scanner->>Scanner: Identify token
        Scanner->>Parser: struct token
        Parser->>AST: Build AST nodes
    end
```

The token system provides a clean interface between the character-level processing of the scanner and the syntactic analysis of the parser, allowing each component to focus on its specific responsibilities.

Sources: Overall compiler structure

---

# Page: Language Features Implementation

# Language Features Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15_Pointers_pt1/Readme.md](15_Pointers_pt1/Readme.md)
- [16_Global_Vars/Readme.md](16_Global_Vars/Readme.md)
- [17_Scaling_Offsets/Readme.md](17_Scaling_Offsets/Readme.md)
- [18_Lvalues_Revisited/Readme.md](18_Lvalues_Revisited/Readme.md)
- [19_Arrays_pt1/Readme.md](19_Arrays_pt1/Readme.md)
- [20_Char_Str_Literals/Readme.md](20_Char_Str_Literals/Readme.md)
- [21_More_Operators/Readme.md](21_More_Operators/Readme.md)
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



This page provides an overview of how various language features are implemented in the ACWJ compiler. It covers the internal representation, parsing and code generation for key C language elements including types, variables, expressions, control flow, and complex data structures.

For information about the compiler's overall architecture and components, see [Compiler Architecture](#2).

## Type System

The compiler's type system represents both primitive and derived types using integer constants defined in the code.

**Type System Overview:**
```mermaid
flowchart TD
    subgraph "Type Representation"
        Primitive["Primitive Types<br>P_VOID, P_CHAR, P_INT, P_LONG"]
        Pointers["Pointer Types<br>P_VOIDPTR, P_CHARPTR, P_INTPTR, P_LONGPTR"]
        Composite["Composite Types<br>P_STRUCT, P_UNION"]
    end
    
    subgraph "Type Operations"
        pointer_to["pointer_to()<br>Convert type to pointer"]
        value_at["value_at()<br>Get type pointed to"]
        modify_type["modify_type()<br>Type checking and conversion"]
    end
    
    Primitive --> pointer_to
    pointer_to --> Pointers
    Pointers --> value_at
    value_at --> Primitive
    
    modify_type -- "Widening" --> A_WIDEN["A_WIDEN<br>Convert smaller type to larger"]
    modify_type -- "Scaling" --> A_SCALE["A_SCALE<br>Scale integer for pointer arithmetic"]
```

Type conversion is handled by the `modify_type()` function, which can widen a value (e.g., char to int) or scale it for pointer arithmetic. This function is crucial for type checking and ensuring type compatibility in expressions.

Sources:
- [defs.h:40-47]() - Type enum definitions
- [types.c:62-90]() - `pointer_to()` and `value_at()` functions
- [types.c:104-147]() - `modify_type()` function
- [15_Pointers_pt1/Readme.md:38-90]() - Type system for pointers

## Variables and Declarations

Variables are stored in the symbol table with information about their type, size, and storage class.

**Variable Declaration and Access:**
```mermaid
flowchart TD
    subgraph "Variable Declaration"
        var_declaration["var_declaration()<br>Parse variable declarations"]
        parse_type["parse_type()<br>Parse the type"]
        addglob["addglob()<br>Add global variable"]
        addlocl["addlocl()<br>Add local variable"]
    end
    
    subgraph "Symbol Table"
        Symtable["Symbol Table<br>Store variable information"]
        Globals["Global Variables<br>Stored at program start"]
        Locals["Local Variables<br>Stored on stack"]
        Parameters["Parameters<br>Passed to functions"]
    end
    
    subgraph "Variable Access"
        primary["primary()<br>Parse identifiers"]
        findsymbol["findsymbol()<br>Find variable in symbol table"]
        cgloadglob["cgloadglob()<br>Load global variable"]
        cgloadlocal["cgloadlocal()<br>Load local variable"]
    end
    
    var_declaration --> parse_type
    var_declaration -- "Global" --> addglob
    var_declaration -- "Local" --> addlocl
    
    addglob --> Globals
    addlocl --> Locals
    
    primary --> findsymbol
    findsymbol -- "Global" --> cgloadglob
    findsymbol -- "Local" --> cgloadlocal
```

Global variables are declared at the program level, while local variables are declared within functions. The `var_declaration()` function parses both types of declarations, calling `addglob()` or `addlocl()` depending on the context.

Sources:
- [decl.c:183-212]() - `var_declaration()` function
- [sym.c:99-106]() - `findsymbol()` function
- [cg.c:493-539]() - Load functions for globals and locals
- [16_Global_Vars/Readme.md:133-158]() - Global variable declaration
- [23_Local_Variables/Readme.md:183-212]() - Local variable implementation

## Expressions and Operators

Expressions are parsed using a recursive descent parser with operator precedence handling.

**Expression Parsing Overview:**
```mermaid
flowchart TD
    subgraph "Expression Parsing Functions"
        binexpr["binexpr()<br>Parse binary expressions"]
        prefix["prefix()<br>Parse unary expressions"]
        primary["primary()<br>Parse primary expressions"]
        postfix["postfix()<br>Parse postfix expressions"]
    end
    
    subgraph "AST Node Types"
        BinaryOps["Binary Operators<br>A_ADD, A_SUBTRACT, A_LOGOR, etc."]
        UnaryOps["Unary Operators<br>A_NEGATE, A_INVERT, A_LOGNOT, etc."]
        PrePostOps["Pre/Post Operators<br>A_PREINC, A_POSTDEC, etc."]
        Conversion["Type Conversion<br>A_WIDEN, A_SCALE, A_TOBOOL"]
    end
    
    subgraph "Type Checking"
        modify_type["modify_type()<br>Check type compatibility"]
        cgboolean["cgboolean()<br>Convert expression to boolean"]
    end
    
    binexpr --> BinaryOps
    prefix --> UnaryOps
    prefix --> PrePostOps
    primary --> Literal["Literals<br>A_INTLIT, A_STRLIT"]
    primary --> Variable["Variables<br>A_IDENT"]
    postfix --> PrePostOps
    
    binexpr -- "Check types" --> modify_type
    modify_type -- "Widen if needed" --> Conversion
    modify_type -- "Scale if needed" --> Conversion
    Conversion --> cgboolean
```

Binary operators like `+`, `-`, `*`, and `/` are parsed by `binexpr()`, which uses operator precedence to build the correct AST. Unary operators like `++`, `--`, `&`, and `*` are parsed by `prefix()`. Postfix operators are handled by `postfix()`.

Sources:
- [expr.c:238-298]() - `binexpr()` function
- [expr.c:191-226]() - `prefix()` function
- [expr.c:94-136]() - `primary()` function
- [21_More_Operators/Readme.md:93-101]() - Operator precedence tables
- [21_More_Operators/Readme.md:104-154]() - Binary operator implementation
- [21_More_Operators/Readme.md:166-214]() - Unary operator implementation

## Control Flow

Control flow statements include if, while, for, and switch statements.

**Control Flow Implementation:**
```mermaid
flowchart TD
    subgraph "Control Flow Parsing"
        if_statement["if_statement()<br>Parse if statements"]
        while_statement["while_statement()<br>Parse while loops"]
        for_statement["for_statement()<br>Parse for loops"]
        switch_statement["switch_statement()<br>Parse switch"]
    end
    
    subgraph "Code Generation"
        genIF["Generate IF code<br>Condition, true/false branches"]
        genWHILE["Generate WHILE code<br>Condition, loop body"]
        genFOR["Generate FOR code<br>Init, condition, increment, body"]
        genSWITCH["Generate SWITCH code<br>Case comparisons and jumps"]
        gen_logandor["gen_logandor()<br>Lazy evaluation for && and ||"]
    end
    
    subgraph "Assembly Structure"
        Labels["Labels<br>Mark code locations"]
        Jumps["Conditional Jumps<br>je, jne, jmp, etc."]
        CompareInstr["Comparison Instructions<br>cmp, test, etc."]
    end
    
    if_statement --> genIF
    while_statement --> genWHILE
    for_statement --> genFOR
    switch_statement --> genSWITCH
    
    genIF --> Labels
    genIF --> CompareInstr
    genIF --> Jumps
    
    genWHILE --> Labels
    genWHILE --> CompareInstr
    genWHILE --> Jumps
    
    genFOR --> Labels
    genFOR --> CompareInstr
    genFOR --> Jumps
    
    genSWITCH --> Labels
    genSWITCH --> CompareInstr
    genSWITCH --> Jumps
    
    gen_logandor --> Labels
    gen_logandor --> CompareInstr
    gen_logandor --> Jumps
```

Boolean expressions are converted to jumps using `cgboolean()`, which generates code to test a value and jump based on the result. Lazy evaluation is implemented for `&&` and `||` operators to ensure that the right operand is only evaluated if needed.

Sources:
- [stmt.c]() - Control flow statement parsing
- [cg.c:460-470]() - `cgboolean()` function
- [55_Lazy_Evaluation/Readme.md:62-104]() - Lazy evaluation implementation

## Arrays Implementation

Arrays are implemented as pointers to contiguous memory locations of the same type.

**Array Implementation:**
```mermaid
flowchart TD
    subgraph "Array Declaration"
        array_declaration["var_declaration()<br>With bracket syntax"]
        addglob["addglob()<br>S_ARRAY type, pointer_to(type)"]
        genglobsym["genglobsym()<br>Generate array space"]
    end
    
    subgraph "Array Access"
        array_access["array_access()<br>Parse array index syntax"]
        get_base["Get array base address<br>A_ADDR"]
        scale_index["Scale index by element size<br>A_SCALE"]
        add_offset["Add scaled index to base<br>A_ADD"]
        dereference["Dereference result<br>A_DEREF"]
    end
    
    array_declaration --> addglob
    addglob --> genglobsym
    
    array_access --> get_base
    array_access --> scale_index
    scale_index --> add_offset
    get_base --> add_offset
    add_offset --> dereference
```

Array declarations add a symbol of structural type S_ARRAY to the symbol table. The type is set to a pointer to the element type. Array accesses compute the address by scaling the index by the element size and adding to the base address.

Sources:
- [19_Arrays_pt1/Readme.md:183-212]() - Array declaration
- [19_Arrays_pt1/Readme.md:315-347]() - Array access implementation

## Structs and Unions

Structs and unions are implemented as composite types with members at specific offsets.

**Struct and Union Implementation:**
```mermaid
flowchart TD
    subgraph "Struct/Union Declaration"
        struct_declaration["struct_declaration()<br>Parse struct definition"]
        member_declaration["member_declaration()<br>Parse struct members"]
        calculate_offsets["Calculate member offsets<br>Contiguous for structs, overlapping for unions"]
    end
    
    subgraph "Member Access"
        member_access["member_access()<br>Parse dot or arrow syntax"]
        get_base["Get base address<br>A_ADDR or A_IDENT"]
        add_offset["Add member offset<br>A_ADD"]
        dereference["Dereference result<br>A_DEREF"]
    end
    
    subgraph "Symbol Table Storage"
        StructEntry["Struct entry<br>P_STRUCT type, member list"]
        MemberEntries["Member entries<br>Type, offset from base"]
        VariableEntry["Variable entry<br>P_STRUCT type, points to StructEntry"]
    end
    
    struct_declaration --> member_declaration
    member_declaration --> calculate_offsets
    struct_declaration --> StructEntry
    StructEntry --> MemberEntries
    
    member_access --> get_base
    member_access --> add_offset
    get_base --> add_offset
    add_offset --> dereference
    
    VariableEntry -- "References" --> StructEntry
```

Structs and unions are represented by symbol table entries with lists of members. Each member has a type and offset from the base of the struct. Member access is implemented by adding the member's offset to the base address and dereferencing the result.

Sources:
- [30_Design_Composites/Readme.md:312-415]() - Struct and union design
- [32_Struct_Access_pt1/Readme.md:99-175]() - Member access implementation

## Lvalues and Rvalues

The compiler distinguishes between lvalues (locations that can be assigned to) and rvalues (values that can be read).

**Lvalues and Rvalues Handling:**
```mermaid
flowchart TD
    subgraph "Expression Categories"
        Lvalue["Lvalue<br>Can be assigned to"]
        Rvalue["Rvalue<br>Can be read from"]
    end
    
    subgraph "AST Node Configuration"
        rvalueField["rvalue field<br>In ASTnode struct"]
        astTypes["AST node types<br>A_IDENT, A_DEREF, etc."]
    end
    
    subgraph "Code Generation"
        genAST["genAST()<br>Generate assembly code"]
        cgloadglob["cgloadglob()<br>Load variable value"]
        cgstorglob["cgstorglob()<br>Store to variable"]
        cgderef["cgderef()<br>Dereference pointer"]
        cgstorderef["cgstorderef()<br>Store through pointer"]
    end
    
    Lvalue -- "Used in expression" --> Rvalue
    
    astTypes -- "Marked with" --> rvalueField
    rvalueField -- "Determines code gen" --> genAST
    
    genAST -- "rvalue=1" --> cgloadglob
    genAST -- "rvalue=0" --> cgstorglob
    genAST -- "A_DEREF, rvalue=1" --> cgderef
    genAST -- "A_DEREF, rvalue=0" --> cgstorderef
```

The `rvalue` field in the AST node indicates whether a node represents an rvalue. This information is used to generate appropriate code, especially for operations like assignment that require an lvalue on the left side.

Sources:
- [18_Lvalues_Revisited/Readme.md:91-93]() - AST node rvalue field
- [18_Lvalues_Revisited/Readme.md:419-441]() - Code generation for lvalues and rvalues

## String and Character Literals

String literals are stored as global arrays of characters with a unique label. Character literals are treated as integer literals of type char.

**String Literal Implementation:**
```mermaid
flowchart TD
    subgraph "Scanning Phase"
        scanch["scanch()<br>Scan character with escape codes"]
        scanstr["scanstr()<br>Scan string into Text buffer"]
        T_STRLIT["T_STRLIT token<br>String stored in Text"]
    end
    
    subgraph "Parsing Phase"
        primary["primary()<br>Parse string literal token"]
        genglobstr["genglobstr()<br>Generate label for string"]
        A_STRLIT["A_STRLIT node<br>Type P_CHARPTR, label as value"]
    end
    
    subgraph "Code Generation"
        cgglobstr["cgglobstr()<br>Output string bytes"]
        cgloadglobstr["cgloadglobstr()<br>Load string address"]
        leaq["leaq instruction<br>Load effective address"]
    end
    
    scanch --> scanstr
    scanstr --> T_STRLIT
    T_STRLIT --> primary
    primary --> genglobstr
    genglobstr --> A_STRLIT
    A_STRLIT --> cgglobstr
    A_STRLIT --> cgloadglobstr
    cgloadglobstr --> leaq
```

The scanner recognizes string literals and handles escape sequences. String literals are stored as global arrays with a unique label, and the address is loaded when the string is used.

Sources:
- [20_Char_Str_Literals/Readme.md:31-122]() - Scanning character and string literals
- [20_Char_Str_Literals/Readme.md:219-237]() - Generating assembly for strings

## Function Declarations and Calls

Functions are defined with a return type, name, parameter list, and body. Function calls evaluate arguments and pass them according to the calling convention.

**Function Implementation:**
```mermaid
flowchart TD
    subgraph "Function Declaration"
        function_declaration["function_declaration()<br>Parse function definition"]
        param_declaration["param_declaration()<br>Parse parameters"]
        compound_statement["compound_statement()<br>Parse function body"]
    end
    
    subgraph "Stack Frame Management"
        cgfuncpreamble["cgfuncpreamble()<br>Function prologue<br>Push rbp, move rsp to rbp, adjust rsp"]
        cgresetlocals["cgresetlocals()<br>Reset local variable counter"]
        cggetlocaloffset["cggetlocaloffset()<br>Allocate stack space for locals"]
        cgfuncpostamble["cgfuncpostamble()<br>Function epilogue<br>Restore rsp, pop rbp, return"]
    end
    
    subgraph "Function Call"
        funccall["funccall()<br>Parse function call"]
        param_list["param_list()<br>Parse argument list"]
        cgcall["cgcall()<br>Generate call instruction"]
    end
    
    function_declaration --> param_declaration
    function_declaration --> cgresetlocals
    function_declaration --> cgfuncpreamble
    param_declaration -- "Uses" --> cggetlocaloffset
    compound_statement --> cgfuncpostamble
    
    funccall --> param_list
    param_list --> cgcall
```

Function declarations set up stack frames for local variables and parameters. Function calls evaluate arguments and pass them according to the calling convention.

Sources:
- [decl.c]() - Function declaration implementation
- [expr.c]() - Function call implementation
- [22_Design_Locals/Readme.md:250-274]() - Stack frame management
- [23_Local_Variables/Readme.md:194-206]() - Local variable offset calculation

## Enum Implementation

Enums are implemented as named integer constants stored in the symbol table.

**Enum Implementation:**
```mermaid
flowchart TD
    subgraph "Enum Declaration"
        enum_declaration["enum_declaration()<br>Parse enum definition"]
        enum_value["enum_value()<br>Parse enum constant"]
    end
    
    subgraph "Symbol Table Storage"
        P_ENUMLIST["P_ENUMLIST entry<br>Enum name"]
        P_ENUMVAL["P_ENUMVAL entries<br>Constant names and values"]
    end
    
    subgraph "Usage"
        IntLiteral["Treated as integer literals<br>In expressions"]
    end
    
    enum_declaration --> P_ENUMLIST
    enum_value --> P_ENUMVAL
    P_ENUMLIST -- "Associated with" --> P_ENUMVAL
    P_ENUMVAL --> IntLiteral
```

Enums define named integer constants that are stored in the symbol table. Enum values are treated as integer literals when used in expressions.

Sources:
- [30_Design_Composites/Readme.md:222-246]() - Enum design and implementation

## Type Checking and Conversion

Type checking and conversion ensure type compatibility in expressions and assignments.

**Type Checking and Conversion Process:**
```mermaid
flowchart TD
    subgraph "Type Operations"
        modify_type["modify_type()<br>Type checking and conversion"]
        inttype["inttype()<br>Check if type is integer"]
        ptrtype["ptrtype()<br>Check if type is pointer"]
    end
    
    subgraph "Conversion AST Nodes"
        A_WIDEN["A_WIDEN<br>Widen smaller integer type to larger"]
        A_SCALE["A_SCALE<br>Scale integer for pointer arithmetic"]
        A_TOBOOL["A_TOBOOL<br>Convert value to boolean (0 or 1)"]
    end
    
    subgraph "Assembly Generation"
        cgwiden["cgwiden()<br>Sign-extend value"]
        cgshl["cgshl()<br>Shift left (multiply by power of 2)"]
        cgmul["cgmul()<br>Multiply (for non-power-of-2 scaling)"]
        cgboolean["cgboolean()<br>Test value and set 0 or 1"]
    end
    
    modify_type -- "Needs widening" --> A_WIDEN
    modify_type -- "Needs scaling" --> A_SCALE
    
    inttype -- "Used by" --> modify_type
    ptrtype -- "Used by" --> modify_type
    
    A_WIDEN --> cgwiden
    A_SCALE -- "Power of 2" --> cgshl
    A_SCALE -- "Not power of 2" --> cgmul
    A_TOBOOL --> cgboolean
```

Type checking ensures type compatibility in expressions, assignments, and function calls. Conversions like widening (small to large integer) and scaling (for pointer arithmetic) are applied as needed.

Sources:
- [types.c:104-147]() - `modify_type()` function
- [17_Scaling_Offsets/Readme.md:104-147]() - Type compatibility implementation
- [21_More_Operators/Readme.md:325-341]() - Boolean conversion implementation

The ACWJ compiler implements a substantial subset of the C language through these components, providing a foundation for further extensions and optimizations as described in [What's Next?](#61).

Sources:
- [Readme.md:13-77]() - Incremental development of language features
- [61_What_Next/Readme.md:19-150]() - Future language feature considerations

---

# Page: Variables and Types

# Variables and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [37_Switch/cgn.c](37_Switch/cgn.c)
- [38_Dangling_Else/cgn.c](38_Dangling_Else/cgn.c)
- [39_Var_Initialisation_pt1/cgn.c](39_Var_Initialisation_pt1/cgn.c)
- [40_Var_Initialisation_pt2/Makefile](40_Var_Initialisation_pt2/Makefile)
- [40_Var_Initialisation_pt2/cgn.c](40_Var_Initialisation_pt2/cgn.c)
- [40_Var_Initialisation_pt2/defs.h](40_Var_Initialisation_pt2/defs.h)
- [40_Var_Initialisation_pt2/tests/runtestsn](40_Var_Initialisation_pt2/tests/runtestsn)
- [42_Casting/Makefile](42_Casting/Makefile)
- [42_Casting/cgn.c](42_Casting/cgn.c)
- [42_Casting/defs.h](42_Casting/defs.h)
- [42_Casting/tests/runtestsn](42_Casting/tests/runtestsn)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)

</details>



This page documents the variable and type system implemented in the ACWJ compiler. It covers how primitive types are represented, how variables are stored and accessed, and how type checking and conversion work. For information about composite types (structs, unions, and enums), see [Composite Types](#4.5).

## Type System Overview

The ACWJ compiler implements a type system that supports primitive types, pointers, arrays, structures, and unions. Each type is encoded in a way that efficiently represents both the base type and any level of indirection (pointers).

```mermaid
graph TD
    subgraph "Primitive Types"
        PVoid["P_VOID (16)"]
        PChar["P_CHAR (32)"]
        PInt["P_INT (48)"]
        PLong["P_LONG (64)"]
        PStruct["P_STRUCT (80)"]
        PUnion["P_UNION (96)"]
    end

    subgraph "Type Encoding"
        BaseType["Base Type (upper bits)"]
        PtrLevel["Pointer Level (lower 4 bits)"]
    end

    BaseType --- PtrLevel

    subgraph "Examples"
        Int["int: 48 (0x30)"]
        IntPtr["int*: 49 (0x31)"]
        CharPtrPtr["char**: 34 (0x22)"]
    end
```

Sources: [51_Arrays_pt2/defs.h:79-85]()

### Type Encoding

The compiler uses a clever bit encoding scheme for types:

- The upper bits (bits 4-7) represent the base type (P_VOID, P_CHAR, P_INT, etc.)
- The lower 4 bits (bits 0-3) represent the pointer level (0 = not a pointer, 1 = pointer, 2 = pointer-to-pointer, etc.)

This bit manipulation allows for efficient type operations:

| Operation | Implementation | Description |
|-----------|---------------|-------------|
| Get base type | `type & ~0xf` | Clear the lower 4 bits |
| Get pointer level | `type & 0xf` | Extract just the lower 4 bits |
| Create pointer to type | `type + 1` | Increment to increase pointer level |
| Get pointed-to type | `type - 1` | Decrement to decrease pointer level |
| Check if pointer | `(type & 0xf) > 0` | Check if pointer level is greater than 0 |

Sources: [51_Arrays_pt2/defs.h:79-85]()

### Primitive Type Sizes

Each primitive type has a specific size in memory:

| Type | Size (bytes) | Description |
|------|--------------|-------------|
| void | N/A | Used for functions with no return value |
| char | 1 | 8-bit character or small integer |
| int | 4 | 32-bit integer |
| long | 8 | 64-bit integer |
| pointer | 8 | Pointer to any type |

The `cgprimsize()` function determines the size of any type:

```mermaid
flowchart TD
    cgprimsize["cgprimsize(type)"]
    isPtr{"Is it a pointer?"}
    switch{"Which primitive?"}
    retPtr["Return 8 bytes"]
    retChar["Return 1 byte"]
    retInt["Return 4 bytes"]
    retLong["Return 8 bytes"]
    error["Error: Bad type"]
    
    cgprimsize --> isPtr
    isPtr -->|Yes| retPtr
    isPtr -->|No| switch
    switch -->|P_CHAR| retChar
    switch -->|P_INT| retInt
    switch -->|P_LONG| retLong
    switch -->|Other| error
```

Sources: [39_Var_Initialisation_pt1/cgn.c:26-41]()

## Variable Representation

Variables are represented using the symbol table structure (`struct symtable`), which contains all necessary information about the variable.

```mermaid
classDiagram
    class symtable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
        +int st_posn
        +int* initlist
        +struct symtable* next
        +struct symtable* member
    }
    
    symtable "1" --> "0..1" symtable : references types
    symtable "1" --> "0..1" symtable : next in list
    symtable "1" --> "0..1" symtable : member (for composite types)
```

Key fields in the symbol table entry:

- `name`: Variable identifier
- `type`: Type encoding (as described above)
- `ctype`: For struct/union types, points to their type definition
- `stype`: Structural type (S_VARIABLE, S_ARRAY, S_FUNCTION)
- `class`: Storage class (C_GLOBAL, C_LOCAL, C_PARAM, etc.)
- `size`: Total size in bytes
- `nelems`: Number of elements (for arrays) or parameters (for functions)
- `st_posn`: For locals, stack offset; for functions, end label
- `initlist`: Array of initial values (for global initialized variables)

Sources: [51_Arrays_pt2/defs.h:108-122]()

## Variable Storage Classes

The compiler supports different storage classes for variables:

| Storage Class | Description | Memory Location |
|---------------|-------------|-----------------|
| C_GLOBAL | Global variable | Data segment |
| C_LOCAL | Local variable | Stack frame |
| C_PARAM | Function parameter | Stack frame |
| C_EXTERN | External variable | External reference |
| C_STATIC | Static variable | Data segment |
| C_MEMBER | Struct/union member | Offset from base |

Sources: [51_Arrays_pt2/defs.h:93-104]()

### Memory Layout for Variables

```mermaid
flowchart TD
    subgraph "Memory Regions"
        TextSeg["Text Segment<br>(Code)"]
        DataSeg["Data Segment<br>(Global Variables)"]
        Stack["Stack<br>(Local Variables<br>& Parameters)"]
    end
    
    subgraph "Variable Allocation"
        GlobalAlloc["Global Variables<br>cgglobsym()"]
        LocalAlloc["Local Variables<br>newlocaloffset()"]
        ParamAlloc["Parameters<br>cgfuncpreamble()"]
    end
    
    GlobalAlloc -->|writes to| DataSeg
    LocalAlloc -->|allocates on| Stack
    ParamAlloc -->|sets up| Stack
    
    subgraph "Function Stack Frame"
        RetAddr["Return Address"]
        SavedBP["Saved Base Pointer"]
        Params["Parameters"]
        Locals["Local Variables"]
    end
```

Sources: [39_Var_Initialisation_pt1/cgn.c:165-205](), [39_Var_Initialisation_pt1/cgn.c:520-570]()

## Variable Allocation

### Global Variable Allocation

Global variables are allocated in the data segment using the `cgglobsym()` function:

1. The function determines the size of the variable
2. It generates the necessary assembly directives (.data segment)
3. It defines a global label with the variable's name
4. It allocates space according to the type size (db, dd, dq directives)
5. For initialized variables, it includes the initial values in the allocation

```mermaid
flowchart TD
    cgglobsym["cgglobsym(struct symtable *node)"]
    checkType["Determine type and size"]
    genLabel["Generate global label"]
    isArray{"Is it an array?"}
    allocSpace["Allocate space<br>based on type size"]
    hasInit{"Has initialization?"}
    genInit["Generate initialized data"]
    genZero["Generate zeros"]
    
    cgglobsym --> checkType
    checkType --> genLabel
    genLabel --> isArray
    isArray -->|Yes| allocSpace
    isArray -->|No| allocSpace
    allocSpace --> hasInit
    hasInit -->|Yes| genInit
    hasInit -->|No| genZero
```

Sources: [40_Var_Initialisation_pt2/cgn.c:521-578]()

### Local Variable Allocation

Local variables are allocated on the stack during function entry:

1. The `cgfuncpreamble()` function sets up the stack frame
2. The `newlocaloffset()` function calculates the offset for each local variable
3. The stack pointer is adjusted to allocate space for all locals
4. Variables are accessed via offsets from the base pointer (rbp)

```mermaid
flowchart TD
    funcPreamble["cgfuncpreamble()"]
    setupFrame["Set up stack frame<br>Save rbp, set rbp=rsp"]
    allocParams["Allocate space for parameters"]
    allocLocals["Allocate space for locals<br>using newlocaloffset()"]
    alignStack["Align stack pointer"]
    
    funcPreamble --> setupFrame
    setupFrame --> allocParams
    allocParams --> allocLocals
    allocLocals --> alignStack
    
    newlocaloffset["newlocaloffset(type)"]
    calcSize["Calculate size needed"]
    updateOffset["Update localOffset"]
    returnPos["Return negative offset"]
    
    newlocaloffset --> calcSize
    calcSize --> updateOffset
    updateOffset --> returnPos
```

Sources: [39_Var_Initialisation_pt1/cgn.c:76-82](), [39_Var_Initialisation_pt1/cgn.c:165-205]()

## Variable Access

The compiler generates different code for accessing variables based on their storage class and type.

### Loading Variables

```mermaid
flowchart TD
    varAccess["Variable Access"]
    storageClass{"Storage Class?"}
    
    varAccess --> storageClass
    
    storageClass -->|Global| loadGlob["cgloadglob()"]
    storageClass -->|Local| loadLocal["cgloadlocal()"]
    storageClass -->|Via Pointer| deref["cgderef()"]
    
    loadGlob --> checkType1["Check type"]
    loadLocal --> checkType2["Check type"]
    deref --> checkType3["Check type"]
    
    checkType1 -->|char| charLoad["movzx (zero extend)"]
    checkType1 -->|int| intLoad["movsx (sign extend)"]
    checkType1 -->|long/ptr| longLoad["mov (64-bit)"]
    
    checkType2 -->|char| charLoadL["movzx (zero extend)"]
    checkType2 -->|int| intLoadL["movsx (sign extend)"]
    checkType2 -->|long/ptr| longLoadL["mov (64-bit)"]
    
    checkType3 -->|char| charLoadP["movzx (zero extend)"]
    checkType3 -->|int| intLoadP["movsx (sign extend)"]
    checkType3 -->|long/ptr| longLoadP["mov (64-bit)"]
```

Sources: [39_Var_Initialisation_pt1/cgn.c:229-275](), [39_Var_Initialisation_pt1/cgn.c:281-329](), [39_Var_Initialisation_pt1/cgn.c:709-730]()

### Storing Variables

```mermaid
flowchart TD
    varStore["Variable Store"]
    storageClass{"Storage Class?"}
    
    varStore --> storageClass
    
    storageClass -->|Global| storeGlob["cgstorglob()"]
    storageClass -->|Local| storeLocal["cgstorlocal()"]
    storageClass -->|Via Pointer| storeDeref["cgstorderef()"]
    
    storeGlob --> checkType1["Check type"]
    storeLocal --> checkType2["Check type"]
    storeDeref --> checkType3["Check type"]
    
    checkType1 -->|char| charStore["Store byte"]
    checkType1 -->|int| intStore["Store dword"]
    checkType1 -->|long/ptr| longStore["Store qword"]
    
    checkType2 -->|char| charStoreL["Store byte"]
    checkType2 -->|int| intStoreL["Store dword"]
    checkType2 -->|long/ptr| longStoreL["Store qword"]
    
    checkType3 -->|char| charStoreP["Store byte"]
    checkType3 -->|int| intStoreP["Store dword"]
    checkType3 -->|long/ptr| longStoreP["Store qword"]
```

Sources: [39_Var_Initialisation_pt1/cgn.c:482-497](), [39_Var_Initialisation_pt1/cgn.c:500-518](), [39_Var_Initialisation_pt1/cgn.c:733-750]()

## Type Checking and Conversion

The compiler performs type checking during expression evaluation and applies conversions when necessary.

### Type Widening

When operations involve different types, the compiler automatically widens values to ensure proper calculations:

- char → int → long (for arithmetic operations)
- Pointer arithmetic is scaled based on the pointed-to type's size

The `cgwiden()` function handles the code generation for widening operations:

```mermaid
flowchart TD
    expression["Expression Evaluation"]
    typeCheck["Type Checking"]
    needsWidening{"Needs Widening?"}
    insertWidenNode["Insert A_WIDEN node"]
    continue["Continue Processing"]
    
    expression --> typeCheck
    typeCheck --> needsWidening
    needsWidening -->|Yes| insertWidenNode
    needsWidening -->|No| continue
    insertWidenNode --> continue
    
    subgraph "Widening Rules"
        direction LR
        charToInt["char → int"]
        intToLong["int → long"]
        scalePtr["Scale pointer arithmetic"]
    end
```

Sources: [39_Var_Initialisation_pt1/cgn.c:667-673]()

### Pointer Operations

Pointer arithmetic is special because it needs to scale the offset based on the size of the pointed-to type:

1. Get the pointed-to type using `value_at(type)`
2. Get the size of that type using `cgprimsize()`
3. Scale the offset by that size

```mermaid
flowchart TD
    ptrArith["Pointer Arithmetic"]
    getPointedType["Get pointed-to type<br>value_at(type)"]
    getSize["Get size of type<br>cgprimsize()"]
    scaleIndex["Scale index by size<br>A_SCALE node"]
    generateAdd["Generate addition"]
    
    ptrArith --> getPointedType
    getPointedType --> getSize
    getSize --> scaleIndex
    scaleIndex --> generateAdd
```

Sources: [39_Var_Initialisation_pt1/cgn.c:709-730]()

## Variable Initialization

Variables can be initialized at declaration time. The initialization method depends on the storage class:

### Global Variable Initialization

For global variables, initialization values are stored in the `initlist` array and encoded directly in the data segment:

```mermaid
flowchart TD
    globalInit["Global Variable Initialization"]
    parseInit["Parse initializer values"]
    storeInSymtab["Store in initlist[] array"]
    genData["Generate data directives<br>in cgglobsym()"]
    
    globalInit --> parseInit
    parseInit --> storeInSymtab
    storeInSymtab --> genData
    
    subgraph "Data Types"
        charInit["db directive (1 byte)"]
        intInit["dd directive (4 bytes)"]
        longInit["dq directive (8 bytes)"]
        strInit["dq L<label> (string pointer)"]
    end
    
    genData --> charInit
    genData --> intInit
    genData --> longInit
    genData --> strInit
```

Sources: [40_Var_Initialisation_pt2/cgn.c:521-578]()

### Local Variable Initialization

For local variables, initialization is done through assignment statements generated at the start of the function.

## Memory Alignment

The compiler ensures proper memory alignment for different types using the `cgalign()` function:

```mermaid
flowchart TD
    cgalign["cgalign(type, offset, direction)"]
    checkType{"What type?"}
    charAlign["Return offset (no alignment needed)"]
    intLongAlign["Align to 4-byte boundary"]
    calculate["Calculate aligned offset"]
    
    cgalign --> checkType
    checkType -->|char| charAlign
    checkType -->|int/long/pointer| intLongAlign
    intLongAlign --> calculate
```

This ensures efficient memory access by aligning variables according to their size:
- `char` variables can be at any byte offset
- `int`, `long`, and pointers are aligned on 4-byte boundaries

Sources: [39_Var_Initialisation_pt1/cgn.c:43-69]()

## Summary

The ACWJ compiler implements a robust variable and type system that supports:

- Primitive types (void, char, int, long)
- Pointers with any level of indirection
- Global and local variables
- Proper type checking and conversion
- Efficient code generation for variable access
- Variable initialization
- Memory alignment for optimal performance

This system provides the foundation for implementing more complex language features like arrays, structures, and functions.

Sources: [51_Arrays_pt2/defs.h:79-122](), [39_Var_Initialisation_pt1/cgn.c:26-750]()

---

# Page: Control Flow Structures

# Control Flow Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00_Introduction/Readme.md](00_Introduction/Readme.md)
- [02_Parser/Readme.md](02_Parser/Readme.md)
- [03_Precedence/Readme.md](03_Precedence/Readme.md)
- [03_Precedence/expr2.c](03_Precedence/expr2.c)
- [04_Assembly/Makefile](04_Assembly/Makefile)
- [04_Assembly/Readme.md](04_Assembly/Readme.md)
- [04_Assembly/cgn.c](04_Assembly/cgn.c)
- [05_Statements/Makefile](05_Statements/Makefile)
- [05_Statements/Readme.md](05_Statements/Readme.md)
- [05_Statements/cgn.c](05_Statements/cgn.c)
- [06_Variables/Makefile](06_Variables/Makefile)
- [06_Variables/Readme.md](06_Variables/Readme.md)
- [06_Variables/cgn.c](06_Variables/cgn.c)
- [07_Comparisons/Makefile](07_Comparisons/Makefile)
- [07_Comparisons/Readme.md](07_Comparisons/Readme.md)
- [07_Comparisons/cgn.c](07_Comparisons/cgn.c)
- [08_If_Statements/Makefile](08_If_Statements/Makefile)
- [08_If_Statements/Readme.md](08_If_Statements/Readme.md)
- [08_If_Statements/cgn.c](08_If_Statements/cgn.c)
- [09_While_Loops/Readme.md](09_While_Loops/Readme.md)
- [10_For_Loops/Readme.md](10_For_Loops/Readme.md)
- [11_Functions_pt1/Readme.md](11_Functions_pt1/Readme.md)
- [12_Types_pt1/Makefile](12_Types_pt1/Makefile)
- [12_Types_pt1/Readme.md](12_Types_pt1/Readme.md)
- [12_Types_pt1/cgn.c](12_Types_pt1/cgn.c)
- [12_Types_pt1/tests/mktestsn](12_Types_pt1/tests/mktestsn)
- [12_Types_pt1/types.c](12_Types_pt1/types.c)
- [13_Functions_pt2/Readme.md](13_Functions_pt2/Readme.md)

</details>



This page documents the control flow structures implemented in the ACWJ compiler, including IF statements, WHILE loops, and FOR loops. These structures allow for conditional execution and repeated execution of code blocks based on specified conditions.

The compiler implements these control flow structures by parsing their syntax, building appropriate Abstract Syntax Tree (AST) nodes, and generating assembly code with conditional jumps and labels to control execution flow.

## Overview of Control Flow Mechanisms

Control flow in the ACWJ compiler is handled through a combination of:

1. Comparison operations to evaluate conditions
2. AST nodes specific to control structures (A_IF, A_WHILE, A_GLUE)
3. Assembly labels and jumps to redirect execution flow

```mermaid
flowchart TD
    subgraph "Control Flow Mechanism"
        ComparisonOps["Comparison Operators"]
        AST["AST Representation"]
        Assembly["Assembly Generation"]
        
        ComparisonOps --> AST
        AST --> Assembly
    end
    
    subgraph "Comparison Operations"
        CompEQ["A_EQ (==)"]
        CompNE["A_NE (!=)"]
        CompLT["A_LT (<)"]
        CompGT["A_GT (>)"]
        CompLE["A_LE (<=)"]
        CompGE["A_GE (>=)"]
    end
    
    subgraph "AST Nodes"
        IF["A_IF"]
        WHILE["A_WHILE"]
        GLUE["A_GLUE"]
    end
    
    subgraph "Assembly Constructs"
        Labels["Labels"]
        Jumps["Unconditional Jumps"]
        CondJumps["Conditional Jumps"]
    end
    
    ComparisonOps --- CompEQ & CompNE & CompLT & CompGT & CompLE & CompGE
    AST --- IF & WHILE & GLUE
    Assembly --- Labels & Jumps & CondJumps
```

Sources: [07_Comparisons/Readme.md](), [08_If_Statements/Readme.md](), [09_While_Loops/Readme.md]()

## Comparison Operators

Before implementing control flow structures, the compiler first implemented comparison operators since these form the foundation for conditional execution.

### Comparison Types

The compiler supports six comparison operators:

| Operator | Token | AST Node | Description |
|----------|-------|----------|-------------|
| `==`     | T_EQ  | A_EQ     | Equal to |
| `!=`     | T_NE  | A_NE     | Not equal to |
| `<`      | T_LT  | A_LT     | Less than |
| `>`      | T_GT  | A_GT     | Greater than |
| `<=`     | T_LE  | A_LE     | Less than or equal to |
| `>=`     | T_GE  | A_GE     | Greater than or equal to |

Sources: [07_Comparisons/Readme.md]()

### Assembly Generation for Comparisons

Comparisons in x86-64 assembly use the `cmpq` instruction followed by conditional set instructions (`sete`, `setne`, etc.). The compiler generates different code depending on whether the comparison is part of an expression or a control structure:

1. **In expressions**: Generate code to set a register to 1 (true) or 0 (false) based on the comparison
2. **In control structures**: Generate code to jump to a label based on the comparison

```mermaid
flowchart TD
    Compare["Compare Expression"]
    CheckParent["Check Parent Node"]
    InExpr["In Expression"]
    InControl["In Control Structure"]
    SetReg["Set Register to 0/1"]
    GenJump["Generate Conditional Jump"]
    
    Compare --> CheckParent
    CheckParent --> InExpr
    CheckParent --> InControl
    InExpr --> SetReg
    InControl --> GenJump
    
    SetReg --"Code Example"--> CodeSet["cmpq %r9, %r8\nsete %r9b\nandq $255,%r9"]
    GenJump --"Code Example"--> CodeJump["cmpq %r9, %r8\njne L1"]
```

Sources: [07_Comparisons/Readme.md:153-187](), [08_If_Statements/cgn.c:145-187]()

## IF Statements

IF statements allow conditional execution of code based on a boolean expression.

### IF Statement Syntax

The basic BNF grammar for IF statements in the compiler is:

```
if_statement: if_head
    |        if_head 'else' compound_statement
    ;

if_head: 'if' '(' true_false_expression ')' compound_statement  ;
```

Sources: [08_If_Statements/Readme.md:134-141]()

### AST Representation

The IF statement is represented as an A_IF AST node with three children:
- Left child: The condition expression
- Middle child: The compound statement to execute if the condition is true
- Right child: The optional compound statement to execute if the condition is false (ELSE branch)

```mermaid
flowchart TD
    IF[("A_IF")]
    Condition["Condition\n(Comparison)"]
    TrueBranch["True Branch\n(Compound Statement)"]
    FalseBranch["False Branch\n(Optional ELSE)"]
    
    IF --> Condition
    IF --> TrueBranch
    IF --> FalseBranch
    
    Condition --"Example"--> CondExample["A_LT\n(i < 10)"]
    TrueBranch --"Example"--> TrueExample["A_GLUE\n(Statements)"]
    FalseBranch --"Example"--> FalseExample["A_GLUE\n(Statements)"]
```

Sources: [08_If_Statements/Readme.md:295-337]()

### Assembly Generation

The compiler generates assembly code for IF statements by:
1. Creating labels for the false branch and the end of the IF statement
2. Generating code for the condition with a conditional jump to the false label
3. Generating code for the true branch
4. If there's an ELSE clause:
   - Generate a jump to the end label
   - Generate the false label
   - Generate code for the false branch
   - Generate the end label
5. If there's no ELSE clause:
   - The false label is also the end label

```mermaid
flowchart TD
    GenLabels["Generate Labels\nLfalse, Lend"]
    GenCond["Generate Condition Code\nwith Jump to Lfalse"]
    GenTrue["Generate True Branch Code"]
    CheckElse{"Has ELSE?"}
    GenJumpToEnd["Generate Jump to Lend"]
    GenFalseLabel["Generate Lfalse Label"]
    GenFalse["Generate False Branch Code"]
    GenEndLabel["Generate Lend Label"]
    
    GenLabels --> GenCond
    GenCond --> GenTrue
    GenTrue --> CheckElse
    CheckElse --"Yes"--> GenJumpToEnd
    GenJumpToEnd --> GenFalseLabel
    GenFalseLabel --> GenFalse
    GenFalse --> GenEndLabel
    CheckElse --"No"--> GenFalseLabel
```

Example assembly output for a simple IF statement:

```assembly
    cmpq    %r9, %r8      # Compare condition
    jne     L1            # Jump to L1 if condition is false
    # True branch code here
    jmp     L2            # Jump to end
L1:
    # False branch code here (if any)
L2:
    # Code continues
```

Sources: [08_If_Statements/Readme.md:446-514]()

## WHILE Loops

WHILE loops allow repeated execution of a code block as long as a specified condition is true.

### WHILE Loop Syntax

The BNF grammar for WHILE loops is:

```
while_statement: 'while' '(' true_false_expression ')' compound_statement  ;
```

Sources: [09_While_Loops/Readme.md:39-43]()

### AST Representation

The WHILE statement is represented as an A_WHILE AST node with two children:
- Left child: The condition expression
- Right child: The compound statement to execute repeatedly

```mermaid
flowchart TD
    WHILE[("A_WHILE")]
    Condition["Condition\n(Comparison)"]
    Body["Loop Body\n(Compound Statement)"]
    
    WHILE --> Condition
    WHILE --> Body
    
    Condition --"Example"--> CondExample["A_LE\n(i <= 10)"]
    Body --"Example"--> BodyExample["A_GLUE\n(Statements)"]
```

Sources: [09_While_Loops/Readme.md:70]()

### Assembly Generation

The compiler generates assembly code for WHILE loops by:
1. Creating labels for the start and end of the loop
2. Generating the start label
3. Generating code for the condition with a conditional jump to the end label if false
4. Generating code for the loop body
5. Generating an unconditional jump back to the start label
6. Generating the end label

```mermaid
flowchart TD
    GenLabels["Generate Labels\nLstart, Lend"]
    GenStartLabel["Generate Lstart Label"]
    GenCond["Generate Condition Code\nwith Jump to Lend"]
    GenBody["Generate Loop Body Code"]
    GenJumpToStart["Generate Jump to Lstart"]
    GenEndLabel["Generate Lend Label"]
    
    GenLabels --> GenStartLabel
    GenStartLabel --> GenCond
    GenCond --> GenBody
    GenBody --> GenJumpToStart
    GenJumpToStart --> GenEndLabel
```

Example assembly output for a simple WHILE loop:

```assembly
L1:
    movq    i(%rip), %r8
    movq    $10, %r9
    cmpq    %r9, %r8       # Is i <= 10?
    jg      L2             # If i > 10, exit loop
    # Loop body code here
    jmp     L1             # Jump back to start
L2:
    # Code continues after loop
```

Sources: [09_While_Loops/Readme.md:86-113]()

## FOR Loops

FOR loops provide a more structured way to implement loops with initialization, condition checking, and post-loop operations.

### FOR Loop Syntax

The BNF grammar for FOR loops is:

```
for_statement: 'for' '(' preop_statement ';'
                        true_false_expression ';'
                        postop_statement ')' compound_statement  ;
```

Sources: [10_For_Loops/Readme.md:19-24]()

### AST Representation

The compiler doesn't use a dedicated AST node for FOR loops. Instead, it synthesizes a structure equivalent to:

```
preop_statement;
while (true_false_expression) {
  compound_statement;
  postop_statement;
}
```

This is represented in the AST as:

```mermaid
flowchart TD
    GLUE1[("A_GLUE")]
    Preop["Preop Statement"]
    WHILE[("A_WHILE")]
    Condition["Condition"]
    GLUE2[("A_GLUE")]
    Body["Loop Body"]
    Postop["Postop Statement"]
    
    GLUE1 --> Preop
    GLUE1 --> WHILE
    WHILE --> Condition
    WHILE --> GLUE2
    GLUE2 --> Body
    GLUE2 --> Postop
    
    Preop --"Example"--> PreopEx["A_ASSIGN\n(i = 1)"]
    Condition --"Example"--> CondEx["A_LE\n(i <= 10)"]
    Body --"Example"--> BodyEx["Compound Statement"]
    Postop --"Example"--> PostopEx["A_ASSIGN\n(i = i + 1)"]
```

Sources: [10_For_Loops/Readme.md:73-86](), [10_For_Loops/Readme.md:229-237]()

### Assembly Generation

Since the FOR loop is represented as a combination of existing AST node types (A_GLUE and A_WHILE), the assembly generation follows the same pattern as for those nodes:

1. Generate code for the preop statement
2. Generate a label for the loop start
3. Generate code for the condition with a conditional jump to the end if false
4. Generate code for the loop body
5. Generate code for the postop statement
6. Generate an unconditional jump back to the start label
7. Generate the end label

Example assembly output for a simple FOR loop (`for (i=1; i <= 10; i= i+1)`):

```assembly
    movq    $1, %r8
    movq    %r8, i(%rip)    # i = 1
L1:
    movq    i(%rip), %r8
    movq    $10, %r9
    cmpq    %r9, %r8        # Is i <= 10?
    jg      L2              # If i > 10, exit loop
    # Loop body code here
    movq    i(%rip), %r8
    movq    $1, %r9
    addq    %r8, %r9        # i = i + 1
    movq    %r9, i(%rip)
    jmp     L1              # Jump back to start
L2:
    # Code continues after loop
```

Sources: [10_For_Loops/Readme.md:282-299]()

## Code Generation Implementation

The compiler uses several important functions to generate assembly code for control flow structures:

### Label Generation

```c
static int label(void) {
  static int id = 1;
  return (id++);
}
```

This function generates unique label numbers used in assembly output.

### Comparison and Jump Generation

The `cgcompare_and_jump` function in `cg.c` generates assembly code to compare two registers and conditionally jump if the comparison is false:

```c
int cgcompare_and_jump(int ASTop, int r1, int r2, int label) {
  // Check that the AST operation is a comparison
  // Generate comparison and conditional jump
  fprintf(Outfile, "\tcmpq\t%s, %s\n", reglist[r1], reglist[r2]);
  fprintf(Outfile, "\t%s\tL%d\n", invcmplist[ASTop - A_EQ], label);
  freeall_registers();
  return (NOREG);
}
```

Sources: [08_If_Statements/cgn.c:176-187]()

### Control Structure Code Generation

Each control structure has a dedicated function for generating its assembly code:

- `genIFAST`: Generates code for IF statements
- `genWHILE`: Generates code for WHILE loops

FOR loops don't need a dedicated function since they're represented using existing AST nodes.

```mermaid
flowchart TD
    genAST["genAST()\nGeneral AST Traversal"]
    genIF["genIFAST()\nIF Statement Generation"]
    genWHILE["genWHILE()\nWHILE Loop Generation"]
    cgLabel["cglabel()\nLabel Generation"]
    cgJump["cgjump()\nUnconditional Jump"]
    cgCompJump["cgcompare_and_jump()\nConditional Jump"]
    
    genAST --> genIF
    genAST --> genWHILE
    genIF --> cgLabel & cgJump & cgCompJump
    genWHILE --> cgLabel & cgJump & cgCompJump
```

Sources: [08_If_Statements/Readme.md:446-514](), [09_While_Loops/Readme.md:86-113]()

## Summary

The ACWJ compiler implements control flow structures through a combination of:

1. AST nodes to represent the structure of control flow
2. Assembly labels to mark positions in the code
3. Conditional and unconditional jumps to control execution flow

These elements work together to implement IF statements, WHILE loops, and FOR loops, allowing the compiler to translate high-level control structures into executable assembly code.

The approach follows these general steps:
1. Parse the control structure syntax
2. Build an appropriate AST representation
3. Generate assembly code with labels and jumps
4. Use comparison operations to control the flow of execution

---

# Page: Functions

# Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00_Introduction/Readme.md](00_Introduction/Readme.md)
- [04_Assembly/Readme.md](04_Assembly/Readme.md)
- [05_Statements/Readme.md](05_Statements/Readme.md)
- [11_Functions_pt1/Readme.md](11_Functions_pt1/Readme.md)
- [13_Functions_pt2/Readme.md](13_Functions_pt2/Readme.md)
- [57_Mop_up_pt3/Makefile](57_Mop_up_pt3/Makefile)
- [57_Mop_up_pt3/cgn.c](57_Mop_up_pt3/cgn.c)
- [57_Mop_up_pt3/defs.h](57_Mop_up_pt3/defs.h)
- [57_Mop_up_pt3/tests/nasmext.inc](57_Mop_up_pt3/tests/nasmext.inc)
- [57_Mop_up_pt3/tests/runtestsn](57_Mop_up_pt3/tests/runtestsn)

</details>



This document describes the implementation of functions in the ACWJ compiler, covering function declarations, function calls, parameter passing, and return value handling. If you're looking for information about control flow structures, see [Control Flow Structures](#4.2).

## Overview

The ACWJ compiler supports C-style functions with return values, parameters, and local variables. Functions follow the x86-64 calling convention, allowing for interoperability with other C code. The compiler handles:

- Function declarations with various return types
- Function calls with up to multiple parameters
- Parameter passing via registers and stack
- Return value handling in various types
- Stack frame management for local variables

The implementation has evolved incrementally, with functions being one of the more complex features in the compiler.

**Function Declaration Syntax**:
```
function_declaration: type identifier '(' parameter_list ')' compound_statement
```

**Function Call Syntax**:
```
function_call: identifier '(' expression_list ')'
```

Sources: [11_Functions_pt1/Readme.md](), [13_Functions_pt2/Readme.md]()

## Function Declaration and Definition

Functions are declared with a return type, name, parameter list, and a compound statement body. The function information is stored in the symbol table, including its name, type, structural type (S_FUNCTION), and an end label for generating returns.

### Function Declaration Process

```mermaid
flowchart TD
    subgraph "Function Declaration Flow"
        Parse["Parse Declaration\nfunction_declaration()"] --> CheckType["Check Return Type\nP_VOID, P_CHAR, P_INT, P_LONG"]
        CheckType --> ParseName["Parse Function Name"]
        ParseName --> AddSymbol["Add to Symbol Table\naddglob()"]
        AddSymbol --> ParseParams["Parse Parameters"]
        ParseParams --> ParseBody["Parse Function Body\ncompound_statement()"]
        ParseBody --> CheckReturn["Validate Return\n(required for non-void)"]
        CheckReturn --> GenCode["Generate Assembly Code"]
    end
```

When a function is declared, the compiler:

1. Parses the return type (void, char, int, long)
2. Stores the function name in the symbol table
3. Parses the parameter list
4. Records the function's end label for return statements
5. Parses the function body as a compound statement
6. For non-void functions, ensures the last statement is a return

The function is represented in the AST as an `A_FUNCTION` node with the compound statement as its child.

Sources: [57_Mop_up_pt3/cgn.c:215-256](), [57_Mop_up_pt3/defs.h:73-77]()

## Parameter Handling

The compiler supports multiple function parameters, passing them according to the x86-64 calling convention:

- First 6 parameters are passed in registers (RDI, RSI, RDX, RCX, R8, R9)
- Additional parameters are passed on the stack
- Parameters are copied to local stack positions at function entry

```mermaid
flowchart LR
    subgraph "Parameter Passing"
        direction TB
        Args["Function Arguments"]
        Args --> FirstSix["First 6 Args\nStored in Registers"]
        Args --> Remaining["Remaining Args\nPushed on Stack"]
        
        FirstSix --> RegList["Register List:\nrdi, rsi, rdx, rcx, r8, r9"]
        
        subgraph "Function Entry"
            CopyToLocal["Copy Register Parameters\nto Local Stack Positions"]
        end
        
        FirstSix --> CopyToLocal
    end
```

The parameter copying is performed in the function preamble (lines 234-243 in cgn.c):

```c
// Copy any in-register parameters to the stack, up to six of them
// The remaining parameters are already on the stack
for (parm = sym->member, cnt = 1; parm != NULL; parm = parm->next, cnt++) {
  if (cnt > 6) {
    parm->st_posn = paramOffset;
    paramOffset += 8;
  } else {
    parm->st_posn = newlocaloffset(parm->size);
    cgstorlocal(paramReg--, parm);
  }
}
```

Sources: [57_Mop_up_pt3/cgn.c:215-250](), [57_Mop_up_pt3/cgn.c:90-96]()

## Function Calls

Function calls are parsed in `funccall()` which builds an `A_FUNCCALL` AST node. The code generator then handles the call mechanics.

### Function Call Process

```mermaid
flowchart TD
    subgraph "Function Call Process"
        Start["Parse Function Call\nfunccall()"] --> FindSymbol["Find in Symbol Table\nfindglob()"]
        FindSymbol --> ParseArgs["Parse Arguments"]
        ParseArgs --> PrepArgs["Prepare Arguments\ncgcopyarg()"]
        PrepArgs --> GenCall["Generate Call\ncgcall()"]
        GenCall --> GetReturn["Get Return Value\nfrom RAX"]
    end
```

When generating code for function calls:

1. Arguments are evaluated and prepared in reverse order
2. First 6 arguments are placed in registers
3. Additional arguments are pushed onto the stack
4. The function is called with the `call` instruction
5. The return value is retrieved from RAX

The key code for function calls is in cgcall() (lines 505-523):

```c
// Call the function
fprintf(Outfile, "\tcall\t%s\n", sym->name);

// Remove any arguments pushed on the stack
if (numargs > 6) 
  fprintf(Outfile, "\tadd\trsp, %d\n", 8 * (numargs - 6));
// Unspill all the registers
unspill_all_regs();
// Get a new register and copy the return value into it
outr = alloc_register();
fprintf(Outfile, "\tmov\t%s, rax\n", reglist[outr]);
```

Sources: [57_Mop_up_pt3/cgn.c:505-523](), [57_Mop_up_pt3/cgn.c:525-543]()

## Return Values

The compiler handles return values through the `A_RETURN` AST node. Return statements are checked to ensure they match the function's return type, with automatic type conversion (widening) where necessary.

```mermaid
flowchart TD
    subgraph "Return Value Handling"
        ParseReturn["Parse Return\nreturn_statement()"] --> CheckType["Check Return Type\ntype_compatible()"]
        CheckType --> Widen["Widen if Needed\nA_WIDEN"]
        Widen --> GenReturn["Generate Return Code\ncgreturn()"]
        GenReturn --> CopyToRAX["Copy to RAX\n(type-specific)"]
        CopyToRAX --> JumpToEnd["Jump to Function End\nsym->st_endlabel"]
    end
```

Return type checking ensures:
- Void functions can't return a value
- Non-void functions must return a compatible value
- The last statement in a non-void function must be a return

The type-specific return generation handles:
- `char` values (1 byte)
- `int` values (4 bytes)
- `long` values (8 bytes)
- Pointer values (8 bytes)

Code for generating return values (lines 723-748):

```c
// Generate code to return a value from a function
void cgreturn(int reg, struct symtable *sym) {
  // Only return a value if we have a value to return
  if (reg != NOREG) {
    // Deal with pointers here as we can't put them in
    // the switch statement
    if (ptrtype(sym->type))
      fprintf(Outfile, "\tmov\trax, %s\n", reglist[reg]);
    else {
      // Generate code depending on the function's type
      switch (sym->type) {
        case P_CHAR:
          fprintf(Outfile, "\tmovzx\teax, %s\n", breglist[reg]);
          break;
        case P_INT:
          fprintf(Outfile, "\tmov\teax, %s\n", dreglist[reg]);
          break;
        case P_LONG:
          fprintf(Outfile, "\tmov\trax, %s\n", reglist[reg]);
          break;
        default:
          fatald("Bad function type in cgreturn:", sym->type);
      }
    }
  }
  cgjump(sym->st_endlabel);
}
```

Sources: [57_Mop_up_pt3/cgn.c:723-749](), [13_Functions_pt2/Readme.md:215-264]()

## Stack Frame Management

Each function creates a stack frame to manage local variables and preserve registers. The compiler generates code to set up and tear down this frame.

### Stack Frame Structure

```mermaid
flowchart TB
    subgraph "Stack Frame Layout (High to Low Address)"
        direction TB
        RetAddr["Return Address"]
        SavedRBP["Saved RBP"]
        Params["Parameters 7+"]
        Locals["Local Variables\n(negative offsets from RBP)"]
        Temp["Temporary Space"]
    end
    
    subgraph "Function Prologue/Epilogue"
        direction LR
        Prologue["Function Prologue:\n- Save RBP\n- Set RBP to RSP\n- Allocate Stack Space"]
        Epilogue["Function Epilogue:\n- Free Stack Space\n- Restore RBP\n- Return"]
    end
```

The function preamble sets up the stack frame by:
1. Saving the old base pointer (RBP)
2. Setting the new base pointer to the current stack pointer
3. Allocating space for local variables
4. Aligning the stack to a 16-byte boundary

The function postamble cleans up by:
1. Freeing the allocated stack space
2. Restoring the old base pointer
3. Returning to the caller

Key code for the function preamble (lines 228-255):

```c
// Output the function start, save the rsp and rbp
if (sym->class == C_GLOBAL)
  fprintf(Outfile, "\tglobal\t%s\n", name);
fprintf(Outfile,
      "%s:\n" "\tpush\trbp\n"
      "\tmov\trbp, rsp\n", name);

// Copy any in-register parameters to the stack, up to six of them
// ...

// Align the stack pointer to be a multiple of 16
// less than its previous value
stackOffset = (localOffset + 15) & ~15;
fprintf(Outfile, "\tadd\trsp, %d\n", -stackOffset);
```

And for the function postamble (lines 259-263):

```c
// Print out a function postamble
void cgfuncpostamble(struct symtable *sym) {
  cglabel(sym->st_endlabel);
  fprintf(Outfile, "\tadd\trsp, %d\n", stackOffset);
  fputs("\tpop\trbp\n" "\tret\n", Outfile);
  freeall_registers(NOREG);
}
```

Sources: [57_Mop_up_pt3/cgn.c:215-256](), [57_Mop_up_pt3/cgn.c:259-264]()

## Register Usage

The compiler manages register usage during function calls, including:

1. Parameter registers (for passing arguments)
2. Return value register (RAX)
3. Temporary registers (for expression evaluation)

```mermaid
flowchart LR
    subgraph "Register Usage in Functions"
        direction TB
        
        subgraph "Parameter Registers"
            Param1["RDI (1st)"]
            Param2["RSI (2nd)"]
            Param3["RDX (3rd)"]
            Param4["RCX (4th)"]
            Param5["R8 (5th)"]
            Param6["R9 (6th)"]
        end
        
        subgraph "Return Value"
            RetReg["RAX"]
        end
        
        subgraph "General Purpose"
            GenRegs["R10, R11, R12, R13\n(Expression Evaluation)"]
        end
        
        Call["Function Call\ncgcall()"] --> Param1
        Call --> Param2
        Call --> Param3
        Call --> Param4
        Call --> Param5
        Call --> Param6
        
        RetStmt["Return Statement\ncgreturn()"] --> RetReg
        
        ExprEval["Expression Evaluation\ngenAST()"] --> GenRegs
    end
```

The compiler uses:
- A dedicated list of registers for parameters (lines 93-98)
- RAX for return values (lines 725-741)
- General purpose registers (R10-R13) for expression evaluation (lines 92-96)

The register allocation and management is handled by:
- `alloc_register()` for obtaining free registers
- `free_register()` for releasing used registers
- `freeall_registers()` for resetting register availability
- Register spilling when all registers are in use

Sources: [57_Mop_up_pt3/cgn.c:86-96](), [57_Mop_up_pt3/cgn.c:110-163]()

## Recursive Function Support

The compiler's register allocation and stack frame management enables recursive function calls. When a function calls itself:

1. The current register values are preserved (if necessary)
2. A new stack frame is created for the recursive call
3. Parameters are passed according to the calling convention
4. Return values are handled normally

The x86-64 calling convention enables recursion by design, with each function call creating a new stack frame that preserves the calling function's state.

Sources: [57_Mop_up_pt3/cgn.c:215-256](), [57_Mop_up_pt3/cgn.c:505-523]()

## Function Types and Type Checking

The compiler enforces type checking for function declarations, calls, and returns:

1. Function return types are verified against return statements
2. Non-void functions must return a value
3. Void functions cannot return a value
4. Function call arguments are type-checked against parameter declarations
5. Type conversions (widening) are applied where appropriate

The type system supports:
- `void` functions (no return value)
- `char` (1 byte)
- `int` (4 bytes)
- `long` (8 bytes)
- Pointer types (8 bytes)

Sources: [57_Mop_up_pt3/cgn.c:25-41](), [13_Functions_pt2/Readme.md:215-264]()

## Conclusion

The function implementation in the ACWJ compiler provides a solid foundation for a C-like language. It follows standard calling conventions, handles type checking, and manages stack frames appropriately. The implementation enables:

1. Function declarations with various return types
2. Function calls with multiple arguments
3. Type-safe return values
4. Local variable scoping
5. Interoperability with external C functions

This enables the compiler to handle non-trivial programs with modular structure and recursive algorithms.

---

# Page: Pointers and Arrays

# Pointers and Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [37_Switch/Readme.md](37_Switch/Readme.md)
- [41_Local_Var_Init/Readme.md](41_Local_Var_Init/Readme.md)
- [42_Casting/Readme.md](42_Casting/Readme.md)
- [46_Void_Functions/Readme.md](46_Void_Functions/Readme.md)
- [48_Static/Readme.md](48_Static/Readme.md)
- [50_Mop_up_pt1/Readme.md](50_Mop_up_pt1/Readme.md)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/Readme.md](51_Arrays_pt2/Readme.md)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)
- [52_Pointers_pt2/Readme.md](52_Pointers_pt2/Readme.md)
- [54_Reg_Spills/Readme.md](54_Reg_Spills/Readme.md)
- [58_Ptr_Increments/Readme.md](58_Ptr_Increments/Readme.md)
- [58_Ptr_Increments/gen.c](58_Ptr_Increments/gen.c)

</details>



This document describes the implementation of pointers and arrays in the ACWJ compiler. It covers how pointers and arrays are represented in the AST, their relationship to each other, pointer arithmetic with proper type scaling, array indexing, pointer dereferencing, and pointer increments/decrements. For information about composite types like structs and unions that can be used with pointers, see [Composite Types](#4.5).

## Representation of Pointers and Arrays

In C, pointers and arrays have a closely related but distinct relationship. The ACWJ compiler represents them differently in the symbol table and in the AST.

```mermaid
classDiagram
    class SymbolTable {
        +char* name
        +int type
        +struct symtable* ctype
        +int stype
        +int class
        +int size
        +int nelems
    }
    
    class ASTNode {
        +int op
        +int type
        +struct symtable* ctype
        +int rvalue
        +struct ASTnode* left
        +struct ASTnode* right
    }
    
    class PointerType {
        "Primitive type + indirection"
        "Bottom 4 bits = indirection level"
        "e.g., P_INT with 1 = int*"
    }
    
    class StructuralType {
        "S_VARIABLE = scalar variable"
        "S_ARRAY = array"
        "S_FUNCTION = function"
    }
    
    SymbolTable --> PointerType: "type field"
    SymbolTable --> StructuralType: "stype field"
    ASTNode --> SymbolTable: "sym pointer"
    
    note for PointerType "P_NONE, P_VOID, P_CHAR, P_INT, P_LONG\nP_STRUCT, P_UNION + indirection bits"
```

Key points:
- Pointer types are encoded in the `type` field with the bottom 4 bits representing indirection level
- Arrays have structural type `S_ARRAY` and have a `nelems` field for the number of elements
- Pointer variables have structural type `S_VARIABLE` but their type includes the indirection level

Sources: [51_Arrays_pt2/defs.h:79-90](), [51_Arrays_pt2/defs.h:87-90](), [51_Arrays_pt2/defs.h:107-122](), [51_Arrays_pt2/defs.h:124-136]()

## Relationship Between Pointers and Arrays

Arrays and pointers in C have important differences that the compiler must handle:

1. An unadorned array identifier is an rvalue (cannot appear on the left of an assignment)
2. The size of an array includes all its elements while the size of a pointer does not
3. Operations like ++/-- and assignments are not allowed on arrays

```mermaid
flowchart TD
    subgraph "Array vs Pointer Differences"
        A["Array: int arr[10]"]
        P["Pointer: int *ptr"]
        
        A --> |"Address of base"| RA["rvalue"]
        P --> |"Address stored in ptr"| RV["lvalue or rvalue"]
        
        A --> |"Size = 10 * sizeof(int)"| SA["sizeof(arr)"]
        P --> |"Size = 8 (64-bit address)"| SP["sizeof(ptr)"]
        
        A --> |"Not allowed"| NA["arr++, arr = ptr"]
        P --> |"Allowed"| NP["ptr++, ptr = arr"]
    end
```

These distinctions are enforced in the compiler's parser and type checking code.

Sources: [51_Arrays_pt2/Readme.md:8-16](), [51_Arrays_pt2/Readme.md:45-84]()

## Pointer Arithmetic and Type Scaling

When performing pointer arithmetic (addition, subtraction, increment, decrement), the compiler must scale the operation by the size of the pointed-to type. For example, incrementing an `int*` by 1 actually adds 4 bytes (size of int).

```mermaid
flowchart TB
    subgraph "Pointer Arithmetic Scaling"
        PtrExpr["Pointer Expression\n(int *ptr)"]
        IntExpr["Integer Expression\n(int i)"]
        
        PtrExpr --> TypeCheck["Type Checking\n(modify_type)"]
        IntExpr --> TypeCheck
        
        TypeCheck --> Scale["Scale Integer\nby Type Size\n(A_SCALE node)"]
        Scale --> FinalExpr["Final Expression\n(ptr + i*sizeof(int))"]
        
        AddOp["A_ADD, A_SUBTRACT\nA_ASPLUS, A_ASMINUS"]
        IncOp["A_PREINC, A_PREDEC\nA_POSTINC, A_POSTDEC"]
        
        AddOp --> TypeCheck
        IncOp --> LoadVar["cgloadvar()"]
        LoadVar --> GetOffset["Calculate Offset\nBased on Type Size"]
    end
```

The compiler implements scaling in two places:

1. For `+`, `-`, `+=`, `-=` operations in the `modify_type()` function in `types.c`
2. For `++` and `--` operations in the `cgloadvar()` function in the code generator

Sources: [58_Ptr_Increments/Readme.md:9-26](), [58_Ptr_Increments/Readme.md:73-96](), [58_Ptr_Increments/Readme.md:119-125]()

## Implementation of Pointer Increments and Decrements

The implementation of pointer increments and decrements required special handling. Before the fixes in part 58, the code wasn't properly scaling the increment or decrement by the size of the pointed-to type.

```mermaid
sequenceDiagram
    participant Parser
    participant AST as "AST Builder"
    participant CG as "Code Generator"
    participant Asm as "Assembly Output"
    
    Parser->>AST: Parse ptr++ or ++ptr
    AST->>AST: Create A_POSTINC/A_PREINC node
    AST->>CG: genAST(node)
    CG->>CG: cgloadvar(sym, op)
    
    CG->>CG: "Calculate offset based on type"
    Note over CG: If pointer type, use size of pointed-to type
    
    CG->>Asm: Generate add instruction with correct offset
    Note over Asm: For char*, offset=1; for int*, offset=4; etc.
```

The function `cgloadvar()` handles this by:
1. Checking if the symbol is a pointer
2. If so, getting the size of the type it points to
3. Using that size as the increment/decrement value
4. Generating the appropriate assembly to add/subtract the calculated offset

Sources: [58_Ptr_Increments/Readme.md:75-89](), [58_Ptr_Increments/Readme.md:97-125](), [58_Ptr_Increments/gen.c:416-431]()

## Array Indexing and Pointer Dereferencing

The compiler handles array access and pointer dereferencing operations by converting them to address calculations and memory accesses.

```mermaid
flowchart TD
    subgraph "Array Access and Pointer Dereferencing"
        ArrayExpr["Array Expression\narr[index]"]
        PtrDeref["Pointer Dereference\n*ptr"]
        
        ArrayExpr --> Base["Get Base Address\n(A_ADDR or A_IDENT)"]
        ArrayExpr --> Index["Process Index"]
        Base --> Scale["Scale Index\n(A_SCALE)"]
        Index --> Scale
        Scale --> Add["Add to Base\n(A_ADD)"]
        Add --> Deref["Dereference\n(A_DEREF)"]
        
        PtrDeref --> GetPtr["Get Pointer Value"]
        GetPtr --> Deref2["Dereference\n(A_DEREF)"]
    end
```

Key components in implementation:
- Array access (`array_access()` in `expr.c`) handles both arrays and pointers for indexing
- The compiler creates an AST that:
  1. Gets the base address
  2. Scales the index by the element size
  3. Adds the scaled index to the base
  4. Dereferences the resulting address

Sources: [51_Arrays_pt2/Readme.md:97-115](), [52_Pointers_pt2/Readme.md:223-238]()

## Pointer Chain Resolution

One of the challenges with pointers was handling chains of member access, such as `ptr->next->next->next`. This required restructuring the parsing system to support recursive chaining.

```mermaid
flowchart TD
    subgraph "Pointer Chain Resolution"
        Primary["primary()\nIdentifier or expression"]
        Postfix["postfix()\nLoop to handle\nall postfix operators"]
        
        Primary --> Postfix
        Postfix --> |"if '.'"| Member["member_access()\nStruct/union field"]
        Postfix --> |"if '->'"| Pointer["member_access()\nPointer to struct/union"]
        Postfix --> |"if '['"]| Array["array_access()\nArray indexing"]
        
        Member --> Postfix
        Pointer --> Postfix
        Array --> Postfix
        
        Postfix --> AST["Final AST"]
    end
```

The key improvement was changing `postfix()` to call `primary()` and then loop to handle chains of postfix operators, rather than the previous approach where `primary()` called `postfix()` only once.

Sources: [52_Pointers_pt2/Readme.md:26-50](), [52_Pointers_pt2/Readme.md:167-186](), [52_Pointers_pt2/Readme.md:191-221]()

## Struct and Union Member Access with Pointers

Member access with the arrow operator (`->`) requires special handling to:
1. Dereference the pointer
2. Calculate the offset to the member
3. Access the member

```mermaid
flowchart TB
    subgraph "Pointer Member Access"
        Expr["ptr->member"]
        Parse["Parse expression"]
        
        Parse --> CheckPtr["Check if pointer to struct/union"]
        CheckPtr --> LoadPtr["Load pointer value"]
        LoadPtr --> Deref["Dereference pointer"]
        Deref --> FindMember["Find member in struct/union"]
        FindMember --> CalcOffset["Calculate member offset"]
        CalcOffset --> Access["Access member at offset"]
    end
```

The compiler handles this by:
1. Processing the left side of the arrow as an lvalue
2. Finding the member in the struct/union definition 
3. Converting the AST from an identifier to address calculation
4. Adding the member's offset
5. Dereferencing the resulting address

Sources: [52_Pointers_pt2/Readme.md:226-261]()

## Type Checking for Pointers

The compiler performs type checking for pointer operations to ensure type safety. This includes:

1. Checking compatibility between pointer types
2. Ensuring operations like increments are only applied to lvalues
3. Enforcing array vs pointer restrictions
4. Validating pointer arithmetic operations

```mermaid
flowchart TD
    subgraph "Pointer Type Checking"
        Op["Operation with Pointers"]
        
        Op --> Check["Type check in modify_type()"]
        Check --> Assignment["Assignment compatibility"]
        Check --> Arithmetic["Pointer arithmetic rules"]
        Check --> Comparison["Pointer comparison rules"]
        
        Assignment --> Result["Produce valid AST\nor type error"]
        Arithmetic --> Result
        Comparison --> Result
    end
```

The compiler uses the `ptrtype()` function to identify pointer types and `modify_type()` to check and modify expressions to ensure type safety.

Sources: [51_Arrays_pt2/Readme.md:52-71](), [42_Casting/Readme.md:309-323]()

## Example: Pointer Increment Operation

Below is a concrete example of how pointer increment operations are processed:

```c
// Example C code
int list[] = {3, 5, 7, 9, 11};
int *ptr = list;
ptr++;  // This should add sizeof(int) to ptr
```

When processing the `ptr++` operation, the compiler:

1. Recognizes this as a post-increment operation
2. Determines that `ptr` is a pointer to int
3. Gets the size of int (4 bytes)
4. Generates assembly to add 4 to the pointer value

The assembly generated:

```assembly
# For 64-bit x86 architecture
movq    ptr(%rip), %r10       # Load ptr into register
movq    %r10, %rax            # Copy to return register (for post-increment)
addq    $4, ptr(%rip)         # Add sizeof(int) to ptr
```

Sources: [58_Ptr_Increments/Readme.md:181-196]()

This implementation allows the compiler to properly handle pointer arithmetic with correct type scaling, supporting operations necessary for array traversal and complex data structure manipulation.

---

# Page: Composite Types

# Composite Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [33_Unions/Makefile](33_Unions/Makefile)
- [33_Unions/cgn.c](33_Unions/cgn.c)
- [33_Unions/defs.h](33_Unions/defs.h)
- [33_Unions/tests/runtestsn](33_Unions/tests/runtestsn)
- [34_Enums_and_Typedefs/Makefile](34_Enums_and_Typedefs/Makefile)
- [34_Enums_and_Typedefs/cgn.c](34_Enums_and_Typedefs/cgn.c)
- [34_Enums_and_Typedefs/defs.h](34_Enums_and_Typedefs/defs.h)
- [34_Enums_and_Typedefs/tests/runtestsn](34_Enums_and_Typedefs/tests/runtestsn)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [Readme.md](Readme.md)

</details>



This page documents the implementation of composite types (structs and unions) and related features (enums and typedefs) in the ACWJ compiler. It explains the symbol table structure changes required to support these features and the mechanisms for accessing members of composite types.

## Overview

Composite types in C allow grouping multiple members of different types:
- **Structs** guarantee that members don't overlap in memory
- **Unions** have members that share the same memory location
- **Enums** provide named integer literals
- **Typedefs** allow creating aliases for existing types

Supporting these features required a significant redesign of the compiler's symbol table.

## Symbol Table Redesign

The symbol table was rewritten from a single array to multiple singly-linked lists. The symbol table structure in `defs.h` was enhanced with fields to support composite types:

```c
struct symtable {
  char *name;                   // Name of a symbol
  int type;                     // Primitive type for the symbol
  struct symtable *ctype;       // If struct/union, ptr to that type
  int stype;                    // Structural type for the symbol
  int class;                    // Storage class for the symbol
  union {
    int size;                   // Number of elements in the symbol
    int endlabel;               // For functions, the end label
    int intvalue;               // For enum symbols, the associated value
  };
  union {
    int nelems;                 // For functions, # of params
    int posn;                   // For locals, the negative offset
                                // from the stack base pointer
  };
  struct symtable *next;        // Next symbol in one list
  struct symtable *member;      // First member of a function, struct,
};                              // union or enum
```

The symbol table is now organized into six linked lists:
1. Global variables and functions
2. Local variables
3. Function parameters
4. Struct type definitions
5. Union type definitions
6. Enum definitions

Sources: [30_Design_Composites/Readme.md](), [33_Unions/defs.h](), [34_Enums_and_Typedefs/defs.h]()

## Symbol Table Structure

```mermaid
classDiagram
  class symtable {
    +char* name
    +int type
    +symtable* ctype
    +int stype
    +int class
    +int size/endlabel/intvalue
    +int nelems/posn
    +symtable* next
    +symtable* member
  }
  
  symtable "1" --> "0..1" symtable : next
  symtable "1" --> "0..1" symtable : member
  symtable "1" --> "0..1" symtable : ctype
```

Sources: [33_Unions/defs.h:95-112](), [34_Enums_and_Typedefs/defs.h:98-115]()

## New Types and Storage Classes

New primitive types were added to support composite types:

```c
enum {
  P_NONE, P_VOID = 16, P_CHAR = 32, P_INT = 48, P_LONG = 64,
  P_STRUCT=80, P_UNION=96
};
```

New storage classes were added to categorize symbols:

```c
enum {
  C_GLOBAL = 1,         // Globally visible symbol
  C_LOCAL,              // Locally visible symbol
  C_PARAM,              // Locally visible function parameter
  C_STRUCT,             // A struct
  C_UNION,              // A union
  C_MEMBER,             // Member of a struct or union
  C_ENUMTYPE,           // A named enumeration type
  C_ENUMVAL,            // A named enumeration value
  C_TYPEDEF             // A named typedef
};
```

Sources: [33_Unions/defs.h:71-92](), [34_Enums_and_Typedefs/defs.h:71-95]()

## Struct Implementation

A struct type is represented in the symbol table with these key fields:
- `name`: Name of the struct or NULL for anonymous structs
- `type`: P_STRUCT
- `class`: C_STRUCT
- `size`: Total size of the struct in bytes
- `nelems`: Number of members in the struct
- `member`: Pointer to the first member's node

Each struct member is represented as:
- `name`: Name of the member
- `type`: Type of the member plus indirection level
- `ctype`: Points to the composite type definition if the member is itself a struct/union
- `class`: C_MEMBER
- `posn`: Offset of the member from the base of the struct
- `next`: Next member in the struct

Sources: [30_Design_Composites/Readme.md:377-416]()

## Struct Symbol Table Representation

```mermaid
graph TD
  subgraph "Struct Example"
    StructDef["struct foo {<br>  int a;<br>  char b;<br>  long c;<br>}"]
    SymbolTable["Symbol Table"]
    StructNode["struct foo<br>P_STRUCT<br>C_STRUCT<br>size=16<br>nelems=3"]
    MemberA["a<br>P_INT<br>C_MEMBER<br>posn=0"]
    MemberB["b<br>P_CHAR<br>C_MEMBER<br>posn=4"]
    MemberC["c<br>P_LONG<br>C_MEMBER<br>posn=8"]
  end
  
  StructDef --> SymbolTable
  SymbolTable --> StructNode
  StructNode -- "member" --> MemberA
  MemberA -- "next" --> MemberB
  MemberB -- "next" --> MemberC
```

Sources: [30_Design_Composites/Readme.md:377-416]()

## Member Access

Accessing a struct member is implemented in `expr.c` as a postfix operation. The process is similar to array access:

1. Get the base address of the struct (using A_ADDR) or dereference the pointer (using A_IDENT)
2. Find the matching member in the struct's member list
3. Add the member's offset to the base address (using A_ADD)
4. Dereference the resulting address (using A_DEREF)

The code for this is in the `member_access()` function which is called from `postfix()` when the tokenizer encounters a '.' (T_DOT) or '->' (T_ARROW) token.

Sources: [32_Struct_Access_pt1/Readme.md:46-86]()

## Member Access Process

```mermaid
flowchart TD
  subgraph "Member Access Process"
    Start["Start: var.member or ptr->member"]
    GetBase["1. Get base address of struct<br>or dereference pointer"]
    FindMember["2. Find member in struct definition"]
    AddOffset["3. Add member's offset to base address"]
    Dereference["4. Dereference the address<br>to access member value"]
  end
  
  Start --> GetBase
  GetBase --> FindMember
  FindMember --> AddOffset
  AddOffset --> Dereference
```

Sources: [32_Struct_Access_pt1/Readme.md:46-86]()

## Member Access AST Generation

The AST for struct member access is built in the `member_access()` function. For example, accessing `var2.x` where `x` is at offset 0:

```mermaid
graph TD
  subgraph "AST for var2.x"
    Deref["A_DEREF<br>type=P_INT"]
    Add["A_ADD<br>type=pointer_to(P_INT)"]
    Addr["A_ADDR<br>type=P_STRUCT"]
    Var["var2"]
    IntLit["A_INTLIT<br>value=0 (offset)"]
  end
  
  Deref --> Add
  Add --> Addr
  Addr --> Var
  Add --> IntLit
```

Sources: [32_Struct_Access_pt1/Readme.md:99-174]()

## Union Implementation

Unions are implemented similarly to structs, with the key difference that all members have offset 0 since they share the same memory location.

A union type is represented as:
- `name`: Name of the union or NULL for anonymous unions
- `type`: P_UNION
- `class`: C_UNION
- `size`: Size of the largest member in bytes
- `nelems`: Number of members in the union
- `member`: Pointer to the first member's node

Member access for unions works identically to structs, but since all offsets are 0, it always accesses the same memory location.

Sources: [30_Design_Composites/Readme.md:390-399](), [33_Unions/defs.h:71-77]()

## Union Symbol Table Representation

```mermaid
graph TD
  subgraph "Union Example"
    UnionDef["union bar {<br>  int a;<br>  char b;<br>  long c;<br>}"]
    SymbolTable["Symbol Table"]
    UnionNode["union bar<br>P_UNION<br>C_UNION<br>size=8<br>nelems=3"]
    MemberA["a<br>P_INT<br>C_MEMBER<br>posn=0"]
    MemberB["b<br>P_CHAR<br>C_MEMBER<br>posn=0"]
    MemberC["c<br>P_LONG<br>C_MEMBER<br>posn=0"]
  end
  
  UnionDef --> SymbolTable
  SymbolTable --> UnionNode
  UnionNode -- "member" --> MemberA
  MemberA -- "next" --> MemberB
  MemberB -- "next" --> MemberC
```

Sources: [30_Design_Composites/Readme.md:390-399]()

## Enum Implementation

Enums in C give names to integer values. For example, `enum { apple=1, banana, carrot }` defines three named values (1, 2, 3).

The implementation in the symbol table is:
- Each enum list has a node with class C_ENUMTYPE
- Each enum value has a node with class C_ENUMVAL
- The `intvalue` field stores the integer value of each enum value

Sources: [30_Design_Composites/Readme.md:417-443](), [34_Enums_and_Typedefs/defs.h:92-94]()

## Enum Symbol Table Representation

```mermaid
graph TD
  subgraph "Enum Example"
    EnumDef["enum colors {<br>  RED,<br>  GREEN,<br>  BLUE<br>}"]
    SymbolTable["Symbol Table"]
    EnumNode["enum colors<br>C_ENUMTYPE"]
    ValueRed["RED<br>C_ENUMVAL<br>intvalue=0"]
    ValueGreen["GREEN<br>C_ENUMVAL<br>intvalue=1"]
    ValueBlue["BLUE<br>C_ENUMVAL<br>intvalue=2"]
  end
  
  EnumDef --> SymbolTable
  SymbolTable --> EnumNode
  EnumNode -- "member" --> ValueRed
  ValueRed -- "next" --> ValueGreen
  ValueGreen -- "next" --> ValueBlue
```

Sources: [30_Design_Composites/Readme.md:417-443]()

## Typedef Implementation

Typedefs provide aliases for existing types:
- A typedef node has class C_TYPEDEF
- The `type` field contains the original type
- The `ctype` field points to the composite type definition if needed

Sources: [30_Design_Composites/Readme.md:98-112](), [34_Enums_and_Typedefs/defs.h:94]()

## Typedef Symbol Table Representation

```mermaid
graph TD
  subgraph "Typedef Example"
    TypedefDef["typedef struct foo Bar;"]
    SymbolTable["Symbol Table"]
    TypedefNode["Bar<br>P_STRUCT<br>C_TYPEDEF"]
    StructNode["struct foo<br>P_STRUCT<br>C_STRUCT"]
  end
  
  TypedefDef --> SymbolTable
  SymbolTable --> TypedefNode
  TypedefNode -- "ctype" --> StructNode
```

Sources: [30_Design_Composites/Readme.md:98-112]()

## Integration with the Compiler

Composite types integrate into the compiler pipeline:

```mermaid
flowchart TD
  subgraph "Composite Type Integration"
    Scanner["Scanner<br>Recognizes T_STRUCT, T_UNION, etc."]
    Parser["Parser<br>Processes declarations"]
    SymTab["Symbol Table<br>Stores type definitions"]
    ExpParser["Expression Parser<br>Handles member access"]
    CodeGen["Code Generator<br>Generates assembly code"]
  end
  
  Scanner --> Parser
  Parser --> SymTab
  SymTab --> ExpParser
  ExpParser --> CodeGen
```

1. The scanner recognizes keywords like `struct`, `union`, `enum`, and `typedef` as tokens
2. The parser processes declarations and builds symbol table entries
3. The expression parser handles member access via `.` and `->` operators
4. The code generator calculates member offsets to generate correct assembly

Sources: [32_Struct_Access_pt1/Readme.md:39-174](), [33_Unions/defs.h:42-49](), [34_Enums_and_Typedefs/defs.h:42-49]()

## Memory Layout

The memory layout of structs and unions differs significantly:

```mermaid
graph TD
  subgraph "Memory Layout Comparison"
    subgraph "Struct"
      S_Base["Base address"]
      S_MemberA["Member A<br>offset 0"]
      S_MemberB["Member B<br>offset 4"]
      S_MemberC["Member C<br>offset 8"]
    end
    
    subgraph "Union"
      U_Base["Base address"]
      U_MemberA["Member A<br>offset 0"]
      U_MemberB["Member B<br>offset 0"]
      U_MemberC["Member C<br>offset 0"]
    end
  end
  
  S_Base --> S_MemberA
  S_MemberA --> S_MemberB
  S_MemberB --> S_MemberC
  
  U_Base --> U_MemberA
  U_Base --> U_MemberB
  U_Base --> U_MemberC
```

In structs, each member has a unique offset from the base address, ensuring they don't overlap. In unions, all members share the same offset (zero), causing them to overlay the same memory region.

Sources: [30_Design_Composites/Readme.md:25-66]()

## Key Innovations

The implementation of composite types in the ACWJ compiler involved:

1. Redesigning the symbol table to use linked lists instead of a fixed array
2. Adding the `ctype` field to allow struct/union members to reference their composite type
3. Implementing member access in a similar way to array element access
4. Supporting anonymous structs and unions by allowing NULL names
5. Handling special cases like nested structs and unions
6. Ensuring proper memory alignment of struct members

Sources: [30_Design_Composites/Readme.md](), [32_Struct_Access_pt1/Readme.md]()

---

# Page: String Handling

# String Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [20_Char_Str_Literals/Makefile](20_Char_Str_Literals/Makefile)
- [20_Char_Str_Literals/cg.c](20_Char_Str_Literals/cg.c)
- [20_Char_Str_Literals/cg_arm.c](20_Char_Str_Literals/cg_arm.c)
- [20_Char_Str_Literals/cgn.c](20_Char_Str_Literals/cgn.c)
- [20_Char_Str_Literals/data.h](20_Char_Str_Literals/data.h)
- [20_Char_Str_Literals/decl.c](20_Char_Str_Literals/decl.c)
- [20_Char_Str_Literals/decl.h](20_Char_Str_Literals/decl.h)
- [20_Char_Str_Literals/defs.h](20_Char_Str_Literals/defs.h)
- [20_Char_Str_Literals/expr.c](20_Char_Str_Literals/expr.c)
- [20_Char_Str_Literals/gen.c](20_Char_Str_Literals/gen.c)
- [20_Char_Str_Literals/tests/runtestsn](20_Char_Str_Literals/tests/runtestsn)
- [51_Arrays_pt2/Makefile](51_Arrays_pt2/Makefile)
- [51_Arrays_pt2/cgn.c](51_Arrays_pt2/cgn.c)
- [51_Arrays_pt2/defs.h](51_Arrays_pt2/defs.h)
- [51_Arrays_pt2/tests/runtestsn](51_Arrays_pt2/tests/runtestsn)

</details>



This document describes how the ACWJ compiler processes string literals and character data types. It covers the internal representation of strings, how they are parsed, and how code is generated to handle them. For information about arrays, which are closely related to strings, see [Pointers and Arrays](#4.4).

## Overview of String Handling

The ACWJ compiler represents string literals as null-terminated character arrays stored in the data segment of the generated assembly code. Strings are treated as pointers to characters (P_CHARPTR type), making them compatible with the pointer semantics of the C language.

```mermaid
flowchart LR
    subgraph "String Processing Flow"
        direction LR
        SrcCode["Source Code\nwith String Literal"] --> Scanner
        Scanner --> Parser
        Parser --> CodeGen["Code Generator"]
        CodeGen --> Assembly
    end
    
    subgraph "Internal Representation"
        Scanner["Scanner\nIdentifies T_STRLIT token"]
        Parser["Parser\nCreates A_STRLIT AST node\nwith P_CHARPTR type"]
        AST["AST Storage\nStores string in label"]
    end
    
    subgraph "Generated Output"
        Assembly["Assembly\n- Strings in data segment\n- Null-terminated\n- Referenced by label"]
    end
    
    Parser --> AST
```

Sources: [20_Char_Str_Literals/expr.c:89-94](), [20_Char_Str_Literals/cgn.c:647-654]()

## String Representation in Memory

Strings in ACWJ are represented as sequences of bytes in memory, with each byte containing the ASCII value of a character. Strings are always null-terminated, meaning they end with a byte containing the value 0.

```mermaid
flowchart LR
    subgraph "Memory Layout of String 'hello'"
        direction LR
        Addr["Memory address\nL123:"] --> H["104\n'h'"] --> E["101\n'e'"] --> L1["108\n'l'"] --> L2["108\n'l'"] --> O["111\n'o'"] --> NULL["0\nnull"]
    end
```

When a string literal is encountered in the source code, the compiler:

1. Assigns a unique label to the string
2. Emits assembly directives to store the characters in the data segment
3. References the string by its label when needed

This implementation follows the standard C model where a string is a pointer to its first character.

Sources: [20_Char_Str_Literals/cgn.c:647-654](), [51_Arrays_pt2/cgn.c:647-654]()

## String Literal Parsing

When the scanner encounters a string literal in the source code, it generates a T_STRLIT token. The parser then creates an AST node to represent this string.

```mermaid
classDiagram
    class Token {
        +int token
        +char* tokstr
        +int intvalue
    }
    
    class ASTnode {
        +int op
        +int type
        +int rvalue
        +ASTnode* left
        +ASTnode* mid
        +ASTnode* right
        +int v.id
    }
    
    Token --> ASTnode : "Generates for T_STRLIT"
    
    note for ASTnode "For string literals:\nop = A_STRLIT\ntype = P_CHARPTR\nv.id = label ID"
```

The parsing process for string literals happens in the `primary()` function in the parser, which is responsible for parsing primary expressions. When a T_STRLIT token is encountered:

1. The `genglobstr()` function is called to generate global storage for the string and return a label ID
2. An AST leaf node is created with the operation A_STRLIT, type P_CHARPTR, and the value set to the label ID

Sources: [20_Char_Str_Literals/expr.c:89-94](), [20_Char_Str_Literals/defs.h:40-45]()

## Code Generation for Strings

The code generation for string literals happens in two stages:

1. **String Storage Generation**: When a string literal is parsed, `cgglobstr()` generates assembly code to store the string in the data segment.
2. **String Reference Generation**: When the string is used in an expression, `cgloadglobstr()` generates code to load the address of the string into a register.

### Storage Generation

```mermaid
flowchart TD
    subgraph "String Storage Generation"
        Start["Parser encounters string literal"] --> GenLabel["Generate unique label"]
        GenLabel --> EmitLabel["Emit label in assembly"]
        EmitLabel --> IterateChars["Iterate through string characters"]
        IterateChars --> EmitByte["Emit byte directive for character"]
        EmitByte --> CheckMore["More characters?"]
        CheckMore -- "Yes" --> EmitByte
        CheckMore -- "No" --> EmitNull["Emit NULL terminator byte"]
    end
```

The assembly output for a string literal like "hello" would look like:

```assembly
L123:
    db    104
    db    101
    db    108
    db    108
    db    111
    db    0
```

### Reference Generation

```mermaid
flowchart LR
    subgraph "String Reference Generation"
        direction LR
        Start["AST node A_STRLIT encountered"] --> AllocReg["Allocate register"]
        AllocReg --> LoadAddr["Load label address into register"]
        LoadAddr --> Return["Return register with string address"]
    end
```

The generated assembly to load a string address would be:

```assembly
mov    r10, L123    ; Load address of string into register r10
```

Sources: [20_Char_Str_Literals/cgn.c:647-654](), [20_Char_Str_Literals/cgn.c:342-347](), [20_Char_Str_Literals/gen.c:146]()

## Character Type Handling

Characters in ACWJ are represented by the primitive type P_CHAR. Character literals are treated as integer literals with values between 0 and 255.

### Character Literals

When an integer literal with a value between 0 and 255 is encountered, it can be treated as a character:

```mermaid
flowchart TD
    subgraph "Character Literal Processing"
        IntLit["Integer literal encountered"] --> CheckValue["Check value range"]
        CheckValue -- "0 ≤ value < 256" --> CharNode["Create AST node with type P_CHAR"]
        CheckValue -- "value > 255" --> IntNode["Create AST node with type P_INT"]
    end
```

### Character Variables

Character variables are treated as 1-byte storage locations. The compiler handles loading and storing character values appropriately:

```mermaid
flowchart LR
    subgraph "Character Variable Operations"
        direction LR
        Store["Store character\ncgstorglob()"] --> Memory["1-byte memory location"]
        Memory --> Load["Load character\ncgloadglob()"]
        Load --> WidenIfNeeded["Widen to int if needed"]
    end
```

For x86-64 code generation, character values are zero-extended when loaded into registers, allowing them to be used in expressions with other integer types.

Sources: [20_Char_Str_Literals/expr.c:83-86](), [51_Arrays_pt2/cgn.c:255-266](), [51_Arrays_pt2/cgn.c:569-571]()

## String Operations

The ACWJ compiler implements a limited set of operations for string literals:

1. **String initialization**: String literals can initialize character pointers or character arrays
2. **Address loading**: The address of a string can be loaded into a register
3. **Character access**: Individual characters can be accessed using pointer dereferencing

The compiler does not have built-in string manipulation functions. For string operations like concatenation, comparison, or length calculation, external library functions would need to be called.

```mermaid
flowchart TD
    subgraph "String Operations"
        Init["String\nInitialization"] --> |"char *s = \"hello\""| StrAddr["Register contains\nstring address"]
        Init --> |"char s[] = \"hello\""| CharArray["Character array\nin memory"]
        StrAddr --> Deref["Dereference\n*s"]
        Deref --> FirstChar["Access first\ncharacter"]
        StrAddr --> PointerArith["Pointer arithmetic\ns+1"]
        PointerArith --> NextChar["Access next\ncharacter"]
    end
```

Sources: [51_Arrays_pt2/cgn.c:629-631](), [20_Char_Str_Literals/cgn.c:342-347]()

## Global String Table Management

String literals in the ACWJ compiler are stored in the data segment of the generated assembly. Each unique string literal is assigned a label, and the compiler keeps track of these labels to ensure that strings are properly referenced.

The `genglobstr()` function in `gen.c` handles the creation of labels for string literals:

```mermaid
flowchart TD
    subgraph "String Table Management"
        NewString["New string literal\nencountered"] --> GenLabel["Generate unique label\ngenlabel()"]
        GenLabel --> EmitAsm["Emit assembly for string\ncgglobstr()"]
        EmitAsm --> ReturnLabel["Return label ID\nfor future reference"]
    end
```

When a string literal is used in the source code, the compiler:
1. Generates a unique label for the string using `genlabel()`
2. Outputs assembly directives to define the string with `cgglobstr()`
3. Returns the label ID to be stored in the AST node

This approach ensures that each string literal has a unique label in the assembly output, while allowing the same string to be referenced multiple times in the code.

Sources: [20_Char_Str_Literals/gen.c:209-213](), [20_Char_Str_Literals/cgn.c:647-654]()

## Architecture-Specific Considerations

The ACWJ compiler generates different assembly code for string handling depending on the target architecture (x86-64 or ARM).

| Architecture | String Storage | Register Loading | Size Considerations |
|--------------|----------------|------------------|---------------------|
| **x86-64 (GAS)** | `.byte` directives | `leaq` instruction to load address | 8-byte pointers |
| **x86-64 (NASM)** | `db` directives | `mov` instruction to load address | 8-byte pointers | 
| **ARM** | `.word` directives for strings | `ldr` instruction to load address | 4-byte pointers |

The backend code generator adapts to these differences while maintaining consistent behavior at the source code level. This architecture-specific code generation is handled in the `cg.c`, `cgn.c`, and `cg_arm.c` files.

```mermaid
flowchart LR
    subgraph "Architecture-Specific Code Generation"
        direction LR
        StringLit["String literal\nAST node"] --> Backend["Backend code generator"]
        Backend --> X86["x86-64 (GAS)\ncg.c"]
        Backend --> NASM["x86-64 (NASM)\ncgn.c"]
        Backend --> ARM["ARM\ncg_arm.c"]
    end
```

Sources: [20_Char_Str_Literals/cg.c:227-235](), [20_Char_Str_Literals/cgn.c:647-654](), [20_Char_Str_Literals/cg_arm.c]()

## Implementation Limitations

The string handling in ACWJ has some limitations compared to a full C compiler:

1. **No escape sequences**: The compiler does not handle escape sequences in string literals (\n, \t, etc.)
2. **Limited string operations**: There are no built-in string manipulation functions
3. **No wide character support**: Only ASCII characters are supported
4. **Simplified representation**: Strings are simple null-terminated byte arrays without additional metadata

These limitations are intentional as the ACWJ compiler focuses on demonstrating the core concepts of compiler construction rather than implementing all C language features.

Sources: [20_Char_Str_Literals/cgn.c:647-654](), [20_Char_Str_Literals/gen.c:209-213]()

---

# Page: Register Allocation and Management

# Register Allocation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [37_Switch/cgn.c](37_Switch/cgn.c)
- [38_Dangling_Else/cgn.c](38_Dangling_Else/cgn.c)
- [39_Var_Initialisation_pt1/cgn.c](39_Var_Initialisation_pt1/cgn.c)
- [40_Var_Initialisation_pt2/Makefile](40_Var_Initialisation_pt2/Makefile)
- [40_Var_Initialisation_pt2/cgn.c](40_Var_Initialisation_pt2/cgn.c)
- [40_Var_Initialisation_pt2/defs.h](40_Var_Initialisation_pt2/defs.h)
- [40_Var_Initialisation_pt2/tests/runtestsn](40_Var_Initialisation_pt2/tests/runtestsn)
- [57_Mop_up_pt3/Makefile](57_Mop_up_pt3/Makefile)
- [57_Mop_up_pt3/cgn.c](57_Mop_up_pt3/cgn.c)
- [57_Mop_up_pt3/defs.h](57_Mop_up_pt3/defs.h)
- [57_Mop_up_pt3/tests/nasmext.inc](57_Mop_up_pt3/tests/nasmext.inc)
- [57_Mop_up_pt3/tests/runtestsn](57_Mop_up_pt3/tests/runtestsn)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)

</details>



This page documents the register allocation and stack frame management system used in the compiler. It covers how registers are allocated, freed, and spilled during code generation, as well as how stack frames are constructed for functions.

## Overview

The register allocator is a critical component that determines which CPU registers to use for operations during code generation. The compiler implements a simple allocator with register spilling capabilities for the x86-64 architecture, managing a fixed set of registers used for expression evaluation, function parameters, and temporary storage.

```mermaid
flowchart TB
    subgraph "Register Management System"
        direction LR
        RegAlloc["Register Allocation\ncgallocreg()"]
        RegFree["Register Freeing\ncgfreereg()"]
        RegSpill["Register Spilling\npushreg(), popreg()"]
        
        RegAlloc --> RegFree
        RegAlloc --> RegSpill
        RegSpill --> RegFree
    end
    
    subgraph "Stack Frame Management"
        LocalVars["Local Variables\nnewlocaloffset()"]
        StackAlign["Stack Alignment\nlocalOffset, stackOffset"]
        Params["Parameter Management\nst_posn tracking"]
        
        LocalVars --> StackAlign
        Params --> StackAlign
    end
    
    CodeGen["Code Generation\ngenAST()"] --> RegAlloc
    RegFree --> CodeGen
    StackAlign --> CodeGen
```

Sources: [62_Cleanup/cgn.c:142-197](), [62_Cleanup/cgn.c:15-21](), [62_Cleanup/cgn.c:118-124](), [62_Cleanup/cgn.c:252-295]()

## Register Set

The compiler divides the x86-64 registers into distinct categories:

```mermaid
classDiagram
    class "Register Types" {
        +General Purpose Registers
        +Parameter Registers
        +Register Size Variants
    }
    
    class "General Purpose Registers" {
        +r10 (index 0)
        +r11 (index 1)
        +r12 (index 2)
        +r13 (index 3)
    }
    
    class "Parameter Registers" {
        +rdi (1st param)
        +rsi (2nd param)
        +rdx (3rd param)
        +rcx (4th param)
        +r8 (5th param)
        +r9 (6th param)
    }
    
    class "Register Size Variants" {
        +64-bit (e.g., r10)
        +32-bit (e.g., r10d)
        +8-bit (e.g., r10b)
    }
    
    "Register Types" --> "General Purpose Registers"
    "Register Types" --> "Parameter Registers"
    "Register Types" --> "Register Size Variants"
```

* **Free Registers**: The compiler designates four registers (r10-r13) for general expression evaluation 
* **Parameter Registers**: Six registers (rdi, rsi, rdx, rcx, r8, r9) are used for function parameters
* **Size Variants**: The compiler maintains separate register lists for different operand sizes:
  * 64-bit registers (e.g., r10)
  * 32-bit registers (e.g., r10d)
  * 8-bit registers (e.g., r10b)

This organization allows the compiler to generate appropriate assembly instructions based on the data type being manipulated.

Sources: [62_Cleanup/cgn.c:12-32]()

## Register Allocation Strategy

The compiler uses a straightforward register allocation strategy:

1. Track free registers using a bit vector (`freereg[]`)
2. Allocate the first available register when needed
3. When registers run out, spill them to the stack
4. When registers are freed, restore spilled registers if needed

```mermaid
flowchart TD
    Start["Request Register"] --> Available{"Any\nfree registers?"}
    Available -->|"Yes"| FindReg["Find first free register"]
    Available -->|"No"| SpillReg["Spill a register to stack"]
    
    FindReg --> MarkUsed["Mark register as used"]
    SpillReg --> CycleReg["Cycle through registers\nusing modulo counter"]
    CycleReg --> PushStack["Push register to stack"]
    PushStack --> ReturnSpilled["Return spilled register"]
    
    MarkUsed --> ReturnReg["Return register"]
    ReturnSpilled --> ReturnReg
    
    ReturnReg --> Later["... Later ..."]
    Later --> FreeReg["Free register"]
    
    FreeReg --> WasSpilled{"Was a register\nspilled?"}
    WasSpilled -->|"Yes"| Unspill["Pop previously\nspilled register"]
    WasSpilled -->|"No"| MarkFree["Mark register\nas free"]
```

### Register Allocation

The `cgallocreg()` function allocates registers:

1. Scans the `freereg[]` array for an available register
2. If found, marks it as used and returns it
3. If no registers are available, spills a register to the stack using `pushreg()`
4. Returns the spilled register for use

### Register Freeing

The `cgfreereg()` function returns registers to the free pool:

1. Verifies the register wasn't already freed
2. If registers were previously spilled, pops a register from the stack
3. Otherwise, marks the register as free in the `freereg[]` array

### Register Spilling

When all registers are in use, the compiler implements a spilling mechanism:

1. Uses a rotating counter (`spillreg`) to determine which register to spill
2. Pushes the register value to the stack
3. When a register is freed later, restores the value from the stack

Sources: [62_Cleanup/cgn.c:142-197](), [62_Cleanup/cgn.c:134-140](), [62_Cleanup/cgn.c:199-213]()

## Stack Frame Management

The compiler manages stack frames for function calls, tracking local variables and parameters.

```mermaid
flowchart TB
    subgraph "Stack Frame Layout"
        direction TB
        HigherAddr["Higher Addresses"]
        CallerBP["Caller's Base Pointer"]
        ReturnAddr["Return Address"]
        SavedBP["Saved Base Pointer (rbp)"]
        ParamsOnStack["Parameters > 6\n(if any)"]
        LocalVars["Local Variables\n(negative offsets from rbp)"]
        ParamRegs["Parameters 1-6\n(stored in local space)"]
        Alignment["16-byte Boundary Alignment"]
        LowerAddr["Lower Addresses"]
        
        HigherAddr --> CallerBP
        CallerBP --> ReturnAddr
        ReturnAddr --> SavedBP
        SavedBP --> ParamsOnStack
        ParamsOnStack --> LocalVars
        LocalVars --> ParamRegs
        ParamRegs --> Alignment
        Alignment --> LowerAddr
    end
```

### Local Variable Allocation

The compiler tracks the position of local variables relative to the base pointer (rbp):

1. Maintains a running offset (`localOffset`) for the next local variable
2. Allocates space for each local variable with `newlocaloffset()`
3. Returns the negative offset from rbp for stack access

### Function Parameters

Parameters are managed differently based on their position:

1. First six parameters arrive in registers (rdi, rsi, rdx, rcx, r8, r9)
2. The compiler copies these parameters to local variable slots
3. Additional parameters (>6) are already on the stack in the caller's frame
4. Parameter positions are tracked in the symbol table's `st_posn` field

### Stack Alignment

The compiler maintains 16-byte stack alignment as required by the x86-64 ABI:

1. Calculates total space needed for locals and parameters
2. Rounds up to ensure 16-byte alignment: `stackOffset = (localOffset + 15) & ~15`
3. Adjusts the stack pointer (rsp) accordingly

Sources: [62_Cleanup/cgn.c:118-131](), [62_Cleanup/cgn.c:252-295](), [62_Cleanup/cgn.c:579-593]()

## Function Calling Conventions

The compiler follows the System V AMD64 ABI for function calls.

### Parameter Passing

Parameters are passed according to the x86-64 calling convention:

1. First six integer parameters go in registers (rdi, rsi, rdx, rcx, r8, r9)
2. Additional parameters are pushed onto the stack
3. The `cgcopyarg()` function handles this parameter placement

```mermaid
sequenceDiagram
    participant Caller
    participant Callee
    participant Stack
    
    Note over Caller: Prepare function call
    
    loop For each argument (1-6)
        Caller->>Caller: Place in appropriate register<br>(rdi, rsi, rdx, rcx, r8, r9)
    end
    
    loop For each argument (>6)
        Caller->>Stack: Push onto stack
    end
    
    Caller->>Callee: call function
    
    Note over Callee: Function prologue
    Callee->>Stack: push rbp
    Callee->>Stack: mov rbp, rsp
    
    loop For each parameter (1-6)
        Callee->>Stack: Store register value to local stack slot
    end
    
    Note over Callee: Function body
    Callee->>Caller: Return value in rax
```

### Function Preamble and Postamble

The compiler generates standard function entry and exit code:

#### Function Preamble (`cgfuncpreamble`):

1. Saves the base pointer: `push rbp`
2. Sets up a new stack frame: `mov rbp, rsp`
3. Copies register parameters to stack slots
4. Allocates space for local variables
5. Aligns the stack pointer to a 16-byte boundary

#### Function Postamble (`cgfuncpostamble`):

1. Restores the stack pointer: `add rsp, stackOffset`
2. Restores the base pointer: `pop rbp`
3. Returns to the caller: `ret`
4. Frees all registers

### Spilling Registers During Calls

When making function calls, the compiler must preserve registers:

1. The `cgcall()` function handles function calls
2. After a call, registers are unspilled using `cgunspillregs()`
3. The return value from the function is copied from `rax` to a new register

Sources: [62_Cleanup/cgn.c:252-302](), [62_Cleanup/cgn.c:552-572](), [62_Cleanup/cgn.c:579-593]()

## Register Usage in Code Generation

The register allocator plays a central role in code generation:

1. The generic AST code generator requests registers for expressions
2. Operations typically:
   - Allocate registers for operands
   - Perform operations using those registers
   - Free registers when no longer needed
3. Binary operations often free the second operand's register and return the first

### Example: Addition Operation

```mermaid
flowchart TD
    AST["Evaluate a + b"] --> EvalLeft["Evaluate left operand\nallocate register r1"]
    EvalLeft --> EvalRight["Evaluate right operand\nallocate register r2"]
    EvalRight --> GenAdd["Generate add instruction\nadd r1, r2"]
    GenAdd --> FreeReg["Free register r2"]
    FreeReg --> ReturnReg["Return register r1\ncontaining result"]
```

The `cgadd()` function demonstrates this pattern:

```c
// Add two registers together and return
// the number of the register with the result
int cgadd(int r1, int r2) {
  fprintf(Outfile, "\tadd\t%s, %s\n", reglist[r1], reglist[r2]);
  cgfreereg(r2);
  return (r1);
}
```

This pattern is followed by most binary operations, ensuring efficient register usage.

Sources: [62_Cleanup/cgn.c:428-442](), [62_Cleanup/cgn.c:142-162]()

## Integration with Type System

The register allocator works with the compiler's type system to handle different data sizes:

1. `cgprimsize()` determines the size of primitive types
2. Different register lists (64-bit, 32-bit, 8-bit) are used based on types
3. Load and store operations use appropriate registers based on data sizes

Example of type-aware register usage in `cgstorlocal()`:

```c
// Store a register's value into a local variable
int cgstorlocal(int r, struct symtable *sym) {
  if (cgprimsize(sym->type) == 8) {
    fprintf(Outfile, "\tmov\tqword\t[rbp+%d], %s\n", sym->st_posn,
            reglist[r]);
  } else
  switch (sym->type) {
    case P_CHAR:
      fprintf(Outfile, "\tmov\tbyte\t[rbp+%d], %s\n", sym->st_posn,
              breglist[r]);
      break;
    case P_INT:
      fprintf(Outfile, "\tmov\tdword\t[rbp+%d], %s\n", sym->st_posn,
              dreglist[r]);
      break;
    default:
      fatald("Bad type in cgstorlocal:", sym->type);
  }
  return (r);
}
```

This ensures appropriate assembly code is generated for different data types.

Sources: [62_Cleanup/cgn.c:74-92](), [62_Cleanup/cgn.c:57-71]()

## Conclusion

The register allocation system in this compiler provides efficient management of CPU registers during code generation. The key features include:

1. Management of a fixed set of registers for various purposes
2. Simple allocation strategy with register spilling capability
3. Stack frame management for functions and local variables
4. Support for x86-64 calling conventions
5. Integration with the type system for appropriate register usage

While not implementing advanced techniques like graph coloring or linear scan allocation, this system provides a straightforward and effective approach to register management that is sufficient for the compiler's needs.

Sources: [62_Cleanup/cgn.c:1-907]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [35_Preprocessor/Makefile](35_Preprocessor/Makefile)
- [35_Preprocessor/cgn.c](35_Preprocessor/cgn.c)
- [35_Preprocessor/defs.h](35_Preprocessor/defs.h)
- [35_Preprocessor/tests/runtestsn](35_Preprocessor/tests/runtestsn)
- [60_TripleTest/Makefile](60_TripleTest/Makefile)
- [60_TripleTest/cgn.c](60_TripleTest/cgn.c)
- [60_TripleTest/defs.h](60_TripleTest/defs.h)
- [60_TripleTest/main.c](60_TripleTest/main.c)
- [60_TripleTest/tests/runtests0n](60_TripleTest/tests/runtests0n)

</details>



This document describes the build system and testing infrastructure for the ACWJ compiler. It covers the Makefile structure, compilation targets, compiler driver, testing framework, and the self-compilation process. For information about the compiler's architecture and design, see [Compiler Architecture](#2).

## Build System Overview

The ACWJ compiler employs a straightforward build system based on a Makefile with multiple targets for different compiler variants and testing scenarios. The build system handles compilation of the compiler itself, installation of header files and binaries, and various testing processes including self-compilation.

```mermaid
flowchart TB
    subgraph "Build System Components"
        Makefile["Makefile"]
        SourceFiles["Source Files\n(*.c)"]
        HeaderFiles["Header Files\n(*.h)"]
        IncludeDir["Include Directory\n(INCDIR)"]
        BinDir["Binary Directory\n(BINDIR)"]
    end

    subgraph "Compiler Variants"
        cwj["Standard Compiler\n(cwj)"]
        compn["NASM Compiler\n(compn)"]
        cwjarm["ARM Compiler\n(cwjarm)"]
    end

    subgraph "Self-Compilation"
        cwj0["Self-Compiled\n(cwj0)"]
        cwj1["Second Generation\n(cwj1)"]
        cwj2["Third Generation\n(cwj2)"]
    end

    Makefile --> |"defines targets"| BuildTargets
    SourceFiles --> |"input to"| BuildTargets
    HeaderFiles --> |"input to"| BuildTargets
    
    BuildTargets --> cwj
    BuildTargets --> compn
    BuildTargets --> cwjarm
    BuildTargets --> install["install/installn"]
    BuildTargets --> test["test/testn/armtest"]
    BuildTargets --> triple["triple/triplen"]
    
    cwj --> install
    compn --> install
    
    install --> |"copies to"| IncludeDir
    install --> |"copies to"| BinDir
    
    cwj --> |"compiles"| cwj0
    cwj0 --> |"compiles"| cwj1
    cwj1 --> |"compiles"| cwj2
```

Sources: [60_TripleTest/Makefile:1-98]()

### Makefile Structure

The Makefile defines various targets for building different compiler variants, installation, and testing. The main components include:

| Component | Description |
|-----------|-------------|
| Variables | Define locations (`INCDIR`, `BINDIR`) and source files |
| Compiler Targets | `cwj` (standard), `compn` (NASM), `cwjarm` (ARM) |
| Installation Targets | `install`, `installn` for installing compiler and headers |
| Test Targets | `test`, `testn`, `armtest` for running test suites |
| Self-compilation | `triple`, `quad` for self-compilation testing |
| Cleanup | `clean` for removing generated files |

The build system supports different architectures and assembly code generators:
- Standard x86-64 assembly (`cwj`)
- NASM-compatible assembly (`compn`)
- ARM assembly (`cwjarm`)

Sources: [60_TripleTest/Makefile:1-42](), [60_TripleTest/Makefile:67-98]()

### Build Process

The compiler build process consists of several steps:

1. Compilation of source files into the compiler executable
2. Installation of standard include files
3. Installation of the compiler binary
4. Verification through testing

```mermaid
flowchart LR
    subgraph "Build Process"
        direction LR
        compiler["Compile Compiler\n(cc command)"]
        includes["Install Includes\n(mkdir/rsync)"]
        binary["Install Binary\n(cp/chmod)"]
    end

    compiler --> includes
    includes --> binary
    
    subgraph "Source Files"
        cg["Code Generator\n(cg.c/cgn.c)"]
        decl["Declarations\n(decl.c)"]
        expr["Expressions\n(expr.c)"]
        gen["Code Gen\n(gen.c)"]
        main["Main Driver\n(main.c)"]
        misc["Miscellaneous\n(misc.c)"]
        scan["Scanner\n(scan.c)"]
        stmt["Statements\n(stmt.c)"]
        sym["Symbol Table\n(sym.c)"]
        tree["AST\n(tree.c)"]
        types["Types\n(types.c)"]
    end
    
    cg --> compiler
    decl --> compiler
    expr --> compiler
    gen --> compiler
    main --> compiler
    misc --> compiler
    scan --> compiler
    stmt --> compiler
    sym --> compiler
    tree --> compiler
    types --> compiler
```

Sources: [60_TripleTest/Makefile:16-67]()

## Compiler Driver

The compiler driver (`main.c`) manages the compilation pipeline, translating source files to executables through multiple stages.

```mermaid
flowchart TB
    cmdline["Command Line\nParser"]
    subgraph "Compilation Pipeline"
        direction LR
        compile["do_compile()\nC to Assembly"]
        assemble["do_assemble()\nAssembly to Object"]
        link["do_link()\nObject to Executable"]
    end
    
    cmdline --> |"source files"| compile
    compile --> |"assembly (.s)"| assemble
    assemble --> |"object (.o)"| link
    link --> |"executable"| final["Final Binary"]
    
    subgraph "Command Line Options"
        verbose["-v: Verbose output"]
        obj["-c: Generate objects only"]
        asm["-S: Generate assembly only"]
        ast["-T: Dump AST"]
        sym["-M: Dump symbol table"]
        out["-o: Specify output file"]
    end
    
    verbose --> cmdline
    obj --> cmdline
    asm --> cmdline
    ast --> cmdline
    sym --> cmdline
    out --> cmdline
```

The compiler driver supports several command-line options:
- `-v`: Verbose output showing compilation stages
- `-c`: Generate object files without linking
- `-S`: Generate assembly files without assembling or linking
- `-T`: Dump AST trees for debugging
- `-M`: Dump symbol tables for debugging
- `-o outfile`: Specify the output executable filename

Sources: [60_TripleTest/main.c:40-258]()

### Compilation Process

The compilation pipeline managed by the driver consists of three main stages:

1. **Compilation** (`do_compile`): Translates C source to assembly
   - Runs the C preprocessor on the input file
   - Performs lexical analysis, parsing, and code generation
   - Outputs assembly code (.s file)

2. **Assembly** (`do_assemble`): Converts assembly to object code
   - Invokes the system assembler (as or nasm)
   - Produces object files (.o files)

3. **Linking** (`do_link`): Combines object files into an executable
   - Invokes the system linker (cc)
   - Creates the final executable

Sources: [60_TripleTest/main.c:40-152]()

## Testing Framework

The ACWJ compiler includes a comprehensive testing framework to verify correct operation across different compiler variants and stages of self-compilation.

```mermaid
flowchart TB
    subgraph "Testing Framework"
        direction TB
        runtests["runtests\n(Standard Tests)"]
        runtests0["runtests0\n(Self-Compiler Tests)"]
        runtestsn["runtestsn\n(NASM Tests)"]
    end
    
    subgraph "Test Process"
        direction LR
        compile["Compile Test\nProgram"]
        execute["Execute\nProgram"]
        capture["Capture\nOutput"]
        compare["Compare with\nExpected Output"]
        report["Report\nResult"]
    end
    
    runtests --> compile
    runtests0 --> compile
    runtestsn --> compile
    
    compile --> execute
    execute --> capture
    capture --> compare
    compare --> report
    
    subgraph "Test Types"
        direction TB
        success["Success Tests\n(out.input*.c)"]
        failure["Error Tests\n(err.input*.c)"]
    end
    
    success --> runtests
    failure --> runtests
```

The testing framework consists of shell scripts that automate the testing process:

1. `runtests`: Tests the standard compiler (cwj)
2. `runtests0`: Tests the self-compiled compiler (cwj0)
3. `runtestsn`: Tests the NASM-based compiler (compn)

Sources: [60_TripleTest/tests/runtests0n:1-63](), [35_Preprocessor/tests/runtestsn:1-61]()

### Test Execution Process

The test scripts follow a systematic approach:

1. Build the compiler variant if it doesn't exist
2. For each test input file:
   - If an expected output file exists (`out.input*.c`):
     - Compile the test program
     - Execute it and capture output
     - Compare with expected output
     - Report success or failure
   - If an expected error file exists (`err.input*.c`):
     - Compile the test program and capture error messages
     - Compare with expected error output
     - Report success or failure

The test results are reported in an easy-to-read format, with detailed error information when tests fail.

Sources: [60_TripleTest/tests/runtests0n:10-62]()

## Self-Compilation (Triple Test)

A critical aspect of compiler validation is self-compilation, often called the "Triple Test" or "Bootstrapping."

```mermaid
flowchart LR
    subgraph "Triple Test Process"
        direction LR
        src["Source Code\n(*.c, *.h)"]
        cwj["Host Compiler\n(cwj)"]
        cwj0["First Generation\n(cwj0)"]
        cwj1["Second Generation\n(cwj1)"]
        cwj2["Third Generation\n(cwj2)"]
        compare["Compare Sizes\n(size cwj[012])"]
    end
    
    src --> |"compiled by"| cwj
    cwj --> |"produces"| cwj0
    src --> |"compiled by"| cwj0
    cwj0 --> |"produces"| cwj1
    src --> |"compiled by"| cwj1
    cwj1 --> |"produces"| cwj2
    cwj0 --> compare
    cwj1 --> compare
    cwj2 --> compare
```

The Triple Test verifies that the compiler can correctly compile itself by following these steps:

1. **First Generation**: Compile the compiler with the host system's compiler (`cwj0`)
2. **Second Generation**: Use the first-generation compiler to compile itself (`cwj1`)
3. **Third Generation**: Use the second-generation compiler to compile itself (`cwj2`)
4. **Verification**: Compare the sizes of all three compilers; they should be identical (or very close)

If the second and third generation compilers are identical, it indicates that the compiler has reached a fixed point, demonstrating correct behavior in self-compilation.

The Makefile includes targets for both standard Triple Test and NASM-based Triple Test:
- `triple`, `quad` for standard compiler
- `triplen`, `quadn` for NASM-based compiler

Sources: [60_TripleTest/Makefile:67-98]()

### Implementation Details

The self-compilation process is implemented in the Makefile with dependencies that ensure the correct build order:

```
cwj2: cwj1 $(SRCS) $(HSRCS)
	./cwj1 -o cwj2 $(SRCS)

cwj1: cwj0 $(SRCS) $(HSRCS)
	./cwj0 -o cwj1 $(SRCS)

cwj0: install $(SRCS) $(HSRCS)
	./cwj -o cwj0 $(SRCS)
```

The NASM-based equivalent follows a similar pattern.

Sources: [60_TripleTest/Makefile:74-98]()

## Conclusion

The ACWJ compiler's build system and testing framework provide a robust infrastructure for development, verification, and bootstrapping. The design supports multiple compiler variants, comprehensive testing, and thorough validation through self-compilation. This infrastructure has been essential in developing a working, self-hosting C compiler.

---

# Page: Development Journey

# Development Journey

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_Scanner/Readme.md](01_Scanner/Readme.md)
- [01_Scanner/scan.c](01_Scanner/scan.c)
- [02_Parser/scan.c](02_Parser/scan.c)
- [03_Precedence/scan.c](03_Precedence/scan.c)
- [04_Assembly/scan.c](04_Assembly/scan.c)
- [05_Statements/scan.c](05_Statements/scan.c)
- [06_Variables/scan.c](06_Variables/scan.c)
- [07_Comparisons/scan.c](07_Comparisons/scan.c)
- [08_If_Statements/scan.c](08_If_Statements/scan.c)
- [09_While_Loops/scan.c](09_While_Loops/scan.c)
- [10_For_Loops/scan.c](10_For_Loops/scan.c)
- [21_More_Operators/tests/mktests](21_More_Operators/tests/mktests)
- [22_Design_Locals/Figs/x64_frame_nonleaf.png](22_Design_Locals/Figs/x64_frame_nonleaf.png)
- [22_Design_Locals/Readme.md](22_Design_Locals/Readme.md)
- [23_Local_Variables/Readme.md](23_Local_Variables/Readme.md)
- [30_Design_Composites/Readme.md](30_Design_Composites/Readme.md)
- [32_Struct_Access_pt1/Readme.md](32_Struct_Access_pt1/Readme.md)
- [55_Lazy_Evaluation/Readme.md](55_Lazy_Evaluation/Readme.md)
- [61_What_Next/Readme.md](61_What_Next/Readme.md)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)
- [Readme.md](Readme.md)

</details>



This page traces the incremental development process of the ACWJ (A Compiler Writing Journey) compiler, showing how it evolved from a simple scanner to a self-compiling C compiler. The journey is divided into distinct phases, each adding new functionality while building on previous work.

## Overview of the Development Approach

The compiler was developed incrementally, with each step focused on adding a specific feature or capability. This approach allowed for methodical testing and validation at each stage, ensuring a solid foundation before moving to more complex features.

```mermaid
flowchart LR
    P1["01-04: Scanner & Parser"] --> P2["05-10: Statements & Control Flow"]
    P2 --> P3["11-19: Variables & Types"]
    P3 --> P4["20-29: Functions & Parameters"]
    P4 --> P5["30-34: Composite Types"]
    P5 --> P6["35-49: Advanced Features"]
    P6 --> P7["50-60: Self-Compilation"]
    P7 --> P8["61-64: Optimizations & Cleanup"]

    classDef phase stroke:#333,stroke-width:1px;
    class P1,P2,P3,P4,P5,P6,P7,P8 phase;
```

The development journey spans 64 distinct parts, as outlined in the main repository README, with each part addressing a specific compiler feature or enhancement.

Sources: [Readme.md:11-77]()

## Incremental Development Process

Throughout the journey, a consistent design-implement-test cycle was followed:

```mermaid
flowchart TD
    Design["Design\nPlan feature implementation"] --> Implement["Implement\nWrite code"]
    Implement --> Test["Test\nVerify functionality"]
    Test --> Document["Document\nExplain implementation"]
    Document --> Design
```

This methodical approach is particularly evident in parts like 22_Design_Locals, where significant thought was put into designing the implementation of local variables before writing any code.

Sources: [22_Design_Locals/Readme.md:3-8]()

## Scanner Evolution

The scanner was one of the first components implemented and evolved significantly throughout the journey:

```mermaid
flowchart TD
    S1["scan() in 01_Scanner\nT_PLUS, T_MINUS, T_STAR, T_SLASH, T_INTLIT"] --> 
    S2["scan() in 05_Statements\nAdded: T_SEMI, keywords via scanident()"]
    S2 --> 
    S3["scan() in 07_Comparisons\nAdded: T_EQ, T_NE, T_LT, T_GT, T_LE, T_GE"] -->
    S4["scan() in 10_For_Loops\nAdded: T_FOR, T_LBRACE, T_RBRACE, T_LPAREN, T_RPAREN"]
```

The scanner began by recognizing just five token types (the four arithmetic operators and integer literals) in Part 1 and gradually expanded to support a wide range of C language constructs by Part 10. This evolution is evident in the scan.c file across different parts of the project.

Sources: [01_Scanner/scan.c:67-111](), [05_Statements/scan.c:105-162](), [07_Comparisons/scan.c:108-195](), [10_For_Loops/scan.c:122-221]()

## Symbol Table and Variable Management Evolution

The symbol table underwent significant evolution, particularly to support local variables and parameters:

```mermaid
flowchart TD
    ST1["Initial Symbol Table\nGlobal variables only"] --> 
    ST2["Split Symbol Table\nGlobals at one end, locals at other end\nSymtable[NSYMBOLS]"]
    ST2 --> 
    ST3["Linked List Symbol Table\nMultiple linked lists\nC_GLOBAL, C_LOCAL, C_PARAM classes"]
    ST3 --> 
    ST4["Complete Symbol System\nComplex types with struct/union/enum\nsymtable->ctype pointer"]

    classDef stage stroke:#666,stroke-width:1px;
    class ST1,ST2,ST3,ST4 stage;
```

The symbol table began as a simple array of global variables but evolved to support multiple scopes (global, local, parameter) and complex types (structs, unions, enums).

Sources: [23_Local_Variables/Readme.md:8-47](), [30_Design_Composites/Readme.md:293-345]()

## Stack Frame Management

A significant milestone was implementing stack frame management for local variables and function parameters:

```mermaid
flowchart TD
    SF1["Stack Planning\nDesign for locals and parameters\n22_Design_Locals"] --> 
    SF2["Local Variable Implementation\nVariable positioning on stack\nNegative offsets from base pointer"]
    SF2 --> 
    SF3["Function Parameters\nRegister parameters and stack parameters\nCopied to stack on function entry"]
    SF3 --> 
    SF4["Register Spilling\nspillreg mechanism\ncgspillregs() and cgunspillregs()"]

    classDef stage stroke:#666,stroke-width:1px;
    class SF1,SF2,SF3,SF4 stage;
```

The stack frame diagram from Part 22 shows the x86-64 stack frame layout that was implemented:

![](22_Design_Locals/Figs/x64_frame_nonleaf.png)

Sources: [22_Design_Locals/Readme.md:70-83](), [62_Cleanup/cgn.c:118-131](), [62_Cleanup/cgn.c:252-295]()

## Key Data Structures

The compiler's architecture is built around several key data structures that evolved over time:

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
        +int st_posn
        +struct symtable* next
        +struct symtable* member
    }
    
    token <-- "scan()"
    ASTnode <-- "expr(), stmt()"
    symtable <-- "findsymbol()"
    ASTnode --> "genAST()"
```

These data structures grew in complexity as new features were added:

1. **Token Structure**: Initially simple with just token type and integer value, later expanded to include string representation.
2. **AST Node**: Started with basic operations, left/right children, and values, then expanded to include types, mid node, and symbol table references.
3. **Symbol Table**: Evolved from a simple array to a complex structure with linked lists, type information, and support for nested structures.

Sources: [62_Cleanup/defs.h:59-63](), [62_Cleanup/defs.h:130-143](), [62_Cleanup/defs.h:110-127]()

## Function Call and Parameter Implementation

Implementing function calls and parameters was a major milestone in the development journey:

```mermaid
flowchart TD
    FC1["Function Declaration\nfuncpreamble(), funcpostamble()"] --> 
    FC2["Parameter Passing\ncgcopyarg(): First 6 in registers, rest on stack"]
    FC2 --> 
    FC3["Stack Frame Management\nlocalOffset tracking, stackOffset alignment"]
    FC3 --> 
    FC4["Register Spilling\nspillreg tracking, pushreg()/popreg() operations"]

    classDef component stroke:#666,stroke-width:1px;
    class FC1,FC2,FC3,FC4 component;
```

The code generator implementation in cgn.c shows how function calls were handled:

1. The `cgfuncpreamble` function sets up the stack frame for a function
2. Parameters are copied from registers to the stack
3. Local variables are allocated on the stack with proper alignment
4. The `cgcall` function handles function calls with appropriate register usage

Sources: [62_Cleanup/cgn.c:252-295](), [62_Cleanup/cgn.c:549-573](), [62_Cleanup/cgn.c:579-593]()

## Register Allocation and Spilling

Register allocation and spilling was another complex challenge:

```mermaid
flowchart TD
    RA1["Register Tracking\nfreereg[] array for NUMFREEREGS registers"] --> 
    RA2["Allocation Strategy\ncgallocreg() finds free register"]
    RA2 --> 
    RA3["Spilling Mechanism\nspillreg counter and pushreg()"]
    RA3 --> 
    RA4["Function Calls\nspillregs() and unspillregs()"]

    classDef regalloc stroke:#666,stroke-width:1px;
    class RA1,RA2,RA3,RA4 regalloc;
```

The implementation evolved to include:
1. Tracking available registers with a free register array
2. Allocating registers on demand
3. Spilling registers to the stack when necessary
4. Preserving registers across function calls

Sources: [62_Cleanup/cgn.c:142-151](), [62_Cleanup/cgn.c:158-197](), [62_Cleanup/cgn.c:199-213]()

## Compiler Driver Evolution

The compiler driver (`main.c`) evolved to support multiple compilation stages:

```mermaid
flowchart LR
    CD1["Source Code"] --> CD2["Preprocessing\nCPPCMD"]
    CD2 --> CD3["Compilation\ndo_compile()"]
    CD3 --> CD4["Assembly\ndo_assemble()"]
    CD4 --> CD5["Linking\ndo_link()"]
    CD5 --> CD6["Executable"]

    classDef stage stroke:#666,stroke-width:1px;
    class CD1,CD2,CD3,CD4,CD5,CD6 stage;
```

The final driver supports:
1. Command-line options (`-v`, `-c`, `-S`, `-T`, `-M`, `-o`)
2. Preprocessing C source files using an external preprocessor
3. Compiling preprocessed source to assembly
4. Assembling assembly files to object files
5. Linking object files to produce executables

Sources: [62_Cleanup/main.c:40-91](), [62_Cleanup/main.c:95-125](), [62_Cleanup/main.c:129-155]()

## The Path to Self-Compilation

The journey toward self-compilation involved several key milestones:

```mermaid
flowchart LR
    SC1["Basic Functionality\nExpressions, Statements"] --> 
    SC2["Complete Type System\nPrimitives, Pointers, Structs"]
    SC2 --> 
    SC3["Function Support\nCalls, Parameters"]
    SC3 --> 
    SC4["Preprocessor Support\n#include, #define"]
    SC4 --> 
    SC5["Triple Test\nSelf-compilation validation"]

    classDef milestone stroke:#666,stroke-width:1px;
    class SC1,SC2,SC3,SC4,SC5 milestone;
```

The "Triple Test" (Part 60) was a crucial validation step, ensuring the compiler could:
1. Compile itself (producing compiler2)
2. Use compiler2 to compile itself again (producing compiler3)
3. Verify that compiler2 and compiler3 produce identical output

Sources: [60_TripleTest/Readme.md](), [61_What_Next/Readme.md:3-7]()

## Design Considerations and Challenges

Throughout the journey, there were several important design considerations and challenges:

### Local Variables Design Challenge

Part 22 provides insight into the design thinking for local variables:

```mermaid
flowchart TD
    DL1["Symbol Table Challenge\nHow to differentiate globals and locals?"] --> 
    DL2["Solution: Split Symbol Table\nGlobals from one end, locals from other end"]
    DL2 --> 
    DL3["Stack Position Challenge\nHow to track variable positions?"]
    DL3 --> 
    DL4["Solution: Negative Offsets\nFrom stack base pointer (RBP)"]
    DL4 --> 
    DL5["Stack Alignment Challenge\nNeed 16-byte alignment for function calls"]
    DL5 --> 
    DL6["Solution: stackOffset calculation\n(localOffset+15) & ~15"]
```

The design considered several key issues:
1. How to differentiate between global and local variables
2. How to track the position of variables on the stack
3. How to maintain proper stack alignment for function calls
4. How to handle parameters passed in registers vs. on the stack

Sources: [22_Design_Locals/Readme.md:14-37](), [22_Design_Locals/Readme.md:110-116](), [62_Cleanup/cgn.c:257-293]()

### Lazy Evaluation Implementation

A more advanced challenge was implementing lazy evaluation for logical operators:

```mermaid
flowchart TD
    LE1["Problem: && and || need lazy evaluation"] --> 
    LE2["Short Circuit: Left operand may determine result"]
    LE2 --> 
    LE3["Implementation: gen_logandor()\nLabels for jumps"]
    LE3 --> 
    LE4["Solution: Conditional jumps based on left operand\nEvaluate right only when needed"]
```

The implementation used a similar approach to IF statements, with conditional jumps based on the left operand's value.

Sources: [55_Lazy_Evaluation/Readme.md:10-30](), [55_Lazy_Evaluation/Readme.md:64-104]()

## Conclusion and Future Directions

The ACWJ compiler successfully achieved its goal of self-compilation, demonstrating the viability of the incremental development approach. Part 61 outlines potential future directions:

1. **Code cleanup** - Refactoring and documentation improvements
2. **Bug fixes** - Addressing issues in the current implementation
3. **BNF grammar documentation** - Formally defining the supported language subset
4. **Feature additions** - Supporting variadic functions, shorts, etc.
5. **Register allocation improvement** - Implementing graph coloring allocation
6. **Optimization** - Adding AST and code generation optimizations
7. **Debugging support** - Enhancing GDB integration
8. **Additional backends** - Completing ARM support and adding others

The project serves as both a practical compiler implementation and an educational resource on compiler construction.

Sources: [61_What_Next/Readme.md:20-138]()

## Testing Framework

A simple but effective testing framework was implemented to validate the compiler's functionality at each stage:

```mermaid
flowchart TD
    TF1["Test Source Files\ninput*.c"] --> 
    TF2["mktests Script\nCompiles with GCC"]
    TF2 --> 
    TF3["Reference Output\nout.input*.c"]
    TF3 --> 
    TF4["runtests Script\nCompares compiler output with reference"]
```

This framework ensured that the compiler correctly implemented each feature and maintained backward compatibility as new features were added.

Sources: [21_More_Operators/tests/mktests:1-12]()

The development journey of the ACWJ compiler demonstrates how a complex system can be built incrementally, with each step building on a solid foundation of previously implemented functionality. This approach allowed for ongoing testing and validation, resulting in a robust, self-compiling compiler.
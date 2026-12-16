<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 2 Compiler Architecture · fetched 2026-11-17 -->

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


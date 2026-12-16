<!-- source: DeepWiki mcp.deepwiki.com · repo odin-lang/Odin · page 2 Compiler Architecture · fetched 2026-11-17 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/builtin/builtin.odin](base/builtin/builtin.odin)
- [base/intrinsics/intrinsics.odin](base/intrinsics/intrinsics.odin)
- [core/simd/simd.odin](core/simd/simd.odin)
- [src/check_builtin.cpp](src/check_builtin.cpp)
- [src/check_decl.cpp](src/check_decl.cpp)
- [src/check_expr.cpp](src/check_expr.cpp)
- [src/check_stmt.cpp](src/check_stmt.cpp)
- [src/check_type.cpp](src/check_type.cpp)
- [src/checker.cpp](src/checker.cpp)
- [src/checker.hpp](src/checker.hpp)
- [src/checker_builtin_procs.hpp](src/checker_builtin_procs.hpp)
- [src/entity.cpp](src/entity.cpp)
- [src/llvm_backend.cpp](src/llvm_backend.cpp)
- [src/llvm_backend.hpp](src/llvm_backend.hpp)
- [src/llvm_backend_const.cpp](src/llvm_backend_const.cpp)
- [src/llvm_backend_expr.cpp](src/llvm_backend_expr.cpp)
- [src/llvm_backend_general.cpp](src/llvm_backend_general.cpp)
- [src/llvm_backend_proc.cpp](src/llvm_backend_proc.cpp)
- [src/llvm_backend_stmt.cpp](src/llvm_backend_stmt.cpp)
- [src/llvm_backend_type.cpp](src/llvm_backend_type.cpp)
- [src/llvm_backend_utility.cpp](src/llvm_backend_utility.cpp)
- [src/parser.cpp](src/parser.cpp)
- [src/parser.hpp](src/parser.hpp)
- [src/tilde.cpp](src/tilde.cpp)
- [src/tilde.hpp](src/tilde.hpp)
- [src/tilde/tb.h](src/tilde/tb.h)
- [src/tilde/tb.lib](src/tilde/tb.lib)
- [src/tilde/tb_arena.h](src/tilde/tb_arena.h)
- [src/tilde_builtin.cpp](src/tilde_builtin.cpp)
- [src/tilde_const.cpp](src/tilde_const.cpp)
- [src/tilde_debug.cpp](src/tilde_debug.cpp)
- [src/tilde_expr.cpp](src/tilde_expr.cpp)
- [src/tilde_proc.cpp](src/tilde_proc.cpp)
- [src/tilde_stmt.cpp](src/tilde_stmt.cpp)
- [src/tilde_type_info.cpp](src/tilde_type_info.cpp)
- [src/types.cpp](src/types.cpp)

</details>



## Purpose and Scope

This document describes the overall architecture of the Odin programming language compiler, explaining how Odin source code is transformed into executable machine code. It focuses on the major components of the compiler pipeline and their interactions. For details about the standard library, see [Standard Library](#3). For platform-specific implementation details, see [Platform Support](#4).

## High-Level Architecture

The Odin compiler follows a traditional compiler design with distinct frontend and backend components, orchestrated by a command-line interface.

```mermaid
flowchart TD
    subgraph "Frontend"
        A["Source Code"] --> B["Tokenizer"]
        B --> C["Parser"]
        C --> D["Abstract Syntax Tree"]
        D --> E["Type Checker"]
    end
    subgraph "Backend"
        E --> F1["LLVM Backend"]
        E --> F2["TB Backend"]
        F1 --> G1["LLVM IR"]
        F2 --> G2["TB IR"]
        G1 --> H["Machine Code"]
        G2 --> H
    end
    subgraph "Command Line Interface"
        CLI["main.cpp"] --> BuildSettings["Build Settings"]
        CLI --> CommandParser["Command Parser"]
        CommandParser --> CompilationOrchestrator["Compilation Orchestrator"]
        CompilationOrchestrator --> Frontend
        CompilationOrchestrator --> Backend
        CompilationOrchestrator --> Linker["Linker"]
        H --> Linker
        Linker --> I["Executable"]
    end
```

Sources: [src/llvm_backend.cpp:1-26](), [src/checker.cpp:1-12](), [src/parser.cpp:1-15]()

## Frontend Components

### Tokenizer

The tokenizer converts source code text into a sequence of tokens, representing the lexical elements of the language:

- Keywords (e.g., `proc`, `if`, `for`)
- Identifiers (variable and function names)
- Literals (numbers, strings)
- Operators and punctuation

The tokenizer maintains position information for error reporting and preserves comments for documentation purposes.

```mermaid
flowchart LR
    A["Source Code"] --> B["Tokenizer"]
    B --> C["Token Stream"]
    C -- "Next token" --> D["Parser"]
    
    subgraph "Token Structure"
        T1["Token {"]
        T2["  kind: TokenKind"]
        T3["  string: String"]
        T4["  pos: TokenPos"]
        T5["}"]
    end
```

Sources: [src/parser.cpp:41-126]()

### Parser

The parser builds an Abstract Syntax Tree (AST) from the token stream. Each node in the AST represents a construct in the source code (expressions, statements, declarations).

```mermaid
flowchart TD
    A["Token Stream"] --> B["Parser"]
    B --> C["Abstract Syntax Tree"]
    
    subgraph "AST Node Types"
        D1["Expression Nodes"]
        D2["Statement Nodes"]
        D3["Declaration Nodes"]
        D4["Type Nodes"]
    end
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    
    subgraph "Expression Examples"
        E1["Ast_Ident"]
        E2["Ast_BinaryExpr"]
        E3["Ast_CallExpr"]
    end
    
    D1 --- E1
    D1 --- E2
    D1 --- E3
```

The parser handles error recovery and reporting for syntax errors. It allocates AST nodes using an arena allocator for efficient memory management.

Sources: [src/parser.cpp:136-485](), [src/parser.hpp:1-39]()

### Type Checker

The type checker performs semantic analysis on the AST, verifying type correctness and building the symbol tables. It's organized around a `CheckerContext` that contains information about the current compilation state.

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> Checker["Type Checker"]
    Checker --> TypedAST["Typed AST"]
    
    subgraph "Type Checker Components"
        Context["CheckerContext"]
        Context --> Scope["Current Scope"]
        Context --> Info["CheckerInfo"]
        Context --> Flags["State Flags"]
        
        Operations["Operations"]
        Operations --> C1["check_expr()"]
        Operations --> C2["check_stmt()"]
        Operations --> C3["check_decl()"]
        Operations --> C4["check_type()"]
    end
```

Key responsibilities of the type checker include:

- **Name Resolution**: Mapping identifiers to declarations
- **Type Checking**: Verifying type compatibility for operations
- **Type Inference**: Determining types for expressions
- **Scope Management**: Tracking variable visibility
- **Constant Evaluation**: Computing constant expressions
- **Dependency Tracking**: Ordering declarations correctly

The type checker builds a dependency graph to ensure that declarations are processed in the correct order, particularly for complex interdependencies.

Sources: [src/checker.cpp:214-826](), [src/check_expr.cpp:68-118](), [src/check_type.cpp:1-133](), [src/check_stmt.cpp:1-63]()

## Backend Components

### LLVM Backend

The LLVM backend translates the typed AST into LLVM Intermediate Representation (IR). This is the primary code generation path for Odin.

```mermaid
flowchart TD
    TypedAST["Typed AST"] --> LB["LLVM Backend"]
    LB --> LLVMIR["LLVM IR"]
    LLVMIR --> Optimizations["LLVM Optimization Passes"]
    Optimizations --> MachineCode["Target Machine Code"]
    
    subgraph "Key Components"
        LB_Modules["lbModule"]
        LB_Procedures["lbProcedure"]
        LB_Values["lbValue"]
        LB_Addr["lbAddr"]
    end
    
    subgraph "Generation Functions"
        G1["lb_build_expr()"]
        G2["lb_build_stmt()"]
        G3["lb_emit_proc()"]
        G4["lb_type()"]
    end
```

The LLVM backend handles:

- **Type Translation**: Converting Odin types to LLVM types
- **Expression Generation**: Generating IR for expressions
- **Statement Generation**: Translating control flow statements
- **Procedure Generation**: Compiling procedures with appropriate calling conventions
- **Memory Management**: Handling allocation and layout of data structures
- **Optimizations**: Configuring LLVM optimization passes

The backend leverages LLVM's optimization capabilities and target machine code generation to produce efficient executables.

Sources: [src/llvm_backend.cpp:15-60](), [src/llvm_backend.hpp:1-66](), [src/llvm_backend_proc.cpp:1-143](), [src/llvm_backend_expr.cpp:1-99]()

### TB Backend (Tiny Backend)

The TB (Tiny Backend) is an alternative backend used for specific platforms or compilation scenarios. It generates its own intermediate representation that's simpler than LLVM IR.

```mermaid
flowchart TD
    TypedAST["Typed AST"] --> TB["TB Backend"]
    TB --> TBIR["TB IR"]
    TBIR --> CodeGen["Code Generation"]
    CodeGen --> MachineCode["Target Machine Code"]
    
    subgraph "TB Components"
        TB_Proc["cgProcedure"]
        TB_Value["cgValue"]
        TB_Block["TB_Node (Control Block)"]
    end
```

The TB backend is used when LLVM is not available or for platforms where a simpler compilation strategy is preferred.

Sources: [src/tilde_stmt.cpp:1-7](), [src/tilde_proc.cpp:1-2](), [src/tilde_expr.cpp:1-1]()

## Command Line Interface

The command line interface parses command-line arguments, configures the build context, and orchestrates the compilation process.

```mermaid
flowchart TD
    Args["Command Line Arguments"] --> Parser["Command Parser"]
    Parser --> BuildContext["Build Context"]
    BuildContext --> CompilationProcess["Compilation Process"]
    
    CompilationProcess --> P1["Parse Source Files"]
    P1 --> P2["Check Code"]
    P2 --> P3["Generate IR"]
    P3 --> P4["Optimize"]
    P4 --> P5["Generate Machine Code"]
    P5 --> P6["Link"]
    P6 --> Output["Executable/Library"]
```

The command line interface handles:

- **Build Configuration**: Setting optimization levels, debug info, etc.
- **Package Management**: Resolving imports and package dependencies
- **Compilation Orchestration**: Invoking frontend and backend components
- **Error Reporting**: Displaying errors and warnings
- **Linking**: Combining object files with libraries

Sources: [src/checker.cpp:861-887]()

## Key Data Structures

### Abstract Syntax Tree (AST)

The AST represents the syntactic structure of the program, with different node types for various language constructs.

```mermaid
classDiagram
    class Ast {
        +AstKind kind
        +file_id
    }
    
    class Ast_Ident {
        +Token token
        +Entity* entity
    }
    
    class Ast_BinaryExpr {
        +Ast* left
        +Token op
        +Ast* right
    }
    
    class Ast_ProcLit {
        +Ast* type
        +Ast* body
        +Array~Ast*~ where_clauses
    }
    
    Ast <|-- Ast_Ident
    Ast <|-- Ast_BinaryExpr
    Ast <|-- Ast_ProcLit
```

Sources: [src/parser.cpp:128-168](), [src/parser.hpp:36-169]()

### Type System

Types in Odin are represented by the `Type` structure, with variants for different kinds of types.

```mermaid
classDiagram
    class Type {
        +TypeKind kind
        +atomic<i64> cached_size
        +atomic<i64> cached_align
        +atomic<u32> flags
    }
    
    class TypeBasic {
        +BasicKind kind
        +u32 flags
        +i64 size
        +String name
    }
    
    class TypeStruct {
        +Slice~Entity*~ fields
        +String* tags
        +i64* offsets
        +Scope* scope
        +bool is_polymorphic
    }
    
    class TypeProc {
        +Type* params
        +Type* results
        +int param_count
        +int result_count
        +ProcCallingConvention calling_convention
        +bool is_polymorphic
    }
    
    Type <|-- TypeBasic
    Type <|-- TypeStruct
    Type <|-- TypeProc
```

Sources: [src/types.cpp:1-135]()

### Entities

Entities represent declarations in the program, such as variables, constants, procedures, and types.

```mermaid
classDiagram
    class Entity {
        +EntityKind kind
        +Token token
        +Type* type
        +u32 flags
        +atomic<EntityState> state
    }
    
    class Entity_Variable {
        +Ast* init_expr
        +ExactValue default_value
        +CommentGroup* docs
    }
    
    class Entity_Procedure {
        +String link_name
        +u64 tags
        +ProcedureOptimizationMode optimization_mode
        +bool is_foreign
        +bool is_export
    }
    
    Entity <|-- Entity_Variable
    Entity <|-- Entity_Procedure
```

Sources: [src/entity.cpp:1-18]()

### Checker Context

The `CheckerContext` structure maintains the state of the type checking process, including scopes, declarations, and flags.

```mermaid
classDiagram
    class CheckerContext {
        +Checker* checker
        +CheckerInfo* info
        +Scope* scope
        +DeclInfo* decl
        +Type* type_hint
        +Ast* curr_proc
        +DeclInfo* curr_proc_decl
        +u32 state_flags
        +u32 stmt_flags
    }
```

Sources: [src/checker.hpp:72-90]()

## Compilation Process

The overall compilation process in Odin follows these steps:

1. **Tokenization**: Convert source code into tokens
2. **Parsing**: Build an AST from the tokens
3. **Type Checking**: Analyze the AST for semantic correctness
4. **IR Generation**: Translate the typed AST to LLVM IR or TB IR
5. **Optimization**: Apply optimization passes to the IR
6. **Code Generation**: Generate machine code for the target architecture
7. **Linking**: Combine the machine code with necessary libraries to produce the final executable

```mermaid
flowchart LR
    A["Source Code"] --> B["Tokenization"]
    B --> C["Parsing"]
    C --> D["Type Checking"]
    D --> E["IR Generation"]
    E --> F["Optimization"]
    F --> G["Code Generation"]
    G --> H["Linking"]
    H --> I["Executable"]
```

Sources: [src/checker.cpp:857-912](), [src/llvm_backend.cpp:27-99]()

## Feature Handling

### Polymorphism

Odin supports compile-time polymorphism through generic types and procedures. The compiler handles this through:

1. **Detection**: Identifying polymorphic declarations in the AST
2. **Specialization**: Generating concrete types based on usage
3. **Instantiation**: Creating specialized versions of procedures and types

```mermaid
flowchart TD
    P["Polymorphic Procedure/Type"] --> D["Detection"]
    D --> S["Specialization"]
    S --> I["Instantiation"]
    I --> C["Code Generation"]
```

Sources: [src/check_expr.cpp:364-642]()

### Type Information

Odin provides runtime type information through the `typeid` system. The compiler:

1. Tracks used types during compilation
2. Generates type information structures
3. Makes type information available at runtime

Sources: [src/checker.cpp:845-856](), [src/llvm_backend_general.cpp:1-17]()

## Conclusion

The Odin compiler architecture follows a traditional design with clear separation between frontend (parsing and type checking) and backend (code generation) components. It leverages the LLVM infrastructure for efficient code generation and optimization, while also providing an alternative backend for specialized needs. The modular approach allows for maintainability and extensibility of the compiler.

Sources: [src/checker.cpp](), [src/parser.cpp](), [src/llvm_backend.cpp](), [src/types.cpp]()

---


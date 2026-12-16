# Page: Compiler Architecture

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

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check_decl.cpp](src/check_decl.cpp)
- [src/check_expr.cpp](src/check_expr.cpp)
- [src/check_stmt.cpp](src/check_stmt.cpp)
- [src/check_type.cpp](src/check_type.cpp)
- [src/checker.cpp](src/checker.cpp)
- [src/checker.hpp](src/checker.hpp)
- [src/entity.cpp](src/entity.cpp)
- [src/parser.cpp](src/parser.cpp)
- [src/parser.hpp](src/parser.hpp)
- [src/types.cpp](src/types.cpp)

</details>



This page documents the Frontend component of the Odin compiler, which is responsible for processing Odin source code into a type-checked intermediate representation suitable for code generation. The Frontend consists of three main stages: tokenization, parsing, and type checking. For information about backend code generation, see [Backend](#2.2).

## Overview of Frontend Architecture

The Frontend transforms Odin source code through progressive stages of analysis and transformation:

1. **Tokenizer**: Breaks source code into tokens (lexical analysis)
2. **Parser**: Constructs Abstract Syntax Tree (AST) from tokens (syntactic analysis)
3. **Type Checker**: Performs semantic analysis on the AST, resolves identifiers, and verifies type correctness

```mermaid
flowchart TD
    SourceCode["Source Code"] --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST["Abstract Syntax Tree"]
    AST --> TypeChecker["Type Checker"]
    TypeChecker --> TypedAST["Typed AST"]
    
    style Tokenizer fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Parser fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TypeChecker fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/check_expr.cpp:40-126](), [src/parser.cpp:1-50](), [src/checker.cpp:1-50]()

## Tokenizer

The tokenizer (lexer) converts source text into a stream of tokens. It identifies language elements such as keywords, identifiers, literals, and operators, creating a sequence that can be processed by the parser.

Key token types in Odin include:

| Token Type | Description | Examples |
|------------|-------------|----------|
| Keywords   | Reserved words with special meaning | `if`, `for`, `proc`, `struct` |
| Identifiers | Names of variables, procedures, types | `foo`, `main`, `MyStruct` |
| Literals   | Constants in the source code | `123`, `3.14`, `"hello"` |
| Operators  | Symbols that perform operations | `+`, `-`, `==`, `:=` |
| Delimiters | Punctuation that groups elements | `{`, `}`, `(`, `)`, `,`, `;` |

The tokenizer handles special considerations such as:
- Comments (both line and block comments)
- String literals with escape sequences
- Number literals with various bases and suffixes
- Multi-character operators (e.g., `==`, `:=`, `->`)

Sources: [src/parser.cpp:40-124]()

## Parser

The parser transforms the token stream into an Abstract Syntax Tree (AST) representation of the program. The parser in Odin is a recursive descent parser that follows the language grammar to build a hierarchical structure representing the syntactic elements of the program.

```mermaid
flowchart TD
    TokenStream["Token Stream"] --> Parser
    Parser --> Declarations["Declarations"]
    Parser --> Statements["Statements"]
    Parser --> Expressions["Expressions"]
    Parser --> Types["Type Expressions"]
    
    Declarations --> AST["Abstract Syntax Tree"]
    Statements --> AST
    Expressions --> AST
    Types --> AST
```

Sources: [src/parser.cpp:128-486]()

### Key Parser Structures

The parser uses several key structures to organize its work:

- **`AstFile`**: Represents a single source file during parsing, containing:
  - Token stream and current position
  - Package information
  - Declarations list
  - Import statements
  - Error tracking

- **`AstPackage`**: Groups multiple source files into a package:
  - Collection of files
  - Package name and scope
  - Exported entities

- **`Parser`**: The main parser state:
  - Tracks imported files
  - Manages packages
  - Handles error reporting

Sources: [src/parser.hpp:89-157](), [src/parser.hpp:175-197](), [src/parser.hpp:205-234]()

### AST Node Structure

The AST is composed of various node types representing different language constructs:

```mermaid
classDiagram
    class Ast {
        +AstKind kind
        +u32 file_id
    }
    
    Ast <|-- Expr
    Ast <|-- Stmt
    Ast <|-- Decl
    Ast <|-- Type
    
    class Expr {
        +ExprKind expr_kind
    }
    
    class Stmt {
        +StmtKind stmt_kind
    }
    
    class Decl {
        +DeclKind decl_kind
    }
    
    class Type {
        +TypeKind type_kind
    }
    
    Expr <|-- Ident
    Expr <|-- BinaryExpr
    Expr <|-- CallExpr
    
    Stmt <|-- BlockStmt
    Stmt <|-- IfStmt
    Stmt <|-- ForStmt
    
    Decl <|-- ValueDecl
    Decl <|-- ForeignBlockDecl
    
    Type <|-- StructType
    Type <|-- ProcType
    Type <|-- PointerType
```

Sources: [src/parser.hpp:394-495](), [src/parser.cpp:129-146]()

## Type Checker

The type checker performs semantic analysis on the AST, including:
- Type checking and inference
- Name resolution
- Constant evaluation
- Package import resolution
- Procedure body verification
- Entity and scope management

This is the most complex part of the frontend, ensuring that the program is semantically valid according to Odin's type system rules.

### Type Checking Process

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> CheckPackages["Check Packages"]
    CheckPackages --> BuildScopes["Build Scopes"]
    BuildScopes --> CollectEntities["Collect Entities"]
    CollectEntities --> ResolveImports["Resolve Imports"]
    ResolveImports --> CheckDeclarations["Check Declarations"]
    CheckDeclarations --> CheckExpressions["Check Expressions"]
    CheckExpressions --> CheckStatements["Check Statements"]
    CheckStatements --> CheckProcedures["Check Procedures"]
    CheckProcedures --> CompleteCheck["Verification Complete"]
```

Sources: [src/checker.cpp:538-600](), [src/check_expr.cpp:40-127](), [src/check_stmt.cpp:64-143](), [src/check_decl.cpp:4-124]()

### Checker Context

The `CheckerContext` structure maintains the state needed during type checking:

```mermaid
classDiagram
    class CheckerContext {
        +Checker* checker
        +CheckerInfo* info
        +Scope* scope
        +Type* type_hint
        +DeclInfo* decl
        +AstPackage* pkg
        +AstFile* file
        +bool polymorphic_scope_allowed
        +bool in_enum_type
        +u32 state_flags
    }
    
    CheckerContext --> Checker
    CheckerContext --> CheckerInfo
    CheckerContext --> Scope
    CheckerContext --> Type
    CheckerContext --> DeclInfo
```

Sources: [src/checker.hpp:490-568]()

### Entities and Scopes

The type checker uses entities and scopes to manage named elements in the program:

- **Entity**: Represents a named "thing" in the language (variable, constant, type, procedure, etc.)
- **Scope**: A namespace containing a collection of entities

```mermaid
flowchart TD
    GlobalScope["Global Scope"] --> PackageScope1["Package Scope A"]
    GlobalScope --> PackageScope2["Package Scope B"]
    
    PackageScope1 --> FileScope1["File Scope A.1"]
    PackageScope1 --> FileScope2["File Scope A.2"]
    
    FileScope1 --> ProcScope1["Procedure Scope"]
    ProcScope1 --> BlockScope1["Block Scope"]
    
    BlockScope1 --> LocalEntity1["Local Entities"]
    ProcScope1 --> ParamEntity["Parameter Entities"]
    FileScope1 --> GlobalEntity["Global Entities"]
    PackageScope1 --> ExportedEntity["Exported Entities"]
```

Sources: [src/entity.cpp:7-45](), [src/checker.cpp:216-292]()

## Type System

The type system is a fundamental part of the Frontend, responsible for representing and checking types in Odin programs.

### Core Type Structure

```mermaid
classDiagram
    class Type {
        +TypeKind kind
        +u32 flags
        +i64 cached_size
        +i64 cached_align
    }
    
    Type <|-- Basic
    Type <|-- Named
    Type <|-- Pointer
    Type <|-- Array
    Type <|-- Slice
    Type <|-- DynamicArray
    Type <|-- Map
    Type <|-- Struct
    Type <|-- Union
    Type <|-- Enum
    Type <|-- Tuple
    Type <|-- Proc
    
    class Basic {
        +BasicKind kind
        +u32 flags
        +i64 size
        +String name
    }
    
    class Struct {
        +Slice~Entity*~ fields
        +String* tags
        +i64* offsets
        +Scope* scope
        +bool is_polymorphic
    }
    
    class Proc {
        +Scope* scope
        +Type* params
        +Type* results
        +i32 param_count
        +i32 result_count
        +bool is_polymorphic
    }
```

Sources: [src/types.cpp:5-91](), [src/types.cpp:124-178](), [src/types.cpp:296-334]()

### Type Checking Process

The type checking process involves several key operations:

1. **Type Resolution**: Converting type expressions into concrete type representations
2. **Type Checking**: Verifying that expressions have compatible types for operations
3. **Type Inference**: Determining types of expressions without explicit type annotations
4. **Subtype Checking**: Verifying compatibility between types in assignments and operations

```mermaid
flowchart TD
    CheckExpr["check_expr"] --> ExprBase["check_expr_base"]
    ExprBase --> CheckLiteral["Check Literal"]
    ExprBase --> CheckIdent["check_ident"]
    ExprBase --> CheckCall["Check Call"]
    ExprBase --> CheckUnary["Check Unary"]
    ExprBase --> CheckBinary["Check Binary"]
    
    CheckCall --> ResolveProc["Resolve Procedure"]
    CheckCall --> CheckArgs["Check Arguments"]
    CheckCall --> AssignTypes["Assign Result Types"]
    
    CheckIdent --> Lookup["Scope Lookup"]
    CheckIdent --> ResolveEntity["Resolve Entity"]
    
    ResolveEntity --> CheckPolymorphic["Check Polymorphic"]
    ResolveEntity --> AddDependency["Add Dependency"]
```

Sources: [src/check_expr.cpp:70-86](), [src/check_expr.cpp:661-713](), [src/check_expr.cpp:997-1022]()

## Key Frontend Functions

The frontend's workflow is implemented through these major functions:

| Function | Purpose | File |
|----------|---------|------|
| `check_expr` | Type checks an expression | [src/check_expr.cpp:70]() |
| `check_stmt` | Type checks a statement | [src/check_stmt.cpp:64]() |
| `check_type` | Resolves and verifies a type expression | [src/check_type.cpp:14]() |
| `check_init_variable` | Checks variable initialization | [src/check_decl.cpp:4]() |
| `scope_lookup` | Looks up an entity in a scope | [src/checker.cpp:427]() |
| `add_entity` | Adds an entity to a scope | [src/checker.cpp:490]() |
| `convert_to_typed` | Converts untyped values to typed values | [src/check_expr.cpp:82]() |
| `check_assignment` | Verifies type compatibility in assignments | [src/check_expr.cpp:1053]() |

Sources: [src/check_expr.cpp:70-93](), [src/check_stmt.cpp:64-143](), [src/check_type.cpp:1-40](), [src/check_decl.cpp:4-124]()

## Polymorphic Type Handling

The frontend supports polymorphic types, which allow for generic programming. This is handled through specialized systems:

```mermaid
flowchart TD
    PolyType["Polymorphic Type"] --> Specialization["Specialization Process"]
    Specialization --> CheckParams["Check Polymorphic Parameters"]
    CheckParams --> InstantiateType["Instantiate Type"]
    InstantiateType --> GenerateCode["Generate Specialized Code"]
    
    PolyType --> TypeInference["Type Inference"]
    TypeInference --> ConstraintSolving["Constraint Solving"]
    ConstraintSolving --> PropagateTypes["Propagate Types"]
```

Sources: [src/check_type.cpp:336-562](), [src/check_expr.cpp:364-653]()

## Error Handling

The Frontend implements comprehensive error handling to provide meaningful diagnostics:

1. **Syntax Errors**: Detected during parsing, such as missing tokens or invalid syntax
2. **Type Errors**: Type mismatches or incompatible operations
3. **Name Resolution Errors**: Undefined identifiers or ambiguous references
4. **Semantic Errors**: Other violations of language rules

Errors are presented with:
- Source location information (file, line, column)
- Error context and description
- Suggestions for fixing common issues (e.g., "Did you mean X?")

Sources: [src/parser.cpp:489-569](), [src/check_expr.cpp:153-216](), [src/check_expr.cpp:274-314]()

## Frontend Integration with Compiler

The Frontend communicates with other compiler components:

```mermaid
flowchart LR
    CLI["Command Line Interface"] --> Frontend
    Frontend --> AST["AST & Type Info"]
    AST --> LLVM["LLVM Backend"]
    AST --> TB["TB Backend"]
    
    Frontend --> SymbolTable["Symbol Table"]
    SymbolTable --> Backends["Backend Components"]
    
    subgraph "Frontend"
        Tokenizer
        Parser
        TypeChecker["Type Checker"]
    end
```

The Frontend's output (typed AST and symbol information) is used by:
- Backend code generators (LLVM and TB)
- Optimization passes
- Debug information generation
- Language tooling (if applicable)

Sources: [src/checker.cpp:538-600](), [src/checker.hpp:400-480]()

---

# Page: Type Checker

# Type Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check_decl.cpp](src/check_decl.cpp)
- [src/check_expr.cpp](src/check_expr.cpp)
- [src/check_stmt.cpp](src/check_stmt.cpp)
- [src/check_type.cpp](src/check_type.cpp)
- [src/checker.cpp](src/checker.cpp)
- [src/checker.hpp](src/checker.hpp)
- [src/entity.cpp](src/entity.cpp)
- [src/parser.cpp](src/parser.cpp)
- [src/parser.hpp](src/parser.hpp)
- [src/types.cpp](src/types.cpp)

</details>



The type checker is a fundamental component of the Odin compiler responsible for static analysis and verification of type safety throughout the program. It ensures that operations are performed on compatible types, expressions have appropriate types, and type conversions are valid according to the language rules.

This document focuses on the design and implementation of the type checker in the Odin compiler. For information about the parser that creates the AST before type checking, see [Parser](#2.1.2), and for information about the backend code generation that follows type checking, see [Backend](#2.2).

## Core Concepts and Components

The type checker implements several core concepts:

- **Type Verification**: Ensuring expressions have appropriate types for their context
- **Type Inference**: Deducing types of expressions and variables when not explicitly specified
- **Type Compatibility**: Determining if one type can be assigned to or compared with another
- **Polymorphic Type Resolution**: Handling generic types and polymorphic procedures

### Key Data Structures

```mermaid
classDiagram
    class CheckerContext {
        +Checker* checker
        +Scope* scope
        +DeclInfo* decl
        +Type* type_hint
        +i32 stmt_flags
        +bool in_enum_type
        +bool allow_polymorphic_types
        +bool no_polymorphic_errors
        +bool in_polymorphic_specialization
    }
    
    class Operand {
        +AddressingMode mode
        +Type* type
        +ExactValue value
        +Ast* expr
        +BuiltinProcId builtin_id
        +Entity* proc_group
    }
    
    class Type {
        +TypeKind kind
        +union {TypeBasic, TypePointer, ...} variants
        +i64 cached_size
        +i64 cached_align
        +u32 flags
    }
    
    class Entity {
        +EntityKind kind
        +u64 id
        +u64 flags
        +EntityState state
        +Token token
        +Scope* scope
        +Type* type
        +Ast* identifier
        +DeclInfo* decl_info
    }
    
    CheckerContext --> Checker: refers to
    CheckerContext --> Scope: current scope
    CheckerContext --> DeclInfo: current declaration
    Operand --> Type: result type
    Operand --> Ast: source expression
    Entity --> Type: associated type
```

Sources: [src/checker.hpp:35-167](). [src/entity.cpp:162-287](). [src/types.cpp:321-334]().

### Type Addressing Modes

The `AddressingMode` enum represents how an expression's value is addressed in memory. This is crucial for determining valid operations on expressions.

| Mode | Description | Examples |
|------|-------------|----------|
| `Addressing_Invalid` | Invalid value | Type checking error |
| `Addressing_NoValue` | Expression produces no value | Procedure calls with no return value |
| `Addressing_Value` | Computed value (rvalue) | Expressions like `a + b` |
| `Addressing_Variable` | Addressable variable (lvalue) | Variable references |
| `Addressing_Constant` | Compile-time constant | Numeric literals, constant values |
| `Addressing_Type` | A type expression | Type literals like `int` |
| `Addressing_ProcGroup` | Procedure group (overloaded) | Overloaded procedure names |
| `Addressing_MapIndex` | Map index expression | Map lookups |
| `Addressing_OptionalOk` | Optional value with boolean | Results from operations that can fail |

Sources: [src/parser.hpp:9-28](). [src/check_expr.cpp:70-84]().

## Type Checking Process

The type checking process follows the AST traversal pattern. The entry point functions include `check_expr`, `check_stmt`, and `check_type`.

```mermaid
flowchart TD
    A["AST Node"] --> B{"Node Type?"}
    
    B -->|"Expression"| C["check_expr()"]
    B -->|"Statement"| D["check_stmt()"]
    B -->|"Type"| E["check_type()"]
    
    C --> C1["check_expr_base()"]
    C1 --> C2{"Expression Kind?"}
    C2 -->|"Binary"| C3["check binary expression"]
    C2 -->|"Unary"| C4["check unary expression"]
    C2 -->|"Call"| C5["check call expression"]
    C2 -->|"..."| C6["..."]
    
    D --> D1{"Statement Kind?"}
    D1 -->|"Assignment"| D2["check assignment"]
    D1 -->|"Declaration"| D3["check declaration"]
    D1 -->|"If/For/etc"| D4["check control flow"]
    D1 -->|"..."| D5["..."]
    
    E --> E1["resolve type expressions"]
    E1 --> E2["build type structure"]
```

Sources: [src/check_expr.cpp:69-84](). [src/check_stmt.cpp:64-143](). [src/check_type.cpp:32-63]().

### Type Checking Context

The `CheckerContext` carries important state through the type checking process, including:

- The current scope (`scope`)
- The current declaration being checked (`decl`)
- Type hints for expressions (`type_hint`)
- Statement flags for control flow (`stmt_flags`)
- Polymorphic type handling flags (`allow_polymorphic_types`, `no_polymorphic_errors`)

Sources: [src/checker.hpp:355-500]().

## Special Type Checking Features

### Type Distance and Assignment Compatibility

The Odin type checker uses a "type distance" metric to determine how compatible types are for assignment or conversion. The function `check_distance_between_types` calculates this distance:

```mermaid
flowchart TD
    A["check_distance_between_types(source, target)"] --> B{"Are types identical?"}
    B -->|"Yes"| C["Distance = 0 (exact match)"]
    B -->|"No"| D{"Source untyped?"}
    
    D -->|"Yes"| E["Calculate distance based on\nuntyped to typed conversion"]
    D -->|"No"| F{"Special cases?"}
    
    F -->|"Enum ↔ Base Type"| G["Distance = 3"]
    F -->|"Pointer ↔ rawptr"| H["Distance = 5"]
    F -->|"Union variants"| I["Check each variant"]
    F -->|"Polymorphic types"| J["Check type specialization"]
    F -->|"Any type target"| K["Distance = MAX (lowest priority)"]
    F -->|"None of the above"| L["Distance = -1 (incompatible)"]
```

Sources: [src/check_expr.cpp:661-980]().

### Type Inference

Odin supports type inference where the type of a variable can be deduced from its initialization expression. During assignment checking, the type checker handles this scenario:

```mermaid
flowchart TD
    A["check_init_variable"] --> B{"Variable has explicit type?"}
    
    B -->|"Yes"| C["Check assignment compatibility"]
    B -->|"No"| D["Infer type from expression"]
    
    D --> E{"Is expression typed?"}
    E -->|"Yes"| F["Use expression type"]
    E -->|"No, untyped"| G["Convert to default type"]
    
    G --> H{"Is untyped nil?"}
    H -->|"Yes"| I["Error: cannot use untyped nil"]
    H -->|"No"| J["Use default type for constant"]
    
    F --> K["Assign inferred type to variable"]
    J --> K
```

Sources: [src/check_decl.cpp:4-124]().

### Polymorphic Type Checking

Polymorphic type checking is a complex aspect of the type checker, involving specialized functions to handle generic types and instantiation:

```mermaid
flowchart TD
    A["check_polymorphic_procedure_assignment"] --> B{"Is polymorphic?"}
    B -->|"Yes"| C["find_or_generate_polymorphic_procedure"]
    B -->|"No"| D["Regular type checking"]
    
    C --> E{"Found in cache?"}
    E -->|"Yes"| F["Use cached instantiation"]
    E -->|"No"| G["Create specialized instance"]
    
    G --> H["Clone AST nodes"]
    H --> I["Check specialized procedure type"]
    I --> J["Add to polymorphic cache"]
    J --> K["Schedule for checking"]
```

Sources: [src/check_expr.cpp:364-642]().

## Error Handling and Reporting

The type checker reports detailed error messages when type inconsistencies are found. It provides suggestions when possible, such as for mistyped identifiers:

```mermaid
flowchart TD
    A["Type error detected"] --> B["Format error message"]
    B --> C{"Can suggest alternative?"}
    
    C -->|"Yes"| D["Add 'Did you mean?' suggestions"]
    C -->|"No"| E["Show basic error"]
    
    D --> F["check_did_you_mean_print()"]
    E --> G["error() / error_line()"]
    
    F --> H["Final error output"]
    G --> H
```

Sources: [src/check_expr.cpp:153-216](). [src/parser.cpp:489-568]().

## Type Checking Special Cases

### Map Types

```mermaid
flowchart TD
    A["Map operation"] --> B{"Operation type?"}
    
    B -->|"Index (get)"| C["add_map_get_dependencies()"]
    B -->|"Assignment (set)"| D["add_map_set_dependencies()"]
    B -->|"Reserve"| E["add_map_reserve_dependencies()"]
    
    C --> F["Add runtime dependency"]
    D --> F
    E --> F
```

Sources: [src/check_expr.cpp:309-338]().

### Subtype Relationships

Odin supports subtyping relationships through special entity flags:

```mermaid
flowchart TD
    A["check_struct_fields"] --> B["Process field attributes"]
    
    B --> C{"Field has 'using'?"}
    C -->|"Yes"| D["Add EntityFlag_Using"]
    C -->|"No"| E{"Field has 'subtype'?"}
    
    E -->|"Yes"| F["Add EntityFlag_Subtype"]
    E -->|"No"| G["Standard field"]
    
    D --> H["populate_using_entity_scope()"]
    F --> I["Check field type allows subtyping"]
```

Sources: [src/check_type.cpp:103-224]().

## Optimization and Performance

The type checker employs several optimization strategies:

1. **Type Caching**: Type information is cached to avoid redundant computation
2. **Lazy Type Checking**: Some types are only fully resolved when needed
3. **Polymorphic Specialization Cache**: Specialized versions of polymorphic procedures are cached

```mermaid
flowchart TD
    A["Type Checker Optimization"] --> B["Type Caching"]
    A --> C["Polymorphic Specialization Cache"]
    A --> D["Lazy Type Checking"]
    
    B --> B1["cached_size, cached_align in Type struct"]
    C --> C1["GenProcsData cache in Entity.Procedure"]
    D --> D1["AstFile_IsLazy flag"]
```

Sources: [src/types.cpp:330-333](). [src/entity.cpp:249-251]().

## Integration with the Compiler Pipeline

The type checker sits between the parser and the backend code generation:

```mermaid
flowchart LR
    A["Parser"] --> B["AST"]
    B --> C["Type Checker"]
    C --> D["Checked AST with Types"]
    D --> E["Backend (LLVM/TB)"]
    
    C --> C1["check_file"]
    C1 --> C2["check_scope_decls"]
    C2 --> C3["check_entity_decl"]
```

Sources: [src/checker.cpp:11-14](). [src/check_scope.cpp:342-362]().

---

# Page: Backend

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/builtin/builtin.odin](base/builtin/builtin.odin)
- [base/intrinsics/intrinsics.odin](base/intrinsics/intrinsics.odin)
- [core/simd/simd.odin](core/simd/simd.odin)
- [src/check_builtin.cpp](src/check_builtin.cpp)
- [src/checker_builtin_procs.hpp](src/checker_builtin_procs.hpp)
- [src/llvm_backend.cpp](src/llvm_backend.cpp)
- [src/llvm_backend.hpp](src/llvm_backend.hpp)
- [src/llvm_backend_const.cpp](src/llvm_backend_const.cpp)
- [src/llvm_backend_expr.cpp](src/llvm_backend_expr.cpp)
- [src/llvm_backend_general.cpp](src/llvm_backend_general.cpp)
- [src/llvm_backend_proc.cpp](src/llvm_backend_proc.cpp)
- [src/llvm_backend_stmt.cpp](src/llvm_backend_stmt.cpp)
- [src/llvm_backend_type.cpp](src/llvm_backend_type.cpp)
- [src/llvm_backend_utility.cpp](src/llvm_backend_utility.cpp)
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

</details>



The Backend component of the Odin compiler transforms the typed Abstract Syntax Tree (AST) produced by the Frontend into machine code. It serves as the final stage of the compilation process, determining how Odin language constructs translate into executable instructions for the target platform.

Odin supports two backend implementations:

1. **LLVM Backend**: Uses the LLVM (Low Level Virtual Machine) compiler infrastructure for code generation, optimization, and target-specific code emission. This is the primary backend.
2. **TB Backend**: A custom "Tiny Backend" alternative that provides a simpler code generation path.

For information about the Frontend components that feed into the Backend, see [Frontend](#2.1).

## Compiler Pipeline

The backend fits into the larger compiler pipeline as follows:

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
        CLI --> CompilationOrchestrator["Compilation Orchestrator"]
        CompilationOrchestrator --> Frontend
        CompilationOrchestrator --> Backend
        CompilationOrchestrator --> Linker["Linker"]
        H --> Linker
        Linker --> I["Executable"]
    end
```

Sources: [src/llvm_backend.cpp:15-26](), [src/llvm_backend.hpp:1-63]()

## Backend Selection

The choice between LLVM and TB backends is determined through build configuration parameters. LLVM is the default and most comprehensive backend, while TB can be selected for specific use cases.

The selection happens in the initialization of the generator:

```mermaid
flowchart TD
    Start["Compilation Start"] --> CheckCLI["Check Command Line Arguments"]
    CheckCLI --> BackendSelection["Backend Selection"]
    BackendSelection -- "Default/LLVM Selected" --> InitLLVM["Initialize LLVM Backend"]
    BackendSelection -- "TB Selected" --> InitTB["Initialize TB Backend"]
    InitLLVM --> BackendInit["Initialize Selected Backend"]
    InitTB --> BackendInit
    BackendInit --> CompileCode["Continue Compilation"]
```

Sources: [src/llvm_backend.cpp:116-172](), [src/tilde.cpp:1-10]()

## Architecture Components

Both backends share similar abstract concepts but implement them differently:

| Concept | LLVM Backend | TB Backend | Purpose |
|---------|-------------|------------|---------|
| Generator | `lbGenerator` | `cgGenerator` | Orchestrates code generation |
| Module | `lbModule` | `cgModule` | Container for code and data |
| Procedure | `lbProcedure` | `cgProcedure` | Represents a function with code |
| Value | `lbValue` | `cgValue` | Represents a typed value |
| Address | `lbAddr` | `cgAddr` | Represents a memory location |
| Block | `lbBlock` | N/A (uses control regions) | Represents basic blocks for control flow |

Sources: [src/llvm_backend.hpp:70-430](), [src/tilde.hpp:1-200]()

## LLVM Backend

The LLVM backend is the primary implementation and provides a comprehensive feature set. It translates the AST into LLVM IR, which gets optimized and transformed into machine code by the LLVM libraries.

### Key Data Structures

```mermaid
classDiagram
    class lbGenerator {
        +CheckerInfo *info
        +PtrMap modules
        +lbModule default_module
        +MPSCQueue entities_to_correct_linkage
    }
    class lbModule {
        +LLVMModuleRef mod
        +LLVMContextRef ctx
        +lbGenerator *gen
        +LLVMTargetMachineRef target_machine
        +CheckerInfo *info
        +PtrMap types
        +PtrMap values
        +StringMap members
        +StringMap procedures
        +Array procedures_to_generate
    }
    class lbProcedure {
        +Entity *entity
        +lbModule *module
        +String name
        +Type *type
        +LLVMValueRef value
        +LLVMBuilderRef builder
        +lbBlock *curr_block
        +Array blocks
        +Array defer_stmts
    }
    class lbValue {
        +LLVMValueRef value
        +Type *type
    }
    class lbAddr {
        +lbAddrKind kind
        +lbValue addr
    }
    
    lbGenerator --> lbModule : contains
    lbModule --> lbProcedure : contains
    lbProcedure --> lbValue : uses
    lbProcedure --> lbAddr : uses
```

Sources: [src/llvm_backend.hpp:70-125](), [src/llvm_backend.hpp:145-200](), [src/llvm_backend.hpp:225-240](), [src/llvm_backend.hpp:320-385]()

### File Organization

The LLVM backend is organized into multiple files, each handling different aspects of code generation:

| File | Purpose |
|------|---------|
| `llvm_backend.cpp` | Main entry point and core functionality |
| `llvm_backend.hpp` | Core data structure definitions |
| `llvm_backend_proc.cpp` | Procedure generation and management |
| `llvm_backend_expr.cpp` | Expression translation |
| `llvm_backend_stmt.cpp` | Statement translation |
| `llvm_backend_type.cpp` | Type handling and conversion |
| `llvm_backend_const.cpp` | Constant value handling |
| `llvm_backend_general.cpp` | General utilities and initialization |
| `llvm_backend_utility.cpp` | Additional utilities |
| `llvm_backend_debug.cpp` | Debug information generation |
| `llvm_backend_opt.cpp` | Optimization passes |

Sources: [src/llvm_backend.cpp:15-26](), [src/llvm_backend_proc.cpp:1-30](), [src/llvm_backend_expr.cpp:1-30](), [src/llvm_backend_general.cpp:1-30]()

### Code Generation Process

The LLVM backend follows these steps to generate code:

1. **Initialization**: Create LLVM modules and contexts
2. **Entity Processing**: Create LLVM values for entities (variables, procedures, etc.)
3. **Procedure Generation**: Generate code for each procedure body
4. **Optimization**: Apply optimization passes to the generated LLVM IR
5. **Target Code Generation**: Generate target-specific machine code

```mermaid
flowchart TD
    AST["Typed AST"] --> InitModule["Initialize Module"]
    InitModule --> ProcessEntities["Process Entities"]
    ProcessEntities --> GenerateProcedures["Generate Procedures"]
    GenerateProcedures --> GenerateGlobals["Generate Globals"]
    GenerateGlobals --> ApplyOptimizations["Apply Optimizations"]
    ApplyOptimizations --> GenerateCode["Generate Target Code"]
    GenerateCode --> Output["Object Files/Machine Code"]
```

Sources: [src/llvm_backend.cpp:116-172](), [src/llvm_backend_proc.cpp:67-365]()

### Procedure Generation

Procedures are a key part of the backend. The generation process includes:

1. Creating an LLVM function with the correct signature
2. Setting function attributes (calling convention, optimization flags, etc.)
3. Creating basic blocks for the function body
4. Generating code for parameters and local variables
5. Translating statements in the function body
6. Handling deferred statements correctly
7. Generating appropriate return code

```mermaid
flowchart TD
    Entity["Entity_Procedure"] --> CreateProc["Create Procedure"]
    CreateProc --> SetAttributes["Set Function Attributes"]
    SetAttributes --> CreateBlocks["Create Initial Blocks"]
    CreateBlocks --> ProcessParams["Process Parameters"]
    ProcessParams --> GenerateBody["Generate Function Body"]
    GenerateBody --> HandleDefers["Handle Deferred Statements"]
    HandleDefers --> GenerateReturn["Generate Return Code"]
```

Sources: [src/llvm_backend_proc.cpp:67-365](), [src/llvm_backend_stmt.cpp:1-100]()

## TB Backend

The TB (Tiny Backend) is an alternative backend that uses a custom IR and code generation approach. It's designed to be simpler and potentially faster for some use cases.

### Key Data Structures

```mermaid
classDiagram
    class cgGenerator {
        +cgModule *mod
    }
    class cgModule {
        +TB_Module *mod
        +cgGenerator *gen
    }
    class cgProcedure {
        +TB_Function *func
        +cgModule *module
        +Entity *entity
    }
    class cgValue {
        +cgValueKind kind
        +TB_Node *node
        +Type *type
    }
    
    cgGenerator --> cgModule : contains
    cgModule --> cgProcedure : contains
    cgProcedure --> cgValue : uses
```

Sources: [src/tilde.hpp:1-200](), [src/tilde_proc.cpp:1-50]()

### File Organization

The TB backend is organized into similar components as the LLVM backend:

| File | Purpose |
|------|---------|
| `tilde.cpp` | Main entry point and initialization |
| `tilde.hpp` | Core data structure definitions |
| `tilde_proc.cpp` | Procedure generation |
| `tilde_expr.cpp` | Expression translation |
| `tilde_stmt.cpp` | Statement translation |
| `tilde_const.cpp` | Constant handling |
| `tilde_type_info.cpp` | Type information |
| `tilde_debug.cpp` | Debug information |
| `tilde_builtin.cpp` | Built-in function handling |

Sources: [src/tilde.cpp:1-10](), [src/tilde_stmt.cpp:1-30](), [src/tilde_expr.cpp:1-30]()

## Feature Support

Both backends support core Odin language features, but with some implementation differences:

### SIMD Operations

SIMD (Single Instruction Multiple Data) operations are supported by both backends, allowing vectorized computations:

```mermaid
flowchart TD
    SIMD["SIMD Support"] --> DataTypes["SIMD Data Types"]
    SIMD --> Operations["SIMD Operations"]
    
    DataTypes --> VecTypes["#simd[N]T Type"]
    
    Operations --> Arithmetic["Arithmetic (add/sub/mul/div)"]
    Operations --> Comparison["Comparisons (eq/ne/lt/gt/le/ge)"]
    Operations --> Manipulation["Manipulation (extract/replace)"]
    Operations --> DataMovement["Data Movement (gather/scatter)"]
    Operations --> Reduction["Reduction (reduce_add/min/max)"]
```

Sources: [src/check_builtin.cpp:423-507](), [src/llvm_backend_expr.cpp:286-320](), [core/simd/simd.odin:1-50]()

### Atomic Operations

Both backends provide support for atomic operations essential for concurrent programming:

```mermaid
flowchart TD
    Atomic["Atomic Operations"] --> Memory["Memory Operations"]
    Atomic --> Arithmetic["Arithmetic Operations"]
    Atomic --> Exchange["Exchange Operations"]
    
    Memory --> Load["atomic_load"]
    Memory --> Store["atomic_store"]
    Memory --> Fence["atomic_fence"]
    
    Arithmetic --> Add["atomic_add"]
    Arithmetic --> Sub["atomic_sub"]
    Arithmetic --> And["atomic_and"]
    Arithmetic --> Or["atomic_or"]
    Arithmetic --> Xor["atomic_xor"]
    
    Exchange --> Exchange["atomic_exchange"]
    Exchange --> CompareExchange["atomic_compare_exchange"]
```

Sources: [src/check_builtin.cpp:393-419](), [src/llvm_backend.hpp:103-129]()

### Foreign Function Interface

The backends support interfacing with foreign functions and libraries:

```mermaid
flowchart TD
    FFI["Foreign Function Interface"] --> Libraries["Foreign Libraries"]
    FFI --> Procedures["Foreign Procedures"]
    FFI --> Types["Foreign Types"]
    
    Libraries --> Load["Library Loading"]
    Libraries --> Path["Library Path Resolution"]
    
    Procedures --> Calling["Calling Conventions"]
    Procedures --> LinkName["Link Name Resolution"]
    
    Types --> ABIMapping["ABI Type Mapping"]
    Types --> StructLayout["Struct Layout Compatibility"]
```

Sources: [src/llvm_backend.cpp:101-113](), [src/llvm_backend_proc.cpp:132-135]()

## Platform Support

Both backends support multiple platforms and architectures:

| Platform | LLVM Backend | TB Backend |
|----------|-------------|------------|
| Windows | Full support | Full support |
| Linux | Full support | Full support |
| macOS/Darwin | Full support | Full support |
| FreeBSD | Full support | Limited support |
| NetBSD | Full support | Limited support |
| WebAssembly | Full support | Limited support |

| Architecture | LLVM Backend | TB Backend |
|--------------|-------------|------------|
| x86-64 | Full support | Full support |
| ARM64 | Full support | Full support |
| RISCV64 | Full support | Limited support |
| WebAssembly | Full support | Limited support |

Sources: [src/llvm_backend.cpp:27-47](), [src/llvm_backend_expr.cpp:510-549]()

## Optimization 

The backend applies various optimizations to improve the performance of the generated code:

```mermaid
flowchart TD
    IR["Intermediate Representation"] --> Function["Function-Level Optimizations"]
    IR --> Module["Module-Level Optimizations"]
    
    Function --> Inline["Inlining"]
    Function --> ConstProp["Constant Propagation"]
    Function --> DCE["Dead Code Elimination"]
    Function --> CSE["Common Subexpression Elimination"]
    
    Module --> GlobalOpt["Global Optimizations"]
    Module --> IPO["Interprocedural Optimizations"]
    Module --> Vectorization["Auto-Vectorization"]
```

Sources: [src/llvm_backend.cpp:789-937](), [src/llvm_backend.hpp:133-138]()

## Debug Information

Both backends generate debug information to support debugging tools:

```mermaid
flowchart TD
    DebugInfo["Debug Information"] --> Types["Type Information"]
    DebugInfo --> Locations["Source Locations"]
    DebugInfo --> Variables["Variable Information"]
    DebugInfo --> Functions["Function Information"]
    
    Types --> DITypes["Debug Type Records"]
    Locations --> LineInfo["Line Number Information"]
    Variables --> LocalVars["Local Variable Records"]
    Variables --> GlobalVars["Global Variable Records"]
    Functions --> FuncParams["Parameter Records"]
    Functions --> FuncLocals["Local Variable Scope"]
```

Sources: [src/llvm_backend_proc.cpp:280-333](), [src/llvm_backend.hpp:191-194]()

## Extension Points

The modular design of the backend system allows for various extension points:

1. **Adding Target Support**: Supporting new platforms or architectures
2. **Custom Optimization Passes**: Adding specialized optimizations
3. **New LLVM Features**: Integrating features from newer LLVM versions
4. **Alternative Backends**: Implementing new backends beyond LLVM and TB

Sources: [src/llvm_backend.hpp:57-63](), [src/llvm_backend.cpp:15-26]()

---

# Page: LLVM Backend

# LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/builtin/builtin.odin](base/builtin/builtin.odin)
- [base/intrinsics/intrinsics.odin](base/intrinsics/intrinsics.odin)
- [core/simd/simd.odin](core/simd/simd.odin)
- [src/check_builtin.cpp](src/check_builtin.cpp)
- [src/checker_builtin_procs.hpp](src/checker_builtin_procs.hpp)
- [src/llvm_backend.cpp](src/llvm_backend.cpp)
- [src/llvm_backend.hpp](src/llvm_backend.hpp)
- [src/llvm_backend_const.cpp](src/llvm_backend_const.cpp)
- [src/llvm_backend_expr.cpp](src/llvm_backend_expr.cpp)
- [src/llvm_backend_general.cpp](src/llvm_backend_general.cpp)
- [src/llvm_backend_proc.cpp](src/llvm_backend_proc.cpp)
- [src/llvm_backend_stmt.cpp](src/llvm_backend_stmt.cpp)
- [src/llvm_backend_type.cpp](src/llvm_backend_type.cpp)
- [src/llvm_backend_utility.cpp](src/llvm_backend_utility.cpp)

</details>



This page documents the LLVM Backend system in the Odin compiler, which transforms the Odin intermediate representation into LLVM IR (Intermediate Representation). The LLVM Backend is a critical component in the compilation pipeline, serving as the bridge between Odin's high-level language features and low-level machine code generation.

For information about the alternative backend, see [TB Backend](#2.2.2).

## Overview

The LLVM Backend takes typed abstract syntax trees (ASTs) from the Odin frontend and translates them into LLVM IR, which is then processed by LLVM's optimization and code generation pipeline to produce machine code. The backend handles various aspects of code generation, including type conversion, constant folding, memory layout, function calls, and platform-specific features.

```mermaid
flowchart TB
    subgraph "Odin Compiler"
        FE["Frontend (Parser, Type Checker)"]
        LLVM_BE["LLVM Backend"]
        
        FE -->|"Typed AST"| LLVM_BE
    end
    
    subgraph "LLVM Infrastructure"
        LLVM_IR["LLVM IR"]
        OPT["LLVM Optimization Passes"]
        CODEGEN["LLVM Code Generation"]
    end
    
    LLVM_BE -->|"Generates"| LLVM_IR
    LLVM_IR --> OPT
    OPT --> CODEGEN
    CODEGEN -->|"Object Files"| LINKER["Linker"]
    LINKER --> EXECUTABLE["Executable"]
```

Sources: [src/llvm_backend.hpp:59-66](), [src/llvm_backend.cpp:15-26]()

## Architecture

The LLVM Backend is comprised of several interrelated components that collectively transform Odin code into LLVM IR. The backend is integrated with LLVM through the LLVM-C API, which provides bindings to the core LLVM functionality.

```mermaid
classDiagram
    class lbGenerator {
        CheckerInfo* info
        PtrMap modules
        lbModule default_module
        MPSCQueue entities_to_correct_linkage
    }
    
    class lbModule {
        LLVMModuleRef mod
        LLVMContextRef ctx
        lbGenerator* gen
        PtrMap types
        PtrMap values
        StringMap members
        StringMap procedures
        Array procedures_to_generate
    }
    
    class lbProcedure {
        Entity* entity
        lbModule* module
        String name
        Type* type
        LLVMValueRef value
        LLVMBuilderRef builder
        lbAddr return_ptr
        Array defer_stmts
        Array blocks
    }
    
    class lbValue {
        LLVMValueRef value
        Type* type
    }
    
    class lbAddr {
        lbAddrKind kind
        lbValue addr
    }
    
    class lbBlock {
        LLVMBasicBlockRef block
        Scope* scope
        Array preds
        Array succs
    }
    
    lbGenerator "1" -- "*" lbModule : owns
    lbModule "1" -- "*" lbProcedure : contains
    lbProcedure "1" -- "*" lbBlock : contains
    lbProcedure --> lbValue : creates
    lbProcedure --> lbAddr : manages
```

Sources: [src/llvm_backend.hpp:70-386]()

### Core Components

1. **lbGenerator** - The top-level structure that manages the code generation process and holds references to all modules.
2. **lbModule** - Represents an LLVM module, which is a translation unit for code generation.
3. **lbProcedure** - Represents a procedure (function) and contains the state needed for generating its code.
4. **lbValue** - Pairs an LLVM value with its corresponding Odin type, simplifying type tracking.
5. **lbAddr** - Represents memory addresses with additional information about their nature (e.g., map elements, context, SIMD, etc.).
6. **lbBlock** - Represents a basic block in LLVM IR, which is a sequence of instructions with a single entry and exit.

Sources: [src/llvm_backend.hpp:70-255](), [src/llvm_backend_general.cpp:18-166]()

## Initialization and Setup

The LLVM Backend is initialized in a sequence of steps that prepare the necessary structures for code generation.

### Generator Initialization

The generator setup initializes the LLVM context, creates modules for packages, and prepares data structures for tracking entities and procedures.

```mermaid
sequenceDiagram
    participant C as "Compiler"
    participant G as "lbGenerator"
    participant M as "lbModule"
    participant LLVM as "LLVM API"
    
    C->>G: lb_init_generator(gen, c)
    G->>LLVM: Initialize LLVM infrastructure
    loop Each Package
        G->>M: lb_init_module(m, c)
        M->>LLVM: LLVMModuleCreateWithNameInContext()
        M->>LLVM: LLVMContextCreate()
        M->>M: Initialize maps and arrays
    end
    G->>G: Setup default module
```

Sources: [src/llvm_backend_general.cpp:116-177]()

### Module Setup

Each module is initialized with a module name, LLVM context, and data structures for tracking types, values, and procedures.

```
lb_init_module(m, c):
  1. Generate module name (from package/file name)
  2. Create LLVM context and module
  3. Setup debug metadata if debugging is enabled
  4. Initialize maps for types, values, procedures, etc.
  5. Create dummy builder for constant evaluation
```

Sources: [src/llvm_backend_general.cpp:18-114]()

## Type Management

The LLVM Backend must translate Odin's rich type system into LLVM's type system. This includes handling basic types, structs, arrays, slices, and more complex types like unions and polymorphic types.

### Type Conversion

The `lb_type` function is the core type conversion function that maps Odin types to LLVM types.

```
lb_type(module, type):
  1. Check for cached type
  2. Determine LLVM type based on Odin type kind:
     - Basic types → LLVM primitive types
     - Pointers → LLVM pointer types
     - Arrays → LLVM array types
     - Structs → LLVM struct types (handling field layout)
     - Unions → LLVM struct types with appropriate size
     - Procedures → LLVM function types
  3. Cache and return type
```

The backend also manages type information for runtime type reflection through the type information tables.

Sources: [src/llvm_backend_type.cpp:1-320]()

## Procedure Generation

Procedures (functions) are a fundamental unit of code generation in the LLVM Backend. The backend handles procedure creation, parameter passing, and body generation.

### Procedure Creation

```
lb_create_procedure(module, entity):
  1. Generate linkage name
  2. Create function type
  3. Add function to module
  4. Set linkage and calling convention
  5. Set function attributes (e.g., inline, noreturn)
  6. Setup debug information if needed
  7. Register procedure for code generation
```

Sources: [src/llvm_backend_proc.cpp:67-365]()

### Parameter Handling

The backend handles various parameter passing strategies based on the ABI and type characteristics:

- Value parameters (passed directly)
- Indirect parameters (passed by pointer)
- Context parameters (for closures)

Sources: [src/llvm_backend_proc.cpp:428-656]()

## Expression Code Generation

The LLVM Backend translates Odin expressions into LLVM IR instructions through a recursive process.

### Arithmetic Operations

Arithmetic operations on basic types are mapped to corresponding LLVM instructions:

```
lb_emit_arith(procedure, operation, lhs, rhs, type):
  1. Convert operands to same type if needed
  2. Based on operation and type:
     - For integers: LLVMBuildAdd, LLVMBuildSub, etc.
     - For floats: LLVMBuildFAdd, LLVMBuildFSub, etc.
     - For vectors: Vector versions of operations
     - For complex types: Component-wise operations
  3. Handle special cases (overflow, saturation, etc.)
```

The backend also implements SIMD operations through vector types and operations, with both software emulation and hardware-specific optimizations.

Sources: [src/llvm_backend_expr.cpp:102-424](), [src/llvm_backend_expr.cpp:496-570]()

### Control Flow

Logical expressions with short-circuit evaluation are handled specially:

```
lb_emit_logical_binary_expr(procedure, operation, left, right, type):
  1. Create blocks for right-hand side and result
  2. For AND: if left is false, skip right-hand side
  3. For OR: if left is true, skip right-hand side
  4. Build phi node to select result based on execution path
```

Sources: [src/llvm_backend_expr.cpp:3-99]()

## Statement Code Generation

Statements represent the control flow and effects in the program. The backend translates statements into appropriate LLVM IR sequences.

### Block Statements

Blocks introduce new scopes and contain sequences of statements:

```
lb_build_block_stmt(procedure, block_stmt):
  1. Open new scope
  2. Generate code for each statement in block
  3. Close scope (handling deferred statements)
```

Sources: [src/llvm_backend_stmt.cpp:726-737]()

### If Statements

If statements are translated to conditional branches:

```
lb_build_if_stmt(procedure, if_stmt):
  1. Create blocks for then, else, end
  2. Generate condition code
  3. Branch to then or else based on condition
  4. Generate code for then and else branches
  5. Jump to end block
```

Sources: [src/llvm_backend_stmt.cpp:739-793]()

### Loop Statements

Loops (for, while) are implemented using basic blocks and branches:

```
lb_build_for_stmt(procedure, for_stmt):
  1. Create loop header, body, done blocks
  2. Generate initialization code
  3. Generate condition check in header
  4. Branch to body or done based on condition
  5. Generate loop body code
  6. Generate update code
  7. Branch back to header
```

Sources: [src/llvm_backend_stmt.cpp:795-1030]()

## Memory Management

The LLVM Backend handles Odin's memory model, including stack allocations, heap allocations, and memory operations.

### Stack Allocations

Local variables are allocated on the stack:

```
lb_add_local(procedure, type, name, is_zero_init):
  1. Create alloca instruction in declaration block
  2. Set alignment based on type
  3. Initialize to zero if requested
  4. Return address wrapper
```

Sources: [src/llvm_backend_general.cpp:463-544]()

### Memory Operations

The backend provides various memory operations:

```
lb_mem_copy_non_overlapping(procedure, dst, src, len):
  - Use llvm.memcpy intrinsic

lb_mem_zero_ptr(procedure, ptr, type):
  - Use llvm.memset intrinsic for zeroing memory
```

Sources: [src/llvm_backend_proc.cpp:1-64](), [src/llvm_backend_utility.cpp:83-142]()

## Runtime Integration

The LLVM Backend integrates with the Odin runtime by generating calls to runtime functions for various operations.

```
lb_emit_runtime_call(procedure, name, args):
  1. Lookup runtime procedure by name
  2. Generate call instruction
  3. Return result
```

This enables support for dynamic features like type information, map operations, string handling, and more.

Sources: [src/llvm_backend.cpp:227-378](), [src/llvm_backend.cpp:790-937]()

## Optimization Support

The LLVM Backend leverages LLVM's powerful optimization infrastructure to improve the generated code.

```mermaid
flowchart LR
    IR["Generated LLVM IR"]
    MPM["Module Pass Manager"]
    FPM["Function Pass Manager"]
    
    subgraph "Function-Level Optimizations"
        InstCombine["Instruction Combining"]
        CFGSimplify["CFG Simplification"]
        SROA["SROA (Scalar Replacement of Aggregates)"]
        LoopOpt["Loop Optimizations"]
    end
    
    subgraph "Module-Level Optimizations"
        Inline["Function Inlining"]
        GVN["Global Value Numbering"]
        IPO["Interprocedural Optimizations"]
    end
    
    IR --> FPM
    IR --> MPM
    
    FPM --> InstCombine
    FPM --> CFGSimplify
    FPM --> SROA
    FPM --> LoopOpt
    
    MPM --> Inline
    MPM --> GVN
    MPM --> IPO
    
    InstCombine & CFGSimplify & SROA & LoopOpt --> OptIR["Optimized IR (Function)"]
    Inline & GVN & IPO --> OptIR2["Optimized IR (Module)"]
```

The backend configures optimization passes based on the requested optimization level and specific requirements of Odin code.

Sources: [src/llvm_backend.hpp:53-66]()

## Platform-Specific Features

The LLVM Backend supports various target platforms with specialized features.

### Target Selection

The backend selects appropriate target features based on the compilation target:

```
get_default_microarchitecture():
  - For amd64: "x86-64-v2" (default, Nehalem-level features)
  - For riscv64: "generic-rv64"
  - etc.

get_default_features():
  - Platform-specific feature selection
  - For RISC-V: add necessary extensions (64bit,a,c,d,f,m,...)
```

Sources: [src/llvm_backend.cpp:27-99]()

### ABI Handling

The backend implements platform-specific ABI requirements for function calls and data layout:

- Parameter passing (by value, by reference)
- Return value handling (direct, via pointer)
- Structure field layout and alignment

Sources: [src/llvm_backend_abi.cpp]()

## Advanced Features

### SIMD Support

The LLVM Backend provides robust support for SIMD (Single Instruction, Multiple Data) operations through vector types:

```
lb_emit_arith_matrix(procedure, operation, lhs, rhs, type):
  1. Check if operation can use SIMD
  2. Convert operands to vectors if possible
  3. Use SIMD instructions for computation
  4. Fall back to scalar operations if needed
```

The backend can convert compatible Odin array operations to SIMD vector operations for improved performance on supported hardware.

Sources: [src/llvm_backend_expr.cpp:286-424](), [core/simd/simd.odin:1-92]()

### Atomic Operations

The backend implements atomic operations for concurrent programming:

```
lb_emit_atomic_op(procedure, operation, address, operand, memory_order):
  1. Generate appropriate atomic instruction (load, store, rmw)
  2. Apply memory ordering constraints
  3. Return result
```

These operations correspond to Odin's intrinsic atomic functions and provide memory model guarantees.

Sources: [src/check_builtin.cpp:393-421](), [base/intrinsics/intrinsics.odin:85-97]()

## Conclusion

The LLVM Backend is a sophisticated component of the Odin compiler that leverages LLVM's infrastructure to generate efficient machine code. It handles the complex task of bridging Odin's high-level semantics with low-level execution models, providing a balance of performance, portability, and feature support.

The backend's modular design allows it to evolve with both Odin's language features and LLVM's capabilities, ensuring that Odin programs can benefit from cutting-edge compiler technology.

---

# Page: TB Backend

# TB Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The Tiny Backend (TB) is a custom intermediate representation (IR) generation and compilation system used in the Odin compiler. It serves as an alternative to the LLVM backend, providing a lighter-weight solution for generating machine code from Odin's type-checked abstract syntax tree (AST).

This document explains the architecture and core components of the TB Backend system, the Odin compiler's IR generation pipeline, and how it transforms typed AST nodes into executable machine code. For information about the LLVM backend, see [LLVM Backend](#2.2.1).

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Frontend"
        TypedAST["Typed AST"]
    end

    subgraph "TB Backend"
        TypedAST --> CG["Code Generation"]
        CG --> IR["TB IR"]
        IR --> OPT["Optimization Passes"]
        OPT --> TB_OUT["TB Output"]
    end

    subgraph "Post-Processing"
        TB_OUT --> MCODE["Machine Code"]
    end

    style Frontend fill:#f6f6f6,stroke:#333,stroke-width:1px
    style "TB Backend" fill:#f6f6f6,stroke:#333,stroke-width:1px
    style Post-Processing fill:#f6f6f6,stroke:#333,stroke-width:1px
```

The TB Backend takes the typed AST from the frontend phase of compilation and transforms it into an intermediate representation. This IR can then be optimized and finally converted to machine code. The backend handles all aspects of code generation including statement compilation, expression evaluation, procedure calling conventions, and memory management.

Sources: [src/tilde.hpp:1-108](), [src/tilde.cpp:1-108](), [src/tilde/tb.h:1-78]()

## Core Components

```mermaid
classDiagram
    class TB_Module {
        +TB internal state
    }
    
    class cgModule {
        +TB_Module* mod
        +Checker* checker
        +CheckerInfo* info
        +PtrMap values
        +StringMap members
    }
    
    class cgProcedure {
        +TB_Function* func
        +TB_FunctionPrototype* proto
        +TB_Symbol* symbol
        +Entity* entity
        +cgModule* module
        +String name
        +Type* type
    }
    
    class cgValue {
        +cgValueKind kind
        +Type* type
        +TB_Node* node
        +TB_Symbol* symbol
        +cgValueMulti* multi
    }
    
    class cgAddr {
        +cgAddrKind kind
        +cgValue addr
    }
    
    cgModule --> TB_Module
    cgProcedure --> cgModule
    cgProcedure --> cgValue
    cgProcedure ..> cgAddr
```

The TB Backend is built around several key components:

1. **cgModule**: Represents a compilation unit and manages the underlying TB module.
2. **cgProcedure**: Handles procedure (function) compilation and maintains state during code generation.
3. **cgValue**: Represents a value in the IR, which can be an rvalue, lvalue, symbol, or multiple values.
4. **cgAddr**: Represents an address in the system, such as a variable, map element, or slice.

Sources: [src/tilde.hpp:31-105](), [src/tilde.cpp:104-152]()

## Value Representation

The TB Backend represents values and addresses through two primary structures: `cgValue` and `cgAddr`.

### cgValue Types

```mermaid
flowchart TD
    cgValue["cgValue"] --> ValueKind["Kind:
    - Value (rvalue)
    - Addr (lvalue)
    - Symbol (global)
    - Multi (multiple values)"]
    
    cgValue --> TypeInfo["Type Information"]
    
    cgValue --> Storage["Storage:
    - node (TB_Node*)
    - symbol (TB_Symbol*)
    - multi (cgValueMulti*)"]
```

A `cgValue` represents a value in the IR and can be one of the following kinds:

1. **Value** (`cgValue_Value`): Represents an rvalue, usually the result of an expression.
2. **Address** (`cgValue_Addr`): Represents an lvalue, typically a location in memory.
3. **Symbol** (`cgValue_Symbol`): Represents a global symbol, such as a function or global variable.
4. **Multi** (`cgValue_Multi`): Represents multiple values, used for tuple returns.

Sources: [src/tilde.hpp:34-56](), [src/tilde.cpp:104-176](), [src/tilde_expr.cpp:1-33]()

### cgAddr Types

```mermaid
flowchart TD
    cgAddr["cgAddr"] --> AddrKind["Kind:
    - Default
    - Map
    - Context
    - SoaVariable
    - RelativePointer
    - RelativeSlice
    - Swizzle
    - SwizzleLarge"]
    
    cgAddr --> BaseValue["Base Value (cgValue)"]
    
    cgAddr --> SpecificData["Kind-Specific Data"]
```

A `cgAddr` represents an address in the IR and extends the functionality of `cgValue` with additional information depending on the kind of address.

Sources: [src/tilde.hpp:59-105](), [src/tilde.cpp:177-211](), [src/tilde_stmt.cpp:181-453]()

## Code Generation Process

The TB Backend generates IR through several key functions that work together to transform the AST into executable code:

### Statement Compilation

Statements are processed using the `cg_build_stmt` function family, which generates the appropriate IR instructions for different statement types like assignments, conditionals, loops, etc.

```mermaid
flowchart TD
    Statement["Statement (AST)"] --> BuildStmt["cg_build_stmt"]
    BuildStmt --> IfStmt["cg_build_if_stmt"]
    BuildStmt --> ForStmt["cg_build_for_stmt"]
    BuildStmt --> AssignStmt["cg_build_assign_stmt"]
    BuildStmt --> ReturnStmt["cg_build_return_stmt"]
    BuildStmt --> OtherStmts["..."]
    
    AssignStmt --> BuildAssign["cg_build_assignment"]
    BuildAssign --> AddrStore["cg_addr_store"]
```

Key to this process is the `cg_addr_store` function which handles storing values at specific addresses:

Sources: [src/tilde_stmt.cpp:322-398](), [src/tilde_stmt.cpp:1000-1066]()

### Expression Compilation

Expressions are processed using the `cg_build_expr` function family, which evaluates expressions and generates the appropriate IR instructions:

```mermaid
flowchart TD
    Expression["Expression (AST)"] --> BuildExpr["cg_build_expr"]
    BuildExpr --> Binary["cg_build_binary_expr"]
    BuildExpr --> Unary["cg_build_unary_expr"]
    BuildExpr --> Call["cg_build_call_expr"]
    BuildExpr --> Selector["cg_build_selector_expr"]
    BuildExpr --> OtherExprs["..."]
    
    Call --> EmitCall["cg_emit_call"]
```

The `cg_emit_call` function is especially important as it handles function calls, including calling conventions, parameter passing, and return value handling:

Sources: [src/tilde_proc.cpp:525-716](), [src/tilde_expr.cpp:1-33]()

### Procedure Compilation

Procedures (functions) are compiled using the `cg_procedure_generate` function, which sets up the procedure and compiles its body:

```mermaid
flowchart TD
    Entity["Procedure Entity"] --> Create["cg_procedure_create"]
    Create --> Begin["cg_procedure_begin"]
    Begin --> BuildBody["cg_build_stmt (body)"]
    BuildBody --> End["cg_procedure_end"]
    End --> Worker["cg_procedure_compile_worker_proc"]
    Worker --> Optimize["Optimization Passes"]
    Optimize --> Codegen["tb_pass_codegen"]
```

The procedure generation process includes setting up parameters, handling return values, and managing the procedure's scope:

Sources: [src/tilde_proc.cpp:21-115](), [src/tilde_proc.cpp:222-445]()

## Memory Management

The TB Backend uses an arena allocator for efficient memory management. The arena allocator provides fast allocation with batch deallocation, which is well-suited for compilation workloads.

```mermaid
flowchart TD
    Arena["TB_Arena"] --> Chunk["TB_ArenaChunk"]
    Chunk --> NextChunk["Next Chunk"]
    Arena --> Alloc["tb_arena_alloc"]
    Arena --> Clear["tb_arena_clear"]
    
    Alloc --> InlineAlloc["Small Allocations"]
    Alloc --> NewChunk["New Chunk (if needed)"]
```

The arena allocator is initialized at the start of compilation and is used throughout the backend for various memory allocations:

Sources: [src/tilde/tb_arena.h:1-80](), [src/tilde.cpp:6-15]()

## Type System Integration

The TB Backend maps Odin types to TB data types through the `cg_data_type` function:

```mermaid
flowchart TD
    OdinType["Odin Type"] --> DataType["cg_data_type"]
    DataType --> TB_TYPE_INT["TB_TYPE_INT"]
    DataType --> TB_TYPE_FLOAT["TB_TYPE_FLOAT"]
    DataType --> TB_TYPE_PTR["TB_TYPE_PTR"]
    DataType --> TB_TYPE_VOID["TB_TYPE_VOID"]
    DataType --> TB_TYPE_CONTROL["TB_TYPE_CONTROL"]
    DataType --> TB_TYPE_MEMORY["TB_TYPE_MEMORY"]
```

This mapping allows the backend to represent Odin's rich type system in the TB IR:

Sources: [src/tilde.cpp:18-101]()

Additionally, the backend provides debugging type information through the `cg_debug_type` function, which creates TB debugging type information for Odin types:

Sources: [src/tilde_debug.cpp:1-28](), [src/tilde_debug.cpp:31-117]()

## Optimization

The TB Backend includes several optimization passes that can be enabled to improve the generated code:

```mermaid
flowchart LR
    IR["TB IR"] --> Passes["TB_Passes"]
    Passes --> Peephole["tb_pass_peephole"]
    Passes --> Mem2Reg["tb_pass_mem2reg"]
    Passes --> Codegen["tb_pass_codegen"]
```

The optimization passes include:
- Peephole optimizations (small local optimizations)
- Memory-to-register promotion (reduces memory access)
- Other optimizations that can be enabled or disabled

Sources: [src/tilde_proc.cpp:369-416]()

## Constants Handling

The TB Backend handles constants (like nil, integers, strings, etc.) through specialized functions:

```mermaid
flowchart TD
    ConstExpr["Constant Expression"] --> ConstValue["cg_const_value"]
    ConstValue --> ConstNil["cg_const_nil"]
    ConstValue --> ConstInt["cg_const_int"]
    ConstValue --> ConstFloat["cg_const_float"]
    ConstValue --> ConstString["cg_global_const_string"]
    ConstValue --> Other["..."]
```

These functions generate the appropriate IR instructions for different kinds of constants:

Sources: [src/tilde_const.cpp:1-48](), [src/tilde_const.cpp:105-147](), [src/tilde_const.cpp:157-187]()

## Builtin Functions

The TB Backend implements Odin's builtin functions like `len`, `cap`, `raw_data`, etc.:

```mermaid
flowchart TD
    BuiltinCall["Builtin Call"] --> Builtin["cg_build_builtin"]
    Builtin --> Len["cg_builtin_len"]
    Builtin --> Cap["cg_builtin_cap"]
    Builtin --> RawData["cg_builtin_raw_data"]
    Builtin --> Other["..."]
```

These builtin implementations generate specialized IR for efficient execution:

Sources: [src/tilde_builtin.cpp:1-71](), [src/tilde_builtin.cpp:73-131](), [src/tilde_builtin.cpp:134-153]()

## Integration with Other Components

The TB Backend integrates with other components of the Odin compiler:

1. It takes the typed AST from the frontend (parser and type checker).
2. It generates IR that can be optimized and translated to machine code.
3. It serves as an alternative to the LLVM backend.

Sources: [compiler pipeline diagram]()

## Conclusion

The TB Backend is a crucial component of the Odin compiler, providing a lightweight alternative to LLVM for generating executable code. It handles the transformation of the typed AST into optimized machine code, managing value representation, address computation, procedure compilation, and memory management in the process.

The design of the TB Backend emphasizes efficiency and simplicity while still providing the necessary functionality to compile all of Odin's language features to high-performance machine code.

---

# Page: Build and Testing Infrastructure

# Build and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [build_odin.sh](build_odin.sh)
- [ci/build_linux_static.sh](ci/build_linux_static.sh)
- [ci/nightly.py](ci/nightly.py)
- [misc/shell.bat](misc/shell.bat)
- [src/path.cpp](src/path.cpp)
- [tests/core/compress/test_core_compress.odin](tests/core/compress/test_core_compress.odin)
- [tests/core/image/test_core_image.odin](tests/core/image/test_core_image.odin)
- [tests/core/math/noise/test_core_math_noise.odin](tests/core/math/noise/test_core_math_noise.odin)
- [tests/core/odin/test_parser.odin](tests/core/odin/test_parser.odin)
- [tests/core/strings/test_core_strings.odin](tests/core/strings/test_core_strings.odin)
- [tests/core/text/match/test_core_text_match.odin](tests/core/text/match/test_core_text_match.odin)
- [tests/issues/run.bat](tests/issues/run.bat)
- [tests/issues/run.sh](tests/issues/run.sh)
- [tests/issues/test_issue_1592.odin](tests/issues/test_issue_1592.odin)
- [tests/issues/test_issue_2056.odin](tests/issues/test_issue_2056.odin)
- [tests/issues/test_issue_2395.odin](tests/issues/test_issue_2395.odin)
- [tests/issues/test_issue_2466.odin](tests/issues/test_issue_2466.odin)
- [tests/issues/test_issue_829.odin](tests/issues/test_issue_829.odin)
- [tests/vendor/glfw/test_vendor_glfw.odin](tests/vendor/glfw/test_vendor_glfw.odin)

</details>



This document describes the build and testing infrastructure of the Odin programming language, including build scripts, testing frameworks, continuous integration, and nightly build processes. It covers how to build Odin from source across different platforms, how tests are organized and executed, and how the automated CI/CD pipeline ensures code quality.

## Build System

The Odin compiler can be built on multiple platforms (Windows, macOS, Linux, FreeBSD, NetBSD) using a combination of build scripts and Makefiles that automatically detect platform parameters and LLVM configurations.

### Build Scripts

The primary build scripts that handle compilation of the Odin compiler are:

- `build_odin.sh` - Used on Unix-like systems (Linux, macOS, FreeBSD, NetBSD)
- `build.bat` - Used on Windows systems (referenced in CI but not provided in files)

These scripts handle the detection of the host platform, LLVM configuration, and compilation with appropriate flags.

```mermaid
flowchart TD
    subgraph "Build System Components"
        BuildScripts["Build Scripts\nbuild_odin.sh/build.bat"]
        Makefile["Makefile"]
        CI["CI Scripts\nci/build_linux_static.sh"]
    end

    subgraph "Build Process"
        LLVMDetection["LLVM Detection"]
        PlatformDetection["Platform Detection"]
        CompilerFlags["Compiler Flag Generation"]
        Compilation["Compilation Process"]
        Output["Output\nodin executable"]
    end

    BuildScripts --> LLVMDetection
    BuildScripts --> PlatformDetection
    LLVMDetection --> CompilerFlags
    PlatformDetection --> CompilerFlags
    Makefile --> BuildScripts
    CompilerFlags --> Compilation
    CI --> Compilation
    Compilation --> Output
```

Sources: [build_odin.sh:1-189](), [Makefile:1-26]()

### Build Modes

The build system supports several compilation modes:

| Mode | Command | Flags | Purpose |
|------|---------|-------|---------|
| Debug | `make debug` | `-g` | Development build with debugging symbols |
| Release | `make release` | `-O3` | Optimized build for distribution |
| Release Native | `make release-native` | `-O3 -march=native` or `-O3 -mcpu=native` (ARM) | Optimized for specific CPU architecture |
| Nightly | `make nightly` | `-DNIGHTLY -O3` | Nightly build with version flag |

### Platform Detection

The `build_odin.sh` script automatically detects:

- Operating system (Windows, Linux, macOS, FreeBSD, NetBSD, OpenBSD, Haiku)
- CPU architecture (x86, x86_64, arm64, etc.)
- LLVM installation (supports versions 11-14 and 17-20)

It then configures the appropriate compiler and linker flags for the detected platform.

```mermaid
flowchart LR
    subgraph "Platform Detection"
        OS["Operating System\nDetection"]
        LLVM["LLVM Version\nDetection"]
        Arch["Architecture\nDetection"]
    end

    subgraph "Build Configuration"
        BuildFlags["Build Flags"]
        LDFlags["Linker Flags"]
        CompileCmd["Compile Command"]
    end

    OS --> BuildFlags
    LLVM --> BuildFlags
    Arch --> BuildFlags
    
    BuildFlags --> CompileCmd
    LDFlags --> CompileCmd
    
    CompileCmd --> OdinExe["odin executable"]
```

Sources: [build_odin.sh:13-128]()

## Testing Framework

Odin includes a comprehensive testing framework that allows developers to write and run tests for different components of the language.

### Test Organization

Tests in the Odin codebase are organized into several categories:

1. **Core Tests** - Tests for the core library functionality
2. **Vendor Tests** - Tests for vendor library bindings
3. **Issue Tests** - Tests that verify fixes for specific GitHub issues
4. **Internal Tests** - Tests for compiler internals

```mermaid
flowchart TD
    subgraph "Test Categories"
        CoreTests["Core Tests\n(tests/core/)"]
        VendorTests["Vendor Tests\n(tests/vendor/)"]
        IssueTests["Issue Tests\n(tests/issues/)"]
        InternalTests["Internal Tests\n(tests/internal/)"]
    end

    subgraph "Test Commands"
        OdinTest["odin test"]
        OdinCheck["odin check"]
        OdinBuild["odin build"]
        IssueScripts["Issue Scripts\nrun.sh/run.bat"]
    end

    CoreTests --> OdinTest
    VendorTests --> OdinTest
    InternalTests --> OdinTest
    IssueTests --> IssueScripts
    IssueScripts --> OdinTest
    IssueScripts --> OdinBuild
```

Sources: [tests/core/image/test_core_image.odin:1-1153](), [tests/issues/run.sh:1-32](), [tests/issues/run.bat:1-25]()

### Test Structure

Tests in Odin use the `core:testing` package and are marked with the `@test` attribute:

```mermaid
flowchart LR
    subgraph "Test File Structure"
        Import["Import testing\npackage"]
        TestFunc["@test Function\nDefinition"]
        ExpectFunc["testing.expect()\ntesting.expectf()"]
    end

    Import --> TestFunc
    TestFunc --> ExpectFunc
```

Sources: [tests/core/strings/test_core_strings.odin:8-13](), [tests/issues/test_issue_2056.odin:6-20]()

### Running Tests

Tests can be run using the following commands:

| Command | Description |
|---------|-------------|
| `odin test <path>` | Run tests in a package or directory |
| `odin test <file> -file` | Run tests in a specific file |
| `odin check <path>` | Statically check code without running |
| `odin build <file>` | Build a test file (for certain issue tests) |

Additional flags often used with tests:

- `-vet` - Perform additional static analysis
- `-strict-style` - Enforce strict coding style
- `-disallow-do` - Disallow do expressions
- `-define:ODIN_TEST_FANCY=false` - Disable fancy test output
- `-define:ODIN_TEST_FAIL_ON_BAD_MEMORY=true` - Fail on bad memory access

Sources: [tests/issues/run.sh:7-31](), [tests/issues/run.bat:6-19]()

## Continuous Integration

The Odin project uses GitHub Actions for continuous integration and automated testing across multiple platforms.

### CI Workflow

The CI workflow is defined in `.github/workflows/ci.yml` and runs on:

- Push to the repository
- Pull requests
- Manual workflow dispatch

It builds and tests Odin on multiple platforms:

```mermaid
flowchart TD
    subgraph "CI Triggers"
        Push["Push to Repository"]
        PR["Pull Request"]
        Manual["Manual Workflow Dispatch"]
    end

    subgraph "CI Matrix"
        Ubuntu["Ubuntu Linux\nx86_64"]
        MacOSIntel["macOS Intel\nx86_64"]
        MacOSARM["macOS ARM\narm64"]
        Windows["Windows\nx86_64"]
        FreeBSD["FreeBSD\nx86_64"]
        NetBSD["NetBSD\nx86_64"]
        RISCV["Linux RISC-V\nemulated"]
    end

    subgraph "Build & Test Steps"
        Setup["Setup Environment"]
        BuildOdin["Build Odin"]
        RunTests["Run Tests"]
        CheckExamples["Check Examples"]
        CrossCompile["Cross-Compilation"]
    end

    Push --> CI["CI Workflow"]
    PR --> CI
    Manual --> CI
    
    CI --> Ubuntu
    CI --> MacOSIntel
    CI --> MacOSARM
    CI --> Windows
    CI --> FreeBSD
    CI --> NetBSD
    CI --> RISCV
    
    Ubuntu --> Setup
    MacOSIntel --> Setup
    MacOSARM --> Setup
    Windows --> Setup
    FreeBSD --> Setup
    NetBSD --> Setup
    RISCV --> Setup
    
    Setup --> BuildOdin
    BuildOdin --> RunTests
    RunTests --> CheckExamples
    CheckExamples --> CrossCompile
```

Sources: [.github/workflows/ci.yml:1-316]()

### CI Test Execution

For each platform, the CI workflow executes:

1. Core library tests (`tests/core/normal.odin` and `tests/core/speed.odin`)
2. Vendor library tests (`tests/vendor`)
3. Internal tests (`tests/internal`)
4. Issue-specific tests (`tests/issues/run.sh` or `tests/issues/run.bat`)
5. Example checks (`examples/all`)

Sources: [.github/workflows/ci.yml:126-138](), [.github/workflows/ci.yml:224-241]()

## Nightly Builds

The Odin project provides nightly builds for users who want to test the latest features and fixes.

### Nightly Workflow

The nightly build workflow runs:

- Daily at 20:00 UTC (scheduled)
- On manual workflow dispatch

It builds nightly versions of Odin for:

- Windows (x86_64)
- Linux (x86_64)
- macOS (x86_64)
- macOS (ARM64)

```mermaid
flowchart TD
    subgraph "Nightly Triggers"
        Schedule["Daily Schedule\n20:00 UTC"]
        ManualNightly["Manual Workflow Dispatch"]
    end

    subgraph "Nightly Builds"
        WindowsNightly["Windows\nx86_64"]
        LinuxNightly["Linux\nx86_64"]
        MacOSIntelNightly["macOS Intel\nx86_64"]
        MacOSARMNightly["macOS ARM\narm64"]
    end

    subgraph "Distribution"
        CreateArchive["Create ZIP/Tarball"]
        UploadB2["Upload to Backblaze B2"]
        UpdateJSON["Update nightly.json"]
        PruneOld["Prune Old Builds"]
    end

    Schedule --> Nightly["Nightly Workflow"]
    ManualNightly --> Nightly
    
    Nightly --> WindowsNightly
    Nightly --> LinuxNightly
    Nightly --> MacOSIntelNightly
    Nightly --> MacOSARMNightly
    
    WindowsNightly --> CreateArchive
    LinuxNightly --> CreateArchive
    MacOSIntelNightly --> CreateArchive
    MacOSARMNightly --> CreateArchive
    
    CreateArchive --> UploadB2
    UploadB2 --> UpdateJSON
    UploadB2 --> PruneOld
```

Sources: [.github/workflows/nightly.yml:1-226]()

### Nightly Build Contents

Each nightly build archive contains:

- Odin executable
- Core library (`core/`)
- Base library (`base/`)
- Shared library (`shared/`)
- Vendor library (`vendor/`)
- Examples (`examples/`)
- License file
- Required libraries (platform-specific)

Sources: [.github/workflows/nightly.yml:27-37](), [.github/workflows/nightly.yml:105-115]()

### Backblaze B2 Integration

The nightly builds are managed using Backblaze B2 storage through the `ci/nightly.py` script, which:

- Creates and uploads build artifacts
- Prunes old builds (older than the configured number of days)
- Updates the `nightly.json` file with build metadata

Sources: [ci/nightly.py:1-146](), [.github/workflows/nightly.yml:164-226]()

## Windows-Specific Build Process

For Windows, the build process involves:

1. Initializing Visual Studio environment variables
2. Building Odin using the `build.bat` script
3. Running tests using the Windows-specific test runners

The `misc/shell.bat` script provides a convenient way to set up the Windows build environment with the appropriate Visual Studio configuration.

Sources: [misc/shell.bat:1-15](), [.github/workflows/ci.yml:182-256]()

## Static Builds for Linux

For Linux nightly builds, the `ci/build_linux_static.sh` script is used to create statically linked binaries that can run on various Linux distributions without dependency issues.

Sources: [ci/build_linux_static.sh:1-20]()

## Testing Issue Fixes

The Odin codebase includes a special test suite for verifying fixes to specific GitHub issues. These tests ensure that previously fixed bugs remain fixed as the codebase evolves.

The issue tests are run using:
- `tests/issues/run.sh` (Unix-like systems)
- `tests/issues/run.bat` (Windows)

These scripts compile and run tests for specific issue numbers, helping to maintain compatibility and prevent regressions.

Sources: [tests/issues/run.sh:1-32](), [tests/issues/run.bat:1-25](), [tests/issues/test_issue_829.odin:1-18](), [tests/issues/test_issue_1592.odin:1-458]()
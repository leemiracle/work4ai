<!-- source: DeepWiki mcp.deepwiki.com · repo odin-lang/Odin · extra page TB Backend · fetched 2026-11-17 -->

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


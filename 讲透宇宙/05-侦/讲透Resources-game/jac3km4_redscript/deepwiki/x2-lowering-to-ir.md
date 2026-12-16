<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Lowering to IR · fetched 2026-11-16 -->

# Lowering to IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)

</details>



This document covers the lowering phase of the REDscript compiler frontend, which transforms the typed Abstract Syntax Tree (AST) into an Intermediate Representation (IR). This phase occurs after name resolution and type inference, and immediately before backend processing.

For information about the preceding semantic analysis phases, see [Name Resolution and Type Inference](#4.2.3). For details about subsequent IR processing, see [Compiler Backend](#4.3).

## Purpose and Scope

The lowering phase serves as the bridge between high-level language constructs in the AST and the lower-level IR suitable for backend processing. This transformation includes:

- Converting language expressions and statements to IR nodes
- Performing type coercion and runtime type checking
- Compiling pattern matching into conditional logic
- Managing local variable allocation and capture analysis
- Handling control flow constructs like loops and conditionals

## Lowering Pipeline Overview

The lowering process transforms typed AST nodes into IR while maintaining type safety and semantic correctness.

```mermaid
flowchart TD
    AST["Typed AST Nodes<br/>ast::SourceExpr<br/>ast::SourceStmt"] --> Lower["Lower Engine<br/>Lower<'scope, 'ctx>"]
    
    Env["Environment<br/>Env<'_, 'ctx>"] --> Lower
    Symbols["Symbol Table<br/>Symbols<'ctx>"] --> Lower
    TypeInfo["Type Information<br/>PolyType<'ctx>"] --> Lower
    
    Lower --> IRExpr["IR Expressions<br/>ir::Expr<'ctx>"]
    Lower --> IRStmt["IR Statements<br/>ir::Stmt<'ctx>"]
    Lower --> IRBlock["IR Blocks<br/>ir::Block<'ctx>"]
    
    Lower --> Locals["Local Variables<br/>LowerOutput<'ctx>"]
    Lower --> Captures["Captured Variables<br/>IndexSet<Capture>"]
    Lower --> Errors["Lowering Errors<br/>Vec<Error<'ctx>>"]
    
    IRExpr --> Backend["Backend Processing"]
    IRStmt --> Backend
    IRBlock --> Backend
```

**Lower Engine Pipeline**

Sources: [crates/compiler/frontend/src/lower.rs:32-40](), [crates/compiler/frontend/src/stages/infer.rs:238-248]()

## Core Lowering Components

### Lower Struct

The `Lower` struct serves as the central engine for the lowering process, maintaining state during AST traversal.

| Component | Type | Purpose |
|-----------|------|---------|
| `locals` | `Locals<'scope, 'ctx>` | Manages local variable allocation |
| `return_type` | `PolyType<'ctx>` | Expected return type for the current function |
| `captures` | `IndexSet<Capture>` | Tracks captured variables for closures |
| `stmt_prefix` | `Vec<Vec<ir::Stmt<'ctx>>>` | Accumulated prefix statements |
| `symbols` | `&Symbols<'ctx>` | Symbol table for resolution |
| `reporter` | `&LowerReporter<'ctx>` | Error reporting |

Sources: [crates/compiler/frontend/src/lower.rs:32-40]()

### Environment and Context

The lowering process operates within an environment that provides symbol resolution and type information.

```mermaid
graph TD
    subgraph "Lowering Context"
        Lower["Lower<'scope, 'ctx>"]
        Env["Env<'_, 'ctx>"]
        Symbols["Symbols<'ctx>"]
    end
    
    subgraph "Environment Components"
        Env --> TypeEnv["TypeEnv<br/>Type Resolution"]
        Env --> FuncScope["Function Scope<br/>Free Function Resolution"]
        Env --> LocalScope["Local Variables<br/>Name → LocalInfo"]
    end
    
    subgraph "Symbol Information"
        Symbols --> TypeDefs["Type Definitions"]
        Symbols --> Methods["Method Signatures"]
        Symbols --> Fields["Field Information"]
    end
    
    Lower --> Env
    Lower --> Symbols
    
    TypeEnv --> Resolution["Symbol Resolution<br/>During Lowering"]
    FuncScope --> Resolution
    LocalScope --> Resolution
```

**Environment Structure for Lowering**

Sources: [crates/compiler/frontend/src/lower.rs:8-9](), [crates/compiler/frontend/src/lower/env.rs]()

## Expression Lowering

Expression lowering transforms AST expressions into IR expressions while handling type coercion and semantic validation.

### Expression Lowering Flow

```mermaid
flowchart TD
    ASTExpr["ast::SourceExpr<'ctx>"] --> LowerExpr["lower_expr_with()"]
    
    LowerExpr --> ConstExpr["Constants<br/>ir::Const"]
    LowerExpr --> VarExpr["Variables<br/>ir::Expr::Local"]
    LowerExpr --> CallExpr["Function Calls<br/>ir::Expr::Call"]
    LowerExpr --> BinOpExpr["Binary Operations<br/>ir::Expr::Call"]
    LowerExpr --> MemberExpr["Member Access<br/>ir::Expr::Field"]
    LowerExpr --> IndexExpr["Array Indexing<br/>ir::Expr::Index"]
    LowerExpr --> NewExpr["Object Construction<br/>ir::Expr::NewStruct/NewClass"]
    LowerExpr --> LambdaExpr["Closures<br/>ir::Expr::NewClosure"]
    
    LowerExpr --> TypeCheck["Type Checking<br/>& Coercion"]
    TypeCheck --> CoercedExpr["Coerced Expression<br/>(ir::Expr, PolyType)"]
```

**Expression Lowering Dispatch**

### Key Expression Types

| AST Expression | IR Result | Handler Method |
|----------------|-----------|----------------|
| `ast::Expr::Ident` | `ir::Expr::Local` | `resolve_local()` |
| `ast::Expr::Constant` | `ir::Expr::Const` | `lower_constant()` |
| `ast::Expr::Call` | `ir::Expr::Call` | `lower_call()` |
| `ast::Expr::Member` | `ir::Expr::Field` | `lower_member()` |
| `ast::Expr::BinOp` | `ir::Expr::Call` | Binary operators as function calls |
| `ast::Expr::New` | `ir::Expr::NewStruct/NewClass` | Object construction |

Sources: [crates/compiler/frontend/src/lower.rs:617-954]()

## Statement Lowering

Statement lowering handles control flow, variable declarations, and other imperative constructs.

### Statement Processing Pipeline

```mermaid
flowchart TD
    ASTStmt["ast::SourceStmt"] --> LowerStmt["lower_stmt()"]
    
    LowerStmt --> LetStmt["Variable Declaration<br/>ir::Stmt::InitDefault<br/>or ir::Expr::Assign"]
    LowerStmt --> ExprStmt["Expression Statement<br/>ir::Stmt from expr"]
    LowerStmt --> ReturnStmt["Return Statement<br/>ir::Stmt::Return"]
    LowerStmt --> IfStmt["Conditional<br/>ir::Stmt::Branches"]
    LowerStmt --> SwitchStmt["Switch Statement<br/>ir::Stmt::Switch"]
    LowerStmt --> WhileStmt["While Loop<br/>ir::Stmt::While"]
    LowerStmt --> ForStmt["For-In Loop<br/>Desugared to While"]
    LowerStmt --> BreakStmt["Break<br/>ir::Stmt::Break"]
    LowerStmt --> ContinueStmt["Continue<br/>ir::Stmt::Continue"]
    
    LetStmt --> BlockStmt["ir::Block<'ctx>"]
    ExprStmt --> BlockStmt
    ReturnStmt --> BlockStmt
    IfStmt --> BlockStmt
    SwitchStmt --> BlockStmt
    WhileStmt --> BlockStmt
    ForStmt --> BlockStmt
    BreakStmt --> BlockStmt
    ContinueStmt --> BlockStmt
```

**Statement Lowering Flow**

Sources: [crates/compiler/frontend/src/lower.rs:956-1102]()

## Pattern Matching Compilation

Pattern matching is compiled into conditional logic and variable bindings during lowering.

### Pattern Compilation

```mermaid
graph TD
    subgraph "Pattern Types"
        NamePat["Name Pattern<br/>Binding Variable"]
        AsPat["As Pattern<br/>Type Check + Binding"]
        AggrPat["Aggregate Pattern<br/>Field Destructuring"]
        ArrayPat["Array Pattern<br/>Index Access"]
        NullablePat["Nullable Pattern<br/>IsDefined Check"]
    end
    
    subgraph "Compilation Results"
        Prologue["Prologue Statements<br/>Variable Assignments"]
        Conditions["Boolean Conditions<br/>Runtime Checks"]
    end
    
    subgraph "Runtime Support"
        TypeCheck["runtime_type_check<br/>Dynamic Type Validation"]
        IsDefined["IsDefined Intrinsic<br/>Null Checking"]
        Equals["Equals Intrinsic<br/>Value Comparison"]
    end
    
    NamePat --> Prologue
    AsPat --> Conditions
    AsPat --> TypeCheck
    AggrPat --> Conditions
    AggrPat --> TypeCheck
    ArrayPat --> Conditions
    NullablePat --> IsDefined
    
    Conditions --> CombinedCond["Combined with AND<br/>Final Condition"]
```

**Pattern Matching Compilation Strategy**

Sources: [crates/compiler/frontend/src/lower.rs:325-505](), [crates/compiler/frontend/src/lower.rs:575-606]()

## Function and Closure Lowering

### Function Lowering Entry Point

The `Lower::function()` method serves as the main entry point for lowering function bodies.

```mermaid
sequenceDiagram
    participant TypeInf as "Type Inference"
    participant Lower as "Lower::function()"
    participant Builder as "function_builder()"
    participant Env as "Environment"
    participant Output as "LowerOutput"
    
    TypeInf->>Builder: function_builder()
    Builder->>Lower: Lower::function()
    Lower->>Env: Setup parameters
    Lower->>Lower: lower_block()
    Lower->>Output: Collect locals & captures
    Output->>Builder: (ir::Block, LowerOutput)
    Builder->>TypeInf: LoweredFunction
```

**Function Lowering Sequence**

Sources: [crates/compiler/frontend/src/lower.rs:68-136](), [crates/compiler/frontend/src/stages/infer.rs:215-249]()

### Closure Compilation

Closures require special handling for captured variable analysis and closure object creation.

| Closure Component | Implementation |
|------------------|----------------|
| Parameter Types | Inferred from hint or explicitly typed |
| Captured Variables | Tracked in `captures` IndexSet |
| Function Type | `TypeId::fn_with_arity()` construction |
| IR Generation | `ir::Expr::NewClosure` with closure object |

Sources: [crates/compiler/frontend/src/lower.rs:1325-1384]()

## Type Coercion and Validation

The lowering phase performs runtime type coercion and validation where compile-time checking is insufficient.

### Coercion Framework

```mermaid
graph TD
    subgraph "Type Coercion"
        SourceType["Source Type<br/>PolyType<'ctx>"]
        TargetType["Target Type<br/>PolyType<'ctx>"]
        CoerceMethod["coerce()<br/>Method"]
    end
    
    subgraph "Coercion Types"
        StaticCoerce["Static Coercion<br/>Compile-time Safe"]
        DynamicCoerce["Dynamic Coercion<br/>Runtime Type Check"]
        ValueError["Coercion Error<br/>Type Mismatch"]
    end
    
    SourceType --> CoerceMethod
    TargetType --> CoerceMethod
    CoerceMethod --> StaticCoerce
    CoerceMethod --> DynamicCoerce
    CoerceMethod --> ValueError
    
    DynamicCoerce --> RuntimeCheck["Runtime Type Check<br/>ir::Intrinsic calls"]
```

**Type Coercion Strategy**

Sources: [crates/compiler/frontend/src/lower/types.rs](), [crates/compiler/frontend/src/lower.rs:366-374]()

## Error Handling and Reporting

The lowering phase reports various categories of errors through the `LowerReporter`.

### Error Categories

| Error Type | Description | Example |
|------------|-------------|---------|
| `TypeError` | Type constraint violations | Incompatible assignment types |
| `UnresolvedSymbol` | Missing symbols | Undefined variables or functions |
| `InvalidPlaceExpr` | Invalid assignment targets | Assigning to rvalue expressions |
| `MissingBreakInCaseLet` | Control flow errors | Pattern case without break |
| `InvalidTemporary` | Temporary value misuse | Indexing temporary arrays |

Sources: [crates/compiler/frontend/src/lower/error.rs](), [crates/compiler/frontend/src/lower.rs:566-570]()

## Integration with Type Inference

The lowering phase integrates tightly with the type inference stage, receiving typed AST and producing IR for backend consumption.

```mermaid
graph LR
    subgraph "Type Inference Stage"
        TypedAST["Typed AST<br/>With PolyType annotations"]
        Environment["Type Environment<br/>Symbol Resolution"]
    end
    
    subgraph "Lowering Process"
        Lower["Lower Engine"]
        IRGen["IR Generation"]
    end
    
    subgraph "Backend Input"
        IRBlocks["IR Blocks<br/>ir::Block<'ctx>"]
        LocalInfo["Local Variables<br/>ir::LocalInfo<'ctx>"]
    end
    
    TypedAST --> Lower
    Environment --> Lower
    Lower --> IRGen
    IRGen --> IRBlocks
    IRGen --> LocalInfo
```

**Type Inference to Lowering Pipeline**

Sources: [crates/compiler/frontend/src/stages/infer.rs:55-65](), [crates/compiler/frontend/src/stages/infer.rs:238-248]()

---


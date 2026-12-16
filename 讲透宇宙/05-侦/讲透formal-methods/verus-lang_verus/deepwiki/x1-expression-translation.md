<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · extra page Expression Translation · fetched 2026-11-19 -->

# Expression Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/rust_verify_test/tests/match.rs](source/rust_verify_test/tests/match.rs)
- [source/rust_verify_test/tests/mut_refs_time_travel.rs](source/rust_verify_test/tests/mut_refs_time_travel.rs)
- [source/rustc_mir_build/src/builder/expr/into.rs](source/rustc_mir_build/src/builder/expr/into.rs)
- [source/rustc_mir_build/src/builder/mod.rs](source/rustc_mir_build/src/builder/mod.rs)
- [source/rustc_mir_build/src/thir/cx/expr.rs](source/rustc_mir_build/src/thir/cx/expr.rs)
- [source/rustc_mir_build/src/thir/cx/mod.rs](source/rustc_mir_build/src/thir/cx/mod.rs)
- [source/rustc_mir_build_additional_files/verus.rs](source/rustc_mir_build_additional_files/verus.rs)
- [source/rustc_mir_build_additional_files/verus_expr.rs](source/rustc_mir_build_additional_files/verus_expr.rs)
- [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs](source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This document details the translation of Rust expressions from HIR/THIR (the Rust compiler's typed intermediate representations) to VIR's expression-based AST. This translation is the core of converting Rust code into Verus's verification-friendly representation.

This page specifically covers the expression-level translation performed in `source/rust_verify/src/rust_to_vir_expr.rs` [source/rust_verify/src/rust_to_vir_expr.rs:1-53](). For function and type translation, see [Function and Type Translation](#2.1.2). For the broader VIR processing pipeline, see [VIR Processing and Validation](#2.2).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-53]()

## Overview of Expression Translation

Expression translation is the process of converting Rust compiler HIR/THIR expression nodes into VIR `Expr` and `Place` nodes. The translation is performed by `expr_to_vir` and related functions in the `rust_verify` crate [source/rust_verify/src/rust_to_vir_expr.rs:382-453]().

Diagram 1: Expression translation pipeline mapping code entities to system concepts.
```mermaid
graph TB
    HIR["rustc_hir::Expr"]
    ExprMod["expr_to_vir_inner<br/>source/rust_verify/src/rust_to_vir_expr.rs"]
    ExprOrPlace["ExprOrPlace enum"]
    VIRExpr["vir::ast::Expr"]
    VIRPlace["vir::ast::Place"]
    
    HIR --> ExprMod
    ExprMod --> ExprOrPlace
    ExprOrPlace --> VIRExpr
    ExprOrPlace --> VIRPlace
    
    Adjustments["expr_adjustments"]
    Patterns["pattern_to_vir"]
    Blocks["block_to_vir"]
    
    HIR --> Adjustments
    HIR --> Patterns
    HIR --> Blocks
    
    Adjustments --> ExprOrPlace
    Patterns --> VIRExpr
    Blocks --> VIRExpr
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

**Key Translation Functions**

| Function | Purpose | Returns |
|----------|---------|---------|
| `expr_to_vir` | Main entry point with attribute processing | `ExprOrPlace` |
| `expr_to_vir_inner` | Core expression translation logic | `ExprOrPlace` |
| `expr_to_vir_consume` | Convert to `Expr` with move/copy | `Expr` |
| `expr_to_vir_place` | Convert to `Place` | `Place` |
| `pattern_to_vir` | Translate patterns for match/let | `Pattern` |
| `block_to_vir` | Translate statement blocks | `Expr` |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

## The ExprOrPlace Abstraction

The central abstraction in expression translation is the `ExprOrPlace` enum, which represents the fundamental distinction in Rust between **value expressions** and **place expressions** [source/rust_verify/src/rust_to_vir_expr.rs:112-128]().

Diagram 2: Code entity mapping for the `ExprOrPlace` abstraction.
```mermaid
graph TB
    subgraph "Code Entities"
        EOP["ExprOrPlace"]
        Expr["ExprX (Value expression)"]
        Place["PlaceX (Place expression)"]
    end
    
    EOP --> Expr
    EOP --> Place
    
    subgraph "Value Expressions"
        Lit["ExprKind::Lit"]
        BinOp["ExprKind::Binary"]
        Call["ExprKind::Call"]
    end
    
    subgraph "Place Expressions"
        Var["ExprKind::Path (Local)"]
        Field["ExprKind::Field"]
        Deref["ExprKind::Unary(UnOp::Deref)"]
    end
    
    Expr -.-> Lit
    Expr -.-> BinOp
    Expr -.-> Call
    
    Place -.-> Var
    Place -.-> Field
    Place -.-> Deref
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

**Why ExprOrPlace Exists**

During HIR → VIR translation, every HIR node becomes either a value expression or a place expression. Place expressions include local variables (`x`), field accesses (`x.foo`), and dereferences (`*x`). This distinction is critical because:

1. **Different operations require different forms**: Taking a reference requires a place, while arithmetic requires a value [source/rust_verify/src/rust_to_vir_expr.rs:112-135]()
2. **Move/copy semantics depend on the form**: Places can be moved from or copied, values are already evaluated [source/rust_verify/src/rust_to_vir_expr.rs:125-140]()
3. **Temporary creation follows Rust's rules**: Converting a value to a place requires creating a temporary [source/rust_verify/src/rust_to_vir_expr.rs:135-154]()

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

### Critical Example: Temporaries Matter

The presence or absence of temporary nodes has semantic significance in Rust and Verus:

```rust
// Case 1: Direct reference to a variable
let a_ref = &mut a;        // MutRef(Local("a"))
*a_ref = 20;               // Updates 'a'

// Case 2: Reference to a temporary containing a's value
let a_ref = &mut { a };    // MutRef(Temporary(Block([], ReadPlace(Local("a")))))
*a_ref = 20;               // Updates the temporary, NOT 'a'
```

The VIR must preserve this distinction exactly as Rust does. The `to_place` method creates temporaries when converting `Expr` to `Place` [source/rust_verify/src/rust_to_vir_expr.rs:112-154]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

## Converting Between Expr and Place

The `ExprOrPlace` type provides several methods to convert between the two forms as needed [source/rust_verify/src/rust_to_vir_expr.rs:155-244]():

```mermaid
graph LR
    subgraph "Conversion Methods"
        EOP["ExprOrPlace"]
        
        ToPlace["to_place()"]
        Consume["consume()"]
        ImmutBor["immut_bor()"]
        Unused["unused()"]
        ToSpecExpr["to_spec_expr()"]
    end
    
    EOP --> ToPlace
    EOP --> Consume
    EOP --> ImmutBor
    EOP --> Unused
    EOP --> ToSpecExpr
    
    ToPlace --> Place["Place"]
    Consume --> Expr["Expr"]
    ImmutBor --> Expr2["Expr"]
    Unused --> Expr3["Expr"]
    ToSpecExpr --> Expr4["Expr"]
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

**Conversion Method Details**

| Method | Input | Output | Creates Temporary? | Use Case |
|--------|-------|--------|-------------------|----------|
| `to_place` | `ExprOrPlace` | `Place` | Yes, if `Expr` | Need a place for `&mut` or assignment |
| `consume` | `ExprOrPlace` | `Expr` | No | Read a value (move or copy) |
| `immut_bor` | `ExprOrPlace` | `Expr` | Yes (always) | Take immutable reference `&` |
| `unused` | `ExprOrPlace` | `Expr` | Yes (when needed) | Statement expression result |
| `to_spec_expr` | `ExprOrPlace` | `Expr` | No | Spec-mode snapshot |
| `expect_expr` | `ExprOrPlace` | `Expr` | No | Assert already an `Expr` |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

**Key Implementation Points**

The `consume` method determines whether to move or copy based on whether the type implements the `Copy` trait according to the context (`bctx.is_copy(ty)`). The `immut_bor` method always creates a temporary because the expression might require resolution [source/rust_verify/src/rust_to_vir_expr.rs:155-244]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

## Expression Translation Pipeline

The expression translation follows a multi-stage pipeline with adjustment handling [source/rust_verify/src/rust_to_vir_expr.rs:382-453]():

```mermaid
graph TB
    Start["Expr"]
    ExtBody{"external_body?"}
    Block["Return empty Block"]
    GetAdj["expr_adjustments"]
    WithAdj["expr_to_vir_with_adjustments"]
    Inner["expr_to_vir_inner"]
    Attrs["parse_attrs"]
    Result["ExprOrPlace"]
    
    Start --> ExtBody
    ExtBody -->|Yes| Block
    ExtBody -->|No| GetAdj
    GetAdj --> WithAdj
    WithAdj --> Inner
    Inner --> Attrs
    Attrs --> Result
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

**Type Adjustments**

Rust's type system performs implicit adjustments (auto-deref, auto-borrow, coercions). These are recorded in the `expr_adjustments` from the type context and must be applied during VIR translation:
- **Deref**: Auto-dereference adjustments.
- **Borrow**: Auto-borrow adjustments for references and method receivers.
- **Pointer coercions**: Pointer casts and trait upcasts.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-53, 382-453]()

## Pattern Translation

Pattern translation converts Rust patterns (`Pat<'tcx>`) into VIR `Pattern` nodes using `pattern_to_vir` [source/rust_verify/src/rust_to_vir_expr.rs:571-831]().

```mermaid
graph TB
    HIRPat["rustc_hir::Pat"]
    PatAdj["pat_adjustments"]
    Unadj["pattern_to_vir_unadjusted"]
    VIRPat["vir::ast::Pattern"]
    
    HIRPat --> PatAdj
    PatAdj --> Unadj
    Unadj --> VIRPat
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:571-831]()

**Pattern Translation Table**

| HIR Pattern Kind | VIR Pattern | Key Considerations |
|------------------|-------------|-------------------|
| `PatKind::Wild` | `PatternX::Wildcard(false)` | Simple wildcard |
| `PatKind::Binding` | `PatternX::Var(binding)` | Handle binding mode (by-ref, mutability) |
| `PatKind::Tuple` | `PatternX::Constructor(Dt::Tuple, ...)` | Handle `..` for rest patterns |
| `PatKind::TupleStruct` | `PatternX::Constructor(Dt::Path, ...)` | Resolve constructor |
| `PatKind::Struct` | `PatternX::Constructor(Dt::Path, ...)` | Named field bindings |
| `PatKind::Or` | `PatternX::Or(p1, p2)` | Nested Or alternatives |
| `PatKind::Range` | `PatternX::Range(e1, e2)` | Integer range patterns |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:571-831]()

## Major Expression Kinds Translation

The `expr_to_vir_inner` function handles different expression kinds via pattern matching on `ExprKind` [source/rust_verify/src/rust_to_vir_expr.rs:1112-2804]().

**Core Expression Translation Mapping**

| HIR ExprKind | VIR ExprX | Translation Function/Logic |
|--------------|-----------|---------------------------|
| `Lit` | `Const(...)` | Literal conversion |
| `Path` | `Var(...)` / `ConstVar(...)` | Variable or constant resolution |
| `Call` | `Call(...)` | `fn_call_to_vir` |
| `MethodCall` | `Call(...)` | Method resolution and call lowering |
| `Binary` | `Binary(...)` | Binary operator translation |
| `Unary` | `Unary(...)` | Unary operator translation |
| `Block` | `Block(...)` | `block_to_vir` |
| `If` | `If(...)` | Conditional expressions |
| `Match` | `Match(...)` | Pattern matching |
| `Loop` | `Loop { ... }` | Loop constructs |
| `Closure` | `Closure(...)` | Lambda/closure translation |
| `Struct` | `Ctor(...)` | Struct constructor via `resolve_ctor` |
| `Field` | `UnaryOpr(Field(...))` | Field access |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1112-2804]()

## Block and Statement Translation

Block translation (`block_to_vir`) converts sequences of statements followed by an optional tail expression [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]().

```mermaid
graph TB
    BlockInput["rustc_hir::Block"]
    StmtIter["stmts_to_vir"]
    VirStmts["Vec<vir::ast::Stmt>"]
    TailExpr["expr_to_vir_consume"]
    BlockNode["ExprX::Block"]
    
    BlockInput --> StmtIter
    StmtIter --> VirStmts
    VirStmts --> TailExpr
    TailExpr --> BlockNode
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]()

**Statement Translation**
- **`StmtKind::Local`**: Variable declarations (`StmtX::Decl`).
- **`StmtKind::Semi` / `Expr`**: Expression statements.

**Invariant Blocks**
Invariant blocks (`#[verifier(invariant_block)]`) are translated into `ExprX::OpenInvariant` nodes after validating required runtime semantics [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]()

## Attribute Processing

Attributes attached to expressions are parsed and transformed into unary operators or wrappers [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]().

```mermaid
graph LR
    Expr["ExprOrPlace"]
    Attrs["parse_attrs"]
    Trigger["UnaryOp::Trigger"]
    ProofNote["UnaryOpr::ProofNote"]
    Result["Final ExprOrPlace"]
    
    Expr --> Attrs
    Attrs --> Trigger
    Trigger --> ProofNote
    ProofNote --> Result
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]()

**Supported Attributes**
- `#[trigger]`: Marked via `get_trigger` [source/rust_verify/src/rust_to_vir_expr.rs:56]() to generate `UnaryOp::Trigger`.
- `#[verus::proof_note(...)]`: Marked via `get_proof_note_annotation` [source/rust_verify/src/rust_to_vir_expr.rs:56]() to generate proof notes.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]()

---


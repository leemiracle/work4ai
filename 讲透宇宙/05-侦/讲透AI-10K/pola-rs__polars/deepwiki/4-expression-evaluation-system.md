<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 4 Expression Evaluation System · fetched 2026-11-19 -->

# Expression Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/dispatch/misc.rs](crates/polars-expr/src/dispatch/misc.rs)
- [crates/polars-expr/src/dispatch/mod.rs](crates/polars-expr/src/dispatch/mod.rs)
- [crates/polars-plan/src/dsl/function_expr/mod.rs](crates/polars-plan/src/dsl/function_expr/mod.rs)
- [crates/polars-plan/src/dsl/mod.rs](crates/polars-plan/src/dsl/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs](crates/polars-plan/src/plans/aexpr/function_expr/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs](crates/polars-plan/src/plans/aexpr/function_expr/schema.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs)
- [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs](crates/polars-plan/src/plans/conversion/ir_to_dsl.rs)
- [crates/polars-python/src/expr/general.rs](crates/polars-python/src/expr/general.rs)
- [crates/polars-python/src/lazyframe/visitor/expr_nodes.rs](crates/polars-python/src/lazyframe/visitor/expr_nodes.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the expression evaluation system in Polars, tracking how user-facing computations (such as `pl.col("a") + 1` or `pl.col("b").sum()`) are constructed in the Domain-Specific Language (DSL), lowered into an Intermediate Representation (IR), analyzed for schema and type safety, and ultimately compiled into physical execution operators.

As a parent page, this section introduces the core concepts and architecture. For deep technical details, see the child pages:
- [Expression DSL and IR](#4.1) — Explain `Expr` (DSL) to `AExpr` to IR conversion, expression arenas, expansion, traversal
- [Schema Inference and Type Checking](#4.2) — Detail `AExpr::to_field_impl`, schema inference, type coercion, supertypes, arithmetic type rules
- [Physical Plan Construction](#4.3) — Explain IR to `PhysNode` graph lowering and `PhysNode` to `ComputeNode` graph, plus physical expression executors and reductions

---

## Expression Lifecycle Overview

The expression evaluation system transforms user expressions through successive architectural layers, moving from flexible high-level Python/Rust bindings down to high-performance vectorized physical execution.

```mermaid
graph TB
    User["User Code<br/>pl.col('a') + 1"]
    DSL["DSL Layer<br/>Expr enum"]
    IR["IR Layer<br/>AExpr in Arena"]
    ExprIR["ExprIR<br/>Node + OutputName"]
    Physical["Physical Layer<br/>PhysicalExpr / StreamExpr"]
    Exec["Execution<br/>evaluate() on DataFrame"]
    
    User --> DSL
    DSL --> IR
    IR --> ExprIR
    ExprIR --> Physical
    Physical --> Exec
```

**Diagram: Expression transformation pipeline from DSL to execution**

Sources: [crates/polars-plan/src/dsl/mod.rs:98-234](), [crates/polars-plan/src/plans/expr_ir.rs:1-20]()

---

## DSL Layer: Expr

At the user-facing API level, expressions are represented by the `Expr` enum (`[crates/polars-plan/src/dsl/mod.rs]()`). Users build complex query logic using method chains, operators, and namespace accessors (such as `.str`, `.dt`, and `.list`).

### Expr Enum Structure

`Expr` provides variants for column references, literals, binary operations, type casts, sorting, selections, and window functions. 

| Variant / Method Group | Description | Code Entity |
|------------------------|-------------|-------------|
| Column Reference | Selects a column by name | `Expr::Column` |
| Literal | Constant values | `Expr::Literal` |
| Binary Operations | Arithmetic and comparison | `Expr::BinaryExpr` |
| Aggregations | Reductions over groups or whole series | `AggExpr` |
| Function Expressions | Built-in operations and namespaces | `FunctionExpr` |

Sources: [crates/polars-plan/src/dsl/mod.rs:98-234](), [crates/polars-plan/src/dsl/function_expr/mod.rs:86-245]()

---

## IR Layer: AExpr and ExprIR

When the lazy query planner processes expressions, it transitions them into an Intermediate Representation (IR) stored in an arena structure (`Arena<AExpr>`).

### Arena Allocation and Metadata

Instead of utilizing scattered heap pointers (`Arc<Expr>`), `AExpr` uses integer indices (`Node`) referencing an arena. This ensures cache locality and ultra-fast recursive traversal during query optimization and rewriting. `ExprIR` wraps an `AExpr` node alongside its resolved output name.

For details on arenas, expansion, and traversal, see [Expression DSL and IR](#4.1).

Sources: [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs:1-202]()

---

## Schema Inference and Type Checking

Before execution, every expression node must statically resolve its output data type and field name against an input schema. This is handled via schema inference routines (`[crates/polars-plan/src/plans/aexpr/function_expr/schema.rs]()`).

```mermaid
graph TB
    AExpr["AExpr node"]
    ToField["to_field_impl"]
    Context["ToFieldContext<br/>(Arena + Schema)"]
    
    AExpr --> ToField
    Context --> ToField
    
    ToField --> Column["Column -> schema.get_field"]
    ToField --> Binary["BinaryExpr -> get_arithmetic_field"]
    ToField --> Cast["Cast -> target dtype"]
```

**Diagram: Type inference mapping AExpr to Schema fields**

Sources: [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs:15-151]()

For details on type coercion rules, supertypes, and arithmetic rules, see [Schema Inference and Type Checking](#4.2).

---

## Physical Plan Construction and Execution

During the final planning phase, logical IR nodes and their associated expressions are lowered into physical execution structures—either implementations of `PhysicalExpr` for the memory engine or `StreamExpr` for the streaming engine (`[crates/polars-expr/src/dispatch/mod.rs]()`).

```mermaid
graph LR
    ExprIR["ExprIR"]
    Planner["Physical Expression Planner"]
    PhysExpr["PhysicalExpr / StreamExpr"]
    Exec["Vectorized Kernels"]
    
    ExprIR --> Planner
    Planner --> PhysExpr
    PhysExpr --> Exec
```

**Diagram: Lowering ExprIR to Physical Expression Executors**

Sources: [crates/polars-expr/src/dispatch/mod.rs:141-223]()

For details on `PhysNode` lowering, compute graphs, and physical expression executors, see [Physical Plan Construction](#4.3).

---

## Detail Pages

For more in-depth technical details, see the following child pages:
- [Expression DSL and IR](#4.1) — Explain `Expr` (DSL) to `AExpr` to IR conversion, expression arenas, expansion, traversal
- [Schema Inference and Type Checking](#4.2) — Detail `AExpr::to_field_impl`, schema inference, type coercion, supertypes, arithmetic type rules
- [Physical Plan Construction](#4.3) — Explain IR to `PhysNode` graph lowering and `PhysNode` to `ComputeNode` graph, plus physical expression executors and reductions

---


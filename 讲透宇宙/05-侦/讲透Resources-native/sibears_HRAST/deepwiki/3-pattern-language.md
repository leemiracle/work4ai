<!-- source: DeepWiki mcp.deepwiki.com · repo sibears/HRAST · page 3 Pattern Language · fetched 2026-11-16 -->

# Pattern Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Patterns.py](Patterns/Patterns.py)
- [Patterns/__init__.py](Patterns/__init__.py)

</details>



## Purpose and Scope

The `Patterns` package provides a composable, declarative pattern-matching language designed specifically for the Hex-Rays AST (`ctree`), which consists of expressions (`cexpr_t`) and instructions (`cinsn_t`) [Patterns/Patterns.py:4-90](). By combining atomic matchers, logical operators, structural combinators, and deep traversal utilities, rules can inspect complex decompiled code patterns cleanly without writing verbose manual AST-walking logic.

This is a parent overview page. Detailed documentation for specific sub-components is available in the child pages:
- [Base Patterns and Combinators](#3.1) — Base `Pattern` class, `AnyPattern`, `BinaryExpr`, `UnaryExpr`, `ChainPattern`, `DeepExprPattern`, and `GreedyPattern`.
- [Expression Patterns](#3.2) — Expression-specific matchers like `BindExpr`, variable/object/memory bindings, calls, and dynamic class generators (`BinaryGen`/`UnaryGen`).
- [Instruction Patterns](#3.3) — Instruction-level matchers including `IfInst`, `BlockInst`, and control-flow construct matchers.
- [Node Tables and Inner Traversal](#3.4) — Operator lookup tables (`ONE_OP`, `TWO_OP`) and inner-entity extraction helpers utilized by deep matchers.

---

## 3.1 Base Patterns and Combinators

The foundation of the pattern language is the abstract `Pattern` class, which defines a standard `check(expr, ctx)` interface [Patterns/Patterns.py:4-10](). Subclasses build upon this to match wildcards (`AnyPattern`), binary expressions with optional symmetry (`BinaryExpr`), unary expressions (`UnaryExpr`), sequential instruction chains (`ChainPattern`), deep recursive expression searches (`DeepExprPattern`), and block boundary stoppers (`GreedyPattern`) [Patterns/Patterns.py:13-90]().

```mermaid
graph TD
    Pattern["Pattern"] --> AnyPattern["AnyPattern"]
    Pattern --> BinaryExpr["BinaryExpr"]
    Pattern --> UnaryExpr["UnaryExpr"]
    ChainPattern["ChainPattern"]
    DeepExprPattern["DeepExprPattern"]
    GreedyPattern["GreedyPattern"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.1: Inheritance and relationship hierarchy of base pattern primitives in Patterns.py.*

Sources: [Patterns/Patterns.py:4-90]()

For a deep dive into the implementation of base matchers and combinators, see [Base Patterns and Combinators](#3.1).

---

## 3.2 Expression Patterns

Building on the base pattern primitives, expression-specific patterns target `cexpr_t` nodes. These include explicit AST node binding primitives (`BindExpr`, `VarBind`, `ObjBind`), memory reference extractors (`MemRef*`, `Memptr`, `Ptr`), function call matchers (`CallExpr`), casts, constants, and helper wrappers [Patterns/__init__.py:2](). Additionally, dynamic class generation utilities (`BinaryGen`, `UnaryGen`) allow programmatic creation of expression-matching classes on the fly.

```mermaid
graph TD
    ExprPattern["Expression Matchers"] --> Bindings["BindExpr / VarBind / ObjBind"]
    ExprPattern --> Memory["MemRef / Memptr / Ptr"]
    ExprPattern --> Calls["CallExpr"]
    ExprPattern --> Generators["BinaryGen / UnaryGen"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.2: Expression pattern categorization mapping natural expression concepts to code-level structures.*

Sources: [Patterns/__init__.py:1-3]()

For details on expression bindings and dynamic generators, see [Expression Patterns](#3.2).

---

## 3.3 Instruction Patterns

Instruction patterns operate on `cinsn_t` nodes, matching control flow and statement structures [Patterns/__init__.py:3](). These include conditional statements (`IfInst`), block containers with strict or greedy matching semantics (`BlockInst`), and iterative or branching structures like `While`, `Do`, `For`, `Switch`, `Return`, expression statements, single instructions, and empty nodes.

Sources: [Patterns/__init__.py:1-3]()

For detailed documentation on control flow matchers, see [Instruction Patterns](#3.3).

---

## 3.4 Node Tables and Inner Traversal

To support advanced matchers like `DeepExprPattern` [Patterns/Patterns.py:66-78]() which search inside instruction bodies for nested expressions, the package relies on operator lookup tables (`ONE_OP`, `TWO_OP`) and helper routines in inner-entity traversal modules. These components safely unpack complex nested AST nodes without causing traversal faults.

```mermaid
graph TD
    DeepExpr["DeepExprPattern.check()"] --> Traversal["traversal.get_inner_expr_to_check()"]
    Traversal --> Tables["Node Tables (ONE_OP / TWO_OP)"]
    Tables --> ASTNode["cexpr_t / cinsn_t Child Nodes"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.4: Traversal workflow connecting deep pattern evaluation with inner AST entity extraction.*

Sources: [Patterns/Patterns.py:66-78](), [Patterns/__init__.py:1-3]()

For details on operator tables and traversal mechanics, see [Node Tables and Inner Traversal](#3.4).

---


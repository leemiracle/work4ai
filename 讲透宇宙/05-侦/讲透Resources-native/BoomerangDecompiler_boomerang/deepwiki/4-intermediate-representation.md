<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 4 Intermediate Representation · fetched 2026-11-16 -->

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/ssl/exp/Exp.cpp](src/boomerang/ssl/exp/Exp.cpp)
- [src/boomerang/ssl/exp/Exp.h](src/boomerang/ssl/exp/Exp.h)
- [src/boomerang/ssl/exp/Operator.cpp](src/boomerang/ssl/exp/Operator.cpp)
- [src/boomerang/ssl/exp/Operator.h](src/boomerang/ssl/exp/Operator.h)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/ExpPrinter.cpp](src/boomerang/util/ExpPrinter.cpp)
- [src/boomerang/util/ExpPrinter.h](src/boomerang/util/ExpPrinter.h)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp](tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.h](tests/unit-tests/boomerang/ssl/exp/ExpTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

Boomerang utilizes an intermediate representation (IR) to bridge machine-specific binary code with architecture-independent analysis passes and back-end code generators. The IR models machine instructions, registers, memory accesses, control flow, and data dependencies using a tree-structured expression language (`Exp`) and register transfer lists (`RTL` / `Statement`). 

This page provides a high-level architectural overview of Boomerang's IR subsystems. For deep technical details, consult the following child pages:
- [Expressions (Exp tree and OPER)](#4.1)
- [Statements and RTLs](#4.2)
- [Type System](#4.3)
- [Visitors and Modifiers](#4.4)

---

## IR Component Architecture

The following diagram associates the conceptual IR layers with their corresponding core classes in the codebase.

```mermaid
graph TD
    subgraph "Expression Space"
        Exp["Exp [src/boomerang/ssl/exp/Exp.h]"] --> Oper["OPER [src/boomerang/ssl/exp/Operator.h]"]
        Exp --> SubClasses["Const, Unary, Binary, Ternary, Terminal, Location, RefExp, TypedExp"]
    end

    subgraph "Statement Space"
        Stmt["Statement [src/boomerang/ssl/statements/Statement.h]"] --> Assigns["Assign, PhiAssign, ImplicitAssign, BoolAssign"]
        Stmt --> Flow["GotoStatement, BranchStatement, CaseStatement, CallStatement, ReturnStatement"]
    end

    subgraph "Container & Framework Space"
        RTL["RTL [src/boomerang/ssl/RTL.h]"] --> Stmt
        Visitors["ExpVisitor / StmtVisitor [src/boomerang/visitor/]"] --> Exp
        Visitors --> Stmt
    end
```
**Sources:** `[src/boomerang/ssl/exp/Exp.h:44-61]`, `[src/boomerang/ssl/exp/Operator.h:19-159]`, `[src/boomerang/ssl/statements/Statement.h:85-97]`

---

## 4.1. Expressions (`Exp` and `OPER`)

Expressions form the backbone of the IR, representing values, memory references (`m[...]`), registers (`r[...]`), addresses (`a[...]`), and arithmetic/logical operations. The abstract base class `Exp` defines standard tree manipulation methods (`[src/boomerang/ssl/exp/Exp.h:44-61]()`), while operator semantics are enumerated by `OPER` (`[src/boomerang/ssl/exp/Operator.h:19-159]`). 

Specialized subclasses handle distinct node types such as constants (`Const`), single-operand nodes (`Unary`), multi-operand nodes (`Binary`, `Ternary`), SSA subscripts (`RefExp`), and typed expressions (`TypedExp`). Textual representation and printing are managed by `ExpPrinter` (`[src/boomerang/util/ExpPrinter.cpp:37-117]()`).

For details, see [Expressions (Exp tree and OPER)](#4.1).

**Sources:** `[src/boomerang/ssl/exp/Exp.h:44-61]`, `[src/boomerang/ssl/exp/Operator.h:19-159]`, `[src/boomerang/util/ExpPrinter.cpp:37-117]`

---

## 4.2. Statements and RTLs

Statements represent assignments, effects, and control flow changes. The abstract base class `Statement` (`[src/boomerang/ssl/statements/Statement.h:85-97]()`) classifies statement kinds via `StmtType` (`[src/boomerang/ssl/statements/Statement.h:45-56]()`), covering ordinary assignments (`Assign`), SSA merge nodes (`PhiAssign`), implicit definitions (`ImplicitAssign`), conditional operations (`BoolAssign`), and control flow instructions (`GotoStatement`, `BranchStatement`, `CaseStatement`, `CallStatement`, `ReturnStatement`).

Register Transfer Lists (`RTL`) act as containers grouping one or more statements translated from a single machine instruction or basic block fragment.

For details, see [Statements and RTLs](#4.2).

**Sources:** `[src/boomerang/ssl/statements/Statement.h:45-97]`

---

## 4.3. Type System

Boomerang incorporates a robust type system to infer data types during decompilation analysis. Types are modeled as a class hierarchy rooted at `Type`, including primitives (`IntegerType`, `FloatType`, `CharType`, `BooleanType`), derived types (`PointerType`, `ArrayType`, `CompoundType`, `UnionType`, `FuncType`, `SizeType`), and named wrappers (`NamedType`). Lattice operations (meet and join) compute type compatibility and resolve constraints during type recovery.

For details, see [Type System](#4.3).

**Sources:** `[src/boomerang/ssl/type/Type.h:1-100]`

---

## 4.4. Visitors and Modifiers

Traversing and mutating expression trees and statement lists is standardized through visitor and modifier design patterns. The framework provides `ExpVisitor`, `ExpModifier`, `StmtVisitor`, and `StmtModifier` interfaces (`[src/boomerang/ssl/exp/Exp.h:29-30]`, `[src/boomerang/ssl/statements/Statement.h:27-30]()`). Optimization and analysis passes build upon these frameworks using specialized utility classes such as `ExpSimplifier`, `ExpArithSimplifier`, `ExpAddressSimplifier`, subscripters, and `CallBypasser`.

For details, see [Visitors and Modifiers](#4.4).

**Sources:** `[src/boomerang/ssl/exp/Exp.h:29-30]`, `[src/boomerang/ssl/statements/Statement.h:27-30]`

---

## IR Processing Workflow

The following diagram illustrates how instructions flow from frontend lifting through statement analysis and visitor transformations.

```mermaid
graph TD
    subgraph "Lifting Phase"
        Dec["Machine Code"] --> SSL["SSL Specification"] --> RTLList["RTL Container"]
    end

    subgraph "IR Analysis & Transformation"
        RTLList --> StmtAnalysis["Statement Propagation"]
        StmtAnalysis --> ExpMod["ExpModifier / ExpSimplifier"]
        ExpMod --> TypeRecov["DFATypeRecovery"]
    end

    subgraph "Back-End Phase"
        TypeRecov --> Structuring["ControlFlowAnalyzer"] --> CodeGen["CCodeGenerator"]
    end
```
**Sources:** `[src/boomerang/ssl/statements/Statement.cpp:174-232]`, `[src/boomerang/passes/early/StatementPropagationPass.cpp:30-67]`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 8 Clift MLIR Dialect and C Backend · fetched 2026-11-16 -->

# Clift MLIR Dialect and C Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)

</details>



This page provides a high-level overview of the Clift MLIR dialect, its core transformations, and the C emission backend used in revng to bridge binary analysis representations and structured C code. Detailed technical breakdowns are delegated to child pages.

For dialect registration, dialect traits, and interface roles, see [Clift Dialect Overview](#8.1). For details on operations, types, attributes, and model type import (`ClifterImpl`), see [Clift Operations, Types and Attributes](#8.2). For legalization, expression optimization, and radix deduction passes, see [Clift Transformations](#8.3).

## Big Picture: From Model to Clift and C Code

The Clift dialect acts as an intermediate representation layer that sits between revng's model system (`model::Binary`) and the C emission backend (`CliftToCEmitter`). The process involves importing models, lowering operations, applying MLIR optimization and legalization passes, and finally emitting C source code tokens.

Diagram: Clift Pipeline Component Association
```mermaid
flowchart TD
    BinaryModel["model::Binary"] --> ClifterImpl["revng::clifter::ClifterImpl"]
    ClifterImpl --> CliftModule["mlir::ModuleOp (CliftDialect)"]
    CliftModule --> CliftTransforms["clift::ImmediateRadixDeductionPass & Legalization"]
    CliftTransforms --> CBackend["revng::clifter::CliftToCEmitter"]
    CBackend --> CCodeOutput["ptml::CTokenEmitter"]

    subgraph "Code Entity Space"
        ClifterImpl
        CliftModule
        CliftTransforms
        CBackend
    end
```
Sources:
- [lib/Clifter/Clifter.cpp:116-159]()
- [lib/CliftEmitC/CBackend.cpp:70-83]()
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp:140-153]()

---

## Clift Dialect Overview

The Clift dialect is a custom MLIR dialect designed to model C language constructs directly within MLIR. It provides module-level operations (`clift.func`, `clift.global`), structured control flow, and expression representations that mirror valid C semantics.

For comprehensive details on dialect initialization, context creation (`clift::makeContext`), and operation traits, see [Clift Dialect Overview](#8.1).

Sources:
- [lib/Clift/Clift.cpp:16-27]()
- [include/revng/Clift/Clift.td:135-155]()

---

## Clift Operations, Types and Attributes

Clift defines a rich type system (`IntegerType`, `PointerType`, `ArrayType`, `DefinedType`) that maps closely to C data types. Operations are divided into top-level constructs, statement regions, and side-effect-managed expressions. Attributes store structured type metadata (such as structs, unions, and enums) imported from binary models via `CliftImportModel`.

For a full catalog of operations, type constraints, attributes, and model import procedures, see [Clift Operations, Types and Attributes](#8.2).

Sources:
- [include/revng/Clift/Clift.td:27-114]()
- [lib/Clifter/Clifter.cpp:120-146]()

---

## Clift Transformations

Before emitting C code, Clift representations undergo multiple MLIR-based passes. These include lowering from LLVM IR (`ClifterImpl`), expression optimizations (e.g., De Morgan rewrites, arithmetic simplifications), pointer-size legalization, and radix deduction for literals.

Diagram: Clift Transformation Passes
```mermaid
flowchart TD
    InputIR["Clift Input Module"] --> RadixPass["ImmediateRadixDeductionPass"]
    RadixPass --> LegalizationPass["CliftLegalization / PointerResizePattern"]
    LegalizationPass --> ExprPass["CliftOptimizeExpressions"]
    ExprPass --> OutputIR["Optimized Clift Module"]

    subgraph "Pass Classes in Code"
        RadixPass --> ImmediateRadixDeductionPass["ImmediateRadixDeductionPass"]
        ExprPass --> RewritePatterns["TypePunnedReadPattern & TypePunnedWritePattern"]
    end
```
Sources:
- [lib/CliftTransforms/Legalization.cpp:95-168]()
- [lib/CliftTransforms/Expressions.cpp:84-147]()
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp:140-153]()

For detailed documentation on rewrite patterns, optimization logic, and pass pipelines, see [Clift Transformations](#8.3).

---

## C Emission Backend

The C emission backend (`CliftToCEmitter`) traverses the legalized and optimized Clift MLIR structures to generate C source code and PTML markup. It handles operator precedence (`OperatorPrecedence`), intrinsic macro generation (`emitIntrinsicMacro`), and C semantics verification (`verifyCSemantics`).

Sources:
- [lib/CliftEmitC/CBackend.cpp:70-142]()
- [lib/CliftEmitC/CSemantics.cpp:153-155]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 3 Semantic Analysis · fetched 2026-11-19 -->

# Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3LinkResolve.cpp](src/V3LinkResolve.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)

</details>



## Purpose and Scope

Semantic analysis is the second major phase of Verilator compilation, occurring after parsing and before optimization. This phase resolves all names and references, infers data types and widths, expands parameters and generate blocks, and performs type checking. The output is a fully elaborated and typed Abstract Syntax Tree (AST) where all references are resolved and all expressions have known widths and data types.

For information about the initial parsing phase that produces the untyped AST, see [Frontend](#2). For information about the transformation and optimization passes that follow semantic analysis, see [Optimization and Transformation](#4).

Sources: [src/V3LinkDot.cpp:1-51](), [src/V3Width.cpp:1-40]()

## Overview

Semantic analysis in Verilator consists of three major sequential sub-phases, each implemented as one or more passes over the AST:

1. **Linking and Name Resolution** - Builds symbol tables, resolves hierarchical references, and connects module instances.
2. **Width and Type Inference** - Determines bit widths and data types for all expressions.
3. **Parameterization** - Expands parameters and clones parameterized modules.

These phases must execute in strict order because later phases depend on the results of earlier ones. For example, width inference requires that all variable references be resolved first, and parameterization depends on both linking and width analysis to evaluate parameter expressions.

Sources: [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:16-51]()

### Diagram: Semantic Analysis Pass Sequence
```mermaid
graph TB
    Parser["verilog.y"] --> LinkParse["V3LinkParse"]
    LinkParse --> LinkCells["V3LinkCells"]
    LinkCells --> LinkDot["LinkDotFindVisitor"]
    LinkDot --> Param["V3Param"]
    Param --> Width["WidthVisitor"]
    Width --> NextPass["V3Task"]
```
**Semantic Analysis Pass Sequence**
Sources: [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:16-51]()

## Linking and Name Resolution

Linking resolves all name references in the design and builds the module hierarchy. This is implemented through multiple passes because references can be forward, backward, or hierarchical, and parameterization can change what names are visible. Key passes include `V3LinkParse`, `V3LinkCells`, `V3LinkDot`, `V3LinkResolve`, `V3LinkLevel`, `V3LinkLValue`, `V3LinkInc`, and `V3LinkJump`, which utilize `V3SymTable` symbol tables (`VSymEnt`) to manage scopes and hierarchical names.

For details, see [Linking and Name Resolution](#3.1).

Sources: [src/V3LinkDot.cpp:1-51]()

### Diagram: Natural Language Space to Code Entity Space for Linking
```mermaid
graph LR
    SystemModule["ModuleInstance"] --> AstCell["AstCell"]
    HierarchicalSignal["SignalReference"] --> AstVarRef["AstVarRef"]
    SymbolTableLookup["SymbolTable"] --> VSymEnt["VSymEnt"]
```
**Natural Language Space to Code Entity Space for Linking**
Sources: [src/V3LinkDot.cpp:52-62]()

## Width and Type Inference

Width analysis determines the bit width and data type of every expression in the design. This is a complex process managed by passes such as `V3Width`, `V3WidthSel`, `V3WidthCommit`, `V3Slice`, and `V3Cast`, implementing two-pass width analysis, type inference, extension/truncation, and conversion node insertion according to SystemVerilog rules.

For details, see [Width and Type Inference](#3.2).

Sources: [src/V3Width.cpp:16-40]()

### Diagram: Natural Language Space to Code Entity Space for Width Analysis
```mermaid
graph LR
    WidthContext["ExpressionContext"] --> WidthVP["WidthVP"]
    ConstantLiteral["NumericLiteral"] --> AstConst["AstConst"]
    TypeInference["WidthVisitor"] --> WidthVisitor["WidthVisitor"]
```
**Natural Language Space to Code Entity Space for Width Analysis**
Sources: [src/V3Width.cpp:16-40](), [src/V3Width.cpp:166-169]()

## Parameterization

Parameter expansion evaluates parameters, expands generate blocks, and clones modules and classes for different parameter sets using `V3Param` and `ParameterizedHierBlocks`.

For details, see [Parameterization](#3.3).

Sources: [src/V3Param.cpp:16-51](), [src/V3Param.cpp:91-120]()

## Key Semantic Classes

The following table associates the high-level semantic tasks with the primary C++ classes in the `src/` directory.

| Task | Primary Class | Implementation File |
| :--- | :--- | :--- |
| **Name Resolution** | `LinkDotResolveVisitor` | [src/V3LinkDot.cpp:26-29]() |
| **Symbol Management** | `VSymEnt` / `VSymGraph` | [src/V3LinkDot.cpp:52-62]() |
| **Width Inference** | `WidthVisitor` | [src/V3Width.cpp:16-40]() |
| **Parameterization** | `ParameterizedHierBlocks` | [src/V3Param.cpp:91-120]() |

Sources: [src/V3LinkDot.cpp:26-62](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:91-120]()

---


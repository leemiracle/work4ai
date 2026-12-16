<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Propagation and Simplification · fetched 2026-11-16 -->

# Propagation and Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/ail_simplifier.py](angr/analyses/decompiler/ail_simplifier.py)
- [angr/analyses/decompiler/block_simplifier.py](angr/analyses/decompiler/block_simplifier.py)
- [angr/analyses/decompiler/callsite_maker.py](angr/analyses/decompiler/callsite_maker.py)
- [angr/analyses/decompiler/ccall_rewriters/__init__.py](angr/analyses/decompiler/ccall_rewriters/__init__.py)
- [angr/analyses/decompiler/ccall_rewriters/amd64_ccalls.py](angr/analyses/decompiler/ccall_rewriters/amd64_ccalls.py)
- [angr/analyses/decompiler/ccall_rewriters/arm_ccalls.py](angr/analyses/decompiler/ccall_rewriters/arm_ccalls.py)
- [angr/analyses/decompiler/ccall_rewriters/rewriter_base.py](angr/analyses/decompiler/ccall_rewriters/rewriter_base.py)
- [angr/analyses/decompiler/ccall_rewriters/x86_ccalls.py](angr/analyses/decompiler/ccall_rewriters/x86_ccalls.py)
- [angr/analyses/decompiler/clinic.py](angr/analyses/decompiler/clinic.py)
- [angr/analyses/decompiler/decompilation_options.py](angr/analyses/decompiler/decompilation_options.py)
- [angr/analyses/decompiler/decompiler.py](angr/analyses/decompiler/decompiler.py)
- [angr/analyses/decompiler/expression_narrower.py](angr/analyses/decompiler/expression_narrower.py)
- [angr/analyses/decompiler/optimization_passes/optimization_pass.py](angr/analyses/decompiler/optimization_passes/optimization_pass.py)
- [angr/analyses/decompiler/peephole_optimizations/modulo_simplifier.py](angr/analyses/decompiler/peephole_optimizations/modulo_simplifier.py)
- [angr/analyses/decompiler/peephole_optimizations/optimized_div_simplifier.py](angr/analyses/decompiler/peephole_optimizations/optimized_div_simplifier.py)
- [angr/analyses/decompiler/structured_codegen/c.py](angr/analyses/decompiler/structured_codegen/c.py)
- [angr/analyses/s_propagator.py](angr/analyses/s_propagator.py)
- [angr/analyses/s_reaching_definitions/s_rda_model.py](angr/analyses/s_reaching_definitions/s_rda_model.py)
- [angr/analyses/s_reaching_definitions/s_rda_view.py](angr/analyses/s_reaching_definitions/s_rda_view.py)
- [angr/analyses/s_reaching_definitions/s_reaching_definitions.py](angr/analyses/s_reaching_definitions/s_reaching_definitions.py)
- [angr/utils/ssa/__init__.py](angr/utils/ssa/__init__.py)
- [angr/utils/ssa/tmp_uses_collector.py](angr/utils/ssa/tmp_uses_collector.py)
- [angr/utils/ssa/vvar_uses_collector.py](angr/utils/ssa/vvar_uses_collector.py)
- [tests/analyses/decompiler/test_ccall_rewriter_arm.py](tests/analyses/decompiler/test_ccall_rewriter_arm.py)
- [tests/analyses/decompiler/test_ccall_rewriting.py](tests/analyses/decompiler/test_ccall_rewriting.py)
- [tests/analyses/decompiler/test_decompiler.py](tests/analyses/decompiler/test_decompiler.py)
- [tests/analyses/decompiler/test_narrowing_exprs.py](tests/analyses/decompiler/test_narrowing_exprs.py)
- [tests/analyses/decompiler/test_signed_division_by_constant.py](tests/analyses/decompiler/test_signed_division_by_constant.py)
- [tests/analyses/test_callsite_maker.py](tests/analyses/test_callsite_maker.py)
- [tests/analyses/test_srda_model.py](tests/analyses/test_srda_model.py)

</details>



## Purpose and Scope

This page documents the propagation and simplification phases within the Clinic AIL transformation pipeline. These phases are critical for producing clean, readable decompiled code by eliminating redundant assignments, propagating constant and variable values, and applying various peephole optimizations to simplify expressions and statements.

For information about the overall Clinic pipeline, see [Decompilation Overview](#6.1). For SSA transformation, see [SSA Transformation](#6.3.1). For variable recovery, see [Variable Recovery and Semantic Naming](#6.3.3).

## Overview

Propagation and simplification occur at multiple stages within `Clinic`, operating at both block and function levels. The process is inherently iterative, with multiple rounds of propagation followed by simplification to reach a fixed point where no further improvements can be made.

**Clinic Stages Involved:**

```mermaid
graph LR
    SSA0["SSA_LEVEL0_TRANSFORMATION<br/>(Stage 9)"]
    ConstProp["CONSTANT_PROPAGATION<br/>(Stage 5)"]
    TrackSP["TRACK_STACK_POINTERS<br/>(Stage 4)"]
    PreSSA1["PRE_SSA_LEVEL1_SIMPLIFICATIONS<br/>(Stage 10)"]
    SSA1["SSA_LEVEL1_TRANSFORMATION<br/>(Stage 11)"]
    PostSSA1["POST_SSA_LEVEL1_SIMPLIFICATIONS<br/>(Stage 12)"]
    Callsites["MAKE_CALLSITES<br/>(Stage 6)"]
    PostCallsites["POST_CALLSITES<br/>(Stage 7)"]
    
    SSA0 --> ConstProp
    ConstProp --> TrackSP
    TrackSP --> PreSSA1
    PreSSA1 --> SSA1
    SSA1 --> PostSSA1
    PostSSA1 --> Callsites
    Callsites --> PostCallsites
    
    ConstProp -.constant-only<br/>propagation.-> ConstProp
    PreSSA1 -.block simplification<br/>function simplification.-> PreSSA1
    PostCallsites -.full propagation<br/>dead code elimination.-> PostCallsites
```

Sources: [angr/analyses/decompiler/clinic.py:178-201]()

## Constant Propagation Stage

The first major propagation phase occurs early in the pipeline. This stage performs **constant-only propagation** across the entire function with a single iteration, replacing uses of variables with their constant values where possible.

```mermaid
graph TB
    Input["AIL Graph"]
    SimplifyFunc["_simplify_function<br/>remove_dead_memdefs=False<br/>unify_variables=False<br/>narrow_expressions=False<br/>only_consts=True<br/>max_iterations=1"]
    Simplifier["AILSimplifier"]
    Propagator["SPropagator"]
    Output["AIL Graph<br/>(Constants Propagated)"]
    
    Input --> SimplifyFunc
    SimplifyFunc --> Simplifier
    Simplifier --> Propagator
    Propagator -.replacements.-> Simplifier
    Simplifier --> Output
    
    Note1["Only constant values<br/>are propagated"]
    Note2["Single iteration<br/>for efficiency"]
    
    SimplifyFunc -.-> Note1
    SimplifyFunc -.-> Note2
```

**Key Configuration:**
- `only_consts=True`: Restricts propagation to constant values only [angr/analyses/s_propagator.py:111]()
- `max_iterations=1`: Single pass for efficiency in the propagator [angr/analyses/decompiler/ail_simplifier.py:210]()
- Dead memory definitions are NOT removed at this stage to avoid losing potential arguments.
- Variable unification is deferred until after callsites are established.

Sources: [angr/analyses/decompiler/clinic.py:623-634](), [angr/analyses/decompiler/ail_simplifier.py:209-307](), [angr/analyses/s_propagator.py:111]()

## Pre-SSA Level 1 Simplifications

This is an extensive simplification phase occurring before SSA Level 1 transformation. It consists of multiple simplification rounds at both block and function levels.

```mermaid
graph TB
    subgraph "Block-Level Simplification"
        BlockSimp1["_simplify_blocks<br/>(Round 1)"]
        BlockCache["BlockCache"]
        BlockSimplifier["BlockSimplifier"]
        StackPtrTracker["StackPointerTracker"]
    end
    
    subgraph "Function-Level Simplification"
        FuncSimp1["_simplify_function<br/>(Round 1)"]
        AILSimp["AILSimplifier"]
        RDA["SReachingDefinitions"]
        Prop["SPropagator"]
    end
    
    subgraph "Optimization Passes"
        OptPass1["_run_simplification_passes<br/>(After Single Block)"]
        OptPass2["_run_simplification_passes<br/>(Before SSA Level 1)"]
    end
    
    BlockSimp1 --> OptPass1
    OptPass1 --> FuncSimp1
    FuncSimp1 --> BlockSimp2["_simplify_blocks<br/>(Round 2)"]
    BlockSimp2 --> OptPass2
    
    BlockSimp1 -.uses.-> BlockCache
    BlockSimp1 -.uses.-> StackPtrTracker
    BlockSimp1 -.creates.-> BlockSimplifier
    
    FuncSimp1 -.creates.-> AILSimp
    AILSimp -.computes.-> RDA
    AILSimp -.computes.-> Prop
```

**Simplification Round 1 (Block Level):**
- Processes each block individually with `BlockSimplifier` [angr/analyses/decompiler/clinic.py:876-919]()
- Uses `StackPointerTracker` for accurate offset resolution [angr/analyses/decompiler/clinic.py:43]()
- Caches results in `BlockCache` to avoid redundant computation [angr/analyses/decompiler/clinic.py:138]()
- Applies peephole optimizations at expression and statement levels.

**Simplification Round 1 (Function Level):**
- Full function-level propagation via `AILSimplifier` [angr/analyses/decompiler/ail_simplifier.py:44]()
- `remove_dead_memdefs=False`: Preserves memory definitions (important before callsite creation) [angr/analyses/decompiler/clinic.py:669]()
- `unify_variables=False`: Variable unification deferred [angr/analyses/decompiler/clinic.py:670]()
- `narrow_expressions=False`: Expression narrowing deferred [angr/analyses/decompiler/clinic.py:671]()

Sources: [angr/analyses/decompiler/clinic.py:656-705](), [angr/analyses/decompiler/clinic.py:876-919](), [angr/analyses/decompiler/clinic.py:43](), [angr/analyses/decompiler/clinic.py:138](), [angr/analyses/decompiler/ail_simplifier.py:44]()

## Post-Callsite Simplifications

After callsites are created via `CallSiteMaker`, multiple rounds of aggressive simplification occur. At this stage, dead memory definitions can be safely removed since function arguments have been identified.

```mermaid
graph TB
    Input["AIL Graph<br/>(After Callsites)"]
    
    subgraph "Simplification Round 1"
        BlockSimp3["_simplify_blocks"]
        FuncSimp2["_simplify_function<br/>remove_dead_memdefs=True<br/>unify_variables=True<br/>narrow_expressions=True"]
        OptPass3["_run_simplification_passes"]
    end
    
    subgraph "Simplification Round 2"
        BlockSimp4["_simplify_blocks"]
        OptPass4["_run_simplification_passes"]
        FuncSimp3["_simplify_function<br/>remove_dead_memdefs=True<br/>unify_variables=True"]
    end
    
    Input --> OptPass3
    OptPass3 --> FuncSimp2
    FuncSimp2 --> BlockSimp3
    BlockSimp3 --> OptPass4
    OptPass4 --> FuncSimp3
    FuncSimp3 --> BlockSimp4
    
    DeadMemDefs["Dead Memory Definition<br/>Removal Enabled"]
    VarUnification["Variable Unification<br/>Enabled"]
    
    FuncSimp2 -.-> DeadMemDefs
    FuncSimp2 -.-> VarUnification
```

**Key Differences from Earlier Stages:**
- `remove_dead_memdefs=True`: Aggressively removes unused stack variables [angr/analyses/decompiler/clinic.py:713]()
- `unify_variables=True`: Merges equivalent variables [angr/analyses/decompiler/clinic.py:715]()
- `narrow_expressions=True`: Reduces expression widths where safe [angr/analyses/decompiler/clinic.py:716]()
- Multiple iterations (up to 4 rounds) to reach a fixed point [angr/analyses/decompiler/clinic.py:713-795]()

Sources: [angr/analyses/decompiler/clinic.py:713-795]()

## Block-Level Simplification

The `BlockSimplifier` analysis operates on individual AIL blocks, applying propagation and dead code elimination within block boundaries.

**BlockSimplifier Architecture:**

```mermaid
graph TB
    Block["ailment.Block"]
    Simplifier["BlockSimplifier"]
    
    subgraph "Internal Components"
        EliminateSSA["_eliminate_self_assignments"]
        Propagation["_compute_propagation<br/>(SPropagator)"]
        RDA["_compute_reaching_definitions<br/>(SReachingDefinitions)"]
        DeadElim["_eliminate_dead_assignments"]
        Peephole["_peephole_optimize"]
    end
    
    subgraph "Peephole Optimizations"
        ExprOpts["PeepholeOptimizationExprBase"]
        StmtOpts["PeepholeOptimizationStmtBase"]
    end
    
    Block --> Simplifier
    Simplifier --> EliminateSSA
    EliminateSSA --> Propagation
    Propagation --> DeadElim
    DeadElim --> Peephole
    
    Peephole --> ExprOpts
    Peephole --> StmtOpts
    
    Propagation -.uses.-> RDA
    DeadElim -.uses.-> RDA
```

**Iterative Simplification Process:**
The simplification process iterates until a fixed point is reached (maximum 30 iterations):
1. **Self-Assignment Elimination**: Remove assignments like `v1 = v1`.
2. **Propagation**: Replace variable uses with their values using `SPropagator` [angr/analyses/s_propagator.py:100]().
3. **Dead Code Elimination**: Remove assignments to temporaries that are never used using `SReachingDefinitions` [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:22]().
4. **Peephole Optimization**: Apply pattern-based transformations.

Sources: [angr/analyses/decompiler/block_simplifier.py:125-179](), [angr/analyses/s_propagator.py:100](), [angr/analyses/s_reaching_definitions/s_reaching_definitions.py:22]()

## Function-Level Simplification

The `AILSimplifier` analysis performs sophisticated simplification across the entire function graph, coordinating multiple sub-analyses.

**AILSimplifier Workflow:**

```mermaid
graph TB
    Start["AIL Function Graph"]
    
    subgraph "Phase 1: Expression Narrowing"
        NarrowCheck{narrow_expressions?}
        RemoveDead1["_iteratively_remove_dead_assignments"]
        NarrowExprs["_narrow_exprs"]
    end
    
    subgraph "Phase 2: Expression Folding"
        FoldExprs["_fold_exprs"]
        PartialConst["_propagate_partial_constant_exprs"]
        PhiConst["_rewrite_phi_const_exprs"]
    end
    
    subgraph "Phase 3: Const-Only Mode Exit"
        OnlyConstsCheck{only_consts?}
        RemoveDead2["_iteratively_remove_dead_assignments"]
    end
    
    subgraph "Phase 4: Advanced Simplifications"
        RewriteCCalls["_rewrite_ccalls"]
        RewriteDirty["_rewrite_dirty_calls"]
        UnifyCheck{unify_variables?}
        UnifyVars["_unify_local_variables"]
        FoldCalls["_fold_call_exprs"]
    end
    
    Start --> NarrowCheck
    NarrowCheck -->|Yes| RemoveDead1
    RemoveDead1 --> NarrowExprs
    NarrowExprs --> FoldExprs
    NarrowCheck -->|No| FoldExprs
    
    FoldExprs --> PartialConst
    PartialConst --> PhiConst
    
    PhiConst --> OnlyConstsCheck
    OnlyConstsCheck -->|Yes| End["Complete"]
    OnlyConstsCheck -->|No| RemoveDead2
    
    RemoveDead2 --> RewriteCCalls
    RewriteCCalls --> RewriteDirty
    RewriteDirty --> UnifyCheck
    UnifyCheck -->|Yes| UnifyVars
    UnifyVars --> FoldCalls
    UnifyCheck -->|No| End
    FoldCalls --> End
```

Sources: [angr/analyses/decompiler/ail_simplifier.py:209-307]()

## Propagation Mechanisms

Two propagator analyses are used depending on the IR level:

### SPropagator (AIL)
The primary propagator for AIL code, computing which expressions can be safely replaced at each code location [angr/analyses/s_propagator.py:96]().
- **SSA Support**: Operates on AIL graphs in SSA form.
- **Replacement Logic**: Builds a mapping of `AILCodeLocation` to expression replacements [angr/analyses/s_propagator.py:91]().
- **Constant Propagation**: Can be restricted to constant-only mode [angr/analyses/s_propagator.py:111]().

Sources: [angr/analyses/s_propagator.py:96-162](), [angr/analyses/s_propagator.py:91](), [angr/analyses/s_propagator.py:111]()

## Expression Folding and Transformation

### Partial Constant Propagation
Propagates expressions where high bits are known to be zero, allowing bitwise operations to be simplified to constants [angr/analyses/decompiler/ail_simplifier.py:177]().
Implemented via `PartialConstantExprRewriter` [angr/analyses/decompiler/ail_simplifier.py:177]().

### Phi Variable Constant Rewriting
When all sources of a `Phi` variable are constants, the `Phi` can be replaced with a single constant [angr/analyses/decompiler/ail_simplifier.py:233]().

### Expression Narrowing
The `ExpressionNarrower` attempts to reduce the bit-width of expressions if the high bits are never used (e.g., masking an `Add` with `0xff`) [angr/analyses/decompiler/expression_narrower.py:61]().

Sources: [angr/analyses/decompiler/ail_simplifier.py:177](), [angr/analyses/decompiler/ail_simplifier.py:233-250](), [angr/analyses/decompiler/expression_narrower.py:61]()

## Dead Code Elimination

Dead assignment removal is performed iteratively:
- **Temporaries**: Removes assignments to `ailment.Expr.Tmp` that have no uses [angr/analyses/decompiler/block_simplifier.py:305]().
- **Memory Definitions**: When `remove_dead_memdefs=True`, removes stack variable stores that are never loaded, provided they aren't part of a call site [angr/analyses/decompiler/ail_simplifier.py:210]() (via `_iteratively_remove_dead_assignments`).

Sources: [angr/analyses/decompiler/block_simplifier.py:305-372](), [angr/analyses/decompiler/ail_simplifier.py:210]()

## Peephole Optimizations

Peephole optimizations apply localized pattern-matching transformations.

| Type | Base Class | Applied To |
|------|-----------|------------|
| Expression | `PeepholeOptimizationExprBase` | Individual expressions (e.g., `x ^ x -> 0`) |
| Statement | `PeepholeOptimizationStmtBase` | Individual statements (e.g., redundant store removal) |
| Multi-Statement | `PeepholeOptimizationMultiStmtBase` | Sequences of statements |

These are orchestrated by `BlockSimplifier` [angr/analyses/decompiler/block_simplifier.py:378](). The `PeepholeOptimizationBundle` [angr/analyses/decompiler/block_simplifier.py:45]() is used to reuse initialized peephole optimizer instances across multiple `BlockSimplifier` invocations.

Sources: [angr/analyses/decompiler/block_simplifier.py:378-391](), [angr/analyses/decompiler/block_simplifier.py:45]()

## CCall Rewriting

`AILSimplifier` includes a phase to rewrite VEX `ccall` expressions into more readable AIL expressions [angr/analyses/decompiler/ail_simplifier.py:269](). This is handled by architecture-specific `CCallRewriter` implementations.

For example, on AMD64, `amd64g_calculate_condition` ccalls are rewritten into comparison operations like `CmpLE` or `CmpGT` [angr/analyses/decompiler/ccall_rewriters/amd64_ccalls.py:25-160]().

```mermaid
graph TD
    VEXCCall["VEXCCallExpression"]
    CCallRewriterBase["CCallRewriterBase"]
    AMD64Rewriter["AMD64CCallRewriter"]
    X86Rewriter["X86CCallRewriter"]
    ARMRewriter["ARMCCallRewriter"]
    RewrittenExpr["AIL Expression<br/>(e.g., BinaryOp, Convert)"]

    VEXCCall --> CCallRewriterBase
    CCallRewriterBase <|-- AMD64Rewriter
    CCallRewriterBase <|-- X86Rewriter
    CCallRewriterBase <|-- ARMRewriter
    AMD64Rewriter --> RewrittenExpr
    X86Rewriter --> RewrittenExpr
    ARMRewriter --> RewrittenExpr
```

Sources: [angr/analyses/decompiler/ail_simplifier.py:269](), [angr/analyses/decompiler/ccall_rewriters/amd64_ccalls.py:25-160](), [angr/analyses/decompiler/ccall_rewriters/rewriter_base.py:8](), [angr/analyses/decompiler/ccall_rewriters/x86_ccalls.py:8](), [angr/analyses/decompiler/ccall_rewriters/arm_ccalls.py:8]()

## Variable Unification

When `unify_variables=True`, `AILSimplifier` merges variables that always have the same value.
- **Detection**: Identifies `v1 = v2` relationships.
- **Merging**: Groups equivalent variables and picks a canonical representative.
- **Rewriting**: Replaces all uses of unified variables with the representative [angr/analyses/decompiler/ail_simplifier.py:287-291]().

Sources: [angr/analyses/decompiler/ail_simplifier.py:287-291](), [angr/analyses/decompiler/clinic.py:715]()

## Summary

Propagation and simplification are fundamental to producing readable decompiled code. The multi-stage, iterative approach in `Clinic` balances performance with effectiveness:
1. **Early stages** focus on constant propagation and basic simplification.
2. **Middle stages** perform more aggressive optimization after SSA transformation.
3. **Late stages** apply full propagation, unification, and dead code elimination.

Sources: [angr/analyses/decompiler/clinic.py:623-795](), [angr/analyses/decompiler/ail_simplifier.py:209-307]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 4 Optimization and Transformation · fetched 2026-11-19 -->

# Optimization and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Dfg.cpp](src/V3Dfg.cpp)
- [src/V3Dfg.h](src/V3Dfg.h)
- [src/V3DfgAstToDfg.cpp](src/V3DfgAstToDfg.cpp)
- [src/V3DfgBreakCycles.cpp](src/V3DfgBreakCycles.cpp)
- [src/V3DfgCache.h](src/V3DfgCache.h)
- [src/V3DfgContext.h](src/V3DfgContext.h)
- [src/V3DfgCse.cpp](src/V3DfgCse.cpp)
- [src/V3DfgDataType.h](src/V3DfgDataType.h)
- [src/V3DfgDfgToAst.cpp](src/V3DfgDfgToAst.cpp)
- [src/V3DfgOptimizer.cpp](src/V3DfgOptimizer.cpp)
- [src/V3DfgPasses.cpp](src/V3DfgPasses.cpp)
- [src/V3DfgPasses.h](src/V3DfgPasses.h)
- [src/V3DfgPeephole.cpp](src/V3DfgPeephole.cpp)
- [src/V3DfgPeepholePatterns.h](src/V3DfgPeepholePatterns.h)
- [src/V3DfgRegularize.cpp](src/V3DfgRegularize.cpp)
- [src/V3DfgSynthesize.cpp](src/V3DfgSynthesize.cpp)
- [src/V3DfgVertices.h](src/V3DfgVertices.h)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [test_regress/t/t_dfg_break_cycles.py](test_regress/t/t_dfg_break_cycles.py)
- [test_regress/t/t_dfg_break_cycles.v](test_regress/t/t_dfg_break_cycles.v)
- [test_regress/t/t_dfg_peephole.py](test_regress/t/t_dfg_peephole.py)
- [test_regress/t/t_dfg_peephole.v](test_regress/t/t_dfg_peephole.v)
- [test_regress/t/t_dfg_true_cycle_bad.out](test_regress/t/t_dfg_true_cycle_bad.out)
- [test_regress/t/t_opt_const.py](test_regress/t/t_opt_const.py)
- [test_regress/t/t_opt_const_dfg.py](test_regress/t/t_opt_const_dfg.py)

</details>



## Purpose and Scope

This section documents the middle-end transformation pipeline that optimizes and restructures the Abstract Syntax Tree (AST) after semantic analysis and before code generation. These transformations convert high-level Verilog constructs into forms suitable for efficient C++ emission, performing constant folding, gate-level simplification, function inlining, structural rewrites, and expression management.

For details on transformation pass architecture, statistics, and control-flow utilities, see [Transformation Pass Architecture](#4.1). For earlier semantic analysis, see [Semantic Analysis](#3). For later scheduling and code generation phases, see [Advanced Features](#5) and [Code Generation](#6).

Sources: [src/V3Task.cpp:16-24](), [src/V3Gate.cpp:16-22](), [src/V3Order.cpp:16-71]()

---

## Transformation Pass Overview

### Pass Execution Model

Verilator's middle-end executes a sequential pipeline of optimization passes on the AST. Each pass traverses the tree using the `VNVisitor` pattern, modifying nodes in place or replacing subtrees.

**Key characteristics:**
- **Single-threaded execution**: Passes execute single-threaded via `VL_MT_DISABLED_CODE_UNIT` [src/V3Tristate.cpp:120](), [src/V3Order.cpp:74]()
- **In-place modification**: Passes directly manipulate AST structures rather than building parallel trees
- **Node state tracking**: Temporary pass-local state is stored using node user fields (e.g., `user1()`, `user2()`) [src/V3Simulate.h:84-88](), [src/V3Gate.cpp:151-153]()
- **Graph-based analysis**: Complex passes build auxiliary dependency graphs using `V3Graph` [src/V3Tristate.cpp:125](), [src/V3Order.cpp:111]()

For details on visitor patterns, pass ordering dependencies, statistics collection via `V3Stats`, and control-flow graph utilities (`V3Cfg`), see [Transformation Pass Architecture](#4.1).

Title: Middle-End Pass Pipeline Overview
```mermaid
graph TB
    subgraph "Constant and Simulation"
        CONST["V3Const"]
        SIM["V3Simulate"]
        UNKNOWN["V3Unknown"]
    end
    
    subgraph "Structural Elaboration"
        TASK["V3Task"]
        INST["V3Inst"]
        SCOPE["V3Scope"]
        INLINE["V3Inline"]
        CLS["V3Class"]
    end
    
    subgraph "Gate and Dataflow Optimization"
        GATE["V3Gate"]
        DFG["V3Dfg Subsystem"]
        TRISTATE["V3Tristate"]
        ACTIVE["V3Active"]
        DELAYED["V3Delayed"]
    end
    
    subgraph "Expression & Logic Management"
        PREMIT["V3Premit"]
        EXPAND["V3Expand"]
        ORDER["V3Order"]
        DEPTH["V3Depth"]
    end
    
    CONST --> SIM
    SIM --> TASK
    TASK --> INST
    INST --> SCOPE
    SCOPE --> INLINE
    INLINE --> GATE
    GATE --> DFG
    DFG --> TRISTATE
    TRISTATE --> ACTIVE
    ACTIVE --> DELAYED
    DELAYED --> ORDER
    ORDER --> PREMIT
    PREMIT --> EXPAND
    EXPAND --> DEPTH
```
Sources: [src/V3Simulate.h:18-25](), [src/V3Gate.cpp:16-22](), [src/V3Order.cpp:16-71](), [src/V3Delayed.cpp:16-46]()

---

## Function and Task Processing

The function and task subsystem handles user-defined functions, tasks, named blocks, DPI integration, duplicate function merging, and dead code elimination. 

For complete details on task handling, named blocks, DPI wrappers, and dead code elimination, see [Function and Task Processing](#4.2).

Title: Function Processing and Inlining Flow
```mermaid
graph TB
    TASK_VISIT["TaskStateVisitor"]
    BUILD_GRAPH["Build Call Graph\nTaskFTaskVertex"]
    CHECK_PURITY["Analyze Purity and Inlineability"]
    DECIDE_INLINE{"Can Inline?"}
    INLINE_FN["createInlinedFTask"]
    CALL_FN["createNonInlinedFTask\nAstCCall"]
    CLEANUP["V3Dead / V3Combine"]

    TASK_VISIT --> BUILD_GRAPH
    BUILD_GRAPH --> CHECK_PURITY
    CHECK_PURITY --> DECIDE_INLINE
    DECIDE_INLINE -->|"Yes"| INLINE_FN
    DECIDE_INLINE -->|"No"| CALL_FN
    INLINE_FN --> CLEANUP
    CALL_FN --> CLEANUP
```
Sources: [src/V3Task.cpp:43-92](), [src/V3Task.cpp:95-286]()

---

## Module Elaboration

Module elaboration establishes the instance hierarchy, maps `VarScope` contexts, and flattens small modules via inlining. 

For detailed explanations of `V3Inst`, `V3Scope`, `V3Descope`, `V3Inline`, and `V3Class`, see [Module Elaboration](#4.3).

Title: Module Instantiation and Scope Elaboration
```mermaid
graph TB
    INST["V3Inst\nExpand AstCell Pins to AstAlias/Assign"]
    SCOPE["V3Scope\nCreate AstScope Hierarchies"]
    INLINE["V3Inline\nInlineModGraph Analysis"]
    CLASS["V3Class\nObject-Oriented Class Lowering"]

    INST --> SCOPE
    SCOPE --> INLINE
    INLINE --> CLASS
```
Sources: [src/V3Inst.cpp:16-22](), [src/V3Inline.cpp:45-70](), [src/V3Scope.cpp:16-22]()

---

## Gate-Level Optimization

Gate-level optimizations perform wire elimination, constant folding, substitution, duplicate logic detection, and unrolling across a flattened graph. 

For complete documentation on `V3Gate`, `V3Const`, `V3Subst`, `V3Life`/`V3LifePost`, `V3MergeCond`, `V3Localize`, and `V3Unroll`, see [Gate-Level Optimization](#4.4).

Title: Gate Graph Structure and Optimization
```mermaid
graph TB
    G_BUILD["GateGraph Build"]
    G_VAR["GateVarVertex\nAstVarScope"]
    G_LOGIC["GateLogicVertex\nAstNode"]
    G_SUBST["V3Subst / V3Gate\nSubstitute and Eliminate Wires"]

    G_BUILD --> G_VAR
    G_BUILD --> G_LOGIC
    G_VAR --> G_SUBST
    G_LOGIC --> G_SUBST
```
Sources: [src/V3Gate.cpp:45-140](), [src/V3Gate.cpp:191-314]()

---

## DFG Dataflow Optimization

The Dataflow Graph (DFG) subsystem translates AST regions into an explicit dataflow graph to run peephole optimizations, common subexpression elimination (CSE), cycle breaking, and synthesis. 

For detailed documentation on AST-to-DFG conversion, peephole patterns (`V3DfgPeephole.cpp`), CSE, and DFG-to-AST conversion, see [DFG Dataflow Optimization](#4.5).

Title: DFG Subsystem Pipeline
```mermaid
graph TB
    AST_DFG["AstToDfg Conversion"]
    SYNTH["V3DfgSynthesize"]
    PEEP["V3DfgPeephole Optimization"]
    CSE["V3DfgCse Common Subexpression Elimination"]
    BREAK["V3DfgBreakCycles"]
    DFG_AST["DfgToAst Conversion"]

    AST_DFG --> SYNTH
    SYNTH --> PEEP
    PEEP --> CSE
    CSE --> BREAK
    BREAK --> DFG_AST
```
Sources: [src/V3DfgPeephole.cpp:17-37](), [src/V3Dfg.cpp:1-50]()

---

## Logic Ordering

The `V3Order` pass constructs a dependency graph over variables and logic blocks, breaks soft cycles, ranks vertices, and schedules statement execution order. 

For detailed descriptions of dependency graph construction, topological ordering, and parallel scheduling, see [Logic Ordering](#4.6).

Title: Logic Ordering and Scheduling Flow
```mermaid
graph TB
    BUILD["V3Order::buildOrderGraph\nBuilds OrderGraph"]
    ACYC["V3Order::orderOrderGraph\nBreaks cycles via acyclic()"]
    RANK["graph.order()\nAssigns Ranks"]
    MOVE["OrderMoveGraph::build\nConstructs Move Graph"]
    EMIT["createSerial / createParallel\nGenerates AstCFunc"]

    BUILD --> ACYC
    ACYC --> RANK
    RANK --> MOVE
    MOVE --> EMIT
```
Sources: [src/V3Order.cpp:16-71](), [src/V3Order.cpp:84-132]()

---

## Other Transformations

A wide range of additional transformation passes handle non-blocking assignments (NBAs), tristate logic, active domains, lookup tables, unknown values, and expression depth limits.

For details on remaining passes (`V3Delayed`, `V3Tristate`, `V3Active`, `V3Table`, `V3Unknown`, `V3Premit`, `V3Expand`, `V3Depth`, `V3Case`, `V3Split`, `V3Clean`, `V3Force`, `V3LiftExpr`, `V3Undriven`), see [Other Transformations](#4.7).

Title: Non-Blocking Assignment and Tristate Handling
```mermaid
graph TB
    TRISTATE["V3Tristate\nExpand inout/bufif to driver-enable pairs"]
    DELAYED["V3Delayed\nTransform AstAssignDly into Shadow/Flag/Queue schemes"]
    ACTIVE["V3Active\nDecompose always blocks into AstActive domains"]
    UNKNOWN["V3Unknown\nHandle x/z and random initialization"]

    TRISTATE --> DELAYED
    DELAYED --> ACTIVE
    ACTIVE --> UNKNOWN
```
Sources: [src/V3Tristate.cpp:16-51](), [src/V3Delayed.cpp:16-58](), [src/V3Unknown.cpp:16-29]()

---


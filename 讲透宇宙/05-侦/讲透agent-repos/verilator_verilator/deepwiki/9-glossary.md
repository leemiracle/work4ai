<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_types.h](include/verilated_types.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope
This page provides definitions, technical context, and implementation pointers for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Verilator compiler and runtime. It serves as a reference for onboarding engineers to map high-level simulation and compiler concepts to specific C++ classes, data structures, and implementation logic.

---

## Core Compiler Terminology

### AST (Abstract Syntax Tree)
The internal hierarchical representation of the parsed Verilog and SystemVerilog design. Verilator transforms, optimizes, and analyzes the design by traversing and mutating this tree.
*   **AstNode**: The base class for all nodes in the tree [src/V3Ast.h:51-123]().
*   **AstNodeExpr**: The base class for all expression nodes that evaluate to a value [src/V3AstNodeExpr.h:44-51]().
*   **AstNodeStmt**: The base class for all statement nodes representing executable logic or declarations [src/V3AstNodeStmt.h]().
*   **VN_IS / VN_CAST / VN_AS**: Macros used for efficient type checking and downcasting of AST nodes, replacing standard C++ `dynamic_cast` for performance [src/V3Ast.h:76-100]().

### Visitor Pattern
The primary traversal mechanism used across compiler passes. Most transformation and analysis passes subclass `VNVisitor` or `VNVisitorConst` to implement custom node-dispatch behavior [src/V3Ast.h:146-150]().

### DFG (Dataflow Graph)
A specialized graph-based intermediate representation used for fine-grained logic optimization. Unlike the AST, the DFG exposes precise data dependencies between primitive bit operations, enabling advanced peephole optimizations, common subexpression elimination (CSE), and constant folding [Changes:52-62]().

### Elaboration
The multi-phase process of resolving module instantiations, expanding parameters, evaluating generate blocks, and establishing the full structural hierarchy.
*   **V3LinkDot**: Resolves hierarchical signal, port, and module references [src/V3LinkDot.cpp:16-29]().
*   **V3Param**: Handles parameter substitution and module cloning for unique parameter configurations [src/V3Param.cpp:16-47]().

Sources: [src/V3Ast.h:51-150](), [src/V3AstNodeExpr.h:44-51](), [src/V3LinkDot.cpp:16-29](), [src/V3Param.cpp:16-47](), [Changes:52-62]()

---

## Technical Concept Mapping

The following diagram bridges high-level architectural concepts to their specific code entities within the Verilator codebase.

### Mapping: Compiler Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Parsing"]
        B["Width Inference"]
        C["Constant Folding"]
        D["Name Resolution"]
    end

    subgraph "Code Entity Space"
        A1["verilog.y"]
        A2["verilog.l"]
        B1["V3Width.cpp"]
        C1["V3Const.cpp"]
        D1["V3LinkDot.cpp"]
        D2["V3SymTable.h"]
    end

    A --> A1
    A --> A2
    B --> B1
    C --> C1
    D --> D1
    D --> D2
```
Sources: [src/verilog.y:1-176](), [src/verilog.l:1-178](), [src/V3Width.cpp:1-60](), [src/V3Const.cpp:1-50](), [src/V3LinkDot.cpp:16-29](), [src/V3SymTable.h]()

---

## Codebase-Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CData** | A 1-8 bit packed Verilog signal represented as `uint8_t`. | [include/verilated.h:122-122]() |
| **SData** | A 9-16 bit packed Verilog signal represented as `uint16_t`. | [include/verilated.h:123-123]() |
| **IData** | A 17-32 bit packed Verilog signal represented as `uint32_t`. | [include/verilated.h:124-124]() |
| **QData** | A 33-64 bit packed Verilog signal represented as `uint64_t`. | [include/verilated.h:125-125]() |
| **EData** | Data representing one element of `VlWide` (typically `uint32_t`). | [include/verilated.h:126-126]() |
| **WData** | "Wide Data": Signals wider than 64 bits, stored as arrays of `uint32_t`. | [include/verilated.h:126-126]() |
| **DPI** | Direct Programming Interface; C++ functions imported or exported from Verilog. | [include/verilated_dpi.h]() |
| **VPI** | Verilog Procedural Interface; standard C API for external hardware access. | [include/verilated_vpi.cpp]() |
| **User Field** | `user1p()`, `user2p()`, etc., providing temporary annotation storage on AST nodes during passes. | [src/V3Ast.h:150-187]() |
| **Clean/Dirty** | Indicates whether the upper unused bits of a C++ variable representing a packed signal are guaranteed to be zero. | [src/V3Const.cpp:104-109]() |

Sources: [include/verilated.h:122-126](), [src/V3Ast.h:150-187](), [src/V3Const.cpp:104-109]()

---

## Runtime & Simulation Terms

### VerilatedContext
The primary object managing simulation state, including current simulation time, global flags, error limits, and diagnostic queues. It coordinates the execution lifecycle [include/verilated.cpp:123-124]().

### VerilatedModel
The abstract base class for top-level C++ simulation models generated by Verilator. It exposes the `eval()` entry point used to advance simulation time and evaluate combinatorial/sequential logic [include/verilated.h:93-112]().

### Evaluation Regions
Implementation of stratified SystemVerilog event scheduling regions (such as Active, NBA, Observed, Reactive) to ensure cycle-accurate execution semantics [src/V3Sched.cpp]().

### Tracing (VCD/FST)
The runtime infrastructure for recording signal changes over simulation time:
*   **VCD**: Value Change Dump (text-based waveform format) [include/verilated_vcd_c.cpp]()
*   **FST**: Fast Signal Trace (binary, compact waveform format optimized for speed) [include/verilated_fst_c.cpp]()

Sources: [include/verilated.cpp:123-124](), [include/verilated.h:93-112](), [include/verilated_vcd_c.cpp](), [include/verilated_fst_c.cpp]()

---

## System Interaction Diagram

This diagram illustrates the runtime interaction loop between user driver code, the Verilator context, and the generated simulation model.

### Simulation Runtime Flow
```mermaid
sequenceDiagram
    participant U as "UserMain"
    participant C as "VerilatedContext"
    participant M as "VerilatedModel"
    participant R as "VerilatedRuntime"

    U->>C: "VerilatedContext()"
    U->>M: "Model(contextp)"
    loop "Simulation Loop"
        U->>C: "timeInc(step)"
        U->>M: "eval()"
        M->>R: "vl_finish() / vl_stop()"
        R-->>M: "Return Status"
        M-->>U: "Return"
    end
    U->>M: "final()"
```
Sources: [include/verilated.cpp:165-183](), [include/verilated.h:13-28]()

---

## Tooling Abbreviations

*   **ASAN**: AddressSanitizer, enabled during development to detect memory corruption in compiler passes [configure.ac:61-75]().
*   **GCOV**: GNU Coverage instrumentation used to measure test suite code coverage across Verilator source files [configure.ac:117-131]().
*   **Bison / Flex**: Parser generator (`verilog.y`) and lexical analyzer (`verilog.l`) used in the Verilator frontend [src/verilog.y:1-176](), [src/verilog.l:1-178]().

Sources: [src/verilog.y:1-176](), [src/verilog.l:1-178]()
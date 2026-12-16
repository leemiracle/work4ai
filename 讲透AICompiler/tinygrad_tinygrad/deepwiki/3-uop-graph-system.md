<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 3 UOp Graph System · fetched 2026-11-17 -->

# UOp Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



## Purpose and Scope

The UOp (Unified Operation) Graph System is the central intermediate representation (IR) in tinygrad, encompassing all computations—from high-level tensor operations to low-level device instructions—modeled as an immutable, deduplicated directed acyclic graph (DAG) [tinygrad/uop/ops.py:1-120](). This design enables flexible, architecture-neutral optimizations and transformations using a declarative graph rewrite framework.

This page provides a high-level overview of the UOp graph IR, the pattern matching infrastructure for graph transformations, and symbolic simplification techniques used during optimization and lowering phases.

For detailed technical specifics and concrete examples, refer to the child pages:
- [UOp Types and Construction](#3.1) — covers UOp categories like ALU, LOAD/STORE, REDUCE, RANGE, WMMA, CALL, PROGRAM; graph building; deduplication with `UOpMetaClass`; the pattern language `UPat`; spec verification; and Z3 bounds validation.
- [Pattern Matching and Graph Rewrites](#3.2) — details the `PatternMatcher` system, `graph_rewrite` engine, symbolic simplification rules, and compiled pattern (`UPat`) usage.
- [Visualization and Debugging](#3.3) — documents visual graph inspection interfaces, profiling timelines, UOp rewrite tracing, CFG views, and hardware profiling integration.

Sources: [tinygrad/uop/ops.py:1-120]()

---

## UOp Core Architecture

At the heart of the system lies the `UOp` class, each instance representing a single immutable node in the computation graph. A `UOp` stores:
- `op`: an operation code defined by the `Ops` enum, indicating the operator or instruction.
- `dtype`: the data type of the operation's output.
- `src`: a tuple of source `UOp` dependencies (inputs).
- `arg`: an opaque auxiliary argument holding metadata or parameters, often of type `ParamArg`.

This structure ensures structural deduplication and efficient reuse of shared sub-expressions [tinygrad/uop/ops.py:23-46](), [tinygrad/uop/__init__.py:13-102]().

### Mapping Natural Language Concepts to Code Entities (UOp Nodes)

Diagram: UOp Core Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Operation["Mathematical Operation or Control Flow"]
        DataType["Output Data Type"]
        Operands["Input Operands & Dependencies"]
        Metadata["Auxiliary Node Metadata"]
    end

    subgraph "Code_Entity_Space"
        UOpClass["UOp"]
        OpsEnum["Ops"]
        DTypeClass["DType"]
        ParamArgClass["ParamArg"]
    end

    Operation -.-> OpsEnum
    DataType -.-> DTypeClass
    Operands -.-> UOpClass
    Metadata -.-> ParamArgClass

    UOpClass -->|"op"| OpsEnum
    UOpClass -->|"dtype"| DTypeClass
    UOpClass -->|"src"| UOpClass
    UOpClass -->|"arg"| ParamArgClass
```
Sources: [tinygrad/uop/ops.py:23-46](), [tinygrad/uop/__init__.py:13-102]()

---

## Pattern Matching and Graph Rewrites

Tinygrad uses a declarative and extensible pattern matching system for automated graph transformation and optimization. This infrastructure is implemented primarily with `PatternMatcher` and `UPat` classes, residing in `tinygrad/uop/ops.py` and `tinygrad/uop/upat.py`.

- **Patterns (`UPat`)** describe graph subtrees or node structures to match.
- **PatternMatcher** holds pairs of such patterns with replacement or transformation functions.
- The **`graph_rewrite`** engine traverses UOp graphs, repeatedly applying these patterns until no further rewrites are possible, enabling powerful optimization pipelines [tinygrad/uop/ops.py:5-6]().

### Mapping Natural Language Patterns to Code Entities

Diagram: Pattern Matching Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StructuralPattern["Graph Subtree Pattern"]
        RewriteAction["Transformation Function"]
        RewriteEngine["Iterative Rewriting Engine"]
    end

    subgraph "Code_Entity_Space"
        UPatClass["UPat"]
        PatternMatcherClass["PatternMatcher"]
        GraphRewriteFunc["graph_rewrite"]
    end

    StructuralPattern -.-> UPatClass
    RewriteAction -.-> PatternMatcherClass
    RewriteEngine -.-> GraphRewriteFunc

    PatternMatcherClass -->|"uses"| UPatClass
    GraphRewriteFunc -->|"applies"| PatternMatcherClass
```
Sources: [tinygrad/uop/ops.py:5-6]()

For detailed semantics of patterns, rule compilation, and examples of graph rewrites, see [Pattern Matching and Graph Rewrites](#3.2).

---

## Symbolic Simplification and Verification

Before lower-level compilation, tinygrad performs symbolic simplifications and formal verification passes to ensure correctness and optimize the graph.

- **Type Verification:** The function `type_verify` traverses UOps to confirm opcode, operand, dtype consistency according to the specification in `tinygrad/uop/spec.py` [tinygrad/uop/spec.py:10-38]().
- **Index Bounds Checking:** The `validate_index` function uses deterministic bounds (`vmin`, `vmax`) and, optionally, SMT solving via the Z3 theorem prover (`validate_index_with_z3`) to prevent out-of-bounds memory access at runtime [tinygrad/uop/spec.py:12-28]().
- **Symbolic Evaluation:** The helper `sym_infer` evaluates symbolic variables and expressions to concrete integers during JIT compilation and scheduling [tinygrad/uop/ops.py:94]().

These safeguards ensure generated device code is safe and efficient.

For construction rules, metadata semantics, and detailed validation logic, see [UOp Types and Construction](#3.1).

Sources: [tinygrad/uop/spec.py:10-38](), [tinygrad/uop/ops.py:94]()

---

## Visualization and Debugging

To facilitate development and troubleshooting of UOp graphs, tinygrad includes comprehensive visualization and debugging tools:

- **VIZ Server:** An interactive web-based viewer rendering graph structure and kernel timeline profiles [tinygrad/helpers.py:12]().
- **Rewrite Tracing:** Detailed logging of pattern matching statistics and applied rewrites with match tracking flags enables diagnosis of optimization passes.
- **Control Flow and Profiling Views:** Inspection of generated assembly control flow graphs (CFGs) and integration with AMD SQTT and NVIDIA PMA hardware profilers supports low-level performance analysis.

These facilities are critical for verifying graph correctness and tuning backends.

For full coverage of visual debugging and profiling workflows, see [Visualization and Debugging](#3.3).

Sources: [tinygrad/helpers.py:12]()

---

# Summary

The UOp Graph System is a flexible, unified IR in tinygrad embodying computations as immutable, deduplicated DAGs. With a robust pattern matching engine and symbolic simplification framework, it safely transforms high-level tensor operations into efficient, device-specific programs.

For a comprehensive technical view and implementation details, consult the related child pages:  
- [UOp Types and Construction](#3.1)  
- [Pattern Matching and Graph Rewrites](#3.2)  
- [Visualization and Debugging](#3.3)

Sources:  
[tinygrad/uop/ops.py:1-120](), [tinygrad/uop/__init__.py:13-102](), [tinygrad/uop/spec.py:10-38](), [tinygrad/helpers.py:12]()

---


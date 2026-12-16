<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page SLP Vectorization · fetched 2026-11-17 -->

# SLP Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/rs6000/rs6000.h](gcc/config/rs6000/rs6000.h)
- [gcc/optabs-tree.cc](gcc/optabs-tree.cc)
- [gcc/optabs-tree.h](gcc/optabs-tree.h)
- [gcc/testsuite/g++.dg/torture/pr127049.C](gcc/testsuite/g++.dg/torture/pr127049.C)
- [gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c](gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127245.c](gcc/testsuite/gcc.dg/vect/vect-pr127245.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127407.c](gcc/testsuite/gcc.dg/vect/vect-pr127407.c)
- [gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c](gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c)
- [gcc/testsuite/gcc.target/aarch64/noeffect2.c](gcc/testsuite/gcc.target/aarch64/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c)
- [gcc/testsuite/gcc.target/aarch64/sve/peeled4.c](gcc/testsuite/gcc.target/aarch64/sve/peeled4.c)
- [gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c](gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c)
- [gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c](gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c)
- [gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c](gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c)
- [gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c](gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c)
- [gcc/testsuite/gcc.target/i386/pr126788.c](gcc/testsuite/gcc.target/i386/pr126788.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c](gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c](gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c](gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c)
- [gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c](gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c)
- [gcc/tree-vect-data-refs.cc](gcc/tree-vect-data-refs.cc)
- [gcc/tree-vect-loop-manip.cc](gcc/tree-vect-loop-manip.cc)
- [gcc/tree-vect-loop.cc](gcc/tree-vect-loop.cc)
- [gcc/tree-vect-patterns.cc](gcc/tree-vect-patterns.cc)
- [gcc/tree-vect-slp.cc](gcc/tree-vect-slp.cc)
- [gcc/tree-vect-stmts.cc](gcc/tree-vect-stmts.cc)
- [gcc/tree-vectorizer.cc](gcc/tree-vectorizer.cc)
- [gcc/tree-vectorizer.h](gcc/tree-vectorizer.h)

</details>



## Purpose and Scope

This document describes the SLP (Superword-Level Parallelism) vectorization system in GCC, which identifies and vectorizes groups of isomorphic scalar statements within basic blocks. SLP vectorization operates on straight-line code, detecting parallel operations that can be packed into vector instructions. This differs from loop vectorization (see [4.2.1 Loop Vectorization]()) which vectorizes iterations of loops, and works in conjunction with the vectorization cost model (see [4.2.3 Pattern Recognition and Cost Model]()).

SLP vectorization can be used both within loops (loop-aware SLP) and in basic blocks outside of loops (BB vectorization). The system builds SLP trees representing groups of statements, performs pattern matching to identify vectorizable idioms, validates the operations against target capabilities, and transforms the code to use vector operations.

---

## SLP Architecture Overview

The SLP vectorization system consists of several interconnected components that analyze, validate, and transform scalar code into vectorized equivalents.

**SLP Vectorization Pipeline**

```mermaid
graph TB
    INPUT["Scalar Statements in Basic Block"]
    BUILD["vect_build_slp_instance"]
    ANALYZE["vect_analyze_slp_instance"]
    COST["Cost Analysis"]
    TRANSFORM["vect_transform_slp_perm_load"]
    OUTPUT["Vector Instructions"]
    
    INPUT --> BUILD
    BUILD --> ANALYZE
    ANALYZE --> COST
    COST --> TRANSFORM
    TRANSFORM --> OUTPUT
    
    BUILD -.creates.-> SLPTREE["slp_tree nodes"]
    ANALYZE -.validates.-> SLPTREE
```

Sources: [gcc/tree-vect-slp.cc:1-236](), [gcc/tree-vectorizer.h:1-223]()

---

## SLP Tree Data Structures

The core data structure for SLP vectorization is the SLP tree (`slp_tree`, defined as `_slp_tree`), which represents groups of isomorphic statements that can be vectorized together.

**SLP Tree Node Structure**

```mermaid
graph TB
    subgraph "slp_tree"
        STMTS["SLP_TREE_SCALAR_STMTS"]
        OPS["SLP_TREE_SCALAR_OPS"]
        CHILDREN["SLP_TREE_CHILDREN"]
        REP["SLP_TREE_REPRESENTATIVE"]
        VECTYPE["SLP_TREE_VECTYPE"]
        DEFTYPE["SLP_TREE_DEF_TYPE"]
        VECDEFS["SLP_TREE_VEC_DEFS"]
    end
    
    ROOT --> STMTS
    ROOT --> CHILDREN
    CHILDREN --> STMTS
```

Sources: [gcc/tree-vectorizer.h:1-223](), [gcc/tree-vect-slp.cc:106-138]()

**Key SLP Tree Operations and Memory Management**

- `vect_slp_init()` and `vect_slp_fini()` manage the `object_allocator<_slp_tree>` pool for SLP nodes [gcc/tree-vect-slp.cc:77-89]().
- `_slp_tree::operator new` and `_slp_tree::operator delete` allocate and free nodes from the allocator pool [gcc/tree-vect-slp.cc:91-103]().
- `vect_free_slp_tree()` recursively frees memory allocated for an SLP tree based on reference counts (`SLP_TREE_REF_COUNT`) [gcc/tree-vect-slp.cc:178-193]().
- `_slp_tree::push_vec_def()` pushes single SSA definitions into the vector of vector definitions [gcc/tree-vect-slp.cc:165-175]().

Sources: [gcc/tree-vect-slp.cc:77-193]()

---

## Vectorizer Drivers and Integration

The vectorizer supports three distinct compilation entry points orchestrated from `tree-vectorizer.cc`:
1. **Loop vectorizer**: Handles inter-iteration parallelism.
2. **Loop-aware SLP**: Handles intra-iteration parallelism invoked by the loop vectorizer.
3. **BB vectorization**: Handles basic block vectorization out of loops.

```mermaid
graph TB
    TV["tree-vectorizer.cc drivers"] --> LLOOP["Loop Vectorizer"]
    TV --> LASLP["Loop-Aware SLP"]
    TV --> BBV["BB Vectorization (SLP)"]
    
    LLOOP --> LLOOPCC["tree-vect-loop.cc"]
    LASLP --> SLPCC["tree-vect-slp.cc"]
    BBV --> SLPCC
    
    SLPCC --> STMTS["tree-vect-stmts.cc"]
    SLPCC --> DREFS["tree-vect-data-refs.cc"]
    SLPCC --> PATTERNS["tree-vect-patterns.cc"]
```

Sources: [gcc/tree-vectorizer.cc:21-55]()

---

## Cost Model and Target Integration

SLP vectorization integrates with target cost models via `record_stmt_cost()`, which records statement costs categorized by operation kind (`vect_cost_for_stmt`), location (`vect_cost_model_location`), and associated vector types [gcc/tree-vect-stmts.cc:88-143](). Target-specific capabilities and optabs are queried using tree-based optab query functions such as `optab_for_tree_code()` [gcc/optabs-tree.cc:38-41]().

Sources: [gcc/tree-vect-stmts.cc:88-143](), [gcc/optabs-tree.cc:38-41]()

---

## Key Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `vect_slp_init` | [gcc/tree-vect-slp.cc:77-80]() | Initialize SLP node memory pool. |
| `vect_free_slp_tree` | [gcc/tree-vect-slp.cc:178-193]() | Recursively free the memory allocated for an SLP tree. |
| `vect_create_new_slp_node` | [gcc/tree-vect-slp.cc:225-235]() | Create a new SLP node. |
| `record_stmt_cost` | [gcc/tree-vect-stmts.cc:88-143]() | Record statement cost for profitability analysis. |
| `optab_for_tree_code` | [gcc/optabs-tree.cc:38-41]() | Return target optab for a given tree code and type. |

Sources: [gcc/tree-vect-slp.cc](), [gcc/tree-vect-stmts.cc](), [gcc/optabs-tree.cc]()

---


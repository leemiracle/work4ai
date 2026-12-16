<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Pattern Recognition and Cost Model · fetched 2026-11-17 -->

# Pattern Recognition and Cost Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/rs6000/rs6000.h](gcc/config/rs6000/rs6000.h)
- [gcc/match-sat-alu.pd](gcc/match-sat-alu.pd)
- [gcc/optabs-tree.cc](gcc/optabs-tree.cc)
- [gcc/optabs-tree.h](gcc/optabs-tree.h)
- [gcc/testsuite/g++.dg/torture/pr127049.C](gcc/testsuite/g++.dg/torture/pr127049.C)
- [gcc/testsuite/gcc.dg/pr127544-1.c](gcc/testsuite/gcc.dg/pr127544-1.c)
- [gcc/testsuite/gcc.dg/sat-trunc-signed-cmp-2.c](gcc/testsuite/gcc.dg/sat-trunc-signed-cmp-2.c)
- [gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c](gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127245.c](gcc/testsuite/gcc.dg/vect/vect-pr127245.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127407.c](gcc/testsuite/gcc.dg/vect/vect-pr127407.c)
- [gcc/testsuite/gcc.dg/vect/vect-sat-trunc-clamp-2.c](gcc/testsuite/gcc.dg/vect/vect-sat-trunc-clamp-2.c)
- [gcc/testsuite/gcc.dg/vect/vect-sat-trunc-complement-1.c](gcc/testsuite/gcc.dg/vect/vect-sat-trunc-complement-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c](gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c)
- [gcc/testsuite/gcc.dg/widening-mul-conv-1.c](gcc/testsuite/gcc.dg/widening-mul-conv-1.c)
- [gcc/testsuite/gcc.target/aarch64/add-overflow-canonical-1.c](gcc/testsuite/gcc.target/aarch64/add-overflow-canonical-1.c)
- [gcc/testsuite/gcc.target/aarch64/noeffect2.c](gcc/testsuite/gcc.target/aarch64/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sat_s_clamp-1.c](gcc/testsuite/gcc.target/aarch64/sat_s_clamp-1.c)
- [gcc/testsuite/gcc.target/aarch64/sat_s_clamp-2.c](gcc/testsuite/gcc.target/aarch64/sat_s_clamp-2.c)
- [gcc/testsuite/gcc.target/aarch64/sat_u_add_widen_lt-1.c](gcc/testsuite/gcc.target/aarch64/sat_u_add_widen_lt-1.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c)
- [gcc/testsuite/gcc.target/aarch64/sve/peeled4.c](gcc/testsuite/gcc.target/aarch64/sve/peeled4.c)
- [gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c](gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c)
- [gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c](gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c)
- [gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c](gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-negative-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-negative-1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-complement-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-complement-1.c)
- [gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c](gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c)
- [gcc/testsuite/gcc.target/arm/pr127042.c](gcc/testsuite/gcc.target/arm/pr127042.c)
- [gcc/testsuite/gcc.target/avr/mmcu/pr127042.c](gcc/testsuite/gcc.target/avr/mmcu/pr127042.c)
- [gcc/testsuite/gcc.target/i386/pr126788.c](gcc/testsuite/gcc.target/i386/pr126788.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c](gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c](gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c](gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c)
- [gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c](gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c)
- [gcc/tree-ssa-math-opts.cc](gcc/tree-ssa-math-opts.cc)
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

This page describes the **pattern recognition** and **cost model** subsystems within GCC's vectorization infrastructure (`gcc/tree-vect-patterns.cc`, `gcc/tree-vect-stmts.cc`, and `gcc/tree-vectorizer.cc`). Pattern recognition detects complex scalar idioms and replaces them with efficient vector operations, while the cost model estimates execution overhead and compares vectorized versus scalar profitability.

For information on the overall loop vectorization pipeline, see [Loop Vectorization](#4.2.1). For SLP vectorization, see [SLP Vectorization](#4.2.2).

---

## Overview

Pattern recognition and cost modeling operate sequentially during vectorization analysis:

Title: Pattern and Cost Data Flow
```mermaid
graph TB
    SCALAR["Scalar Statement Analysis"]
    PATTERN["Pattern Recognition vect_pattern_recog"]
    COST["Cost Model record_stmt_cost"]
    DECISION["Profitability Decision"]
    
    SCALAR --> PATTERN
    PATTERN --> |"Transformed Statements"| COST
    SCALAR --> |"Original Statements"| COST
    COST --> DECISION
    
    DECISION --> |"Profitable"| VECTORIZE["Generate Vector Code"]
    DECISION --> |"Not Profitable"| SCALAR_CODE["Keep Scalar Code"]
```
Sources: [gcc/tree-vect-patterns.cc:1-60](), [gcc/tree-vect-stmts.cc:90-110]()

---

## Pattern Recognition Architecture

### Pattern Detection Pipeline

Title: Pattern Recognition Pipeline Logic
```mermaid
graph TB
    subgraph "Pattern Recognition Entry"
        ENTRY["vect_pattern_recog"]
        STMT_ITER["Iterate Over Statements"]
    end
    
    subgraph "Pattern Matchers"
        WIDEN["vect_recog_widen_pattern"]
        DOT["vect_recog_dot_prod_pattern"]
        SAD["vect_recog_sad_pattern"]
        MULHS["vect_recog_mulhs_pattern"]
        AVG["vect_recog_average_pattern"]
    end
    
    subgraph "Pattern Application"
        VALIDATE["Target Support Check"]
        TRANSFORM["vect_set_pattern_stmt"]
        APPEND["append_pattern_def_seq"]
    end
    
    ENTRY --> STMT_ITER
    STMT_ITER --> WIDEN
    STMT_ITER --> DOT
    STMT_ITER --> SAD
    STMT_ITER --> MULHS
    STMT_ITER --> AVG
    
    WIDEN --> VALIDATE
    DOT --> VALIDATE
    SAD --> VALIDATE
    MULHS --> VALIDATE
    AVG --> VALIDATE
    
    VALIDATE --> |"Supported"| TRANSFORM
    TRANSFORM --> APPEND
```
Sources: [gcc/tree-vect-patterns.cc:106-182]()

### Pattern Data Structures

| Structure | Purpose | Key Fields / Role |
|-----------|---------|-------------------|
| `stmt_vec_info` | Statement metadata | `pattern_stmt_p`, `STMT_VINFO_RELATED_STMT`, `mask_precision` [gcc/tree-vect-patterns.cc:121-155]() |
| `vec_info` | Global vectorization state | Tracks statement mappings and vector context [gcc/tree-vectorizer.h:24-35]() |

Sources: [gcc/tree-vect-patterns.cc:121-155](), [gcc/tree-vectorizer.h:24-35]()

### Key Pattern Recognition Functions

Title: Pattern Recognition Utility Flow
```mermaid
graph LR
    subgraph "Helper Functions"
        GET_RANGE["vect_get_range_info"]
        INIT["vect_init_pattern_stmt"]
    end
    
    subgraph "Pattern Utilities"
        SET["vect_set_pattern_stmt"]
        APPEND["append_pattern_def_seq"]
    end
    
    GET_RANGE --> INIT
    INIT --> SET
    SET --> APPEND
```
Sources: [gcc/tree-vect-patterns.cc:68-104](), [gcc/tree-vect-patterns.cc:121-193]()

---

## Cost Model Architecture

### Cost Recording Infrastructure

The cost model accumulates vector and scalar cost entries using `record_stmt_cost` [gcc/tree-vect-stmts.cc:90-143]() before invoking target hooks (`builtin_vectorization_cost`).

Title: Cost Recording and Target Hook Interaction
```mermaid
graph TB
    subgraph "Cost Recording"
        ANALYZE["Statement Analysis"]
        RECORD["record_stmt_cost"]
        VECTOR["stmt_vector_for_cost"]
    end
    
    subgraph "Cost Entry Entity"
        ENTRY["stmt_info_for_cost"]
        COUNT["count: int"]
        KIND["kind: vect_cost_for_stmt"]
        WHERE["where: vect_cost_model_location"]
        VECTYPE["vectype: tree"]
    end
    
    subgraph "Target Backend"
        HOOK["builtin_vectorization_cost"]
    end
    
    ANALYZE --> RECORD
    RECORD --> VECTOR
    VECTOR --> ENTRY
    ENTRY --> COUNT
    ENTRY --> KIND
    ENTRY --> WHERE
    ENTRY --> VECTYPE
    
    RECORD --> HOOK
```
Sources: [gcc/tree-vect-stmts.cc:90-143](), [gcc/tree-vectorizer.h:121-131]()

### Cost Categories

The `vect_cost_for_stmt` enumeration classifies operations for target cost estimation:
- `scalar_stmt`: Baseline scalar computation cost.
- `vector_stmt`: Vectorized instruction cost.
- `vector_load` / `vector_store`: Memory accesses.
- `vec_to_scalar` / `scalar_to_vec`: Conversions and broadcasts.
- `vec_perm`: Shuffle and permutation operations.

Sources: [gcc/tree-vectorizer.cc:103-194]()

### Profitability Analysis

Title: Profitability Decision Logic
```mermaid
graph TB
    subgraph "Cost Accumulation"
        BODY["Body Cost"]
        PROLOGUE["Prologue Cost"]
        EPILOGUE["Epilogue Cost"]
    end
    
    subgraph "Threshold Calculation"
        ESTIMATE["vect_estimate_min_profitable_iters"]
        MIN_ITERS["Minimum Profitable Iterations"]
    end
    
    BODY --> ESTIMATE
    PROLOGUE --> ESTIMATE
    EPILOGUE --> ESTIMATE
    
    ESTIMATE --> MIN_ITERS
```
Sources: [gcc/tree-vect-loop.cc:162-163]()

---

## Pattern Recognition Details

### Widening Pattern Example

Widening patterns capture sequences where input types are promoted to wider representations for accumulation or multiplication.

**Implementation flow:**
1. `vect_init_pattern_stmt` associates the new pattern statement with the original statement info [gcc/tree-vect-patterns.cc:121-155]().
2. `append_pattern_def_seq` inserts helper definition statements into the sequence [gcc/tree-vect-patterns.cc:176-182]().

Sources: [gcc/tree-vect-patterns.cc:121-182]()

---

## SLP Pattern Recognition

Superword-Level Parallelism (SLP) manages basic block vectorization nodes via specialized allocation pools and structures implemented in `gcc/tree-vect-slp.cc`.

| Function / Class | File | Role |
|------------------|------|------|
| `vect_slp_init()` | [gcc/tree-vect-slp.cc:77-80]() | Initializes the SLP node memory allocator pool. |
| `vect_create_new_slp_node()` | [gcc/tree-vect-slp.cc:225-235]() | Allocates and initializes a new `_slp_tree` node. |
| `vect_free_slp_tree()` | [gcc/tree-vect-slp.cc:180-193]() | Recursively deallocates an SLP tree. |

Sources: [gcc/tree-vect-slp.cc:77-236]()

---

## Diagnostic and Debugging

The vectorizer dumps detailed cost and pattern information when `-fdump-tree-vect-details` is active. The function `dump_stmt_cost` formats these records [gcc/tree-vectorizer.cc:103-194]():
```
<statement> <count> times <kind> costs <cost> in <location>
```

Sources: [gcc/tree-vectorizer.cc:103-194]()

---


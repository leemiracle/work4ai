<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Loop Vectorization · fetched 2026-11-17 -->

# Loop Vectorization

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

This page describes the loop vectorization infrastructure in GCC, which transforms scalar loops into vector operations that execute multiple iterations simultaneously using SIMD instructions. Loop vectorization operates on individual loops to parallelize inter-iteration execution.

For vectorization of basic blocks (without loop structure), see [SLP Vectorization](#4.2.2). For cost modeling and profitability decisions, see [Pattern Recognition and Cost Model](#4.2.3).

Sources: [gcc/tree-vect-loop.cc:64-160](), [gcc/tree-vectorizer.cc:21-55]()

## Overview

Loop vectorization transforms scalar loops like:
```c
short a[N]; short b[N]; short c[N]; int i;
for (i=0; i<N; i++){
  a[i] = b[i] + c[i];
}
```

into vectorized equivalents that process multiple elements per iteration:
```c
typedef int __attribute__((mode(V8HI))) v8hi;
v8hi *pa = (v8hi*)a, *pb = (v8hi*)b, *pc = (v8hi*)c;
v8hi va, vb, vc;

for (i=0; i<N/8; i++){
  vb = pb[i];
  vc = pc[i];
  va = vb + vc;
  pa[i] = va;
}
```

The vectorizer operates on GIMPLE intermediate representation and consists of two main phases: **analysis** (determining if and how to vectorize) and **transformation** (generating vectorized code).

Sources: [gcc/tree-vect-loop.cc:64-160](), [gcc/tree-vect-loop.cc:70-89]()

## Loop Vectorization Pipeline

The following diagram bridges natural language concepts to concrete code entities in the vectorization pipeline.

```mermaid
graph TB
    subgraph "Entry Point Space"
        VECTORIZE_LOOPS["vectorize_loops() [tree-vect-loop.cc]"]
    end
    
    subgraph "Per-Loop Driver Space"
        TRY_VECTORIZE["try_vectorize_loop_1() [tree-vect-loop.cc]"]
        ANALYZE["vect_analyze_loop() [tree-vect-loop.cc]"]
        TRANSFORM["vect_transform_loop() [tree-vect-loop.cc]"]
    end
    
    subgraph "Analysis Subsystem Space"
        CREATE_INFO["_loop_vec_info constructor [tree-vect-loop.cc]"]
        MARK_STMTS["vect_mark_stmts_to_be_vectorized() [tree-vect-stmts.cc]"]
        ANALYZE_CYCLES["vect_analyze_scalar_cycles() [tree-vect-loop.cc]"]
        ANALYZE_DREFS["vect_analyze_data_refs() [tree-vect-data-refs.cc]"]
        CHECK_DEPS["vect_analyze_data_ref_dependences() [tree-vect-data-refs.cc]"]
        COMPUTE_VF["vect_determine_vectorization_factor() [tree-vect-loop.cc]"]
    end
    
    subgraph "Profitability & Cost Space"
        ESTIMATE["vect_estimate_min_profitable_iters() [tree-vect-loop.cc]"]
    end
    
    subgraph "Transformation & Manipulation Space"
        GEN_PROLOG["vect_do_peeling() [tree-vect-loop-manip.cc]"]
        GEN_VECTOR["vectorizable_*() [tree-vect-stmts.cc]"]
    end
    
    VECTORIZE_LOOPS --> TRY_VECTORIZE
    TRY_VECTORIZE --> ANALYZE
    
    ANALYZE --> CREATE_INFO
    CREATE_INFO --> MARK_STMTS
    MARK_STMTS --> ANALYZE_CYCLES
    ANALYZE_CYCLES --> ANALYZE_DREFS
    ANALYZE_DREFS --> CHECK_DEPS
    CHECK_DEPS --> COMPUTE_VF
    COMPUTE_VF --> ESTIMATE
    
    ESTIMATE -->|Profitable| TRANSFORM
    ESTIMATE -->|Not Profitable| ABORT[Abort Vectorization]
    
    TRANSFORM --> GEN_PROLOG
    GEN_PROLOG --> GEN_VECTOR
```

Sources: [gcc/tree-vect-loop.cc:64-160](), [gcc/tree-vectorizer.cc:21-55]()

## Analysis Phase

### Statement Marking and Relevance

The vectorizer classifies every statement within a loop using the `stmt_vec_info` structure (`class _stmt_vec_info`) to track metadata. Statements are assigned a relevance level (`vect_relevant`) to determine if they need to be transformed.

| Relevance Type (`enum vect_relevant`) | Description |
|---|---|
| `vect_unused_in_scope` | Statement not needed for vectorization. |
| `vect_used_in_scope` | Statement used within the loop body. |
| `vect_used_by_reduction` | Statement part of a reduction pattern. |
| `vect_used_only_live` | Statement defines a value used only after the loop exit. |

Sources: [gcc/tree-vectorizer.h:24-81](), [gcc/tree-vect-loop.cc:104-111]()

### Scalar Cycle Analysis

The vectorizer uses `vect_analyze_scalar_cycles` to detect cross-iteration dependencies, primarily **Induction Variables (IVs)** and **Reductions**.

```mermaid
graph TB
    subgraph "Analysis Function Space"
        ANALYZE_CYCLES["vect_analyze_scalar_cycles() [tree-vect-loop.cc]"]
        SCEV["analyze_scalar_evolution() [tree-scalar-evolution.cc]"]
        IV_CHECK["vect_is_simple_iv_evolution() [tree-vect-loop.cc]"]
        REDUC_CHECK["vect_is_simple_reduction() [tree-vect-loop.cc]"]
    end
    
    subgraph "Definition Types [tree-vectorizer.h]"
        INDUCTION["vect_induction_def"]
        REDUCTION["vect_reduction_def"]
        DOUBLE_REDUC["vect_double_reduction_def"]
    end
    
    ANALYZE_CYCLES --> SCEV
    SCEV --> IV_CHECK
    SCEV --> REDUC_CHECK
    
    IV_CHECK --> INDUCTION
    REDUC_CHECK --> REDUCTION
    REDUC_CHECK --> DOUBLE_REDUC
```

Supported induction operations (`enum vect_induction_op_type`):
- `vect_step_op_add`: Linear induction (`i = i + step`).
- `vect_step_op_mul`: Multiplicative (`i = i * constant`).
- `vect_step_op_shl`: Left shift.
- `vect_step_op_shr`: Right shift.
- `vect_step_op_neg`: Negation.

Sources: [gcc/tree-vect-loop.cc:164-193](), [gcc/tree-vectorizer.h:69-90]()

### Data Reference Analysis

Memory operations are analyzed to understand their access patterns using `vect_analyze_data_refs`. The vectorizer categorizes these using `enum vect_memory_access_type`:

*   **VMAT_CONTIGUOUS**: Simple sequential access.
*   **VMAT_CONTIGUOUS_REVERSE**: Sequential access in decreasing order.
*   **VMAT_STRIDED_SLP**: Fixed stride access used in grouped SLP.
*   **VMAT_GATHER_SCATTER_IFN**: Indirect access using internal functions (e.g., AVX-512 gather).
*   **VMAT_LOAD_STORE_LANES**: Accesses using `IFN_LOAD_LANES` or `IFN_STORE_LANES`.

Sources: [gcc/tree-vect-data-refs.cc:61-112](), [gcc/tree-vectorizer.h:176-211]()

### Dependency Analysis

Safety verification ensures that vectorization preserves program semantics. The vectorizer checks for Read-After-Write (RAW), Write-After-Read (WAR), and Write-After-Write (WAW) dependencies. If dependencies cannot be proven safe at compile time, the vectorizer inserts runtime alias checks via `vect_mark_for_runtime_alias_test`. The maximum number of runtime checks is governed by `--param vect-max-version-for-alias-checks`.

Sources: [gcc/tree-vect-data-refs.cc:115-138](), [gcc/tree-vect-data-refs.cc:157-202]()

## Vectorization Factor (VF) Determination

The **vectorization factor (VF)** determines how many scalar iterations are executed per vector iteration. It is stored in `LOOP_VINFO_VECT_FACTOR`.

1.  **Type Size**: The VF is influenced by the smallest scalar type in the loop.
2.  **Target Capabilities**: Hardware register width via `TARGET_VECTORIZE_UNITS_PER_SIMD_WORD`.
3.  **Statement Compatibility**: All relevant statements must support the chosen VF.

Sources: [gcc/tree-vect-loop.cc:143-157](), [gcc/tree-vectorizer.h:51-58]()

## Cost Model

The cost model decides whether vectorization is profitable by estimating costs for the prologue, body, and epilogue.

```mermaid
graph TB
    subgraph "Cost Function Space"
        RECORD["record_stmt_cost() [tree-vect-stmts.cc]"]
        BUILTIN_COST["builtin_vectorization_cost()"]
        DUMP_COST["dump_stmt_cost() [tree-vectorizer.cc]"]
    end
    
    subgraph "Data Structure Space"
        SI["struct stmt_info_for_cost [tree-vectorizer.h]"]
        COST_VEC["stmt_vector_for_cost"]
    end
    
    subgraph "Cost Location Space"
        PROLOGUE["vect_prologue"]
        BODY["vect_body"]
        EPILOGUE["vect_epilogue"]
    end
    
    RECORD --> SI
    SI --> COST_VEC
    RECORD --> BUILTIN_COST
    RECORD --> PROLOGUE
    RECORD --> BODY
    DUMP_COST --> COST_VEC
```

The function `vect_estimate_min_profitable_iters` calculates the threshold iteration count where vectorization becomes beneficial.

Sources: [gcc/tree-vect-stmts.cc:87-122](), [gcc/tree-vectorizer.h:121-131](), [gcc/tree-vectorizer.cc:102-194]()

## Loop Transformation

Transformation generates the actual SIMD instructions and handles loop structure adjustments.

### Transformation Steps

1.  **Prologue generation** (`vect_do_peeling`): Handles alignment and partial first iterations.
2.  **Vector loop body generation**: Replaces scalar statements with vector equivalents.
3.  **Epilogue generation**: Handles remaining iterations (`N % VF != 0`).

### Code Generation Logic

Transformation logic for specific statement types is delegated to `vectorizable_*` functions in `tree-vect-stmts.cc`:

| Function / Entity | Responsibility |
|---|---|
| `vectorizable_load` | Vector memory reads and alignment handling. |
| `vectorizable_store` | Vector memory writes. |
| `vectorizable_operation` | Arithmetic and logical operations. |
| `vectorizable_reduction` | Cross-iteration accumulation logic. |
| `vectorizable_induction` | Vectorized IV updates. |
| `vectorizable_condition` | Vectorized `IF` statements and masks. |

Sources: [gcc/tree-vect-stmts.cc:1-61](), [gcc/tree-vect-loop-manip.cc:59-64]()

## Partial Vectorization and Masking

GCC supports architectures like Arm SVE and RISC-V V that use **masks** or **lengths** to handle loops where the trip count is not a multiple of the VF.

*   **Masking**: Uses a bitmask (predicate) to enable/disable specific vector lanes.
*   **Length-based**: Uses a hardware register to set the active vector length for the current iteration.

Key Internal Functions (IFNs) handled via optabs and data reference helpers:
*   `IFN_MASK_LOAD` / `IFN_MASK_STORE`
*   `IFN_MASK_LEN_LOAD` / `IFN_MASK_LEN_STORE`

Sources: [gcc/tree-vect-data-refs.cc:67-112](), [gcc/tree-vectorizer.h:93-113]()

## Pattern Recognition

The vectorizer can recognize complex scalar idioms and replace them with optimized vector operations (e.g., `DOT_PROD_EXPR`, `WIDEN_SUM_EXPR`) via `tree-vect-patterns.cc`.

*   `vect_pattern_detected`: Logs when a pattern is identified.
*   `vect_init_pattern_stmt`: Associates a new pattern statement with the original scalar instruction.
*   `append_pattern_def_seq`: Adds supporting statements required for the pattern.

Sources: [gcc/tree-vect-patterns.cc:109-182](), [gcc/optabs-tree.cc:38-165]()

---


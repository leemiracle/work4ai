<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Loop Optimizations · fetched 2026-11-17 -->

# Loop Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/cfghooks.cc](gcc/cfghooks.cc)
- [gcc/cfghooks.h](gcc/cfghooks.h)
- [gcc/cfgloopmanip.cc](gcc/cfgloopmanip.cc)
- [gcc/cfgloopmanip.h](gcc/cfgloopmanip.h)
- [gcc/cfgrtl.cc](gcc/cfgrtl.cc)
- [gcc/cgraphbuild.cc](gcc/cgraphbuild.cc)
- [gcc/gimple-loop-versioning.cc](gcc/gimple-loop-versioning.cc)
- [gcc/gimplify.h](gcc/gimplify.h)
- [gcc/hierarchical_discriminator.cc](gcc/hierarchical_discriminator.cc)
- [gcc/testsuite/g++.dg/gomp/pr124700.C](gcc/testsuite/g++.dg/gomp/pr124700.C)
- [gcc/testsuite/g++.dg/pr126150.C](gcc/testsuite/g++.dg/pr126150.C)
- [gcc/testsuite/g++.dg/torture/pr126815-1.C](gcc/testsuite/g++.dg/torture/pr126815-1.C)
- [gcc/testsuite/g++.dg/tree-ssa/noncall-store-1.C](gcc/testsuite/g++.dg/tree-ssa/noncall-store-1.C)
- [gcc/testsuite/gcc.c-torture/compile/pr116600.c](gcc/testsuite/gcc.c-torture/compile/pr116600.c)
- [gcc/testsuite/gcc.c-torture/compile/pr123386.c](gcc/testsuite/gcc.c-torture/compile/pr123386.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-ch.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-ch.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-loop-version.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-loop-version.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-rtl-unroll.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-rtl-unroll.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-tracer.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-tracer.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-unroll-jam.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-unroll-jam.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-unroll.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-unroll.c)
- [gcc/testsuite/gcc.dg/hierarchical-discriminator-vect-version.c](gcc/testsuite/gcc.dg/hierarchical-discriminator-vect-version.c)
- [gcc/testsuite/gcc.dg/licm-self-write-partial-alias.c](gcc/testsuite/gcc.dg/licm-self-write-partial-alias.c)
- [gcc/testsuite/gcc.dg/pr125375.c](gcc/testsuite/gcc.dg/pr125375.c)
- [gcc/testsuite/gcc.dg/pr126329.c](gcc/testsuite/gcc.dg/pr126329.c)
- [gcc/testsuite/gcc.dg/torture/pr123061.c](gcc/testsuite/gcc.dg/torture/pr123061.c)
- [gcc/testsuite/gcc.dg/torture/pr123636.c](gcc/testsuite/gcc.dg/torture/pr123636.c)
- [gcc/testsuite/gcc.dg/torture/pr124692.c](gcc/testsuite/gcc.dg/torture/pr124692.c)
- [gcc/testsuite/gcc.dg/torture/pr125156.c](gcc/testsuite/gcc.dg/torture/pr125156.c)
- [gcc/testsuite/gcc.dg/torture/pr125250.c](gcc/testsuite/gcc.dg/torture/pr125250.c)
- [gcc/testsuite/gcc.dg/torture/pr125396-1.c](gcc/testsuite/gcc.dg/torture/pr125396-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-1.c](gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-2.c](gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-vect-1.c](gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-vect-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/loop-im-shift-1.c](gcc/testsuite/gcc.dg/tree-ssa/loop-im-shift-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-1.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-2.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-3.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-5.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-5.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr123966.c](gcc/testsuite/gcc.dg/tree-ssa/pr123966.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-1.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-3.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-4.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-4.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-ifcombine-7a.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-ifcombine-7a.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-lim-26.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-lim-26.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vla-1.c](gcc/testsuite/gcc.dg/tree-ssa/vla-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-licm-hoist-1.c](gcc/testsuite/gcc.dg/vect/vect-licm-hoist-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-licm-hoist-2.c](gcc/testsuite/gcc.dg/vect/vect-licm-hoist-2.c)
- [gcc/testsuite/gcc.dg/vect/vect-uncounted_7.c](gcc/testsuite/gcc.dg/vect/vect-uncounted_7.c)
- [gcc/testsuite/gcc.target/aarch64/scc-diamond-2.c](gcc/testsuite/gcc.target/aarch64/scc-diamond-2.c)
- [gcc/tracer.cc](gcc/tracer.cc)
- [gcc/tree-cfg.cc](gcc/tree-cfg.cc)
- [gcc/tree-cfg.h](gcc/tree-cfg.h)
- [gcc/tree-cfgcleanup.cc](gcc/tree-cfgcleanup.cc)
- [gcc/tree-ssa-dce.cc](gcc/tree-ssa-dce.cc)
- [gcc/tree-ssa-dce.h](gcc/tree-ssa-dce.h)
- [gcc/tree-ssa-loop-im.cc](gcc/tree-ssa-loop-im.cc)
- [gcc/tree-ssa-loop-ivcanon.cc](gcc/tree-ssa-loop-ivcanon.cc)
- [gcc/tree-ssa-phiopt.cc](gcc/tree-ssa-phiopt.cc)

</details>



## Purpose and Scope

This page documents GCC's loop optimization infrastructure within the middle-end SSA optimization suite (section 4.1.3). It covers scalar evolution analysis (SCEV), loop invariant motion (LIM) implemented in [gcc/tree-ssa-loop-im.cc:1-100](), loop unswitching, loop versioning implemented in [gcc/gimple-loop-versioning.cc:1-148](), and induction variable canonicalization and peeling implemented in [gcc/tree-ssa-loop-ivcanon.cc:1-130](). These optimizations operate on GIMPLE in SSA form to reduce redundant computations, simplify loop bounds, and enable advanced backend code generation.

For related vectorization transformations, see [Vectorization System](4.2). For scalar propagation passes, see [Forward Propagation and Constant Propagation](4.1.1).

---

## Overview of Loop Optimization Infrastructure

GCC manages loops through a dedicated Control Flow Graph (CFG) loop structure where basic blocks are associated with loop nodes (`class loop`) via `cfgloop.h`. The optimization pipeline processes loops iteratively, starting with scalar evolution analysis and progressing through invariant motion, versioning, canonicalization, and unrolling.

### Loop Optimization Architecture to Code Entity Mapping

The following diagram maps high-level loop optimization phases to their respective implementation source files and core data structures.

```mermaid
graph TB
    subgraph "Analysis Infrastructure"
        CFG["CFG Loop Structure<br/>cfgloop.h"]
        SCEV["Scalar Evolution<br/>tree-scalar-evolution.cc"]
        NITER["Number of Iterations<br/>tree-ssa-loop-niter.cc"]
    end
    
    subgraph "Optimization Passes"
        LIM["Loop Invariant Motion<br/>tree-ssa-loop-im.cc"]
        LVER["Loop Versioning<br/>gimple-loop-versioning.cc"]
        IVCAN["IV Canonicalization<br/>tree-ssa-loop-ivcanon.cc"]
    end
    
    CFG --> SCEV
    CFG --> NITER
    SCEV --> LIM
    NITER --> LVER
    NITER --> IVCAN
    
    subgraph "Core Data Structures"
        DS1["struct lim_aux_data<br/>tree-ssa-loop-im.cc:77"]
        DS2["class address_info<br/>gimple-loop-versioning.cc:179"]
        DS3["struct loop_size<br/>tree-ssa-loop-ivcanon.cc:132"]
    end

    LIM -.-> DS1
    LVER -.-> DS2
    IVCAN -.-> DS3
```
**Sources:** [gcc/tree-ssa-loop-im.cc:75-100](), [gcc/gimple-loop-versioning.cc:179-201](), [gcc/tree-ssa-loop-ivcanon.cc:132-165]()

---

## Scalar Evolution Analysis (SCEV) and Number of Iterations

Scalar evolution analysis tracks how scalar variables evolve across loop iterations, producing "chains of recurrences" (chrecs).

### Chain of Recurrences and Bounds

*   **Chrecs Representation**: Scalar evolutions are represented as `{base, +, step}_loop`, indicating that in each iteration of the specified loop, the value increases by `step` starting from `base`.
*   **Number of Iterations (`niter`)**: Analyzed in `tree-ssa-loop-niter.cc`, the compiler determines exact or upper bounds on loop execution counts by examining affine exit tests and utilizing range information (`gimple-range`).
*   **Canonical Induction Variables**: Pass infrastructure inserts canonical induction variables with step `-1` tested against `0` to assist subsequent RTL-level and GIMPLE-level analyses [gcc/tree-ssa-loop-ivcanon.cc:20-36]().

**Sources:** [gcc/tree-ssa-loop-ivcanon.cc:20-36]()

---

## Loop Invariant Motion (LIM)

Loop Invariant Motion (`tree-ssa-loop-im.cc`) identifies computations inside loops whose results remain constant across all iterations and hoists them out of the loop into its pre-header.

### Implementation and Auxiliary Data

Each statement analyzed by LIM is annotated with auxiliary data tracking its invariant properties and dependencies [gcc/tree-ssa-loop-im.cc:75-100]():

```mermaid
graph TD
    subgraph "LIM Data Structures"
        LAD["struct lim_aux_data<br/>tree-ssa-loop-im.cc:77"]
        MAX["max_loop: Outermost invariant loop"]
        TGT["tgt_loop: Loop to hoist out of"]
        ALWAYS["always_executed_in: Execution safety scope"]
        COST["cost: Computation cost"]
        DEPS["depends: Vector of dependent stmts"]
    end
    
    subgraph "Memory Reference Tracking"
        MEM["class im_mem_ref<br/>tree-ssa-loop-im.cc:117"]
        STORE["stored: Bitmap of storing loops"]
        LOAD["loaded: Bitmap of loading loops"]
        LOCS["accesses_in_loop: Memory locations"]
    end

    LAD --> MAX
    LAD --> TGT
    LAD --> ALWAYS
    LAD --> COST
    LAD --> DEPS
    
    MEM --> STORE
    MEM --> LOAD
    MEM --> LOCS
```
**Sources:** [gcc/tree-ssa-loop-im.cc:75-144]()

*   **Memory Reference Aliasing**: LIM tracks memory references (`im_mem_ref`) using alias-oracle metadata (`ao_ref`) to determine if loads and stores interfere across loop iterations, preventing invalid hoisting of volatile or aliased memory accesses [gcc/tree-ssa-loop-im.cc:117-143]().
*   **Predicated Code Motion**: Computations that may trap or are conditionally executed can be hoisted if guarded by appropriate invariant conditions [gcc/tree-ssa-loop-im.cc:53-73]().

**Sources:** [gcc/tree-ssa-loop-im.cc:53-144]()

---

## Loop Unswitching and Loop Versioning

Loop versioning (`gimple-loop-versioning.cc`) and unswitching decouple loops into multiple specialized versions based on runtime or invariant conditions.

### Loop Versioning for Strides

The loop versioning pass specifically targets loops containing memory references with variable strides (such as Fortran assumed-shape arrays) and duplicates the loop into a specialized version for unit strides (`stride == 1`) and a general version [gcc/gimple-loop-versioning.cc:47-90]():

*   **Phase 1 (Collection)**: Scans statements for potential versioning opportunities using `address_info` and `address_term_info` structures [gcc/tree-ssa-loop-im.cc](), [gcc/gimple-loop-versioning.cc:118-121]().
*   **Phase 2 (Range Filtering)**: Evaluates context-sensitive range information (`gimple-range`) to prune impossible versioning conditions [gcc/gimple-loop-versioning.cc:122-126]().
*   **Phase 3 (Cost Model)**: Applies profitability heuristics to select loops worth versioning [gcc/gimple-loop-versioning.cc:130-132]().
*   **Phase 4 (Transformation)**: Generates the conditional check (`if (!cond)`) and produces two loop copies, simplifying the branch corresponding to the taken condition [gcc/gimple-loop-versioning.cc:133-147]().

**Sources:** [gcc/gimple-loop-versioning.cc:47-148](), [gcc/testsuite/gcc.dg/hierarchical-discriminator-loop-version.c:1-20]()

---

## Induction Variable Canonicalization and Peeling

Induction Variable Canonicalization (`tree-ssa-loop-ivcanon.cc`) detects loops with constant or predictable trip counts and standardizes their termination conditions [gcc/tree-ssa-loop-ivcanon.cc:20-36]().

### Core Capabilities

*   **Canonical IV Creation**: The function `create_canonical_iv` inserts a decrementing IV (`step = -1`) tested against `0` to facilitate backend target optimizations [gcc/tree-ssa-loop-ivcanon.cc:80-130]().
*   **Complete Unrolling**: Unrolls small loops completely when trip counts are statically known, eliminating loop overhead entirely [gcc/tree-ssa-loop-ivcanon.cc:31-33]().
*   **Peeling**: Copies initial iterations (`simple peeling`) when iteration estimates are supplied by profile feedback, enabling constant-folding for array references and boundary conditions [gcc/tree-ssa-loop-ivcanon.cc:34-36]().
*   **Loop Size Estimation**: Uses `struct loop_size` to track instruction counts, eliminated code via peeling, and call overhead on hot paths [gcc/tree-ssa-loop-ivcanon.cc:131-165]().

**Sources:** [gcc/tree-ssa-loop-ivcanon.cc:20-165]()

---


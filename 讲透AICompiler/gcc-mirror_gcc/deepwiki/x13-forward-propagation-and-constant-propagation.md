<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Forward Propagation and Constant Propagation · fetched 2026-11-17 -->

# Forward Propagation and Constant Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/c-family/c-warn.cc](gcc/c-family/c-warn.cc)
- [gcc/doc/match-and-simplify.texi](gcc/doc/match-and-simplify.texi)
- [gcc/fold-const.cc](gcc/fold-const.cc)
- [gcc/fold-const.h](gcc/fold-const.h)
- [gcc/genmatch.cc](gcc/genmatch.cc)
- [gcc/gimple-fold.cc](gcc/gimple-fold.cc)
- [gcc/match-sat-alu.pd](gcc/match-sat-alu.pd)
- [gcc/match.pd](gcc/match.pd)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstringop-overflow.c](gcc/testsuite/c-c++-common/Wstringop-overflow.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5.c](gcc/testsuite/c-c++-common/ubsan/align-5.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5a.c](gcc/testsuite/c-c++-common/ubsan/align-5a.c)
- [gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c](gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-3.c](gcc/testsuite/gcc.dg/builtin-bitreverse-3.c)
- [gcc/testsuite/gcc.dg/field-merge-27.c](gcc/testsuite/gcc.dg/field-merge-27.c)
- [gcc/testsuite/gcc.dg/field-merge-28.c](gcc/testsuite/gcc.dg/field-merge-28.c)
- [gcc/testsuite/gcc.dg/field-merge-29.c](gcc/testsuite/gcc.dg/field-merge-29.c)
- [gcc/testsuite/gcc.dg/field-merge-30.c](gcc/testsuite/gcc.dg/field-merge-30.c)
- [gcc/testsuite/gcc.dg/field-merge-31.c](gcc/testsuite/gcc.dg/field-merge-31.c)
- [gcc/testsuite/gcc.dg/long-mul-128-Og.c](gcc/testsuite/gcc.dg/long-mul-128-Og.c)
- [gcc/testsuite/gcc.dg/pr109410-2.c](gcc/testsuite/gcc.dg/pr109410-2.c)
- [gcc/testsuite/gcc.dg/pr127544-1.c](gcc/testsuite/gcc.dg/pr127544-1.c)
- [gcc/testsuite/gcc.dg/pr127687.c](gcc/testsuite/gcc.dg/pr127687.c)
- [gcc/testsuite/gcc.dg/pr98539.c](gcc/testsuite/gcc.dg/pr98539.c)
- [gcc/testsuite/gcc.dg/sat-trunc-signed-cmp-2.c](gcc/testsuite/gcc.dg/sat-trunc-signed-cmp-2.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-128.c](gcc/testsuite/gcc.dg/torture/long-mul-128.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-64-run.c](gcc/testsuite/gcc.dg/torture/long-mul-64-run.c)
- [gcc/testsuite/gcc.dg/torture/pr101179.c](gcc/testsuite/gcc.dg/torture/pr101179.c)
- [gcc/testsuite/gcc.dg/torture/pr107389.c](gcc/testsuite/gcc.dg/torture/pr107389.c)
- [gcc/testsuite/gcc.dg/torture/pr123778-1.c](gcc/testsuite/gcc.dg/torture/pr123778-1.c)
- [gcc/testsuite/gcc.dg/torture/pr125545.c](gcc/testsuite/gcc.dg/torture/pr125545.c)
- [gcc/testsuite/gcc.dg/torture/pr125786.c](gcc/testsuite/gcc.dg/torture/pr125786.c)
- [gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-target_mem-1.c](gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-target_mem-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/fp-trapping-and-1.c](gcc/testsuite/gcc.dg/tree-ssa/fp-trapping-and-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-boundary-64.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-boundary-64.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-boundary.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-boundary.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-carry.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-carry.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-chain-cse-128.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-chain-cse-128.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-chain-trunc-128.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-chain-trunc-128.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-ladder.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-ladder.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-low-plus.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-low-plus.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-partial.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-partial.c)
- [gcc/testsuite/gcc.dg/tree-ssa/long-mul-two-carry.c](gcc/testsuite/gcc.dg/tree-ssa/long-mul-two-carry.c)
- [gcc/testsuite/gcc.dg/tree-ssa/match-bit-extract-shift.c](gcc/testsuite/gcc.dg/tree-ssa/match-bit-extract-shift.c)
- [gcc/testsuite/gcc.dg/vect/vect-sat-trunc-clamp-2.c](gcc/testsuite/gcc.dg/vect/vect-sat-trunc-clamp-2.c)
- [gcc/testsuite/gcc.dg/vect/vect-sat-trunc-complement-1.c](gcc/testsuite/gcc.dg/vect/vect-sat-trunc-complement-1.c)
- [gcc/testsuite/gcc.dg/widening-mul-conv-1.c](gcc/testsuite/gcc.dg/widening-mul-conv-1.c)
- [gcc/testsuite/gcc.target/aarch64/add-overflow-canonical-1.c](gcc/testsuite/gcc.target/aarch64/add-overflow-canonical-1.c)
- [gcc/testsuite/gcc.target/aarch64/sat_s_clamp-1.c](gcc/testsuite/gcc.target/aarch64/sat_s_clamp-1.c)
- [gcc/testsuite/gcc.target/aarch64/sat_s_clamp-2.c](gcc/testsuite/gcc.target/aarch64/sat_s_clamp-2.c)
- [gcc/testsuite/gcc.target/aarch64/sat_u_add_widen_lt-1.c](gcc/testsuite/gcc.target/aarch64/sat_u_add_widen_lt-1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-negative-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-clamp-s-negative-1.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-complement-1.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-complement-1.c)
- [gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c](gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c)
- [gcc/testsuite/gcc.target/arm/long-mul-umull.c](gcc/testsuite/gcc.target/arm/long-mul-umull.c)
- [gcc/testsuite/gcc.target/arm/pr127042.c](gcc/testsuite/gcc.target/arm/pr127042.c)
- [gcc/testsuite/gcc.target/avr/mmcu/pr127042.c](gcc/testsuite/gcc.target/avr/mmcu/pr127042.c)
- [gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c](gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c)
- [gcc/tree-ssa-ccp.cc](gcc/tree-ssa-ccp.cc)
- [gcc/tree-ssa-forwprop.cc](gcc/tree-ssa-forwprop.cc)
- [gcc/tree-ssa-math-opts.cc](gcc/tree-ssa-math-opts.cc)
- [gcc/tree-ssa-reassoc.cc](gcc/tree-ssa-reassoc.cc)
- [gcc/tree-ssa-reassoc.h](gcc/tree-ssa-reassoc.h)

</details>



## Purpose and Scope

This document describes core SSA optimization passes in GCC's middle-end: **Forward Propagation** (`tree-ssa-forwprop.cc`), **Conditional Constant Propagation (CCP)** (`tree-ssa-ccp.cc`), **Reassociation** (`tree-ssa-reassoc.cc`), and **Math Optimizations** (`tree-ssa-math-opts.cc`). These passes operate on GIMPLE SSA form to propagate values, simplify expressions, exploit mathematical identities, eliminate redundant computations, and enable subsequent optimizations.

Sources: [gcc/tree-ssa-forwprop.cc:1-187](), [gcc/tree-ssa-ccp.cc:1-120](), [gcc/tree-ssa-reassoc.cc:1-100](), [gcc/tree-ssa-math-opts.cc:1-85]()

---

## Architecture Overview and Pipeline

The propagation and simplification suite operates iteratively on GIMPLE SSA. The passes integrate closely with the SSA propagation engine (`ssa_propagation_engine`), the GIMPLE folding infrastructure (`gimple_fold`), and pattern matching (`match.pd`).

```mermaid
graph TB
    subgraph "SSAPptPipeline"
        GIMPLE_IN["GIMPLE SSA IR"]
        FORWPROP["forward_propagate_into_*<br/>tree-ssa-forwprop.cc"]
        CCP["ccp_propagate::execute()<br/>tree-ssa-ccp.cc"]
        REASSOC["execute_reassoc()<br/>tree-ssa-reassoc.cc"]
        MATH_OPTS["execute_cse_reciprocals()<br/>tree-ssa-math-opts.cc"]
        GIMPLE_FOLD["gimple_fold_stmt()<br/>gimple-fold.cc"]
        GIMPLE_OUT["Optimized GIMPLE SSA"]
    end

    subgraph "Infrastructure"
        PROP_ENGINE["ssa_propagation_engine<br/>tree-ssa-propagate.cc"]
        MATCH_PD["gimple_match / match.pd<br/>match.pd"]
    end

    GIMPLE_IN --> FORWPROP
    FORWPROP --> CCP
    CCP --> REASSOC
    REASSOC --> MATH_OPTS
    MATH_OPTS --> GIMPLE_FOLD
    GIMPLE_FOLD --> GIMPLE_OUT

    PROP_ENGINE -.-> CCP
    MATCH_PD -.-> GIMPLE_FOLD
```
Sources: [gcc/tree-ssa-forwprop.cc:63-187](), [gcc/tree-ssa-ccp.cc:22-120](), [gcc/tree-ssa-reassoc.cc:59-100](), [gcc/tree-ssa-math-opts.cc:20-85]()

---

## Forward Propagation (`tree-ssa-forwprop.cc`)

### Core Functionality
The forward propagation pass propagates the right-hand side of single-use assignment statements into use sites of the left-hand side [gcc/tree-ssa-forwprop.cc:63-66](). This specialized form of tree combination avoids increasing register pressure while collapsing multi-statement chains.

| Transformation Category | Description | Code Reference |
|-------------------------|-------------|----------------|
| **Conditional Expressions** | Propagates single-use comparisons into `COND_EXPR` predicates | [gcc/tree-ssa-forwprop.cc:68-79]() |
| **Constant Adjustments** | Combines constant additions/subtractions with comparisons | [gcc/tree-ssa-forwprop.cc:82-93]() |
| **Address Expressions** | Propagates `ADDR_EXPR` into loads/stores (e.g., `ptr = &x->y; res = *ptr`) | [gcc/tree-ssa-forwprop.cc:137-146]() |
| **Cast Propagation** | Propagates casts into switch and conditional expressions | [gcc/tree-ssa-forwprop.cc:183-185]() |
| **Pointer Arithmetic** | Simplifies complex pointer offset addition chains into array indexing | [gcc/tree-ssa-forwprop.cc:157-174]() |

Sources: [gcc/tree-ssa-forwprop.cc:63-187]()

### Data Structures and Lattice State
Forward propagation maintains a local tracking lattice for copy/constant values during pass execution, alongside edge purging bitmaps.

```mermaid
graph LR
    subgraph "ForwPropState"
        LATTICE["lattice<br/>vec&lt;tree&gt;"]
        TO_PURGE["to_purge<br/>bitmap"]
        CFG_CHANGED["cfg_changed<br/>bool"]
    end

    subgraph "CodeEntities"
        SET_LAT["fwprop_set_lattice_val<br/>tree-ssa-forwprop.cc"]
        PROP_ADDR["forward_propagate_addr_expr<br/>tree-ssa-forwprop.cc"]
        RHS_TREE["rhs_to_tree<br/>tree-ssa-forwprop.cc"]
    end

    LATTICE -->|"managed by"| SET_LAT
    LATTICE -->|"used by"| PROP_ADDR
    TO_PURGE -->|"tracks control flow"| CFG_CHANGED
    PROP_ADDR --> RHS_TREE
```
Sources: [gcc/tree-ssa-forwprop.cc:208-247]()

Sources: [gcc/tree-ssa-forwprop.cc:208-247]()

---

## Conditional Constant Propagation (`tree-ssa-ccp.cc`)

### Lattice Framework
Conditional Constant Propagation (CCP) uses a four-level lattice to track constant values associated with SSA names [gcc/tree-ssa-ccp.cc:22-49]():

1. **`UNINITIALIZED`**: Initial state before processing [gcc/tree-ssa-ccp.cc:30-36]().
2. **`UNDEFINED`**: Local variable definition not yet visited; optimistically assumed constant [gcc/tree-ssa-ccp.cc:38-41]().
3. **`CONSTANT`**: Holds a specific constant value `C` [gcc/tree-ssa-ccp.cc:43-44]().
4. **`VARYING`**: Cannot be determined as constant at compile time [gcc/tree-ssa-ccp.cc:46-48]().

### Data Structures and Propagation Class
The pass implements `ccp_propagate` inheriting from `ssa_propagation_engine` [gcc/tree-ssa-ccp.cc:184-189]().

```mermaid
graph TB
    subgraph "CCPDataStructures"
        CPV["ccp_prop_value_t"]
        CONST_VAL["const_val[]<br/>SSA_NAME_VERSION indexed"]
    end

    subgraph "ValueFields"
        LATT_VAL["lattice_val: ccp_lattice_t"]
        VAL_TREE["value: tree"]
        MASK_INT["mask: widest_int"]
    end

    subgraph "PropagationEngine"
        VISIT_STMT["ccp_propagate::visit_stmt<br/>tree-ssa-ccp.cc"]
        VISIT_PHI["ccp_propagate::visit_phi<br/>tree-ssa-ccp.cc"]
        MEET["ccp_lattice_meet<br/>tree-ssa-ccp.cc"]
    end

    CONST_VAL -->|"entries"| CPV
    CPV --> LATT_VAL
    CPV --> VAL_TREE
    CPV --> MASK_INT

    VISIT_STMT -.-> MEET
    VISIT_PHI -.-> MEET
    MEET -.-> CPV
```
Sources: [gcc/tree-ssa-ccp.cc:169-198]()

### Bit-Level Constant Tracking
CCP tracks partial constant bits using `mask` in `ccp_prop_value_t` [gcc/tree-ssa-ccp.cc:177-182](). A zero bit in the mask signifies a known constant bit, while a one bit indicates unknown information. This enables folding through bitwise operations even when operands are not fully constant.

Sources: [gcc/tree-ssa-ccp.cc:1-120]()

---

## Reassociation and Math Optimizations

### Tree Reassociation (`tree-ssa-reassoc.cc`)
The reassociation pass linearizes expression trees to expose algebraic redundancies and constant factors [gcc/tree-ssa-reassoc.cc:59-84](). It performs:
1. Breaking up subtractions into additions and negations [gcc/tree-ssa-reassoc.cc:65-66]().
2. Left-linearization of expression trees (e.g., converting `(A+B)+(C+D)` into `(((A+B)+C)+D)`) [gcc/tree-ssa-reassoc.cc:68-71]().
3. Eliminating inverse operations (`a + -a`, `a & ~a`) [gcc/tree-ssa-reassoc.cc:73-74]().
4. Combining repeated factors into `__builtin_powi` calls [gcc/tree-ssa-reassoc.cc:76-78]().
5. Rewriting trees into proper rank order for redundancy elimination [gcc/tree-ssa-reassoc.cc:80-81]().

### Math Optimizations (`tree-ssa-math-opts.cc`)
`tree-ssa-math-opts.cc` performs global SSA-based optimizations using mathematical identities, such as common subexpression elimination (CSE) of reciprocal operations (e.g., transforming multiple divisions by `modulus` into a single multiplication by `1.0 / modulus`) [gcc/tree-ssa-math-opts.cc:1-35]().

Sources: [gcc/tree-ssa-reassoc.cc:59-100](), [gcc/tree-ssa-math-opts.cc:20-85]()

---

## Folding Infrastructure and Match-and-Simplify (`match.pd`, `gimple-fold.cc`)

Propagation passes rely heavily on GIMPLE folding and pattern matching infrastructure generated from `match.pd` [gcc/match.pd:1-10]().

```mermaid
graph TB
    subgraph "FoldingInfra"
        GENMATCH["genmatch tool<br/>genmatch.cc"]
        MATCH_PD["match.pd patterns<br/>match.pd"]
        GIMPLE_FOLD["gimple_fold_stmt<br/>gimple-fold.cc"]
        FOLD_CONST["fold() / fold_binary()<br/>fold-const.cc"]
    end

    MATCH_PD -->|"consumed by"| GENMATCH
    GENMATCH -->|"generates"| GIMPLE_FOLD
    GIMPLE_FOLD -.->|"invokes"| FOLD_CONST
```
Sources: [gcc/match.pd:1-10](), [gcc/genmatch.cc:1-40](), [gcc/gimple-fold.cc:1-50](), [gcc/fold-const.cc:28-58]()

Sources: [gcc/match.pd:1-10](), [gcc/genmatch.cc:1-40](), [gcc/gimple-fold.cc:1-50]()

---


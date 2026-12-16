<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page GIMPLE Folding, Value Numbering, and Alias Analysis · fetched 2026-11-17 -->

# GIMPLE Folding, Value Numbering, and Alias Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/c-family/c-warn.cc](gcc/c-family/c-warn.cc)
- [gcc/doc/match-and-simplify.texi](gcc/doc/match-and-simplify.texi)
- [gcc/doc/tree-ssa.texi](gcc/doc/tree-ssa.texi)
- [gcc/fold-const.cc](gcc/fold-const.cc)
- [gcc/fold-const.h](gcc/fold-const.h)
- [gcc/genmatch.cc](gcc/genmatch.cc)
- [gcc/gimple-fold.cc](gcc/gimple-fold.cc)
- [gcc/gimple-ssa-pta-constraints.cc](gcc/gimple-ssa-pta-constraints.cc)
- [gcc/gimple.cc](gcc/gimple.cc)
- [gcc/gimple.h](gcc/gimple.h)
- [gcc/match.pd](gcc/match.pd)
- [gcc/ssa-iterators.h](gcc/ssa-iterators.h)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstringop-overflow.c](gcc/testsuite/c-c++-common/Wstringop-overflow.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5.c](gcc/testsuite/c-c++-common/ubsan/align-5.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5a.c](gcc/testsuite/c-c++-common/ubsan/align-5a.c)
- [gcc/testsuite/g++.dg/eh/noncall-store-call.C](gcc/testsuite/g++.dg/eh/noncall-store-call.C)
- [gcc/testsuite/g++.dg/eh/noncall-this-method-1.C](gcc/testsuite/g++.dg/eh/noncall-this-method-1.C)
- [gcc/testsuite/g++.dg/torture/const-method-this-1.C](gcc/testsuite/g++.dg/torture/const-method-this-1.C)
- [gcc/testsuite/g++.dg/torture/const-method-this-2.C](gcc/testsuite/g++.dg/torture/const-method-this-2.C)
- [gcc/testsuite/g++.dg/torture/pr122380.C](gcc/testsuite/g++.dg/torture/pr122380.C)
- [gcc/testsuite/g++.dg/torture/pr123596.C](gcc/testsuite/g++.dg/torture/pr123596.C)
- [gcc/testsuite/g++.dg/torture/pr124875.C](gcc/testsuite/g++.dg/torture/pr124875.C)
- [gcc/testsuite/g++.target/i386/pr99679-1.C](gcc/testsuite/g++.target/i386/pr99679-1.C)
- [gcc/testsuite/g++.target/i386/pr99679-2.C](gcc/testsuite/g++.target/i386/pr99679-2.C)
- [gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c](gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-3.c](gcc/testsuite/gcc.dg/builtin-bitreverse-3.c)
- [gcc/testsuite/gcc.dg/field-merge-27.c](gcc/testsuite/gcc.dg/field-merge-27.c)
- [gcc/testsuite/gcc.dg/field-merge-28.c](gcc/testsuite/gcc.dg/field-merge-28.c)
- [gcc/testsuite/gcc.dg/field-merge-29.c](gcc/testsuite/gcc.dg/field-merge-29.c)
- [gcc/testsuite/gcc.dg/field-merge-30.c](gcc/testsuite/gcc.dg/field-merge-30.c)
- [gcc/testsuite/gcc.dg/field-merge-31.c](gcc/testsuite/gcc.dg/field-merge-31.c)
- [gcc/testsuite/gcc.dg/ipa/ipa-pta-20.c](gcc/testsuite/gcc.dg/ipa/ipa-pta-20.c)
- [gcc/testsuite/gcc.dg/long-mul-128-Og.c](gcc/testsuite/gcc.dg/long-mul-128-Og.c)
- [gcc/testsuite/gcc.dg/pr109410-2.c](gcc/testsuite/gcc.dg/pr109410-2.c)
- [gcc/testsuite/gcc.dg/pr127687.c](gcc/testsuite/gcc.dg/pr127687.c)
- [gcc/testsuite/gcc.dg/pr98539.c](gcc/testsuite/gcc.dg/pr98539.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-128.c](gcc/testsuite/gcc.dg/torture/long-mul-128.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-64-run.c](gcc/testsuite/gcc.dg/torture/long-mul-64-run.c)
- [gcc/testsuite/gcc.dg/torture/pr101179.c](gcc/testsuite/gcc.dg/torture/pr101179.c)
- [gcc/testsuite/gcc.dg/torture/pr107389.c](gcc/testsuite/gcc.dg/torture/pr107389.c)
- [gcc/testsuite/gcc.dg/torture/pr122502-2.c](gcc/testsuite/gcc.dg/torture/pr122502-2.c)
- [gcc/testsuite/gcc.dg/torture/pr122835.c](gcc/testsuite/gcc.dg/torture/pr122835.c)
- [gcc/testsuite/gcc.dg/torture/pr123298.c](gcc/testsuite/gcc.dg/torture/pr123298.c)
- [gcc/testsuite/gcc.dg/torture/pr123778-1.c](gcc/testsuite/gcc.dg/torture/pr123778-1.c)
- [gcc/testsuite/gcc.dg/torture/pr125040.c](gcc/testsuite/gcc.dg/torture/pr125040.c)
- [gcc/testsuite/gcc.dg/torture/pr125545.c](gcc/testsuite/gcc.dg/torture/pr125545.c)
- [gcc/testsuite/gcc.dg/torture/pr125553.c](gcc/testsuite/gcc.dg/torture/pr125553.c)
- [gcc/testsuite/gcc.dg/torture/pr125786.c](gcc/testsuite/gcc.dg/torture/pr125786.c)
- [gcc/testsuite/gcc.dg/torture/pr127000.c](gcc/testsuite/gcc.dg/torture/pr127000.c)
- [gcc/testsuite/gcc.dg/torture/pr127261-1.c](gcc/testsuite/gcc.dg/torture/pr127261-1.c)
- [gcc/testsuite/gcc.dg/torture/pr127377.c](gcc/testsuite/gcc.dg/torture/pr127377.c)
- [gcc/testsuite/gcc.dg/torture/pr65270-3.c](gcc/testsuite/gcc.dg/torture/pr65270-3.c)
- [gcc/testsuite/gcc.dg/torture/sso-fre-1.c](gcc/testsuite/gcc.dg/torture/sso-fre-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-target_mem-1.c](gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-target_mem-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/forwprop-42.c](gcc/testsuite/gcc.dg/tree-ssa/forwprop-42.c)
- [gcc/testsuite/gcc.dg/tree-ssa/forwprop-43.c](gcc/testsuite/gcc.dg/tree-ssa/forwprop-43.c)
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
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-116.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-116.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-117.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-117.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-118.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-118.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-pre-30.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-pre-30.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-pre-37.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-pre-37.c)
- [gcc/testsuite/gcc.target/aarch64/simd/combine_ext.c](gcc/testsuite/gcc.target/aarch64/simd/combine_ext.c)
- [gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c](gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c)
- [gcc/testsuite/gcc.target/arm/long-mul-umull.c](gcc/testsuite/gcc.target/arm/long-mul-umull.c)
- [gcc/testsuite/gcc.target/avr/pr60075.c](gcc/testsuite/gcc.target/avr/pr60075.c)
- [gcc/testsuite/gcc.target/i386/part-vect-absnegbf.c](gcc/testsuite/gcc.target/i386/part-vect-absnegbf.c)
- [gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c](gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c)
- [gcc/testsuite/gnat.dg/opt109.adb](gcc/testsuite/gnat.dg/opt109.adb)
- [gcc/testsuite/gnat.dg/opt109_pkg.adb](gcc/testsuite/gnat.dg/opt109_pkg.adb)
- [gcc/testsuite/gnat.dg/opt109_pkg.ads](gcc/testsuite/gnat.dg/opt109_pkg.ads)
- [gcc/tree-eh.cc](gcc/tree-eh.cc)
- [gcc/tree-ssa-alias.cc](gcc/tree-ssa-alias.cc)
- [gcc/tree-ssa-alias.h](gcc/tree-ssa-alias.h)
- [gcc/tree-ssa-ccp.cc](gcc/tree-ssa-ccp.cc)
- [gcc/tree-ssa-forwprop.cc](gcc/tree-ssa-forwprop.cc)
- [gcc/tree-ssa-operands.cc](gcc/tree-ssa-operands.cc)
- [gcc/tree-ssa-pre.cc](gcc/tree-ssa-pre.cc)
- [gcc/tree-ssa-reassoc.cc](gcc/tree-ssa-reassoc.cc)
- [gcc/tree-ssa-reassoc.h](gcc/tree-ssa-reassoc.h)
- [gcc/tree-ssa-sccvn.cc](gcc/tree-ssa-sccvn.cc)
- [gcc/tree-ssa-sccvn.h](gcc/tree-ssa-sccvn.h)
- [gcc/tree-ssa-structalias.cc](gcc/tree-ssa-structalias.cc)
- [gcc/tree-ssa.cc](gcc/tree-ssa.cc)
- [libgomp/testsuite/libgomp.c/pr122281.c](libgomp/testsuite/libgomp.c/pr122281.c)

</details>



## Purpose and Scope
This page documents the GIMPLE-level folding, value numbering, partial redundancy elimination (PRE), and points-to/alias analysis subsystems in GCC's middle-end optimizer. These components form the core of SSA-based optimization, enabling constant folding, algebraic simplification, global value identification, redundancy elimination, and precise memory disambiguation.

Sources: [gcc/gimple-fold.cc:1-20](), [gcc/tree-ssa-sccvn.cc:1-138](), [gcc/tree-ssa-pre.cc:1-72](), [gcc/tree-ssa-alias.cc:1-100]()

---

## 1. GIMPLE Statement Folding and Simplification
Statement-level folding operates on individual GIMPLE statements in SSA form (`gimple-fold.cc`), transforming them into simpler or more canonical representations while respecting GIMPLE three-address code constraints.

### Key Entry Points and Functions
- `fold_stmt(gimple_stmt_iterator *gsi)`: Folds the statement at the given iterator position, returning true if modified [gcc/gimple-fold.cc:8537-8600]().
- `fold_gimple_assign(gimple_stmt_iterator *gsi)`: Dispatches folding logic for `GIMPLE_ASSIGN` statements based on RHS class [gcc/gimple-fold.cc:456-574]().
- `gimple_fold_call(gimple_stmt_iterator *gsi)`: Simplifies calls to builtin functions (e.g., `memcpy`, `strlen`, `memset`) [gcc/gimple-fold.cc:806-950]().

### Diagram: GIMPLE Folding Data Flow
```mermaid
graph TB
    subgraph "Callers"
        CCP["tree_ssa_ccp<br/>tree-ssa-ccp.cc"]
        FORWPROP["pass_forwprop<br/>tree-ssa-forwprop.cc"]
    end
    
    subgraph "GIMPLE Folding Core [gcc/gimple-fold.cc]"
        FOLD_STMT["fold_stmt"]
        FOLD_ASSIGN["fold_gimple_assign"]
        FOLD_REF["maybe_fold_reference"]
    end
    
    subgraph "Pattern Infrastructure [gcc/match.pd]"
        GIMPLE_MATCH["gimple_simplify"]
    end
    
    CCP --> FOLD_STMT
    FORWPROP --> FOLD_STMT
    FOLD_STMT --> FOLD_ASSIGN
    FOLD_STMT --> FOLD_REF
    FOLD_ASSIGN --> GIMPLE_MATCH
```
Sources: [gcc/gimple-fold.cc:1-73](), [gcc/tree-ssa-ccp.cc:22-60](), [gcc/tree-ssa-forwprop.cc:63-100]()

---

## 2. Pattern Matching Infrastructure (`match.pd` and `genmatch`)
GCC uses a declarative pattern-matching language defined in `gcc/match.pd` to specify algebraic folding rules, constant transformations, and canonicalizations.

### The `genmatch` Code Generator
The build-time tool `genmatch` (`gcc/genmatch.cc`) processes `gcc/match.pd` and generates two C++ source files consumed by the compiler proper:
- `gimple-match.cc`: Implements statement-level folding helpers like `gimple_simplify()`.
- `generic-match.cc`: Implements tree-level folding helpers for GENERIC expressions.

### Pattern Language Features
- **Predicates**: `(define_predicates ...)` wraps tree predicates such as `integer_zerop` and `CONSTANT_CLASS_P` [gcc/match.pd:27-43]().
- **Operator Lists**: `(define_operator_list ...)` groups related operators (e.g., comparison operators or unary/binary operators) for compact rule writing [gcc/match.pd:45-123]().
- **Simplification Rules**: Matches expressions against patterns and constructs simplified replacements, handling `nop_convert` and bitwise operations [gcc/match.pd:157-175]().

### Diagram: Match-and-Simplify Architecture
```mermaid
graph LR
    subgraph "Build Phase"
        MATCH_PD["match.pd<br/>gcc/match.pd"] --> GENMATCH["genmatch<br/>gcc/genmatch.cc"]
        GENMATCH --> GIMPLE_MATCH["gimple-match.cc"]
        GENMATCH --> GENERIC_MATCH["generic-match.cc"]
    end
    
    subgraph "Compilation Phase"
        GIMPLE_FOLD["gimple-fold.cc"] --> GIMPLE_MATCH
        FOLD_CONST["fold-const.cc"] --> GENERIC_MATCH
    end
```
Sources: [gcc/match.pd:1-175](), [gcc/genmatch.cc:1-75](), [gcc/gimple-fold.cc:50-70]()

---

## 3. SCC Value Numbering (GVN) (`tree-ssa-sccvn.cc`)
Global Value Numbering (GVN) in GCC is implemented via the SCC-based value numbering algorithm (`tree-ssa-sccvn.cc`), based on Cooper and Simpson's algorithm.

### Algorithm Design
- **DFS and SCC Decomposition**: Operates by performing a depth-first search on the SSA graph to discover Strongly Connected Components (SCCs), allowing cyclical dependencies (such as loops) to be value-numbered iteratively until a fixpoint is reached [gcc/tree-ssa-sccvn.cc:83-115]().
- **Hash Tables**: Maintains separate hashtables for n-ary operations (`vn_nary_op_hasher`), phi nodes (`vn_phi_hasher`), and memory reference expressions (`vn_reference_s`) [gcc/tree-ssa-sccvn.cc:145-205]().
- **Memory Value Numbering**: Assigns value numbers to virtual operands (VUSES/VDEFS), enabling the engine to recognize when memory stores and loads to the same address with equivalent starting memory states are redundant [gcc/tree-ssa-sccvn.cc:125-128]().

### Diagram: SCC Value Numbering Flow
```mermaid
graph TB
    subgraph "GVN Engine [gcc/tree-ssa-sccvn.cc]"
        DFS["DFS Walk & SCC Discovery"] --> ITER["Iterate Cycles to Fixpoint"]
        ITER --> HASH_LOOKUP["vn_nary_op_hasher / vn_phi_hasher"]
        HASH_LOOKUP --> VAL_ASSIGN["Assign SSA Value Number"]
    end
    
    subgraph "Consumers"
        VAL_ASSIGN --> FRE["Full Redundancy Elimination<br/>tree-ssa-pre.cc"]
    end
```
Sources: [gcc/tree-ssa-sccvn.cc:83-138](), [gcc/tree-ssa-pre.cc:55-70]()

---

## 4. Partial Redundancy Elimination (PRE) (`tree-ssa-pre.cc`)
Building upon the SCC value numbering infrastructure, `tree-ssa-pre.cc` implements Partial Redundancy Elimination (PRE), Full Redundancy Elimination (FRE), and Code Hoisting.

### Core Dataflow Sets
- **AVAIL**: Forward dataflow problem identifying available values and down-safety [gcc/tree-ssa-pre.cc:97-103]().
- **ANTIC**: Backwards dataflow problem computing anticipatable expressions, requiring phi translation across control-flow joins [gcc/tree-ssa-pre.cc:104-118]().
- **EXP_GEN**: Represents generation of values/expressions by basic blocks [gcc/tree-ssa-pre.cc:95-97]().

### Optimization Phases
1. **Value Numbering Generation**: Leverages `tree-ssa-sccvn.cc` to discover value equivalences.
2. **Availability & Anticipatability Computation**: Iterates dataflow equations (`compute_antic`).
3. **Insertion**: Inserts computations in predecessor blocks where expressions are partially anticipated and not available, making them fully redundant [gcc/tree-ssa-pre.cc:119-141]().
4. **Elimination & Code Hoisting**: Replaces redundant expressions with leaders and performs code hoisting using `ANTIC_IN` and `AVAIL_OUT` sets [gcc/tree-ssa-pre.cc:142-169]().

Sources: [gcc/tree-ssa-pre.cc:55-169]()

---

## 5. Points-To and Alias Analysis (`tree-ssa-alias.cc`)
Alias analysis (`tree-ssa-alias.cc`) provides the foundation for determining whether memory references may alias each other, enabling safe memory disambiguation for optimization passes.

### The Alias-Oracle
The alias-oracle provides high-level query functions to check memory interactions:
- `refs_may_alias_p(tree ref1, tree ref2)`: Tests whether two memory reference trees may access overlapping memory locations [gcc/tree-ssa-alias.cc:88-90]().
- `stmt_may_clobber_ref_p(gimple *stmt, tree ref)`: Checks if a statement may invalidate memory designated by `ref` [gcc/tree-ssa-alias.cc:74-78]().
- `ref_maybe_used_by_stmt_p(gimple *stmt, tree ref)`: Checks if a statement may read memory designated by `ref` [gcc/tree-ssa-alias.cc:79-82]().

### Virtual Operands and Structalias
- **Virtual Operand Chains**: Memory-clobbering statements are linked via virtual SSA operands (`gimple_vop (cfun)`), acting as a generation count for memory updates [gcc/tree-ssa-alias.cc:53-61]().
- **Points-To Information**: Pointer variables have flow-insensitive and flow-sensitive points-to sets managed via `SSA_NAME_PTR_INFO` and constructed by `tree-ssa-structalias.cc` [gcc/tree-ssa-alias.cc:62-67]().

### Diagram: Alias Oracle Interaction
```mermaid
graph TB
    subgraph "Optimizer Passes"
        GVN["SCC Value Numbering<br/>tree-ssa-sccvn.cc"]
        DCE["Dead Code Elimination<br/>tree-ssa-dce.cc"]
    end
    
    subgraph "Alias Oracle [gcc/tree-ssa-alias.cc]"
        REFS_ALIAS["refs_may_alias_p"]
        STMT_CLOBBER["stmt_may_clobber_ref_p"]
        REF_USED["ref_maybe_used_by_stmt_p"]
    end
    
    subgraph "Low-Level Analysis"
        PTA["Points-To Analysis<br/>tree-ssa-structalias.cc"]
        MODREF["Mod-Ref Analysis<br/>ipa-modref.cc"]
    end
    
    GVN --> REFS_ALIAS
    GVN --> STMT_CLOBBER
    DCE --> STMT_CLOBBER
    
    REFS_ALIAS --> PTA
    STMT_CLOBBER --> MODREF
```
Sources: [gcc/tree-ssa-alias.cc:53-100](), [gcc/tree-ssa-sccvn.cc:125-128]()

---


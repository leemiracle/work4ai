<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 4 Middle-End Optimizations · fetched 2026-11-17 -->

# Middle-End Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/attr-callback.cc](gcc/attr-callback.cc)
- [gcc/attr-callback.h](gcc/attr-callback.h)
- [gcc/builtin-attrs.def](gcc/builtin-attrs.def)
- [gcc/c-family/c-warn.cc](gcc/c-family/c-warn.cc)
- [gcc/cgraph.cc](gcc/cgraph.cc)
- [gcc/cgraph.h](gcc/cgraph.h)
- [gcc/cgraphclones.cc](gcc/cgraphclones.cc)
- [gcc/cgraphunit.cc](gcc/cgraphunit.cc)
- [gcc/config/rs6000/rs6000.h](gcc/config/rs6000/rs6000.h)
- [gcc/data-streamer-in.cc](gcc/data-streamer-in.cc)
- [gcc/data-streamer-out.cc](gcc/data-streamer-out.cc)
- [gcc/doc/match-and-simplify.texi](gcc/doc/match-and-simplify.texi)
- [gcc/doc/params.texi](gcc/doc/params.texi)
- [gcc/fold-const.cc](gcc/fold-const.cc)
- [gcc/fold-const.h](gcc/fold-const.h)
- [gcc/genmatch.cc](gcc/genmatch.cc)
- [gcc/gimple-fold.cc](gcc/gimple-fold.cc)
- [gcc/ipa-comdats.cc](gcc/ipa-comdats.cc)
- [gcc/ipa-cp.cc](gcc/ipa-cp.cc)
- [gcc/ipa-cp.h](gcc/ipa-cp.h)
- [gcc/ipa-devirt.cc](gcc/ipa-devirt.cc)
- [gcc/ipa-fnsummary.cc](gcc/ipa-fnsummary.cc)
- [gcc/ipa-param-manipulation.cc](gcc/ipa-param-manipulation.cc)
- [gcc/ipa-prop.cc](gcc/ipa-prop.cc)
- [gcc/ipa-prop.h](gcc/ipa-prop.h)
- [gcc/ipa-visibility.cc](gcc/ipa-visibility.cc)
- [gcc/ipa.cc](gcc/ipa.cc)
- [gcc/match.pd](gcc/match.pd)
- [gcc/optabs-tree.cc](gcc/optabs-tree.cc)
- [gcc/optabs-tree.h](gcc/optabs-tree.h)
- [gcc/params.opt](gcc/params.opt)
- [gcc/symtab.cc](gcc/symtab.cc)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing2-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c](gcc/testsuite/c-c++-common/Wstrict-aliasing3-with-fno.c)
- [gcc/testsuite/c-c++-common/Wstringop-overflow.c](gcc/testsuite/c-c++-common/Wstringop-overflow.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5.c](gcc/testsuite/c-c++-common/ubsan/align-5.c)
- [gcc/testsuite/c-c++-common/ubsan/align-5a.c](gcc/testsuite/c-c++-common/ubsan/align-5a.c)
- [gcc/testsuite/g++.dg/torture/pr120098.C](gcc/testsuite/g++.dg/torture/pr120098.C)
- [gcc/testsuite/g++.dg/torture/pr122663.C](gcc/testsuite/g++.dg/torture/pr122663.C)
- [gcc/testsuite/g++.dg/torture/pr127049.C](gcc/testsuite/g++.dg/torture/pr127049.C)
- [gcc/testsuite/gcc.dg/analyzer/named-constants-via-macros-alias.c](gcc/testsuite/gcc.dg/analyzer/named-constants-via-macros-alias.c)
- [gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c](gcc/testsuite/gcc.dg/builtin-assume-aligned-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-3.c](gcc/testsuite/gcc.dg/builtin-bitreverse-3.c)
- [gcc/testsuite/gcc.dg/constructor-2.c](gcc/testsuite/gcc.dg/constructor-2.c)
- [gcc/testsuite/gcc.dg/debug/dwarf2/pr126355.c](gcc/testsuite/gcc.dg/debug/dwarf2/pr126355.c)
- [gcc/testsuite/gcc.dg/field-merge-27.c](gcc/testsuite/gcc.dg/field-merge-27.c)
- [gcc/testsuite/gcc.dg/field-merge-28.c](gcc/testsuite/gcc.dg/field-merge-28.c)
- [gcc/testsuite/gcc.dg/field-merge-29.c](gcc/testsuite/gcc.dg/field-merge-29.c)
- [gcc/testsuite/gcc.dg/field-merge-30.c](gcc/testsuite/gcc.dg/field-merge-30.c)
- [gcc/testsuite/gcc.dg/field-merge-31.c](gcc/testsuite/gcc.dg/field-merge-31.c)
- [gcc/testsuite/gcc.dg/ipa/pr124777.c](gcc/testsuite/gcc.dg/ipa/pr124777.c)
- [gcc/testsuite/gcc.dg/long-mul-128-Og.c](gcc/testsuite/gcc.dg/long-mul-128-Og.c)
- [gcc/testsuite/gcc.dg/lto/fnptr-from-rec-1_0.c](gcc/testsuite/gcc.dg/lto/fnptr-from-rec-1_0.c)
- [gcc/testsuite/gcc.dg/lto/fnptr-from-rec-1_1.c](gcc/testsuite/gcc.dg/lto/fnptr-from-rec-1_1.c)
- [gcc/testsuite/gcc.dg/lto/fnptr-from-rec-2_0.c](gcc/testsuite/gcc.dg/lto/fnptr-from-rec-2_0.c)
- [gcc/testsuite/gcc.dg/pr109410-2.c](gcc/testsuite/gcc.dg/pr109410-2.c)
- [gcc/testsuite/gcc.dg/pr127687.c](gcc/testsuite/gcc.dg/pr127687.c)
- [gcc/testsuite/gcc.dg/pr98539.c](gcc/testsuite/gcc.dg/pr98539.c)
- [gcc/testsuite/gcc.dg/torture/ipa-bitfield-predicate-1.c](gcc/testsuite/gcc.dg/torture/ipa-bitfield-predicate-1.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-128.c](gcc/testsuite/gcc.dg/torture/long-mul-128.c)
- [gcc/testsuite/gcc.dg/torture/long-mul-64-run.c](gcc/testsuite/gcc.dg/torture/long-mul-64-run.c)
- [gcc/testsuite/gcc.dg/torture/pr101179.c](gcc/testsuite/gcc.dg/torture/pr101179.c)
- [gcc/testsuite/gcc.dg/torture/pr107389.c](gcc/testsuite/gcc.dg/torture/pr107389.c)
- [gcc/testsuite/gcc.dg/torture/pr123778-1.c](gcc/testsuite/gcc.dg/torture/pr123778-1.c)
- [gcc/testsuite/gcc.dg/torture/pr125545.c](gcc/testsuite/gcc.dg/torture/pr125545.c)
- [gcc/testsuite/gcc.dg/torture/pr125786.c](gcc/testsuite/gcc.dg/torture/pr125786.c)
- [gcc/testsuite/gcc.dg/torture/pr126153.c](gcc/testsuite/gcc.dg/torture/pr126153.c)
- [gcc/testsuite/gcc.dg/torture/pr127764.c](gcc/testsuite/gcc.dg/torture/pr127764.c)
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
- [gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c](gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127245.c](gcc/testsuite/gcc.dg/vect/vect-pr127245.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127407.c](gcc/testsuite/gcc.dg/vect/vect-pr127407.c)
- [gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c](gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c)
- [gcc/testsuite/gcc.target/aarch64/noeffect2.c](gcc/testsuite/gcc.target/aarch64/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/pr124167.c](gcc/testsuite/gcc.target/aarch64/pr124167.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c)
- [gcc/testsuite/gcc.target/aarch64/sve/peeled4.c](gcc/testsuite/gcc.target/aarch64/sve/peeled4.c)
- [gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c](gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c)
- [gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c](gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c)
- [gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c](gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c)
- [gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c](gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c)
- [gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c](gcc/testsuite/gcc.target/arm/long-mul-thumb1-inline.c)
- [gcc/testsuite/gcc.target/arm/long-mul-umull.c](gcc/testsuite/gcc.target/arm/long-mul-umull.c)
- [gcc/testsuite/gcc.target/i386/pr126788.c](gcc/testsuite/gcc.target/i386/pr126788.c)
- [gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c](gcc/testsuite/gcc.target/i386/widen_mult_high_chain.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c](gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c](gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c](gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c)
- [gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c](gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c)
- [gcc/tree-ssa-ccp.cc](gcc/tree-ssa-ccp.cc)
- [gcc/tree-ssa-forwprop.cc](gcc/tree-ssa-forwprop.cc)
- [gcc/tree-ssa-reassoc.cc](gcc/tree-ssa-reassoc.cc)
- [gcc/tree-ssa-reassoc.h](gcc/tree-ssa-reassoc.h)
- [gcc/tree-vect-data-refs.cc](gcc/tree-vect-data-refs.cc)
- [gcc/tree-vect-loop-manip.cc](gcc/tree-vect-loop-manip.cc)
- [gcc/tree-vect-loop.cc](gcc/tree-vect-loop.cc)
- [gcc/tree-vect-patterns.cc](gcc/tree-vect-patterns.cc)
- [gcc/tree-vect-slp.cc](gcc/tree-vect-slp.cc)
- [gcc/tree-vect-stmts.cc](gcc/tree-vect-stmts.cc)
- [gcc/tree-vectorizer.cc](gcc/tree-vectorizer.cc)
- [gcc/tree-vectorizer.h](gcc/tree-vectorizer.h)
- [libgomp/testsuite/libgomp.c/pr122852.c](libgomp/testsuite/libgomp.c/pr122852.c)

</details>



## Purpose and Scope

Middle-end optimizations in GCC are language-independent transformation passes that operate on the **GIMPLE** intermediate representation in **Static Single Assignment (SSA)** form. These optimizations bridge the gap between language-specific frontends and target-specific backends.

The middle-end architecture is centered around the **Pass Manager**, which coordinates hundreds of individual optimization passes. These passes are categorized into interprocedural analysis (IPA), which looks at the whole program or call graph, and intraprocedural passes, which optimize individual functions.

Sources: [gcc/tree-ssa-ccp.cc:22-49](), [gcc/tree-ssa-forwprop.cc:63-187]()

## GIMPLE SSA Optimization Suite (#4.1)

The core of the middle-end consists of passes that operate on GIMPLE SSA. These passes use the properties of SSA—where every variable is assigned exactly once—to perform efficient dataflow analysis, constant propagation, forward propagation, loop transformations, value numbering, and range querying.

For details on core SSA propagation, folding, CFG management, and simplification passes, see [GIMPLE SSA Optimization Suite](#4.1).

Sources: [gcc/tree-ssa-ccp.cc:160-182](), [gcc/tree-ssa-forwprop.cc:1-18]()

## Vectorization System (#4.2)

The vectorization subsystem transforms scalar code into SIMD (Single Instruction, Multiple Data) instructions. It handles both loop-based inter-iteration parallelism (loop vectorization) and basic-block intra-iteration parallelism (Superword-Level Parallelism or SLP), supported by pattern recognition, cost modeling, and masking.

For details on vectorization strategies, pattern recognition, and partial vectorization, see [Vectorization System](#4.2).

Sources: [gcc/tree-vect-loop.cc:64-100](), [gcc/tree-vect-slp.cc:1-10]()

## Interprocedural Analysis and LTO (#4.3)

Interprocedural Analysis operates on the call graph (`cgraph`) rather than individual function bodies, enabling whole-program optimizations such as inlining, interprocedural constant propagation (IPA-CP), devirtualization, and link-time optimization (LTO) streaming and partitioning.

For details on symbol table handling, IPA passes, and LTO streaming, see [Interprocedural Analysis and LTO](#4.3).

Sources: [gcc/cgraph.h:108-159](), [gcc/ipa-cp.cc:23-52]()

## Static Analyzer (#4.4)

The GCC Static Analyzer (`-fanalyzer`) is an interprocedural pass that performs symbolic execution over an exploded graph using a region-model memory abstraction. It tracks state machines to detect resource leaks, use-after-free conditions, and security issues, emitting diagnostic reports in formats like SARIF and HTML.

For details on the analysis framework and bug-detection state machines, see [Static Analyzer](#4.4).

Sources: [gcc/ipa-prop.cc:76-123]()

## OpenMP/OpenACC Lowering and Bit-Precise Types (#4.5)

This subsystem handles the middle-end lowering of parallel regions (OpenMP and OpenACC) via lowering and expansion passes (`omp-low.cc`, `omp-expand.cc`), as well as processing for bit-precise integer types (`_BitInt`) and sanitizer instrumentation.

For details on accelerator offloading lowering and bit-precise type support, see [OpenMP/OpenACC Lowering and Bit-Precise Types](#4.5).

Sources: [gcc/tree-ssa-ccp.cc:22-49]()

## Pattern Matching and Simplification

A significant portion of middle-end logic is defined in `match.pd`, a Domain Specific Language (DSL) for algebraic simplifications shared between GENERIC and GIMPLE folding.

### match.pd and genmatch
The `genmatch` tool consumes `match.pd` to generate `gimple-match.cc` and `generic-match.cc`. These files contain optimized decision trees for statement folding, statement simplification, and bit-manipulation rewriting.

```mermaid
graph TD
    subgraph "DSL Definition Space"
        MPD["match.pd<br/>(Algebraic Rules)"]
    end

    subgraph "Code Entity Generation Space"
        GM["genmatch<br/>(Code Generator)"]
        GMC["gimple-match.cc<br/>(Generated C++ Matcher)"]
    end

    subgraph "Execution Space"
        GF["gimple_fold_stmt<br/>(gimple-fold.cc)"]
        CCP["execute_init_ccp<br/>(tree-ssa-ccp.cc)"]
    end

        MPD --> GM
        GM --> GMC
        GMC --> GF
        GMC --> CCP
```
Sources: [gcc/match.pd:1-43](), [gcc/gimple-fold.cc:1-19](), [gcc/fold-const.cc:28-41]()

## Key Data Structures and Entities

| Optimization Concept | Primary Code Entity | File Location |
| :--- | :--- | :--- |
| **Call Graph Node** | `cgraph_node` | [gcc/cgraph.h:172-182]() |
| **SSA Lattice** | `ccp_prop_value_t` | [gcc/tree-ssa-ccp.cc:169-182]() |
| **Constant Folder** | `fold` | [gcc/fold-const.cc:28-41]() |
| **Forward Propagator** | `pass_forwprop` | [gcc/tree-ssa-forwprop.cc:1-18]() |
| **IPA Jump Function** | `ipa_jump_func` | [gcc/ipa-prop.h:100-140]() |

### Subsystem and Code Entity Architecture

```mermaid
graph BT
    subgraph "SymbolTableEntitySpace"
        TN["toplevel_node"]
        SN["symtab_node<br/>(cgraph.h:135)"]
        CN["cgraph_node<br/>(cgraph.h:172)"]
    end

    subgraph "OptimizationExecutionSpace"
        IPA["ipcp_driver<br/>(ipa-cp.cc)"]
        FWP["pass_forwprop<br/>(tree-ssa-forwprop.cc)"]
        FOLD["gimple_fold_stmt<br/>(gimple-fold.cc)"]
    end

        CN -->|inherits| SN
        SN -->|inherits| TN
        IPA -->|analyzes| CN
        FWP -->|uses| FOLD
        FOLD -->|invokes| GMC["gimple-match.cc"]
```
Sources: [gcc/cgraph.h:110-182](), [gcc/ipa-cp.cc:1-23](), [gcc/gimple-fold.cc:1-19]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page PHI Node Optimization, Threading, and If-Conversion · fetched 2026-11-17 -->

# PHI Node Optimization, Threading, and If-Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/c-family/c-indentation.h](gcc/c-family/c-indentation.h)
- [gcc/cfgloop.cc](gcc/cfgloop.cc)
- [gcc/cfgloop.h](gcc/cfgloop.h)
- [gcc/cp/g++spec.cc](gcc/cp/g++spec.cc)
- [gcc/cp/lang-specs.h](gcc/cp/lang-specs.h)
- [gcc/doc/sourcebuild.texi](gcc/doc/sourcebuild.texi)
- [gcc/ifcvt.cc](gcc/ifcvt.cc)
- [gcc/testsuite/g++.dg/eh/unwind-direct.C](gcc/testsuite/g++.dg/eh/unwind-direct.C)
- [gcc/testsuite/g++.dg/modules/modules.exp](gcc/testsuite/g++.dg/modules/modules.exp)
- [gcc/testsuite/g++.dg/pr93195a.C](gcc/testsuite/g++.dg/pr93195a.C)
- [gcc/testsuite/g++.dg/torture/pr101373.C](gcc/testsuite/g++.dg/torture/pr101373.C)
- [gcc/testsuite/g++.dg/tree-ssa/noncall-store-1.C](gcc/testsuite/g++.dg/tree-ssa/noncall-store-1.C)
- [gcc/testsuite/gcc.c-torture/execute/ifcvt-diamond-1.c](gcc/testsuite/gcc.c-torture/execute/ifcvt-diamond-1.c)
- [gcc/testsuite/gcc.dg-selftests/dg-final.exp](gcc/testsuite/gcc.dg-selftests/dg-final.exp)
- [gcc/testsuite/gcc.dg/licm-self-write-partial-alias.c](gcc/testsuite/gcc.dg/licm-self-write-partial-alias.c)
- [gcc/testsuite/gcc.dg/lto/README](gcc/testsuite/gcc.dg/lto/README)
- [gcc/testsuite/gcc.dg/pr110729.c](gcc/testsuite/gcc.dg/pr110729.c)
- [gcc/testsuite/gcc.dg/pr89737.c](gcc/testsuite/gcc.dg/pr89737.c)
- [gcc/testsuite/gcc.dg/torture/pr123061.c](gcc/testsuite/gcc.dg/torture/pr123061.c)
- [gcc/testsuite/gcc.dg/torture/pr123636.c](gcc/testsuite/gcc.dg/torture/pr123636.c)
- [gcc/testsuite/gcc.dg/torture/pr125250.c](gcc/testsuite/gcc.dg/torture/pr125250.c)
- [gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-1.c](gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-2.c](gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-3.c](gcc/testsuite/gcc.dg/tree-ssa/backthread-computed-goto-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-1.c](gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-2.c](gcc/testsuite/gcc.dg/tree-ssa/dom-jump-threading-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-vect-1.c](gcc/testsuite/gcc.dg/tree-ssa/factor_op_phi-load-vect-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/loop-im-shift-1.c](gcc/testsuite/gcc.dg/tree-ssa/loop-im-shift-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-1.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-2.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-3.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-5.c](gcc/testsuite/gcc.dg/tree-ssa/phi_on_compare-5.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr127661.c](gcc/testsuite/gcc.dg/tree-ssa/pr127661.c)
- [gcc/testsuite/gcc.dg/tree-ssa/predcom-7.c](gcc/testsuite/gcc.dg/tree-ssa/predcom-7.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-1.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-3.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-4.c](gcc/testsuite/gcc.dg/tree-ssa/scc-diamond-4.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-2.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-3.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-4.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-4.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-5.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-dom-simplify-5.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-ifcombine-7a.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-ifcombine-7a.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-lim-26.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-lim-26.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-23.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-23.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-24.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-24.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-25.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-25.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-26.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-26.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-abnormal-phi-1.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-abnormal-phi-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-abnormal-phi-2.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-thread-abnormal-phi-2.c)
- [gcc/testsuite/gcc.dg/vect/vect-licm-hoist-1.c](gcc/testsuite/gcc.dg/vect/vect-licm-hoist-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-licm-hoist-2.c](gcc/testsuite/gcc.dg/vect/vect-licm-hoist-2.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_10.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_10.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_2.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_2.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_3.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_3.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_4.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_4.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_5.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_5.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_6.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_6.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_7.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_7.c)
- [gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_9.c](gcc/testsuite/gcc.target/aarch64/ifcvt_multiple_sets_diamond_9.c)
- [gcc/testsuite/gcc.target/aarch64/scc-diamond-2.c](gcc/testsuite/gcc.target/aarch64/scc-diamond-2.c)
- [gcc/testsuite/gcc.target/arm/lto/pr61123-enum-size_0.c](gcc/testsuite/gcc.target/arm/lto/pr61123-enum-size_0.c)
- [gcc/testsuite/gcc.target/i386/ifcvt-multiple-sets-diamond-1.c](gcc/testsuite/gcc.target/i386/ifcvt-multiple-sets-diamond-1.c)
- [gcc/testsuite/gcc.target/i386/pr120881-2a.c](gcc/testsuite/gcc.target/i386/pr120881-2a.c)
- [gcc/testsuite/gcc.target/i386/pr126521.c](gcc/testsuite/gcc.target/i386/pr126521.c)
- [gcc/testsuite/gcc.target/riscv/pr122769.c](gcc/testsuite/gcc.target/riscv/pr122769.c)
- [gcc/testsuite/gcc.target/riscv/pr123322.c](gcc/testsuite/gcc.target/riscv/pr123322.c)
- [gcc/testsuite/gcc.target/riscv/pr127423.c](gcc/testsuite/gcc.target/riscv/pr127423.c)
- [gcc/testsuite/gcc.target/riscv/zicond-conditional-add-extend.c](gcc/testsuite/gcc.target/riscv/zicond-conditional-add-extend.c)
- [gcc/testsuite/gcc.target/sparc/cbcond-trap-1.c](gcc/testsuite/gcc.target/sparc/cbcond-trap-1.c)
- [gcc/testsuite/gfortran.dg/unconstrained_commons.f](gcc/testsuite/gfortran.dg/unconstrained_commons.f)
- [gcc/testsuite/lib/et-static.def](gcc/testsuite/lib/et-static.def)
- [gcc/testsuite/lib/lto.exp](gcc/testsuite/lib/lto.exp)
- [gcc/tree-ssa-dom.cc](gcc/tree-ssa-dom.cc)
- [gcc/tree-ssa-loop-im.cc](gcc/tree-ssa-loop-im.cc)
- [gcc/tree-ssa-phiopt.cc](gcc/tree-ssa-phiopt.cc)
- [gcc/tree-ssa-scopedtables.cc](gcc/tree-ssa-scopedtables.cc)
- [gcc/tree-ssa-scopedtables.h](gcc/tree-ssa-scopedtables.h)
- [gcc/tree-ssa-threadbackward.cc](gcc/tree-ssa-threadbackward.cc)
- [gcc/tree-ssa-threadupdate.cc](gcc/tree-ssa-threadupdate.cc)
- [gcc/tree-ssa-threadupdate.h](gcc/tree-ssa-threadupdate.h)
- [libstdc++-v3/testsuite/libstdc++-prettyprinters/prettyprinters.exp](libstdc++-v3/testsuite/libstdc++-prettyprinters/prettyprinters.exp)

</details>



## Purpose and Scope

This page covers the core middle-end optimization subsystems responsible for eliminating control flow and simplifying code structures on GIMPLE SSA and RTL representations:
1. **PHI Node Optimization and Factorization** (`tree-ssa-phiopt.cc`) — Simplifies PHI nodes by converting conditional blocks into straightline code or factoring common operations out of branches [gcc/tree-ssa-phiopt.cc:1-18]().
2. **Dominator Optimizations** (`tree-ssa-dom.cc`, `tree-ssa-scopedtables.cc`) — Exploits dominator relationships to propagate equivalences, simplify conditional expressions, and optimize expressions via scoped hash tables [gcc/tree-ssa-dom.cc:1-55](), [gcc/tree-ssa-scopedtables.cc:41-80]().
3. **SSA Jump Threading** (`tree-ssa-threadbackward.cc`, `tree-ssa-threadupdate.cc`) — Redirects incoming edges past redundant conditional tests and updates the CFG/SSA graph [gcc/tree-ssa-threadbackward.cc:1-58](), [gcc/tree-ssa-threadupdate.cc:40-88]().
4. **If-Conversion** (`ifcvt.cc`) — Eliminates conditional branches by transforming them into conditional execution or branchless selection sequences [gcc/ifcvt.cc:1-75]().

**Sources:** [gcc/ifcvt.cc:1-75](), [gcc/tree-ssa-dom.cc:1-55](), [gcc/tree-ssa-phiopt.cc:1-18](), [gcc/tree-ssa-scopedtables.cc:41-80](), [gcc/tree-ssa-threadbackward.cc:1-58](), [gcc/tree-ssa-threadupdate.cc:40-88]()

---

## 1. PHI Node Simplification and Factorization

The PHI optimization pass (`tree-ssa-phiopt.cc`) inspects basic blocks containing PHI nodes that merge two or more incoming control flow paths. It attempts to eliminate the conditional test entirely by transforming the merge into a direct conditional assignment or factoring out redundant subexpressions [gcc/tree-ssa-phiopt.cc:1-18]().

### Key Functions and Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space: tree-ssa-phiopt.cc"
        PHIOPT["execute_tree_ssa_phiopt()"] --> SINGLE["single_non_singleton_phi_for_edges()"]
        SINGLE --> REPLACE["replace_phi_edge_with_variable()"]
        PHIOPT --> FACTOR["factor_out_conditional_operation()"]
        REPLACE --> RANGE["duplicate_ssa_name_range_info()"]
    end

    subgraph "Natural Language Space"
        PHIOPT -->|Identifies| MERGE["Basic Block Merge Points"]
        REPLACE -->|Eliminates| COND["Conditional Branch & Empty Block"]
        FACTOR -->|Hoists| OP["Common Operations Out of Branches"]
    end
```
*Diagram 1: Bridging natural language PHI optimizations to code entities in `tree-ssa-phiopt.cc`.*

**Sources:** [gcc/tree-ssa-phiopt.cc:59-87](), [gcc/tree-ssa-phiopt.cc:88-128](), [gcc/tree-ssa-phiopt.cc:225-230]()

### Edge Replacement and Range Preservation
When `replace_phi_edge_with_variable()` replaces a target PHI argument with a new tree variable, it verifies that the defining statement resides in the conditional block and duplicates range information if the PHI is the sole setter of the target variable [gcc/tree-ssa-phiopt.cc:88-128]().

**Sources:** [gcc/tree-ssa-phiopt.cc:88-176]()

---

## 2. Dominator Optimizations and Scoped Tables

The dominator optimization pass (`tree-ssa-dom.cc`) uses a dominator tree walk combined with scoped expression hash tables (`avail_exprs_stack` in `tree-ssa-scopedtables.cc`) to perform constant propagation, copy propagation, and expression simplification [gcc/tree-ssa-dom.cc:1-55](), [gcc/tree-ssa-scopedtables.cc:41-80]().

### Scoped Table Management

```mermaid
graph TD
    subgraph "Code Entity Space: tree-ssa-scopedtables.cc"
        STACK["avail_exprs_stack"] --> PUSH["record_expr()"]
        STACK --> POP["pop_to_marker()"]
        STACK --> LKUP["lookup_avail_expr()"]
        LKUP --> HASH["m_avail_exprs->find_slot()"]
    end

    subgraph "Control Flow Scoping"
        ENTER["Enter Dominator BB"] --> MARK["Push Unwind Marker"]
        PROCESS["Process Statements & Edges"] --> QUERY["Lookup Available Expressions"]
        LEAVE["Exit Dominator BB"] --> UNWIND["Pop to Marker & Restore Table"]
    end
```
*Diagram 2: Scoped expression stack management bridging traversal state to hash table slots.*

**Sources:** [gcc/tree-ssa-dom.cc:65-87](), [gcc/tree-ssa-scopedtables.cc:48-122]()

### Equivalence Derivation
Edge traversals generate `edge_info` instances that record simple LHS = RHS equivalences and conditional equivalences [gcc/tree-ssa-dom.cc:65-87](). The `edge_info::derive_equivalences()` method walks use-def chains recursively (bounded by a recursion limit) to discover additional bitwise and relational constraints (e.g., extracting zero values from bitwise OR results) [gcc/tree-ssa-dom.cc:153-207]().

**Sources:** [gcc/tree-ssa-dom.cc:65-186]()

---

## 3. SSA Jump Threading

Jump threading (`tree-ssa-threadbackward.cc` and `tree-ssa-threadupdate.cc`) identifies paths through the CFG where a conditional branch's outcome is already known based on earlier tests along the path. It reroutes incoming edges directly to the ultimate destination, bypassing intermediate conditional blocks [gcc/tree-ssa-threadbackward.cc:1-58](), [gcc/tree-ssa-threadupdate.cc:40-88]().

### Back-Threader Profitability and Architecture

The backward threader uses the `back_threader_profitability` class to accumulate instruction costs along a speculative path and decide whether code duplication is justified [gcc/tree-ssa-threadbackward.cc:59-113]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        BT["back_threader"] --> PROF["back_threader_profitability"]
        PROF --> PUSH["push_bb()"]
        PROF --> ACC["account_bb()"]
        BT --> REG["back_threader_registry::register_path()"]
        REG --> UPD["jt_path_registry"]
        UPD --> UPD_CFG["thread_through_all_blocks()"]
    end
```

**Sources:** [gcc/tree-ssa-threadbackward.cc:53-113](), [gcc/tree-ssa-threadupdate.cc:143-190]()

### CFG and SSA Graph Updates
When `thread_through_all_blocks()` modifies the CFG (`tree-ssa-threadupdate.cc`), it duplicates intermediate basic blocks (e.g., creating `B'` for block `B`), redirects incoming edges, updates PHI nodes in destination blocks, and rewrites SSA variables for the duplicated regions [gcc/tree-ssa-threadupdate.cc:40-88]().

**Sources:** [gcc/tree-ssa-threadupdate.cc:40-142]()

---

## 4. If-Conversion (GIMPLE and RTL)

If-conversion removes control flow branches by transforming conditional jumps into predicated execution or conditional select instructions (`COND_EXPR` on GIMPLE, conditional move or predicated instructions on RTL).

### RTL If-Conversion Phases (`ifcvt.cc`)
RTL if-conversion runs at three distinct compiler stages, controlled by `ifcvt_phase` [gcc/ifcvt.cc:64-75]():
1. **`ce1` (`IFCVT_BEFORE_COMBINE`)**: Runs before the combine pass, performing conditional execution and basic block merging.
2. **`ce2` (`IFCVT_AFTER_COMBINE`)**: Runs after combine.
3. **`ce3` (`IFCVT_AFTER_RELOAD`)**: Runs after register allocation (reload).

The cost model evaluates whether speculatively executing instructions from a conditional block is profitable using `cheap_bb_rtx_cost_p()`, which scales instruction costs by branch probabilities and target cost limits [gcc/ifcvt.cc:133-203]().

**Sources:** [gcc/ifcvt.cc:50-76](), [gcc/ifcvt.cc:133-203]()

---

## 5. Summary of Optimization Interactions

| Pass / Subsystem | Source File(s) | Primary IR | Goal |
| :--- | :--- | :--- | :--- |
| **PHI Optimization** | `tree-ssa-phiopt.cc` | GIMPLE SSA | Eliminate PHI nodes and conditional blocks via direct select or operation factoring [gcc/tree-ssa-phiopt.cc:1-18](). |
| **Dominator Opts** | `tree-ssa-dom.cc`, `tree-ssa-scopedtables.cc` | GIMPLE SSA | Propagate edge equivalences and fold redundant expressions using scoped tables [gcc/tree-ssa-dom.cc:1-55](), [gcc/tree-ssa-scopedtables.cc:41-80](). |
| **Jump Threading** | `tree-ssa-threadbackward.cc`, `tree-ssa-threadupdate.cc` | GIMPLE SSA | Bypass redundant conditional tests by redirecting incoming edges [gcc/tree-ssa-threadbackward.cc:1-58](), [gcc/tree-ssa-threadupdate.cc:40-88](). |
| **If-Conversion** | `ifcvt.cc` | RTL | Eliminate branches via conditional execution or speculative instruction scheduling [gcc/ifcvt.cc:1-75](). |

**Sources:** [gcc/ifcvt.cc:1-75](), [gcc/tree-ssa-dom.cc:1-55](), [gcc/tree-ssa-phiopt.cc:1-18](), [gcc/tree-ssa-scopedtables.cc:41-80](), [gcc/tree-ssa-threadbackward.cc:1-58](), [gcc/tree-ssa-threadupdate.cc:40-88]()

---


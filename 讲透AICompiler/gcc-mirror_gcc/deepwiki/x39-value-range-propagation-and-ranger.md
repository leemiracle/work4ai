<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Value Range Propagation and Ranger · fetched 2026-11-17 -->

# Value Range Propagation and Ranger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/dbgcnt.def](gcc/dbgcnt.def)
- [gcc/flag-types.h](gcc/flag-types.h)
- [gcc/gimple-range-cache.cc](gcc/gimple-range-cache.cc)
- [gcc/gimple-range-cache.h](gcc/gimple-range-cache.h)
- [gcc/gimple-range-edge.cc](gcc/gimple-range-edge.cc)
- [gcc/gimple-range-fold.cc](gcc/gimple-range-fold.cc)
- [gcc/gimple-range-fold.h](gcc/gimple-range-fold.h)
- [gcc/gimple-range-gori.cc](gcc/gimple-range-gori.cc)
- [gcc/gimple-range-gori.h](gcc/gimple-range-gori.h)
- [gcc/gimple-range-infer.cc](gcc/gimple-range-infer.cc)
- [gcc/gimple-range-infer.h](gcc/gimple-range-infer.h)
- [gcc/gimple-range-op.cc](gcc/gimple-range-op.cc)
- [gcc/gimple-range-op.h](gcc/gimple-range-op.h)
- [gcc/gimple-range-path.cc](gcc/gimple-range-path.cc)
- [gcc/gimple-range-path.h](gcc/gimple-range-path.h)
- [gcc/gimple-range.cc](gcc/gimple-range.cc)
- [gcc/gimple-range.h](gcc/gimple-range.h)
- [gcc/gimple-ssa-isolate-paths.cc](gcc/gimple-ssa-isolate-paths.cc)
- [gcc/range-op-float.cc](gcc/range-op-float.cc)
- [gcc/range-op-mixed.h](gcc/range-op-mixed.h)
- [gcc/range-op-ptr.cc](gcc/range-op-ptr.cc)
- [gcc/range-op.cc](gcc/range-op.cc)
- [gcc/range-op.h](gcc/range-op.h)
- [gcc/testsuite/g++.dg/opt/pr94589-6.C](gcc/testsuite/g++.dg/opt/pr94589-6.C)
- [gcc/testsuite/g++.dg/pr126531.C](gcc/testsuite/g++.dg/pr126531.C)
- [gcc/testsuite/g++.dg/pr127729.C](gcc/testsuite/g++.dg/pr127729.C)
- [gcc/testsuite/g++.dg/torture/pr116120-2.C](gcc/testsuite/g++.dg/torture/pr116120-2.C)
- [gcc/testsuite/g++.dg/tree-ssa/vrp-from-cst-agg-1.C](gcc/testsuite/g++.dg/tree-ssa/vrp-from-cst-agg-1.C)
- [gcc/testsuite/gcc.c-torture/execute/20190901-1.c](gcc/testsuite/gcc.c-torture/execute/20190901-1.c)
- [gcc/testsuite/gcc.c-torture/execute/builtins/strncat-chk.c](gcc/testsuite/gcc.c-torture/execute/builtins/strncat-chk.c)
- [gcc/testsuite/gcc.c-torture/execute/pr123978.c](gcc/testsuite/gcc.c-torture/execute/pr123978.c)
- [gcc/testsuite/gcc.dg/Wreturn-local-addr-9.c](gcc/testsuite/gcc.dg/Wreturn-local-addr-9.c)
- [gcc/testsuite/gcc.dg/ipa/vrp-from-cst-agg-1.c](gcc/testsuite/gcc.dg/ipa/vrp-from-cst-agg-1.c)
- [gcc/testsuite/gcc.dg/loop-unswitch-19.c](gcc/testsuite/gcc.dg/loop-unswitch-19.c)
- [gcc/testsuite/gcc.dg/pr108447.c](gcc/testsuite/gcc.dg/pr108447.c)
- [gcc/testsuite/gcc.dg/pr113632.c](gcc/testsuite/gcc.dg/pr113632.c)
- [gcc/testsuite/gcc.dg/pr120560.c](gcc/testsuite/gcc.dg/pr120560.c)
- [gcc/testsuite/gcc.dg/pr122898.c](gcc/testsuite/gcc.dg/pr122898.c)
- [gcc/testsuite/gcc.dg/pr123205.c](gcc/testsuite/gcc.dg/pr123205.c)
- [gcc/testsuite/gcc.dg/pr123300.c](gcc/testsuite/gcc.dg/pr123300.c)
- [gcc/testsuite/gcc.dg/pr123314.c](gcc/testsuite/gcc.dg/pr123314.c)
- [gcc/testsuite/gcc.dg/pr123431.c](gcc/testsuite/gcc.dg/pr123431.c)
- [gcc/testsuite/gcc.dg/pr125910.c](gcc/testsuite/gcc.dg/pr125910.c)
- [gcc/testsuite/gcc.dg/pr126110.c](gcc/testsuite/gcc.dg/pr126110.c)
- [gcc/testsuite/gcc.dg/pr126464.c](gcc/testsuite/gcc.dg/pr126464.c)
- [gcc/testsuite/gcc.dg/pr126533.c](gcc/testsuite/gcc.dg/pr126533.c)
- [gcc/testsuite/gcc.dg/pr126534.c](gcc/testsuite/gcc.dg/pr126534.c)
- [gcc/testsuite/gcc.dg/pr126536-1.c](gcc/testsuite/gcc.dg/pr126536-1.c)
- [gcc/testsuite/gcc.dg/pr126536-2.c](gcc/testsuite/gcc.dg/pr126536-2.c)
- [gcc/testsuite/gcc.dg/pr126856.c](gcc/testsuite/gcc.dg/pr126856.c)
- [gcc/testsuite/gcc.dg/pr126942.c](gcc/testsuite/gcc.dg/pr126942.c)
- [gcc/testsuite/gcc.dg/pr126999.c](gcc/testsuite/gcc.dg/pr126999.c)
- [gcc/testsuite/gcc.dg/pr127027.c](gcc/testsuite/gcc.dg/pr127027.c)
- [gcc/testsuite/gcc.dg/pr127719.c](gcc/testsuite/gcc.dg/pr127719.c)
- [gcc/testsuite/gcc.dg/pr127781.c](gcc/testsuite/gcc.dg/pr127781.c)
- [gcc/testsuite/gcc.dg/pr91191.c](gcc/testsuite/gcc.dg/pr91191.c)
- [gcc/testsuite/gcc.dg/pr94589-6.c](gcc/testsuite/gcc.dg/pr94589-6.c)
- [gcc/testsuite/gcc.dg/sinhatanh-3.c](gcc/testsuite/gcc.dg/sinhatanh-3.c)
- [gcc/testsuite/gcc.dg/torture/bitint-107.c](gcc/testsuite/gcc.dg/torture/bitint-107.c)
- [gcc/testsuite/gcc.dg/torture/pr124868.c](gcc/testsuite/gcc.dg/torture/pr124868.c)
- [gcc/testsuite/gcc.dg/torture/pr125953.c](gcc/testsuite/gcc.dg/torture/pr125953.c)
- [gcc/testsuite/gcc.dg/torture/pr126464.c](gcc/testsuite/gcc.dg/torture/pr126464.c)
- [gcc/testsuite/gcc.dg/torture/pr126549.c](gcc/testsuite/gcc.dg/torture/pr126549.c)
- [gcc/testsuite/gcc.dg/torture/pr126576.c](gcc/testsuite/gcc.dg/torture/pr126576.c)
- [gcc/testsuite/gcc.dg/torture/pr126658.c](gcc/testsuite/gcc.dg/torture/pr126658.c)
- [gcc/testsuite/gcc.dg/torture/pr126997.c](gcc/testsuite/gcc.dg/torture/pr126997.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ceil-1.c](gcc/testsuite/gcc.dg/tree-ssa/ceil-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/phi-opt-52.c](gcc/testsuite/gcc.dg/tree-ssa/phi-opt-52.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr126637.c](gcc/testsuite/gcc.dg/tree-ssa/pr126637.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr126743.c](gcc/testsuite/gcc.dg/tree-ssa/pr126743.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-and-or-relation-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-and-or-relation-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-float-14.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-float-14.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-float-subrange-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-float-subrange-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-10.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-10.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-11.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-11.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-12.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-12.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-13.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-13.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-2.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-3.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-3.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-4.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-4.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-5.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-5.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-6.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-6.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-8.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-8.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-9.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-from-cst-agg-9.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-le-ge-relation-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-le-ge-relation-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-minus-relation-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-minus-relation-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-mult-nonneg-1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-mult-nonneg-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-mult-nonneg-2.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-mult-nonneg-2.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-rel1.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-rel1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/vrp-rel2.c](gcc/testsuite/gcc.dg/tree-ssa/vrp-rel2.c)
- [gcc/testsuite/gnat.dg/opt111.adb](gcc/testsuite/gnat.dg/opt111.adb)
- [gcc/tree-ssa-loop-unswitch.cc](gcc/tree-ssa-loop-unswitch.cc)
- [gcc/tree-ssanames.cc](gcc/tree-ssanames.cc)
- [gcc/tree-vrp.cc](gcc/tree-vrp.cc)
- [gcc/tree-vrp.h](gcc/tree-vrp.h)
- [gcc/ubsan.cc](gcc/ubsan.cc)
- [gcc/value-query.cc](gcc/value-query.cc)
- [gcc/value-query.h](gcc/value-query.h)
- [gcc/value-range-pretty-print.cc](gcc/value-range-pretty-print.cc)
- [gcc/value-range-pretty-print.h](gcc/value-range-pretty-print.h)
- [gcc/value-range-storage.cc](gcc/value-range-storage.cc)
- [gcc/value-range-storage.h](gcc/value-range-storage.h)
- [gcc/value-range.cc](gcc/value-range.cc)
- [gcc/value-range.h](gcc/value-range.h)
- [gcc/value-relation.cc](gcc/value-relation.cc)
- [gcc/value-relation.h](gcc/value-relation.h)
- [gcc/vr-values.cc](gcc/vr-values.cc)
- [gcc/wide-int.h](gcc/wide-int.h)

</details>



This page details GCC's on-demand range infrastructure ("Ranger") and Value Range Propagation (VRP). It covers the representation of value ranges via `vrange` subclasses (`irange`, `prange`, `frange`), range operators and dispatch tables (`range_op_handler`), relational reasoning via relation oracle classes (`relation_oracle`), caching mechanisms (`ranger_cache`), and global query APIs (`range_query`, `gimple_ranger`).

## Value-Range Representation

Value ranges are represented abstractly by the `vrange` base class (`[gcc/value-range.h:87-131]()`). Unlike older fixed-representation VRP engines, GCC's modern range infrastructure supports multiple value types via specialized subclasses:
- `irange`: Represents integer ranges using a pair-based representation.
- `prange`: Represents pointer ranges.
- `frange`: Represents floating-point ranges (including support for NaN states and sign tracking).

Each range object is tagged with an enum `value_range_kind` (`[gcc/value-range.h:28-42]()`), indicating whether the range is `VR_UNDEFINED`, `VR_VARYING`, `VR_RANGE`, `VR_ANTI_RANGE`, or `VR_NAN`. The discriminator `value_range_discriminator` (`[gcc/value-range.h:46-56]()`) identifies the concrete subclass type.

Bit-level precision and known-bit masks are maintained via `irange_bitmask` (`[gcc/value-range.h:151-180]()`), which tracks known zero/one bits and computes bounds from bitmasks (`[gcc/value-range.cc:40-59]()`, `[gcc/value-range.cc:65-147]`). Storage management for caching and SSA global ranges is handled by `vrange_allocator` and `vrange_storage` (`[gcc/value-range-storage.h:82-154]()`).

Diagram 1: Value Range Class Hierarchy and Storage Entities
```mermaid
graph TD
    subgraph "Code Entity Space"
      V["vrange (gcc/value-range.h)"] --> I["irange"]
      V --> P["prange"]
      V --> F["frange"]
      VS["vrange_storage (gcc/value-range-storage.h)"] --> IS["irange_storage"]
      VS --> PS["prange_storage"]
      VS --> FS["frange_storage"]
      BM["irange_bitmask (gcc/value-range.h)"]
    end
    subgraph "Natural Language Space"
      V_DESC["Abstract Range Base"] --> I_DESC["Integer Subsets"]
      V_DESC --> P_DESC["Pointer Subsets"]
      V_DESC --> F_DESC["Floating-Point Subsets"]
    end
    V -.-> BM
```
Sources: `[gcc/value-range.h:87-131]()`, `[gcc/value-range-storage.h:82-154]()`, `[gcc/value-range.cc:40-147]()`.

## Range-Op Operator Tables and Handlers

To compute the result of operations on value ranges, GCC uses `range_operator` and `range_op_handler` (`[gcc/range-op.cc:124-156]()`). The global `range_op_table` maps GIMPLE tree codes (`EQ_EXPR`, `PLUS_EXPR`, `MULT_EXPR`, etc.) to specific range operators (`[gcc/range-op.cc:78-116]()`).

When folding a statement or evaluating operand relations, `range_op_handler` dispatches to the appropriate operation implementation supporting mixed types (integral, pointer, and floating-point arithmetic) (`[gcc/range-op.cc:187-195]()`, `[gcc/range-op-float.cc:53-138]()`).

Diagram 2: Range Operation Dispatch and Execution Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
      STMT["GIMPLE Tree Code"] --> ROH["range_op_handler (gcc/range-op.cc)"]
      ROH --> TAB["range_op_table"]
      TAB --> OP["range_operator (fold_range / op1_range)"]
      OP --> RV["vrange Result"]
    end
```
Sources: `[gcc/range-op.cc:78-195]()`, `[gcc/range-op-float.cc:53-138]()`.

## Relation Oracles and Relational Processing

Relational processing allows the compiler to deduce relationships between different `SSA_NAME`s (such as `a < b` or `a == b`) across basic blocks and control flow edges. This is managed by the `relation_oracle` class hierarchy (`[gcc/value-relation.h:97-137]()`).

- `relation_kind`: Defines comparison codes like `VREL_EQ`, `VREL_NE`, `VREL_LT`, `VREL_LE`, `VREL_GT`, `VREL_GE`, and partial equivalences (`VREL_PE8` through `VREL_PE64`) (`[gcc/value-relation.h:63-78]()`).
- Table-driven operations: `relation_intersect` and `relation_union` combine and narrow relation constraints (`[gcc/value-relation.cc:80-176]()`).
- `equiv_oracle`: Tracks equivalency sets across basic blocks using dominator trees (`[gcc/value-relation.h:168-173]()`).

Sources: `[gcc/value-relation.cc:35-176]()`, `[gcc/value-relation.h:63-173]()`.

## Range Caches and Block Ranges

The ranger infrastructure relies on caching to prevent redundant calculations during on-demand queries. The caching layer is implemented in `[gcc/gimple-range-cache.cc:45-230]`.

- `ssa_block_ranges`: Abstract API for storing ranges per basic block for an `SSA_NAME`.
- `sbr_vector`: Implements a linear vector indexed by basic block numbers (`[gcc/gimple-range-cache.cc:79-186]()`).
- `sbr_lazy_vector`: Optimizes memory usage by utilizing sparse bitmaps (`[gcc/gimple-range-cache.cc:191-230]()`).

Sources: `[gcc/gimple-range-cache.cc:45-230]()`.

## VRP and Query Infrastructure

Global and on-demand queries are unified under the `range_query` interface (`[gcc/value-query.cc:63-120]()`). Subclasses such as `gimple_ranger` provide on-demand backward and forward range calculations.

Value Range Propagation (VRP) passes use this infrastructure alongside `remove_unreachable` (`[gcc/tree-vrp.cc:86-135]()`) to detect dead control flow paths (such as `__builtin_unreachable()`), prune unreachable edges, and update global `SSA_NAME` range info via `range_info_set_range` (`[gcc/tree-ssanames.cc:76-140]()`).

Sources: `[gcc/tree-vrp.cc:86-135]()`, `[gcc/value-query.cc:63-120]()`, `[gcc/tree-ssanames.cc:76-140]()`.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 7 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [compiler/rustc_const_eval/src/util/type_name.rs](compiler/rustc_const_eval/src/util/type_name.rs)
- [compiler/rustc_driver_impl/src/args.rs](compiler/rustc_driver_impl/src/args.rs)
- [compiler/rustc_hir/src/def.rs](compiler/rustc_hir/src/def.rs)
- [compiler/rustc_infer/src/infer/relate/higher_ranked.rs](compiler/rustc_infer/src/infer/relate/higher_ranked.rs)
- [compiler/rustc_macros/src/query.rs](compiler/rustc_macros/src/query.rs)
- [compiler/rustc_metadata/src/creader.rs](compiler/rustc_metadata/src/creader.rs)
- [compiler/rustc_metadata/src/locator.rs](compiler/rustc_metadata/src/locator.rs)
- [compiler/rustc_metadata/src/rmeta/decoder.rs](compiler/rustc_metadata/src/rmeta/decoder.rs)
- [compiler/rustc_metadata/src/rmeta/decoder/cstore_impl.rs](compiler/rustc_metadata/src/rmeta/decoder/cstore_impl.rs)
- [compiler/rustc_metadata/src/rmeta/encoder.rs](compiler/rustc_metadata/src/rmeta/encoder.rs)
- [compiler/rustc_metadata/src/rmeta/mod.rs](compiler/rustc_metadata/src/rmeta/mod.rs)
- [compiler/rustc_metadata/src/rmeta/parameterized.rs](compiler/rustc_metadata/src/rmeta/parameterized.rs)
- [compiler/rustc_metadata/src/rmeta/table.rs](compiler/rustc_metadata/src/rmeta/table.rs)
- [compiler/rustc_middle/src/queries.rs](compiler/rustc_middle/src/queries.rs)
- [compiler/rustc_middle/src/query/arena_cached.rs](compiler/rustc_middle/src/query/arena_cached.rs)
- [compiler/rustc_middle/src/query/erase.rs](compiler/rustc_middle/src/query/erase.rs)
- [compiler/rustc_middle/src/query/keys.rs](compiler/rustc_middle/src/query/keys.rs)
- [compiler/rustc_middle/src/query/mod.rs](compiler/rustc_middle/src/query/mod.rs)
- [compiler/rustc_middle/src/query/modifiers.rs](compiler/rustc_middle/src/query/modifiers.rs)
- [compiler/rustc_middle/src/ty/consts.rs](compiler/rustc_middle/src/ty/consts.rs)
- [compiler/rustc_middle/src/ty/context.rs](compiler/rustc_middle/src/ty/context.rs)
- [compiler/rustc_middle/src/ty/context/impl_interner.rs](compiler/rustc_middle/src/ty/context/impl_interner.rs)
- [compiler/rustc_middle/src/ty/error.rs](compiler/rustc_middle/src/ty/error.rs)
- [compiler/rustc_middle/src/ty/fold.rs](compiler/rustc_middle/src/ty/fold.rs)
- [compiler/rustc_middle/src/ty/mod.rs](compiler/rustc_middle/src/ty/mod.rs)
- [compiler/rustc_middle/src/ty/predicate.rs](compiler/rustc_middle/src/ty/predicate.rs)
- [compiler/rustc_middle/src/ty/print/mod.rs](compiler/rustc_middle/src/ty/print/mod.rs)
- [compiler/rustc_middle/src/ty/print/pretty.rs](compiler/rustc_middle/src/ty/print/pretty.rs)
- [compiler/rustc_middle/src/ty/region.rs](compiler/rustc_middle/src/ty/region.rs)
- [compiler/rustc_middle/src/ty/structural_impls.rs](compiler/rustc_middle/src/ty/structural_impls.rs)
- [compiler/rustc_middle/src/ty/sty.rs](compiler/rustc_middle/src/ty/sty.rs)
- [compiler/rustc_middle/src/ty/visit.rs](compiler/rustc_middle/src/ty/visit.rs)
- [compiler/rustc_next_trait_solver/src/canonical/canonicalizer.rs](compiler/rustc_next_trait_solver/src/canonical/canonicalizer.rs)
- [compiler/rustc_next_trait_solver/src/canonical/mod.rs](compiler/rustc_next_trait_solver/src/canonical/mod.rs)
- [compiler/rustc_sanitizers/src/cfi/typeid/itanium_cxx_abi/encode.rs](compiler/rustc_sanitizers/src/cfi/typeid/itanium_cxx_abi/encode.rs)
- [compiler/rustc_sanitizers/src/cfi/typeid/itanium_cxx_abi/transform.rs](compiler/rustc_sanitizers/src/cfi/typeid/itanium_cxx_abi/transform.rs)
- [compiler/rustc_session/src/filesearch.rs](compiler/rustc_session/src/filesearch.rs)
- [compiler/rustc_session/src/search_paths.rs](compiler/rustc_session/src/search_paths.rs)
- [compiler/rustc_symbol_mangling/src/legacy.rs](compiler/rustc_symbol_mangling/src/legacy.rs)
- [compiler/rustc_symbol_mangling/src/v0.rs](compiler/rustc_symbol_mangling/src/v0.rs)
- [compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs](compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs)
- [compiler/rustc_trait_selection/src/error_reporting/infer/note_and_explain.rs](compiler/rustc_trait_selection/src/error_reporting/infer/note_and_explain.rs)
- [compiler/rustc_trait_selection/src/error_reporting/infer/suggest.rs](compiler/rustc_trait_selection/src/error_reporting/infer/suggest.rs)
- [compiler/rustc_type_ir/src/binder.rs](compiler/rustc_type_ir/src/binder.rs)
- [compiler/rustc_type_ir/src/canonical.rs](compiler/rustc_type_ir/src/canonical.rs)
- [compiler/rustc_type_ir/src/const_kind.rs](compiler/rustc_type_ir/src/const_kind.rs)
- [compiler/rustc_type_ir/src/data_structures/delayed_map.rs](compiler/rustc_type_ir/src/data_structures/delayed_map.rs)
- [compiler/rustc_type_ir/src/error.rs](compiler/rustc_type_ir/src/error.rs)
- [compiler/rustc_type_ir/src/flags.rs](compiler/rustc_type_ir/src/flags.rs)
- [compiler/rustc_type_ir/src/fold.rs](compiler/rustc_type_ir/src/fold.rs)
- [compiler/rustc_type_ir/src/generic_visit.rs](compiler/rustc_type_ir/src/generic_visit.rs)
- [compiler/rustc_type_ir/src/inherent.rs](compiler/rustc_type_ir/src/inherent.rs)
- [compiler/rustc_type_ir/src/interner.rs](compiler/rustc_type_ir/src/interner.rs)
- [compiler/rustc_type_ir/src/ir_print.rs](compiler/rustc_type_ir/src/ir_print.rs)
- [compiler/rustc_type_ir/src/lang_items.rs](compiler/rustc_type_ir/src/lang_items.rs)
- [compiler/rustc_type_ir/src/lib.rs](compiler/rustc_type_ir/src/lib.rs)
- [compiler/rustc_type_ir/src/macros.rs](compiler/rustc_type_ir/src/macros.rs)
- [compiler/rustc_type_ir/src/predicate.rs](compiler/rustc_type_ir/src/predicate.rs)
- [compiler/rustc_type_ir/src/predicate_kind.rs](compiler/rustc_type_ir/src/predicate_kind.rs)
- [compiler/rustc_type_ir/src/region_kind.rs](compiler/rustc_type_ir/src/region_kind.rs)
- [compiler/rustc_type_ir/src/relate.rs](compiler/rustc_type_ir/src/relate.rs)
- [compiler/rustc_type_ir/src/sty/mod.rs](compiler/rustc_type_ir/src/sty/mod.rs)
- [compiler/rustc_type_ir/src/ty_kind.rs](compiler/rustc_type_ir/src/ty_kind.rs)
- [compiler/rustc_type_ir/src/ty_kind/closure.rs](compiler/rustc_type_ir/src/ty_kind/closure.rs)
- [compiler/rustc_type_ir/src/unnormalized.rs](compiler/rustc_type_ir/src/unnormalized.rs)
- [compiler/rustc_type_ir/src/visit.rs](compiler/rustc_type_ir/src/visit.rs)
- [library/alloc/src/boxed.rs](library/alloc/src/boxed.rs)
- [library/alloc/src/boxed/thin.rs](library/alloc/src/boxed/thin.rs)
- [library/alloc/src/collections/binary_heap/mod.rs](library/alloc/src/collections/binary_heap/mod.rs)
- [library/alloc/src/collections/btree/map.rs](library/alloc/src/collections/btree/map.rs)
- [library/alloc/src/collections/btree/map/entry.rs](library/alloc/src/collections/btree/map/entry.rs)
- [library/alloc/src/collections/btree/set.rs](library/alloc/src/collections/btree/set.rs)
- [library/alloc/src/collections/btree/set/entry.rs](library/alloc/src/collections/btree/set/entry.rs)
- [library/alloc/src/collections/linked_list.rs](library/alloc/src/collections/linked_list.rs)
- [library/alloc/src/collections/linked_list/tests.rs](library/alloc/src/collections/linked_list/tests.rs)
- [library/alloc/src/collections/mod.rs](library/alloc/src/collections/mod.rs)
- [library/alloc/src/collections/vec_deque/drain.rs](library/alloc/src/collections/vec_deque/drain.rs)
- [library/alloc/src/collections/vec_deque/extract_if.rs](library/alloc/src/collections/vec_deque/extract_if.rs)
- [library/alloc/src/collections/vec_deque/into_iter.rs](library/alloc/src/collections/vec_deque/into_iter.rs)
- [library/alloc/src/collections/vec_deque/iter.rs](library/alloc/src/collections/vec_deque/iter.rs)
- [library/alloc/src/collections/vec_deque/iter_mut.rs](library/alloc/src/collections/vec_deque/iter_mut.rs)
- [library/alloc/src/collections/vec_deque/mod.rs](library/alloc/src/collections/vec_deque/mod.rs)
- [library/alloc/src/collections/vec_deque/spec_extend.rs](library/alloc/src/collections/vec_deque/spec_extend.rs)
- [library/alloc/src/collections/vec_deque/spec_from_iter.rs](library/alloc/src/collections/vec_deque/spec_from_iter.rs)
- [library/alloc/src/collections/vec_deque/splice.rs](library/alloc/src/collections/vec_deque/splice.rs)
- [library/alloc/src/collections/vec_deque/tests.rs](library/alloc/src/collections/vec_deque/tests.rs)
- [library/alloc/src/lib.rs](library/alloc/src/lib.rs)
- [library/alloc/src/raw_vec/mod.rs](library/alloc/src/raw_vec/mod.rs)
- [library/alloc/src/slice.rs](library/alloc/src/slice.rs)
- [library/alloc/src/str.rs](library/alloc/src/str.rs)
- [library/alloc/src/string.rs](library/alloc/src/string.rs)
- [library/alloc/src/sync.rs](library/alloc/src/sync.rs)
- [library/alloc/src/vec/cow.rs](library/alloc/src/vec/cow.rs)
- [library/alloc/src/vec/drain.rs](library/alloc/src/vec/drain.rs)
- [library/alloc/src/vec/extract_if.rs](library/alloc/src/vec/extract_if.rs)
- [library/alloc/src/vec/in_place_collect.rs](library/alloc/src/vec/in_place_collect.rs)
- [library/alloc/src/vec/in_place_drop.rs](library/alloc/src/vec/in_place_drop.rs)
- [library/alloc/src/vec/into_iter.rs](library/alloc/src/vec/into_iter.rs)
- [library/alloc/src/vec/mod.rs](library/alloc/src/vec/mod.rs)
- [library/alloc/src/vec/peek_mut.rs](library/alloc/src/vec/peek_mut.rs)
- [library/alloc/src/vec/spec_extend.rs](library/alloc/src/vec/spec_extend.rs)
- [library/alloc/src/vec/spec_from_elem.rs](library/alloc/src/vec/spec_from_elem.rs)
- [library/alloc/src/vec/spec_from_iter.rs](library/alloc/src/vec/spec_from_iter.rs)
- [library/alloc/src/vec/spec_from_iter_nested.rs](library/alloc/src/vec/spec_from_iter_nested.rs)
- [library/alloc/src/vec/splice.rs](library/alloc/src/vec/splice.rs)
- [library/alloctests/lib.rs](library/alloctests/lib.rs)
- [library/alloctests/testing/crash_test.rs](library/alloctests/testing/crash_test.rs)
- [library/alloctests/testing/macros.rs](library/alloctests/testing/macros.rs)
- [library/alloctests/testing/mod.rs](library/alloctests/testing/mod.rs)
- [library/alloctests/tests/arc.rs](library/alloctests/tests/arc.rs)
- [library/alloctests/tests/boxed.rs](library/alloctests/tests/boxed.rs)
- [library/alloctests/tests/collections/binary_heap.rs](library/alloctests/tests/collections/binary_heap.rs)
- [library/alloctests/tests/lib.rs](library/alloctests/tests/lib.rs)
- [library/alloctests/tests/rc.rs](library/alloctests/tests/rc.rs)
- [library/alloctests/tests/str.rs](library/alloctests/tests/str.rs)
- [library/alloctests/tests/testing/mod.rs](library/alloctests/tests/testing/mod.rs)
- [library/alloctests/tests/vec.rs](library/alloctests/tests/vec.rs)
- [library/alloctests/tests/vec_deque.rs](library/alloctests/tests/vec_deque.rs)
- [library/core/src/ascii.rs](library/core/src/ascii.rs)
- [library/core/src/cell.rs](library/core/src/cell.rs)
- [library/core/src/char/convert.rs](library/core/src/char/convert.rs)
- [library/core/src/char/methods.rs](library/core/src/char/methods.rs)
- [library/core/src/char/mod.rs](library/core/src/char/mod.rs)
- [library/core/src/escape.rs](library/core/src/escape.rs)
- [library/core/src/lib.rs](library/core/src/lib.rs)
- [library/core/src/num/imp/diy_float.rs](library/core/src/num/imp/diy_float.rs)
- [library/core/src/num/imp/overflow_panic.rs](library/core/src/num/imp/overflow_panic.rs)
- [library/core/src/num/int_macros.rs](library/core/src/num/int_macros.rs)
- [library/core/src/num/mod.rs](library/core/src/num/mod.rs)
- [library/core/src/num/nonzero.rs](library/core/src/num/nonzero.rs)
- [library/core/src/num/traits.rs](library/core/src/num/traits.rs)
- [library/core/src/num/uint_macros.rs](library/core/src/num/uint_macros.rs)
- [library/core/src/pin.rs](library/core/src/pin.rs)
- [library/core/src/ptr/const_ptr.rs](library/core/src/ptr/const_ptr.rs)
- [library/core/src/ptr/mod.rs](library/core/src/ptr/mod.rs)
- [library/core/src/ptr/mut_ptr.rs](library/core/src/ptr/mut_ptr.rs)
- [library/core/src/ptr/non_null.rs](library/core/src/ptr/non_null.rs)
- [library/core/src/slice/ascii.rs](library/core/src/slice/ascii.rs)
- [library/core/src/slice/mod.rs](library/core/src/slice/mod.rs)
- [library/core/src/slice/raw.rs](library/core/src/slice/raw.rs)
- [library/core/src/str/converts.rs](library/core/src/str/converts.rs)
- [library/core/src/str/iter.rs](library/core/src/str/iter.rs)
- [library/core/src/str/mod.rs](library/core/src/str/mod.rs)
- [library/core/src/str/pattern.rs](library/core/src/str/pattern.rs)
- [library/core/src/sync/atomic.rs](library/core/src/sync/atomic.rs)
- [library/core/src/ub_checks.rs](library/core/src/ub_checks.rs)
- [library/core/src/unicode/mod.rs](library/core/src/unicode/mod.rs)
- [library/core/src/unicode/unicode_data.rs](library/core/src/unicode/unicode_data.rs)
- [library/coretests/benches/ascii.rs](library/coretests/benches/ascii.rs)
- [library/coretests/benches/char/methods.rs](library/coretests/benches/char/methods.rs)
- [library/coretests/benches/str.rs](library/coretests/benches/str.rs)
- [library/coretests/benches/str/eq_ignore_ascii_case.rs](library/coretests/benches/str/eq_ignore_ascii_case.rs)
- [library/coretests/tests/char.rs](library/coretests/tests/char.rs)
- [library/coretests/tests/lib.rs](library/coretests/tests/lib.rs)
- [library/coretests/tests/num/int_macros.rs](library/coretests/tests/num/int_macros.rs)
- [library/coretests/tests/num/uint_macros.rs](library/coretests/tests/num/uint_macros.rs)
- [library/coretests/tests/unicode.rs](library/coretests/tests/unicode.rs)
- [library/coretests/tests/unicode/test_data.rs](library/coretests/tests/unicode/test_data.rs)
- [library/std/src/collections/hash/map.rs](library/std/src/collections/hash/map.rs)
- [library/std/src/collections/hash/set.rs](library/std/src/collections/hash/set.rs)
- [library/std/src/lib.rs](library/std/src/lib.rs)
- [src/tools/unicode-table-generator/Cargo.toml](src/tools/unicode-table-generator/Cargo.toml)
- [src/tools/unicode-table-generator/src/cascading_map.rs](src/tools/unicode-table-generator/src/cascading_map.rs)
- [src/tools/unicode-table-generator/src/case_mapping.rs](src/tools/unicode-table-generator/src/case_mapping.rs)
- [src/tools/unicode-table-generator/src/fmt_helpers.rs](src/tools/unicode-table-generator/src/fmt_helpers.rs)
- [src/tools/unicode-table-generator/src/main.rs](src/tools/unicode-table-generator/src/main.rs)
- [src/tools/unicode-table-generator/src/range_search.rs](src/tools/unicode-table-generator/src/range_search.rs)
- [src/tools/unicode-table-generator/src/raw_emitter.rs](src/tools/unicode-table-generator/src/raw_emitter.rs)
- [src/tools/unicode-table-generator/src/skiplist.rs](src/tools/unicode-table-generator/src/skiplist.rs)
- [tests/assembly-llvm/slice-is-ascii.rs](tests/assembly-llvm/slice-is-ascii.rs)
- [tests/codegen-llvm/lib-optimizations/append-elements.rs](tests/codegen-llvm/lib-optimizations/append-elements.rs)
- [tests/codegen-llvm/lib-optimizations/eq_ignore_ascii_case.rs](tests/codegen-llvm/lib-optimizations/eq_ignore_ascii_case.rs)
- [tests/codegen-llvm/vec-into-iter-drops.rs](tests/codegen-llvm/vec-into-iter-drops.rs)
- [tests/rustdoc-js-std/doc-alias-use.js](tests/rustdoc-js-std/doc-alias-use.js)
- [tests/ui/imports/issue-114682-3.stderr](tests/ui/imports/issue-114682-3.stderr)
- [tests/ui/numbers-arithmetic/overflowing-pow-signed.rs](tests/ui/numbers-arithmetic/overflowing-pow-signed.rs)
- [tests/ui/numbers-arithmetic/overflowing-pow-unsigned.rs](tests/ui/numbers-arithmetic/overflowing-pow-unsigned.rs)
- [tests/ui/traits/next-solver/supertrait-hrtb-bound-var-indices.rs](tests/ui/traits/next-solver/supertrait-hrtb-bound-var-indices.rs)
- [tests/ui/type/type-name-basic.rs](tests/ui/type/type-name-basic.rs)

</details>



This page provides high-level definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `rust-lang/rust` repository. It serves as a technical reference and entry point for understanding the internal vocabulary of the compiler, standard library, build system, and development tools.

This page is a **parent glossary**. For deep technical definitions, concrete code pointers, and comprehensive deep dives, see the dedicated child pages:
- [Glossary: Compiler Internals](#7.1) — Focuses on `rustc` concepts such as queries, arenas, HIR/MIR/THIR, obligations, regions, hygiene, spans, metadata, CGUs, layout/ABI, and diagnostics.
- [Glossary: Standard Library, Tooling, and Infrastructure](#7.2) — Covers `core`, `alloc`, and `std` crates, build system tooling (bootstrap, tidy, compiletest), integrated developer tools (Miri, Clippy, rust-analyzer, rustfmt), and repository infrastructure.

---

## 1. Compiler Internals & Type System

The Rust compiler (`rustc`) internally represents programs using complex data structures and orchestrates compilation through a demand-driven query system. The central context object `TyCtxt` manages interning, global state, and query execution `[compiler/rustc_middle/src/ty/context.rs:1-171]()`, linking all compiler phases with a consistent view of types and metadata `[compiler/rustc_middle/src/ty/mod.rs:1-115]()`.

### Diagram: Compiler Internals Concept Mapping
Title: Compiler Internals Natural Language to Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    GlobalCtx["Global Compiler Context"]
    QueryCompute["Demand-Driven Query Calculation"]
    InterningTable["Type and Symbol Interning"]
  end
  subgraph "CodeEntitySpace"
    TyCtxt["ty::TyCtxt"]
    QuerySys["query::QuerySystem"]
    CtxtInterners["ty::context::CtxtInterners"]
  end

  GlobalCtx -->|represented by| TyCtxt
  QueryCompute -->|executed through| QuerySys
  InterningTable -->|managed via| CtxtInterners
```
Sources:
- `compiler/rustc_middle/src/ty/context.rs:1-171` [compiler/rustc_middle/src/ty/context.rs:1-171]()
- `compiler/rustc_middle/src/ty/mod.rs:1-115` [compiler/rustc_middle/src/ty/mod.rs:1-115]()
- `compiler/rustc_middle/src/query/mod.rs:1-23` [compiler/rustc_middle/src/query/mod.rs:1-22]()

For detailed definitions, code pointers, and explanations of queries, arenas, HIR/MIR/THIR, type checking, and borrow checking, see [Glossary: Compiler Internals](#7.1).

---

## 2. Build System & Standard Library Overview

The standard library is organized into three primary layers: `core` as the dependency-free foundation `[library/core/src/lib.rs:1-100]()`, `alloc` providing heap-allocated collections like `Vec` `[library/alloc/src/vec/mod.rs:1-80]()`, and `std` supplying full OS and platform integration `[library/std/src/lib.rs:1-140]()`. These are built during bootstrap workflows alongside compiler components.

### Diagram: Standard Library Layer Mapping
Title: Standard Library Natural Language to Code Entities

```mermaid
graph BT
  subgraph "NaturalLanguageSpace"
    PrimitiveLayer["Bare-Metal Primitives and Intrinsics"]
    HeapLayer["Heap-Allocated Collections and Smart Pointers"]
    PlatformLayer["OS Abstractions and I/O"]
  end
  subgraph "CodeEntitySpace"
    CORE["library/core"]
    ALLOC["library/alloc"]
    STD["library/std"]
  end

  PrimitiveLayer -->|implemented in| CORE
  HeapLayer -->|implemented in| ALLOC
  PlatformLayer -->|implemented in| STD
```
Sources:
- `library/core/src/lib.rs:1-100` [library/core/src/lib.rs:1-100]()
- `library/alloc/src/vec/mod.rs:1-80` [library/alloc/src/vec/mod.rs:1-80]()
- `library/std/src/lib.rs:1-140` [library/std/src/lib.rs:1-140]()

For detailed definitions on sysroot layout, build stages, PAL, metadata encoding (`[compiler/rustc_metadata/src/rmeta/encoder.rs:1-100]()`), and test harnesses, see [Glossary: Standard Library, Tooling, and Infrastructure](#7.2).

---

## 3. Tooling and Infrastructure

Repository tooling encompasses metadata serialization `[compiler/rustc_metadata/src/rmeta/encoder.rs:1-100]()`, diagnostic context management `[compiler/rustc_middle/src/ty/context.rs:33-33]()`, code formatting, linting, and testing infrastructure.

Sources:
- `compiler/rustc_metadata/src/rmeta/encoder.rs:1-100` [compiler/rustc_metadata/src/rmeta/encoder.rs:1-100]()
- `compiler/rustc_middle/src/ty/context.rs:33-33` [compiler/rustc_middle/src/ty/context.rs:33-33]()

For details on compiletest modes, tidy checks, rustdoc backends, Miri shims, and CI job matrices, see [Glossary: Standard Library, Tooling, and Infrastructure](#7.2).

---


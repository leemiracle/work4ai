<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page HIR, Type Checking, and Code Generation · fetched 2026-11-17 -->

# HIR, Type Checking, and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/rust/ast/rust-path.cc](gcc/rust/ast/rust-path.cc)
- [gcc/rust/ast/rust-pattern.cc](gcc/rust/ast/rust-pattern.cc)
- [gcc/rust/ast/rust-pattern.h](gcc/rust/ast/rust-pattern.h)
- [gcc/rust/backend/rust-compile-asm.cc](gcc/rust/backend/rust-compile-asm.cc)
- [gcc/rust/backend/rust-compile-block.cc](gcc/rust/backend/rust-compile-block.cc)
- [gcc/rust/backend/rust-compile-context.h](gcc/rust/backend/rust-compile-context.h)
- [gcc/rust/backend/rust-compile-drop-builder.cc](gcc/rust/backend/rust-compile-drop-builder.cc)
- [gcc/rust/backend/rust-compile-drop-builder.h](gcc/rust/backend/rust-compile-drop-builder.h)
- [gcc/rust/backend/rust-compile-drop-candidate.h](gcc/rust/backend/rust-compile-drop-candidate.h)
- [gcc/rust/backend/rust-compile-drop.cc](gcc/rust/backend/rust-compile-drop.cc)
- [gcc/rust/backend/rust-compile-drop.h](gcc/rust/backend/rust-compile-drop.h)
- [gcc/rust/backend/rust-compile-expr.cc](gcc/rust/backend/rust-compile-expr.cc)
- [gcc/rust/backend/rust-compile-expr.h](gcc/rust/backend/rust-compile-expr.h)
- [gcc/rust/backend/rust-compile-intrinsic.cc](gcc/rust/backend/rust-compile-intrinsic.cc)
- [gcc/rust/backend/rust-compile-pattern.cc](gcc/rust/backend/rust-compile-pattern.cc)
- [gcc/rust/backend/rust-compile-resolve-path.cc](gcc/rust/backend/rust-compile-resolve-path.cc)
- [gcc/rust/backend/rust-compile-stmt.cc](gcc/rust/backend/rust-compile-stmt.cc)
- [gcc/rust/backend/rust-compile-type.cc](gcc/rust/backend/rust-compile-type.cc)
- [gcc/rust/backend/rust-compile.cc](gcc/rust/backend/rust-compile.cc)
- [gcc/rust/backend/rust-constexpr.cc](gcc/rust/backend/rust-constexpr.cc)
- [gcc/rust/backend/rust-intrinsic-handlers.cc](gcc/rust/backend/rust-intrinsic-handlers.cc)
- [gcc/rust/backend/rust-intrinsic-handlers.h](gcc/rust/backend/rust-intrinsic-handlers.h)
- [gcc/rust/checks/errors/borrowck/rust-bir-builder-expr-stmt.cc](gcc/rust/checks/errors/borrowck/rust-bir-builder-expr-stmt.cc)
- [gcc/rust/checks/errors/borrowck/rust-bir-builder-internal.h](gcc/rust/checks/errors/borrowck/rust-bir-builder-internal.h)
- [gcc/rust/checks/errors/borrowck/rust-bir-builder-pattern.cc](gcc/rust/checks/errors/borrowck/rust-bir-builder-pattern.cc)
- [gcc/rust/checks/errors/borrowck/rust-bir-builder.h](gcc/rust/checks/errors/borrowck/rust-bir-builder.h)
- [gcc/rust/checks/errors/borrowck/rust-bir-drop-analysis.cc](gcc/rust/checks/errors/borrowck/rust-bir-drop-analysis.cc)
- [gcc/rust/checks/errors/borrowck/rust-bir-drop-analysis.h](gcc/rust/checks/errors/borrowck/rust-bir-drop-analysis.h)
- [gcc/rust/checks/errors/borrowck/rust-bir-dump.cc](gcc/rust/checks/errors/borrowck/rust-bir-dump.cc)
- [gcc/rust/checks/errors/borrowck/rust-bir-fact-collector.h](gcc/rust/checks/errors/borrowck/rust-bir-fact-collector.h)
- [gcc/rust/checks/errors/borrowck/rust-bir-place.h](gcc/rust/checks/errors/borrowck/rust-bir-place.h)
- [gcc/rust/checks/errors/borrowck/rust-bir.h](gcc/rust/checks/errors/borrowck/rust-bir.h)
- [gcc/rust/checks/errors/borrowck/rust-borrow-checker.cc](gcc/rust/checks/errors/borrowck/rust-borrow-checker.cc)
- [gcc/rust/checks/errors/rust-ast-validation.cc](gcc/rust/checks/errors/rust-ast-validation.cc)
- [gcc/rust/checks/errors/rust-hir-pattern-analysis.cc](gcc/rust/checks/errors/rust-hir-pattern-analysis.cc)
- [gcc/rust/checks/lints/rust-lint-scan-deadcode.h](gcc/rust/checks/lints/rust-lint-scan-deadcode.h)
- [gcc/rust/checks/lints/unused/rust-unused-checker.cc](gcc/rust/checks/lints/unused/rust-unused-checker.cc)
- [gcc/rust/checks/lints/unused/rust-unused-checker.h](gcc/rust/checks/lints/unused/rust-unused-checker.h)
- [gcc/rust/checks/lints/unused/rust-unused-collector.cc](gcc/rust/checks/lints/unused/rust-unused-collector.cc)
- [gcc/rust/checks/lints/unused/rust-unused-collector.h](gcc/rust/checks/lints/unused/rust-unused-collector.h)
- [gcc/rust/checks/lints/unused/rust-unused-context.cc](gcc/rust/checks/lints/unused/rust-unused-context.cc)
- [gcc/rust/checks/lints/unused/rust-unused-context.h](gcc/rust/checks/lints/unused/rust-unused-context.h)
- [gcc/rust/expand/rust-cfg-strip.cc](gcc/rust/expand/rust-cfg-strip.cc)
- [gcc/rust/expand/rust-cfg-strip.h](gcc/rust/expand/rust-cfg-strip.h)
- [gcc/rust/hir/rust-ast-lower-implitem.cc](gcc/rust/hir/rust-ast-lower-implitem.cc)
- [gcc/rust/hir/rust-ast-lower-item.cc](gcc/rust/hir/rust-ast-lower-item.cc)
- [gcc/rust/hir/rust-ast-lower-pattern.cc](gcc/rust/hir/rust-ast-lower-pattern.cc)
- [gcc/rust/hir/rust-ast-lower-type.cc](gcc/rust/hir/rust-ast-lower-type.cc)
- [gcc/rust/hir/rust-ast-lower-type.h](gcc/rust/hir/rust-ast-lower-type.h)
- [gcc/rust/hir/rust-hir-dump.cc](gcc/rust/hir/rust-hir-dump.cc)
- [gcc/rust/hir/tree/rust-hir-expr.cc](gcc/rust/hir/tree/rust-hir-expr.cc)
- [gcc/rust/hir/tree/rust-hir-expr.h](gcc/rust/hir/tree/rust-hir-expr.h)
- [gcc/rust/hir/tree/rust-hir-item.cc](gcc/rust/hir/tree/rust-hir-item.cc)
- [gcc/rust/hir/tree/rust-hir-item.h](gcc/rust/hir/tree/rust-hir-item.h)
- [gcc/rust/hir/tree/rust-hir-pattern.h](gcc/rust/hir/tree/rust-hir-pattern.h)
- [gcc/rust/hir/tree/rust-hir-type.cc](gcc/rust/hir/tree/rust-hir-type.cc)
- [gcc/rust/hir/tree/rust-hir-visitor.cc](gcc/rust/hir/tree/rust-hir-visitor.cc)
- [gcc/rust/hir/tree/rust-hir.cc](gcc/rust/hir/tree/rust-hir.cc)
- [gcc/rust/lang.opt](gcc/rust/lang.opt)
- [gcc/rust/resolve/rust-late-name-resolver-2.0.cc](gcc/rust/resolve/rust-late-name-resolver-2.0.cc)
- [gcc/rust/resolve/rust-late-name-resolver-2.0.h](gcc/rust/resolve/rust-late-name-resolver-2.0.h)
- [gcc/rust/resolve/rust-name-resolution.h](gcc/rust/resolve/rust-name-resolution.h)
- [gcc/rust/resolve/rust-name-resolver.cc](gcc/rust/resolve/rust-name-resolver.cc)
- [gcc/rust/resolve/rust-name-resolver.h](gcc/rust/resolve/rust-name-resolver.h)
- [gcc/rust/resolve/rust-resolve-builtins.cc](gcc/rust/resolve/rust-resolve-builtins.cc)
- [gcc/rust/resolve/rust-resolve-builtins.h](gcc/rust/resolve/rust-resolve-builtins.h)
- [gcc/rust/typecheck/rust-hir-dot-operator.cc](gcc/rust/typecheck/rust-hir-dot-operator.cc)
- [gcc/rust/typecheck/rust-hir-dot-operator.h](gcc/rust/typecheck/rust-hir-dot-operator.h)
- [gcc/rust/typecheck/rust-hir-path-probe-expr.cc](gcc/rust/typecheck/rust-hir-path-probe-expr.cc)
- [gcc/rust/typecheck/rust-hir-path-probe-expr.h](gcc/rust/typecheck/rust-hir-path-probe-expr.h)
- [gcc/rust/typecheck/rust-hir-path-probe-impl-trait.cc](gcc/rust/typecheck/rust-hir-path-probe-impl-trait.cc)
- [gcc/rust/typecheck/rust-hir-path-probe-impl-trait.h](gcc/rust/typecheck/rust-hir-path-probe-impl-trait.h)
- [gcc/rust/typecheck/rust-hir-path-probe-type.cc](gcc/rust/typecheck/rust-hir-path-probe-type.cc)
- [gcc/rust/typecheck/rust-hir-path-probe-type.h](gcc/rust/typecheck/rust-hir-path-probe-type.h)
- [gcc/rust/typecheck/rust-hir-path-probe.cc](gcc/rust/typecheck/rust-hir-path-probe.cc)
- [gcc/rust/typecheck/rust-hir-path-probe.h](gcc/rust/typecheck/rust-hir-path-probe.h)
- [gcc/rust/typecheck/rust-hir-trait-reference.cc](gcc/rust/typecheck/rust-hir-trait-reference.cc)
- [gcc/rust/typecheck/rust-hir-trait-reference.h](gcc/rust/typecheck/rust-hir-trait-reference.h)
- [gcc/rust/typecheck/rust-hir-trait-resolve.cc](gcc/rust/typecheck/rust-hir-trait-resolve.cc)
- [gcc/rust/typecheck/rust-hir-type-bounds.h](gcc/rust/typecheck/rust-hir-type-bounds.h)
- [gcc/rust/typecheck/rust-hir-type-check-base.cc](gcc/rust/typecheck/rust-hir-type-check-base.cc)
- [gcc/rust/typecheck/rust-hir-type-check-base.h](gcc/rust/typecheck/rust-hir-type-check-base.h)
- [gcc/rust/typecheck/rust-hir-type-check-expr.cc](gcc/rust/typecheck/rust-hir-type-check-expr.cc)
- [gcc/rust/typecheck/rust-hir-type-check-expr.h](gcc/rust/typecheck/rust-hir-type-check-expr.h)
- [gcc/rust/typecheck/rust-hir-type-check-implitem.cc](gcc/rust/typecheck/rust-hir-type-check-implitem.cc)
- [gcc/rust/typecheck/rust-hir-type-check-implitem.h](gcc/rust/typecheck/rust-hir-type-check-implitem.h)
- [gcc/rust/typecheck/rust-hir-type-check-intrinsic.cc](gcc/rust/typecheck/rust-hir-type-check-intrinsic.cc)
- [gcc/rust/typecheck/rust-hir-type-check-item.cc](gcc/rust/typecheck/rust-hir-type-check-item.cc)
- [gcc/rust/typecheck/rust-hir-type-check-item.h](gcc/rust/typecheck/rust-hir-type-check-item.h)
- [gcc/rust/typecheck/rust-hir-type-check-path.cc](gcc/rust/typecheck/rust-hir-type-check-path.cc)
- [gcc/rust/typecheck/rust-hir-type-check-pattern.cc](gcc/rust/typecheck/rust-hir-type-check-pattern.cc)
- [gcc/rust/typecheck/rust-hir-type-check-type.cc](gcc/rust/typecheck/rust-hir-type-check-type.cc)
- [gcc/rust/typecheck/rust-hir-type-check-type.h](gcc/rust/typecheck/rust-hir-type-check-type.h)
- [gcc/rust/typecheck/rust-hir-type-check.cc](gcc/rust/typecheck/rust-hir-type-check.cc)
- [gcc/rust/typecheck/rust-hir-type-check.h](gcc/rust/typecheck/rust-hir-type-check.h)
- [gcc/rust/typecheck/rust-type-util.cc](gcc/rust/typecheck/rust-type-util.cc)
- [gcc/rust/typecheck/rust-typecheck-context.cc](gcc/rust/typecheck/rust-typecheck-context.cc)
- [gcc/rust/typecheck/rust-tyty-bounds.cc](gcc/rust/typecheck/rust-tyty-bounds.cc)
- [gcc/rust/typecheck/rust-tyty-call.cc](gcc/rust/typecheck/rust-tyty-call.cc)
- [gcc/rust/typecheck/rust-tyty-subst.cc](gcc/rust/typecheck/rust-tyty-subst.cc)
- [gcc/rust/typecheck/rust-tyty-subst.h](gcc/rust/typecheck/rust-tyty-subst.h)
- [gcc/rust/typecheck/rust-tyty-util.cc](gcc/rust/typecheck/rust-tyty-util.cc)
- [gcc/rust/typecheck/rust-tyty-util.h](gcc/rust/typecheck/rust-tyty-util.h)
- [gcc/rust/typecheck/rust-tyty.cc](gcc/rust/typecheck/rust-tyty.cc)
- [gcc/rust/typecheck/rust-tyty.h](gcc/rust/typecheck/rust-tyty.h)
- [gcc/rust/typecheck/rust-unify.cc](gcc/rust/typecheck/rust-unify.cc)
- [gcc/rust/typecheck/rust-unify.h](gcc/rust/typecheck/rust-unify.h)
- [gcc/rust/util/rust-cloneable.h](gcc/rust/util/rust-cloneable.h)
- [gcc/rust/util/rust-ggc.cc](gcc/rust/util/rust-ggc.cc)
- [gcc/rust/util/rust-ggc.h](gcc/rust/util/rust-ggc.h)
- [gcc/rust/util/rust-hir-map.cc](gcc/rust/util/rust-hir-map.cc)
- [gcc/rust/util/rust-hir-map.h](gcc/rust/util/rust-hir-map.h)
- [gcc/rust/util/rust-intrinsic-values.h](gcc/rust/util/rust-intrinsic-values.h)
- [gcc/rust/util/rust-mapping-common.h](gcc/rust/util/rust-mapping-common.h)
- [gcc/testsuite/rust/borrowck/drop_analysis_conditional_move.rs](gcc/testsuite/rust/borrowck/drop_analysis_conditional_move.rs)
- [gcc/testsuite/rust/borrowck/drop_analysis_whole_move.rs](gcc/testsuite/rust/borrowck/drop_analysis_whole_move.rs)
- [gcc/testsuite/rust/compile/assert_zero_valid.rs](gcc/testsuite/rust/compile/assert_zero_valid.rs)
- [gcc/testsuite/rust/compile/break-with-label-and-loop_0.rs](gcc/testsuite/rust/compile/break-with-label-and-loop_0.rs)
- [gcc/testsuite/rust/compile/bswap.rs](gcc/testsuite/rust/compile/bswap.rs)
- [gcc/testsuite/rust/compile/cfg-test.rs](gcc/testsuite/rust/compile/cfg-test.rs)
- [gcc/testsuite/rust/compile/const_item_0.rs](gcc/testsuite/rust/compile/const_item_0.rs)
- [gcc/testsuite/rust/compile/ctlz.rs](gcc/testsuite/rust/compile/ctlz.rs)
- [gcc/testsuite/rust/compile/ctlz_nonzero.rs](gcc/testsuite/rust/compile/ctlz_nonzero.rs)
- [gcc/testsuite/rust/compile/cttz.rs](gcc/testsuite/rust/compile/cttz.rs)
- [gcc/testsuite/rust/compile/cttz_nonzero.rs](gcc/testsuite/rust/compile/cttz_nonzero.rs)
- [gcc/testsuite/rust/compile/double-negations_0.rs](gcc/testsuite/rust/compile/double-negations_0.rs)
- [gcc/testsuite/rust/compile/drop-bounds_0.rs](gcc/testsuite/rust/compile/drop-bounds_0.rs)
- [gcc/testsuite/rust/compile/drop-conditional-product-move.rs](gcc/testsuite/rust/compile/drop-conditional-product-move.rs)
- [gcc/testsuite/rust/compile/drop-ref-pattern.rs](gcc/testsuite/rust/compile/drop-ref-pattern.rs)
- [gcc/testsuite/rust/compile/gat2.rs](gcc/testsuite/rust/compile/gat2.rs)
- [gcc/testsuite/rust/compile/invalid_repr_hint.rs](gcc/testsuite/rust/compile/invalid_repr_hint.rs)
- [gcc/testsuite/rust/compile/match-tuplestructpattern-err.rs](gcc/testsuite/rust/compile/match-tuplestructpattern-err.rs)
- [gcc/testsuite/rust/compile/match-tuplestructpattern-non-variant.rs](gcc/testsuite/rust/compile/match-tuplestructpattern-non-variant.rs)
- [gcc/testsuite/rust/compile/missing-abi_0.rs](gcc/testsuite/rust/compile/missing-abi_0.rs)
- [gcc/testsuite/rust/compile/mod_in_types_ns.rs](gcc/testsuite/rust/compile/mod_in_types_ns.rs)
- [gcc/testsuite/rust/compile/mod_in_types_ns2.rs](gcc/testsuite/rust/compile/mod_in_types_ns2.rs)
- [gcc/testsuite/rust/compile/non-contiguous-range-endpoints_0.rs](gcc/testsuite/rust/compile/non-contiguous-range-endpoints_0.rs)
- [gcc/testsuite/rust/compile/primitive-import.rs](gcc/testsuite/rust/compile/primitive-import.rs)
- [gcc/testsuite/rust/compile/repr_transparent_fields.rs](gcc/testsuite/rust/compile/repr_transparent_fields.rs)
- [gcc/testsuite/rust/compile/slice_rest_pattern_2.rs](gcc/testsuite/rust/compile/slice_rest_pattern_2.rs)
- [gcc/testsuite/rust/compile/static-mut-refs_0.rs](gcc/testsuite/rust/compile/static-mut-refs_0.rs)
- [gcc/testsuite/rust/compile/static_item_0.rs](gcc/testsuite/rust/compile/static_item_0.rs)
- [gcc/testsuite/rust/compile/template_function_0.rs](gcc/testsuite/rust/compile/template_function_0.rs)
- [gcc/testsuite/rust/compile/torture/intrinsics-5.rs](gcc/testsuite/rust/compile/torture/intrinsics-5.rs)
- [gcc/testsuite/rust/compile/torture/intrinsics-7.rs](gcc/testsuite/rust/compile/torture/intrinsics-7.rs)
- [gcc/testsuite/rust/compile/tuplepattern-restpattern-typecheck-err.rs](gcc/testsuite/rust/compile/tuplepattern-restpattern-typecheck-err.rs)
- [gcc/testsuite/rust/compile/unused-doc-comment_0.rs](gcc/testsuite/rust/compile/unused-doc-comment_0.rs)
- [gcc/testsuite/rust/compile/unused-label_0.rs](gcc/testsuite/rust/compile/unused-label_0.rs)
- [gcc/testsuite/rust/compile/unused-mut-identifier_0.rs](gcc/testsuite/rust/compile/unused-mut-identifier_0.rs)
- [gcc/testsuite/rust/compile/unused-mut-struct-field_0.rs](gcc/testsuite/rust/compile/unused-mut-struct-field_0.rs)
- [gcc/testsuite/rust/execute/arith-offset.rs](gcc/testsuite/rust/execute/arith-offset.rs)
- [gcc/testsuite/rust/execute/bswap.rs](gcc/testsuite/rust/execute/bswap.rs)
- [gcc/testsuite/rust/execute/cf-labeled-block.rs](gcc/testsuite/rust/execute/cf-labeled-block.rs)
- [gcc/testsuite/rust/execute/drop-block-scope.rs](gcc/testsuite/rust/execute/drop-block-scope.rs)
- [gcc/testsuite/rust/execute/drop-unlabeled-break-continue.rs](gcc/testsuite/rust/execute/drop-unlabeled-break-continue.rs)
- [gcc/testsuite/rust/execute/drop-whole-local-move.rs](gcc/testsuite/rust/execute/drop-whole-local-move.rs)
- [gcc/testsuite/rust/execute/min-align-of-val.rs](gcc/testsuite/rust/execute/min-align-of-val.rs)
- [gcc/testsuite/rust/execute/min_align_of.rs](gcc/testsuite/rust/execute/min_align_of.rs)
- [gcc/testsuite/rust/execute/size-of-val.rs](gcc/testsuite/rust/execute/size-of-val.rs)
- [gcc/testsuite/rust/execute/torture/const-generics-2.rs](gcc/testsuite/rust/execute/torture/const-generics-2.rs)
- [gcc/testsuite/rust/execute/torture/ctlz.rs](gcc/testsuite/rust/execute/torture/ctlz.rs)
- [gcc/testsuite/rust/execute/torture/ctlz_nonzero.rs](gcc/testsuite/rust/execute/torture/ctlz_nonzero.rs)
- [gcc/testsuite/rust/execute/torture/cttz.rs](gcc/testsuite/rust/execute/torture/cttz.rs)
- [gcc/testsuite/rust/execute/torture/cttz_nonzero.rs](gcc/testsuite/rust/execute/torture/cttz_nonzero.rs)
- [gcc/testsuite/rust/execute/torture/deferred-add-partial-ord.rs](gcc/testsuite/rust/execute/torture/deferred-add-partial-ord.rs)
- [gcc/testsuite/rust/execute/torture/link-name.rs](gcc/testsuite/rust/execute/torture/link-name.rs)
- [gcc/testsuite/rust/execute/trait-multi-impl-generic.rs](gcc/testsuite/rust/execute/trait-multi-impl-generic.rs)
- [gcc/testsuite/rust/execute/trait-multi-impl-generic2.rs](gcc/testsuite/rust/execute/trait-multi-impl-generic2.rs)
- [gcc/testsuite/rust/execute/trait-multi-impl.rs](gcc/testsuite/rust/execute/trait-multi-impl.rs)
- [gcc/testsuite/rust/execute/write-bytes.rs](gcc/testsuite/rust/execute/write-bytes.rs)

</details>



The High-Level Intermediate Representation (HIR), type checking (`rust-tyty`), and code generation subsystem in the GCC Rust frontend (`gcc/rust/`) handles the transformation of lowered AST structures into fully resolved, type-checked intermediate representations. These representations are subsequently lowered into GCC GENERIC/GIMPLE tree nodes by backend compilation drivers. This page details the mappings database, the type system architecture, trait resolution mechanics, pattern compilation, expression lowering, drop handling, borrow checking, and diagnostic lint passes.

---

## 1. AST-to-HIR Lowering and the Mappings Database

Once parsing and early expansion complete, the abstract syntax tree (AST) is lowered into the High-level Intermediate Representation (HIR). During this phase, node mappings are registered in a centralized singleton database, `Analysis::Mappings`, which coordinates identifiers across AST nodes, HIR nodes, DefIds, and `HirId` values.

The `Analysis::Mappings` class is defined in `[gcc/rust/util/rust-hir-map.h]()` and implemented in `[gcc/rust/util/rust-hir-map.cc:101-121]()`. It assigns unique sequence IDs to crates, node identifiers, HIR identifiers (`HirId`), and local definition identifiers (`LocalDefId`) via methods such as `get_next_hir_id` [gcc/rust/util/rust-hir-map.cc:214-227]() and `get_next_localdef_id` [gcc/rust/util/rust-hir-map.cc:230-244](). The `NodeMapping` class [gcc/rust/util/rust-hir-map.cc:34-94]() encapsulates these identifiers to allow bi-directional lookups between syntactic constructs and semantic definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AST Crate"] -->|Lowering| B["HIR Crate"]
        B -->|Registration| C["Mappings Database"]
    end
    subgraph "Code Entity Space"
        AST["AST::Crate"] -->|"gcc/rust/hir/rust-ast-lower-item.cc"| HIR["HIR::Crate"]
        HIR -->|"Analysis::Mappings::get()" [gcc/rust/util/rust-hir-map.cc:116-121]| MAP["Analysis::Mappings"]
        MAP -->|"lookup_hir_item(HirId)"| ID["HirId / DefId"]
    end
    
    style AST fill:none,stroke:#000,stroke-width:1px
    style HIR fill:none,stroke:#000,stroke-width:1px
    style MAP fill:none,stroke:#000,stroke-width:1px
    style ID fill:none,stroke:#000,stroke-width:1px
```

Sources: `[gcc/rust/util/rust-hir-map.h]`, `[gcc/rust/util/rust-hir-map.cc:34-244]()`

---

## 2. The Type System (`rust-tyty`)

The Rust frontend implements its own type system, known as `rust-tyty`, which models Rust types independently of GCC's internal `tree` representation until final code generation. 

### `TypeKind` and `BaseType`
The core type representation centers around `TyTy::BaseType`, an abstract base class that inherits from `TypeBoundsMappings` [gcc/rust/typecheck/rust-tyty.h:215-216](). Every concrete type instance possesses a `TypeKind` enum specifying its structural category [gcc/rust/typecheck/rust-tyty.h:52-81]():

```cpp
enum TypeKind
{
  INFER, ADT, STR, REF, POINTER, PARAM, CONST, ARRAY, SLICE,
  FNDEF, FNPTR, TUPLE, BOOL, CHAR, INT, UINT, FLOAT, USIZE,
  ISIZE, NEVER, PLACEHOLDER, PROJECTION, DYNAMIC, CLOSURE,
  OPAQUE, ERROR
};
```

`BaseType` tracks reference identifiers (`ref`, `ty_ref`, `orig_ref`), trait bounds via `TypeBoundsMappings`, and source location mapping via `RustIdent` [gcc/rust/typecheck/rust-tyty.cc:149-190]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        BT["TyTy::BaseType" [gcc/rust/typecheck/rust-tyty.h:215-216]] -->|"inherits"| TBM["TyTy::TypeBoundsMappings" [gcc/rust/typecheck/rust-tyty.h:189-193]]
        BT -->|"concrete instance"| TK["TyTy::TypeKind" [gcc/rust/typecheck/rust-tyty.h:52-81]]
        BT -->|"subclasses"| ADT["TyTy::ADTType"]
        BT -->|"subclasses"| FN["TyTy::FnType"]
        BT -->|"subclasses"| TUP["TyTy::TupleType"]
    end

    style BT fill:none,stroke:#000,stroke-width:1px
    style TBM fill:none,stroke:#000,stroke-width:1px
    style TK fill:none,stroke:#000,stroke-width:1px
    style ADT fill:none,stroke:#000,stroke-width:1px
    style FN fill:none,stroke:#000,stroke-width:1px
    style TUP fill:none,stroke:#000,stroke-width:1px
```

Sources: `[gcc/rust/typecheck/rust-tyty.h:52-249]`, `[gcc/rust/typecheck/rust-tyty.cc:41-190]()`

---

## 3. Trait Resolution and Type Bounds

Trait resolution determines whether a given type satisfies specific trait bounds (`TypeBoundPredicate`). This mechanism is managed by `TypeBoundsProbe` [gcc/rust/typecheck/rust-tyty-bounds.cc:30-42] and `TraitResolver` [gcc/rust/typecheck/rust-hir-trait-resolve.cc]().

`TypeBoundsProbe::scan()` queries registered trait implementation blocks and checks marker builtins [gcc/rust/typecheck/rust-tyty-bounds.cc:97-126] such as `Sized`, `Fn`, `FnMut`, and `FnOnce` [gcc/rust/typecheck/rust-tyty-bounds.cc:160-169] based on the receiver type kind [gcc/rust/typecheck/rust-tyty-bounds.cc:131-191]().

Sources: `[gcc/rust/typecheck/rust-tyty-bounds.cc:30-192]`, `[gcc/rust/typecheck/rust-tyty.h:95-187]()`

---

## 4. Type Checking Expressions and Items

Type checking traverses the HIR tree, inferring and validating types against the `rust-tyty` representation. 

* **`TypeCheckExpr`**: Implemented in `[gcc/rust/typecheck/rust-hir-type-check-expr.cc]`, it resolves expression types via `TypeCheckExpr::Resolve(HIR::Expr&)` [gcc/rust/typecheck/rust-hir-type-check-expr.cc:47-70] and handles language constructs such as `TupleIndexExpr` [gcc/rust/typecheck/rust-hir-type-check-expr.cc:87-172] and `BoxExpr` [gcc/rust/typecheck/rust-hir-type-check-expr.cc:194-221] with autoderef and box allocation checks.
* **`TypeCheckItem`**: Implemented in `[gcc/rust/typecheck/rust-hir-type-check-item.cc]`, it processes items, function signatures, and trait items, validating discriminants for `repr(C)` enums [gcc/rust/typecheck/rust-hir-type-check-item.cc:50-83] and managing pending function bodies [gcc/rust/typecheck/rust-hir-type-check-item.cc:87-122]().

Sources: `[gcc/rust/typecheck/rust-hir-type-check-expr.cc:47-221]`, `[gcc/rust/typecheck/rust-hir-type-check-item.cc:47-122]()`

---

## 5. Pattern Compilation and Checking

Pattern analysis spans both type checking and code generation phases:
1. **Type Checking Patterns**: `TypeCheckPattern::Resolve` (`[gcc/rust/typecheck/rust-hir-type-check-pattern.cc:37-47]`) evaluates patterns like `PathInExpression` (`[gcc/rust/typecheck/rust-hir-type-check-pattern.cc:50-159]`) and `TupleStructPattern` (`[gcc/rust/typecheck/rust-hir-type-check-pattern.cc:162-209]`), ensuring conformity with expected ADT variants.
2. **Pattern Compilation**: `CompilePatternCheckExpr` (`[gcc/rust/backend/rust-compile-pattern.cc:41-122]`) generates low-level comparison expressions and checks discriminants for enum patterns (`[gcc/rust/backend/rust-compile-pattern.cc:60-95]`) and literal patterns (`[gcc/rust/backend/rust-compile-pattern.cc:98-122]`) during match expression translation.

Sources: `[gcc/rust/typecheck/rust-hir-type-check-pattern.cc:37-209]`, `[gcc/rust/backend/rust-compile-pattern.cc:41-122]()`

---

## 6. Code Generation, Intrinsics, and Drop Handling

The code generation subsystem (`[gcc/rust/backend/]`) translates typed HIR nodes into GCC `tree` structures.

* **Expression Compilation**: `CompileExpr::Compile` (`[gcc/rust/backend/rust-compile-expr.cc:160-166]`) drives the visitor pattern over HIR expressions. Heap allocation via `Box<T>` is implemented in `compile_box` (`[gcc/rust/backend/rust-compile-expr.cc:100-131]`), which invokes `EXCHANGE_MALLOC` lang items and constructs internal record pointers.
* **Intrinsics and Drop Glue**: Platform intrinsics (`[gcc/rust/backend/rust-compile-platform-intrinsic.cc]`) and drop glue generation (`[gcc/rust/backend/rust-compile-drop.cc]`) manage cleanups, resource deallocation, and special compiler builtins.

Sources: `[gcc/rust/backend/rust-compile-expr.cc:52-166]`, `[gcc/rust/backend/rust-compile-pattern.cc]`, `[gcc/rust/backend/rust-compile-drop.cc]()`

---

## 7. Borrow Checking and Lints

Static analysis passes inspect the resolved HIR and type environment to emit lints and verify safety invariants.

* **Unused Checker**: `Analysis::UnusedChecker` (`[gcc/rust/checks/lints/unused/rust-unused-checker.cc:32-43]`, header at `[gcc/rust/checks/lints/unused/rust-unused-checker.h:29-60]`) traverses the crate to detect unused variables, unused mutable bindings, incorrect naming conventions (such as non-snake-case function names or non-upper-case statics), and redundant attributes (`[gcc/rust/checks/lints/unused/rust-unused-checker.cc:55-163]`).
* **Drop Analysis**: Drop checking and borrowed reference validation (`[gcc/rust/checks/errors/borrowck/rust-bir-drop-analysis.cc]`) analyze control flow paths to ensure safe resource relinquishment.

Sources: `[gcc/rust/checks/lints/unused/rust-unused-checker.cc:32-163]`, `[gcc/rust/checks/lints/unused/rust-unused-checker.h:29-60]()`

---


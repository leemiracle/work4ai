<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · extra page Function and Type Translation · fetched 2026-11-19 -->

# Function and Type Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/attributes.rs](source/rust_verify/src/attributes.rs)
- [source/rust_verify/src/rust_to_vir.rs](source/rust_verify/src/rust_to_vir.rs)
- [source/rust_verify/src/rust_to_vir_adts.rs](source/rust_verify/src/rust_to_vir_adts.rs)
- [source/rust_verify/src/rust_to_vir_base.rs](source/rust_verify/src/rust_to_vir_base.rs)
- [source/rust_verify/src/rust_to_vir_func.rs](source/rust_verify/src/rust_to_vir_func.rs)
- [source/rust_verify/src/rust_to_vir_global.rs](source/rust_verify/src/rust_to_vir_global.rs)

</details>



## Purpose and Scope

This page documents how Rust functions and types are translated from Rust's HIR/THIR representation into VIR (Verus Intermediate Representation). This translation occurs after Rust's type checking and before VIR validation and SST generation.

For information about expression translation, see [Expression Translation](#2.1.1). For the overall Rust to VIR pipeline, see [Rust to VIR Translation](#2.1).

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100](), [source/rust_verify/src/rust_to_vir_base.rs:1-50]()

## Overview

Function and type translation is the process of converting Rust's type-checked AST into VIR's functional representation. This involves:

1. **Function Translation**: Converting function signatures, bodies, parameters, and return types.
2. **Type Translation**: Mapping Rust types to VIR types with proper path resolution.
3. **ADT Translation**: Handling structs, enums, and unions with their variants and fields.
4. **Global/Const Handling**: Managing global constants, statics, and architecture configuration items.
5. **Call Resolution**: Resolving function calls, including trait method dispatch.

The translation preserves Verus-specific information like modes (spec/proof/exec), visibility, and verification attributes while erasing information irrelevant to verification.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100](), [source/rust_verify/src/rust_to_vir_base.rs:1-50]()

## Function Translation Pipeline

```mermaid
graph TB
    HIR["Rust HIR/THIR<br/>Function Definition"]
    CheckItemFn["check_item_fn<br/>(rust_to_vir_func.rs)"]
    SigTranslate["Signature Translation"]
    ParamTranslate["Parameter Translation"]
    BodyTranslate["Body Translation<br/>body_to_vir"]
    RetTypeTranslate["Return Type Translation"]
    AttrsProcess["Process Verifier Attributes<br/>(modes, specs, etc.)"]
    VIRFunc["VIR Function"]
    
    HIR --> CheckItemFn
    CheckItemFn --> SigTranslate
    CheckItemFn --> AttrsProcess
    SigTranslate --> ParamTranslate
    SigTranslate --> RetTypeTranslate
    CheckItemFn --> BodyTranslate
    ParamTranslate --> VIRFunc
    RetTypeTranslate --> VIRFunc
    BodyTranslate --> VIRFunc
    AttrsProcess --> VIRFunc
    
    subgraph SpecialHandling ["Special Handling"]
        ExternalFn["External Function<br/>handle_external_fn"]
        AutoSpec["Autospec Processing<br/>handle_autospec"]
    end
    
    CheckItemFn -.-> ExternalFn
    CheckItemFn -.-> AutoSpec
```
*Figure 1: Function Translation Data Flow*

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-177]()

### Entry Points

The main entry point for function translation is `check_item_fn`, which handles regular functions, trait methods, and impl block methods.

```mermaid
graph LR
    CheckItem["check_item<br/>(rust_to_vir.rs)"]
    ItemFn["ItemKind::Fn"]
    ItemConst["ItemKind::Const"]
    TraitMethod["Trait Method"]
    ImplMethod["Impl Method"]
    
    CheckItemFn["check_item_fn<br/>Main Entry Point"]
    CheckConst["check_item_const_or_static"]
    
    CheckItem --> ItemFn
    CheckItem --> ItemConst
    CheckItem --> TraitMethod
    CheckItem --> ImplMethod
    
    ItemFn --> CheckItemFn
    TraitMethod --> CheckItemFn
    ImplMethod --> CheckItemFn
    ItemConst --> CheckConst
```
*Figure 2: Entry Points for Items*

Sources: [source/rust_verify/src/rust_to_vir.rs:1-182](), [source/rust_verify/src/rust_to_vir_func.rs:1-50]()

### FnOrConstSig Abstraction

The `FnOrConstSig` enum unifies handling of function signatures and const items [source/rust_verify/src/rust_to_vir_func.rs:40-50]():

| Variant | Purpose | Key Methods |
|---------|---------|-------------|
| `Fn(&FnSig)` | Regular function signatures | `output_span()`, `safety()`, `item_kind()` [source/rust_verify/src/rust_to_vir_func.rs:61-90]() |
| `ConstVar(Typ)` | Const items as nullary functions | Returns `ItemKind::Const` [source/rust_verify/src/rust_to_vir_func.rs:85-90]() |

Sources: [source/rust_verify/src/rust_to_vir_func.rs:39-110]()

### Signature Translation

Function signature translation extracts parameters, return types, generics, and bounds, converting them into VIR structures.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100]()

### Autospec Mechanism

The autospec feature allows exec-mode functions to be called from spec-mode contexts by automatically generating spec-mode wrappers via `handle_autospec` [source/rust_verify/src/rust_to_vir_func.rs:136-177]():

| Attribute | Behavior | Generated Function |
|-----------|----------|-------------------|
| `#[verifier::when_used_as_spec(name)]` | User provides spec function | Redirects to user-provided function [source/rust_verify/src/rust_to_vir_func.rs:137-152]() |
| `#[verifier::allow_in_spec]` | Auto-generate from returns clause | Creates spec function from returns clause [source/rust_verify/src/rust_to_vir_func.rs:153-177]() |

Sources: [source/rust_verify/src/rust_to_vir_func.rs:120-271]()

## Global and Const Handling

Verus handles global constants, statics, and configuration items (such as `size_of` specifications) through early processing passes and the `FnOrConstSig` abstraction.

### Early Global Processing

Constants marked with special verifier attributes like `size_of_global` are processed early by `process_const_early` [source/rust_verify/src/rust_to_vir_global.rs:30-131](). This function extracts architecture word bit widths (e.g., ensuring `usize` or `isize` are consistently 32 or 64 bits) and records global layout information [source/rust_verify/src/rust_to_vir_global.rs:107-128]().

### Const Items as Nullary Functions

Using `FnOrConstSig` [source/rust_verify/src/rust_to_vir_func.rs:39-50](), constant items (`ItemKind::Const`) are unified with functions. A constant variable is treated as a function returning a `Typ` with zero parameters (`FnOrConstSigEnum::ConstVar`) [source/rust_verify/src/rust_to_vir_func.rs:43]().

Sources: [source/rust_verify/src/rust_to_vir_global.rs:30-131](), [source/rust_verify/src/rust_to_vir_func.rs:39-50]()

## Type Translation

### Path Translation

VIR uses `Path` to identify types and functions uniquely across crates [source/rust_verify/src/rust_to_vir_base.rs:27-31](). The translation from Rust `DefId` to VIR `Path` is handled by `def_id_to_vir_path` and `def_path_to_vir_path` [source/rust_verify/src/rust_to_vir_base.rs:45-76]().

Sources: [source/rust_verify/src/rust_to_vir_base.rs:40-192]()

### Type Conversion

Type conversion from rustc's `TyKind` to VIR's `TypX` is performed by `mid_ty_to_vir` (implemented in context). It maps primitive types, ADTs, tuples, and references into their corresponding VIR representation [source/rust_verify/src/rust_to_vir_base.rs:443-631]().

Sources: [source/rust_verify/src/rust_to_vir_base.rs:443-631]()

## ADT Translation

### Struct Translation

The `check_item_struct` function translates struct definitions, resolving their fields, transparency, and generic bounds [source/rust_verify/src/rust_to_vir_adts.rs:119-200]().

```mermaid
graph TB
    StructItem["StructItem"]
    CheckStruct["check_item_struct<br/>(rust_to_vir_adts.rs)"]
    CheckBounds["check_generics_bounds_with_polarity"]
    CheckVariant["check_variant_data"]
    VIRDatatype["DatatypeX"]

    StructItem --> CheckStruct
    CheckStruct --> CheckBounds
    CheckStruct --> CheckVariant
    CheckBounds --> VIRDatatype
    CheckVariant --> VIRDatatype
```
*Figure 3: Struct Translation Pipeline*

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:119-200]()

### Enum and Union Translation

Enums are translated via `check_item_enum` to process multiple variants, whereas unions enforce strict constraints (public exec-mode fields, no generics) [source/rust_verify/src/rust_to_vir_adts.rs:202-350]().

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:202-350]()

## Function Call Translation

Function calls are translated and resolved to specific static targets, dynamic dispatches, or resolved trait implementations depending on the item kind and context.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100]()

---


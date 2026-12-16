<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 3 Core Compiler Infrastructure · fetched 2026-11-17 -->

# Core Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [tests/ui/traits/next-solver/supertrait-hrtb-bound-var-indices.rs](tests/ui/traits/next-solver/supertrait-hrtb-bound-var-indices.rs)
- [tests/ui/type/type-name-basic.rs](tests/ui/type/type-name-basic.rs)

</details>



This section outlines foundational machinery shared across rustc’s compilation phases. It focuses on how compiler-wide context and queries relate to type representation, metadata, diagnostics, and other services; detailed subsystem behavior is left to the child pages. The central type APIs are exposed from `rustc_middle::ty`, and query definitions and plumbing are organized in `rustc_middle`. [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/query/mod.rs:1-22]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/query/mod.rs:1-22]()

## Architecture Overview

rustc’s shared infrastructure connects compiler context, demand-driven queries, common type representations, and cross-crate metadata. Other compiler services—including diagnostics, symbols, spans, attributes, lints, and target configuration—provide capabilities used across phases. This page is a map of those relationships, not a detailed implementation guide. [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:1-1]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:1-1]()

### Core Infrastructure Components

**Diagram: Shared infrastructure and representative code entities**

```mermaid
graph TB
    Ty["TyCtxt"]
    GC["GlobalCtxt"]
    Interners["CtxtInterners"]
    Queries["QuerySystem"]
    QueryDefs["rustc_middle/src/queries.rs"]
    CrateStore["CStore"]
    Metadata["EncodeContext"]
    Types["TyKind"]
    Ty --> GC
    GC --> Interners
    GC --> Queries
    QueryDefs --> Queries
    Queries --> Types
    CrateStore --> Metadata
    GC --> CrateStore
```

`TyCtxt`, `GlobalCtxt`, and `CtxtInterners` are part of the type-context implementation; `QuerySystem` is exported from the query module, while query definitions are declared in `rustc_middle/src/queries.rs`. The metadata cluster provides `CStore` and an `EncodeContext` that holds a `TyCtxt`. [compiler/rustc_middle/src/ty/mod.rs:75-78]() [compiler/rustc_middle/src/ty/context.rs:56-69]() [compiler/rustc_middle/src/ty/context.rs:143-159]() [compiler/rustc_middle/src/query/mod.rs:1-10]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:47-61]() [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:75-78]() [compiler/rustc_middle/src/ty/context.rs:56-69]() [compiler/rustc_middle/src/ty/context.rs:143-159]() [compiler/rustc_middle/src/query/mod.rs:1-10]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:47-61]() [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]()

### Shared data and cross-crate access

**Diagram: From compiler concepts to code entities**

```mermaid
flowchart LR
    TypeContext["type context"] --> TyCtxt["TyCtxt"]
    TypeRepresentation["type representation"] --> TyKind["TyKind"]
    DemandDrivenWork["demand-driven work"] --> QueryAPI["TyCtxt query methods"]
    QueryAPI --> QueryDefinitions["rustc_middle/src/queries.rs"]
    ExternalCrateData["external crate metadata"] --> CrateStore["CStore"]
    CrateStore --> Loader["MetadataLoader"]
    MetadataEncoding["metadata encoding"] --> Encoder["EncodeContext"]
    MetadataDecoding["metadata decoding"] --> Decoder["CrateMetadata"]
```

These names connect the high-level concepts to code readers can search for: `TyKind` is the type representation parameterized by `TyCtxt`; query definitions generate methods on `TyCtxt`; and the metadata crate includes storage, loader, encoding, and decoded-metadata entities. [compiler/rustc_middle/src/ty/sty.rs:36-39]() [compiler/rustc_middle/src/queries.rs:32-38]() [compiler/rustc_metadata/src/creader.rs:47-61]() [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]() [compiler/rustc_metadata/src/rmeta/decoder.rs:92-99]()

Sources: [compiler/rustc_middle/src/ty/sty.rs:36-39]() [compiler/rustc_middle/src/queries.rs:32-38]() [compiler/rustc_metadata/src/creader.rs:47-61]() [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]() [compiler/rustc_metadata/src/rmeta/decoder.rs:92-99]()

## Type Context (`TyCtxt`)

`TyCtxt` is described in `rustc_middle::ty` as the compiler’s central data structure, alongside `Ty`, which represents type semantics. The context implementation includes `GlobalCtxt`, query-system integration, and the interners used for compiler data. [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/ty/mod.rs:75-78]() [compiler/rustc_middle/src/ty/context.rs:56-69]()

The shared type representation includes `TyKind`, re-exported from `rustc_type_ir` with `TyCtxt` as its interner parameter. The interner abstraction in `rustc_type_ir` is intended to let rustc and rust-analyzer instantiate shared type IR using implementation-specific types and context. For details, see [Type Context and Query System](#3.1). [compiler/rustc_middle/src/ty/sty.rs:36-39]() [compiler/rustc_type_ir/src/interner.rs:29-49]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/ty/mod.rs:75-78]() [compiler/rustc_middle/src/ty/context.rs:56-69]() [compiler/rustc_middle/src/ty/sty.rs:36-39]() [compiler/rustc_type_ir/src/interner.rs:29-49]()

## Query System

The query system represents core compiler processes as demand-driven functions from keys to values. Results are cached, and some results can be reused from a prior compilation. Query definitions are expanded into `TyCtxt` methods, provider structures, caching, and dependency-graph integration. [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_middle/src/queries.rs:32-44]()

The query module exposes `QuerySystem`, query caches, and query-job types. The generated API and plumbing connect requests to providers; the implementation details of dependency tracking, incremental persistence, and execution belong in [Type Context and Query System](#3.1). [compiler/rustc_middle/src/query/mod.rs:1-22]() [compiler/rustc_middle/src/queries.rs:10-18]()

**Diagram: Query request path**

```mermaid
flowchart LR
    Request["query request"] --> TyCtxtMethod["TyCtxt query method"]
    TyCtxtMethod --> QuerySystem["QuerySystem"]
    QuerySystem --> Cache["QueryCache"]
    Cache -->|"cache miss"| Provider["query provider"]
    Provider --> Result["query result"]
```

The query definitions documentation identifies `TyCtxt` methods, provider functions, caching, and dependency-graph integration as products of query expansion. The query module exports the relevant system and cache types. [compiler/rustc_middle/src/queries.rs:32-38]() [compiler/rustc_middle/src/query/mod.rs:1-10]()

Sources: [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_middle/src/queries.rs:32-44]() [compiler/rustc_middle/src/query/mod.rs:1-22]()

## Metadata and Cross-Crate Information

The metadata subsystem loads and exposes information about dependencies. `CStore` owns crate metadata and receives a `MetadataLoader` for retrieving raw metadata bytes from libraries. The metadata format is backend-independent according to the loader interface. [compiler/rustc_metadata/src/creader.rs:47-61]()

The `EncodeContext` serializes compiler data using the current `TyCtxt`; the decoder represents validated metadata bytes with `MetadataBlob` and stores decoded crate-level information in `CrateMetadata`. This provides the cross-crate information path used by the compiler. For details, see [Metadata and Cross-Crate Information](#3.3). [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]() [compiler/rustc_metadata/src/rmeta/decoder.rs:50-74]() [compiler/rustc_metadata/src/rmeta/decoder.rs:92-99]()

Sources: [compiler/rustc_metadata/src/creader.rs:47-61]() [compiler/rustc_metadata/src/rmeta/encoder.rs:56-61]() [compiler/rustc_metadata/src/rmeta/decoder.rs:50-74]() [compiler/rustc_metadata/src/rmeta/decoder.rs:92-99]()

## Error Handling and Diagnostics

Diagnostics are part of the shared compiler infrastructure, and type-related code uses diagnostic types such as `Diag`, `ErrorGuaranteed`, and `MultiSpan`. Inference error reporting also tracks the origins and spans of constraints so errors can be explained after inference has accumulated them. [compiler/rustc_middle/src/ty/mod.rs:37-38]() [compiler/rustc_middle/src/ty/context.rs:33-33]() [compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs:1-15]()

The error-reporting subsystem has its own builders, emitters, structured messages, and output formats. For details, see [Error Handling and Diagnostics](#3.2). [compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs:48-59]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:37-38]() [compiler/rustc_middle/src/ty/context.rs:33-33]() [compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs:1-15]() [compiler/rustc_trait_selection/src/error_reporting/infer/mod.rs:48-59]()

## Symbol Management and Feature Gates

The type context uses `Symbol` and the shared feature definitions; for example, its feature-related implementation delegates feature checks to `rustc_feature::Features`. Metadata encoding also maintains a symbol index table, showing that symbols participate in serialized compiler data. For details on symbol interning, feature declarations, and gate enforcement, see [Symbol Management and Feature Gates](#3.4). [compiler/rustc_middle/src/ty/context.rs:112-135]() [compiler/rustc_middle/src/ty/context.rs:43-46]() [compiler/rustc_metadata/src/rmeta/encoder.rs:81-85]()

Sources: [compiler/rustc_middle/src/ty/context.rs:112-135]() [compiler/rustc_middle/src/ty/context.rs:43-46]() [compiler/rustc_metadata/src/rmeta/encoder.rs:81-85]()

## Span and Source Location Tracking

`Span` is used throughout compiler data, including as an associated type in the shared interner abstraction. Metadata encoding has dedicated handling for spans and source files, while metadata decoding maintains imported source-map information and per-crate hygiene state. These facilities connect source locations and macro context to compiler operations and persisted metadata. [compiler/rustc_type_ir/src/interner.rs:113-114]() [compiler/rustc_metadata/src/rmeta/encoder.rs:70-87]() [compiler/rustc_metadata/src/rmeta/decoder.rs:117-123]() [compiler/rustc_metadata/src/rmeta/decoder.rs:148-153]()

For details on source maps, hygiene, and span encoding, see [Span and Source Location Tracking](#3.5). [compiler/rustc_metadata/src/rmeta/encoder.rs:70-87]() [compiler/rustc_metadata/src/rmeta/decoder.rs:148-153]()

Sources: [compiler/rustc_type_ir/src/interner.rs:113-114]() [compiler/rustc_metadata/src/rmeta/encoder.rs:70-87]() [compiler/rustc_metadata/src/rmeta/decoder.rs:117-123]() [compiler/rustc_metadata/src/rmeta/decoder.rs:148-153]()

## Attribute Processing and Validation

Attribute-related information is shared across compiler components: the type context imports attribute lookup helpers and structured code-generation attributes, and metadata encoding handles cross-crate attributes. This page does not detail attribute parsing or validation. See [Attribute Processing and Validation](#3.6). [compiler/rustc_middle/src/ty/context.rs:20-21]() [compiler/rustc_middle/src/ty/context.rs:63-64]() [compiler/rustc_metadata/src/rmeta/encoder.rs:11-12]()

Sources: [compiler/rustc_middle/src/ty/context.rs:20-21]() [compiler/rustc_middle/src/ty/context.rs:63-64]() [compiler/rustc_metadata/src/rmeta/encoder.rs:11-12]()

## Lint System

Lint-related types are used in compiler-wide query definitions and in the type context; the query definitions include lint expectation types, and the context imports lint definitions. How lint registration, passes, and levels work is covered in [Lint System](#3.7). [compiler/rustc_middle/src/queries.rs:73-84]() [compiler/rustc_middle/src/ty/context.rs:40-42]()

Sources: [compiler/rustc_middle/src/queries.rs:73-84]() [compiler/rustc_middle/src/ty/context.rs:40-42]()

## Target and Platform Support

Target information is used when loading crate metadata: `MetadataLoader` accepts a `Target` when retrieving metadata from an rlib or dylib. Target configuration also appears in metadata-related types. For details on target specifications and platform support, see [Target and Platform Support](#3.8). [compiler/rustc_metadata/src/creader.rs:47-56]() [compiler/rustc_metadata/src/creader.rs:38-38]() [compiler/rustc_metadata/src/rmeta/mod.rs:48-53]()

Sources: [compiler/rustc_metadata/src/creader.rs:47-56]() [compiler/rustc_metadata/src/creader.rs:38-38]() [compiler/rustc_metadata/src/rmeta/mod.rs:48-53]()

## Trait System and Solver

Type representation and query definitions include trait references, predicates, solver inputs, and trait-related query results. The shared `Interner` abstraction also specifies context operations used by the solver. These are high-level connections only; solver algorithms, coherence, and obligation resolution are covered in [Trait System and Solver](#3.9). [compiler/rustc_middle/src/ty/mod.rs:84-92]() [compiler/rustc_middle/src/queries.rs:104-114]() [compiler/rustc_type_ir/src/interner.rs:29-49]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:84-92]() [compiler/rustc_middle/src/queries.rs:104-114]() [compiler/rustc_type_ir/src/interner.rs:29-49]()

## Stable MIR (StableMIR / rustc_public)

The type pretty-printer documents a helper used by `rustc_public` and downstream rustc drivers, illustrating one point of contact between compiler internals and external consumers. The stable API and bridge are covered in [Stable MIR (StableMIR / rustc_public)](#3.10). [compiler/rustc_middle/src/ty/print/pretty.rs:108-110]()

Sources: [compiler/rustc_middle/src/ty/print/pretty.rs:108-110]()

## Const Evaluation and the Interpreter

The type context includes MIR interpreter allocation and constant-related types; the type module also exposes constant and valtree representations. These connect compile-time evaluation to shared type and query infrastructure. For details on `InterpCx`, const-evaluation queries, validity, and the memory model, see [Const Evaluation and the Interpreter](#3.11). [compiler/rustc_middle/src/ty/context.rs:66-67]() [compiler/rustc_middle/src/ty/mod.rs:70-73]() [compiler/rustc_middle/src/queries.rs:96-99]()

Sources: [compiler/rustc_middle/src/ty/context.rs:66-67]() [compiler/rustc_middle/src/ty/mod.rs:70-73]() [compiler/rustc_middle/src/queries.rs:96-99]()

Together, these shared systems provide compiler phases with common context, cached computations, type representations, diagnostics, and cross-crate data. Consult the linked child pages for implementation details of each subsystem. [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:47-61]()

Sources: [compiler/rustc_middle/src/ty/mod.rs:1-8]() [compiler/rustc_middle/src/queries.rs:1-18]() [compiler/rustc_metadata/src/creader.rs:47-61]()

---


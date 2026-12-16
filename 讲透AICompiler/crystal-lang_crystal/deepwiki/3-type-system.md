<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 3 Type System · fetched 2026-11-17 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This document provides a high-level overview of Crystal's sophisticated type system, detailing its core architecture, representation of types, type inference mechanisms during semantic analysis, and how type information drives method resolution and code generation.

Crystal's type system combines static typing guarantees with global whole-program type inference, allowing developers to write expressive code without excessive type annotations while maintaining compile-time type safety.

For in-depth technical details, refer to the child pages:
- [Type Hierarchy and Relationships](#3.1) — Document the `Type` class hierarchy including `NamedType`, `ModuleType`, `ClassType`, `PrimitiveType`, `UnionType`, and their relationships
- [Generic Types and Type Parameters](#3.2) — Explain generic type instantiation, type parameter resolution, and the `generic_types` cache
- [Method Resolution and Dispatch](#3.3) — Detail how method calls are resolved including `lookup_matches`, signature matching, default/splat arguments, and `def_instances` cache
- [Type Restrictions and Overload Resolution](#3.4) — Explain `restriction_of?`, `compare_strictness`, and the `restrict` method for method overload resolution and type filtering
- [Type Declaration and Inference](#3.5) — Document `TypeDeclarationVisitor`, `TypeGuessVisitor`, `TypeDeclarationProcessor`, enums and exhaustiveness checking

Sources: [src/compiler/crystal/types.cr:5-6]()

---

## Type Hierarchy

The foundation of Crystal's type system is the abstract base class `Crystal::Type` [src/compiler/crystal/types.cr:5-6](). Subclasses represent namespaces, modules, classes, primitive types, and unions.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Type["Crystal::Type"]
        NamedType["Crystal::NamedType"]
        ModuleType["Crystal::ModuleType"]
        ClassType["Crystal::ClassType"]
        NonGenericClassType["Crystal::NonGenericClassType"]
        GenericClassType["Crystal::GenericClassType"]
        UnionType["Crystal::UnionType"]
        MetaclassType["Crystal::MetaclassType"]
    end

    Type --> NamedType
    Type --> UnionType
    Type --> MetaclassType
    NamedType --> ModuleType
    ModuleType --> ClassType
    ClassType --> NonGenericClassType
    ClassType --> GenericClassType
```
*Figure 3.1: Type Hierarchy Mapping to Code Entities.*

Every type belongs to a `Program` instance [src/compiler/crystal/types.cr:8-12](), maintains a namespace [src/compiler/crystal/types.cr:30-34](), and has a unique `opaque_id` [src/compiler/crystal/types.cr:24-28](). Methods and metadata are attached directly to type entities.

For details, see [Type Hierarchy and Relationships](#3.1).

Sources: [src/compiler/crystal/types.cr:5-127]()

---

## Type Representations

Crystal handles several primary categories of type representations:

| Category | Description | Key Code Entity |
| --- | --- | --- |
| **Primitives** | Low-level types mapping directly to machine or LLVM representations (`Int32`, `Bool`, etc.) | `Crystal::PrimitiveType` [src/compiler/crystal/types.cr:5-5]() |
| **Generics** | Parameterized types with unbound parameters or concrete instantiations | `Crystal::GenericClassType`, `Crystal::GenericClassInstanceType` [src/compiler/crystal/types.cr:57-60]() |
| **Unions** | Combined types representing multiple possibilities (e.g. `Int32 | String`) | `Crystal::UnionType` [src/compiler/crystal/program.cr:75-82]() |

Union types are managed via a global cache in `Program#unions` [src/compiler/crystal/program.cr:75-82](), indexed by sorted opaque IDs, ensuring that equivalent unions share a single canonical type representation.

For details, see [Generic Types and Type Parameters](#3.2).

Sources: [src/compiler/crystal/types.cr:57-60](), [src/compiler/crystal/program.cr:75-82]()

---

## Type Inference and Variable Tracking

Type inference during semantic analysis is driven by visitors like `Crystal::MainVisitor`, which tracks variable assignments and infers expression types across control flow.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MainVisitor["Crystal::MainVisitor"]
        Vars["MainVisitor#vars"]
        MetaVars["MainVisitor#meta_vars"]
        Call["Crystal::Call"]
        LookupMatches["Crystal::Call#lookup_matches"]
        CompareStrictness["Crystal::DefWithMetadata#compare_strictness"]
    end

    MainVisitor --> Vars
    MainVisitor --> MetaVars
    MainVisitor --> Call
    Call --> LookupMatches
    LookupMatches --> CompareStrictness
```
*Figure 3.2: Type Inference and Method Dispatch Code Entities.*

- `@vars` stores variable types at the current execution point [src/compiler/crystal/semantic/main_visitor.cr:60-63]().
- `@meta_vars` tracks cumulative assignment types over all execution paths, guiding memory allocation [src/compiler/crystal/semantic/main_visitor.cr:65-66]().

For details, see [Type Declaration and Inference](#3.5).

Sources: [src/compiler/crystal/semantic/main_visitor.cr:38-66]()

---

## Method Resolution and Dispatch

When method calls are encountered, `Crystal::Call#recalculate` [src/compiler/crystal/semantic/call.cr:36-112]() invokes `lookup_matches` [src/compiler/crystal/semantic/call.cr:114-136]() to find valid method definitions. 

Overload resolution compares candidate strictness using `Crystal::DefWithMetadata#compare_strictness` [src/compiler/crystal/semantic/restrictions.cr:69-163]() to order overloads correctly. Selected methods are instantiated and compiled into LLVM IR via `Crystal::CodeGenVisitor`.

For details, see [Method Resolution and Dispatch](#3.3) and [Type Restrictions and Overload Resolution](#3.4).

Sources: [src/compiler/crystal/semantic/call.cr:36-136](), [src/compiler/crystal/semantic/restrictions.cr:69-163]()

---

## Child Pages

- [Type Hierarchy and Relationships](#3.1) — Document the `Type` class hierarchy including `NamedType`, `ModuleType`, `ClassType`, `PrimitiveType`, `UnionType`, and their relationships
- [Generic Types and Type Parameters](#3.2) — Explain generic type instantiation, type parameter resolution, and the `generic_types` cache
- [Method Resolution and Dispatch](#3.3) — Detail how method calls are resolved including `lookup_matches`, signature matching, default/splat arguments, and `def_instances` cache
- [Type Restrictions and Overload Resolution](#3.4) — Explain `restriction_of?`, `compare_strictness`, and the `restrict` method for method overload resolution and type filtering
- [Type Declaration and Inference](#3.5) — Document `TypeDeclarationVisitor`, `TypeGuessVisitor`, `TypeDeclarationProcessor`, enums and exhaustiveness checking

---


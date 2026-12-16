<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 5 Standard Library · fetched 2026-11-19 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Control/Basic.lean](src/Init/Control/Basic.lean)
- [src/Init/Core.lean](src/Init/Core.lean)
- [src/Init/Data/Array.lean](src/Init/Data/Array.lean)
- [src/Init/Data/Array/Basic.lean](src/Init/Data/Array/Basic.lean)
- [src/Init/Data/Array/Bootstrap.lean](src/Init/Data/Array/Bootstrap.lean)
- [src/Init/Data/Array/Erase.lean](src/Init/Data/Array/Erase.lean)
- [src/Init/Data/Array/Find.lean](src/Init/Data/Array/Find.lean)
- [src/Init/Data/Array/Lemmas.lean](src/Init/Data/Array/Lemmas.lean)
- [src/Init/Data/Array/Zip.lean](src/Init/Data/Array/Zip.lean)
- [src/Init/Data/List.lean](src/Init/Data/List.lean)
- [src/Init/Data/List/Basic.lean](src/Init/Data/List/Basic.lean)
- [src/Init/Data/List/Erase.lean](src/Init/Data/List/Erase.lean)
- [src/Init/Data/List/Find.lean](src/Init/Data/List/Find.lean)
- [src/Init/Data/List/Impl.lean](src/Init/Data/List/Impl.lean)
- [src/Init/Data/List/Lemmas.lean](src/Init/Data/List/Lemmas.lean)
- [src/Init/Data/List/MinMax.lean](src/Init/Data/List/MinMax.lean)
- [src/Init/Data/List/Nat/Basic.lean](src/Init/Data/List/Nat/Basic.lean)
- [src/Init/Data/List/Nat/Find.lean](src/Init/Data/List/Nat/Find.lean)
- [src/Init/Data/List/Nat/Range.lean](src/Init/Data/List/Nat/Range.lean)
- [src/Init/Data/List/Nat/TakeDrop.lean](src/Init/Data/List/Nat/TakeDrop.lean)
- [src/Init/Data/List/Range.lean](src/Init/Data/List/Range.lean)
- [src/Init/Data/List/Sublist.lean](src/Init/Data/List/Sublist.lean)
- [src/Init/Data/List/TakeDrop.lean](src/Init/Data/List/TakeDrop.lean)
- [src/Init/Data/List/ToArray.lean](src/Init/Data/List/ToArray.lean)
- [src/Init/Data/List/Zip.lean](src/Init/Data/List/Zip.lean)
- [src/Init/Data/String/Basic.lean](src/Init/Data/String/Basic.lean)
- [src/Init/Data/String/Bootstrap.lean](src/Init/Data/String/Bootstrap.lean)
- [src/Init/Data/String/Decode.lean](src/Init/Data/String/Decode.lean)
- [src/Init/Data/String/Extra.lean](src/Init/Data/String/Extra.lean)
- [src/Init/Data/ToString/Name.lean](src/Init/Data/ToString/Name.lean)
- [src/Init/Data/Vector.lean](src/Init/Data/Vector.lean)
- [src/Init/Data/Vector/Algebra.lean](src/Init/Data/Vector/Algebra.lean)
- [src/Init/Data/Vector/Basic.lean](src/Init/Data/Vector/Basic.lean)
- [src/Init/Data/Vector/Erase.lean](src/Init/Data/Vector/Erase.lean)
- [src/Init/Data/Vector/Find.lean](src/Init/Data/Vector/Find.lean)
- [src/Init/Data/Vector/Lemmas.lean](src/Init/Data/Vector/Lemmas.lean)
- [src/Init/Data/Vector/Zip.lean](src/Init/Data/Vector/Zip.lean)
- [src/Init/GetElem.lean](src/Init/GetElem.lean)
- [src/Init/Grind/Ring/CommSolver.lean](src/Init/Grind/Ring/CommSolver.lean)
- [src/Init/Prelude.lean](src/Init/Prelude.lean)
- [src/Init/SimpLemmas.lean](src/Init/SimpLemmas.lean)
- [src/Init/System/FilePath.lean](src/Init/System/FilePath.lean)
- [src/Init/WF.lean](src/Init/WF.lean)
- [src/Lean/Data/Json/Printer.lean](src/Lean/Data/Json/Printer.lean)
- [src/Lean/Data/Name.lean](src/Lean/Data/Name.lean)
- [src/Lean/Data/Trie.lean](src/Lean/Data/Trie.lean)
- [src/Lean/Linter/List.lean](src/Lean/Linter/List.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)

</details>



The Standard Library in Lean 4 consists of the **Init** library, which provides foundational types, core data structures, and mathematical infrastructure. This library is automatically imported into all Lean code and serves as the basis for all user programs and proofs.

This page covers the overall organization and conventions of the standard library. For detailed information about specific data structures, see [Collection Types](#5.1), [BitVector Library](#5.2), and [Foundational Types and Operations](#5.3).

## Purpose and Scope

The Init library provides:
- **Foundational types**: `Eq`, `Prop`, `Bool`, `Nat`, `Int`, logical connectives, well-founded recursion.
- **Core data structures**: `List`, `Array`, `Vector`, `BitVec`, `HashMap`, `HashSet`, and `String`.
- **Monadic infrastructure**: `Monad`, `MonadControl`, `ForIn` abstractions.
- **Automation support**: Thousands of `@[simp]` and `@[grind]` lemmas, decidable instances, and normalization procedures.

The standard library is distinguished by its role as the foundational layer that everything else builds upon. It is part of the Lean compiler itself and is optimized for both verification and code generation.

Sources: [src/Init/Prelude.lean:1-22](), [src/Init/Core.lean:1-20]()

## Module Organization

```mermaid
graph TB
    Prelude["Init/Prelude.lean<br/>First import, basic definitions"]
    Core["Init/Core.lean<br/>Core datatypes & typeclasses"]
    
    subgraph "Foundational Types"
        Bool["Init/Data/Bool.lean"]
        Nat["Init/Data/Nat/"]
        Int["Init/Data/Int/"]
        Fin["Init/Data/Fin/"]
        String["Init/Data/String/"]
    end
    
    subgraph "Collection Types"
        List["Init/Data/List/<br/>Basic, Lemmas, Find, Sublist"]
        Array["Init/Data/Array/<br/>Basic, Lemmas, Mem"]
        Vector["Init/Data/Vector/<br/>Basic, Lemmas"]
        HashMap["Init/Data/HashMap"]
    end
    
    subgraph "Specialized Types"
        BitVec["Init/Data/BitVec/<br/>Basic, Lemmas, Bitblast"]
        Range["Init/Data/Range"]
        Thunk["Thunk<br/>Lazy evaluation"]
    end
    
    subgraph "Automation Support"
        SimpLemmas["Init/SimpLemmas.lean"]
        PropLemmas["Init/PropLemmas.lean"]
        Grind["Init/Grind/"]
        BinderPredicates["Init/BinderPredicates.lean"]
    end
    
    Prelude --> Core
    Core --> Bool
    Core --> Nat
    Core --> String
    Bool --> Int
    Nat --> Int
    Nat --> Fin
    
    Core --> List
    List --> Array
    Array --> Vector
    List --> HashMap
    
    Nat --> BitVec
    List --> Range
    Core --> Thunk
    
    Core --> SimpLemmas
    SimpLemmas --> PropLemmas
    PropLemmas --> Grind
    
    List -.-> BinderPredicates
    Array -.-> BinderPredicates
```

The Init library follows a carefully orchestrated import hierarchy. `Init/Prelude.lean` is the first file imported in any Lean module [src/Init/Prelude.lean:8-15]() and sets up primitive types like `PUnit`, `Unit`, `True`, `False`, `Eq`, and `Quot`. From there, the hierarchy builds up through numeric types, collections, and automation support.

Sources: [src/Init/Prelude.lean:1-30](), [src/Init/Core.lean:1-30](), [src/Init/Data/List/Basic.lean:1-70](), [src/Init/Data/Array/Basic.lean:1-30]()

## Prelude and Core Types

```mermaid
graph LR
    subgraph "Init/Prelude.lean"
        PUnit["PUnit<br/>Universe-polymorphic unit"]
        Unit["Unit<br/>Type-level unit"]
        True["True<br/>Trivial proposition"]
        False["False<br/>Empty proposition"]
        Empty["Empty<br/>Empty type"]
        Eq["Eq<br/>Equality relation"]
        Quot["Quot<br/>Quotient types"]
        HEq["HEq<br/>Heterogeneous equality"]
        Bool["Bool<br/>false | true"]
        id["id<br/>Identity function"]
    end
    
    subgraph "Init/Core.lean"
        Iff["Iff (↔)<br/>Logical equivalence"]
        Sum["Sum (⊕)<br/>Disjoint union"]
        Sigma["Sigma (Σ)<br/>Dependent pairs"]
        Exists["Exists (∃)<br/>Existential quantification"]
        Subtype["Subtype {x // p}<br/>Refined types"]
        Thunk["Thunk<br/>Lazy/cached evaluation"]
        Decidable["Decidable<br/>Decidability"]
    end
    
    Eq --> HEq
    Bool --> Decidable
    Eq --> Iff
```

The `Init/Prelude.lean` module is the foundation of Lean's type system. It defines equality (`Eq`) [src/Init/Prelude.lean:73-77](), Boolean values (`Bool`) [src/Init/Prelude.lean:107-111](), and the universe-polymorphic unit type (`PUnit`) [src/Init/Prelude.lean:42-44](). These definitions have built-in kernel support and are used throughout the elaboration pipeline.

`Init/Core.lean` extends the prelude with logical equivalence (`Iff`) [src/Init/Core.lean:188-195](), the `Thunk` type for lazy evaluation [src/Init/Core.lean:118-129](), and the `Decidable` typeclass, which enables computation from proofs.

Sources: [src/Init/Prelude.lean:40-150](), [src/Init/Core.lean:108-200]()

## Collection Type Relationships

```mermaid
graph TB
    subgraph "List α"
        ListNil["[] : List α"]
        ListCons["(::) : α → List α → List α"]
        ListOps["length, getElem, set,<br/>map, filter, append"]
    end
    
    subgraph "Array α"
        ArrayMk["Array.mk : List α → Array α"]
        ArrayToList["toList : Array α → List α"]
        ArrayOps["size, getElem, set,<br/>push, pop, swap"]
    end
    
    subgraph "Vector α n"
        VectorMk["Vector.mk : (xs : Array α) →<br/>xs.size = n → Vector α n"]
        VectorToArray["toArray : Vector α n → Array α"]
        VectorOps["getElem, set, append,<br/>extract, eraseIdx"]
    end
    
    subgraph "String"
        StringData["String.data : String → List Char"]
        StringFromUTF8["String.fromUTF8? : ByteArray → Option String"]
    end
    
    ListOps --> ArrayMk
    ArrayMk --> ArrayToList
    ArrayToList -.-> ListOps
    ArrayOps --> VectorMk
    VectorMk --> VectorToArray
    
    ListOps --> StringData
    StringFromUTF8 -.-> String
```

Lean's collection types form a refinement hierarchy:
- **`List α`**: Inductive linked list, the most fundamental collection [src/Init/Data/List/Basic.lean:17-66]().
- **`Array α`**: Wrapper around `List α` (in the logic) with C-backed operations for efficiency [src/Init/Data/Array/Basic.lean:158-176]().
- **`Vector α n`**: A structure wrapping an `Array α` with a proof that its size is exactly `n` [src/Init/Data/Vector/Basic.lean:32-37]().
- **`String`**: Represented as a `ByteArray` internally but viewed logically through its character list via `String.data` [src/Init/Data/String/Basic.lean:28-32]().

For details, see [Collection Types](#5.1).

Sources: [src/Init/Data/List/Basic.lean:75-100](), [src/Init/Data/Array/Basic.lean:41-60](), [src/Init/Data/Vector/Basic.lean:31-40](), [src/Init/Data/String/Basic.lean:23-32]()

## Lemma Organization and Automation

The standard library contains extensive automation support through **lemma attributes**:

- **`@[simp]`**: Marks lemmas for the `simp` tactic. For example, `List.length_append` simplifies `(xs ++ ys).length` to `xs.length + ys.length`.
- **`@[grind]`**: Marks patterns for the `grind` tactic's E-matching engine [src/Init/Data/List/Lemmas.lean:106-108](). These enable automatic instantiation of quantified formulas.
- **`@[bitvec_to_nat]`**: Used in the bit-vector library to reduce BitVec operations to Nat for solver processing.

Each data structure module has a corresponding `Lemmas.lean` file with hundreds of theorems covering special cases, interactions between operations, and normal form conversions. For instance, `Init.Data.List.Lemmas` provides a comprehensive theory of `List` operations [src/Init/Data/List/Lemmas.lean:26-43]().

Sources: [src/Init/Data/List/Lemmas.lean:1-90](), [src/Init/Data/Array/Lemmas.lean:1-100](), [src/Init/Data/Vector/Lemmas.lean:1-50]()

## Decidability and Indexing

Lean uses the `GetElem` class to implement unified indexing notation `xs[i]` for various types [src/Init/GetElem.lean:69-77](). This system supports:
- **Safe indexing**: `xs[i]` with a proof side-condition (e.g., `i < xs.size`) [src/Init/GetElem.lean:81-82]().
- **Option indexing**: `xs[i]?` which returns `none` if out of bounds [src/Init/GetElem.lean:93-100]().
- **Panicking indexing**: `xs[i]!` which returns a default value and panics if out of bounds [src/Init/GetElem.lean:107-108]().

Decidability instances (e.g., `DecidableEq`) are provided early in the import chain to allow early use of Boolean-based branching [src/Init/Core.lean:17-19]().

Sources: [src/Init/GetElem.lean:69-110](), [src/Init/Core.lean:17-20]()

## Child Pages

- [Collection Types](#5.1) — List, Array, and Vector types with their operations, lemmas, and optimization strategies.
- [BitVector Library](#5.2) — BitVec type, bitwise operations, bit-blasting infrastructure, and verification support.
- [Foundational Types and Operations](#5.3) — Core types (Eq, Prop, Nat, Bool), logical connectives, well-founded recursion, and monadic infrastructure.
- [Iterators and Data Pipelines](#5.4) — The Init.Data.Iterators abstraction for composable, verified iteration over collections.
- [Async, Sync, and Networking](#5.5) — Concurrency primitives (Mutex, Channel) and HTTP/1.1 server infrastructure.
- [Do-Notation Verification Framework](#5.6) — Hoare triple system and WP calculus for verifying monadic programs.

---


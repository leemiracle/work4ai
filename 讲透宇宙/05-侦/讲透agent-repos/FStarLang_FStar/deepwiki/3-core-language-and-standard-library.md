<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 3 Core Language and Standard Library · fetched 2026-11-19 -->

# Core Language and Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tactics/Logic.fst](examples/tactics/Logic.fst)
- [examples/tactics/RewriteTactic.fst](examples/tactics/RewriteTactic.fst)
- [examples/tactics/Simplifier.fst](examples/tactics/Simplifier.fst)
- [examples/tactics/Tautology.fst](examples/tactics/Tautology.fst)
- [tests/tactics/Raise.fst](tests/tactics/Raise.fst)
- [ulib/FStar.List.Pure.Base.fst](ulib/FStar.List.Pure.Base.fst)
- [ulib/FStar.List.Pure.Properties.fst](ulib/FStar.List.Pure.Properties.fst)
- [ulib/FStar.List.Pure.fst](ulib/FStar.List.Pure.fst)
- [ulib/FStar.List.Tot.Base.fst](ulib/FStar.List.Tot.Base.fst)
- [ulib/FStar.List.Tot.Properties.fst](ulib/FStar.List.Tot.Properties.fst)
- [ulib/FStar.List.Tot.fst](ulib/FStar.List.Tot.fst)
- [ulib/FStar.List.fst](ulib/FStar.List.fst)
- [ulib/FStar.Pervasives.fst](ulib/FStar.Pervasives.fst)
- [ulib/FStar.Pervasives.fsti](ulib/FStar.Pervasives.fsti)
- [ulib/FStar.Reflection.Formula.fst](ulib/FStar.Reflection.Formula.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fst](ulib/FStar.ReflexiveTransitiveClosure.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fsti](ulib/FStar.ReflexiveTransitiveClosure.fsti)
- [ulib/FStar.Seq.Base.fst](ulib/FStar.Seq.Base.fst)
- [ulib/FStar.Seq.Base.fsti](ulib/FStar.Seq.Base.fsti)
- [ulib/FStar.Seq.Properties.fst](ulib/FStar.Seq.Properties.fst)
- [ulib/FStar.Seq.Properties.fsti](ulib/FStar.Seq.Properties.fsti)
- [ulib/FStar.Seq.fst](ulib/FStar.Seq.fst)
- [ulib/FStar.Tactics.Derived.fst](ulib/FStar.Tactics.Derived.fst)
- [ulib/FStar.Tactics.Effect.fst](ulib/FStar.Tactics.Effect.fst)
- [ulib/FStar.Tactics.Effect.fsti](ulib/FStar.Tactics.Effect.fsti)
- [ulib/FStar.Tactics.Logic.fst](ulib/FStar.Tactics.Logic.fst)
- [ulib/FStar.Tactics.PatternMatching.fst](ulib/FStar.Tactics.PatternMatching.fst)
- [ulib/FStar.Tactics.Simplifier.fst](ulib/FStar.Tactics.Simplifier.fst)

</details>



## Purpose and Scope

This document provides a high-level overview of F*'s core language fundamentals, effect system, and the standard library (`ulib/`). It covers foundational modules, effect hierarchies, mathematical lemmas, and core data structures.

This is a parent page. For deep technical details, see the child pages:
- [Type System and Effects](#3.1) — F*'s effect system (`PURE`, `DIV`, `EXN`, `TAC`, `GHOST`), weakest preconditions, effect lifting, layered effects, `Prims` and `FStar.Pervasives`, classical reasoning and squash types.
- [Mathematical Foundations](#3.2) — Arithmetic lemmas, fixed-width machine integers (`UInt`/`Int`/`SizeT`), bit vectors, endianness, reals/rationals, well-founded recursion, matrices and monoid algebra.
- [Data Structures and Collections](#3.3) — Pure/total lists and their properties, sequences and permutations, sets, maps (`Map`, `OrdMap`, `DependentMap`), strings/chars/bytes, finite types, and extensionality axioms.

Sources: [ulib/FStar.Pervasives.fsti:1-42]()

---

## Foundational Module Hierarchy

F* programs are built on a carefully layered foundation of core modules. The dependency chain starts with `Prims`, the most primitive module, and extends through `FStar.Pervasives`, which is implicitly opened in all F* modules.

### Module Dependency Chain

```mermaid
graph TB
    Prims["Prims"]
    Native["FStar.Pervasives.Native"]
    Pervasives["FStar.Pervasives"]
    NormSteps["FStar.NormSteps"]
    UserModules["UserModules"]
    
    Prims --> Native
    Prims --> NormSteps
    Native --> Pervasives
    NormSteps --> Pervasives
    Pervasives --> UserModules
```

Sources: [ulib/FStar.Pervasives.fsti:16-21]()

### Prims and FStar.Pervasives

`Prims` is the foundational module that cannot import any other F* module, defining universe-indexed types (`Type`, `Type0`, `Type u#n`), `prop`, primitive types (`bool`, `int`, `string`), equality (`==`), and the primitive `PURE` effect. 

`FStar.Pervasives` builds on `Prims` to provide standard utilities, effect definitions (`DIV`, `EXN`, `STATE_h`, `ALL_h`), `Lemma`, normalization control, and built-in attributes. For details, see [Type System and Effects](#3.1).

Sources: [ulib/FStar.Pervasives.fsti:1-115]()

---

## Effect System Architecture

F*'s effect system is based on weakest precondition (WP) predicate transformers. Each effect specifies its WP type and combinators for return, bind, and control flow.

### Effect Subeffecting and Hierarchy

```mermaid
graph TB
    PURE["PURE"]
    DIV["DIV"]
    EXN["EXN"]
    STATEh["STATE_h"]
    ALLh["ALL_h"]
    TAC["TAC"]
    
    PURE --> DIV
    DIV --> EXN
    PURE --> TAC
```

For full details on effect lifting, layered effects, weakest preconditions, and effect definitions like `TAC` (`ulib/FStar.Tactics.Effect.fsti`), see [Type System and Effects](#3.1).

Sources: [ulib/FStar.Pervasives.fsti:231-400](), [ulib/FStar.Tactics.Effect.fsti:45-87]()

---

## Standard Library (`ulib/`) Overview

The standard library (`ulib/`) contains foundational theories, data structures, and algorithms organized into logical sub-domains:

### 1. Mathematical Foundations
Covers arithmetic lemmas, fixed-width machine integers (`UInt`, `Int`, `SizeT`), bit vectors, endianness, and well-founded recursion. For details, see [Mathematical Foundations](#3.2).

### 2. Data Structures and Collections
Provides pure and total data structures with associated properties and lemmas:
- **Lists:** Total list operations (`FStar.List.Tot.Base`) and properties (`FStar.List.Tot.Properties`).
- **Sequences:** Logical sequences (`FStar.Seq.Base`) and sequence theories (`FStar.Seq.Properties`).
- **Maps and Sets:** `Map`, `OrdMap`, and `DependentMap`.

```mermaid
graph LR
    ListBase["FStar.List.Tot.Base"] --> ListProps["FStar.List.Tot.Properties"]
    SeqBase["FStar.Seq.Base"] --> SeqProps["FStar.Seq.Properties"]
```

Sources: [ulib/FStar.List.Tot.Base.fst:1-40](), [ulib/FStar.List.Tot.Properties.fst:20-50](), [ulib/FStar.Seq.Base.fst:18-40](), [ulib/FStar.Seq.Properties.fst:17-38]()

For comprehensive coverage of all data structures, strings, finite types, and extensionality axioms, see [Data Structures and Collections](#3.3).

---


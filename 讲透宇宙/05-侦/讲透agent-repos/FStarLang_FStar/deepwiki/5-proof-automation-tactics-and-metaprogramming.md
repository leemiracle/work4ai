<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 5 Proof Automation: Tactics and Metaprogramming · fetched 2026-11-19 -->

# Proof Automation: Tactics and Metaprogramming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tactics/Logic.fst](examples/tactics/Logic.fst)
- [examples/tactics/RewriteTactic.fst](examples/tactics/RewriteTactic.fst)
- [examples/tactics/Simplifier.fst](examples/tactics/Simplifier.fst)
- [examples/tactics/Tautology.fst](examples/tactics/Tautology.fst)
- [src/syntax/FStarC.Syntax.Unionfind.fst](src/syntax/FStarC.Syntax.Unionfind.fst)
- [src/syntax/FStarC.Syntax.Unionfind.fsti](src/syntax/FStarC.Syntax.Unionfind.fsti)
- [src/tactics/FStarC.Tactics.Types.fst](src/tactics/FStarC.Tactics.Types.fst)
- [src/tactics/FStarC.Tactics.Types.fsti](src/tactics/FStarC.Tactics.Types.fsti)
- [src/tactics/FStarC.Tactics.V2.Basic.fst](src/tactics/FStarC.Tactics.V2.Basic.fst)
- [src/tactics/FStarC.Tactics.V2.Basic.fsti](src/tactics/FStarC.Tactics.V2.Basic.fsti)
- [src/tactics/FStarC.Tactics.V2.Primops.fst](src/tactics/FStarC.Tactics.V2.Primops.fst)
- [src/typechecker/FStarC.TypeChecker.Err.fsti](src/typechecker/FStarC.TypeChecker.Err.fsti)
- [src/typechecker/FStarC.TypeChecker.NBETerm.fst](src/typechecker/FStarC.TypeChecker.NBETerm.fst)
- [src/typechecker/FStarC.TypeChecker.NBETerm.fsti](src/typechecker/FStarC.TypeChecker.NBETerm.fsti)
- [src/typechecker/FStarC.TypeChecker.Tc.fst](src/typechecker/FStarC.TypeChecker.Tc.fst)
- [src/typechecker/FStarC.TypeChecker.TcInductive.fst](src/typechecker/FStarC.TypeChecker.TcInductive.fst)
- [tests/tactics/CheckMatchComplete.fst](tests/tactics/CheckMatchComplete.fst)
- [tests/tactics/Raise.fst](tests/tactics/Raise.fst)
- [ulib/FStar.Pervasives.fst](ulib/FStar.Pervasives.fst)
- [ulib/FStar.Pervasives.fsti](ulib/FStar.Pervasives.fsti)
- [ulib/FStar.Reflection.Formula.fst](ulib/FStar.Reflection.Formula.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fst](ulib/FStar.ReflexiveTransitiveClosure.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fsti](ulib/FStar.ReflexiveTransitiveClosure.fsti)
- [ulib/FStar.Stubs.Tactics.V2.Builtins.fsti](ulib/FStar.Stubs.Tactics.V2.Builtins.fsti)
- [ulib/FStar.Tactics.Derived.fst](ulib/FStar.Tactics.Derived.fst)
- [ulib/FStar.Tactics.Effect.fst](ulib/FStar.Tactics.Effect.fst)
- [ulib/FStar.Tactics.Effect.fsti](ulib/FStar.Tactics.Effect.fsti)
- [ulib/FStar.Tactics.Logic.fst](ulib/FStar.Tactics.Logic.fst)
- [ulib/FStar.Tactics.PatternMatching.fst](ulib/FStar.Tactics.PatternMatching.fst)
- [ulib/FStar.Tactics.Simplifier.fst](ulib/FStar.Tactics.Simplifier.fst)

</details>



## Purpose and Scope

This document provides a high-level overview of F*'s proof automation and reflection framework, which enables automated and semi-automated proof construction through programmable tactics. Proof automation in F* bridges the gap between manual proof assistants and fully automated SMT solving by allowing users to write metaprograms that manipulate proof states, inspect and construct terms via reflection, and dispatch subgoals selectively.

As a parent page, this document outlines the core architectural components of the tactics engine and links to detailed child pages:
- For the TAC effect, tactic monad, proof states, goals, and core primitives, see [Tactics System Core](#5.1).
- For term reflection (`inspect`/`pack`), V2 builtins, named views, and F* reflection typing, see [Reflection API and Named Views](#5.2).
- For specialized automation such as canonicalization, arithmetic splitting, and bit-vector reasoning, see [Domain-Specific Tactics](#5.3).
- For compiling tactics to native OCaml plugins and loading them dynamically, see [Native Tactics and Plugins](#5.4).

Sources: [ulib/FStar.Tactics.Effect.fsti:1-125](), [src/tactics/FStarC.Tactics.V2.Basic.fst:1-70]()

---

## Architectural Overview

F*'s tactics and metaprogramming framework is organized into layers, connecting the high-level user metaprogramming interface down to the typechecker's core execution engine and reflection primitives.

```mermaid
graph TB
    subgraph "User Metaprogramming Space"
        UserTac["User Tactics & Assertions<br/>assert_by_tactic / synth_by_tactic<br/>ulib/FStar.Tactics.Effect.fsti"]
        DerivedTac["Derived Combinators & Logic<br/>FStar.Tactics.V2.Derived<br/>ulib/FStar.Tactics.Derived.fst"]
    end

    subgraph "Compiler Metaprogramming Engine"
        TacticsMonad["TAC Effect & Monad<br/>tac_repr / tac_bind<br/>ulib/FStar.Tactics.Effect.fsti"]
        BasicTactics["Core Basic Primitives<br/>FStarC.Tactics.V2.Basic<br/>src/tactics/FStarC.Tactics.V2.Basic.fst"]
        Primops["Primitive Operations<br/>FStarC.Tactics.V2.Primops<br/>src/tactics/FStarC.Tactics.V2.Primops.fst"]
    end

    subgraph "Reflection & Core Infrastructure"
        ReflectionAPI["Reflection API & Views<br/>inspect / pack / NamedView<br/>ulib/FStar.Reflection.Formula.fst"]
        TypeChecker["Typechecker & Rel Engine<br/>FStarC.TypeChecker.Tc<br/>src/typechecker/FStarC.TypeChecker.Tc.fst"]
    end

    UserTac --> TacticsMonad
    UserTac --> DerivedTac
    DerivedTac --> TacticsMonad
    TacticsMonad --> BasicTactics
    BasicTactics --> Primops
    BasicTactics --> ReflectionAPI
    BasicTactics --> TypeChecker
```

Sources: [ulib/FStar.Tactics.Effect.fsti:1-162](), [src/tactics/FStarC.Tactics.V2.Basic.fst:1-120](), [src/typechecker/FStarC.TypeChecker.Tc.fst:1-50]()

---

## Sub-Topics and Child Pages

### 5.1 Tactics System Core

The core tactics infrastructure centers around the `TAC` monadic effect, which provides access to proof states, goal management, and primitive operations. The tactic monad `tac_repr` wraps a function from a proof state reference (`ref_proofstate`) to a divergent computation (`Dv a`) [ulib/FStar.Tactics.Effect.fsti:24-48]().

Primitive builtins defined in the compiler and exposed to user tactics include operations like `trefl` (reflexivity), `norm` (normalization), `apply_lemma`, and `rewrite` [ulib/FStar.Stubs.Tactics.V2.Builtins.fsti:33-168](). These primitives hook directly into the F* typechecker and SMT integration loops.

For comprehensive details on effect variants (`Tac`, `TacH`, `TacS`, `TacRO`), proof states, goals, builtins, and the V2 API, see **[Tactics System Core](#5.1)**.

Sources: [ulib/FStar.Tactics.Effect.fsti:24-88](), [ulib/FStar.Stubs.Tactics.V2.Builtins.fsti:33-168]()

---

### 5.2 Reflection API and Named Views

Reflection allows metaprograms to inspect, analyze, and construct F* syntax terms dynamically at typechecking time. Using primitives such as `inspect` and `pack`, tactics can view terms through structured views (`term_view`) [ulib/FStar.Tactics.PatternMatching.fst:155-217](), formula views (`FStar.Reflection.Formula`), and variable bindings.

This subsystem also supports term splicing and code synthesis (`synth_by_tactic`), enabling safe metaprogramming where code is generated and verified programmatically.

```mermaid
graph LR
    subgraph "Reflection & Syntax Space"
        Term["term<br/>FStar.Syntax.Syntax"]
        Inspect["inspect<br/>FStar.Reflection.V2.Builtins"]
        TermView["term_view / NamedView<br/>Tv_App, Tv_FVar, Tv_Abs"]
        Pack["pack<br/>FStar.Reflection.V2.Builtins"]
    end

    subgraph "Logical View Space"
        FormulaView["Formula View<br/>FStar.Reflection.Formula<br/>term_as_formula"]
        PatternMatch["Pattern Matching DSL<br/>FStar.Tactics.PatternMatching<br/>gpm / match_exception"]
    end

    Term --> Inspect
    Inspect --> TermView
    TermView --> FormulaView
    TermView --> PatternMatch
    TermView --> Pack
    Pack --> Term
```

For full documentation on term reflection, embeddings, `NamedView`, term equality, `FStar.Reflection.Typing`, and synthesis, see **[Reflection API and Named Views](#5.2)**.

Sources: [ulib/FStar.Reflection.Formula.fst:1-19](), [ulib/FStar.Tactics.PatternMatching.fst:155-217]()

---

### 5.3 Domain-Specific Tactics

To reduce manual proof burden in common domains, F* provides specialized tactics libraries. These include canonicalization engines (`Canon`, `CanonCommMonoid`, `CanonCommSemiring`) for algebraic structures, arithmetic goal splitters, bit-vector decision procedures, and typeclass resolution mechanisms.

These domain-specific tactics leverage reflection to parse expressions into domain-specific abstract syntax trees, apply rewrite systems (such as reflexive-transitive closures [ulib/FStar.ReflexiveTransitiveClosure.fst:16-62]()), and discharge subgoals to the SMT solver or solve them by reflection.

For details on canonicalizers, arithmetic splitting, bit-vector reasoning, typeclass resolution, and the simplifier, see **[Domain-Specific Tactics](#5.3)**.

Sources: [ulib/FStar.ReflexiveTransitiveClosure.fst:16-62](), [ulib/FStar.Tactics.Derived.fst:1-19]()

---

### 5.4 Native Tactics and Plugins

Writing and interpreting complex tactics entirely within the typechecker interpreter can become a performance bottleneck. F* addresses this by compiling tactics to native OCaml plugins (`.cmxs` files).

Tactics can be registered, compiled via `--gen_native_tactics`, and loaded dynamically via `--load` or `--load_cached_tactics`. This out-of-tree plugin linking mechanism allows compiled tactics to execute at native OCaml speed during typechecking.

For instructions on compiling tactics to plugins, registration, compiler link units, and performance trade-offs, see **[Native Tactics and Plugins](#5.4)**.

Sources: [ulib/FStar.Tactics.Effect.fsti:21-28](), [src/tactics/FStarC.Tactics.V2.Basic.fst:60-70]()

---


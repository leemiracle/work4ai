<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 3 Verification System · fetched 2026-11-19 -->

# Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.hlint.yaml](.hlint.yaml)
- [src/full/Agda/Termination/CallGraph.hs](src/full/Agda/Termination/CallGraph.hs)
- [src/full/Agda/Termination/CallMatrix.hs](src/full/Agda/Termination/CallMatrix.hs)
- [src/full/Agda/Termination/Monad.hs](src/full/Agda/Termination/Monad.hs)
- [src/full/Agda/Termination/Order.hs](src/full/Agda/Termination/Order.hs)
- [src/full/Agda/Termination/Semiring.hs](src/full/Agda/Termination/Semiring.hs)
- [src/full/Agda/Termination/SparseMatrix.hs](src/full/Agda/Termination/SparseMatrix.hs)
- [src/full/Agda/Termination/TermCheck.hs](src/full/Agda/Termination/TermCheck.hs)
- [src/full/Agda/Termination/Termination.hs](src/full/Agda/Termination/Termination.hs)
- [src/full/Agda/TypeChecking/Positivity.hs](src/full/Agda/TypeChecking/Positivity.hs)
- [src/full/Agda/TypeChecking/Positivity/Occurrence.hs](src/full/Agda/TypeChecking/Positivity/Occurrence.hs)
- [src/full/Agda/TypeChecking/Positivity/Warnings.hs](src/full/Agda/TypeChecking/Positivity/Warnings.hs)
- [src/full/Agda/TypeChecking/Rewriting.hs](src/full/Agda/TypeChecking/Rewriting.hs)
- [src/full/Agda/TypeChecking/Rewriting.hs-boot](src/full/Agda/TypeChecking/Rewriting.hs-boot)
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs](src/full/Agda/TypeChecking/Rewriting/Confluence.hs)
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs](src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs)
- [src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs](src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs)
- [src/full/Agda/Utils/BiMap.hs](src/full/Agda/Utils/BiMap.hs)
- [src/full/Agda/Utils/Cluster.hs](src/full/Agda/Utils/Cluster.hs)
- [src/full/Agda/Utils/Favorites.hs](src/full/Agda/Utils/Favorites.hs)
- [src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs](src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs)
- [src/full/Agda/Utils/IndexMap.hs](src/full/Agda/Utils/IndexMap.hs)
- [src/full/Agda/Utils/List2.hs](src/full/Agda/Utils/List2.hs)
- [src/full/Agda/Utils/PartialOrd.hs](src/full/Agda/Utils/PartialOrd.hs)
- [test/Fail/BadInductionRecursion5.err](test/Fail/BadInductionRecursion5.err)
- [test/Fail/Issue1612.err](test/Fail/Issue1612.err)
- [test/Fail/Issue2451.agda](test/Fail/Issue2451.agda)
- [test/Fail/Issue2451.err](test/Fail/Issue2451.err)
- [test/Fail/Issue6697.agda](test/Fail/Issue6697.agda)
- [test/Fail/Issue6697.err](test/Fail/Issue6697.err)
- [test/Fail/Issue8688.agda](test/Fail/Issue8688.agda)
- [test/Fail/Issue8688.err](test/Fail/Issue8688.err)
- [test/Fail/Issue8688Positivity.agda](test/Fail/Issue8688Positivity.agda)
- [test/Fail/Issue8688Positivity.err](test/Fail/Issue8688Positivity.err)
- [test/Internal/Tests.hs](test/Internal/Tests.hs)
- [test/Internal/TypeChecking/Positivity.hs](test/Internal/TypeChecking/Positivity.hs)
- [test/Internal/TypeChecking/Positivity/Occurrence.hs](test/Internal/TypeChecking/Positivity/Occurrence.hs)
- [test/Internal/Utils/Cluster.hs](test/Internal/Utils/Cluster.hs)
- [test/Internal/Utils/Graph/AdjacencyMap/Unidirectional.hs](test/Internal/Utils/Graph/AdjacencyMap/Unidirectional.hs)
- [test/Internal/Utils/IndexMap.hs](test/Internal/Utils/IndexMap.hs)
- [test/Internal/Utils/List2.hs](test/Internal/Utils/List2.hs)
- [test/Internal/Utils/VarSet.hs](test/Internal/Utils/VarSet.hs)
- [test/Succeed/RewriteRelationAlias.agda](test/Succeed/RewriteRelationAlias.agda)

</details>



The Verification System in Agda ensures logical consistency by enforcing critical properties of Agda programs. It consists of three main components: the termination checker, the positivity checker, and the user-defined rewriting system. These components work together to guarantee that Agda programs are well-founded and logically sound, preventing paradoxes that could arise from non-terminating recursion, ill-founded inductive types, or inconsistent rewrites. For information about the type checking system that works alongside the verification system, see [Type Checking System](#2).

## Overview and Architecture

The Verification System performs crucial static checks after type checking but before compilation. These checks ensure that:
1. All recursive functions terminate using the size-change principle (`Agda.Termination.TermCheck`) [src/full/Agda/Termination/TermCheck.hs:12-16]().
2. Inductive definitions are strictly positive and well-founded (`Agda.TypeChecking.Positivity`) [src/full/Agda/TypeChecking/Positivity.hs:3-5]().
3. User-defined equational rewriting is consistent and well-typed (`Agda.TypeChecking.Rewriting`) [src/full/Agda/TypeChecking/Rewriting.hs:5-10]().

Each subsystem runs inside the `TCM` monad (`Agda.TypeChecking.Monad`) [src/full/Agda/TypeChecking/Monad.hs]() and operates on Agda's internal syntax.

```mermaid
title "Verification Subsystems and Code Entities"
flowchart TD
    subgraph "Verification System"
        TC["termDecl / termMutual\n(Agda.Termination.TermCheck)"]
        PC["checkStrictlyPositive\n(Agda.TypeChecking.Positivity)"]
        RS["addRewriteRules / rewrite\n(Agda.TypeChecking.Rewriting)"]
    end

    subgraph "Type Checking System"
        TCM["TCM Monad\n(Agda.TypeChecking.Monad)"]
        Red["ReduceM\n(Agda.TypeChecking.Reduce)"]
    end

    TCM --> TC
    TCM --> PC
    TCM --> RS
    Red --> RS
    RS --> Red
```
Sources:
- [src/full/Agda/Termination/TermCheck.hs:12-16]()
- [src/full/Agda/TypeChecking/Positivity.hs:3-5]()
- [src/full/Agda/TypeChecking/Rewriting.hs:5-10]()

## Termination Checking

The termination checker ensures that all recursive functions terminate, which is essential to maintain logical consistency since Agda serves as both a programming language and a proof assistant. 

Entry points include `termDecl` [src/full/Agda/Termination/TermCheck.hs:97]() and `termMutual` [src/full/Agda/Termination/TermCheck.hs:152]() in `Agda.Termination.TermCheck`. Mutual blocks are decomposed into strongly connected components (SCCs), and recursive calls are extracted into a `CallGraph` data structure (`Agda.Termination.CallGraph`) [src/full/Agda/Termination/CallGraph.hs:91](). The analysis applies the size-change principle via `terminatesFilter` (`Agda.Termination.Termination`) [src/full/Agda/Termination/Termination.hs:71-88](). The termination environment `TerEnv` [src/full/Agda/Termination/Monad.hs:84]() holds configuration and accumulated information during the check.

For deep technical details on the `TerM` monad, call matrices, order domains, and sized types integration, see [Termination Checking](#3.1).

```mermaid
title "Termination Checking Pipeline"
flowchart LR
    A["termDecl\n(TermCheck.hs:97)"] --> B["termMutual\n(TermCheck.hs:152)"]
    B --> C["CallGraph Construction\n(CallGraph.hs:91)"]
    C --> D["terminatesFilter\n(Termination.hs:71)"]
    D --> E{"Terminates?"}
    E -->|"Yes"| F["Success"]
    E -->|"No"| G["TerminationError\n(TermCheck.hs:91)"]
```
Sources:
- [src/full/Agda/Termination/TermCheck.hs:97]()
- [src/full/Agda/Termination/TermCheck.hs:152]()
- [src/full/Agda/Termination/CallGraph.hs:91]()
- [src/full/Agda/Termination/Termination.hs:71-88]()
- [src/full/Agda/Termination/Monad.hs:84]()

## Positivity Checking

The positivity checker ensures that inductive data types and records are strictly positive, preventing paradoxical types (like Girard's paradox or Russell's paradox) from being introduced via general recursive or negative datatypes.

The primary entry point is `checkStrictlyPositive` in `Agda.TypeChecking.Positivity` [src/full/Agda/TypeChecking/Positivity.hs:57](). It constructs an occurrence graph containing `DefNode` and `ArgNode` elements, evaluates occurrences using algebraic semi-rings, and computes transitive closures using generalized Floyd-Warshall algorithms (`Agda.Utils.Graph.AdjacencyMap.Unidirectional`) [src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:69](). The `Occurrence` data type [src/full/Agda/TypeChecking/Positivity/Occurrence.hs:31-38]() represents different kinds of occurrences (e.g., `StrictPos`, `JustNeg`, `Mixed`).

For deep technical details on occurrence domains, polarity computation, and phantom type handling, see [Positivity Checking](#3.2).

```mermaid
title "Positivity Checking Pipeline"
flowchart TD
    A["checkStrictlyPositive\n(Positivity.hs:57)"] --> B["buildOccurrenceGraph\n(Positivity.hs:71)"]
    B --> C["stronglyConnComp\n(Positivity.hs:72)"]
    C --> D["transitiveOccurrence\n(Positivity.hs:126)"]
    D --> E["Check Strict Positivity\n(Positivity.hs:155)"]
```
Sources:
- [src/full/Agda/TypeChecking/Positivity.hs:57]()
- [src/full/Agda/TypeChecking/Positivity.hs:71]()
- [src/full/Agda/TypeChecking/Positivity.hs:72]()
- [src/full/Agda/TypeChecking/Positivity.hs:126]()
- [src/full/Agda/TypeChecking/Positivity.hs:155]()
- [src/full/Agda/TypeChecking/Positivity/Occurrence.hs:31-38]()
- [src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:69]()

## Rewriting System

The user-defined rewriting system permits users to declare arbitrary equational rewrite rules via pragmas (such as `{-# BUILTIN REWRITE rel #-}` and `{-# REWRITE q #-}`) [src/full/Agda/TypeChecking/Rewriting.hs:5-18](). These rules are indexed by their head symbols and applied dynamically when terms become stuck during reduction.

Non-linear pattern matching is handled inside the `NLM` monad (`Agda.TypeChecking.Rewriting.NonLinMatch`) [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:66-76](), where candidate neutral terms are matched against non-linear rewrite patterns while accumulating postponed typing equations. Confluence checking is performed by `checkConfluenceOfRules` [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:115]() and `checkConfluenceOfClauses` [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:96]().

For deep technical details on `NLMState`, non-linear pattern translation, rule validation, confluence checking, and critical pair detection, see [Rewriting System](#3.3).

```mermaid
title "Rewrite Rule Application"
flowchart LR
    A["stuck term f es\n(Rewriting.hs)"] --> B["nonLinMatch\n(NonLinMatch.hs:142)"]
    B --> C{"Match Successful?"}
    C -->|"Right sub"| D["Apply Substitution to RHS\n(Rewriting.hs)"]
    C -->|"Left block"| E["Try Next Rule or Fail"]
```
Sources:
- [src/full/Agda/TypeChecking/Rewriting.hs:5-18]()
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:66-76]()
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:142-150]()
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:115]()
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:96]()

## Interdependencies

The Verification System interacts closely with the type checking pipeline, reduction engine, and signature database:
- Termination check statuses are recorded back into the signature via definition updates [src/full/Agda/Termination/TermCheck.hs]() [src/full/Agda/Termination/Monad.hs]().
- Positivity analyses update argument polarities and mutual blocks in the signature (`Agda.TypeChecking.Positivity`) [src/full/Agda/TypeChecking/Positivity.hs:117-150]().
- Rewriting rules interact directly with the normalization engine (`Agda.TypeChecking.Reduce.Monad`) [src/full/Agda/TypeChecking/Reduce/Monad.hs:83-85]() by fetching global and local rewrite rules when a term reduction blocks.

Sources:
- [src/full/Agda/Termination/TermCheck.hs]()
- [src/full/Agda/Termination/Monad.hs]()
- [src/full/Agda/TypeChecking/Positivity.hs:117-150]()
- [src/full/Agda/TypeChecking/Reduce/Monad.hs:83-85]()

---


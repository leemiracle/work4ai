<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 6 Pulse: Concurrent Separation Logic DSL · fetched 2026-11-19 -->

# Pulse: Concurrent Separation Logic DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/lib/common/Pulse.Lib.Core.fsti](pulse/lib/common/Pulse.Lib.Core.fsti)
- [pulse/lib/common/Pulse.Lib.PCM.Raise.fst](pulse/lib/common/Pulse.Lib.PCM.Raise.fst)
- [pulse/lib/core/Pulse.Lib.Core.fst](pulse/lib/core/Pulse.Lib.Core.fst)
- [pulse/lib/core/PulseCore.Action.fst](pulse/lib/core/PulseCore.Action.fst)
- [pulse/lib/core/PulseCore.Action.fsti](pulse/lib/core/PulseCore.Action.fsti)
- [pulse/lib/core/PulseCore.Atomic.fst](pulse/lib/core/PulseCore.Atomic.fst)
- [pulse/lib/core/PulseCore.Atomic.fsti](pulse/lib/core/PulseCore.Atomic.fsti)
- [pulse/lib/core/PulseCore.BaseHeapSig.fst](pulse/lib/core/PulseCore.BaseHeapSig.fst)
- [pulse/lib/core/PulseCore.BaseHeapSig.fsti](pulse/lib/core/PulseCore.BaseHeapSig.fsti)
- [pulse/lib/core/PulseCore.Heap.fst](pulse/lib/core/PulseCore.Heap.fst)
- [pulse/lib/core/PulseCore.Heap.fsti](pulse/lib/core/PulseCore.Heap.fsti)
- [pulse/lib/core/PulseCore.Heap2.fst](pulse/lib/core/PulseCore.Heap2.fst)
- [pulse/lib/core/PulseCore.Heap2.fsti](pulse/lib/core/PulseCore.Heap2.fsti)
- [pulse/lib/core/PulseCore.IndirectionTheoryActions.fst](pulse/lib/core/PulseCore.IndirectionTheoryActions.fst)
- [pulse/lib/core/PulseCore.IndirectionTheoryActions.fsti](pulse/lib/core/PulseCore.IndirectionTheoryActions.fsti)
- [pulse/lib/core/PulseCore.IndirectionTheorySep.fst](pulse/lib/core/PulseCore.IndirectionTheorySep.fst)
- [pulse/lib/core/PulseCore.IndirectionTheorySep.fsti](pulse/lib/core/PulseCore.IndirectionTheorySep.fsti)
- [pulse/lib/core/PulseCore.KnotInstantiation.fst](pulse/lib/core/PulseCore.KnotInstantiation.fst)
- [pulse/lib/core/PulseCore.KnotInstantiation.fsti](pulse/lib/core/PulseCore.KnotInstantiation.fsti)
- [pulse/lib/core/PulseCore.MemoryAlt.fst](pulse/lib/core/PulseCore.MemoryAlt.fst)
- [pulse/lib/core/PulseCore.MemoryAlt.fsti](pulse/lib/core/PulseCore.MemoryAlt.fsti)
- [pulse/src/checker/Pulse.Checker.Abs.fst](pulse/src/checker/Pulse.Checker.Abs.fst)
- [pulse/src/checker/Pulse.Checker.Admit.fst](pulse/src/checker/Pulse.Checker.Admit.fst)
- [pulse/src/checker/Pulse.Checker.AssertWithBinders.fst](pulse/src/checker/Pulse.Checker.AssertWithBinders.fst)
- [pulse/src/checker/Pulse.Checker.Base.fst](pulse/src/checker/Pulse.Checker.Base.fst)
- [pulse/src/checker/Pulse.Checker.Base.fsti](pulse/src/checker/Pulse.Checker.Base.fsti)
- [pulse/src/checker/Pulse.Checker.Bind.fst](pulse/src/checker/Pulse.Checker.Bind.fst)
- [pulse/src/checker/Pulse.Checker.Exists.fst](pulse/src/checker/Pulse.Checker.Exists.fst)
- [pulse/src/checker/Pulse.Checker.If.fst](pulse/src/checker/Pulse.Checker.If.fst)
- [pulse/src/checker/Pulse.Checker.IntroPure.fst](pulse/src/checker/Pulse.Checker.IntroPure.fst)
- [pulse/src/checker/Pulse.Checker.Match.fst](pulse/src/checker/Pulse.Checker.Match.fst)
- [pulse/src/checker/Pulse.Checker.Prover.fst](pulse/src/checker/Pulse.Checker.Prover.fst)
- [pulse/src/checker/Pulse.Checker.Pure.fst](pulse/src/checker/Pulse.Checker.Pure.fst)
- [pulse/src/checker/Pulse.Checker.Pure.fsti](pulse/src/checker/Pulse.Checker.Pure.fsti)
- [pulse/src/checker/Pulse.Checker.Return.fst](pulse/src/checker/Pulse.Checker.Return.fst)
- [pulse/src/checker/Pulse.Checker.Rewrite.fst](pulse/src/checker/Pulse.Checker.Rewrite.fst)
- [pulse/src/checker/Pulse.Checker.While.fst](pulse/src/checker/Pulse.Checker.While.fst)
- [pulse/src/checker/Pulse.Checker.WithLocal.fst](pulse/src/checker/Pulse.Checker.WithLocal.fst)
- [pulse/src/checker/Pulse.Checker.WithLocalArray.fst](pulse/src/checker/Pulse.Checker.WithLocalArray.fst)
- [pulse/src/checker/Pulse.Checker.fst](pulse/src/checker/Pulse.Checker.fst)
- [pulse/src/checker/Pulse.JoinComp.fst](pulse/src/checker/Pulse.JoinComp.fst)
- [pulse/src/checker/Pulse.JoinComp.fsti](pulse/src/checker/Pulse.JoinComp.fsti)
- [pulse/src/checker/Pulse.Typing.Combinators.fst](pulse/src/checker/Pulse.Typing.Combinators.fst)
- [pulse/src/checker/Pulse.Typing.Combinators.fsti](pulse/src/checker/Pulse.Typing.Combinators.fsti)
- [pulse/test/JoinBranchPost.fst](pulse/test/JoinBranchPost.fst)
- [pulse/test/JoinPostSuite.fst](pulse/test/JoinPostSuite.fst)

</details>



Pulse is a domain-specific language (DSL) embedded within F* designed for imperative and concurrent programming with rigorous verification via concurrent separation logic. Located in the `pulse/` subtree of the F* repository, Pulse provides syntax extensions, a dedicated syntax-directed typechecker and separation logic prover (`Pulse.Checker`), core memory semantics and partial commutative monoid (PCM) primitives (`Pulse.Lib.Core`, `PulseCore`), standard libraries, extensive case studies, and extraction pipelines to OCaml and C.

This is a PARENT page. Below is a high-level overview of the Pulse subsystem. For detailed technical specifications, refer to the child pages:
- [Pulse Syntax Extension and Desugaring](#6.1) — The `#lang-pulse` syntax extension, Sugar AST, parser, and desugaring to `Pulse.Syntax.Base`.
- [Pulse Checker and Separation Logic Prover](#6.2) — Syntax-directed checking of `st_terms`, frame inference, prover loops, post-hint inference, and branch joining.
- [PulseCore Semantics and Memory Model](#6.3) — PulseCore heaps, indirection theory, `slprop`/PCMs, atomic actions, and invariants.
- [Pulse Standard Libraries](#6.4) — References, boxes, arrays, concurrency primitives (locks, condition vars, tasks, trades), and verified data structures.
- [Pulse Examples, Tutorial, and Extraction](#6.5) — Tutorials, case studies (DICE/DPE, CBOR), parallel examples, and extraction to OCaml/C (`Pulse.Extract.Main`).
- [Pulse Build, CI, and Test Suite](#6.6) — Build makefiles, configuration setups, CI workflows, and test suites.

---

## Architecture Overview

Title: Pulse Subsystem Architecture and Code Entities

```mermaid
graph TB
    subgraph Syntax["Syntax and Parsing (6.1)"]
        LANG["#lang-pulse Extension"]
        PARSER["Parser & ASTBuilder"]
        DESUGAR["Pulse.Syntax.Base"]
    end

    subgraph Checker["Checker & Prover (6.2)"]
        TC["Pulse.Checker<br/>(TcTerm, Bind, If, Match, While)"]
        PROVER["Pulse.Checker.Prover<br/>(SLProver, Frame Inference)"]
        JOIN["Pulse.JoinComp<br/>(Post-hint & Branch Joining)"]
    end

    subgraph Semantics["Core Semantics & Memory (6.3)"]
        CORE["Pulse.Lib.Core<br/>(stt, ghost, atomic)"]
        HEAP["PulseCore.Heap<br/>Indirection Theory & PCMs"]
    end

    subgraph Libs["Libraries & Ecosystem (6.4, 6.5, 6.6)"]
        STDLIB["Pulse.Lib.*<br/>(Refs, Arrays, Locks, Queues)"]
        EXTRACT["Pulse.Extract.Main<br/>Extraction to OCaml/C"]
        TESTS["pulse/test/<br/>Test Suites & CI"]
    end

    LANG --> PARSER
    PARSER --> DESUGAR
    DESUGAR --> TC
    TC --> PROVER
    TC --> JOIN
    TC --> CORE
    CORE --> HEAP
    CORE --> STDLIB
    STDLIB --> EXTRACT
    TC --> TESTS
```

Sources: [pulse/src/checker/Pulse.Checker.fst:1-51](), [pulse/lib/common/Pulse.Lib.Core.fsti:1-55]()

---

## 6.1. Pulse Syntax Extension and Desugaring

The Pulse syntax layer enables writing imperative code inside F* using familiar programming constructs (such as `if`, `while`, `bind`, and variable declarations) annotated with separation logic assertions (`requires`, `ensures`, `invariant`). 

The parser and AST builder translate surface syntax into the core syntax representation defined in `Pulse.Syntax.Base`. Syntax extensions hook into the F* compiler interface via custom parser attributes and renamers, ensuring that user-provided binder attributes and formatting are preserved during desugaring.

For details, see [Pulse Syntax Extension and Desugaring](#6.1).

Sources: [pulse/src/checker/Pulse.Checker.Bind.fst:32-71]()

---

## 6.2. Pulse Checker and Separation Logic Prover

The core verification engine of Pulse is implemented in `Pulse.Checker`, performing syntax-directed type checking of stateful terms (`st_terms`) under separation logic typing environments (`env`). 

Key components include:
- **Statement Checkers**: Specialized modules for sequencing (`Pulse.Checker.Bind`), conditionals (`Pulse.Checker.If` [pulse/src/checker/Pulse.Checker.If.fst:1-120]()), loops (`Pulse.Checker.While` [pulse/src/checker/Pulse.Checker.While.fst:1-106]()), and pattern matching (`Pulse.Checker.Match` [pulse/src/checker/Pulse.Checker.Match.fst:1-62]()).
- **Prover and Frame Inference**: `Pulse.Checker.Prover` inspects separation logic propositions (`slprop_view`), manages partial commutative monoids (PCMs), and performs automatic frame inference and assertion matching.
- **Join Computation**: `Pulse.JoinComp` handles postcondition inference and branch joining for control flow constructs.

For details, see [Pulse Checker and Separation Logic Prover](#6.2).

Title: Pulse Checker Verification Pipeline

```mermaid
graph LR
    ST_TERM["st_term<br/>(Pulse Surface/Desugared AST)"] --> CHECKER["Pulse.Checker<br/>(Syntax-Directed Typing)"]
    CHECKER --> BIND["Pulse.Checker.Bind<br/>(Sequencing & Binds)"]
    CHECKER --> IF["Pulse.Checker.If<br/>(Branch Joining & Effects)"]
    CHECKER --> PROVER["Pulse.Checker.Prover<br/>(SLProver & Frame Inference)"]
    PROVER --> HEAP_ENV["env & slprop Context"]
    CHECKER --> ELAB["Elaborated F* Term<br/>(With Proof Hints)"]
```

Sources: [pulse/src/checker/Pulse.Checker.fst:36-51](), [pulse/src/checker/Pulse.Checker.If.fst:58-120](), [pulse/src/checker/Pulse.Checker.Prover.fst:17-78]()

---

## 6.3. PulseCore Semantics and Memory Model

PulseCore defines the mathematical foundations and memory semantics supporting Pulse computations, exposed through the interface `Pulse.Lib.Core`.

Key pillars of the model include:
- **Separation Logic Assertions (`slprop`)**: Resources and propositions equipped with separating conjunction (`**`) and pure assertions (`pure`).
- **Computation Types**: `stt`, `ghost`, and `atomic` computation monads with precise effect tracking, invariant masks (`inames`), and observability annotations (`PulseCore.Atomic`).
- **Indirection Theory and Heaps**: `PulseCore.Heap` and related modules implement fractional permissions, ghost state, and partial commutative monoids (PCMs) allowing safe concurrent access and updates.

For details, see [PulseCore Semantics and Memory Model](#6.3).

Sources: [pulse/lib/common/Pulse.Lib.Core.fsti:67-195]()

---

## 6.4. Pulse Standard Libraries

Pulse provides a rich set of verified standard libraries under `pulse/lib/`:
- **Basic Memory**: References (`pts_to`), boxes, arrays, slices, and pointers.
- **Concurrency Primitives**: Locks, condition variables, tasks, and trades/pledges for synchronization.
- **Data Structures**: Verified linked lists, hash tables, AVL trees, and queues.

For details, see [Pulse Standard Libraries](#6.4).

---

## 6.5. Pulse Examples, Tutorial, and Extraction

To demonstrate end-to-end verification and code generation, the `pulse/` subtree includes:
- **Tutorials and Case Studies**: DICE/DPE protocols, CBOR serialization, parallel sorting, and algorithm case studies.
- **Extraction Pipeline**: `Pulse.Extract.Main` compiles verified Pulse and F* programs into executable OCaml or efficient C code.

For details, see [Pulse Examples, Tutorial, and Extraction](#6.5).

---

## 6.6. Pulse Build, CI, and Test Suite

Development and validation of Pulse rely on a comprehensive build and test harness:
- **Build System**: Makefiles (`pulse/mk/`) and `fst.config.json` integration for managing dependencies and checked files.
- **Test Suites**: Located under `pulse/test/`, including micro-benchmarks, error message verification, JoinPost suites (`Pulse.JoinComp`), and C extraction expectation tests.
- **CI Workflows**: Automated GitHub Actions pipelines and devcontainers ensuring continuous verification across compiler updates.

For details, see [Pulse Build, CI, and Test Suite](#6.6).

Sources: [pulse/test/JoinPostSuite.fst]()

---


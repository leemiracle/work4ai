<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Init/Control/Basic.lean](src/Init/Control/Basic.lean)
- [src/Init/Core.lean](src/Init/Core.lean)
- [src/Init/Data/String/Basic.lean](src/Init/Data/String/Basic.lean)
- [src/Init/Data/String/Bootstrap.lean](src/Init/Data/String/Bootstrap.lean)
- [src/Init/Data/String/Decode.lean](src/Init/Data/String/Decode.lean)
- [src/Init/Data/String/Extra.lean](src/Init/Data/String/Extra.lean)
- [src/Init/Data/ToString/Name.lean](src/Init/Data/ToString/Name.lean)
- [src/Init/Grind/Ring/CommSolver.lean](src/Init/Grind/Ring/CommSolver.lean)
- [src/Init/Prelude.lean](src/Init/Prelude.lean)
- [src/Init/SimpLemmas.lean](src/Init/SimpLemmas.lean)
- [src/Init/System/FilePath.lean](src/Init/System/FilePath.lean)
- [src/Init/WF.lean](src/Init/WF.lean)
- [src/Lean/Data/Json/Printer.lean](src/Lean/Data/Json/Printer.lean)
- [src/Lean/Data/Name.lean](src/Lean/Data/Name.lean)
- [src/Lean/Data/Trie.lean](src/Lean/Data/Trie.lean)
- [src/Lean/Expr.lean](src/Lean/Expr.lean)
- [src/Lean/Meta/LitValues.lean](src/Lean/Meta/LitValues.lean)
- [src/Lean/Meta/Match/Value.lean](src/Lean/Meta/Match/Value.lean)
- [src/Lean/Meta/Offset.lean](src/Lean/Meta/Offset.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)
- [tests/elab/match_float.lean](tests/elab/match_float.lean)

</details>



This wiki documents the **Lean 4 compiler and theorem prover** implementation located at https://github.com/leanprover/lean4. It covers the core language processing systems, metaprogramming infrastructure, compilation pipeline, standard library, and development tooling.

**Scope:** This overview provides a high-level introduction to Lean 4's architecture and major subsystems. For detailed information about specific components:
- Language processing internals: see [Core Language System](#2)
- Type-level operations and metaprogramming: see [Metaprogramming Infrastructure](#3)
- Proof automation: see [Proof Automation and Tactics](#4)
- Code generation: see [Compiler Backend](#6)
- Development and build processes: see [Build System and Tooling](#7)

**Audience:** This documentation targets contributors and advanced users who need to understand Lean's internals, including compiler developers, tactic authors, and tool builders.

Sources: [README.md:1-26](), [src/Lean/Expr.lean:1-200]()

---

## What is Lean 4?

Lean 4 is both a **functional programming language** and an **interactive theorem prover**. The same codebase serves dual purposes:

1. **As a Programming Language:** Compiles to efficient native code via C, supports both pure functional and imperative programming styles, and includes metaprogramming facilities for extending syntax and tactics. It provides foundational data types like `Bool` [src/Init/Prelude.lean:107-111](), `String` [src/Init/Data/String/Basic.lean:24-32](), and `BitVec` [src/Lean/Meta/LitValues.lean:99-113]().

2. **As a Theorem Prover:** Provides a dependent type theory foundation based on a small kernel. It includes fundamental relations like equality `Eq` [src/Init/Prelude.lean:73-77]() and heterogeneous equality `HEq` [src/Init/Prelude.lean:95-98](), along with infrastructure for well-founded recursion `WellFounded` [src/Init/WF.lean:60-64]().

The implementation is **self-hosted** — Lean 4 is written in Lean 4, with a multi-stage bootstrap process starting from pre-compiled C code.

Sources: [README.md:1-14](), [src/Init/Prelude.lean:17-22](), [src/Init/WF.lean:60-78]()

---

## Repository Structure

```
lean4/
├── src/
│   ├── Init/              # Foundational library (Prelude, core types)
│   ├── Lean/
│   │   ├── Parser/        # Syntax parsing
│   │   ├── Elab/          # Elaboration (Term, Command, Tactic)
│   │   ├── Meta/          # Type-level operations (MetaM)
│   │   ├── Compiler/      # LCNF IR and code generation
│   │   ├── Server/        # Language Server Protocol
│   │   └── Language/      # Incremental compilation infrastructure
│   └── Std/               # Extended standard library
├── stage0/                # Pre-compiled C bootstrap code
├── tests/                 # Test suite
└── doc/                   # Documentation
```

**Key Directories:**
- `src/Init/`: Minimal prelude loaded before all other code. Contains `Prelude.lean` [src/Init/Prelude.lean:1-22]() and `Core.lean` [src/Init/Core.lean:1-15]().
- `src/Lean/`: Main compiler and elaborator implementation. Includes the expression system `Expr` [src/Lean/Expr.lean:201-205]().
- `stage0/`: Stage 0 bootstrap binaries (C code compiled from Lean).

Sources: [README.md:1-26](), [src/Init/Prelude.lean:1-10]()

---

## Core Architecture: The Monad Stack

Lean's architecture is built around a **stack of monads**, each adding specific capabilities.

### Monad Hierarchy

```mermaid
graph TB
    IO["IO<br/>Primitive effects"]
    CoreM["CoreM<br/>+ Environment, NameGen, MessageLog"]
    MetaM["MetaM<br/>+ MetavarContext, LocalContext, Caches"]
    TermElabM["TermElabM<br/>+ Synthetic MVars, Info Trees"]
    CommandElabM["CommandElabM<br/>+ Command State, Scopes"]
    TacticM["TacticM<br/>+ Goal Management"]
    
    IO --> CoreM
    CoreM --> MetaM
    MetaM --> TermElabM
    MetaM -.alternative.-> CommandElabM
    TermElabM --> TacticM
```

**Monad Descriptions:**

| Monad | Purpose |
|-------|---------|
| `IO` | Side effects, file I/O, concurrency. |
| `CoreM` | Environment manipulation, name generation, basic error handling. |
| `MetaM` | Type inference, unification, definitional equality. Built on `MetaM.Basic`. |
| `TermElabM` | Term elaboration with synthetic metavariables. |
| `CommandElabM` | Top-level command processing, scope management. |
| `TacticM` | Proof state manipulation, goal management. |

Sources: [src/Lean/Meta/LitValues.lean:8-11](), [src/Init/Control/Basic.lean:184-205]()

---

## Major Subsystems

### 1. Core Expression System

At the base of Lean is the `Expr` type, representing the terms of the underlying logic. It includes constructors for literals `Literal` [src/Lean/Expr.lean:18-23]() and tracks metadata like free variables and metavariables via `Expr.Data` [src/Lean/Expr.lean:132-160]().

### 2. Elaboration and MetaM

The system transforms user `Syntax` into `Expr`. `MetaM` provides helpers for recognizing literals like `getNatValue?` [src/Lean/Meta/LitValues.lean:38-43]() and `getFloatValue?` [src/Lean/Meta/LitValues.lean:156-161](). It handles complex operations like type class resolution and definitional equality checks.

### 3. Proof Automation and Tactics

Lean provides a powerful tactic system. This includes the `simp` simplifier and the `grind` automated prover. For example, `grind` uses specific data structures for commutative ring reasoning like `Expr` (within `CommRing`) [src/Init/Grind/Ring/CommSolver.lean:42-52]() and monomials `Mon` [src/Init/Grind/Ring/CommSolver.lean:105-108]().

### 4. Standard Library (Init)

The `Init` library provides foundational types and operations.
- **Logic:** `Eq` [src/Init/Prelude.lean:73](), `Iff` [src/Init/Core.lean:188-194](), and `Acc` (accessibility) [src/Init/WF.lean:25-31]().
- **Data:** `Bool` [src/Init/Prelude.lean:107](), `String` [src/Init/Data/String/Basic.lean:185](), and `Thunk` for lazy evaluation [src/Init/Core.lean:118-129]().
- **Control:** Monadic classes like `Alternative` [src/Init/Control/Basic.lean:100-110]() and `ToBool` [src/Init/Control/Basic.lean:130-131]().

Sources: [src/Init/Prelude.lean:1-150](), [src/Init/Core.lean:109-148](), [src/Init/WF.lean:19-64](), [src/Init/Grind/Ring/CommSolver.lean:29-52]()

---

## Development and Build Workflow

For a detailed guide, see [Development Workflow](#1.2).

### Multi-Stage Bootstrap

Lean builds itself through a three-stage process to ensure the compiler is stable and self-consistent.

```mermaid
graph LR
    Stage0["Stage 0<br/>C Code (stage0/)<br/>lean_expr_mk_data"]
    Stage1["Stage 1<br/>Built by Stage 0<br/>Lean.Expr"]
    Stage2["Stage 2<br/>Built by Stage 1<br/>Final Compiler"]
    
    Stage0 --> Stage1
    Stage1 --> Stage2
    Stage2 -.verify.-> Stage2
```

**Key Code Entities in Bootstrap:**
- `lcErased`, `lcAny`, `lcVoid`: Internal compiler markers [src/Init/Prelude.lean:26-33]().
- `extern` definitions: Bridge Lean code to the C runtime, e.g., `isScalarObj` [src/Init/Prelude.lean:116-117]() and `Expr.mkData` [src/Lean/Expr.lean:170-173]().

Sources: [README.md:23-26](), [src/Init/Prelude.lean:26-44](), [src/Lean/Expr.lean:161-180]()

---

## Architecture Overview

For details on the interaction between subsystems, see [Architecture Overview](#1.1).

### The Compilation Flow

```mermaid
graph LR
    subgraph "Frontend"
        P["Parser"] --> E["Elaborator"]
    end
    subgraph "Logic"
        E --> K["Kernel (Type Checker)"]
    end
    subgraph "Backend"
        K --> L["LCNF IR"]
        L --> C["C Code Gen"]
    end
```

Sources: [src/Init/Prelude.lean:17-20](), [src/Lean/Expr.lean:46-80](), [src/Init/Grind/Ring/CommSolver.lean:30-36]()

---


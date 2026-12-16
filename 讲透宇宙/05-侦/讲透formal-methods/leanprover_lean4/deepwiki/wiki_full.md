# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/Lean/Declaration.lean](src/Lean/Declaration.lean)
- [src/Lean/Expr.lean](src/Lean/Expr.lean)
- [src/Lean/Meta/LitValues.lean](src/Lean/Meta/LitValues.lean)
- [src/Lean/Meta/Match/Value.lean](src/Lean/Meta/Match/Value.lean)
- [src/Lean/Meta/Offset.lean](src/Lean/Meta/Offset.lean)
- [src/Lean/Replay.lean](src/Lean/Replay.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/kernel/declaration.cpp](src/kernel/declaration.cpp)
- [src/kernel/declaration.h](src/kernel/declaration.h)
- [src/kernel/expr.cpp](src/kernel/expr.cpp)
- [src/kernel/expr.h](src/kernel/expr.h)
- [src/kernel/for_each_fn.h](src/kernel/for_each_fn.h)
- [src/kernel/level.cpp](src/kernel/level.cpp)
- [src/kernel/level.h](src/kernel/level.h)
- [src/kernel/local_ctx.h](src/kernel/local_ctx.h)
- [src/runtime/array_ref.h](src/runtime/array_ref.h)
- [src/runtime/list_ref.h](src/runtime/list_ref.h)
- [src/runtime/object_ref.h](src/runtime/object_ref.h)
- [src/runtime/option_ref.h](src/runtime/option_ref.h)
- [src/runtime/string_ref.h](src/runtime/string_ref.h)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [src/util/kvmap.h](src/util/kvmap.h)
- [src/util/name.h](src/util/name.h)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)
- [tests/elab/match_float.lean](tests/elab/match_float.lean)

</details>



This page provides a high-level overview of Lean 4's major subsystems and how they interact. It covers the monad stack (from `CoreM` to `TacticM`), the elaboration pipeline (from syntax to typed expressions), and the compilation flow (from expressions to executable code).

The architecture consists of several key layers:
- **Parser and Syntax**: [src/Lean/Parser/]() transforms source text into syntax trees.
- **Elaboration**: [src/Lean/Elab/]() converts syntax to typed expressions using the monad stack.
- **MetaM Operations**: [src/Lean/Meta/]() provides type inference, reduction, and unification.
- **Compilation**: [src/Lean/Compiler/LCNF/]() transforms expressions into optimized code.
- **Build System**: [stage0/](), Lake, and CI/CD infrastructure.

For detailed information on specific subsystems:
- Language processing: [Core Language System](#2)
- Metaprogramming: [Metaprogramming Infrastructure](#3)
- Tactics: [Proof Automation and Tactics](#4)
- Compilation: [Compiler Backend](#6)
- IDE support: [LSP Server and IDE Support](#7.4)

## System Layers

**Overall System Architecture and Major Components**

```mermaid
graph TB
    subgraph "User-Facing Layer"
        Syntax["Lean Source Code<br/>Syntax Trees"]
        Tactics["Tactics & Automation<br/>simp, grind, omega, etc."]
        LSP["Language Server<br/>IDE Integration"]
    end
    
    subgraph "Elaboration & Type Checking"
        Parser["Parser<br/>Lean.Parser.Command"]
        Elab["Elaboration Pipeline<br/>Command/Term/Tactic ElabM"]
        Env["Environment<br/>Declarations & Modules"]
        MetaM["MetaM Monad<br/>Type Inference, isDefEq, WHNF"]
        CoreM["CoreM Monad<br/>Base Environment Access"]
    end
    
    subgraph "Compilation Pipeline"
        LCNF["LCNF IR<br/>A-Normal Form"]
        Passes["Optimization Passes<br/>Simp, Specialize, Monomorphize"]
        CodeGen["Code Generation<br/>C Backend"]
    end
    
    subgraph "Foundational Libraries"
        Init["Init Library<br/>Prelude, Core Types"]
        DataStructures["Data Structures<br/>List, Array, Vector, BitVec"]
        Lemmas["Theorem Libraries<br/>Simplification Rules"]
    end
    
    subgraph "Runtime & Build System"
        Runtime["Lean Runtime<br/>C++ Object System"]
        Lake["Lake Build System<br/>Package Manager"]
        CI["CI/CD Pipeline<br/>Testing & Releases"]
    end
    
    Syntax --> Parser
    Parser --> Elab
    Elab --> MetaM
    MetaM --> CoreM
    CoreM --> Env
    
    Tactics --> Elab
    Tactics --> MetaM
    
    Elab --> LCNF
    LCNF --> Passes
    Passes --> CodeGen
    
    Init --> Elab
    DataStructures --> Elab
    Lemmas --> Tactics
    
    CodeGen --> Runtime
    Lake --> CI
    LSP --> Elab
```

The **Elaboration & Type Checking** layer is the heart of the system, transforming user syntax into typed core expressions via the monad stack (`CoreM` → `MetaM` → elaboration monads). The **Compilation Pipeline** takes these expressions and produces executable code through LCNF. The **Foundational Libraries** provide mathematical and programming primitives, starting from the `prelude` [src/Init/Prelude.lean:1-22](). The **Runtime & Build System** handles execution and project management.

**Sources:** [src/Lean/Parser/Command.lean](), [src/Lean/Elab/Term.lean](), [src/Lean/Meta/Basic.lean](), [src/Lean/CoreM.lean](), [src/Lean/Compiler/LCNF/Main.lean](), [src/Init/Prelude.lean:1-22]()

## The Monad Stack

Lean's architecture is structured around a hierarchy of monads, each adding capabilities. This stack allows for "lifting" operations from lower monads into higher ones using `MonadControl` [src/Init/Control/Basic.lean:184-203]().

```mermaid
graph TB
    EIO["EIO Exception<br/>(Base: Error handling)"]
    CoreM["CoreM<br/>+ Environment<br/>+ Name generation<br/>+ Options<br/>+ Message log"]
    MetaM["MetaM<br/>+ MetavarContext<br/>+ LocalContext<br/>+ Type inference<br/>+ WHNF/isDefEq"]
    TermElabM["TermElabM<br/>+ Syntax elaboration<br/>+ Implicit arguments<br/>+ Coercions"]
    TacticM["TacticM<br/>+ Goal management<br/>+ Tactic state"]
    CommandElabM["CommandElabM<br/>+ Command processing<br/>+ Scope management"]
    
    EIO --> CoreM
    CoreM --> MetaM
    MetaM --> TermElabM
    TermElabM --> TacticM
    CoreM --> CommandElabM
    CommandElabM --> TermElabM
```

**Key monad characteristics:**

| Monad | File | Key State | Key Operations |
|-------|------|-----------|----------------|
| `CoreM` | [src/Lean/CoreM.lean]() | `Environment`, `MessageLog`, `NameGenerator` | `getEnv`, `setEnv`, `addMessageContext` |
| `MetaM` | [src/Lean/Meta/Basic.lean]() | `MetavarContext`, `LocalContext`, `Cache` | `inferType`, `whnf`, `isDefEq`, `synthInstance` |
| `TermElabM` | [src/Lean/Elab/Term.lean]() | Term elaboration state | `elabTerm`, `elabType`, `synthesizeSyntheticMVars` |
| `TacticM` | [src/Lean/Elab/Tactic/Basic.lean]() | `MVarId` goals | `getMainGoal`, `setGoals`, `replaceMainGoal` |
| `CommandElabM` | [src/Lean/Elab/Command.lean]() | `Scope` stack | `elabCommand`, `addDecl`, `runTermElabM` |

**Sources:** [src/Lean/CoreM.lean:252](), [src/Lean/Meta/Basic.lean:552](), [src/Lean/Elab/Term.lean](), [src/Lean/Elab/Command.lean:62](), [src/Init/Control/Basic.lean:184-203]()

## Elaboration Pipeline

**Elaboration Flow**

```mermaid
graph TB
    Source["Lean Source"]
    ParseCmd["Parse Command<br/>Lean.Parser.Command"]
    ElabCmd["Elaborate Command<br/>CommandElabM"]
    ElabDecl["Elaborate Declaration<br/>TermElabM"]
    ElabTerm["Elaborate Term<br/>TermElabM"]
    TacticProof["Tactic-based Proof<br/>TacticM"]
    TypeCheck["Type Check<br/>MetaM.isDefEq"]
    AddEnv["Add to Environment<br/>Environment.addDecl"]
    
    Source --> ParseCmd
    ParseCmd --> ElabCmd
    ElabCmd --> ElabDecl
    ElabDecl --> ElabTerm
    ElabTerm --> TacticProof
    TacticProof --> TypeCheck
    TypeCheck --> AddEnv
```

The elaboration pipeline transforms source code into type-checked declarations:

1. **Parse Command**: Converts text to `Syntax` trees.
2. **Elaborate Command**: Processes top-level constructs like `def` or `theorem`.
3. **Elaborate Declaration**: Handles headers and bodies, including recursion. Lean compiles recursive definitions using recursors and `WellFounded.fix` [src/Lean/Declaration.lean:124-132]().
4. **Elaborate Term**: Core of term elaboration. Handles literals like `Nat` or `String` [src/Lean/Expr.lean:18-23]() and uses `MetaM` for type class resolution.
5. **Tactic-based Proof**: Executes tactics in `TacticM` to construct proof terms.
6. **Type Check**: Uses `MetaM.isDefEq` to verify definitional equality. The kernel uses `ReducibilityHints` to guide its *lazy delta reduction* strategy during this process [src/Lean/Declaration.lean:17-45]().
7. **Add to Environment**: Kernel validates the `Declaration` [src/Lean/Declaration.lean:185-193]() and adds it to the `Environment`.

**Sources:** [src/Lean/Declaration.lean:17-45](), [src/Lean/Declaration.lean:124-132](), [src/Lean/Declaration.lean:185-193](), [src/Lean/Expr.lean:18-23]()

## Core Type-Level Operations (MetaM)

The `MetaM` monad provides fundamental operations that underpin all type-level reasoning:

```mermaid
graph TB
    subgraph "MetaM Context and State"
        Ctx["Context<br/>• Config<br/>• LocalContext<br/>• LocalInstances"]
        State["State<br/>• MetavarContext<br/>• Cache<br/>• Postponed constraints"]
    end
    
    subgraph "Four Core Operations"
        IT["inferType<br/>Expr → MetaM Expr"]
        WHNF["whnf<br/>Weak Head Normal Form"]
        IDE["isDefEq<br/>Definitional Equality<br/>+ Unification"]
        SI["synthInstance<br/>Type Class Resolution"]
    end
    
    subgraph "Used By"
        Elab["Elaborator"]
        Tac["Tactics"]
        Simp["Simplifier"]
        Comp["Compiler"]
    end
    
    Ctx --> IT
    Ctx --> WHNF
    Ctx --> IDE
    Ctx --> SI
    State --> IT
    State --> WHNF
    State --> IDE
    State --> SI
    
    IT -.circular.-> WHNF
    IDE --> WHNF
    IDE --> IT
    SI --> IDE
    
    Elab --> IT
    Elab --> WHNF
    Elab --> IDE
    Elab --> SI
    Tac --> IT
    Tac --> WHNF
    Tac --> IDE
    Tac --> SI
    Simp --> WHNF
    Simp --> IDE
    Comp --> IT
```

**Implementation details:**

- **`inferType`**: Computes the type of an `Expr`.
- **`whnf`**: Reduces expressions to weak head normal form.
- **`isDefEq`**: Checks definitional equality.
- **Literal Recognition**: `MetaM` provides helper functions to recognize builtin literals like `getRawNatValue?`, `getIntValue?`, and `getBitVecValue?` [src/Lean/Meta/LitValues.lean:24-113]().

**Sources:** [src/Lean/Meta/Basic.lean:518-551](), [src/Lean/Meta/LitValues.lean:24-113]()

## Environment and Module System

The `Environment` stores all declarations, including `AxiomVal`, `DefinitionVal`, and `InductiveVal` [src/Lean/Declaration.lean:95-193]().

```mermaid
graph TB
    subgraph "Environment Structure"
        KEnv["Kernel.Environment<br/>• constants: ConstMap<br/>• const2ModIdx<br/>• extensions"]
        Base["base: VisibilityMap<br/>Kernel.Environment<br/>(private and public views)"]
        AsyncConsts["asyncConstsMap<br/>Asynchronously elaborated<br/>declarations"]
        Checked["checked: Task<br/>Kernel.Environment<br/>(final kernel env)"]
    end
    
    subgraph "Module Data"
        ModuleData["ModuleData<br/>• imports<br/>• constants<br/>• entries (extensions)"]
        Olean[".olean Files<br/>Compiled modules"]
        Ilean[".ilean Files<br/>IDE metadata"]
    end
    
    KEnv --> Base
    Base --> AsyncConsts
    AsyncConsts --> Checked
```

**Sources:** [src/Lean/Environment.lean:554-616](), [src/Lean/Declaration.lean:95-193]()

## Compilation Pipeline

Lean transforms high-level expressions into optimized C code. This involves handling primitives like `String` which require UTF-8 validation [src/Init/Data/String/Basic.lean:88-107]().

```mermaid
graph LR
    Expr["Elaborated Expressions"]
    ToLCNF["toLCNF<br/>A-Normal Form"]
    Simp["Simp Pass"]
    Specialize["Specialize"]
    ToMono["toMono<br/>Monomorphization"]
    CodeGen["C Code Generation"]
    
    Expr --> ToLCNF
    ToLCNF --> Simp
    Simp --> Specialize
    Specialize --> ToMono
    ToMono --> CodeGen
```

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean](), [src/Init/Data/String/Basic.lean:88-107]()

## IDE Support Architecture

The LSP server uses a watchdog-worker architecture for responsive IDE features. It relies on incremental compilation and `InfoTree`s [src/Lean/Elab/InfoTree.lean]() to provide metadata for user queries.

**Sources:** [src/Lean/Server/Watchdog.lean](), [src/Lean/Server/FileWorker.lean](), [src/Lean/Elab/InfoTree.lean]()

## Build System

**Multi-Stage Bootstrap Process**

Lean is self-hosting via a three-stage bootstrap. The `stage0` directory contains the pre-compiled C code needed to start the process. Bootstrap flags in `stage0/src/stdlib_flags.h` [stage0/src/stdlib_flags.h:1-29]() manage compatibility and optimization during this phase.

**Sources:** [stage0/src/stdlib_flags.h:1-29]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [.claude/skills/ci-log-retrieval/SKILL.md](.claude/skills/ci-log-retrieval/SKILL.md)
- [.claude/skills/stage2-build/SKILL.md](.claude/skills/stage2-build/SKILL.md)
- [.claude/skills/stage2-olean-test/SKILL.md](.claude/skills/stage2-olean-test/SKILL.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CMakeLists.txt](CMakeLists.txt)
- [doc/examples/compiler/run_test.sh](doc/examples/compiler/run_test.sh)
- [lean-toolchain](lean-toolchain)
- [script/Modulize.lean](script/Modulize.lean)
- [script/lakefile.toml](script/lakefile.toml)
- [script/lean-toolchain](script/lean-toolchain)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Lean/Compiler/MetaAttr.lean](src/Lean/Compiler/MetaAttr.lean)
- [src/Lean/ExtraModUses.lean](src/Lean/ExtraModUses.lean)
- [src/lake/Lake.lean](src/lake/Lake.lean)
- [src/lake/Lake/CLI.lean](src/lake/Lake/CLI.lean)
- [src/lake/Lake/Util.lean](src/lake/Lake/Util.lean)
- [src/lakefile.toml.in](src/lakefile.toml.in)
- [src/lean-toolchain](src/lean-toolchain)
- [src/lean.mk.in](src/lean.mk.in)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/stdlib.make.in](src/stdlib.make.in)
- [stage0/src/CMakeLists.txt](stage0/src/CMakeLists.txt)
- [stage0/src/lean.mk.in](stage0/src/lean.mk.in)
- [stage0/src/runtime/platform.cpp](stage0/src/runtime/platform.cpp)
- [stage0/src/shell/CMakeLists.txt](stage0/src/shell/CMakeLists.txt)
- [stage0/src/stdlib.make.in](stage0/src/stdlib.make.in)
- [stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c](stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c)
- [stage0/stdlib/Lean/Data/Position.c](stage0/stdlib/Lean/Data/Position.c)
- [stage0/stdlib/Lean/Meta/InferType.c](stage0/stdlib/Lean/Meta/InferType.c)
- [stage0/stdlib/Lean/Meta/LetToHave.c](stage0/stdlib/Lean/Meta/LetToHave.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/README.md](tests/README.md)
- [tests/bench/build/README.md](tests/bench/build/README.md)
- [tests/bench/build/lakeprof_measurements.py](tests/bench/build/lakeprof_measurements.py)
- [tests/bench/build/lakeprof_report_upload.py](tests/bench/build/lakeprof_report_upload.py)
- [tests/bench/build/lean_wrapper.py](tests/bench/build/lean_wrapper.py)
- [tests/bench/build/run_bench.sh](tests/bench/build/run_bench.sh)
- [tests/bench/dag_hassorry_issue.lean.out.expected](tests/bench/dag_hassorry_issue.lean.out.expected)
- [tests/bench/mergeSort/lean-toolchain](tests/bench/mergeSort/lean-toolchain)
- [tests/compile_bench/incr_header_load.lean](tests/compile_bench/incr_header_load.lean)
- [tests/compile_bench/incr_header_load.lean.init.sh](tests/compile_bench/incr_header_load.lean.init.sh)
- [tests/compile_bench/run_bench.sh](tests/compile_bench/run_bench.sh)
- [tests/elab_bench/run_bench.sh](tests/elab_bench/run_bench.sh)
- [tests/lake/run_clean.sh](tests/lake/run_clean.sh)
- [tests/lake/tests/shake/clean.sh](tests/lake/tests/shake/clean.sh)
- [tests/lake/tests/shake/input/lean-toolchain](tests/lake/tests/shake/input/lean-toolchain)
- [tests/lean-toolchain](tests/lean-toolchain)
- [tests/measure.py](tests/measure.py)
- [tests/repeatedly.py](tests/repeatedly.py)
- [tests/util.sh](tests/util.sh)

</details>



This page provides a comprehensive guide to building, testing, and contributing to Lean 4. It covers the multi-stage bootstrap process, the CMake/Lake build infrastructure, and the development environment setup.

## Purpose and Scope

This document is intended for developers who want to modify Lean's implementation. It explains:
- The three-stage bootstrap process (Stage 0, 1, and 2).
- Local development workflows using `make` and `ctest`.
- The relationship between the C++ runtime and Lean-based compiler components.
- How to run and manage the extensive test and benchmark suite.

---

## Build System Architecture

Lean uses **CMake** as the primary meta-build system, which coordinates the compilation of the C++ runtime and the multi-stage Lean bootstrap.

### Multi-Stage Bootstrap Process

Lean is self-hosted: the compiler and standard library are written in Lean. To break the circular dependency, Lean uses a bootstrap process.

```mermaid
graph TD
    subgraph "Stage 0 (The Seed)"
        S0_C["stage0/src/*.c<br/>(Archived C code)"]
        S0_Bin["stage0/bin/lean<br/>(Bootstrap binary)"]
    end
    
    subgraph "Stage 1 (Current Source)"
        S1_Lean["src/Lean/*.lean<br/>src/Init/*.lean<br/>(New Lean code)"]
        S1_CPP["src/runtime/*.cpp<br/>(New C++ code)"]
        S1_Bin["stage1/bin/lean"]
    end
    
    subgraph "Stage 2 (Verification)"
        S2_Lean["src/Lean/*.lean<br/>(Self-compiled)"]
        S2_Bin["stage2/bin/lean"]
    end

    S0_C -- "Compiled by C++ compiler" --> S0_Bin
    S0_Bin -- "Compiles" --> S1_Lean
    S1_Lean -- "Generates C" --> S1_C["stage1/lib/temp/*.c"]
    S1_C & S1_CPP -- "Linked" --> S1_Bin
    S1_Bin -- "Compiles" --> S2_Lean
    S2_Lean -- "Generates C" --> S2_C["stage2/lib/temp/*.c"]
    S2_C & S1_CPP -- "Linked" --> S2_Bin
```
**Sources:** [CMakeLists.txt:139-183](), [src/stdlib.make.in:46-48]()

### Build Configuration and Stages

The build is configured via `src/CMakeLists.txt`. Key variables include:
- `STAGE`: Defines which stage is being built (0, 1, 2, or 3) [src/CMakeLists.txt:5-7]().
- `PREV_STAGE`: Path to the compiler used to build the current stage [src/CMakeLists.txt:163-176]().
- `USE_LAKE`: Toggles between using Lake or `leanmake` for building libraries [src/CMakeLists.txt:116]().

| Stage | Binary Path | Purpose |
| :--- | :--- | :--- |
| **Stage 0** | `stage0/bin/lean` | A pre-compiled version of Lean used to compile the current `src` directory. |
| **Stage 1** | `stage1/bin/lean` | Built by Stage 0 from the current `src`. This is what developers usually use. |
| **Stage 2** | `stage2/bin/lean` | Built by Stage 1 from the current `src`. Used to verify the compiler is fixed-point. |

**Sources:** [CMakeLists.txt:139-183](), [src/CMakeLists.txt:116-128]()

---

## Local Development Workflow

### Building Lean

The standard way to build Lean is using `make` from a build directory.

```bash
# Recommended build command
make -j$(nproc) -C build/release
```
**Sources:** [.claude/CLAUDE.md:5-9]()

### Build Entities and Data Flow

The following diagram maps build system concepts to the actual file and directory structure used during a build.

```mermaid
graph LR
    subgraph "Input Space"
        SRC["src/ (Lean/C++ Sources)"]
        ST0["stage0/ (C Sources)"]
    end

    subgraph "Build System Space"
        CM["CMakeLists.txt"]
        SM["stdlib.make.in"]
        LK["lakefile.toml.in"]
    end

    subgraph "Output Space (build/)"
        S1_BIN["stage1/bin/lean"]
        S1_LIB["stage1/lib/lean/libLean.a"]
        S1_TEMP["stage1/lib/temp/ (C IR)"]
    end

    SRC -- "Configures" --> CM
    CM -- "Generates" --> SM
    CM -- "Generates" --> LK
    ST0 -- "Bootstrap" --> S1_BIN
    S1_BIN -- "Compiles src/" --> S1_TEMP
    S1_TEMP -- "Archived into" --> S1_LIB
```
**Sources:** [src/CMakeLists.txt:1-20](), [src/stdlib.make.in:17-22](), [src/lakefile.toml.in:31-42]()

### Modifying Stage 0
**Never manually edit files under `stage0/`.** The `stage0/` directory is a snapshot of `src/` produced by the `update-stage0` target. To change Stage 0, edit the corresponding file in `src/` and run the update script.
**Sources:** [.claude/CLAUDE.md:76-78]()

---

## Testing and Benchmarking

Lean uses **CTest** to manage a diverse suite of tests and benchmarks.

### Test Piles and Directories
- **Test Directory**: A directory containing `run_test.sh` or `run_bench.sh`. It represents a single test [tests/README.md:7-10]().
- **Test Pile**: A directory where each `.lean` file is a separate test case [tests/README.md:11-15]().

### Running Tests
Tests are typically run through `make test` or `ctest`.

```bash
# Run all tests
CTEST_PARALLEL_LEVEL="$(nproc)" CTEST_OUTPUT_ON_FAILURE=1 make -C build/release test

# Run a specific test by regex
make -C build/release test ARGS="-R 'grind_ematch'"
```
**Sources:** [.claude/CLAUDE.md:14-25](), [tests/README.md:66-71]()

### Test Environment
Tests are executed using helper scripts like `tests/with_stage1_test_env.sh` which sets up the necessary `PATH` and `LEAN_PATH` [tests/CMakeLists.txt:54-58]().

| Test Category | Description |
| :--- | :--- |
| `elab` | Elaborates Lean files and compares output against `.out.expected` [tests/README.md:43-44](). |
| `compile` | Compiles Lean files to binaries and executes them [tests/README.md:34-36](). |
| `server` | Tests LSP server requests and interactive features [tests/README.md:50-51](). |
| `bench` | Measures performance metrics like instructions and wall-clock time [tests/README.md:168-170](). |

**Sources:** [tests/README.md:34-62](), [tests/CMakeLists.txt:23-41]()

---

## Library Build Infrastructure

Lean libraries (`Init`, `Std`, `Lean`, `Lake`) can be built using either `leanmake` or `Lake`.

### Lake Configuration
When `USE_LAKE` is `ON`, CMake generates a `lakefile.toml` from `src/lakefile.toml.in`. This file defines the library targets and their dependencies [src/lakefile.toml.in:1-11]().

- **Target Definitions**: `Init`, `Std`, `Lean`, `Lake`, `Leanc`, etc. [src/lakefile.toml.in:56-103]().
- **Plugins**: The Stage 1 build uses the previous stage's Lake shared library as a plugin to prevent ABI breakages during bootstrapping [src/lakefile.toml.in:82-84]().

### leanmake (Legacy/Alternative)
If `USE_LAKE` is `OFF`, the build uses `src/lean.mk.in`. This Makefile handles:
- Dependency generation via `lean --deps` [src/lean.mk.in:67-72]().
- Compilation of `.lean` to `.olean` and `.c` [src/lean.mk.in:74-82]().
- Creation of static archives (`.a`) [src/lean.mk.in:138-158]().

**Sources:** [src/stdlib.make.in:53-91](), [src/lean.mk.in:1-45]()

---

## Code Contribution Standards

### Module Headers
Files in `src/Lean/`, `src/Std/`, and `src/lake/Lake/` must include `module` and `prelude` declarations. This ensures no standard library features are auto-imported [.claude/CLAUDE.md:120-131]().

### Commit Conventions
- **Format**: `<type>: <subject>` (e.g., `feat: add new tactic`).
- **Changelog Labels**: PRs should be labeled with `changelog-*` categories (e.g., `changelog-compiler`, `changelog-tactics`) [.claude/CLAUDE.md:89-118]().

**Sources:** [.claude/CLAUDE.md:89-140]()

---

# Page: Core Language System

# Core Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Core Language System encompasses the fundamental language processing infrastructure that transforms Lean source code into its internal representation and back. This includes parsing surface syntax into syntax trees, elaborating those trees into well-typed expressions, managing the global environment, and converting expressions back to readable syntax.

For information about the tactics framework and proof automation, see [Proof Automation and Tactics](#4). For details about the compiler backend and code generation, see [Compiler Backend](#6).

## System Architecture

The Core Language System forms the foundation of Lean's language processing pipeline, consisting of primary subsystems that work together to process Lean code:

```mermaid
graph TD
    subgraph "Core Language System"
        Parser["Parser System<br/>(src/Lean/Parser/)"]
        Syntax["Syntax Trees<br/>(TSyntax, Syntax)"]
        Elab["Elaboration System<br/>(src/Lean/Elab/)"]
        Expr["Expression System<br/>(src/Lean/Expr.lean)"]
        PrettyPrint["Pretty Printer<br/>(src/Lean/PrettyPrinter/)"]
        Env["Environment<br/>(src/Lean/Environment.lean)"]
    end
    
    Input["Source Code"] --> Parser
    Parser --> Syntax
    Syntax --> Elab
    Elab --> Expr
    Expr --> Env
    Expr --> PrettyPrint
    PrettyPrint --> Output["Formatted Output"]
    
    Elab --> Syntax
    PrettyPrint --> Syntax
```

**Core Language Processing Pipeline**

Sources: [src/Lean/Expr.lean:15-132](), [src/Init/Prelude.lean:17-22]()

## Parser and Syntax

The Parser system transforms raw text into a `Syntax` tree. This is an extensible system where new syntax rules can be added dynamically. For details, see [Parser and Syntax](#2.1).

Sources: [src/Init/Prelude.lean:20-22]()

## Expression System and Kernel

The `Expr` type serves as Lean's core internal representation for all terms, types, and proofs. It provides a kernel-compatible representation that the type checker and other core systems operate on.

```mermaid
graph TD
    subgraph "Expr Constructors [src/Lean/Expr.lean]"
        BVar["bvar<br/>de Bruijn indices"]
        FVar["fvar<br/>free variables"]
        MVar["mvar<br/>metavariables"]
        Sort["sort<br/>Type, Prop"]
        Const["const<br/>constants"]
        App["app<br/>function application"]
        Lam["lam<br/>lambda abstraction"]
        ForallE["forallE<br/>dependent products"]
        LetE["letE<br/>let expressions"]
        Lit["lit<br/>literals"]
        MData["mdata<br/>metadata"]
        Proj["proj<br/>projections"]
    end
    
    subgraph "Supporting Types"
        Literal["Literal<br/>natVal, strVal"]
        BinderInfo["BinderInfo<br/>implicit/explicit"]
        Level["Level<br/>universe levels"]
        Name["Name<br/>hierarchical names"]
    end
    
    Expr --> BVar
    Expr --> FVar
    Expr --> MVar
    Expr --> Sort
    Expr --> Const
    Expr --> App
    Expr --> Lam
    Expr --> ForallE
    Expr --> LetE
    Expr --> Lit
    Expr --> MData
    Expr --> Proj
    
    Sort --> Level
    Const --> Level
    Const --> Name
    Lam --> BinderInfo
    ForallE --> BinderInfo
    Lit --> Literal
```

**Expression Type Hierarchy**

The expression system provides constant-time queries for important properties through cached data in `Expr.Data` [src/Lean/Expr.lean:132-160]():
- `hasFVar`, `hasExprMVar`, `hasLevelMVar` - containment checks.
- `looseBVarRange` - scope analysis for bound variables.
- `approxDepth` - structural depth for optimization.

For details, see [Expression System and Kernel](#2.2).

Sources: [src/Lean/Expr.lean:17-80](), [src/Lean/Expr.lean:132-160](), [src/Lean/Expr.lean:201-220]()

## Elaboration Pipeline

The elaboration system transforms surface syntax into well-typed expressions through bidirectional type checking. It handles implicit arguments, metavariable inference, and complex language constructs. For details, see [Elaboration Pipeline](#2.3).

Sources: [src/Lean/Meta/LitValues.lean:11-21]()

## Pretty Printer and Delaboration

The pretty printer (delaborator) converts internal `Expr` representations back to readable `Syntax`, serving as the inverse of elaboration. It uses the `DelabM` monad to manage formatting options and sub-expression tracking. For details, see [Pretty Printer and Delaboration](#2.4).

Sources: [src/Lean/Data/Name.lean:206-210]()

## Incremental Compilation

Lean 4 supports incremental elaboration to enable efficient interactive development. It uses a snapshot system to reuse results from previous elaboration runs when a file is edited. For details, see [Incremental Compilation](#2.5).

Sources: [src/Lean/Expr.lean:119-130]()

## Built-in Literal Support

The Core Language System includes specialized functions for recognizing and evaluating literal values (simprocs). These allow the system to treat complex encoded terms (like `OfNat.ofNat`) as primitive values during simplification and reduction.

| Literal Type | Recognition Function | Code Pointer |
| :--- | :--- | :--- |
| **Natural** | `getNatValue?` | [src/Lean/Meta/LitValues.lean:38-43]() |
| **Integer** | `getIntValue?` | [src/Lean/Meta/LitValues.lean:46-51]() |
| **String** | `getStringValue?` | [src/Lean/Meta/LitValues.lean:79-82]() |
| **BitVector** | `getBitVecValue?` | [src/Lean/Meta/LitValues.lean:99-112]() |
| **Float** | `getFloatValue?` | [src/Lean/Meta/LitValues.lean:156-161]() |

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserVal["User Literal<br/>'42' or 'true'"]
    end

    subgraph "Code Entity Space"
        LitVal["Lean.Literal<br/>(src/Lean/Expr.lean)"]
        GetVal["Lean.Meta.getNatValue?<br/>(src/Lean/Meta/LitValues.lean)"]
        ExprLit["Lean.Expr.lit<br/>(src/Lean/Expr.lean)"]
    end

    UserVal --> LitVal
    LitVal --> ExprLit
    ExprLit --> GetVal
```

**Literal Processing: From User Input to Meta-level Recognition**

Sources: [src/Lean/Meta/LitValues.lean:23-177](), [src/Lean/Expr.lean:17-23]()

---

# Page: Parser and Syntax

# Parser and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [src/Init/Meta.lean](src/Init/Meta.lean)
- [src/Init/Notation.lean](src/Init/Notation.lean)
- [src/Init/NotationExtra.lean](src/Init/NotationExtra.lean)
- [src/Lean/Compiler/IR/Meta.lean](src/Lean/Compiler/IR/Meta.lean)
- [src/Lean/Data/Format.lean](src/Lean/Data/Format.lean)
- [src/Lean/Data/Json/FromToJson/Basic.lean](src/Lean/Data/Json/FromToJson/Basic.lean)
- [src/Lean/Data/Json/Stream.lean](src/Lean/Data/Json/Stream.lean)
- [src/Lean/Elab/Binders.lean](src/Lean/Elab/Binders.lean)
- [src/Lean/Elab/BuiltinCommand.lean](src/Lean/Elab/BuiltinCommand.lean)
- [src/Lean/Elab/BuiltinNotation.lean](src/Lean/Elab/BuiltinNotation.lean)
- [src/Lean/Elab/Calc.lean](src/Lean/Elab/Calc.lean)
- [src/Lean/Elab/CheckTactic.lean](src/Lean/Elab/CheckTactic.lean)
- [src/Lean/Elab/Deriving/TypeName.lean](src/Lean/Elab/Deriving/TypeName.lean)
- [src/Lean/Elab/Do.lean](src/Lean/Elab/Do.lean)
- [src/Lean/Elab/ErrorExplanation.lean](src/Lean/Elab/ErrorExplanation.lean)
- [src/Lean/Elab/GuardMsgs.lean](src/Lean/Elab/GuardMsgs.lean)
- [src/Lean/Elab/MatchAltView.lean](src/Lean/Elab/MatchAltView.lean)
- [src/Lean/Elab/MatchExpr.lean](src/Lean/Elab/MatchExpr.lean)
- [src/Lean/Elab/Mixfix.lean](src/Lean/Elab/Mixfix.lean)
- [src/Lean/Elab/PatternVar.lean](src/Lean/Elab/PatternVar.lean)
- [src/Lean/Elab/Quotation.lean](src/Lean/Elab/Quotation.lean)
- [src/Lean/Elab/Syntax.lean](src/Lean/Elab/Syntax.lean)
- [src/Lean/Elab/Tactic/Calc.lean](src/Lean/Elab/Tactic/Calc.lean)
- [src/Lean/Level.lean](src/Lean/Level.lean)
- [src/Lean/Linter/UnusedVariables.lean](src/Lean/Linter/UnusedVariables.lean)
- [src/Lean/Meta/Tactic/AC/Main.lean](src/Lean/Meta/Tactic/AC/Main.lean)
- [src/Lean/Parser.lean](src/Lean/Parser.lean)
- [src/Lean/Parser/Basic.lean](src/Lean/Parser/Basic.lean)
- [src/Lean/Parser/Command.lean](src/Lean/Parser/Command.lean)
- [src/Lean/Parser/Extension.lean](src/Lean/Parser/Extension.lean)
- [src/Lean/Parser/Extra.lean](src/Lean/Parser/Extra.lean)
- [src/Lean/Parser/StrInterpolation.lean](src/Lean/Parser/StrInterpolation.lean)
- [src/Lean/Parser/Syntax.lean](src/Lean/Parser/Syntax.lean)
- [src/Lean/Parser/Term.lean](src/Lean/Parser/Term.lean)
- [src/Lean/Parser/Types.lean](src/Lean/Parser/Types.lean)
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean](src/Lean/PrettyPrinter/Delaborator/Basic.lean)
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean](src/Lean/PrettyPrinter/Delaborator/Builtins.lean)
- [src/Lean/PrettyPrinter/Delaborator/Options.lean](src/Lean/PrettyPrinter/Delaborator/Options.lean)
- [src/Lean/PrettyPrinter/Formatter.lean](src/Lean/PrettyPrinter/Formatter.lean)
- [src/Lean/PrettyPrinter/Parenthesizer.lean](src/Lean/PrettyPrinter/Parenthesizer.lean)
- [src/Lean/Server/CodeActions.lean](src/Lean/Server/CodeActions.lean)
- [src/Lean/Server/CodeActions/Attr.lean](src/Lean/Server/CodeActions/Attr.lean)
- [src/Lean/Server/CodeActions/Provider.lean](src/Lean/Server/CodeActions/Provider.lean)
- [src/Lean/Syntax.lean](src/Lean/Syntax.lean)
- [tests/elab/13269.lean](tests/elab/13269.lean)
- [tests/elab/grind_unnecessary_hypothesis.lean](tests/elab/grind_unnecessary_hypothesis.lean)
- [tests/elab/guard_msgs.lean](tests/elab/guard_msgs.lean)
- [tests/elab_fail/linterUnusedVariables.lean.out.expected](tests/elab_fail/linterUnusedVariables.lean.out.expected)
- [tests/elab_fail/warningAsError.lean.out.expected](tests/elab_fail/warningAsError.lean.out.expected)
- [tests/playground/parser/parser.lean](tests/playground/parser/parser.lean)
- [tests/server_interactive/semanticTokens.lean.out.expected](tests/server_interactive/semanticTokens.lean.out.expected)

</details>



## Purpose and Scope

This document describes Lean 4's parsing system and syntax tree representation. It covers how source text is transformed into structured `Syntax` objects, the parser combinator infrastructure that defines Lean's grammar, and the representation of parsed code before elaboration.

For information about how syntax trees are elaborated into typed expressions, see [Elaboration Pipeline](#2.3). For details on the kernel's expression representation after elaboration, see [Expression System and Kernel](#2.2).

## Overview of Parsing in Lean 4

Lean 4's parser transforms source text into `Syntax` trees, which are intermediate data structures that preserve source location information and support extensibility through user-defined syntax. The parsing system is built on parser combinators and supports error recovery, allowing the parser to continue after encountering errors.

**Parser Pipeline**

```mermaid
graph LR
    SourceText["Source Text<br/>(String)"]
    Lexer["Tokenization<br/>(tokenFn)"]
    Parser["Parser Combinators<br/>(ParserFn)"]
    SyntaxTree["Syntax Trees<br/>(Syntax)"]
    Elaboration["Elaboration<br/>(Command/Term ElabM)"]
    
    SourceText --> Lexer
    Lexer --> Parser
    Parser --> SyntaxTree
    SyntaxTree --> Elaboration
    
    Parser -.uses.-> ParserContext["ParserContext<br/>(env, tokens, options)"]
    Parser -.uses.-> ParserState["ParserState<br/>(pos, stxStack, errorMsg)"]
```

Sources: [src/Lean/Parser/Basic.lean:13-62](), [src/Lean/Parser/Types.lean:190-205]()

## Syntax Tree Representation

The `Syntax` type is the core data structure representing parsed code. Each syntax node has a kind (identifying what grammatical construct it represents), an array of arguments (child nodes or tokens), and source position information.

**Syntax Node Structure**

```mermaid
graph TB
    Syntax["Syntax"]
    
    Syntax --> Node["Syntax.node<br/>(kind, args[])"]
    Syntax --> Atom["Syntax.atom<br/>(info, val: String)"]
    Syntax --> Ident["Syntax.ident<br/>(info, rawVal, val: Name)"]
    Syntax --> Missing["Syntax.missing"]
    
    Node --> SyntaxNodeKind["SyntaxNodeKind<br/>(Name)"]
    Node --> Args["Array Syntax"]
    Node --> Info["SourceInfo<br/>(pos, trailing)"]
    
    SyntaxNodeKind -.examples.-> Examples["`Lean.Parser.Command.declaration`<br/>`Lean.Parser.Term.app`<br/>`Lean.Parser.Tactic.intro`"]
```

Sources: [src/Lean/Parser/Types.lean:17-22](), [src/Lean/Parser/Basic.lean:116-135]()

Key properties of `Syntax` nodes:
- **Source fidelity**: Preserves exact source positions for error reporting and IDE features.
- **Extensibility**: New syntax kinds can be added through macros and notation.
- **Uniformity**: All parsed constructs use the same `Syntax` type, though typed wrappers like `TSyntax` are used in the elaborator for type safety. [src/Init/Notation.lean:105-106]()

## Parser Combinators and Infrastructure

Lean's parser is a combinatoric, non-monadic, lexer-less, memoizing recursive-descent parser. [src/Lean/Parser/Basic.lean:28-32]().

**Core Parser Types**

| Type | Purpose | Key Operations |
|------|---------|----------------|
| `ParserFn` | Linear function `ParserState → ParserState` | `andthenFn`, `nodeFn` |
| `Parser` | Wraps `ParserFn` with `ParserInfo` metadata | `andthen`, `node`, `leading_parser` |
| `ParserContext` | Immutable parsing context (env, tokens, options) | [src/Lean/Parser/Types.lean:194-205]() |
| `ParserState` | Mutable state (pos, syntax stack, errors) | [src/Lean/Parser/Basic.lean:32-35]() |

**Error Recovery Parsers**

Lean includes specialized parsers for error recovery, allowing parsing to continue after syntax errors by skipping input until a known delimiter.

```mermaid
graph LR
    skipUntil["skipUntil<br/>(pred: Char → Bool)"]
    skipUntilWs["skipUntilWs"]
    skipUntilWsOrDelim["skipUntilWsOrDelim"]
    
    skipUntil --> skipUntilWs
    skipUntil --> skipUntilWsOrDelim
    
    skipUntilWs -.predicate.-> Whitespace["Char.isWhitespace"]
    skipUntilWsOrDelim -.predicate.-> Delimiters["isWhitespace || c ∈ '():|{}'"]
```

Sources: [src/Lean/Parser/Command.lean:27-41]()

## Command Parsing

Commands are the top-level constructs in Lean source files. The command parser infrastructure defines the grammar for declarations, imports, attributes, and other top-level constructs.

**Command Parser Hierarchy**

```mermaid
graph TB
    commandParser["commandParser"]
    
    commandParser --> declaration["Parser.Command.declaration"]
    commandParser --> moduleDoc["moduleDoc"]
    commandParser --> namespace["elabNamespace"]
    commandParser --> section["elabSection"]
    
    declaration --> declModifiers["declModifiers"]
    declaration --> declId["declId"]
    declaration --> declSig["declSig"]
    declaration --> declBody["declBody"]
```

Sources: [src/Lean/Parser/Command.lean:59-121](), [src/Lean/Elab/BuiltinCommand.lean:101-118]()

**Declaration Components**

| Component | Syntax | Purpose |
|-----------|--------|---------|
| `declId` | `ident >> optional (".{" >> sepBy1 ident "," >> "}")` | Name with optional universe parameters [src/Lean/Parser/Command.lean:124-127]() |
| `declSig` | `binder* >> Term.typeSpec` | Parameters and required result type [src/Lean/Parser/Command.lean:130-131]() |
| `declModifiers` | `docComment? >> attributes? >> visibility? ...` | Modifiers like `private`, `unsafe`, `partial` [src/Lean/Parser/Command.lean:114-121]() |

## Syntax Quotations

Syntax quotations allow constructing and pattern-matching on syntax trees. They are parsed into syntax nodes that the macro expander later processes.

**Quotation Types**

```mermaid
graph TB
    quot["Syntax Quotations"]
    
    quot --> termQuot["Term.quot<br/>`(...)"]
    quot --> cmdQuot["Command.quot<br/>`( commandParser+ )"]
    
    termQuot --> precheckedQuot["Term.precheckedQuot<br/>``(...)"]
    
    quot --> antiquot["Antiquotations<br/>$name"]
```

Sources: [src/Lean/Parser/Command.lean:19-52]()

## Built-in Term Parsers

Lean provides a set of built-in parsers for standard terms, such as identifiers, literals, and universe sorts.

| Parser | Syntax | Source |
|--------|--------|--------|
| `ident` | Identifier | [src/Lean/Parser/Term.lean:125-126]() |
| `num` | Numeric literal | [src/Lean/Parser/Term.lean:127-128]() |
| `str` | String literal | [src/Lean/Parser/Term.lean:131-132]() |
| `type` | `Type` or `Type u` | [src/Lean/Parser/Term.lean:136-137]() |
| `sort` | `Sort` or `Sort u` | [src/Lean/Parser/Term.lean:139-140]() |
| `prop` | `Prop` | [src/Lean/Parser/Term.lean:141-145]() |
| `byTactic` | `by tacticSeq` | [src/Lean/Parser/Term.lean:107-108]() |

## Docstrings and Comments

Lean supports standard comments and specialized documentation comments (`docComment`).

- **Module Docs**: `/-! ... -/` are parsed by `moduleDoc` and associated with the module [src/Lean/Parser/Command.lean:59-62]().
- **Declaration Docs**: `/-- ... -/` are parsed by `docComment` and form part of `declModifiers` [src/Lean/Parser/Term.lean:77-93]().
- **Verso Support**: If the `doc.verso` option is enabled, docstrings are parsed as Verso markup using `versoCommentBodyFn` [src/Lean/Parser/Term.lean:22-54]().

Sources: [src/Lean/Parser/Term.lean:22-93](), [src/Lean/Parser/Command.lean:59-62]()

## Integration with Elaboration

After parsing, the `Syntax` tree is processed by elaborators. For commands, the `CommandElab` functions (registered via `builtin_command_elab`) transform syntax into environment updates.

**Command Elaboration Examples**

| Command | Elaborator | Action |
|---------|------------|--------|
| `namespace` | `elabNamespace` | Registers a new namespace in the environment [src/Lean/Elab/BuiltinCommand.lean:101-104]() |
| `section` | `elabSection` | Pushes a new scope with optional modifiers [src/Lean/Elab/BuiltinCommand.lean:106-118]() |
| `moduleDoc` | `elabModuleDoc` | Adds documentation to the environment [src/Lean/Elab/BuiltinCommand.lean:24-43]() |

Sources: [src/Lean/Elab/BuiltinCommand.lean:24-118]()

---

# Page: Expression System and Kernel

# Expression System and Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/ShareCommon.lean](src/Init/ShareCommon.lean)
- [src/Lean/Declaration.lean](src/Lean/Declaration.lean)
- [src/Lean/Expr.lean](src/Lean/Expr.lean)
- [src/Lean/Meta/LitValues.lean](src/Lean/Meta/LitValues.lean)
- [src/Lean/Meta/Match/Value.lean](src/Lean/Meta/Match/Value.lean)
- [src/Lean/Meta/Offset.lean](src/Lean/Meta/Offset.lean)
- [src/Lean/Replay.lean](src/Lean/Replay.lean)
- [src/bin/lean.in](src/bin/lean.in)
- [src/kernel/declaration.cpp](src/kernel/declaration.cpp)
- [src/kernel/declaration.h](src/kernel/declaration.h)
- [src/kernel/environment.cpp](src/kernel/environment.cpp)
- [src/kernel/expr.cpp](src/kernel/expr.cpp)
- [src/kernel/expr.h](src/kernel/expr.h)
- [src/kernel/expr_eq_fn.cpp](src/kernel/expr_eq_fn.cpp)
- [src/kernel/for_each_fn.h](src/kernel/for_each_fn.h)
- [src/kernel/level.cpp](src/kernel/level.cpp)
- [src/kernel/level.h](src/kernel/level.h)
- [src/kernel/local_ctx.h](src/kernel/local_ctx.h)
- [src/kernel/replace_fn.cpp](src/kernel/replace_fn.cpp)
- [src/kernel/type_checker.cpp](src/kernel/type_checker.cpp)
- [src/kernel/type_checker.h](src/kernel/type_checker.h)
- [src/runtime/array_ref.h](src/runtime/array_ref.h)
- [src/runtime/interrupt.cpp](src/runtime/interrupt.cpp)
- [src/runtime/interrupt.h](src/runtime/interrupt.h)
- [src/runtime/list_ref.h](src/runtime/list_ref.h)
- [src/runtime/memory.cpp](src/runtime/memory.cpp)
- [src/runtime/object_ref.h](src/runtime/object_ref.h)
- [src/runtime/option_ref.h](src/runtime/option_ref.h)
- [src/runtime/sharecommon.cpp](src/runtime/sharecommon.cpp)
- [src/runtime/sharecommon.h](src/runtime/sharecommon.h)
- [src/runtime/stack_overflow.cpp](src/runtime/stack_overflow.cpp)
- [src/runtime/stackinfo.cpp](src/runtime/stackinfo.cpp)
- [src/runtime/string_ref.h](src/runtime/string_ref.h)
- [src/util/alloc.h](src/util/alloc.h)
- [src/util/kvmap.h](src/util/kvmap.h)
- [src/util/name.h](src/util/name.h)
- [stage0/src/kernel/replace_fn.cpp](stage0/src/kernel/replace_fn.cpp)
- [stage0/src/runtime/sharecommon.h](stage0/src/runtime/sharecommon.h)
- [stage0/src/util/alloc.h](stage0/src/util/alloc.h)
- [tests/elab/10577.lean](tests/elab/10577.lean)
- [tests/elab/bvarcrash.lean](tests/elab/bvarcrash.lean)
- [tests/elab/match_float.lean](tests/elab/match_float.lean)

</details>



This document covers the internal representation of Lean expressions through the `Expr` data structure and the trusted kernel that validates all declarations. The kernel serves as Lean's soundness foundation—a small, auditable type checker implemented in C++ that all other system components must ultimately defer to.

The expression system represents all Lean terms uniformly, from simple literals to complex dependent types. The kernel then validates these expressions, ensuring type correctness and definitional equality without trusting the elaborator, tactic system, or any other component.

For information about syntax trees and parsing, see page 2.1. For elaboration from syntax to typed expressions, see page 2.3. For metaprogramming operations built on top of the kernel, see page 3.1.

## Core Expression Data Structure

The `Expr` inductive type in [src/Lean/Expr.lean:302-467]() defines the fundamental representation for all Lean expressions. It uses a locally nameless approach with de Bruijn indices for bound variables and free variable identifiers for unbound variables.

### Expression Constructors

```mermaid
graph TD
    Expr["Expr"]
    
    Expr --> bvar["bvar (deBruijnIndex : Nat)"]
    Expr --> fvar["fvar (fvarId : FVarId)"]
    Expr --> mvar["mvar (mvarId : MVarId)"]
    Expr --> sort["sort (u : Level)"]
    Expr --> const["const (declName : Name) (us : List Level)"]
    Expr --> app["app (fn : Expr) (arg : Expr)"]
    Expr --> lam["lam (binderName : Name) (binderType : Expr) (body : Expr) (binderInfo : BinderInfo)"]
    Expr --> forallE["forallE (binderName : Name) (binderType : Expr) (body : Expr) (binderInfo : BinderInfo)"]
    Expr --> letE["letE (declName : Name) (type : Expr) (value : Expr) (body : Expr) (nondep : Bool)"]
    Expr --> lit["lit (literal : Literal)"]
    Expr --> mdata["mdata (data : MData) (expr : Expr)"]
    Expr --> proj["proj (typeName : Name) (idx : Nat) (struct : Expr)"]
```

**Expression Constructor Overview**

Sources: [src/Lean/Expr.lean:302-467]()

### Literal Values and Metadata

The expression system includes specialized support for literal values and expression metadata:

```mermaid
graph TD
    subgraph "Literal System"
        Literal["Literal"]
        Literal --> natVal["natVal (val : Nat)"]
        Literal --> strVal["strVal (val : String)"]
    end
    
    subgraph "Expression Metadata"
        ExprData["Expr.Data (UInt64)"]
        ExprData --> hash["hash (32 bits)"]
        ExprData --> approxDepth["approxDepth (8 bits)"]
        ExprData --> flags["flags (4 bits)"]
        ExprData --> looseBVarRange["looseBVarRange (20 bits)"]
        
        flags --> hasFVar["hasFVar"]
        flags --> hasExprMVar["hasExprMVar"]
        flags --> hasLevelMVar["hasLevelMVar"]
        flags --> hasLevelParam["hasLevelParam"]
    end
    
    subgraph "Binder Information"
        BinderInfo["BinderInfo"]
        BinderInfo --> default["default"]
        BinderInfo --> implicit["implicit"]
        BinderInfo --> strictImplicit["strictImplicit"]
        BinderInfo --> instImplicit["instImplicit"]
    end
```

**Core Expression Components**

Sources: [src/Lean/Expr.lean:18-23](), [src/Lean/Expr.lean:71-80](), [src/Lean/Expr.lean:132-159]()

## The Kernel Type Checker

The kernel is the core validation engine. It is responsible for type checking declarations and checking definitional equality between terms.

### Type Checker Operations

The `type_checker` class in C++ implements the rules of Lean's type theory. Key operations include type inference, WHNF (Weak Head Normal Form) reduction, and definitional equality checks.

```mermaid
graph TD
    subgraph "type_checker (src/kernel/type_checker.cpp)"
        infer["infer_type (expr)"]
        whnf["whnf (expr)"]
        isDefEq["is_def_eq (expr, expr)"]
        
        infer --> inferApp["infer_app"]
        infer --> inferLambda["infer_lambda"]
        infer --> inferPi["infer_pi"]
        infer --> inferConst["infer_constant"]
        
        whnf --> reduce["reduce"]
        whnf --> lazyDelta["lazy_delta_reduction"]
        
        isDefEq --> quickCheck["is_eqp / hash check"]
        isDefEq --> structural["structural comparison"]
        isDefEq --> unfold["unfolding (delta reduction)"]
    end
```

**Kernel Type Checker Architecture**

Sources: [src/kernel/type_checker.cpp:53-177](), [src/kernel/type_checker.h:1-50]()

### Resource Management and Safety

The kernel includes mechanisms to prevent infinite recursion and excessive resource consumption during type checking.

| Mechanism | Description | Code Pointer |
| :--- | :--- | :--- |
| **Heartbeats** | Approximates execution time to prevent hangs. | [src/runtime/interrupt.cpp:51-55]() |
| **Recursion Depth** | Limits stack depth for the type checker. | [src/runtime/interrupt.cpp:74-80]() |
| **Definition Safety** | Tracks if a declaration is `safe`, `unsafe`, or `partial`. | [src/Lean/Declaration.lean:116-118]() |
| **Reducibility Hints** | Guides the kernel on when to unfold definitions. | [src/Lean/Declaration.lean:46-50]() |

Sources: [src/runtime/interrupt.h:45-67](), [src/Lean/Declaration.lean:116-123]()

## Declarations and Environment

The `Environment` stores the state of a Lean session, including all validated constants. Constants are added to the environment via `Declaration` objects.

### Declaration Types

```mermaid
graph TD
    Declaration["Declaration (src/Lean/Declaration.lean)"]
    
    Declaration --> axiomDecl["axiomDecl (AxiomVal)"]
    Declaration --> defnDecl["defnDecl (DefinitionVal)"]
    Declaration --> thmDecl["thmDecl (TheoremVal)"]
    Declaration --> opaqueDecl["opaqueDecl (OpaqueVal)"]
    Declaration --> inductDecl["inductDecl (InductiveVal)"]
    Declaration --> quotDecl["quotDecl"]
```

**Declaration System**

Sources: [src/Lean/Declaration.lean:185-193]()

### The Environment Replay System

The `replay` system in [src/Lean/Replay.lean]() allows re-verifying a set of constants by sending them back through the kernel. This is essential for verifying `.olean` files or transferring constants between environments safely.

```mermaid
graph LR
    subgraph "Replay Process"
        replay["replay (HashMap Name ConstantInfo)"]
        replayConstant["replayConstant"]
        addDecl["addDeclCore"]
    end
    
    replay --> replayConstant
    replayConstant --> addDecl
    addDecl --> Kernel["Kernel Type Checker"]
```

**Environment Replay Flow**

Sources: [src/Lean/Replay.lean:59-134]()

## Literal Value System

The literal value system provides support for recognizing and working with primitive literal types embedded in expressions. This is used by both the kernel (for primitive reductions) and MetaM operations (for optimizations and simprocs).

### Literal Recognition Functions

```mermaid
graph TD
    subgraph "Core Recognition (src/Lean/Meta/LitValues.lean)"
        getRawNatValue["getRawNatValue?"]
        getNatValue["getNatValue?"]
        getIntValue["getIntValue?"]
        getCharValue["getCharValue?"]
        getStringValue["getStringValue?"]
        getFloatValue["getFloatValue?"]
    end
    
    subgraph "Specialized Types"
        getFinValue["getFinValue?"]
        getBitVecValue["getBitVecValue?"]
        getUInt64Value["getUInt64Value?"]
    end
    
    Core --> Specialized
```

**Literal Value Recognition**

The system handles multiple representations for the same logical value, such as raw natural numbers versus `OfNat.ofNat` applications.

Sources: [src/Lean/Meta/LitValues.lean:24-52](), [src/Lean/Meta/LitValues.lean:85-113]()

## Expression Manipulation and Sharing

Lean uses extensive hash-consing and sharing to keep memory usage low for large expressions.

### Structural Operations

| Function | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `replace` | Traverses an expression and replaces subterms based on a function. | [src/kernel/replace_fn.cpp:83-85]() |
| `is_equal` | Checks for structural equality (ignoring binder names/info). | [src/kernel/expr_eq_fn.cpp:123-125]() |
| `sharecommon` | Maximizes sharing by deduplicating identical objects in memory. | [src/runtime/sharecommon.cpp:109-173]() |

Sources: [src/kernel/replace_fn.cpp:16-81](), [src/kernel/expr_eq_fn.cpp:23-121]()

---

# Page: Elaboration Pipeline

# Elaboration Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This page provides an overview of Lean 4's elaboration pipeline, which transforms user-written syntax (`Syntax`) into fully type-checked internal expressions (`Expr`). The elaboration pipeline is the central component of Lean's frontend, bridging the gap between what users write and what the kernel verifies.

This page covers:
- The structure and phases of the elaboration pipeline.
- The monad hierarchy used for elaboration (`TermElabM`, `CommandElabM`, `TacticM`).
- The relationship between elaboration contexts and incremental processing.
- The flow from syntax to typed expressions.

For detailed information about specific elaboration components, see:
- **Term Elaboration** ([Term Elaboration](#2.3.1)) — Details of `TermElabM` monad and how terms are elaborated, including implicit argument resolution and type inference.
- **Command and Declaration Elaboration** ([Command and Declaration Elaboration](#2.3.2)) — `CommandElabM` monad, scope management, and elaboration of top-level declarations like definitions and theorems.
- **Structure Instance Elaboration** ([Structure Instance Elaboration](#2.3.3)) — Elaboration of structure instances with field notation and inheritance.
- **Tactic Elaboration** ([Tactic Elaboration](#2.3.4)) — `TacticM` monad, goal management, and how tactics are elaborated within proof terms.

For the expression system that elaboration produces, see **Expression System and Kernel** ([Expression System and Kernel](#2.2)).

## Elaboration Pipeline Overview

```mermaid
graph TB
    subgraph Input["Input Layer"]
        Syntax["Syntax Trees<br/>(Parser Output)"]
    end
    
    subgraph Pipeline["Elaboration Pipeline"]
        MacroExpand["Macro Expansion<br/>Syntax → Syntax"]
        ElabPhase["Elaboration Phase"]
        
        subgraph ElabPhase
            CommandElab["Command Elaboration<br/>CommandElabM"]
            TermElab["Term Elaboration<br/>TermElabM"]
            TacticElab["Tactic Elaboration<br/>TacticM"]
        end
        
        TypeCheck["Type Checking<br/>& Inference<br/>MetaM"]
    end
    
    subgraph Output["Output Layer"]
        Expr["Typed Expressions<br/>(Expr)"]
        Env["Environment<br/>(Updated)"]
    end
    
    subgraph Support["Supporting Systems"]
        MetaM["MetaM Monad<br/>• inferType<br/>• whnf<br/>• isDefEq<br/>• synthInstance"]
        InfoTree["Info Trees<br/>(IDE Support)"]
        Snapshots["Snapshots<br/>(Incremental)"]
    end
    
    Syntax --> MacroExpand
    MacroExpand --> CommandElab
    CommandElab --> TermElab
    TermElab --> TacticElab
    
    CommandElab -.uses.-> MetaM
    TermElab -.uses.-> MetaM
    TacticElab -.uses.-> MetaM
    
    TermElab --> TypeCheck
    TacticElab --> TypeCheck
    TypeCheck -.is.-> MetaM
    
    TypeCheck --> Expr
    CommandElab --> Env
    
    ElabPhase -.produces.-> InfoTree
    ElabPhase -.creates.-> Snapshots
```

**Elaboration transforms syntax into typed expressions through a multi-layered pipeline.**

The elaboration pipeline processes Lean source code in distinct phases:

1.  **Macro Expansion**: Transforms syntax using user-defined macros (`Syntax` → `Syntax`).
2.  **Command Elaboration**: Processes top-level declarations and commands via `elabCommandTopLevel` [src/Lean/Elab/Frontend.lean:53-53]().
3.  **Term Elaboration**: Converts term syntax into typed expressions.
4.  **Tactic Elaboration**: Elaborates proof scripts into proof terms.
5.  **Type Checking**: Validates and infers types using the kernel.

All elaboration phases build on `MetaM`, which provides fundamental type-level operations.

**Sources:** [src/Lean/Elab/Term.lean:1-70](), [src/Lean/Elab/Command.lean:1-242](), [src/Lean/Elab/Frontend.lean:51-54]()

## The Monad Hierarchy

```mermaid
graph TB
    CoreM["CoreM<br/>(Lean.CoreM)<br/>• Environment<br/>• Options<br/>• Name generation"]
    MetaM["MetaM<br/>(Lean.MetaM)<br/>• Type inference<br/>• WHNF reduction<br/>• Definitional equality"]
    TermElabM["TermElabM<br/>(Lean.Elab.TermElabM)<br/>• Term elaboration<br/>• Expected types<br/>• Postponement"]
    CommandElabM["CommandElabM<br/>(Lean.Elab.Command.CommandElabM)<br/>• Scope management<br/>• Attribute handling"]
    TacticM["TacticM<br/>(Lean.Elab.Tactic.TacticM)<br/>• Goal management<br/>• Proof state"]
    
    CoreM --> MetaM
    MetaM --> TermElabM
    TermElabM --> TacticM
    
    MetaM -.also used by.-> CommandElabM
```

**The elaboration monad stack builds incrementally specialized capabilities.**

| Monad | Definition | Key Capabilities |
|-------|-----------|------------------|
| `CoreM` | `ReaderT Context $ StateRefT State $ EIO Exception` [src/Lean/CoreM.lean:244-252]() | Environment access, name generation (`DeclNameGenerator`), option management. |
| `MetaM` | Extends `CoreM` | Type inference, WHNF, definitional equality, type class resolution. |
| `TermElabM` | Extends `MetaM` [src/Lean/Elab/Term.lean:64-64]() | Term elaboration, expected type tracking, implicit synthesis, postponement. |
| `CommandElabM` | `ReaderT Context $ StateRefT State $ EIO Exception` [src/Lean/Elab/Command.lean:70-70]() | Top-level command processing, scope management, section handling. |
| `TacticM` | Extends `TermElabM` | Goal management, tactic state, proof construction. |

**Sources:** [src/Lean/CoreM.lean:171-252](), [src/Lean/Elab/Command.lean:27-71](), [src/Lean/Elab/Term.lean:64-70]()

## Declaration Elaboration Phases

```mermaid
graph LR
    subgraph Phase1["Phase 1: Header Elaboration"]
        ParseHeader["Parse Declaration<br/>Syntax"]
        ElabBinders["Elaborate Binders<br/>(Lean.Elab.Term.elabBinders)"]
        ElabType["Elaborate Type<br/>(Lean.Elab.Term.elabType)"]
    end
    
    subgraph Phase2["Phase 2: Body Elaboration"]
        ElabValue["Elaborate Body<br/>(elabTerm / evalTactic)"]
        InstMVars["Instantiate MVars<br/>(instantiateMVars)"]
    end
    
    subgraph Phase3["Phase 3: Kernel Check & Add"]
        KernelCheck["Kernel Type Check<br/>(addDeclCore)"]
        AddToEnv["Add to Environment<br/>(Lean.Environment)"]
        ApplyAttrs["Apply Attributes<br/>(applyAttributesAt)"]
    end
    
    ParseHeader --> ElabBinders
    ElabBinders --> ElabType
    ElabType --> ElabValue
    ElabValue --> InstMVars
    InstMVars --> KernelCheck
    KernelCheck --> AddToEnv
    AddToEnv --> ApplyAttrs
```

**Declaration elaboration proceeds through distinct phases to support mutual recursion and incremental compilation.**

### Phase 1: Header Elaboration
The header (name, parameters, type) is elaborated first. This allows later declarations in a mutual group to reference earlier ones.
- **Binder elaboration**: Processes parameters like `(x : α)` [src/Lean/Elab/App.lean:10-10]().
- **Metavariable synthesis**: Resolves type class instances and implicit arguments.
- **Mutual Definitions**: `DefViewElabHeader` stores the header data and snapshots for incremental processing [src/Lean/Elab/MutualDef.lean:55-70]().

### Phase 2: Body Elaboration
After headers are known, bodies are elaborated. This includes term elaboration for `def` bodies and tactic elaboration for `by` blocks.
- **Incremental Tactics**: `evalSepTactics` enables incremental reuse of tactic steps by creating a chain of promises [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-65]().

### Phase 3: Kernel Checking and Environment Update
- **Kernel Verification**: The `Environment` enforces a linear order via `addDeclCore` [src/Lean/Environment.lean:35-36]().
- **Async Environment**: Metaprogramming-level `Environment` allows branching for concurrent elaboration via `addConstAsync` [src/Lean/Environment.lean:37-49]().

**Sources:** [src/Lean/Elab/MutualDef.lean:55-152](), [src/Lean/Environment.lean:33-73](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-135]()

## Term Elaboration and Application

Term elaboration uses extensible elaborators. A critical part of this is handling function applications.

- **Named Arguments**: Handled by `findNamedArg?` and `eraseNamedArg` [src/Lean/Elab/App.lean:82-119]().
- **Deprecated Arguments**: The system checks for deprecated binder names and emits warnings with code actions [src/Lean/Elab/App.lean:92-115]().
- **ElabAppArgs**: The default application elaborator manages `outParam` support and coercion placeholders [src/Lean/Elab/App.lean:130-172]().

**Sources:** [src/Lean/Elab/App.lean:23-172](), [src/Lean/Elab/Term.lean:18-22]()

## Incremental Elaboration and Snapshots

Lean 4 minimizes work after edits by reusing previous state via a snapshot tree.

- **Incremental Attribute**: The `[incremental]` and `[builtin_incremental]` attributes mark elaborators that support incremental reuse [src/Lean/Elab/Term.lean:37-57]().
- **Snapshot Tree**: `SnapshotBundle` combines the promise for the new snapshot with the old snapshot task for comparison [src/Lean/Language/Lean.lean:101-108]().
- **Tactic Reuse**: `withNarrowedTacticReuse` and `withNarrowedArgTacticReuse` are used to focus reuse on specific syntax portions [src/Lean/Elab/Tactic/BuiltinTactic.lean:26-73](), [src/Lean/Language/Lean.lean:126-127]().
- **Command Incremental**: `IO.processCommandsIncrementally` drives the top-level loop that reuses `CommandParsedSnapshot` nodes [src/Lean/Elab/Frontend.lean:99-132]().

**Sources:** [src/Lean/Language/Lean.lean:21-127](), [src/Lean/Elab/Term.lean:30-62](), [src/Lean/Elab/Frontend.lean:88-132]()

## Command Elaboration State

The `Command.State` maintains the context for top-level processing:
- **Environment**: The current `Environment` [src/Lean/Elab/Command.lean:28-28]().
- **Scopes**: A stack of `Scope` objects for namespaces and options [src/Lean/Elab/Command.lean:30-30]().
- **Name Generation**: `auxDeclNGen` for auxiliary declaration names [src/Lean/Elab/Command.lean:35-35]().
- **Snapshot Tasks**: `snapshotTasks` for tracking asynchronous elaboration [src/Lean/Elab/Command.lean:38-38]().

**Sources:** [src/Lean/Elab/Command.lean:27-41](), [src/Lean/CoreM.lean:74-131]()

---

# Page: Term Elaboration

# Term Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/BuiltinTerm.lean](src/Lean/Elab/BuiltinTerm.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Deriving/Basic.lean](src/Lean/Elab/Deriving/Basic.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/RecommendedSpelling.lean](src/Lean/Elab/RecommendedSpelling.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Tactic/Doc.lean](src/Lean/Elab/Tactic/Doc.lean)
- [src/Lean/Elab/Tactic/ElabTerm.lean](src/Lean/Elab/Tactic/ElabTerm.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/Elab/Util.lean](src/Lean/Elab/Util.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/KeyedDeclsAttribute.lean](src/Lean/KeyedDeclsAttribute.lean)
- [src/Lean/Meta/AbstractNestedProofs.lean](src/Lean/Meta/AbstractNestedProofs.lean)
- [src/Lean/Meta/Closure.lean](src/Lean/Meta/Closure.lean)
- [src/Lean/Meta/Coe.lean](src/Lean/Meta/Coe.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/Meta/WrapInstance.lean](src/Lean/Meta/WrapInstance.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/Parser/Attr.lean](src/Lean/Parser/Attr.lean)
- [src/Lean/Parser/Level.lean](src/Lean/Parser/Level.lean)
- [src/Lean/Parser/Tactic.lean](src/Lean/Parser/Tactic.lean)
- [src/Lean/Parser/Tactic/Doc.lean](src/Lean/Parser/Tactic/Doc.lean)
- [src/Lean/Parser/Term/Doc.lean](src/Lean/Parser/Term/Doc.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [tests/elab/12897.lean](tests/elab/12897.lean)
- [tests/elab/13043.lean](tests/elab/13043.lean)
- [tests/elab/derivingDelta.lean](tests/elab/derivingDelta.lean)
- [tests/elab/deriving_diamond_defeq.lean](tests/elab/deriving_diamond_defeq.lean)
- [tests/elab/extraModUses.lean](tests/elab/extraModUses.lean)
- [tests/elab/inferInstanceAs.lean](tests/elab/inferInstanceAs.lean)
- [tests/elab/privateDeclExpose.lean](tests/elab/privateDeclExpose.lean)
- [tests/elab/structWithAlgTCSynth.lean.out.expected](tests/elab/structWithAlgTCSynth.lean.out.expected)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)

</details>



## Purpose and Scope

Term elaboration is the process of converting parsed syntax trees into fully typed expressions (`Expr`). This involves type inference, unification, implicit argument resolution, type class instance synthesis, and metavariable management. Term elaboration is the foundation of Lean's type checking and runs within the `TermElabM` monad.

For elaboration of top-level declarations (definitions, inductives, structures), see [Command and Declaration Elaboration](#2.3.2). For elaboration within tactic proofs, see [Tactic Elaboration](#2.3.4).

Sources: [src/Lean/Elab/App.lean:20-53](), [src/Lean/Elab/BuiltinTerm.lean:18-40]()

## The TermElabM Monad

```mermaid
graph TB
    TermElabM["TermElabM<br/>(Term Elaboration Monad)"]
    MetaM["MetaM<br/>(Type Inference & Unification)"]
    CoreM["CoreM<br/>(Environment Access)"]
    
    TermElabM -->|"extends"| MetaM
    MetaM -->|"extends"| CoreM
    
    Context["Term.Context<br/>• expectedType?<br/>• errToSorry<br/>• holesAsSyntheticOpaque"]
    State["Term.State<br/>• syntheticMVars<br/>• pendingMVars<br/>• mvarErrorInfos"]
    
    TermElabM -.->|"reads"| Context
    TermElabM -.->|"modifies"| State
    
    MVarCtx["MetavarContext<br/>• Metavariable declarations<br/>• Assignments<br/>• findUserName?"]
    LocalCtx["LocalContext<br/>• Local hypotheses<br/>• Free variables"]
    
    MetaM -.-> MVarCtx
    MetaM -.-> LocalCtx
```

**The TermElabM Monad Hierarchy**

The `TermElabM` monad is defined as a stack of reader and state monads extending `MetaM`. The key components are:

| Component | Purpose | Location |
|-------------|---------|----------------|
| `Term.Context` | Read-only configuration (expected type, error flags) | [src/Lean/Elab/Term/TermElabM.lean:46-54]() |
| `Term.State` | Mutable state (metavariables, level names, info trees) | [src/Lean/Elab/Term/TermElabM.lean:180-200]() |
| `SyntheticMVarDecl` | Data for placeholders pending elaboration steps | [src/Lean/Elab/Term/TermElabM.lean:107-110]() |
| `MVarErrorInfo` | Context for reporting errors on unassigned metavariables | [src/Lean/Elab/Term/TermElabM.lean:135-139]() |

The monad provides:
- **Expected type propagation**: Terms are elaborated with an optional expected type to guide inference.
- **Metavariable management**: Tracking and synthesis of implicit arguments and type class instances via `syntheticMVars`.
- **Postponement**: Deferring elaboration of terms when type information is insufficient using `SyntheticMVarKind.postponed`.
- **Error recovery**: Converting errors to synthetic `sorry` expressions when `errToSorry` is enabled.

Sources: [src/Lean/Elab/Term/TermElabM.lean:46-200](), [src/Lean/Elab/App.lean:54-63]()

## Core Term Elaboration Process

```mermaid
graph TB
    Syntax["Syntax Tree<br/>(Parsed Term)"]
    elabTerm["elabTerm<br/>(Main Entry Point)"]
    
    Syntax --> elabTerm
    
    elabTerm --> Dispatch{{"Syntax Kind?"}}
    
    Dispatch -->|"application"| ElabApp["elabAppArgs<br/>(Application Elaboration)"]
    Dispatch -->|"identifier"| ElabIdent["elabIdent<br/>(Name Resolution)"]
    Dispatch -->|"structInst"| ElabStruct["elabStructInst<br/>(Structure Instance)"]
    Dispatch -->|"hole"| ElabHole["elabHole<br/>(Create Metavariable)"]
    Dispatch -->|"syntheticHole"| ElabSynthHole["elabSyntheticHole<br/>(?name)"]
    
    ElabApp --> TypeInfer["inferType<br/>(Compute Type)"]
    
    TypeInfer --> Unify["isDefEq<br/>(Unification)"]
    
    Unify --> CheckType{{"Type Matches<br/>Expected?"}}
    
    CheckType -->|"yes"| Result["Expr<br/>(Typed Expression)"]
    CheckType -->|"no"| Coercion["ensureHasType<br/>(Attempt Coercion)"]
    
    Coercion -->|"success"| Result
    Coercion -->|"failure"| Error["throwTypeMismatchError"]
    
    ElabHole --> MVar["mkFreshExprMVar<br/>(Create Metavariable)"]
    MVar --> Register["registerMVarErrorHoleInfo"]
```

**The elabTerm Function**

The central function is `elabTerm` which dispatches to specific elaborators based on the syntax kind. Elaborators are registered using the `@[builtin_term_elab kind]` attribute.

The elaboration process:
1. **Dispatch**: Based on the syntax kind, select an appropriate elaborator (e.g., `elabProp` for `Prop`).
2. **Elaborate subterms**: Recursively elaborate components with propagated expected types.
3. **Type inference**: Compute the type of the elaborated expression using `inferType`.
4. **Unification**: Check that the inferred type matches the expected type using `isDefEq` within `ensureHasType`.
5. **Coercion**: If types don't match, attempt to insert a coercion function.
6. **Result**: Return the fully elaborated and type-checked expression.

Sources: [src/Lean/Elab/BuiltinTerm.lean:21-70](), [src/Lean/Elab/App.lean:54-73]()

## Application Elaboration

Application elaboration is handled by the `ElabAppArgs` namespace. It manages the complexity of function applications with explicit, implicit, and named arguments.

**Application Elaboration Context and State**

The `ElabAppArgs.Context` and `State` track the progress of applying arguments to a function:

| Field | Purpose |
|-------|---------|
| `f : Expr` | The function being applied (grows as arguments are processed). |
| `fType : Expr` | The current type of `f` (updated via `forallTelescopeReducing`). |
| `explicit : Bool` | Whether the `@` modifier was used. |
| `namedArgs : List NamedArg` | Arguments provided by name (e.g., `(x := 1)`). |
| `instMVars : Array MVarId` | Collected type class instance metavariables to be synthesized later. |

**Key Features**

1. **Implicit Arguments**: When a function binder is implicit (`{}` or `[]`), the elaborator automatically creates a metavariable via `mkFreshExprMVar` and registers it for synthesis.
2. **Named Arguments**: When `(binderName := val)` is used, the elaborator searches for the corresponding binder. If the name is a deprecated alias, it emits a warning using `findDeprecatedBinderName?`.
3. **OutParam Support**: If the result type is an `outParam` of a local instance, `synthesizeSyntheticMVarsUsingDefault` is triggered to resolve dependencies early.
4. **Argument Type Verification**: `ensureArgType` ensures that the elaborated argument matches the expected binder type, catching exceptions and optionally converting them to `sorry`.

Sources: [src/Lean/Elab/App.lean:75-172](), [src/Lean/Elab/App.lean:92-115]()

## Metavariable Management and Synthesis

Lean uses synthetic metavariables as placeholders for pending elaboration steps.

```mermaid
graph TB
    subgraph "SyntheticMVarKind"
        TypeClass["typeClass<br/>(TC Resolution)"]
        Coe["coe<br/>(Coercion)"]
        Tactic["tactic<br/>(by ...)"]
        Postponed["postponed<br/>(Deferred Elab)"]
    end

    subgraph "Synthesis Loop"
        Synth["synthesizeAppInstMVars"]
        SynthCore["synthesizeInstMVarCore"]
        Register["registerSyntheticMVarWithCurrRef"]
        
        Synth --> SynthCore
        SynthCore -->|"failure"| Register
    end
```

**Synthesis Procedures**

1. **Type Class Resolution**: `synthesizeAppInstMVars` attempts to solve instance metavariables. If resolution fails, they are registered as synthetic metavariables to be retried later.
2. **Postponement**: If elaboration cannot proceed due to missing type information, the term is wrapped in a `postponed` synthetic metavariable, saving the `SavedContext` (options, open declarations, etc.).
3. **Tactic Execution**: Metavariables arising from `by ...` blocks are handled by `SyntheticMVarKind.tactic`, which stores the `tacticCode` and context.

Sources: [src/Lean/Elab/Term/TermElabM.lean:65-92](), [src/Lean/Elab/App.lean:75-80]()

## Structure and Inductive Elaboration Integration

Term elaboration is tightly integrated with the elaboration of structures and inductives.

**Structure Instances**
Structure instances (`{ x := 1 }`) are elaborated by `Lean.Elab.Term.StructInst`. This process involves:
- **Expansion**: Macros like `expandStructInstFields` desugar field abbreviations and equations.
- **Source Resolution**: `getStructSources` processes the `with` clause to identify base structures for field inheritance.
- **Default Values**: The elaborator handles default values for missing fields, which may involve complex dependencies between fields.

**Inductive Types**
Elaboration of inductive types uses the `InductiveView` to track constructors (`CtorView`) and computed fields.
- **Constructor Reordering**: `reorderCtorArgs` moves implicit arguments to the front to improve the effectiveness of index-to-parameter promotion.
- **Universe Checking**: The framework ensures that the resulting universe level is valid, potentially reporting errors if a type can only eliminate into `Prop`.

Sources: [src/Lean/Elab/StructInst.lean:70-132](), [src/Lean/Elab/MutualInductive.lean:89-120](), [src/Lean/Elab/Inductive.lean:154-170]()

## Tactic Term Elaboration

Tactics often need to elaborate terms within the current goal's context.

1. **runTermElab**: The primary wrapper for running `TermElabM` within `TacticM`. It ensures that synthetic metavariables are synthesized after the elaboration block.
2. **elabTermEnsuringType**: Elaborates a term and then uses `isDefEq` to verify it matches the goal's target type, specifically allowing `withAssignableSyntheticOpaque` to permit assigning goals.
3. **Metavariable Collection**: `collectFreshMVars` tracks new metavariables created during elaboration, which are then typically converted into new subgoals for the tactic.

Sources: [src/Lean/Elab/Tactic/ElabTerm.lean:29-60](), [src/Lean/Elab/Tactic/ElabTerm.lean:119-132]()

---

# Page: Command and Declaration Elaboration

# Command and Declaration Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Notation.lean](src/Init/Notation.lean)
- [src/Init/NotationExtra.lean](src/Init/NotationExtra.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/AuxRecursor.lean](src/Lean/AuxRecursor.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Data/Array.lean](src/Lean/Data/Array.lean)
- [src/Lean/Elab/Binders.lean](src/Lean/Elab/Binders.lean)
- [src/Lean/Elab/BuiltinCommand.lean](src/Lean/Elab/BuiltinCommand.lean)
- [src/Lean/Elab/BuiltinNotation.lean](src/Lean/Elab/BuiltinNotation.lean)
- [src/Lean/Elab/Calc.lean](src/Lean/Elab/Calc.lean)
- [src/Lean/Elab/CheckTactic.lean](src/Lean/Elab/CheckTactic.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Deriving/BEq.lean](src/Lean/Elab/Deriving/BEq.lean)
- [src/Lean/Elab/Deriving/DecEq.lean](src/Lean/Elab/Deriving/DecEq.lean)
- [src/Lean/Elab/Deriving/Hashable.lean](src/Lean/Elab/Deriving/Hashable.lean)
- [src/Lean/Elab/Deriving/Inhabited.lean](src/Lean/Elab/Deriving/Inhabited.lean)
- [src/Lean/Elab/Deriving/Nonempty.lean](src/Lean/Elab/Deriving/Nonempty.lean)
- [src/Lean/Elab/Deriving/Ord.lean](src/Lean/Elab/Deriving/Ord.lean)
- [src/Lean/Elab/Deriving/Repr.lean](src/Lean/Elab/Deriving/Repr.lean)
- [src/Lean/Elab/Deriving/Util.lean](src/Lean/Elab/Deriving/Util.lean)
- [src/Lean/Elab/Do.lean](src/Lean/Elab/Do.lean)
- [src/Lean/Elab/ErrorExplanation.lean](src/Lean/Elab/ErrorExplanation.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/GuardMsgs.lean](src/Lean/Elab/GuardMsgs.lean)
- [src/Lean/Elab/MatchAltView.lean](src/Lean/Elab/MatchAltView.lean)
- [src/Lean/Elab/MatchExpr.lean](src/Lean/Elab/MatchExpr.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/PatternVar.lean](src/Lean/Elab/PatternVar.lean)
- [src/Lean/Elab/PreDefinition/Basic.lean](src/Lean/Elab/PreDefinition/Basic.lean)
- [src/Lean/Elab/PreDefinition/Main.lean](src/Lean/Elab/PreDefinition/Main.lean)
- [src/Lean/Elab/PreDefinition/Mutual.lean](src/Lean/Elab/PreDefinition/Mutual.lean)
- [src/Lean/Elab/PreDefinition/PartialFixpoint/Induction.lean](src/Lean/Elab/PreDefinition/PartialFixpoint/Induction.lean)
- [src/Lean/Elab/PreDefinition/PartialFixpoint/Main.lean](src/Lean/Elab/PreDefinition/PartialFixpoint/Main.lean)
- [src/Lean/Elab/PreDefinition/Structural/BRecOn.lean](src/Lean/Elab/PreDefinition/Structural/BRecOn.lean)
- [src/Lean/Elab/PreDefinition/Structural/Basic.lean](src/Lean/Elab/PreDefinition/Structural/Basic.lean)
- [src/Lean/Elab/PreDefinition/Structural/FindRecArg.lean](src/Lean/Elab/PreDefinition/Structural/FindRecArg.lean)
- [src/Lean/Elab/PreDefinition/Structural/IndGroupInfo.lean](src/Lean/Elab/PreDefinition/Structural/IndGroupInfo.lean)
- [src/Lean/Elab/PreDefinition/Structural/IndPred.lean](src/Lean/Elab/PreDefinition/Structural/IndPred.lean)
- [src/Lean/Elab/PreDefinition/Structural/Main.lean](src/Lean/Elab/PreDefinition/Structural/Main.lean)
- [src/Lean/Elab/PreDefinition/Structural/RecArgInfo.lean](src/Lean/Elab/PreDefinition/Structural/RecArgInfo.lean)
- [src/Lean/Elab/PreDefinition/TerminationHint.lean](src/Lean/Elab/PreDefinition/TerminationHint.lean)
- [src/Lean/Elab/PreDefinition/WF/Fix.lean](src/Lean/Elab/PreDefinition/WF/Fix.lean)
- [src/Lean/Elab/PreDefinition/WF/GuessLex.lean](src/Lean/Elab/PreDefinition/WF/GuessLex.lean)
- [src/Lean/Elab/PreDefinition/WF/Main.lean](src/Lean/Elab/PreDefinition/WF/Main.lean)
- [src/Lean/Elab/PreDefinition/WF/Rel.lean](src/Lean/Elab/PreDefinition/WF/Rel.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Calc.lean](src/Lean/Elab/Tactic/Calc.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Constructions/BRecOn.lean](src/Lean/Meta/Constructions/BRecOn.lean)
- [src/Lean/Meta/Constructions/CasesOnSameCtor.lean](src/Lean/Meta/Constructions/CasesOnSameCtor.lean)
- [src/Lean/Meta/Match/MatcherApp/Basic.lean](src/Lean/Meta/Match/MatcherApp/Basic.lean)
- [src/Lean/Meta/Order.lean](src/Lean/Meta/Order.lean)
- [src/Lean/Meta/PProdN.lean](src/Lean/Meta/PProdN.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Parser/Command.lean](src/Lean/Parser/Command.lean)
- [src/Lean/Parser/Term.lean](src/Lean/Parser/Term.lean)
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean](src/Lean/PrettyPrinter/Delaborator/Basic.lean)
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean](src/Lean/PrettyPrinter/Delaborator/Builtins.lean)
- [src/Lean/PrettyPrinter/Delaborator/Options.lean](src/Lean/PrettyPrinter/Delaborator/Options.lean)
- [src/Lean/Server/CodeActions.lean](src/Lean/Server/CodeActions.lean)
- [src/Lean/Server/CodeActions/Attr.lean](src/Lean/Server/CodeActions/Attr.lean)
- [src/Lean/Server/CodeActions/Provider.lean](src/Lean/Server/CodeActions/Provider.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/9463.lean](tests/elab/9463.lean)
- [tests/elab/derivingInhabited.lean](tests/elab/derivingInhabited.lean)
- [tests/elab/partial_fixpoint_f91b.lean](tests/elab/partial_fixpoint_f91b.lean)
- [tests/elab/wfirred.lean](tests/elab/wfirred.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This page describes how Lean elaborates top-level commands and declarations, including definitions (`def`, `theorem`, `abbrev`, `opaque`), inductive types (`inductive`, `coinductive`), and structures (`structure`, `class`). It covers the infrastructure that dispatches command syntax to specialized elaborators, the two-phase elaboration process (headers then bodies), handling of mutual definitions, and the modifier/attribute system.

For elaboration of terms and expressions within declarations, see [Term Elaboration](#2.3.1). For elaboration of proof scripts and tactic blocks, see [Structure Instance Elaboration](#2.3.3). For parsing of command syntax, see [Parser and Syntax](#2.1).

## Command Elaboration Infrastructure

Commands are the top-level constructs in Lean source files. The command elaboration system uses an extensible attribute-based dispatch mechanism to route parsed command syntax to appropriate handlers.

### Command Elaborator Registration

Command elaborators are registered using the `@[builtin_command_elab]` or `@[command_elab]` attributes. Each elaborator is a function of type `CommandElab`, which is defined as `Syntax → CommandElabM Unit` [src/Lean/Elab/Command.lean:70-71]().

```mermaid
graph TD
    Syntax["Command Syntax"] --> Dispatch["elabCommand dispatcher"]
    Dispatch --> Lookup["Look up elaborator by syntax kind"]
    Lookup --> Builtin["@[builtin_command_elab]<br/>registered elaborators"]
    Lookup --> User["@[command_elab]<br/>registered elaborators"]
    Builtin --> Execute["Execute CommandElab function"]
    User --> Execute
    Execute --> Result["Updated CommandState"]
    
    Declaration["declaration syntax<br/>(def, theorem, etc)"] -.registered for.-> DeclElab["elabDeclaration"]
    Namespace["namespace syntax"] -.registered for.-> NSElab["elabNamespace"]
    Section["section syntax"] -.registered for.-> SecElab["elabSection"]
```

**Diagram: Command Elaboration Dispatch**

Sources: [src/Lean/Elab/Command.lean:150-185](), [src/Lean/Elab/Command.lean:70-71]()

### The CommandElab Type and CommandElabM Monad

The `CommandElabM` monad is defined as `ReaderT Context $ StateRefT State $ EIO Exception` [src/Lean/Elab/Command.lean:70-70](). It provides access to the command state, including:
- The current environment (`env`) [src/Lean/Elab/Command.lean:28-28]()
- The scope stack (`scopes`) [src/Lean/Elab/Command.lean:30-30]()
- Message logging (`messages`) [src/Lean/Elab/Command.lean:29-29]()
- Name generation (`ngen` and `auxDeclNGen`) [src/Lean/Elab/Command.lean:34-35]()

The `State` also tracks `snapshotTasks` for incremental elaboration [src/Lean/Elab/Command.lean:38-38](). The `Context` includes a `snap?` field for incremental reuse, which typically holds a `HeadersParsedSnapshot` for mutual definitions [src/Lean/Elab/Command.lean:52-61]().

Sources: [src/Lean/Elab/Command.lean:27-71]()

### Namespace and Section Management

The `namespace` and `section` commands create scopes that affect name resolution and declaration processing. The `State` initializes with a default scope [src/Lean/Elab/Command.lean:30-30]().

```mermaid
graph TB
    subgraph "Scope Stack"
        Top["Top Scope<br/>(always present)"]
        NS1["namespace Foo<br/>currNamespace: Foo<br/>isNewNamespace: true"]
        Sec1["section<br/>currNamespace: Foo<br/>vars: {α : Type}"]
        NS2["namespace Bar<br/>currNamespace: Foo.Bar<br/>isNewNamespace: true"]
    end
    
    Top --> NS1
    NS1 --> Sec1
    Sec1 --> NS2
    
    Decl["def baz := ..."] --> Resolve["Resolve to Foo.Bar.baz"]
    Var["Use variable α"] --> Context["α available from section"]
```

**Diagram: Namespace and Section Scope Stack**

When a `namespace` is opened, it becomes the new `currNamespace`. The `auxDeclNGen` in the `State` is initialized with a module-specific prefix based on the environment [src/Lean/Elab/Command.lean:147-147]().

Sources: [src/Lean/Elab/Command.lean:27-40](), [src/Lean/Elab/Command.lean:141-148]()

## Declaration Processing Pipeline

The `declaration` command syntax encompasses all declaration types. The system routes these to specific elaborators based on the `declKind`.

### Declaration Syntax to Elaborator Routing

```mermaid
graph TB
    DeclStx["declaration syntax<br/>[modifiers] [declKind] ..."]
    
    DeclStx --> CheckKind{"Check declaration kind"}
    
    CheckKind -->|"def/theorem/abbrev<br/>opaque/example<br/>instance"| DefLike["isDefLike → true"]
    CheckKind -->|"inductive/coinductive"| IndLike["Inductive types"]
    CheckKind -->|"structure/class"| StructLike["Structure types"]
    
    DefLike --> MutualDef["elabMutualDef<br/>(src/Lean/Elab/MutualDef.lean)"]
    IndLike --> ElabInd["elabInductive"]
    StructLike --> ElabStruct["elabStructure"]
```

**Diagram: Declaration Kind Dispatch**

Sources: [src/Lean/Parser/Command.lean:100-121](), [src/Lean/Elab/MutualDef.lean:12-14]()

### Declaration Modifiers

Declaration modifiers are processed before the main elaboration. The `Modifiers` structure is used to validate consistency in mutual blocks [src/Lean/Elab/MutualDef.lean:75-82]().

| Modifier | Check (Mutual) | Logic |
|----------|-------|--------|
| `unsafe` | `isUnsafe` | Cannot mix safe and unsafe [src/Lean/Elab/MutualDef.lean:76-77]() |
| `noncomputable` | `isNoncomputable` | Cannot mix computable and non-computable [src/Lean/Elab/MutualDef.lean:78-79]() |
| `partial` | `isPartial` | Cannot mix partial and non-partial [src/Lean/Elab/MutualDef.lean:80-81]() |
| `theorem` | `kind.isTheorem` | Cannot mix theorems and definitions [src/Lean/Elab/MutualDef.lean:87-88]() |

The system also enforces that `unsafe` theorems are disallowed, as are `partial` or `meta` theorems [src/Lean/Elab/MutualDef.lean:90-95]().

Sources: [src/Lean/Elab/MutualDef.lean:75-114](), [src/Lean/Parser/Command.lean:68-99]()

## Mutual Definitions

Lean supports mutually recursive definitions using a two-phase elaboration process: headers (types) are elaborated first, followed by bodies (values).

### Two-Phase Elaboration: Headers then Bodies

```mermaid
graph TD
    subgraph "Phase 1: Header Elaboration"
        Input["Array of DefView"] --> ElabHeaders["elabHeaders"]
        ElabHeaders --> H1["Elaborate type of def₁"]
        ElabHeaders --> H2["Elaborate type of def₂"]
        
        H1 --> Synth1["synthesizeSyntheticMVars"]
        H2 --> Synth1
        
        Synth1 --> Headers["Array DefViewElabHeader<br/>(types are now known)"]
    end
    
    subgraph "Phase 2: Body Elaboration"
        Headers --> AddFVars["withFunLocalDecls<br/>Add fvars for all functions"]
        AddFVars --> ElabBodies["elabFunValues"]
        ElabBodies --> B1["Elaborate body of def₁"]
        ElabBodies --> B2["Elaborate body of def₂"]
    end
    
    B1 --> PreDefs["Array PreDefinition"]
    B2 --> PreDefs
```

**Diagram: Two-Phase Mutual Definition Elaboration**

The `DefViewElabHeader` structure stores elaborated information and snapshots for incremental processing:
- `tacSnap?`: Snapshot for incremental processing of top-level tactic blocks [src/Lean/Elab/MutualDef.lean:62-62]().
- `bodySnap?`: Snapshot for incremental processing of the definition body [src/Lean/Elab/MutualDef.lean:69-69]().

Sources: [src/Lean/Elab/MutualDef.lean:55-70](), [src/Lean/Elab/MutualDef.lean:89-114]()

### Section Variables and Definitional Equality

During elaboration, the system handles section variables. For theorems, the system ensures that parameter types and holes in the header are resolved before the proof is processed [src/Lean/Elab/MutualDef.lean:173-175]().

Sources: [src/Lean/Elab/MutualDef.lean:169-175]()

### Incremental Elaboration with Snapshots

The elaborator uses `SnapshotBundle` to track if reuse is possible. If a bundle's `old?` is set, the state up to that point is unchanged, allowing the system to skip re-elaboration [src/Lean/Elab/MutualDef.lean:59-61]().

Elaborators can be marked as supporting incrementality using the `[incremental]` or `[builtin_incremental]` attributes [src/Lean/Elab/Term.lean:37-52](). The function `isIncrementalElab` checks for these annotations [src/Lean/Elab/Term.lean:60-62]().

Sources: [src/Lean/Elab/MutualDef.lean:55-70](), [src/Lean/Elab/Term.lean:30-62]()

## Attributes and Environment Management

Attributes are registered globally and can be applied during elaboration.

### Special Attributes for Definitions

| Attribute | Effect | Implementation |
|-----------|--------|----------------|
| `@[expose]` | Makes bodies available to importing modules [src/Lean/Elab/MutualDef.lean:21-26]() | Registered in `MutualDef.lean` [src/Lean/Elab/MutualDef.lean:28-35]() |
| `@[no_expose]` | Negates a previous `@[expose]` [src/Lean/Elab/MutualDef.lean:37-43]() | Registered in `MutualDef.lean` [src/Lean/Elab/MutualDef.lean:45-52]() |

The `Environment` itself supports branching via `addConstAsync`, allowing multiple declarations to be elaborated concurrently [src/Lean/Environment.lean:33-48]().

Sources: [src/Lean/Elab/MutualDef.lean:21-52](), [src/Lean/Environment.lean:33-73]()

## Error Handling and Recovery

The declaration elaborator includes specialized error reporting for common failure modes.

### Failed Type Inference Errors

When Lean fails to infer the type of a definition or theorem, it registers a custom error associated with the metavariable:

- **Error Name**: `lean.inferDefTypeFailed` [src/Lean/Elab/MutualDef.lean:121-121]().
- **Logic**: The function `registerFailedToInferDefTypeInfo` tags the error with the declaration name (or keyword for anonymous examples) and the specific error name [src/Lean/Elab/MutualDef.lean:123-137]().

If multiple constants are declared in a single `opaque` declaration (e.g., `opaque a b c : Nat`), the system provides a specific note explaining that this is interpreted as parameters [src/Lean/Elab/MutualDef.lean:170-172]().

Sources: [src/Lean/Elab/MutualDef.lean:115-175]()

---

# Page: Structure Instance Elaboration

# Structure Instance Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/Meta/Constructions/CasesOn.lean](src/Lean/Meta/Constructions/CasesOn.lean)
- [src/Lean/Meta/Constructions/NoConfusion.lean](src/Lean/Meta/Constructions/NoConfusion.lean)
- [src/Lean/Meta/Injective.lean](src/Lean/Meta/Injective.lean)
- [src/Lean/Meta/SizeOf.lean](src/Lean/Meta/SizeOf.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [tests/elab/issue13373.lean](tests/elab/issue13373.lean)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)

</details>



## Purpose and Scope

This page documents the specialized elaboration for structure instance notation such as `{ x := 2, y := true }`, `{ s with cache := c' }`, and `{ s with values[2] := v }`. Structure instance notation is the preferred way to construct structure values in Lean, as it automatically handles implementation details including parent structure fields, field inheritance, default values, and field ordering.

Structure instance elaboration is invoked as part of the general [Term Elaboration](#2.3.1) pipeline through the `@[builtin_term_elab structInst]` elaborator registered in [src/Lean/Elab/StructInst.lean:1127](). The elaboration process requires interaction with several subsystems:

- **Type Inference** (see [Type Inference and WHNF](#3.2)): Used to determine the structure type from expected type or field types.
- **Type Class Resolution** (see [Type Class Resolution](#3.4)): Synthesizes instance implicit parameters in structure constructors.
- **Definitional Equality** (see [Definitional Equality](#3.3)): Checks if field values match default values for omission.

Sources: [src/Lean/Elab/StructInst.lean:15-29](), [src/Lean/Elab/StructInst.lean:1127]()

## Structure Instance Syntax

Structure instances support several syntactic forms. The `where` syntax in structure definitions and `let rec` blocks also macros expand into structure instance notation.

| Syntax Form | Example | Description |
|------------|---------|-------------|
| Basic field assignment | `{ x := 2, y := 3 }` | Assigns values to fields. |
| With-clause | `{ s with cache := c' }` | Copies fields from source `s`, overriding some. |
| Multiple sources | `{ s₁, s₂ with x := v }` | Merges fields from multiple sources. |
| Nested field paths | `{ x.y.z := v }` | Assigns to nested subobject fields. |
| Array indexing | `{ arr[3] := v }` | Modifies array element (becomes `modifyOp`). |
| Ellipsis | `{ s with x := v .. }` | Allows missing fields (ellipsis mode). |
| Type ascription | `{ x := v : T }` | Specifies expected structure type. |
| Field abbreviation | `{ x }` | Expands to `{ x := x }`. |
| Binders and types | `{ f n : Nat := n + 1 }` | Expands to `{ f := fun n => (n + 1 : Nat) }`. |

Sources: [src/Lean/Elab/StructInst.lean:37-64](), [src/Lean/Elab/StructInst.lean:108-115](), [src/Lean/Elab/StructInst.lean:119-122]()

## Elaboration Pipeline Overview

```mermaid
graph TB
    Input["Structure Instance Syntax<br/>`{ s with x := v }`"]
    Macro["Macro Expansion<br/>expandStructInstExpectedType<br/>expandStructInstFields"]
    Parse["Parse Structure View<br/>mkStructView<br/>getStructSources"]
    ModCheck["Check Modify Op<br/>isModifyOp?"]
    ModElab["Elaborate Modify Op<br/>elabModifyOp"]
    Header["Create Constructor Header<br/>mkCtorHeader"]
    Normalize["Normalize Fields<br/>normalizeField"]
    Expand["Expand Fields<br/>expandFields"]
    AddSrc["Add Source Fields<br/>addSourceFields"]
    ElabLoop["Elaborate Fields Loop<br/>loop in StructInstM"]
    Default["Process Default Values<br/>propagateExpectedType"]
    Synth["Synthesize Instances<br/>synthesizeAppInstMVars"]
    Output["Elaborated Expression<br/>mkAppN ctorFn fields"]
    
    Input --> Macro
    Macro --> Parse
    Parse --> ModCheck
    ModCheck -->|"is modify op"| ModElab
    ModCheck -->|"not modify op"| Header
    ModElab --> Output
    Header --> Normalize
    Normalize --> Expand
    Expand --> AddSrc
    AddSrc --> ElabLoop
    ElabLoop --> Default
    Default --> Synth
    Synth --> Output
```

**Elaboration Pipeline for Structure Instances**

The elaboration proceeds in phases:

1. **Macro Expansion**: Transform type ascriptions (`expandStructInstExpectedType`) and expand field syntax like abbreviations or equations (`expandStructInstFields`) [src/Lean/Elab/StructInst.lean:70-132]().
2. **View Creation**: Parse sources and fields into structured views [src/Lean/Elab/StructInst.lean:311-383]().
3. **Modify Op Check**: Detect array indexing operations which are handled as a special case [src/Lean/Elab/StructInst.lean:185-256]().
4. **Constructor Setup**: Determine structure type and flat constructor [src/Lean/Elab/StructInst.lean:385-429]().
5. **Field Normalization**: Convert field indices to names and handle parent projections [src/Lean/Elab/StructInst.lean:432-474]().
6. **Field Expansion**: Process nested fields and duplicate detection [src/Lean/Elab/StructInst.lean:503-546]().
7. **Source Integration**: Add fields from `with` sources [src/Lean/Elab/StructInst.lean:548-573]().
8. **Field Elaboration**: Elaborate each field in `StructInstM` monad [src/Lean/Elab/StructInst.lean:698-915]().
9. **Default Value Processing**: Fill in omitted fields with defaults [src/Lean/Elab/StructInst.lean:917-1024]().
10. **Instance Synthesis**: Synthesize instance implicit parameters using `synthesizeAppInstMVars` [src/Lean/Elab/App.lean:75-80]().

Sources: [src/Lean/Elab/StructInst.lean:70-132](), [src/Lean/Elab/StructInst.lean:1081-1127](), [src/Lean/Elab/App.lean:75-80]()

## Key Data Structures

```mermaid
graph TB
    subgraph "Input Views"
        ESV["ExplicitSourceView<br/>stx: Syntax<br/>fvar: Expr<br/>structName: Name"]
        SV["SourcesView<br/>explicit: Array ExplicitSourceView<br/>implicit: Option Syntax"]
        FV["FieldView<br/>ref: Syntax<br/>lhs: List FieldLHS<br/>val: Term"]
        SIV["StructInstView<br/>ref: Syntax<br/>fields: Array FieldView<br/>sources: SourcesView"]
    end
    
    subgraph "Field LHS Components"
        FLHS["FieldLHS"]
        FN["fieldName<br/>ref + name"]
        PFN["parentFieldName<br/>ref + structName + name"]
        FI["fieldIndex<br/>ref + idx"]
        MO["modifyOp<br/>ref + index"]
    end
    
    subgraph "Expanded Fields"
        EFV["ExpandedFieldVal"]
        T["term stx"]
        P["proj fvarId + stx + parentStructName"]
        S["source fvar"]
        N["nested fieldViews + sources"]
        
        EF["ExpandedField<br/>ref: Syntax<br/>name: Name<br/>val: ExpandedFieldVal"]
        
        EFS["ExpandedFields<br/>(NameMap ExpandedField)"]
    end
    
    subgraph "Elaboration Context & State"
        SIC["StructInstContext<br/>view: StructInstView<br/>ellipsis: Bool<br/>structName: Name<br/>structType: Expr<br/>levels: List Level<br/>params: Array Expr<br/>val: Expr (flat ctor)<br/>fieldViews: ExpandedFields"]
        
        SIS["StructInstState<br/>type: Expr<br/>structNameSet: NameSet<br/>fieldMap: NameMap Expr<br/>fields: Array Expr<br/>instMVars: Array MVarId<br/>liftedFVars: Array Expr"]
    end
    
    SIV --> ESV
    SIV --> SV
    SIV --> FV
    FV --> FLHS
    FLHS --> FN
    FLHS --> PFN
    FLHS --> FI
    FLHS --> MO
    
    EF --> EFV
    EFV --> T
    EFV --> P
    EFV --> S
    EFV --> N
    
    SIC --> SIV
    SIC --> EFS
    EFS --> EF
```

**Data Structure Hierarchy for Structure Instance Elaboration**

- **`StructInstView`**: The initial parsed representation, containing raw syntax for fields and sources [src/Lean/Elab/StructInst.lean:287-292]().
- **`ExpandedFields`**: A `NameMap` of `ExpandedField`, created after normalizing field LHS components and detecting nested fields [src/Lean/Elab/StructInst.lean:485-485]().
- **`ExpandedFieldVal`**: Represents the source of a field value, which can be a raw term, a projection from a parent, an explicit source, or nested field views [src/Lean/Elab/StructInst.lean:476-483]().
- **`StructInstContext`**: Provides read-only context including the structure name, constructor, and expanded fields [src/Lean/Elab/StructInst.lean:575-585]().
- **`StructInstState`**: Tracks mutable state including elaborated fields, instance metavariables, and fields with default values [src/Lean/Elab/StructInst.lean:587-603]().

Sources: [src/Lean/Elab/StructInst.lean:287-309](), [src/Lean/Elab/StructInst.lean:476-608]()

## Field Processing

### Field LHS Normalization

Field left-hand sides (LHS) undergo normalization to handle various syntactic forms:

1. **Numeric indices**: Converted to field names using the structure's field list.
2. **Non-atomic names**: Split into multiple field name components (e.g., `A.B.x` → `[A, B, x]`).
3. **Parent projections**: Consumed if they match a parent projection field, continuing normalization with the parent structure type.

The `normalizeField` function transforms these components into a standardized list for the elaborator [src/Lean/Elab/StructInst.lean:432-474]().

Sources: [src/Lean/Elab/StructInst.lean:432-474]()

### Field Expansion

Field expansion processes the normalized fields to handle nested structures and detect conflicts. The `expandFields` function handles three key scenarios:

1. **Simple fields**: Direct field assignments like `{ x := 5 }`.
2. **Nested fields**: Multi-component paths like `{ x.y := 5 }` where `x` is a parent structure field.
3. **Parent fields**: When assigning to an entire parent like `{ toParent := p }`.

For parent fields, all fields of the parent structure are expanded as `ExpandedFieldVal.proj` entries, using a shared `FVarId` to ensure the parent is elaborated only once [src/Lean/Elab/StructInst.lean:503-546]().

Sources: [src/Lean/Elab/StructInst.lean:503-546]()

## Source Handling

Sources provide fields via the `with` clause. The `addSourceFields` function integrates fields from explicit sources:

1. **Rule**: A missing field comes from the **first** source that can provide it.
2. **Existing fields**: If a field is already assigned, sources are skipped for that field.
3. **Nested fields**: Sources are appended to existing nested field entries for recursive structure instance elaboration.

Sources must be local variables (fvars) and are type-checked to ensure they are of a structure type [src/Lean/Elab/StructInst.lean:135-183](), [src/Lean/Elab/StructInst.lean:548-573]().

Sources: [src/Lean/Elab/StructInst.lean:135-183](), [src/Lean/Elab/StructInst.lean:548-573]()

## Field Elaboration Monad

Field elaboration proceeds in the `StructInstM` monad, which is a stack of `ReaderT StructInstContext`, `StateRefT StructInstState`, and `TermElabM` [src/Lean/Elab/StructInst.lean:605-608]().

Key operations:
- **`loop`**: Traverses structure constructor fields in order, elaborating each [src/Lean/Elab/StructInst.lean:700-720]().
- **`elabStructField`**: Elaborates a single field, handling `ExpandedFieldVal` cases like terms, projections, or nested views [src/Lean/Elab/StructInst.lean:722-774]().
- **`addStructField`**: Records elaborated field and updates the constructor type to allow subsequent fields to depend on it [src/Lean/Elab/StructInst.lean:776-805]().

Sources: [src/Lean/Elab/StructInst.lean:605-608](), [src/Lean/Elab/StructInst.lean:698-805]()

## Default Value Handling

Default values require special treatment due to Lean's support for overridden defaults and forward references.

1. **Collection**: During field elaboration, fields with default values are added to `optParamFields` [src/Lean/Elab/StructInst.lean:592-594]().
2. **Type Propagation**: `propagateExpectedType` uses the structure constructor type to create metavariables for missing fields, allowing defaults to reference other fields [src/Lean/Elab/StructInst.lean:917-951]().
3. **Effective Default**: `getEffectiveDefaultFnForField?` finds the default value, considering overrides in child structures [src/Lean/Meta/Structure.lean:394-449]().
4. **Instantiation**: `instantiateStructDefaultValueFn?` instantiates the default function with universe levels and parameters, providing already-elaborated field values [src/Lean/Elab/StructInst.lean:953-1024]().

Sources: [src/Lean/Elab/StructInst.lean:917-1024](), [src/Lean/Meta/Structure.lean:394-449]()

## Array Modify Operations

Structure instances with array indexing `{ s with arr[i] := v }` are detected by `isModifyOp?` [src/Lean/Elab/StructInst.lean:185-212]().

If detected, the elaborator transforms the syntax into a call to `modifyOp`:
1. **Transformation**: Converted to `s.modifyOp (idx := i) (fun s => v)` [src/Lean/Elab/StructInst.lean:214-256]().
2. **Nested case**: If there are additional LHS components after the array ref, it creates a nested structure instance for the value.

Sources: [src/Lean/Elab/StructInst.lean:185-256]()

## Constructor Selection

The `mkCtorHeader` function sets up the flat constructor for elaboration [src/Lean/Elab/StructInst.lean:385-429]().

1. **Flat constructor**: Uses `<StructName>.mk.flat` to ensure all fields (including parent fields) are explicit parameters.
2. **Universe instantiation**: Creates fresh universe metavariables for the structure's universe parameters.
3. **Parameter processing**: Creates metavariables for structure parameters and unifies with the expected type if provided.
4. **Instance synthesis**: Registers instance implicit metavariables for later synthesis via `synthesizeAppInstMVars` [src/Lean/Elab/App.lean:75-80]().

Sources: [src/Lean/Elab/StructInst.lean:385-429](), [src/Lean/Elab/App.lean:75-80]()

---

# Page: Tactic Elaboration

# Tactic Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/Try.lean](src/Init/Try.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/RecommendedSpelling.lean](src/Lean/Elab/RecommendedSpelling.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Doc.lean](src/Lean/Elab/Tactic/Doc.lean)
- [src/Lean/Elab/Tactic/ElabTerm.lean](src/Lean/Elab/Tactic/ElabTerm.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Tactic/Try.lean](src/Lean/Elab/Tactic/Try.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Elab/Util.lean](src/Lean/Elab/Util.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/KeyedDeclsAttribute.lean](src/Lean/KeyedDeclsAttribute.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Coe.lean](src/Lean/Meta/Coe.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/FunIndCollect.lean](src/Lean/Meta/Tactic/FunIndCollect.lean)
- [src/Lean/Meta/Tactic/Try.lean](src/Lean/Meta/Tactic/Try.lean)
- [src/Lean/Meta/Tactic/Try/Collect.lean](src/Lean/Meta/Tactic/Try/Collect.lean)
- [src/Lean/Parser/Attr.lean](src/Lean/Parser/Attr.lean)
- [src/Lean/Parser/Level.lean](src/Lean/Parser/Level.lean)
- [src/Lean/Parser/Tactic.lean](src/Lean/Parser/Tactic.lean)
- [src/Lean/Parser/Tactic/Doc.lean](src/Lean/Parser/Tactic/Doc.lean)
- [src/Lean/Parser/Term/Doc.lean](src/Lean/Parser/Term/Doc.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This document explains how tactic syntax is elaborated into proof terms in Lean 4. It covers the `TacticM` monad, goal management, and the integration of tactics with the term elaboration system. For information about term elaboration more broadly, see [Term Elaboration](2.3.1). For automation tactics like `simp` and `grind`, see [Simplification System](4.2) and [Grind Automated Prover](4.3).

Tactic elaboration is the process by which tactic scripts (syntax nodes in the `tactic` category) are converted into proof terms (`Expr`). This happens when elaborating terms of the form `by tacticSeq`, where the tactics manipulate a proof state consisting of goals (metavariables with associated local contexts).

## The TacticM Monad

### Monad Stack

The `TacticM` monad is part of a stack of increasingly powerful monads used throughout Lean's elaboration system:

Title: Tactic Elaboration Monad Hierarchy
```mermaid
graph TB
    CoreM["CoreM<br/>Environment, Options,<br/>Name Generation"]
    MetaM["MetaM<br/>Type Inference, WHNF,<br/>isDefEq, TC Resolution"]
    TermElabM["TermElabM<br/>Term Elaboration,<br/>Postponed Constraints"]
    TacticM["TacticM<br/>Goal Management,<br/>Tactic Execution"]
    
    TacticM -->|"builds on"| TermElabM
    TermElabM -->|"builds on"| MetaM
    MetaM -->|"builds on"| CoreM
    
    subgraph "State Management"
        Goals["Goals: List MVarId"]
        InfoTrees["InfoTree Collection"]
        Postponed["Postponed Elaborations"]
    end
    
    TacticM -.maintains.-> Goals
    TacticM -.uses.-> InfoTrees
    TermElabM -.maintains.-> Postponed
```

**TacticM Definition and Core Operations**

`TacticM` is defined as a monad that extends `TermElabM` with tactic-specific state. The key operations include:

- `getGoals : TacticM (List MVarId)` - retrieve current goals.
- `setGoals : List MVarId → TacticM Unit` - set the goal list.
- `withMainContext : TacticM α → TacticM α` - execute within the main goal's context.
- `closeMainGoal : Expr → TacticM Unit` - solve the main goal with a proof term.
- `liftMetaTactic : (MVarId → MetaM (List MVarId)) → TacticM Unit` - apply a tactic to the main goal.

Sources: [src/Lean/Elab/Tactic/Basic.lean:1-300](), [src/Lean/Elab/Tactic/ElabTerm.lean:1-50]()

### Tactic Type Alias

The fundamental type for tactic elaborators is:

```lean
Tactic := Syntax → TacticM Unit
```

A tactic elaborator takes syntax representing the tactic invocation and produces a `TacticM` action that modifies the proof state (typically by manipulating the goal list).

Sources: [src/Lean/Elab/Tactic/Basic.lean:50-100]()

## Tactic Syntax and the `by` Term

### The `by` Term Parser

Tactic scripts are introduced via the `by` keyword in term position:

Title: Elaboration of 'by' Term
```mermaid
graph LR
    Term["by tac1; tac2; tac3"]
    Parse["Parser.Term.byTactic"]
    ElabBy["elabByTactic"]
    TacSeq["Tactic Sequence<br/>Elaboration"]
    ProofTerm["Proof Expr"]
    
    Term --> Parse
    Parse --> ElabBy
    ElabBy --> TacSeq
    TacSeq --> ProofTerm
    
    subgraph "Tactic State"
        InitGoal["Initial: [?m]"]
        Tac1["After tac1: [?m1, ?m2]"]
        Tac2["After tac2: [?m3]"]
        Done["After tac3: []"]
    end
    
    ElabBy -.creates.-> InitGoal
    TacSeq -.evolves.-> Tac1
    TacSeq -.evolves.-> Tac2
    TacSeq -.checks.-> Done
```

The `by` term is parsed by `Parser.Term.byTactic` and elaborated by creating an initial goal (metavariable) with the expected type, then running the tactic sequence. If all goals are solved, the proof is the instantiated metavariable.

Sources: [src/Lean/Elab/Tactic/Basic.lean:200-250](), [src/Lean/Parser/Tactic.lean:1-50]()

### Tactic Sequence Elaboration

Tactic sequences are processed sequentially. Lean 4 supports incremental elaboration of tactic scripts to improve IDE responsiveness.

Title: Tactic Sequence Processing and Incrementality
```mermaid
graph TB
    TacSeq["tacticSeq"]
    EvalSep["evalSepTactics"]
    EvalTac["evalTactic"]
    
    subgraph "Per Tactic"
        Lookup["Lookup Elaborator<br/>tacticElabAttribute"]
        Execute["Execute TacticM<br/>Modify Goal State"]
        Info["Store InfoTree"]
    end
    
    subgraph "Incrementality"
        CheckReuse["Check Syntax Reuse"]
        OldSnap["Restore Old Snapshot?"]
        NewSnap["Create New Snapshot"]
    end
    
    TacSeq --> EvalSep
    EvalSep --> EvalTac
    EvalTac --> Lookup
    Lookup --> Execute
    Execute --> Info
    
    EvalSep -.uses.-> CheckReuse
    CheckReuse -->|"unchanged"| OldSnap
    CheckReuse -->|"changed"| NewSnap
```

`evalSepTactics` iterates through a sequence of tactics. It utilizes `SnapshotBundle` to compare current syntax with previous versions. If a tactic is unchanged and its state was successfully saved in a `TacticParsedSnapshot`, the state is restored, skipping execution.

Sources: [src/Lean/Elab/Tactic/BuiltinTactic.lean:31-151](), [src/Lean/Language/Lean/Types.lean:1-100]()

## Goal Management

### Goals as Metavariables

Goals in Lean are represented as metavariables (`MVarId`). Each goal has an associated `MetavarDecl` containing its type and local context.

Title: Goal Representation and Operations
```mermaid
graph TB
    subgraph "Goal Structure"
        MVarId["MVarId<br/>(unique identifier)"]
        MDecl["MetavarDecl"]
        LCtx["LocalContext<br/>hypotheses"]
        Type["Target Type"]
        Assign["Assignment?<br/>(Expr if solved)"]
    end
    
    MVarId --> MDecl
    MDecl --> LCtx
    MDecl --> Type
    MVarId -.may have.-> Assign
    
    subgraph "Goal List Operations"
        Get["getGoals"]
        Set["setGoals"]
        WithMain["withMainContext"]
        Replace["replaceMainGoal"]
    end
    
    TacticM["TacticM State"]
    TacticM --> Get
    TacticM --> Set
    Get -.returns.-> Goals["List MVarId"]
    Set -.updates.-> Goals
```

**Core Goal Operations:**

| Operation | Type | Purpose |
|-----------|------|---------|
| `getGoals` | `TacticM (List MVarId)` | Retrieve current goal list |
| `setGoals` | `List MVarId → TacticM Unit` | Replace goal list |
| `getMainGoal` | `TacticM MVarId` | Get first goal (fails if empty) |
| `withMainContext` | `TacticM α → TacticM α` | Run action in main goal's context |
| `replaceMainGoal` | `List MVarId → TacticM Unit` | Replace main goal with new goals |
| `appendGoals` | `List MVarId → TacticM Unit` | Add goals to end of list |
| `closeMainGoal` | `Expr → TacticM Unit` | Assign proof to main goal |

Sources: [src/Lean/Elab/Tactic/Basic.lean:100-200](), [src/Lean/Meta/Tactic.lean:1-50]()

## Tactic Elaborator Registration

### The `builtin_tactic` Attribute

Tactic elaborators are registered using the `builtin_tactic` attribute. This maps a syntax kind to a function of type `Tactic`.

Title: Tactic Elaborator Registry
```mermaid
graph LR
    Syntax["Tactic Syntax<br/>Parser.Tactic.intro"]
    Attr["@[builtin_tactic intro]"]
    Elab["evalIntro : Tactic"]
    Registry["tacticElabAttribute<br/>Extension"]
    
    Attr --> Elab
    Elab --> Registry
    
    subgraph "Elaboration Time"
        Match["Match Syntax Kind"]
        Lookup["Lookup in Registry"]
        Execute["Execute Elaborator"]
    end
    
    Syntax --> Match
    Match --> Lookup
    Registry -.provides.-> Lookup
    Lookup --> Execute
```

Sources: [src/Lean/Elab/Tactic/Basic.lean:300-400](), [src/Init/Tactics.lean:50-110]()

### Built-in Tactic Examples

Common built-in tactics and their implementations:

| Tactic | Syntax | Elaborator | Purpose |
|--------|--------|-----------|---------|
| `intro` | `intro x y` | `evalIntro` | Introduce hypotheses [src/Init/Tactics.lean:50]() |
| `apply` | `apply e` | `evalApply` | Apply term to goal [src/Lean/Elab/Tactic/ElabTerm.lean:50]() |
| `exact` | `exact e` | `evalExact` | Provide exact proof [src/Lean/Elab/Tactic/ElabTerm.lean:60]() |
| `assumption` | `assumption` | `evalAssumption` | Find matching hypothesis [src/Init/Tactics.lean:182]() |
| `cases` | `cases e` | `evalCases` | Case split on term [src/Lean/Elab/Tactic/Induction.lean:1-100]() |
| `induction` | `induction e` | `evalInduction` | Induction on term [src/Lean/Elab/Tactic/Induction.lean:165]() |

Sources: [src/Init/Tactics.lean:1-500](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:1-1000]()

## Tactic Elaboration Flow

### High-Level Flow

The process starts with a `by` term and iterates through tactics until goals are closed or an error occurs.

Title: Tactic Elaboration Lifecycle
```mermaid
graph TB
    Start["Term with 'by'"]
    CreateGoal["Create Metavar<br/>for Expected Type"]
    ParseTacs["Parse Tactic Sequence"]
    ElabTac["For Each Tactic"]
    
    subgraph "Per-Tactic Elaboration"
        MatchSyntax["Match Syntax Kind"]
        FindElab["Find Elaborator"]
        RunElab["Run TacticM Action"]
        UpdateGoals["Update Goal State"]
    end
    
    CheckDone["All Goals Solved?"]
    InstantiateMVar["Instantiate Main MVar"]
    ProofTerm["Return Proof Expr"]
    Error["Error: Unsolved Goals"]
    
    Start --> CreateGoal
    CreateGoal --> ParseTacs
    ParseTacs --> ElabTac
    ElabTac --> MatchSyntax
    MatchSyntax --> FindElab
    FindElab --> RunElab
    RunElab --> UpdateGoals
    UpdateGoals -->|"more tactics"| ElabTac
    UpdateGoals -->|"done"| CheckDone
    CheckDone -->|"yes"| InstantiateMVar
    CheckDone -->|"no"| Error
    InstantiateMVar --> ProofTerm
```

Sources: [src/Lean/Elab/Tactic/Basic.lean:200-350]()

### Example: The `induction` Tactic

The `induction` tactic uses `ElimApp.mkElimApp` to construct an application of an eliminator (recursor).

1. **ElimApp.mkElimApp**: Construct the eliminator application by matching targets against expected types [src/Lean/Elab/Tactic/Induction.lean:165-185]().
2. **evalAlt**: Elaborates each alternative (`| case => ...`) by focusing on the corresponding subgoal [src/Lean/Elab/Tactic/Induction.lean:83-108]().

Sources: [src/Lean/Elab/Tactic/Induction.lean:33-200]()

## Integration with Term Elaboration

`TacticM` is built on top of `TermElabM`. This allows tactics to use term elaboration primitives like `elabTerm` to process proof terms provided by the user (e.g., in `exact e`).

- **Synthetic Metavariables**: Goals are usually synthetic metavariables that should not be assigned by standard unification until the tactic provides a proof [src/Lean/Elab/Tactic/Basic.lean:200-250]().
- **Postponing**: Tactics can postpone elaboration if type information is missing, although most core tactics resolve terms immediately within the goal context.

Sources: [src/Lean/Elab/Term.lean:1-70](), [src/Lean/Elab/Tactic/ElabTerm.lean:1-100]()

## Incremental Tactic Elaboration

Lean 4 implements incremental elaboration for tactic sequences in `evalSepTactics`.

1. **Snapshot Chains**: Each tactic step can produce a snapshot. `goEven` creates three promises: `finished` (tactic done), `inner` (incremental reporting inside tactic), and `next` (next tactic in sequence) [src/Lean/Elab/Tactic/BuiltinTactic.lean:52-65]().
2. **Reuse Logic**: `withNarrowedTacticReuse` compares the syntax of the current tactic with the syntax stored in the previous run's snapshot. If they match, the `finished` state (including the resulting environment and goal state) is reused [src/Lean/Elab/Tactic/BuiltinTactic.lean:73-87]().

Sources: [src/Lean/Elab/Tactic/BuiltinTactic.lean:31-151](), [src/Lean/Language/Lean.lean:81-127]()

## Tactic Suggestion and Try Machinery

The `try?` tactic and related machinery provide suggestions by executing multiple tactics in parallel or sequence and checking which ones solve the goal.

- `Try.checkTactic`: Validates a suggested tactic by restoring a saved state and attempting `evalTactic` [src/Lean/Elab/Tactic/Try.lean:65-72]().
- `LibrarySearch`: Used by `exact?` to find proofs in the environment [src/Lean/Elab/Tactic/Try.lean:73-91]().

Sources: [src/Lean/Elab/Tactic/Try.lean:1-100]()

---

# Page: Pretty Printer and Delaboration

# Pretty Printer and Delaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [src/Init/Notation.lean](src/Init/Notation.lean)
- [src/Init/NotationExtra.lean](src/Init/NotationExtra.lean)
- [src/Lean/Data/Lsp/Diagnostics.lean](src/Lean/Data/Lsp/Diagnostics.lean)
- [src/Lean/DocString/Add.lean](src/Lean/DocString/Add.lean)
- [src/Lean/DocString/Extension.lean](src/Lean/DocString/Extension.lean)
- [src/Lean/DocString/Markdown.lean](src/Lean/DocString/Markdown.lean)
- [src/Lean/DocString/Parser.lean](src/Lean/DocString/Parser.lean)
- [src/Lean/Elab/Binders.lean](src/Lean/Elab/Binders.lean)
- [src/Lean/Elab/BuiltinCommand.lean](src/Lean/Elab/BuiltinCommand.lean)
- [src/Lean/Elab/BuiltinNotation.lean](src/Lean/Elab/BuiltinNotation.lean)
- [src/Lean/Elab/Calc.lean](src/Lean/Elab/Calc.lean)
- [src/Lean/Elab/CheckTactic.lean](src/Lean/Elab/CheckTactic.lean)
- [src/Lean/Elab/Do.lean](src/Lean/Elab/Do.lean)
- [src/Lean/Elab/DocString.lean](src/Lean/Elab/DocString.lean)
- [src/Lean/Elab/DocString/Builtin.lean](src/Lean/Elab/DocString/Builtin.lean)
- [src/Lean/Elab/DocString/Builtin/Keywords.lean](src/Lean/Elab/DocString/Builtin/Keywords.lean)
- [src/Lean/Elab/DocString/Builtin/Parsing.lean](src/Lean/Elab/DocString/Builtin/Parsing.lean)
- [src/Lean/Elab/ErrorExplanation.lean](src/Lean/Elab/ErrorExplanation.lean)
- [src/Lean/Elab/GuardMsgs.lean](src/Lean/Elab/GuardMsgs.lean)
- [src/Lean/Elab/MatchAltView.lean](src/Lean/Elab/MatchAltView.lean)
- [src/Lean/Elab/MatchExpr.lean](src/Lean/Elab/MatchExpr.lean)
- [src/Lean/Elab/PatternVar.lean](src/Lean/Elab/PatternVar.lean)
- [src/Lean/Elab/Tactic/Calc.lean](src/Lean/Elab/Tactic/Calc.lean)
- [src/Lean/Exception.lean](src/Lean/Exception.lean)
- [src/Lean/Log.lean](src/Lean/Log.lean)
- [src/Lean/Message.lean](src/Lean/Message.lean)
- [src/Lean/Meta/Hint.lean](src/Lean/Meta/Hint.lean)
- [src/Lean/Meta/Tactic/Apply.lean](src/Lean/Meta/Tactic/Apply.lean)
- [src/Lean/Meta/Tactic/TryThis.lean](src/Lean/Meta/Tactic/TryThis.lean)
- [src/Lean/Meta/TryThis.lean](src/Lean/Meta/TryThis.lean)
- [src/Lean/Parser/Command.lean](src/Lean/Parser/Command.lean)
- [src/Lean/Parser/Term.lean](src/Lean/Parser/Term.lean)
- [src/Lean/PrettyPrinter.lean](src/Lean/PrettyPrinter.lean)
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean](src/Lean/PrettyPrinter/Delaborator/Basic.lean)
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean](src/Lean/PrettyPrinter/Delaborator/Builtins.lean)
- [src/Lean/PrettyPrinter/Delaborator/Options.lean](src/Lean/PrettyPrinter/Delaborator/Options.lean)
- [src/Lean/Server/CodeActions.lean](src/Lean/Server/CodeActions.lean)
- [src/Lean/Server/CodeActions/Attr.lean](src/Lean/Server/CodeActions/Attr.lean)
- [src/Lean/Server/CodeActions/Provider.lean](src/Lean/Server/CodeActions/Provider.lean)
- [src/Lean/Util/PPExt.lean](src/Lean/Util/PPExt.lean)
- [src/Lean/Util/Trace.lean](src/Lean/Util/Trace.lean)
- [src/Lean/Widget/InteractiveDiagnostic.lean](src/Lean/Widget/InteractiveDiagnostic.lean)
- [src/Lean/Widget/Types.lean](src/Lean/Widget/Types.lean)
- [src/Lean/Widget/UserWidget.lean](src/Lean/Widget/UserWidget.lean)
- [src/kernel/expr_maps.h](src/kernel/expr_maps.h)
- [src/kernel/expr_sets.h](src/kernel/expr_sets.h)
- [src/kernel/for_each_fn.cpp](src/kernel/for_each_fn.cpp)
- [src/kernel/kernel_exception.h](src/kernel/kernel_exception.h)
- [tests/elab/versoDocSuggestionNoImport.lean](tests/elab/versoDocSuggestionNoImport.lean)
- [tests/elab/versoDocs.lean](tests/elab/versoDocs.lean)
- [tests/elab/versoDocs.lean.out.expected](tests/elab/versoDocs.lean.out.expected)
- [tests/elab/versoDocsMacro.lean](tests/elab/versoDocsMacro.lean)
- [tests/elab/versoDocsWhere.lean](tests/elab/versoDocsWhere.lean)

</details>



The delaboration system in Lean 4 is the first and most critical stage of the pretty printer. It converts fully elaborated core `Expr` terms back into user-facing `Syntax` trees. The delaborator is the inverse of the elaborator: while the elaborator transforms surface syntax into typed core expressions, the delaborator reconstructs surface-level syntax from these expressions, omitting implicit information and applying higher-level syntax abstractions like notations where possible.

The delaborator operates in the `DelabM` monad and produces `Syntax` objects that can be further processed by the parenthesizer and formatter to produce formatted text.

## Pretty Printer Pipeline Overview

The complete pretty printing pipeline consists of three stages, with delaboration as the first:

```mermaid
flowchart LR
    subgraph "Complete Pretty Printing Pipeline"
        direction LR
        Expr["Expr\n(Core Term)"] --> Delaborator["Delaborator\n(DelabM)"]
        Delaborator --> Syntax["Syntax\n(Surface Syntax)"]
        Syntax --> Parenthesizer["Parenthesizer\n(ParenthesizerM)"]
        Parenthesizer --> ParenSyntax["Parenthesized Syntax"]
        ParenSyntax --> Formatter["Formatter\n(FormatterM)"]
        Formatter --> Format["Format\n(Formatted Output)"]
    end
```

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:1-35]()
- [src/Lean/PrettyPrinter.lean:1-100]()

## The DelabM Monad

The delaborator operates in the `DelabM` monad, which is defined as:

```lean
abbrev DelabM := ReaderT Context (StateRefT State MetaM)
abbrev Delab := DelabM Syntax
```

The `DelabM` monad provides access to both elaboration-time information (through `MetaM`) and delaboration-specific context and state.

### DelabM Context and State

```mermaid
classDiagram
    class Context {
        +optionsPerPos: OptionsPerPos
        +currNamespace: Name
        +openDecls: List OpenDecl
        +inPattern: Bool
        +subExpr: SubExpr
        +depth: Nat
    }
    
    class State {
        +steps: Nat
        +infos: PosMap Info
        +holeIter: SubExpr.HoleIterator
    }
    
    class DelabM {
        ReaderT Context (StateRefT State MetaM)
    }
    
    DelabM --> Context
    DelabM --> State
    DelabM --> MetaM
```

**Context fields:**
- `optionsPerPos`: Pretty printer options specific to each subterm position. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:45-45]()
- `currNamespace`: Current namespace for name resolution. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:47-47]()
- `openDecls`: Open declarations for resolving names. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:48-48]()
- `inPattern`: Whether currently delaborating a match pattern. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:52-52]()
- `subExpr`: Current position in the expression tree (using `SubExpr` navigation). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:54-54]()
- `depth`: Current recursion depth for controlling `pp.deepTerms`. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:56-56]()

**State fields:**
- `steps`: Number of delaboration steps taken (for `pp.maxSteps` limit). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:71-71]()
- `infos`: Map from positions to `Elab.Info` for hover information. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:73-73]()
- `holeIter`: Iterator for generating synthetic positions for subterms. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:75-75]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:43-60]()
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:66-98]()

## Expression Traversal with SubExpr

The delaborator navigates the expression tree using the `SubExpr` infrastructure, which provides a zipper-like interface for traversing expressions while maintaining context.

### SubExpr Navigation

```mermaid
flowchart TD
    subgraph "SubExpr Expression Navigation"
        direction TB
        Root["SubExpr.mkRoot e"] --> Navigate["Navigation Operations"]
        Navigate --> AppFn["withAppFn: Visit function in application"]
        Navigate --> AppArg["withAppArg: Visit argument in application"]
        Navigate --> BindingDomain["withBindingDomain: Visit domain type"]
        Navigate --> BindingBody["withBindingBody': Visit body with fvar"]
        Navigate --> Type["withType: Visit inferred type"]
        
        Pos["Position (Pos)"] --> Synthetic["Synthetic positions for subterms"]
        Synthetic --> TermInfo["TermInfo for hover support"]
    end
```

The `SubExpr` monad instance allows delaborators to:
- Navigate to specific subexpressions (function, argument, binding body, etc.). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:191-236]()
- Track the current position in the expression tree. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:184-184]()
- Generate synthetic positions for subterms that don't have source locations. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:244-247]()
- Associate `TermInfo` with syntax for IDE hover support via `addDelabTermInfo`. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:276-276]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:180-280]()

## The Delaboration Process

The central function of the delaborator is `delab : Delab`, which recursively converts expressions to syntax.

### Delaboration Algorithm

```mermaid
flowchart TD
    subgraph "Core Delaboration Algorithm"
        direction TB
        Start["delab"] --> CheckSteps{"steps >= pp.maxSteps?"}
        CheckSteps -->|Yes| OmitMaxSteps["Return ⋯ (maxSteps)"]
        CheckSteps -->|No| CheckDepth{"shouldOmitExpr?"}
        CheckDepth -->|Yes| OmitDeep["Return ⋯ (deep)"]
        CheckDepth -->|No| CheckProof{"shouldOmitProof?"}
        CheckProof -->|Yes| OmitProof["Return ⋯ (proof)"]
        CheckProof -->|No| GetKind["getExprKind"]
        GetKind --> Dispatch["delabFor kind"]
        Dispatch --> Registered["Try registered delaborators"]
        Registered --> TypeAscription{"pp.analyze.typeAscriptions?"}
        TypeAscription -->|Yes| AddType["Add type ascription"]
        TypeAscription -->|No| Return["Return syntax"]
        AddType --> Return
    end
```

The delaboration process:
1. **Check limits**: Stops and returns `⋯` if `pp.maxSteps` is exceeded. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:425-430]()
2. **Check depth**: Returns `⋯` if term is too deep (controlled by `pp.deepTerms`). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:432-435]()
3. **Check proofs**: Returns `⋯` if expression is a proof (controlled by `pp.proofs`). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:437-440]()
4. **Get expression kind**: Determines the expression constructor (app, lam, forallE, etc.). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:141-162]()
5. **Dispatch**: Tries registered delaborators for the expression kind. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:443-446]()
6. **Type ascription**: Optionally adds type ascription based on analysis. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:29-36]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:425-451]()
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:29-36]()

### Expression Kind Dispatch

The `getExprKind` function maps expression constructors to delaborator keys:

```mermaid
flowchart LR
    subgraph "Expression Kind Mapping"
        direction TB
        BVar["Expr.bvar _"] --> BVarKind["`bvar`"]
        FVar["Expr.fvar _"] --> FVarKind["`fvar`"]
        MVar["Expr.mvar _"] --> MVarKind["`mvar`"]
        Sort["Expr.sort _"] --> SortKind["`sort`"]
        Const["Expr.const c _"] --> ConstKind["`app.c` (nullary app)"]
        App["Expr.app (Expr.const c _) _"] --> AppKind["`app.c`"]
        AppGeneric["Expr.app _ _"] --> AppGenericKind["`app`"]
        Lam["Expr.lam _ _ _ _"] --> LamKind["`lam`"]
        Forall["Expr.forallE _ _ _ _"] --> ForallKind["`forallE`"]
        Let["Expr.letE _ _ _ _ _"] --> LetKind["`letE`"]
        Lit["Expr.lit _"] --> LitKind["`lit`"]
        Proj["Expr.proj _ _ _"] --> ProjKind["`proj`"]
    end
```

Note that constants are treated as "nullary applications" with key `` `app.c `` to reduce special casing. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:145-148]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:141-162]()

## Delaborator Attributes

Delaborators are registered using the `@[delab]` attribute, which associates a delaborator function with an expression kind.

### Delaborator Attribute System

```mermaid
flowchart TD
    subgraph "Delaborator Registration"
        direction TB
        DelabAttr["@[builtin_delab k]"] --> KeyedDecls["KeyedDeclsAttribute Delab"]
        DelabAttr2["@[delab k]"] --> KeyedDecls
        AppDelabAttr["@[app_delab c]"] --> ResolveConst["Resolves constant c"]
        ResolveConst --> AppKey["Registers as @[delab app.c]"]
        
        KeyedDecls --> Lookup["delabAttribute.getValues env k"]
        Lookup --> RunFirst["Try delaborators in order"]
        RunFirst --> Success["First success wins"]
    end
```

**Attribute types:**
- `@[builtin_delab k]`: Built-in delaborators (in Lean core). [src/Lean/PrettyPrinter/Delaborator/Basic.lean:103-104]()
- `@[delab k]`: User-defined delaborators. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:101-102]()
- `@[app_delab c]`: Delaborators for constant applications. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:126-139]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:100-139]()

## Built-in Delaborators

Lean provides many built-in delaborators for standard expression forms in `Lean.PrettyPrinter.Delaborator.Builtins`.

### Core Expression Delaborators

```mermaid
flowchart TD
    subgraph "Built-in Delaborator Dispatch"
        direction TB
        FVarDelab["delabFVar\n@[builtin_delab fvar]"] --> FVarSyntax["mkIdent userName"]
        BVarDelab["delabBVar\n@[builtin_delab bvar]"] --> BVarSyntax["#idx (pseudo-syntax)"]
        MVarDelab["delabMVar\n@[builtin_delab mvar]"] --> MVarSyntax["?name or ?_"]
        SortDelab["delabSort\n@[builtin_delab sort]"] --> SortSyntax["Prop, Type, Sort"]
        ConstDelab["delabConst\n(called via app)"] --> ConstSyntax["Resolved name + universes"]
        AppDelab["delabApp\n@[builtin_delab app]"] --> AppSyntax["Application syntax"]
    end
```

| Delaborator | Expression | Output Syntax |
|-------------|-----------|---------------|
| `delabFVar` | `Expr.fvar fvarId` | Identifier with user name. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:44-56]() |
| `delabBVar` | `Expr.bvar idx` | `#idx` (pseudo-syntax for loose bvars). [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:59-62]() |
| `delabMVar` | `Expr.mvar mvarId` | `?name` or `?_`. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:64-71]() |
| `delabSort` | `Expr.sort l` | `Prop`, `Type`, `Type u`, `Sort u`. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:73-82]() |
| `delabConst` | `Expr.const c us` | Resolved name with optional universes. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:90-129]() |

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:44-129]()

### Application Delaboration

The `delabApp` function handles the complex logic of function application, including implicit arguments and field notation.

```mermaid
flowchart TD
    subgraph "Application Delaboration Flow"
        direction TB
        Start["delabApp"] --> GetParamKinds["getParamKinds: Analyze function parameters"]
        GetParamKinds --> UseExplicit{"useAppExplicit?"}
        UseExplicit -->|Yes| ExplicitMode["delabAppExplicitCore:\nShow all args with @"]
        UseExplicit -->|No| ImplicitMode["delabAppImplicitCore:\nHide implicit args"]
        
        ImplicitMode --> TryFieldNotation{"Field notation candidate?"}
        TryFieldNotation -->|Yes| FieldSyntax["obj.field args"]
        TryFieldNotation -->|No| TryUnexpanders{"App unexpander registered?"}
        TryUnexpanders -->|Yes| UnexpandedSyntax["Custom notation"]
        TryUnexpanders -->|No| StandardApp["f arg1 arg2 ..."]
    end
```

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:520-525]()
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:356-515]()

## Unexpanders

Unexpanders provide a lightweight mechanism for customizing the pretty printing of constant applications without writing full delaborators. They operate on syntax rather than expressions.

### Unexpander System

```mermaid
flowchart TD
    subgraph "App Unexpander System"
        direction TB
        UnexpanderAttr["@[app_unexpander c]"] --> ResolveConst["Resolve constant c"]
        ResolveConst --> Register["Register Unexpander"]
        
        DelabAppImplicit["delabAppImplicitCore\n(unexpand := true)"] --> CheckNotation{"pp.notation enabled?"}
        CheckNotation -->|No| StandardApp["Standard application"]
        CheckNotation -->|Yes| CheckUnexpander{"Unexpander registered for c?"}
        CheckUnexpander -->|No| StandardApp
        CheckUnexpander -->|Yes| TryUnexpanders["Try unexpanders"]
        TryUnexpanders --> Success{"Unexpander succeeded?"}
        Success -->|Yes| CustomSyntax["Custom syntax"]
        Success -->|No| StandardApp
    end
```

**Unexpander characteristics:**
- Registered with `@[app_unexpander c]` for constant `c`. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:454-460]()
- Applied when `pp.notation` is true and `pp.explicit` is false. [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:446-465]()
- Examples include `unexpandUnit`, `unexpandListNil`, and `unexpandProdMk`. [src/Init/NotationExtra.lean:149-172]()

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:454-475]()
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean:446-465]()
- [src/Init/NotationExtra.lean:149-182]()

## Pretty Printer Options

The delaborator's behavior is controlled by numerous pretty printer options defined in `Lean.PrettyPrinter.Delaborator.Options`.

### Major Delaboration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `pp.all` | Bool | false | Display all information (implies many other options). [src/Lean/PrettyPrinter/Delaborator/Options.lean:235-240]() |
| `pp.explicit` | Bool | false | Display implicit arguments with `@`. [src/Lean/PrettyPrinter/Delaborator/Options.lean:19-23]() |
| `pp.universes` | Bool | false | Display universe levels. [src/Lean/PrettyPrinter/Delaborator/Options.lean:28-32]() |
| `pp.notation` | Bool | true | Use notations and unexpanders. [src/Lean/PrettyPrinter/Delaborator/Options.lean:37-41]() |
| `pp.proofs` | Bool | false | Display proof terms (otherwise `⋯`). [src/Lean/PrettyPrinter/Delaborator/Options.lean:145-149]() |
| `pp.maxSteps` | Nat | 5000 | Maximum delaboration steps before `⋯`. [src/Lean/PrettyPrinter/Delaborator/Options.lean:169-173]() |

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Options.lean:19-281]()

## Key Delaborator Operations

The `DelabM` monad provides several key operations for implementing delaborators:

### Core Operations

| Operation | Type | Description |
|-----------|------|-------------|
| `getExpr` | `DelabM Expr` | Get current expression. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:181-181]() |
| `getPos` | `DelabM Pos` | Get current position. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:184-184]() |
| `delab` | `Delab` | Recursively delaborate current expression. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:425-451]() |
| `annotateCurPos` | `Syntax → Delab` | Annotate syntax with current position. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:279-280]() |

### Expression Navigation

| Operation | Type | Description |
|-----------|------|-------------|
| `withAppFn` | `Delab → Delab` | Visit function in application. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:191-192]() |
| `withAppArg` | `Delab → Delab` | Visit argument in application. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:194-195]() |
| `withType` | `Delab → Delab` | Visit inferred type. [src/Lean/PrettyPrinter/Delaborator/Basic.lean:235-236]() |

Sources:
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean:180-451]()

---

# Page: Incremental Compilation

# Incremental Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/benchReelabRss.lean](script/benchReelabRss.lean)
- [script/benchReelabWatchdogRss.lean](script/benchReelabWatchdogRss.lean)
- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Data/Lsp/Capabilities.lean](src/Lean/Data/Lsp/Capabilities.lean)
- [src/Lean/Data/Lsp/Communication.lean](src/Lean/Data/Lsp/Communication.lean)
- [src/Lean/Data/Lsp/Extra.lean](src/Lean/Data/Lsp/Extra.lean)
- [src/Lean/Data/Lsp/Internal.lean](src/Lean/Data/Lsp/Internal.lean)
- [src/Lean/Data/Lsp/Ipc.lean](src/Lean/Data/Lsp/Ipc.lean)
- [src/Lean/Data/Lsp/LanguageFeatures.lean](src/Lean/Data/Lsp/LanguageFeatures.lean)
- [src/Lean/Data/Lsp/Utf16.lean](src/Lean/Data/Lsp/Utf16.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/InfoTree/Main.lean](src/Lean/Elab/InfoTree/Main.lean)
- [src/Lean/Elab/InfoTree/Types.lean](src/Lean/Elab/InfoTree/Types.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/PPGoal.lean](src/Lean/Meta/PPGoal.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Server/CodeActions/UnknownIdentifier.lean](src/Lean/Server/CodeActions/UnknownIdentifier.lean)
- [src/Lean/Server/Completion.lean](src/Lean/Server/Completion.lean)
- [src/Lean/Server/Completion/CompletionInfoSelection.lean](src/Lean/Server/Completion/CompletionInfoSelection.lean)
- [src/Lean/Server/Completion/CompletionResolution.lean](src/Lean/Server/Completion/CompletionResolution.lean)
- [src/Lean/Server/Completion/EligibleHeaderDecls.lean](src/Lean/Server/Completion/EligibleHeaderDecls.lean)
- [src/Lean/Server/Completion/ImportCompletion.lean](src/Lean/Server/Completion/ImportCompletion.lean)
- [src/Lean/Server/Completion/SyntheticCompletion.lean](src/Lean/Server/Completion/SyntheticCompletion.lean)
- [src/Lean/Server/FileSource.lean](src/Lean/Server/FileSource.lean)
- [src/Lean/Server/FileWorker.lean](src/Lean/Server/FileWorker.lean)
- [src/Lean/Server/FileWorker/RequestHandling.lean](src/Lean/Server/FileWorker/RequestHandling.lean)
- [src/Lean/Server/FileWorker/SetupFile.lean](src/Lean/Server/FileWorker/SetupFile.lean)
- [src/Lean/Server/FileWorker/Utils.lean](src/Lean/Server/FileWorker/Utils.lean)
- [src/Lean/Server/FileWorker/WidgetRequests.lean](src/Lean/Server/FileWorker/WidgetRequests.lean)
- [src/Lean/Server/GoTo.lean](src/Lean/Server/GoTo.lean)
- [src/Lean/Server/InfoUtils.lean](src/Lean/Server/InfoUtils.lean)
- [src/Lean/Server/References.lean](src/Lean/Server/References.lean)
- [src/Lean/Server/Requests.lean](src/Lean/Server/Requests.lean)
- [src/Lean/Server/Snapshots.lean](src/Lean/Server/Snapshots.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Server/Watchdog.lean](src/Lean/Server/Watchdog.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/Lean/Widget/Basic.lean](src/Lean/Widget/Basic.lean)
- [src/Lean/Widget/InteractiveCode.lean](src/Lean/Widget/InteractiveCode.lean)
- [src/Lean/Widget/InteractiveGoal.lean](src/Lean/Widget/InteractiveGoal.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This document describes Lean 4's **incremental compilation** system, which enables efficient re-elaboration during interactive development by reusing previously computed syntax trees and elaboration states when source code is unchanged. This system operates during the elaboration phase, providing a snapshot-based architecture that allows Lean to resume processing from the point of change rather than restarting from the beginning of a file.

The incremental compilation system supports:
- Reuse of command elaboration results (e.g., definitions, theorems).
- Incremental tactic elaboration within proof blocks.
- Incremental processing of definition bodies and mutual blocks.
- Interactive IDE features with minimal latency via the Language Server Protocol (LSP).

---

## Overview

Incremental compilation in Lean 4 allows the elaborator to avoid re-processing unchanged portions of code by taking **snapshots** of elaboration state. When a user makes an edit, the system identifies the furthest point in the file that remains valid and resumes elaboration from that snapshot.

The system operates at multiple granularities:
- **Command-level**: Entire commands are reused if their syntax and preceding environment are identical.
- **Within-command**: Parts of a command (tactic blocks, definition bodies) can be reused even if the command header changes slightly (or vice versa).
- **Tactic-level**: Individual tactic steps in a sequence are cached.

### Incremental Data Flow

The following diagram shows how an edit triggers a comparison between the new input and the cached snapshots.

**Diagram: Incremental Elaboration Loop**
```mermaid
graph TB
    subgraph "Natural Language / User Space"
        Edit["User Edit in Editor"]
        Doc["Document Content"]
    end

    subgraph "Code Entity Space (Lean.Language.Lean)"
        InputCtx["Parser.InputContext"]
        OldSnap["Lean.Language.Lean.CommandParsedSnapshot (Old)"]
        NewSnap["Lean.Language.Lean.CommandParsedSnapshot (New)"]
        Proc["Lean.Language.Lean.processCommands"]
    end

    Edit --> Doc
    Doc --> InputCtx
    InputCtx --> Proc
    OldSnap --> Proc
    Proc -->|Compare Syntax| Reuse{"Reuse Possible?"}
    Reuse -->|Yes| Restore["Restore State via withRestoreOrSaveFull"]
    Reuse -->|No| Elab["Elab.Command.elabCommandTopLevel"]
    Restore --> NewSnap
    Elab --> NewSnap
```
**Sources**: [src/Lean/Language/Lean.lean:81-114](), [src/Lean/Elab/Frontend.lean:99-127]()

---

## Snapshot System

The snapshot system is the foundation of incremental compilation. Snapshots capture the state of elaboration (environment, messages, info trees) at specific points.

### Core Snapshot Types

| Type | Purpose | Definition |
|------|---------|------------|
| `SnapshotBundle` | Container for an old snapshot (for comparison) and a promise for a new one. | [src/Lean/Language/Basic.lean:151-160]() |
| `SnapshotTask` | A task that produces a `SnapshotTree`, used for asynchronous reporting. | [src/Lean/Language/Basic.lean:66-75]() |
| `DynamicSnapshot` | Type-erased snapshot used in `Command.Context` for generic reuse. | [src/Lean/Language/Basic.lean:192-195]() |
| `TacticParsedSnapshot` | Specific snapshot for the state of a tactic script. | [src/Lean/Elab/Tactic/BuiltinTactic.lean:52-65]() |

### SnapshotBundle Invariants
A `SnapshotBundle` maintains a critical invariant for correctness:
> If `old?` is set, the context and state at the beginning of current and old elaboration are identical.

This ensures that if the syntax matches, the resulting environment and expressions will also match.

**Sources**: [src/Lean/Elab/Command.lean:58-60](), [src/Lean/Elab/MutualDef.lean:59-70]()

---

## Reuse Detection and State Restoration

### Syntax Comparison
Reuse is determined by comparing the new syntax tree with the one stored in the snapshot. This comparison often ignores trailing whitespace to prevent trivial edits from invalidating the cache.

**Sources**: [src/Lean/Elab/Tactic/BuiltinTactic.lean:48-50](), [src/Lean/Language/Lean.lean:98-102]()

### State Restoration Primitive
The `Core.withRestoreOrSaveFull` function is the fundamental primitive for incremental reuse. It manages the transition between using a cached state and executing a fresh elaboration.

```lean
def withRestoreOrSaveFull [Monad m] [MonadCore m]
    (reusableResult? : Option (α × SavedState))
    (act : m α) : m (α × SavedState)
```

**Behavior**:
1. If `reusableResult?` is `some (val, state)`: It restores the `SavedState` (including heartbeats) and returns `val`.
2. If `reusableResult?` is `none`: It executes `act`, captures the resulting state, and returns both.

**Sources**: [src/Lean/CoreM.lean:389-400]()

---

## Incremental Tactic Elaboration

Tactic sequences (`by tac1; tac2`) are a primary beneficiary of incrementality. The system processes them in `evalSepTactics`.

### The Three-Promise Pattern
Each tactic step creates three promises to enable fine-grained reporting and reuse:
1. **`finished`**: Resolved when the tactic finishes execution.
2. **`inner`**: Passed *into* the tactic for nested incrementality (e.g., inside a `focus` or `·` block).
3. **`next`**: Used as the context for the *remainder* of the tactic script.

**Diagram: Tactic Sequence Snapshot Chain**
```mermaid
graph LR
    subgraph "Step 1: tac1"
        Inner1["inner (Promise)"]
        Finish1["finished (Promise)"]
        Next1["next (Promise)"]
    end

    subgraph "Step 2: tac2"
        Inner2["inner (Promise)"]
        Finish2["finished (Promise)"]
        Next2["next (Promise)"]
    end

    Next1 -->|Context for| Inner2
    Next1 -->|Context for| Finish2
    Next1 -->|Context for| Next2
```
**Sources**: [src/Lean/Elab/Tactic/BuiltinTactic.lean:51-115]()

---

## Marking Incremental Elaborators

Not all elaborators are safe for incremental reuse. Developers must explicitly opt-in using attributes.

### The Incremental Attribute
Elaborators (tactics or commands) must be marked with `@[incremental]` or `@[builtin_incremental]`.

```lean
builtin_initialize incrementalAttr : TagAttribute ←
  registerTagAttribute `incremental "Marks an elaborator as supporting incremental elaboration."
```

If an elaborator is *not* marked, the `SnapshotBundle` is unset before execution to prevent accidental reuse of stale state.

**Sources**: [src/Lean/Elab/Term.lean:37-40](), [src/Lean/Elab/Term.lean:59-62]()

### Examples of Incremental Tactics
- `with_annotate_state`: [src/Lean/Elab/Tactic/BuiltinTactic.lean:23]()
- `focus`: [src/Lean/Elab/Tactic/BuiltinTactic.lean:171]()
- `·` (cdot): [src/Lean/Language/Lean.lean:118-127]()

---

## Implementation Details

### Heartbeat Accounting
To maintain consistency in resource limits (e.g., `maxHeartbeats`), the system tracks "passed heartbeats" in `SavedState`. When a snapshot is reused, Lean adds the saved heartbeats back to the current counter using `IO.addHeartbeats`.

**Sources**: [src/Lean/CoreM.lean:366-370](), [src/Lean/CoreM.lean:395-397]()

### Incremental Parsing
Incremental parsing ensures that we don't re-parse the entire file on every keystroke. Because of backtracking in the Lean grammar (especially with docstrings), the system conservatively reparses from **two commands** before the edit location.

**Sources**: [src/Lean/Language/Lean.lean:21-78]()

### Async Environment Branches
The environment supports branching via `addConstAsync`. This allows multiple declarations to be elaborated concurrently. Incremental compilation interacts with this by allowing a "main" branch to proceed while "async" branches fulfill their promises in the background.

**Sources**: [src/Lean/Environment.lean:33-73]()

---

## Summary of Key Entities

| Entity | Role |
|--------|------|
| `Lean.Language.SnapshotTree` | The tree structure representing the full incremental state of a file. |
| `Lean.Elab.Term.withNarrowedTacticReuse` | Utility to narrow the reuse context to a specific syntax subtree. |
| `Lean.Server.FileWorker` | Manages the chain of tasks and snapshots for a specific file in the LSP. |
| `Lean.Core.SavedState` | Captures the `Environment`, `MessageLog`, and `InfoTree` for restoration. |

**Sources**: [src/Lean/Language/Basic.lean:45-55](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:73-77](), [src/Lean/Server/FileWorker.lean:38-48](), [src/Lean/CoreM.lean:366-374]()

---

# Page: Metaprogramming Infrastructure

# Metaprogramming Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



The metaprogramming infrastructure provides the foundational machinery for manipulating and reasoning about Lean expressions programmatically. This layer sits between the core kernel and the elaboration system, providing essential services for type checking, unification, type class resolution, and expression reduction. The central component is the `MetaM` monad, which provides stateful access to metavariables, local contexts, and caching mechanisms.

For information about how this infrastructure is used during elaboration, see [Elaboration Pipeline](#2.3). For details about the tactics that build on this infrastructure, see [Proof Automation and Tactics](#4).

## Purpose and Scope

This infrastructure enables:
- **Type inference**: Computing the type of any well-formed expression.
- **Expression reduction**: Reducing expressions to weak head normal form (WHNF).
- **Definitional equality**: Checking whether two expressions are definitionally equal, possibly assigning metavariables.
- **Type class synthesis**: Automatically finding type class instances using tabled resolution.
- **Metavariable management**: Creating, assigning, and tracking unification variables.
- **Context management**: Maintaining local contexts of free variables and type class instances.

The infrastructure is designed to support interactive elaboration, where typing constraints are solved incrementally and type class instances are synthesized on demand.

## MetaM Monad Architecture

```mermaid
graph TB
    subgraph "Monad Hierarchy"
        IO["IO Monad<br/>Basic IO operations"]
        CoreM["CoreM Monad<br/>Environment, MessageLog, NameGen"]
        MetaM["MetaM Monad<br/>+ MetavarContext<br/>+ LocalContext<br/>+ Caches"]
        TermElabM["TermElabM<br/>+ Synthetic MVars<br/>+ Info Trees"]
        CommandElabM["CommandElabM<br/>+ Command State<br/>+ Scopes"]
        TacticM["TacticM<br/>+ Goal Management"]
    end
    
    subgraph "MetaM Components"
        Context["Context<br/>Config, LCtx, LocalInstances"]
        State["State<br/>MCtx, Cache, Postponed"]
        Config["Config<br/>Transparency, Beta/Zeta/Iota"]
    end
    
    IO --> CoreM
    CoreM --> MetaM
    MetaM --> TermElabM
    MetaM --> CommandElabM
    TermElabM --> TacticM
    
    MetaM -.uses.-> Context
    MetaM -.uses.-> State
    Context -.contains.-> Config
```

**MetaM Monad Design**

Sources: [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Meta/Basic.lean:560-611]()

The `MetaM` monad is the primary environment for metaprogramming. It is built on top of `CoreM` and adds state for metavariables and local contexts.
- **Context**: Read-only configuration including `TransparencyMode`, `LocalContext`, and `LocalInstances` [src/Lean/Meta/Basic.lean:460-517]().
- **State**: Mutable state containing the `MetavarContext`, caches for `whnf` and `inferType`, and postponed constraints [src/Lean/Meta/Basic.lean:434-442]().
- **Config**: Fine-grained control over reduction and unification behavior [src/Lean/Meta/Basic.lean:106-192]().

For details, see [MetaM Monad and Core Operations](#3.1).

## Core Operations

```mermaid
graph LR
    subgraph "MetaM Core Operations"
        inferType["inferType<br/>Lean.Meta.inferType"]
        whnf["whnf<br/>Lean.Meta.whnf"]
        isDefEq["isDefEq<br/>Lean.Meta.isExprDefEqAux"]
        synthInstance["synthInstance<br/>Lean.Meta.synthInstance"]
    end
    
    subgraph "State Components"
        MCtx["MetavarContext<br/>mctx: MetavarContext"]
        LCtx["LocalContext<br/>lctx: LocalContext"]
        Cache["Caches<br/>inferType, whnf, isDefEq"]
    end
    
    subgraph "Context Components"
        Transparency["TransparencyMode<br/>config.transparency"]
        LocalInsts["LocalInstances<br/>localInstances"]
    end
    
    inferType --> Cache
    whnf --> Cache
    isDefEq --> Cache
    
    inferType -.reads.-> MCtx
    inferType -.reads.-> LCtx
    
    whnf -.uses.-> Transparency
    whnf -.may assign.-> MCtx
    
    isDefEq -.uses.-> whnf
    isDefEq -.uses.-> inferType
    isDefEq -.assigns.-> MCtx
    
    synthInstance -.uses.-> isDefEq
    synthInstance -.uses.-> LocalInsts
    synthInstance -.creates.-> MCtx
```

**Core MetaM Operations and Dependencies**

Sources: [src/Lean/Meta/Basic.lean:22-26](), [src/Lean/Meta/WHNF.lean:89-117](), [src/Lean/Meta/ExprDefEq.lean:129-160](), [src/Lean/Meta/SynthInstance.lean:186-210]()

### Type Inference and WHNF

Type inference (`inferType`) computes the type of an expression by traversing its structure and looking up constants in the environment. Weak Head Normal Form (`whnf`) reduces expressions to a form where the head is a constant, constructor, or lambda that cannot be further reduced under the current `TransparencyMode` [src/Lean/Meta/WHNF.lean:375-500]().

For details, see [Type Inference and WHNF](#3.2).

### Definitional Equality

The `isDefEq` operation implements Lean's unification algorithm. It checks if two terms are equivalent modulo the conversion rules of the logic. It handles metavariable assignment, higher-order pattern unification, and approximations like `foApprox` (first-order) or `ctxApprox` [src/Lean/Meta/Basic.lean:106-140]().

For details, see [Definitional Equality](#3.3).

### Type Class Resolution

The `synthInstance` system uses tabled resolution to synthesize terms for type class goals. It maintains a `generatorStack` and `resumeStack` to efficiently explore the search space and handle diamond inheritance [src/Lean/Meta/SynthInstance.lean:186-192]().

For details, see [Type Class Resolution](#3.4).

## Environment and Metavariable Context

### Environment and Module System

The `Environment` stores all globally visible declarations, including definitions, theorems, and axioms. It manages the mapping from `Name` to `ConstantInfo` and handles module imports and extensions [src/Lean/Meta/Basic.lean:89-103]().

For details, see [Environment and Module System](#3.5).

### Metavariable Context

The `MetavarContext` manages metavariables (`MVarId`), which represent "holes" in expressions. It tracks their declarations (type and local context) and assignments [src/Lean/MetavarContext.lean:21-155](). It supports "delayed assignments" to handle abstraction over free variables [src/Lean/MetavarContext.lean:132-146]().

For details, see [Metavariable Context](#3.6).

## Transparency and Reduction Control

Sources: [src/Init/MetaTypes.lean:27-133](), [src/Lean/Meta/Basic.lean:36-43]()

`TransparencyMode` determines which constants `whnf` and `isDefEq` are allowed to unfold. This hierarchy prevents performance bottlenecks in speculative proof automation:

| Mode | Description | Typical Usage |
| :--- | :--- | :--- |
| `.reducible` | Only unfolds `[reducible]` definitions. | `simp` indexing, TC resolution. |
| `.instances` | Unfolds `[reducible]` and `[instance_reducible]`. | Type class synthesis. |
| `.implicit` | Unfolds `[reducible]`, `[instance_reducible]`, and `[implicit_reducible]`. | Unifying implicit arguments. |
| `.default` | Unfolds everything except `[irreducible]`. | Elaboration of user terms. |
| `.all` | Unfolds everything, including `[irreducible]`. | Kernel type checking. |

Sources: [src/Init/MetaTypes.lean:113-133](), [src/Lean/Meta/Basic.lean:161-163]()

## Local Context and Instances

The `LocalContext` tracks free variables (`FVarId`) available in the current scope [src/Lean/LocalContext.lean:11-20](). Each entry stores the variable's name, type, and binder information. `LocalInstances` specifically tracks which of these free variables are available for type class synthesis [src/Lean/Meta/Basic.lean:460-517]().

Sources: [src/Lean/LocalContext.lean:11-20](), [src/Lean/Meta/Basic.lean:468-472]()

---

# Page: MetaM Monad and Core Operations

# MetaM Monad and Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta.lean](src/Lean/Meta.lean)
- [src/Lean/Meta/AppBuilder.lean](src/Lean/Meta/AppBuilder.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/HaveTelescope.lean](src/Lean/Meta/HaveTelescope.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/MonadSimp.lean](src/Lean/Meta/MonadSimp.lean)
- [src/Lean/Meta/Sym/Simp.lean](src/Lean/Meta/Sym/Simp.lean)
- [src/Lean/Meta/Sym/Simp/App.lean](src/Lean/Meta/Sym/Simp/App.lean)
- [src/Lean/Meta/Sym/Simp/CongrInfo.lean](src/Lean/Meta/Sym/Simp/CongrInfo.lean)
- [src/Lean/Meta/Sym/Simp/ControlFlow.lean](src/Lean/Meta/Sym/Simp/ControlFlow.lean)
- [src/Lean/Meta/Sym/Simp/Debug.lean](src/Lean/Meta/Sym/Simp/Debug.lean)
- [src/Lean/Meta/Sym/Simp/DiscrTree.lean](src/Lean/Meta/Sym/Simp/DiscrTree.lean)
- [src/Lean/Meta/Sym/Simp/Forall.lean](src/Lean/Meta/Sym/Simp/Forall.lean)
- [src/Lean/Meta/Sym/Simp/Goal.lean](src/Lean/Meta/Sym/Simp/Goal.lean)
- [src/Lean/Meta/Sym/Simp/Have.lean](src/Lean/Meta/Sym/Simp/Have.lean)
- [src/Lean/Meta/Sym/Simp/Lambda.lean](src/Lean/Meta/Sym/Simp/Lambda.lean)
- [src/Lean/Meta/Sym/Simp/Main.lean](src/Lean/Meta/Sym/Simp/Main.lean)
- [src/Lean/Meta/Sym/Simp/Result.lean](src/Lean/Meta/Sym/Simp/Result.lean)
- [src/Lean/Meta/Sym/Simp/SimpM.lean](src/Lean/Meta/Sym/Simp/SimpM.lean)
- [src/Lean/Meta/Sym/Simp/Simproc.lean](src/Lean/Meta/Sym/Simp/Simproc.lean)
- [src/Lean/Meta/Sym/Simp/Telescope.lean](src/Lean/Meta/Sym/Simp/Telescope.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Inv.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Inv.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/EvalNum.lean](src/Lean/Meta/Tactic/Grind/Arith/EvalNum.lean)
- [src/Lean/Meta/Tactic/Simp/Arith.lean](src/Lean/Meta/Tactic/Simp/Arith.lean)
- [src/Lean/Meta/Tactic/Simp/Arith/Int/Basic.lean](src/Lean/Meta/Tactic/Simp/Arith/Int/Basic.lean)
- [src/Lean/Meta/Tactic/Simp/Arith/Int/Simp.lean](src/Lean/Meta/Tactic/Simp/Arith/Int/Simp.lean)
- [src/Lean/Meta/Tactic/Simp/Arith/Nat/Basic.lean](src/Lean/Meta/Tactic/Simp/Arith/Nat/Basic.lean)
- [src/Lean/Meta/Tactic/Simp/Arith/Nat/Simp.lean](src/Lean/Meta/Tactic/Simp/Arith/Nat/Simp.lean)
- [src/Lean/Meta/Tactic/Simp/Arith/Util.lean](src/Lean/Meta/Tactic/Simp/Arith/Util.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [tests/bench/sym/add_sub_cancel.lean](tests/bench/sym/add_sub_cancel.lean)
- [tests/bench/sym/meta_simp_1.lean](tests/bench/sym/meta_simp_1.lean)
- [tests/bench/sym/meta_simp_2.lean](tests/bench/sym/meta_simp_2.lean)
- [tests/bench/sym/meta_simp_4.lean](tests/bench/sym/meta_simp_4.lean)
- [tests/bench/sym/shallow_add_sub_cancel.lean](tests/bench/sym/shallow_add_sub_cancel.lean)
- [tests/bench/sym/shallow_add_sub_cancel_grind.lean](tests/bench/sym/shallow_add_sub_cancel_grind.lean)
- [tests/bench/sym/simp_1.lean](tests/bench/sym/simp_1.lean)
- [tests/bench/sym/simp_2.lean](tests/bench/sym/simp_2.lean)
- [tests/bench/sym/simp_3.lean](tests/bench/sym/simp_3.lean)
- [tests/bench/sym/simp_4.lean](tests/bench/sym/simp_4.lean)
- [tests/elab/grind_13572.lean](tests/elab/grind_13572.lean)
- [tests/elab/grind_13573.lean](tests/elab/grind_13573.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/simp_arith_nonlinear_parent.lean](tests/elab/simp_arith_nonlinear_parent.lean)
- [tests/elab/sym_proj_issue.lean](tests/elab/sym_proj_issue.lean)
- [tests/elab/sym_simp_3.lean](tests/elab/sym_simp_3.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



## Purpose and Scope

The `MetaM` monad is the foundational metaprogramming monad in Lean 4 that provides core type-level operations for elaboration, tactics, and the compiler. It extends `CoreM` with a local context for managing free variables, a metavariable context for unification, and caching infrastructure for performance-critical operations.

This page covers the architecture of `MetaM`, its context and state structures, and provides an overview of the core operations. For detailed algorithms, see: [3.2 Type Inference and WHNF](), [3.3 Definitional Equality](), [3.4 Type Class Resolution](), and [3.6 Metavariable Context]().

## Monad Hierarchy

`MetaM` sits in the middle of Lean's monad hierarchy, building on `CoreM` and providing services to elaboration and tactic monads.

```mermaid
graph TB
    IO["IO<br/>Base effects"]
    CoreM["CoreM<br/>Environment + MessageLog"]
    MetaM["MetaM<br/>+ MetavarContext<br/>+ LocalContext<br/>+ Caches"]
    TermElabM["TermElabM<br/>+ Synthetic MVars<br/>+ Info Trees"]
    CommandElabM["CommandElabM<br/>+ Command State"]
    TacticM["TacticM<br/>+ Goal Management"]
    
    IO --> CoreM
    CoreM --> MetaM
    MetaM --> TermElabM
    MetaM --> CommandElabM
    TermElabM --> TacticM
    
    style MetaM stroke-dasharray: 5 5
```

Sources: [src/Lean/Meta/Basic.lean:560-579]()

## MetaM Definition

`MetaM` is defined as a reader-state monad stack over `CoreM`:

```lean
abbrev MetaM := ReaderT Context $ StateRefT State CoreM
```

This gives `MetaM` access to:
- **Reader (Context)**: Immutable configuration including local context, transparency settings, and local instances.
- **State**: Mutable state including metavariable context, caches, and postponed universe constraints.
- **CoreM**: Environment access, message logging, and name generation.

Sources: [src/Lean/Meta/Basic.lean:560-562]()

## Context Structure

The `Meta.Context` provides immutable configuration for `MetaM` operations:

```mermaid
graph LR
    subgraph "Meta_Context"
        config["Config<br/>Transparency, reduction flags"]
        lctx["LocalContext<br/>Free variables in scope"]
        localInsts["LocalInstances<br/>Type class instances"]
        zetaDeltaSet["FVarIdSet<br/>Selective zeta reduction"]
        canUnfold["Option predicate<br/>Custom unfold control"]
    end
    
    config --> TransparencyMode["TransparencyMode<br/>.all | .default | .reducible | .instances"]
    lctx --> FVars["Free variables<br/>with types/values"]
    localInsts --> TCInstances["Array LocalInstance<br/>className + fvar"]
```

Sources: [src/Lean/Meta/Basic.lean:460-517]()

### Key Context Fields

| Field | Type | Purpose |
|-------|------|---------|
| `keyedConfig` | `ConfigWithKey` | Reduction and unification configuration with cache key. |
| `lctx` | `LocalContext` | Free variables currently in scope. |
| `localInstances` | `LocalInstances` | Type class instances available for synthesis. |
| `trackZetaDelta` | `Bool` | Track which let-decls were unfolded (for analysis). |
| `zetaDeltaSet` | `FVarIdSet` | Specific let-decls to unfold when `zetaDelta := false`. |
| `defEqCtx?` | `Option DefEqContext` | Context for postponed universe constraints. |
| `synthPendingDepth` | `Nat` | Nesting depth of type class resolution. |
| `canUnfold?` | `Option (ConstantInfo → MetaM Bool)` | Custom predicate to control constant unfolding. |

Sources: [src/Lean/Meta/Basic.lean:460-517]()

## Configuration Structure

The `Meta.Config` structure controls the behavior of core operations like `isDefEq` and `whnf`. It includes specific flags for higher-order unification approximations and reduction strategies.

Sources: [src/Lean/Meta/Basic.lean:106-192]()

### Unification Approximation Flags

These flags control how `isDefEq` handles higher-order unification problems:

| Flag | Purpose |
|------|---------|
| `foApprox` | Use first-order approximation when arguments aren't free variables. |
| `ctxApprox` | Relax context restrictions by creating auxiliary metavariables. |
| `quasiPatternApprox` | Ignore condition that arguments must not be in the metavariable context. |
| `constApprox` | Solve `?m t =?= c` using `?m := fun _ => c`. |
| `offsetCnstrs` | Support offset constraints like `?x + 1 =?= e`. |

Sources: [src/Lean/Meta/Basic.lean:106-157]()

### Reduction Flags

| Flag | Controls | Example |
|------|----------|---------|
| `beta` | Beta reduction | `(fun x => t[x]) a` → `t[a]` |
| `zeta` | Let expansion | `let x := v; e[x]` → `e[v]` |
| `iota` | Recursor reduction | `Nat.rec ... Nat.zero` → base case |
| `proj` | Projection reduction | `s.i` where `s` is a constructor |

Sources: [src/Lean/Meta/Basic.lean:172-191]()

## State Structure

The `Meta.State` holds mutable state modified during `MetaM` computations:

```mermaid
graph TB
    subgraph "Meta_State"
        mctx["MetavarContext<br/>Metavariable declarations + assignments"]
        cache["Cache<br/>inferType, whnf, isDefEq, synthInstance"]
        postponed["PersistentArray PostponedEntry<br/>Universe constraints"]
        zetaDelta["FVarIdSet<br/>Tracked zeta-delta expansions"]
        diag["Diagnostics<br/>Unfold counters, instance usage"]
    end
    
    mctx --> mvars["Expr metavariables"]
    mctx --> lmvars["Level metavariables"]
    cache --> inferCache["InferTypeCache"]
    cache --> whnfCache["WhnfCache"]
    cache --> defeqCache["DefEqCache"]
    cache --> synthCache["SynthInstanceCache"]
```

Sources: [src/Lean/Meta/Basic.lean:434-442]()

### State Fields

| Field | Type | Purpose |
|-------|------|---------|
| `mctx` | `MetavarContext` | Manages metavariable declarations, assignments, and delayed assignments. |
| `cache` | `Cache` | Caches results of expensive operations to avoid recomputation. |
| `zetaDeltaFVarIds` | `FVarIdSet` | Tracks which let-bound variables were unfolded (when `trackZetaDelta := true`). |
| `postponed` | `PersistentArray PostponedEntry` | Universe level constraints that couldn't be solved immediately. |
| `diag` | `Diagnostics` | Performance diagnostics: unfold counts, instance usage, etc. |

Sources: [src/Lean/Meta/Basic.lean:434-442]()

## Cache System

The cache system in `MetaM` is critical for performance, avoiding repeated computation of expensive operations. It uses configuration-aware keys to ensure cached results are valid for the current transparency and reduction settings.

```mermaid
graph LR
    subgraph "Meta_Cache"
        inferType["InferTypeCache<br/>Expr → Expr"]
        funInfo["FunInfoCache<br/>Function parameter info"]
        synthInstance["SynthInstanceCache<br/>Type → Instance"]
        whnf["WhnfCache<br/>Expr → Expr"]
        defEqTrans["DefEqCache (transient)<br/>Reset frequently"]
        defEqPerm["DefEqCache (permanent)<br/>No mvars, standard config"]
    end
    
    inferType --> ExprConfigKey["ExprConfigCacheKey<br/>(expr, configKey)"]
    whnf --> ExprConfigKey
    defEqPerm --> DefEqKey["DefEqCacheKey<br/>(lhs, rhs, configKey)"]
    defEqTrans --> DefEqKey
```

Sources: [src/Lean/Meta/Basic.lean:382-390]()

### Cache Key Structures

*   **ExprConfigCacheKey**: Used for `inferType` and `whnf` caches. It combines the expression with a `UInt64` key representing the current `TransparencyMode` and reduction flags. [src/Lean/Meta/Basic.lean:345-351]()
*   **DefEqCacheKey**: Used for `isDefEq` caching. It contains two expressions and the configuration key. The expressions are ordered to ensure `(a, b)` and `(b, a)` hit the same cache entry. [src/Lean/Meta/Basic.lean:353-363]()

## Core Operations Overview

`MetaM` provides four fundamental operations that are extensively used throughout Lean:

| Operation | Purpose |
|-----------|---------|
| `whnf` | Reduce an expression to Weak Head Normal Form. [src/Lean/Meta/Basic.lean:767]() |
| `inferType` | Infer the type of a given expression. [src/Lean/Meta/Basic.lean:821]() |
| `isDefEq` | Check if two expressions are definitionally equal (performing unification). [src/Lean/Meta/Basic.lean:822]() |
| `synthInstance` | Synthesize a type class instance for a given type. [src/Lean/Meta/Basic.lean:824]() |

### Implementation Pointers

*   **Definitional Equality**: The core unification logic is in `isExprDefEqAux`, which handles metavariable assignment and reduction. [src/Lean/Meta/ExprDefEq.lean:129-156]()
*   **WHNF**: Reduction logic in `whnfCore` and `whnf` handles projection reduction, recursors, and delta-unfolding based on transparency. [src/Lean/Meta/WHNF.lean:23-31]()
*   **Type Class Resolution**: The `SynthInstance` module implements tabled resolution to find instances in the environment and local context. [src/Lean/Meta/SynthInstance.lean:35-59]()

## Metavariable Management

`MetaM` provides operations for creating and managing metavariables, which are placeholders for terms or types to be determined later via unification.

| Function | Purpose |
|----------|---------|
| `mkFreshExprMVar` | Create a new expression metavariable in the current local context. [src/Lean/Meta/Basic.lean:839]() |
| `mkFreshTypeMVar` | Create a metavariable of type `Sort ?u`. [src/Lean/Meta/Basic.lean:852]() |
| `assignExprMVar` | Assign a term to a metavariable ID. [src/Lean/Meta/Basic.lean:884]() |
| `instantiateMVars` | Replace assigned metavariables in an expression with their values. [src/Lean/Meta/Basic.lean:944]() |

Sources: [src/Lean/Meta/Basic.lean:839-944]()

## Transparency Control

Transparency determines which definitions (constants) can be unfolded during reduction and unification. The levels form a lattice controlled by `TransparencyMode`.

| Mode | Behavior |
|------|----------|
| `.all` | Unfolds all constants, including `@[irreducible]`. |
| `.default` | Unfolds all constants except `@[irreducible]`. |
| `.reducible` | Only unfolds constants tagged with `@[reducible]`. |
| `.instances` | Unfolds `@[reducible]` and `@[instance_reducible]` constants. |
| `.implicit` | Unfolds `@[reducible]`, `@[instance_reducible]`, and `@[implicit_reducible]`. |

Sources: [src/Init/MetaTypes.lean:113-133](), [src/Lean/Meta/Basic.lean:36-43]()

## State Backtracking

`MetaM` supports backtracking via `SavedState`, which captures the `MetavarContext` and other non-cache mutable fields.

```lean
structure SavedState where
  core   : Core.SavedState
  meta   : State
```

The `restore` operation resets the metavariable assignments and postponed constraints to the saved point, but **does not** clear the caches. This ensures that work done during a failed speculative branch (like a type check) is preserved if the same terms are encountered again.

Sources: [src/Lean/Meta/Basic.lean:584-604]()

---

# Page: Type Inference and WHNF

# Type Inference and WHNF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Linter/TacticTypeCheck.lean](src/Lean/Linter/TacticTypeCheck.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/Check.lean](src/Lean/Meta/Check.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/InferType.lean](src/Lean/Meta/InferType.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/Sym/InferType.lean](src/Lean/Meta/Sym/InferType.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/linterTacticCheckInstances.lean](tests/elab/linterTacticCheckInstances.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab/typeCheckNote.lean](tests/elab/typeCheckNote.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



## Purpose and Scope

This page documents two of the four core operations provided by the `MetaM` monad: **type inference** (`inferType`) and **weak head normal form reduction** (`whnf`). These operations are fundamental building blocks used throughout Lean's elaboration, tactic execution, and definitional equality checking. For information about the other two core operations (definitional equality and type class resolution), see [Definitional Equality](#3.3) and [Type Class Resolution](#3.4). For the overall structure of the `MetaM` monad, see [MetaM Monad and Core Operations](#3.1).

**Sources:** [src/Lean/Meta/Basic.lean:21-29]()

## Overview

Type inference and WHNF reduction are mutually recursive operations that work together to analyze and normalize expressions. They are packed into the `MetaM` monad [src/Lean/Meta/Basic.lean:28-28]().

```mermaid
graph TB
    subgraph "MetaM Core Operations"
        inferType["inferType<br/>Expr → MetaM Expr"]
        whnf["whnf<br/>Expr → MetaM Expr"]
        isDefEq["isDefEq<br/>(uses inferType & whnf)"]
        synthInstance["synthInstance<br/>(uses inferType & whnf)"]
    end
    
    subgraph "Support Systems"
        Config["Config<br/>• transparency<br/>• beta, iota, zeta<br/>• proj reduction"]
        Cache["Cache<br/>• InferTypeCache<br/>• WhnfCache"]
        LocalContext["LocalContext<br/>Free variable types"]
    end
    
    inferType -->|"may call"| whnf
    whnf -->|"may call"| inferType
    isDefEq -->|"uses"| inferType
    isDefEq -->|"uses"| whnf
    synthInstance -->|"uses"| inferType
    synthInstance -->|"uses"| whnf
    
    inferType -.->|"reads"| Config
    whnf -.->|"reads"| Config
    inferType -.->|"uses"| Cache
    whnf -.->|"uses"| Cache
    inferType -.->|"reads"| LocalContext
```

**Sources:** [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Meta/Basic.lean:106-190]()

## Type Inference

The `inferType` function computes the type of an expression. It is declared as an opaque function in the Meta base and implemented in `InferType.lean`.

### Key Characteristics

**Not Full Type Checking:** `inferType` is explicitly **not** a general type checker. It only examines the subterms necessary to determine an expression's type. If `inferType` succeeds, it does **not** guarantee the term is type-correct [src/Lean/Meta/Basic.lean:149-155]().

**Examples of Success on Incorrect Terms:**
- `@id.{1} Bool Nat.zero` has type `Bool` (inferred correctly), but is type-incorrect because `Nat.zero` doesn't have type `Bool`.
- `let x : Int := Nat.zero; true` has type `Bool` (inferred correctly), but is type-incorrect because the let-binding is invalid.

**Sources:** [src/Lean/Meta/Basic.lean:149-155](), [src/Lean/Meta/Basic.lean:106-118]()

### Type Inference Cache

Type inference results are cached to improve performance. The cache is managed within the `Meta.State` and uses keys that incorporate both the expression and the current configuration to ensure correctness under different transparency modes [src/Lean/Meta/Basic.lean:106-190]().

**Sources:** [src/Lean/Meta/Basic.lean:106-190]()

## Weak Head Normal Form

The `whnf` function reduces an expression to **weak head normal form**, where the "head" (outermost part) of the expression is fully reduced, but subexpressions may remain unreduced.

### WHNF Definition

An expression is in WHNF when the head cannot be reduced further using the current transparency and reduction settings. For example, `(fun x => x + 1) 5` reduces to `5 + 1` in WHNF. The head application is reduced, but `5 + 1` itself is not further reduced [src/Lean/Meta/Basic.lean:174-175]().

**Sources:** [src/Lean/Meta/Basic.lean:174-175]()

### Reduction Pipeline

The reduction process involves several mutually recursive steps, primarily handled by `whnfCore` and `whnf` [src/Lean/Meta/WHNF.lean:375-405]().

```mermaid
graph TB
    whnf["whnf(e)"]
    whnfCore["whnfCore<br/>Core reduction"]
    
    subgraph "Easy Cases (Immediate Return)"
        forall["forallE: return as-is"]
        lam["lam: return as-is"]
        sort["sort: return as-is"]
        lit["lit: return as-is"]
    end
    
    subgraph "Processing Steps"
        fvar["fvar: maybe unfold let-decl"]
        mvar["mvar: instantiate if assigned"]
        letE["letE: zeta reduction"]
        app["app: beta, delta, iota"]
        proj["proj: projection reduction"]
    end
    
    whnf --> whnfCore
    whnfCore --> forall
    whnfCore --> lam
    whnfCore --> sort
    whnfCore --> lit
    whnfCore --> fvar
    whnfCore --> mvar
    whnfCore --> letE
    whnfCore --> app
    whnfCore --> proj
```

**Sources:** [src/Lean/Meta/WHNF.lean:375-405](), [src/Lean/Meta/Basic.lean:172-176]()

## Reduction Modes

The `Config` structure controls which reduction rules are applied during `whnf` [src/Lean/Meta/Basic.lean:106-190]():

| Reduction Mode | Config Field | Description | Default |
|---------------|--------------|-------------|---------|
| **Beta** | `beta : Bool` | Reduces `(fun x => t[x]) a` to `t[a]` | `true` |
| **Iota** | `iota : Bool` | Reduces recursor/matcher applications | `true` |
| **Zeta** | `zeta : Bool` | Reduces `let x := v; e[x]` to `e[v]` | `true` |
| **Projection** | `proj : ProjReductionKind` | Controls projection reduction | `.yes` |

**Sources:** [src/Lean/Meta/Basic.lean:156-176]()

### Zeta Reduction

Zeta reduction unfolds `let` expressions.
- `zeta`: Reduces local `let` expressions in terms [src/Lean/Meta/Basic.lean:172-175]().
- `zetaDelta`: Reduces free variables that have let-declarations in the `LocalContext` [src/Lean/Meta/Tactic/Simp/Main.lean:142-143]().

**Sources:** [src/Lean/Meta/Basic.lean:172-175](), [src/Lean/Meta/Tactic/Simp/Main.lean:140-148]()

### Projection Reduction

Projection reduction handles structure field access. The `ProjReductionKind` enum controls whether and how `whnf` is applied to the major premise [src/Lean/Meta/Basic.lean:52-75]().

```mermaid
graph TB
    ProjReductionKind["ProjReductionKind"]
    
    subgraph "Reduction Strategies"
        no["no<br/>Don't reduce projections"]
        yes["yes<br/>Use whnfCore on major"]
        yesWithDelta["yesWithDelta<br/>Use whnf on major"]
        yesWithDeltaI["yesWithDeltaI<br/>Use whnfAtMostI on major"]
    end
    
    ProjReductionKind --> no
    ProjReductionKind --> yes
    ProjReductionKind --> yesWithDelta
    ProjReductionKind --> yesWithDeltaI
    
    note1["yes: whnfCore (no delta)"]
    note2["yesWithDelta: whnf (full delta)"]
    note3["yesWithDeltaI: whnfAtMostI (transparency instances)"]
    
    yes -.-> note1
    yesWithDelta -.-> note2
    yesWithDeltaI -.-> note3
```

The `yesWithDeltaI` mode is specifically used to prevent expensive defeq checks when unifying type class operations [src/Lean/Meta/Basic.lean:66-74]().

**Sources:** [src/Lean/Meta/Basic.lean:52-75]()

## Transparency Modes

The `TransparencyMode` controls which definitions can be unfolded [src/Init/MetaTypes.lean:113-133]().

| Level | Description |
|-------|-------------|
| **`all`** | Unfolds all constants, including `@[irreducible]` [src/Init/MetaTypes.lean:115-115](). |
| **`default`** | Unfolds non-irreducible constants [src/Init/MetaTypes.lean:116-118](). |
| **`instances`** | Unfolds `@[reducible]` and `@[instance_reducible]` [src/Init/MetaTypes.lean:123-125](). |
| **`reducible`** | Only unfolds `@[reducible]` constants [src/Init/MetaTypes.lean:119-122](). |
| **`implicit`** | Unfolds `reducible`, `instances`, and `[implicit_reducible]` [src/Init/MetaTypes.lean:128-132](). |

**Sources:** [src/Init/MetaTypes.lean:113-133](), [src/Lean/Meta/Basic.lean:36-42]()

## Special Reduction Cases

### Smart Unfolding

Smart unfolding is an optimization for functions defined by structural recursion. Lean generates an auxiliary `_sunfold` definition that is more efficient to reduce during `whnf` [src/Lean/Meta/WHNF.lean:48-59]().

**Sources:** [src/Lean/Meta/WHNF.lean:48-59]()

### Recursor Reduction

Recursors are reduced when applied to constructors. 
- **K-Reduction:** For inductives with K (proof irrelevance), the major premise may be converted to a constructor form even if it is not one [src/Lean/Meta/WHNF.lean:138-160]().
- **Well-Founded Recursion:** Handled via specialized logic to ensure termination and correct unfolding of accessibility proofs.

**Sources:** [src/Lean/Meta/WHNF.lean:138-160](), [src/Lean/Meta/WHNF.lean:206-224]()

### Matcher Reduction

Pattern matching expressions compiled to matchers are reduced by `reduceMatcher?`. This function identifies the matcher, reduces discriminants, and selects the appropriate alternative [src/Lean/Meta/WHNF.lean:14-15]().

**Sources:** [src/Lean/Meta/WHNF.lean:14-15](), [src/Lean/Meta/WHNF.lean:528-553]()

## Interaction with Other MetaM Operations

### With Definitional Equality

`isDefEq` calls `whnf` to normalize expressions before comparing them [src/Lean/Meta/ExprDefEq.lean:10-10](). It also uses `inferType` to check type compatibility, especially during proof irrelevance checks [src/Lean/Meta/ExprDefEq.lean:144-145]().

**Sources:** [src/Lean/Meta/ExprDefEq.lean:10-10](), [src/Lean/Meta/ExprDefEq.lean:144-145]()

### With Type Class Resolution

Type class resolution (`synthInstance`) uses `inferType` to determine the target type and `whnf` to expose the head of the type class application [src/Lean/Meta/SynthInstance.lean:202-241]().

**Sources:** [src/Lean/Meta/SynthInstance.lean:202-241]()

### With Simplifier

The `simp` tactic uses `whnf` and `inferType` extensively. For instance, `unfoldDefinitionAny?` uses `unfoldDefinition?` which relies on transparency settings to determine if a constant can be reduced [src/Lean/Meta/Tactic/Simp/Main.lean:70-75]().

**Sources:** [src/Lean/Meta/Tactic/Simp/Main.lean:70-75](), [src/Lean/Meta/Tactic/Simp/Main.lean:110-113]()

---

# Page: Definitional Equality

# Definitional Equality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



## Purpose and Scope

This page describes the definitional equality checking system in Lean 4, which determines when two expressions are considered equal by definition. Definitional equality is the core unification algorithm that powers type checking, elaboration, and type class resolution.

For information about weak head normal form reduction (WHNF) used by definitional equality, see [Type Inference and WHNF](#3.2). For type class resolution that builds on top of definitional equality, see [Type Class Resolution](#3.4).

## Overview

Definitional equality in Lean answers the question: "Are these two expressions equal by definition?" This is central to dependent type theory because it determines when types are considered the same. The main entry point is `isDefEq`, which not only checks equality but also performs unification by assigning metavariables.

Unlike simple syntactic equality, definitional equality:
- Reduces expressions to normal forms using `whnf` [src/Lean/Meta/Basic.lean:23-24]().
- Assigns metavariables to make expressions equal, managed by the `MetavarContext` [src/Lean/MetavarContext.lean:21-24]().
- Applies approximation heuristics when exact unification fails [src/Lean/Meta/Basic.lean:106-135]().
- Respects transparency settings for which definitions can be unfolded [src/Lean/Meta/Basic.lean:159-161]().

Sources: [src/Lean/Meta/Basic.lean:1-27](), [src/Lean/Meta/ExprDefEq.lean:1-50](), [src/Lean/MetavarContext.lean:21-24]()

## Core Components

The following diagram maps the high-level logic of definitional equality to the specific functions and structures in the Lean 4 codebase.

### System Architecture and Data Flow
Title: Definitional Equality Architecture
```mermaid
graph TB
    subgraph "Main Entry Points"
        isDefEq["isDefEq<br/>(isExprDefEqAux)"]
        isLevelDefEq["isLevelDefEqAux"]
    end
    
    subgraph "Reduction [src/Lean/Meta/WHNF.lean]"
        whnf["whnf"]
        whnfCore["whnfCore"]
        reduceBool["reduceBool/reduceNat"]
    end
    
    subgraph "Unification Cases [src/Lean/Meta/ExprDefEq.lean]"
        isDefEqArgs["isDefEqArgs<br/>Function applications"]
        isDefEqBinding["isDefEqBinding<br/>Binders (forall/lambda)"]
        isDefEqEta["isDefEqEta<br/>Eta expansion"]
        isDefEqEtaStruct["isDefEqEtaStruct<br/>Structure eta"]
    end
    
    subgraph "Assignment [src/Lean/MetavarContext.lean]"
        checkTypesAndAssign["checkTypesAndAssign"]
        CheckAssignment["CheckAssignment module"]
        mkLambdaFVarsWithLetDeps["mkLambdaFVarsWithLetDeps"]
    end
    
    subgraph "Caching [src/Lean/Meta/Basic.lean]"
        DefEqCache["DefEqCache"]
        DefEqCachePerm["defEqPerm<br/>(permanent)"]
        DefEqCacheTrans["defEqTrans<br/>(transient)"]
    end
    
    isDefEq --> whnf
    isDefEq --> isDefEqArgs
    isDefEq --> isDefEqBinding
    isDefEq --> isDefEqEta
    isDefEq --> isDefEqEtaStruct
    isDefEq --> checkTypesAndAssign
    
    checkTypesAndAssign --> CheckAssignment
    CheckAssignment --> mkLambdaFVarsWithLetDeps
    
    isDefEq --> DefEqCache
    DefEqCache --> DefEqCachePerm
    DefEqCache --> DefEqCacheTrans
    
    whnf --> whnfCore
    isDefEq --> reduceBool
```
Sources: [src/Lean/Meta/ExprDefEq.lean:100-820](), [src/Lean/Meta/Basic.lean:363-390](), [src/Lean/Meta/WHNF.lean:1-100]()

## Pattern Unification

When `isDefEq` encounters a constraint `?m a₁ ... aₙ =?= t` where `?m` is an unassigned metavariable, it attempts pattern unification. The ideal pattern case requires:

1. `a₁ ... aₙ` are pairwise distinct free variables that are not let-variables [src/Lean/Meta/Basic.lean:99-100]().
2. `a₁ ... aₙ` are not in the local context `C` of `?m` [src/Lean/Meta/Basic.lean:101]().
3. `t` only contains free variables in `C` and/or `{a₁, ..., aₙ}` [src/Lean/Meta/Basic.lean:102]().
4. For every metavariable `?m'@C'` in `t`, `C'` is a subprefix of `C` [src/Lean/Meta/Basic.lean:103]().
5. `?m` does not occur in `t` (occurs check) [src/Lean/Meta/Basic.lean:104]().

When these conditions hold, the solution is: `?m := fun a₁ ... aₙ => t` [src/Lean/Meta/Basic.lean:99]().

Sources: [src/Lean/Meta/Basic.lean:94-105](), [src/Lean/Meta/ExprDefEq.lean:519-676]()

## Configuration Flags

The behavior of `isDefEq` is controlled by the `Meta.Config` structure [src/Lean/Meta/Basic.lean:106]():

| Flag | Default | Purpose |
|------|---------|---------|
| `foApprox` | `false` | Use first-order approximation when arguments aren't variables [src/Lean/Meta/Basic.lean:121](). |
| `ctxApprox` | `false` | Relax context condition by creating auxiliary metavariables [src/Lean/Meta/Basic.lean:126](). |
| `quasiPatternApprox` | `false` | Ignore variable-in-context condition [src/Lean/Meta/Basic.lean:130](). |
| `constApprox` | `false` | Solve `?m t =?= c` with `?m := fun _ => c` [src/Lean/Meta/Basic.lean:135](). |
| `isDefEqStuckEx` | `false` | Throw `Exception.isDefEqStuck` on read-only metavariables [src/Lean/Meta/Basic.lean:144](). |
| `unificationHints` | `true` | Enable unification hints feature [src/Lean/Meta/Basic.lean:146](). |
| `proofIrrelevance` | `true` | Enable proof irrelevance [src/Lean/Meta/Basic.lean:148](). |
| `assignSyntheticOpaque` | `false` | Allow assignment of synthetic opaque metavariables [src/Lean/Meta/Basic.lean:155](). |
| `offsetCnstrs` | `true` | Support offset constraints like `?x + 1 =?= e` [src/Lean/Meta/Basic.lean:157](). |
| `univApprox` | `true` | Use approximations for universe constraints [src/Lean/Meta/Basic.lean:171](). |

Sources: [src/Lean/Meta/Basic.lean:91-192]()

## Approximation Strategies

Title: isDefEq Approximation Logic
```mermaid
graph TD
    Start["isDefEq ?m a₁...aₙ =?= t"]
    
    CheckPattern{"Is it a pattern?"}
    Start --> CheckPattern
    
    PatternSolution["Assign: ?m := λ a₁...aₙ. t"]
    CheckPattern -->|"Yes"| PatternSolution
    
    CheckFO{"foApprox enabled<br/>& not all aᵢ are fvars?"}
    CheckPattern -->|"No"| CheckFO
    
    FOApprox["First-order approximation:<br/>?m a₁...aᵢ =?= f<br/>aᵢ₊₁ =?= b₁<br/>...<br/>aᵢ₊ₖ =?= bₖ"]
    CheckFO -->|"Yes"| FOApprox
    
    CheckConst{"constApprox enabled<br/>& t not application?"}
    CheckFO -->|"No"| CheckConst
    
    ConstApprox["Constant approximation:<br/>?m := λ _ ... _. t"]
    CheckConst -->|"Yes"| ConstApprox
    
    CheckQuasi{"quasiPatternApprox?"}
    CheckConst -->|"No"| CheckQuasi
    
    QuasiPattern["Ignore condition 2<br/>(vars in context)<br/>+ type check result"]
    CheckQuasi -->|"Yes"| QuasiPattern
    
    Fail["Fail"]
    CheckQuasi -->|"No"| Fail
```

- **First-Order Approximation (foApprox)**: Reduces `?m a_1 ... a_i ... a_{i+k} =?= f b_1 ... b_k` to `?m a_1 ... a_i =?= f` and `a_{i+j} =?= b_j` [src/Lean/Meta/Basic.lean:111-119]().
- **Constant Approximation (constApprox)**: Solves `?m t =?= c` using `?m := fun _ => c` when `?m t` is not a pattern and `c` is not an application [src/Lean/Meta/Basic.lean:131-135]().
- **Universe Approximation (univApprox)**: Solves `max u ?v =?= u` with `?v := u` [src/Lean/Meta/Basic.lean:168-171]().

Sources: [src/Lean/Meta/Basic.lean:106-171](), [src/Lean/Meta/ExprDefEq.lean:519-676]()

## Argument Checking Strategy

The `isDefEqArgs` function handles application checking. It is influenced by transparency settings, particularly for implicit arguments.

- **Respect Transparency**: Controlled by `backward.isDefEq.respectTransparency`. If `true`, implicit arguments are checked at `.implicit` transparency rather than bumping to `.default` [src/Lean/Meta/ExprDefEq.lean:47-51]().
- **Implicit Bump**: When `backward.isDefEq.implicitBump` is `true`, non-instance implicit arguments are checked at `.implicit`, unfolding `[implicit_reducible]` definitions [src/Lean/Meta/ExprDefEq.lean:79-82]().
- **Instance Diamonds**: Instance-implicit arguments (`[..]`) are checked at `TransparencyMode.implicit` to resolve diamonds [src/Lean/Meta/ExprDefEq.lean:39-42]().

Sources: [src/Lean/Meta/ExprDefEq.lean:39-82](), [src/Lean/Meta/ExprDefEq.lean:187-324]()

## Structure Eta and Proof Irrelevance

### Structure Eta
For structure types, `isDefEqEtaStruct` checks if an expression `a` is definitionally equal to a constructor application `mk a.1 ... a.n` [src/Lean/Meta/ExprDefEq.lean:129-130]().
- It uses `mkProjFn` to create projection applications [src/Lean/Meta/ExprDefEq.lean:150-151]().
- It avoids expensive unification for proofs if the argument is an unassigned metavariable [src/Lean/Meta/ExprDefEq.lean:152-156]().

### Proof Irrelevance
- If `proofIrrelevance` is enabled [src/Lean/Meta/Basic.lean:148](), `isDefEq` will consider two terms of the same `Prop` to be equal.
- This is implemented by checking if `isProof` returns true for both sides and then verifying their types are definitionally equal [src/Lean/Meta/ExprDefEq.lean:151-156]().

Sources: [src/Lean/Meta/ExprDefEq.lean:45-156](), [src/Lean/Meta/Basic.lean:148]()

## Transparency Modes

Transparency controls which constants `isDefEq` and `whnf` are allowed to unfold [src/Init/MetaTypes.lean:27-30]().

| Mode | Unfolds [src/Init/MetaTypes.lean:113-132]() | Typical Use Case |
|------|---------|---------|
| `.reducible` | `[reducible]` | Speculative checks (simp, TC resolution) |
| `.instances` | `.reducible` + `[instance_reducible]` | Type class synthesis |
| `.implicit` | `.instances` + `[implicit_reducible]` | Implicit/Instance argument checking |
| `.default` | Everything except `[irreducible]` | Type checking user input |
| `.all` | Everything including `[irreducible]` | Rarely used |
| `.none` | Nothing | Strict structural checks |

Sources: [src/Init/MetaTypes.lean:25-133](), [src/Lean/Meta/Basic.lean:36-41]()

## Metavariable Assignment and Contexts

Definitional equality relies heavily on the `MetavarContext` to manage assignments [src/Lean/MetavarContext.lean:21-24]().

- **Natural Metavariables**: Assigned by unification (`isDefEq`) [src/Lean/MetavarContext.lean:97]().
- **Synthetic Metavariables**: Assigned by unification, but `isDefEq` avoids assignment if possible (e.g., `?m =?= ?n` assigns the non-synthetic one) [src/Lean/MetavarContext.lean:99-102]().
- **SyntheticOpaque Metavariables**: Never assigned by `isDefEq` [src/Lean/MetavarContext.lean:109-110]().
- **Delayed Assignments**: Used when abstracting over free variables. Instead of direct assignment, it records `?n xs := ?m`, which is resolved once `?m` is assigned [src/Lean/MetavarContext.lean:140-145]().

Sources: [src/Lean/MetavarContext.lean:21-152]()

## Integration with Simp and Tactics

Definitional equality is the underlying mechanism for the `simp` tactic's matching logic.

- **Simp Unification**: `simp` uses `isDefEq` at `.reducible` transparency to match the LHS of a lemma with a subterm [src/Lean/Meta/Tactic/Simp/Rewrite.lean:119-120]().
- **Discharger Assignment**: When a `simp` discharger proves a hypothesis, `isDefEq` is used to ensure the generated proof matches the required argument [src/Lean/Meta/Tactic/Simp/Rewrite.lean:49-51]().
- **Defeq Attributes**: The `@[defeq]` attribute marks theorems that `dsimp` can use because they preserve definitional equality [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:174-176]().

Sources: [src/Lean/Meta/Tactic/Simp/Rewrite.lean:32-154](), [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:174-180]()

---

# Page: Type Class Resolution

# Type Class Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Compiler/LCNF/Irrelevant.lean](src/Lean/Compiler/LCNF/Irrelevant.lean)
- [src/Lean/Elab/SyntheticMVars.lean](src/Lean/Elab/SyntheticMVars.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/Modifiers.lean](src/Lean/Modifiers.lean)
- [src/Lean/Namespace.lean](src/Lean/Namespace.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ResolveName.lean](src/Lean/ResolveName.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)
- [tests/pkg/module/Module.lean](tests/pkg/module/Module.lean)
- [tests/pkg/module/Module/Basic.lean](tests/pkg/module/Module/Basic.lean)
- [tests/pkg/module/Module/Imported.lean](tests/pkg/module/Module/Imported.lean)
- [tests/pkg/module/Module/ImportedAll.lean](tests/pkg/module/Module/ImportedAll.lean)
- [tests/pkg/module/Module/ImportedPrivateImported.lean](tests/pkg/module/Module/ImportedPrivateImported.lean)
- [tests/pkg/module/Module/NonModule.lean](tests/pkg/module/Module/NonModule.lean)
- [tests/pkg/module/Module/PrivateImported.lean](tests/pkg/module/Module/PrivateImported.lean)

</details>



## Purpose and Scope

This document describes Lean 4's type class synthesis system, which automatically finds and constructs instances of type classes. Type class resolution is one of the four fundamental operations provided by the `MetaM` monad (alongside `whnf`, `inferType`, and `isDefEq`). For information about the MetaM monad itself and its other operations, see [MetaM Monad and Core Operations](3.1). For details on how type class resolution interacts with definitional equality checking, see [Definitional Equality](3.3).

The type class resolution system is implemented using **tabled resolution**, a proof search technique that caches intermediate results to avoid redundant computation and ensure termination in the presence of recursive instances.

Sources: [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Meta/SynthInstance.lean:1-7]()

## System Architecture

The type class synthesis system operates within the `SynthM` monad, which maintains search state including a table of partial results, generator and consumer stacks, and answer caching. When elaboration or tactics request an instance (e.g., `[Add Nat]`), the system searches through global and local instances, attempting to construct a valid instance term.

Title: Type Class Synthesis Architecture
```mermaid
graph TB
    subgraph "Entry Points"
        Elab["Elaboration<br/>(TermElabM)"]
        Tactic["Tactics<br/>(TacticM)"]
        IsDefEq["isDefEq<br/>(unification)"]
    end
    
    subgraph "Type Class Resolution Core"
        SynthInstance["synthInstance<br/>(main entry)"]
        SynthM["SynthM Monad<br/>(search state)"]
        TableKey["mkTableKey<br/>(normalize goals)"]
        GetInstances["getInstances<br/>(retrieve candidates)"]
    end
    
    subgraph "Search Components"
        GenNode["GeneratorNode<br/>(try instances)"]
        ConsNode["ConsumerNode<br/>(process subgoals)"]
        TableEntry["TableEntry<br/>(cache answers)"]
        TryResolve["tryResolve<br/>(attempt instance)"]
    end
    
    subgraph "Supporting Systems"
        GlobalInst["GlobalInstancesIndex<br/>(discrimination tree)"]
        LocalInst["LocalInstances<br/>(context instances)"]
        MetaM["MetaM Operations<br/>(isDefEq, inferType)"]
    end
    
    Elab --> SynthInstance
    Tactic --> SynthInstance
    IsDefEq --> SynthInstance
    
    SynthInstance --> SynthM
    SynthM --> TableKey
    SynthM --> GetInstances
    
    GetInstances --> GlobalInst
    GetInstances --> LocalInst
    
    SynthM --> GenNode
    SynthM --> ConsNode
    GenNode --> TryResolve
    TryResolve --> MetaM
    ConsNode --> TableEntry
    
    GenNode -.creates.-> ConsNode
    ConsNode -.creates.-> GenNode
```

Sources: [src/Lean/Meta/SynthInstance.lean:186-192](), [src/Lean/Meta/Basic.lean:21-29]()

## The SynthM Monad

Type class synthesis operates in the `SynthM` monad, which extends `MetaM` with specialized state for managing the search process. The monad maintains a context with resource limits and a state tracking the search progress.

### Context and State

Title: SynthM Monad Components
```mermaid
graph LR
    subgraph "SynthM = ReaderT Context (StateRefT State MetaM)"
        Context["Context<br/>maxResultSize: Nat<br/>maxHeartbeats: Nat"]
        State["State<br/>result?: Option AbstractMVarsResult<br/>generatorStack: Array GeneratorNode<br/>resumeStack: Array (ConsumerNode × Answer)<br/>tableEntries: HashMap Expr TableEntry"]
    end
    
    Context -.configures.-> State
```

The `Context` contains resource limits:
- `maxResultSize`: Maximum number of instances in a solution (default configured by `synthInstance.maxSize`) [src/Lean/Meta/SynthInstance.lean:25-28]()
- `maxHeartbeats`: Maximum computation budget (default configured by `synthInstance.maxHeartbeats`) [src/Lean/Meta/SynthInstance.lean:20-23]()

The `State` tracks the search:
- `result?`: The final synthesized instance (if found) [src/Lean/Meta/SynthInstance.lean:187]()
- `generatorStack`: Stack of nodes trying different instances [src/Lean/Meta/SynthInstance.lean:188]()
- `resumeStack`: Stack of nodes resuming with new answers [src/Lean/Meta/SynthInstance.lean:189]()
- `tableEntries`: Cache mapping normalized goals to their answers and waiters [src/Lean/Meta/SynthInstance.lean:190]()

Sources: [src/Lean/Meta/SynthInstance.lean:175-192](), [src/Lean/Meta/SynthInstance.lean:20-28]()

## Tabled Resolution

The type class synthesis algorithm uses **tabled resolution** to avoid redundant work and ensure termination. When the system encounters a goal, it normalizes the goal into a key and checks the table. If the goal has been seen before, it reuses cached answers or registers as a waiter for future answers.

### Goal Normalization with mkTableKey

Goals are normalized by replacing assignable metavariables with synthetic free variables of the form `_tc.<idx>`. This structural key allows the table to recognize identical goals even when metavariable identifiers differ.

Title: Goal Normalization Logic
```mermaid
graph TB
    subgraph "Goal Normalization Example"
        Goal1["Goal: Coe Nat ?m<br/>(mvarId=37, depth=current)"]
        Goal2["Goal: Coe Nat ?n<br/>(mvarId=89, depth=current)"]
        
        Key["Normalized Key:<br/>Coe Nat _tc.0"]
    end
    
    Goal1 -->|mkTableKey| Key
    Goal2 -->|mkTableKey| Key
    
    Key --> TableLookup["Table Lookup:<br/>Check if seen before"]
```

The normalization process:
1. Traverse the expression recursively [src/Lean/Meta/SynthInstance.lean:132-155]()
2. For each assignable metavariable (depth equals current context depth), replace with `_tc.<idx>` [src/Lean/Meta/SynthInstance.lean:144-154]()
3. For universe metavariables, replace with synthetic level parameters [src/Lean/Meta/SynthInstance.lean:112-130]()
4. Return the normalized expression as the table key [src/Lean/Meta/SynthInstance.lean:160-163]()

Sources: [src/Lean/Meta/SynthInstance.lean:97-163](), [src/Lean/Meta/SynthInstance.lean:78-96]()

### TableEntry Structure

Title: TableEntry Data Structure
```mermaid
graph LR
    TableEntry["TableEntry"]
    TableEntry --> Waiters["waiters: Array Waiter"]
    TableEntry --> Answers["answers: Array Answer"]
    
    Waiters --> RootWaiter["root<br/>(top-level request)"]
    Waiters --> ConsumerWaiter["consumerNode<br/>(subgoal of another search)"]
    
    Answers --> Answer1["Answer<br/>result: AbstractMVarsResult<br/>resultType: Expr<br/>size: Nat"]
```

Each table entry contains:
- **waiters**: Nodes waiting for answers to this goal [src/Lean/Meta/SynthInstance.lean:172]()
  - `root`: The original synthesis request [src/Lean/Meta/SynthInstance.lean:71]()
  - `consumerNode`: Another search that needs this instance as a subgoal [src/Lean/Meta/SynthInstance.lean:70]()
- **answers**: Cached solutions found so far [src/Lean/Meta/SynthInstance.lean:173]()

Sources: [src/Lean/Meta/SynthInstance.lean:165-174](), [src/Lean/Meta/SynthInstance.lean:69-76]()

## Search Algorithm

The type class synthesis algorithm uses a two-phase approach with generator and consumer nodes. Generators try different candidate instances, while consumers process the subgoals created by applying an instance.

### Generator and Consumer Nodes

Title: Search Node Definitions
```mermaid
graph TB
    subgraph "GeneratorNode"
        GenMvar["mvar: Expr<br/>(goal to solve)"]
        GenKey["key: Expr<br/>(normalized goal)"]
        GenInstances["instances: Array Instance<br/>(candidates to try)"]
        GenIdx["currInstanceIdx: Nat<br/>(which to try next)"]
        GenTypeHasMVars["typeHasMVars: Bool<br/>(optimization flag)"]
    end
    
    subgraph "ConsumerNode"
        ConsMvar["mvar: Expr<br/>(original goal)"]
        ConsKey["key: Expr<br/>(normalized goal)"]
        ConsSubgoals["subgoals: List Expr<br/>(remaining subgoals)"]
        ConsSize["size: Nat<br/>(instance depth)"]
    end
    
    GenMvar -.tryResolve.-> ConsMvar
    ConsSubgoals -.newSubgoal.-> GenMvar
```

**GeneratorNode** represents trying different instances [src/Lean/Meta/SynthInstance.lean:45-59]():
- Maintains the goal metavariable (`mvar`) and its normalized key.
- Holds an array of candidate instances sorted by priority.
- Tracks which instance to try next via `currInstanceIdx`.
- Uses `typeHasMVars` for the "morally canonical" optimization.

**ConsumerNode** represents processing subgoals [src/Lean/Meta/SynthInstance.lean:61-67]():
- Created when an instance successfully applies.
- Contains remaining `subgoals` that need to be solved.
- Tracks the `size` (number of instances used) for the result limit.

Sources: [src/Lean/Meta/SynthInstance.lean:45-67]()

### Search Flow

Title: Type Class Resolution Search Loop
```mermaid
graph TD
    Start["synthInstance goal"] --> Normalize["mkTableKey<br/>(normalize goal)"]
    Normalize --> CheckTable{"Check<br/>tableEntries"}
    
    CheckTable -->|found answers| UseAnswer["Return cached answer"]
    CheckTable -->|found waiters| AddWaiter["Add self as waiter<br/>(wait for answer)"]
    CheckTable -->|not found| CreateGen["mkGeneratorNode<br/>(create generator)"]
    
    CreateGen --> GetInst["getInstances<br/>(get candidates)"]
    GetInst --> PushGen["Push to generatorStack"]
    
    PushGen --> TryNext["Pop generator,<br/>try next instance"]
    TryNext --> TryResolve["tryResolve<br/>(unify with instance)"]
    
    TryResolve -->|success| CreateCons["Create ConsumerNode<br/>(with subgoals)"]
    TryResolve -->|failure| TryNext
    
    CreateCons -->|has subgoals| NewSubgoal["newSubgoal<br/>(recurse)"]
    CreateCons -->|no subgoals| AddAnswer["addAnswer<br/>(cache result)"]
    
    NewSubgoal --> CheckTable
    AddAnswer --> WakeUp["wakeUp waiters<br/>(notify dependents)"]
    WakeUp --> Resume["Process resumeStack"]
```

The search proceeds as follows:
1. **Goal arrives**: Normalize the goal type into a table key via `mkTableKey` [src/Lean/Meta/SynthInstance.lean:160]().
2. **Table lookup**: Check if this goal has been seen before in `tableEntries` [src/Lean/Meta/SynthInstance.lean:190]().
3. **Generator phase**: Try candidate instances one by one using `tryResolve` [src/Lean/Meta/SynthInstance.lean:346]().
4. **Consumer phase**: Recursively solve subgoals. When all subgoals are solved, create an `Answer` [src/Lean/Meta/SynthInstance.lean:165]().
5. **Answer propagation**: Cache the answer and wake up waiters.

Sources: [src/Lean/Meta/SynthInstance.lean:186-192](), [src/Lean/Meta/SynthInstance.lean:346-377]()

## Instance Selection

Type class instances come from two sources: global instances registered in the environment and local instances from the current context.

### Retrieving Instances

The `getInstances` function retrieves and prioritizes candidates:
1. Retrieves global instances using a discrimination tree [src/Lean/Meta/SynthInstance.lean:213]().
2. Retrieves local instances from the current local context [src/Lean/Meta/SynthInstance.lean:204]().
3. Filters and updates candidates with fresh universe metavariables [src/Lean/Meta/SynthInstance.lean:230]().

Sources: [src/Lean/Meta/SynthInstance.lean:202-241]()

### Instance Data Structure

Title: Instance Metadata
```mermaid
graph LR
    Instance["Instance"]
    Instance --> Val["val: Expr<br/>(instance term)"]
    Instance --> SynthOrder["synthOrder: Array Nat<br/>(subgoal ordering)"]
```

Each `Instance` contains:
- `val`: The instance term (typically a constant or local variable) [src/Lean/Meta/SynthInstance.lean:41]().
- `synthOrder`: Array of parameter positions indicating which subgoals should be solved and in what order [src/Lean/Meta/SynthInstance.lean:42]().

Sources: [src/Lean/Meta/SynthInstance.lean:40-43]()

## Resolving an Instance with tryResolve

The `tryResolve` function attempts to apply a candidate instance to a goal. It unifies the instance's result type with the goal type and returns the new subgoals.

Sources: [src/Lean/Meta/SynthInstance.lean:346-377]()

## Configuration and Optimization

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `synthInstance.maxHeartbeats` | 20000 | Maximum heartbeats per TC problem [src/Lean/Meta/SynthInstance.lean:20-23]() |
| `synthInstance.maxSize` | 128 | Maximum number of instances in a solution [src/Lean/Meta/SynthInstance.lean:25-28]() |
| `backward.synthInstance.canonInstances` | true | Rely on "morally canonical" instances [src/Lean/Meta/SynthInstance.lean:30-33]() |

### Morally Canonical Instances Optimization

If `backward.synthInstance.canonInstances` is enabled and the goal type does not contain metavariables (`typeHasMVars := false`), the generator node stops after finding the first answer, assuming that any other answer would be definitionally equal.

Sources: [src/Lean/Meta/SynthInstance.lean:30-33](), [src/Lean/Meta/SynthInstance.lean:52-58]()

### Depth-Based Isolation

The system uses metavariable depth to prevent TC resolution from assigning metavariables created by the caller (elaborator or tactics). TC only assigns metavariables created at its own depth.

Sources: [src/Lean/MetavarContext.lean:48-55](), [src/Lean/MetavarContext.lean:145-147]()

## Key Functions and Entry Points

### Main Entry Point: synthInstance

The primary entry point is `synthInstance`. It is called during term elaboration and unification to resolve implicit arguments.

Sources: [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Meta/SynthInstance.lean:6-7]()

### Integration with isDefEq

During unification, `isDefEq` may encounter constraints like `ringAdd ?s =?= intAdd`. It may trigger TC resolution to synthesize `?s`.

Sources: [src/Lean/MetavarContext.lean:26-40](), [src/Lean/Meta/Basic.lean:140-144]()

## Summary

The type class resolution system in Lean 4 uses tabled resolution to provide a robust and terminating search for instances. By caching goals in `tableEntries` and using `GeneratorNode` and `ConsumerNode` to manage the search space, Lean avoids redundant work and handles recursive instances efficiently.

Sources: [src/Lean/Meta/SynthInstance.lean:1-600](), [src/Lean/Meta/Basic.lean:21-29]()

---

# Page: Environment and Module System

# Environment and Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakePresets.json](CMakePresets.json)
- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CompactedRegion.lean](src/Lean/CompactedRegion.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Declaration.lean](src/Lean/Declaration.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Replay.lean](src/Lean/Replay.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/config.h.in](src/config.h.in)
- [src/kernel/declaration.cpp](src/kernel/declaration.cpp)
- [src/kernel/declaration.h](src/kernel/declaration.h)
- [src/kernel/expr.cpp](src/kernel/expr.cpp)
- [src/kernel/expr.h](src/kernel/expr.h)
- [src/kernel/for_each_fn.h](src/kernel/for_each_fn.h)
- [src/kernel/level.cpp](src/kernel/level.cpp)
- [src/kernel/level.h](src/kernel/level.h)
- [src/kernel/local_ctx.h](src/kernel/local_ctx.h)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [src/library/module.cpp](src/library/module.cpp)
- [src/runtime/alloc.cpp](src/runtime/alloc.cpp)
- [src/runtime/alloc.h](src/runtime/alloc.h)
- [src/runtime/array_ref.h](src/runtime/array_ref.h)
- [src/runtime/buffer.h](src/runtime/buffer.h)
- [src/runtime/compact.cpp](src/runtime/compact.cpp)
- [src/runtime/compact.h](src/runtime/compact.h)
- [src/runtime/list_ref.h](src/runtime/list_ref.h)
- [src/runtime/mpz.cpp](src/runtime/mpz.cpp)
- [src/runtime/mpz.h](src/runtime/mpz.h)
- [src/runtime/object_ref.h](src/runtime/object_ref.h)
- [src/runtime/option_ref.h](src/runtime/option_ref.h)
- [src/runtime/string_ref.h](src/runtime/string_ref.h)
- [src/util/kvmap.h](src/util/kvmap.h)
- [src/util/name.h](src/util/name.h)
- [tests/bench_build.sh](tests/bench_build.sh)
- [tests/bench_other.sh](tests/bench_other.sh)
- [tests/compile/compact_closure.lean](tests/compile/compact_closure.lean)
- [tests/compile/compact_closure.lean.no_interpret_test](tests/compile/compact_closure.lean.no_interpret_test)
- [tests/compile/compact_closure.lean.out.expected](tests/compile/compact_closure.lean.out.expected)
- [tests/compile/compact_closure_cross.lean](tests/compile/compact_closure_cross.lean)
- [tests/compile/compact_closure_cross.lean.no_interpret_test](tests/compile/compact_closure_cross.lean.no_interpret_test)
- [tests/compile/compact_closure_cross.lean.out.expected](tests/compile/compact_closure_cross.lean.out.expected)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This document describes Lean's environment and module system, which provides declaration storage, module imports, and concurrent elaboration infrastructure. The environment is the central repository for all type-checked declarations (definitions, theorems, inductives, etc.) in Lean. The module system manages imports and `.olean` files, enabling incremental compilation and code reuse across files.

## Architecture Overview

The environment system consists of two main layers:

1.  **Kernel Environment** (`Lean.Kernel.Environment`): The trusted core implemented in C++, responsible for type checking and storing declarations in a linear, immutable manner.
2.  **Elaboration Environment** (`Lean.Environment`): A wrapper around the kernel environment that adds support for asynchronous elaboration, environment branches, and concurrent declaration processing for IDE responsiveness.

### Environment Structure Diagram

```mermaid
graph TB
    subgraph "Elaboration Layer (Lean)"
        ElabEnv["Environment<br/>(Lean.Environment)"]
        AsyncConsts["AsyncConsts<br/>Async elaboration tracking"]
        AsyncCtx["AsyncContext<br/>Branch restrictions"]
        Extensions["Environment Extensions<br/>(EnvExtensionState[])"]
    end
    
    subgraph "Kernel Layer (C++)"
        KernelEnv["Kernel.Environment<br/>Trusted core"]
        ConstMap["ConstMap<br/>(SMap Name ConstantInfo)"]
        Const2ModIdx["const2ModIdx<br/>(HashMap Name ModuleIdx)"]
        KernelExts["kernel extensions<br/>(Array EnvExtensionState)"]
    end
    
    subgraph "Module System"
        ModuleData["ModuleData<br/>(.olean file content)"]
        Imports["imports: Array Import"]
        CompactedRegion["CompactedRegion<br/>(memory-mapped regions)"]
    end
    
    ElabEnv -->|"base: VisibilityMap"|KernelEnv
    ElabEnv -->|"checked: Task"|KernelEnv
    ElabEnv -->|"asyncConstsMap"|AsyncConsts
    ElabEnv -->|"asyncCtx?"|AsyncCtx
    
    KernelEnv -->|"constants"|ConstMap
    KernelEnv -->|"const2ModIdx"|Const2ModIdx
    KernelEnv -->|"extensions"|KernelExts
    KernelEnv -->|"header.moduleData"|ModuleData
    KernelEnv -->|"header.regions"|CompactedRegion
    
    ModuleData -->|"constants: Array ConstantInfo"|ConstMap
    ModuleData -->|"imports"|Imports
```

**Sources:** [src/Lean/Environment.lean:222-271](), [src/Lean/Environment.lean:554-616]()

## Kernel Environment

The kernel environment enforces a linear order on the addition of declarations: `addDeclCore` takes an environment and returns a new one, assuming type checking succeeded.

### Key Components

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `constants` | `ConstMap` | `SMap Name ConstantInfo` containing all type-checked constants. [src/Lean/Environment.lean:100-100]() |
| `const2ModIdx` | `HashMap Name ModuleIdx` | Maps constant names to the index of the module where they were defined. |
| `header` | `EnvironmentHeader` | Contains module metadata, imports, and memory-mapped regions. [src/Lean/Environment.lean:139-176]() |

### Constant Information Variants
The `ConstantInfo` type encapsulates the different kinds of declarations stored in the `ConstMap`:
*   `axiomInfo`: Axioms.
*   `defnInfo`: Definitions.
*   `thmInfo`: Theorems.
*   `opaqueInfo`: Opaque constants.
*   `quotInfo`: Quotient types.
*   `inductInfo`: Inductive types.
*   `ctorInfo`: Constructors.
*   `recInfo`: Recursors.

**Sources:** [src/Lean/Environment.lean:222-271](), [src/Lean/AddDecl.lean:112-132]()

## Environment Branches and Asynchrony

The `Lean.Environment` wrapper allows for *branching* environment transformations so that multiple declarations can be elaborated concurrently.

### Branching Mechanism
The basic function to introduce branches is `addConstAsync`. It returns two environments:
1.  **Main Branch**: Used for further branching and eventually contains all declarations of the file.
2.  **Async Branch**: Used concurrently to elaborate and add a specific declaration.

### Branch Joining
Branches are joined back together implicitly via the kernel environment. When the main branch tries to access the kernel environment, evaluation is blocked until the kernel environment on the async branch is complete.

```mermaid
graph TD
    Start["o addConstAsync A"]
    BranchA["|\"]
    BranchB["o addConstAsync B"]
    ElabA["o elaborate A"]
    ElabB["o elaborate B"]
    AddA["o addDeclCore A"]
    AddB["o addDeclCore B"]
    Final["o .olean serialization"]

    Start --> BranchA
    BranchA --> BranchB
    BranchA --> ElabA
    BranchB --> ElabB
    ElabA --> AddA
    ElabB --> AddB
    AddA --> AddB
    AddB --> Final
```

**Sources:** [src/Lean/Environment.lean:33-73](), [src/Lean/Environment.lean:1013-1058]()

## Module System and Persistence

Lean modules are compiled into `.olean` files. These files contain `ModuleData`, which is mapped into memory using `CompactedRegion`.

### Module Data and Imports

| Structure | Fields | Purpose |
| :--- | :--- | :--- |
| `ModuleData` | `isModule`, `imports`, `constants`, `entries` | Content of a `.olean` file generated by `compact.cpp`. [src/Lean/Environment.lean:109-129]() |
| `EffectiveImport` | `irPhases`, `hasData` | Import information resulting from processing the entire import DAG. [src/Lean/Environment.lean:131-136]() |
| `EnvironmentHeader` | `trustLevel`, `mainModule`, `modules`, `moduleData` | Metadata for the current environment's module context. [src/Lean/Environment.lean:139-176]() |

**Sources:** [src/Lean/Environment.lean:109-176]()

## Incremental Elaboration Support

Lean 4 supports incremental elaboration by maintaining a tree of snapshots. This allows the system to reuse previous states when a user makes edits in an IDE.

### Snapshot System
The language processor allocates `IO.Promise` cells. These are passed to elaborators (like `evalTactic` or `elabCommandTopLevel`) which fill them using `Promise.resolve`. This creates a tree of snapshot tasks.

### Reuse Logic
If the syntax inspected up to a certain point is unchanged, Lean assumes the old state can be reused.
*   `SnapshotBundle`: Combines a promise for the new snapshot with the optional old snapshot and its syntax. [src/Lean/Language/Lean.lean:101-108]()
*   `withNarrowedTacticReuse`: A helper for tactics to focus on a specific part of the syntax for reuse checks. [src/Lean/Elab/Tactic/BuiltinTactic.lean:73-73]()

```mermaid
graph LR
    subgraph "Incremental Elaboration Space"
        InputCtx["Parser.InputContext"]
        PrevSnap["Old SnapshotTree"]
        NewSnap["New SnapshotTree"]
    end

    subgraph "Code Entities"
        ProcCmd["IO.processCommandsIncrementally"]
        ElabTop["Command.elabCommandTopLevel"]
        EvalTac["Tactic.evalSepTactics"]
    end

    InputCtx --> ProcCmd
    PrevSnap --> ProcCmd
    ProcCmd --> ElabTop
    ElabTop --> EvalTac
    EvalTac --> NewSnap
```

**Sources:** [src/Lean/Language/Lean.lean:81-128](), [src/Lean/Elab/Frontend.lean:99-127](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-143]()

## Key Functions and Classes

### Environment Management
*   `Lean.Kernel.Environment.addDecl`: Adds a declaration to the environment, optionally skipping kernel type checking if `debug.skipKernelTC` is set. [src/Lean/AddDecl.lean:23-29]()
*   `Lean.Environment.addConstAsync`: Introduces a new asynchronous constant and splits the environment into main and async branches. [src/Lean/Environment.lean:1013-1058]()

### Command Elaboration
*   `CommandElabM`: The monad for command elaboration, managing `Environment`, `MessageLog`, and `Scope`. [src/Lean/Elab/Command.lean:70-70]()
*   `elabCommandTopLevel`: The entry point for elaborating top-level commands. [src/Lean/Elab/Frontend.lean:53-53]()

### Tactic Elaboration
*   `TacticM`: Extends `TermElabM` with a list of goals. [src/Lean/Elab/Tactic/Basic.lean:50-50]()
*   `evalTactic`: Evaluates a tactic syntax node. [src/Lean/Elab/Tactic/Basic.lean:185-185]()
*   `evalSepTactics`: Handles sequences of tactics, implementing incremental reuse for each step. [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-36]()

**Sources:** [src/Lean/AddDecl.lean:23-29](), [src/Lean/Environment.lean:1013-1058](), [src/Lean/Elab/Command.lean:27-40](), [src/Lean/Elab/Tactic/Basic.lean:50-50](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-36]()

---

# Page: Metavariable Context

# Metavariable Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



The Metavariable Context (`MetavarContext`) is the data structure that manages unification variables (metavariables) during elaboration, type checking, and proof automation. It tracks metavariable declarations, their assignments, and enforces depth-based isolation to prevent nested elaboration problems from interfering with parent problems.

For information about the MetaM monad that operates over the MetavarContext, see [MetaM Monad and Core Operations](#3.1). For how metavariables are assigned during unification, see [Definitional Equality](#3.3). For how metavariables are used in type class resolution, see [Type Class Resolution](#3.4).

## MetavarContext Structure

The `MetavarContext` structure is the central registry for all metavariables in the system. It maintains both expression metavariables (for terms) and level metavariables (for universe levels).

### MetavarContext Data Flow
The following diagram illustrates the internal components of the `MetavarContext` and how they track different types of assignments and declarations.

```mermaid
graph TB
    MCtx["MetavarContext"]
    
    MCtx --> depth["depth: Nat<br/>Current nesting depth"]
    MCtx --> eAssignment["eAssignment: PersistentHashMap MVarId Expr<br/>Expression metavar assignments"]
    MCtx --> lAssignment["lAssignment: PersistentHashMap LMVarId Level<br/>Level metavar assignments"]
    MCtx --> dAssignment["dAssignment: PersistentHashMap MVarId DelayedMetavarAssignment<br/>Delayed assignments"]
    MCtx --> mvarCounter["mvarCounter: Nat<br/>Counter for fresh MVarIds"]
    MCtx --> lmvarCounter["lmvarCounter: Nat<br/>Counter for fresh LMVarIds"]
    MCtx --> decls["decls: PersistentHashMap MVarId MetavarDecl<br/>Metavariable declarations"]
    MCtx --> lDecls["lDecls: PersistentHashMap LMVarId LevelMVarDecl<br/>Level metavar declarations"]
    
    style MCtx stroke-width:2px
```

Sources: [src/Lean/MetavarContext.lean:336-379]()

The `MetavarContext` is stored in `Meta.State` and manipulated through the `MonadMCtx` interface:

```mermaid
graph LR
    MetaM["MetaM Monad"]
    State["Meta.State"]
    MCtx["MetavarContext"]
    
    MetaM -->|"contains"| State
    State -->|"mctx field"| MCtx
    
    MetaM -->|"getMCtx"| MCtx
    MetaM -->|"modifyMCtx"| MCtx
```

Sources: [src/Lean/Meta/Basic.lean:433-435](), [src/Lean/Meta/Basic.lean:573-575]()

## Metavariable Declarations

Each metavariable has an associated `MetavarDecl` that describes its type, local context, and metadata. Expression metavariables use `MetavarDecl`, while level metavariables use a simpler `LevelMVarDecl`.

### Metavariable Declaration Attributes
The diagram below maps the logical components of a metavariable declaration to the `MetavarDecl` structure fields.

```mermaid
graph TB
    subgraph "MetavarDecl Structure"
        MDecl["MetavarDecl"]
        MDecl --> userName["userName: Name<br/>User-facing name"]
        MDecl --> lctx["lctx: LocalContext<br/>Free variables in scope"]
        MDecl --> type["type: Expr<br/>Type of metavariable"]
        MDecl --> depth["depth: Nat<br/>Nesting depth"]
        MDecl --> localInstances["localInstances: LocalInstances<br/>Type class instances"]
        MDecl --> kind["kind: MetavarKind<br/>Unification behavior"]
        MDecl --> numScopeArgs["numScopeArgs: Nat<br/>Abstraction tracking"]
        MDecl --> index["index: Nat<br/>Age counter"]
    end
    
    subgraph "Referenced Structures"
        LCtx["LocalContext<br/>Free variables"]
        LocalInsts["LocalInstances<br/>TC instances"]
        Type["Expr<br/>Type expression"]
    end
    
    lctx -.-> LCtx
    localInstances -.-> LocalInsts
    type -.-> Type
```

Sources: [src/Lean/MetavarContext.lean:290-312]()

| Field | Purpose |
|-------|---------|
| `userName` | User-friendly name for diagnostics and pretty-printing |
| `lctx` | Local context containing free variables the metavariable may depend on |
| `type` | Type of the metavariable in the given local context |
| `depth` | Nesting depth for isolation (see below) |
| `localInstances` | Type class instances available in the local context |
| `kind` | Controls unification behavior (natural, synthetic, syntheticOpaque) |
| `numScopeArgs` | Tracks abstraction scope for assignment heuristics |
| `index` | Age tracking for metavariable ordering |

Sources: [src/Lean/MetavarContext.lean:290-312]()

## Metavariable Kinds

Metavariables have different kinds that control their unification behavior:

```mermaid
graph TB
    MKind["MetavarKind"]
    
    Natural["natural<br/>Normal unification<br/>Can be assigned freely"]
    Synthetic["synthetic<br/>Avoid assignment<br/>Used for type class resolution"]
    SyntheticOpaque["syntheticOpaque<br/>Never assigned by isDefEq<br/>Used for tactic goals"]
    
    MKind --> Natural
    MKind --> Synthetic
    MKind --> SyntheticOpaque
    
    Natural -.->|"Example"| NatEx["?m =?= Nat.zero<br/>→ ?m := Nat.zero"]
    Synthetic -.->|"Example"| SynEx["?m =?= ?n<br/>Prefers ?n := ?m<br/>if ?m is synthetic"]
    SyntheticOpaque -.->|"Example"| OpEx["?goal =?= Nat.zero<br/>→ fails<br/>(goal must be solved by tactics)"]
```

Sources: [src/Lean/MetavarContext.lean:271-289]()

The distinction between these kinds addresses several issues:

- **Natural metavariables**: Used for implicit arguments, unknown terms in elaboration. Freely assigned by `isDefEq`.
- **Synthetic metavariables**: Used for type class instances. When unifying `?m =?= ?n` where `?m` is synthetic but `?n` is not, `isDefEq` prefers the assignment `?n := ?m` to avoid committing to a specific instance too early.
- **SyntheticOpaque metavariables**: Used for tactic goals. Never assigned by `isDefEq` (unless `assignSyntheticOpaque` config is set), ensuring that tactic goals are only solved by explicit tactic application, not by side-effects of unification. [src/Lean/Meta/Basic.lean:149-154]()

Sources: [src/Lean/MetavarContext.lean:91-117](), [src/Lean/Meta/Basic.lean:134-140]()

## Depth-Based Isolation

The depth mechanism ensures that nested elaboration problems (e.g., type class resolution during unification, or tactics during elaboration) cannot leak information by assigning metavariables from parent problems.

```mermaid
graph TB
    subgraph "Depth Hierarchy"
        D0["Depth 0: Elaborator<br/>?elab₁, ?elab₂"]
        D1["Depth 1: Simplifier<br/>?simp₁, ?simp₂"]
        D2["Depth 2: TC Resolution<br/>?tc₁, ?tc₂"]
        D3["Depth 3: Nested TC<br/>?nested₁"]
    end
    
    D0 --> D1
    D1 --> D2
    D2 --> D3
    
    Rule["Unification Rules:<br/>At depth N, can only assign<br/>metavariables with depth ≥ N"]
    
    D3 -.->|"Can assign"| TC2["?tc₁, ?tc₂, ?nested₁"]
    D3 -.->|"Cannot assign"| Elab["?elab₁, ?elab₂, ?simp₁, ?simp₂"]
```

Sources: [src/Lean/MetavarContext.lean:205-220]()

### Depth Management Operations

```mermaid
graph LR
    subgraph "Depth Operations"
        withNewMCtxDepth["withNewMCtxDepth<br/>Increment depth"]
        saveState["saveState<br/>Preserve depth"]
        restoreState["restoreState<br/>Restore depth"]
    end
    
    Elab["Elaboration<br/>depth=0"]
    TC["Type Class Resolution<br/>depth=1"]
    Nested["Nested TC<br/>depth=2"]
    
    Elab -->|"withNewMCtxDepth"| TC
    TC -->|"withNewMCtxDepth"| Nested
    Nested -->|"restoreState"| TC
    TC -->|"restoreState"| Elab
```

Sources: [src/Lean/MetavarContext.lean:739-749](), [src/Lean/Meta/Basic.lean:584-590]()

### Assignment Depth Check

When `isDefEq` attempts to assign a metavariable, it checks:

```mermaid
graph TB
    Start["isDefEq attempts<br/>?m := value"]
    CheckDepth{"mvarDecl.depth ≥<br/>mctx.depth?"}
    CheckKind{"mvarDecl.kind"}
    
    Natural["Natural:<br/>Assign freely"]
    Synthetic["Synthetic:<br/>Avoid if possible"]
    Opaque["SyntheticOpaque:<br/>Fail assignment"]
    
    Success["Assignment succeeds"]
    Fail["Assignment fails"]
    
    Start --> CheckDepth
    CheckDepth -->|"Yes"| CheckKind
    CheckDepth -->|"No"| Fail
    
    CheckKind -->|"natural"| Natural
    CheckKind -->|"synthetic"| Synthetic
    CheckKind -->|"syntheticOpaque"| Opaque
    
    Natural --> Success
    Synthetic --> Success
    Opaque --> Fail
```

Sources: [src/Lean/Meta/ExprDefEq.lean:380-394](), [src/Lean/MetavarContext.lean:420-436]()

## Assignment Operations

Metavariables are assigned through operations in `MetavarContext`:

```mermaid
graph TB
    subgraph "Core Assignment Operations"
        assignExprMVar["assignExprMVar<br/>mvarId value depth"]
        assignLevelMVar["assignLevelMVar<br/>lmvarId level depth"]
        assignDelayedMVar["assignDelayedMVar<br/>mvarId fvars mvarIdPending"]
    end
    
    subgraph "Query Operations"
        getExprMVarAssignment["getExprMVarAssignment?<br/>mvarId"]
        getLevelMVarAssignment["getLevelMVarAssignment?<br/>lmvarId"]
        getDelayedMVarAssignment["getDelayedMVarAssignment?<br/>mvarId"]
        isExprMVarAssigned["isExprMVarAssigned<br/>mvarId"]
    end
    
    subgraph "Instantiation"
        instantiateMVars["instantiateMVars<br/>expr"]
        instantiateLevelMVars["instantiateLevelMVars<br/>level"]
    end
    
    Assignment["eAssignment/<br/>lAssignment/<br/>dAssignment"]
    
    assignExprMVar --> Assignment
    assignLevelMVar --> Assignment
    assignDelayedMVar --> Assignment
    
    getExprMVarAssignment --> Assignment
    getLevelMVarAssignment --> Assignment
    getDelayedMVarAssignment --> Assignment
    isExprMVarAssigned --> Assignment
    
    instantiateMVars --> getExprMVarAssignment
    instantiateLevelMVars --> getLevelMVarAssignment
```

Sources: [src/Lean/MetavarContext.lean:420-468](), [src/Lean/MetavarContext.lean:511-547]()

### Assignment Process

The typical flow of metavariable assignment:

```mermaid
sequenceDiagram
    participant isDefEq as isDefEq
    participant Check as Assignment Checks
    participant MCtx as MetavarContext
    participant Inst as instantiateMVars
    
    isDefEq->>Check: Attempt ?m := value
    Check->>Check: Check depth constraint
    Check->>Check: Check kind (synthetic?)
    Check->>Check: Check occurs check
    Check->>Check: Check type compatibility
    
    alt Assignment Valid
        Check->>MCtx: assignExprMVar mvarId value
        MCtx->>MCtx: eAssignment.insert mvarId value
        Check-->>isDefEq: Success
    else Assignment Invalid
        Check-->>isDefEq: Fail
    end
    
    Note over Inst: Later...
    Inst->>MCtx: getExprMVarAssignment? mvarId
    MCtx-->>Inst: some value
    Inst->>Inst: Replace ?m with value recursively
```

Sources: [src/Lean/Meta/ExprDefEq.lean:380-394](), [src/Lean/MetavarContext.lean:420-436]()

### Key Assignment Functions

| Function | Purpose |
|----------|---------|
| `assignExprMVar` | Assign expression metavariable (with depth check) |
| `assignLevelMVar` | Assign level metavariable (with depth check) |
| `assignDelayedMVar` | Create delayed assignment for abstraction |
| `getExprMVarAssignment?` | Query current assignment (if any) |
| `isExprMVarAssigned` | Check if metavariable is assigned |
| `instantiateMVars` | Replace all assigned metavariables in expression |
| `instantiateExprMVars` | Instantiate without updating cache |

Sources: [src/Lean/MetavarContext.lean:420-468](), [src/Lean/MetavarContext.lean:511-547]()

## Delayed Assignments

Delayed assignments handle the abstraction of `syntheticOpaque` metavariables when creating binders. They represent `?m := fun fvars => ?mvarIdPending` where `?mvarIdPending` will be synthesized later.

```mermaid
graph TB
    subgraph "Problem"
        Problem["Need to abstract ?m<br/>to create lambda/forall<br/>but ?m is syntheticOpaque<br/>(e.g., a tactic goal)"]
    end
    
    subgraph "Solution: Delayed Assignment"
        Create["Create auxiliary ?n<br/>with smaller local context"]
        Delayed["Create delayed assignment<br/>?n fvars := ?m"]
        Abstract["Abstract: fun fvars => e[?n fvars]"]
    end
    
    subgraph "Later"
        Synthesize["?m is assigned to value"]
        Expand["Occurrences of ?n fvars<br/>replaced with value[fvars := ...]"]
    end
    
    Problem --> Create
    Create --> Delayed
    Delayed --> Abstract
    Abstract --> Synthesize
    Synthesize --> Expand
```

Sources: [src/Lean/MetavarContext.lean:314-343]()

### Delayed Assignment Structure

```mermaid
graph TB
    DAssign["DelayedMetavarAssignment"]
    
    DAssign --> fvars["fvars: Array Expr<br/>Variables to abstract"]
    DAssign --> mvarIdPending["mvarIdPending: MVarId<br/>Pending syntheticOpaque mvar"]
    
    Example["Example:<br/>?n #[x, y] := ?goalMVar<br/>After ?goalMVar := t<br/>Replace ?n a b with t[x:=a, y:=b]"]
    
    DAssign -.-> Example
```

Sources: [src/Lean/MetavarContext.lean:328-330]()

### Use Cases for Delayed Assignments

1. **Lambda abstraction of tactic goals**:
   - Goal: `fun x => ?goal` where `?goal` depends on `x`
   - Cannot assign `?goal := fun x => ...` (wrong type)
   - Solution: Create `?n` with type `∀ x, A[x]`, delayed assignment `?n #[x] := ?goal`
   - Result: `fun x => ?n x`
2. **Let abstraction**:
   - Expression: `let x := v; e[?m]` where `?m`'s context includes `x`
   - For syntheticOpaque `?m`, create `?n : T → A` with delayed assignment
   - Result: `let x := v; e[?n x]`
3. **Have abstraction (nondependent let)**:
   - Similar to lambda case but produces `have` expressions

Sources: [src/Lean/MetavarContext.lean:119-189]()

## Metavariable Creation

Creating metavariables involves reserving an `MVarId` and declaring it with its type and context:

```mermaid
graph TB
    subgraph "Creation Process"
        FreshId["mkFreshMVarId<br/>Allocate unique MVarId"]
        CreateDecl["Create MetavarDecl<br/>with lctx, type, depth, kind"]
        Insert["mctx.addExprMVarDecl<br/>Insert into decls map"]
        Return["Return mkMVar mvarId"]
    end
    
    subgraph "High-Level APIs"
        mkFreshExprMVar["mkFreshExprMVar<br/>type? kind userName"]
        mkFreshExprMVarAt["mkFreshExprMVarAt<br/>lctx localInsts type kind"]
        mkFreshTypeMVar["mkFreshTypeMVar<br/>kind userName"]
        mkFreshLevelMVar["mkFreshLevelMVar"]
    end
    
    mkFreshExprMVar --> FreshId
    mkFreshExprMVarAt --> FreshId
    mkFreshTypeMVar --> FreshId
    mkFreshLevelMVar --> FreshId
    
    FreshId --> CreateDecl
    CreateDecl --> Insert
    Insert --> Return
```

Sources: [src/Lean/Meta/Basic.lean:834-896](), [src/Lean/MetavarContext.lean:390-417]()

### Creation Flow Example

```mermaid
sequenceDiagram
    participant User as User Code
    participant API as mkFreshExprMVar
    participant MCtx as MetavarContext
    participant Id as MVarId Counter
    
    User->>API: mkFreshExprMVar (some Nat)
    API->>Id: mkFreshMVarId
    Id->>Id: mvarCounter++
    Id-->>API: mvarId
    
    API->>API: getLCtx, getLocalInstances
    API->>MCtx: addExprMVarDecl mvarId decl
    MCtx->>MCtx: decls.insert mvarId decl
    MCtx-->>API: ()
    
    API-->>User: mkMVar mvarId
```

Sources: [src/Lean/Meta/Basic.lean:850-862](), [src/Lean/MetavarContext.lean:390-417]()

## Integration with MetaM

The `MetavarContext` is accessed and modified through the `MetaM` monad using the `MonadMCtx` interface:

```mermaid
graph TB
    subgraph "MetaM State"
        State["Meta.State"]
        MCtx["mctx: MetavarContext"]
        Cache["cache: Cache"]
        Other["Other fields..."]
        
        State --> MCtx
        State --> Cache
        State --> Other
    end
    
    subgraph "MonadMCtx Operations"
        getMCtx["getMCtx<br/>Access current context"]
        modifyMCtx["modifyMCtx<br/>Update context"]
        withNewMCtxDepth["withNewMCtxDepth<br/>Increment depth"]
    end
    
    subgraph "Instance Resolution"
        TC["Type Class Resolution"]
        TCDepth["Runs at depth+1"]
        TCMVars["Creates synthetic mvars"]
    end
    
    getMCtx --> MCtx
    modifyMCtx --> MCtx
    withNewMCtxDepth --> MCtx
    
    TC --> withNewMCtxDepth
    TCDepth -.->|"Uses"| TCMVars
    TCMVars -.->|"Stored in"| MCtx
```

Sources: [src/Lean/Meta/Basic.lean:573-575](), [src/Lean/Meta/Basic.lean:433-435]()

### Common Patterns

| Pattern | Purpose | Example |
|---------|---------|---------|
| `getMCtx` | Read current context | Check if mvar is assigned |
| `modifyMCtx` | Update context | Assign metavariable |
| `withNewMCtxDepth` | Create isolation | Type class resolution |
| `saveState` / `restoreState` | Backtracking | Try alternative unifications |
| `instantiateMVars` | Substitute assignments | Normalize expression |

Sources: [src/Lean/Meta/Basic.lean:573-575](), [src/Lean/Meta/Basic.lean:584-604]()

## Relationship to Type Class Resolution

Type class resolution makes heavy use of metavariables with specific depth and kind:

```mermaid
graph TB
    subgraph "TC Resolution at Depth N+1"
        Problem["TC Problem:<br/>Coe Nat ?x"]
        CheckDepth["?x at depth N<br/>(owned by caller)"]
        Decision{"Can assign?"}
        
        Problem --> CheckDepth
        CheckDepth --> Decision
        
        Decision -->|"depth N < N+1"| Fail["Cannot assign<br/>Throw isDefEqStuck"]
        Decision -->|"depth N ≥ N+1"| CreateTC["Create synthetic mvars<br/>at depth N+1"]
    end
    
    subgraph "TC Metavariables"
        CreateTC --> TCMVars["?inst₁, ?inst₂, ...<br/>depth = N+1<br/>kind = synthetic"]
        TCMVars --> Solve["Try to synthesize<br/>instances"]
        Solve --> Commit["Commit to first solution"]
    end
    
    Fail -.->|"Caller must"| Progress["Make progress<br/>then retry TC"]
```

Sources: [src/Lean/Meta/SynthInstance.lean:382-389](), [src/Lean/Meta/Basic.lean:128-130](), [src/Lean/MetavarContext.lean:44-54]()

### TC Isolation Example

```mermaid
sequenceDiagram
    participant Elab as Elaborator (depth=0)
    participant MCtx as MetavarContext
    participant TC as synthInstance (depth=1)
    
    Note over Elab: Has ?m at depth 0
    Elab->>TC: Synthesize instance
    TC->>MCtx: withNewMCtxDepth
    MCtx->>MCtx: depth := 1
    
    TC->>MCtx: mkFreshExprMVar (synthetic)
    MCtx->>MCtx: Create ?inst (depth=1)
    
    TC->>TC: Try unify ?m =?= value
    
    alt ?m.depth < 1
        TC->>TC: Cannot assign ?m
        TC-->>Elab: Stuck exception
    else ?m.depth ≥ 1
        TC->>MCtx: assignExprMVar ?m value
        TC-->>Elab: Success
    end
    
    TC->>MCtx: restoreState
    MCtx->>MCtx: depth := 0
```

Sources: [src/Lean/Meta/SynthInstance.lean:260-270](), [src/Lean/MetavarContext.lean:739-749]()

## Summary

The `MetavarContext` provides the foundation for Lean's elaboration and unification systems:

1. **Centralized Registry**: All metavariables (expression and level) are declared and tracked in `MetavarContext`.
2. **Depth Isolation**: Prevents nested problems from interfering with parent problems.
3. **Kind-Based Control**: Different metavariable kinds (`natural`, `synthetic`, `syntheticOpaque`) control unification behavior.
4. **Assignment Tracking**: Maps metavariables to their assigned values or delayed assignments.
5. **Local Context Integration**: Each metavariable knows which free variables it may depend on.
6. **Delayed Assignments**: Handles abstraction of `syntheticOpaque` metavariables for tactic goals.

Sources: [src/Lean/MetavarContext.lean:1-246](), [src/Lean/Meta/Basic.lean:432-575]()

---

# Page: Proof Automation and Tactics

# Proof Automation and Tactics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This page provides an overview of Lean 4's proof automation and tactic system. It describes the infrastructure that supports interactive theorem proving, including the tactic monad stack, core proof manipulation tactics, and automated proof procedures. This page focuses on the architectural organization and key abstractions; for detailed information about specific subsystems, see:

- **Tactic Infrastructure**: [Tactic Infrastructure](#4.1) for `TacticM` monad, goal management, and core tactics.
- **Simplification**: [Simplification System](#4.2) for the `simp` tactic and rewriting.
- **Grind Prover**: [Grind Automated Prover](#4.3) for E-matching and SMT-style reasoning.
- **Specialized Solvers**: [Arithmetic and Bit-Vector Solvers](#4.4) for `omega`, `lia`, and `bv_decide`.

The tactic system sits above the metaprogramming layer (see [Metaprogramming Infrastructure](#3)) and below the user-facing elaboration layer (see [Elaboration Pipeline](#2.3)).

---

## System Architecture

The tactic system is organized into three layers: **infrastructure** (monad and goal management), **core tactics** (basic proof steps), and **automation** (powerful proof search procedures).

### Tactic Monad Hierarchy

```mermaid
graph TB
    MetaM["MetaM<br/>(Lean.Meta.MetaM)"]
    TermElabM["TermElabM<br/>(Lean.Elab.Term.TermElabM)"]
    TacticM["TacticM<br/>(Lean.Elab.Tactic.TacticM)"]
    SimpM["SimpM<br/>(Lean.Meta.Simp.SimpM)"]
    GrindM["GrindM<br/>(Lean.Meta.Grind.GrindM)"]
    
    MetaM --> TermElabM
    TermElabM --> TacticM
    MetaM --> SimpM
    MetaM --> GrindM
    
    TacticM -.runs in.-> TermElabM
    SimpM -.uses.-> MetaM
    GrindM -.uses.-> MetaM
```

**Tactic Monad Hierarchy**

Sources: [src/Lean/Meta/Basic.lean:28-29](), [src/Lean/Elab/Term.lean:64-64](), [src/Lean/Meta/Tactic/Simp/Main.lean:46-46](), [src/Lean/Meta/Basic.lean:106-176]()

The tactic system extends the monad hierarchy with specialized state for proof construction. `MetaM` provides the fundamental goodies: weak head normal form (WHNF), definitional equality checking (isDefEq), type inference, and type class resolution [src/Lean/Meta/Basic.lean:21-29]().

| Monad | Purpose | Key State |
|-------|---------|-----------|
| `TacticM` | Basic tactic execution | Goal stack (`MVarId` list), tactic metadata |
| `SimpM` | Simplification | `Simp.State` (used theorems, cache), `Simp.Context` (config, simp theorems) |
| `GrindM` | Automated proving | `Goal` (E-graph nodes, congruence table, solver state) |

---

## Core Tactic Infrastructure

### Goal Representation

Goals in the tactic system are represented as metavariables (`MVarId`) with associated local contexts. Tactics operate by assigning these metavariables with proof terms.

```mermaid
graph LR
    MVarId["MVarId<br/>(Lean.MVarId)"]
    LocalContext["LocalContext<br/>(Lean.LocalContext)"]
    Type["Target Type<br/>(Lean.Expr)"]
    
    MVarId --> LocalContext
    MVarId --> Type
    
    LocalContext --> Hyp1["h₁ : P"]
    LocalContext --> Hyp2["h₂ : Q"]
    LocalContext --> Hyp3["x : Nat"]
    
    Type --> Goal["⊢ R"]
```

**Goal Structure in TacticM**

Sources: [src/Lean/Environment.lean:15-15](), [src/Lean/Meta/Basic.lean:97-105]()

### Tactic Operations

Core tactic operations manipulate the goal stack and local context. For example, `intro` introduces hypotheses from the goal's target type [src/Init/Tactics.lean:50-50](), while `subst` performs substitution based on local equalities [src/Init/Tactics.lean:171-171]().

| Operation | Syntax/Function | Purpose |
|-----------|----------------|---------|
| `intro` | `intro x` | Introduce hypothesis [src/Init/Tactics.lean:50-50]() |
| `intros` | `intros` | Repeatedly introduce hypotheses [src/Init/Tactics.lean:109-109]() |
| `revert` | `revert x` | Inverse of intro [src/Init/Tactics.lean:121-121]() |
| `clear` | `clear x` | Remove hypothesis [src/Init/Tactics.lean:127-127]() |
| `subst` | `subst x` | Substitute hypothesis [src/Init/Tactics.lean:171-171]() |
| `assumption` | `assumption` | Solve via hypothesis [src/Init/Tactics.lean:183-183]() |

---

## Automation Systems Overview

### 1. Simplification Engine (`simp`)

The `simp` tactic performs equational rewriting. It uses `SimpTheorems` stored in discrimination trees for efficient matching [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-154]().

- **SimpM**: A monad specialized for simplification tasks [src/Lean/Meta/Tactic/Simp/Main.lean:46-46]().
- **Rewriting**: The core loop tries to apply theorems until no further progress is made [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-160]().
- **Simprocs**: Custom procedures that can be triggered by specific patterns [src/Lean/Meta/Tactic/Simp/Main.lean:130-133]().

Sources: [src/Lean/Meta/Tactic/Simp/Main.lean:18-55](), [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-154]()

### 2. Grind Automated Prover

The `grind` system provides SMT-style automated reasoning. It manages an E-graph to track equalities and uses E-matching to instantiate theorems.

- **GrindM**: The monad managing the prover state.
- **E-graph**: Tracks congruence closure and equivalence classes.
- **Smart Unfolding**: Uses auxiliary definitions (suffix `_sunfold`) to handle structural recursion efficiently during reduction [src/Lean/Meta/WHNF.lean:48-59]().

Sources: [src/Lean/Meta/WHNF.lean:48-74]()

### 3. Specialized Decision Procedures

Lean includes tactics for specific domains like linear arithmetic and bit-vectors.

- **Arithmetic**: The `omega` and `lia` solvers handle linear integer arithmetic [src/Lean/Meta/ExprDefEq.lean:157-157]().
- **Bit-Vectors**: The `bv_decide` tactic uses bit-blasting to transform bit-vector goals into SAT problems.

---

## Integration with Elaboration

Tactics are integrated into the elaboration pipeline. When the elaborator encounters a `by` block, it invokes the tactic engine to produce a proof term (`Expr`) that fills the metavariable associated with the goal.

```mermaid
graph TB
    UserTactic["User Proof<br/>(by intro x; ...)"]
    TacticSyntax["Syntax<br/>(Lean.Parser.Tactic)"]
    TacticElab["Tactic Elaboration<br/>(Lean.Elab.Tactic.evalTactic)"]
    MetaOps["Meta Operations<br/>(Lean.Meta.isDefEq)"]
    ProofTerm["Proof Term<br/>(Lean.Expr)"]
    
    UserTactic --> TacticSyntax
    TacticSyntax --> TacticElab
    TacticElab --> MetaOps
    MetaOps --> ProofTerm
```

**Tactic Execution in Elaboration**

Sources: [src/Init/Tactics.lean:11-18](), [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Elab/Tactic/Induction.lean:83-108]()

### Incremental Elaboration
Lean 4 supports incremental elaboration for tactics, marked by the `[incremental]` attribute [src/Lean/Elab/Term.lean:37-41](). This allows the system to reuse previous results for tactic blocks if the preceding state remains unchanged [src/Lean/Elab/Command.lean:52-61]().

Sources: [src/Lean/Elab/Term.lean:37-62](), [src/Lean/Elab/Command.lean:52-61]()

---

## Proof Construction and Reduction

Tactics build proofs by manipulating `Expr` objects. The `MetaM` monad provides the logic for reduction and equality checking:

- **WHNF (Weak Head Normal Form)**: Reducing terms to their head normal form while respecting transparency levels (reducible, instances, default) [src/Lean/Meta/Basic.lean:159-163]().
- **isDefEq**: Checking if two terms are definitionally equal, which is central to theorem application [src/Lean/Meta/ExprDefEq.lean:47-51]().
- **Structure Eta**: `isDefEq` supports eta-reduction for structures, allowing `s =?= { field1 := s.1, ... }` [src/Lean/Meta/ExprDefEq.lean:129-160]().

Sources: [src/Lean/Meta/Basic.lean:159-176](), [src/Lean/Meta/ExprDefEq.lean:16-83](), [src/Lean/Meta/WHNF.lean:178-187]()

---

## Performance and Configuration

Tactic behavior is controlled via `Options`. Key performance-related options include:
- `maxHeartbeats`: Limits the computation per command to prevent hangs [src/Lean/CoreM.lean:30-33]().
- `smartUnfolding`: Enables optimized unfolding for recursive functions [src/Lean/Meta/WHNF.lean:56-59]().
- `backward.isDefEq.respectTransparency`: Controls transparency behavior during implicit argument unification to balance performance and user intuition [src/Lean/Meta/ExprDefEq.lean:47-51]().

Sources: [src/Lean/CoreM.lean:30-33](), [src/Lean/Meta/WHNF.lean:56-59](), [src/Lean/Meta/ExprDefEq.lean:47-83]()

---

# Page: Tactic Infrastructure

# Tactic Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Meta/Defs.lean](src/Init/Meta/Defs.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/Attributes.lean](src/Lean/Attributes.lean)
- [src/Lean/Class.lean](src/Lean/Class.lean)
- [src/Lean/Compiler/InitAttr.lean](src/Lean/Compiler/InitAttr.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/Match.lean](src/Lean/Elab/Match.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/RecommendedSpelling.lean](src/Lean/Elab/RecommendedSpelling.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Do/VCGen/Split.lean](src/Lean/Elab/Tactic/Do/VCGen/Split.lean)
- [src/Lean/Elab/Tactic/Doc.lean](src/Lean/Elab/Tactic/Doc.lean)
- [src/Lean/Elab/Tactic/ElabTerm.lean](src/Lean/Elab/Tactic/ElabTerm.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Tactic/LibrarySearch.lean](src/Lean/Elab/Tactic/LibrarySearch.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Elab/Util.lean](src/Lean/Elab/Util.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/KeyedDeclsAttribute.lean](src/Lean/KeyedDeclsAttribute.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/ArgsPacker.lean](src/Lean/Meta/ArgsPacker.lean)
- [src/Lean/Meta/Coe.lean](src/Lean/Meta/Coe.lean)
- [src/Lean/Meta/IndPredBelow.lean](src/Lean/Meta/IndPredBelow.lean)
- [src/Lean/Meta/LazyDiscrTree.lean](src/Lean/Meta/LazyDiscrTree.lean)
- [src/Lean/Meta/Match/Basic.lean](src/Lean/Meta/Match/Basic.lean)
- [src/Lean/Meta/Match/CaseValues.lean](src/Lean/Meta/Match/CaseValues.lean)
- [src/Lean/Meta/Match/Match.lean](src/Lean/Meta/Match/Match.lean)
- [src/Lean/Meta/Match/MatchEqs.lean](src/Lean/Meta/Match/MatchEqs.lean)
- [src/Lean/Meta/Match/MatchEqsExt.lean](src/Lean/Meta/Match/MatchEqsExt.lean)
- [src/Lean/Meta/Match/MatchPatternAttr.lean](src/Lean/Meta/Match/MatchPatternAttr.lean)
- [src/Lean/Meta/Match/MatcherApp/Transform.lean](src/Lean/Meta/Match/MatcherApp/Transform.lean)
- [src/Lean/Meta/Match/MatcherInfo.lean](src/Lean/Meta/Match/MatcherInfo.lean)
- [src/Lean/Meta/Match/Rewrite.lean](src/Lean/Meta/Match/Rewrite.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/Congr.lean](src/Lean/Meta/Tactic/Congr.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/FunInd.lean](src/Lean/Meta/Tactic/FunInd.lean)
- [src/Lean/Meta/Tactic/LibrarySearch.lean](src/Lean/Meta/Tactic/LibrarySearch.lean)
- [src/Lean/Meta/Tactic/Refl.lean](src/Lean/Meta/Tactic/Refl.lean)
- [src/Lean/Meta/Tactic/Rewrites.lean](src/Lean/Meta/Tactic/Rewrites.lean)
- [src/Lean/Parser/Attr.lean](src/Lean/Parser/Attr.lean)
- [src/Lean/Parser/Level.lean](src/Lean/Parser/Level.lean)
- [src/Lean/Parser/Tactic.lean](src/Lean/Parser/Tactic.lean)
- [src/Lean/Parser/Tactic/Doc.lean](src/Lean/Parser/Tactic/Doc.lean)
- [src/Lean/Parser/Term/Doc.lean](src/Lean/Parser/Term/Doc.lean)
- [src/Lean/ParserCompiler.lean](src/Lean/ParserCompiler.lean)
- [src/Lean/PrivateName.lean](src/Lean/PrivateName.lean)
- [src/Lean/ProjFns.lean](src/Lean/ProjFns.lean)
- [src/Lean/ReducibilityAttrs.lean](src/Lean/ReducibilityAttrs.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/issue13705_dedup.lean](tests/elab/issue13705_dedup.lean)
- [tests/elab/issue13705_nested.lean](tests/elab/issue13705_nested.lean)
- [tests/elab/issue13705_nested.lean.out.expected](tests/elab/issue13705_nested.lean.out.expected)
- [tests/elab/library_search_all.lean](tests/elab/library_search_all.lean)
- [tests/elab/matchMissingCase.lean](tests/elab/matchMissingCase.lean)
- [tests/elab/nested_match_slowdown.lean](tests/elab/nested_match_slowdown.lean)
- [tests/elab/vcgenMatchDiscrEq.lean](tests/elab/vcgenMatchDiscrEq.lean)
- [tests/elab_fail/matchUnknownFVarBug.lean.out.expected](tests/elab_fail/matchUnknownFVarBug.lean.out.expected)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)
- [tests/server_interactive/issue13705.lean](tests/server_interactive/issue13705.lean)
- [tests/server_interactive/issue13705.lean.out.expected](tests/server_interactive/issue13705.lean.out.expected)
- [tests/server_interactive/issue13705_exact.lean](tests/server_interactive/issue13705_exact.lean)
- [tests/server_interactive/issue13705_exact.lean.out.expected](tests/server_interactive/issue13705_exact.lean.out.expected)

</details>



The Tactic Infrastructure provides the foundational system for implementing and executing tactics in Lean 4. This includes the core tactic monad, goal management, tactic elaboration, and incremental execution support. Tactics are metaprograms that manipulate proof goals (metavariables) to construct terms and proofs.

## Core Tactic Monad and Types

The tactic system is built around the `TacticM` monad, which extends term elaboration with goal-oriented proof construction capabilities.

Title: TacticM Monad Structure
```mermaid
graph TD
    subgraph "Monad Hierarchy"
        CoreM["CoreM"] --> MetaM["MetaM"]
        MetaM --> TermElabM["TermElabM"]
        TermElabM --> TacticM["TacticM"]
    end

    subgraph "TacticM Entities"
        Context["Context (Lean.Elab.Tactic.Context)"]
        State["State (Lean.Elab.Tactic.State)"]
        TacticM -- "ReaderT" --> Context
        TacticM -- "StateRefT" --> State
    end

    Context --> elaborator["elaborator : Name"]
    State --> goals["goals : List MVarId"]
    State --> messages["messages : MessageLog"]
```

`TacticM` is defined as `ReaderT Context $ StateRefT State TermElabM`. The `Context` tracks the current elaborator and recursion depth, while the `State` primarily manages the list of active goals represented as `MVarId`s.

Sources: [src/Lean/Elab/Tactic/Basic.lean:32-55](), [src/Lean/Elab/Command.lean:27-40]()

## Goal Management System

The tactics infrastructure provides a system for manipulating the "tactic state," which is essentially a list of unassigned metavariables.

Title: Goal State Management
```mermaid
graph TD
    MVarId["MVarId (Metavariable ID)"]
    
    subgraph "State Operations"
        getGoals["getGoals"] --> L["List MVarId"]
        setGoals["setGoals"] -- "Updates" --> TState["Tactic.State"]
        pruneSolved["pruneSolvedGoals"] -- "Removes" --> Assigned["Assigned MVars"]
    end

    subgraph "Goal Transformation"
        admitGoal["admitGoal"] --> LabeledSorry["mkLabeledSorry"]
        evalAlt["evalAlt"] -- "Sets goals to" --> mvarId["mvarId"]
    end
```

Key goal management functions include:
- `getGoals` and `setGoals`: Access and update the current list of goals in `Tactic.State` [src/Lean/Elab/Tactic/Basic.lean:72-80]().
- `pruneSolvedGoals`: Filters out metavariables that have already been assigned a value [src/Lean/Elab/Tactic/Basic.lean:17-28]().
- `admitGoal`: Closes a goal using a `sorry` term [src/Lean/Elab/Tactic/Induction.lean:105-108]().
- `evalAlt`: Used in tactics like `induction` or `cases` to execute a tactic block against a specific sub-goal [src/Lean/Elab/Tactic/Induction.lean:83-108]().

Sources: [src/Lean/Elab/Tactic/Basic.lean:17-80](), [src/Lean/Elab/Tactic/Induction.lean:83-108]()

## Tactic Elaboration and Framework

Tactic elaboration transforms `Syntax` into `TacticM Unit`. This is governed by the `Tactic` type and the `builtin_tactic` attribute.

Title: Tactic Elaboration Flow
```mermaid
graph TD
    Syntax["Syntax (Tactic Script)"] --> elabTactic["elabTactic (Main Entry)"]
    elabTactic --> evalTactic["evalTactic (Dispatcher)"]
    
    subgraph "Dispatch Mechanism"
        evalTactic -- "Lookup" --> TAttribute["@[builtin_tactic]"]
        TAttribute --> SpecificEval["evalIntro / evalApply / ..."]
    end

    subgraph "Context Setup"
        SpecificEval --> withTacticInfo["withTacticInfoContext"]
        withTacticInfo --> InfoTree["InfoTree (IDE Support)"]
    end
```

The `evalTactic` function is the central dispatcher. It looks up the appropriate elaborator based on the `Syntax` kind. Tactics like `intro`, `apply`, and `exact` are registered using the `builtin_tactic` attribute [src/Lean/Elab/Tactic/BuiltinTactic.lean:23-28]().

Sources: [src/Lean/Elab/Tactic/Basic.lean:250-350](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:23-30]()

## Core Tactics and Implementation

Lean provides a set of fundamental tactics implemented directly in the core infrastructure.

| Tactic | Function Name | Purpose |
| :--- | :--- | :--- |
| `intro` | `evalIntro` | Introduces binders from the goal into the local context. |
| `assumption` | `evalAssumption` | Attempts to close the goal using a hypothesis from the context. |
| `contradiction` | `evalContradiction` | Closes the goal by finding a logical contradiction in the context. |
| `induction` | `evalInduction` | Performs induction on a term using an eliminator. |
| `cases` | `evalCases` | Performs case analysis on a term. |

The `induction` and `cases` tactics utilize the `ElimApp` module to construct applications of recursors or custom eliminators [src/Lean/Elab/Tactic/Induction.lean:112-165]().

Sources: [src/Init/Tactics.lean:50-208](), [src/Lean/Elab/Tactic/Induction.lean:112-165]()

## Incremental Tactic Execution

Lean 4 supports incremental elaboration within tactic blocks. This allows the language server to reuse previous tactic states when a user edits a script, rather than re-executing the entire block.

Title: Incremental Reuse Logic
```mermaid
graph TD
    subgraph "Incremental Context"
        tacSnap["tacSnap? (SnapshotBundle)"]
        oldNext["oldNext?"]
        oldInner["oldInner?"]
    end

    evalSepTactics["evalSepTactics"] --> goEven["goEven (Execute Step)"]
    goEven -- "Check" --> reuse["withNarrowedTacticReuse"]
    
    reuse -- "Match" --> Reusable["reusableResult? (State Reuse)"]
    reuse -- "Mismatch" --> Execute["evalTactic (Fresh Execution)"]
    
    Execute --> Promise["IO.Promise (New Snapshot)"]
    Promise --> next["nextCmdSnap?"]
```

Incremental execution is managed by `evalSepTactics` [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-150](). It uses "snapshot bundles" (`tacSnap?`) to track the state between tactic steps:
1. **`goEven`**: Processes a tactic step. It checks if the tactic syntax is unchanged.
2. **Reuse**: If unchanged, it retrieves the `State` from the previous `Snapshot` and resolves a promise to signal completion without re-execution [src/Lean/Elab/Tactic/BuiltinTactic.lean:79-87]().
3. **Execution**: If changed, it executes the tactic and creates a new snapshot for subsequent steps [src/Lean/Elab/Tactic/BuiltinTactic.lean:116-132]().

Sources: [src/Lean/Elab/Tactic/BuiltinTactic.lean:36-154](), [src/Lean/Language/Lean.lean:81-128]()

## Integration with Language Processing

Tactics are ultimately invoked by the command elaborator when it encounters a `by` block or a `theorem` declaration.

Title: Command to Tactic Transition
```mermaid
graph TD
    elabCommand["elabCommandTopLevel"] --> elabTheorem["elabTheorem"]
    elabTheorem --> elabTerm["elabTerm (with expected type)"]
    elabTerm -- "Found 'by'" --> evalTactic["evalTactic"]
    
    subgraph "Environment Branching"
        addConstAsync["addConstAsync"] --> AsyncBranch["Async Branch (Elaboration)"]
        AsyncBranch --> Kernel["addDeclCore (Kernel Check)"]
    end
```

The `Environment` supports branching via `addConstAsync`, allowing theorems to be elaborated and proof-checked by tactics in parallel [src/Lean/Environment.lean:33-73](). During this process, the `DeclNameGenerator` ensures that auxiliary names (like those generated by `as_aux_lemma`) are unique across branches [src/Lean/CoreM.lean:75-131]().

Sources: [src/Lean/Environment.lean:33-73](), [src/Lean/CoreM.lean:75-131](), [src/Lean/Elab/MutualDef.lean:54-70]()

---

# Page: Simplification System

# Simplification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Compiler/NameMangling.lean](src/Lean/Compiler/NameMangling.lean)
- [src/Lean/Elab/PreDefinition/WF/Preprocess.lean](src/Lean/Elab/PreDefinition/WF/Preprocess.lean)
- [src/Lean/Elab/Tactic/AsAuxLemma.lean](src/Lean/Elab/Tactic/AsAuxLemma.lean)
- [src/Lean/Elab/Tactic/BoolToPropSimps.lean](src/Lean/Elab/Tactic/BoolToPropSimps.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/NormCast.lean](src/Lean/Elab/Tactic/NormCast.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/SimpTrace.lean](src/Lean/Elab/Tactic/SimpTrace.lean)
- [src/Lean/Elab/Tactic/Simpa.lean](src/Lean/Elab/Tactic/Simpa.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Elab/Tactic/TreeTacAttr.lean](src/Lean/Elab/Tactic/TreeTacAttr.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/CasesInfo.lean](src/Lean/Meta/CasesInfo.lean)
- [src/Lean/Meta/Constructions/CtorElim.lean](src/Lean/Meta/Constructions/CtorElim.lean)
- [src/Lean/Meta/Constructions/CtorIdx.lean](src/Lean/Meta/Constructions/CtorIdx.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Simp.lean](src/Lean/Meta/Tactic/Simp.lean)
- [src/Lean/Meta/Tactic/Simp/Attr.lean](src/Lean/Meta/Tactic/Simp/Attr.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/BitVec.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/BitVec.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Char.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Char.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Core.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Core.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Fin.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Fin.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Int.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Int.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/MethodSpecs.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/MethodSpecs.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Nat.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Nat.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/SInt.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/SInt.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/String.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/String.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/UInt.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/UInt.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/RegisterCommand.lean](src/Lean/Meta/Tactic/Simp/RegisterCommand.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [src/Std/Tactic/BVDecide/Syntax.lean](src/Std/Tactic/BVDecide/Syntax.lean)
- [tests/elab/dsimpBackwardDefEqTrace.lean](tests/elab/dsimpBackwardDefEqTrace.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/simprocString.lean](tests/elab/simprocString.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



## Purpose and Scope

This document describes Lean's simplification system, which powers the `simp`, `dsimp`, and `simp_all` tactics. The simplification system provides equational rewriting using a collection of theorems (SimpTheorems) and programmable simplification procedures (Simprocs).

For information about the tactic infrastructure that hosts `simp`, see [Tactic Infrastructure](#4.1). For alternative automated reasoning systems, see [Grind Automated Prover](#4.3) and [Arithmetic and Bit-Vector Solvers](#4.4).

---

## Architecture Overview

The simplification system is built on the `SimpM` monad, which provides access to simplification theorems, configuration, and stateful caching. The core architecture consists of three main components: Context, State, and Methods.

### SimpM Monad Stack

```mermaid
graph TB
    SimpM["SimpM α"]
    MethodsRef["ReaderT MethodsRef"]
    Context["ReaderT Context"]
    State["StateRefT State"]
    MetaM["MetaM"]
    
    SimpM --> MethodsRef
    MethodsRef --> Context
    Context --> State
    State --> MetaM
    
    MethodsRef -.contains.-> Methods["Methods<br/>• pre: Simproc<br/>• post: Simproc<br/>• dpre: DSimproc<br/>• dpost: DSimproc<br/>• discharge?"]
    
    Context -.contains.-> ContextData["Context<br/>• config: Config<br/>• simpTheorems: SimpTheoremsArray<br/>• congrTheorems: SimpCongrTheorems<br/>• parent?: Option Expr<br/>• dischargeDepth: UInt32"]
    
    State -.contains.-> StateData["State<br/>• cache: Cache<br/>• congrCache: CongrCache<br/>• usedTheorems: UsedSimps<br/>• numSteps: Nat<br/>• diag: Diagnostics"]
```

**Diagram: SimpM Monad Stack and Components**

The `SimpM` monad is defined as a stack of reader and state monads that provide different capabilities to the simplification procedures.

Sources: [src/Lean/Meta/Tactic/Simp/Types.lean:261-279]()

### Main Simplification Functions

The simplification system exposes two main entry points:

| Function | Type | Purpose |
|----------|------|---------|
| `simp` | `Expr → SimpM Result` | Simplifies an expression using both definitional and propositional equalities |
| `dsimp` | `Expr → SimpM Expr` | Simplifies using only definitional equalities (no proof generation) |

The `Result` type contains the simplified expression and an optional proof of equality:

```lean
structure Result where
  expr           : Expr
  proof?         : Option Expr := none
  cache          : Bool := true
```

Sources: [src/Lean/Meta/Tactic/Simp/Types.lean:25-37](), [src/Lean/Meta/Tactic/Simp/Main.lean:1143-1226]()

---

## Simp Theorems

Simp theorems are the fundamental rewrite rules used by the simplification system. They are stored in discrimination trees for efficient retrieval based on expression patterns.

### SimpTheorem Structure

```mermaid
graph LR
    SimpTheorem["SimpTheorem"]
    
    SimpTheorem --> keys["keys: Array SimpTheoremKey<br/>(discrimination tree keys)"]
    SimpTheorem --> levelParams["levelParams: Array Name<br/>(universe parameters)"]
    SimpTheorem --> proof["proof: Expr<br/>(proof term)"]
    SimpTheorem --> priority["priority: Nat<br/>(application priority)"]
    SimpTheorem --> post["post: Bool<br/>(pre vs post simp)"]
    SimpTheorem --> perm["perm: Bool<br/>(permutation theorem)"]
    SimpTheorem --> origin["origin: Origin<br/>(source identifier)"]
    SimpTheorem --> rfl["rfl: Bool<br/>(defeq theorem)"]
```

**Diagram: SimpTheorem Structure**

Sources: [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:155-184]()

### Origin Tracking

The `Origin` type identifies where a simp theorem comes from:

| Origin Variant | Description | Example |
|----------------|-------------|---------|
| `.decl declName post inv` | Global declaration | Standard library theorem |
| `.fvar fvarId` | Local hypothesis | Hypothesis in current goal |
| `.stx id ref` | User-provided proof term | Term in `simp [h]` syntax |
| `.other name` | Other sources | Auto-generated theorems |

Sources: [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:69-91]()

### Discrimination Tree Indexing

```mermaid
graph TB
    subgraph "SimpTheorems Structure"
        SimpTheorems["SimpTheorems"]
        pre["pre: SimpTheoremTree<br/>(pre-order theorems)"]
        post["post: SimpTheoremTree<br/>(post-order theorems)"]
        toUnfold["toUnfold: NameSet<br/>(declarations to unfold)"]
        erased["erased: PHashSet Origin<br/>(erased theorems)"]
    end
    
    subgraph "DiscrTree Indexing"
        Tree["SimpTheoremTree<br/>(DiscrTree SimpTheorem)"]
        Keys["Keys from LHS patterns"]
        Retrieval["getMatch(e) → Array SimpTheorem"]
    end
    
    SimpTheorems --> pre
    SimpTheorems --> post
    pre --> Tree
    post --> Tree
    Tree --> Keys
    Keys --> Retrieval
```

**Diagram: SimpTheorems Organization and Indexing**

Simp theorems are indexed in discrimination trees by the pattern on the left-hand side of the equality. This allows efficient retrieval of applicable theorems for a given expression without checking every theorem.

Sources: [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:502-529]()

---

## Simplification Procedures (Simprocs)

Simprocs are user-defined or built-in procedures that extend the simplification system with programmable rewriting logic.

### Simproc Architecture

```mermaid
graph TB
    subgraph "Simproc Types"
        Simproc["Simproc = Expr → SimpM Step"]
        DSimproc["DSimproc = Expr → SimpM DStep"]
    end
    
    subgraph "Step Result"
        Done["done: Return result immediately"]
        Visit["visit: Simplify result further"]
        Continue["continue: Process subexpressions"]
    end
    
    Simproc --> Done
    Simproc --> Visit
    Simproc --> Continue
```

**Diagram: Simproc Architecture**

A `Simproc` returns a `Step` that directs the simplifier:
- `.done r`: Return result `r` without further simplification.
- `.visit r`: Simplify result `r` recursively.
- `.continue e?`: Continue with subexpression simplification, optionally with a new expression.

Sources: [src/Lean/Meta/Tactic/Simp/Types.lean:307-334]()

---

## Rewriting Process

The core rewriting process applies simp theorems to expressions through the `tryTheorem?` function.

### Theorem Application Pipeline

```mermaid
graph TB
    Start["tryTheorem?(e, thm)"]
    
    CreateMCtx["Create fresh metavariable context"]
    Instantiate["Instantiate theorem with fresh mvars"]
    GetLHS["Extract LHS from theorem type"]
    Unify["isDefEq(lhs, e)"]
    
    UnifyFail["Unification failed"]
    UnifySuccess["Unification succeeded"]
    
    SynthArgs["synthesizeArgs: Discharge hypotheses<br/>• Type class instances<br/>• Propositional conditions"]
    
    SynthFail["Synthesis failed"]
    SynthSuccess["All arguments synthesized"]
    
    GetRHS["Extract RHS from instantiated type"]
    CheckPerm["Check permutation (if perm = true)"]
    CheckACLt["acLt(rhs, e)?"]
    
    PermReject["Reject permutation"]
    BuildResult["Build Result with proof"]
    
    Start --> CreateMCtx
    CreateMCtx --> Instantiate
    Instantiate --> GetLHS
    GetLHS --> Unify
    
    Unify -->|No| UnifyFail
    Unify -->|Yes| UnifySuccess
    UnifySuccess --> SynthArgs
    
    SynthArgs -->|Failed| SynthFail
    SynthArgs -->|Success| SynthSuccess
    
    SynthSuccess --> GetRHS
    GetRHS --> CheckPerm
    
    CheckPerm -->|perm=false| BuildResult
    CheckPerm -->|perm=true| CheckACLt
    CheckACLt -->|No| PermReject
    CheckACLt -->|Yes| BuildResult
```

**Diagram: Theorem Application Pipeline**

Sources: [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-154]()

### Discharge Procedures

When simp theorems have hypotheses (conditional rewrite rules), the simplifier must discharge them. The `discharge?'` function handles maximum depth checks and ensures proof assignment.

| Discharge Method | Description |
|------------------|-------------|
| `synthesizeArgs` | Orchestrates TC synthesis and the discharger. |
| `discharge?'` | Invokes the `discharge?` method from `Methods`. |
| `synthesizeInstance` | For type class instance arguments using `trySynthInstance`. |

Sources: [src/Lean/Meta/Tactic/Simp/Rewrite.lean:32-56](), [src/Lean/Meta/Tactic/Simp/Rewrite.lean:58-95](), [src/Lean/Meta/Tactic/Simp/Rewrite.lean:97-107]()

---

## Simplification Loop

The simplification loop applies pre-methods, simplifies subexpressions (using congruence), and then applies post-methods.

### Pre and Post Simplification

```mermaid
graph TB
    Enter["Enter simp(e)"]
    
    CheckCache["Check cache for e"]
    CacheHit["Return cached result"]
    
    PreMethods["Apply pre methods<br/>• rewritePre<br/>• simpMatch<br/>• userPreSimprocs"]
    
    PreDone["Pre returned .done"]
    PreVisit["Pre returned .visit"]
    PreContinue["Pre returned .continue"]
    
    Congruence["Apply congruence lemmas<br/>Simplify subexpressions"]
    
    PostMethods["Apply post methods<br/>• rewritePost<br/>• userPostSimprocs<br/>• simpGround<br/>• simpArith"]
    
    PostDone["Post returned .done"]
    PostVisit["Post returned .visit"]
    PostContinue["Post returned .continue"]
    
    StoreCache["Store result in cache"]
    Return["Return result"]
    
    Enter --> CheckCache
    CheckCache -->|Hit| CacheHit
    CheckCache -->|Miss| PreMethods
    
    PreMethods --> PreDone
    PreMethods --> PreVisit
    PreMethods --> PreContinue
    
    PreDone --> StoreCache
    PreVisit -->|e'| Enter
    PreContinue --> Congruence
    
    Congruence --> PostMethods
    
    PostMethods --> PostDone
    PostMethods --> PostVisit
    PostMethods --> PostContinue
    
    PostDone --> StoreCache
    PostVisit -->|e'| Enter
    PostContinue --> StoreCache
    
    StoreCache --> Return
    CacheHit --> Return
```

**Diagram: Simplification Loop with Pre/Post Methods**

Sources: [src/Lean/Meta/Tactic/Simp/Main.lean:1143-1226]()

---

## Definitional Simplification (dsimp)

The `dsimp` tactic performs simplification using only definitional equalities, without generating proof terms.

### Key Differences from simp

| Aspect | `simp` | `dsimp` |
|--------|--------|---------|
| Equalities | Propositional + Definitional | Definitional only |
| Proof generation | Yes (`Result.proof?`) | No |
| Theorem filtering | All theorems | Only `rfl` theorems |
| Transparency | Reducible (usually) | Reducible/Instances |

The `rfl` field on `SimpTheorem` indicates whether the theorem is an `@[defeq]` theorem or has proof `rfl` or `Eq.refl`.

Sources: [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean:174-176](), [src/Lean/Meta/Tactic/Simp/Main.lean:21-24](), [src/Lean/Meta/Tactic/Simp/Types.lean:19-22]()

---

## Simp Variants

### simp_all

The `simp_all` tactic iteratively simplifies both hypotheses and the goal until reaching a fixed point.

```mermaid
graph TB
    Start["simp_all"]
    Init["Initialize entries from hypotheses"]
    Loop["Loop until fixed point"]
    SimplifyEntries["Simplify hypotheses using others"]
    SimplifyTarget["Simplify target"]
    CheckModified{"Modified?"}
    ReassertHyps["Re-assert modified hypotheses"]
    Done["Return new goal"]
    
    Start --> Init
    Init --> Loop
    Loop --> SimplifyEntries
    SimplifyEntries --> SimplifyTarget
    SimplifyTarget --> CheckModified
    CheckModified -->|Yes| Loop
    CheckModified -->|No| ReassertHyps
    ReassertHyps --> Done
```

**Diagram: simp_all Algorithm**

Sources: [src/Lean/Meta/Tactic/Simp/SimpAll.lean:39-148]()

---

## Configuration

The `Simp.Config` structure controls simplification behavior, including which reductions (beta, iota, zeta) are performed and how projections are handled.

| Option | Type | Description |
|--------|------|-------------|
| `zetaDelta` | Bool | Unfold all let-declarations. |
| `beta` | Bool | Reduce beta redexes. |
| `iota` | Bool | Reduce match expressions. |
| `proj` | Bool | Reduce projections. |
| `arith` | Bool | Enable arithmetic simplification. |

Sources: [src/Lean/Meta/Basic.lean:106-180](), [src/Lean/Meta/Tactic/Simp/Types.lean:141-174]()

---

# Page: Grind Automated Prover

# Grind Automated Prover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Grind.lean](src/Init/Grind.lean)
- [src/Init/Grind/AC.lean](src/Init/Grind/AC.lean)
- [src/Init/Grind/Attr.lean](src/Init/Grind/Attr.lean)
- [src/Init/Grind/Interactive.lean](src/Init/Grind/Interactive.lean)
- [src/Init/Grind/Lemmas.lean](src/Init/Grind/Lemmas.lean)
- [src/Init/Grind/Module.lean](src/Init/Grind/Module.lean)
- [src/Init/Grind/Module/Basic.lean](src/Init/Grind/Module/Basic.lean)
- [src/Init/Grind/Module/Envelope.lean](src/Init/Grind/Module/Envelope.lean)
- [src/Init/Grind/Module/NatModuleNorm.lean](src/Init/Grind/Module/NatModuleNorm.lean)
- [src/Init/Grind/Module/OfNatModule.lean](src/Init/Grind/Module/OfNatModule.lean)
- [src/Init/Grind/Norm.lean](src/Init/Grind/Norm.lean)
- [src/Init/Grind/Ordered/Field.lean](src/Init/Grind/Ordered/Field.lean)
- [src/Init/Grind/Ordered/Int.lean](src/Init/Grind/Ordered/Int.lean)
- [src/Init/Grind/Ordered/Module.lean](src/Init/Grind/Ordered/Module.lean)
- [src/Init/Grind/Ordered/Order.lean](src/Init/Grind/Ordered/Order.lean)
- [src/Init/Grind/Ordered/Ring.lean](src/Init/Grind/Ordered/Ring.lean)
- [src/Init/Grind/Ring/Basic.lean](src/Init/Grind/Ring/Basic.lean)
- [src/Init/Grind/Ring/Envelope.lean](src/Init/Grind/Ring/Envelope.lean)
- [src/Init/Grind/Ring/Field.lean](src/Init/Grind/Ring/Field.lean)
- [src/Init/Grind/Tactics.lean](src/Init/Grind/Tactics.lean)
- [src/Init/Grind/Util.lean](src/Init/Grind/Util.lean)
- [src/Init/GrindInstances/Nat.lean](src/Init/GrindInstances/Nat.lean)
- [src/Init/GrindInstances/Ring/Nat.lean](src/Init/GrindInstances/Ring/Nat.lean)
- [src/Lean/Elab/Tactic/Grind.lean](src/Lean/Elab/Tactic/Grind.lean)
- [src/Lean/Elab/Tactic/Grind/Basic.lean](src/Lean/Elab/Tactic/Grind/Basic.lean)
- [src/Lean/Elab/Tactic/Grind/BuiltinTactic.lean](src/Lean/Elab/Tactic/Grind/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Grind/Cbv.lean](src/Lean/Elab/Tactic/Grind/Cbv.lean)
- [src/Lean/Elab/Tactic/Grind/DSimp.lean](src/Lean/Elab/Tactic/Grind/DSimp.lean)
- [src/Lean/Elab/Tactic/Grind/Main.lean](src/Lean/Elab/Tactic/Grind/Main.lean)
- [src/Lean/Elab/Tactic/Grind/Param.lean](src/Lean/Elab/Tactic/Grind/Param.lean)
- [src/Lean/Elab/Tactic/Grind/Rewrite.lean](src/Lean/Elab/Tactic/Grind/Rewrite.lean)
- [src/Lean/Elab/Tactic/Grind/Sym.lean](src/Lean/Elab/Tactic/Grind/Sym.lean)
- [src/Lean/Meta/Sym/Simp/Attr.lean](src/Lean/Meta/Sym/Simp/Attr.lean)
- [src/Lean/Meta/Tactic/Grind.lean](src/Lean/Meta/Tactic/Grind.lean)
- [src/Lean/Meta/Tactic/Grind/AC.lean](src/Lean/Meta/Tactic/Grind/AC.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Eq.lean](src/Lean/Meta/Tactic/Grind/AC/Eq.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Internalize.lean](src/Lean/Meta/Tactic/Grind/AC/Internalize.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Proof.lean](src/Lean/Meta/Tactic/Grind/AC/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Seq.lean](src/Lean/Meta/Tactic/Grind/AC/Seq.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Types.lean](src/Lean/Meta/Tactic/Grind/AC/Types.lean)
- [src/Lean/Meta/Tactic/Grind/AC/Util.lean](src/Lean/Meta/Tactic/Grind/AC/Util.lean)
- [src/Lean/Meta/Tactic/Grind/Action.lean](src/Lean/Meta/Tactic/Grind/Action.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/MBTC.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/MBTC.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Model.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Model.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/FieldNormNum.lean](src/Lean/Meta/Tactic/Grind/Arith/FieldNormNum.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/LinearM.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/LinearM.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/MBTC.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/MBTC.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Model.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Model.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/OfNatModule.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/OfNatModule.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/PP.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/PP.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/ModelUtil.lean](src/Lean/Meta/Tactic/Grind/Arith/ModelUtil.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Simproc.lean](src/Lean/Meta/Tactic/Grind/Arith/Simproc.lean)
- [src/Lean/Meta/Tactic/Grind/Attr.lean](src/Lean/Meta/Tactic/Grind/Attr.lean)
- [src/Lean/Meta/Tactic/Grind/BitVec.lean](src/Lean/Meta/Tactic/Grind/BitVec.lean)
- [src/Lean/Meta/Tactic/Grind/CasesMatch.lean](src/Lean/Meta/Tactic/Grind/CasesMatch.lean)
- [src/Lean/Meta/Tactic/Grind/CastLike.lean](src/Lean/Meta/Tactic/Grind/CastLike.lean)
- [src/Lean/Meta/Tactic/Grind/Core.lean](src/Lean/Meta/Tactic/Grind/Core.lean)
- [src/Lean/Meta/Tactic/Grind/EMatch.lean](src/Lean/Meta/Tactic/Grind/EMatch.lean)
- [src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean](src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean)
- [src/Lean/Meta/Tactic/Grind/ForallProp.lean](src/Lean/Meta/Tactic/Grind/ForallProp.lean)
- [src/Lean/Meta/Tactic/Grind/Homo.lean](src/Lean/Meta/Tactic/Grind/Homo.lean)
- [src/Lean/Meta/Tactic/Grind/Internalize.lean](src/Lean/Meta/Tactic/Grind/Internalize.lean)
- [src/Lean/Meta/Tactic/Grind/Intro.lean](src/Lean/Meta/Tactic/Grind/Intro.lean)
- [src/Lean/Meta/Tactic/Grind/Inv.lean](src/Lean/Meta/Tactic/Grind/Inv.lean)
- [src/Lean/Meta/Tactic/Grind/Lookahead.lean](src/Lean/Meta/Tactic/Grind/Lookahead.lean)
- [src/Lean/Meta/Tactic/Grind/MBTC.lean](src/Lean/Meta/Tactic/Grind/MBTC.lean)
- [src/Lean/Meta/Tactic/Grind/Main.lean](src/Lean/Meta/Tactic/Grind/Main.lean)
- [src/Lean/Meta/Tactic/Grind/MarkNestedSubsingletons.lean](src/Lean/Meta/Tactic/Grind/MarkNestedSubsingletons.lean)
- [src/Lean/Meta/Tactic/Grind/MatchCond.lean](src/Lean/Meta/Tactic/Grind/MatchCond.lean)
- [src/Lean/Meta/Tactic/Grind/PP.lean](src/Lean/Meta/Tactic/Grind/PP.lean)
- [src/Lean/Meta/Tactic/Grind/Proof.lean](src/Lean/Meta/Tactic/Grind/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/Propagate.lean](src/Lean/Meta/Tactic/Grind/Propagate.lean)
- [src/Lean/Meta/Tactic/Grind/ProveEq.lean](src/Lean/Meta/Tactic/Grind/ProveEq.lean)
- [src/Lean/Meta/Tactic/Grind/Simp.lean](src/Lean/Meta/Tactic/Grind/Simp.lean)
- [src/Lean/Meta/Tactic/Grind/SimpUtil.lean](src/Lean/Meta/Tactic/Grind/SimpUtil.lean)
- [src/Lean/Meta/Tactic/Grind/Solve.lean](src/Lean/Meta/Tactic/Grind/Solve.lean)
- [src/Lean/Meta/Tactic/Grind/Split.lean](src/Lean/Meta/Tactic/Grind/Split.lean)
- [src/Lean/Meta/Tactic/Grind/Types.lean](src/Lean/Meta/Tactic/Grind/Types.lean)
- [src/Lean/Meta/Tactic/Grind/Util.lean](src/Lean/Meta/Tactic/Grind/Util.lean)
- [stage0/src/stdlib_flags.h](stage0/src/stdlib_flags.h)
- [tests/elab/grind_13773.lean](tests/elab/grind_13773.lean)
- [tests/elab/grind_14441.lean](tests/elab/grind_14441.lean)
- [tests/elab/grind_bitvec_lit_eval.lean](tests/elab/grind_bitvec_lit_eval.lean)
- [tests/elab/grind_hom_attr.lean](tests/elab/grind_hom_attr.lean)
- [tests/elab/grind_hom_lemmas.lean](tests/elab/grind_hom_lemmas.lean)
- [tests/elab/grind_hom_pred_attr.lean](tests/elab/grind_hom_pred_attr.lean)
- [tests/elab/sym_interactive_bugs.lean](tests/elab/sym_interactive_bugs.lean)
- [tests/elab/sym_rw.lean](tests/elab/sym_rw.lean)
- [tests/lean/grind/algebra/exponents.lean](tests/lean/grind/algebra/exponents.lean)
- [tests/lean/grind/algebra/nat_semiring.lean](tests/lean/grind/algebra/nat_semiring.lean)
- [tests/lean/grind/algebra/nlinarith.lean](tests/lean/grind/algebra/nlinarith.lean)

</details>



## Purpose and Scope

This document describes the **Grind automated prover**, an SMT-style proof automation tactic in Lean 4. Grind combines E-graph-based congruence closure with E-matching, theory solvers, and case-splitting to automatically discharge goals. It is designed to handle equational reasoning, propositional logic, linear arithmetic, and polynomial equations.

For information about the broader tactic infrastructure, see [Tactic Infrastructure](#4.1). For the simplification system used during preprocessing, see [Simplification System](#4.2). For specialized solvers (arithmetic, bit-vectors), see [Arithmetic and Bit-Vector Solvers](#4.4).

---

## Architecture Overview

Grind operates as a **saturation-based prover** that maintains an E-graph (equality graph) representing known terms and their equivalence classes. The core workflow consists of:

1. **Preprocessing and Internalization**: Terms from the goal are simplified and added to the E-graph as `ENode`s.
2. **Congruence Closure**: Equality propagation and congruence detection maintain invariants.
3. **E-matching**: Theorem patterns are matched against E-graph terms to instantiate new facts.
4. **Theory Solving**: Specialized solvers (LIA, ring) propagate domain-specific facts.
5. **Case Splitting**: When saturation stalls, the prover branches on disjunctions or inductive types.

The following diagram shows the main components and their relationships:

```mermaid
graph TB
    subgraph "Entry Point"
        Main["Main.run<br/>(Main.lean)"]
        Params["Params<br/>(config, extensions, extra)"]
    end
    
    subgraph "Monad Stack"
        GrindM["GrindM Monad<br/>(SymM-based)"]
        GoalM["GoalM Monad<br/>(Goal state)"]
        Context["Context<br/>(simp, config, extensions)"]
        State["State<br/>(congrThms, issues, counters)"]
    end
    
    subgraph "Core E-graph"
        ENodeMap["ENodeMap<br/>(term → ENode)"]
        CongrTable["CongrTable<br/>(congruence detection)"]
        ParentMap["ParentMap<br/>(parent tracking)"]
        ENode["ENode<br/>(root, next, proof, generation)"]
    end
    
    subgraph "Proof Search"
        Internalize["internalizeImpl<br/>(Internalize.lean)"]
        EMatch["EMatch.M<br/>(EMatch.lean)"]
        Propagate["propagateUp/Down<br/>(Main.lean)"]
        Split["doSplit<br/>(Split.lean)"]
        Solve["solve<br/>(Solve.lean)"]
    end
    
    subgraph "Theory Solvers"
        Solvers["Solvers.internalize<br/>Solvers.mergeTerms"]
        LIA["Linear Arithmetic"]
        Ring["Polynomial Ring"]
        AC["AC Operators"]
    end
    
    Main --> GrindM
    Main --> Params
    GrindM --> Context
    GrindM --> State
    GoalM --> ENodeMap
    GoalM --> CongrTable
    ENodeMap --> ENode
    
    Internalize --> ENodeMap
    Internalize --> Solvers
    EMatch --> ENodeMap
    Propagate --> ENodeMap
    Split --> Internalize
    Solve --> Internalize
    Solve --> EMatch
    Solve --> Propagate
    Solve --> Split
    
    Solvers --> LIA
    Solvers --> Ring
    Solvers --> AC
```

**Sources**: [src/Lean/Meta/Tactic/Grind/Main.lean:58-133](), [src/Lean/Meta/Tactic/Grind/Types.lean:151-240]()

---

## State Management

### GrindM and GoalM Monads

The Grind prover uses a layered monad stack built on top of `Sym.SymM` (for hash-consing) and `MetaM` (for type inference and unification):

| Monad | Purpose | Key Fields |
|-------|---------|------------|
| `GrindM` | Reader-state monad for global configuration | `Context`, `State`, `MethodsRef` |
| `GoalM` | State monad for individual goal state | `Goal` (includes `GoalState` + `MVarId`) |
| `Sym.SymM` | Hash-consing and sharing of expressions | Symbol table, sharing state |

**GrindM Context** ([src/Lean/Meta/Tactic/Grind/Types.lean:151-184]()):
- `simp: Simp.Context` - Simplification context for preprocessing.
- `simpMethods: Simp.Methods` - Simproc methods.
- `config: Grind.Config` - User configuration (generation limit, split depth, etc.).
- `extensions: ExtensionStateArray` - Theorem and attribute databases.
- `symPrios: SymbolPriorities` - Symbol priorities for E-matching pattern inference.
- `splitSource: SplitSource` - Tracks origin of current case-split (e.g., `.ematch`, `.ext`, `.input`).

**GrindM State** ([src/Lean/Meta/Tactic/Grind/Types.lean:218-254]()):
- `congrThms: PHashMap CongrTheoremCacheKey CongrTheorem` - Congruence theorem cache.
- `simp: Simp.State` - Simplifier state.
- `issues: List MessageData` - Collected issues to report on failure.
- `counters: Counters` - Performance counters (theorem instantiations, case splits).
- `anchors: PHashMap ExprPtr UInt64` - Stable hash codes for terms.

```mermaid
graph TB
    GrindM["GrindM α"]
    MethodsRef["ReaderT MethodsRef"]
    ReaderCtx["ReaderT Context"]
    StateRef["StateRefT State"]
    SymM["Sym.SymM α"]
    MetaM["MetaM"]
    
    GrindM --> MethodsRef
    MethodsRef --> ReaderCtx
    ReaderCtx --> StateRef
    StateRef --> SymM
    SymM --> MetaM
    
    Context["Context<br/>• simp: Simp.Context<br/>• config: Grind.Config<br/>• extensions<br/>• symPrios"]
    State["State<br/>• congrThms<br/>• issues<br/>• counters<br/>• anchors"]
    
    ReaderCtx -.reads.-> Context
    StateRef -.modifies.-> State
```

**Sources**: [src/Lean/Meta/Tactic/Grind/Types.lean:151-254](), [src/Lean/Meta/Tactic/Grind/Main.lean:117-133]()

### Goal and GoalState

The `Goal` structure combines the backtrackable E-graph state (`GoalState`) with a metavariable (`MVarId`).

**GoalState** ([src/Lean/Meta/Tactic/Grind/Types.lean:932-974]()):
- `enodeMap: ENodeMap` - Mapping from expressions to their `ENode`s.
- `congrTable: CongrTable` - Congruence table for detecting congruent terms.
- `parents: ParentMap` - Maps terms to their parent applications.
- `appMap: PHashMap HeadIndex (List Expr)` - Maps function symbols to applications.
- `newFacts: Array NewFact` - Queue of equalities and propositions to process.
- `ematch: EMatch.State` - E-matching state (active theorems, instances).
- `split: Split.State` - Case-splitting state (candidates, resolved splits).
- `sstates: Array SolverExtensionState` - Theory solver states.

**Sources**: [src/Lean/Meta/Tactic/Grind/Types.lean:932-974]()

---

## E-graph and Congruence Closure

### ENode Representation

An `ENode` represents a term in the E-graph and tracks its equivalence class membership, congruence class, and proof obligations.

**ENode Structure** ([src/Lean/Meta/Tactic/Grind/Types.lean:466-514]()):

| Field | Type | Purpose |
|-------|------|---------|
| `self` | `Expr` | The expression this node represents. |
| `next` | `Expr` | Next element in equivalence class (circular list). |
| `root` | `Expr` | Root (canonical representative) of equivalence class. |
| `congr` | `Expr` | Congruence class root (initialized to `self`). |
| `target?` | `Option Expr` | Target of equality proof path. |
| `proof?` | `Option Expr` | Proof of equality to `target?`. |
| `flipped` | `Bool` | Whether proof should be symmetrized. |
| `size` | `Nat` | Equivalence class size (meaningful only at root). |
| `interpreted` | `Bool` | Whether node is an interpreted value (literal). |
| `ctor` | `Bool` | Whether head symbol is a constructor. |
| `generation` | `Nat` | Generation when node was created. |
| `mt` | `Nat` | Modification time (for E-matching). |

**Equivalence Class Structure**: Nodes in the same equivalence class form a circular linked list via the `next` field. The `root` field points to the canonical representative. Proofs are stored as paths: each node has an optional `target?` and `proof?` that form a proof chain to the root.

**Sources**: [src/Lean/Meta/Tactic/Grind/Types.lean:466-521](), [src/Lean/Meta/Tactic/Grind/Core.lean:26-37]()

### Congruence Closure

The congruence table detects when two applications `f(a₁, ..., aₙ)` and `g(b₁, ..., bₙ)` are congruent. When congruence is detected, a placeholder proof (`congrPlaceholderProof`) is used to merge the equivalence classes.

**Congruence Key** ([src/Lean/Meta/Tactic/Grind/Types.lean:541-636]()):
- Hashes and compares applications modulo equivalence classes.
- Special handling for `Eq`, `HEq`, and `forallE`.
- Uses `eqCongrSymmPlaceholderProof` for symmetric equality congruences (e.g., `a = b` congruent to `b = a` if `a = b` and `b = a`).

**Adding to Congruence Table** ([src/Lean/Meta/Tactic/Grind/Internalize.lean:43-76]()):
```
addCongrTable (e : Expr) : GoalM Unit
  - Check if e is already in congrTable
  - If congruent to e', merge via pushEqHEq
  - Otherwise insert e into table
```

**Sources**: [src/Lean/Meta/Tactic/Grind/Types.lean:541-636](), [src/Lean/Meta/Tactic/Grind/Internalize.lean:43-76](), [src/Lean/Meta/Tactic/Grind/Core.lean:42-66]()

### Merging Equivalence Classes

When two terms `lhs` and `rhs` are asserted equal, their equivalence classes are merged via `addEqStep` ([src/Lean/Meta/Tactic/Grind/Core.lean:157-255]()):

1. **Invert Proof Path**: The proof from `lhs` to its root is inverted using `invertTrans`.
2. **Remove Parents**: Parents of the smaller class root are removed from the congruence table.
3. **Update Roots**: All nodes in `lhs`'s class have their `root` updated to `rhs`'s root.
4. **Merge Circular Lists**: The `next` pointers are spliced to merge the circular lists.
5. **Reinsert Parents**: Parents are reinserted, potentially triggering new congruences.
6. **Propagate**: `propagateUp` and `propagateDown` are called on affected terms.

**Sources**: [src/Lean/Meta/Tactic/Grind/Core.lean:157-255](), [src/Lean/Meta/Tactic/Grind/Core.lean:26-37](), [src/Lean/Meta/Tactic/Grind/Core.lean:49-66]()

---

## Term Internalization

Internalization converts user-facing Lean expressions into the E-graph representation.

**Internalization Entry Point** ([src/Lean/Meta/Tactic/Grind/Internalize.lean:540-667]()):
```
internalizeImpl (e : Expr) (generation : Nat) (parent? : Option Expr) : GoalM Unit
```

The function handles different expression types:
- **Literal Values**: Non-parametric literals (Nat, Int, String) are internalized to avoid nested raw values ([src/Lean/Meta/Tactic/Grind/Internalize.lean:186-248]()).
- **Application**: Function and arguments are internalized, added to `appMap` ([src/Lean/Meta/Tactic/Grind/Internalize.lean:97-107]()) and the congruence table.
- **Case Splits**: Terms are checked and potentially added to split candidates ([src/Lean/Meta/Tactic/Grind/Internalize.lean:123-166]()).
- **Cast/Rec**: `cast` and `Eq.rec` terms trigger heterogeneous equality propagation ([src/Lean/Meta/Tactic/Grind/Internalize.lean:173-184]()).

**Sources**: [src/Lean/Meta/Tactic/Grind/Internalize.lean:540-667](), [src/Lean/Meta/Tactic/Grind/Internalize.lean:123-166](), [src/Lean/Meta/Tactic/Grind/Internalize.lean:97-107]()

---

## E-matching

E-matching is the core mechanism for instantiating universally quantified theorems.

### EMatchTheorem Structure

An `EMatchTheorem` ([src/Lean/Meta/Tactic/Grind/Extension.lean:143-154]()) contains:
- `proof`: Proof term (shared via hash-consing).
- `origin`: Declaration name or user-provided proof.
- `patterns`: List of patterns for matching (multi-pattern).
- `cnstrs`: Additional constraints (e.g., `Decidable` instances).

**Pattern Representation**:
- Offset patterns: `Grind.offset pat k` represents `pat + k` ([src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean:67-68]()).
- Generalized patterns: `Grind.genPattern α h x val` for theorems like `Option.pbind_some'` ([src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean:122-138]()).

**Sources**: [src/Lean/Meta/Tactic/Grind/Extension.lean:143-154](), [src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean:67-138]()

### E-matching Algorithm

The E-matching procedure is implemented as a backtracking search using a choice stack ([src/Lean/Meta/Tactic/Grind/EMatch.lean:22-106]()):

**Core Data Structures**:
- `Cnstr`: Constraint types (`.match`, `.offset`, `.continue`) ([src/Lean/Meta/Tactic/Grind/EMatch.lean:25-32]()).
- `Choice`: Choice point with constraints, generation, and partial assignment ([src/Lean/Meta/Tactic/Grind/EMatch.lean:54-66]()).
- `SearchState`: Stack of choices and instance tracking ([src/Lean/Meta/Tactic/Grind/EMatch.lean:99-106]()).

**Matching Process**:
1. **Initialization**: Create initial choice with pattern constraints.
2. **Process Constraint**: Pop constraint from choice.
   - `.match pat e`: Match pattern `pat` against term `e` and its equivalence class.
   - `.offset pat k e`: Match offset pattern `pat + k` against `e`.
3. **Traverse Equivalence Class**: For each term in `e`'s class, check generation limits and match arguments recursively ([src/Lean/Meta/Tactic/Grind/EMatch.lean:125-135]()).
4. **Assignment**: Assign pattern variables or check equivalence ([src/Lean/Meta/Tactic/Grind/EMatch.lean:125-135]()).

**Sources**: [src/Lean/Meta/Tactic/Grind/EMatch.lean:22-106](), [src/Lean/Meta/Tactic/Grind/EMatch.lean:125-135]()

---

## Case Splitting and Proof Search

When E-matching and propagation reach saturation, Grind performs **case splitting**.

### Split Candidates

Candidates for splitting are tracked in `Split.State` ([src/Lean/Meta/Tactic/Grind/Types.lean:858-890]()):
- `candidates`: List of split candidates (ordered queue).
- `added`: Set of splits already added to candidates.
- `resolved`: Set of splits already performed or obsolete.

**SplitInfo Types** ([src/Lean/Meta/Tactic/Grind/Types.lean:801-841]()):
- `.default`: General split (match, if-then-else, inductive predicate, disjunction).
- `.imp`: Split on implication antecedent.
- `.arg`: Extensionality split (case-split on whether `a[i] = b[i]`).

**Sources**: [src/Lean/Meta/Tactic/Grind/Types.lean:801-890]()

### Solve Algorithm

The main proof search loop is implemented in `solve` ([src/Lean/Meta/Tactic/Grind/Solve.lean:1-155]()):

1. **Initialize**: Process hypotheses and initial facts.
2. **Main loop**:
   a. **Process new facts**: Pop from `newFacts` queue and merge classes.
   b. **Normalize**: Call `propagateUp` and `propagateDown` for affected terms ([src/Lean/Meta/Tactic/Grind/Main.lean:82-101]()).
   c. **E-matching**: Instantiate theorems via `EMatch.M.run`.
   d. **Case split**: If saturated, select a candidate from `Split.State` and branch.

**Sources**: [src/Lean/Meta/Tactic/Grind/Solve.lean:1-155](), [src/Lean/Meta/Tactic/Grind/Main.lean:82-101](), [src/Lean/Meta/Tactic/Grind/EMatch.lean:108-114]()

---

# Page: Arithmetic and Bit-Vector Solvers

# Arithmetic and Bit-Vector Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-prelude.yml](.github/workflows/check-prelude.yml)
- [.github/workflows/copyright-header.yml](.github/workflows/copyright-header.yml)
- [script/collideProfiles.lean](script/collideProfiles.lean)
- [src/Init/Classical.lean](src/Init/Classical.lean)
- [src/Init/Data/Array/TakeDrop.lean](src/Init/Data/Array/TakeDrop.lean)
- [src/Init/Data/BitVec/Basic.lean](src/Init/Data/BitVec/Basic.lean)
- [src/Init/Data/BitVec/Bitblast.lean](src/Init/Data/BitVec/Bitblast.lean)
- [src/Init/Data/BitVec/Folds.lean](src/Init/Data/BitVec/Folds.lean)
- [src/Init/Data/BitVec/Lemmas.lean](src/Init/Data/BitVec/Lemmas.lean)
- [src/Init/Data/Bool.lean](src/Init/Data/Bool.lean)
- [src/Init/Data/Fin/Basic.lean](src/Init/Data/Fin/Basic.lean)
- [src/Init/Data/Fin/Lemmas.lean](src/Init/Data/Fin/Lemmas.lean)
- [src/Init/Data/Int/Basic.lean](src/Init/Data/Int/Basic.lean)
- [src/Init/Data/Int/DivMod/Basic.lean](src/Init/Data/Int/DivMod/Basic.lean)
- [src/Init/Data/Int/DivMod/Bootstrap.lean](src/Init/Data/Int/DivMod/Bootstrap.lean)
- [src/Init/Data/Int/DivMod/Lemmas.lean](src/Init/Data/Int/DivMod/Lemmas.lean)
- [src/Init/Data/Int/Lemmas.lean](src/Init/Data/Int/Lemmas.lean)
- [src/Init/Data/Int/LemmasAux.lean](src/Init/Data/Int/LemmasAux.lean)
- [src/Init/Data/Int/Linear.lean](src/Init/Data/Int/Linear.lean)
- [src/Init/Data/Int/OfNat.lean](src/Init/Data/Int/OfNat.lean)
- [src/Init/Data/Int/Order.lean](src/Init/Data/Int/Order.lean)
- [src/Init/Data/Nat/Basic.lean](src/Init/Data/Nat/Basic.lean)
- [src/Init/Data/Nat/Bitwise/Lemmas.lean](src/Init/Data/Nat/Bitwise/Lemmas.lean)
- [src/Init/Data/Nat/Div/Lemmas.lean](src/Init/Data/Nat/Div/Lemmas.lean)
- [src/Init/Data/Nat/Lemmas.lean](src/Init/Data/Nat/Lemmas.lean)
- [src/Init/Grind/Config.lean](src/Init/Grind/Config.lean)
- [src/Init/Grind/Ordered/Linarith.lean](src/Init/Grind/Ordered/Linarith.lean)
- [src/Init/Omega/Int.lean](src/Init/Omega/Int.lean)
- [src/Init/PropLemmas.lean](src/Init/PropLemmas.lean)
- [src/Init/TacticsExtra.lean](src/Init/TacticsExtra.lean)
- [src/Lean/Elab/Tactic/Config.lean](src/Lean/Elab/Tactic/Config.lean)
- [src/Lean/Elab/Tactic/Omega.lean](src/Lean/Elab/Tactic/Omega.lean)
- [src/Lean/Elab/Tactic/Omega/Core.lean](src/Lean/Elab/Tactic/Omega/Core.lean)
- [src/Lean/Elab/Tactic/Omega/Frontend.lean](src/Lean/Elab/Tactic/Omega/Frontend.lean)
- [src/Lean/Elab/Tactic/Omega/MinNatAbs.lean](src/Lean/Elab/Tactic/Omega/MinNatAbs.lean)
- [src/Lean/Elab/Tactic/Omega/OmegaM.lean](src/Lean/Elab/Tactic/Omega/OmegaM.lean)
- [src/Lean/Elab/Tactic/SolveByElim.lean](src/Lean/Elab/Tactic/SolveByElim.lean)
- [src/Lean/Elab/Tactic/Symm.lean](src/Lean/Elab/Tactic/Symm.lean)
- [src/Lean/LabelAttribute.lean](src/Lean/LabelAttribute.lean)
- [src/Lean/Meta/ArgsPacker/Basic.lean](src/Lean/Meta/ArgsPacker/Basic.lean)
- [src/Lean/Meta/CompletionName.lean](src/Lean/Meta/CompletionName.lean)
- [src/Lean/Meta/Iterator.lean](src/Lean/Meta/Iterator.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/DenoteExpr.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/DenoteExpr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/EqCnstr.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/EqCnstr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/Internalize.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/Internalize.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/Proof.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/Reify.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/Reify.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/RingId.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/RingId.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/CommRing/Types.lean](src/Lean/Meta/Tactic/Grind/Arith/CommRing/Types.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/DvdCnstr.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/DvdCnstr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/EqCnstr.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/EqCnstr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/LeCnstr.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/LeCnstr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Nat.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Nat.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Proof.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Search.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Search.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/SearchM.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/SearchM.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Types.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Types.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Util.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Util.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Var.lean](src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Var.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/DenoteExpr.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/DenoteExpr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/IneqCnstr.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/IneqCnstr.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Internalize.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Internalize.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Proof.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/PropagateEq.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/PropagateEq.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Reify.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Reify.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Search.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Search.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/StructId.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/StructId.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Types.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Types.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Util.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Util.lean)
- [src/Lean/Meta/Tactic/Grind/Arith/Linear/Var.lean](src/Lean/Meta/Tactic/Grind/Arith/Linear/Var.lean)
- [src/Lean/Meta/Tactic/SolveByElim.lean](src/Lean/Meta/Tactic/SolveByElim.lean)
- [src/Std/Sat/CNF/Literal.lean](src/Std/Sat/CNF/Literal.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Assignment.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Assignment.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/CNF.lean](src/Std/Tactic/BVDecide/LRAT/Internal/CNF.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Clause.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Clause.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Convert.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Convert.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/Class.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/Class.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/Lemmas.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/Lemmas.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RatAddResult.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RatAddResult.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RatAddSound.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RatAddSound.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RupAddResult.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RupAddResult.lean)
- [src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RupAddSound.lean](src/Std/Tactic/BVDecide/LRAT/Internal/Formula/RupAddSound.lean)
- [src/Std/Tactic/BVDecide/Normalize/BitVec.lean](src/Std/Tactic/BVDecide/Normalize/BitVec.lean)
- [src/Std/Tactic/BVDecide/Normalize/Bool.lean](src/Std/Tactic/BVDecide/Normalize/Bool.lean)
- [src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean](src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean)
- [src/Std/Tactic/BVDecide/Normalize/Equal.lean](src/Std/Tactic/BVDecide/Normalize/Equal.lean)
- [src/Std/Tactic/BVDecide/Reflect.lean](src/Std/Tactic/BVDecide/Reflect.lean)
- [tests/elab/grind_cutsat_lia_steps.lean](tests/elab/grind_cutsat_lia_steps.lean)

</details>



This page describes Lean's specialized decision procedures for arithmetic and bit-vector reasoning. These solvers are implemented as tactics that automatically discharge goals in their respective domains: `omega` for linear integer/natural arithmetic and `bv_decide` for bit-vector reasoning.

For information about the general tactic infrastructure these solvers build upon, see [Tactic Infrastructure](#4.1). For the simplification system used by these solvers, see [Simplification System](#4.2). For the general-purpose automated prover `grind`, see [Grind Automated Prover](#4.3).

## Overview

Lean provides two main specialized solvers:

| Solver | Domain | Decision Method | Key Use Cases |
|--------|--------|-----------------|---------------|
| `omega` | Linear Integer Arithmetic (LIA) | Omega test / Cooper's algorithm | Array bounds, arithmetic identities, inequalities |
| `bv_decide` | Bit-vectors | Bit-blasting to SAT | Low-level code verification, cryptographic primitives, hardware |

Both solvers operate as complete decision procedures within their domains: if a goal is provable using their respective theories, the solver will find a proof; if the goal is unprovable, the solver will not loop indefinitely.

## Bit-Vector Solver: bv_decide

The `bv_decide` tactic decides quantifier-free bit-vector formulas by bit-blasting them to propositional logic and invoking a SAT solver. This approach is standard in SMT solvers and hardware verification tools.

### Architecture

```mermaid
graph TB
    Goal["User Goal<br/>BitVec Equality/Inequality"]
    Normalize["bv_normalize<br/>Simplification"]
    Bitblast["Bit-Blasting<br/>To Boolean Circuit"]
    SAT["SAT Solver<br/>LRAT-Verified"]
    Proof["Proof Certificate<br/>LRAT Proof"]
    Reflect["Reflection<br/>Back to Lean"]
    
    Goal --> Normalize
    Normalize --> Bitblast
    Bitblast --> SAT
    SAT --> Proof
    Proof --> Reflect
    
    subgraph "Normalization Layer"
        Normalize
        NormRules["bv_normalize attribute<br/>Rewrite rules"]
        Simproc["Simprocs<br/>Custom normalizers"]
        Normalize -.-> NormRules
        Normalize -.-> Simproc
    end
    
    subgraph "Bit-Blasting Layer"
        Bitblast
        CircuitOps["Circuit Operations<br/>adc, mulRec, etc."]
        GetLsbD["Bit Extraction<br/>getLsbD"]
        Bitblast -.-> CircuitOps
        Bitblast -.-> GetLsbD
    end
```

**Sources:** [src/Init/Data/BitVec/Bitblast.lean:1-112](), [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:1-25]()

### Bit-Blasting Process

Bit-blasting converts high-level `BitVec` operations into boolean circuits that reason about individual bits. The process follows a systematic pattern:

1. **Normalization**: Reduce operations to a canonical form using `bv_normalize` simplification rules [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:29-154]().
2. **Bit Extraction**: Express the result bit-by-bit using `getLsbD` [src/Init/Data/BitVec/Bitblast.lean:43-64]().
3. **Circuit Construction**: Build boolean circuits for primitive operations.
4. **SAT Encoding**: Convert the circuit to CNF and invoke a SAT solver.
5. **Proof Reflection**: Reconstruct a Lean proof from the SAT solver's certificate.

#### Example: Addition Bit-Blasting

The addition operation illustrates the complete bit-blasting workflow:

```mermaid
graph LR
    Add["x + y : BitVec w"]
    ADC["adc x y false"]
    RippleCarry["Ripple Carry Adder<br/>⊕ ∧ ∨ operations"]
    Bits["Individual Bits<br/>getLsbD i"]
    
    Add -->|"add_eq_adc"| ADC
    ADC -->|"adc_spec"| RippleCarry
    RippleCarry -->|"getLsbD_add"| Bits
    
    subgraph "Theorems"
        T1["add_eq_adc:<br/>x + y = (adc x y false).2"]
        T2["getLsbD_add:<br/>(x + y).getLsbD i = x.getLsbD i ^ y.getLsbD i ^ carry i x y false"]
        T3["carry_succ:<br/>carry (i+1) = atLeastTwo x[i] y[i] (carry i)"]
    end
```

**Key Functions:**

- `carry : Nat → BitVec w → BitVec w → Bool → Bool` - Computes the carry bit at position `i` when computing `x + y + c` [src/Init/Data/BitVec/Bitblast.lean:184-185]().
- `atLeastTwo : Bool → Bool → Bool → Bool` - Models addition carry logic [src/Init/Data/BitVec/Bitblast.lean:134-134]().
- `adc : BitVec w → BitVec w → Bool → Bool × BitVec w` - Ripple carry adder implementation.

**Sources:** [src/Init/Data/BitVec/Bitblast.lean:181-200]()

#### Multiplication Bit-Blasting

Multiplication demonstrates how complex operations are recursively reduced:

```mermaid
graph TB
    Mul["(x * y).getLsbD i"]
    MulRec["mulRec x y w"]
    Base["Base Case<br/>w = 0"]
    Step["Recursive Case<br/>w = s + 1"]
    Add["Addition Circuit<br/>Already bit-blasted"]
    Shift["Shift Circuit<br/>Already bit-blasted"]
    
    Mul -->|"getLsbD_mul"| MulRec
    MulRec --> Base
    MulRec --> Step
    Base -->|"mulRec_zero_eq"| IfBranch["if y.getLsbD 0 then x else 0"]
    Step -->|"mulRec_succ_eq"| Recursive["mulRec x y s +<br/>if y.getLsbD (s+1) then (x <<< (s+1)) else 0"]
    Recursive --> Add
    Recursive --> Shift
```

The recursive reduction continues until all operations are expressed in terms of already-understood primitives (addition, shifts, conditionals, bitwise operations).

**Sources:** [src/Init/Data/BitVec/Bitblast.lean:38-86]()

### Normalization Rules

Before bit-blasting, `bv_normalize` reduces expressions to canonical forms. This reduces the number of cases the bit-blaster must handle and improves sharing in the generated circuit.

**Key Normalization Rules:**

| Category | Example | Normalized Form | Source |
|----------|---------|-----------------|--------|
| Comparisons | `x ≤ y` | `(!y.ult x) = true` | [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:29-31]() |
| Signed Ops | `x.sdiv y` | Unsigned `udiv` with conditional sign | [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:74-88]() |
| Bit Access | `a[i]'h` | `a.getLsbD i` | [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:146-149]() |
| Constants | `x + 0` | `x` | [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:158-159]() |

**Sources:** [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:27-154]()

## Omega Solver for Linear Arithmetic

The `omega` tactic implements a decision procedure for linear integer and natural number arithmetic. It handles goals involving linear equations and inequalities over `Int` and `Nat`.

### Internal Representation: Linear Polynomials

The solver transforms expressions into a canonical polynomial form for processing.

```mermaid
graph TB
    Expr["Expr (add, sub, neg, mulL, etc.)"]
    Poly["Poly (num k | add k v Poly)"]
    Denotation["denote (ctx : Context)"]

    Expr -- "Expr.toPoly'" --> Poly
    Poly -- "Poly.norm" --> NormalizedPoly["Normalized Poly (Sorted by Var)"]
    NormalizedPoly -- "Poly.denote" --> IntResult["Int Value"]
```

**Key Code Entities:**
- `Int.Internal.Linear.Expr`: Inductive type representing the syntax of linear expressions [src/Init/Data/Int/Linear.lean:27-35]().
- `Int.Internal.Linear.Poly`: A list-like representation of linear polynomials (coefficients and variables) [src/Init/Data/Int/Linear.lean:49-52]().
- `Poly.insert`: Maintains sorted order of monomials during polynomial construction [src/Init/Data/Int/Linear.lean:147-159]().

**Sources:** [src/Init/Data/Int/Linear.lean:17-218]()

### Integration with Grind (Cutsat)

The `grind` tactic uses a "Cutsat" procedure for integer arithmetic, which extends linear arithmetic with divisibility constraints and search.

```mermaid
graph TB
    Cutsat["Cutsat State"]
    EqCnstr["EqCnstr (Equality)"]
    LeCnstr["LeCnstr (Inequality)"]
    DvdCnstr["DvdCnstr (Divisibility)"]
    ProofM["ProofM Monad"]

    Cutsat --> EqCnstr
    Cutsat --> LeCnstr
    Cutsat --> DvdCnstr
    ProofM -->|"mkContext"| ReconstructedGoal["Reconstructed Lean Goal"]
```

**Key Procedures:**
- `EqCnstr.applySubsts`: Eliminates variables by substituting equalities into other constraints [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/EqCnstr.lean:120-123]().
- `DiseqCnstr.findLe`: Refines disequalities (`p ≠ 0`) into inequalities (`p + 1 ≤ 0` or `-p + 1 ≤ 0`) [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/EqCnstr.lean:63-74]().
- `ProofM.State`: Tracks variable, polynomial, and expression declarations to reconstruct a formal Lean proof [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Proof.lean:47-66]().

**Sources:** [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/EqCnstr.lean:24-175](), [src/Lean/Meta/Tactic/Grind/Arith/Cutsat/Proof.lean:22-172]()

## Theorem Libraries Supporting Solvers

Both solvers rely on extensive theorem libraries that establish the correctness of their decision procedures.

### BitVec Theorems
- `BitVec.toNat_eq`: Relates bit-vector equality to natural number equality [src/Init/Data/BitVec/Lemmas.lean:131-132]().
- `BitVec.getLsbD_eq_getElem`: Relates bit extraction to indexing notation [src/Init/Data/BitVec/Basic.lean:133-135]().
- `BitVec.neg_one_eq_allOnes`: Defines the bit-pattern of `-1` [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:177-179]().

### Nat and Int Foundations
- `Nat.eq_iff_testBit_eq`: Extensionality for natural numbers via bits [src/Init/Data/Nat/Bitwise/Lemmas.lean:197-201]().
- `Nat.div2Induction`: A specialized induction principle for bitwise reasoning [src/Init/Data/Nat/Bitwise/Lemmas.lean:48-59]().
- `Poly.denote'_eq_denote`: Correctness of polynomial evaluation [src/Init/Data/Int/Linear.lean:120-128]().

**Sources:** [src/Init/Data/BitVec/Lemmas.lean:129-150](), [src/Init/Data/Nat/Bitwise/Lemmas.lean:89-160](), [src/Init/Data/Int/Linear.lean:102-130]()

---

# Page: Standard Library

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

# Page: Collection Types

# Collection Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Data/Array.lean](src/Init/Data/Array.lean)
- [src/Init/Data/Array/Attach.lean](src/Init/Data/Array/Attach.lean)
- [src/Init/Data/Array/Basic.lean](src/Init/Data/Array/Basic.lean)
- [src/Init/Data/Array/BasicAux.lean](src/Init/Data/Array/BasicAux.lean)
- [src/Init/Data/Array/BinSearch.lean](src/Init/Data/Array/BinSearch.lean)
- [src/Init/Data/Array/Bootstrap.lean](src/Init/Data/Array/Bootstrap.lean)
- [src/Init/Data/Array/Count.lean](src/Init/Data/Array/Count.lean)
- [src/Init/Data/Array/DecidableEq.lean](src/Init/Data/Array/DecidableEq.lean)
- [src/Init/Data/Array/Erase.lean](src/Init/Data/Array/Erase.lean)
- [src/Init/Data/Array/Extract.lean](src/Init/Data/Array/Extract.lean)
- [src/Init/Data/Array/Find.lean](src/Init/Data/Array/Find.lean)
- [src/Init/Data/Array/InsertionSort.lean](src/Init/Data/Array/InsertionSort.lean)
- [src/Init/Data/Array/Lemmas.lean](src/Init/Data/Array/Lemmas.lean)
- [src/Init/Data/Array/Lex/Lemmas.lean](src/Init/Data/Array/Lex/Lemmas.lean)
- [src/Init/Data/Array/MapIdx.lean](src/Init/Data/Array/MapIdx.lean)
- [src/Init/Data/Array/Mem.lean](src/Init/Data/Array/Mem.lean)
- [src/Init/Data/Array/Monadic.lean](src/Init/Data/Array/Monadic.lean)
- [src/Init/Data/Array/Perm.lean](src/Init/Data/Array/Perm.lean)
- [src/Init/Data/Array/QSort.lean](src/Init/Data/Array/QSort.lean)
- [src/Init/Data/Array/QSort/Basic.lean](src/Init/Data/Array/QSort/Basic.lean)
- [src/Init/Data/Array/Range.lean](src/Init/Data/Array/Range.lean)
- [src/Init/Data/Array/Subarray.lean](src/Init/Data/Array/Subarray.lean)
- [src/Init/Data/Array/Subarray/Split.lean](src/Init/Data/Array/Subarray/Split.lean)
- [src/Init/Data/Array/Zip.lean](src/Init/Data/Array/Zip.lean)
- [src/Init/Data/Fin/Fold.lean](src/Init/Data/Fin/Fold.lean)
- [src/Init/Data/Int/Repr.lean](src/Init/Data/Int/Repr.lean)
- [src/Init/Data/Int/ToString.lean](src/Init/Data/Int/ToString.lean)
- [src/Init/Data/Iterators/ToIterator.lean](src/Init/Data/Iterators/ToIterator.lean)
- [src/Init/Data/List.lean](src/Init/Data/List.lean)
- [src/Init/Data/List/Attach.lean](src/Init/Data/List/Attach.lean)
- [src/Init/Data/List/Basic.lean](src/Init/Data/List/Basic.lean)
- [src/Init/Data/List/BasicAux.lean](src/Init/Data/List/BasicAux.lean)
- [src/Init/Data/List/Control.lean](src/Init/Data/List/Control.lean)
- [src/Init/Data/List/Count.lean](src/Init/Data/List/Count.lean)
- [src/Init/Data/List/Erase.lean](src/Init/Data/List/Erase.lean)
- [src/Init/Data/List/Find.lean](src/Init/Data/List/Find.lean)
- [src/Init/Data/List/Impl.lean](src/Init/Data/List/Impl.lean)
- [src/Init/Data/List/Lemmas.lean](src/Init/Data/List/Lemmas.lean)
- [src/Init/Data/List/Lex.lean](src/Init/Data/List/Lex.lean)
- [src/Init/Data/List/MapIdx.lean](src/Init/Data/List/MapIdx.lean)
- [src/Init/Data/List/MinMax.lean](src/Init/Data/List/MinMax.lean)
- [src/Init/Data/List/Monadic.lean](src/Init/Data/List/Monadic.lean)
- [src/Init/Data/List/Nat/BEq.lean](src/Init/Data/List/Nat/BEq.lean)
- [src/Init/Data/List/Nat/Basic.lean](src/Init/Data/List/Nat/Basic.lean)
- [src/Init/Data/List/Nat/Count.lean](src/Init/Data/List/Nat/Count.lean)
- [src/Init/Data/List/Nat/Find.lean](src/Init/Data/List/Nat/Find.lean)
- [src/Init/Data/List/Nat/InsertIdx.lean](src/Init/Data/List/Nat/InsertIdx.lean)
- [src/Init/Data/List/Nat/Modify.lean](src/Init/Data/List/Nat/Modify.lean)
- [src/Init/Data/List/Nat/Perm.lean](src/Init/Data/List/Nat/Perm.lean)
- [src/Init/Data/List/Nat/Range.lean](src/Init/Data/List/Nat/Range.lean)
- [src/Init/Data/List/Nat/TakeDrop.lean](src/Init/Data/List/Nat/TakeDrop.lean)
- [src/Init/Data/List/Pairwise.lean](src/Init/Data/List/Pairwise.lean)
- [src/Init/Data/List/Perm.lean](src/Init/Data/List/Perm.lean)
- [src/Init/Data/List/Range.lean](src/Init/Data/List/Range.lean)
- [src/Init/Data/List/Sort/Basic.lean](src/Init/Data/List/Sort/Basic.lean)
- [src/Init/Data/List/Sort/Impl.lean](src/Init/Data/List/Sort/Impl.lean)
- [src/Init/Data/List/Sort/Lemmas.lean](src/Init/Data/List/Sort/Lemmas.lean)
- [src/Init/Data/List/Sublist.lean](src/Init/Data/List/Sublist.lean)
- [src/Init/Data/List/TakeDrop.lean](src/Init/Data/List/TakeDrop.lean)
- [src/Init/Data/List/ToArray.lean](src/Init/Data/List/ToArray.lean)
- [src/Init/Data/List/Zip.lean](src/Init/Data/List/Zip.lean)
- [src/Init/Data/Nat/Fold.lean](src/Init/Data/Nat/Fold.lean)
- [src/Init/Data/Option.lean](src/Init/Data/Option.lean)
- [src/Init/Data/Option/Array.lean](src/Init/Data/Option/Array.lean)
- [src/Init/Data/Option/Attach.lean](src/Init/Data/Option/Attach.lean)
- [src/Init/Data/Option/Basic.lean](src/Init/Data/Option/Basic.lean)
- [src/Init/Data/Option/Instances.lean](src/Init/Data/Option/Instances.lean)
- [src/Init/Data/Option/Lemmas.lean](src/Init/Data/Option/Lemmas.lean)
- [src/Init/Data/Option/List.lean](src/Init/Data/Option/List.lean)
- [src/Init/Data/Option/Monadic.lean](src/Init/Data/Option/Monadic.lean)
- [src/Init/Data/Range/Polymorphic/Iterators.lean](src/Init/Data/Range/Polymorphic/Iterators.lean)
- [src/Init/Data/Slice/Array/Iterator.lean](src/Init/Data/Slice/Array/Iterator.lean)
- [src/Init/Data/Slice/Array/Lemmas.lean](src/Init/Data/Slice/Array/Lemmas.lean)
- [src/Init/Data/Slice/InternalLemmas.lean](src/Init/Data/Slice/InternalLemmas.lean)
- [src/Init/Data/Slice/Lemmas.lean](src/Init/Data/Slice/Lemmas.lean)
- [src/Init/Data/Slice/List/Iterator.lean](src/Init/Data/Slice/List/Iterator.lean)
- [src/Init/Data/Slice/List/Lemmas.lean](src/Init/Data/Slice/List/Lemmas.lean)
- [src/Init/Data/Slice/Operations.lean](src/Init/Data/Slice/Operations.lean)
- [src/Init/Data/Sum.lean](src/Init/Data/Sum.lean)
- [src/Init/Data/Sum/Basic.lean](src/Init/Data/Sum/Basic.lean)
- [src/Init/Data/Sum/Lemmas.lean](src/Init/Data/Sum/Lemmas.lean)
- [src/Init/Data/ToString/Extra.lean](src/Init/Data/ToString/Extra.lean)
- [src/Init/Data/Vector.lean](src/Init/Data/Vector.lean)
- [src/Init/Data/Vector/Algebra.lean](src/Init/Data/Vector/Algebra.lean)
- [src/Init/Data/Vector/Attach.lean](src/Init/Data/Vector/Attach.lean)
- [src/Init/Data/Vector/Basic.lean](src/Init/Data/Vector/Basic.lean)
- [src/Init/Data/Vector/Count.lean](src/Init/Data/Vector/Count.lean)
- [src/Init/Data/Vector/DecidableEq.lean](src/Init/Data/Vector/DecidableEq.lean)
- [src/Init/Data/Vector/Erase.lean](src/Init/Data/Vector/Erase.lean)
- [src/Init/Data/Vector/Extract.lean](src/Init/Data/Vector/Extract.lean)
- [src/Init/Data/Vector/Find.lean](src/Init/Data/Vector/Find.lean)
- [src/Init/Data/Vector/InsertIdx.lean](src/Init/Data/Vector/InsertIdx.lean)
- [src/Init/Data/Vector/Lemmas.lean](src/Init/Data/Vector/Lemmas.lean)
- [src/Init/Data/Vector/Lex.lean](src/Init/Data/Vector/Lex.lean)
- [src/Init/Data/Vector/MapIdx.lean](src/Init/Data/Vector/MapIdx.lean)
- [src/Init/Data/Vector/Monadic.lean](src/Init/Data/Vector/Monadic.lean)
- [src/Init/Data/Vector/Perm.lean](src/Init/Data/Vector/Perm.lean)
- [src/Init/Data/Vector/Range.lean](src/Init/Data/Vector/Range.lean)
- [src/Init/Data/Vector/Zip.lean](src/Init/Data/Vector/Zip.lean)
- [src/Init/GetElem.lean](src/Init/GetElem.lean)
- [src/Init/Internal/Order/Lemmas.lean](src/Init/Internal/Order/Lemmas.lean)
- [src/Init/Omega/Constraint.lean](src/Init/Omega/Constraint.lean)
- [src/Init/Omega/LinearCombo.lean](src/Init/Omega/LinearCombo.lean)
- [src/Init/SizeOfLemmas.lean](src/Init/SizeOfLemmas.lean)
- [src/Lean/Data/PrefixTree.lean](src/Lean/Data/PrefixTree.lean)
- [src/Lean/Linter/List.lean](src/Lean/Linter/List.lean)
- [src/Lean/Meta/Tactic/Cleanup.lean](src/Lean/Meta/Tactic/Cleanup.lean)
- [src/Std/Data/DTreeMap/Internal/Zipper.lean](src/Std/Data/DTreeMap/Internal/Zipper.lean)
- [src/Std/Data/Iterators/Lemmas/Producers/Range.lean](src/Std/Data/Iterators/Lemmas/Producers/Range.lean)
- [src/Std/Data/Iterators/Lemmas/Producers/Slice.lean](src/Std/Data/Iterators/Lemmas/Producers/Slice.lean)
- [src/Std/Data/Iterators/Producers/Slice.lean](src/Std/Data/Iterators/Producers/Slice.lean)
- [src/Std/Data/String.lean](src/Std/Data/String.lean)
- [src/Std/Data/String/ToInt.lean](src/Std/Data/String/ToInt.lean)
- [src/Std/Data/String/ToNat.lean](src/Std/Data/String/ToNat.lean)
- [tests/elab/finFoldKernelReduce.lean](tests/elab/finFoldKernelReduce.lean)
- [tests/lean/grind/experiments/option.lean](tests/lean/grind/experiments/option.lean)

</details>



This document describes the three primary collection types in Lean 4's standard library: `List`, `Array`, and `Vector`. These provide different tradeoffs between functional purity, performance, and type-level guarantees.

For information about bit-vector operations, see [BitVector Library](#5.2). For foundational iteration patterns, see [Iterators and Data Pipelines](#5.4).

## Overview

Lean 4 provides three main sequence collection types, each serving different use cases:

```mermaid
graph TB
    List["List α<br/>Inductive linked list<br/>Pure functional"]
    Array["Array α<br/>Dynamic C array<br/>Mutable with uniqueness"]
    Vector["Vector α n<br/>Fixed-size array<br/>Size in type"]
    
    List -->|"toArray<br/>O(n)"| Array
    Array -->|"toList<br/>O(1)"| List
    Array -->|"toVector<br/>O(1)"| Vector
    Vector -->|"toArray<br/>O(1)"| Array
    
    style List fill:#f9f9f9
    style Array fill:#f9f9f9
    style Vector fill:#f9f9f9
```

**Diagram: Collection Type Relationships**

Sources: [src/Init/Data/List/Basic.lean:78-80](), [src/Init/Data/Array/Basic.lean:39-50](), [src/Init/Data/Vector/Basic.lean:31-45]()

| Type | Representation | Indexing | Size | Primary Use Case |
|------|---------------|----------|------|------------------|
| `List α` | Linked list (`nil` / `cons`) | O(n) | O(n) to compute | Pure functional code, pattern matching |
| `Array α` | C array (runtime) | O(1) | O(1) | Performance-critical code, I/O |
| `Vector α n` | Array with proof | O(1) | Compile-time constant `n` | Size-indexed algorithms, verified code |

## List: Inductive Linked Lists

`List α` is defined as an inductive type with constructors `nil` and `cons` [src/Init/Data/List/Basic.lean:78-80]().

### Core List Operations

The fundamental operations on lists are defined in `Init.Data.List.Basic`.

```mermaid
graph LR
    subgraph "Construction"
        Nil["[]<br/>nil"]
        Cons["a :: l<br/>cons"]
    end
    
    subgraph "Access"
        Length["length l<br/>O(n)"]
        Get["l[i]<br/>O(i)"]
        Head["head? l<br/>O(1)"]
    end
    
    subgraph "Modification"
        Set["set l i v<br/>O(i)"]
        Append["l₁ ++ l₂<br/>O(|l₁|)"]
        Reverse["reverse l<br/>O(n)"]
    end
    
    subgraph "Higher-Order"
        Map["map f l<br/>O(n)"]
        Filter["filter p l<br/>O(n)"]
        Foldl["foldl f b l<br/>O(n)"]
    end
```

**Diagram: List Operations**

Sources: [src/Init/Data/List/Basic.lean:82-114](), [src/Init/Data/List/Lemmas.lean:97-180]()

Key operations:
- **`length : List α → Nat`** - Returns the number of elements [src/Init/Data/List/Basic.lean:84-91]().
- **`getElem : (l : List α) → (i : Nat) → i < l.length → α`** - Indexing via `l[i]` notation [src/Init/GetElem.lean:69-82]().
- **`set : List α → Nat → α → List α`** - Returns new list with element replaced [src/Init/Data/List/Basic.lean:94-101]().
- **`map : (α → β) → List α → List β`** - Apply function to each element [src/Init/Data/List/Basic.lean:40-41]().
- **`append : List α → List α → List α`** - Concatenate two lists (notation `++`) [src/Init/Data/List/Basic.lean:40-41]().

### List Membership and Quantification

Lists support membership predicates and decidable quantifiers:

```mermaid
graph TB
    subgraph "Membership"
        Mem["a ∈ l<br/>Membership predicate"]
        Contains["l.contains a<br/>Bool (with BEq)"]
    end
    
    subgraph "Quantification"
        Any["l.any p<br/>∃ x ∈ l, p x"]
        All["l.all p<br/>∀ x ∈ l, p x"]
    end
    
    subgraph "Finding"
        Find["find? p l<br/>Option α"]
        FindIdx["findIdx p l<br/>Nat"]
    end
    
    Mem --> Contains
    Any --> Find
    All --> Find
```

**Diagram: List Membership and Finding**

Sources: [src/Init/Data/List/Basic.lean:44-52](), [src/Init/Data/List/Find.lean:32-120]()

- **`Mem : List α → α → Prop`** - Membership relation, notation `a ∈ l` [src/Init/Data/List/Basic.lean:44-45]().
- **`any : (α → Bool) → List α → Bool`** - True if any element satisfies predicate [src/Init/Data/List/Basic.lean:52-53]().
- **`find? : (α → Bool) → List α → Option α`** - Returns first element satisfying predicate [src/Init/Data/List/Find.lean:106-120]().

## Array: Dynamic C Arrays

`Array α` is a wrapper around `List α` in the logic, but uses efficient C arrays at runtime via extern declarations [src/Init/Data/Array/Basic.lean:158-194]().

### Array Structure

From [src/Init/Data/Array/Basic.lean:31-110]():

```lean
structure Array (α : Type u) where
  toList : List α
```

### Core Array Operations

```mermaid
graph TB
    subgraph "Construction"
        Empty["#[]<br/>empty"]
        Singleton["#[x]<br/>singleton"]
    end
    
    subgraph "Access"
        Size["size : O(1)"]
        GetElem["xs[i] : O(1)"]
    end
    
    subgraph "Mutation"
        Push["push xs x : O(1)*"]
        Pop["pop xs : O(1)"]
        Set["set xs i v : O(1)*"]
    end
    
    Empty --> Push
    Push --> Size
    Size --> GetElem
    Set --> GetElem
```

**Diagram: Array Operations (* = in-place if unique reference)**

Sources: [src/Init/Data/Array/Basic.lean:28-110](), [src/Init/Data/Array/Lemmas.lean:47-105]()

Key operations:
- **`size : Array α → Nat`** - Number of elements, O(1) [src/Init/Data/Array/Basic.lean:154-155]().
- **`push : Array α → α → Array α`** - Append element (in-place if unique) [src/Init/Data/Array/Basic.lean:48-49]().
- **`set : Array α → Nat → α → Array α`** - Update element (in-place if unique) [src/Init/Data/Array/Basic.lean:43-45]().
- **`uget : Array α → USize → α`** - Low-level indexing as fast as C [src/Init/Data/Array/Basic.lean:173-175]().

### Indexing Patterns

Arrays support multiple indexing modes via `GetElem` instances [src/Init/GetElem.lean:69-110]():

| Syntax | Type | Bounds Check | Performance |
|--------|------|--------------|-------------|
| `xs[i]` | `Nat` | Compile-time proof `i < xs.size` | O(1), no runtime check [src/Init/GetElem.lean:82]() |
| `xs[i]?` | `Nat` | Runtime | O(1), returns `Option α` [src/Init/GetElem.lean:116]() |
| `xs[i]!` | `Nat` | Runtime with panic | O(1), panics if out of bounds [src/Init/GetElem.lean:119]() |

## Vector: Size-Indexed Arrays

`Vector α n` is a dependent pair of an array and a proof that its size is `n` [src/Init/Data/Vector/Basic.lean:32-37]().

### Vector Construction and Access

```mermaid
graph TB
    subgraph "Construction"
        Lit["#v[x, y, z]<br/>Literal syntax"]
        Mk["Vector.mk xs h<br/>From Array + proof"]
    end
    
    subgraph "Access"
        Get["xs[i : Fin n]<br/>Bounded by type"]
        ToArray["xs.toArray<br/>Extract array"]
    end
    
    subgraph "Operations"
        Push["push : Vector α n → α → Vector α (n+1)"]
        Pop["pop : Vector α (n+1) → Vector α n"]
    end
    
    Lit --> Get
    Mk --> Get
    Get --> Push
    Push --> Pop
```

**Diagram: Vector Operations**

Sources: [src/Init/Data/Vector/Basic.lean:32-143](), [src/Init/Data/Vector/Lemmas.lean:47-73]()

Key operations:
- **`get : Vector α n → Fin n → α`** - Indexing with `Fin` proves bounds statically [src/Init/Data/Vector/Basic.lean:99-101]().
- **`push : Vector α n → α → Vector α (n + 1)`** - Type tracks size change [src/Init/Data/Vector/Basic.lean:140-142]().
- **`pop : Vector α n → Vector α (n - 1)`** - Removes last element [src/Init/Data/Vector/Basic.lean:145-146]().

## Conversions Between Collection Types

```mermaid
graph TB
    List["List α"]
    Array["Array α"]
    Vector["Vector α n"]
    
    List -->|"toArray : O(n)"| Array
    Array -->|"toList : O(1)"| List
    
    Array -->|"toVector : O(1)<br/>+ size proof"| Vector
    Vector -->|"toArray : O(1)"| Array
    
    List -->|"1. toArray<br/>2. toVector"| Vector
```

**Diagram: Collection Type Conversions**

Sources: [src/Init/Data/Array/Basic.lean:31-33](), [src/Init/Data/Vector/Basic.lean:44-45](), [src/Init/Data/Array/Lemmas.lean:58-65]()

### Conversion Functions

| From | To | Function | Complexity | Notes |
|------|-----|----------|-----------|-------|
| `List α` | `Array α` | `List.toArray` | O(n) | Copies list to array [src/Init/Data/Array/Basic.lean:31-33]() |
| `Array α` | `List α` | `Array.toList` | O(1) | Zero-cost (same repr) [src/Init/Data/Array/Basic.lean:34-35]() |
| `Array α` | `Vector α xs.size` | `Array.toVector` | O(1) | Adds size proof [src/Init/Data/Vector/Basic.lean:44-45]() |
| `Vector α n` | `Array α` | `Vector.toArray` | O(1) | Extracts underlying array [src/Init/Data/Vector/Basic.lean:34]() |

## Optimization and Lemmas

Lean provides a large suite of lemmas for `simp` and `grind` to optimize collection operations.

### Simp Normal Forms
- **List/Array/Vector variables**: Naming conventions are enforced by linters [src/Init/Data/List/Lemmas.lean:88-89]().
- **Conversion movement**: Operations like `length` or `toArray` are moved inwards to make conversions effective [src/Init/Data/List/Lemmas.lean:48-49]().
- **Structural simplification**: `map` is distributed over `append` and `reverse` [src/Init/Data/List/Lemmas.lean:52-54]().
- **Arithmetic**: `drop i (drop j L)` simplifies to `drop (i + j) L` [src/Init/Data/List/Lemmas.lean:55-56]().

### Key Verification Lemmas
- **`ext`**: Extensionality for arrays; two arrays are equal if their sizes and elements are equal [src/Init/Data/Array/Basic.lean:50-84]().
- **`getElem_push`**: Describes indexing into an array after a push [src/Init/Data/Array/Lemmas.lean:187-193]().
- **`pmap`**: Partial map that attaches proofs to elements [src/Init/Data/List/Attach.lean:28-31]().
- **`attach`**: Transforms `List α` into `List {x // x ∈ l}` for well-founded recursion [src/Init/Data/List/Attach.lean:60]().

Sources: [src/Init/Data/List/Lemmas.lean:47-63](), [src/Init/Data/Array/Basic.lean:50-84](), [src/Init/Data/List/Attach.lean:133-135]()

---

# Page: BitVector Library

# BitVector Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Classical.lean](src/Init/Classical.lean)
- [src/Init/Data/BitVec/Basic.lean](src/Init/Data/BitVec/Basic.lean)
- [src/Init/Data/BitVec/BasicAux.lean](src/Init/Data/BitVec/BasicAux.lean)
- [src/Init/Data/BitVec/Bitblast.lean](src/Init/Data/BitVec/Bitblast.lean)
- [src/Init/Data/BitVec/Folds.lean](src/Init/Data/BitVec/Folds.lean)
- [src/Init/Data/BitVec/Lemmas.lean](src/Init/Data/BitVec/Lemmas.lean)
- [src/Init/Data/Bool.lean](src/Init/Data/Bool.lean)
- [src/Init/Data/Fin/Basic.lean](src/Init/Data/Fin/Basic.lean)
- [src/Init/Data/Fin/Lemmas.lean](src/Init/Data/Fin/Lemmas.lean)
- [src/Init/Data/Int/Basic.lean](src/Init/Data/Int/Basic.lean)
- [src/Init/Data/Int/DivMod/Basic.lean](src/Init/Data/Int/DivMod/Basic.lean)
- [src/Init/Data/Int/DivMod/Bootstrap.lean](src/Init/Data/Int/DivMod/Bootstrap.lean)
- [src/Init/Data/Int/DivMod/Lemmas.lean](src/Init/Data/Int/DivMod/Lemmas.lean)
- [src/Init/Data/Int/Lemmas.lean](src/Init/Data/Int/Lemmas.lean)
- [src/Init/Data/Int/LemmasAux.lean](src/Init/Data/Int/LemmasAux.lean)
- [src/Init/Data/Int/Order.lean](src/Init/Data/Int/Order.lean)
- [src/Init/Data/Nat/Basic.lean](src/Init/Data/Nat/Basic.lean)
- [src/Init/Data/Nat/Bitwise/Lemmas.lean](src/Init/Data/Nat/Bitwise/Lemmas.lean)
- [src/Init/Data/Nat/Div/Lemmas.lean](src/Init/Data/Nat/Div/Lemmas.lean)
- [src/Init/Data/Nat/Lemmas.lean](src/Init/Data/Nat/Lemmas.lean)
- [src/Init/Data/SInt.lean](src/Init/Data/SInt.lean)
- [src/Init/Data/SInt/Basic.lean](src/Init/Data/SInt/Basic.lean)
- [src/Init/Data/SInt/Bitwise.lean](src/Init/Data/SInt/Bitwise.lean)
- [src/Init/Data/SInt/IntToBitVec.lean](src/Init/Data/SInt/IntToBitVec.lean)
- [src/Init/Data/SInt/Lemmas.lean](src/Init/Data/SInt/Lemmas.lean)
- [src/Init/Data/UInt.lean](src/Init/Data/UInt.lean)
- [src/Init/Data/UInt/Basic.lean](src/Init/Data/UInt/Basic.lean)
- [src/Init/Data/UInt/BasicAux.lean](src/Init/Data/UInt/BasicAux.lean)
- [src/Init/Data/UInt/Bitwise.lean](src/Init/Data/UInt/Bitwise.lean)
- [src/Init/Data/UInt/IntToBitVec.lean](src/Init/Data/UInt/IntToBitVec.lean)
- [src/Init/Data/UInt/Lemmas.lean](src/Init/Data/UInt/Lemmas.lean)
- [src/Init/PropLemmas.lean](src/Init/PropLemmas.lean)
- [src/Lean/Meta/Tactic/BVDecide/Counterexample.lean](src/Lean/Meta/Tactic/BVDecide/Counterexample.lean)
- [src/Std/Data/DHashMap/Internal/Index.lean](src/Std/Data/DHashMap/Internal/Index.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/Normalize/BitVec.lean](src/Std/Tactic/BVDecide/Normalize/BitVec.lean)
- [src/Std/Tactic/BVDecide/Normalize/Bool.lean](src/Std/Tactic/BVDecide/Normalize/Bool.lean)
- [src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean](src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean)
- [src/Std/Tactic/BVDecide/Normalize/Equal.lean](src/Std/Tactic/BVDecide/Normalize/Equal.lean)
- [src/Std/Tactic/BVDecide/Reflect.lean](src/Std/Tactic/BVDecide/Reflect.lean)

</details>



## Purpose and Scope

The BitVector library provides fixed-width integer types with comprehensive support for bitwise operations, arithmetic, and formal verification. `BitVec` types represent modular integers with a specified width `w`, stored as `Fin (2^w)` internally [src/Init/Data/BitVec/Basic.lean:23-31](). This representation enables efficient computation while maintaining a rich set of proven properties for both signed and unsigned interpretations.

The library supports the SMT-LIB v2 QF_BV logic operations and integrates with Lean's `bv_decide` tactic for automated reasoning [src/Init/Data/BitVec/Bitblast.lean:30-37]().

## Core Representation

```mermaid
graph TB
    BitVec["BitVec w<br/>Fixed-width bitvector"]
    Fin["Fin (2^w)<br/>Bounded natural"]
    Nat["Nat<br/>Underlying value"]
    
    BitVec -->|"toFin"| Fin
    Fin -->|"val"| Nat
    BitVec -->|"toNat"| Nat
    BitVec -->|"toInt"| Int["Int<br/>Two's complement"]
    
    Nat -->|"ofNat w"| BitVec
    Int -->|"ofInt w"| BitVec
    Fin -->|"ofFin"| BitVec
    
    subgraph "Core Properties"
        IsLt["x.isLt : x.toNat < 2^w"]
        Mod["toNat = val % 2^w"]
    end
```

**Type Definition**: `BitVec w` is a modular integer type. For `w = 0`, the type is a subsingleton where all values equal `BitVec.nil` [src/Init/Data/BitVec/Basic.lean:58-67](). For `w > 0`, it behaves as an unsigned integer in the range $[0, 2^w - 1]$.

**Sources**: [src/Init/Data/BitVec/Basic.lean:23-40](), [src/Init/Data/BitVec/Basic.lean:58-67](), [src/Init/Data/BitVec/Lemmas.lean:139-144]()

## Construction and Conversion

```mermaid
graph LR
    subgraph "Literal Syntax"
        NumLit["i#w<br/>BitVec.ofNat w i"]
        LTLit["i#'lt<br/>BitVec.ofNatLT i lt"]
    end
    
    subgraph "Constructors"
        ofNat["BitVec.ofNat w n<br/>n % 2^w"]
        ofNatLT["BitVec.ofNatLT n lt<br/>No truncation"]
        ofInt["BitVec.ofInt w i<br/>Two's complement"]
        ofFin["BitVec.ofFin (n : Fin 2^w)"]
        ofBool["BitVec.ofBool b<br/>0#1 or 1#1"]
        zero["BitVec.zero w<br/>All bits 0"]
        allOnes["BitVec.allOnes w<br/>All bits 1"]
    end
    
    subgraph "Extractors"
        toNat["toNat : Nat"]
        toInt["toInt : Int"]
        toFin["toFin : Fin 2^w"]
    end
```

**Key Functions**:
- `BitVec.ofNat (w : Nat) (n : Nat) : BitVec w`: Constructs a bitvector by taking `n % 2^w` [src/Init/Data/BitVec/Basic.lean:49-52]().
- `BitVec.ofNatLT (n : Nat) (h : n < 2^w) : BitVec w`: Efficient construction when the value is known to be in bounds [src/Init/Data/BitVec/Basic.lean:73-73]().
- `BitVec.toInt (x : BitVec n) : Int`: Interprets the bitvector using two's complement [src/Init/Data/BitVec/Basic.lean:145-150]().
- `BitVec.ofInt (n : Nat) (i : Int) : BitVec n`: Converts an integer to its two's complement bitvector representation [src/Init/Data/BitVec/Basic.lean:158-167]().

**Sources**: [src/Init/Data/BitVec/Basic.lean:37-81](), [src/Init/Data/BitVec/Basic.lean:145-198]()

## Bit Access Operations

The library provides multiple ways to access individual bits, supporting both LSB (Least Significant Bit) and MSB (Most Significant Bit) indexing.

| Operation | Type | Description |
|-----------|------|-------------|
| `getLsbD` | `BitVec w → Nat → Bool` | Get bit at index (LSB 0); returns `false` if index $\ge w$ [src/Init/Data/BitVec/Basic.lean:104-106](). |
| `getMsbD` | `BitVec w → Nat → Bool` | Get bit at index (MSB 0); returns `false` if index $\ge w$ [src/Init/Data/BitVec/Basic.lean:108-109](). |
| `getLsb` | `BitVec w → Fin w → Bool` | Get bit at index with proof of bounds [src/Init/Data/BitVec/Basic.lean:88-88](). |
| `x[i]` | `Bool` | `GetElem` instance for bit access where `i < w` [src/Init/Data/BitVec/Basic.lean:118-119](). |
| `x[i]?` | `Option Bool` | Safe indexing returning `none` if out of bounds [src/Init/Data/BitVec/Basic.lean:91-92](). |
| `msb` | `Bool` | Returns the most significant bit (sign bit) [src/Init/Data/BitVec/Basic.lean:112-112](). |

**Key Theorems**:
- `getLsbD_eq_getElem`: Relates `getLsbD` to `x[i]` notation [src/Init/Data/BitVec/Basic.lean:133-135]().
- `getMsbD_eq_getLsbD`: Defines MSB indexing in terms of LSB indexing: `x.getMsbD i = (decide (i < w) && x.getLsbD (w - 1 - i))` [src/Init/Data/BitVec/Lemmas.lean:160-160]().
- `getElem_eq_testBit_toNat`: Connects bit access to `Nat.testBit` on the underlying value [src/Init/Data/BitVec/Basic.lean:130-131]().

**Sources**: [src/Init/Data/BitVec/Basic.lean:83-137](), [src/Init/Data/BitVec/Lemmas.lean:41-104]()

## Arithmetic and Bitwise Operations

### Basic Arithmetic
BitVec implements standard modular arithmetic. Signed operations (like `sdiv`, `srem`) are defined by interpreting the bitvector as an `Int` via two's complement [src/Init/Data/BitVec/Basic.lean:145-150]().

- **Unsigned**: `+`, `-`, `*`, `/` (udiv), `%` (umod).
- **Signed**: `sdiv`, `smod`, `srem` [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:74-101]().
- **Overflow**: `uaddOverflow`, `saddOverflow`, `umulOverflow`, `smulOverflow`.

### Bitwise Logic
Operations are implemented via `Nat` bitwise primitives [src/Init/Data/Nat/Bitwise/Lemmas.lean:60-68]().
- **Logic**: `&&&` (and), `|||` (or), `^^^` (xor), `~~~` (not).
- **Shifts**: `<<<` (shiftLeft), `>>>` (shiftRight), `sshiftRight` (arithmetic).
- **Rotations**: `rotateLeft`, `rotateRight`.

**Sources**: [src/Init/Data/BitVec/Basic.lean:373-509](), [src/Init/Data/Nat/Bitwise/Lemmas.lean:89-144](), [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:74-138]()

## Bit Blasting Infrastructure

Bit blasting is the process of converting bitvector operations into boolean circuits. This is essential for the `bv_decide` tactic to interface with SAT solvers [src/Init/Data/BitVec/Bitblast.lean:30-37]().

```mermaid
graph TB
    subgraph "Logical Representation"
        Mul["x * y : BitVec w"]
        Add["x + y : BitVec w"]
    end
    
    subgraph "Bit Blasting Layer"
        MulRec["mulRec x y w"]
        Adc["adc x y c<br/>(Add with Carry)"]
    end
    
    subgraph "Circuit Primitives"
        AtLeastTwo["Bool.atLeastTwo<br/>(Majority Gate)"]
        Xor["Bool.xor<br/>(Sum Gate)"]
    end
    
    Mul -->|"getLsbD_mul"| MulRec
    Add -->|"add_eq_adc"| Adc
    Adc -->|"adcb"| Xor
    Adc -->|"adcb"| AtLeastTwo
```

**Key Bit Blasting Lemmas**:
- `add_eq_adc`: Shows that `x + y` is equivalent to a ripple-carry adder circuit [src/Init/Data/BitVec/Bitblast.lean:48-49]().
- `getLsbD_mul`: Equates multiplication to the `mulRec` circuit [src/Init/Data/BitVec/Bitblast.lean:54-58]().
- `mulRec_succ_eq`: Provides the recursive step for building a multiplication circuit using shifts and additions [src/Init/Data/BitVec/Bitblast.lean:75-79]().

**Sources**: [src/Init/Data/BitVec/Bitblast.lean:27-110](), [src/Init/Data/BitVec/Bitblast.lean:134-143](), [src/Init/Data/BitVec/Bitblast.lean:184-188]()

## Integration and Normalization

The library includes extensive normalization rules under the `bv_normalize` simp set to simplify expressions before bit-blasting or proof search [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:19-21]().

**Common Normalizations**:
- **Comparison**: `x ≤ y` is normalized to `!y.ult x` [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:29-34]().
- **Signed Logic**: `slt` (signed less than) is reduced to `ult` (unsigned) combined with sign bit checks [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:53-56]().
- **Constants**: Operations with `0#w`, `1#w`, or `-1#w` (all ones) are simplified [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:156-185]().
- **Bit Access**: `x[i]'h` is normalized to `getLsbD x i` [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:146-148]().

**Sources**: [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:27-154](), [src/Std/Tactic/BVDecide/Normalize/BitVec.lean:188-223]()

## Width Manipulation

Operations for changing bitvector size or extracting sub-vectors:

- `BitVec.setWidth (v : Nat) (x : BitVec w)`: Resizes to width `v`, either truncating or zero-extending [src/Init/Data/BitVec/Basic.lean:564-570]().
- `BitVec.extractLsb (hi lo : Nat) (x : BitVec w)`: Extracts a contiguous range of bits $[hi, lo]$ [src/Init/Data/BitVec/Basic.lean:654-660]().
- `x ++ y`: Concatenates two bitvectors, resulting in a width of `w1 + w2` [src/Init/Data/BitVec/Basic.lean:613-617]().
- `BitVec.signExtend (v : Nat) (x : BitVec w)`: Resizes to width `v` using sign-extension (copying the MSB) [src/Init/Data/BitVec/Basic.lean:595-601]().

**Sources**: [src/Init/Data/BitVec/Basic.lean:564-694]()

---

# Page: Foundational Types and Operations

# Foundational Types and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Control.lean](src/Init/Control.lean)
- [src/Init/Control/Basic.lean](src/Init/Control/Basic.lean)
- [src/Init/Control/Lawful/Basic.lean](src/Init/Control/Lawful/Basic.lean)
- [src/Init/Control/Lawful/Instances.lean](src/Init/Control/Lawful/Instances.lean)
- [src/Init/Control/Lawful/MonadAttach/Lemmas.lean](src/Init/Control/Lawful/MonadAttach/Lemmas.lean)
- [src/Init/Core.lean](src/Init/Core.lean)
- [src/Init/Data/BitVec/Bootstrap.lean](src/Init/Data/BitVec/Bootstrap.lean)
- [src/Init/Data/Dyadic.lean](src/Init/Data/Dyadic.lean)
- [src/Init/Data/Dyadic/Basic.lean](src/Init/Data/Dyadic/Basic.lean)
- [src/Init/Data/Dyadic/Instances.lean](src/Init/Data/Dyadic/Instances.lean)
- [src/Init/Data/Dyadic/Inv.lean](src/Init/Data/Dyadic/Inv.lean)
- [src/Init/Data/Dyadic/Round.lean](src/Init/Data/Dyadic/Round.lean)
- [src/Init/Data/Float.lean](src/Init/Data/Float.lean)
- [src/Init/Data/Int/Bitwise/Lemmas.lean](src/Init/Data/Int/Bitwise/Lemmas.lean)
- [src/Init/Data/Int/Gcd.lean](src/Init/Data/Int/Gcd.lean)
- [src/Init/Data/Int/Pow.lean](src/Init/Data/Int/Pow.lean)
- [src/Init/Data/List/SplitOn/Lemmas.lean](src/Init/Data/List/SplitOn/Lemmas.lean)
- [src/Init/Data/Nat.lean](src/Init/Data/Nat.lean)
- [src/Init/Data/Nat/Bitwise/Basic.lean](src/Init/Data/Nat/Bitwise/Basic.lean)
- [src/Init/Data/Nat/Div.lean](src/Init/Data/Nat/Div.lean)
- [src/Init/Data/Nat/Dvd.lean](src/Init/Data/Nat/Dvd.lean)
- [src/Init/Data/Nat/Gcd.lean](src/Init/Data/Nat/Gcd.lean)
- [src/Init/Data/Nat/Lcm.lean](src/Init/Data/Nat/Lcm.lean)
- [src/Init/Data/Nat/MinMax.lean](src/Init/Data/Nat/MinMax.lean)
- [src/Init/Data/Nat/Mod.lean](src/Init/Data/Nat/Mod.lean)
- [src/Init/Data/Nat/Sqrt.lean](src/Init/Data/Nat/Sqrt.lean)
- [src/Init/Data/Nat/Sqrt/Basic.lean](src/Init/Data/Nat/Sqrt/Basic.lean)
- [src/Init/Data/Nat/Sqrt/Lemmas.lean](src/Init/Data/Nat/Sqrt/Lemmas.lean)
- [src/Init/Data/Nat/ToString.lean](src/Init/Data/Nat/ToString.lean)
- [src/Init/Data/OfScientific.lean](src/Init/Data/OfScientific.lean)
- [src/Init/Data/OfScientific/Basic.lean](src/Init/Data/OfScientific/Basic.lean)
- [src/Init/Data/Rat/Basic.lean](src/Init/Data/Rat/Basic.lean)
- [src/Init/Data/Rat/Lemmas.lean](src/Init/Data/Rat/Lemmas.lean)
- [src/Init/Data/Repr.lean](src/Init/Data/Repr.lean)
- [src/Init/Data/SInt/Float.lean](src/Init/Data/SInt/Float.lean)
- [src/Init/Data/SInt/Float32.lean](src/Init/Data/SInt/Float32.lean)
- [src/Init/Data/String.lean](src/Init/Data/String.lean)
- [src/Init/Data/String/Basic.lean](src/Init/Data/String/Basic.lean)
- [src/Init/Data/String/Bootstrap.lean](src/Init/Data/String/Bootstrap.lean)
- [src/Init/Data/String/Decode.lean](src/Init/Data/String/Decode.lean)
- [src/Init/Data/String/Defs.lean](src/Init/Data/String/Defs.lean)
- [src/Init/Data/String/Extra.lean](src/Init/Data/String/Extra.lean)
- [src/Init/Data/String/Iterate.lean](src/Init/Data/String/Iterate.lean)
- [src/Init/Data/String/Lemmas.lean](src/Init/Data/String/Lemmas.lean)
- [src/Init/Data/String/Lemmas/Basic.lean](src/Init/Data/String/Lemmas/Basic.lean)
- [src/Init/Data/String/Lemmas/IsEmpty.lean](src/Init/Data/String/Lemmas/IsEmpty.lean)
- [src/Init/Data/String/Lemmas/Iterate.lean](src/Init/Data/String/Lemmas/Iterate.lean)
- [src/Init/Data/String/Lemmas/Modify.lean](src/Init/Data/String/Lemmas/Modify.lean)
- [src/Init/Data/String/Lemmas/Order.lean](src/Init/Data/String/Lemmas/Order.lean)
- [src/Init/Data/String/Lemmas/Pattern.lean](src/Init/Data/String/Lemmas/Pattern.lean)
- [src/Init/Data/String/Lemmas/Pattern/Basic.lean](src/Init/Data/String/Lemmas/Pattern/Basic.lean)
- [src/Init/Data/String/Lemmas/Pattern/Char.lean](src/Init/Data/String/Lemmas/Pattern/Char.lean)
- [src/Init/Data/String/Lemmas/Pattern/Find.lean](src/Init/Data/String/Lemmas/Pattern/Find.lean)
- [src/Init/Data/String/Lemmas/Pattern/Find/Char.lean](src/Init/Data/String/Lemmas/Pattern/Find/Char.lean)
- [src/Init/Data/String/Lemmas/Pattern/Find/Pred.lean](src/Init/Data/String/Lemmas/Pattern/Find/Pred.lean)
- [src/Init/Data/String/Lemmas/Pattern/Find/String.lean](src/Init/Data/String/Lemmas/Pattern/Find/String.lean)
- [src/Init/Data/String/Lemmas/Pattern/Pred.lean](src/Init/Data/String/Lemmas/Pattern/Pred.lean)
- [src/Init/Data/String/Lemmas/Pattern/Split.lean](src/Init/Data/String/Lemmas/Pattern/Split.lean)
- [src/Init/Data/String/Lemmas/Pattern/Split/Basic.lean](src/Init/Data/String/Lemmas/Pattern/Split/Basic.lean)
- [src/Init/Data/String/Lemmas/Pattern/String/Basic.lean](src/Init/Data/String/Lemmas/Pattern/String/Basic.lean)
- [src/Init/Data/String/Lemmas/Pattern/String/ForwardPattern.lean](src/Init/Data/String/Lemmas/Pattern/String/ForwardPattern.lean)
- [src/Init/Data/String/Lemmas/Pattern/String/ForwardSearcher.lean](src/Init/Data/String/Lemmas/Pattern/String/ForwardSearcher.lean)
- [src/Init/Data/String/Lemmas/Splits.lean](src/Init/Data/String/Lemmas/Splits.lean)
- [src/Init/Data/String/Modify.lean](src/Init/Data/String/Modify.lean)
- [src/Init/Data/String/Pattern/Basic.lean](src/Init/Data/String/Pattern/Basic.lean)
- [src/Init/Data/String/Pattern/Char.lean](src/Init/Data/String/Pattern/Char.lean)
- [src/Init/Data/String/Pattern/Pred.lean](src/Init/Data/String/Pattern/Pred.lean)
- [src/Init/Data/String/Pattern/String.lean](src/Init/Data/String/Pattern/String.lean)
- [src/Init/Data/String/PosRaw.lean](src/Init/Data/String/PosRaw.lean)
- [src/Init/Data/String/Search.lean](src/Init/Data/String/Search.lean)
- [src/Init/Data/String/Slice.lean](src/Init/Data/String/Slice.lean)
- [src/Init/Data/String/Subslice.lean](src/Init/Data/String/Subslice.lean)
- [src/Init/Data/String/Substring.lean](src/Init/Data/String/Substring.lean)
- [src/Init/Data/String/Termination.lean](src/Init/Data/String/Termination.lean)
- [src/Init/Data/ToString/Basic.lean](src/Init/Data/ToString/Basic.lean)
- [src/Init/Data/ToString/Name.lean](src/Init/Data/ToString/Name.lean)
- [src/Init/Grind/FieldNormNum.lean](src/Init/Grind/FieldNormNum.lean)
- [src/Init/Grind/Ordered.lean](src/Init/Grind/Ordered.lean)
- [src/Init/Grind/Ordered/Rat.lean](src/Init/Grind/Ordered/Rat.lean)
- [src/Init/Grind/Ring.lean](src/Init/Grind/Ring.lean)
- [src/Init/Grind/Ring/CommSolver.lean](src/Init/Grind/Ring/CommSolver.lean)
- [src/Init/Grind/Ring/OfScientific.lean](src/Init/Grind/Ring/OfScientific.lean)
- [src/Init/GrindInstances.lean](src/Init/GrindInstances.lean)
- [src/Init/GrindInstances/Ring.lean](src/Init/GrindInstances/Ring.lean)
- [src/Init/GrindInstances/Ring/Rat.lean](src/Init/GrindInstances/Ring/Rat.lean)
- [src/Init/Internal.lean](src/Init/Internal.lean)
- [src/Init/Internal/Order.lean](src/Init/Internal/Order.lean)
- [src/Init/Internal/Order/MonadTail.lean](src/Init/Internal/Order/MonadTail.lean)
- [src/Init/Internal/Order/While.lean](src/Init/Internal/Order/While.lean)
- [src/Init/Omega/IntList.lean](src/Init/Omega/IntList.lean)
- [src/Init/Prelude.lean](src/Init/Prelude.lean)
- [src/Init/SimpLemmas.lean](src/Init/SimpLemmas.lean)
- [src/Init/System/FilePath.lean](src/Init/System/FilePath.lean)
- [src/Init/System/IOError.lean](src/Init/System/IOError.lean)
- [src/Init/WF.lean](src/Init/WF.lean)
- [src/Init/While.lean](src/Init/While.lean)
- [src/Lean/Data/Json/Printer.lean](src/Lean/Data/Json/Printer.lean)
- [src/Lean/Data/Name.lean](src/Lean/Data/Name.lean)
- [src/Lean/Data/Trie.lean](src/Lean/Data/Trie.lean)
- [src/Lean/Elab/Tactic/Do.lean](src/Lean/Elab/Tactic/Do.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Array.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/Array.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/CtorIdx.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/CtorIdx.lean)
- [src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/List.lean](src/Lean/Meta/Tactic/Simp/BuiltinSimprocs/List.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/Std/Do.lean](src/Std/Do.lean)
- [src/Std/Do/Internal.lean](src/Std/Do/Internal.lean)
- [src/Std/Do/Internal/Ensures.lean](src/Std/Do/Internal/Ensures.lean)
- [src/Std/Do/Internal/Ensures/Def.lean](src/Std/Do/Internal/Ensures/Def.lean)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)
- [tests/elab/simprocDigitChar.lean](tests/elab/simprocDigitChar.lean)
- [tests/elab/while_extrinsic.lean](tests/elab/while_extrinsic.lean)

</details>



The Lean 4 Foundational Library provides the core types, data structures, and operations that form the basis of all Lean programs. Located primarily in the `Init` module, this library defines fundamental concepts like equality, logical operations, basic data types, and essential typeclasses. It serves as the foundation upon which the rest of the Lean ecosystem is built.

For information about specific data structures like lists, arrays, and vectors, see [Collection Types](#5.1). For information about BitVectors, see [BitVector Library](#5.2).

## Overview of the Foundational Library

The foundational library is organized into several key components that handle core logic, well-founded recursion, and monadic infrastructure.

```mermaid
flowchart TD
    subgraph "Init Module"
        Prelude["Init.Prelude<br/>Core definitions"]
        Core["Init.Core<br/>Basic types and typeclasses"]
        WF["Init.WF<br/>Well-founded recursion"]
        Control["Init.Control<br/>Monadic operations"]
        Data["Init.Data<br/>Data structures"]
    end
    
    Prelude --> Core
    Core --> WF
    Core --> Control
    Core --> Data
```

Sources: [src/Init/Prelude.lean:15-22](), [src/Init/Core.lean:1-13]()

## Core Definitions in Prelude

The `Init.Prelude` module is the first file in the Lean import hierarchy. It sets up basic definitions that the Lean compiler has "built-in knowledge" about, such as types used in the desugaring of `do` notation or the pattern match compiler.

```mermaid
flowchart LR
    subgraph "Logic & Equality"
        id["id: α → α<br/>Identity function"]
        eq["Eq: α → α → Prop<br/>Equality relation"]
        heq["HEq: α → β → Prop<br/>Heterogeneous equality"]
    end
    
    subgraph "Fundamental Types"
        PUnit["PUnit: Sort u<br/>Universe-polymorphic Unit"]
        Bool["Bool: Type<br/>Boolean values"]
        Nat["Nat: Type<br/>Natural numbers"]
    end

    subgraph "Compiler Primitives"
        lcErased["lcErased<br/>Erased info marker"]
        lcAny["lcAny<br/>Type dependency marker"]
    end
```

Sources: [src/Init/Prelude.lean:15-22](), [src/Init/Prelude.lean:27-33](), [src/Init/Prelude.lean:42-45](), [src/Init/Prelude.lean:73-77](), [src/Init/Prelude.lean:95-98](), [src/Init/Prelude.lean:107-112](), [src/Init/Prelude.lean:131-131]()

### Identity and Equality

The identity function `id` is used to explicitly assign a type to an expression, which is crucial for typeclass inference. Equality `Eq` is an inductive type with a single constructor `refl`.

- `Eq.subst`: The fundamental property of substitution [src/Init/Prelude.lean:59-64]().
- `HEq`: Heterogeneous equality, used when terms might have different types [src/Init/Prelude.lean:95-98]().

Sources: [src/Init/Prelude.lean:73-77](), [src/Init/Prelude.lean:131-131]()

### Boolean and Propositional Logic

Lean distinguishes between `Bool` (runtime data) and `Prop` (compile-time proofs).
- `Bool`: Contains `true` and `false` [src/Init/Prelude.lean:107-112]().
- `Iff` (↔): Logical bi-implication, defined as a structure with `mp` and `mpr` [src/Init/Core.lean:188-195]().

Sources: [src/Init/Prelude.lean:107-112](), [src/Init/Core.lean:188-195]()

## Well-Founded Recursion

The `Init.WF` module provides the machinery for proving termination. A function terminates if its arguments decrease according to a well-founded relation `r`.

```mermaid
flowchart TD
    subgraph "WF Infrastructure"
        Acc["Acc r x<br/>Accessibility predicate"]
        WellFounded["WellFounded r<br/>Relation is well-founded"]
        WFR["WellFoundedRelation α<br/>Class for standard relation"]
    end

    subgraph "Fixpoints"
        fix["WellFounded.fix<br/>WF Fixpoint operator"]
        fix_eq["fix_eq<br/>Fixpoint equation theorem"]
    end

    Acc --> WellFounded
    WellFounded --> WFR
    WFR --> fix
```

Sources: [src/Init/WF.lean:25-31](), [src/Init/WF.lean:60-64](), [src/Init/WF.lean:73-77](), [src/Init/WF.lean:135-142]()

### Accessibility and Fixpoints

- `Acc`: An element `x` is accessible if all `y` such that `r y x` are also accessible [src/Init/WF.lean:25-31]().
- `WellFounded.fix`: The core operator used by the compiler to implement recursive functions [src/Init/WF.lean:135-136]().
- `InvImage.wf`: Proves that the inverse image of a well-founded relation is also well-founded [src/Init/WF.lean:173-184]().

Sources: [src/Init/WF.lean:25-31](), [src/Init/WF.lean:135-142]()

## Monadic Infrastructure and Laws

Lean's `do` notation and functional effects rely on a hierarchy of typeclasses. `Lawful` variants provide proofs that the implementations satisfy expected algebraic laws.

### Monad Hierarchy

| Class | Key Operation | Description |
| :--- | :--- | :--- |
| `Functor` | `map` (<$>) | Apply a function to a wrapped value. |
| `Applicative` | `seq` (<*>) | Apply a wrapped function to a wrapped value. |
| `Monad` | `bind` (>>=) | Sequence computations where later steps depend on earlier results. |

Sources: [src/Init/Control/Lawful/Basic.lean:29-42](), [src/Init/Control/Lawful/Basic.lean:68-103](), [src/Init/Control/Lawful/Basic.lean:131-160]()

### Lawful Instances

The library provides proofs for standard transformers like `ExceptT` and `OptionT`.
- `ExceptT.ext`: Extensionality for the `ExceptT` transformer [src/Init/Control/Lawful/Instances.lean:29-31]().
- `LawfulMonad (Except ε)`: Proof that the `Except` monad is lawful [src/Init/Control/Lawful/Instances.lean:161-164]().

Sources: [src/Init/Control/Lawful/Instances.lean:27-107](), [src/Init/Control/Lawful/Instances.lean:171-180]()

## Data and String Operations

Foundational data operations include conversions and specialized string handling.

### Repr and ToString

- `Repr`: Used for producing programmer-friendly, potentially parseable string representations [src/Init/Data/Repr.lean:25-30]().
- `Repr.addAppParen`: Helper to correctly parenthesize function applications in output [src/Init/Data/Repr.lean:90-94]().

Sources: [src/Init/Data/Repr.lean:25-30](), [src/Init/Data/Repr.lean:90-94]()

### UTF-8 and String Slices

Strings in Lean are UTF-8 encoded. The library provides efficient byte-level validation and slicing.
- `ByteArray.validateUTF8`: Checks if a byte array is valid UTF-8 [src/Init/Data/String/Basic.lean:89-103]().
- `String.Slice`: A view into a string to avoid unnecessary allocations [src/Init/Data/String/Slice.lean:25-42]().
- `String.Slice.beq`: Efficient comparison of string slices using `memcmp` [src/Init/Data/String/Slice.lean:62-68]().

Sources: [src/Init/Data/String/Basic.lean:89-103](), [src/Init/Data/String/Slice.lean:46-68]()

## Numerical Types

- `Nat`: Arbitrary-precision natural numbers.
- `Int`: Integers, including support for powers [src/Init/Data/Int/Pow.lean:22-28]().
- `Rat`: Rational numbers, defined as a numerator and a denominator with a proof of being in reduced form [src/Init/Data/Rat/Lemmas.lean:26-30]().

Sources: [src/Init/Data/Int/Pow.lean:17-36](), [src/Init/Data/Rat/Lemmas.lean:23-36]()

---

# Page: Iterators and Data Pipelines

# Iterators and Data Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Control/Id.lean](src/Init/Control/Id.lean)
- [src/Init/Data/Array/Subarray.lean](src/Init/Data/Array/Subarray.lean)
- [src/Init/Data/Iterators/Basic.lean](src/Init/Data/Iterators/Basic.lean)
- [src/Init/Data/Iterators/Combinators/Monadic/FilterMap.lean](src/Init/Data/Iterators/Combinators/Monadic/FilterMap.lean)
- [src/Init/Data/Iterators/Consumers/Collect.lean](src/Init/Data/Iterators/Consumers/Collect.lean)
- [src/Init/Data/Iterators/Consumers/Loop.lean](src/Init/Data/Iterators/Consumers/Loop.lean)
- [src/Init/Data/Iterators/Consumers/Monadic/Loop.lean](src/Init/Data/Iterators/Consumers/Monadic/Loop.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/Attach.lean](src/Init/Data/Iterators/Lemmas/Combinators/Attach.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/FilterMap.lean](src/Init/Data/Iterators/Lemmas/Combinators/FilterMap.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/FlatMap.lean](src/Init/Data/Iterators/Lemmas/Combinators/FlatMap.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/Monadic/Attach.lean](src/Init/Data/Iterators/Lemmas/Combinators/Monadic/Attach.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/Monadic/FilterMap.lean](src/Init/Data/Iterators/Lemmas/Combinators/Monadic/FilterMap.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/Monadic/ULift.lean](src/Init/Data/Iterators/Lemmas/Combinators/Monadic/ULift.lean)
- [src/Init/Data/Iterators/Lemmas/Combinators/ULift.lean](src/Init/Data/Iterators/Lemmas/Combinators/ULift.lean)
- [src/Init/Data/Iterators/Lemmas/Consumers/Collect.lean](src/Init/Data/Iterators/Lemmas/Consumers/Collect.lean)
- [src/Init/Data/Iterators/Lemmas/Consumers/Loop.lean](src/Init/Data/Iterators/Lemmas/Consumers/Loop.lean)
- [src/Init/Data/Iterators/Lemmas/Consumers/Monadic/Collect.lean](src/Init/Data/Iterators/Lemmas/Consumers/Monadic/Collect.lean)
- [src/Init/Data/Iterators/Lemmas/Consumers/Monadic/Loop.lean](src/Init/Data/Iterators/Lemmas/Consumers/Monadic/Loop.lean)
- [src/Init/Data/Iterators/PostconditionMonad.lean](src/Init/Data/Iterators/PostconditionMonad.lean)
- [src/Init/Data/Iterators/ToIterator.lean](src/Init/Data/Iterators/ToIterator.lean)
- [src/Init/Data/Range/Polymorphic/Internal/SignedBitVec.lean](src/Init/Data/Range/Polymorphic/Internal/SignedBitVec.lean)
- [src/Init/Data/Range/Polymorphic/Iterators.lean](src/Init/Data/Range/Polymorphic/Iterators.lean)
- [src/Init/Data/Range/Polymorphic/SInt.lean](src/Init/Data/Range/Polymorphic/SInt.lean)
- [src/Init/Data/Slice/Array/Iterator.lean](src/Init/Data/Slice/Array/Iterator.lean)
- [src/Init/Data/Slice/Array/Lemmas.lean](src/Init/Data/Slice/Array/Lemmas.lean)
- [src/Init/Data/Slice/InternalLemmas.lean](src/Init/Data/Slice/InternalLemmas.lean)
- [src/Init/Data/Slice/Lemmas.lean](src/Init/Data/Slice/Lemmas.lean)
- [src/Init/Data/Slice/List/Iterator.lean](src/Init/Data/Slice/List/Iterator.lean)
- [src/Init/Data/Slice/List/Lemmas.lean](src/Init/Data/Slice/List/Lemmas.lean)
- [src/Init/Data/Slice/Operations.lean](src/Init/Data/Slice/Operations.lean)
- [src/Std/Data/DHashMap/Basic.lean](src/Std/Data/DHashMap/Basic.lean)
- [src/Std/Data/DHashMap/Internal/RawLemmas.lean](src/Std/Data/DHashMap/Internal/RawLemmas.lean)
- [src/Std/Data/DHashMap/Internal/WF.lean](src/Std/Data/DHashMap/Internal/WF.lean)
- [src/Std/Data/DHashMap/Lemmas.lean](src/Std/Data/DHashMap/Lemmas.lean)
- [src/Std/Data/DHashMap/Raw.lean](src/Std/Data/DHashMap/Raw.lean)
- [src/Std/Data/DHashMap/RawLemmas.lean](src/Std/Data/DHashMap/RawLemmas.lean)
- [src/Std/Data/DTreeMap.lean](src/Std/Data/DTreeMap.lean)
- [src/Std/Data/DTreeMap/Basic.lean](src/Std/Data/DTreeMap/Basic.lean)
- [src/Std/Data/DTreeMap/DecidableEquiv.lean](src/Std/Data/DTreeMap/DecidableEquiv.lean)
- [src/Std/Data/DTreeMap/Internal/Lemmas.lean](src/Std/Data/DTreeMap/Internal/Lemmas.lean)
- [src/Std/Data/DTreeMap/Internal/Model.lean](src/Std/Data/DTreeMap/Internal/Model.lean)
- [src/Std/Data/DTreeMap/Internal/Operations.lean](src/Std/Data/DTreeMap/Internal/Operations.lean)
- [src/Std/Data/DTreeMap/Internal/Queries.lean](src/Std/Data/DTreeMap/Internal/Queries.lean)
- [src/Std/Data/DTreeMap/Internal/WF/Defs.lean](src/Std/Data/DTreeMap/Internal/WF/Defs.lean)
- [src/Std/Data/DTreeMap/Internal/WF/Lemmas.lean](src/Std/Data/DTreeMap/Internal/WF/Lemmas.lean)
- [src/Std/Data/DTreeMap/Internal/Zipper.lean](src/Std/Data/DTreeMap/Internal/Zipper.lean)
- [src/Std/Data/DTreeMap/Lemmas.lean](src/Std/Data/DTreeMap/Lemmas.lean)
- [src/Std/Data/DTreeMap/Raw.lean](src/Std/Data/DTreeMap/Raw.lean)
- [src/Std/Data/DTreeMap/Raw/Basic.lean](src/Std/Data/DTreeMap/Raw/Basic.lean)
- [src/Std/Data/DTreeMap/Raw/Lemmas.lean](src/Std/Data/DTreeMap/Raw/Lemmas.lean)
- [src/Std/Data/ExtDHashMap/Lemmas.lean](src/Std/Data/ExtDHashMap/Lemmas.lean)
- [src/Std/Data/ExtHashMap/Lemmas.lean](src/Std/Data/ExtHashMap/Lemmas.lean)
- [src/Std/Data/ExtHashSet/Lemmas.lean](src/Std/Data/ExtHashSet/Lemmas.lean)
- [src/Std/Data/HashMap/Basic.lean](src/Std/Data/HashMap/Basic.lean)
- [src/Std/Data/HashMap/Lemmas.lean](src/Std/Data/HashMap/Lemmas.lean)
- [src/Std/Data/HashMap/Raw.lean](src/Std/Data/HashMap/Raw.lean)
- [src/Std/Data/HashMap/RawLemmas.lean](src/Std/Data/HashMap/RawLemmas.lean)
- [src/Std/Data/HashSet/Basic.lean](src/Std/Data/HashSet/Basic.lean)
- [src/Std/Data/HashSet/Lemmas.lean](src/Std/Data/HashSet/Lemmas.lean)
- [src/Std/Data/HashSet/Raw.lean](src/Std/Data/HashSet/Raw.lean)
- [src/Std/Data/HashSet/RawLemmas.lean](src/Std/Data/HashSet/RawLemmas.lean)
- [src/Std/Data/Internal/List/Associative.lean](src/Std/Data/Internal/List/Associative.lean)
- [src/Std/Data/Iterators/Lemmas/Producers/Range.lean](src/Std/Data/Iterators/Lemmas/Producers/Range.lean)
- [src/Std/Data/Iterators/Lemmas/Producers/Slice.lean](src/Std/Data/Iterators/Lemmas/Producers/Slice.lean)
- [src/Std/Data/Iterators/Producers/Slice.lean](src/Std/Data/Iterators/Producers/Slice.lean)
- [src/Std/Data/TreeMap.lean](src/Std/Data/TreeMap.lean)
- [src/Std/Data/TreeMap/Basic.lean](src/Std/Data/TreeMap/Basic.lean)
- [src/Std/Data/TreeMap/DecidableEquiv.lean](src/Std/Data/TreeMap/DecidableEquiv.lean)
- [src/Std/Data/TreeMap/Lemmas.lean](src/Std/Data/TreeMap/Lemmas.lean)
- [src/Std/Data/TreeMap/Raw.lean](src/Std/Data/TreeMap/Raw.lean)
- [src/Std/Data/TreeMap/Raw/Basic.lean](src/Std/Data/TreeMap/Raw/Basic.lean)
- [src/Std/Data/TreeMap/Raw/Lemmas.lean](src/Std/Data/TreeMap/Raw/Lemmas.lean)
- [src/Std/Data/TreeSet.lean](src/Std/Data/TreeSet.lean)
- [src/Std/Data/TreeSet/Basic.lean](src/Std/Data/TreeSet/Basic.lean)
- [src/Std/Data/TreeSet/Lemmas.lean](src/Std/Data/TreeSet/Lemmas.lean)
- [src/Std/Data/TreeSet/Raw.lean](src/Std/Data/TreeSet/Raw.lean)
- [src/Std/Data/TreeSet/Raw/Basic.lean](src/Std/Data/TreeSet/Raw/Basic.lean)
- [src/Std/Data/TreeSet/Raw/Lemmas.lean](src/Std/Data/TreeSet/Raw/Lemmas.lean)

</details>



The `Init.Data.Iterators` abstraction provides a framework for composable, verified, and efficient iteration over collections. Unlike traditional imperative iterators, Lean 4 iterators are designed to be fused into data pipelines, allowing for high-level functional transformations (like `map` and `filter`) that compile into efficient loops without intermediate collection allocation.

## 1. Core Abstraction: `Iterator`

The fundamental unit of the pipeline is the `Iterator` structure. It encapsulates the state and the step-function required to traverse a collection.

### Implementation and Structure
An iterator is defined by its state type `ρ` and a `next` function that produces the next element or signals the end of the sequence.

| Component | Role |
| :--- | :--- |
| **State (`ρ`)** | The internal state maintained between iterations. |
| **Element (`α`)** | The type of data yielded by the iterator. |
| **Next Function** | A function `ρ → Option (α × ρ)` that returns `none` to terminate or `some (item, nextState)`. |

### Data Flow Diagram
The following diagram illustrates the lifecycle of an iterator from creation to consumption.

**Iterator Lifecycle and Data Flow**
```mermaid
graph TD
    subgraph "Creation Space"
        [Collection] -- "Iterator.ofList / Iterator.ofArray" --> [IteratorState]
    end

    subgraph "Pipeline Space (Combinators)"
        [IteratorState] -- "filter / map" --> [TransformedState]
        [TransformedState] -- "filterMap" --> [RefinedState]
    end

    subgraph "Consumption Space"
        [RefinedState] -- "Iterator.loop" --> [FinalResult]
        [RefinedState] -- "Iterator.collect" --> [NewList/Array]
    end
```
*Sources: [src/Init/Data/Iterators/Basic.lean:1-50](), [src/Init/Data/Iterators/Consumers/Loop.lean:1-30]()*

---

## 2. Combinators and Pipelines

Combinators are functions that transform one iterator into another. Because these transformations are lazy, they do not process elements until a consumer (like `loop` or `collect`) is invoked.

### Key Combinators
*   **`filterMap`**: A powerful primitive that both transforms and filters elements. It is often the base for other combinators.
*   **Monadic Variants**: Versions of combinators (e.g., `filterMapM`) that allow effects to be interleaved with iteration, commonly used in `IO` or `State` contexts.

### Mapping Code Entities to Pipeline Concepts
The following diagram bridges the natural language concept of a "Data Pipeline" to the specific code entities in the `Init` and `Std` namespaces.

**Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "Pipeline Stage"
        P1["Filter/Transform"]
        P2["Monadic Effect"]
        P3["Termination"]
    end

    subgraph "Code Entity (API)"
        E1["Iterator.filterMap"]
        E2["Iterator.filterMapM"]
        E3["Iterator.loop / Iterator.loopM"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3

    E1 -- "Defined in" --> F1["Init.Data.Iterators.Combinators.FilterMap"]
    E2 -- "Defined in" --> F2["Init.Data.Iterators.Combinators.Monadic.FilterMap"]
    E3 -- "Defined in" --> F3["Init.Data.Iterators.Consumers.Loop"]
```
*Sources: [src/Init/Data/Iterators/Combinators/FilterMap.lean:1-20](), [src/Init/Data/Iterators/Combinators/Monadic/FilterMap.lean:1-20](), [src/Init/Data/Iterators/Consumers/Loop.lean:1-40]()*

---

## 3. Consumers: Driving the Pipeline

Consumers are the terminal operations that execute the iterator's `next` function repeatedly until termination.

### Terminal Operations
*   **`loop`**: The most basic consumer. It takes a state and a function to apply to each element, essentially acting as a `forEach`.
*   **`collect`**: Consumes the iterator and accumulates the results into a collection (e.g., `List` or `Array`).
*   **Monadic Loops**: `loopM` allows for side-effecting consumption.

### Implementation Detail: `loop`
The `loop` function is implemented using structural recursion or tail recursion to ensure that the generated machine code is a tight loop.

| Function | File Path | Purpose |
| :--- | :--- | :--- |
| `loop` | `src/Init/Data/Iterators/Consumers/Loop.lean` | Pure iteration over the pipeline. |
| `loopM` | `src/Init/Data/Iterators/Consumers/Monadic/Loop.lean` | Effectful iteration (e.g., within `IO`). |
| `collect` | `src/Init/Data/Iterators/Lemmas/Consumers/Collect.lean` | Converting iterator back to data structures. |

*Sources: [src/Init/Data/Iterators/Consumers/Loop.lean:5-25](), [src/Init/Data/Iterators/Consumers/Monadic/Loop.lean:5-25]()*

---

## 4. Verification and Lemmas

A critical feature of the Lean 4 iterator abstraction is the ability to verify properties of the data pipeline. The library provides lemmas to prove that transformations preserve collection properties.

### Key Verification Lemmas
*   **FilterMap Preservation**: Lemmas in `Init.Data.Iterators.Lemmas.Combinators.FilterMap` prove that the output of a `filterMap` pipeline corresponds to the mathematical definition of `filterMap` on lists.
*   **Consumer Correctness**: Lemmas in `Init.Data.Iterators.Lemmas.Consumers.Loop` verify that the order of side effects in a loop matches the order of elements in the source collection.

### Verification Mapping
The following diagram shows how verification lemmas bridge the gap between high-level iterator operations and the underlying data structure properties.

**Verification Entity Mapping**
```mermaid
graph TD
    subgraph "Logical Property"
        L1["Equivalence to List.filterMap"]
        L2["Loop Order Preservation"]
        L3["Termination Proofs"]
    end

    subgraph "Lemma Entity"
        V1["filterMap_eq_list_filterMap"]
        V2["loop_induction_principle"]
        V3["next_wf (Well-foundedness)"]
    end

    L1 --- V1
    L2 --- V2
    L3 --- V3

    V1 -- "Location" --> FL1["Init.Data.Iterators.Lemmas.Combinators.FilterMap"]
    V2 -- "Location" --> FL2["Init.Data.Iterators.Lemmas.Consumers.Loop"]
```
*Sources: [src/Init/Data/Iterators/Lemmas/Combinators/FilterMap.lean:1-50](), [src/Init/Data/Iterators/Lemmas/Consumers/Loop.lean:1-60]()*

---

## 5. Specialized Iterators

The library includes specialized iterators for performance-critical operations, particularly for `Array` and `Slice`.

*   **Array Subarray**: Optimized iteration over contiguous segments of an array [src/Init/Data/Array/Subarray.lean:1-100]().
*   **Array Slices**: Provides iterators that operate on raw memory slices, bypassing some bounds checks where safety is proven [src/Init/Data/Slice/Array/Iterator.lean:1-50]().

*Sources: [src/Init/Data/Array/Subarray.lean:1-50](), [src/Init/Data/Slice/Array/Iterator.lean:1-40]()*

---

# Page: Async, Sync, and Networking

# Async, Sync, and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dev/ffi.md](doc/dev/ffi.md)
- [src/Init/System/IO.lean](src/Init/System/IO.lean)
- [src/Init/System/Platform.lean](src/Init/System/Platform.lean)
- [src/Init/Util.lean](src/Init/Util.lean)
- [src/Lean/Compiler/ModPkgExt.lean](src/Lean/Compiler/ModPkgExt.lean)
- [src/Lean/Shell.lean](src/Lean/Shell.lean)
- [src/Std/Data/ByteSlice.lean](src/Std/Data/ByteSlice.lean)
- [src/Std/Internal/UV.lean](src/Std/Internal/UV.lean)
- [src/Std/Internal/UV/System.lean](src/Std/Internal/UV/System.lean)
- [src/Std/Internal/UV/TCP.lean](src/Std/Internal/UV/TCP.lean)
- [src/Std/Internal/UV/UDP.lean](src/Std/Internal/UV/UDP.lean)
- [src/Std/Net.lean](src/Std/Net.lean)
- [src/Std/Net/Addr.lean](src/Std/Net/Addr.lean)
- [src/Std/Sync/Basic.lean](src/Std/Sync/Basic.lean)
- [src/Std/Sync/Mutex.lean](src/Std/Sync/Mutex.lean)
- [src/Std/Sync/RecursiveMutex.lean](src/Std/Sync/RecursiveMutex.lean)
- [src/Std/Sync/SharedMutex.lean](src/Std/Sync/SharedMutex.lean)
- [src/include/lean/lean.h](src/include/lean/lean.h)
- [src/library/elab_environment.cpp](src/library/elab_environment.cpp)
- [src/library/ir_interpreter.cpp](src/library/ir_interpreter.cpp)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/debug.cpp](src/runtime/debug.cpp)
- [src/runtime/io.cpp](src/runtime/io.cpp)
- [src/runtime/io.h](src/runtime/io.h)
- [src/runtime/libuv.cpp](src/runtime/libuv.cpp)
- [src/runtime/libuv.h](src/runtime/libuv.h)
- [src/runtime/mutex.cpp](src/runtime/mutex.cpp)
- [src/runtime/object.cpp](src/runtime/object.cpp)
- [src/runtime/object.h](src/runtime/object.h)
- [src/runtime/process.cpp](src/runtime/process.cpp)
- [src/runtime/thread.cpp](src/runtime/thread.cpp)
- [src/runtime/thread.h](src/runtime/thread.h)
- [src/runtime/uv/dns.cpp](src/runtime/uv/dns.cpp)
- [src/runtime/uv/event_loop.cpp](src/runtime/uv/event_loop.cpp)
- [src/runtime/uv/event_loop.h](src/runtime/uv/event_loop.h)
- [src/runtime/uv/net_addr.cpp](src/runtime/uv/net_addr.cpp)
- [src/runtime/uv/net_addr.h](src/runtime/uv/net_addr.h)
- [src/runtime/uv/system.cpp](src/runtime/uv/system.cpp)
- [src/runtime/uv/tcp.cpp](src/runtime/uv/tcp.cpp)
- [src/runtime/uv/tcp.h](src/runtime/uv/tcp.h)
- [src/runtime/uv/timer.h](src/runtime/uv/timer.h)
- [src/runtime/uv/udp.cpp](src/runtime/uv/udp.cpp)
- [src/runtime/uv/udp.h](src/runtime/uv/udp.h)
- [src/util/options.cpp](src/util/options.cpp)
- [src/util/options.h](src/util/options.h)
- [src/util/shell.cpp](src/util/shell.cpp)
- [stage0/src/runtime/process.cpp](stage0/src/runtime/process.cpp)

</details>



Lean 4 provides a robust infrastructure for concurrent and networked programming, bridging high-level monadic abstractions in the `Std` library with a high-performance C++ runtime built on `libuv`. This system encompasses asynchronous task management, thread-safe synchronization primitives, and a non-blocking networking stack.

## Asynchronous Monadic Types and Tasks

Lean's concurrency model is centered around the `Task` type, which represents a value that is being computed asynchronously. These are managed by the runtime's thread pool and can be coordinated using monadic structures.

### Task Primitives
The core `Task` type is a runtime-managed object. In the C++ runtime, it is identified by the tag `LeanTask` [src/include/lean/lean.h:101-101](). Tasks can be created to perform computations in the background, and the runtime handles the scheduling across available worker threads.

### Std.Async Monad
The `Std.Async` framework (often utilized within `IO` or `BaseIO`) allows for structured concurrency. 
* **`BaseIO`**: A version of the `IO` monad that cannot throw exceptions [src/Init/System/IO.lean:39-39]().
* **`EIO ε`**: An `IO` monad that can throw exceptions of type `ε` [src/Init/System/IO.lean:62-62]().
* **`IO`**: An alias for `EIO IO.Error` [src/Init/System/IO.lean:140-140]().

The runtime provides `lean_io_get_tid` to retrieve the current thread ID [src/runtime/process.cpp:87-89](), which is essential for debugging and managing thread-local state in asynchronous contexts.

### Data Flow: Task Execution
1.  **Creation**: A Lean function calls a task-creation primitive.
2.  **Scheduling**: The runtime places the task in a priority queue. `LEAN_MAX_PRIO` defines the upper bound for task priorities [src/runtime/object.cpp:71-71]().
3.  **Execution**: A worker thread picks up the task and executes the associated `LeanClosure` [src/include/lean/lean.h:94-94]().

**Sources:** [src/include/lean/lean.h:92-105](), [src/Init/System/IO.lean:39-140](), [src/runtime/object.cpp:70-73](), [src/runtime/process.cpp:87-89]().

---

## Std.Sync Concurrency Primitives

Lean provides standard synchronization primitives in the `Std.Sync` namespace to manage shared state across threads safely. These primitives wrap underlying C++ implementations.

### Mutexes
Lean supports several types of mutexes for mutual exclusion:
*   **`Mutex`**: A standard non-recursive mutex.
*   **`RecursiveMutex`**: Allows the same thread to acquire the lock multiple times.
*   **`SharedMutex`**: Implements a reader-writer lock pattern.

The C++ implementation of these primitives is found in `src/runtime/mutex.cpp` [src/runtime/CMakeLists.txt:26-26]().

### Channels and Semaphores
*   **Channels**: Used for message passing between tasks.
*   **Semaphores**: Used for signaling and limiting access to resources.

### Code-to-System Mapping: Sync Primitives
| Lean Entity | C++ Implementation | Purpose |
| :--- | :--- | :--- |
| `Std.Sync.Mutex` | `lean::mutex` | Mutual exclusion for shared data |
| `Std.Sync.Channel` | Runtime Queue | Thread-safe communication |
| `Task.Priority` | `LEAN_MAX_PRIO` | Scheduling weight [src/runtime/object.cpp:71-71]() |

**Sources:** [src/runtime/mutex.cpp:1-20](), [src/runtime/CMakeLists.txt:26-26](), [src/runtime/object.cpp:71-71]().

---

## Networking and Std.Http

The networking stack is built on `libuv`, providing a cross-platform, asynchronous I/O loop. This supports TCP, UDP, and DNS operations.

### libuv Integration
The runtime includes a dedicated `libuv` binding layer. Key components include:
*   **Event Loop**: Managed in `src/runtime/uv/event_loop.cpp` [src/runtime/CMakeLists.txt:29-29]().
*   **TCP/UDP**: Implemented in `src/runtime/uv/tcp.cpp` and `src/runtime/uv/udp.cpp` [src/runtime/CMakeLists.txt:31-32]().
*   **DNS**: Handled by `src/runtime/uv/dns.cpp` [src/runtime/CMakeLists.txt:33-33]().

### Networking Architecture

The following diagram illustrates the relationship between Lean code and the underlying `libuv` implementation.

**Lean Networking Architecture**
```mermaid
graph TD
    subgraph "Lean Space (Std.Net / Std.Http)"
        HTTP["Std.Http.Server"]
        TCP_L["Std.Internal.UV.TCP"]
        UDP_L["Std.Internal.UV.UDP"]
    end

    subgraph "Runtime Space (C++)"
        TCP_C["lean::uv::tcp (uv/tcp.cpp)"]
        UDP_C["lean::uv::udp (uv/udp.cpp)"]
        LOOP["lean::uv::event_loop (uv/event_loop.cpp)"]
    end

    subgraph "System Layer"
        UV["libuv (External)"]
    end

    HTTP --> TCP_L
    TCP_L --> TCP_C
    UDP_L --> UDP_C
    TCP_C --> LOOP
    UDP_C --> LOOP
    LOOP --> UV
```
**Sources:** [src/runtime/CMakeLists.txt:27-35](), [src/runtime/io.cpp:44-47]().

### Std.Http Server
The `Std.Http` library provides an HTTP/1.1 server. It leverages the non-blocking nature of the `libuv` TCP implementation to handle multiple concurrent connections within the Lean runtime's task system.

### Networking Code Entity Mapping
| Lean Module | C++ File | Code Symbol |
| :--- | :--- | :--- |
| `Std.Internal.UV.TCP` | `src/runtime/uv/tcp.cpp` | `lean_uv_tcp_connect` |
| `Std.Internal.UV.UDP` | `src/runtime/uv/udp.cpp` | `lean_uv_udp_send` |
| `Std.Net.Addr` | `src/runtime/uv/net_addr.cpp` | `lean_uv_parse_addr` |
| `IO` (System) | `src/runtime/io.cpp` | `lean_io_mark_end_initialization` [src/runtime/io.cpp:79-81]() |

**Sources:** [src/runtime/CMakeLists.txt:27-35](), [src/runtime/io.cpp:79-81]().

---

## Runtime Integration and IO

The `IO` monad is the primary interface for all side-effecting operations, including networking and concurrency.

### RealWorld Token
The `IO` monad uses a `RealWorld` token to ensure that operations are not reordered by the compiler. This is defined as an opaque type [src/Init/System/IO.lean:31-31]().

### Standard Streams
The runtime maintains global handles for standard I/O, which can be redirected within the Lean environment:
*   `lean_get_stdin` / `lean_get_stdout` / `lean_get_stderr` [src/runtime/io.cpp:120-132]().
*   `lean_get_set_stdin` / `lean_get_set_stdout` / `lean_get_set_stderr` [src/runtime/io.cpp:135-156]().

### Panic and Error Handling
The runtime provides robust panic mechanisms for asynchronous failures:
*   `lean_internal_panic`: Prints to `g_saved_stderr` and aborts [src/runtime/object.cpp:92-96]().
*   `lean_io_result_show_error`: Formats and prints `IO.Error` objects to `std::cerr` [src/runtime/io.cpp:62-68]().

**Sources:** [src/Init/System/IO.lean:31-31](), [src/runtime/io.cpp:62-156](), [src/runtime/object.cpp:92-96]().

---

# Page: Do-Notation Verification Framework

# Do-Notation Verification Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Control/Lawful/MonadAttach/Instances.lean](src/Init/Control/Lawful/MonadAttach/Instances.lean)
- [src/Lean/Elab/BuiltinDo.lean](src/Lean/Elab/BuiltinDo.lean)
- [src/Lean/Elab/BuiltinDo/Basic.lean](src/Lean/Elab/BuiltinDo/Basic.lean)
- [src/Lean/Elab/BuiltinDo/For.lean](src/Lean/Elab/BuiltinDo/For.lean)
- [src/Lean/Elab/BuiltinDo/Forward.lean](src/Lean/Elab/BuiltinDo/Forward.lean)
- [src/Lean/Elab/BuiltinDo/If.lean](src/Lean/Elab/BuiltinDo/If.lean)
- [src/Lean/Elab/BuiltinDo/Jump.lean](src/Lean/Elab/BuiltinDo/Jump.lean)
- [src/Lean/Elab/BuiltinDo/Let.lean](src/Lean/Elab/BuiltinDo/Let.lean)
- [src/Lean/Elab/BuiltinDo/Match.lean](src/Lean/Elab/BuiltinDo/Match.lean)
- [src/Lean/Elab/BuiltinDo/MatchExpr.lean](src/Lean/Elab/BuiltinDo/MatchExpr.lean)
- [src/Lean/Elab/BuiltinDo/Misc.lean](src/Lean/Elab/BuiltinDo/Misc.lean)
- [src/Lean/Elab/BuiltinDo/Repeat.lean](src/Lean/Elab/BuiltinDo/Repeat.lean)
- [src/Lean/Elab/BuiltinDo/TryCatch.lean](src/Lean/Elab/BuiltinDo/TryCatch.lean)
- [src/Lean/Elab/Do/Basic.lean](src/Lean/Elab/Do/Basic.lean)
- [src/Lean/Elab/Do/Control.lean](src/Lean/Elab/Do/Control.lean)
- [src/Lean/Elab/Do/ForwardSyntax.lean](src/Lean/Elab/Do/ForwardSyntax.lean)
- [src/Lean/Elab/Do/InferControlInfo.lean](src/Lean/Elab/Do/InferControlInfo.lean)
- [src/Lean/Elab/Do/Legacy.lean](src/Lean/Elab/Do/Legacy.lean)
- [src/Lean/Elab/Do/Switch.lean](src/Lean/Elab/Do/Switch.lean)
- [src/Lean/Elab/Idbg.lean](src/Lean/Elab/Idbg.lean)
- [src/Lean/Elab/Tactic/Do/Attr.lean](src/Lean/Elab/Tactic/Do/Attr.lean)
- [src/Lean/Elab/Tactic/Do/Internal.lean](src/Lean/Elab/Tactic/Do/Internal.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Context.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Context.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Driver.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Driver.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Entails.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Entails.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Frontend.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Frontend.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Reduce.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Reduce.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/RuleCache.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/RuleCache.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/RuleConstruction.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/RuleConstruction.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Solve.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Solve.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/SpecDB.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/SpecDB.lean)
- [src/Lean/Elab/Tactic/Do/Internal/VCGen/Util.lean](src/Lean/Elab/Tactic/Do/Internal/VCGen/Util.lean)
- [src/Lean/Elab/Tactic/Do/ProofMode/Exfalso.lean](src/Lean/Elab/Tactic/Do/ProofMode/Exfalso.lean)
- [src/Lean/Elab/Tactic/Do/Spec.lean](src/Lean/Elab/Tactic/Do/Spec.lean)
- [src/Lean/Elab/Tactic/Do/Syntax.lean](src/Lean/Elab/Tactic/Do/Syntax.lean)
- [src/Lean/Elab/Tactic/Do/VCGen.lean](src/Lean/Elab/Tactic/Do/VCGen.lean)
- [src/Lean/Elab/Tactic/Do/VCGen/Basic.lean](src/Lean/Elab/Tactic/Do/VCGen/Basic.lean)
- [src/Lean/Parser/Do.lean](src/Lean/Parser/Do.lean)
- [src/Std/Do/PostCond.lean](src/Std/Do/PostCond.lean)
- [src/Std/Do/PredTrans.lean](src/Std/Do/PredTrans.lean)
- [src/Std/Do/SPred.lean](src/Std/Do/SPred.lean)
- [src/Std/Do/SPred/DerivedLaws.lean](src/Std/Do/SPred/DerivedLaws.lean)
- [src/Std/Do/SPred/Laws.lean](src/Std/Do/SPred/Laws.lean)
- [src/Std/Do/SPred/Notation.lean](src/Std/Do/SPred/Notation.lean)
- [src/Std/Do/SPred/Notation/Basic.lean](src/Std/Do/SPred/Notation/Basic.lean)
- [src/Std/Do/SPred/SPred.lean](src/Std/Do/SPred/SPred.lean)
- [src/Std/Do/SPred/SVal.lean](src/Std/Do/SPred/SVal.lean)
- [src/Std/Do/Triple.lean](src/Std/Do/Triple.lean)
- [src/Std/Do/Triple/Basic.lean](src/Std/Do/Triple/Basic.lean)
- [src/Std/Do/Triple/SpecLemmas.lean](src/Std/Do/Triple/SpecLemmas.lean)
- [src/Std/Do/WP.lean](src/Std/Do/WP.lean)
- [src/Std/Do/WP/Basic.lean](src/Std/Do/WP/Basic.lean)
- [src/Std/Do/WP/Monad.lean](src/Std/Do/WP/Monad.lean)
- [src/Std/Do/WP/SimpLemmas.lean](src/Std/Do/WP/SimpLemmas.lean)
- [src/Std/Do/WP/Sound.lean](src/Std/Do/WP/Sound.lean)
- [src/Std/Internal.lean](src/Std/Internal.lean)
- [src/Std/Internal/Do.lean](src/Std/Internal/Do.lean)
- [src/Std/Internal/Do/Assertion.lean](src/Std/Internal/Do/Assertion.lean)
- [src/Std/Internal/Do/Order/Basic.lean](src/Std/Internal/Do/Order/Basic.lean)
- [src/Std/Internal/Do/Order/Instances.lean](src/Std/Internal/Do/Order/Instances.lean)
- [src/Std/Internal/Do/Order/Lemmas.lean](src/Std/Internal/Do/Order/Lemmas.lean)
- [src/Std/Internal/Do/PredTrans.lean](src/Std/Internal/Do/PredTrans.lean)
- [src/Std/Internal/Do/Triple.lean](src/Std/Internal/Do/Triple.lean)
- [src/Std/Internal/Do/Triple/Basic.lean](src/Std/Internal/Do/Triple/Basic.lean)
- [src/Std/Internal/Do/Triple/Gadget.lean](src/Std/Internal/Do/Triple/Gadget.lean)
- [src/Std/Internal/Do/Triple/SpecLemmas.lean](src/Std/Internal/Do/Triple/SpecLemmas.lean)
- [src/Std/Internal/Do/WP/Basic.lean](src/Std/Internal/Do/WP/Basic.lean)
- [src/Std/Internal/Do/WP/Lemmas.lean](src/Std/Internal/Do/WP/Lemmas.lean)
- [src/Std/Tactic/Do/Syntax.lean](src/Std/Tactic/Do/Syntax.lean)
- [tests/compile_bench/workspaceSymbolsNewRanges.lean](tests/compile_bench/workspaceSymbolsNewRanges.lean)
- [tests/compile_bench/workspaceSymbolsNewRanges.lean.out.expected](tests/compile_bench/workspaceSymbolsNewRanges.lean.out.expected)
- [tests/elab/doControlInfoAggregate.lean](tests/elab/doControlInfoAggregate.lean)
- [tests/elab/doDepIfAnon.lean](tests/elab/doDepIfAnon.lean)
- [tests/elab/doForMutUniv.lean](tests/elab/doForMutUniv.lean)
- [tests/elab/doMatchDependent.lean](tests/elab/doMatchDependent.lean)
- [tests/elab/doNotationIndexedMonad.lean](tests/elab/doNotationIndexedMonad.lean)
- [tests/elab/doNotationPluggableOps.lean](tests/elab/doNotationPluggableOps.lean)
- [tests/elab/idbg_basic.lean](tests/elab/idbg_basic.lean)
- [tests/elab/issue11183.lean](tests/elab/issue11183.lean)
- [tests/elab/nestedActionDoElem.lean](tests/elab/nestedActionDoElem.lean)
- [tests/elab/nestedActionInMacrosIssue.lean](tests/elab/nestedActionInMacrosIssue.lean)
- [tests/elab/nestedActionLegacyElab.lean](tests/elab/nestedActionLegacyElab.lean)
- [tests/elab/whileRepeat.lean](tests/elab/whileRepeat.lean)
- [tests/server_interactive/goToMutVarAfterFor.lean](tests/server_interactive/goToMutVarAfterFor.lean)
- [tests/server_interactive/goToMutVarAfterFor.lean.out.expected](tests/server_interactive/goToMutVarAfterFor.lean.out.expected)
- [tests/server_interactive/hoverDoForIn.lean](tests/server_interactive/hoverDoForIn.lean)
- [tests/server_interactive/hoverDoForIn.lean.out.expected](tests/server_interactive/hoverDoForIn.lean.out.expected)

</details>



The **Do-Notation Verification Framework** provides a foundational system for the formal verification of monadic Lean 4 programs written in `do` blocks. It implements a Hoare triple logic, a weakest precondition (WP) calculus, and an automated Verification Condition Generator (VCGen) tailored to the semantics of Lean's imperative-style notation.

## System Architecture

The framework bridges the gap between high-level monadic code and low-level logic via three primary layers:
1.  **Assertion Language (`SPred`)**: A state-predicate logic for expressing pre- and postconditions.
2.  **Program Logic (`Triple` & `WP`)**: Definitions for Hoare triples and the WP transformer.
3.  **Automation (`VCGen`)**: Tactics that consume `do` syntax and emit logical proof obligations.

### Data Flow and Logic Transformation

The following diagram illustrates how a monadic program is transformed into verification conditions.

**Monadic Verification Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserCode["do-notation program"]
        SpecAttr["@[spec] theorems"]
    end

    subgraph "Code Entity Space (Std.Do & Lean.Elab.Tactic.Do)"
        Triple["Std.Do.Triple"]
        WP["Std.Do.WP.wp"]
        VCGen["Lean.Elab.Tactic.Do.VCGen.genVCs"]
        SpecDB["Lean.Elab.Tactic.Do.SpecAttr.SpecTheorems"]
    end

    UserCode -->|Processed by| VCGen
    SpecAttr -->|Stored in| SpecDB
    VCGen -->|Lookups| SpecDB
    VCGen -->|Unfolds to| WP
    WP -->|Relates to| Triple
    VCGen -->|Outputs| VCs["MVarId (Verification Conditions)"]
```
**Sources:** [src/Lean/Elab/Tactic/Do/VCGen.lean:40-51](), [src/Std/Do/Triple/Basic.lean:37-39](), [src/Lean/Elab/Tactic/Do/Attr.lean:106-109]()

---

## The Assertion Language: SPred

`SPred` (State Predicate) is the fundamental language for assertions. Unlike standard `Prop`, `SPred` is indexed by a list of types representing the state layers of the monad stack.

*   **`PostShape`**: An abstraction of the effect stack (e.g., `StateT`, `ExceptT`). It defines the structure of the state and exception barrels [src/Std/Do/PostCond.lean:54-66]().
*   **`Assertion ps`**: A state predicate matching the state types in `ps` [src/Std/Do/PostCond.lean:93-94]().
*   **`PostCond α ps`**: A pair containing a success barrel (assertion on return value `α` and state) and an `ExceptConds` barrel for failures [src/Std/Do/PostCond.lean:107-111]().

**Sources:** [src/Std/Do/PostCond.lean:15-43](), [src/Std/Do/PostCond.lean:75-94]()

---

## Program Logic: Triple and WP

The framework uses a Weakest Precondition calculus to define the correctness of monadic programs.

### Hoare Triples
A Hoare triple `⦃P⦄ x ⦃Q⦄` is defined as `P ⊢ₛ wp⟦x⟧ Q`. This means the precondition `P` must entail the weakest precondition of program `x` given postcondition `Q` [src/Std/Do/Triple/Basic.lean:37-38]().

### Weakest Precondition (WP)
The `WP` class provides the core transformer `wp⟦x⟧`. It is compositional for standard monadic operators:
*   **Pure**: `wp⟦pure a⟧ Q` reduces to checking the postcondition against `a` [src/Std/Do/Triple/Basic.lean:81-82]().
*   **Bind**: `wp⟦x >>= f⟧ R` calculates the WP of `x` with a postcondition that requires the WP of `f` to hold for the result [src/Std/Do/Triple/Basic.lean:84-95]().

**Sources:** [src/Std/Do/Triple/Basic.lean:37-39](), [src/Std/Do/Triple/Basic.lean:84-95]()

---

## VCGen Implementation

The `VCGen` module automates the application of Hoare logic rules to `do` blocks. It is implemented as a `MetaM` tactic that performs a symbolic execution of the code.

### Core Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `genVCs` | Main entry point for generating verification conditions from a goal. | [src/Lean/Elab/Tactic/Do/VCGen.lean:40]() |
| `onWPApp` | Processes an application of `wp⟦e⟧ Q`. Handles `let`, `if`, and `match`. | [src/Lean/Elab/Tactic/Do/VCGen.lean:93]() |
| `findSpec` | Lookups theorems tagged with `@[spec]` in the `SpecTheorems` database. | [src/Lean/Elab/Tactic/Do/Spec.lean:23]() |
| `onSplit` | Handles control flow splitting for `if` and `match` statements. | [src/Lean/Elab/Tactic/Do/VCGen.lean:164]() |

### VCGen Execution Flow

The generator traverses the `Expr` representing the `do` block and applies rules based on the syntax kind.

**VCGen Logic Flow**
```mermaid
graph TD
    Start["VCGen.onWPApp"] --> IsLet{"Is Let?"}
    IsLet -- Yes --> LetElim["Substitute or Intro Let"]
    IsLet -- No --> IsSplit{"Is If/Match?"}
    
    IsSplit -- Yes --> Split["onSplit: Create subgoals for branches"]
    IsSplit -- No --> LookupSpec["findSpec in SpecDB"]
    
    LookupSpec --> Found{"Spec Found?"}
    Found -- Yes --> ApplySpec["Apply @[spec] theorem"]
    Found -- No --> Simp["Simp & Retry or Emit VC"]
    
    LetElim --> Start
    Split --> Start
    ApplySpec --> AssignHoles["Assign MVar holes (invariants)"]
```
**Sources:** [src/Lean/Elab/Tactic/Do/VCGen.lean:93-160](), [src/Lean/Elab/Tactic/Do/Spec.lean:23-54]()

### Specification Database (`@[spec]`)
Users tag lemmas with the `@[spec]` attribute to inform `VCGen` how to handle function calls.
*   **Triple Specs**: Theorems of the form `Triple (func ...) P Q` [src/Lean/Parser/Do.lean:78-82]().
*   **Simp Specs**: Definitions used for internal simplification of match discriminants [src/Lean/Parser/Do.lean:83-85]().

**Sources:** [src/Lean/Elab/Tactic/Do/Attr.lean:87-102](), [src/Std/Tactic/Do/Syntax.lean:77-86]()

---

## Control Flow and Join Points

Lean's `do` elaborator uses **Join Points** (`__do_jp`) to handle shared continuations in `match` or `if` blocks. `VCGen` specifically handles these to avoid exponential blowup in verification conditions.

*   **`jp` configuration**: When `jp := true`, `VCGen` avoids inlining join points and instead treats them as local functions with their own specifications [src/Std/Tactic/Do/Syntax.lean:42-43]().
*   **`ControlInfo`**: Used during elaboration to determine if a block has multiple exits, which triggers join point creation [src/Lean/Elab/Do/InferControlInfo.lean:39-58]().

**Sources:** [src/Lean/Elab/Tactic/Do/VCGen.lean:111-112](), [src/Lean/Elab/Do/InferControlInfo.lean:76-87]()

---

# Page: Compiler Backend

# Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Compiler/ImplementedByAttr.lean](src/Lean/Compiler/ImplementedByAttr.lean)
- [src/Lean/Compiler/LCNF.lean](src/Lean/Compiler/LCNF.lean)
- [src/Lean/Compiler/LCNF/Check.lean](src/Lean/Compiler/LCNF/Check.lean)
- [src/Lean/Compiler/LCNF/Main.lean](src/Lean/Compiler/LCNF/Main.lean)
- [src/Lean/Compiler/LCNF/OtherDecl.lean](src/Lean/Compiler/LCNF/OtherDecl.lean)
- [src/Lean/Compiler/LCNF/PassManager.lean](src/Lean/Compiler/LCNF/PassManager.lean)
- [src/Lean/Compiler/LCNF/SplitSCC.lean](src/Lean/Compiler/LCNF/SplitSCC.lean)
- [src/Lean/Compiler/LCNF/ToDecl.lean](src/Lean/Compiler/LCNF/ToDecl.lean)
- [src/Lean/Compiler/LCNF/ToImpureType.lean](src/Lean/Compiler/LCNF/ToImpureType.lean)
- [src/Lean/Compiler/LCNF/Toposort.lean](src/Lean/Compiler/LCNF/Toposort.lean)
- [src/Lean/Compiler/LCNF/Visibility.lean](src/Lean/Compiler/LCNF/Visibility.lean)
- [src/Lean/Compiler/Old.lean](src/Lean/Compiler/Old.lean)
- [src/Lean/Compiler/Options.lean](src/Lean/Compiler/Options.lean)
- [src/Lean/Elab/BuiltinEvalCommand.lean](src/Lean/Elab/BuiltinEvalCommand.lean)
- [src/Lean/Elab/ComputedFields.lean](src/Lean/Elab/ComputedFields.lean)
- [src/Lean/LoadDynlib.lean](src/Lean/LoadDynlib.lean)
- [src/library/dynlib.cpp](src/library/dynlib.cpp)
- [tests/elab/compiler_disable_borrow_annotations.lean](tests/elab/compiler_disable_borrow_annotations.lean)
- [tests/elab/lcnf_export_borrow_error.lean](tests/elab/lcnf_export_borrow_error.lean)
- [tests/pkg/user_plugin/run_test.sh](tests/pkg/user_plugin/run_test.sh)

</details>



## Purpose and Scope

The Compiler Backend transforms elaborated Lean expressions into native machine code. It converts type-checked `Expr` terms into **LCNF** (Lean Compiler Normal Form), applies a series of optimization passes, and generates C code (or LLVM IR) for the runtime. This page documents the intermediate representation, optimization pipeline, and code generation.

For information about the frontend (parsing, elaboration, type checking), see [Core Language System](#2). For build system and tooling, see [Build System and Tooling](#7).

---

## Compilation Pipeline Overview

```mermaid
graph LR
    Expr["Elaborated Expr<br/>(from elaborator)"]
    ToLCNF["ToLCNF.toLCNF<br/>Expr → Code"]
    ToDecl["toDecl<br/>Code → Decl"]
    BasePhase["Base Phase<br/>simp, cse, specialize<br/>findJoinPoints"]
    SaveBase["saveBase"]
    ToMono["toMono<br/>Polymorphism → Monomorphic"]
    MonoPhase["Mono Phase<br/>simp, lambdaLifting<br/>elimDeadBranches"]
    SaveMono["saveMono"]
    ToIR["IR.toIR<br/>Decl → IR.Decl"]
    Compile["IR.compile<br/>IR.Decl → C"]
    
    Expr --> ToLCNF
    ToLCNF --> ToDecl
    ToDecl --> BasePhase
    BasePhase --> SaveBase
    SaveBase --> ToMono
    ToMono --> MonoPhase
    MonoPhase --> SaveMono
    SaveMono --> ToIR
    ToIR --> Compile
```

**Sources:** [src/Lean/Compiler/LCNF/Main.lean:122-171](), [src/Lean/Compiler/LCNF/ToDecl.lean:125-168](), [src/Lean/Compiler/LCNF/Passes.lean:74-128]()

The compilation pipeline has three major stages:

1. **Conversion to LCNF**: The `toDecl` function ([src/Lean/Compiler/LCNF/ToDecl.lean:125-168]()) converts environment declarations into LCNF `Decl`. It handles eta-expansion, `macro_inline` attributes ([src/Lean/Compiler/LCNF/ToDecl.lean:22-27]()), and matcher inlining ([src/Lean/Compiler/LCNF/ToDecl.lean:44-80]()).
2. **Optimization Passes**: Managed by `PassManager.run` ([src/Lean/Compiler/LCNF/Main.lean:122-171]()), which executes phases defined in the `PassManager` structure ([src/Lean/Compiler/LCNF/PassManager.lean:103-115]()):
   - **Base phase**: `Phase.base` ([src/Lean/Compiler/LCNF/PassManager.lean:18]()) preserves types and polymorphism.
   - **Mono phase**: `Phase.mono` ([src/Lean/Compiler/LCNF/PassManager.lean:19]()) eliminates polymorphism.
   - **Impure phase**: `Phase.impure` ([src/Lean/Compiler/LCNF/PassManager.lean:20]()) handles low-level IR details.
3. **Code Generation**: Final LCNF is lowered to the `IR` (Intermediate Representation) module and then to C code.

---

## LCNF Intermediate Representation

### Core Data Types

LCNF is an A-normal form IR where all non-trivial computations are bound to variables.

| Type | Description | Location |
|------|-------------|----------|
| `Decl` | Top-level declaration containing parameters, type, and value | [src/Lean/Compiler/LCNF/ToDecl.lean:125-168]() |
| `Code` | Sequential instructions (let, fun, jp, cases, return, jmp) | [src/Lean/Compiler/LCNF/Visibility.lean:19-27]() |
| `Phase` | Enum representing `.base`, `.mono`, or `.impure` | [src/Lean/Compiler/LCNF/PassManager.lean:17-20]() |

For details, see [LCNF Intermediate Representation](#6.1).

### Visibility and Phase Distinction

The compiler enforces strict phase distinction and visibility rules. For instance, `meta` declarations must only refer to other `meta` declarations unless relaxed checks are enabled ([src/Lean/Compiler/LCNF/Visibility.lean:62-112]()). The compiler also infers whether a declaration should be public/exported based on its size and attributes ([src/Lean/Compiler/LCNF/Visibility.lean:34-43]()).

**Sources:** [src/Lean/Compiler/LCNF/Visibility.lean:48-60](), [src/Lean/Compiler/Options.lean:26-37]()

---

## Pass Manager and Optimization Passes

The `PassManager` coordinates the execution of various transformations.

```mermaid
graph TB
    PM["PassManager.run"]
    Split["splitScc<br/>(Split Strongly Connected Components)"]
    Check["checkpoint<br/>(Trace & Validation)"]
    Pass["Pass.run<br/>(Transformation)"]
    
    PM --> Split
    Split --> Pass
    Pass --> Check
    Check --> PM
```

**Sources:** [src/Lean/Compiler/LCNF/Main.lean:122-171](), [src/Lean/Compiler/LCNF/SplitSCC.lean:34-43]()

### Key Optimization Categories

1. **Simplification (simp)**: Fixed-point iteration of beta reduction, inlining, and projection reduction.
2. **Specialization**: Creating specialized versions of functions for specific type class instances or higher-order arguments.
3. **Join Point Detection**: Converting local functions to join points (`jp`) for efficient tail-call optimization.
4. **SCC Splitting**: Breaking down mutual recursion groups into smaller components to improve optimization locality ([src/Lean/Compiler/LCNF/SplitSCC.lean:34-43]()).

For details, see [Optimization Passes](#6.2).

---

## Code Generation and Monomorphization

### Monomorphization (toMono)

During the transition from `Phase.base` to `Phase.mono`, the compiler performs monomorphization. This involves:
- Erasing type parameters and universe levels.
- Specializing polymorphic calls.
- Mapping high-level types like `Decidable` to low-level representations like `Bool`.

### Lowering to C

The final stage lowers LCNF to the `IR` module. This process includes:
- **Lambda Lifting**: Moving nested functions to the top level.
- **Boxing/Unboxing**: Handling the representation of primitive types vs. heap-allocated objects.
- **C Code Generation**: Emitting C code that links against the Lean runtime.

For details, see [Code Generation](#6.3).

---

## Compiler Options and Debugging

The compiler provides several options for debugging and controlling the backend behavior:

| Option | Description | File |
|--------|-------------|------|
| `compiler.check` | Type check LCNF after each pass | [src/Lean/Compiler/Options.lean:15-18]() |
| `compiler.checkMeta` | Verify `meta` phase distinction | [src/Lean/Compiler/Options.lean:26-31]() |
| `compiler.postponeCompile` | Toggle separate compilation for `leanir` | [src/Lean/Compiler/Options.lean:44-47]() |
| `trace.Compiler.step` | View LCNF after each compiler pass | [src/Lean/Compiler/LCNF/Main.lean:52-55]() |

**Sources:** [src/Lean/Compiler/Options.lean:15-52](), [src/Lean/Compiler/LCNF/Main.lean:56-68]()

---

## Special Features

### Computed Fields
Lean supports "computed fields" for inductive types, which are recursive functions whose values are stored in constructors for constant-time access ([src/Lean/Elab/ComputedFields.lean:19-32]()). The compiler implements this using `implemented_by` to replace the function calls with direct field access ([src/Lean/Elab/ComputedFields.lean:152-171]()).

### ImplementedBy Attribute
The `@[implemented_by]` attribute allows replacing a Lean function's implementation with another (usually unsafe or optimized) function ([src/Lean/Compiler/ImplementedByAttr.lean:16-44]()). The compiler backend uses this to substitute calls during the LCNF transformation ([src/Lean/Compiler/LCNF/Main.lean:141-155]()).

**Sources:** [src/Lean/Elab/ComputedFields.lean:19-61](), [src/Lean/Compiler/ImplementedByAttr.lean:46-68]()

---

# Page: LCNF Intermediate Representation

# LCNF Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Data/Range.lean](src/Init/Data/Range.lean)
- [src/Lean/Compiler/IR/ToIR.lean](src/Lean/Compiler/IR/ToIR.lean)
- [src/Lean/Compiler/IR/ToIRType.lean](src/Lean/Compiler/IR/ToIRType.lean)
- [src/Lean/Compiler/ImplementedByAttr.lean](src/Lean/Compiler/ImplementedByAttr.lean)
- [src/Lean/Compiler/LCNF.lean](src/Lean/Compiler/LCNF.lean)
- [src/Lean/Compiler/LCNF/AlphaEqv.lean](src/Lean/Compiler/LCNF/AlphaEqv.lean)
- [src/Lean/Compiler/LCNF/Basic.lean](src/Lean/Compiler/LCNF/Basic.lean)
- [src/Lean/Compiler/LCNF/Bind.lean](src/Lean/Compiler/LCNF/Bind.lean)
- [src/Lean/Compiler/LCNF/Check.lean](src/Lean/Compiler/LCNF/Check.lean)
- [src/Lean/Compiler/LCNF/CompatibleTypes.lean](src/Lean/Compiler/LCNF/CompatibleTypes.lean)
- [src/Lean/Compiler/LCNF/CompilerM.lean](src/Lean/Compiler/LCNF/CompilerM.lean)
- [src/Lean/Compiler/LCNF/DeclHash.lean](src/Lean/Compiler/LCNF/DeclHash.lean)
- [src/Lean/Compiler/LCNF/DependsOn.lean](src/Lean/Compiler/LCNF/DependsOn.lean)
- [src/Lean/Compiler/LCNF/ElimDead.lean](src/Lean/Compiler/LCNF/ElimDead.lean)
- [src/Lean/Compiler/LCNF/ElimDeadBranches.lean](src/Lean/Compiler/LCNF/ElimDeadBranches.lean)
- [src/Lean/Compiler/LCNF/FVarUtil.lean](src/Lean/Compiler/LCNF/FVarUtil.lean)
- [src/Lean/Compiler/LCNF/InferType.lean](src/Lean/Compiler/LCNF/InferType.lean)
- [src/Lean/Compiler/LCNF/Internalize.lean](src/Lean/Compiler/LCNF/Internalize.lean)
- [src/Lean/Compiler/LCNF/LCtx.lean](src/Lean/Compiler/LCNF/LCtx.lean)
- [src/Lean/Compiler/LCNF/Main.lean](src/Lean/Compiler/LCNF/Main.lean)
- [src/Lean/Compiler/LCNF/MonoTypes.lean](src/Lean/Compiler/LCNF/MonoTypes.lean)
- [src/Lean/Compiler/LCNF/OtherDecl.lean](src/Lean/Compiler/LCNF/OtherDecl.lean)
- [src/Lean/Compiler/LCNF/PassManager.lean](src/Lean/Compiler/LCNF/PassManager.lean)
- [src/Lean/Compiler/LCNF/PrettyPrinter.lean](src/Lean/Compiler/LCNF/PrettyPrinter.lean)
- [src/Lean/Compiler/LCNF/Probing.lean](src/Lean/Compiler/LCNF/Probing.lean)
- [src/Lean/Compiler/LCNF/PushProj.lean](src/Lean/Compiler/LCNF/PushProj.lean)
- [src/Lean/Compiler/LCNF/Renaming.lean](src/Lean/Compiler/LCNF/Renaming.lean)
- [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean](src/Lean/Compiler/LCNF/Simp/ConstantFold.lean)
- [src/Lean/Compiler/LCNF/Simp/Used.lean](src/Lean/Compiler/LCNF/Simp/Used.lean)
- [src/Lean/Compiler/LCNF/SplitSCC.lean](src/Lean/Compiler/LCNF/SplitSCC.lean)
- [src/Lean/Compiler/LCNF/ToDecl.lean](src/Lean/Compiler/LCNF/ToDecl.lean)
- [src/Lean/Compiler/LCNF/ToExpr.lean](src/Lean/Compiler/LCNF/ToExpr.lean)
- [src/Lean/Compiler/LCNF/ToImpureType.lean](src/Lean/Compiler/LCNF/ToImpureType.lean)
- [src/Lean/Compiler/LCNF/ToLCNF.lean](src/Lean/Compiler/LCNF/ToLCNF.lean)
- [src/Lean/Compiler/LCNF/ToMono.lean](src/Lean/Compiler/LCNF/ToMono.lean)
- [src/Lean/Compiler/LCNF/Toposort.lean](src/Lean/Compiler/LCNF/Toposort.lean)
- [src/Lean/Compiler/LCNF/Types.lean](src/Lean/Compiler/LCNF/Types.lean)
- [src/Lean/Compiler/LCNF/Util.lean](src/Lean/Compiler/LCNF/Util.lean)
- [src/Lean/Compiler/LCNF/Visibility.lean](src/Lean/Compiler/LCNF/Visibility.lean)
- [src/Lean/Compiler/Old.lean](src/Lean/Compiler/Old.lean)
- [src/Lean/Compiler/Options.lean](src/Lean/Compiler/Options.lean)
- [src/Lean/Elab/BuiltinEvalCommand.lean](src/Lean/Elab/BuiltinEvalCommand.lean)
- [src/Lean/Elab/ComputedFields.lean](src/Lean/Elab/ComputedFields.lean)
- [src/Lean/LoadDynlib.lean](src/Lean/LoadDynlib.lean)
- [src/library/dynlib.cpp](src/library/dynlib.cpp)
- [tests/elab/13921.lean](tests/elab/13921.lean)
- [tests/elab/compiler_disable_borrow_annotations.lean](tests/elab/compiler_disable_borrow_annotations.lean)
- [tests/elab/compiler_fold_usize.lean](tests/elab/compiler_fold_usize.lean)
- [tests/elab/const_fold_reprFast.lean](tests/elab/const_fold_reprFast.lean)
- [tests/elab/lcnf_export_borrow_error.lean](tests/elab/lcnf_export_borrow_error.lean)
- [tests/pkg/user_plugin/run_test.sh](tests/pkg/user_plugin/run_test.sh)

</details>



LCNF (Lean Compiler Normal Form) is the primary intermediate representation used in Lean 4's compilation pipeline. It transforms elaborated core expressions into an A-normal form suitable for optimization and code generation. LCNF operates between elaboration (which produces type-checked `Expr` values) and the final IR/C code generation.

For information about the optimization passes that operate on LCNF, see [Optimization Passes](). For details on code generation from LCNF, see [Code Generation]().

## Purpose and Design Goals

LCNF is designed to address several challenges in compiling a dependently-typed language:

1. **A-Normal Form**: All intermediate results are explicitly named, making optimization and analysis straightforward.
2. **Type Erasure with Preservation**: Types are simplified to remove dependencies while preserving enough information for optimization and type checking.
3. **Join Point Representation**: Explicit support for join points (tail-recursive local functions) to enable control-flow optimizations.
4. **Two-Phase Compilation**: Base phase preserves type information; mono phase eliminates polymorphism.
5. **Purity Tracking**: LCNF distinguishes between `pure` and `impure` phases, allowing for different semantic rules regarding reordering and optimization.

Sources: [src/Lean/Compiler/LCNF/Basic.lean:20-26](), [src/Lean/Compiler/LCNF/Basic.lean:36-47](), [src/Lean/Compiler/LCNF/Types.lean:60-120]()

## Core Data Structures

### LCNF Code Representation

```mermaid
graph TB
    Code["Code (pu : Purity)"]
    
    Code --> Let[".let (decl : LetDecl pu) (k : Code pu)"]
    Code --> Fun[".fun (decl : FunDecl pu) (k : Code pu)"]
    Code --> Jp[".jp (decl : FunDecl pu) (k : Code pu)"]
    Code --> Cases[".cases (c : Cases pu)"]
    Code --> Jmp[".jmp (fvarId : FVarId) (args : Array (Arg pu))"]
    Code --> Return[".return (fvarId : FVarId)"]
    Code --> Unreach[".unreach (type : Expr)"]
    
    Let --> LetDecl["LetDecl pu<br/>fvarId, binderName<br/>type, value"]
    Fun --> FunDecl["FunDecl pu<br/>fvarId, binderName<br/>params, type, value"]
    Jp --> FunDecl
    
    Cases --> Alt[".alt Name Params Code"]
    Cases --> Default[".default Code"]
    
    LetDecl --> LetValue["LetValue pu"]
    LetValue --> LitVal[".lit LitValue"]
    LetValue --> ConstVal[".const Name Levels Args"]
    LetValue --> FvarVal[".fvar FVarId Args"]
    LetValue --> CtorVal[".ctor CtorInfo Args"]
    LetValue --> OprojVal[".oproj Nat FVarId"]
```

**Figure 1: LCNF Code Structure Hierarchy**

Sources: [src/Lean/Compiler/LCNF/Basic.lean:161-224]()

The `Code` type is the central data structure in LCNF. Each constructor represents a different kind of control flow or binding. Notably, LCNF IR structures are indexed by `Purity` (`pure` or `impure`) to manage semantic phases without duplicating data structures.

| Constructor | Purpose | Key Fields |
|-------------|---------|------------|
| `.let` | Bind intermediate result | `LetDecl`, continuation `Code` |
| `.fun` | Local function declaration | `FunDecl`, continuation `Code` |
| `.jp` | Join point (tail-recursive local fn) | `FunDecl`, continuation `Code` |
| `.cases` | Pattern matching | `Cases` (discriminant, alternatives) |
| `.jmp` | Jump to join point | Target `FVarId`, arguments |
| `.return` | Return value | Result `FVarId` |
| `.unreach` | Unreachable code | Type annotation |
| `.oset`/`.sset` | Impure field updates | Field index, offset, value |

Sources: [src/Lean/Compiler/LCNF/Basic.lean:216-250]()

### Parameters and Arguments

LCNF distinguishes between variable declarations (`Param`) and variable usage (`Arg`).

```mermaid
graph LR
    subgraph "Parameters (Param pu)"
        P1["Param<br/>fvarId: FVarId<br/>binderName: Name<br/>type: Expr<br/>borrow: Bool"]
    end
    
    subgraph "Arguments (Arg pu)"
        A1[".erased<br/>(computationally irrelevant)"]
        A2[".fvar FVarId<br/>(variable reference)"]
        A3[".type Expr<br/>(type/type former)"]
    end
    
    subgraph "Let Values (LetValue pu)"
        LV1[".lit LitValue<br/>(literals)"]
        LV2[".erased"]
        LV3[".proj Name Nat FVarId<br/>(pure projection)"]
        LV4[".const Name Levels Args<br/>(constant application)"]
        LV5[".fvar FVarId Args<br/>(variable application)"]
        LV6[".ctor CtorInfo Args<br/>(impure constructor)"]
    end
    
    P1 -.converts to.-> A2
```

**Figure 2: LCNF Value Types**

Sources: [src/Lean/Compiler/LCNF/Basic.lean:64-108](), [src/Lean/Compiler/LCNF/Basic.lean:161-214]()

### Function Declarations

A `FunDecl` represents both local functions (`.fun`) and join points (`.jp`). Join points are a specific LCNF construct used to represent "labels" in a way that preserves functional semantics while allowing efficient lowering to assembly jumps.

**Join Points vs Functions**:
- **Join points** (`.jp`): Always fully applied, tail-recursive, used for control-flow optimization.
- **Functions** (`.fun`): May be partially applied, can escape their scope, represent actual closures.

Sources: [src/Lean/Compiler/LCNF/Basic.lean:219-221](), [src/Lean/Compiler/LCNF/ToLCNF.lean:69-74]()

## A-Normal Form

LCNF uses A-normal form, where all intermediate computations are explicitly named. This normalization makes transformations simpler since evaluation order is explicit and dependencies between computations are clear.

**Before (nested expression)**:
```lean
f (g x) (h y)
```

**After (A-normal form in LCNF)**:
```
let _x.1 := g x
let _x.2 := h y  
let _x.3 := f _x.1 _x.2
return _x.3
```

Sources: [src/Lean/Compiler/LCNF/Basic.lean:22-26](), [src/Lean/Compiler/LCNF/ToLCNF.lean:168-177]()

## Type System and Erasure

### LCNF Types

LCNF types are simplified versions of Lean's fully dependent types. The conversion process `toLCNFType` removes dependencies while preserving runtime-relevant information.

```mermaid
graph TB
    LeanType["Lean Type<br/>(fully dependent)"]
    LCNFType["LCNF Type<br/>(simplified)"]
    
    LeanType -->|toLCNFType| LCNFType
    
    LCNFType --> Inductive["Inductive Applications<br/>List Nat, Array α"]
    LCNFType --> Arrow["Arrow Types<br/>α → β → γ"]
    LCNFType --> Erased["◾ (lcErased)<br/>erased/irrelevant"]
    LCNFType --> Any["lcAny<br/>unknown type"]
    
    subgraph "Type Erasure Rules"
        Rule1["Propositions → ◾"]
        Rule2["Type formers in non-type positions → ◾"]
        Rule3["Type former args of inductives → ◾ or type"]
    end
```

**Figure 3: LCNF Type Conversion**

Sources: [src/Lean/Compiler/LCNF/Types.lean:90-120](), [src/Lean/Compiler/LCNF/Types.lean:126-232]()

### Monomorphization (toMono)

The `toMono` phase eliminates polymorphism and universe levels, preparing the code for C generation.

| Transformation | File/Line |
|----------------|-----------|
| Erase type params | [src/Lean/Compiler/LCNF/ToMono.lean:24-28]() |
| Convert `Decidable` to `Bool` | [src/Lean/Compiler/LCNF/ToMono.lean:178-188]() |
| Eliminate `Nat` constructors | [src/Lean/Compiler/LCNF/ToMono.lean:190-210]() |
| Erase erased arguments | [src/Lean/Compiler/LCNF/ToMono.lean:30-38]() |

Sources: [src/Lean/Compiler/LCNF/ToMono.lean:15-210]()

## CompilerM Monad

The `CompilerM` monad provides the context for all LCNF operations, including the local context (`LCtx`) and phase management.

```mermaid
graph TB
    CompilerM["CompilerM α"]
    
    subgraph "Monad Hierarchy"
        IO["IO"]
        CoreM["CoreM"]
        CompilerM
    end
    
    subgraph "CompilerM Components"
        Context["Context<br/>• phase: Phase<br/>• config: ConfigOptions"]
        State["State<br/>• lctx: LCtx<br/>• nextIdx: Nat"]
    end
    
    subgraph "LCtx (Local Context)"
        LCtx["LCtx<br/>• params: FVarIdMap Param<br/>• letDecls: FVarIdMap LetDecl<br/>• funDecls: FVarIdMap FunDecl"]
    end
    
    CompilerM --> Context
    CompilerM --> State
    State --> LCtx
```

**Figure 4: CompilerM Monad Structure**

Sources: [src/Lean/Compiler/LCNF/CompilerM.lean:34-49](), [src/Lean/Compiler/LCNF/LCtx.lean:15-30]()

### Key CompilerM Operations

| Operation | Purpose | Code Reference |
|-----------|---------|----------------|
| `getType` | Get type of free variable | [src/Lean/Compiler/LCNF/CompilerM.lean:73-84]() |
| `eraseCode` | Recursively erase code and its binders | [src/Lean/Compiler/LCNF/CompilerM.lean:139-140]() |
| `normExpr` | Apply `FVarSubst` to an expression | [src/Lean/Compiler/LCNF/CompilerM.lean:183-193]() |
| `findLetValue?` | Find the value assigned to a let-variable | [src/Lean/Compiler/LCNF/CompilerM.lean:106-109]() |

Sources: [src/Lean/Compiler/LCNF/CompilerM.lean:73-193]()

## Compilation Phases

LCNF compilation occurs in three phases: `base`, `mono`, and `impure`.

```mermaid
graph LR
    Elaborated["Elaborated Expr"]
    
    subgraph "Base Phase"
        ToLCNF["toLCNF"]
        BaseLCNF["Base LCNF<br/>(Polymorphic)"]
    end
    
    subgraph "Mono Phase"
        ToMono["toMono"]
        MonoLCNF["Mono LCNF<br/>(Monomorphic)"]
    end
    
    subgraph "Impure Phase"
        ToImpure["ToImpure"]
        ImpureLCNF["Impure LCNF<br/>(RC & Reuse)"]
    end
    
    Elaborated --> ToLCNF
    ToLCNF --> BaseLCNF
    BaseLCNF --> ToMono
    ToMono --> MonoLCNF
    MonoLCNF --> ToImpure
    ToImpure --> ImpureLCNF
```

**Figure 5: LCNF Phases**

Sources: [src/Lean/Compiler/LCNF/CompilerM.lean:18-30](), [src/Lean/Compiler/LCNF/Main.lean:141-156]()

## Conversion to LCNF

The conversion from `Expr` to `Code` is managed by the `ToLCNF` module. It maintains a sequence of `Element`s that are eventually converted into `Code`.

### The `Element` Sequence
LCNF construction uses an intermediate `Element` type to build code blocks incrementally.
- `Element.jp`: A join point declaration.
- `Element.fun`: A local function declaration.
- `Element.let`: A let-declaration.
- `Element.cases`: A pattern match.

Sources: [src/Lean/Compiler/LCNF/ToLCNF.lean:41-47](), [src/Lean/Compiler/LCNF/ToLCNF.lean:160-177]()

### Lowering to IR
Once LCNF optimizations are complete, the code is lowered to the final IR for C code generation using `lowerCode`.

| LCNF Constructor | IR Body | Reference |
|------------------|---------|-----------|
| `.let` | `.vdecl` | [src/Lean/Compiler/IR/ToIR.lean:130-134]() |
| `.jp` | `.jdecl` | [src/Lean/Compiler/IR/ToIR.lean:86-90]() |
| `.jmp` | `.jmp` | [src/Lean/Compiler/IR/ToIR.lean:91-93]() |
| `.cases` | `.case` | [src/Lean/Compiler/IR/ToIR.lean:94-99]() |
| `.return` | `.ret` | [src/Lean/Compiler/IR/ToIR.lean:100-102]() |

Sources: [src/Lean/Compiler/IR/ToIR.lean:83-128]()

## Constant Folding and Dead Branch Elimination

LCNF includes specialized passes for static evaluation.

### Constant Folding
The `FolderM` monad [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:22-29]() allows folding functions like `Nat.succ` or `Array.push` when arguments are literals. It uses the `Literal` typeclass to detect LCNF literals.

Sources: [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:35-49](), [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:213-214]()

### Dead Branch Elimination
The `UnreachableBranches` module uses an abstract interpreter with a `Value` domain (`bot`, `top`, `ctor`, `choice`) to detect and eliminate branches that can never be taken.

Sources: [src/Lean/Compiler/LCNF/ElimDeadBranches.lean:21-39](), [src/Lean/Compiler/LCNF/ElimDeadBranches.lean:175-177]()

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Compiler/ExternAttr.lean](src/Lean/Compiler/ExternAttr.lean)
- [src/Lean/Compiler/IR.lean](src/Lean/Compiler/IR.lean)
- [src/Lean/Compiler/IR/Basic.lean](src/Lean/Compiler/IR/Basic.lean)
- [src/Lean/Compiler/IR/Checker.lean](src/Lean/Compiler/IR/Checker.lean)
- [src/Lean/Compiler/IR/CompilerM.lean](src/Lean/Compiler/IR/CompilerM.lean)
- [src/Lean/Compiler/IR/EmitLLVM.lean](src/Lean/Compiler/IR/EmitLLVM.lean)
- [src/Lean/Compiler/IR/Format.lean](src/Lean/Compiler/IR/Format.lean)
- [src/Lean/Compiler/IR/LLVMBindings.lean](src/Lean/Compiler/IR/LLVMBindings.lean)
- [src/Lean/Compiler/IR/NormIds.lean](src/Lean/Compiler/IR/NormIds.lean)
- [src/Lean/Compiler/LCNF/ExplicitBoxing.lean](src/Lean/Compiler/LCNF/ExplicitBoxing.lean)
- [src/Lean/Compiler/LCNF/ExplicitRC.lean](src/Lean/Compiler/LCNF/ExplicitRC.lean)
- [src/Lean/Compiler/LCNF/FloatLetIn.lean](src/Lean/Compiler/LCNF/FloatLetIn.lean)
- [src/Lean/Compiler/LCNF/InferBorrow.lean](src/Lean/Compiler/LCNF/InferBorrow.lean)
- [src/Lean/Compiler/LCNF/JoinPoints.lean](src/Lean/Compiler/LCNF/JoinPoints.lean)
- [src/Lean/Compiler/LCNF/LambdaLifting.lean](src/Lean/Compiler/LCNF/LambdaLifting.lean)
- [src/Lean/Compiler/LCNF/Passes.lean](src/Lean/Compiler/LCNF/Passes.lean)
- [src/Lean/Compiler/LCNF/PhaseExt.lean](src/Lean/Compiler/LCNF/PhaseExt.lean)
- [src/Lean/Compiler/LCNF/PropagateBorrow.lean](src/Lean/Compiler/LCNF/PropagateBorrow.lean)
- [src/Lean/Compiler/LCNF/PullFunDecls.lean](src/Lean/Compiler/LCNF/PullFunDecls.lean)
- [src/Lean/Compiler/LCNF/ResetReuse.lean](src/Lean/Compiler/LCNF/ResetReuse.lean)
- [src/Lean/Compiler/LCNF/Simp/Basic.lean](src/Lean/Compiler/LCNF/Simp/Basic.lean)
- [src/Lean/Compiler/LCNF/Simp/DefaultAlt.lean](src/Lean/Compiler/LCNF/Simp/DefaultAlt.lean)
- [src/Lean/Compiler/LCNF/Simp/DiscrM.lean](src/Lean/Compiler/LCNF/Simp/DiscrM.lean)
- [src/Lean/Compiler/LCNF/Simp/FunDeclInfo.lean](src/Lean/Compiler/LCNF/Simp/FunDeclInfo.lean)
- [src/Lean/Compiler/LCNF/Simp/InlineCandidate.lean](src/Lean/Compiler/LCNF/Simp/InlineCandidate.lean)
- [src/Lean/Compiler/LCNF/Simp/InlineProj.lean](src/Lean/Compiler/LCNF/Simp/InlineProj.lean)
- [src/Lean/Compiler/LCNF/Simp/JpCases.lean](src/Lean/Compiler/LCNF/Simp/JpCases.lean)
- [src/Lean/Compiler/LCNF/Simp/Main.lean](src/Lean/Compiler/LCNF/Simp/Main.lean)
- [src/Lean/Compiler/LCNF/Simp/SimpM.lean](src/Lean/Compiler/LCNF/Simp/SimpM.lean)
- [src/Lean/Compiler/LCNF/Simp/SimpValue.lean](src/Lean/Compiler/LCNF/Simp/SimpValue.lean)
- [src/Lean/Compiler/LCNF/SpecInfo.lean](src/Lean/Compiler/LCNF/SpecInfo.lean)
- [src/Lean/Compiler/LCNF/Specialize.lean](src/Lean/Compiler/LCNF/Specialize.lean)
- [src/Lean/Compiler/LCNF/StructProjCases.lean](src/Lean/Compiler/LCNF/StructProjCases.lean)
- [src/Lean/Compiler/LCNF/ToImpure.lean](src/Lean/Compiler/LCNF/ToImpure.lean)
- [tests/elab/9806.lean.out.expected](tests/elab/9806.lean.out.expected)
- [tests/elab/borrowBug.lean](tests/elab/borrowBug.lean)
- [tests/elab/boxing_bug.lean](tests/elab/boxing_bug.lean)
- [tests/elab/compile_borrowed_reset_jp.lean](tests/elab/compile_borrowed_reset_jp.lean)
- [tests/elab/compile_multi_panic.lean](tests/elab/compile_multi_panic.lean)
- [tests/elab/compile_recursive_array_access.lean](tests/elab/compile_recursive_array_access.lean)
- [tests/elab/jpVoidArgs.lean](tests/elab/jpVoidArgs.lean)
- [tests/elab/lcnf_borrow_expected_type.lean](tests/elab/lcnf_borrow_expected_type.lean)
- [tests/elab/ugetBorrowed.lean](tests/elab/ugetBorrowed.lean)

</details>



## Purpose and Scope

This document describes the optimization passes applied to LCNF (Lean Compiler Normal Form) code during compilation. These passes transform LCNF declarations through various phases (Base, Mono, and Impure) before final code generation. The optimization pipeline aims to improve performance by reducing reference counting overhead, eliminating redundant computations, and specializing code for specific call sites.

## Pass Management Architecture

### PassManager Structure

The `PassManager` orchestrates all optimization passes and is defined in [src/Lean/Compiler/LCNF/Passes.lean:92-160](). It categorizes passes into four distinct execution arrays:
- `basePasses`: Polymorphic LCNF code with type information preserved.
- `monoPasses`: Monomorphized code where type parameters are erased.
- `monoPassesNoLambda`: Post-lambda-lifting mono optimizations.
- `impurePasses`: Code targeting the `impure` phase, focusing on memory management (RC) and low-level representation.

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:92-160]()

### Built-in Pass Pipeline

The following diagram illustrates the standard sequence of passes defined in `builtinPassManager`.

```mermaid
graph TD
    subgraph "Base Phase (.base)"
        init["init"] --> pullInst["pullInstances"]
        pullInst --> cse0["cse (base)"]
        cse0 --> simp0["simp"]
        simp0 --> float0["floatLetIn"]
        float0 --> findJP0["findJoinPoints"]
        findJP0 --> pullFun["pullFunDecls"]
        pullFun --> redJP0["reduceJpArity"]
        redJP0 --> simp1["simp (etaPoly=true)"]
        simp1 --> eagerLL["eagerLambdaLifting"]
        eagerLL --> spec["specialize"]
        spec --> findJP1["findJoinPoints (1)"]
        findJP1 --> simp2["simp (2)"]
        simp2 --> saveBase["saveBase"]
    end

    saveBase --> toMono["toMono"]

    subgraph "Mono Phase (.mono)"
        toMono --> simp3["simp (3)"]
        simp3 --> redJP1["reduceJpArity"]
        redJP1 --> structProj["structProjCases"]
        structProj --> redArity["reduceArity"]
        redArity --> simp4["simp (4)"]
        simp4 --> lambdaLift["lambdaLifting"]
    end

    lambdaLift --> monoNoL["monoPassesNoLambda"]

    subgraph "Impure Phase (.impure)"
        monoNoL --> pushP0["pushProj (0)"]
        pushP0 --> reset["insertResetReuse"]
        reset --> simpCase["simpCase"]
        simpCase --> borrow["inferBorrow"]
        borrow --> boxing["explicitBoxing"]
        boxing --> rc["explicitRc"]
        rc --> coalesce["coalesceRC"]
        coalesce --> saveImpure["saveImpure"]
    end
```

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:92-160]()

## Major Optimization Passes

### Simplification Pass (simp)

The `simp` pass is the primary workhorse of the LCNF optimizer. It is implemented in the `Lean.Compiler.LCNF.Simp` namespace and performs inlining, beta-reduction, and constant folding.

Key features of the Simplifier:
- **Inlining**: Uses `inlineCandidate?` to determine if a function or join point should be inlined [src/Lean/Compiler/LCNF/Simp/Main.lean:120-170]().
- **Beta Reduction**: Reduces applications when arguments are provided to a lambda [src/Lean/Compiler/LCNF/Simp/Main.lean:131-135]().
- **Specialization of Partial Apps**: Creates new local functions when a function is partially applied using `specializePartialApp` [src/Lean/Compiler/LCNF/Simp/Main.lean:44-57]().
- **Exit Point Optimization**: Uses `oneExitPointQuick` to avoid creating unnecessary auxiliary join points during inlining [src/Lean/Compiler/LCNF/Simp/Main.lean:28-39]().

**Sources:** [src/Lean/Compiler/LCNF/Simp/Main.lean:1-180]()

### Specialization (specialize)

The specialization pass generates optimized versions of functions for specific argument patterns, such as fixed type class instances or higher-order function arguments.

- **Dependency Collection**: The `Collector` module identifies which arguments are candidates for specialization (e.g., instances, types, or HO functions) and creates a unique key [src/Lean/Compiler/LCNF/Specialize.lean:136-183]().
- **Caching**: Specialized declarations are cached in `specCacheExt` to prevent redundant generation and infinite loops during recursive specialization [src/Lean/Compiler/LCNF/Specialize.lean:30-45]().
- **Ground Term Detection**: Specialization identifies "ground" terms—expressions that do not depend on parameters—to determine specialization viability [src/Lean/Compiler/LCNF/Specialize.lean:98-101]().

**Sources:** [src/Lean/Compiler/LCNF/Specialize.lean:1-200]()

### Borrow Inference (inferBorrow)

The `inferBorrow` pass performs data flow analysis to determine which function parameters can be marked as `borrowed`.

- **Correctness**: Ensures tail calls are preserved by matching ownership between call sites and declarations [src/Lean/Compiler/LCNF/InferBorrow.lean:32-34]().
- **Reset-Reuse**: Values subject to destructive updates (reset/reuse) must be owned, not borrowed [src/Lean/Compiler/LCNF/InferBorrow.lean:35-36]().
- **Initialization**: Initially assumes all parameters are borrowed and iteratively marks them as owned if they are passed to constructors or other owned parameters [src/Lean/Compiler/LCNF/InferBorrow.lean:86-128]().

**Sources:** [src/Lean/Compiler/LCNF/InferBorrow.lean:19-128]()

### Common Subexpression Elimination (cse)

CSE identifies duplicate computations within a scope and replaces them with a single variable reference.
- **State**: Uses a `PHashMap Expr FVarId` to track expressions encountered in the current scope.
- **Phases**: In the `.base` phase, it typically avoids eliminating function declarations (`shouldElimFunDecls := false`) to preserve specialization opportunities [src/Lean/Compiler/LCNF/Passes.lean:96]().

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:96, 115, 138]()

## IR Transition and Code Generation

### Transition to Mono (toMono)

The `toMono` pass marks the end of the polymorphic phase. It erases type parameters and prepares the IR for monomorphic optimizations like `structProjCases` [src/Lean/Compiler/LCNF/Passes.lean:120-125]().

### Lowering to Impure

The Impure phase introduces explicit memory management:
- **Explicit RC**: Inserts `inc` and `dec` instructions based on ownership information [src/Lean/Compiler/LCNF/Passes.lean:151]().
- **Reset/Reuse**: Optimizes memory allocation by identifying opportunities to reuse object memory instead of deallocating and reallocating [src/Lean/Compiler/LCNF/Passes.lean:146, 152]().

### Final Code Generation (EmitLLVM)

After LCNF optimizations, the IR is eventually lowered to LLVM (or C). The `EmitLLVM` module handles the translation of IR constructs to LLVM instructions:
- **Reference Counting**: Emits calls to `lean_inc`, `lean_dec`, and `lean_inc_ref` [src/Lean/Compiler/IR/EmitLLVM.lean:159-180]().
- **Object Boxing**: Handles `lean_box` for scalar-to-object conversions [src/Lean/Compiler/IR/EmitLLVM.lean:133-141]().

**Sources:** [src/Lean/Compiler/IR/EmitLLVM.lean:1-180]()

## Optimization Pass Summary

| Phase | Pass | File | Role |
| :--- | :--- | :--- | :--- |
| Base | `simp` | `LCNF/Simp/Main.lean` | Inlining, beta-reduction, constant folding. |
| Base | `specialize` | `LCNF/Specialize.lean` | Create specialized versions of functions for specific arguments. |
| Base | `findJoinPoints` | `LCNF/JoinPoints.lean` | Convert local functions to join points for better tail-call optimization. |
| Mono | `structProjCases` | `LCNF/StructProjCases.lean` | Optimize projections from structures within `cases` alternatives. |
| Impure | `inferBorrow` | `LCNF/InferBorrow.lean` | Analyze and annotate borrowed vs owned parameters. |
| Impure | `explicitRc` | `LCNF/ExplicitRC.lean` | Insert explicit reference counting operations. |

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:92-160](), [src/Lean/Compiler/LCNF/Simp/Main.lean:1-20](), [src/Lean/Compiler/LCNF/InferBorrow.lean:1-50]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Data/Range.lean](src/Init/Data/Range.lean)
- [src/Init/System/IO.lean](src/Init/System/IO.lean)
- [src/Init/Util.lean](src/Init/Util.lean)
- [src/Lean/Compiler/ExternAttr.lean](src/Lean/Compiler/ExternAttr.lean)
- [src/Lean/Compiler/IR.lean](src/Lean/Compiler/IR.lean)
- [src/Lean/Compiler/IR/Basic.lean](src/Lean/Compiler/IR/Basic.lean)
- [src/Lean/Compiler/IR/Checker.lean](src/Lean/Compiler/IR/Checker.lean)
- [src/Lean/Compiler/IR/CompilerM.lean](src/Lean/Compiler/IR/CompilerM.lean)
- [src/Lean/Compiler/IR/EmitLLVM.lean](src/Lean/Compiler/IR/EmitLLVM.lean)
- [src/Lean/Compiler/IR/Format.lean](src/Lean/Compiler/IR/Format.lean)
- [src/Lean/Compiler/IR/LLVMBindings.lean](src/Lean/Compiler/IR/LLVMBindings.lean)
- [src/Lean/Compiler/IR/NormIds.lean](src/Lean/Compiler/IR/NormIds.lean)
- [src/Lean/Compiler/IR/ToIR.lean](src/Lean/Compiler/IR/ToIR.lean)
- [src/Lean/Compiler/IR/ToIRType.lean](src/Lean/Compiler/IR/ToIRType.lean)
- [src/Lean/Compiler/LCNF/AlphaEqv.lean](src/Lean/Compiler/LCNF/AlphaEqv.lean)
- [src/Lean/Compiler/LCNF/Basic.lean](src/Lean/Compiler/LCNF/Basic.lean)
- [src/Lean/Compiler/LCNF/Bind.lean](src/Lean/Compiler/LCNF/Bind.lean)
- [src/Lean/Compiler/LCNF/CompatibleTypes.lean](src/Lean/Compiler/LCNF/CompatibleTypes.lean)
- [src/Lean/Compiler/LCNF/CompilerM.lean](src/Lean/Compiler/LCNF/CompilerM.lean)
- [src/Lean/Compiler/LCNF/DeclHash.lean](src/Lean/Compiler/LCNF/DeclHash.lean)
- [src/Lean/Compiler/LCNF/DependsOn.lean](src/Lean/Compiler/LCNF/DependsOn.lean)
- [src/Lean/Compiler/LCNF/ElimDead.lean](src/Lean/Compiler/LCNF/ElimDead.lean)
- [src/Lean/Compiler/LCNF/ElimDeadBranches.lean](src/Lean/Compiler/LCNF/ElimDeadBranches.lean)
- [src/Lean/Compiler/LCNF/FVarUtil.lean](src/Lean/Compiler/LCNF/FVarUtil.lean)
- [src/Lean/Compiler/LCNF/InferType.lean](src/Lean/Compiler/LCNF/InferType.lean)
- [src/Lean/Compiler/LCNF/Internalize.lean](src/Lean/Compiler/LCNF/Internalize.lean)
- [src/Lean/Compiler/LCNF/JoinPoints.lean](src/Lean/Compiler/LCNF/JoinPoints.lean)
- [src/Lean/Compiler/LCNF/LCtx.lean](src/Lean/Compiler/LCNF/LCtx.lean)
- [src/Lean/Compiler/LCNF/MonoTypes.lean](src/Lean/Compiler/LCNF/MonoTypes.lean)
- [src/Lean/Compiler/LCNF/Passes.lean](src/Lean/Compiler/LCNF/Passes.lean)
- [src/Lean/Compiler/LCNF/PhaseExt.lean](src/Lean/Compiler/LCNF/PhaseExt.lean)
- [src/Lean/Compiler/LCNF/PrettyPrinter.lean](src/Lean/Compiler/LCNF/PrettyPrinter.lean)
- [src/Lean/Compiler/LCNF/Probing.lean](src/Lean/Compiler/LCNF/Probing.lean)
- [src/Lean/Compiler/LCNF/PushProj.lean](src/Lean/Compiler/LCNF/PushProj.lean)
- [src/Lean/Compiler/LCNF/Renaming.lean](src/Lean/Compiler/LCNF/Renaming.lean)
- [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean](src/Lean/Compiler/LCNF/Simp/ConstantFold.lean)
- [src/Lean/Compiler/LCNF/Simp/Used.lean](src/Lean/Compiler/LCNF/Simp/Used.lean)
- [src/Lean/Compiler/LCNF/SpecInfo.lean](src/Lean/Compiler/LCNF/SpecInfo.lean)
- [src/Lean/Compiler/LCNF/Specialize.lean](src/Lean/Compiler/LCNF/Specialize.lean)
- [src/Lean/Compiler/LCNF/StructProjCases.lean](src/Lean/Compiler/LCNF/StructProjCases.lean)
- [src/Lean/Compiler/LCNF/ToExpr.lean](src/Lean/Compiler/LCNF/ToExpr.lean)
- [src/Lean/Compiler/LCNF/ToLCNF.lean](src/Lean/Compiler/LCNF/ToLCNF.lean)
- [src/Lean/Compiler/LCNF/ToMono.lean](src/Lean/Compiler/LCNF/ToMono.lean)
- [src/Lean/Compiler/LCNF/Types.lean](src/Lean/Compiler/LCNF/Types.lean)
- [src/Lean/Compiler/LCNF/Util.lean](src/Lean/Compiler/LCNF/Util.lean)
- [src/include/lean/lean.h](src/include/lean/lean.h)
- [src/runtime/io.cpp](src/runtime/io.cpp)
- [src/runtime/object.cpp](src/runtime/object.cpp)
- [src/runtime/object.h](src/runtime/object.h)
- [src/runtime/process.cpp](src/runtime/process.cpp)
- [stage0/src/runtime/process.cpp](stage0/src/runtime/process.cpp)
- [tests/elab/13921.lean](tests/elab/13921.lean)
- [tests/elab/compiler_fold_usize.lean](tests/elab/compiler_fold_usize.lean)
- [tests/elab/const_fold_reprFast.lean](tests/elab/const_fold_reprFast.lean)

</details>



This document describes the final stage of the Lean 4 compilation pipeline: converting optimized LCNF code into executable C code. This covers monomorphization (eliminating polymorphism), the mono phase optimizations, and the lowering to IR for C generation.

For information about the LCNF intermediate representation and A-normal form, see [LCNF Intermediate Representation](#6.1). For information about optimization passes that run before code generation, see [Optimization Passes](#6.2).

## Overview

Code generation is the final phase of compilation where type-polymorphic LCNF code is transformed into monomorphic, low-level code suitable for C compilation. This process occurs in three major stages:

1.  **Monomorphization** (`toMono` pass): Eliminates all polymorphism and type parameters.
2.  **Mono Phase Optimizations**: Additional passes that exploit the simplified type structure.
3.  **Impure Phase**: Lowering to impure LCNF with explicit Reference Counting (RC) and boxing.
4.  **IR Generation and C Compilation**: Lowering to a simpler IR and generating C code.

```mermaid
graph TB
    subgraph "Base Phase"
        BaseLCNF["Base LCNF Code<br/>With Type Parameters"]
        BaseOpts["Base Optimizations<br/>simp, specialize, CSE"]
    end
    
    subgraph "Monomorphization"
        ToMono["toMono Pass<br/>Phase.base → Phase.mono"]
        EliminateTypes["Eliminate:<br/>• Type parameters<br/>• Universe levels<br/>• Type formers"]
    end
    
    subgraph "Mono Phase"
        MonoLCNF["Monomorphic LCNF<br/>No Type Parameters"]
        MonoOpts["Mono Optimizations<br/>simp, join points, lambda lifting"]
    end

    subgraph "Impure Phase"
        ToImpure["toImpure Pass<br/>Phase.mono → Phase.impure"]
        ImpureOpts["Explicit RC, Boxing,<br/>Reset/Reuse"]
    end
    
    subgraph "Code Generation"
        ToIR["IR.ToIR.lowerDecl<br/>Lower to IR"]
        CompileC["C Generation<br/>from IR"]
    end
    
    BaseLCNF --> BaseOpts
    BaseOpts --> ToMono
    ToMono --> EliminateTypes
    EliminateTypes --> MonoLCNF
    MonoLCNF --> MonoOpts
    MonoOpts --> ToImpure
    ToImpure --> ImpureOpts
    ImpureOpts --> ToIR
    ToIR --> CompileC
```

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:92-160](), [src/Lean/Compiler/LCNF/ToMono.lean:1-150](), [src/Lean/Compiler/IR/ToIR.lean:83-188]()

## Compilation Entry Point

The compiler pipeline is managed by `builtinPassManager`, which defines the sequence of transformations across three distinct phases:

| Phase | Passes | Key File |
| :--- | :--- | :--- |
| **Base** | `init`, `simp`, `specialize`, `saveBase` | [src/Lean/Compiler/LCNF/Passes.lean:93-121]() |
| **Mono** | `toMono`, `reduceArity`, `lambdaLifting`, `saveMono` | [src/Lean/Compiler/LCNF/Passes.lean:122-143]() |
| **Impure** | `toImpure`, `explicitBoxing`, `explicitRc`, `saveImpure` | [src/Lean/Compiler/LCNF/Passes.lean:144-159]() |

The `PassManager` is initialized and registered as a persistent environment extension, allowing users to hook into the pipeline via the `@[cpass]` attribute [src/Lean/Compiler/LCNF/Passes.lean:169-199]().

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:92-160](), [src/Lean/Compiler/LCNF/Passes.lean:189-199]()

## Monomorphization (toMono)

The `toMono` pass transforms `Phase.base` LCNF into `Phase.mono`. It removes all type parameters and universe levels, replacing them with runtime-relevant equivalents.

### Type Simplification

The core logic resides in `toMonoType`, which maps Lean expressions to their runtime types:
-   **Type Formers/Universes**: Mapped to `lcErased` [src/Lean/Compiler/LCNF/ToMono.lean:25-26]().
-   **Polymorphic Arguments**: Replaced by `.erased` in `Arg.pure` [src/Lean/Compiler/LCNF/ToMono.lean:31-37]().
-   **Standard Objects**: Mapped to `lcAny` or specific runtime types like `Nat`, `String`, or `UInt*`.

### Special Case Transformations

Monomorphization includes high-level "peephole" optimizations for standard library types:

| Input Pattern | Output Transformation | File:Line |
| :--- | :--- | :--- |
| `Decidable.isTrue` / `isFalse` | `Bool.true` / `Bool.false` | [src/Lean/Compiler/LCNF/ToMono.lean:85-88]() |
| `Nat.zero` | Literal `.nat 0` | [src/Lean/Compiler/LCNF/ToMono.lean:105-106]() |
| `cases` on `Decidable` | `cases` on `Bool` | [src/Lean/Compiler/LCNF/ToMono.lean:178-187]() |
| `cases` on `Nat` | `cases` on `Bool` (zero check) | [src/Lean/Compiler/LCNF/ToMono.lean:190-205]() |
| Trivial Structures | Field unwrapping (e.g., `Quot.mk`) | [src/Lean/Compiler/LCNF/ToMono.lean:93-94]() |

**Sources:** [src/Lean/Compiler/LCNF/ToMono.lean:81-144](), [src/Lean/Compiler/LCNF/ToMono.lean:171-300]()

## Impure Phase and Explicit Runtime

After monomorphization and lambda lifting, the compiler enters the `impure` phase. This phase introduces operations that are not "pure" in the functional sense because they deal with memory management and runtime representation.

### Key Impure Passes
1.  **Explicit Boxing** (`explicitBoxing`): Inserts `box` and `unbox` operations to move between specialized scalar types (like `UInt64`) and the generic `object` pointer [src/Lean/Compiler/LCNF/Passes.lean:150]().
2.  **Explicit RC** (`explicitRc`): Inserts reference counting instructions (`inc`, `dec`) based on ownership analysis [src/Lean/Compiler/LCNF/Passes.lean:151]().
3.  **Reset/Reuse** (`insertResetReuse`): Implements "Counting Immutable Beans" optimizations, allowing the reuse of memory from objects that are about to be destroyed [src/Lean/Compiler/LCNF/Passes.lean:146]().

**Sources:** [src/Lean/Compiler/LCNF/Passes.lean:144-159]()

## IR Lowering (ToIR)

The `Lean.IR.ToIR` module lowers `LCNF.Code .impure` into the final `IR` format used by the C emitter.

### Data Flow: LCNF to IR

```mermaid
graph LR
    subgraph "LCNF Entity"
        LCNF_Let["LCNF.LetDecl"]
        LCNF_JP["LCNF.jp (Join Point)"]
        LCNF_Cases["LCNF.cases"]
        LCNF_Lit["LCNF.LitValue"]
    end

    subgraph "IR Entity"
        IR_VDecl["IR.FnBody.vdecl"]
        IR_JDecl["IR.FnBody.jdecl"]
        IR_Case["IR.FnBody.case"]
        IR_LitVal["IR.LitVal"]
    end

    LCNF_Let -- "lowerLet" --> IR_VDecl
    LCNF_JP -- "lowerCode" --> IR_JDecl
    LCNF_Cases -- "lowerCode" --> IR_Case
    LCNF_Lit -- "lowerLitValue" --> IR_LitVal
```

### Type Mapping
`lowerLitValue` maps LCNF literals to IR types based on their size:
-   **Nat**: Small Nats (< 2^32) become `.tagged`, large ones become `.tobject` [src/Lean/Compiler/IR/ToIR.lean:58-60]().
-   **Fixed Width**: `uint8`, `uint16`, `uint32`, `uint64`, `usize` map to their respective IR primitive types [src/Lean/Compiler/IR/ToIR.lean:62-66]().

### Code Lowering Logic
-   **Join Points**: `LCNF.jp` declarations are converted to `IR.FnBody.jdecl` [src/Lean/Compiler/IR/ToIR.lean:86-90]().
-   **Memory Ops**: Impure LCNF instructions like `oset`, `sset`, `uset` (object/scalar/usize set) map to IR `set`, `sset`, `uset` [src/Lean/Compiler/IR/ToIR.lean:104-115]().
-   **Reference Counting**: `inc` and `dec` instructions are lowered directly to IR equivalents [src/Lean/Compiler/IR/ToIR.lean:119-124]().

**Sources:** [src/Lean/Compiler/IR/ToIR.lean:56-67](), [src/Lean/Compiler/IR/ToIR.lean:83-127]()

## Runtime Interaction

The generated C code interacts with the Lean runtime (defined in `src/runtime`).

### Object Header
Every Lean object starts with a `lean_object` header:
```cpp
typedef struct {
    int      m_rc;          // Reference counter
    unsigned m_cs_sz:16;    // Compact size
    unsigned m_other:8;     // Tag-specific data (e.g., num fields)
    unsigned m_tag:8;       // Object tag (Array, String, etc.)
} lean_object;
```
[src/include/lean/lean.h:143-148]()

### Calling Conventions
The runtime distinguishes between:
1.  **Standard**: Function consumes the reference count of the argument [src/include/lean/lean.h:176]().
2.  **Borrowed**: Caller retains ownership; function must not decrement RC [src/include/lean/lean.h:177]().

### Panic and Errors
The runtime provides `lean_panic` and `lean_internal_panic` for unrecoverable errors [src/runtime/object.cpp:92-108](). `BaseIO` and `EIO` monads are used to handle `IO` results and errors within the Lean code before lowering [src/Init/System/IO.lean:39-62]().

**Sources:** [src/include/lean/lean.h:143-180](), [src/runtime/object.cpp:92-108](), [src/runtime/io.cpp:62-91]()

## Constant Folding

The `Lean.Compiler.LCNF.Simp.ConstantFold` module provides the `Folder` infrastructure to evaluate operations at compile time.

```mermaid
graph TB
    subgraph "Constant Folding Logic"
        FolderM["FolderM Monad<br/>(State: Array CodeDecl)"]
        LiteralClass["Literal α Typeclass<br/>(getLit / mkLit)"]
        Folder["Folder Type<br/>(Array Arg → FolderM)"]
    end

    LiteralClass -- "defines" --> NatLit["Literal Nat"]
    LiteralClass -- "defines" --> BoolLit["Literal Bool"]
    Folder -- "evaluates" --> NatSucc["Folder.mkUnary Nat.succ"]
    
    FolderM -- "produces" --> NewLet["mkAuxLetDecl"]
```

-   **Literal Extraction**: `getLit` attempts to find a literal value for a given `FVarId` [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:35-41]().
-   **Literal Creation**: `mkLit` generates the LCNF `LetValue` for a constant [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:42-47]().
-   **Supported Types**: Nat, String, Bool, Char, and all UInt types (8, 16, 32, 64) [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:69-132]().
-   **Pseudo-Literals**: The folder can even collapse `List.cons` chains into `Array` literals via `foldArrayLiteral` [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:203-208]().

**Sources:** [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:15-58](), [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:69-141](), [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean:203-214]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/lake/Lake.lean](src/lake/Lake.lean)
- [src/lake/Lake/Util.lean](src/lake/Lake/Util.lean)
- [src/lakefile.toml.in](src/lakefile.toml.in)
- [src/lean.mk.in](src/lean.mk.in)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/stdlib.make.in](src/stdlib.make.in)
- [stage0/src/CMakeLists.txt](stage0/src/CMakeLists.txt)
- [stage0/src/lean.mk.in](stage0/src/lean.mk.in)
- [stage0/src/runtime/platform.cpp](stage0/src/runtime/platform.cpp)
- [stage0/src/shell/CMakeLists.txt](stage0/src/shell/CMakeLists.txt)
- [stage0/src/stdlib.make.in](stage0/src/stdlib.make.in)
- [stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c](stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c)
- [stage0/stdlib/Lean/Data/Position.c](stage0/stdlib/Lean/Data/Position.c)
- [stage0/stdlib/Lean/Meta/InferType.c](stage0/stdlib/Lean/Meta/InferType.c)
- [stage0/stdlib/Lean/Meta/LetToHave.c](stage0/stdlib/Lean/Meta/LetToHave.c)

</details>



This document provides an overview of Lean 4's build infrastructure and developer tooling. It covers the interaction between different build systems (CMake, Make, Lake), the artifacts they produce, and the primary toolchain components. For detailed information on specific aspects, see the child pages: multi-stage bootstrap ([Multi-Stage Bootstrap](#7.1)), CI/CD processes ([CI/CD and Release Process](#7.2)), Lake package manager ([Lake Package Manager](#7.3)), and LSP server architecture ([LSP Server and IDE Support](#7.4)).

---

## Build System Architecture

Lean 4 employs a hybrid build system where CMake orchestrates the overall build, delegating standard library compilation to either Make (via `lean.mk`) or Lake (Lean's native build tool). This design accommodates both bootstrapping requirements and modern package management.

### Build System Interaction

```mermaid
graph TB
    subgraph "Orchestration Space"
        CMake["CMakeLists.txt<br/>(Root Orchestrator)"]
        Stage0["ExternalProject_Add(stage0)"]
        Stage1["ExternalProject_Add(stage1)"]
        Stage2["ExternalProject_Add(stage2)"]
    end

    subgraph "Logic Space"
        StdlibMake["stdlib.make.in<br/>(Makefile Template)"]
        LeanMk["lean.mk.in<br/>(Package Rules)"]
        Lakefile["lakefile.toml.in<br/>(Lake Configuration)"]
    end
    
    subgraph "Code Entities"
        LeanBin["lean executable"]
        LakeBin["lake executable"]
        LeancBin["leanc executable"]
        Olean[".olean files"]
    end
    
    CMake --> Stage0
    Stage0 --> Stage1
    Stage1 --> Stage2
    
    Stage1 -- "delegates to" --> StdlibMake
    StdlibMake -- "USE_LAKE=ON" --> Lakefile
    StdlibMake -- "USE_LAKE=OFF" --> LeanMk
    
    Lakefile --> LakeBin
    LeanMk --> LeanBin
    LeanBin --> Olean
```

**Sources:** [CMakeLists.txt:139-183](), [src/CMakeLists.txt:1-128](), [src/stdlib.make.in:53-91](), [src/lakefile.toml.in:1-11]()

### Build System Responsibilities

| Component | Purpose | Key Configuration |
|-----------|---------|-------------------|
| **CMake** | Top-level orchestration, compiler building, stage management | [CMakeLists.txt](), [src/CMakeLists.txt]() |
| **Make/lean.mk** | Standard library compilation (traditional path) | [src/lean.mk.in](), [src/stdlib.make.in]() |
| **Lake** | Standard library compilation (modern path), package management | [src/lakefile.toml.in]() |

The build system selection is controlled by the `USE_LAKE` CMake option ([src/CMakeLists.txt:116]()):

```cmake
option(USE_LAKE "Use Lake instead of lean.mk for building core libs" ON)
```

**Sources:** [CMakeLists.txt:1-38](), [src/CMakeLists.txt:116-118](), [src/stdlib.make.in:53-61]()

---

## Build Artifacts and File Types

Lean's build process produces several types of artifacts, each serving a specific purpose in the compilation pipeline or development tooling.

### Artifact Types

| File Type | Purpose | Generation |
|-----------|---------|------------|
| **`.olean`** | Compiled Lean modules (object files + metadata) | Produced by `lean` with `-o` flag ([src/lean.mk.in:81]()) |
| **`.ilean`** | IDE metadata (references, declarations, types) | Produced by `lean` with `-i` flag ([src/lean.mk.in:81]()) |
| **`.trace`** | Build traces for incremental compilation | Used by Lake for rebuild decisions ([src/stdlib.make.in:98-107]()) |
| **`.c`** | Generated C code from Lean | Produced via `--c` flag in compiler ([src/lean.mk.in:81]()) |
| **`.o`** / **`.o.export`** | Compiled object files | Produced by `leanc` wrapper ([src/lean.mk.in:108]()) |

**Sources:** [src/lean.mk.in:67-127](), [src/lakefile.toml.in:34-42](), [src/stdlib.make.in:98-107]()

### Library Build Targets

The build system produces both static and shared libraries for the standard library components. On Windows, libraries are split to avoid symbol limits ([src/stdlib.make.in:125-147]()).

```mermaid
graph LR
    subgraph "Static Libs (lib/*.a)"
        InitA["libInit.a.export"]
        StdA["libStd.a.export"]
        LeanA["libLean.a.export"]
        LakeA["libLake.a.export"]
    end
    
    subgraph "Shared Libs (bin/*.so|dll)"
        InitSO["libInit_shared"]
        LeanSO["libleanshared"]
        LakeSO["libLake_shared"]
    end
    
    InitA --> InitSO
    StdA --> InitSO
    LeanA --> LeanSO
    LakeA --> LakeSO
    InitSO --> LeanSO
```

**Sources:** [src/stdlib.make.in:110-158](), [src/lakefile.toml.in:56-104]()

---

## Toolchain Components

The Lean toolchain consists of three primary executables that developers interact with:

### lean - The Compiler

The main Lean compiler binary that processes `.lean` source files and produces compiled artifacts.

**Key Responsibilities:**
- Parsing and elaboration of Lean code
- Type checking and kernel validation
- Code generation via LCNF IR
- Production of `.olean` and `.ilean` files

**Build Configuration:** Defined in [src/shell/CMakeLists.txt](), it depends on `leanshared` and `leanmain` ([src/shell/CMakeLists.txt:41]()).

### lake - The Package Manager

Lean's native build system and package manager, implemented entirely in Lean.

**Key Responsibilities:**
- Dependency resolution and fetching
- Incremental compilation with caching ([src/lakefile.toml.in:21]())
- Multi-package workspace management
- Integration with artifact caches

**Build Target:** The `lake` executable is linked using `LakeMain.c.o.export` ([src/stdlib.make.in:103]()).

### leanc - C Compilation Wrapper

A wrapper script (`leanc.sh`) that invokes the C compiler with appropriate flags for linking against Lean libraries.

**Key Responsibilities:**
- Setting correct include paths for Lean headers
- Linking against Lean runtime libraries (e.g., `libleanrt_initial-exec.a`)
- Managing platform-specific flags like `-shared` or `-Wl,--whole-archive`

**Sources:** [src/stdlib.make.in:12-22](), [src/stdlib.make.in:110-119]()

---

## Build Configuration System

Lean's build system uses CMake as the primary configuration layer, with extensive options for customization.

### Key CMake Options

| Option | Default | Description |
|-----------|---------|-------------|
| `CMAKE_BUILD_TYPE` | Release | Build optimization level ([src/CMakeLists.txt:71]()) |
| `USE_MIMALLOC` | ON | Use mimalloc memory allocator ([src/CMakeLists.txt:111]()) |
| `LLVM` | OFF | Enable LLVM support/backend ([src/CMakeLists.txt:82]()) |
| `MULTI_THREAD` | ON | Enable multi-threading ([src/CMakeLists.txt:78]()) |
| `WFAIL` | ON | Fail build on Lean warnings ([src/CMakeLists.txt:133]()) |

**Sources:** [src/CMakeLists.txt:69-137](), [CMakeLists.txt:9-36]()

### Version Management

Lean's version is defined in `src/CMakeLists.txt` and `stage0/src/CMakeLists.txt`:

```cmake
set(LEAN_VERSION_MAJOR 4)
set(LEAN_VERSION_MINOR 34)
set(LEAN_VERSION_PATCH 0)
```

**Sources:** [src/CMakeLists.txt:10-21](), [stage0/src/CMakeLists.txt:10-21]()

---

## Development Workflow Integration

The build system is designed to support efficient iterative development with minimal rebuild times.

### Common Build Targets

In the `src/stdlib.make.in` file, the following phony targets are defined for parallel builds:
- `Init`: Builds the foundational library.
- `Std`: Builds the standard library.
- `Lean`: Builds the compiler library.
- `Lake`: Builds the package manager.

**Sources:** [src/stdlib.make.in:51-91]()

### Incremental Build Support

1. **Lake Artifact Cache:** Enabled via `USE_LAKE_CACHE` to speed up stage 1 builds ([src/CMakeLists.txt:117]()).
2. **Trace Files:** Lake uses `.trace` files for rebuild decisions ([src/stdlib.make.in:98-107]()).
3. **Thin Archives:** On Windows, `ar rcsT` is used to preserve paths in static libraries ([src/lean.mk.in:149]()).

---

## Cross-References

- **[Multi-Stage Bootstrap](#7.1):** Detailed explanation of the `stage0`, `stage1`, and `stage2` process defined in [CMakeLists.txt:139-183]().
- **[CI/CD and Release Process](#7.2):** GitHub Actions workflows and release strategy.
- **[Lake Package Manager](#7.3):** Detailed Lake configuration and usage as defined in [src/lakefile.toml.in]().
- **[LSP Server and IDE Support](#7.4):** Language Server Protocol implementation and integration.
- **[Performance Benchmarking](#7.5):** Speedcenter and performance testing infrastructure.

---

# Page: Multi-Stage Bootstrap

# Multi-Stage Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [doc/make/msys2.md](doc/make/msys2.md)
- [doc/make/osx-10.9.md](doc/make/osx-10.9.md)
- [doc/make/ubuntu.md](doc/make/ubuntu.md)
- [script/prepare-llvm-linux.sh](script/prepare-llvm-linux.sh)
- [script/prepare-llvm-macos.sh](script/prepare-llvm-macos.sh)
- [script/prepare-llvm-mingw.sh](script/prepare-llvm-mingw.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Lean/CompactedRegion.lean](src/Lean/CompactedRegion.lean)
- [src/Lean/Runtime.lean](src/Lean/Runtime.lean)
- [src/config.h.in](src/config.h.in)
- [src/lake/Lake.lean](src/lake/Lake.lean)
- [src/lake/Lake/Util.lean](src/lake/Lake/Util.lean)
- [src/lakefile.toml.in](src/lakefile.toml.in)
- [src/lean.mk.in](src/lean.mk.in)
- [src/library/module.cpp](src/library/module.cpp)
- [src/runtime/alloc.cpp](src/runtime/alloc.cpp)
- [src/runtime/alloc.h](src/runtime/alloc.h)
- [src/runtime/buffer.h](src/runtime/buffer.h)
- [src/runtime/compact.cpp](src/runtime/compact.cpp)
- [src/runtime/compact.h](src/runtime/compact.h)
- [src/runtime/mpz.cpp](src/runtime/mpz.cpp)
- [src/runtime/mpz.h](src/runtime/mpz.h)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/stdlib.make.in](src/stdlib.make.in)
- [stage0/src/CMakeLists.txt](stage0/src/CMakeLists.txt)
- [stage0/src/lean.mk.in](stage0/src/lean.mk.in)
- [stage0/src/runtime/platform.cpp](stage0/src/runtime/platform.cpp)
- [stage0/src/shell/CMakeLists.txt](stage0/src/shell/CMakeLists.txt)
- [stage0/src/stdlib.make.in](stage0/src/stdlib.make.in)
- [stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c](stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c)
- [stage0/stdlib/Lean/Data/Position.c](stage0/stdlib/Lean/Data/Position.c)
- [stage0/stdlib/Lean/Meta/InferType.c](stage0/stdlib/Lean/Meta/InferType.c)
- [stage0/stdlib/Lean/Meta/LetToHave.c](stage0/stdlib/Lean/Meta/LetToHave.c)
- [tests/bench_build.sh](tests/bench_build.sh)
- [tests/bench_other.sh](tests/bench_other.sh)
- [tests/compile/compact_closure.lean](tests/compile/compact_closure.lean)
- [tests/compile/compact_closure.lean.no_interpret_test](tests/compile/compact_closure.lean.no_interpret_test)
- [tests/compile/compact_closure.lean.out.expected](tests/compile/compact_closure.lean.out.expected)
- [tests/compile/compact_closure_cross.lean](tests/compile/compact_closure_cross.lean)
- [tests/compile/compact_closure_cross.lean.no_interpret_test](tests/compile/compact_closure_cross.lean.no_interpret_test)
- [tests/compile/compact_closure_cross.lean.out.expected](tests/compile/compact_closure_cross.lean.out.expected)

</details>



## Purpose and Scope

This document describes Lean 4's multi-stage bootstrap process, which resolves the circular dependency inherent in a self-hosting compiler where the compiler is written in the language it compiles. The bootstrap mechanism enables Lean to compile itself through a series of progressive stages, starting from frozen C code and culminating in a verified fixed-point build.

For information about the development workflow and build system setup, see [Development Workflow (1.2)](). For details about the CI/CD pipeline that automates the bootstrap process, see [CI/CD and Release Process (7.2)]().

## Bootstrap Fundamentals

Lean 4 is a **self-hosting** compiler: its frontend and compiler are written in Lean itself. This creates a circular dependency where building Lean requires a working Lean compiler. The bootstrap process breaks this cycle by maintaining archived C code translations of the Lean compiler at a known-good revision.

The build proceeds through multiple stages, each using the compiler from the previous stage to build the current Lean source code. The process continues until reaching a fixed point where subsequent stages produce identical output.

**Sources:** [CMakeLists.txt:139-183](), [src/stdlib.make.in:31-48]()

## Stage Directory Structure

The build directory organizes compilation artifacts into distinct stages. Each stage is an independent CMake project managed by the root build.

```mermaid
graph TB
    subgraph "stage0/"
        S0Src["stage0/src/<br/>Archived C Sources"]
        S0Bin["stage0/bin/lean<br/>Bootstrap Compiler"]
    end
    
    subgraph "stage1/"
        S1Inc["stage1/include/<br/>config.h, runtime/lean.h"]
        S1Lib["stage1/lib/<br/>lean/*.olean<br/>temp/*.c, *.o<br/>libInit.a, libLean.a"]
        S1Bin["stage1/bin/<br/>lean, leanc, lake"]
    end
    
    subgraph "stage2/"
        S2Lib["stage2/lib/<br/>Same structure as stage1"]
        S2Bin["stage2/bin/<br/>lean, leanc"]
    end
    
    subgraph "stage3/"
        S3Bin["stage3/bin/lean<br/>Must equal stage2/bin/lean"]
    end
    
    S0Src --> S0Bin
    S0Bin -->|"compiles src/"| S1Lib
    S1Lib --> S1Bin
    S1Bin -->|"compiles src/"| S2Lib
    S2Lib --> S2Bin
    S2Bin -->|"compiles src/"| S3Bin
    
    S2Bin -.fixed point check.-> S3Bin
```

Each stage directory contains:
- **bin/**: Executable binaries (`lean`, `leanc`, `lake`) [src/stdlib.make.in:18-21]()
- **lib/**: Compiled libraries (`.olean` files, static/shared libraries) [src/stdlib.make.in:35-38]()
- **include/**: Header files for C++ integration [src/CMakeLists.txt:178-185]()

**Sources:** [src/CMakeLists.txt:147-153](), [src/stdlib.make.in:17-22](), [src/lakefile.toml.in:32-42]()

## Stage Descriptions

### Stage 0: Frozen Bootstrap Compiler

Stage 0 is built from **frozen C source code** located in `stage0/src/`. These sources represent a known-good translation of the Lean compiler from a previous commit. The stage 0 compiler does not depend on any local changes and serves as a stable foundation.

Key characteristics:
- Built from archived C code, not current `.lean` sources [stage0/src/CMakeLists.txt:1-9]()
- Never changes during a local build session unless manually updated.
- Configured via `stage0/src/CMakeLists.txt` with `STAGE=0` [CMakeLists.txt:148-148]()
- By default, built without githash embedding (`USE_GITHASH=OFF`) to avoid unnecessary rebuilds [CMakeLists.txt:148-148]()
- Can be viewed as equivalent to downloading a pre-built bootstrap binary.

**Sources:** [CMakeLists.txt:139-156](), [stage0/src/CMakeLists.txt:1-15]()

### Stage 1: Current Features

Stage 1 uses the stage 0 compiler to build the **current Lean source code** from `src/`. This stage incorporates all local changes and new language features. The resulting compiler understands the latest syntax and features.

Key characteristics:
- Built with `STAGE=1` and `PREV_STAGE=${CMAKE_BINARY_DIR}/stage0` [CMakeLists.txt:163-164]()
- Sufficient for testing changes on external test files.
- Built by default with `make` or `make stage1`.

Stage 1 builds use special interpreter settings to ensure consistent behavior across bootstrap steps:
- `-Dinterpreter.prefer_native=false`: Ensures new metaprogramming changes take effect immediately by interpreting them rather than using the potentially outdated native code of the previous stage [src/CMakeLists.txt:128-128]()
- `-Dpp.rawOnError=true`: Useful for developers to debug elaboration errors [src/CMakeLists.txt:130-130]()

**Sources:** [CMakeLists.txt:157-169](), [src/CMakeLists.txt:114-137]()

### Stage 2: Format Verification

Stage 2 uses the stage 1 compiler to compile the source code again. This stage is necessary when the `.olean` file format changes or when changes affect the compiler's own code generation.

Key characteristics:
- Built with `STAGE=2` and `PREV_STAGE=${CMAKE_BINARY_DIR}/stage1` [CMakeLists.txt:175-176]()
- Required for testing "meta" changes that affect code generation or binary representation.
- Excluded from the default `all` target to save time [CMakeLists.txt:181-181]()

**Sources:** [CMakeLists.txt:170-183]()

### Stage 3: Fixed Point Verification

Stage 3 uses the stage 2 compiler to compile the source code once more. The output **must be byte-for-byte identical** to stage 2, proving the build has reached a fixed point and the system is stable.

Key characteristics:
- Built with `STAGE=3` and `PREV_STAGE=${CMAKE_BINARY_DIR}/stage2` [CMakeLists.txt:189-190]()
- Sanity check for build determinism.

**Sources:** [CMakeLists.txt:184-193]()

## Build Orchestration

The root `CMakeLists.txt` orchestrates the multi-stage build using CMake's `ExternalProject_add`.

### Configuration Propagation

Build configuration propagates through stages via CMake cache variables. The root build captures variables and forwards them to stage builds.

| Variable Group | Propagation | Purpose |
|----------------|-------------|---------|
| `STAGE0_*` | Stage 0 only | Override stage 0 settings (e.g., `STAGE0_USE_GMP`) [CMakeLists.txt:18-19]() |
| `STAGE1_*` | Stage 1 only | Override stage 1 settings [CMakeLists.txt:20-21]() |
| Platform Args | All stages | Forward compiler/toolchain settings [CMakeLists.txt:34-36]() |
| Format-affecting | All stages | Forward `USE_GMP`, `CHECK_OLEAN_VERSION` [CMakeLists.txt:25-30]() |

### External Dependencies

Lean depends on several external projects that are integrated into the bootstrap process:
- **Cadical**: SAT solver used by `bitvec` and other tactics [CMakeLists.txt:67-81]()
- **Mimalloc**: Performance-oriented memory allocator [CMakeLists.txt:123-137]()
- **Leantar**: Tool for managing Lean archives [CMakeLists.txt:82-118]()

**Sources:** [CMakeLists.txt:1-137](), [CMakeLists.txt:139-193]()

## Build Process Flow

The build process involves compiling the runtime (C++), then using the previous stage's Lean compiler to build the standard library and the compiler itself.

```mermaid
graph TB
    subgraph "C++ Runtime & Logic"
        RT["src/runtime/*.cpp"]
        LIB_RT["libleanrt.a"]
        LIB_CPP["libleancpp.a"]
    end
    
    subgraph "Lean Library Build (Lake)"
        S0_LEAN["stage0/bin/lean"]
        LAKE_BUILD["lake build"]
        OLEANS["*.olean"]
        EXTRACT_C["*.c (generated)"]
    end
    
    subgraph "Final Linking"
        LEANC["leanc.sh"]
        BIN_LEAN["stage1/bin/lean"]
    end
    
    RT --> RT_COMP["C++ Compiler"]
    RT_COMP --> LIB_RT
    RT_COMP --> LIB_CPP
    
    S0_LEAN --> LAKE_BUILD
    LAKE_BUILD --> OLEANS
    OLEANS --> EXTRACT_C
    
    EXTRACT_C --> LEANC
    LIB_RT --> LEANC
    LIB_CPP --> LEANC
    LEANC --> BIN_LEAN
```

### Library Build (Lake)

When `USE_LAKE=ON` (default), the bootstrap uses Lake to build the Lean libraries (`Init`, `Std`, `Lean`, `Lake`).

- **lakefile.toml**: Configures how Lean libraries are built during bootstrap [src/lakefile.toml.in:1-104]()
- **Plugin Loading**: Lake loads the previous stage's shared library as a plugin to prevent ABI breakages during bootstrap [src/lakefile.toml.in:82-84]()
- **Parallelism**: Lake handles parallelization of `.olean` and `.c` generation [src/stdlib.make.in:56-58]()

**Sources:** [src/lakefile.toml.in:1-104](), [src/stdlib.make.in:53-60]()

### Native Object Generation

The process of converting Lean source to a binary executable follows this path:
1. `lean` compiles `.lean` to `.olean` and `.c` [src/lean.mk.in:74-81]()
2. `leanc` (a wrapper around a C compiler) compiles `.c` to `.o` [src/lean.mk.in:100-108]()
3. The objects are archived into static libraries (e.g., `libLean.a`) [src/lean.mk.in:152-158]()
4. Executables are linked against these libraries and the C++ runtime [src/stdlib.make.in:123-149]()

**Sources:** [src/lean.mk.in:74-158](), [src/stdlib.make.in:123-150]()

## Runtime and Compact Regions

Lean's runtime supports **Compacted Regions**, which are used to serialize the environment and objects into `.olean` files.

- **Compactor**: The `object_compactor` class manages the layout of objects in a contiguous memory region [src/runtime/compact.cpp:137-151]()
- **Deduplication**: Uses a `max_sharing_table` to perform structural deduplication during compaction [src/runtime/compact.cpp:64-69]()
- **Memory Mapping**: `.olean` files are designed to be memory-mapped (`mmap`) for efficient loading [src/library/module.cpp:107-142]()
- **Githash Validation**: The runtime validates that `.olean` files were built with a compatible githash [src/library/module.cpp:128-130]()

**Sources:** [src/runtime/compact.cpp:137-188](), [src/library/module.cpp:107-144]()

## Summary of Stage 0 Update

Stage 0 is updated by copying the generated C files from a successful Stage 1 build back into the `stage0/src` directory. This is typically done by the CI when a PR is merged or manually by developers when changing the compiler's core logic.

- **update-stage0**: Target that performs the copy [CMakeLists.txt:140-146]()
- **C_ONLY**: Stage 0 build is configured with `C_ONLY=1`, meaning it only compiles the pre-generated C files and does not attempt to run `lean` to build libraries [src/stdlib.make.in:46-48]()

**Sources:** [CMakeLists.txt:139-156](), [src/stdlib.make.in:46-48]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release-highlights/SKILL.md](.claude/skills/release-highlights/SKILL.md)
- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/actionlint.yml](.github/workflows/actionlint.yml)
- [.github/workflows/adaptation-pr.yml](.github/workflows/adaptation-pr.yml)
- [.github/workflows/awaiting-manual.yml](.github/workflows/awaiting-manual.yml)
- [.github/workflows/awaiting-mathlib.yml](.github/workflows/awaiting-mathlib.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/build-template.yml](.github/workflows/build-template.yml)
- [.github/workflows/check-stage0.yml](.github/workflows/check-stage0.yml)
- [.github/workflows/check-stdlib-flags.yml](.github/workflows/check-stdlib-flags.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/grove.yml](.github/workflows/grove.yml)
- [.github/workflows/labels-from-comments.yml](.github/workflows/labels-from-comments.yml)
- [.github/workflows/pr-body.yml](.github/workflows/pr-body.yml)
- [.github/workflows/pr-release.yml](.github/workflows/pr-release.yml)
- [.github/workflows/pr-title.yml](.github/workflows/pr-title.yml)
- [.github/workflows/restart-on-label.yml](.github/workflows/restart-on-label.yml)
- [.github/workflows/update-stage0.yml](.github/workflows/update-stage0.yml)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/dev/bootstrap.md](doc/dev/bootstrap.md)
- [doc/dev/commit_convention.md](doc/dev/commit_convention.md)
- [doc/dev/index.md](doc/dev/index.md)
- [doc/dev/release.md](doc/dev/release.md)
- [doc/make/index.md](doc/make/index.md)
- [doc/std/grove/.gitignore](doc/std/grove/.gitignore)
- [doc/std/grove/GroveStdlib/Generated.lean](doc/std/grove/GroveStdlib/Generated.lean)
- [doc/std/grove/GroveStdlib/Generated/associative-all-operations-covered.lean](doc/std/grove/GroveStdlib/Generated/associative-all-operations-covered.lean)
- [doc/std/grove/GroveStdlib/Generated/associative-create-then-query.lean](doc/std/grove/GroveStdlib/Generated/associative-create-then-query.lean)
- [doc/std/grove/GroveStdlib/Generated/associative-creation-operations.lean](doc/std/grove/GroveStdlib/Generated/associative-creation-operations.lean)
- [doc/std/grove/GroveStdlib/Generated/associative-modification-operations.lean](doc/std/grove/GroveStdlib/Generated/associative-modification-operations.lean)
- [doc/std/grove/GroveStdlib/Generated/associative-query-operations.lean](doc/std/grove/GroveStdlib/Generated/associative-query-operations.lean)
- [doc/std/grove/GroveStdlib/Generated/slice-producing.lean](doc/std/grove/GroveStdlib/Generated/slice-producing.lean)
- [doc/std/grove/GroveStdlib/Std.lean](doc/std/grove/GroveStdlib/Std.lean)
- [doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations.lean](doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations.lean)
- [doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/BasicTypes.lean](doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/BasicTypes.lean)
- [doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/Containers.lean](doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/Containers.lean)
- [doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/Numbers.lean](doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/Numbers.lean)
- [doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/StringsAndFormatting.lean](doc/std/grove/GroveStdlib/Std/CoreTypesAndOperations/StringsAndFormatting.lean)
- [doc/std/grove/GroveStdlib/Std/LanguageConstructs.lean](doc/std/grove/GroveStdlib/Std/LanguageConstructs.lean)
- [doc/std/grove/Main.lean](doc/std/grove/Main.lean)
- [doc/std/grove/README.md](doc/std/grove/README.md)
- [doc/std/grove/grove-local.sh](doc/std/grove/grove-local.sh)
- [doc/std/grove/lake-manifest.json](doc/std/grove/lake-manifest.json)
- [doc/std/grove/lakefile.toml](doc/std/grove/lakefile.toml)
- [doc/std/grove/lean-toolchain](doc/std/grove/lean-toolchain)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [script/junit_embed_output.py](script/junit_embed_output.py)
- [script/release/.gitignore](script/release/.gitignore)
- [script/release/checklist.py](script/release/checklist.py)
- [script/release/pyproject.toml](script/release/pyproject.toml)
- [script/release/release_notes.py](script/release/release_notes.py)
- [script/release/repos.py](script/release/repos.py)
- [script/release/util.py](script/release/util.py)
- [src/stdlib_flags.h](src/stdlib_flags.h)
- [tests/bench/Makefile](tests/bench/Makefile)
- [tests/bench/README.md](tests/bench/README.md)
- [tests/bench/binarytrees5_multicore.ml](tests/bench/binarytrees5_multicore.ml)
- [tests/bench/flake.lock](tests/bench/flake.lock)
- [tests/bench/flake.nix](tests/bench/flake.nix)
- [tests/bench/ocaml-gc.py](tests/bench/ocaml-gc.py)
- [tests/bench/report.py](tests/bench/report.py)

</details>



This document describes the continuous integration, continuous deployment, and release infrastructure for the Lean 4 compiler. It covers the GitHub Actions workflows that build, test, and release Lean across multiple platforms, as well as the automated stage0 update process.

For information about the multi-stage bootstrap process itself, see [Multi-Stage Bootstrap](#7.1). For information about Lake as a build tool, see [Lake Package Manager](#7.3).

## Overview

The Lean 4 CI/CD system is built on GitHub Actions and orchestrates:
- Multi-platform builds (Linux x64/ARM, macOS x64/ARM, Windows)
- Automated testing across all platforms
- Nightly releases published to `leanprover/lean4-nightly`
- Official releases triggered by semantic version tags
- Automatic stage0 compiler updates when the standard library format changes
- PR-specific releases for downstream integration testing via `lean4-pr-releases`

The system uses a **check level** mechanism (0-3) to control which configurations run for different types of commits, balancing thoroughness with CI resource usage.

## CI Workflow Architecture

The Lean 4 CI system consists of several primary workflows that work together to provide comprehensive build, test, and release automation:

### Primary CI Workflow

The main CI workflow is defined in [.github/workflows/ci.yml:1-11]() and orchestrates the core build and release pipeline. It is triggered by pushes to master, tags, pull requests, merge groups, and a daily schedule at 7AM CET [.github/workflows/ci.yml:2-11]().

**CI Workflow Jobs and Data Flow**

```mermaid
graph TB
    Trigger["Workflow Triggers<br/>- Push to master<br/>- PR events<br/>- Tags (v*)<br/>- Schedule (daily 7AM CET)<br/>- Manual dispatch"]
    
    Configure["configure job<br/>Determines:<br/>- Build matrix<br/>- Check level (0-3)<br/>- Release type<br/>- Version info"]
    
    Build["build job<br/>Uses: build-template.yml<br/>Matrix execution"]
    
    BuildSecondary["build-secondary job<br/>Secondary builds<br/>(not blocking)"]
    
    AllDone["all-done job<br/>Aggregates results<br/>Reports failures"]
    
    Release["release job<br/>Creates GitHub release<br/>Uploads artifacts"]
    
    ReleaseNightly["release-nightly job<br/>Tags nightly version<br/>Pushes to lean4-nightly"]
    
    Trigger --> Configure
    Configure --> Build
    Configure --> BuildSecondary
    Build --> AllDone
    Build --> Release
    Configure --> ReleaseNightly
    Build --> ReleaseNightly
    
    Release -.if tag.-> UpdateIndex["Update<br/>release-index"]
    ReleaseNightly --> UpdateMathlib["Update<br/>mathlib4-nightly-testing"]
```

Sources: [.github/workflows/ci.yml:1-502]()

### PR Release Workflow

The PR release workflow [.github/workflows/pr-release.yml:13-18]() provides per-PR toolchains for testing downstream projects. It runs via `workflow_run` trigger after the main CI completes on PRs [.github/workflows/pr-release.yml:16-18]().

**PR Release Workflow Architecture**

```mermaid
graph TB
    CIComplete["CI workflow completes<br/>on pull_request"]
    
    Retrieve["Retrieve workflow info<br/>Extract PR number & SHA"]
    
    Download["Download build artifacts<br/>Pattern: build-.*"]
    
    Verify["Verify artifacts exist<br/>Check artifacts/*/*"]
    
    PushTags["Push tags to lean4-pr-releases<br/>- pr-release-NNNN<br/>- pr-release-NNNN-SHORTSHA"]
    
    DeleteReleases["Delete existing releases<br/>gh release delete"]
    
    CreateReleases["Create releases<br/>gh release create<br/>Both tag formats"]
    
    ReportStatus["Report commit status<br/>Context: 'PR toolchain'"]
    
    CIComplete --> Retrieve
    Retrieve --> Download
    Download --> Verify
    Verify --> PushTags
    PushTags --> DeleteReleases
    DeleteReleases --> CreateReleases
    CreateReleases --> ReportStatus
```

Sources: [.github/workflows/pr-release.yml:1-140]()

### Check Levels

The `configure` job determines a **check level** that controls the breadth of testing. The logic evaluates the repository, event type, and PR labels to output a dynamic matrix [.github/workflows/ci.yml:29-47]().

| Level | Condition | Builds Enabled |
|-------|-----------|----------------|
| 0 | Standard PR without labels | Minimal: Linux Lake only |
| 1 | PR with `merge-ci` label, merge queue, master commits | Core platforms: Linux, fast builds |
| 2 | Nightly scheduled runs | All platforms including sanitizers |
| 3 | PR with `release-ci` label, official releases | Full matrix with all configurations |

Sources: [.github/workflows/ci.yml:157-185]()

## Build Matrix Configuration

The build matrix is dynamically generated in JavaScript within the `configure` job. Each matrix entry specifies the OS, build type, and whether testing is enabled.

### Build Template Workflow

Each matrix entry invokes [.github/workflows/build-template.yml:4-26](), which performs the heavy lifting:

1.  **Environment Setup**: Installs Nix (Linux), MSYS2 (Windows), or Brew (macOS) [.github/workflows/build-template.yml:54-69]().
2.  **Checkout**: Fetches source code. If it's a PR, it fetches relevant CI files from the merge commit to ensure CI changes on master are reflected [.github/workflows/build-template.yml:81-85]().
3.  **Target Determination**: Sets `TARGET_STAGE` to `stage2` if `src/stdlib_flags.h` and `stage0/src/stdlib_flags.h` differ; otherwise `stage1` [.github/workflows/build-template.yml:122-129]().
4.  **CMake Configuration**: Configures the build using presets and options like `-DLEAN_HEADER_SNAPSHOTS=ON` [.github/workflows/build-template.yml:130-167]().
5.  **Build and Test**: Runs `make stage1-configure`, `make stage1`, and `ctest` [.github/workflows/build-template.yml:168-230]().

Sources: [.github/workflows/build-template.yml:1-277]()

## Release Process

Lean 4 has two types of releases: **nightly releases** (automated daily) and **official releases** (triggered by version tags).

### Official Release Workflow

Official releases are triggered when a tag matching the SemVer regex is pushed to the `leanprover/lean4` repository [.github/workflows/ci.yml:97-126](). The CI validates that the version in `src/CMakeLists.txt` matches the tag [.github/workflows/ci.yml:135-154]().

**Version Variables in Code**
The version is controlled by `LEAN_VERSION_MAJOR`, `LEAN_VERSION_MINOR`, and `LEAN_VERSION_PATCH` in `src/CMakeLists.txt` [src/CMakeLists.txt:12-27]().

### Nightly Release Workflow

Nightly releases occur daily via the `schedule` trigger [.github/workflows/ci.yml:10-11](). The workflow:
1.  Generates a tag like `nightly-YYYY-MM-DD` [.github/workflows/ci.yml:63]().
2.  Checks if the tag already exists to handle revisions (e.g., `nightly-YYYY-MM-DD-rev1`) [.github/workflows/ci.yml:65-70]().
3.  Pushes the tag to the `lean4-nightly` repository [.github/workflows/ci.yml:59]().
4.  Creates a GitHub release with artifacts and a changelog [.github/workflows/ci.yml:452-502]().

Sources: [.github/workflows/ci.yml:54-94](), [.github/workflows/ci.yml:452-502]()

## Stage0 Update Process

The stage0 compiler is automatically updated when the standard library format changes, indicated by differences in `stdlib_flags.h`.

### Update Workflow

The [.github/workflows/update-stage0.yml:1-7]() workflow automates this cycle:
1.  **Check**: It diffs `src/stdlib_flags.h` and `stage0/src/stdlib_flags.h` [.github/workflows/update-stage0.yml:43]().
2.  **Build**: If they differ, it configures a release build using the `oldGlibc` Nix shell to ensure portability [.github/workflows/update-stage0.yml:25, 82-90]().
3.  **Update**: Runs `make update-stage0-commit` [.github/workflows/update-stage0.yml:93]().
4.  **Push**: Pushes the new stage0 binaries and source to master using a deploy key [.github/workflows/update-stage0.yml:36, 101]().

Sources: [.github/workflows/update-stage0.yml:1-102](), [src/stdlib_flags.h:1-35]()

## Testing Strategy

The CI runs comprehensive tests via `ctest`. The test suite includes:
-   **Core Tests**: Validating the kernel and elaborator.
-   **Lake Tests**: Ensuring the build system functions correctly.
-   **Rebootstrap Check**: Building stage 2 to ensure the compiler can build itself [.github/workflows/build-template.yml:122-129]().
-   **Grove Documentation**: The `grove.yml` workflow builds documentation for PRs with the `grove` label, deploying previews to Netlify [.github/workflows/grove.yml:1-164]().

### Artifact Generation

Release artifacts are created during the build template's "Pack" phase. For official/nightly releases, high-compression (`zstd -19`) is used for `tar.zst` files and `zip` archives are generated [.github/workflows/build-template.yml:206-220]().

Sources: [.github/workflows/build-template.yml:206-220](), [.github/workflows/grove.yml:1-164]()

## Integration and Downstream Support

### PR Toolchains
Downstream projects like Mathlib and Batteries can test against Lean PRs. The `pr-release.yml` workflow creates toolchains that can be used in `lean-toolchain` files as `leanprover/lean4-pr-releases:pr-release-NNNN` [.github/workflows/pr-release.yml:76-86]().

### Grove Documentation
The `Grove` system (defined in `grove.yml`) automates the generation of verified documentation for the standard library and core modules, providing preview links on PRs [.github/workflows/grove.yml:150-164]().

Sources: [.github/workflows/pr-release.yml:76-86](), [.github/workflows/grove.yml:150-164]()

---

# Page: Lake Package Manager

# Lake Package Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Data/Json/Parser.lean](src/Lean/Data/Json/Parser.lean)
- [src/Lean/DocString/Links.lean](src/Lean/DocString/Links.lean)
- [src/Lean/ErrorExplanation.lean](src/Lean/ErrorExplanation.lean)
- [src/Lean/Server/FileWorker/ExampleHover.lean](src/Lean/Server/FileWorker/ExampleHover.lean)
- [src/Std/Internal/Parsec.lean](src/Std/Internal/Parsec.lean)
- [src/Std/Internal/Parsec/Basic.lean](src/Std/Internal/Parsec/Basic.lean)
- [src/Std/Internal/Parsec/ByteArray.lean](src/Std/Internal/Parsec/ByteArray.lean)
- [src/Std/Internal/Parsec/String.lean](src/Std/Internal/Parsec/String.lean)
- [src/lake/Lake/Build/Actions.lean](src/lake/Lake/Build/Actions.lean)
- [src/lake/Lake/Build/Common.lean](src/lake/Lake/Build/Common.lean)
- [src/lake/Lake/Build/Context.lean](src/lake/Lake/Build/Context.lean)
- [src/lake/Lake/Build/Executable.lean](src/lake/Lake/Build/Executable.lean)
- [src/lake/Lake/Build/Facets.lean](src/lake/Lake/Build/Facets.lean)
- [src/lake/Lake/Build/Fetch.lean](src/lake/Lake/Build/Fetch.lean)
- [src/lake/Lake/Build/Info.lean](src/lake/Lake/Build/Info.lean)
- [src/lake/Lake/Build/Infos.lean](src/lake/Lake/Build/Infos.lean)
- [src/lake/Lake/Build/Job.lean](src/lake/Lake/Build/Job.lean)
- [src/lake/Lake/Build/Job/Basic.lean](src/lake/Lake/Build/Job/Basic.lean)
- [src/lake/Lake/Build/Job/Monad.lean](src/lake/Lake/Build/Job/Monad.lean)
- [src/lake/Lake/Build/Job/Register.lean](src/lake/Lake/Build/Job/Register.lean)
- [src/lake/Lake/Build/Library.lean](src/lake/Lake/Build/Library.lean)
- [src/lake/Lake/Build/Module.lean](src/lake/Lake/Build/Module.lean)
- [src/lake/Lake/Build/ModuleArtifacts.lean](src/lake/Lake/Build/ModuleArtifacts.lean)
- [src/lake/Lake/Build/Package.lean](src/lake/Lake/Build/Package.lean)
- [src/lake/Lake/Build/Run.lean](src/lake/Lake/Build/Run.lean)
- [src/lake/Lake/Build/Trace.lean](src/lake/Lake/Build/Trace.lean)
- [src/lake/Lake/CLI/Help.lean](src/lake/Lake/CLI/Help.lean)
- [src/lake/Lake/CLI/Init.lean](src/lake/Lake/CLI/Init.lean)
- [src/lake/Lake/CLI/Main.lean](src/lake/Lake/CLI/Main.lean)
- [src/lake/Lake/CLI/Serve.lean](src/lake/Lake/CLI/Serve.lean)
- [src/lake/Lake/CLI/Translate/Lean.lean](src/lake/Lake/CLI/Translate/Lean.lean)
- [src/lake/Lake/CLI/Translate/Toml.lean](src/lake/Lake/CLI/Translate/Toml.lean)
- [src/lake/Lake/Config/Artifact.lean](src/lake/Lake/Config/Artifact.lean)
- [src/lake/Lake/Config/Cache.lean](src/lake/Lake/Config/Cache.lean)
- [src/lake/Lake/Config/Dependency.lean](src/lake/Lake/Config/Dependency.lean)
- [src/lake/Lake/Config/Env.lean](src/lake/Lake/Config/Env.lean)
- [src/lake/Lake/Config/InstallPath.lean](src/lake/Lake/Config/InstallPath.lean)
- [src/lake/Lake/Config/LakeConfig.lean](src/lake/Lake/Config/LakeConfig.lean)
- [src/lake/Lake/Config/LeanConfig.lean](src/lake/Lake/Config/LeanConfig.lean)
- [src/lake/Lake/Config/LeanExe.lean](src/lake/Lake/Config/LeanExe.lean)
- [src/lake/Lake/Config/LeanExeConfig.lean](src/lake/Lake/Config/LeanExeConfig.lean)
- [src/lake/Lake/Config/LeanLib.lean](src/lake/Lake/Config/LeanLib.lean)
- [src/lake/Lake/Config/LeanLibConfig.lean](src/lake/Lake/Config/LeanLibConfig.lean)
- [src/lake/Lake/Config/Meta.lean](src/lake/Lake/Config/Meta.lean)
- [src/lake/Lake/Config/Module.lean](src/lake/Lake/Config/Module.lean)
- [src/lake/Lake/Config/Monad.lean](src/lake/Lake/Config/Monad.lean)
- [src/lake/Lake/Config/Package.lean](src/lake/Lake/Config/Package.lean)
- [src/lake/Lake/Config/Workspace.lean](src/lake/Lake/Config/Workspace.lean)
- [src/lake/Lake/DSL.lean](src/lake/Lake/DSL.lean)
- [src/lake/Lake/DSL/Attributes.lean](src/lake/Lake/DSL/Attributes.lean)
- [src/lake/Lake/DSL/AttributesCore.lean](src/lake/Lake/DSL/AttributesCore.lean)
- [src/lake/Lake/DSL/Config.lean](src/lake/Lake/DSL/Config.lean)
- [src/lake/Lake/DSL/DeclUtil.lean](src/lake/Lake/DSL/DeclUtil.lean)
- [src/lake/Lake/DSL/Extensions.lean](src/lake/Lake/DSL/Extensions.lean)
- [src/lake/Lake/DSL/Meta.lean](src/lake/Lake/DSL/Meta.lean)
- [src/lake/Lake/DSL/Package.lean](src/lake/Lake/DSL/Package.lean)
- [src/lake/Lake/DSL/Require.lean](src/lake/Lake/DSL/Require.lean)
- [src/lake/Lake/DSL/Script.lean](src/lake/Lake/DSL/Script.lean)
- [src/lake/Lake/DSL/Syntax.lean](src/lake/Lake/DSL/Syntax.lean)
- [src/lake/Lake/DSL/Targets.lean](src/lake/Lake/DSL/Targets.lean)
- [src/lake/Lake/DSL/VerLit.lean](src/lake/Lake/DSL/VerLit.lean)
- [src/lake/Lake/Load/Config.lean](src/lake/Lake/Load/Config.lean)
- [src/lake/Lake/Load/Manifest.lean](src/lake/Lake/Load/Manifest.lean)
- [src/lake/Lake/Load/Materialize.lean](src/lake/Lake/Load/Materialize.lean)
- [src/lake/Lake/Load/Package.lean](src/lake/Lake/Load/Package.lean)
- [src/lake/Lake/Load/Resolve.lean](src/lake/Lake/Load/Resolve.lean)
- [src/lake/Lake/Load/Toml.lean](src/lake/Lake/Load/Toml.lean)
- [src/lake/Lake/Load/Workspace.lean](src/lake/Lake/Load/Workspace.lean)
- [src/lake/Lake/Toml/Data/DateTime.lean](src/lake/Lake/Toml/Data/DateTime.lean)
- [src/lake/Lake/Toml/Decode.lean](src/lake/Lake/Toml/Decode.lean)
- [src/lake/Lake/Toml/Elab/Value.lean](src/lake/Lake/Toml/Elab/Value.lean)
- [src/lake/Lake/Util/Cli.lean](src/lake/Lake/Util/Cli.lean)
- [src/lake/Lake/Util/Date.lean](src/lake/Lake/Util/Date.lean)
- [src/lake/Lake/Util/EStateT.lean](src/lake/Lake/Util/EStateT.lean)
- [src/lake/Lake/Util/Git.lean](src/lake/Lake/Util/Git.lean)
- [src/lake/Lake/Util/Lift.lean](src/lake/Lake/Util/Lift.lean)
- [src/lake/Lake/Util/Log.lean](src/lake/Lake/Util/Log.lean)
- [src/lake/Lake/Util/MainM.lean](src/lake/Lake/Util/MainM.lean)
- [src/lake/Lake/Util/OpaqueType.lean](src/lake/Lake/Util/OpaqueType.lean)
- [src/lake/Lake/Util/String.lean](src/lake/Lake/Util/String.lean)
- [src/lake/Lake/Util/Version.lean](src/lake/Lake/Util/Version.lean)
- [src/lake/README.md](src/lake/README.md)
- [tests/lake/tests/cache/online-test.sh](tests/lake/tests/cache/online-test.sh)
- [tests/lake/tests/cache/test.sh](tests/lake/tests/cache/test.sh)
- [tests/lake/tests/init/.gitignore](tests/lake/tests/init/.gitignore)
- [tests/lake/tests/init/clean.sh](tests/lake/tests/init/clean.sh)
- [tests/lake/tests/init/online-test.sh](tests/lake/tests/init/online-test.sh)
- [tests/lake/tests/init/test.sh](tests/lake/tests/init/test.sh)
- [tests/lake/tests/query/pretty.lean](tests/lake/tests/query/pretty.lean)
- [tests/lake/tests/toolchain/test.sh](tests/lake/tests/toolchain/test.sh)

</details>



## Purpose and Scope

This document describes Lake (Lean Make), the build system and package manager for Lean 4. Lake provides declarative package configuration, dependency management, incremental build execution, and tight integration with the Lean compiler. It is responsible for orchestrating the compilation of Lean source files into `.olean` files, C code, and native binaries.

For information about how Lake integrates into the multi-stage bootstrap process, see [Multi-Stage Bootstrap](#7.1). For details on the LSP server and IDE integration, see [LSP Server and IDE Support](#7.4).

## Overview

Lake is written in Lean and conventionally configured via a `lakefile` (in Lean or TOML format) [README.md:1-6](). It serves three primary functions:

1.  **Package Manager**: Resolves and downloads external dependencies from Git repositories or local paths [README.md:141-147]().
2.  **Build System**: Manages incremental compilation of Lean modules, libraries, and executables [README.md:150-153]().
3.  **Artifact Cache Manager**: Integrates with services like Reservoir or GitHub Releases to fetch pre-built binaries [Lake/Build/Package.lean:49-54]().

Sources: [README.md:1-26](), [README.md:141-153](), [Lake/Build/Package.lean:49-54]()

## System Architecture

The following diagram bridges the CLI user interface to the internal build orchestration entities.

### CLI to Build Entity Mapping
```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["Main.lean<br/>Lake CLI"]
        Opts["LakeOptions<br/>Global CLI state"]
    end
    
    subgraph "Configuration Layer"
        WS["Workspace<br/>Root package + deps"]
        Pkg["Package<br/>Unit of distribution"]
        Mod["Module<br/>Lean source file"]
    end
    
    subgraph "Build Engine"
        Job["Job α<br/>Asynchronous build task"]
        FetchM["FetchM α<br/>Target retrieval monad"]
        BuildTrace["BuildTrace<br/>Content hash + MTime"]
    end

    CLI --> Opts
    Opts --> WS
    WS --> Pkg
    Pkg --> Mod
    Mod --> FetchM
    FetchM --> Job
    Job --> BuildTrace
```
Sources: [Lake/CLI/Main.lean:42-83](), [Lake/Config/Workspace.lean:37-59](), [Lake/Config/Package.lean:28-85](), [Lake/Config/Module.lean:15-18](), [Lake/Build/Job/Monad.lean:23-28]()

## Core Implementation Details

### Build Job Orchestration
Lake uses an asynchronous `Job` abstraction to manage build tasks. A `Job` represents a value produced by a build that may be currently executing [Lake/Build/Job/Monad.lean:23-28]().

*   **`FetchM`**: The monad used to retrieve targets. It provides access to the build context and target configurations [Lake/Build/Context.lean:24-30]().
*   **Trace System**: Lake tracks build state using `.trace` files. These store `BuildMetadata`, including dependency hashes, input/output mappings, and logs [Lake/Build/Common.lean:57-64]().
*   **Hash Trust**: By default, Lake trusts `.hash` files to avoid re-hashing large files unless `--rehash` is specified [Lake/CLI/Main.lean:58]().

### Build Trace Data Flow
```mermaid
graph LR
    subgraph "Input State"
        Src[".lean source"]
        Deps["Dependency Traces"]
    end

    subgraph "Lake Logic"
        Check["buildUnlessUpToDate?"]
        Meta["BuildMetadata"]
    end

    subgraph "Output State"
        Olean[".olean"]
        Trace[".trace file"]
    end

    Src --> Check
    Deps --> Check
    Check -- "rebuild" --> Meta
    Meta --> Olean
    Meta --> Trace
```
Sources: [Lake/Build/Common.lean:146-151](), [Lake/Build/Common.lean:162-175]()

## Module Build Process

Building a Lean module involves several facets, primarily `leanArts` (the `.olean`, `.ilean`, and `.c` files) [Lake/CLI/Help.lean:141-144]().

1.  **Header Parsing**: `Module.recFetchInput` parses imports from the Lean source [Lake/Build/Module.lean:30-38]().
2.  **Dependency Resolution**: Direct and transitive imports are computed and sorted [Lake/Build/Module.lean:55-59](), [Lake/Build/Module.lean:103-105]().
3.  **Compilation**: `compileLeanModule` invokes the `lean` executable with the calculated `LEAN_PATH` [Lake/Build/Actions.lean:28-36]().

### Module Build Facets
| Facet | Implementation Function | Output |
| :--- | :--- | :--- |
| `input` | `Module.recFetchInput` | Source path + imports [Lake/Build/Module.lean:30-38]() |
| `lean` | `Module.leanFacetConfig` | Path to `.lean` file [Lake/Build/Module.lean:45-48]() |
| `olean` | `Module.oleanFile` | Compiled binary blob [Lake/Config/Module.lean:101-102]() |
| `c` | `Module.cFile` | Generated C code [Lake/Config/Module.lean:131-132]() |

Sources: [Lake/Build/Module.lean:30-105](), [Lake/Config/Module.lean:101-132]()

## Artifact Caching

Lake supports fetching pre-built artifacts from external caches to speed up builds.

*   **Reservoir**: The default package registry for Lean. Lake can fetch "barrels" (build archives) for specific toolchains [Lake/Build/Package.lean:53-54]().
*   **GitHub Releases**: Packages can be configured to prefer releases, fetching archives from a specified `releaseRepo` [Lake/Build/Package.lean:50-51]().
*   **`CacheMap`**: A local mapping of input hashes to output artifact content hashes, stored in `.lake/cache` [Lake/Config/Cache.lean:30-40]().

### Cache Resolution Logic
```mermaid
graph TD
    subgraph "Lake Cache System"
        Fetch["Package.maybeFetchBuildCache"]
        CheckEnv["getTryCache"]
        CheckDir["buildDir.pathExists"]
    end

    subgraph "Sources"
        Res["Reservoir Barrel"]
        GH["GitHub Release"]
    end

    Fetch --> CheckEnv
    CheckEnv -- "true" --> CheckDir
    CheckDir -- "false" --> Res
    CheckDir -- "false" --> GH
```
Sources: [Lake/Build/Package.lean:60-71](), [Lake/Config/Cache.lean:121-128]()

## Configuration DSL

Lake provides a DSL for defining package structures in `lakefile.lean`.

*   **`package`**: Defines metadata like `name`, `version`, and global build options [Lake/Config/Package.lean:28-43]().
*   **`lean_lib`**: Defines a library of modules with specific `roots` and `globs` [Lake/Config/LeanLib.lean:15-20]().
*   **`lean_exe`**: Defines an executable target with a `root` module [Lake/Config/LeanExe.lean:13-17]().
*   **`require`**: Declares a dependency on another package via Git or a local path [Lake/DSL/Require.lean:12-18]().

### Template Support
`lake init` and `lake new` support templates (`std`, `exe`, `lib`, `math`) to generate boilerplate configurations in either Lean or TOML [Lake/CLI/Help.lean:80-93]().

Sources: [Lake/Config/Package.lean:28-43](), [Lake/Config/LeanLib.lean:15-20](), [Lake/CLI/Init.lean:55-81]()

## CLI Commands

The `lake` CLI provides commands for the full development lifecycle:

| Command | Purpose | Source |
| :--- | :--- | :--- |
| `build` | Builds specified targets (libraries, executables, modules) | [Lake/CLI/Help.lean:114-115]() |
| `update` | Updates dependencies and saves them to the manifest | [Lake/CLI/Help.lean:35]() |
| `exe` | Builds and runs a Lean executable | [Lake/CLI/Help.lean:25]() |
| `cache` | Manages the local artifact cache (get/put) | [Lake/CLI/Help.lean:39]() |
| `serve` | Starts the Lean language server in the Lake context | [Lake/CLI/Help.lean:44]() |

Sources: [Lake/CLI/Help.lean:20-45]()

## Build Performance and Parallelism

Lake optimizes build performance through:
*   **Parallelism**: `Job.async` allows independent targets (e.g., modules with no mutual imports) to be built concurrently [Lake/Build/Job/Monad.lean:23-28]().
*   **Response Files**: On platforms with command-line length limits (Windows, or large projects on Linux/macOS), Lake uses `.rsp` files to pass arguments to the compiler [Lake/Build/Actions.lean:111-126]().
*   **Cloud Artifacts**: Automatic downloading of pre-built modules for standard libraries and community packages [Lake/Build/Package.lean:83-93]().

Sources: [Lake/Build/Actions.lean:111-126](), [Lake/Build/Package.lean:83-93]()

---

# Page: LSP Server and IDE Support

# LSP Server and IDE Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/benchReelabRss.lean](script/benchReelabRss.lean)
- [script/benchReelabWatchdogRss.lean](script/benchReelabWatchdogRss.lean)
- [src/Init/Grind/Annotated.lean](src/Init/Grind/Annotated.lean)
- [src/Init/Task.lean](src/Init/Task.lean)
- [src/Lean/Data/FuzzyMatching.lean](src/Lean/Data/FuzzyMatching.lean)
- [src/Lean/Data/JsonRpc.lean](src/Lean/Data/JsonRpc.lean)
- [src/Lean/Data/Lsp/Capabilities.lean](src/Lean/Data/Lsp/Capabilities.lean)
- [src/Lean/Data/Lsp/Communication.lean](src/Lean/Data/Lsp/Communication.lean)
- [src/Lean/Data/Lsp/Diagnostics.lean](src/Lean/Data/Lsp/Diagnostics.lean)
- [src/Lean/Data/Lsp/Extra.lean](src/Lean/Data/Lsp/Extra.lean)
- [src/Lean/Data/Lsp/Internal.lean](src/Lean/Data/Lsp/Internal.lean)
- [src/Lean/Data/Lsp/Ipc.lean](src/Lean/Data/Lsp/Ipc.lean)
- [src/Lean/Data/Lsp/LanguageFeatures.lean](src/Lean/Data/Lsp/LanguageFeatures.lean)
- [src/Lean/Data/Lsp/Utf16.lean](src/Lean/Data/Lsp/Utf16.lean)
- [src/Lean/Data/Position.lean](src/Lean/Data/Position.lean)
- [src/Lean/Elab/DocString/Builtin/Postponed.lean](src/Lean/Elab/DocString/Builtin/Postponed.lean)
- [src/Lean/Elab/DocString/Builtin/Scopes.lean](src/Lean/Elab/DocString/Builtin/Scopes.lean)
- [src/Lean/Elab/Import.lean](src/Lean/Elab/Import.lean)
- [src/Lean/Elab/InfoTree/InlayHints.lean](src/Lean/Elab/InfoTree/InlayHints.lean)
- [src/Lean/Elab/InfoTree/Main.lean](src/Lean/Elab/InfoTree/Main.lean)
- [src/Lean/Elab/InfoTree/Types.lean](src/Lean/Elab/InfoTree/Types.lean)
- [src/Lean/Elab/Parallel.lean](src/Lean/Elab/Parallel.lean)
- [src/Lean/Elab/ParseImportsFast.lean](src/Lean/Elab/ParseImportsFast.lean)
- [src/Lean/Elab/Tactic/Grind/Annotated.lean](src/Lean/Elab/Tactic/Grind/Annotated.lean)
- [src/Lean/Exception.lean](src/Lean/Exception.lean)
- [src/Lean/LibrarySuggestions/Basic.lean](src/Lean/LibrarySuggestions/Basic.lean)
- [src/Lean/LibrarySuggestions/Default.lean](src/Lean/LibrarySuggestions/Default.lean)
- [src/Lean/Log.lean](src/Lean/Log.lean)
- [src/Lean/Message.lean](src/Lean/Message.lean)
- [src/Lean/Meta/Hint.lean](src/Lean/Meta/Hint.lean)
- [src/Lean/Meta/PPGoal.lean](src/Lean/Meta/PPGoal.lean)
- [src/Lean/Meta/Tactic/Apply.lean](src/Lean/Meta/Tactic/Apply.lean)
- [src/Lean/Meta/Tactic/TryThis.lean](src/Lean/Meta/Tactic/TryThis.lean)
- [src/Lean/Meta/TryThis.lean](src/Lean/Meta/TryThis.lean)
- [src/Lean/Parser/Module.lean](src/Lean/Parser/Module.lean)
- [src/Lean/Parser/Module/Syntax.lean](src/Lean/Parser/Module/Syntax.lean)
- [src/Lean/Parser/Term/Basic.lean](src/Lean/Parser/Term/Basic.lean)
- [src/Lean/PrettyPrinter.lean](src/Lean/PrettyPrinter.lean)
- [src/Lean/Server/AsyncList.lean](src/Lean/Server/AsyncList.lean)
- [src/Lean/Server/CodeActions/Basic.lean](src/Lean/Server/CodeActions/Basic.lean)
- [src/Lean/Server/CodeActions/UnknownIdentifier.lean](src/Lean/Server/CodeActions/UnknownIdentifier.lean)
- [src/Lean/Server/Completion.lean](src/Lean/Server/Completion.lean)
- [src/Lean/Server/Completion/CompletionCollectors.lean](src/Lean/Server/Completion/CompletionCollectors.lean)
- [src/Lean/Server/Completion/CompletionInfoSelection.lean](src/Lean/Server/Completion/CompletionInfoSelection.lean)
- [src/Lean/Server/Completion/CompletionResolution.lean](src/Lean/Server/Completion/CompletionResolution.lean)
- [src/Lean/Server/Completion/CompletionUtils.lean](src/Lean/Server/Completion/CompletionUtils.lean)
- [src/Lean/Server/Completion/EligibleHeaderDecls.lean](src/Lean/Server/Completion/EligibleHeaderDecls.lean)
- [src/Lean/Server/Completion/ImportCompletion.lean](src/Lean/Server/Completion/ImportCompletion.lean)
- [src/Lean/Server/Completion/SyntheticCompletion.lean](src/Lean/Server/Completion/SyntheticCompletion.lean)
- [src/Lean/Server/FileSource.lean](src/Lean/Server/FileSource.lean)
- [src/Lean/Server/FileWorker.lean](src/Lean/Server/FileWorker.lean)
- [src/Lean/Server/FileWorker/InlayHints.lean](src/Lean/Server/FileWorker/InlayHints.lean)
- [src/Lean/Server/FileWorker/RequestHandling.lean](src/Lean/Server/FileWorker/RequestHandling.lean)
- [src/Lean/Server/FileWorker/SemanticHighlighting.lean](src/Lean/Server/FileWorker/SemanticHighlighting.lean)
- [src/Lean/Server/FileWorker/SetupFile.lean](src/Lean/Server/FileWorker/SetupFile.lean)
- [src/Lean/Server/FileWorker/Utils.lean](src/Lean/Server/FileWorker/Utils.lean)
- [src/Lean/Server/FileWorker/WidgetRequests.lean](src/Lean/Server/FileWorker/WidgetRequests.lean)
- [src/Lean/Server/GoTo.lean](src/Lean/Server/GoTo.lean)
- [src/Lean/Server/InfoUtils.lean](src/Lean/Server/InfoUtils.lean)
- [src/Lean/Server/References.lean](src/Lean/Server/References.lean)
- [src/Lean/Server/RequestCancellation.lean](src/Lean/Server/RequestCancellation.lean)
- [src/Lean/Server/Requests.lean](src/Lean/Server/Requests.lean)
- [src/Lean/Server/ServerTask.lean](src/Lean/Server/ServerTask.lean)
- [src/Lean/Server/Snapshots.lean](src/Lean/Server/Snapshots.lean)
- [src/Lean/Server/Utils.lean](src/Lean/Server/Utils.lean)
- [src/Lean/Server/Watchdog.lean](src/Lean/Server/Watchdog.lean)
- [src/Lean/SubExpr.lean](src/Lean/SubExpr.lean)
- [src/Lean/Util/PPExt.lean](src/Lean/Util/PPExt.lean)
- [src/Lean/Util/Path.lean](src/Lean/Util/Path.lean)
- [src/Lean/Util/TestExtern.lean](src/Lean/Util/TestExtern.lean)
- [src/Lean/Util/Trace.lean](src/Lean/Util/Trace.lean)
- [src/Lean/Widget/Basic.lean](src/Lean/Widget/Basic.lean)
- [src/Lean/Widget/InteractiveCode.lean](src/Lean/Widget/InteractiveCode.lean)
- [src/Lean/Widget/InteractiveDiagnostic.lean](src/Lean/Widget/InteractiveDiagnostic.lean)
- [src/Lean/Widget/InteractiveGoal.lean](src/Lean/Widget/InteractiveGoal.lean)
- [src/Lean/Widget/Types.lean](src/Lean/Widget/Types.lean)
- [src/Lean/Widget/UserWidget.lean](src/Lean/Widget/UserWidget.lean)
- [src/kernel/expr_maps.h](src/kernel/expr_maps.h)
- [src/kernel/expr_sets.h](src/kernel/expr_sets.h)
- [src/kernel/for_each_fn.cpp](src/kernel/for_each_fn.cpp)
- [src/kernel/kernel_exception.h](src/kernel/kernel_exception.h)

</details>



This document describes the Language Server Protocol (LSP) implementation in Lean 4, including the watchdog and file worker architecture, snapshot-based incremental processing, and IDE integration mechanisms.

For information about the overall elaboration pipeline that the LSP server invokes, see [Elaboration Pipeline](#2.3). For details on the incremental compilation system at the environment level, see [Incremental Compilation](#2.5).

## Overview

Lean 4's LSP support is split into a **Watchdog** process and multiple **File Worker** processes. The watchdog manages the lifecycle of workers and forwards LSP messages, while each file worker handles the heavy lifting of parsing, elaboration, and request handling for a single file.

Key features:
- **Asynchronous elaboration**: Commands are elaborated in a chain of tasks, allowing users to interact with the file while long-running tactics execute [src/Lean/Server/FileWorker.lean:32-48]().
- **Incremental reuse**: The system identifies changed portions of a file and reuses snapshots of the environment and info trees for unchanged sections [src/Lean/Server/FileWorker.lean:38-43]().
- **Interactive Widgets**: Supports custom UI components (User Widgets) for visualizing proofs and data [src/Lean/Widget/InteractiveDiagnostic.lean:30-46]().
- **Code Actions**: Provides "Try this" suggestions and quickfixes through `CodeActionProvider` registrations [src/Lean/Meta/Tactic/TryThis.lean:39-54]().

## Watchdog and Worker Architecture

The server follows a multi-process model to ensure that a crash in one file's elaboration does not take down the entire IDE session.

```mermaid
graph TB
    subgraph "IDE / Editor"
        Editor["Editor Client"]
    end
    
    subgraph "Watchdog Process"
        WD_Main["Watchdog Main Loop<br/>Lean.Server.Watchdog.watchdogMain"]
        WD_State["Watchdog State<br/>File States + Request Queues"]
        WD_FS["File State<br/>Lean.Server.Watchdog.FileState"]
    end
    
    subgraph "File Worker Processes"
        FW1["File Worker (file1.lean)<br/>Lean.Server.FileWorker.workerMain"]
        FW2["File Worker (file2.lean)"]
    end
    
    Editor -- "LSP (stdin/stdout)" --> WD_Main
    WD_Main -- "Manages" --> FW1
    WD_Main -- "Manages" --> FW2
    
    WD_Main -- "textDocument/didOpen" --> Spawn["Spawn Worker"]
    Spawn --> FW1
    
    FW1 -- "Diagnostics / ileanInfo" --> WD_Main
    WD_Main -- "Forward Diagnostics" --> Editor
```

### Watchdog Responsibilities
- **Worker Lifecycle**: Launches workers on `textDocument/didOpen` and terminates them on `textDocument/didClose` [src/Lean/Server/Watchdog.lean:43-51]().
- **Request Routing**: Maintains a `RequestQueueMap` to track in-flight requests and route responses back to the client [src/Lean/Server/Watchdog.lean:107-145]().
- **Header Tracking**: Detects changes in imports (the header) and restarts workers when dependencies change [src/Lean/Server/Watchdog.lean:27-30]().

**Sources:** [src/Lean/Server/Watchdog.lean:22-68](), [src/Lean/Server/Watchdog.lean:107-145]()

## File Worker Implementation

The file worker is the core of the language server. It maintains an `EditableDocument` and processes it using the Lean language frontend.

```mermaid
graph TD
    FW_Loop["Worker Loop<br/>Lean.Server.FileWorker.mainLoop"]
    RequestM["Request Monad<br/>Lean.Server.FileWorker.RequestM"]
    
    subgraph "Request Handling"
        H_Hover["handleHover"]
        H_Def["handleDefinition"]
        H_Comp["handleCompletion"]
    end
    
    subgraph "Incremental Elaboration"
        Proc["Language.Lean.process"]
        Snaps["Snapshot Tree"]
    end
    
    FW_Loop -- "LSP Request" --> RequestM
    RequestM --> H_Hover
    RequestM --> H_Def
    
    FW_Loop -- "textDocument/didChange" --> Proc
    Proc --> Snaps
```

### Request Handling
Requests are executed in the `RequestM` monad, which provides access to the current document and snapshots.
- **Hover**: Uses `hoverableInfoAtM?` to find information in the `InfoTree` at the cursor position [src/Lean/Server/FileWorker/RequestHandling.lean:93-116]().
- **Go to Definition**: Implemented via `handleDefinition`, which queries the info tree for `TermInfo` and resolves locations [src/Lean/Server/FileWorker/RequestHandling.lean:123-142]().
- **Completion**: `handleCompletion` uses `Completion.find?` to provide context-aware suggestions [src/Lean/Server/FileWorker/RequestHandling.lean:43-53]().

**Sources:** [src/Lean/Server/FileWorker.lean:30-48](), [src/Lean/Server/FileWorker/RequestHandling.lean:43-142]()

## Info Trees and Interactive Diagnostics

Lean 4 uses `InfoTree` to store metadata produced during elaboration (types, docstrings, goals). This data is transformed into `InteractiveDiagnostic` structures for the IDE.

### InfoTree Structure
The `InfoTree` is a persistent tree where nodes contain `Info` objects (like `TermInfo`, `CommandInfo`, or `TacticInfo`) and a `ContextInfo` which allows "thunked" execution of `MetaM` operations (like pretty-printing) at a later time [src/Lean/Server/InfoUtils.lean:19-45]().

### Interactive Diagnostics
Standard LSP diagnostics only support plain text. Lean extends this via `InteractiveDiagnostic` to support:
- **Embedded Expressions**: Code that can be hovered/clicked within a diagnostic message [src/Lean/Widget/InteractiveDiagnostic.lean:30-33]().
- **Goals**: Tactic state displays [src/Lean/Widget/InteractiveDiagnostic.lean:35]().
- **Traces**: Collapsible execution traces [src/Lean/Widget/InteractiveDiagnostic.lean:44-45]().

The transformation from `MessageData` to `InteractiveMessage` involves `msgToInteractiveAux`, which produces a `Format` object with tags referring to `EmbedFmt` [src/Lean/Widget/InteractiveDiagnostic.lean:101-115]().

**Sources:** [src/Lean/Server/InfoUtils.lean:41-74](), [src/Lean/Widget/InteractiveDiagnostic.lean:17-60](), [src/Lean/Widget/InteractiveDiagnostic.lean:117-150]()

## Code Actions and "Try This"

The `TryThis` framework allows tactics to suggest replacements directly in the editor.

1.  **Suggestion Generation**: A tactic calls `addSuggestion` to log a `TryThisInfo` node in the info tree [src/Lean/Meta/Tactic/TryThis.lean:92-103]().
2.  **Provider**: The `tryThisProvider` (a `CodeActionProvider`) scans the info tree for these nodes [src/Lean/Meta/Tactic/TryThis.lean:39-41]().
3.  **Application**: If a node is found within the user's selection, a "quickfix" code action is offered to apply the `TextEdit` [src/Lean/Meta/Tactic/TryThis.lean:47-53]().

**Sources:** [src/Lean/Meta/Tactic/TryThis.lean:39-54](), [src/Lean/Meta/Tactic/TryThis.lean:92-103]()

## Reference Tracking (.ilean files)

For cross-file "Go to Definition" and "Find References", Lean generates `.ilean` files.
- **Collection**: `ModuleRefs` collects definitions and usages within a module [src/Lean/Server/References.lean:113-115]().
- **LSP Mapping**: `toLspModuleRefs` converts internal `Reference` objects to JSON-serializable LSP positions [src/Lean/Server/References.lean:125-131]().
- **Watchdog Integration**: The watchdog uses these references to resolve symbols in files that are not currently open in the editor [src/Lean/Server/FileWorker/RequestHandling.lean:119-122]().

**Sources:** [src/Lean/Server/References.lean:38-52](), [src/Lean/Server/References.lean:113-131]()

## Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `Lean.Server.Watchdog.watchdogMain` | Entry point for the watchdog process [src/Lean/Server/Watchdog.lean:193-200]() |
| `Lean.Server.FileWorker.workerMain` | Entry point for the per-file worker [src/Lean/Server/FileWorker.lean:30-48]() |
| `Lean.Elab.InfoTree` | Metadata storage for elaboration results [src/Lean/Server/InfoUtils.lean:51-66]() |
| `Lean.Server.FileWorker.RequestM` | Monad for handling LSP requests [src/Lean/Server/FileWorker/RequestHandling.lean:22-26]() |
| `Lean.Meta.Tactic.TryThis.addSuggestion` | API for tactics to provide code actions [src/Lean/Meta/Tactic/TryThis.lean:92-95]() |
| `Lean.Language.Lean.process` | Incremental processor for Lean files [src/Lean/Server/FileWorker.lean:14-17]() |

**Sources:** [src/Lean/Server/Watchdog.lean:1-200](), [src/Lean/Server/FileWorker.lean:1-100](), [src/Lean/Server/InfoUtils.lean:1-100](), [src/Lean/Meta/Tactic/TryThis.lean:1-100]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/examples/compiler/run_test.sh](doc/examples/compiler/run_test.sh)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/README.md](tests/README.md)
- [tests/bench/Makefile](tests/bench/Makefile)
- [tests/bench/README.md](tests/bench/README.md)
- [tests/bench/binarytrees5_multicore.ml](tests/bench/binarytrees5_multicore.ml)
- [tests/bench/build/README.md](tests/bench/build/README.md)
- [tests/bench/build/lakeprof_measurements.py](tests/bench/build/lakeprof_measurements.py)
- [tests/bench/build/lakeprof_report_upload.py](tests/bench/build/lakeprof_report_upload.py)
- [tests/bench/build/lean_wrapper.py](tests/bench/build/lean_wrapper.py)
- [tests/bench/build/run_bench.sh](tests/bench/build/run_bench.sh)
- [tests/bench/dag_hassorry_issue.lean.out.expected](tests/bench/dag_hassorry_issue.lean.out.expected)
- [tests/bench/flake.lock](tests/bench/flake.lock)
- [tests/bench/flake.nix](tests/bench/flake.nix)
- [tests/bench/ocaml-gc.py](tests/bench/ocaml-gc.py)
- [tests/bench/report.py](tests/bench/report.py)
- [tests/compile_bench/incr_header_load.lean](tests/compile_bench/incr_header_load.lean)
- [tests/compile_bench/incr_header_load.lean.init.sh](tests/compile_bench/incr_header_load.lean.init.sh)
- [tests/compile_bench/run_bench.sh](tests/compile_bench/run_bench.sh)
- [tests/elab_bench/run_bench.sh](tests/elab_bench/run_bench.sh)
- [tests/measure.py](tests/measure.py)
- [tests/repeatedly.py](tests/repeatedly.py)
- [tests/util.sh](tests/util.sh)

</details>



This document describes Lean 4's performance benchmarking infrastructure, which is used to track compilation speed, runtime performance, memory usage, and other performance metrics across versions.

## Overview

Lean 4's benchmark suite measures performance across multiple dimensions:

- **Compilation benchmarks**: Time to build the standard library and individual modules.
- **Runtime benchmarks**: Execution speed of compiled programs, often compared against other functional languages.
- **Elaboration benchmarks**: Time to elaborate and type-check code without full compilation.
- **Build System benchmarks**: Performance of the Lake build system.
- **Tactic benchmarks**: Performance of proof automation like `simp`, `grind`, and `bv_decide`.

The infrastructure relies on a combination of CMake, Python scripts for measurement, and a "Speedcenter" configuration for historical tracking.

Sources: [tests/README.md:1-62](), [tests/bench/speedcenter.exec.velcom.yaml:1-21]()

## Infrastructure and Tooling

The benchmarking system is integrated into the `tests` directory and is managed primarily through CMake and shell scripts.

### Measurement Framework

Benchmarks are executed within a controlled environment defined by stage-specific scripts.

- `with_stage<N>_bench_env.sh`: Sets up the environment variables (e.g., `PATH`, `LEAN_BIN`) for benchmarking using a specific bootstrap stage. [tests/CMakeLists.txt:55-62]()
- `measure.py`: A Python utility used to wrap commands and record metrics like `wall-clock`, `instructions`, `cycles`, and `maxrss`. [tests/util.sh:127-139]()
- `repeatedly.py`: Wraps execution to run a benchmark multiple times, optionally dropping outliers. [tests/util.sh:129-134]()

### Test Piles vs. Test Directories

The suite distinguishes between two organizational structures:
- **Test Directory**: A directory containing a single `run_bench.sh`. The script is executed once. [tests/README.md:7-10]()
- **Test Pile**: A directory containing a `run_bench.sh` script and multiple `.lean` files. The script is executed once per file. [tests/README.md:11-15]()

```mermaid
graph TD
    subgraph "Measurement Logic"
        Measure["measure.py"]
        Repeat["repeatedly.py"]
    end

    subgraph "Execution Environment"
        BenchEnv["with_stageN_bench_env.sh"]
        UtilSh["util.sh"]
    end

    subgraph "Benchmark Definitions"
        Pile["Test Pile (e.g., elab_bench)"]
        Dir["Test Directory (e.g., bench/build)"]
    end

    Pile -- "calls per file" --> UtilSh
    Dir -- "calls once" --> UtilSh
    UtilSh -- "wraps with" --> BenchEnv
    BenchEnv -- "invokes" --> Repeat
    Repeat -- "invokes" --> Measure
    Measure -- "runs" --> LeanBinary["lean / leanc"]
```
Sources: [tests/README.md:7-22](), [tests/util.sh:127-139](), [tests/CMakeLists.txt:153-180]()

## The Build Benchmark

The `build` benchmark is unique as it measures a complete build of the stage 3 standard library using the stage 2 compiler. It collects global and per-module metrics.

### Build Metrics Collection

| Metric Category | Source | Example Metrics |
| :--- | :--- | :--- |
| **Global Build** | `measure.py` | `build//cycles`, `build//wall-clock`, `build//maxrss` |
| **Per-Module** | `lean_wrapper.py` | `build/module/<name>//lines`, `build/module/<name>//instructions` |
| **Profiler** | `lean --profile` | `build/profile/<name>//wall-clock` |
| **Statistics** | `lean --stat` | `build/stat/<name>//bytes` |
| **Lake Path** | `lakeprof` | `build/lakeprof/longest build path//instructions` |

Sources: [tests/bench/build/README.md:1-40](), [tests/bench/build/lean_wrapper.py:57-95]()

### Implementation Detail: `lean_wrapper.py`
To collect per-module statistics during a full library build, the system uses a wrapper around the `lean` binary. This wrapper intercepts calls, executes the actual `lean` command with `--profile` and `--stat` flags, and parses the output to save measurements into a `.jsonl` file.

Sources: [tests/bench/build/lean_wrapper.py:57-70](), [tests/bench/build/run_bench.sh:28-32]()

## Runtime and Cross-Language Benchmarks

Lean maintains a suite of runtime benchmarks in `tests/bench/` that compare Lean 4's performance against other languages like Haskell (GHC), OCaml, MLton, and Swift.

### Benchmarked Programs
- `binarytrees`: Stress tests memory allocation and GC. [tests/bench/Makefile:108-111]()
- `qsort`: Standard quicksort implementation. [tests/bench/Makefile:117]()
- `rbmap`: Red-black tree operations. [tests/bench/Makefile:118]()
- `deriv`: Symbolic differentiation. [tests/bench/Makefile:112]()

### Configuration (Makefile)
The `tests/bench/Makefile` defines how these are built and run. For example, Lean files are compiled to C and then to binaries using `leanc` with `-O3`.

```mermaid
graph LR
    LeanSrc["%.lean"] -- "lean --c" --> LeanC["%.lean.c"]
    LeanC -- "leanc -O3" --> LeanBin["%.lean.out"]
    
    HaskellSrc["%.hs"] -- "ghc -O3" --> HaskellBin["%.hs.out"]
    OCamlSrc["%.ml"] -- "ocamlopt.opt -O3" --> OCamlBin["%.ml.out"]
    
    LeanBin -- "temci exec" --> Result[".bench file"]
    HaskellBin -- "temci exec" --> Result
```
Sources: [tests/bench/Makefile:45-48](), [tests/bench/Makefile:64-65](), [tests/bench/Makefile:76-77](), [tests/bench/Makefile:103-104]()

## Tactic Performance Benchmarking

Tactic performance is monitored through dedicated test piles. These benchmarks ensure that changes to core proof automation (like `simp` or `grind`) do not introduce regressions.

### Tactic Benchmark Categories
- **Simplifier (`simp`)**: Benchmarks like `simp_arith1.lean` or `simp_bubblesort_256.lean` measure rewriting efficiency. [tests/bench/speedcenter.exec.velcom.yaml:364-420]()
- **Grind**: The `grind` tactic is tested on bit-vector and list properties (e.g., `grind_bitvec2.lean`). [tests/bench/speedcenter.exec.velcom.yaml:645-661]()
- **Bit-Vector (`bv_decide`)**: Measures the performance of bit-blasting and SAT solving for bit-vector logic. [tests/bench/speedcenter.exec.velcom.yaml:603-643]()

Sources: [tests/bench/speedcenter.exec.velcom.yaml:364-661]()

## Speedcenter Configuration

Lean uses **Speedcenter** (via `temci`) to track performance over time. The configuration is defined in `tests/bench/speedcenter.exec.velcom.yaml`.

### Key Configuration Fields
- `attributes`: Metadata such as `description` and `tags`. [tests/bench/speedcenter.exec.velcom.yaml:22-24]()
- `run_config`: Defines the measurement `runner` (e.g., `perf_stat`) and the `cmd` to execute. [tests/bench/speedcenter.exec.velcom.yaml:4-17]()
- `build_config`: Command to compile the benchmark before running. [tests/bench/speedcenter.exec.velcom.yaml:122-123]()

### Perf Stat Integration
The system frequently uses `perf_stat` to collect low-level CPU metrics:
- `wall-clock`
- `task-clock`
- `instructions`
- `branches`
- `branch-misses`

Sources: [tests/bench/speedcenter.exec.velcom.yaml:4-13]()

## Execution Workflow

To run the full benchmark suite locally:
```sh
make -C build/release -j "$(nproc)" bench
```
This produces a `tests/measurements.jsonl` file containing all results.

To run an individual benchmark pile manually:
```sh
tests/with_stage1_bench_env.sh tests/elab_bench/run_bench.sh <testfile>
```

### Scaling Benchmarks
The `TEST_BENCH` environment variable is used to scale problem sizes. It is set to `1` during benchmark runs and is unset during normal testing. Code can check this variable to decide whether to run a small or large instance.

Sources: [tests/README.md:99-122](), [tests/README.md:155-162](), [tests/CMakeLists.txt:60-61]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/actionlint.yml](.github/workflows/actionlint.yml)
- [.github/workflows/adaptation-pr.yml](.github/workflows/adaptation-pr.yml)
- [.github/workflows/awaiting-manual.yml](.github/workflows/awaiting-manual.yml)
- [.github/workflows/awaiting-mathlib.yml](.github/workflows/awaiting-mathlib.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/build-template.yml](.github/workflows/build-template.yml)
- [.github/workflows/check-stage0.yml](.github/workflows/check-stage0.yml)
- [.github/workflows/check-stdlib-flags.yml](.github/workflows/check-stdlib-flags.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/labels-from-comments.yml](.github/workflows/labels-from-comments.yml)
- [.github/workflows/pr-body.yml](.github/workflows/pr-body.yml)
- [.github/workflows/pr-release.yml](.github/workflows/pr-release.yml)
- [.github/workflows/pr-title.yml](.github/workflows/pr-title.yml)
- [.github/workflows/restart-on-label.yml](.github/workflows/restart-on-label.yml)
- [.github/workflows/update-stage0.yml](.github/workflows/update-stage0.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/dev/bootstrap.md](doc/dev/bootstrap.md)
- [doc/dev/commit_convention.md](doc/dev/commit_convention.md)
- [doc/dev/index.md](doc/dev/index.md)
- [doc/make/index.md](doc/make/index.md)
- [script/junit_embed_output.py](script/junit_embed_output.py)
- [src/Init/Classical.lean](src/Init/Classical.lean)
- [src/Init/Control/Basic.lean](src/Init/Control/Basic.lean)
- [src/Init/Core.lean](src/Init/Core.lean)
- [src/Init/Data/Array.lean](src/Init/Data/Array.lean)
- [src/Init/Data/Array/Basic.lean](src/Init/Data/Array/Basic.lean)
- [src/Init/Data/Array/Bootstrap.lean](src/Init/Data/Array/Bootstrap.lean)
- [src/Init/Data/Array/Erase.lean](src/Init/Data/Array/Erase.lean)
- [src/Init/Data/Array/Find.lean](src/Init/Data/Array/Find.lean)
- [src/Init/Data/Array/Lemmas.lean](src/Init/Data/Array/Lemmas.lean)
- [src/Init/Data/Array/Zip.lean](src/Init/Data/Array/Zip.lean)
- [src/Init/Data/BitVec/Basic.lean](src/Init/Data/BitVec/Basic.lean)
- [src/Init/Data/BitVec/Bitblast.lean](src/Init/Data/BitVec/Bitblast.lean)
- [src/Init/Data/BitVec/Folds.lean](src/Init/Data/BitVec/Folds.lean)
- [src/Init/Data/BitVec/Lemmas.lean](src/Init/Data/BitVec/Lemmas.lean)
- [src/Init/Data/Bool.lean](src/Init/Data/Bool.lean)
- [src/Init/Data/Fin/Basic.lean](src/Init/Data/Fin/Basic.lean)
- [src/Init/Data/Fin/Lemmas.lean](src/Init/Data/Fin/Lemmas.lean)
- [src/Init/Data/Int/Basic.lean](src/Init/Data/Int/Basic.lean)
- [src/Init/Data/Int/DivMod/Basic.lean](src/Init/Data/Int/DivMod/Basic.lean)
- [src/Init/Data/Int/DivMod/Bootstrap.lean](src/Init/Data/Int/DivMod/Bootstrap.lean)
- [src/Init/Data/Int/DivMod/Lemmas.lean](src/Init/Data/Int/DivMod/Lemmas.lean)
- [src/Init/Data/Int/Lemmas.lean](src/Init/Data/Int/Lemmas.lean)
- [src/Init/Data/Int/LemmasAux.lean](src/Init/Data/Int/LemmasAux.lean)
- [src/Init/Data/Int/Order.lean](src/Init/Data/Int/Order.lean)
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
- [src/Init/Data/Nat/Basic.lean](src/Init/Data/Nat/Basic.lean)
- [src/Init/Data/Nat/Bitwise/Lemmas.lean](src/Init/Data/Nat/Bitwise/Lemmas.lean)
- [src/Init/Data/Nat/Div/Lemmas.lean](src/Init/Data/Nat/Div/Lemmas.lean)
- [src/Init/Data/Nat/Lemmas.lean](src/Init/Data/Nat/Lemmas.lean)
- [src/Init/Data/Range.lean](src/Init/Data/Range.lean)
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
- [src/Init/Grind/Lemmas.lean](src/Init/Grind/Lemmas.lean)
- [src/Init/Grind/Ring/CommSolver.lean](src/Init/Grind/Ring/CommSolver.lean)
- [src/Init/Grind/Tactics.lean](src/Init/Grind/Tactics.lean)
- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Prelude.lean](src/Init/Prelude.lean)
- [src/Init/PropLemmas.lean](src/Init/PropLemmas.lean)
- [src/Init/SimpLemmas.lean](src/Init/SimpLemmas.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Init/System/FilePath.lean](src/Init/System/FilePath.lean)
- [src/Init/WF.lean](src/Init/WF.lean)
- [src/Lean/Compiler/IR/ToIR.lean](src/Lean/Compiler/IR/ToIR.lean)
- [src/Lean/Compiler/IR/ToIRType.lean](src/Lean/Compiler/IR/ToIRType.lean)
- [src/Lean/Compiler/LCNF/AlphaEqv.lean](src/Lean/Compiler/LCNF/AlphaEqv.lean)
- [src/Lean/Compiler/LCNF/Basic.lean](src/Lean/Compiler/LCNF/Basic.lean)
- [src/Lean/Compiler/LCNF/Bind.lean](src/Lean/Compiler/LCNF/Bind.lean)
- [src/Lean/Compiler/LCNF/CompatibleTypes.lean](src/Lean/Compiler/LCNF/CompatibleTypes.lean)
- [src/Lean/Compiler/LCNF/CompilerM.lean](src/Lean/Compiler/LCNF/CompilerM.lean)
- [src/Lean/Compiler/LCNF/DeclHash.lean](src/Lean/Compiler/LCNF/DeclHash.lean)
- [src/Lean/Compiler/LCNF/DependsOn.lean](src/Lean/Compiler/LCNF/DependsOn.lean)
- [src/Lean/Compiler/LCNF/ElimDead.lean](src/Lean/Compiler/LCNF/ElimDead.lean)
- [src/Lean/Compiler/LCNF/ElimDeadBranches.lean](src/Lean/Compiler/LCNF/ElimDeadBranches.lean)
- [src/Lean/Compiler/LCNF/FVarUtil.lean](src/Lean/Compiler/LCNF/FVarUtil.lean)
- [src/Lean/Compiler/LCNF/InferType.lean](src/Lean/Compiler/LCNF/InferType.lean)
- [src/Lean/Compiler/LCNF/Internalize.lean](src/Lean/Compiler/LCNF/Internalize.lean)
- [src/Lean/Compiler/LCNF/LCtx.lean](src/Lean/Compiler/LCNF/LCtx.lean)
- [src/Lean/Compiler/LCNF/MonoTypes.lean](src/Lean/Compiler/LCNF/MonoTypes.lean)
- [src/Lean/Compiler/LCNF/PrettyPrinter.lean](src/Lean/Compiler/LCNF/PrettyPrinter.lean)
- [src/Lean/Compiler/LCNF/Probing.lean](src/Lean/Compiler/LCNF/Probing.lean)
- [src/Lean/Compiler/LCNF/PushProj.lean](src/Lean/Compiler/LCNF/PushProj.lean)
- [src/Lean/Compiler/LCNF/Renaming.lean](src/Lean/Compiler/LCNF/Renaming.lean)
- [src/Lean/Compiler/LCNF/Simp/ConstantFold.lean](src/Lean/Compiler/LCNF/Simp/ConstantFold.lean)
- [src/Lean/Compiler/LCNF/Simp/Used.lean](src/Lean/Compiler/LCNF/Simp/Used.lean)
- [src/Lean/Compiler/LCNF/ToExpr.lean](src/Lean/Compiler/LCNF/ToExpr.lean)
- [src/Lean/Compiler/LCNF/ToLCNF.lean](src/Lean/Compiler/LCNF/ToLCNF.lean)
- [src/Lean/Compiler/LCNF/ToMono.lean](src/Lean/Compiler/LCNF/ToMono.lean)
- [src/Lean/Compiler/LCNF/Types.lean](src/Lean/Compiler/LCNF/Types.lean)
- [src/Lean/Compiler/LCNF/Util.lean](src/Lean/Compiler/LCNF/Util.lean)
- [src/Lean/Data/Json/Printer.lean](src/Lean/Data/Json/Printer.lean)
- [src/Lean/Data/Name.lean](src/Lean/Data/Name.lean)
- [src/Lean/Data/Trie.lean](src/Lean/Data/Trie.lean)
- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Grind.lean](src/Lean/Elab/Tactic/Grind.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/Linter/List.lean](src/Lean/Linter/List.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/Grind.lean](src/Lean/Meta/Tactic/Grind.lean)
- [src/Lean/Meta/Tactic/Grind/CasesMatch.lean](src/Lean/Meta/Tactic/Grind/CasesMatch.lean)
- [src/Lean/Meta/Tactic/Grind/Core.lean](src/Lean/Meta/Tactic/Grind/Core.lean)
- [src/Lean/Meta/Tactic/Grind/EMatch.lean](src/Lean/Meta/Tactic/Grind/EMatch.lean)
- [src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean](src/Lean/Meta/Tactic/Grind/EMatchTheorem.lean)
- [src/Lean/Meta/Tactic/Grind/ForallProp.lean](src/Lean/Meta/Tactic/Grind/ForallProp.lean)
- [src/Lean/Meta/Tactic/Grind/Internalize.lean](src/Lean/Meta/Tactic/Grind/Internalize.lean)
- [src/Lean/Meta/Tactic/Grind/Intro.lean](src/Lean/Meta/Tactic/Grind/Intro.lean)
- [src/Lean/Meta/Tactic/Grind/Inv.lean](src/Lean/Meta/Tactic/Grind/Inv.lean)
- [src/Lean/Meta/Tactic/Grind/Main.lean](src/Lean/Meta/Tactic/Grind/Main.lean)
- [src/Lean/Meta/Tactic/Grind/MatchCond.lean](src/Lean/Meta/Tactic/Grind/MatchCond.lean)
- [src/Lean/Meta/Tactic/Grind/Proof.lean](src/Lean/Meta/Tactic/Grind/Proof.lean)
- [src/Lean/Meta/Tactic/Grind/Propagate.lean](src/Lean/Meta/Tactic/Grind/Propagate.lean)
- [src/Lean/Meta/Tactic/Grind/ProveEq.lean](src/Lean/Meta/Tactic/Grind/ProveEq.lean)
- [src/Lean/Meta/Tactic/Grind/Split.lean](src/Lean/Meta/Tactic/Grind/Split.lean)
- [src/Lean/Meta/Tactic/Grind/Types.lean](src/Lean/Meta/Tactic/Grind/Types.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Impl/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean](src/Std/Tactic/BVDecide/Bitblast/BVExpr/Circuit/Lemmas/Expr.lean)
- [src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean](src/Std/Tactic/BVDecide/Bitblast/BoolExpr/Basic.lean)
- [src/Std/Tactic/BVDecide/Normalize/BitVec.lean](src/Std/Tactic/BVDecide/Normalize/BitVec.lean)
- [src/Std/Tactic/BVDecide/Normalize/Bool.lean](src/Std/Tactic/BVDecide/Normalize/Bool.lean)
- [src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean](src/Std/Tactic/BVDecide/Normalize/Canonicalize.lean)
- [src/Std/Tactic/BVDecide/Normalize/Equal.lean](src/Std/Tactic/BVDecide/Normalize/Equal.lean)
- [src/Std/Tactic/BVDecide/Reflect.lean](src/Std/Tactic/BVDecide/Reflect.lean)
- [src/lake/Lake/Build/Actions.lean](src/lake/Lake/Build/Actions.lean)
- [src/lake/Lake/Build/Common.lean](src/lake/Lake/Build/Common.lean)
- [src/lake/Lake/Build/Executable.lean](src/lake/Lake/Build/Executable.lean)
- [src/lake/Lake/Build/Facets.lean](src/lake/Lake/Build/Facets.lean)
- [src/lake/Lake/Build/Info.lean](src/lake/Lake/Build/Info.lean)
- [src/lake/Lake/Build/Infos.lean](src/lake/Lake/Build/Infos.lean)
- [src/lake/Lake/Build/Library.lean](src/lake/Lake/Build/Library.lean)
- [src/lake/Lake/Build/Module.lean](src/lake/Lake/Build/Module.lean)
- [src/lake/Lake/Build/ModuleArtifacts.lean](src/lake/Lake/Build/ModuleArtifacts.lean)
- [src/lake/Lake/CLI/Help.lean](src/lake/Lake/CLI/Help.lean)
- [src/lake/Lake/CLI/Main.lean](src/lake/Lake/CLI/Main.lean)
- [src/lake/Lake/CLI/Serve.lean](src/lake/Lake/CLI/Serve.lean)
- [src/lake/Lake/Config/Cache.lean](src/lake/Lake/Config/Cache.lean)
- [src/lake/Lake/Config/Env.lean](src/lake/Lake/Config/Env.lean)
- [src/lake/Lake/Config/LakeConfig.lean](src/lake/Lake/Config/LakeConfig.lean)
- [src/lake/Lake/Config/LeanConfig.lean](src/lake/Lake/Config/LeanConfig.lean)
- [src/lake/Lake/Config/LeanExe.lean](src/lake/Lake/Config/LeanExe.lean)
- [src/lake/Lake/Config/LeanExeConfig.lean](src/lake/Lake/Config/LeanExeConfig.lean)
- [src/lake/Lake/Config/LeanLib.lean](src/lake/Lake/Config/LeanLib.lean)
- [src/lake/Lake/Config/LeanLibConfig.lean](src/lake/Lake/Config/LeanLibConfig.lean)
- [src/lake/Lake/Config/Module.lean](src/lake/Lake/Config/Module.lean)
- [src/lake/Lake/Config/Package.lean](src/lake/Lake/Config/Package.lean)
- [src/lake/Lake/Config/Workspace.lean](src/lake/Lake/Config/Workspace.lean)
- [src/lake/Lake/Load/Config.lean](src/lake/Lake/Load/Config.lean)
- [src/lake/Lake/Load/Package.lean](src/lake/Lake/Load/Package.lean)
- [src/lake/Lake/Load/Resolve.lean](src/lake/Lake/Load/Resolve.lean)
- [src/lake/Lake/Load/Workspace.lean](src/lake/Lake/Load/Workspace.lean)
- [src/lake/README.md](src/lake/README.md)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [src/stdlib_flags.h](src/stdlib_flags.h)
- [tests/elab/13921.lean](tests/elab/13921.lean)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)
- [tests/elab/compiler_fold_usize.lean](tests/elab/compiler_fold_usize.lean)
- [tests/elab/const_fold_reprFast.lean](tests/elab/const_fold_reprFast.lean)
- [tests/elab/grind_13773.lean](tests/elab/grind_13773.lean)
- [tests/elab/grind_14441.lean](tests/elab/grind_14441.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)
- [tests/lake/tests/cache/online-test.sh](tests/lake/tests/cache/online-test.sh)
- [tests/lake/tests/cache/test.sh](tests/lake/tests/cache/test.sh)
- [tests/lake/tests/query/pretty.lean](tests/lake/tests/query/pretty.lean)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts used throughout the Lean 4 repository. It serves as a reference for engineers onboarding into the elaboration, metaprogramming, compiler, and build system subsystems.

## 1. Core Expression and Type Theory

Terms related to the fundamental representation of Lean terms and the kernel.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Expr** | The fundamental data structure representing Lean terms (lambdas, constants, applications, etc.). | [src/Lean/Meta/Basic.lean:93-105]() |
| **WHNF** | Weak Head Normal Form. A term where the "head" is no longer reducible (e.g., not a beta-redex or an unfoldable constant). | [src/Lean/Meta/Basic.lean:23-29]() |
| **DefEq** | Definitional Equality. The relation determining if two terms are "the same" by the kernel, involving reduction and unification. | [src/Lean/Meta/Basic.lean:94-105]() |
| **Universe** | Levels (`u, v, w`) that categorize types to avoid paradoxes. | [src/Init/Prelude.lean:24-24]() |
| **Metavariable** | A "hole" or placeholder in an expression (`?m`) that remains to be solved by unification or tactics. | [src/Lean/Meta/Basic.lean:97-105]() |

**Sources:** [src/Lean/Meta/Basic.lean:23-105](), [src/Init/Prelude.lean:24-24]()

## 2. Elaboration and Metaprogramming

Terms describing the process of transforming high-level syntax into kernel-ready expressions.

### Monad Hierarchy
Lean 4 uses a stack of monads to manage state and context during different phases of compilation.

*   **CoreM**: The base monad providing access to the environment, options, and fresh name generation.
*   **MetaM**: Extends `CoreM` with support for metavariables, local contexts, and type-level operations (WHNF, `isDefEq`). [src/Lean/Meta/Basic.lean:28-31]()
*   **TermElabM**: Used for elaborating individual terms, managing implicit arguments and type inference.
*   **CommandElabM**: Used for top-level commands like `def` or `inductive`.
*   **TacticM**: Specialized for proof state manipulation and goal management.

### Technical Jargon
*   **Internalization**: The process of taking an `Expr` and registering it within a specific tool's state (e.g., adding a term to the `grind` E-graph). [src/Lean/Meta/Tactic/Grind/Types.lean:170-175]()
*   **Discrimination Tree**: A data structure used for fast indexing of expressions by their shape, used heavily in `simp` and type class resolution.
*   **Transparency Mode**: Controls which definitions (reducible, instances, all) `isDefEq` and `whnf` are allowed to unfold. [src/Lean/Meta/Basic.lean:36-43]()

**Sources:** [src/Lean/Meta/Basic.lean:28-43](), [src/Lean/Meta/Tactic/Grind/Types.lean:170-175]()

## 3. The `grind` Tactic System

Terms specific to the "automated proof" engine (`grind`).

### Logical Entities to Code Mapping
The following diagram bridges the domain concepts of SMT-style solving to the code entities in the `Lean.Meta.Grind` namespace.

**Diagram: Grind System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Equivalence Class"]
        B["Case Splitting"]
        C["E-Matching"]
    end

    subgraph "Code Entity Space"
        A1["Grind.ENode"]
        A2["Grind.EMatchM"]
        B1["Grind.SplitSource"]
        B2["Grind.Context.cheapCases"]
        C1["Grind.EMatchDiagSource"]
        C2["Grind.Origin"]
    end

    A -- "represented by" --> A1
    B -- "tracked via" --> B1
    B -- "configured by" --> B2
    C -- "diagnostics in" --> C1
    C -- "originates from" --> C2
```
**Sources:** [src/Lean/Meta/Tactic/Grind/Types.lean:110-129](), [src/Lean/Meta/Tactic/Grind/Types.lean:145-148](), [src/Lean/Meta/Tactic/Grind/Types.lean:161-168]()

### Key `grind` Terms
*   **Anchor**: A reference used to track terms or local theorems in the `grind` state to prune search spaces. [src/Lean/Meta/Tactic/Grind/Types.lean:92-99]()
*   **SplitSource**: An inductive type indicating why a case split was generated (e.g., `ematch`, `ext` theorem, or `beta` reduction). [src/Lean/Meta/Tactic/Grind/Types.lean:110-129]()
*   **Congruence Placeholder**: Internal constants (`congrPlaceholderProof`) used to mark delayed proofs in the E-graph to avoid non-termination. [src/Lean/Meta/Tactic/Grind/Types.lean:24-26]()

**Sources:** [src/Lean/Meta/Tactic/Grind/Types.lean:24-129]()

## 4. Compiler and Backend

Terms related to code generation and the Lean Compiler Normal Form (LCNF).

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LCNF** | Lean Compiler Normal Form. An intermediate representation used for optimizations, characterized by let-bindings for every sub-expression. | [src/Lean/Compiler/LCNF/ToLCNF.lean:1-20]() |
| **Join Point** | A special local function in LCNF that represents a common continuation, ensuring the IR remains in SSA-like form. | [src/Lean/Compiler/LCNF/ToMono.lean:1-15]() |
| **Monomorphization** | The process of creating specialized versions of polymorphic functions for concrete types. | [src/Lean/Compiler/LCNF/ToMono.lean:10-25]() |
| **Unboxing** | Optimizing data representation by avoiding heap allocations for small types like `Nat` (when small) or `UInt32`. | [src/Init/Data/Array/Basic.lean:168-175]() |

**Sources:** [src/Lean/Compiler/LCNF/ToLCNF.lean:1-20](), [src/Lean/Compiler/LCNF/ToMono.lean:1-25](), [src/Init/Data/Array/Basic.lean:168-175]()

## 5. Build System and Infrastructure

Terms describing the CI, bootstrap, and package management.

### Build Pipeline Entities
This diagram maps the CI/CD concepts to the specific GitHub Action and configuration entities.

**Diagram: Infrastructure and Release Flow**
```mermaid
graph LR
    subgraph "Infrastructure Concepts"
        R["Nightly Release"]
        P["PR Release"]
        B["Bootstrap"]
    end

    subgraph "Code/Config Entities"
        R1["ci.yml:set-nightly"]
        P1["pr-release.yml:SHORT_SHA"]
        P2["lean4-pr-releases repo"]
        B1["Stage 0/1/2"]
    end

    R -- "managed by" --> R1
    P -- "identifies via" --> P1
    P -- "uploads to" --> P2
    B -- "executes via" --> B1
```
**Sources:** [.github/workflows/ci.yml:54-95](), [.github/workflows/pr-release.yml:70-86]()

### Key Build Terms
*   **Stage 0**: The binary version of Lean used to compile the current source code.
*   **Nightly**: A daily release of Lean 4, tagged as `nightly-YYYY-MM-DD`. [.github/workflows/ci.yml:78-80]()
*   **Lake**: The Lean Build System and Package Manager.
*   **Toolchain**: A specific version of the Lean compiler, usually managed by `elan`.

**Sources:** [.github/workflows/ci.yml:54-95]()

## 6. Library Abstractions

Foundational types and conventions in `Init`.

*   **Thunk**: A container for lazy evaluation. The value is computed at most once when `get` is called. [src/Init/Core.lean:118-125]()
*   **Heterogeneous Equality (HEq)**: Equality between terms of potentially different types (`a ≍ b`). [src/Init/Prelude.lean:95-98]()
*   **Decidable**: A type class (`Decidable p`) that provides an algorithm to determine if proposition `p` is true or false. [src/Init/Data/String/Basic.lean:178-179]()
*   **Array.uget/uset**: Low-level, fast array operations using `USize` to bypass `Nat` overhead. [src/Init/Data/Array/Basic.lean:173-194]()

**Sources:** [src/Init/Core.lean:118-125](), [src/Init/Prelude.lean:95-98](), [src/Init/Data/String/Basic.lean:178-179](), [src/Init/Data/Array/Basic.lean:173-194]()
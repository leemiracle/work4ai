# Page: Agda Overview

# Agda Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Makefile](.github/workflows/Makefile)
- [Agda.cabal](Agda.cabal)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [doc/user-manual/.gitignore](doc/user-manual/.gitignore)
- [doc/user-manual/Makefile](doc/user-manual/Makefile)
- [doc/user-manual/agda.svg](doc/user-manual/agda.svg)
- [doc/user-manual/conf.py](doc/user-manual/conf.py)
- [doc/user-manual/contribute/documentation.rst](doc/user-manual/contribute/documentation.rst)
- [doc/user-manual/contribute/index.rst](doc/user-manual/contribute/index.rst)
- [doc/user-manual/getting-started/a-taste-of-agda.lagda.rst](doc/user-manual/getting-started/a-taste-of-agda.lagda.rst)
- [doc/user-manual/getting-started/hello-world.lagda.rst](doc/user-manual/getting-started/hello-world.lagda.rst)
- [doc/user-manual/getting-started/index.rst](doc/user-manual/getting-started/index.rst)
- [doc/user-manual/getting-started/tutorial-list.rst](doc/user-manual/getting-started/tutorial-list.rst)
- [doc/user-manual/getting-started/what-is-agda.lagda.rst](doc/user-manual/getting-started/what-is-agda.lagda.rst)
- [doc/user-manual/index.rst](doc/user-manual/index.rst)
- [doc/user-manual/language/core-language.lagda.rst](doc/user-manual/language/core-language.lagda.rst)
- [doc/user-manual/language/safe-agda.lagda.rst](doc/user-manual/language/safe-agda.lagda.rst)
- [doc/user-manual/make.bat](doc/user-manual/make.bat)
- [doc/user-manual/overview.rst](doc/user-manual/overview.rst)
- [doc/user-manual/requirements.txt](doc/user-manual/requirements.txt)
- [doc/user-manual/tools/emacs-mode.rst](doc/user-manual/tools/emacs-mode.rst)
- [mk/versions.mk](mk/versions.mk)
- [src/agda-bisect/Bisect.hs](src/agda-bisect/Bisect.hs)
- [src/agda-bisect/Setup.hs](src/agda-bisect/Setup.hs)
- [src/agda-bisect/agda-bisect.cabal](src/agda-bisect/agda-bisect.cabal)
- [src/data/emacs-mode/agda2-mode-pkg.el](src/data/emacs-mode/agda2-mode-pkg.el)
- [src/data/emacs-mode/agda2-mode.el](src/data/emacs-mode/agda2-mode.el)
- [src/data/latex/agda.sty](src/data/latex/agda.sty)
- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [src/size-solver/size-solver.cabal](src/size-solver/size-solver.cabal)
- [test/Fail/Issue1963MagicWith.err](test/Fail/Issue1963MagicWith.err)
- [test/Fail/Issue206.err](test/Fail/Issue206.err)
- [test/Fail/Issue2763.err](test/Fail/Issue2763.err)
- [test/Fail/Issue2771.err](test/Fail/Issue2771.err)
- [test/Fail/Issue530.err](test/Fail/Issue530.err)
- [test/Fail/MagicWith.err](test/Fail/MagicWith.err)
- [test/Fail/PolarityPragmaUnsafe.agda](test/Fail/PolarityPragmaUnsafe.agda)
- [test/Fail/PolarityPragmaUnsafe.err](test/Fail/PolarityPragmaUnsafe.err)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



This page covers what Agda is, how the repository is organized, the major subsystems present, and the relationships between them. It is intended as a starting point for navigating the codebase. For deeper treatment of individual subsystems, follow the links to their dedicated wiki pages throughout.

As a parent page, this overview provides a high-level summary of core language features and repository layouts. For specific details, see:
- [Key Features and Capabilities](#1.1) — Core language features, universe polymorphism, pattern matching, mixfix operators, and Emacs mode.
- [Repository Layout and Getting Started](#1.2) — Directory structure (`src/full`, `src/data`, `test`, etc.), installation, and component locations.

---

## What Agda Is

Agda is a dependently typed functional programming language and interactive proof assistant, implemented in Haskell. It is based on intuitionistic type theory and supports:

- Inductive families (generalized algebraic data types indexed by values, not just types)
- Universe polymorphism
- Mixfix operators and Unicode identifiers
- An interactive Emacs mode with goal-driven development and case splitting
- Multiple compilation backends (GHC/Haskell, JavaScript)
- Cubical Type Theory as an optional extension

The current version is **2.10.0** [Agda.cabal:3](). Agda supports GHC versions 9.2.8 through 9.14.1 [Agda.cabal:32-40]().

For the full list of language features, see [Key Features and Capabilities](#1.1).

Sources: [Agda.cabal:1-40]()

---

## Repository Layout

The top-level structure groups code into source, data files, and tests. For an onboarding walkthrough, see [Repository Layout and Getting Started](#1.2).

| Directory | Purpose |
|---|---|
| `src/full/` | Main Haskell library (`Agda` package) |
| `src/main/` | Entry point for the `agda` executable |
| `src/agda-mode/` | Entry point for the `agda-mode` executable |
| `src/data/` | Bundled data files (Emacs Lisp, JS runtime, LaTeX style, primitive Agda modules) |
| `test/` | Test suite source (`agda-tests` executable) |
| `doc/` | User manual and release notes |

The Cabal file defines the executables and their sources [Agda.cabal:1-182](). Key entry points include `Agda.Main` and the interaction logic in `InteractionTop`.

Sources: [Agda.cabal:1-182]()

---

## Major Module Namespaces

All library code lives under `src/full/` and is organized into top-level namespaces under `Agda.*`.

| Namespace | Role |
|---|---|
| `Agda.Syntax.*` | All syntax representations (Concrete, Abstract, Internal, Treeless) and translations. |
| `Agda.TypeChecking.*` | Type checking rules, the TCM monad, reduction, and coverage checking. |
| `Agda.Compiler.*` | Treeless IR and compilation backends (MAlonzo/GHC, JS). |
| `Agda.Interaction.*` | Emacs mode protocol, REPL, library management, and command-line options. |
| `Agda.Termination.*` | Termination analysis using the size-change principle. |
| `Agda.Utils.*` | General-purpose utilities and data structures. |

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:1-180]()

---

## High-Level Architecture

**System interaction diagram** — bridges natural language subsystem names to precise Haskell module and function code entities.

```mermaid
flowchart TD
    User["User / Emacs"]
    EmacsMode["agda2-mode.el\n(src/data/emacs-mode/agda2-mode.el)"]
    AgdaMain["Agda.Main\n(src/full/Agda/Main.hs)"]
    AgdaTop["Agda.Interaction.InteractionTop\n(src/full/Agda/Interaction/InteractionTop.hs)"]
    Imports["Agda.Interaction.Imports\n(typeCheckMain)"]
    Parser["Agda.Syntax.Parser\n(parseSource)"]
    ScopeCheck["Agda.Syntax.Translation.ConcreteToAbstract\n(concreteToAbstract_)"]
    TypeCheck["Agda.TheTypeChecker\n(checkDecls)"]
    TCMonad["Agda.TypeChecking.Monad\n(TCM / TCState)"]
    Backends["Agda.Compiler.Backend\n(Backend interface)"]
    GHC["Agda.Compiler.MAlonzo.Compiler"]
    JS["Agda.Compiler.JS.Compiler"]
    Serialise["Agda.TypeChecking.Serialise\n(encodeFile / decodeInterface)"]

    User -->|"protocol"| AgdaMain
    AgdaMain --> AgdaTop
    EmacsMode -->|"protocol"| AgdaTop
    AgdaTop --> Imports
    Imports --> Parser
    Parser -->|"C.Module"| ScopeCheck
    ScopeCheck -->|"A.Declaration"| TypeCheck
    TypeCheck -->|"runs in"| TCMonad
    TypeCheck -->|"persists state"| Serialise
    TypeCheck --> Backends
    Backends --> GHC
    Backends --> JS
```

Sources: [src/data/emacs-mode/agda2-mode.el:1-180]()

---

## Syntax Layers

Agda uses four distinct internal representations of syntax. Source code is progressively translated through each layer.

**Syntax translation pipeline diagram** — maps translation stages to concrete Haskell modules, datatypes, and functions.

```mermaid
flowchart LR
    Source["Source file\n(.agda)"]
    ConcreteAST["Concrete AST\nAgda.Syntax.Concrete\nC.Module / C.Expr"]
    AbstractAST["Abstract AST\nAgda.Syntax.Abstract\nA.Declaration / A.Expr"]
    InternalAST["Internal AST\nAgda.Syntax.Internal\nTerm / Type"]
    TreelessAST["Treeless AST\nAgda.Syntax.Treeless\nTTerm"]

    Source -->|"Agda.Syntax.Parser\n(parseFile)"| ConcreteAST
    ConcreteAST -->|"ToAbstract\n(scope checking)"| AbstractAST
    AbstractAST -->|"checkDecl / checkExpr\n(type checking)"| InternalAST
    InternalAST -->|"Agda.Compiler.ToTreeless\n(compilation)"| TreelessAST
    TreelessAST -->|"Backends"| Target["Compiled output\n(.hs / .js)"]
```

| Layer | Module | Key Types |
|---|---|---|
| Concrete | `Agda.Syntax.Concrete` | `C.Module`, `C.Declaration`, `C.Expr` |
| Abstract | `Agda.Syntax.Abstract` | `A.Declaration`, `A.Expr`, `A.QName` |
| Internal | `Agda.Syntax.Internal` | `Term`, `Type`, `Sort`, `Tele` |
| Treeless | `Agda.Syntax.Treeless` | `TTerm`, `CompiledClauses` |

Reverse translation for display:
- `InternalToAbstract` (`reify`) — converts internal terms to abstract [src/full/Agda/TypeChecking/Conversion.hs:26]().
- `AbstractToConcrete` — converts abstract to concrete.

Sources: [src/full/Agda/TypeChecking/Conversion.hs:26-30]()

---

## Type Checking System

The type checker runs inside the `TCM` monad, which threads a `TCState` value.

**Type checking state structure diagram**

```mermaid
graph TD
    TCState["TCState\n(Agda.TypeChecking.Monad.Base:174-177)"]
    Persistent["stPersistentState\nPersistentTCState"]
    PreScope["stPreScopeState\nPreScopeState"]
    PostScope["stPostScopeState\nPostScopeState"]
    Session["stPersistentSession\nSessionState"]

    TCState --> Persistent
    TCState --> PreScope
    TCState --> PostScope
    Persistent --> Session
```

The main type checking entry point utilizes `Agda.TheTypeChecker`.

For more details see [Type Checking System](#2) and [Type Checking Monad](#2.1).

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:174-177]()

---

## Verification System

Verification passes ensure the correctness of definitions beyond basic typing.

| Pass | Purpose | Wiki |
|---|---|---|
| Termination checking | Ensures functions terminate via size-change principle. | [Termination Checking](#3.1) |
| Positivity checking | Ensures inductive types are strictly positive. | [Positivity Checking](#3.2) |
| Rewriting system | Handles user-defined rewrite rules. | [Rewriting System](#3.3) |

Sources: [src/full/Agda/TypeChecking/Rules/Term.hs:60-61]()

---

## Compilation System

Compilation is managed by the `Backend` interface. Backends translate the Internal AST to the Treeless IR before generating target code.

| Backend | Module | Output |
|---|---|---|
| GHC/MAlonzo | `Agda.Compiler.MAlonzo.Compiler` | Haskell source [Agda.cabal:161-162](). |
| JavaScript | `Agda.Compiler.JS.Compiler` | JS modules [Agda.cabal:114-116](). |
| LaTeX | `Agda.Interaction.Highlighting.LaTeX.Backend` | LaTeX source [Agda.cabal:117-118](). |

For more details see [Compilation System](#4).

Sources: [Agda.cabal:114-162]()

---

## Interaction System

The interaction system connects Agda to external editors and project management.

| Component | Description | Wiki |
|---|---|---|
| Emacs Mode | Goal-driven development via `agda2-mode.el` [src/data/emacs-mode/agda2-mode.el:1-10](). | [Emacs Integration](#5.1) |
| Library System | Manages `.agda-lib` files and dependencies. | [Library Management](#5.3) |
| Options System | Handles `CommandLineOptions` and `PragmaOptions`. | [Command-Line Options and Warnings](#5.4) |
| Mimer | Auto-proof search facility. | [Auto Proof Search (Mimer)](#5.5) |

Sources: [src/data/emacs-mode/agda2-mode.el:1-10]()

---

## Data Files

Agda bundles essential data files for its operation.

| Path | Contents |
|---|---|
| `src/data/emacs-mode/` | Elisp files for editor support [Agda.cabal:103-111](). |
| `src/data/lib/prim/` | Primitive Agda modules and built-ins [Agda.cabal:120-160](). |
| `src/data/JS/` | Runtime for the JavaScript backend [Agda.cabal:114-116](). |
| `src/data/latex/` | Style files for LaTeX output [Agda.cabal:117-118](). |

Sources: [Agda.cabal:103-160]()

---

## Build and Development

Agda is built using Cabal or Stack [Agda.cabal:1-100]().
- **Executables**: `agda`, `agda-mode`.

For more details see [Build and Development](#6).

Sources: [Agda.cabal:1-100]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/language/coinduction.flags](doc/user-manual/language/coinduction.flags)
- [doc/user-manual/language/coinduction.lagda.rst](doc/user-manual/language/coinduction.lagda.rst)
- [doc/user-manual/language/copatterns.lagda.rst](doc/user-manual/language/copatterns.lagda.rst)
- [doc/user-manual/language/coverage-checking.lagda.rst](doc/user-manual/language/coverage-checking.lagda.rst)
- [doc/user-manual/language/cubical.lagda.rst](doc/user-manual/language/cubical.lagda.rst)
- [doc/user-manual/language/data-types.lagda.rst](doc/user-manual/language/data-types.lagda.rst)
- [doc/user-manual/language/flat.lagda.rst](doc/user-manual/language/flat.lagda.rst)
- [doc/user-manual/language/function-types.lagda.rst](doc/user-manual/language/function-types.lagda.rst)
- [doc/user-manual/language/generalization-of-declared-variables.lagda.rst](doc/user-manual/language/generalization-of-declared-variables.lagda.rst)
- [doc/user-manual/language/guarded.lagda.rst](doc/user-manual/language/guarded.lagda.rst)
- [doc/user-manual/language/implicit-arguments.lagda.rst](doc/user-manual/language/implicit-arguments.lagda.rst)
- [doc/user-manual/language/index.rst](doc/user-manual/language/index.rst)
- [doc/user-manual/language/instance-arguments.lagda.rst](doc/user-manual/language/instance-arguments.lagda.rst)
- [doc/user-manual/language/lambda-abstraction.lagda.rst](doc/user-manual/language/lambda-abstraction.lagda.rst)
- [doc/user-manual/language/let-and-where.lagda.rst](doc/user-manual/language/let-and-where.lagda.rst)
- [doc/user-manual/language/lexical-structure.lagda.rst](doc/user-manual/language/lexical-structure.lagda.rst)
- [doc/user-manual/language/mixfix-operators.lagda.rst](doc/user-manual/language/mixfix-operators.lagda.rst)
- [doc/user-manual/language/modalities.lagda.rst](doc/user-manual/language/modalities.lagda.rst)
- [doc/user-manual/language/module-system.lagda.rst](doc/user-manual/language/module-system.lagda.rst)
- [doc/user-manual/language/polarity.lagda.rst](doc/user-manual/language/polarity.lagda.rst)
- [doc/user-manual/language/prop.lagda.rst](doc/user-manual/language/prop.lagda.rst)
- [doc/user-manual/language/record-types.lagda.rst](doc/user-manual/language/record-types.lagda.rst)
- [doc/user-manual/language/runtime-irrelevance.lagda.rst](doc/user-manual/language/runtime-irrelevance.lagda.rst)
- [doc/user-manual/language/sort-system.lagda.rst](doc/user-manual/language/sort-system.lagda.rst)
- [doc/user-manual/language/two-level.lagda.rst](doc/user-manual/language/two-level.lagda.rst)
- [doc/user-manual/language/universe-levels.lagda.rst](doc/user-manual/language/universe-levels.lagda.rst)
- [doc/user-manual/tools/compilers.lagda.rst](doc/user-manual/tools/compilers.lagda.rst)
- [doc/user-manual/unicode-symbols-sphinx.tex.txt](doc/user-manual/unicode-symbols-sphinx.tex.txt)
- [src/data/lib/prim/Agda/Builtin/Cubical/Glue.agda](src/data/lib/prim/Agda/Builtin/Cubical/Glue.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/HCompU.agda](src/data/lib/prim/Agda/Builtin/Cubical/HCompU.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/Path.agda](src/data/lib/prim/Agda/Builtin/Cubical/Path.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/Sub.agda](src/data/lib/prim/Agda/Builtin/Cubical/Sub.agda)
- [src/data/lib/prim/Agda/Primitive/Cubical.agda](src/data/lib/prim/Agda/Primitive/Cubical.agda)
- [test/Common/Path.agda](test/Common/Path.agda)
- [test/Fail/InferredLambdaOfNoFunctionType.agda](test/Fail/InferredLambdaOfNoFunctionType.agda)
- [test/Fail/InferredLambdaOfNoFunctionType.err](test/Fail/InferredLambdaOfNoFunctionType.err)
- [test/Fail/Issue1952.err](test/Fail/Issue1952.err)
- [test/Fail/Issue2288.agda](test/Fail/Issue2288.agda)
- [test/Fail/Issue2288.err](test/Fail/Issue2288.err)
- [test/Fail/Issue2480.err](test/Fail/Issue2480.err)
- [test/Fail/Issue3331.agda](test/Fail/Issue3331.agda)
- [test/Fail/Issue3331.err](test/Fail/Issue3331.err)
- [test/Fail/Issue3823.agda](test/Fail/Issue3823.agda)
- [test/Fail/Issue3824.agda](test/Fail/Issue3824.agda)
- [test/Fail/Issue3824.err](test/Fail/Issue3824.err)
- [test/Fail/Issue4530.agda](test/Fail/Issue4530.agda)
- [test/Fail/Issue4530.err](test/Fail/Issue4530.err)
- [test/Fail/Issue8698.agda](test/Fail/Issue8698.agda)
- [test/Fail/PostfixProjDisplay.agda](test/Fail/PostfixProjDisplay.agda)
- [test/Fail/PostfixProjDisplay.err](test/Fail/PostfixProjDisplay.err)
- [test/Fail/RsTSpanningComment.lagda.rst](test/Fail/RsTSpanningComment.lagda.rst)
- [test/LaTeXAndHTML/succeed/RsTQuotedDelim.lagda.rst](test/LaTeXAndHTML/succeed/RsTQuotedDelim.lagda.rst)
- [test/LaTeXAndHTML/succeed/TrailingColon.lagda.rst](test/LaTeXAndHTML/succeed/TrailingColon.lagda.rst)
- [test/Succeed/CubicalPrims.agda](test/Succeed/CubicalPrims.agda)
- [test/Succeed/Issue2288.agda](test/Succeed/Issue2288.agda)
- [test/Succeed/Issue2845.agda](test/Succeed/Issue2845.agda)
- [test/Succeed/Issue3399.agda](test/Succeed/Issue3399.agda)
- [test/Succeed/Issue3415.agda](test/Succeed/Issue3415.agda)
- [test/Succeed/Issue3437.agda](test/Succeed/Issue3437.agda)
- [test/Succeed/Issue4638.agda](test/Succeed/Issue4638.agda)
- [test/Succeed/Issue5317.agda](test/Succeed/Issue5317.agda)
- [test/Succeed/Issue5683.agda](test/Succeed/Issue5683.agda)
- [test/Succeed/Issue7001.agda](test/Succeed/Issue7001.agda)
- [test/Succeed/Issue8337.agda](test/Succeed/Issue8337.agda)
- [test/UserManual/Tests.hs](test/UserManual/Tests.hs)

</details>





This page provides an overview of the core features and capabilities of Agda, a dependently typed functional programming language and proof assistant. It covers the fundamental aspects that make Agda powerful for both programming and theorem proving, emphasizing core language features, verification subsystems, compilation pipelines, and interactive development tooling.

## Core Features

Agda incorporates several fundamental features that define its identity as a dependently typed programming language:

### Dependent Types

Dependent types are the cornerstone of Agda, allowing types to depend on values. This enables precise specifications and powerful theorem proving capabilities [doc/user-manual/language/runtime-irrelevance.lagda.rst:24-26]().

```agda
-- Example: Vector type depends on a length value
data Vec (A : Set) : ℕ → Set where
  []  : Vec A zero
  _∷_ : ∀ {n} → A → Vec A n → Vec A (suc n)
```

Sources: [doc/user-manual/language/runtime-irrelevance.lagda.rst:36-38](), [doc/user-manual/language/function-definitions.lagda.rst:89-91]()

### Universe Hierarchy and Polymorphism

Agda uses a hierarchy of universes (`Set`, `Set₁`, etc.) to avoid paradoxes. Universe polymorphism allows definitions to be generic over levels, using the `Level` type and `lsuc` / `_⊔_` operators [doc/user-manual/language/built-ins.lagda.rst:83-88]().

```agda
-- Universe polymorphic identity function
id : ∀ {ℓ} {A : Set ℓ} → A → A
id x = x
```

Sources: [doc/user-manual/language/built-ins.lagda.rst:83-88](), [doc/user-manual/language/universe-levels.lagda.rst:1-50]()

### Pattern Matching and Inductive Definitions

Agda provides powerful pattern matching capabilities, including:
- **Dot patterns**: Represent values forced by other patterns [doc/user-manual/language/function-definitions.lagda.rst:77-84]().
- **Absurd patterns**: Used when a case is impossible [doc/user-manual/language/function-definitions.lagda.rst:162-163]().
- **As-patterns**: Naming a pattern for reuse in the RHS [doc/user-manual/language/function-definitions.lagda.rst:191-193]().
- **Copatterns**: Defining functions by their projections, essential for codata [doc/user-manual/language/record-types.lagda.rst:106-113]().

Sources: [doc/user-manual/language/function-definitions.lagda.rst:15-34](), [doc/user-manual/language/record-types.lagda.rst:128-132]()

### Implicit Arguments

Agda supports implicit arguments, which are automatically inferred by the type checker. These are enclosed in curly braces `{}`. Instance arguments, enclosed in double curly braces `{{}}` or unicode braces `⦃⦄`, are a special kind of implicit argument solved by a dedicated instance resolution algorithm, similar to Haskell's type classes [doc/user-manual/language/instance-arguments.lagda.rst:24-29]().

```agda
-- Implicit argument {A} for the type of list elements
_++_ : ∀ {A : Set} → List A → List A → List A
[]       ++ ys = ys
(x ∷ xs) ++ ys = x ∷ (xs ++ ys)

-- Instance argument {{Monoid A}} for a Monoid instance
record Monoid {a} (A : Set a) : Set a where
  field
    mempty : A
    _<>_   : A → A → A

open Monoid {{...}} public

mempty : ∀ {a} {A : Set a} → {{Monoid A}} → A
_<>_   : ∀ {a} {A : Set a} → {{Monoid A}} → A → A → A
```

Sources: [doc/user-manual/language/instance-arguments.lagda.rst:24-29](), [doc/user-manual/language/instance-arguments.lagda.rst:147-151](), [doc/user-manual/language/instance-arguments.lagda.rst:161-173]()

### Mixfix Operators

Agda allows defining custom operators with arbitrary "holes" indicated by underscores `_`. These mixfix operators can have user-defined precedence and associativity, enabling highly readable mathematical notation [doc/user-manual/language/mixfix-operators.lagda.rst:17-22]().

```agda
-- Example: if_then_else_ as a mixfix operator
if_then_else_ : {A : Set} → Bool → A → A → A
if true then x else y = x
if false then x else y = y

-- Infix operator with custom precedence and associativity
infixr 5 _∷_
```

Sources: [doc/user-manual/language/mixfix-operators.lagda.rst:17-22](), [doc/user-manual/language/mixfix-operators.lagda.rst:70-71](), [doc/user-manual/language/mixfix-operators.lagda.rst:149-150]()

### Coinduction

Agda supports coinductive types and corecursive definitions, which are essential for modeling infinite structures and processes. The productivity checker ensures that corecursive definitions are well-founded. Coinductive records are declared with the `coinductive` keyword [doc/user-manual/language/coinduction.lagda.rst:38-42]().

```agda
-- Coinductive Stream type
record Stream (A : Set) : Set where
  coinductive
  field
    hd : A
    tl : Stream A

-- Corecursive definition of an infinite stream
repeat : {A : Set} (a : A) -> Stream A
hd (repeat a) = a
tl (repeat a) = repeat a
```

Sources: [doc/user-manual/language/coinduction.lagda.rst:38-42](), [doc/user-manual/language/coinduction.lagda.rst:64-66]()

### Module System

Agda's module system provides mechanisms for structuring code, managing namespaces, and controlling visibility. It supports hierarchical modules, `open` directives, and fine-grained control over imported names using `using`, `hiding`, and `renaming` clauses [doc/user-manual/language/module-system.lagda.rst:15-20]().

```agda
module Main where

  module B where
    f : Nat → Nat
    f n = suc n

  open B using (f) renaming (f to g)

  test : Nat → Nat
  test x = g (f x) -- 'f' refers to Main.B.f, 'g' refers to Main.B.f via renaming
```

Sources: [doc/user-manual/language/module-system.lagda.rst:15-20](), [doc/user-manual/language/module-system.lagda.rst:93-99]()

### Record System

Agda's record system supports:
- **Named fields** and implicit arguments for projections [doc/user-manual/language/record-types.lagda.rst:42-59]().
- **Eta-equality**: Records are definitionally equal to the construction from their projections [doc/user-manual/language/record-types.lagda.rst:163-165]().
- **Instance fields**: Supporting type-class like behavior [doc/user-manual/language/instance-arguments.lagda.rst:147-151]().

Sources: [doc/user-manual/language/record-types.lagda.rst:19-46](), [doc/user-manual/language/instance-arguments.lagda.rst:161-173]()

## Type System and Verification

Agda's type system ensures logical consistency through several static checkers implemented in the type-checking pipeline.

### Verification Subsystems

Title: Static Verification and Core Logic Architecture

```mermaid
graph TD
    subgraph StaticVerification["Static Verification Subsystems"]
        TermCheck["Agda.TypeChecking.Termination (termDecl)"]
        PosCheck["Agda.TypeChecking.Positivity (checkStrictlyPositive)"]
        CovCheck["Agda.TypeChecking.Coverage (coverageCheck)"]
    end

    subgraph CoreLogic["Core Logic Features"]
        CTT["Cubical Type Theory (primTransp / primHComp)"]
        Erasure["Runtime Irrelevance (@0 / @erased)"]
        Rewrite["User-Defined Rewriting (REWRITE pragma)"]
    end

    TermCheck --> LogicalConsistency["Logical Consistency"]
    PosCheck --> LogicalConsistency
    CovCheck --> LogicalConsistency
    CTT --> Univalence["Computational Univalence"]
```

Sources: [doc/user-manual/language/function-definitions.lagda.rst:55-65](), [doc/user-manual/language/pragmas.lagda.rst:41-43](), [doc/user-manual/language/cubical.lagda.rst:83-92]()

### Termination and Positivity
- **Termination Checker**: Uses the size-change principle to ensure recursive functions terminate [doc/user-manual/language/function-definitions.lagda.rst:63-64]().
- **Positivity Checker**: Ensures inductive types are strictly positive to prevent Russell-style paradoxes [doc/user-manual/language/pragmas.lagda.rst:41-42]().

Sources: [doc/user-manual/language/function-definitions.lagda.rst:55-65](), [doc/user-manual/language/pragmas.lagda.rst:41-43]()

### Rewriting System
Users can extend the definitional equality of Agda using the `REWRITE` pragma, allowing custom reduction rules [doc/user-manual/language/pragmas.lagda.rst:57-57]().

Sources: [doc/user-manual/language/pragmas.lagda.rst:57-57]()

## Compilation System

Agda translates high-level code into executable forms via different backends operating on the treeless intermediate representation.

### Compilation Pipeline

Title: Compilation Pipeline and Backend Architecture

```mermaid
flowchart TD
    subgraph Frontend["Agda Frontend & Type Checker"]
        AgdaSource["Agda Source (.agda)"]
        TypeChecker["Type Checker / Scope Checker"]
        InternalSyntax["Internal Syntax Representation"]
    end

    subgraph Intermediate["Intermediate Representation"]
        InternalSyntax --> ToTreeless["Agda.Compiler.Treeless (toTreeless)"]
        ToTreeless --> TreelessIR["Treeless IR (TTerm / CompiledClauses)"]
        TreelessIR --> Optimizations["Optimizations (Erasure, Inlining)"]
    end

    subgraph Backends["Compiler Backends"]
        Optimizations --> GHCBackend["Agda.Compiler.MAlonzo (ghcBackend)"]
        Optimizations --> JSBackend["Agda.Compiler.JS (jsBackend)"]
        
        GHCBackend --> HaskellExec["Haskell Executable (MAlonzo Runtime)"]
        JSBackend --> BrowserCode["JavaScript Output (ES6 / CommonJS)"]
    end
```

Sources: [doc/user-manual/tools/compilers.lagda.rst:27-59](), [doc/user-manual/tools/compilers.lagda.rst:142-176]()

- **GHC Backend (MAlonzo)**: Compiles Agda to Haskell. Supports strictness flags and FFI via `COMPILE GHC` [doc/user-manual/tools/compilers.lagda.rst:27-59]().
- **JavaScript Backend**: Targets modern JS (ES6) or older formats. Useful for web-based proofs [doc/user-manual/tools/compilers.lagda.rst:142-176]().
- **Erasure**: The `@0` or `@erased` annotation ensures data is removed at runtime, preventing space leaks in proofs [doc/user-manual/language/runtime-irrelevance.lagda.rst:24-42]().

Sources: [doc/user-manual/tools/compilers.lagda.rst:64-95](), [doc/user-manual/language/runtime-irrelevance.lagda.rst:58-86]()

## Cubical Agda

Agda supports Cubical Type Theory, which provides a computational foundation for Homotopy Type Theory (HoTT) [doc/user-manual/language/cubical.lagda.rst:57-62]().

- **Interval Type (`I`)**: A special sort `IUniv` representing the unit interval [doc/user-manual/language/cubical.lagda.rst:135-141]().
- **Path Types**: Heterogeneous equality represented as functions from the interval [doc/user-manual/language/cubical.lagda.rst:178-190]().
- **Primitives**: `transp` (transport) and `hcomp` (homogeneous composition) for Kan operations [doc/user-manual/language/cubical.lagda.rst:83-92]().

Sources: [doc/user-manual/language/cubical.lagda.rst:57-72](), [doc/user-manual/language/cubical.lagda.rst:148-174](), [src/data/lib/prim/Agda/Primitive/Cubical.agda:68-69]()

## Interaction and Development

Agda is designed for **interactive development**, primarily through Emacs or VS Code [doc/user-manual/language/instance-arguments.lagda.rst:41-43]().

- **Goals and Holes**: Using `?` to create interactive points for refinement [doc/user-manual/language/module-system.lagda.rst:85-88]().
- **Case Splitting**: Automatically generating patterns for a variable (`C-c C-c`).
- **Auto-Proof Search (Mimer)**: Searching for terms that satisfy a goal (`C-c C-a`).
- **Unicode Input**: The `agda-input` method allows typing symbols like `∀` or `→` using LaTeX-like sequences [doc/user-manual/language/instance-arguments.lagda.rst:41-43]().

Sources: [doc/user-manual/language/instance-arguments.lagda.rst:41-43](), [doc/user-manual/language/lexical-structure.lagda.rst:112-118]()

## Summary of Language Options

| Flag | Purpose |
| :--- | :--- |
| `--cubical` | Enables Cubical Type Theory features [doc/user-manual/language/cubical.lagda.rst:70-72]() |
| `--erasure` | Enables `@0` annotations for runtime irrelevance [doc/user-manual/language/runtime-irrelevance.lagda.rst:31-32]() |
| `--without-K` | Disables Axiom K for HoTT compatibility [doc/user-manual/language/runtime-irrelevance.lagda.rst:53-53]() |
| `--rewriting` | Allows user-defined rewrite rules [doc/user-manual/language/built-ins.lagda.rst:3-3]() |
| `--guardedness` | Enables coinductive records and guarded recursion [doc/user-manual/language/record-types.lagda.rst:3-3]()

Sources: [doc/user-manual/language/index.rst:7-60](), [doc/user-manual/language/pragmas.lagda.rst:20-67]()

---

# Page: Repository Layout and Getting Started

# Repository Layout and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [benchmark/nofib/N-queens.agda](benchmark/nofib/N-queens.agda)
- [doc/user-manual/getting-started/installation-troubleshooting.rst](doc/user-manual/getting-started/installation-troubleshooting.rst)
- [doc/user-manual/getting-started/installation.rst](doc/user-manual/getting-started/installation.rst)
- [doc/user-manual/tools/cabal-flags.rst](doc/user-manual/tools/cabal-flags.rst)
- [doc/user-manual/tools/debugging.rst](doc/user-manual/tools/debugging.rst)
- [doc/user-manual/tools/generating-html.rst](doc/user-manual/tools/generating-html.rst)
- [doc/user-manual/tools/generating-latex.rst](doc/user-manual/tools/generating-latex.rst)
- [doc/user-manual/tools/index.rst](doc/user-manual/tools/index.rst)
- [doc/user-manual/tools/interface-files.rst](doc/user-manual/tools/interface-files.rst)
- [doc/user-manual/tools/package-system.rst](doc/user-manual/tools/package-system.rst)
- [doc/user-manual/tools/performance.rst](doc/user-manual/tools/performance.rst)
- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/patches/agda-categories-use-vendored-std-lib.patch](ecosystem/patches/agda-categories-use-vendored-std-lib.patch)
- [examples/Makefile](examples/Makefile)
- [examples/compiler/Not-named-according-to-the-Haskell-lexical-syntax.agda](examples/compiler/Not-named-according-to-the-Haskell-lexical-syntax.agda)
- [examples/compiler/main.agda](examples/compiler/main.agda)
- [examples/simple-lib/Lib/IO.agda](examples/simple-lib/Lib/IO.agda)
- [examples/simple-lib/Lib/List.agda](examples/simple-lib/Lib/List.agda)
- [examples/simple-lib/Lib/Maybe.agda](examples/simple-lib/Lib/Maybe.agda)
- [test/Fail/Issue8704-false.agda](test/Fail/Issue8704-false.agda)
- [test/Fail/Issue8704-false.err](test/Fail/Issue8704-false.err)
- [test/Fail/Issue8828-abstract.agda](test/Fail/Issue8828-abstract.agda)
- [test/Fail/Issue8828-abstract.err](test/Fail/Issue8828-abstract.err)
- [test/Fail/Issue8828-module.agda](test/Fail/Issue8828-module.agda)
- [test/Fail/Issue8828-module.err](test/Fail/Issue8828-module.err)
- [test/Fail/Issue8828-opaque.agda](test/Fail/Issue8828-opaque.agda)
- [test/Fail/Issue8828-opaque.err](test/Fail/Issue8828-opaque.err)
- [test/Fail/MetasSolvedInAbstractBlock.agda](test/Fail/MetasSolvedInAbstractBlock.agda)
- [test/Fail/MetasSolvedInAbstractBlock.err](test/Fail/MetasSolvedInAbstractBlock.err)
- [test/LibSucceed/Issue1382.agda](test/LibSucceed/Issue1382.agda)
- [test/LibSucceed/Issue421.agda](test/LibSucceed/Issue421.agda)
- [test/LibSucceed/Issue784/Values.agda](test/LibSucceed/Issue784/Values.agda)
- [test/LibSucceed/Issue846/DivModUtils.agda](test/LibSucceed/Issue846/DivModUtils.agda)
- [test/LibSucceed/Issue846/OldDivMod.agda](test/LibSucceed/Issue846/OldDivMod.agda)
- [test/LibSucceed/SizeInconsistentMeta4.agda](test/LibSucceed/SizeInconsistentMeta4.agda)
- [test/doc/user-manual-covers-options.sh](test/doc/user-manual-covers-options.sh)

</details>



## Purpose and Scope
This document guides onboarding engineers through the structure of the Agda source repository (`https://github.com/agda/agda`), the layout of its major directories, its subsystems, and the workflows required to build, test, and install Agda from source.

Sources: [doc/user-manual/getting-started/installation.rst:41-49](), [flake.nix:1-167]()

---

## Top-Level Directory Structure
The Agda source repository is organized into several top-level directories separating compiler implementation, standard data files, test suites, documentation, and build configurations.

```mermaid
graph TD
    Root["agda_root"] --> Src["src"]
    Root --> Test["test"]
    Root --> Doc["doc"]
    Root --> Notes["notes"]
    Root --> Mk["mk"]
    Root --> Benchmark["benchmark"]
    Root --> Examples["examples"]
    Root --> Ecosystem["ecosystem"]
    
    Src --> SrcFull["src/full"]
    Src --> SrcData["src/data"]
    Src --> SrcMode["src/agda-mode"]
    Src --> SrcSetup["src/setup"]
    Src --> SrcSizeSolver["src/size-solver"]
    Src --> SrcReleaseTools["src/release-tools"]
    Src --> SrcAgdaBisect["src/agda-bisect"]
    
    Test --> TestSucceed["Succeed"]
    Test --> TestFail["Fail"]
    Test --> TestCompiler["Compiler"]
    Test --> TestInteraction["Interaction"]
    Test --> TestApi["api"]
    Test --> TestLibInteraction["lib-interaction"]
    Test --> TestLibSucceed["LibSucceed"]
    
    Doc --> DocManual["user-manual"]
    Notes --> DesignNotes["Design Documentation"]
    Mk --> BuildMk["Build Configurations"]
    Benchmark --> BenchSrc["Performance & Create"]
    Examples --> ExSrc["Sample Programs"]
    Ecosystem --> EcoLibs["External Libraries"]
```
*Figure 1: High-level repository layout bridging top-level directory names to their functional roles in the codebase.*

- **`src/full/`**: Contains the complete Haskell source code for the Agda compiler, type checker, syntax tree definitions, and backends [flake.nix:35]().
- **`src/data/`**: Houses runtime support files and the core library interface files that define Agda built-ins [flake.nix:37]().
- **`src/agda-mode/`**: Contains the Emacs Lisp code implementing the `agda-mode` interactive development environment interface [flake.nix:38]().
- **`src/setup/`**: Contains custom setup scripts (`Setup.hs`) used during the build process [src/setup/Agda/Setup.hs:1]().
- **`src/size-solver/`**: Contains the standalone size-solver utility [src/size-solver/Makefile:1]().
- **`src/release-tools/`**: Contains scripts used for Agda releases [src/release-tools/change-version.bash:1]().
- **`src/agda-bisect/`**: Contains the `agda-bisect` utility [src/agda-bisect/README.md:1]().
- **`test/`**: Contains the extensive test suite divided into categories such as `Succeed`, `Fail`, `Compiler`, `Interaction`, `api`, `lib-interaction`, and `LibSucceed` [test/api/Makefile:1](), [test/lib-interaction/Makefile:1](), [test/LibSucceed/Makefile:1]().
- **`doc/`**: Contains the Sphinx source files for the Agda User Manual (`doc/user-manual/`) [doc/user-manual/getting-started/installation.rst:1]().
- **`notes/`**: Developer design notes explaining metavariables, record compilation pipelines, and type-checking architectural decisions [notes/agda-releases.txt:1](), [notes/agda-releases-candidates.txt:1]().
- **`mk/`**: Build system helper scripts and configuration makefiles [Makefile:11-17]().
- **`benchmark/`**: Performance benchmarking harnesses and creation tools [benchmark/Makefile:1]().
- **`examples/`**: Sample Agda programs demonstrating language features and compiler targets [examples/Makefile:1]().
- **`ecosystem/`**: Contains external Agda libraries used for testing and development [.gitmodules:15-33]().

Sources: [flake.nix:34-38](), [src/setup/Agda/Setup.hs:1](), [src/size-solver/Makefile:1](), [src/release-tools/change-version.bash:1](), [src/agda-bisect/README.md:1](), [test/api/Makefile:1](), [test/lib-interaction/Makefile:1](), [test/LibSucceed/Makefile:1](), [doc/user-manual/getting-started/installation.rst:1](), [notes/agda-releases.txt:1](), [notes/agda-releases-candidates.txt:1](), [Makefile:11-17](), [benchmark/Makefile:1](), [examples/Makefile:1](), [.gitmodules:15-33]()

---

## Core Subsystems and Code Entity Mapping
The core compilation pipeline resides inside `src/full/Agda/`. The table and diagram below map architectural subsystems directly to their namespace paths and entry points in the source tree.

```mermaid
graph TD
    Engine["Agda.Compiler.Engine"] --> AgdaSyntax["Agda.Syntax"]
    Engine --> AgdaTypeChecking["Agda.TypeChecking"]
    Engine --> AgdaTermination["Agda.Termination"]
    Engine --> AgdaCompiler["Agda.Compiler"]
    Engine --> AgdaInteraction["Agda.Interaction"]
    Engine --> AgdaMimer["Agda.Mimer"]
    Engine --> AgdaUtils["Agda.Utils"]
    
    AgdaSyntax --> LexParse["Lexer, Parser, Abstract Syntax"]
    AgdaTypeChecking --> TCM["TCM Monad & Bidirectional Checker"]
    AgdaTermination --> TermPos["Size-Change Termination & Positivity"]
    AgdaCompiler --> Treeless["Treeless IR & Backends"]
    AgdaInteraction --> EmacsProt["Emacs Mode Protocol & Module Loader"]
    AgdaMimer --> ProofSearch["Automated Proof Search"]
    AgdaUtils --> CommonUtils["Common Utilities"]
```
*Figure 2: Subsystem-to-Code mapping for the Agda compiler pipeline under `src/full/Agda/`.*

| Subsystem | Primary Code Path (`src/full/Agda/`) | Key Modules & Responsibilities |
| :--- | :--- | :--- |
| **Syntax & Parsing** | `Agda/Syntax/` | `Parser/` (Alex lexer, Happy parser), `Concrete/`, `Abstract/`, `Internal/` AST definitions [src/full/Makefile:35-38](). |
| **Type Checking** | `Agda/TypeChecking/` | `Monad/` (TCM implementation), `Rules/` (Bidirectional typing), `Reduce/` (Normalization), `Constraints/` (Metas and unification) [src/full/Makefile:48-51](). |
| **Verification** | `Agda/Termination/`, `Agda/TypeChecking/Positivity/` | Size-change termination checker, strict positivity checker, rewriting system [src/full/Makefile:54-56](). |
| **Compilation** | `Agda/Compiler/` | Treeless intermediate representation (`Treeless/`), GHC backend (`MAlonzo/`), JavaScript backend, LaTeX/HTML backends [src/full/Makefile:71-73](). |
| **Interaction** | `Agda/Interaction/` | Emacs mode communication protocol, module loading (`Import.hs`), command-line options (`Options.hs`) [src/full/Makefile:59-61](). |
| **Mimer (Proof Search)** | `Agda/Mimer/` | Automated proof search system [src/full/Makefile:24](). |
| **Utilities** | `Agda/Utils/` | Common utility functions and data structures (e.g., `List`, `Maybe`, `IO`) [src/full/Makefile:19](). |

Sources: [flake.nix:35](), [src/full/Makefile:19-73]()

---

## Build Systems and Installation Workflows
Agda can be built and developed using Cabal, Stack, or Nix. The repository provides configuration files for all standard Haskell build environments.

### Nix Development Environment
For developers using Nix, `flake.nix` provides complete development shells and pre-configured package variants (`Agda-base`, `Agda-debug`, `Agda-dev-shell`) [flake.nix:64-162]().
- Entering the development shell:
  ```bash
  nix develop
  ```
- Building the minimal Agda package:
  ```bash
  nix build .#Agda-minimal
  ```
- Building with specific flags, e.g., running tests:
  ```bash
  nix build .#test -L
  ```
Sources: [flake.nix:64-162](), [HACKING.md:43-67]()

### Cabal and Stack Build Workflows
Agda uses standard Cabal metadata (`Agda.cabal`) [flake.nix:39]() and Stack configurations (`stack.yaml`). The top-level `Makefile` orchestrates builds using either Cabal or Stack [Makefile:11-12]().

1.  **Install Agda with standard flags**:
    ```bash
    make install
    ```
    This command uses either `stack install` or `cabal install` based on the presence of `stack.yaml` [Makefile:130-134](). It also ensures the Git hash is correctly embedded in the version information [Makefile:129]().

2.  **Install Agda dependencies**:
    ```bash
    make install-deps
    ```
    This installs only the dependencies using `stack` or `cabal` [Makefile:161-169]().

3.  **Fast install (no optimizations, with tests)**:
    ```bash
    make fast-install
    ```
    This uses `-O0` for GHC and enables tests [Makefile:65-68]().

4.  **Quick install (no optimizations, no tests)**:
    ```bash
    make quick-install
    ```
    This uses `-O0` for GHC and disables tests [Makefile:60-63]().

**Cabal Flags**: Several Cabal flags can be used to customize the build, such as `debug`, `enable-cluster-counting`, and `optimise-heavily` [HACKING.md:75-128](). These can be set with `-f` for Cabal or `--flag Agda:` for Stack [HACKING.md:130-137]().

Sources: [Makefile:11-12](), [Makefile:60-68](), [Makefile:129-134](), [Makefile:161-169](), [HACKING.md:75-137]()

### Emacs Mode Setup
After compiling and installing the `agda` binary, configure the Emacs interface by running:
```bash
agda --setup --emacs-mode compile --emacs-mode setup
```
This command is part of the `make install` target [Makefile:135](). It compiles the Emacs mode and sets up necessary files.

Sources: [Makefile:135]()

---

# Page: Type Checking System

# Type Checking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Highlighting/FromAbstract.hs](src/full/Agda/Interaction/Highlighting/FromAbstract.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Abstract.hs](src/full/Agda/Syntax/Abstract.hs)
- [src/full/Agda/Syntax/Abstract/Views.hs](src/full/Agda/Syntax/Abstract/Views.hs)
- [src/full/Agda/Syntax/Concrete.hs](src/full/Agda/Syntax/Concrete.hs)
- [src/full/Agda/Syntax/Concrete/Definitions.hs](src/full/Agda/Syntax/Concrete/Definitions.hs)
- [src/full/Agda/Syntax/Concrete/Generic.hs](src/full/Agda/Syntax/Concrete/Generic.hs)
- [src/full/Agda/Syntax/Concrete/Pretty.hs](src/full/Agda/Syntax/Concrete/Pretty.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Parser/Lexer.x](src/full/Agda/Syntax/Parser/Lexer.x)
- [src/full/Agda/Syntax/Parser/Parser.y](src/full/Agda/Syntax/Parser/Parser.y)
- [src/full/Agda/Syntax/Parser/Tokens.hs](src/full/Agda/Syntax/Parser/Tokens.hs)
- [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs](src/full/Agda/Syntax/Translation/AbstractToConcrete.hs)
- [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs](src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Decl.hs](src/full/Agda/TypeChecking/Rules/Decl.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



This page provides a high-level overview of Agda's type checking pipeline, describing how source code flows from parsing through scope checking, type checking, and into internal representation, and how the major type-checking components interact.

For deeper documentation of specific subsystems, see:
- [Type Checking Monad](#2.1) — Document the `TCM` in detail: `TCState`, `TCEnv`, `SessionState`, `PersistentTCState`, and monadic infrastructure.
- [Syntax Translation Pipeline](#2.2) — Describe multi-stage translation: `ToAbstract`, `checkDecls`, `InternalToAbstract`, and `AbstractToConcrete`.
- [Scope Resolution and Operators](#2.3) — Document scope management: `Scope`, `ScopeInfo`, `ScopeM`, name resolution, and mixfix operator parsing.
- [Term Reduction and Normalization](#2.4) — Document reduction mechanisms: WHNF, full normalization, `ReduceM`, metavariables, and `Blocked`.
- [Pattern Matching and Coverage Checking](#2.5) — Document pattern matching and coverage: `coverageCheck`, `SplitTree`, `SplitClause`, and dependent unification.
- [Record Types](#2.6) — Document record handling: `isRecord`, `isRecordType`, eta-expansion/contraction, and projection types.
- [Context Management](#2.7) — Document context handling: `MonadAddContext`, checkpoints, module checkpoints, and `underAbstraction`.
- [Internal Type Checking and Term Abstraction](#2.8) — Document bidirectional internal type checker: `CheckInternal`, `Action`, `checkType`, and `infer`.
- [Variable Generalization](#2.9) — Document variable generalization: `generalizeType`, `generalizeTelescope`, and substitution construction.
- [Cubical Type Theory](#2.10) — Document Cubical Agda primitives: `primTransp`, `primHComp`, Kan operations, and `NamesT`.
- [Metavariables, Constraints, and Instance Search](#2.11) — Document conversion checking, metavariables, constraint solver, instance search, and reflection.
- [Sorts, Levels, Modalities, and Sized Types](#2.12) — Document sort systems, universe levels, modality handling, and sized-types constraint solver.

---

## Syntax Layers and Translation Flow

Agda maintains three primary syntax representations as source code moves through the pipeline:
1. **Concrete Syntax** (`Agda.Syntax.Concrete`): The raw parsed AST, including surface syntax and raw operator applications.
2. **Abstract Syntax** (`Agda.Syntax.Abstract`): Desugared and scope-resolved syntax where names are qualified with unique identifiers and operator precedences are resolved.
3. **Internal Syntax** (`Agda.Syntax.Internal`): The dependently typed core language using De Bruijn indices, explicit substitutions, and metavariables (`MetaV`).

**Title: Type Checking Pipeline — Stages to Code Entities**

```mermaid
flowchart TD
  src["Source .agda file"]
  parser["Syntax.Parser.Parser\nmoduleParser / exprParser"]
  conc["Syntax.Concrete\nC.Declaration / C.Expr"]
  nice["Syntax.Concrete.Definitions\nniceDecls / NiceDeclaration"]
  c2a["Syntax.Translation.ConcreteToAbstract\nToAbstract typeclass / ScopeM"]
  abst["Syntax.Abstract\nA.Declaration / A.Expr"]
  decl["TypeChecking.Rules.Decl\ncheckDecls / checkDecl / checkDeclCached"]
  fundef["TypeChecking.Rules.Def\ncheckFunDef / checkFunDef'"]
  termrule["TypeChecking.Rules.Term\ncheckExpr / isType_"]
  intern["Syntax.Internal\nTerm / Type / Sort / Clause"]
  sig["TypeChecking.Monad.Signature\naddConstant / Signature"]

  src --> parser
  parser --> conc
  conc --> nice
  nice --> c2a
  c2a --> abst
  abst --> decl
  decl --> fundef
  decl --> termrule
  fundef --> termrule
  termrule --> intern
  intern --> sig
```

Sources: [src/full/Agda/Syntax/Concrete.hs:1-50](), [src/full/Agda/Syntax/Abstract.hs:1-50](), [src/full/Agda/Syntax/Internal.hs:1-60](), [src/full/Agda/Syntax/Concrete/Definitions.hs:1-50](), [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:6-15](), [src/full/Agda/TypeChecking/Rules/Decl.hs:141-144](), [src/full/Agda/TypeChecking/Rules/Def.hs:89-126](), [src/full/Agda/TypeChecking/Rules/Term.hs:100-113](), [src/full/Agda/TypeChecking/Monad/Signature.hs:157-187]()

---

## Overview of Major Subsystems

### Type Checking Monad
All type-checking operations execute within the Type Checking Monad (`TCM`), which bundles state (`TCState`), read-only environment (`TCEnv`), and error handling (`MonadError TCErr`) [src/full/Agda/TypeChecking/Monad/Base.hs:174-177](). For details, see [Type Checking Monad](#2.1).

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:174-177]()

### Syntax Translation Pipeline
Source code progresses from concrete text through Alex/Happy parsing, nicification, concrete-to-abstract translation (`ToAbstract`), and abstract-to-internal checking (`checkDecl`) [src/full/Agda/TypeChecking/Rules/Decl.hs:141-148](). The `InternalToAbstract` class is used for reifying internal syntax back to abstract syntax for display purposes [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177](). For details, see [Syntax Translation Pipeline](#2.2).

Sources: [src/full/Agda/TypeChecking/Rules/Decl.hs:141-148](), [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177]()

### Scope Resolution and Operators
Name resolution, module copying, import directives, and mixfix operator parsing are managed via `ScopeInfo` and the `ScopeM` monad. For details, see [Scope Resolution and Operators](#2.3).

Sources: [src/full/Agda/Syntax/Scope/Base.hs:1-50]()

### Term Reduction and Normalization
Terms are evaluated to weak-head normal form (WHNF) or fully normalized using `ReduceM` while handling metavariable instantiations and blocking conditions (`Blocked`). The `applyTermE` function in `Agda.TypeChecking.Substitute` is central to applying eliminations and reducing terms [src/full/Agda/TypeChecking/Substitute.hs:67-94](). For details, see [Term Reduction and Normalization](#2.4).

Sources: [src/full/Agda/TypeChecking/Substitute.hs:67-94]()

### Pattern Matching and Coverage Checking
Function definitions defined by pattern matching undergo coverage checking (`coverageCheck`), unification of dependent indices (`unifyIndices`), and left-hand side checking (`checkLeftHandSide`) [src/full/Agda/TypeChecking/Rules/LHS.hs:5-13](). The `LHSContext` record holds read-only state for the LHS checker [src/full/Agda/TypeChecking/Rules/LHS.hs:108-112](). For details, see [Pattern Matching and Coverage Checking](#2.5).

Sources: [src/full/Agda/TypeChecking/Rules/LHS.hs:5-13](), [src/full/Agda/TypeChecking/Rules/LHS.hs:108-112]()

### Record Types
Record definitions manage projections, eta-expansion and contraction, singleton record detection, and projection patterns. The `canProject` function in `Agda.TypeChecking.Substitute` is used to retrieve fields from record or constructed values [src/full/Agda/TypeChecking/Substitute.hs:106-121](). For details, see [Record Types](#2.6).

Sources: [src/full/Agda/TypeChecking/Substitute.hs:106-121]()

### Context Management
Local variables, variable bindings, and typing contexts are manipulated via `MonadAddContext` and checkpoint mechanisms for saving and restoring state. For details, see [Context Management](#2.7).

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:1-50]()

### Internal Type Checking and Term Abstraction
The internal bidirectional type checker (`CheckInternal`) verifies terms directly in internal syntax, supporting rewrite and inspect idioms. The `isType_` function in `Agda.TypeChecking.Rules.Term` is a key entry point for checking if an expression is a type [src/full/Agda/TypeChecking/Rules/Term.hs:112-138](). For details, see [Internal Type Checking and Term Abstraction](#2.8).

Sources: [src/full/Agda/TypeChecking/Rules/Term.hs:112-138]()

### Variable Generalization
Automatic generalization of free variables in declarations is performed via `generalizeType` and `generalizeTelescope`. For details, see [Variable Generalization](#2.9).

Sources: [src/full/Agda/TypeChecking/Generalize.hs:1-50]()

### Cubical Type Theory
Cubical Agda primitive operations like `primTransp`, `primHComp`, and Path types are implemented with context-aware term construction in the `NamesT` monad. For details, see [Cubical Type Theory](#2.10).

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:1-50]()

### Metavariables, Constraints, and Instance Search
Unsolved holes are represented as metavariables managed by `MonadMetaSolver` [src/full/Agda/TypeChecking/MetaVars.hs:73-104](). The constraint solver handles equality checking (`compareTerm`) [src/full/Agda/TypeChecking/Conversion.hs:141-145]() and instance argument resolution. The `assignTerm` function is crucial for instantiating metavariables [src/full/Agda/TypeChecking/MetaVars.hs:153-156](). For details, see [Metavariables, Constraints, and Instance Search](#2.11).

Sources: [src/full/Agda/TypeChecking/MetaVars.hs:73-104](), [src/full/Agda/TypeChecking/Conversion.hs:141-145](), [src/full/Agda/TypeChecking/MetaVars.hs:153-156]()

### Sorts, Levels, Modalities, and Sized Types
Universe polymorphism, level arithmetic, relevance/modality tracking, and sized types constraints are processed across dedicated checking modules. The `setHardCompileTimeModeIfErased` function in `Agda.TypeChecking.Monad.Signature` demonstrates how modalities influence type checking behavior [src/full/Agda/TypeChecking/Monad/Signature.hs:91-100](). For details, see [Sorts, Levels, Modalities, and Sized Types](#2.12).

Sources: [src/full/Agda/TypeChecking/Sort.hs:1-50](), [src/full/Agda/TypeChecking/Monad/Signature.hs:91-100]()

---

# Page: Type Checking Monad

# Type Checking Monad

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/Env.hs](src/full/Agda/TypeChecking/Monad/Env.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Monad/Trace.hs](src/full/Agda/TypeChecking/Monad/Trace.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Pretty/Call.hs](src/full/Agda/TypeChecking/Pretty/Call.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



The Type Checking Monad (TCM) is the computational backbone of Agda's type checking system. It provides the execution environment for type checking, unification, constraint solving, term normalization, and metavariable instantiation. This document details the architectural structure of the TCM, including `TCState`, `TCEnv`, `SessionState`, `PersistentTCState`, the `ReadTCState` type class, initialization functions, the `PreScopeState` and `PostScopeState` structures, and the surrounding monadic infrastructure.

## Overview of the TCM in Agda's Architecture

All major operations in Agda's type checking, verification, and compilation pipelines run within the TCM or its variants (such as `ReduceM` or `CoverM`).

Diagram: TCM Architectural Overview
```mermaid
flowchart TD
    subgraph "Type Checking Infrastructure"
        TCM["TCM"]
        TCEnv["TCEnv"]
        TCState["TCState"]
        ReadTCState["ReadTCState"]
    end

    subgraph "Subsystems"
        TCM --> SynTrans["SyntaxTranslation"]
        TCM --> Reduction["TermReduction"]
        TCM --> Termination["TerminationChecker"]
        TCM --> Positivity["PositivityChecker"]
        TCM --> Treeless["TreelessIR"]
    end

    TCEnv --> TCM
    TCState --> TCM
    ReadTCState --> TCM
```

Sources:
- [src/full/Agda/TypeChecking/Monad/Base.hs:10-18]()
- [src/full/Agda/TypeChecking/Rules/Term.hs:3-75]()

---

## Monadic Infrastructure and Capability Classes

The TCM is built on top of standard monad transformer stacks (incorporating reader, state, writer, and exception transformers over `IO`), providing a rich collection of capability type classes that permit fine-grained access to parts of the environment and state.

Diagram: TCM Capability Hierarchy
```mermaid
flowchart TD
    subgraph "Type Classes"
        MonadTCM["MonadTCM"]
        MonadTCEnv["MonadTCEnv"]
        MonadTCState["MonadTCState"]
        ReadTCState["ReadTCState"]
        MonadReduce["MonadReduce"]
        MonadConstraint["MonadConstraint"]
        MonadMetaSolver["MonadMetaSolver"]
    end

    MonadTCM --> MonadTCEnv
    MonadTCM --> MonadTCState
    MonadTCM --> ReadTCState
    MonadTCM --> MonadReduce
    MonadTCM --> MonadConstraint
    MonadTCM --> MonadMetaSolver
```

### The `ReadTCState` Type Class
The `ReadTCState` type class provides scoped access to the global `TCState` and read-only access to session state parameters without permitting arbitrary global state corruption.

Sources:
- [src/full/Agda/TypeChecking/Monad/Base.hs:10-192]()
- [src/full/Agda/TypeChecking/Rules/Term.hs:3-112]()

---

## TCM State Hierarchy (`TCState`)

The global state of type checking is encapsulated in the `TCState` record [src/full/Agda/TypeChecking/Monad/Base.hs:174-177](), which is strictly partitioned into major sub-states.

Diagram: TCState Component Breakdown
```mermaid
flowchart TD
    subgraph "TCState Structure"
        TCSt["TCSt"]
        TCSt --> stPersistentState["stPersistentState"]
        TCSt --> stPreScopeState["stPreScopeState"]
        TCSt --> stPostScopeState["stPostScopeState"]

        stPersistentState --> stPersistentSession["stPersistentSession"]
        stPersistentState --> stDecodedModules["stDecodedModules"]
        stPersistentState --> stPersistentOptions["stPersistentOptions"]
        stPersistentState --> stPersistentTopLevelModuleNames["stPersistentTopLevelModuleNames"]

        stPreScopeState --> stTokens["stTokens"]
        stPreScopeState --> stImports["stImports"]
        stPreScopeState --> stScope["stScope"]
        stPreScopeState --> stPatternSyns["stPatternSyns"]
        stPreScopeState --> stPragmaOptions["stPragmaOptions"]

        stPostScopeState --> stMetaVars["stMetaVars"]
        stPostScopeState --> stConstraints["stConstraints"]
        stPostScopeState --> stSignature["stSignature"]
        stPostScopeState --> stInteractionPoints["stInteractionPoints"]
        stPostScopeState --> stModuleCheckpoints["stModuleCheckpoints"]
    end
```

### 1. Persistent State (`PersistentTCState`)
The `PersistentTCState` holds data that persists across multiple modules and project builds when running within the same Agda session. It includes:
- `stPersistentSession`: Session-wide statistics, benchmarks, file dictionaries, and loaded backends.
- `stDecodedModules`: Cache of type-checked and deserialized interface files.
- `stPersistentTopLevelModuleNames`: Bi-directional maps between raw top-level module names and file identifiers.
- `stPersistentOptions`: Global command-line options.

### 2. Pre-Scope State (`PreScopeState`)
The `PreScopeState` contains lexical, syntactic, and scope-resolution information that is frozen or populated during parsing and scope checking. Key fields include:
- `stTokens`: Precise source code highlighting tokens.
- `stImports`: Set of imported modules and their dependencies.
- `stScope`: The active `ScopeInfo` containing name resolution environments, fixities, and mixfix operator definitions.
- `stPatternSyns`: User-defined pattern synonyms.
- `stPragmaOptions`: Pragmas active in the source file.

### 3. Post-Scope State (`PostScopeState`)
The `PostScopeState` stores all information modified during core type checking, constraint solving, and elaboration. Key components include:
- `stMetaVars`: The metavariable store (`MetaStore`), holding unassigned and assigned metavariables and their judgements.
- `stConstraints`: Active type-checking and conversion constraints awaiting solution.
- `stSignature`: The global typing signature containing definitions for axioms, functions, data types, and record types.
- `stInteractionPoints`: Interactive holes and metas mapped to editor interaction points (`C-c` commands).
- `stModuleCheckpoints`: Context checkpoints used for rolling back or restoring typing contexts across modules and section applications.

Sources:
- [src/full/Agda/TypeChecking/Monad/Base.hs:174-306]()
- [src/full/Agda/TypeChecking/Monad/Base.hs:356-386]()

---

## Environment (`TCEnv`) and Session State

While `TCState` represents mutable global structures, `TCEnv` (accessed via `MonadTCEnv`) contains read-only context information that changes as the type checker traverses terms and bindings:
- `eContext`: The current typing context (telescope of bound variables, their types, and modalities).
- `eRange`: The current source code position range for error reporting.
- `eCall`: The current trace call stack for debugging and error formatting.
- `eHardCompileTimeMode`: Boolean flag determining whether compile-time evaluation rules apply.

Sources:
- [src/full/Agda/TypeChecking/Monad/Base.hs:10-192]()
- [src/full/Agda/TypeChecking/Monad/Base.hs:390-400]()
- [src/full/Agda/TypeChecking/Monad/Signature.hs:90-126]()

---

## Initialization Functions and Lifecycle

Type-checking operations are initialized and run via runner functions provided in the monad infrastructure:
- `typeCheckMain`: Sets up initial interface states, loads library dependencies, and initializes the `TCState` before beginning pipeline passes.
- `withTCState`: Temporarily overrides or captures parts of the `TCState` during error rendering or local backtracking [src/full/Agda/TypeChecking/Errors.hs:159-172]().
- `localTC`: Modifies the `TCEnv` reader environment for a sub-computation [src/full/Agda/TypeChecking/Monad/Signature.hs:96-104]().

Sources:
- [src/full/Agda/TypeChecking/Monad/Base.hs:10-18]()
- [src/full/Agda/TypeChecking/Errors.hs:159-172]()
- [src/full/Agda/TypeChecking/Monad/Signature.hs:90-126]()

---

# Page: Syntax Translation Pipeline

# Syntax Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/Highlighting/FromAbstract.hs](src/full/Agda/Interaction/Highlighting/FromAbstract.hs)
- [src/full/Agda/Syntax/Abstract.hs](src/full/Agda/Syntax/Abstract.hs)
- [src/full/Agda/Syntax/Abstract/Views.hs](src/full/Agda/Syntax/Abstract/Views.hs)
- [src/full/Agda/Syntax/Concrete.hs](src/full/Agda/Syntax/Concrete.hs)
- [src/full/Agda/Syntax/Concrete/Definitions.hs](src/full/Agda/Syntax/Concrete/Definitions.hs)
- [src/full/Agda/Syntax/Concrete/Definitions/Monad.hs](src/full/Agda/Syntax/Concrete/Definitions/Monad.hs)
- [src/full/Agda/Syntax/Concrete/Definitions/Types.hs](src/full/Agda/Syntax/Concrete/Definitions/Types.hs)
- [src/full/Agda/Syntax/Concrete/Generic.hs](src/full/Agda/Syntax/Concrete/Generic.hs)
- [src/full/Agda/Syntax/Concrete/Pretty.hs](src/full/Agda/Syntax/Concrete/Pretty.hs)
- [src/full/Agda/Syntax/Info.hs](src/full/Agda/Syntax/Info.hs)
- [src/full/Agda/Syntax/Parser/Lexer.x](src/full/Agda/Syntax/Parser/Lexer.x)
- [src/full/Agda/Syntax/Parser/Parser.y](src/full/Agda/Syntax/Parser/Parser.y)
- [src/full/Agda/Syntax/Parser/Tokens.hs](src/full/Agda/Syntax/Parser/Tokens.hs)
- [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs](src/full/Agda/Syntax/Translation/AbstractToConcrete.hs)
- [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs](src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs)
- [src/full/Agda/TypeChecking/Rules/Decl.hs](src/full/Agda/TypeChecking/Rules/Decl.hs)
- [test/Fail/ImplicitMutualInterleavedMutual.agda](test/Fail/ImplicitMutualInterleavedMutual.agda)
- [test/Fail/ImplicitMutualInterleavedMutual.err](test/Fail/ImplicitMutualInterleavedMutual.err)
- [test/Fail/ImplicitMutualMutual.agda](test/Fail/ImplicitMutualMutual.agda)
- [test/Fail/ImplicitMutualMutual.err](test/Fail/ImplicitMutualMutual.err)
- [test/Fail/ImplicitMutualOpaque.agda](test/Fail/ImplicitMutualOpaque.agda)
- [test/Fail/ImplicitMutualOpaque.err](test/Fail/ImplicitMutualOpaque.err)
- [test/Fail/Issue3932-2.agda](test/Fail/Issue3932-2.agda)
- [test/Fail/Issue3932-2.err](test/Fail/Issue3932-2.err)
- [test/Fail/Issue3932.err](test/Fail/Issue3932.err)
- [test/Fail/MissingDefinitions.agda](test/Fail/MissingDefinitions.agda)
- [test/Fail/MissingDefinitions.err](test/Fail/MissingDefinitions.err)
- [test/Succeed/lonesig.agda](test/Succeed/lonesig.agda)

</details>



The Syntax Translation Pipeline in Agda governs the multi-stage conversion of source code from raw strings into structured abstract syntax, and subsequently into the internal representation used for type checking and evaluation. Conversely, it handles the inverse pipelines for displaying terms and printing concrete syntax.

## Overview of the Pipeline

Agda source code flows through several distinct syntax levels during its lifecycle:
1. **Concrete Syntax (`C.Expr`)**: The raw parse tree produced directly by the parser (`Agda.Syntax.Concrete`) [src/full/Agda/Syntax/Concrete.hs:4-8]().
2. **Abstract Syntax (`A.Expr`)**: The desugared representation after scope resolution, name binding, and mixfix operator parsing (`Agda.Syntax.Abstract`) [src/full/Agda/Syntax/Abstract.hs:6-9]().
3. **Internal Syntax (`I.Term`)**: The core dependently typed representation used by the type checker and evaluator (`Agda.Syntax.Internal`).

```mermaid
graph TD
    CS["ConcreteExpr(Agda.Syntax.Concrete)"] -- "ToAbstract" --> AS["AbstractExpr(Agda.Syntax.Abstract)"]
    AS -- "checkDecls/checkDecl" --> IS["InternalTerm(Agda.Syntax.Internal)"]
    IS -- "displayForm" --> AS2["AbstractExpr(Agda.Syntax.Abstract)"]
    AS2 -- "ToConcrete" --> CS2["ConcreteExpr(Agda.Syntax.Concrete)"]
    CS2 -- "Pretty(Agda.Syntax.Concrete.Pretty)" --> User["UserDisplay"]

    style CS stroke-dasharray:5 5
    style IS stroke-width:4px
```

Sources: [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:1-15](), [src/full/Agda/Syntax/Abstract.hs:6-9](), [src/full/Agda/Syntax/Concrete.hs:4-8](), [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs:9-11](), [src/full/Agda/Syntax/Concrete/Pretty.hs:7-9]()

## Concrete to Abstract Translation (`ToAbstract`)

The first major translation phase is implemented via the `ToAbstract` type class in `Agda.Syntax.Translation.ConcreteToAbstract` [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:6-7](). This phase performs scope checking, resolves ambiguous names, and parses mixfix operators based on fixity declarations [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:1-4]().

Prior to abstract translation, raw concrete declarations are preprocessed by the "niceifier" (`Agda.Syntax.Concrete.Definitions`) to group function clauses, attach attributes like `abstract` or `instance`, and structure mutual blocks [src/full/Agda/Syntax/Concrete/Definitions.hs:1-35](). The resulting `NiceDeclaration` values are then processed into `A.Declaration` structures [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:139-141]().

```mermaid
graph TD
    subgraph "Agda.Syntax.Concrete.Definitions"
        Nice["niceDeclarations"]
    end
    subgraph "Agda.Syntax.Translation.ConcreteToAbstract"
        ToAbs["ToAbstract.toAbstract"]
    end
    Nice --> ToAbs
```

Sources: [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:1-15](), [src/full/Agda/Syntax/Concrete/Definitions.hs:1-35]()

## Abstract to Internal Translation (`checkDecls` and `checkDecl`)

Once abstract syntax is produced, the type-checking engine converts `A.Declaration`, `A.Definitions`, and `A.Expr` into internal Agda syntax (`I.Term`, `I.Definition`) [src/full/Agda/Syntax/Abstract.hs:6-9](). The core entry points `checkDecls` and `checkDecl` orchestrate this process across different declaration kinds [src/full/Agda/TypeChecking/Rules/Decl.hs:139-146]().

| Abstract Entity | Rule / Handler Function | Internal Target |
| :--- | :--- | :--- |
| `A.Axiom` | `checkTypeSignature` | `I.Axiom` / Postulate |
| `A.FunDef` | `checkFunDef` | `I.Function` |
| `A.DataDef` | `checkDataDef` | `I.Datatype` |
| `A.RecDef` | `checkRecDef` | `I.Record` |

```mermaid
graph TD
    Decl["A.Declaration"] --> Dispatch["checkDecl"]
    Dispatch -- "A.Axiom" --> Axiom["checkTypeSignature"]
    Dispatch -- "A.FunDef" --> Fun["checkFunDef"]
    Dispatch -- "A.DataDef" --> Data["checkDataDef"]
    Dispatch -- "A.RecDef" --> Rec["checkRecDef"]
```

Sources: [src/full/Agda/Syntax/Abstract.hs:6-9](), [src/full/Agda/TypeChecking/Rules/Decl.hs:139-146]()

## Internal to Abstract Direction (Display Forms)

For interactive goal evaluation and error reporting, Agda translates internal syntax back into abstract syntax (`InternalToAbstract`). This involves looking up display forms (`Agda.TypeChecking.DisplayForm`) which match internal applications against patterns and rewrite them into user-friendly abstract terms before printing.

The `displayForm` function inspects available display rules for a given `QName` and instantiates matching clauses to present reified terms cleanly.

Sources: [src/full/Agda/Interaction/Highlighting/FromAbstract.hs]()

## Abstract to Concrete Translation (`ToConcrete`)

The final leg of the backward pipeline converts abstract syntax back into concrete syntax via the `ToConcrete` type class defined in `Agda.Syntax.Translation.AbstractToConcrete` [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:64](), [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs:9-11](). This serves both as a robust pretty-printer and as a correctness sanity check (translating concrete to abstract and back should be an identity) [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs:3-8]().

The translation runs within the `AbsToConT` reader/state monad, which tracks bound variables (`takenVarNames`), current scope information (`ScopeInfo`), and built-in mappings to format terms correctly [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs:143-195]().

```mermaid
graph TD
    Abs["A.Expr(Agda.Syntax.Abstract)"] --> TC["ToConcrete.toConcrete"]
    TC --> Env["AbsToConTEnv"]
    Env --> Con["C.Expr(Agda.Syntax.Concrete)"]
    Con --> Pretty["Agda.Syntax.Concrete.Pretty"]
```

Sources: [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs:1-122](), [src/full/Agda/Syntax/Concrete.Pretty.hs:7-9]()

## Lexer, Parser, and Source Positions

For details on lexing, parsing, and source tracking, see [Lexer, Parser, and Source Positions](#2.2.1).

The front-end relies on Alex (`Agda.Syntax.Parser.Lexer`) and Happy (`Agda.Syntax.Parser.Parser`) to process source files, handle layout rules, and build source span annotations (`Position`, `Range`, `FileName`) essential for error reporting and interactive highlighting [src/full/Agda/Syntax/Parser/Lexer.x:7-10](), [src/full/Agda/Syntax/Parser/Parser.y:7-19]().

Sources: [src/full/Agda/Syntax/Parser/Lexer.x:1-20](), [src/full/Agda/Syntax/Parser/Parser.y:1-27]()

---

# Page: Lexer, Parser, and Source Positions

# Lexer, Parser, and Source Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Syntax/Concrete/Attribute.hs](src/full/Agda/Syntax/Concrete/Attribute.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Alex.hs](src/full/Agda/Syntax/Parser/Alex.hs)
- [src/full/Agda/Syntax/Parser/Comments.hs](src/full/Agda/Syntax/Parser/Comments.hs)
- [src/full/Agda/Syntax/Parser/Helpers.hs](src/full/Agda/Syntax/Parser/Helpers.hs)
- [src/full/Agda/Syntax/Parser/Layout.hs](src/full/Agda/Syntax/Parser/Layout.hs)
- [src/full/Agda/Syntax/Parser/Layout.hs-boot](src/full/Agda/Syntax/Parser/Layout.hs-boot)
- [src/full/Agda/Syntax/Parser/LexActions.hs](src/full/Agda/Syntax/Parser/LexActions.hs)
- [src/full/Agda/Syntax/Parser/LexActions.hs-boot](src/full/Agda/Syntax/Parser/LexActions.hs-boot)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [test/Fail/Issue1145.agda](test/Fail/Issue1145.agda)
- [test/Fail/Issue1145.err](test/Fail/Issue1145.err)
- [test/Fail/Issue1145b.agda](test/Fail/Issue1145b.agda)
- [test/Fail/Issue1145b.err](test/Fail/Issue1145b.err)
- [test/Fail/issue5072.agda](test/Fail/issue5072.agda)
- [test/Fail/issue5072.err](test/Fail/issue5072.err)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)
- [test/Succeed/Issue5236.agda](test/Succeed/Issue5236.agda)

</details>



## Purpose and Scope
This section documents Agda's front-end syntax ingestion machinery. This includes the Alex-based lexer, Happy-based parser, layout rule (offside rule) handling, support for literate programming modes (Markdown, LaTeX, reStructuredText, Org), the custom unboxed parser monad (`Parser`), and the precise position, range, and filename tracking infrastructure (`Position'`, `Range`, `AbsolutePath`) used for error reporting and source highlighting.

Sources: `[src/full/Agda/Syntax/Position.hs:1-238]`, `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Source Positions, Intervals, and Ranges
Agda maintains a detailed source location system to pin down every concrete syntax element to a file, line, column, and absolute character offset. 

- **`Position'`**: Defined in `[src/full/Agda/Syntax/Position.hs:134-141]`, `Position'` is parameterized over the file type `a`. A `Position` uses `SrcFile` (`[src/full/Agda/Syntax/Position.hs:181-181]`), while `PositionWithoutFile` uses `()` (`[src/full/Agda/Syntax/Position.hs:230-230]`). It packs byte offset (`posPos`) and a combined 64-bit word (`posLineCol`) representing line and column numbers (`[src/full/Agda/Syntax/Position.hs:137-139]`).
- **`RangeFile`**: Holds the absolute path (`AbsolutePath`) via `[src/full/Agda/Syntax/Position.hs:185-191]` and an optional top-level module name.
- **`AbsolutePath`**: Encapsulates normalized absolute paths as `Text` to guarantee cross-platform consistency (`[src/full/Agda/Utils/FileName.hs:44-45]`).
- **`Interval` and `Range`**: An `Interval` bounds a continuous segment between two positions (`[src/full/Agda/Syntax/Position.hs:29-30]`), whereas a `Range` aggregates one or more intervals belonging to a file (`[src/full/Agda/Syntax/Position.hs:43-46]`).

### Diagram: Position and Range Architecture

```mermaid
graph TD
    AbsolutePath["AbsolutePath (Agda.Utils.FileName)"] --> RangeFile["RangeFile (Agda.Syntax.Position)"]
    RangeFile --> SrcFile["SrcFile (Strict.Maybe RangeFile)"]
    SrcFile --> Position_a["Position' a (Agda.Syntax.Position)"]
    Position_a -- "a = SrcFile" --> Position["Position"]
    Position_a -- "a = ()" --> PositionWithoutFile["PositionWithoutFile"]
    Position --> Interval["Interval (Interval' SrcFile)"]
    PositionWithoutFile --> IntervalWithoutFile["IntervalWithoutFile (Interval' ())"]
    Interval --> Range["Range (Range' SrcFile)"]
    IntervalWithoutFile --> RangeWithoutFile["RangeWithoutFile (Range' ())"]
    
    subgraph "Code Entity Space"
        Position_a
        RangeFile
        AbsolutePath
        SrcFile
        Interval
        Range
        Position
        PositionWithoutFile
        IntervalWithoutFile
        RangeWithoutFile
    end
```
*Sources: `[src/full/Agda/Syntax/Position.hs:134-230]`, `[src/full/Agda/Utils/FileName.hs:44-60]`*

Sources: `[src/full/Agda/Syntax/Position.hs:1-238]`, `[src/full/Agda/Utils/FileName.hs:1-170]`

---

## The Parser Monad and State
Parsing operations run within custom, highly optimized monads that avoid standard overhead by using unboxed sums and tuples (`#` syntax) for success and failure outcomes (`[src/full/Agda/Syntax/Parser/Monad.hs:77-84]`).

- **`Parser`**: A newtype wrapping `ParseState -> ParseRes a` (`[src/full/Agda/Syntax/Parser/Monad.hs:86-86]`). It provides instances for `Functor`, `Applicative`, `Monad`, `MonadState ParseState`, and `MonadError ParseError` (`[src/full/Agda/Syntax/Parser/Monad.hs:88-124]`).
- **`ParseState`**: Maintains parser input streams, positions (`parsePos`, `parseLastPos`), layout stacks (`parseLayout`), lexer state stacks (`parseLexState`), warning logs, bracket nesting, and attribute caches (`[src/full/Agda/Syntax/Parser/Monad.hs:127-143]`).
- **`PM`**: A higher-level IO monad (`[src/full/Agda/Syntax/Parser.hs:59-64]`) that combines `ExceptT ParseError` and `StateT [ParseWarning]` to handle file loading, literate preprocessors, and warning collection.

### Diagram: Parser Execution Flow

```mermaid
graph TD
    Input["File/String Input"] --> PM["PM Monad (Agda.Syntax.Parser)"]
    PM -- "readFilePM" --> LiterateProcessor["Literate Preprocessor (Agda.Syntax.Parser.Literate)"]
    LiterateProcessor -- "illiterate" --> MParse["M.parse / M.parseFromSrc (Agda.Syntax.Parser.Monad)"]
    MParse --> ParserMonad["Parser Monad (Agda.Syntax.Parser.Monad)"]
    ParserMonad -- "getLexInput, alexScanUser" --> AlexLexer["Alex Lexer (Agda.Syntax.Parser.LexActions)"]
    AlexLexer -- "TokEOF, AlexSkip, AlexToken, AlexError" --> HappyParser["Happy Parser (Agda.Syntax.Parser.Parser)"]
    HappyParser --> ParseResult["ParseResult (POk / PErr)"]

    subgraph "Code Entity Space"
        PM
        LiterateProcessor
        MParse
        ParserMonad
        AlexLexer
        HappyParser
        ParseResult
    end
```
*Sources: `[src/full/Agda/Syntax/Parser.hs:59-139]`, `[src/full/Agda/Syntax/Parser/Monad.hs:77-124]`*

Sources: `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Lexing and Alex Integration
The lexer is built using Alex (`[src/full/Agda/Syntax/Parser/LexActions.hs:1-193]`). It translates raw character inputs into concrete tokens (`Token`).

- **`lexToken`**: The primary scanner function invoked by the parser (`[src/full/Agda/Syntax/Parser/LexActions.hs:77-94]`). It dispatches via `alexScanUser` using the current lex state and parse flags.
- **Unicode Post-Processing**: `postToken` (`[src/full/Agda/Syntax/Parser/LexActions.hs:101-111]`) normalizes mathematical symbols such as `\x03bb` ($\lambda$) to `TokSymbol SymLambda`, `\x2192` ($\to$) to `TokSymbol SymArrow`, and `\x2200` ($\forall$) to `TokKeyword KwForall`.
- **Lex Actions**: Combinators like `token`, `withInterval`, `begin`, `end`, and `withLayout` construct token actions inside the `Parser` monad (`[src/full/Agda/Syntax/Parser/LexActions.hs:118-193]`).

Sources: `[src/full/Agda/Syntax/Parser/LexActions.hs:1-326]`, `[src/full/Agda/Syntax/Parser/Lexer.hs:1-1]`

---

## Layout Handling (Offside Rule)
Agda relies on layout sensitivity (offside rule) to group declarations without explicit braces or semicolons.

- **`LayoutContext`**: A stack of `LayoutBlock` elements tracking indentation columns (`[src/full/Agda/Syntax/Parser/Monad.hs:152-157]`).
- **`LayoutBlock`**: Defined as `Layout Keyword LayoutStatus Column` (`[src/full/Agda/Syntax/Parser/Monad.hs:162-164]`).
- **`LayoutStatus`**: Columns are either `Tentative` (declared on the same line as the layout keyword before a newline) or `Confirmed` once a newline passes (`[src/full/Agda/Syntax/Parser/Monad.hs:178-184]`).

Sources: `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser/Layout.hs:1-1]`

---

## Literate Programming Modes
Agda supports writing source code inside literate documents using preprocessors.

- **`Layer` and `LayerRole`**: Files are tokenized into contiguous chunks marked as `Markup`, `Comment`, or `Code` (`[src/full/Agda/Syntax/Parser/Literate.hs:41-50]`).
- **`literateProcessors`**: Maps file extensions (`.tex`, `.md`, `.org`, `.rst`, `.typ`, `.tree`) to specific preprocessors (`[src/full/Agda/Syntax/Parser/Literate.hs:98-110]`).
- **`illiterate`**: Blanks out non-code segments with spaces while preserving character positions, ensuring source ranges remain aligned with the raw file (`[src/full/Agda/Syntax/Parser/Literate.hs:133-138]`).

Sources: `[src/full/Agda/Syntax/Parser/Literate.hs:1-215]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Happy Parser and Helper Utilities
The grammar is processed by a Happy-generated parser (`[src/full/Agda/Syntax/Parser/Parser.hs:1-1]`) backed by helper routines in `Agda.Syntax.Parser.Helpers` (`[src/full/Agda/Syntax/Parser/Helpers.hs:1-164]`).

- **`figureOutTopLevelModule`**: Automatically wraps top-level declarations into an anonymous or named module if an explicit `module` header is omitted (`[src/full/Agda/Syntax/Parser/Helpers.hs:53-93]`).
- **`mkValidName` / `mkName'`**: Validates identifier strings, checks for alternating name parts and holes, and rejects reserved keywords or operators used in illegal positions (`[src/full/Agda/Syntax/Parser/Helpers.hs:109-152]`).

Sources: `[src/full/Agda/Syntax/Parser/Helpers.hs:1-164]`, `[src/full/Agda/Syntax/Parser/Parser.hs:1-1]`

---

# Page: Scope Resolution and Operators

# Scope Resolution and Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Syntax/Abstract/Name.hs](src/full/Agda/Syntax/Abstract/Name.hs)
- [src/full/Agda/Syntax/Abstract/Pattern.hs](src/full/Agda/Syntax/Abstract/Pattern.hs)
- [src/full/Agda/Syntax/Concrete/Fixity.hs](src/full/Agda/Syntax/Concrete/Fixity.hs)
- [src/full/Agda/Syntax/Concrete/Name.hs](src/full/Agda/Syntax/Concrete/Name.hs)
- [src/full/Agda/Syntax/Concrete/Operators.hs](src/full/Agda/Syntax/Concrete/Operators.hs)
- [src/full/Agda/Syntax/Concrete/Operators/Parser.hs](src/full/Agda/Syntax/Concrete/Operators/Parser.hs)
- [src/full/Agda/Syntax/Concrete/Pattern.hs](src/full/Agda/Syntax/Concrete/Pattern.hs)
- [src/full/Agda/Syntax/Fixity.hs](src/full/Agda/Syntax/Fixity.hs)
- [src/full/Agda/Syntax/Notation.hs](src/full/Agda/Syntax/Notation.hs)
- [src/full/Agda/Syntax/Scope/Base.hs](src/full/Agda/Syntax/Scope/Base.hs)
- [src/full/Agda/Syntax/Scope/Monad.hs](src/full/Agda/Syntax/Scope/Monad.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Abstract.hs](src/full/Agda/TypeChecking/Serialise/Instances/Abstract.hs)

</details>



## Overview

This page documents the scope management system in Agda: the `Scope` and `ScopeInfo` data structures, the `ScopeM` monad, name resolution, module creation and copying, import directive processing, mixfix operator parsing, and fixity/notation handling.

Scope checking occurs between parsing and type checking: the concrete syntax produced by the parser is translated into abstract syntax with fully-resolved names. The operator parser also runs here, re-parsing flat sequences of names (e.g. `a + b * c`) into properly-structured operator applications. For the broader translation pipeline that consumes scope-checked output, see [src/full/Agda/Syntax/Concrete/Operators.hs]() and [2.2](). For the `TCM` monad that `ScopeM` is built on top of, see [2.1]().

Sources: [src/full/Agda/Syntax/Scope/Monad.hs:3-46](), [src/full/Agda/Syntax/Concrete/Operators.hs:6-21]()

---

## Core Data Structures

### Scope and ScopeInfo

Two distinct types represent scope state at different levels of abstraction.

`Scope` ([src/full/Agda/Syntax/Scope/Base.hs:64-70]()) represents the contents of a single module:

| Field | Type | Purpose |
|---|---|---|
| `scopeName` | `A.ModuleName` | Name of this module |
| `scopeParents` | `[A.ModuleName]` | Parent module chain |
| `scopeNameSpaces` | `ScopeNameSpaces` | Partitioned name/module maps |
| `scopeImports` | `Map C.QName A.ModuleName` | Qualified import table |
| `scopeDatatypeModule` | `Maybe DataOrRecordModule` | Whether this is a data or record module |

`ScopeInfo` ([src/full/Agda/Syntax/Scope/Base.hs:114-130]()) is the full scope state at a program point. It is stored in `TCState` and accessed through the `stScope` lens:

| Field | Type | Purpose |
|---|---|---|
| `_scopeCurrent` | `A.ModuleName` | Currently active module |
| `_scopeModules` | `Map A.ModuleName Scope` | All known module scopes |
| `_scopeLocals` | `LocalVars` | Active local variable bindings |
| `_scopeVarsToBind` | `LocalVars` | Variables staged for batch binding |
| `_scopePrecedence` | `PrecedenceStack` | Current precedence context stack |
| `_scopeFixities` | `C.Fixities` | Concrete name → fixity |
| `_scopePolarities` | `C.Polarities` | Concrete name → polarity |
| `_scopeInverseName` | `NameMap` | `NameId` → `NameMapEntry` (for printing) |
| `_scopeInverseModule` | `ModuleMap` | `ModuleName` → `[C.QName]` |
| `_scopeInScope` | `InScopeSet` | Set of all in-scope abstract names |

**Diagram: ScopeInfo structure and key relationships**

```mermaid
flowchart TD
    SI["ScopeInfo"] -->|"_scopeCurrent"| CN["ModuleName"]
    SI -->|"_scopeModules"| MP["Map ModuleName Scope"]
    MP -->|"one per module"| SC["Scope"]
    SC -->|"scopeNameSpaces"| SNS["ScopeNameSpaces"]
    SNS -->|"NameSpaceId"| NS["NameSpace"]
    SI -->|"_scopeLocals"| LV["LocalVars"]
    LV -->|"AssocList"| LOC["LocalVar"]
```
Sources: [src/full/Agda/Syntax/Scope/Base.hs:64-130]()

### NameSpace and NameSpaceId

A `NameSpace` maps concrete names to lists of abstract names and abstract modules. Each `Scope` contains three name spaces, identified by `NameSpaceId` [src/full/Agda/Syntax/Scope/Base.hs:79-83]():

| `NameSpaceId` | Meaning |
|---|---|
| `PublicNS` | Defined and exported by this module |
| `PrivateNS` | Defined but not exported (`private` block) |
| `ImportedNS` | Brought in via `open ... public` |

The helper `localNameSpace :: Access -> NameSpaceId` maps `PublicAccess` to `PublicNS` and `PrivateAccess` to `PrivateNS` [src/full/Agda/Syntax/Scope/Base.hs:90-92]().
Sources: [src/full/Agda/Syntax/Scope/Base.hs:79-100]()

### Abstract Names and Resolved Names

`AbstractName` decorates an abstract `QName` with metadata used during scope checking [src/full/Agda/Syntax/Abstract/Name.hs:130-141]():

| Field | Type | Purpose |
|---|---|---|
| `anameName` | `QName` | The resolved qualified name |
| `anameKind` | `KindOfName` | What kind of definition this is |
| `anameLineage` | `WhyInScope` | Provenance (defined/opened/applied) |
| `anameMetadata` | `NameMetadata` | Generalized variable data, instance flag |

`KindOfName` classifies names [src/full/Agda/Syntax/Abstract/Name.hs:156-174]():

| Value | Meaning |
|---|---|
| `ConName` / `CoConName` | Inductive / coinductive constructor |
| `FldName` | Record field |
| `PatternSynName` | Name of a pattern synonym |
| `DataName` / `RecName` | Type definition |
| `FunName` / `AxiomName` / `PrimName` | Function, postulate, primitive |
| `MacroName` / `QuotableName` | Special meta-programming names |
| `GeneralizeName` | Generalizable variable |

Sources: [src/full/Agda/Syntax/Abstract/Name.hs:130-174]()

### Local Variables

`LocalVar` tracks a bound variable with its origin [src/full/Agda/Syntax/Scope/Base.hs:185-193]():
- `localVar :: A.Name` — the unique abstract name
- `localBindingSource :: BindingSource` — `LambdaBound`, `PatternBound Hiding`, `LetBound`, `WithBound`, or `MacroBound` [src/full/Agda/Syntax/Scope/Base.hs:159-173]()

`type LocalVars = AssocList C.Name LocalVar` [src/full/Agda/Syntax/Scope/Base.hs:153]()
Sources: [src/full/Agda/Syntax/Scope/Base.hs:153-193]()

---

## The ScopeM Monad

`ScopeM` is defined in `Agda.Syntax.Scope.State` and re-exported by `Agda.Syntax.Scope.Monad` [src/full/Agda/Syntax/Scope/Monad.hs:6](). It gives access to the full type-checking state. The scope state (`ScopeInfo`) lives inside `TCState` and is accessed via `stScope`.

Key access functions available in `ScopeM`:

| Function | Signature | Purpose |
|---|---|---|
| `getScope` | `TCM ScopeInfo` | Read current scope |
| `modifyScope` | `(ScopeInfo -> ScopeInfo) -> TCM ()` | Update scope state |
| `useScope` | `Lens' ScopeInfo a -> m a` | Project a lens from scope |
| `getCurrentModule` | `ScopeM A.ModuleName` | Get current module name |
| `getLocalVars` | `ReadTCState m => m LocalVars` | Get local variable bindings |
| `setContextPrecedence` | `PrecedenceStack -> ScopeM ()` | Set current precedence |
| `withContextPrecedence` | `Precedence -> m a -> m a` | Run with pushed precedence |

Sources: [src/full/Agda/Syntax/Scope/Monad.hs:96-175]()

---

## Name Resolution

### resolveName and tryResolveName

`resolveName :: C.QName -> ScopeM ResolvedName` is the primary entry point. It calls `tryResolveName` and converts errors to type errors [src/full/Agda/Syntax/Scope/Monad.hs:284-307]().

**Diagram: Name resolution decision flow in tryResolveName**

```mermaid
flowchart TD
    Input["CQName"] --> CheckLocal{"in scopeLocals?"}
    CheckLocal -->|"yes"| CheckShadow{"shadowed by imports?"}
    CheckShadow -->|"no"| VN["VarName"]
    CheckShadow -->|"yes"| ERR1["AmbiguousLocalVar"]
    CheckLocal -->|"no"| LookupScope["scopeLookup"]
    LookupScope -->|"match found"| FilterKind["filter by KindOfName"]
    FilterKind -->|"result"| Res["ResolvedName"]
    LookupScope -->|"no match"| CheckRec{"constructor of record?"}
    CheckRec -->|"yes"| ResRec["ConstructorName"]
    CheckRec -->|"no"| UN["UnknownName"]
```
Sources: [src/full/Agda/Syntax/Scope/Monad.hs:308-402]()

### Ambiguity and Suffixes

`AmbiguousNameReason` distinguishes between ambiguous local variables and ambiguous declaration names. Suffix tests allow builtin sort names with numeric suffixes to be resolved correctly [src/full/Agda/Syntax/Scope/Monad.hs:405-413]().
Sources: [src/full/Agda/Syntax/Scope/Monad.hs:405-413]()

---

## Binding Names

Functions like `bindVariable`, `bindName`, `rebindName`, and `bindModule` manage scope population [src/full/Agda/Syntax/Scope/Monad.hs:476-563](). Clash checking ensures that conflicting definitions raise errors unless overloading is permitted (e.g. constructors and fields).
Sources: [src/full/Agda/Syntax/Scope/Monad.hs:476-563]()

---

## Module Operations

### createModule and copyScope

`createModule :: Maybe DataOrRecordModule -> A.ModuleName -> ScopeM ()` registers a new module in the scope map [src/full/Agda/Syntax/Scope/Monad.hs:114-131](). `copyScope` duplicates a scope for module applications using a `ScopeMemo` state [src/full/Agda/Syntax/Scope/Monad.hs:649-787]().
Sources: [src/full/Agda/Syntax/Scope/Monad.hs:114-131](), [src/full/Agda/Syntax/Scope/Monad.hs:649-787]()

---

## Import Directives

`applyImportDirectiveM` processes `ImportDirective` structures against source scopes to handle `using`, `hiding`, `renaming`, and `public` modifiers [src/full/Agda/Syntax/Scope/Monad.hs:816-870]().
Sources: [src/full/Agda/Syntax/Scope/Monad.hs:792-870]()

---

## Fixity and Notation

`Fixity'` pairs a `Fixity` with a `Notation` [src/full/Agda/Syntax/Fixity.hs:24-25](). `Precedence` represents syntactic contexts, and `opBrackets` determines when parentheses are required [src/full/Agda/Syntax/Fixity.hs:49-104](). `mkNotation` validates and constructs `Notation` templates [src/full/Agda/Syntax/Notation.hs:124-147]().
Sources: [src/full/Agda/Syntax/Fixity.hs:24-104](), [src/full/Agda/Syntax/Notation.hs:124-147]()

---

## Mixfix Operator Parsing

`OperatorScope` provides a flattened view of visible operators [src/full/Agda/Syntax/Scope/Base.hs:384-388](). `buildParsersFromOperatorScope` constructs mutually-recursive parsers for expressions and patterns [src/full/Agda/Syntax/Concrete/Operators.hs:136-185](). Sections are supported when `parseSections = ParseSections` [src/full/Agda/Syntax/Concrete/Operators/Parser.hs:131-173]().

**Diagram: Operator parsing pipeline**

```mermaid
flowchart LR
    Input["RawApp token list"] --> GOS["getOperatorScope"]
    GOS -->|"OperatorScope"| BPF["buildParsersFromOperatorScope"]
    BPF -->|"grammar"| PARSE["parse"]
    PARSE --> OUT["Structured Expr / Pattern"]
```
Sources: [src/full/Agda/Syntax/Concrete/Operators.hs:136-185](), [src/full/Agda/Syntax/Concrete/Operators/Parser.hs:131-173]()

---

## Public Operator Parsing Entry Points

`Agda.Syntax.Concrete.Operators` exports `parseApplication`, `parseArguments`, `parseLHS`, `parsePattern`, and `parsePatternSyn` [src/full/Agda/Syntax/Concrete/Operators.hs:15-21]().
Sources: [src/full/Agda/Syntax/Concrete/Operators.hs:15-21]()

---

## Inverse Scope Maps

`ScopeInfo` maintains `_scopeInverseName` (`NameMap`) and `_scopeInverseModule` (`ModuleMap`) for pretty-printing, recomputed via `recomputeInverseScope` [src/full/Agda/Syntax/Scope/Base.hs:145-146](), [src/full/Agda/Syntax/Scope/Monad.hs:129]().
Sources: [src/full/Agda/Syntax/Scope/Base.hs:145-146](), [src/full/Agda/Syntax/Scope/Monad.hs:129]()

---

# Page: Term Reduction and Normalization

# Term Reduction and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Syntax/Concrete/Operators/Parser/Monad.hs](src/full/Agda/Syntax/Concrete/Operators/Parser/Monad.hs)
- [src/full/Agda/TypeChecking/CompiledClause.hs](src/full/Agda/TypeChecking/CompiledClause.hs)
- [src/full/Agda/TypeChecking/CompiledClause/Compile.hs](src/full/Agda/TypeChecking/CompiledClause/Compile.hs)
- [src/full/Agda/TypeChecking/CompiledClause/Match.hs](src/full/Agda/TypeChecking/CompiledClause/Match.hs)
- [src/full/Agda/TypeChecking/Monad/Caching.hs](src/full/Agda/TypeChecking/Monad/Caching.hs)
- [src/full/Agda/TypeChecking/Monad/Debug.hs](src/full/Agda/TypeChecking/Monad/Debug.hs)
- [src/full/Agda/TypeChecking/Monad/Debug.hs-boot](src/full/Agda/TypeChecking/Monad/Debug.hs-boot)
- [src/full/Agda/TypeChecking/Monad/Options.hs-boot](src/full/Agda/TypeChecking/Monad/Options.hs-boot)
- [src/full/Agda/TypeChecking/Patterns/Match.hs](src/full/Agda/TypeChecking/Patterns/Match.hs)
- [src/full/Agda/TypeChecking/Patterns/Match.hs-boot](src/full/Agda/TypeChecking/Patterns/Match.hs-boot)
- [src/full/Agda/TypeChecking/RecordPatterns.hs](src/full/Agda/TypeChecking/RecordPatterns.hs)
- [src/full/Agda/TypeChecking/Reduce/Fast.hs](src/full/Agda/TypeChecking/Reduce/Fast.hs)
- [src/full/Agda/TypeChecking/Reduce/Monad.hs](src/full/Agda/TypeChecking/Reduce/Monad.hs)
- [src/full/Agda/TypeChecking/SyntacticEquality.hs](src/full/Agda/TypeChecking/SyntacticEquality.hs)
- [src/full/Agda/Utils/Parser/MemoisedCPS.hs](src/full/Agda/Utils/Parser/MemoisedCPS.hs)

</details>



This page covers Agda's internal term reduction and normalization pipeline: the `ReduceM` monad [src/full/Agda/TypeChecking/Reduce/Monad.hs:38-40](), the `Instantiate`/`Reduce`/`Simplify`/`Normalise` type class hierarchy, the `Blocked` type for stuck computations, meta-variable instantiation during reduction, and the fast reduction engine in `Agda.TypeChecking.Reduce.Fast` [src/full/Agda/TypeChecking/Reduce/Fast.hs:42-43]().

For the `TCM` monad that hosts `MonadReduce`, see [2.1](). For user-defined rewriting rules that participate in the reduction pipeline, see [3.3](). For the internal term syntax (`Term`, `Type`, `Sort`) that gets reduced, see [2.8]().

---

## Core Architecture

Reduction proceeds in four conceptual layers, from cheapest to most expensive:

| Layer | Type Class | Operation |
|-------|-----------|-----------|
| Meta lookup | `Instantiate` / `InstantiateFull` | Substitute solved meta-variables; no evaluation |
| WHNF | `Reduce` | Reduce head until a value; stop at lambda/constructor/stuck |
| Partial normalization | `Simplify` | Reduce subterms in non-redex positions |
| Full normalization | `Normalise` | Reduce all subterms, including under binders |

Every public-facing function has a primed version (e.g., `instantiate'`) that lives in `ReduceM`, and an unprimed wrapper (e.g., `instantiate`) that works in any `MonadReduce m` via `liftReduce`.

Diagram: Type Class Hierarchy and Code Entity Mapping
```mermaid
graph TB
    IsMeta["IsMeta\n(isMeta)"]
    Inst["Instantiate\n(instantiate')"]
    InstFull["InstantiateFull\n(instantiateFull')"]
    Red["Reduce\n(reduce' / reduceB')"]
    Simp["Simplify\n(simplify')"]
    Norm["Normalise\n(normalise')"]

    IsMeta -->|"consumed by"| Red
    Inst -->|"shallower than"| InstFull
    InstFull -->|"prerequisite for"| Red
    Red -->|"weaker than"| Simp
    Simp -->|"weaker than"| Norm
```
Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-90]()

---

## The ReduceM Monad and Environment

`ReduceM` is a read-only monad providing access to the type-checking state and environment via instances such as `HasBuiltins` [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-31](), `MonadAddContext` [src/full/Agda/TypeChecking/Reduce/Monad.hs:38-53](), `MonadDebug` [src/full/Agda/TypeChecking/Reduce/Monad.hs:56-81](), and `HasConstInfo` [src/full/Agda/TypeChecking/Reduce/Monad.hs:83-89](). It is lighter than `TCM` because it does not need write access to the full state.

The type class `MonadReduce` abstracts over any monad capable of running reduction. Both `ReduceM` and `TCM` are instances.

The reduce environment `ReduceEnv` holds reduction flags, local bindings, and cached information.

Diagram: ReduceM Monad Architecture
```mermaid
graph LR
    RM["ReduceM\n(concrete read-only monad)"]
    MR["MonadReduce m\n(type class)"]
    TCM["TCM\n(full state monad, instance of MonadReduce)"]
    LR["liftReduce :: ReduceM a -> m a"]
    prim["reduce' reduceB' normalise' simplify' instantiate'"]

    RM -->|"instance of"| MR
    TCM -->|"instance of"| MR
    MR -->|"provides"| LR
    LR -->|"executes"| RM
    prim -->|"run inside"| RM
```
Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-90]()

---

## Reduction Type Classes

### Instantiate / InstantiateFull / IsMeta

`Instantiate` performs one-step shallow meta substitution: if the head of a term is a solved `MetaV x es`, it is replaced with `x`'s solution applied to `es`, but the result is not further reduced.

`InstantiateFull` applies `Instantiate` recursively until no solved metas remain anywhere in the term. It does **not** unfold function definitions.

`IsMeta` is a simple check: given a term, does it have a meta-variable at the head?

Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-90]()

### Reduce (WHNF)

`Reduce` reduces a term to weak-head normal form. The head is reduced until it reaches a canonical non-reducible form:
- Lambda: `Lam`
- Constructor: `Con`
- Variable: `Var`
- Sort: `Sort`
- Literal: `Lit`
- Unsolved meta: `MetaV x es` (blocked on `x`)
- Stuck `Def f es` (opaque, or arguments don't match any clause)

Two primary variants exist:
- `reduce` returns the reduced term only
- `reduceB` returns the term wrapped in `Blocked` with blocking metadata

Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:83-89]()

### Simplify and Normalise

`Simplify` reduces subterms in positions that cannot create new top-level redexes (i.e., not under binders).

`Normalise` performs full normalization, reducing all subterms including those under binders.

Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-90]()

---

## The Blocked Type and Blocking Conditions

When reduction cannot proceed because an uninstantiated meta-variable blocks progress, the result is wrapped in `Blocked`.

Diagram: Blocked and Blocker Code Entities
```mermaid
graph TD
    BlockedA["Blocked a\n(Agda.Syntax.Internal)"]
    BCase["Blocked Blocker a\n(stuck, waiting for meta)"]
    NBCase["NotBlocked NotBlockedReason a\n(in WHNF, no blocker)"]
    BL["Blocker"]
    UM["UnblockOnMeta MetaId"]
    UA["UnblockOnAll Set-Blocker"]
    UY["UnblockOnAny Set-Blocker"]

    BlockedA --> BCase
    BlockedA --> NBCase
    BCase --> BL
    BL --> UM
    BL --> UA
    BL --> UY
```
Sources: [src/full/Agda/Syntax/Internal.hs:87-93]()

### Blocking Utilities

| Function | Signature / Role |
|----------|------------------|
| `ifBlocked` | Dispatch on blocked vs. not-blocked |
| `isBlocked` | Return blocker if blocked |
| `fromBlocked` | Extract wrapped value |
| `abortIfBlocked` | Throw pattern violation if blocked |
| `blockOnError` | Suspend computation on a given blocker |
| `neverUnblock` | Sentinel: term is neutral, will not reduce further |

Sources: [src/full/Agda/TypeChecking/Reduce/Monad.hs:26-90]()

---

## Definition Unfolding Pipeline and Fast Reduction Engine

When `reduce` encounters `Def f es`, the definition unfolding pipeline executes:

Diagram: Definition Reduction Pipeline with Code Entities
```mermaid
flowchart TD
    In["reduce: Def f es"]
    Opaque["Opacity check\nAgda.TypeChecking.Opacity"]
    Fast["Fast evaluator\nAgda.TypeChecking.Reduce.Fast"]
    Slow["slowReduceTerm"]
    CC["CompiledClause.Match\nAgda.TypeChecking.CompiledClause.Match"]
    PM["Patterns.Match\nAgda.TypeChecking.Patterns.Match"]
    RW["Rewriting\nAgda.TypeChecking.Rewriting"]
    Out["Reduced term or Blocked blocker t"]

    In --> Opaque
    Opaque -->|"f is opaque"| Out
    Opaque -->|"f is transparent"| Fast
    Fast -->|"success"| Out
    Fast -->|"falls back"| Slow
    Slow --> CC
    CC -->|"clause matches"| Out
    CC -->|"blocked on meta"| Out
    CC -->|"no compiled clauses"| PM
    PM -->|"matches or blocked"| Out
    PM -->|"no match"| RW
    RW -->|"rule fires"| Out
    RW -->|"no rule applies"| Out
```
Sources: [src/full/Agda/TypeChecking/CompiledClause/Match.hs:23-33](), [src/full/Agda/TypeChecking/Reduce/Fast.hs:42-44]()

### Compiled Clauses

`CompiledClauses` [src/full/Agda/TypeChecking/CompiledClause.hs:62-76]() represent the decision tree generated from a function's clauses after coverage checking. They are used by the fast reduction engine and `matchCompiled` [src/full/Agda/TypeChecking/CompiledClause/Match.hs:23-28]().

The `CompiledClauses` data type [src/full/Agda/TypeChecking/CompiledClause.hs:62-76]() can be:
- `Case (Arg Int) (Case (CompiledClauses' a))`: A case split on the `n`-th argument.
- `Done ClauseNumber ClauseRecursive [Arg ArgName] a`: A successful match, yielding a body `a`.
- `Fail [Arg ArgName]`: An absurd case.

The `Case` constructor contains `Branches` [src/full/Agda/TypeChecking/CompiledClause.hs:40-59]() which can have:
- `conBranches`: Map from constructor/projection names to subtrees.
- `etaBranch`: For eta-record constructors.
- `litBranches`: Map from literals to subtrees.
- `catchallBranch`: A fallback branch.
- `projPatterns`: Indicates if it's a record construction (copatterns).
- `lazyMatch`: Indicates a lazy pattern match.

The `compileClauses` function [src/full/Agda/TypeChecking/CompiledClause/Compile.hs:60-65]() generates `CompiledClauses` from a list of `Clause`s, potentially using a `SplitTree` from coverage checking. `translateCompiledClauses` [src/full/Agda/TypeChecking/RecordPatterns.hs:149-153]() transforms compiled clauses to handle record patterns by replacing them with projections.

Sources: [src/full/Agda/TypeChecking/CompiledClause.hs:35-112](), [src/full/Agda/TypeChecking/CompiledClause/Compile.hs:40-103](), [src/full/Agda/TypeChecking/CompiledClause/Match.hs:23-28](), [src/full/Agda/TypeChecking/RecordPatterns.hs:149-153]()

### The Fast Reduction Engine

`Agda.TypeChecking.Reduce.Fast` [src/full/Agda/TypeChecking/Reduce/Fast.hs:42-43]() is an optimized evaluator operating directly on the `CompiledClauses` tree. It avoids repeated clause-tree traversal, falling back to slow reduction for corecursion, missing compiled clauses, or unsupported redexes.

The fast reducer uses an Agda Abstract Machine (AM) which is a call-by-need environment machine with an implicit heap maintained using `STRef`s [src/full/Agda/TypeChecking/Reduce/Fast.hs:12-14]().

Key optimizations in `Agda.TypeChecking.Reduce.Fast`:
- **Memoization of `getConstInfo`**: Reduces signature lookups [src/full/Agda/TypeChecking/Reduce/Fast.hs:18-22]().
- **Optimized case trees (`CompactDef`)**: A streamlined representation of definitions for reduction, dropping constructor arity, using `NameId` instead of `QName` for map keys, and special handling for natural number successors [src/full/Agda/TypeChecking/Reduce/Fast.hs:24-33](). `compactDef` [src/full/Agda/TypeChecking/Reduce/Fast.hs:127-130]() converts a `Definition` into a `CompactDef`.
- **Built-in/primitive functions**: `CompactDef` has a special representation for these, allowing them to be implemented as pure functions from `Literal`s [src/full/Agda/TypeChecking/Reduce/Fast.hs:38-40]().

The `match'` function in `Agda.TypeChecking.CompiledClause.Match` [src/full/Agda/TypeChecking/CompiledClause/Match.hs:62-62]() is central to navigating the `CompiledClauses` tree. It uses a `Stack` of `Frame`s to manage the reduction process [src/full/Agda/TypeChecking/CompiledClause/Match.hs:35-41]().

Sources: [src/full/Agda/TypeChecking/Reduce/Fast.hs:12-43](), [src/full/Agda/TypeChecking/Reduce/Fast.hs:127-130](), [src/full/Agda/TypeChecking/CompiledClause/Match.hs:35-62]()

---

## Meta-Variable Instantiation During Reduction

Meta-variables stored in the meta store are consulted during `Instantiate` passes.

The `SyntacticEquality` module [src/full/Agda/TypeChecking/SyntacticEquality.hs:18-24]() provides `checkSyntacticEquality` [src/full/Agda/TypeChecking/SyntacticEquality.hs:72-80]() which performs a syntactic equality check that takes meta instantiations into account but does not reduce. It uses a `SynEqM` monad [src/full/Agda/TypeChecking/SyntacticEquality.hs:112-113]() and a fuel mechanism (`eSyntacticEqualityFuel`) [src/full/Agda/TypeChecking/SyntacticEquality.hs:87-90]() to limit the depth of instantiation.

Sources: [src/full/Agda/TypeChecking/SyntacticEquality.hs:18-113]()

---

# Page: Pattern Matching and Coverage Checking

# Pattern Matching and Coverage Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/MakeCase.hs](src/full/Agda/Interaction/MakeCase.hs)
- [src/full/Agda/Syntax/Internal/Pattern.hs](src/full/Agda/Syntax/Internal/Pattern.hs)
- [src/full/Agda/TypeChecking/Coverage.hs](src/full/Agda/TypeChecking/Coverage.hs)
- [src/full/Agda/TypeChecking/Coverage/Match.hs](src/full/Agda/TypeChecking/Coverage/Match.hs)
- [src/full/Agda/TypeChecking/Implicit.hs](src/full/Agda/TypeChecking/Implicit.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs-boot](src/full/Agda/TypeChecking/MetaVars.hs-boot)
- [src/full/Agda/TypeChecking/Patterns/Abstract.hs](src/full/Agda/TypeChecking/Patterns/Abstract.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs](src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/Problem.hs](src/full/Agda/TypeChecking/Rules/LHS/Problem.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/ProblemRest.hs](src/full/Agda/TypeChecking/Rules/LHS/ProblemRest.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs](src/full/Agda/TypeChecking/Rules/LHS/Unify.hs)
- [src/full/Agda/TypeChecking/Telescope.hs](src/full/Agda/TypeChecking/Telescope.hs)

</details>



This page documents the pattern matching and coverage checking system in Agda's type checker. It covers how clauses are checked for completeness, how the internal LHS checking pipeline works, how dependent unification is used to specialize indices, and how interactive case splitting is implemented. For information about how terms are reduced after matching, see the Term Reduction page ([2.4]()). For record-specific eta-expansion during matching, see the Record Types page ([2.6]()).

---

## System Overview

Pattern matching and coverage checking span several cooperating subsystems:

* **Coverage checking** verifies that a function's clauses are exhaustive and optionally warns about unreachable clauses. It produces a `SplitTree` used by the compiler backends [src/full/Agda/TypeChecking/Coverage.hs:103-107]().
* **LHS checking** translates a user-written clause left-hand side (abstract syntax) into an internal `Clause` with de Bruijn patterns. It uses dependent unification to handle indexed datatypes [src/full/Agda/TypeChecking/Rules/LHS.hs]() (and `[src/full/Agda/TypeChecking/Rules/LHS/Unify.hs]()).
* **Dependent unification** (`unifyIndices`) is the core algorithm that specializes telescope variables given constructor argument equations [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:1-125]().
* **Interactive case splitting** (`makeCase`) uses the coverage checker to compute new clauses for an interaction point, filtering out already-covered cases [src/full/Agda/Interaction/MakeCase.hs]().
* **Implicit pattern insertion** fills in omitted hidden and instance arguments in user-supplied pattern lists [src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs]() and [src/full/Agda/TypeChecking/Implicit.hs]().

```mermaid
flowchart TD
    A["checkFunDef / checkFunDef'\nAgda.TypeChecking.Rules.Def"] --> B["checkLeftHandSide\nAgda.TypeChecking.Rules.LHS"]
    B --> C["insertImplicitPatternsT\nAgda.TypeChecking.Rules.LHS.Implicit"]
    B --> D["unifyIndices\nAgda.TypeChecking.Rules.LHS.Unify"]
    B --> E["LHSState / Problem\nAgda.TypeChecking.Rules.LHS.Problem"]
    A --> F["coverageCheck\nAgda.TypeChecking.Coverage"]
    F --> G["cover\nAgda.TypeChecking.Coverage"]
    G --> H["match\nAgda.TypeChecking.Coverage.Match"]
    G --> D
    G --> I["SplitTree\nAgda.TypeChecking.Coverage.SplitTree"]
    J["makeCase\nAgda.Interaction.MakeCase"] --> F
    J --> K["parseVariables\nAgda.Interaction.MakeCase"]
```
Sources: [src/full/Agda/TypeChecking/Rules/LHS.hs](), [src/full/Agda/TypeChecking/Coverage.hs:95-168](), [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:1-125](), [src/full/Agda/Interaction/MakeCase.hs:70-82]()

---

## Key Data Structures

### SplitClause

A `SplitClause` (constructor `SClause`) represents the current state of a coverage-checking split. It is defined in `Agda.TypeChecking.Coverage.SplitClause` and used throughout the coverage module.

| Field | Type | Meaning |
|---|---|---|
| `scTel` | `Telescope` | Variables in scope for this split position |
| `scPats` | `[NamedArg SplitPattern]` | Patterns at the split position (using `SplitPattern`) |
| `scSubst` | `PatternSubstitution` | Substitution accumulated from constructor splits |
| `scCheckpoints` | `CheckpointSubstitution` | Saved checkpoints for context management |
| `scTarget` | `Maybe (Dom Type)` | The type being eliminated (if known) |

The initial `SClause` is constructed in `coverageCheck` [src/full/Agda/TypeChecking/Coverage.hs:127]() as:
`SClause gamma xs idS checkpoints (Just (defaultDom a))`
where `gamma` is the full parameter telescope and `xs` are fresh variable patterns.

Sources: [src/full/Agda/TypeChecking/Coverage.hs:107-131]()

### SplitTree

`SplitTree` is produced by coverage checking and consumed by compilation backends (see [4.1]()). It records the decision tree structure. Defined in `Agda.TypeChecking.Coverage.SplitTree`.

| Constructor | Meaning |
|---|---|
| `SplittingDone n` | Leaf: matched by a clause of arity `n` |
| `SplitAt arg strictness branches` | Internal node: split on argument position `arg`, with one branch per constructor/projection |

Sources: [src/full/Agda/TypeChecking/Coverage.hs]()

### CoverResult

Returned by the `cover` function [src/full/Agda/TypeChecking/Coverage.hs:139]().

| Field | Meaning |
|---|---|
| `coverSplitTree` | The generated `SplitTree` |
| `coverUsedClauses` | `IntSet` of clause indices that contributed to covering |
| `coverMissingClauses` | `[(Telescope, [NamedArg DeBruijnPattern])]` — uncovered patterns |
| `coverPatterns` | Covering clauses (used for Cubical IApply confluence) |
| `coverNoExactClauses` | `IntSet` of clauses that are not exact splits (relevant for `--exact-split`) |

Sources: [src/full/Agda/TypeChecking/Coverage.hs:139-151]()

### Problem and LHSState

Defined in `src/full/Agda/TypeChecking/Rules/LHS/Problem.hs`, these represent the incremental state during LHS checking.

**`Problem a`** holds the outstanding matching work:

| Field | Meaning |
|---|---|
| `_problemEqs` | `[ProblemEq]` — typed equations between user patterns and internal terms |
| `_problemRestPats` | `[NamedArg A.Pattern]` — patterns not yet given a type (pending further reduction) |
| `_problemCont` | Continuation to check the RHS once LHS is resolved |

**`LHSState a`** is the overall state [src/full/Agda/TypeChecking/Rules/LHS/Problem.hs:109-111]():

| Field | Meaning |
|---|---|
| `_lhsTel` | `Telescope` of pattern variables accumulated so far |
| `_lhsOutPat` | `[NamedArg DeBruijnPattern]` — output patterns (de Bruijn indexed) |
| `_lhsProblem` | The current `Problem` |
| `_lhsTarget` | `Arg Type` — type being eliminated |
| `_lhsPartialSplit` | Track partial (cubical) splits |
| `_lhsIndexedSplit` | Whether any indexed inductive split has occurred |

Sources: [src/full/Agda/TypeChecking/Rules/LHS/Problem.hs:85-178]()

---

## Coverage Checking Pipeline

### Entry Point: `coverageCheck`

`coverageCheck` in `src/full/Agda/TypeChecking/Coverage.hs` is called after all clauses of a definition have been type-checked. It:

1. Computes a `telView` up to `-1` on the definition type `t` [src/full/Agda/TypeChecking/Coverage.hs:112]().
2. Captures the initial context telescope and checkpoints [src/full/Agda/TypeChecking/Coverage.hs:116]().
3. Constructs the initial split clause `SClause` [src/full/Agda/TypeChecking/Coverage.hs:127]().
4. Invokes `cover YesInferMissing f cs sc` to compute the `CoverResult` [src/full/Agda/TypeChecking/Coverage.hs:139]().
5. Stores covering clauses if `--cubical` or keeping covering clauses is requested [src/full/Agda/TypeChecking/Coverage.hs:165-167]().

Sources: [src/full/Agda/TypeChecking/Coverage.hs:95-168]()

### The `cover` Function

`cover` is the main recursive workhorse. For a given `SplitClause`, it calls `match cs ps` (from `Agda.TypeChecking.Coverage.Match`) and dispatches on the result:

```mermaid
flowchart TD
    A["match cs ps\nAgda.TypeChecking.Coverage.Match"] --> B["Yes (i, mps)\nClause i covers it"]
    A --> C["No\nNot covered"]
    A --> D["Block res bs\nNeed to split"]
    B --> E["applyCl: instantiate clause\nmark as used"]
    C --> F["infer missing instance clause\nor report as missing"]
    D --> G["trySplitRes: try copattern split"]
    D --> H["splitStrategy: order blocking vars"]
    H --> I["split on each candidate\nrecurse into sub-clauses"]
    I --> J["etaRecordSplits: insert eta expansions\ninto SplitTree"]
```
Sources: [src/full/Agda/TypeChecking/Coverage.hs](), [src/full/Agda/TypeChecking/Coverage/Match.hs:99-114]()

### Pattern Matching: `match` and `matchClause`

In `src/full/Agda/TypeChecking/Coverage/Match.hs`, `match` folds over all clauses calling `matchClause` [src/full/Agda/TypeChecking/Coverage/Match.hs:103-107]().

**`Match` result type:**

| Constructor | Meaning |
|---|---|
| `Yes a` | Clause covers the split clause; `a` is the `SplitInstantiation` |
| `No` | Clause definitely does not match |
| `Block { blockedOnResult, blockedOnVars }` | Need more splitting |

Sources: [src/full/Agda/TypeChecking/Coverage/Match.hs:50-60]()

---

## LHS Checking Pipeline

LHS checking converts abstract-syntax patterns into internal `DeBruijnPattern`s.

### Left-Hand Side Checking Entry Point

`checkLeftHandSide` in `src/full/Agda/TypeChecking/Rules/LHS.hs` is the main entry point. It handles initialization of the `LHSState`, recursive checking of patterns, and unification of indices for dependent types.

Sources: [src/full/Agda/TypeChecking/Rules/LHS.hs:4-13]()

### Implicit Pattern Insertion

`insertImplicitPatternsT` in `src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs` inserts `WildP` placeholders for omitted hidden or instance arguments. It views the type up to the first visible argument, calls `insertImplicit` to compute how many implicit arguments precede the next user pattern, and prepends `implicitP info` patterns [src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs:60-106]().

Sources: [src/full/Agda/TypeChecking/Rules/LHS/Implicit.hs:32-106](), [src/full/Agda/TypeChecking/Implicit.hs:49-67]()

---

## Dependent Unification: `unifyIndices`

`unifyIndices` in `src/full/Agda/TypeChecking/Rules/LHS/Unify.hs` is the core algorithm for specializing datatype index variables as described in *“Unifiers as Equivalences: Proof-Relevant Unification of Dependently Typed Data”* (ICFP 2016) [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:5-8]().

### Unification Strategy and Engine

The algorithm applies a **strategy** taking a unification problem and producing a list of suggested `UnifyStep`s, which the **unification engine** (`unifyStep`) attempts to apply [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:40-48]().

```mermaid
flowchart LR
    A["completeStrategyAt k s\nAgda.TypeChecking.Rules.LHS.Unify"] --> S1["skipIrrelevantStrategy"]
    A --> S2["basicUnifyStrategy"]
    A --> S3["literalStrategy"]
    A --> S4["dataStrategy"]
    A --> S5["etaExpandVarStrategy"]
    A --> S6["etaExpandEquationStrategy"]
    A --> S7["injectiveTypeConStrategy"]
    A --> S8["injectivePragmaStrategy"]
    A --> S9["simplifySizesStrategy"]
    A --> S10["checkEqualityStrategy"]
```
Sources: [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:40-119]()

### Unification Steps

| Step | Triggered by | Effect |
|---|---|---|
| `Deletion` | definitional equality | Remove equation; forbidden by `--without-K` [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:51-54]() |
| `Solution` | flexible variable | Substitute variable; may eta-expand [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:56-59]() |
| `Injectivity` | same constructor | Decompose into field equations [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:61-65]() |
| `Conflict` | distinct constructors | Return `NoUnify` [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:67-70]() |
| `Cycle` | strongly rigid occurrence | Return `NoUnify` [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:71-73]() |
| `EtaExpandVar` | record type variable | Replace var by field variables [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:74-77]() |
| `TypeConInjectivity` | `@injective` type | Decompose into argument equations [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:91-94]() |

Sources: [src/full/Agda/TypeChecking/Rules/LHS/Unify.hs:50-94]()

---

## Interactive Case Splitting: `makeCase`

`makeCase` in `src/full/Agda/Interaction/MakeCase.hs` is the entry point called by the Emacs mode `C-c C-c` command.

### Flow

```mermaid
sequenceDiagram
    participant E as "Emacs / Client"
    participant MC as "makeCase\nAgda.Interaction.MakeCase"
    participant PV as "parseVariables\nAgda.Interaction.MakeCase"
    participant CS as "splitClauseWithAbsurd\nAgda.TypeChecking.Coverage"
    participant CC as "isCovered\nAgda.TypeChecking.Coverage"

    E->>MC: InteractionId, Range, split vars string
    MC->>PV: parse variable names to SplitAction list
    PV-->>MC: [SplitAction]
    MC->>CS: split on each SplitOnVariable
    CS-->>MC: [(SplitClause, isAbsurd)]
    MC->>CC: filterOutExistingClauses
    CC-->>MC: filtered [(SplitClause, isAbsurd)]
    MC-->>E: [A.Clause]
```
Sources: [src/full/Agda/Interaction/MakeCase.hs:73-82](), [src/full/Agda/TypeChecking/Coverage.hs:12-16]()

### `parseVariables`

Converts user-typed strings to `SplitAction`s by resolving strings to abstract names via scope information and looking them up in the clause context [src/full/Agda/Interaction/MakeCase.hs:73-168]().

| `SplitAction` | Effect |
|---|---|
| `SplitOnVariable i` | Perform case split on variable `i` [src/full/Agda/Interaction/MakeCase.hs:60-61]() |
| `RevealHiddenVariable i` | Make hidden variable visible [src/full/Agda/Interaction/MakeCase.hs:58-59]() |
| `RevealDotPattern name` | Mark as dot pattern [src/full/Agda/Interaction/MakeCase.hs:56-57]() |

Sources: [src/full/Agda/Interaction/MakeCase.hs:55-68]()

---

## Inferring Missing Instance Clauses

When `cover` encounters a `No` result for a target type that is `Instance`, and `YesInferMissing` is set, `inferMissingClause` is called to generate an instance meta and add the inferred clause to the signature [src/full/Agda/TypeChecking/Coverage.hs:101-139]().

Sources: [src/full/Agda/TypeChecking/Coverage.hs:95-139]()

---

# Page: Record Types

# Record Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/EtaContract.hs](src/full/Agda/TypeChecking/EtaContract.hs)
- [src/full/Agda/TypeChecking/ProjectionLike.hs](src/full/Agda/TypeChecking/ProjectionLike.hs)
- [src/full/Agda/TypeChecking/Records.hs](src/full/Agda/TypeChecking/Records.hs)

</details>



This page documents how Agda handles record types internally: the query predicates that inspect record definitions, the eta-expansion and contraction machinery, singleton-record detection, projection type computation, projection-pattern normalization, projection-like optimization, and the `RecordFieldWarning` system. The primary implementation lives in [src/full/Agda/TypeChecking/Records.hs](), with eta contraction in [src/full/Agda/TypeChecking/EtaContract.hs]() and projection-like optimization in [src/full/Agda/TypeChecking/ProjectionLike.hs]().

For the surface-level translation pipeline that translates concrete record expressions into internal form, see the [Syntax Translation Pipeline](#2.2). For pattern matching and coverage checking that uses record projections, see [Pattern Matching and Coverage Checking](#2.5). For term reduction, which interacts closely with eta expansion, see [Term Reduction and Normalization](#2.4).

---

## Key Data Structures

The functions in this module operate on internal types defined across `Agda.TypeChecking.Monad.Base` and `Agda.Syntax.Internal`.

| Type | Location | Role |
|---|---|---|
| `RecordData` | `Agda.TypeChecking.Monad.Base` | Complete definition of a record type stored in the signature |
| `ConHead` | `Agda.Syntax.Internal` | Constructor identity plus field names |
| `Projection` | `Agda.TypeChecking.Monad.Base` | Metadata attached to a projection function |
| `EtaEquality` | `Agda.Syntax.Internal` | `YesEta` / `NoEta PatternOrCopattern` — eta status of a record |
| `RecordFieldWarning` | `Agda.TypeChecking.Monad.Base.Warning` | `TooManyFields` / `DuplicateFields` warnings |
| `ElimType` | [src/full/Agda/TypeChecking/Records.hs]() | `ArgT (Dom Type)` or `ProjT { projTRec, projTField }` |

Relevant `RecordData` fields used throughout [src/full/Agda/TypeChecking/Records.hs]():

| Field | Type | Description |
|---|---|---|
| `_recConHead` | `ConHead` | The record constructor |
| `_recFields` | `[Dom QName]` | Ordered field projections |
| `_recTel` | `Telescope` | The record telescope (field types) |
| `_recEtaEquality` | `EtaEquality` | Whether this record has eta equality |
| `_recEtaEquality'` | `HasEta` | Inferred vs user-declared eta status |
| `_recInduction` | `Maybe Induction` | `Just Inductive` / `Just CoInductive` / `Nothing` |
| `_recMutual` | `Maybe [QName]` | Mutual block (empty = non-recursive) |
| `_recTerminates` | `Maybe Bool` | Whether termination check succeeded |

Sources: [src/full/Agda/TypeChecking/Records.hs:1-55]()

---

## Query Functions

These functions look up record information from the signature and are usable in any monad that has `HasConstInfo`.

Diagram: Record classification and query flow

```mermaid
flowchart TD
    A["QName"] --> B["isRecord"]
    B -->|"Just RecordData"| C["record definition found"]
    B -->|"Nothing"| D["not a record"]
    C --> E["isEtaRecord\n(checks EtaEquality + Quantity)"]
    C --> F["isInductiveRecord\n(recInduction /= Just CoInductive)"]
    C --> G["isRecordConstructor\n(via conData field)"]
    E --> H["isEtaRecordDef\n(recEtaEquality == YesEta)"]
    G --> I["isEtaRecordConstructor"]
    I --> H
```
Sources: [src/full/Agda/TypeChecking/Records.hs:197-510]()

| Function | Signature | Description |
|---|---|---|
| `isRecord` | `QName -> m (Maybe RecordData)` | Returns `Just` if the name is a record; `Nothing` otherwise [src/full/Agda/TypeChecking/Records.hs:194-210]() |
| `getRecordDef` | `QName -> m RecordData` | Like `isRecord` but throws `ShouldBeRecordType` on failure [src/full/Agda/TypeChecking/Records.hs:211-220]() |
| `isRecordType` | `Type -> m (Maybe (QName, Args, RecordData))` | Reduces the type; succeeds only if fully unblocked [src/full/Agda/TypeChecking/Records.hs:221-240]() |
| `tryRecordType` | `Type -> m (Either (Blocked Type) (...))` | Like `isRecordType` but returns the blocked type on failure [src/full/Agda/TypeChecking/Records.hs:241-260]() |
| `getRecordConstructor` | `QName -> m ConHead` | Returns the (range-killed) constructor head [src/full/Agda/TypeChecking/Records.hs:261-275]() |
| `getRecordFieldNames` | `QName -> m [Dom C.Name]` | Returns concrete field names with `ArgInfo` [src/full/Agda/TypeChecking/Records.hs:276-290]() |
| `isEtaRecord` | `QName -> m Bool` | True if eta-expandable and constructor quantity compatible [src/full/Agda/TypeChecking/Records.hs:454-463]() |
| `isEtaRecordType` | `Type -> m (Maybe (QName, Args))` | Combines `isEtaRecord` check with type decomposition [src/full/Agda/TypeChecking/Records.hs:464-480]() |
| `isRecordConstructor` | `QName -> m (Maybe (QName, RecordData))` | True if name is a record constructor; returns record name + def [src/full/Agda/TypeChecking/Records.hs:481-500]() |
| `isRecursiveRecord` | `QName -> TCM Bool` | Checks `recRecursive_` from the stored `RecordData` [src/full/Agda/TypeChecking/Records.hs:501-510]() |

Sources: [src/full/Agda/TypeChecking/Records.hs:194-548]()

---

## Projection Type Computation

Diagram: Projection type extraction pipeline

```mermaid
flowchart LR
    A["f : QName\nt : Type"] --> B["origProjection f\n→ (f', def, mp)"]
    B --> C["getDefType f t\n→ Maybe Type"]
    C --> D{"mp has\nprojIndex n?"}
    D -->|"n <= 0"| E["return defType def"]
    D -->|"n > 0"| F["extract n-1 params\nfrom t via allApplyElims"]
    F --> G["piApplyM a pars\n→ instantiated type"]
    G --> H["shouldBeProjectible\nor projectTyped"]
```
Sources: [src/full/Agda/TypeChecking/Records.hs:284-398]()

- **`origProjection f`**: Resolves a (possibly module-applied) projection `f` back to its original `projOrig` name, returning `(origName, origDef, maybeProjection)` [src/full/Agda/TypeChecking/Records.hs:284-320]().
- **`getDefType f t`**: Given projection function `f` and its principal argument's *reduced* type `t`, returns `Just` the instantiated type of `f` [src/full/Agda/TypeChecking/Records.hs:321-360]().
- **`projectTyped v t o f`**: Given record value `v : t` and projection `f`, returns `Just (dom, f v, fieldType)` — the domain of `f`, the projected term, and the type of the projected value [src/full/Agda/TypeChecking/Records.hs:361-410]().
- **`shouldBeProjectible v t o f`**: Like `projectTyped` but raises a `ShouldBeRecordType` error if it fails [src/full/Agda/TypeChecking/Records.hs:411-430]().

Sources: [src/full/Agda/TypeChecking/Records.hs:284-448]()

---

## Eta Expansion

### `etaExpandRecord` Family

Diagram: Eta expansion control flow

```mermaid
flowchart TD
    A["etaExpandRecord r pars u"] --> B["etaExpandRecord' False r pars u"]
    C["forceEtaExpandRecord r pars u"] --> D["etaExpandRecord' True r pars u"]
    B --> E["etaExpandRecord'_ False r pars def u"]
    D --> F["etaExpandRecord'_ True r pars def u"]
    E --> G{"u = Con con ci es?"}
    F --> G
    G -->|"yes"| H["return (tel', con, ci, args)\nalready expanded"]
    G -->|"no"| I["build projections:\nu applyE [Proj ProjSystem x]\nfor each x in recFields"]
    I --> J["return (tel', con, ConOSystem, xs')"]
```
Sources: [src/full/Agda/TypeChecking/Records.hs:676-779]()

- **`etaExpandRecord r pars u`**: Eta-expands a term `u` of record type `r pars` [src/full/Agda/TypeChecking/Records.hs:676-710]().
- **`forceEtaExpandRecord`**: Ignores the `_recEtaEquality` flag when expansion is required [src/full/Agda/TypeChecking/Records.hs:711-730]().
- **`etaExpandBoundVar i`**: Given de Bruijn index `i` whose type is an eta-record, replaces the variable with the full record telescope in the context [src/full/Agda/TypeChecking/Records.hs:549-610]().

Sources: [src/full/Agda/TypeChecking/Records.hs:549-675]()

---

## Eta Contraction

**`etaContractRecord r c ci args`** (implemented in [src/full/Agda/TypeChecking/EtaContract.hs]()) attempts to contract a fully-applied record constructor back to a single value [src/full/Agda/TypeChecking/Records.hs:781-838]().

1. If all arguments have unusable modality, fall back [src/full/Agda/TypeChecking/EtaContract.hs:85-93]().
2. For each `(arg, fieldName)` pair, verify if the argument matches `h es ++ [Proj _ f]` where `f == fieldName` [src/full/Agda/TypeChecking/EtaContract.hs:78-93]().
3. Collect non-`Nothing` candidates. If they are equal, return that single term [src/full/Agda/TypeChecking/Records.hs:781-838]().

Sources: [src/full/Agda/TypeChecking/Records.hs:781-838](), [src/full/Agda/TypeChecking/EtaContract.hs:78-93]()

---

## Eta State Management

These functions modify the stored `EtaEquality` of a record in the signature:

| Function | Effect | Sources |
|---|---|---|
| `unguardedRecord q pat` | Sets eta to `NoEta pat` for unguarded recursive records | [src/full/Agda/TypeChecking/Records.hs:511-525]() |
| `updateEtaForRecord q` | Enables `YesEta` if non-coinductive and previously inferred `NoEta` | [src/full/Agda/TypeChecking/Records.hs:526-548]() |

Sources: [src/full/Agda/TypeChecking/Records.hs:511-548]()

---

## Singleton Record Detection

Diagram: Singleton type checking flow

```mermaid
flowchart TD
    A["isSingletonType t"] --> B["isSingletonType' False t mempty"]
    C["isSingletonTypeModuloRelevance t"] --> D["isSingletonType' True t mempty"]
    B --> E["telView t → TelV tel core"]
    D --> E
    E --> F["abortIfBlocked core"]
    F --> G{"isRecordType core?"}
    G -->|"Yes + isEtaRecordDef"| H["isSingletonRecord' regardIrrelevance r ps rs"]
    G -->|"No"| I["isCubicalSubtype? → subtype check"]
    H --> J{"all fields singleton?"}
    J -->|"yes"| K["return Just (mkCon c ConOSystem args)"]
    J -->|"no / blocked"| L["return Nothing / throw patternViolation"]
```
Sources: [src/full/Agda/TypeChecking/Records.hs:839-962]()

- **`isSingletonRecord' regardIrrelevance r ps rs`**: Checks whether every field type in the instantiated record telescope has a unique inhabitant, tracking visited records via `rs` [src/full/Agda/TypeChecking/Records.hs:850-920]().
- **`isSingletonType'`**: Handles Cubical `Sub` types via `isCubicalSubtype` [src/full/Agda/TypeChecking/Records.hs:921-962]().

Sources: [src/full/Agda/TypeChecking/Records.hs:839-1035]()

---

## Field Ordering and Missing Field Insertion

Diagram: Field assignment elaboration and warning flow

```mermaid
flowchart LR
    A["record expression\nfield assignments"] --> B["insertMissingFields\n(insertMissingFieldsWarn /\ninsertMissingFieldsFail)"]
    B --> C["orderFields\n→ Writer RecordFieldWarning"]
    C --> D{"warn or fail?"}
    D -->|"Warn"| E["warnOnRecordFieldWarnings\n→ TCM a"]
    D -->|"Fail"| F["failOnRecordFieldWarnings\n→ TCM a"]
    E --> G["warning . RecordFieldWarning"]
    F --> H["typeError . recordFieldWarningToError"]
```
Sources: [src/full/Agda/TypeChecking/Records.hs:56-192]()

- **`orderFields orig r fill axs fs`**: Validates provided fields against official record fields `axs`, detecting duplicate and spurious fields while filling missing ones [src/full/Agda/TypeChecking/Records.hs:63-88]().
- **`insertMissingFields o r placeholder fs axs`**: Enriches given fields with placeholders for missing explicit fields [src/full/Agda/TypeChecking/Records.hs:132-155]().

Sources: [src/full/Agda/TypeChecking/Records.hs:56-192]()

---

## Projection Pattern Normalization

The `NormaliseProjP` type class normalizes projection patterns by replacing them with the original projection (`projOrig`) before module application [src/full/Agda/TypeChecking/Records.hs:1037-1058]().

Diagram: NormaliseProjP implementation class hierarchy

```mermaid
classDiagram
    class NormaliseProjP {
        <<typeclass>>
        +normaliseProjP(a) HasConstInfo m => m a
    }
    class ClauseInstance {
        normaliseProjP Clause
    }
    class PatternInstance {
        normaliseProjP Pattern_x
    }
    class ArgInstance {
        normaliseProjP Arg_a
    }
    class NamedInstance {
        normaliseProjP Named__a
    }
    class ListInstance {
        normaliseProjP List_a
    }
    NormaliseProjP <|-- ClauseInstance
    NormaliseProjP <|-- PatternInstance
    NormaliseProjP <|-- ArgInstance
    NormaliseProjP <|-- NamedInstance
    NormaliseProjP <|-- ListInstance
```
Sources: [src/full/Agda/TypeChecking/Records.hs:1037-1058]()

---

## Projection-Like Optimization

Agda implements a "projection-like" optimization to drop redundant parameters from functions that behave like projections, especially in the context of nested records. This is handled by the [src/full/Agda/TypeChecking/ProjectionLike.hs]() module.

A function `f` is considered projection-like if:
1. Its type is `f : Γ → D Γ → ...` where `D` is a type constructor that never reduces [src/full/Agda/TypeChecking/ProjectionLike.hs:33-35]().
2. For any well-typed application `f pars u ...`, the type of `u` is inferable [src/full/Agda/TypeChecking/ProjectionLike.hs:36-38]().

This allows `pars` to be dropped. Typical projection-like functions are compositions of projections from nested records [src/full/Agda/TypeChecking/ProjectionLike.hs:44-46]().

The `ProjectionView` data type categorizes terms:
- `ProjectionView proj self spine`: A projection or projection-like function applied to its principal argument [src/full/Agda/TypeChecking/ProjectionLike.hs:95-101]().
- `LoneProjectionLike f ai`: A projection-like function missing its principal argument [src/full/Agda/TypeChecking/ProjectionLike.hs:102-104]().
- `NoProjection v`: Not a projection or projection-like term [src/full/Agda/TypeChecking/ProjectionLike.hs:105-106]().

The `projView` function inspects a `Term` to determine if it's a projection-like application [src/full/Agda/TypeChecking/ProjectionLike.hs:117-132](). `reduceProjectionLike` reduces away top-level projection-like functions [src/full/Agda/TypeChecking/ProjectionLike.hs:134-146](). The `elimView` function transforms prefix projection-like applications into postfix ones, used in conversion checking [src/full/Agda/TypeChecking/ProjectionLike.hs:157-178]().

Sources: [src/full/Agda/TypeChecking/ProjectionLike.hs:1-178]()

---

## Interaction With Other Subsystems

Diagram: Subsystem dependency graph for [src/full/Agda/TypeChecking/Records.hs]()

```mermaid
flowchart TD
    A["Records.hs"] --> B["Reduce.hs\n(abortIfBlocked, reduce, instantiate)"]
    A --> C["Substitute.hs\n(apply, applySubst, liftS, raiseS)"]
    A --> D["Telescope.hs\n(telView, telePi, teleLam)"]
    A --> E["Irrelevance.hs\n(isIrrelevantOrPropM, usableModality)"]
    A --> F["ProjectionLike.hs\n(eligibleForProjectionLike)"]
    A --> G["Primitive.Cubical.Base\n(isCubicalSubtype)"]
    A --> H["Monad.Base.Warning\n(RecordFieldWarning)"]
    A --> I["TCM Monad\n(getConstInfo, modifyRecEta, getScope)"]
```
Sources: [src/full/Agda/TypeChecking/Records.hs:1-55]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/Free.hs](src/full/Agda/TypeChecking/Free.hs)
- [src/full/Agda/TypeChecking/Monad/Context.hs](src/full/Agda/TypeChecking/Monad/Context.hs)
- [src/full/Agda/TypeChecking/Substitute/Class.hs](src/full/Agda/TypeChecking/Substitute/Class.hs)

</details>



This page documents the type-checking context system in Agda's type checker: how the local variable context is represented, extended, queried, and restored. It covers the `MonadAddContext` type class, the checkpoint mechanism for tracking context changes, module checkpoints, `underAbstraction` for entering lambda-bound scopes, and the full suite of context query functions.

For the monad infrastructure that hosts the context (including `TCState`, `TCEnv`, and related structures), see [Type Checking Monad](#2.1). For how terms are substituted and raised relative to the context, see [Term Reduction and Normalization](#2.4).

---

## Overview

All type-checking operations run in a monad that carries a local context—a stack of typed variable bindings. This context is part of `TCEnv` (stored as `envContext` [src/full/Agda/TypeChecking/Monad/Base.hs:600]()) and is therefore scoped via `localTC`; it is not part of the global mutable `TCState`.

Each time a new variable is introduced—when checking a lambda, a telescope, or a let binding—a new entry is pushed onto the context. De Bruijn indices are used to refer to context variables, with index `0` referring to the most recently added binding.

The checkpoint mechanism records a substitution from the context at a past moment to the current context, allowing code to reconstruct how variables relate across context extensions (e.g., for module parameters).

The primary source file for this system is [src/full/Agda/TypeChecking/Monad/Context.hs]().

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:600](), [src/full/Agda/TypeChecking/Monad/Context.hs]()

---

## Context Representation

The context is a snoc-list of `ContextEntry` values [src/full/Agda/TypeChecking/Monad/Base.hs:642-646](). Each entry is a `CtxVar` holding a `Name` and a `Dom Type`.

**Key data operations** (defined in [src/full/Agda/TypeChecking/Monad/Base.hs]()):

| Operation | Description |
|---|---|
| `CxEmpty` | Empty context [src/full/Agda/TypeChecking/Monad/Base.hs:642]() |
| `CxExtendVar x a ctx` | Extend context with variable `x` of type `a` [src/full/Agda/TypeChecking/Monad/Base.hs:643]() |
| `cxDrop n ctx` | Drop the last `n` entries [src/full/Agda/TypeChecking/Monad/Base.hs:652]() |
| `cxLookup n ctx` | Look up de Bruijn index `n` [src/full/Agda/TypeChecking/Monad/Base.hs:655]() |
| `cxWithIndex f ctx` | Traverse entries with their index [src/full/Agda/TypeChecking/Monad/Base.hs:658]() |

The `contextToTel` function converts a `Context` to a `Telescope`: [src/full/Agda/TypeChecking/Monad/Context.hs:640-644]()

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:642-658](), [src/full/Agda/TypeChecking/Monad/Context.hs:640-644]()

---

## MonadAddContext

`MonadAddContext` is the central type class for adding variables to the context. It is defined in [src/full/Agda/TypeChecking/Monad/Context.hs:240-282]().

### Methods

| Method | Signature | Purpose |
|---|---|---|
| `addCtx` | `Name -> Dom Type -> m a -> m a` | Add one variable to the context [src/full/Agda/TypeChecking/Monad/Context.hs:245]() |
| `addLetBinding'` | `IsAxiom -> Origin -> Name -> Term -> Dom Type -> m a -> m a` | Add a let binding [src/full/Agda/TypeChecking/Monad/Context.hs:253-255]() |
| `updateContext` | `Substitution -> (Context -> Context) -> m a -> m a` | Modify context with an explicit substitution [src/full/Agda/TypeChecking/Monad/Context.hs:273]() |
| `withFreshName` | `Range -> ArgName -> (Name -> m a) -> m a` | Allocate a fresh name [src/full/Agda/TypeChecking/Monad/Context.hs:279]() |

### Default implementations

`defaultAddCtx` implements `addCtx` via `updateContext` and `raiseS 1`: [src/full/Agda/TypeChecking/Monad/Context.hs:283-287]()

The `TCM` instance of `MonadAddContext` wires `updateContext` into the checkpoint system: [src/full/Agda/TypeChecking/Monad/Context.hs:343-352]()

Specifically, `updateContext sub f = unsafeModifyContext f . checkpoint sub` — every context extension creates a new checkpoint [src/full/Agda/TypeChecking/Monad/Context.hs:352]().

### Monad transformer lifting

`MonadAddContext` derives automatic lifting for the standard transformer stack [src/full/Agda/TypeChecking/Monad/Context.hs:292-305](). This covers `ExceptT`, `IdentityT`, `MaybeT`, `ReaderT`, `StateT`, `WriterT`, `BlockT`, and `ListT`.

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:240-352]()

---

## AddContext — Overloaded Context Extension

The `AddContext` type class provides an overloaded `addContext` function that works for many different argument shapes [src/full/Agda/TypeChecking/Monad/Context.hs:362-364]().

Title for diagram: AddContext instance dispatch
```mermaid
flowchart TD
    A["addContext (b)"] --> B{"type of b?"}
    B --> C["Context"]
    B --> D["ContextEntry"]
    B --> E["(Name, Dom Type)"]
    B --> F["(String, Dom Type)"]
    B --> G["Dom Type"]
    B --> H["Telescope"]
    B --> I["KeepNames Telescope"]
    B --> J["([Name], Dom Type)"]
    B --> K["(List1 (NamedArg Name), Type)"]
    C --> L["foldl addContext"]
    D --> M["addCtx x a"]
    E --> N["addCtx (uncurry)"]
    F --> O["withFreshName + setNotInScope + addCtx"]
    H --> P["loop: underAbstraction' id"]
    I --> Q["loop: underAbstraction' KeepNames"]
    J --> R["bindsToTel' then addContext"]
```
Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:362-487]()

The `KeepNames` newtype wrapper tells `addContext` to keep names in scope (not mark as `NotInScope`), used when adding a user-provided, already-typed telescope [src/full/Agda/TypeChecking/Monad/Context.hs:369-370]().

---

## Checkpoint Mechanism

Every call to `updateContext` (and therefore every `addCtx`) creates a **checkpoint**: a named snapshot of the substitution from the context at that moment to the context at the current moment.

### Purpose

Checkpoints allow the type checker to answer questions like: "given that I am now in context `Γ`, what substitution `ρ` do I need so that terms from the module parameter context `Γ_m` are valid in `Γ`?"

This is critical for module parameters — when a definition inside a parameterized module is checked, the module's parameters appear in an outer context, and the checkpoint records the substitution that connects the two.

### Data stored in TCEnv

| Field | Type | Meaning |
|---|---|---|
| `envCurrentCheckpoint` | `CheckpointId` | ID of the most recently created checkpoint [src/full/Agda/TypeChecking/Monad/Base.hs:603]() |
| `envCheckpoints` | `Map CheckpointId Substitution` | Map from checkpoint to substitution to current context [src/full/Agda/TypeChecking/Monad/Base.hs:604]() |

### `checkpoint` function

[src/full/Agda/TypeChecking/Monad/Context.hs:102-159]()

`checkpoint sub k` allocates a fresh `CheckpointId`, updates `envCheckpoints` by composing `sub` with each existing substitution, sets `envCurrentCheckpoint` to the new ID, and runs `k`. After `k` completes, it unwinds module checkpoints back to the enclosing context [src/full/Agda/TypeChecking/Monad/Context.hs:156-159]().

Title for diagram: Checkpoint creation flow
```mermaid
sequenceDiagram
    participant Caller
    participant checkpoint
    participant TCEnv
    participant ModuleCheckpoints

    Caller->>checkpoint: "checkpoint sub k"
    checkpoint->>TCEnv: "read envCurrentCheckpoint (old)"
    checkpoint->>ModuleCheckpoints: "read stModuleCheckpoints (oldChkpts)"
    checkpoint->>checkpoint: "fresh CheckpointId (chkpt)"
    checkpoint->>TCEnv: "localTC: envCurrentCheckpoint = chkpt"
    checkpoint->>TCEnv: "localTC: envCheckpoints = insert chkpt IdS (fmap (applySubst sub) cps)"
    checkpoint->>Caller: "run k"
    checkpoint->>ModuleCheckpoints: "unwindModuleCheckpointsOnto old oldChkpts"
```
Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:100-220](), [src/full/Agda/TypeChecking/Monad/Base.hs:603-604]()

### Substitution retrieval

[src/full/Agda/TypeChecking/Monad/Context.hs:215-220]()

`checkpointSubstitution chkpt` returns the substitution `ρ` such that, if you are currently in context `Γ` and the checkpoint was created when the context was `Γ₀`, then `ρ : Γ → Γ₀` (i.e., it weakens terms from `Γ₀` to `Γ`).

---

## Module Checkpoints

Module checkpoints record which `CheckpointId` was active when each module name was introduced. This allows the type checker to retrieve the module parameter substitution.

### Data structure

The `ModuleCheckpoints` type forms a stack:
- `ModuleCheckpointsTop`
- `ModuleCheckpointsSection parent siblings chkpt`

Defined in [src/full/Agda/TypeChecking/Monad/Base.hs:622-628](). Each section groups a set of module names (`siblings :: Set ModuleName`) that were registered at the same `CheckpointId`.

### Key functions

| Function | Signature | Purpose |
|---|---|---|
| `setModuleCheckpoint` | `ModuleName -> CheckpointId -> m ()` | Register a module at the current checkpoint [src/full/Agda/TypeChecking/Monad/Context.hs:161]() |
| `setAllModuleCheckpoints` | `CheckpointId -> m ()` | Set the entire stack to a single checkpoint [src/full/Agda/TypeChecking/Monad/Context.hs:174]() |
| `unwindModuleCheckpointsOnto` | `CheckpointId -> ModuleCheckpoints -> m ()` | Unwind until a target checkpoint ID [src/full/Agda/TypeChecking/Monad/Context.hs:186]() |
| `withoutModuleCheckpoints` | `m a -> m a` | Run with no module checkpoints [src/full/Agda/TypeChecking/Monad/Context.hs:205]() |
| `getModuleCheckpoint` | `ModuleName -> ModuleCheckpoints -> Maybe CheckpointId` | Look up a module's checkpoint [src/full/Agda/TypeChecking/Monad/Context.hs:223]() |
| `getModuleParameterSub` | `ModuleName -> m (Maybe Substitution)` | Get the substitution `Γ ⊢ ρ : Γm` [src/full/Agda/TypeChecking/Monad/Context.hs:233]() |

[src/full/Agda/TypeChecking/Monad/Context.hs:161-237]()

`getModuleParameterSub` combines `getModuleCheckpoint` and `checkpointSubstitution`: [src/full/Agda/TypeChecking/Monad/Context.hs:233-236]()

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:161-237](), [src/full/Agda/TypeChecking/Monad/Base.hs:622-628]()

---

## Context Modification Primitives

These are lower-level operations with specific safety requirements:

| Function | Safe? | Description |
|---|---|---|
| `unsafeModifyContext f` | ⚠️ No | Raw `envContext` modification; does not update checkpoints [src/full/Agda/TypeChecking/Monad/Context.hs:52]() |
| `modifyContextInfo f` | ⚠️ No | Modify the `Dom` annotation of each entry only [src/full/Agda/TypeChecking/Monad/Context.hs:61]() |
| `inTopContext` | ✅ Yes | Reset to empty context, reset all checkpoints and let bindings [src/full/Agda/TypeChecking/Monad/Context.hs:67]() |
| `unsafeInTopContext` | ⚠️ No | Reset to empty context, leave checkpoints stale [src/full/Agda/TypeChecking/Monad/Context.hs:78]() |
| `unsafeEscapeContext n` | ⚠️ No | Drop last `n` entries; no checkpoint update [src/full/Agda/TypeChecking/Monad/Context.hs:86]() |
| `escapeContext err n` | ✅ Yes | Drop last `n` entries via `strengthenS err n` substitution [src/full/Agda/TypeChecking/Monad/Context.hs:93]() |

`inTopContext` is the preferred way to temporarily work in the empty context. It resets `envCurrentCheckpoint`, `envCheckpoints`, `scopeLocals`, `envLetBindings`, and module checkpoints: [src/full/Agda/TypeChecking/Monad/Context.hs:67-76]()

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:52-98]()

---

## underAbstraction — Entering Lambda Scopes

When the type checker needs to look inside an `Abs a` (an abstraction in the internal syntax), it must extend the context with the abstracted variable. The `underAbstraction` family handles this.

Title for diagram: underAbstraction call hierarchy
```mermaid
flowchart TD
    A["underAbstraction dom abs k"] --> B["underAbstraction' id dom abs k"]
    B --> C{"abs is NoAbs?"}
    C -->|"Yes"| D["k v (skip context extension)"]
    C -->|"No"| E["underAbstractionAbs' id dom abs k"]
    E --> F["addContext (realName (absName abs), dom)"]
    F --> G["k (absBody abs)"]

    H["underAbstraction_ abs k"] --> I["underAbstraction __DUMMY_DOM__ abs k"]
    J["underAbstractionAbs dom abs k"] --> K["underAbstractionAbs' id dom abs k"]
    L["underAbstraction' wrap dom abs k"] --> M["underAbstractionAbs' wrap dom abs k"]

    N["mapAbstraction dom f abs"] --> O["underAbstraction dom abs f"]
    O --> P["abs \$> result"]
```
Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:517-552]()

### Summary table

| Function | Handles `NoAbs`? | Type annotation needed? |
|---|---|---|
| `underAbstraction` | Skips context extension | Yes (`Dom Type`) [src/full/Agda/TypeChecking/Monad/Context.hs:517]() |
| `underAbstractionAbs` | Always extends context | Yes (`Dom Type`) [src/full/Agda/TypeChecking/Monad/Context.hs:535]() |
| `underAbstraction_` | Skips context extension | No (uses `__DUMMY_DOM__`) [src/full/Agda/TypeChecking/Monad/Context.hs:521]() |
| `underAbstraction'` | Skips context extension | Yes; accepts a name wrapper [src/full/Agda/TypeChecking/Monad/Context.hs:525]() |
| `underAbstractionAbs'` | Always extends context | Yes; accepts a name wrapper [src/full/Agda/TypeChecking/Monad/Context.hs:539]() |
| `mapAbstraction` | Skips context extension | Yes [src/full/Agda/TypeChecking/Monad/Context.hs:548]() |
| `mapAbstraction_` | Skips context extension | No [src/full/Agda/TypeChecking/Monad/Context.hs:551]() |

The `KeepNames` variant is used when the telescope has user-visible names that should remain in scope: [src/full/Agda/TypeChecking/Monad/Context.hs:475-487]()

### ReduceM variant

`underAbsReduceM` provides a lightweight version for use inside the `ReduceM` monad (which does not use the full `MonadAddContext` interface). It directly calls `extendReduceEnv` which manipulates the `ReduceEnv` record without going through `checkpoint`: [src/full/Agda/TypeChecking/Monad/Context.hs:489-514]()

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:489-552]()

---

## Let Bindings

Let bindings are stored in `envLetBindings :: Map Name (Open LetBinding)` in `TCEnv` [src/full/Agda/TypeChecking/Monad/Base.hs:605](). They are separate from the de Bruijn context stack and are accessed by name, not by index.

### Functions

| Function | Purpose |
|---|---|
| `addLetBinding'` | Core: add a let binding (handles `LetAxiom` flag and `Origin`) [src/full/Agda/TypeChecking/Monad/Context.hs:253-255]() |
| `addLetBinding` | Convenience: `IsAxiom = NoAxiom` [src/full/Agda/TypeChecking/Monad/Context.hs:554]() |
| `addLetAxiom` | Convenience: `IsAxiom = YesAxiom` (binding without a definition) [src/full/Agda/TypeChecking/Monad/Context.hs:557]() |
| `removeLetBinding x` | Remove a single let binding [src/full/Agda/TypeChecking/Monad/Context.hs:574]() |
| `removeLetBindingsFrom x` | Remove `x` and all later bindings [src/full/Agda/TypeChecking/Monad/Context.hs:577]() |
| `getLetBindings` | Retrieve all current let bindings as `[(Name, LetBinding)]` [src/full/Agda/TypeChecking/Monad/Context.hs:583]() |
| `defaultAddLetBinding'` | Implementation used by most monads (wraps value in `Open`) [src/full/Agda/TypeChecking/Monad/Context.hs:561]() |

[src/full/Agda/TypeChecking/Monad/Context.hs:554-589]()

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:554-589](), [src/full/Agda/TypeChecking/Monad/Base.hs:605]()

---

## Name Shadowing

The `TCM` instance of `addCtx` invokes `withShadowingNameTCM` for any non-anonymous name: [src/full/Agda/TypeChecking/Monad/Context.hs:343-345]()

`withShadowingNameTCM x f` listens for new names added during `f` with the same root as `x`, and records them in `stShadowingNames` [src/full/Agda/TypeChecking/Monad/Base.hs:180](). This is used for generating better error messages when a variable shadows another [src/full/Agda/TypeChecking/Monad/Context.hs:310-341]().

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:310-352](), [src/full/Agda/TypeChecking/Monad/Base.hs:180]()

---

## Context Query Functions

Title for diagram: Context query functions and their return types
```mermaid
flowchart LR
    ctx["getContext :: m Context"]
    ctx --> size["getContextSize :: m Nat"]
    ctx --> vars["getContextVars :: m [(Int, Dom Name)]"]
    ctx --> args["getContextArgs :: m Args"]
    ctx --> terms["getContextTerms :: m [Term]"]
    ctx --> tel["getContextTelescope :: m Telescope"]
    ctx --> names["getContextNames :: m [Name]"]
    ctx --> bv0["lookupBV n :: m ContextEntry"]
    bv0 --> dom["domOfBV n :: m (Dom Type)"]
    bv0 --> typ["typeOfBV n :: m Type"]
    bv0 --> name["nameOfBV n :: m Name"]
    ctx --> varinfo["getVarInfo x :: m (Term, Dom Type)"]
```
Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:592-727]()

### De Bruijn index lookup

`lookupBV n` retrieves the `ContextEntry` for de Bruijn index `n`. It raises the entry by `n + 1` so that the type is valid in the current context (not the context at the point of binding): [src/full/Agda/TypeChecking/Monad/Context.hs:662-679]()

### `getVarInfo`

`getVarInfo x` is the primary lookup for named variables. It searches the de Bruijn context first, then the let-binding map: [src/full/Agda/TypeChecking/Monad/Context.hs:709-727]()

It returns a pair `(Term, Dom Type)` where:
- For a lambda-bound variable at index `n`: returns `(var n, typeOfBV n)` [src/full/Agda/TypeChecking/Monad/Context.hs:717]()
- For a let-bound variable: returns `(v, t)` where `v` is the substituted term [src/full/Agda/TypeChecking/Monad/Context.hs:724]()

### Ordering note

`getContextVars` returns variables in **outermost-first** order (de Bruijn index `n-1` first). `getContextVars'` returns them in **innermost-first** (de Bruijn index 0 first, i.e., the order they are stored internally) [src/full/Agda/TypeChecking/Monad/Context.hs:603-617]().

---

## Substitutions and Free Variables

The context management system heavily relies on substitutions and free variable analysis.

### Substitutions

The `Subst` type class [src/full/Agda/TypeChecking/Substitute/Class.hs:65]() defines how to apply a `Substitution'` to various types. Key functions include:
- `applySubst :: Substitution' (SubstArg a) -> a -> a` [src/full/Agda/TypeChecking/Substitute/Class.hs:67]()
- `raise :: Nat -> a -> a` (weakening) [src/full/Agda/TypeChecking/Substitute/Class.hs:86]()
- `strengthen :: Impossible -> a -> a` (strengthening, removing the innermost variable) [src/full/Agda/TypeChecking/Substitute/Class.hs:96]()
- `singletonS :: Int -> a -> Substitution' a` (creates a substitution that replaces a specific de Bruijn index) [src/full/Agda/TypeChecking/Substitute/Class.hs:158]()

The `Substitution'` data type [src/full/Agda/Syntax/Internal.hs:1000-1007]() represents explicit substitutions, including `IdS` (identity), `Wk` (weakening), `Lift` (lifting under binders), and `consS` (`:#`) for extending a substitution.

Sources: [src/full/Agda/TypeChecking/Substitute/Class.hs:65-163](), [src/full/Agda/Syntax/Internal.hs:1000-1007]()

### Free Variables

The `Free` type class [src/full/Agda/TypeChecking/Free.hs:38]() and its instances are used to determine which variables are free in a term. This is crucial for operations like `isNoAbs` [src/full/Agda/TypeChecking/Substitute/Class.hs:108-112](), which checks if an abstracted variable is actually used.

The `freeVarMap` function [src/full/Agda/TypeChecking/Free.hs:145]() computes a `VarMap` containing occurrence information (flexible, rigid, strongly rigid, unguarded) for every free variable.

Sources: [src/full/Agda/TypeChecking/Free.hs:38](), [src/full/Agda/TypeChecking/Free.hs:145](), [src/full/Agda/TypeChecking/Substitute/Class.hs:108-112]()

---

## Relationship to Other Systems

Title for diagram: Context management in the type-checking pipeline
```mermaid
flowchart TD
    TC["Type Checker (TCM)"] -->|"addCtx / addContext"| MAC["MonadAddContext"]
    MAC -->|"updateContext sub f"| CP["checkpoint sub"]
    CP -->|"localTC"| ENV["TCEnv.envContext\nTCEnv.envCheckpoints\nTCEnv.envCurrentCheckpoint"]
    MAC -->|"addLetBinding'"| LB["TCEnv.envLetBindings"]

    ModCheck["Module system"] -->|"setModuleCheckpoint"| MCS["TCState.stModuleCheckpoints"]
    MCS -->|"getModuleParameterSub"| MPSUB["Substitution Gamma -> Gamma_m"]

    UA["underAbstraction dom abs k"] -->|"addContext"| MAC
    AddCtxTel["addContext (Telescope)"] -->|"loop via underAbstraction'"| UA

    Query["Context Query Functions"] -->|"asksTC envContext"| ENV
    Query --> BV["lookupBV n (de Bruijn)"]
    Query --> VI["getVarInfo x (by Name)"]
    VI --> LB
    VI --> BV
```
Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:1-733](), [src/full/Agda/TypeChecking/Monad/Base.hs:600-605]()

---

# Page: Internal Type Checking and Term Abstraction

# Internal Type Checking and Term Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/Abstract.hs](src/full/Agda/TypeChecking/Abstract.hs)
- [src/full/Agda/TypeChecking/CheckInternal.hs](src/full/Agda/TypeChecking/CheckInternal.hs)
- [src/full/Agda/TypeChecking/CheckInternal.hs-boot](src/full/Agda/TypeChecking/CheckInternal.hs-boot)
- [src/full/Agda/TypeChecking/Conversion.hs-boot](src/full/Agda/TypeChecking/Conversion.hs-boot)
- [src/full/Agda/TypeChecking/EtaExpand.hs](src/full/Agda/TypeChecking/EtaExpand.hs)
- [src/full/Agda/TypeChecking/Monad/Modality.hs](src/full/Agda/TypeChecking/Monad/Modality.hs)
- [src/full/Agda/TypeChecking/ReconstructParameters.hs](src/full/Agda/TypeChecking/ReconstructParameters.hs)
- [src/full/Agda/TypeChecking/Rules/Application.hs](src/full/Agda/TypeChecking/Rules/Application.hs)
- [src/full/Agda/TypeChecking/Rules/Application.hs-boot](src/full/Agda/TypeChecking/Rules/Application.hs-boot)
- [test/Succeed/Issue8853.agda](test/Succeed/Issue8853.agda)

</details>



This page documents the **internal bidirectional type checker** and the **term abstraction machinery** that operates on Agda's internal syntax. These components run *after* the initial translation from surface syntax to internal representation. They re-verify internal terms (for example, after rewriting or erasure passes) and implement the with-abstraction and inspect-idiom transformations.

For the outer type-checking pipeline that converts surface syntax to internal terms, see [Syntax Translation Pipeline](#2.2). For term reduction and normalization (WHNF, full normalization), see [Term Reduction and Normalization](#2.4). For context and telescope management used throughout, see [Context Management](#2.7).

Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:5-15]()`, `[src/full/Agda/TypeChecking/Abstract.hs:3-5]()`

---

## Internal Bidirectional Type Checker

The internal type checker lives in `[src/full/Agda/TypeChecking/CheckInternal.hs]()`. It performs checking on unreduced terms, with the exception that projection-like function applications must be reduced since they break bidirectionality `[src/full/Agda/TypeChecking/CheckInternal.hs:5-10]()`.

### Entry Points

The internal checker provides several high-level entry points for verifying types and terms.

| Function | Signature | Purpose | Source |
|---|---|---|---|
| `checkType` | `Type -> TCM ()` | Checks that a `Type` is well-formed | `[src/full/Agda/TypeChecking/CheckInternal.hs:46-47]()` |
| `infer` | `Term -> TCM Type` | Infers the type of a term | `[src/full/Agda/TypeChecking/CheckInternal.hs-boot:35-35]()` |
| `checkInternal` | `a -> Comparison -> TypeOf a -> TCM ()` | Type-class method to check a value against a type/sort | `[src/full/Agda/TypeChecking/CheckInternal.hs:92-93]()` |
| `inferInternal` | `a -> TCM ()` | Type-class method to infer and validate a value | `[src/full/Agda/TypeChecking/CheckInternal.hs:98-99]()` |

Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:46-47]()`, `[src/full/Agda/TypeChecking/CheckInternal.hs-boot:35-35]()`, `[src/full/Agda/TypeChecking/CheckInternal.hs:92-99]()`

---

### The `Action` Data Type

`[src/full/Agda/TypeChecking/CheckInternal.hs:51-62]()`

The `Action` structure allows customizing the traversal of the internal checker. It provides hooks to modify terms before or after checking, or to handle modalities and projections.

```haskell
data Action = Action
  { preAction      :: Type -> Term -> TCM Term
  , postAction     :: Type -> Term -> TCM Term
  , modalityAction :: Modality -> Modality -> Modality
  , elimViewAction :: Term -> TCM Term
  }
```

**Diagram: Action Hooks in `checkInternal'` Traversal**

```mermaid
flowchart TD
    Start["CheckInternal.checkInternal'"] --> ElimView["Action.elimViewAction"]
    ElimView --> Pre["Action.preAction"]
    Pre --> Dispatch["Term Constructor Dispatch"]
    Dispatch --> Post["Action.postAction"]
    Post --> End["Return Checked Term"]
```
Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:51-62]()`, `[src/full/Agda/TypeChecking/CheckInternal.hs:139-140]()`

Two predefined actions are common:
- **`defaultAction`**: Performs no modification; uses `elimView` to handle projection-like functions `[src/full/Agda/TypeChecking/CheckInternal.hs:65-71]()`.
- **`eraseUnusedAction`**: Uses `postAction` to call `eraseUnused`, which replaces nonvariant arguments with `dontCare` based on polarity `[src/full/Agda/TypeChecking/CheckInternal.hs:73-88]()`.

Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:51-88]()`

---

### The `CheckInternal` Type Class

The `CheckInternal` class defines the bidirectional logic. The primary method is `checkInternal'`, which takes an `Action` and returns the potentially modified term `[src/full/Agda/TypeChecking/CheckInternal.hs:89-90]()`.

| Instance | Logic Description | Sources |
|---|---|---|
| `Type` | Checks the internal term `t` against the sort `s`, then ensures the inferred sort of `t` fits in `s` | `[src/full/Agda/TypeChecking/CheckInternal.hs:102-116]()` |
| `Term` | Dispatches on the term constructor (`Var`, `Def`, `MetaV`, `Con`, etc.). It performs modality checks for variables | `[src/full/Agda/TypeChecking/CheckInternal.hs:118-182]()` |
| `Elims` | Handled via `checkSpine` | `[src/full/Agda/TypeChecking/CheckInternal.hs-boot:32-32]()` |

**Diagram: Code Entity Dispatch in `CheckInternal` for `Term`**

```mermaid
flowchart LR
    subgraph NeutralSpace
        VarNode["Term.Var i es"] --> DomCheck["domOfBV & checkSpine"]
        DomCheck -- "Modality Checks" --> ModalityChecks["usableCohesion, usablePolarity"]
        ModalityChecks --> VarSpine["checkSpine action (unDom d) (Var i) es cmp t"]
        DefNode["Term.Def f es"] --> ConstInfo["getConstInfo & checkSpine"]
        ConstInfo --> DefSpine["checkSpine action a (Def f) es cmp t"]
        MetaNode["Term.MetaV x es"] --> MetaType["metaType & checkSpine"]
        MetaType --> MetaSpine["checkSpine action a (MetaV x) es cmp t"]
    end
    subgraph IntroSpace
        ConNode["Term.Con c ci vs"] --> FullyApply["fullyApplyCon c vs t"]
        FullyApply --> ConSpine["checkSpine action a (Con c ci) vs' cmp t"]
        LamNode["Term.Lam ai vb"] --> CheckInternalBody["checkInternal' action (absBody vb) cmp (absBody tel)"]
        LitNode["Term.Lit l"] --> CompareLit["compareType (El s (Lit l)) t"]
    end
```
Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:118-182]()`

---

## Term Abstraction Machinery

Abstraction is the process of replacing a specific subterm with a de Bruijn variable (usually `Var 0`) and wrapping the result in a binder. This is essential for `with`-clauses, `rewrite`, and `inspect`.

### Structural Abstraction: `absTerm`

The `AbsTerm` class performs structural replacement `[src/full/Agda/TypeChecking/Abstract.hs:219-220]()`. `absTerm j u v` replaces occurrences of `u` in `v` with `Var j`.

**Key Properties:**
- It is a purely structural operation.
- It handles de Bruijn index shifting when descending into binders (`Abs`) `[src/full/Agda/TypeChecking/Abstract.hs:291-293]()`.

Sources: `[src/full/Agda/TypeChecking/Abstract.hs:219-293]()`

### Type-Guided Abstraction: `abstractTerm`

When abstracting terms that involve constructors, syntactic matching is insufficient. `abstractTerm` uses a type-guided approach `[src/full/Agda/TypeChecking/Abstract.hs:168-174]()`:

1. It creates a temporary "hole" (a fresh postulate) of the desired type.
2. It uses the internal checker (`checkInternal'`) with a custom `Action` to traverse the term.
3. The `preAction` replaces instances of the target term with the "hole".
4. Finally, it uses `absTerm` to replace the "hole" with the actual bound variable.

Sources: `[src/full/Agda/TypeChecking/Abstract.hs:168-215]()`

---

### Idioms: `piAbstract`

`piAbstract` is the main dispatcher for creating abstracted Pi-types for different Agda features `[src/full/Agda/TypeChecking/Abstract.hs:78-78]()`.

| Feature | `EqualityView` | Transformation | Sources |
|---|---|---|---|
| **With-abstraction** | `OtherType` | Standard abstraction: `(w : a) -> b[w/v]` | `[src/full/Agda/TypeChecking/Abstract.hs:79-79]()` |
| **Inspect Idiom** | `IdiomType` | Abstracts over the term and a proof of equality: `(w : a) (eq : v ≡ w) -> b` | `[src/full/Agda/TypeChecking/Abstract.hs:80-114]()` |
| **Rewrite** | `EqualityViewType` | Abstracts over the LHS and the equality proof | `[src/full/Agda/TypeChecking/Abstract.hs:115-128]()` |

**Diagram: Abstraction Data Flow in `piAbstract` and `abstractType`**

```mermaid
flowchart TD
    Input["Term v, Type b"] --> PiAbs["Abstract.piAbstract"]
    PiAbs --> EqualityViewMatch{"EqualityView Match"}
    EqualityViewMatch -- "OtherType (standard)" --> Pat["piAbstractTerm info v a b"]
    EqualityViewMatch -- "IdiomType (inspect)" --> InspectPath["Abstract.piAbstract (IdiomType a)"]
    EqualityViewMatch -- "EqualityViewType (rewrite)" --> RewritePath["Abstract.piAbstract (EqualityViewType eqt)"]

    Pat --> AbsType1["abstractType empty a v b"]
    InspectPath --> AbsType2["abstractType empty a v b"]
    InspectPath --> AbsType3["abstractType empty eq (refl (defaultArg (var 0))) b"]
    RewritePath --> AbsType4["abstractType empty prfTy prf b"]
    RewritePath --> AbsType5["abstractType r (raise 1 vTy) (unArg $ raise 1 v) b"]

    AbsType1 --> AbsTerm1["abstractTerm a u b v"]
    AbsType2 --> AbsTerm2["abstractTerm a u b v"]
    AbsType3 --> AbsTerm3["abstractTerm a u b v"]
    AbsType4 --> AbsTerm4["abstractTerm a u b v"]
    AbsType5 --> AbsTerm5["abstractTerm a u b v"]

    AbsTerm1 --> CheckInt1["CheckInternal.checkInternal'"]
    AbsTerm2 --> CheckInt2["CheckInternal.checkInternal'"]
    AbsTerm3 --> CheckInt3["CheckInternal.checkInternal'"]
    AbsTerm4 --> CheckInt4["CheckInternal.checkInternal'"]
    AbsTerm5 --> CheckInt5["CheckInternal.checkInternal'"]

    CheckInt1 --> Subst1["absTerm Substitution"]
    CheckInt2 --> Subst2["absTerm Substitution"]
    CheckInt3 --> Subst3["absTerm Substitution"]
    CheckInt4 --> Subst4["absTerm Substitution"]
    CheckInt5 --> Subst5["absTerm Substitution"]
```
Sources: `[src/full/Agda/TypeChecking/Abstract.hs:39-130]()`

---

## Related Utilities

### Polarity and Variance
The `Action` used in internal checking often relies on polarity information to decide which arguments are "unused" and can be erased `[src/full/Agda/TypeChecking/CheckInternal.hs:79-80]()`. Polarity is computed via `computePolarity`, which translates positivity occurrences into variance `[src/full/Agda/TypeChecking/Polarity.hs:127-141]()`.

Sources: `[src/full/Agda/TypeChecking/CheckInternal.hs:79-80]()`

### Parameter Reconstruction
During `with`-abstraction, Agda sometimes needs to reconstruct parameters that were dropped from constructors to maintain well-typedness `[src/full/Agda/TypeChecking/ReconstructParameters.hs:3-6]()`. This is implemented using `checkInternal'` with a `reconstructAction` `[src/full/Agda/TypeChecking/ReconstructParameters.hs:57-62]()`.

The `reconstructAction` wraps the `postAction` of another `Action` to call `reconstruct` `[src/full/Agda/TypeChecking/ReconstructParameters.hs:71-72]()`. The `reconstruct` function then inspects the term:
- For `Con` applications, it uses `extractParameters` to find and re-insert the parameters `[src/full/Agda/TypeChecking/ReconstructParameters.hs:80-90]()`.
- For `Def` applications (including projection-like functions), it also uses `extractParameters` `[src/full/Agda/TypeChecking/ReconstructParameters.hs:91-103]()`.
- For `Var` and `MetaV`, it loops through the eliminations `[src/full/Agda/TypeChecking/ReconstructParameters.hs:104-109]()`.
- It also handles path applications (`IApply`) by dropping parameters from the path argument `[src/full/Agda/TypeChecking/ReconstructParameters.hs:137-144]()`. This was added to fix an internal error related to issue #8853 `[test/Succeed/Issue8853.agda:1-2]()`.

**Diagram: Parameter Reconstruction Process**

```mermaid
graph TD
    A[Term v, Type a] --> B{reconstructParameters' act a v}
    B --> C[checkInternal' (reconstructAction' act) v CmpLeq a]
    C --> D{Action.postAction}
    D --> E[reconstruct ty tm]
    E -- "Case: Con h ci vs" --> F[getConHead h]
    F --> G[telView ty]
    G --> H[extractParameters (conName h) dataTy]
    H --> I[Return Con with re-inserted parameters]
    E -- "Case: Def f es" --> J[projView v]
    J -- "ProjectionView" --> K[extractParameters f recTy]
    K --> L[loop ty (Def f . (map Apply pars ++) . (Apply a:)) es]
    J -- "LoneProjectionLike" --> M[extractParameters f (unDom recTy)]
    M --> N[Return Def with re-inserted parameters]
    J -- "NoProjection" --> O[loop ty (Def f) es]
    E -- "Case: Var i es" --> P[typeOfBV i]
    P --> Q[loop ty (Var i) es]
    E -- "Case: MetaV m es" --> R[getMetaType m]
    R --> S[loop ty (MetaV m) es]
    E -- "Case: IApply _ _ r : es" --> T[pathViewAsPi ty]
    T --> U[dropParameters r]
    U --> V[loop (absApp b r') (f . (e :)) es]
```
Sources: `[src/full/Agda/TypeChecking/ReconstructParameters.hs:3-6]()`, `[src/full/Agda/TypeChecking/ReconstructParameters.hs:57-62]()`, `[src/full/Agda/TypeChecking/ReconstructParameters.hs:71-110]()`, `[src/full/Agda/TypeChecking/ReconstructParameters.hs:137-144]()`, `[test/Succeed/Issue8853.agda:1-2]()`

---

# Page: Variable Generalization

# Variable Generalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/Generalize.hs](src/full/Agda/TypeChecking/Generalize.hs)
- [src/full/Agda/Utils/Permutation.hs](src/full/Agda/Utils/Permutation.hs)

</details>



## Purpose and Scope

This page documents Agda's **generalization of declared variables** feature, implemented in `src/full/Agda/TypeChecking/Generalize.hs` `[src/full/Agda/TypeChecking/Generalize.hs:1-112]()`. It covers how types and telescopes are abstracted over `variable`-declared names, the internal record type trick used to make this well-typed, the `unpackSub` substitution, and the meta-variable pruning pass.

This page covers the *type-checking* part of generalization. For how variables are brought into scope from `variable` blocks, see the scope system (page 2.3). For the type-checking monad and meta-variable infrastructure, see pages 2.1 and 2.4.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:1-112]()`

---

## Overview

When a user writes:

```agda
variable
  A  : Set
  n  : Nat
  xs : Vec A n

foo : SomeType xs
```

Agda must produce the type `{A : Set} {n : Nat} {xs : Vec A n} → SomeType xs` for `foo`. The core challenge is that the type-checking action for `SomeType xs` runs *before* the generalized telescope `{A : Set} {n : Nat} {xs : Vec A n}` is known. The whole machinery is designed to bridge this gap without breaking type-correctness `[src/full/Agda/TypeChecking/Generalize.hs:22-30]()`.

The module exports three public functions:

| Function | Purpose |
|---|---|
| `generalizeType` | Generalize a single `Type` over a set of `QName`s `[src/full/Agda/TypeChecking/Generalize.hs:114-117]()` |
| `generalizeType'` | Like `generalizeType` but also returns user-defined extra data `[src/full/Agda/TypeChecking/Generalize.hs:114-117]()` |
| `generalizeTelescope` | Generalize a `Telescope` and run a continuation inside the resulting context `[src/full/Agda/TypeChecking/Generalize.hs:171-184]()` |

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:1-112]()`, `[src/full/Agda/TypeChecking/Generalize.hs:114-184]()`

---

## High-Level Algorithm

The generalization algorithm proceeds in eight steps. Each step is described below and mapped to its implementation function in `Agda.TypeChecking.Generalize`.

Diagram: Algorithm overview for "Agda.TypeChecking.Generalize"
```mermaid
flowchart TD
  A["withGenRecVar\n(add genTel : _GenTel to context)"]
  B["createGenValues\n(create frozen metas for named vars)"]
  C["locallyTC eGeneralizedVars\n(run user type-check action)"]
  D["computeGeneralization\n(dependency-sort metas into telescope)"]
  E["createGenRecordType\n(emit GeneralizeTel record definition)"]
  F["solve metas via field projections\nassignTerm' m ... (Var 0 [Proj ...])"]
  G["fillInGenRecordDetails\n(back-fill record telescope and field types)"]
  H["unpackSub\n(build substitution: genTel := mkGeneralizeTel vars)"]
  I["abstract genTel\n(abstract result over generalized telescope)"]

  A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:38-112]()`

---

## Step 1 — Placeholder Variable (`withGenRecVar`)

`withGenRecVar` extends the current context with a single fresh variable `genTel : _GenTel`, where `_GenTel` is itself a metavariable of sort `Set₀`. This is the placeholder that will later be solved to the generated record type `[src/full/Agda/TypeChecking/Generalize.hs:40-44]`.

```
Context before: Γ
Context after:  Γ, (genTel : _GenTel)
```

The function creates `genRecMeta` via `newTypeMeta (mkType 0)` and passes it to its continuation `[src/full/Agda/TypeChecking/Generalize.hs:173-174]()`. Using `Set₀` is a deliberate simplification — the record might not fit in `Set₀`, but it is only used locally so sort-correctness is not critical `[src/full/Agda/TypeChecking/Generalize.hs:38-44]()`.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:38-44]()`, `[src/full/Agda/TypeChecking/Generalize.hs:171-174]()`

---

## Step 2 — Create Metas for Named Variables (`createGenValues` / `createGenValue`)

`createGenValues` iterates over the set of in-scope generalizable `QName`s and calls `createGenValue` for each (`Agda.TypeChecking.Generalize.createGenValue`). `createGenValue` does the following:

1. Looks up the `GeneralizableVar` definition for the name.
2. Creates auxiliary metas for any generalizable *arguments* of the variable.
3. Creates the main named meta via `newNamedValueMeta`.
4. **Freezes** the meta (`mvFrozen = Frozen`) to prevent it from being solved by ordinary unification.
5. Sets the meta's `Modality` to match the declared variable's `defArgInfo`.
6. Returns a `GeneralizedValue` record:

```
GeneralizedValue
  { genvalCheckpoint : CheckpointId
  , genvalTerm       : Term       -- the frozen MetaV
  , genvalType       : Type
  }
```

The `Map QName GeneralizedValue` produced here is stored in `eGeneralizedVars` in the `TCEnv` during the type-check action, so that when `inferDef` sees a reference to one of these names it substitutes the corresponding frozen meta `[src/full/Agda/TypeChecking/Generalize.hs:56-59]`.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:56-59]()`

---

## Step 3 — Run the Type-Check Action (`createMetasAndTypeCheck`)

`createMetasAndTypeCheck` wraps the user-supplied `TCM` action in `metasCreatedBy`, which records all new metas born during the action. It also installs the `genvals` map via `locallyTC eGeneralizedVars` `[src/full/Agda/TypeChecking/Generalize.hs:178-183]()`.

```
(result, namedMetas, allmetas) ← createMetasAndTypeCheck s action
```

- `namedMetas :: Map MetaId QName` — metas that correspond 1-to-1 with named generalizable variables.
- `allmetas :: LocalMetaStores` — all metas created (open and solved) during the action; used in `computeGeneralization`.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:178-183]()`

---

## Step 4 — Compute the Generalized Telescope (`computeGeneralization`)

This phase is handled in `computeGeneralization` (`Agda.TypeChecking.Generalize.computeGeneralization`). Its responsibilities:

### 4a — Filter Metas
Only metas that are fresh (created at or after the current checkpoint) and either in `namedMetas` or unconstrained and marked `Generalizable` are candidates for generalization. Sort metas are excluded with a warning (`CantGeneralizeOverSorts`).

### 4b — Inherit Metas from Solved Named Metas
If a named meta was solved by the type checker (e.g., `A` in `Vec A n` where `A` was determined by unification), any unsolved metas in its solution are "inherited" as additional things to generalize.

### 4c — Dependency Sort
`dependencySortMetas` topologically sorts the generalizable metas so that if meta `α` appears in the type of meta `β`, then `α` comes first. If a cycle is detected, the error `GeneralizeCyclicDependency` is raised.

### 4d — Create Record Type
`createGenRecordType` is called to emit the `GeneralizeTel` record (see §5 below).

### 4e — Solve Metas with Field Projections
Each sorted meta `m_i` is solved with the projection `genTel.field_i`:
```
assignTerm' m_i cxtArgs (Var 0 [Proj ProjSystem field_i])
```

### 4f — Prune Unsolved Metas
`pruneUnsolvedMetas` runs over all metas to make sure any unsolved metas that depend on `genTel` are moved to contexts that respect the new variable ordering.

### 4g — Fill In Record Details
`fillInGenRecordDetails` back-fills the record's telescope and field types now that the generalized telescope is known.

### 4h — Build `unpackSub`
`unpackSub` constructs the substitution and returns it alongside the telescope and name list.

Diagram: Data-flow for computeGeneralization in "Agda.TypeChecking.Generalize"
```mermaid
flowchart LR
  subgraph Inputs["Code Inputs"]
    GM["genRecMeta : Type"]
    NM["namedMetas : Map MetaId QName"]
    AM["allmetas : LocalMetaStores"]
  end

  subgraph Processing["Agda.TypeChecking.Generalize Functions"]
    Filter["filter by checkpoint\n& generalizability"]
    Sort["dependencySortMetas"]
    RecType["createGenRecordType\n→ (genRecName, genRecCon, genRecFields)"]
    Solve["assignTerm' per meta\n(Var 0 [Proj ProjSystem fld])"]
    Prune["pruneUnsolvedMetas"]
    Fill["fillInGenRecordDetails"]
    Sub["unpackSub genRecCon infos n"]
  end

  subgraph Outputs["Generated Code Structures"]
    Tel["genTel : Telescope"]
    Names["telNames : [Maybe name]"]
    Subst["sub : Substitution"]
  end

  GM --> Filter
  NM --> Filter
  AM --> Filter
  Filter --> Sort --> RecType --> Solve --> Prune --> Fill --> Sub
  Sub --> Tel
  Sub --> Names
  Sub --> Subst
```

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:38-112]()`

---

## Step 5 — The Internal Record Type (`createGenRecordType`)

A fresh record type named `GeneralizeTel` (the string constant `generalizeRecordName`) is synthesized and inserted into the global signature. At creation time only a skeleton is emitted; field types are filled in later by `fillInGenRecordDetails`.

The skeleton created by `createGenRecordType`:

| Component | How created |
|---|---|
| Record name `genRecName` | `freshQName generalizeRecordName` |
| Constructor `genRecCon` | `freshQName generalizeConstructorName`, `conDataRecord = IsRecord CopatternMatching` |
| Field projections | One per sorted meta; name = `generalizedFieldName ++ metaNameSuggestion` |
| Record body | `recTel = dummyTel n` (placeholder), `recEtaEquality' = Inferred YesEta` |
| Constructor type | `__DUMMY_TYPE__` (placeholder) |

After creation the `genRecMeta` (the `_GenTel` placeholder from step 1) is solved: it is set equal to `Def genRecName (contextArgs)`.

`fillInGenRecordDetails` computes the pi type for each field projection, sets the constructor type, updates `recTel` on the record definition, and adds pattern-matching clauses to each field projection.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:922-1038]()`

---

## Step 6 — The Unpacking Substitution (`unpackSub`)

`unpackSub` (`Agda.TypeChecking.Generalize.unpackSub`) builds the substitution that replaces the single `genTel` variable with a record constructor application packing up the generalized variables `[src/full/Agda/TypeChecking/Generalize.hs:92-97]`.

**Signature:**
```
unpackSub :: ConHead -> [ArgInfo] -> Int -> Substitution
```

- `con` — the constructor `mkGeneralizeTel`
- `infos` — `ArgInfo` for each field (hidden/instance/etc.)
- `i` — how many fields are in scope at this point (for partial telescopes)

**Construction:**

```
recVal = con f_{i-1} f_{i-2} … f_0  __DUMMY_TERM__ … __DUMMY_TERM__
         ──── i variables ────────── ─ (ar - i) dummies ─────────────

recSub = recVal :# Wk i IdS
```

The `Wk i IdS` lifts past the `i` generalized variables, and `recVal` substitutes the `genTel` variable (now at index `i`) with a constructor term packing those variables. Dummy terms are safe because the dependency analysis guarantees they will never be projected.

Diagram: Substitution mapping for unpackSub in "Agda.TypeChecking.Generalize"
```mermaid
flowchart LR
  subgraph SourceContext["Source Context"]
    GCtx["Γ (r : GeneralizeTel)"]
  end
  subgraph TargetContext["Target Context"]
    VCtx["Γ {A : Set} {n : Nat} {xs : Vec A n}"]
  end
  sub["unpackSub\nrecVal :# Wk i IdS"]
  GCtx -- "sub" --> VCtx
  note["recVal = mkGeneralizeTel A n xs\n(with __DUMMY_TERM__ for absent fields)"]
```

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:806-817]()`

---

## Step 7 — Building the Generalize Telescope (`buildGeneralizeTel`)

`buildGeneralizeTel` takes a list of `(Arg MetaNameSuggestion, Type)` pairs (the types are still expressed in a context containing `genTel`) and produces a `Telescope` where each successive entry has `unpackSub` applied to its type.

```
buildGeneralizeTel con [(name₀, A₀), (name₁, A₁), …]
  =  (x₀ : A₀[r := con _ … _])
     (x₁ : A₁[r := con x₀ _ … _])
     …
```

This uses `unpackSub con infos i` for the `i`-th type, substituting the first `i` field variables and leaving the rest as dummy terms.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:829-837]()`

---

## Step 8 — Finalizing the Result

### `generalizeType` / `generalizeType'`

After `computeGeneralization` returns `(genTel, telNames, sub)`:

```
t' = abstract genTel (applySubst sub (instantiateFull t))
```

The substitution `sub` replaces the `genTel` variable in `t` with the constructor term, and `abstract genTel` wraps the result in the generalized pi telescope.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:229-252]()`

### `generalizeTelescope`

`generalizeTelescope` also handles:
- **Let-bindings** created during the telescope: these are lifted by `liftS (size tel) sub` to remain valid in the new context `[src/full/Agda/TypeChecking/Generalize.hs:210-211]()`.
- **Context update**: `updateContext sub (cxPrepend genTelCxt . cxDrop 1)` replaces the single `genTel` variable with the full generalized context `[src/full/Agda/TypeChecking/Generalize.hs:214-215]()`.
- Calls the user continuation `ret telNames (abstract genTel tel')` inside the new context `[src/full/Agda/TypeChecking/Generalize.hs:224-225]()`.

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:171-225]()`

---

## Meta-Variable Pruning (`pruneUnsolvedMetas`)

After generalization, metas that were not generalized but depend on `genTel` must be **pruned** — that is, moved to an equivalent meta in a context where `genTel` has been replaced by the unpacked variables `[src/full/Agda/TypeChecking/Generalize.hs:497-505]()`.

The prune pass works in dependency order. For each non-generalized open meta `x`:

1. **`findGenRec`** — check whether `genTel` appears in `x`'s context (by looking for a `Def genRecName` in the context).
2. **`prePrune`** — if `x` lives in a context extended past `genTel`, first create a fresh meta in the shorter context and solve `x` in terms of it.
3. **`pruneMeta`** — replace `x` with a fresh meta `y` in the unpacked context, solving `x := y[ρ⁻¹]` where `ρ = liftS |Δ| (unpackSub ...)` `[src/full/Agda/TypeChecking/Generalize.hs:652-702]()`.
4. **`setInteractionPoint`** — if `x` was a hole, redirect it to `y`.

**Error handling:** If pruning fails because a cycle was hidden by constraints, `niceError` emits `GeneralizationFailed` with a detailed diagnostic showing the conflicting variables.

Diagram: Pruning passes in "Agda.TypeChecking.Generalize"
```mermaid
flowchart TD
  subgraph PruneProcess["Pruning Passes in Agda.TypeChecking.Generalize"]
    FGR["findGenRec\n(locate genTel in meta context)"]
    PP["prePrune\n(strengthen meta context if needed)"]
    PM["pruneMeta\n(create fresh meta in unpacked context)"]
    SIP["setInteractionPoint\n(redirect holes)"]
    DP["doPrune\n(assign DirEq or equalTerm)"]
  end

  FGR -->|"genTel found at index i"| PP --> PM --> DP --> SIP
  FGR -->|"not found"| Skip["skip"]
```

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:497-798]()`

---

## Key Data Structures

| Symbol | Type | Description |
|---|---|---|
| `genRecMeta` | `Type` | Meta representing `_GenTel`; solved to `Def genRecName args` `[src/full/Agda/TypeChecking/Generalize.hs:38-44]()` |
| `namedMetas` | `Map MetaId QName` | Metas created by `createGenValues` for named `variable`s `[src/full/Agda/TypeChecking/Generalize.hs:178-183]()` |
| `allmetas` | `LocalMetaStores` | All metas born during the type-check action (open + solved) `[src/full/Agda/TypeChecking/Generalize.hs:178-183]()` |
| `GeneralizedValue` | record | `genvalCheckpoint`, `genvalTerm`, `genvalType`; stored in `eGeneralizedVars` |
| `genRecName` | `QName` | Name of the synthesized `GeneralizeTel` record type |
| `genRecCon` | `ConHead` | Constructor of `GeneralizeTel`; used to build `recVal` in `unpackSub` |
| `genRecFields` | `[QName]` | One projection per generalized variable |
| `sub` | `Substitution` | The `unpackSub` result: maps `(genTel : GeneralizeTel)` context to unpacked context `[src/full/Agda/TypeChecking/Generalize.hs:479-480]()` |
| `genTel` | `Telescope` | The final generalized telescope `{A : Set} {n : Nat} {xs : Vec A n}` `[src/full/Agda/TypeChecking/Generalize.hs:479-480]()` |

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:38-44]`, `[src/full/Agda/TypeChecking/Generalize.hs:178-183]`, `[src/full/Agda/TypeChecking/Generalize.hs:479-480]()`

---

## Module-Level Call Graph

Diagram: Call graph for "Agda.TypeChecking.Generalize"
```mermaid
flowchart LR
  GT["generalizeType\ngeneralizeType'"]
  GTel["generalizeTelescope"]
  CMATC["createMetasAndTypeCheck"]
  WGR["withGenRecVar"]
  CGV["createGenValues"]
  CGV1["createGenValue"]
  CG["computeGeneralization"]
  CGRT["createGenRecordType"]
  FIGRD["fillInGenRecordDetails"]
  US["unpackSub"]
  BGT["buildGeneralizeTel"]
  PUM["pruneUnsolvedMetas"]

  GT --> WGR
  GT --> CMATC
  GT --> CG
  GTel --> WGR
  GTel --> CMATC
  GTel --> CG
  CMATC --> CGV --> CGV1
  CG --> CGRT
  CG --> FIGRD
  CG --> US
  CG --> BGT
  CG --> PUM
  PUM --> US
  BGT --> US
```

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:171-493]()`

---

## Interaction with Other Systems

| System | Interaction |
|---|---|
| `eGeneralizedVars` (`TCEnv`) | Stores the `Map QName GeneralizedValue`; read by `inferDef` to substitute named metas `[src/full/Agda/TypeChecking/Generalize.hs:56-59]()` |
| `eGeneralizeMetas` (`TCEnv`) | Set to `YesGeneralizeVar` during `createGenValues` to mark new metas as generalizable |
| `metasCreatedBy` | Wraps the action to collect `LocalMetaStores` `[src/full/Agda/TypeChecking/Generalize.hs:178-183]()` |
| `dependencySortMetas` | Topological sort of metas by type dependency |
| `postponeInstanceConstraints` | `computeGeneralization` runs inside this to prevent instance resolution from consuming generalizable metas prematurely |
| `assignTerm'` | Used to solve each named meta with its field projection `[src/full/Agda/TypeChecking/Generalize.hs:414-420]()` |
| `pruneUnsolvedMetas` | Ensures metas not generalized don't illegally depend on `genTel` `[src/full/Agda/TypeChecking/Generalize.hs:497-505]()` |
| Checkpoint system | Used to filter metas that predate the current generalization scope `[src/full/Agda/TypeChecking/Generalize.hs:304-305]()` |

Sources: `[src/full/Agda/TypeChecking/Generalize.hs:56-59]`, `[src/full/Agda/TypeChecking/Generalize.hs:178-183]`, `[src/full/Agda/TypeChecking/Generalize.hs:304-305]`, `[src/full/Agda/TypeChecking/Generalize.hs:414-420]`, `[src/full/Agda/TypeChecking/Generalize.hs:497-505]()`

---

# Page: Cubical Type Theory

# Cubical Type Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/language/cubical.lagda.rst](doc/user-manual/language/cubical.lagda.rst)
- [doc/user-manual/language/flat.lagda.rst](doc/user-manual/language/flat.lagda.rst)
- [doc/user-manual/language/runtime-irrelevance.lagda.rst](doc/user-manual/language/runtime-irrelevance.lagda.rst)
- [src/data/lib/prim/Agda/Builtin/Cubical/Glue.agda](src/data/lib/prim/Agda/Builtin/Cubical/Glue.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/HCompU.agda](src/data/lib/prim/Agda/Builtin/Cubical/HCompU.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/Path.agda](src/data/lib/prim/Agda/Builtin/Cubical/Path.agda)
- [src/data/lib/prim/Agda/Builtin/Cubical/Sub.agda](src/data/lib/prim/Agda/Builtin/Cubical/Sub.agda)
- [src/data/lib/prim/Agda/Primitive/Cubical.agda](src/data/lib/prim/Agda/Primitive/Cubical.agda)
- [src/full/Agda/TypeChecking/Coverage/Cubical.hs](src/full/Agda/TypeChecking/Coverage/Cubical.hs)
- [src/full/Agda/TypeChecking/Coverage/SplitClause.hs](src/full/Agda/TypeChecking/Coverage/SplitClause.hs)
- [src/full/Agda/TypeChecking/Coverage/SplitPattern.hs](src/full/Agda/TypeChecking/Coverage/SplitPattern.hs)
- [src/full/Agda/TypeChecking/IApplyConfluence.hs](src/full/Agda/TypeChecking/IApplyConfluence.hs)
- [src/full/Agda/TypeChecking/Level.hs](src/full/Agda/TypeChecking/Level.hs)
- [src/full/Agda/TypeChecking/Level.hs-boot](src/full/Agda/TypeChecking/Level.hs-boot)
- [src/full/Agda/TypeChecking/Names.hs](src/full/Agda/TypeChecking/Names.hs)
- [src/full/Agda/TypeChecking/Primitive/Base.hs](src/full/Agda/TypeChecking/Primitive/Base.hs)
- [src/full/Agda/TypeChecking/Primitive/Cubical.hs](src/full/Agda/TypeChecking/Primitive/Cubical.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs](src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs)
- [src/full/Agda/TypeChecking/Rules/LHS/Unify/Types.hs](src/full/Agda/TypeChecking/Rules/LHS/Unify/Types.hs)
- [test/Common/Path.agda](test/Common/Path.agda)
- [test/Succeed/CubicalPrims.agda](test/Succeed/CubicalPrims.agda)
- [test/Succeed/Issue2845.agda](test/Succeed/Issue2845.agda)
- [test/Succeed/Issue3399.agda](test/Succeed/Issue3399.agda)
- [test/Succeed/Issue3415.agda](test/Succeed/Issue3415.agda)
- [test/Succeed/Issue4638.agda](test/Succeed/Issue4638.agda)
- [test/Succeed/Issue7139.agda](test/Succeed/Issue7139.agda)
- [test/Succeed/Issue8425.agda](test/Succeed/Issue8425.agda)
- [test/Succeed/Issue8519.agda](test/Succeed/Issue8519.agda)

</details>



## Purpose and Scope

This page documents Agda's implementation of Cubical Type Theory primitives, covering how `primTransp`, `primHComp`, and related operations are defined, dispatched, and computed. It also covers the `NamesT` monad used for context-aware term construction, the type combinators from `Agda.TypeChecking.Primitive.Base`, and the coverage checking extensions for cubical indexed types.

This page focuses on the *implementation* of cubical primitives within the type checker. For user-facing language features (path types, glue types, higher inductive types), consult the user manual at `doc/user-manual/language/cubical.lagda.rst` [doc/user-manual/language/cubical.lagda.rst:51-93](). For pattern matching and coverage checking in general, see page [2.5]().

---

## Module Architecture

The cubical implementation is split across several modules that are re-exported through a top-level module `Agda.TypeChecking.Primitive.Cubical` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:3-8]().

**Cubical Primitive Module Structure**

```mermaid
graph TD
    Main["Agda.TypeChecking.Primitive.Cubical"] --> Base["Agda.TypeChecking.Primitive.Cubical.Base"]
    Main --> Glue["Agda.TypeChecking.Primitive.Cubical.Glue\n(doGlueKanOp)"]
    Main --> HCompU["Agda.TypeChecking.Primitive.Cubical.HCompU\n(doHCompUKanOp)"]
    Main --> NamesT["Agda.TypeChecking.Names\n(NamesT monad)"]
    Main --> PrimBase["Agda.TypeChecking.Primitive.Base\n(type combinators)"]
    CovCubical["Agda.TypeChecking.Coverage.Cubical"] --> Main
    CovCubical --> TelPath["Agda.TypeChecking.Telescope.Path\n(trFillTel)"]
    CovCubical --> NamesT
```

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:3-56]()

---

## Cubical Mode Guard

Every primitive implementation begins with a call to `requireCubical` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:60]() to ensure the primitive is only available when the appropriate mode is active (e.g. `CWithoutGlue` or full cubical).

```haskell
primTrans' :: TCM PrimitiveImpl
primTrans' = do
  requireCubical CWithoutGlue
  ...
```

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:143-145]()

---

## Core Primitive Implementations

### Interval and Face Lattice Operations

`primPOr` implements the partial-or operation combining two partial elements defined on disjoint faces, reducing immediately when either `i` or `j` is `IOne` or `IZero` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:72-82]().

| Primitive | Haskell Function | Type / Signature |
|-----------|-----------------|------------------|
| `primPOr` | `primPOr` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:58]() | `(i j : I) → Partial (i ∨ j) A → Partial (i ∨ j) A → Partial (i ∨ j) A` |

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:57-85](), [src/data/lib/prim/Agda/Primitive/Cubical.agda:18-64]()

### Partial Elements and Sub Types

| Primitive | Haskell Function | Computes to / Role |
|-----------|-----------------|---------------------|
| `primPartial` | `primPartial'` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:88]() | `λ a φ A → (IsOne φ) → A` |
| `primPartialP` | `primPartialP'` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:104]() | `λ a φ A → (p : IsOne φ) → A p` |
| `primSubOut` | `primSubOut'` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:119]() | Extracts from `Sub A φ u`; reduces when `φ = IOne` or argument is `inS t` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:131-139]() |

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:88-141]()

### Transport and Homogeneous Composition

*   **`primTrans'`**: Implements `transp : ∀ {ℓ} (A : I → Set ℓ) (φ : I) → A i0 → A i1` [src/data/lib/prim/Agda/Primitive/Cubical.agda:68](). Delegates to `primTransHComp DoTransp` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:151]().
*   **`primHComp'`**: Implements `hcomp : ∀ {ℓ} {A : Set ℓ} {φ : I} → (I → Partial φ A) → A → A` [src/data/lib/prim/Agda/Primitive/Cubical.agda:69](). Carries occurrence information `[Mixed, StrictPos, Mixed, StrictPos, StrictPos]` for strict positivity checking [src/full/Agda/TypeChecking/Primitive/Cubical.hs:163]() and delegates to `primTransHComp DoHComp` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:165]().

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:143-166]()

---

## Kan Operation Dispatch: `primTransHComp`

`primTransHComp` is the central dispatch function for both transport and homogeneous composition. It inspects the type family to determine which type-specific handler to invoke.

**`primTransHComp` Dispatch Flow**

```mermaid
flowchart TD
    entry["primTransHComp"]
    entry -->|"reduce φ"| phiCheck{"φ = i1?"}
    phiCheck -->|"DoHComp"| hcompIOne["redReturn: u i1 1=1"]
    phiCheck -->|"DoTransp"| transpIOne["redReturn: u0"]
    phiCheck -->|"otherwise"| reduceType["reduceB bA"]
    reduceType -->|"Lam _ t"| inspectBody{"inspect body"}
    inspectBody -->|"MetaV m"| stuck["NoReduction (blocked on m)"]
    inspectBody -->|"Pi a b, nelims > 0"| doPiKanOp["doPiKanOp"]
    inspectBody -->|"Sort (Type l), DoTransp"| transpSort["redReturn u0"]
    inspectBody -->|"Sort (Type l), DoHComp"| hcompSort["fallback HCompU normal form"]
    inspectBody -->|"Glue ..."| doGlueKanOp["doGlueKanOp (Glue.hs)"]
    inspectBody -->|"HComp in Type"| doHCompUKanOp["doHCompUKanOp (HCompU.hs)"]
    inspectBody -->|"PathP, nelims > 0"| doPathPKanOp["doPathPKanOp"]
    inspectBody -->|"Def q (Record)"| recComp["Def (nameOfTransp/nameOfHComp kit)"]
    inspectBody -->|"Def q (Datatype)"| compData["compData"]
    inspectBody -->|"Axiom constTransp"| axiomTransp["redReturn u0"]
```

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:413-735]()

---

## Kan Operations by Type

### Pi Types: `doPiKanOp`

`doPiKanOp` handles `transp` and `hcomp` for dependent function types `(a : A) → B a`.
*   **`hcomp` for Pi**: `hcomp u u0 x = hcomp (λ i o → u i o x) (u0 x)`.
*   **`transp` for Pi**: Transports backwards along the domain before applying, building a filler that connects the endpoints.

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:208-408]()

### PathP Types: `doPathPKanOp`

*   **`hcomp` for PathP**: Reduces to `hcomp` in the underlying type, fixing endpoints using `φ ∨ j ∨ ~ j`.
*   **`transp` for PathP**: Reduces to CCHM `comp` (via `mkComp` [src/full/Agda/TypeChecking/Primitive/Cubical.hs:169-182]()) in the underlying line of spaces.

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:208-408]()

---

## The `NamesT` Monad

`NamesT` is a `ReaderT`-based monad transformer defined in `Agda.TypeChecking.Names` that maintains a list of variable names (`Names = [String]`) to track the current context without manipulating De Bruijn indices manually [src/full/Agda/TypeChecking/Names.hs:44]().

**Key Operations**

| Operation | Purpose | Code Location |
|-----------|---------|---------------|
| `runNamesT` | Entry point for the monad | [src/full/Agda/TypeChecking/Names.hs:70]() |
| `open` | Weakens a term to the current context | [src/full/Agda/TypeChecking/Names.hs:113]() |
| `bind` | Provides a fresh variable in an extended context | [src/full/Agda/TypeChecking/Names.hs:129]() |
| `lam` | Constructs a lambda abstraction | [src/full/Agda/TypeChecking/Names.hs:148]() |
| `bindN` | n-ary binder for multiple variables | [src/full/Agda/TypeChecking/Names.hs:179]() |

Sources: [src/full/Agda/TypeChecking/Names.hs:44-209]()

---

## Type Combinators (`Primitive.Base`)

`Agda.TypeChecking.Primitive.Base` provides a DSL for constructing `Type` values in the `TCM` or `NamesT` monad.

| Combinator | Role | Code Location |
|------------|------|---------------|
| `(-->)` | Construct a relevant function arrow | [src/full/Agda/TypeChecking/Primitive/Base.hs:36]() |
| `nPi'` | Construct a named explicit Pi type | [src/full/Agda/TypeChecking/Primitive/Base.hs:67]() |
| `pPi'` | Construct a Pi type for `Partial` elements | [src/full/Agda/TypeChecking/Primitive/Base.hs:71]() |
| `el'` | Construct an `El` type from level and term | [src/full/Agda/TypeChecking/Primitive/Base.hs:85]() |
| `(<@>)` | Explicit application | [src/full/Agda/TypeChecking/Primitive/Base.hs:118]() |
| `(<@@>)` | Path application (`IApply` elimination) | [src/full/Agda/TypeChecking/Primitive/Base.hs:123]() |

Sources: [src/full/Agda/TypeChecking/Primitive/Base.hs:29-173]()

---

## Cubical Coverage Checking

Agda generates additional clauses to handle `transp` applied to index arguments when `dataTranspIx` is present on a datatype [src/full/Agda/TypeChecking/Coverage/Cubical.hs:69](). This is part of the cubical coverage checking mechanism.

**Indexed Coverage Dispatch**

```mermaid
flowchart LR
    cMIC["createMissingIndexedClauses"]
    cMIC --> cTrXTrX["createMissingTrXTrXClause"]
    cMIC --> cTrXHC["createMissingTrXHCompClause"]
    cMIC --> cTrXCon["createMissingTrXConClause"]
    
    cTrXTrX --> covFill["covFillTel"]
    covFill --> transpTel["trFillTel"]
```

`createMissingIndexedClauses` in `Agda.TypeChecking.Coverage.Cubical` generates clauses for:
1.  **`trX·trX`**: Nested index transports [src/full/Agda/TypeChecking/Coverage/Cubical.hs:72](). The `createMissingTrXTrXClause` function is responsible for this, using `covFillTel` to fill the telescope for the transport [src/full/Agda/TypeChecking/Coverage/Cubical.hs:107-110]().
2.  **`trX·hcomp`**: Transport applied to a composition [src/full/Agda/TypeChecking/Coverage/Cubical.hs:73]().
3.  **`trX·Con c`**: Transport applied to constructor `c` [src/full/Agda/TypeChecking/Coverage/Cubical.hs:75]().

The `checkIApplyConfluence_` function [src/full/Agda/TypeChecking/IApplyConfluence.hs:45]() and `checkIApplyConfluence` [src/full/Agda/TypeChecking/IApplyConfluence.hs:70]() are used to ensure that definitions with `IApply` patterns reduce consistently. This involves comparing terms on faces using `compareTermOnFace'` [src/full/Agda/TypeChecking/IApplyConfluence.hs:151]() and handling potential `TypeError`s [src/full/Agda/TypeChecking/IApplyConfluence.hs:127-148]().

The `buildLeftInverse` function [src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs:98]() is part of the unification process for LHS and handles cubical-specific aspects, returning a `NoLeftInv` error if unsupported cubical features are encountered [src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs:86-95](). For example, it explicitly checks for the `--cubical` option and the `--with-K` flag, as well as unsupported unification steps or splitting on `Strict` or `Flat` arguments [src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs:78-82]().

Sources: [src/full/Agda/TypeChecking/Coverage/Cubical.hs:50-105](), [src/full/Agda/TypeChecking/IApplyConfluence.hs:45-152](), [src/full/Agda/TypeChecking/Rules/LHS/Unify/LeftInverse.hs:98-160]()

---

# Page: Metavariables, Constraints, and Instance Search

# Metavariables, Constraints, and Instance Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/language/reflection.lagda.rst](doc/user-manual/language/reflection.lagda.rst)
- [src/data/lib/prim/Agda/Builtin/Reflection.agda](src/data/lib/prim/Agda/Builtin/Reflection.agda)
- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Builtin.hs](src/full/Agda/Syntax/Builtin.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Reflected.hs](src/full/Agda/Syntax/Reflected.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/Syntax/Translation/ReflectedToAbstract.hs](src/full/Agda/Syntax/Translation/ReflectedToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/Injectivity.hs](src/full/Agda/TypeChecking/Injectivity.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Builtin.hs](src/full/Agda/TypeChecking/Monad/Builtin.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Primitive.hs](src/full/Agda/TypeChecking/Primitive.hs)
- [src/full/Agda/TypeChecking/Quote.hs](src/full/Agda/TypeChecking/Quote.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin.hs](src/full/Agda/TypeChecking/Rules/Builtin.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/Unquote.hs](src/full/Agda/TypeChecking/Unquote.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [test/Common/Reflection.agda](test/Common/Reflection.agda)
- [test/Fail/BrokenInferenceDueToNonvariantPolarity.err](test/Fail/BrokenInferenceDueToNonvariantPolarity.err)
- [test/Fail/DisallowedOverlaps.agda](test/Fail/DisallowedOverlaps.agda)
- [test/Fail/DisallowedOverlaps.err](test/Fail/DisallowedOverlaps.err)
- [test/Fail/InstanceArgumentsAmbiguous.err](test/Fail/InstanceArgumentsAmbiguous.err)
- [test/Fail/InstanceMeta.err](test/Fail/InstanceMeta.err)
- [test/Fail/Issue2993.err](test/Fail/Issue2993.err)
- [test/Fail/Issue4071.agda](test/Fail/Issue4071.agda)
- [test/Fail/Issue4071.err](test/Fail/Issue4071.err)
- [test/Fail/NonUniqueInstance1.err](test/Fail/NonUniqueInstance1.err)
- [test/Fail/NonUniqueInstance2.err](test/Fail/NonUniqueInstance2.err)
- [test/Succeed/Inlining-Builtin-Reflection-did-not-work.agda](test/Succeed/Inlining-Builtin-Reflection-did-not-work.agda)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



This page documents Agda's core type-directed equality checking, metavariable instantiation, occurs-check and pruning algorithms, the constraint solver infrastructure, instance argument resolution, injectivity analysis, and the reflection/quotation subsystem.

---

## 1. Conversion Checking (`compareTerm` and `compareAs`)

Conversion checking determines whether two terms or types are definitionally equal. The primary entry point for type-directed equality on values is `compareTerm`, which delegates to `compareAs` [src/full/Agda/TypeChecking/Conversion.hs:144-145]().

`compareAs` evaluates syntactic equality first using pointer equality optimizations (`guardPointerEquality` and `SynEq.checkSyntacticEquality`) before unfolding definitions or attempting metavariable assignments [src/full/Agda/TypeChecking/Conversion.hs:151-167](). When comparing a metavariable against a term, Agda attempts assignment immediately if the term satisfies the pattern fragment restrictions.

```mermaid
graph TD
    compareTerm["compareTerm (Conversion.hs:144)"] -->|Delegates| compareAs["compareAs (Conversion.hs:149)"]
    compareAs -->|Checks Pointer Equality| SynEq["SynEq.checkSyntacticEquality (Conversion.hs:166)"]
    SynEq -->|Syntactically Equal| Success["Success (Conversion.hs:167)"]
    SynEq -->|Not Equal| Fallback["compareAs' / Fallback (Conversion.hs:179)"]
    Fallback -->|Meta Variable Encountered| MetaSolver["assignV / Meta Solver (MetaVars.hs:78)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Conversion checking data flow mapped to code entities.*

Sources: `src/full/Agda/TypeChecking/Conversion.hs:117-145`, `src/full/Agda/TypeChecking/Conversion.hs:151-181`

---

## 2. Metavariable Assignment and Occurs Checking

Metavariables represent unknown terms or types yet to be solved during type checking. The `MonadMetaSolver` type class defines operations for generating, assigning, and eta-expanding metavariables [src/full/Agda/TypeChecking/MetaVars.hs:74-92]().

### Metavariable Assignment (`assignV` and `assignTerm`)
When a metavariable $M[\vec{x}]$ is equated to a term $v$, `assignV` verifies that the arguments $\vec{x}$ form a valid pattern fragment (distinct local variables) and runs an extended occurs check [src/full/Agda/TypeChecking/MetaVars.hs:78-87](). If the occurs check fails or parameters violate constraints, `assignV` triggers a `patternViolation`, which raises a `PatternErr` caught by constraint handling to suspend the equality check [src/full/Agda/TypeChecking/MetaVars.hs:75-81]().

Direct assignment without occurrence checking is performed by `assignTerm'` / `assignTermTCM'`, used primarily for internal operations and eta-expansion [src/full/Agda/TypeChecking/MetaVars.hs:153-184]().

### Occurs Check and Pruning (`OccursM`)
The occurs check (`occursCheck` in `Agda.TypeChecking.MetaVars.Occurs`) traverses terms to prevent cyclic solutions where a metavariable $M$ appears inside its own proposed solution $v$ [src/full/Agda/TypeChecking/MetaVars.hs:53-54]().

Sources: `src/full/Agda/TypeChecking/MetaVars.hs:73-104`, `src/full/Agda/TypeChecking/MetaVars/Occurs.hs:21-27`, `src/full/Agda/TypeChecking/Monad/MetaVars.hs:59-87`

---

## 3. The Constraint Solver and Blocker Mechanism

When conversion checking or elaboration cannot proceed due to uninstantiated metavariables, Agda generates a `Constraint` tied to a `Blocker` condition.

### Constraint Representation and Management
Constraints are wrapped in problem-constraint structures containing active problem IDs, a `Blocker`, and a closure of the constraint [src/full/Agda/TypeChecking/Monad/Constraints.hs:70-80]().

```mermaid
graph TD
    addConstraintTCM["addConstraintTCM"] -->|Reduces & Instantiates| Simplify["simpl / Simplify Level"]
    Simplify -->|Unresolved| Sleep["addConstraint' / Sleeping Constraints"]
    Simplify -->|Simplified| Solve["solveConstraint_"]
    Sleep -->|Meta Wakes Up| Wake["wakeConstraintsTCM"]
    Wake -->|Awakened| Active["Active Awake Constraints"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Constraint lifecycle and blocker management.*

Key functions in constraint handling:
- `addConstraintTCM`: Adds a constraint blocked on a `Blocker` [src/full/Agda/TypeChecking/Monad/Constraints.hs:70-77](). It validates that the blocker does not depend on already solved metavariables [src/full/Agda/TypeChecking/Monad/Constraints.hs:78-83]().
- `wakeConstraintsTCM`: Scans sleeping constraints and awakens them when their blocking metavariables become instantiated [src/full/Agda/TypeChecking/Monad/Constraints.hs:120-137]().
- `noConstraints`: Enforces that a computation produces no blocking constraints, raising a non-fatal `UnsolvedConstraints` error if any remain [src/full/Agda/TypeChecking/Monad/Constraints.hs:151-162]().

Sources: `src/full/Agda/TypeChecking/Monad/Constraints.hs:49-137`, `src/full/Agda/TypeChecking/Monad/Constraints.hs:151-162`

---

## 4. Instance Argument Resolution

Instance arguments (`{{...}}`) are resolved via background search over available candidates in the typing context and global scope [src/full/Agda/TypeChecking/InstanceArguments.hs:6-21]().

### Candidate Discovery (`initialInstanceCandidates`)
Given a target type `instTy`, `initialInstanceCandidates` determines its output type name and gathers candidate terms from local variables, context record fields, let-bindings, and global definitions [src/full/Agda/TypeChecking/InstanceArguments.hs:76-95]().

The candidate resolution pipeline follows these phases:
1. Extract output type name via `getOutputTypeName` [src/full/Agda/TypeChecking/InstanceArguments.hs:78]().
2. If the type head is a variable, query context candidates (`getContextCands`) [src/full/Agda/TypeChecking/InstanceArguments.hs:85-87]().
3. If the type head is a defined name (`OutputTypeName`), collect local candidates and global scope definitions (`getScopeDefs`) filtered by matching return heads [src/full/Agda/TypeChecking/InstanceArguments.hs:88-94]().

Sources: `src/full/Agda/TypeChecking/InstanceArguments.hs:6-21`, `src/full/Agda/TypeChecking/InstanceArguments.hs:73-95`

---

## 5. Injectivity Analysis

Agda analyzes user-defined constructors and functions for injectivity (`Agda.TypeChecking.Injectivity`). When inversion of a constructor or injective function is required during pattern matching or equality checking, Agda uses injectivity annotations to decompose equations like `c x₁ ... xₙ == c y₁ ... yₙ` into equalities on individual arguments.

The `checkInjectivity` function is the main entry point for this analysis. It determines if a definition is injective based on its clauses and type. Coinductive types also affect injectivity handling during conversion checking.

Sources: `src/full/Agda/TypeChecking/Injectivity.hs`

---

## 6. Reflection and Quoting (`UnquoteM`)

Reflection allows Agda programs to inspect internal syntax (quoting) and generate code programmatically (unquoting) via the `UnquoteM` monad [src/full/Agda/TypeChecking/Unquote.hs:91-118]().

### The `UnquoteM` Monad Stack
`UnquoteM` encapsulates context management, state transaction logging, and error handling for meta-programming [src/full/Agda/TypeChecking/Unquote.hs:98]().

- `runUnquoteM`: Initializes a fresh problem ID (`pid`), sets up unquoting state, and executes the unquote computation while validating that generated definitions are fully supplied [src/full/Agda/TypeChecking/Unquote.hs:108-118]().
- `reduceQuotedTerm`: Weak-head normal form evaluation for quoted terms within `UnquoteM` [src/full/Agda/TypeChecking/Unquote.hs:160-164]().

The `Reify` type class [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177]() defines how internal syntax is translated to abstract syntax for display and reflection. The `reify` function [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:171-171]() performs this translation. `reifyUnblocked` [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:91-92]() is a specialized version that instantiates blocking metas, useful for reporting.

```mermaid
graph TD
    AgdaProg["Agda Program"] -->|Quote / reify| QuotedTerm["Quoted Term / Abstract Syntax (InternalToAbstract.hs:171)"]
    QuotedTerm -->|Unquote / runUnquoteM| GeneratedCode["Generated Code / Internal Syntax (Unquote.hs:108)"]
    GeneratedCode -->|Type Check| AgdaProg

    subgraph ReflectionSystem ["Reflection System"]
        QuotedTerm -- "UnquoteM Monad" --> GeneratedCode
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Reflection and Quoting Workflow linking to code implementations.*

Sources: `src/full/Agda/TypeChecking/Unquote.hs:1-118`, `src/full/Agda/TypeChecking/Quote.hs`, `src/full/Agda/Syntax/Translation/InternalToAbstract.hs:91-92`, `src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177`

---

# Page: Sorts, Levels, Modalities, and Sized Types

# Sorts, Levels, Modalities, and Sized Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/Forcing.hs](src/full/Agda/TypeChecking/Forcing.hs)
- [src/full/Agda/TypeChecking/Irrelevance.hs](src/full/Agda/TypeChecking/Irrelevance.hs)
- [src/full/Agda/TypeChecking/LevelConstraints.hs](src/full/Agda/TypeChecking/LevelConstraints.hs)
- [src/full/Agda/TypeChecking/SizedTypes/Solve.hs](src/full/Agda/TypeChecking/SizedTypes/Solve.hs)
- [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs](src/full/Agda/TypeChecking/SizedTypes/Syntax.hs)
- [src/full/Agda/TypeChecking/SizedTypes/Utils.hs](src/full/Agda/TypeChecking/SizedTypes/Utils.hs)
- [src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs](src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs)
- [src/full/Agda/TypeChecking/Sort.hs](src/full/Agda/TypeChecking/Sort.hs)
- [src/size-solver/Main.hs](src/size-solver/Main.hs)
- [src/size-solver/Parser.hs](src/size-solver/Parser.hs)
- [src/size-solver/test/fail.test](src/size-solver/test/fail.test)
- [src/size-solver/test/fail/Issue2096.txt](src/size-solver/test/fail/Issue2096.txt)
- [src/size-solver/test/fail/meta-hyp.txt](src/size-solver/test/fail/meta-hyp.txt)
- [src/size-solver/test/fail/meta-hyp1.txt](src/size-solver/test/fail/meta-hyp1.txt)
- [src/size-solver/test/fail/meta-hyp2.txt](src/size-solver/test/fail/meta-hyp2.txt)
- [src/size-solver/test/succeed.test](src/size-solver/test/succeed.test)
- [src/size-solver/test/succeed/Issue2415.txt](src/size-solver/test/succeed/Issue2415.txt)
- [src/size-solver/test/succeed/Issue2558.txt](src/size-solver/test/succeed/Issue2558.txt)
- [test/Succeed/Issue2558.agda](test/Succeed/Issue2558.agda)

</details>



## Purpose and Scope

This wiki page documents Agda's internal type-theoretic foundation beyond standard types: the universe sort system and level arithmetic, compile-time and runtime irrelevance (modalities), argument forcing analysis, polarity computation, and the sized-types constraint solver along with its Floyd-Warshall-based background solver and the standalone `size-solver` utility. These subsystems ensure the soundness of universe polymorphism, control erasure optimizations, guide subtyping through polarities, and discharge size-comparison constraints for coinductive and indexed types.

---

## 1. Sort System and Universe Levels

Agda implements a Pure Type System (PTS) extended with universe levels, cumulative universes, and explicit sort constructors. The core functions governing sort inference, sort comparison, and PTS rules reside in [src/full/Agda/TypeChecking/Sort.hs]().

The sorting mechanism operates on `Sort` expressions, which include `Univ` (indexed by level expressions), `Inf` (such as `Setω`), `SizeUniv`, `LockUniv`, `LevelUniv`, `IntervalUniv`, and structured sorts like `PiSort`, `FunSort`, and `UnivSort`.

### Key Functions and Data Flow

- `inferUnivSort` [src/full/Agda/TypeChecking/Sort.hs:62-64](): Computes the succeeding universe sort (`univSort'`), or returns `UnivSort s` if the level cannot be immediately reduced [src/full/Agda/TypeChecking/Sort.hs:62-75]().
- `sortFitsIn` [src/full/Agda/TypeChecking/Sort.hs:76-76](): Enforces sub-sorting or equality between sorts, controlled by `--cumulativity` [src/full/Agda/TypeChecking/Sort.hs:76-82]().
- `inferPiSort` [src/full/Agda/TypeChecking/Sort.hs:91-95](): Determines the sort of a dependent function type using `piSortM` [src/full/Agda/TypeChecking/Sort.hs:91-95]().
- `hasPTSRule` [src/full/Agda/TypeChecking/Sort.hs:108-108](): Validates whether a dependent product type can be formed based on the level universe configuration [src/full/Agda/TypeChecking/Sort.hs:108-142]().
- `ifIsSort` [src/full/Agda/TypeChecking/Sort.hs:155-155](): Inspects whether a type reduces to a sort, branching accordingly [src/full/Agda/TypeChecking/Sort.hs:155-165]().

### Diagram: Sort Inference and PTS Rules Pipeline

```mermaid
graph TD
    A["TypeCheckExpr"] --> B["ifIsSort"]
    B --> C["inferUnivSort"]
    C --> D["univSort'"]
    A --> E["inferPiSort"]
    E --> F["piSortM"]
    F --> G["hasPTSRule"]
    G --> H{LevelUniverseEnabled}
    H -->|Yes| I["Check Codomain Sort"]
    H -->|No| J["Accept Sort Rule"]
    I --> K["AddConstraint HasPTSRule"]
```
Sources: [src/full/Agda/TypeChecking/Sort.hs:62-142](), [src/full/Agda/TypeChecking/Sort.hs:155-165]()

Level constraints can also be simplified using functions in [src/full/Agda/TypeChecking/LevelConstraints.hs]() such as `simplifyLevelConstraint` [src/full/Agda/TypeChecking/LevelConstraints.hs:26-37](), which turns inequality level constraints into equalities when mutual bounds are present.

Sources: [src/full/Agda/TypeChecking/Sort.hs:62-165](), [src/full/Agda/TypeChecking/LevelConstraints.hs:26-50]()

---

## 2. Irrelevance and Modalities

Agda supports both compile-time irrelevance (Pfenning-style context tracking) and runtime irrelevance (erasure / flat modalities). The type checking rules and usage validations are implemented in [src/full/Agda/TypeChecking/Irrelevance.hs]().

Modalities combine quantity (e.g., quantity 0 for erased, quantity 1 for linear/unrestricted) and relevance (relevant, irrelevant).

### Key Classes and Functions

- `UsableRelevance a` [src/full/Agda/TypeChecking/Irrelevance.hs:117-121](): Type class ensuring terms, types, sorts, levels, and eliminations are only accessed at appropriate relevance levels.
- `UsableRelevance Term` [src/full/Agda/TypeChecking/Irrelevance.hs:122-146](): Evaluates variable references (`Var`), global definitions (`Def`), and metavariables (`MetaV`) against a requested `Relevance` via `moreRelevant`.
- `checkIrrelevanceAllowed` [src/full/Agda/TypeChecking/Irrelevance.hs:95-98](): Verifies that `--irrelevant-projections` or general irrelevance flags are active if irrelevant constructs appear.

Sources: [src/full/Agda/TypeChecking/Irrelevance.hs:95-204]()

---

## 3. Forcing Analysis

Constructor arguments whose values can be uniquely determined from the indices of the target datatype are classified as *forced*. Forcing analysis identifies these arguments so they can be skipped during conversion checking and safely erased during program extraction/compilation. This analysis is implemented in [src/full/Agda/TypeChecking/Forcing.hs]().

### Key Data Structures and Functions

- `computeForcingAnnotations` [src/full/Agda/TypeChecking/Forcing.hs:100-100](): Analyzes a constructor's telescope and target indices to return a list of `IsForced` annotations (`Forced` or `NotForced`) [src/full/Agda/TypeChecking/Forcing.hs:100-146]().
- `ForcedVariableCandidates` [src/full/Agda/TypeChecking/Forcing.hs:151-151](): An array mapping de Bruijn indices to `Maybe Modality` candidates.
- `ForcedVariableCollection'` [src/full/Agda/TypeChecking/Forcing.hs:168-170](): A `ReaderT` and `StateT` monad stack over `ReduceM` that traverses index terms to collect which variables appear rigidly in index positions [src/full/Agda/TypeChecking/Forcing.hs:168-179]().

### Diagram: Forcing Analysis Workflow

```mermaid
graph TD
    A["computeForcingAnnotations"] --> B{optForcing enabled?}
    B -- No --> C["Return []"]
    B -- Yes --> D["telViewPath"]
    D --> E["Extract Modalities from Telescope"]
    E --> F["ForcedVariableCandidates"]
    F --> G["execForcedVariableCollection"]
    G --> H["forcedVariables"]
    H --> I["IntSet of forcedVars"]
    I --> J["Map IntSet to [IsForced]"]
    J --> K["Return [IsForced]"]

    subgraph "ForcedVariableCollection Monad"
        G --- L["ReaderT ForcedVariableContext"]
        G --- M["StateT ForcedVariableState"]
        G --- N["ReduceM"]
    end
```
Sources: [src/full/Agda/TypeChecking/Forcing.hs:100-146](), [src/full/Agda/TypeChecking/Forcing.hs:151-151](), [src/full/Agda/TypeChecking/Forcing.hs:168-179]()

---

## 4. Sized Types and the Size Constraint Solver

Agda supports sized types for termination checking of coinductive structures and bounded recursion. Size constraints (inequations between size expressions containing rigid variables, constant offsets, and flexible meta-variables) are collected during type checking and resolved by the size constraint solver.

The size solver infrastructure is partitioned across three primary modules:
- Syntax definitions and substitution: [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs]()
- Constraint solving driver and clustering: [src/full/Agda/TypeChecking/SizedTypes/Solve.hs]()
- Floyd-Warshall path solver and graph structures: [src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs]()

### Key Data Structures and Workflow

- `solveSizeConstraints` [src/full/Agda/TypeChecking/SizedTypes/Solve.hs:113-113](): Main driver function. It extracts size constraints, clusters them by connected size meta-variables, converts them to a joint context, invokes the Warshall solver, and instantiates metas [src/full/Agda/TypeChecking/SizedTypes/Solve.hs:113-192]().
- `SizeExpr' rigid flex` [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs:71-76](): AST representing size expressions (`Const`, `Rigid`, `Infty`, `Flex`).
- `Constraint' rigid flex` [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs:108-112](): Inequalities (`Lt`, `Le`) between size expressions.
- `transClos` [src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs:79-79](): Computes the transitive closure via the Floyd-Warshall algorithm (`transClos`) to detect negative cycles and find minimal/maximal solutions [src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs:79-93]().

### Diagram: Size Constraint Solver Pipeline

```mermaid
graph TD
    A["solveSizeConstraints"] --> B["takeSizeConstraints"]
    B --> C["Cluster Constraints by Metas"]
    C --> D{For each Cluster}
    D --> E["castConstraintToCurrentContext"]
    E --> F["hypGraph"]
    F --> G["constraintGraph"]
    G --> H["transClos"]
    H --> I["Convert Solution to Meta Instantiations"]
    I --> J["verifySolution"]
    J --> K{DefaultToInfty?}
    K -- Yes --> L["Set Unconstrained Metas to ∞"]
```
Sources: [src/full/Agda/TypeChecking/SizedTypes/Solve.hs:113-192](), [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs:71-76](), [src/full/Agda/TypeChecking/SizedTypes/Syntax.hs:108-112](), [src/full/Agda/TypeChecking/SizedTypes/WarshallSolver.hs:79-93]()

### Standalone Size Solver Tool

The Agda codebase includes a standalone tool, `size-solver`, located at [src/size-solver/Main.hs](). This tool allows for testing the size constraint solver independently of the full Agda type checker. It parses size hypotheses, polarities, and constraints from standard input and outputs the computed solution or errors.

The `size-solver` uses a custom parser ([src/size-solver/Parser.hs]()) to interpret textual representations of `Constraint`s, `PolarityAssignment`s, `Flex` variables, and `Rigid` variables. It then calls the core solver logic from `Agda.TypeChecking.SizedTypes.WarshallSolver`.

Example usage and test cases can be found in [src/size-solver/test/fail.test]() and [src/size-solver/test/succeed.test](). For instance, [src/size-solver/test/fail.test]() demonstrates an error when flexible variables are used in hypotheses, while [src/size-solver/test/succeed.test]() shows successful solutions for constraints.

### Diagram: `size-solver` Tool Architecture

```mermaid
graph TD
    A["User Input (stdin)"] --> B["Main.main"]
    B --> C["Parser.parseFile"]
    C --> D{Hypotheses, Polarities, Constraints}
    D --> E["hypGraph"]
    D --> F["iterateSolver"]
    E --> F
    F --> G["WarshallSolver.transClos"]
    G --> H["Solution"]
    H --> I["verifySolution"]
    I --> J["Output (stdout)"]
    J --> K{Error or Success}

    subgraph "Core Solver Modules"
        G
    end
    subgraph "Parser and Syntax Modules"
        C
        D
    end
```
Sources: [src/size-solver/Main.hs:36-79](), [src/size-solver/Parser.hs:52-88](), [src/size-solver/test/fail.test](), [src/size-solver/test/succeed.test]()

---

# Page: Verification System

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

# Page: Termination Checking

# Termination Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Termination/CallGraph.hs](src/full/Agda/Termination/CallGraph.hs)
- [src/full/Agda/Termination/CallMatrix.hs](src/full/Agda/Termination/CallMatrix.hs)
- [src/full/Agda/Termination/Monad.hs](src/full/Agda/Termination/Monad.hs)
- [src/full/Agda/Termination/Order.hs](src/full/Agda/Termination/Order.hs)
- [src/full/Agda/Termination/RecCheck.hs](src/full/Agda/Termination/RecCheck.hs)
- [src/full/Agda/Termination/Semiring.hs](src/full/Agda/Termination/Semiring.hs)
- [src/full/Agda/Termination/SparseMatrix.hs](src/full/Agda/Termination/SparseMatrix.hs)
- [src/full/Agda/Termination/TermCheck.hs](src/full/Agda/Termination/TermCheck.hs)
- [src/full/Agda/Termination/Termination.hs](src/full/Agda/Termination/Termination.hs)
- [src/full/Agda/Utils/BiMap.hs](src/full/Agda/Utils/BiMap.hs)
- [src/full/Agda/Utils/Cluster.hs](src/full/Agda/Utils/Cluster.hs)
- [src/full/Agda/Utils/Favorites.hs](src/full/Agda/Utils/Favorites.hs)
- [src/full/Agda/Utils/IndexMap.hs](src/full/Agda/Utils/IndexMap.hs)
- [src/full/Agda/Utils/List2.hs](src/full/Agda/Utils/List2.hs)
- [src/full/Agda/Utils/PartialOrd.hs](src/full/Agda/Utils/PartialOrd.hs)
- [test/Internal/Tests.hs](test/Internal/Tests.hs)
- [test/Internal/Utils/Cluster.hs](test/Internal/Utils/Cluster.hs)
- [test/Internal/Utils/IndexMap.hs](test/Internal/Utils/IndexMap.hs)
- [test/Internal/Utils/List2.hs](test/Internal/Utils/List2.hs)
- [test/Internal/Utils/VarSet.hs](test/Internal/Utils/VarSet.hs)

</details>



This document explains Agda's termination checking system, which ensures that recursive functions terminate. Termination checking is essential for Agda's logical consistency as a proof assistant — without it, non-terminating recursion could lead to logical inconsistencies (where any proposition could be proven).

For information about the positivity checker (which ensures inductive definitions are well-founded), see [Positivity Checking](#3.2).

---

## Overview and Theoretical Foundation

Agda's termination checker is based on two key theoretical principles:

1. **Structural recursion analysis**: Verifying that recursive calls are made on structurally smaller arguments.
2. **Size-change principle**: A more general approach developed by Lee, Jones, and Ben-Amram (POPL'01) for program termination [src/full/Agda/Termination/Termination.hs:5-11]().

### Entry Points, SCC Decomposition, and Workflow

The checking process starts at the declaration level via `termDecl` and `termMutual` [src/full/Agda/Termination/TermCheck.hs:97-156](). Before running the full termination checker, Agda checks for actual recursion using strongly connected component (SCC) decomposition via `Agda.Termination.RecCheck` [src/full/Agda/Termination/RecCheck.hs:58-101](). Non-recursive functions are marked immediately as terminating (`markNonRecursive`), while mutually recursive components are grouped and analyzed via the `TerM` monad and size-change algorithm on call graphs and matrices [src/full/Agda/Termination/TermCheck.hs:152-168](), [src/full/Agda/Termination/RecCheck.hs:80-100]().

Title: Termination Checking Process
```mermaid
flowchart TD
    subgraph "Termination Checking Pipeline"
        Start["termDecl (A.Declaration)\nsrc/full/Agda/Termination/TermCheck.hs:97"] --> Mutual["termMutual [QName]\nsrc/full/Agda/Termination/TermCheck.hs:152"]
        Mutual --> RecCheck["recursive (Set QName)\nsrc/full/Agda/Termination/RecCheck.hs:58"]
        RecCheck --> SCC["stronglyConnComp / SCC Decomposition\nsrc/full/Agda/Termination/RecCheck.hs:69"]
        SCC -- "Acyclic (Non-Recursive)" --> MarkNonRec["markNonRecursive\nsrc/full/Agda/Termination/RecCheck.hs:103"]
        SCC -- "Cyclic (Recursive SCC)" --> Extract["Extract Call Information (TerM)\nsrc/full/Agda/Termination/Monad.hs:5"]
        Extract --> Build["Build CallGraph\nsrc/full/Agda/Termination/CallGraph.hs:91"]
        Build --> Complete["Completion (Matrix Multiplication)\nsrc/full/Agda/Termination/CallGraph.hs:196"]
        Complete --> Analyze["Analyze for Termination (Lee et al.)\nsrc/full/Agda/Termination/Termination.hs:66"]
        Analyze --> Decision{"Terminates?"}
        Decision -- "Yes" --> Success["Result = mempty"]
        Decision -- "No" --> Failure["Result = [TerminationError]"]
    end
```

Sources:
- [src/full/Agda/Termination/TermCheck.hs:97-156]()
- [src/full/Agda/Termination/RecCheck.hs:58-101]()
- [src/full/Agda/Termination/Termination.hs:5-11]()
- [src/full/Agda/Termination/CallGraph.hs:91-118]()

---

## The TerM Monad and TerEnv Environment

The termination monad (`TerM`) is an extension of the type checking monad `TCM` by an environment `TerEnv` containing information needed during termination descent [src/full/Agda/Termination/Monad.hs:3-7]().

### TerEnv Fields
The `TerEnv` record [src/full/Agda/Termination/Monad.hs:84-147]() tracks:
- `terSizeSuc`: The name of the size successor, if any [src/full/Agda/Termination/Monad.hs:88-89]().
- `terSharp`: The name of the delay constructor (`♯`), if any [src/full/Agda/Termination/Monad.hs:90-91]().
- `terCutOff`: Depth at which to cut off the structural order [src/full/Agda/Termination/Monad.hs:92-93]().
- `terCurrent`: The name of the function currently being checked [src/full/Agda/Termination/Monad.hs:97-98]().
- `terMutual`: Names of the functions in the mutual block [src/full/Agda/Termination/Monad.hs:99-102]().
- `terTarget`: Target type of the function (e.g., `TargetDef`, `TargetRecord`, `TargetOther`) [src/full/Agda/Termination/Monad.hs:109-111]().
- `terGuarded`: The current guardedness status (an `Order`) [src/full/Agda/Termination/Monad.hs:127-129]().
- `terUsableVars`: Pattern variables that can be compared to argument variables using `SIZELT` constraints [src/full/Agda/Termination/Monad.hs:136-137]().

Sources:
- [src/full/Agda/Termination/Monad.hs:3-147]()

---

## CallGraph and CallMatrix Data Structures

The termination checker models recursive flows using call graphs (`CallGraph`) whose edges are sets of call matrices (`CMSet`) augmented with call metadata [src/full/Agda/Termination/CallGraph.hs:84-92]().

Title: Termination Data Entities
```mermaid
classDiagram
    class CallGraph {
        theCallGraph : Graph Node (CMSet cinfo)
    }
    class CallMatrix {
        mat : Matrix ArgumentIndex Order
    }
    class Order {
        <<enumeration>>
        Decr Bool Int
        Unknown
        Mat Matrix
    }
    class TerEnv {
        terCurrent : QName
        terMutual : MutualNames
        terGuarded : Order
        terPatterns : MaskedDeBruijnPatterns
    }
    class CallMatrixAug {
        augCallMatrix : CallMatrix
        augCallInfo : cinfo
    }

    CallGraph *-- CallMatrixAug : contains
    CallMatrixAug *-- CallMatrix : wraps
    CallMatrix *-- Order : elements
    TerEnv ..> CallGraph : guides construction
```

### CallGraph
Defined in `Agda.Termination.CallGraph`, a `CallGraph cinfo` wraps a directed graph where nodes are `Node` (`Int`) and edges are labeled with `CMSet cinfo` [src/full/Agda/Termination/CallGraph.hs:63-92]().

### CallMatrix and CMSet
- `CallMatrix`: A sparse matrix of `Order` values where rows correspond to target arguments and columns correspond to source parameters [src/full/Agda/Termination/CallMatrix.hs:41-44](), [src/full/Agda/Termination/CallMatrix.hs:93-96]().
- `CMSet`: A set of incomparable `CallMatrixAug` values maintained via `Favorites` [src/full/Agda/Termination/CallMatrix.hs:175-178]().

Sources:
- [src/full/Agda/Termination/CallGraph.hs:63-92]()
- [src/full/Agda/Termination/CallMatrix.hs:41-96]()
- [src/full/Agda/Termination/CallMatrix.hs:175-178]()

---

## The Order Abstract Domain

The `Order` domain quantifies the relationship between a caller's formal parameter and a callee's argument [src/full/Agda/Termination/Order.hs:5-7]().

- `Decr u k`: Represents a decrease by $k$ (or increase if $k < 0$). The boolean `u` indicates usability (whether the decrease comes from a valid inductive pattern match or coinductive copattern match) [src/full/Agda/Termination/Order.hs:58-67]().
- `Unknown`: Represents no relation, infinite increase, or increase beyond the cutoff depth [src/full/Agda/Termination/Order.hs:72-73]().

The `Order` type forms a semiring where multiplication (`.*.`) corresponds to argument composition and addition corresponds to taking the worst information [src/full/Agda/Termination/Order.hs:14-16]().

Sources:
- [src/full/Agda/Termination/Order.hs:5-76]()

---

## The Size-Change Principle Algorithm

The termination analysis operates in three main phases implemented in `Agda.Termination.Termination`:

1. **Call Extraction**: Traverses function clauses, comparing argument terms against the pattern telescope (`terPatterns`) to construct initial `CallMatrix` instances.
2. **Call Graph Completion**: Computes the transitive closure of the call graph by composing adjacent call matrices (`>*<`) until no new call matrices can be added [src/full/Agda/Termination/Termination.hs:71-89]().
3. **Idempotency and Cycle Check**: Identifies all loops in the call graph (idempotent endomorphisms satisfying `m >*< m `notWorse` m`) [src/full/Agda/Termination/Termination.hs:116-128](). Termination requires that every idempotent endomorphism has at least one strict decrease on its diagonal (`isDecr`) [src/full/Agda/Termination/Termination.hs:90-110]().

Sources:
- [src/full/Agda/Termination/Termination.hs:5-128]()
- [src/full/Agda/Termination/CallGraph.hs:180-196]()

---

## Guardedness and Sized Types

### Guardedness
Coinductive recursive calls are validated using guardedness. When a call is protected by a delay constructor (`terSharp`) or a coinductive record constructor, the `terGuarded` state in `TerEnv` is updated [src/full/Agda/Termination/Monad.hs:90-91](), [src/full/Agda/Termination/Monad.hs:127-129](). If structural descent fails but guardedness succeeds, `terminationCounterexample` flags the call with `GuardednessHelpsYes` [src/full/Agda/Termination/Termination.hs:38-51](), [src/full/Agda/Termination/Termination.hs:98-99]().

### Sized Types
Sized types allow termination to be verified via explicit size indices. The termination environment tracks usable variables (`terUsableVars`) corresponding to size constraints in the context, allowing the size-change principle to integrate with size-indexed induction [src/full/Agda/Termination/Monad.hs:136-137]().

Sources:
- [src/full/Agda/Termination/Monad.hs:88-137]()
- [src/full/Agda/Termination/Termination.hs:38-51]()

---

# Page: Positivity Checking

# Positivity Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.hlint.yaml](.hlint.yaml)
- [src/full/Agda/TypeChecking/Polarity.hs](src/full/Agda/TypeChecking/Polarity.hs)
- [src/full/Agda/TypeChecking/Positivity.hs](src/full/Agda/TypeChecking/Positivity.hs)
- [src/full/Agda/TypeChecking/Positivity/Occurrence.hs](src/full/Agda/TypeChecking/Positivity/Occurrence.hs)
- [src/full/Agda/TypeChecking/Positivity/Warnings.hs](src/full/Agda/TypeChecking/Positivity/Warnings.hs)
- [src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs](src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs)
- [test/Fail/BadInductionRecursion5.err](test/Fail/BadInductionRecursion5.err)
- [test/Fail/Issue1612.err](test/Fail/Issue1612.err)
- [test/Fail/Issue8688.agda](test/Fail/Issue8688.agda)
- [test/Fail/Issue8688.err](test/Fail/Issue8688.err)
- [test/Fail/Issue8688Positivity.agda](test/Fail/Issue8688Positivity.agda)
- [test/Fail/Issue8688Positivity.err](test/Fail/Issue8688Positivity.err)
- [test/Internal/TypeChecking/Positivity.hs](test/Internal/TypeChecking/Positivity.hs)
- [test/Internal/TypeChecking/Positivity/Occurrence.hs](test/Internal/TypeChecking/Positivity/Occurrence.hs)
- [test/Internal/Utils/Graph/AdjacencyMap/Unidirectional.hs](test/Internal/Utils/Graph/AdjacencyMap/Unidirectional.hs)

</details>



## Purpose and Scope

This page documents Agda's **strict positivity checker** and **polarity analysis**. These analyses run after type checking on datatype and record definitions within a mutual block. Positivity checking enforces that inductive types only refer to themselves in positive positions (a logical consistency requirement). Polarity analysis derives covariance/contravariance information used for subtyping.

Primary implementation files:
- `src/full/Agda/TypeChecking/Positivity.hs` — occurrence graph, positivity check
- `src/full/Agda/TypeChecking/Positivity/Occurrence.hs` — the `Occurrence` domain
- `src/full/Agda/TypeChecking/Positivity/OccurrenceAnalysis.hs` — occurrence graph construction over internal syntax
- `src/full/Agda/TypeChecking/Positivity/Warnings.hs` — warning rendering and path finding (`OccursWhere`, `Where`)
- `src/full/Agda/TypeChecking/Polarity.hs` — polarity derivation from occurrences
- `src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs` — graph data structures and algorithms (including Gauss-Jordan-Floyd-Warshall)

For termination checking (a distinct analysis over function definitions), see [Termination Checking](#3.1). For how these analyses fit into the broader type-checking pipeline, see [Type Checking System](#2).

Sources: `[src/full/Agda/TypeChecking/Positivity.hs:1-58]()`, `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:1-38]()`, `[src/full/Agda/TypeChecking/Polarity.hs:1-14]()`

---

## The Occurrence Domain

The `Occurrence` type (defined in `src/full/Agda/TypeChecking/Positivity/Occurrence.hs`) labels edges in the occurrence graph. It tracks how a definition appears in a syntactic context.

| Value | Meaning |
|-------|---------|
| `Unused` | Does not appear |
| `GuardPos` | Appears under a guarding constructor or `∞` (for checking recursive records) |
| `StrictPos` | Appears in strictly positive position |
| `JustPos` | Appears positively, but not strictly |
| `JustNeg` | Appears negatively (to the left of `→`) |
| `Mixed` | Appears both positively and negatively |

These values admit a total order from worst to best for positivity purposes `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:28-38]()`:

```
Mixed < JustNeg < JustPos < StrictPos < GuardPos < Unused
```

This ordering determines the conditions in `checkStrictlyPositive` `[src/full/Agda/TypeChecking/Positivity.hs:156-220]()`:

| Condition on self-loop occurrence `o` | Consequence |
|--------------------------------------|-------------|
| `o <= JustPos` | Emit `NotStrictlyPositive` warning |
| `o <= StrictPos` | Mark record as unguarded |
| `o <= GuardPos` | Mark record as recursive |
| `Nothing` (no self-loop) | Mark record as non-recursive |

> **Note:** The `oplus` operation (combining occurrences from parallel paths) is *not* simply `max` in the ordering above. In particular, `JustNeg` `oplus` `JustPos = Mixed`: a type appearing both positively and negatively through different paths becomes `Mixed`, even though `JustNeg > JustPos` in the order `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:61-77]()`.

Sources: `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:31-98]()`, `[src/full/Agda/TypeChecking/Positivity.hs:156-220]()`, `[src/full/Agda/TypeChecking/Polarity.hs:83-90]()`

---

## Pipeline Overview

`checkStrictlyPositive` `[src/full/Agda/TypeChecking/Positivity.hs:58-220]()` is the top-level entry point. It is called once per mutual block after type checking.

**Positivity Checking Pipeline**

```mermaid
flowchart TD
    A["checkStrictlyPositive\n(MutualInfo x Set QName)"] --> B["buildOccurrenceGraph\n(Graph Node Edge)"]
    B --> C["stronglyConnComp\n(SCC decomposition)"]
    C --> D["transitiveOccurrence\n(Transitive Closure / G-J-F-W)"]
    D --> E["setArgOccurrences\n(record in signature)"]
    D --> F["Positivity Warnings\n(NotStrictlyPositive)"]
    C --> G["setMutual\n(track mutual recursion)"]
    E --> H["computePolarity\n(Variance for subtyping)"]
```

Sources: `[src/full/Agda/TypeChecking/Positivity.hs:58-150]()`, `[src/full/Agda/TypeChecking/Polarity.hs:127-175]()`, `[src/full/Agda/TypeChecking/Positivity/OccurrenceAnalysis.hs:71-84]()`

---

## Graph Data Structures

### Nodes

The occurrence graph uses a specialized `Node` type to track both definitions and their specific arguments `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:166-170]()`.

```haskell
data Node
  = DefNode QName       -- ^ Definition site of a mutual definition
  | ArgNode QName Int   -- ^ Occurrence of the nth definition argument
```

| Node | Meaning |
|------|---------|
| `DefNode q` | Represents definition `q` |
| `ArgNode q i` | Represents the `i`-th argument position of `q` |

Edges flow **from** a referenced definition/argument (source) **to** the definition being analyzed (target).

### Edge Labels

Each edge carries an `Occurrence` (variance) and a payload for provenance (`OccursWhere`).

**Occurrence Graph Node and Edge Relationships**

```mermaid
graph LR
    subgraph "Code Entities"
    ArgQ0["ArgNode(q, 0)"]
    DefQ["DefNode(q)"]
    DefR["DefNode(r)"]
    end

    ArgQ0 -->|"Occurrence"| DefQ
    DefQ -->|"Occurrence"| DefQ
    DefQ -->|"Occurrence"| DefR

    subgraph "Provenance"
    OccWhere["OccursWhere (Range, Seq Where, Seq Where)"]
    end

    DefQ -.-> OccWhere
```

Sources: `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:113-180]()`, `[src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:163-172]()`, `[src/full/Agda/TypeChecking/Positivity/Warnings.hs:34-41]()`

### OccursWhere Provenance

The `OccursWhere` and `Where` types record the syntactic context of an occurrence, used exclusively in error messages and warning generation `[src/full/Agda/TypeChecking/Positivity/Warnings.hs:34-65]()`.

| Constructor | Meaning |
|-------------|---------|
| `LeftOfArrow` | To the left of `→` (negative position) |
| `DefArg q i` | In the `i`-th argument of definition `q` |
| `UnderInf` | Under `∞` (coinduction builtin) |
| `VarArg k i` | As an argument `i` to a bound variable with occurrence `k` |
| `ConArgType q` | In the type of constructor `q`'s arguments |
| `IndArgType q` | In an index of constructor `q`'s target type |
| `InClause i` | In the `i`-th clause |

Sources: `[src/full/Agda/TypeChecking/Positivity/Warnings.hs:34-85]()`

---

## Transitive Closure: Gauss-Jordan-Floyd-Warshall

Agda implements the `gaussJordanFloydWarshallMcNaughtonYamada` algorithm `[src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:69-74]()` to compute reachability and path weights in the occurrence graph. This requires edge labels to form a `StarSemiRing`.

### Algebraic Structures

The `Occurrence` type implements the `SemiRing` and `StarSemiRing` classes `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:61-97]()`:

| Operation | Implementation | Intuition |
|-----------|----------------|-----------|
| `ozero` | `Unused` | Identity for `oplus`; absorbing for `otimes` |
| `oone` | `StrictPos` | Identity for `otimes` |
| `oplus` | Glb in lattice | Combine parallel paths (worst wins) |
| `otimes` | Composition | Sequential path composition (e.g., Neg * Neg = Pos) |
| `ostar x` | Fixpoint | Self-loop closure (e.g., `ostar JustPos = JustPos`) |

**Algebraic Hierarchy for Closure**

```mermaid
classDiagram
    class SemiRing {
        +ozero
        +oone
        +oplus(a, b)
        +otimes(a, b)
    }
    class StarSemiRing {
        +ostar(a)
    }
    class Occurrence {
        <<enumeration>>
        Mixed
        JustNeg
        JustPos
        StrictPos
        GuardPos
        Unused
    }
    SemiRing <|-- StarSemiRing
    StarSemiRing <|.. Occurrence
```

Sources: `[src/full/Agda/TypeChecking/Positivity/Occurrence.hs:61-97]()`, `[src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:68-74]()`

---

## Polarity Analysis

`computePolarity` `[src/full/Agda/TypeChecking/Polarity.hs:127-175]()` converts `Occurrence` values to `Polarity` values used for subtyping and variance checking.

### Polarity Mapping

`polFromOcc` `[src/full/Agda/TypeChecking/Polarity.hs:83-90]()` performs the conversion:

| `Occurrence` | `Polarity` |
|--------------|-----------|
| `GuardPos`, `StrictPos`, `JustPos` | `Covariant` |
| `JustNeg` | `Contravariant` |
| `Mixed` | `Invariant` |
| `Unused` | `Nonvariant` |

### Refinement and Phantom Types

1.  **Size Polarity**: `sizePolarity` handles specialized variance for `Size` types `[src/full/Agda/TypeChecking/Polarity.hs:158-160]()`.
2.  **Phantom Types**: `enablePhantomTypes` `[src/full/Agda/TypeChecking/Polarity.hs:181-187]()` turns `Nonvariant` parameters into `Covariant` for datatypes and records to support phantom type patterns. This is crucial for allowing patterns like `LiftU (Set l)` where `l` is a `Level` parameter, which might otherwise be incorrectly flagged as `Nonvariant` `[test/Fail/Issue8688.agda:25-27]()`.
3.  **Dependent Polarity**: `dependentPolarity` ensures that if a later argument's type depends on an earlier argument, the earlier argument is marked `Invariant` if it is used at all `[src/full/Agda/TypeChecking/Polarity.hs:171-171]()`.

Sources: `[src/full/Agda/TypeChecking/Polarity.hs:83-90]()`, `[src/full/Agda/TypeChecking/Polarity.hs:127-187]()`, `[test/Fail/Issue8688.agda:25-27]()`

---

## Mutual Recursion Detection

`checkStrictlyPositive` uses the occurrence graph to identify mutual dependencies via `stronglyConnComp` `[src/full/Agda/TypeChecking/Positivity.hs:71-72]()`.

- `AcyclicSCC (DefNode q)`: The definition is non-recursive.
- `CyclicSCC [DefNode q1, DefNode q2, ...]`: The definitions are mutually recursive.

The results are recorded in the signature using `setMutual` `[src/full/Agda/TypeChecking/Positivity.hs:107-115]()`, which maps each name to the set of names in its mutual block.

Sources: `[src/full/Agda/TypeChecking/Positivity.hs:57-116]()`, `[src/full/Agda/Utils/Graph/AdjacencyMap/Unidirectional.hs:55-58]()`

---

# Page: Rewriting System

# Rewriting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/TypeChecking/Rewriting.hs](src/full/Agda/TypeChecking/Rewriting.hs)
- [src/full/Agda/TypeChecking/Rewriting.hs-boot](src/full/Agda/TypeChecking/Rewriting.hs-boot)
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs](src/full/Agda/TypeChecking/Rewriting/Confluence.hs)
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs](src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs)
- [src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs](src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs)
- [test/Fail/Issue2451.agda](test/Fail/Issue2451.agda)
- [test/Fail/Issue2451.err](test/Fail/Issue2451.err)
- [test/Fail/Issue3340.err](test/Fail/Issue3340.err)
- [test/Fail/Issue3401.agda](test/Fail/Issue3401.agda)
- [test/Fail/Issue3401.err](test/Fail/Issue3401.err)
- [test/Fail/Issue3655b.agda](test/Fail/Issue3655b.agda)
- [test/Fail/Issue3655b.err](test/Fail/Issue3655b.err)
- [test/Fail/Issue3982.agda](test/Fail/Issue3982.agda)
- [test/Fail/Issue3982.err](test/Fail/Issue3982.err)
- [test/Fail/Issue6697.agda](test/Fail/Issue6697.agda)
- [test/Fail/Issue6697.err](test/Fail/Issue6697.err)
- [test/Fail/Issue878.err](test/Fail/Issue878.err)
- [test/Fail/NonConfluentBecauseOfEta.agda](test/Fail/NonConfluentBecauseOfEta.agda)
- [test/Fail/NonConfluentBecauseOfEta.err](test/Fail/NonConfluentBecauseOfEta.err)
- [test/Fail/RewritingNonConfluent1.agda](test/Fail/RewritingNonConfluent1.agda)
- [test/Fail/RewritingNonConfluent1.err](test/Fail/RewritingNonConfluent1.err)
- [test/Fail/RewritingNonConfluent2.agda](test/Fail/RewritingNonConfluent2.agda)
- [test/Fail/RewritingNonConfluent2.err](test/Fail/RewritingNonConfluent2.err)
- [test/Fail/RewritingNonConfluent3.agda](test/Fail/RewritingNonConfluent3.agda)
- [test/Fail/RewritingNonConfluent3.err](test/Fail/RewritingNonConfluent3.err)
- [test/Fail/RewritingNonConfluent4.agda](test/Fail/RewritingNonConfluent4.agda)
- [test/Fail/RewritingNonConfluent4.err](test/Fail/RewritingNonConfluent4.err)
- [test/Succeed/Issue3519.agda](test/Succeed/Issue3519.agda)
- [test/Succeed/Issue3672.agda](test/Succeed/Issue3672.agda)
- [test/Succeed/Issue3673.agda](test/Succeed/Issue3673.agda)
- [test/Succeed/Issue4265.agda](test/Succeed/Issue4265.agda)
- [test/Succeed/RewriteRelationAlias.agda](test/Succeed/RewriteRelationAlias.agda)

</details>



This leaf page documents Agda's user-defined rewriting system, a static verification subsystem that allows users to declare arbitrary equational rewrite rules and apply them automatically during term normalization and type checking.

Sources:
- [src/full/Agda/TypeChecking/Rewriting.hs:5-43]()

## Overview and User Interface

Users enable the rewriting system via the `--rewriting` command-line flag or the `{-# OPTIONS --rewriting #-}` pragma, enforced by `requireOptionRewriting` [src/full/Agda/TypeChecking/Rewriting.hs:95-97](). Setting up rewriting requires two key pragmas:
1. A relation symbol declaration: `{-# BUILTIN REWRITE rel #-}`, where `rel` must be of type `Δ → (lhs : A) → (rhs : B) → Set ℓ`, validated by `verifyBuiltinRewrite` [src/full/Agda/TypeChecking/Rewriting.hs:103-120]().
2. Individual rewrite rule declarations: `{-# REWRITE q #-}`, where `q` is a closed term of type `Γ → rel us lhs rhs`.

Sources:
- [src/full/Agda/TypeChecking/Rewriting.hs:5-43]()
- [src/full/Agda/TypeChecking/Rewriting.hs:95-120]()

## Rule Registration and Validation

When rewrite rules are processed by `addRewriteRules` [src/full/Agda/TypeChecking/Rewriting.hs:142-171](), each candidate rule is validated using `checkRewriteRule`. This validation ensures that the rule's left-hand side does not reduce on its own, builds non-linear patterns via `patternFrom` [src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs:54-55](), checks free variables, and inserts the resulting `GlobalRewriteRule` into the signature under its head symbol using `addRewriteRulesFor` [src/full/Agda/TypeChecking/Rewriting.hs:149-156]().

### Rule Registration Data Flow

Title: Rule Registration and Validation Pipeline

```mermaid
flowchart TD
    Pragma["REWRITE q pragma"] --> AddRules["Agda.TypeChecking.Rewriting:addRewriteRules"]
    AddRules --> CheckRule["Agda.TypeChecking.Rewriting:checkRewriteRule"]
    
    subgraph Validation ["Validation Pipeline"]
        CheckRule --> VerifyBuiltin["Agda.TypeChecking.Rewriting:verifyBuiltinRewrite"]
        VerifyBuiltin --> CheckLhs["Agda.TypeChecking.Rewriting:checkNoLhsReduction"]
        CheckLhs --> BuildPat["Agda.TypeChecking.Rewriting.NonLinPattern:patternFrom"]
    end
    
    BuildPat --> RuleRecord["GlobalRewriteRule record"]
    RuleRecord --> Sig["Signature defMatchable / rewrite rules"]
    Sig --> Confluence["Agda.TypeChecking.Rewriting.Confluence:checkConfluenceOfRules"]
```

Sources:
- [src/full/Agda/TypeChecking/Rewriting.hs:142-171]()
- [src/full/Agda/TypeChecking/Rewriting/NonLinPattern.hs:54-55]()
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:115-130]()

## Non-Linear Pattern Matching (`NLM` Monad)

When a stuck term `f vs` is encountered during reduction, Agda attempts to match it against registered rewrite rules using non-linear higher-order pattern matching implemented in `Agda.TypeChecking.Rewriting.NonLinMatch` [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:67-149]().

### The `NLM` Monad and State

The matching process runs inside the `NLM` monad:

```haskell
newtype NLM a = NLM { unNLM :: ExceptT Blocked_ (StateT NLMState ReduceM) a }
```
[src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:67-75]()

- `ExceptT Blocked_`: Allows matching to abort and report blocking metavariables via `matchingBlocked` [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:105-106]().
- `StateT NLMState`: Accumulates the substitution mapping pattern variables to matched terms (`_nlmSub`) and deferred equations (`_nlmEqs`) [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:83-96]().
- `ReduceM`: Provides access to reduction and type-checking environments.

### The `Match` Type Class

Structural matching is governed by the `Match` type class:

```haskell
class Match a b where
  match :: Relevance -> Telescope -> Context -> TypeOf b -> a -> b -> NLM ()
```
[src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:142-149]()

Instances handle arguments, eliminations (`Match [Elim' NLPat] Elims`) [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:155-175](), and terms, invoking `tellSub` to record variable bindings [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:109-118]() and `tellEq` to postpone non-linear equality constraints [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:119-125]().

Sources:
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:67-175]()

## Rewrite Rule Application During Reduction

During term reduction, stuck applications of defined symbols are checked against global and local rewrite rules. If the arguments unify with a rule's left-hand side under a computed substitution `σ`, the redex `f vs` is replaced by the instantiated right-hand side `rhs[σ]`, and reduction continues.

### Rewrite Application Architecture

Title: Rewrite Rule Application Pipeline

```mermaid
flowchart TD
    Term["Stuck Term f vs"] --> Reduce["Agda.TypeChecking.Reduce:reduce"]
    Reduce --> GetRules["Agda.TypeChecking.Rewriting:getGlobalRewriteRulesFor"]
    GetRules --> TryRules["Agda.TypeChecking.Rewriting:tryRewriteRules"]
    
    TryRules --> MatchNLM["Agda.TypeChecking.Rewriting.NonLinMatch:runNLM"]
    
    subgraph MatchingEngine ["Non-Linear Matching Engine"]
        MatchNLM --> NLMState["Agda.TypeChecking.Rewriting.NonLinMatch:NLMState"]
        NLMState --> Sub["_nlmSub :: Sub"]
        NLMState --> Eqs["_nlmEqs :: PostponedEquations"]
    end
    
    MatchNLM -->|Success| ApplyRHS["Substitute and Replace by rhs[σ]"]
    MatchNLM -->|Blocked| BlockedState["Block on Metas / Postpone"]
```

Sources:
- [src/full/Agda/TypeChecking/Rewriting.hs:34-43]()
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:98-104]()

## Confluence Checking and Critical Pair Detection

To ensure consistency, the rewriting system supports checking local and global confluence of rewrite rules via `checkConfluenceOfRules` in `Agda.TypeChecking.Rewriting.Confluence` [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:115-130]().

- **Local Confluence**: Detects critical pairs arising from overlapping left-hand sides at the root position (`checkConfluenceTop`) [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:148-151]() or via subpatterns (`checkConfluenceSub`) [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:157-168]().
- **Global Confluence**: In addition to critical pairs, global confluence checks verify the triangle property for rules using `checkTrianglePropertyForRule` [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:126-130]().

Sources:
- [src/full/Agda/TypeChecking/Rewriting/Confluence.hs:115-175]()

## `MonadDebug` Integration

The rewriting system integrates closely with Agda's debugging infrastructure via `MonadDebug` [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:67-75](). Detailed tracing of matching attempts, variable bindings, and postponed equations is emitted under the `rewriting.match` and `rewriting` verbose keys using `traceSDoc` [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:121-123](). The `ReduceM` monad, which `NLM` is built upon, provides an instance for `MonadDebug`, allowing debug messages to be propagated.

Sources:
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:67-75]()
- [src/full/Agda/TypeChecking/Rewriting/NonLinMatch.hs:121-123]()

---

# Page: Compilation System

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/MAlonzo/src/MAlonzo/RTE.hs](src/data/MAlonzo/src/MAlonzo/RTE.hs)
- [src/data/MAlonzo/src/MAlonzo/RTE/Float.hs](src/data/MAlonzo/src/MAlonzo/RTE/Float.hs)
- [src/full/Agda/Benchmarking.hs](src/full/Agda/Benchmarking.hs)
- [src/full/Agda/Compiler/Backend/Base.hs](src/full/Agda/Compiler/Backend/Base.hs)
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs](src/full/Agda/Compiler/MAlonzo/Compiler.hs)
- [src/full/Agda/Compiler/MAlonzo/Encode.hs](src/full/Agda/Compiler/MAlonzo/Encode.hs)
- [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs](src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs)
- [src/full/Agda/Compiler/MAlonzo/Misc.hs](src/full/Agda/Compiler/MAlonzo/Misc.hs)
- [src/full/Agda/Compiler/MAlonzo/Pragmas.hs](src/full/Agda/Compiler/MAlonzo/Pragmas.hs)
- [src/full/Agda/Compiler/MAlonzo/Pretty.hs](src/full/Agda/Compiler/MAlonzo/Pretty.hs)
- [src/full/Agda/Compiler/MAlonzo/Primitives.hs](src/full/Agda/Compiler/MAlonzo/Primitives.hs)
- [src/full/Agda/Compiler/ToTreeless.hs](src/full/Agda/Compiler/ToTreeless.hs)
- [src/full/Agda/Compiler/Treeless/Builtin.hs](src/full/Agda/Compiler/Treeless/Builtin.hs)
- [src/full/Agda/Compiler/Treeless/Compare.hs](src/full/Agda/Compiler/Treeless/Compare.hs)
- [src/full/Agda/Compiler/Treeless/EliminateDefaults.hs](src/full/Agda/Compiler/Treeless/EliminateDefaults.hs)
- [src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs](src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs)
- [src/full/Agda/Compiler/Treeless/Erase.hs](src/full/Agda/Compiler/Treeless/Erase.hs)
- [src/full/Agda/Compiler/Treeless/GuardsToPrims.hs](src/full/Agda/Compiler/Treeless/GuardsToPrims.hs)
- [src/full/Agda/Compiler/Treeless/NormalizeNames.hs](src/full/Agda/Compiler/Treeless/NormalizeNames.hs)
- [src/full/Agda/Compiler/Treeless/Pretty.hs](src/full/Agda/Compiler/Treeless/Pretty.hs)
- [src/full/Agda/Compiler/Treeless/Simplify.hs](src/full/Agda/Compiler/Treeless/Simplify.hs)
- [src/full/Agda/Compiler/Treeless/Subst.hs](src/full/Agda/Compiler/Treeless/Subst.hs)
- [src/full/Agda/Compiler/Treeless/Uncase.hs](src/full/Agda/Compiler/Treeless/Uncase.hs)
- [src/full/Agda/Compiler/Treeless/Unused.hs](src/full/Agda/Compiler/Treeless/Unused.hs)
- [src/full/Agda/Interaction/Options/Arguments.hs](src/full/Agda/Interaction/Options/Arguments.hs)
- [src/full/Agda/Interaction/Options/BashCompletion.hs](src/full/Agda/Interaction/Options/BashCompletion.hs)
- [src/full/Agda/Syntax/Treeless.hs](src/full/Agda/Syntax/Treeless.hs)
- [src/full/Agda/TypeChecking/DeadCode.hs](src/full/Agda/TypeChecking/DeadCode.hs)
- [src/full/Agda/TypeChecking/Monad/Benchmark.hs](src/full/Agda/TypeChecking/Monad/Benchmark.hs)
- [src/full/Agda/Utils/Benchmark.hs](src/full/Agda/Utils/Benchmark.hs)
- [src/full/Agda/Utils/CompressedTrie.hs](src/full/Agda/Utils/CompressedTrie.hs)
- [src/full/Agda/Utils/GetOpt.hs](src/full/Agda/Utils/GetOpt.hs)
- [src/full/Agda/Utils/Haskell/Syntax.hs](src/full/Agda/Utils/Haskell/Syntax.hs)
- [test/Compiler/simple/Issue2712.options](test/Compiler/simple/Issue2712.options)
- [test/Compiler/simple/Word.agda](test/Compiler/simple/Word.agda)
- [test/Compiler/simple/Word.out](test/Compiler/simple/Word.out)

</details>



The Agda Compilation System is responsible for translating Agda code into executable code through various backends. It serves as the bridge between Agda's type-checked internal representation and target languages like Haskell, JavaScript, LaTeX, and HTML. This page provides a high-level overview of the compilation pipeline, the Treeless intermediate representation, and the backend interface.

For information about the Type Checking System that produces the internal representation consumed by the compilation system, see [Type Checking System](#2).

## Compilation System Architecture

All Agda backends implement the `Backend'` record type (defined in `src/full/Agda/Compiler/Backend.hs`), which the shared compiler driver uses to invoke lifecycle callbacks at three levels: the whole compilation run, each module, and each definition. The GHC and JavaScript backends compile through a shared `TTerm`-based treeless intermediate representation. The LaTeX and HTML backends produce rendered output from highlighting data rather than from compiled code.

| Backend | Entry Point | Output |
|---------|-------------|--------|
| GHC/Haskell | `ghcBackend` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-90]() | Haskell `.hs` files + native executable |
| JavaScript | `jsBackend` | `.js` / `.mjs` / `.amd.js` files |
| LaTeX | see page [LaTeX and HTML Backends](#4.4) | `.tex` files using `agda.sty` |
| HTML | see page [LaTeX and HTML Backends](#4.4) | `.html` files with syntax highlighting |

**Backend entry points and their relationship to the shared `TTerm` IR:**

```mermaid
graph TD
    InternalSyn["Agda.Syntax.Internal.Definition"] --> toTreeless["Agda.Compiler.ToTreeless.toTreeless"]
    toTreeless --> TTerm["Agda.Syntax.Treeless.TTerm"]

    TTerm --> ghcBackend["Agda.Compiler.MAlonzo.Compiler.ghcBackend"]
    TTerm --> jsBackend["Agda.Compiler.JS.Compiler.jsBackend"]

    InternalSyn --> LatexHTML["LaTeX/HTML Backends"]

    ghcBackend --> HaskellFiles[".hs files"]
    HaskellFiles --> GHC["GHC compiler"]
    GHC --> Exec["native executable"]

    jsBackend --> JSFiles[".js/.mjs files"]
    LatexHTML --> RenderedFiles[".tex/.html files"]
```

Sources:
- [src/full/Agda/Compiler/ToTreeless.hs:133-146]()
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()

## Compilation Pipeline

The compilation process transforms Agda's internal syntax into executable code through several stages:

**Compilation stages with key functions and types:**

```mermaid
flowchart LR
    subgraph "Type Checking"
        Internal["Agda.Syntax.Internal.Definition"]
    end

    subgraph "Treeless Conversion"
        Internal -- "getCompiledClauses" --> CC["Agda.TypeChecking.CompiledClause.CompiledClauses"]
        CC -- "casetreeTop" --> TTerm0["Agda.Syntax.Treeless.TTerm"]
        TTerm0 -- "runPipeline" --> TTerm1["Optimized TTerm"]
    end

    subgraph "Backend Code Generation"
        TTerm1 --> ghcCompileDef["Agda.Compiler.MAlonzo.Compiler.ghcCompileDef"]
        TTerm1 --> jsCompileDef["Agda.Compiler.JS.Compiler.jsCompileDef"]

        ghcCompileDef --> HaskellAST["Agda.Utils.Haskell.Syntax.Decl"]
        jsCompileDef --> JSAST["Agda.Compiler.JS.Syntax.Exp"]
    end
```

1.  **`getCompiledClauses`**: Retrieves the compiled case tree from a definition's clauses [src/full/Agda/Compiler/ToTreeless.hs:64-77]().
2.  **`casetreeTop`** (inside `ccToTreelessWith`): Converts `CompiledClauses` into the initial `TTerm` [src/full/Agda/Compiler/ToTreeless.hs:153-153]().
3.  **`runPipeline` / `compilerPipeline`**: Applies a sequence of optimization passes to the `TTerm` [src/full/Agda/Compiler/ToTreeless.hs:169-173]().
4.  **`ghcCompileDef` / `jsCompileDef`**: Each backend translates the optimized `TTerm` into its own AST [src/full/Agda/Compiler/MAlonzo/Compiler.hs:103-103]().
5.  **Post-module / post-compile hooks**: Assemble and write output files, then invoke GHC or verification tools [src/full/Agda/Compiler/MAlonzo/Compiler.hs:100-102]().

Sources:
- [src/full/Agda/Compiler/ToTreeless.hs:64-182]()
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()

## Backend Interface

All code-generating backends implement the `Backend'` record type, parameterised by five type variables. For details, see [GHC/Haskell Backend](#4.2) and [JavaScript Backend](#4.3).

```haskell
data Backend' flags env menv mod def
```

| Type Parameter | Role | GHC Implementation |
|---------------|------|--------------------|
| `flags` | Command-line flag record | `GHCFlags` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:112-124]() |
| `env` | Global compilation environment | `GHCEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:68-101]() |
| `menv` | Per-module environment | `GHCModuleEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:106-109]() |
| `mod` | Compiled module result | `GHCModule` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:204-205]() |
| `def` | Compiled definition result | `GHCDefinition` |

The compiler driver calls each backend's callbacks in a structured order, managing initialization, per-module checks, definition compilation, and finalization.

Sources:
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-108]()
- [src/full/Agda/Compiler/MAlonzo/Misc.hs:39-109]()

## Treeless Intermediate Representation

The Treeless IR (`TTerm`) is a simplified representation of Agda code intended for compiler backends. It replaces complex internal patterns with case expressions and removes type-checking-specific information. The `TTerm` data type defines the structure of this IR, including variables (`TVar`), primitives (`TPrim`), applications (`TApp`), lambdas (`TLam`), literals (`TLit`), constructors (`TCon`), let-bindings (`TLet`), and case expressions (`TCase`) [src/full/Agda/Syntax/Treeless.hs:81-105]().

The conversion to `TTerm` is handled by `toTreelessWith` [src/full/Agda/Compiler/ToTreeless.hs:133-146](), which takes a `CCConfig` [src/full/Agda/Compiler/ToTreeless.hs:112-112]() to configure the evaluation strategy and argument erasure. After initial conversion, a pipeline of compiler passes is applied, including optimizations such as argument erasure (`eraseTerms`), constant folding and rewriting (`simplifyTTerm`), and builtin translation [src/full/Agda/Compiler/Treeless/Erase.hs:70-76]() [src/full/Agda/Compiler/Treeless/Simplify.hs:92-99]().

For complete details on the AST constructors, compilation configuration, and optimization pipeline passes, see [Treeless Intermediate Representation](#4.1).

Sources:
- [src/full/Agda/Syntax/Treeless.hs:81-105]()
- [src/full/Agda/Compiler/ToTreeless.hs:112-146]()
- [src/full/Agda/Compiler/Treeless/Erase.hs:70-76]()
- [src/full/Agda/Compiler/Treeless/Simplify.hs:92-99]()

## GHC/Haskell Backend

The GHC backend translates optimized `TTerm` into Haskell source code via the MAlonzo compiler. It handles Agda's erasure, maps primitives to Haskell functions, and generates a `main` wrapper for executable modules. The `ghcBackend` is the entry point, configured by `GHCFlags` which define command-line options like `--compile` and `--ghc-strict` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-124]().

The backend uses `HaskellPragma`s (such as `COMPILE GHC`) to allow users to specify custom Haskell code or types for Agda definitions [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-54](). Primitive functions and built-in types are mapped to their Haskell equivalents in the MAlonzo runtime (`MAlonzo.RTE`), and `haskellType` ensures proper type compatibility for generated code [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:166-187]().

For complete details on command-line options (`GHCFlags`), module hooks, the `COMPILE GHC` pragma system, and the MAlonzo runtime environment, see [GHC/Haskell Backend](#4.2).

Sources:
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-124]()
- [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-54]()
- [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:166-187]()

## JavaScript Backend

The JavaScript backend translates Agda code to JavaScript, supporting multiple module systems (CommonJS, AMD, ES6). It uses Scott encoding for data types and provides a specialized runtime (`agda-rts.js`) to support Agda's execution semantics in JS target environments.

For complete details on `JSOptions`, AST generation, module styles, and verification features, see [JavaScript Backend](#4.3).

Sources:
- [src/full/Agda/Compiler/JS/Compiler.hs:95-119]()

## LaTeX and HTML Backends

The LaTeX and HTML backends are unique in that they do not use the Treeless IR. Instead, they process internal syntax and highlighting information to produce formatted documentation and syntax-highlighted code output.

For complete details on the `agda.sty` package, environments like `AgdaAlign`, QuickLaTeX mode, and HTML syntax highlighting, see [LaTeX and HTML Backends](#4.4).

Sources:
- [src/full/Agda/Compiler/Backend.hs:1-50]()

---

# Page: Treeless Intermediate Representation

# Treeless Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Compiler/ToTreeless.hs](src/full/Agda/Compiler/ToTreeless.hs)
- [src/full/Agda/Compiler/Treeless/Builtin.hs](src/full/Agda/Compiler/Treeless/Builtin.hs)
- [src/full/Agda/Compiler/Treeless/Compare.hs](src/full/Agda/Compiler/Treeless/Compare.hs)
- [src/full/Agda/Compiler/Treeless/EliminateDefaults.hs](src/full/Agda/Compiler/Treeless/EliminateDefaults.hs)
- [src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs](src/full/Agda/Compiler/Treeless/EliminateLiteralPatterns.hs)
- [src/full/Agda/Compiler/Treeless/Erase.hs](src/full/Agda/Compiler/Treeless/Erase.hs)
- [src/full/Agda/Compiler/Treeless/GuardsToPrims.hs](src/full/Agda/Compiler/Treeless/GuardsToPrims.hs)
- [src/full/Agda/Compiler/Treeless/NormalizeNames.hs](src/full/Agda/Compiler/Treeless/NormalizeNames.hs)
- [src/full/Agda/Compiler/Treeless/Pretty.hs](src/full/Agda/Compiler/Treeless/Pretty.hs)
- [src/full/Agda/Compiler/Treeless/Simplify.hs](src/full/Agda/Compiler/Treeless/Simplify.hs)
- [src/full/Agda/Compiler/Treeless/Subst.hs](src/full/Agda/Compiler/Treeless/Subst.hs)
- [src/full/Agda/Compiler/Treeless/Uncase.hs](src/full/Agda/Compiler/Treeless/Uncase.hs)
- [src/full/Agda/Compiler/Treeless/Unused.hs](src/full/Agda/Compiler/Treeless/Unused.hs)
- [src/full/Agda/Syntax/Treeless.hs](src/full/Agda/Syntax/Treeless.hs)
- [src/full/Agda/TypeChecking/CompiledClause.hs](src/full/Agda/TypeChecking/CompiledClause.hs)
- [src/full/Agda/TypeChecking/CompiledClause/Compile.hs](src/full/Agda/TypeChecking/CompiledClause/Compile.hs)
- [src/full/Agda/TypeChecking/CompiledClause/Match.hs](src/full/Agda/TypeChecking/CompiledClause/Match.hs)
- [src/full/Agda/TypeChecking/Patterns/Match.hs](src/full/Agda/TypeChecking/Patterns/Match.hs)
- [src/full/Agda/TypeChecking/Patterns/Match.hs-boot](src/full/Agda/TypeChecking/Patterns/Match.hs-boot)
- [src/full/Agda/TypeChecking/RecordPatterns.hs](src/full/Agda/TypeChecking/RecordPatterns.hs)
- [src/full/Agda/TypeChecking/Reduce/Fast.hs](src/full/Agda/TypeChecking/Reduce/Fast.hs)
- [test/Compiler/simple/CompileAsPattern.agda](test/Compiler/simple/CompileAsPattern.agda)
- [test/Compiler/simple/CompileAsPattern.out](test/Compiler/simple/CompileAsPattern.out)
- [test/Compiler/simple/CompileCatchAll.agda](test/Compiler/simple/CompileCatchAll.agda)
- [test/Compiler/simple/CompileCatchAll.out](test/Compiler/simple/CompileCatchAll.out)
- [test/Compiler/simple/EraseRefl.agda](test/Compiler/simple/EraseRefl.agda)
- [test/Compiler/simple/EraseRefl.out](test/Compiler/simple/EraseRefl.out)
- [test/Compiler/simple/IdentitySmashing.agda](test/Compiler/simple/IdentitySmashing.agda)
- [test/Compiler/simple/IdentitySmashing.out](test/Compiler/simple/IdentitySmashing.out)
- [test/Compiler/simple/UnusedArguments.out](test/Compiler/simple/UnusedArguments.out)
- [test/Compiler/simple/VecReverseIrr.agda](test/Compiler/simple/VecReverseIrr.agda)
- [test/Compiler/simple/VecReverseIrr.out](test/Compiler/simple/VecReverseIrr.out)
- [test/Compiler/simple/Word.agda](test/Compiler/simple/Word.agda)
- [test/Compiler/simple/Word.out](test/Compiler/simple/Word.out)
- [test/Fail/ShapeIrrelevantParameterNoBecauseOfRecursion.agda](test/Fail/ShapeIrrelevantParameterNoBecauseOfRecursion.agda)
- [test/Fail/ShapeIrrelevantParameterNoBecauseOfRecursion.err](test/Fail/ShapeIrrelevantParameterNoBecauseOfRecursion.err)
- [test/Succeed/Issue2128.agda](test/Succeed/Issue2128.agda)

</details>



## Purpose and Scope

The Treeless Intermediate Representation (Treeless IR) is Agda's low-level intermediate language used as input for compiler backends (such as the GHC and JavaScript backends) [src/full/Agda/Syntax/Treeless.hs:6-11](). It is more low-level than Agda's internal syntax and is not used for type checking [src/full/Agda/Syntax/Treeless.hs:6-7](). 

The compilation and translation pipeline proceeds in two primary stages:
1. **Internal Syntax to `CompiledClauses`**: Pattern matching clauses are compiled into a case tree (`CompiledClauses`), representing a tree of successive case splits on one variable at a time [src/full/Agda/TypeChecking/CompiledClause.hs:3-7](), [src/full/Agda/TypeChecking/CompiledClause/Compile.hs:53-65]().
2. **`CompiledClauses` to `TTerm`**: The case tree is translated into the `TTerm` expression language via `toTreeless` and `toTreelessWith` [src/full/Agda/Compiler/ToTreeless.hs:133-146](), and then passed through an optimization pipeline [src/full/Agda/Compiler/ToTreeless.hs:147-164]().

Sources: [src/full/Agda/Syntax/Treeless.hs:6-11](), [src/full/Agda/TypeChecking/CompiledClause.hs:3-7](), [src/full/Agda/TypeChecking/CompiledClause/Compile.hs:53-65](), [src/full/Agda/Compiler/ToTreeless.hs:133-164]()

---

## Core Data Structures

### `TTerm` (Treeless Term)

`TTerm` is the core expression type in the Treeless IR, using de Bruijn indices for local variables [src/full/Agda/Syntax/Treeless.hs:81-82]().

Title: TTerm Code Entity Space
```mermaid
graph TD
    TTerm["TTerm"]
    TTerm --> TVar["TVar Int"]
    TTerm --> TPrim["TPrim TPrim"]
    TTerm --> TDef["TDef QName"]
    TTerm --> TApp["TApp TTerm Args"]
    TTerm --> TLam["TLam TTerm"]
    TTerm --> TLit["TLit Literal"]
    TTerm --> TCon["TCon QName"]
    TTerm --> TLet["TLet Strictness TTerm TTerm"]
    TTerm --> TCase["TCase Int CaseInfo TTerm TAltList"]
    TTerm --> TUnit["TUnit"]
    TTerm --> TSort["TSort"]
    TTerm --> TErased["TErased"]
    TTerm --> TCoerce["TCoerce TTerm"]
    TTerm --> TError["TError TError"]

    TPrim --> PAdd["PAdd / PAdd64"]
    TPrim --> PSub["PSub / PSub64"]
    TPrim --> PSeq["PSeq"]
    TPrim --> PITo64["PITo64 / P64ToI"]
```

| Constructor | Description |
| :--- | :--- |
| `TVar Int` | Variable reference via de Bruijn index [src/full/Agda/Syntax/Treeless.hs:82](). |
| `TPrim TPrim` | Compiler primitive operation (arithmetic, equality, seq, conversions) [src/full/Agda/Syntax/Treeless.hs:83,118-134](). |
| `TDef QName` | Reference to a defined function or constant [src/full/Agda/Syntax/Treeless.hs:84](). |
| `TApp TTerm Args` | Term application [src/full/Agda/Syntax/Treeless.hs:85](). |
| `TLam TTerm` | Lambda abstraction [src/full/Agda/Syntax/Treeless.hs:86](). |
| `TLit Literal` | Literal values (Nat, Word64, Float, String, Char) [src/full/Agda/Syntax/Treeless.hs:87](). |
| `TCon QName` | Data or record constructor reference [src/full/Agda/Syntax/Treeless.hs:88](). |
| `TLet Strictness TTerm TTerm` | Non-recursive strict or non-strict local binding [src/full/Agda/Syntax/Treeless.hs:89-94](). |
| `TCase Int CaseInfo TTerm [TAlt]` | Case expression matching on a variable index with case info, default term, and alternatives [src/full/Agda/Syntax/Treeless.hs:95-99](). |
| `TUnit` | Unit value, used for levels [src/full/Agda/Syntax/Treeless.hs:100](). |
| `TSort` | Represents a sort [src/full/Agda/Syntax/Treeless.hs:101](). |
| `TErased` | Placeholder for erased or computationally irrelevant terms [src/full/Agda/Syntax/Treeless.hs:102](). |
| `TCoerce TTerm` | Coercion node used by the GHC backend [src/full/Agda/Syntax/Treeless.hs:103](). |
| `TError TError` | Runtime error node [src/full/Agda/Syntax/Treeless.hs:104-105](). |

Sources: [src/full/Agda/Syntax/Treeless.hs:81-134]()

### Case Trees (`CompiledClauses`)

Pattern matching clauses are compiled into `CompiledClauses` case trees during type checking [src/full/Agda/TypeChecking/CompiledClause.hs:3-7]().

Title: CompiledClauses Code Entity Space
```mermaid
graph TD
    CC["CompiledClauses' a"]
    CC --> Case["Case (Arg Int) (Case (CompiledClauses' a))"]
    CC --> Done["Done_ (CCDone a)"]
    CC --> Fail["Fail [Arg ArgName]"]

    Case --> Branches["Branches c"]
    Branches --> projPatterns["projPatterns: Bool"]
    Branches --> conBranches["conBranches: Map QName (WithArity c)"]
    Branches --> etaBranch["etaBranch: Maybe (ConHead, WithArity c)"]
    Branches --> litBranches["litBranches: Map Literal c"]
    Branches --> catchallBranch["catchallBranch: Maybe c"]
    Branches --> fallThrough["fallThrough: Maybe Bool"]
    Branches --> lazyMatch["lazyMatch: Bool"]
```

* **`Case (Arg Int) (Case c)`**: Represents a match on the $n$-th argument with associated branches [src/full/Agda/TypeChecking/CompiledClause.hs:67-71]().
* **`Done_ (CCDone a)`**: Leaf node containing the clause number, recursive flag, bound variables, and body `a` [src/full/Agda/TypeChecking/CompiledClause.hs:72,87-93]().
* **`Fail`**: Represents an absurd or impossible match branch [src/full/Agda/TypeChecking/CompiledClause.hs:73-75]().
* **`Branches`**: Contains maps for constructors (`conBranches`), literals (`litBranches`), optional catch-all branches (`catchallBranch`), and eta-expansion info (`etaBranch`) [src/full/Agda/TypeChecking/CompiledClause.hs:40-59]().

Sources: [src/full/Agda/TypeChecking/CompiledClause.hs:35-93]()

---

## Conversion to Treeless IR

### Entry Points: `toTreeless` and `toTreelessWith`

The main entry point for obtaining treeless terms from a defined name (`QName`) is `toTreeless` (or `toTreelessWith` parametrized by `CCConfig`) [src/full/Agda/Compiler/ToTreeless.hs:4-14,133-145]().

Title: Treeless Conversion Data Flow
```mermaid
flowchart TD
    QName["QName"] --> getCompiledClauses["getCompiledClauses"]
    getCompiledClauses --> CC["CompiledClauses"]
    CC --> casetreeTop["casetreeTop"]
    casetreeTop --> RawTTerm["TTerm (Raw)"]
    RawTTerm --> runPipeline["runPipeline"]
    runPipeline --> OptimizedTTerm["TTerm (Optimized)"]
    OptimizedTTerm --> setTreeless["setTreeless"]
```

1. **`getCompiledClauses`**: Fetches the function definition, determines whether record pattern translation should run, and compiles clauses via `CC.compileClauses'` [src/full/Agda/Compiler/ToTreeless.hs:64-77]().
2. **`ccToTreelessWith`**: Converts compiled clauses to a raw `TTerm` via `casetreeTop`, runs the optimization pipeline via `runPipeline`, performs argument usage analysis, and caches the result [src/full/Agda/Compiler/ToTreeless.hs:147-164]().

Sources: [src/full/Agda/Compiler/ToTreeless.hs:64-77](), [src/full/Agda/Compiler/ToTreeless.hs:133-164]()

### `CCConfig` and Environment

`CCConfig` is a type synonym grouping the configuration parameters required for treeless generation [src/full/Agda/Compiler/ToTreeless.hs:112]():
* `EvaluationStrategy`: Specifies whether evaluation is `LazyEvaluation` or `EagerEvaluation` [src/full/Agda/Syntax/Treeless.hs:53-60]().
* `CCSubst`: Controls whether unused arguments are erased (`EraseUnused` or `IgnoreUnused`) [src/full/Agda/Compiler/ToTreeless.hs:95]().
* `BuildPipeline`: Determines the sequence of compiler optimization passes [src/full/Agda/Compiler/ToTreeless.hs:80-84]().

Sources: [src/full/Agda/Compiler/ToTreeless.hs:80-112](), [src/full/Agda/Syntax/Treeless.hs:53-60]()

---

## Optimization Pipeline

The compiler pipeline (`compilerPipeline`) runs a sequence of `CompilerPass` passes over the generated `TTerm` [src/full/Agda/Compiler/ToTreeless.hs:86-92,169-174]().

Title: Treeless Optimization Pipeline
```mermaid
graph TD
    Start["TTerm (Converted)"] --> P1["translateBuiltins"]
    P1 --> P2["simplifyTTerm"]
    P2 --> P3["eraseTerms"]
    P3 --> P4["eliminateLiteralPatterns"]
    P4 --> P5["NPlusK Optimization"]
    P5 --> P6["stripUnusedArguments"]
    P6 --> End["TTerm (Final)"]
```

### Key Optimization Passes

1. **Builtin Translation (`translateBuiltins`)**: Translates Agda built-in datatypes (`Nat`, `Positive`, `NegSuc`) and built-in operations into primitive operations (`TPrim`) and integer guards [src/full/Agda/Compiler/Treeless/Builtin.hs:21-179]().
2. **Simplification (`simplifyTTerm`)**: Applies constant folding, unchaining of cases, and arithmetic reduction [src/full/Agda/Compiler/Treeless/Simplify.hs:3-163]().
3. **Erasure (`eraseTerms`)**: Removes computationally irrelevant and proof-irrelevant arguments and prunes unreachable branches based on type information [src/full/Agda/Compiler/Treeless/Erase.hs:70-194]().
4. **Literal Pattern Elimination (`eliminateLiteralPatterns`)**: Converts literal patterns into primitive comparisons and conditional branches.
5. **NPlusK Optimization**: Integrated into `simplifyTTerm`, this pass handles `n + k` patterns by rewriting them using guards and subtraction [src/full/Agda/Compiler/Treeless/Builtin.hs:135-178](), [src/full/Agda/Compiler/Treeless/Simplify.hs:126-156]().
6. **Unused Argument Stripping**: When `EraseUnused` is enabled, unused arguments identified by argument usage analysis are stripped from function definitions [src/full/Agda/Compiler/ToTreeless.hs:156-160]().

Sources: [src/full/Agda/Compiler/ToTreeless.hs:147-164](), [src/full/Agda/Compiler/Treeless/Builtin.hs:21-179](), [src/full/Agda/Compiler/Treeless/Simplify.hs:3-163](), [src/full/Agda/Compiler/Treeless/Erase.hs:70-194]()

---

# Page: GHC/Haskell Backend

# GHC/Haskell Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/release-notes/2.7.0.md](doc/release-notes/2.7.0.md)
- [doc/user-manual/GUILib.hs](doc/user-manual/GUILib.hs)
- [doc/user-manual/language/cubical-compatible.rst](doc/user-manual/language/cubical-compatible.rst)
- [doc/user-manual/language/foreign-function-interface.lagda.rst](doc/user-manual/language/foreign-function-interface.lagda.rst)
- [doc/user-manual/language/function-definitions.lagda.rst](doc/user-manual/language/function-definitions.lagda.rst)
- [doc/user-manual/language/pattern-synonyms.lagda.rst](doc/user-manual/language/pattern-synonyms.lagda.rst)
- [doc/user-manual/language/positivity-checking.lagda.rst](doc/user-manual/language/positivity-checking.lagda.rst)
- [doc/user-manual/language/pragmas.lagda.rst](doc/user-manual/language/pragmas.lagda.rst)
- [doc/user-manual/language/termination-checking.lagda.rst](doc/user-manual/language/termination-checking.lagda.rst)
- [doc/user-manual/language/without-k.lagda.rst](doc/user-manual/language/without-k.lagda.rst)
- [src/data/MAlonzo/src/MAlonzo/RTE.hs](src/data/MAlonzo/src/MAlonzo/RTE.hs)
- [src/data/MAlonzo/src/MAlonzo/RTE/Float.hs](src/data/MAlonzo/src/MAlonzo/RTE/Float.hs)
- [src/full/Agda/Compiler/MAlonzo/Compiler.hs](src/full/Agda/Compiler/MAlonzo/Compiler.hs)
- [src/full/Agda/Compiler/MAlonzo/Encode.hs](src/full/Agda/Compiler/MAlonzo/Encode.hs)
- [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs](src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs)
- [src/full/Agda/Compiler/MAlonzo/Misc.hs](src/full/Agda/Compiler/MAlonzo/Misc.hs)
- [src/full/Agda/Compiler/MAlonzo/Pragmas.hs](src/full/Agda/Compiler/MAlonzo/Pragmas.hs)
- [src/full/Agda/Compiler/MAlonzo/Pretty.hs](src/full/Agda/Compiler/MAlonzo/Pretty.hs)
- [src/full/Agda/Compiler/MAlonzo/Primitives.hs](src/full/Agda/Compiler/MAlonzo/Primitives.hs)
- [src/full/Agda/Termination/CutOff.hs](src/full/Agda/Termination/CutOff.hs)
- [src/full/Agda/Utils/Haskell/Syntax.hs](src/full/Agda/Utils/Haskell/Syntax.hs)
- [test/Compiler/simple/Issue2712.options](test/Compiler/simple/Issue2712.options)
- [test/Compiler/simple/Issue8639.agda](test/Compiler/simple/Issue8639.agda)
- [test/Compiler/simple/Issue8639.out](test/Compiler/simple/Issue8639.out)

</details>



## Purpose and Scope

This page documents the GHC backend (also called MAlonzo), which compiles Agda programs to Haskell source and optionally invokes GHC to produce native executables. It covers the backend's lifecycle hooks, command-line options, code generation logic, the `COMPILE GHC` pragma system, primitive mappings, and the MAlonzo runtime environment.

The backend consumes treeless terms produced by the IR described in [4.1](). For the general `Backend` interface that this backend implements, see [4](). For other backends, see the JavaScript backend [4.3]() and the LaTeX/HTML backend [4.4]().

All implementation files are under `src/full/Agda/Compiler/MAlonzo/`. Runtime support modules live in `src/data/MAlonzo/`.

Sources: [src/full/Agda/Compiler/MAlonzo/Compiler.hs:1-108]()

---

## Architecture Overview

The backend follows the standard `Backend'` lifecycle [src/full/Agda/Compiler/MAlonzo/Compiler.hs:92-108](). All generated Haskell modules are placed in the `MAlonzo.Code.*` namespace.

Title: Compilation Pipeline Flow
```mermaid
flowchart TD
    SRC["AgdaInternalSyntax"] --> PRE["ghcPreCompile"]
    PRE --> MOD["ghcPreModule"]
    MOD --> DEF["ghcCompileDef"]
    DEF --> POST["ghcPostModule"]
    POST --> MOD
    POST --> POSTC["ghcPostCompile"]
    POSTC --> BIN["NativeExecutable"]
```

Sources: [src/full/Agda/Compiler/MAlonzo/Compiler.hs:87-108]()

---

## Backend Entry Point

`ghcBackend :: Backend` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-90]() is the value registered with the compilation system. It wraps `ghcBackend'`, which is a fully-populated `Backend'` record [src/full/Agda/Compiler/MAlonzo/Compiler.hs:92-108]() with the type:

```haskell
Backend' GHCFlags GHCEnv GHCModuleEnv GHCModule GHCDefinition
```

The five type parameters thread through the lifecycle:

| Position | Type | Produced by |
|---|---|---|
| `options` | `GHCFlags` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:112-125]() | Command-line parsing |
| `env` | `GHCEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:68-101]() | `ghcPreCompile` |
| `menv` | `GHCModuleEnv` [src/full/Agda/Compiler/MAlonzo/Misc.hs:106-110]() | `ghcPreModule` |
| `mod` | `GHCModule` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:204-216]() | `ghcPostModule` |
| `def` | `GHCDefinition` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:218-226]() | `ghcCompileDef` |

`ghcInvocationStrings :: [String]` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:181-182]() exports `["-c", "--compile", "--ghc"]` for use by the CLI dispatcher to identify when this backend is requested.

Sources: [src/full/Agda/Compiler/MAlonzo/Compiler.hs:89-188](), [src/full/Agda/Compiler/MAlonzo/Misc.hs:68-110]()

---

## Command-Line Options

### `GHCFlags`

`GHCFlags` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:112-125]() holds raw options from the command line:

| Field | Flag | Default | Effect |
|---|---|---|---|
| `flagGhcCompile` | `-c`, `--compile`, `--ghc` | `False` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:131]() | Enable the backend |
| `flagGhcCallGhc` | `--ghc-dont-call-ghc` (negates) | `True` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:132]() | Invoke GHC after generating `.hs` files |
| `flagGhcBin` | `--with-compiler PATH` | `Nothing` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:133]() | Use a specific GHC binary |
| `flagGhcFlags` | `--ghc-flag FLAG` | `[]` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:134]() | Extra flags forwarded to GHC |
| `flagGhcStrictData` | `--ghc-strict-data` | `False` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:135]() | Make inductive constructors strict |
| `flagGhcStrict` | `--ghc-strict` | `False` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:136]() | Make all functions strict (implies `--ghc-strict-data`) [src/full/Agda/Compiler/MAlonzo/Compiler.hs:169-171]() |
| `flagGhcTrace` | `--ghc-trace` | `False` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:137]() | Instrument each function with `Debug.Trace.trace` |

### `GHCOptions`

`GHCOptions` [src/full/Agda/Compiler/MAlonzo/Misc.hs:51-63]() is derived from `GHCFlags` during `ghcPreCompile`. It replaces `flagGhcBin = Nothing` with `"ghc"` as a default and adds the resolved compilation directory.

Sources: [src/full/Agda/Compiler/MAlonzo/Compiler.hs:112-178](), [src/full/Agda/Compiler/MAlonzo/Misc.hs:51-63]()

---

Title: Environment Type Relationships
```mermaid
flowchart TD
    GHCFlags["GHCFlags"] --> GHCOptions["GHCOptions"]
    GHCOptions --> GHCEnv["GHCEnv"]
    HsModuleEnv["HsModuleEnv"] --> GHCModuleEnv["GHCModuleEnv"]
    GHCEnv --> GHCModuleEnv
    GHCModuleEnv --> HsCompileM["HsCompileM"]
    GHCModuleEnv --> GHCModule["GHCModule"]
    HsCompileM --> GHCDefinition["GHCDefinition"]
    GHCDefinition --> GHCModule
```

Sources: [src/full/Agda/Compiler/MAlonzo/Misc.hs:39-149](), [src/full/Agda/Compiler/MAlonzo/Compiler.hs:191-224]()

---

## Code Generation

### Definition Dispatch

`definition` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:545-786]() is the central dispatch for a single Agda definition, inspecting `theDef` and attached `HaskellPragma` values.

Title: Definition Dispatch Tree
```mermaid
flowchart TD
    D["definition"] --> IRR["UnusableModality"]
    D --> HSDEFN["HsDefnPragma"]
    D --> BOOL["BuiltinBool"]
    D --> LIST["BuiltinList"]
    D --> MAYBE["BuiltinMaybe"]
    D --> FUN["FunctionDef"]
    D --> DTDATA["DatatypeWithHsData"]
    D --> REC["RecordDef"]
```

Sources: [src/full/Agda/Compiler/MAlonzo/Compiler.hs:545-786]()

### Main Function Detection

`asMainFunctionDef` [src/full/Agda/Compiler/MAlonzo/Primitives.hs:42-59]() identifies a definition as a candidate `main` if its concrete name is `"main"` and its `theDef` is `Axiom` or a non-projection `Function`. `checkTypeOfMain'` [src/full/Agda/Compiler/MAlonzo/Primitives.hs:74-85]() verifies the type is `IO a` and generates the wrapper binding.

Sources: [src/full/Agda/Compiler/MAlonzo/Primitives.hs:33-85]()

---

## COMPILE GHC Pragma System

`COMPILE GHC` pragmas attach Haskell code or type mappings to individual Agda definitions, parsed via `getHaskellPragma` [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:73-78]() and represented by `HaskellPragma` [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-53]().

| Variant | Source Syntax | Effect |
|---|---|---|
| `HsDefn r code` | `{-# COMPILE GHC f = 0 #-}` | Replace `f`'s body with inline code [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:45]() |
| `HsType r ty` | `{-# COMPILE GHC T = type 0 #-}` | Emit a type synonym [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:47]() |
| `HsData r ty cons` | `{-# COMPILE GHC D = data D (C1) #-}` | Map to existing Haskell data type [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:49]() |
| `HsExport r name` | `{-# COMPILE GHC f as g #-}` | Export under Haskell name `g` [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:51]() |

Sources: [src/full/Agda/Compiler/MAlonzo/Pragmas.hs:44-78]()

---

## Primitive Function Mapping

`primBody` [src/full/Agda/Compiler/MAlonzo/Primitives.hs:169-190]() returns a Haskell expression string for each known `PrimitiveId`. `treelessPrimName` [src/full/Agda/Compiler/MAlonzo/Primitives.hs:138-166]() maps `TPrim` operators to RTE names.

Sources: [src/full/Agda/Compiler/MAlonzo/Primitives.hs:123-310]()

---

## Haskell Type Translation

`haskellType` [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:166-188]() computes the Haskell type of a compiled name. Erased arguments map to `()` [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:128-134]().

Sources: [src/full/Agda/Compiler/MAlonzo/HaskellTypes.hs:41-200]()

---

## MAlonzo Runtime Environment

The RTE provides foundational modules such as `MAlonzo.RTE` [src/data/MAlonzo/src/MAlonzo/RTE.hs:1-121]() (`AgdaAny`, `coe`, `erased`) and `MAlonzo.RTE.Float`.

Sources: [src/data/MAlonzo/src/MAlonzo/RTE.hs:1-121]()

---

## Name Encoding

`encodeString` [src/full/Agda/Compiler/MAlonzo/Misc.hs:206-210]() converts name strings and `NameKind` values into valid Haskell identifiers.

Title: Name Encoding Flow
```mermaid
flowchart LR
    QName["QName"] --> unqhname["unqhname"]
    unqhname --> encodeString["encodeString"]
    encodeString --> HSName["HS.Name"]
    TopLevelModuleName["TopLevelModuleName"] --> mazMod["mazMod"]
    mazMod --> encodeModuleName["encodeModuleName"]
    encodeModuleName --> HSModName["HS.ModuleName"]
    QName --> xqual["xqual"]
    xqual --> HSQName["HS.QName"]
    xqual --> HsCompileState["HsCompileState"]
```

Sources: [src/full/Agda/Compiler/MAlonzo/Misc.hs:176-290]()

---

## Haskell AST

The backend uses a simplified Haskell AST defined in `Agda.Utils.Haskell.Syntax` [src/full/Agda/Utils/Haskell/Syntax.hs:1-131]() and rendered via `Agda.Compiler.MAlonzo.Pretty` [src/full/Agda/Compiler/MAlonzo/Pretty.hs:21-197]().

Sources: [src/full/Agda/Utils/Haskell/Syntax.hs:1-131](), [src/full/Agda/Compiler/MAlonzo/Pretty.hs:21-197]()

---

# Page: JavaScript Backend

# JavaScript Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/JS/agda-rts.js](src/data/JS/agda-rts.js)
- [src/full/Agda/Compiler/JS/Compiler.hs](src/full/Agda/Compiler/JS/Compiler.hs)
- [src/full/Agda/Compiler/JS/Pretty.hs](src/full/Agda/Compiler/JS/Pretty.hs)
- [src/full/Agda/Compiler/JS/Substitution.hs](src/full/Agda/Compiler/JS/Substitution.hs)
- [src/full/Agda/Compiler/JS/Syntax.hs](src/full/Agda/Compiler/JS/Syntax.hs)
- [src/full/Agda/Utils/List1.hs](src/full/Agda/Utils/List1.hs)
- [test/Common/Bool.agda](test/Common/Bool.agda)
- [test/Common/Char.agda](test/Common/Char.agda)
- [test/Common/Coinduction.agda](test/Common/Coinduction.agda)
- [test/Common/Equality.agda](test/Common/Equality.agda)
- [test/Common/Float.agda](test/Common/Float.agda)
- [test/Common/IO.agda](test/Common/IO.agda)
- [test/Common/Integer.agda](test/Common/Integer.agda)
- [test/Common/List.agda](test/Common/List.agda)
- [test/Common/MAlonzo.agda](test/Common/MAlonzo.agda)
- [test/Common/Nat.agda](test/Common/Nat.agda)
- [test/Common/String.agda](test/Common/String.agda)
- [test/Common/Unit.agda](test/Common/Unit.agda)
- [test/Compiler/Tests.hs](test/Compiler/Tests.hs)
- [test/Compiler/simple/BuiltinInt.agda](test/Compiler/simple/BuiltinInt.agda)
- [test/Compiler/simple/BuiltinInt.out](test/Compiler/simple/BuiltinInt.out)
- [test/Compiler/simple/CompilingCoinduction.agda](test/Compiler/simple/CompilingCoinduction.agda)
- [test/Compiler/simple/FFI.agda](test/Compiler/simple/FFI.agda)
- [test/Compiler/simple/FFI.options](test/Compiler/simple/FFI.options)
- [test/Compiler/simple/Floats.agda](test/Compiler/simple/Floats.agda)
- [test/Compiler/simple/Floats.out](test/Compiler/simple/Floats.out)
- [test/Compiler/simple/Issue7531.agda](test/Compiler/simple/Issue7531.agda)
- [test/Compiler/simple/Issue7531.out](test/Compiler/simple/Issue7531.out)
- [test/Fail/Tests.hs](test/Fail/Tests.hs)
- [test/Fail/customised/Issue4671.agda](test/Fail/customised/Issue4671.agda)
- [test/Fail/customised/Issue4671.err.case-insensitive](test/Fail/customised/Issue4671.err.case-insensitive)
- [test/Fail/customised/NestedProjectRoots.err](test/Fail/customised/NestedProjectRoots.err)
- [test/Internal/Utils/BiMap.hs](test/Internal/Utils/BiMap.hs)
- [test/LaTeXAndHTML/Tests.hs](test/LaTeXAndHTML/Tests.hs)
- [test/Main.hs](test/Main.hs)
- [test/Succeed/Tests.hs](test/Succeed/Tests.hs)
- [test/Utils.hs](test/Utils.hs)

</details>



The purpose of this page is to document the JavaScript backend in Agda (`jsBackend`), detailing its architecture, configuration options via `JSOptions` [src/full/Agda/Compiler/JS/Compiler.hs:121-130](), the three module styles (`JSES6`, `JSCJS`, `JSAMD`) [src/full/Agda/Compiler/JS/Pretty.hs:39-40](), the custom JavaScript AST (`Exp`, `Module`, `Export`) [src/full/Agda/Compiler/JS/Syntax.hs:18-76](), Scott encoding of datatypes, the `agda-rts.js` runtime system [src/data/JS/agda-rts.js:1-19](), and the compiler testing framework [test/Compiler/Tests.hs:48-51]().

## Architecture Overview and Entry Point

The JavaScript compilation subsystem bridges Agda's internal Treeless IR into executable ECMAScript. The main compiler entry point is `jsBackend` defined in `Agda.Compiler.JS.Compiler`, which wraps `jsBackend'` using Agda's `Backend` interface [src/full/Agda/Compiler/JS/Compiler.hs:93-117]().

```mermaid
flowchart TD
    NaturalLanguageSpace["Agda JavaScript Compiler Pipeline"] --> CodeEntitySpace["Agda.Compiler.JS.Compiler:jsBackend"]
    CodeEntitySpace --> BackendRecord["Agda.Compiler.JS.Compiler:jsBackend'"]
    BackendRecord --> PreCompile["Agda.Compiler.JS.Compiler:jsPreCompile"]
    BackendRecord --> CompileDef["Agda.Compiler.JS.Compiler:jsCompileDef"]
    BackendRecord --> PostModule["Agda.Compiler.JS.Compiler:jsPostModule"]
    CompileDef --> TreelessIR["Agda.Compiler.ToTreeless"]
    TreelessIR --> SyntaxAST["Agda.Compiler.JS.Syntax:Exp"]
    SyntaxAST --> PrettyPrint["Agda.Compiler.JS.Pretty:pretty"]
```
Sources:
- [src/full/Agda/Compiler/JS/Compiler.hs:93-117]()

## Options and Configuration (`JSOptions`)

User configuration for the JavaScript backend is captured in the `JSOptions` record structure [src/full/Agda/Compiler/JS/Compiler.hs:121-130](), initialized by `defaultJSOptions` [src/full/Agda/Compiler/JS/Compiler.hs:136-143](), and populated via command line flags defined in `jsCommandLineFlags` [src/full/Agda/Compiler/JS/Compiler.hs:145-164]().

```mermaid
flowchart LR
    CommandLine["Command Line Flags"] -->|"--js"| JSOpts["Agda.Compiler.JS.Compiler:JSOptions"]
    CommandLine -->|"--js-optimize"| JSOpts
    CommandLine -->|"--js-minify"| JSOpts
    CommandLine -->|"--js-verify"| JSOpts
    CommandLine -->|"--js-es6 / --js-cjs / --js-amd"| JSOpts
    JSOpts --> BackendExecution["Agda.Compiler.JS.Compiler:jsBackend'"]
```
Sources:
- [src/full/Agda/Compiler/JS/Compiler.hs:121-164]()

## The JavaScript Abstract Syntax Tree (`Agda.Compiler.JS.Syntax`)

Agda represents JavaScript expressions and modules using an untyped lambda calculus AST with records and explicit self-binding for recursive definitions, defined in `Agda.Compiler.JS.Syntax` [src/full/Agda/Compiler/JS/Syntax.hs:15-76]().

```mermaid
classDiagram
    class Exp {
        +Self
        +Local LocalId
        +Global GlobalId
        +Undefined
        +Null
        +String Text
        +Integer Integer
        +Lambda Nat Exp
        +Object Map~MemberId, Exp~
        +Array [Exp]
        +Apply Exp [Exp]
        +Lookup Exp MemberId
        +If Exp Exp Exp
        +BinOp Exp String Exp
        +PlainJS String
    }
    class Module {
        +modName GlobalId
        +imports [GlobalId]
        +exports [Export]
        +callMain Maybe Exp
    }
    class Export {
        +expName JSQName
        +defn Exp
    }
    Module --> Export : contains
    Export --> Exp : contains
```
Sources:
- [src/full/Agda/Compiler/JS/Syntax.hs:18-76]()

## Compilation Pipeline and Scott Encoding

Definitions are compiled via `jsCompileDef` and `definition'` in `Agda.Compiler.JS.Compiler` [src/full/Agda/Compiler/JS/Compiler.hs:392-508](). Datatypes and constructors are translated using Scott encoding, where constructors are represented as curried lambdas that receive continuation callbacks [src/full/Agda/Compiler/JS/Compiler.hs:489-508](). Case analysis uses object lookup tables corresponding to the constructors [src/full/Agda/Compiler/JS/Compiler.hs:598-615]().

```mermaid
flowchart TD
    NaturalLanguageSpace["Agda Definition Compilation"] --> CodeEntitySpace["Agda.Compiler.JS.Compiler:jsCompileDef"]
    CodeEntitySpace --> DefDispatcher["Agda.Compiler.JS.Compiler:definition'"]
    DefDispatcher -->|"Function"| TreelessTrans["Agda.Compiler.ToTreeless:toTreeless"]
    TreelessTrans --> TermCompiler["Agda.Compiler.JS.Compiler:compileTerm"]
    DefDispatcher -->|"Constructor"| ScottEnc["Scott Encoding Lambda Generator"]
    DefDispatcher -->|"Primitive"| RuntimePrim["agda-rts.js Primitive Mapping"]
```
Sources:
- [src/full/Agda/Compiler/JS/Compiler.hs:392-508]()
- [src/full/Agda/Compiler/JS/Compiler.hs:598-615]()

## Module Styles and Pretty Printing (`Agda.Compiler.JS.Pretty`)

The pretty-printer `Agda.Compiler.JS.Pretty` renders `Exp`, `Export`, and `Module` structures into text [src/full/Agda/Compiler/JS/Pretty.hs:42-216](). It supports three distinct module styles via `JSModuleStyle` [src/full/Agda/Compiler/JS/Pretty.hs:39-40]():

| `JSModuleStyle` | Description | Import Strategy | Export Strategy |
|---|---|---|---|
| `JSES6` | ES6 modules (recommended) | `import X from "./M.mjs"` | `export default exports` |
| `JSCJS` | CommonJS (default, deprecated) | `var X = require("M")` | `exports["k"] = v` |
| `JSAMD` | AMD modules (deprecated) | `define(['agda-rts', ...], ...)` | `return exports` |

Sources:
- [src/full/Agda/Compiler/JS/Pretty.hs:39-216]()

## Runtime Support System (`agda-rts.js`)

Primitive operations that cannot be directly mapped to inline JavaScript expressions rely on the runtime library located at `src/data/JS/agda-rts.js` [src/data/JS/agda-rts.js:1-19](). It exports uncurried (`uprim...`) and curried primitive operations for integers, word64s, floating-point numbers, and strings.

```mermaid
flowchart LR
    Subsystem["Agda Compiled Code"] --> RTS["src/data/JS/agda-rts.js"]
    RTS --> Integers["BigInt Arithmetic"]
    RTS --> Words["Word64 Operations"]
    RTS --> Floats["Float Math & Decoding"]
```
Sources:
- [src/data/JS/agda-rts.js:1-219]()

## Compiler Test Framework (`Compiler.Tests`)

JavaScript compilation output is validated through the test suite defined in `test/Compiler/Tests.hs` [test/Compiler/Tests.hs:41-51](). The test runner checks generated code against golden files by invoking the `node` interpreter when available [test/Compiler/Tests.hs:134-152]().

Sources:
- [test/Compiler/Tests.hs:41-152]()

---

# Page: LaTeX and HTML Backends

# LaTeX and HTML Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/tools/literate-programming.rst](doc/user-manual/tools/literate-programming.rst)
- [src/full/Agda/Interaction/Highlighting/Dot.hs](src/full/Agda/Interaction/Highlighting/Dot.hs)
- [src/full/Agda/Interaction/Highlighting/Dot/Backend.hs](src/full/Agda/Interaction/Highlighting/Dot/Backend.hs)
- [src/full/Agda/Interaction/Highlighting/Dot/Base.hs](src/full/Agda/Interaction/Highlighting/Dot/Base.hs)
- [src/full/Agda/Interaction/Highlighting/HTML.hs](src/full/Agda/Interaction/Highlighting/HTML.hs)
- [src/full/Agda/Interaction/Highlighting/HTML/Backend.hs](src/full/Agda/Interaction/Highlighting/HTML/Backend.hs)
- [src/full/Agda/Interaction/Highlighting/HTML/Base.hs](src/full/Agda/Interaction/Highlighting/HTML/Base.hs)
- [src/full/Agda/Interaction/Highlighting/LaTeX.hs](src/full/Agda/Interaction/Highlighting/LaTeX.hs)
- [src/full/Agda/Interaction/Highlighting/LaTeX/Backend.hs](src/full/Agda/Interaction/Highlighting/LaTeX/Backend.hs)
- [src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs](src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs)
- [src/full/Agda/Syntax/Parser/LookAhead.hs](src/full/Agda/Syntax/Parser/LookAhead.hs)
- [src/full/Agda/Syntax/Parser/StringLiterals.hs](src/full/Agda/Syntax/Parser/StringLiterals.hs)
- [test/Internal/Helpers.hs](test/Internal/Helpers.hs)
- [test/Internal/Interaction/Highlighting/Precise.hs](test/Internal/Interaction/Highlighting/Precise.hs)
- [test/Internal/Interaction/Library.hs](test/Internal/Interaction/Library.hs)
- [test/Internal/Termination/CallMatrix.hs](test/Internal/Termination/CallMatrix.hs)
- [test/Internal/TypeChecking/Free.hs](test/Internal/TypeChecking/Free.hs)
- [test/Internal/TypeChecking/Free/Lazy.hs](test/Internal/TypeChecking/Free/Lazy.hs)
- [test/LaTeXAndHTML/succeed/Indenting.quick.tex](test/LaTeXAndHTML/succeed/Indenting.quick.tex)
- [test/LaTeXAndHTML/succeed/Indenting.tex](test/LaTeXAndHTML/succeed/Indenting.tex)
- [test/LaTeXAndHTML/succeed/Indenting2.quick.tex](test/LaTeXAndHTML/succeed/Indenting2.quick.tex)
- [test/LaTeXAndHTML/succeed/Indenting2.tex](test/LaTeXAndHTML/succeed/Indenting2.tex)
- [test/LaTeXAndHTML/succeed/Indenting4.tex](test/LaTeXAndHTML/succeed/Indenting4.tex)
- [test/LaTeXAndHTML/succeed/InfixDeclaration.html](test/LaTeXAndHTML/succeed/InfixDeclaration.html)
- [test/LaTeXAndHTML/succeed/InfixDeclaration.lagda](test/LaTeXAndHTML/succeed/InfixDeclaration.lagda)
- [test/LaTeXAndHTML/succeed/InfixDeclaration.quick.tex](test/LaTeXAndHTML/succeed/InfixDeclaration.quick.tex)
- [test/LaTeXAndHTML/succeed/InfixDeclaration.tex](test/LaTeXAndHTML/succeed/InfixDeclaration.tex)
- [test/LaTeXAndHTML/succeed/Issue1062.compile](test/LaTeXAndHTML/succeed/Issue1062.compile)
- [test/LaTeXAndHTML/succeed/Issue1062.html](test/LaTeXAndHTML/succeed/Issue1062.html)
- [test/LaTeXAndHTML/succeed/Issue1062.lagda](test/LaTeXAndHTML/succeed/Issue1062.lagda)
- [test/LaTeXAndHTML/succeed/Issue1062.quick.tex](test/LaTeXAndHTML/succeed/Issue1062.quick.tex)
- [test/LaTeXAndHTML/succeed/Issue1062.tex](test/LaTeXAndHTML/succeed/Issue1062.tex)
- [test/LaTeXAndHTML/succeed/Issue1618.tex](test/LaTeXAndHTML/succeed/Issue1618.tex)
- [test/LaTeXAndHTML/succeed/Issue2019.compile](test/LaTeXAndHTML/succeed/Issue2019.compile)
- [test/LaTeXAndHTML/succeed/Issue2019.html](test/LaTeXAndHTML/succeed/Issue2019.html)
- [test/LaTeXAndHTML/succeed/Issue2019.lagda](test/LaTeXAndHTML/succeed/Issue2019.lagda)
- [test/LaTeXAndHTML/succeed/Issue2019.tex](test/LaTeXAndHTML/succeed/Issue2019.tex)
- [test/LaTeXAndHTML/succeed/Issue2744.quick.tex](test/LaTeXAndHTML/succeed/Issue2744.quick.tex)
- [test/LaTeXAndHTML/succeed/Issue2744.tex](test/LaTeXAndHTML/succeed/Issue2744.tex)
- [test/LaTeXAndHTML/succeed/LaTeX-succeed.html](test/LaTeXAndHTML/succeed/LaTeX-succeed.html)
- [test/LaTeXAndHTML/succeed/LaTeX-succeed.quick.tex](test/LaTeXAndHTML/succeed/LaTeX-succeed.quick.tex)
- [test/LaTeXAndHTML/succeed/LaTeX-succeed.tex](test/LaTeXAndHTML/succeed/LaTeX-succeed.tex)
- [test/LaTeXAndHTML/succeed/MdDontHighlightCode.flags](test/LaTeXAndHTML/succeed/MdDontHighlightCode.flags)
- [test/LaTeXAndHTML/succeed/MdDontHighlightCode.html](test/LaTeXAndHTML/succeed/MdDontHighlightCode.html)
- [test/LaTeXAndHTML/succeed/MdDontHighlightCode.lagda.md](test/LaTeXAndHTML/succeed/MdDontHighlightCode.lagda.md)
- [test/LaTeXAndHTML/succeed/MdHighlightCode.flags](test/LaTeXAndHTML/succeed/MdHighlightCode.flags)
- [test/LaTeXAndHTML/succeed/MdHighlightCode.lagda.md](test/LaTeXAndHTML/succeed/MdHighlightCode.lagda.md)
- [test/LaTeXAndHTML/succeed/MdHighlightCode.md](test/LaTeXAndHTML/succeed/MdHighlightCode.md)
- [test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.flags](test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.flags)
- [test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.lagda.md](test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.lagda.md)
- [test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.md](test/LaTeXAndHTML/succeed/MdHighlightCodeAuto.md)
- [test/LaTeXAndHTML/succeed/MdJustHighlightAgdaAsHtml.flags](test/LaTeXAndHTML/succeed/MdJustHighlightAgdaAsHtml.flags)
- [test/LaTeXAndHTML/succeed/Multiline.html](test/LaTeXAndHTML/succeed/Multiline.html)
- [test/LaTeXAndHTML/succeed/Multiline.lagda](test/LaTeXAndHTML/succeed/Multiline.lagda)
- [test/LaTeXAndHTML/succeed/Multiline.tex](test/LaTeXAndHTML/succeed/Multiline.tex)
- [test/LaTeXAndHTML/succeed/QuickLaTeX.html](test/LaTeXAndHTML/succeed/QuickLaTeX.html)
- [test/LaTeXAndHTML/succeed/QuickLaTeX.quick.tex](test/LaTeXAndHTML/succeed/QuickLaTeX.quick.tex)
- [test/LaTeXAndHTML/succeed/QuickLaTeX.tex](test/LaTeXAndHTML/succeed/QuickLaTeX.tex)
- [test/Succeed/InstantiatedRecordModuleNoCopattern2.agda](test/Succeed/InstantiatedRecordModuleNoCopattern2.agda)
- [test/Succeed/Issue481.dot.orig](test/Succeed/Issue481.dot.orig)
- [test/Succeed/Issue481.flags](test/Succeed/Issue481.flags)
- [test/Succeed/Issue5291.agda](test/Succeed/Issue5291.agda)
- [test/Succeed/Issue5545.agda](test/Succeed/Issue5545.agda)

</details>



## Purpose and Scope

This wiki page documents Agda's document-generation and visualization backends: the **LaTeX backend**, which produces highlighted and aligned LaTeX code from literate Agda (`.lagda` / `.lagda.tex`) files (`[src/full/Agda/Interaction/Highlighting/LaTeX.hs:1-12]()`), the **HTML backend**, which generates syntax-highlighted, hyperlinked web pages from Agda sources (`[src/full/Agda/Interaction/Highlighting/HTML.hs:1-11]()`), and the **Dot backend**, which compiles module dependency graphs into Graphviz DOT format (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:116-135]()`). These backends consume internal syntax highlighting information (`HighlightingInfo`) and render output structured according to token classifications established during scope and type checking.

Sources: `[src/full/Agda/Interaction/Highlighting/LaTeX.hs:1-12]()`, `[src/full/Agda/Interaction/Highlighting/HTML.hs:1-11]()`, `[src/full/Agda/Interaction/Highlighting/Dot.hs:1-5]`, `[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:116-135]()`

---

## Highlighting Information Model

Both the LaTeX and HTML backends share a common representation of syntax highlighting produced during compilation.

**Key types** defined in `Agda.Interaction.Highlighting.Precise`:
- `Aspect`: The primary classification of a token (keyword, string, name, comment, etc.).
- `NameKind`: Sub-classification for `Name` aspects (function, datatype, constructor, field, module, etc.).
- `OtherAspect`: Secondary classifications attached alongside `Aspect` (error, unsolved meta, dead code, etc.).
- `Aspects`: The complete annotation for a range (`aspect`, `otherAspects`, `note`, `definitionSite`, `tokenBased`).
- `DefinitionSite`: Source module and position of the definition (used for hyperlinks).
- `TokenBased`: Whether the annotation comes purely from tokenization or requires scope/type info.
- `HighlightingInfo`: A `RangeMap Aspects` — the final merged annotation map.

```mermaid
classDiagram
    class Aspects {
        +Maybe Aspect aspect
        +Set OtherAspect otherAspects
        +String note
        +Maybe DefinitionSite definitionSite
        +TokenBased tokenBased
    }
    class Aspect {
        Comment
        Keyword
        String
        Number
        Symbol
        PrimitiveType
        Name
        Pragma
        Background
        Markup
        Hole
        URL
    }
    class NameKind {
        Bound
        Constructor
        Datatype
        Field
        Function
        Module
        Postulate
        Primitive
        Record
        Argument
        Macro
        Generalizable
    }
    class OtherAspect {
        Error
        ErrorWarning
        UnsolvedMeta
        TerminationProblem
        PositivityProblem
        Deadcode
        CoverageProblem
        CatchallClause
        ConfluenceProblem
        MissingDefinition
    }
    class HighlightingInfo {
        RangeMap Aspects
    }
    Aspects --> Aspect
    Aspects --> OtherAspect
    Aspect --> NameKind
    HighlightingInfo ..> Aspects : "maps ranges to"
```

Sources: `[src/full/Agda/Interaction/Highlighting/Precise.hs:1-313]()`

---

## Backend Architecture and Dispatch

Backends in Agda implement the `Backend` interface (`[src/full/Agda/Compiler/Backend.hs]()`). The LaTeX, HTML, and Dot backends register distinct compiler flags, pre-compile setup hooks, module-level execution handlers, and post-compile actions.

```mermaid
flowchart TD
    AgdaSrc["AgdaSourceFile"] --> ScopeCheck["ScopeChecking"]
    ScopeCheck --> TypeCheck["TypeChecking"]
    TypeCheck --> HLInfo["HighlightingInfo"]
    
    HLInfo --> LaTeXBackend["latexBackend\n(Agda.Interaction.Highlighting.LaTeX.Backend)"]
    HLInfo --> HTMLBackend["htmlBackend\n(Agda.Interaction.Highlighting.HTML.Backend)"]
    ScopeCheck --> DotBackend["dotBackend\n(Agda.Interaction.Highlighting.Dot.Backend)"]

    LaTeXBackend --> LaTeXOut[".tex file & agda.sty"]
    HTMLBackend --> HTMLOut[".html files & Agda.css"]
    DotBackend --> DotOut["dependency-graph.dot"]
```

Sources: `[src/full/Agda/Interaction/Highlighting/LaTeX.hs:9-12]()`, `[src/full/Agda/Interaction/Highlighting/HTML.hs:5-7]`, `[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:116-135]()`

---

## LaTeX Backend

### Invocation and Architecture

The LaTeX backend is invoked with `agda --latex {file}.lagda`. The source file is expected to import the LaTeX package via `\usepackage{agda}`. Only the top-level module is processed directly.

```mermaid
flowchart TD
    CLI["Command Line: agda --latex"] --> LaTeXBackend["Agda.Interaction.Highlighting.LaTeX.latexBackend"]
    LaTeXBackend --> PreCompile["Agda.Interaction.Highlighting.LaTeX.Backend.preCompileLaTeX"]
    PreCompile --> LaTeXT["Agda.Interaction.Highlighting.LaTeX.Base.LaTeXT"]
    LaTeXT --> RenderOutput[".tex output & agda.sty"]
```

Sources: `[src/full/Agda/Interaction/Highlighting/LaTeX.hs:1-13]`, `[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:102-103]()`

### LaTeX Monad, State, and Alignment

The LaTeX backend implementation relies on a dedicated monad wrapping `RWST Env [Output] State` (`[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:102-103]()`):
- `Env`: Holds configuration such as `TextWidthEstimator` (`[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:153-154]()`).
- `State`: Tracks active `codeBlock`, `column`, and `usedColumns` for table-based code alignment (`[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:159-177]()`).
- `Output`: Generates text streams and alignment column delimiters (`[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:112-119]()`).

The accompanying `agda.sty` package provides specialized environments for layout control:
- `AgdaAlign`: Preserves column alignment across interrupted code blocks.
- `AgdaSuppressSpace`: Suppresses vertical extra space between consecutive code blocks.
- `AgdaMultiCode`: Combines the functionality of `AgdaAlign` and `AgdaSuppressSpace`.

### QuickLaTeX Mode and Cluster Counting

- **QuickLaTeX (`--only-scope-checking`)**: Generates syntax-highlighted LaTeX files without performing full type-checking. If type information from a previous run exists, it reuses interface files.
- **Cluster Counting (`--count-clusters`)**: Counts extended grapheme clusters rather than raw code points when computing column alignments, ensuring correct spacing for combining diacritics and complex unicode graphemes (`[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:41-43]()`).

Sources: `[src/full/Agda/Interaction/Highlighting/LaTeX/Base.hs:10-177]()`, `[doc/user-manual/tools/literate-programming.rst:1-55]`

---

## HTML Backend

### Invocation and Configuration

The HTML backend is invoked via `agda --html`. It produces hyperlinked, color-coded HTML files where identifiers link to their definition sites.

```mermaid
flowchart TD
    CLI["Command Line: agda --html"] --> HTMLBackend["Agda.Interaction.Highlighting.HTML.htmlBackend"]
    HTMLBackend --> DefaultGen["Agda.Interaction.Highlighting.HTML.Base.defaultPageGen"]
    DefaultGen --> RenderSource["Agda.Interaction.Highlighting.HTML.Base.renderSourceFile"]
    DefaultGen --> PrepareAssets["Agda.Interaction.Highlighting.HTML.Base.prepareCommonDestinationAssets"]
    RenderSource --> OutHTML[".html files"]
    PrepareAssets --> OutCSS["Agda.css & highlight-hover.js"]
```

Sources: `[src/full/Agda/Interaction/Highlighting/HTML.hs:5-7]`, `[src/full/Agda/Interaction/Highlighting/HTML/Base.hs:192-212]()`

### Key HTML Options and Data Types

- `HtmlOptions`: Bundles configuration fields including `htmlOptDir` (default output directory `html`), `htmlOptHighlight` (`HtmlHighlight` enum: `HighlightAll`, `HighlightCode`, `HighlightAuto`), `htmlOptHighlightOccurrences` (enables hover-based multi-occurrence highlighting via `highlight-hover.js`), and `htmlOptCssFile` (`[src/full/Agda/Interaction/Highlighting/HTML/Base.hs:136-141]()`).
- `HtmlInputSourceFile`: Internal record bundling `_srcFileModuleName`, `_srcFileType`, `_srcFileText`, and `_srcFileHighlightInfo` (`[src/full/Agda/Interaction/Highlighting/HTML/Base.hs:145-153]()`).
- `prepareCommonDestinationAssets`: Copies default assets such as `Agda.css` and JavaScript interaction scripts into the target directory if custom paths are omitted (`[src/full/Agda/Interaction/Highlighting/HTML/Base.hs:201-212]()`).

Sources: `[src/full/Agda/Interaction/Highlighting/HTML/Base.hs:100-212]()`

---

## Dot Backend

### Invocation and Configuration

The Dot backend generates module dependency graphs in Graphviz DOT format. It is enabled by passing the `--dependency-graph=FILE` flag to Agda (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:81-86]()`). Additionally, users can filter included modules via `--dependency-graph-include=LIBRARY` (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:83-85]()`).

```mermaid
flowchart TD
    CLI["Command Line: agda --dependency-graph=graph.dot"] --> DotBackend["Agda.Interaction.Highlighting.Dot.DotBackend"]
    DotBackend --> PreCompile["Agda.Interaction.Highlighting.Dot.Backend.preCompileDot"]
    PreCompile --> PostModule["Agda.Interaction.Highlighting.Dot.Backend.postModuleDot"]
    PostModule --> PostCompile["Agda.Interaction.Highlighting.Dot.Backend.postCompileDot"]
    PostCompile --> RenderDot["Agda.Interaction.Highlighting.Dot.Base.renderDotToFile"]
    RenderDot --> GraphFile["graph.dot"]
```

### Dot Backend Data Types and Functions

- `DotFlags`: Holds `dotFlagDestination` (target `FilePath`) and `dotFlagLibraries` (`HashSet LibName`) (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:65-69]()`).
- `dotBackend`: Wrapped in `Backend` using `dotBackend'` (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:116-120]()`).
- `preCompileDot`: Initializes the `DotCompileEnv` containing destination paths and library filters (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:141-153]()`).
- `postModuleDot`: Inspects the current interface (`Interface`), retrieves imported modules (`iImportedModules`), and queries active library memberships via `getAgdaLibFiles` (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:173-217]()`).
- `postCompileDot`: Aggregates module definitions and invokes `renderDotToFile` to write the final graph structure (`[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:219-226]()`).

Sources: `[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:65-229]()`

---

## Syntax Highlighting Generation and DocTree

Both backends and formatting passes utilize Agda's intermediate pretty-printing document tree (`DocTree ann`) to preserve styling and annotations across distinct output formats (`[src/full/Agda/Utils/DocTree.hs:53-58]()`).

```mermaid
flowchart LR
    HLInfo["HighlightingInfo\n(RangeMap Aspects)"]
    DocTree["DocTree Aspects\n(Agda.Utils.DocTree)"]
    LaTeXHL["LaTeX Markup\n(\AgdaFormat)"]
    HTMLHL["HTML Markup\n(<span class='...'>)"]
    DotOut["Dependency Graph\n(Graphviz DOT)"]

    HLInfo -->|"renderToTree"| DocTree
    DocTree -->|"generateLaTeXIO"| LaTeXHL
    DocTree -->|"htmlBackend"| HTMLHL
    HLInfo -->|"dotBackend"| DotOut
```

- `renderToTree`: Converts a pretty-printing document (`Doc ann`) into an annotated tree structure (`[src/full/Agda/Utils/DocTree.hs:156-157]()`).
- `treeToTextNoAnn`: Flattens a `DocTree` into plain `Text` by discarding annotations (`[src/full/Agda/Utils/DocTree.hs:208-209]()`).
- `treeToTextWithAnn`: Flattens a `DocTree` while preserving a range map of annotations for downstream backend formatters (`[src/full/Agda/Utils/DocTree.hs:216-217]()`).

Sources: `[src/full/Agda/Utils/DocTree.hs:1-217]()`, `[src/full/Agda/Interaction/Highlighting/Dot/Backend.hs:116-135]()`

---

# Page: Interaction System

# Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/Base.hs](src/full/Agda/Interaction/Base.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/EmacsCommand.hs](src/full/Agda/Interaction/EmacsCommand.hs)
- [src/full/Agda/Interaction/EmacsTop.hs](src/full/Agda/Interaction/EmacsTop.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Highlighting/Common.hs](src/full/Agda/Interaction/Highlighting/Common.hs)
- [src/full/Agda/Interaction/Highlighting/Emacs.hs](src/full/Agda/Interaction/Highlighting/Emacs.hs)
- [src/full/Agda/Interaction/Highlighting/JSON.hs](src/full/Agda/Interaction/Highlighting/JSON.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/JSON.hs](src/full/Agda/Interaction/JSON.hs)
- [src/full/Agda/Interaction/JSONTop.hs](src/full/Agda/Interaction/JSONTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Interaction/Response.hs](src/full/Agda/Interaction/Response.hs)
- [src/full/Agda/Interaction/Response/Base.hs](src/full/Agda/Interaction/Response/Base.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Mimer/Options.hs](src/full/Agda/Mimer/Options.hs)
- [src/full/Agda/Syntax/Common/Aspect.hs](src/full/Agda/Syntax/Common/Aspect.hs)
- [src/full/Agda/Syntax/Common/Pretty.hs](src/full/Agda/Syntax/Common/Pretty.hs)
- [src/full/Agda/Syntax/Common/Pretty/ANSI.hs](src/full/Agda/Syntax/Common/Pretty/ANSI.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/TypeChecking/Pretty/Constraint.hs](src/full/Agda/TypeChecking/Pretty/Constraint.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/General.hs](src/full/Agda/TypeChecking/Serialise/Instances/General.hs)
- [src/full/Agda/Utils/DocTree.hs](src/full/Agda/Utils/DocTree.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [src/full/Agda/Utils/IO/Terminal.hs](src/full/Agda/Utils/IO/Terminal.hs)
- [src/full/Agda/Utils/Monoid.hs](src/full/Agda/Utils/Monoid.hs)
- [src/full/Agda/Utils/Range.hs](src/full/Agda/Utils/Range.hs)
- [src/full/Agda/Utils/RangeMap.hs](src/full/Agda/Utils/RangeMap.hs)
- [test/Internal/Syntax/Position.hs](test/Internal/Syntax/Position.hs)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)
- [test/Internal/Utils/RangeMap.hs](test/Internal/Utils/RangeMap.hs)

</details>



This page provides a high-level overview of Agda's interactive systems: the entry-point dispatch logic, the frontend interaction protocol, the command processing pipeline, the module loading mechanism, library management, and command-line option handling. For detailed treatment of each subsystem, see the child pages:

- **Emacs integration, installation, keybindings, and the `agda2-highlight` protocol** → see [Emacs Integration](#5.1)
- **`typeCheckMain`, `getInterface`, parallel checking with `TCWorkers`, and interface file management** → see [Import and Module Loading](#5.2)
- **`AgdaLibFile`, `.agda-lib` format, `LibM`, and project root resolution** → see [Library Management](#5.3)
- **`CommandLineOptions`, `PragmaOptions`, warning configuration, and option parsing** → see [Command-Line Options and Warnings](#5.4)
- **`mimer` entry point, cost-based branch search, and proof search strategies** → see [Auto Proof Search (Mimer)](#5.5)
- **Pretty printing infrastructure, `DocTree`, ANSI output, and error rendering** → see [Error Messages and Pretty Printing](#5.6)

---

## Role of the Interaction System

The Interaction System sits between Agda's type-checking core (the `TCM` monad and all type-checking rules) and external consumers: an Emacs buffer, a JSON-speaking editor plugin, a build script, or the plain command line. It is responsible for:

- Selecting the operational mode (`--interaction`, `--interaction-json`, `--interactive`, `--build-library`, or direct file check) [src/full/Agda/Main.hs:181-198]().
- Accepting and queuing commands from the frontend [src/full/Agda/Interaction/InteractionTop.hs:119-155]().
- Dispatching commands to the type-checker and collecting responses [src/full/Agda/Interaction/InteractionTop.hs:492-710]().
- Generating and delivering syntax-highlighting data [src/full/Agda/Interaction/Highlighting/Generate.hs:1-100]() (via [src/full/Agda/Interaction/EmacsTop.hs:73-75]()).
- Resolving library paths and loading interface files [src/full/Agda/TypeChecking/Monad/Options.hs:144-171]().
- Parsing and applying command-line and pragma options [src/full/Agda/TypeChecking/Monad/Options.hs:54-123]().
- Invoking the **Mimer** auto-proof search facility for goal-filling [src/full/Agda/Mimer/Mimer.hs:1-100]() (entry point in [src/full/Agda/Interaction/InteractionTop.hs:78-78]()).

Sources: [src/full/Agda/Main.hs:181-198](), [src/full/Agda/Interaction/InteractionTop.hs:78-155](), [src/full/Agda/TypeChecking/Monad/Options.hs:54-171](), [src/full/Agda/Interaction/EmacsTop.hs:73-75](), [src/full/Agda/Highlighting/Generate.hs:1-100](), [src/full/Agda/Mimer/Mimer.hs:1-100]()

---

## Architecture Overview

Title: "Interaction System Architecture"
```mermaid
graph TD
  CLI["CommandLineArguments"] --> Main["runAgdaArgs (Main.hs:93)"]
  Main --> GI["getInteractor"]
  GI -->|"--interaction"| EmacsTop["mimicGHCi (EmacsTop.hs:65)"]
  GI -->|"--interaction-json"| JSONTop["jsonREPL (JSONTop.hs:70)"]
  GI -->|"--interactive"| REPL["runInteractionLoop (CommandLine.hs:114)"]
  GI -->|"--build-library"| Build["buildLibraryInteractor (BuildLibrary.hs)"]
  GI -->|"default"| Default["backendInteraction (Backend.hs:135)"]
  EmacsTop --> AgdaTop["AgdaTop.hs"]
  JSONTop --> AgdaTop
  AgdaTop --> IT["interpret (InteractionTop.hs:492)"]
  IT --> Imp["typeCheckMain (Imports.hs:20)"]
  IT --> Ops["BasicOps.hs"]
  IT --> MC["MakeCase.hs"]
  IT --> Mim["mimer (Mimer.hs:78)"]
  Imp --> Lib["Library.hs"]
  Imp --> TCM["TypeChecking Core (TCM)"]
  IT --> HL["Highlighting/Generate.hs"]
  IT --> Resp["Response (Response.hs:21)"]
  Resp --> EmacsTop
  Resp --> JSONTop
```

Sources: [src/full/Agda/Main.hs:71-284](), [src/full/Agda/Interaction/EmacsTop.hs:65-67](), [src/full/Agda/Interaction/JSONTop.hs:70-72](), [src/full/Agda/Interaction/CommandLine.hs:114-116](), [src/full/Agda/Interaction/InteractionTop.hs:1-130](), [src/full/Agda/Interaction/Imports.hs:1-50](), [src/full/Agda/Compiler/Backend.hs:135-148]()

---

## Entry Point and Frontend Selection

`runAgda` in [src/full/Agda/Main.hs:71-92]() is the top-level entry point, called from the `agda` executable. It delegates to `runAgda'`, which parses arguments and calls `runAgdaArgs`.

`runAgdaArgs` calls `getInteractor` to choose how Agda will operate:

```haskell
getInteractor :: [Backend] -> Maybe AbsolutePath -> CommandLineOptions
              -> m (Maybe (Interactor ()))
```

The `Interactor` type [src/full/Agda/Main.hs:171-178]() is a function taking a setup action and a file-checking action, and returning the main computation. `getInteractor` selects from the following `FrontendType` values:

| `FrontendType` | Flag | Handler |
|---|---|---|
| `FrontEndInteraction InteractionEmacs` | `--interaction` | `mimicGHCi` in [src/full/Agda/Interaction/EmacsTop.hs:65-67]() |
| `FrontEndInteraction InteractionJson` | `--interaction-json` | `jsonREPL` in [src/full/Agda/Interaction/JSONTop.hs:70-72]() |
| `FrontEndRepl` | `--interactive` | `runInteractionLoop` in [src/full/Agda/Interaction/CommandLine.hs:114-116]() |
| `FrontEndBuildLibrary` | `--build-library` | `buildLibraryInteractor` |
| _(none)_ | _(file argument)_ | `defaultInteractor` or backend |

Sources: [src/full/Agda/Main.hs:171-284](), [src/full/Agda/Interaction/EmacsTop.hs:65-67](), [src/full/Agda/Interaction/JSONTop.hs:70-72](), [src/full/Agda/Interaction/CommandLine.hs:114-116]()

---

## Command Processing Pipeline

### IOTCM, CommandM, and CommandState

All interactive commands (from Emacs or JSON) are delivered as `IOTCM` values. The `runInteraction` function in [src/full/Agda/Interaction/InteractionTop.hs]() processes commands sequentially.

The command monad is `CommandM`, defined as `StateT CommandState TCM`. Its state, `CommandState`, tracks session variables, open interaction points, and scopes [src/full/Agda/Interaction/Base.hs:1-100]().

Sources: [src/full/Agda/Interaction/InteractionTop.hs:1-122](), [src/full/Agda/Interaction/Base.hs:1-100]()

### Command Queue and Abort

Title: "Command Execution and Abort Flow"
```mermaid
sequenceDiagram
  participant "Editor" as Editor
  participant "Frontend" as Frontend
  participant "Queue" as Queue
  participant "runInteraction" as RunInteraction
  participant "interpret" as Interpret
  participant "TCM" as TCM
  participant "Response" as Response

  Editor->>Frontend: "Send Command"
  Frontend->>Queue: "Write IOTCM"
  Queue->>RunInteraction: "Read TChan"
  RunInteraction->>Interpret: "interpret cmd"
  Interpret->>TCM: "Type-check / Query"
  TCM-->>Interpret: "Result"
  Interpret->>Response: "putResponse"
  Response-->>Frontend: "Resp_* value"
  Frontend->>Editor: "Format Response"
```

Sources: [src/full/Agda/Interaction/InteractionTop.hs:119-408](), [src/full/Agda/Interaction/EmacsTop.hs:68-163]()

### The `interpret` Function

`interpret :: Interaction -> CommandM ()` in [src/full/Agda/Interaction/InteractionTop.hs]() serves as the central dispatch table for interactive commands such as `Cmd_load`, `Cmd_give`, `Cmd_refine`, `Cmd_make_case`, and `Cmd_autoOne`. For details on Emacs communication and formatting, see [Emacs Integration](#5.1).

Sources: [src/full/Agda/Interaction/InteractionTop.hs:1-710]()

---

## Module Loading Overview

When `Cmd_load` is received, the import system resolves files, parses pragmas, and loads interface files (`.agdai`). The core logic resides in `Agda.Interaction.Imports`.

Title: "Module Import and Loading Flow"
```mermaid
flowchart TD
  CL["Cmd_load"] --> TCM_main["typeCheckMain (Imports.hs:20)"]
  TCM_main --> opts["setOptionsFromSourcePragmas (Imports.hs:31)"]
  TCM_main --> prim["importPrimitiveModules (Imports.hs:30)"]
  TCM_main --> par{"Parallel checking?"}
  par -->|"yes"| CT["chaseModule / TCWorkers (Imports.hs:30,28)"]
  par -->|"no"| GI2["getInterface (Imports.hs:29)"]
  CT --> GI2
  GI2 --> vis{"Interface cached?"}
  vis -->|"yes"| MI["Return ModuleInfo"]
  vis -->|"no"| SI["Read .agdai file"]
  SI -->|"stale/missing"| CI["createInterface"]
  CI --> MI
  MI --> CR["CheckResult (Imports.hs:10)"]
```

For detailed discussion on import cycles, interface file management, parallel type checking with `TCWorkers`, and `MainInterface` modes, see [Import and Module Loading](#5.2).

Sources: [src/full/Agda/Interaction/Imports.hs:1-700]()

---

## Library Management Overview

The library system maps Agda files to `.agda-lib` project files and resolves include paths via `LibM` [src/full/Agda/TypeChecking/Monad/Options.hs:37-37](). The `Agda.Interaction.Library` module provides the core functionalities.

| Function | Module | Purpose |
|---|---|---|
| `getAgdaLibFiles` | `Agda.TypeChecking.Monad.Options` | Returns library files for a given file and module [src/full/Agda/TypeChecking/Monad/Options.hs:144-151]() |
| `setLibraryPaths` | `Agda.TypeChecking.Monad.Options` | Resolves include paths based on defaults and libraries files [src/full/Agda/TypeChecking/Monad/Options.hs:115-115]() |
| `checkLibraryFileNotTooFarDown` | `Agda.TypeChecking.Monad.Options` | Validates project root relative to module name [src/full/Agda/TypeChecking/Monad/Options.hs:176-181]() |
| `findProjectRoot` | `Agda.Interaction.Library` | Locates the project root directory [src/full/Agda/Interaction/Library.hs:24-24]() |
| `getInstalledLibraries` | `Agda.Interaction.Library` | Retrieves a list of installed libraries [src/full/Agda/Interaction/Library.hs:26-26]() |
| `getPrimitiveLibDir` | `Agda.Interaction.Library` | Returns the absolute path to the directory containing primitive modules [src/full/Agda/Interaction/Library.hs:112-112]() |
| `builtinModules` | `Agda.Interaction.Library` | Defines the set of built-in modules [src/full/Agda/Interaction/Library.hs:32-32]() |

For details on the `.agda-lib` format, global defaults, and `findProjectRoot`, see [Library Management](#5.3).

Sources: [src/full/Agda/TypeChecking/Monad/Options.hs:124-190](), [src/full/Agda/Interaction/Library.hs:24-33](), [src/full/Agda/Interaction/Library.hs:112-112]()

---

## Syntax Highlighting

Highlighting is generated and sent to the frontend as `Resp_HighlightingInfo` [src/full/Agda/Interaction/EmacsTop.hs:73-75]() using precise range maps and aspect annotations. The `Agda.Interaction.Highlighting.Generate` module is responsible for creating this highlighting information. For details on syntax highlighting faces and the `agda2-highlight` system, see [Emacs Integration](#5.1).

Sources: [src/full/Agda/Interaction/EmacsTop.hs:73-75](), [src/full/Agda/Interaction/Highlighting/Generate.hs:1-100]()

---

## Command-Line Options and Warnings

Agda uses a dual-layered option system managed through `CommandLineOptions` and `PragmaOptions` [src/full/Agda/TypeChecking/Monad/Options.hs:54-123](). Options can be set globally from the command line or locally via pragmas in source files. The `Agda.Interaction.Options` module defines the data structures and parsing logic for these options. For full details on option parsing, warning configurations, and flags like `--safe` and `--without-K`, see [Command-Line Options and Warnings](#5.4).

Sources: [src/full/Agda/Interaction/Options.hs:1-11](), [src/full/Agda/TypeChecking/Monad/Options.hs:54-123]()

---

# Page: Emacs Integration

# Emacs Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Makefile](.github/workflows/Makefile)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [doc/user-manual/.gitignore](doc/user-manual/.gitignore)
- [doc/user-manual/Makefile](doc/user-manual/Makefile)
- [doc/user-manual/agda.svg](doc/user-manual/agda.svg)
- [doc/user-manual/contribute/documentation.rst](doc/user-manual/contribute/documentation.rst)
- [doc/user-manual/contribute/index.rst](doc/user-manual/contribute/index.rst)
- [doc/user-manual/getting-started/a-taste-of-agda.lagda.rst](doc/user-manual/getting-started/a-taste-of-agda.lagda.rst)
- [doc/user-manual/getting-started/hello-world.lagda.rst](doc/user-manual/getting-started/hello-world.lagda.rst)
- [doc/user-manual/getting-started/index.rst](doc/user-manual/getting-started/index.rst)
- [doc/user-manual/getting-started/tutorial-list.rst](doc/user-manual/getting-started/tutorial-list.rst)
- [doc/user-manual/getting-started/what-is-agda.lagda.rst](doc/user-manual/getting-started/what-is-agda.lagda.rst)
- [doc/user-manual/index.rst](doc/user-manual/index.rst)
- [doc/user-manual/language/core-language.lagda.rst](doc/user-manual/language/core-language.lagda.rst)
- [doc/user-manual/language/safe-agda.lagda.rst](doc/user-manual/language/safe-agda.lagda.rst)
- [doc/user-manual/make.bat](doc/user-manual/make.bat)
- [doc/user-manual/overview.rst](doc/user-manual/overview.rst)
- [doc/user-manual/requirements.txt](doc/user-manual/requirements.txt)
- [doc/user-manual/tools/emacs-mode.rst](doc/user-manual/tools/emacs-mode.rst)
- [src/agda-mode/Main.hs](src/agda-mode/Main.hs)
- [src/data/emacs-mode/agda-input.el](src/data/emacs-mode/agda-input.el)
- [src/data/emacs-mode/agda2-abbrevs.el](src/data/emacs-mode/agda2-abbrevs.el)
- [src/data/emacs-mode/agda2-highlight.el](src/data/emacs-mode/agda2-highlight.el)
- [src/data/emacs-mode/agda2-queue.el](src/data/emacs-mode/agda2-queue.el)
- [src/data/emacs-mode/agda2.el](src/data/emacs-mode/agda2.el)
- [src/data/emacs-mode/annotation.el](src/data/emacs-mode/annotation.el)
- [src/data/emacs-mode/eri.el](src/data/emacs-mode/eri.el)
- [src/full/Agda/Interaction/Base.hs](src/full/Agda/Interaction/Base.hs)
- [src/full/Agda/Interaction/EmacsCommand.hs](src/full/Agda/Interaction/EmacsCommand.hs)
- [src/full/Agda/Interaction/EmacsTop.hs](src/full/Agda/Interaction/EmacsTop.hs)
- [src/full/Agda/Interaction/Highlighting/Common.hs](src/full/Agda/Interaction/Highlighting/Common.hs)
- [src/full/Agda/Interaction/Highlighting/Emacs.hs](src/full/Agda/Interaction/Highlighting/Emacs.hs)
- [src/full/Agda/Interaction/Highlighting/JSON.hs](src/full/Agda/Interaction/Highlighting/JSON.hs)
- [src/full/Agda/Interaction/Highlighting/Precise.hs](src/full/Agda/Interaction/Highlighting/Precise.hs)
- [src/full/Agda/Interaction/Highlighting/Range.hs](src/full/Agda/Interaction/Highlighting/Range.hs)
- [src/full/Agda/Interaction/JSON.hs](src/full/Agda/Interaction/JSON.hs)
- [src/full/Agda/Interaction/JSONTop.hs](src/full/Agda/Interaction/JSONTop.hs)
- [src/full/Agda/Interaction/Response.hs](src/full/Agda/Interaction/Response.hs)
- [src/full/Agda/Interaction/Response/Base.hs](src/full/Agda/Interaction/Response/Base.hs)
- [src/full/Agda/Mimer/Options.hs](src/full/Agda/Mimer/Options.hs)
- [src/full/Agda/Syntax/Common.hs](src/full/Agda/Syntax/Common.hs)
- [src/full/Agda/Syntax/Common/Aspect.hs](src/full/Agda/Syntax/Common/Aspect.hs)
- [src/full/Agda/Syntax/Common/Pretty.hs](src/full/Agda/Syntax/Common/Pretty.hs)
- [src/full/Agda/Syntax/Common/Pretty/ANSI.hs](src/full/Agda/Syntax/Common/Pretty/ANSI.hs)
- [src/full/Agda/TypeChecking/Pretty/Constraint.hs](src/full/Agda/TypeChecking/Pretty/Constraint.hs)
- [src/full/Agda/TypeChecking/Serialise/Base.hs](src/full/Agda/TypeChecking/Serialise/Base.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Common.hs](src/full/Agda/TypeChecking/Serialise/Instances/Common.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Compilers.hs](src/full/Agda/TypeChecking/Serialise/Instances/Compilers.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/General.hs](src/full/Agda/TypeChecking/Serialise/Instances/General.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs](src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs)
- [src/full/Agda/Utils/DocTree.hs](src/full/Agda/Utils/DocTree.hs)
- [src/full/Agda/Utils/Environment.hs](src/full/Agda/Utils/Environment.hs)
- [src/full/Agda/Utils/IO/Terminal.hs](src/full/Agda/Utils/IO/Terminal.hs)
- [src/full/Agda/Utils/Monoid.hs](src/full/Agda/Utils/Monoid.hs)
- [src/full/Agda/Utils/Range.hs](src/full/Agda/Utils/Range.hs)
- [src/full/Agda/Utils/RangeMap.hs](src/full/Agda/Utils/RangeMap.hs)
- [test/Fail/PolarityPragmaUnsafe.agda](test/Fail/PolarityPragmaUnsafe.agda)
- [test/Fail/PolarityPragmaUnsafe.err](test/Fail/PolarityPragmaUnsafe.err)
- [test/Internal/Syntax/Position.hs](test/Internal/Syntax/Position.hs)
- [test/Internal/Utils/RangeMap.hs](test/Internal/Utils/RangeMap.hs)

</details>



## Purpose and Scope

This page documents Agda's Emacs major mode (`agda2-mode`): the Emacs-side source files and their roles, all interactive commands and keybindings, the `agda-input` Unicode input method, the `agda2-highlight` syntax highlighting system and its connection to the Haskell-side `Aspects` type hierarchy, and the protocol by which Emacs communicates with the Agda type-checker process.

For the module loading and type-checking pipeline invoked by interactive commands, see [Import and Module Loading](#5.2). For command-line options that affect type-checking behavior, see [Command-Line Options and Warnings](#5.4).

---

## Installation

After installing Agda and Emacs, run:

```bash
agda --emacs-mode setup
```

This writes Agda's data files (including the Emacs Lisp sources) to the data directory and configures the user's `.emacs` file. The Agda binary handles the setup, locate, and compile operations for the Emacs mode via the `--emacs-mode` flag [src/agda-mode/Main.hs:1-10]().

Alternatively, add this snippet directly to `.emacs`:

```emacs-lisp
(load-file (let ((coding-system-for-read 'utf-8))
                (shell-command-to-string "agda --emacs-mode locate")))
```

To optionally byte-compile the Emacs Lisp files for a speedup:

```bash
agda --emacs-mode compile
```

> **Warning**: If you reinstall `agda-mode` without recompiling, Emacs may continue loading stale compiled files [doc/user-manual/tools/emacs-mode.rst:55-58]().

Sources: [doc/user-manual/tools/emacs-mode.rst:21-57](), [src/agda-mode/Main.hs:1-10]()

---

## Emacs-Mode Source Files

All Emacs Lisp files live under `src/data/emacs-mode/`. The following diagram shows the file-level structure and responsibilities, mapping natural language concepts to their code entities.

**Diagram: Emacs-mode Lisp file components and code entities**

```mermaid
graph TD
    agda2el["agda2.el (agda2-mode registration)"]
    agda2modeel["agda2-mode.el (agda2-mode major mode)"]
    agdainputel["agda-input.el (agda-input Quail method)"]
    agda2highlightel["agda2-highlight.el (agda2-highlight-faces)"]
    annotationel["annotation.el (annotation-annotate)"]
    eriel["eri.el (eri-indent)"]
    agda2queueel["agda2-queue.el (agda2-queue-enqueue)"]
    agda2abbrevsel["agda2-abbrevs.el (agda2-mode-abbrev-table)"]
    agda2modepkgel["agda2-mode-pkg.el (agda2-mode-version)"]

    agda2el -->|"autoloads"| agda2modeel
    agda2modeel --> agdainputel
    agda2modeel --> agda2highlightel
    agda2modeel --> annotationel
    agda2modeel --> eriel
    agda2modeel --> agda2queueel
    agda2modeel --> agda2abbrevsel
    agda2modeel --> agda2modepkgel
```

| File | Key Definitions | Role |
|---|---|---|
| `agda2.el` | `auto-mode-alist`, `modify-coding-system-alist` | Registers `.agda`/`.lagda` with `agda2-mode`; sets UTF-8 encoding [src/data/emacs-mode/agda2.el:1-25]() |
| `agda2-mode.el` | `agda2-mode` major mode | Command dispatch, process management, hole overlays [src/data/emacs-mode/agda2.el:10-47]() |
| `agda-input.el` | `agda-input-translations`, `agda-input-tweak-all` | Quail Unicode input method [src/data/emacs-mode/agda-input.el:2-10]() |
| `agda2-highlight.el` | `agda2-highlight-faces`, `defface` | Maps aspect symbols to Emacs faces [src/data/emacs-mode/agda2-highlight.el:17-30]() |
| `annotation.el` | `annotation-annotate`, `annotation-goto-indirect` | Applies text properties and goto hyperlinks [src/data/emacs-mode/annotation.el:1-20]() |
| `eri.el` | `eri-indent`, `eri-indent-reverse` | Smart indentation cycling [src/data/emacs-mode/eri.el:1-20]() |
| `agda2-queue.el` | `agda2-queue-enqueue`, `agda2-queue-is-prefix-of` | FIFO character buffer for reading Agda process output [src/data/emacs-mode/agda2-queue.el:1-45]() |
| `agda2-abbrevs.el` | `agda2-abbrevs-defaults`, `agda2-mode-abbrev-table` | Emacs skeleton templates (module, data, record, etc.) [src/data/emacs-mode/agda2-abbrevs.el:1-20]() |
| `agda2-mode-pkg.el` | `agda2-mode-version` | Defines the package for Emacs's package manager [src/data/emacs-mode/agda2-mode-pkg.el:1-3]() |

Sources: [src/data/emacs-mode/agda2.el:1-47](), [src/data/emacs-mode/agda-input.el:1-25](), [src/data/emacs-mode/agda2-highlight.el:1-30](), [src/data/emacs-mode/agda2-mode-pkg.el:1-3]()

---

## Interactive Commands

Commands are dispatched by `agda2-mode`. When invoked inside a hole, most commands scope to that hole and use its contents or context [doc/user-manual/tools/emacs-mode.rst:153-156]().

### Normalization Prefixes

By default, printed terms are simplified. The level can be overridden with `C-u` prefix repetitions [doc/user-manual/tools/emacs-mode.rst:135-146]():

| Prefix | Effect |
|---|---|
| *(none)* | Simplified (default) |
| `C-u` | No simplification |
| `C-u C-u` | Full normal form |
| `C-u C-u C-u` | Weak-head normal form |

### Global Commands

These work both inside and outside holes [doc/user-manual/tools/emacs-mode.rst:150-156]().

| Keybinding | Description |
|---|---|
| `C-c C-l` | **Load** file: type-checks, replaces `?` and `{! !}` with holes [doc/user-manual/tools/emacs-mode.rst:157-160]() |
| `C-c C-x C-c` | **Compile** file (default backend: GHC) [doc/user-manual/tools/emacs-mode.rst:162-165]() |
| `C-c C-i` | Backend top-level **interaction** command [doc/user-manual/tools/emacs-mode.rst:167-168]() |
| `C-c C-x C-q` | **Quit** Agda process [doc/user-manual/tools/emacs-mode.rst:170]() |
| `C-c C-x C-r` | Kill and **restart** Agda process [doc/user-manual/tools/emacs-mode.rst:173-174]() |
| `C-c C-x C-s` | **Switch** to a different Agda version [doc/user-manual/tools/emacs-mode.rst:176-177]() |
| `C-c C-x C-a` | **Abort** current command [doc/user-manual/tools/emacs-mode.rst:179-180]() |
| `C-c C-x C-d` | **Deactivate**: remove goals and highlighting [doc/user-manual/tools/emacs-mode.rst:182-183]() |
| `C-c C-x C-h` | Toggle **hidden** arguments display [doc/user-manual/tools/emacs-mode.rst:185-186]() |
| `C-c C-x C-i` | Toggle **irrelevant** arguments display [doc/user-manual/tools/emacs-mode.rst:188-189]() |
| `C-c C-f` | Move to next goal (**forward**) [doc/user-manual/tools/emacs-mode.rst:191-192]() |
| `C-c C-b` | Move to previous goal (**backwards**) [doc/user-manual/tools/emacs-mode.rst:194-195]() |
| `C-c C-?` | Show all goals [doc/user-manual/tools/emacs-mode.rst:197-198]() |
| `C-c C-=` | Show constraints [doc/user-manual/tools/emacs-mode.rst:200-201]() |
| `C-c C-s` | **Solve** constraints [doc/user-manual/tools/emacs-mode.rst:203-206]() |
| `C-c C-a` | **Auto**: type-directed term synthesis [doc/user-manual/tools/emacs-mode.rst:208-210]() |
| `C-c C-d` | **Deduce** (infer) type of expression or hole contents [doc/user-manual/tools/emacs-mode.rst:212-215]() |
| `C-c C-n` | Compute **normal form** [doc/user-manual/tools/emacs-mode.rst:217-220]() |
| `C-u C-c C-n` | Normal form, ignoring `abstract` and `NON_TERMINATING` [doc/user-manual/tools/emacs-mode.rst:222-224]() |

Sources: [doc/user-manual/tools/emacs-mode.rst:135-224](), [src/data/emacs-mode/agda2.el:52]()

---

## Unicode Input Method (`agda-input.el`)

`agda-input.el` implements a Quail input method named `"Agda"`. It is activated automatically when `agda2-mode` is loaded [src/data/emacs-mode/agda-input.el:2-10]().

### How It Works

All key sequences are prefixed with `\`. The `agda-input-tweak-all` customizable variable specifies a transformation applied to every translation pair before registration; by default it applies `agda-input-prepend "\\"` [src/data/emacs-mode/agda-input.el:131-148]().

The method inherits from Emacs's built-in `"TeX"` Quail package (via `agda-input-inherit`), but drops some conflicting TeX bindings (e.g. `"geq"`, `"leq"`, `"bullet"`, `"qed"`, `"par"`) [src/data/emacs-mode/agda-input.el:150-160]().

**Diagram: agda-input translation pipeline**

```mermaid
flowchart TD
    UserKeystrokes["UserKeystrokes"]
    QuailEngine["quail-defrule"]
    agdainputtranslations["agda-input-translations"]
    agdainputinherit["agda-input-inherit"]
    agdainputusertr["agda-input-user-translations"]
    Unicode["UnicodeCharacter"]

    UserKeystrokes --> QuailEngine
    agdainputtranslations --> QuailEngine
    agdainputinherit --> QuailEngine
    agdainputusertr --> QuailEngine
    QuailEngine --> Unicode
```

### Common Shorthand Patterns

| Pattern | Example input | Result |
|---|---|---|
| TeX command name | `\lambda` | `λ` |
| Greek letter (short) | `\Gl` (lowercase), `\GL` (uppercase) | `λ`, `Λ` |
| Arrow direction | `\r-` (right), `\l-` (left) | `→`, `←` |
| Double/triple arrow | `\r=`, `\r==` | `⇒`, `⇛` |
| Blackboard bold | `\bN`, `\bZ` | `ℕ`, `ℤ` |
| Subscript | `\_1`, `\_n` | `₁`, `ₙ` |

Sources: [src/data/emacs-mode/agda-input.el:32-113](), [src/data/emacs-mode/agda-input.el:182-200]()

---

## Syntax Highlighting System

Highlighting in Agda's Emacs mode is not done by regexp-based font-lock. Instead, after type-checking, the Agda process sends back `HighlightingInfo` (a `RangeMap Aspects`) which is managed via `Agda.Interaction.Highlighting.Precise` and serialized through `Agda.TypeChecking.Serialise.Instances.Highlighting` [src/full/Agda/Interaction/Highlighting/Precise.hs:116-124](), [src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs:172-177]().

### Data Flow

**Diagram: Highlighting pipeline connecting Haskell backend to Emacs faces**

```mermaid
flowchart TD
    subgraph HaskellSide["Agda.Interaction.Highlighting.Precise"]
        Aspect["Aspect (Keyword | Comment | Symbol | Name NameKind Bool)"]
        Aspects["Aspects {aspect, otherAspects, note, definitionSite, tokenBased}"]
        HI["HighlightingInfo = RangeMap Aspects"]
    end
    subgraph SerializeSide["Agda.TypeChecking.Serialise.Instances.Highlighting"]
        EmbPrj["EmbPrj instance for RangeMap"]
    end
    subgraph EmacsSide["agda2-highlight.el"]
        facesalist["agda2-highlight-set-faces"]
        annotate["annotation-annotate"]
    end

    Aspect --> Aspects
    Aspects --> HI
    HI --> EmbPrj
    EmbPrj -->|"stdout stream"| facesalist
    facesalist --> annotate
```

### `Aspect` and `NameKind` to Face Mapping

The `Aspect` type in `Precise.hs` carries syntactic category information. `Name` aspects further specify `NameKind` [src/full/Agda/Interaction/Highlighting/Precise.hs:5-10]():

| `NameKind` | Agda Internal | Role |
|---|---|---|
| `Bound` | `Bound` | Local variables [src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs:24-25]() |
| `Constructor Inductive` | `ConName` | Inductive constructors [src/full/Agda/Interaction/Highlighting/Precise.hs:169]() |
| `Constructor CoInductive` | `CoConName` | Coinductive constructors [src/full/Agda/Interaction/Highlighting/Precise.hs:170]() |
| `Field` | `FldName` | Record fields [src/full/Agda/Interaction/Highlighting/Precise.hs:171]() |
| `Datatype` | `DataName` | Data type names [src/full/Agda/Interaction/Highlighting/Precise.hs:177]() |
| `Function` | `FunName` | Function names [src/full/Agda/Interaction/Highlighting/Precise.hs:179]() |
| `Primitive` | `PrimName` | Primitive operations [src/full/Agda/Interaction/Highlighting/Precise.hs:181]() |
| `Generalizable` | `GeneralizeName` | Generalizable variables [src/full/Agda/Interaction/Highlighting/Precise.hs:173]() |
| `Macro` | `MacroName` | Macro names [src/full/Agda/Interaction/Highlighting/Precise.hs:174]() |
| `Postulate` | `AxiomName` | Postulates [src/full/Agda/Interaction/Highlighting/Precise.hs:180]() |
| `Record` | `RecName` | Record types [src/full/Agda/Interaction/Highlighting/Precise.hs:178]() |
| `Argument` | N/A | Function arguments |

The `FileType` data type [src/full/Agda/Syntax/Common.hs:91-92]() also plays a role in how Agda files are processed and highlighted, supporting various literate programming formats.

Sources: [src/full/Agda/Interaction/Highlighting/Precise.hs:166-183](), [src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs:1-50](), [src/full/Agda/Syntax/Common.hs:91-92]()

---

## Communication Protocol

`agda2-mode` runs the Agda type-checker as a subprocess launched with the `--interaction` flag [src/data/emacs-mode/agda2.el:52]().

**Diagram: Emacs–Agda process communication protocol**

```mermaid
sequenceDiagram
    participant User
    participant agda2mode as "agda2-mode.el"
    participant queue as "agda2-queue.el"
    participant agda as "Agda Process (stdin/stdout)"

    User->>agda2mode: "C-c C-l (load file)"
    agda2mode->>agda: "Interaction command over stdin"
    agda-->>queue: "response characters over stdout"
    queue->>agda2mode: "agda2-queue-enqueue"
    agda2mode->>agda2mode: "agda2-exec-response"
```

- `agda2-queue.el` provides `agda2-queue-enqueue` and `agda2-queue-is-prefix-of` for buffering and scanning the output stream for response delimiters [src/data/emacs-mode/agda2-queue.el:1-45]().
- Responses from Agda are Emacs Lisp expressions; the Agda process sends back calls like `(agda2-highlight-add-annotations ...)` which are then executed by Emacs [src/full/Agda/Interaction/EmacsTop.hs:73-75]().

Sources: [src/data/emacs-mode/agda2.el:52](), [src/data/emacs-mode/agda2-queue.el:1-45](), [src/full/Agda/Interaction/EmacsTop.hs:73-75]()

---

# Page: Import and Module Loading

# Import and Module Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Imports.hs](src/full/Agda/TypeChecking/Monad/Imports.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)

</details>





## Purpose and Scope
This wiki page documents Agda's module loading, dependency chasing, source parsing, parallel type-checking (`TCWorkers`), interface file management (`.agdai`), and the distinction between main and non-main interface loading modes. The subsystem is primarily implemented in [src/full/Agda/Interaction/Imports.hs:4-6]() and related modules under `Agda.Interaction` and `Agda.TypeChecking`.

Sources: [src/full/Agda/Interaction/Imports.hs:4-6]()

---

## Core Data Types and Modes

### `Source` Record
The `Source` data structure [src/full/Agda/Interaction/Imports.hs:158-167]() represents a parsed source file before type-checking:
- `srcText`: `TL.Text` containing raw source text [src/full/Agda/Interaction/Imports.hs:159]()
- `srcFileType`: `FileType` indicating file format (`.agda`, `.lagda`, etc.) [src/full/Agda/Interaction/Imports.hs:160]()
- `srcOrigin`: `SourceFile` representing source location at the time of its parsing [src/full/Agda/Interaction/Imports.hs:161]()
- `srcModule`: `C.Module` containing the parsed concrete module [src/full/Agda/Interaction/Imports.hs:162]()
- `srcModuleName`: `TopLevelModuleName` identifying the top-level module [src/full/Agda/Interaction/Imports.hs:163]()
- `srcProjectLibs`: `[AgdaLibFile]` storing associated `.agda-lib` files [src/full/Agda/Interaction/Imports.hs:164]()
- `srcAttributes`: `Attributes` storing every encountered attribute [src/full/Agda/Interaction/Imports.hs:165-166]()

### `Mode` and `MainInterface`
- `Mode`: Defines whether type-checking runs fully (`TypeCheck`) or stops after scope checking (`ScopeCheck`) [src/full/Agda/Interaction/Imports.hs:8]().
- `MainInterface`: Distinguishes between the top-level user file (`MainInterface Mode`) and imported dependencies (`NotMainInterface`) [src/full/Agda/Interaction/Imports.hs:27](). For `MainInterface`, state changes made during interface creation are preserved in the main `TCState`, whereas `NotMainInterface` isolates changes.

### `CheckResult`
`CheckResult` [src/full/Agda/Interaction/Imports.hs:10-15]() bundles the final type-checked interface, warnings, source, and mode for backends and interactive tools:
- `crModuleInfo`: `ModuleInfo` containing interface, warnings, and file path [src/full/Agda/Interaction/Imports.hs:11]()
- `crInterface`: `Interface` containing signatures, scopes, builtins, and fixities [src/full/Agda/Interaction/Imports.hs:12]()
- `crWarnings`: `Set TCWarning` holding accumulated warnings [src/full/Agda/Interaction/Imports.hs:13]()
- `crMode`: `ModuleCheckMode` representing scope check vs type check [src/full/Agda/Interaction/Imports.hs:14]()
- `crSource`: `Source` holding the source record [src/full/Agda/Interaction/Imports.hs:15]()

Sources: [src/full/Agda/Interaction/Imports.hs:8-15](), [src/full/Agda/Interaction/Imports.hs:27](), [src/full/Agda/Interaction/Imports.hs:158-167]()

---

## Module Loading Pipeline and Key Functions

### Module Loading Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Entry["Top-Level Entry Point"]
        NL_SetPragma["Set Pragma Options"]
        NL_LoadPrim["Load Primitive Modules"]
        NL_ParallelCheck["Check for Parallel Checking"]
        NL_ChaseModule["Chase Module Dependencies (Parallel)"]
        NL_GetInterface["Get Interface (Sequential)"]
        NL_CheckCycle["Detect Import Cycle"]
        NL_GetStored["Retrieve Stored Interface"]
        NL_CreateInterface["Create/Rebuild Interface"]
        NL_VisitModule["Visit Module (Type-check)"]
    end

    subgraph "Code Entity Space: Agda.Interaction.Imports"
        Code_Entry["runAgdaWithOptions\n(src/full/Agda/Main.hs:168)"]
        Code_TypeCheckMain["typeCheckMain\n(src/full/Agda/Interaction/Imports.hs:671-699)"]
        Code_SetPragma["setOptionsFromSourcePragmas\n(src/full/Agda/Interaction/Imports.hs:271-277)"]
        Code_ImportPrim["importPrimitiveModules\n(src/full/Agda/Interaction/Imports.hs:710-731)"]
        Code_WantsParallel["wantsParallelChecking\n(src/full/Agda/Interaction/Imports.hs:509-526)"]
        Code_ChaseModule["chaseModule\n(src/full/Agda/Interaction/Imports.hs:545-656)"]
        Code_GetInterface["getInterface\n(src/full/Agda/Interaction/Imports.hs:771-848)"]
        Code_CheckCycle["checkForImportCycle\n(src/full/Agda/Interaction/Imports.hs:866-874)"]
        Code_GetStored["getStoredInterface\n(src/full/Agda/Interaction/Imports.hs:1145-1215)"]
        Code_CreateI["createInterface / createInterfaceIsolated\n(src/full/Agda/Interaction/Imports.hs:1051-1065)"]
        Code_Visit["visitModule\n(src/full/Agda/Interaction/Imports.hs:1051-1065)"]
    end

    NL_Entry --> NL_SetPragma
    NL_Entry --> NL_LoadPrim
    NL_Entry --> NL_ParallelCheck

    NL_ParallelCheck -->|Yes| NL_ChaseModule
    NL_ParallelCheck -->|No| NL_GetInterface

    NL_ChaseModule --> NL_GetInterface
    NL_GetInterface --> NL_CheckCycle
    NL_GetInterface --> NL_GetStored
    NL_GetStored -->|missing/stale| NL_CreateInterface
    NL_CreateInterface --> NL_VisitModule

    Code_Entry --> Code_TypeCheckMain
    Code_TypeCheckMain --> Code_SetPragma
    Code_TypeCheckMain --> Code_ImportPrim
    Code_TypeCheckMain --> Code_WantsParallel

    Code_WantsParallel -->|parallel| Code_ChaseModule
    Code_WantsParallel -->|sequential| Code_GetInterface

    Code_ChaseModule --> Code_GetInterface
    Code_GetInterface --> Code_CheckCycle
    Code_GetInterface --> Code_GetStored
    Code_GetStored -->|missing/stale| Code_CreateI
    Code_CreateI --> Code_Visit

    Code_TypeCheckMain -- calls --> Code_SetPragma
    Code_TypeCheckMain -- calls --> Code_ImportPrim
    Code_TypeCheckMain -- calls --> Code_WantsParallel
    Code_WantsParallel -- calls --> Code_ChaseModule
    Code_WantsParallel -- calls --> Code_GetInterface
    Code_GetInterface -- calls --> Code_CheckCycle
    Code_GetInterface -- calls --> Code_GetStored
    Code_GetStored -- calls --> Code_CreateI
    Code_CreateI -- calls --> Code_Visit
```
Sources: [src/full/Agda/Interaction/Imports.hs:271-277](), [src/full/Agda/Interaction/Imports.hs:509-526](), [src/full/Agda/Interaction/Imports.hs:545-656](), [src/full/Agda/Interaction/Imports.hs:671-699](), [src/full/Agda/Interaction/Imports.hs:710-731](), [src/full/Agda/Interaction/Imports.hs:771-848](), [src/full/Agda/Interaction/Imports.hs:866-874](), [src/full/Agda/Interaction/Imports.hs:1051-1065](), [src/full/Agda/Interaction/Imports.hs:1145-1215](), [src/full/Agda/Main.hs:168]()

### `typeCheckMain` and `getInterface`
- `typeCheckMain` [src/full/Agda/Interaction/Imports.hs:671-699]() initializes options, loads primitive modules (`Agda.Primitive`) [src/full/Agda/Interaction/Imports.hs:710-731](), and dispatches to either parallel chasing (`chaseModule`) [src/full/Agda/Interaction/Imports.hs:545-656]() or sequential interface retrieval (`getInterface`) [src/full/Agda/Interaction/Imports.hs:771-848]().
- `getInterface` [src/full/Agda/Interaction/Imports.hs:771-848]() pushes the module onto the import stack (`eImportStack`), detects cycles, checks the module cache (`DecodedModules`), and loads stored interfaces or builds them fresh.

Sources: [src/full/Agda/Interaction/Imports.hs:545-656](), [src/full/Agda/Interaction/Imports.hs:671-699](), [src/full/Agda/Interaction/Imports.hs:710-731](), [src/full/Agda/Interaction/Imports.hs:771-848]()

---

## Import Cycle Detection and Error Handling
Agda detects import cycles by maintaining an import stack (`eImportStack`) during module chasing and interface loading. When a module is requested while already present on the stack, `checkForImportCycle` [src/full/Agda/Interaction/Imports.hs:866-874]() raises an import cycle error. Non-fatal errors are managed via `raiseNonFatalErrors` [src/full/Agda/Interaction/Imports.hs:25]() and reported through the warnings infrastructure.

Sources: [src/full/Agda/Interaction/Imports.hs:25](), [src/full/Agda/Interaction/Imports.hs:866-874]()

---

## Interface File Management (`.agdai`)

### Interface File Management and Caching Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_FindSrc["Find Source File"]
        NL_TargetI["Determine Interface File Path"]
        NL_CheckExist["Check if Interface File Exists"]
        NL_ReadInt["Read and Decode Interface"]
        NL_HashCheck["Validate Source Hash"]
        NL_UseCache["Use Cached ModuleInfo"]
        NL_Rebuild["Rebuild Interface"]
        NL_WriteInt["Write .agdai to Disk"]
    end

    subgraph "Code Entity Space: Agda.Interaction.FindFile & Imports"
        Code_FindSrc["findFile\n(src/full/Agda/Interaction/FindFile.hs:132)"]
        Code_TargetI["toIFile\n(src/full/Agda/Interaction/FindFile.hs:89-101)"]
        Code_CheckExist["doesFileExist\n(System.Directory)"]
        Code_ReadInt["readInterface / decodeInterface\n(src/full/Agda/Interaction/Imports.hs:34, 101)"]
        Code_HashCheck["getStoredInterface\n(src/full/Agda/Interaction/Imports.hs:1145-1215)"]
        Code_UseCache["DecodedModules cache"]
        Code_Rebuild["createInterface / createInterfaceIsolated\n(src/full/Agda/Interaction/Imports.hs:1051-1065)"]
        Code_WriteInt["encodeFile\n(src/full/Agda/Interaction/Imports.hs:101)"]
    end

    NL_FindSrc --> NL_TargetI
    NL_TargetI --> NL_CheckExist
    NL_CheckExist -->|exists| NL_ReadInt
    NL_ReadInt --> NL_HashCheck
    NL_HashCheck -->|fresh| NL_UseCache
    NL_HashCheck -->|stale/missing| NL_Rebuild
    NL_Rebuild --> NL_WriteInt

    Code_FindSrc --> Code_TargetI
    Code_TargetI --> Code_CheckExist
    Code_CheckExist -->|exists| Code_ReadInt
    Code_ReadInt --> Code_HashCheck
    Code_HashCheck -->|stale/missing| Code_Rebuild
    Code_HashCheck -->|fresh| Code_UseCache
    Code_Rebuild --> Code_WriteInt

    Code_FindSrc -- calls --> Code_TargetI
    Code_CheckExist -- calls --> Code_ReadInt
    Code_ReadInt -- calls --> Code_HashCheck
    Code_HashCheck -- uses --> Code_UseCache
    Code_HashCheck -- calls --> Code_Rebuild
    Code_Rebuild -- calls --> Code_WriteInt
```
Interface files cache type-checking results on disk under the `.agdai` extension or in project build directories (`_build/`) [src/full/Agda/Interaction/FindFile.hs:93-101]().
- **Freshness Checking**: `getStoredInterface` [src/full/Agda/Interaction/Imports.hs:1145-1215]() verifies that the source file hash stored in the interface (`iSourceHash`) matches the current file hash.
- **Ignore Flags**:
  - `optIgnoreInterfaces`: Ignores `.agdai` for user modules while keeping built-ins [src/full/Agda/Interaction/Imports.hs:143-145]().
  - `optIgnoreAllInterfaces`: Ignores all `.agdai` files entirely [src/full/Agda/Interaction/Imports.hs:148-150]().
  - `optWriteInterfaces`: Controls whether newly computed interfaces are written to disk [src/full/Agda/Interaction/Imports.hs:153-155]().
- **Serialization**: Encoded and decoded using `encodeFile` and `decodeInterface` [src/full/Agda/Interaction/Imports.hs:101]().

Sources: [src/full/Agda/Interaction/FindFile.hs:93-101](), [src/full/Agda/Interaction/Imports.hs:34-35](), [src/full/Agda/Interaction/Imports.hs:101](), [src/full/Agda/Interaction/Imports.hs:143-155](), [src/full/Agda/Interaction/Imports.hs:1051-1065](), [src/full/Agda/Interaction/Imports.hs:1145-1215]()

---

## Parallel Type Checking with `TCWorkers`
When `--parallel` or `-j` is active, Agda coordinates parallel type-checking at the module granularity using `TCWorkers` [src/full/Agda/Interaction/Imports.hs:28-29]().
- `workerThreads`: Tracks concurrent threads via `MVar` synchronizations.
- `workerModules`: A shared `IORef` holding decoded modules.
- `chaseModule` [src/full/Agda/Interaction/Imports.hs:545-656]() forks worker computations (`forkTCM`), waits for dependency completion, and prevents duplicate work across threads.

Sources: [src/full/Agda/Interaction/Imports.hs:28-29](), [src/full/Agda/Interaction/Imports.hs:545-656]()

---

## Source Pragma Processing
Source files are parsed using `parseSource` [src/full/Agda/Interaction/Imports.hs:171-217](), which executes two passes to resolve top-level module ranges correctly. `setOptionsFromSourcePragmas` [src/full/Agda/Interaction/Imports.hs:271-277]() extracts compiler options and pragmas from both `.agda-lib` project files and source file headers (`{-# OPTIONS ... #-}`). Option consistency is enforced via `checkPragmaOptionConsistency` [src/full/Agda/TypeChecking/Monad/Options.hs:69-79]().

Sources: [src/full/Agda/Interaction/Imports.hs:171-217](), [src/full/Agda/Interaction/Imports.hs:271-277](), [src/full/Agda/TypeChecking/Monad/Options.hs:69-79]()

---

# Page: Library Management

# Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/getting-started/installation-troubleshooting.rst](doc/user-manual/getting-started/installation-troubleshooting.rst)
- [doc/user-manual/getting-started/installation.rst](doc/user-manual/getting-started/installation.rst)
- [doc/user-manual/tools/cabal-flags.rst](doc/user-manual/tools/cabal-flags.rst)
- [doc/user-manual/tools/debugging.rst](doc/user-manual/tools/debugging.rst)
- [doc/user-manual/tools/generating-html.rst](doc/user-manual/tools/generating-html.rst)
- [doc/user-manual/tools/generating-latex.rst](doc/user-manual/tools/generating-latex.rst)
- [doc/user-manual/tools/index.rst](doc/user-manual/tools/index.rst)
- [doc/user-manual/tools/interface-files.rst](doc/user-manual/tools/interface-files.rst)
- [doc/user-manual/tools/package-system.rst](doc/user-manual/tools/package-system.rst)
- [doc/user-manual/tools/performance.rst](doc/user-manual/tools/performance.rst)
- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/data/lib/prim/Agda/Builtin/Bool.agda](src/data/lib/prim/Agda/Builtin/Bool.agda)
- [src/data/lib/prim/Agda/Builtin/Char.agda](src/data/lib/prim/Agda/Builtin/Char.agda)
- [src/data/lib/prim/Agda/Builtin/Equality.agda](src/data/lib/prim/Agda/Builtin/Equality.agda)
- [src/data/lib/prim/Agda/Builtin/FromNat.agda](src/data/lib/prim/Agda/Builtin/FromNat.agda)
- [src/data/lib/prim/Agda/Builtin/FromNeg.agda](src/data/lib/prim/Agda/Builtin/FromNeg.agda)
- [src/data/lib/prim/Agda/Builtin/FromString.agda](src/data/lib/prim/Agda/Builtin/FromString.agda)
- [src/data/lib/prim/Agda/Builtin/IO.agda](src/data/lib/prim/Agda/Builtin/IO.agda)
- [src/data/lib/prim/Agda/Builtin/Int.agda](src/data/lib/prim/Agda/Builtin/Int.agda)
- [src/data/lib/prim/Agda/Builtin/List.agda](src/data/lib/prim/Agda/Builtin/List.agda)
- [src/data/lib/prim/Agda/Builtin/Nat.agda](src/data/lib/prim/Agda/Builtin/Nat.agda)
- [src/data/lib/prim/Agda/Builtin/String.agda](src/data/lib/prim/Agda/Builtin/String.agda)
- [src/data/lib/prim/Agda/Builtin/Unit.agda](src/data/lib/prim/Agda/Builtin/Unit.agda)
- [src/data/lib/prim/Agda/Primitive.agda](src/data/lib/prim/Agda/Primitive.agda)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)
- [test/doc/user-manual-covers-options.sh](test/doc/user-manual-covers-options.sh)

</details>



This page documents Agda's library management system, covering how Agda discovers project configuration, resolves library dependencies, and maps library names to include paths. For information about how modules are loaded and type-checked after paths are resolved, see [Import and Module Loading](#5.2). For the command-line options that influence library file selection, see [Command-Line Options and Warnings](#5.4).

Sources: `[src/full/Agda/Interaction/Library.hs:1-48]()`, `[src/full/Agda/Interaction/Library/Base.hs:1-10]()`, `[src/full/Agda/Interaction/Library/Parse.hs:1-30]()`

---

## Overview

When Agda type-checks a file, it needs to know which directories to search for imported modules. The library management system answers this by:

1. Locating the project's `.agda-lib` file (if any).
2. Reading the global `libraries` file to find all installed libraries.
3. Resolving library names declared as dependencies into concrete include paths.

The three main source files are:

| File | Role |
|------|------|
| `src/full/Agda/Interaction/Library/Base.hs` | Core data types, error/warning types, and the `LibM` monad |
| `src/full/Agda/Interaction/Library/Parse.hs` | Parser for `.agda-lib` files |
| `src/full/Agda/Interaction/Library.hs` | Top-level API: project discovery, library resolution, executable lookup |

Sources: `[src/full/Agda/Interaction/Library.hs:1-48]()`, `[src/full/Agda/Interaction/Library/Base.hs:1-10]()`, `[src/full/Agda/Interaction/Library/Parse.hs:1-30]()`

---

## The `.agda-lib` File Format

Each Agda library or project may contain a `.agda-lib` file at its root. The file has four optional fields:

```
name:    mylib-1.0
include: src
         more-src
depend:
  standard-library
  agda-categories
flags: --without-K
```

| Field | Description |
|-------|-------------|
| `name` | Symbolic library name, optionally versioned (e.g., `mylib-1.0`) |
| `include` | Directories to add to the include path (space-separated, one per line) |
| `depend` | Library names this library depends on (comma- or newline-separated) |
| `flags` | Default `OPTIONS` pragma applied to all files in the library |

Paths in `include` use `\` to escape spaces and backslashes. After parsing, relative paths are made absolute using the directory of the `.agda-lib` file via `parseLibFile` `[src/full/Agda/Interaction/Library/Parse.hs:128-136]()`.

Sources: `[src/full/Agda/Interaction/Library/Parse.hs:1-24]()`, `[src/full/Agda/Interaction/Library/Parse.hs:94-122]()`, `[src/full/Agda/Interaction/Library/Parse.hs:128-136]()`

---

## Data Structures

### `AgdaLibFile`

The central record representing a parsed `.agda-lib` file defined in `[src/full/Agda/Interaction/Library/Base.hs:158-179]()`:

| Field | Type | Description |
|-------|------|-------------|
| `_libName` | `LibName` | Symbolic name of the library |
| `_libFile` | `FilePath` | Path to the `.agda-lib` file itself |
| `_libAbove` | `Int` | How many directories above the current Agda file the `.agda-lib` is located |
| `_libIncludes` | `[FilePath]` | Absolute include paths |
| `_libDepends` | `[LibName]` | Dependencies (by name) |
| `_libPragmas` | `OptionsPragma` | Default options for all files in the library |

Lenses `libName`, `libFile`, `libAbove`, `libIncludes`, `libDepends`, `libPragmas` are provided for field access `[src/full/Agda/Interaction/Library/Base.hs:192-211]()`.

### `LibName`

Library names are structured into a base name and an optional list of version integers defined in `[src/full/Agda/Interaction/Library/Base.hs:46-82]()`:

```haskell
parseLibName "standard-library-1.7.2"
  == LibName "standard-library" [1, 7, 2]

parseLibName "mylib"
  == LibName "mylib" []
```

The `Ord` instance treats an **unversioned** name as greater than any versioned variant. This gives the ordering: `foo > foo-2.2 > foo-2.0.1 > foo-2 > foo-1.0`.

### `ProjectConfig`

Describes the project context for a file being checked defined in `[src/full/Agda/Interaction/Library/Base.hs:113-123]()`:

| Constructor | Meaning |
|-------------|---------|
| `ProjectConfig root file above` | A `.agda-lib` file was found at `root/file`, `above` directories up from the Agda file |
| `DefaultProjectConfig` | No `.agda-lib` file was found anywhere in the directory hierarchy |

### `OptionsPragma`

Holds the parsed content of a `flags:` field (or an `{-# OPTIONS #-}` pragma). It carries the option strings and the source `Range` for error reporting `[src/full/Agda/Interaction/Library/Base.hs:125-154]()`.

### `LibCache`

Caches resolved project configurations and parsed library files to avoid re-reading the filesystem `[src/full/Agda/Interaction/Library/Base.hs:335-343]()`:

| Field | Type | Purpose |
|-------|------|---------|
| `projectConfigs` | `Map FilePath ProjectConfig` | Canonical directory → `ProjectConfig` |
| `agdaLibFiles` | `Map FilePath AgdaLibFile` | Canonical path → parsed `AgdaLibFile` |

Sources: `[src/full/Agda/Interaction/Library/Base.hs:46-82]()`, `[src/full/Agda/Interaction/Library/Base.hs:158-211]()`, `[src/full/Agda/Interaction/Library/Base.hs:335-380]()`

---

## Core Data Structure Relationships

Diagram: Library Management Data Architecture (Natural Language Space to Code Entity Space)
```mermaid
classDiagram
    class AgdaLibFile {
        "_libName: LibName"
        "_libFile: FilePath"
        "_libAbove: Int"
        "_libIncludes: [FilePath]"
        "_libDepends: [LibName]"
        "_libPragmas: OptionsPragma"
    }
    class LibName {
        "libNameBase: Text"
        "libNameVersion: [Integer]"
    }
    class ProjectConfig {
        "ProjectConfig root file above"
        "DefaultProjectConfig"
    }
    class LibCache {
        "projectConfigs: Map FilePath ProjectConfig"
        "agdaLibFiles: Map FilePath AgdaLibFile"
    }
    class OptionsPragma {
        "pragmaStrings: [String]"
        "pragmaRange: Range"
    }

    AgdaLibFile --> LibName : "_libName"
    AgdaLibFile --> OptionsPragma : "_libPragmas"
    AgdaLibFile --> LibName : "_libDepends"
    LibCache --> ProjectConfig : "projectConfigs"
    LibCache --> AgdaLibFile : "agdaLibFiles"
```
Sources: `[src/full/Agda/Interaction/Library/Base.hs:46-211]()`

---

## Global Configuration Files

Agda uses three files stored in `$AGDA_DIR` (typically `~/.agda/`). Each file has a versioned variant (e.g., `libraries-2.7.0`) that takes precedence over the unversioned one `[src/full/Agda/Interaction/Library.hs:119-150]()`.

| File | Variable | Description |
|------|----------|-------------|
| `libraries` | `defaultLibraryFiles` | List of absolute paths to `.agda-lib` files |
| `defaults` | `defaultsFiles` | Library names active for all projects (no `.agda-lib`) |
| `executables` | `defaultExecutableFiles` | Paths to trusted executables for reflection |

`defaultLibraryFiles`, `defaultsFiles`, and `defaultExecutableFiles` are `List1 FilePath` values defined in `[src/full/Agda/Interaction/Library.hs:119-150]()`. The first file in the list that exists on disk is used.

Sources: `[src/full/Agda/Interaction/Library.hs:119-150]()`

---

## The `LibM` Monad and Error/Warning Infrastructure

The library API runs inside the `LibM` monad defined in `[src/full/Agda/Interaction/Library/Base.hs:326-353]()`:

```haskell
LibM = ExceptT LibErrors
         (WriterT [LibWarning]
           (StateT LibState IO))
```

The intermediate `LibErrorIO` monad is used internally; it collects both errors and warnings as `Either LibError LibWarning` values without throwing:

```haskell
LibErrorIO = WriterT LibErrWarns (StateT LibState IO)
```

`mkLibM` `[src/full/Agda/Interaction/Library.hs:96-104]()` bridges these two: it runs a `LibErrorIO` action, splits collected `LibErrWarns` into errors and warnings, re-emits warnings into `LibM`, and throws if any errors were collected.

Diagram: Monad Stack Infrastructure
```mermaid
flowchart TB
    IO["IO"] --> StateT["StateT LibState IO"]
    StateT --> WriterT["WriterT [LibWarning]"]
    WriterT --> ExceptT["ExceptT LibErrors"]
    ExceptT --> LibM["LibM a"]
    StateT --> WriterT2["WriterT LibErrWarns"]
    WriterT2 --> LibErrorIO["LibErrorIO a"]
```
Sources: `[src/full/Agda/Interaction/Library/Base.hs:326-353]()`, `[src/full/Agda/Interaction/Library.hs:96-104]()`

---

## Key API Functions

### Project Discovery

* `findProjectRoot` `[src/full/Agda/Interaction/Library.hs:313-316]`: Given a starting directory, walks parent directories until a `.agda-lib` file is found. Returns `Just root` or `Nothing`.
* `getAgdaLibFile` `[src/full/Agda/Interaction/Library.hs:320-325]`: Locates the `.agda-lib` file for the project rooted at `path` and parses it into `[AgdaLibFile]`. This function is called by `getAgdaLibFilesWithoutTopLevelModuleName` `[src/full/Agda/TypeChecking/Monad/Options.hs:166-171]()` which is then used by `getAgdaLibFiles` `[src/full/Agda/TypeChecking/Monad/Options.hs:147-151]()`.
* `getDefaultLibraries` `[src/full/Agda/Interaction/Library.hs:333-345]`: Returns `(dependencies, immediate include paths)` for a project root, consulting the global `defaults` file if no `.agda-lib` is found.

### Installed Libraries

* `getInstalledLibraries` `[src/full/Agda/Interaction/Library.hs:396-412]`: Reads the global `libraries` file and parses each listed `.agda-lib` file.

### Path Resolution

* `libraryIncludePaths` `[src/full/Agda/Interaction/Library.hs:516-550]`: Performs a worklist-style BFS over library dependencies, resolving `_libDepends` and collecting `_libIncludes`.

### Trusted Executables and Primitive Library

* `getTrustedExecutables` `[src/full/Agda/Interaction/Library.hs:470-480]`: Reads the `executables` file and returns a map from executable name (`Text`) to absolute path.
* `getPrimitiveLibDir` `[src/full/Agda/Interaction/Library.hs:112-117]`: Returns the absolute path to Agda's built-in `lib/prim/` directory.

Sources: `[src/full/Agda/Interaction/Library.hs:96-590]()`, `[src/full/Agda/TypeChecking/Monad/Options.hs:147-171]()`

---

## Library Name Resolution and Versioning

`findLib` and `findLib'` implement the version-aware matching rules defined in `[src/full/Agda/Interaction/Library.hs:552-589]()`:

1. If the requested name `x` is **unversioned** and an exact unversioned match exists → return that match.
2. If the requested name `x` is **unversioned** and no exact match exists → return all libraries with the highest matching version.
3. If the requested name `x` is **versioned** → return all libraries with the same (numeric-equivalent) version.

Sources: `[src/full/Agda/Interaction/Library.hs:552-589]()`

---

## Library Resolution Flow

The `setCommandLineOptions'` function `[src/full/Agda/TypeChecking/Monad/Options.hs:98-123]()` is responsible for setting up the include paths based on command-line options and library files. It first calls `setLibraryPaths` (which internally uses `getAgdaLibFile` and `getDefaultLibraries`) to determine library-related include paths, then combines them with other include paths.

Diagram: End-to-End Library Path Resolution (Code Entity Space)
```mermaid
flowchart TD
    SourceFile["SourceFile"] --> parseSource["parseSource"]
    parseSource --> srcProjectLibs["srcProjectLibs"]
    srcProjectLibs --> getAgdaLibFiles["getAgdaLibFiles"]
    getAgdaLibFiles --> getAgdaLibFilesWithoutTopLevelModuleName["getAgdaLibFilesWithoutTopLevelModuleName"]
    getAgdaLibFilesWithoutTopLevelModuleName --> libToTCM["libToTCM"]
    libToTCM --> getAgdaLibFile["getAgdaLibFile"]
    getAgdaLibFile --> findProjectRoot["findProjectRoot"]
    findProjectRoot --> ProjectConfig{"ProjectConfig"}
    ProjectConfig -- "ProjectConfig" --> parseLibFile["parseLibFile"]
    ProjectConfig -- "DefaultProjectConfig" --> readDefaultsFile["readDefaultsFile"]
    parseLibFile --> getDefaultLibraries["getDefaultLibraries"]
    readDefaultsFile --> getDefaultLibraries
    getDefaultLibraries --> getInstalledLibraries["getInstalledLibraries"]
    getInstalledLibraries --> libraryIncludePaths["libraryIncludePaths"]
    libraryIncludePaths --> ResolvedIncludePaths["ResolvedIncludePaths"]
    ResolvedIncludePaths --> setIncludeDirs["setIncludeDirs"]
    setIncludeDirs --> optAbsoluteIncludePaths["optAbsoluteIncludePaths"]
```
Sources: `[src/full/Agda/Interaction/Imports.hs:164]()`, `[src/full/Agda/TypeChecking/Monad/Options.hs:147-171]()`, `[src/full/Agda/TypeChecking/Monad/Options.hs:98-123]()`, `[src/full/Agda/Interaction/Library.hs:313-412]()`, `[src/full/Agda/Interaction/Library.hs:516-550]()`, `[src/full/Agda/Interaction/Library/Parse.hs:128-136]()`

---

## Built-in and Primitive Modules

These sets classify Agda's own library files defined in `[src/full/Agda/Interaction/Library.hs:163-235]()`:

| Set | Variable | Description |
|-----|----------|-------------|
| `primitiveModules` | `primitiveModules` | Auto-imported; `Agda/Primitive.agda` and `Agda/Primitive/Cubical.agda` |
| Safe builtins | `builtinModulesWithSafePostulates` | `Agda.Builtin.*` files whose postulates are safe under `--safe` |
| Unsafe builtins | `builtinModulesWithUnsafePostulates` | `Agda.Builtin.TrustMe` and `Agda.Builtin.Equality.Rewrite` |
| All builtins | `builtinModules` | Union of the two above |

`classifyBuiltinModule_` `[src/full/Agda/Interaction/Library.hs:229-235]()` takes the primitive lib directory and an absolute file path, relativizes the path, and returns `Maybe IsBuiltinModule`. This function is used by `Agda.TypeChecking.Monad.State.classifyBuiltinModule_` `[src/full/Agda/TypeChecking/Monad/State.hs:23]()` to determine if a module is built-in.

Sources: `[src/full/Agda/Interaction/Library.hs:155-235]()`, `[src/full/Agda/TypeChecking/Monad/State.hs:23]()`

---

## Error and Warning Types

`LibError` wraps an optional `LibPositionInfo` and a `LibError'` value defined in `[src/full/Agda/Interaction/Library/Base.hs:246-278]()`. Parse errors are handled by `LibParseError` defined in `[src/full/Agda/Interaction/Library/Base.hs:282-300]()`.

Sources: `[src/full/Agda/Interaction/Library/Base.hs:219-320]()`

---

## Parser Internals

The parser in `Agda.Interaction.Library.Parse` has two stages:
1. `parseGeneric` `[src/full/Agda/Interaction/Library/Parse.hs:207-210]`: Reads file into `GenericFile`.
2. `fromGeneric'` `[src/full/Agda/Interaction/Library/Parse.hs:159-180]`: Matches entries against `agdaLibFields`.

Sources: `[src/full/Agda/Interaction/Library/Parse.hs:57-151]()`

---

## Caching Mechanism

`LibCache` maintains `projectConfigs` and `agdaLibFiles` using `canonicalizePath` to normalize paths `[src/full/Agda/Interaction/Library/Base.hs:335-380]()`.

Sources: `[src/full/Agda/Interaction/Library/Base.hs:335-380]()`

---

# Page: Command-Line Options and Warnings

# Command-Line Options and Warnings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [doc/user-manual/tools/command-line-options.rst](doc/user-manual/tools/command-line-options.rst)
- [src/full/Agda/Interaction/Highlighting/Generate.hs](src/full/Agda/Interaction/Highlighting/Generate.hs)
- [src/full/Agda/Interaction/Options/Base.hs](src/full/Agda/Interaction/Options/Base.hs)
- [src/full/Agda/Interaction/Options/Default.hs](src/full/Agda/Interaction/Options/Default.hs)
- [src/full/Agda/Interaction/Options/Lenses.hs](src/full/Agda/Interaction/Options/Lenses.hs)
- [src/full/Agda/Interaction/Options/Types.hs](src/full/Agda/Interaction/Options/Types.hs)
- [src/full/Agda/Interaction/Options/Warnings.hs](src/full/Agda/Interaction/Options/Warnings.hs)
- [src/full/Agda/TypeChecking/Conversion/Pure.hs](src/full/Agda/TypeChecking/Conversion/Pure.hs)
- [src/full/Agda/TypeChecking/Pretty/Warning.hs](src/full/Agda/TypeChecking/Pretty/Warning.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Errors.hs](src/full/Agda/TypeChecking/Serialise/Instances/Errors.hs)
- [src/full/Agda/TypeChecking/Warnings.hs](src/full/Agda/TypeChecking/Warnings.hs)
- [test/Internal/Interaction/Options.hs](test/Internal/Interaction/Options.hs)

</details>



This page documents Agda's command-line option system: the data types that represent options (`CommandLineOptions` and `PragmaOptions`), how options are parsed from the command line and from source-file pragmas, the warning configuration machinery (`WarningMode`), and how specific flags such as `--safe`, `--without-K`, and `--erasure` alter type-checking behavior.

For the library system that supplies default flags from `.agda-lib` files, see [Library Management](#5.3). For the module loading system that applies per-file options, see [Import and Module Loading](#5.2).

---

## Core Data Types

Options are represented by two distinct record types. The separation exists because `PragmaOptions` fields can also be set inside source files via `{-# OPTIONS ... #-}`, while the outer `CommandLineOptions` fields cannot.

### Option Type Hierarchy

```mermaid
classDiagram
    class CommandLineOptions {
        "optInputFile : Maybe FilePath"
        "optIncludePaths : [FilePath]"
        "optAbsoluteIncludePaths : [AbsolutePath]"
        "optLibraries : [LibName]"
        "optGHCiInteraction : Bool"
        "optJSONInteraction : Bool"
        "optOnlyScopeChecking : Bool"
        "optParallelChecking : Parallelism"
        "optDiagnosticsColour : DiagnosticsColours"
        "optPragmaOptions : PragmaOptions"
    }
    class PragmaOptions {
        "_optSafe : WithDefault Bool"
        "_optWithoutK : WithDefault Bool"
        "_optErasure : WithDefault Bool"
        "_optCubical : Maybe Cubical"
        "_optWarningMode : WarningMode"
        "_optTerminationDepth : CutOff"
        "_optPositivityCheck : WithDefault Bool"
        "_optUniverseCheck : WithDefault Bool"
        "_optRewriting : WithDefault Bool"
    }
    class WarningMode {
        "_warningSet : Set WarningName"
        "_warn2Error : Bool"
    }
    CommandLineOptions --> PragmaOptions : "contains"
    PragmaOptions --> WarningMode : "contains"
```
Sources: [src/full/Agda/Interaction/Options/Types.hs:41-147](), [src/full/Agda/Interaction/Options/Base.hs:10-35]()

### Natural Language to Code Entity Space: Option Architecture

```mermaid
flowchart TB
    CLIUser["User Command Line Arguments"] --> Parser["OptM Parser\nAgda.Interaction.Options.Base"]
    PragmaUser["Source File Pragma\n{-# OPTIONS ... #-}"] --> ParserPragma["parsePragmaOptions\nAgda.Interaction.Options.Base"]
    Parser --> OptRecord["CommandLineOptions Record\nAgda.Interaction.Options.Types"]
    ParserPragma --> PragmaRecord["PragmaOptions Record\nAgda.Interaction.Options.Types"]
    OptRecord --> TCStateSetup["setCommandLineOptions\nAgda.TypeChecking.Monad.Options"]
    PragmaRecord --> TCPragmaSetup["setPragmaOptions\nAgda.TypeChecking.Monad.Options"]
```
Sources: [src/full/Agda/Interaction/Options/Base.hs:10-25](), [src/full/Agda/Interaction/Options/Types.hs:41-147]()

### `CommandLineOptions`

Defined in `[src/full/Agda/Interaction/Options/Types.hs]().` Holds every option that can only come from the command line: input file path, include directories, library configuration, interaction mode flags, and parallel checking settings (`optParallelChecking`) `[src/full/Agda/Interaction/Options/Types.hs:41-102]()`. It embeds a `PragmaOptions` value in its `optPragmaOptions` field.

Sources: [src/full/Agda/Interaction/Options/Types.hs:41-102](), [src/full/Agda/Interaction/Options/Base.hs:10-35]()

### `PragmaOptions`

Also defined in `[src/full/Agda/Interaction/Options/Types.hs]()`. Contains all options that can appear either on the command line or in `{-# OPTIONS ... #-}` pragmas. Fields use `WithDefault a` (from `Agda.Utils.WithDefault`) which distinguishes between `Default` (inherited from context) and `Value a` (explicitly set by the user) `[src/full/Agda/Interaction/Options/Types.hs:107-147]()`.

Accessor functions strip the `WithDefault` wrapper and return plain types. For example, `optSafe :: PragmaOptions -> Bool` collapses the default `[src/full/Agda/Interaction/Options/Base.hs:159-160]()`. Lens-based accessors like `lensOptSafe` operate on `WithDefault Bool` directly `[src/full/Agda/Interaction/Options/Base.hs:96-96]()`.

Sources: [src/full/Agda/Interaction/Options/Base.hs:96-193](), [src/full/Agda/Interaction/Options/Types.hs:107-147]()

### `WarningMode`

Defined in `[src/full/Agda/Interaction/Options/Warnings.hs]()`. It consists of two components `[src/full/Agda/Interaction/Options/Warnings.hs:56-60]()`:

| Field | Type | Meaning |
|---|---|---|
| `_warningSet` | `Set WarningName` | The set of warnings currently enabled |
| `_warn2Error` | `Bool` | Whether all enabled warnings are treated as fatal errors |

The `WarningName` type is an enumeration of every known warning. The `lensSingleWarning :: WarningName -> Lens' WarningMode Bool` lens toggles a single warning within the mode `[src/full/Agda/Interaction/Options/Warnings.hs:72-74]()`.

Sources: [src/full/Agda/Interaction/Options/Warnings.hs:56-74]()

---

## Option Parsing Pipeline

### Option Parsing Data Flow

```mermaid
flowchart TD
    A["CLI argv"] --> B["parseBackendOptions\nAgda.Compiler.Backend"]
    B --> C["runOptM / getOpt'\nOptions/Base.hs"]
    C --> D["CommandLineOptions"]
    D --> E["runAgdaWithOptions\nAgda.Main"]
    E --> F["initialSetup: setCommandLineOptions\nMonad/Options.hs"]
    F --> G["stPersistentOptions\nin PersistentTCState"]
    F --> H["setPragmaOptions\nMonad/Options.hs"]
    H --> I["stPragmaOptions\nin TCState"]
    J[".agda-lib flags\n_libPragmas"] --> K["srcDefaultPragmas\nImports.hs"]
    L["{-# OPTIONS #-}\nOptionsPragma"] --> M["srcFilePragmas\nImports.hs"]
    K --> N["setOptionsFromSourcePragmas\nImports.hs"]
    M --> N
    N --> O["parsePragmaOptions\nOptions/Base.hs"]
    O --> H
```
Sources: [src/full/Agda/Interaction/Options/Base.hs:23-25](), [src/full/Agda/Interaction/Options/Types.hs:41-102]()

### Step 1: Command-Line Parsing

Argument parsing is driven by `runOptM`, running over `getOpt'` from `Agda.Utils.GetOpt` `[src/full/Agda/Interaction/Options/Base.hs:214-216]()`. The result is either an error or a `(backends, CommandLineOptions)` pair together with a list of `OptionWarning` values.

Option groups are defined in `optionGroups` (in `Options/Base.hs`), which maps group names to `[OptDescr]` lists `[src/full/Agda/Interaction/Options/Base.hs:31-31]()`. These are used both for parsing and for `--help` output generation `[doc/user-manual/tools/command-line-options.rst:44-60]()`.

Sources: [src/full/Agda/Interaction/Options/Base.hs:31-216](), [doc/user-manual/tools/command-line-options.rst:44-60]()

### Step 2: Initial Setup

After parsing, command-line options are stored via `setCommandLineOptions` `[src/full/Agda/Interaction/Options/Lenses.hs:55-74]()`. This function:

1. Resolves relative include paths to absolute paths `[src/full/Agda/Interaction/Options/Types.hs:44-46]()`.
2. Stores the result in `stPersistentOptions` of `PersistentTCState` `[src/full/Agda/Interaction/Options/Lenses.hs:64-67]()`.
3. Sets the embedded `PragmaOptions` via `setPragmaOptions` `[src/full/Agda/Interaction/Options/Lenses.hs:90-93]()`.

Sources: [src/full/Agda/Interaction/Options/Lenses.hs:55-105](), [src/full/Agda/Interaction/Options/Types.hs:41-46]()

### Step 3: Per-File Pragma Processing

When loading a module, `parsePragmaOptions` parses option strings in the context of the current `CommandLineOptions`, yielding an updated `PragmaOptions` `[src/full/Agda/Interaction/Options/Base.hs:23-23]()`.

Sources: [src/full/Agda/Interaction/Options/Base.hs:23-23]()

---

## Warning Configuration System

### Natural Language to Code Entity Space: Warning Pipeline

```mermaid
flowchart LR
    CLIArg["-W flag input"] --> UpdateFn["warningModeUpdate\nAgda.Interaction.Options.Warnings"]
    UpdateFn --> WMode["WarningMode\n{ _warningSet, _warn2Error }\nAgda.Interaction.Options.Warnings"]
    WMode --> StateStore["stPragmaOptions\nAgda.TypeChecking.Monad.Base"]
    Raised["raiseWarning\nTCM monad"] --> CheckFltr["applyFlagsToTCWarnings\nAgda.TypeChecking.Pretty.Warning"]
    StateStore --> CheckFltr
    CheckFltr --> ErrConv{"_warn2Error == True?"}
    ErrConv -- "Yes" --> TurnErr["tcWarningsToError\nAgda.TypeChecking.Pretty.Warning"]
    ErrConv -- "No" --> Display["Emit Warning Message"]
```
Sources: [src/full/Agda/Interaction/Options/Warnings.hs:54-140](), [src/full/Agda/TypeChecking/Pretty/Warning.hs:3-16]()

### Warning Names and Groups

`WarningName` (in `Options/Warnings.hs`) is an enumeration of all warning constructors `[src/full/Agda/Interaction/Options/Warnings.hs:22-24]()`. Each has a string name (e.g., `TerminationIssue_`, `UnreachableClauses_`).

Named warning sets are defined in `warningSets` `[src/full/Agda/Interaction/Options/Warnings.hs:147-151]()`:

| Set name | Contents |
|---|---|
| `"all"` | All known warnings |
| `"warn"` | Default curated set |
| `"error"` | Warnings that are actually errors and cannot be disabled |
| `"ignore"` | Empty set |

Some warnings in `errorWarnings` are unconditionally fatal and cannot be removed from the active set regardless of `-W` flags `[src/full/Agda/Interaction/Options/Warnings.hs:166-205]()`.

Sources: [src/full/Agda/Interaction/Options/Warnings.hs:22-205]()

### Promotion and Filtering

`applyFlagsToTCWarnings :: [TCWarning] -> TCM [TCWarning]` (in `[src/full/Agda/TypeChecking/Pretty/Warning.hs]()`) filters the accumulated `TCWarning` list against the current `WarningMode` `[src/full/Agda/TypeChecking/Pretty/Warning.hs:3-5]()`. If `_warn2Error` is set, it calls `tcWarningsToError` which converts the surviving warnings into hard type errors `[src/full/Agda/TypeChecking/Pretty/Warning.hs:15-15]()`.

Sources: [src/full/Agda/TypeChecking/Pretty/Warning.hs:3-16]()

---

## Option Consistency, Propagation, and Implied Options

### Implied Options

`ImpliedPragmaOption` (defined in `Options/Base.hs`) records logical implication between options `[src/full/Agda/Interaction/Options/Base.hs:38-39]()`. `impliedPragmaOptions` lists them all `[src/full/Agda/Interaction/Options/Base.hs:39-39]()`. For example, `--erase-record-parameters` implies `--erasure`.

Sources: [src/full/Agda/Interaction/Options/Base.hs:38-39]()

### Infective and Coinfective Options

Options are classified by how they propagate across module boundaries in `infectiveCoinfectiveOptions` `[src/full/Agda/Interaction/Options/Base.hs:35-37]()`:

```mermaid
flowchart LR
    subgraph "Infective (propagates upward)"
        direction TB
        A["importing module\nmust also declare option"]
        B["imported module\nuses --prop / --two-level"]
        B --> A
    end
    subgraph "Coinfective (propagates downward)"
        direction TB
        C["importing module\ndeclares --safe\n/ --without-K"]
        D["all imported modules\nmust also declare it"]
        C --> D
    end
```
Sources: [src/full/Agda/Interaction/Options/Base.hs:35-37]()

| Option | Direction | Meaning |
|---|---|---|
| `--prop` | Infective | Importing a `--prop` module forces the importer to declare `--prop` |
| `--safe` | Coinfective | A `--safe` module may only import other `--safe` modules |
| `--without-K` | Coinfective | A `--without-K` module may only import `--without-K` modules |

Sources: [src/full/Agda/Interaction/Options/Base.hs:35-37]()

---

## Key Pragma Options and Type-Checking Effects

The following options materially alter how the type checker behaves:

| Option flag | Accessor | Effect |
|---|---|---|
| `--safe` | `optSafe` | Disables `postulate` and unsafe pragmas `[src/full/Agda/Interaction/Options/Base.hs:159-160]()` |
| `--without-K` | `optWithoutK` | Disables axiom K; restricts dependent pattern matching `[src/full/Agda/Interaction/Options/Base.hs:139-139]()` |
| `--erasure` | `optErasure` | Enforces explicit erasure annotations `[src/full/Agda/Interaction/Options/Base.hs:147-147]()` |
| `--cubical` | `optCubical` | Enables Cubical Agda primitives `[src/full/Agda/Interaction/Options/Base.hs:186-186]()` |
| `--rewriting` | `optRewriting` | Enables `REWRITE` rules `[src/full/Agda/Interaction/Options/Base.hs:149-150]()` |
| `--parallel` | `optParallelChecking` | Type-checks imported modules in parallel `[src/full/Agda/Interaction/Options/Types.hs:100-101]()` |
| `--termination-depth=N` | `optTerminationDepth` | Max depth for termination checker `[src/full/Agda/Interaction/Options/Base.hs:192-192]()` |

Sources: [src/full/Agda/Interaction/Options/Base.hs:139-192](), [src/full/Agda/Interaction/Options/Types.hs:100-101]()

---

## `--print-options` and Bash Completion

The `--print-options` flag triggers printing of all options for bash completion purposes `[src/full/Agda/Interaction/Options/Types.hs:61-63]()`. Both shell completion and option printing rely on enumerating `OptDescr` definitions.

Sources: [src/full/Agda/Interaction/Options/Types.hs:61-63]()

---

# Page: Auto Proof Search (Mimer)

# Auto Proof Search (Mimer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/tools/auto.rst](doc/user-manual/tools/auto.rst)
- [src/full/Agda/Mimer/Mimer.hs](src/full/Agda/Mimer/Mimer.hs)
- [src/full/Agda/Mimer/Monad.hs](src/full/Agda/Mimer/Monad.hs)
- [src/full/Agda/Mimer/Types.hs](src/full/Agda/Mimer/Types.hs)
- [src/full/Agda/TypeChecking/Empty.hs](src/full/Agda/TypeChecking/Empty.hs)
- [src/full/Agda/TypeChecking/Empty.hs-boot](src/full/Agda/TypeChecking/Empty.hs-boot)
- [test/Interaction/Issue7972.agda](test/Interaction/Issue7972.agda)
- [test/Interaction/Issue7972.in](test/Interaction/Issue7972.in)
- [test/Interaction/Issue7972.out](test/Interaction/Issue7972.out)
- [test/Interaction/Issue8609.out](test/Interaction/Issue8609.out)
- [test/Interaction/Issue8783.agda](test/Interaction/Issue8783.agda)
- [test/Interaction/Issue8783.in](test/Interaction/Issue8783.in)
- [test/Interaction/Issue8783.out](test/Interaction/Issue8783.out)
- [test/Interaction/Issue8815.agda](test/Interaction/Issue8815.agda)
- [test/Interaction/Issue8815.in](test/Interaction/Issue8815.in)
- [test/Interaction/Issue8815.out](test/Interaction/Issue8815.out)

</details>



The **Mimer** auto-proof search system is Agda's built-in engine for automatically finding terms that satisfy a given goal type [src/full/Agda/Mimer/Mimer.hs:1-3](). Triggered interactively via the Emacs keybinding `C-c C-a`, Mimer explores the search space of possible Agda terms by applying local variables, global definitions, let bindings, and recursive calls [src/full/Agda/Mimer/Mimer.hs:1-25](). It completely replaced the older **Agsy** system, providing a tighter, natively integrated, and cost-aware search mechanism within the Agda type checker [src/full/Agda/Mimer/Mimer.hs:1-3](), [doc/user-manual/tools/auto.rst:21]().

---

## System Overview and Entry Point

Mimer is initiated through the `mimer` function, which acts as the primary entry point for interactive proof search [src/full/Agda/Mimer/Mimer.hs:93-102](). It operates within any monad satisfying `MonadTCM` and utilizes its own specialized `SM` (`ReaderT SearchOptions TCM`) monad for search-specific state management [src/full/Agda/Mimer/Mimer.hs:96-101](), [src/full/Agda/Mimer/Monad.hs:54]().

### The Mimer Entry Flow
When a user requests an auto-fill (`C-c C-a`), the system performs the following sequence:
1.  **Goal Initialization**: It identifies the interaction point (`InteractionId`), looks up its corresponding meta-variable (`MetaId`), and configures meta-variable occurs-check settings via `setMetaOccursCheck` [src/full/Agda/Mimer/Mimer.hs:146-151]().
2.  **Component Gathering**: It scans the typing context, local definitions, and signature scopes for available building blocks (`BaseComponents`) [src/full/Agda/Mimer/Types.hs:97-112]().
3.  **Branching Search**: It enters a cost-based search loop via `runSearch`, traversing a min-priority queue of `SearchBranch` elements ordered by accumulated cost [src/full/Agda/Mimer/Mimer.hs:110](), [src/full/Agda/Mimer/Types.hs:52-69]().

```mermaid
graph TD
    subgraph "Interaction Space"
        User["User (C-c C-a)"]
    end

    subgraph "Agda.Mimer.Mimer.hs"
        EntryPoint["mimer"]
        RunSearch["runSearch"]
    end

    subgraph "Agda.Mimer.Monad.hs"
        SM["SM (ReaderT SearchOptions TCM)"]
    end

    subgraph "Agda.TypeChecking.Monad"
        TCM["TCM"]
        MetaVars["lookupLocalMeta"]
    end

    User -->|triggers| EntryPoint
    EntryPoint -->|calls mimer norm ii rng argStr| RunSearch
    RunSearch -->|runs within| SM
    SM -->|inspects meta| MetaVars
    EntryPoint -->|measures time| TCM
```
Sources: [src/full/Agda/Mimer/Mimer.hs:93-112](), [src/full/Agda/Mimer/Monad.hs:54]()

---

## Search Strategy and Cost-Based Branching

Mimer manages multiple search branches concurrently using a min-priority queue (`MinQueue SearchBranch`) ordered by cost (`sbCost`) [src/full/Agda/Mimer/Mimer.hs:39-40](), [src/full/Agda/Mimer/Types.hs:52-69]().

### Branch Refinement Loop
The core algorithm iteratively pops the lowest-cost `SearchBranch`, extracts its next target goal using `nextGoal`, and attempts to refine that goal with available components [src/full/Agda/Mimer/Mimer.hs:15-20](), [src/full/Agda/Mimer/Types.hs:80-86](). Successful refinements assign terms to metavariables via `assignMeta` and enqueue newly generated subgoals [src/full/Agda/Mimer/Monad.hs:82-96]().

```mermaid
graph TD
    subgraph "Agda.Mimer.Mimer.hs"
        RunSearch["runSearch"]
    end

    subgraph "Agda.Mimer.Types.hs"
        MinQueue["MinQueue SearchBranch"]
        NextGoal["nextGoal"]
        Branch["SearchBranch"]
    end

    subgraph "Agda.Mimer.Monad.hs"
        AssignMeta["assignMeta"]
    end

    RunSearch -->|initializes queue| MinQueue
    MinQueue -->|extracts lowest cost| Branch
    Branch -->|calls| NextGoal
    NextGoal -->|selects goal| Refine["Refine Goal with Components"]
    Refine -->|success| AssignMeta
    AssignMeta -->|pushes new subgoals| MinQueue
```
Sources: [src/full/Agda/Mimer/Mimer.hs:15-20](), [src/full/Agda/Mimer/Types.hs:52-86](), [src/full/Agda/Mimer/Monad.hs:82-96]()

Sources: [src/full/Agda/Mimer/Mimer.hs:15-20](), [src/full/Agda/Mimer/Types.hs:52-86]()

---

## Component Gathering and Ranking

Before running the search, Mimer collects available components into a `BaseComponents` record [src/full/Agda/Mimer/Types.hs:97-112](). Components represent the building blocks that can inhabit types during search.

### Component Categories
-   **`hintFns`**: Global functions in scope supplied as hints or defaults [src/full/Agda/Mimer/Types.hs:98]().
-   **`hintDataTypes` / `hintRecordTypes`**: Inductive datatypes and record types [src/full/Agda/Mimer/Types.hs:99-101]().
-   **`hintAxioms` / `hintLevel`**: Postulates and universe level calculation tools [src/full/Agda/Mimer/Types.hs:101-103]().
-   **`hintProjections`**: Record field projections [src/full/Agda/Mimer/Types.hs:105]().
-   **`hintLetVars`**: Let-bound variables present in the typing context [src/full/Agda/Mimer/Types.hs:110]().
-   **`hintRecVars`**: Recursive call candidates and local variables [src/full/Agda/Mimer/Types.hs:111]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Scope["Scope.everythingInScope"]
        Ctx["getContextTerms"]
        Rec["isRecord"]
        Data["isDataOrRecord"]
        Lvl["getBuiltinName builtinLevel"]
    end

    subgraph "Agda.Mimer.Monad"
        Collect["collectComponents"]
        LocalVars["getLocalVarTerms"]
        RecInfo["getRecordInfo"]
        ScopeNames["getEverythingInScope"]
    end

    subgraph "Agda.Mimer.Types"
        BaseComp["BaseComponents"]
        Comp["Component"]
    end

    Scope -->|extracts names| ScopeNames
    Ctx -->|extracts terms| LocalVars
    Rec -->|inspects record| RecInfo
    Data -->|checks datatype| Collect
    Lvl -->|detects level| Collect

    ScopeNames --> Collect
    LocalVars --> Collect
    RecInfo --> Collect

    Collect --> BaseComp
    BaseComp --> Comp
```
Sources: [src/full/Agda/Mimer/Types.hs:97-125](), [src/full/Agda/Mimer/Monad.hs:60-76](), [src/full/Agda/Mimer/Monad.hs:97-108](), [src/full/Agda/Mimer/Monad.hs:143-165]()

---

## SearchBranch and Goal Structures

The state of an active search path is captured by `SearchBranch`, while individual unsolved metavariables are tracked via `Goal` [src/full/Agda/Mimer/Types.hs:52-74]().

### Data Definitions
-   **`Goal`**: Wraps a target `MetaId` (`goalMeta`) representing an open hole to be filled [src/full/Agda/Mimer/Types.hs:70-74]().
-   **`SearchBranch`**: Contains:
    -   `sbTCState`: The type-checking state (`TCState`) at this branch point [src/full/Agda/Mimer/Types.hs:53]().
    -   `sbGoals`: The list of remaining `Goal`s to solve [src/full/Agda/Mimer/Types.hs:54]().
    -   `sbCost`: Accumulated integer cost of the branch (`sbCost`) [src/full/Agda/Mimer/Types.hs:55]().
    -   `sbCache`: A component cache indexed by `CheckpointId` [src/full/Agda/Mimer/Types.hs:56]().
    -   `sbComponentsUsed`: Mapping of component names to usage counts [src/full/Agda/Mimer/Types.hs:57]().

Sources: [src/full/Agda/Mimer/Types.hs:52-74]()

---

## Mimer vs. Agsy

Mimer succeeds the older **Agsy** backend, introducing several fundamental architectural improvements:
-   **Native Haskell Implementation**: Agsy was implemented as an external tool communicating over pipes, whereas Mimer is written entirely in Haskell within Agda's codebase (`Agda.Mimer`) [src/full/Agda/Mimer/Mimer.hs:1-3]().
-   **Direct TCM Integration**: Mimer runs directly inside the Type Checking Monad (`TCM`), allowing immediate execution of Agda's internal reduction engines (`reduce`), normalization (`normalForm`), metavariable assignment (`assignMeta`), and internal type checking (`checkInternal`) [src/full/Agda/Mimer/Mimer.hs:50-56](), [src/full/Agda/Mimer/Monad.hs:30-40]().
-   **Advanced Heuristics**: Improved support for record structures, equality proofs, pattern matching constraints, and coinductive typing [doc/user-manual/tools/auto.rst:69-87]().

Sources: [src/full/Agda/Mimer/Mimer.hs:1-3](), [src/full/Agda/Mimer/Monad.hs:30-40](), [doc/user-manual/tools/auto.rst:69-87]()

---

# Page: Error Messages and Pretty Printing

# Error Messages and Pretty Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/Base.hs](src/full/Agda/Interaction/Base.hs)
- [src/full/Agda/Interaction/EmacsCommand.hs](src/full/Agda/Interaction/EmacsCommand.hs)
- [src/full/Agda/Interaction/EmacsTop.hs](src/full/Agda/Interaction/EmacsTop.hs)
- [src/full/Agda/Interaction/Highlighting/Common.hs](src/full/Agda/Interaction/Highlighting/Common.hs)
- [src/full/Agda/Interaction/Highlighting/Emacs.hs](src/full/Agda/Interaction/Highlighting/Emacs.hs)
- [src/full/Agda/Interaction/Highlighting/JSON.hs](src/full/Agda/Interaction/Highlighting/JSON.hs)
- [src/full/Agda/Interaction/JSON.hs](src/full/Agda/Interaction/JSON.hs)
- [src/full/Agda/Interaction/JSONTop.hs](src/full/Agda/Interaction/JSONTop.hs)
- [src/full/Agda/Interaction/Response.hs](src/full/Agda/Interaction/Response.hs)
- [src/full/Agda/Interaction/Response/Base.hs](src/full/Agda/Interaction/Response/Base.hs)
- [src/full/Agda/Mimer/Options.hs](src/full/Agda/Mimer/Options.hs)
- [src/full/Agda/Syntax/Common/Aspect.hs](src/full/Agda/Syntax/Common/Aspect.hs)
- [src/full/Agda/Syntax/Common/Pretty.hs](src/full/Agda/Syntax/Common/Pretty.hs)
- [src/full/Agda/Syntax/Common/Pretty/ANSI.hs](src/full/Agda/Syntax/Common/Pretty/ANSI.hs)
- [src/full/Agda/Syntax/Concrete/Definitions/Errors.hs](src/full/Agda/Syntax/Concrete/Definitions/Errors.hs)
- [src/full/Agda/TypeChecking/DisplayForm.hs](src/full/Agda/TypeChecking/DisplayForm.hs)
- [src/full/Agda/TypeChecking/Pretty/Constraint.hs](src/full/Agda/TypeChecking/Pretty/Constraint.hs)
- [src/full/Agda/TypeChecking/Rules/Display.hs](src/full/Agda/TypeChecking/Rules/Display.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/General.hs](src/full/Agda/TypeChecking/Serialise/Instances/General.hs)
- [src/full/Agda/Utils/DocTree.hs](src/full/Agda/Utils/DocTree.hs)
- [src/full/Agda/Utils/IO/Terminal.hs](src/full/Agda/Utils/IO/Terminal.hs)
- [src/full/Agda/Utils/Monoid.hs](src/full/Agda/Utils/Monoid.hs)
- [src/full/Agda/Utils/Range.hs](src/full/Agda/Utils/Range.hs)
- [src/full/Agda/Utils/RangeMap.hs](src/full/Agda/Utils/RangeMap.hs)
- [test/Fail/ConstructorHeadedDivergenceIn2-2-10.err](test/Fail/ConstructorHeadedDivergenceIn2-2-10.err)
- [test/Fail/DontPrune.err](test/Fail/DontPrune.err)
- [test/Fail/Issue118Comment9.err](test/Fail/Issue118Comment9.err)
- [test/Fail/Issue1692.err](test/Fail/Issue1692.err)
- [test/Fail/Issue1982.err](test/Fail/Issue1982.err)
- [test/Fail/Issue2120.agda](test/Fail/Issue2120.agda)
- [test/Fail/Issue2120.err](test/Fail/Issue2120.err)
- [test/Fail/Issue2450.agda](test/Fail/Issue2450.agda)
- [test/Fail/Issue2450.err](test/Fail/Issue2450.err)
- [test/Fail/Issue2944.err](test/Fail/Issue2944.err)
- [test/Fail/Issue3114.agda](test/Fail/Issue3114.agda)
- [test/Fail/Issue3114.err](test/Fail/Issue3114.err)
- [test/Fail/Issue3882.agda](test/Fail/Issue3882.agda)
- [test/Fail/Issue3882.err](test/Fail/Issue3882.err)
- [test/Fail/Issue399.err](test/Fail/Issue399.err)
- [test/Fail/Issue483.err](test/Fail/Issue483.err)
- [test/Fail/Issue585t.err](test/Fail/Issue585t.err)
- [test/Fail/Issue796.err](test/Fail/Issue796.err)
- [test/Fail/Issue796o.err](test/Fail/Issue796o.err)
- [test/Fail/Issue920a.err](test/Fail/Issue920a.err)
- [test/Fail/JasonReedPruning.err](test/Fail/JasonReedPruning.err)
- [test/Fail/MetaOccursInItself.err](test/Fail/MetaOccursInItself.err)
- [test/Fail/PruningNonMillerPatternFail.err](test/Fail/PruningNonMillerPatternFail.err)
- [test/Internal/Syntax/Position.hs](test/Internal/Syntax/Position.hs)
- [test/Internal/Utils/RangeMap.hs](test/Internal/Utils/RangeMap.hs)
- [test/Succeed/Issue2759.agda](test/Succeed/Issue2759.agda)
- [test/Succeed/Issue2759.warn](test/Succeed/Issue2759.warn)
- [test/Succeed/Issue2858-invalid.warn](test/Succeed/Issue2858-invalid.warn)
- [test/Succeed/Issue501.agda](test/Succeed/Issue501.agda)
- [test/Succeed/Issue6945.agda](test/Succeed/Issue6945.agda)
- [test/Succeed/Issue6945.warn](test/Succeed/Issue6945.warn)
- [test/Succeed/Issue8423.agda](test/Succeed/Issue8423.agda)
- [test/Succeed/PrimitiveInstance.agda](test/Succeed/PrimitiveInstance.agda)
- [test/Succeed/PrimitiveInstance.warn](test/Succeed/PrimitiveInstance.warn)

</details>



This section documents the infrastructure responsible for rendering terms, errors, and warnings in Agda. It covers the annotated pretty-printing system (`Doc` and `DocTree`), terminal colorization via ANSI SGR codes, error message definitions and categorization, call stack contextualization, display forms, and the golden-file test expectations (`.err` and `.out`) used to verify diagnostic output.

---

## 1. Purpose and Scope

Agda's diagnostics and display pipeline bridges internal compiler representations (such as terms, types, constraints, and scope contexts) and external output channels (Emacs, the Language Server Protocol, JSON repls, and CLI standard output). This page outlines how:
- Terms and messages are formatted with syntax-highlighting annotations using `Doc` and `DocTree` [src/full/Agda/Syntax/Common/Pretty.hs:58-64]().
- Errors and warnings are structured, categorized, and named via `Errors.hs` modules [src/full/Agda/Syntax/Concrete/Definitions/Errors.hs:34-88]().
- Internal terms are adjusted for user presentation using display forms (`DisplayForm`) [src/full/Agda/TypeChecking/DisplayForm.hs:36-49]().
- Diagnostic outputs are verified using golden test files (`.err` and `.out`).

Sources: `src/full/Agda/Syntax/Common/Pretty.hs`, `src/full/Agda/Syntax/Concrete/Definitions/Errors.hs`, `src/full/Agda/TypeChecking/DisplayForm.hs`

---

## 2. The Pretty Printing Infrastructure (`Doc` and `DocTree`)

Agda relies on an annotated pretty-printing library built over HughesPJ documents (`Text.PrettyPrint.Annotated`), where annotations are explicitly typed by `Aspects` to preserve syntax highlighting and semantic links [src/full/Agda/Syntax/Common/Pretty.hs:58-61](). 

The `Doc` type alias represents documents decorated with `Aspects`:
```haskell
type Doc = P.Doc Aspects
```
[src/full/Agda/Syntax/Common/Pretty.hs:61-64]()

To transmit formatted outputs across process boundaries (such as to Emacs or LSP) while retaining syntactic and error metadata, Agda defines a lightweight intermediate tree representation called `DocTree` [src/full/Agda/Utils/DocTree.hs:53-58]():

```haskell
data DocTree ann
  = Node ann [DocTree ann]
  | Text Text
  deriving (Generic, Show)
```
[src/full/Agda/Utils/DocTree.hs:53-58]()

Documents can be converted into document trees via a right-to-left automaton (`renderToTree` and `renderToTree'`) [src/full/Agda/Utils/DocTree.hs:109-157](), which parses the markup stream from `fullRenderAnn` and constructs properly bracketed syntax nodes.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Pretty-Print Document Request"]
      B["Structured Error Message"]
    end

    subgraph "Code Entity Space"
      C["Agda.Syntax.Common.Pretty.Doc"] -->|renderToTree [src/full/Agda/Utils/DocTree.hs:156-157]| D["Agda.Utils.DocTree.DocTree"]
      D -->|treeToTextNoAnn [src/full/Agda/Utils/DocTree.hs:207-208]| E["Data.Text.Text"]
      D -->|treeToTextWithAnn [src/full/Agda/Interaction/EmacsCommand.hs:74-77]| F["Lisp S-Expressions"]
    end

    A --> C
    B --> C

    classDef default stroke:#000,fill:none;
```

Sources: `src/full/Agda/Syntax/Common/Pretty.hs`, `src/full/Agda/Utils/DocTree.hs`, `src/full/Agda/Interaction/EmacsCommand.hs`

---

## 3. ANSI Output and Terminal Rendering

When running Agda directly from the command line, diagnostics and terms are rendered onto VT100-compatible terminals using `Agda.Syntax.Common.Pretty.ANSI`. 

The module inspects user command-line options via `HasOptions` and queries terminal capability flags to determine whether colors should be emitted. 

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Terminal Diagnostics Request"]
    end

    subgraph "Code Entity Space"
      B["Agda.Syntax.Common.Pretty.ANSI"] --> C{optDiagnosticsColour}
      C -->|AlwaysColour| D["printTreeAnsi"]
      C -->|NeverColour| E["Data.Text.IO.Text.putStr"]
      C -->|AutoColour| F["stdoutSupportsANSI"]
      F -->|True| D
      F -->|False| E
      D -->|setSGR / aspSGR| G["System.Console.ANSI Output Stream"]
    end

    A --> B

    classDef default stroke:#000,fill:none;
```

The `aspSGR` function maps syntactic aspects (such as constructors, fields, keywords, and URLs) to ANSI `SGR` (Select Graphic Rendition) styling commands. For instance, inductive constructors map to green text, fields to vivid magenta, and hyperlinks use terminal operating system commands (`osc`) for single underlining.

Sources: `src/full/Agda/Syntax/Common/Pretty.hs`, `src/full/Agda/Utils/IO/Terminal.hs`

---

## 4. Error Classification and Structured Error Names

Agda categorizes typing failures, scope issues, and solver blocks using structured error names and codes (e.g., `[UnsolvedConstraints]`, `[UnequalTypes]`, `[ShouldBeASort]`). These tags allow external tools and interactive editors to parse and categorize failures reliably without depending on unstructured string matching.

The `DeclarationException'` data type enumerates various concrete syntax-related errors, such as `MultipleEllipses`, `DuplicateDefinition`, `MissingWithClauses`, and `AmbiguousFunClauses` [src/full/Agda/Syntax/Concrete/Definitions/Errors.hs:40-70](). Each constructor corresponds to a specific error condition. The `declarationExceptionString` function provides a string representation for each of these error types [src/full/Agda/Syntax/Concrete/Definitions/Errors.hs:73-88]().

Similarly, `DeclarationWarning'` defines non-fatal issues like `EmptyAbstract`, `EmptyConstructor`, `EmptyMutual`, and `UselessPrivate` [src/full/Agda/Syntax/Concrete/Definitions/Errors.hs:93-154](). These warnings are often associated with specific pragmas or block types.

Conversion errors and type mismatches are gathered through the type-checking monad and formatted using specialized pretty-printing instances. For example, when two types fail a subtype check, the error formatting engine formats the inferred and expected types with their respective contexts:

```
error: [UnsolvedConstraints]
Failed to solve the following constraints:
  Set = _10 (m = Maybe) (mzero = mymaybemzero) (blocked on _10)
  _12 (m = Maybe) (mzero = mymaybemzero) =< Maybe a (blocked on _12)
  Set = _7 (m = Maybe) (mzero = mymaybemzero) (blocked on _7)
  _9 (m = Maybe) (mzero = mymaybemzero) =< Maybe a (blocked on _9)
  Set = _2 (m = Maybe) (blocked on _2)
  _4 (m = Maybe) =< Maybe a (blocked on _4)
  Set (Agda.Primitive.lsuc _a_66) = _0 (blocked on _0)
  Set _a_66 → Set _a_66 =< _1 (blocked on _1)
  piSort Set₁
  (λ a →
     funSort (_7 (m = m) (mzero = mzero))
     (funSort (_10 (m = m) (mzero = mzero)) Set))
    =< Set₁
    (blocked on all(_7, _10))
  piSort Set₁ (λ a → funSort (_2 (m = m)) Set) =< Set₁
    (blocked on _2)
```
[test/Fail/Issue399.err:1-19]()

Sources: `src/full/Agda/Syntax/Concrete/Definitions/Errors.hs`, `test/Fail/Issue399.err`

---

## 5. Call Stacks and Error Contexts

When a type-checking error occurs, Agda unwinds the active verification steps stored in the type-checking monad's call stack. These entries are recorded to explain *where* and *why* an error arose during execution.

Common trace fragments include:
- `when checking that the expression ... has type ...`
- `when checking the definition of ...`
- `when checking that the given dot pattern ... matches the inferred value ...`

Sources: `src/full/Agda/TypeChecking/Monad.hs`

---

## 6. Display Forms

Display forms (`DisplayForm`) are a mechanism to control how internal terms are pretty-printed to the user [src/full/Agda/TypeChecking/DisplayForm.hs:3](). They allow for rewriting internal syntax into a more user-friendly or abstract representation. A `DisplayForm` consists of a pattern (`dfPats`) and a display term (`dget`) [src/full/Agda/TypeChecking/DisplayForm.hs:38]().

The `displayForm` function attempts to find a matching display form for a given qualified name (`QName`) and its arguments (`Elims`) [src/full/Agda/TypeChecking/DisplayForm.hs:63](). It retrieves all registered display forms for the name via `getDisplayForms` [src/full/Agda/TypeChecking/DisplayForm.hs:37](), filters them based on the current context via `liftLocalDisplayForm` [src/full/Agda/TypeChecking/DisplayForm.hs:43-48](), and then attempts to match the arguments against the display form's patterns using `matchDisplayForm` [src/full/Agda/TypeChecking/DisplayForm.hs:114-143](). The first successful match determines the pretty-printed output.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User-defined Pretty-Printing Rule"]
    end

    subgraph "Code Entity Space"
        B["Agda.Syntax.Internal.QName"] --> C["Agda.TypeChecking.DisplayForm.displayForm"]
        D["Agda.Syntax.Internal.Elims"] --> C
        C --> E["Agda.TypeChecking.Monad.Base.getDisplayForms"]
        E --> F["Agda.TypeChecking.DisplayForm.liftLocalDisplayForm"]
        F --> G["Agda.TypeChecking.DisplayForm.matchDisplayForm"]
        G --> H["Agda.Syntax.Internal.DisplayTerm"]
    end

    A --> B
    A --> D

    classDef default stroke:#000,fill:none;
```

Sources: `src/full/Agda/TypeChecking/DisplayForm.hs`

---

## 7. Golden Test Expectations (`.err` and `.out`)

Agda’s test suite relies heavily on golden-file testing (using `tasty-silver`). For tests that are expected to fail during scope or type checking, the expected diagnostic output is stored in a corresponding `.err` file next to the source file [test/Fail/Issue399.err:1-28]().

Similarly, interactive test scripts record Emacs Lisp S-expression responses and info-buffer outputs in `.out` files. These files verify that structured error headings, goal displays, and source positions remain stable across refactorings.

Sources: `test/Fail/Issue399.err`

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cabal-install.yml](.github/workflows/cabal-install.yml)
- [.github/workflows/cabal.yml](.github/workflows/cabal.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/haddock.yml](.github/workflows/haddock.yml)
- [.github/workflows/stack.yml](.github/workflows/stack.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/user_manual.yml](.github/workflows/user_manual.yml)
- [.github/workflows/whitespace.yml](.github/workflows/whitespace.yml)
- [.gitignore](.gitignore)
- [HACKING.md](HACKING.md)
- [Makefile](Makefile)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [notes/agda-future-branch-releases.txt](notes/agda-future-branch-releases.txt)
- [notes/agda-releases-candidates.txt](notes/agda-releases-candidates.txt)
- [notes/agda-releases.txt](notes/agda-releases.txt)
- [release.sh](release.sh)
- [src/github/workflows/cabal-install.yml](src/github/workflows/cabal-install.yml)
- [src/github/workflows/cabal.yml](src/github/workflows/cabal.yml)
- [src/github/workflows/deploy.yml](src/github/workflows/deploy.yml)
- [src/github/workflows/haddock.yml](src/github/workflows/haddock.yml)
- [src/github/workflows/stack.yml](src/github/workflows/stack.yml)
- [src/github/workflows/test.yml](src/github/workflows/test.yml)
- [src/github/workflows/user_manual.yml](src/github/workflows/user_manual.yml)
- [src/github/workflows/whitespace.yml](src/github/workflows/whitespace.yml)
- [src/release-tools/change-version.bash](src/release-tools/change-version.bash)
- [src/setup/Agda/Setup.hs](src/setup/Agda/Setup.hs)
- [test/Interaction/Simple/Tests.hs](test/Interaction/Simple/Tests.hs)
- [test/Interaction/Token-highlighting-literate-md.in](test/Interaction/Token-highlighting-literate-md.in)
- [test/Interaction/Token-highlighting-literate-md.lagda.md](test/Interaction/Token-highlighting-literate-md.lagda.md)
- [test/Interaction/Token-highlighting-literate-md.out](test/Interaction/Token-highlighting-literate-md.out)

</details>



This wiki page provides a high-level overview of how to build Agda from source, the developer workflow, the CI/CD pipeline, and the overall repository structure for contributors.

As a parent page, this document summarizes high-level concepts and points to detailed child pages for specific subsystems:
- For build flags, Makefile targets, and development utilities, see [Build System](#6.1).
- For GitHub Actions workflows, matrix configurations, and binary deployments, see [Continuous Integration and Deployment](#6.2).
- For standard library submodules and built-in primitives, see [Standard Library and External Dependencies](#6.3).
- For release management and adding GHC versions, see [Release Process and GHC Version Support](#6.4).
- For test suite organization and golden-file testing, see [Test Suite Infrastructure](#6.5).
- For utility modules (`Agda.Utils.*`) and design notes, see [Utility Libraries and Design Notes](#6.6).

---

## Repository Layout and Cabal Structure

The top-level repository contains the Agda compiler source (`src/full/`), executables, test suites, and submodules. All build tools target the single Cabal package defined in `Agda.cabal`.

```mermaid
graph TD
  subgraph "Codebase Entities"
    src_full["src/full/ (Library: Agda)"]
    src_main["src/main/Main.hs (Executable: agda)"]
    src_mode["src/agda-mode/Main.hs (Executable: agda-mode)"]
    test_main["test/Main.hs (Executable: agda-tests)"]
    src_size_solver["src/size-solver/Main.hs (Executable: size-solver)"]
    src_agda_bisect["src/agda-bisect/Main.hs (Executable: agda-bisect)"]
  end

  subgraph "Cabal Package Stanzas"
    cabal["Agda.cabal"] --> lib["library"]
    cabal --> exe1["executable: agda"]
    cabal --> exe2["executable: agda-mode"]
    cabal --> exe3["executable: agda-tests"]
    cabal --> exe4["executable: size-solver"]
    cabal --> exe5["executable: agda-bisect"]
  end

  src_full --> lib
  src_main --> exe1
  src_mode --> exe2
  test_main --> exe3
  src_size_solver --> exe4
  src_agda_bisect --> exe5
```
Sources: [HACKING.md:71-73](), [Makefile:108-113](), [Makefile:150-152]()

**Directory breakdown:**

| Directory | Contents |
|---|---|
| `src/full/` | Main Agda compiler library (all `Agda.*` Haskell modules) [HACKING.md:7-7]() |
| `src/main/` | Entry point for the `agda` executable (`Main.hs`) [HACKING.md:71-73]() |
| `src/agda-mode/` | Entry point for the `agda-mode` installation utility [HACKING.md:71-73]() |
| `src/data/` | Bundled data files: Emacs mode `.el` files, `agda.sty`, JS runtimes [.gitignore:40-73]() |
| `src/agda-bisect/` | `agda-bisect` development utility for binary searching commits [src/github/workflows/test.yml:24-24]() |
| `src/size-solver/` | Standalone `size-solver` constraint solver utility [.github/workflows/stack.yml:15-15]() |
| `test/` | All test suites and test data [HACKING.md:11-11]() |
| `std-lib/` | Standard library git submodule [.github/workflows/test.yml:41-41]() |
| `cubical/` | Cubical library git submodule [.github/workflows/test.yml:41-41]() |
| `mk/` | Shared Makefile fragments (`paths.mk`, `cabal.mk`, `stack.mk`) [Makefile:11-17]() |

Sources: [Makefile:1-20](), [mk/paths.mk:1-20](), [.github/workflows/test.yml:38-41]()

---

## Build System Overview

Agda can be built using Cabal, Stack, or Nix. The top-level `Makefile` detects whether `stack.yaml` is present and dispatches build commands accordingly [Makefile:122-132](). Supported GHC versions include 9.14.1, 9.12.4, 9.10.3, 9.8.4, 9.6.7, 9.4.8, and 9.2.8 [.github/workflows/stack.yml:132-139]().

For comprehensive documentation on build flags (`debug`, `enable-cluster-counting`, `optimise-heavily`, `use-xdg-data-home`), Makefile targets (`install-bin`, `install-deps`), and development utilities (`agda-bisect`, `size-solver`), see [Build System](#6.1).

Sources: [Makefile:122-132](), [.github/workflows/stack.yml:132-139](), [HACKING.md:68-121]()

---

## Continuous Integration and Deployment

Agda relies heavily on GitHub Actions for automated testing across Linux, macOS, and Windows.

```mermaid
graph TD
  subgraph "CI/CD Workflows Code Entity Space"
    cabal_yml[".github/workflows/cabal.yml"] --> cabal_job["Cabal Multi-GHC Build Matrix"]
    stack_yml[".github/workflows/stack.yml"] --> stack_job["Stack Multi-GHC Build Matrix"]
    test_yml[".github/workflows/test.yml"] --> test_job["Build, Test & Benchmark Suite"]
    deploy_yml[".github/workflows/deploy.yml"] --> deploy_job["Binary Distribution Packaging"]
    haddock_yml[".github/workflows/haddock.yml"] --> haddock_job["Haddock API Documentation"]
    user_manual_yml[".github/workflows/user_manual.yml"] --> user_manual_job["User Manual Build"]
    whitespace_yml[".github/workflows/whitespace.yml"] --> whitespace_job["Whitespace Check"]
  end

  test_job --> cubical_sub["cubical-test"]
  test_job --> ecosystem_sub["ecosystem-test"]
  test_job --> interaction_latex_html_sub["interaction-latex-html-test"]
  deploy_job --> release_artifacts["Static Binaries & Tarballs"]
```
Sources: [.github/workflows/stack.yml:1-144](), [.github/workflows/cabal.yml:1-163](), [.github/workflows/test.yml:1-128](), [.github/workflows/deploy.yml:1-172](), [.github/workflows/haddock.yml:1-68]()

For details on the specific CI workflows, the supported OS/GHC matrix, binary packaging via Alpine Linux and Cabal, and release deployment pipelines, see [Continuous Integration and Deployment](#6.2).

---

## Standard Library and External Dependencies

Agda integrates external libraries such as the Agda standard library (`std-lib/`) and the cubical library (`cubical/`) as git submodules [.github/workflows/test.yml:41-41](). These are utilized extensively in test suites and benchmark runners to ensure language soundness and backward compatibility, including projects from the `ecosystem/` directory like `agda-categories`, `agda-unimath`, `plfa`, and `TypeTopology` [.github/workflows/test.yml:161-166]().

For details on submodule management, testing against libraries, and the relationship between Agda's built-in primitives and the standard library, see [Standard Library and External Dependencies](#6.3).

Sources: [.github/workflows/test.yml:41-41](), [.github/workflows/test.yml:161-166]()

---

## Release Process and GHC Version Support

Releasing new versions of Agda involves updating version strings across multiple configuration files (`Agda.cabal`), updating Stackage resolvers, building source distributions via `cabal sdist`, and publishing artifacts to Hackage and GitHub Releases [HACKING.md:190-196](). Adding support for new GHC versions requires updating Cabal files, Stack YAML resolvers, and CI workflow matrices [.github/workflows/stack.yml:51-57]().

For details on release candidate procedures, maintenance releases, the `change-tested-with-field.bash` script, and GHC support updates, see [Release Process and GHC Version Support](#6.4).

Sources: [HACKING.md:190-196](), [.github/workflows/stack.yml:51-57]()

---

## Test Suite Infrastructure

Agda features a comprehensive test suite covering succeeding tests (`Succeed`), type-checking failures (`Fail`), known bugs (`Bugs`), compiler backends (`Compiler`), LaTeX/HTML generation (`LaTeXAndHTML`), and interactive Emacs mode behavior. Unit tests are structured under `test/Internal` [HACKING.md:9-11](), and golden-file comparisons are managed via `tasty-silver`. The `Makefile` provides targets to run these suites [Makefile:28-31]().

For details on individual test suites, Makefile driver targets, internal unit tests, and the benchmarking harness, see [Test Suite Infrastructure](#6.5).

Sources: [Makefile:28-31](), [HACKING.md:9-11]()

---

## Utility Libraries and Design Notes

The codebase maintains a robust internal utility library under `src/full/Agda/Utils/` (covering lists, tries, graphs, lenses, and IO helpers) [HACKING.md:6-8]() alongside developer design notes in `notes/` documenting compiler pipelines, metavariables, and type-checking algorithms.

For details on `Agda.Utils` modules and developer design notes, see [Utility Libraries and Design Notes](#6.6).

Sources: [HACKING.md:6-8]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Agda.cabal](Agda.cabal)
- [HACKING.md](HACKING.md)
- [Makefile](Makefile)
- [benchmark/Benchmark.hs](benchmark/Benchmark.hs)
- [benchmark/Makefile](benchmark/Makefile)
- [benchmark/misc/InstanceArgs.agda](benchmark/misc/InstanceArgs.agda)
- [benchmark/notes](benchmark/notes)
- [benchmark/tests.mk](benchmark/tests.mk)
- [doc/user-manual/conf.py](doc/user-manual/conf.py)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [mk/README.md](mk/README.md)
- [mk/cabal.mk](mk/cabal.mk)
- [mk/common.mk](mk/common.mk)
- [mk/ghc.mk](mk/ghc.mk)
- [mk/paths.mk](mk/paths.mk)
- [mk/pretty.mk](mk/pretty.mk)
- [mk/stack.mk](mk/stack.mk)
- [mk/versions.mk](mk/versions.mk)
- [notes/agda-future-branch-releases.txt](notes/agda-future-branch-releases.txt)
- [notes/agda-releases-candidates.txt](notes/agda-releases-candidates.txt)
- [notes/agda-releases.txt](notes/agda-releases.txt)
- [release.sh](release.sh)
- [src/agda-bisect/Bisect.hs](src/agda-bisect/Bisect.hs)
- [src/agda-bisect/Setup.hs](src/agda-bisect/Setup.hs)
- [src/agda-bisect/agda-bisect.cabal](src/agda-bisect/agda-bisect.cabal)
- [src/data/emacs-mode/agda2-mode-pkg.el](src/data/emacs-mode/agda2-mode-pkg.el)
- [src/data/emacs-mode/agda2-mode.el](src/data/emacs-mode/agda2-mode.el)
- [src/data/latex/agda.sty](src/data/latex/agda.sty)
- [src/full/Agda/TypeChecking/Monad/Statistics.hs](src/full/Agda/TypeChecking/Monad/Statistics.hs)
- [src/full/Makefile](src/full/Makefile)
- [src/release-tools/change-version.bash](src/release-tools/change-version.bash)
- [src/setup/Agda/Setup.hs](src/setup/Agda/Setup.hs)
- [src/size-solver/Makefile](src/size-solver/Makefile)
- [src/size-solver/size-solver.cabal](src/size-solver/size-solver.cabal)
- [stack-9.10.3.yaml](stack-9.10.3.yaml)
- [stack-9.12.4.yaml](stack-9.12.4.yaml)
- [stack-9.14.1.yaml](stack-9.14.1.yaml)
- [test/Fail/Issue1963MagicWith.err](test/Fail/Issue1963MagicWith.err)
- [test/Fail/Issue206.err](test/Fail/Issue206.err)
- [test/Fail/Issue2763.err](test/Fail/Issue2763.err)
- [test/Fail/Issue2771.err](test/Fail/Issue2771.err)
- [test/Fail/Issue530.err](test/Fail/Issue530.err)
- [test/Fail/MagicWith.err](test/Fail/MagicWith.err)
- [test/Interaction/Simple/Tests.hs](test/Interaction/Simple/Tests.hs)
- [test/Interaction/Token-highlighting-literate-md.in](test/Interaction/Token-highlighting-literate-md.in)
- [test/Interaction/Token-highlighting-literate-md.lagda.md](test/Interaction/Token-highlighting-literate-md.lagda.md)
- [test/Interaction/Token-highlighting-literate-md.out](test/Interaction/Token-highlighting-literate-md.out)
- [test/LibSucceed/Makefile](test/LibSucceed/Makefile)
- [test/api/Issue1168.agda](test/api/Issue1168.agda)
- [test/api/Issue1168.hs](test/api/Issue1168.hs)
- [test/api/Makefile](test/api/Makefile)
- [test/api/PrettyInterface.agda](test/api/PrettyInterface.agda)
- [test/api/PrettyInterface.hs](test/api/PrettyInterface.hs)
- [test/api/PrintImports.hs](test/api/PrintImports.hs)
- [test/api/ScopeFromInterface.agda](test/api/ScopeFromInterface.agda)
- [test/api/ScopeFromInterface.hs](test/api/ScopeFromInterface.hs)
- [test/lib-interaction/ClashingDefinition.agda](test/lib-interaction/ClashingDefinition.agda)
- [test/lib-interaction/ClashingDefinition.in](test/lib-interaction/ClashingDefinition.in)
- [test/lib-interaction/Makefile](test/lib-interaction/Makefile)

</details>



## Purpose and Scope

This page documents how to build Agda from source, including the Cabal and Stack build configurations, the top-level `Makefile` targets and `mk/` fragments, build flags (`debug`, `enable-cluster-counting`, `optimise-heavily`, `use-xdg-data-home`), the primary executables (`agda`, `agda-mode`, and `agda-tests`), and the development utilities `size-solver` and `agda-bisect`.

For CI/CD workflows and release processes, see [Continuous Integration and Deployment](#6.2) and [Release Process and GHC Version Support](#6.4). For library management and the `.agda-lib` format, see [Library Management](#5.3).

Sources: [Makefile:1-18](), [HACKING.md:33-65]()

---

## Build Tools and Environment

Agda can be built using **Cabal**, **Stack**, or **Nix**. The top-level `Makefile` determines whether to use Stack or Cabal by checking for `stack.yaml` via `mk/stack.mk` and `mk/cabal.mk`. If `stack.yaml` is present, `HAS_STACK` is set, and Stack is preferred for all build targets; otherwise, Cabal is used [Makefile:12-17](), [Makefile:122-131]().

Additionally, Nix builds are supported via `flake.nix`, which defines derivations such as `Agda-minimal`, `Agda-base`, `Agda-quicker`, `Agda-tc`, and `Agda-debug` [flake.nix:28-112]().

### Build Tool Detection Diagram

```mermaid
%% Build Tool Detection Diagram
flowchart TD
    A["make Makefile"] --> B{"stack.yaml present?"}
    B -->|Yes| C["HAS_STACK mk/stack.mk"]
    B -->|No| D["HAS_STACK mk/cabal.mk"]
    C --> E["STACK stack"]
    D --> F["CABAL cabal"]
```

Sources: `mk/stack.mk`, `mk/cabal.mk`, [Makefile:12-17](), [Makefile:122-131]()

---

## Build Flags

Build flags control optional features, debugging output, and compilation optimizations. They can be passed directly to Cabal (`-f<flag>`) or Stack (`--flag Agda:<flag>`).

| Flag | Default | Effect |
|---|---|---|
| `debug` | `False` | Enable debug printing. This makes Agda slightly slower, and building Agda slower as well. The `--verbose={N}` option only has an effect when Agda was installed with this flag. [HACKING.md:75-79]() |
| `debug-serialisation` | `False` | Enable debug mode in serialisation. This makes serialisation slower. [HACKING.md:81-83]() |
| `debug-parsing` | `False` | Enable debug mode in the parser. This makes parsing slower. [HACKING.md:85-87]() |
| `dump-core` | `False` | Save GHC Core output during compilation of Agda. [HACKING.md:89-91]() |
| `enable-cluster-counting` | `False` (True on non-Windows) | Enable cluster counting. This requires the `text-icu` Haskell library and ICU installed on the system. [HACKING.md:99-105]() |
| `optimise-heavily` | `True` | Optimise Agda heavily. Compiling uses more memory but Agda runs faster. [HACKING.md:107-110]() |
| `use-xdg-data-home` | `False` | Install data files under `$XDG_DATA_HOME/agda/$AGDA_VERSION` by default instead of Cabal's default data directory. [HACKING.md:114-119]() |
| `version-with-git-hash` | `False` (True for Makefile builds) | Suffix version information with the Git commit hash when available. [HACKING.md:121-124]() |

Sources: [Makefile:35-103](), [HACKING.md:75-128]()

---

## Executables and Architecture

The build pipeline produces three main binaries, defined across entry points and configured via `mk/paths.mk`.

### Executable Structure Diagram

```mermaid
%% Executable Structure Diagram
flowchart LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        Lib["AgdaLibrary src/full"]
        Main["MainHs src/main/Main.hs"]
        ModeMain["ModeMain src/agda-mode/Main.hs"]
        TestMain["TestMain test/Main.hs"]
    end

    Lib --> agda
    Main --> agda
    
    Lib --> agda_mode["agda-mode"]
    ModeMain --> agda_mode
    
    Lib --> agda_tests["agda-tests"]
    TestMain --> agda_tests

    subgraph Outputs ["Outputs"]
        agda["Executable agda"]
        agda_mode["Executable agda-mode"]
        agda_tests["Executable agda-tests"]
    end
```

Sources: [mk/paths.mk:55-65]()

### `agda`
The primary type checker and compiler executable, built from `src/main/Main.hs` using library modules in `src/full/`. It compiles with `-rtsopts` and `-threaded` to support parallel module type-checking and runtime memory adjustments [Makefile:86-102](). The `AGDA_BIN` variable in `mk/paths.mk` points to its absolute path [mk/paths.mk:56-57]().

### `agda-mode`
A utility binary for installing and compiling the Emacs mode Elisp files, with its main entry point at `src/agda-mode/Main.hs`. It is invoked during installation via `agda --setup --emacs-mode compile --emacs-mode setup` [Makefile:131-132](). The `AGDA_MODE` variable in `mk/paths.mk` points to its absolute path [mk/paths.mk:60-61]().

### `agda-tests`
The test runner binary built from `test/Main.hs` used to execute the test suite via the `Makefile` [Makefile:31-32](). The `AGDA_TESTS_BIN` variable in `mk/paths.mk` points to its absolute path [mk/paths.mk:64-65]().

Sources: [Makefile:31-32](), [Makefile:86-102](), [Makefile:131-132](), [mk/paths.mk:55-65]()

---

## Makefile Targets

The top-level `Makefile` provides targets for installation, dependency management, and running test suites [Makefile:1-18]().

### Installation Target Diagram

```mermaid
%% Installation Target Diagram
flowchart TD
    Deps["install-deps"]
    Hash["ensure-hash-is-correct"]
    
    InstallBin["install-bin"]
    FastInstall["fast-install-bin"]
    QuickerInstall["quicker-install-bin"]

    Deps --> InstallBin
    Hash --> InstallBin
    Deps --> FastInstall
    Deps --> QuickerInstall
```

Sources: [Makefile:126-178](), [Makefile:214-232]()

| Target | Description |
|---|---|
| `install` | Installs Agda with standard flags and sets up the Emacs mode using `stack install` or `cabal install` based on `HAS_STACK` [Makefile:128-135](). |
| `install-bin` | Default target. Installs dependencies, clears stale version hashes, and builds Agda with test suites [Makefile:166-178](). |
| `fast-install-bin` | Installs Agda with optimizations disabled (`-O0`) but retains test suites [Makefile:214-222](). |
| `quicker-install-bin` | Installs Agda with `-O0` and skips building test suites [Makefile:224-232](). |
| `install-deps` | Installs only external Haskell library dependencies using `STACK_INSTALL_DEP_OPTS` or `CABAL_INSTALL_DEP_OPTS` [Makefile:161-169](). |
| `ensure-hash-is-correct` | Removes `VersionCommit.o` from the build directory to force template-haskell recompilation of version git hashes [Makefile:141-151](). |
| `setup-agda` | Runs `agda --setup` to configure Agda's data directory [Makefile:138-140](). |

Sources: [Makefile:126-178](), [Makefile:138-151](), [Makefile:161-169](), [Makefile:214-232]()

---

## Development Utilities

### `agda-bisect`
Located in `src/agda-bisect/`. This is a Git bisect wrapper script for the Agda codebase [src/agda-bisect/agda-bisect.cabal:2](). It automates finding commits introducing regressions by building and testing Agda against specified arguments or scripts [src/agda-bisect/Bisect.hs:111-117](). The `Bisect.hs` module defines the `Options` data type for command-line arguments, success/failure criteria, output matching, and timeouts [src/agda-bisect/Bisect.hs:60-83]().

Sources: [src/agda-bisect/agda-bisect.cabal:2](), [src/agda-bisect/Bisect.hs:60-83](), [src/agda-bisect/Bisect.hs:111-117]()

### `size-solver`
Located in `src/size-solver/`. A standalone executable for solving size constraint problems independently of the main Agda type checker [src/size-solver/size-solver.cabal:11]().

- `src/size-solver/Main.hs`: Entry point parsing input size constraints and invoking solver routines [src/size-solver/size-solver.cabal:31]().
- `src/size-solver/Parser.hs`: Implements parsing logic for size expressions and inequalities using Parsec [src/size-solver/size-solver.cabal:39-40]().

Sources: [src/size-solver/size-solver.cabal:11](), [src/size-solver/size-solver.cabal:31](), [src/size-solver/size-solver.cabal:39-40]()

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cabal-install.yml](.github/workflows/cabal-install.yml)
- [.github/workflows/cabal.yml](.github/workflows/cabal.yml)
- [.github/workflows/delete-unused-caches.yml](.github/workflows/delete-unused-caches.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/haddock.yml](.github/workflows/haddock.yml)
- [.github/workflows/stack.yml](.github/workflows/stack.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/user_manual.yml](.github/workflows/user_manual.yml)
- [.github/workflows/wasm.yml](.github/workflows/wasm.yml)
- [.github/workflows/whitespace.yml](.github/workflows/whitespace.yml)
- [src/github/workflows/cabal-install.yml](src/github/workflows/cabal-install.yml)
- [src/github/workflows/cabal.yml](src/github/workflows/cabal.yml)
- [src/github/workflows/delete-unused-caches.yml](src/github/workflows/delete-unused-caches.yml)
- [src/github/workflows/deploy.yml](src/github/workflows/deploy.yml)
- [src/github/workflows/haddock.yml](src/github/workflows/haddock.yml)
- [src/github/workflows/stack.yml](src/github/workflows/stack.yml)
- [src/github/workflows/test.yml](src/github/workflows/test.yml)
- [src/github/workflows/user_manual.yml](src/github/workflows/user_manual.yml)
- [src/github/workflows/wasm.yml](src/github/workflows/wasm.yml)
- [src/github/workflows/whitespace.yml](src/github/workflows/whitespace.yml)

</details>



This document provides a technical overview of the Continuous Integration and Deployment (CI/CD) infrastructure used in the Agda project. It covers how automated builds, tests, and releases are configured and executed using GitHub Actions workflows.

## Overview of CI/CD Architecture

The Agda project uses GitHub Actions for all CI/CD operations. The system consists of multiple specialized workflows that handle different aspects of building, testing, and deploying Agda.

Title: CI/CD Workflow Interaction and Code Entities
```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to Branch"]
        TagPush["Version Tag Push"]
        ManualTrigger["Manual Trigger"]
        TestSuccess["Successful Test Run"]
    end

    subgraph "Build Workflows (.github/workflows/)"
        StackBuild["stack.yml"]
        CabalBuild["cabal.yml"]
        CabalInstall["cabal-install.yml"]
    end

    subgraph "Test Workflow (.github/workflows/)"
        BuildJob["build job (test.yml)"]
        BasicTests["Core Tests"]
        StdLibTests["Standard Library Tests"]
        InteractionTests["Interaction/LaTeX/HTML Tests"]
        CubicalTests["Cubical Library Tests"]
        EcosystemTests["Ecosystem Library Tests"]
    end

    subgraph "Documentation Workflows (.github/workflows/)"
        HaddockBuild["haddock.yml"]
        UserManual["user_manual.yml"]
    end

    subgraph "Quality Checks (.github/workflows/)"
        Whitespace["whitespace.yml"]
    end

    subgraph "Deployment Workflow (.github/workflows/)"
        BuildMatrix["build job (deploy.yml)"]
        ReleaseJob["deploy job (deploy.yml)"]
    end

    PR --> StackBuild
    PR --> CabalBuild
    PR --> CabalInstall
    PR --> TestWorkflow[.github/workflows/test.yml]
    PR --> HaddockBuild
    PR --> UserManual
    PR --> Whitespace

    Push --> StackBuild
    Push --> CabalBuild
    Push --> CabalInstall
    Push --> TestWorkflow
    Push --> HaddockBuild
    Push --> UserManual
    Push --> Whitespace

    BuildJob --> BasicTests
    BuildJob --> StdLibTests
    BuildJob --> InteractionTests
    BuildJob --> CubicalTests
    BuildJob --> EcosystemTests

    TestSuccess --> DeploymentWorkflow[.github/workflows/deploy.yml]
    TagPush --> DeploymentWorkflow
    ManualTrigger --> DeploymentWorkflow

    DeploymentWorkflow --> BuildMatrix
    BuildMatrix --> ReleaseJob
```

Sources:
- [.github/workflows/cabal.yml:1-163]()
- [.github/workflows/stack.yml:1-145]()
- [.github/workflows/test.yml:1-14]()
- [.github/workflows/deploy.yml:1-184]()
- [.github/workflows/test.yml:98-128]()
- [.github/workflows/test.yml:129-171]()

## Workflow Generation System

Agda's CI/CD YAML files located under `.github/workflows/` are autogenerated and should not be edited directly [.github/workflows/stack.yml:1-7](). Instead, their source templates reside in the `src/github/workflows/` directory [src/github/workflows/test.yml:1-17](). This separation ensures consistency and maintainability across all workflow configurations.

Title: Workflow Generation Pipeline Mapping
```mermaid
flowchart LR
    subgraph "Source Templates (src/github/workflows/)"
        SrcStack["stack.yml"]
        SrcCabal["cabal.yml"]
        SrcTest["test.yml"]
        SrcDeploy["deploy.yml"]
        SrcHaddock["haddock.yml"]
        SrcWasm["wasm.yml"]
        SrcWhitespace["whitespace.yml"]
        SrcUserManual["user_manual.yml"]
        SrcCabalInstall["cabal-install.yml"]
    end
    
    subgraph "Generated GitHub Actions (.github/workflows/)"
        GenStack[".github/workflows/stack.yml"]
        GenCabal[".github/workflows/cabal.yml"]
        GenTest[".github/workflows/test.yml"]
        GenDeploy[".github/workflows/deploy.yml"]
        GenHaddock[".github/workflows/haddock.yml"]
        GenWasm[".github/workflows/wasm.yml"]
        GenWhitespace[".github/workflows/whitespace.yml"]
        GenUserManual[".github/workflows/user_manual.yml"]
        GenCabalInstall[".github/workflows/cabal-install.yml"]
    end
    
    SrcStack -- "Generates" --> GenStack
    SrcCabal -- "Generates" --> GenCabal
    SrcTest -- "Generates" --> GenTest
    SrcDeploy -- "Generates" --> GenDeploy
    SrcHaddock -- "Generates" --> GenHaddock
    SrcWasm -- "Generates" --> GenWasm
    SrcWhitespace -- "Generates" --> GenWhitespace
    SrcUserManual -- "Generates" --> GenUserManual
    SrcCabalInstall -- "Generates" --> GenCabalInstall
```

Sources:
- [.github/workflows/stack.yml:1-7]()
- [.github/workflows/cabal.yml:1-7]()
- [.github/workflows/test.yml:1-7]()
- [.github/workflows/deploy.yml:1-7]()
- [.github/workflows/haddock.yml:1-7]()
- [.github/workflows/wasm.yml:1-7]()
- [.github/workflows/whitespace.yml:1-7]()
- [.github/workflows/user_manual.yml:1-7]()
- [src/github/workflows/cabal-install.yml:1-2]()

## Build System

The build system consists of several workflows that compile Agda using different build tools and configurations across multiple platforms and GHC versions.

### Stack-Based Builds

The Stack workflow (`.github/workflows/stack.yml`) builds Agda with multiple GHC versions across different operating systems [.github/workflows/stack.yml:20-144](). It uses `haskell-actions/setup@v2` [.github/workflows/stack.yml:31-33]().

Title: Stack Build Process Architecture
```mermaid
flowchart TD
    subgraph "Matrix Configuration (.github/workflows/stack.yml)"
        Ubuntu["ubuntu-26.04 (GHC 9.14.1 - 9.2.8)"]
        MacOS["macos-26 (GHC 9.14.1)"]
        Windows["windows-2025 (GHC 9.14.1)"]
    end
    
    subgraph "Execution Steps"
        Checkout["actions/checkout@v7"]
        SetupHaskell["haskell-actions/setup@v2"]
        InstallGoldLinker{{"Install gold linker for GHC 9.2/9.4 (Linux only)"}}
        InstallICU["Install ICU Library (brew/pacman)"]
        CacheDeps["actions/cache/restore@v6"]
        InstallDeps["stack build --test --only-dependencies"]
        BuildDefault["stack build --test --no-run-tests"]
        BuildNonDefault["stack build --flag Agda:debug"]
    end
    
    Checkout --> InstallGoldLinker
    InstallGoldLinker --> SetupHaskell
    SetupHaskell --> InstallICU
    InstallICU --> CacheDeps
    CacheDeps --> InstallDeps
    InstallDeps --> BuildDefault
    BuildDefault --> BuildNonDefault
```

The Stack workflow supports a matrix of GHC versions (`9.14.1`, `9.12.4`, `9.10.3`, `9.8.4`, `9.6.7`, `9.4.8`, `9.2.8`) on `ubuntu-26.04`, plus specific runs on `macos-26` and `windows-2025` [.github/workflows/stack.yml:133-145](). It also includes a step to install the `gold` linker for GHC versions `9.2.8` and `9.4.8` on Linux, as `ubuntu-26.04` no longer ships it by default but these GHC versions still require it for linking C libraries [.github/workflows/stack.yml:31-34]().

Sources:
- [.github/workflows/stack.yml:20-145]()
- [src/github/workflows/stack.yml:41-63]()
- [.github/workflows/stack.yml:31-34]()

### Cabal-Based Builds

The Cabal workflow (`.github/workflows/cabal.yml`) builds Agda with various configurations, including standard builds, doctest execution, and specialized debug flags [.github/workflows/cabal.yml:23-162]().

Title: Cabal Build Configuration Pipeline
```mermaid
flowchart TD
    subgraph "Cabal Matrix (.github/workflows/cabal.yml)"
        GHCVersions["GHC 9.2.8 to 9.14.1, 10.0.0.20260917"]
        OSMatrix["Ubuntu / macOS / Windows"]
    end
    
    subgraph "Build Variants"
        Default["Default Build (--enable-tests)"]
        Debug["Debug Flags (--flags=debug)"]
        DebugAll["All Debug Flags (--flags=debug-parsing --flags=debug-serialisation)"]
        Doctest["Doctest Build (make doc-test)"]
        GHC10["GHC 10.0.0 alpha1 (--project-file=cabal.project.ghc-10.0.0)"]
    end
    
    Checkout["actions/checkout@v7"] --> InstallGoldLinker{{"Install gold linker for GHC 9.2/9.4 (Linux only)"}}
    InstallGoldLinker --> SwitchXDG["Switch off XDG directories (Linux only)"]
    SwitchXDG --> SetupHaskell["haskell-actions/setup@v2"]
    SetupHaskell --> InstallICU["Install ICU Library"]
    InstallICU --> ConfigureBuild["cabal build ${FLAGS} --dry-run"]
    ConfigureBuild --> CacheDeps["actions/cache/restore@v6"]
    CacheDeps --> InstallDeps["cabal build --only-dependencies"]
    InstallDeps --> BuildAgda["cabal build ${FLAGS}"]
    BuildAgda --> RunAgdaVersion["cabal run agda -- --version"]
    BuildAgda --> RunAgdaSetup["cabal run agda -- --setup"]
    BuildAgda --> RunAgdaHelp["cabal run agda -- --help"]
    BuildAgda --> RunDoctest["make doc-test (if matrix.doctest)"]
```

The Cabal workflow matrix includes GHC versions from `9.2.8` to `9.14.1`, and also an alpha version `10.0.0.20260917` with a specific project file `cabal.project.ghc-10.0.0` [.github/workflows/cabal.yml:133-145](). It also installs the `gold` linker for older GHC versions on Linux [.github/workflows/cabal.yml:33-36]() and explicitly switches off XDG directories for Cabal on Linux to ensure consistent behavior [.github/workflows/cabal.yml:37-40]().

Sources:
- [.github/workflows/cabal.yml:23-162]()
- [src/github/workflows/cabal.yml:35-110]()
- [.github/workflows/cabal.yml:33-40]()

### Cabal Install Workflow

The `cabal-install` workflow (`src/github/workflows/cabal-install.yml`) tests whether Agda can be built from its `sdist` tarball. It runs two jobs: one for a standard `cabal install` and another for `cabal install --lib` [src/github/workflows/cabal-install.yml:47-52](). This ensures that Agda can be installed both as an executable and as a library.

Sources:
- [src/github/workflows/cabal-install.yml:1-2]()
- [src/github/workflows/cabal-install.yml:47-52]()

## Test Workflow

The test workflow (`.github/workflows/test.yml`) is a comprehensive CI component that compiles Agda once and distributes the artifacts via `zstd` compression to downstream jobs like `cubical`, `ecosystem`, and `interaction-latex-html` [.github/workflows/test.yml:77-181]().

Title: Test Suite Pipeline Architecture
```mermaid
flowchart TD
    Trigger["Trigger: PR/Push/Schedule"] --> BuildJob
    
    subgraph "Build Job (ubuntu-26.04)"
        Checkout["Checkout Repository"]
        SetupHaskell["Setup Haskell (GHC 9.14.1)"]
        CopyStackYaml["Copy stack-${GHC_VER}.yaml to stack.yaml"]
        UpdatePackageIndex["stack update"]
        ListDependencies["stack ls dependencies"]
        DetermineICUVersion["pkg-config --modversion icu-i18n"]
        CacheRestore["actions/cache/restore@v6"]
        InstallDeps["make install-deps"]
        BuildAgda["make install-bin"]
        PackArtifacts["tar --use-compress-program zstd"]
        UploadArtifacts["actions/upload-artifact@v7"]
    end
    
    BuildJob --> |"agda-${runner.os}-${github.sha} artifacts"| CubicalJob
    BuildJob --> |"agda-${runner.os}-${github.sha} artifacts"| EcosystemJob
    BuildJob --> |"agda-${runner.os}-${github.sha} artifacts"| InteractionLatexHtmlJob
    
    subgraph "Cubical Job (ubuntu-26.04)"
        CubicalJob["cubical"]
        CubicalJob --> DownloadArtifacts["actions/download-artifact@v8"]
        DownloadArtifacts --> UnpackArtifacts["tar -xvf"]
        UnpackArtifacts --> SetupAgda["make setup-agda"]
        SetupAgda --> CubicalTest["make cubical-test"]
        SetupAgda --> CubicalSucceed["make cubical-succeed"]
    end

    subgraph "Ecosystem Job (ubuntu-26.04)"
        EcosystemJob["ecosystem"]
        EcosystemJob --> DownloadArtifactsE["actions/download-artifact@v8"]
        DownloadArtifactsE --> UnpackArtifactsE["tar -xvf"]
        UnpackArtifactsE --> SetupAgdaE["make setup-agda"]
        SetupAgdaE --> CheckoutLibrary["make ${{ matrix.library }}"]
        CheckoutLibrary --> TypeCheckLibrary["make ${{ matrix.library }}-test"]
    end

    subgraph "Interaction/LaTeX/HTML Job (ubuntu-26.04)"
        InteractionLatexHtmlJob["interaction-latex-html"]
        InteractionLatexHtmlJob --> DownloadArtifactsI["actions/download-artifact@v8"]
        DownloadArtifactsI --> UnpackArtifactsI["tar -xvf"]
        UnpackArtifactsI --> SetupAgdaI["make setup-agda"]
        SetupAgdaI --> InteractionTest["make interaction-test"]
        SetupAgdaI --> LatexHtmlTest["make latex-html-test"]
        SetupAgdaI --> UserManualTest["make user-manual-test"]
    end
```

The `build` job runs on `ubuntu-26.04` and uses GHC `9.14.1` [src/github/workflows/test.yml:62](). It checks out the repository with submodules [src/github/workflows/test.yml:113-117](), sets up Haskell with Stack [src/github/workflows/test.yml:119-127](), and builds Agda using `make install-bin` [src/github/workflows/test.yml:179-180](). The built artifacts are then packed using `zstd` and uploaded [src/github/workflows/test.yml:182-193]().

Downstream jobs like `cubical` [src/github/workflows/test.yml:98-128](), `ecosystem` [src/github/workflows/test.yml:129-171](), and `interaction-latex-html` [src/github/workflows/test.yml:172-202]() download these artifacts, unpack them, and run their respective test suites. The `ecosystem` job uses a matrix strategy to test various external Agda libraries like `agda-categories`, `agda-unimath`, `plfa`, and `TypeTopology` [src/github/workflows/test.yml:167-171]().

Sources:
- [.github/workflows/test.yml:14-181]()
- [src/github/workflows/test.yml:76-193]()
- [src/github/workflows/test.yml:98-128]()
- [src/github/workflows/test.yml:129-171]()
- [src/github/workflows/test.yml:172-202]()
- [src/github/workflows/test.yml:62]()
- [src/github/workflows/test.yml:113-117]()
- [src/github/workflows/test.yml:119-127]()
- [src/github/workflows/test.yml:179-180]()
- [src/github/workflows/test.yml:182-193]()
- [src/github/workflows/test.yml:167-171]()

## Documentation Building

### Haddock Documentation

The Haddock workflow (`.github/workflows/haddock.yml`) builds API documentation using `cabal haddock` with options for hyperlinked sources and quickjump, deploying the result to GitHub Pages for the `master` branch [.github/workflows/haddock.yml:9-62](). The workflow is triggered on pull requests and pushes to `master` when changes occur in `src/full/**.hs`, `Agda.cabal`, or the workflow file itself [.github/workflows/haddock.yml:71-82]().

Sources:
- [.github/workflows/haddock.yml:9-68]()
- [.github/workflows/haddock.yml:71-82]()

### User Manual

The User Manual workflow (`.github/workflows/user_manual.yml`) sets up Python 3.13, ImageMagick, and a TeX Live environment to build the user manual in both HTML and PDF formats via Sphinx and `make user-manual-pdf` / `make user-manual-html` [.github/workflows/user_manual.yml:9-47](). The generated PDF is uploaded as an artifact [.github/workflows/user_manual.yml:45-47](). This workflow is triggered by changes in `doc/user-manual/**` or the workflow file itself on pull requests and pushes to `master` [.github/workflows/user_manual.yml:50-59]().

Sources:
- [.github/workflows/user_manual.yml:9-48]()
- [.github/workflows/user_manual.yml:45-47]()
- [.github/workflows/user_manual.yml:50-59]()

## Deployment Process

The deployment workflow (`.github/workflows/deploy.yml`) builds Agda binary distributions for multiple target platforms (`windows-latest`, `macos-15`, `macos-26-intel`, and `ubuntu-latest`) using GHC 9.14.1 [.github/workflows/deploy.yml:12-172]().

Title: Binary Distribution Pipeline
```mermaid
flowchart TD
    subgraph "Deployment Matrix (.github/workflows/deploy.yml)"
        Win["windows-latest"]
        MacARM["macos-15"]
        MacIntel["macos-26-intel"]
        Linux["ubuntu-latest"]
    end

    BuildSteps["Build Execution"] --> Vars["Set up Platform Variables (args, bindist, filename, compress_cmd, content_type)"]
    Vars --> DisplayVars["Display build variables"]
    DisplayVars --> Alpine["Set up Alpine Linux (Linux only)"]
    Alpine --> SetupHaskell["haskell-actions/setup@v2 (non-Linux)"]
    SetupHaskell --> EnvSettings["Environment settings (non-Linux)"]
    EnvSettings --> InstallWinPackages["Install required packages (Windows)"]
    InstallWinPackages --> ConfigurePlan["cabal configure / build --dry-run (non-Linux)"]
    ConfigurePlan --> CacheDeps["Cache dependencies (non-Linux)"]
    CacheDeps --> BuildDepsAlpine["Build dependencies (Alpine Linux)"]
    BuildDepsAlpine --> BuildDeps["Build dependencies (non-Linux)"]
    BuildDeps --> BuildAgdaAlpine["Build Agda (Alpine Linux)"]
    BuildAgdaAlpine --> BuildAgda["Build Agda (non-Linux)"]
    BuildAgda --> MoveArtifacts["Move artefacts to ${{ steps.vars.outputs.bindist }}"]
    MoveArtifacts --> PackArtifacts["Pack artefacts (7z / tar.xz)"]
    PackArtifacts --> UploadArtifacts["actions/upload-artifact@v7"]
    
    UploadArtifacts --> Deploy["Deploy Job"]
    Deploy --> Release["GitHub Release Creation"]
```

The `build` job defines platform-specific arguments and compression commands [src/github/workflows/deploy.yml:48-59](). For Linux, it uses `jirutka/setup-alpine@v1` to install necessary packages and build Agda with `musl` for static linking [src/github/workflows/deploy.yml:141-155](), [src/github/workflows/deploy.yml:130-135](). For other OSes, `haskell-actions/setup@v2` is used [src/github/workflows/deploy.yml:157-162](). The built executable is then stripped and packed into a platform-specific archive (zip for Windows, tar.xz for macOS/Linux) [src/github/workflows/deploy.yml:147-162](), [src/github/workflows/deploy.yml:159-162](). These archives are uploaded as artifacts [src/github/workflows/deploy.yml:163-167]().

The `deploy` job, which depends on the `sanity-check` job (not fully shown but implied by `needs: sanity-check` in [.github/workflows/deploy.yml:181]()), is responsible for creating GitHub releases and attaching the built binaries. This job is triggered by pushes to tags matching `v[2-9]+.*` or upon successful completion of the "Build, Test, and Benchmark" workflow on the `master` branch [src/github/workflows/deploy.yml:13-20]().

Sources:
- [.github/workflows/deploy.yml:12-184]()
- [src/github/workflows/deploy.yml:20-158]()
- [src/github/workflows/deploy.yml:48-59]()
- [src/github/workflows/deploy.yml:141-155]()
- [src/github/workflows/deploy.yml:130-135]()
- [src/github/workflows/deploy.yml:157-162]()
- [src/github/workflows/deploy.yml:147-162]()
- [src/github/workflows/deploy.yml:159-162]()
- [src/github/workflows/deploy.yml:163-167]()
- [.github/workflows/deploy.yml:181]()
- [src/github/workflows/deploy.yml:13-20]()

## WASM Build

The WASM workflow (`.github/workflows/wasm.yml`) builds Agda for WebAssembly. It uses `ghcup` to install GHC and `wasm32-wasi` toolchain, then builds Agda using `cabal` with specific flags for WASM compilation. The resulting `.wasm` file is then uploaded as an artifact. This workflow is triggered on pushes to `master` and pull requests affecting relevant source files or the workflow itself.

Sources:
- [.github/workflows/wasm.yml:1-50]()

## Code Quality Checks

The whitespace workflow (`.github/workflows/whitespace.yml`) enforces formatting and correctness rules:
- Whitespace violations checked via `andreasabel/fix-whitespace-action@v1` [.github/workflows/whitespace.yml:15]().
- Filename case clashes are checked using `make check-filename-case-clashes` [.github/workflows/whitespace.yml:17-18]().
- Parser encoding verified via `make check-encoding` [.github/workflows/whitespace.yml:19-21]().
- Absence of `RecursiveDo` LANGUAGE extensions checked via `make check-mdo` [.github/workflows/whitespace.yml:22-24]().
- Source distribution package buildability verified via `cabal sdist` [.github/workflows/whitespace.yml:25-27]().

Sources:
- [.github/workflows/whitespace.yml:1-25]()
- [.github/workflows/whitespace.yml:17-18]()
- [.github/workflows/whitespace.yml:19-21]()
- [.github/workflows/whitespace.yml:22-24]()
- [.github/workflows/whitespace.yml:25-27]()

## CI/CD Resource Optimization

1.  **Auto-cancellation**: Workflows integrate `styfle/cancel-workflow-action@0.13.1` to automatically cancel obsolete queue items on pull requests [.github/workflows/stack.yml:9-19](). The `test.yml` workflow also includes a conditional cancellation for non-master branches [src/github/workflows/test.yml:106-111]().
2.  **Caching**: Caching strategy via `actions/cache/restore@v6` is extensively used. Keys are parameterized by OS, GHC version, Cabal/Stack version, ICU version, and hashes of `Agda.cabal`, `stack.yaml`, `deps.txt`, or `plan.json` to ensure cache invalidation when dependencies change [.github/workflows/stack.yml:82-93](), [.github/workflows/cabal.yml:174-182](), [src/github/workflows/test.yml:153-169]().
3.  **Artifact Compression**: Fast `zstd` compression is used to package build directories and intermediate files between jobs, reducing transfer times and storage [src/github/workflows/test.yml:182-184]().

Sources:
- [.github/workflows/stack.yml:9-19, 82-93]()
- [.github/workflows/cabal.yml:174-182]()
- [src/github/workflows/test.yml:153-169]()
- [src/github/workflows/test.yml:182-184]()
- [src/github/workflows/test.yml:106-111]()

---

# Page: Standard Library and External Dependencies

# Standard Library and External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [benchmark/monad/IndexedMap.agda](benchmark/monad/IndexedMap.agda)
- [benchmark/monad/Monad.agda](benchmark/monad/Monad.agda)
- [benchmark/monad/MonadPostulates.agda](benchmark/monad/MonadPostulates.agda)
- [ecosystem/README.md](ecosystem/README.md)
- [ecosystem/patches/agda-categories-use-vendored-std-lib.patch](ecosystem/patches/agda-categories-use-vendored-std-lib.patch)
- [src/data/lib/prim/Agda/Builtin/Bool.agda](src/data/lib/prim/Agda/Builtin/Bool.agda)
- [src/data/lib/prim/Agda/Builtin/Char.agda](src/data/lib/prim/Agda/Builtin/Char.agda)
- [src/data/lib/prim/Agda/Builtin/Equality.agda](src/data/lib/prim/Agda/Builtin/Equality.agda)
- [src/data/lib/prim/Agda/Builtin/FromNat.agda](src/data/lib/prim/Agda/Builtin/FromNat.agda)
- [src/data/lib/prim/Agda/Builtin/FromNeg.agda](src/data/lib/prim/Agda/Builtin/FromNeg.agda)
- [src/data/lib/prim/Agda/Builtin/FromString.agda](src/data/lib/prim/Agda/Builtin/FromString.agda)
- [src/data/lib/prim/Agda/Builtin/IO.agda](src/data/lib/prim/Agda/Builtin/IO.agda)
- [src/data/lib/prim/Agda/Builtin/Int.agda](src/data/lib/prim/Agda/Builtin/Int.agda)
- [src/data/lib/prim/Agda/Builtin/List.agda](src/data/lib/prim/Agda/Builtin/List.agda)
- [src/data/lib/prim/Agda/Builtin/Nat.agda](src/data/lib/prim/Agda/Builtin/Nat.agda)
- [src/data/lib/prim/Agda/Builtin/String.agda](src/data/lib/prim/Agda/Builtin/String.agda)
- [src/data/lib/prim/Agda/Builtin/Unit.agda](src/data/lib/prim/Agda/Builtin/Unit.agda)
- [src/data/lib/prim/Agda/Primitive.agda](src/data/lib/prim/Agda/Primitive.agda)
- [test/Compiler/with-stdlib/DivMod.agda](test/Compiler/with-stdlib/DivMod.agda)
- [test/Compiler/with-stdlib/HelloWorld.agda](test/Compiler/with-stdlib/HelloWorld.agda)
- [test/Compiler/with-stdlib/HelloWorldPrim.agda](test/Compiler/with-stdlib/HelloWorldPrim.agda)
- [test/Compiler/with-stdlib/ShowNat.agda](test/Compiler/with-stdlib/ShowNat.agda)
- [test/Compiler/with-stdlib/TrustMe.agda](test/Compiler/with-stdlib/TrustMe.agda)
- [test/Compiler/with-stdlib/Vec.agda](test/Compiler/with-stdlib/Vec.agda)
- [test/Compiler/with-stdlib/dimensions.agda](test/Compiler/with-stdlib/dimensions.agda)
- [test/Fail/Issue3604.agda](test/Fail/Issue3604.agda)
- [test/Fail/Issue3604.err](test/Fail/Issue3604.err)
- [test/Fail/Issue8704-false.agda](test/Fail/Issue8704-false.agda)
- [test/Fail/Issue8704-false.err](test/Fail/Issue8704-false.err)
- [test/Fail/Issue8828-abstract.agda](test/Fail/Issue8828-abstract.agda)
- [test/Fail/Issue8828-abstract.err](test/Fail/Issue8828-abstract.err)
- [test/Fail/Issue8828-module.agda](test/Fail/Issue8828-module.agda)
- [test/Fail/Issue8828-module.err](test/Fail/Issue8828-module.err)
- [test/Fail/Issue8828-opaque.agda](test/Fail/Issue8828-opaque.agda)
- [test/Fail/Issue8828-opaque.err](test/Fail/Issue8828-opaque.err)
- [test/Fail/MetasSolvedInAbstractBlock.agda](test/Fail/MetasSolvedInAbstractBlock.agda)
- [test/Fail/MetasSolvedInAbstractBlock.err](test/Fail/MetasSolvedInAbstractBlock.err)
- [test/LibSucceed/InstanceArguments/01-arguments.agda](test/LibSucceed/InstanceArguments/01-arguments.agda)
- [test/LibSucceed/InstanceArguments/02-classes-indep.agda](test/LibSucceed/InstanceArguments/02-classes-indep.agda)
- [test/LibSucceed/InstanceArguments/03-classes.agda](test/LibSucceed/InstanceArguments/03-classes.agda)
- [test/LibSucceed/InstanceArguments/04-equality.agda](test/LibSucceed/InstanceArguments/04-equality.agda)
- [test/LibSucceed/InstanceArguments/05-equality-std1.agda](test/LibSucceed/InstanceArguments/05-equality-std1.agda)
- [test/LibSucceed/InstanceArguments/05-equality-std2.agda](test/LibSucceed/InstanceArguments/05-equality-std2.agda)
- [test/LibSucceed/InstanceArguments/06-listEquality.agda](test/LibSucceed/InstanceArguments/06-listEquality.agda)
- [test/LibSucceed/InstanceArguments/07-subclasses.agda](test/LibSucceed/InstanceArguments/07-subclasses.agda)
- [test/LibSucceed/InstanceArguments/08-higherOrder.agda](test/LibSucceed/InstanceArguments/08-higherOrder.agda)
- [test/LibSucceed/InstanceArguments/09-higherOrderClasses.agda](test/LibSucceed/InstanceArguments/09-higherOrderClasses.agda)
- [test/LibSucceed/InstanceArguments/11-monads.agda](test/LibSucceed/InstanceArguments/11-monads.agda)
- [test/LibSucceed/Issue1382.agda](test/LibSucceed/Issue1382.agda)
- [test/LibSucceed/Issue421.agda](test/LibSucceed/Issue421.agda)
- [test/LibSucceed/Issue784/Values.agda](test/LibSucceed/Issue784/Values.agda)
- [test/LibSucceed/Issue846/DivModUtils.agda](test/LibSucceed/Issue846/DivModUtils.agda)
- [test/LibSucceed/Issue846/OldDivMod.agda](test/LibSucceed/Issue846/OldDivMod.agda)
- [test/LibSucceed/SizeInconsistentMeta4.agda](test/LibSucceed/SizeInconsistentMeta4.agda)
- [test/lib-interaction/Issue2066.agda](test/lib-interaction/Issue2066.agda)
- [test/lib-interaction/Issue2066.in](test/lib-interaction/Issue2066.in)
- [test/lib-interaction/Issue2066.out](test/lib-interaction/Issue2066.out)

</details>





This page documents the role of external Agda libraries—specifically the Agda Standard Library (`agda-stdlib`) and the `cubical` library—as git submodules within the Agda repository. It explains how these dependencies are integrated into the test suite and benchmarks, and describes the relationship between Agda's built-in primitives and external libraries.

---

## Git Submodules

The Agda repository includes two primary external libraries as git submodules. These are defined in the `.gitmodules` file at the repository root [.gitmodules:1-7]().

| Submodule | Local Path | Remote URL | Branch/Tracking |
|:---|:---|:---|:---|
| `std-lib` | `std-lib` | `https://github.com/agda/agda-stdlib` | `agda-master` [.gitmodules:4-4]() |
| `cubical` | `cubical` | `https://github.com/agda/cubical` | default |

The `std-lib` submodule tracks the `agda-master` branch [.gitmodules:4-4](), which allows the standard library to stay in sync with the latest internal changes in the Agda compiler during development. These submodules are not initialized by default; developers must use `git submodule update --init` to populate these directories.

### Ecosystem Projects

In addition to the standard library and cubical submodules, the Agda repository also includes several third-party projects under the `ecosystem/` directory as git submodules [.gitmodules:8-14](). These projects are used for regression testing to ensure that changes in Agda do not break existing large-scale developments. They are configured with `update = none` to prevent automatic population during a recursive clone, and are checked out on demand by the Makefile [.gitmodules:13-14]().

| Ecosystem Project | Local Path | Remote URL | Update Strategy |
|:---|:---|:---|:---|
| `agda-categories` | `ecosystem/agda-categories` | `https://github.com/agda/agda-categories.git` | `none` [.gitmodules:18-18]() |
| `agda-unimath` | `ecosystem/agda-unimath` | `https://github.com/UniMath/agda-unimath.git` | `none` [.gitmodules:25-25]() |
| `plfa` | `ecosystem/plfa` | `https://github.com/plfa/plfa.github.io.git` | `none` [.gitmodules:29-29]() |
| `TypeTopology` | `ecosystem/TypeTopology` | `https://github.com/martinescardo/TypeTopology.git` | `none` [.gitmodules:33-33]() |

The `agda-categories` submodule is specifically marked with `ignore = dirty` because its `.agda-lib` file is patched to use the vendored `std-lib`, which would otherwise cause it to appear as dirty in the working tree [.gitmodules:19-21]().

Sources: [.gitmodules:1-33]()

---

## Built-in Primitive Modules

Agda includes a set of "built-in" modules that are distributed with the compiler itself, located in `src/data/lib/prim/`. These modules provide the base definitions for types and operations that the compiler has special knowledge of (e.g., via the `BUILTIN` pragma or the `primitive` keyword).

### Agda.Primitive
The module `Agda.Primitive` is the most fundamental, defining universe levels. It uses `BUILTIN` pragmas to map Agda names to internal compiler concepts like `Prop`, `Set`, and `Level` [src/data/lib/prim/Agda/Primitive.agda:13-22]().

Key primitives defined in `Agda.Primitive`:
- `lzero`: The base universe level [src/data/lib/prim/Agda/Primitive.agda:35-35]().
- `lsuc`: The successor function for levels [src/data/lib/prim/Agda/Primitive.agda:36-36]().
- `_⊔_`: The maximum operator for level polymorphism [src/data/lib/prim/Agda/Primitive.agda:37-37]().

### Agda.Builtin Modules
Other modules in `src/data/lib/prim/Agda/Builtin/` define basic data types and link them to the compiler's internal representations or backend-specific implementations (like JavaScript or MAlonzo).

| Module | Key Entities | Pragma Example | Description |
|:---|:---|:---|:---|
| `Agda.Builtin.Bool` | `Bool`, `true`, `false` | `{-# BUILTIN BOOL Bool #-}` [src/data/lib/prim/Agda/Builtin/Bool.agda:10-10]() | Enables primitive functions returning booleans and GHC backend compilation to Haskell `Bool`. |
| `Agda.Builtin.Char` | `Char`, `primCharEquality`, `primCharToNat` | `{-# BUILTIN CHAR Char #-}` [src/data/lib/prim/Agda/Builtin/Char.agda:10-10]() | Provides character type and related primitives. |
| `Agda.Builtin.Equality` | `_≡_`, `refl` | `{-# BUILTIN REFL refl #-}` [src/data/lib/prim/Agda/Builtin/Equality.agda:9]() | Defines propositional equality. |
| `Agda.Builtin.FromNat` | `FromNat` | `{-# BUILTIN FROMNAT FromNat #-}` [src/data/lib/prim/Agda/Builtin/FromNat.agda:10-10]() | Type class for converting natural numbers to other types. |
| `Agda.Builtin.FromString` | `FromString` | `{-# BUILTIN FROMSTRING FromString #-}` [src/data/lib/prim/Agda/Builtin/FromString.agda:10-10]() | Type class for converting strings to other types. |
| `Agda.Builtin.FromNeg` | `FromNeg` | `{-# BUILTIN FROMNEG FromNeg #-}` [src/data/lib/prim/Agda/Builtin/FromNeg.agda:10-10]() | Type class for converting negative integers to other types. |
| `Agda.Builtin.Int` | `Int`, `pos`, `neg` | `{-# BUILTIN INT Int #-}` [src/data/lib/prim/Agda/Builtin/Int.agda:10-10]() | Provides integer type and related primitives. |
| `Agda.Builtin.IO` | `IO` | `{-# BUILTIN IO IO #-}` [src/data/lib/prim/Agda/Builtin/IO.agda:7-7]() | Defines the `IO` monad for side effects. Includes `FOREIGN GHC` and `COMPILE GHC` pragmas for Haskell backend [src/data/lib/prim/Agda/Builtin/IO.agda:9-10](). |
| `Agda.Builtin.List` | `List`, `[]`, `_∷_` | `{-# BUILTIN LIST List #-}` [src/data/lib/prim/Agda/Builtin/List.agda:10-10]() | Enables primitive functions for lists and GHC backend compilation to Haskell lists. Includes `COMPILE JS` pragmas for JavaScript backend [src/data/lib/prim/Agda/Builtin/List.agda:12-16](). |
| `Agda.Builtin.Maybe` | `Maybe`, `nothing`, `just` | `{-# BUILTIN MAYBE Maybe #-}` [src/data/lib/prim/Agda/Builtin/Maybe.agda:9]() | Enables primitive functions for `Maybe` types and GHC backend compilation to Haskell `Maybe`. |
| `Agda.Builtin.Nat` | `Nat`, `zero`, `suc` | `{-# BUILTIN NATURAL Nat #-}` [src/data/lib/prim/Agda/Builtin/Nat.agda:12-12]() | Enables natural number literals, Haskell integer representation at compile-time, and backend compilation to appropriate number types. Includes `COMPILE JS` pragmas for JavaScript backend for `div-helper` and `mod-helper` [src/data/lib/prim/Agda/Builtin/Nat.agda:107-107](), [src/data/lib/prim/Agda/Builtin/Nat.agda:167-173](). |
| `Agda.Builtin.Sigma` | `Σ`, `_,_`, `fst`, `snd` | `{-# BUILTIN SIGMA Σ #-}` [src/data/lib/prim/Agda/Builtin/Sigma.agda:10-10]() | Defines the built-in dependent pair type. |
| `Agda.Builtin.String` | `String` | `{-# BUILTIN STRING String #-}` [src/data/lib/prim/Agda/Builtin/String.agda:13-13]() | Provides string type and related primitives. Includes `COMPILE JS` pragmas for JavaScript backend [src/data/lib/prim/Agda/Builtin/String.agda:25-36](). |
| `Agda.Builtin.Unit` | `⊤` | `{-# BUILTIN UNIT ⊤ #-}` [src/data/lib/prim/Agda/Builtin/Unit.agda:10-10]() | Required for primitive operations in the reflected type checking monad. |

These modules often contain `COMPILE JS` pragmas to provide the JavaScript backend with native implementations for primitives, such as string concatenation or list construction, as well as helper functions.

Sources: [src/data/lib/prim/Agda/Primitive.agda:1-41](), [src/data/lib/prim/Agda/Builtin/Bool.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Char.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Equality.agda:1-9](), [src/data/lib/prim/Agda/Builtin/FromNat.agda:1-10](), [src/data/lib/prim/Agda/Builtin/FromString.agda:1-10](), [src/data/lib/prim/Agda/Builtin/FromNeg.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Int.agda:1-10](), [src/data/lib/prim/Agda/Builtin/IO.agda:1-10](), [src/data/lib/prim/Agda/Builtin/List.agda:1-16](), [src/data/lib/prim/Agda/Builtin/Maybe.agda:1-9](), [src/data/lib/prim/Agda/Builtin/Nat.agda:1-173](), [src/data/lib/prim/Agda/Builtin/Sigma.agda:1-10](), [src/data/lib/prim/Agda/Builtin/String.agda:1-36](), [src/data/lib/prim/Agda/Builtin/Unit.agda:1-10]()

---

## Dependency and Data Flow

The following diagram illustrates how external libraries and internal primitives are organized and how they flow into the Agda testing infrastructure, bridging code entity identifiers to system architecture.

**Figure: External Dependency Architecture**
```mermaid
graph TD
    subgraph "AgdaRepositoryRoot"
        prim_dir["src/data/lib/prim/"]
        tests_dir["test/"]
        std_sub["std-lib/"]
        cub_sub["cubical/"]
        ecosystem_dir["ecosystem/"]
    end

    subgraph "ExternalRepositories"
        remote_std["agda/agda-stdlib"]
        remote_cub["agda/cubical"]
        remote_agda_cat["agda/agda-categories"]
        remote_agda_unimath["UniMath/agda-unimath"]
        remote_plfa["plfa/plfa.github.io"]
        remote_typetop["martinescardo/TypeTopology"]
    end

    remote_std -- "git submodule (agda-master)" --> std_sub
    remote_cub -- "git submodule" --> cub_sub

    remote_agda_cat -- "git submodule (update=none)" --> ecosystem_agda_cat[ecosystem/agda-categories]
    remote_agda_unimath -- "git submodule (update=none)" --> ecosystem_agda_unimath[ecosystem/agda-unimath]
    remote_plfa -- "git submodule (update=none)" --> ecosystem_plfa[ecosystem/plfa]
    remote_typetop -- "git submodule (update=none)" --> ecosystem_typetop[ecosystem/TypeTopology]

    prim_dir -- "Preloaded by" --> AgdaCompiler["AgdaCompiler"]
    std_sub -- "Imported by" --> lib_succeed_tests["test/LibSucceed/"]
    std_sub -- "Imported by" --> compiler_tests["test/Compiler/with-stdlib/"]
    cub_sub -- "Imported by" --> cubical_tests["test/Cubical/"]
    ecosystem_dir -- "Used by" --> ecosystem_tests["Makefile ecosystem-test goal"]

    AgdaCompiler -- "Verifies" --> tests_dir
```

Sources: [.gitmodules:1-33](), [test/LibSucceed/Issue846/DivModUtils.agda:1-18](), [test/Compiler/with-stdlib/TrustMe.agda:1-22]()

---

## Usage in Tests and Benchmarks

External dependencies are heavily utilized in Agda's integration and regression tests.

### Interaction and Library Tests
The `test/lib-interaction/` and `test/interaction/` directories use `Makefile` configurations to run tests that depend on these libraries. For example, `test/lib-interaction/Issue2066.agda` uses `Data.Empty.⊥` which is part of the standard library [test/lib-interaction/Issue2066.out:5-5](). The `filter` variable in these Makefiles is used to sanitize absolute paths to the standard library and primitives in "golden" output files to ensure portability across different environments (local vs. CI).

### LibSucceed and Compiler Tests
- **`test/LibSucceed`**: Contains complex Agda code that imports the standard library to verify type-checker correctness. For instance, `DivModUtils.agda` imports `Data.Nat`, `Data.Fin`, and `Relation.Binary` from the standard library submodule [test/LibSucceed/Issue846/DivModUtils.agda:3-18](). `InstanceArguments/11-monads.agda` imports `Effect.Monad` and `Data.List` from the standard library [test/LibSucceed/InstanceArguments/11-monads.agda:11-27](). The `mkLibSucceedTest` function in `LibSucceed.Tests.hs` explicitly adds `std-lib/src` to the include path for these tests [test/LibSucceed/Tests.hs:82-82]().
- **`test/Compiler/with-stdlib`**: Specifically tests backends (like GHC or JS) using programs that depend on the standard library, such as `TrustMe.agda`, which imports `Data.String`, `Data.String.Unsafe`, `Data.Unit.Polymorphic`, `IO`, and `IO.Primitive.Core` [test/Compiler/with-stdlib/TrustMe.agda:5-9]().

### Benchmarks
The `benchmark/monad/` directory contains Agda modules that define a parser monad. These modules make extensive use of standard library components like `Relation.Binary`, `Data.Product`, `Data.List`, `Data.Maybe`, and `Effect.Monad` [benchmark/monad/Monad.agda:5-10](), [benchmark/monad/MonadPostulates.agda:5-10](). The `MonadPostulates.agda` module postulates types and relations that are then used to define the parser monad, demonstrating a complex application of library features [benchmark/monad/MonadPostulates.agda:14-48]().

### Build and Whitespace Management
The project uses a `fix-whitespace` tool to maintain code quality. The `fix-whitespace.yaml` configuration explicitly excludes the `std-lib` directory from whitespace checks, as it is an external dependency managed by its own repository.

Sources: [test/lib-interaction/Issue2066.out:1-9](), [test/LibSucceed/Issue846/DivModUtils.agda:1-18](), [test/LibSucceed/InstanceArguments/11-monads.agda:1-71](), [test/LibSucceed/Tests.hs:82-82](), [test/Compiler/with-stdlib/TrustMe.agda:1-22](), [benchmark/monad/Monad.agda:1-218](), [benchmark/monad/MonadPostulates.agda:1-221]()

---

## Relationship Diagram: Primitives vs. Std-lib

This diagram maps the conceptual relationship between the compiler's internal primitive code entities and the user-facing Standard Library modules used in test suites like `test/LibSucceed/Issue846/DivModUtils.agda`.

**Figure: From Primitives to High-Level Library**
```mermaid
graph LR
    subgraph "Agda Built-in Primitives (src/data/lib/prim/)"
        P_Prim["Agda.Primitive"]
        P_Nat["Agda.Builtin.Nat"]
        P_List["Agda.Builtin.List"]
        P_Char["Agda.Builtin.Char"]
        P_Bool["Agda.Builtin.Bool"]
        P_Sigma["Agda.Builtin.Sigma"]
        P_String["Agda.Builtin.String"]
        P_Maybe["Agda.Builtin.Maybe"]
        P_Unit["Agda.Builtin.Unit"]
        P_IO["Agda.Builtin.IO"]
        P_Int["Agda.Builtin.Int"]
        P_Equality["Agda.Builtin.Equality"]
    end

    subgraph "Agda Standard Library (std-lib/src/)"
        SL_Nat["Data.Nat"]
        SL_Fin["Data.Fin"]
        SL_RelBin["Relation.Binary"]
        SL_List["Data.List"]
        SL_EffectMonad["Effect.Monad"]
        SL_String["Data.String"]
        SL_Bool["Data.Bool"]
        SL_Unit["Data.Unit"]
        SL_Empty["Data.Empty"]
        SL_Integer["Data.Integer"]
        SL_IO["IO"]
    end

    subgraph "Test Modules"
        T_DivMod["test/LibSucceed/Issue846/DivModUtils.agda"]
        T_Monads["test/LibSucceed/InstanceArguments/11-monads.agda"]
        T_TrustMe["test/Compiler/with-stdlib/TrustMe.agda"]
        T_Dimensions["test/Compiler/with-stdlib/dimensions.agda"]
        T_Values["test/LibSucceed/Issue784/Values.agda"]
        T_MonadPostulates["benchmark/monad/MonadPostulates.agda"]
    end

    P_Prim -- "BUILTIN LEVEL" --> SL_Nat
    P_Nat -- "BUILTIN NATURAL" --> SL_Nat
    P_List -- "BUILTIN LIST" --> SL_List
    P_Bool -- "BUILTIN BOOL" --> SL_Bool
    P_Sigma -- "BUILTIN SIGMA" --> SL_EffectMonad
    P_String -- "BUILTIN STRING" --> SL_String
    P_Maybe -- "BUILTIN MAYBE" --> SL_EffectMonad
    P_Unit -- "BUILTIN UNIT" --> SL_Unit
    P_IO -- "BUILTIN IO" --> SL_IO
    P_Int -- "BUILTIN INT" --> SL_Integer
    P_Equality -- "BUILTIN REFL" --> SL_RelBin

    SL_Nat -- "Imports" --> T_DivMod
    SL_Fin -- "Imports" --> T_DivMod
    SL_RelBin -- "Imports" --> T_DivMod
    SL_List -- "Imports" --> T_Monads
    SL_EffectMonad -- "Imports" --> T_Monads
    SL_String -- "Imports" --> T_TrustMe
    SL_Unit -- "Imports" --> T_TrustMe
    SL_String -- "Imports" --> T_Values
    SL_Bool -- "Imports" --> T_Values
    SL_List -- "Imports" --> T_Values
    SL_Empty -- "Imports" --> T_Values
    SL_IO -- "Imports" --> T_TrustMe
    SL_Integer -- "Imports" --> T_Dimensions
    SL_Nat -- "Imports" --> T_Dimensions

    P_Nat -- "Used in" --> T_MonadPostulates
    P_Prim -- "Used in" --> T_MonadPostulates
```

Sources: [src/data/lib/prim/Agda/Primitive.agda:1-41](), [src/data/lib/prim/Agda/Builtin/Nat.agda:1-173](), [src/data/lib/prim/Agda/Builtin/List.agda:1-16](), [src/data/lib/prim/Agda/Builtin/Char.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Bool.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Sigma.agda:1-10](), [src/data/lib/prim/Agda/Builtin/String.agda:1-36](), [src/data/lib/prim/Agda/Builtin/Maybe.agda:1-9](), [src/data/lib/prim/Agda/Builtin/Unit.agda:1-10](), [src/data/lib/prim/Agda/Builtin/IO.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Int.agda:1-10](), [src/data/lib/prim/Agda/Builtin/Equality.agda:1-9](), [test/LibSucceed/Issue846/DivModUtils.agda:1-18](), [test/LibSucceed/InstanceArguments/11-monads.agda:1-71](), [test/Compiler/with-stdlib/TrustMe.agda:1-22](), [test/Compiler/with-stdlib/dimensions.agda:1-244](), [test/LibSucceed/Issue784/Values.agda:1-198](), [benchmark/monad/MonadPostulates.agda:1-221]()

---

# Page: Release Process and GHC Version Support

# Release Process and GHC Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [HACKING.md](HACKING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [doc/HCAR/Agda-AA-May-2014.tex](doc/HCAR/Agda-AA-May-2014.tex)
- [doc/HCAR/Agda-AA-Nov2013.tex](doc/HCAR/Agda-AA-Nov2013.tex)
- [doc/HCAR/Agda-AA.tex](doc/HCAR/Agda-AA.tex)
- [doc/HCAR/Agda-NA-Nov2013.tex](doc/HCAR/Agda-NA-Nov2013.tex)
- [doc/HCAR/Agda-UA.tex](doc/HCAR/Agda-UA.tex)
- [doc/HCAR/May-2017.tex](doc/HCAR/May-2017.tex)
- [doc/HCAR/May-2018.tex](doc/HCAR/May-2018.tex)
- [doc/release-notes/2.8.0.1.md](doc/release-notes/2.8.0.1.md)
- [doc/release-notes/2.8.0.2.md](doc/release-notes/2.8.0.2.md)
- [doc/user-manual/team.rst](doc/user-manual/team.rst)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [notes/agda-future-branch-releases.txt](notes/agda-future-branch-releases.txt)
- [notes/agda-releases-candidates.txt](notes/agda-releases-candidates.txt)
- [notes/agda-releases.txt](notes/agda-releases.txt)
- [notes/ghc-releases.md](notes/ghc-releases.md)
- [release.sh](release.sh)
- [src/release-tools/change-version.bash](src/release-tools/change-version.bash)
- [src/setup/Agda/Setup.hs](src/setup/Agda/Setup.hs)
- [test/Interaction/Simple/Tests.hs](test/Interaction/Simple/Tests.hs)
- [test/Interaction/Token-highlighting-literate-md.in](test/Interaction/Token-highlighting-literate-md.in)
- [test/Interaction/Token-highlighting-literate-md.lagda.md](test/Interaction/Token-highlighting-literate-md.lagda.md)
- [test/Interaction/Token-highlighting-literate-md.out](test/Interaction/Token-highlighting-literate-md.out)

</details>



This page documents the Agda release process for maintenance, stable, and release candidate (RC) releases. It also details the procedure for adding support for new GHC versions, the configuration files that must be updated, and the role of the automation scripts provided in the repository.

---

## Release Types and Procedures

Agda follows a structured release cycle including Release Candidates (RC), Stable Releases, and Maintenance/Bug-fix releases.

### 1. Release Candidates (RC)
Release candidates are named using the convention `(V-1).YYYYMMDD`. For example, an RC for version 2.6.4 would be named `2.6.3.20230804` [notes/agda-releases-candidates.txt:57-67]().

**Key Steps for RC:**
1.  **Preparation:** Fast-forward `std-lib` and `cubical` submodules to the latest `master` [notes/agda-releases-candidates.txt:6-10]().
2.  **Changelog:** Run `closed-issues-for-milestone` to populate the CHANGELOG using `.github/release.yml` exclusions, and fix whitespace via `make check-whitespace` [notes/agda-releases-candidates.txt:14-34]().
3.  **Branching:** Create a new branch `release-$MAJOR_VERSION` from `master` [notes/agda-releases-candidates.txt:76-78]().
4.  **Version Update:** Use `src/release-tools/change-version.bash` to set the RC version [notes/agda-releases-candidates.txt:88-90](), [src/release-tools/change-version.bash:1-44]().
5.  **Cabal Cleanup:** Remove the test-suite and `-Werror` from `Agda.cabal` for Hackage compliance [notes/agda-releases-candidates.txt:111-114]().
6.  **Distribution:** Build source distribution (`cabal sdist`) and upload to Hackage [notes/agda-releases-candidates.txt:121-152]().

Sources: [notes/agda-releases-candidates.txt:1-169]()

### 2. Stable Releases
Stable releases follow the RC phase once the release branch is verified.

**Key Steps for Stable:**
1.  **Documentation Links:** Update CHANGELOG links from `latest` to the specific versioned Read the Docs URL (e.g., `v2.6.4`) [notes/agda-releases.txt:74-76]().
2.  **Version Finalization:** Update version from the RC string to the final stable version [notes/agda-releases.txt:78-80]().
3.  **Verification:** Run full test suite (`make test`) and verify the user manual PDF (`make user-manual-pdf`) [notes/agda-releases.txt:88-99]().
4.  **Deployment:** Update workflows in `src/github/workflows/deploy.yml` with the new tag [notes/agda-releases.txt:162-165]().
5.  **Post-Release:** Move the CHANGELOG for the version to `doc/release-notes/<version>.md` and create a fresh CHANGELOG file for the next development cycle [notes/agda-releases.txt:150-160]().

Sources: [notes/agda-releases.txt:1-206]()

### 3. Maintenance Releases
If a bug-fix release is issued, the buggy version must be deprecated on Hackage [notes/agda-releases.txt:198-199]().

Sources: [notes/agda-releases.txt:1-206]()

---

## Version Number Tracking

The Agda version string is propagated throughout the build and documentation system via `src/release-tools/change-version.bash` [src/release-tools/change-version.bash:1-44]().

Diagram: Version Propagation via change-version.bash
```mermaid
graph TD
  Script["src/release-tools/change-version.bash"]
  
  subgraph "Build System"
    Cabal["Agda.cabal"]
    MK["mk/versions.mk"]
    Solver["src/size-solver/size-solver.cabal"]
  end

  subgraph "Emacs Mode"
    Elisp["src/data/emacs-mode/agda2-mode.el"]
    Pkg["src/data/emacs-mode/agda2-mode-pkg.el"]
  end

  subgraph "Documentation"
    Sty["src/data/latex/agda.sty"]
    Conf["doc/user-manual/conf.py"]
  end

  subgraph "Test Goldens"
    Err["test/Fail/*.err"]
    Out["test/Interaction/*.out"]
  end

  Script --> Cabal
  Script --> MK
  Script --> Solver
  Script --> Elisp
  Script --> Pkg
  Script --> Sty
  Script --> Conf
  Script --> Err
  Script --> Out
```
Sources: [src/release-tools/change-version.bash:1-44](), [notes/agda-releases.txt:78-80]()

---

## Adding Support for a New GHC Version

Adding support for a new GHC version (e.g., X.Y.Z) requires updating metadata and verifying the build across multiple tools [notes/ghc-releases.md:1-78]().

### Procedure Checklist
1.  **Build Verification:** Install dependencies and build Agda using the new GHC version via `make install-bin` [notes/ghc-releases.md:12-18]().
2.  **Tooling Check:** Verify `make fix-whitespace`, `make haddock`, and `make install-agda-bisect` work with the new compiler [notes/ghc-releases.md:20-36]().
3.  **Metadata Update:** Update the `tested-with` field in all `.cabal` files and `std-lib/lib.agda` [notes/ghc-releases.md:40-49]().
    *   For `agda-bisect`, the `tested-with` field is located in its cabal configuration [src/agda-bisect/agda-bisect.cabal:7-22]().
    *   For `size-solver`, the `tested-with` field is located in [src/size-solver/size-solver.cabal:15-24]().
    *   For `closed-issues-for-milestone`, the `tested-with` field is located in its project configuration [src/release-tools/closed-issues-for-milestone/closed-issues-for-milestone.cabal:14-22]().
4.  **Stack Support:** Create a new `stack-X.Y.Z.yaml` using the new GHC resolver and add it to `extra-source-files` in `Agda.cabal` [notes/ghc-releases.md:50-58]().
5.  **CI Integration:** Add the new GHC version to GitHub Actions workflows [notes/ghc-releases.md:61-62]().

Sources: [notes/ghc-releases.md:1-78]()

### The `change-tested-with-field.bash` Script
For patch/bug-fix releases of GHC (where only the last digit changes), the script `src/release-tools/change-tested-with-field.bash` can be used to update the `tested-with` fields across `.cabal` configuration files [src/release-tools/change-tested-with-field.bash:1-18]().

**Usage:**
```bash
./src/release-tools/change-tested-with-field.bash 9.4.7 9.4.8
```

Sources: [src/release-tools/change-tested-with-field.bash:1-18]()

---

## Configuration File Updates

### Stack Configuration
For every supported GHC version, a corresponding `stack-X.Y.Z.yaml` file should exist in the repository root or release directories. These files allow developers to build Agda with a specific GHC version using Stack and must be added to the `extra-source-files` section of `Agda.cabal` [notes/ghc-releases.md:50-58](). An example of such a configuration is found under release tools paths [src/release-tools/closed-issues-for-milestone/stack-9.8.yaml]().

### Cabal Configuration
The main `Agda.cabal` file contains the authoritative list of supported compilers in its `tested-with` field [notes/ghc-releases.md:40-47]().

Diagram: GHC Version Addition Data Flow
```mermaid
flowchart LR
  NewGHC["NewGHCVersion"] --> Cabal["UpdateAgda.cabal\n(tested-with field)"]
  NewGHC --> Stack["CreateStackConfig\n(stack-X.Y.Z.yaml)"]
  Stack --> CabalExtra["AddToAgda.cabal\n(extra-source-files)"]
  Cabal --> CI["UpdateGitHubWorkflows\n(.github/workflows/*.yml)"]
  Cabal --> Manual["UpdateInstallationManual\n(installation.rst)"]
```
Sources: [notes/ghc-releases.md:50-75](), [src/release-tools/change-tested-with-field.bash:1-18](), [src/release-tools/closed-issues-for-milestone/stack-9.8.yaml]()

---

## Summary of Release Tools

| Script/Program | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `change-version.bash` | Synchronizes Agda version string across all source and doc files | [src/release-tools/change-version.bash:3-9]() |
| `change-tested-with-field.bash` | Updates GHC version constraints in all `.cabal` files | [src/release-tools/change-tested-with-field.bash:3-9]() |
| `closed-issues-for-milestone` | Fetches closed issues from GitHub for the CHANGELOG using `.github/release.yml` | [notes/agda-releases.txt:20-21]() |
| `check-whitespace` | Ensures no trailing whitespace or encoding issues exist in CHANGELOG | [notes/agda-releases.txt:36-38]() |

Sources: [src/release-tools/change-version.bash:1-44](), [src/release-tools/change-tested-with-field.bash:1-18](), [notes/agda-releases.txt:1-40]()

---

# Page: Test Suite Infrastructure

# Test Suite Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/Benchmark.hs](benchmark/Benchmark.hs)
- [benchmark/Makefile](benchmark/Makefile)
- [benchmark/misc/InstanceArgs.agda](benchmark/misc/InstanceArgs.agda)
- [benchmark/monad/IndexedMap.agda](benchmark/monad/IndexedMap.agda)
- [benchmark/monad/Monad.agda](benchmark/monad/Monad.agda)
- [benchmark/monad/MonadPostulates.agda](benchmark/monad/MonadPostulates.agda)
- [benchmark/nofib/N-queens.agda](benchmark/nofib/N-queens.agda)
- [benchmark/notes](benchmark/notes)
- [benchmark/tests.mk](benchmark/tests.mk)
- [examples/Makefile](examples/Makefile)
- [examples/compiler/Not-named-according-to-the-Haskell-lexical-syntax.agda](examples/compiler/Not-named-according-to-the-Haskell-lexical-syntax.agda)
- [examples/compiler/main.agda](examples/compiler/main.agda)
- [examples/simple-lib/Lib/IO.agda](examples/simple-lib/Lib/IO.agda)
- [examples/simple-lib/Lib/List.agda](examples/simple-lib/Lib/List.agda)
- [examples/simple-lib/Lib/Maybe.agda](examples/simple-lib/Lib/Maybe.agda)
- [mk/README.md](mk/README.md)
- [mk/cabal.mk](mk/cabal.mk)
- [mk/common.mk](mk/common.mk)
- [mk/ghc.mk](mk/ghc.mk)
- [mk/paths.mk](mk/paths.mk)
- [mk/pretty.mk](mk/pretty.mk)
- [mk/stack.mk](mk/stack.mk)
- [src/data/JS/agda-rts.js](src/data/JS/agda-rts.js)
- [src/full/Agda/Compiler/JS/Compiler.hs](src/full/Agda/Compiler/JS/Compiler.hs)
- [src/full/Agda/Compiler/JS/Pretty.hs](src/full/Agda/Compiler/JS/Pretty.hs)
- [src/full/Agda/Compiler/JS/Substitution.hs](src/full/Agda/Compiler/JS/Substitution.hs)
- [src/full/Agda/Compiler/JS/Syntax.hs](src/full/Agda/Compiler/JS/Syntax.hs)
- [src/full/Agda/TypeChecking/Monad/Statistics.hs](src/full/Agda/TypeChecking/Monad/Statistics.hs)
- [src/full/Agda/Utils/List1.hs](src/full/Agda/Utils/List1.hs)
- [src/full/Makefile](src/full/Makefile)
- [src/size-solver/Makefile](src/size-solver/Makefile)
- [test/Common/MAlonzo.agda](test/Common/MAlonzo.agda)
- [test/Compiler/Tests.hs](test/Compiler/Tests.hs)
- [test/Compiler/simple/CompilingCoinduction.agda](test/Compiler/simple/CompilingCoinduction.agda)
- [test/Compiler/simple/Floats.agda](test/Compiler/simple/Floats.agda)
- [test/Compiler/simple/Floats.out](test/Compiler/simple/Floats.out)
- [test/Compiler/simple/Issue7531.agda](test/Compiler/simple/Issue7531.agda)
- [test/Compiler/simple/Issue7531.out](test/Compiler/simple/Issue7531.out)
- [test/Compiler/with-stdlib/DivMod.agda](test/Compiler/with-stdlib/DivMod.agda)
- [test/Compiler/with-stdlib/HelloWorld.agda](test/Compiler/with-stdlib/HelloWorld.agda)
- [test/Compiler/with-stdlib/HelloWorldPrim.agda](test/Compiler/with-stdlib/HelloWorldPrim.agda)
- [test/Compiler/with-stdlib/ShowNat.agda](test/Compiler/with-stdlib/ShowNat.agda)
- [test/Compiler/with-stdlib/TrustMe.agda](test/Compiler/with-stdlib/TrustMe.agda)
- [test/Compiler/with-stdlib/Vec.agda](test/Compiler/with-stdlib/Vec.agda)
- [test/Compiler/with-stdlib/dimensions.agda](test/Compiler/with-stdlib/dimensions.agda)
- [test/Fail/Issue3604.agda](test/Fail/Issue3604.agda)
- [test/Fail/Issue3604.err](test/Fail/Issue3604.err)
- [test/Fail/Issue641-all-interfaces.err](test/Fail/Issue641-all-interfaces.err)
- [test/Fail/Issue641-all-interfaces.flags](test/Fail/Issue641-all-interfaces.flags)
- [test/Fail/Issue641.err](test/Fail/Issue641.err)
- [test/Fail/Issue641.flags](test/Fail/Issue641.flags)
- [test/Fail/Optimised-open.err](test/Fail/Optimised-open.err)
- [test/Fail/Tests.hs](test/Fail/Tests.hs)
- [test/Fail/customised/Issue4671.agda](test/Fail/customised/Issue4671.agda)
- [test/Fail/customised/Issue4671.err.case-insensitive](test/Fail/customised/Issue4671.err.case-insensitive)
- [test/Fail/customised/NestedProjectRoots.err](test/Fail/customised/NestedProjectRoots.err)
- [test/Internal/Utils/BiMap.hs](test/Internal/Utils/BiMap.hs)
- [test/LaTeXAndHTML/Tests.hs](test/LaTeXAndHTML/Tests.hs)
- [test/LaTeXAndHTML/succeed/Issue3112.html](test/LaTeXAndHTML/succeed/Issue3112.html)
- [test/LaTeXAndHTML/succeed/MdJustHighlightAgdaAsHtml.html](test/LaTeXAndHTML/succeed/MdJustHighlightAgdaAsHtml.html)
- [test/LaTeXAndHTML/succeed/RsTHighlightCode.rst](test/LaTeXAndHTML/succeed/RsTHighlightCode.rst)
- [test/LaTeXAndHTML/succeed/RsTHighlightCodeAuto.rst](test/LaTeXAndHTML/succeed/RsTHighlightCodeAuto.rst)
- [test/LibSucceed/InstanceArguments/01-arguments.agda](test/LibSucceed/InstanceArguments/01-arguments.agda)
- [test/LibSucceed/InstanceArguments/02-classes-indep.agda](test/LibSucceed/InstanceArguments/02-classes-indep.agda)
- [test/LibSucceed/InstanceArguments/03-classes.agda](test/LibSucceed/InstanceArguments/03-classes.agda)
- [test/LibSucceed/InstanceArguments/04-equality.agda](test/LibSucceed/InstanceArguments/04-equality.agda)
- [test/LibSucceed/InstanceArguments/05-equality-std1.agda](test/LibSucceed/InstanceArguments/05-equality-std1.agda)
- [test/LibSucceed/InstanceArguments/05-equality-std2.agda](test/LibSucceed/InstanceArguments/05-equality-std2.agda)
- [test/LibSucceed/InstanceArguments/06-listEquality.agda](test/LibSucceed/InstanceArguments/06-listEquality.agda)
- [test/LibSucceed/InstanceArguments/07-subclasses.agda](test/LibSucceed/InstanceArguments/07-subclasses.agda)
- [test/LibSucceed/InstanceArguments/08-higherOrder.agda](test/LibSucceed/InstanceArguments/08-higherOrder.agda)
- [test/LibSucceed/InstanceArguments/09-higherOrderClasses.agda](test/LibSucceed/InstanceArguments/09-higherOrderClasses.agda)
- [test/LibSucceed/InstanceArguments/11-monads.agda](test/LibSucceed/InstanceArguments/11-monads.agda)
- [test/LibSucceed/Makefile](test/LibSucceed/Makefile)
- [test/Main.hs](test/Main.hs)
- [test/Succeed/Tests.hs](test/Succeed/Tests.hs)
- [test/Utils.hs](test/Utils.hs)
- [test/api/Issue1168.agda](test/api/Issue1168.agda)
- [test/api/Issue1168.hs](test/api/Issue1168.hs)
- [test/api/Makefile](test/api/Makefile)
- [test/api/PrettyInterface.agda](test/api/PrettyInterface.agda)
- [test/api/PrettyInterface.hs](test/api/PrettyInterface.hs)
- [test/api/PrintImports.hs](test/api/PrintImports.hs)
- [test/api/ScopeFromInterface.agda](test/api/ScopeFromInterface.agda)
- [test/api/ScopeFromInterface.hs](test/api/ScopeFromInterface.hs)
- [test/lib-interaction/ClashingDefinition.agda](test/lib-interaction/ClashingDefinition.agda)
- [test/lib-interaction/ClashingDefinition.in](test/lib-interaction/ClashingDefinition.in)
- [test/lib-interaction/Issue2066.agda](test/lib-interaction/Issue2066.agda)
- [test/lib-interaction/Issue2066.in](test/lib-interaction/Issue2066.in)
- [test/lib-interaction/Issue2066.out](test/lib-interaction/Issue2066.out)
- [test/lib-interaction/Makefile](test/lib-interaction/Makefile)

</details>



Agda's test suite infrastructure validates correctness across type-checking, parsing, interactive editing, code generation (MAlonzo/GHC and JavaScript backends), documentation rendering (LaTeX and HTML), and internal data structures. The primary test driver is built on top of `Test.Tasty` and `Test.Tasty.Silver` [test/Main.hs:9-11](), orchestrated via Haskell test modules in the `test/` directory [test/Main.hs:13-25]() and traditional Makefiles for process-heavy interaction tests [test/lib-interaction/Makefile:1-37]().

---

## 1. Test Harness Architecture and Entry Point

The test runner entry point resides in `test/Main.hs`, which initializes environment detection, computes test filters based on available binaries and build flags (such as `-fdebug`), and dispatches test trees using `Test.Tasty.Silver.Interactive.defaultMain1` [test/Main.hs:29-66]().

```mermaid
graph TD
    A["Main.main"] --> B["getEnvironment"]
    B --> C["fdebugTestFilter / execTestFilter"]
    C --> D["allTests"]
    D --> E["Succeed.Tests.tests"]
    D --> F["Fail.Tests.tests"]
    D --> G["Compiler.Tests.tests"]
    D --> H["LaTeXAndHTML.Tests.tests"]
    E --> I["Test.Tasty.Silver.Interactive.defaultMain1"]
    F --> I
    G --> I
    H --> I

    classDef default stroke:#000,fill:none;
```
*Sources: [test/Main.hs:29-67](), [test/Main.hs:97-134]()*

The utility functions in `test/Utils.hs` supply process execution wrappers like `readAgdaProcessWithCWD` and `runAgdaWithOptions` [test/Utils.hs:113-146](). These wrappers handle environment variable expansion (`AGDA_ARGS`, `AGDA_BIN`), clean output streams via standard filters, and translate process exits into structured `ProgramResult` and `AgdaResult` types [test/Utils.hs:60-64]().

---

## 2. Golden-File Testing with `tasty-silver`

Most test categories (`Succeed`, `Fail`, `LaTeXAndHTML`) rely on golden-file testing using `tasty-silver`. A golden test compares the output of running Agda on a test case against a pre-recorded expected output file (`.warn`, `.err`, `.tex`, `.html`, etc.).

```mermaid
graph TD
    A["Agda Input File test/Fail/*.agda"] --> B["runAgdaWithOptions"]
    B --> C["cleanOutput"]
    C --> D["ProgramResult"]
    E["Golden File *.err"] --> F["readTextFileMaybe"]
    D --> G["textDiff"]
    F --> G
    G --> H{"Match?"}
    H -->|Yes| I["Test Success"]
    H -->|No| J["updateGolden"]

    classDef default stroke:#000,fill:none;
```
*Sources: [test/Fail/Tests.hs:56-85](), [test/Utils.hs:132-179]()*

---

## 3. Major Test Suites

### Succeed Tests (`test/Succeed/`)
*   **Purpose**: Validates files that must successfully type-check and compile without error.
*   **Implementation**: Defined in `test/Succeed/Tests.hs` [test/Succeed/Tests.hs:2-34]().
*   **Mechanism**: Iterates over Agda files using `getAgdaFilesInDir`, runs them with default flags plus `--ignore-interfaces`, `--vim`, and `--double-check`, and matches warnings against optional `.warn` files using `goldenTestIO1` [test/Succeed/Tests.hs:140-147]().

### Fail Tests (`test/Fail/`)
*   **Purpose**: Validates that ill-formed Agda programs are correctly rejected with expected error diagnostics.
*   **Implementation**: Defined in `test/Fail/Tests.hs` [test/Fail/Tests.hs:2-22]().
*   **Mechanism**: Runs Agda on input files expecting an exit failure. The resulting error messages are cleaned and compared against `.err` golden files [test/Fail/Tests.hs:56-84](). Special customized tests handle edge cases like file system case-sensitivity and nested project roots [test/Fail/Tests.hs:41-50]().

### Bugs Tests (`test/Bugs/`)
*   **Purpose**: Regression tests specifically tracking resolved GitHub issues and historical parser/typechecker bugs.
*   **Implementation**: Integrated via `Bugs.Tests` in the main test dispatcher [test/Main.hs:13]().

### Compiler Tests (`test/Compiler/`)
*   **Purpose**: Tests code generation and execution across backends (`MAlonzo`/GHC and JavaScript).
*   **Implementation**: Defined in `test/Compiler/Tests.hs` [test/Compiler/Tests.hs:2-51]().
*   **Mechanism**: Discovers simple and standard-library-dependent compilation tests (`test/Compiler/simple/`), compiles Agda definitions via MAlonzo or the JS backend, runs the generated binaries, and asserts correct standard output [test/Compiler/Tests.hs:164-201](). The JavaScript backend tests check for `node` availability and run generated JS modules through it [test/Compiler/Tests.hs:135-152](). The `JSOptions` data type [src/full/Agda/Compiler/JS/Compiler.hs:120-129]() and `JSModuleStyle` [src/full/Agda/Compiler/JS/Pretty.hs:39]() define options for optimization, minification, and module styles (ES6, CommonJS, AMD).

### LaTeX and HTML Documentation Tests (`test/LaTeXAndHTML/`)
*   **Purpose**: Verifies code highlighting, literate Agda formatting, LaTeX rendering (`pdflatex`, `xelatex`, `lualatex`), and HTML generation [test/LaTeXAndHTML/Tests.hs:34-89]().
*   **Implementation**: Defined in `test/LaTeXAndHTML/Tests.hs` [test/LaTeXAndHTML/Tests.hs:2-30]().
*   **Mechanism**: Partitions tests into `HTML`, `LaTeX`, and `QuickLaTeX` groups (using `--only-scope-checking`), invoking Agda with flags like `--latex`, `--html`, and comparing output files against golden expectations [test/LaTeXAndHTML/Tests.hs:75-162]().

---

## 4. Makefile-Driven Interaction and Library Tests

Interactive protocol tests (`test/interaction/`) and library interaction tests (`test/lib-interaction/`) are driven via Makefiles rather than native Haskell test trees, though they interface with runner scripts.

*   **Interaction Test Suite (`test/interaction/`)**: Executes `.in` script commands or `.hs`/`.sh` drivers against `agda --interaction` [test/api/Makefile:1-35]().
*   **Output Filtering**: The Makefile uses `sed` pipelines to strip absolute paths, temporary directory locations, and version-dependent timestamps to maintain portability across local machines and CI runners [test/api/Makefile:35]().
*   **Interactive Acceptance**: If a test output diverges (`.cmp`), the Makefile prints diffs and prompts the developer to accept or reject new outputs interactively [test/api/Makefile:35]().

```mermaid
graph TD
    A["Makefile Target default: $(Tests)"] --> B["run_test"]
    B --> C["agda --interaction"]
    C --> D["stdout / stderr"]
    D --> E["filter via sed"]
    E --> F["diff -q -b"]
    F -->|Mismatch| G["Interactive Prompt Accept new error? y/n/Q"]
    G -->|y| H["Replace .out Golden File"]
    G -->|n| I["Keep Old Output & Fail"]

    classDef default stroke:#000,fill:none;
```
*Sources: [test/api/Makefile:35](), [test/lib-interaction/Makefile:1-37]*

---

## 5. Internal Unit Tests, Examples, and Benchmark Harness

*   **Internal Unit Tests (`test/Internal/`)**: Exercises internal subsystems (such as substitution, free variable analysis, and graph utilities) directly via HUnit/Tasty test trees inside `Internal.Tests` [test/Main.hs:21]().
*   **Examples Directory (`examples/`)**: The `examples/` directory contains a collection of Agda programs demonstrating various features. Its `Makefile` [examples/Makefile:1-218]() includes targets to type-check these examples, ensuring they remain valid. This includes tests for the MAlonzo backend [examples/Makefile:150-160]() and HTML generation [examples/Makefile:196-209]().
*   **Benchmark Harness (`benchmark/`)**: Evaluates performance regressions across major type-checking and elaboration phases, utilizing the `Agda.Utils.Benchmark` modules to record time and memory profiles. The `benchmark/Makefile` [benchmark/Makefile:1-10]() defines targets for running benchmarks, often leveraging the `agda-tests` executable [mk/paths.mk:64]() and specific test configurations [benchmark/tests.mk:1-10]().

---

## Sources
- `test/Main.hs`: [test/Main.hs:1-134]()
- `test/Utils.hs`: [test/Utils.hs:1-181]()
- `test/Succeed/Tests.hs`: [test/Succeed/Tests.hs:1-204]()
- `test/Fail/Tests.hs`: [test/Fail/Tests.hs:1-220]()
- `test/Compiler/Tests.hs`: [test/Compiler/Tests.hs:1-201]()
- `src/full/Agda/Compiler/JS/Compiler.hs`: [src/full/Agda/Compiler/JS/Compiler.hs:120-129]()
- `src/full/Agda/Compiler/JS/Pretty.hs`: [src/full/Agda/Compiler/JS/Pretty.hs:39]()
- `test/LaTeXAndHTML/Tests.hs`: [test/LaTeXAndHTML/Tests.hs:1-204]()
- `test/api/Makefile`: [test/api/Makefile:1-35]()
- `test/lib-interaction/Makefile`: [test/lib-interaction/Makefile:1-37]()
- `examples/Makefile`: [examples/Makefile:1-218]()
- `benchmark/Makefile`: [benchmark/Makefile:1-10]()
- `benchmark/tests.mk`: [benchmark/tests.mk:1-10]()
- `mk/paths.mk`: [mk/paths.mk:64]()

---

# Page: Utility Libraries and Design Notes

# Utility Libraries and Design Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/emacs-mode/README.md](src/data/emacs-mode/README.md)
- [src/full/Agda/Utils/Either.hs](src/full/Agda/Utils/Either.hs)
- [src/full/Agda/Utils/FileId.hs](src/full/Agda/Utils/FileId.hs)
- [src/full/Agda/Utils/Function.hs](src/full/Agda/Utils/Function.hs)
- [src/full/Agda/Utils/Functor.hs](src/full/Agda/Utils/Functor.hs)
- [src/full/Agda/Utils/IO/TempFile.hs](src/full/Agda/Utils/IO/TempFile.hs)
- [src/full/Agda/Utils/IO/UTF8.hs](src/full/Agda/Utils/IO/UTF8.hs)
- [src/full/Agda/Utils/IndexedList.hs](src/full/Agda/Utils/IndexedList.hs)
- [src/full/Agda/Utils/Lens.hs](src/full/Agda/Utils/Lens.hs)
- [src/full/Agda/Utils/Lens/Examples.hs](src/full/Agda/Utils/Lens/Examples.hs)
- [src/full/Agda/Utils/List.hs](src/full/Agda/Utils/List.hs)
- [src/full/Agda/Utils/Map.hs](src/full/Agda/Utils/Map.hs)
- [src/full/Agda/Utils/Map1.hs](src/full/Agda/Utils/Map1.hs)
- [src/full/Agda/Utils/Maybe.hs](src/full/Agda/Utils/Maybe.hs)
- [src/full/Agda/Utils/MinimalArray/Lifted.hs](src/full/Agda/Utils/MinimalArray/Lifted.hs)
- [src/full/Agda/Utils/MinimalArray/MutableLifted.hs](src/full/Agda/Utils/MinimalArray/MutableLifted.hs)
- [src/full/Agda/Utils/MinimalArray/MutablePrim.hs](src/full/Agda/Utils/MinimalArray/MutablePrim.hs)
- [src/full/Agda/Utils/MinimalArray/Prim.hs](src/full/Agda/Utils/MinimalArray/Prim.hs)
- [src/full/Agda/Utils/Monad.hs](src/full/Agda/Utils/Monad.hs)
- [src/full/Agda/Utils/Null.hs](src/full/Agda/Utils/Null.hs)
- [src/full/Agda/Utils/Serialize.hs](src/full/Agda/Utils/Serialize.hs)
- [src/full/Agda/Utils/Set.hs](src/full/Agda/Utils/Set.hs)
- [src/full/Agda/Utils/Singleton.hs](src/full/Agda/Utils/Singleton.hs)
- [src/full/Agda/Utils/Size.hs](src/full/Agda/Utils/Size.hs)
- [src/full/Agda/Utils/SmallSet.hs](src/full/Agda/Utils/SmallSet.hs)
- [src/full/Agda/Utils/Trie.hs](src/full/Agda/Utils/Trie.hs)
- [src/full/Agda/Utils/TypeLevel.hs](src/full/Agda/Utils/TypeLevel.hs)
- [src/full/Agda/Utils/TypeLits.hs](src/full/Agda/Utils/TypeLits.hs)
- [src/full/Agda/Utils/WithDefault.hs](src/full/Agda/Utils/WithDefault.hs)
- [src/full/Agda/Utils/Word.hs](src/full/Agda/Utils/Word.hs)
- [test/Fail/Issue2001.err](test/Fail/Issue2001.err)
- [test/Fail/Issue2510.err](test/Fail/Issue2510.err)
- [test/Fail/Issue3130ParenthesizedProjectionPattern.err](test/Fail/Issue3130ParenthesizedProjectionPattern.err)
- [test/Fail/Issue3289a.err](test/Fail/Issue3289a.err)
- [test/Fail/Issue6043.err](test/Fail/Issue6043.err)
- [test/Fail/Issue7722.err](test/Fail/Issue7722.err)
- [test/Fail/Issue8112a.err](test/Fail/Issue8112a.err)
- [test/Fail/RepeatedVariableInPattern.err](test/Fail/RepeatedVariableInPattern.err)
- [test/Fail/TooManyArgumentsInLHS.err](test/Fail/TooManyArgumentsInLHS.err)
- [test/Internal/Compiler/MAlonzo/Encode.hs](test/Internal/Compiler/MAlonzo/Encode.hs)
- [test/Internal/Interaction/Highlighting/Range.hs](test/Internal/Interaction/Highlighting/Range.hs)
- [test/Internal/Termination/SparseMatrix.hs](test/Internal/Termination/SparseMatrix.hs)
- [test/Internal/Utils/AssocList.hs](test/Internal/Utils/AssocList.hs)
- [test/Internal/Utils/Favorites.hs](test/Internal/Utils/Favorites.hs)
- [test/Internal/Utils/IntSet.hs](test/Internal/Utils/IntSet.hs)
- [test/Internal/Utils/List.hs](test/Internal/Utils/List.hs)
- [test/Internal/Utils/ListT.hs](test/Internal/Utils/ListT.hs)
- [test/Internal/Utils/Monad.hs](test/Internal/Utils/Monad.hs)
- [test/Internal/Utils/PartialOrd.hs](test/Internal/Utils/PartialOrd.hs)
- [test/Internal/Utils/Permutation.hs](test/Internal/Utils/Permutation.hs)
- [test/Internal/Utils/SmallSet.hs](test/Internal/Utils/SmallSet.hs)
- [test/Internal/Utils/Trie.hs](test/Internal/Utils/Trie.hs)
- [test/Succeed/Issue3933.agda](test/Succeed/Issue3933.agda)
- [test/Succeed/Whitespace.agda](test/Succeed/Whitespace.agda)

</details>



### Purpose and Scope
This section documents the foundational support infrastructure of the Agda codebase located under `src/full/Agda/Utils/` and the architectural documentation stored in `notes/`. The `Agda.Utils` modules provide efficient, specialized data structures (such as strict tries, small sets, and custom lenses), monadic helper combinators, safe list manipulations, robust UTF-8 text IO, and type-level programming utilities. Additionally, the developer design notes provide high-level conceptual blueprints for critical compiler subsystems, including the type-checking pipeline, metavariable constraint solving, and record eta-expansion.

---

## 1. The `Agda.Utils` Infrastructure

The Agda codebase relies heavily on a custom utility layer that extends standard Haskell libraries with strictness guarantees, specialized data structures, and monadic patterns tailored for a dependently typed compiler.

### 1.1 List Utilities (`Agda.Utils.List` & `Agda.Utils.List1`)
`Agda.Utils.List` provides safe variants of standard list functions, spine-strict combinators (`replicate'`, `(++!)`) [src/full/Agda/Utils/List.hs:45-55](), non-empty list integration via `Agda.Utils.List1`, and advanced indexing operations [src/full/Agda/Utils/List.hs:211-238](). Safe lookups like `(!!!)` return `Maybe a` [src/full/Agda/Utils/List.hs:213-221](), while partial lookups use `(!!)` backed by call stacks and `__IMPOSSIBLE__` [src/full/Agda/Utils/List.hs:227-231]().

```mermaid
graph TD
    A["Agda.Utils.List"] --> B["SafeHeadTail[\"headWithDefault\", \"tailMaybe\", \"lastMaybe\"]"]
    A --> C["StrictCombinators[\"replicate'\", \"(++!)\"]"]
    A --> D["Indexing[\"(!!!)\", \"(!!)\", \"indexWithDefault\"]"]
    A --> E["NonEmptyIntegration[\"Agda.Utils.List1\"]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/List.hs:45-121](), [src/full/Agda/Utils/List.hs:211-231](), [test/Internal/Utils/List.hs:24-52]()*

### 1.2 Maybe and Alternative Operations (`Agda.Utils.Maybe`)
`Agda.Utils.Maybe` extends `Data.Maybe` with monadic conditional combinators, strict operations, and utility functions designed for clean pattern matching [src/full/Agda/Utils/Maybe.hs:3-12](). Key definitions include `boolToMaybe` [src/full/Agda/Utils/Maybe.hs:24-25](), `predicateToMaybe` [src/full/Agda/Utils/Maybe.hs:29-30](), `unionMaybeWith` [src/full/Agda/Utils/Maybe.hs:41-45](), and monadic control flow helpers like `caseMaybeM` and `ifJustM` [src/full/Agda/Utils/Maybe.hs:100-110]().

```mermaid
graph TD
    F["Agda.Utils.Maybe"] --> G["PredicateCombinators[\"boolToMaybe\", \"predicateToMaybe\"]"]
    F --> H["CollectionOps[\"unionMaybeWith\", \"unionsMaybeWith\"]"]
    F --> I["MonadicControl[\"caseMaybeM\", \"ifJustM\", \"fromMaybeM\"]"]
    F --> J["TransformerHelpers[\"fromMaybeT\", \"allJustM\"]"]

    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/Maybe.hs:21-66](), [src/full/Agda/Utils/Maybe.hs:74-159]()*

### 1.3 Strict Tries (`Agda.Utils.Trie`)
`Agda.Utils.Trie` implements strict finite maps from key lists `[k]` to values `v` using strict `Maybe` wrappers (`Agda.Utils.Maybe.Strict`) and `Data.Map.Strict` [src/full/Agda/Utils/Trie.hs:3-45](). A `Trie k v` consists of an optional value at the current node and a strict map of subtries [src/full/Agda/Utils/Trie.hs:45](). It supports prefix lookups, insertions, unions, and subtrie transformations [src/full/Agda/Utils/Trie.hs:10-24]().

```mermaid
graph TD
    K["Agda.Utils.Trie"] --> L["TrieDataType[\"Trie !(Strict.Maybe v) !(Map k (Trie k v))\"]"]
    K --> M["Construction[\"empty\", \"singleton\", \"everyPrefix\", \"prefixBy\"]"]
    K --> N["Modification[\"insert\", \"insertWith\", \"union\", \"unionWith\", \"delete\", \"adjust\"]"]
    K --> O["QueryAndTraversal[\"lookup\", \"member\", \"lookupPath\", \"toList\", \"mapSubTries\"]"]

    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
    style M fill:#fff,stroke:#000,stroke-width:1px
    style N fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/Trie.hs:42-55](), [src/full/Agda/Utils/Trie.hs:60-112](), [src/full/Agda/Utils/Trie.hs:175-190]()*

### 1.4 Lenses and State Accessors (`Agda.Utils.Lens`)
`Agda.Utils.Lens` provides a cut-down Van Laarhoven style lens implementation inspired by Edward Kmett's `lens` library [src/full/Agda/Utils/Lens.hs:4-30](). It defines type aliases for lenses, getters, and setters (`Lens`, `Lens'`, `Getting`, `ASetter`) [src/full/Agda/Utils/Lens.hs:30-38]() alongside state manipulation operators like `view`, `use`, `(.=)`, `(%=)`, and monadic state updates `(%%=)` [src/full/Agda/Utils/Lens.hs:99-168]().

```mermaid
graph TD
    P["Agda.Utils.Lens"] --> Q["Types[\"Lens s t a b\", \"Lens' s a\", \"Getting\", \"ASetter\"]"]
    P --> R["Operators[\"(^.)\", \"over\", \"set\", \"(.~)\", \"(%~)\"]"]
    P --> S["MonadStateIntegration[\"use\", \"(.=)\", \"(%=)\", \"(%%=)\"]"]
    P --> T["Combinators[\"key\", \"contains\", \"lensProduct\", \"Field1 _1\"]"]

    style P fill:#fff,stroke:#000,stroke-width:1px
    style Q fill:#fff,stroke:#000,stroke-width:1px
    style R fill:#fff,stroke:#000,stroke-width:1px
    style S fill:#fff,stroke:#000,stroke-width:1px
    style T fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/Lens.hs:28-40](), [src/full/Agda/Utils/Lens.hs:42-95](), [src/full/Agda/Utils/Lens.hs:99-198]()*

### 1.5 UTF-8 IO and Text Processing (`Agda.Utils.IO.UTF8`)
`Agda.Utils.IO.UTF8` handles text file reading and writing using strict UTF-8 encoding, automatically stripping byte order marks (BOM) and normalizing various Unicode line and paragraph separators (`\r`, `\f`, `\u0085`, `\u2028`, `\u2029`) into standard newlines (`\n`) [src/full/Agda/Utils/IO/UTF8.hs:25-47](). It defines `ReadException` (`DecodingError`) raised upon decode failures [src/full/Agda/Utils/IO/UTF8.hs:49-62]().

```mermaid
graph TD
    U["Agda.Utils.IO.UTF8"] --> V["TextNormalization[\"convertLineEndings\", \"stripUtf8Bom\"]"]
    U --> W["ExceptionHandling[\"ReadException\", \"DecodingError\"]"]
    U --> X["IOOperations[\"readTextFile\", \"readFile\", \"writeFile\", \"writeTextToFile\"]"]

    style U fill:#fff,stroke:#000,stroke-width:1px
    style V fill:#fff,stroke:#000,stroke-width:1px
    style W fill:#fff,stroke:#000,stroke-width:1px
    style X fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/IO/UTF8.hs:25-47](), [src/full/Agda/Utils/IO/UTF8.hs:49-102]()*

### 1.6 Monadic Utilities (`Agda.Utils.Monad`)
`Agda.Utils.Monad` re-exports common `Control.Monad` and `Control.Applicative` functions and provides additional monadic combinators. It includes conditional execution functions like `when`, `unless`, `guard`, and their monadic counterparts `whenM`, `unlessM`, `guardM` [src/full/Agda/Utils/Monad.hs:87-107](). It also offers lazy monadic conjunctions (`and2M`, `andM`, `allM`) and disjunctions (`or2M`, `orM`, `anyM`) [src/full/Agda/Utils/Monad.hs:116-140](), as well as monadic list operations like `findM` [src/full/Agda/Utils/Monad.hs:143-144]() and `mapM'` for collecting results in a `Monoid` [src/full/Agda/Utils/Monad.hs:173-174]().

```mermaid
graph TD
    M["Agda.Utils.Monad"] --> MC["MonadicConditionals[\"whenM\", \"unlessM\", \"guardM\", \"ifM\"]"]
    M --> ML["MonadicLogic[\"andM\", \"orM\", \"allM\", \"anyM\"]"]
    M --> MF["MonadicFoldables[\"findM\", \"mapM'\", \"forM'\"]"]
    M --> MT["MonadTransformers[\"tryError\", \"withError\"]"]

    style M fill:#fff,stroke:#000,stroke-width:1px
    style MC fill:#fff,stroke:#000,stroke-width:1px
    style ML fill:#fff,stroke:#000,stroke-width:1px
    style MF fill:#fff,stroke:#000,stroke-width:1px
    style MT fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/Monad.hs:87-107](), [src/full/Agda/Utils/Monad.hs:116-140](), [src/full/Agda/Utils/Monad.hs:143-144](), [src/full/Agda/Utils/Monad.hs:173-174]()*

### 1.7 Permutations (`Agda.Utils.Permutation`)
`Agda.Utils.Permutation` defines the `Permutation` data type, representing partial permutations with a range and a list of picks [src/full/Agda/Utils/Permutation.hs:40](). It provides functions to apply a permutation (`permute`) [src/full/Agda/Utils/Permutation.hs:79-103](), invert it (`invertP`) [src/full/Agda/Utils/Permutation.hs:178-186](), compose permutations (`composeP`) [src/full/Agda/Utils/Permutation.hs:161-174](), and lift them (`liftP`) [src/full/Agda/Utils/Permutation.hs:155-158](). These are crucial for managing de Bruijn indices and variable reordering in the type checker.

```mermaid
graph TD
    P["Agda.Utils.Permutation"] --> PD["PermutationDataType[\"Perm { permRange :: !Int, permPicks :: ![Int] }\"]"]
    P --> PA["PermutationApplication[\"permute\"]"]
    P --> PI["PermutationInversion[\"invertP\", \"InversePermute\"]"]
    P --> PC["PermutationComposition[\"composeP\"]"]
    P --> PL["PermutationLifting[\"liftP\"]"]

    style P fill:#fff,stroke:#000,stroke-width:1px
    style PD fill:#fff,stroke:#000,stroke-width:1px
    style PA fill:#fff,stroke:#000,stroke-width:1px
    style PI fill:#fff,stroke:#000,stroke-width:1px
    style PC fill:#fff,stroke:#000,stroke-width:1px
    style PL fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/full/Agda/Utils/Permutation.hs:40](), [src/full/Agda/Utils/Permutation.hs:79-103](), [src/full/Agda/Utils/Permutation.hs:178-186](), [src/full/Agda/Utils/Permutation.hs:161-174](), [src/full/Agda/Utils/Permutation.hs:155-158](), [test/Internal/Utils/Permutation.hs]()*

### 1.8 ListT (`Agda.Utils.ListT`)
`Agda.Utils.ListT` provides a correct implementation of the `ListT` monad transformer, enabling lazy monadic computations that can yield multiple results [src/full/Agda/Utils/ListT.hs:10-11](). It defines the `ListT` newtype and its `runListT` function [src/full/Agda/Utils/ListT.hs:22](), along with basic list operations like `nilListT`, `consListT`, `sgListT` [src/full/Agda/Utils/ListT.hs:36-45](), and monadic versions such as `mapMListT` [src/full/Agda/Utils/ListT.hs:98-102](). It also provides instances for `Monad`, `Alternative`, `MonadTrans`, `MonadIO`, `MonadReader`, and `MonadState` [src/full/Agda/Utils/ListT.hs:116-159]().

*Sources: [src/full/Agda/Utils/ListT.hs:10-11](), [src/full/Agda/Utils/ListT.hs:22](), [src/full/Agda/Utils/ListT.hs:36-45](), [src/full/Agda/Utils/ListT.hs:98-102](), [src/full/Agda/Utils/ListT.hs:116-159](), [test/Internal/Utils/ListT.hs]()*

### 1.9 Functor Utilities (`Agda.Utils.Functor`)
`Agda.Utils.Functor` provides general utilities for functors, including the composition operator `(<.>)` for applying a pure function after a functorial one [src/full/Agda/Utils/Functor.hs:28-30](), and a `for` function for mapping over functors [src/full/Agda/Utils/Functor.hs:33-35](). It also defines the `Decoration` type class, which characterizes functors that are traversable into any other functor, providing `traverseF` and `distributeF` methods [src/full/Agda/Utils/Functor.hs:45-55]().

*Sources: [src/full/Agda/Utils/Functor.hs:28-30](), [src/full/Agda/Utils/Functor.hs:33-35](), [src/full/Agda/Utils/Functor.hs:45-55]()*

### 1.10 Either Utilities (`Agda.Utils.Either`)
`Agda.Utils.Either` provides a collection of utility functions for working with the `Either` type. This includes `whileLeft` for looping until a `Right` value is encountered [src/full/Agda/Utils/Either.hs:36-41](), `caseEitherM` as a monadic version of `either` [src/full/Agda/Utils/Either.hs:45-46](), and `mapLeft`/`mapRight` for mapping over the respective sides of an `Either` [src/full/Agda/Utils/Either.hs:50-56](). It also offers safe projections (`maybeLeft`, `maybeRight`) [src/full/Agda/Utils/Either.hs:84-94](), functions to check if all elements in a list are `Left` or `Right` (`allLeft`, `allRight`) [src/full/Agda/Utils/Either.hs:97-112](), and `groupByEither` to group a list into alternating chunks of `Left` and `Right` values [src/full/Agda/Utils/Either.hs:115-122]().

*Sources: [src/full/Agda/Utils/Either.hs:36-41](), [src/full/Agda/Utils/Either.hs:45-46](), [src/full/Agda/Utils/Either.hs:50-56](), [src/full/Agda/Utils/Either.hs:84-94](), [src/full/Agda/Utils/Either.hs:97-112](), [src/full/Agda/Utils/Either.hs:115-122]()*

### 1.11 Map Utilities (`Agda.Utils.Map`)
`Agda.Utils.Map` provides specialized and optimized operations for `Data.Map.Strict`. Key functions include `insertWithGood` for efficient insertion with a custom merge function [src/full/Agda/Utils/Map.hs:20-31](), `forGood_` and `forWithKey_` for monadic traversals that are amenable to lambda-lifting [src/full/Agda/Utils/Map.hs:34-45](), and `adjustM`/`adjustM'` for monadic updates of existing map entries [src/full/Agda/Utils/Map.hs:48-57](). It also offers `mapKeysMaybe` for filtering and rewriting keys [src/full/Agda/Utils/Map.hs:69-70]() and `partitionKeys`/`partitionMap` for efficient partitioning based on keys or another map [src/full/Agda/Utils/Map.hs:78-85]().

*Sources: [src/full/Agda/Utils/Map.hs:20-31](), [src/full/Agda/Utils/Map.hs:34-45](), [src/full/Agda/Utils/Map.hs:48-57](), [src/full/Agda/Utils/Map.hs:69-70](), [src/full/Agda/Utils/Map.hs:78-85]()*

### 1.12 Function Utilities (`Agda.Utils.Function`)
`Agda.Utils.Function` provides various combinators for functions, including strict application `($$!)` [src/full/Agda/Utils/Function.hs:19-21](). It offers iteration functions like `iterWhile` for repeating a state transition based on a condition [src/full/Agda/Utils/Function.hs:32-36](), `repeatWhile` and its monadic counterpart `repeatWhileM` for repeating an action until a condition is met [src/full/Agda/Utils/Function.hs:41-52](). The module also includes `trampolineWhile` and `trampolineWhileM` for more general iteration patterns [src/full/Agda/Utils/Function.hs:64-74](), and `iterateUntil` for fixed-point iteration [src/full/Agda/Utils/Function.hs:100-104](). Conditional application functions like `applyWhen`, `applyUnless`, `applyWhenIts`, and `applyUnlessIts` are also provided, along with their monadic and `Maybe` versions [src/full/Agda/Utils/Function.hs:129-170]().

*Sources: [src/full/Agda/Utils/Function.hs:19-21](), [src/full/Agda/Utils/Function.hs:32-36](), [src/full/Agda/Utils/Function.hs:41-52](), [src/full/Agda/Utils/Function.hs:64-74](), [src/full/Agda/Utils/Function.hs:100-104](), [src/full/Agda/Utils/Function.hs:129-170]()*

### 1.13 Nullable Types (`Agda.Utils.Null`)
`Agda.Utils.Null` defines the `Null` type class, which provides `empty` and `null` methods for various data structures [src/full/Agda/Utils/Null.hs:59-63](). This allows for a generic way to check if a collection or type is "empty" or represents a null value. Instances are provided for common Haskell types like lists (`[a]`) [src/full/Agda/Utils/Null.hs:105-109](), `Maybe` [src/full/Agda/Utils/Null.hs:178-182](), `Map` [src/full/Agda/Utils/Null.hs:141-145](), `Set` [src/full/Agda/Utils/Null.hs:165-169](), `Text` [src/full/Agda/Utils/Null.hs:99-103](), and even `Bool` (where `False` is considered `empty`) [src/full/Agda/Utils/Null.hs:193-197](). The default implementation of `null` attempts pointer equality before falling back to `Eq` [src/full/Agda/Utils/Null.hs:65-67]().

*Sources: [src/full/Agda/Utils/Null.hs:59-63](), [src/full/Agda/Utils/Null.hs:65-67](), [src/full/Agda/Utils/Null.hs:105-109](), [src/full/Agda/Utils/Null.hs:141-145](), [src/full/Agda/Utils/Null.hs:165-169](), [src/full/Agda/Utils/Null.hs:178-182](), [src/full/Agda/Utils/Null.hs:193-197]()*

### 1.14 Other Utility Modules
*   `Agda.Utils.Graph`: Graph algorithms including topological sorting (`Agda/Utils/Graph/TopSort.hs`) for dependency resolution.
*   `Agda.Utils.Benchmark`: Timing and profiling utilities for performance tracking across the type-checking pipeline.
*   `Agda.Utils.TypeLevel`: Type-level programming helpers used in trait and constraint representations.
*   `Agda.Utils.SmallSet`: Efficient set implementation for small, finite sets.
*   `Agda.Utils.WithDefault`: Utilities for handling values with default cases.
*   `Agda.Utils.Update`: Generic update functions.
*   `Agda.Utils.IndexedList`: List with indexed access.
*   `Agda.Utils.Float`: Floating point number utilities.
*   `Agda.Utils.Serialize`: Serialization utilities.
*   `Agda.Utils.TypeLits`: Type-level literal utilities.
*   `Agda.Utils.IO.TempFile`: Temporary file handling.
*   `Agda.Utils.Word`: Word-sized integer utilities.

---

## 2. Developer Design Notes (`notes/`)

The `notes/` directory in the Agda repository contains textual design documentation written by core contributors detailing architectural decisions, refactoring proposals, and complex subsystem invariants.

### 2.1 Compiler Pipeline Architecture Notes
Notes covering the pipeline outline the multi-stage transformation from concrete syntax (`Agda.Syntax.Concrete`) through abstract syntax (`Agda.Syntax.Abstract`) to internal terms (`Agda.Syntax.Internal`), and finally down to the treeless intermediate representation (`Agda.Compiler.Treeless`). Design decisions emphasize maintaining precise source ranges for error reporting and interactive highlighting while aggressively erasing type annotations and proofs during compilation to target languages like Haskell and JavaScript.

### 2.2 Metavariables and Constraint Solving Notes
Design notes on metavariables document the life cycle of unassigned goals (`MetaVar`), the constraint generation and simplification engine, and the interaction between unification and instance argument resolution. They describe how blocking conditions (`Blocked` and `Blocker`) suspend constraint checking until dependent metavariables become instantiated.

### 2.3 Record Types and Eta-Expansion Notes
Documentation dedicated to record types explains how Agda handles structures, constructor projections, singleton record elimination, and automatic eta-expansion. These notes record the invariants required to ensure that record equality checks correctly equate values to their projected tuple representations without entering infinite loops during normalization.

### 2.4 Typechecking Decisions and Core Invariants
Design notes covering general typechecking decisions record choices regarding universe levels, inductive-recursive definitions, without-K mode restrictions, and cubical primitives (`primTransp`, `primHComp`). They serve as the definitive reference for core type theory invariants maintained across the `Agda.TypeChecking` monad (`TCM`).

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/user-manual/language/built-ins.lagda.rst](doc/user-manual/language/built-ins.lagda.rst)
- [examples/Introduction/Built-in.agda](examples/Introduction/Built-in.agda)
- [src/agda-mode/Main.hs](src/agda-mode/Main.hs)
- [src/data/emacs-mode/agda-input.el](src/data/emacs-mode/agda-input.el)
- [src/data/emacs-mode/agda2-abbrevs.el](src/data/emacs-mode/agda2-abbrevs.el)
- [src/data/emacs-mode/agda2-highlight.el](src/data/emacs-mode/agda2-highlight.el)
- [src/data/emacs-mode/agda2-queue.el](src/data/emacs-mode/agda2-queue.el)
- [src/data/emacs-mode/agda2.el](src/data/emacs-mode/agda2.el)
- [src/data/emacs-mode/annotation.el](src/data/emacs-mode/annotation.el)
- [src/data/emacs-mode/eri.el](src/data/emacs-mode/eri.el)
- [src/data/lib/prim/Agda/Builtin/Float.agda](src/data/lib/prim/Agda/Builtin/Float.agda)
- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Highlighting/Precise.hs](src/full/Agda/Interaction/Highlighting/Precise.hs)
- [src/full/Agda/Interaction/Highlighting/Range.hs](src/full/Agda/Interaction/Highlighting/Range.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Common.hs](src/full/Agda/Syntax/Common.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Base.hs](src/full/Agda/TypeChecking/Serialise/Base.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Common.hs](src/full/Agda/TypeChecking/Serialise/Instances/Common.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Compilers.hs](src/full/Agda/TypeChecking/Serialise/Instances/Compilers.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs](src/full/Agda/TypeChecking/Serialise/Instances/Highlighting.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [src/full/Agda/Utils/Environment.hs](src/full/Agda/Utils/Environment.hs)
- [src/full/Agda/Utils/Float.hs](src/full/Agda/Utils/Float.hs)
- [src/full/Agda/Utils/Graph/TopSort.hs](src/full/Agda/Utils/Graph/TopSort.hs)
- [src/full/Agda/Utils/ListT.hs](src/full/Agda/Utils/ListT.hs)
- [src/full/Agda/Utils/Update.hs](src/full/Agda/Utils/Update.hs)
- [test/Compiler/simple/Issue2218.agda](test/Compiler/simple/Issue2218.agda)
- [test/Compiler/simple/Issue2218.out](test/Compiler/simple/Issue2218.out)
- [test/Fail/Issue2169.agda](test/Fail/Issue2169.agda)
- [test/Succeed/Builtin.agda](test/Succeed/Builtin.agda)
- [test/Succeed/Issue2169.agda](test/Succeed/Issue2169.agda)
- [test/Succeed/Issue2194.agda](test/Succeed/Issue2194.agda)
- [test/Succeed/Issue2208.agda](test/Succeed/Issue2208.agda)
- [test/Succeed/Issue3779.agda](test/Succeed/Issue3779.agda)
- [test/Succeed/Issue4253.agda](test/Succeed/Issue4253.agda)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for onboarding engineers navigating the Agda repository (`https://github.com/agda/agda`). Each entry provides technical context, implementation details, and direct code pointers to relevant classes, functions, and files.

---

## Core Data Structures and Monads

### TCM (Type Checking Monad)
The central monadic infrastructure used throughout the Agda type checker. `TCM` wraps state manipulation, environment reading, error throwing, and IO operations.

*   `TCState`: Holds the global state of the type checker, including the signature, meta-variable instantiations, benchmark statistics, and scope information [src/full/Agda/TypeChecking/Monad/Base.hs:174-181]().
*   `TCEnv`: Contains read-only context information such as the current typing context, source range, module nesting, and reduction flags [src/full/Agda/TypeChecking/Monad/Base.hs:600-650]().
*   `PersistentTCState`: State that persists across multiple modules while building an Agda project [src/full/Agda/TypeChecking/Monad/Base.hs:175-175]().

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:174-181]()

### Internal Syntax
Agda's internal representation of terms, types, and elimination forms used during type checking, reduction, and evaluation.

*   `Term`: The data type for internal expressions, containing constructors like `Var`, `Lam`, `Def`, `Con`, `MetaV`, and `Pi` [src/full/Agda/Syntax/Internal.hs:1-100]().
*   `Type`: Represented as `El Sort Term`, where `El` pairs a universe `Sort` with its underlying `Term` [src/full/Agda/Syntax/Internal.hs:100-110]().
*   `Elims`: A list of elimination forms (`Apply`, `Proj`, or `IApply`) applied to a term head [src/full/Agda/Syntax/Internal.hs:200-220]().

Sources: [src/full/Agda/Syntax/Internal.hs:1-220]()

### Abstract Syntax
The intermediate representation of code produced after scope resolution and operator precedence parsing, but before type checking and translation to internal syntax.

*   `A.Expr`: Abstract syntax expressions [src/full/Agda/Syntax/Abstract.hs:1-50]().
*   `QName`: Qualified names combining a module name (`MName`) and a base name (`Name`) to uniquely identify definitions globally [src/full/Agda/Syntax/Abstract/Name.hs:1-30]().

Sources: [src/full/Agda/Syntax/Abstract.hs:1-50](), [src/full/Agda/Syntax/Abstract/Name.hs:1-30]()

---

## Technical Concepts

### Reduction and Normalization
The computational engine that evaluates terms to Weak Head Normal Form (WHNF) or normal form by unfolding definitions, performing beta-reductions, and applying rewrite rules.

*   `Reduce`: Type class providing `reduce` and `reduceB` to compute terms to WHNF [src/full/Agda/TypeChecking/Reduce.hs:99-106]().
*   `instantiate`: Replaces uninstantiated meta-variables with their assigned terms [src/full/Agda/TypeChecking/Reduce.hs:81-83]().
*   `compareTerm`: Performs type-directed conversion checking between two terms [src/full/Agda/TypeChecking/Conversion.hs:144-148]().

Sources: [src/full/Agda/TypeChecking/Reduce.hs:81-110](), [src/full/Agda/TypeChecking/Conversion.hs:144-148]()

### Metavariables and Constraints
Placeholders (`?` or internal holes) generated during type checking when expressions or types are unknown, resolved via unification and constraint solving.

*   `MetaId`: A unique numeric identifier for a metavariable [src/full/Agda/Syntax/Internal.hs:1-20]().
*   `assignTerm`: Assigns a concrete term to a metavariable after checking occurs-checks and pruning [src/full/Agda/TypeChecking/MetaVars.hs:153-184]().
*   `Blocker`: Tracks what a stuck computation or metavariable is blocked on [src/full/Agda/TypeChecking/Reduce.hs:109-113]().

Sources: [src/full/Agda/Syntax/Internal.hs:1-20](), [src/full/Agda/TypeChecking/MetaVars.hs:153-184](), [src/full/Agda/TypeChecking/Reduce.hs:109-113]()

### Interface Files (`.agdai`)
Binary serialized files storing type-checked module signatures, definitions, and fixity declarations to support incremental compilation.

*   `encode`: Serializes type-checked structures into a hash-consed array representation [src/full/Agda/TypeChecking/Serialise.hs:111-147]().
*   `decode`: Deserializes hash-consed interface structures back into the type checker state [src/full/Agda/TypeChecking/Serialise.hs:172-197]().

Sources: [src/full/Agda/TypeChecking/Serialise.hs:111-197]()

---

## Translation Pipeline Diagram

This diagram bridges Natural Language Space concepts to Code Entity Space implementations across Agda's translation stages.

Title: "Translation Flow: Concrete to Internal"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["Parsing"]
        P2["ScopeChecking"]
        P3["TypeChecking"]
        P4["Reduction"]
    end

    subgraph "CodeEntitySpace"
        E1["Agda.Syntax.Parser.Parser"]
        E2["ToAbstract"]
        E3["checkExpr (Agda.TypeChecking.Rules.Term)"]
        E4["reduce (Agda.TypeChecking.Reduce)"]
        
        C1["C.Expr"]
        A1["A.Expr"]
        I1["I.Term"]
    end

    C1 -- "toAbstract" --> A1
    A1 -- "checkExpr" --> I1
    
    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3
    P4 -.-> E4

    E1 -- "produces" --> C1
    E2 -- "implements" --> A1
    E3 -- "produces" --> I1
```
Sources: [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:15-22](), [src/full/Agda/TypeChecking/Rules/Term.hs:99-110](), [src/full/Agda/TypeChecking/Reduce.hs:99-106]()

---

## Type Checking Logic Diagram

This diagram illustrates how the `TCM` coordinates subsystems during function definition and clause verification.

Title: "Function Definition Checking Flow"
```mermaid
graph TD
    subgraph "TCM"
        TC["checkFunDef (Agda.TypeChecking.Rules.Def)"]
        SIG["addConstant (Agda.TypeChecking.Monad.Signature)"]
    end

    subgraph "Subsystems"
        LHS["checkLeftHandSide (Agda.TypeChecking.Rules.LHS)"]
        META["assignTerm (Agda.TypeChecking.MetaVars)"]
        REDUCE["reduce (Agda.TypeChecking.Reduce)"]
    end

    subgraph "DataStructures"
        DEF["Definition (Agda.Syntax.Internal)"]
        CLAUSE["Clause (Agda.Syntax.Abstract)"]
    end

    TC -- "1. Fetch Type" --> DEF
    TC -- "2. Check LHS" --> LHS
    LHS -- "Solves Metas" --> META
    TC -- "3. Check RHS" --> CLAUSE
    CLAUSE -- "Uses" --> REDUCE
    TC -- "4. Update Signature" --> SIG
```
Sources: [src/full/Agda/TypeChecking/Rules/Def.hs:89-135](), [src/full/Agda/TypeChecking/Rules/LHS.hs:4-13](), [src/full/Agda/TypeChecking/Monad/Signature.hs:157-185](), [src/full/Agda/TypeChecking/MetaVars.hs:153-184](), [src/full/Agda/TypeChecking/Reduce.hs:99-106]()

---

## Jargon and Abbreviations

| Term | Meaning | Code Pointer |
| :--- | :--- | :--- |
| **LHS** | Left-Hand Side (of a clause or pattern) | `Agda.TypeChecking.Rules.LHS` [src/full/Agda/TypeChecking/Rules/LHS.hs:4-13]() |
| **RHS** | Right-Hand Side (the body of a function) | `Agda.Syntax.Abstract` [src/full/Agda/Syntax/Abstract.hs:1-50]() |
| **Tel / Telescope** | A sequence of typed variable declarations forming a context | `Agda.TypeChecking.Telescope` [src/full/Agda/TypeChecking/Telescope.hs:1-30]() |
| **Substitution** | Mapping from de Bruijn indices to terms | `Agda.TypeChecking.Substitute` [src/full/Agda/TypeChecking/Substitute.hs:12-17]() |
| **Pragma** | Inline compiler directive (e.g., `{-# OPTIONS --safe #-}`) | `Agda.Interaction.Options` [src/full/Agda/Interaction/Options.hs:1-11]() |
| **Builtin** | Primitives linked to Agda's core logic (e.g., `Nat`, `List`) | `Agda.TypeChecking.Monad.Builtin` [src/full/Agda/TypeChecking/Monad/Builtin.hs:1-20]() |
| **MAlonzo** | The GHC/Haskell backend compiler for Agda | `Agda.Compiler.MAlonzo.Compiler` [src/full/Agda/Compiler/MAlonzo/Compiler.hs:1-50]() |
| **Treeless** | Intermediate representation for backend code generation | `Agda.Syntax.Treeless` [src/full/Agda/Syntax/Treeless.hs:1-50]() |
| **TCErr** | Type Checking Error data type | `Agda.TypeChecking.Errors` [src/full/Agda/TypeChecking/Errors.hs:105-110]() |
| **Reify** | Translating internal syntax back to abstract syntax for display | `Agda.Syntax.Translation.InternalToAbstract` [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-176]() |
| **Comparison** | Mode specifying equality or subtyping (`CmpEq` or `CmpLeq`) | `Agda.TypeChecking.Conversion` [src/full/Agda/TypeChecking/Conversion.hs:144-148]() |

Sources: [src/full/Agda/TypeChecking/Rules/LHS.hs:4-13](), [src/full/Agda/TypeChecking/Substitute.hs:12-17](), [src/full/Agda/TypeChecking/Errors.hs:105-110](), [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-176](), [src/full/Agda/TypeChecking/Conversion.hs:144-148]()
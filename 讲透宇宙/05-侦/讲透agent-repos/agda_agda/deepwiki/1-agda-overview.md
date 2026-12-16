<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 1 Agda Overview · fetched 2026-11-19 -->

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


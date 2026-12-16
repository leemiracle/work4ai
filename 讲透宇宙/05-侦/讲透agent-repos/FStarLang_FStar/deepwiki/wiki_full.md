# Page: F* Overview

# F* Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.merlin](.merlin)
- [.nix/z3_5_3_0.nix](.nix/z3_5_3_0.nix)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/get_fstar_z3.sh](.scripts/get_fstar_z3.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/package_z3.sh](.scripts/package_z3.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [CHANGES.md](CHANGES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [fstar.opam](fstar.opam)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
- [src/basic/FStarC.Find.Z3.fst](src/basic/FStarC.Find.Z3.fst)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [ulib/fstar.include](ulib/fstar.include)
- [version.txt](version.txt)

</details>



This page serves as the high-level parent overview of F*, a proof-oriented programming language that combines functional programming with formal verification [README.md:1-2]. F* allows developers to write programs alongside formal mathematical specifications, verifying correctness using automated theorem proving via the Z3 SMT solver [INSTALL.md:64-70] and discharging proof obligations through dependent and refinement types.

For detailed information on specific subsystems, consult the child pages:
- For repository structure, directories (`src/`, `ulib/`, `pulse/`, `tests/`), and bootstrapping stages, see [Repository Layout and Subsystems](#1.1).
- For release tracking, changelogs, contribution guidelines, and project conventions, see [Release Notes and Project Conventions](#1.2).

Sources: [README.md:1-10](), [INSTALL.md:64-70]()

---

## 1.1 Core Architecture and Compiler Pipeline

The F* compiler (`FStarC`) is organized around a multi-phase pipeline that transforms source text (`.fst`, `.fsti`) into checked intermediate representations, SMT queries for `z3-5.3.0`, and extracted target code via Custard [INSTALL.md:66] [CHANGES.md:32-36]. 

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language & User Interface"]
        CLI["FStarC.Main"]
        IDE["FStarC.Interactive.Ide"]
    end

    subgraph CodeSpace["Code Entity Space"]
        LEXER["FStarC_Parser_LexFStar"]
        PARSER["FStarC.Parser.Parse"]
        DEP["FStarC.Parser.Dep"]
        DS["FStarC.Syntax.DsEnv"]
        TC["FStarC.TypeChecker.Tc"]
        NORM["FStarC.TypeChecker.Normalize"]
        SMT["FStarC.SMTEncoding.Solver"]
        CUSTARD["FStarC.Extraction (Custard)"]
    end

    CLI --> DEP
    IDE --> DEP
    LEXER --> PARSER
    PARSER --> DS
    DEP --> TC
    DS --> TC
    TC --> NORM
    TC --> SMT
    TC --> CUSTARD
```
**Compiler Pipeline Architecture**
*Mapping user entry points to internal compiler modules handling lexing, parsing, dependency analysis, typechecking, normalization, SMT encoding, and Custard extraction.*

Sources: [src/basic/FStarC.Find.Z3.fst:1-1()](), [Makefile:133-149]()

---

## 1.2 Key Language Features

F* incorporates several advanced features that distinguish it as a verification platform:
- **Self-Hosting Compiler**: The compiler itself is written in F*, typechecked, and bootstrapped through multi-stage builds (`stage0` to `stage3`) [Makefile:12-12].
- **Tactics and Reflection**: Proof automation and metaprogramming via the `TAC` effect and reflection APIs [src/basic/FStarC.Find.Z3.fst:1-1()].
- **Pulse**: A concurrent separation logic DSL embedded in F* for verifying imperative, pointer-manipulating programs [README.md:61-63].
- **Custard Extraction**: A demand-driven whole-program compiler backend (`--codegen OCaml`, `KrmlC`, `FSharp`, `Plugin`) replacing legacy per-module extraction [CHANGES.md:32-45].

```mermaid
graph LR
    subgraph Features["Key F* Features"]
        SELF["Self-Hosting Compiler<br/>stage0 -> stage3"]
        TAC["Tactics & Reflection<br/>FStar.Tactics.V2"]
        PULSE["Pulse DSL<br/>Separation Logic"]
        CUSTARD["Custard Pipeline<br/>Whole-Program Extraction"]
    end

    SELF --> CUSTARD
    TAC --> SELF
    PULSE --> CUSTARD
```
**Feature Integration Overview**
*Interconnection between F*'s self-hosting compiler chain, tactics engine, Pulse concurrency DSL, and Custard extraction infrastructure.*

Sources: [Makefile:12-12](), [CHANGES.md:32-45](), [README.md:45-63]()

---

## 1.3 Repository Topology Overview

The repository is structured into clear functional domains:
- `src/`: The core source code of the `FStarC` compiler.
- `ulib/`: The foundational standard library (`Prims.fst`, `FStar.Pervasives.fst`, core math/data structures).
- `pulse/`: Subtree containing the Pulse separation logic DSL, libraries, and examples.
- `stage0/`, `stage1/`, `stage2/`, `stage3/`: Multi-stage bootstrap snapshots and build outputs.
- `tests/`: Micro-benchmarks, regression tests, and expected output golden files.
- `doc/`: Reference manuals, target specifications, and Custard documentation.

Sources: [Makefile:1-12](), [CHANGES.md:32-55]()

---

# Page: Repository Layout and Subsystems

# Repository Layout and Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [Makefile](Makefile)
- [contrib/CoreCrypto/fst/CoreCrypto.fst](contrib/CoreCrypto/fst/CoreCrypto.fst)
- [contrib/CoreCrypto/fst/DHDB.fst](contrib/CoreCrypto/fst/DHDB.fst)
- [contrib/CoreCrypto/ml/.gitignore](contrib/CoreCrypto/ml/.gitignore)
- [contrib/CoreCrypto/ml/CoreCrypto.ml](contrib/CoreCrypto/ml/CoreCrypto.ml)
- [contrib/CoreCrypto/ml/CoreCrypto.mli](contrib/CoreCrypto/ml/CoreCrypto.mli)
- [contrib/CoreCrypto/ml/Makefile](contrib/CoreCrypto/ml/Makefile)
- [contrib/CoreCrypto/ml/Tests.ml](contrib/CoreCrypto/ml/Tests.ml)
- [contrib/CoreCrypto/ml/openssl_stub.c](contrib/CoreCrypto/ml/openssl_stub.c)
- [contrib/Platform/ml/Makefile](contrib/Platform/ml/Makefile)
- [contrib/Platform/ml/Tests.ml](contrib/Platform/ml/Tests.ml)
- [contrib/Platform/ml/platform.ml](contrib/Platform/ml/platform.ml)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
- [src/basic/FStarC.Find.fst](src/basic/FStarC.Find.fst)
- [src/basic/FStarC.Find.fsti](src/basic/FStarC.Find.fsti)
- [src/basic/FStarC.Options.fst](src/basic/FStarC.Options.fst)
- [src/basic/FStarC.Options.fsti](src/basic/FStarC.Options.fsti)
- [src/fstar/FStarC.CheckedFiles.fst](src/fstar/FStarC.CheckedFiles.fst)
- [src/fstar/FStarC.CheckedFiles.fsti](src/fstar/FStarC.CheckedFiles.fsti)
- [src/fstar/FStarC.Main.fst](src/fstar/FStarC.Main.fst)
- [src/fstar/FStarC.Universal.fst](src/fstar/FStarC.Universal.fst)
- [src/fstar/FStarC.Universal.fsti](src/fstar/FStarC.Universal.fsti)
- [src/interactive/FStarC.Interactive.CompletionTable.fst](src/interactive/FStarC.Interactive.CompletionTable.fst)
- [src/interactive/FStarC.Interactive.CompletionTable.fsti](src/interactive/FStarC.Interactive.CompletionTable.fsti)
- [src/interactive/FStarC.Interactive.Ide.Types.fst](src/interactive/FStarC.Interactive.Ide.Types.fst)
- [src/interactive/FStarC.Interactive.Ide.Types.fsti](src/interactive/FStarC.Interactive.Ide.Types.fsti)
- [src/interactive/FStarC.Interactive.Ide.fst](src/interactive/FStarC.Interactive.Ide.fst)
- [src/interactive/FStarC.Interactive.Incremental.fst](src/interactive/FStarC.Interactive.Incremental.fst)
- [src/interactive/FStarC.Interactive.Incremental.fsti](src/interactive/FStarC.Interactive.Incremental.fsti)
- [src/interactive/FStarC.Interactive.PushHelper.fst](src/interactive/FStarC.Interactive.PushHelper.fst)
- [src/interactive/FStarC.Interactive.PushHelper.fsti](src/interactive/FStarC.Interactive.PushHelper.fsti)
- [src/parser/FStarC.Parser.Dep.fst](src/parser/FStarC.Parser.Dep.fst)
- [src/parser/FStarC.Parser.Dep.fsti](src/parser/FStarC.Parser.Dep.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fsti](src/smtencoding/FStarC.SMTEncoding.Encode.fsti)
- [src/typechecker/FStarC.TypeChecker.Generalize.fst](src/typechecker/FStarC.TypeChecker.Generalize.fst)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [ulib/Prims.fst](ulib/Prims.fst)
- [ulib/fstar.include](ulib/fstar.include)

</details>



## 1. Introduction and Repository Topology

The F* repository (`https://github.com/FStarLang/FStar`) is structured around a multi-stage self-hosting compiler, a core standard library, verification plugins (such as Pulse), and extensive test harnesses [Makefile:1-12](). At the root level, directories organize compiler sources, build artifacts, bootstrap stages, libraries, and documentation.

Root-level topology overview:
- `src/`: Core compiler sources, drivers, typecheckers, SMT encoding, tactics, and IDE support.
- `ulib/`: Standard library modules, prelude (`Prims.fst`), and OCaml/C runtime shims.
- `pulse/`: Concurrent separation logic DSL subtree, core semantics, and verification libraries.
- `stage0/` to `stage3/`: Multi-stage self-hosting bootstrap trees and build sandboxes [Makefile:57-88]().
- `contrib/`: Legacy and auxiliary interop code (e.g., `CoreCrypto` OpenSSL bindings) [contrib/CoreCrypto/ml/Makefile:1-51]().
- `doc/`: Reference manuals, target documentation, and user guides [src/parser/FStarC.Parser.Dep.fst:173-174]().
- `tests/`: Micro-benchmarks, test suites, bug reports, and IDE integration tests [src/interactive/FStarC.Interactive.Ide.fst:1-30]().

Sources: [Makefile:1-12](), [contrib/CoreCrypto/ml/Makefile:1-51](), [src/parser/FStarC.Parser.Dep.fst:173-174](), [src/interactive/FStarC.Interactive.Ide.fst:1-30]()

---

## 2. Compiler Sources Subsystems (`src/`)

The compiler sources are partitioned into distinct subdirectories under `src/`:

- `src/basic/`: Shared utilities, command-line option parsing (`FStarC.Options`), file path resolution (`FStarC.Find`), and source ranges [src/basic/FStarC.Options.fst:16-25](), [src/basic/FStarC.Find.fst:16-22]().
- `src/parser/`: Lexer, Menhir parser (`FStarC.Parser.Driver`), abstract syntax (`FStarC.Parser.AST`), and dependency analysis (`FStarC.Parser.Dep`) [src/parser/FStarC.Parser.Dep.fst:26-34]().
- `src/tosyntax/`: Desugaring AST to core syntax (`FStarC.ToSyntax.ToSyntax`, `DsEnv`) [src/fstar/FStarC.Universal.fst:40-42]().
- `src/typechecker/`: Core typechecker, subtyping/unification (`Rel`), environments (`TcEnv`), normalization (`KN` machine, `NBE`), and core term checking (`FStarC.TypeChecker.Core`) [src/fstar/FStarC.Universal.fst:45-50]().
- `src/smtencoding/`: Encoding F* terms and proof obligations into SMT-LIB syntax (`FStarC.SMTEncoding.Encode`, `Term`, `Env`), solver management, and Z3 interaction [src/fstar/FStarC.Universal.fst:31-32, 43]().
- `src/tactics/`: The tactic monad (`TAC`), proof states, reflection API, and tactic execution engine [src/fstar/FStarC.Main.fst:45-47]().
- `src/custard/`: Whole-program extraction pipeline (Custard), abstract syntax, worklist, monomorphization, and layout analysis [src/fstar/FStarC.CheckedFiles.fst:35-48]().
- `src/interactive/`: IDE and interactive JSON query protocol (`FStarC.Interactive.Ide`, `PushHelper`, `Incremental`) [src/interactive/FStarC.Interactive.Ide.fst:17-30]().

```mermaid
graph TD
    subgraph "Compiler Subsystems (src/)"
        Basic["basic/"] --> Opt["FStarC.Options<br/>[src/basic/FStarC.Options.fst:1-25]()"]
        Basic --> Find["FStarC.Find<br/>[src/basic/FStarC.Find.fst:1-35]()"]
        Parser["parser/"] --> Dep["FStarC.Parser.Dep<br/>[src/parser/FStarC.Parser.Dep.fst:1-50]()"]
        ToSyntax["tosyntax/"] --> Desugar["FStarC.ToSyntax.ToSyntax<br/>[src/fstar/FStarC.Universal.fst:40-42]()"]
        TypeChecker["typechecker/"] --> Tc["FStarC.TypeChecker.Tc<br/>[src/fstar/FStarC.Universal.fst:45-47]()"]
        SMT["smtencoding/"] --> Encode["FStarC.SMTEncoding.Encode<br/>[src/fstar/FStarC.Universal.fst:108-110]()"]
        Interactive["interactive/"] --> Ide["FStarC.Interactive.Ide<br/>[src/interactive/FStarC.Interactive.Ide.fst:1-30]()"]
    end
```

Sources: [src/basic/FStarC.Options.fst:16-25](), [src/basic/FStarC.Find.fst:16-35](), [src/parser/FStarC.Parser.Dep.fst:26-50](), [src/fstar/FStarC.Universal.fst:31-50, 108-110](), [src/fstar/FStarC.Main.fst:45-47](), [src/fstar/FStarC.CheckedFiles.fst:35-48](), [src/interactive/FStarC.Interactive.Ide.fst:17-30]()

---

## 3. Standard Library (`ulib/`)

The `ulib/` directory contains F*'s core standard library, prelude modules, and runtime support:
- `Prims.fst`: The fundamental type definitions, effects (`Tot`, `GTot`, `PURE`), primitive machine integers, lists, and squash types that are implicitly available in every F* module.
- `ulib/ml/`: Runtime shims, primitive implementations, and OCaml support libraries required during extraction and compilation.
- `fstar.include`: Configuration files defining module inclusion paths and subdirectories within the library [src/basic/FStarC.Find.fst:103-125]().

Sources: [src/basic/FStarC.Find.fst:103-125]()

---

## 4. Pulse Subtree (`pulse/`)

The `pulse/` subtree implements Pulse, a domain-specific language for concurrent separation logic verification and imperative programming. Key components include:
- A syntax extension (`#lang-pulse`) and desugaring pipeline (`pulse/src/syntax/`).
- A syntax-directed separation logic checker and prover loop (`pulse/src/checker/`).
- Core memory model semantics, heaps, PCMs, and ghost/atomic computation types (`PulseCore`) [Makefile:83-85]().
- Standard libraries for references, boxes, arrays, slices, concurrency primitives (locks, condition variables), and verified data structures.

Sources: [Makefile:15-55, 83-85]()

---

## 5. Bootstrap Trees (`stage0` through `stage3`)

F* utilizes a multi-stage self-hosting bootstrap build system managed by the top-level `Makefile` and `mk/*.mk` rules:
- `stage0/`: Pre-built OCaml binary (or external binary via `FSTAR_EXTERNAL_STAGE0`) acting as the seed compiler (`stage0/out/bin/fstar.exe`) [Makefile:61-68]().
- `stage1/`: Extracted compiler sources via Custard (`stage1/fstarc.ml/`, `fstarc1_full.exe`) verified using `stage0` [Makefile:138-149, 177-180]().
- `stage2/`: Fully self-hosted compiler (`fstarc2_full.exe`) built using `stage1` [Makefile:81-85]().
- `stage3/`: Compiler combined with Pulse plugins (`fstarc3_full.exe`) [Makefile:83-85]().

```mermaid
graph TD
    subgraph "Bootstrap Pipeline"
        S0["stage0/out/bin/fstar.exe<br/>[Makefile:68]()"] -->|Extracts src/ via Custard| S1SRC["stage1/fstarc.ml/<br/>[Makefile:138-149]()"]
        S1SRC -->|Builds via dune| S1EXE["stage1/dune/_build/default/fstarc-full/fstarc1_full.exe<br/>[Makefile:79]()"]
        S1EXE -->|Verifies ulib/ & src/| S2EXE["stage2/dune/_build/default/fstarc-full/fstarc2_full.exe<br/>[Makefile:81]()"]
        S2EXE -->|Adds Pulse plugin| S3EXE["stage3/dune/_build/default/fstarc-full/fstarc3_full.exe<br/>[Makefile:84]()"]
    end
```

Sources: [Makefile:57-88, 138-180]()

---

## 6. Auxiliary Directories (`contrib/`, `doc/`, `tests/`)

- `contrib/`: Legacy and auxiliary interop projects. Notable subprojects include `CoreCrypto`, which provides OpenSSL FFI bindings and C stubs for cryptographic primitives [contrib/CoreCrypto/ml/Makefile:1-51](), [contrib/CoreCrypto/ml/openssl_stub.c:1-30]().
- `doc/`: Markdown reference manuals (e.g., target descriptions and Custard pipeline documentation), design notes, and the F* tutorial book [src/parser/FStarC.Parser.Dep.fst:173-174]().
- `tests/`: Test suites containing micro-benchmarks, regression bug reports, expected output golden files (`.output.expected`), IDE test cases, and the test harness (`mk/test.mk`) [src/interactive/FStarC.Interactive.Ide.fst:1-30]().

Sources: [contrib/CoreCrypto/ml/Makefile:1-51](), [contrib/CoreCrypto/ml/openssl_stub.c:1-30](), [src/parser/FStarC.Parser.Dep.fst:173-174](), [src/interactive/FStarC.Interactive.Ide.fst:1-30]()

---

# Page: Release Notes and Project Conventions

# Release Notes and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/agents/FStarDev.md](.github/agents/FStarDev.md)
- [CHANGES.md](CHANGES.md)
- [pulse/CONTRIBUTING.md](pulse/CONTRIBUTING.md)
- [pulse/CONTRIBUTORS.txt](pulse/CONTRIBUTORS.txt)
- [pulse/README.md](pulse/README.md)
- [pulse/build/.gitignore](pulse/build/.gitignore)
- [pulse/mk/plugin.mk](pulse/mk/plugin.mk)
- [pulse/src/syntax_extension/Pulse.RuntimeUtils.fst](pulse/src/syntax_extension/Pulse.RuntimeUtils.fst)
- [src/basic/FStar.Issue-ocaml.fst](src/basic/FStar.Issue-ocaml.fst)
- [src/basic/FStarC.Errors.Issue.fst](src/basic/FStarC.Errors.Issue.fst)
- [src/basic/FStarC.Errors.fst](src/basic/FStarC.Errors.fst)
- [src/basic/FStarC.Errors.fsti](src/basic/FStarC.Errors.fsti)
- [ulib/FStar.Parse-model.fst](ulib/FStar.Parse-model.fst)
- [ulib/experimental/FStar.Reflection.Typing.Builtins.fst](ulib/experimental/FStar.Reflection.Typing.Builtins.fst)

</details>



## Purpose and Scope

This wiki page documents the release management processes, repository conventions, coding standards, version control attributes, error reporting frameworks, and developer workflows established in the F* repository. It covers how changes are recorded in `CHANGES.md`, how line endings and binary assets are governed by `.gitattributes`, compiler error infrastructure (`FStarC.Errors`), and contributor workflows for both core F* development (`.github/agents/FStarDev.md`) and the Pulse separation logic subsystem (`pulse/CONTRIBUTING.md`).

Sources: `CHANGES.md:1-13`, `.gitattributes:1-38`, `.github/agents/FStarDev.md:1-16`, `pulse/CONTRIBUTING.md:1-20`

---

## Change Tracking and Release Governance (`CHANGES.md`)

Changes to F* are documented in `CHANGES.md` at the repository root [CHANGES.md:1-13](). The changelog serves as the authoritative migration guide for users and contributors.

### Changelog Rules
1. **User-Facing Changes**: Every user-facing modification must include an entry, regardless of scale [CHANGES.md:4-5].
2. **PR Referencing**: Entries should link directly to the corresponding pull request (`#PR`) to provide architectural rationale and technical context [CHANGES.md:6-7].
3. **Ordering**: Sections list PRs in ascending numerical order, followed by non-PR entries in chronological order [CHANGES.md:8-9].
4. **Breaking Changes**: Updates that invalidate existing user code must detail how to migrate or update codebases, linking to test suite examples where possible [CHANGES.md:10-12].

Sources: `CHANGES.md:1-13`

---

## Repository Configuration and Git Attributes (`.gitattributes`)

The `.gitattributes` file governs how Git handles line endings, diff visibility, binary caching, and language parsing metadata for F* source trees [.gitattributes:1-37]().

### Attribute Categories
- **Linguist Metadata**: Files matching `*.fst` and `*.fsti` are classified as `FStar` and excluded from documentation metrics [.gitattributes:1-5]. Generated OCaml files under `/ocaml/*/generated/*.ml` are marked as vendored and generated [.gitattributes:6,25-26].
- **Line Endings**: Source files (`*.fs*`, `*.ml*`, `Makefile`, `*.sh`, `*.md`, `configure`, and tools) enforce Unix LF line endings (`eol=lf`), while Windows batch files use CRLF [.gitattributes:8-21,36-38].
- **Diff Suppression**: Generated OCaml snapshot outputs and SMT hint files (`*.hints`) disable diff generation and automatic merging (`-diff -merge`) to simplify conflict resolution [.gitattributes:22-29].
- **Checked Files**: Compiled `.checked` and `.checked.lax` files are treated as binary artifacts [.gitattributes:30-35].

Sources: `.gitattributes:1-38`

---

## Error Handling and Diagnostic Infrastructure (`FStarC.Errors`)

The compiler diagnostic layer is implemented in `src/basic/FStarC.Errors.fst` and its interface `src/basic/FStarC.Errors.fsti` [src/basic/FStarC.Errors.fst:16-41, src/basic/FStarC.Errors.fsti:17-40]. It manages issues, warnings, error codes, and exception propagation.

### Key Data Structures and Functions
- `FStarC.Errors.raise_error`: Logs an error and raises an exception halts processing at a given position [src/basic/FStarC.Errors.fsti:125-130].
- `FStarC.Errors.log_issue`: Records an issue without throwing an immediate exception [src/basic/FStarC.Errors.fsti:131-136].
- `FStarC.Errors.update_flags`: Processes `--warn_error` flag specifications and configures error code severity [src/basic/FStarC.Errors.fst:87-119].
- `FStarC.Errors.json_of_issue`: Serializes compiler issues into JSON structures for IDE and external tooling consumption [src/basic/FStarC.Errors.fst:127-134].

```mermaid
title "Error Handling and Issue Pipeline"

graph TD
    SourceCode[""FStarC.Parser / TypeChecker""] -->|"Raises/Logs"| RaiseError[""FStarC.Errors.raise_error""]
    RaiseError --> CheckSettings[""FStarC.Errors.update_flags""]
    CheckSettings --> FormatIssue[""FStarC.Errors.issue_to_doc""]
    FormatIssue --> JSONEmit[""FStarC.Errors.json_of_issue""]
    JSONEmit --> IDEOutput[""IDE Diagnostics / CLI Output""]
```
Sources: `src/basic/FStarC.Errors.fst:16-134`, `src/basic/FStarC.Errors.fsti:70-136`

---

## Developer Documentation and Multi-Stage Bootstrap (`FStarDev.md`)

Compiler engineering tasks are governed by agent documentation located at `.github/agents/FStarDev.md` [.github/agents/FStarDev.md:1-16]. F* is a self-hosted compiler requiring a multi-stage bootstrap process [.github/agents/FStarDev.md:67-86].

### Bootstrap Stages
1. **Stage 0**: Pre-compiled OCaml snapshot serving as the initial bootstrap compiler [.github/agents/FStarDev.md:73-74].
2. **Stage 1**: Built by using stage 0 to typecheck and extract compiler sources in `src/` to OCaml, then compiling via `dune` [.github/agents/FStarDev.md:76-78].
3. **Stage 2**: Built by stage 1 checking and extracting `src/` again to verify self-hosting consistency (`make boot-diff`) [.github/agents/FStarDev.md:79-81].
4. **Stage 3**: Stage 2 compiler linked with the Pulse verification plugin [.github/agents/FStarDev.md:82-86].

```mermaid
title "Multi-Stage Bootstrap Pipeline"

graph TD
    Stage0[""stage0 (OCaml snapshot)""] -->|"extracts src/"| Stage1[""stage1 (dune build)""]
    Stage1 -->|"extracts src/"| Stage2[""stage2 (self-hosted)""]
    Stage2 -->|"links plugin"| Stage3[""stage3 (F* + Pulse)""]
    Stage3 --> FinalBinary[""stage3/out/bin/fstar.exe""]
```
Sources: `.github/agents/FStarDev.md:67-107`

---

## Pulse Subsystem Contribution Guidelines (`pulse/CONTRIBUTING.md`)

Contributions to the Pulse concurrent separation logic DSL follow specific source layout and verification rules outlined in `pulse/CONTRIBUTING.md` [pulse/CONTRIBUTING.md:1-20].

### Source Layout and Compilation Phases
- `src/checker`: Contains the F* source code of the Pulse typechecker, typechecking against `lib/pulse` and `lib/core` [pulse/CONTRIBUTING.md:9-13].
- `src/syntax_extension`: Implements top-level parser hooks for `#lang-pulse` syntax extensions and compiler library interfaces (`Pulse.RuntimeUtils`) [pulse/CONTRIBUTING.md:14-20].

```mermaid
title "Pulse Desugaring and Checking Pipeline"

graph TD
    SurfaceSyntax[""#lang-pulse Block""] -->|"Grammar Parser"| SugarAST[""PulseSyntaxExtension.Sugar""]
    SugarAST -->|"PulseDesugar"| PulseBase[""Pulse.Syntax.Base""]
    PulseBase -->|"Pulse.Main"| ReflectionAST[""FStar.Reflection.Data""]
    ReflectionAST -->|"Compiler Pipeline"| Typechecker[""F* Typechecker & SMT""]
```
Sources: `pulse/CONTRIBUTING.md:7-72`

---

## Summary of Project Conventions

| Domain | Convention / Standard | Key Implementation Reference |
|---|---|---|
| **Change Management** | Mandatory entries in `CHANGES.md` with PR references | `CHANGES.md` [CHANGES.md:1-13] |
| **Version Control** | LF line endings, binary checked files, diff suppression | `.gitattributes` [.gitattributes:1-38] |
| **Error Handling** | Structured issues, JSON reporting, configurable warning codes | `FStarC.Errors` [src/basic/FStarC.Errors.fst:16-134] |
| **Compiler Build** | Four-stage bootstrap (`stage0` through `stage3`) | `.github/agents/FStarDev.md` [.github/agents/FStarDev.md:67-107] |
| **Pulse Subsystem** | Plugin architecture, syntax extension desugaring | `pulse/CONTRIBUTING.md` [pulse/CONTRIBUTING.md:1-72] |

Sources: `CHANGES.md:1-13`, `.gitattributes:1-38`, `src/basic/FStarC.Errors.fst:16-134`, `.github/agents/FStarDev.md:67-107`, `pulse/CONTRIBUTING.md:1-72`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.merlin](.merlin)
- [.nix/z3_5_3_0.nix](.nix/z3_5_3_0.nix)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/get_fstar_z3.sh](.scripts/get_fstar_z3.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/package_z3.sh](.scripts/package_z3.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [fstar.opam](fstar.opam)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
- [src/basic/FStarC.Find.Z3.fst](src/basic/FStarC.Find.Z3.fst)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [ulib/fstar.include](ulib/fstar.include)
- [version.txt](version.txt)

</details>



This page serves as the primary entry point for new users and contributors, covering installation methods, the multi-stage build and bootstrap workflow, and interactive development environments. F* is a proof-oriented programming language with a sophisticated compiler written in F* itself, requiring careful coordination of OCaml dependencies, SMT solvers, and self-hosting build stages.

For detailed instructions, consult the child pages:
- [Installation and Dependencies](#2.1) — Binary packages, OPAM, Nix, Docker, OCaml prerequisites, and Z3 version management.
- [Build System and Bootstrap Process](#2.2) — Multi-stage compilation (`stage0` through `stage3`), dune integration, rule templates (`mk/*.mk`), and checked file caching.
- [IDE and Interactive Development](#2.3) — Interactive mode, REPL, JSON query protocol, and editor integrations (`src/interactive`).

Sources: [INSTALL.md:1-150](), [README.md:1-102]()

---

## 2.1 Installation and Dependencies

Getting F* running on your system can be accomplished through several pre-built and source-based pathways. Users can install F* using binary releases via `.scripts/install-fstar.sh` [INSTALL.md:16-26], the OCaml package manager via `fstar.opam` [fstar.opam:1-48], the Nix package manager [INSTALL.md:110-138], or Docker containers [INSTALL.md:99-108]. Building from source requires a working OCaml 4.14+ setup, Dune, Zarith, Menhir, and other packages declared in `fstar.opam` [fstar.opam:7-29].

F* maintains strict runtime dependencies on specific versions of the Z3 SMT solver (such as `z3-4.8.5` and `z3-5.3.0`), managed via helper scripts like `.scripts/get_fstar_z3.sh` and resolved programmatically through `FStarC.Find.Z3` [INSTALL.md:58-80, fstar.opam:37-44].

**Installation Pathways and Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        USER["New User / Contributor"]
        OPAM_INSTALL["OPAM Package Installation"]
        BINARY_INSTALL["Binary Release Script"]
        SOURCE_BUILD["Source Compilation"]
    end

    subgraph "CodeEntitySpace"
        FSTAR_OPAM["fstar.opam"]
        Z3_SCRIPT[".scripts/get_fstar_z3.sh"]
        FIND_Z3["FStarC.Find.Z3"]
        DUNE_BUILD["mk/stage.mk"]
    end

    USER --> OPAM_INSTALL
    USER --> BINARY_INSTALL
    USER --> SOURCE_BUILD

    OPAM_INSTALL --> FSTAR_OPAM
    BINARY_INSTALL --> Z3_SCRIPT
    SOURCE_BUILD --> FIND_Z3
    SOURCE_BUILD --> DUNE_BUILD
```

For comprehensive instructions on setting up OCaml, configuring environment paths, and managing Z3 versions across different platforms, see [Installation and Dependencies](#2.1).

Sources: [fstar.opam:1-47](), [INSTALL.md:1-150](), [.scripts/get_fstar_z3.sh:1-204]()

---

## 2.2 Build System and Bootstrap Process

F* employs a multi-stage self-hosting build process where the compiler is compiled by its predecessor. The standard build orchestrates stages starting from a pre-built OCaml snapshot (`stage0`), progressing through intermediate bootstrap compilers (`stage1` and `stage2`), and culminating in the full compiler with Pulse extensions (`stage3`) [Makefile:12-85]. 

The build infrastructure relies on Dune (`mk/stage.mk`), custom GNU Make rule templates (`mk/*.mk`), whole-program extraction pipelines via Custard, and dependency-tracking checked files (`*.checked`) [mk/stage.mk:1-92, Makefile:133-191].

**Build Stages and Orchestration Pipeline**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        STAGE0_DESC["Pre-built OCaml Snapshot"]
        STAGE1_DESC["First-stage Extraction & Build"]
        STAGE2_DESC["Production Compiler & Ulib"]
        STAGE3_DESC["Pulse Integration & Verification"]
    end

    subgraph "CodeEntitySpace"
        STAGE0_EXE["stage0/out/bin/fstar.exe"]
        BARE1_TOUCH[".bare1.src.touch"]
        STAGE1_FULL["stage1/dune/_build/default/fstarc-full/fstarc1_full.exe"]
        STAGE2_FULL["stage2/dune/_build/default/fstarc-full/fstarc2_full.exe"]
        STAGE3_FULL["stage3/dune/_build/default/fstarc-full/fstarc3_full.exe"]
        STAGE_MK["mk/stage.mk"]
    end

    STAGE0_DESC --> STAGE0_EXE
    STAGE0_EXE --> BARE1_TOUCH
    BARE1_TOUCH --> STAGE1_FULL
    STAGE1_FULL --> STAGE2_FULL
    STAGE2_FULL --> STAGE3_FULL
    STAGE_MK --> STAGE3_FULL
```

For deep dives into makefile rules, link units (`.cui`), packaging workflows, and staging bumps, see [Build System and Bootstrap Process](#2.2).

Sources: [Makefile:1-192](), [mk/stage.mk:1-91](), [.scripts/src-install.sh:1-99]()

---

## 2.3 IDE and Interactive Development

For active development and writing verified proofs, F* provides an interactive mode and REPL located under `src/interactive` [README.md:21-35]. Editors like Emacs and VS Code communicate with the compiler using a JSON query protocol supporting incremental typechecking, fly-dependencies (`fly-deps`), proof-state inspection, and real-time error reporting [README.md:21-35].

For details on setting up editor integrations, understanding the JSON protocol, and running IDE test suites (`tests/ide`), see [IDE and Interactive Development](#2.3).

Sources: [README.md:21-35]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/minimal.Dockerfile](.devcontainer/minimal.Dockerfile)
- [.devcontainer/onUpdate.sh](.devcontainer/onUpdate.sh)
- [.docker/base.Dockerfile](.docker/base.Dockerfile)
- [.docker/dev-base.Dockerfile](.docker/dev-base.Dockerfile)
- [.docker/nu_base.Dockerfile](.docker/nu_base.Dockerfile)
- [.github/actions/setup-fstar-deps/action.yml](.github/actions/setup-fstar-deps/action.yml)
- [.merlin](.merlin)
- [.nix/z3_5_3_0.nix](.nix/z3_5_3_0.nix)
- [.scripts/get_fstar_z3.sh](.scripts/get_fstar_z3.sh)
- [.scripts/package_z3.sh](.scripts/package_z3.sh)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/algorithms/BinarySearch/BinarySearch.fsproj](examples/algorithms/BinarySearch/BinarySearch.fsproj)
- [examples/algorithms/Huffman/Huffman.fsproj](examples/algorithms/Huffman/Huffman.fsproj)
- [examples/data_structures/Lens/Lens.fsproj](examples/data_structures/Lens/Lens.fsproj)
- [fstar.opam](fstar.opam)
- [src/basic/FStarC.Find.Z3.fst](src/basic/FStarC.Find.Z3.fst)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation for installing F* and managing its runtime and build-time dependencies across various platforms. It covers installation via OPAM, prebuilt binary packages, Docker and devcontainer environments, Nix flakes, and building directly from OCaml sources. Additionally, it details the Z3 SMT solver version management system (`.scripts/get_fstar_z3.sh`, `FStarC.Find.Z3.fst`) and the OCaml package dependency graph defined in `fstar.opam`.

For information on F*'s multi-stage compiler build process, consult [Build System and Bootstrap Process](#2.2). For interactive development setup, see [IDE and Interactive Development](#2.3).

---

## Installation Method Overview

F* supports multiple deployment pathways ranging from isolated containerized environments and package managers to source compilation.

```mermaid
graph TB
    User["User"]
    
    subgraph "Quick Start & Packages"
        OPAM["OPAM Package<br/>opam install fstar"]
        Binary["Binary Package<br/>.scripts/install-fstar.sh"]
        Docker["Docker / Devcontainer<br/>.devcontainer/minimal.Dockerfile"]
        Nix["Nix Package<br/>nix profile install"]
    end
    
    subgraph "Source & Development"
        Source["OCaml Sources<br/>make -j N"]
        Z3Script[".scripts/get_fstar_z3.sh"]
        OpamSpec["fstar.opam"]
    end
    
    User -->|"OPAM workflow"| OPAM
    User -->|"Instant binary"| Binary
    User -->|"Container setup"| Docker
    User -->|"Reproducible build"| Nix
    User -->|"Compiler hacking"| Source
    
    OPAM -->|"Reads constraints"| OpamSpec
    Docker -->|"Executes"| Z3Script
    Source -->|"Requires"| Z3Script
    Binary -->|"Bundles Z3"| Z3Script
```

**Sources:** [INSTALL.md:1-139](), [fstar.opam:1-47](), [.devcontainer/minimal.Dockerfile:1-63]()

---

## Runtime Dependency: Z3 SMT Solver and Version Management

F* depends on specific versions of the Z3 SMT solver for discharging proof obligations. The runtime engine explicitly checks version strings and requires `z3-4.8.5` and `z3-5.3.0` to be available in the system `$PATH` [fstar.opam:37-43](), [INSTALL.md:58-71]().

### Automated Z3 Retrieval (`.scripts/get_fstar_z3.sh`)

The script `[.scripts/get_fstar_z3.sh]()` handles automated fetching, unzipping, and placement of the required Z3 binaries (`4.8.5`, `4.13.3`, `4.15.3`, and `5.3.0`) based on the host kernel and architecture (`Linux`, `Darwin`, `Windows`, `x86_64`, `aarch64`) [:.scripts/get_fstar_z3.sh:1-205]().

```mermaid
graph TB
    GetZ3[".scripts/get_fstar_z3.sh"] --> Detect["uname -s / uname -m"]
    Detect --> SelectURL["Select release_url[] mapping"]
    SelectURL --> CheckWhl{"Is .whl file?"}
    CheckWhl -->|"Yes"| ExtractWhl["Unzip wheel data/bin/z3"]
    CheckWhl -->|"No"| ExtractZip["Unzip release zip archive"]
    ExtractWhl --> InstallBin["Install to dest_dir/z3-version"]
    ExtractZip --> InstallBin
    InstallBin --> FindZ3["FStarC.Find.Z3"]
```

**Sources:** [.scripts/get_fstar_z3.sh:1-204](), [src/basic/FStarC.Find.Z3.fst]()

---

## OPAM Package and OCaml Dependencies

When installing via OPAM (`opam install fstar`), F* resolves its OCaml dependencies using `[fstar.opam]()`. F* requires OCaml `>= 4.14.0` and several external libraries [fstar.opam:1-29]().

### OCaml Dependency Graph

```mermaid
graph TB
    OpamFile["fstar.opam"]
    
    subgraph "Compiler & Core Libs"
        OCaml["ocaml >= 4.14.0"]
        Batteries["batteries"]
        Zarith["zarith >= 1.14"]
        Stdint["stdint"]
        Yojson["yojson"]
    end
    
    subgraph "Build & Parsing Tools"
        Dune["dune >= 3.8.0"]
        Menhir["menhir >= 20260112"]
        MenhirLib["menhirLib"]
        Sedlex["sedlex >= 3.5"]
        Ppxlib["ppxlib >= 0.36.0"]
    end
    
    subgraph "Serialization & Utilities"
        Pprint["pprint"]
        Mtime["mtime >= 2.1.0"]
        Memtrace["memtrace >= 0.2.3"]
        Process["process"]
    end
    
    OpamFile --> OCaml
    OpamFile --> Batteries
    OpamFile --> Zarith
    OpamFile --> Stdint
    OpamFile --> Yojson
    OpamFile --> Dune
    OpamFile --> Menhir
    OpamFile --> MenhirLib
    OpamFile --> Sedlex
    OpamFile --> Ppxlib
    OpamFile --> Pprint
    OpamFile --> Mtime
    OpamFile --> Memtrace
    OpamFile --> Process
```

**Sources:** [fstar.opam:1-29]()

---

## Containerized Environments (Docker & Devcontainers)

For reproducible development and CI pipelines, F* provides Dockerfiles and devcontainer specifications. For instance, `[.devcontainer/minimal.Dockerfile]()` provisions an Ubuntu 26.04 container with OPAM, OCaml 5.3.0, Rust, .NET SDK, and invokes `get_fstar_z3.sh` [.devcontainer/minimal.Dockerfile:1-63](). Similarly, `[.docker/base.Dockerfile]()` sets up the base CI runner with `fstar.opam` dependencies [.docker/base.Dockerfile:1-101]().

**Sources:** [.devcontainer/minimal.Dockerfile:1-63](), [.docker/base.Dockerfile:1-101]()

---

## Building from OCaml Sources

To build F* from source repositories:

1. Ensure OCaml and OPAM are installed [INSTALL.md:140-153]().
2. Install OPAM dependencies:
   ```bash
   opam install --deps-only .
   ```
3. Run the parallel build:
   ```bash
   make -j 6
   ```

**Sources:** [INSTALL.md:140-153](), [fstar.opam:31-36]()

---

# Page: Build System and Bootstrap Process

# Build System and Bootstrap Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [Makefile](Makefile)
- [doc/ref/targets.md](doc/ref/targets.md)
- [mk/fstar-01.mk](mk/fstar-01.mk)
- [mk/fstar-12.mk](mk/fstar-12.mk)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/lib.mk](mk/lib.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/Makefile](pulse/Makefile)
- [pulse/mk/checker.mk](pulse/mk/checker.mk)
- [pulse/mk/fstar-tree.mk](pulse/mk/fstar-tree.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
- [pulse/mk/lib-common.mk](pulse/mk/lib-common.mk)
- [pulse/mk/lib-core.mk](pulse/mk/lib-core.mk)
- [pulse/mk/lib-pulse.mk](pulse/mk/lib-pulse.mk)
- [src/basic/FStarC.Target.fst](src/basic/FStarC.Target.fst)
- [src/basic/FStarC.Target.fsti](src/basic/FStarC.Target.fsti)
- [src/basic/FStarC.Util-ocaml.fst](src/basic/FStarC.Util-ocaml.fst)
- [src/basic/FStarC.Util.fsti](src/basic/FStarC.Util.fsti)
- [src/custard/entrypoints.txt](src/custard/entrypoints.txt)
- [src/tactics/FStarC.Tactics.Native.fst](src/tactics/FStarC.Tactics.Native.fst)
- [src/tactics/FStarC.Tactics.Native.fsti](src/tactics/FStarC.Tactics.Native.fsti)
- [src/tactics/FStarC.Tactics.V2.Builtins.fst](src/tactics/FStarC.Tactics.V2.Builtins.fst)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [tests/extension-lang/TinyPlugin.ml](tests/extension-lang/TinyPlugin.ml)
- [tests/semiring/CanonCommSemiring.ml.fixup](tests/semiring/CanonCommSemiring.ml.fixup)
- [tests/targets/Makefile](tests/targets/Makefile)
- [ulib/fstar.include](ulib/fstar.include)

</details>



This document covers F*'s sophisticated multi-stage bootstrapping build system, which enables the F* compiler to be self-hosting while maintaining verification guarantees. The build system orchestrates code extraction from F* to OCaml via Custard, compilation through multiple stages using Dune, rule templates in `mk/*.mk`, checked-file caching, link units, and packaging/bump workflows.

For installation methods and dependencies, see [Installation and Dependencies](#2.1). For IDE integration, see [IDE and Interactive Development](#2.3).

## Overview

F*'s build system implements a multi-stage bootstrapping process controlled by [Makefile:1-192]() and supporting rule templates in `mk/`. The compiler is written in F* itself, extracted to OCaml via whole-program Custard extraction, and compiled using Dune (`mk/stage.mk`). Each stage uses the previous stage's compiler to extract and build the next stage, culminating in a self-hosting compiler that produces verified output.

The build system integrates:
- **GNU Make**: Top-level orchestration via [Makefile:1-192]() and [mk/stage.mk:1-54]()
- **Dune**: OCaml compilation inside `stage{0,1,2}/dune/` workspaces
- **Custard**: Demand-driven whole-program extraction converting F* sources in `src/` and `ulib/` to OCaml [mk/fstar-12.mk:1-143]()
- **Dependency Tracking**: Touch files (`.*.touch`) for incremental make targets

Sources: [Makefile:1-10](), [mk/stage.mk:1-15]()

---

## Multi-Stage Bootstrapping Pipeline

### Four-Stage Bootstrap Architecture & Code Entities

The bootstrapping pipeline advances through four major stages, ensuring that the compiler can verify and compile itself.

**Title**: Bootstrap Pipeline and Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space: Stages"
        S0["Stage 0 Bootstrap Compiler"]
        S1["Stage 1 Extracted Compiler"]
        S2["Stage 2 Production Compiler"]
        S3["Stage 3 Verification Stage"]
    end

    subgraph "Code Entity Space: Binaries and Makefiles"
        FSTAR0_EXE["stage0/out/bin/fstar.exe"]
        MK0["mk/fstar-01.mk"]
        FSTAR1_FULL["stage1/dune/_build/default/fstarc-full/fstarc1_full.exe"]
        MK12["mk/fstar-12.mk"]
        FSTAR2_FULL["stage2/dune/_build/default/fstarc-full/fstarc2_full.exe"]
        FSTAR3_FULL["stage3/dune/_build/default/fstarc-full/fstarc3_full.exe"]
        MAIN["src/fstar/FStarC.Main.main"]
    end

    S0 -->|"uses"| FSTAR0_EXE
    FSTAR0_EXE -->|"invokes"| MK0
    MK0 -->|"extracts using"| MAIN
    MAIN --> FSTAR1_FULL
    FSTAR1_FULL -->|"invokes"| MK12
    MK12 --> FSTAR2_FULL
    FSTAR2_FULL -->|"invokes"| MK12
    MK12 --> FSTAR3_FULL
    FSTAR3_FULL -->|"compares ml"| S3
```

Sources: [Makefile:68-192](), [mk/fstar-01.mk:1-149](), [mk/fstar-12.mk:1-143]()

### Stage Specifications and Execution

| Stage | Executable Variable | Build Target / Path | Purpose & Mechanics |
|-------|---------------------|---------------------|---------------------|
| **Stage 0** | `FSTAR0_EXE` | [Makefile:68]() (`stage0/out/bin/fstar.exe`) | Pre-built bootstrap snapshot compiler. Can be overridden externally via `FSTAR_EXTERNAL_STAGE0`. |
| **Stage 1** | `FSTAR1_FULL_EXE` | [Makefile:79]() (`stage1/dune/_build/.../fstarc1_full.exe`) | Extracted using `mk/fstar-01.mk` with `FSTAR0_EXE`, incorporating in-tree ulib plugins and core modules. |
| **Stage 2** | `FSTAR2_FULL_EXE` | [Makefile:81]() (`stage2/dune/_build/.../fstarc2_full.exe`) | Extracted using `mk/fstar-12.mk` with `INSTALLED_FSTAR1_FULL_EXE`, built with release flags (`FSTAR_DUNE_RELEASE=1`). |
| **Stage 3** | `FSTAR3_FULL_EXE` | [Makefile:84]() (`stage3/dune/_build/.../fstarc3_full.exe`) | Re-extracts using Stage 2 compiler to verify deterministic fixpoint/self-hosting (`diff` check). |

Sources: [Makefile:61-88](), [mk/fstar-01.mk:135-148](), [mk/fstar-12.mk:132-143]()

---

## Dune Integration and Workspace Structure

Dune manages the OCaml compilation units across all stages. Each stage directory contains a `dune/` subdirectory wrapping the compiler components (`fstarc-bare`, `fstarc-full`, `tests`, `libapp`, `libplugin`).

### Dune Workspace Wrapper & Locking

To prevent race conditions when multiple parallel builds invoke Dune, [mk/stage.mk:17-29]() wraps Dune calls with `flock`:

```makefile
ifneq ($(shell which flock),)
LOCKFILE=$(CURDIR)/.fstarlock
DUNE=flock $(LOCKFILE) dune
else
.NOTPARALLEL:
DUNE=dune
endif
```

The installation target [mk/stage.mk:55-91]() coordinates copying or symlinking checked files, library roots (`ulib/`), compiler sources (`src/`), and the compiler link unit (`fstarc.cui`).

Sources: [mk/stage.mk:17-91]()

---

## Rule Templates (`mk/*.mk`) and Custard Whole-Program Extraction

Extraction is driven by rule templates located in `mk/`, such as [mk/fstar-01.mk]() and [mk/fstar-12.mk](), which invoke **Custard** (F*'s demand-driven whole-program extraction tool).

### Custard Configuration and Entrypoints

Whole-program extraction extracts only what is reachable from entry points specified in `src/custard/entrypoints.txt` and `pulse/src/custard-entrypoints.txt`, alongside root modules [mk/fstar-12.mk:12-143]():

```makefile
CUSTARD_UNIT     := fstarc
CUSTARD_ROOT     := $(SRC)/fstar/FStarC.Main.fst
CUSTARD_ENTRYFILES := src/custard/entrypoints.txt pulse/src/custard-entrypoints.txt
CUSTARD_ENTRIES := --custard_entry FStarC.Main.main
CUSTARD_ENTRIES += $(patsubst %,--custard_entrypoints %,$(CUSTARD_ENTRYFILES))
```

**Title**: Custard Whole-Program Extraction Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space: Extraction Inputs"
        ROOTS["Compiler Roots<br/>FStarC.Main.fst"]
        ENTRIES["Entrypoints File<br/>src/custard/entrypoints.txt"]
        PLUGINS["Plugin Definitions<br/>ulib/FStar.Tactics.*"]
    end

    subgraph "Code Entity Space: Custard Extraction"
        CUSTARD["Custard Pipeline<br/>mk/fstar-12.mk"]
        CUI["Compiler Link Unit<br/>fstarc.cui"]
        ML_OUT["Extracted OCaml Source<br/>stage1/fstarc.ml/"]
    end

    ROOTS --> CUSTARD
    ENTRIES --> CUSTARD
    PLUGINS --> CUSTARD
    CUSTARD -->|"emits interface"| CUI
    CUSTARD -->|"emits code"| ML_OUT
```

Sources: [src/custard/entrypoints.txt:1-40](), [mk/fstar-12.mk:12-143]()

---

## Checked Files, Link Units, and Caching

Verification artifacts are cached to avoid redundant typechecking:
- **`.checked` / `.checked.lax` files**: Store typechecked ASTs and proof states for modules in `ulib/` and `src/`.
- **Link Units (`.cui`)**: Produced during Custard extraction [mk/stage.mk:85](), `fstarc.cui` serves as the interface against which out-of-tree plugins (like Pulse) are extracted and linked.
- **Include Path Resolution**: Managed via `fstar.include` files generated in installation directories, pointing F* to subdirectories like `ulib`, `ulib.checked`, `src`, and `src.checked` [mk/stage.mk:73-81]().

Sources: [mk/stage.mk:68-91](), [.gitignore:55-58]()

---

## Packaging, Distribution, and the Bump-Stage0 Workflow

### Source and Binary Packaging

Packages are produced using shell scripts invoked from top-level Makefile targets [mk/src_package_mk.mk:174-179]():
- **Binary Packages**: Built via [.scripts/bin-install.sh](), bundling binaries, shared libraries, and Z3 solver binaries.
- **Source Packages**: Built via [.scripts/src-install.sh](), bundling OCaml sources, dune files, makefiles (`mk/*.mk`), and a clean archive of `karamel/`.
- **Package Integrity Check**: [.scripts/src-install.sh:71-82]() verifies that all makefile includes (`include mk/*.mk`) are correctly bundled into the source distribution:

```bash
for f in "${PREFIX}"/mk/*.mk "${PREFIX}/Makefile"; do
  for inc in $(sed -n 's,^-\?include \(mk/[^ ]*\.mk\).*,\1,p' "$f"); do
    if ! [ -f "${PREFIX}/${inc}" ]; then
      MISSING="${MISSING} ${f} -> ${inc}"
    fi
  done
done
```

Sources: [.scripts/src-install.sh:46-82](), [mk/src_package_mk.mk:174-179]()

### Bump-Stage0 Workflow

When compiler changes break compatibility with the old stage 0 snapshot, maintainers execute a **bump-stage0** cycle:
1. Build a fully verified Stage 2 compiler (`make build`).
2. Copy the resulting binaries (`stage2/out/bin/fstar.exe`) and newly extracted OCaml files into the `stage0/` repository tree.
3. Update the stage 0 bootstrap snapshot tag and commit.
4. Verify that `stage0` successfully builds `stage1` cleanly.

Sources: [Makefile:59-88](), [.scripts/src-install.sh:1-40]()

---

# Page: IDE and Interactive Development

# IDE and Interactive Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_structures/Makefile](examples/data_structures/Makefile)
- [examples/dependencies/Makefile](examples/dependencies/Makefile)
- [examples/dependencies/Message.fst](examples/dependencies/Message.fst)
- [examples/dependencies/Test.fst](examples/dependencies/Test.fst)
- [examples/layeredeffects/extraction/Makefile](examples/layeredeffects/extraction/Makefile)
- [examples/native_tactics/.gitignore](examples/native_tactics/.gitignore)
- [examples/native_tactics/Canon.Test.fst](examples/native_tactics/Canon.Test.fst)
- [examples/native_tactics/Canon.fst](examples/native_tactics/Canon.fst)
- [examples/native_tactics/Makefile](examples/native_tactics/Makefile)
- [examples/native_tactics/Simple.Test.fst](examples/native_tactics/Simple.Test.fst)
- [examples/native_tactics/makeimp.sh](examples/native_tactics/makeimp.sh)
- [fsharp/.gitignore](fsharp/.gitignore)
- [mk/test.mk](mk/test.mk)
- [src/basic/FStarC.Find.fst](src/basic/FStarC.Find.fst)
- [src/basic/FStarC.Find.fsti](src/basic/FStarC.Find.fsti)
- [src/basic/FStarC.Options.fst](src/basic/FStarC.Options.fst)
- [src/basic/FStarC.Options.fsti](src/basic/FStarC.Options.fsti)
- [src/fstar/FStarC.CheckedFiles.fst](src/fstar/FStarC.CheckedFiles.fst)
- [src/fstar/FStarC.CheckedFiles.fsti](src/fstar/FStarC.CheckedFiles.fsti)
- [src/fstar/FStarC.Main.fst](src/fstar/FStarC.Main.fst)
- [src/fstar/FStarC.Universal.fst](src/fstar/FStarC.Universal.fst)
- [src/fstar/FStarC.Universal.fsti](src/fstar/FStarC.Universal.fsti)
- [src/interactive/FStarC.Interactive.CompletionTable.fst](src/interactive/FStarC.Interactive.CompletionTable.fst)
- [src/interactive/FStarC.Interactive.CompletionTable.fsti](src/interactive/FStarC.Interactive.CompletionTable.fsti)
- [src/interactive/FStarC.Interactive.Ide.Types.fst](src/interactive/FStarC.Interactive.Ide.Types.fst)
- [src/interactive/FStarC.Interactive.Ide.Types.fsti](src/interactive/FStarC.Interactive.Ide.Types.fsti)
- [src/interactive/FStarC.Interactive.Ide.fst](src/interactive/FStarC.Interactive.Ide.fst)
- [src/interactive/FStarC.Interactive.Incremental.fst](src/interactive/FStarC.Interactive.Incremental.fst)
- [src/interactive/FStarC.Interactive.Incremental.fsti](src/interactive/FStarC.Interactive.Incremental.fsti)
- [src/interactive/FStarC.Interactive.PushHelper.fst](src/interactive/FStarC.Interactive.PushHelper.fst)
- [src/interactive/FStarC.Interactive.PushHelper.fsti](src/interactive/FStarC.Interactive.PushHelper.fsti)
- [src/parser/FStarC.Parser.Dep.fst](src/parser/FStarC.Parser.Dep.fst)
- [src/parser/FStarC.Parser.Dep.fsti](src/parser/FStarC.Parser.Dep.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fsti](src/smtencoding/FStarC.SMTEncoding.Encode.fsti)
- [src/typechecker/FStarC.TypeChecker.Generalize.fst](src/typechecker/FStarC.TypeChecker.Generalize.fst)
- [tests/dune_hello/Makefile](tests/dune_hello/Makefile)
- [tests/ide/.gitignore](tests/ide/.gitignore)
- [tests/ide/Makefile](tests/ide/Makefile)
- [tests/ide/idewithoutfile.in](tests/ide/idewithoutfile.in)
- [tests/ide/test-incremental.py](tests/ide/test-incremental.py)
- [tests/incl/Makefile](tests/incl/Makefile)
- [tests/simple_hello/Makefile](tests/simple_hello/Makefile)
- [ulib/Prims.fst](ulib/Prims.fst)

</details>



## Purpose and Scope

This page documents F*'s interactive development infrastructure, covering the IDE mode, REPL-style state management, on-the-fly dependency loading (`fly-deps`), incremental type-checking, completion tables, editor integration, and the JSON-based interactive query protocol. This functionality is primarily implemented in `src/interactive` and tested via `tests/ide`.

For information on batch compilation and build pipelines, see [Build System and Bootstrap Process](#2.2). For general dependency analysis, see [Driver, Options, and Dependency Analysis](#4.1).

Sources: [src/interactive/FStarC.Interactive.Ide.fst:1-40](), [tests/ide/Makefile:1-18]()

---

## Architecture Overview

F* supports both batch compilation and an interactive mode (`--ide`). The interactive architecture manages a persistent REPL state, executing queries sent via a JSON protocol from editors like Emacs (`fstar-mode`) or VS Code.

```mermaid
graph TB
    subgraph "Editor Layer"
        Emacs["Emacs fstar-mode"]
        VSCode["VS Code Extension"]
    end
    
    subgraph "Interactive Protocol Layer"
        JsonHelper["FStarC.Interactive.JsonHelper"]
        Ide["FStarC.Interactive.Ide"]
    end
    
    subgraph "REPL State Management"
        ReplState["repl_state"]
        PushHelper["FStarC.Interactive.PushHelper"]
    end
    
    subgraph "Processing and Verification"
        Universal["FStarC.Universal.parse_frag"]
        Incremental["FStarC.Interactive.Incremental"]
        ParserDep["FStarC.Parser.Dep"]
        TcTerm["FStarC.TypeChecker.TcTerm"]
    end
    
    Emacs --> JsonHelper
    VSCode --> JsonHelper
    JsonHelper --> Ide
    Ide --> PushHelper
    PushHelper --> ReplState
    PushHelper --> Universal
    Universal --> Incremental
    Universal --> ParserDep
    Universal --> TcTerm
```

**Sources:** [src/interactive/FStarC.Interactive.Ide.fst:1-50](), [src/interactive/FStarC.Interactive.PushHelper.fst:1-30](), [src/fstar/FStarC.Universal.fst:120-165]()

---

## Entry Points and Initialization

### Command-Line Activation

Interactive mode is activated by passing the `--ide` flag to `fstar.exe`. The driver parses arguments via `FStarC.Main.process_args` and delegates to the interactive loop when `--ide` is enabled.

[src/fstar/FStarC.Main.fst:50-55]()

### REPL State Structure

The REPL maintains an interactive session state (`repl_state`) defined in `FStarC.Interactive.Ide.Types`. This state tracks:
- Current file position (`repl_line`, `repl_column`, `repl_fname`)
- Loaded dependency stack (`repl_deps_stack`)
- Current module name (`repl_curmod`)
- Active type-checking environment (`repl_env`)
- Symbol name events (`repl_names`) and language extensions (`repl_lang`)

Sources: [src/interactive/FStarC.Interactive.Ide.Types.fst:1-90](), [src/interactive/FStarC.Interactive.Ide.fst:80-125]()

---

## JSON-Based Interactive Protocol

Communication between editors and `fstar.exe --ide` uses a structured JSON request/response protocol over standard input and output streams.

### Core Protocol Queries

| Query Type | Purpose | Key Arguments |
|------------|---------|---------------|
| `"push"` | Type-check and advance over a code fragment | `code`, `line`, `column`, `kind` |
| `"pop"` | Roll back the last push operation | None |
| `"lookup"` | Query symbol type, location, or documentation | `symbol`, `line`, `column` |
| `"autocomplete"` | Retrieve completion candidates | `partial-symbol`, `context` |
| `"vfs-add"` | Update virtual file system contents | `filename`, `contents` |

Sources: [src/interactive/FStarC.Interactive.JsonHelper.fst:1-66](), [src/interactive/FStarC.Interactive.Ide.fst:200-350]()

---

## REPL State Management: Push and Pop

Interactive verification relies on transactional push and pop operations to manage type-checking scopes and backtracking.

### Push and Transaction Flow

```mermaid
graph TD
    Push["Query: push"] --> RunTrans["FStarC.Interactive.Ide.run_repl_transaction"]
    RunTrans --> BeginTrack["track_name_changes"]
    BeginTrack --> RunTask["run_repl_task"]
    RunTask --> CheckSuccess{Error Count == 0?}
    CheckSuccess -->|Yes| Commit["Commit Name Tracking & State"]
    CheckSuccess -->|No| Rollback["pop_repl / Rollback State"]
    Commit --> SuccessResp["JSON Success Response"]
    Rollback --> ErrorResp["JSON Error Response"]
```

The `run_repl_transaction` function wraps fragment execution, ensuring that if type-checking fails or must be rolled back, the environment and options stack return to their previous states.

Sources: [src/interactive/FStarC.Interactive.Ide.fst:99-125](), [src/interactive/FStarC.Interactive.PushHelper.fst:40-110]()

---

## Fragment Processing

Code fragments submitted through `"push"` queries are parsed and type-checked incrementally using `FStarC.Universal.parse_frag` and fragment typecheckers.

### Fragment Processing Pipeline

```mermaid
graph TD
    Frag["Code Fragment String"] --> ParseFrag["FStarC.Universal.parse_frag"]
    ParseFrag --> CheckAST{Fragment Kind}
    
    CheckAST -->|Top-Level Module| TcMod["FStarC.TypeChecker.Tc.tc_partial_modul"]
    CheckAST -->|Declarations| TcDecls["FStarC.TypeChecker.Tc.tc_more_partial_modul"]
    
    TcMod --> UpdateEnv["Update repl_env & Typechecker State"]
    TcDecls --> UpdateEnv
    UpdateEnv --> ReturnRes["Return (modul, env, lang_decls)"]
```

Fragments can be module declarations, individual definitions, or compiler directives (such as `#push-options` or `open`).

Sources: [src/fstar/FStarC.Universal.fst:150-200](), [src/interactive/FStarC.Interactive.PushHelper.fst:60-100]()

---

## Fly-Deps: On-the-Fly Dependency Loading

**Fly-deps** avoids the need to compute a full upfront dependency graph by loading dependent modules lazily as they are referenced during interactive type-checking.

### Fly-Deps Activation

Fly-deps is enabled via `--ext fly_deps` or internally by IDE mode defaults. The predicate `FStarC.Parser.Dep.fly_deps_enabled` determines whether lazy dependency scanning is active.

[src/parser/FStarC.Parser.Dep.fst:51-82]()

When active, files are parsed and checked on-demand using `.checked` caches managed by `FStarC.CheckedFiles.load_checked_file`.

Sources: [src/parser/FStarC.Parser.Dep.fst:44-82](), [src/fstar/FStarC.CheckedFiles.fst:149-184]()

---

## Incremental Type-Checking

F* supports incremental type-checking to speed up editing feedback loops. 

### AST Diffing and Rechecking

The module `FStarC.Interactive.Incremental` compares preceding and succeeding AST fragments (`diff_decl`) to determine if unchanged declarations can skip re-verification. If a fragment differs, type-checking picks up from the divergence point using `tc_one_fragment`.

Sources: [src/interactive/FStarC.Interactive.Incremental.fst:1-150]()

---

## Name Tracking and Completion

Autocompletion and symbol lookup depend on a name-tracking infrastructure that records symbols as they enter scope.

- **Name Events**: Recorded during type-checking via `track_name_changes` and `commit_name_tracking`.
- **Completion Tables**: Managed by `FStarC.Interactive.CompletionTable`, providing prefix-based lookup for editor autocomplete queries.

Sources: [src/interactive/FStarC.Interactive.CompletionTable.fst:1-100](), [src/interactive/FStarC.Interactive.Ide.fst:100-125]()

---

## Editor Integration

Editors interface with F* by spawning `fstar.exe --ide` as a background process.

- **Emacs (`fstar-mode`)**: The primary integration, providing keybindings (`C-c C-n`, `C-c C-u`, `C-c C-RET`) for advancing and retracting verification points.
- **Protocol Handlers**: JSON messages are serialized via `FStarC.Interactive.JsonHelper` and dispatched in `FStarC.Interactive.Ide`.

Sources: [src/interactive/FStarC.Interactive.Ide.fst:1-100](), [src/interactive/FStarC.Interactive.JsonHelper.fst:1-50]()

---

## Configuration and Options

Key options affecting interactive and IDE performance include:

| Option | Effect |
|--------|--------|--|
| `--ide` | Enables interactive JSON query protocol mode |
| `--ext fly_deps` | Enables on-the-fly lazy dependency loading |
| `--lax` | Disables SMT query verification for faster type-checking |
| `--cache_checked_modules` | Enables reading and writing `.checked` cache files |

Options can be dynamically modified during a session via `#push-options` and `#pop-options`, which push and pop states on the `FStarC.Options` history stack.

Sources: [src/basic/FStarC.Options.fst:66-164](), [src/basic/FStarC.Options.fsti:100-125]()

---

## Implementation File Map

| Subsystem Component | File Path |
|---------------------|-----------|
| Main IDE Loop & Dispatcher | `src/interactive/FStarC.Interactive.Ide.fst` |
| IDE Type Definitions | `src/interactive/FStarC.Interactive.Ide.Types.fst` |
| REPL Stack & Push Logic | `src/interactive/FStarC.Interactive.PushHelper.fst` |
| Incremental AST Diffing | `src/interactive/FStarC.Interactive.Incremental.fst` |
| JSON Protocol Helpers | `src/interactive/FStarC.Interactive.JsonHelper.fst` |
| Completion Tables | `src/interactive/FStarC.Interactive.CompletionTable.fst` |
| Universal Fragment Checker | `src/fstar/FStarC.Universal.fst` |
| Dependency & Fly-Deps Analysis | `src/parser/FStarC.Parser.Dep.fst` |

Sources: [src/interactive/], [src/fstar/FStarC.Universal.fst:1-50](), [src/parser/FStarC.Parser.Dep.fst:1-50]()

---

# Page: Core Language and Standard Library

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

# Page: Type System and Effects

# Type System and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/book/code/VecErased.fst](doc/book/code/VecErased.fst)
- [doc/book/code/VecErased.ml](doc/book/code/VecErased.ml)
- [examples/layeredeffects/DM4F.fst](examples/layeredeffects/DM4F.fst)
- [examples/layeredeffects/DM4F_layered.fst](examples/layeredeffects/DM4F_layered.fst)
- [examples/layeredeffects/DM4F_layered5.fst](examples/layeredeffects/DM4F_layered5.fst)
- [examples/layeredeffects/DijkstraStateMonad.fst](examples/layeredeffects/DijkstraStateMonad.fst)
- [examples/layeredeffects/GenericPartialDM4A.fst](examples/layeredeffects/GenericPartialDM4A.fst)
- [examples/layeredeffects/GenericTotalDM4A.fst](examples/layeredeffects/GenericTotalDM4A.fst)
- [examples/layeredeffects/ID1.fst](examples/layeredeffects/ID1.fst)
- [examples/layeredeffects/ID2.fst](examples/layeredeffects/ID2.fst)
- [examples/layeredeffects/ID3.fst](examples/layeredeffects/ID3.fst)
- [examples/layeredeffects/ID4.fst](examples/layeredeffects/ID4.fst)
- [examples/layeredeffects/ID5.fst](examples/layeredeffects/ID5.fst)
- [examples/layeredeffects/Locals.Effect.fst](examples/layeredeffects/Locals.Effect.fst)
- [examples/layeredeffects/Makefile](examples/layeredeffects/Makefile)
- [examples/layeredeffects/ND.fst](examples/layeredeffects/ND.fst)
- [examples/layeredeffects/Sec2.HIFC.fst](examples/layeredeffects/Sec2.HIFC.fst)
- [examples/tactics/Logic.fst](examples/tactics/Logic.fst)
- [examples/tactics/RewriteTactic.fst](examples/tactics/RewriteTactic.fst)
- [examples/tactics/Simplifier.fst](examples/tactics/Simplifier.fst)
- [examples/tactics/Tautology.fst](examples/tactics/Tautology.fst)
- [tests/micro-benchmarks/ClassicalSugar.fst](tests/micro-benchmarks/ClassicalSugar.fst)
- [tests/tactics/Raise.fst](tests/tactics/Raise.fst)
- [ulib/FStar.Algebra.Monoid.fst](ulib/FStar.Algebra.Monoid.fst)
- [ulib/FStar.Calc.fst](ulib/FStar.Calc.fst)
- [ulib/FStar.Calc.fsti](ulib/FStar.Calc.fsti)
- [ulib/FStar.Classical.Sugar.fst](ulib/FStar.Classical.Sugar.fst)
- [ulib/FStar.Classical.Sugar.fsti](ulib/FStar.Classical.Sugar.fsti)
- [ulib/FStar.Classical.fst](ulib/FStar.Classical.fst)
- [ulib/FStar.Classical.fsti](ulib/FStar.Classical.fsti)
- [ulib/FStar.Ghost.fst](ulib/FStar.Ghost.fst)
- [ulib/FStar.Ghost.fst.sketch](ulib/FStar.Ghost.fst.sketch)
- [ulib/FStar.Ghost.fsti](ulib/FStar.Ghost.fsti)
- [ulib/FStar.OrdSetProps.fst](ulib/FStar.OrdSetProps.fst)
- [ulib/FStar.Pervasives.fst](ulib/FStar.Pervasives.fst)
- [ulib/FStar.Pervasives.fsti](ulib/FStar.Pervasives.fsti)
- [ulib/FStar.Range.fsti](ulib/FStar.Range.fsti)
- [ulib/FStar.Reflection.Formula.fst](ulib/FStar.Reflection.Formula.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fst](ulib/FStar.ReflexiveTransitiveClosure.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fsti](ulib/FStar.ReflexiveTransitiveClosure.fsti)
- [ulib/FStar.Tactics.Derived.fst](ulib/FStar.Tactics.Derived.fst)
- [ulib/FStar.Tactics.Effect.fst](ulib/FStar.Tactics.Effect.fst)
- [ulib/FStar.Tactics.Effect.fsti](ulib/FStar.Tactics.Effect.fsti)
- [ulib/FStar.Tactics.Logic.fst](ulib/FStar.Tactics.Logic.fst)
- [ulib/FStar.Tactics.PatternMatching.fst](ulib/FStar.Tactics.PatternMatching.fst)
- [ulib/FStar.Tactics.Simplifier.fst](ulib/FStar.Tactics.Simplifier.fst)
- [ulib/FStar.Tactics.Util.fst](ulib/FStar.Tactics.Util.fst)

</details>



This document covers F*'s foundational type system and effects architecture, focusing on the core effect definitions (`PURE`, `DIV`, `EXN`, `TAC`, `GHOST`), weakest precondition transformers, effect lifting mechanisms, layered effects (Dijkstra Monads for Free / DM4F), standard library infrastructure in `Prims` and `FStar.Pervasives`, and classical reasoning supported by squash types and `FStar.Classical`.

## Core Effects Hierarchy

F* organizes computational effects in a hierarchy built on weakest precondition transformers. The `FStar.Pervasives` and `Prims` modules define fundamental effects that extend basic pure computations.

### Effect Architecture

```mermaid
graph TD
    "PURE"["PURE<br/>(from Prims)<br/>Terminating pure computations"]
    "DIV"["DIV<br/>Divergent computations<br/>Partial correctness"]
    "EXN"["EXN<br/>Exception-raising computations<br/>result type with V/E/Err"]
    "TAC"["TAC<br/>Tactic effect<br/>(ulib/FStar.Tactics.Effect.fsti)"]
    "GHOST"["GHOST<br/>Computationally irrelevant<br/>(ulib/FStar.Ghost.fsti)"]
    
    "PURE" --> "DIV"
    "DIV" --> "EXN"
    "DIV" --> "TAC"
    
    subgraph "Effect Abbreviations"
        "Div"["Div<br/>Hoare-style DIV"]
        "Dv"["Dv<br/>Trivial DIV"]
        "Tac"["Tac<br/>Tactic execution"]
    end
    
    "DIV" --> "Div"
    "DIV" --> "Dv"
    "TAC" --> "Tac"
```

Sources: [ulib/FStar.Pervasives.fsti:240-267](), [ulib/FStar.Tactics.Effect.fsti:45-53]()

### Core Effect Definitions and Code Entities

The following diagram maps high-level effect concepts to their specific code entities in the F* standard library.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PrimsModule["Prims<br/>Primitive Effect PURE"]
        PervasivesModule["FStar.Pervasives<br/>DIV, EXN, Lemma"]
        TacticsEffectModule["FStar.Tactics.Effect<br/>TAC effect & tac_repr"]
        GhostModule["FStar.Ghost<br/>erased type & hide/reveal"]
    end
    
    subgraph "Concept Space"
        PureConcept["Pure Computations"]
        EffectAbbrevs["Effect Abbreviations (Lemma, Div)"]
        MetaTactics["Metaprogramming & Proof Tactics"]
        EraseConcept["Erasure & Ghost State"]
    end
    
    PureConcept --> PrimsModule
    EffectAbbrevs --> PervasivesModule
    MetaTactics --> TacticsEffectModule
    EraseConcept --> GhostModule
```

Sources: [ulib/FStar.Pervasives.fsti:16-115](), [ulib/FStar.Tactics.Effect.fsti:27-53](), [ulib/FStar.Ghost.fsti:17-61]()

## Weakest Precondition System and Effect Lifting

F* uses a weakest precondition (WP) calculus where each effect is defined by WP combinators that transform postconditions into preconditions. Sub-effects and lifting rules define how computations of one effect can be used where another effect is expected.

### Effect Lifting and Interleaving

As defined in `FStar.Tactics.Effect`, the `TAC` effect has explicit lifts defined from `Div` and `NDET` to support reification and tactic execution during typechecking:

```mermaid
graph TD
    subgraph "Lift Sources"
        DivEffect["Div effect<br/>(ulib/FStar.Pervasives.fsti)"]
        NdetEffect["NDET effect<br/>(ulib/FStar.Tactics.Effect.fsti)"]
    end
    
    subgraph "Lift Target"
        TacEffect["TAC effect<br/>(FStar.Tactics.Effect.TAC)"]
    end
    
    DivEffect -->|"sub_effect Div ~> TAC"| TacEffect
    NdetEffect -->|"lift_ndet_tac"| TacEffect
```

Sources: [ulib/FStar.Tactics.Effect.fsti:81-86]()

## Layered Effects (DM4F)

F* supports user-defined effects via Dijkstra Monads for Free (DM4F). Layered effects allow developers to specify custom effect monads (such as state monads, nondeterminism, or custom transactional heaps) without modifying the core compiler.

### Layered Effects Architecture

```mermaid
graph TD
    subgraph "Layered Effects Framework"
        DM4F_Core["DM4F Monad Generation<br/>(examples/layeredeffects/)"]
        StateMonad["Dijkstra State Monad<br/>(examples/layeredeffects/DijkstraStateMonad.fst)"]
        CustomEffects["Custom Effect Instances<br/>(ID1.fst - ID5.fst)"]
    end
    
    DM4F_Core --> StateMonad
    StateMonad --> CustomEffects
```

Sources: [examples/layeredeffects/Makefile:1-10](), [examples/layeredeffects/DijkstraStateMonad.fst:1-30]()

## Prims and FStar.Pervasives Standard Infrastructure

Every F* module implicitly opens `FStar.Pervasives`, which relies on `Prims`. These modules supply primitive types (`unit`, `bool`, `int`, `list`), effect definitions, and core proof control directives.

### Pervasives Utilities and Directives

- **Normalization Control**: Functions like `normalize_term`, `normalize`, `norm`, and `assert_norm` govern how the F* normalizer evaluates terms during verification [ulib/FStar.Pervasives.fsti:154-184]().
- **Inversion Control**: Primitives like `inversion`, `allow_inversion`, and `invertOption` control pattern matching exhaustiveness and case analysis on inductive types [ulib/FStar.Pervasives.fsti:400]().
- **SMT Triggers**: `pattern`, `smt_pat`, and `smt_pat_or` map to concrete syntax `SMTPat` and `SMTPatOr` for guiding SMT quantifiers [ulib/FStar.Pervasives.fsti:58-74]().

Sources: [ulib/FStar.Pervasives.fsti:23-184]()

## Classical Reasoning and Squash Types

F* is constructively based, but classical reasoning principles (such as excluded middle and choice) are available via `FStar.Classical` and squash types.

### Squash Types and Erasure

Squash types (`squash p`) propositionalize a type `p`, erasing computational content while retaining logical validity. Similarly, `FStar.Ghost.erased` provides computationally irrelevant values via `hide` and `reveal`:

```mermaid
graph TD
    subgraph "Classical & Ghost Infrastructure"
        ClassicalModule["FStar.Classical<br/>(ulib/FStar.Classical.fst)"]
        GhostModule["FStar.Ghost<br/>(ulib/FStar.Ghost.fsti)"]
    end
    
    subgraph "Logical Operations"
        ExcludedMiddle["excluded_middle (p: prop)"]
        ForallIntro["forall_intro / exists_intro"]
        ErasedVal["erased a (hide / reveal)"]
    end
    
    ClassicalModule --> ExcludedMiddle
    ClassicalModule --> ForallIntro
    GhostModule --> ErasedVal
```

Sources: [ulib/FStar.Classical.fst:115-115](), [ulib/FStar.Ghost.fsti:47-61]()

---

# Page: Mathematical Foundations

# Mathematical Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scripts/FStar.IntN.fstip](.scripts/FStar.IntN.fstip)
- [.scripts/FStar.UIntN.fstip](.scripts/FStar.UIntN.fstip)
- [tests/extraction/Division.fst](tests/extraction/Division.fst)
- [tests/ide/emacs/FlyDepsUncheckedDeps.fst](tests/ide/emacs/FlyDepsUncheckedDeps.fst)
- [tests/ide/emacs/fd.clean-unload-unchecked.in](tests/ide/emacs/fd.clean-unload-unchecked.in)
- [tests/micro-benchmarks/FirstProofs.fst](tests/micro-benchmarks/FirstProofs.fst)
- [tests/micro-benchmarks/Test.ConstantTime.Integers.fst](tests/micro-benchmarks/Test.ConstantTime.Integers.fst)
- [tests/micro-benchmarks/Test.ConstantTimeIntegers.fst](tests/micro-benchmarks/Test.ConstantTimeIntegers.fst)
- [tests/micro-benchmarks/Test.Real.fst](tests/micro-benchmarks/Test.Real.fst)
- [tests/micro-benchmarks/Test.Sqrt.fst](tests/micro-benchmarks/Test.Sqrt.fst)
- [tests/micro-benchmarks/TestWellFoundedRecursion.fst](tests/micro-benchmarks/TestWellFoundedRecursion.fst)
- [ulib/FStar.Algebra.CommMonoid.Fold.Nested.fsti](ulib/FStar.Algebra.CommMonoid.Fold.Nested.fsti)
- [ulib/FStar.Algebra.CommMonoid.Fold.fst](ulib/FStar.Algebra.CommMonoid.Fold.fst)
- [ulib/FStar.Algebra.CommMonoid.Fold.fsti](ulib/FStar.Algebra.CommMonoid.Fold.fsti)
- [ulib/FStar.BitVector.fst](ulib/FStar.BitVector.fst)
- [ulib/FStar.BitVector.fsti](ulib/FStar.BitVector.fsti)
- [ulib/FStar.Endianness.fst](ulib/FStar.Endianness.fst)
- [ulib/FStar.Endianness.fsti](ulib/FStar.Endianness.fsti)
- [ulib/FStar.IFC.fst](ulib/FStar.IFC.fst)
- [ulib/FStar.IFC.fsti](ulib/FStar.IFC.fsti)
- [ulib/FStar.IndefiniteDescription.fst](ulib/FStar.IndefiniteDescription.fst)
- [ulib/FStar.IndefiniteDescription.fsti](ulib/FStar.IndefiniteDescription.fsti)
- [ulib/FStar.Int.fst](ulib/FStar.Int.fst)
- [ulib/FStar.Int.fsti](ulib/FStar.Int.fsti)
- [ulib/FStar.Int128.fst](ulib/FStar.Int128.fst)
- [ulib/FStar.Int128.fsti](ulib/FStar.Int128.fsti)
- [ulib/FStar.Int16.fst](ulib/FStar.Int16.fst)
- [ulib/FStar.Int16.fsti](ulib/FStar.Int16.fsti)
- [ulib/FStar.Int32.fst](ulib/FStar.Int32.fst)
- [ulib/FStar.Int32.fsti](ulib/FStar.Int32.fsti)
- [ulib/FStar.Int64.fst](ulib/FStar.Int64.fst)
- [ulib/FStar.Int64.fsti](ulib/FStar.Int64.fsti)
- [ulib/FStar.Int8.fst](ulib/FStar.Int8.fst)
- [ulib/FStar.Int8.fsti](ulib/FStar.Int8.fsti)
- [ulib/FStar.IntegerIntervals.fst](ulib/FStar.IntegerIntervals.fst)
- [ulib/FStar.Integers.fst](ulib/FStar.Integers.fst)
- [ulib/FStar.LexicographicOrdering.fst](ulib/FStar.LexicographicOrdering.fst)
- [ulib/FStar.LexicographicOrdering.fsti](ulib/FStar.LexicographicOrdering.fsti)
- [ulib/FStar.Math.Lemmas.fst](ulib/FStar.Math.Lemmas.fst)
- [ulib/FStar.Math.Lib.fst](ulib/FStar.Math.Lib.fst)
- [ulib/FStar.Math.Sqrt.fst](ulib/FStar.Math.Sqrt.fst)
- [ulib/FStar.Math.Sqrt.fsti](ulib/FStar.Math.Sqrt.fsti)
- [ulib/FStar.Matrix.fst](ulib/FStar.Matrix.fst)
- [ulib/FStar.Matrix.fsti](ulib/FStar.Matrix.fsti)
- [ulib/FStar.PCM.fst](ulib/FStar.PCM.fst)
- [ulib/FStar.PartialMap.fst](ulib/FStar.PartialMap.fst)
- [ulib/FStar.PartialMap.fsti](ulib/FStar.PartialMap.fsti)
- [ulib/FStar.PtrdiffT.fst](ulib/FStar.PtrdiffT.fst)
- [ulib/FStar.PtrdiffT.fsti](ulib/FStar.PtrdiffT.fsti)
- [ulib/FStar.Rational.Gcd.fst](ulib/FStar.Rational.Gcd.fst)
- [ulib/FStar.Rational.fst](ulib/FStar.Rational.fst)
- [ulib/FStar.Rational.fsti](ulib/FStar.Rational.fsti)
- [ulib/FStar.Real.Dedekind.Add.fst](ulib/FStar.Real.Dedekind.Add.fst)
- [ulib/FStar.Real.Dedekind.Base.fst](ulib/FStar.Real.Dedekind.Base.fst)
- [ulib/FStar.Real.Dedekind.Mul.fst](ulib/FStar.Real.Dedekind.Mul.fst)
- [ulib/FStar.Real.Dedekind.Sup.fst](ulib/FStar.Real.Dedekind.Sup.fst)
- [ulib/FStar.Real.Dedekind.fst](ulib/FStar.Real.Dedekind.fst)
- [ulib/FStar.Real.Dedekind.fsti](ulib/FStar.Real.Dedekind.fsti)
- [ulib/FStar.Real.fst](ulib/FStar.Real.fst)
- [ulib/FStar.Real.fsti](ulib/FStar.Real.fsti)
- [ulib/FStar.Seq.Equiv.fst](ulib/FStar.Seq.Equiv.fst)
- [ulib/FStar.Seq.Equiv.fsti](ulib/FStar.Seq.Equiv.fsti)
- [ulib/FStar.Seq.Permutation.fst](ulib/FStar.Seq.Permutation.fst)
- [ulib/FStar.Seq.Permutation.fsti](ulib/FStar.Seq.Permutation.fsti)
- [ulib/FStar.SizeT.fst](ulib/FStar.SizeT.fst)
- [ulib/FStar.SizeT.fsti](ulib/FStar.SizeT.fsti)
- [ulib/FStar.UInt.fst](ulib/FStar.UInt.fst)
- [ulib/FStar.UInt.fsti](ulib/FStar.UInt.fsti)
- [ulib/FStar.UInt128.fst](ulib/FStar.UInt128.fst)
- [ulib/FStar.UInt128.fsti](ulib/FStar.UInt128.fsti)
- [ulib/FStar.UInt16.fst](ulib/FStar.UInt16.fst)
- [ulib/FStar.UInt16.fsti](ulib/FStar.UInt16.fsti)
- [ulib/FStar.UInt32.fst](ulib/FStar.UInt32.fst)
- [ulib/FStar.UInt32.fsti](ulib/FStar.UInt32.fsti)
- [ulib/FStar.UInt64.fst](ulib/FStar.UInt64.fst)
- [ulib/FStar.UInt64.fsti](ulib/FStar.UInt64.fsti)
- [ulib/FStar.UInt8.fst](ulib/FStar.UInt8.fst)
- [ulib/FStar.UInt8.fsti](ulib/FStar.UInt8.fsti)
- [ulib/FStar.WellFounded.Util.fst](ulib/FStar.WellFounded.Util.fst)
- [ulib/FStar.WellFounded.Util.fsti](ulib/FStar.WellFounded.Util.fsti)
- [ulib/FStar.WellFounded.fst](ulib/FStar.WellFounded.fst)
- [ulib/FStar.WellFoundedRelation.fst](ulib/FStar.WellFoundedRelation.fst)
- [ulib/FStar.WellFoundedRelation.fsti](ulib/FStar.WellFoundedRelation.fsti)
- [ulib/experimental/FStar.ConstantTime.Integers.fst](ulib/experimental/FStar.ConstantTime.Integers.fst)
- [ulib/experimental/FStar.ConstantTime.Integers.fsti](ulib/experimental/FStar.ConstantTime.Integers.fsti)
- [ulib/ml/app/ints/FStar_Ints.ml.body](ulib/ml/app/ints/FStar_Ints.ml.body)

</details>



F*'s mathematical foundations provide a comprehensive framework for reasoning about arithmetic, fixed-width machine integers, bit vectors, endianness, real numbers, well-founded recursion, matrices, and monoid algebra in verified programs. This system enables precise specification and verification of low-level computational operations while maintaining rigorous mathematical guarantees.

For information about the core type system and effects that build upon these foundations, see [Type System and Effects](#3.1). For buffer operations and memory reasoning that rely on these mathematical primitives, see [Domain-Specific Tactics](#5.3).

## Core Mathematical Framework

F*'s mathematical foundations are built around several key modules that work together to provide a complete computational arithmetic system:

```mermaid
graph TD
    subgraph "CoreMathematicalModules"
        FStar_Math_Lemmas["FStar.Math.Lemmas"]
        FStar_Math_Lib["FStar.Math.Lib"]
        POW2["pow2 operations"]
    end
    
    subgraph "IntegerTypeSystem"
        FStar_UInt["FStar.UInt"]
        FStar_Int["FStar.Int"]
        FStar_BitVector["FStar.BitVector"]
        FStar_SizeT["FStar.SizeT"]
    end
    
    subgraph "AdvancedFoundations"
        FStar_Real["FStar.Real"]
        FStar_Matrix["FStar.Matrix"]
        FStar_WellFounded["FStar.WellFounded"]
    end
    
    FStar_Math_Lemmas --> FStar_UInt
    FStar_Math_Lemmas --> FStar_Int
    FStar_Math_Lib --> FStar_UInt
    FStar_Math_Lib --> FStar_SizeT
    POW2 --> FStar_UInt
    FStar_BitVector --> FStar_UInt
    FStar_Matrix --> FStar_Algebra_CommMonoid_Fold["FStar.Algebra.CommMonoid.Fold"]
```

Sources: [ulib/FStar.Math.Lemmas.fst:1-242](), [ulib/FStar.UInt.fst:1-650](), [ulib/FStar.Int.fst:1-189](), [ulib/FStar.SizeT.fsti:1-212](), [ulib/FStar.Matrix.fst:1-148]()

## Fundamental Arithmetic Lemmas

The `FStar.Math.Lemmas` module provides foundational mathematical properties underpinning all arithmetic reasoning in F*. These lemmas establish core algebraic laws and guide the SMT solver during verification.

### Core Algebraic Properties

| Property | Function | Description |
|----------|----------|-------------|
| Commutativity | `swap_mul`, `swap_add_plus_minus` | Multiplication and addition order independence |
| Associativity | `paren_mul_left`, `paren_add_left` | Grouping independence in operations |
| Distributivity | `distributivity_add_left`, `distributivity_sub_left` | Distribution of multiplication over addition/subtraction |
| Identity Elements | `add_zero_left_is_same`, `mul_one_left_is_same` | Zero and one as neutral elements |

Sources: [ulib/FStar.Math.Lemmas.fst:23-145]()

## Fixed-Width Machine Integers and Unified Types

F* provides signed and unsigned fixed-width machine integer modules (`FStar.UInt8`, `FStar.UInt16`, `FStar.UInt32`, `FStar.UInt64`, `FStar.UInt128`, and their signed counterparts), alongside `FStar.SizeT` and the polymorphic `FStar.Integers` abstraction layer.

```mermaid
graph TD
    subgraph "UnifiedIntegerInterface"
        FStar_Integers["FStar.Integers"]
        int_t["int_t sw"]
        within_bounds["within_bounds sw x"]
    end
    
    subgraph "ConcreteWidthModules"
        FStar_UInt8["FStar.UInt8"]
        FStar_UInt32["FStar.UInt32"]
        FStar_UInt128["FStar.UInt128"]
        FStar_SizeT["FStar.SizeT"]
    end
    
    FStar_Integers --> int_t
    int_t --> FStar_UInt8
    int_t --> FStar_UInt32
    int_t --> FStar_UInt128
    FStar_SizeT --> FStar_UInt64
```

### SizeT Model
`FStar.SizeT` models platform-dependent size types (`size_t` in C) with guarantees on bit-width bounds (`fits x`, `fits_u32`, `fits_u64`) [ulib/FStar.SizeT.fsti:1-212](), [ulib/FStar.SizeT.fst:1-92]().

Sources: [ulib/FStar.Integers.fst:1-236](), [ulib/FStar.SizeT.fsti:1-212](), [ulib/FStar.SizeT.fst:1-92](), [ulib/FStar.UInt128.fst:1-191]()

## Bit Vectors and Endianness

Bit-level reasoning is facilitated by `FStar.BitVector` and `FStar.Endianness`, linking integer values to boolean sequences via conversion primitives like `to_vec` and `from_vec` [ulib/FStar.UInt.fst:63-120](). Endianness conversion functions handle byte serialization layouts.

Sources: [ulib/FStar.BitVector.fst:1-119](), [ulib/FStar.UInt.fst:63-120](), [ulib/FStar.Endianness.fst:1-100]()

## Reals, Rationals, and Completeness

`FStar.Real` provides a logical model of real numbers mapped to Z3's real theory, constructed formally via Dedekind cuts over `FStar.Rational` [ulib/FStar.Real.fsti:1-102](). It exposes least upper bound (`lub`) completeness and Archimedean properties.

Sources: [ulib/FStar.Real.fsti:1-102]()

## Well-Founded Recursion and Relations

`FStar.WellFounded` and `FStar.WellFoundedRelation` provide infrastructure for proving termination of recursive functions over arbitrary well-founded orders and lexicographic orderings (`FStar.LexicographicOrdering`).

Sources: [ulib/FStar.WellFounded.fst:1-100](), [ulib/FStar.WellFoundedRelation.fsti:1-50]()

## Matrices and Commutative Monoid Algebra

`FStar.Matrix` defines multi-dimensional matrices using flat sequences (`SB.seq c`) alongside transposition algorithms and fold operations parameterized by commutative monoids (`FStar.Algebra.CommMonoid.Fold`) [ulib/FStar.Matrix.fst:1-148]().

```mermaid
graph TD
    subgraph "MatrixAlgebra"
        FStar_Matrix["FStar.Matrix"]
        matrix["matrix c m n"]
        foldm["foldm cm mx"]
    end
    
    subgraph "CommutativeMonoidSupport"
        FStar_Algebra_CommMonoid_Fold["FStar.Algebra.CommMonoid.Fold"]
        FStar_Algebra_CommMonoid_Equiv["FStar.Algebra.CommMonoid.Equiv"]
        FStar_Seq_Permutation["FStar.Seq.Permutation"]
    end
    
    FStar_Matrix --> foldm
    foldm --> FStar_Algebra_CommMonoid_Fold
    FStar_Algebra_CommMonoid_Fold --> FStar_Algebra_CommMonoid_Equiv
    FStar_Matrix --> FStar_Seq_Permutation
```

Sources: [ulib/FStar.Matrix.fst:1-148](), [ulib/FStar.Algebra.CommMonoid.Fold.fst:1-100](), [ulib/FStar.Seq.Permutation.fst:1-182]()

---

# Page: Data Structures and Collections

# Data Structures and Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/algorithms/IntervalIntersect.fst](examples/algorithms/IntervalIntersect.fst)
- [examples/algorithms/Makefile](examples/algorithms/Makefile)
- [examples/paradoxes/PropositionalExtensionalityInconsistent.fst](examples/paradoxes/PropositionalExtensionalityInconsistent.fst)
- [examples/printf/Makefile](examples/printf/Makefile)
- [examples/printf/SimplePrintf.fst](examples/printf/SimplePrintf.fst)
- [pulse/test/MachineIntLiteral.fst](pulse/test/MachineIntLiteral.fst)
- [src/typechecker/FStarC.TypeChecker.Primops.Base.fst](src/typechecker/FStarC.TypeChecker.Primops.Base.fst)
- [src/typechecker/FStarC.TypeChecker.Primops.Base.fsti](src/typechecker/FStarC.TypeChecker.Primops.Base.fsti)
- [src/typechecker/FStarC.TypeChecker.Primops.MachineInts.fst](src/typechecker/FStarC.TypeChecker.Primops.MachineInts.fst)
- [src/typechecker/FStarC.TypeChecker.Primops.MachineInts.fsti](src/typechecker/FStarC.TypeChecker.Primops.MachineInts.fsti)
- [src/typechecker/FStarC.TypeChecker.Primops.fst](src/typechecker/FStarC.TypeChecker.Primops.fst)
- [tests/bug-reports/closed/Bug749.fst](tests/bug-reports/closed/Bug749.fst)
- [tests/extraction/Micro.fst](tests/extraction/Micro.fst)
- [tests/micro-benchmarks/MachineIntSize.fst](tests/micro-benchmarks/MachineIntSize.fst)
- [tests/micro-benchmarks/NormVsSMT.fst](tests/micro-benchmarks/NormVsSMT.fst)
- [ulib/FStar.Bytes.fsti](ulib/FStar.Bytes.fsti)
- [ulib/FStar.Char.fsti](ulib/FStar.Char.fsti)
- [ulib/FStar.Date.fsti](ulib/FStar.Date.fsti)
- [ulib/FStar.DependentMap.fst](ulib/FStar.DependentMap.fst)
- [ulib/FStar.DependentMap.fsti](ulib/FStar.DependentMap.fsti)
- [ulib/FStar.Dyn.fsti](ulib/FStar.Dyn.fsti)
- [ulib/FStar.Error.fst](ulib/FStar.Error.fst)
- [ulib/FStar.Exn.fst](ulib/FStar.Exn.fst)
- [ulib/FStar.Fin.fst](ulib/FStar.Fin.fst)
- [ulib/FStar.Fin.fsti](ulib/FStar.Fin.fsti)
- [ulib/FStar.FunctionalExtensionality.fst](ulib/FStar.FunctionalExtensionality.fst)
- [ulib/FStar.FunctionalExtensionality.fsti](ulib/FStar.FunctionalExtensionality.fsti)
- [ulib/FStar.GSet.fst](ulib/FStar.GSet.fst)
- [ulib/FStar.GSet.fsti](ulib/FStar.GSet.fsti)
- [ulib/FStar.GhostSet.fst](ulib/FStar.GhostSet.fst)
- [ulib/FStar.GhostSet.fsti](ulib/FStar.GhostSet.fsti)
- [ulib/FStar.List.Pure.Base.fst](ulib/FStar.List.Pure.Base.fst)
- [ulib/FStar.List.Pure.Properties.fst](ulib/FStar.List.Pure.Properties.fst)
- [ulib/FStar.List.Pure.fst](ulib/FStar.List.Pure.fst)
- [ulib/FStar.List.Tot.Base.fst](ulib/FStar.List.Tot.Base.fst)
- [ulib/FStar.List.Tot.Properties.fst](ulib/FStar.List.Tot.Properties.fst)
- [ulib/FStar.List.Tot.fst](ulib/FStar.List.Tot.fst)
- [ulib/FStar.List.fst](ulib/FStar.List.fst)
- [ulib/FStar.Map.fst](ulib/FStar.Map.fst)
- [ulib/FStar.Map.fsti](ulib/FStar.Map.fsti)
- [ulib/FStar.OrdMap.fst](ulib/FStar.OrdMap.fst)
- [ulib/FStar.OrdMap.fsti](ulib/FStar.OrdMap.fsti)
- [ulib/FStar.OrdMapProps.fst](ulib/FStar.OrdMapProps.fst)
- [ulib/FStar.OrdSet.fsti](ulib/FStar.OrdSet.fsti)
- [ulib/FStar.PredicateExtensionality.fst](ulib/FStar.PredicateExtensionality.fst)
- [ulib/FStar.PropositionalExtensionality.fst](ulib/FStar.PropositionalExtensionality.fst)
- [ulib/FStar.Seq.Base.fst](ulib/FStar.Seq.Base.fst)
- [ulib/FStar.Seq.Base.fsti](ulib/FStar.Seq.Base.fsti)
- [ulib/FStar.Seq.Properties.fst](ulib/FStar.Seq.Properties.fst)
- [ulib/FStar.Seq.Properties.fsti](ulib/FStar.Seq.Properties.fsti)
- [ulib/FStar.Seq.fst](ulib/FStar.Seq.fst)
- [ulib/FStar.Set.fst](ulib/FStar.Set.fst)
- [ulib/FStar.Set.fsti](ulib/FStar.Set.fsti)
- [ulib/FStar.String-ocaml.fst](ulib/FStar.String-ocaml.fst)
- [ulib/FStar.String.fsti](ulib/FStar.String.fsti)
- [ulib/FStar.TSet.fst](ulib/FStar.TSet.fst)
- [ulib/FStar.TSet.fsti](ulib/FStar.TSet.fsti)
- [ulib/FStar.Vector.Base.fst](ulib/FStar.Vector.Base.fst)
- [ulib/FStar.Vector.Base.fsti](ulib/FStar.Vector.Base.fsti)
- [ulib/FStar.Vector.Properties.fst](ulib/FStar.Vector.Properties.fst)
- [ulib/FStar.Vector.fst](ulib/FStar.Vector.fst)

</details>



This page details F*'s standard library support for pure and total data structures and collections located under `ulib/`. It covers total lists (`FStar.List.Tot`), logical sequences (`FStar.Seq`), computational and propositional sets (`FStar.Set`, `FStar.TSet`), maps (`FStar.Map`, `FStar.OrdMap`, `FStar.DependentMap`), strings, characters, and bytes (`FStar.String`, `FStar.Char`, `FStar.Bytes`), as well as finite types (`FStar.Fin`) and extensionality axioms (`FStar.FunctionalExtensionality`, `FStar.PropositionalExtensionality`).

---

## 1. Pure and Total Lists (`FStar.List.Tot`)

F* provides total list operations designed for use in both executable code and logical specifications. The core module `FStar.List.Tot.Base` defines fundamental structural operations, while `FStar.List.Tot.Properties` and `FStar.List.Pure.Properties` establish equational and inductive properties.

### Key Operations and Implementation
- **Base Accessors:** `isEmpty` checks for empty lists `[ulib/FStar.List.Tot.Base.fsti:31-34]()`. `hd` and `tail` (or `tl`) safely extract heads and tails requiring non-emptiness at type-checking time via refinement types `l:list 'a {Cons? l}` `[ulib/FStar.List.Tot.Base.fsti:38-53]()`.
- **Length & Indexing:** `length` computes the number of elements, extracted as a tail-recursive function `length_acc` running in constant stack space `[ulib/FStar.List.Tot.Base.fsti:74-87]`. `nth` returns an `option 'a` `[ulib/FStar.List.Tot.Base.fsti:97-100]`, while `index` requires `i < length l` at type-checking time to return a direct value `[ulib/FStar.List.Tot.Base.fsti:105-110]()`.
- **Combinators:** `map`, `append` (with notation `@`) `[ulib/FStar.List.Tot.Base.fsti:134-140]()`, `rev`, `flatten`, and `count` on `eqtypes` `[ulib/FStar.List.Tot.Base.fsti:115-161]()`.

```mermaid
title "List Subsystem Entity Bridge"
graph TD
    A["FStar.List.Tot.Base"] -->|Implements| B["list 'a Datatype"]
    B -->|Provides| C["isEmpty, hd, tail, length"]
    B -->|Provides| D["map, append(@), rev, flatten"]
    E["FStar.List.Tot.Properties"] -->|Proves Lemmas| C
    E -->|Proves Lemmas| D
    F["FStar.List.Pure.Properties"] -->|Provides| G["splitAt & split3 Lemmas"]
    G -->|Relies on| E
```
Sources: `ulib/FStar.List.Tot.Base.fst`, `ulib/FStar.List.Tot.Properties.fst`, `ulib/FStar.List.Pure.Properties.fst`

### Key Properties and Lemmas
- **Membership Equivalence:** `mem_memP` bridges decidable equality membership (`mem`) and propositional membership (`memP`) `[ulib/FStar.List.Tot.Properties.fst:31-36]()`.
- **Injectivity of Append:** `append_injective` proves that if two appends equal under compatible length constraints, their components are equal `[ulib/FStar.List.Tot.Properties.fst:217-223]()`.
- **Splitting:** `FStar.List.Pure.Properties` provides `splitAt` and `split3` utilities along with lemmas such as `lemma_splitAt_append` and `lemma_append_splitAt` `[ulib/FStar.List.Pure.Properties.fst:74-95]()`.

Sources: `ulib/FStar.List.Tot.Base.fst`, `ulib/FStar.List.Tot.Properties.fst`, `ulib/FStar.List.Pure.Properties.fst`

---

## 2. Logical Sequences and Permutations (`FStar.Seq`)

`FStar.Seq` defines a logical theory of sequences indexed by natural numbers in `[0, n)`. Unlike lists, sequences are abstractly represented via a wrapper around lists `[ulib/FStar.Seq.Base.fst:23-24]()`.

### Data Structure Definition
```fstar
type seq (a:Type u#a) :Type u#a =
  | MkSeq: l:list a -> seq a
```
`[ulib/FStar.Seq.Base.fst:23-24]()`

### Core Operations and Lemmas
- **Construction & Access:** `length`, `index`, `create`, `init`, `empty` `[ulib/FStar.Seq.Base.fst:26-66]()`.
- **Updates & Slicing:** `upd` creates a sequence with an updated element at index `n` `[ulib/FStar.Seq.Base.fst:70-75]()`; `slice` extracts a sub-sequence bounded by indices `i` and `j` `[ulib/FStar.Seq.Base.fst:79-86]()`.
- **Sequence Properties:** `FStar.Seq.Properties` provides equality and index lemmas. `lemma_append_inj` establishes the injectivity of sequence concatenation `[ulib/FStar.Seq.Properties.fst:34-38]()`, and `lemma_index_upd1` / `lemma_index_upd2` govern updates `[ulib/FStar.Seq.Base.fst:134-160]()`.

```mermaid
title "Sequence Theory Architecture"
graph TD
    A["FStar.Seq.Base"] -->|Wraps| B["list 'a"]
    A -->|Defines| C["seq a Type"]
    C -->|Operations| D["index, upd, slice, append"]
    E["FStar.Seq.Properties"] -->|Validates| D
    E -->|Proves| F["lemma_append_inj & Permutation Lemmas"]
```
Sources: `ulib/FStar.Seq.Base.fst`, `ulib/FStar.Seq.Properties.fst`

Sources: `ulib/FStar.Seq.Base.fst`, `ulib/FStar.Seq.Properties.fst`

---

## 3. Sets and Propositional Sets (`FStar.Set`, `FStar.TSet`, `FStar.GSet`)

F* supports multiple flavors of mathematical sets depending on whether elements require decidable equality and whether membership is computational or propositional.

- **Computational Sets (`FStar.Set`):** Built over `eqtype`s where membership is a boolean function wrapped using `FStar.FunctionalExtensionality` `[ulib/FStar.Set.fst:23-24]()`.
  - Constructors: `empty`, `singleton`, `union`, `intersect`, `complement` `[ulib/FStar.Set.fst:32-36]()`.
  - Extensionality: `lemma_equal_intro` and `lemma_equal_elim` leverage functional extensionality `[ulib/FStar.Set.fst:50-51]()`.
- **Propositional Sets (`FStar.TSet`):** Defined over any types (`Type`), where membership is a predicate returning a `prop` (`x -> prop`) [ulib/FStar.TSet.fst:17-23](). Marked `[@@erasable]` for proof-only usage.
- **Ghost Sets (`FStar.GSet`):** Similar to propositional/computational sets but intended strictly for specification and ghost state tracking.

Sources: `ulib/FStar.Set.fst`, `ulib/FStar.TSet.fst`, `ulib/FStar.GSet.fst`

---

## 4. Maps (`FStar.Map`, `FStar.OrdMap`, `FStar.DependentMap`)

Maps associate keys to values and form the backbone of stateful verification models (e.g., heap and memory models).

- **Total Maps (`FStar.Map`):** Unbounded maps realized via functional extensionality, mapping keys of type `key` to values of type `value`.
- **Ordered Maps (`FStar.OrdMap`):** Maps backed by total orderings on keys, useful for efficient lookup structures.
- **Dependent Maps (`FStar.DependentMap`):** Maps where the type of the value depends on the specific key provided `[ulib/FStar.DependentMap.fst]()`.

Sources: `ulib/FStar.Map.fst`, `ulib/FStar.OrdMap.fst`, `ulib/FStar.DependentMap.fst`

---

## 5. Strings, Characters, and Bytes (`FStar.String`, `FStar.Char`, `FStar.Bytes`)

### Strings and Characters
Strings (`string`) and characters (`FStar.Char.char`) are primitive types in F* `[ulib/FStar.String.fsti:18-36]()`. 
- Coercions `list_of_string` and `string_of_list` link strings to `list char` `[ulib/FStar.String.fsti:40-41]()`.
- Operations include `strlen`, `length`, `sub`, `concat`, and `concat_injective` `[ulib/FStar.String.fsti:55-139]()`. Total functions in `FStar.String` are handled by F*'s normalizers during typechecking.

### Bytes (`FStar.Bytes`)
`FStar.Bytes` provides a standard library for manipulating value bytes, bridging `FStar.Seq` with machine integers and C-extractible representations (`struct` in C, `string` in OCaml) `[ulib/FStar.Bytes.fsti:17-46]()`.
- **View Conversions:** `reveal` converts abstract `bytes` to `S.seq byte`, and `hide` constructs `bytes` from a sequence `[ulib/FStar.Bytes.fsti:52-64]()`.
- **Integer Interop:** `int_of_bytes` and `bytes_of_int` interpret byte sequences as big-endian mathematical integers, with support for fixed-width conversions (`int32_of_bytes`, `bytes_of_int32`) `[ulib/FStar.Bytes.fsti:161-225]()`.

Sources: `ulib/FStar.String.fsti`, `ulib/FStar.Char.fsti`, `ulib/FStar.Bytes.fsti`

---

## 6. Finite Types and Extensionality Axioms (`FStar.Fin`, `FStar.FunctionalExtensionality`)

- **Finite Types (`FStar.Fin`):** Defines types of a bounded cardinality, such as `fin n`, representing integers in the range `[0, n-1]` `[ulib/FStar.Fin.fst]()`.
- **Functional Extensionality (`FStar.FunctionalExtensionality`):** Provides axioms and restricted function types (`restricted_t`) ensuring that functions pointwise equal everywhere are propositionally equal (`feq`) `[ulib/FStar.FunctionalExtensionality.fst]()`.
- **Propositional Extensionality (`FStar.PropositionalExtensionality`):** States that logically equivalent propositions are equal (`p <==> q ==> p == q`), enabling smooth set and predicate equality proofs `[ulib/FStar.PropositionalExtensionality.fst]()`.

Sources: `ulib/FStar.Fin.fst`, `ulib/FStar.FunctionalExtensionality.fst`, `ulib/FStar.PropositionalExtensionality.fst`

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/basic/FStarC.Find.fst](src/basic/FStarC.Find.fst)
- [src/basic/FStarC.Find.fsti](src/basic/FStarC.Find.fsti)
- [src/basic/FStarC.Options.fst](src/basic/FStarC.Options.fst)
- [src/basic/FStarC.Options.fsti](src/basic/FStarC.Options.fsti)
- [src/fstar/FStarC.CheckedFiles.fst](src/fstar/FStarC.CheckedFiles.fst)
- [src/fstar/FStarC.CheckedFiles.fsti](src/fstar/FStarC.CheckedFiles.fsti)
- [src/fstar/FStarC.Main.fst](src/fstar/FStarC.Main.fst)
- [src/fstar/FStarC.Universal.fst](src/fstar/FStarC.Universal.fst)
- [src/fstar/FStarC.Universal.fsti](src/fstar/FStarC.Universal.fsti)
- [src/interactive/FStarC.Interactive.CompletionTable.fst](src/interactive/FStarC.Interactive.CompletionTable.fst)
- [src/interactive/FStarC.Interactive.CompletionTable.fsti](src/interactive/FStarC.Interactive.CompletionTable.fsti)
- [src/interactive/FStarC.Interactive.Ide.Types.fst](src/interactive/FStarC.Interactive.Ide.Types.fst)
- [src/interactive/FStarC.Interactive.Ide.Types.fsti](src/interactive/FStarC.Interactive.Ide.Types.fsti)
- [src/interactive/FStarC.Interactive.Ide.fst](src/interactive/FStarC.Interactive.Ide.fst)
- [src/interactive/FStarC.Interactive.Incremental.fst](src/interactive/FStarC.Interactive.Incremental.fst)
- [src/interactive/FStarC.Interactive.Incremental.fsti](src/interactive/FStarC.Interactive.Incremental.fsti)
- [src/interactive/FStarC.Interactive.PushHelper.fst](src/interactive/FStarC.Interactive.PushHelper.fst)
- [src/interactive/FStarC.Interactive.PushHelper.fsti](src/interactive/FStarC.Interactive.PushHelper.fsti)
- [src/parser/FStarC.Parser.Dep.fst](src/parser/FStarC.Parser.Dep.fst)
- [src/parser/FStarC.Parser.Dep.fsti](src/parser/FStarC.Parser.Dep.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fsti](src/smtencoding/FStarC.SMTEncoding.Encode.fsti)
- [src/syntax/FStarC.Syntax.Syntax.fst](src/syntax/FStarC.Syntax.Syntax.fst)
- [src/syntax/FStarC.Syntax.Syntax.fsti](src/syntax/FStarC.Syntax.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Util.fst](src/syntax/FStarC.Syntax.Util.fst)
- [src/syntax/FStarC.Syntax.Util.fsti](src/syntax/FStarC.Syntax.Util.fsti)
- [src/syntax/FStarC.Syntax.VisitM.fst](src/syntax/FStarC.Syntax.VisitM.fst)
- [src/typechecker/FStarC.TypeChecker.Core.fst](src/typechecker/FStarC.TypeChecker.Core.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fst](src/typechecker/FStarC.TypeChecker.Env.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fsti](src/typechecker/FStarC.TypeChecker.Env.fsti)
- [src/typechecker/FStarC.TypeChecker.Generalize.fst](src/typechecker/FStarC.TypeChecker.Generalize.fst)
- [src/typechecker/FStarC.TypeChecker.NBE.fst](src/typechecker/FStarC.TypeChecker.NBE.fst)
- [src/typechecker/FStarC.TypeChecker.Normalize.fst](src/typechecker/FStarC.TypeChecker.Normalize.fst)
- [src/typechecker/FStarC.TypeChecker.Rel.fst](src/typechecker/FStarC.TypeChecker.Rel.fst)
- [src/typechecker/FStarC.TypeChecker.TcTerm.fst](src/typechecker/FStarC.TypeChecker.TcTerm.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fst](src/typechecker/FStarC.TypeChecker.Util.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fsti](src/typechecker/FStarC.TypeChecker.Util.fsti)
- [tests/bug-reports/closed/BugRecordPoly.fst](tests/bug-reports/closed/BugRecordPoly.fst)
- [ulib/Prims.fst](ulib/Prims.fst)

</details>



## Purpose and Scope

This document provides a high-level overview of the `FStarC` compiler architecture, tracing the compilation pipeline from raw source text (`.fst` or `.fsti`) through dependency analysis, parsing, desugaring, typechecking, unification, normalization, and SMT encoding or code extraction. 

As a **parent page**, this overview summarizes each phase and links to dedicated child pages for deep technical details:
- **Driver, Options, and Dependency Analysis:** See [Driver, Options, and Dependency Analysis](#4.1)
- **Parsing, Desugaring, and Pretty-Printing:** See [Parsing, Desugaring, and Pretty-Printing](#4.2)
- **Typechecking, Unification, and Normalization:** See [Typechecking, Unification, and Normalization](#4.3)
- **SMT Encoding and Solver Interaction:** See [SMT Encoding and Solver Interaction](#4.4)
- **Compiler Infrastructure and Diagnostics:** See [Compiler Infrastructure and Diagnostics](#4.5)

---

## Compiler Pipeline Overview

The compiler pipeline coordinates option management, dependency graphs, syntactic transformations, core type inference, and external solver calls via `FStarC.Main` [src/fstar/FStarC.Main.fst:16-177]() and `FStarC.Universal` [src/fstar/FStarC.Universal.fst:18-163]().

```mermaid
graph TB
    Source["SourceText<br/>\".fst\" or \".fsti\""]
    
    subgraph "Driver & Frontend"
        Main["FStarC.Main<br/>Entrypoint & Dispatch"]
        Dep["FStarC.Parser.Dep<br/>Dependency Analysis"]
        Parse["Parser.Driver<br/>Lexer & Menhir Parser"]
    end
    
    subgraph "Desugaring"
        DsEnv["FStarC.Syntax.DsEnv<br/>Environment"]
        ToSyntax["FStarC.ToSyntax.ToSyntax<br/>AST to Syntax"]
    end
    
    subgraph "Typechecking & Core"
        Universal["FStarC.Universal<br/>Batch Typechecker"]
        TcTerm["FStarC.TypeChecker.TcTerm<br/>Bidirectional Checking"]
        Rel["FStarC.TypeChecker.Rel<br/>Unification & Subtyping"]
        Norm["FStarC.TypeChecker.Normalize<br/>KN Machine & NBE"]
    end
    
    subgraph "Solver & Extraction"
        SMT["FStarC.SMTEncoding.Encode<br/>Z3 SMT Translation"]
        Custard["Custard<br/>Extraction Pipeline"]
    end
    
    Source --> Main
    Main --> Dep
    Dep --> Parse
    Parse --> ToSyntax
    ToSyntax --> DsEnv
    DsEnv --> Universal
    Universal --> TcTerm
    TcTerm --> Rel
    TcTerm --> Norm
    Universal --> SMT
    Universal --> Custard
```

**Sources:** [src/fstar/FStarC.Main.fst:16-177](), [src/fstar/FStarC.Universal.fst:18-163](), [src/parser/FStarC.Parser.Dep.fst:18-25]()

---

## 4.1 Driver, Options, and Dependency Analysis

The compiler driver (`FStarC.Main`) handles command-line argument parsing [src/fstar/FStarC.Main.fst:50-53](), signal handling, and pipeline dispatch. Options management (`FStarC.Options`) maintains a transactional option stack supporting `#push-options` and `#pop-options` pragmas as well as interactive backtracking [src/basic/FStarC.Options.fst:66-164]().

Dependency analysis (`FStarC.Parser.Dep`) scans module declarations, open statements, and file system maps to build directed acyclic dependence graphs [src/parser/FStarC.Parser.Dep.fst:18-25](). Checked-file caching (`FStarC.CheckedFiles`) stores parsing metadata and typechecking results to avoid redundant work across incremental builds [src/fstar/FStarC.CheckedFiles.fst:38-90]().

For detailed information on dispatch logic, path resolution (`Find`), and batch-mode typechecking (`Universal`), see [Driver, Options, and Dependency Analysis](#4.1).

**Sources:** [src/fstar/FStarC.Main.fst:16-177](), [src/basic/FStarC.Options.fst:66-164](), [src/parser/FStarC.Parser.Dep.fst:18-25](), [src/fstar/FStarC.CheckedFiles.fst:38-90]()

---

## 4.2 Parsing, Desugaring, and Pretty-Printing

Lexical analysis uses `sedlex` alongside Menhir-generated grammar parsers to build untyped Abstract Syntax Trees (`FStarC.Parser.AST`). Desugaring (`FStarC.ToSyntax.ToSyntax`) resolves long identifiers against scoped environments (`FStarC.Syntax.DsEnv`) and transforms AST nodes into the internal core `FStarC.Syntax.Syntax` representation. 

This phase also handles pretty-printing (`ToDocument`), well-known symbol registries (`FStarC.Parser.Const`), and syntax extension hooks.

For detailed information on lexing, desugaring rules, and syntax structures, see [Parsing, Desugaring, and Pretty-Printing](#4.2).

**Sources:** [src/syntax/FStarC.Syntax.DsEnv.fst:1-170](), [src/fstar/FStarC.Universal.fst:123-132]()

---

## 4.3 Typechecking, Unification, and Normalization

The core typechecking engine (`FStarC.TypeChecker.Tc`, `TcTerm`, `TcInductive`) implements bidirectional type inference and checking. Subtyping and higher-order unification are managed by a constraint-solving worklist algorithm (`FStarC.TypeChecker.Rel`) [src/typechecker/FStarC.TypeChecker.Rel.fst:16-20](), supported by environment management (`Env`) and core caching (`FStarC.TypeChecker.Core`) [src/typechecker/FStarC.TypeChecker.Core.fst:20-83]().

Terms and types are reduced via the Krivine Abstract Machine (KN machine) or Normalization by Evaluation (NBE) in `FStarC.TypeChecker.Normalize` [src/typechecker/FStarC.TypeChecker.Normalize.fst:77-84]().

For detailed information on the type system rules, guards, overload resolution, and normalizer step configuration, see [Typechecking, Unification, and Normalization](#4.3).

**Sources:** [src/typechecker/FStarC.TypeChecker.Core.fst:20-83](), [src/typechecker/FStarC.TypeChecker.Normalize.fst:77-84](), [src/typechecker/FStarC.TypeChecker.Rel.fst:16-20](), [src/typechecker/FStarC.TypeChecker.TcTerm.fst:1-40]()

---

## 4.4 SMT Encoding and Solver Interaction

Verified pure and ghost terms, along with accumulated verification condition guards, are translated into SMT-LIB syntax by `FStarC.SMTEncoding.Encode`. The solver subsystem manages Z3 process communication, context pruning, relational hints, and query statistics.

For detailed information on term encoding strategies, boxing/unboxing, and solver interaction, see [SMT Encoding and Solver Interaction](#4.4).

**Sources:** [src/fstar/FStarC.Universal.fst:40-45]()

---

## 4.5 Compiler Infrastructure and Diagnostics

Shared infrastructure provides core utilities (`FStarC.Util`), position ranges, debug flag registries, data structures (`src/data`), typeclass abstractions (`src/class`), and issue reporting. 

For detailed information on utility modules, error code formatting, and plugin loading mechanisms, see [Compiler Infrastructure and Diagnostics](#4.5).

**Sources:** [src/basic/FStarC.Options.fst:16-40](), [src/fstar/FStarC.Main.fst:81-118]()

---

# Page: Driver, Options, and Dependency Analysis

# Driver, Options, and Dependency Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/basic/FStarC.Common.fst](src/basic/FStarC.Common.fst)
- [src/basic/FStarC.Common.fsti](src/basic/FStarC.Common.fsti)
- [src/basic/FStarC.Debug.fst](src/basic/FStarC.Debug.fst)
- [src/basic/FStarC.Debug.fsti](src/basic/FStarC.Debug.fsti)
- [src/basic/FStarC.Defensive.fst](src/basic/FStarC.Defensive.fst)
- [src/basic/FStarC.Find.fst](src/basic/FStarC.Find.fst)
- [src/basic/FStarC.Find.fsti](src/basic/FStarC.Find.fsti)
- [src/basic/FStarC.Options.fst](src/basic/FStarC.Options.fst)
- [src/basic/FStarC.Options.fsti](src/basic/FStarC.Options.fsti)
- [src/basic/FStarC.Order.fsti](src/basic/FStarC.Order.fsti)
- [src/basic/FStarC.Timing.fsti](src/basic/FStarC.Timing.fsti)
- [src/class/FStarC.Class.Binders.fsti](src/class/FStarC.Class.Binders.fsti)
- [src/class/FStarC.Class.Deq.fst](src/class/FStarC.Class.Deq.fst)
- [src/class/FStarC.Class.Deq.fsti](src/class/FStarC.Class.Deq.fsti)
- [src/class/FStarC.Class.HasRange.fsti](src/class/FStarC.Class.HasRange.fsti)
- [src/class/FStarC.Class.Monoid.fsti](src/class/FStarC.Class.Monoid.fsti)
- [src/data/FStarC.CList.fst](src/data/FStarC.CList.fst)
- [src/data/FStarC.CList.fsti](src/data/FStarC.CList.fsti)
- [src/data/FStarC.Path.fst](src/data/FStarC.Path.fst)
- [src/data/FStarC.Path.fsti](src/data/FStarC.Path.fsti)
- [src/data/FStarC.RBSet.fst](src/data/FStarC.RBSet.fst)
- [src/fstar/FStarC.CheckedFiles.fst](src/fstar/FStarC.CheckedFiles.fst)
- [src/fstar/FStarC.CheckedFiles.fsti](src/fstar/FStarC.CheckedFiles.fsti)
- [src/fstar/FStarC.Main.fst](src/fstar/FStarC.Main.fst)
- [src/fstar/FStarC.Universal.fst](src/fstar/FStarC.Universal.fst)
- [src/fstar/FStarC.Universal.fsti](src/fstar/FStarC.Universal.fsti)
- [src/interactive/FStarC.Interactive.CompletionTable.fst](src/interactive/FStarC.Interactive.CompletionTable.fst)
- [src/interactive/FStarC.Interactive.CompletionTable.fsti](src/interactive/FStarC.Interactive.CompletionTable.fsti)
- [src/interactive/FStarC.Interactive.Ide.Types.fst](src/interactive/FStarC.Interactive.Ide.Types.fst)
- [src/interactive/FStarC.Interactive.Ide.Types.fsti](src/interactive/FStarC.Interactive.Ide.Types.fsti)
- [src/interactive/FStarC.Interactive.Ide.fst](src/interactive/FStarC.Interactive.Ide.fst)
- [src/interactive/FStarC.Interactive.Incremental.fst](src/interactive/FStarC.Interactive.Incremental.fst)
- [src/interactive/FStarC.Interactive.Incremental.fsti](src/interactive/FStarC.Interactive.Incremental.fsti)
- [src/interactive/FStarC.Interactive.PushHelper.fst](src/interactive/FStarC.Interactive.PushHelper.fst)
- [src/interactive/FStarC.Interactive.PushHelper.fsti](src/interactive/FStarC.Interactive.PushHelper.fsti)
- [src/parser/FStarC.Parser.Dep.fst](src/parser/FStarC.Parser.Dep.fst)
- [src/parser/FStarC.Parser.Dep.fsti](src/parser/FStarC.Parser.Dep.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fsti](src/smtencoding/FStarC.SMTEncoding.Encode.fsti)
- [src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fsti](src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Solver.Cache.fst](src/smtencoding/FStarC.SMTEncoding.Solver.Cache.fst)
- [src/tactics/FStarC.Tactics.Printing.fst](src/tactics/FStarC.Tactics.Printing.fst)
- [src/tactics/FStarC.Tactics.Printing.fsti](src/tactics/FStarC.Tactics.Printing.fsti)
- [src/tests/FStarC.Tests.Data.fst](src/tests/FStarC.Tests.Data.fst)
- [src/typechecker/FStarC.TypeChecker.Generalize.fst](src/typechecker/FStarC.TypeChecker.Generalize.fst)
- [ulib/Prims.fst](ulib/Prims.fst)

</details>



## Purpose and Scope
This section covers the compilation infrastructure of F* from command-line dispatch to dependency graph construction, option stack manipulation, file path resolution, checked-file caching, and batch-mode typechecking coordination. Specifically, it details the subsystems implemented in `FStarC.Main`, `FStarC.Options`, `FStarC.Find`, `FStarC.Parser.Dep`, `FStarC.CheckedFiles`, and `FStarC.Universal`.

---

## 1. Compiler Entry and Dispatch (`FStarC.Main`)

The entry point of the F* compiler driver orchestrates command-line argument parsing, initialization of plugins and native tactics, signal trapping for interactive or batch cleanups, and invocation of the universal typechecker.

When `fstar.exe` executes, `FStarC.Main` handles arguments via `process_args`, loads requested native tactic plugins via `load_native_tactics`, and dispatches normal execution through `go_normal`.

```mermaid
graph TD
    subcode["FStarC.Main"]
    MainEntry["FStarC.Main.process_args"] --> Opts["FStarC.Options.parse_cmd_line"]
    MainEntry --> LoadTactics["FStarC.Main.load_native_tactics"]
    LoadTactics --> FindPlugin["FStarC.Find.find_file_odir"]
    LoadTactics --> CompilePlugins["FStarC.Plugins.compile_modules"]
    LoadTactics --> LoadPlugins["FStarC.Plugins.load_plugins"]
    MainEntry --> Dispatch["FStarC.Main.go_normal"]
    Dispatch --> Universal["FStarC.Universal.batch_mode_check"]
    
    style MainEntry fill:#fff,stroke:#000,stroke-width:1px
    style Universal fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: High-level compilation dispatch and plugin loading pipeline.*

Sources: `[src/fstar/FStarC.Main.fst:50-53]`, `[src/fstar/FStarC.Main.fst:81-118]`, `[src/fstar/FStarC.Main.fst:170-171]()`

### Key Dispatch Functions
* `process_args ()`: Parses raw command line arguments and populates global configurations in `FStarC.Options` [src/fstar/FStarC.Main.fst:50-53]().
* `load_native_tactics ()`: Locates, compiles (`.ml` to `.cmxs`), and dynamically loads user-requested native tactics via `FStarC.Plugins` [src/fstar/FStarC.Main.fst:81-118]().
* `set_error_trap ()`: Registers a SIGINT handler that kills background workers, dumps performance stats, and exits gracefully upon interruption [src/fstar/FStarC.Main.fst:126-141]().

Sources: `[src/fstar/FStarC.Main.fst:50-141]()`

---

## 2. Option Management and Pragmas (`FStarC.Options`)

Global options are maintained in an option state map (`optionstate`), supporting nested `#push-options` and `#pop-options` pragmas via a double stack of snapshot records (`history`).

```mermaid
graph TD
    subcode["FStarC.Options"]
    State["FStarC.Options.fstar_options"] --> Peek["FStarC.Options.peek"]
    Stack["FStarC.Options.history"] --> Push["FStarC.Options.internal_push"]
    Stack --> Pop["FStarC.Options.internal_pop"]
    Push --> Snapshot["FStarC.Options.snapshot_all"]
    Pop --> Restore["FStarC.Options.restore_all"]
    Snapshot --> DebugState["Debug.snapshot"]
    Snapshot --> ExtState["Ext.save"]
    Snapshot --> StatsState["Stats.enabled"]

    style State fill:#fff,stroke:#000,stroke-width:1px
    style Snapshot fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Option stack snapshot and rollback workflow.*

Sources: `[src/basic/FStarC.Options.fst:95-131]`, `[src/basic/FStarC.Options.fst:175-184]()`

### Option State Data Structures
* `option_val`: Sum type representing option values (`Bool`, `String`, `Path`, `Int`, `List`, `Unset`) [src/basic/FStarC.Options.fsti:63-70]().
* `optionstate`: A persistent map (`PSMap.t option_val`) holding the active configuration [src/basic/FStarC.Options.fsti:71]().
* `history1`: Snapshot tuple containing `Debug.saved_state`, `Ext.ext_state`, `Stats.enabled` status, and the `optionstate` map [src/basic/FStarC.Options.fst:95-100]().

| Function | Role | Source Citation |
| :--- | :--- | :--- |
| `internal_push ()` | Snapshots current debug flags, extensions, stats, and options onto the history stack. | `[src/basic/FStarC.Options.fst:119-123]()` |
| `internal_pop ()` | Restores option state from the top of the history stack, returning success status. | `[src/basic/FStarC.Options.fst:124-131]()` |
| `set_option k v` | Mutates the current `fstar_options` map by assigning key `k` to value `v`. | `[src/basic/FStarC.Options.fst:175-184]()` |

Sources: `[src/basic/FStarC.Options.fst:95-184]`, `[src/basic/FStarC.Options.fsti:63-125]()`

---

## 3. Include Path and File Resolution (`FStarC.Find`)

`FStarC.Find` manages file resolution across search paths, library roots, and directory inclusion files (`fstar.include`).

### Resolution Mechanisms
* `lib_root ()`: Resolves the standard library root directory, checking the `FSTAR_LIB` environment variable or falling back to the standard installation layout relative to `fstar_bin_directory` [src/basic/FStarC.Find.fst:91-102]().
* `expand_module_include_path`: Recursively scans directories containing `fstar.include` files to construct transitive include hierarchies [src/basic/FStarC.Find.fst:126-135]().
* `epoch ()`: Increments an integer epoch counter whenever include paths or resolution parameters change, allowing downstream caches to invalidate themselves [src/basic/FStarC.Find.fst:39-49]().

| Function | Role | Source Citation |
| :--- | :--- | :--- |
| `find_file basename` | Locates a file by its base name within the normalized include paths. | `[src/basic/FStarC.Find.fsti:80-81]()` |
| `find_file_odir basename` | Locates a file across include paths and the output directory (`--odir`). | `[src/basic/FStarC.Find.fsti:83-85]()` |
| `is_library_file path` | Checks if a file path resides inside the F* library or compiler sources. | `[src/basic/FStarC.Find.fst:163-167]()` |

Sources: `[src/basic/FStarC.Find.fst:35-139]`, `[src/basic/FStarC.Find.fsti:24-107]()`

---

## 4. Dependency Analysis (`FStarC.Parser.Dep`)

`FStarC.Parser.Dep` provides an `ocamldep`-like tool used via `fstar --dep`. It analyzes module declarations, parses file headers, scans scopes, and generates topological build orders.

### Parsing Data and Incremental Scanning
To prevent file system coupling issues in checked files, F* stores a lightweight summary (`parsing_data`) rather than rigid file paths inside `.checked` files [src/parser/FStarC.Parser.Dep.fsti:43-53]().

```type
type parsing_data_elt =
  | P_begin_module of lident
  | P_open of bool & lident
  | P_implicit_open_module_or_namespace of (open_kind & lid)
  | P_dep of bool & lident
  | P_alias of ident & lident
  | P_lid of lident
  | P_inline_for_extraction
```
Sources: `[src/parser/FStarC.Parser.Dep.fsti:27-37]()`

### Topological Ordering and Verification Modes
* `verify_mode`: Determines whether to verify all modules (`VerifyAll`), user-specified lists (`VerifyUserList`), or files supplied on the command line (`VerifyFigureItOut`) [src/parser/FStarC.Parser.Dep.fst:123-126]().
* `topological_order`: Computes a dependency-ordered list of lowercased module names suitable for linking and batch-mode compilation [src/parser/FStarC.Parser.Dep.fsti:100-104]().

Sources: `[src/parser/FStarC.Parser.Dep.fst:123-126]`, `[src/parser/FStarC.Parser.Dep.fsti:27-119]()`

---

## 5. Checked-File Caching (`FStarC.CheckedFiles`)

`FStarC.CheckedFiles` serializes and caches typechecking results and parsing metadata to accelerate incremental builds.

### Storage Layout and Versioning
Checked files store three primary items: a version number (`cache_version_number`), the source file digest for staleness detection, and the module's parsing summary [src/fstar/FStarC.CheckedFiles.fst:50-65](). Typechecking results excluding SMT encodings are stored in `tc_result_stored`, alongside SMT pruning indices [src/fstar/FStarC.CheckedFiles.fst:71-77]().

```type
type checked_file_entry_stage1 = {
  version: int;
  digest: string;
  parsing_data: Parser.Dep.parsing_data
}

type tc_result_stored = {
  stored_checked_module: Syntax.modul;
  stored_mii: DsEnv.module_inclusion_info;
  stored_smt_index: list FStarC.SMTEncoding.Pruning.elt_summary;
  stored_smt_fvbs: list FStarC.SMTEncoding.Env.fvar_binding
}

type checked_file_entry_stage2 = {
  deps_dig: list (string & string);
  tc_res: tc_result_stored
}
```
Sources: `[src/fstar/FStarC.CheckedFiles.fst:55-90]()`

### Two-Stage Loading Protocol
1. **Stage 1**: Reads parsing data and marks the typechecking result as `Unknown` before full dependency graphs are resolved [src/fstar/FStarC.CheckedFiles.fst:98-184]().
2. **Stage 2**: Validates direct dependency digests and upgrades cache entries to `Valid` or `Invalid` [src/fstar/FStarC.CheckedFiles.fst:108-116]() [src/fstar/FStarC.CheckedFiles.fsti:1-50]().

Sources: `[src/fstar/FStarC.CheckedFiles.fst:35-184]`, `[src/fstar/FStarC.CheckedFiles.fsti:1-60]()`

---

## 6. Batch-Mode Typechecking and Universal Pipeline (`FStarC.Universal`)

`FStarC.Universal` coordinates top-level module typechecking, desugaring, and solver interaction.

### Interface Interleaving and Solver Frames
When checking an implementation file (`A.fst`) alongside its interface (`A.fsti`), the interface's SMT encoding must be suppressed or sandboxed so that assumptions in the abstract interface do not unsoundly pollute the implementation's concrete proofs [src/fstar/FStarC.Universal.fst:61-80]().

```mermaid
graph TD
    subcode["FStarC.Universal"]
    Parse["FStarC.Universal.parse"] --> CheckIface["Push Interface Solver Frame"]
    CheckIface --> TcIface["Typecheck Interface & Encode SMT"]
    TcIface --> PopIface["Pop Interface Solver Frame"]
    PopIface --> ResetScope["FStarC.SMTEncoding.Env.varops.reset_scope"]
    PopIface --> ReplayDeps["Replay On-The-Fly Loaded Dependencies"]
    ReplayDeps --> CheckImpl["Typecheck Implementation"]

    style Parse fill:#fff,stroke:#000,stroke-width:1px
    style CheckImpl fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Interface solver framing and dependency replay during typechecking.*

Sources: `[src/fstar/FStarC.Universal.fst:81-111]`, `[src/fstar/FStarC.Universal.fst:123-131]()`

### Key Coordinator Functions
* `parse`: Parses source files into ASTs or desugars them into `Syntax.modul` structures using `DsEnv` [src/fstar/FStarC.Universal.fst:123-131]().
* `push_iface_solver_frame`: Takes a solver snapshot before processing an interface [src/fstar/FStarC.Universal.fst:91-94]().
* `pop_iface_solver_frame`: Rolls back the solver state, clears SMT scope bindings, and replays necessary dependency encodings [src/fstar/FStarC.Universal.fst:95-111]().

Sources: `[src/fstar/FStarC.Universal.fst:58-131]()`

---

# Page: Parsing, Desugaring, and Pretty-Printing

# Parsing, Desugaring, and Pretty-Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/basic/FStarC.Errors.Codes.fst](src/basic/FStarC.Errors.Codes.fst)
- [src/basic/FStarC.Errors.Codes.fsti](src/basic/FStarC.Errors.Codes.fsti)
- [src/parser/FStarC.Parser.AST.Diff.fst](src/parser/FStarC.Parser.AST.Diff.fst)
- [src/parser/FStarC.Parser.AST.Util.fst](src/parser/FStarC.Parser.AST.Util.fst)
- [src/parser/FStarC.Parser.AST.fst](src/parser/FStarC.Parser.AST.fst)
- [src/parser/FStarC.Parser.AST.fsti](src/parser/FStarC.Parser.AST.fsti)
- [src/parser/FStarC.Parser.Const.fst](src/parser/FStarC.Parser.Const.fst)
- [src/parser/FStarC.Parser.ToDocument.fst](src/parser/FStarC.Parser.ToDocument.fst)
- [src/syntax/FStarC.Syntax.DsEnv.fst](src/syntax/FStarC.Syntax.DsEnv.fst)
- [src/syntax/FStarC.Syntax.DsEnv.fsti](src/syntax/FStarC.Syntax.DsEnv.fsti)
- [src/syntax/FStarC.Syntax.Resugar.fst](src/syntax/FStarC.Syntax.Resugar.fst)
- [src/tosyntax/FStarC.ToSyntax.TickedVars.fst](src/tosyntax/FStarC.ToSyntax.TickedVars.fst)
- [src/tosyntax/FStarC.ToSyntax.ToSyntax.fst](src/tosyntax/FStarC.ToSyntax.ToSyntax.fst)
- [src/tosyntax/FStarC.ToSyntax.ToSyntax.fsti](src/tosyntax/FStarC.ToSyntax.ToSyntax.fsti)
- [ulib/FStar.Attributes-model.fst](ulib/FStar.Attributes-model.fst)
- [ulib/FStar.Attributes.fsti](ulib/FStar.Attributes.fsti)

</details>



## Purpose and Scope
This section covers the front-end pipeline of the F* compiler (`FStarC`), responsible for transforming raw source files into un-typechecked syntax trees, resolving names, desugaring syntax constructs into core `Syntax` terms, and providing bidirectional pretty-printing and resugaring facilities. The primary modules involved are the Menhir-based parser (`Parser.AST`), well-known constants (`Parser.Const`), the desugaring environment (`DsEnv`), the desugarer (`ToSyntax`), the printer (`ToDocument`), and the resugarer (`Resugar`).

Sources: `[src/parser/FStarC.Parser.AST.fsti:27-30]`, `[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:16-42]`, `[src/syntax/FStarC.Syntax.DsEnv.fsti:17-25]`

---

## 1. Lexical Analysis and Menhir Parser (`Parser.AST`)

F* uses a lexer and a Menhir-generated LALR(1) parser to transform source text into an unstratified abstract syntax tree defined in `FStarC.Parser.AST`. Unlike the core compiler syntax, the parser AST does not stratify expressions, types, and kinds into distinct syntactic categories; instead, everything is represented using a unified `term'` type tagged with a parsing level (`Un`, `Expr`, `Type_level`, `Kind`, `Formula`).

```mermaid
graph TD
  SourceText["Raw .fst Source Text"] -->|Lexer| Tokens["Token Stream"]
  Tokens -->|MenhirParser| ParserAST["FStarC.Parser.AST.term"]
  ParserAST -->|Desugar Phase| CoreSyntax["FStarC.Syntax.Syntax.term"]

  subgraph CodeEntitySpace
    ParserAST
    CoreSyntax
  end
  subgraph NaturalLanguageSpace
    SourceText
    Tokens
  end
```
*Figure 1: Front-end parsing and AST lowering pipeline.*

Sources: `[src/parser/FStarC.Parser.AST.fsti:27-110]()`

---

## 2. Well-Known Identifiers (`Parser.Const`)

The `FStarC.Parser.Const` module defines long identifiers (`lident`) for primitive types, operators, standard library modules (`Prims`, `FStar.Pervasives`), logical connectives, and attributes. These well-known names are used extensively during desugaring and resugaring to map syntactic sugar to core term constructors.

| Category | Representative Constants | File Path & Range |
| :--- | :--- | :--- |
| **Prims / Primitive Types** | `bool_lid`, `unit_lid`, `int_lid`, `string_lid`, `prop_lid` | `[src/parser/FStarC.Parser.Const.fst:39-92]()` |
| **Logical Connectives** | `true_lid`, `false_lid`, `and_lid`, `or_lid`, `forall_lid`, `exists_lid` | `[src/parser/FStarC.Parser.Const.fst:95-104]()` |
| **Constructors & Collections**| `cons_lid`, `nil_lid`, `some_lid`, `none_lid`, `tuple` constructors | `[src/parser/FStarC.Parser.Const.fst:124-127]()` |
| **Operations & Attributes** | `list_append_lid`, `salloc_lid`, attribute builders | `[src/parser/FStarC.Parser.Const.fst:31-32,138-138]()` |

Sources: `[src/parser/FStarC.Parser.Const.fst:27-176]()`

---

## 3. Desugaring Environment (`DsEnv`)

Name resolution and scope management during desugaring are handled by `FStarC.Syntax.DsEnv`. The environment maintains the current module name, previously desugared modules, a stack of scope modifiers (`scope_mod`), and exported identifier sets.

```mermaid
graph TD
  Env["FStarC.Syntax.DsEnv.env"] --> ScopeStack["list scope_mod"]
  ScopeStack --> LocalBindings["Local_bindings (PSMap.t local_binding)"]
  ScopeStack --> RecBindings["Rec_binding"]
  ScopeStack --> ModuleAbbrev["Module_abbrev"]
  ScopeStack --> OpenNamespace["Open_module_or_namespace"]
  ScopeStack --> TopLevelDefs["Top_level_defs"]
  ScopeStack --> RecordDC["Record_or_dc"]

  subgraph CodeEntitySpace
    Env
    ScopeStack
    LocalBindings
    RecBindings
    ModuleAbbrev
    OpenNamespace
    TopLevelDefs
    RecordDC
  end
```
*Figure 2: Structure of the desugaring environment and scope modifier stack.*

Key operations on `DsEnv` include looking up long identifiers (`try_lookup_lid`), resolving module names (`resolve_module_name`), and pushing local bound variables or namespace scopes (`push_bv`, `push_namespace`).

Sources: `[src/syntax/FStarC.Syntax.DsEnv.fst:89-126]()`, `[src/syntax/FStarC.Syntax.DsEnv.fsti:40-148]()`

---

## 4. Desugaring to Core Syntax (`ToSyntax`)

The `FStarC.ToSyntax.ToSyntax` module maps parser AST nodes (`Parser.AST.term`, `pattern`, `binder`) into core compiler syntax (`FStarC.Syntax.Syntax`). 

Key transformations performed during desugaring:
- **Record Field Qualification**: Resolves and qualifies record fields against their enclosing record or data constructor definition using `qualify_field_names` (`[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:105-134]()`).
- **Disjunctive Patterns**: Expands disjunctive match patterns (`PatOr`) into core branches and let-bindings (`[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:136-143]()`).
- **Qualifier Translation**: Translates parser qualifiers (`AST.qualifier`) to core syntax qualifiers (`Syntax.qualifier`) (`[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:145-173]()`).
- **Syntax Extension Hooks**: Provides registration and lookup tables (`extension_tosyntax_table`) for domain-specific language extensions such as Pulse (`[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:43-56]()`).

Sources: `[src/tosyntax/FStarC.ToSyntax.ToSyntax.fst:43-173]()`

---

## 5. Pretty-Printing and Resugaring (`ToDocument` and `Resugar`)

F* features bidirectional conversion between parser ASTs and documents via `FStarC.Parser.ToDocument`, and between core syntax and parser ASTs via `FStarC.Syntax.Resugar`.

- **Pretty-Printing (`ToDocument`)**: Uses OCaml's `Pprint` library to format `Parser.AST` nodes into layout-managed documents. It defines combinators for infix operators, indentation, wrapping, and block structures (`[src/parser/FStarC.Parser.ToDocument.fst:39-167]()`).
- **Resugaring (`Resugar`)**: Converts a typechecked core `Syntax.term` back into a `Parser.AST.term`. This is crucial for error reporting, displaying inferred types, and user feedback. It reconstructs syntax operators via `resugar_term_as_op` (`[src/syntax/FStarC.Syntax.Resugar.fst:155-200]()`), handles universe variables (`[src/syntax/FStarC.Syntax.Resugar.fst:97-145]()`), and filters implicit arguments based on compiler options (`[src/syntax/FStarC.Syntax.Resugar.fst:72-87]()`).

Sources: `[src/parser/FStarC.Parser.ToDocument.fst:39-167]`, `[src/syntax/FStarC.Syntax.Resugar.fst:72-200]`

---

# Page: Typechecking, Unification, and Normalization

# Typechecking, Unification, and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/basic/FStarC.SmallInt-ocaml.fst](src/basic/FStarC.SmallInt-ocaml.fst)
- [src/basic/FStarC.SmallInt.fsti](src/basic/FStarC.SmallInt.fsti)
- [src/data/FStarC.AVLMap.fst](src/data/FStarC.AVLMap.fst)
- [src/data/FStarC.AVLMap.fsti](src/data/FStarC.AVLMap.fsti)
- [src/data/FStarC.HashMap.fst](src/data/FStarC.HashMap.fst)
- [src/data/FStarC.HashMap.fsti](src/data/FStarC.HashMap.fsti)
- [src/data/FStarC.PIMap.fst](src/data/FStarC.PIMap.fst)
- [src/data/FStarC.PIMap.fsti](src/data/FStarC.PIMap.fsti)
- [src/data/FStarC.PSMap.fst](src/data/FStarC.PSMap.fst)
- [src/data/FStarC.PSMap.fsti](src/data/FStarC.PSMap.fsti)
- [src/syntax/FStarC.Syntax.Hash.fst](src/syntax/FStarC.Syntax.Hash.fst)
- [src/syntax/FStarC.Syntax.Hash.fsti](src/syntax/FStarC.Syntax.Hash.fsti)
- [src/syntax/FStarC.Syntax.Syntax.fst](src/syntax/FStarC.Syntax.Syntax.fst)
- [src/syntax/FStarC.Syntax.Syntax.fsti](src/syntax/FStarC.Syntax.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Unionfind.fst](src/syntax/FStarC.Syntax.Unionfind.fst)
- [src/syntax/FStarC.Syntax.Unionfind.fsti](src/syntax/FStarC.Syntax.Unionfind.fsti)
- [src/syntax/FStarC.Syntax.Util.fst](src/syntax/FStarC.Syntax.Util.fst)
- [src/syntax/FStarC.Syntax.Util.fsti](src/syntax/FStarC.Syntax.Util.fsti)
- [src/syntax/FStarC.Syntax.VisitM.fst](src/syntax/FStarC.Syntax.VisitM.fst)
- [src/tactics/FStarC.Tactics.Types.fst](src/tactics/FStarC.Tactics.Types.fst)
- [src/tactics/FStarC.Tactics.Types.fsti](src/tactics/FStarC.Tactics.Types.fsti)
- [src/tactics/FStarC.Tactics.V2.Basic.fst](src/tactics/FStarC.Tactics.V2.Basic.fst)
- [src/tactics/FStarC.Tactics.V2.Basic.fsti](src/tactics/FStarC.Tactics.V2.Basic.fsti)
- [src/tactics/FStarC.Tactics.V2.Primops.fst](src/tactics/FStarC.Tactics.V2.Primops.fst)
- [src/typechecker/FStarC.TypeChecker.Core.fst](src/typechecker/FStarC.TypeChecker.Core.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fst](src/typechecker/FStarC.TypeChecker.Env.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fsti](src/typechecker/FStarC.TypeChecker.Env.fsti)
- [src/typechecker/FStarC.TypeChecker.Err.fsti](src/typechecker/FStarC.TypeChecker.Err.fsti)
- [src/typechecker/FStarC.TypeChecker.NBE.fst](src/typechecker/FStarC.TypeChecker.NBE.fst)
- [src/typechecker/FStarC.TypeChecker.NBETerm.fst](src/typechecker/FStarC.TypeChecker.NBETerm.fst)
- [src/typechecker/FStarC.TypeChecker.NBETerm.fsti](src/typechecker/FStarC.TypeChecker.NBETerm.fsti)
- [src/typechecker/FStarC.TypeChecker.Normalize.fst](src/typechecker/FStarC.TypeChecker.Normalize.fst)
- [src/typechecker/FStarC.TypeChecker.Overload.fst](src/typechecker/FStarC.TypeChecker.Overload.fst)
- [src/typechecker/FStarC.TypeChecker.Overload.fsti](src/typechecker/FStarC.TypeChecker.Overload.fsti)
- [src/typechecker/FStarC.TypeChecker.Rel.fst](src/typechecker/FStarC.TypeChecker.Rel.fst)
- [src/typechecker/FStarC.TypeChecker.Tc.fst](src/typechecker/FStarC.TypeChecker.Tc.fst)
- [src/typechecker/FStarC.TypeChecker.TcInductive.fst](src/typechecker/FStarC.TypeChecker.TcInductive.fst)
- [src/typechecker/FStarC.TypeChecker.TcTerm.fst](src/typechecker/FStarC.TypeChecker.TcTerm.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fst](src/typechecker/FStarC.TypeChecker.Util.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fsti](src/typechecker/FStarC.TypeChecker.Util.fsti)
- [tests/bug-reports/closed/Bug4455.fst](tests/bug-reports/closed/Bug4455.fst)
- [tests/bug-reports/closed/BugRecordPoly.fst](tests/bug-reports/closed/BugRecordPoly.fst)
- [tests/overloading/OvlCoercionDirection.fst](tests/overloading/OvlCoercionDirection.fst)
- [tests/overloading/OvlCoercions.fst](tests/overloading/OvlCoercions.fst)
- [tests/overloading/OvlErased.fst](tests/overloading/OvlErased.fst)
- [tests/overloading/OvlFeet.fst](tests/overloading/OvlFeet.fst)
- [tests/overloading/OvlGhostA.fst](tests/overloading/OvlGhostA.fst)
- [tests/overloading/OvlGhostB.fst](tests/overloading/OvlGhostB.fst)
- [tests/overloading/OvlGhostCoercion.fst](tests/overloading/OvlGhostCoercion.fst)
- [tests/overloading/OvlGhostCoercionB.fst](tests/overloading/OvlGhostCoercionB.fst)
- [tests/overloading/OvlNotPrimary.fst](tests/overloading/OvlNotPrimary.fst)
- [tests/overloading/OvlPoly.fst](tests/overloading/OvlPoly.fst)
- [tests/overloading/strict/Makefile](tests/overloading/strict/Makefile)
- [tests/overloading/strict/StrictAmbiguous.fst.output.expected](tests/overloading/strict/StrictAmbiguous.fst.output.expected)
- [tests/overloading/strict/StrictBool.fst](tests/overloading/strict/StrictBool.fst)
- [tests/overloading/strict/StrictCoercionDirection.fst](tests/overloading/strict/StrictCoercionDirection.fst)
- [tests/overloading/strict/StrictDuplicate.fst](tests/overloading/strict/StrictDuplicate.fst)
- [tests/overloading/strict/StrictDuplicate.fst.output.expected](tests/overloading/strict/StrictDuplicate.fst.output.expected)
- [tests/overloading/strict/StrictInt.fst](tests/overloading/strict/StrictInt.fst)
- [tests/tactics/CheckMatchComplete.fst](tests/tactics/CheckMatchComplete.fst)
- [ulib/FStar.Stubs.Tactics.V2.Builtins.fsti](ulib/FStar.Stubs.Tactics.V2.Builtins.fsti)

</details>



This page documents the core typechecking, constraint solving, unification, and normalization subsystems of the F* compiler (`FStarC.TypeChecker`). This phase takes desugared terms (`FStarC.Syntax.Syntax`), checks them against the typing environment, resolves implicit arguments and overloaded identifiers via a higher-order unification worklist, checks termination and inductive validity, and reduces terms via the Krivine Abstract Machine (KN) and Normalization-by-Evaluation (NBE).

---

## 1. Environments, Guards, and Context Management

The typing environment (`Env.env`) maintains the local typing context (`gamma`), signature database, module hierarchy, open namespaces, and configuration flags during typechecking (`[src/typechecker/FStarC.TypeChecker.Env.fst:1-40]()`).

### Environments (`Env.env`)
The environment consists of a stack of bindings (`gamma`) containing local variables, assumption variables, and top-level definitions. Operations like `Env.push_binders` and `Env.push_univ_vars` extend the context.

### Guards (`guard_t`)
Typechecking a term does not merely return a type; it produces a **guard** (`guard_t`), which represents logical conditions and subtyping/unification constraints that must be proven or solved for the typing derivation to be valid. Guards collect:
- **Relational/Unification constraints (`deferred`)**: Unsolved subtyping or unification problems.
- **SMT/Logical goals (`guard_f`)**: Propositions that must be discharged to SMT or proved via tactics.

```mermaid
graph TD
    subgraph "EnvironmentAndGuards"
      Env["Env.env"] --> Gamma["gamma: list binding"]
      Env --> Delta["signatures and modules"]
      TcResult["Typechecking Pass"] --> Term["term & comp"]
      TcResult --> Guard["guard_t"]
      Guard --> Deferred["deferred constraints (Rel)"]
      Guard --> SMTGoals["guard_f (SMT / Tactics)"]
    end
```
*Sources: [src/typechecker/FStarC.TypeChecker.Env.fst:1-199](), [src/typechecker/FStarC.TypeChecker.Common.fst]() (implied)*

---

## 2. Core Typechecking (`Tc`, `TcTerm`, `TcInductive`, and `Core`)

The core typechecking engine is split across several modules:
- `FStarC.TypeChecker.Tc`: Coordinates top-level declarations, modules, `val` declarations, and `let` bindings (`[src/typechecker/FStarC.TypeChecker.Tc.fst:1-110]()`).
- `FStarC.TypeChecker.TcTerm`: Implements syntax-directed typechecking (`tc_term`) for expressions, abstractions, applications, pattern matching, and ascriptions (`[src/typechecker/FStarC.TypeChecker.TcTerm.fst:1-100]()`).
- `FStarC.TypeChecker.TcInductive`: Checks the well-typedness, strict positivity, and uniformity of inductive type parameters and generates eliminators, discriminators, and projectors (`[src/typechecker/FStarC.TypeChecker.TcInductive.fst]()`).
- `FStarC.TypeChecker.Core`: Implements an optional internal core typechecker for pure and ghost terms, featuring term typing caches and guard caches (`[src/typechecker/FStarC.TypeChecker.Core.fst:1-100]()`).

```mermaid
graph TD
    subgraph "CoreTypecheckingSpace"
      MainTc["FStarC.TypeChecker.Tc"] --> TcTerm["FStarC.TypeChecker.TcTerm.tc_term"]
      TcTerm --> TcInductive["FStarC.TypeChecker.TcInductive"]
      TcTerm --> Rel["FStarC.TypeChecker.Rel"]
      MainTc --> Core["FStarC.TypeChecker.Core.check_term"]
    end
```
*Sources: [src/typechecker/FStarC.TypeChecker.Tc.fst:60-110](), [src/typechecker/FStarC.TypeChecker.TcTerm.fst:1-90](), [src/typechecker/FStarC.TypeChecker.Core.fst:20-80]()*

---

## 3. Subtyping and Higher-Order Unification Worklist (`Rel`)

Subtyping, equivalence, and unification are managed by `FStarC.TypeChecker.Rel` (`[src/typechecker/FStarC.TypeChecker.Rel.fst:1-40]()`).

### Unification Variables (`ctx_uvar`)
Unification variables (`?u`) represent unknown types or terms to be synthesized during type inference. They are stored with their local typing context `G` (`ctx_uvar_gamma`) and bound variables (`ctx_uvar_binders`) (`[src/syntax/FStarC.Syntax.Syntax.fsti:175-186]()`).

### Worklist and Higher-Order Patterns
When constraints cannot be solved immediately (e.g., because they contain flex-flex or flex-rigid higher-order unification problems), they are deferred into a worklist. `Rel` handles higher-order pattern unification efficiently, reducing higher-order equations when patterns are linear.

```mermaid
graph TD
    subgraph "UnificationWorkspace"
      Prob["Relational Problem (EQ / SUB)"] --> RelCheck["FStarC.TypeChecker.Rel"]
      RelCheck --> IsPattern{"Higher-Order Pattern?"}
      IsPattern -- Yes --> SolvePattern["Solve via Pattern Unification"]
      IsPattern -- No --> Defer["Defer to Worklist / SMT"]
      SolvePattern --> UnionFind["FStarC.Syntax.Unionfind"]
    end
```
*Sources: [src/typechecker/FStarC.TypeChecker.Rel.fst:17-40](), [src/syntax/FStarC.Syntax.Syntax.fsti:68-78]()*(

---

## 4. Overload Resolution (`Overload`)

F* supports overloading of identifiers (such as arithmetic operators `+`, `-`, or user-defined overloaded functions). Overload resolution is handled by `FStarC.TypeChecker.Overload` (`[src/typechecker/FStarC.TypeChecker.Overload.fst]()`), which inspects candidate symbols matching an overloaded identifier, checks them against expected types using `TcTerm`, and selects the unique valid instance or inserts appropriate coercions.

*Sources: [src/typechecker/FStarC.TypeChecker.TcTerm.fst:50-55]()*

---

## 5. Reduction, Normalization, and Normalization-by-Evaluation (NBE)

F* features two primary reduction engines for evaluation and normalization of types and terms:

1. **Krivine Abstract Machine (KN)** (`FStarC.TypeChecker.Normalize`): Implements lazy and strong reduction (under binders) following Crégut's strongly reducing Krivine machine variants (`[src/typechecker/FStarC.TypeChecker.Normalize.fst:77-85]()`). It supports step flags such as `Beta`, `Iota`, `Zeta`, `Delta`, and primitive operations (`Primops`).
2. **Normalization-by-Evaluation (NBE)** (`FStarC.TypeChecker.NBE`): Evaluates F* terms by reflecting them into semantic values (`NBETerm`) and reifying them back to syntax when needed.

```mermaid
graph TD
    subgraph "NormalizationSubsystem"
      TermIn["Term / Type"] --> Choice{"Engine Selection"}
      Choice -- "KN Machine" --> Norm["FStarC.TypeChecker.Normalize.normalize"]
      Choice -- "NBE" --> NBE["FStarC.TypeChecker.NBE.normalize"]
      Norm --> Steps["Reduction Steps (Beta, Iota, Zeta, Delta)"]
      NBE --> Semantic["Semantic Domain (NBETerm)"]
      Semantic --> Reify["Reify to Term"]
    end
```
*Sources: [src/typechecker/FStarC.TypeChecker.Normalize.fst:75-85](), [src/typechecker/FStarC.TypeChecker.NBE.fst]()*

---

## 6. Syntax Hashing (`Syntax.Hash`)

Every term and computation node contains a structural hash code (`[src/syntax/FStarC.Syntax.Syntax.fst:180-187]()`). These hashes are computed bottom-up when nodes are constructed, combining the structural hashes of immediate subterms and components. This enables rapid syntactic equality tests and efficient memoization tables in the core typechecker and normalizer caches.

*Sources: [src/syntax/FStarC.Syntax.Syntax.fst:180-187]()*, [src/syntax/FStarC.Syntax.Hash.fst]()

---

# Page: SMT Encoding and Solver Interaction

# SMT Encoding and Solver Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scripts/query-stats.py](.scripts/query-stats.py)
- [.scripts/rename.sh](.scripts/rename.sh)
- [.scripts/rename_all.sh](.scripts/rename_all.sh)
- [examples/native_tactics/Pruning.fst](examples/native_tactics/Pruning.fst)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fst](src/smtencoding/FStarC.SMTEncoding.Encode.fst)
- [src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fst](src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fst)
- [src/smtencoding/FStarC.SMTEncoding.Env.fst](src/smtencoding/FStarC.SMTEncoding.Env.fst)
- [src/smtencoding/FStarC.SMTEncoding.ErrorReporting.fst](src/smtencoding/FStarC.SMTEncoding.ErrorReporting.fst)
- [src/smtencoding/FStarC.SMTEncoding.Pruning.fst](src/smtencoding/FStarC.SMTEncoding.Pruning.fst)
- [src/smtencoding/FStarC.SMTEncoding.Pruning.fsti](src/smtencoding/FStarC.SMTEncoding.Pruning.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Solver.fst](src/smtencoding/FStarC.SMTEncoding.Solver.fst)
- [src/smtencoding/FStarC.SMTEncoding.SolverState.fst](src/smtencoding/FStarC.SMTEncoding.SolverState.fst)
- [src/smtencoding/FStarC.SMTEncoding.SolverState.fsti](src/smtencoding/FStarC.SMTEncoding.SolverState.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Term.fst](src/smtencoding/FStarC.SMTEncoding.Term.fst)
- [src/smtencoding/FStarC.SMTEncoding.Term.fsti](src/smtencoding/FStarC.SMTEncoding.Term.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Util.fst](src/smtencoding/FStarC.SMTEncoding.Util.fst)
- [src/smtencoding/FStarC.SMTEncoding.Util.fsti](src/smtencoding/FStarC.SMTEncoding.Util.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Z3.fst](src/smtencoding/FStarC.SMTEncoding.Z3.fst)
- [src/smtencoding/FStarC.SMTEncoding.Z3.fsti](src/smtencoding/FStarC.SMTEncoding.Z3.fsti)
- [tests/micro-benchmarks/BvBinaryOps.fst](tests/micro-benchmarks/BvBinaryOps.fst)
- [ulib/FStar.BV.fst](ulib/FStar.BV.fst)
- [ulib/FStar.BV.fsti](ulib/FStar.BV.fsti)
- [ulib/FStar.Tactics.BV.fst](ulib/FStar.Tactics.BV.fst)

</details>



This page details the compiler subsystem responsible for translating F* typechecker proof goals (verification conditions) into SMT-LIB format, managing the Z3 solver process, performing context pruning, and analyzing query results and statistics.

---

## Purpose and Scope

The SMT encoding pipeline bridges F*'s dependent type system and effect logic with automated first-order theorem provers, primarily Z3. When F* typechecks a module or term, verification conditions (VCs) are dispatched through this pipeline. 

The subsystem spans several modules under `src/smtencoding/`:
- `FStarC.SMTEncoding.Term`: Defines the intermediate SMT term syntax trees, sorts, and declaration blocks.
- `FStarC.SMTEncoding.EncodeTerm` and `FStarC.SMTEncoding.Encode`: Translate F* syntax, types, and primitives into SMT-LIB assertions and function declarations.
- `FStarC.SMTEncoding.Pruning`: Prunes irrelevant top-level assumptions based on syntactic trigger occurrences.
- `FStarC.SMTEncoding.Solver` and `FStarC.SMTEncoding.Z3`: Manage Z3 process lifecycle, batch query blocks, rlimit translation, and error extraction.
- `FStarC.SMTEncoding.ErrorReporting`: Maps solver failures and model labels back to F* source locations.

---

## 1. SMT Term Representation and Architecture

F* uses an internal abstract syntax tree specifically tailored for SMT-LIB generation (`FStarC.SMTEncoding.Term`). Unlike standard string builders, terms are represented as algebraic data types (`term`, `decl`, `sort`) to enable hash-consing, caching, and structural manipulation.

### Sorts and Constructors

Basic sorts include `Bool_sort`, `Int_sort`, `String_sort`, `Term_sort` (the universal sort for boxed F* terms), `Fuel_sort`, `BitVec_sort`, `Array`, and `Arrow` [src/smtencoding/FStarC.SMTEncoding.Term.fsti:26-36](). To maximize performance and reduce OCaml heap overhead, term constructors are explicitly declared in curried form (`App`, `Quant`, `FreeV`) [src/smtencoding/FStarC.SMTEncoding.Term.fsti:112-130]().

### Thunking Nullary Constants

To prevent top-level nullary constants (e.g., `let n : u32 = 0ul`) from polluting the global SMT context with ground facts and triggering unnecessary recursive function expansions, F* thunks nullary constants at the SMT encoding level [src/smtencoding/FStarC.SMTEncoding.Term.fsti:69-132](). Instead of generating a ground declaration:
```smt
(declare-fun n () Term)
(assert (HasType n u32))
```
F* introduces a dummy argument and quantifies over it, ensuring facts become available only when the constant is explicitly referenced:
```smt
(declare-fun n (Dummy_sort) Term)
(assert (forall ((x Dummy_sort) (! (HasType (n x) u32) :pattern ((n x)))))
```

```mermaid
graph TB
    subgraph NaturalLanguageSpace["F* Proof Obligation Space"]
        A["F* VC / Term"]
    end
    subgraph CodeEntitySpace["FStarC.SMTEncoding Subsystem"]
        B["FStarC.SMTEncoding.Encode.encode_formula"]
        C["FStarC.SMTEncoding.EncodeTerm.encode_term"]
        D["FStarC.SMTEncoding.Term.term"]
    end
    A --> B
    B --> C
    C --> D
```
*Figure 1: Transition from F* syntax terms to SMT term AST nodes.*

Sources: `src/smtencoding/FStarC.SMTEncoding.Term.fsti`, `src/smtencoding/FStarC.SMTEncoding.Term.fst`, `src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fst`

---

## 2. Encoding F* Terms and Primitives

The translation from F* syntax to SMT declarations is handled by `FStarC.SMTEncoding.Encode` and `FStarC.SMTEncoding.EncodeTerm`.

### Normalization and Preamble

Before encoding, F* normalizes terms using specific reduction steps [src/smtencoding/FStarC.SMTEncoding.Encode.fst:51-60]() (such as eager unfolding, primitive operation expansion, and beta reduction, while excluding zeta-expansion to avoid non-termination):
```flet
let norm_before_encoding env t =
    let steps = [Env.Eager_unfolding;
                 Env.Simplify;
                 Env.Primops;
                 Env.Exclude Env.Zeta] in
    N.normalize steps env.tcenv t
```

### Primitives and Bitvectors

`FStarC.SMTEncoding.Encode.prims` defines encodings for arithmetic, boolean operations, and built-in theories [src/smtencoding/FStarC.SMTEncoding.Encode.fst:85-161](). Bit-vectors (`FStar.BV`) are mapped directly to SMT-LIB bitvector sorts and operations when their lengths are syntactic literals [ulib/FStar.BV.fsti:19-25]().

Sources: `src/smtencoding/FStarC.SMTEncoding.Encode.fst`, `src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fst`, `ulib/FStar.BV.fsti`

---

## 3. Context Pruning and Solver State

As modules grow large, feeding every top-level assumption to Z3 degrades performance. F* implements a context pruning algorithm in `FStarC.SMTEncoding.Pruning`.

### Pruning State and Triggers

Pruning tracks assumptions and their associated quantified triggers using `pruning_state` [src/smtencoding/FStarC.SMTEncoding.Pruning.fst:77-96]():
- `trigger_to_assumption`: Maps trigger symbol names to the assumptions that require them.
- `assumption_to_triggers`: Tracks remaining trigger disjuncts awaiting activation for each assumption.
- `ambients`: Assumptions with no triggers that are always included unless `--ext context_pruning_no_ambients` is enabled.

```mermaid
graph TB
    subgraph CodeEntitySpace["Context Pruning Engine"]
        PS["FStarC.SMTEncoding.Pruning.pruning_state"]
        T2A["trigger_to_assumption"]
        A2T["assumption_to_triggers"]
        SR["should_retain_assumption"]
    end
    PS --> T2A
    PS --> A2T
    T2A --> SR
    A2T --> SR
```
*Figure 2: Data structures in `FStarC.SMTEncoding.Pruning` managing assumption reachability.*

Sources: `src/smtencoding/FStarC.SMTEncoding.Pruning.fst`, `src/smtencoding/FStarC.SMTEncoding.Pruning.fsti`

---

## 4. Z3 Process Management and Query Execution

Once goals and shared contexts are encoded, `FStarC.SMTEncoding.Solver` and `FStarC.SMTEncoding.Z3` handle communication with the Z3 solver process.

### Process Initialization and Version Checking

Z3 is located via `FStarC.Find.Z3.locate_z3` and invoked with standard SMT2 flags [src/smtencoding/FStarC.SMTEncoding.Z3.fst:125-142](). Upon spawning, `check_z3version` queries the process name and version string to verify compatibility with the expected version specified in compiler options [src/smtencoding/FStarC.SMTEncoding.Z3.fst:157-186]().

### Goal Trees and Batched Query Blocks

Verification conditions are organized into goal trees (`goal_tree`) by `FStarC.SMTEncoding.Solver`. Shared contexts are pushed once, and individual leaf goals are wrapped in `goal_block` sequences containing fuel settings, negated goals, resource limits (`rlimit`), and `check-sat` commands [src/smtencoding/FStarC.SMTEncoding.Solver.fst:118-144]().

Resource limits are scaled via `convert_rlimit`, ensuring values remain within Z3's 32-bit unsigned integer bounds (`max_z3_rlimit = 4294967295`) [src/smtencoding/FStarC.SMTEncoding.Solver.fst:103-112]().

Sources: `src/smtencoding/FStarC.SMTEncoding.Solver.fst`, `src/smtencoding/FStarC.SMTEncoding.Z3.fst`

---

## 5. Error Reporting and Query Statistics

When Z3 returns `sat` or `unknown`, the solver subsystem extracts countermodels and generates actionable error reports.

### Error Analysis and Relational Hints

`FStarC.SMTEncoding.ErrorReporting` analyzes failed goals by inspecting model responses against labeled source positions (`Labeled` nodes in `term`) [src/smtencoding/FStarC.SMTEncoding.Term.fst:130](). It isolates failing branches and constructs detailed error diagnostics.

### Query Statistics Tooling

F* supports logging query metrics via `--query-stats` or `--print_z3_statistics`. The Python script `.scripts/query-stats.py` parses these outputs to rank queries by time, rlimit consumption, fuel usage, and success/failure tags [:.scripts/query-stats.py:10-31]().

Sources: `src/smtencoding/FStarC.SMTEncoding.ErrorReporting.fst`, `.scripts/query-stats.py`

---

# Page: Compiler Infrastructure and Diagnostics

# Compiler Infrastructure and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agents/FStarDev.md](.github/agents/FStarDev.md)
- [examples/layeredeffects/Queens.fst](examples/layeredeffects/Queens.fst)
- [examples/layeredeffects/Sec1.GST.fst](examples/layeredeffects/Sec1.GST.fst)
- [examples/layeredeffects/Sec2.IFC.fst](examples/layeredeffects/Sec2.IFC.fst)
- [pulse/CONTRIBUTING.md](pulse/CONTRIBUTING.md)
- [pulse/CONTRIBUTORS.txt](pulse/CONTRIBUTORS.txt)
- [pulse/README.md](pulse/README.md)
- [pulse/build/.gitignore](pulse/build/.gitignore)
- [pulse/mk/plugin.mk](pulse/mk/plugin.mk)
- [pulse/src/syntax_extension/Pulse.RuntimeUtils.fst](pulse/src/syntax_extension/Pulse.RuntimeUtils.fst)
- [src/basic/FStar.Issue-ocaml.fst](src/basic/FStar.Issue-ocaml.fst)
- [src/basic/FStar.Range.fst](src/basic/FStar.Range.fst)
- [src/basic/FStarC.Common.fst](src/basic/FStarC.Common.fst)
- [src/basic/FStarC.Common.fsti](src/basic/FStarC.Common.fsti)
- [src/basic/FStarC.Debug.fst](src/basic/FStarC.Debug.fst)
- [src/basic/FStarC.Debug.fsti](src/basic/FStarC.Debug.fsti)
- [src/basic/FStarC.Defensive.fst](src/basic/FStarC.Defensive.fst)
- [src/basic/FStarC.Errors.Issue.fst](src/basic/FStarC.Errors.Issue.fst)
- [src/basic/FStarC.Errors.fst](src/basic/FStarC.Errors.fst)
- [src/basic/FStarC.Errors.fsti](src/basic/FStarC.Errors.fsti)
- [src/basic/FStarC.Options.Ext.fst](src/basic/FStarC.Options.Ext.fst)
- [src/basic/FStarC.Order.fsti](src/basic/FStarC.Order.fsti)
- [src/basic/FStarC.Plugins.fst](src/basic/FStarC.Plugins.fst)
- [src/basic/FStarC.Range.Ops.fst](src/basic/FStarC.Range.Ops.fst)
- [src/basic/FStarC.Range.Ops.fsti](src/basic/FStarC.Range.Ops.fsti)
- [src/basic/FStarC.Range.Type.fst](src/basic/FStarC.Range.Type.fst)
- [src/basic/FStarC.Range.Type.fsti](src/basic/FStarC.Range.Type.fsti)
- [src/basic/FStarC.SmallInt-ocaml.fst](src/basic/FStarC.SmallInt-ocaml.fst)
- [src/basic/FStarC.SmallInt.fsti](src/basic/FStarC.SmallInt.fsti)
- [src/basic/FStarC.Timing.fsti](src/basic/FStarC.Timing.fsti)
- [src/class/FStarC.Class.Binders.fsti](src/class/FStarC.Class.Binders.fsti)
- [src/class/FStarC.Class.Deq.fst](src/class/FStarC.Class.Deq.fst)
- [src/class/FStarC.Class.Deq.fsti](src/class/FStarC.Class.Deq.fsti)
- [src/class/FStarC.Class.HasRange.fsti](src/class/FStarC.Class.HasRange.fsti)
- [src/class/FStarC.Class.Monoid.fsti](src/class/FStarC.Class.Monoid.fsti)
- [src/data/FStarC.AVLMap.fst](src/data/FStarC.AVLMap.fst)
- [src/data/FStarC.AVLMap.fsti](src/data/FStarC.AVLMap.fsti)
- [src/data/FStarC.CList.fst](src/data/FStarC.CList.fst)
- [src/data/FStarC.CList.fsti](src/data/FStarC.CList.fsti)
- [src/data/FStarC.HashMap.fst](src/data/FStarC.HashMap.fst)
- [src/data/FStarC.HashMap.fsti](src/data/FStarC.HashMap.fsti)
- [src/data/FStarC.PIMap.fst](src/data/FStarC.PIMap.fst)
- [src/data/FStarC.PIMap.fsti](src/data/FStarC.PIMap.fsti)
- [src/data/FStarC.PSMap.fst](src/data/FStarC.PSMap.fst)
- [src/data/FStarC.PSMap.fsti](src/data/FStarC.PSMap.fsti)
- [src/data/FStarC.Path.fst](src/data/FStarC.Path.fst)
- [src/data/FStarC.Path.fsti](src/data/FStarC.Path.fsti)
- [src/data/FStarC.RBSet.fst](src/data/FStarC.RBSet.fst)
- [src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fsti](src/smtencoding/FStarC.SMTEncoding.EncodeTerm.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Solver.Cache.fst](src/smtencoding/FStarC.SMTEncoding.Solver.Cache.fst)
- [src/syntax/FStarC.Syntax.Hash.fst](src/syntax/FStarC.Syntax.Hash.fst)
- [src/syntax/FStarC.Syntax.Hash.fsti](src/syntax/FStarC.Syntax.Hash.fsti)
- [src/tactics/FStarC.Tactics.Printing.fst](src/tactics/FStarC.Tactics.Printing.fst)
- [src/tactics/FStarC.Tactics.Printing.fsti](src/tactics/FStarC.Tactics.Printing.fsti)
- [src/tests/FStarC.Tests.Data.fst](src/tests/FStarC.Tests.Data.fst)
- [ulib/FStar.Parse-model.fst](ulib/FStar.Parse-model.fst)
- [ulib/experimental/FStar.Reflection.Typing.Builtins.fst](ulib/experimental/FStar.Reflection.Typing.Builtins.fst)

</details>



The compiler infrastructure layer provides shared foundational utilities that support all phases of the FStarC compiler pipeline. This includes precise source-range tracking, a flexible debugging and option-extension framework, typeclass-style interfaces (`src/class`), efficient specialized data structures (`src/data`), a robust error and issue reporting system (`FStarC.Errors`), and dynamic plugin loading facilities (`FStarC.Plugins`).

---

## 1. Error Codes, Issue Reporting, and Diagnostics (`FStarC.Errors`)

FStarC manages warnings, errors, and informational notes through a centralized reporting module defined in `FStarC.Errors`. Issues are categorized by an `error_code`, an `issue_level` (`ENotImplemented`, `EInfo`, `EWarning`, `EError`), source positioning via `Range.t`, and an optional error context stack.

The core data structures and handlers are defined with distinct interfaces for recording and handling issues:

```fstar
type error_handler = {
    eh_name: string; 
    eh_add_one: issue -> ML unit;
    eh_count_errors: unit -> ML int;
    eh_report: unit -> ML (list issue);
    eh_clear: unit -> ML unit
}
```
* `[src/basic/FStarC.Errors.fsti:73-79]()`

Issues can be raised as fatal exceptions (`Error` or `Stop`), logged without termination (`log_issue`), or emitted conditionally based on debugging configuration (`diag`, `info`):

```fstar
val raise_error
  (#pos_t:Type0) {| hasRange pos_t |} (pos : pos_t)
  (code : error_code)
  (#msg_t:_ ) {| is_error_message msg_t |} (msg : msg_t)
  : ML 'a

val log_issue
  (#pos_t:Type0) {| hasRange pos_t |} (pos : pos_t)
  (code : error_code)
  (#msg_t:_ ) {| is_error_message msg_t |} (msg : msg_t)
  : ML unit
```
* `[src/basic/FStarC.Errors.fsti:125-135]()`

JSON serialization of issues is natively supported for IDE integration (such as VS Code or the JSON query protocol):

```fstar
let json_of_issue issue =
    JsonAssoc [
        "msg",    json_of_error_message issue.issue_msg;
        "level",  json_of_issue_level issue.issue_level;
        "range",  Option.dflt JsonNull (json_of_range <$> Option.map Range.refind_range issue.issue_range);
        "number", Option.dflt JsonNull (JsonInt <$> issue.issue_number);
        "ctx",    JsonList (JsonStr <$> issue.issue_ctx);
    ]
```
* `[src/basic/FStarC.Errors.fst:127-134]()`

### Error Reporting Pipeline

```mermaid
graph TD
  Caller["CodeSite (TcTerm / ToSyntax)"] -->| "raise_error / log_issue" | ErrorsMod["FStarC.Errors"]
  ErrorsMod -->| "Check --warn_error flags" | Handler["error_handler (default_handler)"]
  Handler -->| "Batch Mode" | StdErr["Console / Pprint Renderer"]
  Handler -->| "Interactive / IDE Mode" | JSON["json_of_issue"]
  JSON --> IDE["JSON Query Protocol / IDE Client"]

  subs["Sources: src/basic/FStarC.Errors.fst, src/basic/FStarC.Errors.fsti"]
```
*Sources: `[src/basic/FStarC.Errors.fst:120-134]`, `[src/basic/FStarC.Errors.fsti:73-138]()`*

---

## 2. Ranges and Source Positioning (`FStarC.Range`)

Source tracking is handled via `FStarC.Range` (backed by `FStarC.Range.Type` and `FStarC.Range.Ops`). A range represents a contiguous span in a source file, distinguishing between *definition ranges* (`def_range`) and *use ranges* (`use_range`).

* **`Range.t`**: Encapsulates file name, start line/column, and end line/column.
* **Error Bounding**: The compiler supports scoping ranges via `with_error_bound`, ensuring that diagnostics triggered inside helper functions do not accidentally leak out past enclosing declaration boundaries.

*Sources: `[src/basic/FStarC.Errors.fst:41-54]`, `[src/basic/FStarC.Errors.fsti:31-43]()`*

---

## 3. Debugging Toggles and Extended Options (`FStarC.Debug`, `FStarC.Options.Ext`)

### Debugging (`FStarC.Debug`)
Fine-grained logging and tracing are managed through named toggles and verbosity levels. The module maintains a persistent map of boolean flags alongside global verbosity counters (`dbg_level`).

```fstar
type saved_state = {
  toggles : list (string & bool);
  any     : bool;
  all     : bool;
  level   : int;
}
```
* `[src/basic/FStarC.Debug.fst:28-33]()`

Toggles can be queried dynamically via `FStarC.Debug.get_toggle`, which registers new debugging keys on-demand if they have not been explicitly initialized:
```fstar
let get_toggle (k : string) =
  match PSMap.try_find !toggle_list k with
  | Some r -> r
  | None -> register_toggle k
```
* `[src/basic/FStarC.Debug.fst:49-53]()`

### Extended Options (`FStarC.Options.Ext`)
Compiler feature flags and experimental options are stored in `FStarC.Options.Ext` using a persistent string map (`psmap`). Default extension flags include `context_pruning`, `prune_decls`, and `fly_deps`:

```fstar
let defaults = [
  ("context_pruning", "true");
  ("prune_decls", "true");
  ("fly_deps", "true")
]
```
* `[src/basic/FStarC.Options.Ext.fst:27-31]()`

*Sources: `[src/basic/FStarC.Debug.fst:22-65]`, `[src/basic/FStarC.Options.Ext.fst:23-38]()`*

---

## 4. Typeclass Infrastructure (`src/class`)

To avoid heavy functor-based boilerplate, FStarC makes internal use of typeclass-style dictionary passing (modeled in `src/class`). Key classes include decidable equality (`Deq`), hashing (`Hashable`), formatting/showing (`Show`), and range extraction (`HasRange`).

For example, syntax elements instantiate hashable and deq classes to enable efficient term map lookups:
```fstar
instance val hashable_term : hashable term
instance val deq_term : FStarC.Class.Deq.deq term
```
* `[src/syntax/FStarC.Syntax.Hash.fsti:44-57]()`

*Sources: `[src/syntax/FStarC.Syntax.Hash.fsti:40-57]()`*

---

## 5. High-Performance Data Structures (`src/data`)

The `src/data` directory provides specialized, high-performance collections tailored for compiler workloads:

| Data Structure Module | Underlying Representation / Purpose |
| :--- | :--- |
| `FStarC.PSMap` | Persistent string map used for environment bindings, options, and debug toggles. |
| `FStarC.HashMap` | Mutable hash maps for fast caching during typechecking and SMT encoding. |
| `FStarC.AVLMap` | Ordered balanced trees used when deterministic iteration order is required. |
| `FStarC.PIMap` | Persistent integer-indexed map for fast indexing of terms and identifiers. |

*Sources: `[src/data/FStarC.PSMap.fsti]`, `[src/data/FStarC.HashMap.fsti]`, `[src/data/FStarC.AVLMap.fsti]()`*

---

## 6. Plugin Loading and Dynamic Extension (`FStarC.Plugins`)

FStarC supports loading external OCaml plugins dynamically (such as native tactic plugins and the Pulse separation logic checker). The `FStarC.Plugins` module wraps OCaml's `Dynlink` mechanism to load compiled `.cmxs` libraries at runtime.

### Plugin Loading Architecture

```mermaid
graph TD
  CLI["FStarC.Main / Options"] -->| "--load plugin.cmxs" | PluginsMod["FStarC.Plugins"]
  PluginsMod -->| "Dynlink.loadfile" | OCamlRuntime["OCaml Native Dynlink Engine"]
  OCamlRuntime -->| "Register Callbacks" | Checker["Pulse.Main / External Tactic Plugin"]
  Checker -->| "Inject Decl Parsers / Checkers" | CompilerPipeline["FStarC.Parser / TypeChecker"]

  subs["Sources: src/basic/FStarC.Plugins.fst, pulse/src/syntax_extension/"]
```
*Sources: `[src/basic/FStarC.Plugins.fst]()`, `pulse/CONTRIBUTING.md:73-105()`*

---

# Page: Proof Automation: Tactics and Metaprogramming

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

# Page: Tactics System Core

# Tactics System Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tactics/Easy.fst](examples/tactics/Easy.fst)
- [examples/tactics/Logic.fst](examples/tactics/Logic.fst)
- [examples/tactics/RewriteTactic.fst](examples/tactics/RewriteTactic.fst)
- [examples/tactics/Simplifier.fst](examples/tactics/Simplifier.fst)
- [examples/tactics/Tautology.fst](examples/tactics/Tautology.fst)
- [src/basic/FStarC.BaseTypes-c.cherry.fst](src/basic/FStarC.BaseTypes-c.cherry.fst)
- [src/basic/FStarC.BaseTypes-ocaml.fst](src/basic/FStarC.BaseTypes-ocaml.fst)
- [src/basic/FStarC.BaseTypes.fsti](src/basic/FStarC.BaseTypes.fsti)
- [src/basic/FStarC.Option.fst](src/basic/FStarC.Option.fst)
- [src/basic/FStarC.Order.fst](src/basic/FStarC.Order.fst)
- [src/basic/FStarC.Thunk.fst](src/basic/FStarC.Thunk.fst)
- [src/basic/FStarC.Util-c.cherry.fst](src/basic/FStarC.Util-c.cherry.fst)
- [src/data/FStarC.Writer.fst](src/data/FStarC.Writer.fst)
- [src/syntax/FStarC.Syntax.Embeddings.fst](src/syntax/FStarC.Syntax.Embeddings.fst)
- [src/syntax/FStarC.Syntax.Embeddings.fsti](src/syntax/FStarC.Syntax.Embeddings.fsti)
- [src/tactics/FStarC.Tactics.Hooks.fst](src/tactics/FStarC.Tactics.Hooks.fst)
- [src/tactics/FStarC.Tactics.Hooks.fsti](src/tactics/FStarC.Tactics.Hooks.fsti)
- [src/tactics/FStarC.Tactics.Monad.fst](src/tactics/FStarC.Tactics.Monad.fst)
- [src/typechecker/FStarC.TypeChecker.Cfg.fst](src/typechecker/FStarC.TypeChecker.Cfg.fst)
- [src/typechecker/FStarC.TypeChecker.Cfg.fsti](src/typechecker/FStarC.TypeChecker.Cfg.fsti)
- [src/typechecker/FStarC.TypeChecker.Positivity.fsti](src/typechecker/FStarC.TypeChecker.Positivity.fsti)
- [src/typechecker/FStarC.TypeChecker.TcInductive.fsti](src/typechecker/FStarC.TypeChecker.TcInductive.fsti)
- [src/typechecker/FStarC.TypeChecker.TermEqAndSimplify.fst](src/typechecker/FStarC.TypeChecker.TermEqAndSimplify.fst)
- [tests/custard/CherryBoxedAttr.fst](tests/custard/CherryBoxedAttr.fst)
- [tests/custard/CherryBoxedAttr.out.expected](tests/custard/CherryBoxedAttr.out.expected)
- [tests/custard/fstarcutil/CherryFStarCUtil.fst](tests/custard/fstarcutil/CherryFStarCUtil.fst)
- [tests/tactics/Destruct.fst](tests/tactics/Destruct.fst)
- [tests/tactics/ExactObligation.fst](tests/tactics/ExactObligation.fst)
- [tests/tactics/NonTot.fst](tests/tactics/NonTot.fst)
- [tests/tactics/PoseLemma.fst](tests/tactics/PoseLemma.fst)
- [tests/tactics/Raise.fst](tests/tactics/Raise.fst)
- [tests/tactics/TacF.fst](tests/tactics/TacF.fst)
- [ulib/FStar.Pervasives.fst](ulib/FStar.Pervasives.fst)
- [ulib/FStar.Pervasives.fsti](ulib/FStar.Pervasives.fsti)
- [ulib/FStar.Reflection.Formula.fst](ulib/FStar.Reflection.Formula.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fst](ulib/FStar.ReflexiveTransitiveClosure.fst)
- [ulib/FStar.ReflexiveTransitiveClosure.fsti](ulib/FStar.ReflexiveTransitiveClosure.fsti)
- [ulib/FStar.Tactics.Builtins.fsti](ulib/FStar.Tactics.Builtins.fsti)
- [ulib/FStar.Tactics.Derived.fst](ulib/FStar.Tactics.Derived.fst)
- [ulib/FStar.Tactics.Easy.fst](ulib/FStar.Tactics.Easy.fst)
- [ulib/FStar.Tactics.Easy.fsti](ulib/FStar.Tactics.Easy.fsti)
- [ulib/FStar.Tactics.Effect.fst](ulib/FStar.Tactics.Effect.fst)
- [ulib/FStar.Tactics.Effect.fsti](ulib/FStar.Tactics.Effect.fsti)
- [ulib/FStar.Tactics.LaxTermEq.fsti](ulib/FStar.Tactics.LaxTermEq.fsti)
- [ulib/FStar.Tactics.Logic.Lemmas.fst](ulib/FStar.Tactics.Logic.Lemmas.fst)
- [ulib/FStar.Tactics.Logic.Lemmas.fsti](ulib/FStar.Tactics.Logic.Lemmas.fsti)
- [ulib/FStar.Tactics.Logic.fst](ulib/FStar.Tactics.Logic.fst)
- [ulib/FStar.Tactics.PatternMatching.fst](ulib/FStar.Tactics.PatternMatching.fst)
- [ulib/FStar.Tactics.Simplifier.fst](ulib/FStar.Tactics.Simplifier.fst)
- [ulib/FStar.Tactics.V2.Derived.fst](ulib/FStar.Tactics.V2.Derived.fst)
- [ulib/FStar.Tactics.V2.Logic.fst](ulib/FStar.Tactics.V2.Logic.fst)
- [ulib/FStar.Tactics.V2.Logic.fsti](ulib/FStar.Tactics.V2.Logic.fsti)
- [ulib/FStar.Tactics.V2.fsti](ulib/FStar.Tactics.V2.fsti)

</details>



The tactics system provides F*'s primary mechanism for proof automation and metaprogramming. It enables users to write custom proof procedures in F* itself, inspecting and manipulating proof goals programmatically rather than relying solely on SMT solving. The system includes both built-in primitives for common operations and a rich V2 API for derived tactics and typechecker hooks.

## TAC Effect and Tactic Monad

The tactics system is built around the `Tac` monad and the `TAC` effect, which provides controlled access to proof state manipulation. The core effect infrastructure defines the tactic representation as a function from proof states to a divergent or total result.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        TacEffect["ulib/FStar.Tactics.Effect.fsti:Tac"]
        TacRepr["ulib/FStar.Tactics.Effect.fsti:tac_repr"]
        TacReturn["ulib/FStar.Tactics.Effect.fsti:tac_return"]
        TacBind["ulib/FStar.Tactics.Effect.fsti:tac_binds"]
        TACEffect["ulib/FStar.Tactics.Effect.fsti:TAC"]
    end
    
    subgraph "Natural_Language_Space"
        TacticMonad["Tactic Monad (TAC)"]
        StateTransformer["ProofState Transformer Function"]
        MonadicOperations["Return and Bind Combinators"]
    end
    
    TacticMonad --> TacEffect
    StateTransformer --> TacRepr
    MonadicOperations --> TacReturn
    MonadicOperations --> TacBind
    TacEffect --> TACEffect
```

Sources: [ulib/FStar.Tactics.Effect.fsti:24-48]()

The `FStar.Tactics.Effect` module defines the core representation where a tactic of type `Tac a` is represented under the hood as `ref_proofstate -> Dv a`:

| Entity | Code Symbol | Role / Definition |
|--------|-------------|-------------------|
| Tactic Representation | `tac_repr` | `let tac_repr (a:Type) : Type = ref_proofstate -> Dv a` [ulib/FStar.Tactics.Effect.fsti:28-28]() |
| Monadic Return | `tac_return` | `let tac_return (a:Type) (x:a) : tac_repr a = fun _ -> x` [ulib/FStar.Tactics.Effect.fsti:31-33]() |
| Monadic Bind | `tac_bind` | `let tac_bind (a:Type) (b:Type) (t1:tac_repr a) (t2:(a -> tac_repr b)) : tac_repr b` [ulib/FStar.Tactics.Effect.fsti:36-40]() |
| TAC Effect | `TAC` | Reflectable effect declared via `effect { TAC with { repr = tac_repr; ... } }` [ulib/FStar.Tactics.Effect.fsti:45-47]() |

Sources: [ulib/FStar.Tactics.Effect.fsti:24-47]()

## Proof States and Goals

Tactics operate on an implicit proof state containing active goals, SMT goals, and typing environments. The V2 derived API exposes functions to inspect and manipulate these goals directly.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        GoalsFn["ulib/FStar.Tactics.V2.Derived.fst:goals"]
        CurGoalFn["ulib/FStar.Tactics.V2.Derived.fst:cur_goal"]
        CurEnvFn["ulib/FStar.Tactics.V2.Derived.fst:cur_env"]
        CurWitnessFn["ulib/FStar.Tactics.V2.Derived.fst:cur_witness"]
        DismissFn["ulib/FStar.Tactics.V2.Derived.fst:dismiss"]
        LaterFn["ulib/FStar.Tactics.V2.Derived.fst:later"]
    end
    
    subgraph "Natural_Language_Space"
        GoalInspection["Goal Inspection & Navigation"]
        GoalManipulation["Goal Queue Reordering & Dropping"]
    end
    
    GoalInspection --> GoalsFn
    GoalInspection --> CurGoalFn
    GoalInspection --> CurEnvFn
    GoalInspection --> CurWitnessFn
    GoalManipulation --> DismissFn
    GoalManipulation --> LaterFn
```

Sources: [ulib/FStar.Tactics.V2.Derived.fst:61-191]()

Key operations provided for proof state and goal management in `FStar.Tactics.V2.Derived`:
- `goals ()`: Returns the list of active goals `[ulib/FStar.Tactics.V2.Derived.fst:61-61]()`.
- `cur_goal ()`: Retrieves the formula type of the current active goal `[ulib/FStar.Tactics.V2.Derived.fst:105-106]()`.
- `cur_env ()`: Obtains the typing context environment of the current goal `[ulib/FStar.Tactics.V2.Derived.fst:102-103]()`.
- `cur_witness ()`: Returns the witness term being synthesized `[ulib/FStar.Tactics.V2.Derived.fst:108-109]()`.
- `dismiss ()`: Drops the current goal from the active list `[ulib/FStar.Tactics.V2.Derived.fst:149-152]()`.
- `later ()`: Pushes the current goal to the back of the goal queue `[ulib/FStar.Tactics.V2.Derived.fst:188-191]()`.

Sources: [ulib/FStar.Tactics.V2.Derived.fst:61-191]()

## Primitive Builtins and Derived Tactics

Primitive builtins implement foundational reasoning steps such as reflexivity (`trefl`), normalization (`norm`), lemma application (`apply_lemma`), and term rewriting (`rewrite`). These are wrapped and extended by derived tactics in `FStar.Tactics.V2.Derived`.

```mermaid
graph TD
    subgraph "Derived Tactics & Builtins"
        Exact["exact (t: term)"]
        ExactRef["exact_with_ref (t: term)"]
        Apply["apply (t: term)"]
        ApplyLemma["apply_lemma (t: term)"]
        Trivial["trivial ()"]
        Smt["smt ()"]
    end
    
    subgraph "Primitive Operations"
        TExact["t_exact"]
        TApply["t_apply"]
        Normalize["norm steps"]
        Trefl["trefl"]
    end
    
    Exact --> TExact
    ExactRef --> TExact
    Apply --> TApply
    ApplyLemma --> TApply
    Trivial --> Normalize
    Smt --> DismissFn["set_goals / set_smt_goals"]
```

Sources: [ulib/FStar.Tactics.V2.Derived.fst:124-183]()

The derived library establishes convenient combinators over primitive solver and unification actions:
- `exact (t : term)`: Solves the current goal if `t` has exact type compatibility [ulib/FStar.Tactics.V2.Derived.fst:124-125]().
- `apply (t : term)`: Attempts to produce a solution by applying `t` with generated argument sub-goals [ulib/FStar.Tactics.V2.Derived.fst:197-198]().
- `trivial ()`: Attempts to clear trivial `True` propositions using normalization and exact match [ulib/FStar.Tactics.V2.Derived.fst:133-138]().
- `smt ()`: Dumps the current goal into the SMT proof queue for solver dispatch [ulib/FStar.Tactics.V2.Derived.fst:176-183]().

Sources: [ulib/FStar.Tactics.V2.Derived.fst:124-198]()

## Tactic Hooks into the Typechecker

Tactics integrate into F*'s compiler pipeline via specialized effect combinators and attributes that execute metaprograms during typechecking, rewriting, and preprocessing phases.

```mermaid
graph TD
    subgraph "Typechecker Hooks"
        WithTactic["with_tactic (t: unit -> Tac unit) (p: prop)"]
        RewriteWithTactic["rewrite_with_tactic (t: unit -> Tac unit) (x: a)"]
        SynthByTactic["synth_by_tactic (#t: Type) (t: unit -> Tac unit)"]
        AssertByTactic["assert_by_tactic (p: prop) (t: unit -> Tac unit)"]
        PreprocessWith["preprocess_with (tau: term -> Tac term)"]
        PostprocessWith["postprocess_with (tau: unit -> Tac unit)"]
    end
    
    subgraph "Execution Phases"
        Typechecking["Term Typechecking & Elaboration"]
        Extraction["Pre-Extraction Optimization"]
        Synthesis["Hole Synthesis via Metaprograms"]
    end
    
    WithTactic --> Typechecking
    RewriteWithTactic --> Typechecking
    SynthByTactic --> Synthesis
    AssertByTactic --> Typechecking
    PreprocessWith --> Typechecking
    PostprocessWith --> Extraction
```

Sources: [ulib/FStar.Tactics.Effect.fsti:90-148]()

Summary of typechecker hooks defined in `FStar.Tactics.Effect`:
- `with_tactic t p`: Associates a tactic `t` to prove proposition `p` during type checking [ulib/FStar.Tactics.Effect.fsti:90-90]().
- `rewrite_with_tactic t x`: Generates a unification variable equation for `x` and executes `t` to rewrite it [ulib/FStar.Tactics.Effect.fsti:92-97]().
- `synth_by_tactic t`: Invokes a tactic to synthesize a term inhabiting type `t` [ulib/FStar.Tactics.Effect.fsti:99-105]().
- `preprocess_with tau`: Hook to preprocess top-level definitions before typechecking [ulib/FStar.Tactics.Effect.fsti:131-134]().
- `postprocess_with tau`: Hook to postprocess definitions after typechecking prior to extraction [ulib/FStar.Tactics.Effect.fsti:136-143]().

Sources: [ulib/FStar.Tactics.Effect.fsti:90-148]()

## V2 API and Domain-Specific Tactics

The V2 tactics API forms the stable foundation for advanced proof automation libraries, including pattern matching, canonicalization, and correct-by-construction logical simplification.

```mermaid
graph TD
    subgraph "V2 Extensions & Libraries"
        PatternMatching["FStar.Tactics.PatternMatching"]
        Simplifier["FStar.Tactics.Simplifier"]
        DerivedV2["FStar.Tactics.V2.Derived"]
        LogicV2["FStar.Tactics.V2.Logic"]
    end
    
    subgraph "Capabilities"
        GPM["Generalized Pattern Matching (gpm)"]
        SimplifyPoint["simplify_point & logical congruence"]
        GoalUtils["hypothesis handling & inversion"]
    end
    
    PatternMatching --> GPM
    Simplifier --> SimplifyPoint
    DerivedV2 --> GoalUtils
    LogicV2 --> GoalUtils
```

Sources: [ulib/FStar.Tactics.PatternMatching.fst:102-120](), [ulib/FStar.Tactics.Simplifier.fst:185-205](), [ulib/FStar.Tactics.V2.Derived.fst:16-29]()

- **Pattern Matching (`FStar.Tactics.PatternMatching`)**: Provides advanced syntactic destructors and generalized pattern-matching combinators (`gpm`) to inspect term syntax trees without writing tedious manual discriminator chains [ulib/FStar.Tactics.PatternMatching.fst:102-120]().
- **Logical Simplifier (`FStar.Tactics.Simplifier`)**: Implements correct-by-construction formula simplification (`simplify_point`) using explicit propositional equivalence lemmas (`and_cong`, `or_cong`, `imp_cong`) rather than relying on unverified normalizer rewrites [ulib/FStar.Tactics.Simplifier.fst:103-135]().

Sources: [ulib/FStar.Tactics.PatternMatching.fst:100-120](), [ulib/FStar.Tactics.Simplifier.fst:100-135]()

---

# Page: Reflection API and Named Views

# Reflection API and Named Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dsls/README.txt](examples/dsls/README.txt)
- [src/reflection/FStarC.Reflection.V2.Builtins.fst](src/reflection/FStarC.Reflection.V2.Builtins.fst)
- [src/reflection/FStarC.Reflection.V2.Builtins.fsti](src/reflection/FStarC.Reflection.V2.Builtins.fsti)
- [src/reflection/FStarC.Reflection.V2.Constants.fst](src/reflection/FStarC.Reflection.V2.Constants.fst)
- [src/reflection/FStarC.Reflection.V2.Data.fsti](src/reflection/FStarC.Reflection.V2.Data.fsti)
- [src/reflection/FStarC.Reflection.V2.Embeddings.fst](src/reflection/FStarC.Reflection.V2.Embeddings.fst)
- [src/reflection/FStarC.Reflection.V2.Interpreter.fst](src/reflection/FStarC.Reflection.V2.Interpreter.fst)
- [src/reflection/FStarC.Reflection.V2.NBEEmbeddings.fst](src/reflection/FStarC.Reflection.V2.NBEEmbeddings.fst)
- [src/tactics/FStarC.Tactics.Types.Reflection.fst](src/tactics/FStarC.Tactics.Types.Reflection.fst)
- [src/tactics/FStarC.Tactics.Types.Reflection.fsti](src/tactics/FStarC.Tactics.Types.Reflection.fsti)
- [tests/micro-benchmarks/BinderAttributes.fst](tests/micro-benchmarks/BinderAttributes.fst)
- [tests/micro-benchmarks/MultipleAttributesBinder.fst](tests/micro-benchmarks/MultipleAttributesBinder.fst)
- [tests/micro-benchmarks/RecordFieldAttributes.fst](tests/micro-benchmarks/RecordFieldAttributes.fst)
- [tests/micro-benchmarks/RefNew.fst](tests/micro-benchmarks/RefNew.fst)
- [tests/tactics/Coercions.fst](tests/tactics/Coercions.fst)
- [tests/tactics/CompRoundTrip.fst](tests/tactics/CompRoundTrip.fst)
- [tests/tactics/InspectEffComp.fst](tests/tactics/InspectEffComp.fst)
- [tests/tactics/LN.fst](tests/tactics/LN.fst)
- [tests/tactics/NamedViewCtor.fst](tests/tactics/NamedViewCtor.fst)
- [tests/tactics/Quals.fst](tests/tactics/Quals.fst)
- [tests/tactics/ReflectionMisc.fst](tests/tactics/ReflectionMisc.fst)
- [tests/tactics/Splice.fst](tests/tactics/Splice.fst)
- [tests/tactics/Test.LaxTermEq.fst](tests/tactics/Test.LaxTermEq.fst)
- [tests/vale/X64.Poly1305.Math_i.fsti](tests/vale/X64.Poly1305.Math_i.fsti)
- [tests/vale/X64.Vale.Decls.fst](tests/vale/X64.Vale.Decls.fst)
- [tests/vale/X64.Vale.Decls.fsti](tests/vale/X64.Vale.Decls.fsti)
- [ulib/FStar.Math.Euclid.fst](ulib/FStar.Math.Euclid.fst)
- [ulib/FStar.Math.Euclid.fsti](ulib/FStar.Math.Euclid.fsti)
- [ulib/FStar.Math.Fermat.fst](ulib/FStar.Math.Fermat.fst)
- [ulib/FStar.Math.Fermat.fsti](ulib/FStar.Math.Fermat.fsti)
- [ulib/FStar.OrdSet.fst](ulib/FStar.OrdSet.fst)
- [ulib/FStar.Reflection.TermEq.Simple.fst](ulib/FStar.Reflection.TermEq.Simple.fst)
- [ulib/FStar.Reflection.TermEq.Simple.fsti](ulib/FStar.Reflection.TermEq.Simple.fsti)
- [ulib/FStar.Reflection.TermEq.fst](ulib/FStar.Reflection.TermEq.fst)
- [ulib/FStar.Reflection.TermEq.fsti](ulib/FStar.Reflection.TermEq.fsti)
- [ulib/FStar.Reflection.TermSpec.Lemmas.fst](ulib/FStar.Reflection.TermSpec.Lemmas.fst)
- [ulib/FStar.Reflection.TermSpec.Lemmas.fsti](ulib/FStar.Reflection.TermSpec.Lemmas.fsti)
- [ulib/FStar.Reflection.TermSpec.fst](ulib/FStar.Reflection.TermSpec.fst)
- [ulib/FStar.Reflection.V2.Compare.fst](ulib/FStar.Reflection.V2.Compare.fst)
- [ulib/FStar.Reflection.V2.Compare.fsti](ulib/FStar.Reflection.V2.Compare.fsti)
- [ulib/FStar.Reflection.V2.Formula.fst](ulib/FStar.Reflection.V2.Formula.fst)
- [ulib/FStar.Stubs.Reflection.V2.Builtins.fsti](ulib/FStar.Stubs.Reflection.V2.Builtins.fsti)
- [ulib/FStar.Stubs.Reflection.V2.Data.fsti](ulib/FStar.Stubs.Reflection.V2.Data.fsti)
- [ulib/FStar.Stubs.Tactics.Types.Reflection.fsti](ulib/FStar.Stubs.Tactics.Types.Reflection.fsti)
- [ulib/FStar.Stubs.Tactics.Types.fsti](ulib/FStar.Stubs.Tactics.Types.fsti)
- [ulib/FStar.Tactics.LaxTermEq.fst](ulib/FStar.Tactics.LaxTermEq.fst)
- [ulib/FStar.Tactics.NamedView.fst](ulib/FStar.Tactics.NamedView.fst)
- [ulib/FStar.Tactics.NamedView.fsti](ulib/FStar.Tactics.NamedView.fsti)
- [ulib/FStar.Tactics.Print.fst](ulib/FStar.Tactics.Print.fst)
- [ulib/FStar.Tactics.V2.Bare.fsti](ulib/FStar.Tactics.V2.Bare.fsti)
- [ulib/FStar.Tactics.Visit.fst](ulib/FStar.Tactics.Visit.fst)
- [ulib/experimental/FStar.Reflection.Typing.Denote.fst](ulib/experimental/FStar.Reflection.Typing.Denote.fst)
- [ulib/experimental/FStar.Reflection.Typing.fst](ulib/experimental/FStar.Reflection.Typing.fst)
- [ulib/experimental/FStar.Reflection.Typing.fsti](ulib/experimental/FStar.Reflection.Typing.fsti)

</details>



## Purpose and Scope
This page documents F*'s Reflection API (Reflection V2), which enables metaprograms running within the tactic and meta-DSL monads to inspect, construct, manipulate, and type-check F* syntax terms at compile time. We cover low-level term reflection primitives (`inspect`/`pack`), V2 compiler builtins and embeddings, the `NamedView` layer for managing bound variables, structural term equality, the experimental reflection typing framework (`FStar.Reflection.Typing`), and code synthesis via splicing.

Sources: `[ulib/experimental/FStar.Reflection.Typing.fsti:17-28]`, `[ulib/FStar.Tactics.NamedView.fsti:25-35]()`

---

## 1. Term Reflection: `inspect` and `pack`

The core mechanism of F* reflection is the bidirectional translation between opaque compiler syntax terms (`term`) and transparent algebraic data types (`term_view`). 

- `inspect`: Deconstructs a `term` into its syntactic view (`term_view`), exposing nodes such as applications (`Tv_App`), abstractions (`Tv_Abs`), variables (`Tv_Var`, `Tv_BVar`, `Tv_FVar`), and constants (`Tv_Const`).
- `pack`: Reconstructs a `term` from a given `term_view`.

The reflection framework guarantees round-trip properties across all syntactic categories (terms, named variables, bound variables, binders, computations, free variables, universes, let-bindings, and signature elements).

```fstar
val inspect_pack (t:R.term_view)
  : Lemma (ensures R.(inspect_ln (pack_ln t) == t))
          [SMTPat R.(inspect_ln (pack_ln t))]
```
`[ulib/experimental/FStar.Reflection.Typing.fsti:69-71]()`

Similar round-trip specifications exist for binders, computations, and signature elements:
- Binders: `[ulib/experimental/FStar.Reflection.Typing.fsti:89-95]()`
- Computations: `[ulib/experimental/FStar.Reflection.Typing.fsti:97-103]()`
- Free Variables: `[ulib/experimental/FStar.Reflection.Typing.fsti:105-111]()`
- Universes: `[ulib/experimental/FStar.Reflection.Typing.fsti:113-120]()`
- Sigelts: `[ulib/experimental/FStar.Reflection.Typing.fsti:130-132]()`

### Diagram: Reflection Architecture Mapping
```mermaid
graph TD
    UserMeta["User Metaprogram Space<br/>(`FStar.Tactics.V2`)"] -->|inspect| TermView["Algebraic View<br/>(`term_view`, `named_term_view`)"]
    TermView -->|pack| UserMeta
    UserMeta -->|Compiler Hook| EnvHook["Environment Hook<br/>(`N.reflection_env_hook`)"]
    EnvHook --> CompilerCore["FStarC Compiler Core<br/>(`FStarC.Syntax.Syntax`)"]
```
Sources: `[ulib/experimental/FStar.Reflection.Typing.fsti:69-133]`, `[src/reflection/FStarC.Reflection.V2.Builtins.fst:80-84]()`

---

## 2. V2 Builtins and Embeddings

Reflection V2 primitives are implemented in `FStarC.Reflection.V2.Builtins` within the compiler codebase (`src/reflection/`), interfacing directly with `FStarC.Syntax.Syntax` and `FStarC.TypeChecker.Env`.

| Reflection Primitive | Underlying Compiler Entity | Source Location |
|----------------------|---------------------------|-----------------|
| `inspect_fv` / `pack_fv` | `FStarC.Syntax.Syntax.fv` / `Ident.lident` | `[src/reflection/FStarC.Reflection.V2.Builtins.fst:111-141]()` |
| `inspect_const` | `FStarC.Const.sconst` to `vconst` | `[src/reflection/FStarC.Reflection.V2.Builtins.fst:156-175]()` |
| `inspect_universe` / `pack_universe` | `FStarC.Syntax.Syntax.universe` | `[src/reflection/FStarC.Reflection.V2.Builtins.fst:176-195]()` |
| `inspect_pat` | `FStarC.Syntax.Syntax.pattern` | `[src/reflection/FStarC.Reflection.V2.Builtins.fst:196-202]()` |

The embedding infrastructure (`FStarC.Reflection.V2.Embeddings.fst`) marshals these syntax datatypes between compiled OCaml plugins and F* tactic executions.

Sources: `[src/reflection/FStarC.Reflection.V2.Builtins.fst:111-202]()`

---

## 3. Named Views (`FStar.Tactics.NamedView`)

Raw F* compiler terms use de Bruijn indices for bound variables, which are difficult to manipulate correctly in user-written metaprograms. `FStar.Tactics.NamedView` provides an alternative view (`named_term_view`) where binders and bound variables are associated with unique integer identifiers (`uniq`) and pretty-print names (`ppname`), lifting de Bruijn indices automatically during inspection and packaging.

```fstar
type namedv   = RD.namedv_view
type bv       = RD.bv_view
type comp     = RD.comp_view
type term     = R.term
type universe = R.universe

noeq
type binder = {
  uniq   : nat;
  ppname : ppname_t;
  sort   : R.typ;
  qual   : aqualv;
  attrs  : list term;
}
```
`[ulib/FStar.Tactics.NamedView.fsti:27-45]()`

### Key Named View Terms
- `Tv_Var`: References a named variable (`namedv`).
- `Tv_BVar`: References a de Bruijn variable (`bv`).
- `Tv_Abs`: Lambda abstraction wrapping a `binder` and body `term`.
- `Tv_Arrow`: Dependent function arrow wrapping a `binder` and computation `comp`.

### Diagram: NamedView Variable Binding Translation Pipeline
```mermaid
graph TD
    DeBruijnTerm["Raw Compiler Term<br/>(`FStar.Stubs.Reflection.Types.term`)"] -->|FStar.Tactics.NamedView.inspect| FreshGen["Fresh Variable Generator<br/>(`fresh ()`)"]
    FreshGen --> NamedViewTerm["NamedView Term<br/>(`named_term_view`)"]
    NamedViewTerm --> UserInspection["User Metaprogram Analysis<br/>(`BinderAttributes.fst`)"]
    UserInspection -->|FStar.Tactics.NamedView.pack| ReclosedTerm["Raw Compiler Term<br/>(De Bruijn Indices Restored)"]
```
Sources: `[ulib/FStar.Tactics.NamedView.fsti:36-114]`, `[tests/micro-benchmarks/BinderAttributes.fst:36-65]()`

---

## 4. Term Equality and Equivalence

`FStar.Reflection.TermEq` implements structural and denotational term equality for reflected terms. Rather than relying solely on raw syntactic identity or brittle uninterpreted equality, the module builds a relation-carrying comparator framework (`comparator_for'`).

```fstar
type _cmpres =
  | Eq
  | Neq
  | Unknown

let valid (#t:Type) (r : t -> t -> prop) (c:_cmpres) (x y : t) : prop =
  match c with
  | Eq -> r x y
  | Neq -> ~(r x y)
  | Unknown -> True

type cmpres' (#t:Type) (r : t -> t -> prop) (x y : t) = c:_cmpres{valid r c x y}
type comparator_for' (#t:Type) (r : t -> t -> prop) = x:t -> y:t -> cmpres' r x y
```
`[ulib/FStar.Reflection.TermEq.fst:59-83]()`

Combinators like `opt_cmp`, `pair_cmp`, and `list_cmp` lift comparators across structured data types while preserving proof relations.

Sources: `[ulib/FStar.Reflection.TermEq.fst:15-84]()`

---

## 5. Reflection Typing (`FStar.Reflection.Typing`)

`FStar.Reflection.Typing` defines an official formal specification of F*'s type system (covering the total and ghost fragments) directly within F*. It provides typing judgments and structural properties for reflected terms.

```fstar
module FStar.Reflection.Typing

(** This module defines a typing judgment for (parts of) the total
    and ghost fragment of F*.
    
    We are using it in the meta DSL framework as an
    official specification for the F* type system. *)
```
`[ulib/experimental/FStar.Reflection.Typing.fsti:17-28]()`

Key constructs defined in `FStar.Reflection.Typing`:
- Environment extension: `extend_env` [ulib/experimental/FStar.Reflection.Typing.fsti:164-169()]
- Variable lookup: `lookup_bvar` and `lookup_fvar` [ulib/experimental/FStar.Reflection.Typing.fsti:134-138()]
- Substitution elements: `subst_elt` (`DT`, `NT`, `ND`) [ulib/experimental/FStar.Reflection.Typing.fsti:199-202()]

Sources: `[ulib/experimental/FStar.Reflection.Typing.fsti:17-210]()`

---

## 6. Splicing and Code Synthesis

Reflection enables code synthesis via **splicing**. Using the `--splice` compilation flag or attribute syntax, metaprograms returning a `term` or `list sigelt` can be injected directly into the top-level scope of an F* module.

### Common Splicing Workflow
1. **Quote**: Use `quote t` to obtain the reflected `term` representation of an expression.
2. **Inspect & Transform**: Analyze binders, attributes, or subterms using `inspect` and `NamedView`.
3. **Synthesize**: Build new terms or signature elements using `pack` and list constructors.
4. **Splice**: Inject the resulting definition into the typechecker environment.

```fstar
let _ =
    assert True by begin
        let b = binders_from_term (T.top_env()) (T.explode_qn (`%inductive_example)) in
        ...
    end
```
`[tests/micro-benchmarks/BinderAttributes.fst:120-131]()`

Sources: `[tests/micro-benchmarks/BinderAttributes.fst:36-93]()`

---

# Page: Domain-Specific Tactics

# Domain-Specific Tactics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/native_tactics/Evens.Test.fst](examples/native_tactics/Evens.Test.fst)
- [examples/native_tactics/Evens.fst](examples/native_tactics/Evens.fst)
- [examples/native_tactics/Normalization.fst](examples/native_tactics/Normalization.fst)
- [examples/native_tactics/Registers.IntList.Test.fst](examples/native_tactics/Registers.IntList.Test.fst)
- [examples/native_tactics/Registers.IntList.fst](examples/native_tactics/Registers.IntList.fst)
- [examples/native_tactics/Registers.List.Test.fst](examples/native_tactics/Registers.List.Test.fst)
- [examples/native_tactics/Registers.List.fst](examples/native_tactics/Registers.List.fst)
- [examples/native_tactics/Simple.fst](examples/native_tactics/Simple.fst)
- [examples/native_tactics/SimpleTactic.Test.fst](examples/native_tactics/SimpleTactic.Test.fst)
- [examples/native_tactics/SimpleTactic.fst](examples/native_tactics/SimpleTactic.fst)
- [examples/native_tactics/Simplifier.fst](examples/native_tactics/Simplifier.fst)
- [examples/native_tactics/Splice.fst](examples/native_tactics/Splice.fst)
- [examples/native_tactics/Synthesis.fst](examples/native_tactics/Synthesis.fst)
- [examples/native_tactics/Trace.fst](examples/native_tactics/Trace.fst)
- [examples/param/Param.fst](examples/param/Param.fst)
- [examples/tactics/Arith.fst](examples/tactics/Arith.fst)
- [examples/tactics/Canon.fst](examples/tactics/Canon.fst)
- [examples/tactics/MkList.fst](examples/tactics/MkList.fst)
- [examples/tactics/MultiStage.fst](examples/tactics/MultiStage.fst)
- [examples/tactics/Normalization.fst](examples/tactics/Normalization.fst)
- [examples/tactics/Printers.fst](examples/tactics/Printers.fst)
- [examples/tactics/SigeltOpts.fst](examples/tactics/SigeltOpts.fst)
- [examples/tactics/SigeltOpts2.fst](examples/tactics/SigeltOpts2.fst)
- [examples/tactics/Trace.fst](examples/tactics/Trace.fst)
- [examples/tactics/UserTactics.fst](examples/tactics/UserTactics.fst)
- [pulse/test/error_messages/WithLocalError.fst](pulse/test/error_messages/WithLocalError.fst)
- [pulse/test/error_messages/WithLocalError.fst.output.expected](pulse/test/error_messages/WithLocalError.fst.output.expected)
- [tests/error-messages/Bug1918.fst.json_output.expected](tests/error-messages/Bug1918.fst.json_output.expected)
- [tests/error-messages/Bug1918.fst.output.expected](tests/error-messages/Bug1918.fst.output.expected)
- [tests/error-messages/IncompatibleQuals.fst](tests/error-messages/IncompatibleQuals.fst)
- [tests/error-messages/IncompatibleQuals.fst.json_output.expected](tests/error-messages/IncompatibleQuals.fst.json_output.expected)
- [tests/error-messages/IncompatibleQuals.fst.output.expected](tests/error-messages/IncompatibleQuals.fst.output.expected)
- [tests/error-messages/MetaRanges.fst.output.expected](tests/error-messages/MetaRanges.fst.output.expected)
- [tests/error-messages/TestHasEq.fst.json_output.expected](tests/error-messages/TestHasEq.fst.json_output.expected)
- [tests/error-messages/TestHasEq.fst.output.expected](tests/error-messages/TestHasEq.fst.output.expected)
- [tests/micro-benchmarks/NormMachineInteger.fst](tests/micro-benchmarks/NormMachineInteger.fst)
- [tests/micro-benchmarks/RecordPat2.fst](tests/micro-benchmarks/RecordPat2.fst)
- [tests/tactics/Test.CanonMonoid.fst](tests/tactics/Test.CanonMonoid.fst)
- [tests/typeclasses/Debug.fst](tests/typeclasses/Debug.fst)
- [tests/typeclasses/NoInst.fst](tests/typeclasses/NoInst.fst)
- [tests/typeclasses/Refinements.fst](tests/typeclasses/Refinements.fst)
- [ulib/FStar.Algebra.CommMonoid.Equiv.fst](ulib/FStar.Algebra.CommMonoid.Equiv.fst)
- [ulib/FStar.Tactics.Arith.fst](ulib/FStar.Tactics.Arith.fst)
- [ulib/FStar.Tactics.Canon.Lemmas.fst](ulib/FStar.Tactics.Canon.Lemmas.fst)
- [ulib/FStar.Tactics.Canon.Lemmas.fsti](ulib/FStar.Tactics.Canon.Lemmas.fsti)
- [ulib/FStar.Tactics.Canon.fst](ulib/FStar.Tactics.Canon.fst)
- [ulib/FStar.Tactics.Canon.fsti](ulib/FStar.Tactics.Canon.fsti)
- [ulib/FStar.Tactics.CanonCommMonoid.fst](ulib/FStar.Tactics.CanonCommMonoid.fst)
- [ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst](ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst)
- [ulib/FStar.Tactics.CanonCommMonoidSimple.fst](ulib/FStar.Tactics.CanonCommMonoidSimple.fst)
- [ulib/FStar.Tactics.CanonCommSemiring.fst](ulib/FStar.Tactics.CanonCommSemiring.fst)
- [ulib/FStar.Tactics.CanonMonoid.fst](ulib/FStar.Tactics.CanonMonoid.fst)
- [ulib/FStar.Tactics.CheckLN.fst](ulib/FStar.Tactics.CheckLN.fst)
- [ulib/FStar.Tactics.CheckLN.fsti](ulib/FStar.Tactics.CheckLN.fsti)
- [ulib/FStar.Tactics.MApply.fst](ulib/FStar.Tactics.MApply.fst)
- [ulib/FStar.Tactics.MApply.fsti](ulib/FStar.Tactics.MApply.fsti)
- [ulib/FStar.Tactics.Parametricity.fst](ulib/FStar.Tactics.Parametricity.fst)
- [ulib/FStar.Tactics.Parametricity.fsti](ulib/FStar.Tactics.Parametricity.fsti)
- [ulib/FStar.Tactics.SyntaxHelpers.fst](ulib/FStar.Tactics.SyntaxHelpers.fst)
- [ulib/FStar.Tactics.TypeRepr.fst](ulib/FStar.Tactics.TypeRepr.fst)
- [ulib/FStar.Tactics.TypeRepr.fsti](ulib/FStar.Tactics.TypeRepr.fsti)
- [ulib/FStar.Tactics.Typeclasses.fst](ulib/FStar.Tactics.Typeclasses.fst)
- [ulib/FStar.Tactics.Typeclasses.fsti](ulib/FStar.Tactics.Typeclasses.fsti)
- [ulib/FStar.Tactics.V2.SyntaxCoercions.fst](ulib/FStar.Tactics.V2.SyntaxCoercions.fst)

</details>



## Purpose and Scope

This page documents F*'s domain-specific tactics—specialized proof automation tactics and metaprograms designed to handle common verification patterns efficiently. These tactics leverage the reflection API and the `TAC` effect to analyze goal structures, canonicalize expressions, manage typeclasses, derive parametricity relations, and synthesize custom printers and evaluators.

Domain-specific tactics covered on this page include:
- **Canon**: Arithmetic and expression canonicalization (`FStar.Tactics.Canon`, `FStar.Tactics.CanonCommMonoidSimple.Equiv`, `FStar.Tactics.CanonCommSemiring`)
- **BV**: Bit-vector reasoning via integer-to-bit-vector conversions (`FStar.Tactics.BV`)
- **Arith**: Arithmetic goal splitting and SMT delegation (`FStar.Tactics.Arith`)
- **Typeclasses**: Resolution of typeclass instances and global instance maps (`FStar.Tactics.Typeclasses`)
- **Parametricity**: Automatic generation of relational parametricity translations (`FStar.Tactics.Parametricity`)
- **Printers and Simplifiers**: Metaprogrammed code generators and normalizers (`Printers.fst`, `Normalization.fst`)

Sources: `[ulib/FStar.Tactics.Canon.fst]`, `[ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst]`, `[ulib/FStar.Tactics.CanonCommSemiring.fst]`, `[ulib/FStar.Tactics.Typeclasses.fst]`, `[examples/param/Param.fst]`, `[examples/tactics/Printers.fst]`

---

## Architecture Overview & Code Entities

Domain tactics bridge high-level mathematical concepts and programmatic goal transformations by mapping natural language abstractions directly to concrete F* module implementations and functions.

```mermaid
graph TB
    SubsystemCanon["ArithmeticCanonSystem"] --> FStarTacticsCanon["ulib/FStar.Tactics.Canon.fst"]
    SubsystemMonoid["CommutativeMonoidCanon"] --> FStarTacticsCM["ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst"]
    SubsystemSemiring["CommutativeSemiringRing"] --> FStarTacticsCS["ulib/FStar.Tactics.CanonCommSemiring.fst"]
    SubsystemTypeclasses["TypeclassResolution"] --> FStarTacticsTC["ulib/FStar.Tactics.Typeclasses.fst"]
    SubsystemParam["ParametricityTranslation"] --> FStarTacticsParam["ulib/FStar.Tactics.Parametricity.fst"]
    SubsystemPrinters["MetaprogrammedPrinters"] --> ExamplesPrinters["examples/tactics/Printers.fst"]

    FStarTacticsCanon --> CanonPoint["canon_point"]
    FStarTacticsCM --> MDenote["mdenote"]
    FStarTacticsCS --> CanonicalSumMerge["canonical_sum_merge"]
    FStarTacticsTC --> BuildGlbMap["build_glb_map"]
    FStarTacticsParam --> ParamD["paramd"]
    ExamplesPrinters --> MkPrinter["mk_printer"]
```

Sources: `[ulib/FStar.Tactics.Canon.fst]`, `[ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst]`, `[ulib/FStar.Tactics.CanonCommSemiring.fst]`, `[ulib/FStar.Tactics.Typeclasses.fst]`, `[examples/param/Param.fst]`, `[examples/tactics/Printers.fst]`

---

## Canonicalization Tactics (`Canon`, `CanonCommMonoid`, `CanonCommSemiring`)

F* features multiple levels of canonicalization tactics designed to normalize algebraic structures (monoids, commutative monoids, and commutative semirings) up to equivalence relations or propositional equality.

### 1. Basic Arithmetic Canon (`FStar.Tactics.Canon`)
The core arithmetic canonicalizer (`canon`) works pointwise over goals, translating terms into an intermediate `expr` representation and normalizing them via `canon_point` `[ulib/FStar.Tactics.Canon.fst:32-179]()`.

```mermaid
graph TD
    Start["canon_point"]
    PlusMult["Plus / Mult evaluation"]
    Distribute["Distributive laws"]
    Associate["Associativity reordering"]
    Sort["Compare and sort (compare_expr)"]
    SimplifyId["Identity elimination (Plus a 0)"]
    
    Start --> PlusMult
    PlusMult --> Distribute
    Distribute --> Associate
    Associate --> Sort
    Sort --> SimplifyId
```

Sources: `[ulib/FStar.Tactics.Canon.fst:32-180]`, `[examples/tactics/Canon.fst:22-28]`

### 2. Commutative Monoids (`FStar.Tactics.CanonCommMonoidSimple.Equiv`)
For commutative monoids obeying an equivalence relation `equiv`, expressions are modeled using an `exp` data type containing `Unit`, `Atom`, and `Mult` `[ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst:44-48]()`. Flattening and swapping adjacent elements prove that sorting atoms preserves the monoid denotation:

| Function / Component | Signature | Role |
|----------------------|-----------|------|
| `exp` | `Type` | Abstract syntax tree for monoid expressions |
| `mdenote` | `equiv a -> cm a eq -> amap a -> exp -> a` | Denotational semantics of monoid expressions |
| `flatten` | `exp -> list atom` | Flattens tree structures into an atom list |
| `apply_swap_aux` | `nat -> list atom -> swap n -> list atom` | Swaps adjacent elements to enable permutation proofs |

Sources: `[ulib/FStar.Tactics.CanonCommMonoidSimple.Equiv.fst:44-144]`, `[ulib/FStar.Tactics.CanonCommMonoidSimple.fst:40-154]`

### 3. Commutative Semirings (`FStar.Tactics.CanonCommSemiring`)
The semiring ring solver `FStar.Tactics.CanonCommSemiring` handles types equipped with a semiring structure (`cr a`) containing both additive and multiplicative commutative monoids, additive inverses (`opp`), left distribution, and zero-absorption `[ulib/FStar.Tactics.CanonCommSemiring.fst:91-100]()`.
- **`varlist`**: Represents sorted products of variables (`Nil_var`, `Cons_var`) `[ulib/FStar.Tactics.CanonCommSemiring.fst:128-131]()`.
- **`canonical_sum`**: Represents ordered sums of monomials with optional scalar coefficients (`Nil_monom`, `Cons_monom`, `Cons_varlist`) `[ulib/FStar.Tactics.CanonCommSemiring.fst:142-145]`.
- **`canonical_sum_merge`**: Merges canonical expressions while maintaining sorted order and combining coefficients `[ulib/FStar.Tactics.CanonCommSemiring.fst:193-200]()`.

Sources: `[ulib/FStar.Tactics.CanonCommSemiring.fst:66-200]`

---

## Bit-Vector Reasoning (`BV`)

The bit-vector tactic suite translates arithmetic operations over fixed-width integers (`uint_t n`) into bit-vector terms (`bv_t n`) so that Z3's bit-vector solver can handle them. 
- **`arith_expr_to_bv`**: Recursively inspects arithmetic expressions and rewrites them using isomorphism lemmas like `int2bv_logand`, `int2bv_add`, and `int2bv_mul` `[ulib/FStar.Tactics.BV.fst:28-76]()`.
- **`bv_tac`**: Applies equation framing, expression conversion via `arith_to_bv_tac`, normalization, and delegation to `smt()` `[ulib/FStar.Tactics.BV.fst:99-107]()`.

Sources: `[ulib/FStar.Tactics.BV.fst:28-107]`, `[ulib/FStar.BV.fsti:66-116]`

---

## Arithmetic Goal Splitting (`Arith`)

The `split_arith` tactic separates arithmetic subgoals from non-arithmetic subgoals within complex logical formulas.
- **`is_arith_goal`**: Inspects the current goal using `is_arith_prop` from `FStar.Reflection.V2.Arith` `[ulib/FStar.Tactics.Arith.fst:23-27]()`.
- **`split_arith`**: Recursively traverses conjunctions, implications, and universal quantifiers, dispatching purely arithmetic subgoals to SMT with specialized namespace prunes (`prune ""`, `addns "Prims"`) while keeping non-arithmetic parts intact `[ulib/FStar.Tactics.Arith.fst:29-52]()`.

Sources: `[ulib/FStar.Tactics.Arith.fst:23-52]`, `[examples/tactics/Arith.fst:45-59]`

---

## Typeclass Resolution (`FStar.Tactics.Typeclasses`)

F*'s typeclass mechanism relies on tactics to discover and resolve class instances globally and locally.

```mermaid
graph TB
    Goal["tc_goal"] --> ClassOfTyp["class_of_typ"]
    ClassOfTyp --> IsClass{"is_class_name"}
    IsClass -->|Yes| BuildGlb["build_glb_map"]
    BuildGlb --> Compact["compact"]
    Compact --> InstanceLookup["glb_entry"]
```

Sources: `[ulib/FStar.Tactics.Typeclasses.fst:134-194]`

### Key Symbols and Attributes
- **`tcclass`**: Irreducible unit attribute marking class type definitions `[ulib/FStar.Tactics.Typeclasses.fst:40]()`.
- **`tcinstance`**: Irreducible unit attribute marking typeclass instance definitions `[ulib/FStar.Tactics.Typeclasses.fst:39]()`.
- **`fundeps`**: Functional dependency specifications for typeclass search optimization `[ulib/FStar.Tactics.Typeclasses.fst:42]()`.
- **`build_glb_map`**: Scans all global signature elements, extracts instance names and attributes, typechecks them, and builds a compact global instance map (`list glb_entry`) grouped by class name `[ulib/FStar.Tactics.Typeclasses.fst:171-193]()`.
- **`class_of_typ`**: Extracts the head type constructor of a type and verifies whether it represents a typeclass `[ulib/FStar.Tactics.Typeclasses.fst:151-165]()`.

Sources: `[ulib/FStar.Tactics.Typeclasses.fst:39-194]`

---

## Parametricity (`FStar.Tactics.Parametricity`)

F* implements relational parametricity via the `paramd` tactic generator (`FStar.Tactics.Parametricity`). 
- Given a type or term, `paramd` synthesizes its relational parametric counterpart (e.g., lifting functions to operate over related inputs and produce related outputs).
- **Relational Combinators**: Datatypes like lists, tuples, and custom inductive types are lifted into relation-preserving inductive families (such as `list_param`, `Cons_param`, `Nil_param`) `[examples/param/Param.fst:12-64]()`.
- **Applications**: Enables proofs of theorems like `reverse_commutes_with_map` by taking parametricity witnesses (`rev_param`) and deriving structural fusion properties `[examples/param/Param.fst:171-184]()`.

Sources: `[examples/param/Param.fst:12-184]`, `[ulib/FStar.Tactics.Parametricity.fst]`

---

## Metaprogrammed Printers and Simplifiers

Tactics can inspect types and synthesize fully functional code at compile time via splicing (`%splice`).

### 1. Metaprogrammed Printers (`Printers.fst`)
- **`mk_printer`**: Inspects an inductive type definition (via `inspect_sigelt`), extracts constructors and arguments, and generates a recursive printer function (`mk_printer_fun`) that formats values into strings `[examples/tactics/Printers.fst:56-135]()`.
- **`%splice`**: Injects the generated printer declarations directly into the typing environment (e.g., `%splice[t1_print] (mk_printer (`t1))` `[examples/tactics/Printers.fst:149]()`).

Sources: `[examples/tactics/Printers.fst:35-156]`

### 2. Normalization and Simplification (`Normalization.fst`, `UserTactics.fst`)
- **`normalize`**: A tactic wrapper that duplicates the goal, quotes an expression, applies user-supplied normalization steps (`norm_step`), and closes the proof with `trefl ()` `[examples/tactics/Normalization.fst:24-28]()`.
- **`simpl`**: Simplifies terms locally in proof states without invoking full SMT search `[examples/tactics/UserTactics.fst:131-140]()`.

Sources: `[examples/tactics/Normalization.fst:24-28]`, `[examples/tactics/UserTactics.fst:131-140]`

---

## Implementing and Optimizing Domain Tactics

When implementing custom domain tactics, developers should adhere to established architectural patterns:

```mermaid
graph TB
    Entry["Tactic Entry Point<br/>(e.g., canon, split_arith, bv_tac)"]
    Inspect["Goal Inspection<br/>cur_goal() / term_as_formula"]
    CheckDomain{"Domain Match?"}
    Extract["Structure Extraction & Parsing"]
    Transform["Lemma Application & Rewriting"]
    Backend["Solver Delegation<br/>smt() / trefl() / trivial()"]

    Entry --> Inspect
    Inspect --> CheckDomain
    CheckDomain -->|Yes| Extract
    CheckDomain -->|No| Fail["Skip / Fallback"]
    Extract --> Transform
    Transform --> Backend
```

Sources: `[ulib/FStar.Tactics.Canon.fst:166-179]`, `[ulib/FStar.Tactics.BV.fst:78-107]`, `[ulib/FStar.Tactics.Arith.fst:23-52]`

### Key Best Practices
1. **Lemma Justification**: Ensure every transformation step in a canonicalizer or domain translator is justified by a proved lemma to maintain logical soundness.
2. **Early Filtering**: Check whether the goal falls within the target domain before executing expensive traversals or normalization steps.
3. **Native Compilation**: For complex or high-frequency tactics (like large expression `Canon` runs), compile tactics to native OCaml plugins using `--gen_native_tactics` to avoid interpretation overhead.

Sources: `[ulib/FStar.Tactics.Canon.fst:32-180]`, `[ulib/FStar.Tactics.BV.fst:28-107]`

---

# Page: Native Tactics and Plugins

# Native Tactics and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ref/targets.md](doc/ref/targets.md)
- [examples/data_structures/Makefile](examples/data_structures/Makefile)
- [examples/dependencies/Makefile](examples/dependencies/Makefile)
- [examples/dependencies/Message.fst](examples/dependencies/Message.fst)
- [examples/dependencies/Test.fst](examples/dependencies/Test.fst)
- [examples/layeredeffects/extraction/Makefile](examples/layeredeffects/extraction/Makefile)
- [examples/native_tactics/.gitignore](examples/native_tactics/.gitignore)
- [examples/native_tactics/Canon.Test.fst](examples/native_tactics/Canon.Test.fst)
- [examples/native_tactics/Canon.fst](examples/native_tactics/Canon.fst)
- [examples/native_tactics/Makefile](examples/native_tactics/Makefile)
- [examples/native_tactics/Simple.Test.fst](examples/native_tactics/Simple.Test.fst)
- [examples/native_tactics/makeimp.sh](examples/native_tactics/makeimp.sh)
- [fsharp/.gitignore](fsharp/.gitignore)
- [mk/fstar-01.mk](mk/fstar-01.mk)
- [mk/fstar-12.mk](mk/fstar-12.mk)
- [mk/lib.mk](mk/lib.mk)
- [mk/test.mk](mk/test.mk)
- [src/basic/FStarC.Target.fst](src/basic/FStarC.Target.fst)
- [src/basic/FStarC.Target.fsti](src/basic/FStarC.Target.fsti)
- [src/basic/FStarC.Util-ocaml.fst](src/basic/FStarC.Util-ocaml.fst)
- [src/basic/FStarC.Util.fsti](src/basic/FStarC.Util.fsti)
- [src/custard/FStarC.Custard.Extract.fsti](src/custard/FStarC.Custard.Extract.fsti)
- [src/custard/FStarC.Custard.PrintC.fsti](src/custard/FStarC.Custard.PrintC.fsti)
- [src/custard/FStarC.Custard.RegEmb.fsti](src/custard/FStarC.Custard.RegEmb.fsti)
- [src/custard/FStarC.Custard.Unit.fst](src/custard/FStarC.Custard.Unit.fst)
- [src/custard/FStarC.Custard.Unit.fsti](src/custard/FStarC.Custard.Unit.fsti)
- [src/custard/entrypoints.txt](src/custard/entrypoints.txt)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fst](src/syntax/FStarC.Syntax.Embeddings.Base.fst)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fsti](src/syntax/FStarC.Syntax.Embeddings.Base.fsti)
- [src/tactics/FStarC.Tactics.Native.fst](src/tactics/FStarC.Tactics.Native.fst)
- [src/tactics/FStarC.Tactics.Native.fsti](src/tactics/FStarC.Tactics.Native.fsti)
- [src/tactics/FStarC.Tactics.V2.Builtins.fst](src/tactics/FStarC.Tactics.V2.Builtins.fst)
- [tests/custard/StaticHeader.fst](tests/custard/StaticHeader.fst)
- [tests/custard/StaticHeaderApp.fst](tests/custard/StaticHeaderApp.fst)
- [tests/custard/StaticHeaderReuse.fst](tests/custard/StaticHeaderReuse.fst)
- [tests/custard/plugin/CustardEmbA.fst](tests/custard/plugin/CustardEmbA.fst)
- [tests/custard/plugin/CustardEmbB.fst](tests/custard/plugin/CustardEmbB.fst)
- [tests/custard/plugin/CustardEmbTest.fst](tests/custard/plugin/CustardEmbTest.fst)
- [tests/custard/staticheader.py](tests/custard/staticheader.py)
- [tests/dune_hello/Makefile](tests/dune_hello/Makefile)
- [tests/extension-lang/TinyPlugin.ml](tests/extension-lang/TinyPlugin.ml)
- [tests/ide/.gitignore](tests/ide/.gitignore)
- [tests/ide/Makefile](tests/ide/Makefile)
- [tests/ide/idewithoutfile.in](tests/ide/idewithoutfile.in)
- [tests/ide/test-incremental.py](tests/ide/test-incremental.py)
- [tests/incl/Makefile](tests/incl/Makefile)
- [tests/semiring/CanonCommSemiring.ml.fixup](tests/semiring/CanonCommSemiring.ml.fixup)
- [tests/simple_hello/Makefile](tests/simple_hello/Makefile)
- [tests/targets/Makefile](tests/targets/Makefile)

</details>



## Purpose and Scope

This document details F*'s native tactics and plugin subsystem, which compiles F*-defined tactics and metaprograms into native OCaml plugins (`.cmxs`) and dynamically loads them into the compiler process. This covers the plugin extraction workflow (`--codegen Plugin`), loading flags (`--load` / `--load_cached_tactics`), low-level plugin registration (`FStarC.TypeChecker.Cfg.register_plugin`), term embeddings, out-of-tree plugin linking against compiler link units, and performance trade-offs.

Sources: [examples/native_tactics/Makefile:60-89](), [src/custard/entrypoints.txt:150-152]()

---

## 1. Compilation Pipeline and Plugin Extraction

Tactics are written in F* using the `TAC` effect. By default, the normalizer interprets tactic terms inside the type-checker. To accelerate proof automation, F* supports extracting tactics into OCaml code and compiling them into native shared objects (`.cmxs`) via OCaml's native compiler (`ocamlopt`).

The build and extraction sequence for native plugins (as demonstrated in the native tactics test harness) proceeds as follows:
1. **Checked Files**: The tactic module is type-checked and cached (`.fst.checked`) [examples/native_tactics/Makefile:81-83]().
2. **Plugin Code Generation**: F* extracts the verified tactic source into OCaml using `--codegen Plugin` and optimization flags [examples/native_tactics/Makefile:87-89]().
3. **Native Shared Object Compilation**: The resulting OCaml source (`.ml`) is compiled into a shared library (`.cmxs`), interface file (`.cmi`), and compilation unit metadata (`.cmx`) [examples/native_tactics/Makefile:62]().

**Diagram: Native Tactic Extraction and Compilation Flow**

```mermaid
graph TB
    subgraph "F* Source Space"
        TacticFst["Tactic.fst<br/>(TAC effect code)"]
        Checked["Tactic.fst.checked<br/>(Checked file cache)"]
    end
    
    subgraph "Compiler Extraction"
        Codegen["FStarC.Main<br/>--codegen Plugin"]
        TacticMl["Tactic.ml<br/>(Extracted OCaml)"]
    end
    
    subgraph "Native Object Generation"
        OcamlOpt["ocamlopt -shared"]
        Cmxs["Tactic.cmxs<br/>(Native Dynlink Plugin)"]
    end
    
    TacticFst -->|"fstar.exe --cache_checked_modules"| Checked
    Checked -->|"fstar.exe --codegen Plugin"| Codegen
    Codegen --> TacticMl
    TacticMl --> OcamlOpt
    OcamlOpt --> Cmxs
```

Sources: [examples/native_tactics/Makefile:60-89]()

---

## 2. Loading Plugins: `--load` and `--load_cached_tactics`

Once compiled, plugins are loaded into the running F* compiler instance using command-line flags such as `--load` or `--load_cached_tactics`. 

When `--load <module>` is invoked [examples/native_tactics/Makefile:72]():
1. F* locates the corresponding `.cmxs` file corresponding to the module name (translating dots to underscores, e.g., `Registers.List` becomes `Registers_List.cmxs`) [examples/native_tactics/Makefile:60-62]().
2. The compiler uses OCaml's `Dynlink` library (`Dynlink.loadfile`) to load the shared object into the process memory space.
3. Module initializers (`let _ = ...`) within the plugin execute automatically upon loading. These initializers invoke registration hooks to bind native closures into the F* normalizer's primitive step table.

**Diagram: Plugin Loading and Dispatch Architecture**

```mermaid
graph TB
    subgraph "Code Entity Space"
        Main["FStarC.Main.load_native_tactics"]
        Dynlink["Dynlink.loadfile"]
        RegPlugin["FStarC.TypeChecker.Cfg.register_plugin"]
        PrimStep["FStarC.TypeChecker.Cfg.prim_step_set"]
    end

    CLI["F* CLI Flag<br/>--load ModuleName"] --> Main
    Main -->|"Locate .cmxs"| Dynlink
    Dynlink -->|"Execute initializers"| RegPlugin
    RegPlugin -->|"Register native closure"| PrimStep
```

Sources: [examples/native_tactics/Makefile:60-72](), [src/custard/entrypoints.txt:150-152]()

---

## 3. Plugin Registration and Embeddings

For a compiled tactic or primitive step to be callable from the F* normalizer, it must interface with F*'s term representation and embedding framework (`FStarC.Syntax.Embeddings.Base`). 

When a plugin initializes:
- It wraps native OCaml functions into normalizer primitive steps (`prim_step`).
- It uses type-safe embedding and unembedding combinators to convert between F* compiler terms (`FStarC.Syntax.Syntax.term`) and native OCaml data types (such as integers, lists, reflection views, and proof states).
- It registers these primitives using `FStarC.TypeChecker.Cfg.register_plugin` [src/custard/entrypoints.txt:150-152](). This records the mapping from fully-qualified identifiers to native OCaml execution handlers inside the global configuration tables.

Sources: [src/custard/entrypoints.txt:150-197]()

---

## 4. Out-of-Tree Plugins and Linking Against Compiler Link Units

Out-of-tree plugins (such as domain-specific extensions or Pulse modules) are developed separately from the F* compiler source tree. However, because they interact deeply with compiler internals (like `FStarC.Syntax.Syntax.term`, `FStarC.TypeChecker.Env.env_t`, and `FStarC.Tactics.Monad.tac`), they must link correctly against F*'s compiler link units.

Key challenges in out-of-tree linking include:
- **ABI Stability**: The plugin must be compiled against the exact version of the F* compiler binary that loads it. Interface mismatches or stale `.cmxs` objects trigger OCaml link errors or `Error 353` (interface mismatch / undefined symbols) [examples/native_tactics/Makefile:67-69]().
- **Whole-Program Extraction**: Whole-program tools like Custard manage consistency across unit interfaces (`.cui` files) by verifying compiler option states (e.g., codegen settings and integer widths) before linking [src/custard/FStarC.Custard.Unit.fst:42-57]().

Sources: [examples/native_tactics/Makefile:60-73](), [src/custard/FStarC.Custard.Unit.fst:42-57]()

---

## 5. Performance Trade-offs

Compiling tactics to native OCaml plugins introduces distinct trade-offs compared to traditional interpretation:

| Dimension | Interpreted Tactics | Native Plugins (`.cmxs`) |
|---|---|---|
| **Execution Speed** | Slower (interprets AST nodes via normalizer) | Fast (direct native OCaml machine code execution) |
| **Startup Overhead** | None | Small overhead to locate and dynlink `.cmxs` files |
| **Development Loop** | Immediate feedback (edit and run) | Requires extraction and `ocamlopt` compilation steps |
| **Portability** | Platform-independent F* source code | Platform- and compiler-version-specific shared objects |
| **Debugging** | Fully integrated with F* tactic tracing and state inspection | Limited to OCaml-level debugging or execution traces |

Sources: [examples/native_tactics/Makefile:60-89]()

---

Sources:
- [examples/native_tactics/Makefile]()
- [src/custard/entrypoints.txt]()
- [src/custard/FStarC.Custard.Unit.fst]()

---

# Page: Pulse: Concurrent Separation Logic DSL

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

# Page: Pulse Syntax Extension and Desugaring

# Pulse Syntax Extension and Desugaring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/share/pulse/examples/MetaArg.fst](pulse/share/pulse/examples/MetaArg.fst)
- [pulse/src/checker/Pulse.Common.fst](pulse/src/checker/Pulse.Common.fst)
- [pulse/src/checker/Pulse.Elaborate.Core.fst](pulse/src/checker/Pulse.Elaborate.Core.fst)
- [pulse/src/checker/Pulse.PP.fst](pulse/src/checker/Pulse.PP.fst)
- [pulse/src/checker/Pulse.PP.fsti](pulse/src/checker/Pulse.PP.fsti)
- [pulse/src/checker/Pulse.Readback.fst](pulse/src/checker/Pulse.Readback.fst)
- [pulse/src/checker/Pulse.Readback.fsti](pulse/src/checker/Pulse.Readback.fsti)
- [pulse/src/checker/Pulse.Show.fst](pulse/src/checker/Pulse.Show.fst)
- [pulse/src/checker/Pulse.Show.fsti](pulse/src/checker/Pulse.Show.fsti)
- [pulse/src/checker/Pulse.Syntax.Base.fst](pulse/src/checker/Pulse.Syntax.Base.fst)
- [pulse/src/checker/Pulse.Syntax.Base.fsti](pulse/src/checker/Pulse.Syntax.Base.fsti)
- [pulse/src/checker/Pulse.Syntax.Builder.fst](pulse/src/checker/Pulse.Syntax.Builder.fst)
- [pulse/src/checker/Pulse.Syntax.Naming.fst](pulse/src/checker/Pulse.Syntax.Naming.fst)
- [pulse/src/checker/Pulse.Syntax.Naming.fsti](pulse/src/checker/Pulse.Syntax.Naming.fsti)
- [pulse/src/checker/Pulse.Syntax.Printer.fst](pulse/src/checker/Pulse.Syntax.Printer.fst)
- [pulse/src/checker/Pulse.Syntax.Printer.fsti](pulse/src/checker/Pulse.Syntax.Printer.fsti)
- [pulse/src/checker/Pulse.Typing.FV.fst](pulse/src/checker/Pulse.Typing.FV.fst)
- [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst](pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst)
- [pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst](pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst)
- [pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fsti](pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fsti)
- [pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst](pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst)
- [pulse/src/syntax_extension/PulseSyntaxExtension.Err.fst](pulse/src/syntax_extension/PulseSyntaxExtension.Err.fst)
- [pulse/src/syntax_extension/PulseSyntaxExtension.Sugar.fst](pulse/src/syntax_extension/PulseSyntaxExtension.Sugar.fst)

</details>



## Purpose and Scope

This document details the architecture and implementation of the `#lang-pulse` syntax extension within the F* compiler ecosystem. Pulse is a concurrent separation logic DSL for F*. The syntax extension subsystem bridges the gap between the surface-level concrete syntax written by developers and the core syntactic representation (`Pulse.Syntax.Base`) consumed by the Pulse type checker and separation logic prover. 

The scope covers:
- The surface syntax intermediate representation (`PulseSyntaxExtension.Sugar`).
- Parser integration, AST building, and compiler plugin hooks (`PulseSyntaxExtension.ASTBuilder`).
- The desugaring pipeline transforming sugar AST into core Pulse syntax (`PulseSyntaxExtension.Desugar`).
- Environment management, identifier resolution, and free variable analysis for implicit quantification (`PulseSyntaxExtension.Env`, `Pulse.Syntax.Naming`).
- Core syntax data structures, equality functions, and pretty-printing (`Pulse.Syntax.Base`, `Pulse.Syntax.Printer`, `Pulse.PP`).

---

## 1. Sugar AST and Surface Syntax

The surface syntax of Pulse is defined in `PulseSyntaxExtension.Sugar` [pulse/src/syntax_extension/PulseSyntaxExtension.Sugar.fst:1-272](). It mirrors the concrete block-structured imperative syntax of Pulse, including statements (`stmt'`), computations, function definitions, loop invariants, and proof hints.

### Key Data Types

- `stmt'`: Represents imperative statements such as variable bindings (`LetBinding`), assignments (`ArrayAssignment`), control flow (`If`, `Match`, `While`), scoping (`Open`, `Block`), proof manipulation (`Introduce`, `ProofHintWithBinders`), and jump/return primitives.
- `computation_type`: Annotated computation descriptions carrying tags (`ST`, `STDiv`, `STAtomic`, `STGhost`) and annotations like `Requires`, `Ensures`, `Preserves`, `Returns`, and `Opens`.
- `hint_type`: Proof automation directives including `ASSERT`, `ASSUME`, `UNFOLD`, `FOLD`, `RENAME`, `REWRITE`, and `WILD`.
- `fn_defn`: Declarations of Pulse functions, tracking attributes, type universes, binders, ascriptions, measures, and bodies (either statements or lambdas).

```mermaid
graph TD
    SurfaceText["Concrete #lang-pulse Syntax"] --> ParseLang["Grammar.parse_lang"]
    ParseLang --> SugarAST["PulseSyntaxExtension.Sugar.stmt"]
    
    subgraph "Sugar AST Entities"
        SugarAST --> LetB["LetBinding"]
        SugarAST --> IfSt["If / Match / While"]
        SugarAST --> Hint["ProofHintWithBinders"]
        SugarAST --> FnDef["fn_defn"]
    end

    style SurfaceText fill:#fff,stroke:#333,stroke-width:2px
    style SugarAST fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Surface Syntax Mapping to Sugar AST Entities (`PulseSyntaxExtension.Sugar`)*

**Sources:**
- `pulse/src/syntax_extension/PulseSyntaxExtension.Sugar.fst` [pulse/src/syntax_extension/PulseSyntaxExtension.Sugar.fst:1-272]()

---

## 2. Parser and ASTBuilder Integration

When the F* parser encounters a `#lang-pulse` block, it invokes the extension parser and AST builder interface located in `PulseSyntaxExtension.ASTBuilder` [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:1-188]().

### Parsing Flow and Compiler Splices

1. **Tokenization and Parsing:** `parse_extension_lang` calls `Grammar.parse_lang` on the block contents [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:136-138]().
2. **Declaration Splices:** Parsed declarations are wrapped into F* `DeclToBeDesugared` AST nodes carrying dynamic blobs (`mkdyn d`) and a printer callback [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:160-188]().
3. **Checker Splicing:** Top-level Pulse definitions are marked with attributes such as `uninterpreted_by_smt` and linked to the checker tactic `Pulse.Main.check_pulse` (`[pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:32-34]`, `[pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:108-110]()`).

```mermaid
graph TD
    InputString["#lang-pulse Source Text"] --> ParseLang[Grammar.parse_lang]
    ParseLang --> CheckRes{Parsed Successfully?}
    CheckRes -- No --> ReportErr[Return AU.error_message]
    CheckRes -- Yes --> BuildAST[PulseSyntaxExtension.ASTBuilder.parse_extension_lang]
    
    BuildAST --> WrapDecl["DeclToBeDesugared (dyn blob)"]
    WrapDecl --> SpliceOut["F* AST Splice (Pulse.Main.check_pulse)"]

    style InputString fill:#fff,stroke:#333,stroke-width:2px
    style SpliceOut fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: AST Builder Data Flow (`PulseSyntaxExtension.ASTBuilder`)*

**Sources:**
- `pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst` [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:1-188]()

---

## 3. Desugaring Pipeline

The desugaring module `PulseSyntaxExtension.Desugar` [pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:1-167]() converts the rich `Sugar` AST into the core syntax types defined in `Pulse.Syntax.Base`.

### Core Transformation Responsibilities

- **Coercions & Interoperability:** Because F* and Pulse share runtime representations while maintaining distinct types, typed coercion functions tagged with `[@@coercion]` map between `S.term` and `Pulse.Syntax.Base.term`, as well as ranges and identifiers (`[pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:50-64]()`).
- **Computation Annotations (`parse_annots`):** Extracts preconditions, postconditions, return names, return types, and opened invariants from `computation_annot` lists [pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:127-160](). It desugars lists of separating propositions into binary separating conjunctions (`**`) using `sugar_star_of_list` (`[pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:122-126]`, `[pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:139-140]()`).
- **Function & Slprop Definitions:** Maps `fn_defn`, `fn_decl`, and `slprop_defn` sugar constructs to corresponding Pulse AST builders (`[pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:95-100]()`).

**Sources:**
- `pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst` [pulse/src/syntax_extension/PulseSyntaxExtension.Desugar.fst:1-167]()

---

## 4. Naming, Environments, and Free Variables

Before a statement or term is fully desugared and checked, implicit quantifiers and free variables must be identified. This is handled by `PulseSyntaxExtension.Env` [pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst:70-79]() and `Pulse.Syntax.Naming` [pulse/src/checker/Pulse.Syntax.Naming.fsti:43-81]().

### Environment Threading and Implicit Quantification

- `env_t`: Combines F*'s desugaring environment (`D.env`) with local reference trackers (`local_refs`) (`[pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst:70-73]()`).
- **Ticked Variable Discovery:** `free_vars_term` utilizes F*'s `ToSyntax.TickedVars.free_ticked_vars` to locate implicitly quantified type and term parameters prefixed with ticks (`[pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst:129-130]()`).
- **Local-Nameless Operations:** `Pulse.Syntax.Naming` implements structural free variable computation (`r_freevars`), local-nameless well-formedness checks (`r_ln'`), and inverse lemmas (`close_open_inverse_st'`) over reflection terms (`[pulse/src/checker/Pulse.Syntax.Naming.fsti:43-81]`, `[pulse/src/checker/Pulse.Syntax.Naming.fst:145-149]()`).

**Sources:**
- `pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst` [pulse/src/syntax_extension/PulseSyntaxExtension.Env.fst:70-191]()
- `pulse/src/checker/Pulse.Syntax.Naming.fsti` [pulse/src/checker/Pulse.Syntax.Naming.fsti:43-81]()
- `pulse/src/checker/Pulse.Syntax.Naming.fst` [pulse/src/checker/Pulse.Syntax.Naming.fst:25-184]()

---

## 5. Core Syntax Representation and Printing

The core syntactic structures of Pulse are defined in `Pulse.Syntax.Base` [pulse/src/checker/Pulse.Syntax.Base.fsti:1-268]() and manipulated using builder functions in `Pulse.Syntax.Builder` [pulse/src/checker/Pulse.Syntax.Builder.fst:1-71]().

### Core Syntax Types

| Module Entity | Role / Description |
| :--- | :--- |
| `st_term` / `st_term'` | Stateful terms (`Tm_Return`, `Tm_Abs`, `Tm_Bind`, `Tm_If`, `Tm_Match`, `Tm_While`, etc.) [pulse/src/checker/Pulse.Syntax.Base.fsti:212-268]() |
| `comp` | Computation types (`C_Tot`, `C_ST`, `C_STDiv`, `C_STAtomic`, `C_STGhost`) [pulse/src/checker/Pulse.Syntax.Base.fsti:109-115]() |
| `pattern` | Pattern matching constructs (`Pat_Cons`, `Pat_Constant`, `Pat_Var`, `Pat_Dot_Term`) [pulse/src/checker/Pulse.Syntax.Base.fsti:124-129]() |
| `proof_hint_type` | Proof assertions and automation hints (`ASSERT`, `FOLD`, `UNFOLD`, `RENAME`, `REWRITE`) [pulse/src/checker/Pulse.Syntax.Base.fsti:172-202]() |

### Equality and Pretty-Printing

- **Decidable Equality:** `Pulse.Syntax.Base` provides decidable equality functions such as `eq_st_term`, `eq_comp`, and `eq_hint_type` [pulse/src/checker/Pulse.Syntax.Base.fst:39-188]().
- **Pretty-Printing:** `Pulse.Syntax.Printer` and `Pulse.PP` implement the `printable` typeclass for terms, binders, computations, and stateful terms, enabling error reporting and proof state inspection (`[pulse/src/checker/Pulse.PP.fsti:43-71]`, `[pulse/src/checker/Pulse.Syntax.Printer.fst:169-212]()`).

**Sources:**
- `pulse/src/checker/Pulse.Syntax.Base.fsti` [pulse/src/checker/Pulse.Syntax.Base.fsti:1-268]()
- `pulse/src/checker/Pulse.Syntax.Base.fst` [pulse/src/checker/Pulse.Syntax.Base.fst:1-327]()
- `pulse/src/checker/Pulse.Syntax.Builder.fst` [pulse/src/checker/Pulse.Syntax.Builder.fst:1-71]()
- `pulse/src/checker/Pulse.Syntax.Printer.fst` [pulse/src/checker/Pulse.Syntax.Printer.fst:1-499]()
- `pulse/src/checker/Pulse.PP.fsti` [pulse/src/checker/Pulse.PP.fsti:1-98]()

---

## 6. Compiler Extension Interface

The Pulse syntax extension interfaces with the F* compiler via a plugin mechanism. 

```mermaid
graph TD
    FStarPipeline["F* Parser / Driver"] --> ExtInterface["PulseSyntaxExtension.ASTBuilder"]
    ExtInterface --> SplicedDecl["Splice(true, [id], check_pulse)"]
    SplicedDecl --> PulseMain["Pulse.Main.check_pulse"]
    PulseMain --> CoreChecker["Pulse Checker & Prover"]

    style FStarPipeline fill:#fff,stroke:#333,stroke-width:2px
    style CoreChecker fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: Compiler Extension Integration Interface*

### Summary of Compiler Hooks
- **Parser Hook:** Registered via `ASTBuilder.parse_extension_lang`, translating concrete syntax blocks into F* splices (`[pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:136-188]`).
- **Checker Dispatch:** Invokes `Pulse.Main.check_pulse` or `Pulse.Main.check_pulse_after_desugar` to typecheck the elaborated stateful terms against separation logic specifications (`[pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:32-34]()`).

**Sources:**
- `pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst` [pulse/src/syntax_extension/PulseSyntaxExtension.ASTBuilder.fst:32-188]()

---

# Page: Pulse Checker and Separation Logic Prover

# Pulse Checker and Separation Logic Prover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.Util.fst](pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.Util.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.WhileLoop.fst](pulse/lib/pulse/lib/Pulse.Lib.WhileLoop.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.WhileLoop.fsti](pulse/lib/pulse/lib/Pulse.Lib.WhileLoop.fsti)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Shift.fst](pulse/lib/pulse/lib/pledge/Pulse.Lib.Shift.fst)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Shift.fsti](pulse/lib/pulse/lib/pledge/Pulse.Lib.Shift.fsti)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.Util.fst](pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.Util.fst)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.Util.fsti](pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.Util.fsti)
- [pulse/share/pulse/examples/AuxPredicate.fst](pulse/share/pulse/examples/AuxPredicate.fst)
- [pulse/src/checker/Pulse.Checker.Abs.fst](pulse/src/checker/Pulse.Checker.Abs.fst)
- [pulse/src/checker/Pulse.Checker.Admit.fst](pulse/src/checker/Pulse.Checker.Admit.fst)
- [pulse/src/checker/Pulse.Checker.AssertWithBinders.fst](pulse/src/checker/Pulse.Checker.AssertWithBinders.fst)
- [pulse/src/checker/Pulse.Checker.AssertWithBinders.fsti](pulse/src/checker/Pulse.Checker.AssertWithBinders.fsti)
- [pulse/src/checker/Pulse.Checker.Base.fst](pulse/src/checker/Pulse.Checker.Base.fst)
- [pulse/src/checker/Pulse.Checker.Base.fsti](pulse/src/checker/Pulse.Checker.Base.fsti)
- [pulse/src/checker/Pulse.Checker.Bind.fst](pulse/src/checker/Pulse.Checker.Bind.fst)
- [pulse/src/checker/Pulse.Checker.Exists.fst](pulse/src/checker/Pulse.Checker.Exists.fst)
- [pulse/src/checker/Pulse.Checker.If.fst](pulse/src/checker/Pulse.Checker.If.fst)
- [pulse/src/checker/Pulse.Checker.ImpureSpec.fst](pulse/src/checker/Pulse.Checker.ImpureSpec.fst)
- [pulse/src/checker/Pulse.Checker.ImpureSpec.fsti](pulse/src/checker/Pulse.Checker.ImpureSpec.fsti)
- [pulse/src/checker/Pulse.Checker.IntroPure.fst](pulse/src/checker/Pulse.Checker.IntroPure.fst)
- [pulse/src/checker/Pulse.Checker.Match.fst](pulse/src/checker/Pulse.Checker.Match.fst)
- [pulse/src/checker/Pulse.Checker.Prover.Normalize.fst](pulse/src/checker/Pulse.Checker.Prover.Normalize.fst)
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
- [pulse/src/checker/Pulse.Lib.Core.Typing.fst](pulse/src/checker/Pulse.Lib.Core.Typing.fst)
- [pulse/src/checker/Pulse.Lib.Core.Typing.fsti](pulse/src/checker/Pulse.Lib.Core.Typing.fsti)
- [pulse/src/checker/Pulse.Recursion.fst](pulse/src/checker/Pulse.Recursion.fst)
- [pulse/src/checker/Pulse.Recursion.fsti](pulse/src/checker/Pulse.Recursion.fsti)
- [pulse/src/checker/Pulse.Reflection.Util.fst](pulse/src/checker/Pulse.Reflection.Util.fst)
- [pulse/src/checker/Pulse.Simplify.fst](pulse/src/checker/Pulse.Simplify.fst)
- [pulse/src/checker/Pulse.Simplify.fsti](pulse/src/checker/Pulse.Simplify.fsti)
- [pulse/src/checker/Pulse.Syntax.Pure.fst](pulse/src/checker/Pulse.Syntax.Pure.fst)
- [pulse/src/checker/Pulse.Typing.Combinators.fst](pulse/src/checker/Pulse.Typing.Combinators.fst)
- [pulse/src/checker/Pulse.Typing.Combinators.fsti](pulse/src/checker/Pulse.Typing.Combinators.fsti)
- [pulse/src/checker/Pulse.Typing.Env.fst](pulse/src/checker/Pulse.Typing.Env.fst)
- [pulse/src/checker/Pulse.Typing.Env.fsti](pulse/src/checker/Pulse.Typing.Env.fsti)
- [pulse/src/checker/Pulse.Typing.fst](pulse/src/checker/Pulse.Typing.fst)
- [pulse/test/ArrayTests.fst](pulse/test/ArrayTests.fst)
- [pulse/test/CombinatorArg.fst](pulse/test/CombinatorArg.fst)
- [pulse/test/Example.Hashtable.fst](pulse/test/Example.Hashtable.fst)
- [pulse/test/IfCascadeNoSMT.fst](pulse/test/IfCascadeNoSMT.fst)
- [pulse/test/ImpureSpec.fst](pulse/test/ImpureSpec.fst)
- [pulse/test/JoinBranchPost.fst](pulse/test/JoinBranchPost.fst)
- [pulse/test/JoinPostSuite.fst](pulse/test/JoinPostSuite.fst)
- [pulse/test/LoopInvariants.fst](pulse/test/LoopInvariants.fst)
- [pulse/test/Match.fst](pulse/test/Match.fst)
- [pulse/test/MatchBasic.fst](pulse/test/MatchBasic.fst)
- [pulse/test/MatchBasic.fst.output.expected](pulse/test/MatchBasic.fst.output.expected)
- [pulse/test/MatchRW.fst](pulse/test/MatchRW.fst)
- [pulse/test/MatchSpecPurification.fst](pulse/test/MatchSpecPurification.fst)
- [pulse/test/Matches.fst](pulse/test/Matches.fst)
- [pulse/test/SimplifySizeT.fst](pulse/test/SimplifySizeT.fst)
- [pulse/test/Test.Basic1.fst](pulse/test/Test.Basic1.fst)
- [pulse/test/TupleDepth.fst](pulse/test/TupleDepth.fst)
- [pulse/test/WithPureTest.fst](pulse/test/WithPureTest.fst)
- [pulse/test/bug-reports/BugWhileInv.fst](pulse/test/bug-reports/BugWhileInv.fst)
- [pulse/test/bug-reports/IntroGhost.fst](pulse/test/bug-reports/IntroGhost.fst)
- [pulse/test/bug-reports/RecordWithRefs.fst](pulse/test/bug-reports/RecordWithRefs.fst)
- [pulse/test/nolib/Bug357.fst](pulse/test/nolib/Bug357.fst)
- [pulse/test/nolib/NewMatch.fst](pulse/test/nolib/NewMatch.fst)
- [pulse/test/nolib/NoRewrite.fst](pulse/test/nolib/NoRewrite.fst)
- [pulse/test/nolib/TupleFun.fst](pulse/test/nolib/TupleFun.fst)

</details>



## Purpose and Scope

This document details the architecture and implementation of the Pulse type checker (`Pulse.Checker`) and separation logic prover (`Pulse.Checker.Prover`). Pulse is an imperative, concurrent programming DSL embedded in F* with native separation logic verification. The checker operates in a syntax-directed manner over stateful terms (`st_term`), maintaining typing environments, discharging proof obligations via Z3 and the internal separation logic prover loop, performing automatic frame inference, and handling post-condition hint inference and branch joining for conditionals and loops.

Sources: [pulse/src/checker/Pulse.Checker.fst:1-35](), [pulse/src/checker/Pulse.Checker.Prover.fst:1-52]()

---

## Syntax-Directed Checking of State Terms (`st_term`)

The core typechecking entry point orchestrates syntax-directed checking of stateful terms (`st_term`). Each syntactic construct—such as sequencing (`Tm_Bind`), conditionals (`Tm_If`), pattern matching (`Tm_Match`), loops (`Tm_While`), abstractions (`Tm_Abs`), and assertions (`Tm_ProofHintWithBinders`)—is processed by specialized sub-modules under `Pulse.Checker.*`.

```mermaid
graph TD
    Checker["Pulse.Checker.check"] --> MatchChk["Pulse.Checker.Match<br/>check_branch"]
    Checker --> IfChk["Pulse.Checker.If<br/>join_branch_effects"]
    Checker --> WhileChk["Pulse.Checker.While<br/>check_while"]
    Checker --> AbsChk["Pulse.Checker.Abs<br/>mk_abs / arrow_of_abs"]
    Checker --> BindChk["Pulse.Checker.Bind<br/>check_bind"]
    
    MatchChk --> ProverLoop["Pulse.Checker.Prover"]
    IfChk --> ProverLoop
    WhileChk --> ProverLoop
    BindChk --> ProverLoop
```

Sources: [pulse/src/checker/Pulse.Checker.fst:36-51](), [pulse/src/checker/Pulse.Checker.Match.fst:118-168]()

When checking a stateful term, the checker threads a separation logic context (`slprop`) representing available resources, along with an typing environment (`env`) and a post-condition hint (`post_hint`). For instance, pattern matching (`Pulse.Checker.Match`) pushes negated branch conditions for all preceding patterns into the environment before checking each branch body [pulse/src/checker/Pulse.Checker.Match.fst:63-81]().

Sources: [pulse/src/checker/Pulse.Checker.Match.fst:33-81](), [pulse/src/checker/Pulse.Checker.If.fst:32-121]()

---

## Typing Environments and Derivations

The Pulse typing environment (`env`) extends F*'s core typing environment (`FStar.Tactics.V2.env`) with separation logic assertions, binders, label jumps, and effect annotations.

```mermaid
graph LR
    Env["Pulse.Typing.Env.env"] --> FStarEnv["FStar.Tactics.V2.env"]
    Env --> Bindings["List of Bindings<br/>BindingVar / BindingPost / BindingGotoLabel"]
    Env --> EffectAnn["Effect Annotations<br/>STT / STTDiv / Ghost / Atomic"]
```

Sources: [pulse/src/checker/Pulse.Typing.Env.fst:1-40](), [pulse/src/checker/Pulse.Checker.Base.fst:109-127]()

### Key Data Structures and Judgments
- **`env`**: Defined in `Pulse.Typing.Env`, tracking local variables, universes, and separation logic resources [pulse/src/checker/Pulse.Typing.Env.fst:1-50]().
- **`post_hint`**: Specifies expected return types, universe levels, and postcondition slprops [pulse/src/checker/Pulse.Checker.Base.fst:109-113]().
- **Elaboration Judgments**: Pulse terms elaborate into F* reflection typing judgments (`rt_typing`, `rt_tot_typing`, `rt_equiv`), bridging concrete Pulse syntax with F*'s core typechecker and SMT encoder [pulse/src/checker/Pulse.Reflection.Util.fst:43-56]().

Sources: [pulse/src/checker/Pulse.Checker.Base.fst:96-135](), [pulse/src/checker/Pulse.Reflection.Util.fst:40-57]()

---

## Frame Inference and the Prover Loop

The separation logic prover (`Pulse.Checker.Prover`) manages resource assertions (`slprop`) and discharges entailments between context resources and goal resources (frame inference).

```mermaid
graph TB
    Prover["Pulse.Checker.Prover"] --> Inspect["inspect_slprop<br/>Decomposes slprop into slprop_view"]
    Inspect --> Views["Pure / WithPure / Atom / Exists / Star"]
    Views --> ProverLoop["Prover Loop / Matching Engine<br/>Pulse.Checker.Prover.Match"]
    ProverLoop --> Entailment["Discharge via Z3 / Prover Lemmas (plem)"]
```

Sources: [pulse/src/checker/Pulse.Checker.Prover.fst:45-140]()

### Core Prover Types and Views
- **`slprop_view`**: A structural view of separation logic propositions used for syntax-directed matching and proof search [pulse/src/checker/Pulse.Checker.Prover.fst:45-51]().
  - `Pure term`: Pure propositions (`tm_pure p`).
  - `WithPure term ppname term`: Pure-guarded spatial propositions (`tm_with_pure`).
  - `Exists universe binder term`: Existential quantifiers (`tm_exists_sl`).
  - `Atom head_id bool (option (list term)) slprop`: Atomic resource predicates (e.g., `pts_to`).
  - `IsUnreachable`: Contradiction marker (`tm_is_unreachable`).
- **`inspect_slprop`**: Recursively inspects an `slprop` in a given `penv` to produce a list of `slprop_view` elements [pulse/src/checker/Pulse.Checker.Prover.fst:117-157]().

Sources: [pulse/src/checker/Pulse.Checker.Prover.fst:45-157]()

---

## Prover Lemmas (`plem`)

Pulse supports extensible proof automation via user-defined or library-provided prover lemmas (`plem`), which guide resource introduction and elimination during proof search.

```mermaid
graph LR
    PlemDef["plem<br/>plem_lid, plem_kind, plem_prop_head"] --> Kinds["plem_kind_t<br/>EagerElim / EagerIntro / Intro"]
    Kinds --> PEnv["penv<br/>penv_plems enabled/disabled"]
    PEnv --> ProverEngine["Prover Application Engine"]
```

Sources: [pulse/src/checker/Pulse.Checker.Prover.fst:53-78]()

### Prover Lemma Kinds and Attributes
- **`plem_kind_t`**:
  - `EagerElim`: Lemmas applied automatically to eliminate resources when matched in the context.
  - `EagerIntro`: Lemmas applied eagerly to introduce resources.
  - `Intro`: Goal-directed introduction lemmas.
- **Attributes**: Lemmas are tagged using reflection attributes such as `pulse_eager_elim`, `pulse_eager_intro`, and `pulse_intro` [pulse/src/checker/Pulse.Checker.Prover.fst:160-165]().

Sources: [pulse/src/checker/Pulse.Checker.Prover.fst:53-65, 160-188]()

---

## Post-Hint Inference and Branch Joining

When checking conditional branching (`Pulse.Checker.If`) or control flow without explicit postconditions, Pulse infers postcondition hints and joins branch computations.

```mermaid
graph TD
    Branches["Branch 1 (c1) & Branch 2 (c2)"] --> JoinEffects["join_branch_effects<br/>Pulse.Checker.If"]
    JoinEffects --> EffectCompat["Align Effects<br/>STT / STTDiv / Atomic / Ghost"]
    JoinEffects --> Candidate["post_hint_of_candidate<br/>Check slprop validity in env"]
    Candidate --> HoistExists["hoist_exists / split_pure_deps<br/>Pulse.JoinComp"]
    HoistExists --> ValidatedPost["Validated Joined Postcondition"]
```

Sources: [pulse/src/checker/Pulse.Checker.If.fst:76-150](), [pulse/src/checker/Pulse.JoinComp.fst:50-96]()

### Key Joining Mechanisms
- **`join_branch_effects`**: Reconciles the effect annotations of two branches, lifting ghost computations or combining atomic invariant names via `tm_join_inames` [pulse/src/checker/Pulse.Checker.If.fst:76-120]().
- **`hoist_exists` and `split_pure_deps`**: Deconstructs branch postconditions in `Pulse.JoinComp` by hoisting existential quantifiers and separating pure dependencies from spatial resources [pulse/src/checker/Pulse.JoinComp.fst:50-96]().
- **`post_hint_of_candidate`**: Core-checks inferred candidate postconditions against the outer environment to ensure they do not improperly capture branch-local variables [pulse/src/checker/Pulse.Checker.If.fst:144-150]().

Sources: [pulse/src/checker/Pulse.Checker.If.fst:76-150](), [pulse/src/checker/Pulse.JoinComp.fst:50-110]()

---

## Simplification and Normalization

Before and during proof search, separation logic assertions and pure terms undergo normalization and simplification.

```mermaid
graph LR
    Term["Raw slprop / term"] --> Norm["Pulse.Checker.Prover.Normalize<br/>Normalization primitives"]
    Norm --> PureChk["Pulse.Checker.Pure<br/>rtb_core_check_term / check_prop_validity"]
    PureChk --> Z3Solver["Discharged via F* SMT / Tactics Core"]
```

Sources: [pulse/src/checker/Pulse.Checker.Pure.fst:68-158]()

### Core Utilities
- **`Pulse.Checker.Pure`**: Interfaces with F*'s reflection typing and tactic core (`FStar.Stubs.Tactics.V2.Builtins`) to check types, universes (`rtb_universe_of`), subtyping (`rtb_check_subtyping`), and proposition validity (`rtb_check_prop_validity`) [pulse/src/checker/Pulse.Checker.Pure.fst:68-158]().
- **`Pulse.Checker.Prover.Normalize`**: Provides normalization strategies specialized for slprops, unfolding predicates, and simplifying separating conjunctions.

Sources: [pulse/src/checker/Pulse.Checker.Pure.fst:68-158](), [pulse/src/checker/Pulse.Checker.Prover.Normalize.fst:1-30]()

---

# Page: PulseCore Semantics and Memory Model

# PulseCore Semantics and Memory Model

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
- [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fst](pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fsti](pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.FlippableInv.fst](pulse/lib/pulse/lib/Pulse.Lib.FlippableInv.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.FlippableInv.fsti](pulse/lib/pulse/lib/Pulse.Lib.FlippableInv.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Mutex.fst](pulse/lib/pulse/lib/Pulse.Lib.Mutex.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Mutex.fsti](pulse/lib/pulse/lib/Pulse.Lib.Mutex.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fst](pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fsti](pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fsti)
- [pulse/share/pulse/examples/GhostStateMachine.fst](pulse/share/pulse/examples/GhostStateMachine.fst)
- [pulse/share/pulse/examples/Invariant.fst](pulse/share/pulse/examples/Invariant.fst)
- [pulse/share/pulse/examples/PulseCorePaper.S2.Lock.fst](pulse/share/pulse/examples/PulseCorePaper.S2.Lock.fst)
- [pulse/share/pulse/examples/by-example/ParallelIncrement.fst](pulse/share/pulse/examples/by-example/ParallelIncrement.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.AtomicsAndInvariants.fst](pulse/share/pulse/examples/by-example/PulseTutorial.AtomicsAndInvariants.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.PCMParallelIncrement.fst](pulse/share/pulse/examples/by-example/PulseTutorial.PCMParallelIncrement.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.ParallelIncrement.fst](pulse/share/pulse/examples/by-example/PulseTutorial.ParallelIncrement.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.SpinLock.fst](pulse/share/pulse/examples/by-example/PulseTutorial.SpinLock.fst)

</details>



## Purpose and Scope

PulseCore provides the formal semantic foundation, memory model, and logical framework for **Pulse**, a concurrent separation logic DSL embedded in F*. PulseCore bridges high-level separation logic propositions (`slprop`), Partial Commutative Monoids (PCMs), indirection theory (supporting impredicative invariants and step-indexing), and effectful computation types (`stt`, `stt_atomic`, `stt_ghost`) exposed through `Pulse.Lib.Core`.

This page details the underlying heap and pre-memory structures, indirection theory semantics, separation logic connectives, concurrency invariants, synchronization primitives (such as spin locks and cancellable invariants), and the core computation interfaces.

Sources: [pulse/lib/core/Pulse.Lib.Core.fsti:1-195](), [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:1-120]()

---

## PulseCore Memory Model and Indirection Theory

PulseCore's memory model is built on top of a foundational heap signature and an indirection theory that handles higher-order store, semantic indexing, and resource evolution. 

```mermaid
graph TB
    subgraph "Memory Structures"
        PreMem["premem<br/>Underlying pre-memory representation"]
        Mem["mem = w:premem { mem_ok w }<br/>Well-formed memory state"]
        TimelessHeap["timeless_heap<br/>Base heap state for timeless resources"]
        Hogs["hogs (read a)<br/>Higher-order ghost state / invariants / predicates"]
    end
    
    subgraph "Memory Ordering & Evolution"
        MemLe["mem_le a b<br/>Monotonic memory preorder"]
        Age["age1 w / age_to w n<br/>Time passing and step-indexing"]
        DisjointMem["disjoint_mem w0 w1<br/>Separation logic disjointness"]
    end
    
    PreMem --> Mem
    Mem --> TimelessHeap
    Mem --> Hogs
    MemLe --> Age
    
    style PreMem fill:#f9f9f9
    style Mem fill:#f9f9f9
    style MemLe fill:#f9f9f9
```

### Memory States and Pre-Memory
A memory state in PulseCore is represented as a `premem` satisfying the `mem_ok` predicate, defining a `mem` [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:80-88](). Each memory contains:
- A timeless heap (`timeless_heap_of`) managed by `PulseCore.BaseHeapSig` [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:38-39]().
- Higher-order ghost states (`hogs`), which map addresses to predicates or invariants [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:31-32]().
- Credit counters (`credits`) and current location identifiers (`current_loc`) [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:40-41]().

### Monotonicity and Aging
The memory preorder `mem_le` enforces that credits, levels, timeless heaps, and program locations evolve monotonically [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:36-43](). Indirection theory uses aging (`age1` and `age_to`) to support step-indexed semantics and impredicative invariants [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:51-62,114-117]().

Sources: [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:1-132]()

---

## Separation Logic Propositions (`slprop`) and PCMs

Separation logic assertions in Pulse are represented by the `slprop` type, defined semantically as monotonic and hereditary predicates over pre-memories (`mem_pred`) [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:63-66,110-113]().

```mermaid
graph TB
    subgraph "slprop Definitions"
        Slprop["slprop<br/>Type u#4, premem -> prop"]
        SlpropOk["slprop_ok p<br/>Hereditary /\ Mem_pred_affine"]
        Timeless["timeless p<br/>Independent of semantic time / step-index"]
    end
    
    subgraph "Core slprop Connectives"
        Emp["emp<br/>Empty resource"]
        Pure["pure p<br/>Pure proposition lifting"]
        Star["p ** q<br/>Separating conjunction"]
        Exists["exists* x. p x<br/>Existential resource quantification"]
    end
    
    Slprop --> SlpropOk
    Slprop --> Timeless
    Slprop --> Emp
    Slprop --> Pure
    Slprop --> Star
    Slprop --> Exists
    
    style Slprop fill:#f9f9f9
    style Star fill:#f9f9f9
```

### Affine and Hereditary Properties
Every `slprop` must satisfy `slprop_ok`, which combines:
1. **Hereditary**: Preservation under aging (`p h ==> p (age1_ h)`) [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:61]().
2. **Affine / Monotonic (mem_pred_affine)**: Monotonicity under the memory preorder (`mem_le a b /\ p a ==> p b`) [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:46-47]().

### Equivalence and Algebraic Laws
`Pulse.Lib.Core` exports equivalence relations on `slprop` (`slprop_equiv`) along with standard structural laws [pulse/lib/core/Pulse.Lib.Core.fsti:103-146]():
- **Unit**: `emp ** x` is equivalent to `x` (`slprop_equiv_unit`) [pulse/lib/core/Pulse.Lib.Core.fsti:127]().
- **Commutativity**: `p1 ** p2` is equivalent to `p2 ** p1` (`slprop_equiv_comm`) [pulse/lib/core/Pulse.Lib.Core.fsti:129-130]().
- **Associativity**: `(p1 ** p2) ** p3` is equivalent to `p1 ** (p2 ** p3)` (`slprop_equiv_assoc`) [pulse/lib/core/Pulse.Lib.Core.fsti:132-133]().

Sources: [pulse/lib/core/Pulse.Lib.Core.fsti:67-169](), [pulse/lib/core/PulseCore.IndirectionTheorySep.fst:63-67,110-113,191-206]()

---

## Actions, Atomics, and Computation Types

Pulse computations are categorized by effect levels tracking atomicity, observability, and permission requirements. These are defined in `PulseCore.Atomic` and re-exported in `Pulse.Lib.Core` [pulse/lib/core/Pulse.Lib.Core.fst:158-195]().

```mermaid
graph TB
    subgraph "Computation Types"
        STT["stt a pre post<br/>General stateful computation (potentially divergent)"]
        Atomic["stt_atomic a #obs inames pre post<br/>Atomic action running under active invariants"]
        Ghost["stt_ghost a inames pre post<br/>Purely ghost computation (erased at runtime)"]
    end
    
    subgraph "Execution Features"
        Obs["observability<br/>Observable vs Unobservable actions"]
        Inames["inames<br/>Ghost sets of opened invariant names"]
        Frame["Frame rule<br/>Automatic resource framing across binds"]
    end
    
    STT --> Atomic
    Atomic --> Ghost
    Atomic --> Obs
    Atomic --> Inames
    
    style STT fill:#f9f9f9
    style Atomic fill:#f9f9f9
    style Ghost fill:#f9f9f9
```

### Computation Type Definitions
- **`stt a pre post`**: The general stateful computation type. It consumes resource `pre` in the initial memory and produces result `val: a` alongside resource `post val` [pulse/lib/core/Pulse.Lib.Core.fst:160]().
- **`stt_atomic a #obs inames pre post`**: An atomic action executed while guarding against a set of opened invariants (`inames`) with specified `observability` [pulse/lib/core/Pulse.Lib.Core.fst:178]().
- **`stt_ghost a inames pre post`**: A ghost computation that executes purely at the verification level with zero runtime footprint [pulse/lib/core/Pulse.Lib.Core.fst:192]().

Sources: [pulse/lib/core/Pulse.Lib.Core.fst:158-195](), [pulse/lib/core/Pulse.Lib.Core.fsti]()

---

## Invariants and Synchronization Primitives

Pulse manages shared state through guarded invariants (`iname`) and synchronization wrappers built on top of separation logic [pulse/lib/core/Pulse.Lib.Core.fsti:174-203]().

```mermaid
graph TB
    subgraph "Invariant Architecture"
        IName["iname / iref<br/>Invariant identifier token"]
        InvProp["inv i p<br/>Resource p protected by invariant i"]
        CInv["cinv<br/>Cancellable invariant wrapper (Pulse.Lib.CancellableInvariant)"]
        SpinLock["lock<br/>Spin lock built on cinv (Pulse.Lib.SpinLock)"]
    end
    
    subgraph "Operations"
        NewInv["new_invariant p<br/>Allocates an invariant protecting p"]
        WithInv["with_invariants ... { f() }<br/>Temporarily opens invariant i"]
        Cancell["cancel c<br/>Tears down a cancellable invariant"]
    end
    
    IName --> InvProp
    InvProp --> CInv
    CInv --> SpinLock
    IName --> NewInv
    NewInv --> WithInv
    
    style IName fill:#f9f9f9
    style CInv fill:#f9f9f9
    style SpinLock fill:#f9f9f9
```

### Cancellable Invariants (`Pulse.Lib.CancellableInvariant`)
Cancellable invariants allow invariants to be dynamically created and later destroyed/cancelled to reclaim the underlying resource.
- **`cinv_vp c v`**: The invariant valuation predicate associated with cancellable invariant `c` [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fsti:28]().
- **`active c p`**: Fractional permissions indicating ownership and ability to unpack or cancel the invariant [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fsti:34]().
- **`cancel c`**: Tearing down the invariant given full `active c 1.0R` permission and a later credit [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fsti:80-85]().

### Spin Locks (`Pulse.Lib.SpinLock`)
Using cancellable invariants, `Pulse.Lib.SpinLock` implements verified spin locks over atomic CAS (Compare-And-Swap) operations [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fst:45-139]():
- **`lock_alive l #p v`**: Asserts that lock `l` is live with permission `p` protecting resource `v` [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fsti:26-30]().
- **`acquire` / `release`**: Synchronization primitives that safely check out and return the protected resource `v` [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fsti:42-51]().

Sources: [pulse/lib/pulse/lib/Pulse.Lib.CancellableInvariant.fst:1-189](), [pulse/lib/pulse/lib/Pulse.Lib.SpinLock.fst:1-234]()

---

# Page: Pulse Standard Libraries

# Pulse Standard Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/lib/core/PulseCore.InstantiatedSemantics.fst](pulse/lib/core/PulseCore.InstantiatedSemantics.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fst](pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fsti](pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.PtsTo.fst](pulse/lib/pulse/lib/Pulse.Lib.Array.PtsTo.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.PtsTo.fsti](pulse/lib/pulse/lib/Pulse.Lib.Array.PtsTo.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fst](pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fsti](pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Box.fst](pulse/lib/pulse/lib/Pulse.Lib.Box.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Box.fsti](pulse/lib/pulse/lib/Pulse.Lib.Box.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fst](pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fsti](pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.GhostFractionalTable.fst](pulse/lib/pulse/lib/Pulse.Lib.GhostFractionalTable.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.GhostFractionalTable.fsti](pulse/lib/pulse/lib/Pulse.Lib.GhostFractionalTable.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.GhostReference.fst](pulse/lib/pulse/lib/Pulse.Lib.GhostReference.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.GhostReference.fsti](pulse/lib/pulse/lib/Pulse.Lib.GhostReference.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.HashTable.Spec.fst](pulse/lib/pulse/lib/Pulse.Lib.HashTable.Spec.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.HashTable.fst](pulse/lib/pulse/lib/Pulse.Lib.HashTable.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.InsertionSort.fst](pulse/lib/pulse/lib/Pulse.Lib.InsertionSort.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fst](pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fsti](pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.PCM.FractionalPreorder.fst](pulse/lib/pulse/lib/Pulse.Lib.PCM.FractionalPreorder.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Primitives.fst](pulse/lib/pulse/lib/Pulse.Lib.Primitives.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Primitives.fsti](pulse/lib/pulse/lib/Pulse.Lib.Primitives.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fst](pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fsti](pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Reference.fst](pulse/lib/pulse/lib/Pulse.Lib.Reference.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Reference.fsti](pulse/lib/pulse/lib/Pulse.Lib.Reference.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fst](pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fsti](pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.RingBuffer.fst](pulse/lib/pulse/lib/Pulse.Lib.RingBuffer.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.RingBuffer.fsti](pulse/lib/pulse/lib/Pulse.Lib.RingBuffer.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.SLPropTable.fst](pulse/lib/pulse/lib/Pulse.Lib.SLPropTable.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.SLPropTable.fsti](pulse/lib/pulse/lib/Pulse.Lib.SLPropTable.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Slice.Util.fst](pulse/lib/pulse/lib/Pulse.Lib.Slice.Util.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Slice.fst](pulse/lib/pulse/lib/Pulse.Lib.Slice.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Slice.fsti](pulse/lib/pulse/lib/Pulse.Lib.Slice.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Vec.fst](pulse/lib/pulse/lib/Pulse.Lib.Vec.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Vec.fsti](pulse/lib/pulse/lib/Pulse.Lib.Vec.fsti)
- [pulse/lib/pulse/lib/class/Pulse.Class.PtsTo.fst](pulse/lib/pulse/lib/class/Pulse.Class.PtsTo.fst)
- [pulse/share/pulse/examples/PulseExample.BubbleSort.fst](pulse/share/pulse/examples/PulseExample.BubbleSort.fst)
- [pulse/share/pulse/examples/Quicksort.Base.fst](pulse/share/pulse/examples/Quicksort.Base.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Algorithms.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Algorithms.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Array.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Array.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Conditionals.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Conditionals.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Existentials.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Existentials.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Ghost.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Ghost.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.ImplicationAndForall.fst](pulse/share/pulse/examples/by-example/PulseTutorial.ImplicationAndForall.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.LinkedList.fst](pulse/share/pulse/examples/by-example/PulseTutorial.LinkedList.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Ref.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Ref.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.UserDefinedPredicates.fst](pulse/share/pulse/examples/by-example/PulseTutorial.UserDefinedPredicates.fst)
- [pulse/share/pulse/examples/by-example/exercises/PulseTutorialExercises.SumArray.fst](pulse/share/pulse/examples/by-example/exercises/PulseTutorialExercises.SumArray.fst)
- [pulse/share/pulse/examples/dice/dpe/DPE.fsti](pulse/share/pulse/examples/dice/dpe/DPE.fsti)
- [pulse/share/pulse/examples/dice/external/l0/L0Core.fsti](pulse/share/pulse/examples/dice/external/l0/L0Core.fsti)
- [pulse/share/pulse/examples/dice/l0/L0Types.fst](pulse/share/pulse/examples/dice/l0/L0Types.fst)
- [pulse/share/pulse/examples/dice/l0/L0Types.fsti](pulse/share/pulse/examples/dice/l0/L0Types.fsti)
- [pulse/test/BorrowsExample.fst](pulse/test/BorrowsExample.fst)
- [pulse/test/Bug4777.fst](pulse/test/Bug4777.fst)
- [pulse/test/Example.Slice.fst](pulse/test/Example.Slice.fst)
- [pulse/test/bug-reports/JoinIf.fst](pulse/test/bug-reports/JoinIf.fst)
- [ulib/FStar.Algebra.CommMonoid.Fold.Nested.fst](ulib/FStar.Algebra.CommMonoid.Fold.Nested.fst)

</details>



The purpose and scope of this section cover the core standard library modules provided by Pulse (`pulse/lib/pulse/lib/`), offering verified memory abstractions (references, boxes, arrays, slices, and pointers), concurrency primitives (locks, condition variables, tasks, pledges/trades), and verified data structures (linked lists, hash tables, priority queues, and resizable vectors). These libraries enable systems programming with separation-logic verification guarantees directly within F*.

---

## 1. Memory Abstractions: References, Boxes, Arrays, Slices, and Pointers

Pulse standard libraries build upon fractional permissions and core PCM models (`Pulse.Lib.Core`, `Pulse.Lib.PCMReference`) to define safe pointer types with precise ownership semantics.

### References and Boxes
- **`Pulse.Lib.Reference`** (`[pulse/lib/pulse/lib/Pulse.Lib.Reference.fsti]()`): Defines mutable references (`ref t`) with points-to predicates (`pts_to r #p v`), supporting fractional permissions (`p`), reading (`!r`), writing (`r := v`), sharing, and gathering.
- **`Pulse.Lib.Box`** (`[pulse/lib/pulse/lib/Pulse.Lib.Box.fsti]()`): Implements owned heap boxes (`box t`) that manage unshared heap allocation, supporting creation, dereferencing, assignment, and freeing.

### Arrays, Array Pointers, and Slices
- **`Pulse.Lib.Array.Core`** (`[pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fsti]()`): Introduces base arrays (`array t`) and mask-based points-to predicates (`pts_to_mask`) backed by PCM fraction arrays (`Pulse.Lib.PCM.Array`), handling allocation, length tracking, and cross-thread sharing (`is_send`).
- **`Pulse.Lib.ArrayPtr`** (`[pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fsti]()`): Provides pointer arithmetic over arrays (`ptr t`), supporting sub-array slicing, pointer offset manipulation, null checks, and conversions to/from references (`as_ref`, `to_ref`).
- **`Pulse.Lib.Slice`** (`[pulse/lib/pulse/lib/Pulse.Lib.Slice.fsti]()`): Implements Rust-style slices (`slice t`) containing a pointer and a fixed length (`len s`). It provides safe indexing (`.(i)`), updates (`.(i)<-v`), splitting (`split`), joining (`join`), and subslicing with fractional permission support.

```mermaid
graph TD
    A["Pulse.Lib.Array.Core"] -->|Backed by PCM Arrays| B["Pulse.Lib.ArrayPtr"]
    B -->|Encapsulates base & length| C["Pulse.Lib.Slice"]
    D["Pulse.Lib.Reference"] -->|Interop via array_at| B
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Relationship between Array abstractions, Array Pointers, and Slices.*

Sources:
- `[pulse/lib/pulse/lib/Pulse.Lib.Reference.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.Box.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.Array.Core.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.ArrayPtr.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.Slice.fsti]()`

---

## 2. Concurrency Primitives and Trades

Concurrency in Pulse relies on separation logic invariants, locks, condition variables, and linear implications (trades/pledges).

### Locks and Condition Variables
- **Locks**: Guard shared data structures using separation logic invariants. Threads acquire locks to temporarily unpack the invariant into local resources.
- **`Pulse.Lib.ConditionVar`** (`[pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fsti]()`): Provides condition variables for thread synchronization, enabling threads to wait on predicates associated with locks and signal or broadcast updates.

### Trades and Pledges
- **`Pulse.Lib.Trade`**: Implements linear implications (`p @==> q` or `trade p q`), allowing a thread to trade ownership of resource `p` for a deferred promise of resource `q`. This is heavily used in lock invariants, joinable tasks, and resource hand-off protocols.

```mermaid
graph LR
    Thread1["Thread 1"] -->|Acquires Lock & Waits| CV["Pulse.Lib.ConditionVar"]
    CV -->|Signals Condition| Thread2["Thread 2"]
    Thread2 -->|Fulfills Trade| Trade["Pulse.Lib.Trade"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Concurrency synchronization flow using Condition Variables and Trades.*

Sources:
- `[pulse/lib/pulse/lib/Pulse.Lib.ConditionVar.fsti]()`

---

## 3. Verified Data Structures

Pulse provides a suite of verified data structures built on top of its memory and pointer primitives, ensuring memory safety and functional correctness.

### Linked Lists
- **`Pulse.Lib.LinkedList`** (`[pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fsti]()`): Implements singly linked lists (`llist t`) with recursive separation logic predicates (`is_list x l`) connecting heap node pointers to pure F* lists (`list t`). Operations like `head`, `pop`, `length`, and `tail` maintain functional correctness.

```mermaid
graph TD
    LL["llist t"] -->|Some v| Node["node_ptr t (box/ref)"]
    Node -->|Points to| Data["node { head: t, tail: llist t }"]
    Data -->|Recursive is_list| Next["Next llist t"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: Memory layout and predicate structure of `Pulse.Lib.LinkedList`.*

### Hash Tables
- **`Pulse.Lib.HashTable`** (`[pulse/lib/pulse/lib/Pulse.Lib.HashTable.fst]()`): Implements an open-addressing hash table backed by vectors (`Pulse.Lib.Vec`). It uses logical specifications (`Pulse.Lib.HashTable.Spec`) to verify lookup, insertion, and resizing while maintaining separation logic models (`models ht pht`).

### Priority Queues and Resizable Vectors
- **`Pulse.Lib.ResizableVec`** (`[pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fsti]()`): Provides dynamically resizing arrays with verified reallocation and capacity invariants.
- **`Pulse.Lib.PriorityQueue`** (`[pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fsti]()`): Implements a binary heap-based priority queue over resizable vectors, parametrized by total order modules (`Pulse.Lib.TotalOrder`), ensuring heap invariants (`is_heap`) through sift-up and sift-down operations.

Sources:
- `[pulse/lib/pulse/lib/Pulse.Lib.LinkedList.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.HashTable.fst]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.ResizableVec.fsti]()`
- `[pulse/lib/pulse/lib/Pulse.Lib.PriorityQueue.fsti]()`

---

# Page: Pulse Examples, Tutorial, and Extraction

# Pulse Examples, Tutorial, and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fst](pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fsti](pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.fst](pulse/lib/pulse/lib/Pulse.Lib.Array.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Array.fsti](pulse/lib/pulse/lib/Pulse.Lib.Array.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Deque.fst](pulse/lib/pulse/lib/Pulse.Lib.Deque.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Deque.fsti](pulse/lib/pulse/lib/Pulse.Lib.Deque.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.DequeRef.fst](pulse/lib/pulse/lib/Pulse.Lib.DequeRef.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.InsertionSort.fsti](pulse/lib/pulse/lib/Pulse.Lib.InsertionSort.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Pervasives.fst](pulse/lib/pulse/lib/Pulse.Lib.Pervasives.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.fst](pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.fsti](pulse/lib/pulse/lib/Pulse.Lib.SeqMatch.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.Spec.AVLTree.fst](pulse/lib/pulse/lib/Pulse.Lib.Spec.AVLTree.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Task.fst](pulse/lib/pulse/lib/Pulse.Lib.Task.fst)
- [pulse/lib/pulse/lib/Pulse.Lib.Task.fsti](pulse/lib/pulse/lib/Pulse.Lib.Task.fsti)
- [pulse/lib/pulse/lib/Pulse.Lib.TotalOrder.fst](pulse/lib/pulse/lib/Pulse.Lib.TotalOrder.fst)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fst](pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fst)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fsti](pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fsti)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.fst](pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.fst)
- [pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.fsti](pulse/lib/pulse/lib/pledge/Pulse.Lib.Trade.fsti)
- [pulse/share/pulse/examples/Demo.MultiplyByRepeatedAddition.fst](pulse/share/pulse/examples/Demo.MultiplyByRepeatedAddition.fst)
- [pulse/share/pulse/examples/Fibo32.fst](pulse/share/pulse/examples/Fibo32.fst)
- [pulse/share/pulse/examples/Fibonacci.fst](pulse/share/pulse/examples/Fibonacci.fst)
- [pulse/share/pulse/examples/MSort.Base.fst](pulse/share/pulse/examples/MSort.Base.fst)
- [pulse/share/pulse/examples/MSort.Parallel.fst](pulse/share/pulse/examples/MSort.Parallel.fst)
- [pulse/share/pulse/examples/MSort.Sequential.fst](pulse/share/pulse/examples/MSort.Sequential.fst)
- [pulse/share/pulse/examples/MSort.Task.fst](pulse/share/pulse/examples/MSort.Task.fst)
- [pulse/share/pulse/examples/PledgeArith.fst](pulse/share/pulse/examples/PledgeArith.fst)
- [pulse/share/pulse/examples/PulseExample.BinarySearch.fst](pulse/share/pulse/examples/PulseExample.BinarySearch.fst)
- [pulse/share/pulse/examples/PulseExample.ContiguousSubSequence.fst](pulse/share/pulse/examples/PulseExample.ContiguousSubSequence.fst)
- [pulse/share/pulse/examples/PulseLambdas.fst](pulse/share/pulse/examples/PulseLambdas.fst)
- [pulse/share/pulse/examples/Quicksort.Task.fst](pulse/share/pulse/examples/Quicksort.Task.fst)
- [pulse/share/pulse/examples/ZetaHashAccumulator.fst](pulse/share/pulse/examples/ZetaHashAccumulator.fst)
- [pulse/share/pulse/examples/by-example/PulseByExample.fst](pulse/share/pulse/examples/by-example/PulseByExample.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Box.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Box.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.HigherOrder.fst](pulse/share/pulse/examples/by-example/PulseTutorial.HigherOrder.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Intro.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Intro.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.Loops.fst](pulse/share/pulse/examples/by-example/PulseTutorial.Loops.fst)
- [pulse/share/pulse/examples/by-example/PulseTutorial.MonotonicRef.fst](pulse/share/pulse/examples/by-example/PulseTutorial.MonotonicRef.fst)
- [pulse/share/pulse/examples/by-example/solutions/PulseTutorialSolutions.SumArray.fst](pulse/share/pulse/examples/by-example/solutions/PulseTutorialSolutions.SumArray.fst)
- [pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.Extern.fsti](pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.Extern.fsti)
- [pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.fst](pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.fst)
- [pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Map.fst](pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Map.fst)
- [pulse/share/pulse/examples/dice/cbor/CDDL.Pulse.fst](pulse/share/pulse/examples/dice/cbor/CDDL.Pulse.fst)
- [pulse/share/pulse/examples/dice/dpe/DPE.Messages.Parse.fst](pulse/share/pulse/examples/dice/dpe/DPE.Messages.Parse.fst)
- [pulse/share/pulse/examples/dice/dpe/DPE.TestClient.fst](pulse/share/pulse/examples/dice/dpe/DPE.TestClient.fst)
- [pulse/share/pulse/examples/dice/dpe/DPE.fst](pulse/share/pulse/examples/dice/dpe/DPE.fst)
- [pulse/share/pulse/examples/dice/dpe/DPETypes.fsti](pulse/share/pulse/examples/dice/dpe/DPETypes.fsti)
- [pulse/share/pulse/examples/dice/dpe/DPE_CBOR.fst](pulse/share/pulse/examples/dice/dpe/DPE_CBOR.fst)
- [pulse/share/pulse/examples/dice/engine/EngineCore.fst](pulse/share/pulse/examples/dice/engine/EngineCore.fst)
- [pulse/share/pulse/examples/dice/engine/EngineTypes.fst](pulse/share/pulse/examples/dice/engine/EngineTypes.fst)
- [pulse/share/pulse/examples/dice/engine/EngineTypes.fsti](pulse/share/pulse/examples/dice/engine/EngineTypes.fsti)
- [pulse/share/pulse/examples/dice/external/c/dice/dice_externs.h](pulse/share/pulse/examples/dice/external/c/dice/dice_externs.h)
- [pulse/share/pulse/examples/dice/external/hacl/EverCrypt.Ed25519.fsti](pulse/share/pulse/examples/dice/external/hacl/EverCrypt.Ed25519.fsti)
- [pulse/share/pulse/examples/dice/external/hacl/EverCrypt.HMAC.fsti](pulse/share/pulse/examples/dice/external/hacl/EverCrypt.HMAC.fsti)
- [pulse/share/pulse/examples/dice/external/hacl/EverCrypt.Hash.Incremental.fsti](pulse/share/pulse/examples/dice/external/hacl/EverCrypt.Hash.Incremental.fsti)
- [pulse/share/pulse/examples/dice/external/hacl/HACL.fst](pulse/share/pulse/examples/dice/external/hacl/HACL.fst)
- [pulse/share/pulse/examples/dice/external/hacl/HACL.fsti](pulse/share/pulse/examples/dice/external/hacl/HACL.fsti)
- [pulse/share/pulse/examples/dice/external/hacl/Spec.Hash.Definitions.fsti](pulse/share/pulse/examples/dice/external/hacl/Spec.Hash.Definitions.fsti)
- [pulse/src/checker/Pulse.Extract.CompilerLib.fsti](pulse/src/checker/Pulse.Extract.CompilerLib.fsti)
- [pulse/src/checker/Pulse.Extract.Main.fst](pulse/src/checker/Pulse.Extract.Main.fst)
- [pulse/src/checker/Pulse.Extract.Main.fsti](pulse/src/checker/Pulse.Extract.Main.fsti)
- [pulse/src/checker/Pulse.Main.fst](pulse/src/checker/Pulse.Main.fst)
- [pulse/src/checker/Pulse.RuntimeUtils.fsti](pulse/src/checker/Pulse.RuntimeUtils.fsti)
- [pulse/test/bug-reports/Bug431.fst](pulse/test/bug-reports/Bug431.fst)
- [pulse/test/bug-reports/Bug583b.fst](pulse/test/bug-reports/Bug583b.fst)
- [tests/custard/CExtern.fst](tests/custard/CExtern.fst)
- [tests/custard/CExtern_stubs.h](tests/custard/CExtern_stubs.h)
- [tests/error-messages/StringNormalization.fst](tests/error-messages/StringNormalization.fst)

</details>



## Introduction and Scope

This page covers the practical application of Pulse—F*'s concurrent separation logic DSL—through its tutorial repository, complex real-world case studies (including the DICE/DPE security architecture and CBOR serialisation/comparison library), parallel task models, and the extraction pipeline (`Pulse.Extract.Main`) that maps verified separation logic terms into executable OCaml and C code via KaRaMeL.

Sources: [`pulse/src/checker/Pulse.Extract.Main.fst:1-40`](), [`pulse/share/pulse/examples/dice/dpe/DPE.fst:1-50`]()

---

## 1. Pulse Tutorial and Basic Examples

The Pulse tutorial collection (`pulse/share/pulse/examples/by-example/`) exposes fundamental constructs of separation logic programming, ranging from standard imperative loops and array manipulations to higher-order functions and monotonic state protocols (`PulseTutorial.MonotonicRef.fst`, `PulseTutorial.Loops.fst`). 

Basic examples demonstrate how resource ownership is tracked using fractional permissions (`perm`), points-to predicates (`pts_to`), and framing. For instance, recursive structures like AVL trees (`Pulse.Lib.AVLTree.fst`) illustrate structural separation logic assertions where spatial ownership of pointer fields follows recursive tree topologies [element pointers defined in `pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fst:30-50`]().

```mermaid
graph TD
    A["TutorialSources"] --> B["PulseByExample.fst"]
    A --> C["PulseTutorial.Loops.fst"]
    A --> D["PulseTutorial.MonotonicRef.fst"]
    B --> E["BasicStatements"]
    C --> F["LoopInvariants"]
    D --> G["MonotonicProtocols"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language to Code Mapping for Pulse Tutorial Subsystems*

Sources: [`pulse/lib/pulse/lib/Pulse.Lib.AVLTree.fst:30-50`]()

---

## 2. DICE/DPE and CBOR Case Studies

Pulse handles large-scale systems software verification, exemplified by the DICE Protection Environment (DPE) implementation and CBOR data item manipulation framework [DPE engine interface in `pulse/share/pulse/examples/dice/dpe/DPE.fst:17-45`, CBOR parser in `pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.fst:17-30`]().

### DICE/DPE Implementation
The DPE codebase models session multiplexing, cryptographic identities, and state transitions over global mutex-protected state (`gvar_p`). State updates preserve trace invariants (`trace_preorder`, `trace_pcm`) via frame-preserving updates lifted over map PCMs [implemented in `pulse/share/pulse/examples/dice/dpe/DPE.fst:169-243`].

### CBOR Parsing and Lexicographic Comparison
`CBOR.Pulse` implements zero-copy parsing and comparison over byte arrays and raw data items. Functions such as `byte_array_compare` use separation logic assertions with loop invariants covering range slices and lexicographic byte order specifications [defined in `pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.fst:128-171`]:

```rust
fn byte_array_compare
  (sz: SZ.t)
  (a1: A.larray U8.t (SZ.v sz))
  (a2: A.larray U8.t (SZ.v sz))
  (#p1: perm)
  (#p2: perm)
  (#va1: Ghost.erased (Seq.seq U8.t))
  (#va2: Ghost.erased (Seq.seq U8.t))
requires
    (pts_to a1 #p1 va1 ** pts_to a2 #p2 va2)
returns res: I16.t
ensures
        pts_to a1 #p1 va1 ** pts_to a2 #p2 va2 **
        pure (I16.v res == Cbor.bytes_lex_compare va1 va2)
```

Sources: [`pulse/share/pulse/examples/dice/dpe/DPE.fst:169-243`](), [`pulse/share/pulse/examples/dice/cbor/CBOR.Pulse.fst:128-171`]()

---

## 3. Parallel Programming and Tasks

Pulse supports parallel concurrent programming using task pools (`Pulse.Lib.Task`), pledges (`Pulse.Lib.Pledge`), and trades (`Pulse.Lib.Trade`) [task definitions in `pulse/lib/pulse/lib/Pulse.Lib.Task.fst:39-115`, pledge semantics in `pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fst:27-68`]().

### Task Pools and Quicksort
Parallel sorting algorithms, such as `Quicksort.Task.fst`, leverage a `T.pool` to spawn sub-computations across worker threads. Tasks maintain thread-safety invariants using fractional pool ownership (`T.pool_alive`) and pledges (`pledge`) to guarantee postconditions upon task completion [quicksort task structure in `pulse/share/pulse/examples/Quicksort.Task.fst:27-47`]().

```mermaid
graph TD
    A["QuicksortMain"] -->|T.setup_pool| B["T.pool"]
    B -->|T.share_alive| C["Worker1"]
    B -->|T.share_alive| D["Worker2"]
    C --> E["t_quicksort_left"]
    D --> F["t_quicksort_right"]
    E --> G["PledgeResolution"]
    F --> G
    G --> H["T.await_pool"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Parallel Quicksort Task Delegation and Pledge Synchronization*

Sources: [`pulse/lib/pulse/lib/Pulse.Lib.Task.fst:39-115`](), [`pulse/share/pulse/examples/Quicksort.Task.fst:27-47`](), [`pulse/lib/pulse/lib/pledge/Pulse.Lib.Pledge.fst:27-68`]()

---

## 4. Extraction Path (`Pulse.Extract.Main`) to OCaml and C

Once a Pulse program is verified, it is translated into computational terms and extracted to target languages (OCaml or C via KaRaMeL). This is managed by `Pulse.Extract.Main` and triggered through `Pulse.Main` [extraction entry points in `pulse/src/checker/Pulse.Extract.Main.fst:17-40` and `pulse/src/checker/Pulse.Main.fst:134-148`]().

### Key Translation Steps
1. **Erasure Check**: Ghost computations and separation-logic proof directives (e.g., `STT_Ghost`) are identified and erased during extraction [implemented in `is_erasable` at `pulse/src/checker/Pulse.Extract.Main.fst:82-87`]().
2. **Term Simplification**: `simplify_st_term` strips out internal compiler binders, identity bindings (`let x = e in x`), and unnecessary monadic returns [defined in `pulse/src/checker/Pulse.Extract.Main.fst:160-211`]().
3. **Compiler Integration**: Extracted terms are packed into reflection blobs (`blob = "pulse", refl_e`) and attached to F* sigelts using custom attributes via `Pulse.Extract.CompilerLib` [handled in `check_fndefn` at `pulse/src/checker/Pulse.Main.fst:123-148`]().

Sources: [`pulse/src/checker/Pulse.Extract.Main.fst:17-211`](), [`pulse/src/checker/Pulse.Main.fst:123-148`](), [`pulse/src/checker/Pulse.Extract.CompilerLib.fsti:17-30`]()

---

# Page: Pulse Build, CI, and Test Suite

# Pulse Build, CI, and Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pulse/.devcontainer/devcontainer.json](pulse/.devcontainer/devcontainer.json)
- [pulse/.devcontainer/fromscratch/devcontainer.json](pulse/.devcontainer/fromscratch/devcontainer.json)
- [pulse/.devcontainer/fromscratch/minimal.Dockerfile](pulse/.devcontainer/fromscratch/minimal.Dockerfile)
- [pulse/.github/env.sh](pulse/.github/env.sh)
- [pulse/.github/setup-macos.sh](pulse/.github/setup-macos.sh)
- [pulse/.github/workflows/ci.yml](pulse/.github/workflows/ci.yml)
- [pulse/.github/workflows/devcontainer.yml](pulse/.github/workflows/devcontainer.yml)
- [pulse/.github/workflows/linux-build.yaml](pulse/.github/workflows/linux-build.yaml)
- [pulse/.github/workflows/macos-build.yml](pulse/.github/workflows/macos-build.yml)
- [pulse/.github/workflows/nightly.yml](pulse/.github/workflows/nightly.yml)
- [pulse/Makefile](pulse/Makefile)
- [pulse/lib/common/Pulse.fst.config.json](pulse/lib/common/Pulse.fst.config.json)
- [pulse/lib/core/Pulse.fst.config.json](pulse/lib/core/Pulse.fst.config.json)
- [pulse/lib/pulse/Pulse.fst.config.json](pulse/lib/pulse/Pulse.fst.config.json)
- [pulse/lib/pulse/lib/Makefile](pulse/lib/pulse/lib/Makefile)
- [pulse/mk/boot.mk](pulse/mk/boot.mk)
- [pulse/mk/checker.mk](pulse/mk/checker.mk)
- [pulse/mk/common.mk](pulse/mk/common.mk)
- [pulse/mk/fstar-tree.mk](pulse/mk/fstar-tree.mk)
- [pulse/mk/krmlheader](pulse/mk/krmlheader)
- [pulse/mk/lib-common.mk](pulse/mk/lib-common.mk)
- [pulse/mk/lib-core.mk](pulse/mk/lib-core.mk)
- [pulse/mk/lib-pulse.mk](pulse/mk/lib-pulse.mk)
- [pulse/mk/locate.mk](pulse/mk/locate.mk)
- [pulse/mk/test.mk](pulse/mk/test.mk)
- [pulse/share/pulse/Makefile](pulse/share/pulse/Makefile)
- [pulse/share/pulse/examples/CustomSyntax.fst](pulse/share/pulse/examples/CustomSyntax.fst)
- [pulse/share/pulse/examples/Example.ImplicitBinders.fst](pulse/share/pulse/examples/Example.ImplicitBinders.fst)
- [pulse/share/pulse/examples/Makefile](pulse/share/pulse/examples/Makefile)
- [pulse/share/pulse/examples/Pulse.fst.config.json](pulse/share/pulse/examples/Pulse.fst.config.json)
- [pulse/share/pulse/examples/c/PulsePointStruct.fst](pulse/share/pulse/examples/c/PulsePointStruct.fst)
- [pulse/share/pulse/examples/dice/Makefile](pulse/share/pulse/examples/dice/Makefile)
- [pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Const.fst](pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Const.fst)
- [pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Type.fsti](pulse/share/pulse/examples/dice/cbor/CBOR.Spec.Type.fsti)
- [pulse/share/pulse/examples/dice/cbor/Makefile](pulse/share/pulse/examples/dice/cbor/Makefile)
- [pulse/share/pulse/examples/parallel/ParallelFor.fst](pulse/share/pulse/examples/parallel/ParallelFor.fst)
- [pulse/share/pulse/examples/parallel/Promises.Examples3.fst](pulse/share/pulse/examples/parallel/Promises.Examples3.fst)
- [pulse/share/pulse/examples/parallel/TaskPool.Examples.fst](pulse/share/pulse/examples/parallel/TaskPool.Examples.fst)
- [pulse/src/checker/PulseChecker.fst.config.json](pulse/src/checker/PulseChecker.fst.config.json)
- [pulse/src/syntax_extension/PulseSyntaxExtension.fst.config.json](pulse/src/syntax_extension/PulseSyntaxExtension.fst.config.json)
- [pulse/test/Cfg.fst.config.json](pulse/test/Cfg.fst.config.json)
- [pulse/test/LoopInvariants.fst.output.expected](pulse/test/LoopInvariants.fst.output.expected)
- [pulse/test/Test.Basic2.fst](pulse/test/Test.Basic2.fst)
- [pulse/test/Test.Recursion.fst.output.expected](pulse/test/Test.Recursion.fst.output.expected)
- [pulse/test/bug-reports/Bug.DesugaringError.fst.output.expected](pulse/test/bug-reports/Bug.DesugaringError.fst.output.expected)
- [pulse/test/bug-reports/Bug.SpinLock.fst.output.expected](pulse/test/bug-reports/Bug.SpinLock.fst.output.expected)
- [pulse/test/bug-reports/Bug100.fst.output.expected](pulse/test/bug-reports/Bug100.fst.output.expected)
- [pulse/test/bug-reports/Bug111.fst.output.expected](pulse/test/bug-reports/Bug111.fst.output.expected)
- [pulse/test/bug-reports/Bug113.fst.output.expected](pulse/test/bug-reports/Bug113.fst.output.expected)
- [pulse/test/bug-reports/Bug169.fst](pulse/test/bug-reports/Bug169.fst)
- [pulse/test/bug-reports/Bug169.fst.output.expected](pulse/test/bug-reports/Bug169.fst.output.expected)
- [pulse/test/bug-reports/Bug174.fst.output.expected](pulse/test/bug-reports/Bug174.fst.output.expected)
- [pulse/test/bug-reports/Bug206.fst.output.expected](pulse/test/bug-reports/Bug206.fst.output.expected)
- [pulse/test/bug-reports/Bug266.fst.output.expected](pulse/test/bug-reports/Bug266.fst.output.expected)
- [pulse/test/bug-reports/Bug267.fst](pulse/test/bug-reports/Bug267.fst)
- [pulse/test/bug-reports/Bug267.fst.output.expected](pulse/test/bug-reports/Bug267.fst.output.expected)
- [pulse/test/bug-reports/Bug274.fst](pulse/test/bug-reports/Bug274.fst)
- [pulse/test/bug-reports/Bug274.fst.output.expected](pulse/test/bug-reports/Bug274.fst.output.expected)
- [pulse/test/bug-reports/Bug278.fst.output.expected](pulse/test/bug-reports/Bug278.fst.output.expected)
- [pulse/test/bug-reports/Bug29.fst.output.expected](pulse/test/bug-reports/Bug29.fst.output.expected)
- [pulse/test/bug-reports/Bug45.fst.output.expected](pulse/test/bug-reports/Bug45.fst.output.expected)
- [pulse/test/bug-reports/Bug59.fst.output.expected](pulse/test/bug-reports/Bug59.fst.output.expected)
- [pulse/test/bug-reports/Bug94.fst.output.expected](pulse/test/bug-reports/Bug94.fst.output.expected)
- [pulse/test/bug-reports/DependentTuples.fst](pulse/test/bug-reports/DependentTuples.fst)
- [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst](pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst)
- [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected](pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected)
- [pulse/test/bug-reports/IntroGhost.fst.output.expected](pulse/test/bug-reports/IntroGhost.fst.output.expected)
- [pulse/test/bug-reports/PartialApp.fst](pulse/test/bug-reports/PartialApp.fst)
- [pulse/test/bug-reports/PartialApp.fst.output.expected](pulse/test/bug-reports/PartialApp.fst.output.expected)
- [pulse/test/error_messages/OpenScopeError.fst.output.expected](pulse/test/error_messages/OpenScopeError.fst.output.expected)
- [pulse/test/nolib/AdmitDoesNotSimpl.fst.output.expected](pulse/test/nolib/AdmitDoesNotSimpl.fst.output.expected)
- [pulse/test/nolib/Cfg.fst.config.json](pulse/test/nolib/Cfg.fst.config.json)
- [pulse/test/nolib/MatchRange.fst](pulse/test/nolib/MatchRange.fst)
- [pulse/test/nolib/MatchRange.fst.output.expected](pulse/test/nolib/MatchRange.fst.output.expected)
- [pulse/test/nolib/RewriteNopWarning.fst](pulse/test/nolib/RewriteNopWarning.fst)
- [pulse/test/nolib/RewriteNopWarning.fst.output.expected](pulse/test/nolib/RewriteNopWarning.fst.output.expected)
- [pulse/test/nolib/Test.Matcher.fst](pulse/test/nolib/Test.Matcher.fst)
- [pulse/test/nolib/Test.Matcher.fst.output.expected](pulse/test/nolib/Test.Matcher.fst.output.expected)
- [pulse/test/nolib/Test.RewriteBy.fst.output.expected](pulse/test/nolib/Test.RewriteBy.fst.output.expected)

</details>



## Purpose and Scope
This page details the build system, configuration infrastructure, continuous integration (CI) pipelines, container definitions, and test harnesses for the Pulse concurrent separation logic DSL subtree (`pulse/`). It covers the organization of GNU Make rules in `pulse/Makefile` and `pulse/mk/test.mk`, the JSON-based compiler configurations (`fst.config.json`), GitHub Actions workflows, devcontainer setups, and the expected-output golden testing mechanism used to validate error reporting and code extraction.

---

## 1. Pulse Build System and Makefiles (`pulse/mk/`)

The Pulse build system is orchestrated through a hierarchy of GNU Makefiles rooted in `pulse/Makefile` [pulse/Makefile:1-122]() and helper rule templates located in `pulse/mk/`. The build process separates compiler subsystem verification, plugin extraction, plugin compilation via Dune, library verification (`lib-common`, `lib-core`, `lib-pulse`), and local installation into `out/`.

### Core Build Targets in `pulse/Makefile`
* `default` / `all`: Triggers `local-install` and `lib-core`, building the Pulse checker plugin, standard libraries, and checking core implementation files [pulse/Makefile:25-29]().
* `checker.verify`: Verifies the Pulse checker using the stage2 F* compiler (`FSTAR2_EXE`) [pulse/Makefile:36-37]().
* `plugin.extract`: Extracts the plugin syntax and checker implementation [pulse/Makefile:39-40]().
* `plugin.build`: Invokes Dune inside `build/ocaml` using `$(FSTAR_EXE) --ocamlenv` [pulse/Makefile:45-47]().
* `plugin`: Installs the compiled Dune artifact locally [pulse/Makefile:50-53]().
* `lib-pulse`: Depends on `plugin` and `lib-common`, checking Pulse library modules via `mk/lib-pulse.mk` [pulse/Makefile:62-63]().
* `local-install`: Populates `out/` with compiled F*, checked files (`.checked`), OCaml sources, and include directories [pulse/Makefile:65-95]().

### Test Harness (`pulse/mk/test.mk`)
Most examples and test directories include `$(PULSE_ROOT)/mk/test.mk` [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected](), [pulse/mk/test.mk:3](). The test harness manages:
* Dependency analysis using `F* --dep full` to output `.depend` files [pulse/mk/test.mk:83]()
* Module checking rules producing `$(CACHE_DIR)/%.fst.checked` and `$(CACHE_DIR)/%.fsti.checked` [pulse/mk/test.mk:100-108]()
* Error output capture (`$(OUTPUT_DIR)/%.output`) with `--ext pulse:admit_diag` [pulse/mk/test.mk:110-112]()
* Code extraction targeting OCaml, F#, and KaRaMeL (`.krml`) [pulse/mk/test.mk:118-128]()
* KaRaMeL C code generation (`.c`) from `.krml` files using `$(KRML_EXE)` [pulse/mk/test.mk:130-133]()
* Golden file differential testing (`$(OUTPUT_DIR)/%.diff`) comparing test outputs against `.expected` baseline files [pulse/mk/test.mk:145-148]()

```mermaid
graph TD
    RootMake["pulse/Makefile"] -->|checker.verify| CheckerMk["mk/checker.mk"]
    RootMake -->|plugin.extract| PluginMk["mk/plugin.mk"]
    RootMake -->|plugin.build| DuneBuild["dune build (build/ocaml)"]
    RootMake -->|lib-pulse| LibPulseMk["mk/lib-pulse.mk"]
    RootMake -->|local-install| Install["out/lib/pulse"]
    TestMake["pulse/mk/test.mk"] -->|FSTAR_EXE| FStarExec["fstar.exe"]
    TestMake -->|KRML_EXE| KrmlExec["krml"]
    TestMake -->|Diff| Golden["*.expected"]

    sub-CodeSpace [Code Entity Space]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class RootMake,CheckerMk,PluginMk,DuneBuild,LibPulseMk,TestMake,FStarExec,KrmlExec,Golden code;
```
*Sources: [pulse/Makefile:1-122](), [pulse/mk/test.mk:1-174]()*

---

## 2. Compiler and Workspace Configurations (`fst.config.json`)

Pulse relies on `fst.config.json` files to configure workspace settings, compiler paths, SMT parameters, and search paths for interactive mode and batch builds.

### Checker Configuration (`PulseChecker.fst.config.json`)
The checker configuration targets the stage2 compiler binary and passes strict SMT options to control Z3 behavior during separation logic verification.
* `fstar_exe`: Points to `../../../stage2/out/bin/fstar.exe` [pulse/src/checker/PulseChecker.fst.config.json:2]()
* `options`: Enables `--query_cache`, `--ext optimize_let_vc`, `--ext fly_deps`, `--z3version 5.3.0`, `--smtencoding.elim_box true`, and `--z3smtopt "(set-option :smt.arith.nl false)"` [pulse/src/checker/PulseChecker.fst.config.json:3-15]()
* `include_dirs`: Includes `../../lib/common` and `../../build/checker.checked` [pulse/src/checker/PulseChecker.fst.config.json:16-19]()

### Examples Configuration (`Pulse.fst.config.json`)
Example directories configure their local workspace relative to the repository root.
* `fstar_exe`: Relative path to `../../../../out/bin/fstar.exe` [pulse/share/pulse/examples/Pulse.fst.config.json:2]()
* `options`: Configures caching and warning suppressions (`--warn_error -249`) [pulse/share/pulse/examples/Pulse.fst.config.json:3-13]()
* `include_dirs`: Registers nested case studies including `by-example`, `parallel`, `c`, `dice`, `dice/cbor`, `dice/dpe`, and external dependencies [pulse/share/pulse/examples/Pulse.fst.config.json:14-28]()

```mermaid
graph TD
    ConfigChecker["PulseChecker.fst.config.json"] -->|fstar_exe| Stage2["stage2/out/bin/fstar.exe"]
    ConfigChecker -->|options| SMTParams["--z3version 5.3.0 / elim_box"]
    ConfigChecker -->|include_dirs| Checked["../../build/checker.checked"]

    ConfigEx["Pulse.fst.config.json"] -->|fstar_exe| OutBin["out/bin/fstar.exe"]
    ConfigEx -->|include_dirs| Dice["dice/cbor / dice/dpe"]

    sub-CodeSpace [Code Entity Space]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class ConfigChecker,Stage2,SMTParams,Checked,ConfigEx,OutBin,Dice code;
```
*Sources: [pulse/src/checker/PulseChecker.fst.config.json:1-20](), [pulse/share/pulse/examples/Pulse.fst.config.json:1-29]()*

---

## 3. CI Workflows and Development Containers

Pulse uses GitHub Actions and OCaml/Opam devcontainers to automate testing across Linux environments.

### GitHub Actions CI Workflow (`pulse/.github/workflows/ci.yml`)
The main CI pipeline executes on `ubuntu-latest` inside the container `mtzguido/dev-base:v2` [pulse/.github/workflows/ci.yml:15-17]().
* Sets up Opam environment via `mtzguido/set-opam-env@master` and installs `domainslib` [pulse/.github/workflows/ci.yml:23-26]()
* Checks out `FStarLang/FStar` (`master`) and caches/builds the F* compiler (`make -C FStar ADMIT=1`) [pulse/.github/workflows/ci.yml:28-53]()
* Exports `FSTAR_EXE=$(pwd)/FStar/bin/fstar.exe` [pulse/.github/workflows/ci.yml:54]()
* Checks out `FStarLang/karamel` at a pinned commit (`d6607b99477640cb1e5d423d5cbe709d76da61f7`), builds KaRaMeL, and exports `KRML_EXE` [pulse/.github/workflows/ci.yml:56-83]()
* Checks out the `pulse` repository and executes `make -C pulse ci -skj$(nproc)` [pulse/.github/workflows/ci.yml:84-90]()
* Reports build status to Zulip via `zulip/github-actions-zulip/send-message@v1` [pulse/.github/workflows/ci.yml:102-113]()

### Devcontainer and Docker Setup (`minimal.Dockerfile`)
The development container (`.devcontainer/fromscratch/minimal.Dockerfile`) provisions a reproducible build environment:
* Installs system dependencies including `opam`, `python3`, `libgmp-dev`, `pkg-config`, and `rustup` [pulse/.devcontainer/fromscratch/minimal.Dockerfile:7-25]()
* Initializes OCaml 5.3.0 and installs OCaml package dependencies (`batteries`, `zarith`, `dune`, `menhir`, `ppxlib`, `domainslib`, etc.) [pulse/.devcontainer/fromscratch/minimal.Dockerfile:46-50]()
* Clones and builds F*, exporting `FSTAR_EXE` [pulse/.devcontainer/fromscratch/minimal.Dockerfile:52-59]()
* Downloads Z3 using `.scripts/get_fstar_z3.sh` [pulse/.devcontainer/fromscratch/minimal.Dockerfile:61-62]()
* Clones and builds KaRaMeL, exporting `KRML_EXE` [pulse/.devcontainer/fromscratch/minimal.Dockerfile:64-75]()

```mermaid
graph TD
    Docker["minimal.Dockerfile"] -->|OpamInit| OCamlEnv["OCaml 5.3.0 & Opam Packages"]
    Docker -->|CloneFStar| FStarBuild["FStar/bin/fstar.exe"]
    Docker -->|GetZ3| Z3Bin["Z3 Solver Binary"]
    Docker -->|CloneKaramel| KaramelBuild["karamel/out/bin/krml"]
    
    CI["ci.yml"] -->|Container| DevBase["mtzguido/dev-base:v2"]
    CI -->|CacheRestore| FStarBuild
    CI -->|CacheRestore| KaramelBuild
    CI -->|Exec| PulseCI["make -C pulse ci"]

    sub-CodeSpace [Code Entity Space]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Docker,OCamlEnv,FStarBuild,Z3Bin,KaramelBuild,CI,DevBase,PulseCI code;
```
*Sources: [pulse/.github/workflows/ci.yml:1-113](), [pulse/.devcontainer/fromscratch/minimal.Dockerfile:1-84]()*

---

## 4. Test Suite Harness and Expected Output Verification

Pulse test suites (located in `pulse/test/` and example subdirectories) validate both successful proof derivations and expected diagnostic messages via `.output.expected` golden files [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected]().

### Golden Output Mechanics
When a test file `Test.fst` is executed, the test harness produces `_output/Test.output` using `--ext pulse:admit_diag` and `--print_expected_failures` [pulse/mk/test.mk:110-112](). The `.diff` rule compares this against `Test.fst.output.expected` [pulse/mk/test.mk:145-148]().

### Representative Golden Outputs
1. **Erased Variables and Pure Equalities (`ExistsErasedAndPureEqualities.fst.output.expected`)**:
   Captures checker diagnostic info when admitting continuations involving erased integer parameters and squash equality constraints:
   ```text
   * Info at ExistsErasedAndPureEqualities.fst(57,4-57,11):
     - Admitting continuation.
     - Current context:
         some_pred x v
     - In typing environment:
         __#495 : squash (_v_5 == v)
         _v_5#494 : erased int
   ```
   [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected:1-11]()

2. **SMT Prover Failures (`Bug266.fst.output.expected`)**:
   Captures expected proof failures when the SMT solver fails to prove pure contradictions (`Prims.l_False`):
   ```text
   * Info at Bug266.fst(10,2-10,14):
     - Expected failure:
     - Failed to prove pure property: ‘l_False’
     - Assertion failed
     - The SMT solver could not prove the query.
   ```
   [pulse/test/bug-reports/Bug266.fst.output.expected:1-8]()

3. **Namespace Resolution Errors (`OpenScopeError.fst.output.expected`)**:
   Validates error messaging when an unknown module namespace is opened, printing the complete list of valid built-in and Pulse library namespaces:
   ```text
   Could not resolve namespace NonExistent.Module
    valid namespaces are ["fstar", "pulse", "pulse.lib.core", ...]
   * Info at OpenScopeError.fst(11,2-11,25):
     - Expected failure:
     - Failed to open namespace NonExistent.Module; You may need to bind this namespace outside Pulse...
   ```
   [pulse/test/error_messages/OpenScopeError.fst.output.expected:1-6]()

```mermaid
graph TD
    TestFile["Test.fst"] -->|FSTAR_EXE| Output["_output/Test.output"]
    Expected["Test.fst.output.expected"] -->|diff -u| DiffRule["_output/Test.diff"]
    Output -->|diff -u| DiffRule
    DiffRule -->|Success| Accept["Pass Test"]

    sub-CodeSpace [Code Entity Space]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class TestFile,Output,Expected,DiffRule,Accept code;
```
*Sources: [pulse/test/bug-reports/ExistsErasedAndPureEqualities.fst.output.expected:1-18](), [pulse/test/bug-reports/Bug266.fst.output.expected:1-23](), [pulse/test/error_messages/OpenScopeError.fst.output.expected:1-6](), [pulse/mk/test.mk:110-148]()*

---

# Page: Code Generation and Extraction

# Code Generation and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ref/cherry.md](doc/ref/cherry.md)
- [doc/ref/custard.md](doc/ref/custard.md)
- [pulse/test/Null.c.expected](pulse/test/Null.c.expected)
- [pulse/test/bug-reports/ExtractPulseFnIface.c.expected](pulse/test/bug-reports/ExtractPulseFnIface.c.expected)
- [pulse/test/bug-reports/ExtractPulseFnIface.fst](pulse/test/bug-reports/ExtractPulseFnIface.fst)
- [pulse/test/bug-reports/ExtractPulseFnIface.fsti](pulse/test/bug-reports/ExtractPulseFnIface.fsti)
- [src/custard/FStarC.Custard.Builtins.fst](src/custard/FStarC.Custard.Builtins.fst)
- [src/custard/FStarC.Custard.Cherry.fst](src/custard/FStarC.Custard.Cherry.fst)
- [src/custard/FStarC.Custard.Driver.fst](src/custard/FStarC.Custard.Driver.fst)
- [src/custard/FStarC.Custard.Extract.fst](src/custard/FStarC.Custard.Extract.fst)
- [src/custard/FStarC.Custard.KrmlAst.fst](src/custard/FStarC.Custard.KrmlAst.fst)
- [src/custard/FStarC.Custard.KrmlJson.fst](src/custard/FStarC.Custard.KrmlJson.fst)
- [src/custard/FStarC.Custard.KrmlJson.fsti](src/custard/FStarC.Custard.KrmlJson.fsti)
- [src/custard/FStarC.Custard.Mono.fst](src/custard/FStarC.Custard.Mono.fst)
- [src/custard/FStarC.Custard.Mono.fsti](src/custard/FStarC.Custard.Mono.fsti)
- [src/custard/FStarC.Custard.PrintC.fst](src/custard/FStarC.Custard.PrintC.fst)
- [src/custard/FStarC.Custard.PrintKrml.fst](src/custard/FStarC.Custard.PrintKrml.fst)
- [src/custard/FStarC.Custard.PrintOCaml.fst](src/custard/FStarC.Custard.PrintOCaml.fst)
- [src/custard/FStarC.Custard.Simplify.fst](src/custard/FStarC.Custard.Simplify.fst)
- [src/custard/FStarC.Custard.Syntax.fst](src/custard/FStarC.Custard.Syntax.fst)
- [src/custard/FStarC.Custard.Syntax.fsti](src/custard/FStarC.Custard.Syntax.fsti)
- [tests/custard/CherryEdge.fst](tests/custard/CherryEdge.fst)
- [tests/custard/CherryGuards.fst](tests/custard/CherryGuards.fst)
- [tests/custard/CherryInt.fst](tests/custard/CherryInt.fst)
- [tests/custard/CherryString.fst](tests/custard/CherryString.fst)
- [tests/custard/Makefile](tests/custard/Makefile)
- [tests/custard/pulse/ArrInit.fst](tests/custard/pulse/ArrInit.fst)
- [tests/custard/pulse/Makefile](tests/custard/pulse/Makefile)
- [tests/extraction/backends/FINDINGS.md](tests/extraction/backends/FINDINGS.md)
- [tests/extraction/backends/Makefile](tests/extraction/backends/Makefile)
- [tests/extraction/backends/README.md](tests/extraction/backends/README.md)
- [ulib/c/cherry.c](ulib/c/cherry.c)
- [ulib/c/cherry.h](ulib/c/cherry.h)

</details>



## Purpose and Scope

This page provides a high-level overview of F*'s code generation and extraction architecture, centered around **Custard**, a whole-program, demand-driven, monomorphizing extraction pipeline (`src/custard/`) [doc/ref/custard.md:1-48](). Custard bridges verified F* and Pulse code to executable targets including OCaml, F#, Karamel JSON for Low*, and direct C11.

Custard replaces legacy ML extraction [doc/ref/custard.md:6-14]() to support type-class monomorphization, aggressive representation optimization (such as zero-cost newtypes and erased proof fields), and demand-driven compilation starting from entrypoint symbols [doc/ref/custard.md:15-33]().

The extraction subsystem is divided into three main architectural pillars covered by dedicated child pages:
- [Custard Extraction Pipeline](#7.1) — Demand-driven whole-program extraction, Custard IR (`src/custard/FStarC.Custard.Syntax.fsti`), worklists, monomorphization keys (`src/custard/FStarC.Custard.Extract.fst`), ANF simplification (`src/custard/FStarC.Custard.Simplify.fst`), and layout analysis.
- [Cherry Runtime and Direct-to-C Backend](#7.2) — Borrow/ownership inference, reference counting (`doc/ref/cherry.md`), the `ulib/c/cherry.h` runtime, and direct C11 code generation (`src/custard/FStarC.Custard.PrintC.fst`).
- [OCaml, F#, and KaRaMeL Backends](#7.3) — OCaml/F# output printers, runtime shims (`ulib/ml`), Karamel AST emission (`src/custard/FStarC.Custard.PrintKrml.fst`), and backend comparison tests (`tests/custard/Makefile`).

---

## Big Picture: The Custard Extraction Architecture

The following diagram illustrates how F* checked files flow through the Custard pipeline, bridging high-level compiler concepts to specific codebase modules and entrypoints.

### Diagram: Custard Pipeline and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace["Natural Language & Driver Space"]"
        CLI["CLI Entrypoint<br/>--codegen X"]
        Worklist["Demand-Driven Worklist"]
    end

    subgraph "CodeEntitySpace["Code Entity Space (src/custard/)"]"
        Loader["Checked-File Loader<br/>FStarC.Custard.Loader"]
        Extract["Monomorphization Loop<br/>FStarC.Custard.Extract.fst"]
        IR["Custard IR Syntax<br/>FStarC.Custard.Syntax.fsti"]
        Simplify["ANF & Simplification<br/>FStarC.Custard.Simplify.fst"]
        Cherry["Cherry RC Analysis<br/>FStarC.Custard.Cherry.fst"]
    end

    subgraph "TargetBackends["Target Backend Modules"]"
        PrintC["Direct-to-C Backend<br/>FStarC.Custard.PrintC.fst"]
        PrintKrml["KaRaMeL AST Emission<br/>FStarC.Custard.PrintKrml.fst"]
        PrintML["OCaml / F# Printers<br/>FStarC.Custard.PrintOCaml.fst"]
    end

    CLI --> Loader
    Loader --> Extract
    Extract --> IR
    IR --> Simplify
    Simplify --> Cherry
    Cherry --> PrintC
    Simplify --> PrintKrml
    Simplify --> PrintML
```

**Sources**: `doc/ref/custard.md:82-110]`, `src/custard/FStarC.Custard.Extract.fst:1-152]`, `src/custard/FStarC.Custard.Syntax.fsti:1-38]`, `src/custard/FStarC.Custard.Cherry.fst:1-40]()`.

---

## 7.1. Custard Extraction Pipeline

Custard is structured as a demand-driven worklist algorithm operating over an explicit table of type-specialized declarations rather than traversing entire modules [doc/ref/custard.md:82-126](). By starting from target entrypoints, it avoids compiling unreachable or unextractable code. The pipeline normalizes terms using specialized reduction steps (`key_norm_steps` vs `subst_norm_steps` in `src/custard/FStarC.Custard.Extract.fst:92-148]`), performs monomorphization, classification of effects (`src/custard/FStarC.Custard.Effects`), and transforms the IR into A-normal form (ANF) via `FStarC.Custard.Simplify.anf_expr` [src/custard/FStarC.Custard.Simplify.fst:86-90]().

For detailed information on driver entrypoints, worklist maintenance, specialization keys, and layout analysis, see [Custard Extraction Pipeline](#7.1).

**Sources**: `doc/ref/custard.md:1-142]`, `src/custard/FStarC.Custard.Extract.fst:70-152]`, `src/custard/FStarC.Custard.Simplify.fst:36-110]()`.

---

## 7.2. Cherry Runtime and Direct-to-C Backend

Cherry extends Custard to support reference-counted, memory-managed types for extracting high-performance standalone C code [doc/ref/cherry.md:1-15](). It implements borrow and ownership inference over call graph strongly connected components, eliminating atomic reference count updates on fast paths for single-threaded objects [doc/ref/cherry.md:16-60](). The direct-to-C backend (`src/custard/FStarC.Custard.PrintC.fst`) translates simplified Custard IR into self-contained C11 code linked against the `ulib/c/cherry.h` and `ulib/c/cherry.c` runtime.

For details on borrow inference, reference counting states, runtime headers, and foreign bindings, see [Cherry Runtime and Direct-to-C Backend](#7.2).

**Sources**: `doc/ref/cherry.md:1-61]`, `src/custard/FStarC.Custard.PrintC.fst:1-40]`, `src/custard/FStarC.Custard.Cherry.fst:1-45]`, `ulib/c/cherry.h`().

---

## 7.3. OCaml, F#, and KaRaMeL Backends

Custard targets ML-family languages and Low* ecosystems through dedicated output modules. The OCaml and F# backends format Custard IR using ML runtime shims located in `ulib/ml`. For low-level and systems code, Custard emits Karamel ASTs (`FStarC.Custard.KrmlAst`) or JSON (`FStarC.Custard.KrmlJson`) via `FStarC.Custard.PrintKrml.fst`, enabling integration with KaRaMeL for C and Rust code generation [tests/custard/pulse/Makefile:1-116](). Target selection is configured via `--codegen` CLI options [doc/ref/custard.md:6-14]().

For details on ML code generation, runtime shims, Karamel AST emission, and backend test suites, see [OCaml, F#, and KaRaMeL Backends](#7.3).

**Sources**: `src/custard/FStarC.Custard.PrintKrml.fst:1-55]`, `tests/custard/Makefile:1-35]`, `tests/custard/pulse/Makefile:65-116]()`.

---

# Page: Custard Extraction Pipeline

# Custard Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ref/cherry.md](doc/ref/cherry.md)
- [doc/ref/custard.md](doc/ref/custard.md)
- [src/custard/FStarC.Custard.Builtins.fst](src/custard/FStarC.Custard.Builtins.fst)
- [src/custard/FStarC.Custard.Cherry.fst](src/custard/FStarC.Custard.Cherry.fst)
- [src/custard/FStarC.Custard.Driver.fst](src/custard/FStarC.Custard.Driver.fst)
- [src/custard/FStarC.Custard.Extract.fst](src/custard/FStarC.Custard.Extract.fst)
- [src/custard/FStarC.Custard.Extract.fsti](src/custard/FStarC.Custard.Extract.fsti)
- [src/custard/FStarC.Custard.Layout.fst](src/custard/FStarC.Custard.Layout.fst)
- [src/custard/FStarC.Custard.Mono.fst](src/custard/FStarC.Custard.Mono.fst)
- [src/custard/FStarC.Custard.Mono.fsti](src/custard/FStarC.Custard.Mono.fsti)
- [src/custard/FStarC.Custard.PrintC.fst](src/custard/FStarC.Custard.PrintC.fst)
- [src/custard/FStarC.Custard.PrintC.fsti](src/custard/FStarC.Custard.PrintC.fsti)
- [src/custard/FStarC.Custard.PrintKrml.fst](src/custard/FStarC.Custard.PrintKrml.fst)
- [src/custard/FStarC.Custard.PrintOCaml.fst](src/custard/FStarC.Custard.PrintOCaml.fst)
- [src/custard/FStarC.Custard.RegEmb.fsti](src/custard/FStarC.Custard.RegEmb.fsti)
- [src/custard/FStarC.Custard.Simplify.fst](src/custard/FStarC.Custard.Simplify.fst)
- [src/custard/FStarC.Custard.Syntax.fst](src/custard/FStarC.Custard.Syntax.fst)
- [src/custard/FStarC.Custard.Syntax.fsti](src/custard/FStarC.Custard.Syntax.fsti)
- [src/custard/FStarC.Custard.Unit.fst](src/custard/FStarC.Custard.Unit.fst)
- [src/custard/FStarC.Custard.Unit.fsti](src/custard/FStarC.Custard.Unit.fsti)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fst](src/syntax/FStarC.Syntax.Embeddings.Base.fst)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fsti](src/syntax/FStarC.Syntax.Embeddings.Base.fsti)
- [tests/custard/CherryEdge.fst](tests/custard/CherryEdge.fst)
- [tests/custard/CherryGuards.fst](tests/custard/CherryGuards.fst)
- [tests/custard/CherryInt.fst](tests/custard/CherryInt.fst)
- [tests/custard/CherryString.fst](tests/custard/CherryString.fst)
- [tests/custard/Makefile](tests/custard/Makefile)
- [tests/custard/StaticHeader.fst](tests/custard/StaticHeader.fst)
- [tests/custard/StaticHeaderApp.fst](tests/custard/StaticHeaderApp.fst)
- [tests/custard/StaticHeaderReuse.fst](tests/custard/StaticHeaderReuse.fst)
- [tests/custard/plugin/CustardEmbA.fst](tests/custard/plugin/CustardEmbA.fst)
- [tests/custard/plugin/CustardEmbB.fst](tests/custard/plugin/CustardEmbB.fst)
- [tests/custard/plugin/CustardEmbTest.fst](tests/custard/plugin/CustardEmbTest.fst)
- [tests/custard/pulse/ArrInit.fst](tests/custard/pulse/ArrInit.fst)
- [tests/custard/pulse/Makefile](tests/custard/pulse/Makefile)
- [tests/custard/staticheader.py](tests/custard/staticheader.py)
- [ulib/c/cherry.c](ulib/c/cherry.c)
- [ulib/c/cherry.h](ulib/c/cherry.h)

</details>



## Purpose and Scope

Custard is F*'s demand-driven, whole-program extraction pipeline, designed to support type-class monomorphization, higher-order combinators, and optimized code generation for targets including OCaml, F#, KaRaMeL (`.krml`), and direct-to-C (`PrintC`) [doc/ref/custard.md:1-48](). Unlike legacy module-driven ML extraction, Custard begins from entrypoint identifiers (`lids`), loading checked files on demand (`FStarC.Custard.Loader`) and extracting only reachable specializations [doc/ref/custard.md:82-118]().

Sources: [doc/ref/custard.md:1-48](), [doc/ref/custard.md:82-118]()

---

## Overall Architecture and Pipeline Phases

Custard operates as a fixpoint loop over a specialization table, resolving type dependencies and generating specialized intermediate representation (IR) declarations [doc/ref/custard.md:82-142]().

```mermaid
graph TB
    Entry["Driver Entrypoints<br/>(FStarC.Custard.Driver)"]
    Loader["Checked File Loader<br/>(FStarC.Custard.Loader)"]
    ExtractLoop["Extraction & Monomorphization Loop<br/>(FStarC.Custard.Extract)"]
    SpecTable["Specialization Table<br/>(lid, mono-args) |-> fresh name + IR"]
    ReprAnalysis["Representation Analysis<br/>(FStarC.Custard.Repr)"]
    Simplify["Simplification & ANF<br/>(FStarC.Custard.Simplify)"]
    Backends["Backend Emission<br/>(ToKrml, ToML, PrintC)"]

    Entry --> Loader
    Loader --> ExtractLoop
    ExtractLoop <--> SpecTable
    ExtractLoop --> ReprAnalysis
    ReprAnalysis --> Simplify
    Simplify --> Backends

    style Entry fill:#f9f9f9
    style ExtractLoop fill:#f9f9f9
    style SpecTable fill:#f9f9f9
    style Simplify fill:#f9f9f9
```

**Diagram: Custard Architecture and Pipeline Data Flow**

| Phase | Module | Input → Output | Description |
| --- | --- | --- | --- |
| 0 | `FStarC.Custard.Driver` | CLI Options → Lids | Parses CLI options and resolves entrypoint long identifiers (`lids`) [doc/ref/custard.md:129-131]() |
| 1 | `FStarC.Custard.Loader` | Lids → `TcEnv.env` | Populates typechecker environments on demand from checked files [doc/ref/custard.md:132-132]() |
| 2 | `FStarC.Custard.Extract` | Env + Worklist → IR Program | Performs monomorphization and term extraction [doc/ref/custard.md:133-133]() |
| 3 | `FStarC.Custard.Repr` | IR Types → Layout Table | Computes layouts (erased, newtype, struct field maps) [doc/ref/custard.md:134-134]() |
| 4 | `FStarC.Custard.Simplify` | IR → IR | Performs coercion cancellation, dead code elimination, and ANF [doc/ref/custard.md:136-136]() |
| 5 | `FStarC.Custard.PrintC` / `PrintKrml` / `PrintOCaml` | IR → Target Code | Emits C11, KaRaMeL AST, or OCaml/F# source files [doc/ref/custard.md:137-137]() |

Sources: [doc/ref/custard.md:82-142]()

---

## Custard IR (Syntax)

The Custard intermediate representation (`FStarC.Custard.Syntax`) is a type-polymorphic typed lambda calculus structured to prevent cycles between declarations and term types by lifting function-local recursive let-bindings to top-level declarations [doc/ref/custard.md:146-154](), [src/custard/FStarC.Custard.Syntax.fsti:17-38]().

```mermaid
graph TB
    subgraph "FStarC.Custard.Syntax"
        Name["name<br/>{ns, id, spec}"]
        Expr["expr<br/>{e, ty, eff}"]
        Decl["decl<br/>DLet, DType, DExtern"]
        Cty["cty (IR Types)<br/>TApp, TRecord, TVariant, TArrow, TRef"]
    end

    Decl -->|contains| Expr
    Decl -->|contains| Cty
    Expr -->|has| Cty

    style Name fill:#f9f9f9
    style Expr fill:#f9f9f9
    style Decl fill:#f9f9f9
    style Cty fill:#f9f9f9
```

**Diagram: Custard IR Entities in Code Space**

### Core Types and Constructors

- `name`: Represents a specialization of a source definition, combining namespace (`ns`), identifier (`id`), and an optional specialization suffix (`spec`) [src/custard/FStarC.Custard.Syntax.fsti:61-65]().
- `eff`: The effect lattice (`E_Ghost`, `E_Pure`, `E_Impure`) ordered by `eff_rank` and joined via `join_eff` [src/custard/FStarC.Custard.Syntax.fsti:89-96](), [src/custard/FStarC.Custard.Syntax.fst:64-72]().
- `cty`: IR type representations including machine integer widths (`iwidth`), floating-point widths (`fwidth`), tuples, arrows, datatypes, and references (`TRef`) [src/custard/FStarC.Custard.Syntax.fsti:112-155]().

Sources: [src/custard/FStarC.Custard.Syntax.fsti:17-155](), [src/custard/FStarC.Custard.Syntax.fst:33-77]()

---

## Demand-Driven Extraction Worklist and Driver

Custard avoids traversing entire modules. Instead, the driver in `FStarC.Custard.Driver` takes explicit entrypoint lids, pulling definitions and their dependencies into a worklist managed by `FStarC.Custard.Extract` [doc/ref/custard.md:82-118]().

```mermaid
graph LR
    Entry[CLI Entrypoint Lids] --> Driver[FStarC.Custard.Driver]
    Driver --> Worklist[Extraction Worklist]
    Worklist --> Loader[FStarC.Custard.Loader]
    Loader --> TcEnv[TcEnv.env]
    TcEnv --> ExtLoop[FStarC.Custard.Extract]
    ExtLoop --> SpecTable[Specialization Table]

    style Driver fill:#f9f9f9
    style ExtLoop fill:#f9f9f9
    style SpecTable fill:#f9f9f9
```

**Diagram: Demand-Driven Extraction Worklist Flow**

When an expression requires a specialized function or type instance, Custard checks the specialization table (`(lid, mono-args) |-> fresh name + IR decl`). If absent, a fresh specialization is allocated, named via `mangled_name` [src/custard/FStarC.Custard.Syntax.fsti:67](), [src/custard/FStarC.Custard.Syntax.fst:39-44](), and pushed to the worklist.

Sources: [doc/ref/custard.md:82-118](), [src/custard/FStarC.Custard.Syntax.fst:39-44]()

---

## Monomorphization and Specialization Keys

Type-class monomorphization relies on canonical specialization keys computed via `key_norm_steps` in `FStarC.Custard.Extract` [src/custard/FStarC.Custard.Extract.fst:73-105]().

```mermaid
graph TB
    CallSite["Call Site with Mono Arguments"] --> KeyNorm["key_norm_steps<br/>(Primops, Weak, Beta, Iota, Delta)"]
    KeyNorm --> CanonicalKey["Canonical Specialization Key"]
    CanonicalKey --> SpecTableLookup{Present in Table?}
    SpecTableLookup -->|Yes| Reuse["Reuse Existing Specialization"]
    SpecTableLookup -->|No| Allocate["Allocate Fresh Specialization & IR"]

    style CallSite fill:#f9f9f9
    style KeyNorm fill:#f9f9f9
    style CanonicalKey fill:#f9f9f9
```

**Diagram: Specialization Key Normalization and Table Lookup**

### Normalization Configurations

- `key_norm_steps`: Includes `TcEnv.Primops`, `TcEnv.Weak`, `TcEnv.Beta`, `TcEnv.Iota`, and `TcEnv.UnfoldUntil delta_constant`. `Weak` prevents non-terminating strong normalization under recursive lambdas [src/custard/FStarC.Custard.Extract.fst:92-125]().
- `subst_norm_steps`: Uses `TcEnv.SafePrimops` and `TcEnv.HNF` to substitute reducts into bodies without over-evaluating sub-combinators [src/custard/FStarC.Custard.Extract.fst:146-148]().
- `no_specialize_lid`: Binds `FStar.Custard.no_specialize` to opt out of specialization for marked arguments [src/custard/FStarC.Custard.Extract.fst:90-90]().

Sources: [src/custard/FStarC.Custard.Extract.fst:73-148]()

---

## ANF and Simplification Pipeline

The simplification module `FStarC.Custard.Simplify` transforms extracted IR into A-normal form (ANF) via `anf_expr`, guaranteeing that every operand is pure and impure computations appear exclusively in binding rhs, sequence left positions, or tail positions [src/custard/FStarC.Custard.Simplify.fst:39-86]().

```mermaid
graph TB
    RawExpr["Raw IR Expression"] --> AnfPass["FStarC.Custard.Simplify.anf_expr"]
    AnfPass --> CheckAtomic{Is Pure or Atomic?}
    CheckAtomic -->|Yes| KeepExpr["Retain Expression Directly"]
    CheckAtomic -->|No| HoistVar["Generate fresh 'uu__tmp#id'<br/>and prepend ELet binding"]

    style RawExpr fill:#f9f9f9
    style AnfPass fill:#f9f9f9
    style HoistVar fill:#f9f9f9
```

**Diagram: ANF Hoisting and Operand Purity Enforcement**

- `delayed_operands`: Identifies operators such as short-circuiting `And` and `Or` where strict evaluation rules must be preserved [src/custard/FStarC.Custard.Simplify.fst:80-84]().
- `anf_expr`: Allocates fresh temporary names using `uniq` and `GenSym.next_id ()` when encountering impure subexpressions in operand positions [src/custard/FStarC.Custard.Simplify.fst:86-130]().

Sources: [src/custard/FStarC.Custard.Simplify.fst:39-158]()

---

## Layout and Unit Analysis / Cherry Integration

Custard integrates with Cherry (`FStarC.Custard.Cherry` and `ulib/c/cherry.c`) to perform reference-count management, borrow inference, and layout analysis for C and multi-threaded runtimes [doc/ref/cherry.md:1-61](), [src/custard/FStarC.Custard.Cherry.fst:32-159]().

```mermaid
graph TB
    Program["Custard Program IR"] --> TypeTbl["FStarC.Custard.Cherry.type_table"]
    TypeTbl --> NonPlain["FStarC.Custard.Cherry.nonplain_types<br/>(boxed records, variants, strings, refs)"]
    NonPlain --> CherryRuntime["Runtime RC & Borrow Operations<br/>(ulib/c/cherry.c)"]
    CherryRuntime --> CBackend["FStarC.Custard.PrintC"]

    style Program fill:#f9f9f9
    style NonPlain fill:#f9f9f9
    style CherryRuntime fill:#f9f9f9
```

**Diagram: Cherry Reference Counting and Non-Plain Type Analysis**

- `nonplain_types`: Computes the set of types requiring reference counting, including heap references (`ref_key`), closures (`arrow_key`), exceptions (`exn_key`), strings, and user-defined boxed datatypes [src/custard/FStarC.Custard.Cherry.fst:135-159]().
- `by_value` and `reaches`: Inspect type definitions to determine whether values contain heap-allocated or reference-counted subcomponents [src/custard/FStarC.Custard.Cherry.fst:67-93]().
- Backend Integration: `PrintC` and `PrintKrml` use layout and effect classifications to emit efficient code without krmllib headers or garbage collection [src/custard/FStarC.Custard.PrintC.fst:17-40](), [src/custard/FStarC.Custard.PrintKrml.fst:98-137]().

Sources: [doc/ref/cherry.md:1-61](), [src/custard/FStarC.Custard.Cherry.fst:32-159](), [src/custard/FStarC.Custard.PrintC.fst:17-40]()

---

# Page: Cherry Runtime and Direct-to-C Backend

# Cherry Runtime and Direct-to-C Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ref/cherry.md](doc/ref/cherry.md)
- [doc/ref/custard.md](doc/ref/custard.md)
- [src/custard/FStarC.Custard.Builtins.fst](src/custard/FStarC.Custard.Builtins.fst)
- [src/custard/FStarC.Custard.Cherry.fst](src/custard/FStarC.Custard.Cherry.fst)
- [src/custard/FStarC.Custard.Driver.fst](src/custard/FStarC.Custard.Driver.fst)
- [src/custard/FStarC.Custard.Extract.fst](src/custard/FStarC.Custard.Extract.fst)
- [src/custard/FStarC.Custard.Extract.fsti](src/custard/FStarC.Custard.Extract.fsti)
- [src/custard/FStarC.Custard.Mono.fst](src/custard/FStarC.Custard.Mono.fst)
- [src/custard/FStarC.Custard.Mono.fsti](src/custard/FStarC.Custard.Mono.fsti)
- [src/custard/FStarC.Custard.PrintC.fst](src/custard/FStarC.Custard.PrintC.fst)
- [src/custard/FStarC.Custard.PrintC.fsti](src/custard/FStarC.Custard.PrintC.fsti)
- [src/custard/FStarC.Custard.PrintKrml.fst](src/custard/FStarC.Custard.PrintKrml.fst)
- [src/custard/FStarC.Custard.PrintOCaml.fst](src/custard/FStarC.Custard.PrintOCaml.fst)
- [src/custard/FStarC.Custard.RegEmb.fsti](src/custard/FStarC.Custard.RegEmb.fsti)
- [src/custard/FStarC.Custard.Simplify.fst](src/custard/FStarC.Custard.Simplify.fst)
- [src/custard/FStarC.Custard.Syntax.fst](src/custard/FStarC.Custard.Syntax.fst)
- [src/custard/FStarC.Custard.Syntax.fsti](src/custard/FStarC.Custard.Syntax.fsti)
- [src/custard/FStarC.Custard.Unit.fst](src/custard/FStarC.Custard.Unit.fst)
- [src/custard/FStarC.Custard.Unit.fsti](src/custard/FStarC.Custard.Unit.fsti)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fst](src/syntax/FStarC.Syntax.Embeddings.Base.fst)
- [src/syntax/FStarC.Syntax.Embeddings.Base.fsti](src/syntax/FStarC.Syntax.Embeddings.Base.fsti)
- [tests/custard/CherryEdge.fst](tests/custard/CherryEdge.fst)
- [tests/custard/CherryGuards.fst](tests/custard/CherryGuards.fst)
- [tests/custard/CherryInt.fst](tests/custard/CherryInt.fst)
- [tests/custard/CherryString.fst](tests/custard/CherryString.fst)
- [tests/custard/Makefile](tests/custard/Makefile)
- [tests/custard/StaticHeader.fst](tests/custard/StaticHeader.fst)
- [tests/custard/StaticHeaderApp.fst](tests/custard/StaticHeaderApp.fst)
- [tests/custard/StaticHeaderReuse.fst](tests/custard/StaticHeaderReuse.fst)
- [tests/custard/plugin/CustardEmbA.fst](tests/custard/plugin/CustardEmbA.fst)
- [tests/custard/plugin/CustardEmbB.fst](tests/custard/plugin/CustardEmbB.fst)
- [tests/custard/plugin/CustardEmbTest.fst](tests/custard/plugin/CustardEmbTest.fst)
- [tests/custard/pulse/ArrInit.fst](tests/custard/pulse/ArrInit.fst)
- [tests/custard/pulse/Makefile](tests/custard/pulse/Makefile)
- [tests/custard/staticheader.py](tests/custard/staticheader.py)
- [ulib/c/cherry.c](ulib/c/cherry.c)
- [ulib/c/cherry.h](ulib/c/cherry.h)

</details>



This page details the **Cherry** extension of Custard, which introduces reference-counted types, borrow/ownership inference, and a direct-to-C11 code generation pipeline (`FStarC.Custard.PrintC`) supported by the runtime implementation in `ulib/c/cherry.h` and `ulib/c/cherry.c`.

---

## 1. Cherry Ownership, Borrowing, and Reference Counting

Cherry extends Custard's monomorphized whole-program IR to support heap-allocated, reference-counted types without requiring an external runtime like OCaml or .NET `[doc/ref/cherry.md:1-5]()`.

### Types and Plainness
Types are partitioned into *plain* types (such as `Bool`, `UInt32`, and fixed-width machine integers) which require no reference counting, and *counted* types (such as `Prims.int`, `Prims.string`, immutable arrays, closures, exceptions, and boxed algebraic data types) `[doc/ref/cherry.md:13-15]`, `[src/custard/FStarC.Custard.Cherry.fst:105-106]`. The helper function `FStarC.Custard.Cherry.nonplain_types` computes the fixpoint of all non-plain types in a program `[src/custard/FStarC.Custard.Cherry.fst:135-159]`.

### Reference Count Encoding
Cells use a sign-encoded reference count model inspired by Lean:
- **`rc > 0`**: Single-threaded cell reachable from only one thread; increments and decrements compile to fast, non-atomic reads and writes `[doc/ref/cherry.md:18-20]()`.
- **`rc < 0`**: Multi-threaded cell; increments and decrements use atomic operations (`_Atomic`) `[doc/ref/cherry.md:18-21]()`.
- **`rc = 0`**: Immortal cells (statics and literals); increments and decrements are no-ops `[doc/ref/cherry.md:18-22]()`.

Publishing values across threads triggers marking (recursively turning single-threaded cells multi-threaded) at synchronization points such as Pulse containers, multi-threaded mutable references, or task spawns `[doc/ref/cherry.md:32-36]()`.

```mermaid
graph TD
    A["FStarC.Custard.Cherry.nonplain_types"] -->|Determines| B["Counted Cells"]
    B -->|Generates| C["cherry_free_T / cherry_mark_T"]
    C -->|Managed by| D["cherry_defer in ulib/c/cherry.c"]
    D -->|Emitted by| E["FStarC.Custard.PrintC"]
```
*Diagram 1: Cherry analysis and code emission flow.*

**Sources:** `[doc/ref/cherry.md:1-61]`, `[src/custard/FStarC.Custard.Cherry.fst:105-159]`

---

## 2. The `ulib/c` Cherry Runtime

The runtime (`ulib/c/cherry.h` and `ulib/c/cherry.c`) provides low-level memory management and reference-count deferred cleanup to prevent C stack overflow during deep traversals.

### Deferred Deallocation and Marking
Freeing and marking operations avoid deep recursive C stack frames by utilizing a per-thread worklist managed by `cherry_defer` `[doc/ref/cherry.md:27-30]()`:
- Generated visit functions (`cherry_free_T` and `cherry_mark_T`) process fields linearly and loop on the final tail field (such as a list spine) in place `[doc/ref/cherry.md:28-29]()`.
- When a drop or mark is requested, `cherry_defer` executes the visitor immediately unless a traversal is already active on the current thread, in which case the cell is pushed to the thread-local worklist for the outer traversal to drain `[doc/ref/cherry.md:29-30]()`.

**Sources:** `[doc/ref/cherry.md:27-30]`

---

## 3. Direct-to-C Generation via `PrintC`

The direct-to-C backend (`FStarC.Custard.PrintC`) translates monomorphized, ANF-transformed Custard IR into a single, self-contained C11 file (`[src/custard/FStarC.Custard.PrintC.fst:1-40]()`).

### A-Normal Form (ANF) and Expression Printing
Before emission, `FStarC.Custard.Simplify.anf_expr` ensures that every operand is pure, hoisting impure computations into `ELet` right-hand sides or `ESeq` statements `[src/custard/FStarC.Custard.Simplify.fst:39-44]`. 

Because C distinguishes statements from expressions, `FStarC.Custard.PrintC` employs two mutually recursive printer functions:
1. **`emit`**: Compiles an expression into statements, delivering its value to a designated destination variable `[src/custard/FStarC.Custard.PrintC.fst:31-33]()`.
2. **`c_expr`**: Prints pure sub-expressions directly as C expressions, hoisting non-pure subterms into preceding statements `[src/custard/FStarC.Custard.PrintC.fst:33-34]()`.

```mermaid
graph TD
    A["FStarC.Custard.Syntax (IR Program)"] -->|Normalized by| B["FStarC.Custard.Simplify.anf_expr"]
    B -->|Produces ANF IR| C["FStarC.Custard.PrintC.emit"]
    B -->|Produces ANF IR| D["FStarC.Custard.PrintC.c_expr"]
    C -->|Emits statements| E["C11 Source Output"]
    D -->|Emits expressions| E
```
*Diagram 2: Translation from Custard IR to C11 code.*

### Rejections and Unrepresentable Constructs
Constructs that C cannot naturally express—such as higher-order closures, exceptions, unbounded `Prims.int`, and pattern disjunctions—are explicitly rejected by `FStarC.Custard.PrintC` with error code `368` rather than miscompiled `[src/custard/FStarC.Custard.PrintC.fst:35-39]()`.

**Sources:** `[src/custard/FStarC.Custard.PrintC.fst:1-40]`, `[src/custard/FStarC.Custard.Simplify.fst:39-85]`

---

## 4. Static Headers, Foreign Bindings, and Builtin Rules

To integrate with external C code and target-specific primitives, the backend utilizes rewrite rules and foreign binding declarations.

### Machine Integers and Primitives
`FStarC.Custard.Builtins` maps F* modules like `FStar.UInt32`, `FStar.Int64`, and `FStar.SizeT` to concrete C types and operators (`[src/custard/FStarC.Custard.Builtins.fst:74-93]`, `[src/custard/FStarC.Custard.Builtins.fst:115-137]()`). For instance, `FStar.SizeT.t` is mapped to `size_t` rather than a generic 64-bit integer, and 128-bit operations are optionally mapped to compiler extensions (`unsigned __int128`) when enabled via CLI flags `[src/custard/FStarC.Custard.Builtins.fst:58-72]`, `[src/custard/FStarC.Custard.Builtins.fst:88-92]`.

**Sources:** `[src/custard/FStarC.Custard.Builtins.fst:1-152]`

---

## 5. The C Test Corpus and Verification Harness

The direct-to-C backend and Cherry runtime are validated against a specialized test corpus within the test suites.

### Test Harness Integration
Tests are defined in `tests/custard/Makefile` and `tests/custard/pulse/Makefile`. Pulse C test targets (such as `MonoAttr`) compile F* and Pulse programs directly through the C code generator without relying on KaRaMeL or OCaml `[tests/custard/pulse/Makefile:1-134]()`:

```make
C_TESTS += MonoAttr
```
`[tests/custard/pulse/Makefile:134-134]()`

These tests verify that reference-counted types, slices, hash tables, and custom data structures compile cleanly under a strict C11 compiler with warnings enabled and successfully execute against expected outputs `[tests/custard/pulse/Makefile:131-134]()`.

**Sources:** `[tests/custard/Makefile:1-139]`, `[tests/custard/pulse/Makefile:1-134]`

---

# Page: OCaml, F#, and KaRaMeL Backends

# OCaml, F#, and KaRaMeL Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ref/targets.md](doc/ref/targets.md)
- [mk/fstar-01.mk](mk/fstar-01.mk)
- [mk/fstar-12.mk](mk/fstar-12.mk)
- [mk/lib.mk](mk/lib.mk)
- [pulse/test/Null.c.expected](pulse/test/Null.c.expected)
- [pulse/test/bug-reports/ExtractPulseFnIface.c.expected](pulse/test/bug-reports/ExtractPulseFnIface.c.expected)
- [pulse/test/bug-reports/ExtractPulseFnIface.fst](pulse/test/bug-reports/ExtractPulseFnIface.fst)
- [pulse/test/bug-reports/ExtractPulseFnIface.fsti](pulse/test/bug-reports/ExtractPulseFnIface.fsti)
- [src/basic/FStarC.Target.fst](src/basic/FStarC.Target.fst)
- [src/basic/FStarC.Target.fsti](src/basic/FStarC.Target.fsti)
- [src/basic/FStarC.Util-ocaml.fst](src/basic/FStarC.Util-ocaml.fst)
- [src/basic/FStarC.Util.fsti](src/basic/FStarC.Util.fsti)
- [src/custard/FStarC.Custard.KrmlAst.fst](src/custard/FStarC.Custard.KrmlAst.fst)
- [src/custard/FStarC.Custard.KrmlJson.fst](src/custard/FStarC.Custard.KrmlJson.fst)
- [src/custard/FStarC.Custard.KrmlJson.fsti](src/custard/FStarC.Custard.KrmlJson.fsti)
- [src/custard/entrypoints.txt](src/custard/entrypoints.txt)
- [src/tactics/FStarC.Tactics.Native.fst](src/tactics/FStarC.Tactics.Native.fst)
- [src/tactics/FStarC.Tactics.Native.fsti](src/tactics/FStarC.Tactics.Native.fsti)
- [src/tactics/FStarC.Tactics.V2.Builtins.fst](src/tactics/FStarC.Tactics.V2.Builtins.fst)
- [tests/bug-reports/closed/Bug2058.ml.expected](tests/bug-reports/closed/Bug2058.ml.expected)
- [tests/bug-reports/closed/Bug2595.ml.expected](tests/bug-reports/closed/Bug2595.ml.expected)
- [tests/bug-reports/closed/Bug2699.ml.expected](tests/bug-reports/closed/Bug2699.ml.expected)
- [tests/bug-reports/closed/Bug2895.ml.expected](tests/bug-reports/closed/Bug2895.ml.expected)
- [tests/bug-reports/closed/Bug2912.ml.expected](tests/bug-reports/closed/Bug2912.ml.expected)
- [tests/bug-reports/closed/Bug2912b.ml.expected](tests/bug-reports/closed/Bug2912b.ml.expected)
- [tests/bug-reports/closed/Bug310.ml.expected](tests/bug-reports/closed/Bug310.ml.expected)
- [tests/bug-reports/closed/Bug3473.ml.expected](tests/bug-reports/closed/Bug3473.ml.expected)
- [tests/bug-reports/closed/Bug3865.ml.expected](tests/bug-reports/closed/Bug3865.ml.expected)
- [tests/bug-reports/closed/Bug3865b.ml.expected](tests/bug-reports/closed/Bug3865b.ml.expected)
- [tests/bug-reports/closed/Makefile](tests/bug-reports/closed/Makefile)
- [tests/bug-reports/closed/RemoveUnusedTyparsIFace_A.fs.expected](tests/bug-reports/closed/RemoveUnusedTyparsIFace_A.fs.expected)
- [tests/bug-reports/closed/RemoveUnusedTyparsIFace_B.fs.expected](tests/bug-reports/closed/RemoveUnusedTyparsIFace_B.fs.expected)
- [tests/bug-reports/closed/RemoveUnusedTypars_A.fs.expected](tests/bug-reports/closed/RemoveUnusedTypars_A.fs.expected)
- [tests/bug-reports/closed/RemoveUnusedTypars_B.fs.expected](tests/bug-reports/closed/RemoveUnusedTypars_B.fs.expected)
- [tests/extension-lang/TinyPlugin.ml](tests/extension-lang/TinyPlugin.ml)
- [tests/extraction/ExtractAs.fst](tests/extraction/ExtractAs.fst)
- [tests/extraction/ExtractAs.ml.expected](tests/extraction/ExtractAs.ml.expected)
- [tests/extraction/NoInlineLet.fst](tests/extraction/NoInlineLet.fst)
- [tests/extraction/NoInlineLet.ml.expected](tests/extraction/NoInlineLet.ml.expected)
- [tests/extraction/ReifNativ.ml.expected](tests/extraction/ReifNativ.ml.expected)
- [tests/extraction/backends/FINDINGS.md](tests/extraction/backends/FINDINGS.md)
- [tests/extraction/backends/Makefile](tests/extraction/backends/Makefile)
- [tests/extraction/backends/README.md](tests/extraction/backends/README.md)
- [tests/micro-benchmarks/Erasable.ml.expected](tests/micro-benchmarks/Erasable.ml.expected)
- [tests/micro-benchmarks/ExtractMutRecTypesAndTerms.ml.expected](tests/micro-benchmarks/ExtractMutRecTypesAndTerms.ml.expected)
- [tests/micro-benchmarks/InlineForExtractionNormRequest.fst](tests/micro-benchmarks/InlineForExtractionNormRequest.fst)
- [tests/micro-benchmarks/InlineForExtractionNormRequest.ml.expected](tests/micro-benchmarks/InlineForExtractionNormRequest.ml.expected)
- [tests/micro-benchmarks/MachineIntegerConstants.ml.expected](tests/micro-benchmarks/MachineIntegerConstants.ml.expected)
- [tests/semiring/CanonCommSemiring.ml.fixup](tests/semiring/CanonCommSemiring.ml.fixup)
- [tests/tactics/PostprocessType.ml.expected](tests/tactics/PostprocessType.ml.expected)
- [tests/targets/Makefile](tests/targets/Makefile)

</details>



## Purpose and Scope

This page details the code generation and backend infrastructure of F* via the Custard whole-program extraction pipeline [mk/fstar-12.mk:8](). It covers OCaml and F# code emission, the OCaml/F# runtime shims located in `ulib/ml`, KaRaMeL AST and JSON emission (`src/custard/FStarC.Custard.KrmlAst.fst`, `src/custard/FStarC.Custard.KrmlJson.fst`), target selection rules and annotations (`doc/ref/targets.md`), and the backend comparison test suite (`tests/extraction/backends/Makefile`) [tests/extraction/backends/Makefile:28-42]().

Sources: [mk/fstar-12.mk:5-10](), [tests/extraction/backends/Makefile:28-42]()

---

## Custard Extraction and Target Selection

Custard provides a demand-driven whole-program extraction mechanism that supports multiple backend targets. Target selection and hand-written realizations are governed by target-specific file mappings and annotations as documented in `doc/ref/targets.md`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TargetSelection["TargetSelectionAndRealizations"]
        FileTagging["UntaggedVsTargetSpecificFiles"]
    end
    subgraph "CodeEntitySpace"
        Roots["ROOTSConfiguration<br/>mk/fstar-01.mk:19"]
        TargetFiles["TargetSpecificFiles<br/>src/*/*-ocaml.fst, ulib/*-ocaml.fst"]
        CustardEntry["CustardEntrypoints<br/>src/custard/entrypoints.txt:1-22"]
    end
    TargetSelection --> Roots
    FileTagging --> TargetFiles
    TargetSelection --> CustardEntry

    style TargetSelection fill:none,stroke:#000,stroke-width:1px
    style Roots fill:none,stroke:#000,stroke-width:1px
    style TargetFiles fill:none,stroke:#000,stroke-width:1px
    style CustardEntry fill:none,stroke:#000,stroke-width:1px
    style FileTagging fill:none,stroke:#000,stroke-width:1px
```

In multi-stage bootstraps (such as stage0 building via `mk/fstar-01.mk`), target-specific OCaml implementation files for interfaces are explicitly included in `ROOTS` because the stage0 compiler's dependency analysis follows untagged files [mk/fstar-01.mk:15-19](). Hand-written OCaml realizations outside the extracted program rely on entrypoints defined in `src/custard/entrypoints.txt` to ensure referenced types and functions are correctly emitted rather than unfolded or dropped [src/custard/entrypoints.txt:1-15]().

Sources: [mk/fstar-01.mk:12-19](), [src/custard/entrypoints.txt:1-22]()

---

## OCaml and F# Code Generation and Runtime Shims

The OCaml and F# backends emit functional code corresponding to the F* core AST, supported by runtime shims and realized modules in `ulib/ml`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        OCamlGen["OCamlCodeGeneration"]
        FSharpGen["FSharpCodeGeneration"]
        RuntimeShims["MLRuntimeShims"]
    end
    subgraph "CodeEntitySpace"
        ErasableExpected["ErasableTestOutput<br/>tests/micro-benchmarks/Erasable.ml.expected:1-10"]
        Bug310Expected["Bug310Output<br/>tests/bug-reports/closed/Bug310.ml.expected:1-5"]
        RemoveTypars["RemoveUnusedTypars<br/>tests/bug-reports/closed/RemoveUnusedTypars_B.fs.expected:1-8"]
    end
    OCamlGen --> ErasableExpected
    OCamlGen --> Bug310Expected
    FSharpGen --> RemoveTypars

    style OCamlGen fill:none,stroke:#000,stroke-width:1px
    style ErasableExpected fill:none,stroke:#000,stroke-width:1px
    style Bug310Expected fill:none,stroke:#000,stroke-width:1px
    style RemoveTypars fill:none,stroke:#000,stroke-width:1px
    style FSharpGen fill:none,stroke:#000,stroke-width:1px
    style RuntimeShims fill:none,stroke:#000,stroke-width:1px
```

Extracted files carry standard warning suppressions and header markers indicating generation by F* Custard extraction, as seen in `tests/micro-benchmarks/Erasable.ml.expected:1-3` and `tests/bug-reports/closed/Bug310.ml.expected:1-3`. F# output includes appropriate module declarations and compiler directive warnings (e.g., `#nowarn "25" "26" ...`) and opens `FStarCustard`, illustrated in `tests/bug-reports/closed/RemoveUnusedTypars_B.fs.expected:1-5`.

Sources: [tests/micro-benchmarks/Erasable.ml.expected:1-3](), [tests/bug-reports/closed/Bug310.ml.expected:1-3](), [tests/bug-reports/closed/RemoveUnusedTypars_B.fs.expected:1-5]()

---

## KaRaMeL AST/JSON Emission and the KaRaMeL Submodule

For targets requiring C or Rust emission via KaRaMeL (`--codegen KrmlC` or `--codegen KrmlRust`), Custard translates F* programs into KaRaMeL's intermediate representation using `FStarC.Custard.KrmlAst` and emits JSON via `FStarC.Custard.KrmlJson`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        KrmlASTTrans["KaRaMeLASTTranslation"]
        JsonEmission["KaRaMeLJSONEmission"]
    end
    subgraph "CodeEntitySpace"
        AstModule["FStarC.Custard.KrmlAst<br/>src/custard/FStarC.Custard.KrmlAst.fst"]
        JsonModule["FStarC.Custard.KrmlJson<br/>src/custard/FStarC.Custard.KrmlJson.fst"]
        KrmlExe["KaRaMeLBinaryFinder<br/>tests/extraction/backends/Makefile:123-127"]
    end
    KrmlASTTrans --> AstModule
    JsonEmission --> JsonModule
    KrmlASTTrans --> KrmlExe

    style KrmlASTTrans fill:none,stroke:#000,stroke-width:1px
    style AstModule fill:none,stroke:#000,stroke-width:1px
    style JsonModule fill:none,stroke:#000,stroke-width:1px
    style KrmlExe fill:none,stroke:#000,stroke-width:1px
    style JsonEmission fill:none,stroke:#000,stroke-width:1px
```

The KaRaMeL executable is located across standard build paths and fallbacks (including `$(KRML_EXE)`, directory of `$(FSTAR_EXE)`, and `karamel/out/bin/krml`) as managed in `tests/extraction/backends/Makefile:123-127`. The emitted JSON feeds the external `krml` compiler toolchain.

Sources: [tests/extraction/backends/Makefile:123-127](), [src/custard/FStarC.Custard.KrmlJson.fsti]()

---

## Backend Comparison Tests and Test Corpus

F* maintains a rigorous backend comparison test suite located in `tests/extraction/backends/`, testing multiple code generators against self-contained `.fst` test modules [tests/extraction/backends/Makefile:9-11]().

```mermaid
graph TB
    TestFiles["ExtFstTestModules<br/>tests/extraction/backends/Makefile:11"]
    CustardOCaml["custardOCaml<br/>--codegen OCaml + ocamlopt"]
    CustardC["custardC<br/>--codegen C + cc"]
    CustardKrmlC["custardKrmlC<br/>--codegen KrmlC + krml + cc"]
    CustardKrmlRust["custardKrmlRust<br/>--codegen KrmlRust + rustc"]
    CustardCherry["custardCherry<br/>--codegen Cherry + cc"]

    TestFiles --> CustardOCaml
    TestFiles --> CustardC
    TestFiles --> CustardKrmlC
    TestFiles --> CustardKrmlRust
    TestFiles --> CustardCherry

    style TestFiles fill:none,stroke:#000,stroke-width:1px
    style CustardOCaml fill:none,stroke:#000,stroke-width:1px
    style CustardC fill:none,stroke:#000,stroke-width:1px
    style CustardKrmlC fill:none,stroke:#000,stroke-width:1px
    style CustardKrmlRust fill:none,stroke:#000,stroke-width:1px
    style CustardCherry fill:none,stroke:#000,stroke-width:1px
```

The test harness defines exclusion sets and known failure lists (`NO_<backend>` and `XFAIL_<backend>`) to track backend capabilities, limitations, and bugs (analyzed in `tests/extraction/backends/FINDINGS.md`) [tests/extraction/backends/Makefile:44-106, tests/extraction/backends/FINDINGS.md:1-21](). For instance, direct C and Rust backends exclude features like unbounded `Prims.int`, higher-order functions/closures, and recursive inductives without direct representation [tests/extraction/backends/Makefile:46-57]().

Sources: [tests/extraction/backends/Makefile:9-106](), [tests/extraction/backends/FINDINGS.md:1-55]()

---

# Page: Development, Examples, and Testing

# Development, Examples, and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Makefile](examples/Makefile)
- [examples/data_structures/BinarySearchTree.fst](examples/data_structures/BinarySearchTree.fst)
- [examples/data_structures/BinarySearchTree0.fst](examples/data_structures/BinarySearchTree0.fst)
- [examples/metatheory/LambdaOmega.fst](examples/metatheory/LambdaOmega.fst)
- [examples/metatheory/Makefile](examples/metatheory/Makefile)
- [examples/metatheory/ParSubst.fst](examples/metatheory/ParSubst.fst)
- [examples/metatheory/StlcCbvDbParSubst.fst](examples/metatheory/StlcCbvDbParSubst.fst)
- [examples/metatheory/StlcCbvDbPntSubstNoLists.fst](examples/metatheory/StlcCbvDbPntSubstNoLists.fst)
- [examples/metatheory/StlcStrongDbParSubst.fst](examples/metatheory/StlcStrongDbParSubst.fst)
- [examples/tactics/Makefile](examples/tactics/Makefile)
- [tests/Makefile](tests/Makefile)
- [tests/friends/5/A.fst](tests/friends/5/A.fst)
- [tests/friends/5/A.fsti](tests/friends/5/A.fsti)
- [tests/friends/5/B.fst](tests/friends/5/B.fst)
- [tests/friends/5/B.fsti](tests/friends/5/B.fsti)
- [tests/friends/5/C.fst](tests/friends/5/C.fst)
- [tests/friends/5/D.fst](tests/friends/5/D.fst)
- [tests/friends/5/Makefile](tests/friends/5/Makefile)
- [tests/friends/Makefile](tests/friends/Makefile)
- [tests/machine_integers/BigList.fst](tests/machine_integers/BigList.fst)
- [tests/machine_integers/Makefile](tests/machine_integers/Makefile)
- [tests/micro-benchmarks/.gitignore](tests/micro-benchmarks/.gitignore)
- [tests/micro-benchmarks/ImplicitArrowDefensive.fst](tests/micro-benchmarks/ImplicitArrowDefensive.fst)
- [tests/micro-benchmarks/Makefile](tests/micro-benchmarks/Makefile)
- [tests/micro-benchmarks/NestedMatchResTypePerf.fst](tests/micro-benchmarks/NestedMatchResTypePerf.fst)
- [tests/prettyprinting/Makefile](tests/prettyprinting/Makefile)
- [tests/simple_hello/Hello.fst](tests/simple_hello/Hello.fst)
- [tests/typeclasses/CoallesceConstraints.fst](tests/typeclasses/CoallesceConstraints.fst)
- [tests/typeclasses/Makefile](tests/typeclasses/Makefile)

</details>



This page provides a high-level overview of F*'s development practices, example programs, test suites, continuous integration (CI), packaging, and release automation. F* maintains a comprehensive collection of verified examples, rigorous testing harnesses, and automated release pipelines. 

Because this is a parent page, it introduces each major sub-topic briefly. For detailed algorithm walkthroughs, test harnesses, CI pipelines, and legacy codebases, please refer to the respective child pages:
- [Examples and Case Studies](#8.1)
- [Test Suites and Expected Outputs](#8.2)
- [CI, Packaging, and Releases](#8.3)
- [Legacy contrib and Interop Code](#8.4)

---

## 1. Examples and Case Studies

F*'s `examples/` directory houses a wide range of verified programs, data structures, algorithm implementations, and language metatheory proofs. These serve both as rich educational case studies and as robust regression tests for core language features, effect systems, and the compiler pipeline.

The examples are organized into thematic subdirectories controlled by `[examples/Makefile:1-16]()`. Key categories include classical algorithms (such as QuickSort and Huffman coding), pure data structures (such as binary search trees), language metatheory (such as STLC progress and preservation proofs using de Bruijn indices in `[examples/metatheory/LambdaOmega.fst:1-35]()` and `[examples/metatheory/StlcStrongDbParSubst.fst:1-40]()`), layered effects, typeclasses, and domain-specific embeddings.

```mermaid
graph TB
    EX["examples/"]
    ALG["algorithms/<br/>QuickSort, Huffman"]
    DS["data_structures/<br/>BinarySearchTree.fst"]
    META["metatheory/<br/>LambdaOmega.fst<br/>StlcStrongDbParSubst.fst"]
    TAC["tactics/<br/>eci19, StringPrinter"]
    DSL["dsls/ & layeredeffects/"]

    EX --> ALG
    EX --> DS
    EX --> META
    EX --> TAC
    EX --> DSL
```

For a comprehensive walkthrough of verification techniques, termination arguments, and case studies, see [Examples and Case Studies](#8.1).

Sources: `[examples/Makefile:1-16]()`, `[examples/metatheory/LambdaOmega.fst:1-35]()`, `[examples/metatheory/StlcStrongDbParSubst.fst:1-40]()`, `[examples/data_structures/BinarySearchTree.fst:1-21]()`

---

## 2. Test Suites and Expected Outputs

The `tests/` directory contains F*'s extensive test harness, designed to catch regressions, verify error messages, test IDE protocols, and benchmark compiler performance. The build is driven by `[tests/Makefile:1-36]()` and shared Makefile templates under `mk/test.mk`.

The test infrastructure includes micro-benchmarks (`[tests/micro-benchmarks/Makefile:1-53]()`), bug-report regression cases (`[tests/Makefile:1-23]()`), machine integer tests (`[tests/machine_integers/Makefile:1-6]()`), pretty-printing validation (`[tests/prettyprinting/Makefile:1-12]()`), and expected output (`.output.expected`) golden files. Special test targets validate module interfaces, friend modules, restricted includes, and extraction pipelines.

```mermaid
graph TB
    TESTS["tests/"]
    MICRO["micro-benchmarks/<br/>ExtFreshen.fst<br/>NestedMatchResTypePerf.fst"]
    BUGS["bug-reports/"]
    ERR["error-messages/<br/>Golden .output.expected"]
    IDE["ide/ & extraction/"]
    MACHINE["machine_integers/<br/>BigList.memcheck"]

    TESTS --> MICRO
    TESTS --> BUGS
    TESTS --> ERR
    TESTS --> IDE
    TESTS --> MACHINE
```

For detailed documentation on running test suites, configuring golden files, and debugging harness failures, see [Test Suites and Expected Outputs](#8.2).

Sources: `[tests/Makefile:1-36]()`, `[examples/tactics/Makefile:1-29]`, `[tests/micro-benchmarks/Makefile:1-53]()`, `[tests/prettyprinting/Makefile:1-12]`, `[tests/machine_integers/Makefile:1-6]()`

---

## 3. CI, Packaging, and Releases

F* relies on GitHub Actions workflows, Nix flakes, Docker devcontainers, and OPAM packaging scripts to automate its multi-stage compilation and release pipeline. Because F* is a self-hosting compiler, CI workflows must carefully orchestrate stage bootstrap sequences (`stage0` through `stage3`), ensuring stability across Linux, macOS, and Windows platforms.

The CI pipelines execute world checks, friend checks, nightly benchmarks, and multi-architecture binary packaging. Release automation scripts handle publishing compiler archives, OPAM packages, and container images.

```mermaid
graph LR
    GH["GitHub Actions<br/>workflows/ci.yml"]
    NIX["Nix Flakes<br/>flake.nix"]
    DOCKER["Docker / Devcontainers"]
    OPAM["OPAM Packaging"]
    REL["Release Publication"]

    GH --> STAGE["Multi-Stage Build & Test"]
    NIX --> STAGE
    DOCKER --> STAGE
    STAGE --> OPAM
    STAGE --> REL
```

For complete details on workflow definitions, environment variables, caching strategies, and release publication steps, see [CI, Packaging, and Releases](#8.3).

Sources: `[examples/Makefile:1-37]()`, `[tests/Makefile:1-36]()`

---

## 4. Legacy contrib and Interop Code

To maintain backwards compatibility and support auxiliary language interop, the repository includes legacy subsystems and helper bindings located outside the core compiler and standard library paths.

Key components include the `contrib/` tree (containing CoreCrypto OpenSSL bindings, Platform utilities, and logging modules) as well as `fsharp/` test projects, bare-tests, and shell completion scripts. These components provide crucial integration hooks for external tools and older F# verification pipelines.

```mermaid
graph TB
    ROOT["F* Repository"]
    CONTRIB["contrib/<br/>CoreCrypto, Platform, Log"]
    FSHARP["fsharp/<br/>F# Integration Tests"]
    BARE["bare-tests/"]
    COMPLETIONS["Shell Completions"]

    ROOT --> CONTRIB
    ROOT --> FSHARP
    ROOT --> BARE
    ROOT --> COMPLETIONS
```

For a detailed breakdown of auxiliary interop libraries, legacy cryptography wrappers, and build integration, see [Legacy contrib and Interop Code](#8.4).

Sources: `[examples/Makefile:1-37]()`

---

# Page: Examples and Case Studies

# Examples and Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/book/code/Alex.fst](doc/book/code/Alex.fst)
- [doc/book/code/AlexOpaque.fst](doc/book/code/AlexOpaque.fst)
- [doc/book/code/ContextPollution.fst](doc/book/code/ContextPollution.fst)
- [doc/book/code/SMTEncoding.fst](doc/book/code/SMTEncoding.fst)
- [doc/book/code/SimplifiedFStarSet.fst](doc/book/code/SimplifiedFStarSet.fst)
- [doc/book/code/SimplifiedFStarSet.fsti](doc/book/code/SimplifiedFStarSet.fsti)
- [examples/Makefile](examples/Makefile)
- [examples/algorithms/GC.fst](examples/algorithms/GC.fst)
- [examples/algorithms/MergeSort.fst](examples/algorithms/MergeSort.fst)
- [examples/algorithms/QuickSort.List.fst](examples/algorithms/QuickSort.List.fst)
- [examples/algorithms/QuickSort.Seq.fst](examples/algorithms/QuickSort.Seq.fst)
- [examples/algorithms/StringMatching.fst](examples/algorithms/StringMatching.fst)
- [examples/algorithms/Unification.fst](examples/algorithms/Unification.fst)
- [examples/data_structures/BinarySearchTree.fst](examples/data_structures/BinarySearchTree.fst)
- [examples/data_structures/BinarySearchTree0.fst](examples/data_structures/BinarySearchTree0.fst)
- [examples/data_structures/BinarySearchTreeBasic.fst](examples/data_structures/BinarySearchTreeBasic.fst)
- [examples/data_structures/BinarySearchTreeFirst.fst](examples/data_structures/BinarySearchTreeFirst.fst)
- [examples/data_structures/BinomialQueue.fst](examples/data_structures/BinomialQueue.fst)
- [examples/data_structures/BinomialQueue.fsti](examples/data_structures/BinomialQueue.fsti)
- [examples/data_structures/RBTree.fst](examples/data_structures/RBTree.fst)
- [examples/dsls/Makefile](examples/dsls/Makefile)
- [examples/dsls/bool_refinement/BoolRefinement.fst](examples/dsls/bool_refinement/BoolRefinement.fst)
- [examples/dsls/bool_refinement/Makefile](examples/dsls/bool_refinement/Makefile)
- [examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst](examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst)
- [examples/dsls/dependent_bool_refinement/Makefile](examples/dsls/dependent_bool_refinement/Makefile)
- [examples/dsls/stlc/Makefile](examples/dsls/stlc/Makefile)
- [examples/dsls/stlc/STLC.Core.fst](examples/dsls/stlc/STLC.Core.fst)
- [examples/dsls/stlc/STLC.Infer.fst](examples/dsls/stlc/STLC.Infer.fst)
- [examples/hello/Makefile](examples/hello/Makefile)
- [examples/layeredeffects/Alg.fst](examples/layeredeffects/Alg.fst)
- [examples/layeredeffects/AlgHeap.fst](examples/layeredeffects/AlgHeap.fst)
- [examples/layeredeffects/RunST.fst](examples/layeredeffects/RunST.fst)
- [examples/metatheory/LambdaOmega.fst](examples/metatheory/LambdaOmega.fst)
- [examples/metatheory/Makefile](examples/metatheory/Makefile)
- [examples/metatheory/ParSubst.fst](examples/metatheory/ParSubst.fst)
- [examples/metatheory/StackMachine.fst](examples/metatheory/StackMachine.fst)
- [examples/metatheory/StlcCbvDbParSubst.fst](examples/metatheory/StlcCbvDbParSubst.fst)
- [examples/metatheory/StlcCbvDbPntSubstNoLists.fst](examples/metatheory/StlcCbvDbPntSubstNoLists.fst)
- [examples/metatheory/StlcStrongDbParSubst.fst](examples/metatheory/StlcStrongDbParSubst.fst)
- [examples/tactics/Makefile](examples/tactics/Makefile)
- [examples/typeclasses/Deriving.fst](examples/typeclasses/Deriving.fst)
- [tests/custard/CborBoundary.core.in](tests/custard/CborBoundary.core.in)
- [tests/custard/CborBoundary.fst](tests/custard/CborBoundary.fst)
- [tests/micro-benchmarks/Misc.Norm3.fst](tests/micro-benchmarks/Misc.Norm3.fst)
- [tests/micro-benchmarks/NegativeTests.BST.fst](tests/micro-benchmarks/NegativeTests.BST.fst)
- [tests/micro-benchmarks/SquashSubtypingDivergence.fst](tests/micro-benchmarks/SquashSubtypingDivergence.fst)
- [tests/tactics/NoDuplicateSplice.fst](tests/tactics/NoDuplicateSplice.fst)
- [tests/vale/X64.Poly1305.Bitvectors_i.fsti](tests/vale/X64.Poly1305.Bitvectors_i.fsti)
- [ulib/FStar.Tactics.MApply0.fst](ulib/FStar.Tactics.MApply0.fst)

</details>



## Purpose and Scope

This document provides a comprehensive technical walkthrough of the example programs, case studies, and verification suites located in `examples/`, `tests/`, and `doc/book/code/`. These files serve as educational material, regression tests for the F* compiler and SMT backend, and case studies showcasing functional correctness, effect systems, metatheory proofs, and domain-specific language (DSL) embeddings.

The examples are organized into several major subsystems:
- **Algorithms**: Sorting, graph algorithms, string matching, garbage collection, and unification (`examples/algorithms/`) [examples/Makefile:1-16]()
- **Data Structures**: Binomial queues, balanced search trees, red-black trees, and maps (`examples/data_structures/`) [examples/Makefile:2]()
- **Metatheory**: Simply Typed Lambda Calculus (STLC), System $F_\omega$, and formal semantics (`examples/metatheory/`) [examples/Makefile:5]()
- **DSL Embeddings**: Boolean refinements, dependent bool refinements, and embedded calculi (`examples/dsls/`) [examples/Makefile:3]()
- **Layered and Algebraic Effects**: Free monads, state-exception handlers, and effectful interpreters (`examples/layeredeffects/`) [examples/Makefile:4]()
- **Typeclasses, Termination, and Book Code**: Typeclass derivation examples, termination proofs, and code samples from the official F* book (`examples/typeclasses/`, `examples/termination/`, `doc/book/code/`) [examples/Makefile:9-15]()

Sources: [examples/Makefile:1-16]()

## Directory Structure and Build Integration

The `examples/` directory is driven by a top-level `Makefile` that delegates builds to subdirectories and integrates with `mk/test.mk` for test execution and regression checking.

**Directory: Example Subsystems and Build Integration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ALG["Algorithms Subsystem"]
        DS["Data Structures Subsystem"]
        META["Metatheory Subsystem"]
        DSL["DSL Embeddings Subsystem"]
        FX["Layered Effects Subsystem"]
    end

    subgraph "Code Entity Space"
        F_ALG["examples/algorithms/Makefile"]
        F_DS["examples/data_structures/BinomialQueue.fst"]
        F_META["examples/metatheory/LambdaOmega.fst"]
        F_DSL["examples/dsls/bool_refinement/BoolRefinement.fst"]
        F_FX["examples/layeredeffects/Alg.fst"]
    end

    subgraph "Build Harness"
        TEST_MK["mk/test.mk"]
        ROOT_MK["examples/Makefile"]
    end

    ALG --> F_ALG
    DS --> F_DS
    META --> F_META
    DSL --> F_DSL
    FX --> F_FX

    F_ALG --> ROOT_MK
    F_DS --> ROOT_MK
    F_META --> ROOT_MK
    F_DSL --> ROOT_MK
    F_FX --> ROOT_MK
    ROOT_MK --> TEST_MK
```

Sources: [examples/Makefile:1-35]()

Each subdirectory contains its own configuration or integrates via test rules. For example, `examples/hello/` uses a localized `Makefile` to set `FSTAR_EXE` for `dune`:

```makefile
FSTAR_ROOT ?= ../..
FSTAR_EXE ?= $(FSTAR_ROOT)/out/bin/fstar.exe
FSTAR_EXE := $(abspath $(FSTAR_EXE))
export FSTAR_EXE
```
Sources: [examples/hello/Makefile:1-10]()

## Verified Algorithms (`examples/algorithms/`)

The `examples/algorithms/` directory houses implementations of classic computer science algorithms verified for functional correctness, termination, and memory safety. Key examples include:
- **QuickSort**: Implemented over both pure `list` (`QuickSort.List.fst`) and `Seq` (`QuickSort.Seq.fst`), verifying permutation preservation and sortedness.
- **Huffman Coding**: Tree-based encoding/decoding with optimality proofs.
- **Garbage Collection**: Abstract memory models and collection invariant proofs (`GC.fst`).
- **Unification**: First-order unification algorithms verifying sound constraint resolution (`Unification.fst`).
- **String Matching & MergeSort**: Algorithmic correctness proofs using refinement types and lemma libraries.

Sources: [examples/Makefile:1](), [examples/algorithms/QuickSort.List.fst:1-1()]()

## Data Structures (`examples/data_structures/`)

The `examples/data_structures/` directory includes verified persistent and imperative data structures. A primary example is `BinomialQueue.fst`, which implements a verified priority queue backed by binomial heaps.

### Binomial Queues

`BinomialQueue.fst` maintains a priority queue as a forest of power-of-2 heaps satisfying structural and heap order invariants. 

**Code Entity: BinomialQueue Types and Operations**

```mermaid
graph TD
    subgraph "Data Structures Space"
        TREE["BinomialQueue.tree<br/>Leaf | Internal left key right"]
        PRED["BinomialQueue.pow2heap_pred<br/>Complete binary tree depth d"]
        HEAP["BinomialQueue.is_pow2heap<br/>Power-of-2 heap invariant"]
        FORE_TYPE["BinomialQueue.forest<br/>list tree"]
        QUEUE_INV["BinomialQueue.is_binomial_queue<br/>Forest depth invariant"]
        COMPACT["BinomialQueue.mk_compact<br/>Truncate trailing leaves"]
        PRIQ["BinomialQueue.priq<br/>Refinement type: is_priq"]
    end

    TREE --> PRED
    PRED --> HEAP
    FORE_TYPE --> QUEUE_INV
    QUEUE_INV --> COMPACT
    COMPACT --> PRIQ
    HEAP --> QUEUE_INV
```

Sources: [examples/data_structures/BinomialQueue.fst:39-89]()

Key functions in `BinomialQueue.fst`:
- `smash`: Combines two power-of-2 heaps of depth `d` into a heap of depth `d + 1` [examples/data_structures/BinomialQueue.fst:136-146]().
- `carry`: Adds a tree to a forest, mirroring binary addition carries [examples/data_structures/BinomialQueue.fst:151-162]().
- `join`: Merges two binomial queues using `smash` and `carry` [examples/data_structures/BinomialQueue.fst:168-194]().
- `insert`: Inserts a key into a priority queue and compacts the representation [examples/data_structures/BinomialQueue.fst:197-200]().

Other data structure examples include binary search trees (`BinarySearchTreeBasic.fst`, `BinarySearchTree.fst`) and red-black trees (`RBTree.fst`).

Sources: [examples/data_structures/BinomialQueue.fst:1-200]()

## Metatheory and Type Systems (`examples/metatheory/`)

The `examples/metatheory/` directory contains formalizations of programming language semantics, type safety proofs (progress and preservation), and structural properties using locally nameless representations or de Bruijn indices.

### System $F_\omega$ and Lambda Omega

`LambdaOmega.fst` formalizes Chapter 29 of TAPL ("Type Operators and Kinding"), defining kinds, constructors (types), and expressions with parallel substitution and kinding judgments [examples/metatheory/LambdaOmega.fst:29-44]().

Key definitions in `LambdaOmega.fst`:
- `knd`: Kinds (`KTyp`, `KArr`) [examples/metatheory/LambdaOmega.fst:35-38]()
- `typ`: Types and type operators (`TVar`, `TLam`, `TApp`, `TArr`) [examples/metatheory/LambdaOmega.fst:39-44]()
- `tsub`: Type substitution functions and renaming lemmas (`is_trenaming`, `tsubst`, `tsubst_extensional`) [examples/metatheory/LambdaOmega.fst:122-179]()

### Simply Typed Lambda Calculus (STLC) Call-by-Value

`StlcCbvDbParSubst.fst` provides a constructive progress and preservation proof for STLC with call-by-value reduction using de Bruijn indices and parallel substitution [examples/metatheory/StlcCbvDbParSubst.fst:17-23]().

Sources: [examples/metatheory/LambdaOmega.fst:1-44](), [examples/metatheory/StlcCbvDbParSubst.fst:1-25]()

## Domain-Specific Languages and Embeddings (`examples/dsls/`)

The `examples/dsls/` directory demonstrates deep and shallow embeddings of domain-specific languages, logical frameworks, and term manipulation.

### Boolean Refinements and Dependent Boolean Refinements

`BoolRefinement.fst` and `DependentBoolRefinement.fst` implement embedded source languages with boolean refinement types, locally nameless variable binding (`src_exp`, `src_ty`), opening (`open_exp'`, `open_ty'`), closing, and free variable analysis [examples/dsls/bool_refinement/BoolRefinement.fst:19-31](), [examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst:14-26]().

**Code Entity: Dependent Bool Refinement Architecture**

```mermaid
graph TD
    subgraph "DSL Embeddings Space"
        EXP["DependentBoolRefinement.src_exp<br/>EBVar | EVar | EBool | EIf | ELam | EApp"]
        TY["DependentBoolRefinement.src_ty<br/>TBool | TRefineBool | TArrow"]
        FV["DependentBoolRefinement.freevars<br/>Set of free variables"]
        LN["DependentBoolRefinement.ln'<br/>Locally nameless check"]
        OPEN["DependentBoolRefinement.open_exp'<br/>Substitution opening"]
        ENV["DependentBoolRefinement.src_env<br/>Environment bindings"]
    end

    EXP --> FV
    TY --> FV
    EXP --> LN
    TY --> LN
    EXP --> OPEN
    TY --> OPEN
    ENV --> LOOKUP["DependentBoolRefinement.lookup"]
```

Sources: [examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst:14-156]()

Sources: [examples/dsls/bool_refinement/BoolRefinement.fst:1-120](), [examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst:1-160]()

## Effect Systems and Layered Effects (`examples/layeredeffects/`)

The `examples/layeredeffects/` directory demonstrates algebraic effects, free monads, and effectful interpreters.

### Free State-Exception Monad (`Alg.fst` and `RunST.fst`)

`Alg.fst` and `RunST.fst` implement algebraic effects as plain free monads over operation sets (`Read`, `Write`, `Raise`, `Other`) using `let!` notation [examples/layeredeffects/Alg.fst:15-30](), [examples/layeredeffects/RunST.fst:10-48]().

Key definitions in `RunST.fst`:
- `action`: Indexed computation actions (`Read`, `Write`, `Raise`) [examples/layeredeffects/RunST.fst:20-24]()
- `repr`: Free monad representation parameterized by result type and state types (`Return`, `Op`) [examples/layeredeffects/RunST.fst:26-30]()
- `bind`, `let!`: Monadic sequencing operators [examples/layeredeffects/RunST.fst:33-41]()
- `runST`, `catchE`: Effect runners and exception handlers [examples/layeredeffects/RunST.fst:91-120]()

Sources: [examples/layeredeffects/Alg.fst:1-42](), [examples/layeredeffects/RunST.fst:1-48]()

## Typeclasses, Termination, and Book Code (`examples/typeclasses/`, `examples/termination/`, `doc/book/code/`)

The remaining example folders showcase advanced language features:
- **Typeclasses**: `examples/typeclasses/Deriving.fst` demonstrates typeclass resolution and automatic derivation of methods for user-defined datatypes.
- **Termination**: Examples demonstrating well-founded recursion, lexicographic orderings (`<<`), and advanced termination metrics.
- **Book Code**: `doc/book/code/` contains code snippets from the official F* reference book, including set library abstractions (`SimplifiedFStarSet.fst`), SMT encoding examples (`SMTEncoding.fst`), and lexical bindings (`Alex.fst`).

Sources: [examples/Makefile:9-15](), [doc/book/code/SimplifiedFStarSet.fst:1-20]()

---
Sources: [examples/Makefile:1-37](), [examples/layeredeffects/Alg.fst:1-212](), [examples/data_structures/BinomialQueue.fst:1-235](), [examples/metatheory/LambdaOmega.fst:1-183](), [examples/dsls/dependent_bool_refinement/DependentBoolRefinement.fst:1-218]()

---

# Page: Test Suites and Expected Outputs

# Test Suites and Expected Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_structures/BinaryTreesEnumeration.fst](examples/data_structures/BinaryTreesEnumeration.fst)
- [examples/data_structures/BinaryTreesEnumeration.fsti](examples/data_structures/BinaryTreesEnumeration.fsti)
- [examples/layeredeffects/extraction/ParametricST.fst](examples/layeredeffects/extraction/ParametricST.fst)
- [examples/misc/WorkingWithSquashedProofs.fst](examples/misc/WorkingWithSquashedProofs.fst)
- [examples/oplss2021/OPLSS2021.ParDiv.fst](examples/oplss2021/OPLSS2021.ParDiv.fst)
- [examples/oplss2021/OPLSS2021.ParNDSDiv.fst](examples/oplss2021/OPLSS2021.ParNDSDiv.fst)
- [pulse/test/nolib/ErrCantFindWitness.fst.output.expected](pulse/test/nolib/ErrCantFindWitness.fst.output.expected)
- [tests/Makefile](tests/Makefile)
- [tests/bug-reports/Makefile](tests/bug-reports/Makefile)
- [tests/bug-reports/closed/Bug2055.fst](tests/bug-reports/closed/Bug2055.fst)
- [tests/bug-reports/closed/Bug2057.fst](tests/bug-reports/closed/Bug2057.fst)
- [tests/bug-reports/closed/Bug2066.fst](tests/bug-reports/closed/Bug2066.fst)
- [tests/bug-reports/closed/Bug2169.fst](tests/bug-reports/closed/Bug2169.fst)
- [tests/bug-reports/closed/Bug2169b.fst](tests/bug-reports/closed/Bug2169b.fst)
- [tests/bug-reports/closed/Bug2641.fst](tests/bug-reports/closed/Bug2641.fst)
- [tests/bug-reports/closed/Bug3120a.fst](tests/bug-reports/closed/Bug3120a.fst)
- [tests/bug-reports/closed/Bug4274.fst.output.expected](tests/bug-reports/closed/Bug4274.fst.output.expected)
- [tests/error-messages/.gitignore](tests/error-messages/.gitignore)
- [tests/error-messages/Bug3530.fst](tests/error-messages/Bug3530.fst)
- [tests/error-messages/Coercions.fst.json_output.expected](tests/error-messages/Coercions.fst.json_output.expected)
- [tests/error-messages/Coercions.fst.output.expected](tests/error-messages/Coercions.fst.output.expected)
- [tests/error-messages/EffectDeclChecks.fst](tests/error-messages/EffectDeclChecks.fst)
- [tests/error-messages/EffectDeclChecks.fst.json_output.expected](tests/error-messages/EffectDeclChecks.fst.json_output.expected)
- [tests/error-messages/EffectDeclChecks.fst.output.expected](tests/error-messages/EffectDeclChecks.fst.output.expected)
- [tests/error-messages/Makefile](tests/error-messages/Makefile)
- [tests/error-messages/Monoid.fst.json_output.expected](tests/error-messages/Monoid.fst.json_output.expected)
- [tests/error-messages/Monoid.fst.output.expected](tests/error-messages/Monoid.fst.output.expected)
- [tests/error-messages/NegativeTests.False.fst](tests/error-messages/NegativeTests.False.fst)
- [tests/error-messages/NegativeTests.Neg.fst.json_output.expected](tests/error-messages/NegativeTests.Neg.fst.json_output.expected)
- [tests/error-messages/NegativeTests.Neg.fst.output.expected](tests/error-messages/NegativeTests.Neg.fst.output.expected)
- [tests/error-messages/NegativeTests.ShortCircuiting.fst.json_output.expected](tests/error-messages/NegativeTests.ShortCircuiting.fst.json_output.expected)
- [tests/error-messages/NegativeTests.ShortCircuiting.fst.output.expected](tests/error-messages/NegativeTests.ShortCircuiting.fst.output.expected)
- [tests/error-messages/PatAnnot.fst.json_output.expected](tests/error-messages/PatAnnot.fst.json_output.expected)
- [tests/error-messages/PatAnnot.fst.output.expected](tests/error-messages/PatAnnot.fst.output.expected)
- [tests/error-messages/Test.FunctionalExtensionality.fst.json_output.expected](tests/error-messages/Test.FunctionalExtensionality.fst.json_output.expected)
- [tests/error-messages/Test.FunctionalExtensionality.fst.output.expected](tests/error-messages/Test.FunctionalExtensionality.fst.output.expected)
- [tests/error-messages/TestErrorLocations.fst.json_output.expected](tests/error-messages/TestErrorLocations.fst.json_output.expected)
- [tests/error-messages/TestErrorLocations.fst.output.expected](tests/error-messages/TestErrorLocations.fst.output.expected)
- [tests/friends/5/A.fst](tests/friends/5/A.fst)
- [tests/friends/5/A.fsti](tests/friends/5/A.fsti)
- [tests/friends/5/B.fst](tests/friends/5/B.fst)
- [tests/friends/5/B.fsti](tests/friends/5/B.fsti)
- [tests/friends/5/C.fst](tests/friends/5/C.fst)
- [tests/friends/5/D.fst](tests/friends/5/D.fst)
- [tests/friends/5/Makefile](tests/friends/5/Makefile)
- [tests/friends/Makefile](tests/friends/Makefile)
- [tests/ide/emacs/Integration.push-pop.ideout.expected](tests/ide/emacs/Integration.push-pop.ideout.expected)
- [tests/ide/emacs/Search.cons-snoc.ideout.expected](tests/ide/emacs/Search.cons-snoc.ideout.expected)
- [tests/machine_integers/BigList.fst](tests/machine_integers/BigList.fst)
- [tests/machine_integers/Makefile](tests/machine_integers/Makefile)
- [tests/micro-benchmarks/.gitignore](tests/micro-benchmarks/.gitignore)
- [tests/micro-benchmarks/Effects.Coherence.fst](tests/micro-benchmarks/Effects.Coherence.fst)
- [tests/micro-benchmarks/Erasable.fst](tests/micro-benchmarks/Erasable.fst)
- [tests/micro-benchmarks/ImplicitArrowDefensive.fst](tests/micro-benchmarks/ImplicitArrowDefensive.fst)
- [tests/micro-benchmarks/Makefile](tests/micro-benchmarks/Makefile)
- [tests/micro-benchmarks/NestedMatchResTypePerf.fst](tests/micro-benchmarks/NestedMatchResTypePerf.fst)
- [tests/micro-benchmarks/NestedProjectors.fst](tests/micro-benchmarks/NestedProjectors.fst)
- [tests/micro-benchmarks/Positivity.fst](tests/micro-benchmarks/Positivity.fst)
- [tests/prettyprinting/Makefile](tests/prettyprinting/Makefile)
- [tests/simple_hello/Hello.fst](tests/simple_hello/Hello.fst)
- [tests/tactics/Postprocess.fst.output.expected](tests/tactics/Postprocess.fst.output.expected)
- [tests/typeclasses/CoallesceConstraints.fst](tests/typeclasses/CoallesceConstraints.fst)
- [tests/typeclasses/Makefile](tests/typeclasses/Makefile)
- [tests/vale/Asm1.fst](tests/vale/Asm1.fst)
- [tests/vale/Asm2.fst](tests/vale/Asm2.fst)
- [tests/vale/Calc.fst](tests/vale/Calc.fst)
- [tests/vale/DeltaAttr.fst](tests/vale/DeltaAttr.fst)
- [tests/vale/DeltaAttr.fst.output.expected](tests/vale/DeltaAttr.fst.output.expected)
- [tests/vale/Makefile](tests/vale/Makefile)
- [tests/vale/TransparentMap.fst](tests/vale/TransparentMap.fst)
- [tests/vale/X64.Poly1305.Math_i.fst](tests/vale/X64.Poly1305.Math_i.fst)
- [tests/vale/X64.Poly1305.fst](tests/vale/X64.Poly1305.fst)
- [tests/vale/X64.Poly1305.fsti](tests/vale/X64.Poly1305.fsti)
- [tests/vale/X64.Semantics_s.fst](tests/vale/X64.Semantics_s.fst)
- [tests/vale/X64.Vale.State_i.fsti](tests/vale/X64.Vale.State_i.fsti)
- [tests/vale/X64.Vale.StrongPost_i.fst](tests/vale/X64.Vale.StrongPost_i.fst)
- [tests/vale/X64.Vale.StrongPost_i.fsti](tests/vale/X64.Vale.StrongPost_i.fsti)

</details>



## Purpose and Scope

This wiki page documents the architecture, organization, and execution mechanics of the F* test suite located in the `tests/` directory. The test suite comprises a diverse collection of regression tests, micro-benchmarks, error-message golden files, interactive IDE tests, and specialized target/extraction verifications. The core build and execution harness is governed by `mk/test.mk`, which standardizes how individual `.fst` files are typechecked, cached, and compared against expected outputs.

---

## 1. The Testing Harness (`mk/test.mk`)

All test subdirectories within `tests/` (such as `tests/bug-reports`, `tests/micro-benchmarks`, and `tests/error-messages`) inherit their build rules from the central test makefile harness `mk/test.mk` [tests/bug-reports/Makefile:21-22](), [tests/micro-benchmarks/Makefile:1-2](), [tests/error-messages/Makefile:1-2](). 

The harness establishes standard directories (`CACHE_DIR`, `OUTPUT_DIR`), compiler flags (`OTHERFLAGS`, `FSTAR_ARGS`), and rules for building `.checked` files and running expectations.

```mermaid
graph TB
    subgraph "Makefile Subdirectory"
        SUB_MAKE["tests/*/Makefile"]
        SUB_FILES["*.fst source files"]
    end
    
    subgraph "Test Harness mk/test.mk"
        TEST_MK["mk/test.mk"]
        CACHE_TARGET["$(CACHE_DIR)/*.fst.checked"]
        OUTPUT_TARGET["$(OUTPUT_DIR)/*.output"]
    end
    
    subgraph "Execution & Comparison"
        FSTAR_EXE["F* Compiler ($(FSTAR_EXE))"]
        GOLDEN_FILE["*.output.expected"]
        DIFF["diff comparison"]
    end
    
    SUB_MAKE --> TEST_MK
    SUB_FILES --> TEST_MK
    TEST_MK --> FSTAR_EXE
    FSTAR_EXE --> CACHE_TARGET
    FSTAR_EXE --> OUTPUT_TARGET
    OUTPUT_TARGET --> DIFF
    GOLDEN_FILE --> DIFF
```

Sources: [tests/bug-reports/Makefile:21-22](), [tests/micro-benchmarks/Makefile:1-2](), [tests/error-messages/Makefile:1-2]()

---

## 2. Bug Reports and Regression Testing (`tests/bug-reports/`)

The `tests/bug-reports/` directory manages regression tests corresponding to GitHub issues and historical bugs. Its structure separates closed, reproducible issues from open or ambiguous ones [tests/bug-reports/Makefile:9-19]().

```mermaid
graph LR
    subgraph "tests/bug-reports/"
        CLOSED["closed/<br/>Regression tests for fixed issues"]
        OPEN["open/<br/>Unfixed or active issues (ignored)"]
        OLD["old/<br/>Deprecated legacy bug files"]
        UNCLEAR["unclear/<br/>Ambiguous edge cases"]
    end
    
    subgraph "Build Integration"
        BUG_MAKE["tests/bug-reports/Makefile"]
        TEST_MK["mk/test.mk harness"]
    end
    
    CLOSED --> BUG_MAKE
    BUG_MAKE --> TEST_MK
```

### Subdirectory Structure
- **`closed/`**: Meant for automated regression testing of closed issues. When a bug is fixed, a minimal `.fst` reproducing the issue is dropped here [tests/bug-reports/Makefile:9-11](). All files in this directory are checked during test runs [tests/bug-reports/Makefile:1-11]().
- **`open/`**: Contains reproductions for open issues. These are *not* automatically checked by the standard test target [tests/bug-reports/Makefile:12-15]().
- **`old/` & `unclear/`**: Archived or indeterminate test cases that are excluded from regular test runs [tests/bug-reports/Makefile:16-19]().

Sources: [tests/bug-reports/Makefile:1-22]()

---

## 3. Error Messages and Golden Files (`tests/error-messages/`)

The `tests/error-messages/` directory tests F*'s diagnostic reporting, error codes, and desugared AST pretty-printing. It relies on **golden files** (`.output.expected` and `.json_output.expected`) to ensure that error messages and module dumps remain stable across compiler changes [tests/error-messages/Makefile:15-17]().

```mermaid
graph TB
    subgraph "Compilation Input"
        SRC["*.fst source file"]
        OPTS["OTHERFLAGS += --dump_module <Mod>"]
    end
    
    subgraph "F* Compiler Emission"
        COMPILER["FStarC.Main"]
        RAW_OUT["$(OUTPUT_DIR)/Mod.fst.output"]
        JSON_OUT["$(OUTPUT_DIR)/Mod.fst.json_output"]
    end
    
    subgraph "Golden File Verification"
        EXP_OUT["*.fst.output.expected"]
        EXP_JSON["*.fst.json_output.expected"]
        DIFF_CHECK["Diff Validation"]
    end
    
    SRC --> COMPILER
    OPTS --> COMPILER
    COMPILER --> RAW_OUT
    COMPILER --> JSON_OUT
    
    RAW_OUT --> DIFF_CHECK
    EXP_OUT --> DIFF_CHECK
    JSON_OUT --> DIFF_CHECK
    EXP_JSON --> DIFF_CHECK
```

### Key Configuration
In `tests/error-messages/Makefile`, warning error codes are explicitly configured to bypass noisy warnings (such as missing checked files or unreadable hints) while capturing specific compiler outputs [tests/error-messages/Makefile:8-13](). Modules are dumped using `--dump_module` to capture both text and JSON representations [tests/error-messages/Makefile:18-43]().

Sources: [tests/error-messages/Makefile:1-43](), [tests/error-messages/Monoid.fst.output.expected:1-148](), [tests/error-messages/NegativeTests.Neg.fst.output.expected:1-121]()

---

## 4. Micro-benchmarks and Stress Tests (`tests/micro-benchmarks/`)

The `tests/micro-benchmarks/` suite evaluates specific compiler subsystems, performance bottlenecks, positivity checks, and extension features [tests/Makefile:11]().

```mermaid
graph TB
    subgraph "tests/micro-benchmarks/"
        POS["Positivity.fst<br/>Inductive positivity & expect_failure"]
        ERASABLE["Erasable.fst<br/>Erasability and effect erasure"]
        FRESHEN["ExtFreshen.fst<br/>--ext freshen SMT restart tests"]
        PERF["NestedMatchResTypePerf.fst<br/>Match nesting timeout tests"]
    end
    
    subgraph "Validation Mechanisms"
        ATTR["[@@expect_failure [code]]"]
        TIMEOUT["timeout 120 (CLI limit)"]
        GrepCheck["grep 'Creating new z3proc'"]
    end
    
    POS --> ATTR
    ERASABLE --> ATTR
    FRESHEN --> GrepCheck
    PERF --> TIMEOUT
```

### Notable Micro-benchmark Features
- **Positivity and Erasability**: Files like `Positivity.fst` and `Erasable.fst` test inductive type positivity conditions and erasure annotations using `[@@expect_failure]` attributes annotated with specific error codes [tests/micro-benchmarks/Positivity.fst:72-81](), [tests/micro-benchmarks/Erasable.fst:3-33]().
- **SMT Solver Restarts (`--ext freshen`)**: `ExtFreshen.fst` tests that the SMT solver process is restarted between top-level declarations when `--ext freshen` is enabled. The makefile verifies process creation counts using `grep` [tests/micro-benchmarks/Makefile:15-44]().
- **Performance & Timeouts**: `NestedMatchResTypePerf.fst` exercises deep match nesting, enforcing a strict timeout (e.g., `timeout 120`) to catch performance regressions in match result type checking [tests/micro-benchmarks/Makefile:46-53]().

Sources: [tests/micro-benchmarks/Makefile:1-53](), [tests/micro-benchmarks/Positivity.fst:1-246](), [tests/micro-benchmarks/Erasable.fst:1-210]()

---

## 5. Specialized Test Suites

Beyond error messages and micro-benchmarks, the `tests/` directory houses several specialized testing subdirectories covering distinct compiler features and extraction targets [tests/Makefile:1-24]().

```mermaid
graph TB
    subgraph "Specialized Test Directories"
        INTERFACES["tests/interfaces/<br/>Interface subtyping & extraction erasure"]
        FRIENDS["tests/friends/<br/>friend module visibility checks"]
        RESTRICTED["tests/restricted_includes/<br/>Include-path isolation"]
        IDE["tests/ide/<br/>Emacs / JSON query protocol tests"]
        VALE["tests/vale/<br/>Vale assembly verification"]
        TARGETS["tests/targets/ & extraction/<br/>Code generation backends"]
    end
    
    subgraph "Harness & Execution"
        TEST_MK["mk/test.mk"]
        IDE_RUNNER["IDE protocol integration"]
    end
    
    INTERFACES --> TEST_MK
    FRIENDS --> TEST_MK
    RESTRICTED --> TEST_MK
    IDE --> IDE_RUNNER
    VALE --> TEST_MK
    TARGETS --> TEST_MK
```

### Subsystem Highlights
- **Interfaces, Friends, and Restricted Includes**: Ensure encapsulation boundaries are respected. `tests/friends/` and `tests/restricted_includes/` verify that modules cannot access private definitions or unauthorized include paths [tests/Makefile:15,19]().
- **IDE Tests (`tests/ide/`)**: Contains interaction scripts (e.g., `.ideout.expected` golden files) that exercise the JSON query protocol, push/pop state commands, and Emacs integration [tests/ide/emacs/Integration.push-pop.ideout.expected:1](), [tests/ide/emacs/Search.cons-snoc.ideout.expected:1]().
- **Vale (`tests/vale/`)**: Verifies x64 assembly code annotations and proofs against foundational specification files [tests/vale/X64.Poly1305.Math_i.fst:1](), [tests/vale/X64.Vale.StrongPost_i.fst:1]() [tests/Makefile:16]().
- **Extraction & Targets (`tests/extraction/`, `tests/targets/`, `tests/custard/`)**: Compiles and extracts F* code to OCaml, C, and KaRaMeL targets to guarantee backend code generation correctness [tests/Makefile:20-22]().

Sources: [tests/Makefile:1-24](), [tests/ide/emacs/Integration.push-pop.ideout.expected:1]()

---

# Page: CI, Packaging, and Releases

# CI, Packaging, and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/before_install.sh](.ci/before_install.sh)
- [.ci/corecryptotest_reduce_keysize.sh](.ci/corecryptotest_reduce_keysize.sh)
- [.ci/fsdoc.sh](.ci/fsdoc.sh)
- [.ci/script.sh](.ci/script.sh)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/minimal.Dockerfile](.devcontainer/minimal.Dockerfile)
- [.devcontainer/onUpdate.sh](.devcontainer/onUpdate.sh)
- [.docker/base.Dockerfile](.docker/base.Dockerfile)
- [.docker/dev-base.Dockerfile](.docker/dev-base.Dockerfile)
- [.docker/nu_base.Dockerfile](.docker/nu_base.Dockerfile)
- [.github/actions/setup-fstar-deps/action.yml](.github/actions/setup-fstar-deps/action.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/build-all.yml](.github/workflows/build-all.yml)
- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-opam.yml](.github/workflows/build-opam.yml)
- [.github/workflows/build-packages.yml](.github/workflows/build-packages.yml)
- [.github/workflows/build-src.yml](.github/workflows/build-src.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/check-friends.yml](.github/workflows/check-friends.yml)
- [.github/workflows/check-nix-friends.yml](.github/workflows/check-nix-friends.yml)
- [.github/workflows/check-world.yml](.github/workflows/check-world.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [.github/workflows/nightly-schedule.yml](.github/workflows/nightly-schedule.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/weekly-release.yml](.github/workflows/weekly-release.yml)
- [.nix/fstar.nix](.nix/fstar.nix)
- [.nix/z3.nix](.nix/z3.nix)
- [.nix/z3_4_13_3.nix](.nix/z3_4_13_3.nix)
- [.nix/z3_4_8_5.nix](.nix/z3_4_8_5.nix)
- [.scripts/create_tag.sh](.scripts/create_tag.sh)
- [.scripts/publish_release.sh](.scripts/publish_release.sh)
- [.scripts/release.sh](.scripts/release.sh)
- [.scripts/test_package.sh](.scripts/test_package.sh)
- [examples/algorithms/BinarySearch/BinarySearch.fsproj](examples/algorithms/BinarySearch/BinarySearch.fsproj)
- [examples/algorithms/Huffman/Huffman.fsproj](examples/algorithms/Huffman/Huffman.fsproj)
- [examples/data_structures/Lens/Lens.fsproj](examples/data_structures/Lens/Lens.fsproj)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)

</details>



## Purpose and Scope
This page details the continuous integration (CI) infrastructure, cross-platform packaging scripts, containerization (Docker and Nix), and release publication pipelines for F*. The F* repository uses GitHub Actions for automated testing, subproject verification ("friends" such as Steel and EverParse), nightly world checks, and multi-architecture binary distribution.

---

## 1. GitHub Actions CI Workflows

The F* CI system is driven by several YAML workflow files under `.github/workflows/`. The primary entry point for pull requests and pushes is `ci.yml`, which runs core tests and compilation using `make ci` [.github/workflows/ci.yml:1-30]().

```mermaid
graph TD
    A["Push / Pull Request"] --> B["ci.yml"]
    B --> C["make -skj$(nproc) ci"]
    D["Schedule (1AM UTC)"] --> E["check-world.yml"]
    E --> F["build-packages.yml"]
    E --> G["check-friends.yml"]
    E --> H["nix.yml"]
    G --> I["build-steel"]
    G --> J["build-everparse"]

    classDef default fill:none,stroke:none;
```
*Diagram 1: CI Workflow Execution and Subproject Validation.*
Sources: [.github/workflows/ci.yml:1-30](), [.github/workflows/check-world.yml:1-29](), [.github/workflows/check-friends.yml:1-216]()

The scheduled `check-world.yml` workflow runs daily at 1 AM UTC, invoking `check-friends.yml` to verify dependent out-of-tree repositories such as Steel and EverParse against the latest F* compiler build [.github/workflows/check-world.yml:1-29](), [.github/workflows/check-friends.yml:1-216]().

### Sources:
- [.github/workflows/ci.yml:1-30]()
- [.github/workflows/check-world.yml:1-29]()
- [.github/workflows/check-friends.yml:1-216]()

---

## 2. Cross-Platform Binary Packaging

F* produces standalone binary packages for Linux, macOS, and Windows via dedicated build workflows. These workflows compile the compiler, package standard library files, bundle dependencies like KaRaMeL (`krml`), and run smoke tests on binary artifacts [.github/workflows/build-linux.yml:1-111](), [.github/workflows/build-macos.yml:1-96](), [.github/workflows/build-windows.yml:1-189]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        L["build-linux.yml"]
        M["build-macos.yml"]
        W["build-windows.yml"]
        S["build-src.yml"]
    end

    L -->|"gmake package"| P1["package-linux-*"]
    M -->|"gmake package"| P2["package-mac-*"]
    S -->|"source tarball"| W
    W -->|"make package"| P3["package-win"]

    classDef default fill:none,stroke:none;
```
*Diagram 2: Binary Packaging Pipeline Mapping Workflows to Artifacts.*
Sources: [.github/workflows/build-linux.yml:1-77](), [.github/workflows/build-macos.yml:1-67](), [.github/workflows/build-windows.yml:1-156]()

Each platform workflow handles OS-specific constraints:
- **Linux**: Built on `ubuntu-22.04` and ARM runners using OCaml 5.3.0 via `ocaml/setup-ocaml` [.github/workflows/build-linux.yml:1-40]().
- **macOS**: Targets Intel and Apple Silicon (`macos-14`, `macos-15-intel`) using `brew` to install core utilities and OPAM dependencies [.github/workflows/build-macos.yml:1-36]().
- **Windows**: Relies on a Cygwin/MinGW environment, unpacking a Linux-generated source package, resolving OPAM dependencies, locating `libgmp-10.dll` via `ldd`, and archiving via PowerShell [.github/workflows/build-windows.yml:1-189]().

### Sources:
- [.github/workflows/build-linux.yml:1-111]()
- [.github/workflows/build-macos.yml:1-96]()
- [.github/workflows/build-windows.yml:1-189]()

---

## 3. Release Publication and Versioning

Releases are managed by `.github/workflows/release.yml`, which supports manual triggers (`workflow_dispatch`) with parameters for dry runs and target commit SHAs [.github/workflows/release.yml:1-26]().

```mermaid
graph TD
    A["workflow_dispatch"] --> B["pre check"]
    B --> C["version.txt check"]
    C --> D["build-all.yml"]
    D --> E["Download Artifacts"]
    E --> F["Rename with Version Tag"]
    F --> G{"DRY_RUN"}
    G -->|False| H["git tag -a & push"]
    G -->|False| I["gh release create"]
    G -->|True| J["Skip Publish"]

    classDef default fill:none,stroke:none;
```
*Diagram 3: Release Publication Flow.*
Sources: [.github/workflows/release.yml:1-107]()

The release process reads the version string from `version.txt`, validates that the git tag does not already exist, downloads built artifacts across all runner jobs, renames them to include the version prefix (`v$(cat version.txt)`), pushes an annotated Git tag, and invokes `gh release create` to publish assets [.github/workflows/release.yml:43-107]().

### Sources:
- [.github/workflows/release.yml:1-107]()

---

## 4. Containerization and Nix Environments

F* provides reproducible development environments and container bases via Nix flakes and Dockerfiles.

### Nix Integration
The root `flake.nix` defines a Nix flake with an OCaml 5.3.0 toolchain, Z3 solver bindings, and KaRaMeL integration [flake.nix:1-96](). The derivation defined in `.nix/fstar.nix` handles `buildDunePackage`, setting up shell completions, patch shebangs, and test phases [.nix/fstar.nix:1-135]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        F["flake.nix"]
        N["fstar.nix"]
        Z["z3.nix"]
    end

    F -->|"callPackage"| N
    F -->|"callPackage"| Z
    N -->|"buildDunePackage"| OUT["fstar derivation"]

    classDef default fill:none,stroke:none;
```
*Diagram 4: Nix Flake and Derivation Structure.*
Sources: [flake.nix:1-96](), [.nix/fstar.nix:1-32]()

### Docker Base Images
The base image Dockerfile (`.docker/base.Dockerfile`) establishes a pre-configured Ubuntu 22.04 environment with OPAM, Z3 version management scripts (`bin/get_fstar_z3.sh`), .NET SDK, and OCaml libraries to accelerate CI and nightly container builds [.docker/base.Dockerfile:1-101]().

### Sources:
- [flake.nix:1-96]()
- [.nix/fstar.nix:1-135]()
- [.docker/base.Dockerfile:1-101]()

---

# Page: Legacy contrib and Interop Code

# Legacy contrib and Interop Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/before_install.sh](.ci/before_install.sh)
- [.ci/corecryptotest_reduce_keysize.sh](.ci/corecryptotest_reduce_keysize.sh)
- [.ci/fsdoc.sh](.ci/fsdoc.sh)
- [.ci/script.sh](.ci/script.sh)
- [contrib/CoreCrypto/fst/CoreCrypto.fst](contrib/CoreCrypto/fst/CoreCrypto.fst)
- [contrib/CoreCrypto/fst/DHDB.fst](contrib/CoreCrypto/fst/DHDB.fst)
- [contrib/CoreCrypto/ml/.gitignore](contrib/CoreCrypto/ml/.gitignore)
- [contrib/CoreCrypto/ml/CoreCrypto.ml](contrib/CoreCrypto/ml/CoreCrypto.ml)
- [contrib/CoreCrypto/ml/CoreCrypto.mli](contrib/CoreCrypto/ml/CoreCrypto.mli)
- [contrib/CoreCrypto/ml/Makefile](contrib/CoreCrypto/ml/Makefile)
- [contrib/CoreCrypto/ml/Tests.ml](contrib/CoreCrypto/ml/Tests.ml)
- [contrib/CoreCrypto/ml/openssl_stub.c](contrib/CoreCrypto/ml/openssl_stub.c)
- [contrib/Platform/ml/Makefile](contrib/Platform/ml/Makefile)
- [contrib/Platform/ml/Tests.ml](contrib/Platform/ml/Tests.ml)
- [contrib/Platform/ml/platform.ml](contrib/Platform/ml/platform.ml)

</details>



## Purpose and Scope

The `contrib/` subtree and associated auxiliary directories in the F* repository house legacy modules, foreign function interface (FFI) bindings, platform-specific libraries, and integration tests that historically supported higher-level verified projects (such as transport layer security implementations and cryptographic libraries). While newer components leverage modernized compilation paths like Karamel and Custard, the `contrib/` tree remains essential for running legacy OCaml-extracted applications, validating external C cryptographic routines against OpenSSL, and maintaining compatibility utilities.

This page documents the internal architecture of the `contrib/` directory—specifically focusing on the `CoreCrypto` OpenSSL bindings, the `Platform` networking and byte-manipulation modules, and their test harnesses.

---

## 1. The `contrib/` Directory Architecture

The `contrib/` tree is divided into sub-components providing core cryptographic signatures, concrete OCaml implementations, low-level C stubs, and network abstractions. 

```mermaid
graph TD
    CoreCryptoFst["contrib/CoreCrypto/fst/CoreCrypto.fst"] --> CoreCryptoMl["contrib/CoreCrypto/ml/CoreCrypto.ml"]
    CoreCryptoMl --> OpenSSLStub["contrib/CoreCrypto/ml/openssl_stub.c"]
    PlatformMl["contrib/Platform/ml/platform.ml"] --> CoreCryptoMl
    PlatformTests["contrib/Platform/ml/Tests.ml"] --> PlatformMl
    CoreCryptoTests["contrib/CoreCrypto/ml/Tests.ml"] --> CoreCryptoMl
```

*Sources:* `contrib/CoreCrypto/fst/CoreCrypto.fst`, `contrib/CoreCrypto/ml/CoreCrypto.ml`, `contrib/CoreCrypto/ml/openssl_stub.c`, `contrib/Platform/ml/platform.ml`, `contrib/CoreCrypto/ml/Tests.ml`, `contrib/Platform/ml/Tests.ml`

---

## 2. CoreCrypto and OpenSSL Integration

The `CoreCrypto` component bridges verified F* specifications with native cryptographic primitives provided by OpenSSL's `libcrypto`.

### F* Specifications (`CoreCrypto.fst`)
`contrib/CoreCrypto/fst/CoreCrypto.fst` declares abstract types and unpure effectful operations (`EXT`) for hashing, symmetric ciphers, authenticated encryption with associated data (AEAD), and asymmetric cryptography [contrib/CoreCrypto/fst/CoreCrypto.fst:21-218](). For example, cryptographic hashing and HMAC are declared using assume values:

```fstar
assume val hash : alg:hash_alg -> bytes -> Tot (h:bytes{length h = hashSize alg})
assume val hmac : alg:hash_alg -> bytes -> bytes -> Tot (h:bytes{length h = hashSize alg})
```
*Sources:* `contrib/CoreCrypto/fst/CoreCrypto.fst`

### OCaml Implementation and C Stubs
The specification is implemented on the OCaml side by `contrib/CoreCrypto/ml/CoreCrypto.ml`, which interfaces directly with compiled C primitives defined in `contrib/CoreCrypto/ml/openssl_stub.c`. 

```mermaid
sequenceDiagram
    participant FStar as CoreCrypto.fst
    participant OCaml as CoreCrypto.ml
    participant CStub as openssl_stub.c
    participant OpenSSL as libcrypto.a

    FStar->>OCaml: hash alg bytes
    OCaml->>CStub: ocaml_EVP_MD_CTX_new md
    CStub->>OpenSSL: EVP_DigestInit_ex()
    OpenSSL-->>CStub: ctx
    CStub-->>OCaml: md_ctx
    OCaml->>CStub: ocaml_EVP_MD_CTX_update / final
    CStub->>OpenSSL: EVP_DigestUpdate() / EVP_DigestFinal_ex()
    OpenSSL-->>CStub: digest bytes
    CStub-->>OCaml: string
    OCaml-->>FStar: bytes
```
*Sources:* `contrib/CoreCrypto/fst/CoreCrypto.fst`, `contrib/CoreCrypto/ml/CoreCrypto.ml`, `contrib/CoreCrypto/ml/openssl_stub.c`

The C stub file `contrib/CoreCrypto/ml/openssl_stub.c` wraps OpenSSL's EVP message digest and cipher interfaces into custom OCaml blocks [contrib/CoreCrypto/ml/openssl_stub.c:63-193](). Initialization and module loading are handled via `ocaml_openssl_init`:
```c
CAMLprim value ocaml_openssl_init(value unit) {
  CAMLparam1(unit);
  OPENSSL_init_crypto(OPENSSL_INIT_LOAD_CRYPTO_STRINGS | OPENSSL_INIT_ADD_ALL_CIPHERS | OPENSSL_INIT_ADD_ALL_DIGESTS, NULL);
  CONF_modules_load(NULL, "CoreCrypto", 0);
  RAND_poll();
  CAMLreturn(Val_unit);
}
```
*Sources:* `contrib/CoreCrypto/ml/openssl_stub.c`, `contrib/CoreCrypto/ml/Makefile`

---

## 3. Platform Abstractions and Networking

The `contrib/Platform/` directory provides foundational utilities for byte manipulation and TCP networking used by `CoreCrypto` and related test suites.

### Platform Modules (`platform.ml`)
`contrib/Platform/ml/platform.ml` implements:
* `Platform.Error`: Option-result monads (`optResult`) and error-handling utilities (`perror`, `unexpected`) [contrib/Platform/ml/platform.ml:1-22]().
* `Platform.Bytes`: Byte arrays, conversions (`string_of_bytes`, `bytes_of_string`, hex encoders/decoders), slicing (`split`), and bitwise `xor` operations [contrib/Platform/ml/platform.ml:26-179]().
* `Platform.Tcp`: POSIX socket wrappers supporting `listen`, `accept`, `connect`, `sock_send`, and `sock_recv` [contrib/Platform/ml/platform.ml:182-234]().

*Sources:* `contrib/Platform/ml/platform.ml`

---

## 4. Test Suites and Build Integration

Both `CoreCrypto` and `Platform` include comprehensive test suites that exercise FFI bindings against established test vectors (such as RFC 7539 for ChaCha20-Poly1305 and NIST vectors for AES-GCM).

### Test Executables
* `contrib/CoreCrypto/ml/Tests.ml` executes authenticated encryption and hashing tests against concrete byte sequences [contrib/CoreCrypto/ml/Tests.ml:13-140]().
* `contrib/Platform/ml/Tests.ml` tests TCP socket communication, client-server loopback, and byte conversions [contrib/Platform/ml/Tests.ml:1-115]().
* `contrib/CoreCrypto/ml/Makefile` automates building the OpenSSL static library (`libcrypto.a`), compiling C stubs (`openssl_stub.o`), linking `CoreCrypto.cmxa`, and running `Tests.exe` [contrib/CoreCrypto/ml/Makefile:53-96]().

*Sources:* `contrib/CoreCrypto/ml/Tests.ml`, `contrib/Platform/ml/Tests.ml`, `contrib/CoreCrypto/ml/Makefile`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [Makefile](Makefile)
- [doc/ref/cherry.md](doc/ref/cherry.md)
- [doc/ref/custard.md](doc/ref/custard.md)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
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
- [src/custard/FStarC.Custard.Builtins.fst](src/custard/FStarC.Custard.Builtins.fst)
- [src/custard/FStarC.Custard.Cherry.fst](src/custard/FStarC.Custard.Cherry.fst)
- [src/custard/FStarC.Custard.Driver.fst](src/custard/FStarC.Custard.Driver.fst)
- [src/custard/FStarC.Custard.Extract.fst](src/custard/FStarC.Custard.Extract.fst)
- [src/custard/FStarC.Custard.Mono.fst](src/custard/FStarC.Custard.Mono.fst)
- [src/custard/FStarC.Custard.Mono.fsti](src/custard/FStarC.Custard.Mono.fsti)
- [src/custard/FStarC.Custard.PrintC.fst](src/custard/FStarC.Custard.PrintC.fst)
- [src/custard/FStarC.Custard.PrintKrml.fst](src/custard/FStarC.Custard.PrintKrml.fst)
- [src/custard/FStarC.Custard.PrintOCaml.fst](src/custard/FStarC.Custard.PrintOCaml.fst)
- [src/custard/FStarC.Custard.Simplify.fst](src/custard/FStarC.Custard.Simplify.fst)
- [src/custard/FStarC.Custard.Syntax.fst](src/custard/FStarC.Custard.Syntax.fst)
- [src/custard/FStarC.Custard.Syntax.fsti](src/custard/FStarC.Custard.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Syntax.fst](src/syntax/FStarC.Syntax.Syntax.fst)
- [src/syntax/FStarC.Syntax.Syntax.fsti](src/syntax/FStarC.Syntax.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Util.fst](src/syntax/FStarC.Syntax.Util.fst)
- [src/syntax/FStarC.Syntax.Util.fsti](src/syntax/FStarC.Syntax.Util.fsti)
- [src/syntax/FStarC.Syntax.VisitM.fst](src/syntax/FStarC.Syntax.VisitM.fst)
- [src/typechecker/FStarC.TypeChecker.Core.fst](src/typechecker/FStarC.TypeChecker.Core.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fst](src/typechecker/FStarC.TypeChecker.Env.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fsti](src/typechecker/FStarC.TypeChecker.Env.fsti)
- [src/typechecker/FStarC.TypeChecker.NBE.fst](src/typechecker/FStarC.TypeChecker.NBE.fst)
- [src/typechecker/FStarC.TypeChecker.Normalize.fst](src/typechecker/FStarC.TypeChecker.Normalize.fst)
- [src/typechecker/FStarC.TypeChecker.Rel.fst](src/typechecker/FStarC.TypeChecker.Rel.fst)
- [src/typechecker/FStarC.TypeChecker.TcTerm.fst](src/typechecker/FStarC.TypeChecker.TcTerm.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fst](src/typechecker/FStarC.TypeChecker.Util.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fsti](src/typechecker/FStarC.TypeChecker.Util.fsti)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [tests/bug-reports/closed/BugRecordPoly.fst](tests/bug-reports/closed/BugRecordPoly.fst)
- [tests/custard/CherryEdge.fst](tests/custard/CherryEdge.fst)
- [tests/custard/CherryGuards.fst](tests/custard/CherryGuards.fst)
- [tests/custard/CherryInt.fst](tests/custard/CherryInt.fst)
- [tests/custard/CherryString.fst](tests/custard/CherryString.fst)
- [tests/custard/Makefile](tests/custard/Makefile)
- [tests/custard/pulse/ArrInit.fst](tests/custard/pulse/ArrInit.fst)
- [tests/custard/pulse/Makefile](tests/custard/pulse/Makefile)
- [ulib/c/cherry.c](ulib/c/cherry.c)
- [ulib/c/cherry.h](ulib/c/cherry.h)
- [ulib/fstar.include](ulib/fstar.include)

</details>



## Purpose and Scope

This page provides definitions, architectural contexts, and precise code pointers for codebase-specific terms, jargon, acronyms, and subsystem names across the F* compiler (`FStarC`), its standard library (`ulib`), the Pulse concurrent separation logic DSL (`pulse`), and the Custard/Cherry code generation subsystem (`src/custard/`). 

---

## Compiler Infrastructure and Bootstrap

### stage0, stage1, stage2, stage3
* **Definition:** F*'s multi-stage self-hosting bootstrap pipeline. F* is written in F* and compiled by itself. 
* **Implementation & Flow:**
  - `stage0`: A pre-built, trusted external F* compiler binary (`stage0/out/bin/fstar.exe`) used as the bootstrap root `[Makefile:68]`.
  - `stage1`: Built by extracting and compiling compiler sources using `stage0` (`stage1/dune/_build/default/fstarc-full/fstarc1_full.exe`) `[Makefile:79]`.
  - `stage2`: Built using `stage1` to compile the compiler sources again, verifying self-hosting correctness (`stage2/dune/_build/default/fstarc-full/fstarc2_full.exe`) `[Makefile:81]`.
  - `stage3`: Stage 2 extended with the Pulse subsystem (`stage3/dune/_build/default/fstarc-full/fstarc3_full.exe`) `[Makefile:84]`.
* **Sources:** `Makefile:67-88`, `mk/stage.mk`

### Checked File and Link Unit (`.cui`)
* **Definition:** Serialized binary cache files storing typechecked module interfaces (`.cui`), implementations (`.checked`), and dependency hashes.
* **Implementation & Flow:** When a module `.fst` is typechecked, F* emits a checked file via `FStarC.CheckedFiles` (`[doc/ref/custard.md:72]()`). Subsequent compilation passes load these files via `load_module_from_cache` to bypass re-verification of unchanged dependencies.
* **Sources:** `src/fstar/FStarC.CheckedFiles.fsti`, `doc/ref/custard.md:71-74`

### fly-deps
* **Definition:** Fast, lightweight dependency analysis mode used by the interactive IDE protocol (`src/interactive`) to compute module dependency graphs on the fly without running full batch typechecking.
* **Sources:** `src/parser/FStarC.Parser.Dep.fst`, `src/interactive/`

### Z3 Hints
* **Definition:** Replay records (`.hints`) generated during SMT solver interaction that record successful instantiations and term alignments, enabling deterministic SMT query replay across compiler runs without re-searching proofs.
* **Sources:** `src/smtencoding/`, `src/typechecker/`

---

## Typechecking, Unification, and Normalization

### uvar (Unification Variable)
* **Definition:** A metavariable (`ctx_uvar`) representing an unknown term or type (`Tm_uvar`) that the typechecker infers via subtyping and unification constraints `[src/typechecker/FStarC.TypeChecker.Rel.fst:103-106]()`.
* **Implementation & Flow:** Uvars are managed via unionfind (`FStarC.Syntax.Unionfind`) `[src/typechecker/FStarC.TypeChecker.Rel.fst:54]`. When unification succeeds, the uvar is bound in the unionfind graph. Unconstrained uvars trigger `Error_UnconstrainedUnificationVar` diagnostics `[src/typechecker/FStarC.TypeChecker.Util.fst:94-105]()`.
* **Sources:** `src/syntax/FStarC.Syntax.Syntax.fst`, `src/typechecker/FStarC.TypeChecker.Rel.fst:103-128`

### Worklist
* **Definition:** A queue or set of deferred typing/subtyping obligations (`prob`) or extraction tasks managed during typechecking or whole-program extraction `[src/typechecker/FStarC.TypeChecker.Common.fst]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Rel.fst`, `src/custard/FStarC.Custard.Extract.fst`

### Guard (`guard_t`)
* **Definition:** A record (`guard_t`) accumulated during typechecking that encapsulates deferred subtyping constraints, SMT verification conditions (`imps`), and pattern-matching exhaustiveness obligations `[src/typechecker/FStarC.TypeChecker.Common.fst]()`.
* **Implementation & Flow:** Guards are threaded through `TcTerm.fst` computations and discharged at binder boundaries via `close_guard_implicits` `[src/typechecker/FStarC.TypeChecker.Util.fst:74-92]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Common.fst`, `src/typechecker/FStarC.TypeChecker.Util.fst:74-92`

### NBE (Normalization by Evaluation) and KN Machine
* **Definition:** Semantic normalization engines for F* terms. NBE evaluates terms by interpreting them into an OCaml semantic domain, while the **KN machine** (Krivine normalizer) is an explicit abstract machine (`FStarC.TypeChecker.Normalize`) that performs weak head normal form (WHNF) and strong normalization reductions on syntactic terms.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Normalize.fst`, `src/custard/FStarC.Custard.Extract.fst:92-105`

### Squash (`Prims.squash`)
* **Definition:** A proof-irrelevance type constructor (`squash p`) that encapsulates a proposition `p` into a computation-irrelevant type, erasing its runtime witness `[src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81]()`.
* **Implementation & Flow:** Syntactically recognized via `is_squash_typ` to avoid expensive whnf unfolding during typechecking `[src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81`, `src/syntax/FStarC.Syntax.Util.fst`

### Dv / Tot / GTot
* **Definition:** F*'s core computational effect hierarchy:
  - `Tot` (Total): Pure, terminating computations.
  - `GTot` (Ghost Total): Total computations whose witness is restricted to compile-time ghost contexts.
  - `Dv` (Divergence): Computations permitted to diverge (non-terminating).
* **Sources:** `src/syntax/FStarC.Syntax.Syntax.fst`, `ulib/Prims.fst`

---

## Extraction and Code Generation

### Custard
* **Definition:** F*'s whole-program, demand-driven, monomorphizing extraction pipeline (`src/custard/`) `[doc/ref/custard.md:1-3]()`.
* **Implementation & Flow:** Starting from user-specified entrypoints (`FStarC.Custard.Driver`), Custard computes dependencies on demand (`FStarC.Custard.Loader`), monomorphizes type classes and polymorphic functions (`FStarC.Custard.Extract`), analyzes representations (`FStarC.Custard.Repr`), simplifies via ANF (`FStarC.Custard.Simplify`), and emits Karamel AST, OCaml, or C code `[doc/ref/custard.md:88-109]`.
* **Sources:** `src/custard/`, `doc/ref/custard.md`

### Cherry
* **Definition:** An extension of Custard providing reference-counted types and a direct-to-C11 compilation backend without requiring an OCaml runtime (`ulib/c/cherry.c`, `doc/ref/cherry.h`) `[doc/ref/cherry.md:1-4]()`.
* **Implementation & Flow:** Cherry performs borrow inference (`borrow inference` pass), inserts reference-counting operations (`cherry_inc`, `cherry_dec`), and handles thread-safe atomic reference counts using Lean-inspired single-threaded/multi-threaded sign bit encoding `[doc/ref/cherry.md:16-25]`.
* **Sources:** `ulib/c/cherry.c`, `ulib/c/cherry.h`, `doc/ref/cherry.md`

### Plugin
* **Definition:** Native OCaml dynamic library modules compiled from F* code and loaded into the compiler (`--load`) to execute user-defined metaprograms and tactics at compile time.
* **Sources:** `src/tactics/`, `Makefile`

### Splice (`%splice[...]`)
* **Definition:** A metaprogramming syntactic construct that executes a tactic or quotation returning an F* syntax tree and splices the resulting AST directly into the compilation stream.
* **Sources:** `src/syntax/`, `src/tactics/`

---

## Pulse Subsystem

### slprop (Separation Logic Proposition)
* **Definition:** Separation logic assertions (`slprop`) in Pulse that describe heap resource ownership, points-to relations, pure constraints (`Pure`), existential quantifiers (`Exists`), and separating conjunctions (`*`) `[pulse/src/checker/Pulse.Checker.Prover.fst:45-51]()`.
* **Sources:** `pulse/src/checker/Pulse.Checker.Prover.fst`, `pulse/src/syntax/Pulse.Syntax.Base.fst`

### PCM (Partial Commutative Monoid)
* **Definition:** The algebraic structure underlying fractional permissions, ghost resources, and shared invariants in Pulse's separation logic memory model.
* **Sources:** `pulse/src/`

### Post Hint
* **Definition:** A heuristic mechanism in the Pulse checker that records postcondition templates to guide branch joining, entailment proofs, and automatic frame inference during st_term verification.
* **Sources:** `pulse/src/checker/`

---

## Architectural Mapping

The following diagram illustrates how natural language domain concepts map to core code entities across the F* compiler repository.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Stage["Compiler Bootstrap Stages"]
        NL_Extraction["Whole-Program Extraction"]
        NL_RefCounts["Reference Counting & C Backend"]
        NL_Types["Unification & Subtyping"]
        NL_SepLogic["Separation Logic Assertions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Makefile["Makefile & mk/stage.mk"]
        CE_Custard["FStarC.Custard.Extract.fst"]
        CE_Cherry["ulib/c/cherry.c & Cherry.fst"]
        CE_Rel["FStarC.TypeChecker.Rel.fst"]
        CE_PulseProver["Pulse.Checker.Prover.fst"]
    end

    NL_Stage -->|"implemented in"| CE_Makefile
    NL_Extraction -->|"drives worklist in"| CE_Custard
    NL_RefCounts -->|"emits runtime in"| CE_Cherry
    NL_Types -->|"solves uvars in"| CE_Rel
    NL_SepLogic -->|"inspects slprops in"| CE_PulseProver
```
*Sources: `Makefile`, `src/custard/FStarC.Custard.Extract.fst`, `ulib/c/cherry.c`, `src/typechecker/FStarC.TypeChecker.Rel.fst`, `pulse/src/checker/Pulse.Checker.Prover.fst`*

---

### Verification and Checker Subsystems

```mermaid
graph TD
    subgraph VerificationConcepts["Verification Concepts"]
        V_Guard["Guard (Deferred Constraints)"]
        V_NBE["Normalization by Evaluation / KN"]
        V_Squash["Squash / Proof Irrelevance"]
        V_Checked["Link Unit / Checked File (.cui)"]
    end

    subgraph CompilerModules["Compiler Modules"]
        CM_Common["FStarC.TypeChecker.Common.fst"]
        CM_Norm["FStarC.TypeChecker.Normalize.fst"]
        CM_TcTerm["FStarC.TypeChecker.TcTerm.fst"]
        CM_Cache["FStarC.CheckedFiles.fsti"]
    end

    V_Guard -->|"accumulated in"| CM_Common
    V_NBE -->|"computed by"| CM_Norm
    V_Squash -->|"checked in"| CM_TcTerm
    V_Checked -->|"serialized in"| CM_Cache
```
*Sources: `src/typechecker/FStarC.TypeChecker.Common.fst`, `src/typechecker/FStarC.TypeChecker.Normalize.fst`, `src/typechecker/FStarC.TypeChecker.TcTerm.fst`, `src/fstar/FStarC.CheckedFiles.fsti`*
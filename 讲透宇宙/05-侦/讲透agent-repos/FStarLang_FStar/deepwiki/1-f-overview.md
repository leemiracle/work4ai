<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 1 F* Overview · fetched 2026-11-19 -->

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


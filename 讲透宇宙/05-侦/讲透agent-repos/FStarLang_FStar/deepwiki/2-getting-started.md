<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 2 Getting Started · fetched 2026-11-19 -->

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


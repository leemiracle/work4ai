<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 6 Build and Development · fetched 2026-11-19 -->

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


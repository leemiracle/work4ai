<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 8 Development, Examples, and Testing · fetched 2026-11-19 -->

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


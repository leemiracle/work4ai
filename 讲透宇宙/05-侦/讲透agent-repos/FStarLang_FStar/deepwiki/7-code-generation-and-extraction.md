<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 7 Code Generation and Extraction · fetched 2026-11-19 -->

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


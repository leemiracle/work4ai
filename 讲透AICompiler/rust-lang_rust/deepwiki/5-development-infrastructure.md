<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 5 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap.example.toml](bootstrap.example.toml)
- [src/bootstrap/src/core/build_steps/check.rs](src/bootstrap/src/core/build_steps/check.rs)
- [src/bootstrap/src/core/build_steps/clippy.rs](src/bootstrap/src/core/build_steps/clippy.rs)
- [src/bootstrap/src/core/build_steps/compile.rs](src/bootstrap/src/core/build_steps/compile.rs)
- [src/bootstrap/src/core/build_steps/dist.rs](src/bootstrap/src/core/build_steps/dist.rs)
- [src/bootstrap/src/core/build_steps/doc.rs](src/bootstrap/src/core/build_steps/doc.rs)
- [src/bootstrap/src/core/build_steps/format.rs](src/bootstrap/src/core/build_steps/format.rs)
- [src/bootstrap/src/core/build_steps/gcc.rs](src/bootstrap/src/core/build_steps/gcc.rs)
- [src/bootstrap/src/core/build_steps/install.rs](src/bootstrap/src/core/build_steps/install.rs)
- [src/bootstrap/src/core/build_steps/llvm.rs](src/bootstrap/src/core/build_steps/llvm.rs)
- [src/bootstrap/src/core/build_steps/test.rs](src/bootstrap/src/core/build_steps/test.rs)
- [src/bootstrap/src/core/build_steps/test/failed_tests.rs](src/bootstrap/src/core/build_steps/test/failed_tests.rs)
- [src/bootstrap/src/core/build_steps/tool.rs](src/bootstrap/src/core/build_steps/tool.rs)
- [src/bootstrap/src/core/builder/cargo.rs](src/bootstrap/src/core/builder/cargo.rs)
- [src/bootstrap/src/core/builder/mod.rs](src/bootstrap/src/core/builder/mod.rs)
- [src/bootstrap/src/core/builder/tests.rs](src/bootstrap/src/core/builder/tests.rs)
- [src/bootstrap/src/core/config/config.rs](src/bootstrap/src/core/config/config.rs)
- [src/bootstrap/src/core/config/macros.rs](src/bootstrap/src/core/config/macros.rs)
- [src/bootstrap/src/core/config/mod.rs](src/bootstrap/src/core/config/mod.rs)
- [src/bootstrap/src/core/config/tests.rs](src/bootstrap/src/core/config/tests.rs)
- [src/bootstrap/src/core/config/toml/build.rs](src/bootstrap/src/core/config/toml/build.rs)
- [src/bootstrap/src/core/config/toml/dist.rs](src/bootstrap/src/core/config/toml/dist.rs)
- [src/bootstrap/src/core/config/toml/gcc.rs](src/bootstrap/src/core/config/toml/gcc.rs)
- [src/bootstrap/src/core/config/toml/install.rs](src/bootstrap/src/core/config/toml/install.rs)
- [src/bootstrap/src/core/config/toml/llvm.rs](src/bootstrap/src/core/config/toml/llvm.rs)
- [src/bootstrap/src/core/config/toml/mod.rs](src/bootstrap/src/core/config/toml/mod.rs)
- [src/bootstrap/src/core/config/toml/pgo.rs](src/bootstrap/src/core/config/toml/pgo.rs)
- [src/bootstrap/src/core/config/toml/rust.rs](src/bootstrap/src/core/config/toml/rust.rs)
- [src/bootstrap/src/core/config/toml/target.rs](src/bootstrap/src/core/config/toml/target.rs)
- [src/bootstrap/src/core/download.rs](src/bootstrap/src/core/download.rs)
- [src/bootstrap/src/lib.rs](src/bootstrap/src/lib.rs)
- [src/bootstrap/src/utils/build_stamp.rs](src/bootstrap/src/utils/build_stamp.rs)
- [src/bootstrap/src/utils/change_tracker.rs](src/bootstrap/src/utils/change_tracker.rs)
- [src/bootstrap/src/utils/exec.rs](src/bootstrap/src/utils/exec.rs)
- [src/bootstrap/src/utils/helpers.rs](src/bootstrap/src/utils/helpers.rs)
- [src/bootstrap/src/utils/helpers/tests.rs](src/bootstrap/src/utils/helpers/tests.rs)
- [src/bootstrap/src/utils/render_tests.rs](src/bootstrap/src/utils/render_tests.rs)

</details>



This document covers the tooling, systems, and automation that support the development, building, testing, checking, and release of the Rust compiler, standard library, and associated tools. This infrastructure enables contributors to build Rust from source, run comprehensive test suites, generate documentation, and manage releases.

For information about the compilation pipeline itself, see [Compilation Pipeline](#2). For details about the standard library structure, see [Standard Library](#4). This page focuses on the *infrastructure* supporting development rather than core compiler or library code.

## Overview

The Rust development infrastructure consists of several major subsystems supporting building, testing, documenting, checking, and releasing the Rust project:

- **Bootstrap Build System**: Controls multi-stage compilation and orchestration of build steps through `x.py` [src/bootstrap/src/lib.rs:1-26]().
- **Documentation Generation (Rustdoc)**: Produces user-facing API documentation in HTML and JSON formats.
- **Testing Infrastructure**: Runs compiler and tool tests via `compiletest` [src/tools/compiletest]() and related harness tools [src/bootstrap/src/core/build_steps/test.rs:1-117]().
- **Code Quality Tools**: Enforces licensing, style, and lint rules across the codebase via `tidy` [src/bootstrap/src/core/build_steps/test.rs:73-141]().
- **CI/CD and Repository Automation**: Automates builds, testing, and triaging on GitHub Actions [.github/workflows/ci.yml:1-50]() using `citool` [src/ci/citool/src/main.rs]() and `jobs.yml` definitions [src/ci/github-actions/jobs.yml:1-50]().
- **Release and Distribution**: Packs and publishes Rust artifacts with proper versioning and manifests [src/bootstrap/src/core/build_steps/dist.rs:1-100]().
- **Compiler Developer Documentation**: Maintains development guides and books under `src/doc`.

## System Architecture

The following diagrams illustrate how the various infrastructure components interact, bridging natural language concepts to explicit code entities, structs, and modules present in the codebase.

### Diagram 1: Bootstrap and Build System Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["Bootstrap Build System"]
        N2["Configuration Management"]
        N3["Build Steps Execution"]
    end
    subgraph "CodeEntitySpace"
        XPY["bootstrap.py\n[src/bootstrap/bootstrap.py]"]
        CONFIG["Config struct\n[src/bootstrap/src/core/config/config.rs:80-172]"]
        BUILDER["Builder struct\n[src/bootstrap/src/core/builder/mod.rs:45-82]"]
        STEP["Step trait\n[src/bootstrap/src/core/builder/mod.rs:113-127]"]
        CMDSTEP["CommandLineStep trait\n[src/bootstrap/src/core/builder/mod.rs:147-160]"]
    end
    N1 --> XPY
    N2 --> CONFIG
    N3 --> BUILDER
    BUILDER --> STEP
    BUILDER --> CMDSTEP
```
Sources: [src/bootstrap/bootstrap.py:1-50](), [src/bootstrap/src/core/config/config.rs:80-172](), [src/bootstrap/src/core/builder/mod.rs:45-160]()

### Diagram 2: Testing, Documentation, and Quality Infrastructure Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["Testing Infrastructure"]
        N2["Documentation Generation"]
        N3["Code Quality Tools"]
    end
    subgraph "CodeEntitySpace"
        COMPILETEST["compiletest harness\n[src/tools/compiletest]"]
        TESTBUILD["Test build steps\n[src/bootstrap/src/core/build_steps/test.rs:1-141]"]
        RUSTBOOK["rustbook tool\n[src/bootstrap/src/core/build_steps/doc.rs:145-192]"]
        TIDY["tidy tool\n[src/tools/tidy]"]
        TOOLBUILD["ToolBuild struct\n[src/bootstrap/src/core/build_steps/tool.rs:43-58]"]
    end
    N1 --> COMPILETEST
    N1 --> TESTBUILD
    N2 --> RUSTBOOK
    N3 --> TIDY
    N3 --> TOOLBUILD
```
Sources: [src/bootstrap/src/core/build_steps/test.rs:1-141](), [src/bootstrap/src/core/build_steps/doc.rs:145-192](), [src/bootstrap/src/core/build_steps/tool.rs:43-58]()

---

## 5.1. Bootstrap Build System

The bootstrap build system orchestrates multi-stage compilation of the Rust compiler, standard library, and tools. Implemented in Rust under `src/bootstrap`, it is driven by the Python wrapper script `x.py` (`src/bootstrap/bootstrap.py`) which processes command-line arguments, environment variables, and configuration files such as `bootstrap.toml` or `config.toml`.

At the core of bootstrap is the `Config` struct which consolidates configuration settings into a unified representation controlling the build process [src/bootstrap/src/core/config/config.rs:80-172](). The `Builder` struct manages incremental build execution and caching via the `Step` and `CommandLineStep` traits [src/bootstrap/src/core/builder/mod.rs:113-160](). Bootstrap coordinates a three-stage build process (Stage 0 using a prebuilt compiler, Stage 1 building std/rustc, and Stage 2 producing the final compiler build), as well as native dependency compilation like LLVM [src/bootstrap/src/core/build_steps/llvm.rs:1-100]().

For details, see [Bootstrap Build System](#5.1).

Sources:  
[src/bootstrap/src/core/config/config.rs:80-172](), [src/bootstrap/src/core/builder/mod.rs:113-160](), [src/bootstrap/src/lib.rs:1-26](), [src/bootstrap/bootstrap.py:1-50]()

---

## 5.2. Documentation Generation (Rustdoc)

Rustdoc is the official Rust API documentation generator, producing user-friendly HTML and machine-readable JSON outputs from the compiler's High-level Intermediate Representation (HIR).

Key architectural components include clean IR transformation from HIR, HTML and JSON rendering backends, front-end assets (`search.js`, `rustdoc.css`), search index construction, doctest collection and execution, intra-doc link resolution, and mdbook/rustbook wrappers [src/bootstrap/src/core/build_steps/doc.rs:145-192](). Bootstrap schedules documentation builds through `x.py doc` or distribution steps [src/bootstrap/src/core/build_steps/dist.rs:90-180]().

For details, see [Documentation Generation (Rustdoc)](#5.2).

Sources:  
[src/bootstrap/src/core/build_steps/dist.rs:90-180](), [src/bootstrap/src/core/build_steps/doc.rs:145-192]()

---

## 5.3. Testing Infrastructure

Rust’s testing infrastructure centers around the `compiletest` harness located in `src/tools/compiletest`. It supports diverse test modes—including UI, debuginfo, run-make, codegen, MIR-opt, coverage, and rustdoc tests—to validate compiler behavior.

Within bootstrap, test steps such as `CrateBootstrap` run internal tool tests, and `Linkcheck` validates documentation links [src/bootstrap/src/core/build_steps/test.rs:73-170]().

For details, see [Testing Infrastructure](#5.3).

Sources:  
[src/bootstrap/src/core/build_steps/test.rs:73-170](), [src/tools/compiletest:1-50]()

---

## 5.4. Code Quality Tools

Code quality and style enforcement across the repository are handled by integrated tools such as `tidy` and `rustfmt`:

- **tidy**: Validates license headers, dependency audits, style rules, alphabetical import ordering, and error code definitions [src/bootstrap/src/core/build_steps/test.rs:73-118]().
- **rustfmt**: Enforces formatting rules defined in `rustfmt.toml`.
- **Clippy**: Provides custom lints managed via the `ToolBuild` infrastructure [src/bootstrap/src/core/build_steps/tool.rs:30-183]().

For details, see [Code Quality Tools](#5.4).

Sources:  
[src/bootstrap/src/core/build_steps/test.rs:73-118](), [src/bootstrap/src/core/build_steps/tool.rs:30-183]()

---

## 5.5. CI/CD and Repository Automation

Rust’s CI and automation pipelines run on GitHub Actions:
- **GitHub Actions workflows** (`.github/workflows/ci.yml`) define pipeline triggers, environment setup, and concurrency rules [.github/workflows/ci.yml:1-50]().
- **citool** (`src/ci/citool`) dynamically calculates job matrices based on `jobs.yml` definitions (`src/ci/github-actions/jobs.yml`) [src/ci/github-actions/jobs.yml:1-50]().
- **triagebot** (`triagebot.toml`) automates PR and issue management [triagebot.toml:1-100]().

For details, see [CI/CD and Repository Automation](#5.5).

Sources:  
[.github/workflows/ci.yml:1-50](), [src/ci/github-actions/jobs.yml:1-50](), [triagebot.toml:1-100]()

---

## 5.6. Release and Distribution

Release and distribution infrastructure packages the compiler, standard library, and documentation into tarballs and installers:
- Bootstrap `dist` steps coordinate archive creation for components like `rust-docs` and `rustc` [src/bootstrap/src/core/build_steps/dist.rs:60-195]().
- Build manifests (`build-manifest`) generate release channel indexes.
- Stage0 compiler pinning and the `bump-stage0` tool manage compiler bootstrapping baselines.

For details, see [Release and Distribution](#5.6).

Sources:  
[src/bootstrap/src/core/build_steps/dist.rs:60-195]()

---

## 5.7. Compiler Developer Documentation (rustc-dev-guide & books)

Documentation books shipped in `src/doc` cover internal and external developer guides:
- The **rustc-dev-guide** provides detailed architecture explanations, contributing guides, and CI validation checks (e.g., `sembr`).
- Additional books include the **rustc book**, **unstable book**, **rustdoc book**, and **style guide**, built using `rustbook` and verified with `linkchecker`.

For details, see [Compiler Developer Documentation (rustc-dev-guide & books)](#5.7).

Sources:  
[src/bootstrap/src/core/build_steps/test.rs:144-178]()

---


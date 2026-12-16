<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This page serves as a high-level guide for contributors to the `oh-my-pi` codebase. It outlines the monorepo layout, build systems, testing workflows, and diagnostic utilities to help onboard and support active development.

For deep technical details and practical usage, refer to the child pages:
- [Build System and CI](#13.1) — Bun build system, Cargo/Bazel integration, nix toolchains, CI/CD pipeline, release scripts, Kata Containers CI.
- [Testing Infrastructure](#13.2) — Test infra design: unit and integration tests, terminal harnesses, fixtures, issue reproduction, Rust crate tests.
- [Shared Utilities and Diagnostics](#13.3) — Core utilities and diagnostics: dirs, logger, streams, ptree/procmgr, postmortem, file locks, fetch retry, worker clients.

---

## 1. Monorepo Structure and Build System

The repository is configured as a multi-language monorepo using a workspace approach that integrates:

- **TypeScript packages** managed via **Bun** for fast builds and scripts [package.json:7-11]().
- **Rust crates** built with **Cargo** and optionally with **Bazel** (`MODULE.bazel`, `BUILD.bazel`) for cross-platform hermetic builds using configured toolchains and caching [MODULE.bazel:1-17](), [docs/natives-build-release-debugging.md:5-23]().
- Support for native bindings, multi-arch builds, and optimized release/debug configurations [docs/natives-build-release-debugging.md:36-58]().

The root workspace coordinates Bazel rules and Rust/Cargo integration. Bun scripts and workspace settings in `package.json` under `"workspaces"` control TypeScript package builds and scripts [package.json:7-11]().

### Diagram: Monorepo Build Integration
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RootConfig["Root Workspace Configuration"]
        TypeScriptBuild["TypeScript Build & Dev"]
        RustBuild["Rust Crate Build"]
        NativeAddons["Native Addon Generation"]
        CI_CD["Continuous Integration/Deployment"]
    end

    subgraph "CodeEntitySpace"
        PackageJson["package.json"]
        BunLock["bun.lock"]
        BunfigToml["bunfig.toml"]
        ModuleBazel["MODULE.bazel"]
        BuildBazel["BUILD.bazel"]
        CargoToml["Cargo.toml"]
        CargoLock["Cargo.lock"]
        RustToolchainToml["rust-toolchain.toml"]
        CiWorkflow[".github/workflows/ci.yml"]
        BazelNativesScript["scripts/bazel-natives.ts"]
        RunRsTaskScript["scripts/run-rs-task.ts"]
    end

    RootConfig --> PackageJson
    RootConfig --> ModuleBazel
    RootConfig --> CargoToml

    TypeScriptBuild --> PackageJson
    TypeScriptBuild --> BunLock
    TypeScriptBuild --> BunfigToml

    RustBuild --> CargoToml
    RustBuild --> CargoLock
    RustBuild --> RustToolchainToml
    RustBuild --> ModuleBazel
    RustBuild --> BuildBazel
    RustBuild --> RunRsTaskScript

    NativeAddons --> ModuleBazel
    NativeAddons --> BuildBazel
    NativeAddons --> BazelNativesScript
    NativeAddons --> CiWorkflow

    CI_CD --> CiWorkflow
    CI_CD --> PackageJson
    CI_CD --> ModuleBazel
    CI_CD --> CargoToml
    CI_CD --> BunLock

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [package.json:7-11](), [MODULE.bazel:1-17](), [BUILD.bazel:1-1](), [Cargo.toml:1-1](), [Cargo.lock:1-1](), [rust-toolchain.toml:1-1](), [.github/workflows/ci.yml:29-30,49-50](), [scripts/bazel-natives.ts:1-1](), [scripts/run-rs-task.ts:1-1]()

Bun manages TypeScript build/test tasks and hot-reload dev mode via scripts defined in `package.json` [package.json:69-80](). Bazel handles native crate builds with hermetic toolchains and cross-compilation support [docs/natives-build-release-debugging.md:5-23](). The `scripts/run-rs-task.ts` script orchestrates Rust-related tasks like `fmt:rs`, `lint:rs`, `check:rs`, and `test:rs`, intelligently skipping them if no Rust-affecting files have changed [scripts/run-rs-task.ts:46-85,128-147]().

For comprehensive technical details including integration with nix builds, CI/CD pipeline configuration, and Kata Containers based test runs, see [Build System and CI](#13.1).

---

## 2. Testing Infrastructure

The testing framework spans both TypeScript and Rust ecosystems:

- **TypeScript tests** leverage Bun's fast test runner with fixtures and harnesses for unit and integration tests [scripts/ci-test-ts.ts:1-5](). The `scripts/ci-test-ts.ts` script partitions tests into buckets (e.g., `singleton`, `ui`, `runtime`, `native`) and runs them in chunks to manage memory and execution time [scripts/ci-test-ts.ts:78-83]().
- **Rust tests** run via Cargo with `cargo nextest` for parallel execution and `cargo test --doc` for doctests [scripts/run-rs-task.ts:67-84](). Bazel rules also support Rust test execution [docs/natives-build-release-debugging.md:5-6]().
- Specialized virtual terminal harnesses simulate interactive command-line interfaces for TUI components.
- Conventions aid reproducible issue reproducers and test fixture management.

### Diagram: Test Runner Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TestOrchestration["Test Suite Orchestration"]
        TypeScriptTests["TypeScript Test Execution"]
        RustTests["Rust Test Execution"]
        CITests["CI Test Workflow"]
    end

    subgraph "CodeEntitySpace"
        CiTestTsScript["scripts/ci-test-ts.ts"]
        RunRsTaskScript["scripts/run-rs-task.ts"]
        CiWorkflowYaml[".github/workflows/ci.yml"]
        PackageJsonScripts["package.json"]
        CargoToml["Cargo.toml"]
        NextestToml[".config/nextest.toml"]
    end

    TestOrchestration --> CiTestTsScript
    TestOrchestration --> RunRsTaskScript

    TypeScriptTests --> CiTestTsScript
    TypeScriptTests --> PackageJsonScripts

    RustTests --> RunRsTaskScript
    RustTests --> CargoToml
    RustTests --> NextestToml

    CITests --> CiWorkflowYaml
    CITests --> CiTestTsScript
    CITests --> RunRsTaskScript

    CiWorkflowYaml -- triggers --> CiTestTsScript
    CiWorkflowYaml -- triggers --> RunRsTaskScript

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [scripts/ci-test-ts.ts:1-1](), [scripts/run-rs-task.ts:1-1](), [.github/workflows/ci.yml:1-1](), [Cargo.toml:1-1](), [.config/nextest.toml:1-1]()

The test pipelines include special scripts for selective running, workspace filtering, smoke tests, and native interop tests. They combine TypeScript and Rust coverage seamlessly. The `OMP_TEST_TIMEOUT` environment variable can be used to set a per-test wall-clock ceiling for TypeScript tests [scripts/ci-test-ts.ts:87-92]().

For detailed design of test harnesses, running suites, reuse of fixtures, and Rust test crate usage, see [Testing Infrastructure](#13.2).

---

## 3. Shared Utilities and Diagnostics

The codebase provides a suite of foundational utilities and diagnostics modules that underpin development ergonomics and runtime observability:

- Directory and path utilities abstract platform nuances and workspace structure.
- Logging modules support structured logging, async stream handling, and dynamic logger levels.
- Abortable and cancellation helper utilities simplify concurrent task handling.
- Process tree and process manager (`ptree/procmgr`) enable safe process supervision and cleanup.
- File locking utilities guard against concurrent access issues.
- Fetch-retry logic gracefully handles transient network failures with backoff policies.
- Postmortem crash reporting captures diagnostic data on failures.
- Worker client infrastructure supports task parallelism and remote computation.
- Various debugging and developer tooling modules integrate with runtime diagnostics.

These utilities are primarily located in the `packages/utils/` folder and provide cross-package common dependencies [package.json:27](). The `packages/ai` package also provides a unified LLM API with features like model discovery, provider configuration, and token/cost tracking [package.json:21]().

For a comprehensive description of diagnostic tooling, utility modules, and their integration, see [Shared Utilities and Diagnostics](#13.3).

Sources: [package.json:21,27]()

---

# Summary

This high-level overview introduces key aspects of the `oh-my-pi` development environment:
- The **monorepo build system** combining Bun, Cargo, and Bazel to deliver multiplatform, multilang workflow [package.json:7-11](), [MODULE.bazel:1-17](), [docs/natives-build-release-debugging.md:5-23]().
- The **testing infrastructure** facilitating robust cross-language test coverage and interactive harnesses [scripts/ci-test-ts.ts:1-5](), [scripts/run-rs-task.ts:67-84]().
- The **shared utility modules** enabling consistent diagnostics, concurrency handling, and developer tools [package.json:21,27]().

For hands-on contributor guidance and deep developer documentation, visit the linked child pages below:

- [Build System and CI](#13.1)
- [Testing Infrastructure](#13.2)
- [Shared Utilities and Diagnostics](#13.3)

---

Sources:
[package.json:7-11,21,27](), [MODULE.bazel:1-17](), [BUILD.bazel:1-1](), [Cargo.toml:1-1](), [Cargo.lock:1-1](), [rust-toolchain.toml:1-1](), [.github/workflows/ci.yml:1-1](), [scripts/bazel-natives.ts:1-1](), [scripts/run-rs-task.ts:1-1](), [scripts/ci-test-ts.ts:1-1](), [docs/natives-build-release-debugging.md:5-23]()

---


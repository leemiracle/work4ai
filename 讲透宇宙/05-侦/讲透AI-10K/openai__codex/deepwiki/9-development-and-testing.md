<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 9 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/scripts/archive-release-symbols-and-strip-binaries.sh](.github/scripts/archive-release-symbols-and-strip-binaries.sh)
- [.github/scripts/issue_labeler.py](.github/scripts/issue_labeler.py)
- [.github/scripts/run-bazel-ci.sh](.github/scripts/run-bazel-ci.sh)
- [.github/scripts/run-bazel-query-ci.sh](.github/scripts/run-bazel-query-ci.sh)
- [.github/scripts/run_bazel_with_buildbuddy.py](.github/scripts/run_bazel_with_buildbuddy.py)
- [.github/scripts/rusty_v8_bazel.py](.github/scripts/rusty_v8_bazel.py)
- [.github/scripts/test_run_bazel_with_buildbuddy.py](.github/scripts/test_run_bazel_with_buildbuddy.py)
- [.github/scripts/test_rusty_v8_bazel.py](.github/scripts/test_rusty_v8_bazel.py)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/blob-size-policy.yml](.github/workflows/blob-size-policy.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/issue-deduplicator.yml](.github/workflows/issue-deduplicator.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/rust-ci-full.yml](.github/workflows/rust-ci-full.yml)
- [.github/workflows/rust-ci.yml](.github/workflows/rust-ci.yml)
- [.github/workflows/rust-release-argument-comment-lint.yml](.github/workflows/rust-release-argument-comment-lint.yml)
- [.github/workflows/rust-release-windows.yml](.github/workflows/rust-release-windows.yml)
- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [.github/workflows/rusty-v8-release.yml](.github/workflows/rusty-v8-release.yml)
- [.github/workflows/sdk.yml](.github/workflows/sdk.yml)
- [.github/workflows/v8-canary.yml](.github/workflows/v8-canary.yml)
- [codex-rs/docs/bazel.md](codex-rs/docs/bazel.md)
- [justfile](justfile)
- [scripts/list-bazel-clippy-targets.sh](scripts/list-bazel-clippy-targets.sh)

</details>



This page serves as a high-level guide for developers working on the Codex codebase. It covers setup procedures, testing practices, code organization conventions, and observability frameworks, while deferring deep technical details to the child pages.

---

## 1. Development Setup and Build System

Development tasks are primarily managed through the repository root `justfile` and Bazel build targets [justfile:1-190](), [codex-rs/docs/bazel.md:1-25](). Cargo remains the source of truth for crates and features, while Bazel provides hermetic builds, toolchains, and cross-platform caching via BuildBuddy [codex-rs/docs/bazel.md:1-6,35-101](). Developers can format code, run tests, update configuration schemas, and refresh Bzlmod lockfiles using standard commands [justfile:49-51,144-145,173-174]().

Development Environment Setup to Build Infrastructure
```mermaid
graph TD
    subgraph "Natural_Language_Space_(Developer_Environment)"
        A["Run hermetic Bazel build or test"]
        B["Refresh Bzlmod dependencies"]
    end
    subgraph "Code_Entity_Space_(Build_Infrastructure)"
        C["codex_rust_crate (defs.bzl)"]
        D["rust_binary (MODULE.bazel)"]
        E["rusty_v8_bazel (.github/scripts/rusty_v8_bazel.py)"]
    end
    A -->|"executes"| C
    C -->|"invokes"| D
    B -->|"updates lockfile via"| E
```
Sources: [codex-rs/docs/bazel.md:1-25](), [.github/scripts/rusty_v8_bazel.py:1-45]()

For detailed dev environment setup, `justfile` commands, formatting, schema generation, and IDE configuration, see [Development Setup](#9.1).

Sources: [justfile:1-190](), [codex-rs/docs/bazel.md:1-131]()

---

## 2. Testing Infrastructure and CI Pipelines

Codex employs a robust testing infrastructure combining `cargo nextest` for parallel test execution, `cargo-insta` for snapshot testing, and specialized harnesses such as `TestCodexBuilder` and app-server test clients [justfile:45-48,81-89](). Continuous integration workflows in `.github/workflows/` coordinate Bazel test matrices, clippy checks, and cross-compilation targets across Linux, macOS, and Windows [.github/workflows/bazel.yml:16-54](), [.github/workflows/README.md:1-37]().

Test Execution to CI Orchestration
```mermaid
graph TD
    subgraph "Natural_Language_Space_(Test_Orchestration)"
        F["Run parallel test suites across platforms"]
        G["Verify Bazel clippy diagnostics"]
    end
    subgraph "Code_Entity_Space_(Testing_Components)"
        H["cargo_nextest (justfile)"]
        I["run_bazel_ci (.github/scripts/run-bazel-ci.sh)"]
        J["list_bazel_clippy_targets (scripts/list-bazel-clippy-targets.sh)"]
    end
    F -->|"executed by"| H
    F -->|"managed by"| I
    G -->|"enumerates targets via"| J
```
Sources: [justfile:81-89](), [.github/scripts/run-bazel-ci.sh:1-45](), [scripts/list-bazel-clippy-targets.sh:1-52]()

For an in-depth explanation of testing tools, snapshot testing, test harnesses, and CI validation, see [Testing Infrastructure](#9.2).

Sources: [justfile:45-98](), [.github/workflows/bazel.yml:1-117](), [.github/workflows/README.md:1-37]()

---

## 3. Code Organization and Quality Patterns

The codebase adheres to strict organizational rules outlined in `AGENTS.md` and enforced via custom static analysis tools [AGENTS.md:1-68](). These include module size limits, unambiguous API design principles, exhaustive `match` expressions, and the `argument-comment-lint` Dylint utility which verifies positional argument comments (`/*param_name*/`) [AGENTS.md:14,21,49-53](), [tools/argument-comment-lint/README.md:1-19]().

For detailed documentation on repository conventions, skills automation, app-server protocol guidelines, and lint targets, see [Code Organization Patterns](#9.3).

Sources: [AGENTS.md:1-68](), [tools/argument-comment-lint/README.md:1-19]()

---

## 4. Observability and Telemetry

System observability is driven by the `codex-otel` crate, which handles metric collection, structured trace spans across async boundaries, session telemetry tracking, and export routing [codex-rs/core/tests/common/Cargo.toml:37-47](). Additionally, the analytics crate captures usage events to monitor system health and performance across execution environments [codex-rs/core/tests/common/Cargo.toml:37-47]().

For comprehensive details on metric naming, trace spans, session telemetry, and the analytics crate, see [Observability and Telemetry](#9.4).

Sources: [AGENTS.md:45-48](), [codex-rs/core/tests/common/Cargo.toml:37-47]()

---

# Links to Child Pages

- [Development Setup](#9.1)
- [Testing Infrastructure](#9.2)
- [Code Organization Patterns](#9.3)
- [Observability and Telemetry](#9.4)

---


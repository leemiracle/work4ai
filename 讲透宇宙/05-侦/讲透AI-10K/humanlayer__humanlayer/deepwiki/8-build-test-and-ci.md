<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 8 Build, Test and CI · fetched 2026-11-19 -->

# Build, Test and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This page provides an overview of the build pipeline, test infrastructure, local development stack, and release automation for the HumanLayer (`riptide`) monorepo. The codebase relies on **Bun**, **Turborepo**, **Docker**, and **GitHub Actions** to enforce quality gates, run unit and integration suites, spin up a multi-service local stack, and package applications for distribution.

For detailed information, refer to the child pages:
- [Testing Strategy](#8.1) — Vitest configuration, per-app test directories, integration tests, and Docker-backed Electric test contexts.
- [Local Devstack](#8.2) — Running a full per-worktree local stack (`apps/devstack`) including PostgreSQL, Electric, API, daemon, and UI.
- [CI Workflows and Release](#8.3) — GitHub Actions workflows (`.github/workflows/ci.yml`), ARM container builds, and version distribution.
- [Custom Lint Rules and Code Quality Gates](#8.4) — `tools/oxlint` rules, `.oxlintrc` / `.oxfmtrc`, and quality command wrappers.

Sources: [.github/workflows/ci.yml:1-205](), [Makefile:1-30]()

---

## Build Pipeline and Monorepo Architecture

The monorepo uses **Bun** as the package manager and runtime, combined with **Turborepo** to orchestrate builds across workspaces (`apps/`, `packages/`, `contracts/`, `tools/`). The root `Makefile` provides top-level orchestration targets for environment setup, type checking, and test execution [Makefile:1-30]().

Diagram: Build Pipeline Orchestration
```mermaid
graph TB
    RootMake["Makefile"]
    BunInstall["bun_install<br/>[Makefile:1-4]"]
    TurboBuild["bun_turbo_run_build<br/>[.github/workflows/ci.yml:150-151]"]
    TypeCheck["bun_run_typecheck<br/>[.github/workflows/ci.yml:39-40]"]
    QualityCheck["bun_run_quality<br/>[.github/workflows/ci.yml:45-48]"]
    
    subgraph "Workspaces"
        Apps["apps/*<br/>(riptide-api, riptide-daemon, riptide-ui)"]
        Packages["packages/*<br/>(db, sync, ui, ai)"]
        Contracts["contracts/*<br/>(riptide-api-contract)"]
    end
    
    RootMake -->|"make setup"| BunInstall
    RootMake -->|"make check"| TypeCheck
    RootMake -->|"make check"| QualityCheck
    BunInstall --> TurboBuild
    TurboBuild --> Apps
    TurboBuild --> Packages
    TurboBuild --> Contracts
```
Sources: [Makefile:1-30](), [.github/workflows/ci.yml:35-50]()

---

## Testing Strategy

Testing across the monorepo is partitioned into unit tests, integration tests, and script validations. The primary test runner is Vitest, configured via shared configuration packages. Integration tests frequently spin up containerized dependencies such as PostgreSQL and Electric SQL.

For a deep dive into Vitest configuration, per-app test suites, integration test fixtures, and Docker-backed Electric test contexts, see [Testing Strategy](#8.1).

Sources: [.github/workflows/ci.yml:153-205]()

---

## Local Devstack (`apps/devstack`)

To develop locally without mocking external services, developers use `apps/devstack` to provision a complete per-worktree runtime stack. This includes isolated PostgreSQL databases, Electric SQL sync proxies, the `riptide-api` server, `riptide-daemon`, and the web UI (`riptide-ui`). Port allocation handles multi-worktree concurrency automatically.

For details on port allocation and devstack CLI commands, see [Local Devstack](#8.2).

Sources: [Makefile:23-26]()

---

## CI Workflows and Release Automation

Continuous Integration is governed by GitHub Actions workflows in [.github/workflows/ci.yml](). The pipeline runs type checking, Zod contract alignment checks, code quality checks, Rust compilation/tests for `riptide-native`, and Bun-based unit tests in parallel [.github/workflows/ci.yml:20-188](). Release automation handles container image builds and artifact publication.

For details on GitHub Actions configurations, ARM container builds, and release scripts, see [CI Workflows and Release](#8.3).

Diagram: CI Pipeline Jobs
```mermaid
graph LR
    GitHubPR["GitHub_PR_or_Push"] --> CIYml[".github/workflows/ci.yml"]
    
    subgraph "Parallel CI Jobs"
        TypeCheck["job:typecheck<br/>bun run typecheck"]
        Quality["job:quality<br/>combined check"]
        RustCheck["job:rust-check<br/>cargo test --lib"]
        Build["job:build<br/>bun turbo run build:linux"]
        TestUnit["job:test-unit<br/>bun run test:ci:unit"]
    end
    
    CIYml --> TypeCheck
    CIYml --> Quality
    CIYml --> RustCheck
    CIYml --> Build
    CIYml --> TestUnit
```
Sources: [.github/workflows/ci.yml:20-188]()

---

## Custom Lint Rules and Code Quality Gates

Code quality is strictly enforced using custom linter configurations and formatters. The repository leverages `tools/oxlint` anti-slop rulesets alongside `.oxlintrc` and `.oxfmtrc` configurations to maintain high codebase standards. Quality gates are executed via `bun run quality` and root `Makefile` targets.

For details on custom lint rules, helper scripts, and quality command wrappers, see [Custom Lint Rules and Code Quality Gates](#8.4).

Sources: [Makefile:27-30](), [.github/workflows/ci.yml:45-48]()

---

## Child Pages

- [Testing Strategy](#8.1)
- [Local Devstack](#8.2)
- [CI Workflows and Release](#8.3)
- [Custom Lint Rules and Code Quality Gates](#8.4)

---


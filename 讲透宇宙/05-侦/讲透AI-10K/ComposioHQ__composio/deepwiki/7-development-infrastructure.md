<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 7 Development & Infrastructure · fetched 2026-11-19 -->

# Development & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/references/release-workflow.md](.agents/skills/cli-release/references/release-workflow.md)
- [.agents/skills/python-release/references/release-workflow.md](.agents/skills/python-release/references/release-workflow.md)
- [.agents/skills/repo-guidance/references/repository-workflow.md](.agents/skills/repo-guidance/references/repository-workflow.md)
- [.changeset/README.md](.changeset/README.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/AGENTS.md](ts/AGENTS.md)
- [ts/docs/internal/release.md](ts/docs/internal/release.md)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development workflow, build processes, testing strategy, and release mechanisms for the Composio monorepo. It details the tooling and automation that supports development across TypeScript packages, Python packages, and the CLI binary.

For information about the CLI tool architecture itself, see [CLI Tool (@composio/cli)](#5). For documentation system builds, see [Documentation System](#6). For package-specific build configurations, see [TypeScript SDK](#3) and [Python SDK](#4).

## Overview

The Composio repository uses a monorepo structure with parallel TypeScript and Python ecosystems. The development infrastructure supports parallel builds using Turborepo [package.json:21](), version coordination via Changesets [package.json:65](), cross-platform binary compilation using Bun [ts/packages/cli/package.json:24](), multi-runtime testing [package.json:29](), and automated release mechanisms.

```mermaid
graph TB
    subgraph "Developer Workflow [package.json]"
        Dev["Developer"]
        Changeset["pnpm changeset [package.json:65]"]
        Workspace["pnpm-workspace.yaml"]
    end
    
    subgraph "Build System [Turbo]"
        Turbo["turbo build [package.json:21]"]
        TSBuild["tsdown [ts/packages/cli/package.json:41]"]
        PyBuild["uv build [python/pyproject.toml]"]
        CLIBuild["Bun cross-compile [ts/packages/cli/package.json:26]"]
    end
    
    subgraph "Quality & Testing [package.json:29]"
        UnitTests["Vitest / Pytest [package.json:29,52]"]
        E2ETests["turbo test:e2e [package.json:40]"]
        TypeCheck["turbo typecheck [package.json:46]"]
        Lint["oxlint [package.json:49]"]
    end
    
    subgraph "Release Automation [CHANGESET]"
        ChangesetVersion["changeset version [package.json:66]"]
        ChangesetRelease["changeset-release.sh [package.json:67]"]
        BinaryRelease["CLI Binary Build [ts/packages/cli/package.json:24]"]
    end
    
    Dev --> Changeset
    Changeset --> Workspace
    Workspace --> Turbo
    
    Turbo --> TSBuild
    Turbo --> PyBuild
    Turbo --> CLIBuild
    
    TSBuild --> UnitTests
    PyBuild --> UnitTests
    CLIBuild --> E2ETests
    
    UnitTests --> TypeCheck
    E2ETests --> TypeCheck
    TypeCheck --> Lint
    
    Lint --> ChangesetVersion
    ChangesetVersion --> ChangesetRelease
    ChangesetRelease --> BinaryRelease
```
**Monorepo Build & Release Architecture**

Sources: [package.json:21-67](), [pnpm-workspace.yaml:1-25](), [ts/packages/cli/package.json:24-43]()

---

## 7.1. Monorepo Build System & Tooling

The repository is organized as a pnpm workspace for TypeScript packages and a uv workspace for Python packages [pnpm-workspace.yaml:1](), managed via Turborepo caching [package.json:21](). It enforces strict workspace boundaries, shared `tsconfig` configurations, and pre-commit hooks via Husky [package.json:54]() and `lint-staged` [package.json:116](). Toolchain runtime versions are pinned to ensure deterministic builds across developer environments and CI runners.

For details, see [Monorepo Build System & Tooling](#7.1).

Sources: [package.json:20-56](), [pnpm-workspace.yaml:1-83](), [pnpm-lock.yaml:134-232]()

---

## 7.2. Version Management & Release Automation

Release coordination across interdependent TypeScript and Python packages is managed using Changesets [package.json:65]() and automated release controllers (`scripts/sdk-release` and `changeset-release.sh` [package.json:67]()). This mechanism tracks breaking changes and patch updates at the pull request level, generating provenance, release candidates, and batched publications for npm and PyPI.

For details, see [Version Management & Release Automation](#7.2).

Sources: [package.json:65-69](), [python/pyproject.toml:1-79]()

---

## 7.3. CI/CD Pipeline

Continuous integration and deployment are driven by GitHub Actions workflows that execute automated testing, typechecking [package.json:46](), security audits, secret detection, documentation synchronization, and CLI binary packaging [package.json:22](). Additional health checks validate installer shell scripts and issue triage pipelines.

For details, see [CI/CD Pipeline](#7.3).

Sources: [package.json:29-44](), [ts/packages/cli/package.json:24-29]()

```mermaid
graph LR
    subgraph "Triggers & Workflows"
        SDKPush["Push to ts/python"]
        TagPush["Release Tag"]
    end

    subgraph "Actions & Scripts"
        SDKDocs["generate-sdk-docs.yml"]
        DataSync["docs-update-data.yml"]
        TestToolchain["test:toolchain [package.json:34]"]
    end

    subgraph "Repository Verification"
        CheckPeerDeps["check-peer-deps.ts [package.json:57]"]
        ValidateSkills["validate-agent-skills.ts [package.json:60]"]
    end

    SDKPush --> SDKDocs
    TagPush --> DataSync
    SDKDocs --> CheckPeerDeps
    DataSync --> ValidateSkills
    TestToolchain --> CheckPeerDeps
```
**CI/CD Verification and Synchronization Flow**

Sources: [package.json:34-60]()

---

## 7.4. Testing Strategy

Composio implements a multi-layered testing strategy combining Vitest for TypeScript unit tests [package.json:29](), Pytest for Python code, CLI `TestLayer` mocks, and isolated end-to-end (E2E) runtime matrices covering Node.js (ESM/CJS), Cloudflare Workers [package.json:44](), and Deno. Docker-based runners and the `harness/` parity trace tooling validate integration correctness under simulated live conditions.

For details, see [Testing Strategy](#7.4).

Sources: [package.json:29-44](), [ts/packages/cli/package.json:43]()

---

## 7.5. Agent Skills & Repository Guidance

To facilitate AI-assisted coding and automated maintenance, the repository defines strict behavioral guidelines in `AGENTS.md` [ts/packages/cli/AGENTS.md:1]() and houses modular skill packs under `.agents/skills` and `skills/composio`. These resources instruct AI coding agents on build invariants, Effect.ts patterns, required verification commands, and tool routing conventions within the workspace.

For details, see [Agent Skills & Repository Guidance](#7.5).

Sources: [ts/packages/cli/AGENTS.md:1-33](), [package.json:60]()

---


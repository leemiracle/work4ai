<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 9 Build, Release & Quality · fetched 2026-11-19 -->

# Build, Release & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/release/import-certificate.sh](.github/release/import-certificate.sh)
- [.github/release/plan-release.sh](.github/release/plan-release.sh)
- [.github/release/publish-desktop.sh](.github/release/publish-desktop.sh)
- [.github/release/publish-discord.sh](.github/release/publish-discord.sh)
- [.github/release/publish-process-daemon.sh](.github/release/publish-process-daemon.sh)
- [.github/release/sign-desktop-macos.sh](.github/release/sign-desktop-macos.sh)
- [.github/release/tag-release.sh](.github/release/tag-release.sh)
- [.github/release/with-secrets.sh](.github/release/with-secrets.sh)
- [.github/workflows/release-process-daemon.yml](.github/workflows/release-process-daemon.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.opencode/skills/app-e2e-tests/SKILL.md](.opencode/skills/app-e2e-tests/SKILL.md)
- [.opencode/skills/component-tests/SKILL.md](.opencode/skills/component-tests/SKILL.md)
- [.opencode/skills/tui-tests/SKILL.md](.opencode/skills/tui-tests/SKILL.md)
- [.opencode/skills/unit-tests/SKILL.md](.opencode/skills/unit-tests/SKILL.md)
- [packages/cli/src/commands/handlers/debug/config.ts](packages/cli/src/commands/handlers/debug/config.ts)
- [packages/cli/src/commands/handlers/debug/redact.ts](packages/cli/src/commands/handlers/debug/redact.ts)
- [packages/cli/src/commands/handlers/plugin/inventory.ts](packages/cli/src/commands/handlers/plugin/inventory.ts)
- [packages/cli/src/commands/handlers/plugin/list.ts](packages/cli/src/commands/handlers/plugin/list.ts)
- [packages/cli/src/commands/handlers/plugin/remove.ts](packages/cli/src/commands/handlers/plugin/remove.ts)
- [packages/cli/test/debug-config.test.ts](packages/cli/test/debug-config.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/core/test/lib/clock.ts](packages/core/test/lib/clock.ts)
- [packages/gui-plugins/src/updater/machine.test.ts](packages/gui-plugins/src/updater/machine.test.ts)
- [packages/gui-plugins/src/updater/machine.ts](packages/gui-plugins/src/updater/machine.ts)
- [packages/gui-plugins/src/updater/main.ts](packages/gui-plugins/src/updater/main.ts)
- [turbo.json](turbo.json)

</details>



This page provides a high-level overview of OpenCode's build tooling, release pipeline, and testing infrastructure. OpenCode features a robust multi-platform build system, CI/CD pipelines orchestrated via GitHub Actions and Turborepo, and a multi-channel distribution strategy that publishes standalone binaries, desktop apps, and packages across multiple distribution vectors [.github/workflows/release.yml:1-35](), [turbo.json:1-68]().

For deep technical details, see the child pages:
- [Release Pipeline & Distribution](#9.1) — release.yml workflow, version/changelog scripts, multi-platform binary builds and signing, update artifacts on R2, npm/Docker/Homebrew/winget publishing, install script, auto-updater.
- [Nix Builds](#9.2) — flake.nix outputs, node_modules fixed-output derivation and nix/hashes.json, opencode/desktop/electron derivations, nix-eval and nix-hashes workflows.
- [Testing & QA Infrastructure](#9.3) — Turbo pipelines and test workflows, bun test suites in core/cli/server/ai, http-recorder cassettes and recorded tests, Playwright e2e/component/performance suites, TUI snapshot tests, packages/stories, mock server, packages/simulation harness.

---

## Overview of Build and Quality Infrastructure

The OpenCode monorepo relies on **Bun workspaces** combined with **Turborepo** (`turbo.json`) to orchestrate builds, tests, and caching for its large set of interdependent packages. This setup allows incremental builds, transit hashing, and parallelism to optimize CI runs [turbo.json:1-68]().

Continuous Integration (CI) is implemented with GitHub Actions workflows that validate every pull request and push event with automated unit, integration, and end-to-end tests [.github/workflows/release.yml:84-100]().

```mermaid
graph TB
    subgraph "Development & CI"
        gitPush["Git Push / PR"] --> testWorkflow[".github/workflows/release.yml"]
        testWorkflow --> turboRun["Turborepo pipeline (turbo.json)"]
        turboRun --> unitTests["Bun Unit & Integration Tests (core, cli, server, ai)"]
        turboRun --> e2eTests["Playwright E2E & Component Tests"]
        turboRun --> snapshotTests["TUI snapshot tests & Storybook"]
    end

    subgraph "Release Pipeline"
        releaseTrigger[".github/workflows/release.yml"] --> planJob["plan step (.github/release/plan-release.sh)"]
        planJob --> tagJob["Tag and Release Steps"]
        tagJob --> buildCLI["CLI Binary Builds (Bun Compile)"]
        buildCLI --> signBinaries["Signing Binaries"]
        signBinaries --> publishChannels["Publishing: npm, R2, Homebrew, Docker"]
    end

    testWorkflow -.-> releaseTrigger
```
Sources: [.github/workflows/release.yml:1-100](), [turbo.json:1-68](), [.github/release/plan-release.sh:1-25]()

---

## Release Pipeline and Distribution

OpenCode's release process is governed by GitHub Actions workflows such as `.github/workflows/release.yml` and `.github/workflows/release-process-daemon.yml` [.github/workflows/release.yml:1-35](), [.github/workflows/release-process-daemon.yml:1-20](). It is triggered by push events to key branches or manually through workflow dispatch with version bump inputs [.github/workflows/release.yml:17-37]().

Key stages of this pipeline include:
- **Version bump determination and changelog generation** via plan scripts, which coordinate release channels and tags [.github/release/plan-release.sh:1-25]().
- **Multi-platform CLI binary building** using Bun's compile features, producing binaries for macOS, Linux, and Windows [.github/workflows/release.yml:1-162]().
- **Process daemon release workflows** handling Rust-based PTY binaries across multiple target architectures [.github/workflows/release-process-daemon.yml:68-90]().
- **Publishing to various package managers and artifact stores** using Cloudflare R2 and secure release workers [.github/workflows/release.yml:1-35]().

```mermaid
flowchart LR
    A[".github/workflows/release.yml"] --> B[".github/release/plan-release.sh"]
    B --> C1["models-catalog job"]
    B --> C2["verify gate (check-test.yml)"]
    C2 --> D["Tag and Build Jobs"]
    D --> E["Publish npm packages"]
    D --> F["Publish Docker images"]
    D --> G["Cloudflare R2 Artifacts"]
    G --> H["Update Server & Auto-updater"]
```
Sources: [.github/workflows/release.yml:1-162](), [.github/release/plan-release.sh:1-25](), [.github/workflows/release-process-daemon.yml:1-150]()

---

## Testing and Quality Assurance Infrastructure

The testing infrastructure leverages Turborepo pipelines (`turbo.json`) for efficient task running, caching, and dependency transit hashing across all packages [turbo.json:1-68](). 

This layered testing approach ensures all facets of the software—from low-level Effect core runtimes to interactive user interfaces and process daemons—remain stable and reliable across Linux, macOS, and Windows environments [.github/workflows/release-process-daemon.yml:68-90]().

---

## Bridging Natural Language to Code Entities

To orient readers, here are diagrams connecting natural language concepts in the build, release and QA domains to key code entities and scripts in the repo:

```mermaid
graph TD
    NL_Build["Build System Concepts"] --> BunWorkspaces["Bun Workspaces (package.json)"]
    NL_Build --> Turborepo["Turborepo Pipeline (turbo.json)"]
    NL_Build --> ReleaseWorkflow[".github/workflows/release.yml"]
    NL_Build --> DaemonWorkflow[".github/workflows/release-process-daemon.yml"]

    NL_Release["Release Planning"] --> PlanRelease[".github/release/plan-release.sh"]
    NL_Release --> ReleaseEnv["Release Environment & Secrets (.github/workflows/release.yml)"]

    subgraph "Code Entities"
        ReleaseWorkflow
        DaemonWorkflow
        Turborepo["turbo.json"]
        PlanRelease[".github/release/plan-release.sh"]
    end

    subgraph "Natural Language Concepts"
        NL_Build
        NL_Release
    end
```
Sources: [.github/workflows/release.yml:1-50](), [.github/workflows/release-process-daemon.yml:1-30](), [turbo.json:1-20](), [.github/release/plan-release.sh:1-20]()

```mermaid
graph TD
    NL_Daemon["Process Daemon Build & Test"] --> DaemonBuild[".github/workflows/release-process-daemon.yml"]
    NL_Daemon --> CargoBuild["Cargo Build & Zigbuild (packages/process-daemon)"]
    
    NL_QA["Quality Assurance Pipelines"] --> TurboPipeline["Turborepo Tasks (turbo.json)"]
    NL_QA --> CheckTest["Workflow Gate (.github/workflows/release.yml)"]

    subgraph "Code Entities"
        DaemonBuild[".github/workflows/release-process-daemon.yml"]
        TurboPipeline["turbo.json"]
        CheckTest[".github/workflows/release.yml"]
    end

    subgraph "Natural Language Concepts"
        NL_Daemon
        NL_QA
    end
```
Sources: [.github/workflows/release-process-daemon.yml:68-125](), [turbo.json:35-68](), [.github/workflows/release.yml:90-100]()

---

## Summary

OpenCode's build, release, and quality infrastructure is designed for reliability, multi-platform support, and developer productivity:
- **Build tooling**: Bun + Turborepo (`turbo.json`) for efficient task orchestration, caching, and package management [turbo.json:1-68]().
- **Release pipeline**: Structured semantic versioning, multi-platform binary builds via GitHub workflows, secure code signing, and wide distribution coverage [.github/workflows/release.yml:1-50](), [.github/workflows/release-process-daemon.yml:1-30]().
- **Testing & QA**: Comprehensive test coverage managed through Turborepo pipelines and automated check-test workflows.

For further technical deep-dives, see the related child pages listed above.

---
Sources:
[.github/workflows/release.yml:1-162](),
[turbo.json:1-68](),
[.github/workflows/release-process-daemon.yml:1-150](),
[.github/release/plan-release.sh:1-79]()

---


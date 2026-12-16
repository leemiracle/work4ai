<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 7 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/actions/install-windows-frontend-dependencies/action.yml](.github/actions/install-windows-frontend-dependencies/action.yml)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/enterprise-release.cjs](.github/scripts/enterprise-release.cjs)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/human-only-app-publication.md](docs/human-only-app-publication.md)
- [docs/macos-dev-builds.md](docs/macos-dev-builds.md)
- [scripts/dev/README.md](scripts/dev/README.md)
- [scripts/dev/pr-evidence](scripts/dev/pr-evidence)
- [scripts/dev/sp-dev-app](scripts/dev/sp-dev-app)
- [scripts/dev/sp-dev-cli](scripts/dev/sp-dev-cli)
- [scripts/dev/sp-update-src](scripts/dev/sp-update-src)

</details>



This page is a high-level guide for developers contributing to Screenpipe. It connects the development environment, native and frontend build workflows, testing, CI/CD, and contribution practices; the child pages cover each topic in detail. [CONTRIBUTING.md:7-14]()

Sources: [CONTRIBUTING.md:7-14]()

## Overview

Contributors are encouraged to try the pre-built app and familiarize themselves with the repository before making changes. Screenpipe’s development workflow spans Rust and Bun-based tooling, with native desktop-app work following dedicated scripts rather than raw Cargo or Tauri commands. [CONTRIBUTING.md:7-14]()[AGENTS.md:39-63]()

The contribution process also emphasizes testing relevant behavior locally, providing evidence appropriate to a change, and preserving human ownership of submitted work. For details, see [Contributing Guidelines](#7.5). [.github/pull_request_template.md:18-48]()[AGENTS.md:91-104]()

Sources: [CONTRIBUTING.md:7-14](), [AGENTS.md:39-63](), [AGENTS.md:91-104](), [.github/pull_request_template.md:18-48]()

## Development Environment Architecture

The repository supports platform-specific development setups. The contributor guide provides macOS and Windows setup instructions, while `scripts/dev` provides optional macOS helpers for running the desktop app or an isolated CLI/core development instance. [CONTRIBUTING.md:14-55]()[CONTRIBUTING.md:75-146]()[scripts/dev/README.md:1-28]()

**Development setup at a glance**

```mermaid
flowchart LR
    Developer["Developer"]
    Repo["screenpipe repository"]
    Rust["cargo"]
    Bun["bun"]
    Desktop["apps/screenpipe-app-tauri"]
    Helpers["scripts/dev"]
    AppLoop["sp-dev-app"]
    CliLoop["sp-dev-cli"]

    Developer --> Repo
    Repo --> Rust
    Repo --> Bun
    Bun --> Desktop
    Repo --> Helpers
    Helpers --> AppLoop
    Helpers --> CliLoop
```

Sources: [CONTRIBUTING.md:29-55](), [CONTRIBUTING.md:86-146](), [scripts/dev/README.md:8-28](), [AGENTS.md:39-45]()

The helper scripts support different local workflows: `sp-dev-app` runs the desktop development loop, while `sp-dev-cli` uses an isolated data directory and port so it can run alongside the production app. For setup, development scripts, and workspace orientation, see [Getting Started](#7.1). [scripts/dev/README.md:8-28]()

Sources: [scripts/dev/README.md:8-28]()

## Build System

The desktop app has its own workspace under `apps/screenpipe-app-tauri`. Its development scripts run `scripts/pre_build.js` as part of the frontend/native build workflow, and native app development uses the app’s `dev:tauri`, `build:tauri:dev`, and `test:tauri` scripts. [CONTRIBUTING.md:131-141]()[AGENTS.md:47-63]()

Native builds are coordinated through a machine-wide build queue and cache; the documented workflow keeps each worktree’s `src-tauri/target` separate. For build prerequisites, native dependencies, platform flags, and build-system details, see [Build System](#7.2). [AGENTS.md:47-63]()[docs/macos-dev-builds.md:33-55]()

**Desktop native development flow**

```mermaid
flowchart LR
    Scripts["apps/screenpipe-app-tauri scripts"]
    Prebuild["scripts/pre_build.js"]
    Queue["machine-wide build queue"]
    Profile["debug-dev profile"]
    Target["src-tauri/target"]
    Dev["dev:tauri"]
    Build["build:tauri:dev"]
    Test["test:tauri"]

    Scripts --> Prebuild
    Scripts --> Queue
    Queue --> Profile
    Profile --> Target
    Scripts --> Dev
    Scripts --> Build
    Scripts --> Test
```

Sources: [AGENTS.md:47-63](), [docs/macos-dev-builds.md:5-25](), [docs/macos-dev-builds.md:33-55]()

## Testing & Benchmarks

Testing should target the narrowest boundary that demonstrates the change. The repository guidance names `cargo test -p <crate>` for scoped Rust testing, `bun run test` for frontend tests, and `bun run test:tauri` for native app tests; it also notes that `src-tauri` is outside the root workspace. [AGENTS.md:39-52]()

Changes to user-visible behavior should include suitable before-and-after evidence. Backend changes generally need regression tests and relevant results; terminal behavior can be demonstrated with the optional `scripts/dev/pr-evidence` helper. For test suites, benchmarks, and E2E infrastructure, see [Testing & Benchmarks](#7.3). [AGENTS.md:91-104]()[.github/pull_request_template.md:29-48]()[scripts/dev/pr-evidence:6-14]()

Sources: [AGENTS.md:39-52](), [AGENTS.md:91-104](), [.github/pull_request_template.md:29-48](), [scripts/dev/pr-evidence:6-14]()

## CI/CD Pipeline

CI is a second signal alongside local verification, not a replacement for running relevant checks before opening or updating a pull request. The repository guidance also directs contributors to check CI after pushing. [AGENTS.md:39-45]()[AGENTS.md:91-104]()

Release workflows distinguish artifact preparation from public app publication: automation may prepare and upload versioned artifacts, while publication is reserved for a human action through the admin releases UI. For workflow names, test flows, and artifact-generation details, see [CI/CD Pipeline](#7.4). [docs/human-only-app-publication.md:5-16]()[docs/human-only-app-publication.md:18-33]()

Sources: [AGENTS.md:39-45](), [AGENTS.md:91-104](), [docs/human-only-app-publication.md:5-16](), [docs/human-only-app-publication.md:18-33]()

## Contributing Guidelines

The contributor guide asks prospective contributors to try the app and learn the repository structure before starting. The pull request template asks contributors to explain the change, disclose AI assistance, describe what they personally verified, and list exact test commands and results. [CONTRIBUTING.md:7-12]()[.github/pull_request_template.md:10-26]()[.github/pull_request_template.md:46-48]()

For UI or behavior changes, the template requests before-and-after recordings; backend changes call for regression tests and relevant logs or results. It also prohibits committing media files as PR evidence. See [Contributing Guidelines](#7.5) for the full contribution process and agent instructions. [.github/pull_request_template.md:16-16]()[.github/pull_request_template.md:29-48]()

Sources: [CONTRIBUTING.md:7-12](), [.github/pull_request_template.md:10-26](), [.github/pull_request_template.md:29-48]()

## Code Entity Map

This map connects common development concepts—repository setup, native app development, and local dogfooding—to named files and scripts that developers can search for in the codebase. [CONTRIBUTING.md:34-55]()[AGENTS.md:54-63]()[scripts/dev/README.md:8-28]()

**Developer workflow and code entities**

```mermaid
flowchart LR
    Setup["Repository setup"]
    Guide["CONTRIBUTING.md"]
    RootBuild["cargo build"]
    DesktopSetup["Desktop app setup"]
    AppDir["apps/screenpipe-app-tauri"]
    BunInstall["bun install"]
    NativeLoop["Native app development"]
    DevCommand["bun run dev:tauri"]
    TestCommand["bun run test:tauri"]
    Dogfood["Local dogfooding"]
    DevApp["scripts/dev/sp-dev-app"]
    DevCli["scripts/dev/sp-dev-cli"]

    Setup --> Guide
    Setup --> RootBuild
    DesktopSetup --> AppDir
    AppDir --> BunInstall
    NativeLoop --> DevCommand
    NativeLoop --> TestCommand
    Dogfood --> DevApp
    Dogfood --> DevCli
```

Sources: [CONTRIBUTING.md:34-55](), [AGENTS.md:54-63](), [scripts/dev/README.md:8-28]()

**Local validation and pull request evidence**

```mermaid
flowchart LR
    Change["Code change"]
    ScopedTests["Scoped tests"]
    CargoTest["cargo test -p <crate>"]
    FrontendTest["bun run test"]
    NativeTest["bun run test:tauri"]
    Evidence["PR evidence"]
    Template[".github/pull_request_template.md"]
    Helper["scripts/dev/pr-evidence"]
    Results["Commands and results in PR"]

    Change --> ScopedTests
    ScopedTests --> CargoTest
    ScopedTests --> FrontendTest
    ScopedTests --> NativeTest
    Change --> Evidence
    Evidence --> Template
    Evidence --> Helper
    ScopedTests --> Results
    Evidence --> Results
```

Sources: [AGENTS.md:39-52](), [.github/pull_request_template.md:29-48](), [scripts/dev/pr-evidence:6-24]()

## Development Child Pages

These child pages provide the practical details behind the workflows summarized here:

- **[Getting Started](#7.1)** — Development environment setup, helper scripts, and workspace orientation. [CONTRIBUTING.md:14-55]()[scripts/dev/README.md:8-28]()
- **[Build System](#7.2)** — Native and desktop build workflows, dependencies, and platform-specific details. [AGENTS.md:54-63]()[docs/macos-dev-builds.md:5-55]()
- **[Testing & Benchmarks](#7.3)** — Test commands, benchmarks, and E2E testing details. [AGENTS.md:39-52]()
- **[CI/CD Pipeline](#7.4)** — CI checks, workflows, and artifact preparation. [AGENTS.md:39-45]()[docs/human-only-app-publication.md:5-16]()
- **[Contributing Guidelines](#7.5)** — Contribution expectations, PR evidence, and agent instructions. [CONTRIBUTING.md:7-12]()[.github/pull_request_template.md:10-48]()[AGENTS.md:1-23]()
- **[Coding-Agent Evals](#7.6)** — The coding-agent evaluation and regression harness. [AGENTS.md:91-104]()[CLAUDE.md:3-7]()

Sources: [CONTRIBUTING.md:7-12](), [AGENTS.md:1-23](), [AGENTS.md:39-52](), [AGENTS.md:91-104](), [CLAUDE.md:3-7](), [.github/pull_request_template.md:10-48](), [docs/macos-dev-builds.md:5-55](), [docs/human-only-app-publication.md:5-16](), [scripts/dev/README.md:8-28]()

---


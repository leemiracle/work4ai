<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 11 Release Management & CI/CD · fetched 2026-11-17 -->

# Release Management & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cocogitto-changelog-template](.github/cocogitto-changelog-template)
- [.github/git-cliff-changelog.toml](.github/git-cliff-changelog.toml)
- [.github/workflows/archive/connector-sanity-tests.yml](.github/workflows/archive/connector-sanity-tests.yml)
- [.github/workflows/archive/connector-ui-sanity-tests.yml](.github/workflows/archive/connector-ui-sanity-tests.yml)
- [.github/workflows/create-hotfix-branch.yml](.github/workflows/create-hotfix-branch.yml)
- [.github/workflows/create-hotfix-tag.yml](.github/workflows/create-hotfix-tag.yml)
- [.github/workflows/release-nightly-version-reusable.yml](.github/workflows/release-nightly-version-reusable.yml)
- [.github/workflows/release-nightly-version.yml](.github/workflows/release-nightly-version.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [cog.toml](cog.toml)

</details>





This page serves as the parent guide for HyperSwitch's release management processes, versioning strategies, CI/CD workflows, and testing infrastructure. HyperSwitch maintains a robust dual-versioning system, automated changelog generation, and comprehensive CI checks to ensure stability across both rapid nightly iterations and production releases.

For related development workflows, see [Development Guide](#12). For configuration settings, see [Configuration Management](#2).

---

## Overview & Architecture

HyperSwitch employs a combined versioning and release automation scheme integrating Calendar Versioning (CalVer) for nightly builds and hotfix releases with Semantic Versioning (SemVer) for stable production releases. These processes are orchestrated via GitHub Actions workflows, using standards-based commit messages (Conventional Commits) with changelog automations provided by the tools `git-cliff` and `cocogitto`.

The automation flow bridges user-friendly commit semantics with codebase artifacts, integrating changelog generation, tag creation, and release packaging seamlessly.

Title: Release Automation & Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Commit["ConventionalCommits<br/>'feat(connector): [Moneris] Add WASM changes'<br/>'fix(config): Route ilixium through UCS'"]
        Trigger["WorkflowDispatch<br/>.github/workflows/create-hotfix-branch.yml"]
    end
    
    subgraph "AutomationAndTooling"
        GitCliff["gitCliff<br/>.github/git-cliff-changelog.toml"]
        Coco["cocogitto<br/>cog.toml"]
    end
    
    subgraph "CodeEntitySpace"
        Tag["gitTag<br/>2026.08.28.0"]
        CL["CHANGELOG.md"]
        Bin["cargo build --features release"]
    end
    
    Commit --> GitCliff
    Trigger --> Coco
    GitCliff --> CL
    Coco --> Tag
    Tag --> Bin
```
Sources: [.github/git-cliff-changelog.toml:1-40](), [.github/workflows/create-hotfix-branch.yml:1-45](), [.github/workflows/release-nightly-version-reusable.yml:1-158]()

---

## CI/CD Workflows

The CI/CD pipeline for HyperSwitch incorporates rigorous quality gates and testing stages executed on GitHub Actions runners. It validates code formatting, lint rules, minimum supported Rust version (MSRV), migration consistency, spell-checks on PR titles, and executes comprehensive connector and integration tests.

Key workflows include code linting, format checks via `just clippy` and `cargo fmt`, MSRV compatibility tests, Postman collections generation, and Newman test runs. For details, see [CI/CD Workflows](#11.1).

Title: CI Quality Gates and Test Runners
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PRTitle["PullRequestTitle<br/>.github/workflows/pr-title-spell-check.yml"]
        NightlyTrigger["ScheduleTrigger<br/>.github/workflows/release-nightly-version.yml"]
    end

    subgraph "CodeEntitySpace"
        Fmt["cargo fmt<br/>Cargo.toml"]
        Clippy["just clippy<br/>Cargo.toml"]
        Newman["newmanRun<br/>.github/workflows/release-nightly-version.yml"]
    end

    PRTitle --> Fmt
    NightlyTrigger --> Clippy
    Clippy --> Newman
```
Sources: [.github/workflows/release-nightly-version.yml:1-99]()

---

## Versioning & Release Process

HyperSwitch adopts a dual versioning strategy:

- **CalVer (Calendar Versioning)** for nightly and hotfix releases, formatted as `YYYY.MM.DD.N`, allowing multiple micro releases per day to support continuous integration and rapid fixes.
- **SemVer (Semantic Versioning)** for stable releases, formatted as `vX.Y.Z`, providing a clear and conventional version progression for production rollouts.

The system restricts release creation to authorized branches (main branch for nightly versions), and hotfix process workflows enable emergency patches with dedicated hotfix branches and hotfix tags. For details, see [Versioning & Release Process](#11.2).

Title: Versioning Version Pattern
```mermaid
stateDiagram-v2
    [*] --> CalVerNightly : "Nightly Builds"
    [*] --> SemVerStable : "Stable Releases"
    
    CalVerNightly : Format "YYYY.MM.DD.N"
    SemVerStable : Format "vX.Y.Z"
    
    CalVerNightly --> HotfixBranch : "Hotfix creation creates hotfix-YYYY.MM.DD.N branches"
    HotfixBranch --> HotfixTag : "Hotfix tags with -hotfixM suffix"
```
Sources: [.github/workflows/release-nightly-version-reusable.yml:72-118](), [cog.toml:1-10]()

---

## Changelog Management

HyperSwitch changelogs are maintained automatically by integrating `git-cliff` and `cocogitto` changelog tools, each configured to parse commit messages following the Conventional Commits specification.

- `.github/git-cliff-changelog.toml` configures commit grouping, filtering, and changelog template for `git-cliff`.
- `cog.toml` with `.github/cocogitto-changelog-template` controls changelog generation and formatting using `cocogitto`.

For details, see [Changelog Management](#11.3).

Title: Changelog Generation Workflow
```mermaid
graph LR
    CommitMessages["Conventional Commits"]
    GitCliffTool["git-cliff<br/>.github/git-cliff-changelog.toml"]
    CocoTool["cocogitto<br/>cog.toml + .github/cocogitto-changelog-template"]
    ChangelogFile["CHANGELOG.md"]
    
    CommitMessages --> GitCliffTool
    CommitMessages --> CocoTool
    GitCliffTool --> ChangelogFile
    CocoTool --> ChangelogFile
```
Sources: [.github/git-cliff-changelog.toml:46-77](), [cog.toml:16-21]()

---

## Testing Infrastructure

Testing infrastructure is comprehensive, geared towards ensuring connector reliability and system integration stability. Postman collections are maintained in source directories (`postman/collection-dir`) and generated JSON files (`postman/collection-json`). Newman runner executes these Postman collections automatically in CI pipelines, while Cypress-based E2E test suites support multi-version tests and cover complex payment flows.

The `Connector Sanity Tests` workflow [archive/connector-sanity-tests.yml:1-104]() runs tests on stable toolchain for various connectors, triggered by pushes to `main`, schedules, or merge groups. Similarly, `Connector UI Sanity Tests` [archive/connector-ui-sanity-tests.yml:1-155]() run UI-specific tests for connectors.

For details, see [Testing Infrastructure](#11.4). Child pages include:
- [Postman Collections & Newman Runner](#11.4.1)
- [Cypress E2E Test Suites (v1 and v2)](#11.4.2)

Sources: [.github/workflows/release-nightly-version.yml:52-76](), [.github/workflows/archive/connector-sanity-tests.yml:1-103](), [.github/workflows/archive/connector-ui-sanity-tests.yml:1-155]()

---

## Hotfix Process

In case of emergency fixes, HyperSwitch uses a dedicated hotfix branch and tagging workflow. Hotfix branches are named `hotfix-YYYY.MM.DD.N` and are created from SemVer or CalVer tags. The workflow `.github/workflows/create-hotfix-branch.yml` automates branch creation, while `.github/workflows/create-hotfix-tag.yml` manages incremental hotfix tags with suffixes (`-hotfix1`, `-hotfix2`, etc.).

For details, see [Hotfix Process](#11.5).

Title: Hotfix Branch and Tag Workflow
```mermaid
sequenceDiagram
    participant User as Developer
    participant GH as GitHub Actions
    participant Repo as HyperSwitch Repository

    User->>GH: Trigger create-hotfix-branch workflow
    GH->>Repo: Validate tag and create hotfix branch named hotfix-YYYY.MM.DD.N
    User->>GH: Trigger create-hotfix-tag workflow on hotfix branch
    GH->>Repo: Check latest tag and generate next hotfix tag with suffix
    GH->>Repo: Generate changelog using git-cliff for changes since last tag
    GH->>Repo: Commit changelog, create tag, and push
```
Sources: [.github/workflows/create-hotfix-branch.yml:1-45](), [.github/workflows/create-hotfix-tag.yml:1-113]()

---

## Child Pages

- [CI/CD Workflows](#11.1) — Document GitHub Actions workflows for CI, testing, spell checks, and automated checks  
- [Versioning & Release Process](#11.2) — Explain dual versioning strategy (CalVer nightly, SemVer stable), release types, tag management  
- [Changelog Management](#11.3) — Cover git-cliff and cocogitto usage, conventional commits, automated changelog generation  
- [Testing Infrastructure](#11.4) — Document E2E testing with Cypress, connector sanity tests, Postman runner, testing framework  
  - [Postman Collections & Newman Runner](#11.4.1) — Explain postman/collection-dir vs collection-json, generation/sync, and CI Newman runs  
  - [Cypress E2E Test Suites (v1 and v2)](#11.4.2) — Document cypress-tests/ and cypress-tests-v2/ layout, commands, connector config, CI execution  
- [Hotfix Process](#11.5) — Explain hotfix branch creation, hotfix tag workflow, and emergency release procedures

---


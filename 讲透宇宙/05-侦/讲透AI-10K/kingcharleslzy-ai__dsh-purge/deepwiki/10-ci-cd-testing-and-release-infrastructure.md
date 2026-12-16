<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 10 CI/CD, Testing, and Release Infrastructure · fetched 2026-11-19 -->

# CI/CD, Testing, and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/community.yml](.github/workflows/community.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/smoke.mjs](scripts/smoke.mjs)

</details>



## Purpose and Scope

This page provides an overview of the automated testing frameworks, continuous integration/continuous deployment (CI/CD) pipelines, and release management processes for the `dsh-purge-community` plugin. The infrastructure ensures cross-platform compatibility across Linux, macOS, and Windows, verifies package integrity before publication, and automates official artifact releases. 

For detailed technical breakdowns, see the following child pages:
- [GitHub Actions Workflows](#10.1) — Covers workflow configurations including `community.yml` and `release.yml`.
- [Test Suite Architecture](#10.2) — Covers test organization, runners, and subsystem test mapping.
- [Scripts and Development Tooling](#10.3) — Covers validation scripts, installer scenarios, and build utilities.

---

## 1. Pipeline and Workflow Overview

The CI/CD framework relies on GitHub Actions to execute automated testing, platform installation matrices, runtime environment simulations, and release packaging. The primary workflows are defined in `.github/workflows/community.yml` [.github/workflows/community.yml:1-147]() and `.github/workflows/release.yml` [.github/workflows/release.yml:1-112]().

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        A["Push / Pull Request"] --> B["test job (.github/workflows/community.yml:10)"]
        A --> C["installer matrix (.github/workflows/community.yml:34)"]
        A --> D["linux-runtime / npm-runtime (.github/workflows/community.yml:102)"]
        B --> E["npm pack & smoke.mjs (.github/workflows/community.yml:25)"]
        C --> F["Platform Electron Handoff Tests"]
        E --> G["Release Tagged v*"]
        G --> H["release.yml Pipeline (.github/workflows/release.yml:1)"]
        H --> I["Generate SHA256SUMS.txt & gh release create"]
    end
```
*Diagram 1: CI/CD workflow orchestration mapping repository triggers to verification jobs.*

Sources: `.github/workflows/community.yml:1-147()`, `.github/workflows/release.yml:1-113()`

---

## 2. Release Packaging and Verification

Releases are triggered by semver tags (`v*`) and managed via GitHub Actions. Before an artifact is published, it undergoes rigorous smoke testing using `scripts/smoke.mjs`, which unpacks the generated tarball and executes validation checks without requiring a live DSH host environment.

```mermaid
graph TD
    subgraph "Release and Packaging"
        J["npm pack --ignore-scripts"] --> K["dsh-purge-community-$version.tgz"]
        K --> L["scripts/smoke.mjs"]
        L --> M["Validate Package Manifest and exports"]
        L --> N["Test Dependency-Free Bootstrap CLI"]
        L --> O["Verify Red Team Preset Parsing"]
        M --> P["sha256sum Generation"]
        N --> P
        O --> P
        P --> Q["SHA256SUMS.txt"]
        Q --> R["gh release create (release.yml:44)"]
    end
```
*Diagram 2: Artifact packaging and validation pipeline connecting `npm pack` to release publication.*

Sources: `.github/workflows/release.yml:28-44()`, `scripts/smoke.mjs:1-100()`

---

## 3. Sub-Topic Summary

### GitHub Actions Workflows
The CI configuration defines jobs for unit testing, UI tests, documentation verification, contributor checks, and multi-platform installers (`ubuntu-latest`, `macos-latest`, `windows-latest`). It also exercises real Electron runtime handoffs and root/service-user audit ownership verifications.
- For details, see [GitHub Actions Workflows](#10.1).

### Test Suite Architecture
The test runner utilizes Node.js's native test runner (`node --test`), covering over 100 test files spanning unit tests, integration workflows, platform-specific desktop handoffs, and installer scenarios. Tests map directly to subsystems including patches, self-checks, update pipelines, and red-team modules.
- For details, see [Test Suite Architecture](#10.2).

### Scripts and Development Tooling
More than 50 utility scripts reside in `scripts/`, handling runtime verification (`check-*`), install lifecycle scenarios, client bundling (`build-client.mjs`), market index generation (`build-market.mjs`), and artifact smoke testing (`smoke.mjs`).
- For details, see [Scripts and Development Tooling](#10.3).

Sources: `.github/workflows/community.yml:1-147()`, `.github/workflows/release.yml:1-113()`, `scripts/smoke.mjs:1-100()`

---


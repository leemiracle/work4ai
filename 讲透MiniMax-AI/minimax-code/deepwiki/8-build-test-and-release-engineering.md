<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 8 Build, Test and Release Engineering · fetched 2026-12-14 -->

# Build, Test and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/testing-workflow/SKILL.md](.agents/skills/testing-workflow/SKILL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/build.mjs](scripts/build.mjs)
- [scripts/lib/cli-release.mjs](scripts/lib/cli-release.mjs)
- [scripts/package-cli-release.mjs](scripts/package-cli-release.mjs)
- [scripts/publish-cli-release.mjs](scripts/publish-cli-release.mjs)
- [scripts/run-vitest-suite.mjs](scripts/run-vitest-suite.mjs)
- [scripts/verify.mjs](scripts/verify.mjs)
- [test/offline-environment.mjs](test/offline-environment.mjs)
- [test/smoke.test.mjs](test/smoke.test.mjs)
- [test/source-sync.test.mjs](test/source-sync.test.mjs)

</details>



## Purpose and Scope

This section provides a high-level overview of the engineering processes, tooling scripts, and pipelines involved in building, testing, verifying, and releasing the MiniMax AI codebase (`minimax-code`). It covers package-level build orchestration via `scripts/build.mjs` [scripts/build.mjs:1-178](), multi-platform verification profiles coordinated by `scripts/verify.mjs` [scripts/verify.mjs:21-82](), continuous integration workflows, and release publication protocols including CLI tarball packaging [scripts/package-cli-release.mjs:74-108]() and publication scripts [scripts/publish-cli-release.mjs:30-57]().

As a parent page, this overview outlines key sub-topics and links to dedicated child pages for deep technical details.

---

## 8.1 Build Scripts and Source Inventory

The build engineering workflow is driven by script entries defined in `package.json` [CONTRIBUTING.md:37-40]() and executed via Node.js runtime scripts. Core tasks include bundling workspace modules with `esbuild`, verifying license hashes, ensuring standalone package boundaries, and managing public source inventories.

- `scripts/build.mjs`: Main build script handling bundling of `packages/tui`, workers, and runtime assets into `dist/` [scripts/build.mjs:78-115]().
- `scripts/source-inventory.mjs`: Scans repository file trees, verifies workspace dependencies, and ensures integrity of native runtime helpers.
- `scripts/package-cli-release.mjs`: Assembles release archives and metadata manifests [scripts/package-cli-release.mjs:74-108]().

For detailed information on build scripts, path generation, and source inventory rules, see [Build Scripts and Source Inventory](#8.1).

Diagram: Build & Inventory Code Entities
```mermaid
flowchart TD
    subgraph BuildCode["Build & Inventory Code Entities"]
        A["scripts/build.mjs"] -->|bundles| B["dist/cli.js"]
        C["scripts/source-inventory.mjs"] -->|scans| D["release/public-source.json"]
        E["scripts/package-cli-release.mjs"] -->|packages| F["minimax-code-<version>.tar.gz"]
    end
```
Sources: [scripts/build.mjs:78-115](), [scripts/package-cli-release.mjs:74-108]()

---

## 8.2 Testing and Verification

Testing is structured around modular Vitest test suites configured in `test/vitest-suites.json` and cross-platform verification profiles managed by `scripts/verify.mjs` [scripts/verify.mjs:21-82](). The test runner `scripts/run-vitest-suite.mjs` handles deterministic environment configuration (such as pinning locales and adjusting temporary paths for Windows I/O safety) [scripts/run-vitest-suite.mjs:11-44]().

- `scripts/verify.mjs`: Coordinates verification profiles (`full`, `platform`, `windows`, `docs`, `archive`, `package`) [scripts/verify.mjs:21-28]() and saves structured JSON reports [scripts/verify.mjs:144-174]().
- Platform-specific test suites validate capabilities, headless contracts, BYOK behavior, and Windows volume preflights (`scripts/check-windows-source-location.mjs`) [test/source-sync.test.mjs:26-50]().

For a deep dive into test suites, verification profiles, and platform-specific runner behaviors, see [Testing and Verification](#8.2).

Diagram: Verification & Testing Code Entities
```mermaid
flowchart TD
    subgraph VerifyCode["Verification Code Entities"]
        G["scripts/verify.mjs"] -->|dispatches| H["scripts/run-vitest-suite.mjs"]
        H -->|executes| I["test/vitest-suites.json"]
        J["scripts/check-windows-source-location.mjs"] -->|validates| K["test/source-sync.test.mjs"]
    end
```
Sources: [scripts/verify.mjs:21-82](), [scripts/run-vitest-suite.mjs:11-44](), [test/source-sync.test.mjs:26-50]()

---

## 8.3 CI/CD Workflows

Continuous integration workflows are managed via GitHub Actions to automate build verification, linting, security scanning, and package publishing. 

- Workflows enforce pull request checks, dependency scanning via Dependabot, and secret detection using Gitleaks [CONTRIBUTING.md:41-50]().
- Specialized pipelines handle cross-platform testing, Node compatibility matrices across supported major versions, and release candidate packaging without requiring local repository state history.

For technical details on workflow configuration, triggers, and job matrices, see [CI/CD Workflows](#8.3).

Sources: [CONTRIBUTING.md:41-50]()

---

## 8.4 Release and Audit Process

Releasing software components—such as the CLI product and Python SDK packages—follows strict publication rules, version verification tags (`scripts/lib/cli-release.mjs`) [scripts/lib/cli-release.mjs:4-20](), and automated publishing scripts (`scripts/publish-cli-release.mjs`) [scripts/publish-cli-release.mjs:30-57]().

- CLI releases execute `packageCliRelease` to bundle artifacts and generate checksums [scripts/package-cli-release.mjs:74-108](), followed by `validateReleaseReports` and GitHub Release drafts via `scripts/publish-cli-release.mjs` [scripts/publish-cli-release.mjs:9-57]().
- Python SDK releases leverage trusted publishing workflows without storing API tokens in repository secrets.

For complete instructions on release lifecycles, maintainer duties, audit steps, and publishing flows, see [Release and Audit Process](#8.4).

Diagram: Release & Publishing Code Entities
```mermaid
flowchart TD
    subgraph ReleaseCode["Release Code Entities"]
        L["scripts/package-cli-release.mjs"] -->|invokes| M["packageCliRelease"]
        M -->|produces| N["minimax-code-<version>.tar.gz"]
        N -->|validated by| O["scripts/publish-cli-release.mjs"]
        O -->|calls| P["validateReleaseReports"]
    end
```
Sources: [scripts/lib/cli-release.mjs:4-20](), [scripts/package-cli-release.mjs:74-108](), [scripts/publish-cli-release.mjs:9-57]()

---

## Summary

The `minimax-code` engineering system integrates modular build scripts, deterministic test dispatchers, robust CI verification pipelines, and secure release workflows.

For detailed documentation, consult the child pages:
- [Build Scripts and Source Inventory](#8.1)
- [Testing and Verification](#8.2)
- [CI/CD Workflows](#8.3)
- [Release and Audit Process](#8.4)

Sources:
- [scripts/build.mjs:78-115]()
- [scripts/verify.mjs:21-82]()
- [scripts/run-vitest-suite.mjs:11-44]()
- [test/source-sync.test.mjs:26-50]()
- [CONTRIBUTING.md:41-50]()
- [scripts/lib/cli-release.mjs:4-20]()
- [scripts/package-cli-release.mjs:74-108]()
- [scripts/publish-cli-release.mjs:9-57]()

---


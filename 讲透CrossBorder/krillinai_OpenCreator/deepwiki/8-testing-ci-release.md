<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 8 Testing, CI & Release · fetched 2026-11-17 -->

# Testing, CI & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-deploy/SKILL.md](.codex/skills/oc-deploy/SKILL.md)
- [.codex/skills/oc-deploy/references/runbook.md](.codex/skills/oc-deploy/references/runbook.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [apps/desktop/scripts/release-build-input.mjs](apps/desktop/scripts/release-build-input.mjs)
- [apps/desktop/test/release-build-input.test.mjs](apps/desktop/test/release-build-input.test.mjs)
- [apps/desktop/test/release-workflow.test.mjs](apps/desktop/test/release-workflow.test.mjs)
- [docs/operations/opencreator-desktop-release-runbook.md](docs/operations/opencreator-desktop-release-runbook.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality gates, automated testing harnesses, continuous integration workflows, and release pipelines governing OpenCreator. OpenCreator maintains strict validation gates spanning unit tests, integration suites, web-desktop parity checks, build input classification, and signed multi-platform desktop packaging. 

As a PARENT page, this document summarizes the top-level architecture of the verification and release subsystems. For deep implementation details, see the child pages:
- [Test Suites & E2E Harnesses](#8.1) — Vitest unit/integration tests in `apps/daemon/test`, Playwright web-desktop parity and packaged-app smoke suites, e2e runtime fixtures, and performance baselines.
- [CI Workflows & Release Pipeline](#8.2) — `ci.yml` classification and build-input digest, `desktop-release.yml` matrix builds, release candidates, asset staging, checksums, and release notes.

---

## 1. Test Suites & Quality Gates Architecture

OpenCreator enforces quality gates through automated test suites executed during continuous integration and local preflight checks [.github/workflows/ci.yml:1-163](). The verification strategy balances fast unit feedback in Node/Vitest environments with robust end-to-end (E2E) validation using Playwright and packaged Electron application smoke tests [.github/workflows/desktop-release.yml:107-108]().

The test infrastructure separates concerns across backend daemon tests, frontend UI consistency, and packaged binary verification:
- **Unit and Integration Suites**: Located under `apps/daemon/test`, verifying persistence, scheduling, thread lifecycles, and runner logic.
- **Web-Desktop Parity & Performance**: Executed via Playwright to ensure feature parity between the React SPA and the Electron host container, paired with automated performance checks [.github/workflows/ci.yml:143-163]().
- **Packaged App Smoke Suites**: Validates native module loading (such as `better_sqlite3.node`), ASAR integrity, and daemon supervision within built desktop bundles [docs/operations/opencreator-desktop-release-runbook.md:159-173]().

For detailed coverage of test harness organization, fixture setup, and performance baselines, see [Test Suites & E2E Harnesses](#8.1).

```mermaid
graph TD
    A["Pull Request / Push Event"] --> B["ci.yml classifyJob"]
    B --> C["unit Suites apps/daemon/test"]
    B --> D["compile Job typecheck & build"]
    B --> E["web-parity Playwright Suite"]
    C --> F["Quality Gate Decision"]
    D --> F
    E --> F

    subgraph "Test Execution Space"
      C
      D
      E
    end

    Sources: ".github/workflows/ci.yml:1-164"
```

Sources: `.github/workflows/ci.yml:1-164`, `docs/operations/opencreator-desktop-release-runbook.md:159-173`

---

## 2. CI Workflows & Release Pipeline

The release subsystem orchestrates multi-platform compilation, macOS Developer ID signing and notarization, unsigned Windows NSIS packaging, and immutable candidate validation [.github/workflows/desktop-release.yml:1-173](). 

Continuous integration is governed by `.github/workflows/ci.yml`, which includes a `classify` job utilizing `apps/desktop/scripts/release-build-input.mjs` to compute build input digests and determine whether changes are strictly release-related [.github/workflows/ci.yml:19-57, apps/desktop/scripts/release-build-input.mjs:1-84](). 

The release pipeline follows a strict candidate-first model:
1. **Master Push & Candidate Generation**: Code pushed to `master` triggers CI. Manual dispatch of `desktop-release.yml` builds immutable release candidates bound to a build input digest [.github/workflows/desktop-release.yml:4-15, 109]().
2. **Matrix Packaging**: Parallel jobs build macOS (`darwin-x64`, `darwin-arm64`) and Windows (`win32-x64`) targets using `pnpm desktop:release` or `pnpm desktop:dist` [.github/workflows/desktop-release.yml:60-84, 90-93]().
3. **Tag Promotion**: Tag creation (`v*`) invokes the promotion phase, which reuses the immutable candidate built from the exact matching build input digest without repeating expensive packaging steps [docs/operations/opencreator-desktop-release-runbook.md:46-51]().

For detailed workflow steps, secret requirements, artifact staging, and checksum generation, see [CI Workflows & Release Pipeline](#8.2).

```mermaid
graph TD
    A["git push master or tag v*"] --> B["desktop-release.yml verifyJob"]
    B --> C["release-build-input.mjs buildInputDigest"]
    C --> D["matrix packageJob darwin/win32"]
    D --> E["electron-builder Packaging"]
    E --> F["Candidate Identity & Artifact Staging"]
    F --> G["GitHub Release & SHA256SUMS.txt"]

    subgraph "Release Pipeline Code Space"
      C
      D
      E
      F
    end

    Sources: ".github/workflows/desktop-release.yml:1-173", "apps/desktop/scripts/release-build-input.mjs:1-84"
```

Sources: `.github/workflows/desktop-release.yml:1-173`, `apps/desktop/scripts/release-build-input.mjs:1-84`, `docs/operations/opencreator-desktop-release-runbook.md:1-51`

---

## 3. Related Child Pages Reference

- **[Test Suites & E2E Harnesses](#8.1)**: Explores Vitest setup, daemon test structures, Playwright configuration (`apps/web/e2e/web-desktop-parity.spec.ts`), runtime fixtures, and performance threshold enforcement.
- **[CI Workflows & Release Pipeline](#8.2)**: Explores `.github/workflows/ci.yml` classification logic, `desktop-release.yml` matrix strategies, macOS notarization via `electron-builder.yml`, release notes generation, and dependency security audits via OSV scanner.

Sources: `.github/workflows/ci.yml:1-164`, `.github/workflows/desktop-release.yml:1-173`

---


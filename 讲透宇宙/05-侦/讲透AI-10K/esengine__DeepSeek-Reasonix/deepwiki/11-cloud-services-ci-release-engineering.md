<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 11 Cloud Services, CI & Release Engineering · fetched 2026-11-19 -->

# Cloud Services, CI & Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-studio.yml](.github/workflows/release-studio.yml)
- [cmd/studio-delta/main.go](cmd/studio-delta/main.go)
- [desktop/cmd/studio-manifest/deltas.go](desktop/cmd/studio-manifest/deltas.go)
- [desktop/cmd/studio-manifest/deltas_test.go](desktop/cmd/studio-manifest/deltas_test.go)
- [desktop/cmd/studio-manifest/main.go](desktop/cmd/studio-manifest/main.go)
- [desktop/cmd/studio-manifest/main_test.go](desktop/cmd/studio-manifest/main_test.go)
- [docs/STUDIO_RELEASE.md](docs/STUDIO_RELEASE.md)
- [internal/platform/delta/store.go](internal/platform/delta/store.go)
- [internal/platform/update/fallback_test.go](internal/platform/update/fallback_test.go)
- [internal/platform/update/manifest.go](internal/platform/update/manifest.go)
- [scripts/backfill-studio-notes.sh](scripts/backfill-studio-notes.sh)
- [scripts/publish-studio-changelog.sh](scripts/publish-studio-changelog.sh)
- [scripts/studio-notes-publish.test.mjs](scripts/studio-notes-publish.test.mjs)
- [scripts/verify-studio-artifacts.sh](scripts/verify-studio-artifacts.sh)

</details>



This page provides an overview of the serverless cloud services, continuous integration pipelines, and release engineering automation supporting the Reasonix ecosystem. The cloud tier utilizes **Cloudflare Workers** and **Cloudflare D1** databases for crash telemetry ingestion, performance monitoring, and community registries [workers/crash-report/wrangler.toml:1-48](). The automation tier relies on **GitHub Actions** workflows for kernel and frontend continuous integration, signing contracts, and multi-platform release packaging [/.github/workflows/ci.yml:1-12](), [/.github/workflows/release-studio.yml:1-33]().

This is a PARENT page. For detailed implementation, schemas, and distribution specifics, refer to the child pages:
- Workers: Crash Report, Accounts & Forum ([#11.1]()) — covers `workers/crash-report` ingestion, metrics, registry data plane, and D1 schemas [workers/crash-report/src/index.ts:1-25](), [workers/crash-report/schema.sql:1-35]().
- CI Pipelines & Release Automation ([#11.2]()) — covers `ci.yml`, `studio.yml`, platform scoping, CodeQL, and signing contracts [/.github/workflows/ci.yml:32-73](), [/.github/workflows/release-studio.yml:105-132]().
- Packaging & Distribution Channels ([#11.3]()) — covers npm/reasonix publishing, release manifests, Homebrew cask guards, and verification scripts [desktop/cmd/studio-manifest/main.go:10-41](), [docs/STUDIO_RELEASE.md:60-68]().

---

## Cloudflare Workers Infrastructure

Reasonix uses serverless Cloudflare Workers to handle background data ingestion, client ping metrics, and registry services without managing persistent servers [workers/crash-report/wrangler.toml:2-19](). These workers interface with Cloudflare D1 SQL databases and enforce rate limits using unsafe bindings [workers/crash-report/wrangler.toml:31-71]().

```mermaid
---
title: "Workers Service Mapping to Code Entities"
---
graph TD
    subgraph "Natural Language Space"
        A["Crash & Telemetry Ingestion"]
        B["D1 Storage Bindings"]
        C["Scheduled Cron Triggers"]
    end
    subgraph "Code Entity Space"
        D["workers/crash-report/src/index.ts"]
        E["workers/crash-report/wrangler.toml"]
        F["workers/crash-report/schema.sql"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [workers/crash-report/src/index.ts:1-22](), [workers/crash-report/wrangler.toml:1-48](), [workers/crash-report/schema.sql:1-35]()

### Services Overview
* **Crash Report Worker**: Ingests desktop crash reports, performance signals, and anonymous client launch pings [workers/crash-report/src/index.ts:1-4]().
* **Community Registry Data Plane**: Folded into the crash report worker via `REGISTRY_DB` bindings to serve MCP plugins and community extensions [workers/crash-report/wrangler.toml:36-44]().
* **Cron Triggers**: Executes automated daily retention purges and ingestion sentinel checks [workers/crash-report/wrangler.toml:8-18]().

For deep technical details, see [Workers: Crash Report, Accounts & Forum](#11.1).

Sources: [workers/crash-report/src/index.ts:1-22](), [workers/crash-report/wrangler.toml:1-48](), [workers/crash-report/schema.sql:1-35]()

---

## CI Pipelines & Automation

Continuous integration is managed through GitHub Actions workflows that gate code quality across the core Go kernel, nested SDKs, and the Electron-based Studio frontend [/.github/workflows/ci.yml:1-12](), [/.github/workflows/studio.yml:1-13](). Path filtering and platform scoping scripts optimize runner usage [/.github/workflows/ci.yml:32-73]().

```mermaid
---
title: "CI Pipeline and Scoping Workflow"
---
graph TD
    subgraph "Natural Language Space"
        A["Pull Request / Push Event"]
        B["Platform Scope Filter"]
        C["Multi-OS Test Matrix"]
    end
    subgraph "Code Entity Space"
        D[".github/workflows/ci.yml"]
        E["scripts/ci-platform-scope.sh"]
        F[".github/workflows/studio.yml"]
    end
    A --> D
    D --> E
    E --> C
    A --> F
```
Sources: [/.github/workflows/ci.yml:32-73](), [/.github/workflows/studio.yml:8-20]()

### Core CI Components
* **Path Filtering (`changes`)**: Detects modified files to selectively skip or run expensive Go and frontend verification legs [/.github/workflows/ci.yml:32-73]().
* **Platform Scoping**: Maps pull request diffs to determine if Windows and macOS runner legs are required [/.github/workflows/ci.yml:29-31]().
* **Frontend Guards**: Executes typechecks, census invariant checks, and bundle inspections on `desktop/frontend-next` [/.github/workflows/studio.yml:22-83]().

For deep technical details, see [CI Pipelines & Release Automation](#11.2).

Sources: [/.github/workflows/ci.yml:1-73](), [/.github/workflows/studio.yml:1-83]()

---

## Release Engineering & Distribution

Release pipelines build, sign, and publish artifacts for the Studio desktop application and CLI launchers [/.github/workflows/release-studio.yml:1-33](), [docs/STUDIO_RELEASE.md:8-10](). Windows binaries undergo multi-stage Authenticode signing via Certum SimplySign cloud certificates before installation smoke tests run [docs/STUDIO_RELEASE.md:56-61](). Manifest creation (`studio-manifest`) and chunked delta compression (`studio-delta`) structure releases for client auto-updates [desktop/cmd/studio-manifest/main.go:10-41](), [cmd/studio-delta/main.go:29-42]().

```mermaid
---
title: "Release and Signing Architecture"
---
graph TD
    subgraph "Natural Language Space"
        A["Studio Release Tag & Workflow"]
        B["Manifest & Delta Generation"]
        C["Website Changelog Deployment"]
    end
    subgraph "Code Entity Space"
        D[".github/workflows/release-studio.yml"]
        E["desktop/cmd/studio-manifest/main.go"]
        F["scripts/publish-studio-changelog.sh"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [/.github/workflows/release-studio.yml:24-33](), [desktop/cmd/studio-manifest/main.go:10-41](), [scripts/publish-studio-changelog.sh:1-14]()

### Key Release Mechanisms
* **Signing Contracts**: Validates workflow permissions and target binaries against signing rules and fingerprints [docs/STUDIO_RELEASE.md:55-57]().
* **Studio Manifests**: The `studio-manifest` command generates `latest.json` release catalogs mapping platform keys to binary archives, platform-specific installers, and download URLs [desktop/cmd/studio-manifest/main.go:43-56](), [internal/platform/update/manifest.go:14-24]().
* **Delta Packing**: The `studio-delta` tool builds zstd-compressed chunks and index files to facilitate partial binary updates across releases [cmd/studio-delta/main.go:44-84](), [internal/platform/delta/store.go:34-68]().
* **Website Deployment**: Stable publications trigger downstream GitHub Pages workflows to propagate version changelogs [scripts/publish-studio-changelog.sh:10-14]().

For deep technical details, see [Packaging & Distribution Channels](#11.3).

Sources: [/.github/workflows/release-studio.yml:24-70](), [desktop/cmd/studio-manifest/main.go:10-121](), [cmd/studio-delta/main.go:29-84](), [scripts/publish-studio-changelog.sh:1-26]()

---

## Related Pages
- [Workers: Crash Report, Accounts & Forum](#11.1) — Detailed worker implementation, Hono routing, and database schemas.
- [CI Pipelines & Release Automation](#11.2) — GitHub Actions automation, path filters, and signing validation contracts.
- [Packaging & Distribution Channels](#11.3) — Manifest generation, npm launcher distribution, and release verification scripts.

---


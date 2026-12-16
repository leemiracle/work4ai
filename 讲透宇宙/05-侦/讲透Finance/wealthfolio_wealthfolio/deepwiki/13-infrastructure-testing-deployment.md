<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 13 Infrastructure, Testing & Deployment · fetched 2026-11-12 -->

# Infrastructure, Testing & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-e2e-tests/SKILL.md](.claude/skills/run-e2e-tests/SKILL.md)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [Dockerfile](Dockerfile)
- [docs/activities/activity-types.md](docs/activities/activity-types.md)
- [e2e/01-happy-path.spec.ts](e2e/01-happy-path.spec.ts)
- [e2e/03-fx-cash-balance.spec.ts](e2e/03-fx-cash-balance.spec.ts)
- [e2e/10-symbol-mapping-validation.spec.ts](e2e/10-symbol-mapping-validation.spec.ts)
- [e2e/13-multi-exchange-import.spec.ts](e2e/13-multi-exchange-import.spec.ts)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/multi-exchange-import.csv](e2e/fixtures/multi-exchange-import.csv)
- [e2e/helpers.ts](e2e/helpers.ts)
- [packaging/server-prebuild/README.md](packaging/server-prebuild/README.md)
- [packaging/server-prebuild/wealthfolio.service.example](packaging/server-prebuild/wealthfolio.service.example)
- [scripts/wait-for-both-servers-to-be-ready.sh](scripts/wait-for-both-servers-to-be-ready.sh)

</details>



This section provides a high-level overview of the automation, quality assurance, and distribution pipelines for Wealthfolio. The project utilizes a unified CI/CD strategy to support its multi-platform nature (Desktop, Web, and Mobile) while maintaining a rigorous testing suite that spans from Rust unit tests to full-system End-to-End (E2E) browser tests.

## CI/CD & Release Engineering

Wealthfolio's automation is driven by GitHub Actions, handling everything from pull request validation to multi-platform binary distribution.

### Quality Gates (PR Check)
The `pr-check.yml` workflow acts as the primary quality gate for all incoming code. It runs two parallel jobs:
- **Frontend Check**: Executes `pnpm install`, `pnpm type-check`, `pnpm lint`, and `pnpm test` [.github/workflows/pr-check.yml:15-52]().
- **Rust Check**: Performs `cargo fmt`, `cargo clippy` (with denied warnings), and `cargo test --workspace` [.github/workflows/pr-check.yml:53-90]().

### Release Strategy
The `release.yml` workflow manages the creation of production artifacts across five target platforms using the Tauri action [.github/workflows/release.yml:12-27]().
- **Desktop**: Builds signed installers for macOS (Intel/Apple Silicon), Windows (x64/ARM64), and Linux (AppImage/Deb).
- **Self-Hosted Server**: A dedicated `prebuild-server-linux` job creates a standalone tarball containing the `wealthfolio-server` binary and the bundled `dist/` frontend for users running on bare metal or Proxmox [.github/workflows/release.yml:110-188]().
- **Docker**: The `docker-publish.yml` workflow utilizes `tonistiigi/xx` for multi-arch builds (`linux/amd64`, `linux/arm64`), pushing images to Docker Hub and GHCR [.github/workflows/docker-publish.yml:64-79]().

For details, see [CI/CD & Release Engineering](#13.1).

---

## Testing Strategy

The testing architecture is designed to validate the system at multiple levels of granularity, ensuring that complex financial calculations and cross-platform UI interactions remain stable.

### System Verification Flow
The following diagram illustrates how the different testing layers interact with the codebase:

**Test Architecture & Code Entity Mapping**
```mermaid
graph TD
    subgraph "External/Integration Space"
        PW["Playwright (e2e/*.spec.ts)"]
        CT["Cargo Test (Rust Crates)"]
    end

    subgraph "Application Space"
        direction TB
        AS["Axum Server (apps/server)"]
        TA["Tauri App (apps/tauri)"]
        FE["React Frontend (apps/frontend)"]
    end

    subgraph "Data & Environment"
        DB[("SQLite (WF_DB_PATH)")]
        FX["Test Fixtures (e2e/fixtures/*.csv)"]
    end

    PW -- "HTTP Requests" --> AS
    PW -- "DOM Interaction" --> FE
    AS -- "SQL Queries" --> DB
    CT -- "Unit/Integration" --> crates["crates/core, crates/storage-sqlite"]
    PW -- "Load" --> FX
```
Sources: [e2e/README.md:3-5](), [.github/workflows/pr-check.yml:89-90](), [Dockerfile:79-79]()

### End-to-End (E2E) Testing
Wealthfolio uses Playwright to run "black-box" tests against the web target. These tests are unique because they use **no mocks**; they run against a real Axum server and a fresh SQLite database for every run [e2e/README.md:3-5]().
- **Isolation**: The `prep-e2e.mjs` script generates timestamped databases to ensure test runs do not interfere with each other [e2e/README.md:42-50]().
- **Coverage**: The suite includes 13+ spec files covering the "Happy Path" [e2e/01-happy-path.spec.ts:1-6](), complex FX calculations [e2e/03-fx-cash-balance.spec.ts:6-31](), and multi-exchange CSV imports [e2e/13-multi-exchange-import.spec.ts:49-120]().

### Unit & Integration Testing
- **Rust**: Every crate in the `crates/` directory contains unit tests. Critical logic, such as the `SnapshotService` and `ActivityService`, is verified via `cargo test`.
- **Frontend**: Component-level logic in `@wealthfolio/ui` and the main frontend is tested via Vitest.

For details, see [End-to-End & Unit Testing](#13.2).

---

## Deployment & Docker

Wealthfolio is distributed primarily as a local-first desktop application, but also supports a robust self-hosting model via Docker or standalone binaries.

### Docker Architecture
The `Dockerfile` uses a multi-stage build process to optimize the final image size and ensure security.

**Docker Build Pipeline**
```mermaid
graph LR
    subgraph "Stage 1: Frontend"
        node["node:24-alpine"] -- "pnpm build" --> dist["/web-dist"]
    end

    subgraph "Stage 2: Backend"
        rust["rust:1.91-alpine"] -- "xx-cargo build" --> bin["wealthfolio-server"]
    end

    subgraph "Final Image"
        alpine["alpine:3.19"]
        dist --> alpine
        bin --> alpine
        user["USER 1000:1000"]
    end
```
Sources: [Dockerfile:6-23](), [Dockerfile:27-71](), [Dockerfile:74-95]()

### Deployment Configuration
The server environment is configured via variables:
- `WF_DB_PATH`: Path to the SQLite database [Dockerfile:79-79]().
- `WF_STATIC_DIR`: Location of the frontend assets [packaging/server-prebuild/README.md:24-24]().
- `WF_AUTH_PASSWORD_HASH`: Argon2id hash for self-hosted authentication [packaging/server-prebuild/README.md:26-26]().

### Distribution Summary

| Platform | Format | Distribution |
| :--- | :--- | :--- |
| **macOS** | `.dmg`, `.app` | GitHub Releases (Universal/Intel/Silicon) |
| **Windows** | `.msi`, `.exe` | GitHub Releases (NSIS/WiX) |
| **Linux (Desktop)** | `.AppImage`, `.deb` | GitHub Releases |
| **Self-Hosted** | Docker Image | Docker Hub / GHCR (`linux/amd64`, `linux/arm64`) |
| **Self-Hosted** | Linux Tarball | GitHub Releases (Binary + `dist/` + `systemd` unit) |

Sources: [.github/workflows/release.yml:12-27](), [.github/workflows/docker-publish.yml:64-72](), [packaging/server-prebuild/README.md:1-12]()

---


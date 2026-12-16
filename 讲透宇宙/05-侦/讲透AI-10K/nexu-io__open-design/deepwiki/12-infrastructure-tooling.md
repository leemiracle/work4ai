<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 12 Infrastructure & Tooling · fetched 2026-11-19 -->

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/config/scopes.json](.github/config/scopes.json)
- [.github/scripts/handoff.py](.github/scripts/handoff.py)
- [.github/scripts/release/resolve-daily-beta-recovery.ts](.github/scripts/release/resolve-daily-beta-recovery.ts)
- [.github/scripts/release/resolve-patch-cut.ts](.github/scripts/release/resolve-patch-cut.ts)
- [.github/scripts/scopes.py](.github/scripts/scopes.py)
- [.github/workflows/backport-automerge.yml](.github/workflows/backport-automerge.yml)
- [.github/workflows/backport-label-guard.yml](.github/workflows/backport-label-guard.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cut-patch-release.yml](.github/workflows/cut-patch-release.yml)
- [.github/workflows/cut-release.yml](.github/workflows/cut-release.yml)
- [.github/workflows/main-prerelease-win-smoke.yml](.github/workflows/main-prerelease-win-smoke.yml)
- [.github/workflows/notify-daily-feishu.yml](.github/workflows/notify-daily-feishu.yml)
- [.github/workflows/notify-release-feishu.yml](.github/workflows/notify-release-feishu.yml)
- [.github/workflows/release-beta.yml](.github/workflows/release-beta.yml)
- [.github/workflows/release-branch-direct-pr-guard.yml](.github/workflows/release-branch-direct-pr-guard.yml)
- [.github/workflows/release-gate.yml](.github/workflows/release-gate.yml)
- [.github/workflows/release-prerelease-card.yml](.github/workflows/release-prerelease-card.yml)
- [.github/workflows/release-prerelease.yml](.github/workflows/release-prerelease.yml)
- [.github/workflows/release-stable.yml](.github/workflows/release-stable.yml)
- [.github/workflows/ui-extended-main.yml](.github/workflows/ui-extended-main.yml)
- [AGENTS.md](AGENTS.md)
- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/package.json](apps/web/package.json)
- [e2e/package.json](e2e/package.json)
- [e2e/tests/packaged-smoke-workflow.test.ts](e2e/tests/packaged-smoke-workflow.test.ts)
- [e2e/tests/scripts/resolve-patch-cut.test.ts](e2e/tests/scripts/resolve-patch-cut.test.ts)
- [e2e/tests/scripts/scopes.test.ts](e2e/tests/scripts/scopes.test.ts)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/guard.ts](scripts/guard.ts)
- [specs/current/ci.md](specs/current/ci.md)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)
- [tools/pack/tests/release-workflows.test.ts](tools/pack/tests/release-workflows.test.ts)
- [tools/release/src/notifications/feishu-app.ts](tools/release/src/notifications/feishu-app.ts)
- [tools/release/src/notifications/feishu-notice.ts](tools/release/src/notifications/feishu-notice.ts)
- [tools/release/src/notifications/feishu.ts](tools/release/src/notifications/feishu.ts)
- [tools/release/src/notifications/prerelease-card.ts](tools/release/src/notifications/prerelease-card.ts)
- [tools/release/src/notifications/prerelease-progress-card.ts](tools/release/src/notifications/prerelease-progress-card.ts)
- [tools/release/tests/prerelease-card-delivery-signal.test.ts](tools/release/tests/prerelease-card-delivery-signal.test.ts)
- [tools/release/tests/prerelease-card-rerun.test.ts](tools/release/tests/prerelease-card-rerun.test.ts)
- [tools/release/tests/prerelease-card.test.ts](tools/release/tests/prerelease-card.test.ts)

</details>



This page provides an overview of the Open Design monorepo infrastructure, development orchestration, testing pipelines, and distribution tooling. The project leverages `pnpm` workspaces [pnpm-lock.yaml:22-234]() to manage shared code and strict contracts across the daemon backend, frontend client, and desktop shells.

## Monorepo Layout & Workspaces

The repository is organized into distinct workspace packages [package.json:22-29]() to separate concerns between application runtimes, developer tooling, and shared protocol contracts. The root `package.json` pins `pnpm@10.33.2` [package.json:5]() and mandates Node.js `~24` [package.json:43]().

| Component | Path | Description |
| --- | --- | --- |
| **Daemon** | `apps/daemon/` | Express backend, SQLite persistence, and agent loop execution [apps/daemon/package.json:1-81]() |
| **Web** | `apps/web/` | Next.js frontend SPA and local sidecar proxy server [apps/web/package.json:1-78]() |
| **Desktop** | `apps/desktop/` | Electron container and window manager shell [apps/desktop/package.json:1-41]() |
| **Packaged** | `apps/packaged/` | Production assembly and sidecar management logic [pnpm-lock.yaml:230]() |
| **Dev Tooling** | `tools/dev/` | CLI for local development orchestration (`tools-dev`) [tools/dev/package.json:1-30]() |
| **Pack Tooling** | `tools/pack/` | Cross-platform build, packaging, and signing CLI (`tools-pack`) [tools/pack/package.json:1-40]() |
| **Release Tooling** | `tools/release/` | Manages release metadata, storage publishing, and notifications [pnpm-lock.yaml:38-40]() |
| **Serve Tooling** | `tools/serve/` | Local fixture-service control plane [pnpm-lock.yaml:41-43]() |
| **Contracts** | `packages/contracts/` | Shared TypeScript interfaces and Zod validation schemas [packages/contracts/package.json:1-108]() |

**Monorepo Relationship Diagram**
```mermaid
graph TD
  subgraph "Tooling Space"
    tools_dev["tools-dev CLI (tools/dev/package.json)"]
    tools_pack["tools-pack CLI (tools/pack/package.json)"]
    tools_release["tools-release CLI (pnpm-lock.yaml)"]
    tools_serve["tools-serve CLI (pnpm-lock.yaml)"]
  end

  subgraph "Runtime Workspaces"
    daemon["@open-design/daemon (apps/daemon/package.json)"]
    web["@open-design/web (apps/web/package.json)"]
    desktop["@open-design/desktop (apps/desktop/package.json)"]
    packaged["@open-design/packaged (pnpm-lock.yaml)"]
  end

  subgraph "Shared Contracts & Infra"
    contracts["@open-design/contracts (packages/contracts/package.json)"]
    platform["@open-design/platform (packages/platform/package.json)"]
    sidecar_proto["@open-design/sidecar-proto (packages/sidecar-proto/package.json)"]
    sidecar["@open-design/sidecar (packages/sidecar/package.json)"]
  end

  tools_dev -- "orchestrates" --> daemon
  tools_dev -- "orchestrates" --> web
  tools_pack -- "builds bundles for" --> desktop
  tools_pack -- "builds bundles for" --> packaged
  tools_release -- "manages" --> packaged
  tools_serve -- "provides fixtures for" --> tools_pack

  daemon -- "relies on" --> contracts
  daemon -- "relies on" --> platform
  daemon -- "relies on" --> sidecar_proto
  daemon -- "relies on" --> sidecar

  web -- "relies on" --> contracts
  web -- "relies on" --> platform
  web -- "relies on" --> sidecar_proto
  web -- "relies on" --> sidecar

  desktop -- "relies on" --> contracts
  desktop -- "relies on" --> platform
  desktop -- "relies on" --> sidecar_proto
  desktop -- "relies on" --> sidecar

  packaged -- "relies on" --> contracts
  packaged -- "relies on" --> platform
  packaged -- "relies on" --> sidecar_proto
  packaged -- "relies on" --> sidecar
```
Sources: [package.json:1-44](), [tools/dev/package.json:1-30](), [tools/pack/package.json:1-40](), [apps/daemon/package.json:1-81](), [apps/web/package.json:1-78](), [apps/desktop/package.json:1-41](), [packages/contracts/package.json:1-108](), [packages/platform/package.json:1-31](), [packages/sidecar/package.json:1-29](), [packages/sidecar-proto/package.json:1-29](), [pnpm-lock.yaml:38-43](), [pnpm-lock.yaml:230]()

## Development Tooling (tools-dev)

The `tools-dev` package provides a unified control plane (`tools-dev`) for managing local services, sidecar processes, and diagnostic checks [tools/dev/package.json:1-30](). It handles process lifecycle routines such as starting, stopping, checking health status, and capturing diagnostics for native modules. The `scripts/guard.ts` [scripts/guard.ts:1-144]() file defines architectural guards that enforce coding standards and monorepo structure.

For detailed documentation on the development CLI, sidecar proxy configuration, and architectural guard scripts, see [Development Tooling (tools-dev)](#12.1).

Sources: [tools/dev/package.json:1-30](), [package.json:14-19](), [scripts/guard.ts:1-144]()

## Packaging & Distribution (tools-pack)

The `tools-pack` CLI handles cross-platform distribution builds, installer generation, signing, and notarization across Linux, macOS, and Windows [tools/pack/package.json:1-40](). It coordinates with `electron-builder` and binary patching tools to produce validated release assets. This includes generating Linux AppImages, macOS DMGs, and Windows NSIS installers.

For detailed workflows on AppImage, DMG, NSIS, and container packaging, see [Packaging & Distribution (tools-pack)](#12.2).

Sources: [tools/pack/package.json:1-40]()

## CI, Release Pipelines & Notifications

Continuous integration gates, release beta/stable pipelines, and packaged smoke tests are managed through GitHub Actions workflows located in `.github/workflows/` [e2e/tests/packaged-smoke-workflow.test.ts:28-116](). The CI gate (`ci.yml`) [.github/workflows/ci.yml:1-173]() uses `scopes.py` [e2e/tests/packaged-smoke-workflow.test.ts:105]() and `runners.py` [e2e/tests/packaged-smoke-workflow.test.ts:106]() to resolve validation workloads and runner profiles. The release engine (`tools/release`) handles backporting, patch-release automation, and progressive release notifications, including Feishu cards [e2e/tests/packaged-smoke-workflow.test.ts:85-93]().

For details on the CI gate, release artifacts, and Feishu release integration, see [CI, Release Pipelines & Notifications](#12.3).

Sources: [package.json:1-44](), [e2e/package.json:1-41](), [e2e/tests/packaged-smoke-workflow.test.ts:28-116](), [e2e/tests/packaged-smoke-workflow.test.ts:85-93](), [e2e/tests/packaged-smoke-workflow.test.ts:105-106](), [e2e/tests/packaged-smoke-workflow.test.ts:107-108](), [.github/workflows/ci.yml:1-173](), [.github/workflows/release-stable.yml:1-157]()

## Testing & E2E

Testing across the repository spans unit test suites (`vitest` in `apps/*/tests`) [apps/daemon/package.json:33](), UI end-to-end tests (`playwright` in `e2e/ui`) [e2e/package.json:12-18](), packaged smoke specs [e2e/tests/packaged-smoke-workflow.test.ts:1-4183](), visual regression checks, and mock agent replay harnesses. The `e2e` workspace [e2e/package.json:1-41]() contains the Playwright configuration and test suites.

For a comprehensive guide to test suites, fixtures, and execution scripts, see [Testing & E2E](#12.4).

Sources: [e2e/package.json:1-41](), [apps/daemon/package.json:28-34](), [apps/web/package.json:23-29](), [e2e/tests/packaged-smoke-workflow.test.ts:1-4183]()

## MCP Server & External Integration

The daemon embeds a Model Context Protocol (MCP) server (`od mcp` stdio server) that proxies read and write tools to the daemon HTTP API [apps/daemon/package.json:8-10](). This enables trusted external agent environments (such as Claude Code and Cursor) to query project structures and manipulate design artifacts securely. The `@open-design/agui-adapter` package [apps/daemon/package.json:40]() facilitates compatibility with CopilotKit/agent-protocol.

For protocol specifications, tool definitions, and CopilotKit integration, see [MCP Server & External Integration](#12.5).

Sources: [apps/daemon/package.json:8-10](), [apps/daemon/package.json:38](), [apps/daemon/package.json:40]()

## Docker, Helm & Cloud Deployment

Server-side deployments are supported via standalone Alpine container images, multi-container `docker-compose` topologies, and Kubernetes Helm chart templates (`charts/open-design/`). The `deploy/` directory contains assets for AWS and Azure deployments.

For container configurations, environment guards, and deployment assets, see [Docker, Helm & Cloud Deployment](#12.6).

Sources: [package.json:1-44]()

## Infrastructure Code Entity Mapping

The diagram below connects natural language infrastructure domains to their precise code entity implementations in the monorepo.

**Infrastructure Entity Mapping Diagram**
```mermaid
graph LR
  subgraph "Infrastructure Domain"
    ID_DEV["Development Lifecycle"]
    ID_PACK["Packaging & Distribution"]
    ID_CONTRACTS["Type Contracts"]
    ID_TESTS["E2E Test Suite"]
    ID_CI_CD["CI/CD Workflows"]
    ID_MCP["MCP Server"]
  end

  subgraph "Code Entity Space"
    CE_DEV["tools/dev/src/index.ts"]
    CE_PACK["tools/pack/package.json"]
    CE_CONTRACTS["packages/contracts/package.json"]
    CE_TESTS["e2e/package.json"]
    CE_CI_YML[".github/workflows/ci.yml"]
    CE_RELEASE_YML[".github/workflows/release-stable.yml"]
    CE_MCP_TS["apps/daemon/src/mcp.ts"]
  end

  ID_DEV --> CE_DEV
  ID_PACK --> CE_PACK
  ID_CONTRACTS --> CE_CONTRACTS
  ID_TESTS --> CE_TESTS
  ID_CI_CD --> CE_CI_YML
  ID_CI_CD --> CE_RELEASE_YML
  ID_MCP --> CE_MCP_TS
```
Sources: [tools/dev/package.json:1-30](), [tools/pack/package.json:1-40](), [packages/contracts/package.json:1-108](), [e2e/package.json:1-41](), [.github/workflows/ci.yml:1-173](), [.github/workflows/release-stable.yml:1-157](), [apps/daemon/package.json:8-10]()

---


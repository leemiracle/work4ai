<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 2 Monorepo Structure · fetched 2026-11-16 -->

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.claude/rules/server-apps.md](.claude/rules/server-apps.md)
- [.server-changes/README.md](.server-changes/README.md)
- [CHANGESETS.md](CHANGESETS.md)
- [apps/webapp/app/components/BlankStatePanels.tsx](apps/webapp/app/components/BlankStatePanels.tsx)
- [apps/webapp/app/components/SetupCommands.tsx](apps/webapp/app/components/SetupCommands.tsx)
- [apps/webapp/app/components/StaleAssetRecovery.test.ts](apps/webapp/app/components/StaleAssetRecovery.test.ts)
- [apps/webapp/app/components/StaleAssetRecovery.tsx](apps/webapp/app/components/StaleAssetRecovery.tsx)
- [apps/webapp/app/entry.server.tsx](apps/webapp/app/entry.server.tsx)
- [apps/webapp/app/root.tsx](apps/webapp/app/root.tsx)
- [apps/webapp/app/routes/_app.@.orgs.$organizationSlug.$.tsx](apps/webapp/app/routes/_app.@.orgs.$organizationSlug.$.tsx)
- [apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts](apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts)
- [apps/webapp/app/routes/logout.tsx](apps/webapp/app/routes/logout.tsx)
- [apps/webapp/app/routes/resources.impersonation_.view-as.ts](apps/webapp/app/routes/resources.impersonation_.view-as.ts)
- [apps/webapp/app/services/adminOrigin.server.ts](apps/webapp/app/services/adminOrigin.server.ts)
- [apps/webapp/app/services/auth.server.ts](apps/webapp/app/services/auth.server.ts)
- [apps/webapp/app/services/authUser.ts](apps/webapp/app/services/authUser.ts)
- [apps/webapp/app/services/emailAuth.server.tsx](apps/webapp/app/services/emailAuth.server.tsx)
- [apps/webapp/app/services/gitHubAuth.server.ts](apps/webapp/app/services/gitHubAuth.server.ts)
- [apps/webapp/app/services/magicLinkOrigin.server.test.ts](apps/webapp/app/services/magicLinkOrigin.server.test.ts)
- [apps/webapp/app/services/magicLinkOrigin.server.ts](apps/webapp/app/services/magicLinkOrigin.server.ts)
- [apps/webapp/app/services/session.server.ts](apps/webapp/app/services/session.server.ts)
- [apps/webapp/app/v3/services/verifyDeploymentImage.server.ts](apps/webapp/app/v3/services/verifyDeploymentImage.server.ts)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/server.ts](apps/webapp/server.ts)
- [apps/webapp/test/emailAuthVerify.test.ts](apps/webapp/test/emailAuthVerify.test.ts)
- [apps/webapp/test/verifyDeploymentImage.test.ts](apps/webapp/test/verifyDeploymentImage.test.ts)
- [package.json](package.json)
- [patches/@changesets__assemble-release-plan@5.2.4.patch](patches/@changesets__assemble-release-plan@5.2.4.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [turbo.json](turbo.json)

</details>



This page explains the organization of the `trigger.dev` monorepo workspace, including applications, public packages, internal packages, and integrations, and how they are coordinated across the build and release pipelines [package.json:4-8](). 

As a PARENT page, this section provides a high-level overview of workspace architecture, build orchestration via Turborepo [turbo.json:3-84](), dependency management via pnpm [package.json:4-8](), and release versioning via Changesets [.changeset/config.json:1-23](). For deep technical details, refer to the child pages:
- [Package Organization](#2.1) — Workspace structure (`apps/*`, `packages/*`, `internal-packages/*`, `integrations/*`) and package responsibilities [package.json:4-8]().
- [Build System and Turborepo](#2.2) — Turborepo task pipelines, caching strategies, and configuration [turbo.json:3-84]().
- [Dependency Management](#2.3) — pnpm workspace setup, dependency overrides, patched dependencies, and pinning [pnpm-lock.yaml:7-137]().
- [Versioning and Releases](#2.4) — Changesets versioning workflow and release automation [.changeset/config.json:1-23]().

---

## Monorepo Coordination Technologies

The repository coordinates its workspaces using three core tooling layers:

| Technology | Purpose | Configuration Location |
| :--- | :--- | :--- |
| **pnpm workspaces** | Manages monorepo packages, local linking, and hoisting rules | `package.json` [package.json:4-8]() and `pnpm-lock.yaml` [pnpm-lock.yaml:1-137]() |
| **Turborepo** | Orchestrates parallelized tasks, caching, and dependency graphs | `turbo.json` [turbo.json:3-84]() and root `package.json` [package.json:10-59]() |
| **Changesets** | Manages multi-package versioning, changelogs, and publishing | `.changeset/config.json` [.changeset/config.json:1-23]() |

Sources: [package.json:4-8](), [package.json:10-59](), [pnpm-lock.yaml:1-137](), [turbo.json:3-84](), [.changeset/config.json:1-23]()

---

## Directory Structure and Workspace Layout

The repository segregates deployable services, client SDKs, internal execution engines, and integration libraries into dedicated workspace folders [package.json:4-8]().

Title: "Monorepo Directory Structure"
```mermaid
graph TB
    subgraph "RootWorkspace"
        Root["triggerdotdev Monorepo"]
    end

    subgraph "DeployableApplications"
        Root --> Apps["apps"]
        Apps --> Webapp["webapp [apps/webapp/package.json:3-3]"]
        Apps --> Supervisor["supervisor [apps/supervisor/package.json:3-3]"]
    end

    subgraph "PublicPackages"
        Root --> Packages["packages"]
        Packages --> SDK["@trigger.dev/sdk [packages/trigger-sdk/package.json:2-3]"]
        Packages --> CLI["cli-v3 [packages/cli-v3/package.json:2-3]"]
        Packages --> Core["@trigger.dev/core [packages/core/package.json:2-3]"]
    end

    subgraph "InternalPackages"
        Root --> Internal["internal-packages"]
        Internal --> Database["@trigger.dev/database [package.json:62-62]"]
        Internal --> RunEngine["@internal/run-engine [apps/webapp/package.json:68-68]"]
        Internal --> RunOpsDB["@internal/run-ops-database [apps/webapp/package.json:70-70]"]
    end
```

- **`apps/`**: Deployable server applications including the Remix-based `webapp` control plane [apps/webapp/package.json:3-3]() and the workload manager `supervisor` [apps/supervisor/package.json:3-3]().
- **`packages/`**: Published client-facing packages such as `@trigger.dev/sdk` [apps/webapp/package.json:137-137](), `cli-v3`, and `@trigger.dev/core` [apps/webapp/package.json:130-130]().
- **`internal-packages/`**: Domain libraries shared across applications that are not published externally, such as `@internal/run-engine` [apps/webapp/package.json:68-68](), `@internal/run-ops-database` [apps/webapp/package.json:70-70](), and `@trigger.dev/database` [package.json:62-62]().
- **`integrations/`**: Third-party framework and service adapters [package.json:7-7]().

Sources: [package.json:4-8](), [apps/webapp/package.json:3-137](), [apps/supervisor/package.json:3-3](), [package.json:62-62]()

---

## System Entity to Code Entity Mapping

This diagram bridges natural language architectural concepts to the exact workspace packages and internal modules that implement them.

Title: "System Entity to Code Entity Mapping"
```mermaid
graph TD
    subgraph "DeveloperAPI"
        TaskDef["task() function"]
        CLI_Cmd["trigger CLI commands"]
    end

    subgraph "MonorepoPackages"
        SDK["@trigger.dev/sdk"]
        CLI_Pkg["cli-v3"]
        Core_Pkg["@trigger.dev/core"]
    end

    subgraph "PlatformServices"
        Webapp["webapp [apps/webapp/package.json:3-3]"]
        Supervisor["supervisor [apps/supervisor/package.json:3-3]"]
        RunEngine["@internal/run-engine [apps/webapp/package.json:68-68]"]
        DB["@trigger.dev/database [package.json:62-62]"]
        RunOpsDB["@internal/run-ops-database [apps/webapp/package.json:70-70]"]
    end

    TaskDef -->|"exported by"| SDK
    CLI_Cmd -->|"entry from terminal"| CLI_Pkg
    SDK -->|"depends on"| Core_Pkg
    Webapp -->|"imports and uses"| RunEngine
    Webapp -->|"imports"| Core_Pkg
    Webapp -->|"stores data in"| DB
    Webapp -->|"references for state and ops"| RunOpsDB
    Supervisor -->|"coordinates with"| Webapp
    Supervisor -->|"uses"| Core_Pkg
```

Sources: [apps/webapp/package.json:3-135](), [apps/supervisor/package.json:3-3](), [package.json:62-62]()

---

## Sub-Topic Summaries

For detailed sub-topic exploration, consult the dedicated child pages:
- **Package Organization**: For complete workspace directory breakdowns (`apps/*`, `packages/*`, `internal-packages/*`, `integrations/*`), see [Package Organization](#2.1).
- **Build System and Turborepo**: For details on pipeline execution, dependency graphs (`dependsOn`), and caching in `turbo.json`, see [Build System and Turborepo](#2.2).
- **Dependency Management**: For details on workspace resolution, dependency overrides, and patched modules in `pnpm-lock.yaml`, see [Dependency Management](#2.3).
- **Versioning and Releases**: For details on Changesets configuration (`.changeset/config.json`) and release automation scripts, see [Versioning and Releases](#2.4).

Sources: [package.json:4-8](), [turbo.json:3-84](), [pnpm-lock.yaml:7-137](), [.changeset/config.json:1-23]()

---


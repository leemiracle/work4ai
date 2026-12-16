# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md](.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md)
- [.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md](.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.deepsec/package.json](.deepsec/package.json)
- [.deepsec/pnpm-lock.yaml](.deepsec/pnpm-lock.yaml)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [apps/api/package.json](apps/api/package.json)
- [apps/kortix-sandbox-agent-server/bun.lock](apps/kortix-sandbox-agent-server/bun.lock)
- [apps/kortix-sandbox-agent-server/package.json](apps/kortix-sandbox-agent-server/package.json)
- [apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs](apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs)
- [apps/llm-gateway/package.json](apps/llm-gateway/package.json)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/package.json](apps/web/package.json)
- [apps/white-label/lumen/package.json](apps/white-label/lumen/package.json)
- [apps/white-label/lumen/src/app/app/settings/account/page.tsx](apps/white-label/lumen/src/app/app/settings/account/page.tsx)
- [infra/scripts/install-trivy.sh](infra/scripts/install-trivy.sh)
- [package.json](package.json)
- [packages/agent-tunnel/package.json](packages/agent-tunnel/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [tests/README.md](tests/README.md)
- [tests/e2e/helpers/inbox.ts](tests/e2e/helpers/inbox.ts)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/unit/install-trivy.test.ts](tests/unit/install-trivy.test.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)

</details>



## Purpose and scope

Kortix CompanyOS is an open-source, cloud-native agent harness platform. It provides the infrastructure around custom agents built on pi: agents run in sessions on their own cloud computers, can be started by people or events, and retain state between turns. This page introduces the system and repository at a high level; the linked child pages cover implementation details. [README.md:8-22]()

Sources: `README.md`

## CompanyOS at a glance

People interact with **My Kortix** and other entry points, while events can start agents without a person at the keyboard. Work is carried out by agent sessions, each with its own cloud computer; persistent state and reviewable changes connect that work back to the company’s repositories and tools. [README.md:14-22] [README.md:45-56] [README.md:59-76]()

**Diagram: From company work to repository concepts**

```mermaid
flowchart LR
    People["People and teammates"] --> MyKortix["My Kortix"]
    Events["Schedules, webhooks, and tool events"] --> Triggers["Triggers"]
    MyKortix --> Sessions["Agent sessions"]
    Triggers --> Sessions
    Sessions --> Pi["Custom pi agents"]
    Sessions --> Computer["Own cloud computer"]
    Sessions --> State["Repo, Drive, /workspace, session record"]
    State --> Changes["Change request"]
    Changes --> Review["Person approves"]
```

Sources: `README.md`

In codebase terms, the root package identifies the repository as `kortix`, and its scripts expose development and test entry points. The web application is registered as `Kortix-Computer-Frontend`; the API package is `kortix-api` and declares workspace dependencies on packages including `@kortix/db`, `@kortix/api-contract`, and `@kortix/llm-gateway`. [package.json:1-4] [package.json:7-22] [apps/web/package.json:1-10] [apps/api/package.json:1-4] [apps/api/package.json:24-42]()

**Diagram: Product names mapped to repository entities**

```mermaid
flowchart LR
    CompanyOS["Kortix CompanyOS"] --> Root["package.json: kortix"]
    WebSurface["Web application"] --> WebPackage["apps/web/package.json: Kortix-Computer-Frontend"]
    APIService["API service"] --> ApiPackage["apps/api/package.json: kortix-api"]
    DataLayer["Shared data package"] --> DbPackage["@kortix/db"]
    Contracts["API contract package"] --> ContractPackage["@kortix/api-contract"]
    ModelGateway["LLM gateway package"] --> GatewayPackage["@kortix/llm-gateway"]
    ApiPackage --> DbPackage
    ApiPackage --> ContractPackage
    ApiPackage --> GatewayPackage
```

Sources: `package.json`, `apps/web/package.json`, `apps/api/package.json`

## Repository map

The repository is organized as a multi-package codebase: root scripts coordinate development, builds, tests, and database migrations, while applications and reusable packages have their own package definitions. The root package also pins the package manager and defines dependency overrides and patches in the lockfile. [package.json:4-45] [package.json:67-75] [pnpm-lock.yaml:7-13] [pnpm-lock.yaml:109-130]()

| Area | Role in the system | Details |
|---|---|---|
| `apps/*` | Product and service applications, including the API and web app. [apps/api/package.json:1-4] [apps/web/package.json:1-4]() | See [Repository Layout & Workspace Tooling](#1.1). |
| `packages/*` | Shared packages consumed by applications, such as `@kortix/db`, `@kortix/api-contract`, and `@kortix/llm-gateway`. [apps/api/package.json:34-42]() | See [Repository Layout & Workspace Tooling](#1.1). |
| Root scripts | Common commands for local development, app development, tests, and migrations. [package.json:4-45]() | See [Repository Layout & Workspace Tooling](#1.1) and [Getting Started & Local Development](#1.2). |
| `kortix.yaml` and workspace concepts | Manifest and product concepts described in the child-page scope. | See [Core Concepts: Workspace, Session, Manifest](#1.3). |

Sources: `package.json`, `apps/api/package.json`, `apps/web/package.json`, `pnpm-lock.yaml`

## How to navigate this wiki

This parent page is an orientation, not a service-by-service reference. Start with the repository guide to understand the workspace and its tooling, use the local-development guide to run the stack, and read the core-concepts guide for the product’s manifest, workspaces, and sessions.

| Child page | Use it for |
|---|---|
| [Repository Layout & Workspace Tooling](#1.1) | pnpm workspace, applications and packages, root scripts, versioning, and patches. |
| [Getting Started & Local Development](#1.2) | `dev-local.sh`, local services, worktrees, and environment configuration. |
| [Core Concepts: Workspace, Session, Manifest](#1.3) | `kortix.yaml`, workspaces and projects, sessions, change requests, skills, and connectors. |

The root package provides `pnpm test`, `pnpm check`, and `pnpm dev` entry points; the package scripts identify the principal application packages and their own development commands. [package.json:7-22] [package.json:34-45]()

Sources: `package.json`, `apps/api/package.json`, `apps/web/package.json`

---

# Page: Repository Layout & Workspace Tooling

# Repository Layout & Workspace Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md](.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md)
- [.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md](.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md)
- [.deepsec/package.json](.deepsec/package.json)
- [.deepsec/pnpm-lock.yaml](.deepsec/pnpm-lock.yaml)
- [VERSION](VERSION)
- [apps/api/package.json](apps/api/package.json)
- [apps/kortix-sandbox-agent-server/bun.lock](apps/kortix-sandbox-agent-server/bun.lock)
- [apps/kortix-sandbox-agent-server/package.json](apps/kortix-sandbox-agent-server/package.json)
- [apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs](apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs)
- [apps/llm-gateway/package.json](apps/llm-gateway/package.json)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/package.json](apps/web/package.json)
- [apps/white-label/lumen/package.json](apps/white-label/lumen/package.json)
- [apps/white-label/lumen/src/app/app/settings/account/page.tsx](apps/white-label/lumen/src/app/app/settings/account/page.tsx)
- [infra/scripts/install-trivy.sh](infra/scripts/install-trivy.sh)
- [package.json](package.json)
- [packages/agent-tunnel/package.json](packages/agent-tunnel/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [tests/e2e/helpers/inbox.ts](tests/e2e/helpers/inbox.ts)
- [tests/unit/install-trivy.test.ts](tests/unit/install-trivy.test.ts)

</details>



## Purpose and Scope
This page details the monorepo architecture, package organization, workspace configuration, root script orchestration, and supply-chain hardening policies used across the Kortix CompanyOS codebase. CompanyOS is structured as a pnpm workspace monorepo uniting multiple frontend clients, backend services, core domain packages, and sandbox tooling.

---

## Workspace Layout & Package Topologies
The monorepo uses `pnpm` workspaces to manage internal package interdependencies and external dependencies. Workspace patterns are defined in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-6] and include root applications (`apps/*`), white-label variants (`apps/white-label/*`), shared core libraries (`packages/*`), and end-to-end or integration suites (`tests`).

```mermaid
graph TD
    Root["RootWorkspace (.)"] --> Apps["apps/*"]
    Root --> Packages["packages/*"]
    Root --> WhiteLabel["apps/white-label/*"]
    Root --> TestSuites["tests"]

    Apps --> Api["kortix-api (apps/api)"]
    Apps --> Web["Kortix-Computer-Frontend (apps/web)"]
    Apps --> SandboxDaemon["kortixd (apps/kortix-sandbox-agent-server)"]
    Apps --> Mobile["Mobile (apps/mobile)"]
    Apps --> Cli["CLI (apps/cli)"]

    Packages --> Shared["@kortix/shared"]
    Packages --> Db["@kortix/db"]
    Packages --> Sdk["@kortix/sdk"]
    Packages --> Tunnel["@kortix/agent-tunnel"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Api fill:none,stroke:#000,stroke-width:1px
    style Web fill:none,stroke:#000,stroke-width:1px
    style SandboxDaemon fill:none,stroke:#000,stroke-width:1px
    style Db fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Workspace structural topology linking root management to `apps/*` and `packages/*` entities.*

Sources: `pnpm-workspace.yaml:1-6`, `apps/api/package.json:1-84`, `apps/web/package.json:1-169`, `apps/kortix-sandbox-agent-server/package.json:1-63`

---

## Root Scripts & Task Orchestration
The root `package.json` coordinates cross-package execution, database migrations, security checks, and localized multi-service startup scripts [package.json:4-46]. Developers invoke these workflows via `pnpm` or `bun`.

| Root Script | Target / Command | Description |
| :--- | :--- | :--- |
| `dev` | `bash scripts/dev-local.sh` [package.json:7]() | Boots the local development stack (Supabase, API, web frontend, proxy). |
| `worktree` | `bun run scripts/worktree/cli.ts` [package.json:9]() | Manages git worktree environments for parallel agent execution. |
| `migrate` | `pnpm --filter @kortix/db migrate` [package.json:40]() | Executes database schema migrations via Drizzle/migration runner. |
| `cli:bundle` | `pnpm --filter @kortix/cli bundle` [package.json:27]() | Bundles the standalone Kortix CLI tool. |
| `secrets:check` | `bash scripts/check-env-encrypted.sh` [package.json:6]() | Verifies that environment configurations and secrets are properly encrypted via `dotenvx`. |
| `nuke` | `bash scripts/nuke-local.sh` [package.json:31]() | Resets all local containers, volumes, and workspace artifacts. |

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant RootPkg as "package.json (Root)"
    participant Script as "dev-local.sh"
    participant FilterApi as "pnpm --filter kortix-api"
    participant FilterWeb as "Kortix-Computer-Frontend"

    Dev->>RootPkg: "pnpm dev"
    RootPkg->>Script: "bash scripts/dev-local.sh"
    Script->>FilterApi: "Spawns bun --hot src/index.ts"
    Script->>FilterWeb: "Spawns next dev --port 3000"
    FilterApi-->>Dev: "API Service Ready (Port 8008)"
    FilterWeb-->>Dev: "Frontend Ready (Port 3000)"
```
*Figure 2: Execution pipeline for root orchestration script `dev` routing commands to workspace applications.*

Sources: `package.json:4-46`, `apps/api/package.json:8-12`, `apps/web/package.json:7-10`

---

## Supply-Chain Hardening, Versioning & Patches
To prevent supply-chain attacks (such as malicious compromise of transient dependencies), `pnpm-workspace.yaml` enforces strict security constraints [pnpm-workspace.yaml:7-112]:

- **Release Age Restrictions**: `minimumReleaseAge: 4320` enforces a 72-hour cooldown before newly published package versions become resolvable, mitigating rapid account-takeover distribution [pnpm-workspace.yaml:11-15].
- **Build Script Restrictions**: `dangerouslyAllowAllBuilds: false` blocks lifecycle scripts globally, permitting execution only for an explicit allowlist (`onlyBuiltDependencies`), including `esbuild`, `sharp`, `electron`, and `@swc/core` [pnpm-workspace.yaml:22-49].
- **Patched Dependencies**: The repository maintains deterministic resolutions and targeted hotfixes through `patchedDependencies` in root `pnpm-lock.yaml` [pnpm-lock.yaml:109-131]. Patches are stored under `patches/` and applied automatically during installation for packages like `undici@8.12.2`, `next@16.4.2`, and `postgres@3.4.9` [pnpm-lock.yaml:116-130].

Sources: `pnpm-workspace.yaml:7-112`, `pnpm-lock.yaml:109-131`, `apps/kortix-sandbox-agent-server/package.json:58-61`

---

# Page: Getting Started & Local Development

# Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dotenvx-secrets/SKILL.md](.agents/skills/dotenvx-secrets/SKILL.md)
- [.agents/skills/genui/references/plan-4-web.md](.agents/skills/genui/references/plan-4-web.md)
- [.agents/skills/kortix-presentation/SKILL.md](.agents/skills/kortix-presentation/SKILL.md)
- [.agents/skills/kortix-presentation/evals/evals.json](.agents/skills/kortix-presentation/evals/evals.json)
- [.agents/skills/learnings/entries/2026-08-26T023903Z-a-non-prod-secrets-profile-must-never-hold-a-production-reac.md](.agents/skills/learnings/entries/2026-08-26T023903Z-a-non-prod-secrets-profile-must-never-hold-a-production-reac.md)
- [.agents/skills/learnings/entries/2026-10-08T203527Z-after-a-region-switch-move-every-reader-of-the-env-blobs-in.md](.agents/skills/learnings/entries/2026-10-08T203527Z-after-a-region-switch-move-every-reader-of-the-env-blobs-in.md)
- [.agents/skills/learnings/entries/2026-10-11T004250Z-start-a-local-supabase-project-only-with-the-repo-s-pinned-s.md](.agents/skills/learnings/entries/2026-10-11T004250Z-start-a-local-supabase-project-only-with-the-repo-s-pinned-s.md)
- [.agents/skills/learnings/entries/2026-10-21T111814Z-run-next-dev-on-turbopack-not-webpack-webpack-dev-ignores-ev.md](.agents/skills/learnings/entries/2026-10-21T111814Z-run-next-dev-on-turbopack-not-webpack-webpack-dev-ignores-ev.md)
- [.agents/skills/learnings/entries/2026-11-07T152510Z-treat-a-dotenvx-value-that-still-starts-with-encrypted-as-a.md](.agents/skills/learnings/entries/2026-11-07T152510Z-treat-a-dotenvx-value-that-still-starts-with-encrypted-as-a.md)
- [.agents/skills/learnings/entries/2026-11-07T153129Z-never-run-dotenvx-protect-from-a-hook-or-script-install-it-o.md](.agents/skills/learnings/entries/2026-11-07T153129Z-never-run-dotenvx-protect-from-a-hook-or-script-install-it-o.md)
- [.agents/skills/learnings/entries/2026-11-10T151214Z-reclaim-idle-worktrees-and-their-build-output-automatically.md](.agents/skills/learnings/entries/2026-11-10T151214Z-reclaim-idle-worktrees-and-their-build-output-automatically.md)
- [.agents/skills/learnings/entries/2026-11-10T154914Z-cap-active-caches-by-size-not-only-idle-ones-schedule-cleanu.md](.agents/skills/learnings/entries/2026-11-10T154914Z-cap-active-caches-by-size-not-only-idle-ones-schedule-cleanu.md)
- [.agents/skills/worktree/SKILL.md](.agents/skills/worktree/SKILL.md)
- [apps/api/.env](apps/api/.env)
- [apps/api/.env.dev](apps/api/.env.dev)
- [apps/api/.env.prod](apps/api/.env.prod)
- [apps/api/.env.staging](apps/api/.env.staging)
- [apps/api/scripts/test.env](apps/api/scripts/test.env)
- [apps/api/scripts/test.sh](apps/api/scripts/test.sh)
- [apps/api/src/platform/providers/autostop-backstop.test.ts](apps/api/src/platform/providers/autostop-backstop.test.ts)
- [apps/api/src/platform/providers/daytona.test.ts](apps/api/src/platform/providers/daytona.test.ts)
- [apps/web/scripts/dev-server.test.ts](apps/web/scripts/dev-server.test.ts)
- [scripts/dev-local.sh](scripts/dev-local.sh)
- [scripts/e2e-secrets-envs.sh](scripts/e2e-secrets-envs.sh)
- [scripts/secrets-envs-separation.py](scripts/secrets-envs-separation.py)
- [scripts/secrets-file-only.allowlist](scripts/secrets-file-only.allowlist)
- [scripts/secrets-shared-with-prod.allowlist](scripts/secrets-shared-with-prod.allowlist)
- [scripts/secrets-sm-excluded.allowlist](scripts/secrets-sm-excluded.allowlist)
- [scripts/secrets-sm-parity.py](scripts/secrets-sm-parity.py)
- [scripts/secrets-sm-quarantine.allowlist](scripts/secrets-sm-quarantine.allowlist)
- [scripts/worktree/README.md](scripts/worktree/README.md)
- [scripts/worktree/__tests__/autoclean-cap-pressure.test.ts](scripts/worktree/__tests__/autoclean-cap-pressure.test.ts)
- [scripts/worktree/__tests__/autoclean-git.test.ts](scripts/worktree/__tests__/autoclean-git.test.ts)
- [scripts/worktree/__tests__/autoclean-schedule.test.ts](scripts/worktree/__tests__/autoclean-schedule.test.ts)
- [scripts/worktree/__tests__/autoclean.test.ts](scripts/worktree/__tests__/autoclean.test.ts)
- [scripts/worktree/__tests__/contract.test.ts](scripts/worktree/__tests__/contract.test.ts)
- [scripts/worktree/__tests__/git.test.ts](scripts/worktree/__tests__/git.test.ts)
- [scripts/worktree/__tests__/launch-env.test.ts](scripts/worktree/__tests__/launch-env.test.ts)
- [scripts/worktree/__tests__/list-view.test.ts](scripts/worktree/__tests__/list-view.test.ts)
- [scripts/worktree/__tests__/pure.test.ts](scripts/worktree/__tests__/pure.test.ts)
- [scripts/worktree/__tests__/supabase-version.test.ts](scripts/worktree/__tests__/supabase-version.test.ts)
- [scripts/worktree/__tests__/sweep.test.ts](scripts/worktree/__tests__/sweep.test.ts)
- [scripts/worktree/cli.ts](scripts/worktree/cli.ts)
- [scripts/worktree/lib.ts](scripts/worktree/lib.ts)
- [scripts/worktree/lib/autoclean-git.ts](scripts/worktree/lib/autoclean-git.ts)
- [scripts/worktree/lib/autoclean.ts](scripts/worktree/lib/autoclean.ts)
- [scripts/worktree/lib/deps.ts](scripts/worktree/lib/deps.ts)
- [scripts/worktree/lib/exec.ts](scripts/worktree/lib/exec.ts)
- [scripts/worktree/lib/git.ts](scripts/worktree/lib/git.ts)
- [scripts/worktree/lib/launch-env.ts](scripts/worktree/lib/launch-env.ts)
- [scripts/worktree/lib/list-view.ts](scripts/worktree/lib/list-view.ts)
- [scripts/worktree/lib/live.ts](scripts/worktree/lib/live.ts)
- [scripts/worktree/lib/migrate.ts](scripts/worktree/lib/migrate.ts)
- [scripts/worktree/lib/ports.ts](scripts/worktree/lib/ports.ts)
- [scripts/worktree/lib/registry.ts](scripts/worktree/lib/registry.ts)
- [scripts/worktree/lib/services.ts](scripts/worktree/lib/services.ts)
- [scripts/worktree/lib/supabase-cli.ts](scripts/worktree/lib/supabase-cli.ts)
- [scripts/worktree/lib/supabase.ts](scripts/worktree/lib/supabase.ts)
- [scripts/worktree/lib/sweep.ts](scripts/worktree/lib/sweep.ts)
- [scripts/worktree/lib/term.ts](scripts/worktree/lib/term.ts)
- [tests/bin/package-quality.ts](tests/bin/package-quality.ts)
- [tests/migration/credit-lifetime-rollup.test.ts](tests/migration/credit-lifetime-rollup.test.ts)
- [tests/migration/credit-rpc-overloads.test.ts](tests/migration/credit-rpc-overloads.test.ts)
- [tests/migration/usage-breakdown-ledger-type.test.ts](tests/migration/usage-breakdown-ledger-type.test.ts)
- [tests/migration/wallet-ledger.test.ts](tests/migration/wallet-ledger.test.ts)
- [tests/migration/worktree-migrate.test.ts](tests/migration/worktree-migrate.test.ts)
- [tests/package.json](tests/package.json)
- [tests/src/flows/preview-proxy.flow.ts](tests/src/flows/preview-proxy.flow.ts)
- [tests/unit/secrets-envs-separation.test.ts](tests/unit/secrets-envs-separation.test.ts)
- [tests/unit/test-runner-contract.test.ts](tests/unit/test-runner-contract.test.ts)

</details>



## Purpose and Scope
This page details the local development harness for the Kortix CompanyOS platform. It covers bootstrap orchestration via `scripts/dev-local.sh`, encrypted configuration management using `dotenvx`, and isolated multi-instance development using `pnpm worktree` (`scripts/worktree/cli.ts`). 

---

## Local Stack Initialization (`dev-local.sh`)

The local development lifecycle is orchestrated by `scripts/dev-local.sh`. Running this script initializes environment secrets, checks dependencies, configures public tunnel bindings for cloud sandboxes, and boots the backend API, frontend web server, and standalone LLM gateway.

When invoked, `load_local_env()` executes `dotenvx` to decrypt committed encrypted environment files (`apps/api/.env`, `apps/web/.env`) into process memory [scripts/dev-local.sh:38-61](). It defines local development feature flags (`KORTIX_LOCAL_DEV=1`) and sets up internal routing endpoints such as `NEXT_PUBLIC_BACKEND_URL` and the standalone LLM gateway proxy port (`LLM_GATEWAY_PROXY_PORT`) [scripts/dev-local.sh:63-90]().

To allow remote cloud-based sandboxes (e.g., Platinum/Daytona providers) to call back to the local environment, `ensure_dev_tunnel()` spawns a `cloudflared` HTTP/2 quick tunnel (`scripts/worktree/lib/services.ts`), storing the resulting public callback URL in a temporary file and verifying its health against `/v1/health` [scripts/dev-local.sh:111-130]().

```mermaid
graph TD
    A["DevInvocation"] --> B["load_local_env()"]
    B --> C["DotenvxDecrypt"]
    C --> D["ensure_dev_tunnel()"]
    D --> E["cloudflaredTunnel"]
    E --> F["startSupabaseDb()"]
    F --> G["ensureRuntimeArtifacts()"]
    G --> H["ApiAndWebBoot"]

    sub5["Code Entities"]
    B --- B_CODE["scripts/dev-local.sh:38-61"]
    D --- D_CODE["scripts/dev-local.sh:111-130"]
    E --- E_CODE["scripts/worktree/lib/services.ts:79-88"]
    G --- G_CODE["scripts/worktree/lib/services.ts:4-25"]
```
*Sources: `scripts/dev-local.sh:38-130](), `[scripts/worktree/lib/services.ts:4-88`()*

---

## Secrets & Environment Configuration (`dotenvx`)

CompanyOS stores default environment profiles securely within the repository using public-key encryption via `dotenvx`. The primary environment files—`apps/api/.env`, `apps/web/.env`, and profile-specific templates like `apps/api/.env.dev` and `apps/api/.env.prod`—contain ciphertext structures governed by a `DOTENV_PUBLIC_KEY` [apps/api/.env:1-5](), [apps/api/.env.dev:1-6](), [apps/api/.env.prod:1-6]().

```mermaid
graph LR
    A["EncryptedDotenvFiles"] -->|dotenvx get| B["PlaintextRuntimeEnv"]
    B -->|Export| C["BunApiProcess"]
    B -->|Export| D["NextWebProcess"]
    E[".env.local Overrides"] -->|Source Last| B

    sub5["Code Entities"]
    A --- A_CODE["apps/api/.env:1-30"]
    B --- B_CODE["scripts/dev-local.sh:49-61"]
    E --- E_CODE["scripts/dev-local.sh:92-101"]
```
*Sources: `apps/api/.env:1-30](), `[scripts/dev-local.sh:49-101`()*

Developers can override shared configuration parameters locally without modifying tracked files by supplying plaintext gitignored `.env.local` files inside `apps/api/` or `apps/web/`. These files are sourced last by `load_local_env()`, allowing personal provider sequencing, billing toggles, and customized API keys to take precedence [scripts/dev-local.sh:92-101]().

---

## Isolated Multi-Instance Development (`pnpm worktree`)

To run multiple feature branches concurrently without port or database collisions, CompanyOS provides a native worktree manager (`scripts/worktree/cli.ts`). Each worktree is assigned an incremental slot index `N`, which deterministically calculates isolated port boundaries (`base + N * 100`) for the Next.js web application, Bun API service, and auxiliary infrastructure [scripts/worktree/README.md:52-66]().

| Service | Slot 0 Port | Slot 1 Port | Code Symbol / Configuration |
| :--- | :--- | :--- | :--- |
| Web (Next.js) | `13000` | `13100` | `ports.web` (`scripts/worktree/lib/ports.ts`) |
| API (Bun) | `13008` | `13108` | `ports.api` (`scripts/worktree/lib/ports.ts`) |
| Supabase DB | `54322` (Shared) | `13422` (Full) | `primaryDb` / `createBranchDb` (`scripts/worktree/lib/branch-db.ts`) |

*Sources: `scripts/worktree/README.md:52-66](), `[scripts/worktree/cli.ts:1-126`()*

```mermaid
graph TD
    A["PnpmWorktreeCommand"] --> B["cli.ts Entrypoint"]
    B --> C["pickSlot()"]
    C --> D["computePorts()"]
    D --> E["ensureDeps()"]
    E --> F["ensureRuntimeArtifacts()"]
    F --> G["runMigrate()"]
    G --> H["StackBoot"]

    sub5["Code Entities"]
    B --- B_CODE["scripts/worktree/cli.ts:1-27"]
    C --- C_CODE["scripts/worktree/lib/registry.ts"]
    D --- D_CODE["scripts/worktree/lib/ports.ts"]
    F --- F_CODE["scripts/worktree/lib/services.ts:4-25"]
    G --- G_CODE["scripts/worktree/lib/migrate.ts"]
```
*Sources: `scripts/worktree/cli.ts:1-27](), `[scripts/worktree/lib/services.ts:4-25`()*

Worktrees operate under three database persistence tiers managed by `scripts/worktree/lib/branch-db.ts`:
1. **Shared Mode (Default)**: Connects to the primary local Supabase instance (`kortix-local`), minimizing memory consumption and container overhead [scripts/worktree/README.md:1-5]().
2. **Branch Database Mode (`--db`)**: Provisions an isolated PostgreSQL database inside the primary instance (`kortix_wt_<name>`) and executes schema migrations independently [scripts/worktree/README.md:6-8]().
3. **Full Supabase Mode (`--full-supabase`)**: Stands up a fully isolated multi-container Supabase stack with strided ports [scripts/worktree/README.md:8-10]().

Workspace state and registry metadata are persisted globally outside checkouts at `~/.kortix/worktrees/registry.json`, avoiding tracked directory pollution [scripts/worktree/README.md:74-78]().

---

# Page: Core Concepts: Workspace, Session, Manifest

# Core Concepts: Workspace, Session, Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md](.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md)
- [apps/api/src/__tests__/unit-connectors-parse.test.ts](apps/api/src/__tests__/unit-connectors-parse.test.ts)
- [apps/api/src/__tests__/unit-trigger-dsl.test.ts](apps/api/src/__tests__/unit-trigger-dsl.test.ts)
- [apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts](apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts)
- [apps/api/src/connectors/notify-session.test.ts](apps/api/src/connectors/notify-session.test.ts)
- [apps/api/src/connectors/notify-session.ts](apps/api/src/connectors/notify-session.ts)
- [apps/api/src/connectors/sync-built-catalog.integration.test.ts](apps/api/src/connectors/sync-built-catalog.integration.test.ts)
- [apps/api/src/projects/connectors.ts](apps/api/src/projects/connectors.ts)
- [apps/api/src/projects/git/branches-push-transient.test.ts](apps/api/src/projects/git/branches-push-transient.test.ts)
- [apps/api/src/projects/lib/commit-manifest-cas.test.ts](apps/api/src/projects/lib/commit-manifest-cas.test.ts)
- [apps/api/src/projects/lib/trigger-connector-sweep.ts](apps/api/src/projects/lib/trigger-connector-sweep.ts)
- [apps/api/src/projects/lib/trigger-manifest.ts](apps/api/src/projects/lib/trigger-manifest.ts)
- [apps/api/src/projects/lib/trigger-scheduler-state.ts](apps/api/src/projects/lib/trigger-scheduler-state.ts)
- [apps/api/src/projects/lib/triggers.test.ts](apps/api/src/projects/lib/triggers.test.ts)
- [apps/api/src/projects/lib/triggers.ts](apps/api/src/projects/lib/triggers.ts)
- [apps/api/src/projects/triggers.ts](apps/api/src/projects/triggers.ts)
- [apps/cli/src/__tests__/prompts-characterization.test.ts](apps/cli/src/__tests__/prompts-characterization.test.ts)
- [apps/cli/src/__tests__/scaffold.test.ts](apps/cli/src/__tests__/scaffold.test.ts)
- [apps/cli/src/agents.ts](apps/cli/src/agents.ts)
- [apps/cli/src/api/browser-auth.ts](apps/cli/src/api/browser-auth.ts)
- [apps/cli/src/banner.ts](apps/cli/src/banner.ts)
- [apps/cli/src/commands/init.ts](apps/cli/src/commands/init.ts)
- [apps/cli/src/prompts.ts](apps/cli/src/prompts.ts)
- [apps/cli/src/scaffold.ts](apps/cli/src/scaffold.ts)
- [apps/web/content/docs/developers.mdx](apps/web/content/docs/developers.mdx)
- [apps/web/public/schema/kortix.schema.json](apps/web/public/schema/kortix.schema.json)
- [apps/web/public/schema/kortix.v3.schema.json](apps/web/public/schema/kortix.v3.schema.json)
- [apps/web/src/lib/seo/content-timestamps.json](apps/web/src/lib/seo/content-timestamps.json)
- [packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts](packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts)
- [packages/manifest-schema/src/__tests__/validator.test.ts](packages/manifest-schema/src/__tests__/validator.test.ts)
- [packages/manifest-schema/src/constants.ts](packages/manifest-schema/src/constants.ts)
- [packages/manifest-schema/src/index.ts](packages/manifest-schema/src/index.ts)
- [packages/manifest-schema/src/index.v2.ts](packages/manifest-schema/src/index.v2.ts)
- [packages/manifest-schema/src/json-schema.ts](packages/manifest-schema/src/json-schema.ts)
- [packages/starter/scripts/generate-embedded.ts](packages/starter/scripts/generate-embedded.ts)
- [packages/starter/src/__tests__/embedded.test.ts](packages/starter/src/__tests__/embedded.test.ts)
- [packages/starter/src/index.test.ts](packages/starter/src/index.test.ts)
- [packages/starter/src/index.ts](packages/starter/src/index.ts)
- [packages/starter/src/root-fallback.test.ts](packages/starter/src/root-fallback.test.ts)
- [packages/starter/templates/base/kortix.yaml](packages/starter/templates/base/kortix.yaml)
- [packages/ui/src/session/tool/tools/bash-tool.test.tsx](packages/ui/src/session/tool/tools/bash-tool.test.tsx)

</details>



## Purpose and scope

This page explains the core resource model behind Kortix’s repository-based agent workflow: a workspace is backed by a Git repository, `kortix.yaml` declares project configuration, and sessions provide an execution context for agent work. It also describes how change requests, skills, triggers, connectors, and manifest validation fit into that model. [apps/web/content/docs/developers.mdx:20-27]() [packages/manifest-schema/src/index.ts:1-20]() [apps/api/src/projects/triggers.ts:1-5]()

Sources: [apps/web/content/docs/developers.mdx:20-27]() [packages/manifest-schema/src/index.ts:1-20]() [apps/api/src/projects/triggers.ts:1-5]()

## Workspace and project

A **workspace** is the user-facing name for a project backed by a Git repository. That repository has a `kortix.yaml` manifest at its root. In API objects and newer CLI output, the workspace identifier is `workspace_id`; older responses may expose the same identifier as `project_id`. The older CLI spellings—including `kortix projects`, `--project`, and `KORTIX_PROJECT_ID`—remain aliases for workspace terminology. [apps/web/content/docs/developers.mdx:20-20]() [apps/web/content/docs/developers.mdx:49-51]()

Workspace creation and access converge on the repository:

| Operation | Repository effect |
| --- | --- |
| `kortix init`, followed by `kortix ship` | Initializes and commits a repository, then pushes it to the workspace repository. |
| `kortix workspaces clone` | Clones the workspace repository through Kortix. |
| `kortix sessions new` | Starts a session whose agent works on a branch named for the session ID. |
| `kortix cr merge` | Merges the session branch into the repository’s default branch. |

[apps/web/content/docs/developers.mdx:22-27]()

The CLI can create a workspace from a starter or clone an existing workspace. A cloned repository receives `.kortix/link.json`; the CLI also installs a credential helper so ordinary `git pull` and `git push` work. Clone access requires `project.gitops.push`, which the documentation associates with the workspace Manager role; Members cannot clone through that path. [apps/web/content/docs/developers.mdx:49-66]() [apps/web/content/docs/developers.mdx:73-85]()

Sources: [apps/web/content/docs/developers.mdx:20-27]() [apps/web/content/docs/developers.mdx:49-66]() [apps/web/content/docs/developers.mdx:73-85]()

## `kortix.yaml` manifest

### Role and format

`kortix.yaml` is the repository-level configuration surface for an agent project. It registers resources such as skills, tools, commands, and extensions, and declares agents that enable registered resources by name. [apps/web/public/schema/kortix.schema.json:4-5]() The manifest format has no active version number: compatibility is intended to evolve through optional keys whose defaults preserve existing behavior. `kortix_version: 3` is obsolete and ignored with a warning; other retired-format values are errors. [packages/manifest-schema/src/index.ts:17-20]()

The manifest has both a public JSON Schema representation and an imperative validator. The JSON Schema is generated from shared constants and enums, while the imperative validator handles document-dependent checks that static schema rules cannot express, such as whether `default_agent` names a declared agent. [packages/manifest-schema/src/json-schema.ts:1-39]() The published schema is `apps/web/public/schema/kortix.schema.json`; the schema module notes that a compatibility-named `kortix.v3.schema.json` contains the same bytes. [packages/manifest-schema/src/json-schema.ts:13-20]()

Unknown keys are errors when writing the manifest, according to the public schema description; a running project ignores them. [apps/web/public/schema/kortix.schema.json:4-5]() The canonical schema package documents three validation entry points: CLI preflight during `kortix ship`, the backend change-request merge gate, and the CLI `kortix validate` command. Its validator is described as pure: it accepts YAML text or an object and returns a structured result without database or filesystem I/O. [packages/manifest-schema/src/index.ts:1-15]()

| Manifest concern | What it describes |
| --- | --- |
| `project` | Project name and human-readable description; a manifest change to the name can rename the project. |
| `default_agent` | Agent selected when a session or trigger names none, subject to the declared-agent and enablement rules. |
| `env` | Names of expected secrets; secret values are stored in the platform rather than in the manifest. |
| `imports` | YAML files or folders whose collections merge into the manifest. |
| `triggers` | Trigger definitions stored in the repository; runtime state is stored separately. |
| `connectors` | Named external systems and their configuration; credentials are referenced by secret name rather than committed as values. |

[apps/web/public/schema/kortix.schema.json:123-134]() [apps/web/public/schema/kortix.schema.json:145-179]() [apps/api/src/projects/triggers.ts:1-5]() [apps/api/src/projects/connectors.ts:1-10]()

### Validation and configuration flow

The intended validation flow places checks both before a push and at the backend merge boundary. The shared package aims to keep the imperative validator and generated JSON Schema aligned; its JSON Schema module describes a conformance test that runs shared fixtures through both. [packages/manifest-schema/src/index.ts:4-15]() [packages/manifest-schema/src/json-schema.ts:5-15]()

**Diagram: Manifest input from authoring to validation entities**

```mermaid
flowchart LR
    Author["Natural language: author edits kortix.yaml"] --> File["kortix.yaml"]
    File --> Ship["CLI: kortix ship pre-flight"]
    File --> Validate["CLI: kortix validate"]
    File --> Merge["Backend: CR-merge gate"]
    Ship --> Canonical["packages/manifest-schema/src/index.ts"]
    Validate --> Canonical
    Merge --> Canonical
    Canonical --> Imperative["validateManifest"]
    Canonical --> Schema["packages/manifest-schema/src/json-schema.ts"]
    Schema --> Published["apps/web/public/schema/kortix.schema.json"]
```

Sources: [packages/manifest-schema/src/index.ts:1-15]() [packages/manifest-schema/src/json-schema.ts:1-20]() [apps/web/public/schema/kortix.schema.json:1-5]()

### Manifest declaration versus platform state

The manifest records configuration and references; it is not the storage location for every runtime value. For example, `[env].required` and `[env].optional` describe secret names, while the secret values live in platform Secrets. A missing required value prompts through the dashboard or `kortix ship`; it does not, by itself, block a session. [apps/web/public/schema/kortix.schema.json:158-179]()

Triggers follow a similar split: the repository manifest is the source of truth for trigger configuration, while fields such as `last_fired_at` and execution records live in the `project_trigger_runtime` database table. [apps/api/src/projects/triggers.ts:1-5]() Connector definitions can refer to a project-secret name, but the secret value and Pipedream OAuth credentials live in the platform, not Git. [apps/api/src/projects/connectors.ts:1-10]()

Sources: [apps/web/public/schema/kortix.schema.json:158-179]() [apps/api/src/projects/triggers.ts:1-5]() [apps/api/src/projects/connectors.ts:1-10]()

## Sessions

A **session** is an agent run associated with a workspace. The documented Git workflow starts a session with `kortix sessions new`; the agent works on its own branch named `<session_id>`, and review/merge uses `kortix cr merge` to integrate that branch into the default branch. [apps/web/content/docs/developers.mdx:22-27]()

The starter documentation also describes a session’s initial filesystem behavior: each session starts with an empty `/workspace`; when repository work is needed, the starter `worker` agent runs `kortix workspaces clone` in its sandbox, and that clone is on the session’s own branch. [apps/web/content/docs/developers.mdx:119-122]()

A session can resolve its agent from the manifest’s `default_agent` when no agent is specified. The public schema describes this default as applying to sessions and triggers, and notes that if omitted, My Kortix is the default when that built-in agent is enabled. [apps/web/public/schema/kortix.schema.json:131-134]()

**Diagram: Session workflow mapped to repository and code-facing names**

```mermaid
flowchart LR
    User["Natural language: request agent work"] --> NewSession["CLI: kortix sessions new"]
    NewSession --> Workspace["Workspace: workspace_id"]
    Workspace --> Repo["Git repository: kortix.yaml at root"]
    NewSession --> Branch["Git branch: <session_id>"]
    Branch --> Agent["Manifest: default_agent / agents"]
    Agent --> Sandbox["Session sandbox: /workspace"]
    Sandbox --> Clone["CLI operation: kortix workspaces clone"]
    Clone --> CR["Review artifact: change request"]
    CR --> Merge["CLI: kortix cr merge"]
    Merge --> DefaultBranch["Git: default branch"]
```

Sources: [apps/web/content/docs/developers.mdx:20-27]() [apps/web/content/docs/developers.mdx:49-51]() [apps/web/content/docs/developers.mdx:119-122]() [apps/web/public/schema/kortix.schema.json:131-134]()

Sources: [apps/web/content/docs/developers.mdx:20-27]() [apps/web/content/docs/developers.mdx:119-122]() [apps/web/public/schema/kortix.schema.json:131-134]()

## Change requests

In the documented CLI workflow, a change request is the review-and-merge step for work produced on a session branch. `kortix cr merge` merges that branch into the default branch. The developer guide describes the main workflow paths as ending at a merged change request. [apps/web/content/docs/developers.mdx:20-27]()

Change requests also appear in manifest-driven trigger configuration. The shared trigger type catalog includes `change_request`; its description specifies that a merged change request of the project fires that trigger, with `filter.base` naming the branch. [packages/manifest-schema/src/constants.ts:132-137]() The manifest schema module additionally identifies a backend CR-merge gate as a validation entry point, providing a validation backstop for manifest changes that reach the backend without CLI validation. [packages/manifest-schema/src/index.ts:4-15]()

Sources: [apps/web/content/docs/developers.mdx:20-27]() [packages/manifest-schema/src/constants.ts:132-137]() [packages/manifest-schema/src/index.ts:4-15]()

## Agents and skills

The manifest’s agent declarations configure behavior and access to named resources. The public schema describes each agent as a block of behavior—such as prompt, model, and permission—that enables registered resources by name. [apps/web/public/schema/kortix.schema.json:4-5]() The manifest constants define grantable resource keys including `tools`, `skills`, `subagents`, `commands`, `extensions`, `connectors`, `secrets`, `apps`, and `kortix_permissions`. [packages/manifest-schema/src/constants.ts:22-40]()

The starter repository includes `agents/`, `skills/`, and `memory/MEMORY.md` alongside `kortix.yaml`. The developer guide describes `worker` as the general-purpose starter agent, and says the starter’s `kortix-cli` skill is in the repository while other `kortix-*` skills are registered for every session. [apps/web/content/docs/developers.mdx:105-122]()

A manifest grant can mean “every name”: the canonical spelling is `*`, with `all` accepted as an alias. `isEveryGrant` is the shared helper for interpreting that form, including a list containing `*`. [packages/manifest-schema/src/constants.ts:22-40]()

| Concept | Repository or manifest role |
| --- | --- |
| Agent | Named behavior configuration, enabled and selected through manifest declarations. |
| Skill | Registered capability that an agent can enable by name through its `skills` grant. |
| Starter skill | A repository file/folder supplied by the starter, such as `kortix-cli`. |
| Managed skill | A platform-registered `kortix-*` skill that the starter guide says comes with each session. |

[apps/web/public/schema/kortix.schema.json:4-5]() [packages/manifest-schema/src/constants.ts:22-40]() [apps/web/content/docs/developers.mdx:105-122]()

Sources: [apps/web/public/schema/kortix.schema.json:4-5]() [packages/manifest-schema/src/constants.ts:22-40]() [apps/web/content/docs/developers.mdx:105-122]()

## Connectors

A connector is a named external system that the connector gateway can call. The API parser documents providers such as Pipedream, MCP, OpenAPI, Postman, GraphQL, and raw HTTP. A manifest connector contains the definition—such as provider, endpoint or spec, authentication method, and project-secret reference—while secret values and Pipedream OAuth credentials remain platform-side. [apps/api/src/projects/connectors.ts:1-10]()

Connector visibility and agent authorization are separate concerns: connectors are project-wide visible, while the manifest’s `agents.<name>.connectors` grants determine which agents may call them. The connector parser’s documented contract is to collect invalid entries as errors rather than throwing on an invalid entry, allowing callers to present errors alongside valid connector definitions. [apps/api/src/projects/connectors.ts:1-10] [apps/api/src/projects/connectors.ts:33-35]()

The connector manifest model includes a URL-safe slug, a provider, an enabled flag, an authorization strategy, and a credential mode. The parser documents `shared` as the only current credential mode; legacy `per_user` input is tolerated with a warning and resolves to `shared`. [apps/api/src/projects/connectors.ts:149-168]()

Connector policy entries can match tool paths and select actions such as `always_run`, `require_approval`, or `block`; optional argument conditions further constrain when a rule applies. [apps/api/src/projects/connectors.ts:131-147]()

**Diagram: Connector configuration mapped to API entities**

```mermaid
flowchart LR
    Author["Natural language: configure external integration"] --> YAML["kortix.yaml: connectors"]
    YAML --> Parser["API parser: apps/api/src/projects/connectors.ts"]
    Parser --> Spec["Type: ConnectorSpec"]
    Spec --> Provider["Field: provider"]
    Spec --> Auth["Field: auth / secret reference"]
    Spec --> Policies["Field: policies"]
    YAML --> Grants["Manifest: agents.<name>.connectors"]
    Grants --> AgentAccess["Agent authorization: named connector grant"]
    Auth --> PlatformSecret["Platform: project secret value"]
    Spec --> Gateway["Runtime: connector gateway call"]
```

Sources: [apps/api/src/projects/connectors.ts:1-10]() [apps/api/src/projects/connectors.ts:118-168]() [packages/manifest-schema/src/constants.ts:22-40]()

Sources: [apps/api/src/projects/connectors.ts:1-10]() [apps/api/src/projects/connectors.ts:118-168]() [packages/manifest-schema/src/constants.ts:22-40]()

## Triggers

Triggers are declared in the repository’s `kortix.yaml`; the API trigger module describes that manifest as the source of truth for trigger configuration. Runtime state such as `last_fired_at` and executions is separate and stored in `project_trigger_runtime`. [apps/api/src/projects/triggers.ts:1-5]()

The shared trigger type catalog lists `cron`, `webhook`, `event`, `app`, and `change_request`. [packages/manifest-schema/src/constants.ts:132-137]() A trigger can identify an agent and include scheduling or prompt data; the example in the API documentation shows a cron trigger with `agent`, `enabled`, `cron`, `timezone`, and `prompt`, as well as a webhook trigger with `secret_env` and a templated prompt. [apps/api/src/projects/triggers.ts:7-25]()

Web UI edits use read-modify-write operations on the same manifest, through `writeManifestTriggers` and `deleteManifestTrigger` in the projects API module. [apps/api/src/projects/triggers.ts:27-29]() The API trigger module re-exports parsing, manifest I/O, and trigger-entry modules. [apps/api/src/projects/triggers.ts:32-34]()

Sources: [apps/api/src/projects/triggers.ts:1-34]() [packages/manifest-schema/src/constants.ts:132-137]()

---

# Page: API Service (apps/api)

# API Service (apps/api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-23T010032Z-open-a-better-stack-incident-only-for-failures-customers-see.md](.agents/skills/learnings/entries/2026-10-23T010032Z-open-a-better-stack-incident-only-for-failures-customers-see.md)
- [.agents/skills/learnings/entries/2026-11-11T153948Z-run-every-image-whose-process-spawns-children-under-an-init.md](.agents/skills/learnings/entries/2026-11-11T153948Z-run-every-image-whose-process-spawns-children-under-an-init.md)
- [apps/api/src/__tests__/unit-api-image-init.test.ts](apps/api/src/__tests__/unit-api-image-init.test.ts)
- [apps/api/src/__tests__/unit-worker-scope-wiring.test.ts](apps/api/src/__tests__/unit-worker-scope-wiring.test.ts)
- [apps/api/src/bootstrap.ts](apps/api/src/bootstrap.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/llm-gateway/idempotency-replays.integration.test.ts](apps/api/src/llm-gateway/idempotency-replays.integration.test.ts)
- [apps/api/src/llm-gateway/idempotency-replays.ts](apps/api/src/llm-gateway/idempotency-replays.ts)
- [apps/api/src/platform/providers/daytona.ts](apps/api/src/platform/providers/daytona.ts)
- [apps/api/src/platform/providers/index.ts](apps/api/src/platform/providers/index.ts)
- [apps/api/src/platform/providers/platinum-app-runtime.test.ts](apps/api/src/platform/providers/platinum-app-runtime.test.ts)
- [apps/api/src/platform/providers/platinum-create-terminal.test.ts](apps/api/src/platform/providers/platinum-create-terminal.test.ts)
- [apps/api/src/platform/providers/platinum.ts](apps/api/src/platform/providers/platinum.ts)
- [apps/api/src/platform/services/session-boot-decision.test.ts](apps/api/src/platform/services/session-boot-decision.test.ts)
- [apps/api/src/platform/services/session-sandbox.test.ts](apps/api/src/platform/services/session-sandbox.test.ts)
- [apps/api/src/platform/services/session-sandbox.ts](apps/api/src/platform/services/session-sandbox.ts)
- [apps/api/src/projects/index.ts](apps/api/src/projects/index.ts)
- [apps/api/src/projects/provider-transition/provider-transition-store.test.ts](apps/api/src/projects/provider-transition/provider-transition-store.test.ts)
- [apps/api/src/projects/surface.ts](apps/api/src/projects/surface.ts)
- [apps/api/src/snapshots/build-context-cleanup.test.ts](apps/api/src/snapshots/build-context-cleanup.test.ts)
- [apps/api/src/worker.ts](apps/api/src/worker.ts)
- [apps/api/src/worker/jobs/index.ts](apps/api/src/worker/jobs/index.ts)
- [apps/api/src/worker/jobs/replay-sweep.ts](apps/api/src/worker/jobs/replay-sweep.ts)
- [apps/llm-gateway/src/health.test.ts](apps/llm-gateway/src/health.test.ts)
- [apps/llm-gateway/src/health.ts](apps/llm-gateway/src/health.ts)
- [apps/llm-gateway/src/idempotency.test.ts](apps/llm-gateway/src/idempotency.test.ts)
- [apps/llm-gateway/src/idempotency.ts](apps/llm-gateway/src/idempotency.ts)
- [apps/llm-gateway/src/inflight.ts](apps/llm-gateway/src/inflight.ts)
- [apps/llm-gateway/src/main.ts](apps/llm-gateway/src/main.ts)
- [apps/llm-gateway/src/rate-limit.test.ts](apps/llm-gateway/src/rate-limit.test.ts)
- [apps/llm-gateway/src/routes.ts](apps/llm-gateway/src/routes.ts)
- [apps/llm-gateway/src/token-rate-limit.route.test.ts](apps/llm-gateway/src/token-rate-limit.route.test.ts)
- [apps/llm-gateway/src/token-rate-limit.test.ts](apps/llm-gateway/src/token-rate-limit.test.ts)
- [apps/llm-gateway/src/token-rate-limit.ts](apps/llm-gateway/src/token-rate-limit.ts)
- [apps/llm-gateway/src/traffic.test.ts](apps/llm-gateway/src/traffic.test.ts)
- [apps/llm-gateway/src/traffic.ts](apps/llm-gateway/src/traffic.ts)
- [packages/db/drizzle/meta/20261109184842_snapshot.json](packages/db/drizzle/meta/20261109184842_snapshot.json)
- [packages/db/drizzle/meta/_journal.json](packages/db/drizzle/meta/_journal.json)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/schema/kortix.test.ts](packages/db/src/schema/kortix.test.ts)
- [packages/db/src/schema/kortix.ts](packages/db/src/schema/kortix.ts)
- [packages/db/src/types.ts](packages/db/src/types.ts)
- [packages/shared/src/rate-limit.ts](packages/shared/src/rate-limit.ts)

</details>



## Purpose and Scope
The `apps/api` package is the core backend service for Kortix CompanyOS. Built as a high-performance Bun and Hono monolith, it serves as the API gateway, business logic orchestrator, and control plane for user sessions, sandbox runtimes, git repositories, secrets, billing, and integrations. It ingests requests via `[apps/api/src/index.ts:88-104]`, initializes shared services through `[apps/api/src/bootstrap.ts]`, validates configurations via `[apps/api/src/config.ts:1-50]`, and routes requests across dozens of modular domain controllers (`[apps/api/src/projects/index.ts:1-106]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["HTTP Ingress & URL Normalization"] --> B["Hono Monolith Routing App"]
      B --> C["Sandbox & Session Lifecycle Orchestrator"]
      C --> D["Provider Abstraction Layer"]
    end
    subgraph "Code Entity Space"
      E["handleInbound() apps/api/src/index.ts:88-104"] --> F["app apps/api/src/app.ts"]
      F --> G["provisionSessionSandbox() apps/api/src/platform/services/session-sandbox.ts:1-88"]
      G --> H["getProvider() apps/api/src/platform/providers/index.ts:18-46"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[apps/api/src/index.ts:88-104]`, `[apps/api/src/config.ts:1-50]`, `[apps/api/src/projects/index.ts:1-106]`, `[apps/api/src/platform/services/session-sandbox.ts:1-88]`, `[apps/api/src/platform/providers/index.ts:18-46]()`*

---

## 2.1 Request Pipeline, Auth & Errors
The ingress pipeline normalizes incoming URLs using `ensureAbsoluteRequestUrl` (`[apps/api/src/index.ts:88-101]()`), runs edge auditing (`[apps/api/src/shared/audit-edge.ts]`), and executes a strict middleware stack handling CORS, request deadlines, and multi-tier authentication (`supabaseAuth`, `combinedAuth`, and `apiKeyAuth`). Errors are captured uniformly and mapped to standard HTTP statuses using structured error helpers.

For deep technical details, see [Request Pipeline, Auth & Errors](#2.1).

*Sources: `[apps/api/src/index.ts:88-104]`, `[apps/api/src/config.ts:129-166]()`*

---

## 2.2 Identity, Accounts & Authorization
Multi-tenancy and resource access are managed via accounts, organization memberships, and a strict IAM role and policy model. Project access gates, SCIM/SSO synchronization, and account-token mapping ensure least-privilege operations across all collaborative features.

### 2.2.1 Audit Logging
All critical mutations and access events pass through an audit envelope service that records action catalogs, route labels, and batched records into an ingestion queue visualized by the audit UI surface (`[packages/db/src/schema/kortix.ts:41-53]()`).

For deep technical details, see [Identity, Accounts & Authorization](#2.2).

*Sources: `[packages/db/src/schema/kortix.ts:41-53]`, `[packages/db/src/index.ts:37-46]()`*

---

## 2.3 Data Layer (packages/db)
The persistence layer relies on Drizzle ORM over PostgreSQL, defining the comprehensive `kortix` schema (`[packages/db/src/schema/kortix.ts:1-26]()`). It includes tables for workspaces, projects, sandboxes, sessions, secrets, and billing enums (`[packages/db/src/schema/kortix.ts:60-178]()`). Migrations are tracked sequentially via `[packages/db/drizzle/meta/_journal.json:1-30]()`.

For deep technical details, see [Data Layer (packages/db)](#2.3).

*Sources: `[packages/db/src/schema/kortix.ts:1-178]`, `[packages/db/drizzle/meta/_journal.json:1-30]()`*

---

## 2.4 Sessions & Runtime Orchestration
Sessions represent active collaborative units bound to a Git project repository and a provisioned runtime sandbox. The orchestration layer handles session lifecycles, runtime environment variables, agent configuration compilation, transcript journals, and background reaping (`[apps/api/src/platform/services/session-sandbox.ts:1-92]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Session Provision Request"] --> B["Sandbox Registry & Spec Resolution"]
      B --> C["Provider Container/VM Bootstrap"]
      C --> D["Compute Metering Initialization"]
    end
    subgraph "Code Entity Space"
      E["provisionSessionSandbox apps/api/src/platform/services/session-sandbox.ts:143-146"] --> F["resolveTemplate apps/snapshots/builder.ts:52-60"]
      F --> G["PlatinumProvider.create apps/api/src/platform/providers/platinum.ts:55-79"]
      G --> H["startComputeSession apps/api/src/billing/services/compute-metering.ts"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[apps/api/src/platform/services/session-sandbox.ts:1-146]`, `[apps/api/src/platform/providers/platinum.ts:55-79]()`*

### 2.4.1 Sandbox Provisioning & Snapshots
Sandboxes are provisioned using pluggable backends (`platinum` or `daytona`, defined in `[packages/db/src/schema/kortix.ts:68-73]()`). The snapshot builder compiles layered container/VM specifications into executable templates with strict idempotent retry mechanisms (`[apps/api/src/platform/providers/platinum.ts:1-53]()`).

### 2.4.2 Sandbox Proxy, Previews & Hosted Apps
Proxy services route internal workspace traffic, manage preview links with HMAC tokens, apply retry budgets, and coordinate deployed web applications running inside sandboxes.

For deep technical details, see [Sessions & Runtime Orchestration](#2.4).

*Sources: `[packages/db/src/schema/kortix.ts:60-73]`, `[apps/api/src/platform/services/session-sandbox.ts:1-146]`, `[apps/api/src/platform/providers/platinum.ts:1-53]()`*

---

## 2.5 Git Backends & Workspace Repos
The git subsystem acts as an intermediary proxy and mirror service for project repositories. It manages branch strategies, merge flows, GitHub App webhook integrations, and automatic manifest refreshes (`kortix.yaml`).

For deep technical details, see [Git Backends & Workspace Repos](#2.5).

*Sources: `[apps/api/src/projects/index.ts:17-30]()`*

---

## 2.6 Secrets, Connectors & Triggers
Secrets are governed by strict delivery strategies (`runtime`, `egress`, `broker`, `denied`) and scoped consumers (`[packages/db/src/schema/kortix.ts:101-116]()`). The broker integrates external OAuth and API tokens with Composio connectors, while the trigger DSL and event scheduler power automated background tasks.

For deep technical details, see [Secrets, Connectors & Triggers](#2.6).

*Sources: `[packages/db/src/schema/kortix.ts:101-116]()`*

---

## 2.7 Billing & Metering
Billing and resource metering track tier subscriptions, credit accounts, and compute usage sessions (`[apps/api/src/platform/services/session-sandbox.ts:113-142]()`). Stripe webhooks process invoice and payment events, and automated pipelines handle account deletions and retention erasures.

For deep technical details, see [Billing & Metering](#2.7).

*Sources: `[apps/api/src/platform/services/session-sandbox.ts:113-142]`, `[packages/db/src/index.ts:163-171]()`*

---

## 2.8 Chat Channels (Slack, Teams, Email)
Multi-channel integrations allow agents and users to interact across Slack, Microsoft Teams, Discord, Telegram, and Email. The service handles channel installations, event dispatching, interactive cards, and session binding across transport boundaries.

For deep technical details, see [Chat Channels (Slack, Teams, Email)](#2.8).

*Sources: `[apps/api/src/projects/index.ts:42-46]()`*

---

## 2.9 Marketplace, Agents Config & Platform Admin
The marketplace registry provides discoverable extensions and managed agent configurations (Agent Config v2). Platform admin routes expose global service settings, API key management, and system health telemetry.

For deep technical details, see [Marketplace, Agents Config & Platform Admin](#2.9).

*Sources: `[apps/api/src/projects/index.ts:104-106]()`*

---

# Page: Request Pipeline, Auth & Errors

# Request Pipeline, Auth & Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-11T115135Z-open-every-bun-websocket-to-a-kortix-host-with-an-explicit-u.md](.agents/skills/learnings/entries/2026-10-11T115135Z-open-every-bun-websocket-to-a-kortix-host-with-an-explicit-u.md)
- [.agents/skills/learnings/entries/2026-10-28T155053Z-retry-only-read-only-drive-storage-requests-after-transient.md](.agents/skills/learnings/entries/2026-10-28T155053Z-retry-only-read-only-drive-storage-requests-after-transient.md)
- [.agents/skills/learnings/entries/2026-11-11T185027Z-replay-a-drive-storage-write-on-platinum-s-503-unavailable-c.md](.agents/skills/learnings/entries/2026-11-11T185027Z-replay-a-drive-storage-write-on-platinum-s-503-unavailable-c.md)
- [apps/api/src/__tests__/e2e-audit-events.test.ts](apps/api/src/__tests__/e2e-audit-events.test.ts)
- [apps/api/src/__tests__/integration-iam-token-scope-expiry.test.ts](apps/api/src/__tests__/integration-iam-token-scope-expiry.test.ts)
- [apps/api/src/__tests__/unit-combined-auth-sa.test.ts](apps/api/src/__tests__/unit-combined-auth-sa.test.ts)
- [apps/api/src/__tests__/unit-deadline-orphan.test.ts](apps/api/src/__tests__/unit-deadline-orphan.test.ts)
- [apps/api/src/__tests__/unit-iam-denial-reason-message.test.ts](apps/api/src/__tests__/unit-iam-denial-reason-message.test.ts)
- [apps/api/src/__tests__/unit-iam-mfa-denial.test.ts](apps/api/src/__tests__/unit-iam-mfa-denial.test.ts)
- [apps/api/src/__tests__/unit-request-deadline.test.ts](apps/api/src/__tests__/unit-request-deadline.test.ts)
- [apps/api/src/__tests__/unit-share-endpoint.test.ts](apps/api/src/__tests__/unit-share-endpoint.test.ts)
- [apps/api/src/artifacts/versions.test.ts](apps/api/src/artifacts/versions.test.ts)
- [apps/api/src/artifacts/versions.ts](apps/api/src/artifacts/versions.ts)
- [apps/api/src/billing/routes/account-state-gating.test.ts](apps/api/src/billing/routes/account-state-gating.test.ts)
- [apps/api/src/drives/volume-list-cache.test.ts](apps/api/src/drives/volume-list-cache.test.ts)
- [apps/api/src/drives/volumes-log-throttle.test.ts](apps/api/src/drives/volumes-log-throttle.test.ts)
- [apps/api/src/drives/volumes-retry.test.ts](apps/api/src/drives/volumes-retry.test.ts)
- [apps/api/src/drives/volumes.ts](apps/api/src/drives/volumes.ts)
- [apps/api/src/http-errors.ts](apps/api/src/http-errors.ts)
- [apps/api/src/iam/denial-message.ts](apps/api/src/iam/denial-message.ts)
- [apps/api/src/middleware/auth-combined.ts](apps/api/src/middleware/auth-combined.ts)
- [apps/api/src/middleware/auth-scope.ts](apps/api/src/middleware/auth-scope.ts)
- [apps/api/src/middleware/auth.test.ts](apps/api/src/middleware/auth.test.ts)
- [apps/api/src/middleware/auth.ts](apps/api/src/middleware/auth.ts)
- [apps/api/src/middleware/cors.test.ts](apps/api/src/middleware/cors.test.ts)
- [apps/api/src/middleware/cors.ts](apps/api/src/middleware/cors.ts)
- [apps/api/src/middleware/request-deadline.test.ts](apps/api/src/middleware/request-deadline.test.ts)
- [apps/api/src/middleware/request-deadline.ts](apps/api/src/middleware/request-deadline.ts)
- [apps/api/src/middleware/session-create-deadline.test.ts](apps/api/src/middleware/session-create-deadline.test.ts)
- [apps/api/src/middleware/session-gate.test.ts](apps/api/src/middleware/session-gate.test.ts)
- [apps/api/src/middleware/session-gate.ts](apps/api/src/middleware/session-gate.ts)
- [apps/api/src/sandbox-proxy/forward/access.test.ts](apps/api/src/sandbox-proxy/forward/access.test.ts)
- [apps/api/src/sandbox-proxy/forward/access.ts](apps/api/src/sandbox-proxy/forward/access.ts)
- [apps/api/src/sandbox-proxy/forward/retry.test.ts](apps/api/src/sandbox-proxy/forward/retry.test.ts)
- [apps/api/src/sandbox-proxy/index.ts](apps/api/src/sandbox-proxy/index.ts)
- [apps/api/src/sandbox-proxy/provider.ts](apps/api/src/sandbox-proxy/provider.ts)
- [apps/api/src/sandbox-proxy/routes/share.ts](apps/api/src/sandbox-proxy/routes/share.ts)
- [apps/api/src/shared/dead-credential-log.test.ts](apps/api/src/shared/dead-credential-log.test.ts)
- [apps/api/src/shared/dead-credential-log.ts](apps/api/src/shared/dead-credential-log.ts)
- [apps/api/src/shared/log-window.test.ts](apps/api/src/shared/log-window.test.ts)
- [apps/api/src/shared/log-window.ts](apps/api/src/shared/log-window.ts)
- [apps/cli/src/__tests__/kortix-socket.test.ts](apps/cli/src/__tests__/kortix-socket.test.ts)
- [apps/cli/src/__tests__/opencode-proxy.test.ts](apps/cli/src/__tests__/opencode-proxy.test.ts)
- [apps/cli/src/api/kortix-socket.ts](apps/cli/src/api/kortix-socket.ts)
- [apps/cli/src/api/sdk.test.ts](apps/cli/src/api/sdk.test.ts)
- [apps/cli/src/api/sdk.ts](apps/cli/src/api/sdk.ts)
- [apps/web/src/lib/kortix-config.ts](apps/web/src/lib/kortix-config.ts)
- [packages/agent-tunnel/src/agent/service-lifecycle.test.ts](packages/agent-tunnel/src/agent/service-lifecycle.test.ts)
- [packages/sdk/src/core/http/api-client.test.ts](packages/sdk/src/core/http/api-client.test.ts)
- [packages/sdk/src/core/http/api-client.ts](packages/sdk/src/core/http/api-client.ts)
- [packages/sdk/src/core/http/auth.test.ts](packages/sdk/src/core/http/auth.test.ts)
- [packages/sdk/src/core/http/auth.ts](packages/sdk/src/core/http/auth.ts)
- [packages/sdk/src/core/http/config.ts](packages/sdk/src/core/http/config.ts)
- [packages/sdk/src/core/rest/platform-client/host-boundary.test.ts](packages/sdk/src/core/rest/platform-client/host-boundary.test.ts)
- [packages/sdk/src/core/rest/platform-client/host-boundary.ts](packages/sdk/src/core/rest/platform-client/host-boundary.ts)
- [packages/sdk/src/core/rest/projects-client/audit-filter.ts](packages/sdk/src/core/rest/projects-client/audit-filter.ts)
- [packages/sdk/src/core/rest/projects-client/audit.test.ts](packages/sdk/src/core/rest/projects-client/audit.test.ts)
- [packages/sdk/src/core/rest/projects-client/audit.ts](packages/sdk/src/core/rest/projects-client/audit.ts)
- [packages/sdk/src/core/rest/projects-client/iam.test.ts](packages/sdk/src/core/rest/projects-client/iam.test.ts)
- [packages/sdk/src/core/rest/projects-client/iam.ts](packages/sdk/src/core/rest/projects-client/iam.ts)
- [packages/sdk/src/platform/auth-core.ts](packages/sdk/src/platform/auth-core.ts)

</details>



## Purpose and Scope
This page details the request pipeline, authentication mechanisms, timeout/deadline enforcement, CORS policies, and error handling architecture for the Kortix CompanyOS backend service (`apps/api`). Built on Bun and Hono, the API service enforces strict security boundaries, credential verification flows, and robust error classification to prevent log flooding and maintain high availability across agent sandboxes and platform interfaces.

---

## 1. Middleware Stack & Request Ingress

The API service executes a carefully ordered middleware stack for every incoming HTTP request. Ingress requests pass through server timing instrumentation, request deadline bounding, CORS checks, authentication verification, and optional sandbox proxy routing before reaching individual route handlers.

```mermaid
graph TD
    subcol["Natural Language Space to Code Entity Space"]
    Client["Client Request"] --> HonoIngress["Hono App Ingress"]
    HonoIngress --> Timing["Server Timing [apps/api/src/middleware/auth.ts:46]()"]
    Timing --> Deadline["Request Deadline Guard [apps/api/src/middleware/request-deadline.ts:16]()"]
    Deadline --> AuthLayer{"Authentication Kind"}
    AuthLayer -->|API Key| ApiKeyAuth["apiKeyAuth [apps/api/src/middleware/auth.ts:45]()"]
    AuthLayer -->|Supabase JWT / PAT| SupabaseAuth["supabaseAuth [apps/api/src/middleware/auth.ts:136]()"]
    AuthLayer -->|Combined / Cookie| CombinedAuth["combinedAuth [apps/api/src/sandbox-proxy/index.ts:50]()"]
    ApiKeyAuth --> RouteHandler["Route Handler"]
    SupabaseAuth --> RouteHandler
    CombinedAuth --> RouteHandler
```
*Sources: [apps/api/src/middleware/auth.ts:45-150](), [apps/api/src/middleware/request-deadline.ts:16-51](), [apps/api/src/sandbox-proxy/index.ts:50-51]()*

---

## 2. Authentication Strategies

The API defines three primary authentication middleware functions, routing principals into context based on the supplied token type or header signature:

### `apiKeyAuth`
Designed for search, LLM routing, and external API integrations. It validates `kortix_` and `kortix_sb_` tokens against the `api_keys` table using `validateSecretKey()` [apps/api/src/middleware/auth.ts:41-54]().
* **Failure Modes:** Returns `401 Unauthorized` for missing headers, invalid authorization schemes, non-Kortix formats, or unrecognized keys [apps/api/src/middleware/auth.ts:62-105]().
* **Context Population:** Sets `accountId`, `keyId`, `authType`, `apiKeyType`, and optionally `sandboxId` [apps/api/src/middleware/auth.ts:107-113]().

### `supabaseAuth`
Used for billing, platform, and administration routes. It processes Supabase JWTs, CLI Personal Access Tokens (`kortix_pat_...`), service account tokens, and OAuth access tokens [apps/api/src/middleware/auth.ts:136-179]().
* **Identity Resolution:** Resolves user IDs and email addresses, applying impersonation wrappers and IAM actor builders [apps/api/src/middleware/auth.ts:140-146]().

### `combinedAuth`
Employed by specialized sub-routers such as the sandbox preview proxy [apps/api/src/sandbox-proxy/index.ts:50](). It unifies Supabase tokens, session-scoped KORTIX tokens, and ambient cookies under a single gate while enforcing CSRF protections for cross-origin writes [apps/api/src/sandbox-proxy/index.ts:62-67]().

```mermaid
graph TD
    subcol2["Authentication Dispatch & Resolution"]
    RequestHeader["Authorization Header"] --> TokenParse{"Token Type Check"}
    TokenParse -->|kortix_ prefix| ValidateSecret["validateSecretKey [apps/api/src/middleware/auth.ts:91]()"]
    TokenParse -->|Supabase JWT| VerifyJwt["verifySupabaseJwt [apps/api/src/middleware/auth.ts:9]()"]
    TokenParse -->|kortix_pat_| ValidatePat["validateAccountToken [apps/api/src/middleware/auth.ts:5]()"]
    TokenParse -->|Service Account| ValidateSa["validateServiceAccountToken [apps/api/src/middleware/auth.ts:6]()"]
    ValidateSecret --> Success["Context Populated & Next"]
    VerifyJwt --> Success
    ValidatePat --> Success
    ValidateSa --> Success
```
*Sources: [apps/api/src/middleware/auth.ts:1-179](), [apps/api/src/sandbox-proxy/index.ts:40-67]()*

---

## 3. Request Deadlines & Timeouts

To prevent connection-pool starvation and long-running synchronous blockages, the request pipeline enforces a default wall-clock processing deadline of 25 seconds (`REQUEST_DEADLINE_MS`) via `requestDeadline` [apps/api/src/middleware/request-deadline.ts:44-51]().

### Exemptions & Guardrails
Because certain platform operations require extended runtimes, the deadline middleware inspects request paths, methods, and headers against explicit exemptions:
* **Exempt Prefixes:** Sandbox preview proxy (`/v1/p`), tunnel RPC relay (`/v1/tunnel`), git smart-HTTP (`/v1/git`), LLM chat completions (`/v1/llm`), and billing webhooks [apps/api/src/middleware/request-deadline.ts:58-72]().
* **Exempt Fragments:** Provisioning streams (`/provision-stream`), session boots (`/start`), OAuth device flows (`/oauth/`), and marketplace installations [apps/api/src/middleware/request-deadline.ts:79-101]().
* **Timeout Responses:** When a non-exempt request exceeds the deadline, the middleware throws a `RequestDeadlineHTTPException` carrying the stable wire code `request_deadline`, resulting in an HTTP `503 Service Unavailable` with a `Retry-After` header [apps/api/src/middleware/request-deadline.ts:53-54](), [apps/api/src/middleware/request-deadline.test.ts:58-65]().

*Sources: [apps/api/src/middleware/request-deadline.ts:1-127](), [apps/api/src/middleware/request-deadline.test.ts:1-159]()*

---

## 4. CORS & Security Gates

Cross-Origin Resource Sharing (CORS) rules and gateway access gates protect API endpoints and sandbox proxies from unauthorized cross-origin execution.
* **Ambient Cookie CSRF Protection:** Preview proxy requests using cookie authentication undergo `cookieCsrfGate` evaluation to reject unverified cross-origin mutation attempts [apps/api/src/sandbox-proxy/index.ts:62-67]().
* **Pre-fetch Routing:** Sandbox requests pre-fetch target sandbox records and validate account-membership permissions (`assertPreviewSandboxAccess`) before traffic hits the upstream container [apps/api/src/sandbox-proxy/index.ts:69-77](), [apps/api/src/sandbox-proxy/forward/access.ts:94-112]().

*Sources: [apps/api/src/sandbox-proxy/index.ts:40-77](), [apps/api/src/sandbox-proxy/forward/access.ts:94-112]()*

---

## 5. Global Error Handling & Classification

The global error handling system (`apps/api/src/http-errors.ts`) intercepts all uncaught exceptions and HTTP exceptions thrown during the request lifecycle. It classifies expected transient failures to prevent noise pollution in error tracking systems like Sentry.

### Key Error Handlers & Classifiers
* **Sandbox Proxy Aborts:** Suppresses SSE and long-poll timeout noise when client connections abort normally [apps/api/src/http-errors.ts:64-78]().
* **Platinum MicroVM Status:** Automatically classifies stopped Platinum sandboxes into retryable `503` responses with `Retry-After` headers without paging Sentry [apps/api/src/http-errors.ts:80-105]().
* **Daytona Rate Limits:** Intercepts `DaytonaRateLimitError` instances, downgrading provider throttling events to retryable `503` responses [apps/api/src/http-errors.ts:107-146]().
* **Dead-Credential Throttling (`dead-credential-log.ts`):** Repeated token revocations and dead-credential probes are marked (`markDeadCredential`), keyed using normalized paths (`deadCredentialLogKey`), and rate-limited via window decision counters to balance log verbosity between `info` and `warn` levels [apps/api/src/shared/dead-credential-log.ts:1-117](), [apps/api/src/shared/dead-credential-log.test.ts:86-164]().

```mermaid
graph TD
    subcol3["Error Interception & Classification Pipeline"]
    ThrownError["Thrown Exception / HTTPException"] --> ErrorHandler["installHttpErrors [apps/api/src/http-errors.ts]"]
    ErrorHandler --> CheckPlatinum{"Platinum Not Running?"}
    CheckPlatinum -->|Yes| Resp503["Return 503 + Retry-After (No Sentry)"]
    CheckPlatinum -->|No| CheckDaytona{"Daytona Rate Limit?"}
    CheckDaytona -->|Yes| Resp503
    CheckDaytona -->|No| CheckDeadCred{"Dead Credential / Revoked?"}
    CheckDeadCred -->|Yes| ThrottleLog["Apply Log Window Throttling [apps/api/src/shared/dead-credential-log.ts:49]()"]
    ThrottleLog --> Resp401["Return 401 with session_token_revoked"]
    CheckDeadCred -->|No| GenericCapture["Capture Exception in Sentry & Return 500"]
```
*Sources: [apps/api/src/http-errors.ts:1-146](), [apps/api/src/shared/dead-credential-log.ts:1-140](), [apps/api/src/shared/dead-credential-log.test.ts:86-164]()*

---

# Page: Identity, Accounts & Authorization

# Identity, Accounts & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-13T140300Z-enforce-a-trust-boundary-at-the-api-origin-never-only-in-an.md](.agents/skills/learnings/entries/2026-10-13T140300Z-enforce-a-trust-boundary-at-the-api-origin-never-only-in-an.md)
- [apps/api/src/__tests__/integration-agent-service-account-identity-lookup.test.ts](apps/api/src/__tests__/integration-agent-service-account-identity-lookup.test.ts)
- [apps/api/src/__tests__/integration-iam-sso-sync.test.ts](apps/api/src/__tests__/integration-iam-sso-sync.test.ts)
- [apps/api/src/__tests__/integration-revoked-token-auth.test.ts](apps/api/src/__tests__/integration-revoked-token-auth.test.ts)
- [apps/api/src/__tests__/integration-turn-stream-pin.test.ts](apps/api/src/__tests__/integration-turn-stream-pin.test.ts)
- [apps/api/src/__tests__/unit-account-display-names.test.ts](apps/api/src/__tests__/unit-account-display-names.test.ts)
- [apps/api/src/__tests__/unit-agent-scope.test.ts](apps/api/src/__tests__/unit-agent-scope.test.ts)
- [apps/api/src/__tests__/unit-agents-parse.test.ts](apps/api/src/__tests__/unit-agents-parse.test.ts)
- [apps/api/src/__tests__/unit-billing-cron-auth.test.ts](apps/api/src/__tests__/unit-billing-cron-auth.test.ts)
- [apps/api/src/__tests__/unit-bootstrap-group.test.ts](apps/api/src/__tests__/unit-bootstrap-group.test.ts)
- [apps/api/src/__tests__/unit-connector-share.test.ts](apps/api/src/__tests__/unit-connector-share.test.ts)
- [apps/api/src/__tests__/unit-git-backends.test.ts](apps/api/src/__tests__/unit-git-backends.test.ts)
- [apps/api/src/__tests__/unit-git-proxy-authz.test.ts](apps/api/src/__tests__/unit-git-proxy-authz.test.ts)
- [apps/api/src/__tests__/unit-git-proxy-parse.test.ts](apps/api/src/__tests__/unit-git-proxy-parse.test.ts)
- [apps/api/src/__tests__/unit-iam-sso.test.ts](apps/api/src/__tests__/unit-iam-sso.test.ts)
- [apps/api/src/__tests__/unit-idp-managed-groups.test.ts](apps/api/src/__tests__/unit-idp-managed-groups.test.ts)
- [apps/api/src/__tests__/unit-members-visibility.test.ts](apps/api/src/__tests__/unit-members-visibility.test.ts)
- [apps/api/src/__tests__/unit-restrict-account-creation.test.ts](apps/api/src/__tests__/unit-restrict-account-creation.test.ts)
- [apps/api/src/__tests__/unit-scim-helpers.test.ts](apps/api/src/__tests__/unit-scim-helpers.test.ts)
- [apps/api/src/__tests__/unit-token-id-param.test.ts](apps/api/src/__tests__/unit-token-id-param.test.ts)
- [apps/api/src/accounts/core/account-name-neutral.test.ts](apps/api/src/accounts/core/account-name-neutral.test.ts)
- [apps/api/src/accounts/core/account-name.test.ts](apps/api/src/accounts/core/account-name.test.ts)
- [apps/api/src/accounts/core/account-name.ts](apps/api/src/accounts/core/account-name.ts)
- [apps/api/src/accounts/core/accounts.ts](apps/api/src/accounts/core/accounts.ts)
- [apps/api/src/accounts/core/app.ts](apps/api/src/accounts/core/app.ts)
- [apps/api/src/accounts/core/member-visibility.ts](apps/api/src/accounts/core/member-visibility.ts)
- [apps/api/src/accounts/core/members.ts](apps/api/src/accounts/core/members.ts)
- [apps/api/src/accounts/core/tokens.ts](apps/api/src/accounts/core/tokens.ts)
- [apps/api/src/accounts/iam.ts](apps/api/src/accounts/iam.ts)
- [apps/api/src/accounts/iam/custom-roles-policy.ts](apps/api/src/accounts/iam/custom-roles-policy.ts)
- [apps/api/src/accounts/iam/custom-roles.ts](apps/api/src/accounts/iam/custom-roles.ts)
- [apps/api/src/accounts/iam/groups.ts](apps/api/src/accounts/iam/groups.ts)
- [apps/api/src/accounts/iam/resource-grants.ts](apps/api/src/accounts/iam/resource-grants.ts)
- [apps/api/src/accounts/iam/service-accounts.ts](apps/api/src/accounts/iam/service-accounts.ts)
- [apps/api/src/accounts/index.ts](apps/api/src/accounts/index.ts)
- [apps/api/src/connectors/share.ts](apps/api/src/connectors/share.ts)
- [apps/api/src/git-proxy/auth-before-validation.test.ts](apps/api/src/git-proxy/auth-before-validation.test.ts)
- [apps/api/src/git-proxy/index.ts](apps/api/src/git-proxy/index.ts)
- [apps/api/src/git-proxy/manifest-tripwire.test.ts](apps/api/src/git-proxy/manifest-tripwire.test.ts)
- [apps/api/src/git-proxy/parse.ts](apps/api/src/git-proxy/parse.ts)
- [apps/api/src/git-proxy/project-snapshot-shared.ts](apps/api/src/git-proxy/project-snapshot-shared.ts)
- [apps/api/src/git-proxy/receive-pack-gate.test.ts](apps/api/src/git-proxy/receive-pack-gate.test.ts)
- [apps/api/src/git-proxy/ref-policy.test.ts](apps/api/src/git-proxy/ref-policy.test.ts)
- [apps/api/src/git-proxy/ref-policy.ts](apps/api/src/git-proxy/ref-policy.ts)
- [apps/api/src/git-proxy/ref-scopes.test.ts](apps/api/src/git-proxy/ref-scopes.test.ts)
- [apps/api/src/git-proxy/ref-scopes.ts](apps/api/src/git-proxy/ref-scopes.ts)
- [apps/api/src/iam/actions.ts](apps/api/src/iam/actions.ts)
- [apps/api/src/iam/agent-scope.ts](apps/api/src/iam/agent-scope.ts)
- [apps/api/src/iam/directory-transaction.ts](apps/api/src/iam/directory-transaction.ts)
- [apps/api/src/iam/index.ts](apps/api/src/iam/index.ts)
- [apps/api/src/iam/sso-sync.ts](apps/api/src/iam/sso-sync.ts)
- [apps/api/src/projects/agents.ts](apps/api/src/projects/agents.ts)
- [apps/api/src/projects/change-request-policy.test.ts](apps/api/src/projects/change-request-policy.test.ts)
- [apps/api/src/projects/change-request-policy.ts](apps/api/src/projects/change-request-policy.ts)
- [apps/api/src/projects/git-backends/types.ts](apps/api/src/projects/git-backends/types.ts)
- [apps/api/src/projects/git/push-manifest-check.ts](apps/api/src/projects/git/push-manifest-check.ts)
- [apps/api/src/projects/lib/access-split-characterization.test.ts](apps/api/src/projects/lib/access-split-characterization.test.ts)
- [apps/api/src/projects/lib/access.test.ts](apps/api/src/projects/lib/access.test.ts)
- [apps/api/src/projects/lib/access.ts](apps/api/src/projects/lib/access.ts)
- [apps/api/src/projects/lib/git.ts](apps/api/src/projects/lib/git.ts)
- [apps/api/src/projects/lib/session-visibility.ts](apps/api/src/projects/lib/session-visibility.ts)
- [apps/api/src/repositories/account-tokens-revoked.test.ts](apps/api/src/repositories/account-tokens-revoked.test.ts)
- [apps/api/src/repositories/account-tokens.ts](apps/api/src/repositories/account-tokens.ts)
- [apps/api/src/repositories/iam.ts](apps/api/src/repositories/iam.ts)
- [apps/api/src/repositories/scim.ts](apps/api/src/repositories/scim.ts)
- [apps/api/src/repositories/service-accounts.ts](apps/api/src/repositories/service-accounts.ts)
- [apps/api/src/scim/app.ts](apps/api/src/scim/app.ts)
- [apps/api/src/scim/directory-users.ts](apps/api/src/scim/directory-users.ts)
- [apps/api/src/scim/group-patch.ts](apps/api/src/scim/group-patch.ts)
- [apps/api/src/scim/groups.ts](apps/api/src/scim/groups.ts)
- [apps/api/src/scim/index.ts](apps/api/src/scim/index.ts)
- [apps/api/src/scim/service-provider.ts](apps/api/src/scim/service-provider.ts)
- [apps/api/src/scim/users.ts](apps/api/src/scim/users.ts)
- [apps/api/src/shared/db-context.test.ts](apps/api/src/shared/db-context.test.ts)
- [apps/api/src/shared/db-context.ts](apps/api/src/shared/db-context.ts)
- [apps/api/src/shared/db.ts](apps/api/src/shared/db.ts)
- [apps/cli/src/__tests__/projects-link-host-credential.blackbox.test.ts](apps/cli/src/__tests__/projects-link-host-credential.blackbox.test.ts)
- [apps/cli/src/__tests__/token-rejected.blackbox.test.ts](apps/cli/src/__tests__/token-rejected.blackbox.test.ts)
- [apps/web/src/lib/iam-client.ts](apps/web/src/lib/iam-client.ts)
- [packages/db/migrations/20260924194804787_client_role_lockdown.sql](packages/db/migrations/20260924194804787_client_role_lockdown.sql)
- [packages/sdk/src/core/rest/projects-client/accounts.ts](packages/sdk/src/core/rest/projects-client/accounts.ts)
- [tests/e2e/specs/45-invite-lands-in-invited-project.spec.ts](tests/e2e/specs/45-invite-lands-in-invited-project.spec.ts)
- [tests/src/fixtures/agent-principals.ts](tests/src/fixtures/agent-principals.ts)
- [tests/src/fixtures/token-binding-lock.ts](tests/src/fixtures/token-binding-lock.ts)
- [tests/src/flows/accounts.flow.ts](tests/src/flows/accounts.flow.ts)
- [tests/src/flows/billing.flow.ts](tests/src/flows/billing.flow.ts)
- [tests/src/flows/channels.flow.ts](tests/src/flows/channels.flow.ts)
- [tests/src/flows/chrome.flow.ts](tests/src/flows/chrome.flow.ts)
- [tests/src/flows/claude-subscription.flow.ts](tests/src/flows/claude-subscription.flow.ts)
- [tests/src/flows/git.flow.ts](tests/src/flows/git.flow.ts)
- [tests/src/flows/github-hosts-backlog.flow.ts](tests/src/flows/github-hosts-backlog.flow.ts)
- [tests/src/flows/goals.flow.ts](tests/src/flows/goals.flow.ts)
- [tests/src/flows/iam-approvals.flow.ts](tests/src/flows/iam-approvals.flow.ts)
- [tests/src/flows/iam-engine-backlog.flow.ts](tests/src/flows/iam-engine-backlog.flow.ts)
- [tests/src/flows/iam.flow.ts](tests/src/flows/iam.flow.ts)
- [tests/src/flows/platform-backlog.flow.ts](tests/src/flows/platform-backlog.flow.ts)
- [tests/src/flows/project-access.flow.ts](tests/src/flows/project-access.flow.ts)
- [tests/src/flows/remaining.flow.ts](tests/src/flows/remaining.flow.ts)
- [tests/src/flows/scim.flow.ts](tests/src/flows/scim.flow.ts)
- [tests/src/flows/security-backlog.flow.ts](tests/src/flows/security-backlog.flow.ts)
- [tests/src/flows/session-scope.flow.ts](tests/src/flows/session-scope.flow.ts)
- [tests/src/flows/setup-billing-backlog.flow.ts](tests/src/flows/setup-billing-backlog.flow.ts)

</details>



## Purpose and Scope
This section covers the Identity, Accounts, and Authorization (IAM) subsystems of CompanyOS. The platform provides multi-tenant account management, fine-grained Role-Based Access Control (RBAC) via the IAM V2 engine, personal access tokens (PATs), service accounts, enterprise SCIM/SSO provisioning, and project-level access gates. 

This is a parent page. For deep technical details regarding audit events, ingestion queues, and route-level logging, see [Audit Logging](#2.2.1).

---

## 1. Accounts & Memberships
Accounts serve as the top-level tenancy containers within CompanyOS. Users hold memberships inside accounts (`account_members`), carrying roles such as owner, admin, or member. 

Account management routes are structured under `apps/api/src/accounts/` and handle team creation, tenant listing, member directory lookups, and offboarding workflows [apps/api/src/accounts/core/members.ts:119-175]().

```mermaid
graph TD
  Client["Client Request"] --> ApiRouter["accountsRouter apps/api/src/accounts/core/app.ts"]
  ApiRouter --> MemberHandler["registerMemberRoutes apps/api/src/accounts/core/members.ts"]
  MemberHandler --> ActorResolve["actorOf apps/api/src/iam/actor.ts"]
  ActorResolve --> DbCheck["accountDirectoryRows apps/api/src/iam/membership-read.ts"]

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for account membership resolution.*

**Sources:**
- `apps/api/src/accounts/core/members.ts:119-175`
- `apps/api/src/accounts/index.ts`

---

## 2. IAM V2 & Role-Based Access Control
CompanyOS enforces authorization through the IAM V2 engine [apps/api/src/accounts/iam.ts:1-45](). The system supports built-in preset roles alongside DB-backed custom roles (`iam_roles` / `iam_role_actions`) and role bindings (`iam_policies`). 

Every route handler asserts required permissions via `assertAuthorized()` from the IAM module [apps/api/src/accounts/iam.ts:20-22](). The orchestration router registers all sub-modules in a strict sequence [apps/api/src/accounts/iam.ts:51-68]().

```mermaid
graph TD
  Req["Incoming API Request"] --> Auth["authorize() apps/api/src/iam/authorize.ts"]
  Auth --> Engine["Engine V2 apps/api/src/iam/engine-v2.ts"]
  Engine --> CustomRoles["Custom Roles apps/api/src/accounts/iam/custom-roles.ts"]
  Engine --> Assignments["Role Assignments apps/api/src/accounts/iam/assignments.ts"]
  CustomRoles --> Result["Access Decision"]
  Assignments --> Result

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: IAM V2 authorization pipeline mapping.*

**Sources:**
- `apps/api/src/accounts/iam.ts:31-68`
- `apps/api/src/accounts/iam/custom-roles.ts`
- `apps/api/src/iam/actions.ts`

---

## 3. Tokens, PATs & Authentication
Authentication relies on multiple credential types validated through repository helpers:
- **Supabase User JWTs**: Standard browser sessions.
- **Personal Access Tokens (PATs)**: CLI and API integrations [apps/api/src/repositories/account-tokens.ts:20-75]().
- **Sandbox Connector Tokens**: Short-lived runtime credentials bound to individual sessions (`KORTIX_TOKEN`).

Token validation returns an `AccountTokenValidationResult` object containing account context, project restrictions, and agent grants [apps/api/src/repositories/account-tokens.ts:20-75]().

**Sources:**
- `apps/api/src/repositories/account-tokens.ts:20-106`
- `apps/api/src/repositories/api-keys.ts`

---

## 4. SCIM Provisioning & SAML SSO Sync
Enterprise tenants integrate identity providers via SCIM 2.0 user/group provisioning (`apps/api/src/scim/`) and SAML SSO group mappings (`apps/api/src/iam/sso-sync.ts`). SCIM tokens are managed via dedicated IAM routes (`registerIamScimTokensRoutes`), allowing automated directory synchronization for enterprise tier deployments.

**Sources:**
- `apps/api/src/accounts/iam.ts:35-37`
- `apps/api/src/iam/sso-sync.ts`
- `apps/api/src/scim/app.ts`

---

## 5. Project Access Gates & Workspace Boundaries
Project access control determines whether an authenticated principal can read, write, clone, or execute code inside a workspace repository. The public access layer centralizes project quotas, session visibility rules, and user identity mappings [apps/api/src/projects/lib/access.ts:1-9](). Git operations authenticate via the git smart-HTTP proxy, checking token scopes prior to upstream streaming [apps/api/src/git-proxy/index.ts:115-128]().

**Sources:**
- `apps/api/src/projects/lib/access.ts:1-10`
- `apps/api/src/git-proxy/index.ts:115-128`

---

## 6. Audit Logging
All security-sensitive operations, identity changes, and IAM modifications emit structured audit logs processed via an ingestion queue. 

For complete details on the audit action catalog, route labels, ingestion pipeline, and UI surface, see [Audit Logging](#2.2.1).

**Sources:**
- `apps/api/src/shared/audit.ts`

---

# Page: Audit Logging

# Audit Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-28T233121Z-rate-limit-the-warning-for-expected-backpressure-so-a-retry.md](.agents/skills/learnings/entries/2026-09-28T233121Z-rate-limit-the-warning-for-expected-backpressure-so-a-retry.md)
- [.agents/skills/learnings/entries/2026-09-29T234222Z-a-backfill-that-anti-joins-token-owners-against-auth-users-m.md](.agents/skills/learnings/entries/2026-09-29T234222Z-a-backfill-that-anti-joins-token-owners-against-auth-users-m.md)
- [apps/api/src/__tests__/e2e-audit-inbound.test.ts](apps/api/src/__tests__/e2e-audit-inbound.test.ts)
- [apps/api/src/__tests__/e2e-audit-worker.test.ts](apps/api/src/__tests__/e2e-audit-worker.test.ts)
- [apps/api/src/__tests__/integration-audit-session-log.test.ts](apps/api/src/__tests__/integration-audit-session-log.test.ts)
- [apps/api/src/git-proxy/audit.test.ts](apps/api/src/git-proxy/audit.test.ts)
- [apps/api/src/git-proxy/audit.ts](apps/api/src/git-proxy/audit.ts)
- [apps/api/src/middleware/auth-actor.ts](apps/api/src/middleware/auth-actor.ts)
- [apps/api/src/middleware/auth-sso.ts](apps/api/src/middleware/auth-sso.ts)
- [apps/api/src/projects/lib/project-detail-config.ts](apps/api/src/projects/lib/project-detail-config.ts)
- [apps/api/src/projects/routes/project-audit-ingestion.test.ts](apps/api/src/projects/routes/project-audit-ingestion.test.ts)
- [apps/api/src/projects/routes/project-audit.ts](apps/api/src/projects/routes/project-audit.ts)
- [apps/api/src/projects/routes/project-detail-config.test.ts](apps/api/src/projects/routes/project-detail-config.test.ts)
- [apps/api/src/projects/routes/project-detail-last-opened.test.ts](apps/api/src/projects/routes/project-detail-last-opened.test.ts)
- [apps/api/src/projects/routes/project-detail.ts](apps/api/src/projects/routes/project-detail.ts)
- [apps/api/src/projects/secret-consumer-audit-shape.test.ts](apps/api/src/projects/secret-consumer-audit-shape.test.ts)
- [apps/api/src/projects/secret-consumer-probe.test.ts](apps/api/src/projects/secret-consumer-probe.test.ts)
- [apps/api/src/projects/secrets/consumer-resolution.ts](apps/api/src/projects/secrets/consumer-resolution.ts)
- [apps/api/src/projects/secrets/envelope.ts](apps/api/src/projects/secrets/envelope.ts)
- [apps/api/src/projects/secrets/grant-policy.ts](apps/api/src/projects/secrets/grant-policy.ts)
- [apps/api/src/projects/secrets/handles.ts](apps/api/src/projects/secrets/handles.ts)
- [apps/api/src/shared/audit-db.ts](apps/api/src/shared/audit-db.ts)
- [apps/api/src/shared/audit-dedupe.test.ts](apps/api/src/shared/audit-dedupe.test.ts)
- [apps/api/src/shared/audit-dedupe.ts](apps/api/src/shared/audit-dedupe.ts)
- [apps/api/src/shared/audit-edge.test.ts](apps/api/src/shared/audit-edge.test.ts)
- [apps/api/src/shared/audit-edge.ts](apps/api/src/shared/audit-edge.ts)
- [apps/api/src/shared/audit-queue.test.ts](apps/api/src/shared/audit-queue.test.ts)
- [apps/api/src/shared/audit-queue.ts](apps/api/src/shared/audit-queue.ts)
- [apps/api/src/shared/audit-read-barrier.test.ts](apps/api/src/shared/audit-read-barrier.test.ts)
- [apps/api/src/shared/audit-schema.test.ts](apps/api/src/shared/audit-schema.test.ts)
- [apps/api/src/shared/audit-schema.ts](apps/api/src/shared/audit-schema.ts)
- [apps/api/src/shared/audit-scope.test.ts](apps/api/src/shared/audit-scope.test.ts)
- [apps/api/src/shared/audit-scope.ts](apps/api/src/shared/audit-scope.ts)
- [apps/api/src/shared/audit.ts](apps/api/src/shared/audit.ts)
- [apps/api/src/shared/gateway-logs.ts](apps/api/src/shared/gateway-logs.ts)
- [apps/api/src/shared/worker-scope.test.ts](apps/api/src/shared/worker-scope.test.ts)
- [apps/web/content/docs/audit-actions.mdx](apps/web/content/docs/audit-actions.mdx)
- [apps/web/src/components/iam/audit-display-helpers.test.ts](apps/web/src/components/iam/audit-display-helpers.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.ts](apps/web/src/components/iam/audit-display-helpers.ts)
- [apps/web/src/components/iam/audit-http-routes.generated.ts](apps/web/src/components/iam/audit-http-routes.generated.ts)
- [apps/web/src/components/iam/audit-tab.tsx](apps/web/src/components/iam/audit-tab.tsx)
- [apps/web/translations/de.json](apps/web/translations/de.json)
- [apps/web/translations/en.json](apps/web/translations/en.json)
- [apps/web/translations/es.json](apps/web/translations/es.json)
- [apps/web/translations/fr.json](apps/web/translations/fr.json)
- [apps/web/translations/it.json](apps/web/translations/it.json)
- [apps/web/translations/ja.json](apps/web/translations/ja.json)
- [apps/web/translations/pt.json](apps/web/translations/pt.json)
- [apps/web/translations/sr.json](apps/web/translations/sr.json)
- [apps/web/translations/zh.json](apps/web/translations/zh.json)
- [packages/sdk/src/core/client/kortix.test.ts](packages/sdk/src/core/client/kortix.test.ts)
- [packages/sdk/src/core/client/kortix.ts](packages/sdk/src/core/client/kortix.ts)
- [packages/sdk/src/public-surface.snapshot.json](packages/sdk/src/public-surface.snapshot.json)
- [packages/sdk/src/public-type-surface.snapshot.json](packages/sdk/src/public-type-surface.snapshot.json)
- [packages/sdk/src/react/index.ts](packages/sdk/src/react/index.ts)
- [packages/shared/src/audit-route-labels.ts](packages/shared/src/audit-route-labels.ts)
- [packages/ui/dist/styles.css](packages/ui/dist/styles.css)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [tests/spec/end-to-end.md](tests/spec/end-to-end.md)
- [tests/spec/routes.generated.json](tests/spec/routes.generated.json)

</details>



## Purpose and Scope
This section details the audit logging subsystem within Kortix CompanyOS (`apps/api` and `apps/web`), which tracks administrative actions, project modifications, and IAM operations. It covers the audit action catalog, route labelling strategies, the asynchronous ingestion queue, storage layers, and the enterprise audit UI surface.

Sources: `apps/api/src/shared/audit.ts` [apps/api/src/shared/audit.ts:1-40](), `apps/web/src/components/iam/audit-tab.tsx` [apps/web/src/components/iam/audit-tab.tsx:1-30]()

---

## 1. Audit Action Catalog & Route Labels
Audit entries are categorized via a structured action catalog and mapped to specific HTTP route labels. The shared package defines route labels and action categories used across the Bun/Hono API service and Next.js frontend.

* **Action Definitions**: Actions correspond to discrete operations (e.g., project modifications, membership changes, secret resolutions) cataloged in `packages/shared/src/audit-route-labels.ts`.
* **Route Interception**: Middlewares and route wrappers in `apps/api/src/shared/audit.ts` inspect incoming requests, extract actor identifiers (such as JWT claims, PATs, or API keys), and capture response codes to record activity.

```mermaid
graph TD
  IncomingReq["IncomingHTTPRequest"] -->|MatchesRoute| RouteLabelResolver["auditRouteLabelsResolver"]
  RouteLabelResolver -->|ExtractsAction| ActionCatalog["ActionCatalogEntry"]
  ActionCatalog -->|DispatchesEvent| AuditQueue["AuditIngestionQueue"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language to Code Entity Space mapping for audit route labeling and action catalog dispatch.*

Sources: `packages/shared/src/audit-route-labels.ts` [packages/shared/src/audit-route-labels.ts:1-50](), `apps/api/src/shared/audit.ts` [apps/api/src/shared/audit.ts:1-75]()

---

## 2. Ingestion Queue & Data Pipeline
To prevent audit logging overhead from blocking main request threads, audit entries are funneled through an asynchronous ingestion queue before persistence.

* **Queue Implementation**: The queue (`apps/api/src/shared/audit-queue.ts`) buffers incoming audit events, applying batching and backpressure control.
* **Database Persistence**: Buffered events are written to PostgreSQL via Drizzle ORM through functions defined in `apps/api/src/shared/audit-db.ts` utilizing the schema in `apps/api/src/shared/audit-schema.ts`.

```mermaid
graph TD
  ApiRouteHandler["ApiRouteHandler"] -->|Enqueue| AuditQueueManager["auditQueue.enqueue"]
  AuditQueueManager -->|BufferBatch| WorkerProcess["AuditWorkerFlush"]
  WorkerProcess -->|Persist| DrizzleDB["db.insert(auditEventsTable)"]
  DrizzleDB -->|Commit| PostgresStore["PostgresAuditTable"]

  classDef default stroke:#000,fill:none;
```
*Figure 2: Data ingestion pipeline mapping API route handlers to asynchronous queue processing and PostgreSQL persistence.*

Sources: `apps/api/src/shared/audit-queue.ts` [apps/api/src/shared/audit-queue.ts:1-60](), `apps/api/src/shared/audit-db.ts` [apps/api/src/shared/audit-db.ts:1-50](), `apps/api/src/shared/audit-schema.ts` [apps/api/src/shared/audit-schema.ts:1-45]()

---

## 3. Audit UI Surface & Display Helpers
The frontend dashboard exposes audit logs via dedicated administrative views, formatting raw event structures into human-readable logs.

* **Component Architecture**: The `AuditTab` component (`apps/web/src/components/iam/audit-tab.tsx`) renders the audit event feed, filtering by actor, timestamp, and action category.
* **Display Formatters**: Helper utilities (`apps/web/src/components/iam/audit-display-helpers.ts`) translate raw JSON payloads and route descriptors (sourced from `apps/web/src/components/iam/audit-http-routes.generated.ts`) into localized UI strings.
* **API Endpoints**: The UI queries project and account audit logs via backend endpoints such as `apps/api/src/projects/routes/project-audit.ts`.

Sources: `apps/web/src/components/iam/audit-tab.tsx` [apps/web/src/components/iam/audit-tab.tsx:1-50](), `apps/web/src/components/iam/audit-display-helpers.ts` [apps/web/src/components/iam/audit-display-helpers.ts:1-40](), `apps/api/src/projects/routes/project-audit.ts` [apps/api/src/projects/routes/project-audit.ts:1-45]()

---

# Page: Data Layer (packages/db)

# Data Layer (packages/db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/platform/providers/daytona.ts](apps/api/src/platform/providers/daytona.ts)
- [apps/api/src/platform/providers/index.ts](apps/api/src/platform/providers/index.ts)
- [apps/api/src/platform/providers/platinum-app-runtime.test.ts](apps/api/src/platform/providers/platinum-app-runtime.test.ts)
- [apps/api/src/platform/providers/platinum-create-terminal.test.ts](apps/api/src/platform/providers/platinum-create-terminal.test.ts)
- [apps/api/src/platform/providers/platinum.ts](apps/api/src/platform/providers/platinum.ts)
- [apps/api/src/platform/services/session-boot-decision.test.ts](apps/api/src/platform/services/session-boot-decision.test.ts)
- [apps/api/src/platform/services/session-sandbox.test.ts](apps/api/src/platform/services/session-sandbox.test.ts)
- [apps/api/src/platform/services/session-sandbox.ts](apps/api/src/platform/services/session-sandbox.ts)
- [apps/api/src/projects/index.ts](apps/api/src/projects/index.ts)
- [apps/api/src/projects/provider-transition/provider-transition-store.test.ts](apps/api/src/projects/provider-transition/provider-transition-store.test.ts)
- [apps/api/src/snapshots/build-context-cleanup.test.ts](apps/api/src/snapshots/build-context-cleanup.test.ts)
- [packages/db/drizzle/meta/20261109184842_snapshot.json](packages/db/drizzle/meta/20261109184842_snapshot.json)
- [packages/db/drizzle/meta/_journal.json](packages/db/drizzle/meta/_journal.json)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/schema/kortix.test.ts](packages/db/src/schema/kortix.test.ts)
- [packages/db/src/schema/kortix.ts](packages/db/src/schema/kortix.ts)
- [packages/db/src/types.ts](packages/db/src/types.ts)

</details>



## Purpose and scope

`packages/db` defines the PostgreSQL persistence model used by the API: the `kortix` schema, Drizzle table and enum definitions, exported database symbols, and the migration journal. This page covers the portions of the schema and migration workflow visible in the supplied files, plus the schema and migration-adjacent tests shown here. [packages/db/src/schema/kortix.ts:1-25](); [packages/db/src/index.ts:1-6](); [packages/db/drizzle/meta/_journal.json:1-17]()

Sources: `packages/db/src/schema/kortix.ts`, `packages/db/src/index.ts`, `packages/db/drizzle/meta/_journal.json`

## Package boundary and API integration

The package’s root entry point exports database-client helpers (`createDb`, `connectRetry`, and `instrumentSql`), the `Database` and `DbHooks` types, TLS support, and the `schema` namespace. It also re-exports commonly used tables, enums, types, and Drizzle relations, allowing consumers such as the API to import schema entities from `@kortix/db`. [packages/db/src/index.ts:1-6]()

The API declares `DATABASE_URL` as required in its environment schema. At API startup, the entry point calls `ensureSchema()` before booting services; on either resolution or rejection, it marks the schema ready and calls `bootServices('api')`. [apps/api/src/config.ts:121-137](); [apps/api/src/index.ts:63-82]()

### Natural-language to code-entity map: package exports

This diagram connects the data-layer concepts used by API code to the symbols that can be searched for in the package exports. The export list establishes the available entities; it does not by itself specify each entity’s behavior. [packages/db/src/index.ts:1-6](); [packages/db/src/index.ts:24-54](); [packages/db/src/index.ts:55-80](); [packages/db/src/index.ts:101-151](); [packages/db/src/index.ts:162-180]()

**Diagram: Data concepts mapped to `@kortix/db` export names**

```mermaid
flowchart LR
  Accounts["Accounts and memberships"] --> accountExports["accounts, accountMembers, accountMemberships"]
  Workspaces["Workspaces and projects"] --> projectExports["workspaces, projects, projectMembers"]
  Sessions["Project sessions and sandboxes"] --> sessionExports["projectSessions, sessionSandboxes, sessionSandboxesRelations"]
  Secrets["Project secret storage"] --> secretExports["projectSecrets, projectSecretTombstones, projectSessionSecretHandles"]
  Audit["Audit and usage records"] --> auditExports["auditEvents, auditEventsAll, auditArchiveChunks, usageEvents"]
  Billing["Credits and billing"] --> billingExports["billingCustomers, creditAccounts, creditLedger, creditUsage"]
  Gateway["LLM gateway records"] --> gatewayExports["gatewayRequestLogs, gatewayApiKeys, gatewayBudgets"]
  Connections["Database lifecycle"] --> clientExports["createDb, connectRetry, instrumentSql"]
```

Sources: `packages/db/src/index.ts`

### Natural-language to code-entity map: API persistence path

The API’s session-sandbox service imports Drizzle table entities from `@kortix/db` and uses the API’s shared `db` object. The service file describes provisioning a `session_sandboxes` row keyed by the project session ID; the test file describes exercising the real `provisionSessionSandbox` implementation with external dependencies mocked. [apps/api/src/platform/services/session-sandbox.ts:1-19](); [apps/api/src/platform/services/session-sandbox.test.ts:1-25](); [apps/api/src/platform/services/session-sandbox.test.ts:36-45]()

**Diagram: `provisionSessionSandbox` entities and persistence boundary**

```mermaid
flowchart LR
  SessionProvisioning["Session sandbox provisioning"] --> provisionFunction["provisionSessionSandbox"]
  provisionFunction --> sharedDb["shared/db db"]
  provisionFunction --> projectSessions["projectSessions"]
  provisionFunction --> sessionSandboxes["sessionSandboxes"]
  sessionSandboxes --> sessionSandboxesTable["kortix.session_sandboxes"]
  projectSessions --> projectSessionsTable["kortix.project_sessions"]
  testHarness["session-sandbox.test.ts"] --> provisionFunction
  testHarness --> pgDialect["PgDialect SQL compilation"]
```

Sources: `apps/api/src/platform/services/session-sandbox.ts`, `apps/api/src/platform/services/session-sandbox.test.ts`

## Schema namespace, tables, and enums

### PostgreSQL namespace and table definitions

The schema module creates `kortixSchema` with `pgSchema('kortix')`; its table declarations use that namespace. The shown definitions include `sales_event_outbox`, `contact_forms`, and `used_refresh_tokens`. [packages/db/src/schema/kortix.ts:1-25](); [packages/db/src/schema/kortix.ts:27-58]()

| Table symbol | PostgreSQL table | Visible shape and constraints |
|---|---|---|
| `salesEventOutbox` | `kortix.sales_event_outbox` | Primary key `event_id`; JSONB payload; creation and availability timestamps; attempt counter; optional lease token, delivery/dead-letter timestamps, and last error; partial index for due undelivered, non-dead-lettered records. [packages/db/src/schema/kortix.ts:27-39]() |
| `contactForms` | `kortix.contact_forms` | Random UUID primary key, creation timestamp, JSONB `data` defaulting to an empty object, and RLS enabled. The comment describes the submission payload as retained verbatim and identifies an AFTER INSERT trigger that enqueues a Sales outbox row in the same transaction. [packages/db/src/schema/kortix.ts:41-53]() |
| `usedRefreshTokens` | `kortix.used_refresh_tokens` | `token_hash` primary key and required expiry timestamp. [packages/db/src/schema/kortix.ts:55-58]() |

Sources: `packages/db/src/schema/kortix.ts`

The package entry point exposes a much larger schema surface, including accounts and memberships, projects and project members, secrets, project sessions, session sandboxes, session logs, audit records, billing and credit tables, gateway records, drives, notifications, and app deployment entities. The export list is a convenient index of symbols; individual table definitions remain in the schema module. [packages/db/src/index.ts:24-54](); [packages/db/src/index.ts:55-80](); [packages/db/src/index.ts:101-151](); [packages/db/src/index.ts:162-180](); [packages/db/src/index.ts:219-253]()

Sources: `packages/db/src/index.ts`

### Enums and compatibility considerations

The shown enums encode sandbox and project lifecycle values, project access, session lifecycle commands, provider transitions, project roles, and secret-delivery policy. The schema comments document compatibility constraints for some values: the database enum retains retired project-role members because PostgreSQL cannot drop an enum member, and `e2b` remains in the provider enum for legacy rows even though the API’s live provider-name type excludes it. [packages/db/src/schema/kortix.ts:60-75](); [packages/db/src/schema/kortix.ts:101-153](); [packages/db/src/schema/kortix.ts:155-177](); [apps/api/src/config.ts:46-50](); [apps/api/src/platform/providers/index.ts:10-16]()

| Enum symbol | Values shown | Notes |
|---|---|---|
| `sandboxStatusEnum` | `provisioning`, `active`, `stopped`, `archived`, `error` | Sandbox state values. [packages/db/src/schema/kortix.ts:60-66]() |
| `sandboxProviderEnum` | `daytona`, `platinum`, `e2b` | `e2b` remains in the database enum for compatibility; the API’s live `SandboxProviderName` type is `platinum` or `daytona`. [packages/db/src/schema/kortix.ts:68-72](); [apps/api/src/config.ts:46-50]() |
| `projectStatusEnum` | `active`, `archived` | Project status. [packages/db/src/schema/kortix.ts:74-74]() |
| `projectSecretStrategyEnum` | `runtime`, `egress`, `broker`, `denied` | The comment defines a strictness ordering; composition takes the maximum, so declarations can strengthen but not weaken delivery. It also warns that values should be appended rather than inserted to avoid re-ranking stored rows. [packages/db/src/schema/kortix.ts:76-106]() |
| `projectSecretConsumerEnum` | `sandbox`, `llm_gateway`, `connector`, `git_proxy`, `http_broker`, `network` | The comment describes the enum as identifying services allowed to receive decrypted project-secret values. [packages/db/src/schema/kortix.ts:108-116]() |
| `projectSessionStatusEnum` | `queued`, `branching`, `provisioning`, `running`, `stopped`, `failed`, `completed` | Project-session lifecycle states. [packages/db/src/schema/kortix.ts:118-126]() |
| `sessionLifecycleCommandStatusEnum` | `queued`, `running`, `succeeded`, `failed`, `dead_lettered` | Durable session-lifecycle command states. [packages/db/src/schema/kortix.ts:128-131]() |
| `providerTransitionStatusEnum` | `pending`, `building`, `ready`, `activating`, `activated`, `failed`, `superseded`, `cancelled` | The comment describes a prepare/verify/activate transition lifecycle. [packages/db/src/schema/kortix.ts:133-153]() |
| `projectRoleEnum` | `manager`, `editor`, `member`, `viewer` | The comment identifies `manager` and `member` as assignable roles and explains that retired values remain in the database enum for compatibility. [packages/db/src/schema/kortix.ts:155-171]() |
| `projectAccessRequestStatusEnum` | `pending`, `approved`, `rejected` | Project-access request states. [packages/db/src/schema/kortix.ts:173-177]() |

Sources: `packages/db/src/schema/kortix.ts`, `apps/api/src/config.ts`, `apps/api/src/platform/providers/index.ts`

The schema test checks selected namespace assignments and enum values. It verifies that sampled tables belong to `kortix`, checks ordering and values for lifecycle enums, and asserts that the retired project-role members remain present. [packages/db/src/schema/kortix.test.ts:76-87](); [packages/db/src/schema/kortix.test.ts:89-170]()

Sources: `packages/db/src/schema/kortix.test.ts`

## Migration journal and schema readiness

The shown Drizzle journal declares version `7`, PostgreSQL dialect, and an ordered `entries` array. Each displayed entry contains an index, version, timestamp, migration tag, and `breakpoints: true`. The first displayed migration tag is `20260716021754_rebaseline_kortix_schema_20260716`; subsequent displayed tags identify incremental schema changes. [packages/db/drizzle/meta/_journal.json:1-17](); [packages/db/drizzle/meta/_journal.json:18-65]()

The API startup path calls `ensureSchema()` before `bootServices('api')`. The supplied code does not show the implementation of `ensureSchema()` or the command used to apply migrations, so this page does not infer their internal behavior from the startup call alone. [apps/api/src/index.ts:63-82]()

| Migration-journal field | Meaning visible in the supplied metadata |
|---|---|
| `version` | Journal format version, shown as `7`. [packages/db/drizzle/meta/_journal.json:1-3]() |
| `dialect` | Database dialect, shown as `postgresql`. [packages/db/drizzle/meta/_journal.json:1-4]() |
| `idx` | Ordered entry index, starting at `0` in the displayed entries. [packages/db/drizzle/meta/_journal.json:4-10]() |
| `tag` | Migration identifier, such as the rebaseline tag and later sandbox-provider or account-model tags. [packages/db/drizzle/meta/_journal.json:4-17](); [packages/db/drizzle/meta/_journal.json:18-38]() |
| `breakpoints` | Boolean metadata shown as `true` for the displayed entries. [packages/db/drizzle/meta/_journal.json:4-10]() |

Sources: `packages/db/drizzle/meta/_journal.json`, `apps/api/src/index.ts`

### Migration-to-runtime flow

The diagram separates the artifacts and calls that are directly visible: schema definitions and migration metadata are package files; API startup invokes `ensureSchema()` before service boot. The supplied material does not show the migration runner’s implementation. [packages/db/src/schema/kortix.ts:1-25](); [packages/db/drizzle/meta/_journal.json:1-17](); [apps/api/src/index.ts:63-82]()

**Diagram: Schema artifacts and API startup readiness**

```mermaid
flowchart LR
  schemaFile["packages/db/src/schema/kortix.ts"] --> drizzleSchema["Drizzle kortix schema"]
  journalFile["packages/db/drizzle/meta/_journal.json"] --> migrationMetadata["PostgreSQL migration journal"]
  apiEntry["apps/api/src/index.ts"] --> ensureSchema["ensureSchema()"]
  ensureSchema --> readySuccess["markSchemaReady()"]
  ensureSchema --> readyFailure["catch: markSchemaReady()"]
  readySuccess --> bootServices["bootServices('api')"]
  readyFailure --> bootServices
```

Sources: `packages/db/src/schema/kortix.ts`, `packages/db/drizzle/meta/_journal.json`, `apps/api/src/index.ts`

## Testing and data-integrity checks

### Schema-definition tests

`packages/db/src/schema/kortix.test.ts` uses Drizzle’s `getTableConfig` and `getViewConfig` utilities and defines helpers to inspect column names, index names, and primary-key columns. The shown tests verify the `kortix` namespace, sampled table schema placement, enum names and values, and selected audit-ledger columns and indexes. [packages/db/src/schema/kortix.test.ts:1-74](); [packages/db/src/schema/kortix.test.ts:76-170](); [packages/db/src/schema/kortix.test.ts:172-211]()

These tests validate Drizzle’s declared schema shape; the shown file does not establish that they connect to a live PostgreSQL database. The migration-adjacent API test below explicitly describes an offline test setup. [packages/db/src/schema/kortix.test.ts:1-74](); [apps/api/src/platform/services/session-sandbox.test.ts:20-25]()

Sources: `packages/db/src/schema/kortix.test.ts`, `apps/api/src/platform/services/session-sandbox.test.ts`

### Migration-adjacent persistence test

The `session-sandbox.test.ts` test targets a race in which a session can be deleted while sandbox provisioning is still running. Its documented guards prevent the detached provisioning work from overwriting archived/stopped state or opening compute metering for a deleted session. The test runs `provisionSessionSandbox` with external dependencies mocked and uses a lightweight fake database; Drizzle’s `PgDialect` compiles the actual update conditions to SQL text so the test can assert on guard clauses without live PostgreSQL. [apps/api/src/platform/services/session-sandbox.test.ts:1-25]()

The test also documents an isolation constraint: run the file in its own `bun test <file>` invocation because `mock.module` and the ES module cache are process-global and mocks may leak across files when suites are batched. [apps/api/src/platform/services/session-sandbox.test.ts:28-35]()

| Test concern | Test mechanism |
|---|---|
| Deleted session cannot be resurrected by completion writes | Verify conditional updates and the documented `RETURNING` guard for the sandbox row. [apps/api/src/platform/services/session-sandbox.test.ts:11-18]() |
| SQL guards are tested, not only mock bookkeeping | Compile Drizzle conditions with `PgDialect` and inspect rendered SQL and parameters. [apps/api/src/platform/services/session-sandbox.test.ts:20-25](); [apps/api/src/platform/services/session-sandbox.test.ts:45-45]() |
| Provider, snapshot, token, billing, and gateway dependencies are isolated | Mock external modules while driving the real provisioning function. [apps/api/src/platform/services/session-sandbox.test.ts:20-25]() |
| Test isolation avoids process-global mock leakage | Invoke the test file separately, as documented in the test. [apps/api/src/platform/services/session-sandbox.test.ts:28-35]() |

Sources: `apps/api/src/platform/services/session-sandbox.test.ts`

### Provisioning behavior connected to the schema

`session-sandbox.ts` imports `projectSessions` and `sessionSandboxes` from `@kortix/db`, and its header describes the new sandbox row as keyed by the caller-supplied project-session UUID. The function’s documented path returns after inserting a row in `provisioning`; provider creation then runs in a detached background task. [apps/api/src/platform/services/session-sandbox.ts:1-19]()

The test’s stated race fix makes the final sandbox update conditional on the sandbox not already being archived and constrains the project-session transition to provisioning statuses. If the sandbox update returns no row, the test documentation says the newly created provider box is removed and metering is not opened. [apps/api/src/platform/services/session-sandbox.test.ts:11-18]()

Sources: `apps/api/src/platform/services/session-sandbox.ts`, `apps/api/src/platform/services/session-sandbox.test.ts`

## Operational notes

- The API requires `DATABASE_URL`; its environment schema reports a validation error when the variable is missing. [apps/api/src/config.ts:121-137]()
- The API entry point runs `ensureSchema()` before service boot, but the supplied files do not include that function’s implementation or migration-execution details. [apps/api/src/index.ts:63-82]()
- The Drizzle schema and migration journal are separate artifacts in the supplied tree: table/enum definitions are under `packages/db/src/schema`, while migration ordering metadata is in `packages/db/drizzle/meta/_journal.json`. [packages/db/src/schema/kortix.ts:1-25](); [packages/db/drizzle/meta/_journal.json:1-17]()
- Schema tests inspect Drizzle metadata and declared values; the migration-adjacent session test uses generated SQL conditions rather than a live database. [packages/db/src/schema/kortix.test.ts:64-87](); [apps/api/src/platform/services/session-sandbox.test.ts:20-25]()

Sources: `apps/api/src/config.ts`, `apps/api/src/index.ts`, `packages/db/src/schema/kortix.ts`, `packages/db/src/schema/kortix.test.ts`, `packages/db/drizzle/meta/_journal.json`, `apps/api/src/platform/services/session-sandbox.test.ts`

---

# Page: Sessions & Runtime Orchestration

# Sessions & Runtime Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-29T012945Z-classify-a-provider-stop-confirm-timeout-in-a-transitional-s.md](.agents/skills/learnings/entries/2026-09-29T012945Z-classify-a-provider-stop-confirm-timeout-in-a-transitional-s.md)
- [.agents/skills/learnings/entries/2026-09-30T191735Z-retry-the-managed-repo-seed-push-with-backoff-while-a-new-re.md](.agents/skills/learnings/entries/2026-09-30T191735Z-retry-the-managed-repo-seed-push-with-backoff-while-a-new-re.md)
- [.agents/skills/learnings/entries/2026-10-22T185638Z-guard-every-web-proxy-destination-with-the-shared-pinned-ssr.md](.agents/skills/learnings/entries/2026-10-22T185638Z-guard-every-web-proxy-destination-with-the-shared-pinned-ssr.md)
- [.agents/skills/learnings/entries/2026-10-29T172032Z-make-an-unchanged-session-log-re-send-cost-the-api-no-write.md](.agents/skills/learnings/entries/2026-10-29T172032Z-make-an-unchanged-session-log-re-send-cost-the-api-no-write.md)
- [.agents/skills/learnings/entries/2026-10-30T020334Z-make-a-session-log-re-send-of-changed-puts-cost-one-insert-p.md](.agents/skills/learnings/entries/2026-10-30T020334Z-make-a-session-log-re-send-of-changed-puts-cost-one-insert-p.md)
- [.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md](.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md)
- [apps/api/src/__tests__/integration-email-channel.test.ts](apps/api/src/__tests__/integration-email-channel.test.ts)
- [apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts](apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts)
- [apps/api/src/__tests__/integration-multi-agent.test.ts](apps/api/src/__tests__/integration-multi-agent.test.ts)
- [apps/api/src/__tests__/integration-prompt-inbox.test.ts](apps/api/src/__tests__/integration-prompt-inbox.test.ts)
- [apps/api/src/__tests__/integration-sandbox-turn-lifecycle.test.ts](apps/api/src/__tests__/integration-sandbox-turn-lifecycle.test.ts)
- [apps/api/src/__tests__/integration-session-log-ingest.test.ts](apps/api/src/__tests__/integration-session-log-ingest.test.ts)
- [apps/api/src/__tests__/integration-session-log-read.test.ts](apps/api/src/__tests__/integration-session-log-read.test.ts)
- [apps/api/src/__tests__/unit-email-channel.test.ts](apps/api/src/__tests__/unit-email-channel.test.ts)
- [apps/api/src/__tests__/unit-session-origin.test.ts](apps/api/src/__tests__/unit-session-origin.test.ts)
- [apps/api/src/channels/email/routes.ts](apps/api/src/channels/email/routes.ts)
- [apps/api/src/channels/email/session.ts](apps/api/src/channels/email/session.ts)
- [apps/api/src/channels/email/types.ts](apps/api/src/channels/email/types.ts)
- [apps/api/src/projects/github-rate-limit.test.ts](apps/api/src/projects/github-rate-limit.test.ts)
- [apps/api/src/projects/goals/rules.ts](apps/api/src/projects/goals/rules.ts)
- [apps/api/src/projects/goals/service.ts](apps/api/src/projects/goals/service.ts)
- [apps/api/src/projects/goals/store.ts](apps/api/src/projects/goals/store.ts)
- [apps/api/src/projects/lib/compile-agent-config.test.ts](apps/api/src/projects/lib/compile-agent-config.test.ts)
- [apps/api/src/projects/lib/compile-agent-config.ts](apps/api/src/projects/lib/compile-agent-config.ts)
- [apps/api/src/projects/lib/provision-idempotency.test.ts](apps/api/src/projects/lib/provision-idempotency.test.ts)
- [apps/api/src/projects/lib/provision-idempotency.ts](apps/api/src/projects/lib/provision-idempotency.ts)
- [apps/api/src/projects/lib/session-event-stream.ts](apps/api/src/projects/lib/session-event-stream.ts)
- [apps/api/src/projects/lib/session-origin.ts](apps/api/src/projects/lib/session-origin.ts)
- [apps/api/src/projects/lib/session-runtime-env.test.ts](apps/api/src/projects/lib/session-runtime-env.test.ts)
- [apps/api/src/projects/lib/session-runtime-env.ts](apps/api/src/projects/lib/session-runtime-env.ts)
- [apps/api/src/projects/lib/session-transcript-mirror.test.ts](apps/api/src/projects/lib/session-transcript-mirror.test.ts)
- [apps/api/src/projects/lib/session-transcript-mirror.ts](apps/api/src/projects/lib/session-transcript-mirror.ts)
- [apps/api/src/projects/lib/session-transcript.test.ts](apps/api/src/projects/lib/session-transcript.test.ts)
- [apps/api/src/projects/lib/session-transcript.ts](apps/api/src/projects/lib/session-transcript.ts)
- [apps/api/src/projects/lib/session-turn-read.ts](apps/api/src/projects/lib/session-turn-read.ts)
- [apps/api/src/projects/lib/sessions.ts](apps/api/src/projects/lib/sessions.ts)
- [apps/api/src/projects/managed-repo-seed.test.ts](apps/api/src/projects/managed-repo-seed.test.ts)
- [apps/api/src/projects/managed-repo-seed.ts](apps/api/src/projects/managed-repo-seed.ts)
- [apps/api/src/projects/provision-core.ts](apps/api/src/projects/provision-core.ts)
- [apps/api/src/projects/reaping/box-reaper.ts](apps/api/src/projects/reaping/box-reaper.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts](apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.test.ts](apps/api/src/projects/reaping/parked-runtime-verification.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.ts](apps/api/src/projects/reaping/parked-runtime-verification.ts)
- [apps/api/src/projects/reaping/policy.ts](apps/api/src/projects/reaping/policy.ts)
- [apps/api/src/projects/reaping/sandbox-state-sync.test.ts](apps/api/src/projects/reaping/sandbox-state-sync.test.ts)
- [apps/api/src/projects/reaping/sandbox-state-sync.ts](apps/api/src/projects/reaping/sandbox-state-sync.ts)
- [apps/api/src/projects/reaping/stop-box.test.ts](apps/api/src/projects/reaping/stop-box.test.ts)
- [apps/api/src/projects/reaping/stop-box.ts](apps/api/src/projects/reaping/stop-box.ts)
- [apps/api/src/projects/reaping/stuck-provisioning.ts](apps/api/src/projects/reaping/stuck-provisioning.ts)
- [apps/api/src/projects/reaping/stuck-sessions.ts](apps/api/src/projects/reaping/stuck-sessions.ts)
- [apps/api/src/projects/routes/session-log.ts](apps/api/src/projects/routes/session-log.ts)
- [apps/api/src/projects/routes/session-prompts.ts](apps/api/src/projects/routes/session-prompts.ts)
- [apps/api/src/projects/routes/session-runtime-turn.test.ts](apps/api/src/projects/routes/session-runtime-turn.test.ts)
- [apps/api/src/projects/routes/session-stream.test.ts](apps/api/src/projects/routes/session-stream.test.ts)
- [apps/api/src/projects/routes/session-stream.ts](apps/api/src/projects/routes/session-stream.ts)
- [apps/api/src/projects/routes/session-transcripts.ts](apps/api/src/projects/routes/session-transcripts.ts)
- [apps/api/src/projects/runtime-identity-park-ledger.test.ts](apps/api/src/projects/runtime-identity-park-ledger.test.ts)
- [apps/api/src/projects/runtime-identity.ts](apps/api/src/projects/runtime-identity.ts)
- [apps/api/src/projects/sandbox-fetch.ts](apps/api/src/projects/sandbox-fetch.ts)
- [apps/api/src/projects/sandbox-reaper.test.ts](apps/api/src/projects/sandbox-reaper.test.ts)
- [apps/api/src/projects/sandbox-turn-lifecycle.test.ts](apps/api/src/projects/sandbox-turn-lifecycle.test.ts)
- [apps/api/src/projects/sandbox-turn-lifecycle.ts](apps/api/src/projects/sandbox-turn-lifecycle.ts)
- [apps/api/src/projects/session-lifecycle/README.md](apps/api/src/projects/session-lifecycle/README.md)
- [apps/api/src/projects/session-lifecycle/__tests__/queued-continue-inbox-delivery.test.ts](apps/api/src/projects/session-lifecycle/__tests__/queued-continue-inbox-delivery.test.ts)
- [apps/api/src/projects/session-lifecycle/__tests__/stop.test.ts](apps/api/src/projects/session-lifecycle/__tests__/stop.test.ts)
- [apps/api/src/projects/session-lifecycle/__tests__/undelivered-prompts.test.ts](apps/api/src/projects/session-lifecycle/__tests__/undelivered-prompts.test.ts)
- [apps/api/src/projects/session-lifecycle/actions.ts](apps/api/src/projects/session-lifecycle/actions.ts)
- [apps/api/src/projects/session-lifecycle/command-transitions.ts](apps/api/src/projects/session-lifecycle/command-transitions.ts)
- [apps/api/src/projects/session-lifecycle/inbox-admission.test.ts](apps/api/src/projects/session-lifecycle/inbox-admission.test.ts)
- [apps/api/src/projects/session-lifecycle/inbox-admission.ts](apps/api/src/projects/session-lifecycle/inbox-admission.ts)
- [apps/api/src/projects/session-lifecycle/inbox-rows.ts](apps/api/src/projects/session-lifecycle/inbox-rows.ts)
- [apps/api/src/projects/session-lifecycle/index.ts](apps/api/src/projects/session-lifecycle/index.ts)
- [apps/api/src/projects/session-lifecycle/queued-continue-delivery.ts](apps/api/src/projects/session-lifecycle/queued-continue-delivery.ts)
- [apps/api/src/projects/session-lifecycle/queued-continue.ts](apps/api/src/projects/session-lifecycle/queued-continue.ts)
- [apps/api/src/projects/session-lifecycle/redelivery.ts](apps/api/src/projects/session-lifecycle/redelivery.ts)
- [apps/api/src/projects/session-lifecycle/stop.ts](apps/api/src/projects/session-lifecycle/stop.ts)
- [apps/api/src/projects/session-lifecycle/store.test.ts](apps/api/src/projects/session-lifecycle/store.test.ts)
- [apps/api/src/projects/session-lifecycle/store.ts](apps/api/src/projects/session-lifecycle/store.ts)
- [apps/api/src/projects/session-lifecycle/types.ts](apps/api/src/projects/session-lifecycle/types.ts)
- [apps/api/src/projects/session-lifecycle/undelivered-prompts.ts](apps/api/src/projects/session-lifecycle/undelivered-prompts.ts)
- [apps/api/src/projects/session-log-ingest.ts](apps/api/src/projects/session-log-ingest.ts)
- [apps/api/src/projects/session-log-pointer-read.integration.test.ts](apps/api/src/projects/session-log-pointer-read.integration.test.ts)
- [apps/api/src/projects/session-log-read.ts](apps/api/src/projects/session-log-read.ts)
- [apps/api/src/projects/session-turn-ledger.ts](apps/api/src/projects/session-turn-ledger.ts)
- [apps/api/src/projects/stop-reason.test.ts](apps/api/src/projects/stop-reason.test.ts)
- [apps/api/src/projects/stop-reason.ts](apps/api/src/projects/stop-reason.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/shared-sources.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/shared-sources.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/web-proxy-ssrf.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/web-proxy-ssrf.test.ts)
- [apps/kortix-sandbox-agent-server/src/main.ts](apps/kortix-sandbox-agent-server/src/main.ts)
- [packages/api-contract/src/__tests__/session-log-shape.snapshot.txt](packages/api-contract/src/__tests__/session-log-shape.snapshot.txt)
- [packages/api-contract/src/__tests__/session-log-switch.test.ts](packages/api-contract/src/__tests__/session-log-switch.test.ts)
- [packages/api-contract/src/sandbox-layout.ts](packages/api-contract/src/sandbox-layout.ts)
- [packages/api-contract/src/session-log/index.ts](packages/api-contract/src/session-log/index.ts)
- [packages/api-contract/src/session-log/wire.ts](packages/api-contract/src/session-log/wire.ts)
- [packages/shared/src/ssrf-guard.ts](packages/shared/src/ssrf-guard.ts)
- [tests/src/core/agentic-ownership.ts](tests/src/core/agentic-ownership.ts)
- [tests/src/core/shard.ts](tests/src/core/shard.ts)
- [tests/src/fixtures/session-transcript.ts](tests/src/fixtures/session-transcript.ts)
- [tests/src/flows/drive-search.flow.ts](tests/src/flows/drive-search.flow.ts)
- [tests/src/flows/session-log.flow.ts](tests/src/flows/session-log.flow.ts)
- [tests/src/flows/workspace-auth.flow.ts](tests/src/flows/workspace-auth.flow.ts)
- [tests/unit/shard.test.ts](tests/unit/shard.test.ts)

</details>



This page outlines the architecture for session lifecycles, runtime environment provisioning, agent configuration compilation, background reaping, transcripts, and session logging within CompanyOS (`apps/api/src/projects/lib/sessions.ts`) [apps/api/src/projects/lib/sessions.ts:1-4](). CompanyOS coordinates isolated execution sandboxes, compiles project manifests, and tracks agent turns across distributed provider backends.

---

## Session Lifecycle & States

The session lifecycle manages creation, execution, pauses, and cleanup of agent workspaces. Sessions transition through statuses such as `created`, `ready`, `continued`, `queued`, `pending`, `failed`, and `deleted` (`apps/api/src/projects/session-lifecycle/actions.ts`) [apps/api/src/projects/session-lifecycle/actions.ts:61-98]. When a session is deleted via `deleteSession()`, prompt attachments are released, public shares are revoked, and sandboxes are archived for deferred removal [apps/api/src/projects/session-lifecycle/actions.ts:61-155].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Session Request"] --> B["Session Creation"]
        B --> C["Active Execution"]
        C --> D["Idle Expiry / Stop"]
        C --> E["Session Deletion"]
        E --> F["Tombstone & Archive"]
    end

    subgraph "Code Entity Space"
        A --> G["createSessionCommand apps/api/src/projects/session-lifecycle/types.ts"]
        G --> H["transitionSession apps/api/src/projects/session-lifecycle/status-transitions.ts"]
        C --> I["beginSandboxTurn apps/api/src/projects/sandbox-turn-lifecycle.ts"]
        D --> J["stopExpiredBox apps/api/src/projects/reaping/stop-box.ts"]
        E --> K["deleteSession apps/api/src/projects/session-lifecycle/actions.ts"]
        K --> L["attemptArchivedBoxRemoval apps/api/src/projects/reaping/archived-box-removal.ts"]
    end
```
Sources: `apps/api/src/projects/session-lifecycle/actions.ts:61-155`, `apps/api/src/projects/session-lifecycle/types.ts:108-140`, `apps/api/src/projects/sandbox-turn-lifecycle.ts:149-177`

---

## Runtime Environment & Agent Config Compilation

When initializing a session, CompanyOS compiles project specifications into runtime variables and configuration bundles (`apps/api/src/projects/lib/session-runtime-env.ts`) [apps/api/src/projects/lib/session-runtime-env.ts:83-133]. The `buildSessionRuntimeEnv` function injects repository URLs, branch constraints, API endpoints, and compiled agent settings (`compile-agent-config.ts`) [apps/api/src/projects/lib/compile-agent-config.ts:1-100] into the execution environment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Manifest & Project Context"] --> B["Compile Agent Configuration"]
        B --> C["Build Sandbox Environment Variables"]
        C --> D["Inject into Sandbox Daemon"]
    end

    subgraph "Code Entity Space"
        A --> E["compileAgentConfig apps/api/src/projects/lib/compile-agent-config.ts"]
        E --> F["agentConfigEtag apps/api/src/projects/lib/compile-agent-config.ts"]
        B --> G["encodeCompiledAgentConfigEnv packages/api-contract/src/compiled-agent-config-env.ts"]
        C --> H["buildSessionRuntimeEnv apps/api/src/projects/lib/session-runtime-env.ts"]
        H --> I["workspaceSetupEnv apps/api/src/projects/lib/session-runtime-env.ts"]
    end
```
Sources: `apps/api/src/projects/lib/session-runtime-env.ts:83-133`, `apps/api/src/projects/lib/compile-agent-config.ts:1-50`

---

## Sandbox Provisioning & Snapshots

Sandboxes execute within isolated providers such as Platinum or Daytona. Provisioning utilizes layered Dockerfiles, custom build contexts, and pre-warmed templates to initialize environments rapidly. 

For full technical details on image building, providers, and snapshot layers, see [Sandbox Provisioning & Snapshots](#2.4.1).

Sources: `apps/api/src/projects/lib/sessions.ts:1-5`

---

## Sandbox Proxy, Previews & Hosted Apps

Requests destined for sandboxes route through proxy layers handling authentication, retry budgets, and share links. Hosted applications running inside sandboxes are exposed via public proxy workers.

For full technical details on preview proxy routes, retry mechanics, and deployment workers, see [Sandbox Proxy, Previews & Hosted Apps](#2.4.2).

Sources: `apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:1-33`

---

## Reaping, Liveness & Turn Management

The sandbox reaper (`apps/api/src/projects/reaping/box-reaper.ts`) acts as a background backstop ensuring that expired sandboxes (`deadline_at <= now()`) are deterministically stopped and billing meters are closed [apps/api/src/projects/reaping/box-reaper.ts:1-34]. Active tool executions are tracked via `session_sandboxes.metadata.activeTurns` (`apps/api/src/projects/sandbox-turn-lifecycle.ts`) to prevent premature idle termination while agents execute tasks [apps/api/src/projects/sandbox-turn-lifecycle.ts:1-18].

Sources: `apps/api/src/projects/reaping/box-reaper.ts:1-34`, `apps/api/src/projects/sandbox-turn-lifecycle.ts:1-18`

---

## Transcripts & Session Logs

Agent sessions emit structured state updates, turn events, and execution logs. These artifacts are persisted, mirrored, and queried via API endpoints (`apps/api/src/projects/routes/session-log.ts` and `apps/api/src/projects/lib/session-transcript.ts`) to render historical threads and debug active sandbox states.

Sources: `apps/api/src/projects/routes/session-log.ts:1-10`, `apps/api/src/projects/lib/session-transcript.ts:1-20`

---

# Page: Sandbox Provisioning & Snapshots

# Sandbox Provisioning & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-13T124701Z-claim-every-provider-mutating-repair-with-a-row-cas-never-a.md](.agents/skills/learnings/entries/2026-10-13T124701Z-claim-every-provider-mutating-repair-with-a-row-cas-never-a.md)
- [.agents/skills/learnings/entries/2026-10-14T212226Z-report-repairing-only-when-a-repair-will-run-and-request-a-d.md](.agents/skills/learnings/entries/2026-10-14T212226Z-report-repairing-only-when-a-repair-will-run-and-request-a-d.md)
- [.agents/skills/learnings/entries/2026-10-16T091934Z-trust-a-per-replica-memo-of-a-box-s-env-only-while-the-durab.md](.agents/skills/learnings/entries/2026-10-16T091934Z-trust-a-per-replica-memo-of-a-box-s-env-only-while-the-durab.md)
- [.agents/skills/learnings/entries/2026-11-03T224500Z-every-file-an-image-fingerprint-hashes-must-be-in-the-api-runtime-image.md](.agents/skills/learnings/entries/2026-11-03T224500Z-every-file-an-image-fingerprint-hashes-must-be-in-the-api-runtime-image.md)
- [.trivyignore](.trivyignore)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/scripts/legacy-runtime-sweep.ts](apps/api/scripts/legacy-runtime-sweep.ts)
- [apps/api/src/__tests__/helpers/env-sync-durable-fake.ts](apps/api/src/__tests__/helpers/env-sync-durable-fake.ts)
- [apps/api/src/__tests__/integration-legacy-bootstrap-claim.test.ts](apps/api/src/__tests__/integration-legacy-bootstrap-claim.test.ts)
- [apps/api/src/__tests__/integration-session-drive-conflicts.test.ts](apps/api/src/__tests__/integration-session-drive-conflicts.test.ts)
- [apps/api/src/__tests__/unit-api-dockerfile-runtime-artifacts.test.ts](apps/api/src/__tests__/unit-api-dockerfile-runtime-artifacts.test.ts)
- [apps/api/src/__tests__/unit-daytona-snapshot-context.test.ts](apps/api/src/__tests__/unit-daytona-snapshot-context.test.ts)
- [apps/api/src/__tests__/unit-dockerfile-layer.test.ts](apps/api/src/__tests__/unit-dockerfile-layer.test.ts)
- [apps/api/src/__tests__/unit-permissions-policy.test.ts](apps/api/src/__tests__/unit-permissions-policy.test.ts)
- [apps/api/src/__tests__/unit-platinum-snapshot-size.test.ts](apps/api/src/__tests__/unit-platinum-snapshot-size.test.ts)
- [apps/api/src/__tests__/unit-public-edge-rate-limit.test.ts](apps/api/src/__tests__/unit-public-edge-rate-limit.test.ts)
- [apps/api/src/__tests__/unit-runtime-versions.test.ts](apps/api/src/__tests__/unit-runtime-versions.test.ts)
- [apps/api/src/__tests__/unit-snapshot-hash-fingerprint.test.ts](apps/api/src/__tests__/unit-snapshot-hash-fingerprint.test.ts)
- [apps/api/src/middleware/public-edge-rate-limit.ts](apps/api/src/middleware/public-edge-rate-limit.ts)
- [apps/api/src/platform/providers/platinum-start-restore.test.ts](apps/api/src/platform/providers/platinum-start-restore.test.ts)
- [apps/api/src/projects/lib/agent-config-push.test.ts](apps/api/src/projects/lib/agent-config-push.test.ts)
- [apps/api/src/projects/lib/env-sync-coalescer.test.ts](apps/api/src/projects/lib/env-sync-coalescer.test.ts)
- [apps/api/src/projects/lib/env-sync-coalescer.ts](apps/api/src/projects/lib/env-sync-coalescer.ts)
- [apps/api/src/projects/lib/env-sync-durable-state.test.ts](apps/api/src/projects/lib/env-sync-durable-state.test.ts)
- [apps/api/src/projects/lib/env-sync-durable-state.ts](apps/api/src/projects/lib/env-sync-durable-state.ts)
- [apps/api/src/projects/lib/env-sync-skip-decision.ts](apps/api/src/projects/lib/env-sync-skip-decision.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.test.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.sh](apps/api/src/projects/lib/legacy-runtime-bootstrap.sh)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.test.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap.ts)
- [apps/api/src/projects/lib/legacy-runtime-dead-daemon.test.ts](apps/api/src/projects/lib/legacy-runtime-dead-daemon.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-repair-credential.test.ts](apps/api/src/projects/lib/legacy-runtime-repair-credential.test.ts)
- [apps/api/src/projects/lib/sandbox-env-push.ts](apps/api/src/projects/lib/sandbox-env-push.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.backoff.test.ts](apps/api/src/projects/lib/sandbox-env-sync.backoff.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.boundary.test.ts](apps/api/src/projects/lib/sandbox-env-sync.boundary.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.durable-skip.test.ts](apps/api/src/projects/lib/sandbox-env-sync.durable-skip.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.prefetch.test.ts](apps/api/src/projects/lib/sandbox-env-sync.prefetch.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.prompt.test.ts](apps/api/src/projects/lib/sandbox-env-sync.prompt.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.refresh-models.test.ts](apps/api/src/projects/lib/sandbox-env-sync.refresh-models.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.ts](apps/api/src/projects/lib/sandbox-env-sync.ts)
- [apps/api/src/projects/lib/trigger-model-override.test.ts](apps/api/src/projects/lib/trigger-model-override.test.ts)
- [apps/api/src/projects/routes/session-drives.ts](apps/api/src/projects/routes/session-drives.ts)
- [apps/api/src/projects/session-lifecycle/__tests__/deliver-env-prefetch.test.ts](apps/api/src/projects/session-lifecycle/__tests__/deliver-env-prefetch.test.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-fence.test.ts](apps/api/src/projects/session-lifecycle/runtime-wake-fence.test.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-fence.ts](apps/api/src/projects/session-lifecycle/runtime-wake-fence.ts)
- [apps/api/src/runtime-assets/__tests__/agent-route.test.ts](apps/api/src/runtime-assets/__tests__/agent-route.test.ts)
- [apps/api/src/runtime-assets/__tests__/manifest.test.ts](apps/api/src/runtime-assets/__tests__/manifest.test.ts)
- [apps/api/src/runtime-assets/index.ts](apps/api/src/runtime-assets/index.ts)
- [apps/api/src/runtime-assets/manifest.ts](apps/api/src/runtime-assets/manifest.ts)
- [apps/api/src/snapshots/build-context.ts](apps/api/src/snapshots/build-context.ts)
- [apps/api/src/snapshots/builder.ts](apps/api/src/snapshots/builder.ts)
- [apps/api/src/snapshots/daemon-build-fingerprint.test.ts](apps/api/src/snapshots/daemon-build-fingerprint.test.ts)
- [apps/api/src/snapshots/dockerfile-layer.ts](apps/api/src/snapshots/dockerfile-layer.ts)
- [apps/api/src/snapshots/meta-image-build-dedupe.test.ts](apps/api/src/snapshots/meta-image-build-dedupe.test.ts)
- [apps/api/src/snapshots/providers/daytona-snapshot-state-auth.test.ts](apps/api/src/snapshots/providers/daytona-snapshot-state-auth.test.ts)
- [apps/api/src/snapshots/providers/daytona.ts](apps/api/src/snapshots/providers/daytona.ts)
- [apps/api/src/snapshots/providers/index.ts](apps/api/src/snapshots/providers/index.ts)
- [apps/api/src/snapshots/providers/platinum.ts](apps/api/src/snapshots/providers/platinum.ts)
- [apps/api/src/snapshots/runtime-images.ts](apps/api/src/snapshots/runtime-images.ts)
- [apps/api/src/snapshots/template-runtime-fingerprint.ts](apps/api/src/snapshots/template-runtime-fingerprint.ts)
- [apps/api/src/snapshots/templates-fingerprint.test.ts](apps/api/src/snapshots/templates-fingerprint.test.ts)
- [apps/api/src/snapshots/templates.ts](apps/api/src/snapshots/templates.ts)
- [apps/kortix-app-runtime/build.sh](apps/kortix-app-runtime/build.sh)
- [apps/kortix-app-runtime/build_test.go](apps/kortix-app-runtime/build_test.go)
- [apps/kortix-app-runtime/caddy/go.mod](apps/kortix-app-runtime/caddy/go.mod)
- [apps/kortix-app-runtime/caddy/go.sum](apps/kortix-app-runtime/caddy/go.sum)
- [apps/kortix-sandbox-agent-server/src/__tests__/compiled-agent-config-env.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/compiled-agent-config-env.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/runtime-truth.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/runtime-truth.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/runtime-assets/runtime-truth.ts](apps/kortix-sandbox-agent-server/src/services/runtime-assets/runtime-truth.ts)
- [apps/sandbox/Dockerfile](apps/sandbox/Dockerfile)
- [apps/sandbox/MACHINE.md](apps/sandbox/MACHINE.md)
- [apps/sandbox/entrypoint.sh](apps/sandbox/entrypoint.sh)
- [apps/web/src/config/permissions-policy.test.ts](apps/web/src/config/permissions-policy.test.ts)
- [packages/shared/src/runtime-versions.json](packages/shared/src/runtime-versions.json)
- [packages/shared/src/runtime-versions.ts](packages/shared/src/runtime-versions.ts)
- [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap](packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap)
- [packages/shared/src/sandbox/__tests__/defaults.test.ts](packages/shared/src/sandbox/__tests__/defaults.test.ts)
- [packages/shared/src/sandbox/__tests__/drive-owner.test.ts](packages/shared/src/sandbox/__tests__/drive-owner.test.ts)
- [packages/shared/src/sandbox/__tests__/layer-render.test.ts](packages/shared/src/sandbox/__tests__/layer-render.test.ts)
- [packages/shared/src/sandbox/__tests__/layer-split.test.ts](packages/shared/src/sandbox/__tests__/layer-split.test.ts)
- [packages/shared/src/sandbox/__tests__/my-kortix-dockerfile.test.ts](packages/shared/src/sandbox/__tests__/my-kortix-dockerfile.test.ts)
- [packages/shared/src/sandbox/dockerfile-layer.ts](packages/shared/src/sandbox/dockerfile-layer.ts)
- [packages/ui/src/files/drives/session-drives-chip.tsx](packages/ui/src/files/drives/session-drives-chip.tsx)

</details>



## Purpose and scope

This page describes how sandbox templates are resolved, how a user Dockerfile is combined with the Kortix runtime layer, and how provider-neutral build context is used to produce sandbox images. It covers the visible implementation for Platinum and the shared staging contract; it does not detail session-start orchestration beyond the builder’s documented responsibilities. [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

Sources: [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

## Overview

A sandbox template is the durable description of the image a session can boot from. The template service combines platform-shared templates with project-specific templates, can synchronize `kortix.yaml` declarations into the database, and returns resolved template data for callers such as the snapshot builder. [apps/api/src/snapshots/templates.ts:1-12](); [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:92-99]()

The builder’s documented flow is to resolve a `(project, slug)` pair into a `ResolvedTemplate`, compute a content-addressed snapshot name, then ask the provider whether the image is active; if it is not, the builder builds inline. The provider is authoritative for image existence: the database row is a cache and audit log, not the decision-maker for whether an image exists. Build attempts are recorded in `project_snapshot_builds`. [apps/api/src/snapshots/builder.ts:1-14]()

Sources: [apps/api/src/snapshots/templates.ts:1-12](); [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:92-99](); [apps/api/src/snapshots/builder.ts:1-14]()

### Natural-language concepts mapped to code entities

| Concept | Code entity | Role |
|---|---|---|
| “Sandbox template” | `ResolvedTemplate` | Resolved template view consumed by boot and UI paths; includes source, image/Dockerfile inputs, resource sizing, provider state, and build metadata. [apps/api/src/snapshots/templates.ts:49-90]() |
| “Template catalog for a project” | `listTemplatesForProject` | Loads shared and project-specific template rows, with TOML synchronization and in-memory caching. [apps/api/src/snapshots/templates.ts:126-163]() |
| “Image build coordinator” | `builder.ts` orchestration | Resolves a template, derives snapshot identity, checks provider state, and initiates a build if needed. [apps/api/src/snapshots/builder.ts:1-14]() |
| “Provider-neutral build input” | `stageRuntimeBuildContext` / `StagedContext` | Shared build-context staging is explicitly used by the provider adapters; the staged result carries a context directory and Dockerfile paths. [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88]() |
| “Platinum snapshot” | Platinum template | Platinum templates are the snapshots; builds are submitted through `POST /v1/templates/from-build`. [apps/api/src/snapshots/providers/platinum.ts:1-11]() |
| “Daytona snapshot build” | `Image.fromDockerfile(ctx)` | The shared build-context module documents Daytona’s build submission path. [apps/api/src/snapshots/build-context.ts:4-9]() |

Sources: [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:126-163](); [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

### Provisioning flow: names in code and system responsibilities

**Diagram: template resolution to provider build**

```mermaid
flowchart LR
  Project["GitBackedProject"] --> List["listTemplatesForProject"]
  List --> Manifest["syncManifestTemplatesForProject"]
  List --> Resolved["ResolvedTemplate"]
  Resolved --> Builder["builder.ts"]
  Builder --> Identity["computeTemplateIdentity"]
  Identity --> Provider["SandboxProviderAdapter"]
  Provider --> Platinum["Platinum: POST /v1/templates/from-build"]
  Provider --> Daytona["Daytona: Image.fromDockerfile(ctx)"]
  Builder --> BuildLog["project_snapshot_builds"]
```

Sources: [apps/api/src/snapshots/templates.ts:92-99](); [apps/api/src/snapshots/templates.ts:126-163](); [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/providers/platinum.ts:1-11](); [apps/api/src/snapshots/build-context.ts:4-9]()

## Template resolution and identity inputs

### Template sources and precedence

`ResolvedTemplate.source` distinguishes `platform`, `toml`, and `ui` origins. A template can carry an image reference, a Dockerfile path or inline Dockerfile text, an entrypoint, resource sizing, and the `containerRuntime` setting. It also exposes provider/build state including `providerSnapshotName`, `contentHash`, `builtFromCommit`, `swapKey`, and per-provider `lastReady` records. [apps/api/src/snapshots/templates.ts:49-90]()

`listTemplatesForProject` is the project-facing catalog operation. It synchronizes TOML declarations into the database when required, then selects project rows and shared rows. If no rows exist, it synthesizes a platform default. If a project-specific row and a shared row use the same slug, the project row shadows the shared row. [apps/api/src/snapshots/templates.ts:126-163]()

The implementation uses two caches with different purposes: the resolved template list is cached for five seconds, while TOML synchronization is throttled per project for sixty seconds. `invalidateTemplateCache` removes the resolved-list cache entry for a project; callers can request `forceTomlSync` to bypass the normal synchronization timing. [apps/api/src/snapshots/templates.ts:101-124](); [apps/api/src/snapshots/templates.ts:126-141]()

Sources: [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:101-124](); [apps/api/src/snapshots/templates.ts:126-163]()

### Build identity, provider state, and readiness

The builder documents a content-addressed naming step after template resolution, using `computeTemplateIdentity`. It also documents the rule that provider state is checked on the boot path rather than trusting a database row as proof that an image still exists. [apps/api/src/snapshots/builder.ts:1-14]()

`findServableLastReadyImage` is an optimization for selecting a still-active prior image. It reads ready-image history for the project, slug, provider, and shared-template status; combines history with the template’s provider-specific `lastReady` record; derives candidate names; then asks the provider for an active candidate. Lookup failures return `null`, allowing the ordinary build path to proceed instead of failing boot. [apps/api/src/snapshots/builder.ts:97-149]()

`SESSION_IMAGE_BUDGET_MS` is declared as 8,000 milliseconds. Its comment describes the budget as the time a session start waits for an image choice before booting the image its project booted last. [apps/api/src/snapshots/builder.ts:152-156]()

Sources: [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/builder.ts:97-149](); [apps/api/src/snapshots/builder.ts:152-156]()

## Layered Dockerfile

### User base plus Kortix runtime

The layer renderer lives in `packages/shared/src/sandbox/dockerfile-layer.ts`; the API’s `apps/api/src/snapshots/dockerfile-layer.ts` is a re-export shim. [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [apps/api/src/snapshots/dockerfile-layer.ts:1-7]()

`buildLayeredDockerfile` takes literal user Dockerfile text plus Kortix artifact-layer options. The documented composition is the user’s Dockerfile followed by the Kortix runtime layer: defaults setup, workstation tooling, then defaults tail. The platform default Dockerfile is Ubuntu-based with `/workspace` as its working directory. [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [packages/shared/src/sandbox/dockerfile-layer.ts:58-75](); [packages/shared/src/sandbox/dockerfile-layer.ts:99-104]()

The workstation layer adds project-agent tools after the Kortix defaults setup. The visible implementation includes document and build tooling, the session desktop install command, and optional container-runtime support. When `containerRuntime` is enabled, it adds `kmod`, ensures a `docker` group, adds the `kortix` user to that group, and sets `KORTIX_CONTAINER_RUNTIME=1`. The workstation layer returns to `USER kortix` before the subsequent runtime setup. [packages/shared/src/sandbox/dockerfile-layer.ts:106-146]()

The golden rendered layer illustrates that the user’s `FROM` and `WORKDIR` precede the auto-injected Kortix runtime section. It also shows the standard account and workspace setup, runtime toolchain installation, and the transition into workstation packages. [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-34](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:81-90]()

Sources: [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [packages/shared/src/sandbox/dockerfile-layer.ts:58-75](); [packages/shared/src/sandbox/dockerfile-layer.ts:99-146](); [apps/api/src/snapshots/dockerfile-layer.ts:1-7](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-34](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:81-90]()

### Runtime toolchain and baked artifacts

The renderer’s toolchain setup uses pinned runtime versions and verifies downloaded artifacts with SHA-256 checks. The layer-render tests assert that the rendered text includes architecture-specific checksums and rejects remote shell-installer patterns. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-113]()

The golden layer shows a managed `kortix` user, a managed Python runtime installed through `uv`, and pinned Node/pnpm/npm/Bun versions. The renderer’s workstation implementation is documented as supporting project skills with document/build tools, the session desktop, a Python package floor, Chromium with `agent-browser`, and `anydoc`. [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:25-79](); [packages/shared/src/sandbox/dockerfile-layer.ts:106-111]()

The API’s unit tests assert that the rendered layer stages and installs `kortix-agent`, the `kortix` CLI, `MACHINE.md`, the Slack CLI assets, and the `kortix-entrypoint`. These tests also assert that the entrypoint is wired as the image entrypoint and that the user Dockerfile text remains at the beginning of the rendered image definition. [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

Sources: [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-113](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:25-79](); [packages/shared/src/sandbox/dockerfile-layer.ts:106-111](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

### Workspace separation and image reuse

The project workspace is intentionally not baked into the layered image. The layer module documents that agents clone the workspace on demand, so project source changes do not invalidate the image identity and projects can share the platform default image. [packages/shared/src/sandbox/dockerfile-layer.ts:16-23]()

The golden test includes both a shared platform default and a custom template that seeds `/workspace`. This makes the distinction testable: a custom Dockerfile may define image-time seed content, while ordinary project source remains outside the image build. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:54-78](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-11]()

Sources: [packages/shared/src/sandbox/dockerfile-layer.ts:16-23](); [packages/shared/src/sandbox/__tests__/layer-render.test.ts:54-78](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-11]()

## Build context and provider adapters

### Shared staging contract

`build-context.ts` defines shared snapshot build-context staging. Its module documentation states that Daytona and Platinum build the same image from the user Dockerfile plus the Kortix runtime layer, and that staging the context in one place is intended to make the produced image byte-identical across providers. The documented provider submission paths are Daytona’s `Image.fromDockerfile(ctx)` and Platinum’s `POST /v1/templates/from-build`. [apps/api/src/snapshots/build-context.ts:1-13]()

A `StagedContext` identifies the temporary context directory, the composed Dockerfile path, and its Dockerfile basename. The module also defines default CPU, memory, and disk values from positive integer environment settings, with defaults of 2 CPU, 4 GB memory, and 20 GB disk. [apps/api/src/snapshots/build-context.ts:68-88]()

The visible `stageAppBuildContext` function is a separate build-context path for Kortix Apps. It validates the app runtime binaries, copies optional source files, reserves `.kortix-app-runtime`, stages `kortix-appd`, Caddy, and a JSON runtime specification, then composes a Dockerfile that copies those artifacts and sets `KORTIX_APP_SPEC_PATH`. This App-specific path should not be conflated with the sandbox snapshot context described in the module documentation. [apps/api/src/snapshots/build-context.ts:102-157]()

Sources: [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:68-88](); [apps/api/src/snapshots/build-context.ts:102-157]()

### Platinum and Daytona

Platinum implements `SandboxProviderAdapter`. Its template resources are the snapshots, and the adapter submits a tar-gzipped staged build context to `POST /v1/templates/from-build`. The module states that the Platinum host runs `podman build` and bakes its microVM init/agent. [apps/api/src/snapshots/providers/platinum.ts:1-11]()

The visible Platinum size configuration defines a provider build ceiling of 20,480 MB and a minimum configurable ceiling of 1,024 MB. `platinumBuildSizeMb` reads `PLATINUM_BUILD_SIZE_MB` lazily on each call, falls back to the provider maximum for invalid or non-positive values, and clamps valid values to the configured minimum and maximum. [apps/api/src/snapshots/providers/platinum.ts:41-80]()

Platinum size-cap failures are represented by `PlatinumSizeCapBuildError` and the `PLATINUM_SIZE_CAP_EXCEEDED` token. The adapter’s comments classify an oversized registration or a build that exhausts the configured build filesystem as deterministic failures rather than transient errors. [apps/api/src/snapshots/providers/platinum.ts:83-129]()

Daytona’s build submission is identified in the shared staging contract as `Image.fromDockerfile(ctx)`. The provided source excerpt does not expose the Daytona adapter’s implementation details, so this page limits the Daytona description to that documented integration point. [apps/api/src/snapshots/build-context.ts:4-13]()

Sources: [apps/api/src/snapshots/providers/platinum.ts:1-11](); [apps/api/src/snapshots/providers/platinum.ts:41-80](); [apps/api/src/snapshots/providers/platinum.ts:83-129](); [apps/api/src/snapshots/build-context.ts:4-13]()

### Build context to provider image

**Diagram: shared staged inputs and provider submission**

```mermaid
flowchart TD
  UserDockerfile["userDockerfile"] --> Layer["buildLayeredDockerfile"]
  RuntimeArtifacts["kortix-agent / kortix CLI / entrypoint / runtime assets"] --> Layer
  Layer --> Context["stageRuntimeBuildContext"]
  Context --> Staged["StagedContext"]
  Staged --> Daytona["Daytona: Image.fromDockerfile(ctx)"]
  Staged --> Tar["tarBuildContext"]
  Tar --> Platinum["Platinum: POST /v1/templates/from-build"]
  Platinum --> Host["Platinum host: podman build"]
```

Sources: [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

## Runtime artifact production and deployment image

The API Dockerfile contains build stages for runtime artifacts used when building snapshots. Its comments describe an API runtime stage that builds `kortix-appd` and Caddy, a sandbox-agent stage that compiles the in-sandbox daemon, and a CLI stage that compiles the `kortix` binary. [apps/api/Dockerfile:19-35](); [apps/api/Dockerfile:37-66](); [apps/api/Dockerfile:68-107]()

The API image’s sandbox-agent stage mirrors the standalone package layout for `apps/kortix-sandbox-agent-server`, copies the API contract and selected shared modules, then runs the agent build script. The CLI stage assembles a minimal workspace and compiles the CLI with a version and commit stamp. [apps/api/Dockerfile:43-66](); [apps/api/Dockerfile:81-107]()

The standalone `apps/sandbox/Dockerfile` documents a three-stage image build: compile the agent, compile the CLI, then copy the binaries into a runtime image. It also describes the base image’s intended contents, including Git and certificates, Python tooling, Node/pnpm, `kortix-agent`, and `kortix`. [apps/sandbox/Dockerfile:3-28](); [apps/sandbox/Dockerfile:30-93]()

Sources: [apps/api/Dockerfile:19-35](); [apps/api/Dockerfile:37-66](); [apps/api/Dockerfile:68-107](); [apps/sandbox/Dockerfile:3-28](); [apps/sandbox/Dockerfile:30-93]()

## Build and verification boundaries

The rendered Dockerfile is checked with a golden snapshot because the remote provider executes the rendered layer later; the tests describe this as a gap that ordinary unit substring checks do not fully cover. Updating the golden makes emitted Dockerfile changes reviewable and prompts consideration of the runtime-layer version. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:1-18]()

The layer-render suite also checks runtime artifact integrity, managed Python behavior, package pins, import mappings, and architecture-specific checksums. The API’s Dockerfile-layer tests check key rendered invariants such as preservation of the user Dockerfile and presence of the baked binaries and entrypoint. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-170](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

Sources: [packages/shared/src/sandbox/__tests__/layer-render.test.ts:1-18](); [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-170](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

---

# Page: Sandbox Proxy, Previews & Hosted Apps

# Sandbox Proxy, Previews & Hosted Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-27T220004Z-reconcile-a-sandbox-row-against-its-vm-in-both-directions-an.md](.agents/skills/learnings/entries/2026-09-27T220004Z-reconcile-a-sandbox-row-against-its-vm-in-both-directions-an.md)
- [.agents/skills/learnings/entries/2026-10-02T114524Z-make-the-owner-s-delete-release-every-provider-artifact-its.md](.agents/skills/learnings/entries/2026-10-02T114524Z-make-the-owner-s-delete-release-every-provider-artifact-its.md)
- [.agents/skills/learnings/entries/2026-10-06T154400Z-match-a-proxy-gate-against-the-exact-path-the-upstream-route.md](.agents/skills/learnings/entries/2026-10-06T154400Z-match-a-proxy-gate-against-the-exact-path-the-upstream-route.md)
- [.agents/skills/learnings/entries/2026-11-11T231933Z-a-system-rebuild-picks-its-provider-like-a-new-deploy-never.md](.agents/skills/learnings/entries/2026-11-11T231933Z-a-system-rebuild-picks-its-provider-like-a-new-deploy-never.md)
- [apps/api/src/__tests__/e2e-preview-proxy.test.ts](apps/api/src/__tests__/e2e-preview-proxy.test.ts)
- [apps/api/src/__tests__/e2e-project-maintenance.test.ts](apps/api/src/__tests__/e2e-project-maintenance.test.ts)
- [apps/api/src/__tests__/integration-preview-access.test.ts](apps/api/src/__tests__/integration-preview-access.test.ts)
- [apps/api/src/__tests__/integration-sandbox-ownership.test.ts](apps/api/src/__tests__/integration-sandbox-ownership.test.ts)
- [apps/api/src/__tests__/unit-proxy-abort-completion-suppression.test.ts](apps/api/src/__tests__/unit-proxy-abort-completion-suppression.test.ts)
- [apps/api/src/__tests__/unit-quota-gc-select.test.ts](apps/api/src/__tests__/unit-quota-gc-select.test.ts)
- [apps/api/src/__tests__/unit-referrer-policy.test.ts](apps/api/src/__tests__/unit-referrer-policy.test.ts)
- [apps/api/src/__tests__/unit-request-log-suppression-wiring.test.ts](apps/api/src/__tests__/unit-request-log-suppression-wiring.test.ts)
- [apps/api/src/__tests__/unit-slow-request-stage-log.test.ts](apps/api/src/__tests__/unit-slow-request-stage-log.test.ts)
- [apps/api/src/__tests__/unit-teams-jwt.test.ts](apps/api/src/__tests__/unit-teams-jwt.test.ts)
- [apps/api/src/apps/access-grants-memo.test.ts](apps/api/src/apps/access-grants-memo.test.ts)
- [apps/api/src/apps/access.test.ts](apps/api/src/apps/access.test.ts)
- [apps/api/src/apps/access.ts](apps/api/src/apps/access.ts)
- [apps/api/src/apps/deployment-audit.test.ts](apps/api/src/apps/deployment-audit.test.ts)
- [apps/api/src/apps/deployment-audit.ts](apps/api/src/apps/deployment-audit.ts)
- [apps/api/src/apps/deployment-worker.ts](apps/api/src/apps/deployment-worker.ts)
- [apps/api/src/apps/hosting.test.ts](apps/api/src/apps/hosting.test.ts)
- [apps/api/src/apps/hosting.ts](apps/api/src/apps/hosting.ts)
- [apps/api/src/apps/idle-reaper.ts](apps/api/src/apps/idle-reaper.ts)
- [apps/api/src/apps/images.integration.test.ts](apps/api/src/apps/images.integration.test.ts)
- [apps/api/src/apps/images.test.ts](apps/api/src/apps/images.test.ts)
- [apps/api/src/apps/images.ts](apps/api/src/apps/images.ts)
- [apps/api/src/apps/keep-alive.integration.test.ts](apps/api/src/apps/keep-alive.integration.test.ts)
- [apps/api/src/apps/public-proxy-token-scope.test.ts](apps/api/src/apps/public-proxy-token-scope.test.ts)
- [apps/api/src/apps/public-proxy.test.ts](apps/api/src/apps/public-proxy.test.ts)
- [apps/api/src/apps/public-proxy.ts](apps/api/src/apps/public-proxy.ts)
- [apps/api/src/apps/remove-app-runtime-auth-outage.test.ts](apps/api/src/apps/remove-app-runtime-auth-outage.test.ts)
- [apps/api/src/apps/routes.ts](apps/api/src/apps/routes.ts)
- [apps/api/src/apps/viewer-gate.test.ts](apps/api/src/apps/viewer-gate.test.ts)
- [apps/api/src/apps/ws-proxy.ts](apps/api/src/apps/ws-proxy.ts)
- [apps/api/src/connectors/share-subject-memo.test.ts](apps/api/src/connectors/share-subject-memo.test.ts)
- [apps/api/src/http-middleware.ts](apps/api/src/http-middleware.ts)
- [apps/api/src/lib/request-log-level.test.ts](apps/api/src/lib/request-log-level.test.ts)
- [apps/api/src/lib/request-log-level.ts](apps/api/src/lib/request-log-level.ts)
- [apps/api/src/middleware/token-attempt-budget.ts](apps/api/src/middleware/token-attempt-budget.ts)
- [apps/api/src/projects/disk-quota-guard.test.ts](apps/api/src/projects/disk-quota-guard.test.ts)
- [apps/api/src/projects/disk-quota-guard.ts](apps/api/src/projects/disk-quota-guard.ts)
- [apps/api/src/projects/lib/app-health-alerts.ts](apps/api/src/projects/lib/app-health-alerts.ts)
- [apps/api/src/projects/maintenance.test.ts](apps/api/src/projects/maintenance.test.ts)
- [apps/api/src/projects/maintenance.ts](apps/api/src/projects/maintenance.ts)
- [apps/api/src/projects/reaping/orphan-boxes.ts](apps/api/src/projects/reaping/orphan-boxes.ts)
- [apps/api/src/projects/reaping/row-vm-divergence.test.ts](apps/api/src/projects/reaping/row-vm-divergence.test.ts)
- [apps/api/src/projects/reaping/row-vm-divergence.ts](apps/api/src/projects/reaping/row-vm-divergence.ts)
- [apps/api/src/projects/sandbox-reaper.ts](apps/api/src/projects/sandbox-reaper.ts)
- [apps/api/src/sandbox-proxy/forward/dial-dead.test.ts](apps/api/src/sandbox-proxy/forward/dial-dead.test.ts)
- [apps/api/src/sandbox-proxy/forward/dial-dead.ts](apps/api/src/sandbox-proxy/forward/dial-dead.ts)
- [apps/api/src/sandbox-proxy/forward/index.ts](apps/api/src/sandbox-proxy/forward/index.ts)
- [apps/api/src/sandbox-proxy/forward/retry.ts](apps/api/src/sandbox-proxy/forward/retry.ts)
- [apps/api/src/sandbox-proxy/forward/upstream.ts](apps/api/src/sandbox-proxy/forward/upstream.ts)
- [apps/api/src/sandbox-proxy/preview-response.ts](apps/api/src/sandbox-proxy/preview-response.ts)
- [apps/api/src/sandbox-proxy/preview-retry-budget.ts](apps/api/src/sandbox-proxy/preview-retry-budget.ts)
- [apps/api/src/sandbox-proxy/request-log-suppression.test.ts](apps/api/src/sandbox-proxy/request-log-suppression.test.ts)
- [apps/api/src/sandbox-proxy/request-log-suppression.ts](apps/api/src/sandbox-proxy/request-log-suppression.ts)
- [apps/api/src/sandbox-proxy/routes/preview.test.ts](apps/api/src/sandbox-proxy/routes/preview.test.ts)
- [apps/api/src/sandbox-proxy/routes/preview.ts](apps/api/src/sandbox-proxy/routes/preview.ts)
- [apps/api/src/shared/daytona.test.ts](apps/api/src/shared/daytona.test.ts)
- [apps/api/src/shared/daytona.ts](apps/api/src/shared/daytona.ts)
- [apps/api/src/shared/preview-ownership.test.ts](apps/api/src/shared/preview-ownership.test.ts)
- [apps/api/src/shared/preview-ownership.ts](apps/api/src/shared/preview-ownership.ts)
- [apps/api/src/shared/provider-auth.ts](apps/api/src/shared/provider-auth.ts)
- [apps/api/src/snapshots/quota-gc-app-deployment-referenced.integration.test.ts](apps/api/src/snapshots/quota-gc-app-deployment-referenced.integration.test.ts)
- [apps/api/src/snapshots/quota-gc-auth-outage.test.ts](apps/api/src/snapshots/quota-gc-auth-outage.test.ts)
- [apps/api/src/snapshots/quota-gc-io.test.ts](apps/api/src/snapshots/quota-gc-io.test.ts)
- [apps/api/src/snapshots/quota-gc-select.ts](apps/api/src/snapshots/quota-gc-select.ts)
- [apps/api/src/snapshots/quota-gc.ts](apps/api/src/snapshots/quota-gc.ts)
- [apps/llm-gateway/src/security-headers.test.ts](apps/llm-gateway/src/security-headers.test.ts)

</details>



This page covers the technical implementation of the Kortix sandbox preview proxy, upstream routing, retry logic, permission gates, public proxy routing for hosted applications, and the deployment worker lifecycle.

---

## 1. Preview Proxy Routes & Ingress

The preview proxy interceptor exposes a wildcard route at `/:sandboxId/:port/*` which forwards inbound HTTP and WebSocket requests to running sandbox container ports [apps/api/src/sandbox-proxy/routes/preview.ts:44-48]().

### Request Handling & Size Validation

Incoming requests undergo strict port validation (ports must be between `1` and `65535`) [apps/api/src/sandbox-proxy/routes/preview.ts:50-55](). To prevent opaque socket-level drops when dealing with large uploads, the proxy inspects the `Content-Length` header against `MAX_PROXY_BODY_BYTES` (`128 MiB`) before reading the stream [apps/api/src/sandbox-proxy/routes/preview.ts:39-89](). Oversized requests are rejected early with a structured JSON error response carrying proper CORS headers [apps/api/src/sandbox-proxy/routes/preview.ts:60-89]().

```mermaid
graph TD
    Client["Client Request"] --> RouteCheck["preview.all('/:sandboxId/:port/*')"]
    RouteCheck --> PortVal{"Valid Port (1-65535)?"}
    PortVal -- No --> BadPort["HTTP 401/400 Exception"]
    PortVal -- Yes --> SizeVal{"Content-Length > 128MB?"}
    SizeVal -- Yes --> TooLarge["jsonProxyError (413 UPLOAD_TOO_LARGE)"]
    SizeVal -- Yes --> Forward["forwardToSandbox(...)"]
```
Sources: [apps/api/src/sandbox-proxy/routes/preview.ts:48-149]()

---

## 2. Retry Budget & Upstream Forwarding

When forwarding requests to sandbox runtimes, transient failures, cold starts, and container wakes are managed via a dedicated retry loop defined in `forwardWithRetry` [apps/api/src/sandbox-proxy/forward/retry.ts:62]().

### Retry Mechanics

The retry engine coordinates:
- **Per-Attempt Budgets**: Bounded by `PROXY_RETRY_BUDGET_MS` to prevent ALB idle timeouts [apps/api/src/sandbox-proxy/forward/retry.ts:121-123]().
- **Non-Replayable Writes**: Requests containing prompt deliveries, file uploads (`isUploadRequest`), or file imports (`isFileImportRequest`) are flagged as `nonReplayableWrite` to prevent duplicate resource creation on transient socket drops [apps/api/src/sandbox-proxy/forward/retry.ts:114-119]().
- **Auto-Waking Stopped Sandboxes**: Determines whether a stopped sandbox should be automatically resumed based on the incoming request method, target port, and caller authentication context [apps/api/src/sandbox-proxy/forward/retry.ts:62-104]().

```mermaid
graph TD
    Start["forwardWithRetry(...)"] --> CheckBudget{"Budget Remaining?"}
    CheckBudget -- No --> GiveUp["Return Timeout / Reachable Error"]
    CheckBudget -- Yes --> ResolveIngress["resolveSandboxIngress(...)"]
    ResolveIngress --> SendAttempt["sendUpstreamAttempt(...)"]
    SendAttempt --> Success{"HTTP 2xx-5xx OK?"}
    Success -- Yes --> ReturnRes["respondFromUpstream(...)"]
    Success -- No / Timeout --> RetryCheck{"Non-Replayable Write?"}
    RetryCheck -- Yes --> FailFast["Abort & Return Error"]
    RetryCheck -- No --> Sleep["Backoff Delay (PROXY_RETRY_DELAYS_MS)"]
    Sleep --> CheckBudget
```
Sources: [apps/api/src/sandbox-proxy/forward/retry.ts:52-136]()

---

## 3. Share Links & Preview Ownership

Security boundaries on preview proxies and data ports are enforced via ownership checks and session visibility gates [apps/api/src/shared/preview-ownership.ts:1-13]().

### Access Control Rules

- **Account Membership**: Callers must be members of the account that owns the target sandbox (`session_sandboxes.account_id`) and have project read permissions [apps/api/src/shared/preview-ownership.ts:4-9]().
- **Session Visibility Gate**: Daemon-port requests (`8000`) inspect session conversation visibility (`private` | `project` | `restricted`) through `canAccessSandboxSession` [apps/api/src/shared/preview-ownership.ts:39-94](). This prevents users from accessing conversation data or synced secrets after session grants are revoked.

```mermaid
graph TD
    Req["Preview Proxy Request"] --> AuthCheck["combinedAuth / Token Verification"]
    AuthCheck --> OwnCheck{"canAccessPreviewSandbox?"}
    OwnCheck -- No --> Deny["HTTP 403 Forbidden"]
    OwnCheck -- Yes --> PortType{"Is Daemon Port 8000?"}
    PortType -- Yes --> VisCheck{"canAccessSandboxSession?"}
    VisCheck -- No --> Deny
    VisCheck -- Yes --> Allow["Forward to Sandbox Container"]
    PortType -- No --> Allow
```
Sources: [apps/api/src/shared/preview-ownership.ts:1-137]()

---

## 4. Hosted Apps Public Proxy & Runtime Management

Applications hosted on CompanyOS use a public edge proxy layer to route external traffic to internal container ports, handle runtime cold starts, and track deployment statuses [apps/api/src/apps/public-proxy.ts:1-7]().

### Core Components

- **`handleAppPublicRequest`**: Intercepts public app domains, resolves hostnames (`resolveAppHost`), and verifies edge signatures [apps/api/src/apps/public-proxy.ts:3-7]().
- **Runtime Provisioning**: `ensureAppRuntimeRunning` checks if the container runtime is active, triggering wakes or cold-start upstream responses when necessary [apps/api/src/apps/public-proxy.ts:5]() [apps/api/src/apps/public-proxy-status.ts:1]().
- **API Management Routes**: `apps/api/src/apps/routes.ts` provides endpoints for creating deployments, validating machine resource bounds (`CpuSchema`, `MemorySchema`, `DiskSchema`), and configuring app secrets [apps/api/src/apps/routes.ts:37-142]().

```mermaid
graph TD
    Edge["Edge Request"] --> HostRes["resolveAppHost()"]
    HostRes --> LoadApp["loadPublicApp()"]
    LoadApp --> RuntimeCheck{"Runtime Active?"}
    RuntimeCheck -- No --> ColdStart["ensureAppRuntimeRunning() / appColdStartUpstreamResponse"]
    RuntimeCheck -- Yes --> ProxyReq["handleAppPublicRequest()"]
    ProxyReq --> Upstream["Upstream Container / Static Files"]
```
Sources: [apps/api/src/apps/public-proxy.ts:1-7](), [apps/api/src/apps/routes.ts:35-143]()

---

## 5. Deployment Workers

Deployment workers coordinate the build, verification, and transition lifecycle for app releases.

### Lifecycle Pipeline

1. **Triggering**: `triggerAppDeploymentWorker` schedules background deployment execution [apps/api/src/apps/deployment-worker.ts:1]().
2. **State Machine**: Transitions run through states including `queued`, `validating`, `building`, `provisioning`, and `checking` before settling on `ready` or `failed` [apps/api/src/apps/routes.ts:95-96]().
3. **Snapshot & Image Reclaim**: Integrates with snapshot quota reconciliation (`reconcileSnapshotQuota`) and image cleanup routines to prevent storage leaks across app versions [apps/api/src/snapshots/quota-gc.ts:1-11]().

```mermaid
graph TD
    NewDeploy["Deployment Requested"] --> Queue["Status: queued"]
    Queue --> Build["triggerAppDeploymentWorker() -> building"]
    Build --> Prov["provisioning & checking"]
    Prov --> Success{"Health Check Passed?"}
    Success -- Yes --> Ready["Status: ready (Rollback Target)"]
    Success -- No --> Failed["Status: failed"]
    Ready --> GC["reconcileSnapshotQuota() / Image Reclaim"]
```
Sources: [apps/api/src/apps/routes.ts:27](), [apps/api/src/snapshots/quota-gc.ts:1-11]()

---

# Page: Git Backends & Workspace Repos

# Git Backends & Workspace Repos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-21T035037Z-return-a-retryable-mirror-outcome-when-base-moves-exhaust-fr.md](.agents/skills/learnings/entries/2026-10-21T035037Z-return-a-retryable-mirror-outcome-when-base-moves-exhaust-fr.md)
- [.agents/skills/learnings/entries/2026-10-23T172144Z-check-git-object-types-before-treating-bad-file-errors-as-co.md](.agents/skills/learnings/entries/2026-10-23T172144Z-check-git-object-types-before-treating-bad-file-errors-as-co.md)
- [.agents/skills/learnings/entries/2026-10-31T092722Z-batch-carried-head-ancestry-checks-instead-of-spawning-git-p.md](.agents/skills/learnings/entries/2026-10-31T092722Z-batch-carried-head-ancestry-checks-instead-of-spawning-git-p.md)
- [apps/api/src/__tests__/e2e-cr-empty-guard-git.test.ts](apps/api/src/__tests__/e2e-cr-empty-guard-git.test.ts)
- [apps/api/src/__tests__/e2e-github-app-projects.test.ts](apps/api/src/__tests__/e2e-github-app-projects.test.ts)
- [apps/api/src/__tests__/unit-git-mirror-auth.test.ts](apps/api/src/__tests__/unit-git-mirror-auth.test.ts)
- [apps/api/src/__tests__/unit-git-mirror-clone.test.ts](apps/api/src/__tests__/unit-git-mirror-clone.test.ts)
- [apps/api/src/__tests__/unit-git-mirror-transient-onerror.test.ts](apps/api/src/__tests__/unit-git-mirror-transient-onerror.test.ts)
- [apps/api/src/__tests__/unit-github-app-install-state.test.ts](apps/api/src/__tests__/unit-github-app-install-state.test.ts)
- [apps/api/src/__tests__/unit-github-app-installation-health.test.ts](apps/api/src/__tests__/unit-github-app-installation-health.test.ts)
- [apps/api/src/__tests__/unit-github-app-manifest.test.ts](apps/api/src/__tests__/unit-github-app-manifest.test.ts)
- [apps/api/src/__tests__/unit-github-app-pat.test.ts](apps/api/src/__tests__/unit-github-app-pat.test.ts)
- [apps/api/src/__tests__/unit-github-app-slug.test.ts](apps/api/src/__tests__/unit-github-app-slug.test.ts)
- [apps/api/src/__tests__/unit-github-owner-type-routing.test.ts](apps/api/src/__tests__/unit-github-owner-type-routing.test.ts)
- [apps/api/src/__tests__/unit-http-mirror-busy.test.ts](apps/api/src/__tests__/unit-http-mirror-busy.test.ts)
- [apps/api/src/__tests__/unit-project-config-agents.test.ts](apps/api/src/__tests__/unit-project-config-agents.test.ts)
- [apps/api/src/platform/routes/github-app.ts](apps/api/src/platform/routes/github-app.ts)
- [apps/api/src/projects/git-backends/github.ts](apps/api/src/projects/git-backends/github.ts)
- [apps/api/src/projects/git.ts](apps/api/src/projects/git.ts)
- [apps/api/src/projects/git/branches-commit-race.test.ts](apps/api/src/projects/git/branches-commit-race.test.ts)
- [apps/api/src/projects/git/branches.ts](apps/api/src/projects/git/branches.ts)
- [apps/api/src/projects/git/commit-writer.ts](apps/api/src/projects/git/commit-writer.ts)
- [apps/api/src/projects/git/commits.ts](apps/api/src/projects/git/commits.ts)
- [apps/api/src/projects/git/config.test.ts](apps/api/src/projects/git/config.test.ts)
- [apps/api/src/projects/git/config.ts](apps/api/src/projects/git/config.ts)
- [apps/api/src/projects/git/files.test.ts](apps/api/src/projects/git/files.test.ts)
- [apps/api/src/projects/git/files.ts](apps/api/src/projects/git/files.ts)
- [apps/api/src/projects/git/landed-heads.test.ts](apps/api/src/projects/git/landed-heads.test.ts)
- [apps/api/src/projects/git/manifest-refresh.integration.test.ts](apps/api/src/projects/git/manifest-refresh.integration.test.ts)
- [apps/api/src/projects/git/merge-preview-burst.test.ts](apps/api/src/projects/git/merge-preview-burst.test.ts)
- [apps/api/src/projects/git/merge.ts](apps/api/src/projects/git/merge.ts)
- [apps/api/src/projects/git/mirror-invalidated-flight.test.ts](apps/api/src/projects/git/mirror-invalidated-flight.test.ts)
- [apps/api/src/projects/git/mirror-transient.test.ts](apps/api/src/projects/git/mirror-transient.test.ts)
- [apps/api/src/projects/git/mirror.ts](apps/api/src/projects/git/mirror.ts)
- [apps/api/src/projects/git/partial-store-config.test.ts](apps/api/src/projects/git/partial-store-config.test.ts)
- [apps/api/src/projects/git/types.ts](apps/api/src/projects/git/types.ts)
- [apps/api/src/projects/github-app.ts](apps/api/src/projects/github-app.ts)
- [apps/api/src/projects/github-http.ts](apps/api/src/projects/github-http.ts)
- [apps/api/src/projects/github-installation-types.ts](apps/api/src/projects/github-installation-types.ts)
- [apps/api/src/projects/github-installations.ts](apps/api/src/projects/github-installations.ts)
- [apps/api/src/projects/github-repositories.ts](apps/api/src/projects/github-repositories.ts)
- [apps/api/src/projects/github-repository-types.ts](apps/api/src/projects/github-repository-types.ts)
- [apps/api/src/projects/github.test.ts](apps/api/src/projects/github.test.ts)
- [apps/api/src/projects/github.ts](apps/api/src/projects/github.ts)
- [apps/api/src/projects/lib/account-github-installations-sql.test.ts](apps/api/src/projects/lib/account-github-installations-sql.test.ts)
- [apps/api/src/projects/routes/agent-capabilities.ts](apps/api/src/projects/routes/agent-capabilities.ts)
- [apps/api/src/projects/routes/github-repositories.ts](apps/api/src/projects/routes/github-repositories.ts)
- [apps/api/src/projects/routes/project-files.ts](apps/api/src/projects/routes/project-files.ts)
- [apps/web/src/components/iam/github-app-setup-card.tsx](apps/web/src/components/iam/github-app-setup-card.tsx)
- [packages/sdk/src/core/rest/platform-client/github-app.ts](packages/sdk/src/core/rest/platform-client/github-app.ts)
- [packages/sdk/src/core/rest/platform-client/index.ts](packages/sdk/src/core/rest/platform-client/index.ts)
- [packages/sdk/src/core/rest/projects-client/files.test.ts](packages/sdk/src/core/rest/projects-client/files.test.ts)
- [packages/sdk/src/core/rest/projects-client/files.ts](packages/sdk/src/core/rest/projects-client/files.ts)
- [packages/sdk/src/core/rest/projects-client/github.test.ts](packages/sdk/src/core/rest/projects-client/github.test.ts)
- [packages/sdk/src/core/rest/projects-client/github.ts](packages/sdk/src/core/rest/projects-client/github.ts)
- [packages/starter/templates/general-knowledge-worker/skills/webapp/SKILL.md](packages/starter/templates/general-knowledge-worker/skills/webapp/SKILL.md)
- [packages/starter/templates/general-knowledge-worker/skills/website-building/SKILL.md](packages/starter/templates/general-knowledge-worker/skills/website-building/SKILL.md)
- [tests/spec/coverage-baseline.json](tests/spec/coverage-baseline.json)
- [tests/src/flows/files.flow.ts](tests/src/flows/files.flow.ts)
- [tests/src/flows/github-app.flow.ts](tests/src/flows/github-app.flow.ts)

</details>



## Purpose and scope

This page describes how the API represents Git-backed projects, reads repository content through local mirrors, supports branches and merges, and connects a self-hosted instance to GitHub. It also explains how repository manifests are read and summarized. The available source excerpts establish these behaviors, but do not include the Git-backend implementation or the full route definitions. [apps/api/src/projects/git/types.ts:9-17]() [apps/api/src/projects/git/mirror.ts:1-6]() [apps/api/src/projects/git/config.ts:1-5]() [apps/api/src/platform/routes/github-app.ts:1-27]()

Sources: [apps/api/src/projects/git/types.ts:9-17]() [apps/api/src/projects/git/mirror.ts:1-6]() [apps/api/src/projects/git/config.ts:1-5]() [apps/api/src/platform/routes/github-app.ts:1-27]()

## Architecture: projects, Git operations, and code entities

A `GitBackedProject` is the Git-operation input: it carries the project ID, repository URL, default branch, manifest path, and optional Git credentials or provider-formatted HTTP headers. The Git module is split into focused operations and re-exported through `projects/git.ts`, preserving a single import surface for callers. [apps/api/src/projects/git/types.ts:9-17]() [apps/api/src/projects/git.ts:1-17]()

The `mirror` module owns shared mirror state and clone/mirror/exec internals. Its documented design keeps shared mutable state in that module so the feature has one mirror cache per API process. File, commit, branch, merge, and config modules build on that core. [apps/api/src/projects/git/mirror.ts:1-6]() [apps/api/src/projects/git.ts:7-17]()

**Diagram: Project Git operations mapped to code entities**

Sources: [apps/api/src/projects/git/types.ts:9-17]() [apps/api/src/projects/git.ts:7-17]() [apps/api/src/projects/git.ts:38-92]()

```mermaid
flowchart LR
  project["Workspace repository"] --> input["GitBackedProject"]
  input --> router["projects/git.ts"]
  router --> mirror["git/mirror.ts"]
  router --> files["git/files.ts"]
  router --> commits["git/commits.ts"]
  router --> branches["git/branches.ts"]
  router --> merge["git/merge.ts"]
  router --> config["git/config.ts"]
  mirror --> cache["Mirror cache and Git execution"]
  files --> content["Repository file and manifest reads"]
  branches --> refs["Branch listing and writes"]
  merge --> cr["Diff and merge operations"]
  config --> summary["ProjectConfigSummary"]
```

Sources: [apps/api/src/projects/types.ts:9-17]() [apps/api/src/projects/git.ts:7-17]() [apps/api/src/projects/git.ts:38-92]()

> `apps/api/src/projects/types.ts` is not part of the supplied source excerpts; the project input type shown here is `GitBackedProject` in `apps/api/src/projects/git/types.ts`. [apps/api/src/projects/git/types.ts:9-17]()

Sources: [apps/api/src/projects/git/types.ts:9-17]()

### Git module responsibilities

| Module | Responsibility and exported operations |
|---|---|
| `git/mirror.ts` | Shared mirror cache, clone/mirror/exec internals, `invalidateProjectMirror`, and `materializeRepoContext`. [apps/api/src/projects/git.ts:38-42]() |
| `git/files.ts` | Repository directory and file listing, search, reads, manifest reads, archives, and file history. [apps/api/src/projects/git.ts:44-57]() |
| `git/commits.ts` | Commit resolution, listing, detail and diff, plus branch-tip resolution. [apps/api/src/projects/git.ts:59-65]() |
| `git/branches.ts` | Branch listing, remote session-branch deletion, and file commits to branches. [apps/api/src/projects/git.ts:68-79]() |
| `git/merge.ts` | Merge-base and branch-diff operations, merge preview and execution, and landed-head classification. [apps/api/src/projects/git.ts:81-90]() |
| `git/config.ts` | `loadProjectConfig` and `readProjectSkillDescriptions`. [apps/api/src/projects/git.ts:92-92]() |

Sources: [apps/api/src/projects/git.ts:38-92]()

## Mirror cache, refresh, and repository reads

### Mirror state and freshness proofs

The mirror cache is replica-local: the stores live on each API replica’s disk, and the comments identify `KORTIX_GIT_CACHE_DIR` as the local mirror location. The mirror module tracks refresh locks, the time of the last whole-mirror fetch, base-branch freshness proofs, per-branch tip proofs, invalidation counters, session-branch pushes, and memoized missing branches. [apps/api/src/projects/git/mirror.ts:34-47]() [apps/api/src/projects/git/mirror.ts:54-87]()

The module supports shared tip proofs through `useSharedTipProof` and `publishTipProofsTo`. Boot wires the shared check and publisher; if they are not wired, a process proves tips itself or keeps the proof local. Publishing a proof is best-effort: the read does not wait for publication and does not fail because of it. [apps/api/src/projects/git/mirror.ts:89-110]() [apps/api/src/projects/git/mirror.ts:112-123]()

`refreshMirror` freshness modes are documented in the mirror source: `false` serves the mirror and fetches when the refresh interval has passed; `true` asks the remote immediately; and `'tip-proof'` requires a sufficiently recent proof that the requested base branch was at the remote tip. The latter is intended for reads that need stronger base-branch freshness without asking the upstream on every prompt or connector call. [apps/api/src/projects/git/mirror.ts:126-139]()

**Diagram: Natural-language freshness policy mapped to mirror state**

Sources: [apps/api/src/projects/git/mirror.ts:54-87]() [apps/api/src/projects/git/mirror.ts:89-123]() [apps/api/src/projects/git/mirror.ts:126-139]()

```mermaid
flowchart TD
  request["Repository read"] --> mode{"Freshness mode"}
  mode -->|"false"| cached["refreshMirror: use local mirror"]
  cached --> interval{"Refresh interval elapsed"}
  interval -->|"No"| response["Serve mirror-backed result"]
  interval -->|"Yes"| fetch["Fetch whole mirror"]
  mode -->|"true"| fetchNow["refreshMirror: fetch now"]
  mode -->|"tip-proof"| proof["Require recent base-branch tip proof"]
  proof --> valid{"Proof valid"}
  valid -->|"Yes"| response
  valid -->|"No"| fetchBranch["Ask upstream for branch tip"]
  fetch --> record["Update refresh state"]
  fetchNow --> record
  fetchBranch --> record
  record --> response
  invalidation["invalidateProjectMirror"] --> epoch["Advance invalidation state"]
  epoch --> proof
  push["Session-branch push"] --> pushState["Record push; force later refresh"]
  pushState --> fetch
```

Sources: [apps/api/src/projects/git/mirror.ts:54-87]() [apps/api/src/projects/git/mirror.ts:126-139]()

### Object fetching and bounded reads

The mirror module defines a default object-fetch ceiling of 64 MiB and a maximum of 32 missing-object faults for one Git command. It imports the object-store helpers that implement partial stores and object fetching. [apps/api/src/projects/git/mirror.ts:18-27]() [apps/api/src/projects/git/mirror.ts:49-52]()

Repository file operations also set operation-specific bounds. The shown limits include 64 MiB for a single file opened in the file browser or read by a config loader, 10 MiB for text reads, 64 MiB for content search, and 512 MiB for an archive. `RepoContentTooLargeError` represents a repository operation exceeding its byte limit; the source notes that a narrower request, such as a folder or single file, may still succeed. [apps/api/src/projects/git/files.ts:47-67]()

`listRepoFiles` validates the selected ref, normalizes the requested path, resolves the ref to a commit when possible, and runs `git ls-tree -r -z` to enumerate files. It first uses a non-forced mirror refresh and, for an explicit branch that returns no results or cannot be resolved, retries with a forced refresh. [apps/api/src/projects/git/files.ts:73-110]()

Sources: [apps/api/src/projects/git/mirror.ts:18-27]() [apps/api/src/projects/git/mirror.ts:49-52]() [apps/api/src/projects/git/files.ts:47-67]() [apps/api/src/projects/git/files.ts:73-110]()

## Branches, session branches, and writes

### Branch listing and response shaping

A session branch is identified by a branch name that is a UUID: `isSessionBranchName` delegates to `isUuid`. The branch-list filter can match a case-insensitive substring, limit the results, and optionally exclude session branches. The limit is clamped between 1 and `BRANCH_LIST_MAX_LIMIT` (2,000); the default is 500. If a default branch exists in the filtered set, the response includes it even when it falls outside the requested page. [apps/api/src/projects/git/branches.ts:36-60]() [apps/api/src/projects/git/branches.ts:63-89]()

The source distinguishes picker use cases: a default-branch picker excludes auto-created session branches, while the files version selector and change-request head picker intentionally include them by default. [apps/api/src/projects/git/branches.ts:51-60]()

Remote branch output is parsed from `refs/heads/*`, sorted with the default branch first and then by branch name. For cached branch metadata, the implementation reads refs with `for-each-ref` and computes ahead/behind counts with bounded concurrency; if the repository has more than 100 branches, only the default branch is compared. [apps/api/src/projects/git/branches.ts:91-119]() [apps/api/src/projects/git/branches.ts:121-189]()

### Session-branch writes and remote mutations

The branch module documents that branch-mutating operations write to the remote and own the authentication-host and fresh-fetch steps. It imports `authGitPush` from `commit-writer.ts`; the barrel re-exports `commitFileToBranch` and `commitMultipleFilesToBranch` from that writer. [apps/api/src/projects/git/branches.ts:1-4]() [apps/api/src/projects/git/branches.ts:11-20]() [apps/api/src/projects/git/branches.ts:24-30]()

The session branch name is the session ID: the source says the sandbox pushes to `refs/heads/<session id>` without a prefix. After a session-branch push, the mirror module records the push locally; its comments explain that the next unforced read should fetch, since a session-branch push is not broadcast like a base-branch move. [apps/api/src/projects/git/branches.ts:36-46]() [apps/api/src/projects/git/mirror.ts:58-63]() [apps/api/src/projects/git/mirror.ts:80-86]()

Sources: [apps/api/src/projects/git/branches.ts:1-4]() [apps/api/src/projects/git/branches.ts:11-30]() [apps/api/src/projects/git/branches.ts:36-60]() [apps/api/src/projects/git/branches.ts:91-119]() [apps/api/src/projects/git/branches.ts:121-189]() [apps/api/src/projects/git/mirror.ts:58-86]()

## Diff, change-request, and merge operations

`getMergeBase` validates both refs, refreshes the mirror, and calculates the merge base. The underlying Git command uses `refs/heads/<base>` and `refs/heads/<head>`; failures are treated as no merge base. [apps/api/src/projects/git/merge.ts:40-61]()

`resolveBranchAheadState` resolves both tips and uses the merge base to decide whether the head has commits not present in the base. If the cached result is not ahead, it forces a refresh and checks again, so a recently pushed branch is not incorrectly treated as empty. If the initial lookup fails, it also forces a refresh before retrying the lookup. [apps/api/src/projects/git/merge.ts:112-150]()

`headRefsLandedIn` uses `git for-each-ref --merged=<tipSha>` to classify whether candidate head refs are already ancestors of a supplied tip. The source notes that it reads the mirror’s refs as they stand; a head pushed after the last fetch can therefore remain classified as not landed until the mirror sees it. [apps/api/src/projects/git/merge.ts:64-100]()

Diff computation refreshes the mirror, resolves the input revisions and merge base, ensures required commit trees are available, and fetches diff blobs within a configured bound. If diff content is unavailable, rename detection is disabled; the `BranchDiffSummary` type exposes file changes, patch text, and `patch_truncated` so callers can distinguish an unavailable patch from an empty change. [apps/api/src/projects/git/merge.ts:152-180]() [apps/api/src/projects/git/types.ts:165-178]()

The module exports `previewMerge` and `mergeBranches`; the corresponding types describe preview results (including fast-forward eligibility and conflicts) and merge results (including the merge commit SHA and base SHAs before and after). The supplied excerpt does not show the implementation of those functions, so their detailed execution mechanics are not specified here. [apps/api/src/projects/git.ts:81-90]() [apps/api/src/projects/git/types.ts:180-201]()

**Diagram: Change-request branch checks mapped to merge functions**

Sources: [apps/api/src/projects/git/merge.ts:40-61]() [apps/api/src/projects/git/merge.ts:64-100]() [apps/api/src/projects/git/merge.ts:112-150]() [apps/api/src/projects/git.ts:81-90]()

```mermaid
flowchart TD
  pushed["Session or human branch pushed"] --> ahead["resolveBranchAheadState"]
  ahead --> tips["resolveBranchTip: resolve base and head"]
  tips --> same{"Base tip equals head tip"}
  same -->|"Yes"| empty["Return ahead false"]
  same -->|"No"| base["getMergeBase"]
  base --> decision["Compare merge-base with head tip"]
  decision -->|"Head has new commits"| diff["getBranchDiff or previewMerge"]
  decision -->|"Not ahead"| refresh["refreshMirror with force"]
  refresh --> ahead
  merged["Merge pushed to base"] --> landed["headRefsLandedIn"]
  landed --> ancestor["for-each-ref --merged tip"]
  ancestor --> status["Classify carried head refs"]
  preview["previewMerge"] --> merge["mergeBranches"]
```

Sources: [apps/api/src/projects/git/merge.ts:40-61]() [apps/api/src/projects/git/merge.ts:64-100]() [apps/api/src/projects/git/merge.ts:112-150]() [apps/api/src/projects/git.ts:81-90]()

## GitHub App integration and managed Git setup

### In-app GitHub App setup

The platform GitHub App router supports a self-hosted setup flow backed by `kortix.platform_settings`, replacing an environment-only managed Git App configuration. The module documents three routes in the flow: an admin-authenticated manifest-start request; a public manifest callback from GitHub that exchanges the manifest code for App credentials; and a public install callback that resolves and stores the installation owner and ID. An admin-authenticated status route supports setup-UI polling. [apps/api/src/platform/routes/github-app.ts:1-27]()

`buildGithubAppManifest` constructs the GitHub App manifest, including the creation redirect, setup URL, OAuth callback URL, permissions, and an inactive webhook configuration. `buildManifestCreateUrl` selects the organization-scoped or personal-account GitHub settings URL. [apps/api/src/platform/routes/github-app.ts:75-99]() [apps/api/src/platform/routes/github-app.ts:101-138]()

The manifest-start flow uses a signed state payload with an account ID, optional organization, nonce, and expiry. The state-secret resolver prefers `KORTIX_GITHUB_APP_STATE_SECRET`, falling back to `SUPABASE_JWT_SECRET`. [apps/api/src/platform/routes/github-app.ts:140-158]()

### Setup methods and platform scope

The admin UI offers three managed-Git setup methods: create a GitHub App using the manifest flow, provide credentials for an existing App, or use a personal/fine-grained access token. The card’s source identifies it as a platform-admin surface at `/admin/git`; it writes an instance-global `managed_github_app` setting and should not be mounted in an account-scoped Git settings surface. [apps/web/src/components/iam/github-app-setup-card.tsx:5-16]() [apps/web/src/components/iam/github-app-setup-card.tsx:30-40]() [apps/web/src/components/iam/github-app-setup-card.tsx:141-157]()

The card reads status through `getGitHubAppStatus` and calls SDK methods for disconnecting, setting an existing App, setting a PAT, and starting the manifest flow. When the server identity is environment-managed, the API rejects mutations with a 409 `instance_identity_is_env_managed` response; the UI hides mutation controls when status reports `mutable: false` and also handles that conflict defensively. [apps/web/src/components/iam/github-app-setup-card.tsx:72-79]() [apps/web/src/components/iam/github-app-setup-card.tsx:83-95]() [apps/web/src/components/iam/github-app-setup-card.tsx:98-113]()

The manifest setup UI submits a real browser POST form to GitHub, with the JSON manifest in a hidden `manifest` field and signed `state` appended to the action URL. [apps/web/src/components/iam/github-app-setup-card.tsx:115-139]()

**Diagram: GitHub App setup flow mapped to routes and functions**

Sources: [apps/api/src/platform/routes/github-app.ts:10-27]() [apps/api/src/platform/routes/github-app.ts:101-138]() [apps/web/src/components/iam/github-app-setup-card.tsx:72-79]() [apps/web/src/components/iam/github-app-setup-card.tsx:115-139]()

```mermaid
sequenceDiagram
  participant Admin as "Platform admin"
  participant Card as "github-app-setup-card.tsx"
  participant API as "githubAppSetupRouter"
  participant GH as "GitHub"
  participant Store as "kortix.platform_settings"

  Admin->>Card: "Start manifest setup"
  Card->>API: "startGitHubAppManifest"
  API->>API: "buildGithubAppManifest"
  API-->>Card: "manifest, create URL, signed state"
  Card->>GH: "POST manifest to apps/new"
  GH->>API: "GET /manifest-callback"
  API->>GH: "Exchange manifest code for App credentials"
  API->>Store: "Persist managed Git App configuration"
  API-->>GH: "Redirect to App installation"
  GH->>API: "GET /install-callback"
  API->>Store: "Persist installation owner and ID"
  API-->>Card: "Redirect to frontend"
  Card->>API: "GET /status"
```

Sources: [apps/api/src/platform/routes/github-app.ts:10-27]() [apps/api/src/platform/routes/github-app.ts:101-138]() [apps/web/src/components/iam/github-app-setup-card.tsx:72-79]() [apps/web/src/components/iam/github-app-setup-card.tsx:115-139]()

### Credential verification evidence

The supplied test excerpt documents write-time verification for pasted GitHub App credentials: `verifyPastedGithubAppInstallation` proves that the App credentials own the given installation and resolves the installation owner before anything is written. The test verifies a request to `/app/installations/<id>` using a bearer authorization header and covers user and organization owner types. [apps/api/src/__tests__/unit-github-app-pat.test.ts:1-10]() [apps/api/src/__tests__/unit-github-app-pat.test.ts:38-72]()

The same test describes `verifyRepoAdminToken` as checking the repository-creation write that managed Git needs: the probe creates a private repository under the owner and then deletes it. This is stronger than accepting a token based only on a user lookup. [apps/api/src/__tests__/unit-github-app-pat.test.ts:122-130]()

Sources: [apps/api/src/__tests__/unit-github-app-pat.test.ts:1-10]() [apps/api/src/__tests__/unit-github-app-pat.test.ts:38-72]() [apps/api/src/__tests__/unit-github-app-pat.test.ts:122-130]()

## Manifest reads and refresh

`git/config.ts` treats `kortix.yaml` as the source of project configuration: agents come from its blocks, while skills and commands come from their manifest registries. Files or folders not registered by the manifest are not listed as project configuration entries. [apps/api/src/projects/git/config.ts:1-5]()

The module imports manifest parsing, validation, issue-location, and deprecation helpers from `@kortix/manifest-schema`; it also uses repository file functions such as `readManifestFromRepo` and `readRepoFile`. The visible `optionalFile` helper reads from the default branch by default and returns `null` for missing files; in strict mode it rethrows errors other than “not in this commit.” [apps/api/src/projects/git/config.ts:7-31]() [apps/api/src/projects/git/config.ts:33-41]()

`ProjectConfigSummary` includes the raw and parsed manifest, server-decided manifest health, environment requirements, default agent, declarative agent entries, skills, commands, and optional spaces. The type also notes that `kortix.yaml` is the sole discovery format for agents since version 3. [apps/api/src/projects/git/types.ts:25-42]() [apps/api/src/projects/git/types.ts:63-88]()

At the repository-read layer, `readManifestFromRepo` is exported alongside `findLastGoodManifestCommit`; `loadProjectConfig` is exported from `git/config.ts`. The supplied excerpts do not show the implementation of `findLastGoodManifestCommit` or the full refresh path for saved summaries, so they do not establish when or how a manifest summary is persisted or refreshed after a repository change. [apps/api/src/projects/git.ts:44-57]() [apps/api/src/projects/git.ts:92-92]()

Sources: [apps/api/src/projects/git/config.ts:1-5]() [apps/api/src/projects/git/config.ts:7-41]() [apps/api/src/projects/git/types.ts:25-42]() [apps/api/src/projects/git/types.ts:63-88]() [apps/api/src/projects/git.ts:44-57]() [apps/api/src/projects/git.ts:92-92]()

## Operational notes and failure handling

Mirror error tests distinguish transient failures from permanent failures. The test cases classify network/upstream failures—including DNS failures, connection resets, GitHub 5xx responses, and process resource pressure—as transient, while examples such as authentication denial, bad refs, and corrupt local repositories are not classified as transient. [apps/api/src/projects/git/mirror-transient.test.ts:75-97]() [apps/api/src/projects/git/mirror-transient.test.ts:99-133]()

The tests also exercise transient Git errors wrapped by secret-grant and session-token-grant errors, checking that the underlying transient cause can still be identified. [apps/api/src/projects/git/mirror-transient.test.ts:43-63]()

Sources: [apps/api/src/projects/git/mirror-transient.test.ts:43-63]() [apps/api/src/projects/git/mirror-transient.test.ts:75-97]() [apps/api/src/projects/git/mirror-transient.test.ts:99-133]()

---

# Page: Secrets, Connectors & Triggers

# Secrets, Connectors & Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-25T223918Z-a-daemon-test-file-that-writes-a-module-level-singleton-clea.md](.agents/skills/learnings/entries/2026-09-25T223918Z-a-daemon-test-file-that-writes-a-module-level-singleton-clea.md)
- [.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md](.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md)
- [.agents/skills/learnings/entries/2026-11-08T034130Z-classify-a-provider-rejected-caller-input-by-its-mechanism-n.md](.agents/skills/learnings/entries/2026-11-08T034130Z-classify-a-provider-rejected-caller-input-by-its-mechanism-n.md)
- [.agents/skills/learnings/entries/2026-11-11T224009Z-give-every-environment-its-own-composio-project-and-webhook.md](.agents/skills/learnings/entries/2026-11-11T224009Z-give-every-environment-its-own-composio-project-and-webhook.md)
- [apps/api/scripts/legacy-credential-backfill.ts](apps/api/scripts/legacy-credential-backfill.ts)
- [apps/api/src/__tests__/integration-connection-authorization-http.test.ts](apps/api/src/__tests__/integration-connection-authorization-http.test.ts)
- [apps/api/src/__tests__/integration-connection-credential-upsert-race.test.ts](apps/api/src/__tests__/integration-connection-credential-upsert-race.test.ts)
- [apps/api/src/__tests__/integration-connection-revoke-sticky.test.ts](apps/api/src/__tests__/integration-connection-revoke-sticky.test.ts)
- [apps/api/src/__tests__/integration-connector-computer-listed-when-paired.test.ts](apps/api/src/__tests__/integration-connector-computer-listed-when-paired.test.ts)
- [apps/api/src/__tests__/integration-connector-list-query-count.test.ts](apps/api/src/__tests__/integration-connector-list-query-count.test.ts)
- [apps/api/src/__tests__/integration-connector-policy-sets.test.ts](apps/api/src/__tests__/integration-connector-policy-sets.test.ts)
- [apps/api/src/__tests__/integration-connector-schema-omission.test.ts](apps/api/src/__tests__/integration-connector-schema-omission.test.ts)
- [apps/api/src/__tests__/integration-legacy-credential-paths.test.ts](apps/api/src/__tests__/integration-legacy-credential-paths.test.ts)
- [apps/api/src/__tests__/integration-llm-credential-move.test.ts](apps/api/src/__tests__/integration-llm-credential-move.test.ts)
- [apps/api/src/__tests__/integration-preview-agent-authz.test.ts](apps/api/src/__tests__/integration-preview-agent-authz.test.ts)
- [apps/api/src/__tests__/unit-connector-call-contract.test.ts](apps/api/src/__tests__/unit-connector-call-contract.test.ts)
- [apps/api/src/__tests__/unit-connector-call.test.ts](apps/api/src/__tests__/unit-connector-call.test.ts)
- [apps/api/src/__tests__/unit-connector-composio-metadata.test.ts](apps/api/src/__tests__/unit-connector-composio-metadata.test.ts)
- [apps/api/src/__tests__/unit-connector-composio-router.test.ts](apps/api/src/__tests__/unit-connector-composio-router.test.ts)
- [apps/api/src/__tests__/unit-connector-computers.test.ts](apps/api/src/__tests__/unit-connector-computers.test.ts)
- [apps/api/src/__tests__/unit-connector-finalize-connections-manage.test.ts](apps/api/src/__tests__/unit-connector-finalize-connections-manage.test.ts)
- [apps/api/src/__tests__/unit-connectors-parse.test.ts](apps/api/src/__tests__/unit-connectors-parse.test.ts)
- [apps/api/src/__tests__/unit-iam-object-grants-memo.test.ts](apps/api/src/__tests__/unit-iam-object-grants-memo.test.ts)
- [apps/api/src/__tests__/unit-project-oauth-delete.test.ts](apps/api/src/__tests__/unit-project-oauth-delete.test.ts)
- [apps/api/src/__tests__/unit-project-secret-broker-route.test.ts](apps/api/src/__tests__/unit-project-secret-broker-route.test.ts)
- [apps/api/src/__tests__/unit-project-secret-relay-route.test.ts](apps/api/src/__tests__/unit-project-secret-relay-route.test.ts)
- [apps/api/src/__tests__/unit-project-secret-strategy-route.test.ts](apps/api/src/__tests__/unit-project-secret-strategy-route.test.ts)
- [apps/api/src/__tests__/unit-request-primitives-tripwire.test.ts](apps/api/src/__tests__/unit-request-primitives-tripwire.test.ts)
- [apps/api/src/__tests__/unit-secret-request-withheld-route.test.ts](apps/api/src/__tests__/unit-secret-request-withheld-route.test.ts)
- [apps/api/src/__tests__/unit-trigger-dsl.test.ts](apps/api/src/__tests__/unit-trigger-dsl.test.ts)
- [apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts](apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts)
- [apps/api/src/channels/slack/sandbox-supervisor-oom.test.ts](apps/api/src/channels/slack/sandbox-supervisor-oom.test.ts)
- [apps/api/src/connectors/call.ts](apps/api/src/connectors/call.ts)
- [apps/api/src/connectors/composio-catalog-search.test.ts](apps/api/src/connectors/composio-catalog-search.test.ts)
- [apps/api/src/connectors/composio-catalog-search.ts](apps/api/src/connectors/composio-catalog-search.ts)
- [apps/api/src/connectors/composio-files.ts](apps/api/src/connectors/composio-files.ts)
- [apps/api/src/connectors/composio-unrecorded-sign-in.integration.test.ts](apps/api/src/connectors/composio-unrecorded-sign-in.integration.test.ts)
- [apps/api/src/connectors/composio-youtube-upload.test.ts](apps/api/src/connectors/composio-youtube-upload.test.ts)
- [apps/api/src/connectors/composio-youtube-upload.ts](apps/api/src/connectors/composio-youtube-upload.ts)
- [apps/api/src/connectors/composio.test.ts](apps/api/src/connectors/composio.test.ts)
- [apps/api/src/connectors/composio.ts](apps/api/src/connectors/composio.ts)
- [apps/api/src/connectors/computers.ts](apps/api/src/connectors/computers.ts)
- [apps/api/src/connectors/connection-status.ts](apps/api/src/connectors/connection-status.ts)
- [apps/api/src/connectors/credentials.ts](apps/api/src/connectors/credentials.ts)
- [apps/api/src/connectors/db-deps-admin.ts](apps/api/src/connectors/db-deps-admin.ts)
- [apps/api/src/connectors/db-deps-connect.ts](apps/api/src/connectors/db-deps-connect.ts)
- [apps/api/src/connectors/db-deps-gateway.ts](apps/api/src/connectors/db-deps-gateway.ts)
- [apps/api/src/connectors/db-deps-principal.ts](apps/api/src/connectors/db-deps-principal.ts)
- [apps/api/src/connectors/db-deps-rows.ts](apps/api/src/connectors/db-deps-rows.ts)
- [apps/api/src/connectors/db-deps.ts](apps/api/src/connectors/db-deps.ts)
- [apps/api/src/connectors/gateway-warn.test.ts](apps/api/src/connectors/gateway-warn.test.ts)
- [apps/api/src/connectors/gateway.ts](apps/api/src/connectors/gateway.ts)
- [apps/api/src/connectors/http-principal.ts](apps/api/src/connectors/http-principal.ts)
- [apps/api/src/connectors/manifest-crud-create-only.test.ts](apps/api/src/connectors/manifest-crud-create-only.test.ts)
- [apps/api/src/connectors/manifest-crud.ts](apps/api/src/connectors/manifest-crud.ts)
- [apps/api/src/connectors/oauth2-store.ts](apps/api/src/connectors/oauth2-store.ts)
- [apps/api/src/connectors/oauth2.test.ts](apps/api/src/connectors/oauth2.test.ts)
- [apps/api/src/connectors/oauth2.ts](apps/api/src/connectors/oauth2.ts)
- [apps/api/src/connectors/principal-access.test.ts](apps/api/src/connectors/principal-access.test.ts)
- [apps/api/src/connectors/principal-access.ts](apps/api/src/connectors/principal-access.ts)
- [apps/api/src/connectors/router-contract.ts](apps/api/src/connectors/router-contract.ts)
- [apps/api/src/connectors/router.ts](apps/api/src/connectors/router.ts)
- [apps/api/src/connectors/routes/admin.ts](apps/api/src/connectors/routes/admin.ts)
- [apps/api/src/connectors/routes/catalogues.ts](apps/api/src/connectors/routes/catalogues.ts)
- [apps/api/src/connectors/routes/gateway.ts](apps/api/src/connectors/routes/gateway.ts)
- [apps/api/src/connectors/server-call.integration.test.ts](apps/api/src/connectors/server-call.integration.test.ts)
- [apps/api/src/connectors/session-channel-inherit.integration.test.ts](apps/api/src/connectors/session-channel-inherit.integration.test.ts)
- [apps/api/src/connectors/sync-built-catalog.integration.test.ts](apps/api/src/connectors/sync-built-catalog.integration.test.ts)
- [apps/api/src/connectors/sync-mcp.test.ts](apps/api/src/connectors/sync-mcp.test.ts)
- [apps/api/src/connectors/sync.ts](apps/api/src/connectors/sync.ts)
- [apps/api/src/drives/queries.ts](apps/api/src/drives/queries.ts)
- [apps/api/src/drives/service.ts](apps/api/src/drives/service.ts)
- [apps/api/src/iam/account-identity.ts](apps/api/src/iam/account-identity.ts)
- [apps/api/src/iam/assignments.ts](apps/api/src/iam/assignments.ts)
- [apps/api/src/iam/authorize.ts](apps/api/src/iam/authorize.ts)
- [apps/api/src/iam/catalog.ts](apps/api/src/iam/catalog.ts)
- [apps/api/src/iam/list-denial-parity.test.ts](apps/api/src/iam/list-denial-parity.test.ts)
- [apps/api/src/iam/membership-read.ts](apps/api/src/iam/membership-read.ts)
- [apps/api/src/iam/read-models.ts](apps/api/src/iam/read-models.ts)
- [apps/api/src/iam/role-read.ts](apps/api/src/iam/role-read.ts)
- [apps/api/src/iam/session-oversight.ts](apps/api/src/iam/session-oversight.ts)
- [apps/api/src/llm-gateway/credentials/opencode-console.ts](apps/api/src/llm-gateway/credentials/opencode-console.ts)
- [apps/api/src/mcp/connectors.test.ts](apps/api/src/mcp/connectors.test.ts)
- [apps/api/src/mcp/connectors.ts](apps/api/src/mcp/connectors.ts)
- [apps/api/src/platform/routes/boot-timeline.ts](apps/api/src/platform/routes/boot-timeline.ts)
- [apps/api/src/projects/connectors.ts](apps/api/src/projects/connectors.ts)
- [apps/api/src/projects/git/branches-push-transient.test.ts](apps/api/src/projects/git/branches-push-transient.test.ts)
- [apps/api/src/projects/lib/commit-manifest-cas.test.ts](apps/api/src/projects/lib/commit-manifest-cas.test.ts)
- [apps/api/src/projects/lib/connection-access.ts](apps/api/src/projects/lib/connection-access.ts)
- [apps/api/src/projects/lib/connection-hosted-connect.ts](apps/api/src/projects/lib/connection-hosted-connect.ts)
- [apps/api/src/projects/lib/scope-push.test.ts](apps/api/src/projects/lib/scope-push.test.ts)
- [apps/api/src/projects/lib/session-connector-bindings.ts](apps/api/src/projects/lib/session-connector-bindings.ts)
- [apps/api/src/projects/lib/trigger-connector-sweep.ts](apps/api/src/projects/lib/trigger-connector-sweep.ts)
- [apps/api/src/projects/lib/trigger-manifest.ts](apps/api/src/projects/lib/trigger-manifest.ts)
- [apps/api/src/projects/lib/trigger-scheduler-state.ts](apps/api/src/projects/lib/trigger-scheduler-state.ts)
- [apps/api/src/projects/lib/triggers.test.ts](apps/api/src/projects/lib/triggers.test.ts)
- [apps/api/src/projects/lib/triggers.ts](apps/api/src/projects/lib/triggers.ts)
- [apps/api/src/projects/routes/connection-actions.ts](apps/api/src/projects/routes/connection-actions.ts)
- [apps/api/src/projects/routes/oauth2-connectors.ts](apps/api/src/projects/routes/oauth2-connectors.ts)
- [apps/api/src/projects/routes/provider-oauth.ts](apps/api/src/projects/routes/provider-oauth.ts)
- [apps/api/src/projects/routes/secret-broker.ts](apps/api/src/projects/routes/secret-broker.ts)
- [apps/api/src/projects/routes/secrets.ts](apps/api/src/projects/routes/secrets.ts)
- [apps/api/src/projects/routes/setup-links.ts](apps/api/src/projects/routes/setup-links.ts)
- [apps/api/src/projects/secret-delivery-withholding.test.ts](apps/api/src/projects/secret-delivery-withholding.test.ts)
- [apps/api/src/projects/secret-gateway-name-collision.test.ts](apps/api/src/projects/secret-gateway-name-collision.test.ts)
- [apps/api/src/projects/secrets.ts](apps/api/src/projects/secrets.ts)
- [apps/api/src/projects/session-lifecycle/worker.test.ts](apps/api/src/projects/session-lifecycle/worker.test.ts)
- [apps/api/src/projects/triggers.ts](apps/api/src/projects/triggers.ts)
- [apps/api/src/secrets/legacy-credential-backfill.ts](apps/api/src/secrets/legacy-credential-backfill.ts)
- [apps/api/src/secrets/legacy-credential-boot.ts](apps/api/src/secrets/legacy-credential-boot.ts)
- [apps/api/src/secrets/llm-credential-ledger.ts](apps/api/src/secrets/llm-credential-ledger.ts)
- [apps/api/src/secrets/llm-credential-move.ts](apps/api/src/secrets/llm-credential-move.ts)
- [apps/api/src/setup-links/mint-secret-link.ts](apps/api/src/setup-links/mint-secret-link.ts)
- [apps/api/src/setup-links/public-app.test.ts](apps/api/src/setup-links/public-app.test.ts)
- [apps/api/src/setup-links/public-app.ts](apps/api/src/setup-links/public-app.ts)
- [apps/api/src/setup-links/token.ts](apps/api/src/setup-links/token.ts)
- [apps/api/src/tunnel/core/permission-checker.test.ts](apps/api/src/tunnel/core/permission-checker.test.ts)
- [apps/api/src/tunnel/core/permission-checker.ts](apps/api/src/tunnel/core/permission-checker.ts)
- [apps/api/src/tunnel/core/rpc-core.ts](apps/api/src/tunnel/core/rpc-core.ts)
- [apps/api/src/worker/jobs/legacy-credential-backfill.ts](apps/api/src/worker/jobs/legacy-credential-backfill.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/boot-timeline-relay.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/boot-timeline-relay.test.ts)
- [apps/web/public/schema/kortix.schema.json](apps/web/public/schema/kortix.schema.json)
- [apps/web/public/schema/kortix.v3.schema.json](apps/web/public/schema/kortix.v3.schema.json)
- [packages/agent-tunnel/src/agent/capabilities/security.test.ts](packages/agent-tunnel/src/agent/capabilities/security.test.ts)
- [packages/agent-tunnel/src/shared/permissions.ts](packages/agent-tunnel/src/shared/permissions.ts)
- [packages/db/drizzle/meta/20261020195500_snapshot.json](packages/db/drizzle/meta/20261020195500_snapshot.json)
- [packages/db/migrations/20260917160000000_revoke_unreachable_connector_connections.sql](packages/db/migrations/20260917160000000_revoke_unreachable_connector_connections.sql)
- [packages/db/migrations/20261020195500000_secret_request_rotation.sql](packages/db/migrations/20261020195500000_secret_request_rotation.sql)
- [packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts](packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts)
- [packages/manifest-schema/src/__tests__/validator.test.ts](packages/manifest-schema/src/__tests__/validator.test.ts)
- [packages/manifest-schema/src/constants.ts](packages/manifest-schema/src/constants.ts)
- [packages/manifest-schema/src/index.ts](packages/manifest-schema/src/index.ts)
- [packages/manifest-schema/src/index.v2.ts](packages/manifest-schema/src/index.v2.ts)
- [packages/manifest-schema/src/json-schema.ts](packages/manifest-schema/src/json-schema.ts)
- [packages/sdk/src/core/rest/projects-client/connectors.test.ts](packages/sdk/src/core/rest/projects-client/connectors.test.ts)
- [packages/sdk/src/core/rest/projects-client/connectors.ts](packages/sdk/src/core/rest/projects-client/connectors.ts)
- [packages/starter/templates/managed/skills/kortix-connectors/references/calling.md](packages/starter/templates/managed/skills/kortix-connectors/references/calling.md)
- [tests/src/flows/connectors.flow.ts](tests/src/flows/connectors.flow.ts)
- [tests/src/flows/secrets.flow.ts](tests/src/flows/secrets.flow.ts)

</details>



## Purpose and scope

This page describes project secret storage and delivery, connector administration and execution, and the manifest-driven trigger and scheduler surfaces. It focuses on the API and manifest-schema implementation, with contract-flow tests as evidence of externally visible behavior. [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/gateway.ts:40-57](), [packages/manifest-schema/src/index.ts:1-20]()

Sources: [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/gateway.ts:40-57](), [packages/manifest-schema/src/index.ts:1-20]()

## System map: names users encounter and code entities

The manifest is the configuration boundary for expected environment-secret names and trigger definitions; secret values are handled separately by the API. Connectors have manifest-backed configuration and database-backed runtime dependencies, while the trigger library exposes scheduler, fire, draft, manifest, and payload modules. [apps/web/public/schema/kortix.schema.json:158-180](), [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/db-deps.ts:135-163](), [apps/api/src/projects/lib/triggers.ts:1-14]()

**Diagram: Manifest and API concepts mapped to implementation entities**

```mermaid
flowchart LR
    Manifest["kortix.yaml"]
    Env["env.required / env.optional"]
    Values["Secret values"]
    Write["writeSharedProjectSecret"]
    Rows["projectSecrets"]
    Connector["Connector"]
    Deps["dbConnectorRouterDeps"]
    Gateway["handleCall / connector gateway"]
    Trigger["Trigger definitions"]
    Validator["packages/manifest-schema/src/index.ts"]
    TriggerLib["apps/api/src/projects/lib/triggers.ts"]
    Scheduler["trigger-scheduler"]
    Fire["trigger-fire"]

    Manifest --> Env
    Env -->|"declares names, not values"| Values
    Values --> Write
    Write --> Rows
    Manifest --> Connector
    Connector --> Deps
    Deps --> Gateway
    Manifest --> Trigger
    Trigger --> Validator
    Trigger --> TriggerLib
    TriggerLib --> Scheduler
    TriggerLib --> Fire
```

Sources: [apps/web/public/schema/kortix.schema.json:158-180](), [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/db-deps.ts:135-163](), [apps/api/src/connectors/gateway.ts:40-57](), [apps/api/src/projects/lib/triggers.ts:1-14](), [packages/manifest-schema/src/index.ts:1-20]()

## Secrets

### Manifest names and stored values

`kortix.yaml` can declare secret names under `env.required` and `env.optional`. The schema explicitly distinguishes these names from values: values live in Secrets, not in the manifest. Required and optional names must match the environment-name pattern; the schema describes missing-value prompts in the dashboard and `kortix ship`, and notes that a missing value does not block a session. [apps/web/public/schema/kortix.schema.json:158-180]()

`writeSharedProjectSecret` is the shared-project-secret upsert used by authenticated secret management and public setup-link intake. It defaults `identifier` to `name`, encrypts the supplied value with `encryptProjectSecret`, and writes to `projectSecrets`. For connector scope it selects broker strategy and connector consumer; otherwise it selects runtime strategy and sandbox consumer. The conflict target is the project and identifier for shared rows, and the upsert refreshes the encrypted value and rotation/update timestamps. [apps/api/src/projects/secrets.ts:30-90]()

| Concern | Implementation detail |
|---|---|
| Manifest declaration | Names are declared in `env.required` / `env.optional`; values are kept out of the manifest. [apps/web/public/schema/kortix.schema.json:158-180]() |
| Shared-row identity | `projectId` plus `identifier`; the identifier defaults to the supplied name. [apps/api/src/projects/secrets.ts:38-54](), [apps/api/src/projects/secrets.ts:72-75]() |
| Value protection | `encryptProjectSecret(projectId, value)` supplies the stored `valueEnc`. [apps/api/src/projects/secrets.ts:52-60]() |
| Strategy selection in this write path | Connector scope writes `broker` / `connector`; the other path writes `runtime` / `sandbox`. [apps/api/src/projects/secrets.ts:49-64]() |
| Rotation metadata | A submitted value updates `rotatedAt` and `updatedAt`; the existing shared row keeps its identity. [apps/api/src/projects/secrets.ts:67-71](), [apps/api/src/projects/secrets.ts:75-89]() |

Sources: [apps/web/public/schema/kortix.schema.json:158-180](), [apps/api/src/projects/secrets.ts:30-90]()

### Strategies, broker boundary, and delivery

The project-secret module imports `SecretConsumer`, `SecretEgressPolicy`, `SecretStrategy`, and `resolveSecretDelivery` from the secret-strategy module. It also imports envelope encryption/decryption, grant-selection logic, and session-secret-handle minting. These dependencies show the implementation boundaries: secret persistence and access resolution are separate concerns, and the strategy resolver participates in delivery decisions. The available source excerpt does not expose the full strategy policy or delivery algorithm. [apps/api/src/projects/secrets.ts:5-27]()

The connector gateway documents the broker boundary: it resolves the connector and action, resolves credentials server-side, executes the call, and audits it; the sandbox does not hold an app secret. `GatewayConnector.authSecret` is described as a legacy manifest secret name resolved through the connector boundary. Connector execution policy is layered across project policies, connector policies, and risk-derived or `always_run` defaults. [apps/api/src/connectors/gateway.ts:40-57](), [apps/api/src/connectors/gateway.ts:65-114]()

For an execution, `GatewayConnector` carries connector identity, provider, base URL, auth shape, `hasAuth`, and a shared credential mode. The gateway’s execution record includes project/account/session identifiers, action path, status and risk; a pending-approval record can carry encrypted held input. [apps/api/src/connectors/gateway.ts:65-114](), [apps/api/src/connectors/gateway.ts:126-152]()

**Diagram: Secret write and server-side connector execution**

```mermaid
sequenceDiagram
    participant Caller as "Dashboard / setup-link caller"
    participant Write as "writeSharedProjectSecret"
    participant DB as "projectSecrets"
    participant Router as "Connector router"
    participant Deps as "dbConnectorRouterDeps"
    participant Gateway as "connector gateway"
    participant Upstream as "Connector provider"

    Caller->>Write: "submit name and value"
    Write->>Write: "encryptProjectSecret"
    Write->>DB: "upsert valueEnc and strategy metadata"
    Router->>Deps: "resolve connector dependencies"
    Deps->>Gateway: "makeDbGatewayDeps"
    Gateway->>Gateway: "resolve credential server-side"
    Gateway->>Upstream: "execute action"
    Gateway->>Gateway: "audit execution"
```

Sources: [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/db-deps.ts:135-163](), [apps/api/src/connectors/gateway.ts:40-57]()

### Secret-management contract and setup links

The secret flow tests describe account-scoped secret-resource operations: create, list, rotate a value, retry, request usage, and delete. The tested create and list responses must not expose `value` or `value_enc`; rotation preserves the secret ID and its response must not expose the value. A nonmember is denied on list and management actions in the tested cases. [tests/src/flows/secrets.flow.ts:39-105]()

The tests also exercise setup-link-adjacent secret behavior through project-secret helpers described in the API implementation: public setup-link intake can use `writeSharedProjectSecret` to store a human-supplied value. Deletion records a tombstone in the same transaction as the delete; the tombstone is used to prevent a still-existing stateless link from recreating a secret deleted after that link was minted. The write path locks the project row before recording the tombstone, coordinating deletion with intake submission. [apps/api/src/projects/secrets.ts:30-37](), [apps/api/src/projects/secrets.ts:93-134]()

| Operation or protection | Observed behavior |
|---|---|
| Create and list | Create returns a stable `secret_id`; create and list responses are checked for absence of secret values. [tests/src/flows/secrets.flow.ts:57-75]() |
| Rotate | Updates a value without changing the secret ID; the response must not include the value. [tests/src/flows/secrets.flow.ts:77-82]() |
| Retry | Clears the tested key’s cooldown for its manager; nonmember access is denied or not found. [tests/src/flows/secrets.flow.ts:83-88]() |
| Delete | Removes the selected secret while leaving a separate key intact in the test. [tests/src/flows/secrets.flow.ts:96-104]() |
| Setup-link intake | The shared-secret writer is factored for public setup-link intake; tombstones prevent eligible links from resurrecting deleted targets. [apps/api/src/projects/secrets.ts:30-37](), [apps/api/src/projects/secrets.ts:105-134]() |

Sources: [tests/src/flows/secrets.flow.ts:39-105](), [apps/api/src/projects/secrets.ts:30-37](), [apps/api/src/projects/secrets.ts:93-134]()

## Connectors

### Connector administration and data flow

The production wiring is assembled in `dbConnectorRouterDeps`. It combines principal resolution, catalog and connector listing, connector CRUD, secret binding, credential operations, and a database-backed gateway dependency factory. The manual sync operation invalidates the project mirror and invokes `syncProjectConnectors` with `force: true`. Connector creation and deletion first attempt computer-connector operations and otherwise update the manifest. [apps/api/src/connectors/db-deps.ts:135-163]()

The connector flow tests distinguish principal types and administrative routes. Catalog and `/call` are connector-principal routes: a user JWT and anonymous caller receive 401 in the tested cases; the documented runtime caller uses a project/sandbox `KORTIX_TOKEN`. Project connector listing is available to the project owner in the tested flow, while a nonmember receives 403. [tests/src/flows/connectors.flow.ts:26-50](), [tests/src/flows/connectors.flow.ts:53-78](), [tests/src/flows/connectors.flow.ts:121-134]()

Connector synchronization re-materializes connectors from `kortix.yaml`. Project policy endpoints read and replace policies; the flow accepts 200 or 501 for those operations, indicating the test accommodates an unsupported implementation response. Secret-binding administration validates malformed identifiers before connector lookup, and the flow checks 400 for malformed input, 404 for an unknown connector, and 403 for a nonmember. [tests/src/flows/connectors.flow.ts:80-119](), [tests/src/flows/connectors.flow.ts:136-155](), [tests/src/flows/connectors.flow.ts:157-190]()

**Diagram: Connector administration to call gateway**

```mermaid
flowchart LR
    Manifest["kortix.yaml"]
    SyncRoute["POST /v1/connectors/projects/:projectId/connectors/sync"]
    Sync["syncProjectConnectors"]
    Deps["dbConnectorRouterDeps"]
    Principal["resolvePrincipal / resolveProjectPrincipal"]
    Admin["resolveAdmin / resolveConnectionsManager"]
    GatewayDeps["makeDbGatewayDeps"]
    CallRoute["POST /v1/connectors/call"]
    Gateway["connector gateway"]
    Credential["server-side credential resolution"]
    Provider["Composio / MCP / Pipedream / other provider"]

    Manifest --> SyncRoute
    SyncRoute --> Sync
    Sync --> Deps
    Deps --> Principal
    Deps --> Admin
    CallRoute --> Deps
    Deps --> GatewayDeps
    GatewayDeps --> Gateway
    Gateway --> Credential
    Credential --> Provider
```

Sources: [apps/api/src/connectors/db-deps.ts:135-163](), [apps/api/src/connectors/gateway.ts:40-57](), [tests/src/flows/connectors.flow.ts:121-155]()

### Connector call gateway and policy enforcement

`gateway.ts` defines the connector execution chokepoint. It loads a connector and action, resolves credentials server-side, executes the call, and audits it. The gateway’s documented policy layers are project-level policies, connector-level policies, and a risk-derived default or `always_run` mode. The router’s agent-side `[[agents]].connectors` grant is described as the access gate before the gateway is reached. [apps/api/src/connectors/gateway.ts:40-57]()

A gateway connector has a provider discriminator covering Pipedream, Composio, MCP, OpenAPI, Postman, GraphQL, HTTP, channel, and computer integrations. Its credential mode is represented as `shared`; the source comments note that `per_user` was removed. The gateway also models sensitive connectors, for which reads are gated and actions default to requiring approval unless an explicit policy opens them. [apps/api/src/connectors/gateway.ts:65-114]()

The SDK’s `ConnectorCallResult` describes the call result envelope, including success, upstream data/output, binding, status, policy and approval fields, execution ID, and the account identity used for a successful call. `ConnectorCatalogEntry` exposes connector actions, accounts and a default account label where available. [packages/sdk/src/core/rest/projects-client/connectors.ts:61-82](), [packages/sdk/src/core/rest/projects-client/connectors.ts:101-140]()

Sources: [apps/api/src/connectors/gateway.ts:40-57](), [apps/api/src/connectors/gateway.ts:65-114](), [packages/sdk/src/core/rest/projects-client/connectors.ts:61-82](), [packages/sdk/src/core/rest/projects-client/connectors.ts:101-140]()

### Connection reachability and session bindings

`session-connector-bindings.ts` models validated bindings and resolved connections separately. A validated binding contains an alias, connection and connector IDs, ownership type and whether the connection is personal. A resolved connection additionally carries status, default status, metadata, source (`request` or `default`), a display label and owner type. [apps/api/src/projects/lib/session-connector-bindings.ts:46-72]()

The connection check distinguishes connectors that require authorization from those that do not. Channel connectors check platform-specific install state; non-channel connections can use preloaded connected-connection IDs or credential existence. A legacy connector-level credential can be inherited only by the effective project default connection under the documented invariant. [apps/api/src/projects/lib/session-connector-bindings.ts:101-120](), [apps/api/src/projects/lib/session-connector-bindings.ts:125-173]()

Sources: [apps/api/src/projects/lib/session-connector-bindings.ts:46-72](), [apps/api/src/projects/lib/session-connector-bindings.ts:101-120](), [apps/api/src/projects/lib/session-connector-bindings.ts:125-173]()

### Composio connectors and connect links

The Composio adapter is defined in `composio.ts`. `composioConfigured` checks for `COMPOSIO_API_KEY`; `getComposioRuntime` lazily creates a `Composio` client with tracking disabled and automatic file upload/download disabled. Composio user IDs are connection-scoped: `composioUserId` returns a `kortix-connection:`-prefixed ID and rejects blank connection IDs. `assertStableUserId` ensures the supplied stable ID matches that connection. [apps/api/src/connectors/composio.ts:150-178]()

`ComposioRuntime` exposes sessions, toolkit catalog access, connected-account operations and trigger operations. A session can list tools, inspect toolkits, authorize a toolkit, execute a tool, and optionally proxy an API call. The connect result shape separates the authorization request and session IDs from the connected-account ID; authorization request IDs are not themselves connected-account IDs. [apps/api/src/connectors/composio.ts:41-93](), [apps/api/src/connectors/composio.ts:95-148]()

A Composio connect link is generated through the session authorization flow. The contract test asserts that `composioConnectUrl` calls `session.authorize` with the toolkit, callback URL and alias, and returns the connect URL, session ID and authorization request ID with `connected: false` for an uncompleted authorization. [apps/api/src/connectors/composio.test.ts:181-225]()

`executeComposio` is the adapter’s execution entry point, and `normalizeComposio` maps Composio tools to connector actions. The test demonstrates a Gmail tool becoming a connector action with a relative path, input schema, write risk, and a Composio binding containing toolkit and tool slug. [apps/api/src/connectors/composio.test.ts:98-136]()

Sources: [apps/api/src/connectors/composio.ts:41-93](), [apps/api/src/connectors/composio.ts:95-178](), [apps/api/src/connectors/composio.test.ts:98-136](), [apps/api/src/connectors/composio.test.ts:181-225]()

## Triggers

### Manifest trigger DSL and validation

`packages/manifest-schema/src/index.ts` is the canonical `kortix.yaml` schema and validator entry point. Its documented validation use cases include CLI preflight for `kortix ship`, a backend change-request merge gate, and `kortix validate`. Validation is pure: it accepts YAML text or an object and returns a structured result without database or I/O work. The module imports trigger-shape normalization and trigger-filter parsers, and exports trigger normalization and filter APIs. [packages/manifest-schema/src/index.ts:1-20](), [packages/manifest-schema/src/index.ts:23-37](), [packages/manifest-schema/src/index.ts:167-177]()

Cron validation is constrained by `CRON_MIN_INTERVAL_SECONDS`, set to 60. `cronIntervalError` memoizes results by timezone and cron expression in a bounded map; on a cache miss it samples the next 32 runs and reports an error if adjacent fires are less than 60 seconds apart. The implementation uses `croner` with the supplied timezone. [packages/manifest-schema/src/index.ts:71-111]()

The manifest schema excerpt also establishes that `default_agent` is the agent used by a session or trigger when none is named, subject to the described agent eligibility conditions. [apps/web/public/schema/kortix.schema.json:131-135]()

Sources: [packages/manifest-schema/src/index.ts:1-20](), [packages/manifest-schema/src/index.ts:23-37](), [packages/manifest-schema/src/index.ts:71-111](), [packages/manifest-schema/src/index.ts:167-177](), [apps/web/public/schema/kortix.schema.json:131-135]()

### Scheduler and firing modules

`apps/api/src/projects/lib/triggers.ts` is an export barrel for trigger functionality. It exposes scheduler-state limits and helpers—including `triggerFireTimeoutMs`, `connectorProjectConcurrency`, `connectorProjectTimeoutMs`, `withTimeout`, `mapWithConcurrency`, scheduler stale-state checks, sweep intervals, schedule claim limit, execution concurrency, and project-pause helpers—along with modules for webhook auth, connector sweep, firing, scheduling, drafts, manifests and payloads. [apps/api/src/projects/lib/triggers.ts:1-14]()

This export surface separates the scheduler’s responsibilities into discoverable code entities: `trigger-scheduler-state` provides timing, concurrency and pause-state utilities; `trigger-connector-sweep` is the connector sweep module; `trigger-fire` and `trigger-scheduler` provide fire and scheduler modules; and `trigger-draft`, `trigger-manifest` and `trigger-payload` cover adjacent trigger concerns. The available source excerpt identifies these modules and exported symbols but does not show their internal scheduling or persistence algorithms. [apps/api/src/projects/lib/triggers.ts:2-14]()

**Diagram: Trigger DSL validation and scheduler code entities**

```mermaid
flowchart LR
    YAML["kortix.yaml trigger declaration"]
    Parse["parseManifestText"]
    Normalize["normalizeTriggerList"]
    Filter["parseTriggerFilter"]
    Cron["cronIntervalError"]
    Min["CRON_MIN_INTERVAL_SECONDS"]
    Triggers["apps/api/src/projects/lib/triggers.ts"]
    State["trigger-scheduler-state"]
    Sweep["trigger-connector-sweep"]
    Scheduler["trigger-scheduler"]
    Fire["trigger-fire"]
    Draft["trigger-draft"]
    Payload["trigger-payload"]

    YAML --> Parse
    Parse --> Normalize
    Parse --> Filter
    Parse --> Cron
    Cron --> Min
    YAML --> Triggers
    Triggers --> State
    Triggers --> Sweep
    Triggers --> Scheduler
    Triggers --> Fire
    Triggers --> Draft
    Triggers --> Payload
```

Sources: [packages/manifest-schema/src/index.ts:23-37](), [packages/manifest-schema/src/index.ts:71-111](), [packages/manifest-schema/src/index.ts:167-177](), [apps/api/src/projects/lib/triggers.ts:1-14]()

## Operational and implementation boundaries

The available implementation excerpts establish three important boundaries:

1. **Manifest versus secret value:** manifest environment declarations name expected secrets, while values are stored through secret-management code. [apps/web/public/schema/kortix.schema.json:158-180](), [apps/api/src/projects/secrets.ts:30-90]()
2. **Sandbox versus connector credentials:** the connector gateway resolves credentials on the server side rather than placing app secrets in the sandbox. [apps/api/src/connectors/gateway.ts:40-57]()
3. **Manifest trigger validation versus runtime scheduling:** the manifest-schema package validates and normalizes trigger input; the API trigger library exports scheduler, fire, sweep and related modules. [packages/manifest-schema/src/index.ts:1-20](), [apps/api/src/projects/lib/triggers.ts:1-14]()

Sources: [apps/web/public/schema/kortix.schema.json:158-180](), [apps/api/src/projects/secrets.ts:30-90](), [apps/api/src/connectors/gateway.ts:40-57](), [packages/manifest-schema/src/index.ts:1-20](), [apps/api/src/projects/lib/triggers.ts:1-14]()

---

# Page: Billing & Metering

# Billing & Metering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-07T132619Z-exclude-tests-attestations-from-every-repository-wide-text-g.md](.agents/skills/learnings/entries/2026-10-07T132619Z-exclude-tests-attestations-from-every-repository-wide-text-g.md)
- [.agents/skills/learnings/entries/2026-10-20T070642Z-clear-nullable-legacy-account-attribution-without-deleting-r.md](.agents/skills/learnings/entries/2026-10-20T070642Z-clear-nullable-legacy-account-attribution-without-deleting-r.md)
- [.agents/skills/learnings/entries/2026-10-26T182322Z-delete-legacy-thread-runs-before-cascading-personal-account.md](.agents/skills/learnings/entries/2026-10-26T182322Z-delete-legacy-thread-runs-before-cascading-personal-account.md)
- [.agents/skills/learnings/work/README.md](.agents/skills/learnings/work/README.md)
- [.agents/skills/learnings/work/oauth-mfa-level/README.md](.agents/skills/learnings/work/oauth-mfa-level/README.md)
- [.agents/skills/learnings/work/opencode-history-recovery/README.md](.agents/skills/learnings/work/opencode-history-recovery/README.md)
- [.agents/skills/learnings/work/stateless-sessions/README.md](.agents/skills/learnings/work/stateless-sessions/README.md)
- [apps/api/src/__tests__/billing/free-tier.test.ts](apps/api/src/__tests__/billing/free-tier.test.ts)
- [apps/api/src/__tests__/billing/mocks.ts](apps/api/src/__tests__/billing/mocks.ts)
- [apps/api/src/__tests__/billing/subscriptions.test.ts](apps/api/src/__tests__/billing/subscriptions.test.ts)
- [apps/api/src/__tests__/billing/webhooks-route-rate-limit.test.ts](apps/api/src/__tests__/billing/webhooks-route-rate-limit.test.ts)
- [apps/api/src/__tests__/billing/webhooks.test.ts](apps/api/src/__tests__/billing/webhooks.test.ts)
- [apps/api/src/__tests__/billing/yearly-rotation.test.ts](apps/api/src/__tests__/billing/yearly-rotation.test.ts)
- [apps/api/src/__tests__/e2e-setup.test.ts](apps/api/src/__tests__/e2e-setup.test.ts)
- [apps/api/src/__tests__/integration-computer-owner-left.test.ts](apps/api/src/__tests__/integration-computer-owner-left.test.ts)
- [apps/api/src/__tests__/integration-notification-recipients.test.ts](apps/api/src/__tests__/integration-notification-recipients.test.ts)
- [apps/api/src/__tests__/integration-reclaim-accounts-on-user-delete.test.ts](apps/api/src/__tests__/integration-reclaim-accounts-on-user-delete.test.ts)
- [apps/api/src/__tests__/integration-runtime-wake-maintenance.test.ts](apps/api/src/__tests__/integration-runtime-wake-maintenance.test.ts)
- [apps/api/src/__tests__/integration-session-push-recipients.test.ts](apps/api/src/__tests__/integration-session-push-recipients.test.ts)
- [apps/api/src/__tests__/setup-docker-probe.test.ts](apps/api/src/__tests__/setup-docker-probe.test.ts)
- [apps/api/src/__tests__/unit-app-viewer-token-mfa.test.ts](apps/api/src/__tests__/unit-app-viewer-token-mfa.test.ts)
- [apps/api/src/__tests__/unit-github-delete-repo.test.ts](apps/api/src/__tests__/unit-github-delete-repo.test.ts)
- [apps/api/src/__tests__/unit-no-db-first-connectors.test.ts](apps/api/src/__tests__/unit-no-db-first-connectors.test.ts)
- [apps/api/src/__tests__/unit-oauth-provider.test.ts](apps/api/src/__tests__/unit-oauth-provider.test.ts)
- [apps/api/src/__tests__/unit-proxy-services.test.ts](apps/api/src/__tests__/unit-proxy-services.test.ts)
- [apps/api/src/__tests__/unit-tier-entitlements.test.ts](apps/api/src/__tests__/unit-tier-entitlements.test.ts)
- [apps/api/src/__tests__/unit-tier-model-entitlement.test.ts](apps/api/src/__tests__/unit-tier-model-entitlement.test.ts)
- [apps/api/src/billing/index.ts](apps/api/src/billing/index.ts)
- [apps/api/src/billing/repositories/account-deletion.ts](apps/api/src/billing/repositories/account-deletion.ts)
- [apps/api/src/billing/repositories/compute-sessions.ts](apps/api/src/billing/repositories/compute-sessions.ts)
- [apps/api/src/billing/repositories/credit-accounts.ts](apps/api/src/billing/repositories/credit-accounts.ts)
- [apps/api/src/billing/routes/account-deletion.ts](apps/api/src/billing/routes/account-deletion.ts)
- [apps/api/src/billing/routes/account-state.ts](apps/api/src/billing/routes/account-state.ts)
- [apps/api/src/billing/routes/credits.ts](apps/api/src/billing/routes/credits.ts)
- [apps/api/src/billing/routes/opaque-schema.ts](apps/api/src/billing/routes/opaque-schema.ts)
- [apps/api/src/billing/routes/payments-checkout.test.ts](apps/api/src/billing/routes/payments-checkout.test.ts)
- [apps/api/src/billing/routes/payments.ts](apps/api/src/billing/routes/payments.ts)
- [apps/api/src/billing/routes/subscriptions.ts](apps/api/src/billing/routes/subscriptions.ts)
- [apps/api/src/billing/routes/webhooks.ts](apps/api/src/billing/routes/webhooks.ts)
- [apps/api/src/billing/services/account-deletion-scheduled.integration.test.ts](apps/api/src/billing/services/account-deletion-scheduled.integration.test.ts)
- [apps/api/src/billing/services/account-deletion.integration.test.ts](apps/api/src/billing/services/account-deletion.integration.test.ts)
- [apps/api/src/billing/services/account-deletion.test.ts](apps/api/src/billing/services/account-deletion.test.ts)
- [apps/api/src/billing/services/account-deletion.ts](apps/api/src/billing/services/account-deletion.ts)
- [apps/api/src/billing/services/account-erasure-stores.ts](apps/api/src/billing/services/account-erasure-stores.ts)
- [apps/api/src/billing/services/account-state.test.ts](apps/api/src/billing/services/account-state.test.ts)
- [apps/api/src/billing/services/account-state.ts](apps/api/src/billing/services/account-state.ts)
- [apps/api/src/billing/services/auto-topup.ts](apps/api/src/billing/services/auto-topup.ts)
- [apps/api/src/billing/services/compute-metering.integration.test.ts](apps/api/src/billing/services/compute-metering.integration.test.ts)
- [apps/api/src/billing/services/compute-metering.test.ts](apps/api/src/billing/services/compute-metering.test.ts)
- [apps/api/src/billing/services/compute-metering.ts](apps/api/src/billing/services/compute-metering.ts)
- [apps/api/src/billing/services/credits.ts](apps/api/src/billing/services/credits.ts)
- [apps/api/src/billing/services/enterprise-contracts-checkout.test.ts](apps/api/src/billing/services/enterprise-contracts-checkout.test.ts)
- [apps/api/src/billing/services/enterprise-contracts.ts](apps/api/src/billing/services/enterprise-contracts.ts)
- [apps/api/src/billing/services/free-tier-rotation.ts](apps/api/src/billing/services/free-tier-rotation.ts)
- [apps/api/src/billing/services/free-tier.ts](apps/api/src/billing/services/free-tier.ts)
- [apps/api/src/billing/services/hosted-checkout.test.ts](apps/api/src/billing/services/hosted-checkout.test.ts)
- [apps/api/src/billing/services/hosted-checkout.ts](apps/api/src/billing/services/hosted-checkout.ts)
- [apps/api/src/billing/services/integration-account-deletion.test.ts](apps/api/src/billing/services/integration-account-deletion.test.ts)
- [apps/api/src/billing/services/integration-account-erasure-stores.test.ts](apps/api/src/billing/services/integration-account-erasure-stores.test.ts)
- [apps/api/src/billing/services/rotation-batch.ts](apps/api/src/billing/services/rotation-batch.ts)
- [apps/api/src/billing/services/set-plan.test.ts](apps/api/src/billing/services/set-plan.test.ts)
- [apps/api/src/billing/services/subscriptions.ts](apps/api/src/billing/services/subscriptions.ts)
- [apps/api/src/billing/services/tiers.ts](apps/api/src/billing/services/tiers.ts)
- [apps/api/src/billing/services/webhooks.ts](apps/api/src/billing/services/webhooks.ts)
- [apps/api/src/billing/services/yearly-rotation.ts](apps/api/src/billing/services/yearly-rotation.ts)
- [apps/api/src/middleware/actor.ts](apps/api/src/middleware/actor.ts)
- [apps/api/src/middleware/auth-oauth.ts](apps/api/src/middleware/auth-oauth.ts)
- [apps/api/src/notifications/device-tokens.integration.test.ts](apps/api/src/notifications/device-tokens.integration.test.ts)
- [apps/api/src/notifications/device-tokens.ts](apps/api/src/notifications/device-tokens.ts)
- [apps/api/src/notifications/routes.test.ts](apps/api/src/notifications/routes.test.ts)
- [apps/api/src/notifications/session-push.test.ts](apps/api/src/notifications/session-push.test.ts)
- [apps/api/src/notifications/session-push.ts](apps/api/src/notifications/session-push.ts)
- [apps/api/src/oauth/access-token.ts](apps/api/src/oauth/access-token.ts)
- [apps/api/src/oauth/index.ts](apps/api/src/oauth/index.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-maintenance.test.ts](apps/api/src/projects/session-lifecycle/runtime-wake-maintenance.test.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-maintenance.ts](apps/api/src/projects/session-lifecycle/runtime-wake-maintenance.ts)
- [apps/api/src/repositories/auth-devices.ts](apps/api/src/repositories/auth-devices.ts)
- [apps/api/src/router/config/proxy-services.ts](apps/api/src/router/config/proxy-services.ts)
- [apps/api/src/setup/index.ts](apps/api/src/setup/index.ts)
- [apps/api/src/shared/account-limits.ts](apps/api/src/shared/account-limits.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/config-release-notice.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/config-release-notice.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-config-release.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-config-release.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/config-release.ts](apps/kortix-sandbox-agent-server/src/harness/pi/config-release.ts)
- [apps/kortix-sandbox-agent-server/src/services/config-provider/notice.ts](apps/kortix-sandbox-agent-server/src/services/config-provider/notice.ts)
- [apps/mobile/lib/utils/model-provider.ts](apps/mobile/lib/utils/model-provider.ts)
- [apps/web/src/app/[locale]/(auth)/auth/auth-submit-timeout.test.ts](apps/web/src/app/[locale]/(auth)/auth/auth-submit-timeout.test.ts)
- [apps/web/src/app/[locale]/(auth)/auth/signup-submit-timeout.test.tsx](apps/web/src/app/[locale]/(auth)/auth/signup-submit-timeout.test.tsx)
- [apps/web/src/features/billing/billing-return-url.test.tsx](apps/web/src/features/billing/billing-return-url.test.tsx)
- [packages/db/migrations/20261021072150057_schedule_incomplete_personal_account_deletion.sql](packages/db/migrations/20261021072150057_schedule_incomplete_personal_account_deletion.sql)
- [packages/sdk/GETTING-STARTED.md](packages/sdk/GETTING-STARTED.md)
- [packages/sdk/examples/05-cost-passthrough.ts](packages/sdk/examples/05-cost-passthrough.ts)
- [packages/sdk/examples/README.md](packages/sdk/examples/README.md)
- [packages/sdk/src/core/rest/projects-client/billing.test.ts](packages/sdk/src/core/rest/projects-client/billing.test.ts)
- [packages/sdk/src/core/rest/projects-client/billing.ts](packages/sdk/src/core/rest/projects-client/billing.ts)
- [packages/starter/templates/managed/skills/kortix-memory/SKILL.md](packages/starter/templates/managed/skills/kortix-memory/SKILL.md)
- [tests/src/flows/apps.flow.ts](tests/src/flows/apps.flow.ts)

</details>



## Purpose and scope

This page documents the billing implementation visible in the supplied source: tier and credit rules, compute metering, subscription setup, Stripe webhook handling, billing API boundaries, account-state assembly, and the start of account deletion. The supplied account-deletion excerpt does not include the full deletion lifecycle, so that portion is limited to the request and credential-revocation behavior shown. [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/compute-metering.ts:2-21]() [apps/api/src/billing/services/subscriptions.ts:114-131]() [apps/api/src/billing/services/webhooks.ts:25-49]() [apps/api/src/billing/services/account-deletion.ts:45-63]()

Sources: [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/compute-metering.ts:2-21]() [apps/api/src/billing/services/subscriptions.ts:114-131]() [apps/api/src/billing/services/webhooks.ts:25-49]() [apps/api/src/billing/services/account-deletion.ts:45-63]()

## System overview

Billing is organized around an account-level credit wallet. Tier configuration defines allowances, feature entitlements, and storage limits; `account-state.ts` combines the stored credit-account row with resolved billing state, usage, and other account-level data. Compute metering opens and settles sandbox compute sessions, while subscription and payment routes are mounted through the billing API. [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/account-state.ts:35-83]() [apps/api/src/billing/services/compute-metering.ts:88-157]() [apps/api/src/billing/index.ts:8-13]()

### Natural-language system to code-entity map

This diagram maps the product concepts to the named API modules and functions that implement them. [apps/api/src/billing/index.ts:8-13]() [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/account-state.ts:35-83]() [apps/api/src/billing/services/compute-metering.ts:88-157]() [apps/api/src/billing/services/subscriptions.ts:132-165]() [apps/api/src/billing/services/webhooks.ts:25-49]()

**Diagram: Billing concepts and implementation entities**

```mermaid
flowchart LR
  Product["Credits and tiers"] --> Tiers["services/tiers.ts"]
  Product --> State["buildMinimalAccountState"]
  State --> CreditSummary["getCreditSummary"]
  Product --> Compute["startComputeSession"]
  Compute --> Cost["calculateComputeCost"]
  Product --> Plan["setPlan"]
  Plan --> Customer["getOrCreateStripeCustomer"]
  Stripe["Stripe events"] --> Webhook["handleCheckoutCompleted"]
  Webhook --> Purchase["handleCreditPurchase"]
  Api["billingApp"] --> Routes["subscriptionsRouter / paymentsRouter / creditsRouter"]
  Api --> Deletion["accountDeletionRouter"]
```

Sources: [apps/api/src/billing/index.ts:8-13]() [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/account-state.ts:35-83]() [apps/api/src/billing/services/compute-metering.ts:88-157]() [apps/api/src/billing/services/subscriptions.ts:132-165]() [apps/api/src/billing/services/webhooks.ts:25-49]()

### Natural-language data-flow to code-entity map

The flow below links user-facing billing operations to the code symbols that handle state reads, Stripe subscription changes, event processing, and compute-session recording. [apps/api/src/billing/index.ts:20-59]() [apps/api/src/billing/services/account-state.ts:35-83]() [apps/api/src/billing/services/subscriptions.ts:132-165]() [apps/api/src/billing/services/webhooks.ts:25-49]() [apps/api/src/billing/services/compute-metering.ts:115-157]()

**Diagram: Request and event paths**

```mermaid
flowchart TD
  Client["Billing client"] --> AccountStateRoute["accountStateRouter"]
  AccountStateRoute --> BuildState["buildMinimalAccountState"]
  BuildState --> CreditAccount["getCreditAccount"]
  BuildState --> BillingResolution["resolveAccountBilling"]
  Client --> SubscriptionRoute["subscriptionsRouter"]
  SubscriptionRoute --> SetPlan["setPlan"]
  SetPlan --> StripeCheckout["createHostedCheckout"]
  StripeCheckout --> CheckoutEvent["checkout.session.completed"]
  CheckoutEvent --> HandleCheckout["handleCheckoutCompleted"]
  HandleCheckout --> AccountLock["withAccountLock"]
  HandleCheckout --> PurchaseGrant["handleCreditPurchase"]
  Sandbox["Active sandbox"] --> StartMeter["startComputeSession"]
  StartMeter --> ComputeRow["insertComputeSession"]
```

Sources: [apps/api/src/billing/index.ts:8-13]() [apps/api/src/billing/index.ts:20-59]() [apps/api/src/billing/services/account-state.ts:35-83]() [apps/api/src/billing/services/subscriptions.ts:132-165]() [apps/api/src/billing/services/webhooks.ts:25-49]() [apps/api/src/billing/services/webhooks.ts:69-102]() [apps/api/src/billing/services/compute-metering.ts:115-157]()

## Tiers, credits, and entitlements

### Credit model and self-serve plans

The code documents a credits-only billing model: one credit corresponds to $0.01, paid accounts choose a monthly amount, and members of an account spend from a shared wallet. The self-serve monthly amount is bounded from $50 through $50,000 in whole dollars; `PLAN_PRESETS` supplies suggested amounts, while the API accepts any whole amount within the range. [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/tiers.ts:47-83]()

`parseMonthlyUsd` accepts a number or numeric string, requires an integer within the configured bounds, and throws a `BillingError` with status 400 when validation fails. The account's chosen monthly amount is represented by `credit_accounts.plan_monthly_usd` and is resolved for the subscription; the `credits` tier itself has no fixed `monthlyCredits` allowance. [apps/api/src/billing/services/subscriptions.ts:81-91]() [apps/api/src/billing/services/tiers.ts:141-145]()

| Concept | Implementation detail |
|---|---|
| Credit unit | One credit equals $0.01. [apps/api/src/billing/services/tiers.ts:41-45]() |
| Free tier | The tier configuration specifies `monthlyCredits: 5`, equivalent to $5 under the documented credit unit. [apps/api/src/billing/services/tiers.ts:158-169]() |
| Credits tier | `monthlyCredits: 0`; its allowance is account-specific rather than a fixed tier amount. [apps/api/src/billing/services/tiers.ts:141-145]() [apps/api/src/billing/services/tiers.ts:171-182]() |
| Self-serve amount | Whole dollars, from `PLAN_MIN_MONTHLY_USD` ($50) through `PLAN_MAX_MONTHLY_USD` ($50,000). [apps/api/src/billing/services/tiers.ts:47-50]() |
| Suggested amounts | `PLAN_PRESETS` provides named amount choices for the product UI. [apps/api/src/billing/services/tiers.ts:51-83]() |
| Top-up bonus | `topUpBonusUsd` selects a bonus step based on the top-up amount; the listed steps range from 1% at $50 to 5% at $1,000, and amounts below $50 receive no bonus. [apps/api/src/billing/services/tiers.ts:85-103]() |

Sources: [apps/api/src/billing/services/tiers.ts:41-55]() [apps/api/src/billing/services/tiers.ts:47-103]() [apps/api/src/billing/services/tiers.ts:141-182]() [apps/api/src/billing/services/subscriptions.ts:81-91]()

### Tier configuration and feature gates

`tiers.ts` defines tier configuration, including monthly credits, whether credit purchases are allowed, model access, app limits, storage limits, and entitlements. The shown `none`, `free`, and `credits` tiers use `SELF_SERVE` entitlements, whose SSO, SCIM, RBAC, audit-access, and branding flags are all false. The shown enterprise entitlement configuration sets all five flags true. [apps/api/src/billing/services/tiers.ts:119-139]() [apps/api/src/billing/services/tiers.ts:146-182]()

The free tier has no Kortix-managed models in its `models` list. The credits tier lists `all` models and has an app limit of 2,000, compared with 50 for the shown `none` and `free` configurations. [apps/api/src/billing/services/tiers.ts:146-182]()

| Tier or rule | Shown configuration |
|---|---|
| `none` | No monthly credits, no credit purchases, no models, app limit 50, free storage, self-serve entitlements. [apps/api/src/billing/services/tiers.ts:146-156]() |
| `free` | Five monthly credits, no credit purchases, no Kortix-managed models, app limit 50, free storage, self-serve entitlements. [apps/api/src/billing/services/tiers.ts:158-169]() |
| `credits` | No fixed tier allowance; `models: ['all']`, app limit 2,000, credits storage, self-serve entitlements. [apps/api/src/billing/services/tiers.ts:141-145]() [apps/api/src/billing/services/tiers.ts:171-182]() |
| `enterprise` | Sales-assigned tier; the excerpt shows its `name` and `displayName`, and documents that enterprise unlocks identity and governance surfaces. [apps/api/src/billing/services/tiers.ts:121-139]() [apps/api/src/billing/services/tiers.ts:184-189]() |

Sources: [apps/api/src/billing/services/tiers.ts:119-189]()

### Account-state construction

`buildMinimalAccountState(accountId)` reads the credit-account row once for the request. If the row is absent and internal billing is enabled, it initializes a free-tier account and reads the row again. It then derives the canonical tier and, for the `credits` tier, the chosen monthly amount. [apps/api/src/billing/services/account-state.ts:35-60]()

The function starts `resolveAccountBilling` using the already-fetched row, then runs the independent account-state reads concurrently. These include the credit summary, platform-admin status, resolved entitlements, auto-top-up settings, current-period usage when a credit row exists, and enterprise contract state. The visible response assembly derives cancellation flags, subscription identifiers, billing snapshot/state, and credit fields including `can_run` and lifetime totals. [apps/api/src/billing/services/account-state.ts:61-83]() [apps/api/src/billing/services/account-state.ts:85-133]()

`getCreditSummary` maps the credit-account row into `total`, `daily`, `monthly`, and `extra` balances. For a missing row it returns zeroes; for an existing row it converts the corresponding balance fields to numbers. [apps/api/src/billing/services/credits.ts:3-18]()

Sources: [apps/api/src/billing/services/account-state.ts:35-133]() [apps/api/src/billing/services/credits.ts:3-18]()

## Compute metering

### Metering rules

Compute metering is based on the sandbox's reserved CPU, memory, and disk specification multiplied by active wall-clock duration. The service comments state that stopped or hibernated sandboxes do not accrue charges in v1. Compute cost is calculated from the provider rate card; the shown calculation adds CPU, memory, and disk costs and returns zero for non-positive durations. [apps/api/src/billing/services/compute-metering.ts:2-7]() [apps/api/src/billing/services/compute-metering.ts:88-103]()

`startComputeSession` is called when a sandbox becomes active. If charging is enabled, it first checks for a credit-account row; without one, it returns `null`. It reuses an existing open compute row when present. Otherwise it inserts a row with the account, sandbox, optional session and actor IDs, provider, resource specification, timestamps, metadata, workload type, and optional app-runtime ID. A unique-violation catch handles a concurrent insert by retrieving the already-open row. [apps/api/src/billing/services/compute-metering.ts:105-123]() [apps/api/src/billing/services/compute-metering.ts:125-157]()

The service comments describe a five-minute partial-billing interval and a maintenance tick named `tickRunningComputeCharges`. The supplied implementation excerpt does not include that function's body, so its detailed settlement and reconciliation behavior cannot be established here. [apps/api/src/billing/services/compute-metering.ts:19-21]() [apps/api/src/billing/services/compute-metering.ts:60-67]()

**Diagram: Compute-session lifecycle described by the metering service**

```mermaid
stateDiagram-v2
  [*] --> Active: "startComputeSession"
  Active --> Active: "tickRunningComputeCharges partial billing"
  Active --> Stopped: "pauseComputeSession on stop or hibernate"
  Stopped --> Active: "reopenComputeForSandbox"
  Active --> Ended: "endComputeSession on removal"
  Ended --> [*]
```

Sources: [apps/api/src/billing/services/compute-metering.ts:9-21]() [apps/api/src/billing/services/compute-metering.ts:60-67]()

### Compute cost and row creation

`calculateComputeCost(spec, durationSeconds, provider)` obtains the rate card with `getProviderComputeRateCard(provider)`, then computes resource costs as:

| Resource | Cost component |
|---|---|
| CPU | `spec.cpuCores × rate.cpuPerCoreSecond × durationSeconds`. [apps/api/src/billing/services/compute-metering.ts:92-102]() |
| Memory | `spec.memoryGb × rate.memoryPerGbSecond × durationSeconds`. [apps/api/src/billing/services/compute-metering.ts:92-102]() |
| Disk | `spec.diskGb × rate.diskPerGbSecond × durationSeconds`. [apps/api/src/billing/services/compute-metering.ts:92-102]() |

The displayed calculation does not include a GPU term, although `startComputeSession` persists `gpuCount` (defaulting to zero) on the compute-session row. [apps/api/src/billing/services/compute-metering.ts:92-103]() [apps/api/src/billing/services/compute-metering.ts:133-148]()

Sources: [apps/api/src/billing/services/compute-metering.ts:88-103]() [apps/api/src/billing/services/compute-metering.ts:133-148]()

## Subscriptions and Stripe

### Customer mapping and plan changes

`resolveLiveStripeCustomerId(accountId)` looks up the account's stored Stripe customer mapping and retrieves the customer from the current Stripe account. If Stripe reports that the customer does not exist, the function deletes the stale mapping and returns `null`; other errors are rethrown. `getOrCreateStripeCustomer` reuses a live customer or creates a Stripe customer with `account_id` metadata and upserts the customer mapping. [apps/api/src/billing/services/subscriptions.ts:22-56]() [apps/api/src/billing/services/subscriptions.ts:58-79]()

`setPlan` resolves the credits price and computes Stripe quantity as `monthlyUsd * 100`. With no live paid credits subscription, it creates a hosted Stripe Checkout session in subscription mode, including account and plan metadata. The documented plan-change behavior distinguishes initial checkout, increases to the amount in effect, scheduled reductions, and replacement of a legacy-price subscription; the supplied excerpt shows the setup path and the beginning of `setPlan`, but not the rest of its implementation. [apps/api/src/billing/services/subscriptions.ts:114-165]()

Sources: [apps/api/src/billing/services/subscriptions.ts:22-79]() [apps/api/src/billing/services/subscriptions.ts:81-91]() [apps/api/src/billing/services/subscriptions.ts:114-165]()

### Stripe checkout webhook and credit purchase

`handleCheckoutCompleted(session)` requires `session.metadata.account_id`. For `mode === 'payment'`, it delegates to `handleCreditPurchase`. For `mode === 'subscription'`, it retrieves the live Stripe subscription before acquiring the per-account lock, then calls `handleSubscriptionCheckout` inside `withAccountLock`. [apps/api/src/billing/services/webhooks.ts:25-49]()

`handleCreditPurchase` ignores non-positive totals and defers granting when the checkout session's `payment_status` is not `paid`. For a paid session, it calls `wallet.grant` with `kind: 'purchase'`, a non-expiring grant, and a key based on the checkout session ID; it then grants any top-up bonus, marks the purchase completed, and emits a deduplicated product event when the wallet grant was not replayed. [apps/api/src/billing/services/webhooks.ts:69-102]()

`markCreditPurchase` first attempts to update the purchase using a UUID `purchase_id` from session metadata. If that identifier is absent or invalid, it looks up the purchase by payment-intent ID and updates it if found. [apps/api/src/billing/services/webhooks.ts:51-67]()

**Diagram: Checkout event handling**

```mermaid
sequenceDiagram
  participant Stripe as "Stripe"
  participant Handler as "handleCheckoutCompleted"
  participant Lock as "withAccountLock"
  participant Purchase as "handleCreditPurchase"
  participant Wallet as "wallet.grant"
  Stripe->>Handler: "checkout.session.completed"
  Handler->>Handler: "Read account_id and mode"
  alt "mode is payment"
    Handler->>Purchase: "handleCreditPurchase"
    Purchase->>Purchase: "Require paid status and positive total"
    Purchase->>Wallet: "Grant non-expiring purchase credits"
    Purchase->>Purchase: "Grant top-up bonus and mark completed"
  else "mode is subscription"
    Handler->>Stripe: "Retrieve subscription before lock"
    Handler->>Lock: "withAccountLock(accountId)"
    Lock->>Handler: "handleSubscriptionCheckout"
  end
```

Sources: [apps/api/src/billing/services/webhooks.ts:25-49]() [apps/api/src/billing/services/webhooks.ts:51-102]()

## Billing API boundaries

`billing/index.ts` mounts the billing route modules, including account state, credits, payments, subscriptions, and webhooks. Webhooks are mounted at both `/webhooks` and the singular `/webhook` alias. [apps/api/src/billing/index.ts:8-23]()

The billing middleware exempts webhook and cron paths from Supabase authentication; those endpoints verify their own signature or internal bearer. Account state is mounted before the billing-enabled gate and remains available when billing is disabled. Subscription, payment, and credit routes are behind that gate and return 404 with `billing_disabled: true` when internal billing is off. [apps/api/src/billing/index.ts:25-59]()

Account deletion is mounted separately at `/v1/account/*`, uses Supabase authentication, and is explicitly not behind the billing gate. The shown comments state that billing-related deletion steps have nothing to do when billing is disabled. [apps/api/src/billing/index.ts:62-66]()

| Endpoint group | Authentication and billing behavior shown |
|---|---|
| Webhooks | No Supabase authentication in the billing middleware; handlers verify signatures internally. [apps/api/src/billing/index.ts:20-38]() |
| Account state | Supabase-authenticated except for the path-level exemption behavior; mounted outside the billing-enabled gate. [apps/api/src/billing/index.ts:25-42]() |
| Subscriptions, payments, credits | Require internal billing to be enabled. [apps/api/src/billing/index.ts:43-59]() |
| Account deletion | Supabase-authenticated and available regardless of the billing gate. [apps/api/src/billing/index.ts:62-66]() |
| Cron endpoints | Exempted from Supabase auth and protected by the internal service key. [apps/api/src/billing/index.ts:25-31]() [apps/api/src/billing/index.ts:68-73]() |

Sources: [apps/api/src/billing/index.ts:8-73]()

## Account deletion

### Request and credential revocation

`requestAccountDeletion(accountId, userId, reason?)` first checks for an active deletion request and raises a `BillingError` if one already exists. It schedules deletion 14 days ahead, then opens a database transaction that creates the request and calls `revokeAccountCredentials`. For a personal account where `accountId === userId`, the transaction also deletes the user's existing `auth.sessions`; the comments clarify that the identity remains usable for a fresh sign-in during the grace period. A uniqueness conflict is translated to the same active-request error. [apps/api/src/billing/services/account-deletion.ts:41-43]() [apps/api/src/billing/services/account-deletion.ts:99-129]()

`revokeAccountCredentials` revokes active account tokens, Kortix API keys, gateway API keys, OAuth access and refresh tokens, and SCIM tokens; it deletes OAuth authorization codes and disables active service accounts. The function supports a `workspace` scope that narrows some revocation operations to workspace-bound credentials; the default `account` scope is used by `requestAccountDeletion`. [apps/api/src/billing/services/account-deletion.ts:45-63]() [apps/api/src/billing/services/account-deletion.ts:65-97]() [apps/api/src/billing/services/account-deletion.ts:112-115]()

On success, the request returns the deletion request ID, scheduled timestamp, `can_cancel: true`, and the 14-day grace period. The supplied excerpt does not show the cancellation or final-erasure implementations, so those steps are not detailed here. [apps/api/src/billing/services/account-deletion.ts:131-138]() [apps/api/src/billing/services/account-deletion.ts:25-36]()

**Diagram: Account-deletion request transaction**

```mermaid
sequenceDiagram
  participant Caller as "requestAccountDeletion"
  participant Repository as "getActiveDeletionRequest"
  participant Transaction as "withDbTransaction"
  participant Create as "createDeletionRequest"
  participant Revoke as "revokeAccountCredentials"
  participant Auth as "auth.sessions"
  Caller->>Repository: "Check active deletion request"
  alt "Active request exists"
    Repository-->>Caller: "BillingError"
  else "No active request"
    Caller->>Transaction: "Open transaction"
    Transaction->>Create: "Create request scheduled 14 days ahead"
    Transaction->>Revoke: "Revoke account credentials"
    opt "Personal account"
      Transaction->>Auth: "Delete existing auth sessions"
    end
    Transaction-->>Caller: "Return request and cancellation window"
  end
```

Sources: [apps/api/src/billing/services/account-deletion.ts:41-43]() [apps/api/src/billing/services/account-deletion.ts:99-138]()

## Implementation notes and boundaries

- `buildMinimalAccountState` deliberately reads the live credit-account balance for each request rather than caching it across requests, because the endpoint participates in real spending decisions. [apps/api/src/billing/services/account-state.ts:35-42]()
- `KORTIX_BILLING_INTERNAL_ENABLED` gates free-tier account initialization, wallet charging behavior in the shown compute-session start path, and subscription/payment/credit API access. Compute metering itself is described as observable in every environment, though the complete settlement implementation is not included in the supplied excerpt. [apps/api/src/billing/services/account-state.ts:42-50]() [apps/api/src/billing/services/compute-metering.ts:105-123]() [apps/api/src/billing/index.ts:43-55]()
- The shown Stripe purchase grant is idempotency-keyed by checkout session ID, and the handler checks the wallet result's `replayed` flag before emitting the product event. [apps/api/src/billing/services/webhooks.ts:80-101]()
- This page does not infer unshown route schemas, database definitions, webhook event coverage beyond the displayed handlers, or the remainder of account deletion and compute settlement. [apps/api/src/billing/routes/account-state.ts:1-1]() 

Sources: [apps/api/src/billing/services/account-state.ts:35-50]() [apps/api/src/billing/services/compute-metering.ts:105-123]() [apps/api/src/billing/index.ts:43-55]() [apps/api/src/billing/services/webhooks.ts:80-101]()

---

# Page: Chat Channels (Slack, Teams, Email)

# Chat Channels (Slack, Teams, Email)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/scripts/gen-slack-manifest.ts](apps/api/scripts/gen-slack-manifest.ts)
- [apps/api/src/__tests__/integration-slack-inbound-dedup.test.ts](apps/api/src/__tests__/integration-slack-inbound-dedup.test.ts)
- [apps/api/src/__tests__/integration-slack-pending-persistence.test.ts](apps/api/src/__tests__/integration-slack-pending-persistence.test.ts)
- [apps/api/src/__tests__/integration-slack-question-answer.test.ts](apps/api/src/__tests__/integration-slack-question-answer.test.ts)
- [apps/api/src/__tests__/integration-teams-question-answer.test.ts](apps/api/src/__tests__/integration-teams-question-answer.test.ts)
- [apps/api/src/__tests__/unit-account-id-param.test.ts](apps/api/src/__tests__/unit-account-id-param.test.ts)
- [apps/api/src/__tests__/unit-channel-vision-model.test.ts](apps/api/src/__tests__/unit-channel-vision-model.test.ts)
- [apps/api/src/__tests__/unit-review-cards.test.ts](apps/api/src/__tests__/unit-review-cards.test.ts)
- [apps/api/src/__tests__/unit-slack-bot-mentions.test.ts](apps/api/src/__tests__/unit-slack-bot-mentions.test.ts)
- [apps/api/src/__tests__/unit-slack-classify-event.test.ts](apps/api/src/__tests__/unit-slack-classify-event.test.ts)
- [apps/api/src/__tests__/unit-slack-commands.test.ts](apps/api/src/__tests__/unit-slack-commands.test.ts)
- [apps/api/src/__tests__/unit-slack-dispatch-session.test.ts](apps/api/src/__tests__/unit-slack-dispatch-session.test.ts)
- [apps/api/src/__tests__/unit-slack-install-store.test.ts](apps/api/src/__tests__/unit-slack-install-store.test.ts)
- [apps/api/src/__tests__/unit-slack-manifest.test.ts](apps/api/src/__tests__/unit-slack-manifest.test.ts)
- [apps/api/src/__tests__/unit-slack-questions.test.ts](apps/api/src/__tests__/unit-slack-questions.test.ts)
- [apps/api/src/__tests__/unit-slack-session-selection.test.ts](apps/api/src/__tests__/unit-slack-session-selection.test.ts)
- [apps/api/src/__tests__/unit-slack-turn-finalize.test.ts](apps/api/src/__tests__/unit-slack-turn-finalize.test.ts)
- [apps/api/src/__tests__/unit-slack-turn.test.ts](apps/api/src/__tests__/unit-slack-turn.test.ts)
- [apps/api/src/__tests__/unit-slack-webhook-url-verification.test.ts](apps/api/src/__tests__/unit-slack-webhook-url-verification.test.ts)
- [apps/api/src/__tests__/unit-teams-api-direct.test.ts](apps/api/src/__tests__/unit-teams-api-direct.test.ts)
- [apps/api/src/__tests__/unit-teams-cards.test.ts](apps/api/src/__tests__/unit-teams-cards.test.ts)
- [apps/api/src/__tests__/unit-teams-catalog-publish.test.ts](apps/api/src/__tests__/unit-teams-catalog-publish.test.ts)
- [apps/api/src/__tests__/unit-teams-commands.test.ts](apps/api/src/__tests__/unit-teams-commands.test.ts)
- [apps/api/src/__tests__/unit-teams-file-proxy.test.ts](apps/api/src/__tests__/unit-teams-file-proxy.test.ts)
- [apps/api/src/__tests__/unit-teams-fresh-start.test.ts](apps/api/src/__tests__/unit-teams-fresh-start.test.ts)
- [apps/api/src/__tests__/unit-teams-install-publish-state.test.ts](apps/api/src/__tests__/unit-teams-install-publish-state.test.ts)
- [apps/api/src/__tests__/unit-teams-install-store.test.ts](apps/api/src/__tests__/unit-teams-install-store.test.ts)
- [apps/api/src/__tests__/unit-teams-login-card.test.ts](apps/api/src/__tests__/unit-teams-login-card.test.ts)
- [apps/api/src/__tests__/unit-teams-manifest.test.ts](apps/api/src/__tests__/unit-teams-manifest.test.ts)
- [apps/api/src/__tests__/unit-teams-mentions.test.ts](apps/api/src/__tests__/unit-teams-mentions.test.ts)
- [apps/api/src/__tests__/unit-teams-oauth.test.ts](apps/api/src/__tests__/unit-teams-oauth.test.ts)
- [apps/api/src/__tests__/unit-teams-post-question.test.ts](apps/api/src/__tests__/unit-teams-post-question.test.ts)
- [apps/api/src/__tests__/unit-teams-question-card.test.ts](apps/api/src/__tests__/unit-teams-question-card.test.ts)
- [apps/api/src/__tests__/unit-teams-review-authz.test.ts](apps/api/src/__tests__/unit-teams-review-authz.test.ts)
- [apps/api/src/__tests__/unit-teams-review-post.test.ts](apps/api/src/__tests__/unit-teams-review-post.test.ts)
- [apps/api/src/__tests__/unit-teams-routes.test.ts](apps/api/src/__tests__/unit-teams-routes.test.ts)
- [apps/api/src/__tests__/unit-teams-session.test.ts](apps/api/src/__tests__/unit-teams-session.test.ts)
- [apps/api/src/__tests__/unit-teams-settings-authz.test.ts](apps/api/src/__tests__/unit-teams-settings-authz.test.ts)
- [apps/api/src/__tests__/unit-teams-turn.test.ts](apps/api/src/__tests__/unit-teams-turn.test.ts)
- [apps/api/src/channels/core/download.ts](apps/api/src/channels/core/download.ts)
- [apps/api/src/channels/core/question-press.integration.test.ts](apps/api/src/channels/core/question-press.integration.test.ts)
- [apps/api/src/channels/index.ts](apps/api/src/channels/index.ts)
- [apps/api/src/channels/install-store.ts](apps/api/src/channels/install-store.ts)
- [apps/api/src/channels/slack-api.ts](apps/api/src/channels/slack-api.ts)
- [apps/api/src/channels/slack-app-manifest.json](apps/api/src/channels/slack-app-manifest.json)
- [apps/api/src/channels/slack-app-manifest.prod.json](apps/api/src/channels/slack-app-manifest.prod.json)
- [apps/api/src/channels/slack-manifest.ts](apps/api/src/channels/slack-manifest.ts)
- [apps/api/src/channels/slack-webhook.ts](apps/api/src/channels/slack-webhook.ts)
- [apps/api/src/channels/slack/__tests__/commands-identity-on.test.ts](apps/api/src/channels/slack/__tests__/commands-identity-on.test.ts)
- [apps/api/src/channels/slack/__tests__/commands-panel.test.ts](apps/api/src/channels/slack/__tests__/commands-panel.test.ts)
- [apps/api/src/channels/slack/__tests__/identity.test.ts](apps/api/src/channels/slack/__tests__/identity.test.ts)
- [apps/api/src/channels/slack/auth-resume.ts](apps/api/src/channels/slack/auth-resume.ts)
- [apps/api/src/channels/slack/commands.ts](apps/api/src/channels/slack/commands.ts)
- [apps/api/src/channels/slack/dedup.integration.test.ts](apps/api/src/channels/slack/dedup.integration.test.ts)
- [apps/api/src/channels/slack/dedup.ts](apps/api/src/channels/slack/dedup.ts)
- [apps/api/src/channels/slack/dispatch.ts](apps/api/src/channels/slack/dispatch.ts)
- [apps/api/src/channels/slack/inbound.ts](apps/api/src/channels/slack/inbound.ts)
- [apps/api/src/channels/slack/interactivity.ts](apps/api/src/channels/slack/interactivity.ts)
- [apps/api/src/channels/slack/questions.ts](apps/api/src/channels/slack/questions.ts)
- [apps/api/src/channels/slack/review-cards.ts](apps/api/src/channels/slack/review-cards.ts)
- [apps/api/src/channels/slack/review.ts](apps/api/src/channels/slack/review.ts)
- [apps/api/src/channels/slack/routes.ts](apps/api/src/channels/slack/routes.ts)
- [apps/api/src/channels/slack/session.ts](apps/api/src/channels/slack/session.ts)
- [apps/api/src/channels/slack/stop.ts](apps/api/src/channels/slack/stop.ts)
- [apps/api/src/channels/slack/turn.ts](apps/api/src/channels/slack/turn.ts)
- [apps/api/src/channels/slack/types.ts](apps/api/src/channels/slack/types.ts)
- [apps/api/src/channels/teams-api.ts](apps/api/src/channels/teams-api.ts)
- [apps/api/src/channels/teams-app-manifest.json](apps/api/src/channels/teams-app-manifest.json)
- [apps/api/src/channels/teams-auth.ts](apps/api/src/channels/teams-auth.ts)
- [apps/api/src/channels/teams-manifest.ts](apps/api/src/channels/teams-manifest.ts)
- [apps/api/src/channels/teams-mode.ts](apps/api/src/channels/teams-mode.ts)
- [apps/api/src/channels/teams-oauth.ts](apps/api/src/channels/teams-oauth.ts)
- [apps/api/src/channels/teams/binding.ts](apps/api/src/channels/teams/binding.ts)
- [apps/api/src/channels/teams/cards.ts](apps/api/src/channels/teams/cards.ts)
- [apps/api/src/channels/teams/catalog.ts](apps/api/src/channels/teams/catalog.ts)
- [apps/api/src/channels/teams/commands.ts](apps/api/src/channels/teams/commands.ts)
- [apps/api/src/channels/teams/dispatch.ts](apps/api/src/channels/teams/dispatch.ts)
- [apps/api/src/channels/teams/file-proxy.ts](apps/api/src/channels/teams/file-proxy.ts)
- [apps/api/src/channels/teams/fresh-start.ts](apps/api/src/channels/teams/fresh-start.ts)
- [apps/api/src/channels/teams/identity.ts](apps/api/src/channels/teams/identity.ts)
- [apps/api/src/channels/teams/interactivity.ts](apps/api/src/channels/teams/interactivity.ts)
- [apps/api/src/channels/teams/invoke-response.ts](apps/api/src/channels/teams/invoke-response.ts)
- [apps/api/src/channels/teams/login-card.ts](apps/api/src/channels/teams/login-card.ts)
- [apps/api/src/channels/teams/question-press.ts](apps/api/src/channels/teams/question-press.ts)
- [apps/api/src/channels/teams/questions.ts](apps/api/src/channels/teams/questions.ts)
- [apps/api/src/channels/teams/review.ts](apps/api/src/channels/teams/review.ts)
- [apps/api/src/channels/teams/routes.ts](apps/api/src/channels/teams/routes.ts)
- [apps/api/src/channels/teams/session.ts](apps/api/src/channels/teams/session.ts)
- [apps/api/src/channels/teams/stop.ts](apps/api/src/channels/teams/stop.ts)
- [apps/api/src/channels/teams/turn.ts](apps/api/src/channels/teams/turn.ts)
- [apps/api/src/channels/teams/types.ts](apps/api/src/channels/teams/types.ts)
- [apps/api/src/channels/teams/util.ts](apps/api/src/channels/teams/util.ts)
- [apps/api/src/channels/telegram/webhook.integration.test.ts](apps/api/src/channels/telegram/webhook.integration.test.ts)
- [apps/api/src/channels/vision-model.ts](apps/api/src/channels/vision-model.ts)
- [apps/api/src/channels/webhook-work.settlement.integration.test.ts](apps/api/src/channels/webhook-work.settlement.integration.test.ts)
- [apps/api/src/channels/webhook-work.test.ts](apps/api/src/channels/webhook-work.test.ts)
- [apps/api/src/channels/webhook-work.ts](apps/api/src/channels/webhook-work.ts)
- [apps/api/src/integrations/event-inbox.ts](apps/api/src/integrations/event-inbox.ts)
- [apps/api/src/projects/secret-consumer-access.test.ts](apps/api/src/projects/secret-consumer-access.test.ts)
- [apps/api/src/projects/session-lifecycle/__tests__/create-session-drain-error.test.ts](apps/api/src/projects/session-lifecycle/__tests__/create-session-drain-error.test.ts)
- [apps/sandbox/slack-cli/channels/teams.ts](apps/sandbox/slack-cli/channels/teams.ts)

</details>



This page details the implementation of conversational chat channels (Slack, Teams, and Email) within the CompanyOS API service (`apps/api/src/channels/`). It covers channel installation and linking, inbound event dispatch, card rendering, interactivity, streaming turns, and cross-channel session binding.

---

## 1. Channel Installs & Workspace Linking

Chat channels connect external enterprise platforms (Slack workspaces, Microsoft Teams tenants, inbound email inboxes) to specific projects or workspaces within CompanyOS. The installation store and linking infrastructure manage credentials, encrypted secrets, and lifecycle unlinking.

- **Shared Secret Plumbing**: Platform modules handle their own install rows and tokens, while `apps/api/src/channels/install-store.ts` coordinates shared project secret upserts, reads, and deletions (`apps/api/src/channels/install-store.ts:1-30`()).
- **Project Releases**: When a project is deleted, `releaseProjectChannels()` cleans up Telegram bots, Discord installs, Slack/Teams channel bindings, and integration secrets (`apps/api/src/channels/install-store.ts:32-47`()).
- **Workspace-to-Project Mapping**: Slack workspaces map to a single linked Kortix project via `linkedSlackProject()` and `holdsSlackWorkspace()` (`apps/api/src/channels/slack/dispatch.ts:63-72`()).

```mermaid
graph TD
  sub5["InstallStoreCode"]
  sub5 --> node1["releaseProjectChannels"]
  sub5 --> node2["upsertSecret"]
  sub5 --> node3["readSecret"]
  node1 --> node4["chatChannelBindings"]
  node2 --> node5["projectSecrets"]
  node3 --> node6["getProjectSecretValueForConsumer"]
```
*Sources: `apps/api/src/channels/install-store.ts:1-140`()*

---

## 2. Inbound Message Dispatch & Routing

When an event or message arrives from Slack or Microsoft Teams, it passes through webhook routers and classification logic before being dispatched to the appropriate agent session.

- **Event Classification**: Slack events (messages, app mentions, reactions) are classified using `classifyEvent()` in `apps/api/src/channels/slack/dispatch.ts:147-171`(). DMs containing slash commands are intercepted by `maybeHandleDmCommand()` to bypass Slack's assistant pane limitations (`apps/api/src/channels/slack/dispatch.ts:96-145`()).
- **Thread Session Creation & Joining**: Incoming messages check if a session is already bound to the conversation/thread (`hasConversationSession()` in `apps/api/src/channels/teams/session.ts:141-147`()). If no thread session exists, `createOrJoinThreadSession()` (Slack) or `createOrJoinTeamsConversationSession()` provisions a sandbox and initializes a turn (`apps/api/src/channels/slack/session.ts:147-182`()).
- **Deduplication**: Inbound webhooks use idempotency keys and deduplication tables (`chatEventDedup`) to prevent duplicate processing of retried payloads (`apps/api/src/channels/slack/dedup.ts`()).

```mermaid
graph TD
  sub6["WebhookDispatchFlow"]
  sub6 --> node1["slackWebhookRouter"]
  sub6 --> node2["classifyEvent"]
  node2 --> node3["maybeHandleDmCommand"]
  node2 --> node4["createOrJoinThreadSession"]
  node4 --> node5["startTurn"]
  node4 --> node6["deliverSlackFollowUpToSession"]
```
*Sources: `apps/api/src/channels/slack/dispatch.ts:63-171`(), `apps/api/src/channels/slack/session.ts:147-182`()*

---

## 3. Cards, Interactivity & Streaming Turns

Real-time progress and interactive UI elements are rendered using Slack Block Kit or Microsoft Teams Adaptive Cards (`apps/api/src/channels/teams/cards.ts`).

- **Adaptive Card Budgeting**: Teams enforces strict message size limits (~28 KB). `fitBodyToCard()` dynamically clips long answers and plan trees to stay within `TEAMS_CARD_BUDGET_BYTES` (24,000 bytes), appending truncation markers when necessary (`apps/api/src/channels/teams/cards.ts:78-155`()).
- **Interactivity Handlers**: Adaptive card actions (such as approvals, model changes, agent switches, and stops) are processed by `handleAdaptiveCardAction()` in `apps/api/src/channels/teams/interactivity.ts:53-92`().
- **Turn Streams & Concurrency**: Active agent runs are tracked via `chatTurnStreams`. Functions like `loadTurn()`, `saveTurn()`, and atomic `claimFinalize()` manage turn state and prevent race conditions between the agent answer relay, idle timeouts, and stale-turn garbage collection sweeps (`apps/api/src/channels/slack/turn.ts:73-128`(), `apps/api/src/channels/teams/turn.ts:60-112`()).

```mermaid
graph TD
  sub7["TurnStreamingAndInteractivity"]
  sub7 --> node1["handleAdaptiveCardAction"]
  sub7 --> node2["loadTurn"]
  sub7 --> node3["saveTurn"]
  sub7 --> node4["claimFinalize"]
  node1 --> node5["stopTeamsTurn"]
  node1 --> node6["applyTeamsModelChoice"]
  node2 --> node7["chatTurnStreams"]
```
*Sources: `apps/api/src/channels/teams/cards.ts:78-155`(), `apps/api/src/channels/teams/interactivity.ts:53-92`(), `apps/api/src/channels/slack/turn.ts:73-128`()*

---

## 4. Session Binding Across Channels

To prevent conversation fragmentation, CompanyOS maintains a strict 1:1 mapping between external platform communication threads and backend project sessions.

- **Permanent Thread Mapping**: A known chat thread (e.g., Slack thread timestamp or Teams conversation ID) maps permanently to exactly one session recorded in the `chatThreads` table (`apps/api/src/channels/core/threads.ts`). 
- **Follow-Up Routing**: Subsequent messages in an existing thread call `deliverSlackFollowUpToSession()` or `deliverTeamsFollowUpToSession()`, routing messages directly into the bound session through the queue without spawning duplicate sandboxes (`apps/api/src/channels/slack/session.ts:64-80`(), `apps/api/src/channels/teams/session.ts:153-170`()).
- **Fresh Starts & Resets**: Commands like `/kortix new` or `/kortix reset` allow users to unbind the current thread and start a fresh session while preserving the history of the previous session in the web UI (`apps/api/src/channels/teams/commands.ts:134-160`()).

```mermaid
graph TD
  sub8["SessionBindingArchitecture"]
  sub8 --> node1["findChatThread"]
  sub8 --> node2["chatThreads"]
  sub8 --> node3["projectSessions"]
  sub1 --> node4["deliverSlackFollowUpToSession"]
  sub1 --> node5["deliverTeamsFollowUpToSession"]
  node1 --> node2
  node2 --> node3
```
*Sources: `apps/api/src/channels/slack/session.ts:64-80`(), `apps/api/src/channels/teams/session.ts:141-170`()*

---

# Page: Marketplace, Agents Config & Platform Admin

# Marketplace, Agents Config & Platform Admin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/eslint-suppressions.json](apps/api/eslint-suppressions.json)
- [apps/api/src/__tests__/integration-session-board-attention.test.ts](apps/api/src/__tests__/integration-session-board-attention.test.ts)
- [apps/api/src/__tests__/unit-agent-config-v2.test.ts](apps/api/src/__tests__/unit-agent-config-v2.test.ts)
- [apps/api/src/__tests__/unit-connector-invalid-source-address.test.ts](apps/api/src/__tests__/unit-connector-invalid-source-address.test.ts)
- [apps/api/src/__tests__/unit-marketplace.test.ts](apps/api/src/__tests__/unit-marketplace.test.ts)
- [apps/api/src/__tests__/unit-secret-grant-route.test.ts](apps/api/src/__tests__/unit-secret-grant-route.test.ts)
- [apps/api/src/marketplace/catalog.test.ts](apps/api/src/marketplace/catalog.test.ts)
- [apps/api/src/marketplace/catalog.ts](apps/api/src/marketplace/catalog.ts)
- [apps/api/src/marketplace/index.ts](apps/api/src/marketplace/index.ts)
- [apps/api/src/platform/index.ts](apps/api/src/platform/index.ts)
- [apps/api/src/platform/routes/github-app-instance-gate.test.ts](apps/api/src/platform/routes/github-app-instance-gate.test.ts)
- [apps/api/src/platform/routes/review-channel-isolation.test.ts](apps/api/src/platform/routes/review-channel-isolation.test.ts)
- [apps/api/src/platform/routes/version-token.test.ts](apps/api/src/platform/routes/version-token.test.ts)
- [apps/api/src/platform/routes/version.test.ts](apps/api/src/platform/routes/version.test.ts)
- [apps/api/src/platform/routes/version.ts](apps/api/src/platform/routes/version.ts)
- [apps/api/src/platform/services/boot-timeline-store.ts](apps/api/src/platform/services/boot-timeline-store.ts)
- [apps/api/src/platform/services/github-app-identity.ts](apps/api/src/platform/services/github-app-identity.ts)
- [apps/api/src/platform/services/instance-git-config.test.ts](apps/api/src/platform/services/instance-git-config.test.ts)
- [apps/api/src/platform/services/managed-git-backend.ts](apps/api/src/platform/services/managed-git-backend.ts)
- [apps/api/src/platform/services/platform-setting-cache.ts](apps/api/src/platform/services/platform-setting-cache.ts)
- [apps/api/src/platform/services/provider-events.ts](apps/api/src/platform/services/provider-events.ts)
- [apps/api/src/platform/services/sandbox-init-state.ts](apps/api/src/platform/services/sandbox-init-state.ts)
- [apps/api/src/platform/services/sandbox-provisioning-error.test.ts](apps/api/src/platform/services/sandbox-provisioning-error.test.ts)
- [apps/api/src/platform/services/sandbox-provisioning-error.ts](apps/api/src/platform/services/sandbox-provisioning-error.ts)
- [apps/api/src/projects/git/manifest-imports.integration.test.ts](apps/api/src/projects/git/manifest-imports.integration.test.ts)
- [apps/api/src/projects/lib/agent-config-v2.test.ts](apps/api/src/projects/lib/agent-config-v2.test.ts)
- [apps/api/src/projects/lib/agent-config-v2.ts](apps/api/src/projects/lib/agent-config-v2.ts)
- [apps/api/src/projects/lib/project-git-row.ts](apps/api/src/projects/lib/project-git-row.ts)
- [apps/api/src/projects/lib/session-ask-sessions.ts](apps/api/src/projects/lib/session-ask-sessions.ts)
- [apps/api/src/projects/lib/session-asks.ts](apps/api/src/projects/lib/session-asks.ts)
- [apps/api/src/projects/lib/session-attachments.test.ts](apps/api/src/projects/lib/session-attachments.test.ts)
- [apps/api/src/projects/lib/session-attachments.ts](apps/api/src/projects/lib/session-attachments.ts)
- [apps/api/src/projects/lib/session-board.ts](apps/api/src/projects/lib/session-board.ts)
- [apps/api/src/projects/lib/session-branch-labels.test.ts](apps/api/src/projects/lib/session-branch-labels.test.ts)
- [apps/api/src/projects/lib/session-message-authors.ts](apps/api/src/projects/lib/session-message-authors.ts)
- [apps/api/src/projects/lib/session-secret-context.ts](apps/api/src/projects/lib/session-secret-context.ts)
- [apps/api/src/projects/lib/session-secret-reach.ts](apps/api/src/projects/lib/session-secret-reach.ts)
- [apps/api/src/projects/lib/session-title-placeholder.test.ts](apps/api/src/projects/lib/session-title-placeholder.test.ts)
- [apps/api/src/projects/lib/session-title-placeholder.ts](apps/api/src/projects/lib/session-title-placeholder.ts)
- [apps/api/src/projects/lib/session-usage.ts](apps/api/src/projects/lib/session-usage.ts)
- [apps/api/src/projects/routes/agent-config.ts](apps/api/src/projects/routes/agent-config.ts)
- [apps/api/src/projects/routes/agent-scope.ts](apps/api/src/projects/routes/agent-scope.ts)
- [apps/api/src/projects/routes/marketplace-install-prompts.test.ts](apps/api/src/projects/routes/marketplace-install-prompts.test.ts)
- [apps/api/src/projects/routes/marketplace-install-prompts.ts](apps/api/src/projects/routes/marketplace-install-prompts.ts)
- [apps/api/src/projects/seed-files.test.ts](apps/api/src/projects/seed-files.test.ts)
- [apps/api/src/secrets/network-boundary.test.ts](apps/api/src/secrets/network-boundary.test.ts)
- [apps/api/src/secrets/network-boundary.ts](apps/api/src/secrets/network-boundary.ts)
- [apps/api/src/secrets/strategy.test.ts](apps/api/src/secrets/strategy.test.ts)
- [apps/api/src/secrets/strategy.ts](apps/api/src/secrets/strategy.ts)
- [apps/web/src/features/marketplace/marketplace-setup-prompt.ts](apps/web/src/features/marketplace/marketplace-setup-prompt.ts)
- [packages/manifest-schema/package.json](packages/manifest-schema/package.json)
- [packages/manifest-schema/src/__tests__/imports.test.ts](packages/manifest-schema/src/__tests__/imports.test.ts)
- [packages/manifest-schema/src/__tests__/policy-sets.test.ts](packages/manifest-schema/src/__tests__/policy-sets.test.ts)
- [packages/manifest-schema/src/imports.ts](packages/manifest-schema/src/imports.ts)
- [packages/manifest-schema/src/policy-sets.ts](packages/manifest-schema/src/policy-sets.ts)
- [packages/registry/src/__tests__/registry.test.ts](packages/registry/src/__tests__/registry.test.ts)
- [packages/registry/src/address.ts](packages/registry/src/address.ts)
- [packages/registry/src/build.ts](packages/registry/src/build.ts)
- [packages/registry/src/fetch.ts](packages/registry/src/fetch.ts)
- [packages/registry/src/paths.ts](packages/registry/src/paths.ts)
- [packages/registry/src/skills.ts](packages/registry/src/skills.ts)
- [packages/registry/src/validate.ts](packages/registry/src/validate.ts)
- [tests/src/flows/marketplace.flow.ts](tests/src/flows/marketplace.flow.ts)

</details>



This page covers the technical architecture of Kortix CompanyOS sub-systems for the marketplace catalog registry, agent configuration v2 and scoping routes, and platform admin services including sandbox initialization state handling and version management.

---

## 1. Marketplace Catalog & Registry Service

The marketplace service operates on an "index-not-host" model [apps/api/src/marketplace/catalog.ts:1-16]. It combines a bundled offline starter catalog with dynamically fetched external registries configured via environment variables or database-backed source stores [apps/api/src/marketplace/catalog.ts:1-16, apps/api/src/marketplace/index.ts:60-64].

### Catalog Construction and Indexing
The core catalog module (`apps/api/src/marketplace/catalog.ts`) handles catalog item definitions, provenance, dependency resolution, and capability precomputation (`ItemCapabilities`) [apps/api/src/marketplace/catalog.ts:47-84, apps/api/src/marketplace/catalog.ts:163-172]. 

- **Base Catalog**: Ships the bundled starter pack, containing fundamental skills, agents, and templates from `@kortix/starter` [apps/api/src/marketplace/catalog.ts:1-10].
- **External Registries**: Ingested asynchronously via `KORTIX_MARKETPLACE_REGISTRIES` or user-added database sources, fetching items from GitHub repositories or `registry.json` endpoints [apps/api/src/marketplace/catalog.ts:1-10]. Failures gracefully fall back to the base catalog.
- **API Endpoints**: Public routes mounted at `/v1/marketplace/items` (`apps/api/src/marketplace/index.ts`) support filtering by query, type, or source, and implement token-bucket rate limiting (`marketplaceListLimiter`) alongside ETag content-addressing (`cachedCatalogJson`) to prevent cache amplification [apps/api/src/marketplace/index.ts:39-54, apps/api/src/marketplace/index.ts:80-156].

```mermaid
graph TD
    Client["Client Request (/v1/marketplace/items)"] -->|Get items with query/type/source| MarketplaceApp["marketplaceApp (apps/api/src/marketplace/index.ts)"]
    MarketplaceApp -->|Rate limit check| RateLimiter["TokenBucketRateLimiter (marketplaceListLimiter)"]
    MarketplaceApp -->|Fetch catalog items| CatalogModule["listCatalogItemsPage (apps/api/src/marketplace/catalog.ts)"]
    CatalogModule -->|Load base definitions| StarterPkg["@kortix/starter"]
    CatalogModule -->|Fetch and merge sources| ExternalSources["listSources (apps/api/src/marketplace/sources-store.ts)"]
    CatalogModule -->|Return filtered items| MarketplaceApp
    MarketplaceApp -->|Generate ETag & Cache headers| CachedJson["cachedCatalogJson"]
    CachedJson -->|HTTP Response| Client

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Marketplace Request Pipeline bridging API routes to catalog resolution modules.*

Sources: [apps/api/src/marketplace/catalog.ts:1-46](), [apps/api/src/marketplace/index.ts:1-72](), [apps/api/src/marketplace/index.ts:80-156]()

---

## 2. Agent Config v2 & Scope Governance Routes

Agent configuration and scoping map high-level governance settings in project manifests (`kortix.yaml`) down to runtime execution privileges.

### Agent Config Editor (`agent-config.ts` vs `agent-scope.ts`)
- **Agent Config v3/v2 (`apps/api/src/projects/routes/agent-config.ts`)**: Serves the dashboard agent builder surface. It manages the agent's behavior keys, prompts (`prompt` or `prompt_file`), and broad declarative blocks [apps/api/src/projects/routes/agent-config.ts:1-16]. Writes are handled atomically via `commitMultipleFilesToBranch` [apps/api/src/projects/routes/agent-config.ts:1-16].
- **Agent Scope (`apps/api/src/projects/routes/agent-scope.ts`)**: Manages the inheritance hierarchy step-by-step: binding specific secrets, connectors, and Kortix Apps to designated agents [apps/api/src/projects/routes/agent-scope.ts:1-16]. Changes are committed back to `kortix.yaml` and propagated to active container sandboxes via `propagateProjectSecretsToActiveSandboxes` [apps/api/src/projects/routes/agent-scope.ts:40-84].

### Read/Write Library (`agent-config-v2.ts`)
The pure utility module `apps/api/src/projects/lib/agent-config-v2.ts` handles parsing, validation, and normalization of agent blocks without performing I/O directly [apps/api/src/projects/lib/agent-config-v2.ts:1-15]. It normalizes legacy aliases (such as `connectors_personal` to `connectors_required`, and `kortix_cli` to `kortix_permissions`) and validates schema compliance using `@kortix/manifest-schema` [apps/api/src/projects/lib/agent-config-v2.ts:72-160].

```mermaid
graph TD
    AdminUser["Admin Dashboard (Web App)"] -->|PUT /{workspaceId}/agents/{agentName}/scope| AgentScopeRoute["registerAgentScopeRoutes (apps/api/src/projects/routes/agent-scope.ts)"]
    AdminUser -->|PUT /{workspaceId}/config| AgentConfigRoute["agent-config.ts (apps/api/src/projects/routes/agent-config.ts)"]
    AgentScopeRoute -->|Validate capabilities| AccessGate["assertProjectCapability"]
    AgentConfigRoute -->|Process block mutation| ConfigLib["applyAgentBlockV2 (apps/api/src/projects/lib/agent-config-v2.ts)"]
    ConfigLib -->|Normalize aliases & validate schema| ManifestSchema["@kortix/manifest-schema"]
    ConfigLib -->|Commit updated manifest| GitCommit["commitManifest / commitMultipleFilesToBranch"]
    GitCommit -->|Push secret changes to runtimes| SandboxSync["propagateProjectSecretsToActiveSandboxes"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Agent Configuration and Scope Mutation Pipeline.*

Sources: [apps/api/src/projects/routes/agent-config.ts:1-60](), [apps/api/src/projects/lib/agent-config-v2.ts:1-28](), [apps/api/src/projects/routes/agent-scope.ts:1-46]()

---

## 3. Platform Admin, Services & Sandbox Initialization

Platform-level administration handles runtime version tracking, sandbox initialization state machines, and fine-grained error classification for provisioning failures.

### Sandbox Initialization and Provisioning State
Provisioning sandboxes involves managing lifecycle states (`pending`, `provisioning`, `retrying`, `ready`, `failed`) and handling transient capacity errors or snapshot building delays [apps/api/src/platform/services/sandbox-init-state.ts:7-22].
- **Retry Policies (`PROVISION_RETRY_POLICY`)**: Differentiates between snapshot-building delays (up to 30 attempts with long backoffs), fleet placement capacity refusals (`CAPACITY_QUICK_RETRY_DELAYS_MS`), and generic errors (`SANDBOX_INIT_MAX_ATTEMPTS`) [apps/api/src/platform/services/sandbox-init-state.ts:56-76].
- **Error Classification (`apps/api/src/platform/services/sandbox-provisioning-error.ts`)**: Categorizes provider failures into clear operational classes like `provider-capacity`, `git-auth`, `invalid-secret-boundary-policy`, `snapshot-too-large`, and `drives-unavailable` to generate actionable messages for administrators [apps/api/src/platform/services/sandbox-provisioning-error.ts:1-22].

### Version & Changelog Feeds (`version.ts`)
The version service (`apps/api/src/platform/routes/version.ts`) queries GitHub Releases and Docker Hub image tags (`kortix/kortix-sandbox`) with built-in caching (`cachedFeed`) to prevent unauthenticated rate limit exhaustion while surfacing running versions, stable releases, and dev builds [apps/api/src/platform/routes/version.ts:7-138].

```mermaid
graph TD
    StartSignal["Session Start Request"] -->|Provision Sandbox| InitState["sandbox-init-state.ts (Provisioning)"]
    InitState -->|Provider Create Call| ProviderService["SandboxProvider (Platinum/Daytona)"]
    ProviderService -->|Refusal / Error Caught| ErrorClassifier["classifySandboxProvisioningFailure (sandbox-provisioning-error.ts)"]
    ErrorClassifier -->|Is transient capacity?| CheckRetry{"Check Retry Policy"}
    CheckRetry -->|Fleet Capacity / Transient| RetryDelay["Apply Exponential Backoff / Quick Retry"]
    RetryDelay -->|Re-attempt Init| InitState
    CheckRetry -->|Permanent Config Error| MarkFailed["Mark Sandbox Failed & Expose User Message"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 3: Sandbox Provisioning State Transitions and Error Handling Logic.*

Sources: [apps/api/src/platform/services/sandbox-init-state.ts:1-46](), [apps/api/src/platform/routes/version.ts:1-62](), [apps/api/src/platform/services/sandbox-provisioning-error.ts:1-22]()

---

# Page: LLM Gateway

# LLM Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/billing/services/billing-gate.test.ts](apps/api/src/billing/services/billing-gate.test.ts)
- [apps/api/src/billing/services/billing-gate.ts](apps/api/src/billing/services/billing-gate.ts)
- [apps/api/src/llm-gateway/admit.ts](apps/api/src/llm-gateway/admit.ts)
- [apps/api/src/llm-gateway/hooks.test.ts](apps/api/src/llm-gateway/hooks.test.ts)
- [apps/api/src/llm-gateway/hooks.ts](apps/api/src/llm-gateway/hooks.ts)
- [apps/api/src/llm-gateway/internal-routes.test.ts](apps/api/src/llm-gateway/internal-routes.test.ts)
- [apps/api/src/llm-gateway/internal-routes.ts](apps/api/src/llm-gateway/internal-routes.ts)
- [apps/api/src/llm-gateway/wire.ts](apps/api/src/llm-gateway/wire.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/config.ts](apps/kortix-sandbox-agent-server/src/harness/pi/config.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts](apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts](apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/model.ts](apps/kortix-sandbox-agent-server/src/harness/pi/model.ts)
- [apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts](apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts)
- [apps/llm-gateway/src/clients/api-client.test.ts](apps/llm-gateway/src/clients/api-client.test.ts)
- [apps/llm-gateway/src/clients/api-client.ts](apps/llm-gateway/src/clients/api-client.ts)
- [apps/llm-gateway/src/config.ts](apps/llm-gateway/src/config.ts)
- [apps/llm-gateway/src/server.test.ts](apps/llm-gateway/src/server.test.ts)
- [apps/llm-gateway/src/server.ts](apps/llm-gateway/src/server.ts)
- [packages/llm-gateway/src/create-gateway.test.ts](packages/llm-gateway/src/create-gateway.test.ts)
- [packages/llm-gateway/src/create-gateway.ts](packages/llm-gateway/src/create-gateway.ts)
- [packages/llm-gateway/src/domain/config.ts](packages/llm-gateway/src/domain/config.ts)
- [packages/llm-gateway/src/domain/hooks.ts](packages/llm-gateway/src/domain/hooks.ts)
- [packages/llm-gateway/src/domain/index.ts](packages/llm-gateway/src/domain/index.ts)
- [packages/llm-gateway/src/index.ts](packages/llm-gateway/src/index.ts)
- [packages/llm-gateway/src/pipeline/dispatch.test.ts](packages/llm-gateway/src/pipeline/dispatch.test.ts)
- [packages/llm-gateway/src/pipeline/dispatch.ts](packages/llm-gateway/src/pipeline/dispatch.ts)
- [packages/llm-gateway/src/pipeline/error-response.ts](packages/llm-gateway/src/pipeline/error-response.ts)
- [packages/llm-gateway/src/pipeline/index.ts](packages/llm-gateway/src/pipeline/index.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.test.ts](packages/llm-gateway/src/pipeline/simple-handler.test.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.ts](packages/llm-gateway/src/pipeline/simple-handler.ts)
- [packages/llm-gateway/src/pipeline/streaming.test.ts](packages/llm-gateway/src/pipeline/streaming.test.ts)
- [packages/llm-gateway/src/pipeline/streaming.ts](packages/llm-gateway/src/pipeline/streaming.ts)
- [packages/llm-gateway/src/usage/index.ts](packages/llm-gateway/src/usage/index.ts)
- [packages/ui/src/session/composer/context-ring.test.ts](packages/ui/src/session/composer/context-ring.test.ts)
- [packages/ui/src/session/composer/context-usage.ts](packages/ui/src/session/composer/context-usage.ts)
- [packages/ui/src/session/composer/token-progress.test.ts](packages/ui/src/session/composer/token-progress.test.ts)
- [packages/ui/src/session/composer/token-progress.tsx](packages/ui/src/session/composer/token-progress.tsx)
- [tests/src/flows/billing-reads.flow.ts](tests/src/flows/billing-reads.flow.ts)
- [tests/src/flows/llm-gateway.flow.ts](tests/src/flows/llm-gateway.flow.ts)
- [tests/src/flows/projects-misc.flow.ts](tests/src/flows/projects-misc.flow.ts)
- [tests/src/flows/sandboxes.flow.ts](tests/src/flows/sandboxes.flow.ts)

</details>



## Purpose and scope

The LLM Gateway provides compatibility-facing model inference with routing between model candidates and upstream providers. Its service is split between the reusable `packages/llm-gateway` pipeline and API-owned control-plane logic in `apps/api/src/llm-gateway`; the standalone gateway service connects to that control plane over authenticated HTTP. [packages/llm-gateway/src/index.ts:1-122]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

This page summarizes the components and their relationship. For request handling, streaming, transports, ingress formats, and related limits and errors, see [Gateway Pipeline & Transports](#3.1). For the model catalog, candidate resolution, defaults, and provider credentials, see [Model Catalog & Credential Resolution](#3.2).

Sources: [packages/llm-gateway/src/index.ts:1-122]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

## Architecture at a glance

The package defines the gateway-facing contracts and reusable inference behavior. The standalone service builds a gateway using `createGateway` and an `ApiClient`; the API exposes internal routes that call shared API hooks for authentication, authorization, route and upstream resolution, billing admission, usage, and traces. The API describes its internal routes as wrappers over the same hooks used by the in-process gateway mount. [apps/llm-gateway/src/index.ts:1-122]() [apps/llm-gateway/src/clients/api-client.ts:56-79]() [apps/llm-gateway/src/server.ts:40-52]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

**Diagram: Gateway components mapped to code entities**

```mermaid
flowchart LR
  Caller["Inference caller"] --> Service["apps/llm-gateway"]
  Service --> Server["buildServer"]
  Server --> Gateway["createGateway"]
  Gateway --> Handler["handleChatCompletions"]
  Gateway --> Client["createApiClient"]
  Client --> Routes["createInternalGatewayRoutes"]
  Routes --> Hooks["authenticatePrincipal / authorizeRequest"]
  Routes --> Resolve["resolveGatewayRoute / resolveCandidates"]
  Handler --> Upstream["dispatch / relayStream"]
```

Sources: [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/clients/api-client.ts:56-79]() [packages/llm-gateway/src/index.ts:1-122]() [packages/llm-gateway/src/pipeline/simple-handler.ts:1-59]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]()

### Service boundaries

| Area | Role |
|---|---|
| `packages/llm-gateway` | Shared gateway contracts, ingress converters, routing utilities, error handling, and usage helpers exported by the package. [packages/llm-gateway/src/index.ts:1-122]() |
| `apps/llm-gateway` | Standalone Hono service that constructs the gateway, API client, rate-limit and traffic components, and observability integrations. [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/server.ts:103-140]() |
| `apps/api/src/llm-gateway` | Control-plane hooks and internal HTTP routes for caller identity, authorization, resolution, and recording gateway usage and traces. [apps/api/src/llm-gateway/hooks.ts:41-53]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]() |

Sources: [packages/llm-gateway/src/index.ts:1-122]() [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/server.ts:103-140]() [apps/api/src/llm-gateway/hooks.ts:41-53]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]()

**Diagram: A request’s control-plane and inference path**

```mermaid
sequenceDiagram
  participant Caller as "Inference caller"
  participant Gateway as "createGateway"
  participant APIClient as "createApiClient"
  participant API as "createInternalGatewayRoutes"
  participant Hooks as "hooks.ts"
  participant Provider as "Upstream provider"

  Caller->>Gateway: "chat completion request"
  Gateway->>APIClient: "authenticate / authorize / resolve"
  APIClient->>API: "/authenticate, /authorize, /resolve-route, /resolve-upstream"
  API->>Hooks: "authenticatePrincipal / authorizeRequest"
  API-->>APIClient: "principal, decision, route, candidates"
  APIClient-->>Gateway: "gateway control-plane results"
  Gateway->>Provider: "dispatch"
  Provider-->>Gateway: "response or stream"
  Gateway-->>Caller: "compatibility response"
```

Sources: [apps/llm-gateway/src/clients/api-client.ts:56-79]() [apps/api/src/llm-gateway/internal-routes.ts:41-95]() [apps/api/src/llm-gateway/hooks.ts:41-53]() [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

## Request routing and control plane

At a high level, a request is authenticated and authorized, then model-routing and upstream-candidate decisions are obtained through gateway hooks. The API’s `authenticatePrincipal` resolves supported token types into a principal, while `createInternalGatewayRoutes` exposes internal endpoints such as `/authenticate`, `/authorize`, and `/resolve-upstream`. [apps/api/src/llm-gateway/hooks.ts:46-53]() [apps/api/src/llm-gateway/hooks.ts:69-103]() [apps/api/src/llm-gateway/internal-routes.ts:61-103]()

The pipeline consumes route plans and upstream descriptors to dispatch requests. Its handler imports dispatch, fallback, circuit-breaker, streaming, tracing, and usage components; the precise request stages and transport behavior are covered in [Gateway Pipeline & Transports](#3.1). [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

Sources: [apps/api/src/llm-gateway/hooks.ts:46-53]() [apps/api/src/llm-gateway/hooks.ts:69-103]() [apps/api/src/llm-gateway/internal-routes.ts:61-103]() [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

## Model resolution, billing, and observability

The API control plane provides the gateway’s account-aware decisions. It attaches billing tier information to principals during authentication, and the internal routes connect gateway requests to authorization, route resolution, and upstream-candidate resolution. [apps/api/src/llm-gateway/hooks.ts:150-159]() [apps/api/src/llm-gateway/internal-routes.ts:11-25]()

The gateway also records usage and traces through API-backed hooks; the standalone service configures tracing when Langfuse credentials are present and initializes traffic and rate-limit components. Details on catalog visibility, candidate selection, defaults, and credentials are in [Model Catalog & Credential Resolution](#3.2). [apps/api/src/llm-gateway/internal-routes.ts:14-18]() [apps/llm-gateway/src/server.ts:119-140]()

Sources: [apps/api/src/llm-gateway/hooks.ts:150-159]() [apps/api/src/llm-gateway/internal-routes.ts:11-25]() [apps/api/src/llm-gateway/internal-routes.ts:14-18]() [apps/llm-gateway/src/server.ts:119-140]()

## Public surfaces and health

The API registers OpenAI-compatible inference routes and documents chat-completion requests, streaming responses, and supported error statuses. Its route documentation notes that inference requires project context and accepts gateway keys or Kortix account tokens, rather than a raw Supabase user JWT. [apps/api/src/llm-gateway/wire.ts:29-38]() [apps/api/src/llm-gateway/wire.ts:108-125]()

The deployed gateway exposes a public health endpoint, and the API also provides a health bridge to the standalone service. The deployed flow tests require these health responses to expose only a serving status. [tests/src/flows/llm-gateway.flow.ts:7-30]()

Sources: [apps/api/src/llm-gateway/wire.ts:29-38]() [apps/api/src/llm-gateway/wire.ts:108-125]() [tests/src/flows/llm-gateway.flow.ts:7-30]()

## Child pages

- [Gateway Pipeline & Transports](#3.1) — Request handling, streaming, transports, ingress formats, errors, and rate limits.
- [Model Catalog & Credential Resolution](#3.2) — Model catalog, candidate resolution, default model, provider credentials, and pooling.

Sources: [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]() [apps/api/src/llm-gateway/internal-routes.ts:21-25]()

---

# Page: Gateway Pipeline & Transports

# Gateway Pipeline & Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/billing/services/billing-gate.test.ts](apps/api/src/billing/services/billing-gate.test.ts)
- [apps/api/src/billing/services/billing-gate.ts](apps/api/src/billing/services/billing-gate.ts)
- [apps/api/src/llm-gateway/admit.ts](apps/api/src/llm-gateway/admit.ts)
- [apps/api/src/llm-gateway/hooks.test.ts](apps/api/src/llm-gateway/hooks.test.ts)
- [apps/api/src/llm-gateway/hooks.ts](apps/api/src/llm-gateway/hooks.ts)
- [apps/api/src/llm-gateway/internal-routes.test.ts](apps/api/src/llm-gateway/internal-routes.test.ts)
- [apps/api/src/llm-gateway/internal-routes.ts](apps/api/src/llm-gateway/internal-routes.ts)
- [apps/api/src/llm-gateway/models/provider-registry.test.ts](apps/api/src/llm-gateway/models/provider-registry.test.ts)
- [apps/api/src/llm-gateway/models/provider-registry.ts](apps/api/src/llm-gateway/models/provider-registry.ts)
- [apps/api/src/llm-gateway/wire.ts](apps/api/src/llm-gateway/wire.ts)
- [apps/api/src/secrets/relay-transport.test.ts](apps/api/src/secrets/relay-transport.test.ts)
- [apps/api/src/secrets/relay-transport.ts](apps/api/src/secrets/relay-transport.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/config.ts](apps/kortix-sandbox-agent-server/src/harness/pi/config.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts](apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts](apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/model.ts](apps/kortix-sandbox-agent-server/src/harness/pi/model.ts)
- [apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts](apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts)
- [apps/llm-gateway/src/clients/api-client.test.ts](apps/llm-gateway/src/clients/api-client.test.ts)
- [apps/llm-gateway/src/clients/api-client.ts](apps/llm-gateway/src/clients/api-client.ts)
- [apps/llm-gateway/src/config.ts](apps/llm-gateway/src/config.ts)
- [apps/llm-gateway/src/server.test.ts](apps/llm-gateway/src/server.test.ts)
- [apps/llm-gateway/src/server.ts](apps/llm-gateway/src/server.ts)
- [packages/llm-gateway/src/catalog/compatibility.ts](packages/llm-gateway/src/catalog/compatibility.ts)
- [packages/llm-gateway/src/create-gateway.test.ts](packages/llm-gateway/src/create-gateway.test.ts)
- [packages/llm-gateway/src/create-gateway.ts](packages/llm-gateway/src/create-gateway.ts)
- [packages/llm-gateway/src/domain/config.ts](packages/llm-gateway/src/domain/config.ts)
- [packages/llm-gateway/src/domain/descriptor.ts](packages/llm-gateway/src/domain/descriptor.ts)
- [packages/llm-gateway/src/domain/hooks.ts](packages/llm-gateway/src/domain/hooks.ts)
- [packages/llm-gateway/src/domain/index.ts](packages/llm-gateway/src/domain/index.ts)
- [packages/llm-gateway/src/errors.test.ts](packages/llm-gateway/src/errors.test.ts)
- [packages/llm-gateway/src/errors.ts](packages/llm-gateway/src/errors.ts)
- [packages/llm-gateway/src/http/call-upstream.test.ts](packages/llm-gateway/src/http/call-upstream.test.ts)
- [packages/llm-gateway/src/http/call-upstream.ts](packages/llm-gateway/src/http/call-upstream.ts)
- [packages/llm-gateway/src/index.ts](packages/llm-gateway/src/index.ts)
- [packages/llm-gateway/src/ingress/anthropic-messages.test.ts](packages/llm-gateway/src/ingress/anthropic-messages.test.ts)
- [packages/llm-gateway/src/ingress/anthropic-messages.ts](packages/llm-gateway/src/ingress/anthropic-messages.ts)
- [packages/llm-gateway/src/pipeline/dispatch.test.ts](packages/llm-gateway/src/pipeline/dispatch.test.ts)
- [packages/llm-gateway/src/pipeline/dispatch.ts](packages/llm-gateway/src/pipeline/dispatch.ts)
- [packages/llm-gateway/src/pipeline/error-response.ts](packages/llm-gateway/src/pipeline/error-response.ts)
- [packages/llm-gateway/src/pipeline/index.ts](packages/llm-gateway/src/pipeline/index.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.test.ts](packages/llm-gateway/src/pipeline/simple-handler.test.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.ts](packages/llm-gateway/src/pipeline/simple-handler.ts)
- [packages/llm-gateway/src/pipeline/streaming.test.ts](packages/llm-gateway/src/pipeline/streaming.test.ts)
- [packages/llm-gateway/src/pipeline/streaming.ts](packages/llm-gateway/src/pipeline/streaming.ts)
- [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts](packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts)
- [packages/llm-gateway/src/transports/ai-sdk/index.ts](packages/llm-gateway/src/transports/ai-sdk/index.ts)
- [packages/llm-gateway/src/transports/ai-sdk/model.test.ts](packages/llm-gateway/src/transports/ai-sdk/model.test.ts)
- [packages/llm-gateway/src/transports/ai-sdk/model.ts](packages/llm-gateway/src/transports/ai-sdk/model.ts)
- [packages/llm-gateway/src/transports/ai-sdk/request.ts](packages/llm-gateway/src/transports/ai-sdk/request.ts)
- [packages/llm-gateway/src/transports/ai-sdk/sse.ts](packages/llm-gateway/src/transports/ai-sdk/sse.ts)
- [packages/llm-gateway/src/usage/index.ts](packages/llm-gateway/src/usage/index.ts)
- [packages/ui/src/session/composer/context-ring.test.ts](packages/ui/src/session/composer/context-ring.test.ts)
- [packages/ui/src/session/composer/context-usage.ts](packages/ui/src/session/composer/context-usage.ts)
- [packages/ui/src/session/composer/token-progress.test.ts](packages/ui/src/session/composer/token-progress.test.ts)
- [packages/ui/src/session/composer/token-progress.tsx](packages/ui/src/session/composer/token-progress.tsx)
- [tests/src/flows/billing-reads.flow.ts](tests/src/flows/billing-reads.flow.ts)
- [tests/src/flows/llm-gateway.flow.ts](tests/src/flows/llm-gateway.flow.ts)
- [tests/src/flows/projects-misc.flow.ts](tests/src/flows/projects-misc.flow.ts)
- [tests/src/flows/sandboxes.flow.ts](tests/src/flows/sandboxes.flow.ts)

</details>



## Purpose and scope

This page documents how LLM inference requests enter the gateway, pass through authentication and routing, and reach an upstream provider. It covers the standalone gateway and API control-plane boundary, the OpenAI-compatible and Anthropic-compatible ingress surfaces, response streaming, error handling, and rate and memory admission. [apps/llm-gateway/src/server.ts:103-155]()[apps/api/src/llm-gateway/wire.ts:8-28]()[apps/api/src/llm-gateway/internal-routes.ts:34-43]()

Sources: [apps/llm-gateway/src/server.ts:103-155](), [apps/api/src/llm-gateway/wire.ts:8-28](), [apps/api/src/llm-gateway/internal-routes.ts:34-43]()

## Architecture at a glance

The standalone service composes a gateway from shared `@kortix/llm-gateway` logic and an API client. The API provides control-plane operations over authenticated internal HTTP routes; the same routes are used by the API-mounted gateway, with the transport differing between direct calls and HTTP. [apps/llm-gateway/src/server.ts:1-7]()[apps/llm-gateway/src/server.ts:103-155]()[apps/api/src/llm-gateway/internal-routes.ts:34-43]()

### Diagram: Gateway services mapped to code entities

Sources: [apps/llm-gateway/src/server.ts:40-58](), [apps/llm-gateway/src/server.ts:103-155](), [apps/llm-gateway/src/clients/api-client.ts:56-79](), [apps/api/src/llm-gateway/internal-routes.ts:34-43]()

```mermaid
flowchart LR
  Client["Inference client"] --> Routes["apps/api/src/llm-gateway/wire.ts"]
  Routes --> Ingress["OpenAI or Anthropic compatibility route"]
  Ingress --> Handler["handleChatCompletions"]
  Handler --> Gateway["createGateway"]
  Gateway --> Server["buildServer"]
  Server --> ApiClient["createApiClient"]
  ApiClient --> InternalRoutes["createInternalGatewayRoutes"]
  InternalRoutes --> Hooks["authenticatePrincipal and authorizeRequest"]
  InternalRoutes --> Resolution["resolveCandidates and resolveGatewayRoute"]
  Handler --> Upstream["Provider upstream"]
```

### Diagram: Request lifecycle across transport and control plane

Sources: [apps/llm-gateway/src/server.ts:103-155](), [apps/api/src/llm-gateway/internal-routes.ts:61-118](), [packages/llm-gateway/src/pipeline/simple-handler.ts:61-97](), [packages/llm-gateway/src/pipeline/simple-handler.ts:138-145]()

```mermaid
sequenceDiagram
  participant Client as "Inference client"
  participant Gateway as "createGateway / handleChatCompletions"
  participant API as "createApiClient"
  participant Control as "createInternalGatewayRoutes"
  participant Provider as "Resolved upstream"

  Client->>Gateway: "Compatibility request and credential"
  Gateway->>API: "authenticate / authorize / resolve"
  API->>Control: "Authenticated internal HTTP call"
  Control-->>API: "Principal, admission, route or candidates"
  API-->>Gateway: "Control-plane result"
  Gateway->>Provider: "Dispatch request"
  Provider-->>Gateway: "JSON or streaming response"
  Gateway-->>Client: "Compatibility response"
```

Sources: [apps/llm-gateway/src/server.ts:103-155](), [apps/api/src/llm-gateway/internal-routes.ts:61-118](), [packages/llm-gateway/src/pipeline/simple-handler.ts:61-97](), [packages/llm-gateway/src/pipeline/simple-handler.ts:138-145]()

## Request ingress and compatibility surfaces

### OpenAI-compatible inference

The API documents OpenAI-compatible chat completions under `/v1/llm` paths. The request schema is intentionally permissive: the route documentation describes requests as forwarded close to verbatim, and the POST routes use direct OpenAPI registry registration rather than request-validation middleware that would replace gateway-shaped errors with the shared API validation envelope. [apps/api/src/llm-gateway/wire.ts:8-28]()[apps/api/src/llm-gateway/wire.ts:127-144]()

The documented chat request includes `model` and `messages`, with optional `stream`, tool configuration, sampling settings, token limits, response format, stop sequences, and reasoning effort. Unknown fields are accepted by the passthrough schema. [apps/api/src/llm-gateway/wire.ts:40-79]()

The response contract is either a JSON `chat.completion` object or, when `stream: true`, a `text/event-stream` of `chat.completion.chunk` frames terminated by `data: [DONE]`. [apps/api/src/llm-gateway/wire.ts:81-125]()

Inference credentials are bearer tokens. The documented accepted forms include project gateway keys and Kortix account tokens such as PATs, API keys, or sandbox keys; inference requires project context, and the raw Supabase user JWT is not accepted. [apps/api/src/llm-gateway/wire.ts:31-38]()

### Anthropic-compatible messages ingress

The API also defines an Anthropic-shaped messages request schema with `model`, user/assistant messages, and optional system instructions. [apps/api/src/llm-gateway/wire.ts:146-159]()

The standalone server exposes `messagesAuthorization`, which preserves an existing `Authorization` header or converts a non-empty `x-api-key` value into a Bearer authorization value. This supports Anthropic SDKs and Claude Code clients that supply `ANTHROPIC_API_KEY` as `x-api-key`. [apps/llm-gateway/src/server.ts:91-101]()

The shared chat handler accepts either raw JSON text or an already-parsed body. Its `parsedBody` input exists for translated Anthropic ingress, avoiding a stringify/parse round trip that would otherwise increase memory use for image-heavy requests. [packages/llm-gateway/src/pipeline/simple-handler.ts:61-78]()

### Diagram: Ingress formats mapped to request-handler entities

Sources: [apps/api/src/llm-gateway/wire.ts:31-79](), [apps/api/src/llm-gateway/wire.ts:127-159](), [apps/llm-gateway/src/server.ts:91-101](), [packages/llm-gateway/src/pipeline/simple-handler.ts:61-78]()

```mermaid
flowchart TD
  OpenAI["OpenAI-compatible POST /v1/llm/..."] --> ChatSchema["ChatCompletionRequestExampleSchema"]
  Anthropic["Anthropic-compatible messages ingress"] --> MessagesSchema["MessagesRequestExampleSchema"]
  AnthropicKey["x-api-key"] --> Authorization["messagesAuthorization"]
  Authorization --> Bearer["Bearer authorization"]
  ChatSchema --> HandlerInput["ChatCompletionRequest"]
  MessagesSchema --> ParsedBody["parsedBody"]
  ParsedBody --> HandlerInput
  Bearer --> HandlerInput
  HandlerInput --> Handler["handleChatCompletions"]
```

### Ingress summary

| Surface | Request/auth detail | Response form |
|---|---|---|
| OpenAI-compatible chat completions | `model`, `messages`, optional streaming and generation fields; Bearer credential. [apps/api/src/llm-gateway/wire.ts:31-79]() | JSON completion or SSE chunks ending in `[DONE]`. [apps/api/src/llm-gateway/wire.ts:81-125]() |
| Anthropic-compatible messages | Anthropic-shaped request schema; `x-api-key` can be adapted to Bearer authorization when `Authorization` is absent. [apps/api/src/llm-gateway/wire.ts:146-159]()[apps/llm-gateway/src/server.ts:91-101]() | Translated into the shared handler input; already-parsed body is supported. [packages/llm-gateway/src/pipeline/simple-handler.ts:61-78]() |

Sources: [apps/api/src/llm-gateway/wire.ts:31-79](), [apps/api/src/llm-gateway/wire.ts:81-159](), [apps/llm-gateway/src/server.ts:91-101](), [packages/llm-gateway/src/pipeline/simple-handler.ts:61-78]()

## Gateway handler and control-plane boundary

`ChatCompletionRequest` carries authorization, raw body, optional abort signal, optional parsed body, and optional request origin. The handler runtime carries gateway hooks, logger, optional route memory, fetch implementation, and image-window settings. [packages/llm-gateway/src/pipeline/simple-handler.ts:61-97]()

The pipeline represents the gateway’s work through hook contracts including authentication, authorization, route resolution, upstream resolution, billing checks, usage recording, and trace recording. The handler also receives upstream descriptors and route plans as domain-level data. [packages/llm-gateway/src/pipeline/simple-handler.ts:1-13]()[packages/llm-gateway/src/pipeline/simple-handler.ts:81-97]()

In the standalone service, `buildServer` creates an API client from configured public and internal API URLs, a token, and an edge key; it then creates logging, optional Langfuse tracing, traffic tracking, token rate limiting, and the gateway instance. [apps/llm-gateway/src/server.ts:103-155]()

The API’s internal routes are a control-plane HTTP surface for the out-of-process gateway. A middleware checks the internal edge key when configured, rejects a missing internal gateway token with 503, and rejects invalid authorization with 401. [apps/api/src/llm-gateway/internal-routes.ts:34-73]()

`POST /authenticate` resolves a token to a principal. `POST /authorize` accepts a token and optional `deferBilling` flag, rejects missing or invalid token input with a typed 401 response, and otherwise delegates to `authorizeRequest`. [apps/api/src/llm-gateway/internal-routes.ts:75-93]()

`POST /resolve-upstream` asks `resolveCandidates` for provider candidates. A `GatewayResolutionError` is returned as a typed result in a 200 response rather than being allowed to propagate as a transport-level 500; the route bounds the model string used for failure logging. [apps/api/src/llm-gateway/internal-routes.ts:95-127]()

### Diagram: Control-plane route names and gateway hooks

Sources: [apps/api/src/llm-gateway/internal-routes.ts:61-118](), [apps/api/src/llm-gateway/hooks.ts:41-53](), [apps/llm-gateway/src/clients/api-client.ts:56-79]()

```mermaid
flowchart LR
  Gateway["createApiClient"]
  Gateway --> AuthRoute["POST /authenticate"]
  Gateway --> AuthorizeRoute["POST /authorize"]
  Gateway --> ResolveRoute["POST /resolve-upstream"]
  AuthRoute --> Authenticate["authenticatePrincipal"]
  AuthorizeRoute --> Authorize["authorizeRequest"]
  ResolveRoute --> Candidates["resolveCandidates"]
  Candidates --> ResolutionError["GatewayResolutionError"]
  Authenticate --> Principal["AuthedPrincipal"]
  Authorize --> Verdict["AuthorizeResult"]
  Candidates --> Descriptors["UpstreamDescriptor candidates"]
```

Sources: [apps/api/src/llm-gateway/internal-routes.ts:61-118](), [apps/api/src/llm-gateway/hooks.ts:41-53](), [apps/llm-gateway/src/clients/api-client.ts:56-79]()

## Streaming and response relay

For streaming chat completions, the documented client-facing format is OpenAI SSE: chunks use `chat.completion.chunk` and the stream terminates with `[DONE]`. [apps/api/src/llm-gateway/wire.ts:108-125]()

The shared pipeline imports and uses `relayStream` for response relaying and defines a stream observation type used by the handler. The handler also maps stream error frames to trace status codes: `client_aborted` becomes 499; a valid integer HTTP status from 400–599 is preserved; other stream errors map to 502. [packages/llm-gateway/src/pipeline/simple-handler.ts:57-59]()[packages/llm-gateway/src/pipeline/simple-handler.ts:99-110]()

The streaming relay and usage extraction are tied together by `IncrementalSseScanner`: the test helpers feed relayed SSE into the scanner and inspect usage, the first error frame, and served output characters. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:35-42]()

### Diagram: Streaming response path

Sources: [apps/api/src/llm-gateway/wire.ts:108-125](), [packages/llm-gateway/src/pipeline/simple-handler.ts:57-59](), [packages/llm-gateway/src/pipeline/simple-handler.ts:99-110](), [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:35-54]()

```mermaid
flowchart LR
  Provider["Upstream SSE or AI SDK fullStream"] --> Relay["relayStream"]
  Relay --> ClientFrames["OpenAI chat.completion.chunk frames"]
  ClientFrames --> Scanner["IncrementalSseScanner"]
  Scanner --> Usage["Usage and output-character observation"]
  Scanner --> ErrorFrame["First stream error frame"]
  ClientFrames --> Done["data: [DONE]"]
  ErrorFrame --> TraceStatus["streamErrorTraceStatus"]
```

Sources: [apps/api/src/llm-gateway/wire.ts:108-125](), [packages/llm-gateway/src/pipeline/simple-handler.ts:57-59](), [packages/llm-gateway/src/pipeline/simple-handler.ts:99-110](), [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:35-54]()

## AI SDK transport

The AI SDK transport adapts `streamText`-style full-stream parts into OpenAI-compatible responses. The tests exercise `openAiSseFromFullStream` with text deltas and a finish part, verifying assistant-role output, accumulated text, terminal finish reason, usage-only output, and the `[DONE]` terminator. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:76-116]()

Tool calls are emitted incrementally as OpenAI `tool_calls` deltas: an opening delta includes the call ID and function name, followed by argument deltas. The terminal AI SDK `tool-call` part is not emitted again when arguments were already streamed. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:118-151]()

Usage mapping includes prompt, completion, cached prompt, and cache-write token counts. The tests verify that a provider reporting cache writes without cache reads still produces `cache_write_tokens`. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:57-64]()[packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:76-116]()

The transport’s request module re-exports `toModelMessages`, `buildAiSdkArgs`, and provider-option helpers, while the test suite covers model resolution and Bedrock output-token handling as part of the adapter surface. [packages/llm-gateway/src/transports/ai-sdk/request.ts:1-7]()[packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:8-15]()

| AI SDK stream part | OpenAI-compatible output behavior |
|---|---|
| `text-delta` | Appended as chat completion content deltas. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:85-116]() |
| `tool-input-start` / `tool-input-delta` | Emitted as incremental `tool_calls` data, including function name and argument fragments. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:118-151]() |
| `finish` | Emits terminal finish information and usage, then completes with `[DONE]`. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:85-116]() |
| Usage details | Maps cache-read and cache-write token details into the OpenAI usage shape. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:57-64]()[packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:108-116]() |

Sources: [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:57-64](), [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:76-151](), [packages/llm-gateway/src/transports/ai-sdk/request.ts:1-7]()

## Errors and upstream status handling

The API documents compatibility error statuses including 400, 401, 402, 403, 413, 429, and 502. [apps/api/src/llm-gateway/wire.ts:108-125]()

The handler distinguishes resolution failures from admission transport failures. A `GatewayResolutionError` can carry a reason code and user-facing guidance; the pipeline’s documented fallback mapping treats provider-pool rate limiting as 429, provider reauthentication as 401, and unavailable/retired/disabled models as 404 when a project fallback chain takes over. [packages/llm-gateway/src/pipeline/simple-handler.ts:112-129]()

Billing failures are distinguished as well: a refusal with a reason maps to 402, while an error without a reason is treated as an unavailable or timed-out control-plane check and maps to retryable 503. [packages/llm-gateway/src/pipeline/simple-handler.ts:168-183]()

The standalone server normalizes upstream 502 and 504 responses to 503 because Cloudflare can replace origin 502/504 bodies with HTML. It preserves the original status in `x-kortix-upstream-status` and, for JSON bodies, in `upstream_status`; it also supplies `Retry-After: 5` if the upstream response did not already include it. [apps/llm-gateway/src/server.ts:61-89]()

| Condition | Gateway behavior |
|---|---|
| Upstream status 502 or 504 | Return 503 with original status in `x-kortix-upstream-status`; add `Retry-After: 5` if absent. [apps/llm-gateway/src/server.ts:61-76]() |
| JSON body on normalized upstream error | Preserve the JSON and add `upstream_status` when parsing succeeds. [apps/llm-gateway/src/server.ts:77-86]() |
| Stream error frame | Use 499 for `client_aborted`, preserve a valid 400–599 status code, otherwise trace as 502. [packages/llm-gateway/src/pipeline/simple-handler.ts:99-110]() |
| Typed resolution error from `/resolve-upstream` | Return a typed error payload in HTTP 200 so the gateway client can reconstruct the resolution error. [apps/api/src/llm-gateway/internal-routes.ts:103-118]() |

### Diagram: Error and status normalization

Sources: [apps/llm-gateway/src/server.ts:61-89](), [packages/llm-gateway/src/pipeline/simple-handler.ts:99-129](), [packages/llm-gateway/src/pipeline/simple-handler.ts:168-183](), [apps/api/src/llm-gateway/internal-routes.ts:103-118]()

```mermaid
flowchart TD
  Resolution["GatewayResolutionError"] --> ResolutionStatus["Typed resolution outcome"]
  BillingError["Billing check failure"] --> BillingSplit{"Reason present?"}
  BillingSplit -->|"Yes"| Billing402["402 refusal"]
  BillingSplit -->|"No"| Billing503["503 admission unavailable"]
  StreamError["SSE error frame"] --> StreamMap["streamErrorTraceStatus"]
  StreamMap --> ClientAbort["499 client_aborted"]
  StreamMap --> HttpStatus["Preserve valid 400-599"]
  StreamMap --> Default502["502 otherwise"]
  Upstream["Upstream HTTP response"] --> CloudflareSafe["cloudflareSafe"]
  CloudflareSafe -->| "502 or 504" | Safe503["503 plus x-kortix-upstream-status"]
  CloudflareSafe -->| "Other status" | Unchanged["Original response"]
```

Sources: [apps/llm-gateway/src/server.ts:61-89](), [packages/llm-gateway/src/pipeline/simple-handler.ts:99-129](), [packages/llm-gateway/src/pipeline/simple-handler.ts:168-183](), [apps/api/src/llm-gateway/internal-routes.ts:103-118]()

## Admission, rate limits, and memory budgets

The standalone service configures a per-process `InflightBudget`. Its capacity comes from `GATEWAY_INFLIGHT_BUDGET_BYTES` or an automatically computed memory budget; the per-request maximum is bounded by both `GATEWAY_MAX_REQUEST_BYTES` and the capacity divided by the configured body-amplification factor. [apps/llm-gateway/src/server.ts:11-24]()

The budget uses `DEFAULT_BODY_AMPLIFICATION`, `DEFAULT_MAX_REQUEST_BYTES`, and an amplification setting to estimate resident memory per wire byte. The server comment states that work beyond capacity receives a typed response before its body is retained. [apps/llm-gateway/src/server.ts:11-17]()[apps/llm-gateway/src/server.ts:25-39]()

A separate token rate limiter is constructed in `buildServer` using per-credential and unvalidated-request limits, with an option controlling whether edge client IPs are trusted. The server tracks whether a credential has been validated: when API authentication returns a principal, `validatedIfReal` calls `rateLimit.validated(token)`. [apps/llm-gateway/src/server.ts:135-151]()

The API also has a gateway rate-limit middleware factory imported by the route wiring, while the standalone server constructs its own token rate limiter. [apps/api/src/llm-gateway/wire.ts:1-5]()[apps/llm-gateway/src/server.ts:47-49]()[apps/llm-gateway/src/server.ts:135-151]()

| Control | Scope and behavior |
|---|---|
| `InflightBudget` | Per standalone process; limits aggregate admitted body memory and per-request size. [apps/llm-gateway/src/server.ts:11-39]() |
| `perRequestCapBytes` | Clamped so a request cannot exceed what the configured in-flight budget can admit. [apps/llm-gateway/src/server.ts:15-24]() |
| `createTokenRateLimit` | Configured with per-credential and unvalidated-request rates and optional trusted edge IP behavior. [apps/llm-gateway/src/server.ts:135-140]() |
| `rateLimit.validated(token)` | Called when the API returns a real principal during authentication. [apps/llm-gateway/src/server.ts:141-151]() |
| API route rate limit | `createLlmGatewayRateLimitMiddleware` is imported by the gateway route wiring. [apps/api/src/llm-gateway/wire.ts:1-5]() |

Sources: [apps/llm-gateway/src/server.ts:11-39](), [apps/llm-gateway/src/server.ts:135-151](), [apps/api/src/llm-gateway/wire.ts:1-5]()

## Observability and request identity

The server creates a gateway logger and conditionally creates a Langfuse trace sink when both public and secret keys are configured. If Langfuse is disabled, it logs a warning that request logs still persist through the API. [apps/llm-gateway/src/server.ts:119-134]()

The handler’s `requestId()` creates IDs prefixed with `req_`. The request input can also carry an origin with `messageId` and `turnId`; a pipeline test verifies that these values appear in trace metadata. [packages/llm-gateway/src/pipeline/simple-handler.ts:77-78]()[packages/llm-gateway/src/pipeline/simple-handler.ts:143-145]()[packages/llm-gateway/src/pipeline/simple-handler.test.ts:65-83]()

The API’s gateway hooks include principal authentication and the functions used to persist traces and record usage. These are supplied to the internal-route layer used by the standalone gateway. [apps/api/src/llm-gateway/hooks.ts:41-53]()[apps/api/src/llm-gateway/internal-routes.ts:13-18]()

Sources: [apps/llm-gateway/src/server.ts:119-134](), [packages/llm-gateway/src/pipeline/simple-handler.ts:77-78](), [packages/llm-gateway/src/pipeline/simple-handler.ts:143-145](), [packages/llm-gateway/src/pipeline/simple-handler.test.ts:65-83](), [apps/api/src/llm-gateway/hooks.ts:41-53](), [apps/api/src/llm-gateway/internal-routes.ts:13-18]()

## Verification points

The repository includes a deployed smoke flow that checks public `GET /health` returns only a serving status of `healthy` or `degraded`. A second flow checks the API’s `/v1/llm/health` bridge exposes the same restricted status shape. [tests/src/flows/llm-gateway.flow.ts:7-30]()

The flow suite also verifies anonymous access is rejected for model listing and chat completion aliases, and tests the internal `POST /internal/gateway/resolve-route` authentication boundary by expecting 401 for missing or invalid internal credentials. [tests/src/flows/llm-gateway.flow.ts:33-61]()[tests/src/flows/llm-gateway.flow.ts:94-132]()

Pipeline tests cover billing admission behavior and ensure pooled upstream failover does not replay output after a stream has started. [packages/llm-gateway/src/pipeline/simple-handler.test.ts:41-63]()[packages/llm-gateway/src/pipeline/simple-handler.test.ts:116-137]()

AI SDK transport tests verify text streaming, tool-call deltas, usage mapping, and terminal SSE behavior. [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:76-151]()

Sources: [tests/src/flows/llm-gateway.flow.ts:7-30](), [tests/src/flows/llm-gateway.flow.ts:33-61](), [tests/src/flows/llm-gateway.flow.ts:94-132](), [packages/llm-gateway/src/pipeline/simple-handler.test.ts:41-63](), [packages/llm-gateway/src/pipeline/simple-handler.test.ts:116-137](), [packages/llm-gateway/src/transports/ai-sdk/ai-sdk.test.ts:76-151]()

---

# Page: Model Catalog & Credential Resolution

# Model Catalog & Credential Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-26T141557Z-resolve-a-credential-with-the-same-rules-the-picker-used-to.md](.agents/skills/learnings/entries/2026-09-26T141557Z-resolve-a-credential-with-the-same-rules-the-picker-used-to.md)
- [apps/api/src/__tests__/integration-usable-gateway-secrets.test.ts](apps/api/src/__tests__/integration-usable-gateway-secrets.test.ts)
- [apps/api/src/__tests__/unit-resolve-candidates-free-tier.test.ts](apps/api/src/__tests__/unit-resolve-candidates-free-tier.test.ts)
- [apps/api/src/llm-gateway/credentials/gateway-keys.ts](apps/api/src/llm-gateway/credentials/gateway-keys.ts)
- [apps/api/src/llm-gateway/models/catalog-models.test.ts](apps/api/src/llm-gateway/models/catalog-models.test.ts)
- [apps/api/src/llm-gateway/models/catalog-models.ts](apps/api/src/llm-gateway/models/catalog-models.ts)
- [apps/api/src/llm-gateway/models/managed-models.test.ts](apps/api/src/llm-gateway/models/managed-models.test.ts)
- [apps/api/src/llm-gateway/models/managed-models.ts](apps/api/src/llm-gateway/models/managed-models.ts)
- [apps/api/src/llm-gateway/models/managed-provider-disabled.test.ts](apps/api/src/llm-gateway/models/managed-provider-disabled.test.ts)
- [apps/api/src/llm-gateway/models/managed-transport-credential-missing.test.ts](apps/api/src/llm-gateway/models/managed-transport-credential-missing.test.ts)
- [apps/api/src/llm-gateway/models/servable-catalog.ts](apps/api/src/llm-gateway/models/servable-catalog.ts)
- [apps/api/src/llm-gateway/resolution/default-model.test.ts](apps/api/src/llm-gateway/resolution/default-model.test.ts)
- [apps/api/src/llm-gateway/resolution/default-model.ts](apps/api/src/llm-gateway/resolution/default-model.ts)
- [apps/api/src/llm-gateway/resolution/descriptors.test.ts](apps/api/src/llm-gateway/resolution/descriptors.test.ts)
- [apps/api/src/llm-gateway/resolution/descriptors.ts](apps/api/src/llm-gateway/resolution/descriptors.ts)
- [apps/api/src/llm-gateway/resolution/effective.test.ts](apps/api/src/llm-gateway/resolution/effective.test.ts)
- [apps/api/src/llm-gateway/resolution/effective.ts](apps/api/src/llm-gateway/resolution/effective.ts)
- [apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts](apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts)
- [apps/api/src/llm-gateway/resolution/resolve-candidates.ts](apps/api/src/llm-gateway/resolution/resolve-candidates.ts)
- [apps/api/src/llm-gateway/routing/policy-config.test.ts](apps/api/src/llm-gateway/routing/policy-config.test.ts)
- [apps/api/src/llm-gateway/routing/policy-config.ts](apps/api/src/llm-gateway/routing/policy-config.ts)
- [apps/api/src/llm-gateway/servable-catalog-parity.test.ts](apps/api/src/llm-gateway/servable-catalog-parity.test.ts)
- [apps/api/src/secrets/account-resource-pool.test.ts](apps/api/src/secrets/account-resource-pool.test.ts)
- [apps/api/src/secrets/account-resource.ts](apps/api/src/secrets/account-resource.ts)
- [packages/llm-catalog/README.md](packages/llm-catalog/README.md)
- [packages/llm-catalog/src/catalog.generated.json](packages/llm-catalog/src/catalog.generated.json)
- [packages/llm-catalog/src/index.ts](packages/llm-catalog/src/index.ts)
- [packages/llm-catalog/src/provider-env.generated.json](packages/llm-catalog/src/provider-env.generated.json)
- [packages/sdk/playground/chat/14-change-default-model.ts](packages/sdk/playground/chat/14-change-default-model.ts)
- [tests/src/flows/session-no-model.flow.ts](tests/src/flows/session-no-model.flow.ts)

</details>



## Purpose and scope

This page explains how the shared `@kortix/llm-catalog` package supplies model metadata, how the API builds a gateway-facing catalog, and how credential resolution begins from the authenticated request context. It covers the visible candidate-pool and provider-descriptor rules, including managed inference and Bedrock-specific handling. The package catalog is metadata; runtime routing, the served catalog, and the managed lineup belong to the API. [packages/llm-catalog/README.md:1-23]() [packages/llm-catalog/src/index.ts:1-6]()

Sources: `packages/llm-catalog/README.md`, `packages/llm-catalog/src/index.ts`

## Architecture at a glance

`@kortix/llm-catalog` exports shared helpers and, through its full entry point, the bundled models.dev snapshot. The API’s `catalog-models.ts` consumes that catalog alongside a runtime catalog and managed-model data to construct the model shape exposed by the gateway. Credential resolution is a separate path: it uses the request principal and effective model, and may consult session-scoped provider secrets. [packages/llm-catalog/src/index.ts:1-6]() [apps/api/src/llm-gateway/models/catalog-models.ts:1-12]() [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:71-90]()

**Diagram: From shared catalog to API model and credential entities**

```mermaid
flowchart LR
  Catalog["models.dev snapshot: CATALOG"] --> Package["packages/llm-catalog"]
  Package --> API["apps/api catalog-models.ts"]
  Runtime["runtimeModelCatalog"] --> API
  Managed["managed-models.ts / servedManagedModels"] --> API
  API --> Wire["Gateway model catalog"]
  Principal["AuthedPrincipal"] --> Context["resolve-candidates.ts Context"]
  Effective["effectiveModel"] --> Context
  Context --> Pool["selectedPool"]
  Pool --> Secrets["resolveSessionProviderSecrets"]
  API --> Resolve["resolveCandidates"]
  Secrets --> Resolve
```

Sources: `packages/llm-catalog/src/index.ts`, `apps/api/src/llm-gateway/models/catalog-models.ts`, `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`

| Natural-language concept | Code entity | Role |
|---|---|---|
| Bundled provider/model metadata | `CATALOG`, `catalogModelForWireModel` | Full catalog exports from `@kortix/llm-catalog`. [packages/llm-catalog/src/index.ts:1-6]() |
| Gateway-served model record | `GatewayModel` | Carries provider identity, capabilities, limits, pricing, and descriptive metadata. [apps/api/src/llm-gateway/models/catalog-models.ts:21-59]() |
| Request identity and chosen model | `AuthedPrincipal`, `Context.effectiveModel` | Inputs to candidate resolution. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:71-77]() |
| Session credential selection | `selectedPool` | Resolves provider secrets for a session or a prospective pool. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:79-90]() |
| Managed inference lineup | `loadManagedLineup`, `managedCandidates` | The README identifies these as API-owned lineup loading and managed upstream construction. [packages/llm-catalog/README.md:3-14]() |

Sources: `packages/llm-catalog/src/index.ts`, `apps/api/src/llm-gateway/models/catalog-models.ts`, `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`, `packages/llm-catalog/README.md`

## Catalog ownership and data shape

### Shared `@kortix/llm-catalog`

The package supplies shared catalog helpers and a bundled models.dev snapshot; it does not own Kortix-managed models. Its full entry point re-exports `./lite` and exports `CATALOG` and `catalogModelForWireModel`. The README distinguishes this full surface from the lite entry point, which is intended for bundlers that should avoid importing the large catalog data. [packages/llm-catalog/README.md:1-3]() [packages/llm-catalog/src/index.ts:1-6]()

The checked-in generated snapshot identifies `https://models.dev/api.json` as its source and records a fetch timestamp and provider/model counts. The package README says the runtime catalog refreshes from a configured models.dev URL; the API catalog builder uses `runtimeModelCatalog` rather than relying only on the bundled snapshot. [packages/llm-catalog/src/catalog.generated.json:1-5]() [packages/llm-catalog/README.md:21-23]() [apps/api/src/llm-gateway/models/catalog-models.ts:8-12]()

Sources: `packages/llm-catalog/README.md`, `packages/llm-catalog/src/index.ts`, `packages/llm-catalog/src/catalog.generated.json`, `apps/api/src/llm-gateway/models/catalog-models.ts`

### API’s gateway catalog

`catalog-models.ts` defines the served `GatewayModel` shape. It includes a model name and optional release/family fields, an explicit upstream `provider`, capability flags, reasoning options, modalities, limits, cost, and descriptive metadata. The `provider` is intended to identify the actual upstream rather than require clients to parse a provider from a wire model ID. [apps/api/src/llm-gateway/models/catalog-models.ts:14-59]()

For model capabilities, `capabilitiesOf` passes through supported metadata when the catalog record includes `attachment`; optional fields are included only when present. If the record lacks that enriched capability signal, it falls back to permissive legacy defaults: reasoning and tool calls enabled, attachments and temperature disabled. `servedLimit` keeps only positive `context`, `input`, and `output` values, and omits `limit` when there is no positive context value. [apps/api/src/llm-gateway/models/catalog-models.ts:84-133]()

The API also defines `capabilitiesForModel` for descriptor-building code. It looks up the provider and model in a catalog snapshot, derives capabilities through `capabilitiesOf`, and returns reasoning and temperature flags. [apps/api/src/llm-gateway/models/catalog-models.ts:135-149]()

| Catalog concern | Implementation |
|---|---|
| Provider/model indexing | `modelsById` builds keys as `providerId/modelId`. [apps/api/src/llm-gateway/models/catalog-models.ts:61-67]() |
| Display name fallback | `humanize` derives a readable name from the final ID segment. [apps/api/src/llm-gateway/models/catalog-models.ts:69-72]() |
| Codex display names | `codexName` formats GPT-prefixed IDs specially. [apps/api/src/llm-gateway/models/catalog-models.ts:74-82]() |
| Capability propagation | `capabilitiesOf` preserves catalog fields or supplies the legacy defaults. [apps/api/src/llm-gateway/models/catalog-models.ts:96-133]() |
| Context and token limits | `servedLimit` passes through positive values and requires a positive context limit to return a `limit` object. [apps/api/src/llm-gateway/models/catalog-models.ts:84-94]() |

Sources: `apps/api/src/llm-gateway/models/catalog-models.ts`

**Diagram: Catalog metadata mapped to gateway model fields**

```mermaid
flowchart TD
  Snapshot["CATALOG / CatalogModel"] --> Lookup["modelsById"]
  Lookup --> Capabilities["capabilitiesOf"]
  Capabilities --> Flags["reasoning / tool_call / attachment / temperature"]
  Capabilities --> Details["modalities / cost / description / knowledge"]
  CatalogLimit["CatalogModel.limit"] --> ServedLimit["servedLimit"]
  ServedLimit --> GatewayModel["GatewayModel"]
  Flags --> GatewayModel
  Details --> GatewayModel
  Provider["providerId / modelId"] --> CapabilityLookup["capabilitiesForModel"]
  CapabilityLookup --> DescriptorFlags["reasoning / temperature"]
```

Sources: `apps/api/src/llm-gateway/models/catalog-models.ts`

## Managed models and defaults

Kortix-managed models are not entries owned by `@kortix/llm-catalog`. The README describes them as a provider backed by Platinum Inference, with a lineup obtained from the Platinum `/models` endpoint and loaded by the API at boot and every five minutes. It identifies `loadManagedLineup` as the loader and `managedCandidates` as the descriptor builder. [packages/llm-catalog/README.md:3-10]()

The README states that managed models are unavailable for listing, offering, and serving when the Platinum key is absent or `KORTIX_MANAGED_PROVIDER_ENABLED` is off. It also documents the platform default rule: use `LLM_GATEWAY_DEFAULT_MODEL` if Platinum serves that model; otherwise use the first model in Platinum’s lineup. The same document says this does not change model-level fallback policies. [packages/llm-catalog/README.md:9-17]()

| Behavior | Documented rule |
|---|---|
| Managed lineup source | Platinum’s `/models` response supplies IDs, names, limits, image-input support, reasoning efforts, and per-million-token prices. [packages/llm-catalog/README.md:5-8]() |
| Refresh | API reads the lineup at boot and every five minutes. [packages/llm-catalog/README.md:7]() |
| Managed provider availability | A missing `PLATINUM_INFERENCE_API_KEY` or disabled `KORTIX_MANAGED_PROVIDER_ENABLED` means no managed model is listed, offered, or served. [packages/llm-catalog/README.md:9]() |
| Platform default | Prefer `LLM_GATEWAY_DEFAULT_MODEL` when Platinum serves it; otherwise choose the first Platinum model. [packages/llm-catalog/README.md:14]() |
| Fallback policies | `LLM_GATEWAY_FALLBACK_POLICIES` behavior is separate from this default selection rule. [packages/llm-catalog/README.md:14]() |

Sources: `packages/llm-catalog/README.md`

## Candidate resolution and provider credentials

### Resolution context and session pools

The visible `resolve-candidates.ts` definitions show a `Context` containing an `AuthedPrincipal`, an `effectiveModel`, an optional `personalUserId`, and optional resolution options. The options include `providerSecretPools` and a `probe` flag. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:71-77]()

`selectedPool` returns `null` when there is no project ID. It uses prospective secret IDs from `providerSecretPools[providerId]` when supplied; otherwise it requires a session ID. It also requires a user ID before querying. The call to `resolveSessionProviderSecrets` includes account, project, user, grant-user, provider, and secret-name context. When `probe` is set, it passes `advanceIndex: false`; otherwise it supplies the session ID or selected secret IDs. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:79-90]()

**Diagram: Natural-language credential-pool conditions mapped to code**

```mermaid
flowchart TD
  Input["Context: AuthedPrincipal + ResolutionOptions"] --> ProjectCheck["selectedPool: principal.projectId"]
  ProjectCheck -->| "missing" | NullResult["return null"]
  ProjectCheck -->| "present" | PoolIds["options.providerSecretPools[providerId]"]
  PoolIds --> SessionCheck["sessionId required when prospective IDs absent"]
  SessionCheck --> UserCheck["principal.userId required"]
  UserCheck --> Query["resolveSessionProviderSecrets"]
  Query -->| "prospective IDs" | SecretIds["secretIds"]
  Query -->| "no prospective IDs" | SessionId["sessionId"]
  Probe["options.probe"] --> Advance["advanceIndex: false"]
  Query --> Resolved["selected provider secret pool"]
```

Sources: `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`

### Stored account secrets and cooldowns

`account-resource.ts` stores account secrets as authenticated-encryption envelopes. The key is derived from `config.API_KEY_SECRET` and the account ID using HKDF-SHA-256; encryption uses AES-256-GCM with a random 12-byte IV. Decryption validates the envelope version and IV/tag lengths. [apps/api/src/secrets/account-resource.ts:10-32]()

A failed decrypt is treated as an unusable secret: `readAccountSecret` logs a warning and returns `null`. The gateway-facing `ResolvedAccountSecret` shape includes the secret ID, label, nullable value, and `updatedAt`. [apps/api/src/secrets/account-resource.ts:44-65]()

The module also defines cooldown handling for account secrets. `coolDownAccountSecret` records a bounded cooldown and schedules a probe; `liftDueCooldowns` claims due probes with a conditional update; and `clearAccountSecretCooldown` lets an owner end a cooldown. These functions operate on `accountSecretResources` rows. [apps/api/src/secrets/account-resource.ts:67-118]()

Sources: `apps/api/src/secrets/account-resource.ts`

### ChatGPT account-pool outcomes

The candidate-resolution module contains helpers for ChatGPT account-pool failures. `chatGptAccountsResting` returns a `provider_pool_rate_limited` `GatewayResolutionError`; for waits longer than 60 seconds it describes the usage-limit reset time and omits retry-after, while shorter waits are represented as cooldowns. `accountsNeedReconnection` formats account labels for selected or project-shared accounts, showing at most three names. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:93-123]()

`codexAccountCandidates` is documented as producing usable accounts in pool order while collecting accounts whose login failed. The visible implementation begins by iterating secrets and calling `resolveCodexAccountCredential` with project, account, session, user, secret, value, and update-time context. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:125-135]()

Sources: `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`

## Provider descriptors and special cases

### Pricing and managed descriptors

`descriptors.ts` maps the model-pricing cache’s per-million-token input, output, cache, tier, and long-context fields to the gateway descriptor pricing shape. If no pricing record exists, `livePricing` returns `undefined`. [apps/api/src/llm-gateway/resolution/descriptors.ts:122-145]()

The README documents the managed upstream’s billing model: Platinum reports its charge as `usage.cost`, and the gateway bills that charge multiplied by `KORTIX_LLM_MARKUP` (default `1.055`). The listed model price is used when a response does not report `usage.cost`. [packages/llm-catalog/README.md:9-14]()

Sources: `apps/api/src/llm-gateway/resolution/descriptors.ts`, `packages/llm-catalog/README.md`

### Bedrock BYOK

Bedrock is treated as a multi-field BYOK credential in candidate resolution. The resolver comments identify `AWS_BEARER_TOKEN_BEDROCK` as the bearer-token secret and the project’s `AWS_REGION` as an additional value; they note that AWS access-key pair fields are collected by the connection form but are not used in the described path. [apps/api/src/llm-gateway/resolution/resolve-candidates.ts:45-54]()

`bedrockByokBaseUrl` validates a provided region before using it to build a Bedrock runtime endpoint, and defaults an absent region to `us-east-1`. `normalizeBedrockInferenceProfileRegion` rewrites recognized Anthropic Bedrock geography prefixes to match a recognized endpoint geography, while leaving unsupported cases unchanged. `stripBedrockInferenceProfilePrefix` is specifically for pricing lookup: the descriptor documentation says not to strip the prefix from the model ID sent to Bedrock. [apps/api/src/llm-gateway/resolution/descriptors.ts:15-34] [apps/api/src/llm-gateway/resolution/descriptors.ts:49-67] [apps/api/src/llm-gateway/resolution/descriptors.ts:69-120]()

Sources: `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`, `apps/api/src/llm-gateway/resolution/descriptors.ts`

**Diagram: Bedrock BYOK metadata and model-ID handling**

```mermaid
flowchart LR
  Bearer["AWS_BEARER_TOKEN_BEDROCK"] --> Resolver["resolve-candidates.ts"]
  RegionSecret["AWS_REGION"] --> Resolver
  Resolver --> RegionURL["bedrockByokBaseUrl"]
  RegionURL --> Endpoint["bedrock-runtime region endpoint"]
  ModelId["Bedrock model ID"] --> Normalize["normalizeBedrockInferenceProfileRegion"]
  Normalize --> InvokeId["Region-aligned ID for invocation"]
  ModelId --> Strip["stripBedrockInferenceProfilePrefix"]
  Strip --> PricingId["Base ID for livePricing lookup"]
  PricingId --> Pricing["getModelPricing"]
```

Sources: `apps/api/src/llm-gateway/resolution/resolve-candidates.ts`, `apps/api/src/llm-gateway/resolution/descriptors.ts`

## Test coverage and behavioral contracts

The candidate-resolution tests mock project model access, account tiers, project secrets, session secret pools, shared provider secrets, Codex credential resolution, and provider-registry lookup. This isolates resolver behavior from those dependencies; the test comments specifically distinguish mocked secret-pool results from the integration test that covers usable gateway-secret SQL behavior. [apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts:5-20] [apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts:42-60] [apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts:134-145]()

Catalog tests check properties of the served model catalog, including explicit provider identity, model limits, and managed-model metadata. They also document that the runtime consumes the catalog without client-side limit backfill, making the server’s served limits significant. [apps/api/src/llm-gateway/models/catalog-models.test.ts:14-20] [apps/api/src/llm-gateway/models/catalog-models.test.ts:69-103] [apps/api/src/llm-gateway/models/catalog-models.test.ts:124-149]()

The descriptor tests cover Bedrock region normalization and pricing-prefix handling, including unchanged behavior for bare IDs and unsupported cases. [apps/api/src/llm-gateway/resolution/descriptors.test.ts:57-133]()

Sources: `apps/api/src/llm-gateway/resolution/resolve-candidates.test.ts`, `apps/api/src/llm-gateway/models/catalog-models.test.ts`, `apps/api/src/llm-gateway/resolution/descriptors.test.ts`

---

# Page: Sandbox Agent Daemon (kortixd)

# Sandbox Agent Daemon (kortixd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md](.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md)
- [apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts](apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts)
- [apps/api/src/projects/lib/compile-agent-config.test.ts](apps/api/src/projects/lib/compile-agent-config.test.ts)
- [apps/api/src/projects/lib/compile-agent-config.ts](apps/api/src/projects/lib/compile-agent-config.ts)
- [apps/api/src/projects/lib/session-runtime-env.test.ts](apps/api/src/projects/lib/session-runtime-env.test.ts)
- [apps/api/src/projects/lib/session-runtime-env.ts](apps/api/src/projects/lib/session-runtime-env.ts)
- [apps/api/src/projects/lib/sessions.ts](apps/api/src/projects/lib/sessions.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts](apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.test.ts](apps/api/src/projects/reaping/parked-runtime-verification.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.ts](apps/api/src/projects/reaping/parked-runtime-verification.ts)
- [apps/api/src/projects/reaping/stuck-provisioning.ts](apps/api/src/projects/reaping/stuck-provisioning.ts)
- [apps/api/src/projects/runtime-identity-park-ledger.test.ts](apps/api/src/projects/runtime-identity-park-ledger.test.ts)
- [apps/api/src/projects/runtime-identity.ts](apps/api/src/projects/runtime-identity.ts)
- [apps/api/src/projects/session-lifecycle/actions.ts](apps/api/src/projects/session-lifecycle/actions.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts)
- [apps/kortix-sandbox-agent-server/src/main.ts](apps/kortix-sandbox-agent-server/src/main.ts)

</details>



The Sandbox Agent Daemon (`kortixd`, located in `apps/kortix-sandbox-agent-server`) is the in-sandbox execution harness responsible for running agent loops, managing local file and git operations, enforcing security boundaries, and streaming turns back to the CompanyOS platform. It serves as the primary runtime coordinator inside each isolated sandbox environment.

For detailed information on specific subsystems, refer to the child pages:
- [pi Harness & Turn Streaming](#4.1)
- [Platform Tools & Managed Skills](#4.2)

---

## 1. Daemon Lifecycle, Entrypoint & Subcommands

The daemon entrypoint (`apps/kortix-sandbox-agent-server/src/main.ts`) initializes logging, loads configuration, resolves runtime harness assets, and starts the static preview web server and proxy router [apps/kortix-sandbox-agent-server/src/main.ts:11-43](). Before booting the full proxy and agent loop, the binary inspects command-line subcommands to handle specialized container operations such as acting as a git credential helper, warming package caches during image builds, or baking runtime state [apps/kortix-sandbox-agent-server/src/main.ts:45-109]().

### Title: Daemon Boot and Subcommand Routing
```mermaid
graph TD
    EntryPoint["main.ts [apps/kortix-sandbox-agent-server/src/main.ts:11]"] --> CheckCmd{Subcommand?}
    CheckCmd -- "git-credential" --> GitCred["runGitCredentialHelper [apps/kortix-sandbox-agent-server/src/main.ts:51]"]
    CheckCmd -- "warm-pi-packages" --> WarmPkg["warmPiSystemPackages [apps/kortix-sandbox-agent-server/src/main.ts:55]"]
    CheckCmd -- "bake-runtime-assets-state" --> BakeAssets["bakeRuntimeAssetsState [apps/kortix-sandbox-agent-server/src/main.ts:67]"]
    CheckCmd -- "management CLI" --> CliDispatch["dispatchCli [apps/kortix-sandbox-agent-server/src/main.ts:85]"]
    CheckCmd -- "default / serve" --> MainBoot["main [apps/kortix-sandbox-agent-server/src/main.ts:11]"]
    MainBoot --> StaticWeb["startStaticWebServer [apps/kortix-sandbox-agent-server/src/main.ts:34]"]
    MainBoot --> StartProxy["startProxy [apps/kortix-sandbox-agent-server/src/main.ts:37]"]
```
Sources: `apps/kortix-sandbox-agent-server/src/main.ts:11-110`

---

## 2. Proxy Authentication & Security Gates

The daemon proxy protects internal sandbox resources by enforcing strict request authentication [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:4-10](). The `/kortix/health` endpoint remains publicly accessible without credentials to allow health checks and container readiness probes [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:74-84](). All other routes require a valid `X-Kortix-User-Context` header signed with the sandbox token; missing or invalid tokens result in `401 Unauthorized` or `503 Service Unavailable` if unconfigured [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:4-10]().

Sources: `apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:1-161`

---

## 3. Runtime Environment & Agent Config Compilation

Before the sandbox daemon initiates its runtime loops, the API service compiles project configurations (`kortix.yaml`) into compiled agent sets (`KORTIX_COMPILED_AGENT_CONFIG`) and injects necessary environment variables such as `KORTIX_HARNESS=pi`, `KORTIX_PROJECT_ID`, and `KORTIX_SESSION_ID` [apps/api/src/projects/lib/session-runtime-env.ts:83-133](). The compiler parses agent prompts, permissions, and tools while converting invalid manifest sections into non-fatal issues [apps/api/src/projects/lib/compile-agent-config.ts:127-133]().

### Title: Runtime Configuration and Environment Compilation Pipeline
```mermaid
graph TD
    Manifest["kortix.yaml manifest"] --> Compile["compileAgentConfig [apps/api/src/projects/lib/compile-agent-config.ts:127]"]
    Compile --> AgentSet["CompiledAgentSet"]
    AgentSet --> EnvBuilder["buildSessionRuntimeEnv [apps/api/src/projects/lib/session-runtime-env.ts:83]"]
    EnvBuilder --> SandboxEnv["Sandbox Environment Vars (KORTIX_COMPILED_AGENT_CONFIG, KORTIX_HARNESS)"]
    SandboxEnv --> DaemonBoot["kortixd Daemon Startup [apps/kortix-sandbox-agent-server/src/main.ts:11]"]
```
Sources: `apps/api/src/projects/lib/session-runtime-env.ts:83-133`, `apps/api/src/projects/lib/compile-agent-config.ts:127-148`

---

## 4. Child Pages

For comprehensive technical documentation on the internal modules of `kortixd`, please proceed to the child pages:
- **[pi Harness & Turn Streaming](#4.1)** — Details on the pi runtime execution, subagents, session-log journals, and turn relay WebSocket/HTTP handlers.
- **[Platform Tools & Managed Skills](#4.2)** — Details on `kortix_*` platform tools, starter managed skills, and embedded template assets.

---

# Page: pi Harness & Turn Streaming

# pi Harness & Turn Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-29T003424Z-tests-never-touch-a-real-home-isolate-home-in-the-test-prelo.md](.agents/skills/learnings/entries/2026-09-29T003424Z-tests-never-touch-a-real-home-isolate-home-in-the-test-prelo.md)
- [.agents/skills/learnings/entries/2026-10-06T131757Z-probe-a-throwaway-postgres-on-the-tcp-endpoint-the-suite-use.md](.agents/skills/learnings/entries/2026-10-06T131757Z-probe-a-throwaway-postgres-on-the-tcp-endpoint-the-suite-use.md)
- [apps/api/src/__tests__/integration-session-ancestor-read.test.ts](apps/api/src/__tests__/integration-session-ancestor-read.test.ts)
- [apps/api/src/projects/lib/session-channel-env.ts](apps/api/src/projects/lib/session-channel-env.ts)
- [apps/api/src/projects/routes/turn-stream-handlers.ts](apps/api/src/projects/routes/turn-stream-handlers.ts)
- [apps/api/src/projects/routes/turn-stream-kind.ts](apps/api/src/projects/routes/turn-stream-kind.ts)
- [apps/api/src/projects/routes/turn-stream.test.ts](apps/api/src/projects/routes/turn-stream.test.ts)
- [apps/api/src/projects/routes/turn-stream.ts](apps/api/src/projects/routes/turn-stream.ts)
- [apps/cli/scripts/test.sh](apps/cli/scripts/test.sh)
- [apps/kortix-sandbox-agent-server/bunfig.toml](apps/kortix-sandbox-agent-server/bunfig.toml)
- [apps/kortix-sandbox-agent-server/scripts/test.sh](apps/kortix-sandbox-agent-server/scripts/test.sh)
- [apps/kortix-sandbox-agent-server/src/__tests__/file-import-route.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/file-import-route.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/preload-isolated-home.ts](apps/kortix-sandbox-agent-server/src/__tests__/preload-isolated-home.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/README.md](apps/kortix-sandbox-agent-server/src/harness/README.md)
- [apps/kortix-sandbox-agent-server/src/harness/contract/session-log.ts](apps/kortix-sandbox-agent-server/src/harness/contract/session-log.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts](apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts](apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/workflow.ts](apps/kortix-sandbox-agent-server/src/harness/pi/extensions/workflow.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts](apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts)
- [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts](apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts)
- [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts](apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts)
- [apps/kortix-sandbox-agent-server/src/routes/kortix/runtime.ts](apps/kortix-sandbox-agent-server/src/routes/kortix/runtime.ts)
- [apps/kortix-sandbox-agent-server/src/services/event-bus/kortix-event-bus.ts](apps/kortix-sandbox-agent-server/src/services/event-bus/kortix-event-bus.ts)
- [packages/api-contract/src/runtime-relay.ts](packages/api-contract/src/runtime-relay.ts)
- [scripts/hermetic-test-env.sh](scripts/hermetic-test-env.sh)
- [tests/bin/local.ts](tests/bin/local.ts)

</details>



## Purpose and scope

This page describes how `kortixd` selects and boots the pi harness, how pi’s in-process runtime represents a Kortix session, how subagents are spawned, and how session-log records and turn events flow between the daemon and `apps/api`. It covers the shared relay contract and the API’s `POST /:projectId/turn-stream` route. [apps/kortix-sandbox-agent-server/src/harness/README.md:1-13]() [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-17]() [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:1-12]() [apps/api/src/projects/routes/turn-stream.ts:1-39]()

Sources: [apps/kortix-sandbox-agent-server/src/harness/README.md:1-13]() [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-17]() [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:1-12]() [apps/api/src/projects/routes/turn-stream.ts:1-39]()

## System map: harness concepts to code entities

The runtime boundary is harness-neutral; the registered adapter described by the harness README is pi. `KORTIX_HARNESS` is read during configuration and provisioning sets it to `pi`; pi’s runtime is an in-process `Agent`, rather than a child daemon process. [apps/kortix-sandbox-agent-server/src/harness/README.md:3-13]() [apps/kortix-sandbox-agent-server/src/harness/README.md:41-50]() [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-17]()

**Diagram: Harness selection and runtime creation**

```mermaid
flowchart LR
    Env["KORTIX_HARNESS"] --> Load["loadConfig"]
    Load --> Resolve["resolveHarness"]
    Resolve --> Definition["piDefinition"]
    Definition --> Create["createPiHarnessService"]
    Create --> Runtime["PiRuntime / pi Agent"]
    Runtime --> Events["kortix.transcript.v1"]
    Runtime --> Models["KORTIX LLM gateway"]
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/README.md:3-13]() [apps/kortix-sandbox-agent-server/src/harness/README.md:41-50]() [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-17]()

### Harness selection and compatibility

The harness boundary documents `harness.ts` as the only module importing a concrete adapter. It resolves the implementation and exposes configuration, boot, and service creation; an unknown harness ID fails boot. The README says `pi`, legacy `opencode`, and an unset ID resolve to pi, while another ID fails. It also describes legacy-session restoration and harness history when a box that previously used OpenCode starts pi. [apps/kortix-sandbox-agent-server/src/harness/README.md:1-6]() [apps/kortix-sandbox-agent-server/src/harness/README.md:17-50]()

The documented model-routing default is Kortix’s `kortix` provider through the LLM gateway. Without the gateway environment, pi does not fall back to provider keys in the process environment; model setup fails and health reports pi down. The README separately documents Claude subscription models as an exception that changes the model step while keeping pi as the harness. [apps/kortix-sandbox-agent-server/src/harness/README.md:60-73]() [apps/kortix-sandbox-agent-server/src/harness/README.md:75-95]()

Sources: [apps/kortix-sandbox-agent-server/src/harness/README.md:1-6]() [apps/kortix-sandbox-agent-server/src/harness/README.md:17-50]() [apps/kortix-sandbox-agent-server/src/harness/README.md:60-95]()

### Boot sequencing

`runPi` is the pi boot entry point. The boot module’s documented order is to prepare host facilities, then load configuration and construct the runtime; starting the runtime builds an in-process object rather than spawning and probing a server. `startRuntimeAtBoot` retries a failed `lifecycle.start()` using the configured retry delays, then records a terminal runtime-start error if attempts are exhausted. [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:1-9]() [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:56-81]() [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:87-120]()

At the shown point in `runPi`, boot creates the project environment store, checks whether the agent environment directory is tmpfs, starts the egress shim, writes the agent environment file, and creates the runtime audit relay. The comments describe the audit relay as sanitizing runtime frames and spooling them until the API accepts them. [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:114-140]()

**Diagram: `runPi` boot path**

```mermaid
flowchart TD
    Run["runPi"] --> Env["createProjectEnvStore"]
    Env --> Egress["startEgressShim"]
    Egress --> AgentEnv["writeAgentEnvFile"]
    AgentEnv --> Audit["createRuntimeAuditRelay"]
    Audit --> Serve["Serve before slow work"]
    Serve --> Start["startRuntimeAtBoot"]
    Start --> Lifecycle["lifecycle.start"]
    Start --> Retry["BOOT_START_RETRY_DELAYS_MS"]
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:56-81]() [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:87-140]()

## pi runtime and turn execution

The pi runtime is described as one pi `Agent` inside the daemon process. Its tools operate on the sandbox filesystem and shell, model requests use the Kortix LLM gateway, and lifecycle events are emitted as Kortix session events using the `kortix.transcript.v1` wire format. A pi session corresponds to one Kortix session; the root ID is deterministic from the session ID so restart can resolve the root and restore its transcript. [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-9]()

The runtime runs inside pi-coding-agent’s `AgentSession`. pi extensions can load as pi extensions, while Kortix retains control over the model, tools, permission gate, and event format. Heavy pi dependencies load on `start()` rather than module import. [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:11-17]()

The runtime module imports the main implementation components that establish this boundary: `TranscriptStore` and `PiTurnEvents` for transcript and turn-event handling; `PermissionBroker` and `QuestionBroker` for interactive gates; model selection helpers; and `MessageIdClock`, `mintRootId`, and `mintChildId` for message/thread identity. These imports identify runtime responsibilities; their internal behavior is not shown in the provided excerpts. [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:64-80]()

**Diagram: Turn execution and event identity**

```mermaid
flowchart LR
    Prompt["Kortix session prompt"] --> Runtime["PiRuntime"]
    Runtime --> Agent["pi Agent in AgentSession"]
    Agent --> Model["kortix provider / LLM gateway"]
    Agent --> Tools["Kortix tools and permission gate"]
    Agent --> Transcript["TranscriptStore"]
    Agent --> TurnEvents["PiTurnEvents"]
    TurnEvents --> Wire["kortix.transcript.v1"]
    Wire --> Bus["kortixEventBus"]
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:1-17]() [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:64-80]()

The runtime excerpt also defines `parseCompiledAgentConfig`: empty input returns `null`; valid JSON objects are returned as compiled-agent configuration; invalid JSON or a non-object value is ignored, with invalid JSON logged. [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:83-98]()

Sources: [apps/kortix-sandbox-agent-server/src/harness/pi/runtime.ts:83-98]()

## Subagents

The pi `agent` tool is implemented in `extensions/subagents.ts`; `task` is a backward-compatible alias registered to the same handler. Its contract includes a description and prompt, optional named or inline agent configuration, a resumable `task_id`, a session mode, and background execution. The child session ID is placed in the tool part’s `metadata.sessionId`, and the returned text begins with `task_id: <id>`. [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:1-15]()

There are two session modes:

| Mode | Behavior |
|---|---|
| `separate` | Creates a separate Kortix session and sandbox linked to the parent; the child can outlive the current turn. |
| `same` | Runs a child pi agent in-process through `PiRuntime.spawnSession`, without a separate boot or sandbox. |

A call that requests a separate session but cannot be served by the control plane runs in the current session and reports that fallback. A `task_id` resumes the child in the mode in which it was created. [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:17-25]()

For separate sessions, `run_in_background` returns once the child exists; the API delivers the final report to the parent session when the child finishes. Its default depends on spawn context and depth: the documented default is background at depth zero, but foreground deeper in the tree and for workflow `agent()` calls. `task_stop` stops a child by ID or name. [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:27-35]()

A named child can be addressed through `send_message` and listed through `list_agents`. Reusing a name held by a finished child continues that child as a follow-up. `team: true` can create a teammate at depth zero when the feature flag allows it; teammates run in the background and are associated with the lead session. `fork: true` starts a child from a copy of the parent conversation and cannot be combined with teammate behavior. [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:37-51]()

Available named types include `general`, `explore`, and compiled agents whose mode is `subagent` or `all`, subject to the calling agent’s `permission.task` rule. Inline agents do not have a name to deny, but their tool calls remain subject to session tool rules. A `same` child cannot itself use `agent`/`task` or ask questions; a separate child can delegate up to the depth cap. [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:53-62]()

**Diagram: Subagent spawn paths**

```mermaid
flowchart TD
    Tool["agent / task"] --> Mode{"session"}
    Mode -->|"same"| SpawnSame["PiRuntime.spawnSession"]
    SpawnSame --> ChildAgent["In-process child pi agent"]
    Mode -->|"separate"| Control["Control plane available"]
    Control -->|"yes"| Cloud["cloudSpawnSession"]
    Cloud --> ChildSession["Separate Kortix session and sandbox"]
    Control -->|"no"| Fallback["Run in current session"]
    ChildSession --> Background{"run_in_background"}
    Background -->|"yes"| Report["API delivers final report to parent"]
    Background -->|"no"| Wait["Parent waits for child result"]
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:17-35]() [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/subagents.ts:53-62]()

## Session-log journal

The session-log journal pushes `kortix.session/2` records to the API’s session-log journal route. It reads changes from an adapter’s `SessionLogPort`, filters unchanged messages using native hashes and unchanged threads using JSON comparison, and keeps records dirty until the API acknowledges `(message_id, rev)`. Revisions are monotonic across daemon boots. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:1-11]()

The journal batches dirty records in order, with documented raw and compressed size limits. Oversized records are truncated for transport while the native store retains the full message. Turn end and daemon shutdown flush the journal, waiting up to three seconds for acknowledgement; unacknowledged work can continue retrying in the background. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:12-20]()

### Collection, acknowledgement, and recovery

The journal’s documented failure policy preserves dirty data for retry for network errors and selected HTTP statuses. It disables collection for the boot on 404 or 409. On a sequence conflict, it offsets exported sequence numbers above the known maximum and persists offsets in boot state; a restore clears them. A 413 reduces the batch limit, while a 400 can discard the specific invalid records identified by API issues. The native store remains the recovery source if an item is dropped from a journal attempt. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:21-49]()

**Diagram: Native session log to API acknowledgement**

```mermaid
sequenceDiagram
    participant Adapter as "SessionLogPort"
    participant Journal as "SessionLogJournal"
    participant Bus as "sessionLogEventBus"
    participant API as "POST /projects/:p/sessions/:s/log/journal"
    Adapter->>Journal: "changes()"
    Journal->>Journal: "hash and thread change detection"
    Journal->>Bus: "log.state / log.thread / log.message"
    Journal->>API: "ordered dirty batch"
    API-->>Journal: "acknowledged (message_id, rev)"
    Journal->>Journal: "clear acknowledged dirty records"
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:1-20]() [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:51-61]()

### Live log streaming and mid-turn durability

The journal publishes collection changes to `sessionLogEventBus()` for the v2 runtime-events stream, including session state, thread changes, message puts, and tombstones. It also translates v1 text-delta frames into `log.block.delta` events. The journal collects at startup, turn end, daemon stop, and—on pi—while a turn runs. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:51-61]()

For live turns, the journal folds v1 frames into temporary `log.message` puts on the v2 bus as messages or parts update. These live puts are separate from the dirty set. A new subscriber can receive a live snapshot of a message already streaming. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:63-81]()

The documented pi mid-turn collection interval is five seconds. It limits the amount of stored progress that can be lost if a box dies during a turn. A mid-turn record may represent a reply with open tool calls as `streaming`; later collection can replace it with a higher-revision record. [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:83-95]()

At boot, `runPi` creates a `SessionLogPort` using `createPiSessionLogPort` and starts the journal. The journal tests describe coverage for batching, hash filtering, HTTP fallback and retry behavior, bounded turn-end flush, and shutdown flush. [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:45-53]() [apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts:1-8]()

Sources: [apps/kortix-sandbox-agent-server/src/harness/shared/session-log-journal.ts:51-95]() [apps/kortix-sandbox-agent-server/src/harness/pi/boot.ts:45-53]() [apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts:1-8]()

## Turn relay: daemon to API

The shared `turn-relay.ts` module owns the callback route, request body, credential use, retries, and dead-token breaker for daemon turn callbacks. It is harness-independent: an adapter determines when a turn starts or ends and its identity; the shared relay handles delivery. Relays are bounded and no-op without control-plane configuration, except initial-turn calls, whose failures are handled by boot. [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:1-12]()

`postTurnStream` obtains `sandboxRelayContext()`, builds a body with the session ID and frame, and POSTs it to the workspace’s `turn-stream` route with a bearer token and request timeout. `claimInitialTurn` is memoized within the daemon process, retries network errors and server errors up to three times, and parses a successful response into a claim containing the prompt, turn token, and message ID. `relayTurnAccepted` reports acceptance using the runtime session ID, message ID, and token. [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:30-43]() [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:45-120]()

The shared wire contract defines daemon lifecycle kinds including `initial_turn_claim`, `turn_accepted`, `turn_abandoned`, `runtime_session`, `turn_begin`, `end`, `steer_read`, and `steer_dropped`. The same `TurnStreamRelayBodySchema` accepts content fields used by `step` and `answer` senders, including text, details, output, sources, blocks, cards, and forms. [packages/api-contract/src/runtime-relay.ts:12-67]()

**Diagram: Relay wire from daemon functions to API route**

```mermaid
flowchart LR
    Claim["claimInitialTurn"] --> Post["postTurnStream"]
    Accepted["relayTurnAccepted"] --> Post
    RuntimeSession["relayRuntimeSession"] --> Post
    Post --> Route["POST /workspaces/:projectId/turn-stream"]
    Route --> Sleeve["registerTurnStreamRoutes"]
    Sleeve --> Kind["turn-stream-kind normalization"]
    Kind --> Handler["turn-stream-handlers"]
    Contract["TurnStreamRelayBodySchema"] -. "wire shape" .-> Post
    Contract -. "wire shape" .-> Route
```

Sources: [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:30-43]() [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:45-140]() [packages/api-contract/src/runtime-relay.ts:12-67]() [apps/api/src/projects/routes/turn-stream.ts:32-51]()

Sources: [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:30-43]() [apps/kortix-sandbox-agent-server/src/harness/shared/turn-relay.ts:45-140]() [packages/api-contract/src/runtime-relay.ts:12-67]() [apps/api/src/projects/routes/turn-stream.ts:32-51]()

## API `turn-stream` route

`registerTurnStreamRoutes()` registers `POST /{workspaceId}/turn-stream`. The route parses JSON, normalizes the kind for request context, requires `session_id`, and distinguishes a session-sandbox credential from a project/user caller. For a sandbox credential, it verifies that the sandbox belongs to the project and is in a permitted status. For a project/user caller, it loads the project with read access, applies the connector-write capability gate to kinds that require it, and verifies that the session is visible. [apps/api/src/projects/routes/turn-stream.ts:32-39]() [apps/api/src/projects/routes/turn-stream.ts:40-73]() [apps/api/src/projects/routes/turn-stream.ts:75-138]()

The route delegates per-kind work to `turn-stream-handlers.ts`. That module describes the route file as the shared “sleeve” for body parsing, kind normalization, and credential scopes; handlers receive the body after dispatch. `requireSandboxCredential` is a shared guard for upward-lifecycle operations that require the sandbox’s own credential. [apps/api/src/projects/routes/turn-stream.ts:15-29]() [apps/api/src/projects/routes/turn-stream.ts:32-39]() [apps/api/src/projects/routes/turn-stream-handlers.ts:1-8]() [apps/api/src/projects/routes/turn-stream-handlers.ts:91-104]()

`claimInitialTurn` in the handlers requires a sandbox credential. It reads the initial prompt from turn-stream metadata and finds an active turn in the delivering state; when the prompt or delivering turn is unavailable, it returns `initial_turn: null` while including the runtime session pin. The handler also checks the delivering record’s message ID before constructing a claim. [apps/api/src/projects/routes/turn-stream-handlers.ts:106-149]()

The handler module imports collaborators for relay delivery, turn lifecycle, notifications, inbox consumption, session lifecycle, and subagent reporting. The shown excerpt identifies these collaborators but does not expose the complete per-kind handler behavior. [apps/api/src/projects/routes/turn-stream-handlers.ts:15-51]()

**Diagram: API request path and authorization branches**

```mermaid
flowchart TD
    Request["POST /:workspaceId/turn-stream"] --> Parse["Parse JSON and session_id"]
    Parse --> Caller{"Credential type"}
    Caller -->|"sandbox"| Scope["Check sandbox project, account, and status"]
    Caller -->|"project / user"| Project["loadProjectForUser"]
    Project --> Connector{"Kind needs connector.write?"}
    Connector -->|"yes"| Capability["assertProjectCapability"]
    Connector -->|"no"| Visible["loadVisibleSession"]
    Capability --> Visible
    Scope --> Dispatch["Normalize kind and dispatch"]
    Visible --> Dispatch
    Dispatch --> Handlers["turn-stream-handlers"]
```

Sources: [apps/api/src/projects/routes/turn-stream.ts:32-39]() [apps/api/src/projects/routes/turn-stream.ts:61-73]() [apps/api/src/projects/routes/turn-stream.ts:75-138]() [apps/api/src/projects/routes/turn-stream.ts:15-29]()

### Content relay helpers

`relayAnswerText` trims the raw answer and converts generative UI content to Markdown before it is relayed to Slack or Teams. `relayTextRejection` rejects empty text; if non-empty raw content renders to nothing, it returns a rejection reason identifying an unrenderable generative UI block. [apps/api/src/projects/routes/turn-stream-handlers.ts:53-73]()

Sources: [apps/api/src/projects/routes/turn-stream-handlers.ts:53-73]()

## Testing and behavioral boundaries

The pi harness test is described as black-box coverage through the daemon’s HTTP surface. It uses a local OpenAI-compatible fake that streams scripted SSE responses to exercise pi’s model path, agent loop, bash tool, v1 wire, sequenced event stream, and control-plane probes. [apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts:1-10]() [apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts:82-120]()

The API route test characterizes the multiplexed `POST /:projectId/turn-stream` relay by asserting responses and recorded collaborator calls. Its described scope includes per-kind status and body behavior, sandbox-credential walls, and turn-end settlement; database and side-effecting collaborators are mocked. [apps/api/src/projects/routes/turn-stream.test.ts:1-15]()

The journal tests use a fake adapter and fake API while exercising the real journal and `SessionLogPort` shape. The documented coverage includes batching, hash filtering, 404/409 behavior, retry backoff, bounded flushing before turn-end relay, and shutdown flushing. [apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts:1-8]()

Sources: [apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts:1-10]() [apps/kortix-sandbox-agent-server/src/__tests__/pi-harness.test.ts:82-120]() [apps/api/src/projects/routes/turn-stream.test.ts:1-15]() [apps/kortix-sandbox-agent-server/src/__tests__/session-log-journal.test.ts:1-8]()

---

# Page: Platform Tools & Managed Skills

# Platform Tools & Managed Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/connectors/notify-session.test.ts](apps/api/src/connectors/notify-session.test.ts)
- [apps/api/src/connectors/notify-session.ts](apps/api/src/connectors/notify-session.ts)
- [apps/cli/src/__tests__/billing-command.test.ts](apps/cli/src/__tests__/billing-command.test.ts)
- [apps/cli/src/__tests__/prompts-characterization.test.ts](apps/cli/src/__tests__/prompts-characterization.test.ts)
- [apps/cli/src/__tests__/scaffold.test.ts](apps/cli/src/__tests__/scaffold.test.ts)
- [apps/cli/src/agents.ts](apps/cli/src/agents.ts)
- [apps/cli/src/api/browser-auth.ts](apps/cli/src/api/browser-auth.ts)
- [apps/cli/src/banner.ts](apps/cli/src/banner.ts)
- [apps/cli/src/commands/apps.ts](apps/cli/src/commands/apps.ts)
- [apps/cli/src/commands/billing-costs.ts](apps/cli/src/commands/billing-costs.ts)
- [apps/cli/src/commands/billing.ts](apps/cli/src/commands/billing.ts)
- [apps/cli/src/commands/init.ts](apps/cli/src/commands/init.ts)
- [apps/cli/src/prompts.ts](apps/cli/src/prompts.ts)
- [apps/cli/src/scaffold.ts](apps/cli/src/scaffold.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.test.ts](packages/sdk/src/core/session-log/turns/agent-runs.test.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.ts](packages/sdk/src/core/session-log/turns/agent-runs.ts)
- [packages/sdk/src/core/session-log/turns/segments.test.ts](packages/sdk/src/core/session-log/turns/segments.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.test.ts](packages/sdk/src/core/turns/segments/segment-turn.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.ts](packages/sdk/src/core/turns/segments/segment-turn.ts)
- [packages/sdk/src/core/turns/segments/sign-in-call.ts](packages/sdk/src/core/turns/segments/sign-in-call.ts)
- [packages/sdk/src/core/turns/segments/work-split.test.ts](packages/sdk/src/core/turns/segments/work-split.test.ts)
- [packages/sdk/src/core/turns/segments/work-split.ts](packages/sdk/src/core/turns/segments/work-split.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.test.ts](packages/sdk/src/core/turns/tools/connector-sign-in.test.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.ts](packages/sdk/src/core/turns/tools/connector-sign-in.ts)
- [packages/sdk/src/core/turns/tools/index.ts](packages/sdk/src/core/turns/tools/index.ts)
- [packages/starter/scripts/generate-embedded.ts](packages/starter/scripts/generate-embedded.ts)
- [packages/starter/src/__tests__/embedded.test.ts](packages/starter/src/__tests__/embedded.test.ts)
- [packages/starter/src/embedded.generated.json](packages/starter/src/embedded.generated.json)
- [packages/starter/src/index.test.ts](packages/starter/src/index.test.ts)
- [packages/starter/src/index.ts](packages/starter/src/index.ts)
- [packages/starter/src/root-fallback.test.ts](packages/starter/src/root-fallback.test.ts)
- [packages/starter/templates/base/kortix.yaml](packages/starter/templates/base/kortix.yaml)
- [packages/starter/templates/managed/skills/kortix-apps/SKILL.md](packages/starter/templates/managed/skills/kortix-apps/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-connectors/SKILL.md](packages/starter/templates/managed/skills/kortix-connectors/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/SKILL.md](packages/starter/templates/managed/skills/kortix-system/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md](packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md)
- [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md](packages/starter/templates/managed/skills/kortix-system/references/scheduling.md)
- [packages/ui/src/session/thread/session-chat.tsx](packages/ui/src/session/thread/session-chat.tsx)
- [packages/ui/src/session/thread/transcript.tsx](packages/ui/src/session/thread/transcript.tsx)
- [packages/ui/src/session/tool/tools/bash-tool.test.tsx](packages/ui/src/session/tool/tools/bash-tool.test.tsx)

</details>



## Purpose and scope

This page describes the `kortix_*` platform-tool boundary in `kortixd`, the distinction between live managed skills and repository-scaffolded skills, and how `@kortix/starter` packages starter files for source and compiled environments. It focuses on behavior visible in the supplied code and tests. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [packages/starter/src/index.ts:1-15](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16]()

Sources: [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [packages/starter/src/index.ts:1-15](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16]()

## Platform tools: registration and command boundary

`kortix_*` platform tools are distinct from the agent’s ordinary tools: the test suite verifies that `loadTools(null, undefined)` does not return platform tools, while a config containing `kortix_tools: ['kortix_agents', 'kortix_usage']` returns those named tools but not `kortix_people`. The same test verifies that `PLATFORM_TOOLS` includes `kortix_change_requests`. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:47-56]()

The tests exercise each tool through `runTool`, passing the selected `PLATFORM_TOOLS[name]`, the tool name, arguments, and a context containing a session ID, agent name, working directory, environment, and abort signal. They replace the `kortix` executable on `PATH` with a fake command that records its arguments and supplies scripted JSON responses. This tests the CLI boundary rather than calling a live Kortix service. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:19-36]()

| Code entity | Role evidenced by the supplied code |
|---|---|
| `loadTools` | Produces the tools made available for a project configuration; the test covers absence of a `kortix_tools` key and explicit tool selection. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:47-56]() |
| `PLATFORM_TOOLS` | Registry used by the test to select a platform tool and confirmed to contain `kortix_change_requests`. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:6-7](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:33-36](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:55-56]() |
| `runTool` | Invoked by the test with the selected tool definition, arguments, and execution context. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:33-36]() |
| `runKortix` | Imported from `services/tools/platform/platform` and used by the tested `kortix_schedules` implementation to execute CLI commands. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:6-8](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:20-22](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:141-152]() |

Sources: [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:6-15](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:19-56](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:20-22](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:141-152]()

### Agent tool configuration to CLI invocation

The platform-tool test documents the intended process boundary: a fake `kortix` on `PATH` records every argv and responds to the command shape used by the real CLI, which returns JSON under `--json` and uses `KORTIX_ERROR_FORMAT=json`. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15]()

The `kortix_schedules` module describes its actions as one or two `kortix` commands. It routes command execution through `runKortix`, checks the process exit code, parses stdout as JSON, and returns a failure result if parsing yields no JSON. For a recognized feature-disabled sentence on stderr, it produces an instruction to ask the person or a workspace admin to enable the feature. [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:14-18](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:136-153]()

**Diagram: From agent tool selection to the `kortix` process**

```mermaid
flowchart LR
  Config["My Kortix config: kortix_tools"] --> Load["loadTools"]
  Load --> Registry["PLATFORM_TOOLS"]
  Registry --> Invoke["runTool"]
  Invoke --> Schedule["kortix_schedules"]
  Schedule --> Runner["runKortix"]
  Runner --> CLI["kortix process on PATH"]
  CLI --> JSON["stdout JSON"]
  CLI --> Error["stderr and exit code"]
  JSON --> Result["parseJson and tool result"]
  Error --> Result
```

Sources: [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:33-56](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:14-22](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:136-153]()

### Tool safety and scheduling model

`kortix_schedules` declares action names for follow-up scheduling, event wake-ups, listing and managing schedules, and automation-related operations. Its module comments state that model-chosen values pass through `cliArgProblem` and that flag values are passed as `--flag=value`; these are documented as protections against CWE-88 argument injection. [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:14-18](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:23-44]()

The module distinguishes a `follow_up` loop, which brings the current session back on a schedule, from `wake_on` triggers, which wake the current session for events such as a merged change request, webhook, connector event, or App event. It also describes `create` with an agent as scheduling a new session of that agent. These schedules and triggers are described as runtime database rows that take effect without changing project files. [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:1-18]()

The managed `kortix-system` skill provides the corresponding operating guidance: after an action whose result arrives later, set up a wake-up before ending the turn, choose an event signal when available, add a fallback loop when that event may not arrive, and remove the wake-ups when the work is done. The detailed playbook also says not to schedule a wake-up for work that finishes in the current turn, hand-offs, workflows, or work the person asked not to track. [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:8-15](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:17-36](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:58-71]()

**Diagram: Scheduling concepts mapped to code names**

```mermaid
flowchart TD
  Tool["kortix_schedules"] --> Follow["follow_up"]
  Tool --> Wake["wake_on"]
  Tool --> Create["create with agent"]
  Follow --> Loop["kortix loop"]
  Wake --> Triggers["kortix triggers add"]
  Triggers --> CR["cr_merged"]
  Triggers --> Webhook["webhook"]
  Triggers --> Connector["connector_event"]
  Triggers --> App["app_event"]
  Loop --> Runtime["runtime database row"]
  Triggers --> Runtime
  Create --> Session["new session of an agent"]
```

Sources: [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:1-18](); [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts:23-44](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:8-36]()

## Managed skills: live platform knowledge and repository files

The `kortix-system` skill’s header identifies it as a skill for understanding Kortix and changing a workspace from a session. Its description names topics including change requests, the in-sandbox `kortix` CLI, credentials, scheduling, the session computer, sandbox templates, the `pi` runtime, and `kortix.yaml`. [packages/starter/templates/managed/skills/kortix-system/SKILL.md:1-4]()

The skill distinguishes platform-served `kortix-*` skills from copies in the repository: it states that these skills come from the deployed platform, update in a running session, and should not be edited or committed as repository copies. It documents `kortix system-skills` and `kortix system-skills get <name>` for listing and retrieving skill material, and `kortix system-skills file <name> <path>` for retrieving a reference file. [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16]()

That live-skill model coexists with scaffolded files. The CLI scaffold test describes `skills/kortix-cli/SKILL.md` as the only managed skill scaffolded into a repository and says the rest of the `kortix-*` family lives under `templates/managed/` and is injected at boot. The same test lists `skills/kortix-cli/SKILL.md` among the expected base scaffold paths. [apps/cli/src/__tests__/scaffold.test.ts:10-19]()

| Skill surface | What the supplied code says |
|---|---|
| Platform-served `kortix-*` skills | Served by the deployed platform, update in a running session, and should not be edited or committed as copies. [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16]() |
| `templates/managed/` | Holds the managed-skill family that the CLI scaffold test says is injected at boot. [apps/cli/src/__tests__/scaffold.test.ts:10-16]() |
| `skills/kortix-cli/SKILL.md` | The managed skill that the scaffold test identifies as the one written into a repository. [apps/cli/src/__tests__/scaffold.test.ts:10-19]() |
| Optional skill lookup | `kortix system-skills` lists skills; `get` returns a `SKILL.md` and reference paths; `file` retrieves an individual reference. [packages/starter/templates/managed/skills/kortix-system/SKILL.md:11-16]() |

**Diagram: Skill delivery paths**

```mermaid
flowchart LR
  Managed["templates/managed/skills/kortix-system/SKILL.md"] --> Generator["packages/starter/src/index.ts"]
  Managed --> Live["Deployed platform: kortix-* skills"]
  Live --> Session["Running session"]
  Session --> Lookup["kortix system-skills"]
  Lookup --> Get["kortix system-skills get"]
  Lookup --> File["kortix system-skills file"]
  Scaffold["apps/cli/src/scaffold.ts"] --> Repo["Repository scaffold"]
  Repo --> CLI["skills/kortix-cli/SKILL.md"]
```

Sources: [packages/starter/src/index.ts:11-15](); [packages/starter/src/index.ts:76-85](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16](); [apps/cli/src/__tests__/scaffold.test.ts:10-19]()

### `kortix-system` as runtime guidance

The supplied skill describes a workspace as a Git repository with `kortix.yaml` at its root and a session as one unit of agent work with one sandbox and one Git branch. It tells the agent to use the `kortix` CLI for Kortix cloud state, while using Git and file tools for files and commits. [packages/starter/templates/managed/skills/kortix-system/SKILL.md:18-33](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:85-97]()

For long-running work, the scheduling reference says to plan the work, delegate suitable parts, set wake-ups for external waits, and keep state outside the model context in a status file such as `out/status.md`. It instructs the waking turn to check and record outcomes, then remove the loop and session trigger once the stop condition holds or the end date passes. [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:98-124](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:58-66]()

Sources: [packages/starter/templates/managed/skills/kortix-system/SKILL.md:18-33](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:85-97](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:58-71](); [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md:98-124]()

## Starter templates and embedded files

`@kortix/starter` defines starter templates as a shared base directory plus optional template layers. `getStarterFiles()` returns repository-relative `{ path, content }` records for callers such as the API create-repo flow and `kortix init`; the package comments describe those callers as responsible for committing to GitHub, writing to disk, or rendering a preview. [packages/starter/src/index.ts:1-15]()

The package defines `STARTER_TEMPLATE_IDS` as `minimal` and `general-knowledge-worker`, with `general-knowledge-worker` as the default. Its comments describe `minimal` as an internal base-only build used when a project seed needs the canonical base without the general knowledge skills; it is not surfaced in the create-project UI, mobile, or `kortix init` prompt. [packages/starter/src/index.ts:38-54]()

`normalizeStarterTemplateId()` accepts a known template ID and otherwise returns the default. `getStarterFiles()` resolves the project name, defaults `repoFullName` to `your-org/your-repo`, normalizes the template ID, and begins with the `base` root; for non-`minimal` templates it adds the `general-knowledge-worker` root. Later roots can override a base file at the same path. [packages/starter/src/index.ts:115-120](); [packages/starter/src/index.ts:144-163]()

The package imports `embedded.generated.json` as a static snapshot. Its comments explain that source checkouts walk the on-disk template tree, while the snapshot is used as a fallback when files are absent, including in compiled binaries where the template files do not survive `bun build --compile`. [packages/starter/src/index.ts:22-29]()

| Entity | Purpose |
|---|---|
| `StarterFile` | Represents a POSIX-separated, repo-relative path and its UTF-8 content after placeholder resolution. [packages/starter/src/index.ts:31-36]() |
| `StarterVars` | Supplies `projectName`, optional `repoFullName`, and optional starter template ID. [packages/starter/src/index.ts:66-74]() |
| `DEFAULT_STARTER_TEMPLATE_ID` | Names `general-knowledge-worker` as the default. [packages/starter/src/index.ts:49-55]() |
| `normalizeStarterTemplateId` | Falls back to the default for unsupported values. [packages/starter/src/index.ts:115-120]() |
| `getStarterFiles` | Resolves template variables and assembles the selected template roots. [packages/starter/src/index.ts:144-163]() |
| `EMBEDDED_STARTER` | Holds the imported embedded snapshot as a map of template names to file lists. [packages/starter/src/index.ts:22-29]() |

**Diagram: Template resolution and embedded fallback**

```mermaid
flowchart TD
  Caller["API create-repo flow or kortix init"] --> Vars["StarterVars"]
  Vars --> Normalize["normalizeStarterTemplateId"]
  Normalize --> Get["getStarterFiles"]
  Get --> Base["templates/base"]
  Get --> GKW["templates/general-knowledge-worker"]
  Base --> Files["StarterFile records"]
  GKW --> Files
  Embedded["embedded.generated.json"] --> Snapshot["EMBEDDED_STARTER"]
  Snapshot --> Fallback["Compiled-binary fallback"]
  Files --> Output["Sorted, resolved starter files"]
  Fallback --> Output
```

Sources: [packages/starter/src/index.ts:1-15](); [packages/starter/src/index.ts:22-29](); [packages/starter/src/index.ts:31-36](); [packages/starter/src/index.ts:49-55](); [packages/starter/src/index.ts:115-163]()

### Embedded template content and scaffold behavior

The embedded snapshot includes a base `kortix.yaml` and `agents/worker.md`; the visible snapshot text describes the manifest as a workspace manifest and the worker prompt as the general-purpose agent. The generated JSON file is a one-line serialized snapshot, so its content is consumed through the typed import and template-resolution code rather than through an independently described runtime API. [packages/starter/src/embedded.generated.json:1-1](); [packages/starter/src/index.ts:22-36]()

The starter tests verify that `getStarterFiles()` returns nonempty files, uses relative POSIX paths, sorts results by path, produces unique paths, interpolates `projectName`, and is deterministic for repeated calls. They also verify that `kortix.yaml` is included and that `general-knowledge-worker` includes at least the paths provided by `minimal`. [packages/starter/src/index.test.ts:61-88](); [packages/starter/src/index.test.ts:89-98](); [packages/starter/src/index.test.ts:122-140](); [packages/starter/src/index.test.ts:148-167](); [packages/starter/src/index.test.ts:158-162]()

The scaffold tests verify that the default scaffold includes base files and general-knowledge-worker skill paths, while `minimal` writes only the shared starter paths and omits those sampled domain skills. They also verify that `preserveExisting` leaves pre-existing files untouched and reports them as skipped. [apps/cli/src/__tests__/scaffold.test.ts:10-28](); [apps/cli/src/__tests__/scaffold.test.ts:60-85](); [apps/cli/src/__tests__/scaffold.test.ts:87-106](); [apps/cli/src/__tests__/scaffold.test.ts:108-126]()

Sources: [packages/starter/src/embedded.generated.json:1-1](); [packages/starter/src/index.ts:22-36](); [packages/starter/src/index.test.ts:61-98](); [packages/starter/src/index.test.ts:122-167](); [apps/cli/src/__tests__/scaffold.test.ts:10-28](); [apps/cli/src/__tests__/scaffold.test.ts:60-126]()

## Operational boundaries

A repository-scaffolded skill and a platform-served managed skill have different lifecycles. The supplied tests identify `skills/kortix-cli/SKILL.md` as the scaffolded managed skill, while the `kortix-system` documentation says deployed `kortix-*` skills are served live and should not be copied into or edited in a repository. [apps/cli/src/__tests__/scaffold.test.ts:10-19](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16]()

Similarly, a `kortix_*` platform tool is an explicitly configured tool surfaced through the tool loader, while its scheduling implementation delegates operations through the `kortix` CLI process. The test suite’s fake executable provides a reproducible way to check argv formation and JSON/error handling without exercising a live platform. [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:19-36](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:47-56]()

Sources: [apps/cli/src/__tests__/scaffold.test.ts:10-19](); [packages/starter/templates/managed/skills/kortix-system/SKILL.md:5-16](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:10-15](); [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts:19-56]()

---

# Page: Client Packages

# Client Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk/README.md](packages/sdk/README.md)

</details>



## Purpose and scope

Client packages provide the shared entry points through which host applications and agent code interact with Kortix APIs and runtime capabilities. The SDK is described as the typed data layer for REST and agent-runtime calls; it owns Kortix-specific types and is intended to be the single package imported by host apps.[packages/sdk/README.md:3-8]() This parent page maps the client-package topics; see the child pages for implementation details.

Sources: [packages/sdk/README.md:3-8]()

## Package relationships

The client-package area is organized around four concerns: SDK clients, React session integration, API contracts and shared packages, and UI components and translations. The SDK’s intended role is to give host applications one client surface, while its own transcript format avoids requiring a harness SDK.[packages/sdk/README.md:3-8]()

| Topic | Role in the client-package overview | Details |
|---|---|---|
| SDK core and REST clients | Typed client surface for Kortix REST and agent-runtime calls | [SDK Core & REST Clients](#5.1) |
| SDK React and session sync | React hooks and session synchronization | [SDK React & Session Sync](#5.2) |
| API contract and shared packages | Shared schemas, serializers, and utilities | [API Contract & Shared Packages](#5.3) |
| UI component library and i18n | UI exports, session rendering, and localization | [UI Component Library & i18n](#5.4) |

Sources: [packages/sdk/README.md:3-8]()

### Host applications and the SDK

The README presents `createKortix` as the client entry point for both a host application and code running inside a Kortix sandbox. For a host, callers provide a backend URL and token getter; in a sandbox, the client can read `KORTIX_API_URL` and `KORTIX_TOKEN` from its environment.[packages/sdk/README.md:27-44]() For the client facade, REST clients, handles, and authentication details, see [SDK Core & REST Clients](#5.1).

Sources: [packages/sdk/README.md:27-44]()

**Diagram: Host and sandbox entry points mapped to SDK entities**

```mermaid
flowchart LR
    Host["Host application"] --> CreateHost["createKortix({ backendUrl, getToken })"]
    Sandbox["Kortix sandbox"] --> CreateSandbox["createKortix()"]
    CreateSandbox --> Env["KORTIX_API_URL + KORTIX_TOKEN"]
    CreateHost --> Client["Kortix client"]
    Env --> Client
    Client --> Workspaces["kortix.workspaces.list()"]
    Client --> ProjectSessions["kortix.project(projectId).sessions.list()"]
```

Sources: [packages/sdk/README.md:27-44]()

### Connectors as a shared client capability

The SDK exposes connector operations through top-level or project-scoped handles. The README lists catalog, search, describe, call, account, and attachment-upload operations, and notes that connector credentials remain server-side rather than entering the sandbox.[packages/sdk/README.md:46-79]() This illustrates how the SDK client surface can connect application or agent code to external systems without exposing provider credentials in that code.[packages/sdk/README.md:46-79]() For contract and shared-package details, see [API Contract & Shared Packages](#5.3).

Sources: [packages/sdk/README.md:46-79]()

**Diagram: Connector flow mapped to SDK entities**

```mermaid
flowchart LR
    Caller["Host or agent code"] --> Handle["kortix.project(projectId).connectors"]
    Handle --> Catalog["catalog() / tools() / search()"]
    Handle --> Describe["describe(action)"]
    Handle --> Call["call(action, args)"]
    Handle --> Upload["uploadAttachment(bytes, options)"]
    Call --> Server["Kortix server-side connector handling"]
    Upload --> Ref["{ $kortix_attachment: id }"]
    Ref --> Call
    Server --> Provider["Connector provider"]
```

Sources: [packages/sdk/README.md:46-79]()

### React, contracts, and UI

The remaining child pages cover React session hooks and synchronization, API-contract and shared packages, and the UI component library with translations and locale catalogs. These topics complement the SDK client surface by addressing application integration, shared data definitions, and presentation. For details, see [SDK React & Session Sync](#5.2), [API Contract & Shared Packages](#5.3), and [UI Component Library & i18n](#5.4).

Sources: [packages/sdk/README.md:3-8]()

---

# Page: SDK Core & REST Clients

# SDK Core & REST Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-29T112536Z-mark-required-json-bodies-required-in-openapi-routes.md](.agents/skills/learnings/entries/2026-09-29T112536Z-mark-required-json-bodies-required-in-openapi-routes.md)
- [.agents/skills/learnings/entries/2026-10-01T065538Z-after-clearing-one-packages-lane-red-run-the-whole-lane-loca.md](.agents/skills/learnings/entries/2026-10-01T065538Z-after-clearing-one-packages-lane-red-run-the-whole-lane-loca.md)
- [.agents/skills/learnings/entries/2026-10-01T065538Z-never-put-a-per-request-gotrue-call-on-the-auth-hot-path-wit.md](.agents/skills/learnings/entries/2026-10-01T065538Z-never-put-a-per-request-gotrue-call-on-the-auth-hot-path-wit.md)
- [.agents/skills/learnings/entries/2026-10-22T184919Z-serve-every-model-its-real-limits-never-cap-a-window-or-a-co.md](.agents/skills/learnings/entries/2026-10-22T184919Z-serve-every-model-its-real-limits-never-cap-a-window-or-a-co.md)
- [.agents/skills/learnings/entries/2026-10-31T172222Z-catch-malformed-jwt-signature-decoding-at-the-verification-b.md](.agents/skills/learnings/entries/2026-10-31T172222Z-catch-malformed-jwt-signature-decoding-at-the-verification-b.md)
- [.github/workflows/catalog-refresh.yml](.github/workflows/catalog-refresh.yml)
- [.github/workflows/deploy-api-router-dev.yml](.github/workflows/deploy-api-router-dev.yml)
- [.github/workflows/i18n-catalogs.yml](.github/workflows/i18n-catalogs.yml)
- [apps/api/scripts/refresh-codex-seed.ts](apps/api/scripts/refresh-codex-seed.ts)
- [apps/api/src/__tests__/integration-jwt-session-liveness.test.ts](apps/api/src/__tests__/integration-jwt-session-liveness.test.ts)
- [apps/api/src/__tests__/integration-refresh-replay.test.ts](apps/api/src/__tests__/integration-refresh-replay.test.ts)
- [apps/api/src/__tests__/unit-auth-email-cooldown.test.ts](apps/api/src/__tests__/unit-auth-email-cooldown.test.ts)
- [apps/api/src/__tests__/unit-auth-headless.test.ts](apps/api/src/__tests__/unit-auth-headless.test.ts)
- [apps/api/src/__tests__/unit-auth-logout-revocation.test.ts](apps/api/src/__tests__/unit-auth-logout-revocation.test.ts)
- [apps/api/src/__tests__/unit-auth-mfa.test.ts](apps/api/src/__tests__/unit-auth-mfa.test.ts)
- [apps/api/src/__tests__/unit-jwt-es256-liveness.test.ts](apps/api/src/__tests__/unit-jwt-es256-liveness.test.ts)
- [apps/api/src/__tests__/unit-jwt-hs256-local.test.ts](apps/api/src/__tests__/unit-jwt-hs256-local.test.ts)
- [apps/api/src/auth/headless.ts](apps/api/src/auth/headless.ts)
- [apps/api/src/auth/index.ts](apps/api/src/auth/index.ts)
- [apps/api/src/llm-gateway/models/codex-models.test.ts](apps/api/src/llm-gateway/models/codex-models.test.ts)
- [apps/api/src/llm-gateway/models/codex-models.ts](apps/api/src/llm-gateway/models/codex-models.ts)
- [apps/api/src/shared/jwt-liveness.ts](apps/api/src/shared/jwt-liveness.ts)
- [apps/api/src/shared/jwt-verify.ts](apps/api/src/shared/jwt-verify.ts)
- [apps/cli/src/self-host/assets/supabase/docker-compose.yml](apps/cli/src/self-host/assets/supabase/docker-compose.yml)
- [apps/cli/src/self-host/assets/supabase/upstream-lock.json](apps/cli/src/self-host/assets/supabase/upstream-lock.json)
- [apps/kortix-sandbox-agent-server/README.md](apps/kortix-sandbox-agent-server/README.md)
- [apps/kortix-sandbox-agent-server/scripts/local.ts](apps/kortix-sandbox-agent-server/scripts/local.ts)
- [apps/web/content/docs/audit-actions.mdx](apps/web/content/docs/audit-actions.mdx)
- [apps/web/src/app/[locale]/(auth)/auth/email-cooldown-actions.test.ts](apps/web/src/app/[locale]/(auth)/auth/email-cooldown-actions.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.test.ts](apps/web/src/components/iam/audit-display-helpers.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.ts](apps/web/src/components/iam/audit-display-helpers.ts)
- [apps/web/src/components/iam/audit-http-routes.generated.ts](apps/web/src/components/iam/audit-http-routes.generated.ts)
- [apps/web/src/components/iam/audit-tab.tsx](apps/web/src/components/iam/audit-tab.tsx)
- [apps/web/translations/de.json](apps/web/translations/de.json)
- [apps/web/translations/en.json](apps/web/translations/en.json)
- [apps/web/translations/es.json](apps/web/translations/es.json)
- [apps/web/translations/fr.json](apps/web/translations/fr.json)
- [apps/web/translations/it.json](apps/web/translations/it.json)
- [apps/web/translations/ja.json](apps/web/translations/ja.json)
- [apps/web/translations/pt.json](apps/web/translations/pt.json)
- [apps/web/translations/sr.json](apps/web/translations/sr.json)
- [apps/web/translations/zh.json](apps/web/translations/zh.json)
- [packages/db/migrations/20261001013000000_used_refresh_tokens.sql](packages/db/migrations/20261001013000000_used_refresh_tokens.sql)
- [packages/llm-catalog/package.json](packages/llm-catalog/package.json)
- [packages/llm-catalog/scripts/copy-catalog.mjs](packages/llm-catalog/scripts/copy-catalog.mjs)
- [packages/llm-catalog/src/codex-models.seed.json](packages/llm-catalog/src/codex-models.seed.json)
- [packages/llm-catalog/src/codex-seed.test.ts](packages/llm-catalog/src/codex-seed.test.ts)
- [packages/llm-catalog/src/codex-seed.ts](packages/llm-catalog/src/codex-seed.ts)
- [packages/llm-catalog/tsconfig.build.json](packages/llm-catalog/tsconfig.build.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/sdk/scripts/smoke-install.mjs](packages/sdk/scripts/smoke-install.mjs)
- [packages/sdk/src/core/client/kortix.test.ts](packages/sdk/src/core/client/kortix.test.ts)
- [packages/sdk/src/core/client/kortix.ts](packages/sdk/src/core/client/kortix.ts)
- [packages/sdk/src/core/rest/platform-client/auth.test.ts](packages/sdk/src/core/rest/platform-client/auth.test.ts)
- [packages/sdk/src/core/rest/platform-client/auth.ts](packages/sdk/src/core/rest/platform-client/auth.ts)
- [packages/sdk/src/index.ts](packages/sdk/src/index.ts)
- [packages/sdk/src/node/app-guard.test.ts](packages/sdk/src/node/app-guard.test.ts)
- [packages/sdk/src/node/app-guard.ts](packages/sdk/src/node/app-guard.ts)
- [packages/sdk/src/public-surface.snapshot.json](packages/sdk/src/public-surface.snapshot.json)
- [packages/sdk/src/public-type-surface.snapshot.json](packages/sdk/src/public-type-surface.snapshot.json)
- [packages/sdk/src/react/index.ts](packages/sdk/src/react/index.ts)
- [packages/shared/src/audit-route-labels.ts](packages/shared/src/audit-route-labels.ts)
- [packages/ui/dist/styles.css](packages/ui/dist/styles.css)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [supabase/config.toml](supabase/config.toml)
- [tests/spec/end-to-end.md](tests/spec/end-to-end.md)
- [tests/spec/routes.generated.json](tests/spec/routes.generated.json)
- [tests/src/flows/auth-headless.flow.ts](tests/src/flows/auth-headless.flow.ts)
- [tests/src/flows/auth.flow.ts](tests/src/flows/auth.flow.ts)

</details>



## Purpose and scope

Section 5.1 documents the SDK’s public entry points, the `createKortix` client facade, REST-client and handle concepts, exported-surface snapshots, and authentication context. The available source excerpts identify public SDK symbols and authentication token classes; they do not include the implementation bodies of the facade or REST clients. Details below are limited to what those sources establish. [packages/sdk/src/public-surface.snapshot.json:1-218]() [packages/sdk/src/public-type-surface.snapshot.json:1-20]() [tests/spec/end-to-end.md:13-21]()

Sources: [packages/sdk/src/public-surface.snapshot.json:1-218]() [packages/sdk/src/public-type-surface.snapshot.json:1-20]() [tests/spec/end-to-end.md:13-21]()

## SDK role and public surface

The SDK exposes a broad TypeScript surface from its root entry (`.`), including functions, constants, errors, and types. The public-surface snapshot lists runtime-facing symbols such as `authenticatedFetch`, `authenticatedRequest`, `backendApi`, and `authUser`. The type-surface snapshot separately lists types including `ApiClientOptions`, `ApiError`, `ApiResponse`, `ApiAuth`, and `AuthRequestOptions`. [packages/sdk/src/public-surface.snapshot.json:1-10]() [packages/sdk/src/public-surface.snapshot.json:140-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

| Surface category | Examples in snapshot | What the snapshot establishes |
|---|---|---|
| Request and client-facing functions | `authenticatedFetch`, `authenticatedRequest`, `backendApi` | These names are part of the root public surface. [packages/sdk/src/public-surface.snapshot.json:185-190]() |
| Authentication-related functions | `authMfa`, `authUser` | These names are part of the root public surface. [packages/sdk/src/public-surface.snapshot.json:185-188]() |
| Client and response types | `ApiClientOptions`, `ApiError`, `ApiResponse` | These names are part of the type surface. [packages/sdk/src/public-type-surface.snapshot.json:90-96]() |
| Authentication types | `ApiAuth`, `AuthRequestOptions`, `AuthSession`, `AuthUser`, `AuthenticatedRequest` | These names are part of the type surface. [packages/sdk/src/public-type-surface.snapshot.json:177-185]() |

The snapshots are evidence of exported names, not a behavioral specification: they do not, by themselves, show how a function constructs requests, resolves credentials, or handles responses. [packages/sdk/src/public-surface.snapshot.json:1-10]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]()

Sources: [packages/sdk/src/public-surface.snapshot.json:1-10]() [packages/sdk/src/public-surface.snapshot.json:140-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

## Facade, clients, and handles

The SDK’s identified facade implementation is `createKortix` in `packages/sdk/src/core/client/kortix.ts`. The supplied source listing confirms that file exists, but does not include its contents; therefore the exact facade signature, instantiated client properties, handle construction, and method-to-route mappings cannot be established from the available excerpts. [packages/sdk/src/core/client/kortix.ts:1-1]()

At the public API boundary, `ApiClientOptions` is a published type, while `backendApi`, `authenticatedFetch`, and `authenticatedRequest` are published function names. This indicates that the package presents both client-related and request-related public symbols, but the available snapshots do not establish whether or how these symbols are wired together internally. [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-surface.snapshot.json:185-190]()

**Natural-language-to-code map: facade and request surface**

```mermaid
flowchart LR
    UserCode["SDK consumer"] --> Facade["createKortix"]
    Facade --> ClientOptions["ApiClientOptions"]
    Facade --> BackendApi["backendApi"]
    BackendApi --> AuthFetch["authenticatedFetch"]
    BackendApi --> AuthRequest["authenticatedRequest"]
    ClientOptions --> AuthTypes["ApiAuth"]
    AuthRequest --> ResponseTypes["ApiResponse"]
    AuthRequest --> ErrorTypes["ApiError"]
```

The diagram maps the SDK concepts named in the page scope to symbols present in the supplied public snapshots. The arrows are conceptual associations only; the excerpts do not show those symbols’ implementation-level call relationships. [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

Sources: [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

The SDK package also contains a `core/rest/platform-client/auth.ts` source file, which identifies an authentication-related REST-client module by path. Its implementation and the precise relationship between this module, `createKortix`, and the public request functions are not present in the supplied file contents. [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]()

**Natural-language-to-code map: REST authentication entities**

```mermaid
flowchart LR
    Consumer["SDK consumer"] --> ClientFacade["createKortix"]
    ClientFacade --> PlatformAuth["core/rest/platform-client/auth.ts"]
    PlatformAuth --> AuthOptions["AuthRequestOptions"]
    PlatformAuth --> ApiAuth["ApiAuth"]
    PlatformAuth --> AuthSession["AuthSession"]
    ClientFacade --> AuthUser["authUser"]
    ClientFacade --> AuthRequest["authenticatedRequest"]
```

This diagram associates the REST-authentication concept with the named SDK file and public symbols. It does not assert internal call edges because the implementation bodies were not included. [packages/sdk/src/core/client/kortix.ts:1-1]() [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

Sources: [packages/sdk/src/core/client/kortix.ts:1-1]() [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

## Public-surface snapshots

Two JSON snapshots describe the SDK root export surface in different ways. `public-surface.snapshot.json` records exported runtime names, including values and functions; `public-type-surface.snapshot.json` records the type-oriented surface, including client, request, and authentication types. [packages/sdk/src/public-surface.snapshot.json:1-10]() [packages/sdk/src/public-type-surface.snapshot.json:1-20]()

The runtime snapshot includes symbols such as `ApiError`, `AuthError`, `BillingError`, `authenticatedFetch`, `authenticatedRequest`, and `backendApi`. The type snapshot includes `ApiClientOptions`, `ApiErrorFields`, `ApiResponse`, `ApiAuth`, `AuthRequestOptions`, `AuthSessionResult`, and `AuthenticatedRequest`. [packages/sdk/src/public-surface.snapshot.json:10-12]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

| Snapshot | Surface represented | Examples |
|---|---|---|
| `public-surface.snapshot.json` | Root runtime exports | `ApiError`, `AuthError`, `authenticatedFetch`, `backendApi` [packages/sdk/src/public-surface.snapshot.json:10-12]() [packages/sdk/src/public-surface.snapshot.json:185-190]() |
| `public-type-surface.snapshot.json` | Root type exports | `ApiClientOptions`, `ApiResponse`, `ApiAuth`, `AuthenticatedRequest` [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]() |

Treat these snapshots as public-surface inventories. They establish that names are exported in the captured surface, but do not specify signatures beyond the listed type names or guarantee a particular runtime behavior. [packages/sdk/src/public-surface.snapshot.json:1-12]() [packages/sdk/src/public-type-surface.snapshot.json:1-20]()

Sources: [packages/sdk/src/public-surface.snapshot.json:1-12]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]()

## Authentication context for REST calls

The end-to-end flow specification describes the HTTP authentication formats used by the platform. Requests use `Authorization: Bearer <token>` and may use a Supabase user JWT, a personal access token (PAT), an API key, or a preview-session cookie, depending on the route and caller. [tests/spec/end-to-end.md:13-20]()

| Credential | Platform meaning in the flow specification |
|---|---|
| JWT | Supabase user JWT for human users; verified locally using JWKS. [tests/spec/end-to-end.md:15-17]() |
| PAT | `kortix_pat_…` personal access token; carries a real `userId` and may be project-scoped. [tests/spec/end-to-end.md:15-18]() |
| API key | `kortix_` or `kortix_sb_`; represents account/sandbox identity and is used for sandbox-to-router calls. [tests/spec/end-to-end.md:17-20]() |
| Cookie | `__preview_session`; scoped to `/v1/p/` with a one-hour lifetime. [tests/spec/end-to-end.md:18-20]() |

The route-level authentication choices are made by API middleware, not established as SDK behavior in the supplied excerpts. The flow specification associates `supabaseAuth` with account/project/platform API-key routes, `combinedAuth` with preview/server/tunnel routes, and `apiKeyAuth` with router routes. It describes `combinedAuth` as accepting several credential forms, including JWT, token, PAT, cookie, `X-Kortix-Token`, and a `token` query parameter. [tests/spec/end-to-end.md:20-21]()

A consumer should therefore distinguish the SDK’s published authentication-related types and functions from the API’s route-specific credential acceptance rules. The available SDK snapshots establish the public names; the flow specification establishes the platform-side token conventions and middleware boundaries. [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]() [tests/spec/end-to-end.md:13-21]()

Sources: [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/public-type-surface.snapshot.json:177-185]() [tests/spec/end-to-end.md:13-21]()

## Request and authorization data flow

The platform flow specification defines a request-level convention—bearer credentials—and documents middleware selection by route family. It also describes project authorization as an application-layer gate: `loadProjectForUser(c, id, level)` evaluates a requested access level, with `read`, `write`, and `manage` mapped to project permissions. [tests/spec/end-to-end.md:13-21]()

**REST request path: SDK names and API auth concepts**

```mermaid
sequenceDiagram
    participant Consumer as "SDK consumer"
    participant Facade as "createKortix"
    participant Request as "authenticatedRequest"
    participant API as "apps/api HTTP route"
    participant Middleware as "supabaseAuth / combinedAuth / apiKeyAuth"
    participant Gate as "loadProjectForUser"

    Consumer->>Facade: "invoke SDK operation"
    Facade->>Request: "request construction (implementation not shown)"
    Request->>API: "HTTP request with bearer credential"
    API->>Middleware: "route-family authentication"
    Middleware-->>API: "authenticated principal"
    API->>Gate: "project access check when applicable"
    Gate-->>API: "read / write / manage decision"
    API-->>Request: "HTTP response"
    Request-->>Consumer: "response handling (implementation not shown)"
```

The credential header, middleware names, and project gate come from the flow specification. The SDK-related participants and function names come from the public-surface snapshot and the named facade source file; the diagram’s SDK call edges are conceptual, not verified implementation call sites. [tests/spec/end-to-end.md:13-21]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/core/client/kortix.ts:1-1]()

Sources: [tests/spec/end-to-end.md:13-21]() [packages/sdk/src/public-surface.snapshot.json:185-190]() [packages/sdk/src/core/client/kortix.ts:1-1]()

## Implementation boundaries and verification

The available evidence supports three distinct boundaries:

1. The SDK snapshots identify the exported runtime and type names. [packages/sdk/src/public-surface.snapshot.json:1-12]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]()
2. The SDK source-file paths identify the facade and platform REST authentication modules, but their contents were not supplied. [packages/sdk/src/core/client/kortix.ts:1-1]() [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]()
3. The end-to-end specification documents platform authentication conventions and route-level middleware behavior. [tests/spec/end-to-end.md:13-21]()

For deeper implementation-level documentation, the source bodies of `createKortix`, the REST client modules, and their tests are needed to establish handle shape, client construction, request serialization, response/error transformation, and credential resolution. The available excerpts do not establish those details. [packages/sdk/src/core/client/kortix.ts:1-1]() [packages/sdk/src/core/client/kortix.test.ts:1-1]() [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]()

Sources: [packages/sdk/src/core/client/kortix.ts:1-1]() [packages/sdk/src/core/client/kortix.test.ts:1-1]() [packages/sdk/src/core/rest/platform-client/auth.ts:1-1]() [packages/sdk/src/public-surface.snapshot.json:1-12]() [packages/sdk/src/public-type-surface.snapshot.json:90-96]() [tests/spec/end-to-end.md:13-21]()

---

# Page: SDK React & Session Sync

# SDK React & Session Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-26T144652Z-derive-app-availability-from-the-auth-broker-and-pass-the-op.md](.agents/skills/learnings/entries/2026-09-26T144652Z-derive-app-availability-from-the-auth-broker-and-pass-the-op.md)
- [.agents/skills/learnings/entries/2026-09-26T144653Z-pick-a-freshness-tier-by-who-can-change-the-data-not-by-who.md](.agents/skills/learnings/entries/2026-09-26T144653Z-pick-a-freshness-tier-by-who-can-change-the-data-not-by-who.md)
- [.agents/skills/learnings/entries/2026-09-29T102335Z-poll-a-readiness-endpoint-no-faster-than-the-retry-time-its.md](.agents/skills/learnings/entries/2026-09-29T102335Z-poll-a-readiness-endpoint-no-faster-than-the-retry-time-its.md)
- [.agents/skills/learnings/entries/2026-10-10T214526Z-keep-saved-transcript-rows-on-an-empty-runtime-read-only-a-n.md](.agents/skills/learnings/entries/2026-10-10T214526Z-keep-saved-transcript-rows-on-an-empty-runtime-read-only-a-n.md)
- [apps/api/src/__tests__/integration-channels-folder-reservation.test.ts](apps/api/src/__tests__/integration-channels-folder-reservation.test.ts)
- [apps/api/src/__tests__/integration-drive-boot-refused-folders.test.ts](apps/api/src/__tests__/integration-drive-boot-refused-folders.test.ts)
- [apps/api/src/accounts/sales-customer-lookup.test.ts](apps/api/src/accounts/sales-customer-lookup.test.ts)
- [apps/api/src/accounts/sales-customer-lookup.ts](apps/api/src/accounts/sales-customer-lookup.ts)
- [apps/api/src/accounts/sales-customer.test.ts](apps/api/src/accounts/sales-customer.test.ts)
- [apps/api/src/accounts/sales-customer.ts](apps/api/src/accounts/sales-customer.ts)
- [apps/api/src/accounts/sales-outbox-lease.test.ts](apps/api/src/accounts/sales-outbox-lease.test.ts)
- [apps/api/src/accounts/sales-outbox.integration.test.ts](apps/api/src/accounts/sales-outbox.integration.test.ts)
- [apps/api/src/accounts/sales-outbox.ts](apps/api/src/accounts/sales-outbox.ts)
- [apps/api/src/accounts/sales-reconciliation.ts](apps/api/src/accounts/sales-reconciliation.ts)
- [apps/mobile/components/session/turn/session-turn-meta.tsx](apps/mobile/components/session/turn/session-turn-meta.tsx)
- [apps/mobile/lib/icons/index.ts](apps/mobile/lib/icons/index.ts)
- [apps/mobile/scripts/store-release.test.ts](apps/mobile/scripts/store-release.test.ts)
- [apps/web/src/components/projects/project-access-boundary-fetch.test.tsx](apps/web/src/components/projects/project-access-boundary-fetch.test.tsx)
- [apps/web/src/components/projects/project-access-boundary.test.ts](apps/web/src/components/projects/project-access-boundary.test.ts)
- [apps/web/src/components/projects/project-access-boundary.tsx](apps/web/src/components/projects/project-access-boundary.tsx)
- [apps/web/src/components/projects/project-shell-prefetch.test.ts](apps/web/src/components/projects/project-shell-prefetch.test.ts)
- [apps/web/src/components/projects/project-shell-prefetch.ts](apps/web/src/components/projects/project-shell-prefetch.ts)
- [packages/db/migrations/20261103164800000_sales_event_producers.sql](packages/db/migrations/20261103164800000_sales_event_producers.sql)
- [packages/sdk/src/browser/session-sync/server-transcript-mirror.test.ts](packages/sdk/src/browser/session-sync/server-transcript-mirror.test.ts)
- [packages/sdk/src/browser/session-sync/server-transcript-mirror.ts](packages/sdk/src/browser/session-sync/server-transcript-mirror.ts)
- [packages/sdk/src/browser/session-sync/session-sync-registry.test.ts](packages/sdk/src/browser/session-sync/session-sync-registry.test.ts)
- [packages/sdk/src/browser/session-sync/session-sync-registry.ts](packages/sdk/src/browser/session-sync/session-sync-registry.ts)
- [packages/sdk/src/browser/stores/session-working-store.test.ts](packages/sdk/src/browser/stores/session-working-store.test.ts)
- [packages/sdk/src/browser/stores/session-working-store.ts](packages/sdk/src/browser/stores/session-working-store.ts)
- [packages/sdk/src/browser/stores/sync-store.test.ts](packages/sdk/src/browser/stores/sync-store.test.ts)
- [packages/sdk/src/browser/stores/sync-store.ts](packages/sdk/src/browser/stores/sync-store.ts)
- [packages/sdk/src/core/session-sync/saved-transcript.test.ts](packages/sdk/src/core/session-sync/saved-transcript.test.ts)
- [packages/sdk/src/core/session-sync/session-sync-controller.test.ts](packages/sdk/src/core/session-sync/session-sync-controller.test.ts)
- [packages/sdk/src/core/session-sync/session-sync-controller.ts](packages/sdk/src/core/session-sync/session-sync-controller.ts)
- [packages/sdk/src/core/session/open-bundle.test.ts](packages/sdk/src/core/session/open-bundle.test.ts)
- [packages/sdk/src/core/session/open-bundle.ts](packages/sdk/src/core/session/open-bundle.ts)
- [packages/sdk/src/core/session/working.test.ts](packages/sdk/src/core/session/working.test.ts)
- [packages/sdk/src/core/session/working.ts](packages/sdk/src/core/session/working.ts)
- [packages/sdk/src/react/contract-error-self-heal.test.ts](packages/sdk/src/react/contract-error-self-heal.test.ts)
- [packages/sdk/src/react/prefetch-session-open.test.ts](packages/sdk/src/react/prefetch-session-open.test.ts)
- [packages/sdk/src/react/prefetch-session-open.ts](packages/sdk/src/react/prefetch-session-open.ts)
- [packages/sdk/src/react/query-contracts.test.ts](packages/sdk/src/react/query-contracts.test.ts)
- [packages/sdk/src/react/query-contracts.ts](packages/sdk/src/react/query-contracts.ts)
- [packages/sdk/src/react/query-keys.test.ts](packages/sdk/src/react/query-keys.test.ts)
- [packages/sdk/src/react/use-session-picks.test.ts](packages/sdk/src/react/use-session-picks.test.ts)
- [packages/sdk/src/react/use-session-picks.ts](packages/sdk/src/react/use-session-picks.ts)
- [packages/sdk/src/react/use-session-prompts.test.ts](packages/sdk/src/react/use-session-prompts.test.ts)
- [packages/sdk/src/react/use-session-prompts.ts](packages/sdk/src/react/use-session-prompts.ts)
- [packages/sdk/src/react/use-session-sync-saved-copy.test.ts](packages/sdk/src/react/use-session-sync-saved-copy.test.ts)
- [packages/sdk/src/react/use-session-sync.test.ts](packages/sdk/src/react/use-session-sync.test.ts)
- [packages/sdk/src/react/use-session-sync.ts](packages/sdk/src/react/use-session-sync.ts)
- [packages/sdk/src/react/use-session-working.test.ts](packages/sdk/src/react/use-session-working.test.ts)
- [packages/sdk/src/react/use-session-working.ts](packages/sdk/src/react/use-session-working.ts)
- [packages/sdk/src/react/use-session.test.ts](packages/sdk/src/react/use-session.test.ts)
- [packages/sdk/src/react/use-session.ts](packages/sdk/src/react/use-session.ts)
- [packages/voice/package.json](packages/voice/package.json)

</details>



## Purpose and Scope
This page documents the React integration layer and session synchronization mechanics within `@kortix/sdk`. It covers the primary orchestration hook `useSession`, the framework-free `SessionSyncController` and its browser registry, state synchronization stores (`useSyncStore`), and React Query contracts. 

---

## 1. The `useSession` Hook & Lifecycle Management

The primary React entry point for opening a session and streaming a conversation is `useSession` (`[packages/sdk/src/react/use-session.ts:4-19]()`). It abstracts sandbox resolution, long-polling of the `/start` endpoint (`[packages/sdk/src/react/use-session.ts:6-12]()`), Server-Sent Events (SSE) subscriptions, and transcript state management.

### Session Lifecycle Phases
`useSession` exposes a coarse lifecycle `SessionPhase` (`[packages/sdk/src/react/use-session.ts:111-112]()`):
- `starting`: Polling the backend initialization route (`startWorkspaceSession`) until the sandbox and runtime daemon report ready status (`stage === 'ready'`) (`[packages/sdk/src/react/use-session.ts:14-16]()`).
- `ready`: Sandbox connection verified, SSE control stream connected, and message transcript active.
- `error`: Terminal failure encountered during session initialization (e.g., billing errors, missing permissions, or exceeded retry windows).

### Fresh Start & Polling Fallbacks
When a session is newly minted, a brief race can occur where the creation request has not yet populated across internal API replicas. `shouldRetrySessionStart` handles this by permitting a limited retry window (e.g., 12 retries at 800ms intervals) specifically for 404 responses on fresh sessions (`[packages/sdk/src/react/use-session.ts:124-138]()`).

```mermaid
graph TD
  A["useSession"] --> B["startWorkspaceSession"]
  B --> C{"stage === 'ready'?"}
  C -->|No| D["shouldRetrySessionStart"]
  D -->|Fresh 404| B
  D -->|Terminal / Timeout| E["SessionPhase: error"]
  C -->|Yes| F["SessionPhase: ready"]
  F --> G["useRuntimeEventStream"]
  F --> H["useSessionSync"]
```
*Sources: [packages/sdk/src/react/use-session.ts:4-139]()*

---

## 2. Session Sync Controller & Registry

Network synchronization of conversation history is decoupled from React components via `SessionSyncController` (`[packages/sdk/src/core/session-sync/session-sync-controller.ts:100-113]()`) and managed globally via `session-sync-registry.ts` (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:49-58]()`).

### Controller Responsibilities
- **Bounded Page Reads**: Fetches messages in configured chunks (`SESSION_SYNC_TAIL_PAGE_SIZE` for initial loads, `SESSION_SYNC_PAGE_SIZE` for older history) (`[packages/sdk/src/core/session-sync/session-sync-controller.ts:36-67]`).
- **Timeout Protection**: Enforces a read timeout budget (`DEFAULT_READ_TIMEOUT_MS = 120_000`) to abandon hung requests through an internal `AbortController` signal (`[packages/sdk/src/core/session-sync/session-sync-controller.ts:22-29]`, `[packages/sdk/src/core/session-sync/session-sync-controller.ts:94-134]()`).
- **Reconciliation Triggers**: Handles re-sync reasons such as `initial`, `poll`, `sse-gap`, `turn-end`, `visible`, and `eviction` (`[packages/sdk/src/core/session-sync/session-sync-controller.ts:123-140]()`).

### Registry and Controller Lifetime
`session-sync-registry` maintains a bounded map of active controllers (`MAX_CONTROLLERS = 20`) (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:60-69]()`). Unretained controllers are protected from immediate garbage collection by an idle grace period (`IDLE_BEFORE_EVICT_MS = 30_000`) to support React StrictMode double-mount behaviors (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:68-69]()`).

```mermaid
graph TD
  A["useSessionSync"] --> B["getSessionSyncController"]
  B --> C["Registry Map"]
  C --> D{"Controller Exists?"}
  D -->|Yes| E["Retain / Return Entry"]
  D -->|No| F["Instantiate SessionSyncController"]
  F --> G["readSessionMessagePage"]
  G --> H["OpenCode v1 Normalization & Sort"]
```
*Sources: [packages/sdk/src/core/session-sync/session-sync-controller.ts:1-164](), [packages/sdk/src/browser/session-sync/session-sync-registry.ts:49-166]()*

---

## 3. State Stores (`useSyncStore`)

The global synchronization store (`useSyncStore` in `[packages/sdk/src/browser/stores/sync-store.ts:12]()`) maintains normalized message arrays, streaming parts, and run states.

### Data Structures & Normalization
Messages and parts undergo strict normalization matching OpenCode v1 specifications (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:111-137]()`):
- **Deterministic Sorting**: Messages are ordered primarily by `time.created` with `id` serving as a tie-breaker (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:114-116]()`).
- **Sanitization**: Malformed entries missing message IDs or part IDs are dropped to prevent runtime rendering faults (`[packages/sdk/src/browser/session-sync/session-sync-registry.ts:127-134]()`).

### Event Origins & Projections
- **Event Origins**: Events injected locally (e.g., optimistic updates) are tagged with `synthetic: true` and origin `'local'`, ensuring they do not override control-plane wire authorities (`[packages/sdk/src/browser/session-sync/sync-store.ts:71-82]()`).
- **Working Projections**: `projectWorking` aggregates state across server read observations, live stream events, and optimistic receipts to determine whether a session is `idle` or `working` (`[packages/sdk/src/core/session/working.ts:27-61]()`).

```mermaid
graph TD
  A["Raw Wire Event / REST Page"] --> B["readSessionMessagePage"]
  B --> C["Filter Malformed IDs"]
  C --> D["Sort by time.created + id"]
  D --> E["useSyncStore.hydrate()"]
  E --> F["projectWorking Projection Engine"]
  F --> G["UI Render: Working vs Idle State"]
```
*Sources: [packages/sdk/src/browser/stores/sync-store.ts:1-164](), [packages/sdk/src/core/session/working.ts:1-140](), [packages/sdk/src/browser/session-sync/session-sync-registry.ts:105-137]()*

---

## 4. Query Contracts & React Query Integration

React Query is leveraged for fetching project configurations, model catalogs, and session metadata through standardized query keys and contracts (`[packages/sdk/src/react/query-contracts.ts]()`).

### Query Key Factory (`qk`)
`qk` establishes hierarchical caching namespaces across projects, sessions, and user permissions, ensuring precise cache invalidation boundaries when switching workspaces or executing destructive operations like session deletion (`[packages/sdk/src/react/use-session.ts:47]()`).

```mermaid
graph TD
  A["React Host Component"] --> B["useQuery / useMutation"]
  B --> C["Query Contracts (query-contracts.ts)"]
  C --> D["Query Key Factory qk"]
  D --> E["API Client Facade (createKortix)"]
  E --> F["Backend REST Endpoints"]
```
*Sources: [packages/sdk/src/react/use-session.ts:23](), [packages/sdk/src/react/query-contracts.ts:1-50]*

---

## Sources
- [packages/sdk/src/react/use-session.ts:1-139]()
- [packages/sdk/src/react/use-session.test.ts:1-183]()
- [packages/sdk/src/browser/stores/sync-store.ts:1-164]()
- [packages/sdk/src/core/session-sync/session-sync-controller.ts:1-164]()
- [packages/sdk/src/core/session-sync/session-sync-controller.test.ts:1-202]()
- [packages/sdk/src/react/use-session-sync.ts:1-158]()
- [packages/sdk/src/browser/session-sync/session-sync-registry.ts:1-166]()
- [packages/sdk/src/core/session/working.ts:1-140]()
- [packages/sdk/src/browser/session-sync/session-sync-registry.test.ts:1-186]()

---

# Page: API Contract & Shared Packages

# API Contract & Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md](.agents/skills/learnings/entries/2026-10-30T011235Z-never-let-a-leader-loop-run-back-to-back-on-progress-it-keep.md)
- [apps/api/src/__tests__/unit-api-contract-serializers.test.ts](apps/api/src/__tests__/unit-api-contract-serializers.test.ts)
- [apps/api/src/__tests__/unit-connectors-parse.test.ts](apps/api/src/__tests__/unit-connectors-parse.test.ts)
- [apps/api/src/__tests__/unit-secret-view.test.ts](apps/api/src/__tests__/unit-secret-view.test.ts)
- [apps/api/src/__tests__/unit-trigger-dsl.test.ts](apps/api/src/__tests__/unit-trigger-dsl.test.ts)
- [apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts](apps/api/src/__tests__/unit-trigger-scheduler-reliability.test.ts)
- [apps/api/src/connectors/sync-built-catalog.integration.test.ts](apps/api/src/connectors/sync-built-catalog.integration.test.ts)
- [apps/api/src/feature-flags/registry.ts](apps/api/src/feature-flags/registry.ts)
- [apps/api/src/projects/connectors.ts](apps/api/src/projects/connectors.ts)
- [apps/api/src/projects/git/branches-push-transient.test.ts](apps/api/src/projects/git/branches-push-transient.test.ts)
- [apps/api/src/projects/lib/commit-manifest-cas.test.ts](apps/api/src/projects/lib/commit-manifest-cas.test.ts)
- [apps/api/src/projects/lib/serializers.test.ts](apps/api/src/projects/lib/serializers.test.ts)
- [apps/api/src/projects/lib/serializers.ts](apps/api/src/projects/lib/serializers.ts)
- [apps/api/src/projects/lib/session-inventory.test.ts](apps/api/src/projects/lib/session-inventory.test.ts)
- [apps/api/src/projects/lib/session-inventory.ts](apps/api/src/projects/lib/session-inventory.ts)
- [apps/api/src/projects/lib/trigger-connector-sweep.ts](apps/api/src/projects/lib/trigger-connector-sweep.ts)
- [apps/api/src/projects/lib/trigger-manifest.ts](apps/api/src/projects/lib/trigger-manifest.ts)
- [apps/api/src/projects/lib/trigger-scheduler-state.ts](apps/api/src/projects/lib/trigger-scheduler-state.ts)
- [apps/api/src/projects/lib/triggers.test.ts](apps/api/src/projects/lib/triggers.test.ts)
- [apps/api/src/projects/lib/triggers.ts](apps/api/src/projects/lib/triggers.ts)
- [apps/api/src/projects/triggers.ts](apps/api/src/projects/triggers.ts)
- [apps/web/public/schema/kortix.schema.json](apps/web/public/schema/kortix.schema.json)
- [apps/web/public/schema/kortix.v3.schema.json](apps/web/public/schema/kortix.v3.schema.json)
- [packages/api-contract/src/__tests__/schemas.test.ts](packages/api-contract/src/__tests__/schemas.test.ts)
- [packages/api-contract/src/index.ts](packages/api-contract/src/index.ts)
- [packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts](packages/manifest-schema/src/__tests__/json-schema.conformance.test.ts)
- [packages/manifest-schema/src/__tests__/validator.test.ts](packages/manifest-schema/src/__tests__/validator.test.ts)
- [packages/manifest-schema/src/constants.ts](packages/manifest-schema/src/constants.ts)
- [packages/manifest-schema/src/index.ts](packages/manifest-schema/src/index.ts)
- [packages/manifest-schema/src/index.v2.ts](packages/manifest-schema/src/index.v2.ts)
- [packages/manifest-schema/src/json-schema.ts](packages/manifest-schema/src/json-schema.ts)
- [packages/sdk/src/core/rest/projects-client/projects.test.ts](packages/sdk/src/core/rest/projects-client/projects.test.ts)
- [packages/sdk/src/core/rest/projects-client/projects.ts](packages/sdk/src/core/rest/projects-client/projects.ts)

</details>



## Purpose and scope

This page describes the shared wire-contract package, the API’s serializer boundary, the manifest schema and its published JSON Schema, and the feature-flag registry relationship between contract types and server behavior. The code defines Zod schemas and inferred TypeScript types for API data; API serializers remain the behavioral source of truth for emitted responses. [packages/api-contract/src/index.ts:1-16]()

**Sources:** [packages/api-contract/src/index.ts:1-16]()

## `@kortix/api-contract`: shared API wire types

`packages/api-contract/src/index.ts` is the package entry point for shared API schemas and inferred types. Its stated purpose is to describe what `apps/api` serializes onto the wire. Response schemas are descriptive, while request schemas validate public input and may normalize deprecated aliases. [packages/api-contract/src/index.ts:1-8]()

The contract uses Zod, and exports inferred TypeScript types alongside schemas. The entry point also re-exports contract areas including memory, goals, evals, calendar, and wire values; it imports session-log wire and multi-agent schemas for use in the broader contract. [packages/api-contract/src/index.ts:18-27]()

Examples visible in the entry point include:

| Contract symbol | Wire purpose |
|---|---|
| `JsonObjectSchema` / `JsonObject` | A loose string-keyed object for JSON metadata or configuration surfaced as-is. [packages/api-contract/src/index.ts:29-31]() |
| `ErrorEnvelopeSchema` / `ErrorEnvelope` | A permissive error envelope with optional `error`, `message`, `code`, and `status`; permissiveness accommodates route-specific extra fields. [packages/api-contract/src/index.ts:33-44]() |
| `OkResponseSchema` / `OkResponse` | A success acknowledgement whose `ok` field must be the literal `true`. [packages/api-contract/src/index.ts:46-48]() |
| `FeatureFlagMapSchema` / `FeatureFlagMap` | The effective boolean map for the feature flags listed in the schema. [packages/api-contract/src/index.ts:50-83]() |
| `FeatureFlagKeySchema` / `FeatureFlagKey` | A key schema and inferred key type derived from `FeatureFlagMapSchema`; `FEATURE_FLAG_KEYS` exposes its options. [packages/api-contract/src/index.ts:85-87]() |
| `FeatureFlagStabilitySchema` / `FeatureFlagStability` | A stability label with the values `experimental`, `beta`, or `stable`. [packages/api-contract/src/index.ts:89-92]() |
| `FeatureFlagViewSchema` / `FeatureFlagView` | A catalog entry containing the flag key, presentation fields, availability and effective state, and optional metadata such as `scope`. [packages/api-contract/src/index.ts:94-112]() |
| `MobileClientPolicySchema` / `MobileClientPolicy` | The mobile-client release policy shape, with nullable minimum version and store URLs. [packages/api-contract/src/index.ts:126-140]() |
| `ProjectRoleSchema` / `ProjectRole` | The assignable project-role type, defined from `PROJECT_ROLES`. [packages/api-contract/src/index.ts:142-147]() |
| `SandboxProviderSchema` | The provider enum built from `SANDBOX_PROVIDERS`. [packages/api-contract/src/index.ts:149-153]() |

### Contract enforcement

The contract is enforced at two levels. At compile time, API serializer return types are annotated with inferred contract types; the package documentation states that typechecking catches field additions, renames, or retypes, including added object-literal properties. At runtime, the API unit suite parses real serializer output against the schemas. [packages/api-contract/src/index.ts:10-16]()

A practical consequence is that the contract types describe the API boundary, but do not independently define serializer behavior: the package identifies API serializers as the behavioral source of truth. [packages/api-contract/src/index.ts:4-8]()

**Sources:** [packages/api-contract/src/index.ts:1-16](), [packages/api-contract/src/index.ts:18-48](), [packages/api-contract/src/index.ts:50-112](), [packages/api-contract/src/index.ts:126-153]()

## Serializer boundary: API rows to wire responses

`apps/api/src/projects/lib/serializers.ts` imports `Project`, `ProjectSession`, and secret-related types from `@kortix/api-contract`. It also defines database-row aliases such as `ProjectRow` and `ProjectSessionRow`, making the serializer module an explicit boundary between API-side row data and contract-typed output. [apps/api/src/projects/lib/serializers.ts:1-11](), [apps/api/src/projects/lib/serializers.ts:46-54]()

The visible `serializeSession` declaration accepts a `ProjectSessionRow` and optional context. The context can carry session grants, a conversation model, thread reply and child-agent information, viewer identity and permissions, and owner or initiator display data. These inputs let callers provide contextual values needed when presenting a session. [apps/api/src/projects/lib/serializers.ts:116-146]()

For session-list responses, `LIST_OMITTED_SESSION_METADATA_KEYS` identifies metadata omitted from the list representation. The comments distinguish list-only trimming from single-session reads, which retain whole metadata, and identify `trimSessionMetadataForList` as the helper that removes those keys from a metadata object when present. [apps/api/src/projects/lib/serializers.ts:70-114]()

### Contract data flow

**Diagram: serializer contract flow**

Sources: [apps/api/src/projects/lib/serializers.ts:1-11](), [apps/api/src/projects/lib/serializers.ts:70-114](), [apps/api/src/projects/lib/serializers.ts:116-146](), [packages/api-contract/src/index.ts:1-16]()

```mermaid
flowchart LR
  Row["ProjectSessionRow"] --> Context["serializeSession(row, ctx)"]
  Context --> Trim["trimSessionMetadataForList"]
  Trim --> Serializer["API serializer"]
  Serializer --> Type["ProjectSession contract type"]
  Type --> Wire["Serialized API response"]
  Wire --> Parse["Runtime schema parse in API unit suite"]
```

The serializer test suite is identified in the contract entry-point documentation as the runtime check for real serializer output. The provided test-file listing identifies that suite as `apps/api/src/__tests__/unit-api-contract-serializers.test.ts`; the detailed test implementation is not included in the supplied contents. [packages/api-contract/src/index.ts:10-16]()

**Sources:** [packages/api-contract/src/index.ts:10-16](), [apps/api/src/projects/lib/serializers.ts:1-11](), [apps/api/src/projects/lib/serializers.ts:70-114](), [apps/api/src/projects/lib/serializers.ts:116-146]()

## Feature flags: contract keys and registry

The contract defines the feature-flag key space through `FeatureFlagMapSchema`; `FeatureFlagKeySchema` derives its keys from that map. The contract comments identify the API registry as the companion source and state that its import of `FeatureFlagKey` makes adding a registry flag without updating the contract a type error. [packages/api-contract/src/index.ts:50-87]()

`apps/api/src/feature-flags/registry.ts` imports `FeatureFlagKey` and `FeatureFlagStability` from the contract and re-exports those types. The registry documentation distinguishes platform availability from effective project enablement: an unavailable flag cannot be turned on by a project, and `enabled` implies `available`. It also states that per-project flag state is stored in `projects.metadata.experimental`, rather than in `kortix.yaml`. [apps/api/src/feature-flags/registry.ts:9-18](), [apps/api/src/feature-flags/registry.ts:112-117]()

The registry describes `buildFeatureFlagCatalog`, `resolveFeatureFlag`, and `resolveFeatureFlags` as the catalog and resolution mechanisms. It also documents two enforcement patterns: route gates using `requireFeatureFlag`, and behavior-level gates using `resolveFeatureFlag`. The registry’s instructions specify that an added flag requires coordinated changes across the contract, tests, SDK lists, registry entry, and served-key list; the details matter because not every duplicated list is checked by typechecking. [apps/api/src/feature-flags/registry.ts:20-36](), [apps/api/src/feature-flags/registry.ts:78-81](), [apps/api/src/feature-flags/registry.ts:89-101]()

The SDK’s project client deliberately maintains a framework-free, dependency-light `FeatureFlagKey` union rather than importing `@kortix/api-contract`, to avoid pulling Zod into consumer bundles. Its `FEATURE_FLAG_KEYS` runtime list serves as a witness for detecting drift. [packages/sdk/src/core/rest/projects-client/projects.ts:20-28]()

### Feature-flag bridge: product concepts to code entities

**Diagram: feature-flag contract and API registry**

Sources: [packages/api-contract/src/index.ts:50-87](), [apps/api/src/feature-flags/registry.ts:9-18](), [apps/api/src/feature-flags/registry.ts:112-117](), [packages/sdk/src/core/rest/projects-client/projects.ts:20-28]()

```mermaid
flowchart LR
  Product["Project feature flag"] --> Contract["FeatureFlagMapSchema"]
  Contract --> KeyType["FeatureFlagKey"]
  KeyType --> Registry["apps/api/src/feature-flags/registry.ts"]
  Registry --> Resolve["resolveFeatureFlag / resolveFeatureFlags"]
  Registry --> Catalog["buildFeatureFlagCatalog"]
  Resolve --> Metadata["projects.metadata.experimental"]
  KeyType --> SDKUnion["projects-client/projects.ts FeatureFlagKey"]
  SDKUnion --> Witness["FEATURE_FLAG_KEYS"]
```

### Feature-flag surfaces and gates

The registry documents API route checks through `requireFeatureFlag`; a disabled route returns a `403` with code `feature_disabled`, after membership authorization. It also describes `KORTIX_FEATURE_FLAGS` as the session-box environment path for enabled flags and `resolveFeatureFlag` as the runtime behavior gate. [apps/api/src/feature-flags/registry.ts:38-51]()

The contract declares `FeatureDisabledErrorSchema` for the `feature_disabled` response shape, with a feature key constrained to `FeatureFlagKeySchema`. This connects the registry’s documented gate response to a typed contract schema. [packages/api-contract/src/index.ts:114-124]()

The registry additionally describes flag-aware behavior for managed skills, CLI commands, IAM actions, notifications, and web entry points. These are documented enforcement surfaces in the registry; the supplied excerpts do not include their implementation files. [apps/api/src/feature-flags/registry.ts:38-69]()

**Diagram: feature-flag names across API surfaces**

Sources: [packages/api-contract/src/index.ts:114-124](), [apps/api/src/feature-flags/registry.ts:38-69]()

```mermaid
flowchart TB
  Key["FeatureFlagKey"] --> Route["requireFeatureFlag"]
  Route --> Error["FeatureDisabledErrorSchema"]
  Key --> Runtime["resolveFeatureFlag"]
  Runtime --> BoxEnv["KORTIX_FEATURE_FLAGS"]
  Key --> Skill["managed skill metadata"]
  Key --> CLI["command-table.ts featureFlag"]
  Key --> Web["useFeatureFlag / FeatureGateScreen"]
  Key --> IAM["iamActions"]
  Key --> Notifications["NOTIFICATION_KIND_FLAGS"]
```

**Sources:** [packages/api-contract/src/index.ts:50-87](), [packages/api-contract/src/index.ts:114-124](), [apps/api/src/feature-flags/registry.ts:9-18](), [apps/api/src/feature-flags/registry.ts:20-36](), [apps/api/src/feature-flags/registry.ts:38-69](), [apps/api/src/feature-flags/registry.ts:78-101](), [apps/api/src/feature-flags/registry.ts:112-117](), [packages/sdk/src/core/rest/projects-client/projects.ts:20-28]()

## `@kortix/manifest-schema`: manifest parsing and validation

`packages/manifest-schema/src/index.ts` identifies itself as the canonical `kortix.yaml` schema and validator. Its validator is documented as pure: it accepts a raw YAML string or object and returns a `ManifestValidationResult`, without I/O or database calls. Validation issues have structured path, severity, and message fields, with optional line and column information. [packages/manifest-schema/src/index.ts:1-15]()

The manifest format is documented as having no active version number: changes should add optional keys whose defaults preserve existing behavior. The entry point says `kortix_version: 3` is obsolete and ignored with a warning, while other values for that field are errors. [packages/manifest-schema/src/index.ts:17-20]()

The entry point composes the validator from focused modules. The visible imports include YAML parsing, trigger normalization, deprecations, syntax formatting, legacy-format handling, policy rules, connector headers, import-path handling, app configuration, trigger filters, and policy-set validation. It also imports `validateManifestBody` from `index.v3`. [packages/manifest-schema/src/index.ts:23-37]()

It re-exports helpers for manifest layout, formatting and parsing, slug handling, legacy conversion, deprecation rewrites, policy rules, policy sets, trigger normalization and filters, and app-release input extraction. These exports form the package’s public surface for consumers that need validation-adjacent operations. [packages/manifest-schema/src/index.ts:113-178]()

### Validation paths

The package documentation names three validation use cases: CLI `kortix ship` preflight, the backend change-request merge gate, and CLI `kortix validate`. [packages/manifest-schema/src/index.ts:4-12]()

**Diagram: manifest validation paths**

Sources: [packages/manifest-schema/src/index.ts:1-20](), [packages/manifest-schema/src/index.ts:23-37]()

```mermaid
flowchart LR
  Input["kortix.yaml text or object"] --> Validator["validateManifest"]
  Validator --> Result["ManifestValidationResult"]
  Result --> Ship["kortix ship preflight"]
  Result --> Merge["backend CR-merge gate"]
  Result --> Validate["kortix validate report"]
```

### Shared manifest constants and utilities

`packages/manifest-schema/src/constants.ts` is a dependency-light home for shared enums, regular expressions, and catalogs used by both the imperative validator and the JSON Schema generator. Its comments explain that extracting these values avoids an `index.ts`/`json-schema.ts` circular dependency that had caused a Bun bundler initialization failure. The entry point re-exports the constants for backward compatibility. [packages/manifest-schema/src/constants.ts:1-10]()

The visible utilities include:

- `isEveryGrant`, which recognizes `"*"`, case-insensitive `"all"`, or an array containing `"*"`. [packages/manifest-schema/src/constants.ts:22-40]()
- Slug and space-slug constraints, including `SLUG_RE` and `SPACE_SLUG_RE`. [packages/manifest-schema/src/constants.ts:42-49]()
- `ENV_NAME_RE`, reserved environment-name sets and prefixes, `isReservedEnvName`, and `reservedEnvNameReason`. [packages/manifest-schema/src/constants.ts:57-58](), [packages/manifest-schema/src/constants.ts:61-129]()
- Trigger types and limits, including `TRIGGER_TYPES` and trigger timing bounds. [packages/manifest-schema/src/constants.ts:132-152]()

The reserved environment-name rules are shared so manifest validation and deployment can use the same policy rather than silently diverging. The comments call out platform-owned prefixes, runtime-owned process names, and secrets that must never be delivered to a runtime. [packages/manifest-schema/src/constants.ts:61-79](), [packages/manifest-schema/src/constants.ts:81-115]()

**Sources:** [packages/manifest-schema/src/index.ts:1-20](), [packages/manifest-schema/src/index.ts:23-37](), [packages/manifest-schema/src/index.ts:113-178](), [packages/manifest-schema/src/constants.ts:1-10](), [packages/manifest-schema/src/constants.ts:22-49](), [packages/manifest-schema/src/constants.ts:57-129](), [packages/manifest-schema/src/constants.ts:132-152]()

## Public JSON Schema and conformance

`packages/manifest-schema/src/json-schema.ts` describes the public JSON Schema for `kortix.yaml` as generated data using the same constants and enums as the imperative validator. It documents a conformance test that runs shared fixtures through `validateManifest` and the generated schema via Ajv, failing CI on accept/reject disagreement. [packages/manifest-schema/src/json-schema.ts:1-11]()

The schema is published as `apps/web/public/schema/kortix.schema.json`; the generator also publishes the same bytes as `kortix.v3.schema.json` for files that still use that name. The JSON Schema is also the source for generated manifest-key documentation, and its descriptions supply text used by the docs and editors. [packages/manifest-schema/src/json-schema.ts:13-20]()

The JSON Schema intentionally does not encode all imperative rules. The file documents that dynamic cross-field references—such as checking that `default_agent` names an entry in the document’s arbitrary `agents` map—cannot be represented in the chosen static schema form. It also distinguishes warning-level checks from error-level checks when describing which constraints need schema equivalents. [packages/manifest-schema/src/json-schema.ts:22-39]()

The published schema identifies itself as Draft 2020-12 and describes `kortix.yaml` as a project manifest registering resources such as skills, tools, commands, and extensions. It states that unknown keys are errors when writing the file, while a running project ignores them. [apps/web/public/schema/kortix.schema.json:1-6]()

**Diagram: validator and schema publication**

Sources: [packages/manifest-schema/src/json-schema.ts:1-20](), [packages/manifest-schema/src/json-schema.ts:22-39](), [apps/web/public/schema/kortix.schema.json:1-6]()

```mermaid
flowchart LR
  Constants["manifest-schema/src/constants.ts"] --> Imperative["validateManifest"]
  Constants --> Generator["json-schema.ts"]
  Imperative --> Corpus["shared conformance fixtures"]
  Generator --> Corpus
  Generator --> PublicSchema["apps/web/public/schema/kortix.schema.json"]
  PublicSchema --> Alias["kortix.v3.schema.json"]
  PublicSchema --> Docs["generated kortix.yaml key documentation"]
```

**Sources:** [packages/manifest-schema/src/json-schema.ts:1-39](), [apps/web/public/schema/kortix.schema.json:1-6]()

## Manifest consumers in API code

The API project connector parser imports canonical connector providers, authorization strategies, slug rules, reserved slug data, and policy validation helpers from `@kortix/manifest-schema`. This lets API-side connector parsing share manifest-level definitions rather than independently defining those imported values. [apps/api/src/projects/connectors.ts:37-53]()

The API trigger module describes the manifest as the source of truth for trigger configuration, while runtime state such as `last_fired_at` and executions remains in the `project_trigger_runtime` database table. Its entry point re-exports trigger types, manifest I/O, and trigger-entry helpers. [apps/api/src/projects/triggers.ts:1-5](), [apps/api/src/projects/triggers.ts:27-34]()

The API’s connector parser and trigger module therefore illustrate two distinct manifest-related paths: connector definitions are parsed from project configuration, while trigger configuration is read from the manifest and runtime execution state is kept separately. [apps/api/src/projects/connectors.ts:1-9](), [apps/api/src/projects/triggers.ts:1-5]()

**Diagram: manifest definitions and runtime consumers**

Sources: [packages/manifest-schema/src/index.ts:23-37](), [apps/api/src/projects/connectors.ts:37-58](), [apps/api/src/projects/triggers.ts:1-5](), [apps/api/src/projects/triggers.ts:27-34]()

```mermaid
flowchart LR
  Manifest["kortix.yaml"] --> Schema["validateManifest"]
  Schema --> Connectors["apps/api/src/projects/connectors.ts"]
  Schema --> Triggers["apps/api/src/projects/triggers.ts"]
  Connectors --> ConnectorSpec["ConnectorSpec"]
  Triggers --> Config["trigger configuration"]
  Config --> Runtime["project_trigger_runtime"]
```

**Sources:** [packages/manifest-schema/src/index.ts:23-37](), [apps/api/src/projects/connectors.ts:1-9](), [apps/api/src/projects/connectors.ts:37-58](), [apps/api/src/projects/triggers.ts:1-5](), [apps/api/src/projects/triggers.ts:27-34]()

## Contract tests and compatibility checks

The supplied API-contract schema test imports a broad set of exported schemas, including project and session schemas, connector and connection schemas, secret-broker schemas, session-group schemas, trigger schemas, and OAuth input schemas. This demonstrates that the package’s schema suite exercises multiple wire-contract areas through the public `../index` entry point. [packages/api-contract/src/__tests__/schemas.test.ts:1-50]()

Visible test cases verify that `ConnectorAuthorizationStrategySchema` accepts `project` and `user` and rejects other values. They also parse connection examples and verify that the secret-consumer schema accepts `connector` but rejects the removed product noun `executor`. [packages/api-contract/src/__tests__/schemas.test.ts:54-62](), [packages/api-contract/src/__tests__/schemas.test.ts:64-119]()

The feature-flag registry documents drift checks across contract, SDK, and registry copies, and calls out additional manually maintained test and SDK lists. The SDK’s type union is intentionally separate from the contract package to avoid the Zod dependency in downstream bundles. [apps/api/src/feature-flags/registry.ts:20-36](), [apps/api/src/feature-flags/registry.ts:71-81](), [packages/sdk/src/core/rest/projects-client/projects.ts:20-28]()

For manifest validation, the JSON Schema documentation identifies the validator/schema conformance suite as the mechanism for catching accept/reject divergence. [packages/manifest-schema/src/json-schema.ts:5-11]()

**Sources:** [packages/api-contract/src/__tests__/schemas.test.ts:1-50](), [packages/api-contract/src/__tests__/schemas.test.ts:54-62](), [packages/api-contract/src/__tests__/schemas.test.ts:64-119](), [apps/api/src/feature-flags/registry.ts:20-36](), [apps/api/src/feature-flags/registry.ts:71-81](), [packages/sdk/src/core/rest/projects-client/projects.ts:20-28](), [packages/manifest-schema/src/json-schema.ts:5-11]()

---

# Page: UI Component Library & i18n

# UI Component Library & i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/__tests__/billing-command.test.ts](apps/cli/src/__tests__/billing-command.test.ts)
- [apps/cli/src/commands/apps.ts](apps/cli/src/commands/apps.ts)
- [apps/cli/src/commands/billing-costs.ts](apps/cli/src/commands/billing-costs.ts)
- [apps/cli/src/commands/billing.ts](apps/cli/src/commands/billing.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts)
- [apps/mobile/locales/de.json](apps/mobile/locales/de.json)
- [apps/mobile/locales/en.json](apps/mobile/locales/en.json)
- [apps/mobile/locales/es.json](apps/mobile/locales/es.json)
- [apps/mobile/locales/fr.json](apps/mobile/locales/fr.json)
- [apps/mobile/locales/it.json](apps/mobile/locales/it.json)
- [apps/mobile/locales/ja.json](apps/mobile/locales/ja.json)
- [apps/mobile/locales/pt.json](apps/mobile/locales/pt.json)
- [apps/mobile/locales/zh.json](apps/mobile/locales/zh.json)
- [packages/sdk/src/core/session-log/turns/agent-runs.test.ts](packages/sdk/src/core/session-log/turns/agent-runs.test.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.ts](packages/sdk/src/core/session-log/turns/agent-runs.ts)
- [packages/sdk/src/core/session-log/turns/segments.test.ts](packages/sdk/src/core/session-log/turns/segments.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.test.ts](packages/sdk/src/core/turns/segments/segment-turn.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.ts](packages/sdk/src/core/turns/segments/segment-turn.ts)
- [packages/sdk/src/core/turns/segments/sign-in-call.ts](packages/sdk/src/core/turns/segments/sign-in-call.ts)
- [packages/sdk/src/core/turns/segments/work-split.test.ts](packages/sdk/src/core/turns/segments/work-split.test.ts)
- [packages/sdk/src/core/turns/segments/work-split.ts](packages/sdk/src/core/turns/segments/work-split.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.test.ts](packages/sdk/src/core/turns/tools/connector-sign-in.test.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.ts](packages/sdk/src/core/turns/tools/connector-sign-in.ts)
- [packages/sdk/src/core/turns/tools/index.ts](packages/sdk/src/core/turns/tools/index.ts)
- [packages/starter/src/embedded.generated.json](packages/starter/src/embedded.generated.json)
- [packages/starter/templates/managed/skills/kortix-apps/SKILL.md](packages/starter/templates/managed/skills/kortix-apps/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-connectors/SKILL.md](packages/starter/templates/managed/skills/kortix-connectors/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/SKILL.md](packages/starter/templates/managed/skills/kortix-system/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md](packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md)
- [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md](packages/starter/templates/managed/skills/kortix-system/references/scheduling.md)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/scripts/deep-exports.json](packages/ui/scripts/deep-exports.json)
- [packages/ui/src/session/thread/session-chat.tsx](packages/ui/src/session/thread/session-chat.tsx)
- [packages/ui/src/session/thread/transcript.tsx](packages/ui/src/session/thread/transcript.tsx)

</details>



## Purpose and Scope

This page documents the architecture of `@kortix/ui`, the shared React component library for CompanyOS (`apps/web`, internal Kortix Apps, and SDK hosts). It covers the package export layout, styling primitives with Tailwind v4, session thread and transcript rendering pipelines (`SessionChat` and `Transcript`), and the internationalization (i18n) localization layer.

---

## 1. Package Layout & Export Surface

The `@kortix/ui` package exports fine-grained components, features, and internal utilities through a detailed `package.json` exports map. It supports both root/primitive imports and deep module paths for specialized host apps.

```json
{
  "exports": {
    ".": "./src/index.ts",
    "./access": "./src/access/index.ts",
    "./accordion": "./src/primitives/accordion.tsx",
    "./button": "./src/primitives/button.tsx",
    "./composer": "./src/session/composer/index.ts",
    "./components.css": "./src/styles/components.css"
  }
}
```
*(Reference: `packages/ui/package.json` [packages/ui/package.json:26-63])*

Deep module paths are cataloged and validated via `packages/ui/scripts/deep-exports.json` to ensure consumers (such as `apps/web` or white-label Lumen apps) import valid entry points without relying on unstable internal paths.

### Natural Language Space to Code Entity Space: Component Package Topology

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        A["Shared UI Primitives"]
        B["Session Chat Container"]
        C["Access & IAM Dialogs"]
        D["Tailwind Styling Engine"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        E["ButtonRoot[\"@kortix/ui/button\"]"] -->|Exports| F["packages/ui/src/primitives/button.tsx"]
        G["SessionChat[\"@kortix/ui/session/chat\"]"] -->|Exports| H["packages/ui/src/session/thread/session-chat.tsx"]
        I["InviteDialog[\"@kortix/ui/access\"]"] -->|Exports| J["packages/ui/src/access/access/invite-people-dialog.tsx"]
        K["Styles[\"@kortix/ui/components.css\"]"] -->|Exports| L["packages/ui/src/styles/components.css"]
    end

    A --> E
    B --> G
    C --> I
    D --> K

    classDef default stroke:#333,fill:#fff;
```
*Sources: `packages/ui/package.json` [packages/ui/package.json:1-106], `packages/ui/scripts/deep-exports.json` [packages/ui/scripts/deep-exports.json:1-53]*

---

## 2. Session Thread & Transcript Rendering

Session chat interactions are orchestrated by `SessionChat` and rendered via the transcript subsystem. The system parses session logs, handles streaming turns, tool execution blocks, and queued drafts.

### Key Modules
- **`SessionChat`**: Located in `packages/ui/src/session/thread/session-chat.tsx` [packages/ui/src/session/thread/session-chat.tsx:1-162]. Manages session prompt context, transcript subscriptions via `@kortix/sdk/react`, composer state (`useQueuedDrafts`), and permission/approval prompt overlays.
- **`Transcript` & `SessionTurn`**: Located in `packages/ui/src/session/thread/transcript.tsx` [packages/ui/src/session/thread/transcript.tsx:1-161]. Renders individual turns, activity bursts, subagent notices, and unified markdown blocks.

### Natural Language Space to Code Entity Space: Session Execution Pipeline

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        N1["User Prompt / Chat Input"]
        N2["Agent Turn Execution"]
        N3["Tool Call / Approval Prompt"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        E1["SessionChat[\"packages/ui/src/session/thread/session-chat.tsx\"]"]
        E2["Transcript[\"packages/ui/src/session/thread/transcript.tsx\"]"]
        E3["SessionApprovalPrompt[\"packages/ui/src/session/prompts/session-approval-prompt.tsx\"]"]
    end

    N1 -->|Submits to| E1
    E1 -->|Renders Turns| E2
    E2 -->|Triggers Interactivity| E3

    classDef default stroke:#333,fill:#fff;
```
*Sources: `packages/ui/src/session/thread/session-chat.tsx` [packages/ui/src/session/thread/session-chat.tsx:1-162], `packages/ui/src/session/thread/transcript.tsx` [packages/ui/src/session/thread/transcript.tsx:1-161]*

---

## 3. Localization & Locale Catalogs

Internationalization is supported across frontend applications and UI packages via locale JSON files and catalog hooks (`useTranslations`, `useLocale`).

### Catalog Structure
- Locale files define nested dictionaries for common actions, authentication flows, and onboarding prompts (e.g., `apps/mobile/locales/en.json` [apps/mobile/locales/en.json:1-27], `apps/mobile/locales/de.json` [apps/mobile/locales/de.json:1-27]).
- Generated UI translation keys (`app-registry-translation-keys.generated`, `product-catalog-translation-keys.generated`, `remaining-ui-translation-keys.generated`) ensure type-safe catalog lookups under `packages/ui/src/i18n/`.

### Localization Resolution Flow

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        L1["User Locale Selection"]
        L2["UI Translation Lookup"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        C1["useLocale[\"packages/ui/src/i18n\"]"]
        C2["useTranslations[\"packages/ui/src/i18n\"]"]
        C3["LocaleCatalog[\"apps/mobile/locales/en.json\"]"]
    end

    L1 --> C1
    L2 --> C2
    C2 -->|Reads| C3

    classDef default stroke:#333,fill:#fff;
```
*Sources: `packages/ui/src/session/thread/session-chat.tsx` [packages/ui/src/session/thread/session-chat.tsx:1-20], `apps/mobile/locales/en.json` [apps/mobile/locales/en.json:1-27]*

---

# Page: Frontend Applications

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx)
- [apps/web/src/app/sitemap.ts](apps/web/src/app/sitemap.ts)
- [apps/web/src/features/workspace/command-palette-search.test.ts](apps/web/src/features/workspace/command-palette-search.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.test.ts](apps/web/src/features/workspace/command-palette-visibility.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.ts](apps/web/src/features/workspace/command-palette-visibility.ts)
- [apps/web/src/features/workspace/command-palette.test.tsx](apps/web/src/features/workspace/command-palette.test.tsx)
- [apps/web/src/features/workspace/command-palette.tsx](apps/web/src/features/workspace/command-palette.tsx)
- [apps/web/src/features/workspace/settings/settings-panel-body.tsx](apps/web/src/features/workspace/settings/settings-panel-body.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.test.tsx](apps/web/src/features/workspace/settings/settings-panel.test.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.tsx](apps/web/src/features/workspace/settings/settings-panel.tsx)
- [apps/web/src/features/workspace/workspace-palette.test.ts](apps/web/src/features/workspace/workspace-palette.test.ts)
- [apps/web/src/features/workspace/workspace-palette.ts](apps/web/src/features/workspace/workspace-palette.ts)
- [apps/web/src/lib/legal-terms-links.test.ts](apps/web/src/lib/legal-terms-links.test.ts)
- [apps/web/src/lib/legal-terms-redirect.test.ts](apps/web/src/lib/legal-terms-redirect.test.ts)
- [apps/web/src/lib/legal-terms-redirect.ts](apps/web/src/lib/legal-terms-redirect.ts)
- [apps/web/src/lib/menu-registry-destinations.test.ts](apps/web/src/lib/menu-registry-destinations.test.ts)
- [apps/web/src/lib/menu-registry.test.ts](apps/web/src/lib/menu-registry.test.ts)
- [apps/web/src/lib/menu-registry.ts](apps/web/src/lib/menu-registry.ts)
- [apps/web/src/middleware-public-routes.test.ts](apps/web/src/middleware-public-routes.test.ts)
- [apps/web/src/middleware.ts](apps/web/src/middleware.ts)

</details>



## Purpose and Scope

CompanyOS provides multiple frontend entry points and client surfaces tailored to different developer workflows, platforms, and deployment boundaries. These interfaces include a rich web application (`apps/web`), cross-platform mobile client (`apps/mobile`), developer command-line interface (`apps/cli`), and native desktop, terminal (OpenTUI), and browser extension shells (`apps/desktop` / auxiliary tooling). 

This page serves as a high-level architectural overview of the frontend client ecosystem. For deep technical details, implementation specifics, and configuration guides, refer to the individual child pages:
- Web App: For details, see [Web App (apps/web)](#6.1)
- Mobile App: For details, see [Mobile App (apps/mobile)](#6.2)
- CLI: For details, see [CLI (apps/cli)](#6.3)
- Desktop, TUI, Capture & Extensions: For details, see [Desktop, TUI, Capture & Extensions](#6.4)

---

## 6.1 Web App (`apps/web`)

The web application is built on Next.js, serving as the primary control plane, workspace dashboard, chat interface, and administrative UI for CompanyOS. It utilizes a centralized middleware stack (`[apps/web/src/middleware.ts]()`) to handle localized marketing routes, content security policies (CSP), and session identity verification (`[apps/web/src/lib/supabase/middleware-identity.ts]`).

Navigation and command execution are unified via a central menu registry (`[apps/web/src/lib/menu-registry.ts]()`) which exposes items to the Command Palette (`[apps/web/src/features/workspace/command-palette.tsx]()`), sidebars, and settings panels.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request / URL"] --> B["Middleware Ingress"]
        C["Command Palette Search"] --> D["Menu Registry"]
    end
    subgraph "Code Entity Space"
        B --> E["middleware.ts"]
        E --> F["MARKETING_ROUTES"]
        E --> G["PROTECTED_APP_PREFIXES"]
        D --> H["menu-registry.ts"]
        H --> I["getItemsForSurface()"]
        C --> J["command-palette.tsx"]
    end
```
Sources: `apps/web/src/middleware.ts:44-167`, `apps/web/src/lib/menu-registry.ts:1-186`, `apps/web/src/features/workspace/command-palette.tsx:1-112`

For comprehensive documentation on Next.js app structure, middleware rules, menu registration, and environment configuration, see [Web App (apps/web)](#6.1).

---

## 6.2 Mobile App (`apps/mobile`)

The mobile application is an Expo-based cross-platform client designed for iOS and Android. It mirrors key CompanyOS capabilities by integrating mobile navigation primitives, project file viewers, remote session telemetry, and native billing flows. 

For specifics regarding navigation trees, project clients, and native build profiles, see [Mobile App (apps/mobile)](#6.2).

---

## 6.3 CLI (`apps/cli`)

The command-line interface (`apps/cli`) provides local developer tooling, supporting local workspace initializations, session execution, cloud handoffs (`ship`), and remote connector provisioning. It acts as an autonomous extension of CompanyOS directly within local terminal environments.

For information on command trees, authentication flows, and self-hosting options, see [CLI (apps/cli)](#6.3).

---

## 6.4 Desktop, TUI, Capture & Extensions

CompanyOS supports alternative execution environments and capture interfaces outside traditional web browsers:
- **Desktop Shell**: An Electron-based container (`apps/desktop`) providing native window management and auto-updating protocols.
- **OpenTUI**: A terminal-based user interface client for resource-constrained or terminal-native sessions.
- **Capture & Extensions**: Native capture utilities and browser extension panels (such as the Chrome side panel runtime).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Terminal Client"] --> B["Electron Desktop App"]
        C["Browser Extension"] --> D["Capture Surface"]
    end
    subgraph "Code Entity Space"
        A --> E["OpenTUI Client"]
        B --> F["apps/desktop Shell"]
        C --> G["Chrome Panel Integration"]
        D --> H["Native Capture Service"]
    end
```
Sources: `apps/web/src/middleware.ts:127-161`, `apps/web/next.config.ts:1-22`

For full details on hardening, terminal rendering engines, capture daemons, and white-label wrappers, see [Desktop, TUI, Capture & Extensions](#6.4).

---

# Page: Web App (apps/web)

# Web App (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/.env.dev](apps/web/.env.dev)
- [apps/web/.env.prod](apps/web/.env.prod)
- [apps/web/.env.staging](apps/web/.env.staging)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/[locale]/(public)/(marketing)/marketing-shell.tsx](apps/web/src/app/[locale]/(public)/(marketing)/marketing-shell.tsx)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.test.tsx)
- [apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx](apps/web/src/app/[locale]/(public)/(seo)/legal/page.tsx)
- [apps/web/src/app/[locale]/(public)/loopmaxxing/layout.tsx](apps/web/src/app/[locale]/(public)/loopmaxxing/layout.tsx)
- [apps/web/src/app/sitemap.ts](apps/web/src/app/sitemap.ts)
- [apps/web/src/features/workspace/command-palette-search.test.ts](apps/web/src/features/workspace/command-palette-search.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.test.ts](apps/web/src/features/workspace/command-palette-visibility.test.ts)
- [apps/web/src/features/workspace/command-palette-visibility.ts](apps/web/src/features/workspace/command-palette-visibility.ts)
- [apps/web/src/features/workspace/command-palette.test.tsx](apps/web/src/features/workspace/command-palette.test.tsx)
- [apps/web/src/features/workspace/command-palette.tsx](apps/web/src/features/workspace/command-palette.tsx)
- [apps/web/src/features/workspace/settings/settings-panel-body.tsx](apps/web/src/features/workspace/settings/settings-panel-body.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.test.tsx](apps/web/src/features/workspace/settings/settings-panel.test.tsx)
- [apps/web/src/features/workspace/settings/settings-panel.tsx](apps/web/src/features/workspace/settings/settings-panel.tsx)
- [apps/web/src/features/workspace/workspace-palette.test.ts](apps/web/src/features/workspace/workspace-palette.test.ts)
- [apps/web/src/features/workspace/workspace-palette.ts](apps/web/src/features/workspace/workspace-palette.ts)
- [apps/web/src/lib/config.test.ts](apps/web/src/lib/config.test.ts)
- [apps/web/src/lib/config.ts](apps/web/src/lib/config.ts)
- [apps/web/src/lib/env-config.ts](apps/web/src/lib/env-config.ts)
- [apps/web/src/lib/env-schema.test.ts](apps/web/src/lib/env-schema.test.ts)
- [apps/web/src/lib/env-schema.ts](apps/web/src/lib/env-schema.ts)
- [apps/web/src/lib/legal-terms-links.test.ts](apps/web/src/lib/legal-terms-links.test.ts)
- [apps/web/src/lib/legal-terms-redirect.test.ts](apps/web/src/lib/legal-terms-redirect.test.ts)
- [apps/web/src/lib/legal-terms-redirect.ts](apps/web/src/lib/legal-terms-redirect.ts)
- [apps/web/src/lib/loopmaxxing-gate.ts](apps/web/src/lib/loopmaxxing-gate.ts)
- [apps/web/src/lib/menu-registry-destinations.test.ts](apps/web/src/lib/menu-registry-destinations.test.ts)
- [apps/web/src/lib/menu-registry.test.ts](apps/web/src/lib/menu-registry.test.ts)
- [apps/web/src/lib/menu-registry.ts](apps/web/src/lib/menu-registry.ts)
- [apps/web/src/lib/public-env-server.ts](apps/web/src/lib/public-env-server.ts)
- [apps/web/src/middleware-public-routes.test.ts](apps/web/src/middleware-public-routes.test.ts)
- [apps/web/src/middleware.ts](apps/web/src/middleware.ts)
- [infra/scripts/render-web-env.mjs](infra/scripts/render-web-env.mjs)

</details>



## Purpose and scope

`apps/web` is the Next.js browser application. Its shared concerns include request middleware, navigation definitions, the command palette, and deployment-provided runtime configuration. This page gives an architectural map; feature details are covered by the child pages below. [apps/web/next.config.ts:1-21]()[apps/web/src/middleware.ts:1-34]()[apps/web/src/lib/menu-registry.ts:1-17]()[apps/web/src/lib/env-schema.ts:44-57]()

Sources: `apps/web/next.config.ts`, `apps/web/src/middleware.ts`, `apps/web/src/lib/menu-registry.ts`, `apps/web/src/lib/env-schema.ts`

## At a glance

| Concern | Code entity | Role |
|---|---|---|
| Next.js configuration | `next.config.ts` | Loads framework integrations and performs build-time content and asset setup. [apps/web/next.config.ts:1-21]() |
| Request routing and access | `src/middleware.ts` | Defines public, marketing, and protected route categories and imports locale and session helpers. [apps/web/src/middleware.ts:1-34]()[apps/web/src/middleware.ts:42-47]()[apps/web/src/middleware.ts:120-167]() |
| Navigation | `src/lib/menu-registry.ts` | Central menu definitions consumed by multiple UI surfaces, including the command palette. [apps/web/src/lib/menu-registry.ts:1-17]() |
| Command palette | `src/features/workspace/command-palette.tsx` | Combines registry navigation with workspace and settings-related palette behavior. [apps/web/src/features/workspace/command-palette.tsx:65-92]()[apps/web/src/features/workspace/command-palette.tsx:107-124]() |
| Runtime configuration | `src/lib/env-schema.ts`, `src/lib/public-env-server.ts`, `src/lib/env-config.ts` | Validate, assemble, and read browser/server runtime settings. [apps/web/src/lib/env-schema.ts:44-57]()[apps/web/src/lib/public-env-server.ts:17-30]()[apps/web/src/lib/env-config.ts:11-19]() |

Sources: `apps/web/next.config.ts`, `apps/web/src/middleware.ts`, `apps/web/src/lib/menu-registry.ts`, `apps/web/src/features/workspace/command-palette.tsx`, `apps/web/src/lib/env-schema.ts`, `apps/web/src/lib/public-env-server.ts`, `apps/web/src/lib/env-config.ts`

### Request-to-UI overview

The middleware separates public paths from protected app paths and applies locale/session-related routing. Once the application renders, shared menu definitions feed navigation surfaces, while the command palette also assembles workspace and settings entries. [apps/web/src/middleware.ts:42-47]()[apps/web/src/middleware.ts:120-167]()[apps/web/src/lib/menu-registry.ts:3-17]()[apps/web/src/features/workspace/command-palette.tsx:65-92]()

**Diagram: Request paths and navigation entities**

```mermaid
flowchart LR
  Request["Incoming request"] --> Middleware["src/middleware.ts"]
  Middleware --> PublicRoutes["PUBLIC_ROUTES"]
  Middleware --> ProtectedPrefixes["PROTECTED_APP_PREFIXES"]
  Middleware --> LocaleRouting["i18n routing helpers"]
  AppUI["Rendered app UI"] --> Registry["src/lib/menu-registry.ts"]
  Registry --> Palette["commandPalette surface"]
  Registry --> Sidebar["leftSidebar and rightSidebar"]
  Palette --> Component["src/features/workspace/command-palette.tsx"]
  Component --> WorkspaceRows["workspace-palette helpers"]
  Component --> SettingsRows["settings-palette-items"]
```

Sources: `apps/web/src/middleware.ts`, `apps/web/src/lib/menu-registry.ts`, `apps/web/src/features/workspace/command-palette.tsx`

## Middleware and route boundaries

`src/middleware.ts` imports locale-routing, environment-protection, maintenance-bypass, and Supabase identity helpers. It declares route categories including marketing routes, protected app prefixes, and public routes; the exact route policy and redirect behavior belong in the middleware implementation and its tests. [apps/web/src/middleware.ts:1-34]()[apps/web/src/middleware.ts:42-47]()[apps/web/src/middleware.ts:120-190]()

For details on workspace access boundaries and authentication flows, see [Workspace UI & Settings](#6.1.1) and [Auth, IAM Admin & SSO Setup](#6.1.2). [apps/web/src/middleware.ts:120-190]()

Sources: `apps/web/src/middleware.ts`

## Navigation registry and command palette

`menu-registry.ts` is documented as the single source of truth for menu items. Each item declares its group, behavior, and `showIn` surfaces; the surface type includes `commandPalette`, `rightSidebar`, `leftSidebar`, and `userMenu`. [apps/web/src/lib/menu-registry.ts:3-17]()[apps/web/src/lib/menu-registry.ts:83-108]()[apps/web/src/lib/menu-registry.ts:149-165]()

The command-palette component consumes registry entries and adds workspace and settings palette data. Its companion tests cover search behavior, item identity, and settings-tab reachability, helping keep palette destinations aligned with the settings model. [apps/web/src/features/workspace/command-palette.tsx:75-92]()[apps/web/src/features/workspace/command-palette.tsx:107-112]()[apps/web/src/features/workspace/command-palette-search.test.ts:94-119]()[apps/web/src/features/workspace/command-palette.test.tsx:61-97]()

**Diagram: Navigation concepts mapped to code entities**

```mermaid
flowchart TD
  MenuItem["MenuItemDef"] --> Registry["menuRegistry"]
  Registry --> SurfaceFilter["getItemsForSurface"]
  SurfaceFilter --> PaletteSurface["commandPalette"]
  SurfaceFilter --> SidebarSurfaces["leftSidebar and rightSidebar"]
  PaletteSurface --> PaletteComponent["command-palette.tsx"]
  PaletteComponent --> SearchText["buildPaletteSearchText"]
  PaletteComponent --> SettingsGroups["settingsPaletteGroups"]
  SettingsGroups --> SettingsTabs["SettingsTab destinations"]
  Registry --> Translation["translateMenuItem"]
```

Sources: `apps/web/src/lib/menu-registry.ts`, `apps/web/src/features/workspace/command-palette.tsx`, `apps/web/src/features/workspace/command-palette-search.test.ts`, `apps/web/src/features/workspace/command-palette.test.tsx`

## Runtime environment and deployment switches

`env-schema.ts` validates the runtime configuration, including Supabase and backend URLs, optional webhook origin, feature switches, authentication options, and version metadata. The URL schemas accept either absolute HTTP(S) URLs or root-relative paths, supporting same-origin proxy deployments as well as direct server-side URLs. [apps/web/src/lib/env-schema.ts:4-21]()[apps/web/src/lib/env-schema.ts:23-42]()[apps/web/src/lib/env-schema.ts:44-113]()

On the server, `getServerPublicEnv()` reads public configuration and can apply domain aliases based on the request host. `serializeRuntimeConfigScript()` creates the browser bootstrap assignment. `getEnv()` reads that runtime payload in the browser, falls back to process environment on the server, and parses the result through the shared schema. [apps/web/src/lib/public-env-server.ts:8-19]()[apps/web/src/lib/public-env-server.ts:21-50]()[apps/web/src/lib/public-env-server.ts:63-73]()[apps/web/src/lib/env-config.ts:11-27]()[apps/web/src/lib/env-config.ts:107-111]()

**Diagram: Runtime configuration flow**

```mermaid
flowchart LR
  ProcessEnv["process.env"] --> ServerReader["readServerPublicEnv"]
  ServerReader --> Parser["parseRuntimeEnv"]
  Parser --> PublicEnv["getServerPublicEnv"]
  PublicEnv --> Serializer["serializeRuntimeConfigScript"]
  Serializer --> BrowserGlobals["window.__KORTIX_RUNTIME_CONFIG"]
  BrowserGlobals --> ClientReader["readRawEnv"]
  ClientReader --> GetEnv["getEnv"]
  GetEnv --> RuntimeSchema["RuntimeEnvSchema"]
```

Sources: `apps/web/src/lib/public-env-server.ts`, `apps/web/src/lib/env-config.ts`, `apps/web/src/lib/env-schema.ts`

Feature switches are exposed through `getEnv()` and convenience predicates in `src/lib/config.ts`; examples include billing, connectors, managed-provider visibility, and account-creation restrictions. These frontend switches control presentation, while the code comments identify backend enforcement for certain restricted operations as authoritative. [apps/web/src/lib/config.ts:15-24]()[apps/web/src/lib/config.ts:62-89]()[apps/web/src/lib/config.ts:91-106]()

For detailed billing, marketing, and docs surfaces, see [Billing UI, Marketing & Docs Content](#6.1.3). For browser telemetry and error handling, see [Browser Error Noise & Client Telemetry](#6.1.4). [apps/web/src/lib/config.ts:15-24]()[apps/web/src/lib/config.ts:26-59]()

Sources: `apps/web/src/lib/env-schema.ts`, `apps/web/src/lib/public-env-server.ts`, `apps/web/src/lib/env-config.ts`, `apps/web/src/lib/config.ts`

## Next.js build configuration

`next.config.ts` composes Next.js integrations and imports helpers for localization, redirects, security headers, and build assets. The shown configuration also refreshes content timestamps and verifies that required viewer WebAssembly and emoji dataset outputs exist, failing the config load if required assets are missing. [apps/web/next.config.ts:1-21]()[apps/web/next.config.ts:33-47]()[apps/web/next.config.ts:49-80]()[apps/web/next.config.ts:83-113]()

The same file documents a production-build guarantee for the Blume docs output: the docs build is run from the config-loading path because the deployment build command may invoke `next build` directly. [apps/web/next.config.ts:115-133]()

Sources: `apps/web/next.config.ts`

## Child pages

- [Workspace UI & Settings](#6.1.1) — Project shell, workspace creation, settings tabs, apps view, and access boundaries.
- [Auth, IAM Admin & SSO Setup](#6.1.2) — Auth pages and callbacks, IAM cards, SSO/SCIM setup, and enterprise upsell.
- [Billing UI, Marketing & Docs Content](#6.1.3) — Upgrade modals, billing tabs, marketing pages, blog/docs content, and SEO.
- [Browser Error Noise & Client Telemetry](#6.1.4) — Noise rules, golden verdicts, analytics configuration, and browser auth tokens.

Sources: `apps/web/src/middleware.ts`, `apps/web/src/lib/config.ts`, `apps/web/next.config.ts`, `apps/web/src/lib/env-config.ts`

---

# Page: Workspace UI & Settings

# Workspace UI & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/web/src/app/[locale]/(app)/inbox/page.tsx](apps/web/src/app/[locale]/(app)/inbox/page.tsx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/common/error-boundary.tsx](apps/web/src/components/common/error-boundary.tsx)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/apps/app-preview.test.tsx](apps/web/src/features/apps/app-preview.test.tsx)
- [apps/web/src/features/apps/apps-feature-gate.test.ts](apps/web/src/features/apps/apps-feature-gate.test.ts)
- [apps/web/src/features/apps/apps-view.tsx](apps/web/src/features/apps/apps-view.tsx)
- [apps/web/src/features/workspace/account-top-bar.test.tsx](apps/web/src/features/workspace/account-top-bar.test.tsx)
- [apps/web/src/features/workspace/account-top-bar.tsx](apps/web/src/features/workspace/account-top-bar.tsx)
- [apps/web/src/features/workspace/new/new-workspace-page.name-input.test.tsx](apps/web/src/features/workspace/new/new-workspace-page.name-input.test.tsx)
- [apps/web/src/features/workspace/new/new-workspace-page.tsx](apps/web/src/features/workspace/new/new-workspace-page.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/features/workspace/project-selector/project-selector.test.tsx](apps/web/src/features/workspace/project-selector/project-selector.test.tsx)
- [apps/web/src/features/workspace/project-selector/project-selector.tsx](apps/web/src/features/workspace/project-selector/project-selector.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [packages/ui/src/workspace/new/workspace-name.test.ts](packages/ui/src/workspace/new/workspace-name.test.ts)
- [packages/ui/src/workspace/new/workspace-name.ts](packages/ui/src/workspace/new/workspace-name.ts)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)
- [tests/e2e/specs/39-profile-avatar-user-menu.spec.ts](tests/e2e/specs/39-profile-avatar-user-menu.spec.ts)

</details>



This section details the frontend implementation of the workspace environment in `apps/web` (`apps/web/src/features/workspace/project-layout/project-shell.tsx` [apps/web/src/features/workspace/project-layout/project-shell.tsx:1-139]()), workspace creation flows, settings navigation panels, and project application management views (`AppsView`) [apps/web/src/features/apps/apps-view.tsx:89-101](). It covers runtime state orchestration, TanStack Query integration, access boundaries, and design system integration (`apps/web/src/app/globals.css`) [apps/web/src/app/globals.css:1-155]().

---

## 1. Project Shell Architecture (`ProjectShell`)

The project shell acts as the primary layout wrapper for an active project session. It manages core UI contexts, data prefetching, command palette shortcuts, and sidebar state persistence.

```mermaid
graph TD
    subgraph "Natural Language Space: Project Shell Initialization"
        A["Load Workspace Route"] --> B["Read Sidebar Cookie"]
        B --> C["Fetch Project Summary & Detail"]
        C --> D["Synchronize Gateway Catalog"]
        D --> E["Render ProjectShell Container"]
    end

    subgraph "Code Entity Space: Shell Components"
        E --> F["ProjectShell() in project-shell.tsx"]
        F --> G["useQuery(qk.project.detail)"]
        F --> H["useQuery(qk.project.summary)"]
        F --> I["useGatewayCatalogSync()"]
        F --> J["ProjectSidebar & WorkspaceSwitcher"]
    end
```
*Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:94-118]()*

The `ProjectShell` component initializes client-side data hooks, validates user authentication scopes, and manages the sidebar state via persistent cookies. 

- **Query Management**: It mounts data fetching for project details via `useQuery` using query keys (`qk.project.detail` and `qk.project.summary`) [apps/web/src/features/workspace/project-layout/project-shell.tsx:101-115]() to fetch account associations and git metadata asynchronously.
- **Side Effects**: It invokes `useGatewayCatalogSync` [apps/web/src/features/workspace/project-layout/project-shell.tsx:118]() and pre-fetches customization preferences (`useCustomizePrefetch`) [apps/web/src/features/workspace/project-layout/project-shell.tsx:121]() to remove latency when navigating between workspace tabs.
- **State Persistence**: The sidebar's open/collapsed state is parsed from the `sidebar_state` cookie using `readSidebarOpenCookie()` [apps/web/src/features/workspace/project-layout/project-shell.tsx:89-95](), ensuring zero hydration mismatch during server-side rendering phases.

Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:83-139]()

---

## 2. Workspace Creation Flow

Workspace creation provisions new isolated project entities within CompanyOS. The flow manages workspace naming constraints, slug generation, and initial account bindings.

- **Form Validation**: Inputs are validated against project name conventions and reserved slug lists via helper utilities (`packages/ui/src/workspace/new/workspace-name.ts`).
- **API Integration**: Submissions invoke workspace creation endpoints through the SDK client, triggering backend database insertions in `packages/db` and generating the initial `kortix.yaml` manifest framework for the project repository.

Sources: [packages/ui/src/workspace/new/workspace-name.ts](), [apps/web/src/features/workspace/new/new-workspace-page.tsx]()

---

## 3. Settings Tabs & Administration

The settings panel architecture (`SettingsPanel` in `apps/web/src/features/workspace/settings/settings-panel.tsx`) segments administrative capabilities across distinct resource boundaries.

- **Tab Routing**: Settings tabs categorize operations into account management, IAM permissions, API keys, billing configurations, and integration connectors.
- **Graduated Sections**: Complex configuration segments leverage `isAccountGraduatedSection` and `legacySectionRedirect` helpers to handle deprecated navigation routes gracefully and forward users to updated settings panes.

Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:30-34]()

---

## 4. Project Apps View (`AppsView`)

The Apps view (`AppsView`) renders deployed applications, internal preview surfaces, and background service runners associated with a workspace.

```mermaid
graph TD
    subgraph "Natural Language Space: Project Apps Rendering"
        K["Navigate to /apps Route"] --> L["Fetch Project Apps"]
        L --> M["Evaluate User Permissions"]
        M --> N{"Determine Surface Scope"}
        N -->|Global Scope| O["Render Grid & Background Lists"]
        N -->|Agent Scope| P["Render Agent Resource Grants & Tabs"]
    end

    subgraph "Code Entity Space: Apps Implementation"
        L --> Q["useProjectApps() SDK Hook"]
        M --> R["useProjectCan() Permission Check"]
        O --> S["gridApps() & hiddenApps()"]
        P --> T["GrantModeTabs & agentGrantRows()"]
        S --> U["AppView & AppPreview Components"]
    end
```
*Sources: [apps/web/src/features/apps/apps-view.tsx:89-136]()*

### Implementation Details

- **Dual-Mode Operation**: `AppsView` supports two distinct scopes via its `surface` property (`ResourceScope`) [apps/web/src/features/apps/apps-view.tsx:89-96]()]:
  1. `global`: Renders the project-wide `/apps` dashboard displaying all active and background applications [apps/web/src/features/apps/apps-view.tsx:82]().
  2. `agent`: Integrates inside the agent editor pane to manage resource grants (`agents.<name>.apps`), utilizing `GrantModeTabs` and `agentGrantRows()` to control app access permissions [apps/web/src/features/apps/apps-view.tsx:10-17, 82-88]().
- **Density & Layout**: Grid density is managed via `useAppGridColumns()` [apps/web/src/features/apps/apps-view.tsx:47, 133](), persisting column layout preferences in local storage (`APP_GRID_COLUMNS_STORAGE_KEY`) [apps/web/src/features/apps/apps-view.tsx:53]().
- **Background Applications**: Applications running without an active tile interface are filtered via `hiddenApps()` and displayed in an expandable background processes list [apps/web/src/features/apps/apps-view.tsx:50, 136]().

Sources: [apps/web/src/features/apps/apps-view.tsx:1-145]()

---

## 5. Access Boundaries & Security

Project interfaces enforce granular access control boundaries using evaluation hooks before rendering action buttons or mutating workspace resources.

- **Action Probes**: Components call `useProjectCan(projectId, action)` to verify permissions against specific policy rules [apps/web/src/features/apps/apps-view.tsx:113-116]() (e.g., `PROJECT_ACTIONS.PROJECT_APP_WRITE`, `PROJECT_APP_DEPLOY`, `PROJECT_APP_ADMIN`).
- **Graceful Degradation**: When permissions are absent, control elements drop write operations and render read-only projections, preventing unauthorized state mutations at the UI layer.

Sources: [apps/web/src/features/apps/apps-view.tsx:108-116]()

---

# Page: Auth, IAM Admin & SSO Setup

# Auth, IAM Admin & SSO Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/integration-private-channels-http.test.ts](apps/api/src/__tests__/integration-private-channels-http.test.ts)
- [apps/api/src/__tests__/unit-tunnel-auth.test.ts](apps/api/src/__tests__/unit-tunnel-auth.test.ts)
- [apps/api/src/tunnel/core/rate-limiter.ts](apps/api/src/tunnel/core/rate-limiter.ts)
- [apps/api/src/tunnel/index.ts](apps/api/src/tunnel/index.ts)
- [apps/api/src/tunnel/routes/auth.ts](apps/api/src/tunnel/routes/auth.ts)
- [apps/api/src/tunnel/routes/connections.ts](apps/api/src/tunnel/routes/connections.ts)
- [apps/api/src/tunnel/routes/device-auth.ts](apps/api/src/tunnel/routes/device-auth.ts)
- [apps/web/public/sso-setup/google/attribute-mapping-1.png](apps/web/public/sso-setup/google/attribute-mapping-1.png)
- [apps/web/public/sso-setup/google/create-app-2.png](apps/web/public/sso-setup/google/create-app-2.png)
- [apps/web/src/app/(auth)/auth/callback/route.test.ts](apps/web/src/app/(auth)/auth/callback/route.test.ts)
- [apps/web/src/app/(auth)/auth/callback/route.ts](apps/web/src/app/(auth)/auth/callback/route.ts)
- [apps/web/src/app/(auth)/auth/callback/signup-destination.test.ts](apps/web/src/app/(auth)/auth/callback/signup-destination.test.ts)
- [apps/web/src/app/[locale]/(auth)/auth/email-link-step.test.tsx](apps/web/src/app/[locale]/(auth)/auth/email-link-step.test.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx](apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/entry-link-default.test.tsx](apps/web/src/app/[locale]/(auth)/auth/entry-link-default.test.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/page.tsx](apps/web/src/app/[locale]/(auth)/auth/page.tsx)
- [apps/web/src/app/not-found-messages.test.tsx](apps/web/src/app/not-found-messages.test.tsx)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/components/iam/enterprise-upsell.test.ts](apps/web/src/components/iam/enterprise-upsell.test.ts)
- [apps/web/src/components/iam/enterprise-upsell.tsx](apps/web/src/components/iam/enterprise-upsell.tsx)
- [apps/web/src/components/iam/identity-intro.tsx](apps/web/src/components/iam/identity-intro.tsx)
- [apps/web/src/components/iam/scim-card.tsx](apps/web/src/components/iam/scim-card.tsx)
- [apps/web/src/components/iam/sso-card.tsx](apps/web/src/components/iam/sso-card.tsx)
- [apps/web/src/features/sso-setup/guides.ts](apps/web/src/features/sso-setup/guides.ts)
- [apps/web/src/features/sso-setup/setup-wizard.tsx](apps/web/src/features/sso-setup/setup-wizard.tsx)
- [apps/web/src/features/sso-setup/sso-setup.test.ts](apps/web/src/features/sso-setup/sso-setup.test.ts)
- [apps/web/src/i18n/request.ts](apps/web/src/i18n/request.ts)
- [apps/web/src/lib/auth/return-url.test.mts](apps/web/src/lib/auth/return-url.test.mts)
- [apps/web/src/lib/auth/return-url.test.ts](apps/web/src/lib/auth/return-url.test.ts)
- [apps/web/src/lib/auth/return-url.ts](apps/web/src/lib/auth/return-url.ts)
- [apps/web/src/lib/scim-url.test.ts](apps/web/src/lib/scim-url.test.ts)
- [apps/web/src/lib/scim-url.ts](apps/web/src/lib/scim-url.ts)
- [apps/web/src/middleware-desktop-legacy-paths.test.ts](apps/web/src/middleware-desktop-legacy-paths.test.ts)
- [tests/src/flows/tunnel.flow.ts](tests/src/flows/tunnel.flow.ts)
- [tests/src/flows/workspace-routes.flow.ts](tests/src/flows/workspace-routes.flow.ts)

</details>



## Purpose and Scope
This document details the authentication infrastructure, Identity and Access Management (IAM) administration components, SAML Single Sign-On (SSO) setup wizards, System for Cross-domain Identity Management (SCIM) directory synchronization, and enterprise tier entitlement gates within Kortix CompanyOS (`apps/web` and `apps/api`).

---

## 1. Unified Authentication Pipeline & Callbacks

CompanyOS implements a unified authentication interface via `AuthPage` (`apps/web/src/app/[locale]/(auth)/auth/page.tsx:1-169`), combining login and registration into a single email-first entry flow. Rather than presenting explicit sign-in versus sign-up toggles, typing an email evaluates its existence server-side. Depending on the result, the UI routes the user to password authentication, magic links, or OTP code validation via `EmailLinkStep` (`apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx:1-54`).

Authentication callbacks from external IdPs or Supabase GoTrue are captured by the web callback route handler (`apps/web/src/app/(auth)/auth/callback/route.ts:1-116`). This router handles code/token exchanges, desktop/mobile app session bouncing, and expired token recovery.

```mermaid
graph TD
  User["User Browser"] -->|Submits Email| AuthPage["AuthPage (apps/web/src/app/[locale]/(auth)/auth/page.tsx)"]
  AuthPage -->|Resolves Mode| ResolveAuthMode["resolveAuthMode (apps/web/src/app/[locale]/(auth)/auth/page.tsx)"]
  AuthPage -->|Sends Link/OTP| EmailLinkStep["EmailLinkStep (apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx)"]
  EmailLinkStep -->|User clicks link| AuthCallback["AuthCallback Route (apps/web/src/app/(auth)/auth/callback/route.ts)"]
  AuthCallback -->|Exchanges code/token| SupabaseAuth["Supabase GoTrue Engine"]
  AuthCallback -->|Sanitizes Return URL| Sanitizer["sanitizeAuthReturnUrl (apps/web/src/lib/auth/return-url.ts)"]
  Sanitizer -->|Redirects to target| Dashboard["Dashboard / Workspace Landing"]

  style AuthPage fill:none,stroke:#000,stroke-width:1px
  style AuthCallback fill:none,stroke:#000,stroke-width:1px
  style Sanitizer fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Unified authentication request pipeline bridging client views to server callbacks.*

Sources: 
- `apps/web/src/app/[locale]/(auth)/auth/page.tsx:1-169`
- `apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx:1-54`
- `apps/web/src/app/(auth)/auth/callback/route.ts:1-116`

---

## 2. Return URL Sanitization & Navigation Security

To prevent open redirect vulnerabilities and post-authentication routing attacks (such as dropping brand-new accounts onto foreign projects), return URLs are strictly processed by `sanitizeAuthReturnUrl` and `resolveNewAccountReturnUrl` (`apps/web/src/lib/auth/return-url.ts:1-146`).

Key validation rules implemented in `apps/web/src/lib/auth/return-url.ts:53-110`:
- **Path Confinement**: URLs must be relative paths starting with a single `/`. Off-origin URLs, protocol-relative strings (`//`), backslashes, and control characters are stripped.
- **Normalization**: Paths are normalized via `new URL()` to evaluate dot segments (`..`) before checking prefixes, preventing path traversal bypasses.
- **Legacy Filtering**: Dangerous endpoints such as `/logout`, `/dashboard`, or raw `/workspaces` are overridden to point to the secure landing path (`PROJECT_LANDING_PATH`).
- **New Account Safety**: `resolveNewAccountReturnUrl` checks `isSignupSafeReturnUrl` to ensure new users are routed to onboarding or allowed invite flows rather than account-scoped resources created prior to their identity.

Sources:
- `apps/web/src/lib/auth/return-url.ts:1-146`

---

## 3. Identity & Access Management (IAM) Admin Cards

Organization administrators manage SAML SSO and SCIM directory integrations directly from account settings using dedicated UI cards (`apps/web/src/components/iam/sso-card.tsx` and `apps/web/src/components/iam/scim-card.tsx`).

### SAML SSO Card (`SsoCard`)
- **SP Details (`SpDetails`)**: Renders copyable Service Provider configuration data (Entity ID and Reply ACS URL) computed from runtime environment configs via `buildSamlSpUrls` (`apps/web/src/components/iam/sso-card.tsx:75-131`).
- **Group Mapping**: Integrates `PrincipalPicker` and group mapping handlers (`createSsoGroupMapping`, `deleteSsoGroupMapping`) to sync IdP groups with CompanyOS organization permissions (`apps/web/src/components/iam/sso-card.tsx:144-179`).

### SCIM Provisioning Card (`ScimCard`)
- **Bearer Tokens**: Generates, lists, and revokes long-lived SCIM bearer tokens (`createScimToken`, `revokeScimToken`). Secrets are displayed exactly once upon creation.
- **Provisioning Health (`ProvisioningHealthPanel`)**: Polls account member and group endpoints (`listAccountMembers`, `listGroups`) to supply real-time synchronization metrics and freshness tracking (`apps/web/src/components/iam/scim-card.tsx:81-171`).

Sources:
- `apps/web/src/components/iam/sso-card.tsx:1-131`
- `apps/web/src/components/iam/scim-card.tsx:1-171`

---

## 4. Guided SSO & Directory Sync (SCIM) Setup Wizard

Complex enterprise IdP onboarding is streamlined via the guided setup wizard (`apps/web/src/features/sso-setup/setup-wizard.tsx:1-177`), driven by structured provider guides (`apps/web/src/features/sso-setup/guides.ts:1-138`).

```mermaid
graph TD
  IAMCard["IAM Settings Card (sso-card.tsx / scim-card.tsx)"] -->|Launches Wizard| SetupWizard["SetupWizard (apps/web/src/features/sso-setup/setup-wizard.tsx)"]
  SetupWizard -->|Loads Metadata & Steps| Guides["ProviderGuides (apps/web/src/features/sso-setup/guides.ts)"]
  SetupWizard -->|Persists Progress| LocalStorage["Window.localStorage (storageKey)"]
  SetupWizard -->|Stashes Metadata XML/URL| MetadataStash["loadMetadataStash / saveMetadataStash"]
  SetupWizard -->|Executes Import/Mint| IamClient["IAM Client API (apps/web/src/lib/iam-client.ts)"]
  IamClient -->|Persists Provider config| ApiService["Bun/Hono Backend (apps/api)"]

  style SetupWizard fill:none,stroke:#000,stroke-width:1px
  style Guides fill:none,stroke:#000,stroke-width:1px
  style IamClient fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Guided SSO/SCIM setup wizard architecture and state management.*

### Wizard Workflow & Implementation Details
- **Provider Selection**: Screen 1 allows admins to pick an IdP (Microsoft Entra, Okta, Google Workspace, Cloudflare, PingOne, Auth0, or Custom). Brand logos are mapped via `PROVIDER_ICONS` (`apps/web/src/features/sso-setup/setup-wizard.tsx:77-87`).
- **Step-by-Step Guides (`PROVIDER_GUIDES` & `SCIM_PROVIDER_GUIDES`)**: Each guide defines ordered `StepBlock` items supporting prose, schematic console mockups (`StepSchematic`), copyable SP values, and claim-mapping tables (`apps/web/src/features/sso-setup/guides.ts:28-72`).
- **Inline Pivotal Steps**: SSO wizard steps capture metadata URLs or XML inputs inline (`metadata-input`), stashing them in `localStorage` via `saveMetadataStash` so the subsequent import step (`importSsoProviderFromMetadata`) requires zero context switching (`apps/web/src/features/sso-setup/setup-wizard.tsx:135-160`).
- **Progress Persistence**: Step completion states are persisted per account, flow, and provider using `storageKey` (`apps/web/src/features/sso-setup/setup-wizard.tsx:108-129`).

Sources:
- `apps/web/src/features/sso-setup/setup-wizard.tsx:1-177`
- `apps/web/src/features/sso-setup/guides.ts:1-138`
- `apps/web/src/features/sso-setup/sso-setup.test.ts:1-101`

---

## 5. Enterprise Upsell & Entitlement Gates

Feature access for advanced IAM controls (SAML SSO, SCIM sync, audit logs) is guarded by entitlement checks. When non-entitled accounts attempt to access identity configurations, the interface replaces management panels with the enterprise upsell component (`apps/web/src/components/iam/enterprise-upsell.tsx`).

The wizard checks account entitlements before rendering, ensuring organizations on standard tiers are guided smoothly toward upgrading their subscription without exposing restricted administrative APIs.

Sources:
- `apps/web/src/features/sso-setup/setup-wizard.tsx:34-118`
- `apps/web/src/components/iam/enterprise-upsell.tsx:1-50`

---

# Page: Billing UI, Marketing & Docs Content

# Billing UI, Marketing & Docs Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/content/docs/developers.mdx](apps/web/content/docs/developers.mdx)
- [apps/web/source.config.ts](apps/web/source.config.ts)
- [apps/web/src/app/(system)/api/ai/route.ts](apps/web/src/app/(system)/api/ai/route.ts)
- [apps/web/src/app/[locale]/(public)/loopmaxxing/page.tsx](apps/web/src/app/[locale]/(public)/loopmaxxing/page.tsx)
- [apps/web/src/app/[locale]/presentations/film/engine/film-contract.test.ts](apps/web/src/app/[locale]/presentations/film/engine/film-contract.test.ts)
- [apps/web/src/app/[locale]/presentations/film/films/launch/act-3.tsx](apps/web/src/app/[locale]/presentations/film/films/launch/act-3.tsx)
- [apps/web/src/app/[locale]/presentations/layout.tsx](apps/web/src/app/[locale]/presentations/layout.tsx)
- [apps/web/src/components/blog/blog-cta.tsx](apps/web/src/components/blog/blog-cta.tsx)
- [apps/web/src/components/home/footer.tsx](apps/web/src/components/home/footer.tsx)
- [apps/web/src/components/home/navbar.test.tsx](apps/web/src/components/home/navbar.test.tsx)
- [apps/web/src/components/home/navbar.tsx](apps/web/src/components/home/navbar.tsx)
- [apps/web/src/components/home/product-menu.tsx](apps/web/src/components/home/product-menu.tsx)
- [apps/web/src/components/site-link.test.tsx](apps/web/src/components/site-link.test.tsx)
- [apps/web/src/features/accounts/settings/billing-tab.test.tsx](apps/web/src/features/accounts/settings/billing-tab.test.tsx)
- [apps/web/src/features/accounts/settings/billing-tab.tsx](apps/web/src/features/accounts/settings/billing-tab.tsx)
- [apps/web/src/features/auth/auth-mobile-logo.test.tsx](apps/web/src/features/auth/auth-mobile-logo.test.tsx)
- [apps/web/src/features/auth/sso-required.tsx](apps/web/src/features/auth/sso-required.tsx)
- [apps/web/src/features/billing/account-overview.tsx](apps/web/src/features/billing/account-overview.tsx)
- [apps/web/src/features/billing/account-storage.tsx](apps/web/src/features/billing/account-storage.tsx)
- [apps/web/src/features/billing/cost-explorer/cost-summary-tiles.tsx](apps/web/src/features/billing/cost-explorer/cost-summary-tiles.tsx)
- [apps/web/src/features/billing/credit-activity-feed.tsx](apps/web/src/features/billing/credit-activity-feed.tsx)
- [apps/web/src/features/billing/credit-topup-section.tsx](apps/web/src/features/billing/credit-topup-section.tsx)
- [apps/web/src/features/billing/credit-transactions.tsx](apps/web/src/features/billing/credit-transactions.tsx)
- [apps/web/src/features/billing/global-upgrade-modal.tsx](apps/web/src/features/billing/global-upgrade-modal.tsx)
- [apps/web/src/features/billing/plan-card.test.ts](apps/web/src/features/billing/plan-card.test.ts)
- [apps/web/src/features/billing/plan-card.tsx](apps/web/src/features/billing/plan-card.tsx)
- [apps/web/src/features/billing/plan-status.test.ts](apps/web/src/features/billing/plan-status.test.ts)
- [apps/web/src/features/billing/plan-status.tsx](apps/web/src/features/billing/plan-status.tsx)
- [apps/web/src/features/billing/pricing-plan-card.tsx](apps/web/src/features/billing/pricing-plan-card.tsx)
- [apps/web/src/features/billing/transactions-table.tsx](apps/web/src/features/billing/transactions-table.tsx)
- [apps/web/src/features/billing/use-change-credit-plan.ts](apps/web/src/features/billing/use-change-credit-plan.ts)
- [apps/web/src/features/contact/demo-booking.test.ts](apps/web/src/features/contact/demo-booking.test.ts)
- [apps/web/src/features/contact/demo-booking.ts](apps/web/src/features/contact/demo-booking.ts)
- [apps/web/src/features/contact/demo-qualifier-modal.tsx](apps/web/src/features/contact/demo-qualifier-modal.tsx)
- [apps/web/src/features/contact/request-demo-provider.tsx](apps/web/src/features/contact/request-demo-provider.tsx)
- [apps/web/src/features/marketing/about/about-page.tsx](apps/web/src/features/marketing/about/about-page.tsx)
- [apps/web/src/features/marketing/about/content.ts](apps/web/src/features/marketing/about/content.ts)
- [apps/web/src/features/marketing/careers/careers-page.tsx](apps/web/src/features/marketing/careers/careers-page.tsx)
- [apps/web/src/features/marketing/hero-surfaces.tsx](apps/web/src/features/marketing/hero-surfaces.tsx)
- [apps/web/src/features/marketing/hero.tsx](apps/web/src/features/marketing/hero.tsx)
- [apps/web/src/features/marketing/how-it-work/step/step-models.tsx](apps/web/src/features/marketing/how-it-work/step/step-models.tsx)
- [apps/web/src/features/marketing/how-it-work/step/step-source-of-truth.tsx](apps/web/src/features/marketing/how-it-work/step/step-source-of-truth.tsx)
- [apps/web/src/features/marketing/landing/code-panels.tsx](apps/web/src/features/marketing/landing/code-panels.tsx)
- [apps/web/src/features/marketing/landing/content.ts](apps/web/src/features/marketing/landing/content.ts)
- [apps/web/src/features/marketing/one-prompt/agent-sessions.ts](apps/web/src/features/marketing/one-prompt/agent-sessions.ts)
- [apps/web/src/features/marketing/one-prompt/engine-grid.tsx](apps/web/src/features/marketing/one-prompt/engine-grid.tsx)
- [apps/web/src/features/marketing/one-prompt/factory-content.ts](apps/web/src/features/marketing/one-prompt/factory-content.ts)
- [apps/web/src/features/marketing/one-prompt/hero-runs.ts](apps/web/src/features/marketing/one-prompt/hero-runs.ts)
- [apps/web/src/features/marketing/one-prompt/loops-content.ts](apps/web/src/features/marketing/one-prompt/loops-content.ts)
- [apps/web/src/features/marketing/open-source/content.ts](apps/web/src/features/marketing/open-source/content.ts)
- [apps/web/src/features/marketing/pricing/credit-ladder.tsx](apps/web/src/features/marketing/pricing/credit-ladder.tsx)
- [apps/web/src/lib/blog-posts.ts](apps/web/src/lib/blog-posts.ts)
- [apps/web/src/lib/seo/content-timestamps.json](apps/web/src/lib/seo/content-timestamps.json)
- [apps/web/src/lib/seo/coverage-manifest.ts](apps/web/src/lib/seo/coverage-manifest.ts)
- [apps/web/src/lib/seo/llms.ts](apps/web/src/lib/seo/llms.ts)
- [apps/web/src/lib/seo/public-content.test.ts](apps/web/src/lib/seo/public-content.test.ts)
- [apps/web/src/lib/seo/public-content.ts](apps/web/src/lib/seo/public-content.ts)
- [apps/web/src/lib/seo/rate-limit.ts](apps/web/src/lib/seo/rate-limit.ts)
- [apps/web/src/lib/site-config.ts](apps/web/src/lib/site-config.ts)
- [packages/starter/templates/managed/skills/kortix-onboarding/SKILL.md](packages/starter/templates/managed/skills/kortix-onboarding/SKILL.md)
- [packages/ui/src/internal/billing/compute-pricing.test.ts](packages/ui/src/internal/billing/compute-pricing.test.ts)
- [packages/ui/src/internal/billing/compute-pricing.ts](packages/ui/src/internal/billing/compute-pricing.ts)
- [packages/ui/src/internal/stores/upgrade-dialog-store.ts](packages/ui/src/internal/stores/upgrade-dialog-store.ts)
- [packages/ui/src/session/prompts/question-labels.test.ts](packages/ui/src/session/prompts/question-labels.test.ts)
- [packages/ui/src/session/prompts/question-labels.ts](packages/ui/src/session/prompts/question-labels.ts)

</details>



## Purpose and scope

This page documents the web app’s billing surfaces, marketing navigation and page content, blog Markdown ingestion, and public-content SEO metadata. The focus is on the supplied implementations in `apps/web` and their direct data flow. [apps/web/src/features/billing/global-upgrade-modal.tsx:70-143](); [apps/web/src/features/accounts/settings/billing-tab.tsx:61-105](); [apps/web/src/lib/seo/public-content.ts:10-47](); [apps/web/src/lib/blog-posts.ts:10-16]()

Sources: [apps/web/src/features/billing/global-upgrade-modal.tsx:70-143](); [apps/web/src/features/accounts/settings/billing-tab.tsx:61-105](); [apps/web/src/lib/seo/public-content.ts:10-47](); [apps/web/src/lib/blog-posts.ts:10-16]()

## Billing UI

Billing UI has two main surfaces represented in the supplied code: the global `UpgradePlansModal` and the account `BillingTab`. The modal selects a presentation based on billing state and subscription status; the tab loads state for the selected billing account and exposes plan and subscription-management actions. [apps/web/src/features/billing/global-upgrade-modal.tsx:87-143](); [apps/web/src/features/accounts/settings/billing-tab.tsx:61-105]()

Sources: [apps/web/src/features/billing/global-upgrade-modal.tsx:87-143](); [apps/web/src/features/accounts/settings/billing-tab.tsx:61-105]()

### Upgrade modal layout and data flow

`UpgradePlansModalProps` accepts the open state, account state, optional billing state, subscription indication, loading indication, and an optional reason from the caller. The component prefers a supplied `billingState`; otherwise it calls `resolveBillingState(accountState)`. It determines subscription status with the explicit `hasSubscription` value when supplied, falling back to `accountHasLiveSubscription(accountState)`. [apps/web/src/features/billing/global-upgrade-modal.tsx:70-85](); [apps/web/src/features/billing/global-upgrade-modal.tsx:108-131]()

`billingModalLayout` returns one of three layouts: `topup-first` when top-up is needed, `plan-first` for a subscriber without that condition, and `plans` otherwise. Top-up need is derived from `billingModalNeedsTopUp(accountState, resolvedState)` or the `insufficient_credits` reason. A non-`plans` result renders `CreditTopUpModal`; the `plans` result continues to the plan-selection modal. [apps/web/src/features/billing/global-upgrade-modal.tsx:87-106](); [apps/web/src/features/billing/global-upgrade-modal.tsx:122-143]()

The plan-selection branch obtains plan data from `useUpgradePlans()` and sales behavior from `useTalkToSales(useBillingAccountId())`. It derives billing-management permission using `canManageBilling(accountState)` and passes an owner-required state to the plan cards. [apps/web/src/features/billing/global-upgrade-modal.tsx:117-120](); [apps/web/src/features/billing/global-upgrade-modal.tsx:146-172]()

**Upgrade modal decision flow**

```mermaid
flowchart TD
    A["UpgradePlansModal props"] --> B["billingState supplied?"]
    B -->|"yes"| C["Use supplied BillingState"]
    B -->|"no"| D["resolveBillingState(accountState)"]
    C --> E["billingModalNeedsTopUp or insufficient_credits"]
    D --> E
    E --> F["billingModalLayout"]
    F -->|"topup-first"| G["CreditTopUpModal leadWithTopUp=true"]
    F -->|"plan-first"| H["CreditTopUpModal leadWithTopUp=false"]
    F -->|"plans"| I["useUpgradePlans"]
    I --> J["UpgradePlanCard list"]
    J --> K["canManageBilling(accountState)"]
```

Sources: [apps/web/src/features/billing/global-upgrade-modal.tsx:87-106](); [apps/web/src/features/billing/global-upgrade-modal.tsx:108-172]()

### Account billing tab

`BillingTab` takes `returnUrl`, `isActive`, and optional `showWallet` (defaulting to `true`). It reads the active billing account through `useBillingAccountId()`, then requests account details and billing state for that account. Billing state loading is enabled only when an authenticated session exists and auth is no longer loading. [apps/web/src/features/accounts/settings/billing-tab.tsx:61-88]()

The tab creates mutations for Stripe portal sessions, subscription cancellation, and reactivation. When the pane becomes active, it invalidates account state if a session is available and authentication has completed. `handleManageSubscription` creates a portal session with `return_url`. Loading renders skeletons; a subscription query error renders a destructive alert. [apps/web/src/features/accounts/settings/billing-tab.tsx:89-125]()

Wallet visibility depends on both the caller’s `showWallet` choice and the subscription’s `can_purchase_credits` value. The component also checks `accountHasLiveSubscription(accountState)` rather than relying only on a subscription identifier, because a retained identifier does not establish that a subscription is active. [apps/web/src/features/accounts/settings/billing-tab.tsx:128-147]()

The accompanying tests exercise the plan-pane behavior: Free plan details and the tier selector, billing-management restrictions, billing-disabled behavior, membership loading and errors, Enterprise-row states, and the absence of a trial line. These are test assertions about the rendered `BillingTab`, not a complete specification of every billing state. [apps/web/src/features/accounts/settings/billing-tab.test.tsx:60-79](); [apps/web/src/features/accounts/settings/billing-tab.test.tsx:83-167]()

**Billing tab data and action flow**

```mermaid
flowchart LR
    A["useBillingAccountId"] --> B["useAccountDetail"]
    A --> C["useAccountState"]
    D["useAuth session and authLoading"] --> C
    C --> E["accountState"]
    E --> F["subscription.can_purchase_credits"]
    E --> G["accountHasLiveSubscription"]
    H["showWallet"] --> I["wallet presentation decision"]
    F --> I
    G --> I
    C --> J["Loading skeleton or error alert"]
    K["Manage subscription"] --> L["useCreatePortalSession"]
    L --> M["return_url"]
    N["BillingTab becomes active"] --> O["invalidateAccountState"]
```

Sources: [apps/web/src/features/accounts/settings/billing-tab.tsx:61-105](); [apps/web/src/features/accounts/settings/billing-tab.tsx:108-147]()

## Marketing navigation and page surfaces

`siteConfig` centralizes a site URL, navigation entries, a hero description, and footer-link records. Its navigation includes Product and Company menu entries, plus direct Pricing and Docs links. `productMenu` and `companyMenu` provide menu columns and links; the product menu includes Self-hosted, Security, and Enterprise, while the company menu includes About, Careers, and Blog. [apps/web/src/lib/site-config.ts:36-96]()

The client-side `Navbar` uses `MEGA_MENUS` and `MegaMenuPanel`, translations, authentication state, and configuration helpers. It also declares Pricing as a plain navigation link and filters menu links according to `NEXT_PUBLIC_USE_CASES_ENABLED` and `showsMarketingLink`. The supplied excerpt establishes these inputs and filtering behavior; it does not include the full rendering or event-handling implementation. [apps/web/src/components/home/navbar.tsx:1-16](); [apps/web/src/components/home/navbar.tsx:69-75](); [apps/web/src/components/home/navbar.tsx:143-154]()

`Footer` localizes `FOOTER_SECTIONS`, renders a CTA section and navigation groups, and filters links using the use-cases feature flag and `showsMarketingLink`. Internal links can be prefixed by `linkOrigin`; external links open in a new tab with `noopener noreferrer`. The footer’s optional `themeToggle` and `cta` props affect those respective elements. [apps/web/src/components/home/footer.tsx:24-71](); [apps/web/src/components/home/footer.tsx:73-100](); [apps/web/src/components/home/footer.tsx:101-159]()

**Marketing navigation: configuration to rendered surfaces**

```mermaid
flowchart TD
    A["siteConfig.nav.links"] --> B["Product and Company menu records"]
    A --> C["Pricing and Docs direct links"]
    D["Navbar"] --> E["MEGA_MENUS"]
    E --> F["localizeUiCatalog"]
    F --> G["USE_CASES_ENABLED filter"]
    F --> H["showsMarketingLink filter"]
    G --> I["Navbar menu links"]
    H --> I
    J["FOOTER_SECTIONS"] --> K["Footer localizeUiCatalog"]
    K --> L["Use-cases and marketing-link filters"]
    L --> M["FooterLink"]
    N["linkOrigin"] --> M
    O["siteConfig.footerLinks"] --> P["Site configuration footer destinations"]
```

Sources: [apps/web/src/lib/site-config.ts:36-96](); [apps/web/src/components/home/navbar.tsx:143-154](); [apps/web/src/components/home/footer.tsx:24-71](); [apps/web/src/components/home/footer.tsx:93-100](); [apps/web/src/components/home/footer.tsx:133-148]()

### Marketing copy and interactive hero surfaces

`features/marketing/landing/content.ts` holds plain-English landing-page content in typed objects such as `hero`, `heroEyebrow`, `cta`, and `trust`. Its comments describe keeping copy in this module while it is being iterated, then wiring translation keys after the copy is settled. The module also documents accuracy constraints for security and compliance claims. [apps/web/src/features/marketing/landing/content.ts:5-14](); [apps/web/src/features/marketing/landing/content.ts:16-55](); [apps/web/src/features/marketing/landing/content.ts:57-112]()

`hero-surfaces.tsx` defines the surface identifiers and order used by its marketing presentation: web, CLI, Slack, Teams, email, mobile, and SDK. Its chat demonstration uses localized prompt and reply content through `useChatAsks()`, while `ChatSurface` selects a Slack or Teams icon and tracks the active ask in component state. [apps/web/src/features/marketing/hero-surfaces.tsx:27-45](); [apps/web/src/features/marketing/hero-surfaces.tsx:102-155](); [apps/web/src/features/marketing/hero-surfaces.tsx:158-164]()

Sources: [apps/web/src/features/marketing/landing/content.ts:5-14](); [apps/web/src/features/marketing/landing/content.ts:16-55](); [apps/web/src/features/marketing/landing/content.ts:57-112](); [apps/web/src/features/marketing/hero-surfaces.tsx:27-45](); [apps/web/src/features/marketing/hero-surfaces.tsx:102-164]()

## Blog and docs content

### Blog Markdown ingestion

`blog-posts.ts` is server-only. Its documented content format is Markdown in `content/posts/<slug>.md`, with YAML frontmatter and GitHub-flavored Markdown body content. The parser recognizes frontmatter, parses it as YAML, separates the body, and creates a `BlogPostEntry` with metadata such as title, description, date, author, tags, cover, and lead media. When no reading time is supplied, it estimates one using the lead and body word count at 230 words per minute, with a minimum of one minute. [apps/web/src/lib/blog-posts.ts:1-16](); [apps/web/src/lib/blog-posts.ts:17-50](); [apps/web/src/lib/blog-posts.ts:52-79]()

`loadPosts()` reads `.md` files from `content/posts`, parses each file, and caches the resulting entries for the process lifetime. `getAllPosts()` excludes draft entries in production, converts entries to the `Post` shape, and sorts newest first. `getPostEntry(slug)` retrieves a full entry, including its Markdown body. [apps/web/src/lib/blog-posts.ts:81-89](); [apps/web/src/lib/blog-posts.ts:91-123]()

**Blog content flow**

```mermaid
flowchart LR
    A["content/posts/<slug>.md"] --> B["loadPosts"]
    B --> C["parsePost"]
    C --> D["BlogPostEntry"]
    D --> E["getAllPosts"]
    E --> F["production draft filter"]
    F --> G["toPost"]
    G --> H["date descending sort"]
    D --> I["getPostEntry(slug)"]
```

Sources: [apps/web/src/lib/blog-posts.ts:10-16](); [apps/web/src/lib/blog-posts.ts:52-79](); [apps/web/src/lib/blog-posts.ts:81-123]()

### Docs pages and developer guide content

The supplied `content/docs/developers.mdx` begins with frontmatter containing its title and description, then describes the developer documentation scope: CLI and Git workflow, `kortix.yaml`, REST API, Apps, self-hosting, and the TypeScript SDK. Its quickstart organizes paths by whether the reader is starting from nothing, using an existing repository, or joining a teammate’s workspace. [apps/web/content/docs/developers.mdx:1-18]()

The guide explains a flow from creating or obtaining a workspace through running a session and reviewing or merging a change request. It also documents that workspace and project naming remains compatible across the API and CLI, including the relationship between `workspace_id` and older `project_id` naming. [apps/web/content/docs/developers.mdx:20-27]()

Sources: [apps/web/content/docs/developers.mdx:1-18](); [apps/web/content/docs/developers.mdx:20-27]()

## SEO and public content metadata

### Public-content records

`public-content.ts` defines `PublicContentKind` as `marketing`, `docs`, or `use-case`, and gives each `PublicContentRecord` a kind, slug, title, optional description, HTML path, optional Markdown path, and optional modification timestamp. The shown `MARKETING_RECORDS` entries associate slugs and metadata with routes such as `/`, `/contact`, `/developers`, `/enterprise`, and `/pricing`; some records also provide Markdown paths. [apps/web/src/lib/seo/public-content.ts:10-22](); [apps/web/src/lib/seo/public-content.ts:50-65](); [apps/web/src/lib/seo/public-content.ts:91-145]()

The module loads `content-timestamps.json` from `src/lib/seo/` relative to the web app’s working directory. It caches the parsed object and tolerates a missing or invalid file by returning an empty record. The comments describe the manifest as build-time generated from the most recent Git commit for content without explicit date frontmatter. [apps/web/src/lib/seo/public-content.ts:24-48]()

The timestamp JSON maps keys such as `marketing:index`, `marketing:pricing`, `docs:developers`, and `docs:guide` to ISO timestamps. [apps/web/src/lib/seo/content-timestamps.json:1-34]()

The shown SEO module comments also state that the blog is handled separately: it is not listed in the public-content records, and its sitemap, `llms.txt`, and Markdown twins are described as belonging to the separate marketing app and being exposed through a rewrite. [apps/web/src/lib/seo/public-content.ts:7-10]()

**Public content and timestamp flow**

```mermaid
flowchart TD
    A["MARKETING_RECORDS"] --> C["PublicContentRecord"]
    B["docs and use-case records"] --> C
    D["content-timestamps.json"] --> E["loadContentTimestamps"]
    E --> F["cached timestamp map"]
    F --> G["marketing:<slug> or docs:<slug> key"]
    G --> C
    C --> H["htmlPath"]
    C --> I["optional markdownPath"]
    C --> J["optional lastModified"]
```

Sources: [apps/web/src/lib/seo/public-content.ts:10-22](); [apps/web/src/lib/seo/public-content.ts:24-48](); [apps/web/src/lib/seo/public-content.ts:50-65](); [apps/web/src/lib/seo/content-timestamps.json:1-34]()

### SEO timestamp maintenance

The public-content module documents a maintenance requirement for product-page records: adding a record requires a matching slug entry in `MARKETING_SOURCES` in `apps/web/scripts/build-content-timestamps.mjs`, otherwise the record will lack `lastModified` and the public-content test will fail. The implementation of that script and test is not included in the supplied file contents. [apps/web/src/lib/seo/public-content.ts:146-151]()

Sources: [apps/web/src/lib/seo/public-content.ts:146-151]()

---

# Page: Browser Error Noise & Client Telemetry

# Browser Error Noise & Client Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/[locale]/(public)/share/session/[token]/page.tsx](apps/web/src/app/[locale]/(public)/share/session/[token]/page.tsx)
- [apps/web/src/app/[locale]/(public)/share/session/[token]/start-session.test.tsx](apps/web/src/app/[locale]/(public)/share/session/[token]/start-session.test.tsx)
- [apps/web/src/hooks/marketplace.ts](apps/web/src/hooks/marketplace.ts)
- [apps/web/src/lib/agent-discovery.test.ts](apps/web/src/lib/agent-discovery.test.ts)
- [apps/web/src/lib/agent-discovery.ts](apps/web/src/lib/agent-discovery.ts)
- [apps/web/src/lib/analytics/gtm.test.ts](apps/web/src/lib/analytics/gtm.test.ts)
- [apps/web/src/lib/analytics/posthog-config.ts](apps/web/src/lib/analytics/posthog-config.ts)
- [apps/web/src/lib/analytics/url-policy.ts](apps/web/src/lib/analytics/url-policy.ts)
- [apps/web/src/lib/auth-token.test.ts](apps/web/src/lib/auth-token.test.ts)
- [apps/web/src/lib/auth-token.ts](apps/web/src/lib/auth-token.ts)
- [apps/web/src/lib/browser-error-noise.test.mts](apps/web/src/lib/browser-error-noise.test.mts)
- [apps/web/src/lib/browser-noise/golden-verdicts.json](apps/web/src/lib/browser-noise/golden-verdicts.json)
- [apps/web/src/lib/marketplace-client.ts](apps/web/src/lib/marketplace-client.ts)
- [packages/ui/src/internal/lib/browser-error-noise.ts](packages/ui/src/internal/lib/browser-error-noise.ts)
- [packages/ui/src/internal/lib/browser-noise/csp-eval.test.ts](packages/ui/src/internal/lib/browser-noise/csp-eval.test.ts)
- [packages/ui/src/internal/lib/browser-noise/google-jsloader.test.ts](packages/ui/src/internal/lib/browser-noise/google-jsloader.test.ts)
- [packages/ui/src/internal/lib/browser-noise/host-browser-bridge.test.ts](packages/ui/src/internal/lib/browser-noise/host-browser-bridge.test.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts](packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/old-browsers.ts](packages/ui/src/internal/lib/browser-noise/rules/old-browsers.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/rejections.ts](packages/ui/src/internal/lib/browser-noise/rules/rejections.ts)
- [packages/ui/src/internal/lib/browser-noise/rules/webview.ts](packages/ui/src/internal/lib/browser-noise/rules/webview.ts)
- [packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts](packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts)

</details>



## Purpose and Scope
This page details the implementation of client-side error filtering, noise suppression rules, golden verdicts, analytics configuration (PostHog and URL sanitization), and Supabase auth token management with epoch-based deduplication within the Kortix CompanyOS web frontend (`apps/web` and `@packages/ui`).

---

## 1. Browser Error Noise Architecture & Suppression Rules

Client-side error tracking surfaces a high volume of unactionable third-party noise, extension errors, browser-specific quirk rejections, and benign runtime states. Kortix CompanyOS centralizes error filtering into two primary evaluation gates: `shouldIgnoreBrowserRuntimeNoise` (for `window.onerror`, `unhandledrejection`, and local boundaries) and `shouldIgnoreSentryBrowserNoise` (for Sentry `beforeSend` client/server/edge configurations).

These functions consult a shared array of rule modules defined in `packages/ui/src/internal/lib/browser-noise/rules/*` and orchestrated via `packages/ui/src/internal/lib/browser-error-noise.ts` [packages/ui/src/internal/lib/browser-error-noise.ts:17-30](). Each rule evaluates evidence against specific patterns, ensuring that genuine application errors—such as React hydration failures (#425) or undefined variable reads—continue to page error tracking.

```mermaid
graph TD
    subgraph "Error Sources"
        A["window.onerror"]
        B["unhandledrejection"]
        C["Sentry beforeSend"]
    end

    subgraph "Evaluation Gates"
        D["shouldIgnoreBrowserRuntimeNoise<br/>packages/ui/src/internal/lib/browser-error-noise.ts:138"]
        E["shouldIgnoreSentryBrowserNoise<br/>packages/ui/src/internal/lib/browser-error-noise.ts:143"]
    end

    subgraph "Rule Engine & Families"
        F["NOISE_RULES<br/>packages/ui/src/internal/lib/browser-error-noise.ts:119"]
        G["MESSAGE_RULES & STORAGE_RULES"]
        H["INJECTED_SCRIPT_RULES<br/>OneTrust / Vector Pixel"]
        I["REACT_RULES & REJECTION_RULES"]
    end

    A --> D
    B --> D
    C --> E
    D --> F
    E --> F
    F --> G
    F --> H
    F --> I

    classDef default stroke:#000,fill:#fff;
```
*Sources: `packages/ui/src/internal/lib/browser-error-noise.ts:17-150`*

For instance, third-party cookie consent SDKs like OneTrust inject bootstrap stubs (`otSDKStub.js`) that may encounter empty bodies or truncated responses on older browsers, triggering unhandled JSON parse exceptions. The noise suppressor requires both the exact error message and the presence of the OneTrust frame while maintaining a negative guard to preserve first-party parsing errors [packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts:108-120]().

Sources: `packages/ui/src/internal/lib/browser-error-noise.ts:1-150`, `packages/ui/src/internal/lib/browser-noise/rules/injected-scripts.ts:1-120`, `apps/web/src/lib/browser-error-noise.test.mts:1-86`

---

## 2. Golden Verdicts & Test Infrastructure

To prevent regressions in noise filtering, Kortix maintains a dataset of golden verdicts [apps/web/src/lib/browser-noise/golden-verdicts.json:1-41]() and test suites that validate individual rules against known production exceptions.

```mermaid
graph TD
    subgraph "Test Execution Space"
        J["browser-error-noise.test.mts<br/>apps/web/src/lib/browser-error-noise.test.mts:1"]
        K["vector-pixel.test.ts<br/>packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1"]
    end

    subgraph "Verification Assets"
        L["golden-verdicts.json<br/>apps/web/src/lib/browser-noise/golden-verdicts.json:1"]
    end

    subgraph "Evaluation Assertions"
        M["shouldIgnoreSentryBrowserNoise()"]
        N["isTrackingPixelResponseJsonNoise()"]
    end

    J --> M
    K --> N
    L -.- J
    L -.- K

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/browser-error-noise.test.mts:1-115`, `apps/web/src/lib/browser-noise/golden-verdicts.json:1-41`, `packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1-76`*

Test assertions verify that Safari runtime messaging noise (`Invalid call to runtime.sendMessage(). Tab not found.`) or tracking pixel `Response.json()` rejections are successfully suppressed, whereas de-minified first-party bundle exceptions bypass the filter [apps/web/src/lib/browser-error-noise.test.mts:68-115](), [packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:47-76]().

Sources: `apps/web/src/lib/browser-error-noise.test.mts:1-115`, `apps/web/src/lib/browser-noise/golden-verdicts.json:1-41`, `packages/ui/src/internal/lib/browser-noise/vector-pixel.test.ts:1-76`

---

## 3. Client Telemetry & Analytics Configuration (PostHog & Sanitization)

Client analytics inside `apps/web` are governed by strict host boundaries, consent checks, and URL scrubbing policies to prevent customer data leakage [apps/web/src/lib/analytics/posthog-config.ts:1-18]() [apps/web/src/lib/analytics/posthog-config.ts:103-106]().

```mermaid
graph TD
    subgraph "Telemetry Pipeline"
        O["Browser Navigation / Event"] --> P["posthogProjectForHost()<br/>apps/web/src/lib/analytics/posthog-config.ts:58"]
        P --> Q{"Is Production Host?"}
        Q -->|Yes| R["Use POSTHOG_PROJECT_KEY"]
        Q -->|No/Local| S{"Local Key Provided?"}
        S -->|Yes| T["Use Local Key"]
        S -->|No| U["Drop Telemetry Event"]
        
        R --> V["readAnalyticsConsent()<br/>apps/web/src/lib/analytics/posthog-config.ts:80"]
        T --> V
        
        V --> W{"CookieYes Consent Granted?"}
        W -->|Yes| X["sanitizeUrl()<br/>apps/web/src/lib/analytics/posthog-config.ts:205"]
        W -->|No| Y["Keep IDs In Memory Only"]
        
        X --> Z["routeTemplate()<br/>apps/web/src/lib/analytics/posthog-config.ts:188"]
        Z --> AA["Dispatch to /ingest"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/analytics/posthog-config.ts:58-205`*

### Key Telemetry Functions
* `posthogProjectForHost(hostname, localKey)`: Validates hostnames against production targets (`kortix.com`) or verifies local keys starting with `phc_` [apps/web/src/lib/analytics/posthog-config.ts:58-69]().
* `readAnalyticsConsent(cookieHeader)`: Parses CookieYes consent structures to verify if analytics cookies are granted or denied [apps/web/src/lib/analytics/posthog-config.ts:80-101]().
* `routeTemplate(pathname)`: Replaces dynamic identifiers, slugs, and file names with `:id` on private routes to ensure user data is abstracted [apps/web/src/lib/analytics/posthog-config.ts:188-198]().

Sources: `apps/web/src/lib/analytics/posthog-config.ts:1-214`

---

## 4. Auth Tokens in Browser, Deduplication & Epoch Safety

Client components interacting with sandboxes and APIs retrieve Supabase JWTs via `getSupabaseAccessToken()` [apps/web/src/lib/auth-token.ts:81-141](). To prevent redundant parallel network roundtrips during initial hydration, the module provides in-flight promise deduplication combined with `authEpoch` generation tracking [apps/web/src/lib/auth-token.ts:39-60]().

```mermaid
graph TD
    subgraph "Auth Request Flow"
        AB["getSupabaseAccessToken()<br/>apps/web/src/lib/auth-token.ts:81"] --> AC{"Bootstrap Token Set?"}
        AC -->|Yes| AD["Return bootstrapToken"]
        AC -->|No| AE{"Token Within TTL (30s)?"}
        AE -->|Yes| AF["Return cachedToken"]
        AE -->|No| AG{"Inflight Fetch Active?"}
        
        AG -->|Yes| AH["Piggyback on inflight Promise<br/>Share inflightEpoch"]
        AG -->|No| AI["Capture inflightEpoch = authEpoch<br/>Start fetchTokenImpl()"]
        
        AI --> AJ["Await pending fetch"]
        AH --> AJ
        
        AJ --> AK{"authEpoch === epochAtStart?"}
        AK -->|No| AL["Discard Stale Result<br/>Verify sign-out / clear fences"]
        AK -->|Yes| AM["Cache Token & Commit"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `apps/web/src/lib/auth-token.ts:81-141`*

### Epoch Invalidation Safety
When an authoritative write occurs (such as sign-out, token refresh, or a 401 recovery via `setCachedAuthToken(null)`), `authEpoch` increments [apps/web/src/lib/auth-token.ts:39-50](). If an in-flight token fetch resolves after an invalidation event, its result is discarded rather than overwriting the new identity state [apps/web/src/lib/auth-token.test.ts:99-123]().

Sources: `apps/web/src/lib/auth-token.ts:1-158`, `apps/web/src/lib/auth-token.test.ts:1-160`

---

# Page: Mobile App (apps/mobile)

# Mobile App (apps/mobile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mobile-ota.yml](.github/workflows/mobile-ota.yml)
- [apps/api/src/notifications/inbox-read.ts](apps/api/src/notifications/inbox-read.ts)
- [apps/api/src/projects/lib/project-read-view.ts](apps/api/src/projects/lib/project-read-view.ts)
- [apps/api/src/projects/lib/session-branch-labels.ts](apps/api/src/projects/lib/session-branch-labels.ts)
- [apps/mobile/.gitignore](apps/mobile/.gitignore)
- [apps/mobile/AGENTS.md](apps/mobile/AGENTS.md)
- [apps/mobile/BUILD_GUIDE.md](apps/mobile/BUILD_GUIDE.md)
- [apps/mobile/android/app/build.gradle](apps/mobile/android/app/build.gradle)
- [apps/mobile/android/app/src/main/res/values/strings.xml](apps/mobile/android/app/src/main/res/values/strings.xml)
- [apps/mobile/app.json](apps/mobile/app.json)
- [apps/mobile/app/(settings)/_layout.tsx](apps/mobile/app/(settings)/_layout.tsx)
- [apps/mobile/app/(settings)/instances.tsx](apps/mobile/app/(settings)/instances.tsx)
- [apps/mobile/app/(settings)/notifications.tsx](apps/mobile/app/(settings)/notifications.tsx)
- [apps/mobile/app/(settings)/sounds.tsx](apps/mobile/app/(settings)/sounds.tsx)
- [apps/mobile/app/+native-intent.ts](apps/mobile/app/+native-intent.ts)
- [apps/mobile/app/_layout.tsx](apps/mobile/app/_layout.tsx)
- [apps/mobile/app/accounts/[id].tsx](apps/mobile/app/accounts/[id].tsx)
- [apps/mobile/app/auth/index.tsx](apps/mobile/app/auth/index.tsx)
- [apps/mobile/app/index.tsx](apps/mobile/app/index.tsx)
- [apps/mobile/app/plans.tsx](apps/mobile/app/plans.tsx)
- [apps/mobile/components/accounts/account-shared.tsx](apps/mobile/components/accounts/account-shared.tsx)
- [apps/mobile/components/files/FilePreviewRenderers.tsx](apps/mobile/components/files/FilePreviewRenderers.tsx)
- [apps/mobile/components/files/FileViewer.tsx](apps/mobile/components/files/FileViewer.tsx)
- [apps/mobile/components/kortix/dictation-waveform.tsx](apps/mobile/components/kortix/dictation-waveform.tsx)
- [apps/mobile/components/kortix/native-sheet.test.tsx](apps/mobile/components/kortix/native-sheet.test.tsx)
- [apps/mobile/components/kortix/native-sheet.tsx](apps/mobile/components/kortix/native-sheet.tsx)
- [apps/mobile/components/kortix/sheet.tsx](apps/mobile/components/kortix/sheet.tsx)
- [apps/mobile/components/pages/FilesNavPage.tsx](apps/mobile/components/pages/FilesNavPage.tsx)
- [apps/mobile/components/pages/MembersNavPage.tsx](apps/mobile/components/pages/MembersNavPage.tsx)
- [apps/mobile/components/pages/ProjectDetailPage.tsx](apps/mobile/components/pages/ProjectDetailPage.tsx)
- [apps/mobile/components/pages/SecretsNavPage.tsx](apps/mobile/components/pages/SecretsNavPage.tsx)
- [apps/mobile/components/pages/SettingsNavPage.tsx](apps/mobile/components/pages/SettingsNavPage.tsx)
- [apps/mobile/components/pages/TriggerPromptField.tsx](apps/mobile/components/pages/TriggerPromptField.tsx)
- [apps/mobile/components/pages/trigger-prompt-field.test.tsx](apps/mobile/components/pages/trigger-prompt-field.test.tsx)
- [apps/mobile/components/session/DrawerPeekCard.tsx](apps/mobile/components/session/DrawerPeekCard.tsx)
- [apps/mobile/components/session/PickerSheet.tsx](apps/mobile/components/session/PickerSheet.tsx)
- [apps/mobile/components/session/ProjectLeftDrawer.tsx](apps/mobile/components/session/ProjectLeftDrawer.tsx)
- [apps/mobile/components/session/ProjectRoutes.tsx](apps/mobile/components/session/ProjectRoutes.tsx)
- [apps/mobile/components/session/ProjectScreen.tsx](apps/mobile/components/session/ProjectScreen.tsx)
- [apps/mobile/components/session/ProjectSessionsPage.tsx](apps/mobile/components/session/ProjectSessionsPage.tsx)
- [apps/mobile/components/session/QuestionPrompt.test.tsx](apps/mobile/components/session/QuestionPrompt.test.tsx)
- [apps/mobile/components/session/QuestionPrompt.tsx](apps/mobile/components/session/QuestionPrompt.tsx)
- [apps/mobile/components/session/SessionChatInput.tsx](apps/mobile/components/session/SessionChatInput.tsx)
- [apps/mobile/components/session/SessionConnecting.tsx](apps/mobile/components/session/SessionConnecting.tsx)
- [apps/mobile/components/session/SessionPage.tsx](apps/mobile/components/session/SessionPage.tsx)
- [apps/mobile/components/session/SessionTurn.tsx](apps/mobile/components/session/SessionTurn.tsx)
- [apps/mobile/components/session/drawer-render.test.tsx](apps/mobile/components/session/drawer-render.test.tsx)
- [apps/mobile/components/session/project-routes-swap.test.tsx](apps/mobile/components/session/project-routes-swap.test.tsx)
- [apps/mobile/components/session/session-chat-input-renders.test.tsx](apps/mobile/components/session/session-chat-input-renders.test.tsx)
- [apps/mobile/components/session/sessions-list.test.tsx](apps/mobile/components/session/sessions-list.test.tsx)
- [apps/mobile/components/session/turn/work-row.tsx](apps/mobile/components/session/turn/work-row.tsx)
- [apps/mobile/components/session/use-mention-file-search.ts](apps/mobile/components/session/use-mention-file-search.ts)
- [apps/mobile/components/session/useMentions.ts](apps/mobile/components/session/useMentions.ts)
- [apps/mobile/components/session/useSkillMentions.ts](apps/mobile/components/session/useSkillMentions.ts)
- [apps/mobile/components/settings/BillingPage.tsx](apps/mobile/components/settings/BillingPage.tsx)
- [apps/mobile/components/settings/PlanPage.tsx](apps/mobile/components/settings/PlanPage.tsx)
- [apps/mobile/contexts/AuthContext.tsx](apps/mobile/contexts/AuthContext.tsx)
- [apps/mobile/contexts/BillingContext.tsx](apps/mobile/contexts/BillingContext.tsx)
- [apps/mobile/contexts/SandboxContext.tsx](apps/mobile/contexts/SandboxContext.tsx)
- [apps/mobile/design.md](apps/mobile/design.md)
- [apps/mobile/eas.json](apps/mobile/eas.json)
- [apps/mobile/hooks/useAuth.ts](apps/mobile/hooks/useAuth.ts)
- [apps/mobile/hooks/useDictation.ts](apps/mobile/hooks/useDictation.ts)
- [apps/mobile/hooks/useSandboxUpdate.ts](apps/mobile/hooks/useSandboxUpdate.ts)
- [apps/mobile/ios/Kortix.xcodeproj/project.pbxproj](apps/mobile/ios/Kortix.xcodeproj/project.pbxproj)
- [apps/mobile/ios/Kortix/Info.plist](apps/mobile/ios/Kortix/Info.plist)
- [apps/mobile/ios/Kortix/Supporting/Expo.plist](apps/mobile/ios/Kortix/Supporting/Expo.plist)
- [apps/mobile/ios/Podfile](apps/mobile/ios/Podfile)
- [apps/mobile/ios/Podfile.lock](apps/mobile/ios/Podfile.lock)
- [apps/mobile/lib/accounts/accounts-client.ts](apps/mobile/lib/accounts/accounts-client.ts)
- [apps/mobile/lib/accounts/hooks.ts](apps/mobile/lib/accounts/hooks.ts)
- [apps/mobile/lib/billing/api.ts](apps/mobile/lib/billing/api.ts)
- [apps/mobile/lib/billing/hooks.ts](apps/mobile/lib/billing/hooks.ts)
- [apps/mobile/lib/billing/index.ts](apps/mobile/lib/billing/index.ts)
- [apps/mobile/lib/billing/revenuecat.ts](apps/mobile/lib/billing/revenuecat.ts)
- [apps/mobile/lib/deployment/deployment.ts](apps/mobile/lib/deployment/deployment.ts)
- [apps/mobile/lib/effects/heatmap-bake.ts](apps/mobile/lib/effects/heatmap-bake.ts)
- [apps/mobile/lib/effects/liquid-metal-bake.ts](apps/mobile/lib/effects/liquid-metal-bake.ts)
- [apps/mobile/lib/files/hooks.ts](apps/mobile/lib/files/hooks.ts)
- [apps/mobile/lib/haptics.ts](apps/mobile/lib/haptics.ts)
- [apps/mobile/lib/invites/hooks.ts](apps/mobile/lib/invites/hooks.ts)
- [apps/mobile/lib/invites/invite-landing.test.ts](apps/mobile/lib/invites/invite-landing.test.ts)
- [apps/mobile/lib/invites/invite-landing.ts](apps/mobile/lib/invites/invite-landing.ts)
- [apps/mobile/lib/kortix/use-kortix-projects.ts](apps/mobile/lib/kortix/use-kortix-projects.ts)
- [apps/mobile/lib/platform/client.ts](apps/mobile/lib/platform/client.ts)
- [apps/mobile/lib/platform/hooks.ts](apps/mobile/lib/platform/hooks.ts)
- [apps/mobile/lib/projects/hooks.ts](apps/mobile/lib/projects/hooks.ts)
- [apps/mobile/lib/projects/projects-client.ts](apps/mobile/lib/projects/projects-client.ts)
- [apps/mobile/lib/projects/version-label.test.ts](apps/mobile/lib/projects/version-label.test.ts)
- [apps/mobile/lib/projects/version-label.ts](apps/mobile/lib/projects/version-label.ts)
- [apps/mobile/lib/session/mentions.test.ts](apps/mobile/lib/session/mentions.test.ts)
- [apps/mobile/lib/session/mentions.ts](apps/mobile/lib/session/mentions.ts)
- [apps/mobile/lib/session/participants.test.ts](apps/mobile/lib/session/participants.test.ts)
- [apps/mobile/lib/session/participants.ts](apps/mobile/lib/session/participants.ts)
- [apps/mobile/lib/session/project-stack.test.ts](apps/mobile/lib/session/project-stack.test.ts)
- [apps/mobile/lib/session/project-stack.ts](apps/mobile/lib/session/project-stack.ts)
- [apps/mobile/lib/session/session-pages.test.ts](apps/mobile/lib/session/session-pages.test.ts)
- [apps/mobile/lib/session/session-pages.ts](apps/mobile/lib/session/session-pages.ts)
- [apps/mobile/lib/session/session-tree.test.ts](apps/mobile/lib/session/session-tree.test.ts)
- [apps/mobile/lib/session/session-tree.ts](apps/mobile/lib/session/session-tree.ts)
- [apps/mobile/lib/session/turn-body.test.ts](apps/mobile/lib/session/turn-body.test.ts)
- [apps/mobile/lib/session/turn-body.ts](apps/mobile/lib/session/turn-body.ts)
- [apps/mobile/lib/ui/drawer-layout.test.ts](apps/mobile/lib/ui/drawer-layout.test.ts)
- [apps/mobile/lib/ui/drawer-layout.ts](apps/mobile/lib/ui/drawer-layout.ts)
- [apps/mobile/lib/ui/idle-preload.test.ts](apps/mobile/lib/ui/idle-preload.test.ts)
- [apps/mobile/lib/ui/idle-preload.ts](apps/mobile/lib/ui/idle-preload.ts)
- [apps/mobile/lib/ui/native-sheet.test.ts](apps/mobile/lib/ui/native-sheet.test.ts)
- [apps/mobile/lib/ui/native-sheet.ts](apps/mobile/lib/ui/native-sheet.ts)
- [apps/mobile/lib/utils/live-markdown-config.ts](apps/mobile/lib/utils/live-markdown-config.ts)
- [apps/mobile/lib/utils/open-link.ts](apps/mobile/lib/utils/open-link.ts)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/set-version.mjs](apps/mobile/scripts/set-version.mjs)
- [apps/mobile/scripts/set-version.test.ts](apps/mobile/scripts/set-version.test.ts)
- [apps/mobile/stores/instance-progress.ts](apps/mobile/stores/instance-progress.ts)
- [apps/mobile/stores/tab-screenshot-store.ts](apps/mobile/stores/tab-screenshot-store.ts)
- [apps/mobile/stores/tab-store.ts](apps/mobile/stores/tab-store.ts)
- [apps/web/src/features/workspace/settings/tabs/sessions-tab.test.tsx](apps/web/src/features/workspace/settings/tabs/sessions-tab.test.tsx)
- [apps/web/src/features/workspace/settings/tabs/sessions-tab.tsx](apps/web/src/features/workspace/settings/tabs/sessions-tab.tsx)
- [packages/sdk/src/core/rest/projects-client/git-history.test.ts](packages/sdk/src/core/rest/projects-client/git-history.test.ts)
- [packages/sdk/src/core/rest/projects-client/git-history.ts](packages/sdk/src/core/rest/projects-client/git-history.ts)
- [packages/ui/src/session/participants/session-participants.test.tsx](packages/ui/src/session/participants/session-participants.test.tsx)
- [packages/ui/src/session/participants/session-participants.tsx](packages/ui/src/session/participants/session-participants.tsx)
- [packages/ui/src/session/thread/optimistic-turn.test.tsx](packages/ui/src/session/thread/optimistic-turn.test.tsx)
- [packages/ui/src/session/thread/optimistic-turn.tsx](packages/ui/src/session/thread/optimistic-turn.tsx)
- [packages/ui/src/session/turn/message-author.test.ts](packages/ui/src/session/turn/message-author.test.ts)
- [packages/ui/src/session/turn/message-author.ts](packages/ui/src/session/turn/message-author.ts)
- [packages/ui/src/workspace/sidebar/footer/project-calendar-nav.tsx](packages/ui/src/workspace/sidebar/footer/project-calendar-nav.tsx)

</details>



## Purpose and Scope

The `apps/mobile` directory houses the official Kortix Expo-based React Native mobile application for iOS and Android [apps/mobile/app.json:2-105](). It provides a native mobile interface mirroring the core capabilities of the web app (`apps/web`), including workspace navigation, real-time agent session transcripts, project file browsing, billing management, and native push notifications. 

The app relies heavily on `@kortix/sdk` for all API interactions, state synchronization, and execution primitives, avoiding hand-rolled REST clients in favor of a shared web-aligned data contract [apps/mobile/lib/projects/projects-client.ts:1-13]().

Sources:
- `apps/mobile/app.json` [apps/mobile/app.json:2-105]()
- `apps/mobile/lib/projects/projects-client.ts` [apps/mobile/lib/projects/projects-client.ts:1-13]()

---

## Architecture & SDK Initialization

The mobile application initializes its runtime environment and establishes global connections to the Kortix API in the root layout entry point `apps/mobile/app/_layout.tsx`. 

### SDK Facade & Event Stream Transport
At startup, before any screen components mount, `createKortix` configures the global SDK client instance [apps/mobile/app/_layout.tsx:94-112](). Real-time session transcripts and agent events stream over Server-Sent Events (SSE) implemented via `react-native-sse`, wrapped by `createSseTransport` to manage reconnection, authentication tokens, and stream degradation [apps/mobile/app/_layout.tsx:102-104]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    RootLayout["RootLayout\n(apps/mobile/app/_layout.tsx)"]
    SdkFacade["createKortix()\n(@kortix/sdk)"]
    SseTransport["createSseTransport()\n(apps/mobile/lib/session/sse-transport.sse)"]
    EventSource["EventSource\n(react-native-sse)"]
    ApiConfig["API_URL / kortixGetToken\n(apps/mobile/api/config.ts)"]
  end

  RootLayout -->|initializes| SdkFacade
  SdkFacade -->|configures backendUrl| ApiConfig
  SdkFacade -->|binds eventStreamTransport| SseTransport
  SseTransport -->|instantiates| EventSource

  style RootLayout fill:#fff,stroke:#333,stroke-width:1px
  style SdkFacade fill:#fff,stroke:#333,stroke-width:1px
  style SseTransport fill:#fff,stroke:#333,stroke-width:1px
  style EventSource fill:#fff,stroke:#333,stroke-width:1px
  style ApiConfig fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: SDK Bootstrap and SSE Streaming Pipeline.*

Sources:
- `apps/mobile/app/_layout.tsx` [apps/mobile/app/_layout.tsx:94-112]()

---

## Navigation & Routing Structure

`apps/mobile` uses **Expo Router** (`expo-router`) for file-based routing and deep linking [apps/mobile/package.json:112](). 

- **Root Layout (`app/_layout.tsx`)**: Configures React Query's `QueryClientProvider`, global UI theme providers, bottom sheet modals, and push notification bridges [apps/mobile/app/_layout.tsx:20-34](). It also monitors session expiration and SSO requirements [apps/mobile/app/_layout.tsx:35-37]().
- **Deep Linking & Scheme**: The app registers custom URL schemes (`kortix://`, `com.kortix.app`) and associated domains (`kortix.com`, `staging.kortix.com`) to handle authenticated callbacks, OAuth redirects from Pipedream connectors, and shared session links (`/share/*`) [apps/mobile/app.json:8-23](), [apps/mobile/ios/Kortix/Info.plist:27-42]().

Sources:
- `apps/mobile/app/_layout.tsx` [apps/mobile/app/_layout.tsx:20-48]()
- `apps/mobile/app.json` [apps/mobile/app.json:8-23]()
- `apps/mobile/ios/Kortix/Info.plist` [apps/mobile/ios/Kortix/Info.plist:27-42]()

---

## Session Chat Engine & Component Architecture

The session view is the core interactive surface of the mobile application. It handles real-time transcript streaming, optimistic message dispatch, agent execution states, tool approvals, and permission prompts.

### Core Modules
1. **`SessionPage.tsx`**: The top-level container for a session transcript. It reads data directly from the SDK's session store via `useSessionSync` and manages optimistic message insertion, scroll management, and drawer integrations [apps/mobile/components/session/SessionPage.tsx:1-12]().
2. **`SessionTurn.tsx`**: Renders individual turns comprising user prompts, activity bursts (thinking, tool execution rows, file chips), inline text responses, error states, and compaction markers [apps/mobile/components/session/SessionTurn.tsx:1-35]().
3. **`SessionChatInput.tsx`**: The composer interface supporting `@mentions` of files or agents, slash commands, prompt queuing, attachment uploads (`useComposerAttachments`), and model/variant selection [apps/mobile/components/session/SessionChatInput.tsx:1-11]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    SessionPage["SessionPage.tsx\n(components/session/SessionPage.tsx)"]
    SessionTurn["SessionTurn.tsx\n(components/session/SessionTurn.tsx)"]
    SessionChatInput["SessionChatInput.tsx\n(components/session/SessionChatInput.tsx)"]
    SdkReact["@kortix/sdk/react\n(useSessionSync / promptRuntimeMessage)"]
    SessionStore["session-store.ts\n(addOptimisticMessage / transcript state)"]
  end

  SessionPage -->|renders transcript via| SdkReact
  SessionPage -->|renders items using| SessionTurn
  SessionPage -->|contains composer| SessionChatInput
  SessionChatInput -->|triggers optimistic send| SessionStore
  SessionStore -->|pushes mutation to| SdkReact

  style SessionPage fill:#fff,stroke:#333,stroke-width:1px
  style SessionTurn fill:#fff,stroke:#333,stroke-width:1px
  style SessionChatInput fill:#fff,stroke:#333,stroke-width:1px
  style SdkReact fill:#fff,stroke:#333,stroke-width:1px
  style SessionStore fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Session Data Flow and Turn Rendering Architecture.*

Sources:
- `apps/mobile/components/session/SessionPage.tsx` [apps/mobile/components/session/SessionPage.tsx:1-12]()
- `apps/mobile/components/session/SessionTurn.tsx` [apps/mobile/components/session/SessionTurn.tsx:1-35]()
- `apps/mobile/components/session/SessionChatInput.tsx` [apps/mobile/components/session/SessionChatInput.tsx:1-11]()

---

## Projects, Files & Workspace Clients

Data fetching for accounts, projects, sessions, and connectors is centralized through `apps/mobile/lib/projects/projects-client.ts`, which re-exports and adapts REST methods from `@kortix/sdk` [apps/mobile/lib/projects/projects-client.ts:1-13]().

- **Workspaces & Projects**: Maps accounts to projects (`workspace_id` = `project_id`) [apps/mobile/lib/projects/projects-client.ts:25-30](). Functions like `listProjectsForAccount` and `getProjectDetail` fetch workspace structure and agent catalogs.
- **React Query Hooks (`apps/mobile/lib/projects/hooks.ts`)**: Encapsulates data fetching and cache invalidation under explicit query keys (`projectKeys`) mirroring the web application [apps/mobile/lib/projects/hooks.ts:1-125](). It includes infinite queries for paged session lists and granular subscriptions to project file trees and secret stores [apps/mobile/lib/projects/hooks.ts:126-166]().

Sources:
- `apps/mobile/lib/projects/projects-client.ts` [apps/mobile/lib/projects/projects-client.ts:1-30]()
- `apps/mobile/lib/projects/hooks.ts` [apps/mobile/lib/projects/hooks.ts:1-166]()

---

## Billing & Native Build Configuration

### Billing Integration
Mobile billing integrates with native in-app purchase systems via `react-native-purchases` (RevenueCat) and Stripe webhooks, allowing users to upgrade plans, inspect subscription tiers, and trigger platform-specific payment sheets [apps/mobile/package.json:100-101]().

### Native Builds & Configurations
- **iOS**: Configured via `app.json` [apps/mobile/app.json:13-64]() and `ios/Kortix/Info.plist` [apps/mobile/ios/Kortix/Info.plist:1-124](). Includes required privacy usage descriptions (Camera, Photo Library, Microphone, Speech Recognition, User Tracking) and Apple Sign-In entitlements [apps/mobile/app.json:17-31]().
- **Android**: Configured via `android/app/build.gradle` [apps/mobile/android/app/build.gradle:1-142](). Supports product build flavors (`APP_VARIANT=dev`) which append `.dev` to the application ID, enabling side-by-side installation of development and production builds on the same device [apps/mobile/android/app/build.gradle:98-104]().

Sources:
- `apps/mobile/package.json` [apps/mobile/package.json:100-101]()
- `apps/mobile/app.json` [apps/mobile/app.json:13-64]()
- `apps/mobile/ios/Kortix/Info.plist` [apps/mobile/ios/Kortix/Info.plist:1-124]()
- `apps/mobile/android/app/build.gradle` [apps/mobile/android/app/build.gradle:1-142]()

---

# Page: CLI (apps/cli)

# CLI (apps/cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-13T115449Z-verify-persisted-revocation-before-printing-cli-success.md](.agents/skills/learnings/entries/2026-10-13T115449Z-verify-persisted-revocation-before-printing-cli-success.md)
- [.agents/skills/learnings/entries/2026-11-03T154236Z-keep-random-host-names-out-of-a-self-host-s-certificate-logs.md](.agents/skills/learnings/entries/2026-11-03T154236Z-keep-random-host-names-out-of-a-self-host-s-certificate-logs.md)
- [apps/api/scripts/composio-webhook-subscription.ts](apps/api/scripts/composio-webhook-subscription.ts)
- [apps/api/scripts/prepare-platform-default-image.ts](apps/api/scripts/prepare-platform-default-image.ts)
- [apps/api/src/__tests__/integration-self-token-revocation.test.ts](apps/api/src/__tests__/integration-self-token-revocation.test.ts)
- [apps/api/src/projects/lib/trigger-draft.ts](apps/api/src/projects/lib/trigger-draft.ts)
- [apps/api/src/projects/routes/triggers.ts](apps/api/src/projects/routes/triggers.ts)
- [apps/api/src/projects/trigger-events/composio.test.ts](apps/api/src/projects/trigger-events/composio.test.ts)
- [apps/api/src/projects/trigger-events/composio.ts](apps/api/src/projects/trigger-events/composio.ts)
- [apps/api/src/projects/trigger-events/types.ts](apps/api/src/projects/trigger-events/types.ts)
- [apps/api/src/snapshots/cli-artifact-attestation.test.ts](apps/api/src/snapshots/cli-artifact-attestation.test.ts)
- [apps/api/src/snapshots/providers/platinum-prepare.test.ts](apps/api/src/snapshots/providers/platinum-prepare.test.ts)
- [apps/cli/scripts/e2e-cr.sh](apps/cli/scripts/e2e-cr.sh)
- [apps/cli/src/__tests__/account-project-config.test.ts](apps/cli/src/__tests__/account-project-config.test.ts)
- [apps/cli/src/__tests__/accounts-host.test.ts](apps/cli/src/__tests__/accounts-host.test.ts)
- [apps/cli/src/__tests__/accounts.test.ts](apps/cli/src/__tests__/accounts.test.ts)
- [apps/cli/src/__tests__/browser-auth.test.ts](apps/cli/src/__tests__/browser-auth.test.ts)
- [apps/cli/src/__tests__/cli-blackbox.test.ts](apps/cli/src/__tests__/cli-blackbox.test.ts)
- [apps/cli/src/__tests__/cli-core-dedupe-characterization.test.ts](apps/cli/src/__tests__/cli-core-dedupe-characterization.test.ts)
- [apps/cli/src/__tests__/connector-call-denial.test.ts](apps/cli/src/__tests__/connector-call-denial.test.ts)
- [apps/cli/src/__tests__/connector-gateway-context.test.ts](apps/cli/src/__tests__/connector-gateway-context.test.ts)
- [apps/cli/src/__tests__/connector-gateway-pin.test.ts](apps/cli/src/__tests__/connector-gateway-pin.test.ts)
- [apps/cli/src/__tests__/connectors-connect.test.ts](apps/cli/src/__tests__/connectors-connect.test.ts)
- [apps/cli/src/__tests__/connectors-parity.test.ts](apps/cli/src/__tests__/connectors-parity.test.ts)
- [apps/cli/src/__tests__/connectors-revoke.blackbox.test.ts](apps/cli/src/__tests__/connectors-revoke.blackbox.test.ts)
- [apps/cli/src/__tests__/connectors-toolkit-search.test.ts](apps/cli/src/__tests__/connectors-toolkit-search.test.ts)
- [apps/cli/src/__tests__/host-dashboard-url.test.ts](apps/cli/src/__tests__/host-dashboard-url.test.ts)
- [apps/cli/src/__tests__/host-notice.test.ts](apps/cli/src/__tests__/host-notice.test.ts)
- [apps/cli/src/__tests__/host-project-context.test.ts](apps/cli/src/__tests__/host-project-context.test.ts)
- [apps/cli/src/__tests__/hosts-auth.test.ts](apps/cli/src/__tests__/hosts-auth.test.ts)
- [apps/cli/src/__tests__/identity-resolution.blackbox.test.ts](apps/cli/src/__tests__/identity-resolution.blackbox.test.ts)
- [apps/cli/src/__tests__/login-target.test.ts](apps/cli/src/__tests__/login-target.test.ts)
- [apps/cli/src/__tests__/logout-host.blackbox.test.ts](apps/cli/src/__tests__/logout-host.blackbox.test.ts)
- [apps/cli/src/__tests__/manifest-imports.test.ts](apps/cli/src/__tests__/manifest-imports.test.ts)
- [apps/cli/src/__tests__/manifest.test.ts](apps/cli/src/__tests__/manifest.test.ts)
- [apps/cli/src/__tests__/sandbox-auth.test.ts](apps/cli/src/__tests__/sandbox-auth.test.ts)
- [apps/cli/src/__tests__/secrets.test.ts](apps/cli/src/__tests__/secrets.test.ts)
- [apps/cli/src/__tests__/secure-remote-base.test.ts](apps/cli/src/__tests__/secure-remote-base.test.ts)
- [apps/cli/src/__tests__/session-overrides.test.ts](apps/cli/src/__tests__/session-overrides.test.ts)
- [apps/cli/src/__tests__/sessions-chat-sdk.e2e.test.ts](apps/cli/src/__tests__/sessions-chat-sdk.e2e.test.ts)
- [apps/cli/src/__tests__/sessions-help.characterization.test.ts](apps/cli/src/__tests__/sessions-help.characterization.test.ts)
- [apps/cli/src/__tests__/sessions-parity.test.ts](apps/cli/src/__tests__/sessions-parity.test.ts)
- [apps/cli/src/__tests__/sessions-usage.test.ts](apps/cli/src/__tests__/sessions-usage.test.ts)
- [apps/cli/src/__tests__/ship.test.ts](apps/cli/src/__tests__/ship.test.ts)
- [apps/cli/src/__tests__/token-identity.test.ts](apps/cli/src/__tests__/token-identity.test.ts)
- [apps/cli/src/__tests__/triggers-live.test.ts](apps/cli/src/__tests__/triggers-live.test.ts)
- [apps/cli/src/__tests__/triggers.test.ts](apps/cli/src/__tests__/triggers.test.ts)
- [apps/cli/src/__tests__/whoami-json.blackbox.test.ts](apps/cli/src/__tests__/whoami-json.blackbox.test.ts)
- [apps/cli/src/__tests__/workspaces.blackbox.test.ts](apps/cli/src/__tests__/workspaces.blackbox.test.ts)
- [apps/cli/src/api/auth.ts](apps/cli/src/api/auth.ts)
- [apps/cli/src/api/client.ts](apps/cli/src/api/client.ts)
- [apps/cli/src/api/config.ts](apps/cli/src/api/config.ts)
- [apps/cli/src/api/token-identity.ts](apps/cli/src/api/token-identity.ts)
- [apps/cli/src/api/types.ts](apps/cli/src/api/types.ts)
- [apps/cli/src/box.ts](apps/cli/src/box.ts)
- [apps/cli/src/command-helpers.ts](apps/cli/src/command-helpers.ts)
- [apps/cli/src/commands/accounts.ts](apps/cli/src/commands/accounts.ts)
- [apps/cli/src/commands/connector-gateway.ts](apps/cli/src/commands/connector-gateway.ts)
- [apps/cli/src/commands/connectors.test.ts](apps/cli/src/commands/connectors.test.ts)
- [apps/cli/src/commands/connectors.ts](apps/cli/src/commands/connectors.ts)
- [apps/cli/src/commands/cr.ts](apps/cli/src/commands/cr.ts)
- [apps/cli/src/commands/hosts.ts](apps/cli/src/commands/hosts.ts)
- [apps/cli/src/commands/login.ts](apps/cli/src/commands/login.ts)
- [apps/cli/src/commands/logout.ts](apps/cli/src/commands/logout.ts)
- [apps/cli/src/commands/projects.ts](apps/cli/src/commands/projects.ts)
- [apps/cli/src/commands/secrets.ts](apps/cli/src/commands/secrets.ts)
- [apps/cli/src/commands/self-host.ts](apps/cli/src/commands/self-host.ts)
- [apps/cli/src/commands/sessions-approvals.ts](apps/cli/src/commands/sessions-approvals.ts)
- [apps/cli/src/commands/sessions-attachments.ts](apps/cli/src/commands/sessions-attachments.ts)
- [apps/cli/src/commands/sessions-chat.ts](apps/cli/src/commands/sessions-chat.ts)
- [apps/cli/src/commands/sessions-digest.ts](apps/cli/src/commands/sessions-digest.ts)
- [apps/cli/src/commands/sessions-files.ts](apps/cli/src/commands/sessions-files.ts)
- [apps/cli/src/commands/sessions-forward.ts](apps/cli/src/commands/sessions-forward.ts)
- [apps/cli/src/commands/sessions-lifecycle.ts](apps/cli/src/commands/sessions-lifecycle.ts)
- [apps/cli/src/commands/sessions-peer.ts](apps/cli/src/commands/sessions-peer.ts)
- [apps/cli/src/commands/sessions-sandbox-files.ts](apps/cli/src/commands/sessions-sandbox-files.ts)
- [apps/cli/src/commands/sessions-scope.ts](apps/cli/src/commands/sessions-scope.ts)
- [apps/cli/src/commands/sessions-shell.ts](apps/cli/src/commands/sessions-shell.ts)
- [apps/cli/src/commands/sessions-usage.ts](apps/cli/src/commands/sessions-usage.ts)
- [apps/cli/src/commands/sessions-wait.ts](apps/cli/src/commands/sessions-wait.ts)
- [apps/cli/src/commands/sessions.ts](apps/cli/src/commands/sessions.ts)
- [apps/cli/src/commands/ship.ts](apps/cli/src/commands/ship.ts)
- [apps/cli/src/commands/triggers-events.ts](apps/cli/src/commands/triggers-events.ts)
- [apps/cli/src/commands/triggers-live.ts](apps/cli/src/commands/triggers-live.ts)
- [apps/cli/src/commands/triggers.ts](apps/cli/src/commands/triggers.ts)
- [apps/cli/src/commands/whoami.test.ts](apps/cli/src/commands/whoami.test.ts)
- [apps/cli/src/commands/whoami.ts](apps/cli/src/commands/whoami.ts)
- [apps/cli/src/connector-gateway/gateway.ts](apps/cli/src/connector-gateway/gateway.ts)
- [apps/cli/src/connector-gateway/io.ts](apps/cli/src/connector-gateway/io.ts)
- [apps/cli/src/connector-gateway/mint-connect-link.test.ts](apps/cli/src/connector-gateway/mint-connect-link.test.ts)
- [apps/cli/src/git-exclude.ts](apps/cli/src/git-exclude.ts)
- [apps/cli/src/git-run.ts](apps/cli/src/git-run.ts)
- [apps/cli/src/host-notice.ts](apps/cli/src/host-notice.ts)
- [apps/cli/src/index.ts](apps/cli/src/index.ts)
- [apps/cli/src/manifest-edit.ts](apps/cli/src/manifest-edit.ts)
- [apps/cli/src/manifest-imports.ts](apps/cli/src/manifest-imports.ts)
- [apps/cli/src/manifest.ts](apps/cli/src/manifest.ts)
- [apps/cli/src/project-link.ts](apps/cli/src/project-link.ts)
- [apps/cli/src/self-host/__tests__/compose-assets.test.ts](apps/cli/src/self-host/__tests__/compose-assets.test.ts)
- [apps/cli/src/self-host/__tests__/config.test.ts](apps/cli/src/self-host/__tests__/config.test.ts)
- [apps/cli/src/self-host/__tests__/secrets.test.ts](apps/cli/src/self-host/__tests__/secrets.test.ts)
- [apps/cli/src/self-host/__tests__/self-host-cli.test.ts](apps/cli/src/self-host/__tests__/self-host-cli.test.ts)
- [apps/cli/src/self-host/__tests__/tunnel.test.ts](apps/cli/src/self-host/__tests__/tunnel.test.ts)
- [apps/cli/src/self-host/assets/Caddyfile.txt](apps/cli/src/self-host/assets/Caddyfile.txt)
- [apps/cli/src/self-host/assets/kortix-compose.yml](apps/cli/src/self-host/assets/kortix-compose.yml)
- [apps/cli/src/self-host/assets/updater.sh](apps/cli/src/self-host/assets/updater.sh)
- [apps/cli/src/self-host/compose-assets.ts](apps/cli/src/self-host/compose-assets.ts)
- [apps/cli/src/self-host/config.ts](apps/cli/src/self-host/config.ts)
- [apps/cli/src/self-host/secrets-registry.ts](apps/cli/src/self-host/secrets-registry.ts)
- [apps/cli/src/self-host/shared-runtime-defaults.ts](apps/cli/src/self-host/shared-runtime-defaults.ts)
- [apps/cli/src/self-host/tunnel.ts](apps/cli/src/self-host/tunnel.ts)
- [apps/cli/src/self-host/types.ts](apps/cli/src/self-host/types.ts)
- [apps/cli/src/token-denial.ts](apps/cli/src/token-denial.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/helpers/fake-session-log-api.ts](apps/kortix-sandbox-agent-server/src/__tests__/helpers/fake-session-log-api.ts)
- [apps/web/src/features/workspace/settings/tabs/workspace-keys-create-dialog.test.tsx](apps/web/src/features/workspace/settings/tabs/workspace-keys-create-dialog.test.tsx)
- [packages/sdk/src/core/rest/projects-client/triggers.test.ts](packages/sdk/src/core/rest/projects-client/triggers.test.ts)
- [packages/sdk/src/core/rest/projects-client/triggers.ts](packages/sdk/src/core/rest/projects-client/triggers.ts)
- [packages/sdk/src/core/session/runtime-actions.ts](packages/sdk/src/core/session/runtime-actions.ts)
- [packages/sdk/src/core/session/runtime-verbs.test.ts](packages/sdk/src/core/session/runtime-verbs.test.ts)
- [packages/sdk/src/core/session/runtime-verbs.ts](packages/sdk/src/core/session/runtime-verbs.ts)
- [packages/shared/src/host-config/config.ts](packages/shared/src/host-config/config.ts)
- [packages/shared/src/sandbox-runtime-artifact.test.ts](packages/shared/src/sandbox-runtime-artifact.test.ts)
- [packages/shared/src/webhook-signing.test.ts](packages/shared/src/webhook-signing.test.ts)
- [packages/shared/src/webhook-signing.ts](packages/shared/src/webhook-signing.ts)
- [tests/src/flows/cli-local.flow.ts](tests/src/flows/cli-local.flow.ts)
- [tests/src/flows/triggers.flow.ts](tests/src/flows/triggers.flow.ts)
- [tests/unit/ecs-deploy-rendered-env.test.ts](tests/unit/ecs-deploy-rendered-env.test.ts)

</details>



### Purpose and Scope
The `apps/cli` package provides the official command-line interface for Kortix CompanyOS. Built on Bun, it serves as the primary developer interface for managing workspaces, orchestrating isolated sandbox sessions, syncing project state via `kortix ship`, managing external service connectors, configuring billing, and operating self-hosted instances.

---

## 1. Architecture & Command Dispatching

The CLI binary entrypoint is located at `apps/cli/src/index.ts` [apps/cli/src/index.ts:1-144](). It lifts global flags using `liftLeadingGlobalFlags` [apps/cli/src/index.ts:4](), resolves the CLI version via `resolveCliVersion` [apps/cli/src/index.ts:79](), and dispatches requests to domain-specific command handlers based on the CLI command table defined in `apps/cli/src/command-table.ts`.

The command registry categorizes actions into logical tiers (`TIERS`) displayed in the help menu (`renderHelp`) [apps/cli/src/index.ts:93](). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User runs CLI command"] --> B["View Help or Subcommand"]
    end
    subgraph "Code Entity Space"
        C["apps/cli/src/index.ts"] --> D["liftLeadingGlobalFlags"]
        D --> E["TIERS / command-table.ts"]
        E --> F["runShip in apps/cli/src/commands/ship.ts"]
        E --> G["runSessions in apps/cli/src/commands/sessions.ts"]
        E --> H["runSelfHost in apps/cli/src/commands/self-host.ts"]
    end
    A --> C
```
*Sources: [apps/cli/src/index.ts:1-144](), [apps/cli/src/command-table.ts:1-50]*

---

## 2. Authentication, Hosts & Context Resolution

Authentication state, multi-host credentials, and workspace linkages are managed through `apps/cli/src/api/config.ts` and `apps/cli/src/api/auth.ts`. 

- **Hosts & Credentials**: Multiple Kortix API hosts can be configured and stored. The active host is selected via `activeHostName()` or overridden via the `--host` flag [apps/cli/src/command-helpers.ts:21-25]().
- **Project Context**: `resolveProjectContext` and `resolveProjectAuth` in `apps/cli/src/command-helpers.ts` [apps/cli/src/command-helpers.ts:62-116]() determine the target project using a strict precedence order:
  1. Explicit `--project` or `--workspace` CLI flags.
  2. Local directory linkage file `.kortix/link.json` managed via `loadLink()` [apps/cli/src/command-helpers.ts:134]().
  3. Platform-injected environment variables (`KORTIX_WORKSPACE_ID` / `KORTIX_PROJECT_ID`).
  4. Global default project bound to the active host config.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resolve Project Context"] --> B["Check CLI Flags"]
        B --> C["Check Directory Link (.kortix/link.json)"]
        C --> D["Check Environment Variables"]
        D --> E["Check Global Host Default"]
    end
    subgraph "Code Entity Space"
        F["apps/cli/src/command-helpers.ts"] --> G["resolveProjectAuth"]
        G --> H["loadLink in apps/cli/src/project-link.ts"]
        H --> I["loadAuthForHost / loadEnvAuth in apps/cli/src/api/auth.ts"]
    end
    A --> F
```
*Sources: [apps/cli/src/command-helpers.ts:62-146](), [apps/cli/src/api/auth.ts:1-10]*

---

## 3. Session Management & Interactive Terminal Chat

Sessions represent isolated sandbox VMs running on ephemeral git branches. The `kortix sessions` command tree handles listing, creation, lifecycle control, and real-time terminal streaming.

- **Session Resolution**: `loadSessionForChat` in `apps/cli/src/commands/sessions-chat.ts` [apps/cli/src/commands/sessions-chat.ts:66-136]() locates sessions across hosts (`locateSessionAnywhere`) and ensures the sandbox VM runtime is healthy via `resolveSessionRuntime` [apps/cli/src/commands/sessions-chat.ts:102]().
- **Lifecycle Verbs**: Subcommands like `new`, `restart`, `stop`, `compact`, and `restore` are implemented in `apps/cli/src/commands/sessions-lifecycle.ts` and `apps/cli/src/commands/sessions.ts` [apps/cli/src/commands/sessions.ts:1-81]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start or Open Session"] --> B["Locate Session across Hosts"]
        B --> C["Resolve Runtime & Ensure Ready"]
        C --> D["Stream Turn & Logs"]
    end
    subgraph "Code Entity Space"
        E["apps/cli/src/commands/sessions-chat.ts"] --> F["loadSessionForChat"]
        F --> G["locateSessionAnywhere"]
        G --> H["resolveSessionRuntime in apps/cli/src/session-runtime.ts"]
        H --> I["printLogMessage / logMessageText"]
    end
    A --> E
```
*Sources: [apps/cli/src/commands/sessions.ts:1-81](), [apps/cli/src/commands/sessions-chat.ts:66-136]*

---

## 4. Workspace Synchronization (`ship`)

The `kortix ship` command provides a unified interface to stage changes, commit, push, and synchronize project manifests and sandbox templates.

- **Implementation**: Handled in `apps/cli/src/commands/ship.ts` [apps/cli/src/commands/ship.ts:134-153]() and driven by Git operations in `apps/cli/src/git-ops.ts`.
- **Pipeline Steps**:
  1. Runs validation via `kortix validate` (skippable with `--no-verify`) [apps/cli/src/commands/ship.ts:46]().
  2. Executes `git add -A` and commits changes [apps/cli/src/commands/ship.ts:47]().
  3. Prompts for unconfigured environment secrets [apps/cli/src/commands/ship.ts:48]().
  4. Pushes the current branch to the workspace remote repository [apps/cli/src/commands/ship.ts:49]().
  5. Triggers cloud builds for sandbox templates declared in `kortix.yaml` (`sandbox.templates`) [apps/cli/src/commands/ship.ts:50-51]().
  6. Reconciles and connects declared service connectors [apps/cli/src/commands/ship.ts:52]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Run kortix ship"] --> B["Validate Manifest"]
        B --> C["Commit Local Changes"]
        C --> D["Push to Git Proxy"]
        D --> E["Trigger Sandbox Image Builds"]
    end
    subgraph "Code Entity Space"
        F["apps/cli/src/commands/ship.ts"] --> G["runShip"]
        G --> H["commitIfNeeded in apps/cli/src/git-ops.ts"]
        G --> I["pushProjectBranch in apps/cli/src/git-ops.ts"]
        G --> J["reconcileShippedManifest in apps/cli/src/commands/ship-connectors.ts"]
    end
    A --> F
```
*Sources: [apps/cli/src/commands/ship.ts:39-153](), [apps/cli/src/git-ops.ts:1-35]*

---

## 5. Connectors, Apps & Triggers

The CLI supports administrative workflows for external platform integrations:
- **Connectors**: `kortix connectors` (implemented in `apps/cli/src/commands/connectors.ts` [apps/cli/src/commands/connectors.ts:1-170]()) manages credential modes, connection sharing, secret bindings, and connector action invocations.
- **Triggers**: Manages scheduled and event-driven automation rules defined in project manifests (tested via flows like `tests/src/flows/triggers.flow.ts` [tests/src/flows/triggers.flow.ts:1-117]()).

*Sources: [apps/cli/src/commands/connectors.ts:1-170](), [tests/src/flows/triggers.flow.ts:1-117]*

---

## 6. Self-Hosting Orchestration

The `kortix self-host` command suite enables deploying and operating complete Kortix stacks on virtual private servers (VPS).

- **Implementation**: Located in `apps/cli/src/commands/self-host.ts` [apps/cli/src/commands/self-host.ts:1-141]() and backed by compose asset generators in `apps/cli/src/self-host/compose-assets.ts` [apps/cli/src/self-host/compose-assets.ts:1-100]().
- **Capabilities**:
  - Initializing Docker Compose configurations and environment files (`init`) [apps/cli/src/self-host/compose-assets.ts:10-26]().
  - Managing container stacks (`start`, `stop`, `restart`, `update`, `status`) [apps/cli/src/commands/self-host.ts:90-98]().
  - Secret rotation and registry management (`env set`, `env rotate`) [apps/cli/src/commands/self-host.ts:102-104]().
  - Wildcard TLS configuration via Caddy and automated DNS challenges [apps/cli/src/commands/self-host.ts:109-113]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initialize Self-Host Stack"] --> B["Generate Docker Compose & Assets"]
        B --> C["Configure Caddy & TLS"]
        C --> D["Pull Images & Start Containers"]
    end
    subgraph "Code Entity Space"
        E["apps/cli/src/commands/self-host.ts"] --> F["runSelfHost"]
        F --> G["renderFullDockerCompose in apps/cli/src/self-host/compose-assets.ts"]
        F --> H["writeKortixRuntimeAssets"]
        F --> I["renderCaddyfile"]
    end
    A --> E
```
*Sources: [apps/cli/src/commands/self-host.ts:1-141](), [apps/cli/src/self-host/compose-assets.ts:1-100]*

---

# Page: Desktop, TUI, Capture & Extensions

# Desktop, TUI, Capture & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/kortix-capture/references/app-behavior.md](.agents/skills/kortix-capture/references/app-behavior.md)
- [.agents/skills/kortix-capture/references/release-runbook.md](.agents/skills/kortix-capture/references/release-runbook.md)
- [.agents/skills/kortix-release/SKILL.md](.agents/skills/kortix-release/SKILL.md)
- [.agents/skills/learnings/entries/2026-10-17T192425Z-send-a-user-agent-on-every-request-a-client-app-makes-to-kor.md](.agents/skills/learnings/entries/2026-10-17T192425Z-send-a-user-agent-on-every-request-a-client-app-makes-to-kor.md)
- [.agents/skills/learnings/entries/2026-11-14T001249Z-never-read-urlsearchparams-size-in-code-the-mobile-app-runs.md](.agents/skills/learnings/entries/2026-11-14T001249Z-never-read-urlsearchparams-size-in-code-the-mobile-app-runs.md)
- [.agents/skills/learnings/entries/2026-11-14T014028Z-run-scripts-pre-promote-tripwires-sh-on-the-tree-you-promote.md](.agents/skills/learnings/entries/2026-11-14T014028Z-run-scripts-pre-promote-tripwires-sh-on-the-tree-you-promote.md)
- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/capture-build.yml](.github/workflows/capture-build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [apps/api/src/capture/format.ts](apps/api/src/capture/format.ts)
- [apps/capture/scripts/dev_signin_e2e.py](apps/capture/scripts/dev_signin_e2e.py)
- [apps/capture/src/memory/audio.rs](apps/capture/src/memory/audio.rs)
- [apps/capture/src/memory/cli.rs](apps/capture/src/memory/cli.rs)
- [apps/capture/src/memory/legacy.rs](apps/capture/src/memory/legacy.rs)
- [apps/capture/src/memory/managed/mod.rs](apps/capture/src/memory/managed/mod.rs)
- [apps/capture/src/memory/managed/tray.rs](apps/capture/src/memory/managed/tray.rs)
- [apps/capture/src/memory/managed/update.rs](apps/capture/src/memory/managed/update.rs)
- [apps/capture/src/memory/policy.rs](apps/capture/src/memory/policy.rs)
- [apps/capture/src/memory/privacy_model.rs](apps/capture/src/memory/privacy_model.rs)
- [apps/capture/src/memory/recorder.rs](apps/capture/src/memory/recorder.rs)
- [apps/capture/src/memory/service.rs](apps/capture/src/memory/service.rs)
- [apps/capture/src/memory/settings.rs](apps/capture/src/memory/settings.rs)
- [apps/capture/src/memory/sync/issuer.rs](apps/capture/src/memory/sync/issuer.rs)
- [apps/capture/src/memory/sync/mod.rs](apps/capture/src/memory/sync/mod.rs)
- [apps/capture/src/memory/sync/s3.rs](apps/capture/src/memory/sync/s3.rs)
- [apps/capture/src/memory/sync/view.rs](apps/capture/src/memory/sync/view.rs)
- [apps/capture/src/memory/ui/api.rs](apps/capture/src/memory/ui/api.rs)
- [apps/capture/ui/memory/app.js](apps/capture/ui/memory/app.js)
- [apps/chrome-extension/src/background/attachment.ts](apps/chrome-extension/src/background/attachment.ts)
- [apps/chrome-extension/src/background/control.ts](apps/chrome-extension/src/background/control.ts)
- [apps/chrome-extension/src/background/hub.ts](apps/chrome-extension/src/background/hub.ts)
- [apps/cli/src/__tests__/session-runtime.test.ts](apps/cli/src/__tests__/session-runtime.test.ts)
- [apps/cli/src/session-runtime.ts](apps/cli/src/session-runtime.ts)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/mobile/lib/session/session-list-request.test.ts](apps/mobile/lib/session/session-list-request.test.ts)
- [apps/tui/README.md](apps/tui/README.md)
- [apps/tui/SPEC.md](apps/tui/SPEC.md)
- [apps/tui/docs/opentui-api-reference.md](apps/tui/docs/opentui-api-reference.md)
- [apps/tui/docs/opentui-notes.md](apps/tui/docs/opentui-notes.md)
- [apps/tui/scripts/dev-terminal.tsx](apps/tui/scripts/dev-terminal.tsx)
- [apps/tui/scripts/repro-markdown-list.tsx](apps/tui/scripts/repro-markdown-list.tsx)
- [apps/tui/src/app-keys.test.ts](apps/tui/src/app-keys.test.ts)
- [apps/tui/src/app-keys.ts](apps/tui/src/app-keys.ts)
- [apps/tui/src/app.test.ts](apps/tui/src/app.test.ts)
- [apps/tui/src/app.tsx](apps/tui/src/app.tsx)
- [apps/tui/src/commands/panels.tsx](apps/tui/src/commands/panels.tsx)
- [apps/tui/src/features/help/help-overlay.test.tsx](apps/tui/src/features/help/help-overlay.test.tsx)
- [apps/tui/src/features/help/help-overlay.tsx](apps/tui/src/features/help/help-overlay.tsx)
- [apps/tui/src/features/session/composer/composer.test.tsx](apps/tui/src/features/session/composer/composer.test.tsx)
- [apps/tui/src/features/session/composer/composer.tsx](apps/tui/src/features/session/composer/composer.tsx)
- [apps/tui/src/features/session/pickers/use-composer-selection.ts](apps/tui/src/features/session/pickers/use-composer-selection.ts)
- [apps/tui/src/features/session/session-view.test.tsx](apps/tui/src/features/session/session-view.test.tsx)
- [apps/tui/src/features/session/session-view.tsx](apps/tui/src/features/session/session-view.tsx)
- [apps/tui/src/features/sidebar/index.ts](apps/tui/src/features/sidebar/index.ts)
- [apps/tui/src/features/sidebar/sidebar.tsx](apps/tui/src/features/sidebar/sidebar.tsx)
- [apps/tui/src/features/sidebar/use-sidebar-sessions.test.tsx](apps/tui/src/features/sidebar/use-sidebar-sessions.test.tsx)
- [apps/tui/src/features/sidebar/use-sidebar-sessions.ts](apps/tui/src/features/sidebar/use-sidebar-sessions.ts)
- [apps/tui/src/features/terminal/pty-session.test.ts](apps/tui/src/features/terminal/pty-session.test.ts)
- [apps/tui/src/features/terminal/pty-session.ts](apps/tui/src/features/terminal/pty-session.ts)
- [apps/tui/src/features/terminal/terminal-panel.tsx](apps/tui/src/features/terminal/terminal-panel.tsx)
- [apps/tui/src/index.tsx](apps/tui/src/index.tsx)
- [apps/tui/src/keymap.test.ts](apps/tui/src/keymap.test.ts)
- [apps/tui/src/keymap.ts](apps/tui/src/keymap.ts)
- [apps/tui/src/lib/session-groups.test.ts](apps/tui/src/lib/session-groups.test.ts)
- [apps/tui/src/lib/session-groups.ts](apps/tui/src/lib/session-groups.ts)
- [apps/tui/src/lib/transcript-view.test.ts](apps/tui/src/lib/transcript-view.test.ts)
- [apps/tui/src/ui/index.ts](apps/tui/src/ui/index.ts)
- [apps/tui/src/ui/list.test.tsx](apps/tui/src/ui/list.test.tsx)
- [apps/tui/src/ui/list.tsx](apps/tui/src/ui/list.tsx)
- [apps/tui/src/ui/modal.tsx](apps/tui/src/ui/modal.tsx)
- [apps/tui/src/ui/picker.tsx](apps/tui/src/ui/picker.tsx)
- [apps/tui/src/ui/toast.tsx](apps/tui/src/ui/toast.tsx)
- [apps/web/content/docs/capture/index.mdx](apps/web/content/docs/capture/index.mdx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [scripts/ghsa-audit.mjs](scripts/ghsa-audit.mjs)
- [scripts/pre-promote-tripwires.sh](scripts/pre-promote-tripwires.sh)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)
- [tests/unit/capture-rust-toolchain-pin.test.ts](tests/unit/capture-rust-toolchain-pin.test.ts)
- [tests/unit/gitleaks-download-verification.test.ts](tests/unit/gitleaks-download-verification.test.ts)

</details>



## Purpose and scope

This page covers the non-browser client surfaces in section 6.4: the Electron desktop shell and its release path, plus the terminal, capture, extension, and white-label areas. The supplied source excerpts support detailed documentation of the desktop shell and its build workflows. They identify TUI and capture files, but do not include their contents; the same is true of the Chrome extension and white-label implementation. Those areas are therefore mapped below without asserting implementation details that the excerpts cannot verify. [apps/desktop-electron/src/main.js:1-17](); [.github/workflows/desktop.yml:1-16]()

Sources: `apps/desktop-electron/src/main.js`, `.github/workflows/desktop.yml`

## Surface map

| Natural-language surface | Code entity | What the available source establishes |
|---|---|---|
| Desktop app | `apps/desktop-electron/src/main.js` | Electron main process responsibilities, instance URL setup, user-data isolation, and integration points. [apps/desktop-electron/src/main.js:1-17]() [apps/desktop-electron/src/main.js:63-117]() |
| Desktop releases | `.github/workflows/desktop.yml` and `.github/workflows/deploy-prod.yml` | Manual dev/staging desktop builds and the production release workflow’s desktop packaging role. [.github/workflows/desktop.yml:1-16]() [.github/workflows/deploy-prod.yml:25-27]() |
| TUI | `apps/tui/src/app.tsx`, `apps/tui/src/index.tsx`, `apps/tui/src/features/*` | The supplied file list identifies the application entry points and feature modules, but does not expose their code. |
| Capture | `apps/capture/src/memory/*`, `apps/capture/ui/memory/app.js` | The supplied file list identifies memory-related Rust and UI modules, but does not expose their behavior. |
| Chrome extension | No extension source content supplied | Its implementation cannot be documented from the excerpts provided. |
| White-label apps | No white-label source content supplied | Its implementation cannot be documented from the excerpts provided. |

Sources: `apps/desktop-electron/src/main.js`, `.github/workflows/desktop.yml`, `.github/workflows/deploy-prod.yml`

### Natural language to code entities: desktop

The desktop product is a native Electron wrapper around a remote Kortix web deployment. The main process owns the native shell and chooses the frontend URL; the renderer remains the web application. [apps/desktop-electron/src/main.js:1-17]() [apps/desktop-electron/src/main.js:75-116]()

**Diagram: Desktop product concepts mapped to Electron entities**

```mermaid
flowchart LR
    User["Desktop user"] --> Shell["Electron shell"]
    Shell --> Main["apps/desktop-electron/src/main.js"]
    Main --> Store["createInstanceStore"]
    Store --> URL["instanceStore.appUrl()"]
    URL --> Web["Remote Kortix web app"]
    Main --> Bridge["preload.js bridge"]
    Bridge --> WebBridge["apps/web/src/lib/desktop.ts"]
    Main --> Gate["Navigation and popup rules"]
    Gate --> Nav["nav-rules.js"]
    Gate --> Popup["popup-rules.js"]
```

Sources: `apps/desktop-electron/src/main.js:1-17`, `apps/desktop-electron/src/main.js:22-39`, `apps/desktop-electron/src/main.js:106-117`

### Natural language to code entities: delivery

The deployment workflows treat desktop as a separately built surface: dev/staging builds are manually dispatched, while production desktop installers are included in the unified production release. [.github/workflows/desktop.yml:1-16]() [.github/workflows/deploy-prod.yml:25-27]()

**Diagram: Desktop release concepts mapped to workflow entities**

```mermaid
flowchart LR
    DevOrStaging["Manual dev or staging desktop build"] --> DesktopWorkflow[".github/workflows/desktop.yml"]
    DesktopWorkflow --> Matrix["macOS, Windows, Linux matrix"]
    Matrix --> Installers["Installers and updater metadata"]
    Installers --> Prerelease["desktop-channel-latest prerelease"]
    Production["Production release"] --> ProdWorkflow[".github/workflows/deploy-prod.yml"]
    ProdWorkflow --> Unified["Unified vX.Y.Z GitHub Release"]
```

Sources: `.github/workflows/desktop.yml:1-16`, `.github/workflows/desktop.yml:47-79`, `.github/workflows/deploy-prod.yml:25-27`

## Electron desktop shell

### Main-process responsibilities and integration

`apps/desktop-electron/src/main.js` identifies the Electron main process as a thin native wrapper. Its documented responsibilities include window sizing, `kortix://` deep-link authentication, navigation handling, a frontend-URL menu, and a native bridge for zoom, external links, window controls, and frontend URL overrides. [apps/desktop-electron/src/main.js:1-8]()

The file explains the navigation choice: Electron’s `will-navigate` applies to the top frame, allowing cross-origin iframe content to remain embedded, while OAuth popups can retain a working `window.opener`. It also states that the shell exposes the `KortixDesktop` user-agent token and a `window.__TAURI__`-shaped bridge so the web desktop bridge can run unchanged. [apps/desktop-electron/src/main.js:10-17]()

The main process imports focused modules for lifecycle rules, deep-link intake, popup decisions, navigation rules, native sender checks, renderer recovery, crash telemetry, window chrome, and updates. Those imports show the implementation boundaries; detailed behavior for those modules is not present in the supplied excerpts. [apps/desktop-electron/src/main.js:22-54]()

Sources: `apps/desktop-electron/src/main.js`

### Instance URL selection and profile isolation

The app sets Electron’s `userData` path to a per-app-name directory, unless `KORTIX_DESKTOP_USER_DATA` supplies an isolated profile path. This keeps separate app identities from sharing Chromium state and supports isolated runs. [apps/desktop-electron/src/main.js:56-66]()

The default frontend URL is resolved in this order:

1. `KORTIX_DESKTOP_DEFAULT_URL`, for local development.
2. `kortixDefaultUrl` baked into `package.json` at build time.
3. `https://kortix.com/workspaces`.

The source also documents `KORTIX_DESKTOP_URL` and the frontend URL menu as runtime override paths. `createInstanceStore` receives the user-data directory, the runtime URL override, and the computed default URL; it owns the saved frontend URL and URL precedence. [apps/desktop-electron/src/main.js:75-91]() [apps/desktop-electron/src/main.js:93-117]()

The build workflow bakes the target deployment URL into the app and assigns a distinct bundle ID for each channel, allowing dev, staging, and production installs to coexist. The shown workflow configures dev/staging URLs and IDs from the selected channel. [.github/workflows/desktop.yml:27-46]()

**Diagram: Frontend URL resolution and profile setup**

```mermaid
flowchart TD
    EnvDefault["KORTIX_DESKTOP_DEFAULT_URL"] --> Baked["bakedDefaultUrl()"]
    Baked --> Fallback["kortix.com/workspaces fallback"]
    Fallback --> Default["DEFAULT_URL"]
    Saved["Saved frontend URL"] --> Store["createInstanceStore"]
    EnvOverride["KORTIX_DESKTOP_URL"] --> Store
    Default --> Store
    UserData["KORTIX_DESKTOP_USER_DATA or app-specific userData"] --> Store
    Store --> AppURL["instanceStore.appUrl()"]
    AppURL --> Target["Loaded Kortix instance"]
```

Sources: `apps/desktop-electron/src/main.js:56-66`, `apps/desktop-electron/src/main.js:75-91`, `apps/desktop-electron/src/main.js:106-117`

### Authentication challenge boundary

`isAppOriginChallenge(authInfo)` compares the origin of a Basic Auth challenge with the configured app URL. It rejects challenges when the host does not match, and checks the effective port (explicit port or the HTTP/HTTPS default). The source comments explain the security intent: shared credentials must not be supplied to an iframe, sandbox preview, or unrelated attacker-controlled page that returns a Basic Auth challenge. [apps/desktop-electron/src/main.js:119-135]()

This is a specific boundary within the main process, not a general authentication mechanism for Kortix sessions. The supplied excerpt does not show the event handler that consumes this predicate, so its call path cannot be described further here. [apps/desktop-electron/src/main.js:119-135]()

Sources: `apps/desktop-electron/src/main.js`

## Desktop build, signing, and updates

### Dev and staging builds

The desktop workflow is intentionally separate from the fast dev deployment workflow because the Electron app changes less often and signed macOS/Windows builds require slower runners. Dev/staging desktop builds run only through manual `workflow_dispatch`; their selected channel determines the deployment URL and product name. [.github/workflows/desktop.yml:1-16]() [.github/workflows/desktop.yml:18-46]()

The build matrix includes macOS universal, Windows x64, and Linux x64. The artifact selections include installers and platform-specific update metadata; macOS additionally uploads the update ZIP and blockmaps, while Windows and Linux include their respective YAML metadata. The workflow comments state that the updater requires these metadata files to know what to fetch. [.github/workflows/desktop.yml:47-79]()

The workflow installs both the desktop Electron package and `@kortix/agent-tunnel`. It then stamps the bundled agent package version from the repository `VERSION` before packaging, because the shipped app restarts a service that reads its version from that package. [.github/workflows/desktop.yml:90-111]()

### Signing behavior

Signing credentials are read from AWS Secrets Manager through the `aws-env` action and are optional. The workflow describes the intended fallback: if signing material is unavailable, the build still produces an unsigned installer; when credentials are present, the platform can be signed, with macOS notarization also supported. Windows signing uses Microsoft Artifact Signing credentials. [.github/workflows/desktop.yml:113-150]()

The supplied workflow excerpt ends before the remainder of the build and publish jobs, so it does not establish the complete signing commands, updater configuration, or release-upload steps. [.github/workflows/desktop.yml:147-157]()

### Production release path

Production desktop installers are built separately by `deploy-prod.yml` and bundled into the unified `vX.Y.Z` GitHub Release. The production workflow’s documented release sequence also separates production publishing from dev/staging desktop builds. [.github/workflows/deploy-prod.yml:25-27]() [.github/workflows/desktop.yml:15-16]()

**Diagram: Desktop artifact lanes**

```mermaid
flowchart LR
    Dispatch["workflow_dispatch channel"] --> DesktopYml["desktop.yml"]
    DesktopYml --> Build["Platform build matrix"]
    Build --> Files["Installer plus update metadata"]
    Files --> DevStage["desktop-channel-latest prerelease"]
    ProdMerge["Merge to prod"] --> DeployProd["deploy-prod.yml"]
    DeployProd --> Release["Unified vX.Y.Z release with desktop installers"]
```

Sources: `.github/workflows/desktop.yml:1-16`, `.github/workflows/desktop.yml:18-25`, `.github/workflows/desktop.yml:47-79`, `.github/workflows/deploy-prod.yml:25-27`

## OpenTUI terminal client

The supplied file inventory identifies `apps/tui/src/index.tsx`, `apps/tui/src/app.tsx`, and feature modules for sidebar, terminal panel, session view, composer, and commands. It also identifies `apps/tui/src/keymap.ts`, `apps/tui/src/app-keys.ts`, and the `apps/tui/README.md` and `apps/tui/SPEC.md` documents. Their contents were not included, so this page cannot verify the TUI’s startup flow, OpenTUI APIs, session transport, keyboard behavior, or command semantics.

The dev deployment workflow documents a separate `kortix-tui` download set alongside the CLI binaries. This establishes that TUI binaries are part of the dev artifact publishing surface, but does not expose their build configuration or runtime behavior. [.github/workflows/deploy-dev.yml:20-22]()

Sources: `.github/workflows/deploy-dev.yml`

## Rust capture app

The supplied file inventory identifies capture code under `apps/capture/src/memory/`, including `ui/api.rs`, `settings.rs`, and `sync/mod.rs`, plus `apps/capture/ui/memory/app.js`. It also names `.github/workflows/capture-build.yml` and capture release documentation. Their contents were not supplied, so the Rust application architecture, memory data model, synchronization protocol, UI/API boundary, permissions, and signing or packaging details cannot be established here.

Sources: `apps/capture/src/memory/ui/api.rs`, `apps/capture/src/memory/settings.rs`, `apps/capture/src/memory/sync/mod.rs`, `apps/capture/ui/memory/app.js`, `.github/workflows/capture-build.yml`

## Chrome extension and white-label apps

No Chrome extension source files or white-label app source contents were supplied. Consequently, implementation details such as extension permissions, browser-to-API data flow, authentication storage, branding configuration, build variants, or deployment routing cannot be documented from this source set.

Sources: No source contents for these surfaces were included in the supplied material.

## Verification and CI boundaries

The CI workflow has a dedicated `desktop` path filter for `apps/desktop-electron/**`; desktop changes therefore participate in change detection. The workflow comments explicitly state that the desktop app does not run a TypeScript typecheck in this CI pipeline. [.github/workflows/ci.yml:24-50]() [.github/workflows/ci.yml:93-96]()

A browser desktop-parity spec defines the web journeys unless `E2E_DESKTOP_NATIVE` is set to `"1"`. Its comments say the corresponding desktop spec runs the same journeys as the desktop app. This is evidence of a shared parity test suite, but the supplied file does not include the journey definitions or the native spec implementation. [tests/e2e/specs/27-desktop-parity.spec.ts:1-6]()

Sources: `.github/workflows/ci.yml`, `tests/e2e/specs/27-desktop-parity.spec.ts`

---

# Page: Infrastructure & Deployment

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)

</details>



## Purpose & Scope

This page serves as the parent overview for Kortix CompanyOS infrastructure, CI/CD orchestration, cloud topology, security guards, and self-hosting capabilities. CompanyOS operates across multiple environments—development (`dev`), staging (`staging`), and production (`prod`)—utilizing GitHub Actions pipelines, Amazon ECS Fargate clusters, Cloudflare edge workers, and Docker-based self-hosting assets. 

The architecture isolates release candidate promotion, ensures stringent validation gates before infrastructure or container rollout, and provides containerized components for on-premise deployments. Below is a high-level summary of the infrastructure domains. For comprehensive technical specifications, refer to the child pages linked in each section.

```mermaid
graph TD
    title "Deployment & Promotion Pipeline Flow"
    DevWorkflow[".github/workflows/deploy-dev.yml"] -->|Builds & Deploys| DevECS["dev-api.kortix.com (ECS Fargate)"]
    StagingBuild[".github/workflows/build-staging.yml"] --> StagingDeploy[".github/workflows/deploy-staging.yml"]
    StagingDeploy -->|Rolls Out| StagingECS["staging-api-euw2.kortix.com (ECS Fargate)"]
    PromoteWorkflow[".github/workflows/promote.yml"] -->|Creates Release PR| ProdWorkflow[".github/workflows/deploy-prod.yml"]
    ProdWorkflow -->|Applies Terraform & Rolls| ProdECS["api.kortix.com (ECS Fargate)"]
```

Sources: [.github/workflows/deploy-dev.yml:1-50](), [.github/workflows/deploy-staging.yml:1-46](), [.github/workflows/promote.yml:1-30](), [.github/workflows/deploy-prod.yml:1-35]()

---

## 7.1. CI/CD Pipelines

The CI/CD subsystem coordinates automated testing, container image construction, version derivation, and environment promotion. Pull request validation is enforced through `.github/workflows/ci.yml`, which evaluates path filters to trigger targeted build and test closures [.github/workflows/ci.yml:25-50](). 

Container builds are handled natively across architectures (such as `amd64` and `arm64`) using optimized Docker Buildx registry caching [/.github/workflows/build-staging.yml:13-42](). Deployments to development are triggered via manual workflow dispatches [.github/workflows/deploy-dev.yml:32-40](), staging deploys follow successful staging artifact builds [.github/workflows/deploy-staging.yml:10-21](), and production releases are review-gated via promotion workflows [.github/workflows/promote.yml:3-15]() before deployment execution [.github/workflows/deploy-prod.yml:3-33]().

For details, see [CI/CD Pipelines](#7.1).

Sources: [.github/workflows/ci.yml:25-50](), [/.github/workflows/build-staging.yml:13-42](), [.github/workflows/deploy-dev.yml:32-40](), [.github/workflows/deploy-staging.yml:10-21](), [.github/workflows/promote.yml:3-15](), [.github/workflows/deploy-prod.yml:3-33]()

---

## 7.2. Terraform & Cloud Topology

Cloud infrastructure is defined via Infrastructure as Code (IaC) using modular Terraform roots corresponding to specific environments and regions (e.g., `staging-eu-west-2`) [/.github/workflows/deploy-staging.yml:120](). The topology provisions Amazon ECS Fargate services for backend APIs and gateways, managed database instances, and IAM roles secured via OIDC assume-role configurations [.github/workflows/deploy-prod.yml:52-55]().

At the edge, Cloudflare workers act as API routers (`infra/cloudflare/workers/api-router`) directing ingress traffic between backend origins (`api.kortix.com`, `gateway.kortix.com`) and frontend hosting providers [.github/workflows/deploy-dev.yml:13-16](), [.github/workflows/deploy-prod.yml:29-32]().

```mermaid
graph TD
    title "Cloud Topology and Edge Routing Architecture"
    Client["Client App / Browser"] -->|Requests| CloudflareWorker["Cloudflare api-router Worker"]
    CloudflareWorker -->|Routes API| ECSApi["ECS Fargate: kortix-api"]
    CloudflareWorker -->|Routes Gateway| ECSGateway["ECS Fargate: kortix-gateway"]
    CloudflareWorker -->|Routes Web| Vercel["Vercel Frontend / ECS Web"]
    TerraformRoot["infra/terraform/environments/prod"] -->|Provisions| ECSApi
    TerraformRoot -->|Provisions| ECSGateway
```

For details, see [Terraform & Cloud Topology](#7.2).

Sources: [.github/workflows/deploy-dev.yml:13-19](), [.github/workflows/deploy-prod.yml:29-34](), [.github/workflows/deploy-staging.yml:118-125]()

---

## 7.3. Security, Secrets & Compliance Guards

Security and compliance are enforced across the repository lifecycle through automated scanning and encryption mechanisms. Secrets are managed using encrypted configuration bundles (`dotenvx`), while GitHub Actions and pre-commit hooks incorporate secret scanners (`gitleaks`), dependency analyzers (`trivy`), and static analysis (`CodeQL`) to catch vulnerabilities prior to code merging. Compliance monitoring scripts ensure that access boundaries, role assumptions, and environment variable synchronization adhere to strict SOC 2 baselines.

For details, see [Security, Secrets & Compliance Guards](#7.3).

Sources: [.github/workflows/deploy-prod.yml:52-55](), [.github/workflows/deploy-staging.yml:147-166]()

---

## 7.4. Self-Hosting

CompanyOS provides first-class self-hosting assets for enterprise customers and developers looking to run instances independently of Kortix cloud infrastructure. The self-hosting bundle includes Docker Compose manifests, Caddy reverse-proxy configurations, automated updater scripts, and CLI integration commands (`kortix self-host`) [.github/workflows/ci.yml:96-108](). These assets configure isolated database schemas, local runtime execution environments, and internal secret registries.

For details, see [Self-Hosting](#7.4).

Sources: [.github/workflows/ci.yml:96-108]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-28T041846Z-admit-a-preview-suite-only-when-the-shared-pool-and-managed.md](.agents/skills/learnings/entries/2026-09-28T041846Z-admit-a-preview-suite-only-when-the-shared-pool-and-managed.md)
- [.agents/skills/learnings/entries/2026-09-28T202530Z-a-rollout-wait-succeeds-only-on-the-task-definition-it-regis.md](.agents/skills/learnings/entries/2026-09-28T202530Z-a-rollout-wait-succeeds-only-on-the-task-definition-it-regis.md)
- [.agents/skills/learnings/entries/2026-11-01T002027Z-never-roll-an-ecs-service-from-a-laptop-while-a-deploy-workf.md](.agents/skills/learnings/entries/2026-11-01T002027Z-never-roll-an-ecs-service-from-a-laptop-while-a-deploy-workf.md)
- [.github/actions/aws-env/action.yml](.github/actions/aws-env/action.yml)
- [.github/actions/aws-env/fetch.sh](.github/actions/aws-env/fetch.sh)
- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/configure-preview-edge.yml](.github/workflows/configure-preview-edge.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-preview.yml](.github/workflows/deploy-preview.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/ecs-scale.yml](.github/workflows/ecs-scale.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [.github/workflows/rollback-prod.yml](.github/workflows/rollback-prod.yml)
- [apps/api/src/platform/providers/platinum-list-managed.test.ts](apps/api/src/platform/providers/platinum-list-managed.test.ts)
- [apps/api/src/worker/README.md](apps/api/src/worker/README.md)
- [apps/api/src/worker/runtime/heartbeat.test.ts](apps/api/src/worker/runtime/heartbeat.test.ts)
- [apps/api/src/worker/runtime/heartbeat.ts](apps/api/src/worker/runtime/heartbeat.ts)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [infra/scripts/ecs-deploy.sh](infra/scripts/ecs-deploy.sh)
- [infra/scripts/test-ecs-preview-runtime.py](infra/scripts/test-ecs-preview-runtime.py)
- [infra/terraform/environments/dev-us-east-2/README.md](infra/terraform/environments/dev-us-east-2/README.md)
- [infra/terraform/environments/dev-us-east-2/main.tf](infra/terraform/environments/dev-us-east-2/main.tf)
- [infra/terraform/environments/dev-us-east-2/tests/internal_tags.tftest.hcl](infra/terraform/environments/dev-us-east-2/tests/internal_tags.tftest.hcl)
- [infra/terraform/environments/dev-us-east-2/variables.tf](infra/terraform/environments/dev-us-east-2/variables.tf)
- [infra/terraform/environments/region-map.json](infra/terraform/environments/region-map.json)
- [infra/terraform/environments/staging-eu-west-2/README.md](infra/terraform/environments/staging-eu-west-2/README.md)
- [infra/terraform/environments/staging-eu-west-2/main.tf](infra/terraform/environments/staging-eu-west-2/main.tf)
- [infra/terraform/environments/staging-eu-west-2/variables.tf](infra/terraform/environments/staging-eu-west-2/variables.tf)
- [infra/terraform/scripts/test_internal_tag_boundary.py](infra/terraform/scripts/test_internal_tag_boundary.py)
- [infra/terraform/security-baseline/github-repos.tf](infra/terraform/security-baseline/github-repos.tf)
- [tests/bin/preview-stack.ts](tests/bin/preview-stack.ts)
- [tests/bin/sandbox-preview.ts](tests/bin/sandbox-preview.ts)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)
- [tests/src/core/preview-reaper-io.ts](tests/src/core/preview-reaper-io.ts)
- [tests/src/core/preview-session-reaper.ts](tests/src/core/preview-session-reaper.ts)
- [tests/src/core/preview-stack.ts](tests/src/core/preview-stack.ts)
- [tests/src/core/sandbox-preview-providers.ts](tests/src/core/sandbox-preview-providers.ts)
- [tests/src/core/sandbox-preview.ts](tests/src/core/sandbox-preview.ts)
- [tests/unit/announce-dev-live.test.ts](tests/unit/announce-dev-live.test.ts)
- [tests/unit/aws-env-action.test.ts](tests/unit/aws-env-action.test.ts)
- [tests/unit/deploy-concurrency.test.ts](tests/unit/deploy-concurrency.test.ts)
- [tests/unit/deploy-dev-changes.test.ts](tests/unit/deploy-dev-changes.test.ts)
- [tests/unit/ecs-deploy-environment.test.ts](tests/unit/ecs-deploy-environment.test.ts)
- [tests/unit/ecs-deploy-worker.test.ts](tests/unit/ecs-deploy-worker.test.ts)
- [tests/unit/ecs-stabilize-budget.test.ts](tests/unit/ecs-stabilize-budget.test.ts)
- [tests/unit/preview-session-reaper.test.ts](tests/unit/preview-session-reaper.test.ts)
- [tests/unit/preview-session-teardown.test.ts](tests/unit/preview-session-teardown.test.ts)
- [tests/unit/preview-stack.test.ts](tests/unit/preview-stack.test.ts)
- [tests/unit/sandbox-preview.test.ts](tests/unit/sandbox-preview.test.ts)

</details>



## Purpose and Scope
The Kortix CompanyOS CI/CD infrastructure manages automated testing, artifact building, infrastructure provisioning, and multi-stage deployments across Development, Preview, Staging, and Production environments. It also handles database migrations, cross-compiled CLI utilities, and Desktop Electron shell releases. 

---

## 1. CI/CD Architecture & Promotion Lifecycle

The promotion lifecycle moves code from pull requests into the `dev` branch, up through review-gated staging validation, and finally to production via audited release paths.

```mermaid
graph TD
    sub5["GitHub Pull Request"] -->|"push/PR to dev"| sub6["CI Gate (.github/workflows/ci.yml)"]
    sub6 -->|"Manual Dispatch"| sub1["Deploy Dev (.github/workflows/deploy-dev.yml)"]
    sub1 -->|"dispatch promote.yml"| sub2["Promote to Production (.github/workflows/promote.yml)"]
    sub2 -->|"Build Staging Artifacts"| sub3["Deploy Staging (.github/workflows/deploy-staging.yml)"]
    sub3 -->|"Verify Staging /health"| sub4["Deploy Prod (.github/workflows/deploy-prod.yml)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level deployment and promotion pipeline mapping natural language gates to workflow files.*

Sources: [.github/workflows/deploy-dev.yml:1-31](), [.github/workflows/deploy-prod.yml:1-33](), [.github/workflows/promote.yml:1-42](), [.github/workflows/ci.yml:1-24]()

---

## 2. Continuous Integration & PR Quality Gates

Pull requests into protected branches are evaluated by the primary CI workflow [.github/workflows/ci.yml:1-24](). To optimize CI execution time and respect compute quotas, a change-detection filter (`changes` job) inspects file paths using `dorny/paths-filter` [.github/workflows/ci.yml:39-53]() to skip unrelated test and build jobs.

```mermaid
graph TD
    sub7["git push / PR"] --> sub8["changes job (dorny/paths-filter)"]
    sub8 -->|"frontend/** changes"| sub9["frontend-build (.github/workflows/ci.yml)"]
    sub8 -->|"apps/cli/** changes"| sub10["CLI Integration Checks"]
    sub8 -->|"apps/kortix-sandbox-agent-server/**"| sub11["Sandbox Daemon Quality Gates"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Path-filtered execution graph for CI validation steps.*

The `frontend-build` job runs dependency installation via `pnpm install --frozen-lockfile` [.github/workflows/ci.yml:138-140](), executes ESLint checks [.github/workflows/ci.yml:145-146](), validates internationalization catalogs [.github/workflows/ci.yml:148-149](), and compiles Next.js builds utilizing Turbopack filesystem caching [.github/workflows/ci.yml:151-162]().

Sources: [.github/workflows/ci.yml:1-163]()

---

## 3. Development Environment Pipeline

Development deployments are handled by `deploy-dev.yml` [.github/workflows/deploy-dev.yml:1-32](). Unlike production pipelines, `dev` deployments are triggered explicitly via `workflow_dispatch` to conserve CI minutes [.github/workflows/deploy-dev.yml:33-40]().

* **Concurrency Management**: The concurrency group `deploy-dev` enforces `cancel-in-progress: false` [.github/workflows/deploy-dev.yml:72-74](). This prevents long-running database migrations or image builds from being aborted mid-run, ensuring data integrity (e.g., preventing invalid concurrent database indexes) [.github/workflows/deploy-dev.yml:67-71]().
* **Change Detection**: The `detect-changes` job compares modified files against the active commit serving each surface's `/health` endpoint [.github/workflows/deploy-dev.yml:78-94](), building only stale containers.
* **Version Tagging**: Dev builds derive their version dynamically from the latest published semver release tag, appending the current commit hash prefix (`<next>-dev.<sha8>`) [.github/workflows/deploy-dev.yml:9-11, 108-123]().

Sources: [.github/workflows/deploy-dev.yml:1-130]()

---

## 4. Preview Environments & PR Sandboxes

Pull request previews are managed via `deploy-preview.yml` on `pull_request_target` events [.github/workflows/deploy-preview.yml:1-15]() and scheduled cleanups [.github/workflows/deploy-preview.yml:38-41]().

* **Authorization and Security**: To prevent unauthorized execution of attacker-controlled PR code with write credentials, the `authorize` job verifies repository writer/maintainer permissions for the actor before resolving the exact pull request head SHA [.github/workflows/deploy-preview.yml:53-98]().
* **Runtime Sandbox Configuration**: Previews run on Platinum provisioned sandboxes executing a self-host distribution stack (PostgreSQL, Supabase, and Mailpit) [infra/scripts/test-ecs-preview-runtime.py:11-19]().
* **Worker & Reaper Management**: Helper utilities defined in `tests/src/core/preview-stack.ts` configure environment limits, instance scoping (`KORTIX_INSTANCE_ID`), and maintenance workers [tests/src/core/preview-stack.ts:34-83]() while Caddy edge routing handles swap tolerance during rolling container updates [tests/src/core/preview-stack.ts:133-153]().

Sources: [.github/workflows/deploy-preview.yml:1-156](), [tests/src/core/preview-stack.ts:1-164](), [infra/scripts/test-ecs-preview-runtime.py:1-141]()

---

## 5. Staging & Production Promotion Flow

Production releases are strictly gated and managed through promotion workflows [.github/workflows/promote.yml:1-42]() and deployment automation [.github/workflows/deploy-prod.yml:1-33]().

1. **Promotion Planning (`promote.yml`)**: A manual dispatch targets a `dev` SHA or staging reference, cutting a release branch (`promote/dev-<sha10>`) and opening a pull request into `staging` [.github/workflows/promote.yml:43-134]().
2. **Staging Deployment (`deploy-staging.yml`)**: Builds container image sets, applies staging Terraform specifications under `infra/terraform/environments/staging-eu-west-2` [.github/workflows/deploy-staging.yml:111-127](), and synchronizes secret bundles (`kortix-staging-env`) [.github/workflows/deploy-staging.yml:147-166]().
3. **Production Deployment (`deploy-prod.yml`)**: Triggered upon merging the release pull request into the `prod` branch [.github/workflows/deploy-prod.yml:34-46](). It retags staging multi-arch images to clean semantic version tags (`vX.Y.Z`), executes ECS Fargate backend deployments, and runs `verify-live-version` checks against public API origins before publishing GitHub Releases and updating Vercel frontends [.github/workflows/deploy-prod.yml:9-32]().

Sources: [.github/workflows/promote.yml:1-144](), [.github/workflows/deploy-staging.yml:1-166](), [.github/workflows/deploy-prod.yml:1-139]()

---

## 6. Desktop & Mobile Release Pipelines

Desktop (Electron) builds are isolated from standard CI/CD and web deployment pipelines to protect expensive macOS and Windows runner quotas [.github/workflows/desktop.yml:1-17]().

* **Manual Dispatch & Channels**: Triggered via `workflow_dispatch`, developers select deployment targets (`dev` or `staging`) [.github/workflows/desktop.yml:18-26](). 
* **Environment Configuration & Bundle IDs**: Electron builds inject target configurations such as `DESKTOP_URL` (pointing to `https://<channel>.kortix.com/workspaces`) and distinct bundle identifiers (`com.kortix.desktop.<channel>`) to allow side-by-side installations [.github/workflows/desktop.yml:42-46]().
* **Code Signing & Notarization**: Secure signing materials (Apple certificates, Azure Code Signing credentials for Windows via `apps/desktop-electron/scripts/sign-windows-azure.js`) are fetched dynamically from AWS Secrets Manager using IAM OIDC federation [.github/workflows/desktop.yml:113-146](). If credentials are absent, the build falls back gracefully to produce unsigned installers [.github/workflows/desktop.yml:147-152]().

Sources: [.github/workflows/desktop.yml:1-157]()

---

# Page: Terraform & Cloud Topology

# Terraform & Cloud Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/kortix-rollback/SKILL.md](.agents/skills/kortix-rollback/SKILL.md)
- [.agents/skills/learnings/entries/2026-11-07T232324Z-turn-off-a-vercel-git-deploy-in-the-project-not-with-a-scrip.md](.agents/skills/learnings/entries/2026-11-07T232324Z-turn-off-a-vercel-git-deploy-in-the-project-not-with-a-scrip.md)
- [.agents/skills/learnings/entries/2026-11-10T135209Z-build-the-vercel-frontend-on-a-github-runner-and-upload-it-p.md](.agents/skills/learnings/entries/2026-11-10T135209Z-build-the-vercel-frontend-on-a-github-runner-and-upload-it-p.md)
- [.github/workflows/drata-compliance.yml](.github/workflows/drata-compliance.yml)
- [.github/workflows/terraform-apply-global.yml](.github/workflows/terraform-apply-global.yml)
- [.github/workflows/terraform-apply.yml](.github/workflows/terraform-apply.yml)
- [apps/api/src/llm-gateway/hooks.otel.test.ts](apps/api/src/llm-gateway/hooks.otel.test.ts)
- [apps/web/src/app/(system)/api/maintenance/route.ts](apps/web/src/app/(system)/api/maintenance/route.ts)
- [apps/web/src/components/announcements/maintenance-banner-host.tsx](apps/web/src/components/announcements/maintenance-banner-host.tsx)
- [apps/web/src/hooks/edge-flags/index.test.ts](apps/web/src/hooks/edge-flags/index.test.ts)
- [apps/web/src/hooks/edge-flags/index.ts](apps/web/src/hooks/edge-flags/index.ts)
- [apps/web/src/lib/maintenance-client.test.ts](apps/web/src/lib/maintenance-client.test.ts)
- [apps/web/src/lib/maintenance-client.ts](apps/web/src/lib/maintenance-client.ts)
- [apps/web/src/lib/maintenance-store.test.ts](apps/web/src/lib/maintenance-store.test.ts)
- [apps/web/src/lib/maintenance-store.ts](apps/web/src/lib/maintenance-store.ts)
- [apps/web/vercel.json](apps/web/vercel.json)
- [infra/cloudflare/workers/api-router/worker.mjs](infra/cloudflare/workers/api-router/worker.mjs)
- [infra/cloudflare/workers/api-router/worker.test.mjs](infra/cloudflare/workers/api-router/worker.test.mjs)
- [infra/cloudflare/workers/api-router/wrangler.toml](infra/cloudflare/workers/api-router/wrangler.toml)
- [infra/scripts/vercel-deploy-prebuilt.sh](infra/scripts/vercel-deploy-prebuilt.sh)
- [infra/terraform/README.md](infra/terraform/README.md)
- [infra/terraform/compliance-monitoring/README.md](infra/terraform/compliance-monitoring/README.md)
- [infra/terraform/compliance-monitoring/alb-alarm-reconciler.tf](infra/terraform/compliance-monitoring/alb-alarm-reconciler.tf)
- [infra/terraform/compliance-monitoring/backend.tf](infra/terraform/compliance-monitoring/backend.tf)
- [infra/terraform/compliance-monitoring/compliance-alerts-logger.tf](infra/terraform/compliance-monitoring/compliance-alerts-logger.tf)
- [infra/terraform/compliance-monitoring/ec2-cpu-reconciler.tf](infra/terraform/compliance-monitoring/ec2-cpu-reconciler.tf)
- [infra/terraform/compliance-monitoring/functions/alb_alarm_reconciler.py](infra/terraform/compliance-monitoring/functions/alb_alarm_reconciler.py)
- [infra/terraform/compliance-monitoring/functions/ec2_cpu_alarm_reconciler.py](infra/terraform/compliance-monitoring/functions/ec2_cpu_alarm_reconciler.py)
- [infra/terraform/compliance-monitoring/functions/test_alb_alarm_reconciler.py](infra/terraform/compliance-monitoring/functions/test_alb_alarm_reconciler.py)
- [infra/terraform/compliance-monitoring/functions/test_ec2_cpu_alarm_reconciler.py](infra/terraform/compliance-monitoring/functions/test_ec2_cpu_alarm_reconciler.py)
- [infra/terraform/compliance-monitoring/monitoring.tf](infra/terraform/compliance-monitoring/monitoring.tf)
- [infra/terraform/compliance-monitoring/providers.tf](infra/terraform/compliance-monitoring/providers.tf)
- [infra/terraform/compliance-monitoring/reconciler-health.tf](infra/terraform/compliance-monitoring/reconciler-health.tf)
- [infra/terraform/compliance-monitoring/scripts/import-live.sh](infra/terraform/compliance-monitoring/scripts/import-live.sh)
- [infra/terraform/compliance-monitoring/use2-security.tf](infra/terraform/compliance-monitoring/use2-security.tf)
- [infra/terraform/compliance-monitoring/velero.tf](infra/terraform/compliance-monitoring/velero.tf)
- [infra/terraform/environments/dev-us-east-2/outputs.tf](infra/terraform/environments/dev-us-east-2/outputs.tf)
- [infra/terraform/environments/prod/main.tf](infra/terraform/environments/prod/main.tf)
- [infra/terraform/environments/prod/outputs.tf](infra/terraform/environments/prod/outputs.tf)
- [infra/terraform/environments/prod/variables.tf](infra/terraform/environments/prod/variables.tf)
- [infra/terraform/environments/staging-eu-west-2/outputs.tf](infra/terraform/environments/staging-eu-west-2/outputs.tf)
- [infra/terraform/modules/capture-store/main.tf](infra/terraform/modules/capture-store/main.tf)
- [infra/terraform/modules/ecs-api/README.md](infra/terraform/modules/ecs-api/README.md)
- [infra/terraform/modules/ecs-api/main.tf](infra/terraform/modules/ecs-api/main.tf)
- [infra/terraform/modules/ecs-api/tests/worker.tftest.hcl](infra/terraform/modules/ecs-api/tests/worker.tftest.hcl)
- [infra/terraform/modules/ecs-api/variables.tf](infra/terraform/modules/ecs-api/variables.tf)
- [infra/terraform/scripts/test_reconciler_iam_coverage.py](infra/terraform/scripts/test_reconciler_iam_coverage.py)
- [infra/terraform/scripts/test_web_waf_associations.py](infra/terraform/scripts/test_web_waf_associations.py)
- [infra/terraform/security-baseline/README.md](infra/terraform/security-baseline/README.md)
- [infra/terraform/security-baseline/backend.tf](infra/terraform/security-baseline/backend.tf)
- [infra/terraform/security-baseline/guardduty-alerting.tf](infra/terraform/security-baseline/guardduty-alerting.tf)
- [infra/terraform/security-baseline/iam-gha-ecs-deploy.tf](infra/terraform/security-baseline/iam-gha-ecs-deploy.tf)
- [infra/terraform/security-baseline/iam-gha-tf-apply.tf](infra/terraform/security-baseline/iam-gha-tf-apply.tf)
- [infra/terraform/security-baseline/iam-groups.tf](infra/terraform/security-baseline/iam-groups.tf)
- [infra/terraform/security-baseline/imports.tf](infra/terraform/security-baseline/imports.tf)
- [infra/terraform/security-baseline/main.tf](infra/terraform/security-baseline/main.tf)
- [infra/terraform/security-baseline/patch-management.tf](infra/terraform/security-baseline/patch-management.tf)
- [infra/terraform/security-baseline/providers.tf](infra/terraform/security-baseline/providers.tf)
- [infra/terraform/security-baseline/root-account-alerting.tf](infra/terraform/security-baseline/root-account-alerting.tf)
- [packages/db/backfill-grandfathered-migrations.json](packages/db/backfill-grandfathered-migrations.json)
- [packages/llm-gateway/src/resilience/retry.ts](packages/llm-gateway/src/resilience/retry.ts)
- [tests/unit/prod-deploy-trust.test.ts](tests/unit/prod-deploy-trust.test.ts)
- [tests/unit/staging-secret-workflow.test.ts](tests/unit/staging-secret-workflow.test.ts)
- [tests/unit/staging-vercel-build-env.test.ts](tests/unit/staging-vercel-build-env.test.ts)
- [tests/unit/vercel-deploy-prebuilt.test.ts](tests/unit/vercel-deploy-prebuilt.test.ts)
- [tests/unit/web-ecs-workflow.test.ts](tests/unit/web-ecs-workflow.test.ts)

</details>



## Purpose and scope

Section 7.2 describes the AWS Terraform stacks and reusable ECS service module, the environment-level topology, account security controls, regional compliance monitoring, and the Cloudflare `api-router` Worker that fronts the API and gateway. This page focuses on infrastructure ownership and traffic/control flow; it does not cover the full CI/CD release process. [infra/terraform/modules/ecs-api/main.tf:1-8]() [infra/terraform/security-baseline/README.md:1-5]() [infra/terraform/compliance-monitoring/README.md:1-5]() [infra/cloudflare/workers/api-router/worker.mjs:1-14]()

Sources: [infra/terraform/modules/ecs-api/main.tf:1-8]() [infra/terraform/security-baseline/README.md:1-5]() [infra/terraform/compliance-monitoring/README.md:1-5]() [infra/cloudflare/workers/api-router/worker.mjs:1-14]()

## Architecture at a glance

The production API root composes `modules/network`, `modules/acm-cloudflare`, and `modules/ecs-api`; it also provisions supporting stores for project snapshots, audit archives, and Kortix Capture. The production root defaults to `eu-west-2`, and validates that `database_region` matches `aws_region`. [infra/terraform/environments/prod/main.tf:62-81]() [infra/terraform/environments/prod/main.tf:98-137]() [infra/terraform/environments/prod/variables.tf:1-23]()

The Cloudflare Worker chooses the API or gateway service by hostname and selects each service’s origin independently. Its environment bindings map production to `ecs-fargate`, staging to `eu-west-2`, and dev to `us-east-2`. [infra/cloudflare/workers/api-router/worker.mjs:1-14]() [infra/cloudflare/workers/api-router/wrangler.toml:41-47]() [infra/cloudflare/workers/api-router/wrangler.toml:67-74]() [infra/cloudflare/workers/api-router/wrangler.toml:84-91]()

**Diagram: Environment and edge-routing map**

Sources: [infra/cloudflare/workers/api-router/worker.mjs:1-14]() [infra/cloudflare/workers/api-router/wrangler.toml:26-38]() [infra/cloudflare/workers/api-router/wrangler.toml:41-47]() [infra/cloudflare/workers/api-router/wrangler.toml:57-74]() [infra/cloudflare/workers/api-router/wrangler.toml:76-91]() [infra/terraform/environments/prod/main.tf:62-81]()

```mermaid
flowchart LR
    ProdAPI["api.kortix.com"] --> RouterProd["api-kortix-router"]
    ProdGateway["gateway.kortix.com"] --> RouterProd
    RouterProd --> ProdAPIOrigin["BACKEND_ECS_FARGATE"]
    RouterProd --> ProdGatewayOrigin["GATEWAY_BACKEND_ECS_FARGATE"]

    StagingAPI["staging-api.kortix.com"] --> RouterStaging["staging-api-kortix-router"]
    StagingGateway["gateway-staging.kortix.com"] --> RouterStaging
    RouterStaging --> StagingAPIOrigin["BACKEND_EU_WEST_2"]
    RouterStaging --> StagingGatewayOrigin["GATEWAY_BACKEND_EU_WEST_2"]

    DevAPI["dev-api.kortix.com"] --> RouterDev["dev-api-kortix-router"]
    DevGateway["gateway-dev.kortix.com"] --> RouterDev
    RouterDev --> DevAPIOrigin["BACKEND_US_EAST_2"]
    RouterDev --> DevGatewayOrigin["GATEWAY_BACKEND_US_EAST_2"]

    ProdAPIOrigin --> ECSAPI["modules/ecs-api"]
    StagingAPIOrigin --> ECSAPI
    DevAPIOrigin --> ECSAPI
```

**Natural-language-to-code map:** public names and configuration bindings map to Terraform roots and reusable modules. The production root instantiates the network, ACM, and API modules; the Worker configuration identifies the per-environment hostnames and origin bindings. [infra/terraform/environments/prod/main.tf:62-81]() [infra/terraform/environments/prod/main.tf:139-167]() [infra/cloudflare/workers/api-router/wrangler.toml:26-47]() [infra/cloudflare/workers/api-router/wrangler.toml:57-91]()

**Diagram: Infrastructure names to implementation entities**

Sources: [infra/terraform/environments/prod/main.tf:62-81]() [infra/terraform/environments/prod/main.tf:98-167]() [infra/cloudflare/workers/api-router/wrangler.toml:26-47]() [infra/cloudflare/workers/api-router/wrangler.toml:57-91]()

```mermaid
flowchart TB
    PublicName["api.kortix.com"] --> WorkerName["api-kortix-router"]
    PublicName2["gateway.kortix.com"] --> WorkerName
    WorkerName --> ActiveVar["ACTIVE_BACKEND"]
    WorkerName --> GatewayActiveVar["GATEWAY_ACTIVE_BACKEND"]
    ActiveVar --> BackendBinding["BACKEND_ECS_FARGATE"]
    GatewayActiveVar --> GatewayBinding["GATEWAY_BACKEND_ECS_FARGATE"]

    BackendBinding --> ProdRoot["environments/prod/main.tf"]
    ProdRoot --> NetworkModule["modules/network"]
    ProdRoot --> AcmModule["modules/acm-cloudflare"]
    ProdRoot --> ApiModule["modules/ecs-api"]
    ProdRoot --> SnapshotModule["modules/project-snapshots-bucket"]
    ProdRoot --> ArchiveModule["modules/audit-archive-bucket"]
    ProdRoot --> CaptureModule["modules/capture-store"]
```

Sources: [infra/terraform/environments/prod/main.tf:62-81]() [infra/terraform/environments/prod/main.tf:98-167]() [infra/cloudflare/workers/api-router/wrangler.toml:26-47]()

## Terraform roots and environment topology

### API environments

The production API root sets `local.name` to `kortix-prod`, derives its DNS record name from `api_domain`, and supplies Terraform tags identifying the environment, service, and manager. It composes a two-AZ network with a NAT gateway per AZ, an ACM certificate module, and the `ecs-api` module. [infra/terraform/environments/prod/main.tf:39-81]()

The production API uses the `kortix-prod-env` Secrets Manager secret as its environment source, passes the secret ARN to `ecs-api`, and configures `/health/ready` as its health-check path. It also sets `LLM_GATEWAY_PROXY_TARGET` from the configured gateway domain. [infra/terraform/environments/prod/main.tf:83-96]() [infra/terraform/environments/prod/main.tf:139-167]()

Production’s `aws_region` and `database_region` both default to `eu-west-2`; Terraform validation rejects a mismatch. The production API root’s comments describe an ALB in front of ECS tasks, tasks in egress subnets, and Cloudflare-facing public routing. [infra/terraform/environments/prod/variables.tf:1-23]() [infra/terraform/environments/prod/main.tf:1-10]()

The router config assigns production `ACTIVE_BACKEND = "ecs-fargate"` and maps its API and gateway bindings to their respective `api-ecs-fargate.kortix.com` and `gateway-ecs-fargate.kortix.com` origins. Staging uses `eu-west-2` bindings; dev uses `us-east-2` bindings. [infra/cloudflare/workers/api-router/wrangler.toml:41-47]() [infra/cloudflare/workers/api-router/wrangler.toml:67-74]() [infra/cloudflare/workers/api-router/wrangler.toml:84-91]()

### Web ECS services

The web ECS migration tests describe distinct Terraform roots for dev, staging, and production web services. Dev’s `dev-web-us-east-2` root uses a `web` container, `/api/health` health check, and disables Postgres egress; the test also checks that this Terraform root does not claim the `dev` DNS record. [tests/unit/web-ecs-workflow.test.ts:70-83]()

The staging web root uses the `kortix-staging-euw2-web` service and `staging-fe-ecs.kortix.com` domain, with autoscaling from 2 to 12 tasks. Production uses `kortix-prod-web`, also with 2–12 task capacity, and disables Fargate Spot. The tests assert that staging and production use non-Spot capacity. [tests/unit/web-ecs-workflow.test.ts:85-122]()

| Environment | Terraform root represented in tests | Service or domain details |
|---|---|---|
| Dev | `infra/terraform/environments/dev-web-us-east-2/main.tf` | Service container `web`; health path `/api/health`; Postgres egress disabled. [tests/unit/web-ecs-workflow.test.ts:70-83]() |
| Staging | `infra/terraform/environments/staging-web-eu-west-2/main.tf` | Service `kortix-staging-euw2-web`; domain `staging-fe-ecs.kortix.com`; capacity 2–12. [tests/unit/web-ecs-workflow.test.ts:85-97]() |
| Production | `infra/terraform/environments/prod-web/main.tf` | Service `kortix-prod-web`; capacity 2–12; Fargate Spot disabled. [tests/unit/web-ecs-workflow.test.ts:99-105]() |

Sources: [infra/terraform/environments/prod/main.tf:1-10]() [infra/terraform/environments/prod/main.tf:39-81]() [infra/terraform/environments/prod/main.tf:83-96]() [infra/terraform/environments/prod/main.tf:139-167]() [infra/terraform/environments/prod/variables.tf:1-23]() [infra/cloudflare/workers/api-router/wrangler.toml:41-91]() [tests/unit/web-ecs-workflow.test.ts:70-122]()

## Reusable ECS API module

### Inputs, task environment, and capacity strategy

`modules/ecs-api` is documented as a reusable Fargate service behind an ALB. Its inputs include VPC and subnet identifiers, a container image, environment values and secrets, and an ACM certificate; the module’s output includes the ALB DNS name. [infra/terraform/modules/ecs-api/main.tf:1-8]()

The module’s `local.environment` merges caller-provided variables with `PORT`, set from `container_port`. The variables define the container image, port, name, plain environment map, secret map, and health-check path. The default container port is `8000`, the default health path is `/health/ready`, and the default task sizing is 512 CPU units and 1024 MiB memory. [infra/terraform/modules/ecs-api/main.tf:20-23]() [infra/terraform/modules/ecs-api/variables.tf:33-67]() [infra/terraform/modules/ecs-api/variables.tf:69-99]()

The capacity-provider strategy is controlled by `use_fargate_spot` and `fargate_base_on_demand`. Without Spot, the module selects Fargate with weight 1 and base 1. With Spot enabled, it can pin a specified base to on-demand Fargate and place remaining tasks on Spot; with a zero on-demand base, the strategy is Spot-only. The variable validation requires a non-negative whole-number base. [infra/terraform/modules/ecs-api/main.tf:25-57]() [infra/terraform/modules/ecs-api/variables.tf:156-189]()

The module documents a 120-second default for ALB deregistration delay and task stop timeout, and a 300-second default ALB idle timeout. Its rationale for draining time is that long-running streaming requests can be cut off during deployment or scale-in if targets drain too quickly. [infra/terraform/modules/ecs-api/variables.tf:76-94]() [infra/terraform/modules/ecs-api/variables.tf:202-206]()

### Secrets and IAM roles

The module creates separate ECS task execution and task roles. The execution role is assumed by `ecs-tasks.amazonaws.com` and receives the AWS-managed ECS task execution policy. When a secret blob ARN or individual secrets are configured, a conditional policy grants the execution role `secretsmanager:GetSecretValue` and `ssm:GetParameters` for the configured secret resource(s). [infra/terraform/modules/ecs-api/main.tf:119-145]() [infra/terraform/modules/ecs-api/main.tf:147-172]() [infra/terraform/modules/ecs-api/main.tf:174-177]()

The module documentation says that a complete JSON secret blob can be injected through one stable task-definition selector, then expanded into the application environment at startup. The production root looks up `kortix-prod-env` by name and passes its ARN as `secrets_blob_arn`. [infra/terraform/modules/ecs-api/main.tf:147-156]() [infra/terraform/environments/prod/main.tf:83-89]() [infra/terraform/environments/prod/main.tf:139-167]()

### Logging and scaling controls

The module creates a KMS key and alias for its CloudWatch log group. The key policy enables rotation, limits the CloudWatch Logs service statement using an encryption-context condition tied to `/ecs/${local.name}`, and configures the log group with the key and `log_retention_days`. The variable validation requires at least 365 days of retention. [infra/terraform/modules/ecs-api/main.tf:62-117]() [infra/terraform/modules/ecs-api/variables.tf:191-200]()

The module exposes desired count, minimum and maximum capacity, CPU and memory targets, and an optional ALB requests-per-target target. The defaults are a desired/minimum count of 1, maximum 4, CPU target of 60%, memory target of 70%, and request-count scaling disabled when its target is 0. [infra/terraform/modules/ecs-api/variables.tf:102-143]()

Production’s root comments specify a minimum of three API tasks across two availability zones. The web ECS tests separately assert minimum capacity 2 and maximum 12 for staging and production web services. [infra/terraform/environments/prod/main.tf:1-10]() [tests/unit/web-ecs-workflow.test.ts:90-105]()

**Diagram: ECS API module data and control flow**

Sources: [infra/terraform/modules/ecs-api/main.tf:20-57]() [infra/terraform/modules/ecs-api/main.tf:62-117]() [infra/terraform/modules/ecs-api/main.tf:119-172]() [infra/terraform/modules/ecs-api/variables.tf:33-67]() [infra/terraform/modules/ecs-api/variables.tf:102-143]() [infra/terraform/environments/prod/main.tf:139-167]()

```mermaid
flowchart LR
    Caller["Environment root"] --> Module["modules/ecs-api"]
    Caller --> Image["image"]
    Caller --> Env["environment"]
    Caller --> SecretBlob["secrets_blob_arn"]
    Caller --> Network["vpc_id and subnet IDs"]
    Caller --> Certificate["certificate_arn"]

    Module --> PortEnv["local.environment with PORT"]
    SecretBlob --> ExecRole["aws_iam_role.execution"]
    ExecRole --> SecretRead["aws_iam_role_policy.secrets"]
    Module --> Task["ECS task and service"]
    Task --> LogGroup["aws_cloudwatch_log_group.this"]
    LogKey["aws_kms_key.logs"] --> LogGroup
    Task --> LoadBalancer["ALB and target health checks"]
    Task --> Scaling["CPU, memory, request-count targets"]
    Scaling --> Capacity["FARGATE or FARGATE_SPOT strategy"]
```

Sources: [infra/terraform/modules/ecs-api/main.tf:20-57]() [infra/terraform/modules/ecs-api/main.tf:62-117]() [infra/terraform/modules/ecs-api/main.tf:119-172]() [infra/terraform/modules/ecs-api/variables.tf:102-143]()

## Cloudflare `api-router` Worker

### Service selection and backend cutover

`worker.mjs` describes one Worker per environment serving both the API and gateway hostnames. The Worker selects the service by hostname: a hostname containing `gateway` is treated as the gateway, and the API and gateway each have their own active-backend variable and origin bindings. This allows separate backend flips without changing DNS. [infra/cloudflare/workers/api-router/worker.mjs:1-14]()

`wrangler.toml` defines production, staging, and dev Worker environments and their hostname routes. Production binds the API and gateway to `ecs-fargate`; staging binds both to `eu-west-2`; dev binds both to `us-east-2`. The file documents changing a Worker variable to switch an active backend. [infra/cloudflare/workers/api-router/wrangler.toml:11-16]() [infra/cloudflare/workers/api-router/wrangler.toml:26-47]() [infra/cloudflare/workers/api-router/wrangler.toml:57-74]() [infra/cloudflare/workers/api-router/wrangler.toml:76-91]()

The production configuration includes `MAINTENANCE_LEVEL_OVERRIDE` and `MAINTENANCE_TITLE_OVERRIDE`. Its comments specify that the blocking override applies to write methods while reads continue to the origin. The Worker source explains that origin errors are passed through rather than being rewritten as maintenance responses, and that an explicit operator switch is required for a blocking maintenance response. [infra/cloudflare/workers/api-router/wrangler.toml:48-56]() [infra/cloudflare/workers/api-router/worker.mjs:26-34]()

### Edge responses and security headers

The Worker defines `retiredYoloResponse` for `api-yolo.kortix.com`: it returns `410 Gone`, uses `Cache-Control: no-store`, and omits the body for `HEAD` requests. The Worker source says this retired host is answered at the edge without an origin fetch. [infra/cloudflare/workers/api-router/worker.mjs:39-69]()

`originUnreachableResponse` creates a synthetic `503` JSON response when an origin fetch throws. It includes `Retry-After: 30`, `X-Origin-Status: fetch-error`, and—when an `Origin` header is present—credentialed CORS response headers. [infra/cloudflare/workers/api-router/worker.mjs:71-101]()

`addSecurityHeaders` sets HSTS, `X-Content-Type-Options: nosniff`, and a default referrer policy. For JSON responses it also sets `X-Frame-Options: DENY` and, when absent, a restrictive Content Security Policy. [infra/cloudflare/workers/api-router/worker.mjs:103-118]()

The Worker source defines read-only requests as `GET`, `HEAD`, and `OPTIONS`; identifies webhook POST paths; and sets an edge preflight-cache TTL of 600 seconds. The comments state that a preflight’s first response remains sourced from the API and that refusal responses are not cached. [infra/cloudflare/workers/api-router/worker.mjs:120-146]()

### Worker route and behavior checks

The Worker tests verify that `GET` and `HEAD` requests for `/.well-known/security.txt` are served at the edge without an origin fetch, while a POST to that path and a request for a different well-known path continue to origin routing. They also check the HTTP-to-HTTPS redirect and security headers on synthetic edge responses. [infra/cloudflare/workers/api-router/worker.test.mjs:26-72]()

The tests assert that requests to the retired `api-yolo.kortix.com` host receive `410 Gone` without an origin fetch, and that its production route is a zone route rather than a custom domain. They also check dev deployment workflow constraints and staging’s `eu-west-2` API and gateway bindings. [infra/cloudflare/workers/api-router/worker.test.mjs:74-99]() [infra/cloudflare/workers/api-router/worker.test.mjs:101-118]() [infra/cloudflare/workers/api-router/worker.test.mjs:120-138]()

**Diagram: Worker request handling and code entities**

Sources: [infra/cloudflare/workers/api-router/worker.mjs:26-34]() [infra/cloudflare/workers/api-router/worker.mjs:39-118]() [infra/cloudflare/workers/api-router/worker.mjs:120-146]() [infra/cloudflare/workers/api-router/wrangler.toml:26-91]()

```mermaid
flowchart TD
    Request["Request to Worker route"] --> HostSelect["Hostname selects API or gateway"]
    HostSelect --> BackendSelect["ACTIVE_BACKEND or GATEWAY_ACTIVE_BACKEND"]
    BackendSelect --> Maintenance["maintenanceOverride check"]
    Maintenance -->|Read or no blocking override| OriginFetch["Selected origin fetch"]
    Maintenance -->|Blocking write| MaintenanceResponse["Maintenance response"]

    OriginFetch -->|Origin response| PassThrough["Preserve origin response"]
    OriginFetch -->|Fetch throws| Unreachable["originUnreachableResponse"]
    Request -->|api-yolo.kortix.com| Retired["retiredYoloResponse"]
    Request -->|HTTP security.txt| Redirect["HTTPS redirect"]
    Request -->|Eligible OPTIONS| Preflight["Edge preflight cache"]
    PassThrough --> Headers["addSecurityHeaders"]
    Unreachable --> Headers
    Retired --> Headers
```

Sources: [infra/cloudflare/workers/api-router/worker.mjs:26-34]() [infra/cloudflare/workers/api-router/worker.mjs:39-118]() [infra/cloudflare/workers/api-router/worker.mjs:120-146]()

## Security baseline

### Account-wide controls

`security-baseline` is an account-global Terraform stack with its own state key, `security/baseline.tfstate`, separate from the application environment stacks. Its README lists IAM password policy, CloudTrail encryption and logging, GuardDuty, EBS encryption, S3 public-access blocking, AWS Backup, IAM groups and policies, and regional Terraform state buckets among its managed controls. [infra/terraform/security-baseline/README.md:1-38]()

The account password policy requires a minimum length of 14, symbols, numbers, uppercase and lowercase characters, allows password changes, limits password age to 90 days, and prevents reuse of 24 prior passwords. [infra/terraform/security-baseline/main.tf:1-13]()

The CloudTrail configuration uses a rotating KMS key, enables a multi-region trail and log-file validation, includes global service events, and records S3 object read and write data events. The trail sends events to S3 and CloudWatch Logs and publishes to the `kortix-cloudtrail-events` SNS topic. [infra/terraform/security-baseline/main.tf:15-23]() [infra/terraform/security-baseline/main.tf:65-110]()

### IAM access and MFA enforcement

The security baseline manages IAM groups, policy attachments, and memberships while leaving IAM users out of Terraform. Its group policy file documents the group-based access model and defines customer-managed policies including CloudWatch Logs permissions, Bedrock token counting, and self-service MFA management. [infra/terraform/security-baseline/iam-groups.tf:1-18]() [infra/terraform/security-baseline/iam-groups.tf:20-62]()

The `kortix-mfa-required` policy denies actions when the caller has not authenticated with MFA, with exceptions for MFA setup, password management, and `sts:GetSessionToken`. The policy uses `BoolIfExists` on `aws:MultiFactorAuthPresent`, and the file documents why the deny must apply across resources. [infra/terraform/security-baseline/iam-groups.tf:64-125]()

Sources: [infra/terraform/security-baseline/README.md:1-38]() [infra/terraform/security-baseline/main.tf:1-13]() [infra/terraform/security-baseline/main.tf:15-23]() [infra/terraform/security-baseline/main.tf:65-110]() [infra/terraform/security-baseline/iam-groups.tf:1-18]() [infra/terraform/security-baseline/iam-groups.tf:20-62]() [infra/terraform/security-baseline/iam-groups.tf:64-125]()

## Compliance monitoring

### Separate regional monitoring stack

`compliance-monitoring` is a regional, discovery-based stack with its own Terraform state, kept separate from `security-baseline` to avoid accidental adoption or mutation of that account-global stack. It manages WAF associations, CloudWatch alarms, alert routing, flow logs, default security-group controls, and Velero backup resources. [infra/terraform/compliance-monitoring/README.md:1-5]() [infra/terraform/compliance-monitoring/README.md:7-51]()

The stack’s README identifies dev in `us-east-2` and staging in `eu-west-2` as the VPCs for which this stack manages flow logs and empty default security groups. It also describes ALB monitoring in `eu-west-2` and `us-east-2`, including target-response-time, ELB 5xx, unhealthy-host, and zero-healthy-host alarms. [infra/terraform/compliance-monitoring/README.md:9-22]() [infra/terraform/compliance-monitoring/README.md:42-48]()

The stack discovers ALB ARNs, including Kubernetes-managed load balancers with generated names. Its README instructs operators to plan and apply after load balancers are added or replaced so new ARNs are brought under management. [infra/terraform/compliance-monitoring/README.md:53-55]()

### Alerts and reconciliation

The monitoring README describes regional Lambda reconcilers for EC2 CPU alarms and ALB alarms. EC2 reconciliation is triggered by running-state events and a five-minute repair schedule; ALB reconciliation also runs on a five-minute schedule so new or replaced load balancers receive alarms without waiting for a Terraform apply. [infra/terraform/compliance-monitoring/README.md:30-38]()

The stack uses regional SNS actions for alarms and least-privilege SNS topic policies for EventBridge and CloudWatch delivery. The README also documents a Lambda subscriber for the `us-east-2` compliance topic, which logs alerts to CloudWatch Logs while an email subscription remains the human delivery channel. [infra/terraform/compliance-monitoring/README.md:14-19]() [infra/terraform/compliance-monitoring/README.md:39-41]() [infra/terraform/compliance-monitoring/README.md:73-84]()

The README documents a 30-second response-time threshold sustained for 15 minutes, replacing an earlier 2-second threshold that flapped on streaming traffic. It also warns that blocking certain WAF body-inspection rules can reject legitimate API payloads and Git pushes; those rules are documented as being set to Count rather than Block. [infra/terraform/compliance-monitoring/README.md:14-19]() [infra/terraform/security-baseline/README.md:46-75]()

**Diagram: Compliance control ownership and alert flow**

Sources: [infra/terraform/security-baseline/README.md:7-38]() [infra/terraform/compliance-monitoring/README.md:7-51]() [infra/terraform/compliance-monitoring/README.md:73-84]()

```mermaid
flowchart LR
    Baseline["security-baseline"]
    Baseline --> CloudTrail["CloudTrail and KMS"]
    Baseline --> GuardDuty["GuardDuty findings"]
    Baseline --> RootLogin["Root-login alerts"]
    Baseline --> StateBuckets["Regional Terraform state buckets"]

    Monitoring["compliance-monitoring"]
    Monitoring --> VPC["VPC flow logs"]
    Monitoring --> WAF["ALB WAF associations"]
    Monitoring --> Alarms["ALB, EC2, and SQS alarms"]
    Monitoring --> Reconciler["Regional Lambda reconcilers"]
    Monitoring --> Backup["Backup failure alerting"]

    GuardDuty --> AlertHub["kortix-compliance-alerts"]
    RootLogin --> AlertHub
    Alarms --> AlertHub
    Backup --> AlertHub
    AlertHub --> Email["Email subscription"]
    AlertHub --> Logger["compliance-alerts-logger"]
```

Sources: [infra/terraform/security-baseline/README.md:7-38]() [infra/terraform/compliance-monitoring/README.md:7-51]() [infra/terraform/compliance-monitoring/README.md:73-84]()

## Operational boundaries and cautions

The security baseline and regional compliance monitoring stack are deliberately separate Terraform stacks with separate state. The compliance-monitoring README explicitly warns that this isolation prevents it from accidentally adopting or mutating `security-baseline`. [infra/terraform/security-baseline/README.md:1-5]() [infra/terraform/compliance-monitoring/README.md:1-5]()

Some security remediation actions are documented as having been applied outside Terraform by design, including deletion of empty default VPCs, selected VPC flow-log and network-control changes, S3 bucket controls, and WAFv2 WebACL definitions. The security-baseline stack manages WAF associations while reading existing WebACLs as data sources. [infra/terraform/security-baseline/README.md:40-50]()

The production root’s `manage_dns` variable defaults to false so the stack can be brought up without taking ownership of the canonical API DNS record during initial deployment. Its variable documentation describes the production cutover as a separate, reversible DNS change. [infra/terraform/environments/prod/variables.tf:53-62]() [infra/terraform/environments/prod/variables.tf:64-75]()

For the Worker, API and gateway backend selection are independent, and the Worker source describes those flips as reversible without a DNS change. The Worker test suite checks that dev deployment remains restricted to the dev environment and that staging routing uses its `eu-west-2` bindings. [infra/cloudflare/workers/api-router/worker.mjs:1-14]() [infra/cloudflare/workers/api-router/worker.test.mjs:101-118]() [infra/cloudflare/workers/api-router/worker.test.mjs:120-138]()

Sources: [infra/terraform/security-baseline/README.md:1-5]() [infra/terraform/security-baseline/README.md:40-50]() [infra/terraform/compliance-monitoring/README.md:1-5]() [infra/terraform/environments/prod/variables.tf:53-75]() [infra/cloudflare/workers/api-router/worker.mjs:1-14]() [infra/cloudflare/workers/api-router/worker.test.mjs:101-138]()

---

# Page: Security, Secrets & Compliance Guards

# Security, Secrets & Compliance Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/dotenvx-secrets/SKILL.md](.agents/skills/dotenvx-secrets/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-08-26T023903Z-a-non-prod-secrets-profile-must-never-hold-a-production-reac.md](.agents/skills/learnings/entries/2026-08-26T023903Z-a-non-prod-secrets-profile-must-never-hold-a-production-reac.md)
- [.agents/skills/learnings/entries/2026-09-26T171321Z-run-the-install-lanes-on-a-dependency-bump-before-it-merges.md](.agents/skills/learnings/entries/2026-09-26T171321Z-run-the-install-lanes-on-a-dependency-bump-before-it-merges.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/learnings/entries/2026-10-08T203527Z-after-a-region-switch-move-every-reader-of-the-env-blobs-in.md](.agents/skills/learnings/entries/2026-10-08T203527Z-after-a-region-switch-move-every-reader-of-the-env-blobs-in.md)
- [.agents/skills/learnings/entries/2026-11-07T152510Z-treat-a-dotenvx-value-that-still-starts-with-encrypted-as-a.md](.agents/skills/learnings/entries/2026-11-07T152510Z-treat-a-dotenvx-value-that-still-starts-with-encrypted-as-a.md)
- [.agents/skills/learnings/entries/2026-11-07T153129Z-never-run-dotenvx-protect-from-a-hook-or-script-install-it-o.md](.agents/skills/learnings/entries/2026-11-07T153129Z-never-run-dotenvx-protect-from-a-hook-or-script-install-it-o.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/mobile-testflight.yml](.github/workflows/mobile-testflight.yml)
- [.github/workflows/secret-scan.yml](.github/workflows/secret-scan.yml)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [.github/workflows/terraform-ci.yml](.github/workflows/terraform-ci.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [.gitleaksignore](.gitleaksignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [apps/api/.env](apps/api/.env)
- [apps/api/.env.dev](apps/api/.env.dev)
- [apps/api/.env.prod](apps/api/.env.prod)
- [apps/api/.env.staging](apps/api/.env.staging)
- [apps/api/src/mcp/index.ts](apps/api/src/mcp/index.ts)
- [apps/cli/scripts/build.sh](apps/cli/scripts/build.sh)
- [apps/kortix-sandbox-agent-server/ARCHITECTURE.md](apps/kortix-sandbox-agent-server/ARCHITECTURE.md)
- [apps/kortix-sandbox-agent-server/eslint.config.mjs](apps/kortix-sandbox-agent-server/eslint.config.mjs)
- [apps/kortix-sandbox-agent-server/scripts/build.sh](apps/kortix-sandbox-agent-server/scripts/build.sh)
- [apps/kortix-sandbox-agent-server/scripts/check-architecture.mjs](apps/kortix-sandbox-agent-server/scripts/check-architecture.mjs)
- [apps/kortix-sandbox-agent-server/src/__tests__/fixtures/pi-image-probe.ts](apps/kortix-sandbox-agent-server/src/__tests__/fixtures/pi-image-probe.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-images.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-images.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/images.ts](apps/kortix-sandbox-agent-server/src/harness/pi/images.ts)
- [apps/kortix-sandbox-agent-server/src/utils/image-resize-worker.ts](apps/kortix-sandbox-agent-server/src/utils/image-resize-worker.ts)
- [apps/kortix-sandbox-agent-server/tsconfig.json](apps/kortix-sandbox-agent-server/tsconfig.json)
- [infra/terraform/scripts/_hcl.py](infra/terraform/scripts/_hcl.py)
- [infra/terraform/scripts/test_alb_log_bucket_versioning.py](infra/terraform/scripts/test_alb_log_bucket_versioning.py)
- [infra/terraform/scripts/test_alb_target_response_time_alarms.py](infra/terraform/scripts/test_alb_target_response_time_alarms.py)
- [infra/terraform/scripts/test_audit_archive_tag_readability.py](infra/terraform/scripts/test_audit_archive_tag_readability.py)
- [infra/terraform/scripts/test_hcl.py](infra/terraform/scripts/test_hcl.py)
- [infra/terraform/scripts/test_sqs_message_age_alarms.py](infra/terraform/scripts/test_sqs_message_age_alarms.py)
- [packages/db/src/workspace-key-classes.ts](packages/db/src/workspace-key-classes.ts)
- [packages/sdk/src/playground-managed-models.test.ts](packages/sdk/src/playground-managed-models.test.ts)
- [packages/starter/templates/managed/skills/kortix-ui/references/modules.md](packages/starter/templates/managed/skills/kortix-ui/references/modules.md)
- [packages/ui/skills/kortix-ui/references/modules.md](packages/ui/skills/kortix-ui/references/modules.md)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [scripts/e2e-secrets-envs.sh](scripts/e2e-secrets-envs.sh)
- [scripts/eslint-policy.test.mjs](scripts/eslint-policy.test.mjs)
- [scripts/eslint/shared-config.mjs](scripts/eslint/shared-config.mjs)
- [scripts/gitleaks-allowlist.test.mjs](scripts/gitleaks-allowlist.test.mjs)
- [scripts/lib/gitleaks-binary.mjs](scripts/lib/gitleaks-binary.mjs)
- [scripts/secrets-envs-separation.py](scripts/secrets-envs-separation.py)
- [scripts/secrets-file-only.allowlist](scripts/secrets-file-only.allowlist)
- [scripts/secrets-shared-with-prod.allowlist](scripts/secrets-shared-with-prod.allowlist)
- [scripts/secrets-sm-excluded.allowlist](scripts/secrets-sm-excluded.allowlist)
- [scripts/secrets-sm-parity.py](scripts/secrets-sm-parity.py)
- [scripts/secrets-sm-quarantine.allowlist](scripts/secrets-sm-quarantine.allowlist)
- [scripts/worktree/__tests__/branch-db.test.ts](scripts/worktree/__tests__/branch-db.test.ts)
- [scripts/worktree/__tests__/services.test.ts](scripts/worktree/__tests__/services.test.ts)
- [scripts/worktree/lib/branch-db.ts](scripts/worktree/lib/branch-db.ts)
- [tests/README.md](tests/README.md)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/src/flows/mcp.flow.ts](tests/src/flows/mcp.flow.ts)
- [tests/src/flows/oauth.flow.ts](tests/src/flows/oauth.flow.ts)
- [tests/unit/app-runtime-workflow.test.ts](tests/unit/app-runtime-workflow.test.ts)
- [tests/unit/gitleaks-ignore.test.ts](tests/unit/gitleaks-ignore.test.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)
- [tests/unit/secrets-envs-separation.test.ts](tests/unit/secrets-envs-separation.test.ts)

</details>



## Purpose and Scope
This document details the security architecture, cryptographic secret management, static analysis pipelines, container vulnerability scanning, and pre-commit compliance enforcement mechanisms within Kortix CompanyOS. CompanyOS implements a defense-in-depth security model across its monorepo, runtime services (`apps/api`, `apps/web`), and infrastructure configurations (`infra/terraform`) to satisfy enterprise compliance requirements (SOC 2, ISO 27001) and prevent credential leakage.

Sources: [`README.md:1-25`]()

---

## 1. Environment Encryption via Dotenvx

Kortix CompanyOS stores runtime configuration and secrets in encrypted environment profiles directly within the git repository using `dotenvx`. While plain plaintext `.env` files are strictly ignored via `[.gitignore:19-35]()`, specific profile files are explicitly un-ignored and tracked as encrypted ciphertexts containing AES public-key encryption headers.

### Implementation & Data Flow
Each environment profile (`.env`, `.env.dev`, `.env.staging`, `.env.prod`) contains an embedded public key block (e.g., `DOTENV_PUBLIC_KEY_PROD`) and ciphertext values prefixed with `encrypted:`. Private decryption keys reside exclusively in local `.env.keys` files, which are listed in `[.gitignore:29-32]()` and never committed to version control.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EncryptedEnvironmentProfile"] --> B["DotenvArmorSync"]
        B --> C["LocalDeveloperWorkspace"]
    end
    subgraph "CodeEntitySpace"
        D["apps/api/.env.prod"] --> E["dotenvx run -f apps/api/.env.prod"]
        E --> F["apps/api/src/index.ts"]
        G["apps/api/.env.dev"] --> H["dotenvx run -f apps/api/.env.dev"]
    end
    A === D
    C === E
    D --> E
    G --> H
```
*Diagram: Dotenvx cryptographic environment decryption and injection pipeline bridging high-level profile management to runtime execution scripts.*

Sources: `[.gitignore:36-50]()`, `[apps/api/.env.prod:1-12]()`, `[apps/api/.env.dev:1-12]()`

---

## 2. Secret Scanning & Leak Prevention

To prevent accidental commits of API keys, private keys, or tokens, CompanyOS enforces multi-layered leak detection using `gitleaks`, ignore rule configurations, and pre-commit hook integrations.

### Configuration & Scanners
Secret detection rules are defined globally via `.gitleaks.toml` and tailored with custom allowlists. Files ending in `.key`, `.pem`, `.p12`, `.pfx`, and token-bearing npmrc configurations are globally excluded in `[.gitignore:56-64]()`. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeveloperCommitStage"] --> B["PreCommitSecretGuard"]
        B --> C["CIWorkspaceScan"]
    end
    subgraph "CodeEntitySpace"
        D[".githooks/pre-commit"] --> E["gitleaks protect --staged"]
        E --> F[".github/workflows/secret-scan.yml"]
        F --> G["trivy-fs (vuln,secret,misconfig)"]
    end
    A === D
    B === E
    C === F
    E --> G
```
*Diagram: Secret scanning architecture mapping pre-commit verification hooks to automated continuous integration workflows.*

Sources: `[.gitignore:56-64]()`, `[.github/workflows/security-scan.yml:40-71]()`, `[.githooks/pre-commit]()`

---

## 3. Static Analysis, Vulnerability & Infrastructure Scans

Continuous security posture evaluation is executed through a comprehensive suite of SAST and SCA tools integrated into GitHub Actions workflows (`.github/workflows/security-scan.yml` and `.github/workflows/codeql.yml`).

### Scanner Breakdown
- **Trivy Filesystem & Image Scans:** Scans the repository filesystem and built container images (`kortix/kortix-api`, `kortix/kortix-frontend`) for vulnerabilities, exposed secrets, and misconfigurations, outputting results in SARIF format.
- **Checkov:** Evaluates infrastructure-as-code (`infra/`) spanning Terraform, Kubernetes manifests, Helm charts, and Dockerfiles for security baseline deviations.
- **Hadolint:** Lints all Dockerfiles (`apps/api/Dockerfile`, `apps/web/Dockerfile`, `apps/sandbox/Dockerfile`) against best-practice rules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WeeklySecurityAudit"] --> B["InfrastructureComplianceGate"]
    end
    subgraph "CodeEntitySpace"
        C[".github/workflows/security-scan.yml"] --> D["trivy-fs"]
        C --> E["trivy-image"]
        C --> F["checkov"]
        C --> G["hadolint"]
    end
    A === C
    B === F
    D --> E
    F --> G
```
*Diagram: Security scan pipeline orchestrating Trivy, Checkov, and Hadolint execution profiles.*

Sources: `[.github/workflows/security-scan.yml:1-183]()`

---

## 4. Pre-commit Hooks, Policy Enforcement & Compliance Guards

Local developer environments and CI pipelines enforce rigid validation standards before code changes can be integrated or promoted. 

### Enforcement Rules
- **Pre-commit Hook (`.githooks/pre-commit`):** Validates staged files, runs `dotenvx ext precommit` checks to ensure encrypted files remain valid and no unencrypted secrets escape, and verifies structural rules such as the strict prohibition of a `docs/` tree (`[AGENTS.md:113-118]()`, `[tests/unit/no-docs-tree.test.ts]()`).
- **Pre-push Hook (`.githooks/pre-push`):** Executes baseline test validations and branch protection sync checks.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LocalCodeChange"] --> B["ComplianceGuardCheck"]
        B --> C["CommitAdmission"]
    end
    subgraph "CodeEntitySpace"
        D[".githooks/pre-commit"] --> E["dotenvx ext precommit"]
        E --> F["tests/unit/no-docs-tree.test.ts"]
        F --> G[".githooks/pre-push"]
    end
    A === D
    B === E
    C === G
```
*Diagram: Compliance and policy enforcement flow from local hook triggers to validation test suites.*

Sources: `[.githooks/pre-commit]`, `[.githooks/pre-push]`, `[AGENTS.md:113-118]()`

---

# Page: Self-Hosting

# Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-11-03T154236Z-keep-random-host-names-out-of-a-self-host-s-certificate-logs.md](.agents/skills/learnings/entries/2026-11-03T154236Z-keep-random-host-names-out-of-a-self-host-s-certificate-logs.md)
- [apps/cli/src/commands/self-host.ts](apps/cli/src/commands/self-host.ts)
- [apps/cli/src/self-host/__tests__/compose-assets.test.ts](apps/cli/src/self-host/__tests__/compose-assets.test.ts)
- [apps/cli/src/self-host/__tests__/config.test.ts](apps/cli/src/self-host/__tests__/config.test.ts)
- [apps/cli/src/self-host/__tests__/secrets.test.ts](apps/cli/src/self-host/__tests__/secrets.test.ts)
- [apps/cli/src/self-host/__tests__/self-host-cli.test.ts](apps/cli/src/self-host/__tests__/self-host-cli.test.ts)
- [apps/cli/src/self-host/__tests__/tunnel.test.ts](apps/cli/src/self-host/__tests__/tunnel.test.ts)
- [apps/cli/src/self-host/assets/Caddyfile.txt](apps/cli/src/self-host/assets/Caddyfile.txt)
- [apps/cli/src/self-host/assets/kortix-compose.yml](apps/cli/src/self-host/assets/kortix-compose.yml)
- [apps/cli/src/self-host/assets/updater.sh](apps/cli/src/self-host/assets/updater.sh)
- [apps/cli/src/self-host/compose-assets.ts](apps/cli/src/self-host/compose-assets.ts)
- [apps/cli/src/self-host/config.ts](apps/cli/src/self-host/config.ts)
- [apps/cli/src/self-host/secrets-registry.ts](apps/cli/src/self-host/secrets-registry.ts)
- [apps/cli/src/self-host/shared-runtime-defaults.ts](apps/cli/src/self-host/shared-runtime-defaults.ts)
- [apps/cli/src/self-host/tunnel.ts](apps/cli/src/self-host/tunnel.ts)
- [apps/cli/src/self-host/types.ts](apps/cli/src/self-host/types.ts)

</details>



## Purpose and Scope

This page covers the technical architecture and implementation details of Kortix CompanyOS self-hosting infrastructure. The self-hosting stack is designed VPS-first as a generic, Docker-native system (`kortix self-host`) that generates a `docker-compose.yml` and `.env` configuration file, managing container lifecycles via the Docker engine [apps/cli/src/commands/self-host.ts:80-82](), [apps/cli/src/self-host/config.ts:7-13](). 

The self-hosting system encompasses:
- **CLI Management Engine**: Subcommands handling initialization, rolling updates, status reporting, secret rotation, and domain/TLS configuration [apps/cli/src/commands/self-host.ts:84-141]().
- **Compose Asset Renderer**: Dynamic generation of application and database topologies, supporting clustered or single-instance shapes, bundled S3-compatible capture storage, and optional Caddy reverse proxy integration [apps/cli/src/self-host/compose-assets.ts:72-105]().
- **Caddy Reverse-Proxy & TLS Engine**: Dynamic upstream resolution (`dynamic a`), on-demand TLS validation, automated HSTS, and multi-tenant proxy routing [apps/cli/src/self-host/assets/Caddyfile.txt:1-143]().
- **Zero-Downtime Nightly Updater**: A POSIX shell standing daemon (`updater.sh`) running inside a privileged container with file-locking, rolling service replacement, and drift detection [apps/cli/src/self-host/assets/updater.sh:1-46]().
- **Centralized Secrets Registry**: Type-safe categorization, masking, scoping, and selective service restart mappings for all runtime environment variables [apps/cli/src/self-host/secrets-registry.ts:1-71]().

Sources: [apps/cli/src/commands/self-host.ts:80-141](), [apps/cli/src/self-host/compose-assets.ts:72-105](), [apps/cli/src/self-host/config.ts:7-13](), [apps/cli/src/self-host/assets/Caddyfile.txt:1-143](), [apps/cli/src/self-host/assets/updater.sh:1-46](), [apps/cli/src/self-host/secrets-registry.ts:1-71]()

---

## 1. CLI Architecture & Instance Configuration

The self-host CLI operates against discrete named instances (defaulting to `default`), allowing multiple independent Kortix stacks to coexist on a single host. Instance roots are resolved under `~/.config/kortix/self-host/<instance>` [apps/cli/src/config.ts:23-31]().

### Instance Configuration Files
Each instance maintains an `instance.json` configuration file validated against schema version `1` [apps/cli/src/self-host/config.ts:14-18](). If an older instance directory predates `instance.json` but contains a `.env` file, it is transparently treated as a valid instance [apps/cli/src/self-host/config.ts:37-46]().

```typescript
export interface SelfHostInstanceConfig {
  schema_version: 1;
  instance: string;
  release?: string;
}
```
*Defined in `apps/cli/src/self-host/config.ts` [apps/cli/src/self-host/config.ts:14-18]().*

### Command Flags and Subcommands
The CLI parser accepts flags defined in `SelfHostCommandFlags`, which control reachability modes (`--domain`, `--tunnel`), release tracking channels (`--channel stable|latest`), auto-updater cron rules, and enterprise licensing features [apps/cli/src/self-host/types.ts:1-55]().

```mermaid
graph TD
    A["CLIEntryPoint"] -->| "kortix self-host init" | B["initSelfHostCommand"]
    A -->| "kortix self-host start" | C["startSelfHostCommand"]
    A -->| "kortix self-host update" | D["reconcileUpdateCommand"]
    A -->| "kortix self-host env set" | E["envSetCommand"]
    
    B --> F["writeInstanceConfig"]
    B --> G["renderFullDockerCompose"]
    B --> H["defaultEnv"]
    
    C --> I["dockerComposeUp"]
    D --> J["updaterScriptExec"]
    E --> K["servicesForKeys"]
```
*Figure 1: CLI Subcommand Execution Flow (`Code Entity Space`)*

Sources: [apps/cli/src/self-host/config.ts:14-46](), [apps/cli/src/self-host/types.ts:1-55]()

---

## 2. Compose Asset Generation & Topology

The core deployment definition is rendered by `renderFullDockerCompose()` in `apps/cli/src/self-host/compose-assets.ts`, combining Kortix application containers with an official pinned Supabase Docker stack [apps/cli/src/self-host/compose-assets.ts:72-81]().

### Service Topology & Replicas
Depending on whether a public domain is configured (triggering Caddy and production replica counts), the stack scales critical stateless layers:
- **Stateless App Tier**: `kortix-api`, `llm-gateway`, and `frontend` scale to 2 replicas (`PROD_APP_REPLICAS`) under domain mode, or 1 replica (`LAPTOP_APP_REPLICAS`) otherwise [apps/cli/src/commands/self-host.ts:20-23]().
- **Stateful Infrastructure**: Supabase services (`supabase-db`, `supabase-kong`, `supabase-auth`, etc.) run as single instances pinned to strict image digests (`SUPABASE_IMAGE_DIGESTS`) [apps/cli/src/compose-assets.ts:54]().
- **Capture Store**: A bundled S3-compatible object store (`capture-store` using MinIO) handles session artifacts, device snapshots, and configuration archives unless external S3 mode is selected [apps/cli/src/self-host/compose-assets.ts:27-52](), [apps/cli/src/self-host/assets/kortix-compose.yml:100-126]().

```yaml
services:
  frontend:
    image: ${FRONTEND_IMAGE}
    ports:
      - "127.0.0.1:${FRONTEND_PORT}:3000"
    environment:
      KORTIX_API_PROXY_TARGET: http://kortix-api:8008
      KORTIX_PUBLIC_BACKEND_URL: ${API_PUBLIC_URL}/v1
    depends_on:
      kortix-api:
        condition: service_started
```
*Snippet from `apps/cli/src/self-host/assets/kortix-compose.yml` [apps/cli/src/self-host/assets/kortix-compose.yml:2-31]().*

Sources: [apps/cli/src/self-host/compose-assets.ts:72-81](), [apps/cli/src/self-host/assets/kortix-compose.yml:2-126]()

---

## 3. The Caddy Reverse-Proxy & TLS Architecture

When `KORTIX_DOMAIN` is configured, Caddy is instantiated as the sole public ingress, terminating ACME TLS and routing traffic internally over the Docker network [apps/cli/src/self-host/assets/Caddyfile.txt:1-143]().

### Dynamic Upstreams and Health Routing
Caddy utilizes `dynamic a` upstreams with active health checks (`health_uri`, `health_interval 3s`) and aggressive rotation parameters (`refresh 2s`, `fail_duration 30s`) [apps/cli/src/self-host/assets/Caddyfile.txt:11-20](). This integrates directly with the zero-downtime rolling update mechanism:
- New container replicas register in Docker DNS before they are fully ready.
- Caddy's active health checks withhold traffic until the container passes its liveness probe.
- In-request retries (`lb_try_duration 5s`, `lb_try_interval 250ms`) ensure idempotent GET requests and safe post-dial drops are transparently retried against healthy replicas, mitigating 502 Bad Gateway errors during container recreates [apps/cli/src/self-host/assets/Caddyfile.txt:21-33]().

```mermaid
sequenceGroup
    Client ->> Caddy: "HTTPS Request /v1/chat"
    Caddy ->> UpstreamA: "Dynamic A Lookup (kortix-api:8008)"
    alt UpstreamA is Restarting / Unhealthy
        UpstreamA --X Caddy: "Dial Connection Refused (502)"
        Caddy ->> UpstreamB: "Retry lb_try_interval (250ms)"
        UpstreamB -->> Caddy: "200 OK Response"
        Caddy -->> Client: "200 OK"
    else UpstreamA Healthy
        UpstreamA -->> Caddy: "200 OK Response"
        Caddy -->> Client: "200 OK"
    end
```
*Figure 2: Caddy Ingress Routing & Retry Logic (`Code Entity Space`)*

Sources: [apps/cli/src/self-host/assets/Caddyfile.txt:1-143]()

---

## 4. Automated Updates & Reconciliations (`updater.sh`)

The self-host update subsystem runs an autonomous background container (`kortix-updater`) executing a POSIX shell script (`updater.sh`) [apps/cli/src/self-host/assets/updater.sh:1-46](). 

### Execution Model and Safety Invariants
1. **Single-Flight Concurrency**: Uses `flock` to synchronize the nightly cron execution with manual `kortix self-host update` invocations [apps/cli/src/self-host/assets/updater.sh:33-35]().
2. **Start-First Rolling Swaps**: Stateless services (`ROLL_SERVICES="kortix-api llm-gateway frontend"`) are rolled sequentially. A new container replica is spun up and health-gated before the old container is terminated [apps/cli/src/self-host/assets/updater.sh:5-7](), [apps/cli/src/self-host/assets/updater.sh:72-74]().
3. **Drift & Status Stamping**: Every execution stamps structured JSON outcome states into `$STATE_DIR/update-status.json`, which is surfaced by the CLI `kortix self-host status --json` command [apps/cli/src/self-host/assets/updater.sh:21-23](), [apps/cli/src/self-host/__tests__/self-host-cli.test.ts:66-98]().

Sources: [apps/cli/src/self-host/assets/updater.sh:1-97](), [apps/cli/src/self-host/__tests__/self-host-cli.test.ts:66-98]()

---

## 5. Secrets Registry & Environment Management

Runtime environment variables are governed by a strict registry located in `apps/cli/src/self-host/secrets-registry.ts` [apps/cli/src/self-host/secrets-registry.ts:1-10]().

### Secret Categories and Rotatability
Secrets are grouped into logical categories for operator inspection via `kortix self-host env ls` [apps/cli/src/self-host/secrets-registry.ts:11-41]():

| Category | Description | Rotatable Support |
| :--- | :--- | :--- |
| `database` | Postgres passwords, JWT secrets, storage keys | Partial (`SUPABASE_JWT_SECRET`, etc.; infra keys excluded) [apps/cli/src/self-host/secrets-registry.ts:58-101]() |
| `auth_email` | SMTP configuration, GoTrue hooks, email URLs | Yes [apps/cli/src/self-host/secrets-registry.ts:103-120]() |
| `sandbox` | Platinum sandbox API credentials | Yes |
| `managed_git` | GitHub App tokens and credentials | Yes |
| `llm` | OpenRouter, Anthropic, and OpenAI API provider keys | Yes |
| `connectors` | Composio integration keys | Yes |

### Selective Service Restart Mapping
When an operator modifies an environment variable using `kortix self-host env set KEY=VALUE`, `servicesForKeys()` computes the exact minimal subset of Docker Compose services affected by that key. Only those services are restarted, avoiding unnecessary downtime across the broader stack [apps/cli/src/self-host/__tests__/secrets.test.ts:68-83]().

```typescript
export function servicesForKeys(keys: string[]): string[] {
  // Resolves overlapping service dependency maps and falls back to kortix-api
}
```
*Function referenced in `apps/cli/src/self-host/secrets-registry.ts` and tested in `apps/cli/src/self-host/__tests__/secrets.test.ts` [apps/cli/src/self-host/__tests__/secrets.test.ts:68-83]().*

Sources: [apps/cli/src/self-host/secrets-registry.ts:1-121](), [apps/cli/src/self-host/__tests__/secrets.test.ts:68-83]()

---

# Page: Testing & Quality

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [tests/README.md](tests/README.md)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)

</details>



## Purpose and scope

Kortix testing is organized around confidence at different boundaries: product contracts exercised through HTTP or a real CLI process, focused unit and database tests, browser journeys, and opt-in agentic evaluation. The repository-level entry point is `pnpm test`; choose the narrowest relevant test during development, and verify changed behavior through its real surface. For implementation and command details, see [Contract Flow Suite (tests/src)](#8.1), [Unit, Migration & Browser E2E Tests](#8.2), and [Agent Skills, Learnings & Evals](#8.3). [tests/README.md:3-4](), [.agents/skills/testing/SKILL.md:8-17](), [.agents/skills/testing/SKILL.md:25-29]()

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`

## Strategy at a glance

The layers complement rather than substitute for one another. Contract flows exercise product interfaces without importing API handlers; unit tests cover internal logic and invariants; database suites cover behavior that depends on PostgreSQL; and Playwright is reserved for assertions requiring a browser. Deployed-target checks focus on integration seams that can differ in a live deployment. [tests/README.md:33-42](), [.agents/skills/testing/SKILL.md:31-49](), [tests/src/core/local-runner.ts:76-85]()

| Layer | What it provides | Where to look |
| --- | --- | --- |
| Contract flows | Black-box REST and CLI contracts against the local stack; deployed-tagged flows can verify live integration seams. [tests/README.md:33-42](), [tests/src/core/local-runner.ts:76-85]() | [Contract Flow Suite (tests/src)](#8.1) |
| Unit and database tests | Fast, isolated tests for logic and invariants, plus PostgreSQL-backed suites for database behavior. [ .agents/skills/testing/SKILL.md:31-49]() | [Unit, Migration & Browser E2E Tests](#8.2) |
| Browser E2E | Playwright journeys where browser behavior is part of the assertion; local browser runs use a deterministic stack. [tests/README.md:82-87](), [.agents/skills/testing/SKILL.md:118-120]() | [Unit, Migration & Browser E2E Tests](#8.2) |
| Agentic evaluation | An opt-in browser-agent pilot, kept outside default, full, and release runs while its reliability is evaluated. [tests/README.md:98-102](), [.agents/skills/testing/SKILL.md:114-116]() | [Agent Skills, Learnings & Evals](#8.3) |

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`, `tests/src/core/local-runner.ts`

## From product contract to code entities

This diagram connects test concepts to the runner and contract artifacts that implement them.

**Contract testing path**

```mermaid
flowchart LR
    NaturalLanguage["Product contract"] --> EndToEndSpec["tests/spec/end-to-end.md"]
    EndToEndSpec --> FlowFiles["tests/src/flows"]
    FlowFiles --> LocalRunner["buildLocalTestPlan"]
    LocalRunner --> RootCommand["pnpm test"]
    FlowFiles --> RouteInventory["meta.routes"]
    RouteInventory --> GeneratedRoutes["tests/spec/routes.generated.json"]
```

Sources: `.agents/skills/testing/SKILL.md:74-87`, `tests/src/core/local-runner.ts:116-148`, `tests/README.md:3-4`

**Test execution path**

```mermaid
flowchart LR
    NaturalLanguage["Test scope"] --> RunnerModes["buildLocalTestPlan"]
    RunnerModes --> FlowLane["core-flows"]
    RunnerModes --> DbLane["core-db"]
    RunnerModes --> PackageLanes["packages-api / packages-cli / packages-kortixd / packages-publish / packages-rest"]
    RunnerModes --> BrowserMode["--browser-only"]
    BrowserMode --> LocalStack["ensureLocalStack"]
    LocalStack --> Migrations["ensureLocalMigrations"]
    LocalStack --> LocalWeb["ensureLocalWeb"]
    FlowLane --> TestsWorkflow[".github/workflows/tests.yml"]
    DbLane --> TestsWorkflow
    PackageLanes --> TestsWorkflow
    BrowserMode --> ReleaseWorkflow[".github/workflows/tests-release.yml"]
```

Sources: `tests/src/core/local-runner.ts:6-18`, `tests/src/core/local-runner.ts:116-148`, `.github/workflows/tests.yml:3-7`, `.github/workflows/tests.yml:61-97`, `tests/unit/sandbox-workflow.test.ts:41-46`

## Local-first checks and CI

During development, the testing guidance prioritizes targeted checks: typecheck and lint for touched packages, specific test files or a single flow, then verification through the changed behavior’s actual surface. CI’s `Tests` workflow divides contract/core and package-quality work into seven lanes; browser journeys are run separately against deployed staging in the release suite. [ .agents/skills/testing/SKILL.md:8-17](), [.agents/skills/testing/SKILL.md:89-109](), [.github/workflows/tests.yml:3-7](), [.github/workflows/tests.yml:61-97]()

Sources: `.agents/skills/testing/SKILL.md`, `.github/workflows/tests.yml`

## Child pages

### 8.1 Contract Flow Suite (tests/src)

The flow suite expresses product contracts in `tests/spec/end-to-end.md` and implements them through HTTP requests or a real CLI process, rather than importing API route handlers. The runner plans targeted flows and other test modes through `buildLocalTestPlan`; the child page covers its local runner plan, fixtures, flows, and route-coverage specification. [tests/README.md:33-42](), [.agents/skills/testing/SKILL.md:74-87](), [tests/src/core/local-runner.ts:116-148]()

For details, see [Contract Flow Suite (tests/src)](#8.1).

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`, `tests/src/core/local-runner.ts`

### 8.2 Unit, Migration & Browser E2E Tests

Unit tests are intended to stay small and isolated; tests requiring real PostgreSQL belong in database suites, while Playwright is used for browser-specific assertions. The local runner’s browser and full modes set up a local stack and migrations, and CI has a distinct deployed browser lane. The child page details unit infrastructure checks, migration tests, Playwright specs, and helpers. [.agents/skills/testing/SKILL.md:31-72](), [.agents/skills/testing/SKILL.md:114-120](), [tests/README.md:82-87](), [tests/README.md:121-125]()

For details, see [Unit, Migration & Browser E2E Tests](#8.2).

Sources: `.agents/skills/testing/SKILL.md`, `tests/README.md`

### 8.3 Agent Skills, Learnings & Evals

The repository keeps agent guidance and durable incident learnings under `.agents/skills/`; `MEMORY.md` indexes timestamped entries in the learnings ledger. Separately, the browser-agent pilot is opt-in and excluded from default, full, and release runs while its reliability and false-pass criteria are measured. The child page covers the skills catalog, ledger, and eval scenario suites. [AGENTS.md:107-117](), [AGENTS.md:132-138](), [.agents/skills/learnings/MEMORY.md:1-8](), [tests/README.md:98-102](), [.agents/skills/testing/SKILL.md:114-116]()

For details, see [Agent Skills, Learnings & Evals](#8.3).

Sources: `AGENTS.md`, `.agents/skills/learnings/MEMORY.md`, `tests/README.md`, `.agents/skills/testing/SKILL.md`

---

# Page: Contract Flow Suite (tests/src)

# Contract Flow Suite (tests/src)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-30T152631Z-sort-a-per-row-top-1-lookup-in-the-exact-order-of-its-index.md](.agents/skills/learnings/entries/2026-10-30T152631Z-sort-a-per-row-top-1-lookup-in-the-exact-order-of-its-index.md)
- [apps/api/src/__tests__/integration-branch-gc-retention.test.ts](apps/api/src/__tests__/integration-branch-gc-retention.test.ts)
- [apps/api/src/__tests__/integration-gateway-usage-query.test.ts](apps/api/src/__tests__/integration-gateway-usage-query.test.ts)
- [apps/api/src/__tests__/integration-project-read-leaf-gates-http.test.ts](apps/api/src/__tests__/integration-project-read-leaf-gates-http.test.ts)
- [apps/api/src/__tests__/integration-project-write-leaf-gates-http.test.ts](apps/api/src/__tests__/integration-project-write-leaf-gates-http.test.ts)
- [apps/api/src/__tests__/integration-session-list-filters.test.ts](apps/api/src/__tests__/integration-session-list-filters.test.ts)
- [apps/api/src/__tests__/integration-session-list-sql-predicates.test.ts](apps/api/src/__tests__/integration-session-list-sql-predicates.test.ts)
- [apps/api/src/__tests__/integration-session-model-usage.test.ts](apps/api/src/__tests__/integration-session-model-usage.test.ts)
- [apps/api/src/__tests__/unit-gateway-statement-timeout.test.ts](apps/api/src/__tests__/unit-gateway-statement-timeout.test.ts)
- [apps/api/src/__tests__/unit-sandbox-provider-pin-route.test.ts](apps/api/src/__tests__/unit-sandbox-provider-pin-route.test.ts)
- [apps/api/src/projects/lib/session-initiator.ts](apps/api/src/projects/lib/session-initiator.ts)
- [apps/api/src/projects/lib/session-list.test.ts](apps/api/src/projects/lib/session-list.test.ts)
- [apps/api/src/projects/lib/session-list.ts](apps/api/src/projects/lib/session-list.ts)
- [apps/api/src/projects/lib/session-model-usage.ts](apps/api/src/projects/lib/session-model-usage.ts)
- [apps/api/src/projects/routes/gateway-spend.ts](apps/api/src/projects/routes/gateway-spend.ts)
- [apps/api/src/projects/routes/gateway-usage-route.test.ts](apps/api/src/projects/routes/gateway-usage-route.test.ts)
- [apps/api/src/projects/routes/gateway.ts](apps/api/src/projects/routes/gateway.ts)
- [apps/api/src/projects/routes/project-sessions.ts](apps/api/src/projects/routes/project-sessions.ts)
- [apps/api/src/shared/gateway-source-spend.integration.test.ts](apps/api/src/shared/gateway-source-spend.integration.test.ts)
- [apps/api/src/shared/gateway-usage-query.test.ts](apps/api/src/shared/gateway-usage-query.test.ts)
- [apps/api/src/shared/gateway-usage-query.ts](apps/api/src/shared/gateway-usage-query.ts)
- [apps/api/src/shared/gateway-usage-run.ts](apps/api/src/shared/gateway-usage-run.ts)
- [apps/api/src/shared/served-model.ts](apps/api/src/shared/served-model.ts)
- [apps/api/src/shared/session-costs-service.test.ts](apps/api/src/shared/session-costs-service.test.ts)
- [apps/api/src/shared/session-costs.test.ts](apps/api/src/shared/session-costs.test.ts)
- [apps/api/src/shared/session-costs.ts](apps/api/src/shared/session-costs.ts)
- [apps/cli/src/__tests__/gateway.test.ts](apps/cli/src/__tests__/gateway.test.ts)
- [apps/cli/src/__tests__/sandboxes-provider.test.ts](apps/cli/src/__tests__/sandboxes-provider.test.ts)
- [apps/cli/src/commands/gateway.ts](apps/cli/src/commands/gateway.ts)
- [apps/mobile/lib/projects/url-polyfill-query.test.ts](apps/mobile/lib/projects/url-polyfill-query.test.ts)
- [apps/web/content/docs/audit-actions.mdx](apps/web/content/docs/audit-actions.mdx)
- [apps/web/src/components/iam/audit-display-helpers.test.ts](apps/web/src/components/iam/audit-display-helpers.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.ts](apps/web/src/components/iam/audit-display-helpers.ts)
- [apps/web/src/components/iam/audit-http-routes.generated.ts](apps/web/src/components/iam/audit-http-routes.generated.ts)
- [apps/web/src/components/iam/audit-tab.tsx](apps/web/src/components/iam/audit-tab.tsx)
- [apps/web/translations/de.json](apps/web/translations/de.json)
- [apps/web/translations/en.json](apps/web/translations/en.json)
- [apps/web/translations/es.json](apps/web/translations/es.json)
- [apps/web/translations/fr.json](apps/web/translations/fr.json)
- [apps/web/translations/it.json](apps/web/translations/it.json)
- [apps/web/translations/ja.json](apps/web/translations/ja.json)
- [apps/web/translations/pt.json](apps/web/translations/pt.json)
- [apps/web/translations/sr.json](apps/web/translations/sr.json)
- [apps/web/translations/zh.json](apps/web/translations/zh.json)
- [packages/db/drizzle/meta/20261014105224_snapshot.json](packages/db/drizzle/meta/20261014105224_snapshot.json)
- [packages/sdk/src/core/client/kortix.test.ts](packages/sdk/src/core/client/kortix.test.ts)
- [packages/sdk/src/core/client/kortix.ts](packages/sdk/src/core/client/kortix.ts)
- [packages/sdk/src/core/http/url.ts](packages/sdk/src/core/http/url.ts)
- [packages/sdk/src/core/rest/projects-client/asks.ts](packages/sdk/src/core/rest/projects-client/asks.ts)
- [packages/sdk/src/core/rest/projects-client/gateway.test.ts](packages/sdk/src/core/rest/projects-client/gateway.test.ts)
- [packages/sdk/src/core/rest/projects-client/gateway.ts](packages/sdk/src/core/rest/projects-client/gateway.ts)
- [packages/sdk/src/core/rest/projects-client/session-costs.ts](packages/sdk/src/core/rest/projects-client/session-costs.ts)
- [packages/sdk/src/core/rest/projects-client/session-sandbox.ts](packages/sdk/src/core/rest/projects-client/session-sandbox.ts)
- [packages/sdk/src/core/rest/projects-client/sessions.test.ts](packages/sdk/src/core/rest/projects-client/sessions.test.ts)
- [packages/sdk/src/core/rest/projects-client/sessions.ts](packages/sdk/src/core/rest/projects-client/sessions.ts)
- [packages/sdk/src/public-surface.snapshot.json](packages/sdk/src/public-surface.snapshot.json)
- [packages/sdk/src/public-type-surface.snapshot.json](packages/sdk/src/public-type-surface.snapshot.json)
- [packages/sdk/src/react/index.ts](packages/sdk/src/react/index.ts)
- [packages/shared/src/audit-route-labels.ts](packages/shared/src/audit-route-labels.ts)
- [packages/ui/dist/styles.css](packages/ui/dist/styles.css)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [tests/bin/ke2e.ts](tests/bin/ke2e.ts)
- [tests/e2e/helpers/http.ts](tests/e2e/helpers/http.ts)
- [tests/spec/end-to-end.md](tests/spec/end-to-end.md)
- [tests/spec/routes.generated.json](tests/spec/routes.generated.json)
- [tests/src/core/browser-shard.ts](tests/src/core/browser-shard.ts)
- [tests/src/core/client.ts](tests/src/core/client.ts)
- [tests/src/core/concurrency.ts](tests/src/core/concurrency.ts)
- [tests/src/core/context.ts](tests/src/core/context.ts)
- [tests/src/core/env.ts](tests/src/core/env.ts)
- [tests/src/core/exit-once-decided.ts](tests/src/core/exit-once-decided.ts)
- [tests/src/core/expect.ts](tests/src/core/expect.ts)
- [tests/src/core/flow.ts](tests/src/core/flow.ts)
- [tests/src/core/poll.ts](tests/src/core/poll.ts)
- [tests/src/core/progress.ts](tests/src/core/progress.ts)
- [tests/src/core/result.ts](tests/src/core/result.ts)
- [tests/src/core/runner.ts](tests/src/core/runner.ts)
- [tests/src/core/sandbox-prebuild.ts](tests/src/core/sandbox-prebuild.ts)
- [tests/src/core/types.ts](tests/src/core/types.ts)
- [tests/src/fixtures/billing.ts](tests/src/fixtures/billing.ts)
- [tests/src/fixtures/chat.ts](tests/src/fixtures/chat.ts)
- [tests/src/fixtures/database-project.ts](tests/src/fixtures/database-project.ts)
- [tests/src/fixtures/principals.ts](tests/src/fixtures/principals.ts)
- [tests/src/fixtures/provision.ts](tests/src/fixtures/provision.ts)
- [tests/src/fixtures/registry.ts](tests/src/fixtures/registry.ts)
- [tests/src/fixtures/space.ts](tests/src/fixtures/space.ts)
- [tests/src/fixtures/supabase.ts](tests/src/fixtures/supabase.ts)
- [tests/src/fixtures/transient.ts](tests/src/fixtures/transient.ts)
- [tests/src/fixtures/turn-end.ts](tests/src/fixtures/turn-end.ts)
- [tests/src/fixtures/world.ts](tests/src/fixtures/world.ts)
- [tests/src/flows/cli-ship.flow.ts](tests/src/flows/cli-ship.flow.ts)
- [tests/src/flows/memory.flow.ts](tests/src/flows/memory.flow.ts)
- [tests/src/flows/new-routes-coverage.flow.ts](tests/src/flows/new-routes-coverage.flow.ts)
- [tests/src/flows/notifications.flow.ts](tests/src/flows/notifications.flow.ts)
- [tests/src/flows/private-channels.flow.ts](tests/src/flows/private-channels.flow.ts)
- [tests/src/flows/run-session-backlog.flow.ts](tests/src/flows/run-session-backlog.flow.ts)
- [tests/src/flows/runtime-assets.flow.ts](tests/src/flows/runtime-assets.flow.ts)
- [tests/src/flows/runtime-triggers.flow.ts](tests/src/flows/runtime-triggers.flow.ts)
- [tests/src/flows/session-groups.flow.ts](tests/src/flows/session-groups.flow.ts)
- [tests/src/flows/session-thread-reliability.flow.ts](tests/src/flows/session-thread-reliability.flow.ts)
- [tests/src/flows/sessions.flow.ts](tests/src/flows/sessions.flow.ts)
- [tests/src/flows/skills.flow.ts](tests/src/flows/skills.flow.ts)
- [tests/src/flows/spaces.flow.ts](tests/src/flows/spaces.flow.ts)
- [tests/unit/browser-transient-retry.test.ts](tests/unit/browser-transient-retry.test.ts)
- [tests/unit/client-ci-passthrough.test.ts](tests/unit/client-ci-passthrough.test.ts)
- [tests/unit/client-resilience.test.ts](tests/unit/client-resilience.test.ts)
- [tests/unit/env-target.test.ts](tests/unit/env-target.test.ts)
- [tests/unit/exit-once-decided.test.ts](tests/unit/exit-once-decided.test.ts)
- [tests/unit/provisioning-perf.test.ts](tests/unit/provisioning-perf.test.ts)
- [tests/unit/release-gate-resilience.test.ts](tests/unit/release-gate-resilience.test.ts)
- [tests/unit/runner-lanes.test.ts](tests/unit/runner-lanes.test.ts)
- [tests/unit/sandbox-prebuild-retry.test.ts](tests/unit/sandbox-prebuild-retry.test.ts)

</details>



## Purpose and Scope

The `tests/src` directory houses the core integration and contract flow testing suite for Kortix CompanyOS. Its primary purpose is to execute end-to-end API workflows against the Bun/Hono monolith (`apps/api`), validating authentication strategies, role-based access control (IAM), session lifecycles, and route coverage. Because CompanyOS does not rely on PostgreSQL Row-Level Security (RLS)—enforcing all authorization checks at the application layer via explicit IAM gates—the Contract Flow Suite provides the definitive programmatic validation of security boundaries, request schemas, and state transitions across the platform.

Sources: `tests/spec/end-to-end.md:1-35`, `tests/src/core/runner.ts:1-1`

---

## 1. Local Runner Plan & Core Architecture

The contract test suite operates via a structured runner framework defined in `tests/src/core/`. The execution plan orchestrates test lifecycle hooks, environment configuration, and API client generation to communicate directly with the local or staging API instance.

The architecture comprises several core modules:
- `runner.ts`: Manages test suite execution, sequence ordering, and reporting.
- `client.ts`: Wraps the Kortix SDK client to inject appropriate authentication tokens per test principal.
- `env.ts`: Validates test runtime environment variables (e.g., API base URL, database connection targets).
- `types.ts`: Defines TypeScript interfaces for test worlds, context payloads, and flow definitions.

```mermaid
graph TD
    sub5[""Test Runner Core Entities""]
    Runner[""runner.ts""] -->|"Initializes"| Env[""env.ts""]
    Runner -->|"Spawns"| World[""world.ts""]
    World -->|"Instantiates"| Client[""client.ts""]
    Client -->|"Target API"| API[""apps/api""]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Test Runner Architecture bridging execution control to API client components.*

Sources: `tests/src/core/runner.ts:1-50`, `tests/src/core/client.ts:1-30`, `tests/src/core/env.ts:1-25`, `tests/src/core/types.ts:1-40`

---

## 2. World Fixtures & Principal Catalog

Every test run provisions a deterministic set of database fixtures and principal identities to assert granular access control boundaries. Because IAM policies govern route access rather than database-level RLS, the test suite explicitly validates multi-tenant isolation, project scopes, and role hierarchies using defined actors.

| Principal Key | IAM Role / Policy | Scope / Access Level |
| :--- | :--- | :--- |
| `OWNER` | Account Owner | Super-admin, bypasses all policy checks [tests/spec/end-to-end.md:27-27]() |
| `ADMIN` | Account Administrator | Full access except account deletion and billing write [tests/spec/end-to-end.md:28-28]() |
| `MEMBER` | Account Member | Account-reads only; lacks project grants [tests/spec/end-to-end.md:29-29]() |
| `M_VIEWER` / `M_MANAGER` | Project Member / Manager | Per-project read, session execution, and customization [tests/spec/end-to-end.md:30-30]() |
| `BILLING` | Billing Manager | Billing read and write access only [tests/spec/end-to-end.md:31-31]() |
| `AUDITOR` | Auditor Policy | Reads and audit log exports only [tests/spec/end-to-end.md:32-32]() |
| `RO_ADMIN` | Read-Only Admin | Administrator read-only across all resources [tests/spec/end-to-end.md:33-33]() |
| `DENY_USER` | Member with Explicit Deny | Explicit deny policy overriding all allow rules [tests/spec/end-to-end.md:34-34]() |
| `NONMEMBER` | External User | Cross-account user resulting in 403 or 404 [tests/spec/end-to-end.md:35-35]() |

```mermaid
graph TD
    sub6[""Principal Provisioning & Validation Flow""]
    WorldFixture[""world.ts""] -->|"Provision Actors"| PrincipalMap[""end-to-end.md Principals""]
    PrincipalMap -->|"Owner / Admin"| AuthGate[""loadProjectForUser()""]
    PrincipalMap -->|"Deny User"| DenyGate[""Explicit Policy Evaluation""]
    AuthGate -->|"Validate"| APIEndpoint[""apps/api Routes""]
    DenyGate -->|"Reject 4xx"| APIEndpoint
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Principal provisioning mapping test actors through authorization gates.*

Sources: `tests/spec/end-to-end.md:11-35`, `tests/src/fixtures/world.ts:1-50`

---

## 3. Contract Flow Execution

Flow files implement discrete, end-to-end business logic scenarios. They simulate real-world user and system interactions, ensuring that state transitions across sessions, memory notes, and background processes remain consistent.

Key execution flows include:
- `sessions.flow.ts`: Validates session creation, prompt transmission, execution steps, and termination.
- `new-routes-coverage.flow.ts`: Ensures newly added HTTP endpoints are covered by contract specifications.
- `cli-ship.flow.ts`: Verifies CLI authentication, deployment bundling, and remote synchronization.
- `memory.flow.ts`: Tests workspace and project-level memory persistence.

Sources: `tests/src/flows/sessions.flow.ts:1-40`, `tests/src/flows/new-routes-coverage.flow.ts:1-35`, `tests/src/flows/cli-ship.flow.ts:1-30`, `tests/src/flows/memory.flow.ts:1-25`

---

## 4. Route Coverage & Verification Specs

To guarantee that no API endpoint drifts from test coverage, the suite cross-references generated route catalogs against active contract tests. The specification file `tests/spec/routes.generated.json` inventories every available HTTP route and method within the Bun/Hono server.

During execution, `new-routes-coverage.flow.ts` iterates through the route inventory and verifies that integration tests exist for each path prefix, enforcing mandatory security header checks, payload validation, and expected error codes (such as `4xx` negative assertions).

Sources: `tests/spec/routes.generated.json:1-100`, `tests/src/flows/new-routes-coverage.flow.ts:1-50`

---

# Page: Unit, Migration & Browser E2E Tests

# Unit, Migration & Browser E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/genui/references/plan-4-web.md](.agents/skills/genui/references/plan-4-web.md)
- [.agents/skills/kortix-presentation/SKILL.md](.agents/skills/kortix-presentation/SKILL.md)
- [.agents/skills/kortix-presentation/evals/evals.json](.agents/skills/kortix-presentation/evals/evals.json)
- [.agents/skills/kortix-rollback/SKILL.md](.agents/skills/kortix-rollback/SKILL.md)
- [.agents/skills/learnings/entries/2026-10-21T111814Z-run-next-dev-on-turbopack-not-webpack-webpack-dev-ignores-ev.md](.agents/skills/learnings/entries/2026-10-21T111814Z-run-next-dev-on-turbopack-not-webpack-webpack-dev-ignores-ev.md)
- [.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md](.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md)
- [.agents/skills/learnings/entries/2026-11-07T232324Z-turn-off-a-vercel-git-deploy-in-the-project-not-with-a-scrip.md](.agents/skills/learnings/entries/2026-11-07T232324Z-turn-off-a-vercel-git-deploy-in-the-project-not-with-a-scrip.md)
- [.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md](.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md)
- [.agents/skills/learnings/entries/2026-11-10T135209Z-build-the-vercel-frontend-on-a-github-runner-and-upload-it-p.md](.agents/skills/learnings/entries/2026-11-10T135209Z-build-the-vercel-frontend-on-a-github-runner-and-upload-it-p.md)
- [.deepsec/package.json](.deepsec/package.json)
- [.deepsec/pnpm-lock.yaml](.deepsec/pnpm-lock.yaml)
- [.github/workflows/terraform-apply-global.yml](.github/workflows/terraform-apply-global.yml)
- [.github/workflows/terraform-apply.yml](.github/workflows/terraform-apply.yml)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/scripts/test.env](apps/api/scripts/test.env)
- [apps/api/scripts/test.sh](apps/api/scripts/test.sh)
- [apps/api/src/platform/providers/autostop-backstop.test.ts](apps/api/src/platform/providers/autostop-backstop.test.ts)
- [apps/api/src/platform/providers/daytona.test.ts](apps/api/src/platform/providers/daytona.test.ts)
- [apps/kortix-sandbox-agent-server/bun.lock](apps/kortix-sandbox-agent-server/bun.lock)
- [apps/kortix-sandbox-agent-server/package.json](apps/kortix-sandbox-agent-server/package.json)
- [apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs](apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs)
- [apps/llm-gateway/package.json](apps/llm-gateway/package.json)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/scripts/dev-server.test.ts](apps/web/scripts/dev-server.test.ts)
- [apps/web/vercel.json](apps/web/vercel.json)
- [apps/white-label/lumen/package.json](apps/white-label/lumen/package.json)
- [apps/white-label/lumen/src/app/app/settings/account/page.tsx](apps/white-label/lumen/src/app/app/settings/account/page.tsx)
- [infra/scripts/install-trivy.sh](infra/scripts/install-trivy.sh)
- [infra/scripts/vercel-deploy-prebuilt.sh](infra/scripts/vercel-deploy-prebuilt.sh)
- [infra/terraform/README.md](infra/terraform/README.md)
- [infra/terraform/environments/dev-us-east-2/outputs.tf](infra/terraform/environments/dev-us-east-2/outputs.tf)
- [infra/terraform/environments/prod/main.tf](infra/terraform/environments/prod/main.tf)
- [infra/terraform/environments/prod/outputs.tf](infra/terraform/environments/prod/outputs.tf)
- [infra/terraform/environments/prod/variables.tf](infra/terraform/environments/prod/variables.tf)
- [infra/terraform/environments/staging-eu-west-2/outputs.tf](infra/terraform/environments/staging-eu-west-2/outputs.tf)
- [infra/terraform/modules/ecs-api/README.md](infra/terraform/modules/ecs-api/README.md)
- [infra/terraform/modules/ecs-api/main.tf](infra/terraform/modules/ecs-api/main.tf)
- [infra/terraform/modules/ecs-api/tests/worker.tftest.hcl](infra/terraform/modules/ecs-api/tests/worker.tftest.hcl)
- [infra/terraform/modules/ecs-api/variables.tf](infra/terraform/modules/ecs-api/variables.tf)
- [infra/terraform/security-baseline/iam-gha-tf-apply.tf](infra/terraform/security-baseline/iam-gha-tf-apply.tf)
- [package.json](package.json)
- [packages/agent-tunnel/package.json](packages/agent-tunnel/package.json)
- [packages/db/backfill-grandfathered-migrations.json](packages/db/backfill-grandfathered-migrations.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/dev-local.sh](scripts/dev-local.sh)
- [tests/bin/package-quality.ts](tests/bin/package-quality.ts)
- [tests/e2e/helpers/inbox.ts](tests/e2e/helpers/inbox.ts)
- [tests/migration/credit-lifetime-rollup.test.ts](tests/migration/credit-lifetime-rollup.test.ts)
- [tests/migration/credit-rpc-overloads.test.ts](tests/migration/credit-rpc-overloads.test.ts)
- [tests/migration/usage-breakdown-ledger-type.test.ts](tests/migration/usage-breakdown-ledger-type.test.ts)
- [tests/migration/wallet-ledger.test.ts](tests/migration/wallet-ledger.test.ts)
- [tests/migration/worktree-migrate.test.ts](tests/migration/worktree-migrate.test.ts)
- [tests/package.json](tests/package.json)
- [tests/unit/install-trivy.test.ts](tests/unit/install-trivy.test.ts)
- [tests/unit/prod-deploy-trust.test.ts](tests/unit/prod-deploy-trust.test.ts)
- [tests/unit/staging-vercel-build-env.test.ts](tests/unit/staging-vercel-build-env.test.ts)
- [tests/unit/test-runner-contract.test.ts](tests/unit/test-runner-contract.test.ts)
- [tests/unit/vercel-deploy-prebuilt.test.ts](tests/unit/vercel-deploy-prebuilt.test.ts)
- [tests/unit/web-ecs-workflow.test.ts](tests/unit/web-ecs-workflow.test.ts)

</details>



### Purpose and Scope
This section covers the testing infrastructure and quality assurance systems housed within the `tests/` directory and package-level test scripts. It details unit testing for infrastructure and configuration compliance [tests/unit/web-ecs-workflow.test.ts:1-25](), database migration validation suites [tests/migration/worktree-migrate.test.ts](), and browser end-to-end (E2E) testing utilities and Playwright helpers [tests/e2e/helpers/inbox.ts]().

---

### 1. Unit Testing Infrastructure & Configuration Checks

The unit testing framework relies on `vitest` to execute isolated checks on infrastructure definitions, workflow templates, and package compliance [tests/unit/web-ecs-workflow.test.ts:4-6](). Infrastructure unit tests programmatically inspect Terraform configurations and GitHub Actions workflows to prevent regression in cloud deployments.

For example, `tests/unit/web-ecs-workflow.test.ts` validates that web ECS deployment scripts correctly map service prefixes, task definitions, and secret name resolutions [tests/unit/web-ecs-workflow.test.ts:7-25](). It exercises internal deployment shell scripts [infra/scripts/ecs-deploy.sh]() using `execFileSync` to confirm expected environment variable injections [tests/unit/web-ecs-workflow.test.ts:9-20]().

```mermaid
graph TD
  A["Vitest Runner\n`tests/unit/web-ecs-workflow.test.ts`"] -->|"Executes Shell Script"| B["ECS Deploy Script\n`infra/scripts/ecs-deploy.sh`"]
  A -->|"Reads Workflow"| C["GitHub Actions\n`.github/workflows/deploy-dev.yml`"]
  A -->|"Parses Terraform"| D["Terraform Configs\n`infra/terraform/environments/dev-web-us-east-2/main.tf`"]
  B -->|"Validates Coordinates"| E["Cluster & Secret Mapping"]
  C -->|"Asserts Image Tags"| F["Immutable Frontend Artifacts"]
  D -->|"Verifies Capacity"| G["Fargate Auto-Scaling Floor"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Unit Testing Pipeline mapping Natural Language validation objectives to infrastructure code entities.*

#### Key Test Assertions
* **ECS Service Coordinates:** Validates cluster names, container names, and secrets manager paths for services like `web` [tests/unit/web-ecs-workflow.test.ts:8-24]().
* **Workflow Integrity:** Scans YAML workflow steps to guarantee environment variables such as `NEXT_PUBLIC_KORTIX_COMMIT` and dotenv private keys are correctly configured [tests/unit/web-ecs-workflow.test.ts:27-39]().
* **Terraform Module Constraints:** Ensures infrastructure modules enforce required security baselines, minimum container capacities, and log retention policies [tests/unit/web-ecs-workflow.test.ts:70-106]().

Sources:
- `tests/unit/web-ecs-workflow.test.ts` [tests/unit/web-ecs-workflow.test.ts:1-133]()
- `package.json` [package.json:34-35]()

---

### 2. Database Migration & Ledger Tests

The migration test suite (`tests/migration/`) guarantees that database schema evolution and core financial/operational ledger calculations maintain transactional integrity. These tests execute against isolated database instances via Drizzle migrations [package.json:40-45]().

Key migration verification modules include:
* `tests/migration/wallet-ledger.test.ts`: Verifies double-entry ledger constraints, account balance rollups, and transaction atomicity.
* `tests/migration/credit-lifetime-rollup.test.ts`: Validates aggregate credit computations and expiration logic.
* `tests/migration/credit-rpc-overloads.test.ts`: Ensures stored procedures and remote procedure call wrappers handle parameter type changes safely.
* `tests/migration/worktree-migrate.test.ts`: Validates zero-downtime database migration execution across isolated development worktrees.

```mermaid
graph TD
  A["Migration Test Suite\n`tests/migration/`"] -->|"Triggers Migration"| B["Drizzle Migrator\n`packages/db`"]
  B -->|"Applies Schema"| C["PostgreSQL Test DB"]
  A -->|"Executes Suite"| D["Wallet Ledger Test\n`wallet-ledger.test.ts`"]
  A -->|"Executes Suite"| E["Credit Rollup Test\n`credit-lifetime-rollup.test.ts`"]
  A -->|"Executes Suite"| F["RPC Overloads Test\n`credit-rpc-overloads.test.ts`"]
  D -->|"Verifies Balances"| C
  E -->|"Verifies Aggregates"| C
  F -->|"Verifies Procedures"| C

  classDef default stroke:#000,fill:none;
```
*Figure 2: Architecture of the Database Migration and Ledger verification suite.*

Sources:
- `package.json` [package.json:40-45]()
- `tests/migration/wallet-ledger.test.ts` []()
- `tests/migration/credit-lifetime-rollup.test.ts` []()
- `tests/migration/credit-rpc-overloads.test.ts` []()
- `tests/migration/worktree-migrate.test.ts` []()

---

### 3. Browser E2E Specs & Test Helpers

Browser end-to-end tests utilize Playwright [package.json:64]() to simulate user interactions across the web frontend (`apps/web`) and desktop shell surfaces. Test helpers coordinate fixture states, network interceptors, and asynchronous email/webhook assertions [tests/e2e/helpers/inbox.ts]().

#### Inbox and Authentication Helpers
The helper module `tests/e2e/helpers/inbox.ts` provides programmatic interfaces for capturing asynchronous messages, handling magic link authentications, and inspecting transactional email deliveries during E2E test runs. 

```typescript
// Conceptual pattern used within test helpers for inbox verification
export async function waitForInboxMessage(filter: { recipient: string }) {
  // Polls test mail server or mock sink for incoming verification links
}
```

Playwright configurations enforce strict viewport sizing, trace collection on failure, and automated test container provisioning via local Docker compose stacks defined in root control scripts [scripts/dev-local.sh:1-35]().

Sources:
- `package.json` [package.json:64]()
- `tests/e2e/helpers/inbox.ts` []()
- `scripts/dev-local.sh` [scripts/dev-local.sh:1-35]()

---

# Page: Agent Skills, Learnings & Evals

# Agent Skills, Learnings & Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/cli/src/__tests__/billing-command.test.ts](apps/cli/src/__tests__/billing-command.test.ts)
- [apps/cli/src/commands/apps.ts](apps/cli/src/commands/apps.ts)
- [apps/cli/src/commands/billing-costs.ts](apps/cli/src/commands/billing-costs.ts)
- [apps/cli/src/commands/billing.ts](apps/cli/src/commands/billing.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.test.ts](packages/sdk/src/core/session-log/turns/agent-runs.test.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.ts](packages/sdk/src/core/session-log/turns/agent-runs.ts)
- [packages/sdk/src/core/session-log/turns/segments.test.ts](packages/sdk/src/core/session-log/turns/segments.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.test.ts](packages/sdk/src/core/turns/segments/segment-turn.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.ts](packages/sdk/src/core/turns/segments/segment-turn.ts)
- [packages/sdk/src/core/turns/segments/sign-in-call.ts](packages/sdk/src/core/turns/segments/sign-in-call.ts)
- [packages/sdk/src/core/turns/segments/work-split.test.ts](packages/sdk/src/core/turns/segments/work-split.test.ts)
- [packages/sdk/src/core/turns/segments/work-split.ts](packages/sdk/src/core/turns/segments/work-split.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.test.ts](packages/sdk/src/core/turns/tools/connector-sign-in.test.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.ts](packages/sdk/src/core/turns/tools/connector-sign-in.ts)
- [packages/sdk/src/core/turns/tools/index.ts](packages/sdk/src/core/turns/tools/index.ts)
- [packages/starter/src/embedded.generated.json](packages/starter/src/embedded.generated.json)
- [packages/starter/templates/managed/skills/kortix-apps/SKILL.md](packages/starter/templates/managed/skills/kortix-apps/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-connectors/SKILL.md](packages/starter/templates/managed/skills/kortix-connectors/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/SKILL.md](packages/starter/templates/managed/skills/kortix-system/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md](packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md)
- [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md](packages/starter/templates/managed/skills/kortix-system/references/scheduling.md)
- [packages/ui/src/session/thread/session-chat.tsx](packages/ui/src/session/thread/session-chat.tsx)
- [packages/ui/src/session/thread/transcript.tsx](packages/ui/src/session/thread/transcript.tsx)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [tests/README.md](tests/README.md)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)

</details>



## Purpose and Scope
This page covers the architecture, catalog structure, and operational mechanics of agent skills, the episodic learnings ledger, and evaluation/scenario suites within Kortix CompanyOS. It details how repository-level skills are organized, symlinked, and embedded; how runtime safety rules are tracked and indexed in the learnings ledger; and how scenario suites and test runners validate agentic behavior and core flows.

---

## 1. `.agents/skills` Catalog & Architecture

Agent capabilities, runbooks, and domain references are encapsulated as modular skills located at `.agents/skills/<name>/` [AGENTS.md:107-112](). Each skill directory holds its markdown instructions, configurations, and reference subdirectories [AGENTS.md:114-115]().

### Directory Structure & Symlinking
To maintain interoperability with external harness clients (such as Claude Code or custom runtime agents), the `.claude/skills/<name>` paths are maintained as symbolic links pointing to their canonical counterparts in `.agents/skills/<name>` [AGENTS.md:109-110](). Third-party skills are added via command-line tooling (`npx skills add`) and pinned deterministically inside `skills-lock.json` [AGENTS.md:110-111]().

Managed starter templates bundle standard skills (such as `kortix-system`, `kortix-apps`, and `kortix-connectors`) under `packages/starter/templates/managed/skills/` [packages/starter/templates/managed/skills/kortix-system/SKILL.md:1-1](). These are injected into newly initialized workspaces to establish baseline execution rubrics for coding, tool use, memory protocols, and scheduling.

```mermaid
graph TD
    subgraph "Filesystem Space"
        A[".agents/skills/<name>/SKILL.md"] -->|"Symlink"| B[".claude/skills/<name>"]
        C["skills-lock.json"] -->|"Pins Version"| D["Third-Party Skills"]
        E["packages/starter/templates/managed/skills/"] -->|"Template Injection"| F["New Workspaces"]
    end
    
    subgraph "Runtime Agent Space"
        B --> G["pi Agent Harness"]
        D --> G
        F --> G
    end
```
*Diagram 1: Skill Resolution and Symlink Architecture mapping repository entities to runtime components.*

**Sources:**
- `AGENTS.md` [AGENTS.md:107-112]()
- `packages/starter/templates/managed/skills/kortix-system/SKILL.md` [packages/starter/templates/managed/skills/kortix-system/SKILL.md:1-1]()

---

## 2. Learnings Ledger (`.agents/skills/learnings/`)

The learnings ledger functions as the repository's episodic memory [-.agents/skills/learnings/MEMORY.md:1-3](). It records rules, near-misses, and architectural constraints learned through production incidents and downtime events [AGENTS.md:132-135]().

### Ledger Structure & Ingestion Pipeline
- **`MEMORY.md`**: The top-level index file listing entries newest-first with their UTC timestamp, summary rule, and markdown link [-.agents/skills/learnings/MEMORY.md:1-8](). *Generated automatically; do not edit by hand [-.agents/skills/learnings/MEMORY.md:7]().*
- **`entries/`**: Directory containing individual Markdown files for each incident, detailing the trigger surface, root cause, enforcement mechanism, and code remediation [-.agents/skills/learnings/MEMORY.md:3-5]().
- **`scripts/index.sh`**: Utility script responsible for scanning the `entries/` directory, sorting entries chronologically by timestamp, and recompiling `MEMORY.md` [-.agents/skills/learnings/MEMORY.md:7]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["entries/*.md"] -->|"Scanned by"| B["scripts/index.sh"]
        B -->|"Recompiles"| C[".agents/skills/learnings/MEMORY.md"]
    end
    
    subgraph "Validation & Enforcement"
        C -->|"Pre-commit & PR review"| D["Developer / Agent Workflow"]
        D -->|"Prevents regression of"| E["Production Incidents"]
    end
```
*Diagram 2: Learnings Ledger Dataflow connecting raw incident entries to the master index and pre-commit checks.*

**Sources:**
- `.agents/skills/learnings/MEMORY.md` [-.agents/skills/learnings/MEMORY.md:1-40]()
- `AGENTS.md` [AGENTS.md:132-138]()

---

## 3. Evals & Scenario Suites (`tests/src/`)

Verification of agent performance, API contracts, and CLI integration is managed through automated test runners and scenario suites defined under `tests/src/` [tests/src/core/local-runner.ts:1-44]().

### Test Plan & Runner Architecture
The local test runner (`tests/src/core/local-runner.ts`) compiles execution plans (`LocalTestPlan`) across multiple testing lanes [tests/src/core/local-runner.ts:27-44](). 

- **Core & Flow Lanes**: Validate black-box REST and CLI interactions against a local Supabase, API, and gateway stack [tests/README.md:33-40]().
- **Deployed Target Assertions**: Modes like `--target-smoke`, `--target-api-full`, and `--target-full` verify deployed endpoints against git SHA parity and environmental constraints [tests/src/core/local-runner.ts:46-52]().
- **Agentic Evals**: The opt-in agentic pilot (`pnpm test -- --agentic-only`) executes browser and network scenario assertions using real LLM interactions under strict isolation [tests/README.md:98-103]().

```mermaid
graph TD
    subgraph "Code Entity Space: tests/src/"
        A["local-runner.ts: buildLocalTestPlan()"] --> B["LocalTestPlan"]
        B --> C["Core / DB Lanes"]
        B --> D["Package Quality Lanes"]
        B --> E["Target / Deployed Smoke Lanes"]
    end
    
    subgraph "Execution & Validation"
        C --> F["Local Supabase & API Stack"]
        D --> G["Workspace Packages & SDK"]
        E --> H["Staging / Preview Origin"]
    end
```
*Diagram 3: Test Plan Execution Flow mapping runner logic to target environments.*

**Sources:**
- `tests/src/core/local-runner.ts` [tests/src/core/local-runner.ts:1-763]()
- `tests/README.md` [tests/README.md:33-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/platform/providers/daytona.ts](apps/api/src/platform/providers/daytona.ts)
- [apps/api/src/platform/providers/index.ts](apps/api/src/platform/providers/index.ts)
- [apps/api/src/platform/providers/platinum-app-runtime.test.ts](apps/api/src/platform/providers/platinum-app-runtime.test.ts)
- [apps/api/src/platform/providers/platinum-create-terminal.test.ts](apps/api/src/platform/providers/platinum-create-terminal.test.ts)
- [apps/api/src/platform/providers/platinum.ts](apps/api/src/platform/providers/platinum.ts)
- [apps/api/src/platform/services/session-boot-decision.test.ts](apps/api/src/platform/services/session-boot-decision.test.ts)
- [apps/api/src/platform/services/session-sandbox.test.ts](apps/api/src/platform/services/session-sandbox.test.ts)
- [apps/api/src/platform/services/session-sandbox.ts](apps/api/src/platform/services/session-sandbox.ts)
- [apps/api/src/projects/index.ts](apps/api/src/projects/index.ts)
- [apps/api/src/projects/provider-transition/provider-transition-store.test.ts](apps/api/src/projects/provider-transition/provider-transition-store.test.ts)
- [apps/api/src/snapshots/build-context-cleanup.test.ts](apps/api/src/snapshots/build-context-cleanup.test.ts)
- [apps/cli/src/__tests__/billing-command.test.ts](apps/cli/src/__tests__/billing-command.test.ts)
- [apps/cli/src/commands/apps.ts](apps/cli/src/commands/apps.ts)
- [apps/cli/src/commands/billing-costs.ts](apps/cli/src/commands/billing-costs.ts)
- [apps/cli/src/commands/billing.ts](apps/cli/src/commands/billing.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/platform-tools.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_schedules.ts)
- [apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts](apps/kortix-sandbox-agent-server/src/services/tools/platform/kortix_usage.ts)
- [apps/web/content/docs/audit-actions.mdx](apps/web/content/docs/audit-actions.mdx)
- [apps/web/src/components/iam/audit-display-helpers.test.ts](apps/web/src/components/iam/audit-display-helpers.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.ts](apps/web/src/components/iam/audit-display-helpers.ts)
- [apps/web/src/components/iam/audit-http-routes.generated.ts](apps/web/src/components/iam/audit-http-routes.generated.ts)
- [apps/web/src/components/iam/audit-tab.tsx](apps/web/src/components/iam/audit-tab.tsx)
- [apps/web/translations/de.json](apps/web/translations/de.json)
- [apps/web/translations/en.json](apps/web/translations/en.json)
- [apps/web/translations/es.json](apps/web/translations/es.json)
- [apps/web/translations/fr.json](apps/web/translations/fr.json)
- [apps/web/translations/it.json](apps/web/translations/it.json)
- [apps/web/translations/ja.json](apps/web/translations/ja.json)
- [apps/web/translations/pt.json](apps/web/translations/pt.json)
- [apps/web/translations/sr.json](apps/web/translations/sr.json)
- [apps/web/translations/zh.json](apps/web/translations/zh.json)
- [packages/db/drizzle/meta/20261109184842_snapshot.json](packages/db/drizzle/meta/20261109184842_snapshot.json)
- [packages/db/drizzle/meta/_journal.json](packages/db/drizzle/meta/_journal.json)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/schema/kortix.test.ts](packages/db/src/schema/kortix.test.ts)
- [packages/db/src/schema/kortix.ts](packages/db/src/schema/kortix.ts)
- [packages/db/src/types.ts](packages/db/src/types.ts)
- [packages/sdk/src/core/client/kortix.test.ts](packages/sdk/src/core/client/kortix.test.ts)
- [packages/sdk/src/core/client/kortix.ts](packages/sdk/src/core/client/kortix.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.test.ts](packages/sdk/src/core/session-log/turns/agent-runs.test.ts)
- [packages/sdk/src/core/session-log/turns/agent-runs.ts](packages/sdk/src/core/session-log/turns/agent-runs.ts)
- [packages/sdk/src/core/session-log/turns/segments.test.ts](packages/sdk/src/core/session-log/turns/segments.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.test.ts](packages/sdk/src/core/turns/segments/segment-turn.test.ts)
- [packages/sdk/src/core/turns/segments/segment-turn.ts](packages/sdk/src/core/turns/segments/segment-turn.ts)
- [packages/sdk/src/core/turns/segments/sign-in-call.ts](packages/sdk/src/core/turns/segments/sign-in-call.ts)
- [packages/sdk/src/core/turns/segments/work-split.test.ts](packages/sdk/src/core/turns/segments/work-split.test.ts)
- [packages/sdk/src/core/turns/segments/work-split.ts](packages/sdk/src/core/turns/segments/work-split.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.test.ts](packages/sdk/src/core/turns/tools/connector-sign-in.test.ts)
- [packages/sdk/src/core/turns/tools/connector-sign-in.ts](packages/sdk/src/core/turns/tools/connector-sign-in.ts)
- [packages/sdk/src/core/turns/tools/index.ts](packages/sdk/src/core/turns/tools/index.ts)
- [packages/sdk/src/public-surface.snapshot.json](packages/sdk/src/public-surface.snapshot.json)
- [packages/sdk/src/public-type-surface.snapshot.json](packages/sdk/src/public-type-surface.snapshot.json)
- [packages/sdk/src/react/index.ts](packages/sdk/src/react/index.ts)
- [packages/shared/src/audit-route-labels.ts](packages/shared/src/audit-route-labels.ts)
- [packages/starter/src/embedded.generated.json](packages/starter/src/embedded.generated.json)
- [packages/starter/templates/managed/skills/kortix-apps/SKILL.md](packages/starter/templates/managed/skills/kortix-apps/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-connectors/SKILL.md](packages/starter/templates/managed/skills/kortix-connectors/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/SKILL.md](packages/starter/templates/managed/skills/kortix-system/SKILL.md)
- [packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md](packages/starter/templates/managed/skills/kortix-system/references/kortix/kortix-yaml.md)
- [packages/starter/templates/managed/skills/kortix-system/references/scheduling.md](packages/starter/templates/managed/skills/kortix-system/references/scheduling.md)
- [packages/ui/dist/styles.css](packages/ui/dist/styles.css)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [packages/ui/src/session/thread/session-chat.tsx](packages/ui/src/session/thread/session-chat.tsx)
- [packages/ui/src/session/thread/transcript.tsx](packages/ui/src/session/thread/transcript.tsx)
- [tests/spec/end-to-end.md](tests/spec/end-to-end.md)
- [tests/spec/routes.generated.json](tests/spec/routes.generated.json)

</details>



## Purpose and scope

Section 9 defines Kortix-specific terms used across the CompanyOS repository and maps them to identifiable code entities. The available source excerpts establish the runtime and authentication terminology, secret-delivery strategies, database enums, starter manifest language, and end-to-end flow conventions. Where those excerpts do not establish an implementation detail, the definition is deliberately limited rather than inferred. [tests/spec/end-to-end.md:1-21]() [packages/db/src/schema/kortix.ts:77-116]() [packages/starter/src/embedded.generated.json:1-1]()

Sources: [tests/spec/end-to-end.md:1-21]() [packages/db/src/schema/kortix.ts:77-116]() [packages/starter/src/embedded.generated.json:1-1]()

## Terms

| Term | Definition and code mapping |
|---|---|
| **CompanyOS** | The product name used for this repository’s Kortix platform documentation. The available excerpts identify the implementation as Kortix: an agent harness platform with an API, web application, CLI, and sessions that run pi inside `kortixd` in an ephemeral sandbox. “CompanyOS” is not defined as a separate runtime component in the supplied code excerpts. [tests/spec/end-to-end.md:1-5]() |
| **My Kortix** | The built-in, user-facing agent described in the starter content. It routes tasks to workspace agents; `builtin_agents.my_kortix` controls whether it is included, and `default_agent` names the fallback agent for sessions or triggers that do not specify one. [packages/starter/src/embedded.generated.json:1-1]() |
| **pi** | The agent runtime used inside a session’s Kortix daemon. The end-to-end suite describes sessions as running pi inside `kortixd`, in an ephemeral per-session sandbox. The supplied excerpts do not expose pi’s classes, turn loop, or streaming implementation. [tests/spec/end-to-end.md:3-5]() |
| **kortixd** | The Kortix daemon running in the session sandbox and hosting the pi runtime. The supplied end-to-end description establishes this relationship, but does not include daemon entrypoints or internal APIs. [tests/spec/end-to-end.md:3-5]() |
| **workspace** | A Kortix project context configured by a `kortix.yaml` manifest. The starter manifest describes agents, their permitted resources, triggers, and sandboxes as workspace configuration committed alongside the workspace files. API-level project access is enforced through the application-layer IAM gate `loadProjectForUser(c, id, level)`. [packages/starter/src/embedded.generated.json:1-1]() [tests/spec/end-to-end.md:20-21]() |
| **session** | A run of an agent associated with a project/workspace. In the documented end-to-end model, a session runs pi inside `kortixd` in an ephemeral per-session sandbox. The database schema names session lifecycle states `queued`, `branching`, `provisioning`, `running`, `stopped`, `failed`, and `completed`. [tests/spec/end-to-end.md:3-5]() [packages/db/src/schema/kortix.ts:118-126]() |
| **CR** | **Change request**: a workspace change-request concept referenced in the repository’s user-facing language. The available excerpts establish that open change requests may need to be closed before changing a repository, but do not show the CR data model, routes, or lifecycle implementation. [apps/web/translations/en.json:21-36]() |
| **snapshot** | A term used by the repository’s API/SDK surface inventory, but the available excerpts do not define a snapshot’s contents, creation lifecycle, or restoration behavior. Do not conflate it with the sandbox status enum or assume a specific storage format based on these excerpts. [packages/sdk/src/public-surface.snapshot.json:1-1]() |
| **slug** | A Kortix-specific term requested for this glossary, but no supplied excerpt defines slug generation, uniqueness, normalization, or its relationship to project identifiers. Treat the precise semantics as implementation-dependent until the defining call site or schema is consulted. |
| **burst** | A Kortix-specific term requested for this glossary, but no supplied excerpt establishes its meaning or an associated class, function, or schema field. The available text does describe sessions and provider keys, but does not connect those concepts to “burst.” |
| **PAT** | Personal access token, presented as a bearer token with a `kortix_pat_…` prefix. The end-to-end conventions say PATs are stored in `account_tokens`, carry a real `userId`, and may be project-scoped through `projectId`. `supabaseAuth` accepts JWT or PAT on the listed account/project routes. [tests/spec/end-to-end.md:15-20]() |
| **agent grant** | A term for agent-specific authorization requested by this glossary, but the supplied excerpts do not define a grant data structure or enforcement function. The starter manifest does say workspace agents declare what they may use; do not treat that statement alone as a complete agent-grant implementation contract. [packages/starter/src/embedded.generated.json:1-1]() |
| **surface** | In the SDK-related filenames supplied, “public surface” refers to a recorded public API inventory, including `packages/sdk/src/public-surface.snapshot.json` and `packages/sdk/src/public-type-surface.snapshot.json`. The excerpts do not show the snapshot-generation mechanism or how changes are validated. [packages/sdk/src/public-surface.snapshot.json:1-1]() [packages/sdk/src/public-type-surface.snapshot.json:1-1]() |
| **contract lane** | A test-suite term requested for this glossary. The supplied end-to-end excerpt establishes stable flow IDs and a route-coverage specification, but does not define “contract lane” or identify a corresponding runner class or configuration field. [tests/spec/end-to-end.md:1-7]() |
| **runtime assets** | A requested term without a definition in the supplied excerpts. The starter content does establish that embedded workspace files and managed templates exist, but does not identify these as the complete runtime-asset set or specify how assets are packaged or mounted. [packages/starter/src/embedded.generated.json:1-1]() |
| **managed skill** | A skill shipped as part of Kortix’s managed starter content. A concrete example is the embedded `kortix-system` skill, which the starter instructions direct agents to load for canonical Kortix configuration and runtime guidance. The supplied excerpt does not show the skill registry or install/update implementation. [packages/starter/src/embedded.generated.json:1-1]() |
| **secret strategy** | The delivery policy for a project secret, represented by the `project_secret_strategy` enum: `runtime`, `egress`, `broker`, or `denied`. The schema says this is distinct from secret `scope`; the strategy determines how or whether the value reaches the wire. Combining declarations uses the strictest strategy in the ordered lattice, so a declaration can strengthen but not weaken delivery. [packages/db/src/schema/kortix.ts:77-106]() |
| **model gate** | A requested term not defined by the supplied excerpts. They mention model/provider credentials in localized UI strings and identify an LLM gateway in the end-to-end route conventions, but do not establish a “model gate” function, policy, or decision point. [tests/spec/end-to-end.md:18-20]() [apps/web/translations/en.json:43-50]() |

Sources: [tests/spec/end-to-end.md:1-21]() [packages/db/src/schema/kortix.ts:77-116]() [packages/starter/src/embedded.generated.json:1-1]() [apps/web/translations/en.json:21-50]() [packages/sdk/src/public-surface.snapshot.json:1-1]() [packages/sdk/src/public-type-surface.snapshot.json:1-1]()

## Natural-language names mapped to code entities

The diagrams below map documented product language to the concrete identifiers visible in the supplied excerpts. They intentionally distinguish the clearly established mappings from terms whose implementation is not shown.

### Diagram: Workspace and session vocabulary to runtime and schema identifiers

Sources: [packages/starter/src/embedded.generated.json:1-1]() [tests/spec/end-to-end.md:3-5]() [packages/db/src/schema/kortix.ts:118-126]()

```mermaid
flowchart LR
  Workspace["workspace"] --> Manifest["kortix.yaml"]
  Manifest --> Agents["builtin_agents.my_kortix"]
  Manifest --> DefaultAgent["default_agent"]
  MyKortix["My Kortix"] --> Routing["routes each task to a workspace agent"]
  Session["session"] --> Sandbox["ephemeral per-session sandbox"]
  Sandbox --> Daemon["kortixd"]
  Daemon --> Runtime["pi"]
  Session --> Lifecycle["project_session_status"]
  Lifecycle --> Queued["queued"]
  Lifecycle --> Branching["branching"]
  Lifecycle --> Provisioning["provisioning"]
  Lifecycle --> Running["running"]
  Lifecycle --> Stopped["stopped"]
  Lifecycle --> Failed["failed"]
  Lifecycle --> Completed["completed"]
```

### Diagram: Secret-delivery language to database enum and consumer identifiers

Sources: [packages/db/src/schema/kortix.ts:77-116]()

```mermaid
flowchart LR
  Strategy["secret strategy"] --> Enum["projectSecretStrategyEnum"]
  Enum --> Runtime["runtime"]
  Enum --> Egress["egress"]
  Enum --> Broker["broker"]
  Enum --> Denied["denied"]
  Runtime --> Sandbox["sandbox"]
  Egress --> Network["network"]
  Broker --> Gateway["llm_gateway"]
  Broker --> HttpBroker["http_broker"]
  Runtime --> Connector["connector"]
  Runtime --> GitProxy["git_proxy"]
  Consumer["projectSecretConsumerEnum"] --> Sandbox
  Consumer --> Gateway
  Consumer --> Connector
  Consumer --> GitProxy
  Consumer --> HttpBroker
  Consumer --> Network
```

## Implementation notes and boundaries

### Session lifecycle and sandbox terminology

The schema distinguishes sandbox-provider/status enums from project-session lifecycle states. `sandbox_status` includes `provisioning`, `active`, `stopped`, `archived`, and `error`; `sandbox_provider` includes `daytona`, `platinum`, and `e2b`. These are different enums from `project_session_status`, so “session state” and “sandbox state” should not be used interchangeably. [packages/db/src/schema/kortix.ts:60-74]() [packages/db/src/schema/kortix.ts:118-126]()

The end-to-end suite describes the session’s execution environment as ephemeral and per-session. It also states that project authorization is application-layer IAM rather than PostgreSQL RLS, and gives `loadProjectForUser(c, id, level)` as the project-access gate: `read` maps to `PROJECT_READ`, `write` to `PROJECT_WRITE`, and `manage` to `PROJECT_DELETE`. [tests/spec/end-to-end.md:3-5]() [tests/spec/end-to-end.md:20-21]()

Sources: [packages/db/src/schema/kortix.ts:60-74]() [packages/db/src/schema/kortix.ts:118-126]() [tests/spec/end-to-end.md:3-5]() [tests/spec/end-to-end.md:20-21]()

### Authentication and PAT terminology

The end-to-end conventions classify bearer credentials as JWT, PAT, API key, or preview cookie. They identify PATs as `kortix_pat_…` tokens from `account_tokens`, and API keys as `kortix_` / `kortix_sb_` tokens from `api_keys`. The documented middleware distinction matters: `supabaseAuth` accepts JWT or PAT on account/project routes; `combinedAuth` accepts a broader set on preview/server/tunnel routes; and `apiKeyAuth` is used for router routes. [tests/spec/end-to-end.md:15-20]()

Sources: [tests/spec/end-to-end.md:15-21]()

### Secret strategy semantics

`projectSecretStrategyEnum` is explicitly a delivery strategy, not an ownership/scope label. Its values mean:

- `runtime`: plaintext is injected into the sandbox environment.
- `egress`: a shaped handle is injected; an egress proxy attaches the actual credential for a host/method/path.
- `broker`: a handle or session-scoped gateway key is injected; a named Kortix chokepoint attaches the credential.
- `denied`: the value is not injected, and the name is not emitted.

The schema documents the ordering as a strictness lattice and says composition takes the maximum, preventing a declaration from weakening delivery. [packages/db/src/schema/kortix.ts:77-106]()

Sources: [packages/db/src/schema/kortix.ts:77-106]()

## Identifier reference

| Identifier | Glossary use |
|---|---|
| `kortixSchema` | Drizzle schema namespace for the `kortix` PostgreSQL schema. [packages/db/src/schema/kortix.ts:25-25]() |
| `projectSecretStrategyEnum` | Database enum backing secret delivery strategy. [packages/db/src/schema/kortix.ts:101-106]() |
| `projectSecretConsumerEnum` | Database enum naming services allowed to receive a decrypted project secret. [packages/db/src/schema/kortix.ts:108-116]() |
| `projectSessionStatusEnum` | Database enum for project-session lifecycle states. [packages/db/src/schema/kortix.ts:118-126]() |
| `loadProjectForUser(c, id, level)` | Documented project authorization gate and access-level mapping. [tests/spec/end-to-end.md:20-21]() |
| `kortix.yaml` | Workspace manifest named in the starter content. [packages/starter/src/embedded.generated.json:1-1]() |
| `public-surface.snapshot.json` | SDK public-surface snapshot filename; its generation/validation behavior is not shown in the supplied excerpts. [packages/sdk/src/public-surface.snapshot.json:1-1]() |

Sources: [packages/db/src/schema/kortix.ts:25-25]() [packages/db/src/schema/kortix.ts:101-126]() [tests/spec/end-to-end.md:20-21]() [packages/starter/src/embedded.generated.json:1-1]() [packages/sdk/src/public-surface.snapshot.json:1-1]()
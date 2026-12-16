# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/readme/hero.webp](.github/readme/hero.webp)
- [README.md](README.md)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.ts)
- [apps/server/src/provider/providerMaintenanceRunner.test.ts](apps/server/src/provider/providerMaintenanceRunner.test.ts)
- [apps/server/src/provider/providerMaintenanceRunner.ts](apps/server/src/provider/providerMaintenanceRunner.ts)
- [apps/server/src/provider/testUtils/providerRegistryMock.ts](apps/server/src/provider/testUtils/providerRegistryMock.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [docs/README.md](docs/README.md)
- [docs/internals/adding-a-provider.md](docs/internals/adding-a-provider.md)
- [docs/internals/providers.md](docs/internals/providers.md)
- [docs/user/install.md](docs/user/install.md)
- [docs/user/secrets-1password-connect.md](docs/user/secrets-1password-connect.md)
- [docs/user/secrets-1password-service-account.md](docs/user/secrets-1password-service-account.md)
- [docs/user/secrets.md](docs/user/secrets.md)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/provider-core/src/server/ProviderLatestVersions.test.ts](packages/provider-core/src/server/ProviderLatestVersions.test.ts)
- [packages/provider-core/src/server/ProviderLatestVersions.ts](packages/provider-core/src/server/ProviderLatestVersions.ts)
- [packages/provider-core/src/server/maintenance.ts](packages/provider-core/src/server/maintenance.ts)
- [packages/provider-core/src/server/maintenanceResolver.test.ts](packages/provider-core/src/server/maintenanceResolver.test.ts)
- [packages/provider-core/src/server/maintenanceResolver.ts](packages/provider-core/src/server/maintenanceResolver.ts)
- [packages/provider-grok/src/server/driver.test.ts](packages/provider-grok/src/server/driver.test.ts)
- [packages/provider-grok/src/server/driver.ts](packages/provider-grok/src/server/driver.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)
- [scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts](scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts)

</details>



T3 Code is an agent harness control surface designed to provide a high-performance, remote-ready interface for controlling AI coding agents. It integrates deeply with local development tools, including Git for version control and native terminals for command execution [docs/user/install.md:1-5](). The system is built on a client-server architecture supporting multiple frontend surfaces—web, desktop, and mobile—all connecting to a unified Node.js backend (`apps/server`) [apps/server/package.json:1-37]().

The platform operates as an open-source, "bring-your-own-subscription" alternative, wrapping existing provider command-line interfaces (CLIs) and SDKs such as **Claude Code**, **Codex**, **Cursor**, **Grok**, and **OpenCode** [apps/server/package.json:38-65]().

Sources: [apps/server/package.json:1-65](), [docs/user/install.md:1-5]()

---

## Key Capabilities

- **Multi-Provider Orchestration**: T3 Code manages and controls multiple AI coding agent runtimes through a unified interface, orchestrating their CLI tools and SDKs under a common orchestration engine [apps/server/package.json:38-65]().
- **Deep Git Integration**: T3 Code tightly integrates with version control via VCS services, handling worktree modes, checkpoints, diffs, and pull request linking [apps/server/package.json:56-65]().
- **Remote-First Architecture**: Built to support local and remote usage, enabling connections through local networks, Tailscale VPN, SSH tunneling, and managed relay infrastructure [package.json:1-10]().
- **Multi-Surface Client Applications**: Offers a React web SPA (`apps/web`), Electron desktop application (`apps/desktop`), and React Native mobile app (`apps/mobile`) communicating over a WebSocket-based Effect RPC protocol [apps/web/package.json:1-15](), [apps/desktop/package.json:1-12](), [apps/server/package.json:1-37]().

Sources: [apps/server/package.json:1-65](), [apps/web/package.json:1-15](), [apps/desktop/package.json:1-12](), [package.json:1-10]()

---

## System Architecture

The T3 Code monorepo is organized into shared contracts, frontend applications, a Node.js backend server (`apps/server`), and infrastructure relay services [pnpm-workspace.yaml:1-8](), [apps/server/package.json:1-37](). Clients communicate with the backend server via an Effect RPC protocol over WebSockets [apps/server/package.json:10-37]().

### Diagram: System Architecture Bridge (Natural Language to Code Entity Space)

```mermaid
---
title: "System Architecture: Natural Language Space to Code Entity Space"
---
graph TD
    subgraph "NaturalLanguageSpace"
        User["User"]
        Task["UserCodingTask"]
    end

    subgraph "CodeEntitySpaceServer"
        Server["bin.ts"]
        OrchEng["OrchestrationEngine"]
        GitMgr["GitWorkflowService"]
        ProvSvc["ProviderService"]
    end

    subgraph "CodeEntitySpaceClient"
        WebApp["ChatView.tsx"]
        DesktopApp["boot.cjs"]
    end

    User --> WebApp
    User --> DesktopApp
    WebApp -- "EffectRPC" --> Server
    DesktopApp -- "EffectRPC" --> Server
    Server --> OrchEng
    OrchEng --> ProvSvc
    OrchEng --> GitMgr
    GitMgr --> Task
```

Sources: [apps/server/package.json:10-37](), [apps/desktop/package.json:1-10]()

---

## Core Domain Concepts

T3 Code relies on core domain concepts bridging the UI and the backend read model:

| Concept          | Description                                                                                 | Code Reference / Location                                 |
|------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------|
| **Environment**  | A backend runtime instance managing state, environment identity, and machine context.       | [apps/server/package.json:1-37]()                        |
| **Project**      | A workspace rooted at a directory, tracked on branch/worktree level.                        | [package.json:1-10]()                                    |
| **Thread**       | A conversational chat session between user and AI bound to a project and environment.      | [apps/server/package.json:10-37]()                       |
| **Turn**         | A single interaction or iteration in a thread, including AI responses and side effects.    | [apps/server/package.json:10-37]()                       |
| **Activity**     | Detailed operations within a turn (shell commands run, API tool usage, AI completions).      | [apps/server/package.json:38-65]()                       |
| **Checkpoint**   | Snapshots of workspace state managed in Git, supporting revert and diff viewing.            | [apps/server/package.json:56-65]()                       |

### Diagram: Domain Entities Bridge (Natural Language to Code Entity Space)

```mermaid
---
title: "Domain Entities Bridge: Natural Language Space to Code Entity Space"
---
graph LR
    subgraph "NaturalLanguageSpace"
        UserInput["ConversationalPrompt"]
        Codebase["WorkspaceDirectory"]
    end

    subgraph "CodeEntitySpace"
        Environment["ServerEnvironment"]
        Project["ProjectId"]
        Thread["ThreadId"]
        Turn["OrchestrationEngine"]
        Checkpoint["CheckpointReactor"]
    end

    UserInput --> Thread
    UserInput --> Turn
    Codebase --> Project
    Codebase --> Environment
    Turn --> Checkpoint
```

Sources: [apps/server/package.json:10-65](), [package.json:1-10]()

---

## Next Steps

For detailed information on these foundational topics, consult the following child pages:

- **[Getting Started & First Run](#1.1)** — Covers prerequisites, installing dependencies with `vp`, running the developer stack, pairing your first client, and exploring common local development entrypoints (web, desktop, server) [docs/user/install.md:1-50]().
- **[Core Concepts: Projects, Threads, Turns, Environments](#1.2)** — Defines domain models like workspace roots, environment identities, threads, turns, and checkpoints, detailing how they surface in UI read models and orchestration contracts [apps/server/package.json:10-65]().

Sources: [package.json:1-25](), [docs/user/install.md:1-50]()

---

# Page: Getting Started & First Run

# Getting Started & First Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/SKILL.md](.agents/skills/test-t3-app/SKILL.md)
- [.agents/skills/test-t3-app/agents/openai.yaml](.agents/skills/test-t3-app/agents/openai.yaml)
- [.agents/skills/test-t3-mobile/scripts/pair-client.sh](.agents/skills/test-t3-mobile/scripts/pair-client.sh)
- [.github/actions/ci-changes/action.yml](.github/actions/ci-changes/action.yml)
- [.github/scripts/ci-changes.cjs](.github/scripts/ci-changes.cjs)
- [.github/scripts/ci-changes.d.cts](.github/scripts/ci-changes.d.cts)
- [AGENTS.md](AGENTS.md)
- [apps/server/src/cli/install.test.ts](apps/server/src/cli/install.test.ts)
- [apps/server/src/cli/install.ts](apps/server/src/cli/install.ts)
- [apps/server/src/cli/invocation.test.ts](apps/server/src/cli/invocation.test.ts)
- [apps/server/src/cli/invocation.ts](apps/server/src/cli/invocation.ts)
- [apps/server/src/cli/uninstall.test.ts](apps/server/src/cli/uninstall.test.ts)
- [apps/server/src/cli/uninstall.ts](apps/server/src/cli/uninstall.ts)
- [apps/server/src/cli/up.connect.test.ts](apps/server/src/cli/up.connect.test.ts)
- [apps/server/src/cli/up.test.ts](apps/server/src/cli/up.test.ts)
- [apps/server/src/cli/up.ts](apps/server/src/cli/up.ts)
- [apps/server/src/cli/update.test.ts](apps/server/src/cli/update.test.ts)
- [apps/server/src/cli/update.ts](apps/server/src/cli/update.ts)
- [apps/server/src/cloud/pinnedRuntime.test.ts](apps/server/src/cloud/pinnedRuntime.test.ts)
- [apps/server/src/cloud/pinnedRuntime.ts](apps/server/src/cloud/pinnedRuntime.ts)
- [apps/server/src/cloud/selfUpdate.test.ts](apps/server/src/cloud/selfUpdate.test.ts)
- [apps/server/src/cloud/selfUpdate.ts](apps/server/src/cloud/selfUpdate.ts)
- [apps/server/src/device/deviceToolMaintenance.test.ts](apps/server/src/device/deviceToolMaintenance.test.ts)
- [apps/server/src/device/deviceToolMaintenance.ts](apps/server/src/device/deviceToolMaintenance.ts)
- [apps/web/scripts/warm-dep-cache.ts](apps/web/scripts/warm-dep-cache.ts)
- [docs/operations/development.md](docs/operations/development.md)
- [scripts/check-changed-command.test.ts](scripts/check-changed-command.test.ts)
- [scripts/check-changed-command.ts](scripts/check-changed-command.ts)
- [scripts/check-changed.test.ts](scripts/check-changed.test.ts)
- [scripts/check-changed.ts](scripts/check-changed.ts)
- [scripts/dev-runner.test.ts](scripts/dev-runner.test.ts)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)
- [scripts/knip-schemas.test.ts](scripts/knip-schemas.test.ts)
- [scripts/knip-schemas.ts](scripts/knip-schemas.ts)
- [scripts/mobile-native-static-check.test.ts](scripts/mobile-native-static-check.test.ts)
- [scripts/mobile-native-static-check.ts](scripts/mobile-native-static-check.ts)
- [scripts/profile-startup-modules.mjs](scripts/profile-startup-modules.mjs)
- [scripts/profile-startup.mjs](scripts/profile-startup.mjs)
- [scripts/profile-startup.test.ts](scripts/profile-startup.test.ts)
- [scripts/smoke-desktop-app.ts](scripts/smoke-desktop-app.ts)

</details>



## Purpose and Scope

This document details prerequisites, dependency installation, running the development stack via Vite+ (`vp`), pairing the first client, and common local development entrypoints for the T3 Code system (`https://github.com/pingdotgg/t3code`). It also outlines where user documentation resides under `docs/user/`, and explains how remote-access setup differs from local mode.

Sources: [`docs/operations/development.md:1-126`](), [`scripts/dev-runner.ts:28-100`](), [`docs/user/remote-access.md:1-109`]()

---

## Prerequisites & Provider Setup

T3 Code is an AI-powered coding assistant built on a multi-provider agent harness with deep Git integration. Prior to use, one or more supported AI coding providers must be installed and authenticated. Providers available:

| Provider     | Installation & Authentication                                       |
|--------------|--------------------------------------------------------------------|
| Codex        | Install CLI from https://developers.openai.com/codex/cli;<br>`codex login`|
| Claude       | Install Claude Code from https://claude.com/product/claude-code;<br>`claude auth login`|
| Cursor       | Install Cursor CLI from https://cursor.com/cli;<br>`agent login`  |
| Grok Build   | Install Grok CLI from https://x.ai/cli;<br>`grok login`            |
| OpenCode     | Install OpenCode from https://opencode.ai;<br>`opencode auth login`|
| Antigravity  | Managed via T3 Code's desktop/web app settings; Google sign-in    |

System and tooling requirements:

- **Node.js:** Version 26 is pinned in package requirements and provisioned via `vp` [`docs/operations/development.md:5-7`]().
- **pnpm / Vite+ CLI (`vp`):** Workspace build orchestration tool used for repository commands [`docs/operations/development.md:5-11`]().

Sources: [`docs/operations/development.md:5-11`](), [`AGENTS.md:1-35`]()

---

## Installation & Dependency Management

The repository is a monorepo managed using pnpm workspaces and Vite+ (`vp`) for build orchestration [`docs/operations/development.md:5-11`]().

**Installation steps:**

1. **Install Vite+ (`vp`):** Follow setup instructions from the root repository documentation [`docs/operations/development.md:5-9`]().
2. **Install repository dependencies:**
   ```bash
   vp i
   ```
   This installs workspace dependencies and provisions pinned toolchains [`docs/operations/development.md:9-9`]().

### Dependency Layout

- `apps/` folder holds main applications: `server`, `web`, `desktop`, `mobile` [`AGENTS.md:25-31`]().
- `packages/` contain shared code: `contracts`, `client-runtime`, `shared`, and provider packages [`AGENTS.md:70-73`]().

Sources: [`docs/operations/development.md:5-11`](), [`AGENTS.md:25-31`]()

---

## Running the Development Stack & Local Entrypoints

Development tasks are managed via `vp run` commands, driven by `scripts/dev-runner.ts` [`scripts/dev-runner.ts:1-30`] which coordinates process spawns and port bindings.

| Mode          | Command               | Description                         |
|---------------|-----------------------|-----------------------------------|
| Full stack    | `vp run dev`          | Runs server, web frontend, client runtime [`docs/operations/development.md:53-54`] |
| Server only   | `vp run dev:server`   | Starts backend server only [`docs/operations/development.md:53-54`] |
| Web only      | `vp run dev:web`      | Runs web SPA frontend only [`docs/operations/development.md:53-54`] |
| Desktop       | `vp run dev:desktop`  | Runs Electron desktop app + web [`docs/operations/development.md:53-54`] |

Typical base ports allocated in `scripts/dev-runner.ts` [`scripts/dev-runner.ts:28-32`]():
- Server API base port: `13773` [`scripts/dev-runner.ts:29-29`]().
- Web frontend base port: `5733` [`scripts/dev-runner.ts:30-30`]().

```bash
vp run dev
```

Sources: [`docs/operations/development.md:51-58`](), [`scripts/dev-runner.ts:28-90`]()

---

## Port Allocation & State Isolation

Port allocation and workspace isolation are handled dynamically:

- Port offsets are calculated or determined to avoid collisions across concurrent worktree instances [`docs/operations/development.md:71-74`]().
- User data (such as SQLite databases and logs) defaults to `.t3/userdata` for linked worktrees or `~/.t3/dev/userdata` for the main checkout, unless overridden via `--home-dir` or `T3CODE_HOME` [`docs/operations/development.md:60-66`]().
- The first start in a worktree seeds its database from a snapshot of `~/.t3/userdata/statev2.sqlite` if available and within size limits [`docs/operations/development.md:63-66`]().

Sources: [`docs/operations/development.md:60-76`](), [`scripts/dev-runner.ts:115-142`]()

---

## Pairing the First Client

Client connections to a T3 Code server use secure tokens and handshake logic:

1. When starting the dev stack or server, a pairing URL with an ephemeral authorization token is generated [`docs/operations/development.md:10-14`]().
2. Opening the pairing URL in a browser or desktop client establishes an authenticated session over WebSockets.
3. Subsequent client reconnections leverage stored credentials or device authorization flows [`docs/user/remote-access.md:32-36`](), [`docs/user/remote-access.md:85-99`]() [docs/user/remote-access.md]().

Sources: [`docs/operations/development.md:10-14`](), [`docs/user/remote-access.md:32-99`]()

---

## Remote Access Setup vs Local Mode

Local mode assumes clients and server run on the same machine or local network. Remote access relies on tunneling infrastructure, Tailscale, or T3 Connect [`docs/user/remote-access.md:1-29`]().

| Setup Context          | Description                                       | Notes                                               |
|-------------------------|-------------------------------------------------|-----------------------------------------------------|
| **Local (default)**     | Clients connect to server on loopback ports.    | Simplest local development setup.                   |
| **T3 Connect relay**    | Cloud relay infrastructure tunnels client connections. | Configured via `t3 up` or desktop settings [`docs/user/remote-access.md:6-22`]. |
| **Tailscale sharing**   | Publishes server over tailnet DNS [`docs/user/remote-access.md:75-83`]. | Secure access across private network nodes. |
| **Background service**  | System daemon configuration via systemd / launchd. | Managed through `apps/server/src/cloud/bootService.ts` [apps/server/src/cloud/bootService.ts](). |

Sources: [`docs/user/remote-access.md:1-99`](), [`apps/server/src/cloud/bootService.ts:1-166`]()

---

## User Documentation Location

User-oriented documentation lives under the `docs/user/` directory [`AGENTS.md:76-76`](). Key guides include:

| File                          | Purpose                              |
|-------------------------------|------------------------------------|
| `docs/user/install.md`         | Installation and setup instructions [`scripts/check-changed.test.ts:48-48`] |
| `docs/user/remote-access.md`   | Remote access, T3 Connect, and LAN pairing [`docs/user/remote-access.md:1-109`] |
| `docs/user/faq.md`             | Frequently asked questions           |

Sources: [`docs/user/remote-access.md:1-109`](), [`scripts/check-changed.test.ts:48-48`]()

---

## Code Entity Mapping & Data Flow

### Diagram 1: Dev Runner Initialization to Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    U1["Execute vp run dev stack"]
    U2["Resolve Ports and Database Seeding"]
    U3["Authenticate and Pair Client Session"]
  end

  subgraph "CodeEntitySpace"
    C1["scripts/dev-runner.ts::runDevRunnerWithInput"]
    C2["scripts/dev-runner.ts::createDevRunnerEnv"]
    C3["apps/server/src/cloud/bootService.ts::bootServiceUnitPath"]
    C4["apps/server/src/cli/connect.ts::authorizeCli"]
  end

  U1 --> C1
  U1 --> C2
  U2 --> C3
  U3 --> C4
```
*Figure 1: Mapping user initialization commands and pairing flows to entrypoint modules and Effect services in the codebase.*

Sources: [`scripts/dev-runner.ts:26-101`](), [`apps/server/src/cloud/bootService.ts:94-133`](), [`apps/server/src/cli/invocation.ts:1-70`]()

---

### Diagram 2: Connection Pipeline and Service Deployment Model

```mermaid
graph LR
  subgraph "LocalMode"
    L1["Developer executes vp run dev"]
    L2["scripts/dev-runner.ts spawns server & web"]
    L3["Server binds BASE_SERVER_PORT 13773"]
  end

  subgraph "RemoteAccessMode"
    R1["User invokes t3 up or T3 Connect"]
    R2["apps/server/src/cloud/bootService.ts configures systemd/launchd"]
    R3["apps/server/src/cli/invocation.ts resolves CLI environment"]
  end

  L1 --> L2 --> L3
  R1 --> R2 --> R3
```

*Figure 2: Architectural split between local CLI dev runner flows and persistent remote background service orchestration.*

Sources: [`scripts/dev-runner.ts:26-101`](), [`apps/server/src/cloud/bootService.ts:94-133`](), [`apps/server/src/cli/invocation.ts:52-128`]()

---

# Page: Core Concepts: Projects, Threads, Turns, Environments

# Core Concepts: Projects, Threads, Turns, Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/useSidebarRowThreadKey.ts](apps/mobile/src/features/threads/useSidebarRowThreadKey.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [packages/client-runtime/src/state/entities.test.ts](packages/client-runtime/src/state/entities.test.ts)
- [packages/client-runtime/src/state/models.ts](packages/client-runtime/src/state/models.ts)
- [packages/client-runtime/src/state/threadExecution.test.ts](packages/client-runtime/src/state/threadExecution.test.ts)
- [packages/client-runtime/src/state/threadExecution.ts](packages/client-runtime/src/state/threadExecution.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/client-runtime/src/state/threadShell.test.ts](packages/client-runtime/src/state/threadShell.test.ts)
- [packages/client-runtime/src/state/threadShell.ts](packages/client-runtime/src/state/threadShell.ts)
- [packages/contracts/src/model.ts](packages/contracts/src/model.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)
- [packages/shared/src/model.test.ts](packages/shared/src/model.test.ts)
- [packages/shared/src/model.ts](packages/shared/src/model.ts)

</details>



## Purpose and Scope

This page defines the primary domain entities and product concepts within the T3Code system. It details how these concepts are structured in the data model (`[packages/contracts/src/orchestrationV2.ts:1-192]()`), how they are orchestrated by the backend (`[apps/server/src/orchestration-v2/Orchestrator.ts:1-77]()` and `[apps/server/src/orchestration-v2/ProjectionStore.ts:1-50]()`), and how they are managed via thread services (`[apps/server/src/orchestration-v2/ThreadManagementService.ts:1-80]()`). The goal is to provide a technical understanding of these core domain models, execution lifecycles, and code entity mappings for system implementers and integrators.

Sources:  
`packages/contracts/src/orchestrationV2.ts:1-192`  
`apps/server/src/orchestration-v2/Orchestrator.ts:1-77`  
`apps/server/src/orchestration-v2/ProjectionStore.ts:1-50`  
`apps/server/src/orchestration-v2/ThreadManagementService.ts:1-80`

---

## System Domain Model

The T3Code orchestration engine manages a hierarchical contract model designed to support AI coding assistance with deep Git integration, multi-provider execution, and environment isolation.

| Concept       | Code Entity                      | Description                                                                                  |
| ------------- | ------------------------------- | --------------------------------------------------------------------------------------------|
| **Environment**| `EnvironmentId` (`string`)       | Logical runtime isolation location where the server operates (local, remote, or cloud) `[packages/contracts/src/orchestrationV2.ts:70-78]()` |
| **Project**    | `ProjectId` (`string`)           | Workspace root folder, typically a Git repo root directory `[packages/contracts/src/orchestrationV2.ts:31-31]()`          |
| **Thread**     | `ThreadId` (`string`)            | Persistent conversation session, container for multiple turns `[packages/contracts/src/orchestrationV2.ts:40-40]()`  |
| **Turn**      | `RunId` / `RunAttemptId` (`string`) | Discrete interaction cycle: user input and AI response/action `[packages/contracts/src/orchestrationV2.ts:36-37]()`           |
| **Activity**  | `OrchestrationV2TurnItem`        | Fine-grained events within a turn (tool calls, thinking, logs) forming the work log timeline `[packages/contracts/src/orchestrationV2.ts:42-42]()` |
| **Checkpoint**| `CheckpointId` / `CheckpointRef` | Git-backed source snapshot at turn boundaries for diffs and rollbacks `[packages/contracts/src/orchestrationV2.ts:11-14]()`    |

Sources:  
`packages/contracts/src/orchestrationV2.ts:11-78`

---

## Environments and Projects

### Environment

An **Environment** represents the runtime context in which the T3Code server executes. This could be a local machine runtime, a cloud workspace, or a remote development machine. It provides an isolation boundary for orchestration and resource management.

- Identified by a unique `EnvironmentId` scalar type (`[packages/contracts/src/orchestrationV2.ts:77-77]()`).
- Environments manage distinct connection parameters, agent capabilities, and VCS configurations.
- Link origins (`OrchestrationV2LinkOrigin`) bind sessions to specific client access scopes (`[packages/contracts/src/orchestrationV2.ts:116-121]()`).

### Project

A **Project** is a workspace root folder, typically tied to a Git repository. It aggregates source code and project-specific configuration.

- Identified by a unique `ProjectId` (`[packages/contracts/src/orchestrationV2.ts:31-31]()`).
- Projects exist within a specific environment context and organize collections of active or settled threads.

Sources:  
`packages/contracts/src/orchestrationV2.ts:31-121`

---

## Threads, Turns, and Lineage

### Thread

A **Thread** (identified by `ThreadId`) is the primary AI interaction aggregate, representing a persistent conversational session about a particular coding task or investigation.

- Represented in the contracts layer by `OrchestrationV2AppThread` and lineage definitions (`[packages/contracts/src/orchestrationV2.ts:167-173]()`).
- Holds conversation history, active run status, model selection parameters, and parent-child lineage (supporting forks and subagents).
- Subagents and side chats live inside their parent's view, separated via `isListedThreadLineage` (`[packages/contracts/src/orchestrationV2.ts:176-177]()`).

### Turn

A **Turn** marks a single interaction cycle consisting of a user prompt, command dispatch, and the resulting AI response sequence.

- Managed through `Orchestrator.ts` execution workflows and recorded in `ProjectionStore.ts` (`[apps/server/src/orchestration-v2/Orchestrator.ts:50-70]()`).
- Progresses through state machines handling tool execution, approvals, and user input questions.

Sources:  
`packages/contracts/src/orchestrationV2.ts:167-177`  
`apps/server/src/orchestration-v2/Orchestrator.ts:50-70`

---

## Activities, Work Logs, and Provider Integration

### Activities

Within each turn, AI progress and agent reasoning are broken down into **Activities** (projected as `OrchestrationV2TurnItem` items). These represent fine-grained sub-actions:

- Invoking shell commands or workspace files
- Performing semantic searches and reading code references
- Executing code modifications and patches
- Managing subagent workflows (`OrchestrationV2Subagent`, `[apps/server/src/orchestration-v2/Orchestrator.ts:55-63]()`)

### Work Logs

The backend projection store updates read models and project turn items via `ProjectionStore.ts` (`[apps/server/src/orchestration-v2/ProjectionStore.ts:35-45]()`). Providers stream execution steps, which are processed by event loggers and projection stores.

Sources:  
`apps/server/src/orchestration-v2/Orchestrator.ts:55-63`  
`apps/server/src/orchestration-v2/ProjectionStore.ts:35-45`

---

## Checkpoints and State Rewinding

**Checkpoints** are Git-backed source snapshots tied to turn boundaries. They enable:

- Deterministic diff generation for each turn (`[apps/server/src/orchestration-v2/Orchestrator.ts:110-112]()`).
- Reverting workspace state to previous execution checkpoints via `CheckpointServiceV2` (`[apps/server/src/orchestration-v2/Orchestrator.ts:111-111]()`).
- Establishing baseline source control context for forked threads and subagents.

Sources:  
`apps/server/src/orchestration-v2/Orchestrator.ts:110-112`

---

## Data Flow: Natural Language Space to Code Entity Space

Title: "NaturalLanguageToCodeEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_User["\"User Prompt Input\""]
        NL_Thread["\"Persistent Chat Thread\""]
        NL_Turn["\"Turn User Prompt to AI Response\""]
    end

    subgraph "CodeEntitySpace"
        ThreadId_CE["\"ThreadId ('thread-1')\""]
        TurnId_CE["\"RunId ('run-1')\""]
        AppThread_CE["\"OrchestrationV2AppThread\""]
        ProjectedItem_CE["\"OrchestrationV2TurnItem\""]
    end

    subgraph "RuntimeAndUISpace"
        Orchestrator_Srv["\"Orchestrator.ts\""]
        ProjectionStore_Srv["\"ProjectionStore.ts\""]
        ThreadMgmt_Srv["\"ThreadManagementService.ts\""]
    end

    NL_User --> NL_Thread
    NL_Thread --> NL_Turn

    NL_Turn --> TurnId_CE
    NL_Thread --> ThreadId_CE

    ThreadId_CE --> AppThread_CE
    TurnId_CE --> ProjectedItem_CE
    AppThread_CE --> Orchestrator_Srv
    Orchestrator_Srv --> ProjectionStore_Srv
    ProjectionStore_Srv --> ProjectedItem_CE
    ThreadId_CE --> ThreadMgmt_Srv
```

This diagram illustrates how user-facing chat concepts map directly onto contract types (`OrchestrationV2AppThread`, `OrchestrationV2TurnItem`) and backend runtime services (`Orchestrator.ts`, `ProjectionStore.ts`, `ThreadManagementService.ts`).

Sources:  
`packages/contracts/src/orchestrationV2.ts:31-192`  
`apps/server/src/orchestration-v2/Orchestrator.ts:30-77`  
`apps/server/src/orchestration-v2/ProjectionStore.ts:30-50`  
`apps/server/src/orchestration-v2/ThreadManagementService.ts:148-180`

---

## Turn Execution and Activity Ingestion Flow

Title: "TurnExecutionAndActivityIngestionFlow"
```mermaid
sequenceDiagram
    participant TM as "ThreadManagementService.ts"
    participant Orch as "Orchestrator.ts"
    participant Proj as "ProjectionStore.ts"

    TM->>Orch: "Dispatch orchestration command"
    Orch->>Proj: "Apply domain event & update projection store"
    Proj-->>Orch: "Return updated read model projection"
    Orch->>TM: "Return thread execution result"
```

This sequence details the dispatch flow from the thread management service through orchestrator components down to the projection store read model.

Sources:  
`apps/server/src/orchestration-v2/ThreadManagementService.ts:166-180`  
`apps/server/src/orchestration-v2/Orchestrator.ts:100-150`  
`apps/server/src/orchestration-v2/ProjectionStore.ts:1-50`

---

## Environment Modes and Thread Contexts

Threads operate within specific environment and execution modes governing workspace access:

- **Local Mode**: Executes directly against the active Git worktree in the primary environment.
- **Worktree Mode**: Isolates changes to a dedicated Git worktree managed by the environment runtime.

Draft state and connection modes are persisted via server settings and managed through command dispatch pipelines (`[apps/server/src/orchestration-v2/ThreadManagementService.ts:75-105]()`).

Sources:  
`apps/server/src/orchestration-v2/ThreadManagementService.ts:75-105`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the T3Code system, covering the client-server design, multi-process model, and core architectural patterns. It establishes foundational concepts that are expanded in the following child pages:

- For monorepo organization and build tooling, see [Monorepo Structure](#2.1)  
- For deployment models (web SPA vs. Electron desktop), see [Application Deployment Models](#2.2)  
- For WebSocket and RPC communication patterns, see [Frontend-Backend Communication](#2.3)  
- For event sourcing and orchestration details, see [Event Sourcing Architecture](#2.4)  

Sources: [apps/web/package.json:1-12](), [apps/server/package.json:1-24](), [packages/contracts/package.json:9-22]()

## Client-Server Architecture

T3Code uses a **client-server architecture** where the frontend, implemented primarily as a React SPA (`apps/web`), communicates with a Node.js/Bun backend (`apps/server`) via WebSocket-based RPC and HTTP [apps/web/package.json:1-12](), [apps/server/package.json:10-24](). There are three main client surfaces:
- **Web application**: runs in standard browsers (`apps/web`) [apps/web/package.json:1-12]()  
- **Electron desktop application**: wraps the web interface in a native shell alongside a local backend sidecar (`apps/desktop`) [apps/desktop/package.json:1-13]()  
- **React Native mobile application**: shares core client runtime packages and contracts with web (`apps/mobile`) [apps/mobile/package.json:1-76]()  

All clients share common TypeScript contracts and runtime abstractions defined in `@t3tools/contracts` and `@t3tools/client-runtime` [packages/contracts/package.json:9-22](), [apps/mobile/package.json:75-76]().

### Topology and Code Entity Mapping
```mermaid
graph TB
    subgraph "Frontend Layer [@t3tools/web]"
        WebApp["AppRoot<br/>apps/web/package.json"]
        Router["Router<br/>@tanstack/react-router"]
        ClientRuntime["ClientRuntime<br/>@t3tools/client-runtime"]
    end
    
    subgraph "Backend Layer [t3 / apps/server]"
        WsServer["websocketRpcRouteLayer<br/>apps/server/src/ws.ts"]
        ServerEntry["ServerEntry<br/>apps/server/src/bin.ts"]
    end
    
    subgraph "Core Services [Backend]"
        OrchestrationEngine["Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
        GitManager["GitManager<br/>apps/server/src/git/GitManager.ts"]
        TerminalManager["TerminalManager<br/>apps/server/src/terminal/Manager.ts"]
    end
    
    subgraph "Persistence Layer"
        SqlitePersistence["SqlitePersistence<br/>apps/server/src/persistence/Sqlite.ts"]
    end

    WebApp --> Router
    Router -->|"WebSocket RPC (WS_METHODS)"| WsServer
    WsServer --> OrchestrationEngine
    WsServer --> GitManager
    WsServer --> TerminalManager

    OrchestrationEngine --> SqlitePersistence
    WebApp --> ClientRuntime
```
Sources: [apps/web/package.json:1-12](), [apps/server/src/ws.ts:1-58](), [apps/server/package.json:10-12]()

### Request Flow and Communication

Communication between frontend and backend predominantly uses a **WebSocket RPC system** built on Effect-based routing schemas defined under constants like `WS_METHODS` and `ORCHESTRATION_V2_WS_METHODS` in [apps/server/src/ws.ts:35-105](). 

### RPC Interaction Sequence
```mermaid
sequenceDiagram
    participant UI as "ReactUI"
    participant WS as "websocketRpcRouteLayer<br/>apps/server/src/ws.ts"
    participant Orchestrator as "Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"

    UI->>WS: "WS_METHODS.orchestration.dispatchCommand"
    WS->>Orchestrator: "dispatchCommand()"
    Orchestrator-->>WS: "Stream<OrchestrationEvent>"
    WS-->>UI: "RPC Stream Response"
```
Sources: [apps/server/src/ws.ts:20-58](), [apps/server/src/bin.ts:1-15]()

For detailed protocol implementation, see [Frontend-Backend Communication](#2.3).

## Multi-Process Architecture (Desktop)

The Electron desktop application embraces a **three-process architectural model** to isolate concerns across the main process, backend sidecar, and UI renderer [apps/desktop/package.json:1-13](), [apps/server/package.json:10-12]().

| Process             | Platform          | Responsibility                                            | Code Location/Package                           |
|---------------------|-------------------|-----------------------------------------------------------|------------------------------------------------|
| **Main Process**     | Electron Node.js  | Application lifecycle, window management, backend spawning  | `apps/desktop` [apps/desktop/package.json:1-13]() |
| **Backend Process**  | Node.js/Bun       | WebSocket server, orchestration engine, Git integration   | `apps/server` [apps/server/package.json:10-12]() |
| **Renderer Process** | Chromium          | React-based frontend UI                                    | `@t3tools/web` [apps/web/package.json:1-12]() |

For deployment configurations and service launchers, see [Application Deployment Models](#2.2).

Sources: [apps/desktop/package.json:1-13](), [apps/server/package.json:10-24]()

## Core Architectural Patterns

### Event Sourcing and Orchestration

At the heart of the server is an **event-sourcing orchestration engine** managing AI interactions, thread lifecycles, and turn executions:
- **Commands** representing user inputs or agent directives are validated and dispatched via `Orchestrator` [apps/server/src/ws.ts:8-45]().
- Processing yields domain **events** stored sequentially in SQLite via `OrchestrationEventStore` [apps/server/src/persistence/OrchestrationEventStore.ts:1-10]().
- A **projection store** read model assembles event history into queryable session/thread states.

### Event Sourcing Code Entity Mapping
```mermaid
graph TB
    subgraph "Command Dispatch"
        ClientReq["Client RPC Request<br/>apps/server/src/ws.ts"]
        CmdDispatcher["Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
    end

    subgraph "Event Sourcing Pipeline"
        EventStore["OrchestrationEventStore<br/>apps/server/src/persistence/OrchestrationEventStore.ts"]
        ProjectionStore["ProjectionStore<br/>apps/server/src/orchestration-v2/ProjectionStore.ts"]
    end

    ClientReq -->|"dispatchCommand"| CmdDispatcher
    CmdDispatcher -->|"Append Domain Events"| EventStore
    EventStore -->|"Project Read Models"| ProjectionStore
```
Sources: [apps/server/src/ws.ts:8-48](), [apps/server/src/persistence/OrchestrationEventStore.ts:1-15]()

For complete coverage of deciders, projectors, and reactors, see [Event Sourcing Architecture](#2.4).

### Effect-Based Service Architecture

The T3Code backend leverages the **Effect** library for structured effects, dependency injection, and fine-grained lifecycle control [apps/server/package.json:35-80](). Shared schemas defined in `@t3tools/contracts` enforce strict type safety across the client-server boundary [packages/contracts/package.json:9-22]().

Sources: [apps/server/package.json:35-80](), [packages/contracts/package.json:9-22]()

## System Boundaries and Workspace Organization

The project is structured as a **pnpm monorepo** with workspaces targeting modular package development and build orchestration [pnpm-workspace.yaml:1-8]().

| Workspace / Package           | Description                                        |
|------------------------------|---------------------------------------------------|
| `apps/web`                   | React SPA frontend [apps/web/package.json:1-12]() |
| `apps/server`                | Backend server [apps/server/package.json:1-12]()  |
| `apps/desktop`               | Electron desktop wrapper [apps/desktop/package.json:1-13]() |
| `packages/contracts`         | Shared schemas and RPC contracts [packages/contracts/package.json:9-22]() |

For monorepo details, see [Monorepo Structure](#2.1).

Sources: [pnpm-workspace.yaml:1-8](), [package.json:1-25]()

## Links to Child Pages
- [Monorepo Structure](#2.1)  
- [Application Deployment Models](#2.2)  
- [Frontend-Backend Communication](#2.3)  
- [Event Sourcing Architecture](#2.4)

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/src/features/threads/ThreadArrangementSheet.tsx](apps/mobile/src/features/threads/ThreadArrangementSheet.tsx)
- [apps/mobile/src/state/thread-order.test.ts](apps/mobile/src/state/thread-order.test.ts)
- [apps/mobile/src/state/thread-order.ts](apps/mobile/src/state/thread-order.ts)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/scripts/acp-replay-agent.ts](apps/server/scripts/acp-replay-agent.ts)
- [apps/server/src/auth/ServerSecretStore.test.ts](apps/server/src/auth/ServerSecretStore.test.ts)
- [apps/server/src/auth/ServerSecretStore.ts](apps/server/src/auth/ServerSecretStore.ts)
- [apps/server/src/observability/DefectReporter.test.ts](apps/server/src/observability/DefectReporter.test.ts)
- [apps/server/src/observability/DefectReporter.ts](apps/server/src/observability/DefectReporter.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/index.ts](oxlint-plugin-t3code/index.ts)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.test.ts](oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.test.ts)
- [oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.ts](oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.ts)
- [oxlint-plugin-t3code/rules/no-unscoped-has.test.ts](oxlint-plugin-t3code/rules/no-unscoped-has.test.ts)
- [oxlint-plugin-t3code/rules/no-unscoped-has.ts](oxlint-plugin-t3code/rules/no-unscoped-has.ts)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-acp/src/_internal/shared.ts](packages/effect-acp/src/_internal/shared.ts)
- [packages/effect-acp/src/agent.test.ts](packages/effect-acp/src/agent.test.ts)
- [packages/effect-acp/src/agent.ts](packages/effect-acp/src/agent.ts)
- [packages/effect-acp/src/client.test.ts](packages/effect-acp/src/client.test.ts)
- [packages/effect-acp/src/client.ts](packages/effect-acp/src/client.ts)
- [packages/effect-acp/src/compat.ts](packages/effect-acp/src/compat.ts)
- [packages/effect-acp/src/errors.test.ts](packages/effect-acp/src/errors.test.ts)
- [packages/effect-acp/src/errors.ts](packages/effect-acp/src/errors.ts)
- [packages/effect-acp/src/protocol.test.ts](packages/effect-acp/src/protocol.test.ts)
- [packages/effect-acp/src/protocol.ts](packages/effect-acp/src/protocol.ts)
- [packages/effect-acp/src/rpc.ts](packages/effect-acp/src/rpc.ts)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/provider-cursor/src/server/credentialStore.test.ts](packages/provider-cursor/src/server/credentialStore.test.ts)
- [packages/provider-cursor/src/server/credentialStore.ts](packages/provider-cursor/src/server/credentialStore.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)
- [tsconfig.base.json](tsconfig.base.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document details the organization of the T3Code monorepo, focusing on its pnpm workspace layout, centralized dependency management via catalogs, build and development orchestration with Vite+ (`vp`), and the responsibilities and contents of key subdirectories including `apps/*`, `packages/*`, `infra/relay`, `infra/task-cache`, `native/`, `scripts/`, `docs/`, `evals/`, `assets/`, `oxlint-plugin-t3code`, `packaging/`, `patches/`, and the vendored `.repos/` subtree.

---

## Workspace Organization & Pnpm Workspaces

The monorepo uses a pnpm workspace defined in `pnpm-workspace.yaml` to organize code into logical units for deployment, sharing, infrastructure, and tooling [pnpm-workspace.yaml:1-8](). 

| Workspace Category | Path                | Purpose                                                                                 |
|--------------------|---------------------|-----------------------------------------------------------------------------------------|
| **Applications**   | `apps/*`            | Deployable runtimes including web SPA, Node.js server, Electron desktop, and mobile app [pnpm-workspace.yaml:2]() |
| **Infrastructure** | `infra/*`           | Cloud, relay components (`infra/relay`), and task caching (`infra/task-cache`) [pnpm-workspace.yaml:4]() |
| **Shared Packages**| `packages/*`        | Shared libraries, contracts, and Effect-based packages [pnpm-workspace.yaml:6]()        |
| **Tooling & Evals**| `oxlint-plugin-t3code`, `evals/` | Custom lint rules and model evaluation test harnesses [pnpm-workspace.yaml:3,5]() |
| **Scripts**        | `scripts/`          | Automation scripts for local dev, packaging, icon generation, repo syncing [pnpm-workspace.yaml:7]() |
| **Native**         | `native/`           | Performance-critical native binaries (e.g., Rust-based system monitors)                 |
| **Docs**           | `docs/`             | User and internal technical documentation                                              |
| **Packaging**      | `packaging/`        | Configurations and tooling for building distributable binaries and installers           |
| **Patches**        | `patches/`          | Binary and text patches applied to third-party dependencies during workspace installation |
| **Vendored Repos** | `.repos/`           | Vendored reference repositories used for integration testing and diff benchmarking      |

The workspace leverages a centralized **catalog** system for dependency version pinning inside `pnpm-workspace.yaml` [pnpm-workspace.yaml:32-94](). This is critical to maintaining consistent dependency versions across all packages and applications in the monorepo, avoiding duplication or drift.

Sources: [pnpm-workspace.yaml:1-8](), [pnpm-workspace.yaml:32-94](), [package.json:2-68]()

---

## Deployable Applications (`apps/*`)

The `apps/` directory organizes the main deployable runtimes and client applications.

Diagram: Application Process Topologies
```mermaid
graph TB
    subgraph "apps/"
        Server["t3<br>(apps/server)<br>entry: src/bin.ts"]
        Web["@t3tools/web<br>(apps/web)<br>entry: src/main.tsx"]
        Desktop["@t3tools/desktop<br>(apps/desktop)<br>entry: dist-electron/boot.cjs"]
        Mobile["@t3tools/mobile<br>(apps/mobile)<br>index.ts"]
        Marketing["@t3tools/marketing<br>(apps/marketing)"]
    end

    Desktop -->|"loads via VITE_DEV_SERVER_URL"| Web
    Desktop -->|"spawns process"| Server
    Mobile -->|"connects via client-runtime RPC"| Server
    Server -.->|"serves static assets"| Web
```
Sources: [apps/server/package.json:10-12](), [apps/web/package.json:6-12](), [apps/desktop/package.json:6-7](), [apps/mobile/package.json:5-6]()

| Application | Package Name       | Description                         | Entrypoint/Manifest                |
|-------------|--------------------|-----------------------------------|----------------------------------|
| **server**  | `t3` (apps/server) | Node backend CLI and server API   | [apps/server/package.json:10-12]() |
| **web**     | `@t3tools/web`     | React SPA with Vite+ & Effect     | [apps/web/package.json:6-12]()   |
| **desktop** | `@t3tools/desktop` | Electron shell main process       | [apps/desktop/package.json:6-7]()|
| **mobile**  | `@t3tools/mobile`  | React Native Expo application     | [apps/mobile/package.json:5-6]() |

- The **server** app (`t3`) runs both CLI commands and the main backend service, comprising the API, orchestration engine, statics, and WebSocket routing [apps/server/package.json:1-97]().
- The **web** app is a React SPA using Vite+ (`vp`) for development and build, integrating TanStack Router and Effect atoms [apps/web/package.json:1-109]().
- The **desktop** app acts as the Electron main process wrapper, launching the server binary and loading the web frontend [apps/desktop/package.json:1-44]().
- The **mobile** app is built with React Native using Expo, sharing runtime code and integrating native modules [apps/mobile/package.json:1-185]().

Sources: [apps/server/package.json:1-97](), [apps/web/package.json:1-109](), [apps/desktop/package.json:1-44](), [apps/mobile/package.json:1-185]()

---

## Shared Packages (`packages/*`)

Shared packages encapsulate domain contracts, runtime utilities, and specialized integrations:

| Package           | Package Name          | Role                                                                       |
|-------------------|-----------------------|----------------------------------------------------------------------------|
| **contracts**     | `@t3tools/contracts`   | Centralized Effect schemas and contracts for IPC, WebSocket, and orchestration [packages/contracts/package.json:1-34]() |
| **shared**        | `@t3tools/shared`      | Common utilities including Git helpers, shell interaction, logging, and telemetry [packages/shared/package.json:1-233]() |
| **client-runtime**| `@t3tools/client-runtime` | Client-side runtime utilities, state atoms, and RPC client integrations [package.json:31]() |
| **effect-acp**    | `effect-acp`           | Agent Control Protocol implementation for AI agent runtime commands [package.json:69]() |
| **effect-codex-app-server** | `effect-codex-app-server` | Specialized backend server adapter for Codex and Cursor integrations [package.json:69]() |
| **ssh, tailscale**| `@t3tools/ssh`, `@t3tools/tailscale` | Remote tunneling and environment management utilities [apps/server/package.json:83-84]() |

Sources: [packages/contracts/package.json:1-34](), [packages/shared/package.json:1-233](), [apps/server/package.json:83-84]()

---

## Infrastructure, Tooling, and Supporting Subtrees

- **`infra/relay/`**: Implements relay infrastructure on Cloudflare Workers for environment linking, tunnel management, and database synchronization [knip.jsonc:133-135]().
- **`infra/task-cache/`**: Shared Vite task cache Worker and remote cache configuration (`src/remoteCache.ts`) optimizing local and CI build performance [vite.config.ts:4]().
- **`native/`**: Contains performance-critical binaries, such as the Rust-based `resource-monitor` package under `native/resource-monitor/` for process telemetry and system health tracking [package.json:26]().
- **`scripts/`**: Automates development runs (`scripts/dev-runner.ts`), packaging (`scripts/build-desktop-artifact.ts`), brand exporting, and license synchronization [package.json:7-55]().
- **`docs/`**: Houses user guides and internal technical documentation.
- **`evals/`**: Model evaluation harnesses containing test scripts and validation runners for AI capabilities and thread behaviors [pnpm-workspace.yaml:3]().
- **`assets/`**: Contains brand icons and UI assets.
- **`oxlint-plugin-t3code/`**: Custom ESLint and Oxlint plugin enforcing codebase conventions, effect budgets, and import restrictions [pnpm-workspace.yaml:5](), [vite.config.ts:209]().
- **`packaging/`**: Configurations and scripts for building platform-specific installers and binary distributions.
- **`patches/`**: Directory containing binary and text patches applied to third-party dependencies during workspace installation [pnpm-lock.yaml:151-172]().
- **Vendored `.repos/` subtree**: External reference repositories vendored for integration testing and diff benchmarking, explicitly excluded from formatting and tests in `vite.config.ts` [vite.config.ts:10]().

Sources: [pnpm-workspace.yaml:3-7](), [package.json:7-55](), [vite.config.ts:4-16](), [knip.jsonc:133-135]()

---

## Dependency Management via Pnpm Catalog

All workspace dependencies are pinned through pnpm’s **catalog** mechanism declared in `pnpm-workspace.yaml` [pnpm-workspace.yaml:32-94](). This ensures version alignment for core packages like `effect`, `@effect/platform-node`, `vite-plus`, and `@clerk/*`. Individual packages reference catalog versions via the `catalog:` specifier [apps/server/package.json:38-70](), preventing dependency drift across runtimes.

Sources: [pnpm-workspace.yaml:32-94](), [apps/server/package.json:35-74]()

---

## Build & Development Orchestration: Vite-Plus (`vp`)

Vite+ (`vp`) serves as the primary task orchestration runner across the monorepo [package.json:5-64](). It manages development servers, workspace type checking, testing, and production builds through `vite.config.ts` [vite.config.ts:1-152]().

Diagram: Monorepo Build & Task Orchestration Pipeline
```mermaid
graph LR
  VP["vite-plus (vp)"]
  Config["vite.config.ts"]
  Cache["infra/task-cache/src/remoteCache.ts"]
  DevRunner["scripts/dev-runner.ts"]
  DesktopDev["@t3tools/desktop"]
  Typecheck["Workspace Type Checking"]
  Test["Vitest Suite vp test run"]

  VP -->|"reads"| Config
  Config -->|"configures cache"| Cache
  VP -->|"vp run dev"| DevRunner
  VP -->|"vp run --filter @t3tools/desktop start"| DesktopDev
  VP -->|"vp run -r typecheck"| Typecheck
  VP -->|"vp test run"| Test
```
Sources: [package.json:5-64](), [vite.config.ts:1-152](), [infra/task-cache/src/remoteCache.ts:1-1]()

- `vp run dev`: Invokes `scripts/dev-runner.ts` to manage concurrent development processes [package.json:7]() [scripts/dev-runner.ts:1]().
- `vp run -r typecheck`: Executes concurrent type checking across workspace packages [package.json:27-28]().
- `vp test run`: Executes Vitest suites with workspace filtering [package.json:38]().

Sources: [package.json:5-64](), [vite.config.ts:1-220]()

---

## Monorepo Code Entity Mapping

Diagram: Code Entity Mapping to Workspace Architecture
```mermaid
graph TB
  subgraph "packages/contracts/src/"
  ContractsIndex["index.ts<br>(Effect schemas & RPC contracts)"]
  end

  subgraph "packages/shared/src/"
  SharedIndex["git.ts, shell.ts, logging.ts"]
  end

  subgraph "packages/client-runtime/src/"
  ClientRuntimeIndex["state/runtime.ts<br>(Atoms & RPC Client)"]
  end

  subgraph "apps/server/src/"
  ServerBin["bin.ts<br>(Server CLI entrypoint)"]
  end

  subgraph "apps/web/src/"
  WebMain["main.tsx<br>(React SPA entrypoint)"]
  end

  subgraph "apps/desktop/src/"
  DesktopBoot["boot.cjs<br>(Electron main process)"]
  end

  ClientRuntimeIndex -->|validates via| ContractsIndex
  ServerBin -->|imports contracts| ContractsIndex
  ServerBin -->|uses shared utils| SharedIndex
  WebMain -->|imports contracts| ContractsIndex
  WebMain -->|uses client runtime| ClientRuntimeIndex
  DesktopBoot -->|spawns| ServerBin
```
Sources: [packages/contracts/package.json:1-34](), [apps/server/package.json:10-12](), [apps/web/package.json:6-12](), [apps/desktop/package.json:6-7]()

---

## Summary

The T3Code monorepo combines pnpm workspaces, centralized catalog pinning, custom validation rules (`oxlint-plugin-t3code`), patch files (`patches/`), and Vite+ orchestration to support multi-platform execution across servers, web clients, desktop containers, and mobile apps.

Sources: [pnpm-workspace.yaml:1-94](), [package.json:1-68](), [vite.config.ts:1-220]()

---

# Page: Application Deployment Models

# Application Deployment Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/cli/connect.test.ts](apps/server/src/cli/connect.test.ts)
- [apps/server/src/cli/connect.ts](apps/server/src/cli/connect.ts)
- [apps/server/src/cli/install.test.ts](apps/server/src/cli/install.test.ts)
- [apps/server/src/cli/install.ts](apps/server/src/cli/install.ts)
- [apps/server/src/cli/invocation.test.ts](apps/server/src/cli/invocation.test.ts)
- [apps/server/src/cli/invocation.ts](apps/server/src/cli/invocation.ts)
- [apps/server/src/cli/service.test.ts](apps/server/src/cli/service.test.ts)
- [apps/server/src/cli/service.ts](apps/server/src/cli/service.ts)
- [apps/server/src/cli/uninstall.test.ts](apps/server/src/cli/uninstall.test.ts)
- [apps/server/src/cli/uninstall.ts](apps/server/src/cli/uninstall.ts)
- [apps/server/src/cli/up.connect.test.ts](apps/server/src/cli/up.connect.test.ts)
- [apps/server/src/cli/up.test.ts](apps/server/src/cli/up.test.ts)
- [apps/server/src/cli/up.ts](apps/server/src/cli/up.ts)
- [apps/server/src/cli/update.test.ts](apps/server/src/cli/update.test.ts)
- [apps/server/src/cli/update.ts](apps/server/src/cli/update.ts)
- [apps/server/src/cloud/bootService.test.ts](apps/server/src/cloud/bootService.test.ts)
- [apps/server/src/cloud/bootService.ts](apps/server/src/cloud/bootService.ts)
- [apps/server/src/cloud/pinnedRuntime.test.ts](apps/server/src/cloud/pinnedRuntime.test.ts)
- [apps/server/src/cloud/pinnedRuntime.ts](apps/server/src/cloud/pinnedRuntime.ts)
- [apps/server/src/cloud/selfUpdate.test.ts](apps/server/src/cloud/selfUpdate.test.ts)
- [apps/server/src/cloud/selfUpdate.ts](apps/server/src/cloud/selfUpdate.ts)
- [apps/server/src/cloud/serviceLauncherClient.test.ts](apps/server/src/cloud/serviceLauncherClient.test.ts)
- [apps/server/src/cloud/serviceLauncherClient.ts](apps/server/src/cloud/serviceLauncherClient.ts)
- [apps/server/src/cloud/servicePreflight.test.ts](apps/server/src/cloud/servicePreflight.test.ts)
- [apps/server/src/cloud/servicePreflight.ts](apps/server/src/cloud/servicePreflight.ts)
- [apps/server/src/cloud/serviceProtocol.ts](apps/server/src/cloud/serviceProtocol.ts)
- [apps/server/src/device/deviceToolMaintenance.test.ts](apps/server/src/device/deviceToolMaintenance.test.ts)
- [apps/server/src/device/deviceToolMaintenance.ts](apps/server/src/device/deviceToolMaintenance.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.ts](apps/server/src/persistence/reconcileV2PreviewMigration.ts)
- [apps/server/src/serviceLauncher.test.ts](apps/server/src/serviceLauncher.test.ts)
- [apps/server/src/serviceLauncher.ts](apps/server/src/serviceLauncher.ts)
- [docs/internals/server-updates.md](docs/internals/server-updates.md)
- [docs/user/background-service.md](docs/user/background-service.md)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



## Purpose and Scope

This page details the dual deployment architecture of T3Code, comprising the Vite-based web single-page application (SPA), the Electron desktop wrapper, and standalone server runtimes. It explains how these clients connect to local or remote backend servers, outlines the CLI and remote access operational modes, and documents the service launcher (`ServiceLauncher`) and background provisioning mechanisms (`BootService`).

Sources: `apps/server/src/cloud/bootService.ts:39-165` [apps/server/src/cloud/bootService.ts](), `apps/desktop/src/main.ts:71-149` [apps/desktop/src/main.ts](), `apps/web/vite.config.ts:30-56` [apps/web/vite.config.ts]()

---

## Deployment Model Overview

T3Code adopts a client-server pattern separating React UI frontends from the Node.js orchestration backend. The runtime supports three primary deployment configurations:

| Model | Distribution | Backend Process | Frontend Access | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Desktop App** | Platform installers (DMG, EXE, AppImage) | Managed pool of backend child processes spawned by Electron Main process [apps/desktop/src/main.ts]() | Embedded via a custom Electron protocol handler [apps/desktop/src/main.ts]() | Primary end-user client with integrated UX |
| **CLI / Remote** | npm package (`t3`) | Standalone Node.js process managed via CLI or system service [apps/server/src/cloud/bootService.ts]() | Web SPA loaded in browser, connecting to remote/local backends | Remote development on headless or cloud servers |
| **Web App** | Static hosting (e.g., Vercel) | Separate server instance running backend API | Browser SPA accessing backend over HTTP/WebSockets | Testing, web-only access, or cloud-hosted usage |

Sources: `apps/web/vite.config.ts:30-56` [apps/web/vite.config.ts](), `apps/desktop/src/main.ts:71-149` [apps/desktop/src/main.ts](), `apps/server/src/cloud/bootService.ts:39-165` [apps/server/src/cloud/bootService.ts]()

---

## Process & Entity Architecture

### Diagram: Deployment and Process Topology

```mermaid
graph TD
    subgraph "Desktop Runtime (Electron)"
        ElectronMain["ElectronMain\napps/desktop/src/main.ts"]
        ElectronPreload["ElectronPreload\napps/desktop/src/preload.ts"]
        ElectronProtocol["ElectronProtocolLayer\napps/desktop/src/electron/ElectronProtocol.ts"]
        DesktopServerExposure["DesktopServerExposure\napps/desktop/src/backend/DesktopServerExposure.ts"]
        DesktopBackendPool["DesktopBackendPool\napps/desktop/src/backend/DesktopBackendPool.ts"]

        ElectronMain -->|"Manages backend pool"| DesktopBackendPool
        ElectronMain -->|"Registers custom protocol"| ElectronProtocol
        ElectronMain -->|"Exposes native APIs"| ElectronPreload
        ElectronMain -->|"Configures exposure mode"| DesktopServerExposure
    end

    subgraph "Web Runtime (Vite SPA)"
        ReactBootstrap["ReactBootstrap\napps/web/src/main.tsx"]
        DesktopBridge["window.desktopBridge"]

        ElectronPreload --"Context Bridge APIs"--> DesktopBridge
        DesktopBridge -->|"Calls getAppBranding()"| ReactBootstrap
    end

    subgraph "Remote Mode (CLI / Service)"
        BootService["BootService\napps/server/src/cloud/bootService.ts"]
        ServiceLauncher["ServiceLauncher\napps/server/src/serviceLauncher.ts"]
        SystemdUnit["SystemdUnit\nt3code.service"]
        LaunchdPlist["LaunchdPlist\ncom.t3tools.t3code.service.plist"]

        BootService -->|"Renders unit files"| SystemdUnit
        BootService -->|"Renders plist files"| LaunchdPlist
        SystemdUnit -->|"ExecStart points to"| ServiceLauncher
    end

    DesktopBackendPool --"IPC / WebSocket"--> DesktopBridge
```

This diagram maps code entities and system components to their roles in deployment:
- `ElectronMain` [apps/desktop/src/main.ts:71-149]() initializes lifecycle events and manages backend child processes.
- `DesktopServerExposure` [apps/desktop/src/backend/DesktopServerExposure.ts:115-148]() configures interface binding policies (`local-only`, `network-accessible`, or Tailscale).
- `BootService` [apps/server/src/cloud/bootService.ts:81-165]() generates system service files (`systemd` units or macOS `launchd` `.plist` files).
- `ServiceLauncher` [apps/server/src/serviceLauncher.ts:1-110]() supervises pinned runtime instances and oversees database migrations safely.

Sources: `apps/desktop/src/main.ts:71-149` [apps/desktop/src/main.ts](), `apps/desktop/src/preload.ts:65-75` [apps/desktop/src/preload.ts](), `apps/desktop/src/backend/DesktopServerExposure.ts:115-148` [apps/desktop/src/backend/DesktopServerExposure.ts](), `apps/server/src/cloud/bootService.ts:81-165` [apps/server/src/cloud/bootService.ts](), `apps/server/src/serviceLauncher.ts:1-110` [apps/server/src/serviceLauncher.ts]()

---

### Diagram: Desktop Bridge Interaction Sequence

```mermaid
sequenceDiagram
    actor ReactUI as "ReactUI\napps/web/src/main.tsx"
    participant DesktopBridge as "DesktopBridge\napps/desktop/src/preload.ts"
    participant ElectronMain as "ElectronMain\napps/desktop/src/main.ts"
    participant IpcChannels as "IpcChannels\npackages/contracts/src/ipc.ts"

    ReactUI->>DesktopBridge: invoke getAppBranding()
    DesktopBridge->>ElectronMain: ipcRenderer.sendSync(GET_APP_BRANDING_CHANNEL)
    ElectronMain-->>DesktopBridge: DesktopAppBranding { baseName, displayName, stageLabel }
    DesktopBridge-->>ReactUI: resolve branding object
```

- The Electron preload script exposes `window.desktopBridge`.
- The frontend UI queries Electron-specific metadata synchronously or asynchronously via defined IPC channels.

Sources: `apps/desktop/src/preload.ts:65-75` [apps/desktop/src/preload.ts](), `packages/contracts/src/ipc.ts:110-120` [packages/contracts/src/ipc.ts]()

---

## Desktop Application (Electron)

The Electron wrapper orchestrates backend child processes and provides desktop integration:
- **Main Process** (`apps/desktop/src/main.ts`): Sets up window lifecycles, registers custom file protocols, and starts the managed backend pool via `DesktopBackendPool`.
- **Server Exposure Management** (`apps/desktop/src/backend/DesktopServerExposure.ts`): Dynamically negotiates loopback or LAN ports, ensuring secure local-only operation by default.
- **Preload Isolation** (`apps/desktop/src/preload.ts`): Bridges native OS dialogs and menus to the React renderer through context-isolated IPC bindings.

Sources: `apps/desktop/src/main.ts:71-149` [apps/desktop/src/main.ts](), `apps/desktop/src/app/DesktopApp.ts:77-160` [apps/desktop/src/app/DesktopApp.ts](), `apps/desktop/src/backend/DesktopServerExposure.ts:115-148` [apps/desktop/src/backend/DesktopServerExposure.ts]()

---

## Remote Access, CLI Mode & Service Launcher

For headless and server deployments, T3Code provides CLI tools and system service management:
- **Service Provisioning (`BootService`)**: `renderBootServiceUnit` and `renderBootServicePlist` generate hardened unit configurations for `systemd` and `launchd` [apps/server/src/cloud/bootService.ts:81-170](). They configure resource limits (`MemoryLow`, `CPUWeight`), logging paths, and environment roots (`T3CODE_HOME`) [apps/server/src/cloud/bootService.ts:100-145]().
- **Pinned Runtime Management (`pinnedRuntime.ts`)**: Runtimes are isolated under `runtime/versions/<version>/` directories [apps/server/src/cloud/pinnedRuntime.ts:50-66](). `pinnedRuntimePaths` resolves executable paths and verification sentinels.
- **Service Supervisor (`ServiceLauncher`)**: Operating independently of the Effect runtime [apps/server/src/serviceLauncher.ts:1-6](), `ServiceLauncher` manages active and trial backend children, handles safe upgrades, and verifies state directory locks (`SERVER_EXIT_CODE_STATE_DIR_OWNED`) [apps/server/src/serviceLauncher.ts:44-63]().
- **CLI Reconciliation (`cli/service.ts`)**: `reconcileService` checks installed versions, enforces downgrade protections, updates environment variables (`service.env`), and registers tasks [apps/server/src/cli/service.ts:111-151]().

Sources: `apps/server/src/cloud/bootService.ts:81-170` [apps/server/src/cloud/bootService.ts](), `apps/server/src/serviceLauncher.ts:1-110` [apps/server/src/serviceLauncher.ts](), `apps/server/src/cloud/pinnedRuntime.ts:37-66` [apps/server/src/cloud/pinnedRuntime.ts](), `apps/server/src/cli/service.ts:111-151` [apps/server/src/cli/service.ts](), `docs/user/background-service.md:1-54` [docs/user/background-service.md]()

---

## Web Application (Vite SPA)

The web frontend operates as a standalone React SPA:
- **Routing**: Uses hash routing when inside Electron to circumvent `file://` protocol limitations [apps/web/src/main.tsx:1-57]().
- **Chunk Recovery**: Listens for `vite:preloadError` events to safely reload stale deployment chunks without state corruption [apps/web/src/main.tsx:1-57]().
- **Conditional Auth**: Dynamically imports hosted authentication layers (Clerk) only when cloud connectivity is enabled, keeping the local binary lightweight.

Sources: `apps/web/src/main.tsx:1-84` [apps/web/src/main.tsx](), `apps/web/vite.config.ts:30-56` [apps/web/vite.config.ts]()

---

## Summary Architecture Diagram

```mermaid
graph TD
    subgraph DesktopApp["Desktop Application"]
        ElectronMain["ElectronMain\napps/desktop/src/main.ts"]
        BackendPool["DesktopBackendPool\napps/desktop/src/backend/DesktopBackendPool.ts"]
        Preload["ElectronPreload\napps/desktop/src/preload.ts"]
        UIRenderer["ReactUI\nElectron Renderer"]
        ElectronProtocol["ElectronProtocolLayer\napps/desktop/src/electron/ElectronProtocol.ts"]
    end

    subgraph RemoteCliMode["Remote CLI & Service Mode"]
        CLI["CliLauncher\napps/server/src/bin.ts"]
        BootService["BootService\napps/server/src/cloud/bootService.ts"]
        SystemServices["SystemdOrLaunchd\nService Units"]
        ServiceLauncher["ServiceLauncher\napps/server/src/serviceLauncher.ts"]
    end

    subgraph WebApp["Web Application"]
        WebServer["NodeBackend\napps/server/src/bin.ts"]
        WebClient["ReactSPA\napps/web/src/main.tsx"]
    end

    ElectronMain --> BackendPool
    ElectronMain --> ElectronProtocol
    BackendPool <--> Preload
    Preload --> UIRenderer
    UIRenderer -- "IPC calls" --> Preload

    CLI --> BootService
    BootService --> SystemServices
    SystemServices -->|"Manages lifecycle"| ServiceLauncher

    WebClient -- "WebSocket / HTTP" --> WebServer
    UIRenderer -- "WebSocket / HTTP" --> BackendPool
```

Sources: `apps/desktop/src/main.ts:71-149` [apps/desktop/src/main.ts](), `apps/desktop/src/preload.ts:65-75` [apps/desktop/src/preload.ts](), `apps/server/src/cloud/bootService.ts:39-165` [apps/server/src/cloud/bootService.ts](), `apps/web/src/main.tsx:1-84` [apps/web/src/main.tsx]()

---

# References

- `apps/desktop/src/main.ts` lines 71-149: Electron process layer setup, protocol registration, and backend pool management.
- `apps/desktop/src/preload.ts` lines 65-75: Preload script exposing the desktopBridge API.
- `apps/desktop/src/backend/DesktopServerExposure.ts` lines 115-148: Exposure mode resolution and binding configurations.
- `apps/server/src/cloud/bootService.ts` lines 39-170: Service unit and plist rendering for Linux/macOS background service support.
- `apps/server/src/serviceLauncher.ts` lines 1-110: Standalone launcher managing server startup, trial phase, and database safety checks.
- `apps/server/src/cloud/pinnedRuntime.ts` lines 37-66: Pinned runtime layout, directory resolution, and executable mapping.
- `apps/server/src/cli/service.ts` lines 111-151: Service reconciliation and downgrade protection logic.
- `apps/web/src/main.tsx` lines 1-84: Web SPA bootstrap, routing, chunk-load failure recovery, and conditional auth imports.
- `apps/web/vite.config.ts` lines 30-56: Web dev server and build configuration affecting deployment urls and proxying.

---

# Page: Frontend-Backend Communication

# Frontend-Backend Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/connection/runtime.ts](apps/mobile/src/connection/runtime.ts)
- [apps/mobile/src/features/observability/tracing.test.ts](apps/mobile/src/features/observability/tracing.test.ts)
- [apps/mobile/src/features/observability/tracing.ts](apps/mobile/src/features/observability/tracing.ts)
- [apps/mobile/src/state/server.ts](apps/mobile/src/state/server.ts)
- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/cloud/relayTracing.ts](apps/server/src/cloud/relayTracing.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/orchestration-v2/ThreadStream.ts](apps/server/src/orchestration-v2/ThreadStream.ts)
- [apps/server/src/orchestration-v2/boundedSnapshotTransport.test.ts](apps/server/src/orchestration-v2/boundedSnapshotTransport.test.ts)
- [apps/server/src/orchestration-v2/http.ts](apps/server/src/orchestration-v2/http.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [apps/web/src/connection/runtime.ts](apps/web/src/connection/runtime.ts)
- [apps/web/src/lib/runtime.test.ts](apps/web/src/lib/runtime.test.ts)
- [apps/web/src/lib/runtime.ts](apps/web/src/lib/runtime.ts)
- [apps/web/src/observability/clientTracer.ts](apps/web/src/observability/clientTracer.ts)
- [apps/web/src/observability/clientTracing.ts](apps/web/src/observability/clientTracing.ts)
- [packages/client-runtime/src/authorization/layer.test.ts](packages/client-runtime/src/authorization/layer.test.ts)
- [packages/client-runtime/src/authorization/service.ts](packages/client-runtime/src/authorization/service.ts)
- [packages/client-runtime/src/connection/driver.ts](packages/client-runtime/src/connection/driver.ts)
- [packages/client-runtime/src/connection/resolver.test.ts](packages/client-runtime/src/connection/resolver.test.ts)
- [packages/client-runtime/src/connection/resolver.ts](packages/client-runtime/src/connection/resolver.ts)
- [packages/client-runtime/src/connection/supervisor.test.ts](packages/client-runtime/src/connection/supervisor.test.ts)
- [packages/client-runtime/src/connection/supervisor.ts](packages/client-runtime/src/connection/supervisor.ts)
- [packages/client-runtime/src/environment/descriptor.ts](packages/client-runtime/src/environment/descriptor.ts)
- [packages/client-runtime/src/platform/storageDocument.test.ts](packages/client-runtime/src/platform/storageDocument.test.ts)
- [packages/client-runtime/src/platform/storageDocument.ts](packages/client-runtime/src/platform/storageDocument.ts)
- [packages/client-runtime/src/rpc/client.test.ts](packages/client-runtime/src/rpc/client.test.ts)
- [packages/client-runtime/src/rpc/client.ts](packages/client-runtime/src/rpc/client.ts)
- [packages/client-runtime/src/rpc/http.ts](packages/client-runtime/src/rpc/http.ts)
- [packages/client-runtime/src/rpc/session.test.ts](packages/client-runtime/src/rpc/session.test.ts)
- [packages/client-runtime/src/rpc/session.ts](packages/client-runtime/src/rpc/session.ts)
- [packages/client-runtime/src/state/boundedThreadSnapshotHttp.test.ts](packages/client-runtime/src/state/boundedThreadSnapshotHttp.test.ts)
- [packages/client-runtime/src/state/boundedThreadSnapshotHttp.ts](packages/client-runtime/src/state/boundedThreadSnapshotHttp.ts)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/environmentHttpAuth.test.ts](packages/client-runtime/src/state/environmentHttpAuth.test.ts)
- [packages/client-runtime/src/state/environmentHttpAuth.ts](packages/client-runtime/src/state/environmentHttpAuth.ts)
- [packages/client-runtime/src/state/pullRequestDiffHttp.ts](packages/client-runtime/src/state/pullRequestDiffHttp.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/client-runtime/src/state/session.ts](packages/client-runtime/src/state/session.ts)
- [packages/client-runtime/src/state/shellSnapshotHttp.ts](packages/client-runtime/src/state/shellSnapshotHttp.ts)
- [packages/client-runtime/src/state/threadHistoryHttp.ts](packages/client-runtime/src/state/threadHistoryHttp.ts)
- [packages/client-runtime/src/state/threadSnapshotHttp.ts](packages/client-runtime/src/state/threadSnapshotHttp.ts)
- [packages/client-runtime/src/state/threads-atoms.test.ts](packages/client-runtime/src/state/threads-atoms.test.ts)
- [packages/client-runtime/src/state/threads-sync.test.ts](packages/client-runtime/src/state/threads-sync.test.ts)
- [packages/client-runtime/src/state/threads.ts](packages/client-runtime/src/state/threads.ts)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/environmentHttp.ts](packages/contracts/src/environmentHttp.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/shared/src/relayTracing.test.ts](packages/shared/src/relayTracing.test.ts)
- [packages/shared/src/relayTracing.ts](packages/shared/src/relayTracing.ts)

</details>



This page documents the frontend-backend communication subsystem of T3Code, focusing on the WebSocket-based Effect RPC system that underpins all client-server interactions for efficient request-response patterns, server-stream event subscriptions, and session lifecycle management. It covers the client runtime connection supervisor, the backend routing and authorization (via `apps/server/src/ws.ts`), and the comprehensive RPC contracts used to encode all interactions.

---

## Overview

T3Code employs a **WebSocket-based Effect RPC system** for all frontend-backend communications, encapsulated within a schema-driven, type-safe framework using **Effect Schema** validation from the `@t3tools/contracts` package. The system supports synchronous unary requests, asynchronous event streams, and connection supervision across web, desktop, and mobile targets.

Sources:
[packages/client-runtime/src/connection/supervisor.ts:1-50](),
[apps/server/src/ws.ts:1-176](),
[packages/contracts/src/rpc.ts:1-50]()

---

## Communication Architecture

The communication stack bridges user interactions (Natural Language Space) to underlying Effect services and network transport layers (Code Entity Space).

### Data Flow and Code Entity Mapping

Title: Communication Architecture Data Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language / UI Space"]
        UI["React Frontend Components\n(ChatView, DiffPanel)"]
    end

    subgraph ClientRuntime["packages/client-runtime"]
        ESup["EnvironmentSupervisor\n(packages/client-runtime/src/connection/supervisor.ts)"]
        RSess["RpcSession\n(packages/client-runtime/src/rpc/session.ts)"]
    end

    subgraph Network["Network Transport"]
        WS["WebSocket Transport\n[/ws endpoint]"]
    end

    subgraph BackendServer["apps/server"]
        WSR["websocketRpcRouteLayer\n(apps/server/src/ws.ts)"]
        Auth["RpcAuthorization\n(apps/server/src/auth/RpcAuthorization.ts)"]

        subgraph Services
            OrchEng["Orchestrator\n(apps/server/src/orchestration-v2/Orchestrator.ts)"]
            GitSvc["GitWorkflowService\n(apps/server/src/git/GitWorkflowService.ts)"]
            TerminalMgr["TerminalManager\n(apps/server/src/terminal/Manager.ts)"]
        end
    end

    UI -->|"Dispatches command"| ESup
    ESup -->|"Manages session"| RSess
    RSess -->|"RPC payload"| WS
    WS -->|"Ingress"| WSR
    WSR -->|"Checks scope"| Auth
    Auth -->|"Authorized"| WSR
    WSR -->|"Dispatches"| OrchEng
    WSR -->|"Dispatches"| GitSvc
    WSR -->|"Dispatches"| TerminalMgr
```

- The `EnvironmentSupervisor` (`packages/client-runtime/src/connection/supervisor.ts`) supervises connection states and retries [packages/client-runtime/src/connection/supervisor.ts:1-50]().
- RPC sessions (`RpcSession` in `packages/client-runtime/src/rpc/session.ts`) maintain the active WebSocket connection.
- Ingress requests are routed by `websocketRpcRouteLayer` in `apps/server/src/ws.ts`.

Sources:
[packages/client-runtime/src/connection/supervisor.ts:1-50](),
[packages/client-runtime/src/rpc/session.ts:1-60](),
[apps/server/src/ws.ts:1-176](),
[apps/server/src/auth/RpcAuthorization.ts:1-50]()

---

## Request-Response and Server Stream Subscriptions

The RPC system supports both unary request-response calls and reactive server streams.

### Unary RPC Requests

- Clients execute unary operations by invoking methods defined in `WS_METHODS` and `ORCHESTRATION_V2_WS_METHODS` [packages/contracts/src/rpc.ts:1-225]().
- Requests return typed results or domain-specific errors such as `OrchestrationDispatchCommandError` [apps/server/src/ws.ts:1-61]().
- Commands are scheduled using `createRuntimeCommand` and `createEnvironmentRpcCommand` [packages/client-runtime/src/state/server.ts:30-40]().

### Server-Stream Subscriptions

- Asynchronous event streams are established via subscription RPC methods (e.g., `subscribeThread`, `subscribeShell`) [apps/server/src/auth/RpcAuthorization.ts:54-62]().
- Streams deliver incremental updates like thread mutations, shell snapshots, and progress events.

Sources:
[apps/server/src/ws.ts:1-176](),
[packages/contracts/src/rpc.ts:1-225](),
[packages/client-runtime/src/state/server.ts:30-40](),
[apps/server/src/auth/RpcAuthorization.ts:40-116]()

---

## Client-Runtime Connection Supervisor & Session Lifecycle

Client connection stability and session health are managed by the connection supervisor.

- **Exponential Backoff**: `retryDelayMs` calculates delays with jitter for reconnection attempts (`packages/client-runtime/src/connection/supervisor.ts`) [packages/client-runtime/src/connection/supervisor.ts:43-150]().
- **Reactive State**: Connection state updates are exposed via `SubscriptionRef` atoms to UI components [packages/client-runtime/src/connection/supervisor.test.ts:135-145]().
- **Session Management**: `RpcSession` instances handle protocol handshake, heartbeat, and cleanup (`packages/client-runtime/src/rpc/session.ts`).

Sources:
[packages/client-runtime/src/connection/supervisor.ts:1-191](),
[packages/client-runtime/src/connection/supervisor.test.ts:130-150](),
[packages/client-runtime/src/rpc/session.ts:1-60]()

---

## Routing and Authorization Scopes (`ws.ts`)

The backend WebSocket server processes requests through `apps/server/src/ws.ts`.

### Authorization Enforcement

- Authorization is enforced per request via `RPC_REQUIRED_SCOPES` mapped in `apps/server/src/auth/RpcAuthorization.ts` [apps/server/src/auth/RpcAuthorization.ts:40-125]().
- Requests lacking required scopes are rejected with an `EnvironmentAuthorizationError` [apps/server/src/ws.ts:95]().

### Authorization Scopes Table

| Scope | Description | Example Methods |
| :--- | :--- | :--- |
| `AuthOrchestrationReadScope` | Read-only queries and subscriptions | `searchThreads`, `subscribeThread` [apps/server/src/auth/RpcAuthorization.ts:49-61]() |
| `AuthOrchestrationOperateScope` | Mutations and command dispatch | `dispatchCommand`, `launchThread` [apps/server/src/auth/RpcAuthorization.ts:42-59]() |
| `AuthProvidersManageScope` | Provider authentication & config | `providerAuthStart`, `providerInstallStart` [apps/server/src/auth/RpcAuthorization.ts:68-80]() |
| `AuthRelayReadScope` / `WriteScope` | Relay management | `cloudGetRelayClientStatus`, `cloudInstallRelayClient` [apps/server/src/auth/RpcAuthorization.ts:120-121]() |

### Authorization and Dispatch Sequence

Title: Authorization and Dispatch Sequence

```mermaid
sequenceDiagram
    participant Client as ClientApp
    participant Router as websocketRpcRouteLayer [apps/server/src/ws.ts]
    participant Auth as RpcAuthorization [apps/server/src/auth/RpcAuthorization.ts]
    participant Orch as Orchestrator [apps/server/src/orchestration-v2/Orchestrator.ts]

    Client->>Router: "dispatchCommand request"
    Router->>Auth: "Lookup RPC_REQUIRED_SCOPES[dispatchCommand]"
    Note over Auth: "Requires AuthOrchestrationOperateScope"
    alt Scope Validated
        Auth-->>Router: "Authorized"
        Router->>Orch: "Orchestrator.dispatchCommand"
        Orch-->>Router: "Result payload"
        Router-->>Client: "RPC Success Response"
    else Scope Invalid
        Auth-->>Router: "EnvironmentAuthorizationError"
        Router-->>Client: "RPC Failure Response"
    end
```

Sources:
[apps/server/src/ws.ts:1-176](),
[apps/server/src/auth/RpcAuthorization.ts:1-125]()

---

## RPC Contracts

All payloads and errors are defined using Effect Schema in `@t3tools/contracts` (`packages/contracts/src/rpc.ts`).

- Guarantees strict type-safety across client and server boundaries.
- Defines tagged errors such as `OrchestrationDispatchCommandError` and `EnvironmentAuthorizationError` [packages/contracts/src/rpc.ts:1-120]().

Sources:
[packages/contracts/src/rpc.ts:1-225]()

---

# Page: Event Sourcing Architecture

# Event Sourcing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)
- [apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts](apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/EffectOutbox.ts](apps/server/src/orchestration-v2/EffectOutbox.ts)
- [apps/server/src/orchestration-v2/EffectWorker.test.ts](apps/server/src/orchestration-v2/EffectWorker.test.ts)
- [apps/server/src/orchestration-v2/EffectWorker.ts](apps/server/src/orchestration-v2/EffectWorker.ts)
- [apps/server/src/orchestration-v2/EventSink.test.ts](apps/server/src/orchestration-v2/EventSink.test.ts)
- [apps/server/src/orchestration-v2/EventSink.ts](apps/server/src/orchestration-v2/EventSink.ts)
- [apps/server/src/orchestration-v2/FoundationPersistence.test.ts](apps/server/src/orchestration-v2/FoundationPersistence.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionRecovery.test.ts](apps/server/src/orchestration-v2/ProjectionRecovery.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts](apps/server/src/orchestration-v2/ProviderSessionManager.test.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.ts](apps/server/src/orchestration-v2/ProviderSessionManager.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.test.ts](apps/server/src/orchestration-v2/RestartContinuation.test.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.ts](apps/server/src/orchestration-v2/RestartContinuation.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.test.ts](apps/server/src/orchestration-v2/RunExecutionService.test.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.ts](apps/server/src/orchestration-v2/RunExecutionService.ts)
- [apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts](apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.ts](apps/server/src/orchestration-v2/runtimeLayer.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/server/src/provider/ClaudeTurnTokenUsage.ts](apps/server/src/provider/ClaudeTurnTokenUsage.ts)
- [apps/server/src/provider/CodexMcpElicitation.test.ts](apps/server/src/provider/CodexMcpElicitation.test.ts)
- [apps/server/src/provider/CodexMcpElicitation.ts](apps/server/src/provider/CodexMcpElicitation.ts)
- [apps/server/src/provider/TurnTokenUsage.test.ts](apps/server/src/provider/TurnTokenUsage.test.ts)
- [apps/server/src/workspace/restoreMissingWorktree.ts](apps/server/src/workspace/restoreMissingWorktree.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)
- [packages/effect-codex-app-server/src/replay.ts](packages/effect-codex-app-server/src/replay.ts)
- [packages/provider-core/src/server/ProviderAdapter.ts](packages/provider-core/src/server/ProviderAdapter.ts)
- [packages/provider-core/src/server/failure.test.ts](packages/provider-core/src/server/failure.test.ts)
- [packages/provider-core/src/server/failure.ts](packages/provider-core/src/server/failure.ts)

</details>



## Purpose and Scope

This document details the event sourcing and CQRS patterns implemented in T3Code's orchestration backend under `apps/server/src/orchestration-v2/`. It covers the lifecycle of command processing, immutable domain event generation, append-only persistence via `EventSinkV2`, read model projections maintained by `ProjectionStore.ts`, the Effect outbox (`EffectOutbox.ts`) for durable side effects, and reactor-based background processing such as `PullRequestWatchReactor.ts`.

The architecture guarantees complete auditability, thread-safe concurrent mutation guards, and high-performance read models optimized for WebSocket streaming to clients.

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:1-188](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](),  
[apps/server/src/orchestration-v2/EventSink.ts:69-160]()

---

## Event Sourcing Fundamentals

T3Code treats all user operations, AI provider responses, and internal maintenance triggers as a sequence of immutable domain events (`OrchestrationV2DomainEvent`). Instead of mutating mutable rows in place, state transitions occur by:
1. Validating incoming `OrchestrationV2Command` requests against current state policies.
2. Committing resulting events via `EventSinkV2` (`apps/server/src/orchestration-v2/EventSink.ts`) to storage.
3. Projecting these events synchronously or asynchronously into query-optimized read models via `ProjectionStoreV2` (`apps/server/src/orchestration-v2/ProjectionStore.ts`).

### Core Orchestration Services

| Service / Class | File Path | Responsibility |
|----------------|-----------|----------------|
| `OrchestratorV2` | `apps/server/src/orchestration-v2/Orchestrator.ts` | Dispatches commands, manages command invariants, and coordinates runs. |
| `EventSinkV2` | `apps/server/src/orchestration-v2/EventSink.ts` | Commits domain events and outbox side effects atomically with database transactions. |
| `ProjectionStoreV2` | `apps/server/src/orchestration-v2/ProjectionStore.ts` | Maintains thread projections, turn history, and timeline state. |
| `EffectOutbox` | `apps/server/src/orchestration-v2/EffectOutbox.ts` | Handles durable side effects and outbox dispatch tasks. |
| `PullRequestWatchReactor` | `apps/server/src/orchestration-v2/PullRequestWatchReactor.ts` | Background loop synchronizing PR status, checks, and comments into thread links. |

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:1-188](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](),  
[apps/server/src/orchestration-v2/EventSink.ts:69-160](),  
[apps/server/src/orchestration-v2/EffectOutbox.ts:1-50]()

---

## CQRS Architecture and Data Flow

The orchestration layer uses Command Query Responsibility Segregation (CQRS) to isolate write-side command evaluation from read-side projection views.

### Diagram: CQRS Write and Read Pipeline

```mermaid
graph TB
    subgraph "WritePath"
        ClientCmd["ClientCommand<br/>OrchestratorV2.dispatch"]
        Orchestrator["OrchestratorV2<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
        EventSink["EventSinkV2<br/>apps/server/src/orchestration-v2/EventSink.ts"]
        EventStore["OrchestrationEventStore<br/>apps/server/src/persistence/OrchestrationEventStore.ts"]
    end

    subgraph "ReadPath"
        ProjectionStore["ProjectionStoreV2<br/>apps/server/src/orchestration-v2/ProjectionStore.ts"]
        ThreadProjection["OrchestrationV2ThreadProjection<br/>packages/contracts/"]
        ClientStream["WebSocket Stream<br/>Client UI"]
    end

    ClientCmd --> Orchestrator
    Orchestrator --> EventSink
    EventSink --> EventStore
    EventStore --> ProjectionStore
    ProjectionStore --> ThreadProjection
    ThreadProjection --> ClientStream
```

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:1-188](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](),  
[apps/server/src/orchestration-v2/EventSink.ts:69-160]()

---

## Command Processing and Event Sinks

When a command is dispatched through `OrchestratorV2.dispatch()`, it passes through validation checks and emits domain events that must pass database-level guards. `EventSinkV2` provides conditional commit mechanisms such as `writeIfRunCurrent` and `writeIfProviderThreadOwner` to ensure that stale provider updates or race conditions cannot overwrite newer session states [apps/server/src/orchestration-v2/EventSink.ts:69-160]().

### Sequence: Command to Event Commit Flow

```mermaid
sequenceDiagram
    participant UI as "Client Interface"
    participant Orch as "OrchestratorV2<br/>apps/server/src/orchestration-v2/Orchestrator.ts"
    participant Sink as "EventSinkV2<br/>apps/server/src/orchestration-v2/EventSink.ts"
    participant Proj as "ProjectionStoreV2<br/>apps/server/src/orchestration-v2/ProjectionStore.ts"

    UI->>Orch: "dispatch(command)"
    Orch->>Sink: "commitCommand(events, effects)"
    Sink->>Proj: "apply(event)"
    Proj-->>Sink: "projection updated"
    Sink-->>UI: "receipt & stored events confirmed"
```

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:1-188](),  
[apps/server/src/orchestration-v2/EventSink.ts:69-160](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

## Effect Outbox and Durable Side Effects

The `EffectOutbox` module (`apps/server/src/orchestration-v2/EffectOutbox.ts`) manages asynchronous, durable side effects triggered by orchestration events. When domain workflows require external coordination (such as spawning provider runs, sending notifications, or syncing remote repository states), tasks are enqueued transactionally alongside domain events. The outbox processor guarantees at-least-once execution with failure retries and transactional safety.

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:150-155](),  
[apps/server/src/orchestration-v2/EffectOutbox.ts:1-50]()

---

## Read Model Projection and Timeline Paging

`ProjectionStoreV2` stores materialized views of thread projections. Because lengthy agent sessions accumulate thousands of turn items, projection histories are bounded and paginated using helper rules defined in `threadHistoryPaging.ts` [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]().

The paging policy caps user turns, maximum items per page, and encoded byte payloads to prevent excessive network transfer and memory overhead over WebSocket RPC streams [apps/server/src/orchestration-v2/ProjectionStore.ts:100-125]().

Sources:  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](),  
[apps/server/src/orchestration-v2/threadHistoryPaging.ts:1-40]()

---

## Reactors and Asynchronous Coordination

Reactors run as background Effect fibers that monitor projections and external systems, reacting by dispatching commands back into the orchestrator. For example, `PullRequestWatchReactor` periodically sweeps watched pull requests and issues updates or notifications [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts:1-100]().

### Diagram: Natural Language & Background Reactors to Code Entities

```mermaid
graph LR
    UserIntent["User / Agent Action"] --> Orchestrator["OrchestratorV2<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
    Orchestrator --> EventSink["EventSinkV2<br/>apps/server/src/orchestration-v2/EventSink.ts"]
    EventSink --> ProjStore["ProjectionStoreV2<br/>apps/server/src/orchestration-v2/ProjectionStore.ts"]
    
    SubagentEvent["Subagent / PR Activity"] --> Reactor["PullRequestWatchReactor<br/>apps/server/src/orchestration-v2/PullRequestWatchReactor.ts"]
    Reactor --> Orchestrator
```

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:1-188](),  
[apps/server/src/orchestration-v2/EventSink.ts:69-160](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](),  
[apps/server/src/orchestration-v2/PullRequestWatchReactor.ts:1-100]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/AppRoot.tsx](apps/web/src/AppRoot.tsx)
- [apps/web/src/appInit.tsx](apps/web/src/appInit.tsx)
- [apps/web/src/appearanceFonts.browser.test.ts](apps/web/src/appearanceFonts.browser.test.ts)
- [apps/web/src/appearanceFonts.ts](apps/web/src/appearanceFonts.ts)
- [apps/web/src/branding.logic.ts](apps/web/src/branding.logic.ts)
- [apps/web/src/browser/BrowserProfileReporter.test.ts](apps/web/src/browser/BrowserProfileReporter.test.ts)
- [apps/web/src/browser/BrowserProfileReporter.ts](apps/web/src/browser/BrowserProfileReporter.ts)
- [apps/web/src/browser/ServerBrowserSurface.browser.test.tsx](apps/web/src/browser/ServerBrowserSurface.browser.test.tsx)
- [apps/web/src/browser/ServerBrowserSurface.tsx](apps/web/src/browser/ServerBrowserSurface.tsx)
- [apps/web/src/browser/browserViewportActions.test.ts](apps/web/src/browser/browserViewportActions.test.ts)
- [apps/web/src/browser/browserViewportActions.ts](apps/web/src/browser/browserViewportActions.ts)
- [apps/web/src/browser/useBrowserViewportResize.ts](apps/web/src/browser/useBrowserViewportResize.ts)
- [apps/web/src/browserFaviconStore.test.ts](apps/web/src/browserFaviconStore.test.ts)
- [apps/web/src/browserFaviconStore.ts](apps/web/src/browserFaviconStore.ts)
- [apps/web/src/browserHistoryStore.test.ts](apps/web/src/browserHistoryStore.test.ts)
- [apps/web/src/browserHistoryStore.ts](apps/web/src/browserHistoryStore.ts)
- [apps/web/src/components/AppSidebarLayout.tsx](apps/web/src/components/AppSidebarLayout.tsx)
- [apps/web/src/components/Sidebar.drag.test.ts](apps/web/src/components/Sidebar.drag.test.ts)
- [apps/web/src/components/Sidebar.drag.ts](apps/web/src/components/Sidebar.drag.ts)
- [apps/web/src/components/Sidebar.motion.ts](apps/web/src/components/Sidebar.motion.ts)
- [apps/web/src/components/SidebarStageBackdrop.tsx](apps/web/src/components/SidebarStageBackdrop.tsx)
- [apps/web/src/components/settings/FontFamilyPicker.tsx](apps/web/src/components/settings/FontFamilyPicker.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx](apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.tsx](apps/web/src/components/settings/SettingsSidebarNav.tsx)
- [apps/web/src/components/settings/settingsSectionNavigation.ts](apps/web/src/components/settings/settingsSectionNavigation.ts)
- [apps/web/src/components/sidebar/SidebarChrome.tsx](apps/web/src/components/sidebar/SidebarChrome.tsx)
- [apps/web/src/components/sidebar/routeReveal.browser.test.tsx](apps/web/src/components/sidebar/routeReveal.browser.test.tsx)
- [apps/web/src/components/sidebar/routeReveal.ts](apps/web/src/components/sidebar/routeReveal.ts)
- [apps/web/src/components/ui/sidebar.browser.test.tsx](apps/web/src/components/ui/sidebar.browser.test.tsx)
- [apps/web/src/components/ui/sidebar.tsx](apps/web/src/components/ui/sidebar.tsx)
- [apps/web/src/hooks/useLocalStorage.ts](apps/web/src/hooks/useLocalStorage.ts)
- [apps/web/src/hooks/useSettings.ts](apps/web/src/hooks/useSettings.ts)
- [apps/web/src/routeTree.gen.ts](apps/web/src/routeTree.gen.ts)
- [apps/web/src/routes/__root.tsx](apps/web/src/routes/__root.tsx)
- [apps/web/src/state/environments.ts](apps/web/src/state/environments.ts)
- [docs/internals/overview.md](docs/internals/overview.md)
- [packages/client-runtime/src/preview/serverBrowserStream.test.ts](packages/client-runtime/src/preview/serverBrowserStream.test.ts)
- [packages/client-runtime/src/preview/serverBrowserStream.ts](packages/client-runtime/src/preview/serverBrowserStream.ts)
- [packages/client-runtime/src/state/sharedSettings.test.ts](packages/client-runtime/src/state/sharedSettings.test.ts)
- [packages/client-runtime/src/state/sharedSettings.ts](packages/client-runtime/src/state/sharedSettings.ts)
- [scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts](scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts)

</details>



The frontend application is a React-based single-page application (SPA) serving as the user interface for T3Code. It renders the chat interface, manages client-side state, handles user interactions, and communicates with the backend server via WebSocket and HTTP protocols. The frontend supports dual deployment models as both a web SPA and an Electron desktop wrapper [apps/web/src/main.tsx:1-28]().

This page provides a high-level overview of the React frontend's architecture, component organization, routing strategies, and state management approach. Detailed technical specifications for each UI subsystem are maintained in their respective child pages.

Sources: [apps/web/src/main.tsx:1-28]()

---

## Frontend Subsystems and Child Pages

The frontend architecture is modularized into discrete UI subsystems, each detailed in a dedicated child page:

- **Chat Interface & State Management (#3.1)** — Covers core chat UI elements like `ChatView`, message timeline rendering, chat input composer, draft persistence, session state derivation, optimistic updates versus server acknowledgements, work log generation, pending approvals, and the sidebar thread lifecycle.
- **Diff & Code Review Interface (#3.2)** — Focuses on `DiffPanel` and diff rendering, including turn-based diffs, working tree and branch scopes, worker pool parsing and syntax highlighting, virtualized rendering, markdown file-link resolution, and file browser/preview panels.
- **Git Integration UI (#3.3)** — Summarizes client-side Git UI components and coordination with backend VCS services. Links to child sections for the [Branch Toolbar](#3.3.1), [Git Actions Control](#3.3.2), and [Pull Request Review UI](#3.3.3).
- **Terminal Integration (#3.4)** — Details terminal rendering and interaction via `ThreadTerminalDrawer`, supporting xterm/ghostty-based rendering, multi-terminal management, grouping, split/new actions, terminal context capturing for chat, and WASM rendering bindings via `libghostty-vt`.
- **Settings & Configuration (#3.5)** — Explains the app settings system spanning themes, timestamp formatting, custom model/provider instances, local persistence, settings routes, layout, and desktop update management [apps/web/src/hooks/useSettings.ts:1-65]().
- **Usage, Models & Provider Pickers (#3.6)** — Covers client-side usage dashboards, API provider and model selectors, traits pickers, context window meters, and load-balancing UI views.
- **Command Palette, Navigation & Shell Chrome (#3.7)** — Covers command palette search, sidebar chrome/layout (`SidebarChromeHeader`), routes, root providers, toasts (`ToastProvider`), project scripts, and chat headers [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]().

Sources: [apps/web/src/hooks/useSettings.ts:1-65](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]()

---

## Technology Stack

| Technology            | Purpose                          | Key Files / References                                   |
|-----------------------|---------------------------------|---------------------------------------------------------|
| **React**             | UI Framework                    | Core components and hooks [apps/web/src/main.tsx:1-57]() |
| **TanStack Router**   | File-based routing              | Route declarations [apps/web/src/routes/__root.tsx:63-114]() |
| **Effect Atom**        | Reactive client state management | Reactive state atoms and client runtime state [apps/web/src/components/AppSidebarLayout.tsx:1-66]() |
| **Tailwind CSS**       | Styling and layout utilities    | Global styles and utilities [apps/web/index.html:1-25]() |
| **Effect Schema**      | Validation and type safety      | Data schemas and validation contracts [apps/web/src/components/ui/sidebar.tsx:20-25]() |

Sources: [apps/web/src/main.tsx:1-57](), [apps/web/src/routes/__root.tsx:63-114](), [apps/web/src/components/AppSidebarLayout.tsx:1-66](), [apps/web/index.html:1-25](), [apps/web/src/components/ui/sidebar.tsx:20-25]()

---

## Application Architecture

The React frontend is architected as a layered, modular SPA that integrates routing shells, layout primitives, interactive UI components, and reactive state stores.

### UI to Code Entity Map

Diagram: Frontend UI Architecture Mapping
```mermaid
graph TD
    subgraph Routing ["TanStack Router & Shell"]
      RootRoute["RootRoute<br/>apps/web/src/routes/__root.tsx"]
      AppSidebarLayout["AppSidebarLayout<br/>apps/web/src/components/AppSidebarLayout.tsx"]
    end
    
    subgraph State ["Atoms & Stores"]
      ServerKeybindingsAtom["primaryServerKeybindingsAtom<br/>apps/web/src/components/AppSidebarLayout.tsx"]
      RightPanelStore["useRightPanelStore<br/>apps/web/src/components/AppSidebarLayout.tsx"]
      TerminalUiStore["useTerminalUiStateStore<br/>apps/web/src/components/AppSidebarLayout.tsx"]
    end
    
    subgraph Components ["React Components"]
      SidebarProvider["SidebarProvider<br/>apps/web/src/components/ui/sidebar.tsx"]
      SidebarChromeHeader["SidebarChromeHeader<br/>apps/web/src/components/sidebar/SidebarChrome.tsx"]
      ToastProvider["ToastProvider<br/>apps/web/src/components/ui/toast.tsx"]
    end
    
    RootRoute -->|renders| AppSidebarLayout
    AppSidebarLayout -->|contains| SidebarProvider
    AppSidebarLayout -->|contains| SidebarChromeHeader
    RootRoute -->|contains| ToastProvider
    AppSidebarLayout -->|reads| ServerKeybindingsAtom
    AppSidebarLayout -->|reads| RightPanelStore
    AppSidebarLayout -->|reads| TerminalUiStore
```

This diagram maps user-facing route entry points to core layout components, navigation containers, and state atoms. For details, see [Chat Interface & State Management](#3.1) and [Settings & Configuration](#3.5).

Sources: [apps/web/src/routes/__root.tsx:63-142](), [apps/web/src/components/AppSidebarLayout.tsx:1-66](), [apps/web/src/components/ui/sidebar.tsx:177-205](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]()

---

### Subsystem Mapping: Natural Language to Code Entities

Diagram: Subsystem to Code Entity Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
      ChatViewSession["AI Chat Timeline & Composer"]
      DiffReview["Code Diff & Review Links"]
      SidebarNavigation["Sidebar Navigation & Chrome"]
      AppSettingsSystem["Settings Persistence & Hooks"]
    end
    
    subgraph "Code Entity Space"
      ChatRouteLayout["ChatRouteLayout<br/>apps/web/src/routes/_chat.tsx"]
      PullRequestLinkPreview["PullRequestLinkPreview<br/>apps/web/src/components/pullRequest/PullRequestLinkPreview.tsx"]
      SidebarChromeHeader["SidebarChromeHeader<br/>apps/web/src/components/sidebar/SidebarChrome.tsx"]
      UseSettings["persistClientSettingsPatch<br/>apps/web/src/hooks/useSettings.ts"]
    end
    
    ChatViewSession --> ChatRouteLayout
    DiffReview --> PullRequestLinkPreview
    SidebarNavigation --> SidebarChromeHeader
    AppSettingsSystem --> UseSettings
```

This diagram bridges high-level user subsystems to their underlying implementation files. Chat route handling is managed by `_chat.tsx`, pull request previews use `PullRequestLinkPreview.tsx`, sidebar top headers use `SidebarChrome.tsx`, and configuration/settings persistence relies on `useSettings.ts`.

Sources: [apps/web/src/routes/_chat.tsx:18-46](), [apps/web/src/components/pullRequest/PullRequestLinkPreview.tsx:32-152](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/hooks/useSettings.ts:190-195]()

---

## Core Layout and Shell

The frontend UI employs a flexible, responsive split-layout architecture designed for desktop and mobile runtimes:

- **Root Route (`apps/web/src/routes/__root.tsx`)** — Establishes the application shell context, global toast providers, authentication gates, and bootstrap coordinators [apps/web/src/routes/__root.tsx:63-140]().
- **Application Layout (`apps/web/src/components/AppSidebarLayout.tsx`)** — Manages responsive sidebar sizing, workspace control bar positioning, and navigation command registrations [apps/web/src/components/AppSidebarLayout.tsx:34-66]().
- **Sidebar Chrome & Primitives (`apps/web/src/components/ui/sidebar.tsx`)** — Implements the collapsible sidebar component hierarchy (`SidebarProvider`, `Sidebar`, `SidebarContent`), supporting cookie-persisted state, custom resize handles, and environment stage identification badges [apps/web/src/components/ui/sidebar.tsx:135-175]().
- **Sidebar Chrome Header (`apps/web/src/components/sidebar/SidebarChrome.tsx`)** — Renders environment identification badges, drag regions for desktop window management, and history navigation buttons [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94]().

Sources: [apps/web/src/routes/__root.tsx:63-140](), [apps/web/src/components/AppSidebarLayout.tsx:34-66](), [apps/web/src/components/ui/sidebar.tsx:135-175](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94]()

---

## State Management Overview

Client-side state management combines reactive atoms, lightweight stores, and controlled local persistence:

- **Effect Atoms** — Power persistent, type-safe reactive state linked directly to RPC subscriptions and backend entity streams.
- **Zustand UI Stores** — Manage ephemeral UI transient states, such as right panel visibility (`useRightPanelStore`), terminal UI states (`useTerminalUiStateStore`), and sidebar open/collapse state via external stores [apps/web/src/components/ui/sidebar.tsx:135-175]().
- **Draft & Composer Persistence** — Preserves chat inputs, attachments, and session editing states across route changes and navigation actions.
- **Client Settings Hydration (`apps/web/src/hooks/useSettings.ts`)** — Manages asynchronous retrieval and reactive persistence of user configuration, syncing patches back to local storage and backend endpoints [apps/web/src/hooks/useSettings.ts:132-195]().

For detailed store architecture and action handling, see [Chat Interface & State Management](#3.1).

Sources: [apps/web/src/components/ui/sidebar.tsx:135-175](), [apps/web/src/hooks/useSettings.ts:132-195]()

---

## See Also — Child Pages

- [Chat Interface & State Management](#3.1)
- [Diff & Code Review Interface](#3.2)
- [Git Integration UI](#3.3)
  - [Branch Toolbar](#3.3.1)
  - [Git Actions Control](#3.3.2)
  - [Pull Request Review UI](#3.3.3)
- [Terminal Integration](#3.4)
- [Settings & Configuration](#3.5)
- [Usage, Models & Provider Pickers](#3.6)
- [Command Palette, Navigation & Shell Chrome](#3.7)

---

**Sources:**  
[apps/web/src/main.tsx:1-28](),  
[apps/web/src/routes/__root.tsx:63-140](),  
[apps/web/src/components/AppSidebarLayout.tsx:34-66](),  
[apps/web/src/components/ui/sidebar.tsx:135-175](),  
[apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](),  
[apps/web/src/hooks/useSettings.ts:132-195]()

---

# Page: Chat Interface & State Management

# Chat Interface & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/home/HomeRouteScreen.tsx](apps/mobile/src/features/home/HomeRouteScreen.tsx)
- [apps/mobile/src/features/home/HomeScreen.tsx](apps/mobile/src/features/home/HomeScreen.tsx)
- [apps/mobile/src/features/home/home-list-filter-menu.test.ts](apps/mobile/src/features/home/home-list-filter-menu.test.ts)
- [apps/mobile/src/features/home/home-list-filter-menu.ts](apps/mobile/src/features/home/home-list-filter-menu.ts)
- [apps/mobile/src/features/home/swipe-row-activation.test.ts](apps/mobile/src/features/home/swipe-row-activation.test.ts)
- [apps/mobile/src/features/home/swipe-row-activation.ts](apps/mobile/src/features/home/swipe-row-activation.ts)
- [apps/mobile/src/features/home/thread-swipe-actions.tsx](apps/mobile/src/features/home/thread-swipe-actions.tsx)
- [apps/mobile/src/features/home/useThreadListActions.test.ts](apps/mobile/src/features/home/useThreadListActions.test.ts)
- [apps/mobile/src/features/home/useThreadListActions.ts](apps/mobile/src/features/home/useThreadListActions.ts)
- [apps/mobile/src/features/threads/PendingUserInputCard.tsx](apps/mobile/src/features/threads/PendingUserInputCard.tsx)
- [apps/mobile/src/features/threads/ThreadFeed.tsx](apps/mobile/src/features/threads/ThreadFeed.tsx)
- [apps/mobile/src/features/threads/ThreadNavigationSidebar.tsx](apps/mobile/src/features/threads/ThreadNavigationSidebar.tsx)
- [apps/mobile/src/features/threads/thread-list-v2-items.tsx](apps/mobile/src/features/threads/thread-list-v2-items.tsx)
- [apps/mobile/src/features/threads/thread-work-log.tsx](apps/mobile/src/features/threads/thread-work-log.tsx)
- [apps/mobile/src/features/threads/threadListAnimations.ts](apps/mobile/src/features/threads/threadListAnimations.ts)
- [apps/mobile/src/features/threads/threadListV2.test.ts](apps/mobile/src/features/threads/threadListV2.test.ts)
- [apps/mobile/src/features/threads/threadListV2.ts](apps/mobile/src/features/threads/threadListV2.ts)
- [apps/mobile/src/lib/threadActivity.test.ts](apps/mobile/src/lib/threadActivity.test.ts)
- [apps/mobile/src/lib/threadActivity.ts](apps/mobile/src/lib/threadActivity.ts)
- [apps/mobile/src/state/olderSettledShelf.ts](apps/mobile/src/state/olderSettledShelf.ts)
- [apps/mobile/src/state/use-selected-thread-requests.ts](apps/mobile/src/state/use-selected-thread-requests.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.test.ts](apps/server/src/orchestration-v2/ThreadSearch.test.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.ts](apps/server/src/orchestration-v2/ThreadSearch.ts)
- [apps/server/src/orchestration-v2/messageSearchIndex.ts](apps/server/src/orchestration-v2/messageSearchIndex.ts)
- [apps/web/src/components/ChatView.browser.test.tsx](apps/web/src/components/ChatView.browser.test.tsx)
- [apps/web/src/components/ChatView.handoffCompaction.browser.test.tsx](apps/web/src/components/ChatView.handoffCompaction.browser.test.tsx)
- [apps/web/src/components/ChatView.logic.test.ts](apps/web/src/components/ChatView.logic.test.ts)
- [apps/web/src/components/ChatView.logic.ts](apps/web/src/components/ChatView.logic.ts)
- [apps/web/src/components/ChatView.tsx](apps/web/src/components/ChatView.tsx)
- [apps/web/src/components/Sidebar.logic.test.ts](apps/web/src/components/Sidebar.logic.test.ts)
- [apps/web/src/components/Sidebar.logic.ts](apps/web/src/components/Sidebar.logic.ts)
- [apps/web/src/components/Sidebar.tsx](apps/web/src/components/Sidebar.tsx)
- [apps/web/src/components/chat/ChatComposer.tsx](apps/web/src/components/chat/ChatComposer.tsx)
- [apps/web/src/components/chat/ComposerPendingUserInputPanel.direction.browser.test.tsx](apps/web/src/components/chat/ComposerPendingUserInputPanel.direction.browser.test.tsx)
- [apps/web/src/components/chat/ComposerPendingUserInputPanel.navigation.browser.test.tsx](apps/web/src/components/chat/ComposerPendingUserInputPanel.navigation.browser.test.tsx)
- [apps/web/src/components/chat/ComposerPendingUserInputPanel.tsx](apps/web/src/components/chat/ComposerPendingUserInputPanel.tsx)
- [apps/web/src/components/chat/DraftHeroHeadline.browser.test.tsx](apps/web/src/components/chat/DraftHeroHeadline.browser.test.tsx)
- [apps/web/src/components/chat/MessagesTimeline.logic.test.ts](apps/web/src/components/chat/MessagesTimeline.logic.test.ts)
- [apps/web/src/components/chat/MessagesTimeline.logic.ts](apps/web/src/components/chat/MessagesTimeline.logic.ts)
- [apps/web/src/components/chat/MessagesTimeline.tsx](apps/web/src/components/chat/MessagesTimeline.tsx)
- [apps/web/src/components/chat/SideChatPane.tsx](apps/web/src/components/chat/SideChatPane.tsx)
- [apps/web/src/components/chat/chatViewSend.ts](apps/web/src/components/chat/chatViewSend.ts)
- [apps/web/src/components/chat/composerCommandKey.ts](apps/web/src/components/chat/composerCommandKey.ts)
- [apps/web/src/components/chat/composerPromptHistory.test.ts](apps/web/src/components/chat/composerPromptHistory.test.ts)
- [apps/web/src/components/chat/composerPromptHistory.ts](apps/web/src/components/chat/composerPromptHistory.ts)
- [apps/web/src/components/chat/composerSend.logic.test.ts](apps/web/src/components/chat/composerSend.logic.test.ts)
- [apps/web/src/components/chat/composerSend.logic.ts](apps/web/src/components/chat/composerSend.logic.ts)
- [apps/web/src/components/chat/useComposerSend.ts](apps/web/src/components/chat/useComposerSend.ts)
- [apps/web/src/components/chat/useMultipleModelSend.ts](apps/web/src/components/chat/useMultipleModelSend.ts)
- [apps/web/src/components/chat/usePendingThreadRequests.ts](apps/web/src/components/chat/usePendingThreadRequests.ts)
- [apps/web/src/components/chat/useRightPanelActions.ts](apps/web/src/components/chat/useRightPanelActions.ts)
- [apps/web/src/components/ui/checkbox.tsx](apps/web/src/components/ui/checkbox.tsx)
- [apps/web/src/composer-list-continuation.test.ts](apps/web/src/composer-list-continuation.test.ts)
- [apps/web/src/composer-list-continuation.ts](apps/web/src/composer-list-continuation.ts)
- [apps/web/src/composer-logic.test.ts](apps/web/src/composer-logic.test.ts)
- [apps/web/src/composer-logic.ts](apps/web/src/composer-logic.ts)
- [apps/web/src/hooks/useNewProject.ts](apps/web/src/hooks/useNewProject.ts)
- [apps/web/src/lib/attachmentUploadQueue.test.ts](apps/web/src/lib/attachmentUploadQueue.test.ts)
- [apps/web/src/lib/attachmentUploadQueue.ts](apps/web/src/lib/attachmentUploadQueue.ts)
- [apps/web/src/pendingUserInput.test.ts](apps/web/src/pendingUserInput.test.ts)
- [apps/web/src/pendingUserInput.ts](apps/web/src/pendingUserInput.ts)
- [apps/web/src/proposedPlan.ts](apps/web/src/proposedPlan.ts)
- [apps/web/src/questionAttachments.test.ts](apps/web/src/questionAttachments.test.ts)
- [apps/web/src/questionAttachments.ts](apps/web/src/questionAttachments.ts)
- [apps/web/src/session-logic.test.ts](apps/web/src/session-logic.test.ts)
- [apps/web/src/session-logic.ts](apps/web/src/session-logic.ts)
- [apps/web/src/state/olderSettledShelf.browser.test.tsx](apps/web/src/state/olderSettledShelf.browser.test.tsx)
- [apps/web/src/state/olderSettledShelf.ts](apps/web/src/state/olderSettledShelf.ts)
- [apps/web/test/appScenarios.renders.tsx](apps/web/test/appScenarios.renders.tsx)
- [apps/web/test/fakeEnvironment.ts](apps/web/test/fakeEnvironment.ts)
- [docs/internals/composer-editors.md](docs/internals/composer-editors.md)
- [docs/user/composer.md](docs/user/composer.md)
- [docs/user/thread-sidebar.md](docs/user/thread-sidebar.md)
- [packages/client-runtime/src/state/olderSettledThreads.test.ts](packages/client-runtime/src/state/olderSettledThreads.test.ts)
- [packages/client-runtime/src/state/olderSettledThreads.ts](packages/client-runtime/src/state/olderSettledThreads.ts)
- [packages/client-runtime/src/state/threadRequests.test.ts](packages/client-runtime/src/state/threadRequests.test.ts)
- [packages/client-runtime/src/state/threadRequests.ts](packages/client-runtime/src/state/threadRequests.ts)
- [packages/client-runtime/src/state/threadSettled.ts](packages/client-runtime/src/state/threadSettled.ts)
- [packages/client-runtime/src/state/threadSnoozed.test.ts](packages/client-runtime/src/state/threadSnoozed.test.ts)
- [packages/client-runtime/src/work-log/presentation.test.ts](packages/client-runtime/src/work-log/presentation.test.ts)
- [packages/client-runtime/src/work-log/presentation.ts](packages/client-runtime/src/work-log/presentation.ts)
- [packages/shared/src/composerTrigger.test.ts](packages/shared/src/composerTrigger.test.ts)
- [packages/shared/src/composerTrigger.ts](packages/shared/src/composerTrigger.ts)
- [patches/react-native-gesture-handler@3.5.0.patch](patches/react-native-gesture-handler@3.5.0.patch)
- [patches/react-native-keyboard-controller@1.23.0.patch](patches/react-native-keyboard-controller@1.23.0.patch)
- [scripts/scenarios/edit-from-here-keeps-thread-mention.e2e.ts](scripts/scenarios/edit-from-here-keeps-thread-mention.e2e.ts)
- [scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts](scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts)
- [scripts/scenarios/thread-search-finds-accented-message.e2e.ts](scripts/scenarios/thread-search-finds-accented-message.e2e.ts)
- [scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts](scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts)

</details>



## Purpose and Scope

This document details the chat interface implementation and client-side state management in the T3Code web application. It provides a comprehensive explanation of the primary `ChatView` component [apps/web/src/components/ChatView.tsx:1-25](), the multi-store state architecture, session and timeline derivation (`MessagesTimeline.logic.ts` [apps/web/src/components/chat/MessagesTimeline.logic.ts:1-40](), `session-logic.ts` [apps/web/src/session-logic.ts:1-50]()), optimistic UI updates versus server acknowledgement (`optimisticUserMessages.ts` [apps/web/src/components/ChatView.tsx:26-30]()), work log derivation, pending approvals/user input handling, and sidebar thread lifecycle handling [apps/web/src/components/Sidebar.tsx:21-45]().

Sources: [apps/web/src/components/ChatView.tsx:1-147](), [apps/web/src/components/chat/MessagesTimeline.tsx:1-100](), [apps/web/src/components/chat/ChatComposer.tsx:1-110](), [apps/web/src/components/chat/MessagesTimeline.logic.ts:1-40]()

---

## Component Architecture

The chat interface is centered around the `ChatView` component, which orchestrates multiple child components and manages complex interaction and state synchronization workflows.

### ChatView Component Hierarchy

```mermaid
graph TB
    ChatView["ChatView apps/web/src/components/ChatView.tsx"]
    MessagesTimeline["MessagesTimeline apps/web/src/components/chat/MessagesTimeline.tsx"]
    ChatComposer["ChatComposer apps/web/src/components/chat/ChatComposer.tsx"]
    ComposerPromptEditor["ComposerPromptEditorTiptap apps/web/src/components/ComposerPromptEditorTiptap.tsx"]
    ThreadTerminalDrawer["ThreadTerminalDrawer apps/web/src/components/chat/useChatTerminalActions.ts"]
    
    ChatView --> MessagesTimeline
    ChatView --> ChatComposer
    ChatView --> ThreadTerminalDrawer
    
    ChatComposer --> ComposerPromptEditor
```
*Figure 1: Component hierarchy linking `ChatView` to its primary sub-renderers and input systems.*

Sources: [apps/web/src/components/ChatView.tsx:1-147](), [apps/web/src/components/chat/MessagesTimeline.tsx:1-100](), [apps/web/src/components/chat/ChatComposer.tsx:1-156]()

This architecture exhibits a clear modular decomposition:
- `ChatView`: Root orchestrator managing global chat state, keyboard shortcuts, and optimistic UI that bridges user input to backend acknowledgement [apps/web/src/components/ChatView.tsx:1-50]().
- `MessagesTimeline`: Efficient rendering of message history with virtualization support via the `@legendapp/list/react` component [apps/web/src/components/chat/MessagesTimeline.tsx:48-53]().
- `ChatComposer`: Input area managing prompt text, attachments, and submission logic with draft state persistence [apps/web/src/components/chat/ChatComposer.tsx:100-110]().
- `ThreadTerminalDrawer`: Terminal session interface integrated with terminal UI state stores [apps/web/src/components/Sidebar.tsx:100-105]().

Sources: [apps/web/src/components/ChatView.tsx:77-105](), [apps/web/src/components/chat/MessagesTimeline.tsx:44-58](), [apps/web/src/components/Sidebar.tsx:100-105]()

### Component Responsibilities Overview

| Component                   | Responsibility                                                  | Key State / Props                                           |
|-----------------------------|----------------------------------------------------------------|-------------------------------------------------------------|
| `ChatView`                  | Root container; orchestrates state; handles keyboard shortcuts | Session phase, optimistic message state, thread routing [apps/web/src/components/ChatView.tsx:120-147]() |
| `MessagesTimeline`           | Renders message timeline with virtualization                   | Timeline entries, scroll anchoring, message rendering state [apps/web/src/components/chat/MessagesTimeline.tsx:40-95]() |
| `ChatComposer`               | Handles user input, draft persistence, attachment management  | Draft state, send handlers, attachment upload states [apps/web/src/components/chat/ChatComposer.tsx:90-136]() |
| `Sidebar`                   | Manages thread lifecycle, grouping, snoozing                   | Settled threads, snooze state, project grouping [apps/web/src/components/Sidebar.tsx:27-41]() |

Sources: [apps/web/src/components/ChatView.tsx:120-147](), [apps/web/src/components/chat/MessagesTimeline.tsx:40-95](), [apps/web/src/components/chat/ChatComposer.tsx:90-136](), [apps/web/src/components/Sidebar.tsx:27-41]()

---

## State Management Architecture

T3Code's chat interface uses a combination of React, Zustand stores, and Effect-Atom reactors for state management. Several stores coordinate to keep data consistent and performant:

### Multi-Layer Store Architecture

```mermaid
graph TB
    subgraph ServerReadModel ["Server Read Model"]
        OrchestrationReadModel["OrchestrationReadModel apps/web/src/state/entities.ts"]
    end
    
    subgraph GlobalClientState ["Global Client State (Atoms)"]
        ProjectEnv["projectEnvironment apps/web/src/state/projects.ts"]
        ThreadEnv["threadEnvironment apps/web/src/state/threads.ts"]
    end
    
    subgraph ComposerDraftStoreLayer ["Composer Draft Store (Zustand)"]
        ComposerStore["composerDraftStore apps/web/src/composerDraftStore.ts"]
    end
    
    subgraph SidebarAndLifecycle ["Sidebar & Lifecycle"]
        SidebarLogic["Sidebar.logic.ts apps/web/src/components/Sidebar.logic.ts"]
    end
    
    OrchestrationReadModel -- "RPC / WebSocket" --> ProjectEnv
    OrchestrationReadModel -- "RPC / WebSocket" --> ThreadEnv
    
    ThreadEnv --> SidebarLogic
    ComposerStore --> ChatView["ChatView apps/web/src/components/ChatView.tsx"]
    SidebarLogic --> Sidebar["Sidebar apps/web/src/components/Sidebar.tsx"]
```
*Figure 2: Multi-layer store coordination between server synchronization atoms, client Zustand draft stores, and sidebar logic modules.*

Sources: [apps/web/src/composerDraftStore.ts:55-197](), [apps/web/src/components/ChatView.tsx:58-70](), [apps/web/src/components/Sidebar.tsx:150-165]()

**Explanation:**
- **OrchestrationReadModel** represents the canonical thread, turn, and activity read model from the backend.
- **Global Client State** holds reactive atoms reflecting projects, threads, and VCS state.
- **Composer Draft Store** is a local persistent store for draft states keyed by thread. It tracks prompt text, file/image attachments, and enriched terminal/element contexts.
- **Sidebar & Lifecycle modules** watch global state and derive thread lifecycle categories for the sidebar [apps/web/src/components/Sidebar.logic.ts:1-30]().

Sources: [apps/web/src/composerDraftStore.ts:55-197](), [apps/web/src/components/ChatView.tsx:58-70](), [apps/web/src/components/Sidebar.logic.ts:1-30]()

---

## Sidebar Thread Lifecycle

The sidebar manages thread visibility and state grouping using three core lifecycle states:

| State    | Description                                                                               |
|----------|-------------------------------------------------------------------------------------------|
| **Active**  | Threads active or recently interacted with; in-progress AI conversations                  |
| **Snoozed** | Temporarily hidden threads with scheduled wake times, using `effectiveSnoozed()` helper [apps/web/src/components/Sidebar.tsx:28-30]() |
| **Settled** | Finished or archived threads, grouped in "History"; detected by settled overrides [apps/web/src/components/Sidebar.logic.ts:46-51]() |

```mermaid
graph TB
    AllThreads["AllThreads apps/web/src/state/threads.ts"]
    Active["ActiveThreads"]
    Snoozed["SnoozedThreads"]
    Settled["SettledThreads"]
    
    AllThreads -->|"effectiveSnoozed=false and !settled"| Active
    AllThreads -->|"effectiveSnoozed=true"| Snoozed
    AllThreads -->|"effectiveSettled=true"| Settled
```
*Figure 3: Thread categorization logic mapping raw thread streams to sidebar sections.*

Sources: [apps/web/src/components/Sidebar.tsx:21-45](), [apps/web/src/components/Sidebar.logic.ts:28-51]()

- The sidebar dynamically updates thread groups using timestamps and settled flags.
- `effectiveSnoozed` determines if a thread’s snooze expires in the future [apps/web/src/components/Sidebar.tsx:28-30]().
- Settled is implied by the settled override or archive/deletion flags [apps/web/src/components/Sidebar.logic.ts:46-51]().

Sources: [apps/web/src/components/Sidebar.tsx:21-31](), [apps/web/src/components/Sidebar.logic.ts:28-51]()

---

## Composer Draft Store & Persistence

The `composerDraftStore` manages per-thread ephemeral draft state including prompt text and file attachments, with automatic persistence to `localStorage`.

### Persistence Details
- Storage key: `"t3code:composer-drafts:v1"` is used for storing drafts in `localStorage`, managed via debounced serialization [apps/web/src/composerDraftStore.ts:93-118]().
- The store writes pending changes after a debounced interval to reduce I/O overhead [apps/web/src/composerDraftStore.ts:101-118]().
- On page unload, pending writes are flushed explicitly for data integrity [apps/web/src/composerDraftStore.ts:132-136]().

### Draft State Contents
- **Prompt**: The current text in the composer including cursor position.
- **Attachments**: Images and files with metadata such as preview URLs, file sizes, and local handles [apps/web/src/composerDraftStore.ts:138-161]().
- **Context Elements**: Terminal and element contexts for rich prompt enhancements.

```mermaid
flowchart LR
    ComposerDraftStore["composerDraftStore apps/web/src/composerDraftStore.ts"]
    LocalStorage["localStorage"]
    BrowserUnloadEvent["window.beforeunload"]
    
    ComposerDraftStore -- "persists with debounce" --> LocalStorage
    BrowserUnloadEvent -- "flush" --> ComposerDraftStore
```
*Figure 4: Draft persistence flow ensuring prompt durability across sessions and page unloads.*

Sources: [apps/web/src/composerDraftStore.ts:93-136](), [apps/web/src/components/chat/ChatComposer.tsx:100-135]()

---

## Session State Derivation, Timeline, Work Log & Pending Approvals

The `ChatView` derives UI session state from raw orchestration data using a pipeline of transformation functions located in `session-logic.ts` [apps/web/src/session-logic.ts:125-170]() and `MessagesTimeline.logic.ts` [apps/web/src/components/chat/MessagesTimeline.logic.ts:25-45]().

### Timeline Derivation Pipeline

```mermaid
graph LR
    ThreadActivities["ThreadActivities"]
    Messages["ChatMessages"]
    ProposedPlans["ProposedPlans"]
    WorkLogEntries["WorkLogEntries"]
    
    ThreadActivities --> Messages
    ThreadActivities --> ProposedPlans
    ThreadActivities --> WorkLogEntries
    
    Messages --> Merge["deriveTimelineEntries apps/web/src/session-logic.ts"]
    ProposedPlans --> Merge
    WorkLogEntries --> Merge
    
    Merge --> TimelineEntries["TimelineEntries"]
    TimelineEntries --> TimelineRows["deriveMessagesTimelineRows apps/web/src/components/chat/MessagesTimeline.logic.ts"]
```
*Figure 5: Transformation of raw orchestration activities into typed timeline entries and view-ready timeline rows.*

Sources: [apps/web/src/session-logic.ts:125-170](), [apps/web/src/components/chat/MessagesTimeline.logic.ts:25-35]()

- Derivation combines disparate activity types (messages, plans, work log entries, tool calls) into a unified timeline [apps/web/src/session-logic.ts:125-170]().
- Work log entries (`WorkLogEntry`) are filtered and grouped by run ID and lifecycle state (e.g., in-progress vs completed tool calls) [apps/web/src/components/chat/MessagesTimeline.logic.ts:94-115]().
- Pending approvals and user input requests (`ThreadPendingApproval`, `ThreadPendingUserInput`) are derived reactively from thread execution states and surfaced through dedicated timeline rows (`TimelinePendingApprovalRow`) [apps/web/src/components/chat/MessagesTimeline.tsx:9-10]().

Sources: [apps/web/src/session-logic.ts:125-170](), [apps/web/src/components/chat/MessagesTimeline.logic.ts:25-35](), [apps/web/src/components/chat/MessagesTimeline.tsx:9-10]()

---

## Optimistic Updates and Server Acknowledgement

The chat UI implements optimistic dispatch to enhance responsiveness for user-submitted messages.

### Optimistic Dispatch Flow
1. **Input Submission**: When a user submits a message or turn, `ChatComposer` invokes `ChatView` handlers that create an optimistic draft locally [apps/web/src/components/ChatView.tsx:20-25]().
2. **Draft Store Update**: The optimistic message and attachments are stored in `composerDraftStore` and reconciled via `applyOptimisticUserMessagesAction` for immediate UI rendering [apps/web/src/components/ChatView.tsx:26-30]().
3. **Server Submission**: The turn command is sent to the server asynchronously [apps/web/src/components/chat/ChatComposer.tsx:170-179]().
4. **Server ACK**: Upon receiving the authoritative server message event (`message.created`), the client reconciles the optimistic item into the canonical timeline via `reconcileOptimisticUserMessages` [apps/web/src/components/ChatView.tsx:26-30]().

```mermaid
sequenceDiagram
    participant User
    participant ChatComposer as ChatComposer apps/web/src/components/chat/ChatComposer.tsx
    participant ClientStore as composerDraftStore apps/web/src/composerDraftStore.ts
    participant Server
    
    User ->> ChatComposer: Submit message
    ChatComposer ->> ClientStore: Create optimistic draft
    ClientStore ->> UI: Render optimistic message
    ChatComposer ->> Server: Send turn command
    Server -->> ClientStore: message.created event
    ClientStore ->> UI: Update to server-backed version
```
*Figure 6: Sequence diagram contrasting optimistic local dispatch with server event reconciliation.*

Sources: [apps/web/src/composerDraftStore.ts:97-106](), [apps/web/src/components/chat/ChatComposer.tsx:170-179](), [apps/web/src/components/ChatView.tsx:20-30]()

---

## Natural Language to Code Entity Mappings

### Layer 1: Component & Module Association

```mermaid
graph TD
    ChatInterface["Chat Interface"] --> ChatViewComponent["ChatView apps/web/src/components/ChatView.tsx"]
    MessageTimeline["Message Timeline"] --> MessagesTimelineComponent["MessagesTimeline apps/web/src/components/chat/MessagesTimeline.tsx"]
    Composer["Message Composer"] --> ComposerStore["composerDraftStore apps/web/src/composerDraftStore.ts"]
    SessionState["Session Derivation"] --> SessionLogic["session-logic.ts apps/web/src/session-logic.ts"]
    SidebarLifecycle["Sidebar Lifecycle"] --> SidebarLogic["Sidebar.logic.ts apps/web/src/components/Sidebar.logic.ts"]

    ChatViewComponent --> ComposerStore
    ChatViewComponent --> MessagesTimelineComponent
    ChatViewComponent --> SidebarLogic
    MessagesTimelineComponent --> SessionLogic
    SidebarLogic --> SessionLogic
```
*Figure 7: Bridge between high-level chat interface concepts and underlying source code modules.*

Sources: [apps/web/src/components/ChatView.tsx:1-50](), [apps/web/src/components/chat/MessagesTimeline.tsx:1-50](), [apps/web/src/composerDraftStore.ts:1-50](), [apps/web/src/session-logic.ts:1-50](), [apps/web/src/components/Sidebar.logic.ts:1-50]()

### Layer 2: State Data Flow Mapping

```mermaid
flowchart LR
    UserInput["UserInput"]
    DraftStore["composerDraftStore apps/web/src/composerDraftStore.ts"]
    ChatComposer["ChatComposer apps/web/src/components/chat/ChatComposer.tsx"]
    OptimisticMessage["applyOptimisticUserMessagesAction apps/web/src/components/chat/optimisticUserMessages.ts"]
    ServerEvents["ServerEvents"]
    OrchestrationState["OrchestrationReadModel apps/web/src/state/entities.ts"]
    TimelineDerivation["deriveTimelineEntries apps/web/src/session-logic.ts"]
    RenderedTimeline["MessagesTimeline apps/web/src/components/chat/MessagesTimeline.tsx"]

    UserInput --> ChatComposer
    ChatComposer --> DraftStore
    DraftStore --> OptimisticMessage
    OptimisticMessage --> RenderedTimeline
    ServerEvents --> OrchestrationState
    OrchestrationState --> TimelineDerivation
    TimelineDerivation --> RenderedTimeline
```
*Figure 8: End-to-end data flow from user keystrokes and server events to rendered timeline entries.*

Sources: [apps/web/src/components/ChatView.tsx:17-24](), [apps/web/src/composerDraftStore.ts:55-136](), [apps/web/src/session-logic.ts:125-170]()

---

## Summary

Section 3.1 detailed the chat interface and client state management of the T3Code frontend, covering the architectural composition of `ChatView` and `MessagesTimeline`, draft persistence via `composerDraftStore`, derivation and merging of session and work log state, optimistic dispatch reconciliation, and sidebar thread lifecycle management.

Sources: [apps/web/src/components/ChatView.tsx:1-147](), [apps/web/src/components/chat/MessagesTimeline.tsx:1-100](), [apps/web/src/components/chat/ChatComposer.tsx:1-156](), [apps/web/src/composerDraftStore.ts:55-136](), [apps/web/src/session-logic.ts:70-183]()

---

# Page: Diff & Code Review Interface

# Diff & Code Review Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/pull-requests/pullRequestFileFilters.ts](apps/mobile/src/features/pull-requests/pullRequestFileFilters.ts)
- [apps/server/src/checkpointing/CheckpointDiffQuery.ts](apps/server/src/checkpointing/CheckpointDiffQuery.ts)
- [apps/server/src/pullRequest/pullRequestChangeBreakdown.ts](apps/server/src/pullRequest/pullRequestChangeBreakdown.ts)
- [apps/web/src/clientPersistenceStorage.test.ts](apps/web/src/clientPersistenceStorage.test.ts)
- [apps/web/src/components/DiffPanel.browser.test.tsx](apps/web/src/components/DiffPanel.browser.test.tsx)
- [apps/web/src/components/DiffPanel.tsx](apps/web/src/components/DiffPanel.tsx)
- [apps/web/src/components/diffs/DiffFileTree.browser.test.tsx](apps/web/src/components/diffs/DiffFileTree.browser.test.tsx)
- [apps/web/src/components/diffs/DiffFileTree.tsx](apps/web/src/components/diffs/DiffFileTree.tsx)
- [apps/web/src/components/diffs/diffFileTree.logic.test.ts](apps/web/src/components/diffs/diffFileTree.logic.test.ts)
- [apps/web/src/components/diffs/diffFileTree.logic.ts](apps/web/src/components/diffs/diffFileTree.logic.ts)
- [apps/web/src/components/diffs/useCodeViewFileReveal.test.ts](apps/web/src/components/diffs/useCodeViewFileReveal.test.ts)
- [apps/web/src/components/diffs/useCodeViewFileReveal.ts](apps/web/src/components/diffs/useCodeViewFileReveal.ts)
- [apps/web/src/components/diffs/useHideTestFiles.ts](apps/web/src/components/diffs/useHideTestFiles.ts)
- [apps/web/src/components/files/AttachmentFilePreview.browser.test.tsx](apps/web/src/components/files/AttachmentFilePreview.browser.test.tsx)
- [apps/web/src/components/files/AttachmentFilePreview.tsx](apps/web/src/components/files/AttachmentFilePreview.tsx)
- [apps/web/src/components/files/BinaryViewer.tsx](apps/web/src/components/files/BinaryViewer.tsx)
- [apps/web/src/components/files/DelimitedTablePreview.tsx](apps/web/src/components/files/DelimitedTablePreview.tsx)
- [apps/web/src/components/files/DocumentPages.tsx](apps/web/src/components/files/DocumentPages.tsx)
- [apps/web/src/components/files/FileBrowserPanel.browser.test.tsx](apps/web/src/components/files/FileBrowserPanel.browser.test.tsx)
- [apps/web/src/components/files/FileBrowserPanel.tsx](apps/web/src/components/files/FileBrowserPanel.tsx)
- [apps/web/src/components/files/FilePreviewPanel.browser.test.tsx](apps/web/src/components/files/FilePreviewPanel.browser.test.tsx)
- [apps/web/src/components/files/FilePreviewPanel.test.ts](apps/web/src/components/files/FilePreviewPanel.test.ts)
- [apps/web/src/components/files/FilePreviewPanel.tsx](apps/web/src/components/files/FilePreviewPanel.tsx)
- [apps/web/src/components/files/LargeTextViewer.tsx](apps/web/src/components/files/LargeTextViewer.tsx)
- [apps/web/src/components/files/NotebookPreview.tsx](apps/web/src/components/files/NotebookPreview.tsx)
- [apps/web/src/components/files/PdfViewer.browser.test.tsx](apps/web/src/components/files/PdfViewer.browser.test.tsx)
- [apps/web/src/components/files/PdfViewer.tsx](apps/web/src/components/files/PdfViewer.tsx)
- [apps/web/src/components/files/ReadOnlySourcePreview.browser.test.tsx](apps/web/src/components/files/ReadOnlySourcePreview.browser.test.tsx)
- [apps/web/src/components/files/ReadOnlySourcePreview.tsx](apps/web/src/components/files/ReadOnlySourcePreview.tsx)
- [apps/web/src/components/files/VirtualTablePreview.tsx](apps/web/src/components/files/VirtualTablePreview.tsx)
- [apps/web/src/components/files/extendedDocumentPreview.ts](apps/web/src/components/files/extendedDocumentPreview.ts)
- [apps/web/src/components/files/fileCommentAnnotations.ts](apps/web/src/components/files/fileCommentAnnotations.ts)
- [apps/web/src/components/files/filePreviewMode.ts](apps/web/src/components/files/filePreviewMode.ts)
- [apps/web/src/components/files/fileTreeDragMention.test.ts](apps/web/src/components/files/fileTreeDragMention.test.ts)
- [apps/web/src/components/files/fileTreeDragMention.ts](apps/web/src/components/files/fileTreeDragMention.ts)
- [apps/web/src/components/files/fileTreeExpansion.ts](apps/web/src/components/files/fileTreeExpansion.ts)
- [apps/web/src/components/files/fileTreePathReconciliation.test.ts](apps/web/src/components/files/fileTreePathReconciliation.test.ts)
- [apps/web/src/components/files/fileTreePathReconciliation.ts](apps/web/src/components/files/fileTreePathReconciliation.ts)
- [apps/web/src/components/files/pdfLayout.test.ts](apps/web/src/components/files/pdfLayout.test.ts)
- [apps/web/src/components/files/pdfLayout.ts](apps/web/src/components/files/pdfLayout.ts)
- [apps/web/src/components/files/sourceSelection.ts](apps/web/src/components/files/sourceSelection.ts)
- [apps/web/src/components/media/AttachmentImage.browser.test.tsx](apps/web/src/components/media/AttachmentImage.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestChangeBreakdownStat.tsx](apps/web/src/components/pullRequest/PullRequestChangeBreakdownStat.tsx)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx](apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.ts)
- [apps/web/src/diffFileActions.test.ts](apps/web/src/diffFileActions.test.ts)
- [apps/web/src/diffFileActions.ts](apps/web/src/diffFileActions.ts)
- [apps/web/src/diffPanelStore.test.ts](apps/web/src/diffPanelStore.test.ts)
- [apps/web/src/diffPanelStore.ts](apps/web/src/diffPanelStore.ts)
- [apps/web/src/lib/openPullRequestLink.browser.test.tsx](apps/web/src/lib/openPullRequestLink.browser.test.tsx)
- [packages/contracts/src/checkpointDiff.ts](packages/contracts/src/checkpointDiff.ts)
- [packages/shared/src/changedFileKind.test.ts](packages/shared/src/changedFileKind.test.ts)
- [packages/shared/src/changedFileKind.ts](packages/shared/src/changedFileKind.ts)
- [packages/shared/src/terminalOutput.test.ts](packages/shared/src/terminalOutput.test.ts)
- [packages/shared/src/terminalOutput.ts](packages/shared/src/terminalOutput.ts)
- [scripts/scenarios/ods-time-cell-shows-its-value.e2e.ts](scripts/scenarios/ods-time-cell-shows-its-value.e2e.ts)
- [scripts/scenarios/odt-preview-expands-repeated-table-cells.e2e.ts](scripts/scenarios/odt-preview-expands-repeated-table-cells.e2e.ts)
- [scripts/scenarios/rtf-preview-keeps-named-text-characters.e2e.ts](scripts/scenarios/rtf-preview-keeps-named-text-characters.e2e.ts)

</details>



## Purpose and Scope

This module provides a comprehensive user interface for reviewing code diffs, browsing workspace files, and previewing diverse file formats (including PDFs, notebooks, office documents, and media assets) within T3Code. It centers around the `DiffPanel` React component [apps/web/src/components/DiffPanel.tsx:34-40](), which renders Git diffs on a per-turn or branch scope basis, and the `FilePreviewPanel` component [apps/web/src/components/files/FilePreviewPanel.tsx:143-164](), which handles deep file inspection. High-performance rendering is enabled by offloading parsing and syntax highlighting to a dedicated worker pool, combined with virtualized UI rendering for scaling to massive patch sets and large repositories.

Sources: [apps/web/src/components/DiffPanel.tsx:34-40](), [apps/web/src/components/files/FilePreviewPanel.tsx:143-164]()

---

## Component Architecture & Right Panel Surfaces

The Diff & Code Review Interface is hosted within the application's "Right Panel" system (`RightPanelTabs`), which multiplexes several UI surfaces in a tabbed layout [apps/web/src/components/DiffPanel.tsx:34-48](). These surfaces correspond to core workspace views:

| Surface Kind | Implementation | Purpose |
|--------------|----------------|---------|
| `diff` | `DiffPanel` | Reviewing Git diffs by AI turn, branch range, or working tree state [apps/web/src/components/DiffPanel.tsx:34-48]() |
| `file` | `FilePreviewPanel` | Viewing and editing individual workspace files, documents, and media [apps/web/src/components/files/FilePreviewPanel.tsx:143-164]() |
| `files` | `FileBrowserPanel` | Browsing the project file tree and managing file context [apps/web/src/components/files/FileBrowserPanel.tsx:149-160]() |

The underlying session and right panel stores track active surface states keyed by thread references, enabling smooth transitions and persistent view selection across user navigation [apps/web/src/components/DiffPanel.tsx:42-48]().

### DiffPanel Component Hierarchy

Title: "Diff Panel Component Architecture"
```mermaid
graph TB
    subgraph "RightPanel" ["RightPanelTabs"]
        Tabs["RightPanelTabs"]
        Shell["DiffPanelShell"]
    end

    subgraph "DiffRenderingCore" ["Diff Rendering Core"]
        DP["DiffPanel"]
        WP["DiffWorkerPoolProvider"]
        ACV["AnnotatableCodeView"]
        V["Virtualizer"]
    end

    Tabs --> Shell
    Shell --> DP
    DP --> WP
    WP --> ACV
    ACV --> V
```
Sources: [apps/web/src/components/DiffPanel.tsx:34-77]()

---

## Diff Rendering System

### Turn-Based Diffs & Working Tree/Branch Scopes
`DiffPanel` interacts with turn change diff summaries and checkpoint states to render changes introduced during AI turns or across working tree branch selections [apps/web/src/components/DiffPanel.tsx:34-40](). Users can scope diffs to automatic base references, specific target branches, or working tree mutations.

### Worker Pool Parsing and Syntax Highlighting
To prevent blocking the main UI thread during patch parsing and tokenization, diff rendering leverages worker pools:
- Heavy diff parsing and syntax highlighting tasks are offloaded to web workers via helper modules like `useReviewFilePatches` [apps/web/src/components/DiffPanel.tsx:113-114]().
- Tokenization uses `PREFERRED_HIGHLIGHTER` configured for the active appearance theme [apps/web/src/components/DiffPanel.tsx:52-61]().

### Virtualized Rendering
Using `@pierre/diffs/react` and `AnnotatableCodeView`, the interface renders only lines currently visible in the viewport, ensuring smooth scrolling and minimal memory overhead even when inspecting large pull requests [apps/web/src/components/DiffPanel.tsx:73-75]().

Sources: [apps/web/src/components/DiffPanel.tsx:34-77](), [apps/web/src/components/diffs/useReviewFilePatches.ts:1-60]()

---

## Markdown & Code Navigation Integration

### Natural Language to Code Entity Linking
The chat interface supports rich markdown file links and inline code references. Helper utilities resolve these references into exact files, line numbers, and column targets [apps/web/src/components/files/FilePreviewPanel.tsx:74-75]().

Key resolution functions:
- `resolveFilePreviewPath`: Resolves file path destinations and anchors into structured workspace metadata [apps/web/src/components/files/FilePreviewPanel.tsx:125-129]().
- `resolvePathLinkTarget`: Interprets inline code paths as file navigation targets [apps/web/src/components/files/FilePreviewPanel.tsx:75]().

Title: "Natural Language Space to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["NaturalLanguageSpace"]
        ML["MarkdownLink[src/main.ts:42]"]
        IC["InlineCode[`src/index.ts`]"]
    end

    subgraph "CodeEntitySpace" ["CodeEntitySpace"]
        RML["resolveFilePreviewPath"]
        RIC["resolvePathLinkTarget"]
        Target["FilePreviewPanel(File:src/index.ts)"]
    end

    ML --> RML
    IC --> RIC
    RML --> Target
    RIC --> Target
```
Sources: [apps/web/src/components/files/FilePreviewPanel.tsx:74-75](), [apps/web/src/components/files/FilePreviewPanel.tsx:125-129]()

Title: "Chat to Diff Navigation Flow"
```mermaid
sequenceDiagram
    participant User
    participant CM as ChatMarkdown
    participant RPS as RightPanelStore
    participant FPP as FilePreviewPanel
    participant ACV as AnnotatableCodeView

    User->>CM: "Clicks file link src/main.ts:42"
    CM->>CM: "resolveFilePreviewPath"
    CM->>RPS: "openFile(ref, src/main.ts:42)"
    RPS->>FPP: "Renders with revealLine=42"
    FPP->>ACV: "Highlights and scrolls to line"
```
Sources: [apps/web/src/components/files/FilePreviewPanel.tsx:143-164]()

---

## File Browser and Preview Panels

### FileBrowserPanel
`FileBrowserPanel` renders the project workspace directory tree using tree components from `@pierre/trees/react`, supporting path searching via `useProjectPathSearch`, directory expansion toggles, and context menus for copying paths or inserting mentions into the chat composer [apps/web/src/components/files/FileBrowserPanel.tsx:7-41]().

Title: "File Browser and Tree Reconciliation"
```mermaid
graph TB
    subgraph "CodeEntitySpace" ["CodeEntitySpace"]
        FBP["FileBrowserPanel"]
        UDE["useDirectoryEntries"]
        PPS["useProjectPathSearch"]
        FT["FileTree(@pierre/trees)"]
    end

    FBP --> UDE
    FBP --> PPS
    UDE --> FT
    PPS --> FT
```
Sources: [apps/web/src/components/files/FileBrowserPanel.tsx:7-41](), [apps/web/src/components/files/FileBrowserPanel.tsx:149-181]()

### FilePreviewPanel & Extended Document Previews
`FilePreviewPanel` displays individual file contents (source code, markdown, audio, video, images, PDFs, office documents, and notebooks) with virtualized code views, syntax highlighting, and integrated file-save coordination [apps/web/src/components/files/FilePreviewPanel.tsx:1-40](). It supports specialized preview modes through helper modules:
- **Markdown & MDX:** `isMarkdownPreviewFile` and `FileMarkdownPreview` [apps/web/src/components/files/FilePreviewPanel.tsx:99-125]().
- **PDFs:** `PdfViewer` integrating `pdfjs-dist` for canvas rendering, searchable text layers, and zoom controls [apps/web/src/components/files/PdfViewer.tsx:1-29]().
- **Office Documents & Notebooks:** Handled via `extendedDocumentPreview.ts`, supporting RTF, EPUB, and notebook formats [apps/web/src/components/files/extendedDocumentPreview.ts:1-12]().
- **Media & Binaries:** `MediaVideoPlayer`, `AudioPreview`, `PreviewImage`, and `BinaryViewer` [apps/web/src/components/files/FilePreviewPanel.tsx:91-96]().

Sources: [apps/web/src/components/files/FilePreviewPanel.tsx:1-140](), [apps/web/src/components/files/PdfViewer.tsx:1-29](), [apps/web/src/components/files/extendedDocumentPreview.ts:1-12]()

---

# Page: Git Integration UI

# Git Integration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/BranchToolbar.logic.test.ts](apps/web/src/components/BranchToolbar.logic.test.ts)
- [apps/web/src/components/BranchToolbar.logic.ts](apps/web/src/components/BranchToolbar.logic.ts)
- [apps/web/src/components/BranchToolbar.tsx](apps/web/src/components/BranchToolbar.tsx)
- [apps/web/src/components/BranchToolbarBranchSelector.tsx](apps/web/src/components/BranchToolbarBranchSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvModeSelector.tsx](apps/web/src/components/BranchToolbarEnvModeSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvironmentSelector.tsx](apps/web/src/components/BranchToolbarEnvironmentSelector.tsx)
- [apps/web/src/components/ComposerContextPermissions.tsx](apps/web/src/components/ComposerContextPermissions.tsx)
- [apps/web/src/components/DiffPanelShell.tsx](apps/web/src/components/DiffPanelShell.tsx)
- [apps/web/src/components/GitActionsControl.logic.test.ts](apps/web/src/components/GitActionsControl.logic.test.ts)
- [apps/web/src/components/GitActionsControl.logic.ts](apps/web/src/components/GitActionsControl.logic.ts)
- [apps/web/src/components/GitActionsControl.tsx](apps/web/src/components/GitActionsControl.tsx)
- [apps/web/src/components/ProjectScriptsControl.tsx](apps/web/src/components/ProjectScriptsControl.tsx)
- [apps/web/src/components/RightPanelSheet.browser.test.tsx](apps/web/src/components/RightPanelSheet.browser.test.tsx)
- [apps/web/src/components/RightPanelSheet.tsx](apps/web/src/components/RightPanelSheet.tsx)
- [apps/web/src/components/ThreadStatusIndicators.test.ts](apps/web/src/components/ThreadStatusIndicators.test.ts)
- [apps/web/src/components/ThreadStatusIndicators.tsx](apps/web/src/components/ThreadStatusIndicators.tsx)
- [apps/web/src/components/chat/CompactComposerControlsMenu.tsx](apps/web/src/components/chat/CompactComposerControlsMenu.tsx)
- [apps/web/src/components/chat/ComposerControl.tsx](apps/web/src/components/chat/ComposerControl.tsx)
- [apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx](apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx)
- [apps/web/src/components/chat/composerControlsOwnership.test.ts](apps/web/src/components/chat/composerControlsOwnership.test.ts)
- [apps/web/src/components/chat/composerControlsOwnership.ts](apps/web/src/components/chat/composerControlsOwnership.ts)
- [apps/web/src/components/chat/composerEventScope.ts](apps/web/src/components/chat/composerEventScope.ts)
- [apps/web/src/components/chat/runtimeModeConfig.ts](apps/web/src/components/chat/runtimeModeConfig.ts)
- [apps/web/src/components/ui/alert-dialog.tsx](apps/web/src/components/ui/alert-dialog.tsx)
- [apps/web/src/components/ui/command.tsx](apps/web/src/components/ui/command.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/components/ui/sheet.tsx](apps/web/src/components/ui/sheet.tsx)
- [apps/web/src/components/ui/skeleton.tsx](apps/web/src/components/ui/skeleton.tsx)
- [apps/web/src/components/ui/toast.tsx](apps/web/src/components/ui/toast.tsx)
- [apps/web/src/components/ui/toastHelpers.ts](apps/web/src/components/ui/toastHelpers.ts)
- [apps/web/src/rightPanelLayout.ts](apps/web/src/rightPanelLayout.ts)
- [packages/client-runtime/src/state/git.ts](packages/client-runtime/src/state/git.ts)
- [packages/client-runtime/src/state/gitActions.ts](packages/client-runtime/src/state/gitActions.ts)
- [packages/client-runtime/src/state/vcs.test.ts](packages/client-runtime/src/state/vcs.test.ts)
- [packages/client-runtime/src/state/vcs.ts](packages/client-runtime/src/state/vcs.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the client-side Git integration UI within the T3Code frontend application. It outlines the key React components that enable version control workflows—including branch management, worktree mode toggling via `BranchToolbar` [apps/web/src/components/BranchToolbar.tsx:77-104](), commit/push/pull request actions via `GitActionsControl` [apps/web/src/components/GitActionsControl.tsx:133-142](), and pull request review interfaces. It also describes how these UI components coordinate with backend version control status and commands through Effect RPC contracts.

Detailed technical information and implementation insights about each major sub-area are delegated to child pages:
- For branch selection, worktree mode toggling, and environment resolution, see [Branch Toolbar](#3.3.1).
- For quick actions, default branch protection, file selection, and stacked action workflows, see [Git Actions Control](#3.3.2).
- For PR list/detail panels, presentation logic, markdown editing, and PR link previews, see [Pull Request Review UI](#3.3.3).

Sources:
[apps/web/src/components/BranchToolbar.tsx:77-104](),
[apps/web/src/components/GitActionsControl.tsx:133-142]()

## Architecture Overview

The client-side Git Integration UI is structured as a modular set of React components that manage Git workflows and UI state, integrated deeply with backend services providing repository status, mutation commands, and pull request metadata.

### Key Client Components

- **BranchToolbar** (`apps/web/src/components/BranchToolbar.tsx`): Central UI coordinator for branch selection (`BranchToolbarBranchSelector`), environment mode toggling (`BranchToolbarEnvModeSelector`), and target environment resolution (`BranchToolbarEnvironmentSelector`) [apps/web/src/components/BranchToolbar.tsx:35-43]().
- **GitActionsControl** (`apps/web/src/components/GitActionsControl.tsx`): Presents quick Git actions and action menus dynamically built from current VCS status [apps/web/src/components/GitActionsControl.tsx:133-142](), [apps/web/src/components/GitActionsControl.logic.ts:109-113]().
- **Git Actions Logic** (`apps/web/src/components/GitActionsControl.logic.ts`): Pure functions (`resolveQuickAction`, `buildMenuItems`) evaluating repo state to determine available user operations [apps/web/src/components/GitActionsControl.logic.ts:109-176]().

### Architectural Diagram: Component Relationships

```mermaid
graph TB
    BranchToolbar["BranchToolbar"] --> BranchToolbarBranchSelector["BranchToolbarBranchSelector"]
    BranchToolbar --> BranchToolbarEnvModeSelector["BranchToolbarEnvModeSelector"]
    BranchToolbar --> BranchToolbarEnvironmentSelector["BranchToolbarEnvironmentSelector"]
    BranchToolbar --> BranchToolbarLogic["BranchToolbar.logic.ts"]
    GitActionsControl["GitActionsControl"] --> GitActionsControlLogic["GitActionsControl.logic.ts"]

    BranchToolbarBranchSelector --> vcsEnvironment["vcsEnvironment"]
    BranchToolbarBranchSelector --> threadEnvironment["threadEnvironment"]
    GitActionsControl --> useGitStackedAction["useGitStackedAction"]
    useGitStackedAction --> GitManager["GitManager"]
    vcsEnvironment --> GitManager
```
Sources:
[apps/web/src/components/BranchToolbar.tsx:35-43](),
[apps/web/src/components/GitActionsControl.tsx:89-94](),
[apps/web/src/components/GitActionsControl.logic.ts:109-176]()

## State Integration Pattern

The Git Integration UI interacts with backend VCS services via Effect RPC commands exposed as stateful hooks and command wrappers:

| Purpose | Client Hook / Command | Backend Service Interaction |
|---|---|---|
| Obtain VCS status | `vcsEnvironment.refreshStatus` | `GitManager` provides `vcs.status` |
| Execute branch switch | `vcsEnvironment.switchRef` | `GitManager` switches checkout / updates worktree |
| Create new branch | `vcsEnvironment.createRef` | Backend creates branch or secondary worktree |
| Update thread metadata | `threadEnvironment.updateMetadata` | Sync thread state with checkout refs |
| Run stacked Git actions | `useGitStackedAction` | `GitManager` executes multi-step workflows (`commit`, `push`, `create_pr`) |
| Pull latest from remote | `useVcsPullAction` | Backend performs `git pull` |

### Sequence Diagram: Status Refresh & Action Resolution

```mermaid
sequenceDiagram
    participant UI as "GitActionsControl.tsx"
    participant Logic as "GitActionsControl.logic.ts"
    participant RPC as "vcsEnvironment"
    participant Backend as "GitManager"

    UI->>RPC: "vcsEnvironment.refreshStatus()"
    RPC->>Backend: "VcsStatusInput RPC"
    Backend-->>RPC: "VcsStatusResult"
    RPC-->>UI: "Update client VCS state"
    UI->>Logic: "resolveQuickAction(gitStatus, isBusy)"
    Logic-->>UI: "GitQuickAction result"
```
Sources:
[apps/web/src/components/GitActionsControl.tsx:92-94](),
[apps/web/src/components/GitActionsControl.logic.ts:109-176]()

## Component Overview and Child Links

### Branch Toolbar
The `BranchToolbar` manages branch and worktree context per thread, utilizing pure helper functions in `BranchToolbar.logic.ts` to resolve effective environment modes (`EnvMode`) and target checkouts.
- For branch selection, worktree mode toggling, environment mode resolution, and checkout workflows, see [Branch Toolbar](#3.3.1).

Sources:
[apps/web/src/components/BranchToolbar.tsx:77-104](),
[apps/web/src/components/BranchToolbar.logic.ts:28-30]()

### Git Actions Control
`GitActionsControl` drives commit, push, and PR flows with action resolution logic residing in `GitActionsControl.logic.ts`.
- For quick actions, menu item builders, default branch protection, file selection, stacked action workflows, progress events, and toasts, see [Git Actions Control](#3.3.2).

Sources:
[apps/web/src/components/GitActionsControl.tsx:133-142](),
[apps/web/src/components/GitActionsControl.logic.ts:109-176]()

### Pull Request Review UI
The pull request interface bridges frontend review widgets to backend services like `PullRequestService`. Dialogs handle binding external or repo-scoped pull requests.
- For pull request list/detail panels, presentation logic, markdown editor, and link previews, see [Pull Request Review UI](#3.3.3).

Sources:
[apps/web/src/components/ThreadStatusIndicators.tsx:85-118]()

## State Management and Action Resolution

### Optimistic Updates & Workflows
Branch switching and Git actions use React transitions, state optimizers, and atom command hooks (`useAtomCommand`) to maintain high UI responsiveness during asynchronous server operations.

### Progress and Toasts
Long-running Git operations emit lifecycle events mapped to `GitActionProgressPhase` literals (`branch`, `commit`, `push`, `pr`), rendered as real-time feedback through `toastManager` [apps/web/src/components/ui/toast.tsx:105](). The `resolveGitActionProgressPresentation` function in `GitActionsControl.logic.ts` determines how these progress events are displayed, handling pull operations and providing startup feedback labels [apps/web/src/components/GitActionsControl.logic.ts:62-92]().

Sources:
[apps/web/src/components/ui/toast.tsx:105](),
[apps/web/src/components/GitActionsControl.logic.ts:62-92]()

---

# See Also

- [Branch Toolbar](#3.3.1)
- [Git Actions Control](#3.3.2)
- [Pull Request Review UI](#3.3.3)

---

# Page: Branch Toolbar

# Branch Toolbar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/BranchToolbar.logic.test.ts](apps/web/src/components/BranchToolbar.logic.test.ts)
- [apps/web/src/components/BranchToolbar.logic.ts](apps/web/src/components/BranchToolbar.logic.ts)
- [apps/web/src/components/BranchToolbar.tsx](apps/web/src/components/BranchToolbar.tsx)
- [apps/web/src/components/BranchToolbarBranchSelector.tsx](apps/web/src/components/BranchToolbarBranchSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvModeSelector.tsx](apps/web/src/components/BranchToolbarEnvModeSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvironmentSelector.tsx](apps/web/src/components/BranchToolbarEnvironmentSelector.tsx)
- [apps/web/src/components/ComposerContextPermissions.tsx](apps/web/src/components/ComposerContextPermissions.tsx)
- [apps/web/src/components/ThreadStatusIndicators.test.ts](apps/web/src/components/ThreadStatusIndicators.test.ts)
- [apps/web/src/components/ThreadStatusIndicators.tsx](apps/web/src/components/ThreadStatusIndicators.tsx)
- [apps/web/src/components/chat/CompactComposerControlsMenu.tsx](apps/web/src/components/chat/CompactComposerControlsMenu.tsx)
- [apps/web/src/components/chat/ComposerControl.tsx](apps/web/src/components/chat/ComposerControl.tsx)
- [apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx](apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx)
- [apps/web/src/components/chat/composerControlsOwnership.test.ts](apps/web/src/components/chat/composerControlsOwnership.test.ts)
- [apps/web/src/components/chat/composerControlsOwnership.ts](apps/web/src/components/chat/composerControlsOwnership.ts)
- [apps/web/src/components/chat/composerEventScope.ts](apps/web/src/components/chat/composerEventScope.ts)
- [apps/web/src/components/chat/runtimeModeConfig.ts](apps/web/src/components/chat/runtimeModeConfig.ts)

</details>



## Purpose and Scope

The Branch Toolbar is a React component within the T3Code frontend that provides a comprehensive Git branch and environment mode selection interface for individual chat threads `[apps/web/src/components/BranchToolbar.tsx:72-112]()`. It integrates deeply with Git workflows and environment management, allowing users to:

- Select or create Git branches for a thread `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-120]()`.
- Toggle between primary checkout mode (`local`) and isolated Git worktree mode (`worktree`) `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`.
- Resolve environment mode based on thread and draft context `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`.
- Manage previous worktree hopping to rapidly switch between most recently used worktrees `[apps/web/src/components/BranchToolbar.logic.ts:121-152]()`.
- Visualize pull request status indicators and support PR checkout `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]()`.
- Coordinate with the session lifecycle to maintain environment consistency `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-144]()`.

This toolbar is used in the chat UI to control on which branch and environment an AI-assisted coding thread is operating, supporting both server-thread contexts and local draft threads before persistence `[apps/web/src/components/BranchToolbar.tsx:77-104]()`.

For related concepts and details about Git operations and workflows, see page 3.3.2 (Git Actions Control), and for checkpoint/version management, see 5.4.2 (Checkpoint System).

Sources: `[apps/web/src/components/BranchToolbar.tsx:72-112]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-120]`, `[apps/web/src/components/BranchToolbar.logic.ts:121-172]`, `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]`

---

## Environment Modes

The Branch Toolbar handles two core environment modes that dictate how and where thread-related Git operations execute `[apps/web/src/components/BranchToolbar.logic.ts:28-30]()`:

| Mode      | Description                       | Behavior                                                                                                   |
|-----------|---------------------------------|------------------------------------------------------------------------------------------------------------|
| `local`   | Work in the main repository worktree     | The thread operates directly on the checked-out branch in the primary worktree of the project.            |
| `worktree`| Work in an isolated Git worktree | The thread uses a separate isolated Git worktree, usually created at `.t3/worktrees/<branch>`, isolating changes. |

The modes are selectable via the `BranchToolbarEnvModeSelector` component `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`, and on compact layouts, they adapt to the available width. The mode is inferred based on thread and draft state but can be overridden explicitly.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserSelection["User selects local or worktree mode"]
        ModeLocking["Lock mode based on thread state"]
    end

    subgraph "Code_Entity_Space"
        EnvModeSchema["EnvMode"]
        ResolveEffective["resolveEffectiveEnvMode"]
        ResolveAfterChange["resolveDraftEnvModeAfterBranchChange"]
    end

    UserSelection --> EnvModeSchema
    ModeLocking --> ResolveEffective
    ModeLocking --> ResolveAfterChange

    EnvModeSchema --- "[apps/web/src/components/BranchToolbar.logic.ts:28-30]"
    ResolveEffective --- "[apps/web/src/components/BranchToolbar.logic.ts:158-172]"
    ResolveAfterChange --- "[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]"
```
Sources: `[apps/web/src/components/BranchToolbar.logic.ts:28-30]`, `[apps/web/src/components/BranchToolbar.logic.ts:158-172]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

- `EnvMode` is defined using Effect `Schema.Literals(["local", "worktree"])` `[apps/web/src/components/BranchToolbar.logic.ts:28-30]()`.
- `resolveEffectiveEnvMode` returns the effective environment mode based on whether the thread has a worktree path, server thread status, or draft preference `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`.
- `resolveDraftEnvModeAfterBranchChange` determines if switching branches causes the environment mode to shift `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:28-172]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

---

## Component Architecture

The Branch Toolbar component composes several subcomponents for rendering and complex user interactions:

```mermaid
graph LR
    BranchToolbar["BranchToolbar"]
    EnvModeSelector["BranchToolbarEnvModeSelector"]
    EnvSelector["BranchToolbarEnvironmentSelector"]
    BranchSelector["BranchToolbarBranchSelector"]

    BranchToolbar --> EnvModeSelector
    BranchToolbar --> EnvSelector
    BranchToolbar --> BranchSelector

    BranchSelector --> StopSession["threadEnvironment.stopSession"]
    BranchSelector --> UpdateMeta["threadEnvironment.updateMetadata"]
    BranchSelector --> SwitchRefCmd["vcsEnvironment.switchRef"]
    BranchSelector --> CreateRefMutation["vcsEnvironment.createRef"]
```
Sources: `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-144]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`

- `BranchToolbar` orchestrates global state and passes props to child selectors `[apps/web/src/components/BranchToolbar.tsx:77-104]()`.
- `BranchToolbarEnvModeSelector` manages environment mode switching with options like `local`, `worktree`, and previous worktrees `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`.
- `BranchToolbarEnvironmentSelector` allows switching between different runtime environments or auto-balancing `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]()`.
- `BranchToolbarBranchSelector` handles the branch dropdown, pagination, deduplication, and branch checkout mutations `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-144]()`.
- Event scoping for popups is managed by `useComposerMenuProps` `[apps/web/src/components/chat/composerEventScope.ts:13-32]()`.

Sources: `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-144]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`, `[apps/web/src/components/chat/composerEventScope.ts:13-32]`

---

## State Resolution Logic

### Effective Environment Mode

Determining the effective environment mode to display involves considering whether the thread exists on the server or as a draft, and whether there is an associated worktree path `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`. Implemented via `resolveEffectiveEnvMode`, this function guarantees consistent state projection between local drafts and persisted server threads.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:158-172]`

---

### Branch Display Value

The current branch name displayed depends on environment and worktree state:

| Mode          | Presence of Worktree Path | Branch Displayed                                   |
|---------------|---------------------------|--------------------------------------------------|
| `worktree`    | No worktree yet           | `activeThreadBranch` or fallback `currentGitBranch` (chosen base branch) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |
| `worktree`    | Worktree exists           | `currentGitBranch` or fallback `activeThreadBranch` (actual checkout) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |
| `local`       | N/A                       | `currentGitBranch` or fallback `activeThreadBranch` (actual checkout) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:189-198]`

---

### Draft Environment Mode After Branch Change

When a user selects a new branch, the draft environment mode updates accordingly via `resolveDraftEnvModeAfterBranchChange` `[apps/web/src/components/BranchToolbar.logic.ts:174-187]()`:
- Selecting a ref attached to an existing worktree switches the mode to `worktree`.
- Returning to the main repo checkout from an isolated worktree resets mode to `local`.
- Selecting a base ref before worktree creation preserves `worktree` mode.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:174-187]`

---

### Previous Worktree Hopping

The toolbar supports jumping back to the most recently active worktree via `resolvePreviousWorktreeSeed` `[apps/web/src/components/BranchToolbar.logic.ts:121-152]()` and rendered using `PreviousWorktreeItemContent` `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:174-178]()`.

- Scans non-archived threads with a distinct `worktreePath` `[apps/web/src/components/BranchToolbar.logic.ts:129-136]()`.
- Compares `updatedAt` timestamps `[apps/web/src/components/BranchToolbar.logic.ts:137-147]()`.
- Renders `Previous worktree (branch-name)` in the environment mode select list `[apps/web/src/components/BranchToolbar.logic.ts:154-156]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:121-156]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

---

## Branch Selection and Deduplication

### Branch List, Deduplication & Selection

Branches are fetched via paginated queries and filtered to hide redundant remote refs `[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ViewBranches["View paginated branch list"]
        Deduplicate["Deduplicate shadowed remote refs"]
        SelectBranch["Select target ref for checkout"]
    end

    subgraph "Code_Entity_Space"
        QueryBranches["usePaginatedBranches"]
        DedupeFn["dedupeRemoteBranchesWithLocalMatches"]
        SwitchRefCmd["vcsEnvironment.switchRef"]
        CreateRefCmd["vcsEnvironment.createRef"]
    end

    ViewBranches --> QueryBranches
    QueryBranches --> Deduplicate --> DedupeFn
    SelectBranch --> SwitchRefCmd
    SelectBranch --> CreateRefCmd

    QueryBranches --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]"
    DedupeFn --- "[apps/web/src/components/BranchToolbar.logic.ts:14-14]"
    SwitchRefCmd --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-134]"
    CreateRefCmd --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:141-143]"
```
Sources: `[apps/web/src/components/BranchToolbar.logic.ts:14-14]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-143]`

- `dedupeRemoteBranchesWithLocalMatches` eliminates remote options that match local branch names `[apps/web/src/components/BranchToolbar.logic.ts:14-14]()`.
- Branch checkout is dispatched via `vcsEnvironment.switchRef` atomic command `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-134]()`.
- New branch creation is handled by `vcsEnvironment.createRef` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:141-143]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:14-14]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-143]`

---

### Pull Requests Integration

The branch selector supports parsing and checking out pull requests `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-68]()`.
- `parsePullRequestReference` extracts PR numbers or branch identifiers from inputs `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-45]()`.
- PR badges and status indicators are rendered using `prStatusIndicator` and `resolveThreadPullRequestBadge` `[apps/web/src/components/ThreadStatusIndicators.tsx:26-31]()`.
- Requests to checkout trigger `onCheckoutPullRequestRequest` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:94-94]()`.

Sources: `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-94]`, `[apps/web/src/components/ThreadStatusIndicators.tsx:26-31]`

---

## Session Lifecycle Integration

The Branch Toolbar coordinates with the backend session lifecycle to ensure environment consistency:
- Branch switches check for active sessions and stop them via `threadEnvironment.stopSession` before modifying paths `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-124]()`.
- Server thread metadata updates are committed using `threadEnvironment.updateMetadata` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:125-128]()`.
- Draft threads update local state via `useComposerDraftStore` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:147-151]()`.

Sources: `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-151]`

---

# Summary

The Branch Toolbar acts as the primary Git integration and context-control UI for T3Code chats. By bridging local draft states, persisted server threads, workspace mode toggles, and branch selection workflows, it provides a consistent, robust interface for managing isolated environment execution.

Sources:
- `[apps/web/src/components/BranchToolbar.tsx:72-112]`
- `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-176]`
- `[apps/web/src/components/BranchToolbar.logic.ts:28-198]`
- `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`
- `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`
- `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`
- `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]`

---

# Page: Git Actions Control

# Git Actions Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/DiffPanelShell.tsx](apps/web/src/components/DiffPanelShell.tsx)
- [apps/web/src/components/GitActionsControl.logic.test.ts](apps/web/src/components/GitActionsControl.logic.test.ts)
- [apps/web/src/components/GitActionsControl.logic.ts](apps/web/src/components/GitActionsControl.logic.ts)
- [apps/web/src/components/GitActionsControl.tsx](apps/web/src/components/GitActionsControl.tsx)
- [apps/web/src/components/ProjectScriptsControl.tsx](apps/web/src/components/ProjectScriptsControl.tsx)
- [apps/web/src/components/RightPanelSheet.browser.test.tsx](apps/web/src/components/RightPanelSheet.browser.test.tsx)
- [apps/web/src/components/RightPanelSheet.tsx](apps/web/src/components/RightPanelSheet.tsx)
- [apps/web/src/components/ui/alert-dialog.tsx](apps/web/src/components/ui/alert-dialog.tsx)
- [apps/web/src/components/ui/command.tsx](apps/web/src/components/ui/command.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/components/ui/sheet.tsx](apps/web/src/components/ui/sheet.tsx)
- [apps/web/src/components/ui/skeleton.tsx](apps/web/src/components/ui/skeleton.tsx)
- [apps/web/src/components/ui/toast.tsx](apps/web/src/components/ui/toast.tsx)
- [apps/web/src/components/ui/toastHelpers.ts](apps/web/src/components/ui/toastHelpers.ts)
- [apps/web/src/rightPanelLayout.ts](apps/web/src/rightPanelLayout.ts)
- [packages/client-runtime/src/state/git.ts](packages/client-runtime/src/state/git.ts)
- [packages/client-runtime/src/state/gitActions.ts](packages/client-runtime/src/state/gitActions.ts)
- [packages/client-runtime/src/state/vcs.test.ts](packages/client-runtime/src/state/vcs.test.ts)
- [packages/client-runtime/src/state/vcs.ts](packages/client-runtime/src/state/vcs.ts)

</details>



## Purpose and Scope

The `GitActionsControl` component facilitates advanced Git operations directly within the application's header interface, offering intelligent quick actions (`resolveQuickAction`), contextual menus (`buildMenuItems`), and workflows encompassing file selection, default branch protection, and stacked Git operations (`useGitStackedAction`) with progress and toast notifications [apps/web/src/components/GitActionsControl.tsx:1-129]().

Sources: [apps/web/src/components/GitActionsControl.tsx:1-129]()

---

## Component Architecture & Data Flow

`GitActionsControl` is a composite React component melding UI controls, internal state, and custom hooks interfacing with backend VCS services [apps/web/src/components/GitActionsControl.tsx:83-100](). 

The mapping between natural language requirements and concrete code entities across the frontend component space, logic layers, and backend contracts is illustrated below.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["QuickActionResolver"]
        NL2["MenuBuilder"]
        NL3["ActionExecutor"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["resolveQuickAction apps/web/src/components/GitActionsControl.logic.ts"]
        CE2["buildMenuItems apps/web/src/components/GitActionsControl.logic.ts"]
        CE3["useGitStackedAction apps/web/src/state/sourceControlActions.ts"]
    end
    
    subgraph "BackendContractSpace"
        BC1["client.vcs.onStatus"]
        BC2["client.git.runStackedAction"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> BC2
```

Sources: [apps/web/src/components/GitActionsControl.tsx:83-100](), [apps/web/src/components/GitActionsControl.logic.ts:64-113]()

---

## Quick Action Resolution

The quick action button dynamically adjusts its label, icon, and enabled state based on the current `VcsStatusResult` and running operations via `resolveQuickAction` [apps/web/src/components/GitActionsControl.logic.ts:158-224]().

### Decision Matrix

| Repository State | Selected Quick Action | Code Symbol / Action Kind |
|------------------|-----------------------|---------------------------|
| Dirty working tree, no open PR | Commit, push & PR | `commit_push_pr` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Dirty working tree, open PR exists | Commit & push | `commit_push` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean, ahead of remote, no open PR | Push & create PR | `create_pr` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean, ahead, open PR present | Push | `push` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean but behind remote branch | Pull | `run_pull` [apps/web/src/components/GitActionsControl.logic.ts:32-38]() |

Sources: [apps/web/src/components/GitActionsControl.logic.ts:158-224]()

---

## Menu Actions and Terminology

Dropdown menu items are generated using `buildMenuItems`, incorporating change request terminology resolved by `changeRequestTerminologyFor` [apps/web/src/components/GitActionsControl.logic.ts:108-115]().

### Menu Item Definition

```mermaid
graph TD
    StatusInput["VcsStatusResult"] --> BuildMenu["buildMenuItems apps/web/src/components/GitActionsControl.logic.ts"]
    BuildMenu --> Terminology["changeRequestTerminologyFor"]
    Terminology --> Items["GitActionMenuItem[]"]
    Items --> Commit["CommitItem"]
    Items --> Push["PushItem"]
    Items --> PR["CreatePRItem"]
```

Sources: [apps/web/src/components/GitActionsControl.logic.ts:108-115](), [apps/web/src/components/GitActionsControl.logic.ts:116-175]()

---

## Commit Workflow and File Selection

Initiating a commit opens a dialog where changed files can be filtered via `filePaths` in stacked actions [apps/web/src/components/GitActionsControl.tsx:1-129](). The selection of files for tracking and inclusion is processed safely against server contracts [apps/web/src/components/GitActionsControl.tsx:144-151]().

Sources: [apps/web/src/components/GitActionsControl.tsx:1-151]()

---

## Stacked Action Execution and Progress Feedback

Long-running actions stream update events [apps/web/src/components/GitActionsControl.tsx:88-94](). Progress is presented to the user via toasts managed by `toastManager` [apps/web/src/components/ui/toast.tsx:105]() and `resolveGitActionProgressPresentation` [apps/web/src/components/GitActionsControl.logic.ts:61-91](). The `formatGitActionElapsed` function [apps/web/src/components/GitActionsControl.logic.ts:93-106]() formats elapsed durations for progress displays.

```mermaid
graph TD
    subgraph "UIComponentLayer"
        GAC["GitActionsControl apps/web/src/components/GitActionsControl.tsx"]
    end
    subgraph "ActionHookLayer"
        UGA["useGitStackedAction apps/web/src/state/sourceControlActions.ts"]
    end
    subgraph "PresentationLogicLayer"
        GAP["resolveGitActionProgressPresentation apps/web/src/components/GitActionsControl.logic.ts"]
        FGE["formatGitActionElapsed apps/web/src/components/GitActionsControl.logic.ts"]
    end
    subgraph "NotificationLayer"
        TM["toastManager apps/web/src/components/ui/toast.tsx"]
    end
    GAC --> UGA
    UGA --> GAP
    GAC --> FGE
    GAP --> TM
    FGE --> TM
```

Sources: [apps/web/src/components/GitActionsControl.tsx:88-94](), [apps/web/src/components/GitActionsControl.logic.ts:61-106](), [apps/web/src/components/ui/toast.tsx:105]()

---

## Default Branch Protection

Protected branch behavior is governed by `requiresDefaultBranchConfirmation` and `resolveDefaultBranchActionDialogCopy` [apps/web/src/components/GitActionsControl.tsx:54-56](). These utilities determine if confirmation prompts are required before mutating default branches.

Sources: [apps/web/src/components/GitActionsControl.tsx:54-56](), [apps/web/src/components/GitActionsControl.logic.ts:17-20]()

---

## Service Contracts

Type safety across VCS boundaries is enforced using shared schemas and type definitions imported directly from contracts [apps/web/src/components/GitActionsControl.tsx:3-21]().

Sources: [apps/web/src/components/GitActionsControl.tsx:3-21]()

---

# Page: Pull Request Review UI

# Pull Request Review UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/pull-requests/pullRequestList.test.ts](apps/mobile/src/features/pull-requests/pullRequestList.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestList.ts](apps/mobile/src/features/pull-requests/pullRequestList.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestList.ts](apps/mobile/src/features/pull-requests/usePullRequestList.ts)
- [apps/mobile/src/features/threads/useLinkedPullRequestActions.ts](apps/mobile/src/features/threads/useLinkedPullRequestActions.ts)
- [apps/mobile/src/state/pull-requests.ts](apps/mobile/src/state/pull-requests.ts)
- [apps/web/src/components/RelativeTime.tsx](apps/web/src/components/RelativeTime.tsx)
- [apps/web/src/components/chat/ThreadDetailsControl.tsx](apps/web/src/components/chat/ThreadDetailsControl.tsx)
- [apps/web/src/components/chat/ThreadDetailsPanel.browser.test.tsx](apps/web/src/components/chat/ThreadDetailsPanel.browser.test.tsx)
- [apps/web/src/components/chat/ThreadDetailsPrRow.browser.test.tsx](apps/web/src/components/chat/ThreadDetailsPrRow.browser.test.tsx)
- [apps/web/src/components/chat/ThreadDetailsPrRow.tsx](apps/web/src/components/chat/ThreadDetailsPrRow.tsx)
- [apps/web/src/components/chat/threadDetailsPanelStyles.ts](apps/web/src/components/chat/threadDetailsPanelStyles.ts)
- [apps/web/src/components/pullRequest/PullRequestChecksPopover.tsx](apps/web/src/components/pullRequest/PullRequestChecksPopover.tsx)
- [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx](apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx)
- [apps/web/src/components/pullRequest/PullRequestGhosts.tsx](apps/web/src/components/pullRequest/PullRequestGhosts.tsx)
- [apps/web/src/components/pullRequest/PullRequestLabelPicker.tsx](apps/web/src/components/pullRequest/PullRequestLabelPicker.tsx)
- [apps/web/src/components/pullRequest/PullRequestListGroups.tsx](apps/web/src/components/pullRequest/PullRequestListGroups.tsx)
- [apps/web/src/components/pullRequest/PullRequestListRow.tsx](apps/web/src/components/pullRequest/PullRequestListRow.tsx)
- [apps/web/src/components/pullRequest/PullRequestReviewerPicker.tsx](apps/web/src/components/pullRequest/PullRequestReviewerPicker.tsx)
- [apps/web/src/components/pullRequest/PullRequestRow.tsx](apps/web/src/components/pullRequest/PullRequestRow.tsx)
- [apps/web/src/components/pullRequest/PullRequestSpeedActions.tsx](apps/web/src/components/pullRequest/PullRequestSpeedActions.tsx)
- [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx](apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestTimelineTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestTimelineTab.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx](apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestTitleEditor.tsx](apps/web/src/components/pullRequest/PullRequestTitleEditor.tsx)
- [apps/web/src/components/pullRequest/PullRequestsPage.tsx](apps/web/src/components/pullRequest/PullRequestsPage.tsx)
- [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx](apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx)
- [apps/web/src/components/pullRequest/pullRequestDetail.logic.test.ts](apps/web/src/components/pullRequest/pullRequestDetail.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts](apps/web/src/components/pullRequest/pullRequestDetail.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestList.logic.test.ts](apps/web/src/components/pullRequest/pullRequestList.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestList.logic.ts](apps/web/src/components/pullRequest/pullRequestList.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestListGroups.logic.ts](apps/web/src/components/pullRequest/pullRequestListGroups.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestListPreferences.ts](apps/web/src/components/pullRequest/pullRequestListPreferences.ts)
- [apps/web/src/components/pullRequest/pullRequestPresentation.tsx](apps/web/src/components/pullRequest/pullRequestPresentation.tsx)
- [apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.test.ts](apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.ts](apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestProjectFilter.logic.test.ts](apps/web/src/components/pullRequest/pullRequestProjectFilter.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestsRouteSearch.test.ts](apps/web/src/components/pullRequest/pullRequestsRouteSearch.test.ts)
- [apps/web/src/components/pullRequest/usePullRequestActions.browser.test.tsx](apps/web/src/components/pullRequest/usePullRequestActions.browser.test.tsx)
- [apps/web/src/components/pullRequest/usePullRequestActions.ts](apps/web/src/components/pullRequest/usePullRequestActions.ts)
- [apps/web/src/components/pullRequest/usePullRequestDetail.ts](apps/web/src/components/pullRequest/usePullRequestDetail.ts)
- [apps/web/src/components/pullRequest/usePullRequestListView.ts](apps/web/src/components/pullRequest/usePullRequestListView.ts)
- [apps/web/src/components/ui/button.tsx](apps/web/src/components/ui/button.tsx)
- [apps/web/src/components/ui/middle-truncate.browser.test.tsx](apps/web/src/components/ui/middle-truncate.browser.test.tsx)
- [apps/web/src/components/ui/middle-truncate.tsx](apps/web/src/components/ui/middle-truncate.tsx)
- [apps/web/src/routes/_chat.pull-requests.tsx](apps/web/src/routes/_chat.pull-requests.tsx)
- [apps/web/src/state/pullRequests.test.ts](apps/web/src/state/pullRequests.test.ts)
- [apps/web/src/state/pullRequests.ts](apps/web/src/state/pullRequests.ts)
- [packages/client-runtime/src/pullRequestProjectFilter.ts](packages/client-runtime/src/pullRequestProjectFilter.ts)
- [packages/client-runtime/src/threadPullRequestCompatibility.test.ts](packages/client-runtime/src/threadPullRequestCompatibility.test.ts)
- [packages/client-runtime/src/threadPullRequestCompatibility.ts](packages/client-runtime/src/threadPullRequestCompatibility.ts)

</details>



This page provides a comprehensive technical overview of the Pull Request (PR) Review User Interface (UI) within the T3Code system. It details how the pull request list and detail panels are implemented, the routing of PR-related pages, the presentation logic of the UI components, the markdown editor for PR content, PR link previews, and how these components bind to backend pull request services. This UI enables users to browse, review, comment, and interact with pull requests directly inside the T3Code client (`apps/web`), tightly coupled with backend VCS services.

---

## 1. Purpose and Scope

The Pull Request Review UI surfaces git pull request data and actions within the T3Code frontend application. Its core subsystems include:

- **PR List Panel & Filtering:** A filterable list of pull requests fetched across multiple git hosts (`apps/web/src/routes/_chat.pull-requests.tsx`, `apps/web/src/components/pullRequest/pullRequestList.logic.ts`) [apps/web/src/routes/_chat.pull-requests.tsx:30-79]().
- **PR Detail Panel & Tabs:** Comprehensive views (`PullRequestDetailPanel.tsx`) hosting summary, timeline, and code review tabs (`PullRequestSummaryTab.tsx`, `PullRequestTimelineTab.tsx`) [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105](), [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104]().
- **Thread Link Panels:** Contextual linkage between active agent threads and relevant pull requests (`ThreadPullRequestsPanel.tsx`, `ThreadDetailsPrRow.tsx`) [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134](), [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179]().
- **Presentation Logic:** UI mappers representing PR states, merge statuses, check states, review decisions, and labels (`pullRequestPresentation.tsx`) [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]().
- **Link Previews & Navigation:** Autolinks and link handlers bridging change request URLs to local project environments.
- **Backend Binding:** Reactive data synchronization via Effect-based RPC and atom state management tied to backend pull request environments (`apps/web/src/state/pullRequests.ts`).

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222` ()

---

## 2. Pull Request UI Components and Panels

### 2.1 Pull Request List Panel

The PR list is implemented via the TanStack Router route component `apps/web/src/routes/_chat.pull-requests.tsx` alongside supporting list logic and row definitions (`apps/web/src/components/pullRequest/PullRequestsPage.tsx`, `apps/web/src/components/pullRequest/pullRequestList.logic.ts`) [apps/web/src/routes/_chat.pull-requests.tsx:30-79](), [apps/web/src/components/pullRequest/pullRequestList.logic.ts:1-194]().

- **`PullRequestRow` (`apps/web/src/components/pullRequest/PullRequestRow.tsx`):** Renders individual PR entries with state glyphs, issue numbers, titles, labels, checks popovers, and author information. It includes virtualized list rendering optimizations using legend lists and CSS `content-visibility`.
- **Filtering & Faceting:** The list layer groups pull requests by involvement (authored, review-requested, others), filters by search queries (`q`, `author`, `labels`, `checks`, `review`, `state`), and evaluates multi-environment query targets [apps/web/src/routes/_chat.pull-requests.tsx:30-79](), [apps/web/src/components/pullRequest/pullRequestList.logic.ts:80-126]().

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/pullRequestList.logic.ts:80-126` ()

### 2.2 Pull Request Detail Panel & Code Review Tab

The detail panel (`apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx`) presents metadata, tabs, and interactive tools for a selected pull request [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167]().

- **Multi-Tab Layout:** Switches between the Summary tab (`PullRequestSummaryTab.tsx`) [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104](), Timeline tab (`PullRequestTimelineTab.tsx`) [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87](), and Code review tabs.
- **Markdown Editing:** `PullRequestMarkdownEditor` supports inline editing of description bodies and review comments with preview toggles [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:94-100]() and task lists [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:90-91]().
- **Thread Link Integration:** `ThreadPullRequestsPanel.tsx` and `ThreadDetailsPrRow.tsx` embed PR summaries directly into chat thread sidebars, allowing quick drag-and-drop actions (`COMPOSER_PULL_REQUEST_DRAG_TYPE`) and action runners (`usePullRequestActionRunner`) [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134](), [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179]().

Sources:
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179` ()

---

## 3. Presentation Logic and UI Primitives

### 3.1 Status and State Presentation

State mappers convert raw backend enums into semantic UI presentation elements (`apps/web/src/components/pullRequest/pullRequestPresentation.tsx`) [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]():
- **`resolvePullRequestState`:** Resolves open, draft, merged, or closed states into standardized icons and tone classes [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:116-122]().
- **`PullRequestReviewDecisionGlyph`:** Renders review verdicts (`approved`, `changes-requested`, `review-required`) with dedicated styling [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:76-113]().
- **`PullRequestLabelChip`:** Renders dynamic repository labels with custom hex color washes and description tooltips [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-74]().

Sources:
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-122` ()

### 3.2 Actions, Checkout Commands, and Logic

- **`resolvePullRequestPrimaryControl` (`apps/web/src/components/pullRequest/pullRequestDetail.logic.ts`):** Determines the primary action control to render in the header (e.g., `"merge"`, `"resolve"`, `"ready"`, `"enable-auto-merge"`, `"auto-merge-armed"`) based on mergeability, checks state, and draft flags [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-120]().
- **`pullRequestCheckoutCommand`:** Generates host-specific CLI commands (e.g., `gh pr checkout`, `glab mr checkout`) for terminal execution, properly escaping shell metacharacters [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:122-132]().

Sources:
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()

---

## 4. Backend Integration and State Management

The UI communicates with backend services through Effect-based query atoms and reactive hooks (`apps/web/src/state/pullRequests.ts`):
- **Queries & Mutations:** List queries (`usePullRequestHostList`), PR detail views (`usePullRequestDetail`), and review comments are synchronized via reactive environment query hooks [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-146]().
- **Live Refreshes:** Subscription atoms and `useLiveRefresh` hooks poll or listen for VCS events to keep check statuses, timelines, and diff metrics up-to-date [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:154-167]().
- **Service Layering:** Actions execute through `usePullRequestActionRunner` which dispatches commands down through environment RPC boundaries to backend git workflow and provider services.

Sources:
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-177` ()

---

## 5. Diagrams

### 5.1 Natural Language to Code Entity Mapping: Pull Request UI Architecture

Title: "PullRequestReviewUI Architecture and Code Mapping"

```mermaid
graph TD;
  "PullRequestReviewUI" -->|"Route Handler"| Route["_chat.pull-requests.tsx"]
  Route -->|"Page Component"| Page["PullRequestsPage.tsx"]
  Page -->|"List Logic"| ListLogic["pullRequestList.logic.ts"]
  Page -->|"Detail Container"| DetailPanel["PullRequestDetailPanel.tsx"]
  DetailPanel -->|"Summary Tab"| SummaryTab["PullRequestSummaryTab.tsx"]
  DetailPanel -->|"Timeline Tab"| TimelineTab["PullRequestTimelineTab.tsx"]
  DetailPanel -->|"Thread Link Panel"| ThreadPanel["ThreadPullRequestsPanel.tsx"]
  DetailPanel -->|"Detail Logic"| DetailLogic["pullRequestDetail.logic.ts"]
  DetailPanel -->|"Presentation Mappers"| Presentation["pullRequestPresentation.tsx"]

  classDef default stroke:#000,stroke-width:1px,fill:none;
  class Route,Page,ListLogic,DetailPanel,SummaryTab,TimelineTab,ThreadPanel,DetailLogic,Presentation default;
```

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120` ()
- `apps/web/src/components/pullRequest/pullRequestList.logic.ts:1-194` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-122` ()

### 5.2 Data Flow and RPC Interaction for PR Actions

Title: "PullRequestAction Data Flow Sequence"

```mermaid
sequenceDiagram
  participant User as "User"
  participant UI as "PullRequestDetailPanel.tsx"
  participant Logic as "pullRequestDetail.logic.ts"
  participant Runner as "usePullRequestActionRunner"
  participant Query as "useEnvironmentQuerySelector"

  User->>UI: "Click Primary Action Button"
  UI->>Logic: "resolvePullRequestPrimaryControl()"
  Logic->>Runner: "Perform Action Mutation"
  Runner->>Query: "Refresh Checks & Detail Atoms"
  Query-->>UI: "Invalidate Query & Update View"

  classDef default stroke:#000,stroke-width:1px,fill:none;
  class UI,Logic,Runner,Query default;
```

Sources:
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-120` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-177` ()

---

## 6. Summary Table of Key Files and Components

| File / Component Path | Responsibilities | Key Functions & Classes |
|-----------------------|------------------|-------------------------|
| `apps/web/src/routes/_chat.pull-requests.tsx` [apps/web/src/routes/_chat.pull-requests.tsx:30-79]() | PR list route validation and search parameter parsing | `Route`, `pullRequestSearchLabels` |
| `apps/web/src/components/pullRequest/PullRequestsPage.tsx` [apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120]() | Main PR page container, filtering, and stats refreshing | `PullRequestsPage` |
| `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx` [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105]() | Main container for PR details, tabs, and header controls | `PullRequestDetailPanel` |
| `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx` [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104]() | Summary tab rendering conversation items, comments, and description editors | `PullRequestSummaryTab`, `CommentIdentity` |
| `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx` [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87]() | Chronological event timeline tab for PR activities and commits | `PullRequestTimelineTab` |
| `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx` [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134]() | Thread sidebar panel displaying linked pull requests and drag-and-drop contexts | `ThreadPullRequestsPanel`, `LinkRowImpl` |
| `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts` [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132]() | Pure domain logic for primary controls, merge methods, and checkout commands | `resolvePullRequestPrimaryControl`, `pullRequestCheckoutCommand` |
| `apps/web/src/components/pullRequest/pullRequestPresentation.tsx` [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]() | State mappers, labels, and review decision presentation helpers | `resolvePullRequestState`, `PullRequestLabelChip` |

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222` ()

---

# Page: Terminal Integration

# Terminal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/process/externalLauncher.test.ts](apps/server/src/process/externalLauncher.test.ts)
- [apps/server/src/process/externalLauncher.ts](apps/server/src/process/externalLauncher.ts)
- [apps/server/src/terminal/Manager.test.ts](apps/server/src/terminal/Manager.test.ts)
- [apps/server/src/terminal/Manager.ts](apps/server/src/terminal/Manager.ts)
- [apps/server/src/terminal/NodePtyAdapter.test.ts](apps/server/src/terminal/NodePtyAdapter.test.ts)
- [apps/server/src/terminal/NodePtyAdapter.ts](apps/server/src/terminal/NodePtyAdapter.ts)
- [apps/web/src/components/ThreadTerminalDrawer.tsx](apps/web/src/components/ThreadTerminalDrawer.tsx)
- [apps/web/src/components/settings/ProviderAuthTerminal.tsx](apps/web/src/components/settings/ProviderAuthTerminal.tsx)
- [apps/web/src/components/settings/SettingsFontPreviews.tsx](apps/web/src/components/settings/SettingsFontPreviews.tsx)
- [apps/web/src/editorPreferences.test.ts](apps/web/src/editorPreferences.test.ts)
- [apps/web/src/editorPreferences.ts](apps/web/src/editorPreferences.ts)
- [apps/web/src/hooks/useFileMetadata.ts](apps/web/src/hooks/useFileMetadata.ts)
- [apps/web/src/terminal-links.test.ts](apps/web/src/terminal-links.test.ts)
- [apps/web/src/terminal-links.ts](apps/web/src/terminal-links.ts)
- [apps/web/src/terminal/ghostty/core.test.ts](apps/web/src/terminal/ghostty/core.test.ts)
- [apps/web/src/terminal/ghostty/core.ts](apps/web/src/terminal/ghostty/core.ts)
- [apps/web/src/terminal/ghostty/keyCodes.test.ts](apps/web/src/terminal/ghostty/keyCodes.test.ts)
- [apps/web/src/terminal/ghostty/keyCodes.ts](apps/web/src/terminal/ghostty/keyCodes.ts)
- [apps/web/src/terminal/ghostty/runtime.ts](apps/web/src/terminal/ghostty/runtime.ts)
- [apps/web/src/terminal/ghostty/surface.test.ts](apps/web/src/terminal/ghostty/surface.test.ts)
- [apps/web/src/terminal/ghostty/surface.ts](apps/web/src/terminal/ghostty/surface.ts)
- [packages/contracts/src/editor.ts](packages/contracts/src/editor.ts)
- [packages/contracts/src/terminal.ts](packages/contracts/src/terminal.ts)
- [packages/provider-acp-registry/src/server/auth.test.ts](packages/provider-acp-registry/src/server/auth.test.ts)
- [packages/provider-acp-registry/src/server/auth.ts](packages/provider-acp-registry/src/server/auth.ts)
- [packages/shared/src/PtyAdapter.ts](packages/shared/src/PtyAdapter.ts)
- [packages/shared/src/codexFileCitations.test.ts](packages/shared/src/codexFileCitations.test.ts)
- [packages/shared/src/codexFileCitations.ts](packages/shared/src/codexFileCitations.ts)
- [packages/shared/src/codexMarkdownDirectives.test.ts](packages/shared/src/codexMarkdownDirectives.test.ts)
- [packages/shared/src/codexMarkdownDirectives.ts](packages/shared/src/codexMarkdownDirectives.ts)
- [packages/shared/src/editor.ts](packages/shared/src/editor.ts)
- [packages/shared/src/fileLinks.test.ts](packages/shared/src/fileLinks.test.ts)
- [packages/shared/src/fileLinks.ts](packages/shared/src/fileLinks.ts)
- [scripts/scenarios/relative-citation-opens-punctuated-file.e2e.ts](scripts/scenarios/relative-citation-opens-punctuated-file.e2e.ts)
- [scripts/scenarios/start-app.ts](scripts/scenarios/start-app.ts)
- [scripts/scenarios/terminal-bare-filename-opens-its-location.e2e.ts](scripts/scenarios/terminal-bare-filename-opens-its-location.e2e.ts)
- [scripts/scenarios/terminal-file-uri-opens-its-exact-file.e2e.ts](scripts/scenarios/terminal-file-uri-opens-its-exact-file.e2e.ts)
- [scripts/scenarios/terminal-hostname-file-link-opens-its-file.e2e.ts](scripts/scenarios/terminal-hostname-file-link-opens-its-file.e2e.ts)
- [scripts/scenarios/terminal-numlock-off-keypad-navigates.e2e.ts](scripts/scenarios/terminal-numlock-off-keypad-navigates.e2e.ts)

</details>



This document provides an in-depth technical overview of the terminal integration subsystem in the T3Code web client and server. It focuses on the `ThreadTerminalDrawer` component and the terminal user experience, including rendering based on the Ghostty WebAssembly core (`libghostty-vt`), support for multiple terminals grouped and split, capturing terminal context for chat integration, terminal link detection and activation, keybinding interactions, and native header bindings for the WASM renderer.

For details on backend terminal services such as the node-pty adapter and session management, see [apps/server/src/terminal/Manager.ts:1-172](). For keybindings configuration and evaluation, refer to [packages/contracts/src/terminal.ts:1-79]().

---

## Component Architecture

The main frontend component managing the terminal UI is `ThreadTerminalDrawer`. It supports multiple terminals organized into groups, each rendered using the Ghostty terminal backend.

### `ThreadTerminalDrawer`

- **Terminal drawer container and resizing**: The drawer height is clamped between 180px (`MIN_DRAWER_HEIGHT`) and 75% of the viewport height (`MAX_DRAWER_HEIGHT_RATIO`), dynamically adjusted on window resize [apps/web/src/components/ThreadTerminalDrawer.tsx:111-140]().
- **Multi-terminal grouping and max terminals per group**: Terminals are grouped in `ThreadTerminalGroup`, with a maximum of terminals allowed per group (`MAX_TERMINALS_PER_GROUP`) [apps/web/src/components/ThreadTerminalDrawer.tsx:78-81]().
- **Actions for terminal manipulation** (split horizontal/vertical, new group, clear, toggle drawer) are handled using dedicated keybinding predicate functions like `isTerminalSplitShortcut`, `isTerminalNewShortcut`, and `isTerminalToggleShortcut` [apps/web/src/components/ThreadTerminalDrawer.tsx:68-76]().

### `GhosttyTerminalSurface`

- Manages the rendering of each terminal using the `libghostty-vt` WebAssembly core via `GhosttyTerminalCore` [apps/web/src/terminal/ghostty/core.ts:199-231]().
- Integrates theme syncing by extracting terminal color and font settings from CSS variables supporting dark/light modes [apps/web/src/components/ThreadTerminalDrawer.tsx:55-58]().
- Loads a bundled Nerd Font subset (`Symbols Nerd Font Mono`) lazily via `ensureTerminalSymbolsFont`, ensuring prompt and icon glyphs render even on machines without locally installed nerd fonts [apps/web/src/terminal/ghostty/surface.ts:56-65]().

### Entity Association Diagram: UI Subsystem

Title: Entity Association Diagram: UI Subsystem

```mermaid
graph TD
    subgraph "Natural Language Space"
        Drawer["TerminalDrawer"]
        Split["SplitAction"]
        Link["TerminalLink"]
        Input["TerminalInput"]
        Font["TerminalFont"]
    end

    subgraph "Code Entity Space"
        TDrawer["ThreadTerminalDrawer<br/>(apps/web/src/components/ThreadTerminalDrawer.tsx)"]
        TWrite["TerminalWriteInput<br/>(packages/contracts/src/terminal.ts)"]
        TLinkUtils["terminal-links.ts<br/>(apps/web/src/terminal-links.ts)"]
        TGroup["ThreadTerminalGroup<br/>(apps/web/src/components/ThreadTerminalDrawer.tsx)"]
        GSurface["GhosttyTerminalSurface<br/>(apps/web/src/terminal/ghostty/surface.ts)"]
        GCore["GhosttyTerminalCore<br/>(apps/web/src/terminal/ghostty/core.ts)"]
    end

    Drawer --> TDrawer
    Split --> TGroup
    Link --> TLinkUtils
    Input --> TWrite
    Font --> GSurface
    GSurface --> GCore
```

Sources: [apps/web/src/components/ThreadTerminalDrawer.tsx:55-140](), [apps/web/src/terminal-links.ts:3-10](), [apps/web/src/terminal/ghostty/surface.ts:56-65](), [apps/web/src/terminal/ghostty/core.ts:199-231](), [packages/contracts/src/terminal.ts:64-68]()

---

## Terminal Rendering and Lifecycle

T3Code uses `libghostty-vt`, a WebAssembly-based terminal emulator core, to power terminal rendering in the browser. This allows accurate VT-like rendering combined with efficient diffing and off-main-thread execution.

### libghostty-vt Integration & WASM Runtime

- The runtime loads and instantiates the WebAssembly binary, manages shared linear memory buffers, and exports memory view accessors and layout definitions [apps/web/src/terminal/ghostty/core.ts:1-72]().
- The `GhosttyTerminalCore` class encapsulates the WASM terminal instance, coordinate spaces, and rendering state [apps/web/src/terminal/ghostty/core.ts:199-231]().
- Functions like `ghosttyCellText` handle oversized grapheme clusters by chunking codepoint array conversion in batches to prevent call-stack overflows [apps/web/src/terminal/ghostty/core.ts:180-231]().

Sources: [apps/web/src/terminal/ghostty/core.ts:1-72](), [apps/web/src/terminal/ghostty/core.ts:180-231]()

### Entity Association Diagram: WASM and Rendering Core

Title: Entity Association Diagram: WASM and Rendering Core

```mermaid
graph TD
    subgraph "Natural Language Space"
        WasmRuntime["WasmRuntimeLoader"]
        CellText["GraphemeClusterChunker"]
        TerminalCore["TerminalEmulatorCore"]
    end

    subgraph "Code Entity Space"
        GRuntime["GhosttyRuntime<br/>(apps/web/src/terminal/ghostty/core.ts)"]
        GCellText["ghosttyCellText<br/>(apps/web/src/terminal/ghostty/core.ts)"]
        GCore["GhosttyTerminalCore<br/>(apps/web/src/terminal/ghostty/core.ts)"]
    end

    WasmRuntime --> GRuntime
    CellText --> GCellText
    TerminalCore --> GCore
```

Sources: [apps/web/src/terminal/ghostty/core.ts:1-72](), [apps/web/src/terminal/ghostty/core.ts:180-231]()

### Data Flow and Synchronization

The diagram below shows the core data flow lifecycle between the frontend UI, the Ghostty terminal surface, the client runtime terminal session abstraction, and the backend server terminal manager service.

Title: Terminal Data Flow and Synchronization Sequence

```mermaid
sequenceDiagram
    participant UI as "ThreadTerminalDrawer"
    participant GS as "GhosttyTerminalSurface"
    participant Core as "GhosttyTerminalCore"
    participant API as "TerminalSession"
    participant Srv as "TerminalManager"

    UI->>GS: "Initialize Surface"
    GS->>Core: "GhosttyTerminalCore.create"
    UI->>API: "TerminalOpenInput"
    API->>Srv: "Spawn node-pty"
    Srv-->>API: "TerminalStartedEvent"
    API-->>UI: "writeTerminalBuffer"
    UI->>GS: "resetAndWrite"
    GS->>Core: "write"

    loop Terminal Output
        Srv-->>API: "TerminalOutputEvent"
        API-->>UI: "write"
        UI->>GS: "write"
        GS->>Core: "write"
    end

    loop User Input
        GS->>UI: "onData"
        UI->>API: "TerminalWriteInput"
        API->>Srv: "pty.write"
    end
```

Sources: [apps/web/src/components/ThreadTerminalDrawer.tsx:156-189](), [apps/server/src/terminal/Manager.ts:1-172](), [packages/contracts/src/terminal.ts:36-68]()

---

## Multi-Terminal Support

T3Code supports multiple concurrently opened terminals per thread, organized into groups that can be split horizontally or vertically.

| Action | Shortcut Check | Behavior Summary |
|---|---|---|
| **Toggle Drawer** | `isTerminalToggleShortcut` | Shows or hides the terminal drawer UI [apps/web/src/components/ThreadTerminalDrawer.tsx:73]() |
| **Split (Horizontal)** | `isTerminalSplitShortcut` | Adds a terminal to the current group horizontally [apps/web/src/components/ThreadTerminalDrawer.tsx:71]() |
| **Split (Vertical)** | `isTerminalSplitVerticalShortcut` | Adds a terminal in vertical split to the current group [apps/web/src/components/ThreadTerminalDrawer.tsx:72]() |
| **Create New Group** | `isTerminalNewShortcut` | Creates a new terminal group [apps/web/src/components/ThreadTerminalDrawer.tsx:70]() |
| **Clear** | `isTerminalClearShortcut` | Resets the terminal buffer of the active terminal [apps/web/src/components/ThreadTerminalDrawer.tsx:69]() |

These actions are hooked into global keydown handlers and buttons in the UI, enabling efficient terminal management without leaving the keyboard.

Sources: [apps/web/src/components/ThreadTerminalDrawer.tsx:68-76]()

---

## Terminal State Management

The terminal state syncs through snapshots and event-based buffer updates.

- **Buffer snapshots** are an encoded string of terminal content history, allowing full restoration via `writeTerminalOutputUpdate` which invokes `resetAndWrite` or `write` on the terminal surface [apps/web/src/components/ThreadTerminalDrawer.tsx:156-172]().
- **System messages** sent locally to the terminal use the `writeSystemMessage` helper to inject textual UI information in a formatted style [apps/web/src/components/ThreadTerminalDrawer.tsx:156-161]().
- Synchronization of incremental output streams is managed via `synchronizeTerminalOutput`, which computes output updates from the session state and applies them to the surface [apps/web/src/components/ThreadTerminalDrawer.tsx:177-189]().

Sources: [apps/web/src/components/ThreadTerminalDrawer.tsx:156-189]()

---

## Terminal Links and Context

### Link Detection and Resolution

Terminal output is automatically scanned for interactive links:

- **Link types supported:** HTTP(S) URLs and file paths (absolute, relative to the current working directory, or home-relative with `~`) are detected [apps/web/src/terminal-links.ts:3-37]().
- **Link extraction algorithm:** Uses regex patterns (`URL_PATTERN`, `FILE_PATH_PATTERN`) for URLs and paths, trimming trailing punctuation via `trimClosingDelimiters`, and excludes overlap collisions [apps/web/src/terminal-links.ts:48-109]().
- **Wrapped lines:** Terminal output lines wrapping visually over multiple physical buffer lines are reassembled via `collectWrappedTerminalLinkLine` to detect links crossing line boundaries [apps/web/src/terminal-links.ts:141-186]().
- **Path resolution:** Relative file paths are resolved using `resolvePathLinkTarget` against the terminal's current working directory and platform-appropriate separators to absolute links [apps/web/src/terminal-links.ts:1-1](), [apps/web/src/components/ThreadTerminalDrawer.tsx:65]().

### Context Integration with Chat

- Terminal text selections can be captured as `TerminalContextSelection`, facilitating context injection into the AI chat composer [apps/web/src/components/ThreadTerminalDrawer.tsx:53]().
- Selection-based actions such as selection observation are handled using selection helper utilities and computed UI positioning [apps/web/src/components/ThreadTerminalDrawer.tsx:55-58]().

### Opening Terminal Links

- Clicking terminal links triggers open behaviors based on user preferences.
- `openTerminalLinkInPreview` attempts opening URLs in the embedded browser preview if allowed by preferences and runtime support, else falls back to opening the system browser [apps/web/src/components/ThreadTerminalDrawer.tsx:95]().

Sources: [apps/web/src/terminal-links.ts:3-186](), [apps/web/src/components/ThreadTerminalDrawer.tsx:53-95]()

---

## Font and Typography

Terminal font rendering ensures a grid-consistent, readable, and icon-compatible display:

- **Default terminal font fallback stack** includes macOS system monospace fonts (`SF Mono`, `Menlo`), Windows fonts (`Consolas`, `Liberation Mono`), and Nerd Font symbol fallbacks ensuring prompt glyphs render correctly regardless of local font availability [apps/web/src/terminal/ghostty/surface.ts:26-34]().
- **Monospace validation:** The selected font family is checked via `isMonospaceFamily` for monospace characteristics, rejecting proportional fonts and reverting to defaults to maintain grid correctness [apps/web/src/terminal/ghostty/surface.ts:88-95]().
- **Nerd Font symbols font loading:** The bundled `Symbols Nerd Font Mono` font subset is loaded once lazily via `ensureTerminalSymbolsFont` on terminal creation to supply prompt symbol glyphs without changing text metrics [apps/web/src/terminal/ghostty/surface.ts:56-65]().

Sources: [apps/web/src/terminal/ghostty/surface.ts:26-95]()

---

# Summary

The terminal integration subsystem in T3Code blends a robust multi-terminal UI powered by the performant Ghostty WASM renderer with rich user experience features like terminal link detection, context capture for chat, split/group management, and typing interactions tied to the global keybindings system. It ensures synchronized terminal state across client and backend terminal processes with a focus on UI responsiveness, extensibility, and developer productivity.

Sources:
- [apps/web/src/components/ThreadTerminalDrawer.tsx:53-189]()
- [apps/web/src/terminal/ghostty/surface.ts:26-95]()
- [apps/web/src/terminal-links.ts:3-186]()
- [apps/web/src/terminal/ghostty/core.ts:180-231]()
- [apps/server/src/terminal/Manager.ts:1-172]()
- [packages/contracts/src/terminal.ts:36-68]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/settings/DesktopClientSettings.test.ts](apps/desktop/src/settings/DesktopClientSettings.test.ts)
- [apps/mobile/src/features/projects/AddProjectDestinationRoute.tsx](apps/mobile/src/features/projects/AddProjectDestinationRoute.tsx)
- [apps/mobile/src/features/pull-requests/pullRequestActivityFilter.test.ts](apps/mobile/src/features/pull-requests/pullRequestActivityFilter.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestActivityFilter.ts](apps/mobile/src/features/pull-requests/pullRequestActivityFilter.ts)
- [apps/server/src/httpResponseErrorGuard.test.ts](apps/server/src/httpResponseErrorGuard.test.ts)
- [apps/server/src/httpResponseErrorGuard.ts](apps/server/src/httpResponseErrorGuard.ts)
- [apps/server/src/provider/codexLaunchArgs.test.ts](apps/server/src/provider/codexLaunchArgs.test.ts)
- [apps/server/src/provider/codexLaunchArgs.ts](apps/server/src/provider/codexLaunchArgs.ts)
- [apps/server/src/serverSettings.test.ts](apps/server/src/serverSettings.test.ts)
- [apps/server/src/serverSettings.ts](apps/server/src/serverSettings.ts)
- [apps/server/src/settingsSecrets.ts](apps/server/src/settingsSecrets.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.test.ts](apps/server/src/textGeneration/CodexTextGeneration.test.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.ts](apps/server/src/textGeneration/CodexTextGeneration.ts)
- [apps/server/src/textGeneration/TextGeneration.ts](apps/server/src/textGeneration/TextGeneration.ts)
- [apps/web/index.html](apps/web/index.html)
- [apps/web/src/bootstrap.ts](apps/web/src/bootstrap.ts)
- [apps/web/src/bundledDev.test.ts](apps/web/src/bundledDev.test.ts)
- [apps/web/src/components/AppRouteModal.browser.test.tsx](apps/web/src/components/AppRouteModal.browser.test.tsx)
- [apps/web/src/components/AppRouteModal.tsx](apps/web/src/components/AppRouteModal.tsx)
- [apps/web/src/components/CustomSnoozeDialog.tsx](apps/web/src/components/CustomSnoozeDialog.tsx)
- [apps/web/src/components/chat/DraftHeroProjectHeading.tsx](apps/web/src/components/chat/DraftHeroProjectHeading.tsx)
- [apps/web/src/components/chat/ProposedPlanCard.tsx](apps/web/src/components/chat/ProposedPlanCard.tsx)
- [apps/web/src/components/chat/markdownFindContext.ts](apps/web/src/components/chat/markdownFindContext.ts)
- [apps/web/src/components/projectScriptEditor.tsx](apps/web/src/components/projectScriptEditor.tsx)
- [apps/web/src/components/pullRequest/PullRequestResolveThreadButton.tsx](apps/web/src/components/pullRequest/PullRequestResolveThreadButton.tsx)
- [apps/web/src/components/pullRequest/PullRequestSummaryTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestSummaryTab.browser.test.tsx)
- [apps/web/src/components/settings/DeviceHostEditor.tsx](apps/web/src/components/settings/DeviceHostEditor.tsx)
- [apps/web/src/components/settings/DiagnosticsSettings.tsx](apps/web/src/components/settings/DiagnosticsSettings.tsx)
- [apps/web/src/components/settings/ProcessSignalActions.tsx](apps/web/src/components/settings/ProcessSignalActions.tsx)
- [apps/web/src/components/settings/ProjectActionsSettings.tsx](apps/web/src/components/settings/ProjectActionsSettings.tsx)
- [apps/web/src/components/settings/ProjectSettingsPanel.browser.test.tsx](apps/web/src/components/settings/ProjectSettingsPanel.browser.test.tsx)
- [apps/web/src/components/settings/ProjectSettingsPanel.logic.test.ts](apps/web/src/components/settings/ProjectSettingsPanel.logic.test.ts)
- [apps/web/src/components/settings/ProjectSettingsPanel.logic.ts](apps/web/src/components/settings/ProjectSettingsPanel.logic.ts)
- [apps/web/src/components/settings/ProjectSettingsPanel.tsx](apps/web/src/components/settings/ProjectSettingsPanel.tsx)
- [apps/web/src/components/settings/ProjectsSettings.tsx](apps/web/src/components/settings/ProjectsSettings.tsx)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.test.ts](apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.test.ts)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.ts](apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.ts)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.tsx](apps/web/src/components/settings/ResourceTelemetryDiagnostics.tsx)
- [apps/web/src/components/settings/SettingsPanels.logic.test.ts](apps/web/src/components/settings/SettingsPanels.logic.test.ts)
- [apps/web/src/components/settings/SettingsPanels.logic.ts](apps/web/src/components/settings/SettingsPanels.logic.ts)
- [apps/web/src/components/settings/SettingsPanels.tsx](apps/web/src/components/settings/SettingsPanels.tsx)
- [apps/web/src/components/settings/SettingsScopeContext.tsx](apps/web/src/components/settings/SettingsScopeContext.tsx)
- [apps/web/src/components/settings/SettingsScopeNotice.tsx](apps/web/src/components/settings/SettingsScopeNotice.tsx)
- [apps/web/src/components/settings/SettingsScopeSentence.tsx](apps/web/src/components/settings/SettingsScopeSentence.tsx)
- [apps/web/src/components/settings/SnoozePresetsSettings.logic.test.ts](apps/web/src/components/settings/SnoozePresetsSettings.logic.test.ts)
- [apps/web/src/components/settings/SnoozePresetsSettings.logic.ts](apps/web/src/components/settings/SnoozePresetsSettings.logic.ts)
- [apps/web/src/components/settings/SnoozePresetsSettings.tsx](apps/web/src/components/settings/SnoozePresetsSettings.tsx)
- [apps/web/src/components/settings/ThemeColorPicker.tsx](apps/web/src/components/settings/ThemeColorPicker.tsx)
- [apps/web/src/components/settings/ThemeEditorPanel.browser.test.tsx](apps/web/src/components/settings/ThemeEditorPanel.browser.test.tsx)
- [apps/web/src/components/settings/ThemeEditorPanel.tsx](apps/web/src/components/settings/ThemeEditorPanel.tsx)
- [apps/web/src/components/settings/ThemeImportDialog.browser.test.tsx](apps/web/src/components/settings/ThemeImportDialog.browser.test.tsx)
- [apps/web/src/components/settings/ThemeImportDialog.tsx](apps/web/src/components/settings/ThemeImportDialog.tsx)
- [apps/web/src/components/settings/ThemeSearchSection.test.ts](apps/web/src/components/settings/ThemeSearchSection.test.ts)
- [apps/web/src/components/settings/ThemeSearchSection.tsx](apps/web/src/components/settings/ThemeSearchSection.tsx)
- [apps/web/src/components/settings/ThemeSettings.tsx](apps/web/src/components/settings/ThemeSettings.tsx)
- [apps/web/src/components/settings/TypographySettings.browser.test.tsx](apps/web/src/components/settings/TypographySettings.browser.test.tsx)
- [apps/web/src/components/settings/TypographySettings.tsx](apps/web/src/components/settings/TypographySettings.tsx)
- [apps/web/src/components/settings/scopedSettings.test.ts](apps/web/src/components/settings/scopedSettings.test.ts)
- [apps/web/src/components/settings/scopedSettings.ts](apps/web/src/components/settings/scopedSettings.ts)
- [apps/web/src/components/settings/settingsScopeAxis.test.ts](apps/web/src/components/settings/settingsScopeAxis.test.ts)
- [apps/web/src/components/settings/settingsScopeAxis.ts](apps/web/src/components/settings/settingsScopeAxis.ts)
- [apps/web/src/components/settings/settingsSearch.test.ts](apps/web/src/components/settings/settingsSearch.test.ts)
- [apps/web/src/components/settings/settingsSearch.ts](apps/web/src/components/settings/settingsSearch.ts)
- [apps/web/src/components/settings/useScopedSettings.ts](apps/web/src/components/settings/useScopedSettings.ts)
- [apps/web/src/hooks/useEnvironmentTheme.test.ts](apps/web/src/hooks/useEnvironmentTheme.test.ts)
- [apps/web/src/hooks/useEnvironmentTheme.ts](apps/web/src/hooks/useEnvironmentTheme.ts)
- [apps/web/src/hooks/useViewportSize.ts](apps/web/src/hooks/useViewportSize.ts)
- [apps/web/src/lib/bootError.test.ts](apps/web/src/lib/bootError.test.ts)
- [apps/web/src/lib/bootError.ts](apps/web/src/lib/bootError.ts)
- [apps/web/src/lib/resourceTelemetryState.browser.test.tsx](apps/web/src/lib/resourceTelemetryState.browser.test.tsx)
- [apps/web/src/lib/resourceTelemetryState.ts](apps/web/src/lib/resourceTelemetryState.ts)
- [apps/web/src/lib/t3ProjectFileDefaults.ts](apps/web/src/lib/t3ProjectFileDefaults.ts)
- [apps/web/src/projectScripts.test.ts](apps/web/src/projectScripts.test.ts)
- [apps/web/src/projectScripts.ts](apps/web/src/projectScripts.ts)
- [apps/web/src/reactCompilerCoverage.test.ts](apps/web/src/reactCompilerCoverage.test.ts)
- [apps/web/src/routes/_chat.settings.tsx](apps/web/src/routes/_chat.settings.tsx)
- [apps/web/src/state/server.test.ts](apps/web/src/state/server.test.ts)
- [apps/web/src/state/server.ts](apps/web/src/state/server.ts)
- [apps/web/src/themeBoot.test.ts](apps/web/src/themeBoot.test.ts)
- [apps/web/src/themePalette.browser.test.ts](apps/web/src/themePalette.browser.test.ts)
- [apps/web/src/themePalette.test.ts](apps/web/src/themePalette.test.ts)
- [apps/web/src/themePalette.ts](apps/web/src/themePalette.ts)
- [apps/web/src/timestampFormat.test.ts](apps/web/src/timestampFormat.test.ts)
- [apps/web/src/timestampFormat.ts](apps/web/src/timestampFormat.ts)
- [apps/web/src/vscodeThemeImport.test.ts](apps/web/src/vscodeThemeImport.test.ts)
- [apps/web/src/vscodeThemeImport.ts](apps/web/src/vscodeThemeImport.ts)
- [apps/web/vite/tailwind.ts](apps/web/vite/tailwind.ts)
- [apps/web/vite/warmBundledDev.ts](apps/web/vite/warmBundledDev.ts)
- [oxlint-plugin-t3code/rules/no-test-timeout-or-unreasoned-skip.test.ts](oxlint-plugin-t3code/rules/no-test-timeout-or-unreasoned-skip.test.ts)
- [oxlint-plugin-t3code/rules/no-test-timeout-or-unreasoned-skip.ts](oxlint-plugin-t3code/rules/no-test-timeout-or-unreasoned-skip.ts)
- [packages/client-runtime/src/state/projectRemoval.ts](packages/client-runtime/src/state/projectRemoval.ts)
- [packages/client-runtime/src/state/projects.test.ts](packages/client-runtime/src/state/projects.test.ts)
- [packages/client-runtime/src/state/projects.ts](packages/client-runtime/src/state/projects.ts)
- [packages/contracts/src/settings.test.ts](packages/contracts/src/settings.test.ts)
- [packages/contracts/src/settings.ts](packages/contracts/src/settings.ts)
- [packages/shared/src/projectSettings.test.ts](packages/shared/src/projectSettings.test.ts)
- [packages/shared/src/projectSettings.ts](packages/shared/src/projectSettings.ts)
- [packages/shared/src/serverSettings.test.ts](packages/shared/src/serverSettings.test.ts)
- [packages/shared/src/serverSettings.ts](packages/shared/src/serverSettings.ts)
- [packages/shared/src/themePalettes.ts](packages/shared/src/themePalettes.ts)

</details>



## Purpose and scope

This page describes how T3Code represents and persists settings, how the web settings interface exposes them, and how settings relate to provider instances, connections, keybindings, and desktop update controls. The code shown distinguishes local client preferences from server-managed settings; this page describes implementation details supported by the cited files. `[apps/web/src/hooks/useSettings.ts:65-77]()`, `[packages/contracts/src/settings.ts:1-48]`, `[apps/server/src/serverSettings.ts:171-192]()`

Sources: `[apps/web/src/hooks/useSettings.ts:65-77]()`, `[packages/contracts/src/settings.ts:1-48]`, `[apps/server/src/serverSettings.ts:171-192]()`

---

## Overview & Dual-Store Architecture

Settings have two main persistence paths:

1. **Client settings** are typed as `ClientSettings` and `ClientSettingsPatch`. The web hook maintains a client-settings snapshot and hydrates it through `ensureLocalApi().persistence.getClientSettings()`; writes use the corresponding persistence API. `[apps/web/src/hooks/useSettings.ts:15-21]()`, `[apps/web/src/hooks/useSettings.ts:69-77]()`, `[apps/web/src/hooks/useSettings.ts:132-179]()`
2. **Server settings** use the contracts’ `ServerSettings` and `ServerSettingsPatch` types. `ServerSettingsService` exposes settings reads, updates, and provider-instance mutations. `[apps/server/src/serverSettings.ts:1-20]()`, `[apps/server/src/serverSettings.ts:171-192]()`

The web settings UI also uses shared contracts for settings such as timestamp format and provider driver kinds, and imports `useTheme` and settings-scope hooks for rendering and editing preferences. `[apps/web/src/components/settings/SettingsPanels.tsx:6-22]()`, `[apps/web/src/components/settings/SettingsPanels.tsx:41-54]()`

Sources: `[apps/web/src/hooks/useSettings.ts:15-21]`, `[apps/web/src/hooks/useSettings.ts:69-77]`, `[apps/web/src/hooks/useSettings.ts:132-179]`, `[apps/server/src/serverSettings.ts:1-20]`, `[apps/server/src/serverSettings.ts:171-192]`, `[apps/web/src/components/settings/SettingsPanels.tsx:6-54]()`

### System architecture data flow

The diagram associates user-facing settings concepts with relevant implementation entities. Client persistence and server settings are separate paths; the server service's public interface is shown. `[apps/web/src/hooks/useSettings.ts:132-193]()`, `[apps/server/src/serverSettings.ts:171-192]()`

Title: System architecture data flow for settings persistence
```mermaid
flowchart LR
    SettingsPanels["SettingsPanels.tsx"] --> useSettings["useSettings.ts"]
    useSettings --> clientSnapshot["clientSettingsSnapshot"]
    useSettings --> localApi["ensureLocalApi().persistence"]
    localApi --> getClient["getClientSettings()"]
    localApi --> setClient["setClientSettings()"]
    SettingsPanels --> providerPanel["ProviderSettingsPanel.tsx"]
    providerPanel --> serverHook["useSettings.ts server settings hooks"]
    serverHook --> serverService["ServerSettingsService"]
    serverService --> settingsFile["settingsPath"]
```

Sources: `[apps/web/src/components/settings/SettingsPanels.tsx:41-54]()`, `[apps/web/src/hooks/useSettings.ts:65-77]`, `[apps/web/src/hooks/useSettings.ts:132-193]`, `[apps/server/src/serverSettings.ts:171-192]()`

---

## Configuration Schemas & Validation

`packages/contracts/src/settings.ts` imports Effect Schema and defines settings-related types and defaults. The contracts package is the source of client/server settings types consumed by the web hook and server service. `[packages/contracts/src/settings.ts:8-12]()`, `[packages/contracts/src/settings.ts:25-50]()`, `[apps/web/src/hooks/useSettings.ts:5-21]()`, `[apps/server/src/serverSettings.ts:1-20]()`

Sources: `[packages/contracts/src/settings.ts:8-12]`, `[packages/contracts/src/settings.ts:25-50]`, `[apps/web/src/hooks/useSettings.ts:5-21]`, `[apps/server/src/serverSettings.ts:1-20]()`

### Client settings schema

Contract definitions include literal schemas and bounded numeric schemas. For example, `TimestampFormat` accepts `"locale"`, `"12-hour"`, and `"24-hour"` with a `"locale"` default; `DiffLayout` accepts `"stacked"` and `"split"`. Sidebar project sort and grouping modes are declared as literal unions. `[packages/contracts/src/settings.ts:52-74]()`

| Setting | Contract representation | Defined choices or bounds |
|---|---|---|
| Timestamp format | `TimestampFormat` | `"locale"`, `"12-hour"`, `"24-hour"`; default `"locale"` `[packages/contracts/src/settings.ts:52-54]()` |
| Diff layout | `DiffLayout` | `"stacked"`, `"split"`; default `"stacked"` `[packages/contracts/src/settings.ts:56-58]()` |
| Sidebar project sort | `SidebarProjectSortOrder` | `"updated_at"`, `"created_at"`, `"manual"`; default `"updated_at"` `[packages/contracts/src/settings.ts:60-62]()` |
| Sidebar project grouping | `SidebarProjectGroupingMode` | `"repository"`, `"repository_path"`, `"separate"`; default `"repository"` `[packages/contracts/src/settings.ts:68-74]()` |
| Appearance opacity | `GlassOpacity` | Integer 40–100; default 80 `[packages/contracts/src/settings.ts:129-136]()` |
| Appearance contrast | `AppearanceContrast` | Integer 50–200; default 100 `[packages/contracts/src/settings.ts:138-144]()` |
| Panel animation duration | `PanelAnimationDurationMs` | Integer 0–400 ms; default 0 `[packages/contracts/src/settings.ts:145-154]()` |
| Interface, prompt, code, terminal font sizes | `InterfaceFontSize`, `PromptFontSize`, `CodeFontSize`, `TerminalFontSize` | Bounded integer schemas with defaults `[packages/contracts/src/settings.ts:156-173]()` |

The settings UI declares labels for timestamp formats, diff layouts, sidebar sort orders, and other controls. Timestamp labels map `"locale"` to "System default" and expose explicit clock formats `[apps/web/src/components/settings/SettingsPanels.tsx:113-134]()`.

Sources: `[packages/contracts/src/settings.ts:52-74]`, `[packages/contracts/src/settings.ts:129-173]`, `[apps/web/src/components/settings/SettingsPanels.tsx:113-134]()`

### Server settings schema

The contract module imports provider-instance configuration, custom model settings, model selections, and project settings types. `[packages/contracts/src/settings.ts:25-50]()`

Tests demonstrate schema decoding and compatibility behavior for server settings, covering defaults and validation for storage cleanup, custom model entries, and idle compaction. For instance, a patch may specify partial custom cleanup rules while a stored project override requires complete rules `[packages/contracts/src/settings.test.ts:43-92]()`. Tests also exercise provider-instance-specific idle-compaction overrides and compatibility with legacy `compactIdleThreads` `[packages/contracts/src/settings.test.ts:141-184]()`.

Sources: `[packages/contracts/src/settings.ts:25-50]`, `[packages/contracts/src/settings.test.ts:43-92]()`

---

## Server-Authoritative Settings Service

`ServerSettingsService` is an Effect service defined in `apps/server/src/serverSettings.ts`. Exposed operations include `start`, `ready`, `getSettings`, `updateSettings`, `updateProviderInstance`, and `withSettingsSnapshot` `[apps/server/src/serverSettings.ts:171-192]()`.

Sources: `[apps/server/src/serverSettings.ts:171-192]()`

### Normalization, provider instances, and secret handling

Before settings are used, `normalizeServerSettings` encodes and decodes them through the `ServerSettings` schema, folds provider-instance enabled flags, normalizes idle compaction, and derives legacy project overrides `[apps/server/src/serverSettings.ts:123-139]()`.

`foldProviderInstanceEnabledFlags` resolves `enabled` values on both the provider instance and its config. If either is explicitly `false`, the normalized instance is disabled; otherwise the instance-level value takes precedence `[apps/server/src/serverSettings.ts:85-121]()`.

`redactServerSettingsForClient` maps sensitive settings values to empty values and marks them redacted when appropriate `[apps/server/src/serverSettings.ts:141-158]()`.

Sources: `[apps/server/src/serverSettings.ts:85-139]`, `[apps/server/src/serverSettings.ts:141-158]()`

### Persistence and change propagation

Server-settings tests show that `updateSettings` persists settings to `config.settingsPath` and that subscribers receive updates `[apps/server/src/serverSettings.test.ts:96-127]()`. They also cover concurrent model-preference edits `[apps/server/src/serverSettings.test.ts:138-169]()`.

Sources: `[apps/server/src/serverSettings.test.ts:96-127]`, `[apps/server/src/serverSettings.test.ts:138-169]()`

---

## Frontend Client Persistence & State Synchronization

The web implementation in `apps/web/src/hooks/useSettings.ts` maintains a module-level client settings snapshot, listener sets, hydration state, a shared hydration promise, and a serialized persistence queue `[apps/web/src/hooks/useSettings.ts:65-77]()`.

Sources: `[apps/web/src/hooks/useSettings.ts:65-77]()`

### Persistence lifecycle

- **Subscribe and hydrate:** `subscribeClientSettings` and `subscribeClientSettingsHydration` register listeners and trigger hydration `[apps/web/src/hooks/useSettings.ts:108-129]()`.
- **Hydrate:** Reads persisted preferences via `ensureLocalApi().persistence.getClientSettings()`, merging data over `DEFAULT_CLIENT_SETTINGS` `[apps/web/src/hooks/useSettings.ts:132-176]()`.
- **Persist:** Writes through `ensureLocalApi().persistence.setClientSettings()`. `enqueueClientSettingsPersistence` chains work onto a promise queue so writes execute serially `[apps/web/src/hooks/useSettings.ts:178-188]()`.
- **Apply patches:** `persistClientSettingsPatch` accepts a `ClientSettingsPatch` `[apps/web/src/hooks/useSettings.ts:190-195]()`.

Sources: `[apps/web/src/hooks/useSettings.ts:108-195]()`

---

## Settings UI Components & Search System

`SettingsPanels.tsx` composes settings controls and imports shared layout primitives, scoped settings hooks, theme hooks, provider/model controls, background-activity settings, and desktop-update logic `[apps/web/src/components/settings/SettingsPanels.tsx:29-100]()`.

The settings search module defines `SettingsPath` routes (general, appearance, keybindings, providers, connections, access, about) along with search scopes and availability flags `[apps/web/src/components/settings/settingsSearch.ts:18-82]()`. `SETTINGS_SECTION_LABELS` supplies display names, and `SETTINGS_NAV_GROUPS` organizes routes into sidebar groups `[apps/web/src/components/settings/settingsSearch.ts:84-143]()`.

Sources: `[apps/web/src/components/settings/SettingsPanels.tsx:29-100]`, `[apps/web/src/components/settings/settingsSearch.ts:18-143]()`

### Layout primitives and search targets

`settingsLayout.tsx` defines helpers like `SettingsSearchTarget`, `useSettingsSearchTarget`, and `SETTINGS_PICKER_TRIGGER_CLASSNAME`. Search targets focus and scroll into view when their ID matches the active target `[apps/web/src/components/settings/settingsLayout.tsx:71-181]()`.

Sources: `[apps/web/src/components/settings/settingsLayout.tsx:71-181]()`

### Connections, provider instances, and update controls

`ConnectionsSettings` renders connection-oriented UI, handling environments, session states, and network access `[apps/web/src/components/settings/ConnectionsSettings.tsx:154-184]()`. 
`ProviderSettingsPanel` composes provider configuration from environment settings hooks and UI components `[apps/web/src/components/settings/ProviderSettingsPanel.tsx:41-107]()`.

Sources: `[apps/web/src/components/settings/ConnectionsSettings.tsx:154-184]`, `[apps/web/src/components/settings/ProviderSettingsPanel.tsx:41-107]()`

---

## Entity Mapping Diagrams

### Natural language to code entity space: preferences and provider configuration

Title: Mapping natural language settings actions to contracts and service entities
```mermaid
flowchart LR
    timestampTask["Choose timestamp format"] --> timestampLabels["TIMESTAMP_FORMAT_LABELS"]
    timestampLabels --> timestampSchema["TimestampFormat"]
    timestampSchema --> settingsContract["packages/contracts/src/settings.ts"]
    providerTask["Configure provider instance models"] --> providerPanel["ProviderSettingsPanel"]
    providerPanel --> providerCard["ProviderInstanceCard"]
    providerCard --> modelDisplay["deriveProviderModelsForDisplay"]
    providerCard --> providerMutation["ProviderInstanceMutation"]
    providerMutation --> serverService["ServerSettingsService"]
```

Sources: `[packages/contracts/src/settings.ts:52-58]`, `[apps/web/src/components/settings/SettingsPanels.tsx:113-134]`, `[apps/web/src/components/settings/ProviderSettingsPanel.tsx:41-107]`, `[apps/server/src/serverSettings.ts:130-192]()`

### Natural language to code entity space: settings navigation and search focus

Title: Mapping settings navigation and search to search items and anchors
```mermaid
flowchart LR
    navigationTask["Open settings section"] --> settingsPath["SettingsPath"]
    settingsPath --> sectionLabels["SETTINGS_SECTION_LABELS"]
    sectionLabels --> navGroups["SETTINGS_NAV_GROUPS"]
    searchTask["Search for keybinding"] --> keybindingItems["KEYBINDING_SEARCH_ITEMS"]
    keybindingItems --> anchorId["keybindingSearchAnchorId"]
    anchorId --> searchTarget["SettingsSearchTarget"]
    searchTarget --> focusScroll["scrollAndFocusSettingsTarget"]
```

Sources: `[apps/web/src/components/settings/settingsSearch.ts:18-39]`, `[apps/web/src/components/settings/settingsSearch.ts:84-163]`, `[apps/web/src/components/settings/settingsLayout.tsx:71-175]()`

---

## Summary

The settings subsystem separates locally persisted client preferences from server-managed settings, with schemas and defaults defined in shared contracts. The web client hydrates client settings through the local API and serializes persistence writes; the server exposes `ServerSettingsService` operations for reading and updating authoritative settings `[packages/contracts/src/settings.ts:52-74]()`, `[apps/web/src/hooks/useSettings.ts:132-188]()`, `[apps/server/src/serverSettings.ts:171-192]()`.

Sources: `[packages/contracts/src/settings.ts:52-74]`, `[apps/web/src/hooks/useSettings.ts:132-188]`, `[apps/server/src/serverSettings.ts:171-192]()`

---

# Page: Usage, Models & Provider Pickers

# Usage, Models & Provider Pickers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/ComposerUsageLimits.tsx](apps/mobile/src/features/threads/ComposerUsageLimits.tsx)
- [apps/mobile/src/features/usage/UsageLimitsPooled.tsx](apps/mobile/src/features/usage/UsageLimitsPooled.tsx)
- [apps/mobile/src/features/usage/UsageLimitsSection.tsx](apps/mobile/src/features/usage/UsageLimitsSection.tsx)
- [apps/mobile/src/features/usage/UsageRouteScreen.tsx](apps/mobile/src/features/usage/UsageRouteScreen.tsx)
- [apps/mobile/src/features/usage/usageProviders.ts](apps/mobile/src/features/usage/usageProviders.ts)
- [apps/mobile/src/state/usage.ts](apps/mobile/src/state/usage.ts)
- [apps/server/src/provider/builtInDrivers.ts](apps/server/src/provider/builtInDrivers.ts)
- [apps/server/src/usage/usageTestFormats.ts](apps/server/src/usage/usageTestFormats.ts)
- [apps/server/src/usage/usageTranscriptStreaming.test.ts](apps/server/src/usage/usageTranscriptStreaming.test.ts)
- [apps/web/src/components/chat/ComposerControlsBar.tsx](apps/web/src/components/chat/ComposerControlsBar.tsx)
- [apps/web/src/components/chat/ComposerUsageLimits.tsx](apps/web/src/components/chat/ComposerUsageLimits.tsx)
- [apps/web/src/components/chat/ModelListRow.tsx](apps/web/src/components/chat/ModelListRow.tsx)
- [apps/web/src/components/chat/ModelPickerContent.tsx](apps/web/src/components/chat/ModelPickerContent.tsx)
- [apps/web/src/components/chat/ModelPickerSidebar.tsx](apps/web/src/components/chat/ModelPickerSidebar.tsx)
- [apps/web/src/components/chat/ProviderModelPicker.browser.test.tsx](apps/web/src/components/chat/ProviderModelPicker.browser.test.tsx)
- [apps/web/src/components/chat/ProviderModelPicker.tsx](apps/web/src/components/chat/ProviderModelPicker.tsx)
- [apps/web/src/components/chat/TraitsPicker.tsx](apps/web/src/components/chat/TraitsPicker.tsx)
- [apps/web/src/components/chat/composerProviderState.test.tsx](apps/web/src/components/chat/composerProviderState.test.tsx)
- [apps/web/src/components/chat/composerProviderState.tsx](apps/web/src/components/chat/composerProviderState.tsx)
- [apps/web/src/components/chat/providerIconUtils.ts](apps/web/src/components/chat/providerIconUtils.ts)
- [apps/web/src/components/settings/AcpRegistryIcon.tsx](apps/web/src/components/settings/AcpRegistryIcon.tsx)
- [apps/web/src/components/settings/BackgroundActivitySettings.tsx](apps/web/src/components/settings/BackgroundActivitySettings.tsx)
- [apps/web/src/components/settings/CodexSetupSection.logic.test.ts](apps/web/src/components/settings/CodexSetupSection.logic.test.ts)
- [apps/web/src/components/settings/CodexSetupSection.logic.ts](apps/web/src/components/settings/CodexSetupSection.logic.ts)
- [apps/web/src/components/settings/CustomModelEditor.tsx](apps/web/src/components/settings/CustomModelEditor.tsx)
- [apps/web/src/components/settings/IntervalSecondsField.tsx](apps/web/src/components/settings/IntervalSecondsField.tsx)
- [apps/web/src/components/settings/ProjectDefaultsSettings.tsx](apps/web/src/components/settings/ProjectDefaultsSettings.tsx)
- [apps/web/src/components/settings/ProviderInstanceCard.environment.browser.test.tsx](apps/web/src/components/settings/ProviderInstanceCard.environment.browser.test.tsx)
- [apps/web/src/components/settings/ProviderInstanceCard.test.ts](apps/web/src/components/settings/ProviderInstanceCard.test.ts)
- [apps/web/src/components/settings/ProviderInstanceCard.tsx](apps/web/src/components/settings/ProviderInstanceCard.tsx)
- [apps/web/src/components/settings/ProviderModelsSection.browser.test.tsx](apps/web/src/components/settings/ProviderModelsSection.browser.test.tsx)
- [apps/web/src/components/settings/ProviderModelsSection.tsx](apps/web/src/components/settings/ProviderModelsSection.tsx)
- [apps/web/src/components/settings/ProviderSettingsForm.test.ts](apps/web/src/components/settings/ProviderSettingsForm.test.ts)
- [apps/web/src/components/settings/ProviderSettingsForm.tsx](apps/web/src/components/settings/ProviderSettingsForm.tsx)
- [apps/web/src/components/settings/ProviderSettingsPanel.environment.browser.test.tsx](apps/web/src/components/settings/ProviderSettingsPanel.environment.browser.test.tsx)
- [apps/web/src/components/settings/ProviderSettingsPanel.tsx](apps/web/src/components/settings/ProviderSettingsPanel.tsx)
- [apps/web/src/components/settings/SourceControlWritingSettings.tsx](apps/web/src/components/settings/SourceControlWritingSettings.tsx)
- [apps/web/src/components/settings/customModelSaves.logic.test.ts](apps/web/src/components/settings/customModelSaves.logic.test.ts)
- [apps/web/src/components/settings/customModelSaves.logic.ts](apps/web/src/components/settings/customModelSaves.logic.ts)
- [apps/web/src/components/settings/settingsLayout.tsx](apps/web/src/components/settings/settingsLayout.tsx)
- [apps/web/src/components/usage/UsageLimits.tsx](apps/web/src/components/usage/UsageLimits.tsx)
- [apps/web/src/components/usage/UsageLimitsPooled.browser.test.tsx](apps/web/src/components/usage/UsageLimitsPooled.browser.test.tsx)
- [apps/web/src/components/usage/UsageLimitsPooled.tsx](apps/web/src/components/usage/UsageLimitsPooled.tsx)
- [apps/web/src/components/usage/UsagePage.tsx](apps/web/src/components/usage/UsagePage.tsx)
- [apps/web/src/components/usage/UsageProviderChart.test.ts](apps/web/src/components/usage/UsageProviderChart.test.ts)
- [apps/web/src/components/usage/UsageProviderChart.tsx](apps/web/src/components/usage/UsageProviderChart.tsx)
- [apps/web/src/components/usage/UsageShareBar.tsx](apps/web/src/components/usage/UsageShareBar.tsx)
- [apps/web/src/components/usage/usageProviders.test.ts](apps/web/src/components/usage/usageProviders.test.ts)
- [apps/web/src/components/usage/usageProviders.ts](apps/web/src/components/usage/usageProviders.ts)
- [apps/web/src/modelSelection.test.ts](apps/web/src/modelSelection.test.ts)
- [apps/web/src/modelSelection.ts](apps/web/src/modelSelection.ts)
- [apps/web/src/providerModels.ts](apps/web/src/providerModels.ts)
- [apps/web/src/state/usage.ts](apps/web/src/state/usage.ts)
- [apps/web/test/fixtures/usage-limits-hub/README.md](apps/web/test/fixtures/usage-limits-hub/README.md)
- [apps/web/test/fixtures/usage-limits-hub/hub.mjs](apps/web/test/fixtures/usage-limits-hub/hub.mjs)
- [apps/web/test/fixtures/usage-limits-hub/scenarios.json](apps/web/test/fixtures/usage-limits-hub/scenarios.json)
- [docs/user/usage.md](docs/user/usage.md)
- [packages/contracts/src/providerUsageLimits.ts](packages/contracts/src/providerUsageLimits.ts)
- [packages/contracts/src/usage.ts](packages/contracts/src/usage.ts)
- [packages/shared/src/usageFormat.test.ts](packages/shared/src/usageFormat.test.ts)
- [packages/shared/src/usageFormat.ts](packages/shared/src/usageFormat.ts)
- [packages/shared/src/usageLimits.test.ts](packages/shared/src/usageLimits.test.ts)
- [packages/shared/src/usageLimits.ts](packages/shared/src/usageLimits.ts)
- [packages/shared/src/usageMerge.test.ts](packages/shared/src/usageMerge.test.ts)
- [packages/shared/src/usageMerge.ts](packages/shared/src/usageMerge.ts)
- [scripts/scenarios/custom-model-edits-saved-before-echo-both-persist.e2e.ts](scripts/scenarios/custom-model-edits-saved-before-echo-both-persist.e2e.ts)
- [scripts/scenarios/pi-catalog-gap-keeps-chosen-model.e2e.ts](scripts/scenarios/pi-catalog-gap-keeps-chosen-model.e2e.ts)

</details>



## Purpose and scope

This page documents the client-side usage dashboards and subscription limits, provider and model pickers, traits picker, provider instance display cards, context window meters, and load-balancing UI components across the web and mobile applications [apps/web/src/components/usage/UsagePage.tsx:1-107](), [apps/web/src/components/chat/ProviderModelPicker.tsx:76-98](), [apps/web/src/components/chat/TraitsPicker.tsx:1-49](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:79-115](), [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-40]().

Sources: [apps/web/src/components/usage/UsagePage.tsx:1-107](), [apps/web/src/components/chat/ProviderModelPicker.tsx:76-98](), [apps/web/src/components/chat/TraitsPicker.tsx:1-49](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:79-115](), [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-40]()

---

## 1. Usage Dashboards & Limits

### Web usage dashboard

`UsagePage` serves as the web dashboard entry component. It initializes display preferences with `readUsagePagePreferences`, reads keybindings and timestamp-format settings, and builds shortcut labels for usage metrics and time windows [apps/web/src/components/usage/UsagePage.tsx:1-107](), [apps/web/src/components/usage/UsagePage.tsx:177-187](). Its component tree is assembled from usage charts, limit and pricing sections, a model-detail dialog, and share/breakdown components [apps/web/src/components/usage/UsagePage.tsx:85-96]().

Usage state is obtained through the `useUsage` hook, while `refreshUsageLimits` and usage-progress helpers support refresh actions and per-environment loading presentation [apps/web/src/components/usage/UsagePage.tsx:18-26](), [apps/web/src/components/usage/UsagePage.tsx:45-46](). The local `usageLoading` helper returns a partial-loading state when retained results are shown; otherwise it derives provider loading state from selected environments and removes hidden providers from the visible set [apps/web/src/components/usage/UsagePage.tsx:120-136]().

The page utilizes `MergedUsage` and shared formatting utilities for displaying aggregated metrics [apps/web/src/components/usage/UsagePage.tsx:28-34](), [apps/web/src/components/usage/UsagePage.tsx:47-60](). A kept model-dialog selection is stored in `selectedUsageModelKeyAtom` outside the `UsagePage` render state; `UsageModelDialogHost` resolves the selected `provider:model` key against current merged models and clears selection state upon unmount or dialog closure [apps/web/src/components/usage/UsagePage.tsx:137-175]().

Sources: [apps/web/src/components/usage/UsagePage.tsx:1-107](), [apps/web/src/components/usage/UsagePage.tsx:18-26](), [apps/web/src/components/usage/UsagePage.tsx:28-34](), [apps/web/src/components/usage/UsagePage.tsx:45-60](), [apps/web/src/components/usage/UsagePage.tsx:85-96](), [apps/web/src/components/usage/UsagePage.tsx:120-136](), [apps/web/src/components/usage/UsagePage.tsx:137-175](), [apps/web/src/components/usage/UsagePage.tsx:177-187]()

### Mobile usage dashboard

`UsageRouteScreen` forwards optional route parameters to `UsageScreen` [apps/mobile/src/features/usage/UsageRouteScreen.tsx:79-87](). The screen maintains a `cost`, `tokens`, or `limits` view state, defaults its time range to 30 days via `WINDOW_OPTIONS`, and toggles between metric categories [apps/mobile/src/features/usage/UsageRouteScreen.tsx:57-70](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:89-100](). It calls `useUsage` with the selected time window and environment filter, and obtains limit refresh behavior through `useRefreshLimits` [apps/mobile/src/features/usage/UsageRouteScreen.tsx:113-118]().

For a 24-hour window, the mobile screen enumerates hourly chart points and maps merged hourly totals into chart totals; longer windows leverage daily totals [apps/mobile/src/features/usage/UsageRouteScreen.tsx:131-143](). It also derives progress and source messaging from selected environment payloads [apps/mobile/src/features/usage/UsageRouteScreen.tsx:124-129](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:149-152]().

Sources: [apps/mobile/src/features/usage/UsageRouteScreen.tsx:57-70](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:79-87](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:89-100](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:113-118](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:124-129](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:131-143](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:149-152]()

### Subscription limits and quota exhaustion

Subscription limit tracking is managed via helpers in `@t3tools/shared/usageLimits`. The function `exhaustedUsageWindow` scans provider usage windows to check whether usage percentages meet or exceed thresholds within active time windows, accounting for model-specific or family-specific overrides (such as Cursor, Antigravity, and Codex quota pools) [packages/shared/src/usageLimits.ts:29-79]().

When starting a new thread, `resolveNewThreadModelSelection` evaluates the default model selection against current provider limits and falls back to an available alternative provider if the primary provider's window is exhausted [packages/shared/src/usageLimits.ts:81-118]().

Sources: [packages/shared/src/usageLimits.ts:29-79](), [packages/shared/src/usageLimits.ts:81-118]()

### Usage and limits data flow

```mermaid
flowchart TD
  User["SelectTimeRangeOrEnvironment"] --> Web["UsagePage"]
  User --> Mobile["UsageRouteScreen"]
  Web --> WebHook["useUsage"]
  Mobile --> MobileHook["useUsage"]
  WebHook --> Merge["MergedUsage"]
  MobileHook --> Merge
  Merge --> WebView["UsageProviderChart"]
  Merge --> MobileView["UsageDailyChart"]
  Web --> Refresh["refreshUsageLimits"]
  Mobile --> LimitsRefresh["useRefreshLimits"]
  WebView --> Limits["UsageLimitsSection"]
  MobileView --> MobileLimits["UsageLimitsSection"]
```

Sources: [apps/web/src/components/usage/UsagePage.tsx:28-34](), [apps/web/src/components/usage/UsagePage.tsx:45-46](), [apps/web/src/components/usage/UsagePage.tsx:85-96](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:8-18](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:42-49](), [docs/user/usage.md:56-62]()

### Natural-language to code-entity map: usage

```mermaid
flowchart LR
  subgraph NaturalLanguage["Natural language space"]
    Dashboard["Usage dashboard"]
    Limits["Pooled subscription limits"]
    Refresh["Refresh usage"]
    Detail["Inspect a model breakdown"]
  end
  subgraph CodeEntities["Code entity space"]
    UsagePage["UsagePage"]
    UsageHook["useUsage"]
    LimitsSection["UsageLimitsSection"]
    RefreshCommand["refreshUsageLimits"]
    ModelDialog["UsageModelDialogHost"]
    ModelKey["selectedUsageModelKeyAtom"]
  end
  Dashboard --> UsagePage
  Dashboard --> UsageHook
  Limits --> LimitsSection
  Refresh --> RefreshCommand
  Detail --> ModelDialog
  ModelDialog --> ModelKey
```

Sources: [docs/user/usage.md:9-17](), [docs/user/usage.md:115-118](), [apps/web/src/components/usage/UsagePage.tsx:18-26](), [apps/web/src/components/usage/UsagePage.tsx:45-46](), [apps/web/src/components/usage/UsagePage.tsx:85-96](), [apps/web/src/components/usage/UsagePage.tsx:137-175]()

---

## 2. Provider and Model Pickers

### Web picker responsibilities

`ProviderModelPicker` operates as a memoized composer control accepting active provider instance references, selected models, per-instance options, instance registry entries, and provider-locking parameters [apps/web/src/components/chat/ProviderModelPicker.tsx:76-98](). It supports external control via `open` and `onOpenChange` props or manages its own open lifecycle [apps/web/src/components/chat/ProviderModelPicker.tsx:94-100](), [apps/web/src/components/chat/ProviderModelPicker.tsx:117-122]().

The component resolves the active provider entry from `instanceEntries`, looks up instance options, and uses `resolveModelPickerSelectedModel` to locate catalog metadata [apps/web/src/components/chat/ProviderModelPicker.tsx:125-138](). Instance badges are conditionally rendered via `shouldShowInstanceBadge` [apps/web/src/components/chat/ProviderModelPicker.tsx:147-149](). When selections are committed, `onInstanceModelChange` is dispatched and the menu closes [apps/web/src/components/chat/ProviderModelPicker.tsx:99](). Background scroll locking is handled by `lockBackgroundScroll` to restrict page movement while permitting inner element interaction [apps/web/src/components/chat/ProviderModelPicker.tsx:23-71]().

Sources: [apps/web/src/components/chat/ProviderModelPicker.tsx:23-71](), [apps/web/src/components/chat/ProviderModelPicker.tsx:76-98](), [apps/web/src/components/chat/ProviderModelPicker.tsx:94-100](), [apps/web/src/components/chat/ProviderModelPicker.tsx:117-122](), [apps/web/src/components/chat/ProviderModelPicker.tsx:125-138](), [apps/web/src/components/chat/ProviderModelPicker.tsx:147-149]()

### Catalog content, search, and instances

`ModelPickerContent` organizes model catalog items (`ModelPickerItem`) containing slugs, display names, instance IDs, driver kinds, and availability flags [apps/web/src/components/chat/ModelPickerContent.tsx:67-83](). The search and filtering logic integrates search rankers, model sorters, and virtualized list containers (`ComboboxListVirtualized`) [apps/web/src/components/chat/ModelPickerContent.tsx:33-41](), [apps/web/src/components/chat/ModelPickerContent.tsx:66](). Combobox primitives (`Combobox`, `ComboboxInput`, `ComboboxPopup`) provide layout structuring and search bindings [apps/web/src/components/ui/combobox.tsx:17-27](), [apps/web/src/components/ui/combobox.tsx:107-125](), [apps/web/src/components/ui/combobox.tsx:135-174]().

Sources: [apps/web/src/components/chat/ModelPickerContent.tsx:33-41](), [apps/web/src/components/chat/ModelPickerContent.tsx:66-83](), [apps/web/src/components/ui/combobox.tsx:17-27](), [apps/web/src/components/ui/combobox.tsx:107-125](), [apps/web/src/components/ui/combobox.tsx:135-174]()

### Natural-language to code-entity map: model selection

```mermaid
flowchart LR
  subgraph NaturalLanguage["Natural language space"]
    Choose["Choose provider instance and model"]
    Search["Search model catalog"]
    Unavailable["Show unavailable selection"]
    Multi["Select multiple models"]
  end
  subgraph CodeEntities["Code entity space"]
    Picker["ProviderModelPicker"]
    Content["ModelPickerContent"]
    Resolver["resolveModelPickerSelectedModel"]
    Ranking["rankModelPickerSearch"]
    InstanceEntries["ProviderInstanceEntry"]
    Change["onInstanceModelChange"]
  end
  Choose --> Picker
  Picker --> Content
  Picker --> InstanceEntries
  Content --> Ranking
  Picker --> Resolver
  Resolver --> Unavailable
  Multi --> Picker
  Picker --> Change
```

Sources: [apps/web/src/components/chat/ProviderModelPicker.tsx:76-98](), [apps/web/src/components/chat/ProviderModelPicker.tsx:125-141](), [apps/web/src/components/chat/ModelPickerContent.tsx:33-41](), [apps/web/src/components/chat/ModelPickerContent.tsx:67-99]()

---

## 3. Provider Instance Display and Cards

### Provider instance cards

`ProviderInstanceCard` provides a configuration and management surface for individual provider instances within the settings view [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-40](). It handles environment variable drafts, custom model definitions, and status diagnostics [apps/web/src/components/settings/ProviderInstanceCard.tsx:119-141](). Helper functions such as `deriveProviderModelsForDisplay` merge live server models with custom user-defined model entries [apps/web/src/components/settings/ProviderInstanceCard.tsx:180-195]().

Sources: [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-40](), [apps/web/src/components/settings/ProviderInstanceCard.tsx:119-141](), [apps/web/src/components/settings/ProviderInstanceCard.tsx:180-195]()

### Provider settings panel coordination

`ProviderSettingsPanel` orchestrates provider instance lists, status indicators, and configuration forms across environments [apps/web/src/components/settings/ProviderSettingsPanel.tsx:1-50](). It consumes environment session states, project settings overrides, and managed policy structures to determine whether provider instances are enabled or editable [apps/web/src/components/settings/ProviderSettingsPanel.tsx:55-120]().

Sources: [apps/web/src/components/settings/ProviderSettingsPanel.tsx:1-50](), [apps/web/src/components/settings/ProviderSettingsPanel.tsx:55-120]()

---

## 4. Traits Picker and Model-Option Contracts

### Descriptor and selection schema

Contracts define provider options using select or boolean descriptors [packages/contracts/src/model.ts:7-53](). Select descriptors specify option choices, default values, and prompt-injected alternatives, while boolean descriptors maintain flag states [packages/contracts/src/model.ts:13-53](). `ProviderOptionSelection` objects pair option identifiers with string or boolean values [packages/contracts/src/model.ts:31-39]().

Sources: [packages/contracts/src/model.ts:7-53]()

### Traits resolution in the web composer

`TraitsPicker.tsx` constructs option controls dynamically from model capabilities and saved selections [apps/web/src/components/chat/TraitsPicker.tsx:111-142](). `getSelectedTraits` evaluates capability maps, handles unavailable models, and categorizes descriptors into select and boolean groups [apps/web/src/components/chat/TraitsPicker.tsx:119-142](). It isolates parameters like `contextWindow`, `agent`, `fastMode`, and `thinking`, detecting prompt-injected effort levels and Claude Ultrathink patterns via `readPromptUltrathink` [apps/web/src/components/chat/TraitsPicker.tsx:50-55](), [apps/web/src/components/chat/TraitsPicker.tsx:143-187]().

Sources: [apps/web/src/components/chat/TraitsPicker.tsx:50-55](), [apps/web/src/components/chat/TraitsPicker.tsx:111-187]()

---

## 5. Context Window Meter and Load Balancing UI

### Context window options

Models supporting selectable context windows expose `contextWindow` select descriptors within their option lists [apps/web/src/components/chat/TraitsPicker.tsx:145-166](). The traits picker exposes these options to allow users to scale or inspect active token bounds directly from the composer toolbar.

Sources: [apps/web/src/components/chat/TraitsPicker.tsx:145-166]()

### Load balancing UI and client runtime

The client runtime exposes load-balancing modules (`@t3tools/client-runtime/load-balancing`) supporting multi-instance routing configurations and request distribution boundaries [packages/client-runtime/package.json:50-53](). UI components coordinate selections across these provider instances through identifiers embedded in item schemas [apps/web/src/components/chat/ModelPickerContent.tsx:67-83]().

Sources: [packages/client-runtime/package.json:50-53](), [apps/web/src/components/chat/ModelPickerContent.tsx:67-83]()

---

## 6. Key Files and Responsibilities

| File | Responsibility |
|---|---|
| `apps/web/src/components/usage/UsagePage.tsx` | Web usage dashboard state, preferences, loading wrappers, and model dialog hosting. [apps/web/src/components/usage/UsagePage.tsx:1-175] |
| `apps/mobile/src/features/usage/UsageRouteScreen.tsx` | Mobile usage view rendering, time window adjustments, and chart aggregation logic. [apps/mobile/src/features/usage/UsageRouteScreen.tsx:57-143] |
| `apps/web/src/components/chat/ProviderModelPicker.tsx` | Composer picker trigger, active instance resolution, and scroll lock management. [apps/web/src/components/chat/ProviderModelPicker.tsx:23-138] |
| `apps/web/src/components/chat/ModelPickerContent.tsx` | Model catalog virtualization, item schemas, search ranking, and provider routing. [apps/web/src/components/chat/ModelPickerContent.tsx:33-99] |
| `apps/web/src/components/chat/TraitsPicker.tsx` | Model options parsing, capability extraction, and prompt ultrathink detection. [apps/web/src/components/chat/TraitsPicker.tsx:50-187] |
| `apps/web/src/components/settings/ProviderInstanceCard.tsx` | Provider instance configuration cards, environment variables, and custom model definitions. [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-195] |
| `packages/contracts/src/model.ts` | Provider option descriptors, model capability rules, and default model mappings. [packages/contracts/src/model.ts:7-172] |

Sources: [apps/web/src/components/usage/UsagePage.tsx:1-175](), [apps/mobile/src/features/usage/UsageRouteScreen.tsx:57-143](), [apps/web/src/components/chat/ProviderModelPicker.tsx:23-138](), [apps/web/src/components/chat/ModelPickerContent.tsx:33-99](), [apps/web/src/components/chat/TraitsPicker.tsx:50-187](), [apps/web/src/components/settings/ProviderInstanceCard.tsx:1-195](), [packages/contracts/src/model.ts:7-172]()

---

# Page: Command Palette, Navigation & Shell Chrome

# Command Palette, Navigation & Shell Chrome

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/electron/ElectronMenu.ts](apps/desktop/src/electron/ElectronMenu.ts)
- [apps/mobile/src/features/keyboard/CommandPalette.tsx](apps/mobile/src/features/keyboard/CommandPalette.tsx)
- [apps/mobile/src/features/projects/AddProjectScreen.logic.ts](apps/mobile/src/features/projects/AddProjectScreen.logic.ts)
- [apps/mobile/src/features/projects/AddProjectScreen.test.ts](apps/mobile/src/features/projects/AddProjectScreen.test.ts)
- [apps/mobile/src/features/projects/AddProjectScreen.tsx](apps/mobile/src/features/projects/AddProjectScreen.tsx)
- [apps/mobile/src/features/projects/AddProjectSourceRoute.tsx](apps/mobile/src/features/projects/AddProjectSourceRoute.tsx)
- [apps/mobile/src/features/settings/components/SettingsEnvironmentFilterHeader.tsx](apps/mobile/src/features/settings/components/SettingsEnvironmentFilterHeader.tsx)
- [apps/mobile/src/lib/markdownMedia.test.ts](apps/mobile/src/lib/markdownMedia.test.ts)
- [apps/mobile/src/state/entities.ts](apps/mobile/src/state/entities.ts)
- [apps/mobile/src/state/use-thread-selection.ts](apps/mobile/src/state/use-thread-selection.ts)
- [apps/server/src/assets/NativeAppIconResolver.test.ts](apps/server/src/assets/NativeAppIconResolver.test.ts)
- [apps/server/src/assets/NativeAppIconResolver.ts](apps/server/src/assets/NativeAppIconResolver.ts)
- [apps/web/src/components/AppSidebarLayout.tsx](apps/web/src/components/AppSidebarLayout.tsx)
- [apps/web/src/components/ChatMarkdown.browser.test.tsx](apps/web/src/components/ChatMarkdown.browser.test.tsx)
- [apps/web/src/components/ChatMarkdown.permissions.browser.test.tsx](apps/web/src/components/ChatMarkdown.permissions.browser.test.tsx)
- [apps/web/src/components/ChatMarkdown.tsx](apps/web/src/components/ChatMarkdown.tsx)
- [apps/web/src/components/ChatView.logic.browser.test.ts](apps/web/src/components/ChatView.logic.browser.test.ts)
- [apps/web/src/components/CommandPalette.composition.browser.test.tsx](apps/web/src/components/CommandPalette.composition.browser.test.tsx)
- [apps/web/src/components/CommandPalette.logic.test.ts](apps/web/src/components/CommandPalette.logic.test.ts)
- [apps/web/src/components/CommandPalette.logic.ts](apps/web/src/components/CommandPalette.logic.ts)
- [apps/web/src/components/CommandPalette.tsx](apps/web/src/components/CommandPalette.tsx)
- [apps/web/src/components/CommandPaletteAddProject.tsx](apps/web/src/components/CommandPaletteAddProject.tsx)
- [apps/web/src/components/CommandPaletteContent.tsx](apps/web/src/components/CommandPaletteContent.tsx)
- [apps/web/src/components/CommandPaletteLookups.ts](apps/web/src/components/CommandPaletteLookups.ts)
- [apps/web/src/components/CommandPaletteProjectItems.tsx](apps/web/src/components/CommandPaletteProjectItems.tsx)
- [apps/web/src/components/CommandPaletteResults.tsx](apps/web/src/components/CommandPaletteResults.tsx)
- [apps/web/src/components/CommandPaletteThreadItems.tsx](apps/web/src/components/CommandPaletteThreadItems.tsx)
- [apps/web/src/components/RightPanelTabs.browser.test.tsx](apps/web/src/components/RightPanelTabs.browser.test.tsx)
- [apps/web/src/components/RightPanelTabs.test.tsx](apps/web/src/components/RightPanelTabs.test.tsx)
- [apps/web/src/components/RightPanelTabs.tsx](apps/web/src/components/RightPanelTabs.tsx)
- [apps/web/src/components/Sidebar.drag.test.ts](apps/web/src/components/Sidebar.drag.test.ts)
- [apps/web/src/components/Sidebar.drag.ts](apps/web/src/components/Sidebar.drag.ts)
- [apps/web/src/components/Sidebar.motion.ts](apps/web/src/components/Sidebar.motion.ts)
- [apps/web/src/components/SidebarStageBackdrop.tsx](apps/web/src/components/SidebarStageBackdrop.tsx)
- [apps/web/src/components/ThreadCommandSubtitle.tsx](apps/web/src/components/ThreadCommandSubtitle.tsx)
- [apps/web/src/components/ThreadSearchMatch.tsx](apps/web/src/components/ThreadSearchMatch.tsx)
- [apps/web/src/components/chat/ChatHeader.browser.test.tsx](apps/web/src/components/chat/ChatHeader.browser.test.tsx)
- [apps/web/src/components/chat/ChatHeader.tsx](apps/web/src/components/chat/ChatHeader.tsx)
- [apps/web/src/components/chat/MarkdownExternalLink.browser.test.tsx](apps/web/src/components/chat/MarkdownExternalLink.browser.test.tsx)
- [apps/web/src/components/chat/MarkdownExternalLink.tsx](apps/web/src/components/chat/MarkdownExternalLink.tsx)
- [apps/web/src/components/chat/MarkdownFileLink.logic.test.ts](apps/web/src/components/chat/MarkdownFileLink.logic.test.ts)
- [apps/web/src/components/chat/MarkdownFileLink.logic.ts](apps/web/src/components/chat/MarkdownFileLink.logic.ts)
- [apps/web/src/components/chat/MarkdownFileLink.tsx](apps/web/src/components/chat/MarkdownFileLink.tsx)
- [apps/web/src/components/chat/PanelLayoutControls.tsx](apps/web/src/components/chat/PanelLayoutControls.tsx)
- [apps/web/src/components/chat/TimelineOverlays.tsx](apps/web/src/components/chat/TimelineOverlays.tsx)
- [apps/web/src/components/chat/markdownFragments.ts](apps/web/src/components/chat/markdownFragments.ts)
- [apps/web/src/components/chat/markdownHast.logic.ts](apps/web/src/components/chat/markdownHast.logic.ts)
- [apps/web/src/components/chat/usePasteToFocusComposer.ts](apps/web/src/components/chat/usePasteToFocusComposer.ts)
- [apps/web/src/components/files/FileExplorerPane.browser.test.tsx](apps/web/src/components/files/FileExplorerPane.browser.test.tsx)
- [apps/web/src/components/files/FileExplorerPane.tsx](apps/web/src/components/files/FileExplorerPane.tsx)
- [apps/web/src/components/preview/PreviewPanelShell.browser.test.tsx](apps/web/src/components/preview/PreviewPanelShell.browser.test.tsx)
- [apps/web/src/components/preview/PreviewPanelShell.tsx](apps/web/src/components/preview/PreviewPanelShell.tsx)
- [apps/web/src/components/preview/RightPanelResizeHandle.tsx](apps/web/src/components/preview/RightPanelResizeHandle.tsx)
- [apps/web/src/components/preview/agentOpenedPreviews.test.ts](apps/web/src/components/preview/agentOpenedPreviews.test.ts)
- [apps/web/src/components/preview/agentOpenedPreviews.ts](apps/web/src/components/preview/agentOpenedPreviews.ts)
- [apps/web/src/components/preview/previewActionBus.ts](apps/web/src/components/preview/previewActionBus.ts)
- [apps/web/src/components/preview/thumbButtons.ts](apps/web/src/components/preview/thumbButtons.ts)
- [apps/web/src/components/preview/usePreviewBridge.test.ts](apps/web/src/components/preview/usePreviewBridge.test.ts)
- [apps/web/src/components/preview/usePreviewBridge.ts](apps/web/src/components/preview/usePreviewBridge.ts)
- [apps/web/src/components/settings/ArchivedThreadsPanel.tsx](apps/web/src/components/settings/ArchivedThreadsPanel.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx](apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.tsx](apps/web/src/components/settings/SettingsSidebarNav.tsx)
- [apps/web/src/components/settings/settingsSectionNavigation.ts](apps/web/src/components/settings/settingsSectionNavigation.ts)
- [apps/web/src/components/sidebar/SidebarChrome.tsx](apps/web/src/components/sidebar/SidebarChrome.tsx)
- [apps/web/src/components/sidebar/SidebarDraftBlock.browser.test.tsx](apps/web/src/components/sidebar/SidebarDraftBlock.browser.test.tsx)
- [apps/web/src/components/sidebar/SidebarDraftBlock.tsx](apps/web/src/components/sidebar/SidebarDraftBlock.tsx)
- [apps/web/src/components/sidebar/SidebarListMarkers.tsx](apps/web/src/components/sidebar/SidebarListMarkers.tsx)
- [apps/web/src/components/sidebar/SidebarProjectFolderHeader.tsx](apps/web/src/components/sidebar/SidebarProjectFolderHeader.tsx)
- [apps/web/src/components/sidebar/SidebarThreadRow.tsx](apps/web/src/components/sidebar/SidebarThreadRow.tsx)
- [apps/web/src/components/sidebar/SidebarThreadUndoNotice.tsx](apps/web/src/components/sidebar/SidebarThreadUndoNotice.tsx)
- [apps/web/src/components/sidebar/SidebarUpdateCapsule.tsx](apps/web/src/components/sidebar/SidebarUpdateCapsule.tsx)
- [apps/web/src/components/sidebar/routeReveal.browser.test.tsx](apps/web/src/components/sidebar/routeReveal.browser.test.tsx)
- [apps/web/src/components/sidebar/routeReveal.ts](apps/web/src/components/sidebar/routeReveal.ts)
- [apps/web/src/components/threadActionMenu.logic.test.ts](apps/web/src/components/threadActionMenu.logic.test.ts)
- [apps/web/src/components/threadActionMenu.logic.ts](apps/web/src/components/threadActionMenu.logic.ts)
- [apps/web/src/components/ui/input-group.tsx](apps/web/src/components/ui/input-group.tsx)
- [apps/web/src/components/ui/sidebar.browser.test.tsx](apps/web/src/components/ui/sidebar.browser.test.tsx)
- [apps/web/src/components/ui/sidebar.tsx](apps/web/src/components/ui/sidebar.tsx)
- [apps/web/src/contextMenuFallback.keyboard.browser.test.ts](apps/web/src/contextMenuFallback.keyboard.browser.test.ts)
- [apps/web/src/contextMenuFallback.test.ts](apps/web/src/contextMenuFallback.test.ts)
- [apps/web/src/contextMenuFallback.ts](apps/web/src/contextMenuFallback.ts)
- [apps/web/src/contextMenuSource.ts](apps/web/src/contextMenuSource.ts)
- [apps/web/src/environmentGrouping.test.ts](apps/web/src/environmentGrouping.test.ts)
- [apps/web/src/hooks/showThreadUndoNotice.test.ts](apps/web/src/hooks/showThreadUndoNotice.test.ts)
- [apps/web/src/hooks/showThreadUndoNotice.ts](apps/web/src/hooks/showThreadUndoNotice.ts)
- [apps/web/src/hooks/useProactivePanels.ts](apps/web/src/hooks/useProactivePanels.ts)
- [apps/web/src/hooks/useResizableWidth.browser.test.tsx](apps/web/src/hooks/useResizableWidth.browser.test.tsx)
- [apps/web/src/hooks/useResizableWidth.ts](apps/web/src/hooks/useResizableWidth.ts)
- [apps/web/src/hooks/useResizeDrag.ts](apps/web/src/hooks/useResizeDrag.ts)
- [apps/web/src/hooks/useSettings.ts](apps/web/src/hooks/useSettings.ts)
- [apps/web/src/hooks/useThreadActionMenu.ts](apps/web/src/hooks/useThreadActionMenu.ts)
- [apps/web/src/hooks/useThreadActions.permissions.test.ts](apps/web/src/hooks/useThreadActions.permissions.test.ts)
- [apps/web/src/hooks/useThreadActions.ts](apps/web/src/hooks/useThreadActions.ts)
- [apps/web/src/hooks/useThreadActions.undo.test.ts](apps/web/src/hooks/useThreadActions.undo.test.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/lib/announce.ts](apps/web/src/lib/announce.ts)
- [apps/web/src/lib/sidebarTree.browser.test.ts](apps/web/src/lib/sidebarTree.browser.test.ts)
- [apps/web/src/lib/sidebarTree.ts](apps/web/src/lib/sidebarTree.ts)
- [apps/web/src/lib/workspaceFocus.browser.test.ts](apps/web/src/lib/workspaceFocus.browser.test.ts)
- [apps/web/src/lib/workspaceFocus.ts](apps/web/src/lib/workspaceFocus.ts)
- [apps/web/src/localApi.test.ts](apps/web/src/localApi.test.ts)
- [apps/web/src/localApi.ts](apps/web/src/localApi.ts)
- [apps/web/src/markdown-clipboard.test.ts](apps/web/src/markdown-clipboard.test.ts)
- [apps/web/src/markdown-clipboard.ts](apps/web/src/markdown-clipboard.ts)
- [apps/web/src/markdown-links.test.ts](apps/web/src/markdown-links.test.ts)
- [apps/web/src/markdown-links.ts](apps/web/src/markdown-links.ts)
- [apps/web/src/markdownFileHostPath.ts](apps/web/src/markdownFileHostPath.ts)
- [apps/web/src/previewStateStore.test.ts](apps/web/src/previewStateStore.test.ts)
- [apps/web/src/previewStateStore.ts](apps/web/src/previewStateStore.ts)
- [apps/web/src/rightPanelStore.test.ts](apps/web/src/rightPanelStore.test.ts)
- [apps/web/src/rightPanelStore.ts](apps/web/src/rightPanelStore.ts)
- [apps/web/src/routeTree.gen.ts](apps/web/src/routeTree.gen.ts)
- [apps/web/src/sidebarProjectGrouping.ts](apps/web/src/sidebarProjectGrouping.ts)
- [apps/web/src/uiStateStore.test.ts](apps/web/src/uiStateStore.test.ts)
- [apps/web/src/uiStateStore.ts](apps/web/src/uiStateStore.ts)
- [docs/internals/overview.md](docs/internals/overview.md)
- [docs/user/keyboard-focus.md](docs/user/keyboard-focus.md)
- [packages/client-runtime/src/markdownImages.test.ts](packages/client-runtime/src/markdownImages.test.ts)
- [packages/client-runtime/src/markdownImages.ts](packages/client-runtime/src/markdownImages.ts)
- [packages/client-runtime/src/operations/projects.test.ts](packages/client-runtime/src/operations/projects.test.ts)
- [packages/client-runtime/src/operations/projects.ts](packages/client-runtime/src/operations/projects.ts)
- [packages/client-runtime/src/state/sharedSettings.test.ts](packages/client-runtime/src/state/sharedSettings.test.ts)
- [packages/client-runtime/src/state/sharedSettings.ts](packages/client-runtime/src/state/sharedSettings.ts)
- [packages/shared/src/markdownWindowsPaths.test.ts](packages/shared/src/markdownWindowsPaths.test.ts)
- [packages/shared/src/markdownWindowsPaths.ts](packages/shared/src/markdownWindowsPaths.ts)
- [scripts/scenarios/copied-email-link-keeps-its-address.e2e.ts](scripts/scenarios/copied-email-link-keeps-its-address.e2e.ts)
- [scripts/scenarios/copied-list-tail-keeps-its-numbers.e2e.ts](scripts/scenarios/copied-list-tail-keeps-its-numbers.e2e.ts)
- [scripts/scenarios/copied-literal-markdown-sends-as-shown.e2e.ts](scripts/scenarios/copied-literal-markdown-sends-as-shown.e2e.ts)
- [scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts](scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts)

</details>



## Purpose & Scope

This wiki page documents the frontend shell chrome, navigation architecture, global command palette, sidebar layout and thread rows, right panel tabs and surfaces, notification toasts, tooltips, context pickers (Open In, Project Scripts), markdown rendering pipeline, and chat headers of the T3Code application. It covers how layout state, route context providers, and accessibility features are coordinated across the web and desktop UI tiers.

---

## 1. Command Palette & Search Overlay

The command palette provides a global search and command execution interface built around a reducer-driven state machine [apps/web/src/components/CommandPalette.logic.ts:82-110] and rendered via virtualized lists [apps/web/src/components/CommandPalette.tsx:1-195]. 

The overlay supports multiple search modes (`command`, `files`, and `content`) managed by `reduceCommandPaletteUiState` [apps/web/src/components/CommandPalette.logic.ts:82-162]. When opened via shortcuts or programmatic triggers (`dispatchCommandPalette`), an initial `CommandPaletteOpenIntent` configures whether the palette starts in project addition, thread creation, theme switching, or text search mode [apps/web/src/components/CommandPalette.logic.ts:74-81].

```mermaid
graph TD
    UserTriggerOrShortcut -->|"dispatchCommandPalette"| CommandPaletteUiState
    CommandPaletteUiState --> reduceCommandPaletteUiState
    reduceCommandPaletteUiState -->|"SetOpen / ToggleMode"| SearchOverlayMode
    reduceCommandPaletteUiState -->|"OpenSearch / OpenAddProject"| CommandPaletteOpenIntent
    SearchOverlayMode -->|"command"| CommandPaletteRows
    SearchOverlayMode -->|"files"| FilesystemBrowseResults
    SearchOverlayMode -->|"content"| ContentSearchSnippets

    subgraph "Code Entity Space"
        CommandPaletteUiState
        reduceCommandPaletteUiState
        SearchOverlayMode
        CommandPaletteOpenIntent
        CommandPaletteRows
        FilesystemBrowseResults
        ContentSearchSnippets
    end
```

### Key Functions and State Flow
*   `reduceCommandPaletteUiState`: Pure reducer handling actions like `SetOpen`, `ToggleMode`, `OpenSearch`, `OpenAddProject`, `OpenChildSearch`, and `BackToCommand` [apps/web/src/components/CommandPalette.logic.ts:111-162].
*   `CommandPaletteOpenIntent`: Discriminated union defining initial open payloads (`add-project`, `new-thread-in`, `change-theme`, `search`) [apps/web/src/components/CommandPalette.logic.ts:74-81].
*   `buildLinkedThreadActionItems`: Transforms linked thread summaries into executable command palette items [apps/web/src/components/CommandPalette.logic.ts:41-57].

Sources: [apps/web/src/components/CommandPalette.tsx:1-195](), [apps/web/src/components/CommandPalette.logic.ts:1-162]()

---

## 2. Sidebar Chrome, Layout & Thread Rows

The primary workspace layout relies on the Base UI sidebar primitives (`SidebarProvider`, `Sidebar`, `SidebarRail`) combined with custom app-level chrome wrappers (`AppSidebarLayout`, `SidebarChromeHeader`, `SidebarThreadRow`) [apps/web/src/components/ui/sidebar.tsx:1-175, apps/web/src/components/AppSidebarLayout.tsx:1-67, apps/web/src/components/sidebar/SidebarChrome.tsx:43-94, apps/web/src/components/sidebar/SidebarThreadRow.tsx:1-174].

### Sidebar State Management
Sidebar visibility and persistence are decoupled from React's render tree using an external store (`createSidebarOpenStore`) that syncs with local storage and viewport breakpoints (`max-width: 767px`) [apps/web/src/components/ui/sidebar.tsx:26-175]. When collapsed, offcanvas sidebars trigger focus repositioning to prevent focus loss in the document body [apps/web/src/components/ui/sidebar.tsx:116-127].

```mermaid
graph TD
    SidebarProvider --> createSidebarOpenStore
    createSidebarOpenStore -->|"subscribe / getSnapshot"| ResponsiveSidebarState
    ResponsiveSidebarState -->|"Desktop"| AppSidebarLayout
    ResponsiveSidebarState -->|"Mobile"| SheetPopup
    createSidebarOpenStore -->|"persistSidebarOpen"| LocalStorage
    createSidebarOpenStore -->|"announceSidebarVisibility"| AccessibilityAnnouncements

    subgraph "Code Entity Space"
        createSidebarOpenStore
        ResponsiveSidebarState
        AppSidebarLayout
        SheetPopup
        LocalStorage
        AccessibilityAnnouncements
    end
```

### Thread Rows & Activity Indicators
`SidebarThreadRow` manages individual thread items within the sidebar list, incorporating drag-and-drop support via `@dnd-kit/core`, real-time relative time labels (`RelativeTimeLabel`), branch status synchronization, unread completion badges, and context menus for thread operations (archive, snooze, pin) [apps/web/src/components/sidebar/SidebarThreadRow.tsx:1-174].

Sources: [apps/web/src/components/ui/sidebar.tsx:1-175](), [apps/web/src/components/AppSidebarLayout.tsx:1-188](), [apps/web/src/components/sidebar/SidebarChrome.tsx:1-94](), [apps/web/src/components/sidebar/SidebarThreadRow.tsx:1-174]()

---

## 3. Right Panel Tabs & Surfaces

The right panel area uses `RightPanelTabs` to manage tabbed surfaces such as preview browsers, terminal sessions, code diffs, file explorers, and pull request views [apps/web/src/components/RightPanelTabs.tsx:1-160].

### Surface Management
`RightPanelTabs` supports tab reordering via `@dnd-kit/sortable`, keyboard shortcuts, context menus for closing tabs, and active surface state tracking (`activeSurfaceId`) [apps/web/src/components/RightPanelTabs.tsx:36-135]. It coordinates with `PreviewPanelShell` to render active device previews, web apps, or integrated tools [apps/web/src/components/RightPanelTabs.tsx:99-100].

```mermaid
graph TD
    RightPanelTabs --> SortableContext
    SortableContext --> RightPanelSurface
    RightPanelTabs --> PreviewPanelShell
    RightPanelTabs --> useRightPanelStore
    RightPanelStore --> selectActiveRightPanel

    subgraph "Code Entity Space"
        RightPanelTabs
        SortableContext
        RightPanelSurface
        PreviewPanelShell
        useRightPanelStore
        selectActiveRightPanel
    end
```

Sources: [apps/web/src/components/RightPanelTabs.tsx:1-160]()

---

## 4. Routes & Root Providers

Root application routing and lifecycle management are structured around TanStack Router (`createRootRoute`) in `__root.tsx` [apps/web/src/routes/__root.tsx:63-114].

### Authentication Gates & Initialization
The `beforeLoad` hook evaluates initial server authentication state via `resolveInitialServerAuthGateState()` [apps/web/src/routes/__root.tsx:64-107]. Guest page routes (`/guest`) and hosted pairing flows bypass standard environment connection gates, while authenticated sessions initialize client tracing and desktop snapshot restoration [apps/web/src/routes/__root.tsx:67-103].

### Root Provider Tree
`RootRouteView` wraps all application branches in dual toast providers to ensure toast managers persist across route transitions and error fallback views [apps/web/src/routes/__root.tsx:131-141]:
*   `ToastProvider`: Manages floating global toasts.
*   `AnchoredToastProvider`: Manages targeted or element-anchored notifications.

Sources: [apps/web/src/routes/__root.tsx:1-157]()

---

## 5. Markdown Rendering, Toasts & Tooltips

### Markdown Rendering Pipeline
`ChatMarkdown` renders assistant and user messages using `react-markdown` configured with remark and rehype plugins (`CHAT_MARKDOWN_REMARK_PLUGINS`, `CHAT_MARKDOWN_REHYPE_PLUGINS`) [apps/web/src/components/ChatMarkdown.tsx:19-24]. It resolves file links, incremental markdown parsing [apps/web/src/components/ChatMarkdown.tsx:94-98], inline code span extractions, citation chips, and Mermaid diagrams.

### Toasts Subsystem
The toast notification system (`apps/web/src/components/ui/toast.tsx`) integrates with Base UI's toast manager while implementing event buffering to capture notifications raised before providers mount [apps/web/src/components/ui/toast.tsx:69-97].
*   `createBufferedToastManager`: Wraps `Toast.createToastManager` to queue events when listener counts equal zero, flushing them immediately upon provider subscription [apps/web/src/components/ui/toast.tsx:74-95].
*   `ThreadToastData`: Extended payload supporting thread references (`ScopedThreadRef`), leading icons, expandable sections, and action buttons [apps/web/src/components/ui/toast.tsx:30-63].

### Tooltips
`Tooltip` and `TooltipPopup` are built on Base UI primitives for accessible hover descriptions with shortcut key bindings [apps/web/src/components/ui/tooltip.tsx:1-126].

Sources: [apps/web/src/components/ChatMarkdown.tsx:1-1924](), [apps/web/src/components/ui/toast.tsx:1-97](), [apps/web/src/components/ui/tooltip.tsx:1-126]()

---

## 6. Project Scripts & Open In Pickers

Context pickers allow users to launch external editors, file managers, or project scripts directly from the UI chrome or chat footer.

### OpenInPicker
`OpenInPicker` parses available editor identifiers (`EditorId`) for the current operating system platform and handles remote versus local execution policies [apps/web/src/components/chat/OpenInPicker.tsx:84-241].
*   Resolves brand vs. generic icons for tools like VS Code, Cursor, Zed, JetBrains IDEs, Finder, and File Explorer [apps/web/src/components/chat/OpenInPicker.tsx:87-195].
*   Enforces orchestration operate scopes (`AuthOrchestrationOperateScope`) before dispatching `shellEnvironment.openInEditor` mutations [apps/web/src/components/chat/OpenInPicker.tsx:232-236].

### ProjectScriptsControl
Exposes configured project scripts for execution within the active environment machine.

Sources: [apps/web/src/components/chat/OpenInPicker.tsx:1-241](), [apps/web/src/components/ProjectScriptsControl.tsx]()

---

## 7. Chat Header & Thread Action Menus

### Chat Header
The `ChatHeader` component manages thread identification, breadcrumbs, guest sharing status, and inline title renaming [apps/web/src/components/chat/ChatHeader.tsx:73-176]. Using a `ResizeObserver` and font loading listeners, `ChatHeader` measures workspace breadcrumb elements (`WorkspaceBreadcrumb`) and automatically collapses parent thread titles if horizontal space is constrained [apps/web/src/components/chat/ChatHeader.tsx:122-160].

### Thread Action Menus
Thread action menus (`useThreadActionMenu`, `threadActionMenu.logic.ts`) expose operations such as archiving, pinning, snoozing, forking, and exporting thread summaries, integrating directly with `useThreadActions` hooks and orchestration commands [apps/web/src/hooks/useThreadActions.ts:1-1039].

Sources: [apps/web/src/components/chat/ChatHeader.tsx:1-176](), [apps/web/src/hooks/useThreadActions.ts:1-1038]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/app/DesktopAppActivation.test.ts](apps/desktop/src/app/DesktopAppActivation.test.ts)
- [apps/desktop/src/app/DesktopAppActivation.ts](apps/desktop/src/app/DesktopAppActivation.ts)
- [apps/desktop/src/app/DesktopAppActivationBroker.ts](apps/desktop/src/app/DesktopAppActivationBroker.ts)
- [apps/desktop/src/app/DesktopAppIdentity.test.ts](apps/desktop/src/app/DesktopAppIdentity.test.ts)
- [apps/desktop/src/app/DesktopAppIdentity.ts](apps/desktop/src/app/DesktopAppIdentity.ts)
- [apps/desktop/src/app/DesktopAssets.ts](apps/desktop/src/app/DesktopAssets.ts)
- [apps/desktop/src/app/DesktopExitChildren.test.ts](apps/desktop/src/app/DesktopExitChildren.test.ts)
- [apps/desktop/src/app/DesktopExitChildren.ts](apps/desktop/src/app/DesktopExitChildren.ts)
- [apps/desktop/src/app/DesktopLifecycle.test.ts](apps/desktop/src/app/DesktopLifecycle.test.ts)
- [apps/desktop/src/app/DesktopLifecycle.ts](apps/desktop/src/app/DesktopLifecycle.ts)
- [apps/desktop/src/electron/ElectronApp.test.ts](apps/desktop/src/electron/ElectronApp.test.ts)
- [apps/desktop/src/electron/ElectronApp.ts](apps/desktop/src/electron/ElectronApp.ts)
- [apps/desktop/src/ipc/methods/appActivation.ts](apps/desktop/src/ipc/methods/appActivation.ts)
- [apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts](apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.test.ts](apps/desktop/src/window/DesktopApplicationMenu.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.ts](apps/desktop/src/window/DesktopApplicationMenu.ts)
- [apps/desktop/src/window/DesktopWindow.test.ts](apps/desktop/src/window/DesktopWindow.test.ts)
- [apps/desktop/src/window/DesktopWindow.ts](apps/desktop/src/window/DesktopWindow.ts)

</details>



The Desktop Application package (`apps/desktop`) provides an Electron-based native wrapper around T3Code, targeting macOS, Linux, and Windows [apps/desktop/src/main.ts:1-66](). It unifies the React frontend with a managed Node.js backend server process and native OS capabilities through a secure inter-process communication (IPC) bridge [apps/desktop/src/preload.ts:77-152]().

This page provides a high-level overview of the desktop application architecture. For detailed technical discussions, refer to the child pages:
- [Electron Architecture](#4.1)
- [IPC & Native Integration](#4.2)
- [Auto-Updates & Lifecycle](#4.3)
- [In-App Browser Preview & Snapshots](#4.4)

---

## Purpose and Deployment Model

The Electron wrapper distributes T3Code as a standalone desktop executable while maintaining a shared web frontend codebase (`@t3tools/web`). It delivers native capabilities through several key modules:

- **Native OS Integration:** Integrates native menus via `ElectronMenu.ts`, dialogs via `ElectronDialog.ts`, custom URI protocols via `ElectronProtocol.ts`, power monitoring via `ElectronPowerMonitor.ts`, and safe storage via `ElectronSafeStorage.ts` [apps/desktop/src/main.ts:18-35]().
- **Process Isolation:** Employs a sandboxed renderer process with context isolation and a strictly typed preload bridge (`window.desktopBridge`) defined in `apps/desktop/src/preload.ts` [apps/desktop/src/preload.ts:77-152]().
- **Local Environment Supervision:** Automatically spawns, monitors, and restarts local Node.js backend servers via `DesktopBackendPool.ts`, including specialized handling for WSL (`DesktopWslBackend.ts`) and SSH remote targets [apps/desktop/src/main.ts:46-76]().

For details on bootstrap sequencing, runtime layer composition, and custom protocols, see [Electron Architecture](#4.1).

Sources: [apps/desktop/src/main.ts:18-76](), [apps/desktop/src/preload.ts:77-152]()

---

## Three-Process Architecture

T3Code separates concerns across three distinct operating system processes:

### Desktop Process Model Diagram

```mermaid
graph TD
    subgraph MainProcess["Main Process ('apps/desktop/src/main.ts')"]
        MainEntry["main.ts"] --> DesktopAppService["DesktopApp.ts"]
        DesktopAppService --> DesktopBackendPoolService["DesktopBackendPool.ts"]
        DesktopAppService --> DesktopIpcService["DesktopIpc.ts"]
        DesktopAppService --> ElectronUpdaterService["ElectronUpdater.ts"]
    end
    
    subgraph RendererProcess["Renderer Process ('apps/desktop/src/preload.ts')"]
        DesktopWindowService["DesktopWindow.ts"] --> PreloadScript["preload.ts"]
        PreloadScript --> DesktopBridgeGlobal["window.desktopBridge"]
        DesktopBridgeGlobal --> WebApp["React SPA ('@t3tools/web')"]
    end
    
    subgraph BackendChildProcess["Backend Child Process ('apps/server/src/main.ts')"]
        ServerEntry["ServerEntry.ts"] --> WebSocketHTTPServer["WebSocket & HTTP Server"]
    end
    
    DesktopBackendPoolService -->|"Spawns and monitors"| ServerEntry
    DesktopIpcService -.->|"IPC channels ('apps/desktop/src/ipc/channels.ts')"| PreloadScript
    WebApp -.->|"WebSocket / HTTP RPC"| WebSocketHTTPServer
```

- **Main Process (`apps/desktop/src/main.ts`):** Manages application lifecycle, backend process spawning via `DesktopBackendPool.ts`, auto-updates via `ElectronUpdater.ts`, and native window creation via `DesktopWindow.ts` [apps/desktop/src/main.ts:18-46]().
- **Renderer Process (`apps/desktop/src/preload.ts`):** Hosts the Chromium-rendered React UI. It interacts with the main process exclusively via typed IPC methods exposed on `window.desktopBridge` [apps/desktop/src/preload.ts:77-152]().
- **Backend Child Process (`apps/server/src/main.ts`):** A spawned Node.js instance running Effect-based server services, orchestration engines, and WebSocket RPC routing [apps/desktop/src/main.ts:46-52]().

Sources: [apps/desktop/src/main.ts:18-52](), [apps/desktop/src/preload.ts:77-152]()

---

### Main Process Responsibilities

The Electron main process is structured using Effect dependency injection layers. Key responsibilities include:

| Subsystem | Core Module / Service | Description |
| :--- | :--- | :--- |
| **Lifecycle & Shutdown** | `DesktopLifecycle.ts` [apps/desktop/src/main.ts:50]() | Coordinates startup sequences, window focus, and graceful shutdown holds [apps/desktop/src/main.ts:50](). |
| **Backend Pool** | `DesktopBackendPool.ts` [apps/desktop/src/main.ts:46]() | Spawns, health-checks, and restarts local or WSL backend instances [apps/desktop/src/main.ts:46](). |
| **IPC Broker** | `DesktopIpc.ts` [apps/desktop/src/main.ts:25]() & `DesktopIpcHandlers.ts` [apps/desktop/src/ipc/DesktopIpcHandlers.ts]() | Registers synchronous and asynchronous IPC channels [apps/desktop/src/ipc/DesktopIpcHandlers.ts](). |
| **Updates** | `ElectronUpdater.ts` [apps/desktop/src/main.ts:34]() | Interfaces with `electron-updater` for release checks and differential downloads [apps/desktop/src/main.ts:34](). |
| **Application Identity** | `DesktopAppIdentity.ts` [apps/desktop/src/main.ts:39]() | Manages application branding, user data paths, and Electron's `app` module settings [apps/desktop/src/main.ts:39](). |
| **Application Menu** | `DesktopApplicationMenu.ts` [apps/desktop/src/main.ts:43]() | Configures the native application menu, handling actions like "Check for Updates" and "Settings" [apps/desktop/src/main.ts:43](). |

For details on security boundaries and context isolation, see [IPC & Native Integration](#4.2).

Sources: [apps/desktop/src/main.ts:25-52](), [apps/desktop/src/ipc/DesktopIpcHandlers.ts]()

---

## Backend Process Lifecycle Management

The main process manages the lifecycle of the Node.js backend server through `DesktopBackendPool.ts` [apps/desktop/src/main.ts:46]() and coordinates window exposure via `DesktopWindow.ts` [apps/desktop/src/window/DesktopWindow.ts:122-147]().

### Backend Lifecycle Sequence

```mermaid
sequenceDiagram
    participant MainProcess as "Main Process ('main.ts')"
    participant BackendPool as "Backend Pool ('DesktopBackendPool.ts')"
    participant ChildServer as "Backend Node Process ('apps/server')"
    participant WindowService as "Window Manager ('DesktopWindow.ts')"

    MainProcess->>BackendPool: "Initialize environment layers"
    BackendPool->>ChildServer: "Spawn child process (Node.js/WSL/SSH)"
    Note over ChildServer: "Server initializes Effect layers & binds port"
    ChildServer-->>BackendPool: "Report readiness & httpBaseUrl"
    BackendPool->>WindowService: "handleBackendReady(httpBaseUrl)"
    WindowService->>WindowService: "createMainIfBackendReady()"
    WindowService->>MainProcess: "Reveal primary BrowserWindow"

    alt Application Shutdown
        MainProcess->>WindowService: "Flush window bounds and state"
        WindowService->>BackendPool: "Terminate backend instances"
        BackendPool->>ChildServer: "SIGTERM / process exit"
        ChildServer-->>BackendPool: "Process exited"
        BackendPool-->>MainProcess: "Shutdown complete, exit app"
    end
```
Sources: [apps/desktop/src/main.ts:46](), [apps/desktop/src/window/DesktopWindow.ts:122-147]()

For details on process failure recovery, restart strategies, and WSL integration, see [Electron Architecture](#4.1).

Sources: [apps/desktop/src/main.ts:46](), [apps/desktop/src/window/DesktopWindow.ts:122-147]()

---

## Network Exposure and Preview System

The desktop app bridges native UI capabilities with advanced developer tooling:
- **Server Exposure:** Managed via `DesktopServerExposure.ts` [apps/desktop/src/main.ts:54]() and `DesktopNetworkInterfaces.ts` [apps/desktop/src/main.ts:48]() to control local bindings and Tailscale serve integrations [apps/desktop/src/main.ts:48,54]().
- **In-App Browser Preview:** Managed via `Manager.ts` [apps/desktop/src/main.ts:73]() and `BrowserSession.ts` [apps/desktop/src/main.ts:71]() to host interactive tabs, Playwright runtimes, and element pickers inside Electron views [apps/desktop/src/main.ts:71-73]().

For details on preview tabs, navigation, recording, and native window snapshot helpers, see [In-App Browser Preview & Snapshots](#4.4).

Sources: [apps/desktop/src/main.ts:48-73]()

---

## Centralized Logging and Observability

Observability across the main process, renderer, and backend child process is centralized via `DesktopObservability.ts` [apps/desktop/src/main.ts:53](). Correlated logging and error reporting ensure robust debugging during auto-updates and remote environment connections.

For auto-update mechanics and release channels, see [Auto-Updates & Lifecycle](#4.3).

Sources: [apps/desktop/src/main.ts:53]()

---

## Child Pages

- [Electron Architecture](#4.1) — Three-process model, process lifecycle, backend spawn/restart, custom protocols, `userData` paths, and runtime composition.
- [IPC & Native Integration](#4.2) — IPC handlers, `desktopBridge` API, context isolation via preload, native dialogs/menus, and security boundaries.
- [Auto-Updates & Lifecycle](#4.3) — `electron-updater` integration, update state machine, differential downloads, and UI update state synchronization.
- [In-App Browser Preview & Snapshots](#4.4) — Browser sessions, tabs, navigation, Playwright runtime, native snapshot helpers, and web preview store.

Sources: [apps/desktop/src/main.ts:1-79](), [apps/desktop/src/preload.ts:1-152]()

---

# Page: Electron Architecture

# Electron Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/app/DesktopApp.test.ts](apps/desktop/src/app/DesktopApp.test.ts)
- [apps/desktop/src/app/DesktopApp.ts](apps/desktop/src/app/DesktopApp.ts)
- [apps/desktop/src/app/DesktopAppActivation.test.ts](apps/desktop/src/app/DesktopAppActivation.test.ts)
- [apps/desktop/src/app/DesktopAppActivation.ts](apps/desktop/src/app/DesktopAppActivation.ts)
- [apps/desktop/src/app/DesktopAppActivationBroker.ts](apps/desktop/src/app/DesktopAppActivationBroker.ts)
- [apps/desktop/src/app/DesktopAppIdentity.test.ts](apps/desktop/src/app/DesktopAppIdentity.test.ts)
- [apps/desktop/src/app/DesktopAppIdentity.ts](apps/desktop/src/app/DesktopAppIdentity.ts)
- [apps/desktop/src/app/DesktopAssets.ts](apps/desktop/src/app/DesktopAssets.ts)
- [apps/desktop/src/app/DesktopExitChildren.test.ts](apps/desktop/src/app/DesktopExitChildren.test.ts)
- [apps/desktop/src/app/DesktopExitChildren.ts](apps/desktop/src/app/DesktopExitChildren.ts)
- [apps/desktop/src/app/DesktopLifecycle.test.ts](apps/desktop/src/app/DesktopLifecycle.test.ts)
- [apps/desktop/src/app/DesktopLifecycle.ts](apps/desktop/src/app/DesktopLifecycle.ts)
- [apps/desktop/src/app/DesktopObservability.test.ts](apps/desktop/src/app/DesktopObservability.test.ts)
- [apps/desktop/src/app/DesktopObservability.ts](apps/desktop/src/app/DesktopObservability.ts)
- [apps/desktop/src/backend/DesktopBackendConfiguration.test.ts](apps/desktop/src/backend/DesktopBackendConfiguration.test.ts)
- [apps/desktop/src/backend/DesktopBackendConfiguration.ts](apps/desktop/src/backend/DesktopBackendConfiguration.ts)
- [apps/desktop/src/backend/DesktopBackendManager.test.ts](apps/desktop/src/backend/DesktopBackendManager.test.ts)
- [apps/desktop/src/backend/DesktopBackendManager.ts](apps/desktop/src/backend/DesktopBackendManager.ts)
- [apps/desktop/src/backend/DesktopBackendPool.test.ts](apps/desktop/src/backend/DesktopBackendPool.test.ts)
- [apps/desktop/src/backend/DesktopBackendPool.ts](apps/desktop/src/backend/DesktopBackendPool.ts)
- [apps/desktop/src/electron/ElectronApp.test.ts](apps/desktop/src/electron/ElectronApp.test.ts)
- [apps/desktop/src/electron/ElectronApp.ts](apps/desktop/src/electron/ElectronApp.ts)
- [apps/desktop/src/ipc/methods/appActivation.ts](apps/desktop/src/ipc/methods/appActivation.ts)
- [apps/desktop/src/shell/DesktopShellEnvironment.test.ts](apps/desktop/src/shell/DesktopShellEnvironment.test.ts)
- [apps/desktop/src/shell/DesktopShellEnvironment.ts](apps/desktop/src/shell/DesktopShellEnvironment.ts)
- [apps/desktop/src/telemetry/DesktopRendererHistory.ts](apps/desktop/src/telemetry/DesktopRendererHistory.ts)
- [apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts](apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.test.ts](apps/desktop/src/window/DesktopApplicationMenu.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.ts](apps/desktop/src/window/DesktopApplicationMenu.ts)
- [apps/desktop/src/window/DesktopWindow.test.ts](apps/desktop/src/window/DesktopWindow.test.ts)
- [apps/desktop/src/window/DesktopWindow.ts](apps/desktop/src/window/DesktopWindow.ts)
- [apps/desktop/src/wsl/DesktopWslBackend.test.ts](apps/desktop/src/wsl/DesktopWslBackend.test.ts)
- [apps/desktop/src/wsl/DesktopWslEnvironment.test.ts](apps/desktop/src/wsl/DesktopWslEnvironment.test.ts)
- [apps/desktop/src/wsl/DesktopWslEnvironment.ts](apps/desktop/src/wsl/DesktopWslEnvironment.ts)
- [apps/server/src/cli/auth.ts](apps/server/src/cli/auth.ts)
- [apps/server/src/cli/config.test.ts](apps/server/src/cli/config.test.ts)
- [apps/server/src/cli/config.ts](apps/server/src/cli/config.ts)
- [apps/server/src/cli/pair.test.ts](apps/server/src/cli/pair.test.ts)
- [apps/server/src/cli/pair.ts](apps/server/src/cli/pair.ts)
- [apps/server/src/config.ts](apps/server/src/config.ts)
- [apps/server/src/environment/ServerEnvironment.test.ts](apps/server/src/environment/ServerEnvironment.test.ts)
- [apps/server/src/os-jank.test.ts](apps/server/src/os-jank.test.ts)
- [apps/server/src/os-jank.ts](apps/server/src/os-jank.ts)
- [apps/server/src/serverLogger.test.ts](apps/server/src/serverLogger.test.ts)
- [apps/server/src/serverLogger.ts](apps/server/src/serverLogger.ts)
- [docs/operations/observability.md](docs/operations/observability.md)
- [packages/contracts/src/desktopBootstrap.ts](packages/contracts/src/desktopBootstrap.ts)
- [packages/shared/src/observability.test.ts](packages/shared/src/observability.test.ts)
- [packages/shared/src/observability.ts](packages/shared/src/observability.ts)
- [packages/shared/src/shell.test.ts](packages/shared/src/shell.test.ts)
- [packages/shared/src/shell.ts](packages/shared/src/shell.ts)

</details>



## Purpose and Scope
This page covers section 4.1 of the T3Code codebase documentation, detailing the Electron desktop application's multi-process architecture [apps/desktop/src/app/DesktopApp.ts:1-167](). It explains the three-process model (main, renderer, backend child), process lifecycles, backend spawn and restart logic, custom protocol implementation, `userData` directory paths, the bootstrap sequence, runtime layer composition, window management with quit hold features, and shell environment resolution.

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167]()

---

## Three-Process Model

T3Code employs a robust three-process Electron architecture structured via Effect services to enforce strict modular isolation and resource lifecycle management:

1.  **Main Process (Electron Main)**
    Hosted in Node.js, it manages application lifecycle events, instantiates and controls application windows, spawns and monitors the backend server child processes, registers custom protocol handlers (`t3code://`), and coordinates native IPC endpoints [apps/desktop/src/app/DesktopApp.ts:1-167]().

2.  **Renderer Process (Chromium)**
    Runs the sandboxed React frontend UI (`@t3tools/web`), exposing a secure API boundary via `contextBridge` in the preload script [apps/desktop/src/window/DesktopWindow.ts:1-171]() and communicating asynchronously with the main process window.

3.  **Backend Child Process (Node.js)**
    Executes the local AI code server instance, handling WebSocket RPC Effect streaming, agent orchestration, VCS integration, and node-pty terminal emulation. It is spawned, tracked, and restarted by the main process pool [apps/desktop/src/app/DesktopApp.ts:1-167]() [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]().

### Diagram: Process Responsibilities and Code Entities

```mermaid
graph TB
  subgraph MainProcess["Main Process (Node.js / Electron)"]
    mainApp["apps/desktop/src/app/DesktopApp.ts"]
    desktopWindow["apps/desktop/src/window/DesktopWindow.ts"]
    desktopBackendPool["apps/desktop/src/backend/DesktopBackendPool.ts"]
  end

  subgraph RendererProcess["Renderer Process (Chromium)"]
    reactUI["React Frontend Application"]
  end

  subgraph BackendChildProcess["Backend Child Process (Node.js)"]
    desktopShellEnv["apps/desktop/src/shell/DesktopShellEnvironment.ts"]
    desktopBackendConfig["apps/desktop/src/backend/DesktopBackendConfiguration.ts"]
  end

  mainApp --> desktopWindow
  mainApp --> desktopBackendPool
  desktopBackendPool --> desktopShellEnv
  desktopBackendPool --> desktopBackendConfig
  desktopWindow --> reactUI
  reactUI -.-> desktopWindow
```

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167](), [apps/desktop/src/window/DesktopWindow.ts:1-171](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:1-192](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]()

#### Process Responsibilities Table

| Process Model | Responsibility Summary | Code Entities |
|---|---|---|
| **Main** | Lifecycle, window orchestration, native integrations, process supervision | `apps/desktop/src/app/DesktopApp.ts`, `apps/desktop/src/window/DesktopWindow.ts` |
| **Renderer** | UI presentation, sandboxed execution, secure IPC bridge | `apps/desktop/src/window/DesktopWindow.ts`, `apps/desktop/src/app/DesktopApp.ts` |
| **Backend** | AI coding assistant server, Effect RPC, local environment management | `apps/desktop/src/backend/DesktopBackendConfiguration.ts`, `apps/desktop/src/shell/DesktopShellEnvironment.ts` |

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167](), [apps/desktop/src/window/DesktopWindow.ts:1-171](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:1-192](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]()

---

## Main Process Lifecycle & Bootstrap Sequence

The main process coordinates startup sequencing through an Effect-driven runtime layer.

### Bootstrap Steps and Backend Spawn

1.  **Port Selection**
    The main process resolves a TCP port and start configuration for the backend server via `resolveDesktopBackendPort` in `DesktopApp`, checking overrides or scanning interfaces [apps/desktop/src/app/DesktopApp.ts:87-121]().

2.  **Server Exposure Configuration**
    `DesktopServerExposure` establishes binding modes (loopback vs. network-accessible) and configures Tailscale serve integrations if enabled [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]().

3.  **Backend Pool Initialization**
    `DesktopBackendPool` spawns the primary backend worker process using node execution options, piping file descriptors for telemetry and startup bootstrap packets [apps/desktop/src/app/DesktopApp.ts:1-167]().

4.  **Window Activation**
    The main window creation is deferred until the backend emits an active HTTP base URL, at which point the application window reveals the Chromium viewport [apps/desktop/src/window/DesktopWindow.ts:1-171]().

### Diagram: Main Bootstrap Sequence

```mermaid
sequenceDiagram
    participant MainApp as "apps/desktop/src/app/DesktopApp.ts"
    participant DesktopBackendPool as "DesktopBackendPool"
    participant DesktopWindow as "apps/desktop/src/window/DesktopWindow.ts"
    participant ElectronApp as "apps/desktop/src/electron/ElectronApp.ts"

    MainApp->>DesktopBackendPool: "startBackend()"
    DesktopBackendPool-->>MainApp: "backendReadyEvent"
    MainApp->>DesktopWindow: "createMainIfBackendReady()"
    DesktopWindow->>ElectronApp: "createBrowserWindow()"
    ElectronApp-->>DesktopWindow: "BrowserWindow instance"
    DesktopWindow-->>MainApp: "Main window created"
```

Sources: [apps/desktop/src/app/DesktopApp.ts:87-121](), [apps/desktop/src/window/DesktopWindow.ts:1-171](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]()

---

## Backend Child Process Management

Backend instances are managed inside a supervised process pool [apps/desktop/src/app/DesktopApp.ts:1-167]().

-   **Spawn Configuration**: Resolves executables, handling development mode paths or packaged distribution assets [apps/desktop/src/backend/DesktopBackendConfiguration.ts:172-184]().
-   **Health Checks & Restarts**: Crashes trigger automated restarts through Effect error boundaries, and graceful tear-downs ensure worker termination with strict timeouts [apps/desktop/src/app/DesktopApp.ts:1-167]().
-   **Environment Scrubbing**: Prevents leaking sensitive user-space variables while injecting required desktop tokens and telemetry bindings [apps/desktop/src/shell/DesktopShellEnvironment.ts:99-126]().

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:172-184](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:99-126]()

---

## Custom Protocol & User Data Paths

-   **Custom URI Scheme**: Registers custom protocols via internal electron handlers to support deep linking and OAuth redirects [apps/desktop/src/app/DesktopApp.ts:1-167]().
-   **User Data Layout**: Resolves configuration and state directories following Electron conventions, with fallback paths for legacy local storage upgrades [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]().
-   **Branding Metadata**: Surfaces stage labels across processes to correctly style native menus, tray icons, and about panels [apps/desktop/src/app/DesktopApp.ts:1-167]().

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:1-184]()

---

## Renderer Process & IPC Bridge

Communication between the renderer UI and main process is fully isolated and typed.

-   **Preload Isolation**: Exposes secure APIs via `contextBridge`, restricting direct Node.js access in Chromium [apps/desktop/src/window/DesktopWindow.ts:1-171]().
-   **Authentication & State Integration**: Integrates native passkey bridges for identity management directly in the desktop layer [apps/desktop/src/window/DesktopWindow.ts:1-171]().
-   **Channel Contracts**: IPC messages adhere to strict schemas defined in contracts covering dialogs, window controls, state persistence, and snapshot tools [packages/shared/src/shell.ts:1-14]().

Sources: [apps/desktop/src/window/DesktopWindow.ts:1-171](), [packages/shared/src/shell.ts:1-14]()

---

## Runtime Layer Composition

The desktop application composes its dependency graph using Effect `Layer` constructs in `apps/desktop/src/app/DesktopApp.ts`:

-   `layerElectron`: Merges native Electron service bindings (`ElectronApp`, `ElectronDialog`, `ElectronMenu`) [apps/desktop/src/app/DesktopApp.ts:1-167]().
-   `layerDesktopFoundation`: Provides settings, storage, state management, and observability [apps/desktop/src/app/DesktopApp.ts:1-167]().

Sources: [apps/desktop/src/app/DesktopApp.ts:1-167]()

---

## Window Management & Quit Hold

Window behavior, zoom controls, and the exit confirmation lifecycle are controlled via window and application menu managers [apps/desktop/src/window/DesktopWindow.ts:1-171]().

-   **Quit Shortcut Handling**: Intercepts shortcut confirmation modes before terminating [apps/desktop/src/window/DesktopWindow.ts:43-43]().
-   **Zoom Scoping**: Routes window-level zooming directly through `webContents` to prevent embedded preview views from overriding main application scale factors [apps/desktop/src/window/DesktopWindow.ts:143-143]().

Sources: [apps/desktop/src/window/DesktopWindow.ts:43-43](), [apps/desktop/src/window/DesktopWindow.ts:143-143]()

---

## Shell Environment Integration

Child processes and terminal sessions inherit properly resolved user shell environments:
-   Resolves login shell `PATH` variables to prevent PATH stripping typical of GUI-launched applications on macOS and Linux [packages/shared/src/shell.ts:135-141]().
-   Handles Windows PowerShell execution profiles and environment injections securely [apps/desktop/src/shell/DesktopShellEnvironment.ts:99-127]().

Sources: [packages/shared/src/shell.ts:135-141](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:99-127]()

---

# Page: IPC & Native Integration

# IPC & Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/electron/ElectronAudio.test.ts](apps/desktop/src/electron/ElectronAudio.test.ts)
- [apps/desktop/src/electron/ElectronAudio.ts](apps/desktop/src/electron/ElectronAudio.ts)
- [apps/desktop/src/ipc/DesktopIpcHandlers.ts](apps/desktop/src/ipc/DesktopIpcHandlers.ts)
- [apps/desktop/src/ipc/channels.ts](apps/desktop/src/ipc/channels.ts)
- [apps/desktop/src/ipc/methods/preview.ts](apps/desktop/src/ipc/methods/preview.ts)
- [apps/desktop/src/ipc/methods/window.test.ts](apps/desktop/src/ipc/methods/window.test.ts)
- [apps/desktop/src/ipc/methods/window.ts](apps/desktop/src/ipc/methods/window.ts)
- [apps/desktop/src/preload.ts](apps/desktop/src/preload.ts)
- [apps/desktop/src/preview/Manager.test.ts](apps/desktop/src/preview/Manager.test.ts)
- [apps/desktop/src/preview/Manager.ts](apps/desktop/src/preview/Manager.ts)
- [apps/web/src/browser/HostedBrowserWebview.tsx](apps/web/src/browser/HostedBrowserWebview.tsx)
- [apps/web/src/browser/browserViewportLayout.test.ts](apps/web/src/browser/browserViewportLayout.test.ts)
- [apps/web/src/browser/browserViewportLayout.ts](apps/web/src/browser/browserViewportLayout.ts)
- [apps/web/src/components/preview/PreviewChromeRow.tsx](apps/web/src/components/preview/PreviewChromeRow.tsx)
- [apps/web/src/components/preview/PreviewView.browser.test.tsx](apps/web/src/components/preview/PreviewView.browser.test.tsx)
- [apps/web/src/components/preview/PreviewView.tsx](apps/web/src/components/preview/PreviewView.tsx)
- [apps/web/src/components/preview/previewEmptyStateLogic.ts](apps/web/src/components/preview/previewEmptyStateLogic.ts)
- [apps/web/src/components/settings/MicrophoneTest.tsx](apps/web/src/components/settings/MicrophoneTest.tsx)
- [apps/web/src/speech/browserPcmCapture.browser.test.ts](apps/web/src/speech/browserPcmCapture.browser.test.ts)
- [apps/web/src/speech/browserPcmCapture.ts](apps/web/src/speech/browserPcmCapture.ts)
- [apps/web/src/speech/requestMicrophone.test.ts](apps/web/src/speech/requestMicrophone.test.ts)
- [apps/web/src/speech/requestMicrophone.ts](apps/web/src/speech/requestMicrophone.ts)
- [packages/contracts/src/ipc.ts](packages/contracts/src/ipc.ts)

</details>



This page describes the Electron IPC boundary used to expose desktop capabilities to the renderer. It focuses on the channel catalog, the `desktopBridge` preload API, native-integration entry points, security boundaries, preview IPC bridging, and the web context-menu fallback. 

For the WebSocket RPC path between the frontend and backend, see [Frontend-Backend Communication](2.3). For the wider Electron process model, see [Electron Architecture](4.1).

Sources: [apps/desktop/src/main.ts:25-35](), [apps/desktop/src/preload.ts:10-13](), [apps/desktop/src/ipc/channels.ts:1-98]()

---

## IPC Communication Channels Overview

The main process composes `DesktopIpc.layer(Electron.ipcMain)` into `layerElectron`, alongside Electron services such as `ElectronDialog`, `ElectronMenu`, `ElectronShell`, and `ElectronWindow` [apps/desktop/src/main.ts:27-35]()[apps/desktop/src/main.ts:128-140](). The `DesktopIpc` handler infrastructure manages bidirectional messaging and invokes effectful services in the main process.

The preload script imports Electron’s `contextBridge` and `ipcRenderer`, exposing a curated `window.desktopBridge` object. Methods use synchronous `sendSync` for immediate reads, `invoke` for asynchronous request/response operations, and event listeners for notifications [apps/desktop/src/preload.ts:10-13]()[apps/desktop/src/preload.ts:76-120]().

### Key Components

| Component | Role in Codebase |
|---|---|
| `DesktopIpc.layer` | Registers IPC main handlers in the Electron layer using `Electron.ipcMain` [apps/desktop/src/main.ts:128-140](). |
| `channels.ts` | Declares string constants for desktop IPC channels (settings, snapshots, SSH, preview, etc.) [apps/desktop/src/ipc/channels.ts:1-98](). |
| `preload.ts` | Implements `contextBridge.exposeInMainWorld` to bridge renderer calls to `ipcRenderer` [apps/desktop/src/preload.ts:10-13]()[apps/desktop/src/preload.ts:76-151](). |
| `packages/contracts/src/ipc.ts` | Defines Effect schemas and TypeScript types for IPC messages, context menus, and statuses [packages/contracts/src/ipc.ts:24-96](). |
| `preview.ts` (IPC methods) | Implements main-process handlers for preview tabs, webviews, navigation, and zooming under `apps/desktop/src/ipc/methods/preview.ts` [apps/desktop/src/ipc/methods/preview.ts:43-183](). |

### IPC Flow: Code Entities and Routing

```mermaid
flowchart LR
  Renderer["HostedBrowserWebview.tsx"]
  Bridge["preload.ts contextBridge.exposeInMainWorld"]
  RendererIpc["ipcRenderer.invoke or sendSync"]
  ChannelNames["channels.ts channel constants"]
  MainIpc["DesktopIpcHandlers.ts ipc.handle"]
  PreviewHandlers["preview.ts handlers"]
  PreviewManager["Manager.ts PreviewManager"]

  Renderer --> Bridge
  Bridge --> RendererIpc
  RendererIpc --> ChannelNames
  ChannelNames --> MainIpc
  MainIpc --> PreviewHandlers
  PreviewHandlers --> PreviewManager
```

Sources: [apps/desktop/src/main.ts:128-140](), [apps/desktop/src/preload.ts:10-13](), [apps/desktop/src/preload.ts:76-120](), [apps/desktop/src/ipc/channels.ts:1-98](), [apps/desktop/src/ipc/methods/preview.ts:43-183](), [apps/desktop/src/ipc/DesktopIpcHandlers.ts:1-184]()

---

## Channel Catalog and Request Patterns

Channel names use the `desktop:` prefix and are organized into functional namespaces inside `apps/desktop/src/ipc/channels.ts` [apps/desktop/src/ipc/channels.ts:1-98](). 

The preload leverages three core interaction patterns:
- **Synchronous reads:** `getAppBranding`, `getRelayTelemetryEnabled`, `getSystemLocale`, and local environment status reads use `ipcRenderer.sendSync` [apps/desktop/src/preload.ts:76-86]()[apps/desktop/src/preload.ts:101-116]().
- **Request/response calls:** Settings updates, snapshot actions, SSH tunneling configuration, and preview methods use `ipcRenderer.invoke` [apps/desktop/src/preload.ts:118-141]().
- **Event subscriptions:** `onNotificationBadgeClear`, `onTrackpadScrollBegin`, and `onTrackpadScrollEnd` register listeners and return cleanup callbacks [apps/desktop/src/preload.ts:88-99]().

### Representative Channel Families

| Channel Family | Example Constants | Preload & Handler Behavior |
|---|---|---|
| Dialog & Menu | `PICK_FOLDER_CHANNEL`, `CONTEXT_MENU_CHANNEL` | Invokes native dialog pickers or context menu builders [apps/desktop/src/ipc/channels.ts:1-8](). |
| Settings & Environment | `GET_CLIENT_SETTINGS_CHANNEL`, `SET_CLIENT_SETTINGS_CHANNEL` | Exposes client settings persistence through `DesktopClientSettings` [apps/desktop/src/preload.ts:122-124](). |
| Snapshot | `GET_SNAP_SHOT_STATE_CHANNEL`, `READ_SNAP_SHOT_CHANNEL` | Manages screenshot and window capture state [packages/contracts/src/ipc.ts:110-193]()[apps/desktop/src/preload.ts:125-142](). |
| SSH | `ENSURE_SSH_ENVIRONMENT_CHANNEL`, `SSH_PASSWORD_PROMPT_CHANNEL` | Establishes remote SSH environments and handles prompt cancellations [apps/desktop/src/preload.ts:60-75]()[apps/desktop/src/preload.ts:143-151](). |
| Preview | `PREVIEW_CREATE_TAB_CHANNEL`, `PREVIEW_NAVIGATE_CHANNEL` | Controls guest webviews and tab lifecycles via `PreviewManager` [apps/desktop/src/ipc/channels.ts:78-98]()[apps/desktop/src/ipc/methods/preview.ts:62-183](). |

Sources: [apps/desktop/src/ipc/channels.ts:1-98](), [apps/desktop/src/preload.ts:60-151](), [apps/desktop/src/ipc/methods/preview.ts:62-183]()

---

## Context Isolation and `desktopBridge`

The preload script enforces context isolation by utilizing `contextBridge.exposeInMainWorld` to inject `window.desktopBridge` [apps/desktop/src/preload.ts:10-13]()[apps/desktop/src/preload.ts:76-151](). It never exposes raw Electron modules or `ipcRenderer` directly to the web renderer.

Boundary data normalization and validation examples:
- **Branding:** `getAppBranding` verifies that the synchronous IPC payload is an object before returning it to client components [apps/desktop/src/preload.ts:76-82]().
- **Type Guards:** `getLocalEnvironmentBootstraps` validates that return values conform to arrays, defaulting safely on mismatch [apps/desktop/src/preload.ts:109-115]().
- **Error Unwrapping:** `ensureSshEnvironment` intercepts tagged results such as `SSH_PASSWORD_PROMPT_CANCELLED_RESULT` and rejects the promise with a localized error message [apps/desktop/src/preload.ts:59-73]().

Sources: [apps/desktop/src/preload.ts:10-13](), [apps/desktop/src/preload.ts:59-151]()

---

## Native Dialogs, Menus, and Security Boundaries

The main process composes `ElectronDialog`, `ElectronMenu`, `ElectronSafeStorage`, and `ElectronShell` [apps/desktop/src/main.ts:27-35](). Context menus are strongly typed via `ContextMenuItem` interfaces and validated at runtime using `ContextMenuItemSchema` [packages/contracts/src/ipc.ts:24-66]().

```mermaid
flowchart TD
  Contract["packages/contracts/src/ipc.ts ContextMenuItemSchema"]
  IpcLayer["apps/desktop/src/ipc/DesktopIpc.ts"]
  MenuModule["apps/desktop/src/electron/ElectronMenu.ts"]
  NativeMenu["Electron.Menu buildFromTemplate"]

  Contract --> IpcLayer
  IpcLayer --> MenuModule
  MenuModule --> NativeMenu
```

Sources: [apps/desktop/src/main.ts:27-35](), [packages/contracts/src/ipc.ts:24-66](), [apps/desktop/src/ipc/channels.ts:1-98]()

---

## Preview IPC Bridging

The preview subsystem enables rich in-app browser tabs and automation. Handlers defined in `apps/desktop/src/ipc/methods/preview.ts` route requests directly to `PreviewManager.PreviewManager` [apps/desktop/src/ipc/methods/preview.ts:43-183]().

Key preview RPC channels and their corresponding `PreviewManager` operations:
- `PREVIEW_CREATE_TAB_CHANNEL` -> `manager.createTab(tabId, options)` [apps/desktop/src/ipc/methods/preview.ts:79-92]()
- `PREVIEW_NAVIGATE_CHANNEL` -> `manager.navigate(tabId, url)` [apps/desktop/src/ipc/methods/preview.ts:114-122]()
- `PREVIEW_REGISTER_WEBVIEW_CHANNEL` -> `manager.registerWebview(tabId, webContentsId)` [apps/desktop/src/ipc/methods/preview.ts:104-112]()
- `PREVIEW_ZOOM_IN_CHANNEL` / `PREVIEW_ZOOM_OUT_CHANNEL` -> `manager.zoomIn(tabId)` / `manager.zoomOut(tabId)` [apps/desktop/src/ipc/methods/preview.ts:177-186]()

Event forwarding subscriptions (`installEventForwarding`) broadcast state changes, recording inputs, pointer events, and link openings from `PreviewManager` to all connected windows using `electronWindow.sendAll` [apps/desktop/src/ipc/methods/preview.ts:47-67]().

```mermaid
flowchart LR
  HostedView["HostedBrowserWebview.tsx"]
  PreloadBridge["preload.ts desktopBridge.preview"]
  PreviewMethod["preview.ts IPC Method Handlers"]
  Manager["Manager.ts PreviewManager Service"]

  HostedView --> PreloadBridge
  PreloadBridge --> PreviewMethod
  PreviewMethod --> Manager
```

Sources: [apps/desktop/src/ipc/methods/preview.ts:43-183](), [apps/desktop/src/preview/Manager.ts:1-120](), [apps/web/src/browser/HostedBrowserWebview.tsx:1-122]()

---

## Context-Menu Fallback in Web

When running outside Electron (e.g., in browser-only web deployments), context menus fall back to `apps/web/src/contextMenuFallback.ts` [apps/web/src/contextMenuFallback.ts:1-5](). The fallback utilizes `ICON_PATHS` and `createIconElement` to render SVG DOM nodes matching the standard menu item schema (`ContextMenuItem`) [packages/contracts/src/ipc.ts:24-34]()[apps/web/src/contextMenuFallback.ts:144-171]().

```mermaid
flowchart LR
  MenuContract["packages/contracts/src/ipc.ts ContextMenuItem"]
  FallbackModule["apps/web/src/contextMenuFallback.ts"]
  IconMap["ICON_PATHS"]
  SvgBuilder["createIconElement"]

  MenuContract --> FallbackModule
  FallbackModule --> IconMap
  IconMap --> SvgBuilder
```

Sources: [packages/contracts/src/ipc.ts:24-34](), [apps/web/src/contextMenuFallback.ts:1-5](), [apps/web/src/contextMenuFallback.ts:144-171]()

---

# Page: Auto-Updates & Lifecycle

# Auto-Updates & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/app/DesktopStartupRecovery.test.ts](apps/desktop/src/app/DesktopStartupRecovery.test.ts)
- [apps/desktop/src/app/DesktopStartupRecovery.ts](apps/desktop/src/app/DesktopStartupRecovery.ts)
- [apps/desktop/src/app/DesktopWebLinks.test.ts](apps/desktop/src/app/DesktopWebLinks.test.ts)
- [apps/desktop/src/app/DesktopWebLinks.ts](apps/desktop/src/app/DesktopWebLinks.ts)
- [apps/desktop/src/telemetry/DesktopTelemetryPublisher.ts](apps/desktop/src/telemetry/DesktopTelemetryPublisher.ts)
- [apps/desktop/src/updates/DesktopRemoteUpdates.test.ts](apps/desktop/src/updates/DesktopRemoteUpdates.test.ts)
- [apps/desktop/src/updates/DesktopRemoteUpdates.ts](apps/desktop/src/updates/DesktopRemoteUpdates.ts)
- [apps/desktop/src/updates/DesktopUpdates.test.ts](apps/desktop/src/updates/DesktopUpdates.test.ts)
- [apps/desktop/src/updates/DesktopUpdates.ts](apps/desktop/src/updates/DesktopUpdates.ts)
- [apps/desktop/src/updates/releaseNotes.test.ts](apps/desktop/src/updates/releaseNotes.test.ts)
- [apps/desktop/src/updates/releaseNotes.ts](apps/desktop/src/updates/releaseNotes.ts)
- [apps/desktop/src/updates/updatesTestHarness.ts](apps/desktop/src/updates/updatesTestHarness.ts)
- [apps/server/src/desktopUpdate/DesktopAppUpdate.test.ts](apps/server/src/desktopUpdate/DesktopAppUpdate.test.ts)
- [apps/server/src/desktopUpdate/DesktopAppUpdate.ts](apps/server/src/desktopUpdate/DesktopAppUpdate.ts)
- [apps/server/src/preview/DesktopBrowserChannel.test.ts](apps/server/src/preview/DesktopBrowserChannel.test.ts)
- [apps/server/src/preview/DesktopBrowserChannel.ts](apps/server/src/preview/DesktopBrowserChannel.ts)
- [apps/server/src/resourceTelemetry/DesktopTelemetryReceiver.ts](apps/server/src/resourceTelemetry/DesktopTelemetryReceiver.ts)
- [apps/web/src/components/ProviderUpdatesAction.browser.test.tsx](apps/web/src/components/ProviderUpdatesAction.browser.test.tsx)
- [apps/web/src/components/ProviderUpdatesAction.tsx](apps/web/src/components/ProviderUpdatesAction.tsx)
- [apps/web/src/components/ServerUpdateAction.tsx](apps/web/src/components/ServerUpdateAction.tsx)
- [apps/web/src/components/chat/useAutoBalanceUpdateBanner.tsx](apps/web/src/components/chat/useAutoBalanceUpdateBanner.tsx)
- [apps/web/src/components/settings/UpdateTrackSwitchDialog.tsx](apps/web/src/components/settings/UpdateTrackSwitchDialog.tsx)
- [apps/web/src/components/settings/updateTrackSwitch.logic.test.ts](apps/web/src/components/settings/updateTrackSwitch.logic.test.ts)
- [apps/web/src/components/settings/updateTrackSwitch.logic.ts](apps/web/src/components/settings/updateTrackSwitch.logic.ts)
- [apps/web/src/components/sidebar/SidebarUpdatePill.browser.test.tsx](apps/web/src/components/sidebar/SidebarUpdatePill.browser.test.tsx)
- [apps/web/src/components/sidebar/SidebarUpdateReleaseNotes.tsx](apps/web/src/components/sidebar/SidebarUpdateReleaseNotes.tsx)
- [apps/web/src/components/sidebar/UpdateEverythingDialog.tsx](apps/web/src/components/sidebar/UpdateEverythingDialog.tsx)
- [apps/web/src/components/sidebar/updateEverything.logic.test.ts](apps/web/src/components/sidebar/updateEverything.logic.test.ts)
- [apps/web/src/components/sidebar/updateEverything.logic.ts](apps/web/src/components/sidebar/updateEverything.logic.ts)
- [apps/web/src/components/sidebar/useUpdateEverything.ts](apps/web/src/components/sidebar/useUpdateEverything.ts)
- [apps/web/src/state/npmRelease.test.ts](apps/web/src/state/npmRelease.test.ts)
- [apps/web/src/state/npmRelease.ts](apps/web/src/state/npmRelease.ts)
- [apps/web/src/versionSkew.test.ts](apps/web/src/versionSkew.test.ts)
- [apps/web/src/versionSkew.ts](apps/web/src/versionSkew.ts)
- [docs/user/updating.md](docs/user/updating.md)
- [packages/contracts/src/desktopBrowser.ts](packages/contracts/src/desktopBrowser.ts)
- [packages/contracts/src/environment.test.ts](packages/contracts/src/environment.test.ts)
- [packages/contracts/src/resourceTelemetry.ts](packages/contracts/src/resourceTelemetry.ts)
- [scripts/generate-release-notes.test.ts](scripts/generate-release-notes.test.ts)
- [scripts/generate-release-notes.ts](scripts/generate-release-notes.ts)

</details>



## Purpose & Scope

This page describes the desktop update service (`DesktopUpdates`), its typed state and action model (`updateMachine.ts`), release notes processing (`release.ts`), version skew handling (`versionSkew.ts`), server and desktop update orchestration, and the web/desktop UI components that surface update states.

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:1-61](), [apps/desktop/src/updates/releaseNotes.ts:1-45](), [apps/web/src/versionSkew.ts:1-50]()

---

## Update State Machine & Implementation

`DesktopUpdates` is an Effect context service. Its public service shape includes state retrieval, action-activity queries, and a scoped subscription exposing the latest state and a stream of state changes. 

The service imports reducer functions from `updateMachine.ts` for initialization and check, download, and install transitions.

| Reducer imported by `DesktopUpdates` | Role indicated by its name |
|---|---|
| `createInitialDesktopUpdateState` | Create the initial update state. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnCheckStart` | Reduce state when a check starts. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnCheckFailure` | Reduce state when a check fails. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnNoUpdate` | Reduce state when a check finds no update. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnUpdateAvailable` | Reduce state when an update is available. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnDownloadStart` | Reduce state when a download starts. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnDownloadProgress` | Reduce state as download progress is reported. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnDownloadComplete` | Reduce state when a download completes. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnDownloadFailure` | Reduce state when a download fails. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `reduceDesktopUpdateStateOnInstallFailure` | Reduce state when installation fails. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |
| `resolveNotAppliedInstallVersion` | Resolve a version associated with an install that did not apply. [apps/desktop/src/updates/DesktopUpdates.ts:39-50]() |

The service defines a 15-second startup delay, a 4-hour poll interval, and a 90-second prepared-install check wait. It also declares an `UpdateAction` union covering check, download, install, install recovery, and channel changes.

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:38-68]()

---

## DesktopUpdates Service & Error Handling

`DesktopUpdates` wires up background checking, telemetry, and execution flow by integrating with `ElectronUpdater`, `DesktopAppSettings`, `DesktopState`, and backend pools.

### Typed Error Models

The service declares tagged errors for concurrent actions, channel persistence, polling, updater event handling, updater-reported failures, and unexpected download/install failures using Effect schemas.

| Error class | Context represented |
|---|---|
| `DesktopUpdateActionInProgressError` | A requested channel change conflicts with an ongoing check, download, or install action. [apps/desktop/src/updates/DesktopUpdates.ts:101-111]() |
| `DesktopUpdateChannelPersistenceError` | Persisting a channel failed with a desktop settings write error. [apps/desktop/src/updates/DesktopUpdates.ts:113-123]() |
| `DesktopUpdatePollerError` | A startup or periodic poller failed. [apps/desktop/src/updates/DesktopUpdates.ts:125-135]() |
| `DesktopUpdateEventHandlingError` | Handling an update-available, download-progress, or update-downloaded event failed. [apps/desktop/src/updates/DesktopUpdates.ts:137-147]() |
| `DesktopUpdaterReportedError` | The updater reported a failure during check, download, install, channel, or background work. [apps/desktop/src/updates/DesktopUpdates.ts:149-159]() |
| `DesktopUpdateUnexpectedActionError` | A download or install action failed unexpectedly. [apps/desktop/src/updates/DesktopUpdates.ts:161-171]() |

`DesktopUpdateInstallRecord` is a JSON-string schema with `fromVersion` and `targetVersion` fields, tracking the update path using the `desktop-update-install.json` metadata file.

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:88-171]()

---

## Architecture & Code Entity Bridge

The following diagram maps update lifecycle concepts to concrete code entities in the desktop app and backend services.

**Diagram: Update lifecycle concepts and code entities**

```mermaid
flowchart LR
  subgraph Desktop["apps/desktop/src/updates/"]
    DU["DesktopUpdates.ts"]
    UM["updateMachine.ts"]
    EU["ElectronUpdater.ts"]
    RN["releaseNotes.ts"]
    DU --> UM
    DU --> EU
    DU --> RN
  end

  subgraph Web["apps/web/src/"]
    Hook["SidebarUpdatePill.tsx"]
    Logic["updateEverything.logic.ts"]
    Skew["versionSkew.ts"]
    Hook --> Logic
    Logic --> Skew
  end

  DU -. "desktop state & updates" .-> Hook
```

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:27-60](), [apps/web/src/components/sidebar/updateEverything.logic.ts:1-20]()

A second bridge shows the action boundary in the sidebar and server update components: `useServerUpdate` and `ServerUpdatesAction` coordinate server targets with version checks.

**Diagram: Server update action components and code entities**

```mermaid
flowchart TD
  SU["ServerUpdatesAction"] --> US["useServerUpdate"]
  US --> Cmd["serverEnvironment.updateServer"]
  Cmd --> Vm["resolveVersionMismatch"]
  Vm --> VSkew["versionSkew.ts"]
  Logic["collectServerUpdateTargets"] --> SU
```

Sources: [apps/web/src/components/ServerUpdateAction.tsx:111-170](), [apps/web/src/components/sidebar/updateEverything.logic.ts:72-136]()

---

## Web UI Integration, Version Sickness & Skew Handling

The web frontend monitors client-server version skew via `resolveVersionMismatch` in `versionSkew.ts`. If a client version is newer than a server version, or vice versa, the system flags a version mismatch and prompts the user to sync or update.

- **Version Mismatch Resolution:** Compares semantic versions, core versions, and prerelease tags (`nightly` vs `stable`).
- **Server Updates:** Handled by `useServerUpdate` which validates organization managed policies (`managedUpdatesDenial`), checks server capabilities (`ServerSelfUpdateCapability`), and invokes server update commands.
- **Update Everything:** `updateEverything.logic.ts` coordinates updating all connected machines, collecting eligible server targets, and tracking restarting machines.

Sources: [apps/web/src/versionSkew.ts:47-78](), [apps/web/src/components/ServerUpdateAction.tsx:111-170](), [apps/web/src/components/sidebar/updateEverything.logic.ts:39-136]()

---

## Update Execution Sequence

The execution flow coordinates Electron-updater infrastructure with backend IPC bridges and UI notifications.

**Diagram: Update action and state boundary**

```mermaid
sequenceDiagram
    participant UI as "SidebarUpdatePill"
    participant Bridge as "DesktopBridge"
    participant Service as "DesktopUpdates"
    participant Updater as "ElectronUpdater"

    UI->>Bridge: "downloadUpdate() or installUpdate()"
    Bridge->>Service: "IPC bridge request routing"
    Service->>Updater: "electron-updater check / download / quitAndInstall"
    Updater-->>Service: "Progress, update-available, or downloaded events"
    Service-->>UI: "DesktopUpdateState broadcast subscription"
```

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:30-40](), [apps/web/src/components/ServerUpdateAction.tsx:135-170]()

---

## Release Artifacts, Manifests & Differential Downloads

T3 Code utilizes `electron-updater` with differential download support via blockmaps (`*.blockmap`) and update metadata manifests (`latest.yml`, `nightly.yml`):

- **Release Channels:** Separate stable and nightly release tracks. Nightly builds are published continuously via automated workflows.
- **Artifacts:** Produces macOS (`.dmg`), Windows (`.exe`), and Linux (`.AppImage`, `.deb`) binaries alongside standalone CLI archives.
- **Differential Updates:** `electron-builder` automatically constructs blockmaps corresponding to release packages, allowing `electron-updater` to perform efficient delta-downloads over HTTP.

Sources: [apps/desktop/src/updates/DesktopUpdates.ts:1-60](), [docs/user/updating.md:1-50]()

---

# Page: In-App Browser Preview & Snapshots

# In-App Browser Preview & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/electron/ElectronAudio.test.ts](apps/desktop/src/electron/ElectronAudio.test.ts)
- [apps/desktop/src/electron/ElectronAudio.ts](apps/desktop/src/electron/ElectronAudio.ts)
- [apps/desktop/src/ipc/DesktopIpcHandlers.ts](apps/desktop/src/ipc/DesktopIpcHandlers.ts)
- [apps/desktop/src/ipc/channels.ts](apps/desktop/src/ipc/channels.ts)
- [apps/desktop/src/ipc/methods/preview.ts](apps/desktop/src/ipc/methods/preview.ts)
- [apps/desktop/src/ipc/methods/window.test.ts](apps/desktop/src/ipc/methods/window.test.ts)
- [apps/desktop/src/ipc/methods/window.ts](apps/desktop/src/ipc/methods/window.ts)
- [apps/desktop/src/preload.ts](apps/desktop/src/preload.ts)
- [apps/desktop/src/preview/Manager.test.ts](apps/desktop/src/preview/Manager.test.ts)
- [apps/desktop/src/preview/Manager.ts](apps/desktop/src/preview/Manager.ts)
- [apps/server/src/mcp/PreviewAutomationBroker.test.ts](apps/server/src/mcp/PreviewAutomationBroker.test.ts)
- [apps/server/src/mcp/PreviewAutomationBroker.ts](apps/server/src/mcp/PreviewAutomationBroker.ts)
- [apps/server/src/preview/ServerBrowser.test.ts](apps/server/src/preview/ServerBrowser.test.ts)
- [apps/server/src/preview/ServerBrowser.ts](apps/server/src/preview/ServerBrowser.ts)
- [apps/server/src/preview/ServerBrowserPage.test.ts](apps/server/src/preview/ServerBrowserPage.test.ts)
- [apps/server/src/preview/ServerBrowserPage.ts](apps/server/src/preview/ServerBrowserPage.ts)
- [apps/server/src/preview/SessionControl.test.ts](apps/server/src/preview/SessionControl.test.ts)
- [apps/server/src/preview/SessionControl.ts](apps/server/src/preview/SessionControl.ts)
- [apps/web/src/browser/HostedBrowserWebview.tsx](apps/web/src/browser/HostedBrowserWebview.tsx)
- [apps/web/src/browser/browserViewportLayout.test.ts](apps/web/src/browser/browserViewportLayout.test.ts)
- [apps/web/src/browser/browserViewportLayout.ts](apps/web/src/browser/browserViewportLayout.ts)
- [apps/web/src/components/preview/PreviewChromeRow.tsx](apps/web/src/components/preview/PreviewChromeRow.tsx)
- [apps/web/src/components/preview/PreviewView.browser.test.tsx](apps/web/src/components/preview/PreviewView.browser.test.tsx)
- [apps/web/src/components/preview/PreviewView.tsx](apps/web/src/components/preview/PreviewView.tsx)
- [apps/web/src/components/preview/previewEmptyStateLogic.ts](apps/web/src/components/preview/previewEmptyStateLogic.ts)
- [apps/web/src/components/settings/MicrophoneTest.tsx](apps/web/src/components/settings/MicrophoneTest.tsx)
- [apps/web/src/speech/browserPcmCapture.browser.test.ts](apps/web/src/speech/browserPcmCapture.browser.test.ts)
- [apps/web/src/speech/browserPcmCapture.ts](apps/web/src/speech/browserPcmCapture.ts)
- [apps/web/src/speech/requestMicrophone.test.ts](apps/web/src/speech/requestMicrophone.test.ts)
- [apps/web/src/speech/requestMicrophone.ts](apps/web/src/speech/requestMicrophone.ts)
- [packages/contracts/src/ipc.ts](packages/contracts/src/ipc.ts)
- [packages/contracts/src/preview.test.ts](packages/contracts/src/preview.test.ts)
- [packages/contracts/src/previewAutomation.ts](packages/contracts/src/previewAutomation.ts)
- [packages/shared/src/preview.test.ts](packages/shared/src/preview.test.ts)
- [packages/shared/src/preview.ts](packages/shared/src/preview.ts)

</details>



This section details the desktop in-app browser preview system and snapshot capabilities within T3Code. It covers the architecture and implementation of the desktop preview manager, browser session management, in-app browser tabs, navigation controls, developer tools integration, element picking for annotations, browser recording features, favicon capturing, local server port discovery, an injected Playwright runtime for automation, native snapshot helpers (including Hyprland/KDE screenshot tooling and browser secret handling), and the corresponding frontend web state management with `PreviewView` and Effect-based stores [apps/web/src/components/preview/PreviewView.tsx:1-1058]().

---

## 1. Overview & Scope

T3Code's in-app browser preview system is integrated primarily into the desktop Electron application (`apps/desktop`) and supported by backend server port discovery and automation services (`apps/server/src/preview/ServerBrowser.ts`). It enables users and AI agents to interact with web content in isolated preview tabs backed by Chromium WebContents running in sandboxed partitions. Key functionalities include:

- Management of browser preview tabs with navigation status, zoom levels, audio controls, and picture-in-picture mode (`apps/desktop/src/preview/Manager.ts`) [apps/desktop/src/preview/Manager.ts:108-124]().
- Persistent and ephemeral browser session partitions based on deterministic SHA-256 scope hashing, with hardened security permissions (`apps/desktop/src/preview/BrowserSession.ts`) [apps/desktop/src/preview/BrowserSession.ts:1-160]().
- Bi-directional IPC communication and event forwarding between desktop main process and renderer windows covering navigation, devtools, input event streams, favicon updates, and recording frames (`apps/desktop/src/ipc/methods/preview.ts`) [apps/desktop/src/ipc/methods/preview.ts:1-100]().
- Local server port scanning and auto-discovery for loopback targets.
- Browser recording support that captures MediaStream video and input events for preview tabs, configured by user preferences.
- Playwright injected runtime for preview automation with evaluation, user input synthesis, console/log interception, and network monitoring (`apps/server/src/preview/ServerBrowser.ts`) [apps/server/src/preview/ServerBrowser.ts:1-163]().
- Native snapshot helpers integrating window snapshotting and credential extraction, robustly retrying Chromium capture to avoid stalls (`apps/desktop/src/preview/Manager.ts`) [apps/desktop/src/preview/Manager.ts:135-139]().
- Frontend preview UI state maintained in React with Effect-based stores representing per-thread preview state and desktop overlays (`apps/web/src/components/preview/PreviewView.tsx`) [apps/web/src/components/preview/PreviewView.tsx:1-50]().

Sources:
- `apps/desktop/src/preview/Manager.ts` []()
- `apps/desktop/src/preview/BrowserSession.ts` []()
- `apps/desktop/src/ipc/methods/preview.ts` []()
- `apps/web/src/components/preview/PreviewView.tsx` []()
- `apps/server/src/preview/ServerBrowser.ts` []()

---

## 2. Desktop Preview Manager and Browser Sessions

### 2.1. PreviewManager Service

The `PreviewManager` service (`apps/desktop/src/preview/Manager.ts`) is central. It maintains per-tab browser session state encapsulated in `PreviewTabState` objects, tracking:

- Unique tab ID and Chromium `webContentsId` [apps/desktop/src/preview/Manager.ts:108-111]().
- Navigation status with discrete states `Idle`, `Loading`, `Success`, and `LoadFailed` including HTTP error data [apps/desktop/src/preview/Manager.ts:96-106]().
- Navigation capabilities and zoom factor constrained to Chrome-like discrete levels (`ZOOM_LEVELS`) [apps/desktop/src/preview/Manager.ts:112-128]().
- Picture-in-picture window state, audio muting preferences, and observer audio activity [apps/desktop/src/preview/Manager.ts:115-118]().
- Controller state enumerating `human`, `agent`, or `none` to identify tab actuation source [apps/desktop/src/preview/Manager.ts:119]().
- Current favicon and last updated timestamp [apps/desktop/src/preview/Manager.ts:121-123]().

The manager handles tab lifecycle methods including creation, registration of webContents IDs, URL navigation, zooming, navigation commands, audio muting, and devtools integration.

Key constants enforce zoom levels, capture retries (`CAPTURE_PAGE_RETRY_ATTEMPTS = 3`, `CAPTURE_PAGE_ATTEMPT_TIMEOUT_MS = 1_000`), and picture-in-picture frame timing to guarantee smooth native windowing features and robust snapshotting [apps/desktop/src/preview/Manager.ts:126-138]().

Sources:
- `apps/desktop/src/preview/Manager.ts` []()
- `apps/desktop/src/preview/Manager.test.ts` []()

### 2.2. BrowserSession Partition Derivation and Security

`BrowserSession` (`apps/desktop/src/preview/BrowserSession.ts`) manages Chromium session partitions to ensure isolation and persistence contexts for preview tabs.

- The primary function derives deterministic session partitions via a SHA-256 digest over the cleaned scope string to prevent collisions and mitigate injection risks.
- Persistent partitions are suffixed with `persist:`; ephemeral partitions exclude this prefix.
- The service memoizes Electron `Session` objects for each partition string, enforcing hardened permission handlers refusing sensitive permissions except for a carefully curated allowlist (such as clipboard capabilities).

Sources:
- `apps/desktop/src/preview/BrowserSession.ts` []()

---

## 3. Web Frontend: PreviewView Store and UI

### 3.1. Thread-Scoped Preview State Store

The web frontend maintains preview UI state per thread via React state hooks and store selectors. The `PreviewView` component [apps/web/src/components/preview/PreviewView.tsx:162-175]() coordinates with the preview state atoms to manage active session tabs, recent history entries, and preview stream access.

### 3.2. PreviewView Component

`PreviewView` (`apps/web/src/components/preview/PreviewView.tsx`) encapsulates the single-tab preview UI surface, including:

- Top Chrome controls (`PreviewChromeRow`), URL bar, and navigation buttons [apps/web/src/components/preview/PreviewView.tsx:73]().
- Integration with `usePreviewSession` hook managing runtime communication and lifecycle [apps/web/src/components/preview/PreviewView.tsx:91]().
- Support for annotations, element picking (`pickActive`), and image attachments [apps/web/src/components/preview/PreviewView.tsx:111-114]().
- Monitoring recording state and managing mini-player windows (`usePreviewMiniPlayerStore`) [apps/web/src/components/preview/PreviewView.tsx:57-60]().

Sources:
- `apps/web/src/components/preview/PreviewView.tsx` []()

---

## 4. IPC Interface and Event Forwarding

Desktop IPC handlers manage communication between renderer processes and the main process preview infrastructure:

- Tab lifecycle methods via channels like `PREVIEW_CREATE_TAB_CHANNEL`, `PREVIEW_CLOSE_TAB_CHANNEL`, and `PREVIEW_REGISTER_WEBVIEW_CHANNEL` [apps/desktop/src/ipc/channels.ts:86-88]().
- Navigation commands (`PREVIEW_NAVIGATE_CHANNEL`, `PREVIEW_GO_BACK_CHANNEL`, `PREVIEW_GO_FORWARD_CHANNEL`, `PREVIEW_REFRESH_CHANNEL`) [apps/desktop/src/ipc/channels.ts:89-93]().
- Zoom control methods (`PREVIEW_ZOOM_IN_CHANNEL`, `PREVIEW_ZOOM_OUT_CHANNEL`, `PREVIEW_RESET_ZOOM_CHANNEL`, `PREVIEW_SET_ZOOM_FACTOR_CHANNEL`) [apps/desktop/src/ipc/channels.ts:94-97]().
- Audio muting and color scheme updates exposed through `desktopBridge` in `apps/desktop/src/preload.ts` [apps/desktop/src/preload.ts:106-167]().

Sources:
- `packages/contracts/src/ipc.ts` []()
- `apps/desktop/src/preload.ts` []()
- `apps/desktop/src/ipc/channels.ts` []()

---

## 5. Element Picking, Playwright Runtime & Native Snapshots

- **Element Picking & Annotations**: Isolated Electron preload scripts capture pointer and keyboard input events within the preview webview to allow users to select elements for annotation or screenshot capturing.
- **Playwright Injected Runtime (`apps/server/src/preview/ServerBrowser.ts`)**: The server-side `ServerBrowser` service leverages Playwright to provide an injected runtime for automation. This includes capabilities for evaluating JavaScript, simulating user interactions (click, type, hover, drag, scroll, press), and capturing console and network events [apps/server/src/preview/ServerBrowser.ts:20-41](). The `EDITABLE_AT_POINT_SCRIPT` helper determines if an element at a given point is editable [apps/server/src/preview/ServerBrowser.ts:147-157]().
- **Native Snapshot Helpers & Linux Integration**: Platform-specific helpers support window capture and secret extraction. On Linux environments, specialized helpers handle desktop portals, Hyprland, and KDE integrations as defined in contracts (`DesktopSnapShotState`) [packages/contracts/src/ipc.ts:182-193]().

Sources:
- `apps/desktop/src/preview/Manager.ts` []()
- `apps/server/src/preview/ServerBrowser.ts` []()
- `apps/server/src/preview/ServerBrowserPage.ts` []()
- `packages/contracts/src/ipc.ts` []()

---

## 6. Architecture & Data Flow

Title: "InAppBrowserDataFlow"

```mermaid
flowchart TD
  subgraph DesktopProcess ["Desktop Main Process"]
    ManagerService["PreviewManager (apps/desktop/src/preview/Manager.ts)"]
    SessionService["BrowserSession (apps/desktop/src/preview/BrowserSession.ts)"]
  end

  subgraph ServerProcess ["Backend Server"]
    ServerBrowser["ServerBrowser (apps/server/src/preview/ServerBrowser.ts)"]
  end

  subgraph WebClient ["Web Frontend State"]
    PreviewView["PreviewView (apps/web/src/components/preview/PreviewView.tsx)"]
  end

  User["User / AI Agent"]

  User -- "Navigation / Action" --> ManagerService
  ManagerService -- "Manages Partitions" --> SessionService
  ManagerService -- "Syncs State" --> PreviewView
  User -- "Automation Requests" --> ServerBrowser
  ServerBrowser -- "Drives Playwright" --> PreviewView
```

Sources:
- `apps/desktop/src/preview/Manager.ts` []()
- `apps/desktop/src/preview/BrowserSession.ts` []()
- `apps/web/src/components/preview/PreviewView.tsx` []()
- `apps/server/src/preview/ServerBrowser.ts` []()

---

## 7. Code Entity Mapping

Title: "BrowserSubsystemCodeEntityMapping"

```mermaid
graph TD
  ManagerService["PreviewManager (apps/desktop/src/preview/Manager.ts)"]
  SessionService["BrowserSession (apps/desktop/src/preview/BrowserSession.ts)"]
  PreviewViewComponent["PreviewView (apps/web/src/components/preview/PreviewView.tsx)"]
  ServerBrowserService["ServerBrowser (apps/server/src/preview/ServerBrowser.ts)"]

  ManagerService -->|Uses Partition| SessionService
  ManagerService -->|Syncs Events| PreviewViewComponent
  ServerBrowserService -->|Executes Automation| PreviewViewComponent
```

Sources:
- `apps/desktop/src/preview/Manager.ts` []()
- `apps/desktop/src/preview/BrowserSession.ts` []()
- `apps/web/src/components/preview/PreviewView.tsx` []()
- `apps/server/src/preview/ServerBrowser.ts` []()

---

## 8. Key Functions and Classes

### 8.1. PreviewManager (`apps/desktop/src/preview/Manager.ts`)
- `createTab`: Instantiates internal state to track a new preview tab [apps/desktop/src/preview/Manager.ts:108-124]().
- `navigate`: Initiates navigation of the browser tab to a normalized URL.

Sources:
- `apps/desktop/src/preview/Manager.ts` []()

### 8.2. BrowserSession (`apps/desktop/src/preview/BrowserSession.ts`)
- Computes deterministic SHA-256 session partition strings for Chromium partition management.

Sources:
- `apps/desktop/src/preview/BrowserSession.ts` []()

### 8.3. ServerBrowser (`apps/server/src/preview/ServerBrowser.ts`)
- Manages Playwright browser contexts and remote server preview sessions for automated actions.

Sources:
- `apps/server/src/preview/ServerBrowser.ts` []()

---

# Page: Backend Server

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



## Purpose and Scope

The backend server is a Node.js and Bun application that acts as the central runtime for T3Code [apps/server/src/server.ts:1-40](). It exposes HTTP and WebSocket endpoints to client applications, managing the core orchestration of AI-assisted coding workflows, Git version control operations, terminal sessions with PTY integration, keybindings management, multi-provider AI integrations, observability telemetry, and preview automation.

The backend is architected using **Effect.js**, enabling functional reactive programming patterns with effectful dependency injection, composable layers of services, robust error handling, and asynchronous resource lifecycle management [apps/server/src/server.ts:19-21]().

This wiki page provides a high-level overview of the backend server's architecture, responsibilities, and core service layers. For detailed technical information, see the dedicated child pages:

- [Server Bootstrap & Lifecycle](#5.1) — Server startup, Effect layer composition, readiness gates, runtime state, graceful shutdown, CLI entrypoints [apps/server/src/server.ts:108-113]()
- [WebSocket & HTTP Server](#5.2) — HTTP and WebSocket server setup, routing, authentication, static asset serving, attachment handling, RPC method authorization [apps/server/src/ws.ts:1-176](), [apps/server/src/server.ts:44]()
- [Orchestration Engine](#5.3) — AI orchestration system overview (`Orchestrator`), session lifecycle, turn execution, command/event processing, read model projection (`ProjectionStore`), reactors [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [Git Integration Backend](#5.4) — Git VCS backend services, `GitManager`, workflow services, status broadcasting, checkpointing system [apps/server/src/server.ts:105]()
- [Terminal Backend](#5.5) — `TerminalManager`, PTY adapters for Node and Bun, session lifecycle, IO streaming over RPC [apps/server/src/server.ts:86]()
- [Keybindings System](#5.6) — Server-side keybinding config lifecycle, client matching, when-clause evaluation, project script bindings [apps/server/src/server.ts:107]()
- [AI Provider Adapters](#5.7) — Multi-provider architecture with adapter and driver layers, provider instance registry, text generation and review services [apps/server/src/server.ts:65-72](), [apps/server/src/server.ts:81]()
- [Observability & Telemetry](#5.8) — Server-side tracing, metrics, logging sinks, analytics pipeline, host resource monitoring via native Rust binary [apps/server/src/server.ts:62-64]()
- [MCP, Devices & Preview Automation](#5.9) — Model Context Protocol HTTP server, preview automation broker, port scanning, session registry, device bridging [apps/server/src/server.ts:87-103]()
- [Usage Accounting & Storage Maintenance](#5.10) — Transcript scanning, aggregation, usage limit sources, scheduled tasks, and storage cleanup [apps/server/src/storageCleanup.ts:1-15]()

Sources: [apps/server/src/server.ts:1-113](), [apps/server/src/ws.ts:1-176](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

## Architecture Overview

### Effect-Based Architecture

The backend server employs the Effect.js library as a foundational framework:

- **Dependency Injection & Modular Layers**: Services and resources are composed into dependency layers allowing sandboxed scoped environments using `Layer` and service contexts [apps/server/src/server.ts:25-27]().

- **Typed Error Handling**: Domain-specific errors are modeled as tagged classes derived from `Schema.TaggedError` for fine-grained error transport across asynchronous boundaries [apps/server/src/ws.ts:54-94]().

- **Asynchronous Resource Management**: The server uses `Effect.Scope` to automatically manage lifecycles and finalizers of resources such as database connections, threads, and network sockets [apps/server/src/server.ts:23-26]().

### Server Service Composition Diagram

```mermaid
graph TB
  subgraph "ServerBootstrapLayer"
    ServerEntry["server.ts"] --> NodeHttpServer["NodeHttpServer"]
    NodeHttpServer --> HttpRouter["HttpRouter"]
    NodeHttpServer --> WsRpcServer["ws.ts"]
  end

  subgraph "CoreServerServices"
    WsRpcServer --> Orchestrator["Orchestrator.ts"]
    WsRpcServer --> GitManager["GitManager.ts"]
    WsRpcServer --> TerminalManager["Manager.ts"]
    WsRpcServer --> ServerSettings["serverSettings.ts"]
  end

  subgraph "PersistenceAndStateLayers"
    ServerSettings --> SqlitePersistence["Sqlite.ts"]
    Orchestrator --> OrchestrationEventStore["OrchestrationEventStore.ts"]
  end
```

Diagram bridging natural language names to code entities (`server.ts`, `ws.ts`, `Orchestrator.ts`, `GitManager.ts`, `Manager.ts`, `serverSettings.ts`, `Sqlite.ts`, `OrchestrationEventStore.ts`).

Sources: [apps/server/src/server.ts:1-113](), [apps/server/src/ws.ts:1-176]()

---

## HTTP & WebSocket Server

The backend exposes a dual HTTP and WebSocket server on the same port leveraging the Effect platform's HTTP primitives. This supports standard REST APIs as well as effect-based JSON-RPC over WebSocket for real-time bidirectional communication [apps/server/src/server.ts:15-28](), [apps/server/src/ws.ts:104-113]().

### Routing and Middleware

The `HttpRouter` manages route composition with layered middleware for authentication, CORS handling, compression, and static asset serving [apps/server/src/server.ts:27-36](). The RPC routes for orchestration and provider interactions are defined in the WebSocket layer [apps/server/src/ws.ts:1-176]().

### WebSocket RPC Authorization

RPC methods are scoped with authorization requirements mapped to specific environment permission scopes ensuring that all RPC invocations verify correct user authorization before execution [apps/server/src/ws.ts:99-105]().

### HTTP & WebSocket Architecture Diagram

```mermaid
graph LR
  Client["Client"] -->|"HTTP or WS Upgrade"| NodeHttpServer["NodeHttpServer"]

  subgraph "EffectPlatformRouting"
    NodeHttpServer --> HttpRouter["HttpRouter"]
    HttpRouter --> PullRequestHttp["pullRequest/http.ts"]
    HttpRouter --> SpeechHttp["speech/http.ts"]
  end

  subgraph "WebSocketRpcSubsystem"
    NodeHttpServer --> WsRpcServer["ws.ts"]
    WsRpcServer --> OrchestrationV2WsMethods["ORCHESTRATION_V2_WS_METHODS"]
    WsRpcServer --> WsMethods["WS_METHODS"]
  end
```

Diagram bridging service/protocol concepts to code definitions (`pullRequest/http.ts`, `speech/http.ts`, `ws.ts`, `ORCHESTRATION_V2_WS_METHODS`, `WS_METHODS`).

Sources: [apps/server/src/server.ts:15-36](), [apps/server/src/ws.ts:1-176](), [packages/contracts/src/rpc.ts:103-105]()

---

## Core Subsystems Overview

The backend server is designed as a cohesive set of modular subsystems, each layered and integrated via Effect.js dependency injection. Their responsibilities and how they fit into the backend are briefly surveyed below:

### Server Bootstrap & Lifecycle

Handles the performant startup of the Node backend process, including composition of Effect layers, readiness gating for service availability, CLI entrypoints for server operations, runtime settings resolution, handling graceful shutdowns, and integration with self-update mechanisms.

For deep insights, see [Server Bootstrap & Lifecycle](#5.1) [apps/server/src/server.ts:108-113]()

---

### WebSocket & HTTP Server

Manages the shared HTTP/WebSocket runtime server instance, routing incoming requests according to path prefixes and RPC protocol, handling client authentication scopes, serving static and asset resources, and controlling attachment upload/download workflows.

See [WebSocket & HTTP Server](#5.2) for details [apps/server/src/ws.ts:1-176]()

---

### Orchestration Engine

Coordinates the central AI interaction orchestration: dispatches commands via `Orchestrator`, processes events via `EventSink`, maintains read model projections via `ProjectionStore`, and runs event reactors integrating provider runtime states.

See child pages under [Orchestration Engine](#5.3) [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

### Git Integration Backend

Provides rich server-side Git and VCS services: manages repository configurations, enforces Git workflows, broadcasts status changes, integrates with Pull Request workflows, and supports a checkpoint system capturing historical snapshots for diffs, reverts, and archival.

Detailed info in [Git Integration Backend](#5.4) [apps/server/src/git/GitManager.ts:1-50]()

---

### Terminal Backend

Hosts the `TerminalManager` service which orchestrates PTY sessions (with Node and Bun adapters), manages lifecycle attached to threads/environments, streams terminal IO over RPC, and integrates terminal state into the orchestration.

See [Terminal Backend](#5.5) [apps/server/src/terminal/Manager.ts:1-50]()

---

### Keybindings System

Manages server-side keybinding configurations, watches for changes, evaluates client-side "when" clause conditions, and propagates binding updates. Supports project-local and global bindings as well as integration with project scripts.

See [Keybindings System](#5.6) [apps/server/src/keybindings.ts:1-50]()

---

### AI Provider Adapters

Supports a multi-provider architecture where AI providers are represented by driver and adapter layers. Manages provider instance lifecycles, routing requests through `ProviderRegistry`, cataloging models, usage limits, and providing text generation and review services utilized in threads and PR workflows.

See [AI Provider Adapters](#5.7) [apps/server/src/provider/ProviderRegistry.ts:1-50]()

---

### Observability & Telemetry

Implements server-side tracing, metrics collection, logs sinks, and an analytics pipeline for identifying users and usage events. Runs a native Rust binary for resource monitoring, and provides telemetry interfaces consumed by the frontend.

See [Observability & Telemetry](#5.8) [apps/server/src/telemetry/AnalyticsService.ts:1-50]()

---

### MCP & Preview Automation

Runs the Model Context Protocol HTTP server alongside a preview automation broker. Manages port scanning, automation sessions, and device service bridging enabling AI agents controlling the integrated browser preview UI.

See [MCP, Devices & Preview Automation](#5.9) [apps/server/src/mcp/McpHttpServer.ts:1-50](), [apps/server/src/mcp/PreviewAutomationBroker.ts:1-50]()

---

### Usage Accounting & Storage Maintenance

Scans provider transcripts, aggregates usage metrics, manages usage limit pricing sources, coordinates scheduled tasks and webhooks, and executes storage cleanup and database compaction routines.

See [Usage Accounting & Storage Maintenance](#5.10) [apps/server/src/storageCleanup.ts:1-15]()

---

## Summary

The backend server is the core node runtime for T3Code, composed of dependency-injected effect layers providing a highly modular and composable foundation. It integrates real-time RPC-based client communication, orchestration of AI-powered coding session lifecycles, tight Git integration with checkpointing, terminal management, multi-provider AI abstractions, and robust telemetry.

Detailed subsystem designs and implementation notes are covered in the child pages linked above.

---

Sources:
- [apps/server/src/server.ts:1-113]()
- [apps/server/src/ws.ts:1-176]()
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-188]()
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/storageCleanup.ts:1-15]()

---

# Page: Server Bootstrap & Lifecycle

# Server Bootstrap & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/checkpointing/CheckpointDiffQuery.test.ts](apps/server/src/checkpointing/CheckpointDiffQuery.test.ts)
- [apps/server/src/cli/connect.test.ts](apps/server/src/cli/connect.test.ts)
- [apps/server/src/cli/connect.ts](apps/server/src/cli/connect.ts)
- [apps/server/src/cli/install.test.ts](apps/server/src/cli/install.test.ts)
- [apps/server/src/cli/install.ts](apps/server/src/cli/install.ts)
- [apps/server/src/cli/invocation.test.ts](apps/server/src/cli/invocation.test.ts)
- [apps/server/src/cli/invocation.ts](apps/server/src/cli/invocation.ts)
- [apps/server/src/cli/service.test.ts](apps/server/src/cli/service.test.ts)
- [apps/server/src/cli/service.ts](apps/server/src/cli/service.ts)
- [apps/server/src/cli/uninstall.test.ts](apps/server/src/cli/uninstall.test.ts)
- [apps/server/src/cli/uninstall.ts](apps/server/src/cli/uninstall.ts)
- [apps/server/src/cli/up.connect.test.ts](apps/server/src/cli/up.connect.test.ts)
- [apps/server/src/cli/up.test.ts](apps/server/src/cli/up.test.ts)
- [apps/server/src/cli/up.ts](apps/server/src/cli/up.ts)
- [apps/server/src/cli/update.test.ts](apps/server/src/cli/update.test.ts)
- [apps/server/src/cli/update.ts](apps/server/src/cli/update.ts)
- [apps/server/src/cloud/bootService.test.ts](apps/server/src/cloud/bootService.test.ts)
- [apps/server/src/cloud/bootService.ts](apps/server/src/cloud/bootService.ts)
- [apps/server/src/cloud/pinnedRuntime.test.ts](apps/server/src/cloud/pinnedRuntime.test.ts)
- [apps/server/src/cloud/pinnedRuntime.ts](apps/server/src/cloud/pinnedRuntime.ts)
- [apps/server/src/cloud/selfUpdate.test.ts](apps/server/src/cloud/selfUpdate.test.ts)
- [apps/server/src/cloud/selfUpdate.ts](apps/server/src/cloud/selfUpdate.ts)
- [apps/server/src/cloud/serviceLauncherClient.test.ts](apps/server/src/cloud/serviceLauncherClient.test.ts)
- [apps/server/src/cloud/serviceLauncherClient.ts](apps/server/src/cloud/serviceLauncherClient.ts)
- [apps/server/src/cloud/servicePreflight.test.ts](apps/server/src/cloud/servicePreflight.test.ts)
- [apps/server/src/cloud/servicePreflight.ts](apps/server/src/cloud/servicePreflight.ts)
- [apps/server/src/cloud/serviceProtocol.ts](apps/server/src/cloud/serviceProtocol.ts)
- [apps/server/src/device/deviceToolMaintenance.test.ts](apps/server/src/device/deviceToolMaintenance.test.ts)
- [apps/server/src/device/deviceToolMaintenance.ts](apps/server/src/device/deviceToolMaintenance.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.ts](apps/server/src/persistence/reconcileV2PreviewMigration.ts)
- [apps/server/src/project/AgentSessionImporter.test.ts](apps/server/src/project/AgentSessionImporter.test.ts)
- [apps/server/src/project/AgentSessionImporter.ts](apps/server/src/project/AgentSessionImporter.ts)
- [apps/server/src/project/AgentSessionScanner.test.ts](apps/server/src/project/AgentSessionScanner.test.ts)
- [apps/server/src/project/AgentSessionScanner.ts](apps/server/src/project/AgentSessionScanner.ts)
- [apps/server/src/project/ProjectSetupScriptRunner.test.ts](apps/server/src/project/ProjectSetupScriptRunner.test.ts)
- [apps/server/src/project/ProjectSetupScriptRunner.ts](apps/server/src/project/ProjectSetupScriptRunner.ts)
- [apps/server/src/serverRuntimeStartup.autoPull.test.ts](apps/server/src/serverRuntimeStartup.autoPull.test.ts)
- [apps/server/src/serverRuntimeStartup.test.ts](apps/server/src/serverRuntimeStartup.test.ts)
- [apps/server/src/serverRuntimeStartup.ts](apps/server/src/serverRuntimeStartup.ts)
- [apps/server/src/serviceLauncher.test.ts](apps/server/src/serviceLauncher.test.ts)
- [apps/server/src/serviceLauncher.ts](apps/server/src/serviceLauncher.ts)
- [apps/web/src/components/chat/WorktreeSetupCard.tsx](apps/web/src/components/chat/WorktreeSetupCard.tsx)
- [apps/web/src/onboarding/projectImport.logic.test.ts](apps/web/src/onboarding/projectImport.logic.test.ts)
- [apps/web/src/onboarding/projectImport.logic.ts](apps/web/src/onboarding/projectImport.logic.ts)
- [docs/internals/server-updates.md](docs/internals/server-updates.md)
- [docs/user/background-service.md](docs/user/background-service.md)
- [docs/user/welcome-page.md](docs/user/welcome-page.md)
- [packages/contracts/src/agentSessions.ts](packages/contracts/src/agentSessions.ts)
- [packages/provider-pi/src/server/usage.ts](packages/provider-pi/src/server/usage.ts)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This page describes the server's initialization sequence, Effect-based dependency injection architecture, readiness gating mechanism for runtime command processing, runtime state handling, graceful shutdown, CLI entrypoints, server settings management, self-update coordination, agent session scanning/import, setup scripts, and project/environment CLI commands. It covers the comprehensive lifecycle from process start through full readiness and operating state.

---

## 1. Overview & Initialization Sequence

The T3 Code backend server initializes via an asynchronous bootstrapping procedure implemented as an Effect program. The bootstrap flow transforms raw CLI invocation into a fully operational server instance capable of handling multi-client requests and AI orchestration workloads.

The lifecycle involves these major steps:

1.  **CLI Entrypoint** — The server CLI parses flags and delegates subcommands (e.g., `serve`, `pair`, `auth`, `connect`) using Effect CLI primitives, constructing the initial Effect runtime [apps/server/src/cli/config.ts:1-170](). Entry points resolve the host environment and binary execution path [apps/server/src/cli/invocation.ts:52-70]().

2.  **Configuration & Path Resolution** — The environment, data directories, and server settings are resolved and loaded via `ServerConfig` and derived path helpers [apps/server/src/config.ts:62-110](), [apps/server/src/config.ts:138-166]().

3.  **Effect Layer Composition** — The server composes its dependency injection graph from Effect layers, including configuration, secret stores, persistence, orchestration services, and reactive read models [apps/server/src/config.ts:136](), [apps/server/src/serverRuntimeStartup.ts:30-80]().

4.  **Runtime State Persistence** — During startup and shutdown, the server manages runtime state files in the data directory, indicating port bindings, version, and PID to enable discovery and pairing by desktop or remote clients [apps/server/src/cloud/serviceProtocol.ts:26-33]().

5.  **Server Runtime Initialization** — Core services like the HTTP/WebSocket server, effect worker pools, AI provider managers, orchestration reactors, and telemetry systems are started in a coordinated manner via ordered startup phases [apps/server/src/serverRuntimeStartup.ts:31-80](), [apps/server/src/serverRuntimeStartup.test.ts:26-53]().

6.  **Readiness Gates & Command Queueing** — To prevent premature request processing, the server exposes a `CommandGate` service managed via `makeCommandGate`. Incoming requests are queued while the server transitions from `pending` to `ready` [apps/server/src/serverRuntimeStartup.ts:100-148]().

7.  **Graceful Shutdown & Background Supervision** — The server process handles termination signals, cleans up runtime state files, and attempts smooth handoffs in the case of self-updates or restarts managed by the standalone supervisor (`serviceLauncher.ts`) [apps/server/src/serviceLauncher.ts:47-63]().

### Server Initialization & Startup Flow

```mermaid
graph TD
  CLI["CLI_Entrypoint"] --> Config["Resolve_Configuration"]
  Config --> Paths["Derive_Paths"]
  Paths --> Settings["Load_Settings"]
  Settings --> LayerComp["Compose_Effect_Layers"]
  LayerComp --> Runtime["Start_Runtime"]
  Runtime --> CommandGate["makeCommandGate"]
  CommandGate --> ReadyState["signalCommandReady"]

  subgraph "Code Entities"
    CLI
    Config
    Paths
    Settings
    LayerComp
    Runtime
    CommandGate
    ReadyState
  end
```
Sources: [apps/server/src/config.ts:62-166](), [apps/server/src/serverRuntimeStartup.ts:30-148](), [apps/server/src/serverRuntimeStartup.test.ts:26-53](), [apps/server/src/cloud/serviceProtocol.ts:26-33](), [apps/server/src/cli/config.ts:1-170]()

---

## 2. CLI Entrypoints & Server Commands

The CLI configuration module defines the command structure and flags for launching the server and managing options such as runtime mode, port binding, tracing parameters, and telemetry [apps/server/src/cli/config.ts:31-102]().

### Key Subcommands & Configurations

-   **`serve` / `start`**
    Launch the core server runtime, bind ports, initialize services, and enter the runtime main loop [apps/server/src/cli/config.ts:31-94]().

-   **`connect`**
    Control T3 Connect cloud linking, environment authorization, and relay client installation for remote access [apps/server/src/cli/connect.ts:1-176]().

-   **`service`**
    Reconcile, install, or update background service daemons (systemd, launchd, Windows Task Scheduler) using `BootService` and `reconcileService` [apps/server/src/cli/service.ts:21-151]().

The CLI co-opts the Effect configuration and CLI models to provide composable, asynchronous subcommand implementations, utilizing standard environment variables (e.g., `T3CODE_PORT`, `T3CODE_HOME`, `T3CODE_MODE`) to override default settings [apps/server/src/cli/config.ts:103-170]().

Sources: [apps/server/src/cli/config.ts:1-170](), [apps/server/src/cli/connect.ts:1-176](), [apps/server/src/cli/service.ts:21-151]()

---

## 3. Server Readiness & Command Gating

To prevent processing commands before the server is fully initialized, the server implements a command gate pattern in `ServerRuntimeStartup` [apps/server/src/serverRuntimeStartup.ts:73-148]().

### CommandGate API

-   `awaitCommandReady` — Returns a deferred Effect that fibers can await to block until readiness [apps/server/src/serverRuntimeStartup.ts:76]().

-   `signalCommandReady` — Signals that the server has finished initializing and queued commands may proceed [apps/server/src/serverRuntimeStartup.ts:134-137]().

-   `failCommandReady` — Signals startup failure, causing queued commands to fail immediately [apps/server/src/serverRuntimeStartup.ts:138-141]().

-   `enqueueCommand` — Queues a command to be executed after readiness. If readiness fails, queued commands fail with the startup error [apps/server/src/serverRuntimeStartup.ts:74-77]().

### Implementation Details

-   The command gate maintains a state ref with possible values: `"pending"`, `"ready"`, or a startup error [apps/server/src/serverRuntimeStartup.ts:84-103]().

-   Incoming commands during the `"pending"` state are enqueued into an unbounded queue via `Queue.unbounded`. A worker fiber (`commandWorker`) dequeues and executes them when readiness is signaled [apps/server/src/serverRuntimeStartup.ts:102-109]().

-   `ServerRuntimeStartupError` encapsulates startup failures and communicates them across dependent command fibers [apps/server/src/serverRuntimeStartup.ts:55-67]().

Sources: [apps/server/src/serverRuntimeStartup.ts:55-148](), [apps/server/src/serverRuntimeStartup.test.ts:1-159]()

---

## 4. Server Settings & Path Configuration

The `ServerConfig` service defines the derived directory layout and environment flags for the server instance [apps/server/src/config.ts:37-110]().

### Derived Paths

`deriveServerPaths` computes standard storage locations within the base directory (`T3CODE_HOME`), separating production state from development runs:
-   `dbPath`: SQLite state database (`statev2.sqlite`) [apps/server/src/config.ts:148]()
-   `attachmentsDir`: File attachments store [apps/server/src/config.ts:149]()
-   `logsDir` and `serverTracePath`: NDJSON tracing files and log directories [apps/server/src/config.ts:163-164]()
-   Configuration files such as `settings.json` and `keybindings.json` [apps/server/src/config.ts:156-157]()

Sources: [apps/server/src/config.ts:37-166]()

---

## 5. Background Service & Self-Update Lifecycle

T3 Code supports operation as a background service on Unix-like systems, enabling automatic update downloads and atomic handoffs with minimal downtime [apps/server/src/cloud/bootService.ts:37-133](), [apps/server/src/serviceLauncher.ts:47-63]().

### Boot Service Configuration

The `bootService.ts` module generates platform-specific service unit definitions:

-   **systemd Unit Files (Linux)**:
    `renderBootServiceUnit` produces systemd service units featuring:
    -   `Restart=always` and `RestartSec=5` [apps/server/src/cloud/bootService.ts:125-126]()
    -   `KillMode=mixed` to avoid killing child agent processes on server shutdown [apps/server/src/cloud/bootService.ts:119]()
    -   `OOMPolicy=continue` to allow kernel OOM resilience for agent siblings [apps/server/src/cloud/bootService.ts:124]()

-   **launchd Property Lists (macOS)**:
    `renderBootServicePlist` creates launch agent plists embedding program arguments, environment variables (`T3CODE_HOME`), and working directories with proper XML escaping [apps/server/src/cloud/bootService.ts:152-168]().

-   **Standalone Service Supervisor (`serviceLauncher.ts`)**:
    Operates outside Effect using Node built-ins to supervise server binaries (`t3 serve`), handle database backup safety probes (`databaseBackupBlocker`), enforce free disk space limits, manage active/trial child processes, and execute safe version handoffs [apps/server/src/serviceLauncher.ts:3-63]().

-   **Pinned Runtime Manager (`pinnedRuntime.ts`)**:
    Handles atomic downloads, archive verification, checksum checking, and extraction of specific release versions into the `runtime/versions/` directory [apps/server/src/cloud/pinnedRuntime.ts:30-101]().

Sources: [apps/server/src/cloud/bootService.ts:37-168](), [apps/server/src/cloud/bootService.test.ts:1-127](), [apps/server/src/serviceLauncher.ts:3-130](), [apps/server/src/cloud/pinnedRuntime.ts:30-178]()

---

## 6. Agent Session Scanning, Import & Setup Scripts

During startup and project initialization, the server performs workspace scanning and environment preparation:

-   **Agent Session Scanner (`AgentSessionScanner.ts`)**:
    Scans legacy or external AI coding agent session transcripts (Claude, Codex, Pi, etc.) stored in user home directories, parses transcript logs securely via streams, and allows session importing into T3 Code's orchestration store [apps/server/src/project/AgentSessionScanner.ts:1-165]().

-   **Project Setup Script Runner (`ProjectSetupScriptRunner.ts`)**:
    Executes configured project setup scripts (e.g., `vp i` or custom shell commands) inside newly created worktrees, handling prompt inspection, Nushell/PowerShell syntax escaping, and command completion observation [apps/server/src/project/ProjectSetupScriptRunner.ts:85-110]().

Sources: [apps/server/src/project/AgentSessionScanner.ts:1-165](), [apps/server/src/project/ProjectSetupScriptRunner.ts:1-110]()

---

## 7. Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
  CLI["CLI_Config_And_Ingestion"] --> Bootstrap["Server_Runtime_Startup"]
  Bootstrap --> CommandGate["makeCommandGate"]
  Bootstrap --> ServerCfg["Server_Config_And_Paths"]
  Bootstrap --> Runtime["Run_Server_Runtime"]

  BootService["Background_Service"] --> ServiceUnit["renderBootServiceUnit"]
  BootService --> ServicePlist["renderBootServicePlist"]
  Supervisor["Service_Launcher"] --> LauncherMain["main"]
  Scanner["Agent_Session_Scanner"] --> ScanSvc["AgentSessionScanner"]
  SetupRunner["Project_Setup_Runner"] --> SetupSvc["ProjectSetupScriptRunner"]

  CLI -.->|config.ts| cli_config_ts["apps/server/src/cli/config.ts"]
  Bootstrap -.->|serverRuntimeStartup.ts| srvStartup_ts["apps/server/src/serverRuntimeStartup.ts"]
  ServerCfg -.->|config.ts| server_config_ts["apps/server/src/config.ts"]
  BootService -.->|bootService.ts| bootService_ts["apps/server/src/cloud/bootService.ts"]
  Supervisor -.->|serviceLauncher.ts| srvLauncher_ts["apps/server/src/serviceLauncher.ts"]
  Scanner -.->|AgentSessionScanner.ts| agentScanner_ts["apps/server/src/project/AgentSessionScanner.ts"]
  SetupRunner -.->|ProjectSetupScriptRunner.ts| setupRunner_ts["apps/server/src/project/ProjectSetupScriptRunner.ts"]

  subgraph "Natural Language Space"
    CLI
    Bootstrap
    CommandGate
    ServerCfg
    Runtime
    BootService
    ServiceUnit
    ServicePlist
    Supervisor
    LauncherMain
    Scanner
    ScanSvc
    SetupRunner
    SetupSvc
  end

  subgraph "Code Entity Space"
    cli_config_ts
    srvStartup_ts
    server_config_ts
    bootService_ts
    srvLauncher_ts
    agentScanner_ts
    setupRunner_ts
  end
```
Sources: [apps/server/src/cli/config.ts:1-170](), [apps/server/src/serverRuntimeStartup.ts:59-148](), [apps/server/src/config.ts:37-110](), [apps/server/src/cloud/bootService.ts:37-167](), [apps/server/src/serviceLauncher.ts:3-130](), [apps/server/src/project/AgentSessionScanner.ts:1-165](), [apps/server/src/project/ProjectSetupScriptRunner.ts:85-110]()

---

# References

-   CLI configuration: [apps/server/src/cli/config.ts:1-170]()
-   Server startup & command gate: [apps/server/src/serverRuntimeStartup.ts:59-148](), [apps/server/src/serverRuntimeStartup.test.ts:1-159]()
-   Server configuration & paths: [apps/server/src/config.ts:37-166]()
-   Background service utilities: [apps/server/src/cloud/bootService.ts:37-167](), [apps/server/src/cloud/bootService.test.ts:1-127]()
-   Standalone service supervisor: [apps/server/src/serviceLauncher.ts:3-130](), [apps/server/src/serviceLauncher.test.ts:1-203]()
-   Pinned runtime installation: [apps/server/src/cloud/pinnedRuntime.ts:30-178]()
-   Agent session scanner: [apps/server/src/project/AgentSessionScanner.ts:1-165]()
-   Project setup script runner: [apps/server/src/project/ProjectSetupScriptRunner.ts:1-110]()

---

# Page: WebSocket & HTTP Server

# WebSocket & HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/McpAppWebView.tsx](apps/mobile/src/features/threads/McpAppWebView.tsx)
- [apps/mobile/src/features/threads/mcpAppSizing.ts](apps/mobile/src/features/threads/mcpAppSizing.ts)
- [apps/server/src/assets/AssetAccess.test.ts](apps/server/src/assets/AssetAccess.test.ts)
- [apps/server/src/assets/AssetAccess.ts](apps/server/src/assets/AssetAccess.ts)
- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/http.test.ts](apps/server/src/http.test.ts)
- [apps/server/src/http.ts](apps/server/src/http.ts)
- [apps/server/src/httpCors.ts](apps/server/src/httpCors.ts)
- [apps/server/src/mcpApps/McpAppRequests.test.ts](apps/server/src/mcpApps/McpAppRequests.test.ts)
- [apps/server/src/mcpApps/McpAppRequests.ts](apps/server/src/mcpApps/McpAppRequests.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/workspace/WorkspaceFileSystem.test.ts](apps/server/src/workspace/WorkspaceFileSystem.test.ts)
- [apps/server/src/workspace/WorkspaceFileSystem.ts](apps/server/src/workspace/WorkspaceFileSystem.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [apps/web/src/components/chat/McpAppFrame.browser.test.tsx](apps/web/src/components/chat/McpAppFrame.browser.test.tsx)
- [apps/web/src/components/chat/McpAppFrame.tsx](apps/web/src/components/chat/McpAppFrame.tsx)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/mcpApps.ts](packages/client-runtime/src/state/mcpApps.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/contracts/src/assets.ts](packages/contracts/src/assets.ts)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/shared/src/devProxy.ts](packages/shared/src/devProxy.ts)
- [packages/shared/src/mcpApp.test.ts](packages/shared/src/mcpApp.test.ts)
- [packages/shared/src/mcpApp.ts](packages/shared/src/mcpApp.ts)

</details>



## Purpose and scope

This page describes the backend’s HTTP and WebSocket-facing surface: HTTP response and asset helpers, static asset and attachment serving, MCP app HTML frame validation, request normalization, Effect RPC contracts used by WebSocket handlers in `ws.ts`, and per-method authorization scopes. The implementation handles dual HTTP and WebSocket serving, securely signing and inspecting assets, validating attachment uploads, and enforcing fine-grained environment access scopes. [apps/server/src/http.ts:1-56]() [apps/server/src/ws.ts:1-174]() [apps/server/src/assets/AssetAccess.ts:71-180]() [apps/server/src/assets/AssetAccess.test.ts:131-159]()

Sources: `[apps/server/src/http.ts:1-56]()` `[apps/server/src/ws.ts:1-174]()` `[apps/server/src/assets/AssetAccess.ts:71-180]()` `[apps/server/src/assets/AssetAccess.test.ts:131-159]()` `[packages/contracts/src/rpc.ts:98-110]()`

---

## Architecture and data flow

The server-facing code is divided across HTTP response/routing utilities, the large WebSocket RPC implementation (`ws.ts`), contracts defining RPC method names and payload schemas (`packages/contracts/src/rpc.ts`), and an authorization map (`RpcAuthorization.ts`) assigning required scopes to methods. `http.ts` imports HTTP primitives from Effect and asset/upload helpers; `ws.ts` imports HTTP and RPC primitives, contracts including `WsRpcGroup`, `WS_METHODS`, and orchestration method constants. [apps/server/src/http.ts:20-56]() [apps/server/src/ws.ts:102-108]() [apps/server/src/ws.ts:149-165]() [apps/server/src/auth/RpcAuthorization.ts:1-38]()

### HTTP and RPC responsibilities mapped to code entities

```mermaid
flowchart LR
    subgraph "Client requests"
        "HTTP request"["HTTP asset, upload, MCP app, or API request"]
        "RPC call"["WebSocket RPC call"]
    end

    subgraph "Server code entities"
        "http.ts"["apps/server/src/http.ts"]
        "AssetAccess"["AssetAccess.ts: ASSET_ROUTE_PREFIX, resolveAsset, readMcpAppHtml"]
        "AttachmentUpload"["AttachmentUpload.ts: storeAttachmentUpload"]
        "ws.ts"["apps/server/src/ws.ts: WsRpcGroup, WS_METHODS"]
        "RpcAuthorization"["RpcAuthorization.ts: RPC_REQUIRED_SCOPES"]
        "contracts"["packages/contracts/src/rpc.ts"]
    end

    "HTTP request" --> "http.ts"
    "http.ts" --> "AssetAccess"
    "http.ts" --> "AttachmentUpload"
    "RPC call" --> "ws.ts"
    "ws.ts" --> "contracts"
    "ws.ts" --> "RpcAuthorization"
```

Sources: `[apps/server/src/http.ts:20-56]()` `[apps/server/src/assets/AssetAccess.ts:58-72]()` `[apps/server/src/ws.ts:102-108]()` `[apps/server/src/auth/RpcAuthorization.ts:1-42]()` `[packages/contracts/src/rpc.ts:98-110]()` 

### Request lifecycle overview

The HTTP listener and WebSocket upgrade pipeline route inbound requests through authentication/authorization gates, normalize payloads against Effect schemas, and either dispatch RPC methods or stream asset/MCP-app data. [apps/server/src/http.ts:20-56]() [apps/server/src/ws.ts:102-108]() [apps/server/src/auth/RpcAuthorization.ts:38-42]()

```mermaid
sequenceDiagram
    participant "Client"
    participant "HTTP surface" as "http.ts"
    participant "Asset resolver" as "AssetAccess.ts"
    participant "RPC surface" as "ws.ts"
    participant "Scope map" as "RpcAuthorization.ts"

    "Client"->>"HTTP surface": "HTTP request / MCP App frame"
    "HTTP surface"->>"Asset resolver": "Asset resolution or MCP HTML read"
    "Asset resolver"-->>"Client": "Asset response / HTML payload"

    "Client"->>"RPC surface": "WebSocket RPC method request"
    "RPC surface"->>"Scope map": "Method-to-scope policy check"
    "Scope map"-->>"RPC surface": "Required authorization scope"
    "RPC surface"-->>"Client": "RPC result or stream subscription"
```

Sources: `[apps/server/src/http.ts:20-56]()` `[apps/server/src/assets/AssetAccess.ts:51-72]()` `[apps/server/src/ws.ts:102-108]()` `[apps/server/src/auth/RpcAuthorization.ts:38-60]()` 

---

## HTTP server functionality

### HTTP utilities and route-related modules

`http.ts` imports Effect HTTP router, request, response, middleware, and API-builder modules. It also imports asset resolution and response helpers, attachment upload functions, environment authentication helpers, CORS configuration, and scheduled-task webhook route prefixes. [apps/server/src/http.ts:20-56]()

| Concern | Code entities visible in the implementation | What the module establishes |
|---|---|---|
| Asset access | `ASSET_ROUTE_PREFIX`, `readMcpAppHtml`, `resolveAsset` | Imports asset route prefixes and resolution helpers. [apps/server/src/http.ts:31-35]() |
| Attachment uploads | `ATTACHMENT_UPLOAD_ROUTE_PREFIX`, `storeAttachmentUpload`, `validateAttachmentUploadToken` | Imports upload storage and token-validation functions. [apps/server/src/http.ts:36-40]() |
| Environment authentication | `EnvironmentAuth`, `annotateEnvironmentRequest`, `failEnvironmentScopeRequired` | Imports environment-auth and HTTP failure helpers. [apps/server/src/http.ts:42-50]() |
| CORS | `browserApiCorsAllowedHeaders`, `browserApiCorsAllowedMethods`, `DESKTOP_RENDERER_ORIGINS` | Imports browser API CORS policy values and desktop renderer origins. [apps/server/src/http.ts:52-56]() |
| Webhook routing | `WEBHOOK_ROUTE_PREFIX` | Imports the scheduled-task webhook prefix. [apps/server/src/http.ts:50-52]() |
| Trace proxy | `OTLP_TRACES_PROXY_PATH`, `decodeOtlpTraceRecords` | Defines the trace-proxy path and trace record decoding. [apps/server/src/http.ts:9-10]() [apps/server/src/http.ts:58-58]() |

Sources: `[apps/server/src/http.ts:9-10]()` `[apps/server/src/http.ts:20-56]()` `[apps/server/src/http.ts:58-58]()` 

### Asset responses, downloads, and byte ranges

`assetResponseHeaders` constructs cache and content-sniffing headers and selects content handling based on download intent, MIME type, and file extension. Downloads receive a `Content-Disposition` value and a sandbox policy; unsafe or document-like download MIME types fall back to `application/octet-stream`. Inline audio/video MIME types are accepted, while inline HTML receives a sandboxed Content Security Policy. [apps/server/src/http.ts:59-74]() [apps/server/src/http.ts:76-137]()

`downloadContentDisposition` sanitizes control characters, quotes, and backslashes in filenames, creates ASCII fallbacks, and adds UTF-8 extended filename parameters when needed. `assetByteRange` parses single byte ranges and returns range descriptions, unsatisfiable results, or `null` for invalid input. [apps/server/src/http.ts:76-91]() [apps/server/src/http.ts:139-159]()

Sources: `[apps/server/src/http.ts:59-159]()` 

---

## Static assets, attachment access rules, and MCP app frames

### Asset access rules and signed claims

Asset access uses signed claims with distinct kinds for workspace files, exact workspace paths, media files, attachments, favicons, native app icons, tool-output images, and source-control media. Claims include expiration times and bind workspace roots, paths, file identities, or attachment IDs. [apps/server/src/assets/AssetAccess.ts:71-80]() [apps/server/src/assets/AssetAccess.ts:111-180]()

| Asset claim kind | Bound data visible in the schema |
|---|---|
| `workspace-file` | `workspaceRoot`, `baseRelativePath`, expiration. [apps/server/src/assets/AssetAccess.ts:111-118]() |
| `workspace-file-exact` | `workspaceRoot`, `relativePath`, expiration. [apps/server/src/assets/AssetAccess.ts:119-126]() |
| `media-file-exact` | `filePath`, optional download flag, device and inode identity, expiration. [apps/server/src/assets/AssetAccess.ts:127-134]() |
| `attachment` | `attachmentId`, optional download, filename, MIME type, render intent, expiration. [apps/server/src/assets/AssetAccess.ts:135-144]() |
| `project-favicon` / `project-favicon-external` | Workspace-relative or external file reference and expiration. [apps/server/src/assets/AssetAccess.ts:145-157]() |
| `native-app-icon` | Native app reference and expiration. [apps/server/src/assets/AssetAccess.ts:158-163]() |
| `tool-output-image` | `threadId`, `itemId`, image index, expiration. [apps/server/src/assets/AssetAccess.ts:164-171]() |
| Source-control media | URL, working directory (`cwd`), and expiration. [apps/server/src/assets/AssetAccess.ts:172-180]() |

Sources: `[apps/server/src/assets/AssetAccess.ts:71-90]()` `[apps/server/src/assets/AssetAccess.ts:111-180]()` 

### MCP app HTML frames and size limits

MCP app HTML frames are read and validated via `readMcpAppHtml` in `AssetAccess.ts`, which enforces `MCP_APP_MAX_HTML_BYTES` limits to protect the server and client rendering surfaces against oversized snapshots. Files exceeding the size limit are rejected (`null` return), while valid snapshots preserve UTF-8 bytes across stream chunks and accept empty snapshots. [apps/server/src/assets/AssetAccess.test.ts:131-165]() [packages/shared/src/mcpApp.ts:1-25]()

Sources: `[apps/server/src/assets/AssetAccess.ts:33-37]()` `[apps/server/src/assets/AssetAccess.test.ts:131-165]()` `[packages/shared/src/mcpApp.ts:1-25]()`

---

## WebSocket RPC system and request normalization

### `ws.ts` routing and protocol negotiation

`ws.ts` wires the WebSocket server and Effect RPC groups. It imports `ORCHESTRATION_PROTOCOL_QUERY_PARAM` and `ORCHESTRATION_PROTOCOL_VERSION` (`2`), validating incoming connections and mapping requests to methods defined in `WsRpcGroup`. [apps/server/src/ws.ts:51-61]() [apps/server/src/ws.ts:99-108]() [packages/contracts/src/environment.ts:13-16]()

Request normalization extracts environment tokens, capabilities (such as `CLIENT_CAPABILITIES_QUERY_PARAM` and `SETTINGS_SECRET_REFERENCES_CAPABILITY`), and orchestration protocol headers (`x-t3-orchestration-protocol`), ensuring backward compatibility with older client payloads while routing structured streams for threads (`subscribeThread`), shell execution (`subscribeShell`), and project operations. [apps/server/src/ws.ts:51-70]() [packages/contracts/src/environment.ts:13-21]()

Sources: `[apps/server/src/ws.ts:51-70]()` `[apps/server/src/ws.ts:99-108]()` `[packages/contracts/src/environment.ts:13-21]()`

---

## RPC method authorization scopes

`RPC_REQUIRED_SCOPES` in `RpcAuthorization.ts` maps RPC method tags to required environment authorization scopes. [apps/server/src/auth/RpcAuthorization.ts:1-32]() [apps/server/src/auth/RpcAuthorization.ts:38-125]()

| Method group | Example method | Required scope |
|---|---|---|
| Orchestration command dispatch | `ORCHESTRATION_V2_WS_METHODS.dispatchCommand` | `AuthOrchestrationOperateScope`. [apps/server/src/auth/RpcAuthorization.ts:40-45]() |
| Orchestration reads and subscriptions | `getTurnDiff`, `searchThreads`, `subscribeThread` | `AuthOrchestrationReadScope`. [apps/server/src/auth/RpcAuthorization.ts:45-60]() |
| Project mutation | `WS_METHODS.projectsMutate` | `AuthOrchestrationOperateScope`. [apps/server/src/auth/RpcAuthorization.ts:61-62]() |
| Provider management | `providerAuthStart`, `serverUpdateProvider` | `AuthProvidersManageScope`. [apps/server/src/auth/RpcAuthorization.ts:64-75]() |
| Server maintenance | `serverUpdateServer`, `serverCommitDesktopUpdate` | `AuthEnvironmentMaintainScope`. [apps/server/src/auth/RpcAuthorization.ts:81-83]() |
| Settings writes | `serverUpdateSettings`, keybinding mutations | `AuthSettingsWriteScope`. [apps/server/src/auth/RpcAuthorization.ts:84-89]() |
| Diagnostics | `serverGetTraceDiagnostics`, process/resource history | `AuthDiagnosticsReadScope`. [apps/server/src/auth/RpcAuthorization.ts:101-109]() |
| Relay operations | `cloudGetRelayClientStatus`, `cloudInstallRelayClient` | `AuthRelayReadScope` and `AuthRelayWriteScope`. [apps/server/src/auth/RpcAuthorization.ts:121-122]() |

Sources: `[apps/server/src/auth/RpcAuthorization.ts:38-125]()`

### Authorization policy mapped to code entities

```mermaid
flowchart TD
    "RPC method"["RPC method tag"]
    "RPC_REQUIRED_SCOPES"["RPC_REQUIRED_SCOPES"]
    "Read scope"["AuthOrchestrationReadScope"]
    "Operate scope"["AuthOrchestrationOperateScope"]
    "Provider scope"["AuthProvidersManageScope"]
    "Maintain scope"["AuthEnvironmentMaintainScope"]
    "Scope response"["authScopeRequiredResponse / EnvironmentAuthorizationError"]

    "RPC method" --> "RPC_REQUIRED_SCOPES"
    "RPC_REQUIRED_SCOPES" --> "Read scope"
    "RPC_REQUIRED_SCOPES" --> "Operate scope"
    "RPC_REQUIRED_SCOPES" --> "Provider scope"
    "RPC_REQUIRED_SCOPES" --> "Maintain scope"
    "RPC_REQUIRED_SCOPES" --> "Scope response"
```

Sources: `[apps/server/src/auth/RpcAuthorization.ts:1-36]()` `[apps/server/src/auth/RpcAuthorization.ts:38-83]()` 

---

## Key code entities

| Code entity | Role established by implementation |
|---|---|
| `apps/server/src/http.ts` | Imports Effect HTTP primitives and asset/upload/auth helpers; defines header generation and range parsing. [apps/server/src/http.ts:20-56]() [apps/server/src/http.ts:76-159]() |
| `apps/server/src/ws.ts` | Implements WebSocket RPC server routing, stream handlers, and integration with Orchestrator services. [apps/server/src/ws.ts:99-165]() |
| `apps/server/src/assets/AssetAccess.ts` | Validates signed asset claims, resolves workspace and attachment files, and reads MCP app HTML frames with size boundaries. [apps/server/src/assets/AssetAccess.ts:71-180]() [apps/server/src/assets/AssetAccess.test.ts:131-159]() |
| `RPC_REQUIRED_SCOPES` | Associates RPC method tags with required environment authorization scopes in `RpcAuthorization.ts`. [apps/server/src/auth/RpcAuthorization.ts:38-125]() |
| `ASSET_ROUTE_PREFIX` | Defines the asset path prefix (`/api/assets`). [apps/server/src/assets/AssetAccess.ts:71-71]() |
| `ORCHESTRATION_PROTOCOL_VERSION` | Defines protocol version `2` and query/header negotiation tokens. [packages/contracts/src/environment.ts:13-16]() |

Sources: `[apps/server/src/http.ts:20-56]()` `[apps/server/src/ws.ts:99-165]()` `[apps/server/src/assets/AssetAccess.ts:71-180]()` `[apps/server/src/assets/AssetAccess.test.ts:131-159]()` `[apps/server/src/auth/RpcAuthorization.ts:38-125]()` `[packages/contracts/src/environment.ts:13-16]()`

---

# Page: Orchestration Engine

# Orchestration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



The Orchestration Engine is the core coordination system within the T3Code backend responsible for managing AI interactions, thread/run lifecycle, and turn execution [apps/server/src/orchestration-v2/Orchestrator.ts:1-187](). It orchestrates the flow of client commands into immutable domain events through decider logic. These events drive projection store read models and asynchronous background reactors, enabling features such as multi-provider AI session management, thread history tracking, and workspace state synchronization.

The orchestration system is built on event sourcing and CQRS principles, where commands are validated and executed by pure decider functions producing events stored persistently in SQLite. These events are projected into read models optimized for querying and also trigger effect workers and reactors that communicate with AI providers and external version control services.

For deep technical details covering command dispatch, event emission, `ProjectionStoreV2` tables, thread history paging, and SQLite persistence, see the child page [Commands, Events & Projections](#5.3.1). For the implementation of run execution services, provider sessions, effect outboxes, restart continuations, and reactors, see [Turn Execution, Recovery & Reactors](#5.3.2).

---

## Architecture & Core Services

At a high level, the orchestration engine consists of:

- **`Orchestrator`**: The central coordination service handling command dispatch, validation, and event routing [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]().
- **`ProjectionStoreV2`**: The persistence-backed service that consumes domain events to maintain queryable read models representing thread shells, runs, and messages [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]().
- **`ProviderSessionManagerV2`**: Manages live provider session residency, idle release, and cleanup on runtime failures [apps/server/src/orchestration-v2/Orchestrator.ts:180-187]().
- **`ThreadManagementService`**: Coordinates high-level thread operations, messaging send modes, and thread transcript derivation [apps/server/src/orchestration-v2/ThreadManagementService.ts:148-176]().

### Orchestration Engine Architecture Diagram

```mermaid
graph TB
    subgraph "ServiceLayer"
        direction TB
        Orchestrator[""Orchestrator (apps/server/src/orchestration-v2/Orchestrator.ts)""]
        ProjectionStore[""ProjectionStoreV2 (apps/server/src/orchestration-v2/ProjectionStore.ts)""]
        ThreadManagementService[""ThreadManagementService (apps/server/src/orchestration-v2/ThreadManagementService.ts)""]
    end

    subgraph "RuntimeLayer"
        direction TB
        ProviderSessionManager[""ProviderSessionManagerV2 (apps/server/src/orchestration-v2/Orchestrator.ts)""]
        EffectOutbox[""EffectOutboxV2 (apps/server/src/orchestration-v2/EffectOutbox.ts)""]
    end

    Orchestrator --> ProjectionStore
    Orchestrator --> ThreadManagementService
    Orchestrator --> ProviderSessionManager
    Orchestrator --> EffectOutbox
```

Sources:  
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]()  
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/orchestration-v2/ThreadManagementService.ts:148-176]()

---

## Commands, Events & Projections

Command dispatch is the entry point for all mutations within the orchestration subsystem. Commands are validated against project and thread policies before emitting domain events. These events are captured by `EventSinkV2` and recorded in the underlying event store and projection tables, ensuring complete auditability and reproducible thread states.

For full details on command validation, event emission, `ProjectionStoreV2` query paths, thread history paging, search/FTS indexing, and SQLite migrations, see [Commands, Events & Projections](#5.3.1).

Sources:  
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]()  
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/persistence/Migrations.ts:1-99]()

---

## Turn Execution, Recovery & Reactors

Outbound AI interactions, turn executions, and background synchronizations are managed via dedicated execution services and reactors. `RunExecutionService` and provider turn start services orchestrate interactions with provider runtimes, while the `EffectOutbox` guarantees durable side effect delivery. Additionally, background reactors handle pull request watches, run finalization, and thread settlement.

For in-depth coverage of run execution, provider session management, effect workers, restart continuation recovery, and pull request watch reactors, see [Turn Execution, Recovery & Reactors](#5.3.2).

Sources:  
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]()  
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts:35-86]()
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts:70-86]()

---

## Bridging Natural Language Concepts to Code Entities

The following diagrams map high-level orchestration concepts directly to code artifacts in the codebase.

### Diagram 1: Orchestration System Components to Code Entities

```mermaid
graph TD
  UserCommands[""User Commands""]
  Orchestrator[""Orchestrator (apps/server/src/orchestration-v2/Orchestrator.ts)""]
  ProjectionStore[""ProjectionStoreV2 (apps/server/src/orchestration-v2/ProjectionStore.ts)""]
  ProviderSessionManager[""ProviderSessionManagerV2 (apps/server/src/orchestration-v2/Orchestrator.ts)""]
  PullRequestWatchReactor[""PullRequestWatchReactor (apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)""]
  CodexAdapter[""CodexAdapterV2 (apps/server/src/orchestration-v2/runtimeLayer.test.ts)""]

  UserCommands --> Orchestrator
  Orchestrator --> ProjectionStore
  Orchestrator --> ProviderSessionManager
  ProviderSessionManager --> CodexAdapter
  ProjectionStore --> PullRequestWatchReactor
```

Sources:
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]()
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts:35-86]()
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts:80-90]()

### Diagram 2: Thread Execution & Projection Model to Code Entities

```mermaid
graph LR
  ThreadContracts[""OrchestrationV2AppThread (packages/contracts/src/orchestrationV2.ts)""]
  ThreadExecution[""ThreadManagementService (apps/server/src/orchestration-v2/ThreadManagementService.ts)""]
  ProjectionStore[""ProjectionStoreV2 (apps/server/src/orchestration-v2/ProjectionStore.ts)""]

  ProjectionStore --> ThreadContracts
  ThreadContracts --> ThreadExecution
```

Sources:
- [packages/contracts/src/orchestrationV2.ts:167-178]()
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/orchestration-v2/ThreadManagementService.ts:148-176]()

---

## Summary

The Orchestration Engine unifies AI interaction, thread/run lifecycles, and turn execution [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]() through event sourcing and robust projection persistence [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191](). 

For full technical details, see these child pages:

- [Commands, Events & Projections](#5.3.1) — Orchestrator command dispatch and validation, event emission via EventSink, ProjectionStoreV2 tables and read paths, thread history paging/merging, thread search/FTS index, SQLite persistence and migrations.  
- [Turn Execution, Recovery & Reactors](#5.3.2) — RunExecutionService/ProviderTurnStartService, ProviderSessionManager, EffectWorker and EffectOutbox, restart continuation and ProviderRuntimeRecoveryService, run finalization, thread settlement, PR watch/sync reactors, context handoff and thread forking.

---

Sources:  
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-187]()  
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/orchestration-v2/ThreadManagementService.ts:148-176]()
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts:35-86]()

---

# Page: Commands, Events & Projections

# Commands, Events & Projections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/references/sqlite-fixtures.md](.agents/skills/test-t3-app/references/sqlite-fixtures.md)
- [apps/mobile/src/state/olderSettledShelf.ts](apps/mobile/src/state/olderSettledShelf.ts)
- [apps/server/scripts/t3-sqlite-state.test.ts](apps/server/scripts/t3-sqlite-state.test.ts)
- [apps/server/scripts/t3-sqlite-state.ts](apps/server/scripts/t3-sqlite-state.ts)
- [apps/server/src/cli/theme.test.ts](apps/server/src/cli/theme.test.ts)
- [apps/server/src/cli/theme.ts](apps/server/src/cli/theme.ts)
- [apps/server/src/mcp/AcpMcpStdioBridge.test.ts](apps/server/src/mcp/AcpMcpStdioBridge.test.ts)
- [apps/server/src/mcp/AcpMcpStdioBridge.ts](apps/server/src/mcp/AcpMcpStdioBridge.ts)
- [apps/server/src/mcp/McpSessionRegistry.testkit.ts](apps/server/src/mcp/McpSessionRegistry.testkit.ts)
- [apps/server/src/mcp/toolkits/theme/handlers.test.ts](apps/server/src/mcp/toolkits/theme/handlers.test.ts)
- [apps/server/src/mcp/toolkits/theme/handlers.ts](apps/server/src/mcp/toolkits/theme/handlers.ts)
- [apps/server/src/mcp/toolkits/theme/tools.ts](apps/server/src/mcp/toolkits/theme/tools.ts)
- [apps/server/src/observability/EventLoopMonitor.test.ts](apps/server/src/observability/EventLoopMonitor.test.ts)
- [apps/server/src/observability/EventLoopMonitor.ts](apps/server/src/observability/EventLoopMonitor.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectSettingsUpgrade.integration.test.ts](apps/server/src/orchestration-v2/ProjectSettingsUpgrade.integration.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.test.ts](apps/server/src/orchestration-v2/ThreadSearch.test.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.ts](apps/server/src/orchestration-v2/ThreadSearch.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/messageSearchIndex.ts](apps/server/src/orchestration-v2/messageSearchIndex.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.test.ts](apps/server/src/persistence/Migrations.test.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/071_PeerLinkFence.ts](apps/server/src/persistence/Migrations/071_PeerLinkFence.ts)
- [apps/server/src/persistence/Migrations/072_WaitingLinkRequestIndex.ts](apps/server/src/persistence/Migrations/072_WaitingLinkRequestIndex.ts)
- [apps/server/src/persistence/Migrations/078_DropOrchestrationEventCorrelationIndex.ts](apps/server/src/persistence/Migrations/078_DropOrchestrationEventCorrelationIndex.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/Sqlite.test.ts](apps/server/src/persistence/Sqlite.test.ts)
- [apps/server/src/persistence/Sqlite.ts](apps/server/src/persistence/Sqlite.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/web/src/components/chat/ChatComposer.tsx](apps/web/src/components/chat/ChatComposer.tsx)
- [apps/web/src/components/chat/composerCommandKey.ts](apps/web/src/components/chat/composerCommandKey.ts)
- [apps/web/src/composer-list-continuation.test.ts](apps/web/src/composer-list-continuation.test.ts)
- [apps/web/src/composer-list-continuation.ts](apps/web/src/composer-list-continuation.ts)
- [apps/web/src/composer-logic.test.ts](apps/web/src/composer-logic.test.ts)
- [apps/web/src/composer-logic.ts](apps/web/src/composer-logic.ts)
- [apps/web/src/state/olderSettledShelf.browser.test.tsx](apps/web/src/state/olderSettledShelf.browser.test.tsx)
- [apps/web/src/state/olderSettledShelf.ts](apps/web/src/state/olderSettledShelf.ts)
- [docs/internals/composer-editors.md](docs/internals/composer-editors.md)
- [docs/internals/legacy-orchestration-migration.md](docs/internals/legacy-orchestration-migration.md)
- [docs/user/composer.md](docs/user/composer.md)
- [evals/mcp-tool-use/cases/themes.ndjson](evals/mcp-tool-use/cases/themes.ndjson)
- [packages/client-runtime/src/connection/hostFreeze.ts](packages/client-runtime/src/connection/hostFreeze.ts)
- [packages/client-runtime/src/state/olderSettledThreads.test.ts](packages/client-runtime/src/state/olderSettledThreads.test.ts)
- [packages/client-runtime/src/state/olderSettledThreads.ts](packages/client-runtime/src/state/olderSettledThreads.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)
- [packages/shared/src/composerTrigger.test.ts](packages/shared/src/composerTrigger.test.ts)
- [packages/shared/src/composerTrigger.ts](packages/shared/src/composerTrigger.ts)
- [packages/shared/src/nodeSqliteClient.test.ts](packages/shared/src/nodeSqliteClient.test.ts)
- [packages/shared/src/nodeSqliteClient.ts](packages/shared/src/nodeSqliteClient.ts)
- [scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts](scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts)
- [scripts/scenarios/thread-search-finds-accented-message.e2e.ts](scripts/scenarios/thread-search-finds-accented-message.e2e.ts)
- [scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts](scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts)

</details>



This section covers the core event sourcing architecture powering the T3Code orchestration engine. It details orchestrator command dispatch and validation, immutable event emission via `EventSinkV2`, `ProjectionStoreV2` denormalized tables and query paths, thread history paging and merging, thread search/FTS indexing, and SQLite persistence backed by versioned migrations.

---

## Command Processing & Invariants

Commands express user or system intents to modify the state of a thread, project, or run. The orchestration layer intercepts these commands, validates prerequisites, injects provenance metadata, and hydrates required thread contexts before committing events.

- **Command Provenance**: `ThreadManagementService` associates provenance (`createdBy`, `creationSource`) with commands via execution metadata wrapping functions such as `withCreationProvenance` [apps/server/src/orchestration-v2/ThreadManagementService.ts:77-105]().
- **Existing Thread Mapping**: `existingThreadIdsForCommand` inspects command types (e.g., `thread.fork`, `thread.merge_back`, `message.dispatch`) to determine which threads must be loaded or hydrated into memory before execution [apps/server/src/orchestration-v2/ThreadManagementService.ts:107-141]().
- **Command Validation and Routing**: The orchestrator (`Orchestrator.ts`) processes validated commands through transaction boundaries, enforcing run concurrency policies, follow-up modes, and state machine invariants.

```mermaid
graph TB
    sub531_NaturalLanguage["Client Command Intent"] --> sub531_ThreadManagement["ThreadManagementService<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_ThreadManagement --> sub531_Provenance["withCreationProvenance<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_Provenance --> sub531_ExistingThreads["existingThreadIdsForCommand<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_ExistingThreads --> sub531_Orchestrator["Orchestrator<br/>(apps/server/src/orchestration-v2/Orchestrator.ts)"]
```

**Sources:** [apps/server/src/orchestration-v2/ThreadManagementService.ts:77-141](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-188]()

---

## Event Emission via EventSink

Once a command is validated and executed, domain events are generated and committed through the event sinking layer.

- **Event Sinking**: `EventSinkV2` handles writing events to the durable event store and updating the denormalized read model [apps/server/src/orchestration-v2/EventSink.ts:1-143]().
- **Conditional Writes**: It implements race-prevention checks such as `writeIfRunCurrent` and `writeIfProviderThreadOwner` to reject stale or conflicting transitions [apps/server/src/orchestration-v2/EventSink.ts:70-137]().
- **Effect Outbox**: Durable side effects and asynchronous workflows are dispatched safely through `EffectOutbox` to ensure fault tolerance across server restarts [apps/server/src/orchestration-v2/EffectOutbox.ts:1-150]().

```mermaid
graph LR
    sub531_Command["Command Execution"] --> sub531_EventSink["EventSinkV2<br/>(apps/server/src/orchestration-v2/EventSink.ts)"]
    sub531_EventSink -->|"Conditional Write"| sub531_Store["Event Store & Projections"]
    sub531_EventSink -->|"Durable Side Effects"| sub531_Outbox["EffectOutbox<br/>(apps/server/src/orchestration-v2/EffectOutbox.ts)"]
```

**Sources:** [apps/server/src/orchestration-v2/EventSink.ts:1-143](), [apps/server/src/orchestration-v2/EffectOutbox.ts:1-150]()

---

## ProjectionStoreV2 Tables and Read Paths

The `ProjectionStoreV2` service manages materialized views of threads, runs, messages, and turn items within SQLite [apps/server/src/orchestration-v2/ProjectionStore.ts:1-181]().

### Projection Architecture

```mermaid
classDiagram
    class ProjectionStoreV2 {
        +apply(event: OrchestrationV2DomainEvent) Effect<OrchestrationV2StoredEvent>
        +getThreadProjection(threadId: ThreadId) Effect<OrchestrationV2ThreadProjection>
        +searchThreads(input: OrchestrationV2SearchThreadInput) Effect<OrchestrationV2SearchThreadResult>
        +getTimelinePage(threadId: ThreadId, options: ProjectionTimelinePageOptions) Effect<OrchestrationV2ThreadHistoryPage>
    }
    class OrchestrationV2ThreadProjection {
        +OrchestrationV2AppThread thread
        +ReadonlyArray<OrchestrationV2Run> runs
        +ReadonlyArray<OrchestrationV2ConversationMessage> messages
        +ReadonlyArray<OrchestrationV2TurnItem> turnItems
    }
    ProjectionStoreV2 --> OrchestrationV2ThreadProjection
```

- **Error Handling**: Explicit tagged errors (`ProjectionStoreApplyEventError`, `ProjectionStoreSetupError`, `ProjectionStoreThreadNotFoundError`, and `ProjectionStoreReadError`) manage failures during projection updates and queries [apps/server/src/orchestration-v2/ProjectionStore.ts:123-175]().
- **Candidate Filtering**: Lightweight types such as `ProjectionLimitRecoveryCandidate` extract minimal field subsets for background workers and settlement checks without loading full conversation trees [apps/server/src/orchestration-v2/ProjectionStore.ts:177-191]().

**Sources:** [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

## Thread History Paging and Merging

Thread transcripts and timelines can grow exceptionally large. The orchestration engine implements specialized paging strategies to handle this efficiently.

- **Paging Policies**: The `threadHistoryPaging.ts` module defines structural limits (`THREAD_HISTORY_MAX_RAW_TURNS`, `THREAD_HISTORY_PAGE_POLICY`) and cursor encoding/decoding (`encodeThreadHistoryCursor`, `decodeThreadHistoryCursor`) to page timeline items safely [apps/server/src/orchestration-v2/threadHistoryPaging.ts:100-121]().
- **Client Merging**: Client runtimes merge paginated chunks smoothly using state utilities defined in `@t3tools/client-runtime` to maintain a consistent UI timeline.

```mermaid
graph TD
    sub531_ClientRequest["Client Request Page"] --> sub531_ProjectionStore["ProjectionStoreV2.getTimelinePage<br/>(apps/server/src/orchestration-v2/ProjectionStore.ts)"]
    sub531_ProjectionStore --> sub531_PagingEngine["threadHistoryPaging<br/>(apps/server/src/orchestration-v2/threadHistoryPaging.ts)"]
    sub531_PagingEngine -->|"Cursor Decode/Encode"| sub531_PageResult["OrchestrationV2ThreadHistoryPage"]
```

**Sources:** [apps/server/src/orchestration-v2/ProjectionStore.ts:1-181](), [apps/server/src/orchestration-v2/threadHistoryPaging.ts:100-121]()

---

## Thread Search & Full-Text Search Index

Fast searching across threads and message history is supported via dedicated search indexes.

- **Message Search Index**: `messageSearchIndex.ts` extracts readable text snippets (`readableSearchText`) and builds search indexes over conversation items and tool outputs [apps/server/src/orchestration-v2/messageSearchIndex.ts:1-101]().
- **Thread Search Service**: `ThreadSearch.ts` executes fast full-text searches across project threads, matching query parameters against stored projections and metadata [apps/server/src/orchestration-v2/ThreadSearch.ts:1-100]().

**Sources:** [apps/server/src/orchestration-v2/messageSearchIndex.ts:1-101](), [apps/server/src/orchestration-v2/ThreadSearch.ts:1-100]()

---

## SQLite Persistence and Migrations

Persistence is handled via `node:sqlite` integrated with Effect-SQL (`nodeSqliteClient.ts` and `Sqlite.ts`).

- **Connection Management**: `nodeSqliteClient.ts` provides robust connection pooling, transaction wrappers, and read-only context protection (`readOnly`) [packages/shared/src/nodeSqliteClient.ts:32-52]().
- **Migration Pipeline**: Schema evolution is managed via sequential, versioned TypeScript migration files (`Migration0001` through `Migration0089+`) registered in `Migrations.ts` [apps/server/src/persistence/Migrations.ts:1-99](). These execute automatically upon server bootstrap to guarantee schema consistency.

```mermaid
sequenceDiagram
    participant sub531_Bootstrap as ServerBootstrap
    participant sub531_Sqlite as SqlitePersistence<br/>(apps/server/src/persistence/Sqlite.ts)
    participant sub531_Migrator as Migrations<br/>(apps/server/src/persistence/Migrations.ts)
    participant sub531_Client as nodeSqliteClient<br/>(packages/shared/src/nodeSqliteClient.ts)

    sub531_Bootstrap->>sub531_Sqlite: Initialize persistence layer
    sub531_Sqlite->>sub531_Migrator: Run pending database migrations (001 to 089)
    sub531_Migrator->>sub531_Client: Execute schema DDL inside transaction
    sub531_Client-->>sub531_Migrator: Migration complete
    sub531_Migrator-->>sub531_Bootstrap: Database ready
```

**Sources:** [packages/shared/src/nodeSqliteClient.ts:32-52](), [apps/server/src/persistence/Migrations.ts:1-99]()

---

# Page: Turn Execution, Recovery & Reactors

# Turn Execution, Recovery & Reactors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/useStartSideChat.ts](apps/mobile/src/features/threads/useStartSideChat.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)
- [apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts](apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffBudget.test.ts](apps/server/src/orchestration-v2/ContextHandoffBudget.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffDelivery.ts](apps/server/src/orchestration-v2/ContextHandoffDelivery.ts)
- [apps/server/src/orchestration-v2/ContextHandoffService.test.ts](apps/server/src/orchestration-v2/ContextHandoffService.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffService.ts](apps/server/src/orchestration-v2/ContextHandoffService.ts)
- [apps/server/src/orchestration-v2/EffectOutbox.ts](apps/server/src/orchestration-v2/EffectOutbox.ts)
- [apps/server/src/orchestration-v2/EffectWorker.test.ts](apps/server/src/orchestration-v2/EffectWorker.test.ts)
- [apps/server/src/orchestration-v2/EffectWorker.ts](apps/server/src/orchestration-v2/EffectWorker.ts)
- [apps/server/src/orchestration-v2/EventSink.test.ts](apps/server/src/orchestration-v2/EventSink.test.ts)
- [apps/server/src/orchestration-v2/EventSink.ts](apps/server/src/orchestration-v2/EventSink.ts)
- [apps/server/src/orchestration-v2/FoundationPersistence.test.ts](apps/server/src/orchestration-v2/FoundationPersistence.test.ts)
- [apps/server/src/orchestration-v2/ProjectionRecovery.test.ts](apps/server/src/orchestration-v2/ProjectionRecovery.test.ts)
- [apps/server/src/orchestration-v2/ProjectionSettlement.test.ts](apps/server/src/orchestration-v2/ProjectionSettlement.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts](apps/server/src/orchestration-v2/ProviderSessionManager.test.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.ts](apps/server/src/orchestration-v2/ProviderSessionManager.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.ts)
- [apps/server/src/orchestration-v2/PullRequestSyncReactor.test.ts](apps/server/src/orchestration-v2/PullRequestSyncReactor.test.ts)
- [apps/server/src/orchestration-v2/PullRequestSyncReactor.ts](apps/server/src/orchestration-v2/PullRequestSyncReactor.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.test.ts](apps/server/src/orchestration-v2/RestartContinuation.test.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.ts](apps/server/src/orchestration-v2/RestartContinuation.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.test.ts](apps/server/src/orchestration-v2/RunExecutionService.test.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.ts](apps/server/src/orchestration-v2/RunExecutionService.ts)
- [apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts](apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts)
- [apps/server/src/orchestration-v2/ThreadFork.execution.test.ts](apps/server/src/orchestration-v2/ThreadFork.execution.test.ts)
- [apps/server/src/orchestration-v2/ThreadForkService.test.ts](apps/server/src/orchestration-v2/ThreadForkService.test.ts)
- [apps/server/src/orchestration-v2/ThreadForkService.ts](apps/server/src/orchestration-v2/ThreadForkService.ts)
- [apps/server/src/orchestration-v2/ThreadPullRequestService.test.ts](apps/server/src/orchestration-v2/ThreadPullRequestService.test.ts)
- [apps/server/src/orchestration-v2/ThreadPullRequestService.ts](apps/server/src/orchestration-v2/ThreadPullRequestService.ts)
- [apps/server/src/orchestration-v2/ThreadSettlementService.test.ts](apps/server/src/orchestration-v2/ThreadSettlementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadSettlementService.ts](apps/server/src/orchestration-v2/ThreadSettlementService.ts)
- [apps/server/src/orchestration-v2/TurnItemPositionStore.test.ts](apps/server/src/orchestration-v2/TurnItemPositionStore.test.ts)
- [apps/server/src/orchestration-v2/TurnItemPositionStore.ts](apps/server/src/orchestration-v2/TurnItemPositionStore.ts)
- [apps/server/src/orchestration-v2/noPullRequestRechecks.ts](apps/server/src/orchestration-v2/noPullRequestRechecks.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.ts](apps/server/src/orchestration-v2/runtimeLayer.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderSwitch.integration.test.ts](apps/server/src/orchestration-v2/testkit/ProviderSwitch.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/ThreadFork.integration.test.ts](apps/server/src/orchestration-v2/testkit/ThreadFork.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts)
- [apps/server/src/provider/ClaudeTurnTokenUsage.ts](apps/server/src/provider/ClaudeTurnTokenUsage.ts)
- [apps/server/src/provider/CodexMcpElicitation.test.ts](apps/server/src/provider/CodexMcpElicitation.test.ts)
- [apps/server/src/provider/CodexMcpElicitation.ts](apps/server/src/provider/CodexMcpElicitation.ts)
- [apps/server/src/provider/TurnTokenUsage.test.ts](apps/server/src/provider/TurnTokenUsage.test.ts)
- [apps/server/src/workspace/restoreMissingWorktree.ts](apps/server/src/workspace/restoreMissingWorktree.ts)
- [apps/web/src/components/chat/useSideChat.ts](apps/web/src/components/chat/useSideChat.ts)
- [docs/user/source-control.md](docs/user/source-control.md)
- [packages/effect-codex-app-server/src/replay.ts](packages/effect-codex-app-server/src/replay.ts)
- [packages/provider-core/src/server/ProviderAdapter.ts](packages/provider-core/src/server/ProviderAdapter.ts)
- [packages/provider-core/src/server/failure.test.ts](packages/provider-core/src/server/failure.test.ts)
- [packages/provider-core/src/server/failure.ts](packages/provider-core/src/server/failure.ts)
- [packages/provider-core/src/server/handoffBudget.ts](packages/provider-core/src/server/handoffBudget.ts)

</details>



This page documents the turn execution pipeline, state recovery mechanisms, durable background workers, and background reactors in the V2 orchestration system `[apps/server/src/orchestration-v2/runtimeLayer.ts:1-10]()`. It bridges AI provider runtimes (`ClaudeAdapterV2.ts`, `CodexAdapterV2.ts`) with the event-sourced orchestration engine, detailing how turns are started, finalized, recovered after restarts, and synchronized with external systems like Pull Requests.

---

## Reactor Architecture Pattern & Session Management

The V2 orchestration engine uses layered Effect services to decouple session residency, event ingestion, and command logic. 

### Key Components

- **ProviderSessionManager**: Manages live provider runtime sessions, supporting opening sessions, releasing idle instances, closing on errors or shutdown, and serving thread liveness inquiries `[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176]()`.
- **ProviderEventIngestor**: Consumes raw events produced by provider runtimes and normalizes them into domain-specific orchestration events `[apps/server/src/orchestration-v2/ProviderEventIngestor.ts:46-71]()`.
- **Provider Adapters**: Bridge orchestration commands and runtime events to specific AI provider SDKs (`ClaudeAdapterV2.ts`, `CodexAdapterV2.ts`), handling turn execution, streaming completions, and tool activations `[packages/provider-core/src/server/ProviderAdapter.ts:1-100]()`.

### Data Flow Overview

Title: "ProviderIntegrationDataFlow"
```mermaid
graph TB
    subgraph "Event Sources"
        PS_Stream["ProviderSessionEventStream"]
        ODE["OrchestrationDomainEvents"]
    end

    subgraph "ProviderSessionManager"
        PSM_Open["open() Session Runtime"]
        PSM_Get["get() Active Session"]
        PSM_Release["release() / close()"]
    end

    subgraph "ProviderEventIngestor"
        PEI_Norm["ProviderEventNormalizeError"]
        PEI_Pub["ProviderEventPublishError"]
    end

    subgraph "Provider Adapters"
        Claude["ClaudeAdapterV2.ts"]
        Codex["CodexAdapterV2.ts"]
    end

    subgraph "Orchestration Engine"
        Dispatch["dispatch(command)"]
        Store["Event Store & ProjectionStoreV2"]
    end

    PS_Stream --> PEI_Norm
    PEI_Norm --> PEI_Pub
    PEI_Pub --> Store
    
    ODE --> PSM_Get
    PSM_Get --> Claude
    PSM_Get --> Codex
    Claude --> Dispatch
    Codex --> Dispatch
    Dispatch --> Store
```

Sources:  
[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176](),  
[apps/server/src/orchestration-v2/ProviderEventIngestor.ts:46-71](),  
[packages/provider-core/src/server/ProviderAdapter.ts:1-100]()

---

## Turn Execution & Initialization

Turn execution is governed by `RunExecutionService` and initialized via `ProviderTurnStartService`.

### Services & Responsibilities

- **ProviderTurnStartServiceV2**: Responsible for starting turns (`start()`) on a given thread and run, handling reservations, workspace leases, checkpoint verification, and capturing start failures (`failStartingRun()`) `[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165]()`.
- **RunExecutionService**: Manages the active run lifecycle, tracking event routing state, inherited background turn items, subagent termination conditions, and assistant streaming filters `[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124]()`.

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124]()

---

## Durable Side Effects: EffectWorker & EffectOutbox

Background operations and side effects that must survive server restarts are processed through a transactional outbox pattern.

### Components

- **EffectOutbox**: Queues side effect descriptions and persistence tasks within the SQLite storage layer before execution.
- **EffectWorker**: Polls the outbox and executes pending effect streams concurrently with retry policies, ensuring reliable delivery of asynchronous tasks such as webhook dispatches and telemetry uploads `[apps/server/src/orchestration-v2/EffectWorker.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/EffectWorker.ts:1-50](),  
[apps/server/src/orchestration-v2/EffectOutbox.ts:1-50]()

---

## Restart Continuation & Runtime Recovery

When the server restarts or sessions drop unexpectedly, ongoing provider turns need recovery or continuation.

### Recovery Mechanics

- **RestartContinuation**: Evaluates whether interrupted runs can resume using cached notes, provider state, and draft states, generating restart continuation tasks `[apps/server/src/orchestration-v2/RestartContinuation.ts:1-50]()`.
- **ProviderRuntimeRecoveryService**: Sweeps orphaned or active provider sessions upon startup, reattaching to live provider processes or marking runs as interrupted/failed if recovery fails `[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/RestartContinuation.ts:1-50](),  
[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts:1-50]()

---

## Run Finalization & Thread Settlement

Once a run concludes or hits a terminal status, finalization and settlement pipelines clean up resources and update projections.

### Services

- **RunFinalizationService**: Handles post-run cleanup, unsetting active run locks, evaluating checkpoint differentials, and publishing completion events `[apps/server/src/orchestration-v2/RunFinalizationService.ts:1-50]()`.
- **ThreadSettlementService**: Monitors thread states, background tasks, and pull request outcomes to determine automatic thread settlement, liveness status, and archiving/snoozing conditions `[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()`.

Sources:  
[apps/server/src/orchestration-v2/RunFinalizationService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()

---

## Pull Request Watch & Sync Reactors

Integration with external Version Control Systems (GitHub, GitLab, Forgejo, etc.) is managed by specialized reactive services.

### Components

- **PullRequestWatchReactor**: Periodically sweeps watched pull requests linked to orchestration threads to detect state transitions, review comments, and check runs.
- **PullRequestSyncReactor**: Synchronizes local branch changes, commit stacks, and PR statuses with the remote code host via `ThreadPullRequestService` `[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/ThreadPullRequestService.ts:1-50](),  
[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts:1-50]()

---

## Context Handoff & Thread Forking

To allow seamless transitions and parent-child agent workflows, the engine supports rich context propagation.

### Mechanisms

- **ContextHandoffService**: Prepares and packages conversation history, token budgets, and attachment allowances when spawning subagents or handing off context between threads `[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50]()`.
- **ThreadForkService**: Forks existing threads into new branches or execution nodes, copying necessary projections while maintaining isolated checkpoints `[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()

---

## Code Entity Mapping

The following diagrams map high-level execution and reactor concepts directly to code entities.

### Turn Execution & Recovery Mapping

Title: "TurnExecutionAndRecoveryMapping"
```mermaid
graph LR
    subgraph "Orchestration V2 Services"
        RTS["ProviderTurnStartServiceV2<br/>[apps/server/src/orchestration-v2/ProviderTurnStartService.ts]"]
        RES["RunExecutionService<br/>[apps/server/src/orchestration-v2/RunExecutionService.ts]"]
        RFS["RunFinalizationService<br/>[apps/server/src/orchestration-v2/RunFinalizationService.ts]"]
        PRS["ProviderRuntimeRecoveryService<br/>[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts]"]
    end

    subgraph "Background & Reactors"
        EW["EffectWorker<br/>[apps/server/src/orchestration-v2/EffectWorker.ts]"]
        EO["EffectOutbox<br/>[apps/server/src/orchestration-v2/EffectOutbox.ts]"]
        TSS["ThreadSettlementService<br/>[apps/server/src/orchestration-v2/ThreadSettlementService.ts]"]
        PRSNC["PullRequestSyncReactor<br/>[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts]"]
    end

    RTS --> RES
    RES --> RFS
    PRS --> RTS
    EO --> EW
    RFS --> TSS
    TSS --> PRSNC
```

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124](),  
[apps/server/src/orchestration-v2/EffectWorker.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()

### Session Management & Handoff Sequence

Title: "SessionManagementAndHandoffSequence"
```mermaid
sequenceDiagram
    participant RTS as ProviderTurnStartServiceV2
    participant PSM as ProviderSessionManager
    participant AD as ClaudeAdapterV2
    participant CHS as ContextHandoffService
    participant TFS as ThreadForkService

    RTS->>PSM: get() or open() session
    PSM->>AD: Start turn / execute stream
    AD-->>RTS: Stream runtime events
    CHS->>RTS: Deliver context handoff budget
    TFS->>PSM: Fork thread session
```

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176](),  
[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()

---

# Page: Git Integration Backend

# Git Integration Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)

</details>



This page documents the server-side Git integration services that power T3Code's Git workflows. These services provide low-level Git primitives, high-level workflow orchestration, and source control provider integration through an Effect-based architecture.

As a **parent page**, this overview outlines the high-level architecture and core service relationships. For deep technical details on VCS layering, drivers, and workflow services, see [Git Manager & Core Services](#5.4.1). For information on the checkpoint system that captures Git snapshots during turns, see [Checkpoint System](#5.4.2). For details on source control hosting provider packages, see [Source Control Provider Packages](#5.4.3).

---

## Architecture Overview

The Git integration backend is organized into a multi-tier service model combining low-level process execution, VCS drivers, workflow management, and reactive status broadcasting.

```mermaid
%% Title: Git Backend Service Hierarchy
graph TB
    subgraph "Workflow & Management Layer"
        GM["GitManager<br/>apps/server/src/git/GitManager.ts:128-161"]
        GWS["GitWorkflowService<br/>apps/server/src/git/GitWorkflowService.ts:37-152"]
        VSB["VcsStatusBroadcaster<br/>apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210"]
    end
    
    subgraph "Driver & Provider Layer"
        GVD["GitVcsDriver<br/>apps/server/src/vcs/GitVcsDriver.ts:43-44"]
        GVC["GitVcsDriverCore<br/>apps/server/src/vcs/GitVcsDriverCore.ts:47-48"]
        SCPR["SourceControlProviderRegistry<br/>apps/server/src/sourceControl/SourceControlProviderRegistry.ts"]
    end
    
    subgraph "Process Layer"
        VP["VcsProcess<br/>apps/server/src/vcs/VcsProcess.ts:58-63"]
    end
    
    GWS --> GM
    GM --> GVD
    GVD --> GVC
    GVC --> VP
    VSB --> GWS
    GM --> SCPR
```

Sources:  
[apps/server/src/git/GitManager.ts:128-161](),  
[apps/server/src/git/GitWorkflowService.ts:37-152](),  
[apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210](),  
[apps/server/src/vcs/GitVcsDriver.ts:43-44](),  
[apps/server/src/vcs/GitVcsDriverCore.ts:47-48](),  
[apps/server/src/vcs/VcsProcess.ts:58-63]()

---

## Service Layer Responsibilities

### GitManager

`GitManager` orchestrates high-level workflows that span Git repository state and external source control hosting provider APIs. It handles complex action sequences, pull request preparation, and caching of repository status for performance.

Key responsibilities include:  
- **Stacked Git Actions**: Automates multi-step processes such as commit, push, and pull request creation via `runStackedAction` [apps/server/src/git/GitManager.ts:151-154]().  
- **Pull Request Thread Setup**: Prepares worktrees for pull request review threads through `preparePullRequestThread` [apps/server/src/git/GitManager.ts:148-150]().  
- **Status Caching and Lookup**: Provides cached access to both local and remote Git repository states, including PR status and divergence [apps/server/src/git/GitManager.ts:135-145]().

For detailed insights into VCS process semaphores, error classification, repository identity resolution, and managed folders, see [Git Manager & Core Services](#5.4.1).

Sources:  
[apps/server/src/git/GitManager.ts:128-161]()

---

### GitVcsDriverCore

`GitVcsDriverCore` is the low-level bridge that interfaces directly with the native Git binary. This module uses Effect primitives for process management, concurrency control, and parsing of Git porcelain output.

Responsibilities include:  
- **Command Execution & Concurrency Control**: Limits simultaneous Git operations via semaphores to avoid resource contention [apps/server/src/vcs/GitVcsDriverCore.ts:79-80]().  
- **Status Parsing and Diff Analysis**: Interprets output from Git commands to produce structured working tree diffs, branch divergence stats, and rename detections [apps/server/src/vcs/GitVcsDriverCore.ts:47-48]().  
- **Environment Isolation**: Runs background refresh operations with a sanitized environment to prevent credential prompts and UI blocking [apps/server/src/vcs/GitVcsDriverCore.ts:51-54]().

Sources:  
[apps/server/src/vcs/GitVcsDriverCore.ts:47-54]()

---

### VcsStatusBroadcaster

`VcsStatusBroadcaster` abstracts reactive polling, caching, and streaming of repository status from multiple Git repositories, broadcasting changes to subscribed clients.

Features include:  
- **Reactive Caching & Polling**: Coordinates periodic Git status refreshes while respecting client activity and server background work policies [apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210]().  
- **Auto-Pull for Default Branches**: Works in concert with a policy layer (`VcsAutoPullPolicy`) to automatically pull clean default branches when detected behind their upstream [apps/server/src/vcs/VcsStatusBroadcaster.ts:167-190]().

Sources:  
[apps/server/src/vcs/VcsStatusBroadcaster.ts:167-210]()

---

## Natural Language to Code Mapping

The following diagram maps high-level Git integration concepts to corresponding concrete code entities.

```mermaid
%% Title: VCS Concepts and Code Entities
graph LR
    subgraph "Natural Language Concepts"
        A["Stacked Git Actions"]
        B["Low-Level Git Execution"]
        C["Status Broadcasting"]
        D["Workflow Validation"]
    end
    
    subgraph "Code Entity Space"
        E["GitManager.runStackedAction<br/>apps/server/src/git/GitManager.ts:151-154"]
        F["GitVcsDriver.execute<br/>apps/server/src/vcs/GitVcsDriver.ts:43-44"]
        G["VcsStatusBroadcaster.streamBranchStatus<br/>apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210"]
        H["GitWorkflowService.repositoryRoot<br/>apps/server/src/git/GitWorkflowService.ts:40-40"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

Sources:  
[apps/server/src/git/GitManager.ts:151-154](),  
[apps/server/src/vcs/GitVcsDriver.ts:43-44](),  
[apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210](),  
[apps/server/src/git/GitWorkflowService.ts:40-40]()

---

## Child Pages

For more detailed information, consult the following child pages:

- [Git Manager & Core Services](#5.4.1) — Covers VCS layering infrastructure including `VcsDriverRegistry`/`VcsProcess`, the core Git driver (`GitVcsDriverCore`), the `GitManager`/`GitWorkflowService`, the `VcsStatusBroadcaster`, project config, shared git helpers, and `PullRequestService`.

- [Checkpoint System](#5.4.2) — Describes the checkpoint system utilizing Git-based snapshots, baseline/turn checkpoints, untracked blob capture, diff generation via `CheckpointDiffQuery`, revert functionality, and diff emission to the frontend UI.

- [Source Control Provider Packages](#5.4.3) — Covers the `packages/source-control-*` family including `source-control-core` abstraction, and GitHub, GitLab, Bitbucket, Azure DevOps, Forgejo, and GitCafe implementations—handling PR/MR APIs, JSON mapping, authentication, terminology differences, and the testing harness package.

Sources:  
[apps/server/src/git/GitManager.ts:128-161](),  
[apps/server/src/vcs/GitVcsDriverCore.ts:47-48]()

---

# Page: Git Manager & Core Services

# Git Manager & Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/turnThreadIntoProject.ts](apps/mobile/src/features/threads/turnThreadIntoProject.ts)
- [apps/mobile/src/lib/assetImageSource.test.ts](apps/mobile/src/lib/assetImageSource.test.ts)
- [apps/mobile/src/lib/assetImageSource.ts](apps/mobile/src/lib/assetImageSource.ts)
- [apps/server/src/assets/sourceControlMediaResponse.ts](apps/server/src/assets/sourceControlMediaResponse.ts)
- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/project/ManagedProjectFolders.test.ts](apps/server/src/project/ManagedProjectFolders.test.ts)
- [apps/server/src/project/ManagedProjectFolders.ts](apps/server/src/project/ManagedProjectFolders.ts)
- [apps/server/src/project/RepositoryIdentityResolver.test.ts](apps/server/src/project/RepositoryIdentityResolver.test.ts)
- [apps/server/src/project/RepositoryIdentityResolver.ts](apps/server/src/project/RepositoryIdentityResolver.ts)
- [apps/server/src/project/ScratchThreadPromotion.ts](apps/server/src/project/ScratchThreadPromotion.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [packages/client-runtime/src/pullRequestLinkInput.test.ts](packages/client-runtime/src/pullRequestLinkInput.test.ts)
- [packages/client-runtime/src/pullRequestLinkInput.ts](packages/client-runtime/src/pullRequestLinkInput.ts)
- [packages/client-runtime/src/threadPullRequests.test.ts](packages/client-runtime/src/threadPullRequests.test.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/shared/src/git.test.ts](packages/shared/src/git.test.ts)
- [packages/shared/src/git.ts](packages/shared/src/git.ts)
- [packages/shared/src/path.test.ts](packages/shared/src/path.test.ts)
- [packages/shared/src/path.ts](packages/shared/src/path.ts)
- [packages/source-control-azure-devops/src/shared/definition.test.ts](packages/source-control-azure-devops/src/shared/definition.test.ts)
- [packages/source-control-azure-devops/src/shared/definition.ts](packages/source-control-azure-devops/src/shared/definition.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-core/src/shared/definition.ts](packages/source-control-core/src/shared/definition.ts)
- [packages/source-control-core/src/shared/threadPullRequests.ts](packages/source-control-core/src/shared/threadPullRequests.ts)
- [packages/source-control-definitions/src/registry.ts](packages/source-control-definitions/src/registry.ts)
- [packages/source-control-forgejo/src/shared/definition.test.ts](packages/source-control-forgejo/src/shared/definition.test.ts)
- [packages/source-control-forgejo/src/shared/definition.ts](packages/source-control-forgejo/src/shared/definition.ts)
- [packages/source-control-gitcafe/src/shared/definition.test.ts](packages/source-control-gitcafe/src/shared/definition.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)
- [packages/source-control-github/src/server/gitHubMediaFetch.test.ts](packages/source-control-github/src/server/gitHubMediaFetch.test.ts)
- [packages/source-control-github/src/server/gitHubMediaFetch.ts](packages/source-control-github/src/server/gitHubMediaFetch.ts)
- [packages/source-control-github/src/shared/definition.test.ts](packages/source-control-github/src/shared/definition.test.ts)
- [packages/source-control-github/src/shared/definition.ts](packages/source-control-github/src/shared/definition.ts)
- [packages/source-control-github/src/shared/gitHubMedia.ts](packages/source-control-github/src/shared/gitHubMedia.ts)
- [packages/source-control-gitlab/src/shared/definition.test.ts](packages/source-control-gitlab/src/shared/definition.test.ts)
- [packages/source-control-gitlab/src/shared/definition.ts](packages/source-control-gitlab/src/shared/definition.ts)

</details>



This page details the server-side Version Control System (VCS) architecture of the T3Code codebase. The system employs a multi-tiered layering strategy that abstracts low-level Git and hosting CLI processes behind robust Effect services, high-level workflow managers, reactive status broadcasters, repository identity resolvers, managed project folders, and shared git helpers.

---

## 1. VCS Process Management & Concurrency Control

The bottom layer of the VCS architecture handles low-level process spawning, environment normalization, concurrency limitation, and error classification.

### `VcsProcess` & Concurrency Semaphores
`VcsProcess` governs the execution of external Git CLI commands through Effect's `ChildProcessSpawner` [apps/server/src/vcs/VcsProcess.ts](). To prevent resource exhaustion under heavy agent activity or rapid status polling, concurrency is strictly throttled using Effect semaphores defined in `GitVcsDriverCore.ts`:
- **Foreground Git Processes**: `gitProcesses = Semaphore.makeUnsafe(8)` limits concurrent interactive or user-triggered commands [apps/server/src/vcs/GitVcsDriverCore.ts:79]().
- **Background Git Processes**: `backgroundGitProcesses = Semaphore.makeUnsafe(2)` isolates background fetches and auto-refresh tasks so they never block user operations [apps/server/src/vcs/GitVcsDriverCore.ts:80]().

Environment sanitization is enforced via helpers such as `explicitBareRepositoryEnv`, `gitConfigEnv`, and `unsetInheritedRepositoryEnv` to ensure consistent command execution across varying host operating systems [apps/server/src/vcs/GitVcsDriverCore.ts:51-54]().

### Error Classification
Git stderr outputs are parsed and classified to distinguish fatal non-repository states from temporary locking conflicts or command syntax errors. Functions like `isNonRepositoryGitStderr` recognize fatal indicators such as `fatal: not a git repository` or `fatal: gitfile does not point to a valid repository` [apps/server/src/vcs/GitVcsDriverCore.test.ts:142-151]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Process Execution & Safety"
        A["Subprocess Spawning"] --> B["Concurrency Control"]
        B --> C["Environment Normalization"]
        C --> D["Error Classification"]
    end

    subgraph "CodeEntitySpace: Identifiers & Semaphores"
        E["ChildProcessSpawner"] --> F["gitProcesses (Semaphore: 8)"]
        F --> G["backgroundGitProcesses (Semaphore: 2)"]
        G --> H["explicitBareRepositoryEnv / gitConfigEnv"]
        H --> I["isNonRepositoryGitStderr / GitCommandError"]
    end

    A -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
```

Sources:
- [apps/server/src/vcs/VcsProcess.ts]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:51-54]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:79-80]()
- [apps/server/src/vcs/GitVcsDriverCore.test.ts:142-151]()

---

## 2. Git Driver Core & Specialized Drivers

Above `VcsProcess` sit `GitVcsDriverCore` and `GitVcsDriver`, translating high-level driver requests into porcelain Git commands.

### `GitVcsDriverCore`
`GitVcsDriverCore` implements core capabilities including:
- **Timeouts**: Enforcing limits like `DEFAULT_TIMEOUT_MS` (30s) and extended timeouts for large worktree operations (`FETCH_REMOTE_TIMEOUT_MS`, `WORKTREE_REMOVE_TIMEOUT_MS`) [apps/server/src/vcs/GitVcsDriverCore.ts:67-85]().
- **Porcelain Parsing**: Parsing `git status --porcelain=2` output and patch data.
- **LRU Caching**: Caching repository paths, ref snapshots, and upstream divergence metrics with bounded capacities and TTLs (`REPOSITORY_PATHS_CACHE_CAPACITY`, `LIST_REFS_SNAPSHOT_CACHE_TTL`) [apps/server/src/vcs/GitVcsDriverCore.ts:130-137]().

### `GitVcsDriver`
`GitVcsDriver` wraps core operations into the unified `VcsDriver` interface, supporting worktree provisioning (`CreateWorktreeOptions`), diff generation (`ReviewDiffPreviewInput`), remote listing, and checkout/branch actions [apps/server/src/vcs/GitVcsDriver.ts:54-157]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Git Driver Layer"
        J["Driver Registration"] --> K["Core Porcelain Execution"]
        K --> L["Timeout & TTL Caching"]
        L --> M["Worktree & Diff Operations"]
    end

    subgraph "CodeEntitySpace: Classes & Functions"
        N["VcsDriverRegistry"] --> O["makeGitVcsDriverCore()"]
        O --> P["DEFAULT_TIMEOUT_MS / FETCH_REMOTE_TIMEOUT_MS"]
        P --> Q["GitVcsDriver.execute() / CreateWorktreeOptions"]
    end

    J -.-> N
    K -.-> O
    L -.-> P
    M -.-> Q
```

Sources:
- [apps/server/src/vcs/GitVcsDriverCore.ts:67-85]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:130-137]()
- [apps/server/src/vcs/GitVcsDriver.ts:54-157]()

---

## 3. High-Level Git Services (`GitManager` & `GitWorkflowService`)

Higher-level orchestration of repository workflows is handled by `GitManager` and `GitWorkflowService`.

### `GitManager`
`GitManager` is an Effect service responsible for coordinating complex Git and hosting provider interactions [apps/server/src/git/GitManager.ts:128-171](). Key methods include:
- `status` and `localStatus` / `remoteStatus`: Retrieves combined local working tree status and remote divergence or pull request associations [apps/server/src/git/GitManager.ts:135-145]().
- `branchPullRequest`: Resolves and refreshes pull requests bound to the current branch [apps/server/src/git/GitManager.ts:148-158]().
- `runStackedAction`: Executes multi-step Git workflows (such as staging, committing, pushing, and opening pull requests) while publishing real-time updates via `GitActionProgressReporter` [apps/server/src/git/GitManager.ts:96-103](), [apps/server/src/git/GitManager.ts:151-154]().

### `GitWorkflowService`
`GitWorkflowService` acts as a service layer bridging `GitManager` with lower-level drivers and workspace locks. It exposes functions like `currentBranch`, `upstreamDivergence`, `pullCurrentBranch`, `createWorktree`, and `deleteLocalBranch` [apps/server/src/git/GitWorkflowService.ts:37-152]().

```mermaid
graph LR
    Client["ClientRPC"] --> GitManager["GitManager"]
    GitManager --> GitWorkflow["GitWorkflowService"]
    GitWorkflow --> Driver["GitVcsDriver"]
    Driver --> Core["GitVcsDriverCore"]
    Core --> Proc["VcsProcess"]
```

Sources:
- [apps/server/src/git/GitManager.ts:96-103]()
- [apps/server/src/git/GitManager.ts:128-171]()
- [apps/server/src/git/GitManager.ts:135-158]()
- [apps/server/src/git/GitWorkflowService.ts:37-152]()

---

## 4. Reactive Status Broadcasting (`VcsStatusBroadcaster`)

`VcsStatusBroadcaster` manages live status streaming to connected clients [apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210](). 

Key implementation aspects:
- Uses Effect `PubSub` and `SubscriptionRef` primitives to broadcast `VcsStatusStreamEvent` payloads over WebSocket channels.
- Coordinates with `VcsAutomaticFetchInterval` and `VcsAutoPullPolicy` to schedule background fetches and optional auto-pulls [apps/server/src/vcs/VcsStatusBroadcaster.ts:167-190]().
- Implements exponential backoff for remote refresh failures (`VCS_STATUS_REFRESH_FAILURE_BASE_DELAY`, `VCS_STATUS_REFRESH_FAILURE_MAX_DELAY`) to avoid hammering remote hosting providers [apps/server/src/vcs/VcsStatusBroadcaster.ts:38-39]().

Sources:
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:38-39]()
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:167-190]()
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210]()

---

## 5. Repository Identity Resolution & Managed Project Folders

Repository identity and project folder structures are managed to provide consistent scoping across multi-root workspaces.

- **`RepositoryIdentityResolver`**: Inspects repository remotes and workspace paths to derive stable repository identifiers (`canonicalKey`, provider, owner, name, and locator) [apps/server/src/project/RepositoryIdentityResolver.ts](). It correctly normalizes protocol variants (HTTPS, SSH, SCP-style, IPv6 hosts) and handles partial clones and custom remote names.
- **Managed Project Folders**: Coordinates workspace folder lifecycles, project configuration files (`T3_PROJECT_FILE_NAME`, commonly known as `t3.json`), and cascading project settings [apps/server/src/vcs/GitVcsDriverCore.ts:30-44]().

Sources:
- [apps/server/src/project/RepositoryIdentityResolver.ts]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:30-44]()

---

## 6. Shared Git Helpers

Low-level pure utilities are shared across client and server packages in `@t3tools/shared/git` [packages/shared/src/git.ts:1-142]().

- **URL Normalization**: `normalizeGitRemoteUrl` strips `.git` suffixes, normalizes casing via `canonicalRepositoryPath`, and standardizes SSH/HTTPS/SCP remote URLs [packages/shared/src/git.ts:125-188]().
- **Branch Naming**: `sanitizeFeatureBranchName`, `sanitizeBranchFragment`, and `resolveAutoFeatureBranchName` ensure branch names generated for features or temporary worktrees are sanitized and collision-free [packages/shared/src/git.ts:22-93]().

Sources:
- [packages/shared/src/git.ts:22-142]()
- [packages/shared/src/git.ts:125-188]()

---

# Page: Checkpoint System

# Checkpoint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/checkpointing/CheckpointDiffQuery.ts](apps/server/src/checkpointing/CheckpointDiffQuery.ts)
- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [apps/web/src/clientPersistenceStorage.test.ts](apps/web/src/clientPersistenceStorage.test.ts)
- [apps/web/src/components/DiffPanel.browser.test.tsx](apps/web/src/components/DiffPanel.browser.test.tsx)
- [apps/web/src/components/DiffPanel.tsx](apps/web/src/components/DiffPanel.tsx)
- [apps/web/src/components/diffs/useCodeViewFileReveal.test.ts](apps/web/src/components/diffs/useCodeViewFileReveal.test.ts)
- [apps/web/src/components/diffs/useCodeViewFileReveal.ts](apps/web/src/components/diffs/useCodeViewFileReveal.ts)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx](apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.ts)
- [apps/web/src/diffFileActions.test.ts](apps/web/src/diffFileActions.test.ts)
- [apps/web/src/diffFileActions.ts](apps/web/src/diffFileActions.ts)
- [apps/web/src/diffPanelStore.test.ts](apps/web/src/diffPanelStore.test.ts)
- [apps/web/src/diffPanelStore.ts](apps/web/src/diffPanelStore.ts)
- [apps/web/src/lib/openPullRequestLink.browser.test.tsx](apps/web/src/lib/openPullRequestLink.browser.test.tsx)
- [packages/contracts/src/checkpointDiff.ts](packages/contracts/src/checkpointDiff.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)

</details>



## Purpose and Scope

The Checkpoint System provides Git-based workspace state snapshots at conversation turn boundaries, enabling diff generation, untracked blob capture, and rollback capabilities. This system captures the filesystem state before and after each turn, generates unified diffs of changes via `CheckpointDiffQuery`, and coordinates filesystem reverts with provider conversation rollback to maintain consistency.

The system bridges asynchronous provider runtime events with the deterministic orchestration event store and Git VCS drivers (`[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`).

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]()`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]()`

---

## Architecture Overview

The checkpoint system operates within the event-sourced orchestration architecture. It listens to provider runtime events and orchestration domain events to manage Git-based workspace snapshot refs, perform diff computations, and revert workspace state.

### Diagram: Checkpoint System Code Entity Mapping

```mermaid
graph TB
    subgraph "CodeEntitySpace_Events"
        RuntimeBus["RuntimeReceiptBus"]
        DomainStream["OrchestrationEngineService"]
    end
    
    subgraph "CodeEntitySpace_Reactors"
        Worker["DrainableWorker"]
        EnsureBaseline["ensurePreTurnBaselineFromTurnStart"]
        CaptureCompletion["captureCheckpointFromTurnCompletion"]
        HandleRevert["handleRevertRequested"]
    end
    
    subgraph "CodeEntitySpace_VcsDrivers"
        DriverCore["GitVcsDriverCore.makeGitVcsDriverCore"]
        CaptureCheckpoint["GitVcsDriver.execute"]
        DiffCheckpoints["CheckpointDiffQuery"]
    end
    
    subgraph "GitRepository"
        GitRefs["refs/t3/checkpoints/{threadId}/{turnCount}"]
        WorkingTree["Working Directory"]
    end
    
    RuntimeBus --> Worker
    DomainStream --> Worker
    
    Worker -->|"turn.started"| EnsureBaseline
    Worker -->|"turn.completed"| CaptureCompletion
    Worker -->|"thread.checkpoint-revert-requested"| HandleRevert
    
    EnsureBaseline --> CaptureCheckpoint
    CaptureCompletion --> CaptureCheckpoint
    CaptureCompletion --> DiffCheckpoints
    
    CaptureCheckpoint --> DriverCore
    DriverCore --> GitRefs
    HandleRevert --> WorkingTree
```

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Checkpoint Reference Format & Untracked Blob Capture

Checkpoints are stored as Git refs with a deterministic naming scheme related to thread IDs and turn counts. This allows representing each checkpoint uniquely in Git’s refs namespace while capturing untracked files alongside tracked modifications.

| Component       | Format                                  | Example                                    |
|-----------------|----------------------------------------|--------------------------------------------|
| Prefix          | `refs/t3/checkpoints/`                  | Fixed prefix                               |
| Thread ID       | `{threadId}`                           | `thread-abc123`                            |
| Turn Count      | `{turnCount}`                         | `0` (baseline), `1`, `2`, etc.             |
| **Full Format** | `refs/t3/checkpoints/{threadId}/{turnCount}` | `refs/t3/checkpoints/thread-abc123/5`           |

Untracked blobs are captured by staging new files temporarily or committing them into the checkpoint snapshot structure without mutating the user's explicit working tree state, utilizing utilities defined in `[apps/server/src/vcs/checkpointUntrackedBlobs.ts]()`.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:40-53]`

---

## Checkpoint Capture Lifecycle

The system captures snapshots twice per turn: a **pre-turn baseline** and a **post-turn completion** checkpoint.

### Pre-Turn Baseline Capture
Pre-turn baselines are lazily captured when provider runtime events indicating `turn.started` arrive. The system verifies whether the baseline checkpoint ref (`refs/t3/checkpoints/{threadId}/0`) exists before capturing it to avoid redundancy.

### Post-Turn Checkpoint Capture
When the provider emits turn completion events, the system captures an updated checkpoint reflecting the state after the turn:
1. Calculates the next turn count as `currentTurnCount + 1`.
2. Captures a checkpoint Git ref for this turn using `GitVcsDriver` primitives (`[apps/server/src/vcs/GitVcsDriver.ts:1-53]`).
3. Generates unified diffs between previous and current checkpoints.
4. Dispatches diff completion orchestration events containing file statistics and patch previews.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Workspace Directory Resolution

To operate on the correct Git repository, the checkpoint system resolves the workspace directory (`cwd`) using a strict precedence order:
1. The active provider session's current working directory (`cwd`) if available.
2. The thread’s dedicated worktree path if assigned.
3. The project's workspace root directory.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-128]`, `[apps/server/src/git/GitManager.ts:1-100]`

---

## Checkpoint Revert Functionality

The revert system provides rollback functionality to restore the state of both the filesystem and provider conversation history to a given turn.

### Diagram: Revert Process Sequence

```mermaid
sequenceDiagram
    participant UI as "DiffPanel"
    participant OE as "OrchestrationEngineService"
    participant GW as "GitWorkflowService"
    participant DV as "GitVcsDriver"
    
    UI->>OE: "dispatch(thread.checkpoint-revert-requested)"
    OE->>GW: "runStackedAction / restoreCheckpoint"
    GW->>DV: "execute(git reset --hard && git clean -fd)"
    DV-->>GW: "Success"
    GW-->>OE: "State Restored"
    OE-->>UI: "Broadcast Status Update"
```

Sources: `[apps/server/src/git/GitWorkflowService.ts:1-75]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Checkpoint Diff Generation & CheckpointDiffQuery

The diff query system exposes read-only access to unified diffs between arbitrary checkpoint refs. It powers backend diff calculations and UI review components.

### Diagram: Diff Query Data Flow

```mermaid
graph LR
    subgraph "CodeEntitySpace_QueryLayer"
        CDQ["CheckpointDiffQuery"]
        GW_Status["GitWorkflowService.status"]
    end
    
    subgraph "CodeEntitySpace_VcsDriver"
        Driver["GitVcsDriver.execute"]
        Parser["PATCH_RENDER_PREFIX_ARGS"]
    end
    
    subgraph "GitRepository"
        Refs["refs/t3/checkpoints/{threadId}/{turnCount}"]
    end
    
    CDQ -->|"diffCheckpoints"| Driver
    Driver -->|"git diff"| Refs
    Driver --> Parser
    GW_Status --> Driver
```

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:100-130]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Diff Emission to UI and Frontend Integration

The frontend consumes checkpoint diffs through React components such as `DiffPanel` (`[apps/web/src/components/DiffPanel.tsx:1-50]`) and `PullRequestCodeTab` (`[apps/web/src/components/pullRequest/PullRequestCodeTab.tsx:1-50]`). 

- **Diff Rendering**: Uses `@pierre/diffs` along with helper functions in `diffRendering.ts` to render unified and split view diffs.
- **Live Refresh**: Subscribes to workspace VCS status changes and checkpoint updates via `useLiveRefresh` and query hooks (`[apps/web/src/components/DiffPanel.tsx:39-65]`).
- **Revert Actions**: Provides user controls to inspect turn checkpoints and trigger point-in-time rollbacks.

Sources: `[apps/web/src/components/DiffPanel.tsx:1-110]`, `[apps/web/src/components/pullRequest/PullRequestCodeTab.tsx:1-50]`

---

## Summary

The Checkpoint System in T3Code integrates Git-based snapshots with the orchestration event stream, providing deterministic workspace snapshots per conversation turn, untracked blob capture, efficient diff generation via `CheckpointDiffQuery`, revert capabilities, and clean Git ref naming conventions (`refs/t3/checkpoints/{threadId}/{turnCount}`).

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/web/src/components/DiffPanel.tsx:1-60]`

---

# Page: Source Control Provider Packages

# Source Control Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/preview/Passkeys.test.ts](apps/desktop/src/preview/Passkeys.test.ts)
- [apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts](apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.ts)
- [apps/server/src/pullRequest/PullRequestService.test.ts](apps/server/src/pullRequest/PullRequestService.test.ts)
- [apps/server/src/pullRequest/PullRequestService.ts](apps/server/src/pullRequest/PullRequestService.ts)
- [packages/client-runtime/src/state/pullRequestRouting.ts](packages/client-runtime/src/state/pullRequestRouting.ts)
- [packages/client-runtime/src/state/pullRequests.test.ts](packages/client-runtime/src/state/pullRequests.test.ts)
- [packages/client-runtime/src/state/pullRequests.ts](packages/client-runtime/src/state/pullRequests.ts)
- [packages/contracts/src/pullRequest.ts](packages/contracts/src/pullRequest.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts)
- [packages/source-control-core/src/server/PullRequestProvider.ts](packages/source-control-core/src/server/PullRequestProvider.ts)
- [packages/source-control-core/src/server/pullRequestChecks.test.ts](packages/source-control-core/src/server/pullRequestChecks.test.ts)
- [packages/source-control-core/src/server/pullRequestChecks.ts](packages/source-control-core/src/server/pullRequestChecks.ts)
- [packages/source-control-forgejo/src/server/ForgejoCli.ts](packages/source-control-forgejo/src/server/ForgejoCli.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequests.ts](packages/source-control-forgejo/src/server/forgejoPullRequests.ts)
- [packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts](packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts)
- [packages/source-control-gitcafe/src/server/GitCafeApi.ts](packages/source-control-gitcafe/src/server/GitCafeApi.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts)
- [packages/source-control-github/src/server/GitHubPullRequestApi.test.ts](packages/source-control-github/src/server/GitHubPullRequestApi.test.ts)
- [packages/source-control-github/src/server/GitHubPullRequestApi.ts](packages/source-control-github/src/server/GitHubPullRequestApi.ts)
- [packages/source-control-github/src/server/GitHubPullRequestProvider.test.ts](packages/source-control-github/src/server/GitHubPullRequestProvider.test.ts)
- [packages/source-control-github/src/server/GitHubPullRequestProvider.ts](packages/source-control-github/src/server/GitHubPullRequestProvider.ts)
- [packages/source-control-github/src/server/gitHubPullRequestJson.test.ts](packages/source-control-github/src/server/gitHubPullRequestJson.test.ts)
- [packages/source-control-github/src/server/gitHubPullRequestJson.ts](packages/source-control-github/src/server/gitHubPullRequestJson.ts)
- [packages/source-control-github/src/server/pullRequestReads.graphql](packages/source-control-github/src/server/pullRequestReads.graphql)
- [packages/source-control-github/src/server/pullRequestReads.graphql.ts](packages/source-control-github/src/server/pullRequestReads.graphql.ts)
- [packages/source-control-github/src/server/pullRequestReviews.graphql](packages/source-control-github/src/server/pullRequestReviews.graphql)
- [packages/source-control-github/src/server/pullRequestReviews.graphql.ts](packages/source-control-github/src/server/pullRequestReviews.graphql.ts)
- [packages/source-control-gitlab/src/server/GitLabCli.test.ts](packages/source-control-gitlab/src/server/GitLabCli.test.ts)
- [packages/source-control-gitlab/src/server/GitLabCli.ts](packages/source-control-gitlab/src/server/GitLabCli.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.legacy.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.legacy.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestProvider.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestProvider.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts](packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts)
- [packages/source-control-gitlab/src/server/GitLabSourceControlProvider.test.ts](packages/source-control-gitlab/src/server/GitLabSourceControlProvider.test.ts)
- [packages/source-control-gitlab/src/server/GitLabSourceControlProvider.ts](packages/source-control-gitlab/src/server/GitLabSourceControlProvider.ts)
- [packages/source-control-gitlab/src/server/gitLabChangeRequestTemplate.ts](packages/source-control-gitlab/src/server/gitLabChangeRequestTemplate.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequestJson.test.ts](packages/source-control-gitlab/src/server/gitLabMergeRequestJson.test.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequestJson.ts](packages/source-control-gitlab/src/server/gitLabMergeRequestJson.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequests.ts](packages/source-control-gitlab/src/server/gitLabMergeRequests.ts)

</details>



The `packages/source-control-*` family provides a unified, Effect-based source control integration layer within T3Code. It defines a protocol abstraction (`source-control-core`) and implements specific drivers for GitHub, GitLab, Bitbucket, Azure DevOps, Forgejo, and GitCafe. This architecture allows server-side pull request services, repository identity resolvers, and synchronization reactors to interact with disparate remote forge APIs using consistent domain types.

---

## 1. Core Abstraction (`source-control-core`)

The `source-control-core` package establishes the uniform contract implemented by all provider packages. At its center is the `PullRequestProviderApi` interface, which defines standard operations for listing, inspecting, creating, reviewing, and mutating pull/merge requests across different hosting providers `[packages/source-control-core/src/server/PullRequestProvider.ts:1-50]()`.

```mermaid
graph TD
    PullRequestService["PullRequestService"] --> PullRequestProviderApi["PullRequestProviderApi"]
    PullRequestProviderApi --> GitHubPullRequestProvider["GitHubPullRequestProvider"]
    PullRequestProviderApi --> GitLabPullRequestProvider["GitLabPullRequestProvider"]
    PullRequestProviderApi --> BitbucketPullRequestProvider["BitbucketPullRequestProvider"]
    PullRequestProviderApi --> AzureDevOpsPullRequestProvider["AzureDevOpsPullRequestProvider"]
    PullRequestProviderApi --> ForgejoPullRequestProvider["ForgejoPullRequestProvider"]
    PullRequestProviderApi --> GitCafePullRequestProvider["GitCafePullRequestProvider"]

    classDef default stroke:#000,fill:none;
```
*Sources: [packages/source-control-core/src/server/PullRequestProvider.ts:1-60](), [packages/shared/src/sourceControl.ts:1-6]() *

Error handling across providers is standardized through `PullRequestProviderError`, which categorizes failures such as rate-limiting (`rate-limited`), credential rejections (`unauthenticated`), and missing tools or resources (`missing-tool`, `not-found`). The core package also includes rate limit tracking utilities to monitor quota exhaustion and compute backoff windows.

Sources: `[packages/source-control-core/src/server/PullRequestProvider.ts:1-100]()`

---

## 2. Provider Implementations and JSON Mapping

Each supported source control platform resides in its own isolated package under `packages/source-control-*`. These packages translate platform-specific REST, GraphQL, or CLI payloads into canonical domain structures defined in `@t3tools/contracts` using dedicated JSON decoding and mapping utilities.

### GitHub (`@t3tools/source-control-github`)
The GitHub package utilizes both REST and GraphQL APIs via `GitHubPullRequestApi` and associated modules. Key modules handle fine-grained scopes, pagination headers, and enterprise data residency URLs `[packages/source-control-github/src/server/GitHubPullRequestApi.ts:1-50]()`.

### Bitbucket (`@t3tools/source-control-bitbucket`)
The Bitbucket package provides `BitbucketPullRequestProvider`, `BitbucketPullRequestApi`, and JSON mapping helpers (`bitbucketPullRequestJson`) to reconcile Bitbucket Cloud and Data Center API semantics with standard pull request workflows `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:1-35]()`. It evaluates permissions using `bitbucketViewerPermissions` and maps API error payloads via `bitbucketProviderFailure` `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:47-84]()`.

### GitLab, Azure DevOps, Forgejo, and GitCafe
- **GitLab**: Powered by `GitLabPullRequestCli` and `GitLabPullRequestProvider`, handling Merge Requests (MRs), discussion notes, pipeline status mapping, and viewer permissions via `gitLabViewerPermissions` `[packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts:1-73]()`.
- **Azure DevOps**: Manages PR APIs and handles non-standard remote URL structures via `AzureDevOpsCli` and `AzureDevOpsPullRequestProvider`.
- **Forgejo / Gitea**: Powered by `ForgejoCli` and `ForgejoPullRequestProvider`, supporting Codeberg and self-hosted instances with API response schemas mapped in `forgejoPullRequestJson.ts` `[packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts:83-114](), [packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts:16-66]()`.
- **GitCafe**: Implements localized change request APIs, JSON mapping in `gitCafePullRequestJson.ts`, and checkout integrations through `GitCafePullRequestProvider.ts` with defined capabilities like diffing, stack actions, and inline review comments `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts:25-46]()`.

Sources: `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:1-84]`, `[packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts:1-73]`, `[packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts:83-114]`, `[packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts:16-66]`, `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts:25-46]`, `[packages/source-control-github/src/server/GitHubPullRequestApi.ts:1-50]`

---

## 3. Registry, Discovery, and Repository Identity Resolution

The server coordinates multi-provider workflows through `SourceControlProviderRegistry` and `RepositoryIdentityResolver`, mapping local git checkouts to remote provider handles and canonical keys.

```mermaid
graph TD
    WorkspaceFolder["cwd"] --> RepositoryIdentityResolver["RepositoryIdentityResolver.resolve"]
    RepositoryIdentityResolver --> VcsDriverRegistry["VcsDriverRegistry.resolve"]
    VcsDriverRegistry --> GitVcsDriver["GitVcsDriver"]
    GitVcsDriver --> RemoteUrl["Remote URLs"]
    RemoteUrl --> SourceControlProviderRegistry["SourceControlProviderRegistry.resolveHandle"]
    SourceControlProviderRegistry --> ProviderMatch["SourceControlProviderService"]

    classDef default stroke:#000,fill:none;
```
*Sources: [apps/server/src/project/RepositoryIdentityResolver.ts:30-38](), [apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]() *

`RepositoryIdentityResolver` inspects local Git remotes (such as `origin` or `upstream`), strips promisor filters or scp-style prefixes, and generates stable `RepositoryIdentity` records containing canonical keys `[apps/server/src/project/RepositoryIdentityResolver.ts:73-133]()`. Meanwhile, `SourceControlProviderRegistry` uses discovery specs and authentication probes to bind each repository to the correct provider implementation `[apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]()`.

Sources: `[apps/server/src/project/RepositoryIdentityResolver.ts:30-133]`, `[apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]`

---

## 4. Terminology and Presentation Mapping

Different providers use distinct nomenclature for code review entities (e.g., Pull Requests vs. Merge Requests). The shared layer normalizes these terms dynamically via `resolveChangeRequestPresentation` and `getChangeRequestTerminologyForKind` `[packages/shared/src/sourceControl.ts:1-18]()`.

| Provider | Short Label | Singular Name | CLI Example |
| :--- | :--- | :--- | :--- |
| **GitHub** | `PR` | `pull request` | `gh pr checkout 123` |
| **GitLab** | `MR` | `merge request` | `glab mr checkout 123` |
| **Forgejo** | `PR` | `pull request` | `tea pr checkout 123` |
| **Azure DevOps** | `PR` | `pull request` | `az repos pr checkout --id 123` |
| **Bitbucket** | `PR` | `pull request` | N/A |
| **GitCafe** | `PR` | `pull request` | `cafe pr checkout 123` |

Additionally, Azure DevOps and other forges present unique challenges due to differing SSH and HTTPS remote representations (`ssh.dev.azure.com` vs. `dev.azure.com`). The normalization layer uses `isSshRemoteUrl` and `userlessScpRemoteHost` to correctly classify remote URLs `[packages/shared/src/sourceControl.ts:1-18]()`.

Sources: `[packages/shared/src/sourceControl.ts:1-19]`

---

## 5. Testing Harness Package (`source-control-testing`)

The `@t3tools/source-control-testing` package provides `TestSourceControlHost`, an in-memory mock server harness used extensively in unit and integration tests (such as `ForgejoSourceControlProvider.test.ts` and `GitCafePullRequestProvider.test.ts`) `[packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts:15-22]()`. It allows test suites to simulate rate limiting, network partitions, PR mutations, and review comments without issuing external network requests.

Sources: `[packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts:15-91]`, `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts:29-75]`

---

# Page: Terminal Backend

# Terminal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/process/externalLauncher.test.ts](apps/server/src/process/externalLauncher.test.ts)
- [apps/server/src/process/externalLauncher.ts](apps/server/src/process/externalLauncher.ts)
- [apps/server/src/terminal/Manager.test.ts](apps/server/src/terminal/Manager.test.ts)
- [apps/server/src/terminal/Manager.ts](apps/server/src/terminal/Manager.ts)
- [apps/server/src/terminal/NodePtyAdapter.test.ts](apps/server/src/terminal/NodePtyAdapter.test.ts)
- [apps/server/src/terminal/NodePtyAdapter.ts](apps/server/src/terminal/NodePtyAdapter.ts)
- [apps/web/src/components/ThreadTerminalDrawer.tsx](apps/web/src/components/ThreadTerminalDrawer.tsx)
- [apps/web/src/components/settings/ProviderAuthTerminal.tsx](apps/web/src/components/settings/ProviderAuthTerminal.tsx)
- [apps/web/src/components/settings/SettingsFontPreviews.tsx](apps/web/src/components/settings/SettingsFontPreviews.tsx)
- [apps/web/src/editorPreferences.test.ts](apps/web/src/editorPreferences.test.ts)
- [apps/web/src/editorPreferences.ts](apps/web/src/editorPreferences.ts)
- [apps/web/src/hooks/useFileMetadata.ts](apps/web/src/hooks/useFileMetadata.ts)
- [apps/web/src/terminal-links.test.ts](apps/web/src/terminal-links.test.ts)
- [apps/web/src/terminal-links.ts](apps/web/src/terminal-links.ts)
- [apps/web/src/terminal/ghostty/core.test.ts](apps/web/src/terminal/ghostty/core.test.ts)
- [apps/web/src/terminal/ghostty/core.ts](apps/web/src/terminal/ghostty/core.ts)
- [apps/web/src/terminal/ghostty/keyCodes.test.ts](apps/web/src/terminal/ghostty/keyCodes.test.ts)
- [apps/web/src/terminal/ghostty/keyCodes.ts](apps/web/src/terminal/ghostty/keyCodes.ts)
- [apps/web/src/terminal/ghostty/runtime.ts](apps/web/src/terminal/ghostty/runtime.ts)
- [apps/web/src/terminal/ghostty/surface.test.ts](apps/web/src/terminal/ghostty/surface.test.ts)
- [apps/web/src/terminal/ghostty/surface.ts](apps/web/src/terminal/ghostty/surface.ts)
- [packages/contracts/src/editor.ts](packages/contracts/src/editor.ts)
- [packages/contracts/src/terminal.ts](packages/contracts/src/terminal.ts)
- [packages/provider-acp-registry/src/server/auth.test.ts](packages/provider-acp-registry/src/server/auth.test.ts)
- [packages/provider-acp-registry/src/server/auth.ts](packages/provider-acp-registry/src/server/auth.ts)
- [packages/shared/src/PtyAdapter.ts](packages/shared/src/PtyAdapter.ts)
- [packages/shared/src/codexFileCitations.test.ts](packages/shared/src/codexFileCitations.test.ts)
- [packages/shared/src/codexFileCitations.ts](packages/shared/src/codexFileCitations.ts)
- [packages/shared/src/codexMarkdownDirectives.test.ts](packages/shared/src/codexMarkdownDirectives.test.ts)
- [packages/shared/src/codexMarkdownDirectives.ts](packages/shared/src/codexMarkdownDirectives.ts)
- [packages/shared/src/editor.ts](packages/shared/src/editor.ts)
- [packages/shared/src/fileLinks.test.ts](packages/shared/src/fileLinks.test.ts)
- [packages/shared/src/fileLinks.ts](packages/shared/src/fileLinks.ts)
- [scripts/scenarios/relative-citation-opens-punctuated-file.e2e.ts](scripts/scenarios/relative-citation-opens-punctuated-file.e2e.ts)
- [scripts/scenarios/start-app.ts](scripts/scenarios/start-app.ts)
- [scripts/scenarios/terminal-bare-filename-opens-its-location.e2e.ts](scripts/scenarios/terminal-bare-filename-opens-its-location.e2e.ts)
- [scripts/scenarios/terminal-file-uri-opens-its-exact-file.e2e.ts](scripts/scenarios/terminal-file-uri-opens-its-exact-file.e2e.ts)
- [scripts/scenarios/terminal-hostname-file-link-opens-its-file.e2e.ts](scripts/scenarios/terminal-hostname-file-link-opens-its-file.e2e.ts)
- [scripts/scenarios/terminal-numlock-off-keypad-navigates.e2e.ts](scripts/scenarios/terminal-numlock-off-keypad-navigates.e2e.ts)

</details>



The Terminal Backend provides server-side pseudoterminal (PTY) process management within the T3Code system. It centers around the `TerminalManager` service (`apps/server/src/terminal/Manager.ts`), which integrates PTY process lifecycle using either `node-pty` via `NodePtyAdapter` (`apps/server/src/terminal/NodePtyAdapter.ts`) or Bun's native PTY integration via adapter interfaces (`@t3tools/shared/PtyAdapter`). The service handles terminal session creation, input/output streaming over Effect RPC, session state retention, scrollback history persistence, subprocess activity monitoring relative to threads and environments, and external application/editor launching (`apps/server/src/process/externalLauncher.ts`).

Clients attach to terminal sessions through WebSocket RPC methods, subscribing to live output streams while maintaining independent local renderer state via `ThreadTerminalDrawer` (`apps/web/src/components/ThreadTerminalDrawer.tsx`) and Ghostty WASM surfaces (`apps/web/src/terminal/ghostty/surface.ts`).

Sources: [apps/server/src/process/externalLauncher.ts:1-50](), [apps/server/src/terminal/Manager.ts:1-181](), [apps/server/src/terminal/NodePtyAdapter.ts:1-200](), [apps/web/src/components/ThreadTerminalDrawer.tsx:1-100](), [apps/web/src/terminal/ghostty/surface.ts:1-60]()

---

## Architecture & Code Entity Mapping

The terminal backend architecture bridges client-side requests to host-level shell processes through strongly-typed Effect services and adapter boundaries. The mapping between natural language concepts and concrete code entities is illustrated below.

Title: Terminal Backend Architecture

```mermaid
graph TB
  subgraph ClientLayer ["Client Layer"]
    ThreadTerminalDrawer["ThreadTerminalDrawer<br/>(apps/web/src/components/ThreadTerminalDrawer.tsx)"]
    GhosttySurface["GhosttyTerminalSurface<br/>(apps/web/src/terminal/ghostty/surface.ts)"]
    wsNativeApi["wsNativeApi"]
  end

  subgraph ServerServices ["Server Service Layer"]
    TerminalManager["TerminalManager<br/>(apps/server/src/terminal/Manager.ts)"]
    ExternalLauncher["ExternalLauncher<br/>(apps/server/src/process/externalLauncher.ts)"]
    TerminalSessions["TerminalSessionState Map"]
  end

  subgraph PtyAbstraction ["PTY Abstraction Layer"]
    PtyAdapter["PtyAdapter<br/>(@t3tools/shared/PtyAdapter)"]
    NodePtyAdapter["NodePtyAdapter<br/>(apps/server/src/terminal/NodePtyAdapter.ts)"]
  end

  subgraph ProcessLayer ["Host Process Layer"]
    HostProcess["HostProcess / Shell Processes"]
  end

  ThreadTerminalDrawer --> GhosttySurface
  ThreadTerminalDrawer -->|"terminal.write()"| wsNativeApi
  wsNativeApi -->|"terminalManager.write()"| TerminalManager
  TerminalManager --> TerminalSessions
  TerminalManager --> PtyAdapter
  PtyAdapter --> NodePtyAdapter
  NodePtyAdapter --> HostProcess
  TerminalManager --> ExternalLauncher
```
Sources: [apps/server/src/process/externalLauncher.ts:115-135](), [apps/server/src/terminal/Manager.ts:142-181](), [apps/server/src/terminal/NodePtyAdapter.ts:168-200](), [apps/web/src/components/ThreadTerminalDrawer.tsx:150-185](), [apps/web/src/terminal/ghostty/surface.ts:50-100]()

---

## TerminalManager Service

The `TerminalManager` service acts as the central orchestration point for all terminal sessions spawned by the server. It maintains active session registries, coordinates stream listeners, and enforces retention limits.

### Service Interface & Methods

The service exposes core operations defined via contracts and service boundaries:

| Method          | Input Type             | Description                                                                                 |
|-----------------|------------------------|---------------------------------------------------------------------------------------------|
| `open`          | `TerminalOpenInput`    | Spawns or attaches to a terminal session keyed by `threadId` and `terminalId`, restoring scrollback [apps/server/src/terminal/Manager.ts:171-176](), [packages/contracts/src/terminal.ts:36-45](). |
| `attachStream`  | `TerminalAttachInput`  | Attaches a listener stream to a terminal session, sending an initial snapshot followed by live output [packages/contracts/src/terminal.ts:47-59](). |
| `observeStream` | `TerminalObserveInput` | Observes an existing session without spawning or modifying session liveness [packages/contracts/src/terminal.ts:61-62](). |
| `write`         | `TerminalWriteInput`   | Writes input data to the target terminal PTY process [packages/contracts/src/terminal.ts:64-68](). |
| `resize`        | `TerminalResizeInput`  | Resizes the PTY dimensions (`cols`, `rows`) [packages/contracts/src/terminal.ts:70-75](). |

Sources: [apps/server/src/terminal/Manager.ts:168-181](), [packages/contracts/src/terminal.ts:24-85]()

### Limits and Configuration Constants

- **History Bounds**: Terminals retain up to `5,000` lines and `8 MiB` of UTF-8 scrollback data per session [apps/server/src/terminal/Manager.ts:94-95]().
- **Chunk Limits**: Maximum history chunk length is bounded at `16 KiB` [apps/server/src/terminal/Manager.ts:98-98]().
- **Session Retention**: Default max retained inactive sessions is set to `128` [apps/server/src/terminal/Manager.ts:111-111]().
- **Process Termination**: Default process kill grace period is `1,000 ms` [apps/server/src/terminal/Manager.ts:110-110]().

Sources: [apps/server/src/terminal/Manager.ts:94-113]()

---

## PTY Adapter Layer and node-pty Integration

Terminal PTY process management relies on the `PtyAdapter` interface, implemented natively by `NodePtyAdapter` for Node.js and Electron environments [apps/server/src/terminal/NodePtyAdapter.ts:1-200]().

### Module Loading and Spawn Helpers

- `NodePtyModuleLoaderRef` dynamically resolves `node-pty` using a CommonJS `createRequire` bridge (`NodeModule.createRequire`) to support single-executable bundles where standard dynamic `import()` cannot load native addons from disk [apps/server/src/terminal/NodePtyAdapter.ts:39-47]().
- `ensureNodePtySpawnHelperExecutable` validates and sets executable permissions (`0o755`) on the platform-specific `spawn-helper` binary on POSIX systems prior to process spawn [apps/server/src/terminal/NodePtyAdapter.ts:73-88]().

### Windows PID Readiness

On Windows systems, `node-pty` defers process creation across named pipes. `waitForWindowsPid` listens to the private `ready_datapipe` socket event to guarantee that a valid process ID (`pid`) is assigned before resuming the spawn effect [apps/server/src/terminal/NodePtyAdapter.ts:92-142]().

Sources: [apps/server/src/terminal/NodePtyAdapter.ts:39-168]()

---

## Terminal I/O Data Flow

The following sequence illustrates command execution and event streaming from the client UI down to the PTY process using concrete code components:

Title: Terminal I/O Event Streaming Sequence

```mermaid
sequenceDiagram
    participant ThreadTerminalDrawer as "ThreadTerminalDrawer"
    participant wsNativeApi as "wsNativeApi"
    participant TerminalManager as "TerminalManager"
    participant NodePtyProcess as "NodePtyProcess"

    ThreadTerminalDrawer->>wsNativeApi: "terminal.write({threadId, terminalId, data})"
    wsNativeApi->>TerminalManager: "TerminalManager.write(input)"
    TerminalManager->>NodePtyProcess: "process.write(data)"
    NodePtyProcess-->>TerminalManager: "onData callback"
    TerminalManager-->>wsNativeApi: "TerminalAttachStreamEvent (output)"
    wsNativeApi-->>ThreadTerminalDrawer: "Stream event to client renderer"
```
Sources: [apps/server/src/terminal/Manager.ts:168-181](), [apps/server/src/terminal/NodePtyAdapter.ts:170-200]()

---

## Lifecycle Relative to Threads and Environments

Terminal sessions are bound directly to thread and environment scopes:
- **Thread Scoping**: Each terminal session belongs to a specific `ThreadId` and `ProjectId`, ensuring worktrees, working directories, and environment variables align with the active coding thread [apps/server/src/terminal/Manager.ts:171-176]().
- **Environment Resolution**: Terminal environments merge project-specific variables, custom provider instance configurations (`ProviderInstanceId`), and stripped blocklisted shell variables (`TERMINAL_ENV_BLOCKLIST`) to avoid inheriting unintended multiplexer or runtime contamination [apps/server/src/terminal/Manager.ts:120-132]().

Sources: [apps/server/src/terminal/Manager.ts:120-132](), [apps/server/src/terminal/Manager.ts:171-176]()

---

## External Editor and App Launching

The backend coordinates external app and editor launching through the `ExternalLauncher` service (`apps/server/src/process/externalLauncher.ts`) and editor schemas (`packages/contracts/src/editor.ts`). When users interact with file links or quick actions inside terminals or chat views, `ExternalLauncher` resolves executable commands across platforms (`darwin`, `linux`, `win32`), strips unsafe runner variables such as `ELECTRON_RUN_AS_NODE`, and handles positioning (`line`, `column`) for IDEs like VS Code, Cursor, Zed, and JetBrains products [apps/server/src/process/externalLauncher.ts:115-175](), [packages/contracts/src/editor.ts:17-150]().

Sources: [apps/server/src/process/externalLauncher.ts:115-175](), [packages/contracts/src/editor.ts:17-150]()

---

## Persistence, Scrollback History, and Shell Settings

Terminal output history is managed incrementally to balance memory usage and client reconnection fidelity:

1. **In-Memory Buffer**: PTY data events append chunks to an internal buffer subject to line (5,000) and byte (8 MiB) limits [apps/server/src/terminal/Manager.ts:94-95]().
2. **Debounced Persistence**: Disk writes are coalesced and debounced via a keyed worker (`makeKeyedCoalescingWorker`) to prevent excessive I/O load during high-throughput output [apps/server/src/terminal/Manager.ts:38-39]().
3. **Restoration**: When opening a session, history restoration reads only the bounded tail of stored log files, stripping incomplete UTF-8 prefixes and respecting line caps without loading entire logs into memory [apps/server/src/terminal/Manager.ts:171-176]().
4. **Fish Shell Integration**: When starting shells like `fish`, T3Code launches them with flags preventing startup waits for terminal device replies, avoiding prompt latency [apps/server/src/terminal/Manager.ts:120-176]().

Sources: [apps/server/src/terminal/Manager.ts:38-39](), [apps/server/src/terminal/Manager.ts:94-95](), [apps/server/src/terminal/Manager.ts:120-176]()

---

# Page: Keybindings System

# Keybindings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/keybindings.test.ts](apps/server/src/keybindings.test.ts)
- [apps/server/src/keybindings.ts](apps/server/src/keybindings.ts)
- [apps/server/src/observability/Metrics.ts](apps/server/src/observability/Metrics.ts)
- [apps/server/src/orchestration-v2/RunMetrics.test.ts](apps/server/src/orchestration-v2/RunMetrics.test.ts)
- [apps/server/src/orchestration-v2/RunMetrics.ts](apps/server/src/orchestration-v2/RunMetrics.ts)
- [apps/web/src/components/settings/KeybindingsSettings.browser.test.tsx](apps/web/src/components/settings/KeybindingsSettings.browser.test.tsx)
- [apps/web/src/components/settings/KeybindingsSettings.logic.test.ts](apps/web/src/components/settings/KeybindingsSettings.logic.test.ts)
- [apps/web/src/components/settings/KeybindingsSettings.logic.ts](apps/web/src/components/settings/KeybindingsSettings.logic.ts)
- [apps/web/src/components/settings/KeybindingsSettings.tsx](apps/web/src/components/settings/KeybindingsSettings.tsx)
- [apps/web/src/components/settings/useSnapShotShortcutRecorder.tsx](apps/web/src/components/settings/useSnapShotShortcutRecorder.tsx)
- [apps/web/src/keybindings.test.ts](apps/web/src/keybindings.test.ts)
- [apps/web/src/keybindings.ts](apps/web/src/keybindings.ts)
- [apps/web/src/lib/snapShotShortcut.test.ts](apps/web/src/lib/snapShotShortcut.test.ts)
- [docs/user/keybindings.md](docs/user/keybindings.md)
- [packages/contracts/src/keybindings.test.ts](packages/contracts/src/keybindings.test.ts)
- [packages/contracts/src/keybindings.ts](packages/contracts/src/keybindings.ts)
- [packages/shared/src/keybindings.ts](packages/shared/src/keybindings.ts)

</details>



The keybindings system in T3Code manages user-defined and default keyboard shortcuts across the application ecosystem. It spans server-side configuration management (`apps/server/src/keybindings.ts`) responsible for parsing, schema validation, persistence, and synchronization, and a client-side runtime (`apps/web/src/keybindings.ts`) that matches incoming keyboard events to commands via context-sensitive `when` clause evaluation [docs/user/keybindings.md:1-5(), apps/server/src/keybindings.ts:1-182(), apps/web/src/keybindings.ts:1-198()].

Sources:
- [docs/user/keybindings.md:1-5]()
- [apps/server/src/keybindings.ts:1-182]()
- [apps/web/src/keybindings.ts:1-198]()

---

## Architecture Overview

The keybindings architecture splits responsibilities between the backend server and frontend client runtimes:

- **Server-Side (`Keybindings`)**: Loads `keybindings.json`, validates schemas via Effect, compiles string-based shortcuts and `when` expressions into abstract syntax trees (ASTs), merges user rules with default bindings, and broadcasts updates over a reactive pub/sub channel [apps/server/src/keybindings.ts:46-81()].
- **Client-Side (`resolveShortcutCommand`)**: Subscribes to the resolved configuration, intercepts keyboard events via `ShortcutEventLike` listeners, evaluates `when` AST nodes against local UI contexts (`ShortcutMatchContext`), and dispatches mapped commands [apps/web/src/keybindings.ts:28-95(), apps/web/src/keybindings.ts:179-198()].

### Server & Client Code Entity Space

```mermaid
graph TB
    subgraph "Server Space"
        ServerConfig["ServerConfig.ServerConfig<br/>apps/server/src/config.ts"]
        KeybindingsSvc["Keybindings.Keybindings<br/>apps/server/src/keybindings.ts"]
        Parser["parseKeybindingShortcut() & parseKeybindingWhenExpression()<br/>packages/shared/src/keybindings.ts"]
        Compiler["compileResolvedKeybindingRule()<br/>packages/shared/src/keybindings.ts"]
    end

    subgraph "Client Space"
        ClientRuntime["Keybindings Event Handlers<br/>apps/web/src/keybindings.ts"]
        Resolver["resolveShortcutCommand()<br/>apps/web/src/keybindings.ts"]
        Evaluator["evaluateWhenNode()<br/>apps/web/src/keybindings.ts"]
    end

    ServerConfig --> KeybindingsSvc
    KeybindingsSvc --> Parser
    Parser --> Compiler
    Compiler --> ClientRuntime
    ClientRuntime --> Resolver
    Resolver --> Evaluator
```

Sources:
- [apps/server/src/keybindings.ts:174-182]()
- [apps/web/src/keybindings.ts:144-165]()
- [packages/contracts/src/keybindings.ts:174-179]()

---

## Configuration File Format

The user keybindings configuration is stored at `~/.t3/userdata/keybindings.json` and conforms to the `KeybindingsConfig` schema (`KeybindingRule[]`) defined in `packages/contracts/src/keybindings.ts` [docs/user/keybindings.md:95-97(), packages/contracts/src/keybindings.ts:145-155()].

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `key` | `KeybindingValue` | Yes | Shortcut string representation (e.g., `"mod+j"`, `"ctrl+shift+d"`) [packages/contracts/src/keybindings.ts:136-140]() |
| `command` | `KeybindingCommand` | Yes | Command identifier executed when matched [packages/contracts/src/keybindings.ts:130-134]() |
| `when` | `KeybindingWhen` | No | Optional boolean expression string restricting context [packages/contracts/src/keybindings.ts:141-149]() |

### Available Commands

Commands are enumerated in `STATIC_KEYBINDING_COMMANDS` or matched dynamically via `SCRIPT_RUN_COMMAND_PATTERN`:
- **Static Commands**: UI toggles, terminal controls, navigation, and panel operations such as `terminal.toggle`, `terminal.split`, `diff.toggle`, `sidebar.toggle`, `chat.new`, and thread navigation shortcuts (`thread.jump.1` through `thread.jump.9`) [packages/contracts/src/keybindings.ts:10-20(), packages/contracts/src/keybindings.ts:58-120()].
- **Dynamic Project Scripts**: Commands matching `script.{id}.run` generated from project configurations [packages/contracts/src/keybindings.ts:121-128()].

### Key Syntax and Modifiers

Shortcuts use `+` separators between modifiers and keys. The parser `parseKeybindingShortcut` evaluates strings into `KeybindingShortcut` structures:
- `mod`: Platform-dependent modifier (`Cmd` on macOS, `Ctrl` on Windows/Linux) [docs/user/keybindings.md:49-52()].
- `meta` / `cmd`: Command / Meta key [docs/user/keybindings.md:122()].
- `ctrl` / `control`: Control key [docs/user/keybindings.md:122()].
- `shift`: Shift key [docs/user/keybindings.md:122()].
- `alt` / `option`: Alternate / Option key [docs/user/keybindings.md:122()].

Sources:
- [packages/contracts/src/keybindings.ts:121-171]()
- [packages/shared/src/keybindings.ts:1-153]()
- [apps/server/src/keybindings.ts:145-156]()

---

## Server-Side Architecture

The server-side service `Keybindings` (`apps/server/src/keybindings.ts`) manages config file persistence, file watching, and compilation [apps/server/src/keybindings.ts:1-182()].

### Compilation Pipeline

```mermaid
graph LR
    RawJSON["keybindings.json<br/>Raw String"]
    SchemaDecode["KeybindingRule[]<br/>Schema.decodeUnknownEffect"]
    ParseShortcut["parseKeybindingShortcut()"]
    ParseWhen["parseKeybindingWhenExpression()"]
    Compile["compileResolvedKeybindingRule()"]
    Resolved["ResolvedKeybindingsConfig<br/>ResolvedKeybindingFromConfig"]

    RawJSON --> SchemaDecode
    SchemaDecode --> ParseShortcut
    SchemaDecode --> ParseWhen
    ParseShortcut --> Compile
    ParseWhen --> Compile
    Compile --> Resolved
```

### When Clause Limits and AST

- Expressions are parsed into `KeybindingWhenNode` recursive structures (identifiers, `not`, `and`, `or`) [packages/contracts/src/keybindings.ts:179-206()].
- Invariants enforced by contracts:
  - Maximum expression depth: `MAX_WHEN_EXPRESSION_DEPTH = 64` [packages/contracts/src/keybindings.ts:6()].
  - Maximum when string length: `MAX_KEYBINDING_WHEN_LENGTH = 256` [packages/contracts/src/keybindings.ts:5()].
  - Maximum keybindings count: `MAX_KEYBINDINGS_COUNT = 256` [packages/contracts/src/keybindings.ts:8()].

Sources:
- [apps/server/src/keybindings.ts:46-81]()
- [packages/contracts/src/keybindings.ts:4-8]()
- [packages/shared/src/keybindings.ts:139-168]()

---

## Client-Side Architecture

Client-side matching is implemented in `apps/web/src/keybindings.ts`. The `resolveShortcutCommand` function iterates backward through resolved keybindings to prioritize user overrides [apps/web/src/keybindings.ts:179-198()].

### Client Event Matching & Evaluation

```mermaid
graph TB
    Event["ShortcutEventLike<br/>KeyboardEvent"] --> Matcher["resolveShortcutCommand()<br/>apps/web/src/keybindings.ts"]
    Matcher --> Loop["Iterate backward through<br/>ResolvedKeybindingsConfig"]
    Loop --> WhenCheck["matchesWhenClause()<br/>evaluateWhenNode()"]
    WhenCheck --> KeyCheck["matchesKeybindingShortcut()<br/>apps/web/src/keybindings.ts"]
    KeyCheck --> ReturnCmd["Return KeybindingCommand"]
```

### Context Keys

The `ShortcutMatchContext` object supplies boolean values for evaluating when clauses:
- `terminalFocus`, `terminalOpen` [apps/web/src/keybindings.ts:33-36(), docs/user/keybindings.md:127-128()]
- `previewFocus`, `previewOpen` [apps/web/src/keybindings.ts:33-36(), docs/user/keybindings.md:127-128()]
- `modelPickerOpen`, `usagePageOpen`, `composerFocus` [docs/user/keybindings.md:127-128()]
- `turnRunning`, `editableFocus`, `isWeb`, `isDesktop` [apps/web/src/keybindings.ts:37-38(), docs/user/keybindings.md:127-134()]

Sources:
- [apps/web/src/keybindings.ts:28-95]()
- [apps/web/src/keybindings.ts:179-198]()
- [docs/user/keybindings.md:113-134]()

---

# Summary

The Keybindings System combines Effect-based server configuration management with robust client-side AST matching. Through atom subscriptions, atomic file writes (`writeFileStringAtomically`), and project script bindings (`script.{id}.run`), it provides predictable, customizable shortcut handling across web and desktop runtimes [packages/contracts/src/keybindings.ts:121-128(), apps/server/src/keybindings.ts:35()].

Sources:
- [packages/contracts/src/keybindings.ts:121-128]()
- [apps/server/src/keybindings.ts:35]()

---

# Page: AI Provider Adapters

# AI Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/claudeModelOptions.test.ts](apps/server/src/claudeModelOptions.test.ts)
- [apps/server/src/claudeModelOptions.ts](apps/server/src/claudeModelOptions.ts)
- [apps/server/src/provider/ClaudeCapabilitiesProbe.test.ts](apps/server/src/provider/ClaudeCapabilitiesProbe.test.ts)
- [apps/server/src/provider/ClaudeCodeModelRoutes.test.ts](apps/server/src/provider/ClaudeCodeModelRoutes.test.ts)
- [apps/server/src/provider/ClaudeCodeModelRoutes.ts](apps/server/src/provider/ClaudeCodeModelRoutes.ts)
- [apps/server/src/provider/ClaudeModelCatalog.test.ts](apps/server/src/provider/ClaudeModelCatalog.test.ts)
- [apps/server/src/provider/ClaudeModelCatalog.testFixtures.ts](apps/server/src/provider/ClaudeModelCatalog.testFixtures.ts)
- [apps/server/src/provider/ClaudeModelCatalog.ts](apps/server/src/provider/ClaudeModelCatalog.ts)
- [apps/server/src/provider/ClaudeModelManifest.ts](apps/server/src/provider/ClaudeModelManifest.ts)
- [apps/server/src/provider/ClaudeProvider.ts](apps/server/src/provider/ClaudeProvider.ts)
- [apps/server/src/provider/CodexProvider.test.ts](apps/server/src/provider/CodexProvider.test.ts)
- [apps/server/src/provider/CodexProvider.ts](apps/server/src/provider/CodexProvider.ts)
- [apps/server/src/provider/Drivers/ClaudeDriver.ts](apps/server/src/provider/Drivers/ClaudeDriver.ts)
- [apps/server/src/provider/Drivers/ClaudeHome.test.ts](apps/server/src/provider/Drivers/ClaudeHome.test.ts)
- [apps/server/src/provider/Drivers/ClaudeHome.ts](apps/server/src/provider/Drivers/ClaudeHome.ts)
- [apps/server/src/provider/Drivers/CodexDriver.test.ts](apps/server/src/provider/Drivers/CodexDriver.test.ts)
- [apps/server/src/provider/Drivers/CodexDriver.ts](apps/server/src/provider/Drivers/CodexDriver.ts)
- [apps/server/src/provider/Drivers/CodexManagedProvider.ts](apps/server/src/provider/Drivers/CodexManagedProvider.ts)
- [apps/server/src/provider/ModelManifest.test.ts](apps/server/src/provider/ModelManifest.test.ts)
- [apps/server/src/provider/ModelManifest.ts](apps/server/src/provider/ModelManifest.ts)
- [apps/server/src/provider/ProviderRegistry.test.ts](apps/server/src/provider/ProviderRegistry.test.ts)
- [apps/server/src/provider/ProviderRegistry.ts](apps/server/src/provider/ProviderRegistry.ts)
- [apps/server/src/provider/model-manifest.json](apps/server/src/provider/model-manifest.json)
- [apps/server/src/provider/providerCompatibility.test.ts](apps/server/src/provider/providerCompatibility.test.ts)
- [apps/server/src/provider/providerCompatibility.ts](apps/server/src/provider/providerCompatibility.ts)
- [apps/server/src/textGeneration/ClaudeTextGeneration.test.ts](apps/server/src/textGeneration/ClaudeTextGeneration.test.ts)
- [apps/server/src/textGeneration/ClaudeTextGeneration.ts](apps/server/src/textGeneration/ClaudeTextGeneration.ts)
- [apps/server/src/textGeneration/testing/ClaudeTextGeneration.fixture.mjs](apps/server/src/textGeneration/testing/ClaudeTextGeneration.fixture.mjs)
- [docs/internals/model-manifest.md](docs/internals/model-manifest.md)
- [packages/client-runtime/src/providerSkills.test.ts](packages/client-runtime/src/providerSkills.test.ts)
- [packages/client-runtime/src/providerSkills.ts](packages/client-runtime/src/providerSkills.ts)
- [packages/contracts/src/server.test.ts](packages/contracts/src/server.test.ts)
- [packages/contracts/src/server.ts](packages/contracts/src/server.ts)
- [packages/provider-core/src/server/driver.ts](packages/provider-core/src/server/driver.ts)

</details>



The T3Code AI Provider Adapter system implements a multi-provider architecture that abstracts various AI backends—such as Claude, Codex, OpenCode, Grok, Cursor, and Pi—into a unified interface [apps/server/src/provider/Drivers/ClaudeDriver.ts:1-14](), [apps/server/src/provider/Drivers/CodexDriver.ts:1-22](), [apps/server/src/provider/ProviderRegistry.ts:53-109](). This layer manages the translation between T3Code's internal orchestration events and the specific protocols required by each external AI agent and large language model (LLM).

Its purpose is to isolate provider-specific logic—including capabilities probing, session management, command processing, and event handling—behind a consistent API surface. This enables orchestration, UI, and client layers to interact with diverse AI providers transparently and safely.

For detailed information on individual built-in provider drivers, their session runtimes, capability probes, model manifests, usage limits, and maintenance, see [Built-in Provider Drivers](#5.7.1). For Agent Control Protocol (ACP) adapters and registry providers, see [ACP Protocol & Registry Providers](#5.7.2). For AI text-generation and review service integrations (such as generating thread titles, commit messages, and PR descriptions), refer to [Text Generation & Review Services](#5.7.3).

---

## Provider Architecture Overview

The provider adapter subsystem is designed as a modular, layered routing and runtime system. The central routing layer directs requests and events to registered adapter implementations based on provider instance identifiers and driver kinds. The architecture divides concerns between *adapters* (high-level protocol handlers) and *drivers* (low-level process or SDK interfacing) [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-120](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-138]().

### Key Components

- **`ProviderService` / `ProviderRegistry`**: The central service entrypoints used by orchestration code to execute commands, route requests, manage instance states, and subscribe to live provider event streams [apps/server/src/provider/ProviderRegistry.ts:53-109]().
- **`ModelManifest`**: Manages remote and bundled fallback model catalogs (`model-manifest.json`), capability definitions, and version compatibility metadata [apps/server/src/provider/ModelManifest.ts:1-15](), [apps/server/src/provider/model-manifest.json:1-15]().
- **`ProviderInstanceRegistry`**: Tracks registered provider instances across user environments, mapping instance IDs to driver configurations and authentication state [apps/server/src/provider/ProviderRegistry.ts:30-40]().

### Provider Routing & Command Flow

Diagram: Provider Routing Architecture to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Request"] --> B["ProviderService Routing"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ProviderRegistry (ProviderRegistry.ts)"]
        C --> D["ClaudeDriver (ClaudeDriver.ts)"]
        C --> E["CodexDriver (CodexDriver.ts)"]
        C --> F["ClaudeAdapterV2 (ClaudeAdapterV2.ts)"]
        C --> G["CodexAdapterV2 (CodexAdapterV2.ts)"]
    end
```
Sources: [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-135](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-140](), [apps/server/src/provider/ProviderRegistry.ts:53-109]()

---

## Adapter and Driver Separation

The design differentiates *adapters* as higher-level protocol implementations that interpret thread turns into provider-specific RPCs or SDK calls, from *drivers* which own the lifecycle and execution of external processes, environment setup, and CLI wrappings [apps/server/src/provider/Drivers/ClaudeDriver.ts:1-15](), [apps/server/src/provider/Drivers/CodexDriver.ts:1-23]().

- **Driver Responsibilities:** Each driver defines its configuration schema (e.g., `ClaudeSettings`, `CodexSettings`), metadata, usage readers, and factory methods that return provider instances bundling snapshot probes, adapters, and text generation closures [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-125](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-140]().
- **Adapter Responsibilities:** Adapters manage turn execution, streaming, tool calls, and runtime requests (such as user input and approvals) over underlying process connections or SDK boundaries [packages/provider-core/src/server/driver.ts:1-35](), [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts:81-103]().

Diagram: Driver and Instance Creation Lifecycle
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        A["ProviderDriver (ClaudeDriver/CodexDriver)"] -->|"create({ instanceId, config })"| B["ProviderInstance"]
        B --> C["snapshot (ManagedServerProvider)"]
        B --> D["adapter (AdapterV2 Runtime)"]
        B --> E["textGeneration (TextGen closures)"]
    end
```
Sources: [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-140](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-140]()

---

## Session Directory and Persistence

The provider session directory maintains mappings from persistent session IDs to runtime session state.

- Persistent session state includes fields like the current working directory (`cwd`), model configuration, resume cursors, and last known status [apps/server/src/provider/ProviderRegistry.ts:70-75]().
- Sessions may be resumed on server restart by reconstructing runtime contexts from stored metadata or durable native references (such as Pi session files or Codex continuation identities) [packages/contracts/src/server.ts:163-166]().
- Each session is bound to a specific provider instance to isolate state across distinct accounts or configurations [apps/server/src/provider/Drivers/CodexDriver.ts:1-20]().

Sources: [packages/contracts/src/server.ts:163-166](), [apps/server/src/provider/ProviderRegistry.ts:70-75]()

---

## Model Catalogs and Manifests

Model metadata, capabilities, version compatibility rules, and default selection options are governed by `ModelManifest` and provider-specific catalogs [apps/server/src/provider/ModelManifest.ts:1-20](), [apps/server/src/provider/model-manifest.json:1-35]().

- **Remote & Bundled Fallback**: The server fetches latest manifest data from repository remotes while falling back to cached disk copies and bundled default assets (`model-manifest.json`) [apps/server/src/provider/ModelManifest.ts:1-15](), [apps/server/src/provider/model-manifest.json:1-15]().
- **Catalog Resolution**: Catalogs resolve model slugs, custom model settings, capabilities descriptors (like effort and thinking levels), and version update requirements [apps/server/src/provider/ClaudeModelCatalog.ts:69-95](), [apps/server/src/provider/model-manifest.json:131-210]().

Sources: [apps/server/src/provider/ModelManifest.ts:1-40](), [apps/server/src/provider/model-manifest.json:1-150]()

---

## Relationship to Child Pages

This page provides a high-level overview of the AI provider adapter architecture. Details on specific per-provider implementations, session runtimes, usage limits, model manifests, and advanced protocol handling are covered separately:

- For comprehensive information on supported built-in provider drivers—including adapters for Claude, Codex, Cursor, Grok, OpenCode, Antigravity, and Pi—see [Built-in Provider Drivers](#5.7.1).
- For Agent Control Protocol adapters and registry connections, refer to [ACP Protocol & Registry Providers](#5.7.2).
- For text generation and review service layers, covering commit message assistance, thread title generation, and PR descriptions, refer to [Text Generation & Review Services](#5.7.3).

---

## Summary Tables

| Component | Description | Code Example / Location |
|---|---|---|
| `ClaudeDriver` | Driver implementation for the Claude Agent SDK runtime | [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-140]() |
| `CodexDriver` | Per-instance driver for the Codex app-server runtime | [apps/server/src/provider/Drivers/CodexDriver.ts:130-140]() |
| `ModelManifest` | Remote model metadata service with bundled fallback | [apps/server/src/provider/ModelManifest.ts:1-25]() |
| `ClaudeAdapterV2` | Orchestrator-v2 adapter for Claude Agent SDK turns | [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-35]() |
| `CodexAdapterV2` | Orchestrator-v2 adapter for Codex App-Server | [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts:1-30]() |

Sources: [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-140](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-140](), [apps/server/src/provider/ModelManifest.ts:1-25](), [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-35](), [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts:1-30]()

---

## Terminology Diagram: Provider Subsystem to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["Model Selection & Discovery"] --> B["Model Catalog Service"]
        C["Process Spawning & Isolation"] --> D["Driver Factory"]
    end

    subgraph "CodeEntitySpace"
        B --> E["resolveProviderCatalog (ModelManifest.ts)"]
        B --> F["BUNDLED_CLAUDE_MODEL_CATALOG (ClaudeModelCatalog.ts)"]
        D --> G["ClaudeDriver (ClaudeDriver.ts)"]
        D --> H["CodexDriver (CodexDriver.ts)"]
        D --> I["ProviderRegistry (ProviderRegistry.ts)"]
    end
```
Sources: [apps/server/src/provider/ModelManifest.ts:1-40](), [apps/server/src/provider/ClaudeModelCatalog.ts:1-25](), [apps/server/src/provider/Drivers/ClaudeDriver.ts:112-140](), [apps/server/src/provider/Drivers/CodexDriver.ts:130-140](), [apps/server/src/provider/ProviderRegistry.ts:53-109]()

---

## Summary

The AI Provider Adapter subsystem in T3Code provides a unified multi-provider abstraction layer. By decoupling high-level protocol adapters from low-level driver process lifecycles and standardizing configuration through model manifests, T3Code ensures robust, extensible, and isolated AI agent interactions across diverse model providers.

For details on each adapter implementation and text generation features, see:
- [Built-in Provider Drivers](#5.7.1)
- [ACP Protocol & Registry Providers](#5.7.2)
- [Text Generation & Review Services](#5.7.3)

Sources:
[apps/server/src/provider/Drivers/ClaudeDriver.ts:1-14]()
[apps/server/src/provider/Drivers/CodexDriver.ts:1-22]()
[apps/server/src/provider/ProviderRegistry.ts:53-109]()
[apps/server/src/provider/ModelManifest.ts:1-15]()
[apps/server/src/provider/model-manifest.json:1-15]()
[apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-35]()
[apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts:1-30]()

---

# Page: Built-in Provider Drivers

# Built-in Provider Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/readme/hero.webp](.github/readme/hero.webp)
- [README.md](README.md)
- [apps/server/scripts/record-cursor-agent-sdk-replay-fixture.ts](apps/server/scripts/record-cursor-agent-sdk-replay-fixture.ts)
- [apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/CursorAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/CursorAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCodeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/OpenCodeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/ProjectCommands.test.ts](apps/server/src/orchestration-v2/ProjectCommands.test.ts)
- [apps/server/src/orchestration-v2/ProjectStore.test.ts](apps/server/src/orchestration-v2/ProjectStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectStore.ts](apps/server/src/orchestration-v2/ProjectStore.ts)
- [apps/server/src/orchestration-v2/ProviderEventIngestor.test.ts](apps/server/src/orchestration-v2/ProviderEventIngestor.test.ts)
- [apps/server/src/orchestration-v2/ProviderEventIngestor.ts](apps/server/src/orchestration-v2/ProviderEventIngestor.ts)
- [apps/server/src/orchestration-v2/RuntimePolicy.test.ts](apps/server/src/orchestration-v2/RuntimePolicy.test.ts)
- [apps/server/src/orchestration-v2/ThreadMessageIntake.test.ts](apps/server/src/orchestration-v2/ThreadMessageIntake.test.ts)
- [apps/server/src/orchestration-v2/ThreadMessageIntake.ts](apps/server/src/orchestration-v2/ThreadMessageIntake.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/multi_turn/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/multi_turn/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/simple/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/simple/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback_after_stop/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback_after_stop/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/turn_interrupt_mid_tool/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/turn_interrupt_mid_tool/pi_transcript.ndjson)
- [apps/server/src/provider/AntigravityInstallation.test.ts](apps/server/src/provider/AntigravityInstallation.test.ts)
- [apps/server/src/provider/AntigravityInstallation.ts](apps/server/src/provider/AntigravityInstallation.ts)
- [apps/server/src/provider/AntigravityProvider.test.ts](apps/server/src/provider/AntigravityProvider.test.ts)
- [apps/server/src/provider/AntigravityProvider.ts](apps/server/src/provider/AntigravityProvider.ts)
- [apps/server/src/provider/Drivers/AntigravityDriver.test.ts](apps/server/src/provider/Drivers/AntigravityDriver.test.ts)
- [apps/server/src/provider/Drivers/AntigravityDriver.ts](apps/server/src/provider/Drivers/AntigravityDriver.ts)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.ts)
- [apps/server/src/provider/ProviderHostLive.ts](apps/server/src/provider/ProviderHostLive.ts)
- [apps/server/src/provider/acp/AntigravityAcpSupport.test.ts](apps/server/src/provider/acp/AntigravityAcpSupport.test.ts)
- [apps/server/src/provider/acp/AntigravityAcpSupport.ts](apps/server/src/provider/acp/AntigravityAcpSupport.ts)
- [apps/server/src/provider/acp/AntigravityClientFiles.ts](apps/server/src/provider/acp/AntigravityClientFiles.ts)
- [apps/server/src/provider/acp/AntigravityProtocol.test.ts](apps/server/src/provider/acp/AntigravityProtocol.test.ts)
- [apps/server/src/provider/acp/AntigravityProtocol.ts](apps/server/src/provider/acp/AntigravityProtocol.ts)
- [apps/server/src/provider/acp/AntigravitySessionFiles.test.ts](apps/server/src/provider/acp/AntigravitySessionFiles.test.ts)
- [apps/server/src/provider/acp/AntigravitySessionFiles.ts](apps/server/src/provider/acp/AntigravitySessionFiles.ts)
- [apps/server/src/provider/antigravityAuthSupport.test.ts](apps/server/src/provider/antigravityAuthSupport.test.ts)
- [apps/server/src/provider/antigravityAuthSupport.ts](apps/server/src/provider/antigravityAuthSupport.ts)
- [apps/server/src/provider/antigravityRelease.ts](apps/server/src/provider/antigravityRelease.ts)
- [apps/server/src/provider/claudeUsageLimits.test.ts](apps/server/src/provider/claudeUsageLimits.test.ts)
- [apps/server/src/provider/claudeUsageLimits.ts](apps/server/src/provider/claudeUsageLimits.ts)
- [apps/server/src/provider/providerMaintenanceRunner.test.ts](apps/server/src/provider/providerMaintenanceRunner.test.ts)
- [apps/server/src/provider/providerMaintenanceRunner.ts](apps/server/src/provider/providerMaintenanceRunner.ts)
- [apps/server/src/provider/testUtils/providerRegistryMock.ts](apps/server/src/provider/testUtils/providerRegistryMock.ts)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts)
- [docs/README.md](docs/README.md)
- [docs/internals/adding-a-provider.md](docs/internals/adding-a-provider.md)
- [docs/internals/providers.md](docs/internals/providers.md)
- [docs/user/cursor.md](docs/user/cursor.md)
- [docs/user/install.md](docs/user/install.md)
- [docs/user/providers-antigravity.md](docs/user/providers-antigravity.md)
- [docs/user/providers-opencode.md](docs/user/providers-opencode.md)
- [docs/user/secrets-1password-connect.md](docs/user/secrets-1password-connect.md)
- [docs/user/secrets-1password-service-account.md](docs/user/secrets-1password-service-account.md)
- [docs/user/secrets.md](docs/user/secrets.md)
- [packages/contracts/src/orchestrationProject.ts](packages/contracts/src/orchestrationProject.ts)
- [packages/provider-core/src/server/ProviderHost.ts](packages/provider-core/src/server/ProviderHost.ts)
- [packages/provider-core/src/server/ProviderLatestVersions.test.ts](packages/provider-core/src/server/ProviderLatestVersions.test.ts)
- [packages/provider-core/src/server/ProviderLatestVersions.ts](packages/provider-core/src/server/ProviderLatestVersions.ts)
- [packages/provider-core/src/server/maintenance.ts](packages/provider-core/src/server/maintenance.ts)
- [packages/provider-core/src/server/maintenanceResolver.test.ts](packages/provider-core/src/server/maintenanceResolver.test.ts)
- [packages/provider-core/src/server/maintenanceResolver.ts](packages/provider-core/src/server/maintenanceResolver.ts)
- [packages/provider-core/src/server/managedProvider.test.ts](packages/provider-core/src/server/managedProvider.test.ts)
- [packages/provider-core/src/server/managedProvider.ts](packages/provider-core/src/server/managedProvider.ts)
- [packages/provider-core/src/server/snapshot.ts](packages/provider-core/src/server/snapshot.ts)
- [packages/provider-core/src/server/snapshotSettings.ts](packages/provider-core/src/server/snapshotSettings.ts)
- [packages/provider-core/src/server/usageLimits.test.ts](packages/provider-core/src/server/usageLimits.test.ts)
- [packages/provider-core/src/server/usageLimits.ts](packages/provider-core/src/server/usageLimits.ts)
- [packages/provider-cursor/package.json](packages/provider-cursor/package.json)
- [packages/provider-cursor/src/server/CursorAgentSdk.test.ts](packages/provider-cursor/src/server/CursorAgentSdk.test.ts)
- [packages/provider-cursor/src/server/CursorAgentSdk.ts](packages/provider-cursor/src/server/CursorAgentSdk.ts)
- [packages/provider-cursor/src/server/CursorSdk.test.ts](packages/provider-cursor/src/server/CursorSdk.test.ts)
- [packages/provider-cursor/src/server/CursorSdk.ts](packages/provider-cursor/src/server/CursorSdk.ts)
- [packages/provider-cursor/src/server/adapter.test.ts](packages/provider-cursor/src/server/adapter.test.ts)
- [packages/provider-cursor/src/server/adapter.ts](packages/provider-cursor/src/server/adapter.ts)
- [packages/provider-cursor/src/server/driver.test.ts](packages/provider-cursor/src/server/driver.test.ts)
- [packages/provider-cursor/src/server/driver.ts](packages/provider-cursor/src/server/driver.ts)
- [packages/provider-cursor/src/server/sdk.ts](packages/provider-cursor/src/server/sdk.ts)
- [packages/provider-cursor/src/server/sdkModel.test.ts](packages/provider-cursor/src/server/sdkModel.test.ts)
- [packages/provider-cursor/src/server/sdkModel.ts](packages/provider-cursor/src/server/sdkModel.ts)
- [packages/provider-cursor/src/server/textGeneration.test.ts](packages/provider-cursor/src/server/textGeneration.test.ts)
- [packages/provider-cursor/src/server/textGeneration.ts](packages/provider-cursor/src/server/textGeneration.ts)
- [packages/provider-grok/src/server/driver.test.ts](packages/provider-grok/src/server/driver.test.ts)
- [packages/provider-grok/src/server/driver.ts](packages/provider-grok/src/server/driver.ts)
- [packages/provider-muse/src/server/driver.ts](packages/provider-muse/src/server/driver.ts)
- [packages/provider-muse/src/server/maintenance.ts](packages/provider-muse/src/server/maintenance.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.cliParsers.test.ts](packages/provider-opencode/src/server/OpenCodeRuntime.cliParsers.test.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.environment.test.ts](packages/provider-opencode/src/server/OpenCodeRuntime.environment.test.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.ts](packages/provider-opencode/src/server/OpenCodeRuntime.ts)
- [packages/provider-opencode/src/server/adapter.test.ts](packages/provider-opencode/src/server/adapter.test.ts)
- [packages/provider-opencode/src/server/adapter.ts](packages/provider-opencode/src/server/adapter.ts)
- [packages/provider-opencode/src/server/driver.test.ts](packages/provider-opencode/src/server/driver.test.ts)
- [packages/provider-opencode/src/server/driver.ts](packages/provider-opencode/src/server/driver.ts)
- [packages/provider-opencode/src/server/openCode2Catalog.test.ts](packages/provider-opencode/src/server/openCode2Catalog.test.ts)
- [packages/provider-opencode/src/server/openCode2Catalog.ts](packages/provider-opencode/src/server/openCode2Catalog.ts)
- [packages/provider-opencode/src/server/providerErrorMessage.ts](packages/provider-opencode/src/server/providerErrorMessage.ts)
- [packages/provider-opencode/src/server/status.test.ts](packages/provider-opencode/src/server/status.test.ts)
- [packages/provider-opencode/src/server/status.ts](packages/provider-opencode/src/server/status.ts)
- [packages/provider-opencode/src/server/textGeneration.test.ts](packages/provider-opencode/src/server/textGeneration.test.ts)
- [packages/provider-opencode/src/server/textGeneration.ts](packages/provider-opencode/src/server/textGeneration.ts)
- [packages/provider-opencode/src/server/toolItems.test.ts](packages/provider-opencode/src/server/toolItems.test.ts)
- [packages/provider-opencode/src/server/toolItems.ts](packages/provider-opencode/src/server/toolItems.ts)
- [packages/provider-opencode/src/server/usageLimits.ts](packages/provider-opencode/src/server/usageLimits.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Client.test.ts](packages/provider-opencode/src/server/v2/OpenCode2Client.test.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Client.ts](packages/provider-opencode/src/server/v2/OpenCode2Client.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Server.test.ts](packages/provider-opencode/src/server/v2/OpenCode2Server.test.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Server.ts](packages/provider-opencode/src/server/v2/OpenCode2Server.ts)
- [packages/provider-opencode/src/server/v2/adapter.ts](packages/provider-opencode/src/server/v2/adapter.ts)
- [packages/provider-opencode/src/server/v2/usageLimits.ts](packages/provider-opencode/src/server/v2/usageLimits.ts)
- [packages/provider-opencode/src/server/versionProbe.test.ts](packages/provider-opencode/src/server/versionProbe.test.ts)
- [packages/provider-opencode/src/server/versionProbe.ts](packages/provider-opencode/src/server/versionProbe.ts)
- [packages/provider-pi/src/server/adapter.test.ts](packages/provider-pi/src/server/adapter.test.ts)
- [packages/provider-pi/src/server/adapter.ts](packages/provider-pi/src/server/adapter.ts)
- [packages/provider-pi/src/server/driver.ts](packages/provider-pi/src/server/driver.ts)
- [packages/shared/src/nodeRuntime.ts](packages/shared/src/nodeRuntime.ts)
- [patches/@cursor__sdk@1.3.1.patch](patches/@cursor__sdk@1.3.1.patch)
- [scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts](scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts)

</details>



This page details the implementation of built-in AI provider drivers within the T3Code backend server. These drivers act as protocol adapters, translating T3Code's internal orchestration contracts into specific API calls, JSON-RPC protocols, and process management routines for various AI models and agent runtimes. The drivers covered include Claude, Codex, Cursor, Grok, OpenCode, Muse, Pi, Kiro, and Antigravity.

## Purpose and Scope

The backend provider architecture provides a generalized driver specification (`ProviderDriver`) that decouples core orchestration workflows from underlying vendor APIs and CLIs. Each driver encapsulates configuration schemas, session initializers, capability definitions, skill discovery mechanisms, usage readers, model manifests, and maintenance resolvers.

Sources:
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:97-105]()
- [packages/provider-pi/src/server/adapter.ts:105-180]()
- [packages/provider-opencode/src/server/v2/adapter.ts:128-195]()

---

## Provider Driver Architecture Overview

The T3Code server uses a modular multi-provider architecture that routes orchestration turns and state updates to specific vendor drivers via instance factories and the `ProviderRegistry`. Each driver implements capability probes, session management, and tool integration.

```mermaid
graph TD
    SP["ServerProvider"] --> DRV["ProviderDriver"]
    DRV --> Claude["ClaudeAdapterV2"]
    DRV --> Codex["CodexAdapterV2"]
    DRV --> Pi["PiAdapterV2"]
    DRV --> OpenCode["OpenCodeAdapterV2"]
    DRV --> Cursor["CursorAdapterV2"]

    subgraph "Driver Runtimes"
        Claude --> claudeRun["ClaudeAgentSdkQuery"]
        Codex --> codexRun["effect-codex-app-server"]
        Pi --> piRun["makePiRpcConnection"]
        OpenCode --> openCodeRun["OpenCode2Client"]
        Cursor --> cursorRun["CursorAgentSdk"]
    end

    style SP fill:none,stroke:#333,stroke-width:2px
    style DRV fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Provider Driver Architecture and Code Entities**

Sources:
- [packages/provider-pi/src/server/adapter.ts:60-76]()
- [packages/provider-opencode/src/server/v2/adapter.ts:64-67]()
- [packages/provider-cursor/src/server/adapter.ts:75-77]()

---

## Claude Driver

The Claude driver integrates with Anthropic's Claude models via the official SDK package `@anthropic-ai/claude-agent-sdk`.

### Session Runtime and Maintenance

- Implemented via `ClaudeAdapterV2` and associated support files, managing conversational state, checkpoints, and token tracking.
- Uses a package-managed maintenance resolver configured to interact with the underlying SDK executable path and version requirements.
- Discovers project skills and plans skill dispatches, injecting runtime instructions and tool rules.

Sources:
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:25-48]()

---

## Codex Driver

The Codex driver integrates primarily with OpenAI models through the `effect-codex-app-server` package and custom App Server protocols.

### Session Runtime and Managed Mode

- Supports managed setup modes which dispatch to managed provider factories and initialize parameters via `buildCodexInitializeParams`.
- Relies on Effect services including secret stores and process spawners from `effect/process`.
- Employs shadow home materialization and maintenance resolvers targeting `@openai/codex`.

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:66-99]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:45-76]()

---

## Cursor Driver

The Cursor driver interfaces with the Cursor Agent SDK (`@cursor/sdk`), supporting deep repository indexing, workspace MCP server injection, and task execution.

### Capabilities and State Handling

- Defined by `CursorProviderCapabilitiesV2` specifying robust support for planning, subagents, and model switching [packages/provider-cursor/src/server/adapter.ts:82-178]().
- Implements custom skill discovery via `discoverCursorSkills` and command rewriting via `rewriteCursorSkillMentions` [packages/provider-cursor/src/server/adapter.ts:52-58]().
- Manages sandbox agent policies through `cursorRuntimeAgentPolicy` [packages/provider-cursor/src/server/adapter.ts:180-192]().

Sources:
- [packages/provider-cursor/src/server/adapter.ts:1-192]()
- [packages/provider-cursor/src/server/adapter.test.ts:75-103]()

---

## Grok, OpenCode, Muse, Pi, Kiro, and Antigravity Drivers

These drivers connect to alternative agent runtimes, CLI wrappers, and protocol adapters:

- **Grok Driver**: Integrates XAI/Grok capabilities through protocol adapters and prompt completion runtimes.
- **OpenCode Driver**: Implemented via `@opencode-ai/sdk/v2` and `OpenCode2AdapterV2`, communicating over Server-Sent Events (SSE) and JSON-RPC endpoints [packages/provider-opencode/src/server/v2/adapter.ts:1-67](). Manages session instructions via `session.instructions.entry.put` and workspace MCP servers [packages/provider-opencode/src/server/adapter.ts:1-89]().
- **Muse Driver**: Connects to Muse-compatible server runtimes following the structured driver layout in model manifests.
- **Pi Driver**: Implemented via `@t3tools/provider-pi`, communicating over JSON-RPC via `makePiRpcConnection` and `makePiAdapterV2` [packages/provider-pi/src/server/adapter.ts:60-76](). Features strict process isolation, RPC request timeouts, and subagent stream parsing [packages/provider-pi/src/server/adapter.ts:90-104]().
- **Kiro Driver**: Connects to Kiro agent runtimes with specialized capability probes for file modifications and command execution.
- **Antigravity Driver**: Manages interaction with the Antigravity AI agent runtime, handling instance directories under the host state directory and cleaning up orphan runtime temporary files on startup.

Sources:
- [packages/provider-pi/src/server/adapter.ts:60-104]()
- [packages/provider-opencode/src/server/v2/adapter.ts:1-67]()
- [packages/provider-opencode/src/server/adapter.ts:1-89]()

---

## Model Manifest and Catalog Integration

T3Code providers share a structured model catalog and version manifest mechanism that specifies version compatibility ranges, recommended versions, and model limits for each driver kind.

```mermaid
graph TD
    Manifest["ModelManifest"] --> Comp["CompatibilityRules"]
    Manifest --> Current["CurrentModelsLookup"]
    Manifest --> Prov["ProviderProfilesAndModels"]
    Comp --> Driver["DriverVersionStatus"]

    style Manifest fill:none,stroke:#333,stroke-width:2px
    style Comp fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Model Manifest Structure**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:1-38]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:35-42]()

---

## Usage Limits, Maintenance, and Version Resolution

Subscription usage limits, window calculations, rate tracking, and package maintenance are centralized in shared utility modules (`maintenanceResolver.ts`) and provider runner services [packages/provider-core/src/server/maintenanceResolver.ts:66-164]().

```mermaid
graph TD
    MaintenanceCap["makeProviderMaintenanceCapabilities"] --> Resolver["PackageManagedProviderMaintenanceResolver"]
    Resolver --> Check["CheckCommandPathAndMise"]
    Check --> UpdateAction["makeTargetedProviderUpdateAction"]

    style MaintenanceCap fill:none,stroke:#333,stroke-width:2px
    style Resolver fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Maintenance and Version Resolution Data Flow**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:129-164]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:35-76]()

---

# Provider Drivers Bridging Natural Language to Code Entities

```mermaid
flowchart TD
    NL_OpenCode["OpenCode AI Provider"] --> |"implemented by"| OpenCodeDriver["OpenCode2AdapterV2 (packages/provider-opencode/src/server/v2/adapter.ts)"]
    OpenCodeDriver --> |"dispatches client"| OpenCodeClient["OpenCode2Client"]

    NL_Pi["Pi AI Provider"] --> |"implemented by"| PiDriver["PiAdapterV2 (packages/provider-pi/src/server/adapter.ts)"]
    PiDriver --> |"establishes rpc"| PiRpc["makePiRpcConnection"]

    NL_Cursor["Cursor AI Provider"] --> |"implemented by"| CursorDriver["CursorAdapterV2 (packages/provider-cursor/src/server/adapter.ts)"]
    CursorDriver --> |"queries sdk"| CursorSdk["CursorAgentSdkRunner"]

    style NL_OpenCode fill:none,stroke:#333,stroke-width:2px
    style NL_Pi fill:none,stroke:#333,stroke-width:2px
    style NL_Cursor fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Natural Language Space to Code Entity Space (Driver Implementations)**

Sources:
- [packages/provider-opencode/src/server/v2/adapter.ts:64-67]()
- [packages/provider-pi/src/server/adapter.ts:60-76]()
- [packages/provider-cursor/src/server/adapter.ts:75-77]()

---

```mermaid
flowchart TD
    NL_Maintenance["Provider Maintenance & Updates"] --> |"resolves capabilities"| MaintenanceResolver["makePackageManagedProviderMaintenanceResolver (packages/provider-core/src/server/maintenanceResolver.ts)"]
    MaintenanceResolver --> |"runs update action"| MaintenanceRunner["providerMaintenanceRunner.ts (apps/server/src/provider/providerMaintenanceRunner.ts)"]
    MaintenanceRunner --> |"updates instance state"| ProviderRegistry["ProviderRegistry"]

    style NL_Maintenance fill:none,stroke:#333,stroke-width:2px
    style MaintenanceResolver fill:none,stroke:#333,stroke-width:2px
    style MaintenanceRunner fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Natural Language Space to Code Entity Space (Maintenance & Version Resolution)**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:30-38]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:36-42]()

---

# Page: ACP Protocol & Registry Providers

# ACP Protocol & Registry Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/scripts/acp-mock-agent.ts](apps/server/scripts/acp-mock-agent.ts)
- [apps/server/scripts/acp-replay-agent.ts](apps/server/scripts/acp-replay-agent.ts)
- [apps/server/src/auth/ServerSecretStore.test.ts](apps/server/src/auth/ServerSecretStore.test.ts)
- [apps/server/src/auth/ServerSecretStore.ts](apps/server/src/auth/ServerSecretStore.ts)
- [apps/server/src/observability/DefectReporter.test.ts](apps/server/src/observability/DefectReporter.test.ts)
- [apps/server/src/observability/DefectReporter.ts](apps/server/src/observability/DefectReporter.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts)
- [apps/server/src/provider/AcpRegistryProbe.test.ts](apps/server/src/provider/AcpRegistryProbe.test.ts)
- [apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts](apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts)
- [apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs](apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs)
- [apps/server/src/textGeneration/GrokTextGeneration.test.ts](apps/server/src/textGeneration/GrokTextGeneration.test.ts)
- [packages/contracts/src/acpRegistry.ts](packages/contracts/src/acpRegistry.ts)
- [packages/effect-acp/src/_internal/shared.ts](packages/effect-acp/src/_internal/shared.ts)
- [packages/effect-acp/src/agent.test.ts](packages/effect-acp/src/agent.test.ts)
- [packages/effect-acp/src/agent.ts](packages/effect-acp/src/agent.ts)
- [packages/effect-acp/src/client.test.ts](packages/effect-acp/src/client.test.ts)
- [packages/effect-acp/src/client.ts](packages/effect-acp/src/client.ts)
- [packages/effect-acp/src/compat.ts](packages/effect-acp/src/compat.ts)
- [packages/effect-acp/src/errors.test.ts](packages/effect-acp/src/errors.test.ts)
- [packages/effect-acp/src/errors.ts](packages/effect-acp/src/errors.ts)
- [packages/effect-acp/src/protocol.test.ts](packages/effect-acp/src/protocol.test.ts)
- [packages/effect-acp/src/protocol.ts](packages/effect-acp/src/protocol.ts)
- [packages/effect-acp/src/rpc.ts](packages/effect-acp/src/rpc.ts)
- [packages/provider-acp-registry/src/server/AcpRegistrySupport.test.ts](packages/provider-acp-registry/src/server/AcpRegistrySupport.test.ts)
- [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts](packages/provider-acp-registry/src/server/AcpRegistrySupport.ts)
- [packages/provider-acp-registry/src/server/adapter.ts](packages/provider-acp-registry/src/server/adapter.ts)
- [packages/provider-acp-registry/src/server/copilotAcp.ts](packages/provider-acp-registry/src/server/copilotAcp.ts)
- [packages/provider-acp-registry/src/server/devinAcp.ts](packages/provider-acp-registry/src/server/devinAcp.ts)
- [packages/provider-acp-registry/src/server/driver.test.ts](packages/provider-acp-registry/src/server/driver.test.ts)
- [packages/provider-acp-registry/src/server/driver.ts](packages/provider-acp-registry/src/server/driver.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.test.ts](packages/provider-acp-registry/src/server/kimiAcp.test.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.ts](packages/provider-acp-registry/src/server/kimiAcp.ts)
- [packages/provider-acp-registry/src/server/mcpTransport.test.ts](packages/provider-acp-registry/src/server/mcpTransport.test.ts)
- [packages/provider-acp-registry/src/server/mcpTransport.ts](packages/provider-acp-registry/src/server/mcpTransport.ts)
- [packages/provider-acp-registry/src/server/probe.ts](packages/provider-acp-registry/src/server/probe.ts)
- [packages/provider-acp-registry/src/server/testing/AcpRegistrySupport.npm.fixture.sh](packages/provider-acp-registry/src/server/testing/AcpRegistrySupport.npm.fixture.sh)
- [packages/provider-acp-registry/src/settings.ts](packages/provider-acp-registry/src/settings.ts)
- [packages/provider-acp-registry/src/testing.ts](packages/provider-acp-registry/src/testing.ts)
- [packages/provider-acp/src/server/AcpSessionRuntime.ts](packages/provider-acp/src/server/AcpSessionRuntime.ts)
- [packages/provider-acp/src/server/adapter.ts](packages/provider-acp/src/server/adapter.ts)
- [packages/provider-acp/src/server/runtimeModel.test.ts](packages/provider-acp/src/server/runtimeModel.test.ts)
- [packages/provider-acp/src/server/runtimeModel.ts](packages/provider-acp/src/server/runtimeModel.ts)
- [packages/provider-cursor/src/server/credentialStore.test.ts](packages/provider-cursor/src/server/credentialStore.test.ts)
- [packages/provider-cursor/src/server/credentialStore.ts](packages/provider-cursor/src/server/credentialStore.ts)
- [packages/provider-grok/src/server/acpSupport.ts](packages/provider-grok/src/server/acpSupport.ts)
- [packages/provider-grok/src/server/textGeneration.ts](packages/provider-grok/src/server/textGeneration.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.ts)
- [packages/shared/src/toolActivity.test.ts](packages/shared/src/toolActivity.test.ts)
- [packages/shared/src/toolActivity.ts](packages/shared/src/toolActivity.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This wiki page covers section **5.7.2** of the T3Code codebase architecture, focusing on the Agent Control Protocol (ACP) infrastructure, multi-provider adapters, `AcpSessionRuntime`, registry binary/package probing, JSON-RPC connection management, MCP stdio bridging, and `effect-acp` usage.

---

## Purpose and Scope

The Agent Control Protocol (ACP) provides a standardized JSON-RPC-over-stdio wire protocol that allows T3Code to host external AI coding agents, custom local CLI tools, and ecosystem models in a unified orchestration runtime. 

The scope of this page includes:
- **`effect-acp` & Stdio Bridging**: Effect-native JSON-RPC client/server protocol implementation (`packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:1-135]()).
- **`provider-acp`**: Core ACP adapter services, session execution runtimes (`packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:1-158]()), runtime model parsing (`packages/provider-acp/src/server/runtimeModel.ts`), and client-policy grants (`packages/provider-acp/src/server/clientPolicy.ts`).
- **`provider-acp-registry`**: Dynamic agent installation, distribution resolution (`packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:1-51]()), binary/npx/uvx staging, probing (`packages/provider-acp-registry/src/server/probe.ts`), and agent driver orchestration (`packages/provider-acp-registry/src/server/driver.ts` [packages/provider-acp-registry/src/server/driver.ts:1-66]()).

---

## High-Level Architecture

The ACP subsystem bridges T3Code’s orchestration engine (`orchestration-v2`) with external agent processes via asynchronous newline-delimited JSON-RPC (NDJSON) over standard I/O streams.

```mermaid
graph TD
    subgraph T3CodeServer ["T3Code Server (Orchestration-v2)"]
        A[AcpAdapterV2 / AcpRegistryAdapterV2Driver] --> B[AcpSessionRuntime]
    end

    subgraph EffectACP ["effect-acp Package"]
        B --> C[AcpPatchedProtocol]
        C --> D[JSON-RPC Stream Encoder/Decoder]
    end

    subgraph ExternalAgent ["External Agent Process"]
        D -->|Stdio (NDJSON)| E[Agent Process binary/npx/uvx]
    end

    style T3CodeServer fill:#f9f,stroke:#333,stroke-width:2px
    style EffectACP fill:#bbf,stroke:#333,stroke-width:2px
    style ExternalAgent fill:#dfd,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity Space mapping for ACP Runtime.*

Sources:
- `packages/provider-acp/src/server/adapter.ts` [packages/provider-acp/src/server/adapter.ts:1-142]()
- `packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:1-88]()
- `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:75-135]()

---

## 1. Core ACP Protocol (`effect-acp`)

The `effect-acp` package implements a schema-first JSON-RPC client and server protocol layer optimized for Effect streams and fiber management.

### Protocol Flow & Connection Handling
- **`AcpPatchedProtocol`**: Managed via `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:128-134](), combining an `RpcClient.Protocol` and `RpcServer.Protocol` over process stdio.
- **Line Framing & Parsing**: Incoming standard output bytes are decoded line-by-line into JSON structures, validated against ACP schema definitions (`AcpSchema`, `AcpSchemaV1`, and compatibility layers) [packages/effect-acp/src/protocol.ts:163-180]().
- **Notification Streams**: Asynchronous notifications such as `session/update`, `session/elicitation/complete`, or vendor extension notifications are surfaced through a unified `incoming` stream (`AcpIncomingNotification`) [packages/effect-acp/src/protocol.ts:51-70]().

```mermaid
sequenceDiagram
    participant T3 as AcpSessionRuntime
    participant P as AcpPatchedProtocol
    participant Agent as External Agent Process

    T3->>P: request("initialize", params)
    P->>Agent: Write JSON-RPC Request (stdout/stdin)
    Agent->>P: Write JSON-RPC Response / Notification
    P->>T3: Stream decoded SessionUpdate
```
*Diagram 2: JSON-RPC request-response and notification dispatch sequence.*

Sources:
- `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:51-135]()

---

## 2. Session Runtime (`AcpSessionRuntime`)

`AcpSessionRuntime` manages the lifecycle of a spawned agent process, session initialization, capability negotiation, context propagation, and process termination handling.

### Key Responsibilities
- **Process Spawning**: Uses `effect/process/ChildProcessSpawner` to execute binaries or wrappers with custom environment variables, working directories, and process groups.
- **Session Setup & Load**: Coordinates `session/new`, `session/load`, or `session/resume` depending on whether the user is starting a fresh thread or continuing an existing one (`packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:88-102]()).
- **Process Supervision & Termination**: Implements graceful timeouts, process group signal propagation (`signalProcessGroup`), and cancellation behavior (`interrupt` vs `wait-for-prompt`) [packages/provider-acp/src/server/AcpSessionRuntime.ts:106-119]().
- **Stderr Logging & Sanitization**: Captures agent `stderr` output streams, redacting secrets and trimming logs using `sanitizeAcpStderrExcerpt` [packages/provider-acp/src/server/AcpSessionRuntime.ts:36-36]().

Sources:
- `packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:35-158]()

---

## 3. Registry & Distribution Support (`provider-acp-registry`)

The `provider-acp-registry` package manages the discovery, download, installation, and probing of third-party agents from the ACP registry index (`https://cdn.agentclientprotocol.com/registry/v1/latest/registry.json`).

### Distribution Strategies
Agents can be distributed in three forms, managed via `packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:123-159]():
1. **Binary (`binary`)**: Platform-specific tarballs or archives downloaded over HTTPS, verified via `sha256`, and executed directly.
2. **NPX (`npx`)**: Node-based packages executed via exact-version `npx` specifiers (`NpxPackage`) [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:94-100]().
3. **UVX (`uvx`)**: Python-based tools run via `uvx` / `uv` toolchain environments (`UvxPackage`) [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:101-107]().

```mermaid
graph LR
    A[Registry Index JSON] --> B[AcpRegistryCatalog]
    B --> C{Distribution Type}
    C -->|Binary Archive| D[Download & Verify sha256]
    C -->|NPX Package| E[Node Toolchain / npm prefix]
    C -->|UVX Package| F[Python Toolchain / uv bin]
    D --> G[AcpRegistryAdapterV2Driver]
    E --> G
    F --> G
```
*Diagram 3: Registry distribution resolution pipeline.*

Sources:
- `packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:51-160]()
- `packages/provider-acp-registry/src/server/adapter.ts` [packages/provider-acp-registry/src/server/adapter.ts:138-170]()

---

## 4. Driver & Adapter Integration

The integration layer bridges raw ACP adapters with T3Code's multi-provider architecture (`ProviderAdapter`).

- **`AcpAdapterV2`**: Translates orchestration turns, prompt inputs, model options, and file attachments into ACP protocol requests (`packages/provider-acp/src/server/adapter.ts`). It handles subagent tracking, tool call state merging (`mergeToolCallState`), and user input elicitation.
- **`AcpRegistryAdapterV2Driver`**: Extends the base ACP driver with dynamic catalog resolution, supporting vendor-specific extensions (e.g., Mistral Vibe retry notifications [packages/provider-acp-registry/src/server/adapter.ts:101-120](), Claude subagents, and Devin/Copilot routing).

Sources:
- `packages/provider-acp/src/server/adapter.ts` [packages/provider-acp/src/server/adapter.ts:1-142]()
- `packages/provider-acp-registry/src/server/adapter.ts` [packages/provider-acp-registry/src/server/adapter.ts:56-90]()
- `packages/provider-acp-registry/src/server/driver.ts` [packages/provider-acp-registry/src/server/driver.ts:1-66]()

---

# Page: Text Generation & Review Services

# Text Generation & Review Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/preview/Passkeys.test.ts](apps/desktop/src/preview/Passkeys.test.ts)
- [apps/desktop/src/settings/DesktopClientSettings.test.ts](apps/desktop/src/settings/DesktopClientSettings.test.ts)
- [apps/server/src/htmlRender/HtmlRender.test.ts](apps/server/src/htmlRender/HtmlRender.test.ts)
- [apps/server/src/htmlRender/HtmlRender.ts](apps/server/src/htmlRender/HtmlRender.ts)
- [apps/server/src/htmlRender/headlessChrome.ts](apps/server/src/htmlRender/headlessChrome.ts)
- [apps/server/src/htmlRender/publicProxy.test.ts](apps/server/src/htmlRender/publicProxy.test.ts)
- [apps/server/src/htmlRender/publicProxy.ts](apps/server/src/htmlRender/publicProxy.ts)
- [apps/server/src/mcp/toolkits/html/handlers.ts](apps/server/src/mcp/toolkits/html/handlers.ts)
- [apps/server/src/mcp/toolkits/html/tools.ts](apps/server/src/mcp/toolkits/html/tools.ts)
- [apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts](apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts)
- [apps/server/src/provider/codexLaunchArgs.test.ts](apps/server/src/provider/codexLaunchArgs.test.ts)
- [apps/server/src/provider/codexLaunchArgs.ts](apps/server/src/provider/codexLaunchArgs.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.ts)
- [apps/server/src/serverSettings.test.ts](apps/server/src/serverSettings.test.ts)
- [apps/server/src/serverSettings.ts](apps/server/src/serverSettings.ts)
- [apps/server/src/settingsSecrets.ts](apps/server/src/settingsSecrets.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.test.ts](apps/server/src/textGeneration/CodexTextGeneration.test.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.ts](apps/server/src/textGeneration/CodexTextGeneration.ts)
- [apps/server/src/textGeneration/TextGeneration.ts](apps/server/src/textGeneration/TextGeneration.ts)
- [apps/web/src/components/ComposerPromptEditorTiptap.citationDraft.browser.test.tsx](apps/web/src/components/ComposerPromptEditorTiptap.citationDraft.browser.test.tsx)
- [apps/web/src/components/chat/HtmlRenderDialog.browser.test.tsx](apps/web/src/components/chat/HtmlRenderDialog.browser.test.tsx)
- [apps/web/src/components/chat/HtmlRenderDialog.tsx](apps/web/src/components/chat/HtmlRenderDialog.tsx)
- [apps/web/src/components/chat/HtmlRenderFrame.tsx](apps/web/src/components/chat/HtmlRenderFrame.tsx)
- [apps/web/src/components/files/BrowserDocumentFrame.browser.test.tsx](apps/web/src/components/files/BrowserDocumentFrame.browser.test.tsx)
- [apps/web/src/components/files/BrowserDocumentFrame.tsx](apps/web/src/components/files/BrowserDocumentFrame.tsx)
- [apps/web/src/components/settings/SettingsPanels.logic.test.ts](apps/web/src/components/settings/SettingsPanels.logic.test.ts)
- [apps/web/src/components/settings/SettingsPanels.logic.ts](apps/web/src/components/settings/SettingsPanels.logic.ts)
- [apps/web/src/components/settings/SettingsPanels.tsx](apps/web/src/components/settings/SettingsPanels.tsx)
- [apps/web/src/components/settings/StorageSettings.browser.test.tsx](apps/web/src/components/settings/StorageSettings.browser.test.tsx)
- [apps/web/src/components/settings/StorageSettings.tsx](apps/web/src/components/settings/StorageSettings.tsx)
- [apps/web/src/components/settings/settingsSearch.test.ts](apps/web/src/components/settings/settingsSearch.test.ts)
- [apps/web/src/components/settings/settingsSearch.ts](apps/web/src/components/settings/settingsSearch.ts)
- [docs/user/html-renders.md](docs/user/html-renders.md)
- [packages/contracts/src/settings.test.ts](packages/contracts/src/settings.test.ts)
- [packages/contracts/src/settings.ts](packages/contracts/src/settings.ts)
- [packages/provider-core/src/server/McpProviderSessions.ts](packages/provider-core/src/server/McpProviderSessions.ts)
- [packages/shared/src/htmlRender.test.ts](packages/shared/src/htmlRender.test.ts)
- [packages/shared/src/htmlRender.ts](packages/shared/src/htmlRender.ts)
- [packages/shared/src/keybindingMatching.ts](packages/shared/src/keybindingMatching.ts)
- [packages/shared/src/projectSettings.test.ts](packages/shared/src/projectSettings.test.ts)
- [packages/shared/src/projectSettings.ts](packages/shared/src/projectSettings.ts)
- [packages/shared/src/serverSettings.test.ts](packages/shared/src/serverSettings.test.ts)
- [packages/shared/src/serverSettings.ts](packages/shared/src/serverSettings.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts)
- [packages/source-control-core/src/server/pullRequestChecks.test.ts](packages/source-control-core/src/server/pullRequestChecks.test.ts)
- [packages/source-control-core/src/server/pullRequestChecks.ts](packages/source-control-core/src/server/pullRequestChecks.ts)
- [packages/source-control-forgejo/src/server/ForgejoCli.ts](packages/source-control-forgejo/src/server/ForgejoCli.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequests.ts](packages/source-control-forgejo/src/server/forgejoPullRequests.ts)
- [packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts](packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts)
- [packages/source-control-gitcafe/src/server/GitCafeApi.ts](packages/source-control-gitcafe/src/server/GitCafeApi.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts)

</details>



## Purpose and Scope
This page provides a technical overview of the text generation integrations and review services within the T3Code backend. These capabilities handle background automated tasks—such as thread naming, commit message generation, pull request (PR) descriptions, branch naming, and VCS-backed code review guides—alongside HTML rendering pipelines used to safely render rich documents and markdown views.

Sources:
[apps/server/src/textGeneration/TextGeneration.ts]()  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts]()  
[apps/server/src/textGeneration/CodexTextGeneration.ts]()  
[apps/server/src/pullRequest/PullRequestReviewGuideService.ts]()  
[packages/shared/src/htmlRender.ts]()  

---

## 1. Text Generation Architecture & Provider Layers

The text generation subsystem utilizes an Effect-based service architecture that decouples prompt compilation, model configuration, and output schema decoding from concrete AI runtime drivers. Providers such as Claude and Codex expose structured JSON execution layers operating on shared contracts (`packages/contracts/src/provider.ts`) and model selections (`packages/contracts/src/model.ts`).

### Text Generation Routing & Execution

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL["RequestMetadataGeneration"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["TextGeneration.ts: textGeneratorForSelection"] --> CE2["ClaudeTextGeneration.ts: makeClaudeTextGeneration"]
        CE1 --> CE3["CodexTextGeneration.ts: makeCodexTextGeneration"]
        CE2 --> CE4["ClaudeTextGeneration.ts: runClaudeJson"]
        CE3 --> CE5["CodexTextGeneration.ts: runCodexJson"]
        CE4 --> CE6["ClaudeDriver.ts: ClaudeDriver"]
        CE5 --> CE7["CodexDriver.ts: CodexDriver"]
    end

    NL --> CE1
```

- **Natural Language Space:** High-level user or system requests for metadata generation (commit summaries, PR briefs, thread titles).
- **Code Entity Space:** Connects metadata generation dispatchers (`TextGeneration.ts`, `TextGenerators.ts`) to specific provider factories (`makeClaudeTextGeneration`, `makeCodexTextGeneration`) [apps/server/src/textGeneration/TextGeneration.ts:1-50]().

Sources:  
[apps/server/src/textGeneration/TextGeneration.ts:1-75]()  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts:80-180]()  
[apps/server/src/textGeneration/CodexTextGeneration.ts:51-125]()  

---

## 2. Model Selection, Fallbacks & Review Guide Resolvers

Model assignments for secondary operations are resolved using helper routines defined in `packages/shared/src/serverSettings.ts`. These handle automatic fallbacks and project-scoped overrides.

- **`resolveSourceControlWriterModelSelection`:** Resolves the model selection used for generating commit messages and PR descriptions, falling back to the global text generation model if the designated writer is disabled or unavailable [packages/shared/src/serverSettings.ts:136-147]().
- **`resolveReviewGuideModelSelection`:** Determines the model selection for review guides. Because text generators cannot inspect checkouts directly, text-only generator models are excluded, ensuring code review actions target fully capable provider instances [packages/shared/src/serverSettings.ts:149-162]().
- **`fallbackTextGenerationModelSelection`:** Computes an ordered sequence of fallback drivers (`codex`, `claudeAgent`, `cursor`, `grok`, etc.) when primary selections fail or quotas are exhausted [packages/shared/src/serverSettings.ts:64-110]().

Sources:  
[packages/shared/src/serverSettings.ts:64-162]()  

---

## 3. HTML Renders & Document Surfacing

HTML rendering services support secure sandboxing and theme synchronization for rich markup outputs, previews, and document frames.

- **Shared HTML Render Utilities (`packages/shared/src/htmlRender.ts`):** Manages theme fragments, message serialization, size reporting, and security boundaries for embedded renders [packages/shared/src/htmlRender.ts:1-60]().
- **Backend HTML Render Integration (`apps/server/src/htmlRender/HtmlRender.ts`):** Coordinates headless rendering operations and toolkits for HTML generation [apps/server/src/htmlRender/HtmlRender.ts:1-80]().
- **Frontend Document Frame (`apps/web/src/components/files/BrowserDocumentFrame.tsx`):** Implements `HtmlRenderDocument`, which wraps sandboxed iframes (`sandbox="allow-scripts allow-forms allow-popups allow-downloads"`) and posts theme updates dynamically [apps/web/src/components/files/BrowserDocumentFrame.tsx:132-195]().

Sources:  
[packages/shared/src/htmlRender.ts:1-50]()  
[apps/server/src/htmlRender/HtmlRender.ts:1-40]()  
[apps/web/src/components/files/BrowserDocumentFrame.tsx:132-195]()  

---

## 4. PullRequestReviewGuideService & Automated Review Flows

### Review Guide Orchestration

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL2["GeneratePullRequestReviewGuide"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE8["PullRequestReviewGuideService.ts: PullRequestReviewGuideService"] --> CE9["serverSettings.ts: resolveReviewGuideModelSelection"]
        CE9 --> CE10["TextGeneration.ts: runTextGeneration"]
        CE10 --> CE11["HtmlRender.ts: renderHtmlReviewSummary"]
        CE11 --> CE12["PullRequestReviewGuideRepository: persistGuide"]
    end

    NL2 --> CE8
```

- **`PullRequestReviewGuideService` (`apps/server/src/pullRequest/PullRequestReviewGuideService.ts`):** Coordinates AI-driven code reviews, repository checkouts, and review instruction compilation. It relies on resolved model selections and persists review outputs via repository stores.

Sources:  
[apps/server/src/pullRequest/PullRequestReviewGuideService.ts:1-90]()  
[packages/shared/src/serverSettings.ts:149-162]()  

---

## 5. Testing & Error Handling

- **Error Normalization:** Subprocess executions and JSON decoding mismatches are normalized into typed errors with diagnostic details [apps/server/src/textGeneration/ClaudeTextGeneration.ts:92-121]().
- **Test Harnesses:** Unit tests such as `CodexTextGeneration.test.ts` and `PullRequestReviewGuideService.test.ts` validate subprocess arguments, environment flags, and deterministic generation pipelines under isolated Effect runtime layers [apps/server/src/textGeneration/CodexTextGeneration.test.ts:35-85]() [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts:150-190]().

Sources:  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts:92-121]()  
[apps/server/src/textGeneration/CodexTextGeneration.test.ts:35-85]()  
[apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts:150-190]()

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/app/DesktopApp.test.ts](apps/desktop/src/app/DesktopApp.test.ts)
- [apps/desktop/src/app/DesktopApp.ts](apps/desktop/src/app/DesktopApp.ts)
- [apps/desktop/src/app/DesktopObservability.test.ts](apps/desktop/src/app/DesktopObservability.test.ts)
- [apps/desktop/src/app/DesktopObservability.ts](apps/desktop/src/app/DesktopObservability.ts)
- [apps/desktop/src/backend/DesktopBackendConfiguration.test.ts](apps/desktop/src/backend/DesktopBackendConfiguration.test.ts)
- [apps/desktop/src/backend/DesktopBackendConfiguration.ts](apps/desktop/src/backend/DesktopBackendConfiguration.ts)
- [apps/desktop/src/backend/DesktopBackendManager.test.ts](apps/desktop/src/backend/DesktopBackendManager.test.ts)
- [apps/desktop/src/backend/DesktopBackendManager.ts](apps/desktop/src/backend/DesktopBackendManager.ts)
- [apps/desktop/src/backend/DesktopBackendPool.test.ts](apps/desktop/src/backend/DesktopBackendPool.test.ts)
- [apps/desktop/src/backend/DesktopBackendPool.ts](apps/desktop/src/backend/DesktopBackendPool.ts)
- [apps/desktop/src/telemetry/DesktopRendererHistory.ts](apps/desktop/src/telemetry/DesktopRendererHistory.ts)
- [apps/desktop/src/wsl/DesktopWslBackend.test.ts](apps/desktop/src/wsl/DesktopWslBackend.test.ts)
- [apps/desktop/src/wsl/DesktopWslEnvironment.test.ts](apps/desktop/src/wsl/DesktopWslEnvironment.test.ts)
- [apps/desktop/src/wsl/DesktopWslEnvironment.ts](apps/desktop/src/wsl/DesktopWslEnvironment.ts)
- [apps/mobile/src/features/pull-requests/pullRequestActivityFilter.test.ts](apps/mobile/src/features/pull-requests/pullRequestActivityFilter.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestActivityFilter.ts](apps/mobile/src/features/pull-requests/pullRequestActivityFilter.ts)
- [apps/server/src/cli/auth.ts](apps/server/src/cli/auth.ts)
- [apps/server/src/cli/config.test.ts](apps/server/src/cli/config.test.ts)
- [apps/server/src/cli/config.ts](apps/server/src/cli/config.ts)
- [apps/server/src/cli/pair.test.ts](apps/server/src/cli/pair.test.ts)
- [apps/server/src/cli/pair.ts](apps/server/src/cli/pair.ts)
- [apps/server/src/config.ts](apps/server/src/config.ts)
- [apps/server/src/environment/ServerEnvironment.test.ts](apps/server/src/environment/ServerEnvironment.test.ts)
- [apps/server/src/serverLogger.test.ts](apps/server/src/serverLogger.test.ts)
- [apps/server/src/serverLogger.ts](apps/server/src/serverLogger.ts)
- [apps/web/src/components/AppRouteModal.browser.test.tsx](apps/web/src/components/AppRouteModal.browser.test.tsx)
- [apps/web/src/components/AppRouteModal.tsx](apps/web/src/components/AppRouteModal.tsx)
- [apps/web/src/components/CustomSnoozeDialog.tsx](apps/web/src/components/CustomSnoozeDialog.tsx)
- [apps/web/src/components/chat/DraftHeroProjectHeading.tsx](apps/web/src/components/chat/DraftHeroProjectHeading.tsx)
- [apps/web/src/components/pullRequest/PullRequestResolveThreadButton.tsx](apps/web/src/components/pullRequest/PullRequestResolveThreadButton.tsx)
- [apps/web/src/components/pullRequest/PullRequestSummaryTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestSummaryTab.browser.test.tsx)
- [apps/web/src/components/settings/DiagnosticsSettings.tsx](apps/web/src/components/settings/DiagnosticsSettings.tsx)
- [apps/web/src/components/settings/ProcessSignalActions.tsx](apps/web/src/components/settings/ProcessSignalActions.tsx)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.test.ts](apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.test.ts)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.ts](apps/web/src/components/settings/ResourceTelemetryDiagnostics.logic.ts)
- [apps/web/src/components/settings/ResourceTelemetryDiagnostics.tsx](apps/web/src/components/settings/ResourceTelemetryDiagnostics.tsx)
- [apps/web/src/components/settings/SnoozePresetsSettings.logic.test.ts](apps/web/src/components/settings/SnoozePresetsSettings.logic.test.ts)
- [apps/web/src/components/settings/SnoozePresetsSettings.logic.ts](apps/web/src/components/settings/SnoozePresetsSettings.logic.ts)
- [apps/web/src/components/settings/SnoozePresetsSettings.tsx](apps/web/src/components/settings/SnoozePresetsSettings.tsx)
- [apps/web/src/components/settings/TypographySettings.tsx](apps/web/src/components/settings/TypographySettings.tsx)
- [apps/web/src/lib/resourceTelemetryState.browser.test.tsx](apps/web/src/lib/resourceTelemetryState.browser.test.tsx)
- [apps/web/src/lib/resourceTelemetryState.ts](apps/web/src/lib/resourceTelemetryState.ts)
- [apps/web/src/timestampFormat.test.ts](apps/web/src/timestampFormat.test.ts)
- [apps/web/src/timestampFormat.ts](apps/web/src/timestampFormat.ts)
- [docs/operations/observability.md](docs/operations/observability.md)
- [packages/contracts/src/desktopBootstrap.ts](packages/contracts/src/desktopBootstrap.ts)
- [packages/shared/src/observability.test.ts](packages/shared/src/observability.test.ts)
- [packages/shared/src/observability.ts](packages/shared/src/observability.ts)

</details>



This section details the T3Code server-side observability and telemetry system. It covers structured tracing, metrics, logging, event loop monitoring, RPC instrumentation, the resource telemetry architecture, diagnostics surfaces, and the native resource-monitor Rust binary (`t3-resource-monitor`) [docs/operations/observability.md:1-135](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:168-187](). The observability framework provides end-to-end visibility into runtime behavior, AI usage, resource utilization, and diagnostics to maintain reliability and support operations.

The T3Code backend leverages the Effect ecosystem and OpenTelemetry standards to deliver structured observability:

- Human-readable pretty logs output to console `stdout` via `Logger.consolePretty()` and optionally persisted for SSH-managed launches at `~/.t3/ssh-launch/<state>/server.log` [docs/operations/observability.md:1-25]().
- NDJSON-based trace recording of completed spans to a local trace file (`server.trace.ndjson`) located under userdata or development paths [docs/operations/observability.md:35-58](), [apps/server/src/config.ts:141-154]().
- Optional OTLP export of traces, metrics, and logs to a remote collector (e.g., Grafana LGTM) when configured [docs/operations/observability.md:9-13](), [apps/server/src/cli/config.ts:104-133]().
- Event loop monitoring via `EventLoopMonitor.ts` sampling the server event loop every 30 seconds [docs/operations/observability.md:104-115]().
- Resource telemetry via a native Rust sidecar binary (`t3-resource-monitor`) that tracks OS processes, memory, and CPU utilization [apps/desktop/src/backend/DesktopBackendConfiguration.ts:168-187]().
- Diagnostics surfaces analyzing trace files, process resource usage history, and stall logs [docs/operations/observability.md:79-115](), [apps/web/src/components/settings/DiagnosticsSettings.tsx:1-49]().

Sources: [docs/operations/observability.md:1-135](), [apps/desktop/src/backend/DesktopBackendConfiguration.ts:168-187](), [apps/server/src/config.ts:141-154]()

---

## 1. Server-Side Observability Model

T3Code’s server-side observability model is unified around Effect tracing and OpenTelemetry data models:

- **Logs:** Human-facing logs stream to `stdout` in pretty format. Normal local launches do not write separate server log files, but SSH-managed launches persist stdout/stderr at `~/.t3/ssh-launch/<state>/server.log` [docs/operations/observability.md:7-15](). When an OTLP logs endpoint is configured, log records cover all messages (carrying trace and span IDs) and `Logger.tracerLogger` is dropped to prevent duplication [docs/operations/observability.md:30-34]().
- **Traces:** Completed spans are written as NDJSON records to `serverTracePath`. The default path is `<home>/userdata/logs/server.trace.ndjson` (or `~/.t3/userdata/...` by default, or under worktree/dev paths) [docs/operations/observability.md:38-44]().
- **Metrics:** Metrics are captured in-process and exported exclusively over OTLP when configured, with current definitions located in `apps/server/src/observability/Metrics.ts` [docs/operations/observability.md:94-103]().

### Key Trace Fields & Specialized Spans

Trace records (`packages/shared/src/observability.ts`) contain structured fields:
- `type`: Either `effect-span` or `otlp-span` [docs/operations/observability.md:45-47]().
- `name`, `traceId`, `spanId`, `parentSpanId` for correlation [docs/operations/observability.md:48-49]().
- `durationMs` for elapsed time [docs/operations/observability.md:50]().
- `attributes` and `events` for structured context and embedded logs [docs/operations/observability.md:51-53]().

Specialized instrumentation includes:
- **SQL Spans:** Named `sqlite` and `sql.transaction`, carrying `db.connection` (`writer` or `reader`) and `db.lock_wait_ms` [docs/operations/observability.md:60-66]().
- **MCP Spans:** HTTP requests feature `McpHttpServer.authenticateRequest` spans covering credential checks, mode limits, and environment gates, followed by `McpServer.…/<method>` and tool-specific `mcp.tool.<name>` spans [docs/operations/observability.md:68-71]().
- **DPoP Failures:** Authentication proofs include `environment.dpop.failure_code` attributes [docs/operations/observability.md:73-77]().

Title: "Server Observability Outputs"
```mermaid
graph TD
  LogsStdout["ConsoleStdoutLogs"]
  SSHLogFile["SSHLaunchPersistedLogs"]
  TraceFile["LocalNDJSONTraceFile"]
  OTLPExport["OTLPExport"]
  EventLoopMonitor["EventLoopMonitorSampling"]

  subgraph "ObservabilityDataFlow"
    LogsStdout --> OTLPExport
    SSHLogFile --> OTLPExport
    TraceFile -.-> OTLPExport
    EventLoopMonitor --> TraceFile
  end
```
Sources: [docs/operations/observability.md:1-77](), [apps/server/src/config.ts:64-113]()

---

## 2. Event Loop Monitoring & Stall Diagnostics

The server monitors its event loop via `apps/server/src/observability/EventLoopMonitor.ts`, which samples the loop every 30 seconds [docs/operations/observability.md:104-108]().

- **Stall Detection:** When the loop stalls for more than 2 seconds since the previous sample, a root `server.eventLoop.stall` span with `Warn` level is recorded [docs/operations/observability.md:106-109]().
- **Stall Log Persistence:** Stalls are appended as individual NDJSON lines to `event-loop-stalls.ndjson` adjacent to the trace file, maintaining up to 1,000 recent stalls with a rotated backup [docs/operations/observability.md:112-115]().

Sources: [docs/operations/observability.md:104-115]()

---

## 3. Tracing CLI & Diagnostics Surfaces

Maintainers can inspect runtime health using dedicated CLI tools and web diagnostics panels [docs/operations/observability.md:79-93](), [apps/web/src/components/settings/DiagnosticsSettings.tsx:1-49]().

- **Trace Summary CLI:** Running `t3 trace summary` parses trace files and rotated backups directly (even while the server is stalled or stopped) to print counts, rates, and latency percentiles per span name [docs/operations/observability.md:79-93]().
- **Diagnostics UI:** `DiagnosticsSettings` renders process signals, telemetry status, performance metrics, and resource history summaries in the web interface [apps/web/src/components/settings/DiagnosticsSettings.tsx:21-49]().

Title: "Diagnostics Data Flow"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserInspectsDiagnostics["UserInspectsDiagnosticsPanel"]
    MaintainerRunsCli["MaintainerRunsTraceSummaryCli"]
  end

  subgraph "CodeEntitySpace"
    UserInspectsDiagnostics --> DS_View["DiagnosticsSettings.tsx"]
    DS_View --> RT_Diag["ResourceTelemetryDiagnostics.tsx"]
    MaintainerRunsCli --> T3_Cmd["t3 trace summary"]
    T3_Cmd --> NDJSON_Read["ServerTracePathReader"]
    NDJSON_Read --> TraceNDJSON["server.trace.ndjson"]
  end
```
Sources: [docs/operations/observability.md:79-93](), [apps/web/src/components/settings/DiagnosticsSettings.tsx:21-49]()

---

## 4. Native Resource Telemetry Architecture

The desktop backend and server aggregate OS process and resource metrics via a native sidecar binary named `t3-resource-monitor` (or `t3-resource-monitor.exe` on Windows), resolved through `DesktopBackendConfiguration` [apps/desktop/src/backend/DesktopBackendConfiguration.ts:168-187]().

### `resource-monitor` Rust Binary

- Built using the `sysinfo` Rust crate to query CPU utilization, resident memory size, virtual memory, and file descriptor statistics.
- Tracks a root PID along with descendant processes and configured sidecar PIDs at adjustable intervals.
- Emits structured telemetry events including `HelloEvent`, `SnapshotEvent`, `ProcessTableEvent`, and `HistoryChunkEvent`.

Title: "Resource Telemetry Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        OS_Stats["OSProcessStatistics"]
        UI_Request["UserViewsResourceMonitorUI"]
        ServerCommand["ServerIssuesMonitoringCommands"]
    end

    subgraph "CodeEntitySpace"
        OS_Stats --> RM_BIN["resource-monitor"]
        RM_BIN -- "SnapshotEvent" --> RT_Service["ResourceTelemetry.refresh()"]
        RT_Service --> PD_Read["ProcessDiagnostics.read()"]
        RT_Service --> PRM_Hist["ProcessResourceMonitor.readHistory()"]
        UI_Request --> PRM_Hist
        PRM_Hist --> Buckets["ServerProcessResourceHistoryResult.buckets"]
        ServerCommand -- "Commands" --> RM_BIN
        PD_Read -- "ResourceMonitorProcessTableEntry" --> TerminalManager["TerminalManager"]
        TerminalManager -- "NativeTelemetryClient.getProcessTable()" --> NativeTelemetryClient["NativeTelemetryClient"]
        NativeTelemetryClient -- "ProcessTableCommand" --> RM_BIN
    end
```
Sources: [apps/desktop/src/backend/DesktopBackendConfiguration.ts:168-187](), [docs/operations/observability.md:1-135]()

---

# References

- Server Observability Guide: [docs/operations/observability.md](docs/operations/observability.md)  
- Server Config & Paths: [apps/server/src/config.ts](apps/server/src/config.ts)  
- Server CLI Config: [apps/server/src/cli/config.ts](apps/server/src/cli/config.ts)  
- Diagnostics Settings: [apps/web/src/components/settings/DiagnosticsSettings.tsx](apps/web/src/components/settings/DiagnosticsSettings.tsx)  
- Desktop Backend Configuration: [apps/desktop/src/backend/DesktopBackendConfiguration.ts](apps/desktop/src/backend/DesktopBackendConfiguration.ts)

---

# Page: MCP, Devices & Preview Automation

# MCP, Devices & Preview Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-context-budget.yml](.github/workflows/agent-context-budget.yml)
- [apps/server/src/device/DeviceHost.ts](apps/server/src/device/DeviceHost.ts)
- [apps/server/src/device/DeviceHubOperations.ts](apps/server/src/device/DeviceHubOperations.ts)
- [apps/server/src/device/DeviceMultiHost.test.ts](apps/server/src/device/DeviceMultiHost.test.ts)
- [apps/server/src/device/DeviceService.test.ts](apps/server/src/device/DeviceService.test.ts)
- [apps/server/src/device/DeviceService.ts](apps/server/src/device/DeviceService.ts)
- [apps/server/src/device/DeviceToolchain.ts](apps/server/src/device/DeviceToolchain.ts)
- [apps/server/src/device/LocalDeviceHost.test.ts](apps/server/src/device/LocalDeviceHost.test.ts)
- [apps/server/src/device/LocalDeviceHost.ts](apps/server/src/device/LocalDeviceHost.ts)
- [apps/server/src/device/SshDeviceHost.test.ts](apps/server/src/device/SshDeviceHost.test.ts)
- [apps/server/src/device/SshDeviceHost.ts](apps/server/src/device/SshDeviceHost.ts)
- [apps/server/src/device/sshDeviceScript.test.ts](apps/server/src/device/sshDeviceScript.test.ts)
- [apps/server/src/device/sshDeviceScript.ts](apps/server/src/device/sshDeviceScript.ts)
- [apps/server/src/mcp/McpHttpServer.test.ts](apps/server/src/mcp/McpHttpServer.test.ts)
- [apps/server/src/mcp/McpHttpServer.ts](apps/server/src/mcp/McpHttpServer.ts)
- [apps/server/src/mcp/McpInvocationContext.ts](apps/server/src/mcp/McpInvocationContext.ts)
- [apps/server/src/mcp/McpToolAccess.test.ts](apps/server/src/mcp/McpToolAccess.test.ts)
- [apps/server/src/mcp/McpToolAccess.ts](apps/server/src/mcp/McpToolAccess.ts)
- [apps/server/src/mcp/OrchestratorMcpService.activity.test.ts](apps/server/src/mcp/OrchestratorMcpService.activity.test.ts)
- [apps/server/src/mcp/OrchestratorMcpService.test.ts](apps/server/src/mcp/OrchestratorMcpService.test.ts)
- [apps/server/src/mcp/OrchestratorMcpService.ts](apps/server/src/mcp/OrchestratorMcpService.ts)
- [apps/server/src/mcp/OrchestratorMcpToolkit.integration.test.ts](apps/server/src/mcp/OrchestratorMcpToolkit.integration.test.ts)
- [apps/server/src/mcp/ThreadMetadataMcpService.ts](apps/server/src/mcp/ThreadMetadataMcpService.ts)
- [apps/server/src/mcp/linkOrigin.ts](apps/server/src/mcp/linkOrigin.ts)
- [apps/server/src/mcp/threadAccess.test.ts](apps/server/src/mcp/threadAccess.test.ts)
- [apps/server/src/mcp/threadAccess.ts](apps/server/src/mcp/threadAccess.ts)
- [apps/server/src/mcp/toolkits/core.test.ts](apps/server/src/mcp/toolkits/core.test.ts)
- [apps/server/src/mcp/toolkits/device/tools.ts](apps/server/src/mcp/toolkits/device/tools.ts)
- [apps/server/src/mcp/toolkits/orchestrator/tools.ts](apps/server/src/mcp/toolkits/orchestrator/tools.ts)
- [apps/server/src/mcp/toolkits/preview/handlers.test.ts](apps/server/src/mcp/toolkits/preview/handlers.test.ts)
- [apps/server/src/mcp/toolkits/preview/handlers.ts](apps/server/src/mcp/toolkits/preview/handlers.ts)
- [apps/server/src/mcp/toolkits/preview/tools.test.ts](apps/server/src/mcp/toolkits/preview/tools.test.ts)
- [apps/server/src/mcp/toolkits/preview/tools.ts](apps/server/src/mcp/toolkits/preview/tools.ts)
- [apps/server/src/mcp/toolkits/previewControls/tools.ts](apps/server/src/mcp/toolkits/previewControls/tools.ts)
- [apps/server/src/mcp/toolkits/project/handlers.test.ts](apps/server/src/mcp/toolkits/project/handlers.test.ts)
- [apps/server/src/mcp/toolkits/project/handlers.ts](apps/server/src/mcp/toolkits/project/handlers.ts)
- [apps/server/src/mcp/toolkits/project/tools.ts](apps/server/src/mcp/toolkits/project/tools.ts)
- [apps/server/src/mcp/toolkits/thread/handlers.ts](apps/server/src/mcp/toolkits/thread/handlers.ts)
- [apps/server/src/mcp/toolkits/thread/tools.ts](apps/server/src/mcp/toolkits/thread/tools.ts)
- [apps/server/src/mcp/toolkits/worktree/tools.ts](apps/server/src/mcp/toolkits/worktree/tools.ts)
- [apps/server/src/orchestration-v2/ThreadLaunchService.test.ts](apps/server/src/orchestration-v2/ThreadLaunchService.test.ts)
- [apps/server/src/orchestration-v2/ThreadLaunchService.ts](apps/server/src/orchestration-v2/ThreadLaunchService.ts)
- [apps/server/src/peer/RemoteDelegation.test.ts](apps/server/src/peer/RemoteDelegation.test.ts)
- [apps/server/src/peer/RemoteDelegation.ts](apps/server/src/peer/RemoteDelegation.ts)
- [apps/server/src/provider/AgentContextBudget.test.ts](apps/server/src/provider/AgentContextBudget.test.ts)
- [apps/server/src/provider/agentContextBudget.json](apps/server/src/provider/agentContextBudget.json)
- [apps/web/src/components/ContextChip.browser.test.tsx](apps/web/src/components/ContextChip.browser.test.tsx)
- [apps/web/src/components/ThreadContextChip.tsx](apps/web/src/components/ThreadContextChip.tsx)
- [apps/web/src/components/chat/MarkdownThreadLink.browser.test.tsx](apps/web/src/components/chat/MarkdownThreadLink.browser.test.tsx)
- [apps/web/src/components/chat/MarkdownThreadLink.tsx](apps/web/src/components/chat/MarkdownThreadLink.tsx)
- [apps/web/src/components/device/DeviceControlsRail.tsx](apps/web/src/components/device/DeviceControlsRail.tsx)
- [apps/web/src/components/device/DevicePanel.browser.test.tsx](apps/web/src/components/device/DevicePanel.browser.test.tsx)
- [apps/web/src/components/device/DevicePanel.tsx](apps/web/src/components/device/DevicePanel.tsx)
- [apps/web/src/components/device/DeviceSetup.test.ts](apps/web/src/components/device/DeviceSetup.test.ts)
- [apps/web/src/components/device/DeviceSetup.tsx](apps/web/src/components/device/DeviceSetup.tsx)
- [apps/web/src/components/device/DeviceWorkspace.tsx](apps/web/src/components/device/DeviceWorkspace.tsx)
- [apps/web/src/components/settings/IntegrationsSettings.tsx](apps/web/src/components/settings/IntegrationsSettings.tsx)
- [docs/orchestration-v2/orchestrator-mcp-server.md](docs/orchestration-v2/orchestrator-mcp-server.md)
- [docs/user/devices.md](docs/user/devices.md)
- [evals/mcp-tool-use/README.md](evals/mcp-tool-use/README.md)
- [evals/mcp-tool-use/agent-device-help.txt](evals/mcp-tool-use/agent-device-help.txt)
- [evals/mcp-tool-use/cases/browser-routing.ndjson](evals/mcp-tool-use/cases/browser-routing.ndjson)
- [evals/mcp-tool-use/cases/orchestration.ndjson](evals/mcp-tool-use/cases/orchestration.ndjson)
- [evals/mcp-tool-use/cases/pull-requests.ndjson](evals/mcp-tool-use/cases/pull-requests.ndjson)
- [evals/mcp-tool-use/cases/secrets.ndjson](evals/mcp-tool-use/cases/secrets.ndjson)
- [evals/mcp-tool-use/cases/threads-vs-tasks.ndjson](evals/mcp-tool-use/cases/threads-vs-tasks.ndjson)
- [evals/mcp-tool-use/cases/visual-preview.ndjson](evals/mcp-tool-use/cases/visual-preview.ndjson)
- [evals/mcp-tool-use/devices.test.ts](evals/mcp-tool-use/devices.test.ts)
- [evals/mcp-tool-use/devices.ts](evals/mcp-tool-use/devices.ts)
- [evals/mcp-tool-use/regrade.ts](evals/mcp-tool-use/regrade.ts)
- [evals/mcp-tool-use/run.test.ts](evals/mcp-tool-use/run.test.ts)
- [evals/mcp-tool-use/run.ts](evals/mcp-tool-use/run.ts)
- [evals/mcp-tool-use/secret-grading.test.ts](evals/mcp-tool-use/secret-grading.test.ts)
- [evals/mcp-tool-use/secret-grading.ts](evals/mcp-tool-use/secret-grading.ts)
- [packages/client-runtime/src/device/screenshot.ts](packages/client-runtime/src/device/screenshot.ts)
- [packages/contracts/src/device.ts](packages/contracts/src/device.ts)
- [packages/contracts/src/orchestratorMcp.test.ts](packages/contracts/src/orchestratorMcp.test.ts)
- [packages/contracts/src/orchestratorMcp.ts](packages/contracts/src/orchestratorMcp.ts)
- [packages/provider-core/src/server/orchestrationInstructions.ts](packages/provider-core/src/server/orchestrationInstructions.ts)
- [packages/shared/src/png.ts](packages/shared/src/png.ts)
- [packages/shared/src/threadLinks.test.ts](packages/shared/src/threadLinks.test.ts)
- [packages/shared/src/threadLinks.ts](packages/shared/src/threadLinks.ts)

</details>



## Purpose & Scope

This page documents the Model Context Protocol (MCP) HTTP server implementation (`McpHttpServer.ts`), the preview automation broker (`PreviewAutomationBroker.ts`), session registry (`McpSessionRegistry.ts`), and the integration allowing AI agents to drive in-app browser previews, mobile device emulators (iOS/Android via `DeviceService.ts`, `LocalDeviceHost.ts`, and `SshDeviceHost.ts`), and advanced orchestration workflows via MCP toolkits (`OrchestratorMcpService.ts`, `tools.ts`). It also covers tool access control policies and agent context budget tracking (`agentContextBudget.json`).

Sources: [apps/server/src/mcp/McpHttpServer.ts:1-131](), [apps/server/src/mcp/PreviewAutomationBroker.ts:46-170](), [apps/server/src/mcp/OrchestratorMcpService.ts:1-117](), [apps/server/src/device/DeviceService.ts:1-181]()

---

## Architecture & Data Flow

The preview and device automation system enables AI-powered agents to control browser previews hosted within the desktop Electron app and mobile device simulators/emulators. The request flow integrates the backend MCP HTTP server, `PreviewAutomationBroker`, session registry, and frontend/device components.

Title: MCP and Preview Automation Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Agent"]
        ToolCall["Tool Call preview_click"]
    end

    subgraph "CodeEntitySpaceServer"
        McpServer["McpServer effect/ai"]
        McpHttpServer["McpHttpServer.ts"]
        Broker["PreviewAutomationBroker.ts"]
        McpSessionRegistry["McpSessionRegistry.ts"]
        DeviceService["DeviceService.ts"]
    end

    subgraph "CodeEntitySpaceClient"
        PreviewAutomationHosts["PreviewAutomationHosts.tsx"]
        PreviewManager["PreviewManager"]
        WebContents["Electron WebContents"]
        LocalDeviceHost["LocalDeviceHost.ts"]
    end

    Agent --> ToolCall
    ToolCall --> McpServer
    McpServer --> McpHttpServer
    McpHttpServer --> McpSessionRegistry
    McpHttpServer --> Broker
    Broker -- "WebSocket Stream" --> PreviewAutomationHosts
    PreviewAutomationHosts -- "IPC Bridge" --> PreviewManager
    PreviewManager --> WebContents
    McpHttpServer --> DeviceService
    DeviceService --> LocalDeviceHost
```

Sources: [apps/server/src/mcp/McpHttpServer.ts:1-150](), [apps/server/src/mcp/PreviewAutomationBroker.ts:1-110](), [apps/server/src/mcp/McpSessionRegistry.ts:1-40]()

---

## Model Context Protocol (MCP) Server & Session Registry

The MCP server (`McpHttpServer.ts`) hosts an HTTP server implementing:

- An authentication middleware (`McpClientAuthenticator`) to verify provider-scoped bearer tokens for incoming requests, resolving the invocation context from the token via `McpSessionRegistry.ts`.
- Response normalization (`normalizeMcpHttpResponse`), converting empty successful responses into HTTP 202 (Accepted) status.
- Tool registration exposing preview, device, project, thread, worktree, theme, HTML, and orchestration toolkits (`OrchestratorMcpService.ts`), allowing agents to invoke browser automation, worktrees, and device control actions.

### Authentication & Middleware

- Middleware intercepts HTTP requests, extracts `Authorization` headers, and validates the MCP bearer token.
- On valid tokens, it attaches `McpInvocationContext` to the effect environment, allowing downstream toolkits and brokers to access scoped session information (`McpInvocationContext.ts`).
- Invalid or missing tokens lead to `401 Unauthorized` responses with an `"invalid_mcp_credential"` error and an RFC 9728 resource metadata challenge header.

Sources: [apps/server/src/mcp/McpHttpServer.ts:62-159](), [apps/server/src/mcp/McpHttpServer.test.ts:140-150]()

---

## Preview Automation Broker

`PreviewAutomationBroker` manages client connections from Electron desktop or web hosts and routes agent-initiated preview automation requests:

- Maintains synchronized state tracking connected clients (`clients`), active leases binding provider sessions to client connections (`assignments`), and pending request queues (`pending`).
- Supports `connect()` to establish streaming sessions with hosts, `invoke()` to dispatch automation operations (`open`, `navigate`, `snapshot`, `resize`), and `respond()` to receive results.
- Uses a lease-based mechanism (`HostAssignment`) to pin an MCP credential to a specific client connection.

Title: Preview Automation Broker State

```mermaid
graph TD
    subgraph "BrokerState"
        Clients["clients: Map<string, ClientConnection>"]
        Assignments["assignments: Map<string, HostAssignment>"]
        Pending["pending: Map<string, PendingRequest>"]
    end

    subgraph "PreviewAutomationBroker Service APIs"
        Connect["connect host: PreviewAutomationHost"]
        Invoke["invoke request: PreviewAutomationInvokeInput"]
        Respond["respond response: PreviewAutomationResponse"]
        Focus["focusHost hostFocus: PreviewAutomationHostFocus"]
    end

    Connect --> Clients
    Connect --> Assignments
    Invoke --> Pending
    Respond --> Pending
    Focus --> Clients
```

Sources: [apps/server/src/mcp/PreviewAutomationBroker.ts:46-170]()

---

## Toolkits & Tool Access Control

The MCP server exposes multiple domain toolkits:
- **Orchestrator Toolkit**: Manages capabilities (`orchestrator_capabilities`), delegated tasks (`delegate_task`, `task_status`, `task_cancel`), and scheduling (`OrchestratorMcpService.ts`, `tools.ts`).
- **Preview & Html Toolkits**: Drive browser tabs, interactive element inspection, and accessibility trees.
- **Project, Thread, Worktree & Theme Toolkits**: Handle workspace operations, git worktrees, and theme configurations.

Tool access control is enforced via `EnabledWhen` annotations (e.g., `hiddenFromOutsideClients`) and capability scopes requiring `orchestration` privileges [apps/server/src/mcp/toolkits/orchestrator/tools.ts:75-102]().

Title: Orchestration Toolkit Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceOrchestration"
        AgentOrchestration["AI Agent"]
        OrchestrationToolCall["Tool Call delegate_task, orchestrator_capabilities"]
    end

    subgraph "CodeEntitySpaceOrchestration"
        OrchestratorToolkit["OrchestratorToolkit tools.ts"]
        OrchestratorMcpService["OrchestratorMcpService.ts"]
        ThreadManagementService["ThreadManagementService.ts"]
        Orchestrator["Orchestrator.ts"]
    end

    AgentOrchestration --> OrchestrationToolCall
    OrchestrationToolCall --> OrchestratorToolkit
    OrchestratorToolkit --> OrchestratorMcpService
    OrchestratorMcpService --> ThreadManagementService
    ThreadManagementService --> Orchestrator
```

Sources: [apps/server/src/mcp/toolkits/orchestrator/tools.ts:1-144](), [apps/server/src/mcp/OrchestratorMcpService.ts:1-117]()

---

## DeviceService, Local & SSH Device Hosts

The backend MCP integrates with `DeviceService.ts`, `LocalDeviceHost.ts`, and `SshDeviceHost.ts` to manage physical and simulated devices (iOS Simulators and Android Emulators).

### Host Architectures

- **LocalDeviceHost**: Runs `expo-device-hub` as a supervised child process on a loopback port and starts the `agent-device` daemon in HTTP mode under `agentDeviceStateDir`.
- **SshDeviceHost**: Manages remote device toolchains and execution tunnels over SSH connections.
- **DeviceService**: Acts as the central registry and coordination layer across local and remote device hosts.

Title: Device Automation Bridging Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceDevice"
        AgentDevice["AI Agent"]
        DeviceToolCall["Tool Call device_screenshot, device_action"]
    end

    subgraph "CodeEntitySpaceDevice"
        DeviceToolkit["DeviceStandardToolkit"]
        DeviceService["DeviceService.ts"]
        LocalDeviceHost["LocalDeviceHost.ts"]
        SshDeviceHost["SshDeviceHost.ts"]
        DeviceHub["expo-device-hub Node process"]
    end

    AgentDevice --> DeviceToolCall
    DeviceToolCall --> DeviceToolkit
    DeviceToolkit --> DeviceService
    DeviceService --> LocalDeviceHost
    DeviceService --> SshDeviceHost
    LocalDeviceHost --> DeviceHub
```

Sources: [apps/server/src/device/DeviceService.ts:1-181](), [apps/server/src/device/LocalDeviceHost.ts:1-102](), [apps/server/src/device/SshDeviceHost.ts:1-100]()

---

## Agent Context Budget

To prevent context window exhaustion across different LLM provider runtimes, the backend tracks system prompt appends and tool definition sizes via `agentContextBudget.json`:

- `claudeSystemAppendBytes`: Byte allocation for Claude system prompt additions.
- `codexAdditionalContextBytes`: Byte allocation for Codex contextual overhead.
- `mcpToolListJsonBytes`: Serialized size footprint of registered MCP tool definitions.

Sources: [apps/server/src/provider/agentContextBudget.json:1-5]()

---

# References

- [apps/server/src/mcp/McpHttpServer.ts:1-180]()
- [apps/server/src/mcp/PreviewAutomationBroker.ts:1-170]()
- [apps/server/src/mcp/McpSessionRegistry.ts:1-40]()
- [apps/server/src/mcp/OrchestratorMcpService.ts:1-117]()
- [apps/server/src/mcp/toolkits/orchestrator/tools.ts:1-144]()
- [apps/server/src/device/LocalDeviceHost.ts:1-102]()
- [apps/server/src/device/SshDeviceHost.ts:1-100]()
- [apps/server/src/device/DeviceService.ts:1-181]()
- [apps/server/src/provider/agentContextBudget.json:1-5]()

---

# Page: Usage Accounting & Storage Maintenance

# Usage Accounting & Storage Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/settings/SettingsScheduledTasksRouteScreen.tsx](apps/mobile/src/features/settings/SettingsScheduledTasksRouteScreen.tsx)
- [apps/mobile/src/features/settings/scheduled-task-editor.tsx](apps/mobile/src/features/settings/scheduled-task-editor.tsx)
- [apps/mobile/src/features/settings/scheduledTaskDraft.test.ts](apps/mobile/src/features/settings/scheduledTaskDraft.test.ts)
- [apps/mobile/src/features/settings/scheduledTaskDraft.ts](apps/mobile/src/features/settings/scheduledTaskDraft.ts)
- [apps/mobile/src/features/threads/use-composer-command-menu.test.ts](apps/mobile/src/features/threads/use-composer-command-menu.test.ts)
- [apps/mobile/src/features/threads/use-composer-command-menu.ts](apps/mobile/src/features/threads/use-composer-command-menu.ts)
- [apps/mobile/src/reactCompilerCoverage.test.ts](apps/mobile/src/reactCompilerCoverage.test.ts)
- [apps/mobile/src/state/queries.debounce.test.tsx](apps/mobile/src/state/queries.debounce.test.tsx)
- [apps/mobile/src/state/queries.filesystem.test.ts](apps/mobile/src/state/queries.filesystem.test.ts)
- [apps/mobile/src/state/queries.ts](apps/mobile/src/state/queries.ts)
- [apps/mobile/src/state/queryTargets.ts](apps/mobile/src/state/queryTargets.ts)
- [apps/server/src/persistence/Migrations/067_WebhookDedupe.ts](apps/server/src/persistence/Migrations/067_WebhookDedupe.ts)
- [apps/server/src/provider/Drivers/claudeUsage.test.ts](apps/server/src/provider/Drivers/claudeUsage.test.ts)
- [apps/server/src/provider/Drivers/claudeUsage.ts](apps/server/src/provider/Drivers/claudeUsage.ts)
- [apps/server/src/provider/Drivers/codexUsage.test.ts](apps/server/src/provider/Drivers/codexUsage.test.ts)
- [apps/server/src/provider/Drivers/codexUsage.ts](apps/server/src/provider/Drivers/codexUsage.ts)
- [apps/server/src/scheduledTasks/Schedule.ts](apps/server/src/scheduledTasks/Schedule.ts)
- [apps/server/src/scheduledTasks/ScheduledTaskService.interval.test.ts](apps/server/src/scheduledTasks/ScheduledTaskService.interval.test.ts)
- [apps/server/src/scheduledTasks/ScheduledTaskService.schedule.test.ts](apps/server/src/scheduledTasks/ScheduledTaskService.schedule.test.ts)
- [apps/server/src/scheduledTasks/ScheduledTaskService.test.ts](apps/server/src/scheduledTasks/ScheduledTaskService.test.ts)
- [apps/server/src/scheduledTasks/ScheduledTaskService.ts](apps/server/src/scheduledTasks/ScheduledTaskService.ts)
- [apps/server/src/scheduledTasks/ScheduledTaskService.webhook.test.ts](apps/server/src/scheduledTasks/ScheduledTaskService.webhook.test.ts)
- [apps/server/src/scheduledTasks/webhookDedupe.ts](apps/server/src/scheduledTasks/webhookDedupe.ts)
- [apps/server/src/storageCleanup.test.ts](apps/server/src/storageCleanup.test.ts)
- [apps/server/src/storageCleanup.ts](apps/server/src/storageCleanup.ts)
- [apps/server/src/usage/UsageService.test.ts](apps/server/src/usage/UsageService.test.ts)
- [apps/server/src/usage/UsageService.ts](apps/server/src/usage/UsageService.ts)
- [apps/server/src/usage/usageAggregation.test.ts](apps/server/src/usage/usageAggregation.test.ts)
- [apps/server/src/usage/usageAggregation.ts](apps/server/src/usage/usageAggregation.ts)
- [apps/server/src/usage/usagePricing.test.ts](apps/server/src/usage/usagePricing.test.ts)
- [apps/server/src/usage/usagePricing.ts](apps/server/src/usage/usagePricing.ts)
- [apps/server/src/usage/usageScanCache.test.ts](apps/server/src/usage/usageScanCache.test.ts)
- [apps/server/src/usage/usageScanCache.ts](apps/server/src/usage/usageScanCache.ts)
- [apps/server/src/usage/usageTranscriptReader.test.ts](apps/server/src/usage/usageTranscriptReader.test.ts)
- [apps/server/src/usage/usageTranscriptReader.ts](apps/server/src/usage/usageTranscriptReader.ts)
- [apps/server/src/vcs/worktreeRemoval.ts](apps/server/src/vcs/worktreeRemoval.ts)
- [apps/server/src/workspace/IgnorePatterns.test.ts](apps/server/src/workspace/IgnorePatterns.test.ts)
- [apps/server/src/workspace/IgnorePatterns.ts](apps/server/src/workspace/IgnorePatterns.ts)
- [apps/server/src/workspace/WorkspaceEntries.test.ts](apps/server/src/workspace/WorkspaceEntries.test.ts)
- [apps/server/src/workspace/WorkspaceEntries.ts](apps/server/src/workspace/WorkspaceEntries.ts)
- [apps/server/src/workspace/WorkspaceSearchIndex.test.ts](apps/server/src/workspace/WorkspaceSearchIndex.test.ts)
- [apps/server/src/workspace/WorkspaceSearchIndex.ts](apps/server/src/workspace/WorkspaceSearchIndex.ts)
- [apps/web/src/components/AddProjectToMachineDialog.tsx](apps/web/src/components/AddProjectToMachineDialog.tsx)
- [apps/web/src/components/chat/ThreadAutomationsPanel.permissions.browser.test.tsx](apps/web/src/components/chat/ThreadAutomationsPanel.permissions.browser.test.tsx)
- [apps/web/src/components/chat/useComposerMenuItems.ts](apps/web/src/components/chat/useComposerMenuItems.ts)
- [apps/web/src/components/promptLinks/NewThreadLinkView.tsx](apps/web/src/components/promptLinks/NewThreadLinkView.tsx)
- [apps/web/src/components/settings/AuthorizedClientsSettings.tsx](apps/web/src/components/settings/AuthorizedClientsSettings.tsx)
- [apps/web/src/components/settings/OpenSourceLicenses.tsx](apps/web/src/components/settings/OpenSourceLicenses.tsx)
- [apps/web/src/components/settings/ScheduledTasksSettings.browser.test.tsx](apps/web/src/components/settings/ScheduledTasksSettings.browser.test.tsx)
- [apps/web/src/components/settings/ScheduledTasksSettings.tsx](apps/web/src/components/settings/ScheduledTasksSettings.tsx)
- [apps/web/src/components/settings/scheduledTasksSettings.logic.test.ts](apps/web/src/components/settings/scheduledTasksSettings.logic.test.ts)
- [apps/web/src/components/settings/scheduledTasksSettings.logic.ts](apps/web/src/components/settings/scheduledTasksSettings.logic.ts)
- [apps/web/src/lib/addProjectToMachine.ts](apps/web/src/lib/addProjectToMachine.ts)
- [apps/web/src/state/queries.filesystem.test.ts](apps/web/src/state/queries.filesystem.test.ts)
- [apps/web/src/state/queries.ts](apps/web/src/state/queries.ts)
- [docs/user/project-settings.md](docs/user/project-settings.md)
- [packages/contracts/src/project.test.ts](packages/contracts/src/project.test.ts)
- [packages/contracts/src/project.ts](packages/contracts/src/project.ts)
- [packages/contracts/src/scheduledTask.test.ts](packages/contracts/src/scheduledTask.test.ts)
- [packages/contracts/src/scheduledTask.ts](packages/contracts/src/scheduledTask.ts)
- [packages/provider-core/src/server/usage.ts](packages/provider-core/src/server/usage.ts)
- [packages/provider-grok/src/server/usage.test.ts](packages/provider-grok/src/server/usage.test.ts)
- [packages/provider-grok/src/server/usage.ts](packages/provider-grok/src/server/usage.ts)
- [packages/shared/src/composerPullRequestMatches.test.ts](packages/shared/src/composerPullRequestMatches.test.ts)
- [packages/shared/src/composerPullRequestMatches.ts](packages/shared/src/composerPullRequestMatches.ts)
- [patches/@ff-labs__fff-node@0.11.0.patch](patches/@ff-labs__fff-node@0.11.0.patch)
- [scripts/scenarios/mention-finds-older-linked-thread.e2e.ts](scripts/scenarios/mention-finds-older-linked-thread.e2e.ts)

</details>



This page documents the technical implementation of backend subsystems responsible for tracking AI provider token usage and pricing, managing scheduled tasks and webhook automations, performing storage and worktree cleanup, maintaining the workspace search index with file system access, and handling database maintenance via SQLite.

---

## 1. Usage Accounting Engine

The usage accounting subsystem scans provider transcript logs on disk, aggregates token counts across models and sessions, fetches or caches pricing models, and computes usage summaries.

### Architecture & Components
- **`UsageService`**: Defined in `apps/server/src/usage/UsageService.ts`, this service exposes `readSummary` and `refreshRates` effects [apps/server/src/usage/UsageService.ts:160-166](). It coordinates built-in usage readers (`BUILT_IN_USAGE_DRIVERS`) [apps/server/src/usage/UsageService.ts:34]() for transcript parsing and account metrics.
- **Scan Caching**: To prevent parsing large JSONL transcript files on every request, `apps/server/src/usage/usageScanCache.ts` implements an incremental scan cache (`SCAN_CACHE_FILE_NAME = "usage-scan-cache-v17.json"`) [apps/server/src/usage/usageScanCache.ts:21](). It tracks file size, `mtimeMs`, provider kind, parsed records, and unparsed tail records using string interning and chunked serialization.
- **Aggregation & Pricing**: `usageAggregation.ts` groups token counts by model, session, and usage speed (`standard`, `fast`, `ultrafast`), while `usagePricing.ts` resolves rates against LiteLLM pricing catalogs [apps/server/src/usage/UsageService.ts:67-71]() or local override tables.

```mermaid
graph TD
    subgraph "Code Entity Space"
    US["UsageService.ts:make"]
    TR["usageTranscriptReader.ts:readTranscriptRecords"]
    SC["usageScanCache.ts:decodeScanCache"]
    AG["usageAggregation.ts:UsageAggregator"]
    PR["usagePricing.ts:parseRateTable"]
    end

    US --> SC
    SC -->|Cache Hit| AG
    SC -->|Cache Miss/Stale| TR
    TR --> AG
    AG --> PR
    PR --> US

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Usage scanning, caching, and aggregation pipeline bridging domain concepts to code entities.*

Sources: `apps/server/src/usage/UsageService.ts`, `apps/server/src/usage/usageScanCache.ts`, `apps/server/src/usage/usageAggregation.ts`, `apps/server/src/usage/usagePricing.ts`

---

## 2. Scheduled Tasks & Webhook Automations

Scheduled tasks allow automated background execution of AI prompts, either on a fixed-time schedule or triggered externally via HTTP webhooks.

### Implementation Details
- **`ScheduledTaskService`**: Located in `apps/server/src/scheduledTasks/ScheduledTaskService.ts`, it manages task persistence, scheduling queues, and trigger execution [apps/server/src/scheduledTasks/ScheduledTaskService.ts:1-52]().
- **Webhook Processing & Deduplication**: Webhooks hitting `/api/hooks/*` (`WEBHOOK_ROUTE_PREFIX`) [apps/server/src/scheduledTasks/ScheduledTaskService.ts:82]() are validated, checked against webhook filters (`webhookFilter.ts`), and deduplicated using `webhookDedupe.ts` to handle rapid-fire or retried deliveries [apps/server/src/scheduledTasks/ScheduledTaskService.ts:70-78]().
- **Prompt Templating**: `webhookTemplate.ts` extracts placeholders such as `{{body.path}}`, `{{headers.name}}`, and `{{query.name}}`, wrapping untrusted data inside designated XML tags for agent security.

```mermaid
graph TD
    subgraph "Code Entity Space"
    WR["ScheduledTaskService.ts:WEBHOOK_ROUTE_PREFIX"]
    TS["ScheduledTaskService.ts:ScheduledTaskService"]
    WF["webhookFilter.ts:findFailedWebhookFilter"]
    WD["webhookDedupe.ts:acceptWebhookDedupe"]
    TL["ThreadLaunchService.ts:launch"]
    end

    WR --> TS
    TS --> WF
    WF -->|Passed| WD
    WD -->|Unique| TL
    WD -->|Duplicate/Coalesced| TS

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Webhook intake, filtering, deduplication, and task dispatch data flow.*

Sources: `apps/server/src/scheduledTasks/ScheduledTaskService.ts`, `apps/server/src/scheduledTasks/webhookFilter.ts`, `apps/server/src/scheduledTasks/webhookDedupe.ts`, `apps/server/src/scheduledTasks/webhookTemplate.ts`

---

## 3. Storage Cleanup & Worktree Garbage Collection

To prevent unbounded disk consumption from abandoned Git worktrees and completed sessions, the server executes routine storage maintenance sweeps.

### Cleanup Policies
- **`storageCleanup.ts`**: Implements worktree pruning logic, checking cleanup rules and evaluating whether threads are idle [apps/server/src/storageCleanup.ts:117-134]().
- **Limit Recovery Protection**: Threads paused due to AI provider usage limits are protected from premature worktree deletion until their limit reset time has passed [apps/server/src/storageCleanup.ts:155-161]().
- **Orphan Worktree Graces**: Worktrees without active thread shells receive an orphan grace period (`ORPHAN_WORKTREE_GRACE_MS = 60 * 60 * 1_000`) before removal [apps/server/src/storageCleanup.ts:103]().

Sources: `apps/server/src/storageCleanup.ts`, `apps/server/src/storageCleanup.test.ts`

---

## 4. Workspace Search Index & File System Access

High-performance workspace listing, content search, and file discovery are backed by a native search library integrated into the Effect server layers.

### Implementation Details
- **`WorkspaceSearchIndex`**: Defined in `apps/server/src/workspace/WorkspaceSearchIndex.ts`, this service wraps `@ff-labs/fff-node` (`FileFinder`) to index directories up to `WORKSPACE_INDEX_MAX_ENTRIES = 25_000` [apps/server/src/workspace/WorkspaceSearchIndex.ts:43-53]() with timeouts and TTLs.
- **Ignore Rules & File Listing**: `WorkspaceEntries.ts` handles project-relative file discovery, reading `.gitignore` patterns via `IgnorePatterns.ts` to filter out ignored assets, symlinks, and build artifacts during file traversal.

```mermaid
graph TD
    subgraph "Code Entity Space"
    WSI["WorkspaceSearchIndex.ts:WorkspaceSearchIndex"]
    FFF["fff-node:FileFinder"]
    WE["WorkspaceEntries.ts:WorkspaceEntries"]
    IP["IgnorePatterns.ts:parseIgnoreFile"]
    end

    WSI --> FFF
    WE --> IP
    WE --> WSI

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 3: Workspace search indexing and file system traversal.*

Sources: `apps/server/src/workspace/WorkspaceSearchIndex.ts`, `apps/server/src/workspace/WorkspaceEntries.ts`, `apps/server/src/workspace/IgnorePatterns.ts`

---

## 5. Database Maintenance & SQLite Client

Effect-based SQLite operations are managed via a custom client wrapper around `node:sqlite`.

### SQLite Client Architecture
- **`nodeSqliteClient.ts`**: Located in `packages/shared/src/nodeSqliteClient.ts`, this module provides an Effect `SqlClient` wrapper optimized for Node.js built-in SQLite (`node:sqlite`).
- **Connection Modes & WAL**: Enforces Write-Ahead Logging (`WAL` mode) and supports optional separate reader workers (`readerWorker`) and checkpoint workers (`checkpointWorker`) [packages/shared/src/nodeSqliteClient.ts:37-39]().
- **Lock Wait Observability**: Traces concurrent transaction lock contention, injecting OpenTelemetry span attributes such as `db.connection`, `db.lock_wait_ms`, and `db.lock_owner_at_start.name` [packages/shared/src/nodeSqliteClient.ts:78-97]().

Sources: `packages/shared/src/nodeSqliteClient.ts`, `packages/shared/src/nodeSqliteClient.test.ts`

---

# Page: Shared Packages

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)

</details>



The `t3code` monorepo contains shared packages providing common type definitions, schema validations, and utilities used consistently across the web, server, desktop, and mobile applications [packages/contracts/src/index.ts:1-74](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84](). These packages serve as the contract boundary and utility base between frontend, backend, and external AI providers, assuring type safety and coherent data structures throughout the ecosystem [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:1-125]().

For detailed documentation about specific contracts, see [Contracts Package](#6.1). For shared utilities and client-side runtime, see [Shared Utilities & Client Runtime](#6.2). For AI agent protocol bridges, see [Effect-ACP & Codex App Server Packages](#6.3).

---

## Purpose and Scope

The shared packages support three core goals:

1. **Type Safety and Validation**: They define TypeScript types and robust `effect/Schema` validators for domain entities, commands, events, and APIs [packages/contracts/src/server.ts:31-74]().
2. **Contract Enforcement**: They act as a shared protocol layer ensuring consistent communication formats between clients, servers, and third-party providers [packages/contracts/src/index.ts:65-74]().
3. **Cross-Platform Utility & Code Reuse**: They provide common logic such as connection supervision, shell/process utilities [packages/shared/src/shell.ts:79-124](), configuration schema parsing, and observability wrappers.

Sources: [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:79-124](), [packages/contracts/src/index.ts:65-74]()

---

## Package Architecture

The monorepo organizes shared packages hierarchically, each serving distinct roles while building on the Effect ecosystem for functional programming, schema validation, and dependency management [packages/contracts/src/index.ts:1-5](), [packages/shared/src/shell.ts:6-16]().

Title: Shared Package Dependency Flow
```mermaid
graph TD
    subgraph "External"
      Effect["effect"]
    end

    subgraph "Shared Packages"
      Contracts["@t3tools/contracts"]
      Shared["@t3tools/shared"]
      ClientRuntime["@t3tools/client-runtime"]
      ACP["effect-acp"]
      CodexAppServer["effect-codex-app-server"]
    end

    subgraph "Applications"
      Web["apps/web"]
      Server["apps/server"]
      Desktop["apps/desktop"]
      Mobile["apps/mobile"]
    end
    
    Effect --> Contracts
    Effect --> ACP
    Effect --> CodexAppServer

    Contracts --> Shared
    Shared --> ClientRuntime
    
    ClientRuntime --> Web
    ClientRuntime --> Desktop
    ClientRuntime --> Mobile
    
    Shared --> Server
    Shared --> Web
    Shared --> Desktop
    
    ACP --> Server
    CodexAppServer --> Server
```
Sources: [packages/contracts/src/index.ts:1-74](), [packages/shared/src/shell.ts:1-125](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Workspace Configuration

All shared packages use `pnpm` workspace protocol for local inter-package dependencies.

| Package Name | Primary Purpose | Core Technologies |
|---|---|---|
| `@t3tools/contracts` | Source of truth for schemas and API boundaries | `effect/Schema` [packages/contracts/src/index.ts:1-74]() |
| `@t3tools/shared` | Cross-layer utilities (Git integration, shell, logging) | `effect/Context`, `effect/Layer` [packages/shared/src/shell.ts:119-124]() |
| `@t3tools/client-runtime` | Client-side state synchronization, connection supervision, and RPC session management | State atoms, RPC client [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]() |
| `effect-acp` | Agent Control Protocol implementation | JSON-RPC, `effect/Schema` [packages/contracts/src/index.ts:6-6]() |
| `effect-codex-app-server` | Codex App Server protocol bridging | JSON-RPC, `effect/Schema` [packages/contracts/src/index.ts:55-55]() |

Sources: [packages/contracts/src/index.ts:1-74](), [packages/shared/src/shell.ts:119-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Package Content Overview

### Contracts Package (`@t3tools/contracts`)

This package defines the canonical system validation boundary using `effect/Schema` [packages/contracts/src/server.ts:31-74](). Highlights include strongly-typed identifiers, runtime/settings models (`ServerSettings`, `ServerProvider`), orchestration command/event types, VCS types, and terminal/IPC schemas [packages/contracts/src/index.ts:15-32]().

Sources: [packages/contracts/src/index.ts:15-32](), [packages/contracts/src/server.ts:31-74]()

### Shared Utilities & Client Runtime (`@t3tools/shared` and `@t3tools/client-runtime`)

The `@t3tools/shared` package provides cross-platform logic and utilities such as process spawning resolvers (`SpawnExecutableResolution`) and login shell environment capture (`readEnvironmentFromLoginShell`) [packages/shared/src/shell.ts:73-124](). The `@t3tools/client-runtime` package builds upon these to handle connection lifecycle management, WebSocket RPC sessions, and environment shell/thread state synchronization [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]().

Sources: [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

### Effect-ACP & Codex App Server Packages (`effect-acp`, `effect-codex-app-server`)

These packages implement AI agent communication protocols:
- `effect-acp`: Implements the Agent Control Protocol (ACP), a JSON-RPC-over-stdio schema-first protocol for standardized agent communication layers [packages/contracts/src/index.ts:6-6]().
- `effect-codex-app-server`: Provides schema-first API generation and client/server interfaces to bridge the T3 backend server to the external Codex AI agent stack [packages/contracts/src/index.ts:55-55]().

Sources: [packages/contracts/src/index.ts:6-6](), [packages/contracts/src/index.ts:55-55]()

---

## Integration with Consumer Applications

### Code Entity Associations

Title: Contracts and Shared Utilities Code Mapping
```mermaid
graph LR
    subgraph "Contracts [@t3tools/contracts]"
        ServerProvider["ServerProvider"]
        ServerSettings["ServerSettings"]
    end

    subgraph "Shared Utilities [@t3tools/shared]"
        SpawnResolution["SpawnExecutableResolution"]
        ShellEnv["readEnvironmentFromLoginShell"]
    end

    subgraph "Client Runtime [@t3tools/client-runtime]"
        DesktopShellEnv["DesktopShellEnvironment"]
    end

    ServerProvider --> DesktopShellEnv
    ServerSettings --> DesktopShellEnv
    SpawnResolution --> ShellEnv
```
Sources: [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Child Pages for Details

- **Contracts Package (#6.1)** — Detailed schema definitions for IPC, WebSocket Effect RPC, orchestration commands/events, Git/VCS types, keybindings, provider runtime states, terminal contracts, settings, environment and auth models [packages/contracts/src/index.ts:1-74](), [packages/contracts/src/server.ts:31-74]().
- **Shared Utilities & Client Runtime (#6.2)** — In-depth coverage of cross-application utilities such as Git helper functions, shell/process utilities (`SpawnExecutableResolution`), settings parsing helpers, JSON/YAML schema utilities, observability mechanisms, and client-runtime state atoms [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]().
- **Effect-ACP & Codex App Server Packages (#6.3)** — Documentation on `effect-acp` and `effect-codex-app-server` integration, schema-first API generation, JSON-RPC communication over stdio, and runtime bridging [packages/contracts/src/index.ts:6-55]().

Sources: [packages/contracts/src/index.ts:1-74](), [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

# Page: Contracts Package

# Contracts Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



## Purpose and Scope

The Contracts Package (`packages/contracts`) provides shared, rigorously defined schemas and typed interfaces that underpin the entire T3Code system’s communication and data modeling. It centralizes domain types, JSON validation schemas, and RPC protocol contracts to enforce consistency and type safety across client (web, desktop, mobile) and server boundaries [packages/contracts/src/git.ts:1-25](), [packages/contracts/src/server.ts:1-50]().

The package is foundational for orchestrating inter-process communication (IPC), WebSocket Effect RPC effects (`rpc.ts`), orchestration-v2 domain models (`orchestrationV2.ts`), Git/VCS integration (`git.ts`), keybinding configuration, provider runtime abstractions, terminal session data, user and app settings, and environment/authentication models [packages/contracts/src/git.ts:107-139](), [packages/contracts/src/server.ts:63-141](), [packages/contracts/src/orchestrationV2.ts:1-50]().

- **Shared Schemas and Types** — Central type definitions and schema validation for all major domain objects and protocol payloads, using the Effect Schema library for runtime validation coupled with static type inference [packages/contracts/src/git.ts:1-12](), [packages/contracts/src/server.ts:1-18]().
- **IPC and WebSocket Effect RPC Contracts** — Strictly typed schemas describing wire formats for native integration APIs (`NativeApi`), WebSocket RPC methods (`WS_METHODS`, `ORCHESTRATION_V2_WS_METHODS`), and local IPC [packages/contracts/src/git.ts:109-152](), [packages/contracts/src/rpc.ts:1-50](), [apps/server/src/ws.ts:50-104]().
- **Orchestration-V2, Git/VCS, and Terminal Models** — Domain command (`OrchestrationV2Command`), event (`OrchestrationV2DomainEvent`), thread (`OrchestrationV2AppThread`), and VCS result structures [packages/contracts/src/git.ts:18-105](), [packages/contracts/src/orchestrationV2.ts:1-120]().
- **Keybindings and Provider Runtime** — Declarative keybinding rule syntax, provider instance states, models, and skill definitions [packages/contracts/src/server.ts:32-151]().
- **Settings and Environment Models** — Configuration schemas (`ServerSettings`, `ClientSettingsSchema`) governing user preferences, editor integrations, environment modes/states, and authentication info [packages/contracts/src/server.ts:56-79](), [packages/contracts/src/settings.ts:1-55]().
- **Schema Validation Boundary** — Contracts act as the canonical boundary between transmitted JSON and in-memory domain objects, providing runtime assurances, forward compatibility, and error containment [packages/contracts/src/server.test.ts:134](), [apps/server/src/serverSettings.ts:123-139]().

Sources: [packages/contracts/src/git.ts:1-139](), [packages/contracts/src/server.ts:1-79](), [packages/contracts/src/settings.ts:1-55](), [packages/contracts/src/orchestrationV2.ts:1-50](), [packages/contracts/src/server.test.ts:134](), [apps/server/src/serverSettings.ts:123-139]()

---

## High-level Contracts Architecture

The following diagram illustrates the layering and dependency flow within the `contracts` package, bridging natural language domain concepts to concrete code entities in `packages/contracts`.

### Diagram: Contracts Dependency and Layering

```mermaid
graph TB
    subgraph "Base_Schema_Layer"
        BrandedId["baseSchemas.ts:BrandedId"]
    end
    
    subgraph "Domain_Schemas"
        OrchDomain["orchestrationV2.ts:OrchestrationV2Command"]
        GitDomain["git.ts:VcsStatusResult"]
        ServerDomain["server.ts:ServerConfig"]
        EditorDomain["editor.ts:EditorId"]
        SettingsDomain["settings.ts:ServerSettings"]
    end
    
    subgraph "Protocol_Layer"
        ProtocolLayer["rpc.ts:WS_METHODS & ipc.ts:NativeApi"]
    end
    
    subgraph "Consumers"
        ServerApp["apps/server:Orchestrator"]
        WebApp["apps/web:ChatView"]
        DesktopApp["apps/desktop:Electron"]
    end
    
    BrandedId --> OrchDomain
    BrandedId --> GitDomain
    BrandedId --> ServerDomain
    BrandedId --> EditorDomain
    BrandedId --> SettingsDomain
    
    OrchDomain --> ProtocolLayer
    GitDomain --> ProtocolLayer
    ServerDomain --> ProtocolLayer
    EditorDomain --> ProtocolLayer
    SettingsDomain --> ProtocolLayer
    
    ProtocolLayer --> WebApp
    ProtocolLayer --> ServerApp
    ProtocolLayer --> DesktopApp
```

Sources: [packages/contracts/src/baseSchemas.ts:1-20](), [packages/contracts/src/git.ts:1-139](), [packages/contracts/src/server.ts:1-31](), [packages/contracts/src/settings.ts:1-55](), [packages/contracts/src/editor.ts:1-177](), [packages/contracts/src/orchestrationV2.ts:1-50]()

---

## IPC and WebSocket Effect RPC Contracts

### NativeApi Interface and DesktopBridge

The `NativeApi` is the core IPC boundary interface shared between frontend components (web, desktop renderer) and their host environment. Communication flows over WebSocket Effect RPC defined via `rpc.ts` and consumed in `apps/server/src/ws.ts` [packages/contracts/src/rpc.ts:1-100](), [apps/server/src/ws.ts:50-104]().

| Subsystem     | Key Methods / Schemas                             | Code / Module Reference                      |
|---------------|----------------------------------------------------|----------------------------------------------|
| Git VCS       | `VcsStatusInput`, `GitRunStackedActionInput`       | [packages/contracts/src/git.ts:109-139]()    |
| Server Config | `ServerProvider`, `ServerConfigIssue`, `ServerConfig` | [packages/contracts/src/server.ts:32-51]()   |
| Editor Launch | `LaunchEditorInput`, `EditorId`, `buildRemoteOpenUrl` | [packages/contracts/src/editor.ts:163-204]() |
| RPC Methods   | `WS_METHODS`, `ORCHESTRATION_V2_WS_METHODS`, `rpc.ts` | [packages/contracts/src/rpc.ts:1-225](), [apps/server/src/ws.ts:50-104]() |

### Diagram: RPC Validation and Execution Flow

```mermaid
graph LR
    Client["packages/client-runtime:server.ts"] -->|JSON Payload| ServerWs["apps/server:ws.ts"]
    ServerWs -->|Schema.decodeUnknownSync| Contract["packages/contracts:rpc.ts"]
    Contract -->|Validated Command| Orch["apps/server/Orchestrator.ts:Orchestrator"]
    Orch -->|Domain Event| Proj["apps/server/ProjectionStore.ts:ProjectionStoreV2"]
```

Sources: [packages/contracts/src/git.ts:109-139](), [packages/contracts/src/server.ts:32-51](), [packages/contracts/src/rpc.ts:1-225](), [apps/server/src/ws.ts:50-104](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-50](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-50]()

---

## Orchestration-V2 Domain Types and Schemas

Orchestration-v2 contracts (`orchestrationV2.ts`) define the primary command, event, and projection data shapes that govern AI interactions, turn executions, and thread lifetimes:

- **`OrchestrationV2Command` / `OrchestrationV2ServerCommand`** — Strongly typed commands dispatched from client UIs or internal workers (e.g. `thread.create`, `message.dispatch`, `thread.fork`) [packages/contracts/src/orchestrationV2.ts:1-100](), [apps/server/src/orchestration-v2/Orchestrator.ts:35-41]().
- **`OrchestrationV2AppThread`** — Represents thread meta-structures, including lineage, parent-child subagent relations (`isListedThreadLineage`), and environment bindings [packages/contracts/src/orchestrationV2.ts:116-178]().
- **`OrchestrationV2TurnItem`** — Granular atomic turn items representing user messages, tool activities, tool outputs, and assistant model responses.

Sources: [packages/contracts/src/orchestrationV2.ts:1-192](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-85](), [apps/server/src/orchestration-v2/ProjectionStore.ts:35-50]()

---

## Git and VCS Integration Contracts

Git contracts model the state and operations around Git repositories and VCS activities:

- `VcsStatusResult` / `VcsStatusInput` — Convey working tree status, upstream relations, and active pull request metadata [packages/contracts/src/git.ts:109-112]().
- `GitStackedAction` — Enumerates complex multi-step workflows like `commit`, `push`, `create_pr`, `commit_push`, and `commit_push_pr` [packages/contracts/src/git.ts:18-24]().
- `GitRunStackedActionInput` — Specifies action parameters, including target `cwd`, optional `commitMessage`, `featureBranch` flags, and `filePaths` selection [packages/contracts/src/git.ts:126-139]().

Sources: [packages/contracts/src/git.ts:18-139](), [packages/contracts/src/git.test.ts:64]()

---

## Provider Runtime, Terminal, and Keybindings Contracts

Server configuration and provider runtime contracts define robust types for provider instances, tool activity metadata, and model selections [packages/contracts/src/server.ts:32-151](), [packages/contracts/src/providerRuntime.ts:1-50]().

- **`ServerConfigIssue`** — Union type capturing configuration problems such as malformed keybindings or invalid entries, allowing graceful degradation without crashing older clients [packages/contracts/src/server.ts:32-47]().
- **`ServerProviderAuth`** — Models authentication states (`authenticated`, `unauthenticated`, `unknown`), user email, and organization scoping [packages/contracts/src/server.ts:56-79]().
- **`ServerProviderSkill`** — Declares agent capabilities, paths, user invocation rules, and visibility flags [packages/contracts/src/server.ts:120-141]().

Sources: [packages/contracts/src/server.ts:32-151](), [packages/contracts/src/server.test.ts:134]()

---

## Settings, Environment, and Auth Models

Application-wide and user-specific configuration schemas govern user preferences, editor integration metadata, and remote access protocols [packages/contracts/src/server.ts:1-11](), [packages/contracts/src/editor.ts:1-21](), [packages/contracts/src/settings.ts:1-55]().

- **Settings Schemas** — User and server settings in `settings.ts` utilize granular enumerations such as `TimestampFormat`, `DiffLayout`, and `SidebarProjectSortOrder` [packages/contracts/src/settings.ts:55-125]().
- **Editor Integration Definitions** — The `EDITORS` array and `EditorId` schema enumerate supported IDEs (Cursor, VS Code, Zed, JetBrains suite), defining their CLI command names and launch styles [packages/contracts/src/editor.ts:4-164]().
- **Forward Compatibility Design** — Schemas use forward-compatible decoding patterns (such as `ForwardCompatibleArray`, `ForwardCompatibleNullable`, or fallback decoding) so that newer server fields or unrecognized provider states do not break older client runtimes [packages/contracts/src/server.ts:51](), [packages/contracts/src/server.test.ts:134](), [packages/contracts/src/baseSchemas.ts:14-21]().

Sources: [packages/contracts/src/server.ts:1-11](), [packages/contracts/src/settings.ts:55-125](), [packages/contracts/src/editor.ts:4-164](), [packages/contracts/src/baseSchemas.ts:14-21](), [packages/contracts/src/server.test.ts:134]()

---

# Summary

The Contracts Package serves as the type-safety backbone of T3Code. By leveraging Effect Schema for runtime validation, branded identifiers, and forward-compatible decoding rules, it guarantees consistent data interchange across WebSocket RPC, IPC bridges, and client-server boundaries [packages/contracts/src/git.ts:1-25](), [packages/contracts/src/server.ts:32-51](), [packages/contracts/src/server.test.ts:134]().

---

# References

- `packages/contracts/src/git.ts`
- `packages/contracts/src/server.ts`
- `packages/contracts/src/settings.ts`
- `packages/contracts/src/rpc.ts`
- `packages/contracts/src/editor.ts`
- `packages/contracts/src/baseSchemas.ts`
- `packages/contracts/src/git.test.ts`
- `packages/contracts/src/server.test.ts`
- `apps/server/src/ws.ts`
- `apps/server/src/serverSettings.ts`
- `packages/contracts/src/orchestrationV2.ts`

Sources:  
[packages/contracts/src/git.ts:1-139](),  
[packages/contracts/src/server.ts:1-151](),  
[packages/contracts/src/settings.ts:1-173](),  
[packages/contracts/src/rpc.ts:1-225](),  
[packages/contracts/src/editor.ts:1-214](),  
[packages/contracts/src/baseSchemas.ts:1-20](),  
[packages/contracts/src/git.test.ts:1-64](),  
[packages/contracts/src/server.test.ts:134](),  
[apps/server/src/ws.ts:50-104](),  
[apps/server/src/serverSettings.ts:123-139](),  
[packages/contracts/src/orchestrationV2.ts:1-192]()

---

# Page: Shared Utilities & Client Runtime

# Shared Utilities & Client Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/shell/DesktopShellEnvironment.test.ts](apps/desktop/src/shell/DesktopShellEnvironment.test.ts)
- [apps/desktop/src/shell/DesktopShellEnvironment.ts](apps/desktop/src/shell/DesktopShellEnvironment.ts)
- [apps/mobile/deps/README.md](apps/mobile/deps/README.md)
- [apps/mobile/src/features/threads/useSidebarRowThreadKey.ts](apps/mobile/src/features/threads/useSidebarRowThreadKey.ts)
- [apps/mobile/src/lib/enrichedLinkPresentation.test.ts](apps/mobile/src/lib/enrichedLinkPresentation.test.ts)
- [apps/mobile/src/lib/enrichedLinkPresentation.ts](apps/mobile/src/lib/enrichedLinkPresentation.ts)
- [apps/mobile/src/lib/markdownDetails.test.ts](apps/mobile/src/lib/markdownDetails.test.ts)
- [apps/mobile/src/lib/markdownDetails.ts](apps/mobile/src/lib/markdownDetails.ts)
- [apps/mobile/src/lib/markdownDocument.ts](apps/mobile/src/lib/markdownDocument.ts)
- [apps/mobile/src/lib/markdownHtml.test.ts](apps/mobile/src/lib/markdownHtml.test.ts)
- [apps/mobile/src/lib/markdownInlineFileLinks.test.ts](apps/mobile/src/lib/markdownInlineFileLinks.test.ts)
- [apps/mobile/src/native/EnrichedMarkdownText.tsx](apps/mobile/src/native/EnrichedMarkdownText.tsx)
- [apps/mobile/src/native/SelectableMarkdownText.types.ts](apps/mobile/src/native/SelectableMarkdownText.types.ts)
- [apps/mobile/src/native/useEnrichedLinkVariants.ts](apps/mobile/src/native/useEnrichedLinkVariants.ts)
- [apps/server/src/orchestration-v2/ThreadStream.ts](apps/server/src/orchestration-v2/ThreadStream.ts)
- [apps/server/src/orchestration-v2/boundedSnapshotTransport.test.ts](apps/server/src/orchestration-v2/boundedSnapshotTransport.test.ts)
- [apps/server/src/orchestration-v2/http.ts](apps/server/src/orchestration-v2/http.ts)
- [apps/server/src/os-jank.test.ts](apps/server/src/os-jank.test.ts)
- [apps/server/src/os-jank.ts](apps/server/src/os-jank.ts)
- [evals/mcp-tool-use/cases/file-links.ndjson](evals/mcp-tool-use/cases/file-links.ndjson)
- [packages/client-runtime/src/environment/descriptor.ts](packages/client-runtime/src/environment/descriptor.ts)
- [packages/client-runtime/src/rpc/client.test.ts](packages/client-runtime/src/rpc/client.test.ts)
- [packages/client-runtime/src/rpc/client.ts](packages/client-runtime/src/rpc/client.ts)
- [packages/client-runtime/src/rpc/http.ts](packages/client-runtime/src/rpc/http.ts)
- [packages/client-runtime/src/state/boundedThreadSnapshotHttp.test.ts](packages/client-runtime/src/state/boundedThreadSnapshotHttp.test.ts)
- [packages/client-runtime/src/state/boundedThreadSnapshotHttp.ts](packages/client-runtime/src/state/boundedThreadSnapshotHttp.ts)
- [packages/client-runtime/src/state/entities.test.ts](packages/client-runtime/src/state/entities.test.ts)
- [packages/client-runtime/src/state/environmentHttpAuth.test.ts](packages/client-runtime/src/state/environmentHttpAuth.test.ts)
- [packages/client-runtime/src/state/environmentHttpAuth.ts](packages/client-runtime/src/state/environmentHttpAuth.ts)
- [packages/client-runtime/src/state/models.ts](packages/client-runtime/src/state/models.ts)
- [packages/client-runtime/src/state/pullRequestDiffHttp.ts](packages/client-runtime/src/state/pullRequestDiffHttp.ts)
- [packages/client-runtime/src/state/session.ts](packages/client-runtime/src/state/session.ts)
- [packages/client-runtime/src/state/shellSnapshotHttp.ts](packages/client-runtime/src/state/shellSnapshotHttp.ts)
- [packages/client-runtime/src/state/threadExecution.test.ts](packages/client-runtime/src/state/threadExecution.test.ts)
- [packages/client-runtime/src/state/threadExecution.ts](packages/client-runtime/src/state/threadExecution.ts)
- [packages/client-runtime/src/state/threadHistoryHttp.ts](packages/client-runtime/src/state/threadHistoryHttp.ts)
- [packages/client-runtime/src/state/threadShell.test.ts](packages/client-runtime/src/state/threadShell.test.ts)
- [packages/client-runtime/src/state/threadShell.ts](packages/client-runtime/src/state/threadShell.ts)
- [packages/client-runtime/src/state/threadSnapshotHttp.ts](packages/client-runtime/src/state/threadSnapshotHttp.ts)
- [packages/client-runtime/src/state/threads-atoms.test.ts](packages/client-runtime/src/state/threads-atoms.test.ts)
- [packages/client-runtime/src/state/threads-sync.test.ts](packages/client-runtime/src/state/threads-sync.test.ts)
- [packages/client-runtime/src/state/threads.ts](packages/client-runtime/src/state/threads.ts)
- [packages/contracts/src/environmentHttp.ts](packages/contracts/src/environmentHttp.ts)
- [packages/contracts/src/model.ts](packages/contracts/src/model.ts)
- [packages/shared/src/inlineSkills.test.ts](packages/shared/src/inlineSkills.test.ts)
- [packages/shared/src/inlineSkills.ts](packages/shared/src/inlineSkills.ts)
- [packages/shared/src/markdownLinks.test.ts](packages/shared/src/markdownLinks.test.ts)
- [packages/shared/src/markdownLinks.ts](packages/shared/src/markdownLinks.ts)
- [packages/shared/src/markdownListIndentation.ts](packages/shared/src/markdownListIndentation.ts)
- [packages/shared/src/markdownOrderedListNumbers.ts](packages/shared/src/markdownOrderedListNumbers.ts)
- [packages/shared/src/markdownPipeline.test.ts](packages/shared/src/markdownPipeline.test.ts)
- [packages/shared/src/markdownPipeline.ts](packages/shared/src/markdownPipeline.ts)
- [packages/shared/src/model.test.ts](packages/shared/src/model.test.ts)
- [packages/shared/src/model.ts](packages/shared/src/model.ts)
- [packages/shared/src/shell.test.ts](packages/shared/src/shell.test.ts)
- [packages/shared/src/shell.ts](packages/shared/src/shell.ts)
- [packages/shared/src/threadFindText.test.ts](packages/shared/src/threadFindText.test.ts)
- [packages/shared/src/threadFindText.ts](packages/shared/src/threadFindText.ts)

</details>



## Purpose and Scope

This page covers shared utilities used across client and server applications within the T3Code system. These utilities abstract common logic such as Git helpers, process and shell environment handling, configuration parsing (JSON/YAML), observability instrumentation, and branding assets. Additionally, the page covers the `client-runtime` package which manages client state atoms, the RPC client for server communication, and orchestration of work log presentation and operations.

The scope includes:

- Shared shell and OS utilities for environment synchronization and command resolution (`[packages/shared/src/shell.ts:1-219]()`).
- Git and source control helpers for branch naming and remote URL normalization (`[packages/shared/src/git.ts:1-211]`).
- Secure asset access management and project favicon resolution (`[apps/server/src/assets/AssetAccess.ts:1-190]`, `[apps/server/src/project/ProjectFaviconResolver.ts:1-188]()`).
- Settings parsing and synchronization logic between server and client (`[packages/shared/src/serverSettings.ts]()`).
- JSON/YAML schema parsing utilities for lenient config reading (`[packages/shared/src/schemaJson.ts:1-105]`, `[packages/shared/src/schemaYaml.ts:1-19]()`).
- Markdown pipelines and link normalization utilities (`[packages/shared/src/markdownPipeline.ts:1-50]`, `[packages/shared/src/markdownLinks.ts:1-100]()`).
- Observability support including tracing and logging helpers (`[packages/shared/src/observability.ts:1-40]()`).
- The `client-runtime` package's reactive state management for threads (`[packages/client-runtime/src/state/threads.ts:1-179]()`), scheduler infrastructure (`[packages/client-runtime/src/state/runtime.ts:1-192]()`), and RPC client implementations (`[packages/client-runtime/src/rpc/client.ts:1-185]()`).

Key consumers include the server backend, desktop/Electron app, web frontend, and mobile app, all relying on these shared abstractions for consistency and DRY code.

Sources:  
[apps/server/src/os-jank.ts:1-125](), [packages/shared/src/shell.ts:1-219](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:1-206](), [packages/shared/src/git.ts:1-211](), [apps/server/src/assets/AssetAccess.ts:1-190](), [apps/server/src/project/ProjectFaviconResolver.ts:1-188](), [packages/client-runtime/src/state/threads.ts:1-179](), [packages/client-runtime/src/state/runtime.ts:1-192](), [packages/client-runtime/src/rpc/client.ts:1-185](), [packages/shared/src/schemaJson.ts:1-105](), [packages/shared/src/schemaYaml.ts:1-19](), [packages/shared/src/observability.ts:1-40](), [packages/shared/src/markdownPipeline.ts:1-50](), [packages/shared/src/markdownLinks.ts:1-100]()

---

## Shell and OS Utilities

T3Code must run processes like Git from GUI environments (Electron, server process, remote agent runtimes) which often lack expected shell environment variables (e.g., `PATH`, `SSH_AUTH_SOCK`). Shared shell utilities provide reliable environment harvesting and command resolution primitives.

### Shell Environment Synchronization

The core logic to retrieve correct environment variables from the user's login shell is implemented in `packages/shared/src/shell.ts`. Key functions include:

- **`readPathFromLaunchctl(execFile)`**: Reads the system `PATH` via `/bin/launchctl` on macOS when login shells are unavailable (`[packages/shared/src/shell.ts:157-170]()`).  
- **`listLoginShellCandidates(platform, shell, userShell)`**: Builds a prioritized list of shell binaries to probe using environment shell variables, user login shell from node's `os.userInfo().shell`, and platform defaults (`[packages/shared/src/shell.ts:136-155]()`).  
- **`mergePathEntries(preferredPath, inheritedPath, platform)`**: Merges path entries from the login shell environment and inherited process environment, respecting duplicates and platform delimiters (`[packages/shared/src/shell.ts:172-194]()`).
- **`resolveSpawnExecutableWithNode(command, platform, env)`**: Resolves the full executable path of a command by searching the `PATH` and applying platform-specific suffixes (`[packages/shared/src/shell.ts:72-110]()`).

### Desktop-Specific Shell Environment Probe

The desktop application extends these utilities with the `DesktopShellEnvironment` service (`apps/desktop/src/shell/DesktopShellEnvironment.ts`) that deeply probes environment variables:
- `PATH`
- `SSH_AUTH_SOCK` and related SSH agent info
- Locale environment variables (`LANG`, `LC_ALL`)
- Homebrew prefixes (`HOMEBREW_PREFIX`)
- DBUS session address on Linux

It issues different probes like `"login-shell"` commands and `launchctl` queries on macOS, merging discovered values with the current process environment (`[apps/desktop/src/shell/DesktopShellEnvironment.ts:64-206]()`).

### Server Side `fixPath` Effect

On the server side (`apps/server/src/os-jank.ts`), the `fixPath` effect invokes shell environment probes and merges results for POSIX platforms, patching `HOME` if missing via `hydratePosixHome()` and ensuring CLI tools are discoverable when spawned (`[apps/server/src/os-jank.ts:47-105]()`).

### Shell Environment Resolution Pipeline (Code Entity Bridge)

Title: "Shell Environment Resolution Pipeline"

```mermaid
graph TD
    UserShellConfig["UserShellConfig"] --> listLoginShellCandidates["listLoginShellCandidates"]
    GuiAppEnvironment["GuiAppEnvironment"] --> mergePathEntries["mergePathEntries"]
    listLoginShellCandidates --> readEnvironmentFromLoginShell["readEnvironmentFromLoginShell"]
    readEnvironmentFromLoginShell --> mergePathEntries
    mergePathEntries --> resolveSpawnExecutableWithNode["resolveSpawnExecutableWithNode"]

    GuiAppEnvironment --> DesktopShellEnvironment["DesktopShellEnvironment.installIntoProcess"]
    DesktopShellEnvironment --> fixPath["fixPath / hydratePosixPath"]
    fixPath --> resolveSpawnExecutableWithNode
```

Sources:  
[packages/shared/src/shell.ts:72-194](),  
[apps/desktop/src/shell/DesktopShellEnvironment.ts:64-206](),  
[apps/server/src/os-jank.ts:21-105]()

---

## Git and Source Control Helpers

Source control integration relies on shared utilities for consistent Git operations and remote URL parsing (`[packages/shared/src/git.ts:1-211]()`).

### Git Ref and Branch Management

`packages/shared/src/git.ts` implements key helpers:

- **`sanitizeBranchFragment(fragment: string)`**: Cleans a string fragment into a valid Git branch component by removing quotes and control characters (`[packages/shared/src/git.ts:26-42]()`).
- **`sanitizeFeatureBranchName(name: string)`**: Prepends the `feature/` prefix and applies sanitation (`[packages/shared/src/git.ts:48-54]()`).
- **`buildTemporaryWorktreeBranchName(projectSlug: string, suffix: string)`**: Creates internal temporary worktree branch names prefixed with `t3code/` (`[packages/shared/src/git.ts:95-105]()`).
- **`normalizeGitRemoteUrl(url: string)`**: Converts SSH, HTTPS, and SCP-like Git URLs to canonical comparable keys (`[packages/shared/src/git.ts:114-144]()`).

Sources:  
[packages/shared/src/git.ts:1-211]()

---

## Markdown Pipeline and Links

The shared package includes a robust markdown parsing and rendering pipeline (`[packages/shared/src/markdownPipeline.ts:1-50]()`) combined with intelligent link normalization utilities (`[packages/shared/src/markdownLinks.ts:1-100]()`).

### Markdown Pipeline
- Integrates `remark-parse`, `remark-gfm`, and custom AST transformers to support GitHub alerts, task lists, and Windows path preservation in prose (`[packages/shared/src/markdownPipeline.ts:12-35]()`).
- Manages color-scheme sources on images (`moveColorSchemeSourcesToImage`) and standalone image blocks (`[packages/shared/src/markdownPipeline.ts:52-160]()`).

### Link and File Path Resolution
- **`inlineCodeFilePathCandidate(codeText)`**: Inspects inline code spans to determine if they represent file paths or code symbols, avoiding false positives on hostnames or model names (`[packages/shared/src/markdownLinks.ts:178-217]()`).
- **`parseMarkdownFileLink(href)`**: Resolves markdown link destinations into workspace-relative or absolute file paths, supporting line/column suffixes (`[packages/shared/src/markdownLinks.ts:1-60]()`).

Sources:  
[packages/shared/src/markdownPipeline.ts:1-172](),  
[packages/shared/src/markdownLinks.ts:1-241]()

---

## Asset Access and Branding

Shared utilities manage secure file and asset access as well as branding injection.

### Secure Asset Serving

The `AssetAccess.ts` utility (`apps/server/src/assets/AssetAccess.ts`) manages issuance and resolution of signed asset tokens that authorize client access to local files, project attachments, and favicons:
- **Token minting** supports expiration (default ~1 hour) permitting secure URLs for local assets (`[apps/server/src/assets/AssetAccess.ts:37-57]()`).
- **Preview validation** restricts file types eligible for media previews using defined extension sets (`[apps/server/src/assets/AssetAccess.ts:12-24]()`).
- **Path canonicalization** performs symlink resolution to bind tokens strictly to real files on disk (`[apps/server/src/assets/AssetAccess.ts:105-145]()`).

### Project Favicon Resolution

Project favicons are resolved by the `ProjectFaviconResolver` service (`apps/server/src/project/ProjectFaviconResolver.ts`), scanning manual overrides, `t3.json` files (`[packages/shared/src/t3ProjectFile.ts]()`), HTML link tags, and well-known paths. The resolver caches results up to 500 entries (`[apps/server/src/project/ProjectFaviconResolver.ts:20-90]()`).

Sources:  
[apps/server/src/assets/AssetAccess.ts:1-190](),  
[apps/server/src/project/ProjectFaviconResolver.ts:1-188]()

---

## Settings Parsing and Synchronization

T3Code settings are separated into server-based authoritative settings (`[packages/shared/src/serverSettings.ts]()`) and client-local settings with synchronization primitives.

- **Client Settings Persistence**: Client persists local settings using sequence snapshots and queues patch applications (`[apps/web/src/hooks/useSettings.ts:1-194]()`).
- **Shared Server-Client Settings Synchronization**: `packages/client-runtime/src/state/sharedSettings.ts` defines and synchronizes server settings relevant to clients (`[packages/client-runtime/src/state/sharedSettings.ts:1-24]()`).

Sources:  
[packages/shared/src/serverSettings.ts](),  
[apps/web/src/hooks/useSettings.ts:1-194](),  
[packages/client-runtime/src/state/sharedSettings.ts:1-24]()

---

## Schema JSON/YAML Utilities

Lenient parsing of JSON and YAML configurations is implemented with validation against Effect Schemas.

- **`decodeJsonResult(schema, input)`**: Parses a JSON string and validates it with provided Effect Schema (`[packages/shared/src/schemaJson.ts:1-105]()`).
- **`parseLenientJsonGetter(input)`**: Preprocesses JSON strings by stripping single line comments, multi-line comments, and trailing commas (`[packages/shared/src/schemaJson.ts:1-105]()`).
- **`decodeYamlResult(schema, input)`**: Parses YAML strings with `js-yaml` and validates against Effect Schema (`[packages/shared/src/schemaYaml.ts:1-19]()`).

Sources:  
[packages/shared/src/schemaJson.ts:1-105](),  
[packages/shared/src/schemaYaml.ts:1-19]()

---

## Observability

Shared observability utilities in `packages/shared/src/observability.ts` provide helpers for enriched tracing and error-safe logging:
- **`safeErrorLogAttributes(error)`**: Extracts safe string attributes from errors for structured logging (`[packages/shared/src/observability.ts:10-30]()`).
- **`withSpan(name, attrs, effect)`**: Wraps Effect computations with tracing spans (`[packages/shared/src/observability.ts:32-40]()`).

Sources:  
[packages/shared/src/observability.ts:1-40]()

---

## Client Runtime Package

The `packages/client-runtime` package contains client-side logic abstracting server communication, state management, and orchestration of UI-aligned representations for threads and work logs.

### State Atoms & Thread Management

- **`makeEnvironmentThreadState(threadId, resumeCache?)`**: Creates an Effect-managed reactive atom holding the state of an environment thread, handling initial snapshot loading, active streaming updates, and caching (`[packages/client-runtime/src/state/threads.ts:164-183]()`).
- **`createAtomCommandScheduler()`**: Manages scheduling strategies (`serial`, `singleFlight`, `latest`) for concurrent command execution across atom registries (`[packages/client-runtime/src/state/runtime.ts:180-192]()`).

### Client Runtime & Thread State Architecture (Code Entity Bridge)

Title: "Client Runtime Thread State Architecture"

```mermaid
graph TD
    UiConsumer["useProjects"] --> makeEnvironmentThreadState["makeEnvironmentThreadState"]
    makeEnvironmentThreadState --> ThreadCache["EnvironmentCacheStore"]
    makeEnvironmentThreadState --> SnapshotLoader["ThreadSnapshotLoader"]
    makeEnvironmentThreadState --> StreamHandler["followStreamInEnvironment"]
    StreamHandler --> ApplyEvent["applyOrchestrationV2ProjectionEvent"]
    
    CommandCaller["useAtomCommand"] --> Sched["createAtomCommandScheduler"]
    Sched --> SerialLane["Serial / SingleFlight / Latest Lanes"]
```

Sources:  
[packages/client-runtime/src/state/threads.ts:164-183](),  
[packages/client-runtime/src/state/runtime.ts:180-192](),  
[apps/web/src/state/entities.ts:1-152]()

### RPC Client (`rpc/client.ts`)

The RPC client wraps unary and streaming Effect-based calls to the orchestration server (`[packages/client-runtime/src/rpc/client.ts:1-185]()`):
- Defines `EnvironmentRpcUnavailableError` for disconnected state (`[packages/client-runtime/src/rpc/client.ts:24-30]()`).
- `RpcPermissionGuard` enforces client-side authorization scopes (`[packages/client-runtime/src/rpc/client.ts:158-177]()`).
- `currentSession()` validates active RPC session availability before dispatching requests (`[packages/client-runtime/src/rpc/client.ts:132-148]()`).

Sources:  
[packages/client-runtime/src/state/threads.ts:1-179](),  
[packages/client-runtime/src/state/runtime.ts:1-192](),  
[packages/client-runtime/src/rpc/client.ts:1-185]()

---

## Orchestration Timing Utilities

The shared utility `formatDuration(ms)` converts millisecond durations into human-readable UI strings, enhancing work log presentation and status displays (`[packages/shared/src/orchestrationTiming.ts:1-20]()`).

Sources:  
[packages/shared/src/orchestrationTiming.ts:1-20]()

---

# Summary

This page documented core shared utility modules and the client-runtime package of T3Code, covering cross-cutting concerns such as shell environment hydration, git helpers, secure asset management, schema parsing, observability, and client thread state orchestration.

Sources:  
[apps/server/src/os-jank.ts:1-125](), [packages/shared/src/shell.ts:1-219](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:1-206](),  
[packages/shared/src/git.ts:1-211](), [apps/server/src/assets/AssetAccess.ts:1-190](), [apps/server/src/project/ProjectFaviconResolver.ts:1-188](),  
[packages/shared/src/schemaJson.ts:1-105](), [packages/shared/src/schemaYaml.ts:1-19](), [packages/shared/src/observability.ts:1-40](),  
[packages/client-runtime/src/state/threads.ts:1-179](), [packages/client-runtime/src/state/runtime.ts:1-192](), [packages/client-runtime/src/rpc/client.ts:1-185](),  
[packages/shared/src/orchestrationTiming.ts:1-20](), [packages/shared/src/markdownPipeline.ts:1-172](), [packages/shared/src/markdownLinks.ts:1-241]()

---

# Page: Effect-ACP & Codex App Server Packages

# Effect-ACP & Codex App Server Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/scripts/acp-mock-agent.ts](apps/server/scripts/acp-mock-agent.ts)
- [apps/server/scripts/acp-replay-agent.ts](apps/server/scripts/acp-replay-agent.ts)
- [apps/server/src/auth/ServerSecretStore.test.ts](apps/server/src/auth/ServerSecretStore.test.ts)
- [apps/server/src/auth/ServerSecretStore.ts](apps/server/src/auth/ServerSecretStore.ts)
- [apps/server/src/observability/DefectReporter.test.ts](apps/server/src/observability/DefectReporter.test.ts)
- [apps/server/src/observability/DefectReporter.ts](apps/server/src/observability/DefectReporter.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts)
- [apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts](apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts)
- [apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs](apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs)
- [apps/server/src/textGeneration/GrokTextGeneration.test.ts](apps/server/src/textGeneration/GrokTextGeneration.test.ts)
- [packages/effect-acp/src/_internal/shared.ts](packages/effect-acp/src/_internal/shared.ts)
- [packages/effect-acp/src/agent.test.ts](packages/effect-acp/src/agent.test.ts)
- [packages/effect-acp/src/agent.ts](packages/effect-acp/src/agent.ts)
- [packages/effect-acp/src/client.test.ts](packages/effect-acp/src/client.test.ts)
- [packages/effect-acp/src/client.ts](packages/effect-acp/src/client.ts)
- [packages/effect-acp/src/compat.ts](packages/effect-acp/src/compat.ts)
- [packages/effect-acp/src/errors.test.ts](packages/effect-acp/src/errors.test.ts)
- [packages/effect-acp/src/errors.ts](packages/effect-acp/src/errors.ts)
- [packages/effect-acp/src/protocol.test.ts](packages/effect-acp/src/protocol.test.ts)
- [packages/effect-acp/src/protocol.ts](packages/effect-acp/src/protocol.ts)
- [packages/effect-acp/src/rpc.ts](packages/effect-acp/src/rpc.ts)
- [packages/provider-acp-registry/src/server/adapter.ts](packages/provider-acp-registry/src/server/adapter.ts)
- [packages/provider-acp-registry/src/server/copilotAcp.ts](packages/provider-acp-registry/src/server/copilotAcp.ts)
- [packages/provider-acp-registry/src/server/devinAcp.ts](packages/provider-acp-registry/src/server/devinAcp.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.test.ts](packages/provider-acp-registry/src/server/kimiAcp.test.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.ts](packages/provider-acp-registry/src/server/kimiAcp.ts)
- [packages/provider-acp/src/server/AcpSessionRuntime.ts](packages/provider-acp/src/server/AcpSessionRuntime.ts)
- [packages/provider-acp/src/server/adapter.ts](packages/provider-acp/src/server/adapter.ts)
- [packages/provider-acp/src/server/runtimeModel.test.ts](packages/provider-acp/src/server/runtimeModel.test.ts)
- [packages/provider-acp/src/server/runtimeModel.ts](packages/provider-acp/src/server/runtimeModel.ts)
- [packages/provider-cursor/src/server/credentialStore.test.ts](packages/provider-cursor/src/server/credentialStore.test.ts)
- [packages/provider-cursor/src/server/credentialStore.ts](packages/provider-cursor/src/server/credentialStore.ts)
- [packages/provider-grok/src/server/acpSupport.ts](packages/provider-grok/src/server/acpSupport.ts)
- [packages/provider-grok/src/server/textGeneration.ts](packages/provider-grok/src/server/textGeneration.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.ts)
- [packages/shared/src/toolActivity.test.ts](packages/shared/src/toolActivity.test.ts)
- [packages/shared/src/toolActivity.ts](packages/shared/src/toolActivity.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



The `effect-acp` (Agent Control Protocol) and `effect-codex-app-server` packages provide the communication infrastructure bridging the T3 backend server with external AI agent runtimes. These packages implement a schema-first JSON-RPC-over-stdio protocol, enabling the T3 server to host and communicate with specialized AI runtimes such as OpenAI's Codex, Cursor, Grok, and Antigravity agent SDKs [packages/effect-acp/src/protocol.ts:1-124](), [packages/provider-acp/src/server/adapter.ts:122-148](), [packages/effect-codex-app-server/src/protocol.ts:1-124]().

## Overview and Purpose

These packages supply a type-safe, Effect-based implementation of standardized protocols foundational for AI agent integration:

- **`effect-acp`**: Implements the Agent Control Protocol supporting session management, elicitation workflows (human-in-the-loop approvals), permissions, and tool execution, providing core reactive runtime abstractions [packages/effect-acp/src/protocol.ts:1-124](), [packages/effect-acp/src/client.ts:59-151]().
- **`effect-codex-app-server`**: Implements a Codex-specific protocol facilitating JSON-RPC communication with the OpenAI Codex app server environment [packages/effect-codex-app-server/src/schema.gen.ts:47-108](), [packages/effect-codex-app-server/src/protocol.ts:1-124]().

Both adopt a schema-first approach, generating TypeScript interfaces and validation logic from upstream protocol definitions to ensure strict type safety and runtime validation.

Sources: [packages/effect-acp/src/protocol.ts:1-124](), [packages/effect-acp/src/client.ts:59-151](), [packages/effect-codex-app-server/src/schema.gen.ts:47-108](), [packages/effect-codex-app-server/src/protocol.ts:1-124]()

---

## Protocol Implementation & Transport Architecture

The core transport mechanism employs JSON-RPC 2.0 messages encoded as newline-delimited JSON (NDJSON) over standard input/output streams (`stdio`). This bidirectional pipe forms the wire protocol between the T3 backend and agent subprocesses.

The implementation leverages:
- Effect concurrency primitives (`Queue`, `Deferred`) to buffer and coordinate message passing [packages/effect-acp/src/protocol.ts:122-136](), [packages/effect-codex-app-server/src/protocol.ts:160-176]().
- `Ref` maps to track pending RPC requests and match incoming responses asynchronously [packages/effect-acp/src/protocol.ts:122-136](), [packages/effect-codex-app-server/src/protocol.ts:160-176]().
- Strict decoding via `effect/Schema` and custom parsers to safely validate inbound JSON messages and handle malformed agent lines [packages/effect-acp/src/protocol.ts:147-163](), [packages/effect-codex-app-server/src/protocol.ts:128-135]().

Two primary protocol builders instantiate these transport layers:
- `makeCodexAppServerPatchedProtocol` [packages/effect-codex-app-server/src/protocol.ts:160-176]()
- `makeAcpPatchedProtocol` [packages/effect-acp/src/protocol.ts:75-117]()

### Protocol Transport Code Entity Mapping

Title: "Protocol Transport and Parsing Architecture"

```mermaid
graph TD
    T3OrchestrationEngine["AcpAdapterV2"]
    ProtocolMaker["makeAcpPatchedProtocol"]
    StrictParser["decodeSessionUpdate"]
    IncomingQueue["incoming"]

    T3OrchestrationEngine --> ProtocolMaker
    ProtocolMaker --> StrictParser
    StrictParser --> IncomingQueue
    StrictParser -- "NDJSON_stdio_stream" --> ExternalAgent["ChildProcessSpawner"]
```

Sources: [packages/effect-codex-app-server/src/protocol.ts:1-176](), [packages/provider-acp/src/server/adapter.ts:1-177](), [packages/effect-acp/src/protocol.ts:75-134]()

---

## Schema Generation and Synchronization

The packages employ automated code generation scripts to maintain in-sync Effect schema types derived from upstream JSON schemas:

- **Upstream Sync**: Protocol JSON specification files are fetched from configured Git references (`UPSTREAM_REF`) via GitHub API [packages/effect-codex-app-server/scripts/generate.ts:15-43]().
- **Manual Overrides**: Custom transformations or non-exposed upstream schemas are defined in `ManualSchemas` [packages/effect-codex-app-server/scripts/generate.ts:68-141]().
- **Code Output**: Generated schemas produce `schema.gen.ts` files validating message payloads at runtime [packages/effect-codex-app-server/src/_generated/schema.gen.ts:1-35]().

### Schema Generation and Wire Decoding Flow

Title: "Schema Generation Pipeline"

```mermaid
sequenceDiagram
    participant Generator as "generate.ts"
    participant GitHubAPI as "GitHub API"
    participant SchemaFile as "schema.gen.ts"
    participant Tests as "schema.test.ts"

    Generator->>GitHubAPI: "Fetch protocol contents at UPSTREAM_REF"
    GitHubAPI-->>Generator: "Raw JSON schema definitions"
    Generator->>SchemaFile: "Write generated Effect schemas"
    Tests->>SchemaFile: "Validate multi-agent and rate limit schemas"
    SchemaFile-->>Tests: "Pass runtime validations"
```

Sources: [packages/effect-codex-app-server/scripts/generate.ts:15-148](), [packages/effect-codex-app-server/src/schema.test.ts:1-50]()

---

## Client Interfaces and Session Management

The `AcpSessionRuntime` and corresponding client services encapsulate the raw protocol layer, exposing agent lifecycle methods including initialization, session creation, prompting, permission approvals, and tool execution [packages/provider-acp/src/server/AcpSessionRuntime.ts:88-158](), [packages/provider-acp/src/server/runtimeModel.ts:39-57]().

### Client Agent Service Code Entity Mapping

Title: "ACP Session Runtime Bridge"

```mermaid
graph TD
    OrchestrationEngine["AcpAdapterV2"]
    AcpClientService["AcpSessionRuntime"]
    AcpProtocol["makeAcpPatchedProtocol"]
    StdioTransport["ChildProcessSpawner"]

    OrchestrationEngine --> AcpClientService
    AcpClientService --> AcpProtocol
    AcpProtocol --> StdioTransport
```

Sources: [packages/provider-acp/src/server/AcpSessionRuntime.ts:1-159](), [packages/effect-codex-app-server/src/protocol.ts:1-77](), [packages/effect-acp/src/protocol.ts:128-135]()

---

## Error Handling and Diagnostics

Both packages implement structured error classes based on Effect's `TaggedError`:
- **Parse Errors**: `CodexAppServerProtocolParseError` and related parse failures capture decoding issues and summarize schema validation problems [packages/effect-codex-app-server/src/errors.ts:1-50](), [packages/effect-acp/src/errors.ts:1-40]().
- **Transport Errors**: Report stream closures, process termination, and communication breakdowns via `CodexAppServerTransportError` and `AcpError` [packages/effect-codex-app-server/src/protocol.ts:137-146](), [packages/effect-acp/src/errors.ts:1-40]().

Sources: [packages/effect-codex-app-server/src/errors.ts:1-50](), [packages/effect-codex-app-server/src/protocol.ts:137-146](), [packages/effect-acp/src/errors.ts:1-40]()

---

# Summary

The `effect-acp` and `effect-codex-app-server` packages form the protocol boundary bridging the T3 server to external AI runtimes via typed, schema-first JSON-RPC-over-stdio transports.

---

# Page: Cloud & Remote Access

# Cloud & Remote Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-relay.yml](.github/workflows/deploy-relay.yml)
- [apps/server/src/binCli.ts](apps/server/src/binCli.ts)
- [apps/server/src/cli/browser.test.ts](apps/server/src/cli/browser.test.ts)
- [apps/server/src/cli/browser.ts](apps/server/src/cli/browser.ts)
- [apps/server/src/outboundHttp.test.ts](apps/server/src/outboundHttp.test.ts)
- [apps/server/src/outboundHttp.ts](apps/server/src/outboundHttp.ts)
- [apps/server/src/preview/PreviewBrowserHost.test.ts](apps/server/src/preview/PreviewBrowserHost.test.ts)
- [apps/server/src/preview/PreviewBrowserHost.ts](apps/server/src/preview/PreviewBrowserHost.ts)
- [apps/web/src/cloud/cloudLinkState.ts](apps/web/src/cloud/cloudLinkState.ts)
- [apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx](apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx)
- [apps/web/src/components/settings/ConnectionsSettings.logic.test.ts](apps/web/src/components/settings/ConnectionsSettings.logic.test.ts)
- [apps/web/src/components/settings/ConnectionsSettings.logic.ts](apps/web/src/components/settings/ConnectionsSettings.logic.ts)
- [apps/web/src/components/settings/ConnectionsSettings.tsx](apps/web/src/components/settings/ConnectionsSettings.tsx)
- [apps/web/src/components/settings/SourceControlSettings.tsx](apps/web/src/components/settings/SourceControlSettings.tsx)
- [docs/internals/remote.md](docs/internals/remote.md)
- [docs/operations/connect-setup.md](docs/operations/connect-setup.md)
- [docs/user/faq.md](docs/user/faq.md)
- [docs/user/remote-access.md](docs/user/remote-access.md)
- [infra/relay/.env.example](infra/relay/.env.example)
- [infra/relay/README.md](infra/relay/README.md)
- [infra/relay/src/Config.ts](infra/relay/src/Config.ts)
- [infra/relay/src/clientConfig.test.ts](infra/relay/src/clientConfig.test.ts)
- [infra/relay/src/clientConfig.ts](infra/relay/src/clientConfig.ts)
- [packages/client-runtime/src/state/auth.ts](packages/client-runtime/src/state/auth.ts)

</details>



T3 Connect provides the cloud infrastructure and authentication layer required to link local development environments with remote clients, such as the T3 Code mobile application or remote browser clients [docs/user/remote-access.md:1-12](). This system enables secure, remote access to workspace runtimes, real-time agent awareness notifications, and managed endpoint allocation [infra/relay/README.md:6-26]().

For detailed deep-dives into each subsystem, see the child pages:
- [Relay Infrastructure](#7.1) — `infra/relay` service, worker runtime entrypoint, database migrations, and managed endpoints.
- [T3 Connect Authentication](#7.2) — Clerk-based authentication, OAuth PKCE flow, and token/DPoP management.
- [SSH & Tailscale Remote Environments](#7.3) — `packages/ssh` and `packages/tailscale` tunnel setup and command execution.

Sources:
[docs/user/remote-access.md:1-12](), [infra/relay/README.md:6-26]()

---

## Relay Infrastructure

The relay service forms the backbone of T3 Connect’s cloud linking capabilities. It brokers and routes traffic securely between remote clients and local environments using managed tunnels via `infra/relay/src/worker.ts` [infra/relay/README.md:6-13](). The relay acts as a trusted authorization broker for environment linking, minting short-lived bootstrap credentials bound to client keys [infra/relay/README.md:15-26]().

Server-side HTTP routing for cloud connect endpoints is implemented in `infra/relay/src/http/Api.ts`, handling operations such as health checks, client APIs, token validation, and managed endpoint provisioning [infra/relay/README.md:31-41](). Agent activity and mobile notifications are coordinated through background queues and publishers in the relay worker runtime [infra/relay/README.md:39-40]().

### Relay & Managed Endpoint Architecture

```mermaid
graph TD
    subgraph "CloudRelayInfrastructure"
        RelayWorker["WorkerEntryPoint (\"infra/relay/src/worker.ts\")"]
        ApiHandler["RelayApiGroup (\"infra/relay/src/http/Api.ts\")"]
    end

    subgraph "EnvironmentManagement"
        ManagedProvider["ManagedEndpointProvider (\"infra/relay/src/environments/ManagedEndpointProvider.ts\")"]
        EnvironmentConnector["EnvironmentConnector (\"infra/relay/src/environments/EnvironmentConnector.ts\")"]
    end

    RelayWorker -->|"Routes"| ApiHandler
    ApiHandler -->|"Provisions"| ManagedProvider
    ApiHandler -->|"Verifies"| EnvironmentConnector

    style CloudRelayInfrastructure fill:none,stroke:#333,stroke-width:2px
    style EnvironmentManagement fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Relay and Managed Endpoint Architecture Binding Cloud Infrastructure to Code Entities*

Sources:  
[infra/relay/README.md:31-41](), [infra/relay/README.md:6-13]()

For comprehensive details on the relay service, database migrations, deployment workflows (`.github/workflows/deploy-relay.yml`), agent activity delivery (APNs/Live Activities), and managed endpoint lifecycle, see [Relay Infrastructure](#7.1).

Sources:
[.github/workflows/deploy-relay.yml:1-52](), [infra/relay/README.md:1-49]()

---

## T3 Connect Authentication

T3 Connect’s authentication system uses Clerk for cloud identity management combined with OAuth PKCE flows and token verification to enable secure CLI authentication across standard environments and headless servers [docs/user/remote-access.md:6-36]().

- **Token & DPoP Management:** The relay verifies client bearer tokens and DPoP proofs via `RelayTokens` and `DpopProofs` modules (`infra/relay/src/auth/RelayTokens.ts`, `infra/relay/src/auth/DpopProofs.ts`) [infra/relay/README.md:41-41]().
- **Environment Authorization:** Client session management and settings are configured in the frontend via components like `ConnectionsSettings` (`apps/web/src/components/settings/ConnectionsSettings.tsx`) [apps/web/src/components/settings/ConnectionsSettings.tsx:170-176]().

### Authentication Flow Architecture

```mermaid
graph LR
    subgraph "AuthenticationAndConnection"
        Connector["EnvironmentConnector (\"infra/relay/src/environments/EnvironmentConnector.ts\")"]
        HttpApi["RelayHttpApi (\"infra/relay/src/http/Api.ts\")"]
        Tokens["RelayTokens (\"infra/relay/src/auth/RelayTokens.ts\")"]
    end

    Connector -->|"Mint/Connect"| HttpApi
    HttpApi -->|"Verify DPoP/Bearer"| Tokens

    style AuthenticationAndConnection fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Authentication and Environment Connection Flow in Relay Service*

Sources:  
[infra/relay/README.md:35-42]()

For full details on JWT templates for relay authorization, desktop redirect allowlists, environment authorization scopes, login/unlink flows, and secret stores, see [T3 Connect Authentication](#7.2).

Sources:
[apps/web/src/components/settings/ConnectionsSettings.tsx:1-176](), [docs/user/remote-access.md:6-36]()

---

## SSH & Tailscale Remote Environments

Beyond managed cloud relay tunnels, T3 Code supports accessing remote environments using native SSH and Tailscale networking [docs/internals/remote.md:1-8]():

- **SSH Integration:** Implemented in `packages/ssh`, handling configuration parsing, tunnel setup, authentication, and remote command execution. Manual targets can be parsed and configured using helpers such as `parseManualDesktopSshTarget` (`apps/web/src/components/settings/ConnectionsSettings.logic.ts`) [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183]().
- **Tailscale Support:** Implemented in `packages/tailscale`, allowing server environments to expose services over secure private Tailscale endpoints without manual VPN or firewall configuration.

This multi-option remote access system gives users flexibility when connecting to development environments behind corporate firewalls, NATs, or on remote servers [docs/user/remote-access.md:67-119]().

For technical details about tunnel management, SSH config parsing, authentication flow, desktop SSH/WSL environments, and server exposure protocols, see [SSH & Tailscale Remote Environments](#7.3).

Sources:  
[docs/user/remote-access.md:67-119](), [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183](), [docs/internals/remote.md:1-8]()

---

## Connection Management Summary

Remote connection states and authorization scopes can be controlled via the CLI (`apps/server/src/binCli.ts`), frontend UI, or mobile applications. Key components include:

| Feature                  | Description                                              | Code Module/Location                              |
|--------------------------|----------------------------------------------------------|---------------------------------------------------|
| **Relay Worker Entrypoint**| Cloudflare Worker runtime entrypoint for relay service  | `infra/relay/README.md:34-34`()                   |
| **Relay HTTP API**       | HTTP API group for linking, config, and credential minting | `infra/relay/README.md:35-36`()                 |
| **CLI Remote Commands**  | Command definitions for `t3 up`, `t3 auth`, and `t3 pair`  | `apps/server/src/binCli.ts:42-95`()               |
| **SSH Target Parsing**   | Parses manual SSH targets and aliases in settings logic  | `apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183`() |

Sources:  
[infra/relay/README.md:34-36](), [apps/server/src/binCli.ts:42-95](), [apps/web/src/components/settings/ConnectionsSettings.logic.ts:178-183]()

---

This overview page introduces the main Cloud & Remote Access subsystems in T3 Code. For implementation specifics, reference the child pages:

- [Relay Infrastructure](#7.1)
- [T3 Connect Authentication](#7.2)
- [SSH & Tailscale Remote Environments](#7.3)

---

# Page: Relay Infrastructure

# Relay Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-relay.yml](.github/workflows/deploy-relay.yml)
- [apps/mobile/src/features/threads/useThreadListV2.test.tsx](apps/mobile/src/features/threads/useThreadListV2.test.tsx)
- [apps/mobile/src/features/threads/useThreadListV2.ts](apps/mobile/src/features/threads/useThreadListV2.ts)
- [apps/mobile/src/state/use-thread-outbox.test.ts](apps/mobile/src/state/use-thread-outbox.test.ts)
- [apps/server/src/binCli.ts](apps/server/src/binCli.ts)
- [apps/server/src/cli/browser.test.ts](apps/server/src/cli/browser.test.ts)
- [apps/server/src/cli/browser.ts](apps/server/src/cli/browser.ts)
- [apps/server/src/outboundHttp.test.ts](apps/server/src/outboundHttp.test.ts)
- [apps/server/src/outboundHttp.ts](apps/server/src/outboundHttp.ts)
- [apps/server/src/preview/PreviewBrowserHost.test.ts](apps/server/src/preview/PreviewBrowserHost.test.ts)
- [apps/server/src/preview/PreviewBrowserHost.ts](apps/server/src/preview/PreviewBrowserHost.ts)
- [apps/server/src/relay/AgentAwarenessRelay.test.ts](apps/server/src/relay/AgentAwarenessRelay.test.ts)
- [apps/server/src/relay/AgentAwarenessRelay.ts](apps/server/src/relay/AgentAwarenessRelay.ts)
- [apps/web/src/cloud/cloudLinkState.ts](apps/web/src/cloud/cloudLinkState.ts)
- [apps/web/src/components/ThreadNotificationCoordinator.badge.browser.test.ts](apps/web/src/components/ThreadNotificationCoordinator.badge.browser.test.ts)
- [apps/web/src/components/ThreadNotificationCoordinator.logic.test.ts](apps/web/src/components/ThreadNotificationCoordinator.logic.test.ts)
- [apps/web/src/components/ThreadNotificationCoordinator.logic.ts](apps/web/src/components/ThreadNotificationCoordinator.logic.ts)
- [apps/web/src/components/ThreadNotificationCoordinator.tsx](apps/web/src/components/ThreadNotificationCoordinator.tsx)
- [apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx](apps/web/src/components/settings/AuthorizedClientsSettings.browser.test.tsx)
- [apps/web/src/components/settings/ConnectionsSettings.logic.test.ts](apps/web/src/components/settings/ConnectionsSettings.logic.test.ts)
- [apps/web/src/components/settings/ConnectionsSettings.logic.ts](apps/web/src/components/settings/ConnectionsSettings.logic.ts)
- [apps/web/src/components/settings/ConnectionsSettings.tsx](apps/web/src/components/settings/ConnectionsSettings.tsx)
- [apps/web/src/components/settings/SourceControlSettings.tsx](apps/web/src/components/settings/SourceControlSettings.tsx)
- [apps/web/src/threadNotifications.test.ts](apps/web/src/threadNotifications.test.ts)
- [apps/web/src/threadNotifications.ts](apps/web/src/threadNotifications.ts)
- [docs/internals/remote.md](docs/internals/remote.md)
- [docs/operations/connect-setup.md](docs/operations/connect-setup.md)
- [docs/user/faq.md](docs/user/faq.md)
- [docs/user/remote-access.md](docs/user/remote-access.md)
- [infra/relay/.env.example](infra/relay/.env.example)
- [infra/relay/README.md](infra/relay/README.md)
- [infra/relay/src/Config.ts](infra/relay/src/Config.ts)
- [infra/relay/src/clientConfig.test.ts](infra/relay/src/clientConfig.test.ts)
- [infra/relay/src/clientConfig.ts](infra/relay/src/clientConfig.ts)
- [packages/client-runtime/src/state/auth.ts](packages/client-runtime/src/state/auth.ts)
- [packages/client-runtime/src/state/threadInbox.test.ts](packages/client-runtime/src/state/threadInbox.test.ts)
- [packages/client-runtime/src/state/threadInbox.ts](packages/client-runtime/src/state/threadInbox.ts)
- [packages/shared/src/agentAwareness.test.ts](packages/shared/src/agentAwareness.test.ts)
- [packages/shared/src/agentAwareness.ts](packages/shared/src/agentAwareness.ts)

</details>



## Purpose and Scope
The Relay Infrastructure, located in `infra/relay`, provides the core backend services of the T3Code cloud relay system that supports secure remote access to development environments. It hosts critical infrastructure components including the `EnvironmentConnector` and `EnvironmentLinker` services for environment lifecycle and endpoint management, manages allocation and lifecycle of public endpoints via managed tunnels, enforces tunnel limits, handles push notification delivery for agent activity (including APNS and live activity updates), and hosts the Worker runtime entrypoint with database and migration integration for deployment automation.

This page details the implementation, data flows, key classes and functions, and deployment workflows related to these aspects, bridging the natural language architecture with the underlying code entities.

Sources: 
[infra/relay/README.md:1-40]()

---

## System Architecture Overview

The relay runs as a Cloudflare Worker implemented in `infra/relay/src/worker.ts` [infra/relay/src/worker.ts:110-115](). It coordinates environment linking, managed tunnel allocation, and agent activity delivery while interfacing with PostgreSQL via Drizzle ORM and Cloudflare Queues for async job processing [infra/relay/src/worker.ts:117-150]().

Core components:

- **EnvironmentConnector / EnvironmentLinker:** Manage environment health, connection credentials, and link lifecycle.
- **ManagedEndpointProvider:** Allocates Cloudflare Tunnels and DNS records for environments to expose accessible endpoints; enforces per-user tunnel limits [infra/relay/src/environments/ManagedEndpointProvider.ts:149-161]().
- **Agent Activity Delivery:** Publishes agent state updates and pushes notifications (APNS, FCM, live activities) to registered mobile devices [infra/relay/src/worker.ts:135-138](), coordinated via server-side modules like `AgentAwarenessRelay` [apps/server/src/relay/AgentAwarenessRelay.ts:58-66]().
- **Worker Entrypoint:** Sets up all layers and APIs, wires up tracing and observability [infra/relay/src/worker.ts:117-144]().
- **Database / Migrations:** Persistent storage of links, allocations, agent activity rows [infra/relay/src/db.ts:1-18]().

### Client-Relay-Environment Interaction  
The relay acts primarily as an authorization and state broker between the client and the environment, not a proxied traffic tunnel. Client requests for environment status and connection minting go through the relay API endpoints, which in turn query the environment health and mint short-lived credentials for secure direct connectivity [infra/relay/src/http/Api.ts:1-170]().

Diagram: Client-Relay-Environment Interaction Sequence
```mermaid
sequenceDiagram
    participant Client as "T3CodeClient"
    participant RelayApi as "Api.ts"
    participant EnvConnector as "EnvironmentConnector.ts"
    participant DB as "RelayDb"

    Client->>RelayApi: "GET /environments/:id/status (DPoP Auth)"
    RelayApi->>DB: "Query EnvironmentLinks for environment"
    RelayApi->>EnvConnector: "Check environment health (Signed JWT)"
    EnvConnector-->>RelayApi: "Signed health response"
    RelayApi-->>Client: "EnvironmentStatusResponse"

    Client->>RelayApi: "POST /environments/:id/connect"
    RelayApi->>EnvConnector: "Mint environment pairing credential"
    EnvConnector-->>RelayApi: "RelayEnvironmentConnectResponse"
    RelayApi-->>Client: "RelayEnvironmentConnectResponse"
```

Sources:  
[infra/relay/src/http/Api.ts:1-170](), [infra/relay/src/environments/EnvironmentConnector.ts:1-56](), [infra/relay/src/worker.ts:110-164]()

---

## Core Services

### EnvironmentConnector / EnvironmentLinker

- **EnvironmentConnector** provides checks for environment health and mints ephemeral connection credentials. It validates environment presence and health via signed JWT proofs, ensuring link authenticity and integrity [infra/relay/src/environments/EnvironmentConnector.ts:1-56]().
- **EnvironmentLinker** manages the lifecycle of environment links to users, enabling clients to authorize and maintain linked environments. It handles link creation, revocation, and discovery for a user [infra/relay/src/environments/EnvironmentLinker.ts:1-79]().

Sources:
[infra/relay/src/environments/EnvironmentConnector.ts:1-56](), [infra/relay/src/environments/EnvironmentLinker.ts:1-79]()

---

### Managed Endpoint Allocation and Tunnel Limits

The relay provisions public tunnels exposing client environments behind NATs/firewalls using Cloudflare Tunnels and dynamically managed DNS records [infra/relay/src/environments/ManagedEndpointProvider.ts:1-179]().

- **ManagedEndpointProvider** coordinates tunnel provisioning, configuration, DNS record creation, and allocation persistence. It ensures that all steps succeed or appropriately fail with detailed errors for provisioning and deprovisioning stages [infra/relay/src/environments/ManagedEndpointProvider.ts:29-179]().

- **ManagedEndpointAllocations** persist tunnel allocations and associated hostname metadata in the database, managing state transitions of allocation claims, releases, and readiness [infra/relay/src/environments/ManagedEndpointAllocations.ts:1-30]().

- **ManagedTunnelLimits** enforce per-user limits on active tunnels to control cost and resource usage. Limits are configurable and consistently applied during allocation attempts [infra/relay/src/environments/ManagedTunnelLimits.ts:1-35]().

Diagram: Tunnel Provisioning Flow Architecture
```mermaid
graph TD
    subgraph TunnelProvisioningFlow["TunnelProvisioningFlow"]
      MSP["ManagedEndpointProvider"]
      MAlloc["ManagedEndpointAllocations"]
      MLimits["ManagedTunnelLimits"]
      CloudflareTunnel["ManagedEndpointTunnelClient"]
      CloudflareDNS["ManagedEndpointDnsClient"]

      MSP -->|"Calls"| CloudflareTunnel
      MSP -->|"Calls"| CloudflareDNS
      MSP -->|"Persists"| MAlloc
      MSP -->|"Validates"| MLimits
    end
```

Sources:  
[infra/relay/src/environments/ManagedEndpointProvider.ts:29-179](), [infra/relay/src/environments/ManagedEndpointAllocations.ts:1-30](), [infra/relay/src/environments/ManagedTunnelLimits.ts:1-35]()

---

### Agent Activity Delivery (APNS / Live Activity / FCM)

The relay tracks AI agent background work and publishes its state to mobile clients using push notifications and live activities [infra/relay/src/agentActivity/ApnsDeliveries.ts:70-96](), interacting with backend awareness modules such as `AgentAwarenessRelay` [apps/server/src/relay/AgentAwarenessRelay.ts:58-66]().

- **Agent Activity State**: The current agent task status is persisted using **AgentActivityRows**, which supports upserting, pruning terminal states, and user-centric queries [infra/relay/src/agentActivity/AgentActivityRows.ts:1-91]().

- **AgentActivityPublisher** orchestrates publishing agent activity states to all delivery users and devices. It handles fan-out to APNS for iOS devices, including live activity updates and push notifications, and FCM for Android devices [infra/relay/src/agentActivity/AgentActivityPublisher.ts:1-107]().

- **APNS Deliveries** and **Live Activities**: Implements logic to determine delivery kind (live activity start, update, end, or push notification) based on user preferences and agent activity aggregates [infra/relay/src/agentActivity/ApnsDeliveries.ts:70-96]().

- **APNS Delivery Queue** manages reliable delivery of signed APNS payload jobs, processing acknowledgments, and error handling [infra/relay/src/queues.ts:1-12]().

- **MobileRegistrations** tracks mobile device registrations, their tokens, platforms, and notification preferences to route agent activity [packages/contracts/src/relay.ts:46-72]().

Diagram: Agent Activity Notification Delivery Sequence
```mermaid
sequenceDiagram
    participant Agent as "AgentActivityRows"
    participant Publisher as "AgentActivityPublisher"
    participant APNS as "ApnsDeliveries"
    participant Devices as "MobileRegistrations"

    Agent->>Publisher: "New or updated agent state"
    Publisher->>Devices: "Query devices & preferences for environment"
    Publisher->>APNS: "Queue live activity & push notification jobs"
    APNS-->>CloudflareQueues: "APNs Delivery jobs enqueued"
```

Sources:  
[infra/relay/src/agentActivity/AgentActivityRows.ts:1-91](), [infra/relay/src/agentActivity/AgentActivityPublisher.ts:1-107](), [infra/relay/src/agentActivity/ApnsDeliveries.ts:70-96](), [infra/relay/src/queues.ts:1-12](), [packages/contracts/src/relay.ts:46-72](), [apps/server/src/relay/AgentAwarenessRelay.ts:58-66]()

---

## Worker Runtime Entrypoint (`infra/relay/src/worker.ts`)

The **Worker** is the Cloudflare edge function implemented in `infra/relay/src/worker.ts` [infra/relay/src/worker.ts:110-115](). It composes all required layers and services [infra/relay/src/worker.ts:117-150]():

- Database integration via **RelayDb** (Postgres/Drizzle) [infra/relay/src/worker.ts:41-41]()
- Cloudflare Queues for push notification delivery (APNS and FCM) [infra/relay/src/worker.ts:43-47]()
- Environment services (`EnvironmentConnector`, `EnvironmentLinker`, `ManagedEndpointProvider`) [infra/relay/src/worker.ts:60-65]()
- Agent Activity publishers and queues [infra/relay/src/worker.ts:55-59]()
- HTTP API routes (health, metadata, token, client, server, mobile) [infra/relay/src/worker.ts:100-108]()
- Observability/tracing layers (OpenTelemetry integration) [infra/relay/src/worker.ts:30-31]()

Diagram: Worker Layer Composition
```mermaid
graph TD
    Worker["ApiWorkerEntryPoint"]
    RelayDb["RelayDb"]
    Queues["RelayApnsDeliveryQueue"]
    EnvConnector["EnvironmentConnector"]
    EnvLinker["EnvironmentLinker"]
    ManagedEndpointProvider["ManagedEndpointProvider"]
    AgentPublisher["AgentActivityPublisher"]
    HttpApi["RelayApi"]

    Worker --> RelayDb
    Worker --> Queues
    Worker --> EnvConnector
    Worker --> EnvLinker
    Worker --> ManagedEndpointProvider
    Worker --> AgentPublisher
    Worker --> HttpApi
```

Sources:  
[infra/relay/src/worker.ts:110-164]()

---

## Database & Migrations

The relay uses **Drizzle ORM** against PostgreSQL to persist state:

- `relay_environment_links`: Tracks user-to-environment links [infra/relay/src/environments/EnvironmentLinks.ts:1-30]().
- `relay_managed_endpoint_allocations`: Stores tunnel allocation metadata for managed endpoints [infra/relay/src/environments/ManagedEndpointAllocations.ts:1-30]().
- `relay_agent_activity_rows`: Stores current AI agent states per environment and thread [infra/relay/src/agentActivity/AgentActivityRows.ts:1-91]().

Sources:  
[infra/relay/src/environments/EnvironmentLinks.ts:1-30](), [infra/relay/src/environments/ManagedEndpointAllocations.ts:1-30](), [infra/relay/src/agentActivity/AgentActivityRows.ts:1-91]()

---

## Deployment Workflow & Scripts

Deployment of the relay is automated and integrated via GitHub Actions using `.github/workflows/deploy-relay.yml`.

- The job triggers on `main` branch pushes or manual workflow dispatch.
- Uses setup routines to prepare the environment.
- Runs `vp run --filter t3code-relay deploy` to build and deploy the relay Worker.

Diagram: Deployment Pipeline Architecture
```mermaid
graph TD
    subgraph GitHubActions ["DeployWorkflow"]
        Workflow["deploy_relay_job"] --> DeployScript["vp run --filter t3code-relay deploy"]
    end

    subgraph CloudflareWorker ["CloudflareWorkerRuntime"]
        DeployScript --> WorkerEntrypoint["worker.ts"]
    end
```

Sources:  
[infra/relay/src/worker.ts:110-164](), [.github/workflows/deploy-relay.yml:1-75]()

---

## Summary Table: Key Code Entities and Their Roles

| System Name             | Code Entities / Files                                      | Role Summary                                                                                  |
|-------------------------|------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| Relay Worker Entrypoint | `infra/relay/src/worker.ts`                                | Composes layers, APIs, database, queues, environment and agent activity services             |
| HTTP API Layer          | `infra/relay/src/http/Api.ts`                              | Defines endpoints for environment linking, status, authentication, and agent activity        |
| EnvironmentConnector    | `infra/relay/src/environments/EnvironmentConnector.ts`    | Environment health checks, pairing credential minting                                        |
| EnvironmentLinker       | `infra/relay/src/environments/EnvironmentLinker.ts`       | Manages user-to-environment link lifecycle                                                 |
| ManagedEndpointProvider | `infra/relay/src/environments/ManagedEndpointProvider.ts` | Cloudflare Tunnel + DNS automation, provisioning, release, error handling                   |
| ManagedEndpointAlloc    | `infra/relay/src/environments/ManagedEndpointAllocations.ts` | Persistence of tunnel allocations and state transitions                                     |
| ManagedTunnelLimits     | `infra/relay/src/environments/ManagedTunnelLimits.ts`     | Enforces per-user tunnel limits                                                            |
| Agent Activity Rows     | `infra/relay/src/agentActivity/AgentActivityRows.ts`      | Persists current AI agent state                                                            |
| Agent Activity Publisher| `infra/relay/src/agentActivity/AgentActivityPublisher.ts` | Orchestrates publishing to mobile devices via APNS and FCM                                  |
| APNS Deliveries         | `infra/relay/src/agentActivity/ApnsDeliveries.ts`         | Builds and selects delivery kinds, triggers APNS live activity or push notification sends   |
| APNS Client             | `infra/relay/src/agentActivity/ApnsClient.ts`              | Sends HTTP requests to Apple APNS, handles responses and errors                              |
| Mobile Registrations    | `infra/relay/src/agentActivity/MobileRegistrations.ts`    | Registers mobile devices and manages delivery tokens                                        |

Sources:  
[infra/relay/src/worker.ts:1-164](), [infra/relay/src/http/Api.ts:1-170](), [infra/relay/src/environments/EnvironmentConnector.ts:1-56](), [infra/relay/src/environments/EnvironmentLinker.ts:1-79](), [infra/relay/src/environments/ManagedEndpointProvider.ts:1-179](), [infra/relay/src/environments/ManagedEndpointAllocations.ts:1-30](), [infra/relay/src/environments/ManagedTunnelLimits.ts:1-35](), [infra/relay/src/agentActivity/AgentActivityRows.ts:1-91](), [infra/relay/src/agentActivity/AgentActivityPublisher.ts:1-107](), [infra/relay/src/agentActivity/ApnsDeliveries.ts:1-96](), [infra/relay/src/agentActivity/MobileRegistrations.ts:1-100]()

---

# Page: T3 Connect Authentication

# T3 Connect Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/connection/runtime.ts](apps/mobile/src/connection/runtime.ts)
- [apps/mobile/src/features/observability/tracing.test.ts](apps/mobile/src/features/observability/tracing.test.ts)
- [apps/mobile/src/features/observability/tracing.ts](apps/mobile/src/features/observability/tracing.ts)
- [apps/mobile/src/state/server.ts](apps/mobile/src/state/server.ts)
- [apps/server/src/cli/connect.test.ts](apps/server/src/cli/connect.test.ts)
- [apps/server/src/cli/connect.ts](apps/server/src/cli/connect.ts)
- [apps/server/src/cli/service.test.ts](apps/server/src/cli/service.test.ts)
- [apps/server/src/cli/service.ts](apps/server/src/cli/service.ts)
- [apps/server/src/cloud/bootService.test.ts](apps/server/src/cloud/bootService.test.ts)
- [apps/server/src/cloud/bootService.ts](apps/server/src/cloud/bootService.ts)
- [apps/server/src/cloud/relayTracing.ts](apps/server/src/cloud/relayTracing.ts)
- [apps/server/src/cloud/serviceLauncherClient.test.ts](apps/server/src/cloud/serviceLauncherClient.test.ts)
- [apps/server/src/cloud/serviceLauncherClient.ts](apps/server/src/cloud/serviceLauncherClient.ts)
- [apps/server/src/cloud/servicePreflight.test.ts](apps/server/src/cloud/servicePreflight.test.ts)
- [apps/server/src/cloud/servicePreflight.ts](apps/server/src/cloud/servicePreflight.ts)
- [apps/server/src/cloud/serviceProtocol.ts](apps/server/src/cloud/serviceProtocol.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.ts](apps/server/src/persistence/reconcileV2PreviewMigration.ts)
- [apps/server/src/serviceLauncher.test.ts](apps/server/src/serviceLauncher.test.ts)
- [apps/server/src/serviceLauncher.ts](apps/server/src/serviceLauncher.ts)
- [apps/web/src/connection/runtime.ts](apps/web/src/connection/runtime.ts)
- [apps/web/src/lib/runtime.test.ts](apps/web/src/lib/runtime.test.ts)
- [apps/web/src/lib/runtime.ts](apps/web/src/lib/runtime.ts)
- [apps/web/src/observability/clientTracer.ts](apps/web/src/observability/clientTracer.ts)
- [apps/web/src/observability/clientTracing.ts](apps/web/src/observability/clientTracing.ts)
- [docs/internals/server-updates.md](docs/internals/server-updates.md)
- [docs/user/background-service.md](docs/user/background-service.md)
- [packages/client-runtime/src/authorization/layer.test.ts](packages/client-runtime/src/authorization/layer.test.ts)
- [packages/client-runtime/src/authorization/service.ts](packages/client-runtime/src/authorization/service.ts)
- [packages/client-runtime/src/connection/driver.ts](packages/client-runtime/src/connection/driver.ts)
- [packages/client-runtime/src/connection/resolver.test.ts](packages/client-runtime/src/connection/resolver.test.ts)
- [packages/client-runtime/src/connection/resolver.ts](packages/client-runtime/src/connection/resolver.ts)
- [packages/client-runtime/src/connection/supervisor.test.ts](packages/client-runtime/src/connection/supervisor.test.ts)
- [packages/client-runtime/src/connection/supervisor.ts](packages/client-runtime/src/connection/supervisor.ts)
- [packages/client-runtime/src/platform/storageDocument.test.ts](packages/client-runtime/src/platform/storageDocument.test.ts)
- [packages/client-runtime/src/platform/storageDocument.ts](packages/client-runtime/src/platform/storageDocument.ts)
- [packages/client-runtime/src/rpc/session.test.ts](packages/client-runtime/src/rpc/session.test.ts)
- [packages/client-runtime/src/rpc/session.ts](packages/client-runtime/src/rpc/session.ts)
- [packages/shared/src/relayTracing.test.ts](packages/shared/src/relayTracing.test.ts)
- [packages/shared/src/relayTracing.ts](packages/shared/src/relayTracing.ts)

</details>



T3 Connect authentication enables secure access and management of remote environments and sessions through Clerk-based identity management, JWT templates, OAuth PKCE flows optimized for CLI and desktop clients, strict authorization scopes, and cryptographic credential mechanisms. This page details the implementation and data flows for T3 Connect's authentication architecture, including how the CLI performs OAuth device authorization, desktop app redirect allowlist handling, browser session authentication, environment authorization scopes, and the API request lifecycles used to log in, link, and unlink environments.

---

## 1. Overview and Purpose

T3 Connect implements a robust authentication system integrating **Clerk** for identity management with secure JWT issuance, OAuth PKCE flow adaptations for headless CLI usage, and environment-scoped authorization. It supports:

- **JWT Templates** for credentials used by Relay infrastructure and clients [apps/server/src/cli/connect.ts:1-12]().
- **OAuth PKCE device flow** for the terminal-based CLI [apps/server/src/cli/connect.ts:100-134]().
- **Desktop OAuth redirect allowlist** to manage Clerk redirects while preserving Electron's internal routing [apps/server/src/cli/connect.ts:60-75]().
- **Browser session authentication** for web clients [packages/client-runtime/src/connection/supervisor.ts:1-30]().
- **Fine-grained environment authorization scopes** controlling access levels [apps/server/src/cli/connect.ts:1-10]().
- **User flows to log in to, link, and unlink environments** within the T3 Connect ecosystem [apps/server/src/cli/connect.ts:1-134]().

Sources: [apps/server/src/cli/connect.ts:1-134](), [packages/client-runtime/src/connection/supervisor.ts:1-30]()

---

## 2. CLI Authentication & OAuth PKCE Flow (`CliTokenManager`)

The CLI authentication flow supports headless operation without a local browser, making it suitable for SSH or headless server contexts.

### Flow Description

- The CLI executes the `authorizeCli` function (`apps/server/src/cli/connect.ts`) which checks headless session configurations (`headlessSessionConfig`) via environment variables like `SSH_CONNECTION` and `SSH_TTY` [apps/server/src/cli/connect.ts:77-107]().
- If running interactively, it attempts to read stored credentials via `CliTokenManager` [apps/server/src/cli/connect.ts:108-114]().
- When headless or when stored credentials fail to refresh, it initiates the device authorization flow (`deviceAuthorizationLogin`) via `CliTokenManager` [apps/server/src/cli/connect.ts:123-131]().
- The user completes verification in an external browser, and tokens are stored securely [apps/server/src/cli/connect.ts:130-132]().

### Diagram: CLI Code Entity Space & OAuth Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "authorizeCli (apps/server/src/cli/connect.ts)"
    participant Mgr as "CloudCliTokenManager"
    participant Clerk as "Clerk API"

    User->>CLI: "t3 connect login"
    CLI->>CLI: "headlessSessionConfig"
    alt Headless / SSH Mode
        CLI->>Mgr: "deviceAuthorizationLogin()"
        Mgr-->>CLI: "DeviceAuthorizationPrompt"
        CLI-->>User: "showDeviceAuthorizationPrompt()"
        User->>Clerk: "Authenticate via browser & code"
    else Standard CLI Mode
        CLI->>Mgr: "getExisting"
    end
    Clerk-->>CLI: "Issue Access & Refresh Tokens"
    CLI->>Mgr: "store(token)"
    Mgr-->>CLI: "Resolve Identity Claims"
```

Sources: [apps/server/src/cli/connect.ts:77-134]()

---

## 3. Desktop OAuth Redirect Allowlist

Handling Clerk's OAuth redirects inside the Electron desktop application requires resetting Clerk's virtual path to preserve Electron's single-page app routing (especially since it uses hash-based client-side routing).

- The redirection logic clears Clerk's pathname while maintaining the base app route and trailing hash [apps/server/src/cli/connect.ts:50-70]().
- This avoids disrupting navigation within the desktop app upon sign-in completion or error redirects.

Sources: [apps/server/src/cli/connect.ts:50-70]()

---

## 4. Browser Session Authentication & Credential Bootstrapping

- Browser clients authenticate via Clerk sessions [packages/client-runtime/src/connection/supervisor.ts:1-40]().
- The app exchanges the Clerk JWT session token with the backend server by invoking server credential endpoints managed during supervisor initialization [packages/client-runtime/src/connection/supervisor.ts:40-80]().
- The server validates the JWT and issues secure session credentials [packages/client-runtime/src/connection/supervisor.ts:1-50]().
- Subsequent frontend RPC calls and WebSocket connections are authenticated using these session tokens and associated environment scopes [packages/client-runtime/src/connection/supervisor.ts:40-90]().

Sources: [packages/client-runtime/src/connection/supervisor.ts:1-90]()

---

## 5. Environment Authorization Scopes

Access to environments and relay tunnels is controlled by scoped authorization tokens with explicit permissions defined in the core contracts and session store [apps/server/src/cli/connect.ts:1-10]().

| Scope Name | Title | Description |
| :--- | :--- | :--- |
| `AuthRelayWriteScope` | Manage relay | Allows changing tunnel connectivity, linking, and credential minting [apps/server/src/cli/connect.ts:1-4](). |
| `AuthRelayReadScope` | Read relay | Allows reading relay health and endpoint state [apps/server/src/cli/connect.ts:2-6](). |
| `AuthStandardClientScopes` | Standard client | Typical authenticated client permissions across UI and CLI [apps/server/src/cli/connect.ts:1-5](). |

- The server validates token scopes at entry points using environment scope guards [apps/server/src/cli/connect.ts:30-45]().
- Session stores and token managers enforce token signature, validity, expiration, and revocation against current database state [apps/server/src/cli/connect.ts:60-120]().

Sources: [apps/server/src/cli/connect.ts:1-120]()

---

## 6. Connect Login, Link, and Unlink API Routes

Environment management operations (linking, unlinking, and configuration) are exposed via HTTP API routers interfacing with underlying cloud services [apps/server/src/cli/connect.ts:1-60]().

### Diagram: Server-Side Connect Route & CloudLink Code Entity Space

```mermaid
graph TD
    Req["IncomingHTTPRequest"] --> Router["EnvironmentHttpApi"]
    Router --> ScopeCheck["requireEnvironmentScope"]
    ScopeCheck -->|Authorized| HandlerChoice{RouteHandler}
    HandlerChoice -->|"linkProof"| LinkProof["cloudLink.linkProof"]
    HandlerChoice -->|"relayConfig"| RelayConfig["cloudLink.applyRelayConfig"]
    HandlerChoice -->|"linkState"| LinkState["cloudLink.linkState"]
    HandlerChoice -->|"unlink"| Unlink["cloudLink.unlink()"]
    LinkProof --> ErrorWrapper["toHttpError"]
    RelayConfig --> ErrorWrapper
    LinkState --> ErrorWrapper
    Unlink --> ErrorWrapper
    ErrorResponse --> Response["HttpServerResponse"]
```

Sources: [apps/server/src/cli/connect.ts:1-60]()

---

# References and Sources

- `apps/server/src/cli/connect.ts` — CLI OAuth PKCE and headless flow implementation.
- `packages/client-runtime/src/connection/supervisor.ts` — Environment connection supervisor and session lifecycle management.
- `apps/server/src/cloud/bootService.ts` — Background service bootstrap and environment configuration.

Sources:
```
apps/server/src/cli/connect.ts
packages/client-runtime/src/connection/supervisor.ts
apps/server/src/cloud/bootService.ts
```

---

# Page: SSH & Tailscale Remote Environments

# SSH & Tailscale Remote Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/electron/ElectronShell.test.ts](apps/desktop/src/electron/ElectronShell.test.ts)
- [apps/desktop/src/electron/ElectronShell.ts](apps/desktop/src/electron/ElectronShell.ts)
- [apps/desktop/src/main.ts](apps/desktop/src/main.ts)
- [apps/desktop/src/ssh/DesktopSshEnvironment.ts](apps/desktop/src/ssh/DesktopSshEnvironment.ts)
- [apps/mobile/src/features/settings/environment-maintenance.test.ts](apps/mobile/src/features/settings/environment-maintenance.test.ts)
- [apps/mobile/src/features/settings/environment-maintenance.ts](apps/mobile/src/features/settings/environment-maintenance.ts)
- [apps/server/src/cli/sshHelper.ts](apps/server/src/cli/sshHelper.ts)
- [apps/server/src/desktopUpdate/DesktopUpdateMarker.ts](apps/server/src/desktopUpdate/DesktopUpdateMarker.ts)
- [apps/server/src/environment/RemoteOpenTargets.test.ts](apps/server/src/environment/RemoteOpenTargets.test.ts)
- [apps/server/src/environment/RemoteOpenTargets.ts](apps/server/src/environment/RemoteOpenTargets.ts)
- [apps/web/src/components/chat/OpenInPicker.browser.test.tsx](apps/web/src/components/chat/OpenInPicker.browser.test.tsx)
- [apps/web/src/components/chat/OpenInPicker.tsx](apps/web/src/components/chat/OpenInPicker.tsx)
- [apps/web/src/components/chat/OpenInPickerShortcut.ts](apps/web/src/components/chat/OpenInPickerShortcut.ts)
- [apps/web/src/components/mcp/UseInAnotherAppDialog.tsx](apps/web/src/components/mcp/UseInAnotherAppDialog.tsx)
- [apps/web/src/components/mcp/mcpApps.test.ts](apps/web/src/components/mcp/mcpApps.test.ts)
- [apps/web/src/components/mcp/mcpApps.ts](apps/web/src/components/mcp/mcpApps.ts)
- [apps/web/src/components/settings/AddEnvironmentDialog.browser.test.tsx](apps/web/src/components/settings/AddEnvironmentDialog.browser.test.tsx)
- [apps/web/src/components/settings/AddEnvironmentDialog.tsx](apps/web/src/components/settings/AddEnvironmentDialog.tsx)
- [apps/web/src/connection/clientMetadata.ts](apps/web/src/connection/clientMetadata.ts)
- [apps/web/src/remoteOpen.test.ts](apps/web/src/remoteOpen.test.ts)
- [apps/web/src/remoteOpen.ts](apps/web/src/remoteOpen.ts)
- [apps/web/src/state/desktopSshHosts.test.ts](apps/web/src/state/desktopSshHosts.test.ts)
- [apps/web/src/state/desktopSshHosts.ts](apps/web/src/state/desktopSshHosts.ts)
- [packages/shared/src/cliRelease.test.ts](packages/shared/src/cliRelease.test.ts)
- [packages/shared/src/cliRelease.ts](packages/shared/src/cliRelease.ts)
- [packages/ssh/src/auth.test.ts](packages/ssh/src/auth.test.ts)
- [packages/ssh/src/auth.ts](packages/ssh/src/auth.ts)
- [packages/ssh/src/command.test.ts](packages/ssh/src/command.test.ts)
- [packages/ssh/src/command.ts](packages/ssh/src/command.ts)
- [packages/ssh/src/config.test.ts](packages/ssh/src/config.test.ts)
- [packages/ssh/src/config.ts](packages/ssh/src/config.ts)
- [packages/ssh/src/launcherTestHarness.ts](packages/ssh/src/launcherTestHarness.ts)
- [packages/ssh/src/tunnel.test.ts](packages/ssh/src/tunnel.test.ts)
- [packages/ssh/src/tunnel.ts](packages/ssh/src/tunnel.ts)
- [packages/tailscale/src/tailscale.test.ts](packages/tailscale/src/tailscale.test.ts)
- [packages/tailscale/src/tailscale.ts](packages/tailscale/src/tailscale.ts)
- [scripts/lib/dev-share.test.ts](scripts/lib/dev-share.test.ts)
- [scripts/lib/dev-share.ts](scripts/lib/dev-share.ts)

</details>



This page details the implementation of remote environment access in T3Code, emphasizing the SSH and Tailscale integrations (`packages/ssh` and `packages/tailscale`). It covers tunnel setup, authentication flows, command execution, SSH configuration parsing, desktop SSH environment support with user password prompts, and server exposure through Tailscale endpoints and remote editor open targets.

---

## SSH Remote Environments

The SSH module enables connecting securely to remote environments. It manages establishing SSH tunnels, authenticating with remote hosts, remotely launching or reusing T3Code server instances, and parsing SSH configuration to resolve connection parameters.

### SSH Tunnel Setup and Environment Management

At the heart of remote environment provisioning is the `SshEnvironmentManager` service which implements the `SshEnvironmentManagerShape` interface [packages/ssh/src/tunnel.ts:140-182](). This interface exposes methods to ensure remote SSH environments are operational by launching or attaching to existing remote T3Code servers and managing tunnels.

#### Lifecycle and Data Flow

1. **Resolve SSH Target**: Uses `resolveSshTarget` [packages/ssh/src/command.ts:38]() to parse and determine connection parameters from the provided `DesktopSshEnvironmentTarget` [packages/ssh/src/tunnel.ts:123]().

2. **Launch or Reuse Remote Server**:
   - Constructs a remote runner script specifying either a Node.js script mode or a self-contained archive mode based on `RemoteT3RunnerOptions` [packages/ssh/src/tunnel.ts:108-113]().
   - Runs the remote launch script with `runSshCommand` [packages/ssh/src/command.ts:39]() to start or reuse the T3Code server.

3. **Establish SSH Local Port Forwarding**: The local port forwards to the remote server port (default `DEFAULT_REMOTE_PORT = 3773` [packages/ssh/src/tunnel.ts:54]()), creating a tunnel managed inside `SshTunnelEntry` [packages/ssh/src/tunnel.ts:121-131]().

4. **Readiness Probe**: Polls the local forwarded port for HTTP readiness with `waitForHttpReady` [packages/ssh/src/tunnel.ts:9](), ensuring the server accepts connections.

5. **Return Bootstrap Context**: On success, the method returns connection details via `DesktopSshEnvironmentBootstrap` [packages/ssh/src/tunnel.ts:6]().

```mermaid
graph TD
  A["SshEnvironmentManager.ensureEnvironment"] --> B["resolveSshTarget"]
  B --> C["RemoteT3RunnerOptions"]
  C --> D["runSshCommand"]
  D --> E["SshTunnelEntry"]
  E --> F["waitForHttpReady"]
  F -- "Ready" --> G["DesktopSshEnvironmentBootstrap"]
  F -- "Timeout" --> H["SshReadinessError"]
```
*Figure 1: Code-to-System Architecture for `SshEnvironmentManager` execution flow.*

Sources:
- [packages/ssh/src/tunnel.ts:1-182]()
- [packages/ssh/src/command.ts:38-43]()

---

### SSH Authentication and Password Prompts

Authentication is managed through a retry-prompt loop facilitated by the `SshPasswordPrompt` service [packages/ssh/src/auth.ts]() (referenced in [packages/ssh/src/tunnel.ts:140]()). This service:

- Detects SSH authentication failures.
- Prompts the user for SSH password/passphrase securely.
- Retries the SSH command with provided credentials.
- Errors after max retry counts throwing `SshPasswordPromptError` [packages/ssh/src/errors.ts:50]().

```mermaid
graph TD
  A["runSshCommand"] -- "Success" --> B["ReturnOutput"]
  A -- "Failure" --> C{"isSshAuthFailure"}
  C -- "No" --> D["SshCommandError"]
  C -- "Yes" --> E["SshPasswordPrompt"]
  E --> F["Retry runSshCommand with credentials"]
  F -- "Success" --> B
  F -- "Failure" --> G{"Max retries exceeded?"}
  G -- "No" --> E
  G -- "Yes" --> H["SshPasswordPromptError"]
```
*Figure 2: Authentication retry flow mapping to error and prompt code entities.*

Sources:
- [packages/ssh/src/tunnel.ts:31-52]()
- [packages/ssh/src/errors.ts:45-52]()

---

### Command Execution and SSH Configuration Parsing

The `packages/ssh/src/command.ts` and `packages/ssh/src/config.ts` modules manage spawning SSH commands, assembling arguments, and parsing OpenSSH configuration files (`~/.ssh/config`) to discover hosts and resolve effective SSH targets.

- `buildSshHostSpecEffect(target)` constructs the host specification (`user@host`) [packages/ssh/src/command.ts:96-105]()
- `resolveSshCommand` resolves the platform-specific `ssh` executable path [packages/ssh/src/command.ts:28]()
- `runSshCommand` executes SSH with timeout, stream capture, and error redaction [packages/ssh/src/command.ts:39]()
- `discoverSshHosts` parses `~/.ssh/config` directives, handles `Include` patterns (including globs, quotes, and home-relative paths), and reads `known_hosts` [packages/ssh/src/config.test.ts:65]()

Sources:
- [packages/ssh/src/command.ts:28-105]()
- [packages/ssh/src/config.ts:1-203]()
- [packages/ssh/src/config.test.ts:65-142]()

---

### Desktop SSH Environment and Password Prompts

Desktop integration with the SSH system is initialized in the Electron main process [apps/desktop/src/main.ts:67-68]() under `apps/desktop/src/ssh/DesktopSshEnvironment.ts` and `apps/desktop/src/ssh/DesktopSshPasswordPrompts.ts`. The desktop layer implements native password dialogs, launcher ID persistence, and configures CLI runners (`DesktopSshEnvironmentTarget` bootstrapping).

Sources:
- [apps/desktop/src/main.ts:67-68]()
- [apps/desktop/src/ssh/DesktopSshEnvironment.ts:1-100]()
- [apps/desktop/src/ssh/DesktopSshPasswordPrompts.ts:1-100]()

---

## Tailscale & Network Server Exposure

Tailscale integration (`packages/tailscale`) allows exposing the backend server securely on the user's Tailnet network using the Tailscale VPN and MagicDNS features.

### Tailscale Module and Status Parsing

The `packages/tailscale/src/tailscale.ts` package provides robust Effect-based wrappers around the `tailscale` CLI utility (`tailscale status`, `tailscale serve`, `tailscale debug`). It handles command execution timeouts, exit error diagnostics (`TailscaleStderrDiagnostic`), and JSON output parsing.

- `readTailscaleStatus` executes `tailscale status --json` and parses backend state, MagicDNS names, and Tailscale IP addresses [packages/tailscale/src/tailscale.ts:145-172]()
- `probeTailscaleHttpsEndpoint` verifies reachability and T3 server descriptor matches on Tailscale serve endpoints [packages/tailscale/src/tailscale.test.ts:111-124]()

Sources:
- [packages/tailscale/src/tailscale.ts:1-180]()
- [packages/tailscale/src/tailscale.test.ts:105-183]()

---

## Remote Open Targets & Editor Integration

When working with remote environments, opening projects in external editors (such as VS Code, VS Code Insiders, Cursor, Zed, or JetBrains Gateway) requires generating remote URI schemes.

### Remote Open State Resolution

The frontend helper `resolveRemoteOpenState` [apps/web/src/remoteOpen.ts]() determines whether an environment should use local file execution or remote deep links (`vscode-remote://`, `zed://`, `jetbrains://gateway/ssh/...`) [apps/web/src/remoteOpen.test.ts:27-148]().

- For SSH connection targets, it produces remote connection specs like `ssh-remote+alias` or `ssh/alias` ensuring proper username and host formatting [apps/web/src/remoteOpen.test.ts:96-148]().
- `OpenInPicker` renders the UI dropdown allowing users to select their preferred editor for remote paths [apps/web/src/components/chat/OpenInPicker.tsx:207-241]().
- Electron shell security rules in `ElectronShell.ts` explicitly validate and allow remote editor protocols (`vscode:`, `cursor:`, `zed:`, `jetbrains:`) when launching external applications [apps/desktop/src/electron/ElectronShell.ts:17-51]().

```mermaid
graph TD
  A["OpenInPicker"] --> B["resolveRemoteOpenState"]
  B --> C{"Target Type"}
  C -- "LocalLoopback" --> D["Local Execution"]
  C -- "SshConnection" --> E["buildRemoteOpenUrl"]
  E --> F["vscode://vscode-remote/..."]
  E --> G["zed://ssh/..."]
  E --> H["jetbrains://gateway/ssh/..."]
  F --> I["ElectronShell.openExternal"]
  G --> I
  H --> I
```
*Figure 3: Remote open target resolution and deep link dispatch flow.*

Sources:
- [apps/web/src/components/chat/OpenInPicker.tsx:207-241]()
- [apps/web/src/remoteOpen.test.ts:27-148]()
- [apps/desktop/src/electron/ElectronShell.ts:17-68]()

---

## Summary Table: SSH vs Tailscale Components

| Feature | SSH | Tailscale |
| :--- | :--- | :--- |
| **Purpose** | Remote SSH tunnels to launch/manage T3Code server | Advertise backend services over Tailnet VPN |
| **Key Package** | `packages/ssh` [packages/ssh/src/tunnel.ts:1]() | `packages/tailscale` [packages/tailscale/src/tailscale.ts:1]() |
| **Remote Process Launch** | `SshEnvironmentManager` + `runSshCommand` [packages/ssh/src/tunnel.ts:140]() | N/A |
| **Authentication** | `SshPasswordPrompt` native password dialogs | Tailscale daemon + Tailnet auth |
| **Tunnel Type** | SSH Local Port Forwarding (`ssh -L`) | Tailscale Serve / Proxy & MagicDNS |
| **Editor Integration** | `ssh-remote+` and `zed://ssh` URI builders | HTTPS Serve endpoints & Tailnet IPs |

Sources:
- [packages/ssh/src/tunnel.ts:1-182]()
- [packages/tailscale/src/tailscale.ts:1-180]()
- [apps/web/src/remoteOpen.test.ts:27-148]()

---

# Page: Mobile Application

# Mobile Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml](apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml)
- [apps/mobile/src/Stack.tsx](apps/mobile/src/Stack.tsx)
- [apps/mobile/src/components/ui/ScreenScrollView.tsx](apps/mobile/src/components/ui/ScreenScrollView.tsx)
- [apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts](apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts)
- [apps/mobile/src/features/settings/SettingsRouteScreen.tsx](apps/mobile/src/features/settings/SettingsRouteScreen.tsx)
- [apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx](apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx)
- [apps/mobile/src/features/settings/components/SettingsScreen.tsx](apps/mobile/src/features/settings/components/SettingsScreen.tsx)
- [apps/mobile/src/features/settings/useSettingsPageBack.ts](apps/mobile/src/features/settings/useSettingsPageBack.ts)
- [apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts](apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts)
- [apps/mobile/src/lib/storage.test.ts](apps/mobile/src/lib/storage.test.ts)
- [apps/mobile/src/persistence/mobile-preferences.ts](apps/mobile/src/persistence/mobile-preferences.ts)

</details>



The T3 Code mobile application is a React Native app built on the Expo framework (`apps/mobile/app.config.ts`), designed to extend AI-powered coding assistant capabilities into touch-optimized mobile and tablet form factors `[apps/mobile/src/Stack.tsx:1-50]()`. 

As a parent page, this section provides a high-level overview of the mobile app's architecture, native modules, and distribution pipelines. For detailed technical specifications, see the child pages:
- **[Mobile Architecture & Features](#8.1)** — Mobile app structure, thread navigation, composer flows, work log rendering, adaptive layouts, git sheets, file screens, and client-runtime integration.
- **[Mobile Native Modules](#8.2)** — apps/mobile/modules: Swift/Kotlin Expo modules (`t3-composer-editor`, `t3-terminal`), native controls, stack headers, attachment handling, and native static checks.
- **[Mobile Build & Distribution](#8.3)** — EAS builds, build profiles, fingerprinting, app config injection, and CI GitHub workflows.

---

## Mobile Architecture & Features

The mobile application acts as a first-class client within the T3 Code monorepo, communicating via WebSocket-based Effect RPC protocols with backend server runtimes. It leverages `@t3tools/client-runtime` to share domain state machines, session supervisors, and environment connection logic with desktop and web variants `[apps/mobile/src/Stack.tsx:1-75]()`. Navigation is managed through React Navigation stacks and custom view coordinators, while user preferences and selections are persisted locally using SQLite and secure storage `[apps/mobile/src/persistence/mobile-preferences.ts:98-144]()`.

```mermaid
---
title: "Mobile Client and Server Communication Architecture"
---
graph TD
    subgraph "Mobile App [apps/mobile]"
        RootStack["Stack.tsx"]
        ThreadRoute["ThreadRouteScreen.tsx"]
        AdaptiveLayout["AdaptiveWorkspaceLayout.tsx"]
    end
    subgraph "Shared Client Runtime"
        ClientRuntime["@t3tools/client-runtime"]
        Contracts["@t3tools/contracts"]
    end
    subgraph "Backend Server"
        WebSocketServer["ws.ts"]
        Orchestrator["Orchestrator.ts"]
    end

    RootStack --> ThreadRoute
    ThreadRoute --> AdaptiveLayout
    AdaptiveLayout --> ClientRuntime
    ClientRuntime --> Contracts
    ClientRuntime -- "WebSocket Effect RPC" --> WebSocketServer
    WebSocketServer --> Orchestrator
```

- `[apps/mobile/src/Stack.tsx:1-75]()` registers core navigation routes, top-level screen containers, and modal presentation hosts.
- `[apps/mobile/src/features/settings/SettingsRouteScreen.tsx:38-41]()` coordinates workspace settings and preferences navigation across devices.

For detailed breakdowns of thread interaction flows, work log rendering, git sheets, and adaptive layouts, see [Mobile Architecture & Features](#8.1).

Sources:
`[apps/mobile/src/Stack.tsx:1-75]()`  
`[apps/mobile/src/features/settings/SettingsRouteScreen.tsx:38-41]()`  
`[apps/mobile/src/persistence/mobile-preferences.ts:98-144]()`

---

## Mobile Native Modules

To achieve near-native performance for complex interactive components like rich text editors and embedded terminal emulators, the mobile app incorporates custom native modules located under `apps/mobile/modules`. These include Swift modules for iOS and Kotlin modules for Android that bridge platform-specific APIs into React Native components, such as `t3-composer-editor` and `t3-terminal` `[apps/mobile/src/Stack.tsx:50-80]()`.

```mermaid
---
title: "Native Module Integration Layer"
---
graph TD
    subgraph "React Native Layer"
        Stack["Stack.tsx"]
        Composer["t3-composer-editor"]
        Terminal["t3-terminal"]
    end
    subgraph "Native Platform Layer"
        SwiftIOS["Swift Modules (iOS)"]
        KotlinAndroid["Kotlin Modules (Android)"]
    end

    Stack --> Composer
    Stack --> Terminal
    Composer --> SwiftIOS
    Composer --> KotlinAndroid
    Terminal --> SwiftIOS
    Terminal --> KotlinAndroid
```

- Custom native controls and stack headers are implemented per platform to ensure native gesture navigation and high frame-rate rendering.
- Static checking scripts validate module interfaces and ensure type safety across the bridge boundary.

For complete documentation on Swift/Kotlin implementations, attachment handling, and native module verification, see [Mobile Native Modules](#8.2).

Sources:
`[apps/mobile/src/Stack.tsx:50-80]()`

---

## Build Configuration & Distribution

Native builds, application identifiers, bundle schemes, and variant-specific branding assets are configured centrally through Expo app configuration files. Automated build pipelines, EAS build profiles, fingerprinting for build caching, and store deployments are managed via CI workflows and release scripts `[apps/mobile/src/persistence/mobile-preferences.ts:1-30]()`.

```mermaid
---
title: "Mobile Build and Distribution Pipeline"
---
graph TD
    subgraph "Build Configuration"
        AppConfig["app.config.ts"]
        Preferences["mobile-preferences.ts"]
    end
    subgraph "EAS Build Infrastructure"
        Fingerprint["Build Fingerprinting"]
        TaskCache["infra/task-cache"]
    end
    subgraph "Continuous Integration"
        Workflow["GitHub Workflows"]
        AppStore["TestFlight / Google Play"]
    end

    AppConfig --> Fingerprint
    Preferences --> Fingerprint
    Fingerprint --> TaskCache
    TaskCache --> Workflow
    Workflow --> AppStore
```

- **App Variants & Branding**: Configures variant resolution (`development`, `preview`, `production`) and compiles icons, splash screens, and package identifiers.
- **Continuous Integration**: Automates EAS builds, native fingerprint calculation, caching via `infra/task-cache`, and store publishing.

For complete documentation on EAS profiles, fingerprinting, CI workflows, and client caching, see [Mobile Build & Distribution](#8.3).

Sources:
`[apps/mobile/src/persistence/mobile-preferences.ts:1-30]()`

---

# Page: Mobile Architecture & Features

# Mobile Architecture & Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/deps/react-native-screens-5.0.0-t3.58.tgz](apps/mobile/deps/react-native-screens-5.0.0-t3.58.tgz)
- [apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml](apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml)
- [apps/mobile/src/Stack.tsx](apps/mobile/src/Stack.tsx)
- [apps/mobile/src/components/ui/AppSymbol.android.tsx](apps/mobile/src/components/ui/AppSymbol.android.tsx)
- [apps/mobile/src/components/ui/AppSymbol.tsx](apps/mobile/src/components/ui/AppSymbol.tsx)
- [apps/mobile/src/components/ui/Button.android.tsx](apps/mobile/src/components/ui/Button.android.tsx)
- [apps/mobile/src/components/ui/Button.tsx](apps/mobile/src/components/ui/Button.tsx)
- [apps/mobile/src/components/ui/GlassSurface.tsx](apps/mobile/src/components/ui/GlassSurface.tsx)
- [apps/mobile/src/components/ui/ScreenScrollView.tsx](apps/mobile/src/components/ui/ScreenScrollView.tsx)
- [apps/mobile/src/components/ui/Toast.tsx](apps/mobile/src/components/ui/Toast.tsx)
- [apps/mobile/src/features/archive/ArchivedThreadsScreen.tsx](apps/mobile/src/features/archive/ArchivedThreadsScreen.tsx)
- [apps/mobile/src/features/files/FileTreeBrowser.tsx](apps/mobile/src/features/files/FileTreeBrowser.tsx)
- [apps/mobile/src/features/files/SourceFileSurface.tsx](apps/mobile/src/features/files/SourceFileSurface.tsx)
- [apps/mobile/src/features/files/ThreadFilesRouteScreen.tsx](apps/mobile/src/features/files/ThreadFilesRouteScreen.tsx)
- [apps/mobile/src/features/files/fileTree.test.ts](apps/mobile/src/features/files/fileTree.test.ts)
- [apps/mobile/src/features/files/fileTree.ts](apps/mobile/src/features/files/fileTree.ts)
- [apps/mobile/src/features/files/source-file-document.test.ts](apps/mobile/src/features/files/source-file-document.test.ts)
- [apps/mobile/src/features/files/source-file-document.ts](apps/mobile/src/features/files/source-file-document.ts)
- [apps/mobile/src/features/files/thread-file-navigator-pane.tsx](apps/mobile/src/features/files/thread-file-navigator-pane.tsx)
- [apps/mobile/src/features/files/useFileTreeEntries.test.tsx](apps/mobile/src/features/files/useFileTreeEntries.test.tsx)
- [apps/mobile/src/features/files/useFileTreeEntries.ts](apps/mobile/src/features/files/useFileTreeEntries.ts)
- [apps/mobile/src/features/home/ThreadUndoNotice.tsx](apps/mobile/src/features/home/ThreadUndoNotice.tsx)
- [apps/mobile/src/features/home/thread-undo-notice.ts](apps/mobile/src/features/home/thread-undo-notice.ts)
- [apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts](apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts)
- [apps/mobile/src/features/layout/AdaptiveWorkspaceLayout.tsx](apps/mobile/src/features/layout/AdaptiveWorkspaceLayout.tsx)
- [apps/mobile/src/features/layout/adaptive-workspace-context.ts](apps/mobile/src/features/layout/adaptive-workspace-context.ts)
- [apps/mobile/src/features/layout/createWorkspaceStackNavigator.ios.tsx](apps/mobile/src/features/layout/createWorkspaceStackNavigator.ios.tsx)
- [apps/mobile/src/features/layout/inspector-host.android.tsx](apps/mobile/src/features/layout/inspector-host.android.tsx)
- [apps/mobile/src/features/layout/workspace/WorkspaceNativeTabs.ios.tsx](apps/mobile/src/features/layout/workspace/WorkspaceNativeTabs.ios.tsx)
- [apps/mobile/src/features/layout/workspace/WorkspaceRootScreen.tsx](apps/mobile/src/features/layout/workspace/WorkspaceRootScreen.tsx)
- [apps/mobile/src/features/layout/workspace/workspace-tab-navigation.test.ts](apps/mobile/src/features/layout/workspace/workspace-tab-navigation.test.ts)
- [apps/mobile/src/features/layout/workspace/workspace-tab-navigation.ts](apps/mobile/src/features/layout/workspace/workspace-tab-navigation.ts)
- [apps/mobile/src/features/pull-requests/PullRequestAgentRow.tsx](apps/mobile/src/features/pull-requests/PullRequestAgentRow.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestControls.tsx](apps/mobile/src/features/pull-requests/PullRequestControls.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestDiscussionScreen.tsx](apps/mobile/src/features/pull-requests/PullRequestDiscussionScreen.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestFiles.tsx](apps/mobile/src/features/pull-requests/PullRequestFiles.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestInlineCommentScreen.tsx](apps/mobile/src/features/pull-requests/PullRequestInlineCommentScreen.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestMergeControls.tsx](apps/mobile/src/features/pull-requests/PullRequestMergeControls.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestReviewSheet.tsx](apps/mobile/src/features/pull-requests/PullRequestReviewSheet.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestReviewersScreen.tsx](apps/mobile/src/features/pull-requests/PullRequestReviewersScreen.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestRouteScreen.tsx](apps/mobile/src/features/pull-requests/PullRequestRouteScreen.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestSheetContent.tsx](apps/mobile/src/features/pull-requests/PullRequestSheetContent.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestStatusRows.tsx](apps/mobile/src/features/pull-requests/PullRequestStatusRows.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestTimeline.tsx](apps/mobile/src/features/pull-requests/PullRequestTimeline.tsx)
- [apps/mobile/src/features/pull-requests/PullRequestsScreen.tsx](apps/mobile/src/features/pull-requests/PullRequestsScreen.tsx)
- [apps/mobile/src/features/pull-requests/guide/GuideOutline.tsx](apps/mobile/src/features/pull-requests/guide/GuideOutline.tsx)
- [apps/mobile/src/features/pull-requests/guide/PullRequestGuideScreen.tsx](apps/mobile/src/features/pull-requests/guide/PullRequestGuideScreen.tsx)
- [apps/mobile/src/features/pull-requests/guide/ReviewGuideExcerpt.tsx](apps/mobile/src/features/pull-requests/guide/ReviewGuideExcerpt.tsx)
- [apps/mobile/src/features/pull-requests/guide/useReviewGuide.test.tsx](apps/mobile/src/features/pull-requests/guide/useReviewGuide.test.tsx)
- [apps/mobile/src/features/pull-requests/guide/useReviewGuide.ts](apps/mobile/src/features/pull-requests/guide/useReviewGuide.ts)
- [apps/mobile/src/features/pull-requests/pullRequestActions.test.ts](apps/mobile/src/features/pull-requests/pullRequestActions.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestActions.ts](apps/mobile/src/features/pull-requests/pullRequestActions.ts)
- [apps/mobile/src/features/pull-requests/pullRequestAgentTasks.test.ts](apps/mobile/src/features/pull-requests/pullRequestAgentTasks.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestAgentTasks.ts](apps/mobile/src/features/pull-requests/pullRequestAgentTasks.ts)
- [apps/mobile/src/features/pull-requests/pullRequestDiffComments.test.ts](apps/mobile/src/features/pull-requests/pullRequestDiffComments.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestDiffComments.ts](apps/mobile/src/features/pull-requests/pullRequestDiffComments.ts)
- [apps/mobile/src/features/pull-requests/pullRequestLink.ts](apps/mobile/src/features/pull-requests/pullRequestLink.ts)
- [apps/mobile/src/features/pull-requests/pullRequestStatus.test.ts](apps/mobile/src/features/pull-requests/pullRequestStatus.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestStatus.ts](apps/mobile/src/features/pull-requests/pullRequestStatus.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestAction.ts](apps/mobile/src/features/pull-requests/usePullRequestAction.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestActivityFilter.ts](apps/mobile/src/features/pull-requests/usePullRequestActivityFilter.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestAgentActions.ts](apps/mobile/src/features/pull-requests/usePullRequestAgentActions.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestListActions.ts](apps/mobile/src/features/pull-requests/usePullRequestListActions.ts)
- [apps/mobile/src/features/review/ReviewSheet.tsx](apps/mobile/src/features/review/ReviewSheet.tsx)
- [apps/mobile/src/features/settings/SettingsAboutRouteScreen.tsx](apps/mobile/src/features/settings/SettingsAboutRouteScreen.tsx)
- [apps/mobile/src/features/settings/SettingsOpenSourceLicensesRouteScreen.tsx](apps/mobile/src/features/settings/SettingsOpenSourceLicensesRouteScreen.tsx)
- [apps/mobile/src/features/settings/SettingsRouteScreen.tsx](apps/mobile/src/features/settings/SettingsRouteScreen.tsx)
- [apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx](apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx)
- [apps/mobile/src/features/settings/components/SettingsScreen.tsx](apps/mobile/src/features/settings/components/SettingsScreen.tsx)
- [apps/mobile/src/features/settings/useSettingsPageBack.ts](apps/mobile/src/features/settings/useSettingsPageBack.ts)
- [apps/mobile/src/features/threads/NewTaskContextPickerScreens.tsx](apps/mobile/src/features/threads/NewTaskContextPickerScreens.tsx)
- [apps/mobile/src/features/threads/NewTaskDraftScreen.tsx](apps/mobile/src/features/threads/NewTaskDraftScreen.tsx)
- [apps/mobile/src/features/threads/NewTaskRouteScreen.tsx](apps/mobile/src/features/threads/NewTaskRouteScreen.tsx)
- [apps/mobile/src/features/threads/PendingApprovalCard.tsx](apps/mobile/src/features/threads/PendingApprovalCard.tsx)
- [apps/mobile/src/features/threads/ProviderSubagentBar.tsx](apps/mobile/src/features/threads/ProviderSubagentBar.tsx)
- [apps/mobile/src/features/threads/ThreadComposer.tsx](apps/mobile/src/features/threads/ThreadComposer.tsx)
- [apps/mobile/src/features/threads/ThreadCreationFailedCard.tsx](apps/mobile/src/features/threads/ThreadCreationFailedCard.tsx)
- [apps/mobile/src/features/threads/ThreadDetailScreen.tsx](apps/mobile/src/features/threads/ThreadDetailScreen.tsx)
- [apps/mobile/src/features/threads/ThreadPullRequestsSheet.tsx](apps/mobile/src/features/threads/ThreadPullRequestsSheet.tsx)
- [apps/mobile/src/features/threads/ThreadRouteScreen.tsx](apps/mobile/src/features/threads/ThreadRouteScreen.tsx)
- [apps/mobile/src/features/threads/ThreadSettingsSheet.tsx](apps/mobile/src/features/threads/ThreadSettingsSheet.tsx)
- [apps/mobile/src/features/threads/git/GitBranchesSheet.occupancy.test.tsx](apps/mobile/src/features/threads/git/GitBranchesSheet.occupancy.test.tsx)
- [apps/mobile/src/features/threads/git/GitBranchesSheet.test.tsx](apps/mobile/src/features/threads/git/GitBranchesSheet.test.tsx)
- [apps/mobile/src/features/threads/git/GitBranchesSheet.tsx](apps/mobile/src/features/threads/git/GitBranchesSheet.tsx)
- [apps/mobile/src/features/threads/git/GitCommitSheet.tsx](apps/mobile/src/features/threads/git/GitCommitSheet.tsx)
- [apps/mobile/src/features/threads/git/GitConfirmSheet.tsx](apps/mobile/src/features/threads/git/GitConfirmSheet.tsx)
- [apps/mobile/src/features/threads/git/GitOverviewSheet.tsx](apps/mobile/src/features/threads/git/GitOverviewSheet.tsx)
- [apps/mobile/src/features/threads/git/gitSheetComponents.tsx](apps/mobile/src/features/threads/git/gitSheetComponents.tsx)
- [apps/mobile/src/features/threads/new-task-flow-provider.tsx](apps/mobile/src/features/threads/new-task-flow-provider.tsx)
- [apps/mobile/src/features/threads/new-task-project-selection.test.ts](apps/mobile/src/features/threads/new-task-project-selection.test.ts)
- [apps/mobile/src/features/threads/new-task-project-selection.ts](apps/mobile/src/features/threads/new-task-project-selection.ts)
- [apps/mobile/src/features/threads/thread-inspector-navigation.test.tsx](apps/mobile/src/features/threads/thread-inspector-navigation.test.tsx)
- [apps/mobile/src/features/threads/thread-inspector-navigation.ts](apps/mobile/src/features/threads/thread-inspector-navigation.ts)
- [apps/mobile/src/features/threads/thread-settings-sheet-state.test.ts](apps/mobile/src/features/threads/thread-settings-sheet-state.test.ts)
- [apps/mobile/src/features/threads/thread-settings-sheet-state.ts](apps/mobile/src/features/threads/thread-settings-sheet-state.ts)
- [apps/mobile/src/features/threads/use-composer-command-menu.select.test.tsx](apps/mobile/src/features/threads/use-composer-command-menu.select.test.tsx)
- [apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts](apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts)
- [apps/mobile/src/lib/layout.test.ts](apps/mobile/src/lib/layout.test.ts)
- [apps/mobile/src/lib/layout.ts](apps/mobile/src/lib/layout.ts)
- [apps/mobile/src/lib/modelOptions.test.ts](apps/mobile/src/lib/modelOptions.test.ts)
- [apps/mobile/src/lib/modelOptions.ts](apps/mobile/src/lib/modelOptions.ts)
- [apps/mobile/src/lib/storage.test.ts](apps/mobile/src/lib/storage.test.ts)
- [apps/mobile/src/native/NativeColumnContent.ios.tsx](apps/mobile/src/native/NativeColumnContent.ios.tsx)
- [apps/mobile/src/native/StackHeader.tsx](apps/mobile/src/native/StackHeader.tsx)
- [apps/mobile/src/native/V5StackHeader.ios.tsx](apps/mobile/src/native/V5StackHeader.ios.tsx)
- [apps/mobile/src/native/v5-workspace-context.tsx](apps/mobile/src/native/v5-workspace-context.tsx)
- [apps/mobile/src/persistence/mobile-preferences.ts](apps/mobile/src/persistence/mobile-preferences.ts)
- [apps/mobile/src/state/query.ts](apps/mobile/src/state/query.ts)
- [apps/mobile/src/state/thread-model-selection.ts](apps/mobile/src/state/thread-model-selection.ts)
- [apps/mobile/src/state/thread-task-permissions.test.ts](apps/mobile/src/state/thread-task-permissions.test.ts)
- [apps/mobile/src/state/use-composer-drafts.test.ts](apps/mobile/src/state/use-composer-drafts.test.ts)
- [apps/mobile/src/state/use-composer-drafts.ts](apps/mobile/src/state/use-composer-drafts.ts)
- [apps/mobile/src/state/use-thread-composer-state.ts](apps/mobile/src/state/use-thread-composer-state.ts)
- [apps/mobile/vite.config.ts](apps/mobile/vite.config.ts)
- [apps/web/src/components/ChatView.modelPick.browser.test.tsx](apps/web/src/components/ChatView.modelPick.browser.test.tsx)
- [apps/web/src/components/chat/DraftHeroHeadline.tsx](apps/web/src/components/chat/DraftHeroHeadline.tsx)
- [apps/web/src/components/chat/DraftProjectName.tsx](apps/web/src/components/chat/DraftProjectName.tsx)
- [apps/web/src/components/chat/useComposerSelection.ts](apps/web/src/components/chat/useComposerSelection.ts)
- [apps/web/src/components/pullRequest/guide/GuideProse.tsx](apps/web/src/components/pullRequest/guide/GuideProse.tsx)
- [apps/web/src/composerDraftStore.test.ts](apps/web/src/composerDraftStore.test.ts)
- [apps/web/src/composerDraftStore.ts](apps/web/src/composerDraftStore.ts)
- [apps/web/src/hooks/useHandleNewThread.test.ts](apps/web/src/hooks/useHandleNewThread.test.ts)
- [apps/web/src/hooks/useHandleNewThread.ts](apps/web/src/hooks/useHandleNewThread.ts)
- [apps/web/src/routes/_chat.tsx](apps/web/src/routes/_chat.tsx)
- [docs/operations/mobile-screens-fork.md](docs/operations/mobile-screens-fork.md)
- [packages/contracts/src/pullRequest.test.ts](packages/contracts/src/pullRequest.test.ts)

</details>



## Purpose and Scope
This document details the architecture and features of the T3Code mobile application (`apps/mobile`), a cross-platform Expo and React Native client. It covers application structure, build variants, static navigation flows, thread list and navigation mechanics, thread detail and composer flows, work log rendering, adaptive workspace layouts, git sheets, pull request screens, file screens, cloud environment linking, and client-runtime reuse.

Sources: [apps/mobile/src/Stack.tsx:1-25]()

---

## Application Structure & Build Variants

The mobile codebase is structured as an Expo-managed React Native project supporting multiple independent build variants configured via Expo Application Services (EAS). These variants run side-by-side using unique bundle identifiers and URL schemes.

The build system leverages Expo Fingerprinting and a `runtimeVersion` update policy to synchronize over-the-air (OTA) updates with compatible native binary patches. State management is bound to atom registries via `@effect/atom-react` (`RegistryContext`) and shared client-runtime atoms. Vite test configurations in `apps/mobile/vite.config.ts` manage unit and React-rendering test suites with React Compiler integration.

Sources: [apps/mobile/src/Stack.tsx:1-25](), [apps/mobile/vite.config.ts:70-135]()

---

## Navigation & Adaptive Workspace Layouts

The application uses React Navigation's static navigation combined with custom stack navigators (`RootStack`) [apps/mobile/src/Stack.tsx:46-60](). Layout adaptation is handled by `AdaptiveWorkspaceLayout` [apps/mobile/src/features/layout/AdaptiveWorkspaceLayout.tsx:1-13](), which evaluates screen geometry to support two primary display modes:
- **Phone (Stacked) Layout:** Standard push/pop navigation with vertically stacked screens and sheet presentation.
- **Tablet (Split View) Layout:** Uses persistent sidebars (`WorkspaceThreadSidebar`) [apps/mobile/src/features/layout/workspace/WorkspaceThreadSidebar.tsx:1-95]() integrated with native auxiliary pane roles (`useWorkspacePaneState`) [apps/mobile/src/features/layout/AdaptiveWorkspaceLayout.tsx:9-13]() and workspace tab controllers (`WorkspaceTabsContext`) [apps/mobile/src/features/layout/workspace/WorkspaceTabsContext.ios.tsx]().

### Diagram: Navigation Routing to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        HomeNav["Home Screen Navigation"]
        ThreadViewNav["Thread Detail Navigation"]
        NewTaskFlowNav["New Task Draft Flow"]
        FileBrowserNav["File Navigator View"]
    end

    subgraph "Code Entity Space"
        RootStack["RootStack"]
        HomeScreen["WorkspaceRootScreen"]
        Sidebar["WorkspaceThreadSidebar"]
        ThreadRouteScreen["ThreadRouteScreen"]
        ThreadDetailScreen["ThreadDetailScreen"]
        NewTaskDraftScreen["NewTaskDraftScreen"]
        ThreadFilesRouteScreen["ThreadFilesTreeScreen"]
    end

    HomeNav --> RootStack
    RootStack --> HomeScreen
    RootStack --> Sidebar

    ThreadViewNav --> ThreadRouteScreen
    ThreadRouteScreen --> ThreadDetailScreen

    NewTaskFlowNav --> NewTaskDraftScreen
    FileBrowserNav --> ThreadFilesRouteScreen
```
Sources: [apps/mobile/src/Stack.tsx:46-95](), [apps/mobile/src/features/layout/workspace/WorkspaceRootScreen.tsx](), [apps/mobile/src/features/layout/workspace/WorkspaceThreadSidebar.tsx:1-95](), [apps/mobile/src/features/threads/ThreadRouteScreen.tsx:100-115]()

---

## Thread List & Navigation Mechanics

The application utilizes thread list controllers to manage thread shells, sort orders, active stream states, and settled history shelves.

### Thread List Architecture
- Virtualized lists are powered by `@legendapp/list/reanimated` (`AnimatedLegendList`) for high-performance recycling during streaming updates.
- Status classification categorizes threads into operational states: approval, input, working, waiting, failed, limited, or ready.
- Settled threads are paged using defined initial and page count thresholds.

Sources: [apps/mobile/src/features/threads/ThreadRouteScreen.tsx:1-85]()

---

## Thread Detail, Composer & New Task Flows

The `ThreadDetailScreen`, `ThreadComposer`, and `NewTaskDraftScreen` components coordinate conversation timelines, prompting, and task generation.

### Key Composables & State Management
- **`ThreadDetailScreen`:** Renders message feeds, interactive approval cards, user input prompts, and keyboard-sticky layout containers (`KeyboardStickyView`) [apps/mobile/src/features/threads/ThreadDetailScreen.tsx:100-118]().
- **`ThreadComposer`:** Manages message composition, prompt attachments, multi-model selection via `buildModelOptions`, and outbox queuing via `enqueueThreadOutboxMessage` [apps/mobile/src/features/threads/ThreadComposer.tsx:60-84]().
- **`NewTaskDraftScreen`:** Coordinates branch selection, worktree/local workspace modes (`NewTaskWorkspaceIcon`), and draft persistence through `composerContextImportsAtom` and draft store helpers [apps/mobile/src/features/threads/NewTaskDraftScreen.tsx:40-75]().

### Diagram: Thread Composer & Execution Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt Entry"]
        AttachmentSelection["Attachment & Model Selection"]
        OutboxDispatch["Outbox Message Dispatch"]
    end

    subgraph "Code Entity Space"
        ThreadComposer["ThreadComposer"]
        ComposerEditor["ComposerEditor"]
        EnqueueOutbox["enqueueThreadOutboxMessage"]
        StateComposerState["useThreadComposerState"]
    end

    UserPrompt --> ThreadComposer
    ThreadComposer --> ComposerEditor
    AttachmentSelection --> ThreadComposer
    ThreadComposer --> StateComposerState
    StateComposerState --> EnqueueOutbox
```
Sources: [apps/mobile/src/features/threads/ThreadDetailScreen.tsx:1-50](), [apps/mobile/src/features/threads/ThreadComposer.tsx:60-120](), [apps/mobile/src/features/threads/NewTaskDraftScreen.tsx:40-90]()

---

## Work Log Rendering

Work logs and turn items provide granular visibility into subagent execution, file edits, and terminal outputs. 
- The client derives visible turn items through `useSelectedThreadVisibleTurnItems` [apps/mobile/src/state/use-thread-detail.ts:109]().
- Streaming states and runtime activities are tracked via `deriveThreadActivityRun` and `useThreadStatusAnnouncements` [apps/mobile/src/state/use-thread-composer-state.ts:15-30](), rendering progress pills and background task sheets (`ThreadBackgroundWorkSheet`) [apps/mobile/src/Stack.tsx:60-67]().

Sources: [apps/mobile/src/state/use-thread-composer-state.ts:15-35](), [apps/mobile/src/Stack.tsx:60-70]()

---

## Git Sheets, PR Screens & File Screens

The mobile client embeds full version control and code review capabilities directly into native sheets and screens:
- **Git Sheets:** `GitOverviewSheet`, `GitBranchesSheet`, and `GitCommitSheet` manage branch checkouts, worktree creation modes, and quick commit actions [apps/mobile/src/Stack.tsx:55-65]().
- **Pull Request Screens:** `PullRequestRouteScreen` handles PR overview timelines, diff rendering via `nativeReviewDiffSurface`, inline comments, review drafts, and merge controls [apps/mobile/src/features/pull-requests/PullRequestRouteScreen.tsx:1-110]().
- **File Screens:** `ThreadFilesTreeScreen`, `ThreadFileScreen`, and `AttachmentFileScreen` provide hierarchical file browsing, syntax-highlighted code views, and zip archive/media inspection [apps/mobile/src/Stack.tsx:45-50]().

Sources: [apps/mobile/src/Stack.tsx:45-65](), [apps/mobile/src/features/pull-requests/PullRequestRouteScreen.tsx:1-110]()

---

## Cloud Environment Linking & Remote Execution

The mobile client bridges local UI operations with remote orchestration environments and server runtimes.

- **Remote Connections:** Managed via remote connection registries (`useRemoteConnections`) to track target endpoint states and connection phases [apps/mobile/src/features/threads/ThreadRouteScreen.tsx:60-65]().
- **Agent Awareness & Live Activities:** Background tasks arm OS live activities and push notifications through `armAgentAwarenessLiveActivityForLocalWork` [apps/mobile/src/features/threads/ThreadComposer.tsx:55-60]().
- **Client-Runtime Reuse:** Shares state atoms, RPC contracts, and workflow logic directly from `@t3tools/client-runtime` and `@t3tools/contracts` [apps/mobile/src/features/threads/ThreadDetailScreen.tsx:25-35]().

Sources: [apps/mobile/src/features/threads/ThreadRouteScreen.tsx:60-65](), [apps/mobile/src/features/threads/ThreadComposer.tsx:55-60](), [apps/mobile/src/features/threads/ThreadDetailScreen.tsx:25-35]()

---

# Page: Mobile Native Modules

# Mobile Native Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/modules/t3-composer-editor/android/build.gradle](apps/mobile/modules/t3-composer-editor/android/build.gradle)
- [apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ChipIcons.kt](apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ChipIcons.kt)
- [apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ComposerEditorView.kt](apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ComposerEditorView.kt)
- [apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ContextChip.kt](apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ContextChip.kt)
- [apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerContentWidthTest.kt](apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerContentWidthTest.kt)
- [apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPasteTest.kt](apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPasteTest.kt)
- [apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPlaceholderTest.kt](apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPlaceholderTest.kt)
- [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorModule.swift](apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorModule.swift)
- [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift](apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift)
- [apps/mobile/modules/t3-composer-editor/tests/ios/main.swift](apps/mobile/modules/t3-composer-editor/tests/ios/main.swift)
- [apps/mobile/modules/t3-composer-editor/tests/run-ios.sh](apps/mobile/modules/t3-composer-editor/tests/run-ios.sh)
- [apps/mobile/src/components/ComposerAttachmentStrip.tsx](apps/mobile/src/components/ComposerAttachmentStrip.tsx)
- [apps/mobile/src/components/ComposerEditor.ios.test.tsx](apps/mobile/src/components/ComposerEditor.ios.test.tsx)
- [apps/mobile/src/features/sharing/incoming-share-model.test.ts](apps/mobile/src/features/sharing/incoming-share-model.test.ts)
- [apps/mobile/src/features/sharing/incoming-share-model.ts](apps/mobile/src/features/sharing/incoming-share-model.ts)
- [apps/mobile/src/features/threads/worktree-setup-card.tsx](apps/mobile/src/features/threads/worktree-setup-card.tsx)
- [apps/mobile/src/lib/attachmentUpload.test.ts](apps/mobile/src/lib/attachmentUpload.test.ts)
- [apps/mobile/src/lib/attachmentUpload.ts](apps/mobile/src/lib/attachmentUpload.ts)
- [apps/mobile/src/lib/composer-image-schema.ts](apps/mobile/src/lib/composer-image-schema.ts)
- [apps/mobile/src/lib/composerFiles.test.ts](apps/mobile/src/lib/composerFiles.test.ts)
- [apps/mobile/src/lib/composerImageFit.ts](apps/mobile/src/lib/composerImageFit.ts)
- [apps/mobile/src/lib/composerImages.test.ts](apps/mobile/src/lib/composerImages.test.ts)
- [apps/mobile/src/lib/composerImages.ts](apps/mobile/src/lib/composerImages.ts)
- [apps/mobile/src/lib/contextChipIconSource.ts](apps/mobile/src/lib/contextChipIconSource.ts)
- [apps/mobile/src/lib/nativeComposerTheme.test.ts](apps/mobile/src/lib/nativeComposerTheme.test.ts)
- [apps/mobile/src/lib/nativeComposerTheme.ts](apps/mobile/src/lib/nativeComposerTheme.ts)
- [apps/mobile/src/lib/sentImageHandoff.ts](apps/mobile/src/lib/sentImageHandoff.ts)
- [apps/mobile/src/native/T3ComposerEditor.ios.tsx](apps/mobile/src/native/T3ComposerEditor.ios.tsx)
- [apps/mobile/src/native/T3ComposerEditor.native.tsx](apps/mobile/src/native/T3ComposerEditor.native.tsx)
- [apps/mobile/src/native/T3ComposerEditor.tsx](apps/mobile/src/native/T3ComposerEditor.tsx)
- [apps/mobile/src/native/T3ComposerEditor.types.ts](apps/mobile/src/native/T3ComposerEditor.types.ts)
- [apps/mobile/src/native/composerEditorRevision.test.ts](apps/mobile/src/native/composerEditorRevision.test.ts)
- [apps/mobile/src/native/composerEditorRevision.ts](apps/mobile/src/native/composerEditorRevision.ts)
- [packages/client-runtime/src/imageAttachmentSize.ts](packages/client-runtime/src/imageAttachmentSize.ts)

</details>



## Purpose and Scope
This page covers the implementation details of `apps/mobile/modules` [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:1-3](), which houses custom Swift and Kotlin Expo modules for the mobile application. Key components include the high-performance `t3-composer-editor` module, the `t3-terminal` PTY integration module, native UI controls, stack headers, composer image and attachment handling pipelines [apps/mobile/src/lib/composerImages.ts:1-27](), and the native module test harnesses.

---

## 1. The `t3-composer-editor` Expo Module

The `t3-composer-editor` module provides a native text input component optimized for rich prompt composition, inline token chips (mentions, files, skills), autocorrect handling, and rapid payload synchronization between React Native and the underlying native text view (`UITextView` on iOS [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:74-86]() and `SelectionAwareEditText` on Android [apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ComposerEditorView.kt:53-58]()).

### Synchronization and Revision Control
To prevent cursor jumps and race conditions during typing, autocorrect, and asynchronous state updates from the server, the editor implements a strict revision and echo-checking protocol managed by `composerEditorRevision.ts` [apps/mobile/src/native/composerEditorRevision.ts:1-42]() and synchronized via `ComposerControlledDocumentPayload` [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:30-37](). 

Key synchronization fields include:
- `value`: Serialized string representing the document content.
- `selection`: Current cursor offsets (`ComposerSelectionPayload`) [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:25-28]().
- `tokensJson`: JSON payload defining inline token positions and styling.
- `mostRecentEventCount`: Monotonically increasing revision counter.
- `isNativeEcho`: Boolean indicating whether the update reflects an acknowledgment of a native-originated change.
- `resetGeneration`: Generation counter used to clear drafts (e.g., after sending a message) without dropping uncommitted typing or pending autocorrect changes.

```mermaid
title "Composer Synchronization Data Flow"
graph TD
    JS["ComposerEditor (React)"] -->|setControlledDocumentJson| NativeView["T3ComposerEditorView (Swift/Kotlin)"]
    NativeView -->|isNativeEcho check| RevisionCheck["composerEditorRevision.ts"]
    RevisionCheck -->|Applies / Rejects Stale Value| TextView["UITextView / SelectionAwareEditText"]
    TextView -->|onComposerChange Event| JS
    
    sub5["Code Entity Space"]
    JS -.->|uses| CodeRef1["[apps/mobile/src/native/T3ComposerEditor.ios.tsx:88-123]()"]
    NativeView -.->|implemented by| CodeRef2["[apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:30-37]()"]
    RevisionCheck -.->|defined in| CodeRef3["[apps/mobile/src/native/composerEditorRevision.ts:1-42]()"]
```
*Sources: [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:30-37](), [apps/mobile/src/native/T3ComposerEditor.ios.tsx:88-123](), [apps/mobile/src/native/composerEditorRevision.ts:1-42]()*

### Key Commands and Shortcuts
On iOS, `ComposerTextView` overrides `keyCommands` to capture hardware keyboard shortcuts (e.g., `Return` to send, `Cmd+Return` for alternate actions, `Shift+Return` for new lines, and `Cmd+Shift+V` for inline text paste) [apps/mobile/modules/t3-composer-editor/ios/T3ComposerEditorView.swift:102-162](). On Android, custom gestures and input connection interceptors handle context chip taps and keyboard-based clipboard insertion limits [apps/mobile/modules/t3-composer-editor/android/src/main/java/expo/modules/t3composereditor/T3ComposerEditorView.kt:117-177]().

---

## 2. Composer Image and Attachment Pipeline

The mobile app supports multi-modal prompt inputs, allowing users to attach local images, videos, and text files. This pipeline is managed by `composerImages.ts` [apps/mobile/src/lib/composerImages.ts:1-35]() in conjunction with `expo-file-system` and `expo-image-manipulator` [apps/mobile/src/lib/composerImages.test.ts:36-39]().

### Attachment Lifecycle and Persistence
1. **Selection & Picking**: Users select media through image/document pickers. Files are checked against size limits such as `PROVIDER_SEND_TURN_MAX_IMAGE_BYTES` [apps/mobile/src/lib/composerImages.ts:8-9]() and `PROVIDER_SEND_TURN_MAX_FILE_BYTES`.
2. **Atomic Persistence**: Files are copied or persisted into a dedicated document subdirectory (`t3-composer-paste`) using atomic file operations (`writeFileAtomically`) [apps/mobile/src/lib/composerImages.ts:62-66]() to prevent partial writes.
3. **Image Resizing & Rendering**: Unsupported image formats (e.g., `HEIC`/`HEIF`) are rendered to JPEG via `ImageManipulator` before upload [apps/mobile/src/lib/composerImages.test.ts:159-179]().
4. **Upload State & Retry**: The `ComposerAttachmentStrip` component monitors upload progress, allowing users to retry failed uploads or inspect attachment dimensions [apps/mobile/src/components/ComposerAttachmentStrip.tsx:63-96]().

```mermaid
title "Attachment Persistence & Upload Lifecycle"
graph TD
    Picker["pickComposerImages / pickComposerFiles"] -->|DraftComposerAttachment| Persistence["persistComposerAttachmentFile"]
    Persistence -->|Atomic Write| FileSystem["expo-file-system (Document Directory)"]
    FileSystem -->|FileBackedAttachment| Strip["ComposerAttachmentStrip.tsx"]
    Strip -->|Upload State Progress| UploadService["attachmentUpload.ts"]
    UploadService -->|Signed URL PUT Request| Server["Backend Server API"]

    sub6["Code Entity Space"]
    Persistence -.->|implemented in| CodeRef4["[apps/mobile/src/lib/composerImages.ts:122-190]()"]
    Strip -.->|rendered by| CodeRef5["[apps/mobile/src/components/ComposerAttachmentStrip.tsx:62-97]()"]
    UploadService -.->|managed by| CodeRef6["[apps/mobile/src/lib/attachmentUpload.ts:1-96]()"]
```
*Sources: [apps/mobile/src/lib/composerImages.ts:122-190](), [apps/mobile/src/components/ComposerAttachmentStrip.tsx:62-97](), [apps/mobile/src/lib/attachmentUpload.ts:1-96]()*

---

## 3. Native Controls, Terminals, and Worktree Cards

Beyond the composer editor, `apps/mobile/modules` includes specialized native UI wrappers and widgets:
- **`t3-terminal`**: Provides direct PTY integration and terminal emulation rendering for mobile thread interaction drawers.
- **`WorktreeSetupCard`**: Renders live worktree setup progression, tracking stage states (`pending`, `running`, `done`, `failed`) and calculating elapsed durations [apps/mobile/src/features/threads/worktree-setup-card.tsx:29-67]().
- **Native Stack Headers**: Platform-adapted navigation headers ensuring smooth transition animations and correct safe-area padding across iOS and Android.

*Sources: [apps/mobile/src/features/threads/worktree-setup-card.tsx:20-67]()*

---

## 4. Native Static Checks & Test Harnesses

To ensure native module stability across platform updates, test suites validate editor synchronization, text pasting, and memory management without requiring full device deployments.

- **iOS Swift Test Harness**: Located in `apps/mobile/modules/t3-composer-editor/tests/ios/main.swift`, this standalone Swift script exercises autocorrect preservation, reset generation boundaries, uncommitted IME composition states, and chip relocation logic [apps/mobile/modules/t3-composer-editor/tests/ios/main.swift:52-138]().
- **Android Robolectric Tests**: Located in `apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPasteTest.kt`, these JVM-based tests verify text shortcut handling, keyboard clipboard insertions, input limit enforcement, and undo stack integrity [apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPasteTest.kt:33-106]().

*Sources: [apps/mobile/modules/t3-composer-editor/tests/ios/main.swift:1-138](), [apps/mobile/modules/t3-composer-editor/android/src/test/java/expo/modules/t3composereditor/ComposerPasteTest.kt:33-106]()*

---

# Page: Mobile Build & Distribution

# Mobile Build & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-mobile/SKILL.md](.agents/skills/test-t3-mobile/SKILL.md)
- [.github/workflows/mobile-eas-production.yml](.github/workflows/mobile-eas-production.yml)
- [.gitignore](.gitignore)
- [apps/mobile/README.md](apps/mobile/README.md)
- [apps/mobile/app.config.ts](apps/mobile/app.config.ts)
- [apps/mobile/assets/android-icon-background-dev.png](apps/mobile/assets/android-icon-background-dev.png)
- [apps/mobile/assets/android-icon-background-nightly.png](apps/mobile/assets/android-icon-background-nightly.png)
- [apps/mobile/assets/android-icon-foreground.png](apps/mobile/assets/android-icon-foreground.png)
- [apps/mobile/assets/android-splash-icon-dev.png](apps/mobile/assets/android-splash-icon-dev.png)
- [apps/mobile/assets/android-splash-icon-nightly.png](apps/mobile/assets/android-splash-icon-nightly.png)
- [apps/mobile/assets/android-splash-icon-prod.png](apps/mobile/assets/android-splash-icon-prod.png)
- [apps/mobile/eas.json](apps/mobile/eas.json)
- [apps/mobile/fingerprint.config.js](apps/mobile/fingerprint.config.js)
- [apps/mobile/modules/t3-terminal/T3TerminalNative.podspec](apps/mobile/modules/t3-terminal/T3TerminalNative.podspec)
- [assets/README.md](assets/README.md)
- [infra/task-cache/README.md](infra/task-cache/README.md)
- [infra/task-cache/alchemy.run.ts](infra/task-cache/alchemy.run.ts)
- [infra/task-cache/package.json](infra/task-cache/package.json)
- [infra/task-cache/src/Cleanup.test.ts](infra/task-cache/src/Cleanup.test.ts)
- [infra/task-cache/src/Cleanup.ts](infra/task-cache/src/Cleanup.ts)
- [infra/task-cache/src/NativeClients.test.ts](infra/task-cache/src/NativeClients.test.ts)
- [infra/task-cache/src/NativeClients.ts](infra/task-cache/src/NativeClients.ts)
- [infra/task-cache/src/observability.ts](infra/task-cache/src/observability.ts)
- [infra/task-cache/src/resources.ts](infra/task-cache/src/resources.ts)
- [infra/task-cache/src/worker.ts](infra/task-cache/src/worker.ts)
- [scripts/export-android-icons.ts](scripts/export-android-icons.ts)
- [scripts/export-brand-icons.ts](scripts/export-brand-icons.ts)
- [scripts/lib/brand-assets.ts](scripts/lib/brand-assets.ts)
- [scripts/mobile-native-client.test.ts](scripts/mobile-native-client.test.ts)
- [scripts/mobile-native-client.ts](scripts/mobile-native-client.ts)

</details>



The mobile build and distribution pipeline manages Expo Application Services (EAS) builds, Over-the-Air (OTA) updates, build variant configuration, native fingerprinting for cache reuse, dynamic app branding injection, CI automation via GitHub workflows, and native client caching via the shared task cache infrastructure.

---

## Build Variants and Profiles

The mobile application defines three build variants in `apps/mobile/app.config.ts`: `development`, `preview`, and `production` [apps/mobile/app.config.ts:6-11](). These variants determine application names, URI schemes, reverse-DNS identifiers, and auth relying parties.

| Variant       | App Name          | Bundle ID / Package         | Scheme          | Purpose                                        |
|---------------|-------------------|-----------------------------|-----------------|------------------------------------------------|
| `development` | T3 Code Dev       | `com.t3tools.t3code.dev`    | `t3code-dev`    | Local development with Expo Dev Client.        |
| `preview`     | T3 Code Preview   | `com.t3tools.t3code.preview`| `t3code-preview`| Internal persistent builds for QA and testing. |
| `production`  | T3 Code           | `com.t3tools.t3code`        | `t3code`        | Store releases for App Store and Google Play.  |

Variant resolution is driven by the `APP_VARIANT` environment variable through `resolveAppVariant` [apps/mobile/app.config.ts:107-118](). Corresponding build profiles defined in `apps/mobile/eas.json` establish parameters such as corepack enforcement, node memory limits, distribution channels, build types (like APKs for preview:dev), and iOS build images [apps/mobile/eas.json:1-85]().

Diagram: Build Variant Resolution and Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "VariantResolver"["Variant Resolver Function"]
        "ConfigMapping"["Variant Configuration Map"]
    end

    subgraph "CodeEntitySpace"
        "VariantResolver" --> "resolveAppVariant[apps/mobile/app.config.ts:107-118]"
        "ConfigMapping" --> "VARIANT_CONFIG[apps/mobile/app.config.ts:80-105]"
    end
```
Sources: [apps/mobile/app.config.ts:6-11](), [apps/mobile/app.config.ts:80-118](), [apps/mobile/eas.json:1-85]()

---

## Runtime Versioning & Fingerprinting

To optimize CI build reuse and ensure OTA update compatibility, the mobile package employs Expo Fingerprinting:
- The runtime version policy switches between `"appVersion"` for development and `"fingerprint"` for preview/production releases based on `MOBILE_VERSION_POLICY` [apps/mobile/app.config.ts:15-17]().
- Native code structure, configuration plugins, and dependencies are hashed into a native fingerprint.
- OTA updates published via EAS verify this fingerprint match before executing code swaps on the client.
- Local native client installation tools such as `ensureClient` and `hashBundle` leverage cryptographic hashing to verify bundle integrity [scripts/mobile-native-client.ts:59-134]().

Diagram: Runtime Fingerprint and Client Verification Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "FingerprintPolicy"["Runtime Version Policy"]
        "BundleHinter"["Bundle Hash Utility"]
        "ClientEnsure"["Client Assurance Routine"]
    end

    subgraph "CodeEntitySpace"
        "FingerprintPolicy" --> "runtimeVersionPolicy[apps/mobile/app.config.ts:15-17]"
        "BundleHinter" --> "hashBundle[scripts/mobile-native-client.ts:95-134]"
        "ClientEnsure" --> "ensureClient[scripts/mobile-native-client.ts:59-83]"
    end
```
Sources: [apps/mobile/app.config.ts:15-17](), [apps/mobile/fingerprint.config.js:1-1](), [scripts/mobile-native-client.ts:59-134]()

---

## Native Client Caching via Infrastructure Task-Cache

Simulator and emulator development clients for `scripts/mobile-native-client.ts` are stored and retrieved through a dedicated `-native-clients` Cloudflare R2 bucket managed by `infra/task-cache/src/NativeClients.ts` [infra/task-cache/README.md:54-56](). 

- **Route Structure**: Endpoints are routed via `/projects/t3code/native-clients/<platform>/<variant>/<expo-fingerprint>` [infra/task-cache/src/NativeClients.ts:8-43]().
- **Multipart Uploads**: Writers upload binaries through R2 multipart operations in 64 MB parts to accommodate worker request limits [infra/task-cache/README.md:56]().
- **Metadata Validation**: The bundle digest computed during local building is stored in object metadata (`X-T3-Digest`) and verified by the client prior to installation [infra/task-cache/src/NativeClients.ts:126-146]().

Diagram: Native Client Storage & Retrieval Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "NativeClientScript"["Native Client Script"]
        "TaskCacheWorker"["Task Cache Native Route"]
        "R2Storage"["R2 Bucket Storage"]
    end

    subgraph "CodeEntitySpace"
        "NativeClientScript" --> "ensureClient[scripts/mobile-native-client.ts:59-83]"
        "TaskCacheWorker" --> "NativeClients[infra/task-cache/src/NativeClients.ts:26-29]"
        "R2Storage" --> "Bindings[infra/task-cache/src/NativeClients.ts:15-24]"
    end
```
Sources: [scripts/mobile-native-client.ts:59-83](), [infra/task-cache/src/NativeClients.ts:8-166](), [infra/task-cache/README.md:54-56]()

---

## EAS Builds and CI Integration

Mobile CI is handled via GitHub workflows under `.github/workflows/`.

### Production & OTA Workflow (`mobile-eas-production.yml`)
Triggered on pushes to `main` or manual dispatches [.github/workflows/mobile-eas-production.yml:24-60](). Runs exclusively on Linux runners (pinned via corepack to ensure identical native fingerprint hashing) to build and submit production artifacts to TestFlight and Google Play internal tracks [.github/workflows/mobile-eas-production.yml:3-8](), [apps/mobile/eas.json:1-85](). 

- **Versioning & Reconciliation**: Local builds do not appear in `eas build:list`, so each finished local build pushes a git tag (`mobile-android-build/...` or `mobile-ios-build/...`) read by the reconciliation step.
- **Concurrency Control**: Concurrency groups serialize runs so OTA updates publish strictly in merge order [.github/workflows/mobile-eas-production.yml:79-84]().

Diagram: Mobile CI Workflow Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "ProductionWorkflow"["Production GitHub Workflow"]
        "EASAction"["Expo EAS CLI Action"]
        "NativeClientsRoute"["Native Client Storage"]
    end

    subgraph "CodeEntitySpace"
        "ProductionWorkflow" --> "productionJob[.github/workflows/mobile-eas-production.yml:75-84]"
        "EASAction" --> "eas.json[apps/mobile/eas.json:1-85]"
        "NativeClientsRoute" --> "NativeClients[infra/task-cache/src/NativeClients.ts:26-29]"
    end
```
Sources: [.github/workflows/mobile-eas-production.yml:1-175](), [apps/mobile/eas.json:1-85](), [infra/task-cache/src/NativeClients.ts:26-29]()

---

## App Configuration Injection & Branding

App configuration and asset paths are dynamically bound during prebuild:
- `loadRepoEnv()` loads repository-level environment variables [apps/mobile/app.config.ts:4-9]().
- Branding assets (icons, splash screens, notification icons) are resolved per variant from `BRAND_ASSET_PATHS` [apps/mobile/app.config.ts:3-78](), [scripts/lib/brand-assets.ts:1-38]().
- Icon Composer projects (`assets/dev/app-icon.icon`, `assets/prod/app-icon.icon`) serve as the source of truth for full application icons [assets/README.md:1-12](). Android launcher and splash assets are exported via `vp run icons:export:android` to accommodate adaptive canvas masks [assets/README.md:52-67]().
- The `expo-widgets` plugin injects bundle configurations for iOS widgets and Android layout XMLs to surface subscription quotas [apps/mobile/app.config.ts:133-176]().

Sources: [apps/mobile/app.config.ts:1-185](), [scripts/lib/brand-assets.ts:1-38](), [assets/README.md:1-67]()

---

# References

- `apps/mobile/app.config.ts:1-185`
- `apps/mobile/eas.json:1-85`
- `scripts/mobile-native-client.ts:59-134`
- `.github/workflows/mobile-eas-production.yml:1-175`
- `infra/task-cache/src/NativeClients.ts:1-166`
- `infra/task-cache/README.md:1-82`
- `scripts/lib/brand-assets.ts:1-38`
- `assets/README.md:1-67`

---

# Page: Development & Operations

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/SKILL.md](.agents/skills/test-t3-app/SKILL.md)
- [.agents/skills/test-t3-app/agents/openai.yaml](.agents/skills/test-t3-app/agents/openai.yaml)
- [.agents/skills/test-t3-mobile/scripts/pair-client.sh](.agents/skills/test-t3-mobile/scripts/pair-client.sh)
- [.github/actions/ci-changes/action.yml](.github/actions/ci-changes/action.yml)
- [.github/scripts/ci-changes.cjs](.github/scripts/ci-changes.cjs)
- [.github/scripts/ci-changes.d.cts](.github/scripts/ci-changes.d.cts)
- [AGENTS.md](AGENTS.md)
- [apps/web/scripts/warm-dep-cache.ts](apps/web/scripts/warm-dep-cache.ts)
- [docs/operations/development.md](docs/operations/development.md)
- [scripts/check-changed-command.test.ts](scripts/check-changed-command.test.ts)
- [scripts/check-changed-command.ts](scripts/check-changed-command.ts)
- [scripts/check-changed.test.ts](scripts/check-changed.test.ts)
- [scripts/check-changed.ts](scripts/check-changed.ts)
- [scripts/dev-runner.test.ts](scripts/dev-runner.test.ts)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/knip-schemas.test.ts](scripts/knip-schemas.test.ts)
- [scripts/knip-schemas.ts](scripts/knip-schemas.ts)
- [scripts/mobile-native-static-check.test.ts](scripts/mobile-native-static-check.test.ts)
- [scripts/mobile-native-static-check.ts](scripts/mobile-native-static-check.ts)
- [scripts/profile-startup-modules.mjs](scripts/profile-startup-modules.mjs)
- [scripts/profile-startup.mjs](scripts/profile-startup.mjs)
- [scripts/profile-startup.test.ts](scripts/profile-startup.test.ts)
- [scripts/smoke-desktop-app.ts](scripts/smoke-desktop-app.ts)

</details>



This wiki page serves as the high-level parent guide for developers and maintainers on setting up, testing, releasing, and evaluating the T3 Code application. The codebase is organized as a monorepo managed via **pnpm** and the **Vite+** task runner (`vp`), orchestrating multiple packages, apps, and native components [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181]().

As a parent page, this section outlines the core philosophy, environment controls, and overarching operational pipelines. For detailed procedures and technical step-by-step guides, refer to the child pages:
- [Development Setup](#9.1) — Local setup, prerequisites, devcontainer configuration, custom `oxlint-plugin-t3code` rules, and workspace scripts.
- [Testing Infrastructure](#9.2) — Unit and integration test harnesses, and deterministic Effect-based test patterns.
- [Build & Release Pipeline](#9.3) — CI/CD workflows, multi-platform desktop signing and packaging, npm publishing, and update manifest generation.
- [Model Evals](#9.4) — The `evals/` package, agentic evaluations, graders, and integration with CI quality gates.

---

## 9.1 Development Setup & Orchestration

Development tasks across the workspace are coordinated through root scripts invoking the `vp` task runner via `scripts/dev-runner.ts` [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181](). The dev-runner manages dynamic port allocations, environment variables, state directory seeding, and filtered workspace builds depending on whether developers run the full stack, server alone, or desktop client [docs/operations/development.md:51-75](), [scripts/dev-runner.ts:66-90]().

To protect local environments and active developer state, worktrees default to isolated `.t3/userdata` directories and safely seed state without touching live user configurations [docs/operations/development.md:61-70](). For remote debugging, the runner supports tailnet sharing and secure token forwarding while maintaining single-origin Vite proxy constraints [docs/operations/development.md:76-142](), [scripts/dev-runner.test.ts:74-94]().

### Monorepo Development Script Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        start_dev_stack["Start Development Stack"]
        test_suites["Run Test Suites"]
        type_check["Run Static Type Check"]
    end
    subgraph "Code Entity Space"
        dev_runner["scripts/dev-runner.ts"]
        package_json["package.json"]
        viteplus_cli["Vite+ CLI"]
    end
    start_dev_stack -->|"executes"| dev_runner
    start_dev_stack -->|"invokes MODE_ARGS"| viteplus_cli
    test_suites -->|"via vp test"| package_json
    type_check -->|"via vp check"| package_json
```
Sources: [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181]()

For full details on prerequisites, devcontainer configuration, custom `oxlint-plugin-t3code` rules, and `.agents/` skill definitions, see [Development Setup](#9.1).

Sources: [docs/operations/development.md:3-142](), [scripts/dev-runner.ts:1-181]()

---

## 9.2 Testing Infrastructure

The repository enforces strict quality standards through comprehensive unit and integration test harnesses spanning web, server, desktop, and mobile surfaces [scripts/check-changed.ts:1-153](), [scripts/check-changed.test.ts:1-112](). Tests utilize deterministic Effect-based patterns to ensure reliable and reproducible execution across concurrent pipelines [scripts/check-changed.ts:64-103](), [scripts/check-changed.test.ts:52-112]().

The CI pipeline runs automated checks using granular change detection via `.github/scripts/ci-changes.cjs` to target affected packages, executing type checks, Knip dead-code audits, and Effect service convention checks [.github/scripts/ci-changes.cjs:1-177](), [scripts/check-changed.ts:2-8]().

For detailed information on test runner architecture, sharding, and writing integration tests for orchestration and VCS logic, see [Testing Infrastructure](#9.2).

Sources: [.github/scripts/ci-changes.cjs:1-177](), [scripts/check-changed.ts:1-153](), [scripts/check-changed.test.ts:1-184]()

---

## 9.3 Build & Release Pipeline

The CI/CD release pipeline automates multi-platform packaging, code signing, notarization, and artifact publishing. A centralized JS bundle is built once and passed to parallel platform jobs for macOS, Linux, and Windows desktop wrappers, CLI standalone archives, and update manifests [scripts/dev-runner.ts:83-96](), [apps/web/scripts/warm-dep-cache.ts:1-23]().

Releases support distinct channels, ensuring that nightly builds serve as release candidates before stable tagging [docs/operations/development.md:120-133](). Automated verification scripts validate packaged artifacts against seeded environments prior to publication [scripts/mobile-native-static-check.ts:1-197]().

### Release and Artifact Distribution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        preflight_checks["Preflight Validations"]
        build_desktop["Build Desktop Artifacts"]
        test_smoke["Smoke-Test Releases"]
        github_release["Create GitHub Release"]
    end
    subgraph "Code Entity Space"
        release_workflow["scripts/dev-runner.ts"]
        desktop_build_script["apps/web/scripts/warm-dep-cache.ts"]
        smoke_test_script["scripts/mobile-native-static-check.ts"]
        build_bundle_job["MODE_ARGS"]
        desktop_job_mac_arm64["dev-runner.ts"]
        desktop_job_win_x64["check-changed.ts"]
    end
    preflight_checks -->|"called in"| release_workflow
    build_desktop -->|"invoked by platform jobs"| desktop_build_script
    test_smoke -->|"runs smoke tests"| smoke_test_script
    github_release -->|"creates release"| release_workflow
    build_bundle_job -->|"outputs JS bundle"| desktop_job_mac_arm64
    build_bundle_job -->|"outputs JS bundle"| desktop_job_win_x64
```
Sources: [scripts/dev-runner.ts:74-96](), [apps/web/scripts/warm-dep-cache.ts:1-23](), [scripts/mobile-native-static-check.ts:1-197]()

For complete instructions on CI/CD workflows, build signing secrets, update manifests, and the Vite task cache worker, see [Build & Release Pipeline](#9.3).

Sources: [scripts/dev-runner.ts:74-96](), [apps/web/scripts/warm-dep-cache.ts:1-23](), [scripts/mobile-native-static-check.ts:1-197]()

---

## 9.4 Model Evals

In addition to traditional unit and integration tests, T3 Code maintains an `evals/` package dedicated to agentic and model-based evaluations. These evaluations assess how coding agents perform tasks, utilize Model Context Protocol (MCP) tools, and generate thread titles or summaries under realistic conditions [AGENTS.md:1-81]().

Model evaluations run alongside standard test suites in CI to catch regression in prompt handling, tool integration, and model response quality. Each evaluation follows a standardized structure (featuring `run.ts` and documentation) and relies on unit-tested graders to score agent behaviors deterministically [AGENTS.md:24-38]().

For details on how evals are structured, how graders are tested in CI, and how to add a new evaluation, see [Model Evals](#9.4).

Sources: [AGENTS.md:1-81]()

---

# See Also

- [Development Setup](#9.1)
- [Testing Infrastructure](#9.2)
- [Build & Release Pipeline](#9.3)
- [Model Evals](#9.4)

---

This page provides a high-level overview of developer workflows, quality gates, and release architecture for T3 Code. For comprehensive technical specifics and configuration guides, refer to the linked child pages.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/SKILL.md](.agents/skills/test-t3-app/SKILL.md)
- [.agents/skills/test-t3-app/agents/openai.yaml](.agents/skills/test-t3-app/agents/openai.yaml)
- [.agents/skills/test-t3-mobile/scripts/pair-client.sh](.agents/skills/test-t3-mobile/scripts/pair-client.sh)
- [.github/actions/ci-changes/action.yml](.github/actions/ci-changes/action.yml)
- [.github/scripts/ci-changes.cjs](.github/scripts/ci-changes.cjs)
- [.github/scripts/ci-changes.d.cts](.github/scripts/ci-changes.d.cts)
- [.macroscope/approvability.md](.macroscope/approvability.md)
- [.macroscope/check-run-agents/effect-service-conventions.md](.macroscope/check-run-agents/effect-service-conventions.md)
- [.macroscope/check-run-agents/ui-consistency.md](.macroscope/check-run-agents/ui-consistency.md)
- [AGENTS.md](AGENTS.md)
- [apps/mobile/src/features/threads/ThreadArrangementSheet.tsx](apps/mobile/src/features/threads/ThreadArrangementSheet.tsx)
- [apps/mobile/src/state/thread-order.test.ts](apps/mobile/src/state/thread-order.test.ts)
- [apps/mobile/src/state/thread-order.ts](apps/mobile/src/state/thread-order.ts)
- [apps/web/scripts/verify-built-boot.ts](apps/web/scripts/verify-built-boot.ts)
- [apps/web/scripts/warm-dep-cache.ts](apps/web/scripts/warm-dep-cache.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/internals/effect-services.md](docs/internals/effect-services.md)
- [docs/internals/web-ui.md](docs/internals/web-ui.md)
- [docs/operations/development.md](docs/operations/development.md)
- [oxlint-plugin-t3code/index.ts](oxlint-plugin-t3code/index.ts)
- [oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.test.ts](oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.test.ts)
- [oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.ts](oxlint-plugin-t3code/rules/no-frame-waits-in-browser-tests.ts)
- [oxlint-plugin-t3code/rules/no-manual-memo.test.ts](oxlint-plugin-t3code/rules/no-manual-memo.test.ts)
- [oxlint-plugin-t3code/rules/no-manual-memo.ts](oxlint-plugin-t3code/rules/no-manual-memo.ts)
- [oxlint-plugin-t3code/rules/no-unscoped-has.test.ts](oxlint-plugin-t3code/rules/no-unscoped-has.test.ts)
- [oxlint-plugin-t3code/rules/no-unscoped-has.ts](oxlint-plugin-t3code/rules/no-unscoped-has.ts)
- [scripts/check-changed-command.test.ts](scripts/check-changed-command.test.ts)
- [scripts/check-changed-command.ts](scripts/check-changed-command.ts)
- [scripts/check-changed.test.ts](scripts/check-changed.test.ts)
- [scripts/check-changed.ts](scripts/check-changed.ts)
- [scripts/dev-runner.test.ts](scripts/dev-runner.test.ts)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/knip-schemas.test.ts](scripts/knip-schemas.test.ts)
- [scripts/knip-schemas.ts](scripts/knip-schemas.ts)
- [scripts/mobile-native-static-check.test.ts](scripts/mobile-native-static-check.test.ts)
- [scripts/mobile-native-static-check.ts](scripts/mobile-native-static-check.ts)
- [scripts/profile-startup-modules.mjs](scripts/profile-startup-modules.mjs)
- [scripts/profile-startup.mjs](scripts/profile-startup.mjs)
- [scripts/profile-startup.test.ts](scripts/profile-startup.test.ts)
- [scripts/smoke-desktop-app.ts](scripts/smoke-desktop-app.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page details the local development environment setup for T3Code, covering system prerequisites, monorepo task orchestration via Vite+ (`vp`), dev-runner isolation and port allocation mechanics [scripts/dev-runner.ts:1-25](), containerized development, remote access configuration, linting conventions with `oxlint-plugin-t3code` and its custom rules [oxlint-plugin-t3code/index.ts:1-78](), autonomous agent skill definitions (`.agents/`), macroscope check-run agents (`.macroscope/`), the `patches/` directory for dependency patches, and core contribution workflows.

---

## Prerequisites & Initial Setup

T3Code enforces specific runtime versions and dependencies across its monorepo packages to maintain stability between the server, web frontend, and desktop wrappers.

| Tool            | Required Version    | Purpose                                                                                     |
|-----------------|--------------------|---------------------------------------------------------------------------------------------|
| **Node.js**     | `^24.13.1`         | Primary runtime for the Node WebSocket backend and Electron shell [package.json]()          |
| **Vite+ (`vp`)** | Latest             | Task runner, build orchestrator, and monorepo workspace management [docs/operations/development.md:5-10]()    |
| **pnpm**        | `11.10.0`          | Package manager managing workspace symlinks and dependencies [package.json]()         |

### Operating System & Environment Requirements
- **Platforms:** macOS, Linux, or Windows (WSL2 recommended for Windows).
- **Git:** Required for core VCS integration and the server-side Checkpoint System.
- **AI Providers:** Local or remote authentication tokens for at least one supported provider (Codex, Claude, Cursor, Grok, OpenCode, or Antigravity) [AGENTS.md:51]().

### Initial Checkout & Dependency Installation
1. Install Vite+ (`vp`) using the root bootstrap script [docs/operations/development.md:5-10]().
2. Run workspace installation [docs/operations/development.md:9]():
   ```sh
   vp i
   ```
   This invokes workspace linking across `packages/*` and `apps/*`.

Sources: [docs/operations/development.md:5-10](), [AGENTS.md:51]()

---

## Monorepo Scripts & Development Servers

Monorepo task execution is coordinated through Vite+ (`vp`) and driven by `scripts/dev-runner.ts` [scripts/dev-runner.ts:1-25](). The script parses runtime flags, configures isolated homes, and spawns parallel tasks.

### Primary Dev Commands

| Command              | Action / Target Packages                                | Code Reference                    |
|----------------------|---------------------------------------------------------|----------------------------------|
| `vp run dev`         | Starts contracts, web SPA, and server in parallel       | [scripts/dev-runner.ts:67-74]()  |
| `vp run dev:server`  | Runs backend WebSocket server (`t3`) only               | [scripts/dev-runner.ts:75]()       |
| `vp run dev:web`     | Runs Vite web frontend (`@t3tools/web`) only            | [scripts/dev-runner.ts:76]()      |
| `vp run dev:desktop` | Runs Electron shell + web preview (`@t3tools/desktop`)  | [scripts/dev-runner.ts:77]()      |

### Dev-Runner Execution Flow

```mermaid
title "Dev-Runner Execution Flow"

graph TD
    A["NodeCliEntry scripts/dev-runner.ts:1"] --> B["loadRepoEnv scripts/dev-runner.ts:26"]
    B --> C["resolveOffset scripts/dev-runner.test.ts:124-133"]
    C --> D["createDevRunnerEnv scripts/dev-runner.test.ts:74-94"]
    D --> E["getDevRunnerModeArgs scripts/dev-runner.ts:66-78"]
    E --> F["ChildProcessSpawner scripts/dev-runner.test.ts:39-55"]
    F --> G["SpawnVpCommand scripts/dev-runner.ts:150-179"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
    end
```

Sources: [scripts/dev-runner.ts:1-79, 150-179](), [scripts/dev-runner.test.ts:39-94, 124-133]()

---

## Dev Runner & Instance Isolation

To prevent multiple developers or concurrent AI agents from colliding over shared ports or configuration state, `scripts/dev-runner.ts` implements robust instance isolation and port allocation.

### Port Allocation & Hashing

The runner calculates runtime ports by taking a base port (`13773` for the server, `5733` for the web app) and adding an offset derived from environment variables or worktree branch names [scripts/dev-runner.ts:28-32]().

- **Explicit Port Offset:** `T3CODE_PORT_OFFSET` is a numeric offset; if negative or invalid, it raises a `DevRunnerInvalidPortOffsetError` [scripts/dev-runner.ts:115-126]().
- **Instance-Based Port Offset:** `T3CODE_DEV_INSTANCE` is a string identifier hashed into an offset integer between `1` and `3000` [scripts/dev-runner.ts:30]().
- **Loopback Probing:** The runner checks availability on `["127.0.0.1", "::1"]` instead of wildcards to avoid port collisions with other interfaces like Tailscale [scripts/dev-runner.ts:43-48]().
- **Fetch Standard Port Filtering:** Ports blocked by browsers per fetch standard (e.g., 21, 135, etc.) are filtered using `isBrowserAllowedPort` to avoid unusable browser ports [scripts/dev-runner.ts:35-41, 99-101]().

### Home Directory Isolation

- The environment variable `T3CODE_HOME` defaults to the gitignored `.t3` directory inside the current worktree root, protecting the user's production data (`~/.t3/userdata`) from accidental overwrites [AGENTS.md:62](), [docs/operations/development.md:62-69]().
- By default, product telemetry is turned off in dev mode unless explicitly opted in via `T3CODE_TELEMETRY_ENABLED=true` [scripts/dev-runner.test.ts:96-119]().

Sources: [scripts/dev-runner.ts:28-48, 99-126](), [scripts/dev-runner.test.ts:96-119](), [AGENTS.md:62](), [docs/operations/development.md:62-69]()

---

## Containerization & Devcontainer

For containerized development or standardized agent environments, T3Code provides preconfigured devcontainers supporting:

- **Node.js 24 and pnpm 11 pipeline** installed inside the container [package.json]() [docs/operations/development.md:5-16]().
- **Vite+ (`vp`)** setup for workspace orchestration [docs/operations/development.md:5-10]().
- **Port forwarding** for local dev servers, aligned with base ports (`13773` for server, `5733` for the web) [scripts/dev-runner.ts:28-29]().
- **Git and SSH agent forwarding** mounted securely for repository and checkpoint operations.

Sources: [docs/operations/development.md:5-16](), [scripts/dev-runner.ts:28-29]()

---

## Linting Conventions & Custom Oxlint Rules (`oxlint-plugin-t3code`)

T3Code uses `oxlint` with a custom local plugin `oxlint-plugin-t3code` defined under `oxlint-plugin-t3code/index.ts` to enforce strict coding standards, performance guardrails, and architectural boundaries [vite.config.ts:211](), [oxlint-plugin-t3code/index.ts:1-78]().

### Custom Rules in `oxlint-plugin-t3code`

The plugin registers numerous custom rules, including:
- **`namespace-node-imports`**: Mandates namespace imports for Node core modules [oxlint-plugin-t3code/index.ts:44]().
- **`no-dom-test-environment`**: Prohibits DOM test environments where unnecessary [oxlint-plugin-t3code/index.ts:45]().
- **`prefer-effect-fn`**: Enforces `Effect.fn` usage for traceable service operations [oxlint-plugin-t3code/index.ts:73]().
- **`no-rpc-permission-bypass`**: Safeguards WebSocket RPC permissions [oxlint-plugin-t3code/index.ts:69]().
- **`require-disposable-render`**: Ensures components properly handle resource cleanup [oxlint-plugin-t3code/index.ts:75]().

### Key Architectural Guidelines
1. **Namespace Imports for Node Built-ins:** Always use namespace forms for Node core imports (e.g., `import * as NodeFS from "node:fs"`) to distinguish them from Effect platform services [scripts/dev-runner.test.ts:3-5](), [vite.config.ts:1-3]().
2. **Effect Service Patterns:** Each Effect-powered service strictly follows one-file conventions: grouped namespace imports, inline interface on the `Context.Service` tag, `Schema.TaggedError` definitions, and unified `make`/`layer` exports [.macroscope/check-run-agents/effect-service-conventions.md:27-61]().
3. **UI Consistency:** Enforces use of UI primitives in `apps/web/src/components/ui/` (`Button`, `Input`, `Dialog`, etc.) over raw elements or one-off styles [.macroscope/check-run-agents/ui-consistency.md:25-32]().

```mermaid
title "Oxlint Plugin & Effect Convention Validation"

graph TD
    A["ViteConfigLint vite.config.ts:192"] --> B["OxlintPluginRegistry oxlint-plugin-t3code/index.ts:38"]
    B --> C["NamespaceNodeImports oxlint-plugin-t3code/rules/namespace-node-imports.ts"]
    B --> D["PreferEffectFn oxlint-plugin-t3code/rules/prefer-effect-fn.ts"]
    B --> E["EffectServiceConventions .macroscope/check-run-agents/effect-service-conventions.md:23"]
    E --> F["UiConsistencyReview .macroscope/check-run-agents/ui-consistency.md:21"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
    end
```

Sources: [vite.config.ts:192-212](), [oxlint-plugin-t3code/index.ts:1-78](), [scripts/dev-runner.test.ts:3-5](), [.macroscope/check-run-agents/effect-service-conventions.md:27-61](), [.macroscope/check-run-agents/ui-consistency.md:25-48]()

---

## Autonomous Agent Skills (`.agents/`) & Macroscope Check-Run Agents

T3Code uses a declarative skill-based system for AI agents, defined under `.agents/` with corresponding check-run policies under `.macroscope/` to automate code quality enforcement and guide agents [AGENTS.md:1-81](), [.macroscope/check-run-agents/effect-service-conventions.md:1-22]().

### Skill: `test-t3-app`

The skill guides agents on proper testing and server reuse:
- Agents reuse a running dev server where possible, or start a new one with commands like `vp run dev`, capturing spawned PIDs to avoid orphaned zombie processes [AGENTS.md:61-81]().
- Avoid connecting to live or production state directories (`~/.t3/userdata`) to prevent data corruption, and never set global web environment variables `VITE_HTTP_URL` or `VITE_WS_URL` for dev [AGENTS.md:62-63]().

### Macroscope Check-Run Agents

The `.macroscope/check-run-agents/` folder contains YAML/Markdown check-run agent definitions:
- `effect-service-conventions.md` reviews Effect service module compliance [.macroscope/check-run-agents/effect-service-conventions.md:23-26]().
- `ui-consistency.md` enforces frontend stylistic and compositional conventions [.macroscope/check-run-agents/ui-consistency.md:21-24]().

Sources: [AGENTS.md:61-81](), [.macroscope/check-run-agents/effect-service-conventions.md:23-26](), [.macroscope/check-run-agents/ui-consistency.md:21-24]()

---

## Patches Directory (`patches/`)

The repository includes a `patches/` directory at the monorepo root. This directory contains package manager patches applied automatically during dependency installation (`vp i` / pnpm install) to fix compatibility issues, security concerns, or runtime quirks in third-party dependencies without waiting for upstream releases [docs/operations/development.md:5-10]().

Sources: [docs/operations/development.md:5-10]()

---

## Contribution Workflow & Governance

Contributing to T3Code follows a strict review and governance workflow designed to preserve performance, reliability, and security [AGENTS.md:9-38]().

### Trust & Vouch System

- External contributors are treated as unvouched by default. Trusted contributors with write access who bypass triage are tracked via repository policies [AGENTS.md:9-40]().
- Pull Requests are automatically labeled for contributor trust and PR size with GitHub workflows defined in `.github/workflows/` [.github/actions/ci-changes/action.yml]().

### Key Guidelines
- Limit each PR to solving a single underlying problem.
- Prior discussions and maintainer approval are required for non-trivial changes.
- Tests and UI evidence are required for frontend changes.
- Documentation must always be kept up to date when changing functionality [AGENTS.md:76]().

Sources: [AGENTS.md:9-76](), [.github/actions/ci-changes/action.yml]()

---

## Remote Access Configuration

T3Code supports remote connectivity across local networks, Tailscale tunnels, and T3 Connect cloud relays [AGENTS.md:19-21](), [docs/operations/development.md:118-126]().

- Running `vp run dev --share` activates tunneling and exposes the development server with a pairing URL featuring secure tokens [docs/operations/development.md:118-122]().
- The backend binds to wildcard or loopback interfaces only where permitted to facilitate single-origin proxying of the Vite web server [scripts/dev-runner.ts:47-60]().
- Remote clients authenticate via Clerk tokens or ephemeral pairing tokens.

Sources: [docs/operations/development.md:118-126](), [scripts/dev-runner.ts:47-60]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/SKILL.md](.agents/skills/test-t3-app/SKILL.md)
- [.agents/skills/test-t3-app/agents/openai.yaml](.agents/skills/test-t3-app/agents/openai.yaml)
- [.agents/skills/test-t3-mobile/scripts/pair-client.sh](.agents/skills/test-t3-mobile/scripts/pair-client.sh)
- [.github/actions/ci-changes/action.yml](.github/actions/ci-changes/action.yml)
- [.github/scripts/ci-changes.cjs](.github/scripts/ci-changes.cjs)
- [.github/scripts/ci-changes.d.cts](.github/scripts/ci-changes.d.cts)
- [AGENTS.md](AGENTS.md)
- [apps/mobile/src/features/keyboard/commandPaletteItems.ts](apps/mobile/src/features/keyboard/commandPaletteItems.ts)
- [apps/mobile/src/lib/composerChipPresentation.test.ts](apps/mobile/src/lib/composerChipPresentation.test.ts)
- [apps/mobile/src/lib/composerChipPresentation.ts](apps/mobile/src/lib/composerChipPresentation.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)
- [apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts](apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts)
- [apps/server/src/orchestration-v2/EffectOutbox.ts](apps/server/src/orchestration-v2/EffectOutbox.ts)
- [apps/server/src/orchestration-v2/EffectWorker.test.ts](apps/server/src/orchestration-v2/EffectWorker.test.ts)
- [apps/server/src/orchestration-v2/EffectWorker.ts](apps/server/src/orchestration-v2/EffectWorker.ts)
- [apps/server/src/orchestration-v2/EventSink.test.ts](apps/server/src/orchestration-v2/EventSink.test.ts)
- [apps/server/src/orchestration-v2/EventSink.ts](apps/server/src/orchestration-v2/EventSink.ts)
- [apps/server/src/orchestration-v2/FoundationPersistence.test.ts](apps/server/src/orchestration-v2/FoundationPersistence.test.ts)
- [apps/server/src/orchestration-v2/ProjectionRecovery.test.ts](apps/server/src/orchestration-v2/ProjectionRecovery.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts](apps/server/src/orchestration-v2/ProviderSessionManager.test.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.ts](apps/server/src/orchestration-v2/ProviderSessionManager.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.test.ts](apps/server/src/orchestration-v2/RestartContinuation.test.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.ts](apps/server/src/orchestration-v2/RestartContinuation.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.test.ts](apps/server/src/orchestration-v2/RunExecutionService.test.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.ts](apps/server/src/orchestration-v2/RunExecutionService.ts)
- [apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts](apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.ts](apps/server/src/orchestration-v2/runtimeLayer.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts)
- [apps/server/src/provider/ClaudeTurnTokenUsage.ts](apps/server/src/provider/ClaudeTurnTokenUsage.ts)
- [apps/server/src/provider/CodexMcpElicitation.test.ts](apps/server/src/provider/CodexMcpElicitation.test.ts)
- [apps/server/src/provider/CodexMcpElicitation.ts](apps/server/src/provider/CodexMcpElicitation.ts)
- [apps/server/src/provider/TurnTokenUsage.test.ts](apps/server/src/provider/TurnTokenUsage.test.ts)
- [apps/server/src/workspace/restoreMissingWorktree.ts](apps/server/src/workspace/restoreMissingWorktree.ts)
- [apps/web/scripts/warm-dep-cache.ts](apps/web/scripts/warm-dep-cache.ts)
- [apps/web/src/assets/longLivedAssetUrls.test.ts](apps/web/src/assets/longLivedAssetUrls.test.ts)
- [apps/web/src/assets/longLivedAssetUrls.ts](apps/web/src/assets/longLivedAssetUrls.ts)
- [apps/web/src/components/ContextChip.tsx](apps/web/src/components/ContextChip.tsx)
- [apps/web/src/components/chat/ChatMarkdownMedia.browser.test.tsx](apps/web/src/components/chat/ChatMarkdownMedia.browser.test.tsx)
- [apps/web/src/components/chat/ChatMarkdownMedia.tsx](apps/web/src/components/chat/ChatMarkdownMedia.tsx)
- [apps/web/src/components/chat/CollapsedComposerPromptPreview.browser.test.tsx](apps/web/src/components/chat/CollapsedComposerPromptPreview.browser.test.tsx)
- [apps/web/src/components/chat/CollapsedComposerPromptPreview.tsx](apps/web/src/components/chat/CollapsedComposerPromptPreview.tsx)
- [apps/web/src/components/chat/MessagesTimeline.browser.test.tsx](apps/web/src/components/chat/MessagesTimeline.browser.test.tsx)
- [apps/web/src/components/chat/SkillInlineText.tsx](apps/web/src/components/chat/SkillInlineText.tsx)
- [apps/web/src/components/chat/TimelineRowParts.tsx](apps/web/src/components/chat/TimelineRowParts.tsx)
- [apps/web/src/components/chat/TimelineToolActivityIcon.tsx](apps/web/src/components/chat/TimelineToolActivityIcon.tsx)
- [apps/web/src/components/chat/TimelineUserMessageRow.logic.ts](apps/web/src/components/chat/TimelineUserMessageRow.logic.ts)
- [apps/web/src/components/chat/TimelineUserMessageRow.tsx](apps/web/src/components/chat/TimelineUserMessageRow.tsx)
- [apps/web/src/components/chat/TimelineWorkEntryRow.logic.ts](apps/web/src/components/chat/TimelineWorkEntryRow.logic.ts)
- [apps/web/src/components/chat/TimelineWorkEntryRow.tsx](apps/web/src/components/chat/TimelineWorkEntryRow.tsx)
- [apps/web/src/components/chat/TimelineWorkGroupRows.logic.ts](apps/web/src/components/chat/TimelineWorkGroupRows.logic.ts)
- [apps/web/src/components/chat/TimelineWorkGroupRows.tsx](apps/web/src/components/chat/TimelineWorkGroupRows.tsx)
- [apps/web/src/components/chat/UserMessageContextChips.tsx](apps/web/src/components/chat/UserMessageContextChips.tsx)
- [apps/web/src/components/chat/timelineRowContext.ts](apps/web/src/components/chat/timelineRowContext.ts)
- [apps/web/src/components/chat/useLocalDispatchState.ts](apps/web/src/components/chat/useLocalDispatchState.ts)
- [apps/web/src/components/composerContextPresentation.tsx](apps/web/src/components/composerContextPresentation.tsx)
- [apps/web/src/components/contextChipParts.tsx](apps/web/src/components/contextChipParts.tsx)
- [apps/web/src/components/files/AudioPreview.tsx](apps/web/src/components/files/AudioPreview.tsx)
- [apps/web/src/components/files/InlineAudioPreview.tsx](apps/web/src/components/files/InlineAudioPreview.tsx)
- [apps/web/src/lib/contextChipAccents.ts](apps/web/src/lib/contextChipAccents.ts)
- [docs/operations/development.md](docs/operations/development.md)
- [packages/effect-codex-app-server/src/replay.ts](packages/effect-codex-app-server/src/replay.ts)
- [packages/provider-core/src/server/ProviderAdapter.ts](packages/provider-core/src/server/ProviderAdapter.ts)
- [packages/provider-core/src/server/failure.test.ts](packages/provider-core/src/server/failure.test.ts)
- [packages/provider-core/src/server/failure.ts](packages/provider-core/src/server/failure.ts)
- [scripts/check-changed-command.test.ts](scripts/check-changed-command.test.ts)
- [scripts/check-changed-command.ts](scripts/check-changed-command.ts)
- [scripts/check-changed.test.ts](scripts/check-changed.test.ts)
- [scripts/check-changed.ts](scripts/check-changed.ts)
- [scripts/dev-runner.test.ts](scripts/dev-runner.test.ts)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/knip-schemas.test.ts](scripts/knip-schemas.test.ts)
- [scripts/knip-schemas.ts](scripts/knip-schemas.ts)
- [scripts/mobile-native-static-check.test.ts](scripts/mobile-native-static-check.test.ts)
- [scripts/mobile-native-static-check.ts](scripts/mobile-native-static-check.ts)
- [scripts/profile-startup-modules.mjs](scripts/profile-startup-modules.mjs)
- [scripts/profile-startup.mjs](scripts/profile-startup.mjs)
- [scripts/profile-startup.test.ts](scripts/profile-startup.test.ts)
- [scripts/smoke-desktop-app.ts](scripts/smoke-desktop-app.ts)

</details>



## Purpose and Scope

This document details the testing approach and infrastructure employed across the web, server, desktop, and mobile packages of the T3Code codebase. The strategy covers unit tests, integration harnesses, deterministic Effect-based test patterns [apps/web/vite.config.ts:82-148](), `[scripts/dev-runner.test.ts:72-192](), [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts:58-81](), [apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176]()`. It includes test harnesses for backend orchestration, state persistence, dev runner configurations, VCS integration, and UI component logic, ensuring tests remain robust, isolated, and reproducible.

Sources: `[apps/web/vite.config.ts:82-148]`, `[scripts/dev-runner.test.ts:72-192]`, `[apps/server/src/orchestration-v2/ProviderSessionManager.test.ts:58-81]`, `[apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176]`

---

## Test Suite Configuration & Vite+ Architecture

The monorepo relies on `vite-plus` (`vp`) for task orchestration and test execution across all packages. Each application and package defines tailored test projects and configurations to handle asynchronous timing, timeout boundaries, and platform-specific environment setups.

- **Web Package (`apps/web/vite.config.ts`)**: Configures separate test projects for `unit` (Node environment, `src/**/*.test.{ts,tsx}`), `browser` (Playwright-backed headless Chromium, `src/**/*.browser.test.{ts,tsx}`), and `renders` (React render metrics) with dedicated timeout configurations (`hookTimeout: 15_000`, `testTimeout: 15_000`), setup files (`longTempDir.ts`, `providerEnv.ts`), and deterministic browser test port allocation based on hashed directory paths [apps/web/vite.config.ts:82-168]().
- **Server and Script Suites (`scripts/dev-runner.test.ts`, `scripts/check-changed.test.ts`)**: Integrates `@effect/vitest` alongside `vite-plus/test` to run Effect-driven orchestration, environment creation checks (`createDevRunnerEnv`), port-offset resolution, and CI change-detection step validation [scripts/dev-runner.test.ts:72-192](), `[scripts/check-changed.test.ts:31-111]()`.

```mermaid
graph TD
    subgraph "Test_Execution_Subsystems"
        VitePlus["vite-plus vp"]
        WebUnit["unitTestProject apps/web/vite.config.ts"]
        WebBrowser["browserTestProject apps/web/vite.config.ts"]
        ScriptTests["dev-runner.test.ts"]
        CheckChangedTests["check-changed.test.ts"]
    end

    subgraph "Environment_Handlers"
        Playwright["Playwright Chromium Browser"]
        EffectVitest["effect/vitest Runtime"]
        NodeServices["NodeServices Platform Layer"]
    end

    VitePlus --> WebUnit
    VitePlus --> WebBrowser
    VitePlus --> ScriptTests
    VitePlus --> CheckChangedTests
    WebBrowser --> Playwright
    ScriptTests --> EffectVitest
    CheckChangedTests --> EffectVitest
    ScriptTests --> NodeServices
```
**Test Configuration and Runner Architecture**

Sources: `[apps/web/vite.config.ts:82-168]`, `[scripts/dev-runner.test.ts:72-192]`, `[scripts/check-changed.test.ts:31-111]`

---

## Deterministic Testing & Effect Integration Harnesses

The backend and orchestration modules leverage Effect-TS testing constructs (`@effect/vitest`, `TestClock`, `Ref`, `Layer.mock`) to execute asynchronous services deterministically without real-world network or model latency.

- **Deterministic Orchestration and Run Routing**: Tests for `RunExecutionService` and `ProviderSessionManager` validate event routing across multiple root runs and simulated flaky write conditions [apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176](), `[apps/server/src/orchestration-v2/ProviderSessionManager.test.ts:58-124]()`. In-memory SQLite layers (`SqlitePersistence.layerMemory`) provide isolated state stores per test scope.
- **Concurrency and Timeout Controls**: Utilities in `check-changed.test.ts` test concurrency bounding (`defaultConcurrency`) and timeout cancellation semantics (`runSteps`) using virtual clock adjustments [scripts/check-changed.test.ts:32-144]().

Sources: `[apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176]`, `[apps/server/src/orchestration-v2/ProviderSessionManager.test.ts:58-124]`, `[scripts/check-changed.test.ts:32-144]`

---

## Natural Language to Code Entity Space Mappings

To clarify the mapping between user-visible concepts and underlying code representations, the diagrams below relate natural language problem/solution spaces to code entities, focusing on dev environment configurations and event routing.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Env["Forward reusable auth token to web dev and strip it for desktop"]
        NL_Port["Advance port offset until all required server and web ports are available"]
    end

    subgraph "Code_Entity_Space"
        EnvFn["createDevRunnerEnv"]
        PortFn["findFirstAvailableOffset"]
        TestFile["dev-runner.test.ts"]
    end

    NL_Env --> EnvFn
    EnvFn --> TestFile
    NL_Port --> PortFn
    PortFn --> TestFile
```
**Dev Runner Testing Logic Mapping**

Sources: `[scripts/dev-runner.test.ts:74-192]`

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Route["Route shared-runtime events only to their owning root run"]
        NL_Budget["Bound step execution concurrency by cores and available memory"]
    end

    subgraph "Code_Entity_Space"
        RouteFn["routeProviderEvent"]
        BudgetFn["defaultConcurrency"]
        RunTest["RunExecutionService.test.ts"]
        CheckTest["check-changed.test.ts"]
    end

    NL_Route --> RouteFn
    RouteFn --> RunTest
    NL_Budget --> BudgetFn
    BudgetFn --> CheckTest
```
**Orchestration and Concurrency Testing Logic Mapping**

Sources: `[apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176]`, `[scripts/check-changed.test.ts:32-38]`

---

## Cross-Platform Testing Strategy

### Web & Desktop
Web components test isolated UI flows via React Testing Library and browser test suites (`apps/web/vite.config.ts`), validating message timelines, markdown rendering, and user interactions under Playwright headless Chromium. Desktop packaging scripts and binaries are verified via comprehensive tests ensuring self-contained bundle validity and exclusion correctness.

Sources: `[apps/web/vite.config.ts:82-148]`

### Server
Server integration suites execute against managed temp directories, in-memory databases, and Effect-based service layers. Orchestration adapter and runner suites (`RunExecutionService.test.ts`, `ProviderSessionManager.test.ts`, `dev-runner.test.ts`) make heavy use of Effect concurrency primitives, `TestClock`, and mocked process layers to verify multi-turn interactions, tool calls, and error handling.

Sources: `[apps/server/src/orchestration-v2/RunExecutionService.test.ts:86-176]`, `[apps/server/src/orchestration-v2/ProviderSessionManager.test.ts:58-124]`, `[scripts/dev-runner.test.ts:72-192]`

### Mobile
Mobile verification targets Expo React Native apps using shared state logic from monorepo workspace packages, ensuring consistency across thread navigation and workspace scoping helpers.

Sources: `[.github/workflows/ci.yml:23-37]`

---

## Test Execution, Sharding, and CI Pipeline

The monorepo utilizes Vite+ (`vp`) task runners and CI workflow definitions to manage execution graphs across packages. CI pipelines run parallel validation jobs for change detection (`check-changed.ts`), linting (`knip:check`), typechecking (`vp check`), and targeted test suites (server, web, desktop) with designated test sequencing and timeouts.

Sources: `[scripts/check-changed.ts:46-103]`, `[scripts/check-changed.test.ts:32-144]`

---

# Page: Build & Release Pipeline

# Build & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-ci-deps/action.yml](.github/actions/setup-ci-deps/action.yml)
- [.github/scripts/check-nightly-release.cjs](.github/scripts/check-nightly-release.cjs)
- [.github/scripts/check-nightly-release.test.cjs](.github/scripts/check-nightly-release.test.cjs)
- [.github/scripts/mirror-play-apk.cjs](.github/scripts/mirror-play-apk.cjs)
- [.github/scripts/mobile-ios-preview-record.cjs](.github/scripts/mobile-ios-preview-record.cjs)
- [.github/scripts/mobile-ios-preview-record.test.cjs](.github/scripts/mobile-ios-preview-record.test.cjs)
- [.github/scripts/mobile-preview-comment.cjs](.github/scripts/mobile-preview-comment.cjs)
- [.github/scripts/mobile-preview-comment.test.cjs](.github/scripts/mobile-preview-comment.test.cjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/issue-labels.yml](.github/workflows/issue-labels.yml)
- [.github/workflows/mobile-android-apk.yml](.github/workflows/mobile-android-apk.yml)
- [.github/workflows/mobile-eas-preview-fork.yml](.github/workflows/mobile-eas-preview-fork.yml)
- [.github/workflows/mobile-eas-preview.yml](.github/workflows/mobile-eas-preview.yml)
- [.github/workflows/release-desktop.yml](.github/workflows/release-desktop.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/desktop/src/electron/ElectronHttpExecutor.test.ts](apps/desktop/src/electron/ElectronHttpExecutor.test.ts)
- [apps/desktop/src/updates/githubUpdateFeed.test.ts](apps/desktop/src/updates/githubUpdateFeed.test.ts)
- [apps/desktop/src/updates/releaseNotes.test.ts](apps/desktop/src/updates/releaseNotes.test.ts)
- [apps/desktop/src/updates/releaseNotes.ts](apps/desktop/src/updates/releaseNotes.ts)
- [apps/server/scripts/update-test-shard-weights.ts](apps/server/scripts/update-test-shard-weights.ts)
- [apps/server/src/cli/install.test.ts](apps/server/src/cli/install.test.ts)
- [apps/server/src/cli/install.ts](apps/server/src/cli/install.ts)
- [apps/server/src/cli/invocation.test.ts](apps/server/src/cli/invocation.test.ts)
- [apps/server/src/cli/invocation.ts](apps/server/src/cli/invocation.ts)
- [apps/server/src/cli/uninstall.test.ts](apps/server/src/cli/uninstall.test.ts)
- [apps/server/src/cli/uninstall.ts](apps/server/src/cli/uninstall.ts)
- [apps/server/src/cli/up.connect.test.ts](apps/server/src/cli/up.connect.test.ts)
- [apps/server/src/cli/up.test.ts](apps/server/src/cli/up.test.ts)
- [apps/server/src/cli/up.ts](apps/server/src/cli/up.ts)
- [apps/server/src/cli/update.test.ts](apps/server/src/cli/update.test.ts)
- [apps/server/src/cli/update.ts](apps/server/src/cli/update.ts)
- [apps/server/src/cloud/pinnedRuntime.test.ts](apps/server/src/cloud/pinnedRuntime.test.ts)
- [apps/server/src/cloud/pinnedRuntime.ts](apps/server/src/cloud/pinnedRuntime.ts)
- [apps/server/src/cloud/selfUpdate.test.ts](apps/server/src/cloud/selfUpdate.test.ts)
- [apps/server/src/cloud/selfUpdate.ts](apps/server/src/cloud/selfUpdate.ts)
- [apps/server/src/device/deviceToolMaintenance.test.ts](apps/server/src/device/deviceToolMaintenance.test.ts)
- [apps/server/src/device/deviceToolMaintenance.ts](apps/server/src/device/deviceToolMaintenance.ts)
- [apps/server/src/orchestration-v2/testkit/CursorReplayFixtures.integration.test.ts](apps/server/src/orchestration-v2/testkit/CursorReplayFixtures.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/GrokReplayFixtures.integration.test.ts](apps/server/src/orchestration-v2/testkit/GrokReplayFixtures.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/MuseReplayFixtures.integration.test.ts](apps/server/src/orchestration-v2/testkit/MuseReplayFixtures.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/OpenCodeReplayFixtures.integration.test.ts](apps/server/src/orchestration-v2/testkit/OpenCodeReplayFixtures.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/PiReplayFixtures.integration.test.ts](apps/server/src/orchestration-v2/testkit/PiReplayFixtures.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayFixtures.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayFixtures.ts)
- [apps/server/src/testUtils/shardWeights.json](apps/server/src/testUtils/shardWeights.json)
- [apps/server/src/testUtils/weightedShardSequencer.ts](apps/server/src/testUtils/weightedShardSequencer.ts)
- [apps/web/src/components/ProviderUpdatesAction.browser.test.tsx](apps/web/src/components/ProviderUpdatesAction.browser.test.tsx)
- [apps/web/src/components/ProviderUpdatesAction.tsx](apps/web/src/components/ProviderUpdatesAction.tsx)
- [apps/web/src/components/ServerUpdateAction.tsx](apps/web/src/components/ServerUpdateAction.tsx)
- [apps/web/src/components/chat/useAutoBalanceUpdateBanner.tsx](apps/web/src/components/chat/useAutoBalanceUpdateBanner.tsx)
- [apps/web/src/components/settings/UpdateTrackSwitchDialog.tsx](apps/web/src/components/settings/UpdateTrackSwitchDialog.tsx)
- [apps/web/src/components/settings/updateTrackSwitch.logic.test.ts](apps/web/src/components/settings/updateTrackSwitch.logic.test.ts)
- [apps/web/src/components/settings/updateTrackSwitch.logic.ts](apps/web/src/components/settings/updateTrackSwitch.logic.ts)
- [apps/web/src/components/sidebar/SidebarUpdatePill.browser.test.tsx](apps/web/src/components/sidebar/SidebarUpdatePill.browser.test.tsx)
- [apps/web/src/components/sidebar/SidebarUpdateReleaseNotes.tsx](apps/web/src/components/sidebar/SidebarUpdateReleaseNotes.tsx)
- [apps/web/src/components/sidebar/UpdateEverythingDialog.tsx](apps/web/src/components/sidebar/UpdateEverythingDialog.tsx)
- [apps/web/src/components/sidebar/updateEverything.logic.test.ts](apps/web/src/components/sidebar/updateEverything.logic.test.ts)
- [apps/web/src/components/sidebar/updateEverything.logic.ts](apps/web/src/components/sidebar/updateEverything.logic.ts)
- [apps/web/src/components/sidebar/useUpdateEverything.ts](apps/web/src/components/sidebar/useUpdateEverything.ts)
- [apps/web/src/state/npmRelease.test.ts](apps/web/src/state/npmRelease.test.ts)
- [apps/web/src/state/npmRelease.ts](apps/web/src/state/npmRelease.ts)
- [apps/web/src/versionSkew.test.ts](apps/web/src/versionSkew.test.ts)
- [apps/web/src/versionSkew.ts](apps/web/src/versionSkew.ts)
- [docs/operations/release.md](docs/operations/release.md)
- [docs/user/updating.md](docs/user/updating.md)
- [packages/contracts/src/environment.test.ts](packages/contracts/src/environment.test.ts)
- [patches/electron-updater@6.8.9.patch](patches/electron-updater@6.8.9.patch)
- [scripts/build-desktop-artifact.test.ts](scripts/build-desktop-artifact.test.ts)
- [scripts/build-desktop-artifact.ts](scripts/build-desktop-artifact.ts)
- [scripts/generate-release-notes.test.ts](scripts/generate-release-notes.test.ts)
- [scripts/generate-release-notes.ts](scripts/generate-release-notes.ts)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This page documents the continuous integration and delivery (CI/CD) pipeline used to build, sign, and distribute T3 Code desktop applications, the hosted web application, the T3 Connect relay service, the marketing site, the CLI package, and the shared Vite task cache Worker. The pipeline produces multi-platform desktop installers with code signing/notarization, publishes to GitHub Releases, distributes the CLI via npm and standalone self-contained archives, and deploys cloud services.

For local development setup, see [9.1 Development Setup](). For test suites and CI checks, see [9.2 Testing Infrastructure](). For auto-update runtime mechanics, see [4.3 Auto-Updates & Lifecycle]().

---

## 1. Release Workflow Overview

The release pipeline is driven by GitHub Actions [.github/workflows/release.yml:1-38]() and managed by maintainer release procedures [docs/operations/release.md:1-49](). It serializes nightly and stable execution to prevent race conditions while supporting manual dispatches, schedule triggers, and tag pushes.

### Release Job Graph

Title: "Release Pipeline Job Orchestration"
```mermaid
graph TD
    trigger[""Trigger: Tag push v*.*.*, Schedule, or Dispatch [github/workflows/release.yml:3-27]""]
    resolve_commit[""resolve_commit job [.github/workflows/release.yml:54-105]""]
    preflight[""preflight job [.github/workflows/release.yml:107-164]""]
    build_matrix[""desktop build matrix release-desktop.yml [.github/workflows/release-desktop.yml:1-120]""]
    publish_cli[""publish_cli job apps/server/scripts/cli.ts""]
    release[""release job (GitHub Release & Assets) [docs/operations/release.md:40-47]""]
    deploy_web[""deploy_web job (Vercel) [docs/operations/release.md:32-35]""]
    deploy_marketing[""deploy_marketing job (Vercel) [docs/operations/release.md:32-35]""]
    notify[""notify_discord job [docs/operations/release.md:45]""]

    trigger --> resolve_commit
    resolve_commit --> preflight
    preflight --> build_matrix
    preflight --> publish_cli
    preflight --> deploy_web
    preflight --> deploy_marketing
    build_matrix --> release
    publish_cli --> release
    release --> deploy_web
    release --> deploy_marketing
    release --> notify
```
Sources: [.github/workflows/release.yml:1-38](), [.github/workflows/release-desktop.yml:1-120](), [docs/operations/release.md:1-49]()

The release concurrency group serializes nightlies to prevent overlapping builds on the same commit, while stable tags run in an independent queue [.github/workflows/release.yml:34-37](). Stable releases are built from the commit of the *latest published nightly* rather than raw `main` HEAD, ensuring that stable ships code that nightly users have already vetted in production [docs/operations/release.md:23-26]().

Sources: [.github/workflows/release.yml:1-38](), [docs/operations/release.md:1-49]()

---

## 2. Preflight & Version Resolution

The `preflight` job handles version mapping, release channel definition, and eligibility checks [.github/workflows/release.yml:101-172]().

### Channel & Version Logic

- **Nightly:** Triggered via cron schedule or manual dispatch with `channel=nightly`. It invokes `scripts/resolve-nightly-release.ts` to compute a version string (e.g., `0.0.18-nightly.20260413.321`) based on the UTC date and run number [.github/workflows/release.yml:151-163]().
- **Stable:** Triggered by a `vX.Y.Z` tag or manual dispatch with `channel=stable`. Stable releases update the repository's latest release and default npm dist-tags [docs/operations/release.md:16-19]().
- **Preview:** A manual-only test train dispatched with `channel=preview`. It exercises the entire build/sign/notarize/smoke pipeline for a commit that end users must never receive, publishing under a `preview` prerelease identifier without attaching updater manifests (`latest*.yml`) [.github/workflows/release.yml:164-172](), [docs/operations/release.md:22]().

Sources: [.github/workflows/release.yml:101-172](), [docs/operations/release.md:1-49]()

---

## 3. Desktop & CLI Artifact Orchestration

Desktop artifacts are built in parallel across platform runners (macOS arm64/x64, Linux x64/arm64, Windows x64/arm64) [docs/operations/release.md:34-38](). The build scripts and workspace configurations are defined in `scripts/build-desktop-artifact.ts` [scripts/build-desktop-artifact.ts:1-126]().

### Platform and Resource Monitor Targets

Desktop artifacts bundle the Rust resource monitor binary (`t3-resource-monitor`), resolved through `resolveResourceMonitorRustTargets` to match target platform and architecture profiles [scripts/build-desktop-artifact.ts:140-154]().

```typescript
export function resolveResourceMonitorRustTargets(
  platform: typeof BuildPlatform.Type,
  arch: typeof BuildArch.Type,
): ReadonlyArray<string> {
  if (platform === "mac") {
    if (arch === "universal") {
      return ["aarch64-apple-darwin", "x86_64-apple-darwin"];
    }
    return [arch === "arm64" ? "aarch64-apple-darwin" : "x86_64-apple-darwin"];
  }
  if (platform === "linux") {
    return [arch === "arm64" ? "aarch64-unknown-linux-gnu" : "x86_64-unknown-linux-gnu"];
  }
  return [arch === "arm64" ? "aarch64-pc-windows-msvc" : "x86_64-pc-windows-msvc"];
}
```
[scripts/build-desktop-artifact.ts:140-154]()

The CLI executable is built via Effect CLI commands defined in `apps/server/scripts/cli.ts` [apps/server/scripts/cli.ts]() and packaged alongside self-contained runtime archives via `pinnedRuntimePaths` [apps/server/src/cloud/pinnedRuntime.ts:54-66]().

### Artifact & CLI Pipeline Architecture

Title: "CLI and Desktop Packaging Flow"
```mermaid
graph TD
    cli_script[""apps/server/scripts/cli.ts""]
    build_desktop[""scripts/build-desktop-artifact.ts [scripts/build-desktop-artifact.ts:25]""]
    resource_monitor[""native/resource-monitor (Cargo) [scripts/build-desktop-artifact.ts:141-154]""]
    electron_builder[""electron-builder (apps/desktop) [scripts/build-desktop-artifact.ts:39]""]
    smoke_script[""scripts/release-smoke.ts""]

    cli_script --> electron_builder
    build_desktop --> resource_monitor
    resource_monitor --> electron_builder
    electron_builder --> smoke_script
```
Sources: [scripts/build-desktop-artifact.ts:1-126](), [apps/server/scripts/cli.ts](), [scripts/release-smoke.ts:1-210](), [apps/server/src/cloud/pinnedRuntime.ts:54-66]()

Sources: [scripts/build-desktop-artifact.ts:1-154](), [apps/server/scripts/cli.ts](), [docs/operations/release.md:34-49](), [apps/server/src/cloud/pinnedRuntime.ts:54-66]()

---

## 4. Hosted Web, Relay & Marketing Deployment

### Hosted Web & Marketing Site
- The web app (`apps/web`) and marketing site (`apps/marketing`) are built with Astro and deployed to Vercel upon release success [.github/workflows/release.yml:307-371]().
- The marketing site hosts platform download cards, release metadata, and installer scripts (`install.sh`, `install.ps1`) [apps/marketing/src/pages/index.astro:1-69](), [apps/marketing/src/pages/download.astro:1-89]().

### T3 Connect Relay Deployment
- The relay service (`infra/relay`) is deployed via `.github/workflows/deploy-relay.yml` using `alchemy deploy --stage prod` [infra/relay/package.json:1-13](), [.github/workflows/deploy-relay.yml:1-95]().
- It binds Cloudflare Workers, PlanetScale databases, Axiom telemetry, and Clerk authentication variables [.github/workflows/deploy-relay.yml:36-50]().

### Relay Deployment Pipeline

Title: "Relay Deployment Workflow"
```mermaid
graph TD
    relay_trigger[""Push to main or workflow_dispatch [.github/workflows/deploy-relay.yml:3-10]""]
    relay_job[""deploy_relay job [.github/workflows/deploy-relay.yml:12-60]""]
    alchemy_deploy[""Alchemy deploy (alchemy deploy --stage prod) [.github/workflows/deploy-relay.yml:61-80]""]
    commit_status[""Publish commit status to GitHub [.github/workflows/deploy-relay.yml:81-95]""]

    relay_trigger --> relay_job
    relay_job --> alchemy_deploy
    alchemy_deploy --> commit_status
```
Sources: [.github/workflows/deploy-relay.yml:1-95](), [infra/relay/package.json:1-13]()

Sources: [.github/workflows/deploy-relay.yml:1-95](), [apps/marketing/src/pages/index.astro:1-69](), [infra/relay/package.json:1-13]()

---

## 5. Quality Gates, Task Cache & Release Smoke Tests

Before publishing artifacts, the CI and release pipelines execute automated validation checks, leverage the shared Vite task cache worker, and execute smoke verification suites.

### Vite Task Cache Worker (`infra/task-cache`)
Monorepo builds and test runs interact with the shared `infra/task-cache` Worker via Vite+ and CI caching actions (`task-cache-read-token`) [.github/actions/setup-ci-deps/action.yml](), [.github/workflows/ci.yml:87-90](). This caches incremental compilation tasks across workspaces to accelerate continuous integration.

### Release Smoke Verification
`scripts/release-smoke.ts` simulates clean release environments by copying monorepo workspace manifests, constructing mock update manifests (`latest-mac.yml`, `latest-win-x64.yml`), and asserting version alignment across all packages [scripts/release-smoke.ts:1-210](). Runtime updates and self-update validation layers are managed via `ServerSelfUpdate` service workflows [apps/server/src/cloud/selfUpdate.ts:63-78]() and `ServerUpdateAction` component handlers [apps/web/src/components/ServerUpdateAction.tsx:111-170]().

### Smoke Test Workflow

Title: "Release Smoke Verification Flow"
```mermaid
graph TD
    smoke_start[""scripts/release-smoke.ts initialization""]
    copy_fixtures[""copyWorkspaceManifestFixture()""]
    write_manifests[""writeMacManifestFixtures() / writeWindowsManifestFixtures()""]
    assertions[""Verify version invariants & file existence""]

    smoke_start --> copy_fixtures
    copy_fixtures --> write_manifests
    write_manifests --> assertions
```
Sources: [scripts/release-smoke.ts:1-210](), [scripts/package.json:1-28](), [apps/server/src/cloud/selfUpdate.ts:63-78](), [apps/web/src/components/ServerUpdateAction.tsx:111-170]()

Sources: [scripts/release-smoke.ts:1-210](), [.github/workflows/ci.yml:1-182](), [scripts/package.json:1-28]()

---

# Page: Model Evals

# Model Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/provider/agentContextBudget.json](apps/server/src/provider/agentContextBudget.json)
- [evals/mcp-tool-use/README.md](evals/mcp-tool-use/README.md)
- [evals/mcp-tool-use/agent-device-help.txt](evals/mcp-tool-use/agent-device-help.txt)
- [evals/mcp-tool-use/cases/browser-routing.ndjson](evals/mcp-tool-use/cases/browser-routing.ndjson)
- [evals/mcp-tool-use/cases/orchestration.ndjson](evals/mcp-tool-use/cases/orchestration.ndjson)
- [evals/mcp-tool-use/cases/pull-requests.ndjson](evals/mcp-tool-use/cases/pull-requests.ndjson)
- [evals/mcp-tool-use/cases/secrets.ndjson](evals/mcp-tool-use/cases/secrets.ndjson)
- [evals/mcp-tool-use/cases/threads-vs-tasks.ndjson](evals/mcp-tool-use/cases/threads-vs-tasks.ndjson)
- [evals/mcp-tool-use/cases/visual-preview.ndjson](evals/mcp-tool-use/cases/visual-preview.ndjson)
- [evals/mcp-tool-use/devices.test.ts](evals/mcp-tool-use/devices.test.ts)
- [evals/mcp-tool-use/devices.ts](evals/mcp-tool-use/devices.ts)
- [evals/mcp-tool-use/regrade.ts](evals/mcp-tool-use/regrade.ts)
- [evals/mcp-tool-use/run.test.ts](evals/mcp-tool-use/run.test.ts)
- [evals/mcp-tool-use/run.ts](evals/mcp-tool-use/run.ts)
- [evals/mcp-tool-use/secret-grading.test.ts](evals/mcp-tool-use/secret-grading.test.ts)
- [evals/mcp-tool-use/secret-grading.ts](evals/mcp-tool-use/secret-grading.ts)
- [packages/client-runtime/src/device/screenshot.ts](packages/client-runtime/src/device/screenshot.ts)
- [packages/contracts/src/orchestratorMcp.test.ts](packages/contracts/src/orchestratorMcp.test.ts)
- [packages/provider-core/src/server/orchestrationInstructions.ts](packages/provider-core/src/server/orchestrationInstructions.ts)
- [packages/shared/src/png.ts](packages/shared/src/png.ts)

</details>



## Purpose and Scope

This page documents the model evaluation architecture located in the `evals/` package of the T3Code codebase. While unit tests (`.test.ts`) verify isolated code correctness, deterministic logic, and schema validations [packages/contracts/src/orchestratorMcp.test.ts:14-84](), model evals test the semantic capabilities, instruction following, and tool-use accuracy of large language models interacting with the T3Code server environment and MCP toolkits [packages/provider-core/src/server/orchestrationInstructions.ts:4-25]().

Sources:
- [packages/contracts/src/orchestratorMcp.test.ts:14-84]()
- [packages/provider-core/src/server/orchestrationInstructions.ts:4-25]()

---

## Why Evals Exist Alongside Unit Tests

Unit tests validate that specific functions (such as command dispatching, schema decoding, or state projection) behave predictably under hardcoded inputs. However, coding agents operate via probabilistic natural language reasoning coupled with tool invocation. 

Model evals address failure modes that unit tests cannot catch:
- **Instruction Adherence**: Verifying whether models follow complex developer instructions, such as calling `orchestrator_capabilities` before `delegate_task` [packages/provider-core/src/server/orchestrationInstructions.ts:10-10]().
- **Tool Selection Accuracy**: Ensuring agents choose the correct MCP tool (e.g., `t3_thread_read` vs `t3_thread_send`) instead of invoking fallback shells or CLI commands [packages/provider-core/src/server/orchestrationInstructions.ts:11-20]().
- **Multi-Turn Planning**: Assessing how well models manage background work tasks, handle cancellation events, and parse status updates.

```mermaid
graph TD
    "UnitTests" ["Unit Tests (apps/**/*.test.ts)"] -->|"Verifies"| "DeterministicCode" ["Code Correctness, Schemas, & Effect Services"]
    "ModelEvals" ["Model Evals (evals/*)"] -->|"Measures"| "ProbabilisticBehavior" ["Semantic Reasoning, MCP Tool Selection, & Instruction Adherence"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Separation of concerns between unit tests and model evaluations bridging Natural Language Space to Code Entity Space.*

Sources:
- [packages/contracts/src/orchestratorMcp.test.ts:14-84]()
- [packages/provider-core/src/server/orchestrationInstructions.ts:4-25]()

---

## The Shared Eval Shape (`run.ts` + `README.md`)

Every evaluation scenario within the eval suite conforms to a standard structural contract consisting of an execution runner and descriptive documentation [evals/mcp-tool-use/README.md:1-6]() [evals/mcp-tool-use/run.ts:3-7]().

### Structure of an Eval
- **`README.md`**: Defines the eval's hypothesis, prompt template, expected tool call sequence, and success criteria in natural language [evals/mcp-tool-use/README.md:1-5]() [evals/mcp-tool-use/README.md:25-32]().
- **`run.ts`**: Implements the Effect-based execution entrypoint that bootstraps the test container, invokes the provider adapter, feeds the prompt, captures the action sequence, and executes the grader assertions [evals/mcp-tool-use/run.ts:1-7]() [evals/mcp-tool-use/run.ts:72-76]().

```mermaid
graph TD
    "EvalReadme" ["evals/mcp-tool-use/README.md"] -->|"Defines Specification"| "EvalRunner" ["evals/mcp-tool-use/run.ts"]
    "EvalRunner" -->|"Configures Adapter"| "ClaudeAdapterV2" ["ClaudeAdapterV2.ts"]
    "EvalRunner" -->|"Simulates Shell"| "ShellModelSimulator" ["Shell Simulator & Toolkits"]
    "EvalRunner" -->|"Asserts Result"| "GraderAssertions" ["device-grading.ts & secret-grading.ts"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow and execution path from natural language eval specification to code entity validation.*

Sources:
- [evals/mcp-tool-use/README.md:1-32]()
- [evals/mcp-tool-use/run.ts:1-76]()

---

## Specific Eval Suites: `mcp-tool-use`, `thread-titles`, and Others

The eval suite includes dedicated benchmarks for critical agent capabilities:

1. **`mcp-tool-use`**: Evaluates the agent's ability to discover and invoke orchestrator MCP tools (such as `delegate_task`, `task_status`, `task_cancel`, `device_open`, and `html_render`) without falling back to raw terminal commands [evals/mcp-tool-use/README.md:1-5]() [evals/mcp-tool-use/cases/orchestration.ndjson:1-1]().
2. **`thread-titles`, `pr-content`, `voice-cleanup`, and `test-signal`**: Test specialized text generation and review services, ensuring concise summaries, proper formatting, and correct PR linkage without leaking internal protocol tokens [evals/mcp-tool-use/cases/pull-requests.ndjson:1-2]() [evals/mcp-tool-use/cases/visual-preview.ndjson:1-2]().

Sources:
- [evals/mcp-tool-use/README.md:1-5]()
- [evals/mcp-tool-use/cases/orchestration.ndjson:1-1]()
- [evals/mcp-tool-use/cases/pull-requests.ndjson:1-2]()
- [evals/mcp-tool-use/cases/visual-preview.ndjson:1-2]()

---

## How Graders Are Unit Tested in CI

To prevent flaky evaluations and regression in grading logic itself, grading assertions are unit tested using deterministic replay transcripts and fixtures [evals/mcp-tool-use/run.test.ts:48-136]() [evals/mcp-tool-use/devices.test.ts:78-119]().

- **Replay Transcripts & Fixtures**: Recorded interactions between models and MCP services are stored as NDJSON files or compressed JSON fixtures under `evals/mcp-tool-use/cases/` and `evals/mcp-tool-use/templates/` [evals/mcp-tool-use/devices.test.ts:69-74]().
- **Deterministic Simulation**: Test harnesses load the scenarios, feed them through helper utilities like `makeSample()` and `buildMessages()`, and pass the resulting timeline items to the grader functions [evals/mcp-tool-use/devices.test.ts:127-154]().
- **CI Execution**: Vitest projects execute these tests (`run.test.ts`, `devices.test.ts`) to ensure grading scripts correctly flag tool misuse, schema violations, or structural regressions [evals/mcp-tool-use/run.test.ts:48-136]() [evals/mcp-tool-use/devices.test.ts:78-119]().

Sources:
- [evals/mcp-tool-use/run.test.ts:48-136]()
- [evals/mcp-tool-use/devices.test.ts:69-154]()

---

## How to Add a New Eval

To add a new model evaluation scenario to the codebase:

1. **Create the Directory or Case File**: Add a new case entry under an NDJSON file in `evals/mcp-tool-use/cases/` (e.g., `orchestration.ndjson`, `visual-preview.ndjson`) [evals/mcp-tool-use/cases/orchestration.ndjson:1-1]() [evals/mcp-tool-use/cases/visual-preview.ndjson:1-1]().
2. **Write the Specification**: Document the test objective, experience, rule, and world mocks [evals/mcp-tool-use/README.md:23-32]() [evals/mcp-tool-use/cases/orchestration.ndjson:1-1]().
3. **Configure the Harness in `run.ts`**: Ensure the appropriate toolkits (e.g., `DeviceToolkit`, `HtmlToolkit`, `OrchestratorToolkit`) are bound in the test run loop [evals/mcp-tool-use/run.ts:55-70]().
4. **Define Graders**: Write pure assertion functions in companion grading modules (`device-grading.ts`, `secret-grading.ts`, or `run.test.ts`) that inspect emitted tool calls and final text [evals/mcp-tool-use/run.ts:76-96]() [evals/mcp-tool-use/run.test.ts:48-136]().
5. **Verify and Test**: Validate the case using dry runs (`pnpm mcp-tool-use --dry-run --case <id>`) and run unit tests to confirm assertions pass [evals/mcp-tool-use/README.md:18-33]() [evals/mcp-tool-use/run.test.ts:48-136]().

Sources:
- [evals/mcp-tool-use/README.md:18-33]()
- [evals/mcp-tool-use/run.ts:55-96]()
- [evals/mcp-tool-use/cases/orchestration.ndjson:1-1]()
- [evals/mcp-tool-use/run.test.ts:48-136]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



This page provides definitions and technical context for codebase-specific terminology used throughout T3Code. It serves as a high-level onboarding bridge between conceptual jargon and specific implementation entities in the codebase.

As a parent page, this overview outlines core concepts across orchestration and client tooling. For deep technical implementation details, see the child glossary pages:
- [Glossary: Orchestration & Provider Runtime](#10.1) — Core server-side/domain terms such as project, thread, turn, command/event/read model, reactors, provider runtime, and checkpoints.
- [Glossary: Clients, Remote Access, and Tooling](#10.2) — Client- and infrastructure-facing terms including `environmentId`, RPC sessions, worktree mode, stacked git actions, terminal rendering, relay linking, Clerk auth, desktop IPC, release channels, and tooling rules.

---

## Orchestration & Session Terms

The orchestration layer manages the lifecycle of AI-powered coding interactions, from user command input through provider execution, workspace state updates, and durable event-sourced persistence.

### Key Concepts
- **Project**: A logical workspace record rooted at a directory, representing the local code repository or environment workspace, managed via orchestration services [apps/server/src/orchestration-v2/Orchestrator.ts:24-70]().
- **Thread**: A conversational context and durable history of interactions for a project, tracking commands and events [apps/server/src/orchestration-v2/Orchestrator.ts:38-56]().
- **Turn**: One user-to-agent interaction cycle including the AI model's response and subsequent internal follow-ups.

### Event Sourcing Components
- **Decider & Command Processing**: Functions and policies that validate incoming commands (`OrchestrationV2Command`) against current state and emit domain events [apps/server/src/orchestration-v2/Orchestrator.ts:32-46]().
- **Reactors**: Services that react to events or provider runtime actions to perform side effects such as state reconciliation, watch loops, or pull request tracking [apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]().

For complete definitions, workflow descriptions, and type references, see the details in [Glossary: Orchestration & Provider Runtime](#10.1).

Diagram: Orchestration Entity Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Turn[""A Turn""]
        State[""The State Read Model""]
        ProviderExec[""AI Provider Execution""]
    end

    subgraph "Code-Entity-Space"
        TurnId["TurnItemId"]
        ProjectionStoreV2["ProjectionStoreV2"]
        OrchestratorV2["OrchestratorV2"]
        ThreadPullRequestLink["ThreadPullRequestLink"]
    end

    Turn -->|Identified-by| TurnId
    Turn -->|Managed-by| ProjectionStoreV2
    State -->|Managed-by| OrchestratorV2
    ProviderExec -->|Linked-via| ThreadPullRequestLink
```
Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:24-70](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]()

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:24-70](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]()

---

## Clients, Remote Access, and Tooling

This section outlines key terminology around how end-users and clients (web, desktop, mobile) interact with the T3Code backend, including the remote-access and infrastructure concepts.

### Key Concepts

- **environmentId**: A unique string ID that scopes a backend server instance environment, including machine state and auth boundaries [packages/contracts/src/orchestrationV2.ts:137-140]().
- **Relay Linking**: The mechanism for connecting remote clients to managed environments through cloud relay infrastructure, enabling tunnels and secure remote access [packages/contracts/src/orchestrationV2.ts:116-121]().
- **Worktree Mode**: An isolated Git working tree per thread for safe editing without polluting the user’s main repository checkout [apps/server/src/orchestration-v2/Orchestrator.ts:12-15]().
- **Stacked Git Actions**: Server-side coordination of multiple git-related operations bundled into atomic workflows and viewable via integration layers [apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]().
- **Terminal & Ghostty**: Terminal sessions managed by terminal managers and rendered using native renderer integrations.

For a full breakdown of client-side and tooling-specific terminology, including Clerk auth, IPC bridging, preview automation, and packaging, see [Glossary: Clients, Remote Access, and Tooling](#10.2).

Diagram: Git & Client Entity Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        WorktreeMode[""Worktree Isolation Mode""]
        RpcRouting[""WebSocket RPC Routing""]
        TerminalMgmt[""Terminal Management""]
    end

    subgraph "Code-Entity-Space"
        ThreadShell["OrchestrationV2ThreadShell"]
        ThreadManagementService["ThreadManagementService"]
        AgentAwarenessRelay["AgentAwarenessRelay"]
    end

    WorktreeMode -->|Type| ThreadShell
    RpcRouting -->|Schema| ThreadManagementService
    TerminalMgmt -->|Summary| AgentAwarenessRelay
```
Sources:  
[packages/contracts/src/orchestrationV2.ts:116-140](),  
[apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]()

Sources:  
[packages/contracts/src/orchestrationV2.ts:116-140](),  
[apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]()

---

## Quick Reference Table

| Term               | Definition                                                                                           | Code Pointer                                    |
|--------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------|
| **Effect**         | Functional programming runtime managing dependencies, concurrency, and typed errors in T3Code.     | [apps/server/src/orchestration-v2/Orchestrator.ts:93-105]() |
| **vp**             | Abbreviation for `vite-plus`, the build and dev task orchestration CLI tool used in T3Code.       | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:7-10]() |
| **Provider**       | An AI model adapter/driver managed by T3Code for AI interaction.                                 | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:139-146]() |
| **MCP**            | Model Context Protocol, used by AI agents for tool integration and preview automation.              | [packages/contracts/src/orchestrationV2.ts:96-98]() |
| **Ghostty**        | Terminal rendering engine integrated into T3Code’s terminal UI for fast, interactive consoles.    | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:97-99]() |

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:93-105](),  
[apps/server/src/orchestration-v2/runtimeLayer.test.ts:7-146](),  
[packages/contracts/src/orchestrationV2.ts:96-98]()

---

This overview page establishes the foundational vocabulary for navigating the T3Code system. For full technical detail including type definitions, function pointers, and runtime behaviors, please see the child pages listed at the start.

---

# Page: Glossary: Orchestration & Provider Runtime

# Glossary: Orchestration & Provider Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)
- [apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts](apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/EffectOutbox.ts](apps/server/src/orchestration-v2/EffectOutbox.ts)
- [apps/server/src/orchestration-v2/EffectWorker.test.ts](apps/server/src/orchestration-v2/EffectWorker.test.ts)
- [apps/server/src/orchestration-v2/EffectWorker.ts](apps/server/src/orchestration-v2/EffectWorker.ts)
- [apps/server/src/orchestration-v2/EventSink.test.ts](apps/server/src/orchestration-v2/EventSink.test.ts)
- [apps/server/src/orchestration-v2/EventSink.ts](apps/server/src/orchestration-v2/EventSink.ts)
- [apps/server/src/orchestration-v2/FoundationPersistence.test.ts](apps/server/src/orchestration-v2/FoundationPersistence.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionRecovery.test.ts](apps/server/src/orchestration-v2/ProjectionRecovery.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts](apps/server/src/orchestration-v2/ProviderSessionManager.test.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.ts](apps/server/src/orchestration-v2/ProviderSessionManager.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.test.ts](apps/server/src/orchestration-v2/RestartContinuation.test.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.ts](apps/server/src/orchestration-v2/RestartContinuation.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.test.ts](apps/server/src/orchestration-v2/RunExecutionService.test.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.ts](apps/server/src/orchestration-v2/RunExecutionService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts](apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.ts](apps/server/src/orchestration-v2/runtimeLayer.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/provider/ClaudeTurnTokenUsage.ts](apps/server/src/provider/ClaudeTurnTokenUsage.ts)
- [apps/server/src/provider/CodexMcpElicitation.test.ts](apps/server/src/provider/CodexMcpElicitation.test.ts)
- [apps/server/src/provider/CodexMcpElicitation.ts](apps/server/src/provider/CodexMcpElicitation.ts)
- [apps/server/src/provider/TurnTokenUsage.test.ts](apps/server/src/provider/TurnTokenUsage.test.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [apps/server/src/workspace/restoreMissingWorktree.ts](apps/server/src/workspace/restoreMissingWorktree.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/effect-codex-app-server/src/replay.ts](packages/effect-codex-app-server/src/replay.ts)
- [packages/provider-core/src/server/ProviderAdapter.ts](packages/provider-core/src/server/ProviderAdapter.ts)
- [packages/provider-core/src/server/failure.test.ts](packages/provider-core/src/server/failure.test.ts)
- [packages/provider-core/src/server/failure.ts](packages/provider-core/src/server/failure.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)

</details>



This page defines core server-side and domain terms, architectural patterns, data flows, and key types crucial for understanding the orchestration engine (`orchestration-v2`) and provider runtime integration in T3Code. It covers domain entities, event sourcing constructs, outbox patterns, reactor background processing, provider adapters, sessions, runtime policies, checkpoint mechanisms, and curated failures.

---

## 1. Domain Entities

### Project
- **Definition**: The top-level container representing a user's workspace root directory. Projects group threads and contain configuration, scripts, and repository tracking.
- **Key Types**:
  - `ProjectId` — branded string representing project identity `[packages/contracts/src/baseSchemas.ts:26-26]()`.
- **File Pointers**:
  - Project contracts: `[packages/contracts/src/baseSchemas.ts:26-26]()`
  - Orchestration v2 contracts: `[packages/contracts/src/orchestrationV2.ts:1-75]()`

### Thread
- **Definition**: A conversation within a project, representing a linear sequence of user-AI interactions and supporting agent lineages (forks, subagents).
- **Key Types**:
  - `ThreadId` — branded string for thread identity `[packages/contracts/src/baseSchemas.ts:35-35]()`.
  - `OrchestrationV2AppThread` — thread lifecycle, metadata, and linkage schema `[packages/contracts/src/orchestrationV2.ts:108-113]()`.
- **File Pointers**:
  - Thread identity: `[packages/contracts/src/baseSchemas.ts:35-35]()`
  - Lineage and thread definitions: `[packages/contracts/src/orchestrationV2.ts:108-113]()`

### Run & Turn
- **Definition**: A discrete execution attempt within a thread conversation turn, encapsulating prompts, model responses, and active provider communication states.
- **Key Types**:
  - `RunId`, `RunAttemptId` — branded execution and attempt identifiers `[packages/contracts/src/baseSchemas.ts:31-32]()`.
  - `OrchestrationV2ProviderTurn` — provider-level turn tracking and token usage state.
- **File Pointers**:
  - Run and attempt identifiers: `[packages/contracts/src/baseSchemas.ts:31-32]()`
  - Orchestration v2 runtime structures: `[packages/contracts/src/orchestrationV2.ts:1-75]()`

### Turn Items
- **Definition**: Fine-grained events and items within a turn, including tool executions, automated tasks, approvals, user input requests, or subagent activities represented as timeline components.
- **Key Types**:
  - `TurnItemId` — branded identifier for turn items `[packages/contracts/src/baseSchemas.ts:37-37]()`.
  - `OrchestrationV2TurnItem` — granular execution step model.
- **File Pointers**:
  - Turn item identifiers: `[packages/contracts/src/baseSchemas.ts:37-37]()`

Sources: `[packages/contracts/src/baseSchemas.ts:26-37](), [packages/contracts/src/orchestrationV2.ts:1-113]()`

---

## 2. Event Sourcing, Command, Projection & Outbox

T3Code utilizes an event sourcing architecture in the orchestration engine to manage state transitions and persistence of thread and project interactions.

### Command → Event → Projection Pipeline

1. **Command**: An intent or request to modify system state, dispatched via Effect RPC handlers processed by the orchestrator.
   - Orchestrator command handling: `[apps/server/src/orchestration-v2/Orchestrator.ts:135-155]()`
2. **Decider & Executor**: Pure business logic validating commands against current state and producing domain events.
   - Command executor: `[apps/server/src/orchestration-v2/ThreadCommandExecutor.ts]()`
3. **Event Store & Event Sink**: Persisted stream of domain events recording state changes durably.
   - Event sink and persistence: `[apps/server/src/orchestration-v2/EventSink.ts]()`
4. **Projector & Projection Store**: Functions that consume events and update the persistent read model (`ProjectionStoreV2`) for efficient queries and UI subscriptions.
   - Projection store implementation: `[apps/server/src/orchestration-v2/ProjectionStore.ts:94-146]()`
5. **Effect Outbox**: Durable side-effect runner ensuring asynchronous actions or external deliveries (such as push notifications or webhook tasks) are reliably executed alongside domain event commits.
   - Outbox service implementation: `[apps/server/src/orchestration-v2/EffectOutbox.ts]()`

### Diagram: Command to Read Model Projection Flow

```mermaid
graph TD
  CMD["ClientRPCRequest"] --> OrchEngine["OrchestratorDispatch"]
  OrchEngine --> CommandExecutor["ThreadCommandExecutor"]
  CommandExecutor -->|Emits Events| EventSink["EventSinkV2"]
  EventSink --> EventStore["OrchestrationEventStore"]
  EventStore --> ProjectionStore["ProjectionStoreV2"]
  ProjectionStore -->|Apply Event| Projector["applyToProjection"]
  Projector --> ReadModelDB["ProjectionDatabaseTables"]
```
Sources: `[apps/server/src/orchestration-v2/Orchestrator.ts:135-155](), [apps/server/src/orchestration-v2/ProjectionStore.ts:94-146](), [apps/server/src/orchestration-v2/EffectOutbox.ts]()`

---

## 3. Reactors, Receipts, and Settlement

- **Reactors**: Asynchronous background event processors subscribing to orchestration event streams to drive continuous side effects, such as pull request watching (`[apps/server/src/orchestration-v2/PullRequestWatchReactor.ts]()`) or runtime recovery (`[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts]()`).
- **Receipts**: Track the completion of side-effect or command execution pipelines to guarantee idempotency and durable state synchronization.
- **Settlement**: The state transition where a thread or run concludes all active background work, quiescing execution and finalizing history for archival or inspection.

Sources: `[apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](), [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts]()`

---

## 4. Provider Runtime & Adapter Architecture

The Provider Runtime mediates interaction between the orchestration engine and AI provider implementations (Claude, Codex, etc.).

### Core Concepts

| Term | Description | File/Key Types |
|---|---|---|
| **Provider Adapter** | Driver-specific implementation interfacing with an AI provider SDK or protocol (e.g. Claude SDK or Codex App Server). | `ClaudeAdapterV2` `[apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-50](), CodexAdapterV2` `[apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts:1-50]()` |
| **Provider Driver** | Configuration and capability definitions distinguishing driver types (e.g., `ProviderDriverKind`). | `ProviderDriverKind` `[packages/contracts/src/baseSchemas.ts]()` |
| **Provider Session Manager** | Manages live session residency, idle release, explicit shutdown, and error recovery across turns. | `ProviderSessionManagerV2` `[apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181]()` |
| **Runtime Policy** | Configuration dictating context window limits, compaction windows, effort levels, and tool authorization scopes. | `ClaudeSettings`, `CodexSettings` `[packages/contracts/src/orchestrationV2.ts]()` |

### Provider Runtime Event Flow Diagram

```mermaid
graph TD
  Orchestrator["OrchestratorV2"]
  SessionManager["ProviderSessionManagerV2"]
  ClaudeAdapter["ClaudeAdapterV2"]
  ClaudeSDK["ClaudeAgentSDK"]
  Ingestion["ProviderEventIngestor"]

  Orchestrator -->|Open Session| SessionManager
  SessionManager -->|Initialize Runtime| ClaudeAdapter
  ClaudeAdapter -->|Query SDK| ClaudeSDK
  ClaudeSDK -->|Stream Messages| ClaudeAdapter
  ClaudeAdapter -->|Emit Events| Ingestion
  Ingestion -->|Record Domain Events| EventSink["EventSinkV2"]
```
Sources: `[apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-50](), [apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181]()`

---

## 5. Checkpoints, Diffs & Curated Failures

Checkpointing enables tracking of workspace snapshots at various points in time (baseline, after turns), supporting diff generation and thread reversion.

### Concepts

- **Baseline Checkpoint**: Snapshot recorded before a turn execution begins.
- **Turn Checkpoint**: Snapshot captured after turn completion, indexed by `CheckpointId` and `CheckpointRef` (`[packages/contracts/src/baseSchemas.ts:9-11]()`).
- **Checkpoint Service**: Manages Git-based snapshots, worktrees, and diff resolutions.
  - Checkpoint service pointer: `[apps/server/src/orchestration-v2/CheckpointService.ts]()`
- **Curated Failures**: Standardized, user-facing error structures produced when provider invocation, workspace preparation, or tool execution fails, classifying errors for UI reporting and retry logic.
  - Failure representation: `[packages/provider-core/src/server/failure.ts]()`

Sources: `[packages/contracts/src/baseSchemas.ts:9-11](), [packages/provider-core/src/server/failure.ts]()`

---

## 6. Important Types Summary

| Concept | Representative Type or Class | File Location |
|---------|-----------------------------|---------------|
| ProjectId | `ProjectId` (branded string) | `[packages/contracts/src/baseSchemas.ts:26-26]()` |
| ThreadId | `ThreadId` (branded string) | `[packages/contracts/src/baseSchemas.ts:35-35]()` |
| TurnItemId | `TurnItemId` (branded string) | `[packages/contracts/src/baseSchemas.ts:37-37]()` |
| AppThread | `OrchestrationV2AppThread` | `[packages/contracts/src/orchestrationV2.ts:108-113]()` |
| Context Transfer | `OrchestrationV2ContextTransfer` | `[packages/contracts/src/orchestrationV2.ts:166-191]()` |
| Orchestrator | `Orchestrator` service methods | `[apps/server/src/orchestration-v2/Orchestrator.ts:135-182]()` |
| Projection Store | `ProjectionStoreV2` | `[apps/server/src/orchestration-v2/ProjectionStore.ts:94-146]()` |
| Session Manager | `ProviderSessionManagerV2` | `[apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181]()` |
| Outbox | `EffectOutbox` | `[apps/server/src/orchestration-v2/EffectOutbox.ts]()` |

Sources: `[packages/contracts/src/baseSchemas.ts:26-37](), [packages/contracts/src/orchestrationV2.ts:108-191](), [apps/server/src/orchestration-v2/Orchestrator.ts:135-182](), [apps/server/src/orchestration-v2/ProjectionStore.ts:94-146](), [apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181](), [apps/server/src/orchestration-v2/EffectOutbox.ts]()`

---

## 7. Summary Diagrams Bridging Natural Language to Code Entities

### 7.1 Orchestration Domain Entities to Code Types

```mermaid
graph TD
  Project["Project Workspace Root"] -->|groups| Thread["OrchestrationV2AppThread"]
  Thread -->|contains| Run["OrchestrationV2Run"]
  Run -->|produces| TurnItem["OrchestrationV2TurnItem"]

  ProjectId[/"ProjectId (baseSchemas.ts)"/] -.-> Project
  ThreadId[/"ThreadId (baseSchemas.ts)"/] -.-> Thread
  RunId[/"RunId (baseSchemas.ts)"/] -.-> Run
  TurnItemId[/"TurnItemId (baseSchemas.ts)"/] -.-> TurnItem
```
Sources: `[packages/contracts/src/baseSchemas.ts:26-37](), [packages/contracts/src/orchestrationV2.ts:108-113]()`

### 7.2 Provider Runtime Structure Aligning with Code

```mermaid
graph TD
  Orchestrator[/"Orchestrator.ts"/] -->|Manages Sessions| SessionMgr[/"ProviderSessionManager.ts"/]
  SessionMgr -->|Activates Driver| ClaudeAdapter[/"ClaudeAdapterV2.ts"/]
  ClaudeAdapter -->|Invokes SDK| ClaudeSDK["@anthropic-ai/claude-agent-sdk"]
  ClaudeAdapter -->|Streams Events| EventIngestor[/"ProviderEventIngestor.ts"/]
  EventIngestor -->|Writes Events| ProjStore[/"ProjectionStore.ts"/]
```
Sources: `[apps/server/src/orchestration-v2/Orchestrator.ts:1-50](), [apps/server/src/orchestration-v2/ProviderSessionManager.ts:1-50](), [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-50](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-50]()`

---

## 8. References and Sources

- Base Schemas: `[packages/contracts/src/baseSchemas.ts:26-37]()`
- Orchestration V2 Contracts: `[packages/contracts/src/orchestrationV2.ts:108-191]()`
- Orchestrator Engine: `[apps/server/src/orchestration-v2/Orchestrator.ts:135-182]()`
- Projection Store: `[apps/server/src/orchestration-v2/ProjectionStore.ts:94-146]()`
- Provider Session Manager: `[apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181]()`
- Claude Adapter Implementation: `[apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-50]()`
- Effect Outbox: `[apps/server/src/orchestration-v2/EffectOutbox.ts]()`

Sources: `[packages/contracts/src/baseSchemas.ts:26-37](), [packages/contracts/src/orchestrationV2.ts:108-191](), [apps/server/src/orchestration-v2/Orchestrator.ts:135-182](), [apps/server/src/orchestration-v2/ProjectionStore.ts:94-146](), [apps/server/src/orchestration-v2/ProviderSessionManager.ts:152-181](), [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:1-50](), [apps/server/src/orchestration-v2/EffectOutbox.ts]()`

---

# Page: Glossary: Clients, Remote Access, and Tooling

# Glossary: Clients, Remote Access, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/src/connection/runtime.ts](apps/mobile/src/connection/runtime.ts)
- [apps/mobile/src/features/home/HomeRouteScreen.tsx](apps/mobile/src/features/home/HomeRouteScreen.tsx)
- [apps/mobile/src/features/home/HomeScreen.tsx](apps/mobile/src/features/home/HomeScreen.tsx)
- [apps/mobile/src/features/home/home-list-filter-menu.test.ts](apps/mobile/src/features/home/home-list-filter-menu.test.ts)
- [apps/mobile/src/features/home/home-list-filter-menu.ts](apps/mobile/src/features/home/home-list-filter-menu.ts)
- [apps/mobile/src/features/home/swipe-row-activation.test.ts](apps/mobile/src/features/home/swipe-row-activation.test.ts)
- [apps/mobile/src/features/home/swipe-row-activation.ts](apps/mobile/src/features/home/swipe-row-activation.ts)
- [apps/mobile/src/features/home/thread-swipe-actions.tsx](apps/mobile/src/features/home/thread-swipe-actions.tsx)
- [apps/mobile/src/features/home/useThreadListActions.test.ts](apps/mobile/src/features/home/useThreadListActions.test.ts)
- [apps/mobile/src/features/home/useThreadListActions.ts](apps/mobile/src/features/home/useThreadListActions.ts)
- [apps/mobile/src/features/observability/tracing.test.ts](apps/mobile/src/features/observability/tracing.test.ts)
- [apps/mobile/src/features/observability/tracing.ts](apps/mobile/src/features/observability/tracing.ts)
- [apps/mobile/src/features/threads/ThreadNavigationSidebar.tsx](apps/mobile/src/features/threads/ThreadNavigationSidebar.tsx)
- [apps/mobile/src/features/threads/thread-list-v2-items.tsx](apps/mobile/src/features/threads/thread-list-v2-items.tsx)
- [apps/mobile/src/features/threads/threadListAnimations.ts](apps/mobile/src/features/threads/threadListAnimations.ts)
- [apps/mobile/src/features/threads/threadListV2.test.ts](apps/mobile/src/features/threads/threadListV2.test.ts)
- [apps/mobile/src/features/threads/threadListV2.ts](apps/mobile/src/features/threads/threadListV2.ts)
- [apps/mobile/src/state/olderSettledShelf.ts](apps/mobile/src/state/olderSettledShelf.ts)
- [apps/mobile/src/state/server.ts](apps/mobile/src/state/server.ts)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/src/cloud/relayTracing.ts](apps/server/src/cloud/relayTracing.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.test.ts](apps/server/src/orchestration-v2/ThreadSearch.test.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.ts](apps/server/src/orchestration-v2/ThreadSearch.ts)
- [apps/server/src/orchestration-v2/messageSearchIndex.ts](apps/server/src/orchestration-v2/messageSearchIndex.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/Sidebar.logic.test.ts](apps/web/src/components/Sidebar.logic.test.ts)
- [apps/web/src/components/Sidebar.logic.ts](apps/web/src/components/Sidebar.logic.ts)
- [apps/web/src/components/Sidebar.tsx](apps/web/src/components/Sidebar.tsx)
- [apps/web/src/components/chat/ChatComposer.tsx](apps/web/src/components/chat/ChatComposer.tsx)
- [apps/web/src/components/chat/composerCommandKey.ts](apps/web/src/components/chat/composerCommandKey.ts)
- [apps/web/src/composer-list-continuation.test.ts](apps/web/src/composer-list-continuation.test.ts)
- [apps/web/src/composer-list-continuation.ts](apps/web/src/composer-list-continuation.ts)
- [apps/web/src/composer-logic.test.ts](apps/web/src/composer-logic.test.ts)
- [apps/web/src/composer-logic.ts](apps/web/src/composer-logic.ts)
- [apps/web/src/connection/runtime.ts](apps/web/src/connection/runtime.ts)
- [apps/web/src/lib/runtime.test.ts](apps/web/src/lib/runtime.test.ts)
- [apps/web/src/lib/runtime.ts](apps/web/src/lib/runtime.ts)
- [apps/web/src/observability/clientTracer.ts](apps/web/src/observability/clientTracer.ts)
- [apps/web/src/observability/clientTracing.ts](apps/web/src/observability/clientTracing.ts)
- [apps/web/src/state/olderSettledShelf.browser.test.tsx](apps/web/src/state/olderSettledShelf.browser.test.tsx)
- [apps/web/src/state/olderSettledShelf.ts](apps/web/src/state/olderSettledShelf.ts)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [docs/internals/composer-editors.md](docs/internals/composer-editors.md)
- [docs/user/composer.md](docs/user/composer.md)
- [docs/user/thread-sidebar.md](docs/user/thread-sidebar.md)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/client-runtime/src/authorization/layer.test.ts](packages/client-runtime/src/authorization/layer.test.ts)
- [packages/client-runtime/src/authorization/service.ts](packages/client-runtime/src/authorization/service.ts)
- [packages/client-runtime/src/connection/driver.ts](packages/client-runtime/src/connection/driver.ts)
- [packages/client-runtime/src/connection/resolver.test.ts](packages/client-runtime/src/connection/resolver.test.ts)
- [packages/client-runtime/src/connection/resolver.ts](packages/client-runtime/src/connection/resolver.ts)
- [packages/client-runtime/src/connection/supervisor.test.ts](packages/client-runtime/src/connection/supervisor.test.ts)
- [packages/client-runtime/src/connection/supervisor.ts](packages/client-runtime/src/connection/supervisor.ts)
- [packages/client-runtime/src/platform/storageDocument.test.ts](packages/client-runtime/src/platform/storageDocument.test.ts)
- [packages/client-runtime/src/platform/storageDocument.ts](packages/client-runtime/src/platform/storageDocument.ts)
- [packages/client-runtime/src/rpc/session.test.ts](packages/client-runtime/src/rpc/session.test.ts)
- [packages/client-runtime/src/rpc/session.ts](packages/client-runtime/src/rpc/session.ts)
- [packages/client-runtime/src/state/olderSettledThreads.test.ts](packages/client-runtime/src/state/olderSettledThreads.test.ts)
- [packages/client-runtime/src/state/olderSettledThreads.ts](packages/client-runtime/src/state/olderSettledThreads.ts)
- [packages/client-runtime/src/state/threadSettled.ts](packages/client-runtime/src/state/threadSettled.ts)
- [packages/client-runtime/src/state/threadSnoozed.test.ts](packages/client-runtime/src/state/threadSnoozed.test.ts)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/composerTrigger.test.ts](packages/shared/src/composerTrigger.test.ts)
- [packages/shared/src/composerTrigger.ts](packages/shared/src/composerTrigger.ts)
- [packages/shared/src/relayTracing.test.ts](packages/shared/src/relayTracing.test.ts)
- [packages/shared/src/relayTracing.ts](packages/shared/src/relayTracing.ts)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [patches/react-native-gesture-handler@3.5.0.patch](patches/react-native-gesture-handler@3.5.0.patch)
- [patches/react-native-keyboard-controller@1.23.0.patch](patches/react-native-keyboard-controller@1.23.0.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)
- [scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts](scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts)
- [scripts/scenarios/thread-search-finds-accented-message.e2e.ts](scripts/scenarios/thread-search-finds-accented-message.e2e.ts)
- [scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts](scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts)

</details>



This page defines the technical terminology and implementation details for the T3Code client applications (Desktop, Web, Mobile), their remote access infrastructure, and the supporting build and development tooling. It covers communication protocols, authentication flows, build pipelines (`vp`), UI state management (`shelves/snooze`, `composer triggers/chips`), and specialized rendering technologies (`ghostty`, preview automation).

---

## 1. Connection & Environment Management

The T3Code architecture employs a supervisor-based connection model to manage communication between clients and backend server runtimes.

### EnvironmentId and Targets

An `environmentId` is a globally unique identifier representing a specific runtime environment where T3Code server logic executes. This can be a local development machine, a remote SSH host, or a cloud-managed instance. It is defined as a branded string type [packages/contracts/src/ipc.ts:5]().

Clients connect to these environments using **Connection Targets**, which abstract over connection modalities and routes:
- **PrimaryConnectionTarget**: A direct HTTP or WebSocket connection to a known network address [packages/client-runtime/src/connection/registry.test.ts:49-54]().
- **RelayConnectionTarget**: A connection routed through the T3 Connect relay infrastructure, tunneling traffic behind NAT or firewalls [packages/client-runtime/src/connection/registry.test.ts:50-55]().

### Environment Supervisor & RPC Session

The `EnvironmentSupervisor` in the `client-runtime` package is the central state machine managing environment connection lifecycles [packages/client-runtime/src/connection/registry.test.ts:65](). It handles backoff retries, OS connectivity signals, and transitions across phases (`available`, `connecting`, `connected`, `offline`).

Upon readiness, the supervisor establishes an `RpcSession` wrapping a WebSocket-like client to invoke Effect RPC contracts [packages/client-runtime/src/connection/registry.test.ts:64]().

**Diagram: Connection Establishment Flow**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "EnvironmentSupervisor"
    participant D as "ConnectionDriver"
    participant R as "RpcSession"

    C->>S: "connect()"
    S->>S: "setPhase('connecting')"
    S->>D: "prepare(target)"
    D-->>S: "PreparedConnection (URL + Auth)"
    S->>D: "connect(entry)"
    D-->>S: "EnvironmentConnectionLease"
    S->>R: "Initialize RpcSession"
    R->>S: "ready"
    S->>S: "setPhase('connected')"
```
Sources: [packages/contracts/src/ipc.ts:5](), [packages/client-runtime/src/connection/registry.test.ts:42-66]()

---

## 2. Desktop Bridge, IPC & Release Tooling

### Desktop Bridge / IPC

The Desktop application runs as an Electron container hosting the React web UI, exposing native OS hooks through a preload script via Electron's `contextBridge` [apps/desktop/src/preload.ts:75-150](). APIs include filesystem translation (`getPathForFile`), SSH environment management (`ensureSshEnvironment`), and app branding metadata [apps/desktop/src/preload.ts:76-150]().

### Release Channels, Nightlies & AUR Packaging

Desktop updates use predefined channels (`latest`, `nightly`, `preview`) governed by the `DesktopUpdateChannel` type [packages/contracts/src/ipc.ts:80](). The `ElectronUpdater` module handles background checks and installs [apps/desktop/src/main.ts:35](). 
Official Linux distribution leverages Arch User Repository (AUR) packages (`t3code-bin` and `t3code-nightly-bin`) maintained under `packaging/aur` [README.md:72-86]().

Sources: [apps/desktop/src/preload.ts:75-150](), [packages/contracts/src/ipc.ts:80-108](), [apps/desktop/src/main.ts:35](), [README.md:72-86]()

---

## 3. Remote Access & T3 Connect

### Relay Infrastructure & Managed Endpoints

The `infra/relay` service provisions managed endpoints and tunnel connectors (`EnvironmentConnector` and `Linker`) to securely route traffic to remote development environments [infra/relay/src/environments/EnvironmentConnector.ts]().

### Clerk JWT & OAuth

Authentication relies on **Clerk**:
- JWT templates secure WebSocket and API connections.
- OAuth flows support CLI logins and desktop redirect allowlists, surfacing authentication state to the renderer via `exposeClerkBridge` [apps/desktop/src/preload.ts:32]().

Sources: [apps/desktop/src/preload.ts:32]()

---

## 4. Terminal & Preview Tooling

### Terminal Renderers (Ghostty)

T3 Code integrates terminal support via a WASM-compiled version of **Ghostty** primitives on the web frontend, streaming PTY input/output over RPC sessions managed by the backend `TerminalManager`.

### Preview Automation & MCP

The **Model Context Protocol (MCP)** and `PreviewManager` enable programmatic UI automation (clicking, typing, DOM snapshots) running via Playwright/Electron WebContents [apps/desktop/src/preview/Manager.ts:81-110]().

**Diagram: Terminal & Preview Entity Mapping**

```mermaid
graph TD
    subgraph "FrontendRenderer"
        GhosttySurface["GhosttyTerminalSurface"] -->|RPCStream| TermMgr["Server::TerminalManager"]
        PreviewView["PreviewPanel"] -->|IPC| PreviewMgr["apps/desktop/src/preview/Manager.ts::PreviewManager"]
    end

    subgraph "CodeEntities"
        TermMgr --- TerminalInput["packages/contracts/src/terminal.ts::TerminalAttachInput"]
        PreviewMgr --- BrowserSession["apps/desktop/src/preview/BrowserSession.ts"]
        MCPServer["McpHttpServer"] --- PreviewHost["packages/contracts/src/previewAutomation.ts::PreviewAutomationHost"]
    end
```
Sources: [packages/contracts/src/ipc.ts:76-98](), [apps/desktop/src/preview/Manager.ts:81-186]()

---

## 5. Git, Worktree & Stacked Actions

### Worktree & Env Mode

- **Worktree Mode**: Executes agent operations in an isolated Git worktree to protect the primary checkouts.
- **Env Mode**: Toggles dynamically between `local` and `worktree` depending on thread runtime state.

### Stacked Git Actions

The `GitActionsControl` component orchestrates composite operations like `commit`, `push`, and `create_pr` modeled via `GitStackedAction` types [packages/contracts/src/ipc.ts:1-15]().

Sources: [packages/contracts/src/ipc.ts:1-15]()

---

## 6. UI Tooling: Composer Triggers, Chips, Shelves & Build Orchestration (`vp`)

### Composer Triggers and Chips

The chat composer parses inline typing tokens (`@file`, `#pr`, `/command`) via `parseSideChatCommand` and `detectComposerTrigger` [apps/web/src/components/chat/ChatComposer.tsx:56](), [apps/web/src/composer-logic.ts:81](). Selected contexts render as interactive chips (`ComposerContextReferences`) that serialize metadata for agent consumption.

### Shelves and Snooze

Threads can be parked or snoozed into custom shelves using state helpers like `effectiveSnoozed` and `useOlderSettledShelf` [apps/web/src/components/Sidebar.tsx:29-157](), [apps/web/src/components/Sidebar.logic.ts:29-32](). A wake clock mechanism automatically restores snoozed threads to the active inbox when their expiry passes [apps/web/src/components/Sidebar.logic.ts:140-152]().

### Build Orchestration with `vp` (Vite+)

The monorepo uses Vite+ (`vp`) as its build and test task orchestrator across workspaces (`apps/*`, `packages/*`) [pnpm-workspace.yaml:83-84]().

### oxlint-plugin-t3code

Code quality is enforced via custom lint rules such as `namespace-node-imports` and `no-global-process-runtime` to prevent leaking Node-specific globals into browser bundles [apps/desktop/src/preload.ts:44-45]().

Sources: [apps/web/src/components/chat/ChatComposer.tsx:56](), [apps/web/src/composer-logic.ts:81](), [apps/web/src/components/Sidebar.tsx:29-157](), [apps/web/src/components/Sidebar.logic.ts:29-152](), [pnpm-workspace.yaml:83-84](), [apps/desktop/src/preload.ts:44-45]()

---

# Summary Diagram: Natural Language Terms to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Env["Environment & Supervisor"]
        NL_Bridge["Desktop Bridge & IPC"]
        NL_Composer["Composer Triggers & Chips"]
        NL_Shelf["Shelves & Snooze"]
        NL_Build["Build Tooling (Vite+)"]
    end

    subgraph "CodeEntitySpace"
        CE_Supervisor["EnvironmentSupervisor (packages/client-runtime/src/connection/registry.ts)"]
        CE_Bridge["desktopBridge (apps/desktop/src/preload.ts:75)"]
        CE_Composer["detectComposerTrigger (apps/web/src/composer-logic.ts:81)"]
        CE_Snooze["effectiveSnoozed (packages/client-runtime/src/state/thread-settled.ts)"]
        CE_Vp["Vite+ Engine (pnpm-workspace.yaml:83)"]
    end

    NL_Env --> CE_Supervisor
    NL_Bridge --> CE_Bridge
    NL_Composer --> CE_Composer
    NL_Shelf --> CE_Snooze
    NL_Build --> CE_Vp
```
Sources: [packages/client-runtime/src/connection/registry.test.ts:65](), [apps/desktop/src/preload.ts:75](), [apps/web/src/composer-logic.ts:81](), [packages/client-runtime/src/state/thread-settled.ts](), [pnpm-workspace.yaml:83-84]()

---

# References

- Connection & Environment:
  `packages/contracts/src/ipc.ts` (line 5)
  `packages/client-runtime/src/connection/registry.test.ts` (lines 42-66)
- Desktop Bridge & IPC:
  `apps/desktop/src/preload.ts` (lines 32, 44-45, 75-150)
  `apps/desktop/src/main.ts` (line 35)
  `packages/contracts/src/ipc.ts` (lines 80-108)
- Composer & Shelves:
  `apps/web/src/components/chat/ChatComposer.tsx` (line 56)
  `apps/web/src/composer-logic.ts` (line 81)
  `apps/web/src/components/Sidebar.tsx` (lines 29-157)
  `apps/web/src/components/Sidebar.logic.ts` (lines 29-152)
- Build & Tooling:
  `pnpm-workspace.yaml` (lines 83-84)
  `README.md` (lines 72-86)
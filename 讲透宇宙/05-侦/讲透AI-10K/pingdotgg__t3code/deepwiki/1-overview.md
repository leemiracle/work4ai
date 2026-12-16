<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 1 Overview · fetched 2026-11-19 -->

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


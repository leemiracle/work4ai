<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/website-installer-sync.yml](.github/workflows/website-installer-sync.yml)
- [apps/macos/Tests/OpenClawIPCTests/BundledGatewayPreparationTests.swift](apps/macos/Tests/OpenClawIPCTests/BundledGatewayPreparationTests.swift)
- [config/test-lines-allocations/installer-npm-prefix-failure.txt](config/test-lines-allocations/installer-npm-prefix-failure.txt)
- [docs/install/ansible.md](docs/install/ansible.md)
- [docs/install/bun.md](docs/install/bun.md)
- [docs/install/index.md](docs/install/index.md)
- [docs/install/installer.md](docs/install/installer.md)
- [docs/install/macos-vm.md](docs/install/macos-vm.md)
- [docs/install/node-compatibility.md](docs/install/node-compatibility.md)
- [docs/install/node.md](docs/install/node.md)
- [docs/platforms/chromeos.md](docs/platforms/chromeos.md)
- [docs/plugins/sdk-migration/removed-surfaces.md](docs/plugins/sdk-migration/removed-surfaces.md)
- [docs/plugins/sdk-subpaths.md](docs/plugins/sdk-subpaths.md)
- [docs/plugins/sdk-testing.md](docs/plugins/sdk-testing.md)
- [docs/start/getting-started.md](docs/start/getting-started.md)
- [extensions/acpx/package.json](extensions/acpx/package.json)
- [extensions/codex/package.json](extensions/codex/package.json)
- [extensions/cua-computer/package.json](extensions/cua-computer/package.json)
- [extensions/file-transfer/package.json](extensions/file-transfer/package.json)
- [extensions/llama-cpp/package.json](extensions/llama-cpp/package.json)
- [extensions/matrix/package.json](extensions/matrix/package.json)
- [extensions/memory-core/package.json](extensions/memory-core/package.json)
- [extensions/migrate-claude/package.json](extensions/migrate-claude/package.json)
- [extensions/openshell/package.json](extensions/openshell/package.json)
- [extensions/qa-lab/package.json](extensions/qa-lab/package.json)
- [extensions/signal/package.json](extensions/signal/package.json)
- [extensions/tsconfig.package-boundary.paths.json](extensions/tsconfig.package-boundary.paths.json)
- [extensions/xai/tsconfig.json](extensions/xai/tsconfig.json)
- [node-runtime-recovery.mjs](node-runtime-recovery.mjs)
- [node-version.mjs](node-version.mjs)
- [package.json](package.json)
- [packages/normalization-core/src/error-coercion.test.ts](packages/normalization-core/src/error-coercion.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/e2e/lib/bun-only-runtime/preinstall-lifecycle-paths.json](scripts/e2e/lib/bun-only-runtime/preinstall-lifecycle-paths.json)
- [scripts/install-cli.sh](scripts/install-cli.sh)
- [scripts/install-policy.sh](scripts/install-policy.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lib/plugin-sdk-entries.mts](scripts/lib/plugin-sdk-entries.mts)
- [scripts/lib/plugin-sdk-entrypoints.json](scripts/lib/plugin-sdk-entrypoints.json)
- [scripts/lib/plugin-sdk-private-local-only-subpaths.json](scripts/lib/plugin-sdk-private-local-only-subpaths.json)
- [scripts/preinstall-package-manager-warning.mjs](scripts/preinstall-package-manager-warning.mjs)
- [scripts/test-install-git-ref.sh](scripts/test-install-git-ref.sh)
- [src/entry.compile-cache.ts](src/entry.compile-cache.ts)
- [src/entry.respawn.ts](src/entry.respawn.ts)
- [src/entry.ts](src/entry.ts)
- [src/hooks/discovery.ts](src/hooks/discovery.ts)
- [src/infra/node-runtime-executable.test.ts](src/infra/node-runtime-executable.test.ts)
- [src/infra/node-runtime-executable.ts](src/infra/node-runtime-executable.ts)
- [src/infra/node-runtime-recovery.test.ts](src/infra/node-runtime-recovery.test.ts)
- [src/infra/node-runtime-update.test.ts](src/infra/node-runtime-update.test.ts)
- [src/infra/openclaw-cli-invocation.test.ts](src/infra/openclaw-cli-invocation.test.ts)
- [src/infra/openclaw-cli-shim.test.ts](src/infra/openclaw-cli-shim.test.ts)
- [src/infra/openclaw-cli-shim.ts](src/infra/openclaw-cli-shim.ts)
- [src/infra/package-dist-inventory.ts](src/infra/package-dist-inventory.ts)
- [src/infra/package-local-overrides-capture.ts](src/infra/package-local-overrides-capture.ts)
- [src/infra/runtime-guard.test.ts](src/infra/runtime-guard.test.ts)
- [src/process/release-stdin.test.ts](src/process/release-stdin.test.ts)
- [src/process/release-stdin.ts](src/process/release-stdin.ts)
- [src/worker/worker-deploy-entry.test.ts](src/worker/worker-deploy-entry.test.ts)
- [src/worker/worker-deploy-entry.ts](src/worker/worker-deploy-entry.ts)
- [test/helpers/node-version-cases.ts](test/helpers/node-version-cases.ts)
- [test/scripts/install-cli.test.ts](test/scripts/install-cli.test.ts)
- [test/scripts/install-git-pull.ps1](test/scripts/install-git-pull.ps1)
- [test/scripts/install-git-ref.test.ts](test/scripts/install-git-ref.test.ts)
- [test/scripts/install-ps1-entrypoint.ps1](test/scripts/install-ps1-entrypoint.ps1)
- [test/scripts/install-ps1-handoff.ps1](test/scripts/install-ps1-handoff.ps1)
- [test/scripts/install-ps1.release.test.ts](test/scripts/install-ps1.release.test.ts)
- [test/scripts/install-ps1.test.ts](test/scripts/install-ps1.test.ts)
- [test/scripts/install-sh-beta.test.ts](test/scripts/install-sh-beta.test.ts)
- [test/scripts/install-sh.provisioning.test.ts](test/scripts/install-sh.provisioning.test.ts)
- [test/scripts/install-sh.test.ts](test/scripts/install-sh.test.ts)
- [test/scripts/preinstall-package-manager-warning.test.ts](test/scripts/preinstall-package-manager-warning.test.ts)
- [test/scripts/website-installer-sync-workflow.test.ts](test/scripts/website-installer-sync-workflow.test.ts)

</details>



OpenClaw is a multi-platform AI gateway and personal assistant system that orchestrates secure, real-time conversations between messaging channels and advanced AI agent runtimes [package.json:2-22](). It functions as a central control plane (`gateway`), bridging popular messaging surfaces like WhatsApp, Telegram, Signal, and Discord to Large Language Models (LLMs) through a unified WebSocket RPC and HTTP API [package.json:11]().

Powered by the **Pi Agent Core** and the **Codex** app-server harness, OpenClaw operates under a single-operator trust model [pnpm-workspace.yaml:12-25](), [extensions/acpx/package.json:2-10]() [docs/plugins/sdk-subpaths.md:1-10](). It equips agents with rich local capabilities including filesystem access, browser automation, and secure shell execution [extensions/acpx/package.json:10-17]().

For initial setup and the onboarding wizard, see [Getting Started](#1.1). For fundamental system primitives, see [Core Concepts](#1.2). For details on the cross-platform native clients and monorepo build infrastructure, see [Platform Architecture](#1.3).

Sources: [package.json:2-22](), [package.json:11](), [pnpm-workspace.yaml:12-25](), [extensions/acpx/package.json:2-17](), [docs/plugins/sdk-subpaths.md:1-10]()

## Core Architecture

OpenClaw is structured as a monorepo managed via `pnpm` workspaces [pnpm-workspace.yaml:1-8](). The Gateway process handles connection pooling, RPC routing, authentication, and database-backed session state management.

### System Mapping: Gateway Architecture & Core Entities

```mermaid
graph TB
    subgraph "Messaging Channels (extensions/)"
        Telegram["extensions/telegram"]
        WhatsApp["extensions/whatsapp"]
        Signal["extensions/signal"]
        Discord["extensions/discord"]
    end

    subgraph "Gateway Control Plane (src/)"
        GatewayCore["openclaw.mjs"]
        ConfigSystem["package.json"]
        CLIEntrypoint["openclaw CLI"]
    end

    subgraph "Agent Runtime"
        PiAgentCore["Pi Agent Core"]
        AcpxBackend["extensions/acpx"]
        ToolSystem["src/tools/"]
    end

    subgraph "Multi-Platform Clients"
        ControlUI["ui/ (Control UI)"]
        TUI["src/tui/ (Terminal UI)"]
        InstallScripts["scripts/install.sh"]
    end

    Telegram --> GatewayCore
    WhatsApp --> GatewayCore
    Signal --> GatewayCore
    Discord --> GatewayCore

    GatewayCore --> ConfigSystem
    ConfigSystem --> PiAgentCore
    ConfigSystem --> AcpxBackend

    PiAgentCore --> ToolSystem
    AcpxBackend --> ToolSystem

    CLIEntrypoint --> GatewayCore
    ControlUI --> GatewayCore
    TUI --> GatewayCore
    InstallScripts --> CLIEntrypoint
```
Sources: [package.json:34-36](), [pnpm-workspace.yaml:1-8](), [scripts/install.sh:1-55](), [extensions/acpx/package.json:2-10]()

## Core Concepts & Subsystems

OpenClaw organizes its domain model around several fundamental primitives:
- **Gateway & Agents**: The persistent control plane daemon (`openclaw.mjs`) managing agent runners, model catalogs, and active execution loops [package.json:34-36](). Standing orders and agent system prompts are anchored by workspace configuration and agent specifications.
- **Sessions & Channels**: Conversation threads backed by SQLite transcript stores, receiving normalized ingress from messaging platform plugins [pnpm-workspace.yaml:1-8]().
- **Skills & Tools**: Modular functional units (`SKILL.md`) and execution tools providing capability injection and Model Context Protocol (MCP) bridges.

For an in-depth breakdown of these architectural blocks, see [Core Concepts](#1.2).

Sources: [package.json:34-36](), [pnpm-workspace.yaml:1-8]()

## Platform Architecture

OpenClaw supports multi-platform deployments across server daemon environments, web browsers, and native operating system applications using a shared TypeScript core.

| Platform | Component Role | Underlying Technology |
| :--- | :--- | :--- |
| **Server / Daemon** | Core Gateway & CLI | Node.js / TypeScript [package.json:2-3]() |
| **Browser / Web** | Control UI & WebChat | Vite / Solid [docs/plugins/sdk-subpaths.md:45-51]() |
| **Native Apps** | iOS, Android, macOS, Linux Clients | Swift, Kotlin, Tauri v2 [pnpm-workspace.yaml:1-8]() |
| **Containers** | Isolated Execution | Docker multi-arch manifests [package.json:6-10]() |

### Data Flow: Message Ingress and Tool Execution

```mermaid
sequenceDiagram
    actor User as "User"
    participant GW as "openclaw.mjs"
    participant InstallScript as "scripts/install.sh"
    participant WorkspaceHost as "extensions/acpx"
    participant Sandbox as "extensions/acpx"

    User->>InstallScript: "Run installer.sh"
    InstallScript->>GW: "Bootstrap CLI & Daemon"
    User->>GW: "Inbound Message RPC"
    GW->>WorkspaceHost: "acpx Session Manager"
    WorkspaceHost->>Sandbox: "Execute Sandboxed Tool"
    Sandbox-->>WorkspaceHost: "Return Result"
    WorkspaceHost-->>GW: "Tool Output"
    GW->>User: "Outbound Delivery"
```
Sources: [package.json:34-36](), [pnpm-workspace.yaml:1-8](), [scripts/install.sh:1-55](), [extensions/acpx/package.json:2-17]()

For full architectural details, see [Platform Architecture](#1.3).

## Getting Started

To initialize a local gateway instance and complete the onboarding wizard via the automated install script or CLI, use:

```bash
curl -fsSL https://openclaw.ai/install.sh | bash
openclaw onboard
```

The setup utility automatically provisions your initial workspace configuration, validates model provider API keys, and pairs your messaging channels [package.json:34-36](), [scripts/install.sh:1-55](), [scripts/install.ps1:1-20]().

For complete installation instructions, configuration files, and troubleshooting, see [Getting Started](#1.1).

Sources: [package.json:34-36](), [scripts/install.sh:1-55](), [scripts/install.ps1:1-20]()

---


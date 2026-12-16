<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 12 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [config/build-plugins/dev-rolldown-runtime-env.ts](config/build-plugins/dev-rolldown-runtime-env.ts)
- [config/build-plugins/dev-serve-config.ts](config/build-plugins/dev-serve-config.ts)
- [config/build-plugins/renderer-bundled-dev.ts](config/build-plugins/renderer-bundled-dev.ts)
- [config/build-plugins/worker-thread-entry-names.ts](config/build-plugins/worker-thread-entry-names.ts)
- [config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs](config/scripts/orcad-distribution/prebuilds/build-orcad-node.mjs)
- [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs](config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs)
- [config/scripts/orcad-distribution/template/build-orcad-template.mjs](config/scripts/orcad-distribution/template/build-orcad-template.mjs)
- [config/scripts/preflight/changed-checks/check-changed.mjs](config/scripts/preflight/changed-checks/check-changed.mjs)
- [config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs](config/scripts/test-runtime/node-worker/vitest-node-runtime-worker.mjs)
- [config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs](config/scripts/test-runtime/node-worker/vitest-worker-parent-exit.cjs)
- [config/vitest.config.ts](config/vitest.config.ts)
- [docs/agents-md-refs/component-fixtures.md](docs/agents-md-refs/component-fixtures.md)
- [docs/agents-md-refs/cross-platform-support.md](docs/agents-md-refs/cross-platform-support.md)
- [docs/agents-md-refs/git-workflow.md](docs/agents-md-refs/git-workflow.md)
- [docs/agents-md-refs/test-antipatterns.md](docs/agents-md-refs/test-antipatterns.md)
- [docs/development.md](docs/development.md)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.tr.md](docs/readme/README.tr.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/site/content/docs/mobile.mdx](docs/site/content/docs/mobile.mdx)
- [src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts](src/main/agent-hooks/identity/agent-identity-client.test-fixtures.ts)
- [src/main/agent-hooks/identity/agent-identity-demand.ts](src/main/agent-hooks/identity/agent-identity-demand.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-client.ts](src/main/agent-hooks/identity/agent-identity-worker-client.ts)
- [src/main/agent-hooks/identity/agent-identity-worker-entry.ts](src/main/agent-hooks/identity/agent-identity-worker-entry.ts)
- [src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts](src/main/runtime/rpc/methods/session-tabs/session-tab-agent-status-projection.ts)
- [src/renderer/src/i18n/en-runtime-required.json](src/renderer/src/i18n/en-runtime-required.json)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and technical abstractions used within Orca. It serves as a bridge between high-level functional requirements and the underlying implementation details in the Electron and React layers. The definitions here include relevant file pointers and implementation notes to aid developers in locating and understanding key concepts across the codebase.

---

## Core Domain Entities

### Repo (Repository)
In Orca, a **Repo** represents a registered base or parent Git repository, forming the foundational unit for managing source code workspaces.

- **Definition**: Contains metadata such as `id`, `path`, `badgeColor`, and optional `gitRemoteIdentity`. Supports remote attributes like `executionHostId` for SSH/WSL remote hosts.
- **Implementation**: Defined in TypeScript types in `src/shared/types.ts` [src/shared/types.ts:81-123]().
- **Persistence**: Stored persistently in the global state JSON file (`orca-data.json`) managed by the `Store` class [src/main/persistence.ts:1-8]().

Sources:
[src/shared/types.ts:81-123](), [src/main/persistence.ts:1-8]()

### Worktree
A **Worktree** is a Git worktree—an isolated checkout directory linked to a parent `Repo` sharing the same Git history.

- **Identification**: Uses composite IDs encoding repository and worktree context, including floating terminal worktree IDs for synthetic terminals.
- **Metadata**: `WorktreeMeta` holds UI-related data such as display name, badge colors, linked GitHub PR/issue info, last checked timestamps, and unread markers.
- **Lifecycle**: Managed client-side in a Zustand store slice (`WorktreeSlice`), with synchronization provided by `OrcaRuntimeService` in the main process [src/main/runtime/orca-runtime.ts:47-53]().
- **Relevant Types**: `Worktree`, `WorktreeMeta`, `WorktreeLineage`.
- **Key Files**: [src/shared/types.ts:220-250](), [src/renderer/src/store/slices/worktrees.ts:20-60](), [src/main/runtime/orca-runtime.ts:47-53]().

Sources:
[src/shared/types.ts:220-250](), [src/renderer/src/store/slices/worktrees.ts:20-60](), [src/main/runtime/orca-runtime.ts:47-53]()

### PTY (Pseudo-Terminal)
The process abstraction used to spawn and interact with shell processes, enabling terminal emulation.

- **Implementation**: Managed by `node-pty` in the main process, wrapped by providers such as `LocalPtyProvider`, `SshPtyProvider`, and `DaemonPtyProvider`.
- **IPC Transport**: PTY commands and streaming data are exchanged over IPC channels (`pty:write`, `pty:data`) between main and renderer [src/main/ipc/pty.ts:1-39]().
- **Control and Lifecycle**: PTY lifecycle management includes spawn, write, resize, kill commands, and output data dispatchers.
- **Relevant Files**: [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]().

Sources:
[src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]()

---

## Architecture & Communication

### Electron IPC & ContextBridge
Electron follows a three-process model: Main (backend logic), Preload (secure IPC exposure), and Renderer (UI).

- **ContextBridge**: The preload script exposes defined IPC APIs on `window.api` for safe interaction between renderer and main process [src/preload/index.ts:1-156]().
- **IPC Channels**: Used extensively for commands related to repos, worktrees, PTYs, Git/GitHub operations, and settings.
- **Key Files**: API registrations in [src/preload/index.ts:1-156]() and IPC handlers in [src/main/ipc/pty.ts:1-39]().

Sources:
[src/preload/index.ts:1-156](), [src/main/ipc/pty.ts:1-39]()

### Runtime RPC & Automation
Orca exposes an RPC server (`OrcaRuntimeRpcServer`) to enable CLI tools and AI agents to perform programmatic control of worktrees, terminals, and sessions.

- **OrcaRuntimeService**: Core main-process service managing mutable live graphs of worktrees, PTYs, agent activity, and automation [src/main/runtime/orca-runtime.ts:5-11]().
- **AutomationService**: Embedded in `OrcaRuntimeService`, it manages scheduled and triggered headless workspace creation and task orchestration [src/main/runtime/orca-runtime.ts:16-18]().

Sources:
[src/main/runtime/orca-runtime.ts:5-11](), [src/main/runtime/orca-runtime.ts:16-18]()

---

## Code Entity Mapping: Natural Language to Implementation

### Overview Diagram from User Concepts to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Repo["Repo (Repository)"]
    NL_Worktree["Worktree (Git Worktree)"]
    NL_PTY["PTY (Pseudo-Terminal)"]
    NL_Agent["AI Agent / Activity"]
    NL_Automation["Automation (Scheduled Tasks)"]
    NL_Storage["Persistent Storage / State"]
    NL_Relay["Relay (Cloud Service)"]
    NL_NativeChat["Native Chat (AI Conversation UI)"]
    NL_AIVault["AI Vault (Session Scanning)"]
    NL_ReliabilityGate["Reliability Gate (Feature Validation)"]
  end

  subgraph "Code Entity Space"
    CE_RepoData["Repo Type & ProjectHostSetup (src/shared/types.ts)"]
    CE_WorktreeMeta["WorktreeMeta (UI Metadata, src/shared/types.ts)"]
    CE_PTYProvider["LocalPtyProvider / SshPtyProvider (src/main/providers/local-pty-provider.ts)"]
    CE_RuntimeService["OrcaRuntimeService (src/main/runtime/orca-runtime.ts)"]
    CE_AgentStatus["Agent Status Detection (OrcaRuntimeService)"]
    CE_AutomationSvc["AutomationsApi (src/preload/api-types.ts)"]
    CE_Store["Store – persistence to orca-data.json (src/main/persistence.ts)"]
    CE_IPCPreload["Preload Context Bridge (src/preload/index.ts)"]
    CE_RelayService["Relay Service (cloud/apps/relay)"]
    CE_NativeChatApi["NativeChatApi (src/preload/api-types.ts)"]
    CE_AIVaultApi["AiVaultApi (src/preload/api-types.ts)"]
    CE_ReliabilityGatesConfig["reliability-gates.jsonc (config/reliability-gates.jsonc)"]
  end

  NL_Repo --> CE_RepoData
  NL_Worktree --> CE_WorktreeMeta
  NL_PTY --> CE_PTYProvider
  NL_Agent --> CE_AgentStatus
  NL_Automation --> CE_AutomationSvc
  NL_Storage --> CE_Store
  NL_Relay --> CE_RelayService
  NL_NativeChat --> CE_NativeChatApi
  NL_AIVault --> CE_AIVaultApi
  NL_ReliabilityGate --> CE_ReliabilityGatesConfig

  CE_Store --> CE_RepoData
  CE_Store --> CE_WorktreeMeta
  CE_IPCPreload --> CE_PTYProvider
  CE_IPCPreload --> CE_Store
  CE_IPCPreload --> CE_RuntimeService
  CE_IPCPreload --> CE_AutomationSvc
  CE_IPCPreload --> CE_NativeChatApi
  CE_IPCPreload --> CE_AIVaultApi
```
Sources:
[src/shared/types.ts:81-250](), [src/main/persistence.ts:1-8](), [src/main/runtime/orca-runtime.ts:5-18](), [src/preload/index.ts:1-156](), [src/preload/api-types.ts:1-172](), [config/reliability-gates.jsonc:1-106]()

---

## Technical Terms & Abbreviations

| Term | Definition | File Reference |
|---|---|---|
| **ACP Dialect** | Agent Communication Protocol dialect (e.g. opencode, omp, grok, antigravity) defining wire contracts for structured sessions. | [src/renderer/src/i18n/en-runtime-required.json:20-25]() |
| **Agent Hook** | A mechanism for AI agents to interact with the Orca environment, often through terminal output or specific hooks. | [src/preload/api-types.ts:10]() |
| **Agent Status** | Tracks AI agent activity in terminal sessions by detecting specific terminal titles and OSC data. | [src/main/runtime/orca-runtime.ts:35]() |
| **AI Vault** | A subsystem for scanning and parsing agent session data across various AI products, extracting information for activity surfaces. | [src/preload/api-types.ts:20](), [src/renderer/src/i18n/en-runtime-required.json:27-56]() |
| **Automation** | Headless workflow and task orchestration system for scheduled or triggered automations. | [src/preload/api-types.ts:22](), [src/preload/index.ts:82]() |
| **Base Ref** | Default branch name (e.g., `main`) from which new worktrees branch. | [src/shared/types.ts:104-112]() |
| **Cell/Director (Relay)**| Roles within the cloud relay service. A "director" manages connections and routes traffic to "cells" which handle the actual data splicing. | [cloud/apps/relay/src/assignment-store.ts]() |
| **Context Bridge** | Electron pattern exposing secure IPC APIs from main/preload to renderer (`window.api`). | [src/preload/index.ts:1-2](), [src/preload/api-types.ts:73-75]() |
| **Orcad Daemon** | Out-of-process helper service used for PTY, FS, and Git operations, for remote or headless usage. | [config/scripts/orcad-distribution/server-bundle/orcad-entry-build.mjs]() |
| **Execution Host** | Abstracts runtime environment where worktrees execute: local, SSH, WSL, or remote runtime. | [src/shared/types.ts:110-130]() |
| **Hydration** | Process of loading persisted state from disk into memory, syncing worktrees and sessions. | [src/renderer/src/store/slices/worktrees.ts:77-78]() |
| **Native Chat** | An overlay rendering AI agent conversations as structured messages directly within terminal tabs. | [src/preload/api-types.ts:41](), [src/renderer/src/i18n/en-runtime-required.json:71-88]() |
| **PTY Provider** | Interface for spawning/managing PTYs; supports local, SSH, and daemon backends. | [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:47-53]() |
| **Ratchet** | Automated quality, test, or lint gate that enforces tightening standards (e.g., test anti-patterns or code quality ratchets). | [AGENTS.md:5]() |
| **Reliability Gate** | A configuration entry defining criteria and evidence for promoting features, ensuring stability and performance. | [config/reliability-gates.jsonc:1-106]() |
| **Relay** | A cloud service that splices mobile and desktop WebSocket sessions, enabling remote access and functionality. | [cloud/apps/relay/src/assignment-store.ts]() |
| **Runtime RPC** | RPC interface enabling CLI & AI agents to interact with Orca programmatically. | [src/main/runtime/orca-runtime.ts:3-11]() |
| **Shell-Ready Barrier** | A mechanism to ensure a shell is fully initialized and ready to accept commands before further interaction. | [src/main/ipc/pty.ts:1]() |
| **Worktree Lineage** | Parent-child relationships among worktrees for nested workspace organization. | [src/renderer/src/store/slices/worktrees.ts:10-12]() |
| **WSL Host** | Windows Subsystem for Linux integration providing guest agent hook relays, distro discovery, and storage dispositions. | [src/renderer/src/i18n/en-runtime-required.json:37-54]() |

Sources:
[src/shared/types.ts:81-250](), [src/main/persistence.ts:1-8](), [src/main/ipc/pty.ts:1-39](), [src/main/runtime/orca-runtime.ts:3-53](), [src/preload/index.ts:1-156](), [src/preload/api-types.ts:1-41](), [src/renderer/src/i18n/en-runtime-required.json:20-88](), [config/reliability-gates.jsonc:1-106](), [cloud/apps/relay/src/assignment-store.ts](), [AGENTS.md:5]()

---

## System Data Flow

### Terminal Data Flow & Agent Status Detection

```mermaid
sequenceDiagram
  participant UI as "Renderer: xterm.js (TerminalPane.tsx)"
  participant Preload as "Preload: window.api.pty"
  participant Main as "Main process: IPC ipcMain (pty:write, pty:data)"
  participant Runtime as "OrcaRuntimeService"
  participant PTY as "LocalPtyProvider (node-pty)"

  UI->>Preload: pty.write(ptyId, user_input)
  Preload->>Main: ipcRenderer.send('pty:write', user_input)
  Main->>PTY: LocalPtyProvider.write(user_input)
  PTY-->>Main: onData(output_data)
  Main->>Runtime: notifyOutput(ptyId, output_data)
  Runtime->>Runtime: detectAgentStatusFromTitle(output_data)
  Runtime-->>Main: emit('pty:data', output_data)
  Main-->>Preload: webContents.send('pty:data', output_data)
  Preload-->>UI: terminal.write(output_data)
```

- `OrcaRuntimeService` analyzes terminal output streams to detect agent status by looking for known terminal title patterns and OSC sequences.
- Supports local and remote PTYs through provider abstractions.

Sources:
[src/renderer/src/components/terminal-pane/TerminalPane.tsx:7](), [src/preload/index.ts:116](), [src/main/ipc/pty.ts:37](), [src/main/runtime/orca-runtime.ts:35]()

---

## Specialized Components

### Agent Activity Tracking & Vault
- Detects AI agent status from terminal title changes and OSC data, tracking states like working, idle, or stale [src/main/runtime/orca-runtime.ts:35]().
- **AI Vault**: Scans and parses agent session history across providers, extracting transcripts and metadata for activity dashboards [src/renderer/src/i18n/en-runtime-required.json:27-56]().

Sources:
[src/main/runtime/orca-runtime.ts:35](), [src/renderer/src/i18n/en-runtime-required.json:27-56]()

### Automation Service & Orchestration
- Provides headless orchestration for scheduled and trigger-based automation tasks within workspaces [src/main/runtime/orca-runtime.ts:16-18]().
- Manages dispatching multi-agent directed acyclic graphs (DAGs) of tasks.

Sources:
[src/main/runtime/orca-runtime.ts:16-18]()
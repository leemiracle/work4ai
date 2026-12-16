<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [e2e/package.json](e2e/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)

</details>



Open Design (OD) is a local-first design product powered by a Node.js daemon and a modular web frontend [package.json:2-11](). It detects installed code-agent CLIs, runs design skills and design systems, and streams generated artifacts into a sandboxed live preview. This page provides a high-level overview of deployment topologies, component architecture, generation flow, and the security model.

For deep technical dives into specific subsystems, refer to the child pages linked throughout and at the bottom of this document.

---

## 1. Deployment Topologies

The system supports three distinct deployment models to balance user-machine autonomy with cloud collaboration. All models share the same React frontend codebase.

### Topology A: Fully Local (Default)
The primary execution environment where both the frontend and the daemon run on the host machine.
*   **Frontend:** React Single Page Application served locally [apps/web/package.json:24-25]().
*   **Daemon:** Node.js Express server listening on `localhost:7456` [apps/daemon/src/server.ts:12-12]().
*   **Agent Execution:** The daemon spawns CLI agents (e.g., `claude`, `codex`, `opencode`) as local child processes via `spawn` [apps/daemon/src/server.ts:15-15]().
*   **Storage:** Direct filesystem access within the `.od/` runtime directory and SQLite database [apps/daemon/src/daemon-paths.ts:84-86]().

### Topology B: Vercel + Local Daemon
A hybrid model combining a hosted web UI with a locally running daemon for filesystem and CLI access.
*   **Frontend:** Deployed to a remote host (e.g., Vercel).
*   **Daemon:** Local machine, exposed securely via tunnel.
*   **Connectivity:** The browser client communicates with the local daemon via a configured daemon URL resolved through `resolveDaemonUrl` [apps/daemon/src/cli.ts:18-18]().

### Topology C: Vercel Direct (BYOK)
A lightweight browser-only mode for quick evaluations without a local daemon or CLI tools.
*   **Frontend:** Cloud-deployed React application.
*   **Agent Execution:** Direct API calls from the browser client using user-provided model keys [apps/web/src/App.tsx:106-110]().
*   **Storage:** Browser storage (`localStorage` / IndexedDB). Local filesystem interactions are disabled.

Sources: [apps/daemon/src/server.ts:12-15](), [apps/daemon/src/cli.ts:18-18](), [apps/daemon/src/daemon-paths.ts:84-86](), [apps/web/src/App.tsx:106-110](), [apps/web/package.json:24-25]()

---

## 2. Component Diagram

The following diagrams bridge natural language concepts to concrete code entities across the monorepo, mapping logical subsystems to their implementing files and functions.

### Logical System Component Map
```mermaid
graph TD
    subgraph "Frontend [apps/web/src/]"
        A["App.tsx"] --> B["ProjectView.tsx"]
        B --> C["ChatPane.tsx"]
        B --> D["FileWorkspace.tsx"]
        C --> CP["ChatComposer.tsx"]
    end

    subgraph "Daemon [apps/daemon/src/]"
        F["server.ts"] --> G["db.ts"]
        F --> H["agents.ts"]
        F --> I["plugins/index.ts"]
        F --> J["live-artifacts/"]
        F --> K["mcp.ts"]
    end

    subgraph "External"
        L["CLI Agents"]
        M["Filesystem .od/"]
    end

    F <== "HTTP/SSE" ==> B
    H -- "spawn()" --> L
    F -- "fs.writeFile" --> M
```
Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/plugins/index.ts:1-112](), [apps/web/src/App.tsx:1-56]()

### Entity Mapping: Request to Execution Turn
```mermaid
sequenceDiagram
    participant UI as "App.tsx"
    participant Srv as "server.ts"
    participant Agt as "agents.ts"
    participant Lnt as "lint-artifact.ts"

    UI->>Srv: "POST /api/chat"
    Srv->>Agt: "detectAgents()"
    Agt->>Srv: "resolveAgentLaunch()"
    Srv->>Lnt: "lintArtifact()"
    Srv-->>UI: "ReadableStream (SSE)"
```
Sources: [apps/daemon/src/server.ts:12-71](), [apps/web/src/App.tsx:1-102]()

---

## 3. Data Flow: Generation Turn

A generation turn coordinates user prompts, prompt composition layers, agent subprocess execution, and live streaming updates:
1.  **Prompt Submission:** The user sends a prompt through `ChatComposer.tsx`, which hits `POST /api/chat` in `apps/daemon/src/server.ts` [apps/daemon/src/server.ts:12-71]().
2.  **Prompt Assembly:** The system stacks the active `DESIGN.md`, skill contexts, and prompt guidelines via `composeSystemPrompt` [apps/daemon/src/server.ts:63-71]().
3.  **Agent Execution:** The daemon delegates execution to the selected CLI runner via the agent adapter layer [apps/daemon/src/server.ts:15-15]().
4.  **Event Streaming:** Line-delimited outputs from the agent are parsed into structured SSE events and pushed to the client [apps/daemon/src/server.ts:143-158]().
5.  **Persistence:** State changes, run logs, and written files are recorded in SQLite (`db.ts`) and the `.od/` directory [apps/daemon/src/server.ts:168-174]().

For details, see [Prompt Composition Pipeline](#2.3) and [Persistence & Run Lifecycle](#2.4).

Sources: [apps/daemon/src/server.ts:12-174](), [apps/web/src/App.tsx:1-60]()

---

## 4. Security Model

Open Design maintains a strict security boundary to protect local developer resources:
*   **Local-First Boundary:** All project files and conversation histories remain contained within the user-controlled storage path managed by `resolveDataDir` [apps/daemon/src/daemon-paths.ts:85-85]().
*   **Privileged Daemon:** Filesystem writes and agent subprocess spawning are restricted exclusively to the local daemon [apps/daemon/src/server.ts:12-19]().
*   **Origin Validation & Tokens:** API routes enforce origin verification and token authorization headers to guard against unauthorized local cross-site calls [apps/daemon/src/server.ts:12-71]().
*   **MCP Isolation:** The Model Context Protocol (MCP) server exposes controlled read/write capabilities for external agents through authenticated request adapters [apps/daemon/src/cli.ts:6-6]().

Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/cli.ts:6-6](), [apps/daemon/src/daemon-paths.ts:85-85]()

---

## 5. Subsystem Overview & Child Pages

The platform is organized into distinct functional subsystems. Consult the respective child pages for comprehensive documentation:

| Subsystem | Key Code Paths | Description |
| :--- | :--- | :--- |
| **Local Daemon** | `apps/daemon/src/server.ts`, `apps/daemon/src/cli.ts` | Express API, routing, sidecar integration, and origin validation [apps/daemon/src/server.ts:12-71](). |
| **Frontend Application** | `apps/web/src/App.tsx`, `apps/web/src/components/` | React SPA, component tree, and SSE provider bindings [apps/web/src/App.tsx:1-110](). |
| **Prompt Pipeline** | `apps/daemon/src/prompts/`, `packages/contracts/` | Layered prompt composition, question forms, and design frameworks [apps/daemon/src/server.ts:63-71](). |
| **Persistence & Lifecycle** | `apps/daemon/src/db.ts`, `.od/` layout | SQLite schema, conversation records, run logs, and retry policies [apps/daemon/tests/chat-route.test.ts:124-135](). |
| **Memory & Routines** | `apps/daemon/src/memory.ts`, `RoutinesSection` | Auto-memory extraction, automated scheduling, and task management [apps/daemon/tests/chat-route.test.ts:182-187](). |
| **Manual Edit Mode** | `apps/web/src/edit-mode/` | DOM path mapping, source patching, and multi-region code editing. |
| **Team Workspace** | `apps/daemon/src/collab/`, `MessageCenter` | Workspace scopes, multi-hop push sync, and project mirroring. |
| **AMR Cloud Runtime** | `apps/web/src/runtime/`, billing modules | Cloud session state, wallet balance gating, and model options. |

### Child Pages
*   **[Local Daemon](#2.1)** — Express API, routing, subcommands, and authentication.
*   **[Frontend Application](#2.2)** — React SPA bootstrap, routing, and component hierarchy.
*   **[Prompt Composition Pipeline](#2.3)** — System prompt layers, design frameworks, and strategy recipes.
*   **[Persistence & Run Lifecycle](#2.4)** — SQLite schema, run states, failure handling, and transcript export.
*   **[Memory, Routines & Automation](#2.5)** — Auto-memory storage, routines scheduler, and tasks system.
*   **[Manual Edit Mode](#2.6)** — DOM path annotation, source patching, and edit surfaces.
*   **[Team Workspace & Collaboration](#2.7)** — Workspace scopes, presence, billing, and sync.
*   **[AMR Cloud Runtime & Billing](#2.8)** — Cloud session states, wallet snapshots, and tier gating.

Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/cli.ts:6-18](), [apps/web/src/App.tsx:1-110](), [apps/daemon/tests/chat-route.test.ts:124-187]()

---


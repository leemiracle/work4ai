<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 16 Glossary · fetched 2026-11-19 -->

# Glossary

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
- [apps/web/src/components/ChatPane.tsx](apps/web/src/components/ChatPane.tsx)
- [apps/web/src/components/ProjectView.tsx](apps/web/src/components/ProjectView.tsx)
- [apps/web/src/state/load-conversation-transcript.ts](apps/web/src/state/load-conversation-transcript.ts)
- [apps/web/tests/components/ChatPane.streaming.test.tsx](apps/web/tests/components/ChatPane.streaming.test.tsx)
- [apps/web/tests/components/ProjectView.api-empty-response.test.tsx](apps/web/tests/components/ProjectView.api-empty-response.test.tsx)
- [apps/web/tests/components/ProjectView.deleteConversation.test.tsx](apps/web/tests/components/ProjectView.deleteConversation.test.tsx)
- [apps/web/tests/components/ProjectView.pendingPrompt.test.tsx](apps/web/tests/components/ProjectView.pendingPrompt.test.tsx)
- [apps/web/tests/components/ProjectView.run-cleanup.test.tsx](apps/web/tests/components/ProjectView.run-cleanup.test.tsx)
- [apps/web/tests/components/ProjectView.run-isolation.test.tsx](apps/web/tests/components/ProjectView.run-isolation.test.tsx)
- [apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx](apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx)
- [apps/web/tests/state/load-conversation-transcript.test.ts](apps/web/tests/state/load-conversation-transcript.test.ts)
- [e2e/package.json](e2e/package.json)
- [e2e/tests/packaged-smoke-workflow.test.ts](e2e/tests/packaged-smoke-workflow.test.ts)
- [e2e/tests/scripts/resolve-patch-cut.test.ts](e2e/tests/scripts/resolve-patch-cut.test.ts)
- [e2e/tests/scripts/scopes.test.ts](e2e/tests/scripts/scopes.test.ts)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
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





## Purpose and Scope

This wiki page serves as the definitive technical reference for codebase-specific terminology, domain concepts, protocol jargon, and architectural abbreviations used across the Open Design (OD) monorepo. It bridges high-level product terminology and natural language specifications to exact code symbols, classes, database tables, and route handlers.

---

## Core Jargon, Concepts, and Code Pointers

### 1. OD (Open Design)
The root monorepo identifier and overarching brand for the local-first native design and agent studio ecosystem, structured into `apps/`, `packages/`, `tools/`, and `plugins/` workspaces.

- **Code Entities:** Root workspace configuration `pnpm-workspace.yaml` [pnpm-lock.yaml:1-6](), core contracts package `@open-design/contracts` [package.json:31]().
- **Sources:** [pnpm-lock.yaml:1-6](), [package.json:31]()

### 2. Daemon
The local Node.js/Express backend server that manages project files, executes agent CLI runtimes, coordinates SQLite persistence, and serves the web frontend via static resource routing and Server-Sent Events (SSE) [apps/daemon/src/server.ts:13-14]().

- **Code Entities:** `startServer` in `apps/daemon/src/server.ts` [apps/daemon/src/server.ts:13-14](), daemon path resolvers in `apps/daemon/src/daemon-paths.js` [apps/daemon/src/server.ts:83-87]().
- **Sources:** [apps/daemon/src/server.ts:13-14](), [apps/daemon/src/server.ts:83-87]()

### 3. AMR / Vela
**Open Design AMR** (Agent Model Runtime), internally codenamed **Vela**, is the official zero-config cloud model service and ACP stdio agent bundled with installers to eliminate API-key setup friction.

- **Code Entities:** `AmrWalletSnapshot` [apps/web/src/components/ProjectView.tsx:89](), `fetchVelaLoginStatus` [apps/web/src/components/ChatPane.tsx:163-165](), `vela-cli` optional dependency [tools/pack/package.json:28]().
- **Sources:** [apps/web/src/components/ProjectView.tsx:89](), [apps/web/src/components/ChatPane.tsx:163-165](), [tools/pack/package.json:28]()

### 4. BYOK (Bring Your Own Key)
The configuration mode allowing users to input raw API credentials for OpenAI-compatible providers, local models, or third-party gateways directly into the application state.

- **Code Entities:** `ByokChatProviderConfig` [packages/contracts/src/api/chat.ts:93-107](), `byokPreflightBlockReason` [apps/web/src/components/ProjectView.tsx:131]().
- **Sources:** [packages/contracts/src/api/chat.ts:93-107](), [apps/web/src/components/ProjectView.tsx:131]()

### 5. ACP (Agent Control Protocol)
A structured JSON-RPC over stdio protocol used to communicate bi-directionally with advanced coding agents (such as Trae CLI and Vela) inside Open Design.

- **Code Entities:** `@modelcontextprotocol/sdk` dependency [apps/daemon/package.json:39](), `resolveAcpStageTimeoutMs` [apps/daemon/src/server.ts:153]().
- **Sources:** [apps/daemon/package.json:39](), [apps/daemon/src/server.ts:153]()

### 6. DSH (DeepSeek Harness)
The official DeepSeek agent execution harness (`dsh`) integrated as a native daemon runtime supporting structured thinking, tool calls, cancellation, and session resume.

- **Code Entities:** `dsh-bootstrap-publish.yml` workflow [e2e/tests/packaged-smoke-workflow.test.ts:114]().
- **Sources:** [e2e/tests/packaged-smoke-workflow.test.ts:114]()

### 7. Plugin Atoms
Granular, reusable workflow building blocks and execution units (such as `patch-edit`, `token-map`, `build-test`, `auto-surfaces`) that plugins compose to modify project assets.

- **Code Entities:** `PLUGIN_SHARE_ACTION_PLUGIN_IDS` [apps/daemon/src/server.ts:31]().
- **Sources:** [apps/daemon/src/server.ts:31]()

### 8. Snapshots (`AppliedPluginSnapshot`)
Immutable, versioned records capturing the exact state of plugin configurations, manifest parameters, and resolved resources used during a generation run.

- **Code Entities:** `AppliedPluginSnapshot` type [packages/contracts/src/api/chat.ts:14](), `isLegacyHydratedRunWithoutAppliedSnapshot` [apps/daemon/src/runtimes/runs.ts:81]().
- **Sources:** [packages/contracts/src/api/chat.ts:14](), [apps/daemon/src/runtimes/runs.ts:81]()

### 9. `DESIGN.md` & `tokens.css`
The brand contract system. `DESIGN.md` follows a strict 9-section markdown format defining identity and rules, while `tokens.css` exposes structured CSS custom properties for color, typography, and spacing.

- **Code Entities:** `checkDesignSystemManifests` [scripts/guard.ts:8](), `checkDesignSystemTokenFixtureSync` [scripts/guard.ts:20]().
- **Sources:** [scripts/guard.ts:8](), [scripts/guard.ts:20]()

### 10. Srcdoc Bridges & Deck Bridge
Security-isolated rendering mechanisms for code artifacts. **Srcdoc bridges** inject HTML/JS strings directly into sandboxed iframes, while the **Deck bridge** coordinates multi-slide deck navigation, presenter view speaker notes, and thumbnail rails.

- **Code Entities:** `resolveOdNextDeckFrameworkMode` [apps/daemon/src/server.ts:33](), `DesktopRenderSlidesInput` [apps/daemon/src/server.ts:10]().
- **Sources:** [apps/daemon/src/server.ts:10](), [apps/daemon/src/server.ts:33]()

### 11. Critique Theater (Design Jury)
An automated multi-panelist review loop (comprising personas like Designer, Critic, Brand, and A11y) that evaluates generated artifacts against strict quality thresholds.

- **Code Entities:** Not directly visible in provided files, but conceptually related to agent evaluation.
- **Sources:** No direct code pointers in provided files.

### 12. Live Artifacts & Connectors
Data-backed dynamic widgets refreshed via background services, powered by external integrations (such as GitHub, Notion, Linear, and Gmail) connected through secure OAuth policies.

- **Code Entities:** `fetchLiveArtifacts` [apps/web/src/components/ProjectView.tsx:56](), `fetchConnectorStatuses` [apps/web/src/components/ProjectView.tsx:55]().
- **Sources:** [apps/web/src/components/ProjectView.tsx:55](), [apps/web/src/components/ProjectView.tsx:56]()

### 13. Orbit
A scheduled daily activity digest service that aggregates connector events across workspace sources into structured summary reports.

- **Code Entities:** Not directly visible in provided files, but conceptually related to scheduled tasks.
- **Sources:** No direct code pointers in provided files.

### 14. Routines & Memory
Automated background task schedulers and persistent auto-memory extraction stores that build contextual understanding across turns.

- **Code Entities:** Not directly visible in provided files, but conceptually related to agent capabilities.
- **Sources:** No direct code pointers in provided files.

### 15. Workspace Scope & Run Lifecycle States
The multi-tenant context (`personal` vs. `team` workspaces via `WorkspaceCollabContext`) paired with execution state machine statuses (`queued`, `running`, `succeeded`, `incomplete`, `failed`, `canceled`).

- **Code Entities:** `WorkspaceCollabContext` [apps/daemon/src/server.ts:49](), `ProjectWorkspaceScope` [apps/web/src/components/ProjectView.tsx:94](), `TERMINAL_RUN_STATUSES` [apps/daemon/src/runtimes/runs.ts:49](), `RunTerminalLifecycleStatus` [packages/contracts/src/api/chat.ts:56-79]().
- **Sources:** [apps/daemon/src/server.ts:49](), [apps/web/src/components/ProjectView.tsx:94](), [apps/daemon/src/runtimes/runs.ts:49](), [packages/contracts/src/api/chat.ts:56-79]()

### 16. Sidecar & Terminal Shell Carrier
Packaging abstractions: **Sidecars** orchestrate auxiliary background processes in desktop builds (`apps/packaged/`), while **Terminal shell carriers** (`shells/terminal/`) provide POSIX sh and PowerShell bootstrap scripts for CLI execution without requiring global pnpm installations.

- **Code Entities:** `@open-design/sidecar` [apps/daemon/package.json:48](), `@open-design/sidecar-proto` [apps/daemon/package.json:49](), `shells/terminal/runtime/fixture-lifecycle.mjs` [scripts/guard.ts:144]().
- **Sources:** [apps/daemon/package.json:48](), [apps/daemon/package.json:49](), [scripts/guard.ts:144]()

### 17. Scopes / Convergence CI Terms & Feishu Release Cards
CI gate definitions (`.github/workflows/`) that validate scoped package changes and convergence checks, paired with automated Feishu progressive release card reporting (`tools/release`).

- **Code Entities:** `scopes.py` [e2e/tests/packaged-smoke-workflow.test.ts:105](), `convergence.py` [e2e/tests/packaged-smoke-workflow.test.ts:71](), `feishuCardScriptPath` [e2e/tests/packaged-smoke-workflow.test.ts:112](), `ci.yml` workflow [e2e/tests/packaged-smoke-workflow.test.ts:28]().
- **Sources:** [e2e/tests/packaged-smoke-workflow.test.ts:28](), [e2e/tests/packaged-smoke-workflow.test.ts:71](), [e2e/tests/packaged-smoke-workflow.test.ts:105](), [e2e/tests/packaged-smoke-workflow.test.ts:112]()

---

## Bridging Natural Language Space to Code Entity Space

### Diagram 1: Natural Language Concept to Daemon & Plugin Subsystems
This diagram maps high-level user terms (Natural Language Space) directly to their implementing classes, database tables, and route modules within the codebase (Code Entity Space).

Title: "Natural Language Concept to Code Entity Mapping"
```mermaid
graph TD
    NL_Agent["Natural Language: External Coding Agent"] -->|Delegates to| CE_Registry["apps/daemon/src/runtimes/registry.ts"]
    NL_Plugin["Natural Language: Skill / Plugin"] -->|Parsed via SKILL.md| CE_Manifest["packages/plugin-runtime/adapters/agent-skill.ts"]
    NL_Snapshot["Natural Language: Locked Version Snapshot"] -->|Stored exclusively by| CE_Snapshot["apps/daemon/src/plugins/snapshots.ts"]
    NL_DesignSystem["Natural Language: DESIGN.md Brand System"] -->|Injected via prompt stack| CE_Prompt["apps/daemon/src/prompts/system.ts"]
    NL_Workspace["Natural Language: Team Workspace Scope"] -->|Bound via contracts| CE_Contracts["packages/contracts/src/api/workspaces.js"]

    CE_Registry --> CE_Server["apps/daemon/src/server.ts"]
    CE_Manifest --> CE_Server
    CE_Snapshot --> CE_Server
    CE_Prompt --> CE_Server
    CE_Contracts --> CE_Server
```
**Sources:** [apps/daemon/src/server.ts:63-87](), [apps/daemon/src/runtimes/registry.ts:1-32](), [packages/plugin-runtime/src/adapters/agent-skill.ts:1-30](), [packages/contracts/src/api/workspaces.js:1-5](), [apps/daemon/src/server.ts:47-50]()

---

### Diagram 2: Run Lifecycle & State Transitions
This diagram maps user-facing execution phases to the underlying state machine handlers, analytics recorders, and database persistence functions.

Title: "Run Lifecycle & State Machine Code Entities"
```mermaid
graph TD
    Start["User Triggers Prompt Submission"] -->|POST /api/chat| Server["apps/daemon/src/server.ts"]
    Server -->|Initialize Run| PinAssistantMsg["apps/daemon/src/runtimes/chat-run-messages.ts (pinAssistantMessageOnRunCreate)"]
    PinAssistantMsg -->|Spawn CLI Process| ChatRunLifecycle["apps/daemon/src/runtimes/chat-run-lifecycle.ts"]
    ChatRunLifecycle -->|Emit SSE Stream Events| EventBuffer["apps/daemon/src/server.ts (applyClaudeStreamJsonRunBookkeeping)"]
    EventBuffer -->|Classify Close Status| ClassifyStatus["apps/daemon/src/runtimes/chat-run-lifecycle.ts (classifyChatRunCloseStatus)"]
    
    ClassifyStatus -->|Succeeded| StateSucceeded["RunTerminalLifecycleStatus: succeeded"]
    ClassifyStatus -->|Unfinished Work| StateIncomplete["RunTerminalLifecycleStatus: incomplete"]
    ClassifyStatus -->|Error / Timeout| StateFailed["apps/daemon/src/runtimes/chat-run-messages.ts (persistRunFailureClassification)"]

    StateSucceeded --> DB["apps/daemon/src/db.ts (upsertMessage)"]
    StateIncomplete --> DB
    StateFailed --> DB
```
**Sources:** [apps/daemon/src/server.ts:148-174](), [apps/daemon/src/runtimes/chat-run-lifecycle.ts:149-158](), [apps/daemon/src/runtimes/chat-run-messages.ts:174](), [apps/daemon/src/db.ts:36-36]()

---

## Comprehensive Terminology Summary Table

| Term / Jargon | Core Definition | Primary Code Pointer |
| :--- | :--- | :--- |
| **OD** | Open Design monorepo ecosystem | `pnpm-workspace.yaml` |
| **Daemon** | Local Express and SSE backend server | [apps/daemon/src/server.ts:13-14]() |
| **AMR / Vela** | Official cloud AI service and ACP stdio agent | [apps/web/src/components/ChatPane.tsx:163-165]() |
| **BYOK** | Bring Your Own Key provider auth configuration | [packages/contracts/src/api/chat.ts:93-107]() |
| **ACP** | Agent Control Protocol JSON-RPC over stdio | [apps/daemon/package.json:39]() |
| **DSH** | DeepSeek Harness agent runtime | [e2e/tests/packaged-smoke-workflow.test.ts:114]() |
| **Plugin Atoms** | Reusable modular task units (patch-edit, token-map) | [apps/daemon/src/server.ts:31]() |
| **Snapshot** | Immutable applied plugin version state | [packages/contracts/src/api/chat.ts:14]() |
| **DESIGN.md** | 9-section markdown brand contract schema | [scripts/guard.ts:8]() |
| **Srcdoc Bridge** | Sandboxed iframe HTML execution channel | [apps/daemon/src/server.ts:10]() |
| **Critique Theater**| Multi-panelist automated design jury loop | (No direct code pointer in provided files) |
| **Live Artifacts** | Data-backed dynamic UI widgets | [apps/web/src/components/ProjectView.tsx:56]() |
| **Orbit** | Daily scheduled connector activity digests | (No direct code pointer in provided files) |
| **Routines** | Automated trigger-based workflow scheduler | (No direct code pointer in provided files) |
| **Workspace Scope**| Multi-tenant partition (`personal` vs. `team`) | [apps/daemon/src/server.ts:49]() |
| **Run Lifecycle** | Execution state machine (`queued`, `running`, etc.) | [apps/daemon/src/runtimes/runs.ts:49]() |
| **Sidecar** | Desktop/packaged helper process architecture | [apps/daemon/package.json:48]() |
| **Terminal Carrier**| Pinned POSIX/PowerShell bootstrap shims | [scripts/guard.ts:144]() |

**Sources:** [apps/daemon/src/server.ts:13-14](), [apps/daemon/package.json:39](), [e2e/tests/packaged-smoke-workflow.test.ts:114](), [apps/daemon/src/server.ts:31](), [packages/contracts/src/api/chat.ts:14](), [scripts/guard.ts:8](), [apps/daemon/src/server.ts:10](), [apps/web/src/components/ProjectView.tsx:56](), [apps/daemon/src/server.ts:49](), [apps/daemon/src/runtimes/runs.ts:49](), [apps/daemon/package.json:48](), [scripts/guard.ts:144]()
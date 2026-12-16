<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 8 Advanced Features · fetched 2026-11-18 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developers/development/npm.md](docs/developers/development/npm.md)
- [docs/developers/tools/_meta.ts](docs/developers/tools/_meta.ts)
- [docs/developers/tools/introduction.md](docs/developers/tools/introduction.md)
- [docs/developers/tools/monitor.md](docs/developers/tools/monitor.md)
- [docs/users/features/_meta.ts](docs/users/features/_meta.ts)
- [docs/users/features/arena.md](docs/users/features/arena.md)
- [docs/users/features/commands.md](docs/users/features/commands.md)
- [packages/core/src/core/monitor-startup-errors.test.ts](packages/core/src/core/monitor-startup-errors.test.ts)
- [packages/core/src/tools/monitor.runtime.test.ts](packages/core/src/tools/monitor.runtime.test.ts)

</details>



## Purpose and Scope

This document covers advanced features of Qwen Code that extend beyond basic interactive usage. These features enable automation, monitoring, extensibility, and specialized workflows.

Topics covered:
- **Non-Interactive and Scripting Mode**: Running Qwen Code in headless environments (CI/CD, scripts).
- **Telemetry and Observability**: OpenTelemetry integration, event logging, and metrics.
- **Subagent System**: Delegating tasks to specialized agents.
- **Insight Generation**: Generating qualitative and quantitative reports from chat history.
- **Plan Mode and Task Management**: Structured execution via step-by-step approval and Goal tracking.
- **Memory and Skills System**: Hierarchical memory and reusable skill definitions.
- **Hooks System**: Lifecycle event triggers for custom automation.
- **Channels and Messaging Platforms**: Integrating with Telegram, WeChat, DingTalk, and other platforms.
- **Scheduled Tasks (Cron Tools)**: Managing recurring agent tasks.
- **Agent Arena**: Multi-model competition and result comparison in worktrees.
- **Checkpointing**: Project state snapshots and restoration using shadow Git repos.
- **Code Review Skill**: Parallel multi-dimensional review pipelines.
- **Qwen Serve (Daemon Mode)**: HTTP+SSE server mode for shared external tool integration.
- **Worktree Integration**: Isolated execution environments using Git worktrees.
- **LSP Support**: Experimental Language Server Protocol integration for better code intelligence.
- **Desktop Application (OpenWork)**: The multi-session desktop workspace.
- **CUA Driver (Computer-Use Agent)**: Driving native applications.
- **Mobile MCP and Mobile Shell**: Controlling iOS and Android devices.
- **External Context Integration**: Long-term memory and search via Mem0 and custom HTTP providers.
- **Managed Agent Server (Hosted Mode)**: Spring Boot Java control plane for managed/hosted agents.
- **Qwen Live (Voice Control Plane)**: Realtime voice daemon and host app.
- **Node REPL and Browser Use**: Standalone MCP server exposing a session-persistent Node.js kernel and browser automation.
- **Workflow Orchestration**: Workflow tool and runtime schema/orchestrator.
- **Mods (Sandboxed Plugins)**: Sandboxed plugin runtime and guest APIs.
- **Repository Integrations Toolkit**: Generated-ui and test-failure-explorer modules.

This page provides a high-level overview with links to detailed child pages for each feature.

---

## Non-Interactive and Scripting Mode

Qwen Code supports running in headless (non-interactive) mode for scripting, automation, and CI/CD pipelines, allowing single-shot prompt processing without a UI prompt.

- **Entry Point**: The CLI function `runNonInteractive` [packages/cli/src/config/config.ts:226-228]() handles single prompts via the `--prompt` flag.
- **Tool Execution**: The `NonInteractiveToolExecutor` drives tool execution without user intervention.
- **Dual Output (Sidecar) Mode**: Supports `--json-fd` and `--json-file` flags to produce a structured JSON event stream for external automation.
- **Output Formats**: Supports plain text, JSON, and `stream-json` via `JsonFormatter` [packages/core/src/output/json-formatter.ts:1-1]().

For details, see [Non-Interactive and Scripting Mode](#8.1).

Sources: [packages/core/src/core/nonInteractiveToolExecutor.ts:1-1](), [packages/core/src/output/json-formatter.ts:1-1](), [packages/cli/src/config/config.ts:226-228]()

---

## Telemetry and Observability

Qwen Code integrates advanced telemetry for insights and metrics collection.

- **TelemetryEvent**: A comprehensive union type captures agent lifecycle, tool usage, and user commands [packages/core/src/index.ts:173-190]().
- **Loggers**: Defined in `logger.ts` [packages/core/src/core/logger.ts:1-1](), capture structured event logs.
- **Metrics**: OpenTelemetry metric counters and histograms are managed via the telemetry subsystem, supporting exporters like GCP and Jaeger.
- **Telemetry Targets**: Supports `GCP`, `LOCAL`, and `QWEN` targets.

For details, see [Telemetry and Observability](#8.2).

Sources: [packages/core/src/index.ts:173-190](), [packages/core/src/core/logger.ts:1-1]()

---

## Subagent System

Subagents enable Qwen Code to delegate tasks to specialized AI agents running independently or concurrently.

- **Core Manager**: The agent can spawn sub-agents via the `AgentTool` [packages/core/src/index.ts:183-183]().
- **Fork Subagent**: Supports implicit forking using `FORK_SUBAGENT_TYPE` [packages/core/src/index.ts:184-184](), which inherits parent context.
- **UI**: Subagent execution events are surfaced through the ACP session [packages/cli/src/acp-integration/acpAgent.ts:76-76]().

For details, see [Subagent System](#8.3).

Sources: [packages/core/src/index.ts:183-184](), [packages/cli/src/acp-integration/acpAgent.ts:76-76]()

---

## Insight Generation

The `/insight` slash command triggers the `StaticInsightGenerator` pipeline to analyze session logs and generate reports.

- **Pipeline**: Includes `DataProcessor` for scanning chat files, generating metrics, and facets via LLM.
- **Output**: Produces a self-contained HTML report containing quantitative and qualitative insights.

For details, see [Insight Generation](#8.4).

Sources: [packages/core/src/core/insightProtocol.ts:87-87]()

---

## Plan Mode and Task Management

Plan Mode enables execution with explicit user approval for each planned step.

- **Approval Mode**: Controlled by `ApprovalMode.PLAN` [packages/core/src/index.ts:59-59]().
- **Workflow**: The agent generates a structured plan using `EnterPlanModeTool` [packages/core/src/index.ts:161-164]().
- **Goals**: The system uses `GoalSnapshotV2` [packages/cli/src/acp-integration/acpAgent.ts:102-102]() to track autonomous task completion and stop-conditions.

For details, see [Plan Mode and Task Management](#8.5).

Sources: [packages/core/src/index.ts:161-164](), [packages/cli/src/acp-integration/acpAgent.ts:102-102]()

---

## Memory and Skills System

Qwen Code uses a hierarchical memory system complemented by a skills framework.

- **Memory**: Supports hierarchical memory discovery [packages/core/src/index.ts:149-149]() and auto-memory "dream" pipelines via `runManagedAutoMemoryDream` [packages/cli/src/acp-integration/acpAgent.ts:84-84]().
- **Skills**: Managed via `SkillTool` [packages/core/src/index.ts:182-182](). Reusable capabilities are handled by `SkillManager` and discovered via `/skills`.

For details, see [Memory and Skills System](#8.6).

Sources: [packages/core/src/index.ts:182-182](), [packages/cli/src/acp-integration/acpAgent.ts:84-84]()

---

## Hooks System

Hooks provide lifecycle event interception for custom automation.

- **Events**: Supports events like `UserPromptSubmit`, `SessionStart`, and `PreToolUse` [packages/cli/src/acp-integration/acpAgent.ts:54-54]().
- **Execution**: The `HookSystem` manages `HookRunner` and `HookPlanner` to execute logic at specific lifecycle points.

For details, see [Hooks System](#8.7).

Sources: [packages/cli/src/acp-integration/acpAgent.ts:54-54]()

---

## Channels and Messaging Platforms

Qwen Code can be integrated with external messaging platforms.

- **Adapters**: Supports Telegram, WeChat, DingTalk, Feishu, and QQ Bot.
- **Architecture**: Uses `ChannelBase` and `AcpBridge` [packages/cli/src/acp-integration/acpAgent.ts:139-139]() to route platform events to the agent session.

For details, see [Channels and Messaging Platforms](#8.8).

Sources: [packages/cli/src/acp-integration/acpAgent.ts:139-139]()

---

## Scheduled Tasks (Cron Tools)

The cron system manages recurring agent actions.

- **Tools**: `cron-create`, `cron-delete`, and `cron-list` allow the agent to schedule tasks.
- **Utility**: Uses `parseCron` and `nextFireTime` [packages/core/src/index.ts:148-148]() to calculate execution schedules.

For details, see [Scheduled Tasks (Cron Tools)](#8.9).

Sources: [packages/core/src/index.ts:148-148]()

---

## Agent Arena

Agent Arena allows dispatching multiple models to the same task simultaneously.

- **Mechanism**: Dispatches models into isolated Git worktrees using `ArenaManager`.
- **Comparison**: Results are compared in the UI, and a winner can be merged back into the project.

For details, see [Agent Arena](#8.10).

---

## Checkpointing

Checkpointing enables users to revert project state.

- **Mechanism**: Captures project state before file-modifying tool calls using a shadow Git repository.
- **Restoration**: The `/restore` command allows reverting to a previous snapshot of both files and conversation history.

For details, see [Checkpointing](#8.11).

---

## Code Review Skill

The `/review` skill runs a multi-stage review pipeline.

- **Analysis**: Integrates deterministic tools like `tsc`, `eslint`, and `ruff`.
- **Isolation**: Uses Git worktrees to ensure review processes do not interfere with active development.

For details, see [Code Review Skill](#8.12).

---

## Qwen Serve (Daemon Mode)

`qwen serve` launches the agent as a background HTTP+SSE server.

- **Protocol**: Uses the Agent Client Protocol (ACP) [packages/acp-bridge/src/bridge.ts:11-14]().
- **Client**: External tools connect via `DaemonClient` and `DaemonSessionClient` from the SDK.

For details, see [Qwen Serve (Daemon Mode)](#8.13).

Sources: [packages/acp-bridge/src/bridge.ts:11-14]()

---

## Worktree Integration

Qwen Code leverages Git worktrees for isolated task execution.

- **Service**: `GitWorktreeService` manages creation and cleanup of worktrees.
- **Persistence**: Supports session persistence and resumption within specific worktrees via the `--worktree` flag.

For details, see [Worktree Integration](#8.14).

---

## LSP Support

Experimental support for the Language Server Protocol.

- **Tool**: The `LspTool` [packages/core/src/index.ts:172-172]() provides access to language server features.
- **Operations**: Supports `goToDefinition`, `findReferences`, `hover`, and `diagnostics`.

For details, see [LSP Support](#8.15).

Sources: [packages/core/src/index.ts:172-172]()

---

## Desktop Application (OpenWork)

The desktop application provides a multi-session chat workspace.

- **Architecture**: Electron or Tauri history (packages/desktop).
- **Communication**: Connects to the CLI over ACP to manage sessions and automations.

For details, see [Desktop Application (OpenWork)](#8.16).

---

## CUA Driver (Computer-Use Agent)

The `packages/cua-driver` package enables Qwen Code to drive native applications.

- **Mechanism**: Speaks MCP over stdio to drive macOS applications.
- **Tools**: Includes screenshot and interaction tools for native OS control.

For details, see [CUA Driver (Computer-Use Agent)](#8.17).

---

## Mobile MCP and Mobile Shell

The `@qwen-code/mobile-mcp` package provides control for iOS and Android devices.

- **Capabilities**: Provides an MCP server for screenshots, accessibility interaction, and coordinate-based touch.
- **Client**: Includes the `packages/mobile-shell` Android client app.

For details, see [Mobile MCP and Mobile Shell](#8.18).

---

## External Context Integration

Integrates long-term memory and external search providers.

- **Adapters**: Supports Mem0 Platform V3 and Generic HTTP Search V1.
- **Security**: Implements a trust boundary model for managed deployments.

For details, see [External Context Integration](#8.19).

---

## Managed Agent Server (Hosted Mode)

Provides control plane services for managed/hosted agents via Spring Boot (`packages/managed-agent-server`).

- **Services**: Includes `ManagedAgentService`, `ManagedAgentStore`, and `WebShellAgentController`.
- **Harness**: Coordinates hosted hooks, MCP lifecycles, and fault injection.

For details, see [Managed Agent Server (Hosted Mode)](#8.20).

---

## Qwen Live (Voice Control Plane)

Realtime voice daemon connecting a DashScope realtime model (`packages/qwen-live` and `packages/live-host`).

- **Host App**: macOS overlay Live Host app via WebSocket protocol.
- **Backend**: Backend adaptors for `qwen serve` and ACP agents.

For details, see [Qwen Live (Voice Control Plane)](#8.21).

---

## Node REPL and Browser Use

Provides runtime environments for interactive execution and browser control.

- **REPL**: `packages/node-repl` exposes a session-persistent Node.js kernel via `js` and `js_reset` tools.
- **Browser Use**: SDK and native messaging host used for browser automation.

For details, see [Node REPL and Browser Use](#8.22).

---

## Workflow Orchestration

Manages structured execution pipelines via schemas and orchestrators.

- **Components**: `WorkflowOrchestrator`, `workflow-runner`, sandbox isolation, and run registries.

For details, see [Workflow Orchestration](#8.23).

---

## Mods (Sandboxed Plugins)

Provides sandboxed plugin extensions.

- **Worker**: `mod-worker` isolation, runtime and guest APIs, and dispatch logic.

For details, see [Mods (Sandboxed Plugins)](#8.24).

---

## Repository Integrations Toolkit

Extends functionality with integrated modules beyond external context.

- **Modules**: `generated-ui` and `test-failure-explorer` plugin modules.

For details, see [Repository Integrations Toolkit](#8.25).

---

### Diagram: Advanced Feature Architecture

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Prompt["UserPromptOrCommand"]
    Goal["GoalSnapshotV2"]
  end

  subgraph "CodeEntitySpace"
    ACP["AcpSessionBridge"]
    Scheduler["CoreToolScheduler"]
    Registry["ToolRegistry"]
    
    subgraph "AdvancedSubsystems"
        Subagent["AgentTool"]
        Worktree["GitWorktreeService"]
        Hook["HookSystem"]
        LSP["LspTool"]
    end
  end

  Prompt --> ACP
  ACP --> Scheduler
  Scheduler --> Registry
  Registry --> Subagent
  Registry --> LSP
  Scheduler --> Hook
  Subagent --> Worktree
```

Sources: [packages/acp-bridge/src/bridge.ts:23](), [packages/core/src/core/coreToolScheduler.ts:52-52](), [packages/core/src/tools/tool-registry.ts:1-1](), [packages/core/src/index.ts:183-183](), [packages/core/src/index.ts:172-172]()

### Diagram: Subagent and Planning Workflow

```mermaid
sequenceDiagram
    participant User
    participant Session as "Session"
    participant Scheduler as "CoreToolScheduler"
    participant Tool as "DeclarativeTool"

    User->>Session: "SubmitPrompt"
    Session->>Session: "evaluatePlanMode"
    Session->>Scheduler: "schedule"
    Scheduler->>Tool: "build"
    Tool-->>Scheduler: "ToolInvocation"
    Scheduler->>User: "getConfirmationDetails"
    User->>Scheduler: "ApproveStep"
    Scheduler->>Tool: "execute"
    Tool-->>Scheduler: "ToolResult"
    Scheduler-->>Session: "onComplete"
```

Sources: [packages/cli/src/acp-integration/session/Session.ts:1-1](), [packages/core/src/core/coreToolScheduler.ts:1-1](), [packages/core/src/tools/tools.ts:209-212]()

---


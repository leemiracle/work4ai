<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 6 Interfaces: CLI, Server and Platform Adapters · fetched 2026-11-19 -->

# Interfaces: CLI, Server and Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/args.ts](packages/cli/src/args.ts)
- [packages/cli/src/cli.test.ts](packages/cli/src/cli.test.ts)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/src/commands/workflow.test.ts](packages/cli/src/commands/workflow.test.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/src/help.test.ts](packages/cli/src/help.test.ts)
- [packages/cli/src/help.ts](packages/cli/src/help.ts)
- [packages/docs-web/src/content/docs/reference/api.md](packages/docs-web/src/content/docs/reference/api.md)
- [packages/docs-web/src/content/docs/reference/cli.md](packages/docs-web/src/content/docs/reference/cli.md)
- [packages/docs-web/src/content/docs/reference/commands.md](packages/docs-web/src/content/docs/reference/commands.md)
- [packages/server/src/routes/api.ts](packages/server/src/routes/api.ts)
- [packages/server/src/routes/api.workflow-runs.test.ts](packages/server/src/routes/api.workflow-runs.test.ts)
- [packages/server/src/routes/api.workflows.test.ts](packages/server/src/routes/api.workflows.test.ts)
- [packages/server/src/routes/schemas/workflow.schemas.ts](packages/server/src/routes/schemas/workflow.schemas.ts)
- [packages/web/src/lib/api.generated.d.ts](packages/web/src/lib/api.generated.d.ts)

</details>



## Purpose and Scope

Archon exposes its functionality through multiple interface surfaces: the command-line interface (`archon` binary), the Hono-based HTTP server and REST API, and platform adapters that integrate chat channels and version control forges. This page provides a high-level overview of these surfaces and how they map to underlying code entities.

**Sources:** [packages/cli/src/cli.ts:1-20](), [packages/server/src/routes/api.ts:42-117]()

---

## Architectural Overview of Interfaces

Archon's surfaces decouple user input and external events from core business logic (`@archon/core`) and the workflow engine (`@archon/workflows`).

Title: Archon Interface Architecture

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLIUser["Terminal_User"]
        ChatUser["Chat_Participant"]
        Dev["Developer_or_Web_UI_User"]
        Forge["Forge_Event"]
    end

    subgraph "Code_Entity_Space"
        CLIBinary["packages/cli/src/cli.ts: main"]
        Server["packages/server/src/routes/api.ts: registerApiRoutes"]
        ChatAdapters["packages/server/src/index.ts: ChatAdapters"]
        ForgeAdapters["packages/server/src/index.ts: ForgeAdapters"]
        Orch["packages/core/src/handlers/command-handler.ts: handleMessage"]
    end

    CLIUser --> CLIBinary
    ChatUser --> ChatAdapters
    Dev --> Server
    Forge --> ForgeAdapters

    CLIBinary --> Orch
    ChatAdapters --> Orch
    Server --> Orch
    ForgeAdapters --> Orch
```

**Sources:** [packages/cli/src/cli.ts:1-45](), [packages/server/src/routes/api.ts:42-52]()

---

## 6.1 CLI Reference and Internals

The Archon CLI (`packages/cli`) provides a command-line interface for running workflows, managing isolation environments, executing diagnostics, and inspecting run statuses. It handles boot sequencing, environment variable isolation via `strip-cwd-env-boot`, and strict argument parsing [packages/cli/src/cli.ts:1-66](). The `workflow` command module [packages/cli/src/commands/workflow.ts:1-4]() is central, offering subcommands like `run`, `list`, `status`, `runs`, `resume`, `approve`, `reject`, `respond`, `wait`, `cancel`, and `abandon`. It also supports detached runs and run control, skill/plugin/version commands, and provides help and safe-console utilities [packages/cli/src/cli.ts:50-52](). 

For details, see [CLI Reference and Internals](#6.1).

**Sources:** [packages/cli/src/cli.ts:1-66](), [packages/cli/src/commands/workflow.ts:1-4]()

---

## 6.2 HTTP Server and REST API

The HTTP server (`packages/server`) provides the backend API for Archon, built on `OpenAPIHono` routes [packages/server/src/routes/api.ts:1-43](). It exposes endpoints for workflow management, run operations, conversation histories, codebase registrations, provider configurations, and health checks [packages/server/src/routes/api.ts:88-116](). The server uses middleware for authentication, CORS, and API gating. Key services include workflow resume handlers and OpenAPI spec generation.

For details, see [HTTP Server and REST API](#6.2).

**Sources:** [packages/server/src/routes/api.ts:42-117]()

---

## 6.3 Web/SSE Adapter and Event Bridge

The Web Adapter transport layer bridges HTTP clients and real-time dashboard updates using Server-Sent Events (SSE). It coordinates state through `WorkflowEventEmitter`, `pg-notify` listeners, and the `ConversationLockManager`. Events emitted by running workflows are broadcast across active client connections, ensuring dashboards and web consoles remain synchronized with backend execution state.

For details, see [Web/SSE Adapter and Event Bridge](#6.3).

**Sources:** [packages/server/src/routes/api.ts:3-8]()

---

## 6.4 GitHub and Forge Adapters

Forge adapters enable Archon to react to events on version control platforms. The GitHub adapter processes webhooks, detects `@mention` signals, and injects pull request or issue contexts. Community forge adapters (e.g., GitLab, Gitea) provide parallel verification and clone security allowlists. These adapters translate forge webhook payloads into internal message structures understood by the orchestrator.

For details, see [GitHub and Forge Adapters](#6.4).

**Sources:** [packages/server/src/routes/api.ts:48-49]()

---

## 6.5 Chat Adapters (Slack, Telegram, Discord)

Chat adapters connect Archon to collaborative messaging platforms. They handle platform-specific socket modes or polling loops, translate markdown and block formats, manage message splitting for character limits, and enforce user access allowlists.

Title: Chat Adapter Integration Pipeline

```mermaid
graph TD
    subgraph "Chat_Systems"
        SlackAPI["Slack_Socket_Mode"]
        TelegramAPI["Telegram_Bot_API"]
        DiscordAPI["Discord_Gateway"]
    end

    subgraph "Code_Entity_Space"
        SlackAdpt["packages/server/src/index.ts: SlackAdapter"]
        TelegramAdpt["packages/server/src/index.ts: TelegramAdapter"]
        DiscordAdpt["packages/server/src/index.ts: DiscordAdapter"]
        Bridge["packages/server/src/index.ts: SlackWorkflowBridge"]
    end

    SlackAPI --> SlackAdpt
    TelegramAPI --> TelegramAdpt
    DiscordAPI --> DiscordAdpt

    SlackAdpt --> Bridge
```

For details, see [Chat Adapters (Slack, Telegram, Discord)](#6.5).

**Sources:** [packages/server/src/routes/api.ts:46-47]()

---

## 6.6 Forge Plugin Protocol (@archon/forge)

The `@archon/forge` package defines the protocol for Archon's forge plugins. This includes mechanisms for plugin discovery and lifecycle management, spawning plugin processes, dispatching operations, and performing capabilities/conformance checks. It also handles event bindings, plugin configuration, and bundles plugin binary execution. This protocol ensures secure and extensible integration with various forge platforms.

For details, see [Forge Plugin Protocol (@archon/forge)](#6.6).

**Sources:** [packages/cli/src/cli.test.ts:45-60]()

---

## 6.7 Chat Plugin Protocol (@archon/chat-contract)

The `@archon/chat-contract` package standardizes out-of-process chat plugins. It defines descriptor and wire schemas, run events, run actions, attention notices, serve/connect helpers, conformance suites, and concrete implementations such as `@archon/chat-slack`.

For details, see [Chat Plugin Protocol (@archon/chat-contract)](#6.7).

**Sources:** [packages/server/src/routes/api.ts:50-51]()

---


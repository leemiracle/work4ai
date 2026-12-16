<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 4 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx](apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store.tsx](apps/screenpipe-app-tauri/components/pipe-store.tsx)
- [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx](apps/screenpipe-app-tauri/components/settings/pipes-section.tsx)
- [apps/screenpipe-app-tauri/components/standalone-chat.tsx](apps/screenpipe-app-tauri/components/standalone-chat.tsx)
- [apps/screenpipe-app-tauri/lib/cache.ts](apps/screenpipe-app-tauri/lib/cache.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts](apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/pi.rs](apps/screenpipe-app-tauri/src-tauri/src/pi.rs)
- [crates/screenpipe-core/Cargo.toml](crates/screenpipe-core/Cargo.toml)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts)
- [crates/screenpipe-core/src/agents/bash_env.rs](crates/screenpipe-core/src/agents/bash_env.rs)
- [crates/screenpipe-core/src/agents/mod.rs](crates/screenpipe-core/src/agents/mod.rs)
- [crates/screenpipe-core/src/agents/pi.rs](crates/screenpipe-core/src/agents/pi.rs)
- [crates/screenpipe-core/src/pipes/favorites.rs](crates/screenpipe-core/src/pipes/favorites.rs)
- [crates/screenpipe-core/src/pipes/mod.rs](crates/screenpipe-core/src/pipes/mod.rs)
- [crates/screenpipe-core/src/pipes/permissions.rs](crates/screenpipe-core/src/pipes/permissions.rs)
- [crates/screenpipe-engine/src/pipe_store.rs](crates/screenpipe-engine/src/pipe_store.rs)
- [crates/screenpipe-engine/src/pipes_api.rs](crates/screenpipe-engine/src/pipes_api.rs)
- [crates/screenpipe-engine/src/routes/pipe_store.rs](crates/screenpipe-engine/src/routes/pipe_store.rs)

</details>



## Purpose and Scope

This page summarizes how AI agents and assistants integrate with Screenpipe data and how the main integration paths relate. It is a parent page: detailed implementation and behavior are covered in the linked child pages. Screenpipe’s agent abstractions separate the tool that executes a prompt from the model that processes it, while the pipe runtime can use different agent executors. [crates/screenpipe-core/src/agents/mod.rs:5-10]()

For details, see [Pi Coding Agent](#4.1), [Pipes System](#4.2), [MCP Server](#4.3), [Connections & Third-Party Integrations](#4.4), [Meetings & Activity Intelligence](#4.5), and [Workflows & Live Views](#4.6).

Sources: [crates/screenpipe-core/src/agents/mod.rs:5-10]()

## AI Integration Architecture

The integration layer offers different ways to use Screenpipe data: interactive chat through the desktop app, scheduled runs managed by `PipeManager`, and external-assistant access through MCP. The codebase’s shared `AgentExecutor` abstraction lets pipe execution remain agent-agnostic. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:5-10]()

**From user intent to agent components**

```mermaid
graph LR
    User["\"Ask about my screen history\""] --> ChatUI["\"standalone-chat.tsx\""]
    ChatUI --> PiManager["\"PiManager in pi.rs\""]
    PiManager --> PiProcess["\"Pi RPC subprocess\""]
    PipePrompt["\"Schedule a prompt\""] --> PipeFile["\"pipe.md\""]
    PipeFile --> PipeManager["\"PipeManager\""]
    PipeManager --> AgentExecutor["\"AgentExecutor\""]
    AgentExecutor --> PiExecutor["\"PiExecutor\""]
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [crates/screenpipe-core/src/agents/pi.rs:5-10]()

The interactive chat UI includes Pi session and send-transport hooks; the Tauri Pi integration describes RPC communication over stdin/stdout. Separately, pipes use a Markdown file for their prompt and configuration, and `PipeManager` delegates scheduled execution to an `AgentExecutor`. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [crates/screenpipe-core/src/pipes/mod.rs:5-11]()

**From Screenpipe capabilities to integration entities**

```mermaid
graph TD
    ScreenData["\"Screen and audio data\""] --> LocalApi["\"Screenpipe HTTP API\""]
    LocalApi --> PipePermissions["\"PipePermissions\""]
    PipePermissions --> AllowedRoutes["\"DEFAULT_ALLOWED_ENDPOINTS\""]
    AllowedRoutes --> SearchRoute["\"GET /search\""]
    AllowedRoutes --> MeetingRoutes["\"GET /meetings\""]
    PipePermissions --> PiExtension["\"screenpipe-permissions.ts\""]
    PiExtension --> PipeProcess["\"Pi subprocess\""]
```

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts:5-7](), [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts:29-44](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

For pipes, permissions can describe allowed and denied API routes, apps, windows, and content types. The reader preset’s default endpoint list includes routes such as `GET /search` and `GET /meetings`; permission rules are passed to the Pi subprocess through `SCREENPIPE_PIPE_PERMISSIONS`. [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

## Screenpipe API Foundation

AI integrations can use Screenpipe data through the local API, with pipe access controlled by permission rules. The provided pipe permission definitions include `GET /search`, frame, meeting, speaker, and connection routes in the reader allowlist. [crates/screenpipe-core/src/pipes/permissions.rs:125-149]()

| API route | Role in the pipe permission model |
|---|---|
| `GET /search` | Included in the default reader endpoint allowlist. |
| `GET /frames/*` | Included in the default reader endpoint allowlist. |
| `GET /meetings` and `GET /meetings/*` | Included in the default reader endpoint allowlist. |
| `GET /connections/*` | Included in the default reader endpoint allowlist. |

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:125-149]()

## AI Provider Authentication

The agent executor interface accepts optional provider, provider URL, and API key values, and documents Screenpipe Cloud as the default provider when no provider is specified. Provider and model are distinct configuration concepts: an agent is the CLI tool, while a model is the LLM it uses. [crates/screenpipe-core/src/agents/mod.rs:148-175]()

The Pi integration also defines Screenpipe API and package constants and includes compatibility handling for custom providers. Provider-specific setup and authentication details belong in the [Pi Coding Agent](#4.1) and [Connections & Third-Party Integrations](#4.4) child pages. [crates/screenpipe-core/src/agents/pi.rs:115-145]()

Sources: [crates/screenpipe-core/src/agents/mod.rs:148-175](), [crates/screenpipe-core/src/agents/pi.rs:115-145]()

## Pi Agent Communication Protocol

The desktop app’s Pi integration manages the coding agent through RPC mode using a stdin/stdout JSON protocol. The frontend imports hooks for Pi chat state, session lifecycle, and send transport; the backend defines internal agent-event broadcast support. [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-48](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

**Interactive Pi communication path**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "standalone-chat.tsx"
    participant Pi as "pi.rs"
    participant Agent as "Pi RPC subprocess"
    User->>Chat: "Send prompt"
    Chat->>Pi: "Pi session and transport hooks"
    Pi->>Agent: "RPC over stdin/stdout"
    Agent-->>Pi: "JSON protocol events"
    Pi-->>Chat: "Session events"
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-48]()

The Tauri integration also defines lossy UTF-8 line reading for subprocess output and internal event broadcasting by session ID. For subprocess lifecycle, streaming, and session details, see [Pi Coding Agent](#4.1). [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-73]()

Sources: [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-73]()

## Pi Agent Skills & State

The standalone chat component composes dedicated hooks for Pi chat state, session lifecycle, sending, and event handling. The pipe runtime also has a Pi executor implementation; its broader `AgentExecutor` interface supports streaming runs and execution handles. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/agents/pi.rs:5-10](), [crates/screenpipe-core/src/agents/mod.rs:38-55](), [crates/screenpipe-core/src/agents/mod.rs:148-195]()

For skills installation, multi-session behavior, command queues, chat persistence, and UI rendering, see [Pi Coding Agent](#4.1).

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/agents/pi.rs:5-10](), [crates/screenpipe-core/src/agents/mod.rs:38-55](), [crates/screenpipe-core/src/agents/mod.rs:148-195]()

## Integration Paths Overview

| Integration path | Role | Details |
|---|---|---|
| **Pi Coding Agent** | Interactive agent sessions in the desktop chat. | See [Pi Coding Agent](#4.1). |
| **Pipes System** | Scheduled agent execution using `pipe.md` prompts and configuration. | See [Pipes System](#4.2). |
| **MCP Server** | Model Context Protocol integration for external assistants. | See [MCP Server](#4.3). |
| **Connections** | Third-party provider and service integrations. | See [Connections & Third-Party Integrations](#4.4). |
| **Meetings & Activity Intelligence** | Meeting- and activity-focused AI features. | See [Meetings & Activity Intelligence](#4.5). |
| **Workflows & Live Views** | Workflow authoring and AI-generated views. | See [Workflows & Live Views](#4.6). |

The pipe runtime’s `PipeManager` schedules executions and delegates them through the agent abstraction, while the desktop chat has a separate set of Pi-specific session and transport hooks. This separation lets interactive assistants and background workflows use different entry points into Screenpipe’s AI integration layer. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

---


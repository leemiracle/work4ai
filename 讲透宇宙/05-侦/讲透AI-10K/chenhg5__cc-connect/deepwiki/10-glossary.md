<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [agent/claudecode/claudecode.go](agent/claudecode/claudecode.go)
- [agent/claudecode/claudecode_test.go](agent/claudecode/claudecode_test.go)
- [agent/claudecode/session.go](agent/claudecode/session.go)
- [agent/claudecode/session_test.go](agent/claudecode/session_test.go)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [core/message.go](core/message.go)
- [core/message_test.go](core/message_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within `cc-connect`. It serves as a technical reference for onboarding engineers to understand how high-level messaging concepts map to specific Go entities and implementation patterns.

## Core System Concepts

### Engine
The central orchestrator for a single project. It manages the lifecycle of message routing between one or more **Platforms** and a single **Agent**. It handles rate limiting, command registration, session persistence, and internationalization.
*   **Implementation**: Defined as `type Engine struct` in [core/engine.go:203-240]().
*   **Data Flow**: The Engine receives messages from platforms via a `MessageHandler` and routes them to the appropriate `AgentSession`.
*   **Lifecycle**: Initialized in `main.go` for each project defined in the configuration [cmd/cc-connect/main.go:193-233]().

### Project
A logical grouping that binds a specific code directory (work directory) to an agent configuration and a set of messaging platforms. A single `cc-connect` process can manage multiple projects simultaneously.
*   **Implementation**: Configured via `[[projects]]` in [config.example.toml:11-14]().
*   **Code Pointer**: Managed as a slice of engines in `main.go` [cmd/cc-connect/main.go:190-191]().

### Session (and SessionKey)
A conversation state between a user on a platform and an agent. 
*   **SessionKey**: A unique string identifying a conversation, typically formatted as `platform:user_id:chat_id` (e.g., `telegram:12345:67890`).
*   **SessionManager**: Manages the lifecycle and persistence of these sessions.
*   **Implementation**: Embedded within the Engine struct [core/engine.go:207]().

### Agent vs. AgentSession
*   **Agent**: A factory/provider for AI capabilities (e.g., Claude Code, Gemini). It defines how to start a new interactive process. [core/interfaces.go:103-111](). (Note: specific implementation like Claude Code in [agent/claudecode/claudecode.go:36-62]()).
*   **AgentSession**: An active, stateful connection to an underlying AI process (often a CLI tool like `claude`). It exposes an `Events()` channel to stream thinking, tool use, and text results. [core/interfaces.go:113-122]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ACP** | Agent Control Protocol. A protocol used for IDE-based agents like Cursor or Trae. | [npm/package.json:4-4]() |
| **Bridge** | The subsystem allowing external platform adapters to connect via WebSocket. | [config/config.go:158-165]() |
| **I18n** | Internationalization. The system for detecting user language and providing translated bot responses. | [core/i18n.go:27-32]() |
| **Relay** | Bot-to-bot communication where one agent sends a message to another project's agent. | [core/interfaces.go:40-42]() |
| **STT / TTS** | Speech-to-Text and Text-to-Speech. Systems for processing voice messages. | [config/config.go:100-101]() |
| **YOLO Mode** | A nickname for `bypassPermissions` mode where an agent executes all tools without user approval. | [agent/claudecode/claudecode.go:35-35]() |
| **NO_REPLY** | A special token that agents can return to silently skip platform delivery. | [core/interfaces.go:111-111]() |

---

## Message Processing & Events

The system uses an Event-driven architecture to handle the asynchronous nature of AI agents (which may take seconds or minutes to "think" or execute tools).

### Event Types
The `AgentSession` emits events over a channel:
1.  **EventThinking**: The agent is generating internal reasoning.
2.  **EventToolUse**: The agent is calling a local tool (e.g., `ls`, `grep`, `cat`).
3.  **EventText**: A partial or final text response.
4.  **EventResult**: The final completed response for a turn.

### Message Routing Flow
The following diagram illustrates how a natural language message from a user (Natural Language Space) is transformed into internal code entities (Code Entity Space).

**Diagram: Message Ingestion and Routing**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserMsg["'Check-the-logs'"]
    end

    subgraph "Code-Entity-Space"
        Platform["core.Platform"]
        Engine["core.Engine"]
        SessMgr["core.SessionManager"]
        AgentSess["core.AgentSession"]
        
        UserMsg -->|Receive| Platform
        Platform -->|MessageHandler| Engine
        Engine -->|GetSession| SessMgr
        SessMgr -->|Route| AgentSess
        AgentSess -->|exec.Command| ClaudeCLI["'claude--input-format-stream-json'"]
    end
```
Sources: [core/engine.go:203-240](), [core/interfaces.go:10-16](), [agent/claudecode/claudecode.go:27-35]()

---

## Domain Concepts

### Permission Modes
Specific to agents that can execute local commands (like Claude Code). These modes control the "human-in-the-loop" requirement.
*   **default**: Every tool call requires explicit approval via a platform button/reply.
*   **acceptEdits**: File modifications are auto-approved; shell commands are not.
*   **bypassPermissions**: Full autonomy (no approval required).
*   **Implementation**: [agent/claudecode/claudecode.go:30-35]().

### Stream Preview
A feature that provides real-time updates in the messaging app (Telegram/Feishu/Discord) by editing the message in-place as the agent "thinks" or "types".
*   **Implementation**: Controlled by `StreamPreviewConfig` in [config/config.go:103]().
*   **Logic**: Updates are throttled by `interval_ms` and `min_delta_chars` to avoid hitting platform API rate limits. [config/config.go:103]().

### ReplyContextReconstructor
An interface used by **Cron** and **Relay** systems. Since these tasks are triggered by the system (not a user message), the platform must "reconstruct" the metadata needed to send a message back to a specific channel/thread.
*   **Implementation**: [core/interfaces.go:24-26]().

### Run-As-User (Isolation)
A security feature on Linux/macOS that allows spawning an agent process under a different Unix user to provide filesystem isolation.
*   **Implementation**: Validated in [config/config.go:64-78]() and applied via `SpawnOptions` in [agent/claudecode/claudecode.go:73-73]().
*   **Logic**: Rejects `root` and validates portable-username character sets. [config/config.go:23-39]().

---

## System Components Association

This diagram maps system-level components described in documentation to the specific Go structs and files that implement them.

**Diagram: Component to Code Mapping**
```mermaid
graph LR
    subgraph "Management-&-UI"
        WebUI["Web-Dashboard"] <--> MgtServer["config.ManagementConfig"]
    end

    subgraph "Core-Orchestration"
        MgtServer --> Engine["core.Engine"]
        Engine --> Cron["core.CronScheduler"]
        Engine --> Relay["core.RelayManager"]
    end

    subgraph "Adapters"
        Engine --> AgentIF["core.Agent"]
        Engine --> PlatIF["core.Platform"]
        
        AgentIF --- Claude["claudecode.Agent"]
        PlatIF --- Feishu["feishu.Platform"]
    end
```
Sources: [config/config.go:112](), [core/engine.go:203-240](), [core/interfaces.go:10-16](), [agent/claudecode/claudecode.go:36-62]()

---

## Configuration Jargon

*   **Hot-Reload**: The ability of the engine to refresh its internal state (like switching models or providers) without a process restart. [core/engine.go:220]().
*   **SaveFuncs**: Callback functions (e.g., `saveFunc` in `I18n`) used by subsystems to persist runtime configuration changes back to the `config.toml` file. [core/i18n.go:31-32]().
*   **DataDir**: The base directory for all persistent state, including session history and workspace bindings. Defaults to `~/.cc-connect`. [config/config.go:87]().

**Sources**:
*   Engine definition and state: [core/engine.go:203-240]()
*   Internationalization: [core/i18n.go:1-120]()
*   Core Interfaces: [core/interfaces.go:1-165]()
*   Claude Code Implementation: [agent/claudecode/claudecode.go:1-195]()
*   Configuration Structure: [config/config.go:86-165]()
*   Main Entry Point: [cmd/cc-connect/main.go:43-233]()
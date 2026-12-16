<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 5 Agent Integrations · fetched 2026-11-19 -->

# Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [agent/cursor/cursor.go](agent/cursor/cursor.go)
- [agent/cursor/cursor_concurrent_test.go](agent/cursor/cursor_concurrent_test.go)
- [agent/gemini/gemini.go](agent/gemini/gemini.go)
- [agent/opencode/opencode.go](agent/opencode/opencode.go)
- [agent/opencode/opencode_model_test.go](agent/opencode/opencode_model_test.go)
- [agent/qoder/qoder.go](agent/qoder/qoder.go)
- [agent/qoder/qoder_test.go](agent/qoder/qoder_test.go)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [npm/package.json](npm/package.json)

</details>



This page provides a high-level overview of the agent adapter architecture in `cc-connect`. It describes the interface contracts that all agent adapters must satisfy, the self-registration pattern, and how adapters manage AI coding agent subprocesses.

For deep dives into specific agent implementations, see the child pages:
- [Claude Code Agent](#5.1) — Detailed integration for the `claude` CLI, including JSON streaming, permission handling, and provider management.
- [Other Agents](#5.2) — Documentation for Cursor (ACP), Gemini CLI, Codex, iFlow, Qoder, OpenCode, Reasonix, Devin, and Pi agent integrations.

---

## Overview

The `agent/` directory contains packages for each supported AI coding assistant. Each package is self-contained and registers itself with the core engine using `core.RegisterAgent` [core/registry.go:20-22](). The engine remains agnostic of concrete agent types, interacting only through the interfaces defined in `core/interfaces.go`.

| Package | Agent CLI | Registration Key | Source |
|---|---|---|---|
| `agent/claudecode/` | `claude` | `"claudecode"` | [agent/claudecode/claudecode.go:24]() |
| `agent/cursor/` | `agent` | `"cursor"` | [agent/cursor/cursor.go:23]() |
| `agent/gemini/` | `gemini` | `"gemini"` | [agent/gemini/gemini.go:22]() |
| `agent/opencode/` | `opencode` | `"opencode"` | [agent/opencode/opencode.go:23]() |
| `agent/qoder/` | `qodercli` | `"qoder"` | [agent/qoder/qoder.go:17]() |

Sources: [CLAUDE.md:18-28](), [AGENTS.md:18-29](), [Makefile:36-39]()

---

## Architecture and Interface Contracts

The integration bridges "Natural Language Space" (messages from platforms) to "Code Entity Space" (CLI tools and file systems) by wrapping CLI agents in a standard Go interface.

### Agent Interface Bridge

```mermaid
graph TD
    subgraph "Natural Language Space (Platforms)"
        User["User Message"]
    end

    subgraph "cc-connect Core"
        Engine["core.Engine"]
        Session["core.AgentSession"]
    end

    subgraph "Code Entity Space (CLI Agents)"
        CC["agent/claudecode/Agent"]
        Proc["exec.Cmd (Subprocess)"]
        WorkDir["workDir (File System)"]
    end

    User --> Engine
    Engine --> Session
    Session -- "StartSession()" --> CC
    CC -- "core.BuildSpawnCommand()" --> Proc
    Proc -- "Tool Use" --> WorkDir
```
Sources: [core/interfaces.go:75-110](), [agent/claudecode/claudecode.go:36-62](), [agent/claudecode/session.go:140-141]()

### Key Interfaces

- **`core.Agent`**: The top-level factory. It manages session creation via `StartSession` and lists existing sessions via `ListSessions` [core/interfaces.go:75-82]().
- **`core.AgentSession`**: Represents a single active subprocess. It handles `Send()` for prompts, `Events()` for streaming JSON output, and `RespondPermission()` for tool-use authorization [core/interfaces.go:84-98]().
- **`core.SessionEnvInjector`**: Allows agents to receive per-session environment variables like `CC_PROJECT` and `CC_SESSION_KEY` [core/interfaces.go:40-42]().
- **`core.PlatformPromptInjector`**: Allows agents to receive platform-specific formatting instructions (e.g., Slack's `mrkdwn`) before a session starts [core/interfaces.go:54-56]().

---

## Subprocess Management

Each agent adapter uses `os/exec` to drive a headless CLI. Communication typically happens over `stdin` and `stdout` using structured JSON (e.g., `--output-format stream-json`).

**Subprocess Interaction Model**

```mermaid
sequenceDiagram
    participant E as "core.Engine"
    participant A as "agent/claudecode/claudeSession"
    participant C as "CLI Subprocess (claude)"

    E->>A: StartSession(ctx, id)
    A->>C: exec.Command("claude", "--output-format", "stream-json", ...)
    Note over A,C: Pipes: Stdin (JSON), Stdout (JSON Stream)
    E->>A: Send("Refactor this function")
    A->>C: Write to Stdin: {"type": "prompt", "text": "..."}
    C-->>A: Read from Stdout: {"type": "text", "content": "..."}
    A-->>E: Emit core.Event
```
Sources: [agent/claudecode/session.go:54-100](), [agent/claudecode/session.go:170-188](), [agent/claudecode/session.go:204]()

---

## Optional Capability Interfaces

Adapters can implement optional interfaces to enable advanced features in the chat interface. The engine performs type assertions to check for these capabilities.

| Interface | Purpose | Related Slash Command |
|---|---|---|
| `ModelSwitcher` | Change LLM models at runtime | `/model` |
| `ModeSwitcher` | Toggle permission/safety modes | `/mode` |
| `ProviderSwitcher` | Switch between API providers (Anthropic, Bedrock, etc.) | `/provider` |
| `MemoryFileProvider` | Locate agent instruction files (e.g., `CLAUDE.md`, `AGENTS.md`) | `/memory` |
| `SkillProvider` | Locate agent skill/tool directories | `/skill` |
| `ContextCompressor` | Send commands to shrink context window | `/compact` |

Sources: [core/interfaces.go:128-175](), [agent/qoder/qoder.go:133-189](), [agent/cursor/cursor.go:237-247]()

---

## Permission Modes

Every adapter implements a mapping between `cc-connect` permission modes and CLI flags. 

| Mode | Behavior | Claude CLI Flag | Cursor/Qoder Alias |
|---|---|---|---|
| `default` | Every tool call requires user approval | (Default) | `default` |
| `acceptEdits` | Auto-approve file edits, ask for others | `--permission-mode acceptEdits` | `auto_edit` |
| `plan` | Plan only, no execution until approved | `--permission-mode plan` | `plan` |
| `auto` | Automatic permission classifier | `--permission-mode auto` | `auto` |
| `bypassPermissions` | Auto-approve everything | `--permission-mode bypassPermissions` | `yolo`, `force` |

Sources: [agent/claudecode/claudecode.go:30-35](), [agent/cursor/cursor.go:70-81](), [agent/qoder/qoder.go:56-63](), [agent/gemini/gemini.go:90-101]()

---

## System Prompt Injection

The `AgentSystemPrompt()` function [core/interfaces.go:61-125]() provides a standardized set of instructions to the agent. This informs the agent how to:
1. **Send files/images** back to the platform using `cc-connect send` [core/interfaces.go:67-76]().
2. **Schedule tasks** using `cc-connect cron add` [core/interfaces.go:77-97]().
3. **Relay messages** to other bots using `cc-connect relay send` [core/interfaces.go:98-110]().

Agents that implement `SystemPromptSupporter` natively inject these instructions (e.g., via `--append-system-prompt` in Claude) [core/interfaces.go:131-133]().

Sources: [core/interfaces.go:61-125](), [agent/claudecode/session.go:87-92](), [CHANGELOG.md:21-23]()

---


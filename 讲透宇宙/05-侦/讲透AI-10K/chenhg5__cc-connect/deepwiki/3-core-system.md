<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 3 Core System · fetched 2026-11-19 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [core/engine.go](core/engine.go)
- [core/engine_test.go](core/engine_test.go)
- [core/i18n.go](core/i18n.go)
- [core/interfaces.go](core/interfaces.go)
- [npm/package.json](npm/package.json)

</details>



## Purpose and Scope

The Core System is the central orchestration layer of cc-connect, implemented primarily in the `core` package. It provides the **Engine**, which acts as a message router and state manager that bridges messaging platforms with AI agent backends. The Engine coordinates all message processing, session lifecycle management, command dispatch, and cross-cutting concerns like internationalization, voice processing, and scheduled tasks. [core/engine.go:141-217]()

This page covers the architecture and key components of the core system. For detailed information about specific subsystems, see:
- [Engine and Message Routing](#3.1) — Deep dive into the Engine's message processing pipeline, filtering, rate limiting, and command dispatch.
- [Session Management](#3.2) — Explain SessionManager, session lifecycle, persistence, and how conversation state is maintained.
- [Command System](#3.3) — Document built-in commands, custom commands, skills, aliases, and command resolution logic.
- [Permission and Tool Authorization](#3.4) — Explain permission modes, interactive tool approval, and the pendingPermission mechanism.
- [Cron Scheduler](#3.5) — Document scheduled task configuration, execution, and integration with agents.
- [Relay System](#3.6) — Explain bot-to-bot communication, bindings, and cross-project message forwarding.
- [Internationalization](#3.7) — Document language detection, message translation, and the I18n subsystem.

---

## Engine Architecture

The `Engine` struct is the central orchestrator that manages all interactions between platforms (messaging services) and agents (AI backends). Each project defined in the configuration file gets its own Engine instance, enabling multi-project isolation within a single process. [core/engine.go:141-150]()

### Engine Structure

```mermaid
graph TB
    subgraph "Engine Instance [core/engine.go:141-231]"
        Engine["Engine struct"]
        
        subgraph "Core Components"
            Agent["agent Agent [core/engine.go:151]"]
            Platforms["platforms []Platform [core/engine.go:152]"]
            Sessions["sessions *SessionManager [core/engine.go:153]"]
            I18n["i18n *I18n [core/engine.go:156]"]
        end
        
        subgraph "State Management"
            InteractiveStates["interactiveStates map[string]*interactiveState [core/engine.go:230]"]
            InteractiveMu["interactiveMu sync.Mutex [core/engine.go:231]"]
            ProjectState["projectState *ProjectStateStore [core/engine.go:209]"]
        end
        
        subgraph "Command & Feature Registry"
            Commands["commands *CommandRegistry [core/engine.go:184]"]
            Skills["skills *SkillRegistry [core/engine.go:185]"]
            Aliases["aliases map[string]string [core/engine.go:186]"]
            CronScheduler["cronScheduler *CronScheduler [core/engine.go:181]"]
            RelayManager["relayManager *RelayManager [core/engine.go:204]"]
        end
        
        subgraph "Configuration & Control"
            Display["display DisplayCfg [core/engine.go:159]"]
            RateLimiter["rateLimiter *RateLimiter [core/engine.go:200]"]
            StreamPreview["streamPreview StreamPreviewCfg [core/engine.go:202]"]
            RestartNotify["pendingRestartNotify *RestartRequest [core/engine.go:131]"]
        end
    end
    
    Engine --> Agent
    Engine --> Platforms
    Engine --> Sessions
    Engine --> I18n
    Engine --> InteractiveStates
    Engine --> Commands
    Engine --> Skills
    Engine --> CronScheduler
    Engine --> RelayManager
```

**Sources:** [core/engine.go:131-231]()

The Engine coordinates several subsystems:
- **Agent/Platform Abstraction**: Uses interfaces to decouple the core logic from specific implementations like Claude Code or Telegram. [core/engine.go:151-152](), [core/interfaces.go:10-16]()
- **Persistence Callbacks**: Uses function fields (e.g., `providerSaveFunc`, `commandSaveAddFunc`) to persist runtime changes (like switching models or adding commands) back to the configuration file. [core/engine.go:164-190]()
- **State Persistence**: The `ProjectStateStore` handles runtime state that must survive restarts, while `SessionManager` handles conversation history. [core/engine.go:209](), [core/session.go:208]()
- **Restart Management**: Handles post-restart notifications by queuing requests until platforms are ready. [core/engine.go:141-165]()

---

## Message Processing Pipeline

When a user sends a message, it is received by a platform adapter and passed to the Engine. The Engine then routes it through filters, command resolvers, and finally to the active agent session.

### Message Flow: Platform to Agent

```mermaid
sequenceDiagram
    participant User
    participant Platform["Platform Interface [core/interfaces.go:10]"]
    participant handleMessage["Engine.handleMessage() [core/engine.go:570]"]
    participant Filters["RateLimit/Banned/Alias"]
    participant handleCommand["Engine.handleCommand() [core/engine.go:781]"]
    participant processInteractive["Engine.processInteractiveMessage() [core/engine.go:951]"]
    participant Agent["Agent Session [core/interfaces.go:52]"]
    
    User->>Platform: Send message
    Platform->>handleMessage: handleMessage(p, msg)
    
    handleMessage->>Filters: resolveAlias() [core/engine.go:630]
    handleMessage->>Filters: rateLimiter.Allow() [core/engine.go:664]
    
    alt Is Slash Command
        handleMessage->>handleCommand: handleCommand()
        handleCommand-->>User: Execute built-in/custom cmd
    else Regular Message
        handleMessage->>processInteractive: processInteractiveMessage()
        processInteractive->>Agent: agentSession.Send() [core/engine.go:1087]
        
        loop Event Loop [core/engine.go:1218]
            Agent->>processInteractive: Event (Thinking/Text/Tool)
            processInteractive->>Platform: p.Send() / p.Reply()
        end
    end
```

**Sources:** [core/engine.go:570-664](), [core/engine.go:781-800](), [core/engine.go:951-1218](), [core/interfaces.go:10-16]()

---

## Session Management and Persistence

The Engine distinguishes between the long-term conversation record (`Session`) and the short-term runtime process (`interactiveState`).

- **Session**: Persisted in `sessions.json`. Tracks metadata like the `AgentSessionID`, custom names, and message history. [core/session.go:18-30]()
- **SessionManager**: Manages the mapping between platform users and their active/past sessions. It handles schema migrations and thread-safe persistence. [core/session.go:208-223]()
- **Interactive State**: Volatile in-memory state representing a live connection to an agent subprocess. It tracks things like pending tool permissions and whether the session is currently "busy". [core/engine.go:224-231]()

### Session Locking and Turn Hardening

To prevent race conditions where a user sends a second message while the agent is still processing the first, the Engine utilizes a `TryLock` mechanism. [core/session.go:32-40]()

New in v1.3.3 is the `max_turn_time_mins` cap, which prevents long-running bash or test commands from locking a session indefinitely by implementing a two-phase shutdown (soft-stop followed by force-kill). [CHANGELOG.md:40-42](), [changelogs/v1.3.3.md:26-28]()

```mermaid
graph LR
    subgraph "Session Lock [core/session.go:32]"
        TryLock["session.TryLock()"]
        Busy["busy = true"]
        Unlock["session.Unlock()"]
    end
    
    Msg["Incoming Message"] --> TryLock
    TryLock -->|Success| Process["Process Message"]
    TryLock -->|Fail| Reject["Reply: 'Previous message processing'"]
    Process --> Unlock
```

**Sources:** [core/session.go:32-57](), [core/engine.go:983-987](), [changelogs/v1.3.3.md:26-28]()

---

## Cross-Cutting Subsystems

The Core package provides several integrated services that the Engine uses to enhance agent capabilities:

| Subsystem | Responsibility | Key Entity |
| :--- | :--- | :--- |
| **I18n** | Detects user language and translates system prompts. | `core.I18n` [core/i18n.go:27]() |
| **Cron / Timer** | Executes scheduled tasks (recurring) or one-shot delayed tasks. | `core.CronScheduler` [core/engine.go:181]() |
| **Relay** | Allows projects to forward messages to each other or external bots. | `core.RelayManager` [core/engine.go:204]() |
| **Rate Limiter** | Prevents API abuse by limiting messages per user/session window. | `core.RateLimiter` [core/engine.go:200]() |
| **Command Registry** | Resolves slash commands to built-in Go functions or custom scripts. | `core.CommandRegistry` [core/engine.go:184]() |
| **Voice (STT/TTS)** | Handles audio/video native media and agent-driven TTS. | `core.Engine` [CHANGELOG.md:100-105]() |

---

## Summary of Core Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Engine` | Central project orchestrator. | [core/engine.go:149]() |
| `Platform` | Interface for messaging adapters (Feishu, Telegram). | [core/interfaces.go:10]() |
| `Agent` | Interface for AI backends (Claude Code, Pi). | [core/interfaces.go:51]() |
| `SessionManager` | Handles conversation history and multi-session logic. | [core/session.go:208]() |
| `interactiveState` | Tracks live agent subprocesses and pending permissions. | [core/engine.go:224]() |
| `RestartRequest` | Persistence struct for post-restart notifications. | [core/engine.go:99]() |

For implementation details on how messages are routed, proceed to **[Engine and Message Routing](#3.1)**.

---


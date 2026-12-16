<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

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
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This guide provides an overview of cc-connect's extension architecture and development workflows. It covers how the system's hub-and-spoke design enables adding new messaging platforms and AI agents through standardized interfaces.

For detailed step-by-step tutorials on implementing specific integrations, see [Adding a New Platform](#8.1) and [Adding a New Agent](#8.2). For information on build process and dependencies, see [Dependencies and Build](#8.3).

## Architecture for Extensibility

cc-connect uses a plugin-style architecture where platforms and agents register themselves at initialization time through factory functions. The `Engine` orchestrates all integrations through well-defined interface contracts, enabling new integrations without modifying core routing logic.

### Registration and Lifecycle Pattern

The registration system uses a global map of factory functions to instantiate components based on the configuration file.

```mermaid
sequenceDiagram
    participant Init as "Package init()"
    participant Registry as "core/registry.go"
    participant Main as "cmd/cc-connect/main.go"
    participant Engine as "core.Engine"
    participant Integration as "Platform/Agent Instance"
    
    Init->>Registry: "RegisterPlatform(name, factory)"
    Note over Registry: "core.platformFactories[name] = factory"
    
    Main->>Registry: "CreatePlatform(type, opts)"
    Registry->>Integration: "factory(opts)"
    Integration-->>Main: "Platform instance"
    
    Main->>Engine: "engine.AddPlatform(platform)"
    Main->>Integration: "platform.Start(handler)"
    Note over Integration: "Begin receiving messages"
    
    Integration->>Engine: "handler(platform, message)"
    Engine->>Integration: "platform.Reply(ctx, rctx, content)"
    
    Main->>Integration: "platform.Stop()"
    Note over Integration: "Cleanup resources"
```

**Sources:** [CLAUDE.md:38-39](), [AGENTS.md:38-39]()

### Interface Hierarchy

The codebase follows a "Core + Optional" interface pattern. While `core.Platform` and `core.Agent` are required, many advanced features are implemented via optional interfaces that the `Engine` detects via type assertions.

```mermaid
graph TB
    subgraph "Platform Interfaces [core/]"
        PlatformCore["core.Platform<br/>(required)"]
        
        CardSender["core.CardSender<br/>(optional)"]
        InlineButtonSender["core.InlineButtonSender<br/>(optional)"]
        AudioSender["core.AudioSender<br/>(optional)"]
        VideoSender["core.VideoSender<br/>(optional)"]
        
        PlatformCore -.->|implements| CardSender
        PlatformCore -.->|implements| InlineButtonSender
        PlatformCore -.->|implements| AudioSender
    end
    
    subgraph "Agent Interfaces [core/]"
        AgentCore["core.Agent<br/>(required)"]
        
        ProviderSwitcher["core.ProviderSwitcher<br/>(optional)"]
        DoctorChecker["core.DoctorChecker<br/>(optional)"]
        ContextUsageReporter["core.ContextUsageReporter<br/>(optional)"]
        CommandProvider["core.CommandProvider<br/>(optional)"]
        
        AgentCore -.->|implements| ProviderSwitcher
        AgentCore -.->|implements| DoctorChecker
        AgentCore -.->|implements| ContextUsageReporter
    end
    
    EngineCore["core.Engine"]
    
    EngineCore -->|uses| PlatformCore
    EngineCore -->|uses| AgentCore
    EngineCore -.->|type-asserts| CardSender
    EngineCore -.->|type-asserts| ProviderSwitcher
```

**Sources:** [CLAUDE.md:48-61](), [AGENTS.md:49-61](), [changelogs/v1.3.3-beta.5.md:32-33]()

## Core Platform Interface

Platforms must implement the `core.Platform` interface to receive messages and send replies. The Engine calls these methods during the message processing pipeline.

| Method | Purpose | Called When |
|--------|---------|-------------|
| `Name() string` | Return platform identifier | Engine logging, session keys |
| `Start(handler MessageHandler) error` | Initialize connection, register callbacks | Engine startup |
| `Reply(ctx, rctx, content) error` | Send reply to original message | Agent produces response |
| `Send(ctx, rctx, content) error` | Send new message to chat | Cron jobs, relay forwarding |
| `Stop() error` | Cleanup resources | Engine shutdown |

**Sources:** [CLAUDE.md:48-50](), [AGENTS.md:49-51]()

### Reply Context Pattern

The `replyCtx` (rctx) parameter is an opaque platform-specific type that carries routing information. Platforms define their own struct and use type assertions to recover it. For example, Feishu uses this to handle `open_id` and `message_id` for threading.

```mermaid
graph LR
    Message["User Message<br/>from Platform"] --> Handler["core.MessageHandler"]
    Handler --> ProcessingCtx["replyCtx (opaque type)"]
    ProcessingCtx --> Reply["Platform.Reply(ctx, rctx, content)"]
    Reply --> TypeAssert["rc := rctx.(PlatformSpecificCtx)"]
    TypeAssert --> SendAPI["Platform API Call"]
```

**Sources:** [CLAUDE.md:48-54](), [CHANGELOG.md:13-19]()

## Core Agent Interface

Agents must implement the `core.Agent` interface to manage sessions and process messages. The Engine calls these methods to orchestrate conversation state.

| Method | Purpose | Called When |
|--------|---------|-------------|
| `Name() string` | Return agent identifier | Engine logging |
| `StartSession(ctx, sessionID) (AgentSession, error)` | Create subprocess/connection | User sends first message in session |
| `Stop() error` | Cleanup resources | Engine shutdown |

**Sources:** [CLAUDE.md:51-52](), [AGENTS.md:52-53]()

### AgentSession Interface
The `AgentSession` represents a running bidirectional session.
| Method | Purpose |
|--------|---------|
| `Send(content) error` | Forward user text/files to the agent process |
| `RespondPermission(perm) error` | Send user approval/denial for a tool call |
| `Events() <-chan Event` | Stream of agent outputs (text, tool calls, status) |

**Sources:** [CLAUDE.md:53-53](), [AGENTS.md:53-53]()

## Development Workflow & Rules

### Core Design Principles
1. **No Hardcoding**: The `core/` package must remain agnostic of specific agents or platforms. Use interfaces and capability checks. [CLAUDE.md:64-74]()
2. **Registry Pattern**: Agents and platforms register in `init()` functions using `core.RegisterAgent()` and `core.RegisterPlatform()`. [CLAUDE.md:38-39]()
3. **i18n**: All user-facing strings must go through `core/i18n.go` using `e.i18n.T()`. [CLAUDE.md:131-136]()
4. **Structured Logging**: Use `slog` for all runtime logs; never use `fmt.Printf`. [CLAUDE.md:121-122]()

### Contribution Guidelines
- **Testing**: All new features must include unit tests. Bug fixes MUST include a regression test in the same PR. [AGENTS.md:149-157]()
- **Critical User Journeys (CUJ)**: Changes to `core/engine.go` or `core/session.go` should run `go test ./core/ -run TestCUJ`. [AGENTS.md:158-161]()
- **Build Tags**: Use build tags (e.g., `//go:build !no_feishu`) to allow selective compilation via the Makefile. [Makefile:24-34](), [CLAUDE.md:176-180]()

**Sources:** [CLAUDE.md:1-185](), [AGENTS.md:1-176](), [Makefile:23-68]()

---


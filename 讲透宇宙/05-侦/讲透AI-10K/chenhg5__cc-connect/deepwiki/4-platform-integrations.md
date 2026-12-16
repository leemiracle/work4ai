<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 4 Platform Integrations · fetched 2026-11-19 -->

# Platform Integrations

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



This page covers the platform integration architecture in `cc-connect`: the `core.Platform` interface contract, the self-registration pattern, connection methods, and shared implementation concepts. `cc-connect` supports a wide array of messaging platforms categorized by their connection requirements and authentication methods.

For platform-specific setup and implementation details, see the child pages:
- [Feishu (Lark)](#4.1) — WebSocket connection, message types, and interactive cards.
- [Telegram](#4.2) — Long polling, inline keyboards, and Markdown-to-HTML.
- [DingTalk](#4.3) — Stream SDK integration and markdown preprocessing.
- [QQ and QQ Bot](#4.4) — Official Bot API v2 and OneBot v11 (WebSocket).
- [Other Platforms](#4.5) — Slack, Discord, LINE, WeChat Work (WeCom), Matrix, and personal WeChat.

---

## The `core.Platform` Interface

Every platform adapter must satisfy the `Platform` interface. This unified interface allows the `core.Engine` to interact with diverse messaging services without platform-specific logic in the routing core.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Name` | `() string` | Returns the platform's registered name (e.g. `"slack"`, `"feishu"`) |
| `Start` | `(handler MessageHandler) error` | Opens the connection and begins receiving messages; calls `handler` for each event |
| `Reply` | `(ctx, replyCtx any, content string) error` | Responds in the same thread/conversation as the triggering message |
| `Send` | `(ctx, replyCtx any, content string) error` | Sends a new message; used for proactive delivery (e.g., cron/timer) |
| `Stop` | `() error` | Tears down the connection cleanly |

**Sources:** [core/interfaces.go:9-16](), [core/engine.go:141-150]()

---

## Registration Pattern

All platform adapters register themselves via an `init()` function using `core.RegisterPlatform`. The system uses a factory pattern to instantiate platforms based on the `config.toml` definitions.

**Registration and Initialization Flow**

```mermaid
sequenceDiagram
    participant "cmd/cc-connect" as Main_Binary
    participant "platform/feishu" as Feishu_Adapter
    participant "core/registry" as Registry_Entity
    participant "core/engine" as Engine_Entity

    Main_Binary->>"Feishu_Adapter": Blank import triggers init()
    "Feishu_Adapter"->>"core/registry": RegisterPlatform("feishu", New)
    "core/registry"->>"core/registry": platformFactories["feishu"] = New
    Main_Binary->>"core/engine": NewEngine(config)
    "core/engine"->>"core/registry": CreatePlatform("feishu", opts)
    "core/registry"->>"Feishu_Adapter": Calls New(opts)
    "Feishu_Adapter"->>"core/engine": Returns core.Platform
    "core/engine"->>"Feishu_Adapter": Start(messageHandler)
```

**Sources:** [CLAUDE.md:38-40](), [AGENTS.md:39-41]()

---

## Shared Implementation Concepts

### Optional Capability Interfaces
Platforms can opt-in to advanced features by implementing additional interfaces defined in `core/interfaces.go`:
- **`ReplyContextReconstructor`**: Recreates a `replyCtx` from a `sessionKey`, enabling cron jobs to send messages without an incoming trigger [core/interfaces.go:24-26]().
- **`MessageRecallDetector`**: Checks if the message targeted by a reply was deleted/recalled [core/interfaces.go:44-48]().
- **`FormattingInstructionProvider`**: Provides platform-specific formatting rules (e.g., Slack mrkdwn) to the agent's system prompt [core/interfaces.go:67-72]().
- **`CronReplyTargetResolver`**: Maps logical session keys to specific execution-time targets, such as a new thread [core/interfaces.go:50-59]().

### Restart Notifications
The `Engine` manages a `PendingRestartNotify` mechanism. If a platform is not ready immediately after a `/restart` command (common for async-recoverable platforms like Telegram or Discord), the engine queues the notification and dispatches it via `OnPlatformReady` [core/engine.go:136-165](), [CHANGELOG.md:22-22]().

### Language Detection
Platforms often trigger `I18n.DetectAndSet` upon receiving a message. This automatically switches the session language based on user input (Chinese, Japanese, Spanish, or English) [core/i18n.go:90-120]().

---

## Connection Methods

`cc-connect` categorizes platforms by how they receive events.

| Connection Type | Platforms | Implementation Detail |
|-----------------|-----------|------------------------|
| **WebSocket / Stream** | Slack (Socket Mode), DingTalk (Stream), Feishu, cloud_web | NAT-friendly; maintains a persistent connection [CHANGELOG.md:8-8](), [core/interfaces.go:102-105]() |
| **HTTP Webhook**| WeCom, LINE, MAX, Feishu (Optional) | Requires public IP/Domain; uses webhook delivery mode [changelogs/v1.3.3.md:107-108]() |
| **Long Polling**| Telegram | NAT-friendly; periodically polls the platform API for updates |

**Platform Architecture to Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["End User"]
        Group["Group Chat / Thread"]
        Files["Attachments (Images/Audio)"]
    end

    subgraph "Code Entity Space"
        PI["core.Platform (Interface)"]
        RC["ReplyContextReconstructor (Interface)"]
        MRD["MessageRecallDetector (Interface)"]
        I18N["core.I18n (Language Manager)"]
        
        FS["platform/feishu"]
        TG["platform/telegram"]
        DT["platform/dingtalk"]
    end

    User -- "Sends Message" --> I18N
    Group -- "Reconstructed by" --> RC
    Files -- "Detected by" --> MRD
    FS -- "Implements" --> PI
    TG -- "Implements" --> PI
    DT -- "Implements" --> PI
    PI -- "Triggers" --> I18N
```

**Sources:** [core/interfaces.go:9-59](), [core/i18n.go:27-32](), [core/engine.go:141-150]()

---

## Supported Platforms Overview

The following table lists major supported platforms and their capabilities.

| Platform | Key Features | Primary Auth |
|----------|--------------|--------------|
| **Feishu** | Native Audio/Video, Rich Cards, Mention Map [CHANGELOG.md:13-13]() | `app_id`, `app_secret` |
| **Telegram** | Long Polling, Markdown-to-HTML, Progress Style [changelogs/v1.3.3-beta.5.md:65-67]() | `bot_token` |
| **DingTalk** | Stream SDK, @mentions, Reaction Emoji [changelogs/v1.3.3-beta.5.md:24-25]() | `client_id`, `client_secret` |
| **QQ Bot** | Inline Keyboards, Official API v2 [changelogs/v1.3.3-beta.5.md:19-19]() | `bot_id`, `bot_token` |
| **cloud_web** | Self-hosted IM Gateway (v1 protocol) [CHANGELOG.md:8-8]() | `gateway_token` |

For details on each individual adapter's implementation, see the child pages: 
- [Feishu (Lark)](#4.1)
- [Telegram](#4.2)
- [DingTalk](#4.3)
- [QQ and QQ Bot](#4.4)
- [Other Platforms](#4.5) (Slack, Discord, LINE, WeCom, Matrix, cloud_web)

**Sources:** [Makefile:39-39](), [changelogs/v1.3.3.md:19-22](), [CHANGELOG.md:8-8]()

---


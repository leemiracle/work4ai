<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 9 Notifications and Observability · fetched 2026-11-19 -->

# Notifications and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/notifications/__tests__/index.test.ts](src/notifications/__tests__/index.test.ts)
- [src/notifications/__tests__/verbosity.test.ts](src/notifications/__tests__/verbosity.test.ts)
- [src/notifications/config.ts](src/notifications/config.ts)
- [src/notifications/index.ts](src/notifications/index.ts)
- [src/notifications/types.ts](src/notifications/types.ts)
- [src/openclaw/index.ts](src/openclaw/index.ts)
- [src/utils/__tests__/dep-versions.test.ts](src/utils/__tests__/dep-versions.test.ts)

</details>



This page provides a high-level overview of the notification and observability subsystem in oh-my-codex. The system handles lifecycle notifications across multiple messaging platforms, integrates with tmux for environment context, and supports external bridges like OpenClaw for bidirectional messaging.

As a parent page, this section introduces core concepts and points to detailed child pages for specific implementations:
- For platform configurations, webhooks, templating, and dispatch logic, see [Notification Dispatcher](#9.1).
- For tmux session/pane detection, capture utilities, and status reporting, see [tmux Detection and Session Status](#9.2).
- For OpenClaw gateway integration, reply listeners, and external messaging, see [OpenClaw and External Integrations](#9.3).

---

## Notification Pipeline Overview

The notification subsystem triggers structured alerts on session lifecycle events such as starts, stops, idle timeouts, and user prompts [src/notifications/types.ts:10-15](). The central entry point `notifyLifecycle` coordinates configuration evaluation, payload enrichment, and multi-platform dispatch [src/notifications/index.ts:206-240]().

```mermaid
graph TB
    subgraph "Event Triggering"
        Event["NotificationEvent<br/>src/notifications/types.ts"] --> Notify["notifyLifecycle()<br/>src/notifications/index.ts"]
    end
    subgraph "Dispatch Plane"
        Notify --> Dispatch["dispatchNotifications()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> Discord["sendDiscord()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> Telegram["sendTelegram()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> OpenClaw["wakeOpenClaw()<br/>src/openclaw/index.ts"]
    end
```
Sources: [src/notifications/index.ts:206-240](), [src/notifications/types.ts:10-15](), [src/notifications/dispatcher.ts:106-291]()

For details on platform configurations, verbosity filtering, and event routing, see [Notification Dispatcher](#9.1).

Sources: [src/notifications/config.ts:123-182](), [src/notifications/types.ts:1-265]()

---

## tmux Detection and Context Enrichment

To provide operational context in alerts, the observability layer interacts directly with `tmux` sessions [src/notifications/tmux.ts:49-55](). It resolves current session names and pane IDs, captures recent output panes, and strips terminal control codes or UI chrome to produce clean notification text [src/notifications/tmux.ts:14-49]().

```mermaid
graph LR
    subgraph "tmux Environment"
        Sess["getCurrentTmuxSession()<br/>src/notifications/tmux.ts"] --> Pane["getCurrentTmuxPaneId()<br/>src/notifications/tmux.ts"]
        Pane --> Cap["captureTmuxPane()<br/>src/notifications/tmux.ts"]
    end
    subgraph "Sanitization"
        Cap --> Sanit["sanitizeTmuxAlertText()<br/>src/notifications/tmux.ts"]
        Sanit --> Tail["parseTmuxTail()<br/>src/notifications/formatter.ts"]
    end
```
Sources: [src/notifications/tmux.ts:14-55](), [src/notifications/formatter.ts:148-148]()

For details on session registry management, liveness checks, and pane tracking, see [tmux Detection and Session Status](#9.2).

Sources: [src/notifications/tmux.ts:1-200](), [src/notifications/session-registry.ts:1-76]()

---

## External Integrations and Reply Routing

External services integrate through the OpenClaw gateway subsystem [src/openclaw/index.ts:76-175](). The system supports webhook command patterns and background pollers (such as the reply listener daemon) that ingest messaging platform responses and route them back into active terminal panes [src/notifications/reply-listener.ts:1-84]().

For details on OpenClaw gateway configuration, command interpolation, and bidirectional messaging flows, see [OpenClaw and External Integrations](#9.3).

Sources: [src/openclaw/index.ts:1-175](), [src/notifications/reply-listener.ts:1-84]()

---


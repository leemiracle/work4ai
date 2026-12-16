<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 16 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/views/agents/components/tabs/integrations-tab.test.tsx](packages/views/agents/components/tabs/integrations-tab.test.tsx)
- [packages/views/agents/components/tabs/integrations-tab.tsx](packages/views/agents/components/tabs/integrations-tab.tsx)
- [packages/views/settings/components/slack-tab.tsx](packages/views/settings/components/slack-tab.tsx)
- [packages/views/settings/components/wecom-mark.tsx](packages/views/settings/components/wecom-mark.tsx)
- [packages/views/settings/components/wecom-tab.test.tsx](packages/views/settings/components/wecom-tab.test.tsx)
- [packages/views/settings/components/wecom-tab.tsx](packages/views/settings/components/wecom-tab.tsx)
- [server/internal/handler/wecom_web.go](server/internal/handler/wecom_web.go)
- [server/internal/handler/wecom_web_test.go](server/internal/handler/wecom_web_test.go)
- [server/internal/integrations/wecom/installation.go](server/internal/integrations/wecom/installation.go)
- [server/internal/service/object_cleanup_claim_test.go](server/internal/service/object_cleanup_claim_test.go)
- [server/internal/service/runtime_health_gate_test.go](server/internal/service/runtime_health_gate_test.go)
- [server/pkg/db/generated/channel.sql.go](server/pkg/db/generated/channel.sql.go)
- [server/pkg/db/generated/source_context.sql.go](server/pkg/db/generated/source_context.sql.go)
- [server/pkg/db/queries/channel.sql](server/pkg/db/queries/channel.sql)
- [server/pkg/db/queries/source_context.sql](server/pkg/db/queries/source_context.sql)

</details>



## Purpose and Scope

This page provides a high-level overview of external integrations in Multica, spanning real-time chat channels (Lark/Feishu, Slack, WeCom, DingTalk, and Telegram) and developer platforms like GitHub. These integrations bridge external communications and version control workflows with Multica's AI-native project management engine.

Because this is a parent page, it summarizes core architecture and high-level workflows. Detailed implementations, setup guides, and internal mechanics are documented in the child pages:
- [Channel Engine Architecture](#16.1)
- [Platform-Specific Integration Setup](#16.2)
- [GitHub Integration](#16.3)

Sources:
- `server/internal/integrations/channel/engine/router.go:35-60`()
- `server/internal/handler/github.go:56-139`()

---

## Chat Channel Architecture and Engine

Multica uses a channel-agnostic **Channel Engine** (`server/internal/integrations/channel/engine/`) to ingest and process messages from external messaging platforms. The `engine.Supervisor` manages platform connection leases and WebSocket lifecycles [server/internal/integrations/channel/engine/supervisor.go:22-104](), while the `engine.Router` executes a standardized inbound pipeline: installation routing, deduplication, identity resolution, session binding, and task triggering [server/internal/integrations/channel/engine/router.go:35-59]().

The `engine.Router` is designed to be platform-agnostic. When a message arrives, a platform-specific `ResolverSet` is registered with the `Router` [server/internal/integrations/channel/engine/router.go:147-148](). This `ResolverSet` handles the translation of platform payloads into a `channel.InboundMessage` and then routes it through a common pipeline [server/internal/integrations/channel/engine/router.go:21-30](). This design ensures that adding new platforms only requires implementing a new `ResolverSet` rather than modifying the core `Router` logic [server/internal/integrations/channel/engine/router.go:32-35]().

### Natural Language to Code Mapping: Chat Inbound Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserMsg["Chat Message: '@Mika review MUL-123'"]
    end

    subgraph "External Platforms"
        Lark["Lark / Feishu"]
        Slack["Slack Socket Mode"]
        WeCom["WeCom / DingTalk"]
        DingTalk["DingTalk"]
        Telegram["Telegram"]
    end

    subgraph "Code Entity Space (Backend)"
        InboundMsg["channel.InboundMessage\nserver/internal/integrations/channel/message.go"]
        Supervisor["engine.Supervisor\nserver/internal/integrations/channel/engine/supervisor.go"]
        Router["engine.Router\nserver/internal/integrations/channel/engine/router.go"]
        ResolverSet["engine.ResolverSet\nserver/internal/integrations/channel/engine/resolvers.go"]
        SessionBinder["engine.SessionBinder\nserver/internal/integrations/channel/engine/resolvers.go"]
        ChatSession["engine.ChatSession\nserver/internal/integrations/channel/engine/session.go"]
        DBQueries["db.Queries\nserver/pkg/db/generated/channel.sql.go"]
    end

    UserMsg --> Lark
    UserMsg --> Slack
    UserMsg --> WeCom
    UserMsg --> DingTalk
    UserMsg --> Telegram
    
    Lark -- "Translates to" --> InboundMsg
    Slack -- "Translates to" --> InboundMsg
    WeCom -- "Translates to" --> InboundMsg
    DingTalk -- "Translates to" --> InboundMsg
    Telegram -- "Translates to" --> InboundMsg
    
    InboundMsg --> Supervisor
    Supervisor --> Router
    Router -- "Routes by channel.Type" --> ResolverSet
    ResolverSet -- "Uses" --> SessionBinder
    SessionBinder -- "Manages" --> ChatSession
    ChatSession -- "Persists via" --> DBQueries
```

Sources:
- `server/internal/integrations/channel/engine/router.go:35-60`()
- `server/internal/integrations/channel/engine/supervisor.go:22-104`()
- `server/internal/integrations/channel/engine/session.go:22-35`()
- `server/internal/integrations/channel/engine/router.go:21-35`()
- `server/internal/integrations/channel/engine/router.go:147-148`()
- `server/internal/integrations/channel/engine/resolvers.go:15-18`()

For deep dives into batching, debouncing, session continuity, and issue linking, see [Channel Engine Architecture](#16.1).

---

## Platform-Specific Integration Setup

Each chat platform implements platform adapters that map native events into normalized `channel.InboundMessage` structs. Supported platforms include:
- **Lark / Feishu**: Uses a `feishuInstallationResolver` to resolve installations [server/internal/integrations/lark/feishu_resolvers.go:70-92](), a `feishuIdentityResolver` for sender identity [server/internal/integrations/lark/feishu_resolvers.go:96-117](), and a `feishuDeduper` for deduplication [server/internal/integrations/lark/feishu_resolvers.go:121-153](). It also includes a registration service, WebSocket frame decoder, and outbound/outcome replier.
- **Slack**: Employs an `installationResolver` [server/internal/integrations/slack/resolvers.go:145-161](), `identityResolver` [server/internal/integrations/slack/resolvers.go:163-184](), and `deduper` [server/internal/integrations/slack/resolvers.go:186-217]() for its pipeline stages. It supports Socket Mode, slash commands, and media ingest.
- **WeCom**: Manages installations via `InstallationService` [server/internal/integrations/wecom/installation.go:52-123]() which handles secret encryption and credential probing. It includes a WebSocket sender and relay for outbound messages and media handling. The `RegisterWecomBYO` handler [server/internal/handler/wecom_web.go:127-182]() allows administrators to register a user-supplied WeCom smart-bot.
- **DingTalk**: Integrates with agent groups and provides connection labels [packages/views/agents/components/tabs/integrations-tab.tsx:21-25]().
- **Telegram**: Handles installations and provides a bind button [packages/views/agents/components/tabs/integrations-tab.tsx:29-30]().

Workspaces manage these connections and platform-specific settings through the UI settings panels, such as `IntegrationsTab` [packages/views/agents/components/tabs/integrations-tab.tsx:46-443]() for agents and `SlackTab` [packages/views/settings/components/slack-tab.tsx:50-596]() or `WecomTab` [packages/views/settings/components/wecom-tab.tsx:52-591]() for workspace settings.

For platform registration steps, credentials configuration, and UI tabs setup, see [Platform-Specific Integration Setup](#16.2).

Sources:
- `server/internal/integrations/lark/feishu_resolvers.go:47-66`()
- `server/internal/integrations/slack/resolvers.go:32-53`()
- `server/internal/integrations/lark/feishu_resolvers.go:70-92`()
- `server/internal/integrations/lark/feishu_resolvers.go:96-117`()
- `server/internal/integrations/lark/feishu_resolvers.go:121-153`()
- `server/internal/integrations/slack/resolvers.go:145-161`()
- `server/internal/integrations/slack/resolvers.go:163-184`()
- `server/internal/integrations/slack/resolvers.go:186-217`()
- `server/internal/integrations/wecom/installation.go:52-123`()
- `server/internal/handler/wecom_web.go:127-182`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:21-25`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:29-30`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:46-444`()
- `packages/views/settings/components/slack-tab.tsx:50-597`()
- `packages/views/settings/components/wecom-tab.tsx:52-592`()

---

## GitHub Integration

The GitHub integration connects repositories to Multica workspaces via GitHub App webhooks and authenticated API snapshots (`server/internal/handler/github.go`) [server/internal/handler/github.go:56-139](). It automatically links pull requests to issues based on identifiers in branch names, titles, or closing keywords (e.g., `Closes MUL-123`) [server/internal/handler/github_test.go:85-154]().

### Natural Language to Code Mapping: GitHub PR Sync

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        CommitMsg["PR Title: 'MUL-123 Fix login redirect'"]
        CloseIntent["PR Body: 'Closes MUL-123'"]
    end

    subgraph "GitHub Webhook"
        WebhookEvt["github.WebhookHandler\nserver/internal/handler/github.go"]
    end

    subgraph "Code Entity Space (Backend)"
        PullReqDB["db.GithubPullRequest\nserver/pkg/db/generated/github.sql.go"]
        IssuePullRequestLink["db.IssuePullRequest\nserver/pkg/db/queries/github.sql"]
        GhSnapshotRefresh["ghsnapshot.Refresh\nserver/internal/service/ghsnapshot.go"]
        RepoConfig["db.VCSConfig\nserver/pkg/db/generated/vcs.sql.go"]
    end

    CommitMsg --> WebhookEvt
    CloseIntent --> WebhookEvt
    
    WebhookEvt -- "Parses & Stores" --> PullReqDB
    WebhookEvt -- "Links to" --> IssuePullRequestLink
    PullReqDB -- "Triggers" --> GhSnapshotRefresh
    RepoConfig -- "Configures" --> WebhookEvt
```

Sources:
- `server/internal/handler/github.go:65-139`()
- `server/pkg/db/queries/github.sql:82-162`()
- `server/internal/handler/github_test.go:85-154`()
- `server/pkg/db/generated/github.sql.go:1-3501`() (example of generated DB types)
- `server/pkg/db/generated/vcs.sql.go:1-3501`() (example of generated DB types)
- `server/internal/service/ghsnapshot.go:1-100`() (example of snapshot service)

For details on webhook handling, PR status mapping, auto-linking rules, and repository configurations, see [GitHub Integration](#16.3).

---

## Child Pages

- [Channel Engine Architecture](#16.1) — Details on `engine.Supervisor`, `engine.Router`, deduplication, message batching, and session continuity.
- [Platform-Specific Integration Setup](#16.2) — Setup guides for Lark, Slack, WeCom, DingTalk, Telegram, and frontend settings tabs.
- [GitHub Integration](#16.3) — In-depth guide on webhook processing, PR status syncing, CI rollup snapshots, and close-intent rules.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 6 External Integrations · fetched 2026-11-16 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentmail/templates.ts](src/agentmail/templates.ts)
- [src/commands/templates.ts](src/commands/templates.ts)
- [src/github/handlers.ts](src/github/handlers.ts)
- [src/github/index.ts](src/github/index.ts)
- [src/github/mentions-aliases.test.ts](src/github/mentions-aliases.test.ts)
- [src/github/mentions.test.ts](src/github/mentions.test.ts)
- [src/github/mentions.ts](src/github/mentions.ts)
- [src/github/templates.ts](src/github/templates.ts)
- [src/github/types.ts](src/github/types.ts)
- [src/gitlab/handlers.ts](src/gitlab/handlers.ts)
- [src/gitlab/templates.ts](src/gitlab/templates.ts)
- [src/linear/outbound.ts](src/linear/outbound.ts)
- [src/linear/sync.ts](src/linear/sync.ts)
- [src/linear/templates.ts](src/linear/templates.ts)
- [src/linear/webhook.ts](src/linear/webhook.ts)
- [src/slack/HEURISTICS.md](src/slack/HEURISTICS.md)
- [src/slack/actions.ts](src/slack/actions.ts)
- [src/slack/assistant.ts](src/slack/assistant.ts)
- [src/slack/handlers.test.ts](src/slack/handlers.test.ts)
- [src/slack/handlers.ts](src/slack/handlers.ts)
- [src/slack/router.ts](src/slack/router.ts)
- [src/slack/thread-buffer.ts](src/slack/thread-buffer.ts)
- [src/tests/context-key-db.test.ts](src/tests/context-key-db.test.ts)
- [src/tests/github-event-filter.test.ts](src/tests/github-event-filter.test.ts)
- [src/tests/github-event-labels.test.ts](src/tests/github-event-labels.test.ts)
- [src/tests/github-handlers-inline-comments.test.ts](src/tests/github-handlers-inline-comments.test.ts)
- [src/tests/linear-outbound-sync.test.ts](src/tests/linear-outbound-sync.test.ts)
- [src/tests/linear-webhook.test.ts](src/tests/linear-webhook.test.ts)
- [src/tests/mcp-tools-user.test.ts](src/tests/mcp-tools-user.test.ts)
- [src/tests/send-task-requested-by.test.ts](src/tests/send-task-requested-by.test.ts)
- [src/tests/slack-assistant-comention-production.test.ts](src/tests/slack-assistant-comention-production.test.ts)
- [src/tests/slack-assistant-comention.test.ts](src/tests/slack-assistant-comention.test.ts)
- [src/tests/slack-router-require-mention.test.ts](src/tests/slack-router-require-mention.test.ts)
- [src/tests/slack-router.test.ts](src/tests/slack-router.test.ts)
- [src/tests/tool-call-progress.test.ts](src/tests/tool-call-progress.test.ts)
- [src/tests/workflow-hitl-routing.test.ts](src/tests/workflow-hitl-routing.test.ts)
- [src/tools/manage-user.ts](src/tools/manage-user.ts)
- [src/tools/resolve-user.ts](src/tools/resolve-user.ts)
- [thoughts/shared/plans/2026-01-13-github-assignment-handling.md](thoughts/shared/plans/2026-01-13-github-assignment-handling.md)
- [thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md](thoughts/taras/plans/2026-03-19-ticket-tracker-linear-integration.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the agent-swarm platform's integrations with external systems, specifically Slack, GitHub, GitLab, Jira, and Linear. It explains how external events from these platforms translate into internal tasks, how agents interact with these platforms through MCP tools, and the bidirectional communication patterns employed.

For detailed setup and technical implementation, see the following child pages:
- [Slack Integration](#6.1) — App setup, event handling, and mention heuristics.
- [GitHub Integration](#6.2) — Webhook handling, event-to-task translation, and identity resolution.
- [GitHub Workflow Commands](#6.3) — Agent commands for PR review and issue implementation.
- [GitLab, Jira, and Linear Integrations](#6.4) — Tracker abstractions and bidirectional sync.

## Integration Architecture

The platform integrates with external systems through two primary mechanisms: **webhook event ingestion** (Inbound) and **tool-based actions** (Outbound).

### Cross-Platform Event Flow

```mermaid
graph TB
    subgraph "External Platforms"
        Slack["Slack Workspace"]
        GitHub["GitHub App"]
        Linear["Linear Webhooks"]
        GitLab["GitLab Webhooks"]
    end
    
    subgraph "Ingress Layer"
        SlackSocket["Bolt Socket Mode<br/>src/slack/app.ts"]
        HttpApi["HTTP API Handlers<br/>src/be/handlers/"]
    end
    
    subgraph "Processing & Routing"
        SlackRouter["src/slack/router.ts<br/>routeMessage()"]
        GitHubHandlers["src/github/handlers.ts<br/>handlePullRequest()"]
        LinearSync["src/linear/sync.ts<br/>handleAgentSessionEvent()"]
    end
    
    subgraph "Task & Inbox"
        Inbox["InboxMessage<br/>(Lead Agent Only)"]
        TaskDB["AgentTask<br/>source: slack | github | linear"]
    end
    
    Slack -->|Socket| SlackSocket
    GitHub -->|POST /api/github/webhook| HttpApi
    Linear -->|POST /api/linear/webhook| HttpApi
    GitLab -->|POST /api/gitlab/webhook| HttpApi
    
    SlackSocket --> SlackRouter
    HttpApi --> GitHubHandlers
    HttpApi --> LinearSync
    
    SlackRouter --> Inbox
    GitHubHandlers --> TaskDB
    LinearSync --> TaskDB
```

**Sources:** [src/github/handlers.ts:1-50](), [src/linear/sync.ts:184-200](), [src/slack/handlers.ts:1-24](), [src/be/db.ts:1-12]()

## Slack Integration Overview

The Slack integration handles real-time communication via Bolt's Socket Mode. It supports direct messages, channel mentions, and an "Assistant" mode for human-in-the-loop interactions.

### Event Handling and Identity
- **User Filtering**: The system can restrict access based on email domains or specific Slack User IDs [src/slack/handlers.ts:55-89]().
- **Mention Heuristics**: Logic in `src/slack/router.ts` determines if the bot is the intended recipient of a message, filtering out mentions of other bots [src/slack/assistant.ts:91-101]().
- **Thread Buffering**: To prevent race conditions during rapid messaging, follow-up messages are buffered before being processed as tasks [src/slack/handlers.ts:22](), [src/slack/assistant.ts:118-122]().

For details, see [Slack Integration](#6.1).

## GitHub Integration Overview

The GitHub integration monitors repository activity via a GitHub App. It responds to mentions, assignments, and review requests.

### Event Triggers and Deduplication
- **Task Creation**: Handlers in `src/github/handlers.ts` translate PR, Issue, and Comment events into `AgentTask` records [src/github/handlers.ts:201-230]().
- **Identity Resolution**: The system maps GitHub logins to internal user IDs, tracking "unmapped" users for administrator triage [src/github/handlers.ts:174-196]().
- **Deduplication**: An in-memory cache prevents processing the same webhook delivery multiple times within a 60-second window [src/github/handlers.ts:126-142]().

For details, see [GitHub Integration](#6.2) and [GitHub Workflow Commands](#6.3).

## Linear, Jira, and GitLab Overview

The platform provides a unified "Tracker" abstraction for ticketing systems, allowing agents to sync progress back to the original source.

### Linear Bidirectional Sync
- **Agent Sessions**: Linear integration uses the `AgentSession` GraphQL entity to show real-time agent "thoughts" and "actions" directly in the Linear UI [src/linear/sync.ts:39-67]().
- **Outbound Sync**: The `initLinearOutboundSync` function subscribes to the internal `workflowEventBus` to push task progress, completion, and failures back to Linear [src/linear/outbound.ts:11-21]().
- **Gating**: The system uses a "Swarm Ready" label check to determine which Linear issues should be ingested as tasks [src/linear/gate.ts:9-13]().

### GitLab and Jira
- **GitLab**: Processes webhook events for issues and merge requests, similar to the GitHub flow [src/gitlab/handlers.ts:1-50]().
- **Jira**: Supports OAuth-based synchronization and issue tracking.

For details, see [GitLab, Jira, and Linear Integrations](#6.4).

## External Integration Entities

The following table maps natural language concepts to the specific code entities that manage them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Slack Assistant** | `createAssistant()` | [src/slack/assistant.ts:19]() |
| **GitHub Event Types** | `GitHubWebhookEvent` | [src/github/types.ts:1]() |
| **Linear Activity** | `postAgentActivity()` | [src/linear/sync.ts:62]() |
| **Identity Mapping** | `resolveGitHubSender()` | [src/github/handlers.ts:174]() |
| **Context Keys** | `githubContextKey()`, `slackContextKey()` | [src/tasks/context-key.ts:1]() |

### System-to-Code Mapping

```mermaid
classDiagram
    class ExternalEvent {
        +String source
        +String externalId
    }
    class GitHubHandler {
        +handlePullRequest()
        +handleIssue()
    }
    class SlackRouter {
        +routeMessage()
        +extractTaskFromMessage()
    }
    class LinearSync {
        +handleAgentSessionEvent()
        +postAgentActivity()
    }
    class TaskSystem {
        +createTaskWithSiblingAwareness()
    }

    ExternalEvent --> GitHubHandler : "src/github/handlers.ts"
    ExternalEvent --> SlackRouter : "src/slack/router.ts"
    ExternalEvent --> LinearSync : "src/linear/sync.ts"
    
    GitHubHandler --> TaskSystem : "createTask"
    SlackRouter --> TaskSystem : "createTask"
    LinearSync --> TaskSystem : "createTask"
```

**Sources:** [src/github/handlers.ts:201](), [src/slack/handlers.ts:18](), [src/linear/sync.ts:184](), [src/tasks/sibling-awareness.ts:1]()

---

**Next Steps:**
- Configure your Slack App credentials in `.env`.
- Install the GitHub App on your target repositories.
- Set up Linear Webhooks and the "Swarm Ready" label.

---


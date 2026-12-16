<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 7 Webhooks and Event System · fetched 2026-11-13 -->

# Webhooks and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/comment_create.go](app/api/controller/pullreq/comment_create.go)
- [app/api/controller/pullreq/comment_delete.go](app/api/controller/pullreq/comment_delete.go)
- [app/api/controller/pullreq/comment_status.go](app/api/controller/pullreq/comment_status.go)
- [app/api/controller/pullreq/comment_update.go](app/api/controller/pullreq/comment_update.go)
- [app/api/controller/webhook/preprocessor.go](app/api/controller/webhook/preprocessor.go)
- [app/api/controller/webhook/repo_create.go](app/api/controller/webhook/repo_create.go)
- [app/api/controller/webhook/repo_delete.go](app/api/controller/webhook/repo_delete.go)
- [app/api/controller/webhook/repo_update.go](app/api/controller/webhook/repo_update.go)
- [app/api/controller/webhook/space_create.go](app/api/controller/webhook/space_create.go)
- [app/api/controller/webhook/space_delete.go](app/api/controller/webhook/space_delete.go)
- [app/api/controller/webhook/space_update.go](app/api/controller/webhook/space_update.go)
- [app/api/handler/webhook/repo_create.go](app/api/handler/webhook/repo_create.go)
- [app/api/handler/webhook/repo_update.go](app/api/handler/webhook/repo_update.go)
- [app/api/handler/webhook/space_create.go](app/api/handler/webhook/space_create.go)
- [app/api/handler/webhook/space_update.go](app/api/handler/webhook/space_update.go)
- [app/events/mergequeue/events.go](app/events/mergequeue/events.go)
- [app/services/mergequeue/mq_checks.go](app/services/mergequeue/mq_checks.go)
- [app/services/migrate/webhook.go](app/services/migrate/webhook.go)
- [app/services/webhook/common.go](app/services/webhook/common.go)
- [app/services/webhook/common_test.go](app/services/webhook/common_test.go)
- [app/services/webhook/create.go](app/services/webhook/create.go)
- [app/services/webhook/delete.go](app/services/webhook/delete.go)
- [app/services/webhook/handler_branch.go](app/services/webhook/handler_branch.go)
- [app/services/webhook/handler_mergequeue.go](app/services/webhook/handler_mergequeue.go)
- [app/services/webhook/handler_pullreq.go](app/services/webhook/handler_pullreq.go)
- [app/services/webhook/handler_tag.go](app/services/webhook/handler_tag.go)
- [app/services/webhook/http_client.go](app/services/webhook/http_client.go)
- [app/services/webhook/http_client_test.go](app/services/webhook/http_client_test.go)
- [app/services/webhook/service.go](app/services/webhook/service.go)
- [app/services/webhook/trigger.go](app/services/webhook/trigger.go)
- [app/services/webhook/types.go](app/services/webhook/types.go)
- [app/services/webhook/types_test.go](app/services/webhook/types_test.go)
- [app/services/webhook/update.go](app/services/webhook/update.go)
- [app/services/webhook/wire.go](app/services/webhook/wire.go)
- [app/store/database/webhook.go](app/store/database/webhook.go)
- [git/enum/diff.go](git/enum/diff.go)
- [types/enum/webhook.go](types/enum/webhook.go)
- [types/webhook.go](types/webhook.go)

</details>



This document describes the webhook management system and the underlying event-driven architecture in Gitness. The webhook system allows external services to receive notifications when specific events occur in repositories or spaces. The event system provides asynchronous processing capabilities for long-running operations and real-time updates to connected clients.

---

## System Overview

The Gitness platform implements two complementary systems:

1.  **Webhook System**: Outbound HTTP notifications to external services when repository/space events occur.
2.  **Event System**: Internal event bus for asynchronous processing and real-time UI updates via Server-Sent Events (SSE).

### Architecture Bridge: Natural Language to Code Entities

The following diagram maps high-level concepts to the specific Go types and services that implement them.

Title: Webhook and Event Entity Mapping
```mermaid
graph TB
    subgraph "Event Infrastructure"
        Bus["events.ReaderFactory"]
        Trans["dbtx.Transactor"]
        SSE["sse.Streamer"]
    end
    
    subgraph "Webhook Core"
        Svc["webhook.Service"]
        Exec["webhook.WebhookExecutor"]
        Payloads["webhook.BaseSegment"]
    end
    
    subgraph "Storage Entities"
        WStore["store.WebhookStore"]
        EStore["store.WebhookExecutionStore"]
        WType["types.Webhook"]
        EType["types.WebhookExecution"]
    end
    
    Svc --> Exec
    Svc --> WStore
    Svc --> EStore
    Exec --> Payloads
    WStore -.-> WType
    EStore -.-> EType
    Bus --> Svc
    SSE --> Svc
```

**Sources**: [app/services/webhook/service.go:174-192](), [app/services/webhook/wire.go:42-91](), [types/webhook.go:25-50]()

---

## Webhook Management

The webhook system manages configuration and delivery of HTTP payloads to external endpoints. It supports repository-level, space-level, and registry-level scopes via the `WebhookParent` enum [types/enum/webhook.go:85-98]().

### Webhook Data Model and Storage
The system uses `WebhookStore` for configuration and `WebhookExecutionStore` for tracking delivery history.

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Webhook** | `types.Webhook` | Configuration including URL, secret, and triggers. [types/webhook.go:25-50]() |
| **Execution** | `types.WebhookExecution` | Result of a single delivery attempt including request/response. [types/webhook.go:133-146]() |
| **Trigger** | `enum.WebhookTrigger` | Enumeration of supported events (e.g., `branch_created`, `pullreq_merged`). [types/enum/webhook.go:151-190]() |

### Core Logic and Delivery
The `webhook.Service` processes internal events and translates them into external HTTP calls.

*   **Sanitization**: Validates URLs, secrets, and triggers before persistence. It enforces length limits and host restrictions. [app/services/webhook/create.go:35-83](), [app/services/webhook/common.go:32-39]()
*   **Execution**: The `WebhookExecutor` handles the actual HTTP POST, including HMAC signing and network security checks (blocking private IPs by default). [app/services/webhook/trigger.go:190-213]()
*   **Payloads**: Standardized segments (e.g., `BaseSegment`, `PullReqSegment`, `ReferenceSegment`) ensure consistent payload structures across different triggers. [app/services/webhook/types.go:38-82]()
*   **Retries**: Supports retriggering failed executions if the body was successfully captured. [app/services/webhook/trigger.go:149-187]()

For detailed management operations, see [Webhook Management](#7.1).

**Sources**: [app/services/webhook/service.go:174-192](), [app/services/webhook/trigger.go:78-147](), [app/store/database/webhook.go:47-74](), [app/services/webhook/types.go:31-35]()

---

## Event-Driven Architecture

Gitness uses a robust event framework to decouple synchronous API actions from long-running or side-effect heavy operations.

### Event Processing Flow
The following diagram illustrates how a code action (like creating a PR comment) flows through the internal event bus to reach external webhooks.

Title: Pull Request Comment Event Flow
```mermaid
graph LR
    subgraph "API Layer"
        CC["CommentCreate"]
    end

    subgraph "Event Bus"
        PR_Reader["pullreqevents.Reader"]
        PR_Created["enum.WebhookTriggerPullReqCommentCreated"]
    end

    subgraph "Webhook Service"
        HPR["handleEventPullReqCreated"]
        TW["triggerForEventWithPullReq"]
    end

    CC -->|reportCommentCreated| PR_Reader
    PR_Reader --> PR_Created
    PR_Created --> HPR
    HPR --> TW
```

### Event Consumption Patterns
*   **Event Readers**: The service initializes readers for Git, Pull Request, and Merge Queue events using `events.ReaderFactory`. [app/services/webhook/service.go:198-200]()
*   **Pull Request Events**: Actions like creating a comment trigger `reportCommentCreated`, which publishes an event consumed by the webhook service and SSE streamer. [app/api/controller/pullreq/comment_create.go:222-229]()
*   **Real-time Updates**: The `sse.Streamer` publishes events to the frontend to update UI state (e.g., `enum.SSETypePullReqUpdated`) without page refreshes. [app/api/controller/pullreq/comment_create.go:219-219]()

For technical details on the event bus and job scheduling, see [Event-Driven Architecture](#7.2).

**Sources**: [app/services/webhook/service.go:40-58](), [app/services/webhook/wire.go:42-65](), [app/api/controller/pullreq/comment_create.go:151-203](), [app/services/webhook/handler_pullreq.go:44-94]()

---

## Configuration and Security

The system is highly configurable to balance performance and security.

*   **Concurrency and Retries**: Controlled via `Config.Concurrency` and `Config.MaxRetries` to manage throughput and reliability. [app/services/webhook/service.go:52-53]()
*   **Network Security**: Configurable flags like `AllowPrivateNetwork`, `AllowLoopback`, and `AllowLinkLocal` prevent Server-Side Request Forgery (SSRF) attacks via webhooks. [app/services/webhook/service.go:54-56]()
*   **Secret Management**: Webhook secrets are encrypted using the system's `encrypt.Encrypter` before being stored in the database. [app/services/webhook/create.go:97-100]()
*   **Timeouts**: Individual webhook executions are limited to 10 seconds to prevent resource exhaustion. [app/services/webhook/trigger.go:41-43]()

**Sources**: [app/services/webhook/service.go:44-58](), [app/services/webhook/common.go:44-106](), [app/services/webhook/trigger.go:40-53]()

---


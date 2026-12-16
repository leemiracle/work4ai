<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 10 Records and Webhooks · fetched 2026-11-13 -->

# Records and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/record.go](controllers/record.go)
- [object/record.go](object/record.go)
- [object/webhook.go](object/webhook.go)
- [object/webhook_util.go](object/webhook_util.go)
- [routers/record.go](routers/record.go)

</details>



This document covers Casdoor's audit logging system (Records) and event-driven notification system (Webhooks). Records provide a comprehensive audit trail of all system activities, while Webhooks enable real-time notifications to external systems. Together, they form Casdoor's observability and integration capabilities.

This is a high-level overview. For detailed technical specifications, see the child pages:
- [Audit Records](#10.1) — Detail how system actions are logged, the record middleware, and the record list UI.
- [Webhook System](#10.2) — Cover webhook configuration, event-driven notifications, and utility functions.

## Records System

The Records system provides comprehensive audit logging for all activities within Casdoor. Each record captures detailed information about user actions, system events, and API calls for compliance and monitoring purposes.

### Record Structure

Records use the `Record` struct to capture audit information:

| Field | Type | Description |
|-------|------|-------------|
| `Id` | int | Auto-incremented primary key [object/record.go:50]() |
| `Owner` | string | Owner of the record, typically the organization [object/record.go:52]() |
| `Name` | string | Unique identifier for the record (generated ID) [object/record.go:53,134]() |
| `CreatedTime` | string | Timestamp when the action occurred [object/record.go:54,135]() |
| `Organization` | string | Organization context for the action [object/record.go:56]() |
| `ClientIp` | string | IP address of the client [object/record.go:57,84]() |
| `User` | string | User who performed the action [object/record.go:58]() |
| `Method` | string | HTTP method (GET, POST, etc.) [object/record.go:59,137]() |
| `RequestUri` | string | API endpoint that was called [object/record.go:60,92]() |
| `Action` | string | Specific action performed (e.g., `logout`, `new-user`) [object/record.go:61,86]() |
| `Language` | string | Language of the request [object/record.go:62,139]() |
| `Object` | string | JSON representation of the affected object or request body [object/record.go:64,97]() |
| `Response` | string | API response details (status and message) [object/record.go:65,143]() |
| `StatusCode` | int | HTTP status code [object/record.go:66,142]() |
| `Detail` | string | Additional details, often for error messages [object/record.go:68]() |
| `IsTriggered` | bool | Whether webhooks were successfully triggered [object/record.go:70,169]() |

Records automatically mask sensitive information like passwords using regex pattern matching defined in `maskPassword` [object/record.go:32,80-82](). The `logPostOnly` configuration option can restrict logging to only POST requests, with exceptions for security-relevant GET actions like `logout` and `sso-logout` [object/record.go:30,39-42,156-158]().

**Sources:** [object/record.go:30-71](), [object/record.go:80-146]()

### Record Creation Flow

The recording process is integrated into the request lifecycle via Beego filters, specifically `RecordMessage` and `AfterRecordMessage` in the `routers` package.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Router as "Beego Router"
    participant RecordMessageFilter as "routers.RecordMessage"
    participant Controller as "API Controller"
    participant AfterRecordMessageFilter as "routers.AfterRecordMessage"
    participant NewRecordFunc as "object.NewRecord()"
    participant AddRecordFunc as "object.AddRecord()"
    participant DB as "XORM (ormer.Engine)"
    
    Client->>Router: "HTTP Request"
    Router->>RecordMessageFilter: "Pre-process Request (before controller)"
    RecordMessageFilter->>RecordMessageFilter: "getUser() - Extract User ID"
    RecordMessageFilter->>RecordMessageFilter: "Special handling for /api/set-password"
    RecordMessageFilter->>Controller: "Set ctx.Input.SetParam('recordUserId', userId)"
    Controller->>Controller: "Process API Logic"
    Controller->>AfterRecordMessageFilter: "Post-process Response (after controller)"
    AfterRecordMessageFilter->>NewRecordFunc: "Create Record object from ctx"
    NewRecordFunc->>NewRecordFunc: "maskPassword() - Sanitize request body"
    AfterRecordMessageFilter->>AfterRecordMessageFilter: "Populate record.Organization, record.User, record.Detail"
    AfterRecordMessageFilter->>AddRecordFunc: "AddRecord(record) (in goroutine)"
    AddRecordFunc->>AddRecordFunc: "Check logPostOnly and alwaysLoggedActions"
    AddRecordFunc->>AddRecordFunc: "SendWebhooks(record)"
    AddRecordFunc->>DB: "Insert record into database"
    DB-->>AddRecordFunc: "Record Inserted"
    AddRecordFunc-->>AfterRecordMessageFilter: "Record added"
```

The `RecordMessage` function extracts the user ID and handles special cases like the `set-password` endpoint to correctly identify the target user for the audit record [routers/record.go:60-84](). The `AfterRecordMessage` function then constructs the `Record` object using `object.NewRecord` and persists it via `object.AddRecord`. The system uses `util.SafeGoroutine` to ensure that audit logging does not block the primary response to the user [routers/record.go:140-145]().

**Sources:** [routers/record.go:25-147](), [object/record.go:84-146]()

## Webhooks System

The Webhook system enables real-time notifications to external systems when specific events occur. Webhooks are highly configurable and can be filtered by event types and organizations.

### Webhook Configuration

Each webhook is defined by the `Webhook` struct:

| Field | Type | Description |
|-------|------|-------------|
| `Owner` | string | Owner of the webhook, typically the organization [object/webhook.go:32]() |
| `Name` | string | Unique name for the webhook [object/webhook.go:33]() |
| `CreatedTime` | string | Timestamp when the webhook was created [object/webhook.go:34]() |
| `Organization` | string | Organization associated with the webhook [object/webhook.go:36]() |
| `Url` | string | Target endpoint URL for the webhook [object/webhook.go:38]() |
| `Method` | string | HTTP method (e.g., `POST`) for the request [object/webhook.go:39]() |
| `ContentType` | string | Content-Type header (e.g., `application/json`) [object/webhook.go:40]() |
| `Headers` | []*Header | Custom HTTP headers to include in the request [object/webhook.go:41]() |
| `Events` | []string | List of event types (actions) that trigger this webhook [object/webhook.go:42]() |
| `TokenFields` | []string | Specific user fields to include in the `extendedUser` payload if `IsUserExtended` is true [object/webhook.go:43]() |
| `ObjectFields` | []string | Specific object fields to include in the payload [object/webhook.go:44]() |
| `IsUserExtended` | bool | If true, includes detailed user information in the payload [object/webhook.go:45]() |
| `SingleOrgOnly` | bool | If true, the webhook only triggers for events within its `Organization` [object/webhook.go:46]() |
| `IsEnabled` | bool | Whether the webhook is active [object/webhook.go:47]() |
| `MaxRetries` | int | Maximum number of retry attempts for delivery [object/webhook.go:50]() |
| `RetryInterval` | int | Interval in seconds between retry attempts [object/webhook.go:51]() |
| `UseExponentialBackoff` | bool | Whether to use exponential backoff for retries [object/webhook.go:52]() |

**Sources:** [object/webhook.go:31-53]()

### Webhook Triggering and Delivery

Webhooks are triggered by the `object.AddRecord` function after a record is successfully created [object/record.go:169](). The `object.SendWebhooks` function (not shown in provided code, but implied by `object/record.go:169`) retrieves relevant webhooks and dispatches them. The actual HTTP request is handled by `object.sendWebhook`.

```mermaid
graph TD
    A[object.AddRecord(record)] --> B{Check logPostOnly, Organization}
    B --> C[object.SendWebhooks(record)]
    C --> D[getWebhooksByOrganization(record.Organization)]
    D --> E{For each webhook}
    E --> F{webhook.IsEnabled AND record.Action in webhook.Events?}
    F -- Yes --> G[object.sendWebhook(webhook, record, extendedUser)]
    G --> H{webhook.IsUserExtended?}
    H -- Yes --> I[Extract TokenFields from User into extendedUser map]
    H -- No --> J[Attach full User object as extendedUser]
    I --> K[Construct HTTP Request with payload]
    J --> K
    K --> L[http.Client.Do(req)]
    L --> M{HTTP Response Status}
    M -- 2xx --> N[Webhook delivery successful]
    M -- Other --> O[Webhook delivery failed (retries handled by worker)]
    N --> P[record.IsTriggered = true]
    O --> P
    P --> Q[Insert record into DB]
```

The `object.sendWebhook` function constructs the HTTP request, including custom headers and content type. It can optionally include an `extendedUser` field in the payload, which can be a full `User` object or a subset of user fields specified by `TokenFields` [object/webhook_util.go:27-65](). This allows for flexible data sharing while maintaining privacy by only sending necessary user attributes.

**Sources:** [object/record.go:169-174](), [object/webhook_util.go:27-88]()

## Integration Architecture

The Records and Webhooks systems are managed through the Casdoor admin portal.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Record List** | `controllers.GetRecords` | API endpoint for fetching audit logs with pagination and filtering [controllers/record.go:33-76]() |
| **Record Filter** | `controllers.GetRecordsByFilter` | API endpoint for fetching logs based on a filter object [controllers/record.go:85-107]() |
| **Record Creation API** | `controllers.AddRecord` | API endpoint for manually adding a record [controllers/record.go:110-126]() |
| **Webhook Management** | `object.GetWebhooks`, `object.AddWebhook`, `object.UpdateWebhook`, `object.DeleteWebhook` | CRUD operations for webhook configurations [object/webhook.go:60-178]() |
| **Webhook Delivery** | `object.sendWebhook` | Low-level HTTP client implementation for dispatching webhook payloads [object/webhook_util.go:27-88]() |

For more details, see the specific documentation for [Audit Records](#10.1) and the [Webhook System](#10.2).

**Sources:** [controllers/record.go:33-126](), [object/webhook.go:60-178](), [object/webhook_util.go:27-88]()

---


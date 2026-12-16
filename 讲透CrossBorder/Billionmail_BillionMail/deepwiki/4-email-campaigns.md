<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 4 Email Campaigns · fetched 2026-11-17 -->

# Email Campaigns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/batch_mail/batch_mail.go](core/api/batch_mail/batch_mail.go)
- [core/api/batch_mail/v1/batch_mail.go](core/api/batch_mail/v1/batch_mail.go)
- [core/frontend/src/i18n/lang/en.json](core/frontend/src/i18n/lang/en.json)
- [core/frontend/src/i18n/lang/ja.json](core/frontend/src/i18n/lang/ja.json)
- [core/frontend/src/i18n/lang/zh.json](core/frontend/src/i18n/lang/zh.json)
- [core/frontend/src/views/api/components/ApiForm.vue](core/frontend/src/views/api/components/ApiForm.vue)
- [core/frontend/src/views/api/index.vue](core/frontend/src/views/api/index.vue)
- [core/frontend/src/views/market/task/edit.vue](core/frontend/src/views/market/task/edit.vue)
- [core/internal/controller/batch_mail/batch_mail_v1_create_task.go](core/internal/controller/batch_mail/batch_mail_v1_create_task.go)
- [core/internal/controller/batch_mail/batch_mail_v1_list_tasks.go](core/internal/controller/batch_mail/batch_mail_v1_list_tasks.go)
- [core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go](core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go)
- [core/internal/controller/batch_mail/batch_mail_v1_task_info.go](core/internal/controller/batch_mail/batch_mail_v1_task_info.go)
- [core/internal/controller/batch_mail/batch_mail_v1_update_task_info.go](core/internal/controller/batch_mail/batch_mail_v1_update_task_info.go)
- [core/internal/controller/contact/contact_v1_get_single_group_tag_contact_count.go](core/internal/controller/contact/contact_v1_get_single_group_tag_contact_count.go)
- [core/internal/controller/middleware/ip_whitelist.go](core/internal/controller/middleware/ip_whitelist.go)
- [core/internal/controller/overview/overview_v1_overview.go](core/internal/controller/overview/overview_v1_overview.go)
- [core/internal/service/batch_mail/api_mail_send.go](core/internal/service/batch_mail/api_mail_send.go)
- [core/internal/service/batch_mail/batch_mail.go](core/internal/service/batch_mail/batch_mail.go)
- [core/internal/service/batch_mail/spintax.go](core/internal/service/batch_mail/spintax.go)
- [core/internal/service/batch_mail/task_executor.go](core/internal/service/batch_mail/task_executor.go)
- [core/internal/service/batch_mail/template_render.go](core/internal/service/batch_mail/template_render.go)
- [core/internal/service/settings/billionmail_hostname.go](core/internal/service/settings/billionmail_hostname.go)
- [core/internal/service/timers/timers.go](core/internal/service/timers/timers.go)
- [core/public/dist/index.html](core/public/dist/index.html)

</details>



This page documents the email campaign system in BillionMail, which enables bulk email sending with advanced recipient filtering, template personalization, and delivery tracking. Email campaigns are implemented as "tasks" that manage the entire lifecycle from creation through delivery to statistical reporting.

For information about email templates used in campaigns, see [Template System](#4.3). For contact and group management, see [Contact & Group Management](#4.2). For recipient filtering logic, see [Recipient Filtering](#4.4). For the actual email sending pipeline, see [Email Sending Pipeline](#4.5). For tracking and analytics, see [Statistics & Analytics](#4.6).

## Campaign Lifecycle

Email campaigns in BillionMail are represented as tasks stored in the `email_tasks` table. Each task progresses through distinct states managed by the `task_process` field.

### Campaign States

```mermaid
stateDiagram-v2
    [*] --> Pending: CreateTask
    Pending --> Running: ProcessEmailTasks
    Running --> Paused: PauseTask
    Paused --> Running: ResumeTask
    Running --> Completed: All recipients sent
    Completed --> [*]
    
    note right of Pending
        task_process = 0
        pause = 0
    end note
    
    note right of Running
        task_process = 1
        pause = 0
    end note
    
    note right of Paused
        task_process = 1
        pause = 1
    end note
    
    note right of Completed
        task_process = 2
    end note
```

**Sources:** [core/internal/service/batch_mail/task_executor.go:211-376](), [core/internal/service/batch_mail/batch_mail.go:109-118]()

### State Transitions

| State | `task_process` | `pause` | Description |
|-------|---------------|---------|-------------|
| Pending | 0 | 0 | Task created, waiting for `start_time` |
| Running | 1 | 0 | Task is actively sending emails |
| Paused | 1 | 1 | Task temporarily stopped, can resume |
| Completed | 2 | - | All recipients processed |

The timer service in [core/internal/service/timers/timers.go:97-99]() checks for pending tasks every 5 seconds, creating executors for tasks that meet the criteria: `task_process IN (0,1)`, `pause = 0`, and `start_time <= current_time`.

**Sources:** [core/internal/service/batch_mail/task_executor.go:93-135]()

## Campaign Data Model

### Core Entities

```mermaid
erDiagram
    email_tasks ||--o{ recipient_info : "has"
    email_tasks ||--|| email_templates : "uses"
    email_tasks ||--o| bm_contact_groups : "targets"
    email_tasks ||--o{ bm_tags : "filters by"
    recipient_info ||--|| bm_contacts : "references"
    bm_contacts }o--|| bm_contact_groups : "belongs to"
    bm_contacts }o--o{ bm_contact_tags : "has"
    bm_tags ||--o{ bm_contact_tags : "applied to"
    
    email_tasks {
        int id PK
        string task_name
        string addresser
        string subject
        string full_name
        int recipient_count
        int task_process
        int pause
        int template_id FK
        int unsubscribe
        int threads
        int track_open
        int track_click
        int start_time
        int group_id FK
        string tag_ids
        string tag_logic
    }
    
    recipient_info {
        int id PK
        int task_id FK
        string recipient
        int is_sent
        int sent_time
        string message_id
    }
    
    email_templates {
        int id PK
        string name
        string content
    }
    
    bm_contacts {
        int id PK
        string email
        int group_id FK
        int active
        int status
        json attribs
    }
    
    bm_contact_groups {
        int id PK
        string name
    }
    
    bm_tags {
        int id PK
        string name
        int group_id FK
    }
    
    bm_contact_tags {
        int contact_id FK
        int tag_id FK
    }
```

**Sources:** [core/api/batch_mail/v1/batch_mail.go:16-50](), [core/internal/service/batch_mail/batch_mail.go:299-400]()

### Key Fields

- **`addresser`**: Sender email address (must exist in `mailbox` table)
- **`full_name`**: Display name shown to recipients
- **`template_id`**: Reference to `email_templates` table
- **`group_id`**: Target contact group (can be 0 if using tag-only filtering)
- **`tag_ids`**: JSON array of tag IDs for filtering (e.g., `"[1,2,3]"`)
- **`tag_logic`**: Filter logic: `"AND"`, `"OR"`, or `"NOT"`
- **`threads`**: Number of concurrent worker goroutines (default: 6)
- **`recipient_count`**: Cached count of recipients (updated at creation)

**Sources:** [core/api/batch_mail/v1/batch_mail.go:139-158]()

## Campaign Creation

### Creation Flow

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant Ctrl as BatchMailController
    participant Svc as batch_mail.Service
    participant DB as PostgreSQL
    participant Warmup as warmup.Service
    
    UI->>Ctrl: POST /api/batch_mail/task/create
    Ctrl->>Ctrl: validateCreateTaskRequest
    Ctrl->>Svc: CreateTaskWithRecipients(ctx, req)
    
    Svc->>DB: BEGIN TRANSACTION
    
    Svc->>DB: INSERT INTO email_tasks
    Note over Svc,DB: Sets task_process=0 (pending)<br/>pause=0, active=1
    
    Svc->>Svc: GetFilteredContacts(filter)
    alt Tag-based filtering
        Svc->>DB: SELECT with JOIN on bm_contact_tags
        Note over Svc,DB: Applies AND/OR/NOT logic
    else Group-only filtering
        Svc->>DB: SELECT WHERE group_id AND active=1
    end
    
    Svc->>DB: Check abnormal_recipient table
    Note over Svc,DB: Exclude recipients with count >= 3
    
    Svc->>Svc: Filter invalid emails
    
    Svc->>Svc: ImportRecipientsTx(contacts)
    loop Batch of 1000
        Svc->>DB: INSERT INTO recipient_info
        Note over Svc,DB: is_sent=0, sent_time=0
    end
    
    Svc->>DB: UPDATE email_tasks SET recipient_count
    
    alt Warmup enabled
        Svc->>Warmup: AssociateCampaignWithWarmup(taskId)
        Warmup->>DB: INSERT INTO bm_campaign_warmup
    end
    
    Svc->>DB: COMMIT TRANSACTION
    
    Svc-->>Ctrl: Return taskId
    Ctrl-->>UI: Return task ID in response
```

**Sources:** [core/internal/service/batch_mail/batch_mail.go:404-520](), [core/internal/controller/batch_mail/batch_mail_v1_create_task.go:15-62]()

### Recipient Selection Logic

The `GetFilteredContacts` function implements tag-based filtering with three logical operators:

```mermaid
graph TB
    Start["GetFilteredContacts(filter)"] --> HasTags{"len(tag_ids) > 0?"}
    
    HasTags -->|Yes| CheckLogic{"tag_logic?"}
    HasTags -->|No| SimpleQuery["SELECT WHERE group_id<br/>AND active=1<br/>AND status=1"]
    
    CheckLogic -->|AND| ANDLogic["INNER JOIN for each tag<br/>Contact must have ALL tags"]
    CheckLogic -->|OR| ORLogic["INNER JOIN with subquery<br/>Contact must have ANY tag"]
    CheckLogic -->|NOT| NOTLogic["WHERE NOT IN subquery<br/>Contact must have NO tags"]
    
    ANDLogic --> Execute["Execute Query"]
    ORLogic --> Execute
    NOTLogic --> Execute
    SimpleQuery --> Execute
    
    Execute --> Filter["Filter abnormal recipients<br/>Validate email format"]
    Filter --> Return["Return filtered contacts"]
```

**AND Logic** (lines 358-366): Creates an INNER JOIN for each tag, aliased as `ct0`, `ct1`, etc. Only contacts having all specified tags are returned.

**OR Logic** (lines 367-383): Creates a subquery selecting distinct `contact_id` values where `tag_id IN (...)`, then joins contacts to this result.

**NOT Logic** (lines 384-390): Uses `WhereNotIn` with a subquery to exclude contacts having any of the specified tags.

**Sources:** [core/internal/service/batch_mail/batch_mail.go:345-400]()

### Validation Rules

The `validateCreateTaskRequest` function enforces:

- `addresser` must not be empty
- `subject` must not be empty  
- `template_id` must reference an existing template
- `group_id` must be > 0 (unless using tag-only filtering with `len(tag_ids) > 0`)
- `start_time` must be a valid Unix timestamp
- `tag_logic` must be one of: `"AND"`, `"OR"`, `"NOT"`

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_create_task.go:48-62]()

## Task Execution Architecture

### Executor Management

```mermaid
graph TB
    Timer["timers.Start()<br/>Every 5 seconds"] --> Process["ProcessEmailTasks()"]
    
    Process --> Query["Query pending tasks<br/>task_process IN (0,1)<br/>pause = 0<br/>start_time <= now"]
    
    Query --> Loop{"For each task"}
    
    Loop --> CheckExecutor{"Executor exists<br/>and running?"}
    
    CheckExecutor -->|Yes| Skip["Skip task"]
    CheckExecutor -->|No| Create["GetOrCreateTaskExecutor(taskId)"]
    
    Create --> Register["RegisterTaskExecutor(taskId, executor)"]
    Register --> Launch["go executor.ProcessTask(ctx)"]
    
    Skip --> Loop
    Launch --> Loop
    
    Loop -->|Done| End["End"]
    
    style Timer fill:#e1f5ff
    style Launch fill:#fff4e1
```

The global `taskExecutors` map in [core/internal/service/batch_mail/task_executor.go:27-29]() tracks active executors by task ID. This ensures only one executor runs per task, preventing duplicate sends.

**Sources:** [core/internal/service/batch_mail/task_executor.go:93-135](), [core/internal/service/timers/timers.go:97-99]()

### TaskExecutor Structure

```go
type TaskExecutor struct {
    ctx              context.Context        // Cancelable context
    cancel           context.CancelFunc     // Cancel function
    isRunning        atomic.Bool            // Atomic running flag
    isPaused         atomic.Bool            // Atomic pause flag
    taskConfig       *entity.EmailTask      // Cached task config
    spintaxTemplate  *SpintaxTemplate       // Pre-parsed spintax
    rateController   *SimpleRateController  // Rate limiting
    pool             *ants.Pool             // Worker goroutine pool
    sentCount        atomic.Int64           // Successful sends
    failedCount      atomic.Int64           // Failed sends
    pauseChan        chan struct{}          // Pause signal
    resumeChan       chan struct{}          // Resume signal
}
```

**Sources:** [core/internal/service/batch_mail/task_executor.go:138-169]()

### Execution Flow

```mermaid
sequenceDiagram
    participant Timer as Timer Service
    participant PE as ProcessEmailTasks
    participant TE as TaskExecutor
    participant DB as PostgreSQL
    participant WP as Worker Pool
    participant Sender as EmailSender
    
    Timer->>PE: Every 5 seconds
    PE->>DB: Query pending tasks
    PE->>PE: GetOrCreateTaskExecutor(taskId)
    PE->>TE: go ProcessTask(ctx)
    
    TE->>DB: GetTaskInfo(taskId)
    TE->>TE: configureRateController(task)
    TE->>DB: GetTemplateInfo(templateId)
    TE->>TE: processEmailContent(template)
    
    TE->>WP: Create ants.Pool(threads)
    
    TE->>DB: UPDATE task_process = 1
    
    loop Until complete
        TE->>TE: Check isPaused
        alt Paused
            TE->>TE: Wait on resumeChan
        end
        
        TE->>DB: SELECT next 50 recipients<br/>WHERE is_sent=0
        
        alt No recipients
            TE->>TE: Break loop
        end
        
        TE->>DB: UPDATE is_sent = 2<br/>for fetched recipients
        
        loop For each recipient
            TE->>TE: rateController.Wait(ctx)
            
            alt Warmup associated
                TE->>TE: Check warmup rate limits
            end
            
            TE->>WP: pool.Submit(sendJob)
            
            WP->>TE: personalizeEmail(recipient)
            WP->>Sender: Send email
            Sender-->>WP: Result
            
            WP->>TE: Update sentCount/failedCount
            WP->>TE: Send result to resultChan
        end
        
        TE->>TE: processSendResults(resultChan)
        TE->>DB: Batch UPDATE recipient_info<br/>SET is_sent=1, message_id
    end
    
    TE->>DB: Check if all sent
    TE->>DB: UPDATE task_process = 2
    TE->>TE: RemoveTaskExecutor(taskId)
```

**Sources:** [core/internal/service/batch_mail/task_executor.go:211-376](), [core/internal/service/batch_mail/task_executor.go:551-666]()

## Batch Processing Strategy

### Recipient Batching

The executor processes recipients in batches of 50 (`batchSize = 50` in [core/internal/service/batch_mail/task_executor.go:553]()):

1. **Fetch**: `SELECT ... WHERE is_sent=0 AND id > lastId ORDER BY id ASC LIMIT 50`
2. **Mark**: `UPDATE ... SET is_sent=2 WHERE id IN (...)` to prevent re-fetching
3. **Process**: Submit to worker pool for actual sending
4. **Update**: Batch update `is_sent=1` and `message_id` upon completion

The `is_sent` field uses three states:
- `0`: Not yet fetched
- `2`: Fetched but not yet sent (prevents re-processing during pause/resume)
- `1`: Successfully sent

**Sources:** [core/internal/service/batch_mail/task_executor.go:668-700](), [core/internal/service/batch_mail/task_executor.go:453-466]()

### Result Processing

```mermaid
graph LR
    Workers["Worker Goroutines"] -->|SendResult| ResultChan["resultChan<br/>(buffered)"]
    
    ResultChan --> Processor["processSendResults()"]
    
    Processor --> Batch{"Batch size<br/>reached?"}
    Batch -->|Yes| Flush["flushUpdates()"]
    Batch -->|No| Ticker["Wait for ticker<br/>(200ms)"]
    
    Ticker --> Flush
    
    Flush --> SuccessUpdate["Batch UPDATE<br/>is_sent=1, sent_time<br/>for successful sends"]
    Flush --> MessageID["Individual UPDATEs<br/>for message_id"]
    Flush --> FailedUpdate["Batch UPDATE<br/>is_sent=1<br/>for failed sends"]
    
    SuccessUpdate --> Continue["Continue processing"]
    MessageID --> Continue
    FailedUpdate --> Continue
```

The `processSendResults` function [core/internal/service/batch_mail/task_executor.go:894-1019]() batches database updates to minimize transaction overhead. It flushes when either 50 results are accumulated or 200ms have elapsed.

**Sources:** [core/internal/service/batch_mail/task_executor.go:894-1019]()

## Rate Limiting and Concurrency

### Rate Controller

The `SimpleRateController` implements token bucket rate limiting:

```go
type SimpleRateController struct {
    maxPerMinute int
    ticker       *time.Ticker
    tokens       chan struct{}
    sendTimes    []time.Time
    mutex        sync.Mutex
}
```

Configuration in [core/internal/service/batch_mail/task_executor.go:515-523]():
```
maxPerMinute = threads * 20 * 60
```

For `threads=6`: `maxPerMinute = 7200 emails/minute`

**Sources:** [core/internal/service/batch_mail/task_executor.go:515-523]()

### Worker Pool

The executor uses [ants](https://github.com/panjf2000/ants) for goroutine pool management [core/internal/service/batch_mail/task_executor.go:287-298]():

```go
pool, err := ants.NewPool(poolSize,
    ants.WithPreAlloc(true),
    ants.WithPanicHandler(...),
    ants.WithMaxBlockingTasks(poolSize*100),
    ants.WithNonblocking(false))
```

Default `poolSize = 6` (configurable via `threads` field). Each worker:

1. Waits for rate limit token
2. Personalizes content for recipient
3. Sends email via SMTP
4. Reports result to result channel

**Sources:** [core/internal/service/batch_mail/task_executor.go:278-300](), [core/internal/service/batch_mail/task_executor.go:702-892]()

### Warmup Integration

When a campaign is associated with IP warmup (`warmup=1`), additional rate limiting applies [core/internal/service/batch_mail/task_executor.go:772-781]():

```go
if warmupAssociated {
    if allow, waits := warmup.RateLimiter().Allow(ctx, serverIP, mailProvider); !allow {
        // Skip this recipient, schedule for later
        updates[recipient.Id] = waits * 2
        continue
    }
}
```

The system groups recipients by mail provider (Gmail, Outlook, etc.) and enforces provider-specific rate limits to improve deliverability during warmup periods.

**Sources:** [core/internal/service/batch_mail/task_executor.go:256-262](), [core/internal/service/batch_mail/task_executor.go:772-781]()

## Pause and Resume Mechanism

### Pause Flow

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant Ctrl as Controller
    participant TE as TaskExecutor
    participant DB as PostgreSQL
    
    UI->>Ctrl: POST /api/batch_mail/task/update<br/>(pause=1)
    Ctrl->>TE: PauseTask(taskId)
    
    TE->>TE: Set isPaused = true
    TE->>TE: waitForCurrentBatch()
    Note over TE: Waits up to 30s for<br/>current batch to complete
    
    TE->>DB: UPDATE recipient_info<br/>SET is_sent=0<br/>WHERE is_sent=2
    Note over TE,DB: Reset "fetched but not sent"<br/>back to pending
    
    TE->>DB: UPDATE email_tasks<br/>SET pause=1
    
    TE-->>Ctrl: Success
    Ctrl-->>UI: Task paused
```

The pause mechanism in [core/internal/service/batch_mail/task_executor.go:408-435]() ensures clean state by:

1. Setting the `isPaused` atomic flag
2. Waiting for in-flight sends to complete (with 30s timeout)
3. Resetting `is_sent=2` records back to `is_sent=0` to prevent data loss
4. Updating the database `pause` flag

**Sources:** [core/internal/service/batch_mail/task_executor.go:408-435]()

### Resume Flow

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant Ctrl as Controller
    participant TE as TaskExecutor
    participant DB as PostgreSQL
    
    UI->>Ctrl: POST /api/batch_mail/task/update<br/>(pause=0)
    Ctrl->>TE: ResumeTask(taskId)
    
    TE->>TE: reloadTaskConfig(taskId)
    Note over TE: Loads updated task settings<br/>(addresser, subject, template)
    
    TE->>TE: Set isPaused = false
    TE->>TE: Send signal to resumeChan
    
    TE->>DB: UPDATE email_tasks<br/>SET pause=0
    
    Note over TE: Processing loop detects<br/>resume signal and continues
    
    TE-->>Ctrl: Success
    Ctrl-->>UI: Task resumed
```

Resume in [core/internal/service/batch_mail/task_executor.go:468-502]() allows configuration updates to take effect:

- Reloads task configuration from database
- Updates executor's cached `taskConfig`
- Clears pause flag and sends resume signal
- Processing loop continues with updated settings

**Sources:** [core/internal/service/batch_mail/task_executor.go:468-502](), [core/internal/service/batch_mail/task_executor.go:608-633]()

## Template Personalization

### Variable Substitution

The `TemplateEngine` in [core/internal/service/batch_mail/template_render.go:12-47]() supports three types of variables:

| Variable | Example | Data Source |
|----------|---------|-------------|
| Subscriber | `{{ .Subscriber.Email }}` | `bm_contacts` table |
| Task | `{{ .Task.Subject }}` | `email_tasks` table |
| API | `{{ .API.CustomField }}` | API request payload |

The rendering process:

1. Load contact record from `bm_contacts` (includes custom `attribs` JSON)
2. Prepare template data with `Subscriber`, `Task`, and `API` maps
3. Render using GoFrame's `gview` template engine
4. Apply spintax variations (see below)
5. Add unsubscribe URL if enabled

**Sources:** [core/internal/service/batch_mail/template_render.go:54-189](), [core/internal/service/batch_mail/task_executor.go:1061-1158]()

### Spintax Support

Spintax syntax allows content variations: `{option1|option2|option3}`

```mermaid
graph TB
    Template["Email Template"] --> Parser["SpintaxParser.ParseTemplate()"]
    
    Parser --> Hash["Calculate MD5 hash"]
    Hash --> CacheCheck{"In cache?"}
    
    CacheCheck -->|Yes| Return["Return cached template"]
    CacheCheck -->|No| Parse["Parse spintax patterns"]
    
    Parse --> Parts["Split into parts:<br/>StaticPart / SpintaxPart"]
    Parts --> Store["Store in cache"]
    Store --> Return
    
    Return --> Render["For each recipient:<br/>RenderTemplate()"]
    
    Render --> SelectOptions["For each SpintaxPart:<br/>Randomly select option"]
    SelectOptions --> Build["Build final content"]
```

The `SpintaxTemplate` structure [core/internal/service/batch_mail/spintax.go:13-16]() pre-parses templates to avoid repeated regex operations:

```go
type SpintaxTemplate struct {
    Parts []TemplatePart  // Alternating static/spintax parts
    Hash  string          // MD5 hash for cache lookup
}
```

Each recipient gets a unique variation by randomly selecting from spintax options during rendering [core/internal/service/batch_mail/spintax.go:95-153]().

**Sources:** [core/internal/service/batch_mail/spintax.go:45-153](), [core/internal/service/batch_mail/task_executor.go:1052-1059]()

### Error Recovery

The template engine includes error recovery in [core/internal/service/batch_mail/template_render.go:192-209]():

1. Attempt normal rendering
2. If error, clean undefined variables (replace with `[__VarName__]` format)
3. Retry rendering with cleaned content
4. If still fails, return original content unchanged

This prevents campaign failures due to template errors while maintaining visibility of problematic variables.

**Sources:** [core/internal/service/batch_mail/template_render.go:192-252]()

## Tracking and Unsubscribe

### Email Modifications

Before sending, each email is modified for tracking [core/internal/service/batch_mail/task_executor.go:1201-1207]():

```go
mail_tracker := maillog_stat.NewMailTracker(renderedContent, task.Id, messageID, recipient, baseURL)
mail_tracker.TrackLinks()           // Wrap all links with tracking URLs
mail_tracker.AppendTrackingPixel()  // Add 1x1 transparent GIF
renderedContent = mail_tracker.GetHTML()
```

**Link Tracking**: Replaces `href` attributes with tracking URLs that redirect through the system, recording click events in `mailstat_clicked` table.

**Open Tracking**: Appends an invisible image: `<img src="https://domain/api/track/open/{{messageID}}" width="1" height="1" />`

**Sources:** [core/internal/service/batch_mail/task_executor.go:1201-1207]()

### Unsubscribe Link

When `unsubscribe=1`, the system generates a JWT token [core/internal/service/batch_mail/task_executor.go:1099-1108]() containing:

- Recipient email
- Template ID
- Task ID
- Group ID

The token is embedded in an unsubscribe URL that's injected into the template. Two endpoints handle unsubscribes:

- `/api/unsubscribe_new` - For group-specific unsubscribe
- `/api/unsubscribe` - For global unsubscribe

**Sources:** [core/internal/service/batch_mail/task_executor.go:1088-1151]()

## Statistics Aggregation

### Update Process

```mermaid
graph TB
    Timer["Timer Service<br/>Every 1 minute"] --> Check["UpdateTaskJoinMailstat()"]
    
    Check --> Lock{"atomic.CompareAndSwap<br/>updateTaskStatsRunning"}
    
    Lock -->|Failed| Skip["Skip (already running)"]
    Lock -->|Success| Query["Query email_tasks WHERE<br/>task_process != 2<br/>OR statsUpdateTime < 5 min ago"]
    
    Query --> Loop{"For each task"}
    
    Loop --> GetStats["Query mailstat_send_mails<br/>WHERE message_id IN<br/>(SELECT FROM recipient_info)"]
    
    GetStats --> Aggregate["SUM sends, delivered,<br/>bounced, deferred"]
    
    Aggregate --> Update["UPDATE email_tasks SET<br/>sendsCount, deliveredCount,<br/>bouncedCount, deferredCount,<br/>statsUpdateTime"]
    
    Update --> Loop
    Loop -->|Done| Release["Set updateTaskStatsRunning = 0"]
    
    style Timer fill:#e1f5ff
    style Update fill:#fff4e1
```

The `UpdateTaskJoinMailstat` function in [core/internal/service/batch_mail/batch_mail.go:641-736]() periodically aggregates statistics from the `mailstat_send_mails` table into the `email_tasks` table for efficient dashboard queries.

**Sources:** [core/internal/service/batch_mail/batch_mail.go:641-736](), [core/internal/service/timers/timers.go:142-144]()

### Statistics Fields

| Field | Source | Description |
|-------|--------|-------------|
| `sendsCount` | `mailstat_send_mails` | Total messages queued by Postfix |
| `deliveredCount` | `mailstat_send_mails` | Successfully delivered (status='sent') |
| `bouncedCount` | `mailstat_send_mails` | Permanently failed (status='bounced') |
| `deferredCount` | `mailstat_send_mails` | Temporarily deferred |
| `statsUpdateTime` | Timestamp | Last aggregation time |

These cached counts are exposed via the `/api/batch_mail/task/list` endpoint for dashboard display.

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_list_tasks.go:84-144]()

## API Endpoints

### Core Campaign Operations

| Method | Endpoint | Purpose | Controller |
|--------|----------|---------|------------|
| POST | `/api/batch_mail/task/create` | Create new campaign | [batch_mail_v1_create_task.go:15]() |
| GET | `/api/batch_mail/task/list` | List campaigns with pagination | [batch_mail_v1_list_tasks.go:12]() |
| GET | `/api/batch_mail/task/find` | Get single campaign details | [batch_mail.go:22]() |
| POST | `/api/batch_mail/task/update` | Update campaign settings | [batch_mail_v1_update_task_info.go:15]() |
| POST | `/api/batch_mail/task/delete` | Delete campaign | [batch_mail.go:24]() |
| POST | `/api/batch_mail/task/send_test` | Send test email | [batch_mail_v1_send_test_email.go:21]() |
| POST | `/api/batch_mail/task/change_status` | Pause/resume campaign | [batch_mail.go:31]() |

**Sources:** [core/api/batch_mail/batch_mail.go:13-32]()

### Request/Response Examples

**Create Campaign Request:**
```json
{
  "addresser": "sender@example.com",
  "full_name": "Company Name",
  "subject": "Welcome Email",
  "template_id": 1,
  "group_id": 5,
  "tag_ids": [10, 11],
  "tag_logic": "AND",
  "unsubscribe": 1,
  "threads": 6,
  "track_open": 1,
  "track_click": 1,
  "start_time": 1640000000,
  "warmup": 0,
  "remark": "Q4 Campaign"
}
```

**List Response Structure:**
```json
{
  "code": 0,
  "message": "Success",
  "data": {
    "total": 150,
    "list": [{
      "id": 42,
      "task_name": "task_1640000000",
      "subject": "Welcome Email",
      "addresser": "sender@example.com",
      "recipient_count": 5000,
      "task_process": 1,
      "pause": 0,
      "sendsCount": 3500,
      "deliveredCount": 3400,
      "bouncedCount": 50,
      "deferredCount": 50,
      "progress": 70,
      "group_name": "Newsletter Subscribers",
      "tags": [{"id": 10, "name": "Premium"}]
    }]
  }
}
```

**Sources:** [core/api/batch_mail/v1/batch_mail.go:139-165](), [core/api/batch_mail/v1/batch_mail.go:86-92]()

## Configuration Options

### Thread Count

The `threads` field controls concurrency. Special values:

- `0`: Auto-select based on system resources (defaults to 6)
- `> 0`: Explicit worker count

Rate calculation: `maxEmailsPerMinute = threads * 20 * 60`

**Sources:** [core/internal/service/batch_mail/task_executor.go:278-284](), [core/internal/service/batch_mail/task_executor.go:515-523]()

### Start Time Scheduling

The `start_time` field (Unix timestamp) allows future scheduling. The timer service only processes tasks where `start_time <= NOW()`.

**Immediate Send:** Set `start_time` to current timestamp or 0.

**Scheduled Send:** Set to future timestamp. The task remains in `task_process=0` state until the time arrives.

**Sources:** [core/internal/service/batch_mail/task_executor.go:97-101]()

### Feature Flags

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `is_record` | int | 1 | Save sent messages to outbox |
| `unsubscribe` | int | 1 | Include unsubscribe link |
| `track_open` | int | 1 | Track email opens |
| `track_click` | int | 1 | Track link clicks |
| `warmup` | int | 0 | Associate with IP warmup system |

**Sources:** [core/api/batch_mail/v1/batch_mail.go:147-153]()

## Error Handling

### Recipient-Level Failures

Send failures are handled gracefully at the recipient level [core/internal/service/batch_mail/task_executor.go:964-982]():

1. Record failure in result channel
2. Mark `is_sent=1` even for failures (prevents infinite retries)
3. Log error details
4. Continue processing remaining recipients

The campaign completes successfully even if some recipients fail, ensuring partial delivery rather than all-or-nothing behavior.

**Sources:** [core/internal/service/batch_mail/task_executor.go:964-1002]()

### Template Rendering Errors

Template errors are recovered in [core/internal/service/batch_mail/template_render.go:192-209]():

```go
result, err := e.view.ParseContent(ctx, content, templateData)
if err == nil {
    return result, nil
}
// Clean undefined variables and retry
cleanedContent := e.cleanUndefinedVariables(content)
result, err = e.view.ParseContent(ctx, cleanedContent, templateData)
if err != nil {
    return content, nil  // Return original if still fails
}
```

**Sources:** [core/internal/service/batch_mail/template_render.go:192-209]()

### Executor Cleanup

Idle executors are cleaned up every 10 minutes [core/internal/service/timers/timers.go:102-105]():

```go
gtimer.Add(10*time.Minute, func() {
    batch_mail.CleanupIdleExecutors()
})
```

The cleanup function removes executors that have been inactive for > 30 minutes [core/internal/service/batch_mail/task_executor.go:79-91]().

**Sources:** [core/internal/service/batch_mail/task_executor.go:79-91](), [core/internal/service/timers/timers.go:102-105]()

---


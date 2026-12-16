<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 9 Notifications, Webhooks & Background Tasks · fetched 2026-11-19 -->

# Notifications, Webhooks & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/modules/webhooks/components/WebhookForm.tsx](apps/web/modules/webhooks/components/WebhookForm.tsx)
- [packages/emails/src/components/ManageLink.tsx](packages/emails/src/components/ManageLink.tsx)
- [packages/emails/src/components/WhoInfo.tsx](packages/emails/src/components/WhoInfo.tsx)
- [packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx](packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx)
- [packages/emails/templates/attendee-add-guests-email.ts](packages/emails/templates/attendee-add-guests-email.ts)
- [packages/emails/templates/attendee-cancelled-email.ts](packages/emails/templates/attendee-cancelled-email.ts)
- [packages/emails/templates/attendee-daily-video-download-recording-email.ts](packages/emails/templates/attendee-daily-video-download-recording-email.ts)
- [packages/emails/templates/attendee-daily-video-download-transcript-email.ts](packages/emails/templates/attendee-daily-video-download-transcript-email.ts)
- [packages/emails/templates/attendee-location-change-email.ts](packages/emails/templates/attendee-location-change-email.ts)
- [packages/emails/templates/attendee-request-email.ts](packages/emails/templates/attendee-request-email.ts)
- [packages/emails/templates/attendee-rescheduled-email.ts](packages/emails/templates/attendee-rescheduled-email.ts)
- [packages/emails/templates/attendee-scheduled-email.ts](packages/emails/templates/attendee-scheduled-email.ts)
- [packages/emails/templates/attendee-updated-email.ts](packages/emails/templates/attendee-updated-email.ts)
- [packages/emails/templates/attendee-was-requested-to-reschedule-email.ts](packages/emails/templates/attendee-was-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-add-guests-email.ts](packages/emails/templates/organizer-add-guests-email.ts)
- [packages/emails/templates/organizer-cancelled-email.ts](packages/emails/templates/organizer-cancelled-email.ts)
- [packages/emails/templates/organizer-daily-video-download-recording-email.ts](packages/emails/templates/organizer-daily-video-download-recording-email.ts)
- [packages/emails/templates/organizer-daily-video-download-transcript-email.ts](packages/emails/templates/organizer-daily-video-download-transcript-email.ts)
- [packages/emails/templates/organizer-location-change-email.ts](packages/emails/templates/organizer-location-change-email.ts)
- [packages/emails/templates/organizer-request-email.ts](packages/emails/templates/organizer-request-email.ts)
- [packages/emails/templates/organizer-request-reminder-email.ts](packages/emails/templates/organizer-request-reminder-email.ts)
- [packages/emails/templates/organizer-requested-to-reschedule-email.ts](packages/emails/templates/organizer-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-rescheduled-email.ts](packages/emails/templates/organizer-rescheduled-email.ts)
- [packages/emails/templates/organizer-scheduled-email.ts](packages/emails/templates/organizer-scheduled-email.ts)
- [packages/features/tasker/README.md](packages/features/tasker/README.md)
- [packages/features/tasker/api/cron.ts](packages/features/tasker/api/cron.ts)
- [packages/features/tasker/internal-tasker.ts](packages/features/tasker/internal-tasker.ts)
- [packages/features/tasker/repository.ts](packages/features/tasker/repository.ts)
- [packages/features/tasker/task-processor.ts](packages/features/tasker/task-processor.ts)
- [packages/features/tasker/tasker.ts](packages/features/tasker/tasker.ts)
- [packages/features/tasker/tasks/index.ts](packages/features/tasker/tasks/index.ts)
- [packages/features/webhooks/lib/constants.ts](packages/features/webhooks/lib/constants.ts)
- [packages/features/webhooks/lib/dto/types.ts](packages/features/webhooks/lib/dto/types.ts)
- [packages/features/webhooks/lib/factory/base/index.ts](packages/features/webhooks/lib/factory/base/index.ts)
- [packages/features/webhooks/lib/factory/types.ts](packages/features/webhooks/lib/factory/types.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.test.ts](packages/features/webhooks/lib/factory/versioned/registry.test.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.ts](packages/features/webhooks/lib/factory/versioned/registry.ts)
- [packages/lib/CalEventParser.ts](packages/lib/CalEventParser.ts)

</details>



The Cal.diy platform employs a decoupled architecture for handling asynchronous operations, user communications, and external system synchronizations. This infrastructure ensures that the core scheduling engine remains performant by offloading non-critical paths to specialized managers and background workers.

## Communication & Task Pipeline

The system reacts to lifecycle events (e.g., `BOOKING_CREATED`, `BOOKING_CANCELLED`) by triggering a chain of notifications and background jobs.

### System Interaction Overview

```mermaid
graph TD
    subgraph "Event Sources"
        A["Booking Service"] -- "Lifecycle Event" --> B["Event Dispatcher"]
        C["tRPC Handlers"] -- "Manual/System Trigger" --> B
    end

    subgraph "Notification Pipeline"
        B --> D["EmailManager"]
        B --> E["SMS Manager"]
    end

    subgraph "External Hooks"
        B --> F["WebhookService"]
        F --> G["External Endpoints"]
    end

    subgraph "Background Processing"
        B --> H["Tasker (Abstraction)"]
        H --> I["InternalTasker (DB-based)"]
        H --> J["TriggerDevTasker (External)"]
    end

    I --> K["Cron Processor"]
    K --> L["Task Handlers (CRM, Analytics, etc.)"]
```

**Sources:** [packages/features/tasker/tasker.ts:5-41](), [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:137-151]().

---

## 9.1 Email & SMS Notifications

Communications are centralized through the `EmailManager`. It handles the complexity of template selection, localization, and variable substitution via the `CalEventParser`.

- **Templates:** Built using a `BaseEmail` class [packages/emails/templates/_base-email.ts](), with specialized templates such as `AttendeeScheduledEmail` [packages/emails/templates/attendee-scheduled-email.ts:11-11]() and `OrganizerScheduledEmail` [packages/emails/templates/organizer-scheduled-email.ts:16-16]().
- **Substitution Engine:** `CalEventParser` provides utility functions like `getWho`, `getWhat`, and `getWhen` to extract and format data from `CalendarEvent` objects for plain-text and HTML bodies [packages/lib/CalEventParser.ts:29-94]().
- **Multi-channel:** Includes logic for handling SMS via the `sendSms` task type [packages/features/tasker/tasker.ts:8-8]().

For details on template structures and the substitution engine, see [Email & SMS Notifications](#9.1).

**Sources:** [packages/emails/templates/attendee-scheduled-email.ts:11-37](), [packages/emails/templates/organizer-scheduled-email.ts:16-39](), [packages/lib/CalEventParser.ts:29-130]().

---

## 9.2 Webhook System

The Webhook system allows external applications to subscribe to scheduling events. It supports versioned payloads to ensure backward compatibility and allows for custom payload templates.

- **Trigger Logic:** Supported events are defined in `WebhookTriggerEvents`, including core booking actions and meeting lifecycle events like `MEETING_STARTED` [packages/features/webhooks/lib/constants.ts:45-64]().
- **Payload Construction:** The `PayloadBuilderFactory` selects the correct builder (e.g., `IBookingPayloadBuilder`) based on the webhook's version and the trigger event [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:177-185]().
- **Management:** Users configure webhooks through the `WebhookForm` component, which manages fields like `subscriberUrl`, `secret`, and `eventTriggers` [apps/web/modules/webhooks/components/WebhookForm.tsx:27-37]().

For details on payload schemas and delivery retry logic, see [Webhook System](#9.2).

### Webhook Code Entities

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Trigger Events** | `WebhookTriggerEvents` | Enum defining supported events (e.g., `BOOKING_PAID`, `OOO_CREATED`) [packages/features/webhooks/lib/constants.ts:47-59](). |
| **Payload Builder** | `PayloadBuilderFactory` | Resolves the correct payload schema for a given version [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:137-151](). |
| **Version Registry** | `WebhookVersion` | Enum for API versioning (e.g., `V_2021_10_20`) [packages/features/webhooks/lib/constants.ts:11-14](). |
| **Data Transfer** | `BaseEventDTO` | Base interface for webhook event data structures [packages/features/webhooks/lib/dto/types.ts:6-15](). |

**Sources:** [packages/features/webhooks/lib/constants.ts:45-70](), [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:61-94](), [apps/web/modules/webhooks/components/WebhookForm.tsx:46-71]().

---

## 9.3 Tasker: Background Job System

`Tasker` is the primary abstraction for managing long-running or deferred tasks. It supports multiple implementations, primarily an `InternalTasker` that uses the application database as a queue via the `Task` table.

- **Task Types:** Defined in `TaskPayloads`, including `createCRMEvent`, `webhookDelivery`, and `sendAnalyticsEvent` [packages/features/tasker/tasker.ts:6-27]().
- **Repository:** The `TaskRepository` handles database interactions such as `create`, `getNextBatch` for polling, and `retry` logic with `minRetryIntervalMins` [packages/features/tasker/repository.ts:43-137]().
- **Handlers:** Task logic is decoupled into handlers (e.g., `triggerHostNoShow`) mapped in the central `tasks` configuration [packages/features/tasker/tasks/index.ts:9-25]().

For details on task registration and the internal polling mechanism, see [Tasker: Background Job System](#9.3).

### Tasker Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant T as "Tasker (Abstraction)"
    participant DB as "Prisma (Task Table)"
    participant P as "Task Processor (Cron)"

    App->>T: create("createCRMEvent", payload, {scheduledAt})
    T->>DB: TaskRepository.create() [packages/features/tasker/repository.ts:46]
    Note over P, DB: Polling interval (cron)
    P->>DB: getNextBatch() [packages/features/tasker/repository.ts:65]
    DB-->>P: List of Tasks (scheduledAt < now)
    P->>P: Execute Handler (from tasksConfig) [packages/features/tasker/tasks/index.ts:27]
    alt Success
        P->>DB: succeed(taskId) [packages/features/tasker/repository.ts:139]
    else Failure
        P->>DB: retry(taskId, lastError) [packages/features/tasker/repository.ts:110]
    end
```

**Sources:** [packages/features/tasker/tasker.ts:28-41](), [packages/features/tasker/repository.ts:22-37](), [packages/features/tasker/tasks/index.ts:9-36]().

---


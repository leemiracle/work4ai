<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 8 Background Processing and Async Operations · fetched 2026-11-17 -->

# Background Processing and Async Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/kafka/base.go](internal/kafka/base.go)
- [internal/kafka/base_test.go](internal/kafka/base_test.go)
- [internal/kafka/consumer.go](internal/kafka/consumer.go)
- [internal/kafka/producer.go](internal/kafka/producer.go)
- [internal/pubsub/kafka/base.go](internal/pubsub/kafka/base.go)
- [internal/pubsub/kafka/base_test.go](internal/pubsub/kafka/base_test.go)
- [internal/pubsub/kafka/consumer.go](internal/pubsub/kafka/consumer.go)
- [internal/pubsub/kafka/producer.go](internal/pubsub/kafka/producer.go)
- [internal/pubsub/kafka/pubsub.go](internal/pubsub/kafka/pubsub.go)
- [internal/pyroscope/pyroscope.go](internal/pyroscope/pyroscope.go)
- [internal/repository/ent/scheduledtask.go](internal/repository/ent/scheduledtask.go)
- [internal/temporal/activities/cron/checkout_session_expiry_activities.go](internal/temporal/activities/cron/checkout_session_expiry_activities.go)
- [internal/temporal/activities/cron/subscription_activities.go](internal/temporal/activities/cron/subscription_activities.go)
- [internal/temporal/activities/invoice/invoice_activities.go](internal/temporal/activities/invoice/invoice_activities.go)
- [internal/temporal/models/cron.go](internal/temporal/models/cron.go)
- [internal/temporal/models/invoice/process_invoice.go](internal/temporal/models/invoice/process_invoice.go)
- [internal/temporal/registration.go](internal/temporal/registration.go)
- [internal/temporal/service/schedules.go](internal/temporal/service/schedules.go)
- [internal/temporal/service/schedules_test.go](internal/temporal/service/schedules_test.go)
- [internal/temporal/service/service.go](internal/temporal/service/service.go)
- [internal/temporal/workflows/cron/checkout_session_expiry_workflow.go](internal/temporal/workflows/cron/checkout_session_expiry_workflow.go)
- [internal/temporal/workflows/invoice/process_invoice_workflow.go](internal/temporal/workflows/invoice/process_invoice_workflow.go)
- [internal/types/config.go](internal/types/config.go)
- [internal/types/pubsub.go](internal/types/pubsub.go)
- [internal/types/schedule.go](internal/types/schedule.go)
- [internal/types/temporal.go](internal/types/temporal.go)

</details>



## Purpose and Scope

This document provides a high-level overview of FlexPrice's background processing infrastructure. The system is designed to handle high-throughput event ingestion, reliable multi-step business workflows, and periodic maintenance tasks outside the standard HTTP request-response cycle.

The architecture leverages three primary technologies:
- **Temporal Workflows**: For durable, stateful orchestration of complex billing, subscription lifecycles, and integration processes [internal/temporal/service/service.go:34-41]().
- **Kafka Event Streaming**: For high-scale, asynchronous event processing and feature usage tracking [internal/kafka/consumer.go:29-50]().
- **Cron Jobs & Scheduled Tasks**: For time-based operations like credit grant applications, billing period updates, and data exports managed via Temporal Schedules [internal/temporal/service/schedules.go:23-136]().

For deep technical details, refer to the child pages covering Temporal workflows [Temporal Workflow System Integration](#8.1), billing workflows [Subscription and Billing Workflows](#8.2), customer onboarding [Customer Onboarding Workflows](#8.3), cron tasks [Cron Jobs and Scheduled Tasks](#8.4), Kafka architecture [Kafka Event Streaming Architecture](#8.5), deployment modes [Event Processing Modes and Deployment](#8.6), and observability [Workflow Execution Tracking and Observability](#8.7).

---

## System Architecture Overview

FlexPrice utilizes a multi-mode deployment strategy. This allows the same codebase to run as a specialized component (e.g., just a worker or just a consumer) to enable independent horizontal scaling.

### Deployment Modes and Responsibilities

| Mode | HTTP API | Kafka Consumers | Temporal Workers | Purpose |
| :--- | :---: | :---: | :---: | :--- |
| `ModeLocal` | ✓ | ✓ | ✓ | Local development and small-scale monoliths. |
| `ModeAPI` | ✓ | ✗ | ✗ | High-availability API tier; publishes events but doesn't process them. |
| `ModeConsumer` | ✗ | ✓ | ✗ | Dedicated event processing tier for ClickHouse ingestion and usage tracking. |
| `ModeTemporalWorker` | ✗ | ✗ | ✓ | Background worker tier for executing registered workflows and activities [internal/temporal/service/service.go:37](). |

**Sources:** [internal/temporal/service/service.go:34-41]()

### Service Entity Mapping

The following diagram bridges the high-level background systems to their specific implementation entities in the codebase.

**Diagram: Background Processing Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        AsyncWF["Temporal Workflows"]
        EventStream["Kafka Streaming"]
        SchedTask["Scheduled Cron Jobs"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        TClient["client.TemporalClient"]
        TService["temporalService.temporalService"]
        TReg["temporal.RegisterWorkflowsAndActivities"]
        
        KConfig["kafka.GetSaramaConfig"]
        KConsumer["kafka.Consumer"]
        KProducer["kafka.Producer"]
        
        SchSvc["service.ScheduledTaskService"]
        TQueue["types.TemporalTaskQueue"]
        TWFTypes["types.TemporalWorkflowType"]
        SchID["types.ScheduleID"]
    end

    AsyncWF --> TClient
    AsyncWF --> TService
    AsyncWF --> TReg
    
    EventStream --> KConfig
    EventStream --> KConsumer
    EventStream --> KProducer
    
    SchedTask --> SchSvc
    SchedTask --> TQueue
    SchedTask --> TWFTypes
    SchedTask --> SchID
```
**Sources:** [internal/temporal/service/service.go:34-41](), [internal/temporal/registration.go:67-71](), [internal/types/temporal.go:12-25](), [internal/types/temporal.go:54-110](), [internal/types/schedule.go:13-31](), [internal/kafka/consumer.go:19-22](), [internal/kafka/producer.go:10-12]()

---

## 8.1. Temporal Workflow System Integration

FlexPrice uses Temporal to manage long-running processes that require high reliability, such as subscription lifecycle changes and external system synchronizations. 

- **Client Configuration**: Managed via `TemporalClient`, providing methods for starting, signaling, and querying workflows [internal/temporal/service/service.go:144-200]().
- **Task Queues**: Workflows are grouped into logical queues to limit worker count, including `task`, `price`, `export`, `subscription`, `invoice`, `events`, `billing`, and `cron` [internal/types/temporal.go:14-25]().
- **Registration**: All workflows and activities (e.g., `planActivities`, `taskActivities`, `subscriptionActivities`) are registered with the Temporal service during startup via `RegisterWorkflowsAndActivities` [internal/temporal/registration.go:67-156]().
- **Workflow Types**: The system supports numerous workflow types defined in `TemporalWorkflowType`, including `TemporalCreditGrantProcessingWorkflow`, `TemporalSubscriptionAutoCancellationWorkflow`, and `TemporalCustomerOnboardingWorkflow` [internal/types/temporal.go:54-110]().

For details on client configuration, workflow/activity registration, task queue setup, schedules, interceptors, and retry policies, see [Temporal Workflow System Integration](#8.1).

**Sources:** [internal/temporal/service/service.go:144-200](), [internal/types/temporal.go:14-25](), [internal/temporal/registration.go:67-156](), [internal/types/temporal.go:54-110]()

---

## 8.2. Subscription and Billing Workflows

The core billing logic is orchestrated through specialized workflows to ensure that invoices are generated and periods are updated reliably.

- **Billing Orchestration**: `ProcessSubscriptionBillingWorkflow` manages the transition between billing periods and recurring charge generation [internal/types/temporal.go:88]().
- **Lifecycle Workflows**: Includes specialized flows for `TemporalSubscriptionChangeWorkflow` and `TemporalSubscriptionAutoCancellationWorkflow` [internal/types/temporal.go:106](), [internal/types/temporal.go:59]().
- **Activity Support**: These workflows rely on registered activities in `SubscriptionCronActivities` and `InvoiceActivities` which encapsulate domain logic for calculating charges and updating periods [internal/temporal/activities/cron/subscription_activities.go:28-113](), [internal/temporal/activities/invoice/invoice_activities.go:37-62]().

For details on subscription billing-period workflows, invoice processing/finalization workflows, and manual workflow triggers, see [Subscription and Billing Workflows](#8.2).

**Sources:** [internal/types/temporal.go:59](), [internal/types/temporal.go:88](), [internal/types/temporal.go:106](), [internal/temporal/activities/cron/subscription_activities.go:28-113](), [internal/temporal/activities/invoice/invoice_activities.go:37-62]()

---

## 8.3. Customer Onboarding Workflows

FlexPrice can automatically onboard customers when events arrive for unknown identifiers, ensuring no usage data is lost.

- **Triggering**: Handled via `TemporalCustomerOnboardingWorkflow` when an event references an unrecognized customer identifier [internal/types/temporal.go:68]().
- **Execution**: Utilizes `customerActivities` within workers to synchronize or create customer records across platforms [internal/temporal/registration.go:13](), [internal/temporal/registration.go:161-168]().

For details on automatic customer creation workflows triggered by events for unknown customers, input structures, and synchronous execution with timeouts, see [Customer Onboarding Workflows](#8.3).

**Sources:** [internal/types/temporal.go:68](), [internal/temporal/registration.go:13](), [internal/temporal/registration.go:161-168]()

---

## 8.4. Cron Jobs and Scheduled Tasks

FlexPrice utilizes Temporal server schedules for periodic maintenance and billing triggers, replacing traditional HTTP-based cron jobs.

- **Managed Schedules**: The system idempotently ensures schedules for tasks like `ScheduleIDCreditGrantProcessing` (15m), `ScheduleIDSubscriptionBilling` (2m), and `ScheduleIDDailyDraftAndCompute` (24h) [internal/temporal/service/schedules.go:25-136]().
- **Persistence**: Scheduled tasks are tracked in the database via `ScheduledTaskRepository`, allowing for tenant-level management and status tracking [internal/repository/ent/scheduledtask.go:30-64]().
- **Idempotency**: `EnsureSchedules` is called on startup to create or update Temporal server schedules based on `ScheduleConfig` [internal/temporal/service/schedules.go:140-148]().
- **Task Queues**: Cron-related workflows run on the `TemporalTaskQueueCron` queue [internal/types/temporal.go:23]().
- **Specific Cron Workflows**: Examples include `CreditGrantProcessingWorkflow` [internal/temporal/models/cron.go:9](), `SubscriptionAutoCancellationWorkflow` [internal/temporal/models/cron.go:21](), and `CheckoutSessionExpiryWorkflow` [internal/temporal/models/cron.go:131]().

For details on scheduled operations like `CreditGrantProcessingWorkflow`, subscription auto-cancellation, checkout session expiry, and `ScheduledTaskService`, see [Cron Jobs and Scheduled Tasks](#8.4).

**Sources:** [internal/temporal/service/schedules.go:25-148](), [internal/repository/ent/scheduledtask.go:30-64](), [internal/types/temporal.go:23](), [internal/types/schedule.go:13-83](), [internal/temporal/models/cron.go:9](), [internal/temporal/models/cron.go:21](), [internal/temporal/models/cron.go:131]()

---

## 8.5. Kafka Event Streaming Architecture

FlexPrice implements a robust pub/sub architecture using Kafka to decouple event ingestion from processing and analytics.

- **Producer**: The `Producer` handles publishing events to the primary Kafka cluster [internal/kafka/producer.go:10-18](). An optional `SecondaryProducer` supports dual-writing to a second cluster for migration scenarios [internal/kafka/producer.go:24-43]().
- **Configuration**: Sarama configurations are built via `GetSaramaConfig`, supporting TLS and SASL (SCRAM/OAuth) [internal/kafka/base.go:24-87](), [internal/pubsub/kafka/base.go:24-94]().
- **Consumer**: The `Consumer` utilizes Watermill and Sarama, optimized for high throughput with configurable fetch sizes and wait times [internal/kafka/consumer.go:29-50]().
- **Topic Reconciliation**: Topic specs and ACLs are reconciled and seeded via management commands like `cmd/migrate/kafka`.

For details on Kafka topic structure, consumer groups, producers, pub/sub routers with retry logic, and poison queues, see [Kafka Event Streaming Architecture](#8.5).

**Sources:** [internal/kafka/producer.go:10-18](), [internal/kafka/producer.go:24-43](), [internal/kafka/consumer.go:29-50](), [internal/kafka/base.go:24-87](), [internal/pubsub/kafka/base.go:24-94]()

---

## 8.6. Event Processing Modes and Deployment

The system separates event ingestion (API) from event processing (Consumer) and background work (Worker) through explicit deployment modes.

- **Workflow Tracking**: `WorkflowTrackingActivities` persist execution state to the database for observability across all deployment modes [internal/temporal/registration.go:73-77]().
- **Activity Bundling**: Specialized bundles like `cronActivityBundle` organize activities for specific task queues, such as `creditGrant`, `subscription`, and `marketplaceSnapshot` [internal/temporal/registration.go:53-64]().

For details on deployment modes (`ModeLocal`, `ModeAPI`, `ModeTemporalWorker`, `ModeConsumer`), `registerRouterHandlers` logic, and conditional processing per mode, see [Event Processing Modes and Deployment](#8.6).

**Diagram: Event Flow and Deployment Boundaries**
```mermaid
graph LR
    subgraph "APITier" ["API Tier (ModeAPI)"]
        Ingest["Events API"]
        Pub["kafka.Producer"]
    end

    subgraph "KafkaCluster" ["Kafka Cluster"]
        Topic["'events' Topic"]
    end

    subgraph "ProcessingTier" ["Processing Tier (ModeConsumer)"]
        Consumer["kafka.Consumer"]
        Analytics["Usage Tracking"]
    end

    subgraph "WorkerTier" ["Worker Tier (ModeTemporalWorker)"]
        Worker["Temporal Worker"]
        Workflow["ProcessSubscriptionBillingWorkflow"]
    end

    Ingest --> Pub
    Pub --> Topic
    Topic --> Consumer
    Consumer --> Analytics
    Analytics -.-> Worker
    Workflow -.-> Ingest
```
**Sources:** [internal/temporal/service/service.go:34-41](), [internal/kafka/producer.go:10-18](), [internal/kafka/consumer.go:19-22](), [internal/types/temporal.go:88](), [internal/temporal/registration.go:73-77](), [internal/temporal/registration.go:53-64]()

---

## 8.7. Workflow Execution Tracking and Observability

To ensure complete transparency into asynchronous tasks, FlexPrice persists and monitors workflow execution states.

- **Persistence**: `WorkflowExecutionService` and `WorkflowService` record and query Temporal run records.
- **Domain Models**: Workflows are tracked using the `workflowexecution` domain model for audits and status checks.
- **Live Queries**: `WorkflowQuerier` enables live introspection of running workflows, accessible via endpoints like `/workflows/search`.

For details on workflow execution tracking and observability mechanisms, see [Workflow Execution Tracking and Observability](#8.7).

**Sources:** [internal/temporal/service/service.go:144-200]()

---

## Related Pages
- [Usage-Based Billing and Event Processing](#4) — Detailed logic for meter aggregation and feature usage.
- [Testing Patterns and Test Infrastructure](#9.5) — Infrastructure details for scaling background workers.
- [Workflow Execution Tracking and Observability](#8.7) — How Temporal workflow runs are persisted and monitored.

**Sources:** [internal/temporal/registration.go:67-168](), [internal/types/temporal.go:12-110](), [internal/temporal/service/service.go:29-47](), [internal/temporal/service/schedules.go:23-136](), [internal/types/schedule.go:13-31](), [internal/kafka/consumer.go:19-59](), [internal/kafka/producer.go:10-43]()

---


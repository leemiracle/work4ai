<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 13 Scheduler · fetched 2026-11-19 -->

# Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)
- [ui-next/src/pages/definitions/Scheduler/Schedules.tsx](ui-next/src/pages/definitions/Scheduler/Schedules.tsx)
- [ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx](ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.tsx)
- [ui-next/src/pages/scheduler/Schedule.tsx](ui-next/src/pages/scheduler/Schedule.tsx)
- [ui-next/src/pages/scheduler/schedulerHooks.ts](ui-next/src/pages/scheduler/schedulerHooks.ts)
- [ui-next/src/utils/constants/common.ts](ui-next/src/utils/constants/common.ts)
- [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts](ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts)

</details>



The Scheduler subsystem in Conductor provides a time-based workflow triggering mechanism. It allows users to define recurring schedules using cron expressions to automate the execution of workflows. The subsystem handles schedule management, persistence of schedule definitions, and the actual triggering of workflow instances based on the defined time intervals.

### High-Level Architecture

The scheduler is composed of a core engine that evaluates cron expressions and a pluggable persistence layer that stores schedule metadata. It integrates with the standard Conductor workflow execution engine to start workflows when a schedule trigger occurs.

#### System Component Mapping
The following diagram maps the logical scheduler components to their corresponding entities in the codebase.

```mermaid
graph TD
    subgraph "API_&_UI_Space"
        A["/api/scheduler/schedules"] 
        B["ui-next/src/pages/scheduler/Schedule.tsx"]
    end

    subgraph "Core_Logic_Space"
        C["io.orkes.conductor.scheduler.service.SchedulerService"]
        D["io.orkes.conductor.scheduler.model.CronSchedule"]
        E["io.orkes.conductor.scheduler.model.WorkflowSchedule"]
    end

    subgraph "Persistence_Space"
        F["io.orkes.conductor.dao.scheduler.SchedulerDAO"]
        G["io.orkes.conductor.dao.archive.SchedulerArchivalDAO"]
    end

    B -- "JSON/REST" --> A
    A -- "Calls" --> C
    C -- "Uses" --> D
    C -- "Uses" --> E
    C -- "Persists via" --> F
    C -- "Archives via" --> G
```
**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:81-89](), [ui-next/src/pages/scheduler/Schedule.tsx:50-71](), [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts:8-9]()

---

### Schedule Definitions and Models

A schedule is defined by a `WorkflowSchedule` (or `IScheduleDto` in the UI) which encapsulates the timing logic and the specific workflow request to be executed.

| Field | Description | Code Entity |
|:---|:---|:---|
| **Name** | Unique identifier for the schedule | `name` [ui-next/src/pages/scheduler/Schedule.tsx:51]() |
| **Cron Expression** | Standard cron string for timing | `cronExpression` [ui-next/src/pages/scheduler/Schedule.tsx:53]() |
| **Workflow Request** | The definition of the workflow to start | `startWorkflowRequest` [ui-next/src/pages/scheduler/Schedule.tsx:70]() |
| **Status** | Whether the schedule is active or paused | `paused` [ui-next/src/pages/scheduler/Schedule.tsx:54]() |
| **Catchup** | Whether to run missed instances on restart | `runCatchupScheduleInstances` [ui-next/src/pages/scheduler/Schedule.tsx:55]() |

#### Data Flow: UI to Persistence
The `ui-next` module uses specialized hooks and transformers to manage the schedule lifecycle, from form input to API submission.

```mermaid
sequenceDiagram
    participant UI as Schedule.tsx
    participant Hooks as schedulerHooks.ts
    participant Trans as scheduleTransformers.ts
    participant API as SchedulerService (Backend)

    UI->>Trans: formToCodeData(scheduleState)
    Trans-->>UI: Partial<ScheduleType>
    UI->>Hooks: useSaveSchedule(mutate)
    Hooks->>API: POST /scheduler/schedules?overwrite=true
    API-->>Hooks: 200 OK / 404 / 409
```
**Sources:** [ui-next/src/pages/scheduler/Schedule.tsx:161-196](), [ui-next/src/pages/scheduler/schedulerHooks.ts:56-90](), [ui-next/src/pages/scheduler/utils/scheduleTransformers.ts:1-48]()

---

### Scheduler Core and Service
The core logic resides in the `conductor-scheduler-core` module. The `SchedulerService` manages the lifecycle of schedules, including creation, updates, and the polling mechanism that identifies schedules ready for execution.

Key responsibilities include:
* **Cron Evaluation**: Using `CronExpression` to calculate the next run time based on the defined `zoneId` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:33-72]().
* **Execution Loop**: Background polling services (`sesMain` and `sesArchival`) that process schedule triggers and archival records [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:103-135]().
* **Workflow Triggering**: Integration with `WorkflowService` to initiate workflow instances [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:83]().

For details, see [Scheduler Core and Service](#13.1).

**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:69-136]()

---

### Scheduler Persistence and Configuration
The scheduler supports multiple pluggable backends to store schedule definitions and execution state. These are implemented via the `SchedulerDAO` interface.

#### Supported Persistence Backends
The following implementations are typically available via conditional configuration:
* **Redis**: Monitored via `RedisMonitor` to prevent execution during memory-critical states [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:122-125]().
* **Relational Backends**: Implementations for Postgres, MySQL, and SQLite.

Configuration is managed via `SchedulerProperties`, allowing tuning of `pollingInterval`, `pollBatchSize`, and `schedulerTimeZone` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:86-125]().

For details, see [Scheduler Persistence and Configuration](#13.2).

**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:106-136](), [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java:84-96]()

---

### User Interface
The Next-Generation UI (`ui-next`) provides a comprehensive interface for managing schedules. It includes:
* **Schedule List**: A searchable table of all defined schedules with status indicators (Active/Paused) and next run times [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:102-214]().
* **Cron Editor**: Integration with `cronstrue` to provide human-readable descriptions of cron expressions [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:104-119]().
* **Cloning and Management**: Support for cloning existing schedules and handling name conflicts [ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx:38-102]().

**Sources:** [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:102-214](), [ui-next/src/pages/scheduler/Schedule.tsx:73-107](), [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts:45-86]()

---


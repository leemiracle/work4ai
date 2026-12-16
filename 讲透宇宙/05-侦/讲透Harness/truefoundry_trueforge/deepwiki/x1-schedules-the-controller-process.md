<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · extra page Schedules & the Controller Process · fetched 2026-11-13 -->

# Schedules & the Controller Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-sdk/src/api/resources/schedules/client/Client.ts](packages/trueforge-sdk/src/api/resources/schedules/client/Client.ts)
- [packages/trueforge-sdk/tests/wire/schedules.test.ts](packages/trueforge-sdk/tests/wire/schedules.test.ts)
- [packages/trueforge/.env.example](packages/trueforge/.env.example)
- [packages/trueforge/src/apis/schedules.ts](packages/trueforge/src/apis/schedules.ts)
- [packages/trueforge/src/config.ts](packages/trueforge/src/config.ts)
- [packages/trueforge/src/controller-main.ts](packages/trueforge/src/controller-main.ts)
- [packages/trueforge/src/controller.ts](packages/trueforge/src/controller.ts)
- [packages/trueforge/src/controller/scheduleDispatch.ts](packages/trueforge/src/controller/scheduleDispatch.ts)
- [packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts](packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts)
- [packages/trueforge/src/db/scheduleStore.ts](packages/trueforge/src/db/scheduleStore.ts)
- [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts](packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts)
- [packages/trueforge/src/routes/scheduleRoutes.ts](packages/trueforge/src/routes/scheduleRoutes.ts)
- [packages/trueforge/src/schemas/schedule.ts](packages/trueforge/src/schemas/schedule.ts)
- [packages/trueforge/tests/db/scheduleStoreContractSuite.ts](packages/trueforge/tests/db/scheduleStoreContractSuite.ts)
- [packages/trueforge/tests/unit/apis/schedules.test.ts](packages/trueforge/tests/unit/apis/schedules.test.ts)
- [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts](packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts)

</details>



This page provides a deep technical dive into the cron schedule subsystem within TrueForge (`packages/trueforge`). It covers schedule schemas, manifest validation, the unified `IScheduleStore` interface across SQLite and Postgres implementations, the background schedule dispatch loop, the Controller process entrypoint (`controller-main`), and manual immediate execution flows.

---

## 1. Schedule Schemas & Manifest Validation

Schedules bind a cron cadence and a task definition to a specific agent [packages/trueforge/src/db/scheduleStore.ts:38-47](). Every schedule is governed by a `ScheduleManifest` validated via Zod schemas [packages/trueforge/src/schemas/schedule.ts:80-90]().

When a schedule is created or updated, validation ensures that the cron expression is both syntactically and semantically valid [packages/trueforge/src/apis/schedules.ts:151-179](). Specifically, `validateManifest` rejects:
- Cron expressions that fail to produce any future trigger times using `nextTriggerAfter` [packages/trueforge/src/apis/schedules.ts:154-160]().
- Expressions where the minimum interval between ticks falls below `SCHEDULE_MIN_INTERVAL_SECONDS` (`minIntervalSeconds`) [packages/trueforge/src/apis/schedules.ts:163-178](), [packages/trueforge/src/schemas/schedule.ts:8]().

```mermaid
graph TD
  ClientRequest["Client Request"] --> validateManifest["validateManifest()"]
  validateManifest --> nextTriggerAfter["nextTriggerAfter()"]
  validateManifest --> minIntervalSeconds["minIntervalSeconds()"]
  nextTriggerAfter --> CheckTrigger{"Valid Future Trigger?"}
  minIntervalSeconds --> CheckInterval{"Interval >= Min Seconds?"}
  CheckTrigger -->|No| InvalidCronError["InvalidCronError"]
  CheckInterval -->|No| InvalidCronError
  CheckTrigger -->|Yes| Stored["Schedule Stored Successfully"]
  CheckInterval -->|Yes| Stored

  subgraph "Code Entity Space"
    validateManifest["validateManifest() in apis/schedules.ts"]
    nextTriggerAfter["nextTriggerAfter() in runtime/cron.ts"]
    minIntervalSeconds["minIntervalSeconds() in runtime/cron.ts"]
    InvalidCronError["InvalidCronError in schemas/schedule.ts"]
  end
```
*Figure 1: Schedule manifest validation flow connecting API router checks to cron utility functions.*

Sources: `[packages/trueforge/src/apis/schedules.ts:151-179]`, `[packages/trueforge/src/schemas/schedule.ts:1-194]`, `[packages/trueforge/src/db/scheduleStore.ts:38-47]`

---

## 2. ScheduleStore Interface & Implementations

The schedule subsystem persists records using `IScheduleStore`, which manages two tightly coupled tables: `schedule` (one row per cron binding) and `schedule_run` (rows for pending or historical execution runs) [packages/trueforge/src/db/scheduleStore.ts:1-15]().

### Store Architecture & Contract
- **Unified Store**: Because schedule mutations (create, pause, resume, cron update) must atomically reconcile pending runs, both tables share a single store contract (`IScheduleStore`) [packages/trueforge/src/db/scheduleStore.ts:5-10]().
- **Pending Run Synchronization**: When a schedule is active, exactly one `scheduled` run exists at a time, keyed by a unique run name generated via `cronRunName()` [packages/trueforge/src/db/scheduleStore.ts:29-31](). The helper `shouldSyncPendingRun()` determines whether status, cron, or timezone changes require dropping and regenerating the pending run [packages/trueforge/src/db/scheduleStore.ts:222-230]().
- **Database Backends**: Implemented by `SqliteScheduleStore` and `PostgresScheduleStore` [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:116](), `[packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:68]`. Postgres utilizes `SELECT … FOR UPDATE` locking via `getScheduleForUpdate()` to prevent concurrent updates during dispatch [packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:120-132]().

```mermaid
graph TD
  IScheduleStore["IScheduleStore"] --> SqliteScheduleStore["SqliteScheduleStore"]
  IScheduleStore --> PostgresScheduleStore["PostgresScheduleStore"]
  SqliteScheduleStore --> SqliteTable["Sqlite schedule & schedule_run tables"]
  PostgresScheduleStore --> PostgresTable["Postgres schedule & schedule_run tables"]
  SqliteScheduleStore --> SyncPending["_syncPendingRun()"]
  PostgresScheduleStore --> SyncPending
  SyncPending --> CronRunName["cronRunName()"]

  subgraph "Code Entity Space"
    IScheduleStore["IScheduleStore in db/scheduleStore.ts"]
    SqliteScheduleStore["SqliteScheduleStore in db/sqlite/schedule-store/SqliteScheduleStore.ts"]
    PostgresScheduleStore["PostgresScheduleStore in db/postgres/schedule-store/PostgresScheduleStore.ts"]
    SyncPending["#syncPendingRun()"]
    CronRunName["cronRunName() in db/scheduleStore.ts"]
  end
```
*Figure 2: IScheduleStore interface inheritance and persistence engine structure.*

Sources: `[packages/trueforge/src/db/scheduleStore.ts:1-297]`, `[packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:1-436]`, `[packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:1-382]`, `[packages/trueforge/tests/db/scheduleStoreContractSuite.ts:1-903]`

---

## 3. Schedule Dispatch Loop & Controller Process

Scheduled runs are dispatched autonomously by a background polling worker orchestrated by the Controller process.

### Dispatch Flow & Execution
1. **Polling & Listing**: `scheduleDispatchLoop` periodically queries `store.listScheduledRuns({ until: new Date(), limit })` to find runs whose `scheduled_for` instant has arrived [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:75-86]().
2. **Transaction Locking**: For each eligible run, the dispatcher opens a transaction using `withTransaction` and locks the schedule record [packages/trueforge/src/apis/schedules.ts:80-84]().
3. **Session & Turn Hand-off**: `startScheduleRun` ensures an agent session exists for the run (getting or creating via an external ID matching the run ID) and initiates a new turn containing the schedule's `task` string [packages/trueforge/src/apis/schedules.ts:92-122](), [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:137-164]().
4. **Next Run Generation**: Upon successful dispatch, the run status updates to `triggered`, and a new pending run is computed for the subsequent cron cycle [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:1-435]().

### Controller Entrypoint
The background worker compiles into a standalone binary entrypoint (`src/controller-main.ts`) bundled alongside the main HTTP server `src/main.ts` [packages/trueforge/src/config.ts:1-13]().

```mermaid
graph TD
  MainEntry["controller-main.ts"] --> DispatchLoop["scheduleDispatchLoop()"]
  DispatchLoop --> ListRuns["listScheduledRuns()"]
  ListRuns --> DispatchRuns["dispatchScheduledRuns()"]
  DispatchRuns --> Transact["withTransaction()"]
  Transact --> StartRun["startScheduleRun()"]
  StartRun --> GetSession["sessions.getOrCreateByExternalId()"]
  StartRun --> StartTurn["startTurnInProcess()"]

  subgraph "Code Entity Space"
    MainEntry["src/controller-main.ts"]
    DispatchLoop["scheduleDispatchLoop in controller/scheduleDispatch.ts"]
    ListRuns["listScheduledRuns in db/scheduleStore.ts"]
    DispatchRuns["dispatchScheduledRuns in controller/scheduleDispatch.ts"]
    StartRun["startScheduleRun in controller/scheduleDispatch.ts"]
  end
```
*Figure 3: Controller background dispatch loop execution architecture.*

Sources: `[packages/trueforge/src/config.ts:1-13]`, `[packages/trueforge/src/apis/schedules.ts:65-122]`, `[packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:1-225]`

---

## 4. Manual Runs & API Endpoints

In addition to autonomous cron cadence execution, users with appropriate permissions can trigger schedules immediately outside of their normal timeline [packages/trueforge/src/routes/scheduleRoutes.ts:131-172]().

- **Endpoint**: `POST /api/v1/schedules/runs` [packages/trueforge/src/routes/scheduleRoutes.ts:133]()
- **Behavior**: Uses `manualRunName()` to generate a unique run identifier (`manual-<uuid>`), which bypasses cron slot uniqueness constraints while executing the schedule's task payload immediately [packages/trueforge/src/db/scheduleStore.ts:33-36](), [packages/trueforge/src/routes/scheduleRoutes.ts:135-137]().
- **Authorization**: Handled by creator-only and agent access checks, verifying that the requesting subject created the schedule or holds sufficient permissions [packages/trueforge/src/apis/schedules.ts:181-186]().

Sources: `[packages/trueforge/src/apis/schedules.ts:1-529]`, `[packages/trueforge/src/routes/scheduleRoutes.ts:1-331]`, `[packages/trueforge/src/db/scheduleStore.ts:33-36]`

---


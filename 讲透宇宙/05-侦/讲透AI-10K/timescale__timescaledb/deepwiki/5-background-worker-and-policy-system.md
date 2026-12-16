<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 5 Background Worker and Policy System · fetched 2026-11-19 -->

# Background Worker and Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/policy_api.sql](sql/policy_api.sql)
- [src/bgw/job.c](src/bgw/job.c)
- [src/bgw/job.h](src/bgw/job.h)
- [src/bgw/job_stat.c](src/bgw/job_stat.c)
- [src/bgw/job_stat.h](src/bgw/job_stat.h)
- [src/bgw/scheduler.c](src/bgw/scheduler.c)
- [test/src/bgw/scheduler_mock.c](test/src/bgw/scheduler_mock.c)
- [tsl/src/bgw_policy/compression_api.c](tsl/src/bgw_policy/compression_api.c)
- [tsl/src/bgw_policy/compression_api.h](tsl/src/bgw_policy/compression_api.h)
- [tsl/src/bgw_policy/continuous_aggregate_api.c](tsl/src/bgw_policy/continuous_aggregate_api.c)
- [tsl/src/bgw_policy/continuous_aggregate_api.h](tsl/src/bgw_policy/continuous_aggregate_api.h)
- [tsl/src/bgw_policy/job.c](tsl/src/bgw_policy/job.c)
- [tsl/src/bgw_policy/job.h](tsl/src/bgw_policy/job.h)
- [tsl/src/bgw_policy/policies_v2.c](tsl/src/bgw_policy/policies_v2.c)
- [tsl/src/bgw_policy/policies_v2.h](tsl/src/bgw_policy/policies_v2.h)
- [tsl/src/bgw_policy/reorder_api.c](tsl/src/bgw_policy/reorder_api.c)
- [tsl/src/bgw_policy/retention_api.c](tsl/src/bgw_policy/retention_api.c)
- [tsl/src/bgw_policy/retention_api.h](tsl/src/bgw_policy/retention_api.h)
- [tsl/test/expected/bgw_db_scheduler.out](tsl/test/expected/bgw_db_scheduler.out)
- [tsl/test/expected/bgw_db_scheduler_fixed.out](tsl/test/expected/bgw_db_scheduler_fixed.out)
- [tsl/test/expected/cagg_policy.out](tsl/test/expected/cagg_policy.out)
- [tsl/test/sql/bgw_db_scheduler.sql](tsl/test/sql/bgw_db_scheduler.sql)
- [tsl/test/sql/bgw_db_scheduler_fixed.sql](tsl/test/sql/bgw_db_scheduler_fixed.sql)
- [tsl/test/sql/cagg_policy.sql](tsl/test/sql/cagg_policy.sql)

</details>



## Purpose and Scope

The Background Worker and Policy System provides automated maintenance and optimization capabilities for TimescaleDB hypertables through scheduled background jobs. This system manages periodic tasks such as compression, data retention, chunk reordering, and continuous aggregate refreshes.

This document covers the job scheduling framework, policy types, execution mechanisms, and catalog schema.

*   For details on policy types, see [Policy Types and Configuration](#5.1).
*   For details on the scheduling engine, see [Job Scheduling and Execution](#5.2).

## System Architecture

The background worker system consists of a job scheduler, policy execution framework, and catalog-based configuration storage. Jobs are registered in the catalog and executed by background worker processes at scheduled intervals.

The core of the system is the scheduler, which runs in a separate process and manages a pool of workers. It monitors the `bgw_job` catalog table to determine when a job is due for execution.

### Code Entity Relationship Diagram

This diagram maps high-level system components to their specific code identifiers and file locations.

```mermaid
graph TB
    subgraph "Scheduler Process [src/bgw/scheduler.c]"
        SCHED_MAIN["ts_bgw_scheduler_main()"]
        SCHED_PROC["ts_bgw_scheduler_process()"]
        START_WORKER["ts_bgw_start_worker()"]
    end
    
    subgraph "Catalog Storage [src/ts_catalog/catalog.h]"
        BGW_JOB["_timescaledb_catalog.bgw_job"]
        BGW_STAT["_timescaledb_internal.bgw_job_stat"]
    end
    
    subgraph "Worker Execution [src/bgw/job.c]"
        ENTRY["ts_bgw_job_entrypoint()"]
        EXEC["ts_bgw_job_execute()"]
        MARK_START["ts_bgw_job_stat_mark_start()"]
    end

    subgraph "Policy Logic [tsl/src/bgw_policy/]"
        RET_PROC["policy_retention_proc()"]
        COMP_PROC["policy_compression_proc()"]
        CAGG_PROC["policy_refresh_cagg_proc()"]
    end

    SCHED_MAIN --> SCHED_PROC
    SCHED_PROC --> START_WORKER
    START_WORKER --> ENTRY
    ENTRY --> EXEC
    EXEC --> MARK_START
    EXEC --> RET_PROC
    EXEC --> COMP_PROC
    EXEC --> CAGG_PROC
    
    SCHED_PROC -. "reads" .-> BGW_JOB
    MARK_START -. "updates" .-> BGW_STAT
```
**Sources:** [src/bgw/scheduler.c:53-54](), [src/bgw/scheduler.c:116-118](), [src/bgw/job.c:56-56](), [src/bgw/job.c:80-92](), [tsl/src/bgw_policy/continuous_aggregate_api.c:244-245]()

## Job Catalog Schema

Jobs are defined in the `_timescaledb_catalog.bgw_job` table with execution statistics tracked in `_timescaledb_internal.bgw_job_stat`.

### Job Definition (`BgwJob`)
The `BgwJob` struct and the corresponding catalog table define how a job should behave.

| Column/Field | Type | Description |
|:---|:---|:---|
| `id` | `int32` | Unique job identifier [src/bgw/job.h:50]() |
| `schedule_interval` | `Interval` | Frequency of execution [src/bgw/job.c:235-239]() |
| `max_runtime` | `Interval` | Max time a job is allowed to run [src/bgw/job.c:241-245]() |
| `proc_name` | `Name` | The stored procedure to execute (e.g., `policy_compression`) |
| `config` | `Jsonb` | Opaque configuration blob passed to the policy [src/bgw/job.c:115-132]() |
| `fixed_schedule` | `bool` | If true, aligns next start to bucket boundaries [src/bgw/job_stat.c:192-192]() |

### Job Statistics (`BgwJobStat`)
Execution history is tracked to handle retries and scheduling.

| Column/Field | Type | Description |
|:---|:---|:---|
| `last_start` | `TimestampTz` | Start of the most recent run [src/bgw/job_stat.c:142-142]() |
| `last_finish` | `TimestampTz` | Completion of the most recent run [src/bgw/job_stat.c:143-143]() |
| `next_start` | `TimestampTz` | When the scheduler will next pick up this job [src/bgw/job_stat.c:144-144]() |
| `total_runs` | `int64` | Cumulative run count [src/bgw/job_stat.c:146-146]() |

**Sources:** [src/bgw/job.h:48-52](), [src/bgw/job.c:227-245](), [src/bgw/job_stat.c:142-146]()

## Policy Types and Configuration

Policies are higher-level abstractions built on top of the Background Worker system. They provide the logic for specific maintenance tasks.

*   **Retention Policy**: Uses `policy_retention_proc` to drop chunks older than a threshold [tsl/src/bgw_policy/job.c:65-77]().
*   **Compression Policy**: Uses `policy_compression_proc` or `policy_recompression_proc` to move data to columnar storage [tsl/src/bgw_policy/compression_api.c:91-105]().
*   **Continuous Aggregate Policy**: Uses `policy_refresh_cagg_proc` to incrementally update materialized views [tsl/src/bgw_policy/continuous_aggregate_api.c:244-257]().
*   **Reorder Policy**: Uses `policy_reorder_proc` to re-sort data on disk based on a specific index [tsl/src/bgw_policy/reorder_api.c:118-132]().

For detailed configuration parameters for each type, see [Policy Types and Configuration](#5.1).

## Job Scheduling and Execution

The scheduler (`ts_bgw_scheduler_main`) operates in a loop, waking up when jobs are due or when it receives a signal.

### Execution Flow
1.  **Selection**: The scheduler scans `bgw_job` and `bgw_job_stat` to find jobs where `next_start` has passed.
2.  **Launching**: It calls `ts_bgw_start_worker`, which uses PostgreSQL's `RegisterDynamicBackgroundWorker` [src/bgw/scheduler.c:136-137]().
3.  **Entrypoint**: The worker starts at `ts_bgw_job_entrypoint`, which prepares the environment and calls `ts_bgw_job_execute` [src/bgw/job.c:56-56]().
4.  **Policy Call**: `ts_bgw_job_execute` looks up the procedure defined in the job and executes it [src/bgw/job.h:91-91]().
5.  **Completion**: Upon finishing, `ts_bgw_job_stat_mark_end` is called to record success/failure and calculate the next execution time [src/bgw/scheduler.c:169-174]().

### Scheduling Logic Diagram

```mermaid
sequenceDiagram
    participant S as Scheduler [scheduler.c]
    participant C as Catalog [bgw_job]
    participant W as Worker Process [job.c]
    participant P as Policy [compression_api.c]

    S->>C: Scan for due jobs (next_start <= now)
    S->>W: ts_bgw_start_worker()
    activate W
    W->>C: ts_bgw_job_stat_mark_start()
    W->>P: Execute policy procedure
    P-->>W: Return Success/Failure
    W->>C: ts_bgw_job_stat_mark_end()
    deactivate W
    S->>C: Calculate next_start based on schedule_interval
```
**Sources:** [src/bgw/scheduler.c:116-144](), [src/bgw/job.c:80-92](), [src/bgw/job_stat.c:129-170](), [src/bgw/job_stat.c:190-230]()

For more details on retry logic and statistics tracking, see [Job Scheduling and Execution](#5.2).

---


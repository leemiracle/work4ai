<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 4 Automation and Scheduling · fetched 2026-11-19 -->

# Automation and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_modules/dagit/dagit_tests/test_cli.py](python_modules/dagit/dagit_tests/test_cli.py)
- [python_modules/dagster/dagster/_core/definitions/asset_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/asset_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/automation_condition_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/automation_condition_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/automation_tick_evaluation_context.py](python_modules/dagster/dagster/_core/definitions/automation_tick_evaluation_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_evaluator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_evaluator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_tester.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_condition_tester.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_context.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/automation_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/legacy_context.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/legacy_context.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/rule_condition.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/rule_condition.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/__init__.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/any_downstream_conditions_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/any_downstream_conditions_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/boolean_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/boolean_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/check_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/check_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/dep_operators.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/dep_operators.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/newly_true_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/newly_true_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/since_operator.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/since_operator.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/utils.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operators/utils.py)
- [python_modules/dagster/dagster/_core/definitions/multi_asset_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/multi_asset_sensor_definition.py)
- [python_modules/dagster/dagster/_core/definitions/run_config.py](python_modules/dagster/dagster/_core/definitions/run_config.py)
- [python_modules/dagster/dagster/_core/definitions/run_request.py](python_modules/dagster/dagster/_core/definitions/run_request.py)
- [python_modules/dagster/dagster/_core/definitions/run_status_sensor_definition.py](python_modules/dagster/dagster/_core/definitions/run_status_sensor_definition.py)
- [python_modules/dagster/dagster/_core/instance/methods/scheduling_methods.py](python_modules/dagster/dagster/_core/instance/methods/scheduling_methods.py)
- [python_modules/dagster/dagster/_core/scheduler/instigation.py](python_modules/dagster/dagster/_core/scheduler/instigation.py)
- [python_modules/dagster/dagster/_core/scheduler/scheduler.py](python_modules/dagster/dagster/_core/scheduler/scheduler.py)
- [python_modules/dagster/dagster/_core/test_utils.py](python_modules/dagster/dagster/_core/test_utils.py)
- [python_modules/dagster/dagster/_core/workspace/workspace.py](python_modules/dagster/dagster/_core/workspace/workspace.py)
- [python_modules/dagster/dagster/_daemon/asset_daemon.py](python_modules/dagster/dagster/_daemon/asset_daemon.py)
- [python_modules/dagster/dagster/_daemon/daemon.py](python_modules/dagster/dagster/_daemon/daemon.py)
- [python_modules/dagster/dagster/_daemon/sensor.py](python_modules/dagster/dagster/_daemon/sensor.py)
- [python_modules/dagster/dagster/_scheduler/scheduler.py](python_modules/dagster/dagster/_scheduler/scheduler.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_external_asset_graph.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_external_asset_graph.py)
- [python_modules/dagster/dagster_tests/core_tests/test_data_time.py](python_modules/dagster/dagster_tests/core_tests/test_data_time.py)
- [python_modules/dagster/dagster_tests/core_tests/workspace_tests/test_request_context.py](python_modules/dagster/dagster_tests/core_tests/workspace_tests/test_request_context.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_asset_sensor_run.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_asset_sensor_run.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_pythonic_resources.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_pythonic_resources.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_run_status_sensors.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_run_status_sensors.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_failure_recovery.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_failure_recovery.py)
- [python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_run.py](python_modules/dagster/dagster_tests/daemon_sensor_tests/test_sensor_run.py)
- [python_modules/dagster/dagster_tests/daemon_tests/conftest.py](python_modules/dagster/dagster_tests/daemon_tests/conftest.py)
- [python_modules/dagster/dagster_tests/daemon_tests/test_backfill_failure_recovery.py](python_modules/dagster/dagster_tests/daemon_tests/test_backfill_failure_recovery.py)
- [python_modules/dagster/dagster_tests/daemon_tests/test_dagster_daemon.py](python_modules/dagster/dagster_tests/daemon_tests/test_dagster_daemon.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_check_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_dep_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_dep_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_on_cron_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_on_cron_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_since_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_since_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_updated_since_cron_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_updated_since_cron_condition.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/fundamentals/test_result_value_hash.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/fundamentals/test_result_value_hash.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/test_asset_daemon.py](python_modules/dagster/dagster_tests/declarative_automation_tests/daemon_tests/test_asset_daemon.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/scenario_utils/scenario_specs.py](python_modules/dagster/dagster_tests/declarative_automation_tests/scenario_utils/scenario_specs.py)
- [python_modules/dagster/dagster_tests/general_tests/asset_graph_differ_tests/test_asset_graph_differ.py](python_modules/dagster/dagster_tests/general_tests/asset_graph_differ_tests/test_asset_graph_differ.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_pythonic_resources.py](python_modules/dagster/dagster_tests/scheduler_tests/test_pythonic_resources.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_failure_recovery.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_failure_recovery.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_run.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_run.py)
- [python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_timezones.py](python_modules/dagster/dagster_tests/scheduler_tests/test_scheduler_timezones.py)

</details>



Dagster provides automated execution mechanisms to trigger asset materializations and job runs without manual intervention. The automation system consists of three primary mechanisms:

1.  **Declarative Automation**: Defines when assets should be materialized using composable condition expressions (`AutomationCondition`).
2.  **Sensors**: Python functions that evaluate at regular intervals and can trigger runs based on external events or state.
3.  **Schedules**: Time-based triggers that launch runs according to cron schedules.

All automated execution is coordinated by daemon processes that continuously evaluate conditions and submit runs to the Dagster instance.

For details on defining assets, see [Asset Definitions and Decorators](#2.2). For information on the asset daemon implementation, see [Asset Daemon and Tick System](#4.3).

## System Architecture

The automation system operates through a daemon-based architecture where background processes evaluate automation logic and submit runs.

Title: High-Level Automation Architecture

```mermaid
graph TB
    subgraph "Daemon_Processes"
        AssetDaemon["AssetDaemon<br/>dagster._daemon.asset_daemon.AssetDaemon"]
        SensorDaemon["SensorDaemon<br/>execute_sensor_iteration_loop()"]
        ScheduleDaemon["SchedulerDaemon<br/>launch_scheduled_runs()"]
    end
    
    subgraph "User_Definitions"
        AutomationCondition["AutomationCondition<br/>@asset(automation_condition=...)"]
        SensorDef["SensorDefinition<br/>@sensor / @asset_sensor"]
        ScheduleDef["ScheduleDefinition<br/>@schedule"]
    end
    
    subgraph "Storage_and_State"
        InstigatorState["InstigatorState<br/>dagster._core.scheduler.instigation"]
        TickStorage["InstigatorTick<br/>Tick history and status"]
        EventLog["EventLogStorage<br/>Asset materializations"]
    end
    
    subgraph "Execution"
        RunRequest["RunRequest<br/>dagster._core.definitions.run_request"]
        RunCoordinator["RunCoordinator<br/>Queues and launches runs"]
    end
    
    AutomationCondition --> AssetDaemon
    SensorDef --> SensorDaemon
    ScheduleDef --> ScheduleDaemon
    
    AssetDaemon --> InstigatorState
    SensorDaemon --> InstigatorState
    ScheduleDaemon --> InstigatorState
    
    AssetDaemon --> TickStorage
    SensorDaemon --> TickStorage
    ScheduleDaemon --> TickStorage
    
    EventLog --> AssetDaemon
    EventLog --> SensorDaemon
    
    AssetDaemon --> RunRequest
    SensorDaemon --> RunRequest
    ScheduleDaemon --> RunRequest
    
    RunRequest --> RunCoordinator
```

Sources: [dagster/_daemon/asset_daemon.py:373-458](), [dagster/_daemon/sensor.py:345-396](), [dagster/_scheduler/scheduler.py:194-268](), [dagster/_core/scheduler/instigation.py:63-110]()

## Automation Mechanisms

### Declarative Automation

Declarative automation uses `AutomationCondition` objects attached to asset definitions to specify materialization logic. Conditions can express rules like "materialize when missing" or "materialize when upstream assets update" using composable operators.

```python
from dagster import asset, AutomationCondition

@asset(automation_condition=AutomationCondition.eager())
def my_asset():
    return compute_data()
```

The `AssetDaemon` continuously evaluates these conditions and submits runs for assets whose conditions evaluate to true. Conditions are evaluated as sensor ticks, with state maintained through `AssetDaemonCursor` objects stored in `InstigatorState`.

**Key Components:**
*   `AutomationCondition`: Base class for defining automation logic [dagster/_core/definitions/declarative_automation/automation_condition.py:65-150]().
*   `AutomationContext`: Provides evaluation context including asset graph and partition information [dagster/_core/definitions/declarative_automation/automation_context.py:53-130]().
*   `AutomationConditionSensorDefinition`: Wraps conditions as sensor definitions for daemon evaluation [dagster/_core/definitions/automation_condition_sensor_definition.py:84-146]().

For detailed information on condition types and evaluation, see [Declarative Automation](#4.1).

Sources: [dagster/_core/definitions/declarative_automation/automation_condition.py:65-150](), [dagster/_daemon/asset_daemon.py:746-926](), [dagster/_core/definitions/automation_condition_sensor_definition.py:84-146]()

### Sensors

Sensors are Python functions that run at regular intervals to check for external state changes or events and generate run requests.

```python
from dagster import sensor, RunRequest

@sensor(job=my_job, minimum_interval_seconds=30)
def my_sensor(context):
    new_files = check_for_new_files()
    if new_files:
        return RunRequest(run_key=new_files[0])
```

The sensor daemon (`execute_sensor_iteration_loop`) continuously evaluates all running sensors according to their `minimum_interval_seconds` setting [dagster/_daemon/sensor.py:72-100]().

**Sensor Types:**
*   `@sensor`: General-purpose sensors that yield `RunRequest` objects.
*   `@asset_sensor`: Sensors that monitor specific asset materializations.
*   `@multi_asset_sensor`: Sensors that monitor multiple assets with advanced cursor management [dagster/_core/definitions/multi_asset_sensor_definition.py:19-21]().
*   `@run_status_sensor`: Sensors that react to run status changes [dagster/_core/definitions/run_status_sensor_definition.py:1-10]().

For implementation details, see [Sensors and Schedules](#4.2).

Sources: [dagster/_daemon/sensor.py:345-501](), [dagster/_core/definitions/sensor_definition.py:31-60]()

### Schedules

Schedules trigger runs at specified times using cron syntax.

```python
from dagster import schedule

@schedule(cron_schedule="0 0 * * *", job=my_job)
def daily_schedule(context):
    return {"ops": {"my_op": {"config": {"date": context.scheduled_execution_time}}}}
```

The scheduler daemon (`launch_scheduled_runs`) evaluates schedules once per minute, launching runs for any schedules whose cron conditions have triggered since the last evaluation [dagster/_scheduler/scheduler.py:158-163]().

**Schedule Features:**
*   Cron-based scheduling with timezone support [dagster/_core/definitions/schedule_definition.py:17-40]().
*   Union schedules (multiple cron expressions).
*   Partition-aware scheduling for time-partitioned assets.
*   Configurable max catchup runs to handle daemon downtime [dagster/_core/scheduler/scheduler.py:33-33]().

For implementation details, see [Sensors and Schedules](#4.2).

Sources: [dagster/_scheduler/scheduler.py:194-268](), [dagster/_core/definitions/schedule_definition.py:17-40]()

## Tick-Based Evaluation

All automation mechanisms operate on a tick-based evaluation model. Each evaluation creates an `InstigatorTick` record that tracks state transitions and execution history.

Title: Tick Lifecycle and State Management

```mermaid
graph LR
    subgraph "Tick_Creation"
        TickData["TickData<br/>dagster._core.scheduler.instigation"]
        InstigatorTick["instance.create_tick()"]
        TickStatus_S["TickStatus.STARTED"]
    end
    
    subgraph "Evaluation"
        EvaluateCondition["Evaluate automation logic"]
        GenerateRequests["Generate RunRequest objects"]
        ReserveRunIds["Reserve run IDs"]
    end
    
    subgraph "Completion"
        UpdateTick["instance.update_tick()"]
        FinalStatus["TickStatus.SUCCESS/FAILURE/SKIPPED"]
        PersistCursor["Update InstigatorState cursor"]
    end
    
    TickData --> InstigatorTick
    InstigatorTick --> TickStatus_S
    TickStatus_S --> EvaluateCondition
    EvaluateCondition --> GenerateRequests
    GenerateRequests --> ReserveRunIds
    ReserveRunIds --> UpdateTick
    UpdateTick --> FinalStatus
    FinalStatus --> PersistCursor
```

**Tick Retention:**
Ticks are retained according to instance-level retention policies configured per tick status [dagster/_daemon/sensor.py:120-130]().

| Status | Default Retention | Purpose |
| :--- | :--- | :--- |
| `SUCCESS` | 7 days | Recent successful evaluations |
| `FAILURE` | 30 days | Error debugging |
| `STARTED` | Indefinite | Active evaluations |
| `SKIPPED` | 1 day | Lightweight history |

Sources: [dagster/_core/scheduler/instigation.py:180-350](), [dagster/_daemon/sensor.py:503-578](), [dagster/_daemon/asset_daemon.py:237-371]()

## State and Cursor Management

Automation state is persisted through `InstigatorState` records that store statuses, cursors for incremental evaluation, and last tick timestamps.

Title: InstigatorState Storage Model

```mermaid
graph TB
    subgraph "User_Code"
        SensorDef["@sensor definition"]
        ScheduleDef["@schedule definition"]
        AutomationCond["automation_condition on asset"]
    end
    
    subgraph "InstigatorState_Record"
        OriginId["origin_id<br/>RemoteInstigatorOrigin"]
        SelectorId["selector_id<br/>JobSubsetSelector"]
        Status["InstigatorStatus<br/>RUNNING/STOPPED"]
        InstigatorData["InstigatorData<br/>Type-specific data"]
    end
    
    subgraph "Type-Specific_Data"
        SensorData["SensorInstigatorData<br/>cursor, last_tick_timestamp"]
        ScheduleData["ScheduleInstigatorData<br/>last_iteration_timestamp"]
    end
    
    subgraph "Storage"
        ScheduleStorage["ScheduleStorage interface"]
        SqliteImpl["SqliteScheduleStorage"]
        PostgresImpl["PostgresScheduleStorage"]
    end
    
    SensorDef --> OriginId
    ScheduleDef --> OriginId
    AutomationCond --> OriginId
    
    OriginId --> InstigatorData
    Status --> InstigatorData
    
    InstigatorData --> SensorData
    InstigatorData --> ScheduleData
    
    InstigatorData --> ScheduleStorage
    ScheduleStorage --> SqliteImpl
    ScheduleStorage --> PostgresImpl
```

**Cursor Serialization:**
For automation conditions, cursors are managed via `AssetDaemonCursor` [dagster/_core/definitions/asset_daemon_cursor.py:21-25](). These cursors are serialized and stored to allow efficient incremental evaluation, tracking per-asset and per-condition state [dagster/_daemon/asset_daemon.py:199-235]().

Sources: [dagster/_core/scheduler/instigation.py:265-400](), [dagster/_daemon/asset_daemon.py:199-235](), [dagster/_core/definitions/asset_daemon_cursor.py:21-25]()

## Automation Condition Sensors

The `AutomationConditionSensorDefinition` bridges declarative automation conditions with the sensor system, enabling automation conditions to be evaluated as sensors.

### Integration Architecture

| Component | Purpose | Key Methods |
| :--- | :--- | :--- |
| `AutomationConditionSensorDefinition` | Wraps automation conditions as sensors | `_evaluate()` |
| `AutomationTickEvaluationContext` | Provides evaluation context for automation ticks | `evaluate()` |
| `AssetDaemonCursor` | Maintains state between evaluations | `backcompat_deserialize_asset_daemon_cursor_str()` |

The sensor definition automatically creates a sensor that evaluates the provided `AutomationCondition` for selected assets, generates `RunRequest` objects, and maintains evaluation state through serialized cursors [dagster/_core/definitions/automation_condition_sensor_definition.py:30-72]().

Sources: [dagster/_core/definitions/automation_condition_sensor_definition.py:30-146](), [dagster/_core/definitions/automation_tick_evaluation_context.py:33-35](), [dagster/_daemon/asset_daemon.py:21-25]()

---


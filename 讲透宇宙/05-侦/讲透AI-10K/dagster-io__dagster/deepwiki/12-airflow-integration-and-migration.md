<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 12 Airflow Integration and Migration · fetched 2026-11-19 -->

# Airflow Integration and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_modules/dagster-test/dagster_test/utils/definitions_execute_in_process.py](python_modules/dagster-test/dagster_test/utils/definitions_execute_in_process.py)
- [python_modules/dagster/dagster/_core/execution/execute_in_process.py](python_modules/dagster/dagster/_core/execution/execute_in_process.py)
- [python_modules/dagster/dagster/components/component/component_loader.py](python_modules/dagster/dagster/components/component/component_loader.py)
- [python_modules/dagster/dagster/components/component_scaffolding.py](python_modules/dagster/dagster/components/component_scaffolding.py)
- [python_modules/dagster/dagster/components/scaffold/scaffold.py](python_modules/dagster/dagster/components/scaffold/scaffold.py)
- [python_modules/dagster/dagster_tests/execution_tests/execute_job_tests/test_job.py](python_modules/dagster/dagster_tests/execution_tests/execute_job_tests/test_job.py)
- [python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_execute_in_process.py](python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_execute_in_process.py)
- [python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_expectations.py](python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_expectations.py)
- [python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_failure.py](python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_failure.py)
- [python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_timing.py](python_modules/dagster/dagster_tests/execution_tests/misc_execution_tests/test_timing.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/job_builder.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/job_builder.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/__init__.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/__init__.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/event_stream.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/event_stream.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/utils.py](python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/utils.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_component_defs.py](python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_component_defs.py)
- [python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_monitoring_job.py](python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_monitoring_job.py)
- [python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_components.py](python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_components.py)
- [python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_jobs.py](python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_jobs.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli/scaffold.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli/scaffold.py)
- [python_modules/libraries/dagster-dg-core/dagster_dg_core/component.py](python_modules/libraries/dagster-dg-core/dagster_dg_core/component.py)

</details>



The `dagster-airlift` library provides a framework for integrating Apache Airflow with Dagster. It is designed to facilitate a "migration-in-place" strategy, allowing teams to gain visibility into their existing Airflow pipelines, peer them with Dagster assets, and gradually migrate execution to Dagster without a "big bang" cutover.

### Overview of Integration Patterns

The integration follows a progressive lifecycle that moves from external observation to full Dagster native execution. This process is managed through the `dagster-airlift` package, which provides the necessary abstractions to bridge the two systems.

| Stage | Description |
| :--- | :--- |
| **Peering** | Establishing a connection to an Airflow instance and representing its DAGs as Dagster assets. |
| **Observing** | Using sensors to automatically poll Airflow for task completions and record them as materializations in Dagster. |
| **Migrating** | Selectively moving logic from Airflow tasks to Dagster assets while maintaining cross-system dependencies. |

### System Relationship

The following diagram illustrates how `dagster-airlift` bridges the Airflow and Dagster environments by mapping Airflow tasks to Dagster assets.

**Airflow-Dagster Mapping Architecture**
```mermaid
graph TD
    subgraph "Airflow Environment"
        A_DAG["DAG (airflow.models.dag.DAG)"]
        A_TASK["Task (airflow.models.baseoperator.BaseOperator)"]
        A_DB[("Airflow Metadata DB")]
    end

    subgraph "Dagster Environment (dagster-airlift)"
        D_INST["AirflowInstance"]
        D_SENSE["Airflow Monitoring Sensor"]
        D_ASSET["Dagster Asset (@asset)"]
    end

    D_INST -.->|Connects to| A_DB
    D_SENSE -.->|Polls| D_INST
    D_SENSE -.->|Reports Materialization| D_ASSET
    D_ASSET -.->|Represents| A_TASK
```
Sources:
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:29-30`
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:94-131`

---

### Airlift Core Architecture

The core of the integration relies on the `AirflowInstance` abstraction, which defines how Dagster communicates with a specific Airflow deployment. This architecture enables Dagster to act as a "control plane" across multiple Airflow instances.

Key components include:
- **`AirflowInstance`**: A configuration object, often defined as a `Component` [python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:200-201] that points to an Airflow deployment's API and metadata. It can be scaffolded using the `dg scaffold` CLI command [python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_component_defs.py:130-142] to generate a `defs.yaml` or `component.py` file.
- **Asset Mapping**: Logic that translates Airflow DAG and Task IDs into Dagster `AssetKey` identifiers. This is handled by functions like `_get_dag_to_spec_mapping` [python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:35] and `construct_dag_jobs` [python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:36].
- **Sensor-based Observation**: Automated processes that monitor Airflow's execution state and update Dagster's asset graph in real-time. This is primarily managed by the `build_airflow_monitoring_defs` function [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:62-68], which creates a monitoring job and a sensor. The `AirflowMonitoringJobSensorCursor` [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:39-59] tracks the state of the monitoring process.

For more details on the underlying classes and synchronization logic, see [Airflow Integration Core Architecture](#12.1).

Sources:
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:200-201`
- `python_modules/libraries/dagster-airlift/dagster_airlift_tests/unit_tests/core_tests/test_component_defs.py:130-142`
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/components/airflow_instance/component.py:35-36`
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:62-68`
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:39-59`

---

### Airflow Migration Tutorial and Patterns

Migration with Airlift is not an all-or-nothing process. The framework supports complex topologies, including federation (unifying multiple Airflow instances) and proxied execution.

#### Migration Stages
1. **Initial State**: Airflow DAGs run independently.
2. **Peered State**: Dagster definitions are created that mirror the Airflow structure.
3. **Observed State**: Dagster tracks the status of Airflow runs using `dagster-airlift` sensors. The `airflow_monitoring_job_sensor` [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:99-101] is responsible for this.
4. **Proxied/Migrated State**: Specific tasks are moved to Dagster, but they may still trigger downstream Airflow tasks or be triggered by upstream Airflow tasks. The `persist_events` function [python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/event_stream.py:58-58] handles the persistence of Airflow events into Dagster's event log, allowing for detailed observation.

The tutorial examples demonstrate how to organize these stages within a project, typically separating `dagster_defs` from `airflow_dags` while sharing logic via a `shared` module.

For a step-by-step guide on implementing these patterns, see [Airflow Migration Tutorial and Patterns](#12.2).

Sources:
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/builder.py:99-101`
- `python_modules/libraries/dagster-airlift/dagster_airlift/core/monitoring_job/event_stream.py:58-58`

---

### Project Structure Example

A typical project utilizing `dagster-airlift` follows a structured layout to manage the coexistence of both orchestrators:

| Directory | Purpose |
| :--- | :--- |
| `dagster_defs/` | Contains Dagster `Definitions`. Often includes a `stages/` sub-directory for different migration phases. |
| `airflow_dags/` | The source of truth for existing Airflow DAG definitions. |
| `shared/` | Shared Python and SQL code used by both Airflow operators and Dagster assets. |
| `proxied_state/` | (Optional) Files used to manage the migration state of individual DAGs. |

Sources:
- `python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_jobs.py:37-37`
- `python_modules/libraries/dagster-airlift/kitchen-sink/kitchen_sink_tests/integration_tests/test_e2e_components.py:31-31`

---


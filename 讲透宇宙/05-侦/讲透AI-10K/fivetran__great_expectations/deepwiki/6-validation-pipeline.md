<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 6 Validation Pipeline · fetched 2026-11-19 -->

# Validation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



The **Validation Pipeline** in Great Expectations (GX) is the end-to-end orchestration process that verifies data against defined Expectations. It transforms raw data into structured `ExpectationSuiteValidationResult` objects through a series of coordinated steps involving Batch retrieval, metric computation, and result aggregation.

## Pipeline Overview

The pipeline typically starts at the `Checkpoint` level, which acts as the entry point for production workflows. It flows down through `ValidationDefinition` to the `Validator`, which utilizes the `ExecutionEngine` to resolve data metrics.

### High-Level Execution Flow

The following diagram maps the logical flow of validation to the primary code entities responsible for each stage:

```mermaid
graph TD
    subgraph "Orchestration Layer"
        CP["Checkpoint.run()"] -- "Iterates over" --> VD["ValidationDefinition.run()"]
    end

    subgraph "Execution Layer"
        VD -- "Instantiates" --> V["Validator"]
        V -- "Builds" --> VG["ValidationGraph"]
        VG -- "Resolves via" --> MC["MetricsCalculator"]
        MC -- "Executes on" --> EE["ExecutionEngine"]
    end

    subgraph "Aggregation & Action Layer"
        MC -- "Metrics" --> EVR["ExpectationValidationResult"]
        EVR -- "Collected into" --> ESVR["ExpectationSuiteValidationResult"]
        ESVR -- "Returned to" --> CR["CheckpointResult"]
        CR -- "Triggers" --> VA["ValidationAction (e.g., Slack, Data Docs)"]
    end

    style CP stroke-width:2px
    style VD stroke-width:2px
    style V stroke-width:2px
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:270-320](), [great_expectations/core/validation_definition.py:215-260](), [great_expectations/validator/validator.py:900-950]()

---

## Key Components

### 1. Checkpoint and ValidationDefinition
The `Checkpoint` is the top-level orchestrator. It manages one or more `ValidationDefinition` objects, which pair a `BatchDefinition` (the data) with an `ExpectationSuite` (the rules).

*   **Checkpoint**: Handles the `run()` lifecycle, ensures all resources are "fresh" (persisted and up-to-date), and manages the execution of `ValidationAction` plugins after results are generated.
*   **ValidationDefinition**: The atomic unit of validation. It is responsible for retrieving the `Batch` and calling the `Validator`.

For details on orchestration and freshness checks, see **[Checkpoint and ValidationDefinition](#6.1)**.

**Sources:** [great_expectations/checkpoint/checkpoint.py:69-89](), [great_expectations/core/validation_definition.py:65-75]()

### 2. Validator and Metric Resolution
The `Validator` is the workhorse of the pipeline. It does not calculate values directly but coordinates the translation of Expectations into a `ValidationGraph`.

*   **Metric Resolution**: The `ValidationGraph` breaks down Expectations into a tree of required metrics (e.g., `column.mean`, `column.max`).
*   **MetricsCalculator**: Resolves the graph by dispatching requests to the `ExecutionEngine` (Pandas, Spark, or SQLAlchemy).
*   **Result Aggregation**: Once metrics are resolved, the `Validator` evaluates the Expectation's success logic and populates an `ExpectationValidationResult`.

For details on the graph resolution and metrics, see **[Validator and Metric Resolution](#6.2)**.

**Sources:** [great_expectations/validator/validator.py:130-141](), [great_expectations/validator/validation_graph.py:20-50]()

### 3. Validation Actions and Notifications
Once validation is complete, the `Checkpoint` processes the `CheckpointResult` using `ValidationAction` objects. These are configurable plugins that allow the system to respond to data quality events.

*   **Notifications**: Built-in actions for Slack, Microsoft Teams, Email, PagerDuty, and Opsgenie.
*   **Data Docs**: The `UpdateDataDocsAction` automatically regenerates human-readable HTML reports.
*   **Context Sharing**: The `ActionContext` allows actions to share state or results (e.g., a notification action including a link generated by a previous Data Docs action).

For details on built-in actions and the plugin framework, see **[Validation Actions and Notifications](#6.3)**.

**Sources:** [great_expectations/checkpoint/actions.py:92-121](), [great_expectations/checkpoint/actions.py:194-200]()

---

## Entity Mapping: Code to Logic

This diagram bridges the natural language concepts of the pipeline to the specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant User
    participant CP as Checkpoint
    participant VD as ValidationDefinition
    participant V as Validator
    participant MC as MetricsCalculator
    participant EE as ExecutionEngine

    User->>CP: run()
    activate CP
    CP->>CP: _run_validation_definitions()
    CP->>VD: run()
    activate VD
    VD->>V: graph_validate()
    activate V
    V->>MC: resolve_metrics()
    activate MC
    MC->>EE: resolve_metric_bundle()
    EE-->>MC: Metric Values
    deactivate MC
    V-->>VD: ExpectationSuiteValidationResult
    deactivate V
    VD-->>CP: Validation Result
    deactivate VD
    CP->>CP: _run_actions()
    CP-->>User: CheckpointResult
    deactivate CP
```

**Sources:** [great_expectations/checkpoint/checkpoint.py:270-350](), [great_expectations/core/validation_definition.py:215-250](), [great_expectations/validator/validator.py:960-1000](), [great_expectations/validator/metrics_calculator.py:250-300]()

---


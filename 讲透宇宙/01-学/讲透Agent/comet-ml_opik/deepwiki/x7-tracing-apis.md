<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Tracing APIs · fetched 2026-11-13 -->

# Tracing APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/log_traces.mdx](apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/log_traces.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/sdk_configuration.mdx](apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/sdk_configuration.mdx)
- [sdks/python/examples/resume_evaluation.py](sdks/python/examples/resume_evaluation.py)
- [sdks/python/src/opik/api_objects/constants.py](sdks/python/src/opik/api_objects/constants.py)
- [sdks/python/src/opik/api_objects/dataset/dataset.py](sdks/python/src/opik/api_objects/dataset/dataset.py)
- [sdks/python/src/opik/api_objects/dataset/rest_operations.py](sdks/python/src/opik/api_objects/dataset/rest_operations.py)
- [sdks/python/src/opik/api_objects/experiment/experiment.py](sdks/python/src/opik/api_objects/experiment/experiment.py)
- [sdks/python/src/opik/api_objects/opik_client.py](sdks/python/src/opik/api_objects/opik_client.py)
- [sdks/python/src/opik/decorator/arguments_helpers.py](sdks/python/src/opik/decorator/arguments_helpers.py)
- [sdks/python/src/opik/decorator/base_track_decorator.py](sdks/python/src/opik/decorator/base_track_decorator.py)
- [sdks/python/src/opik/decorator/context_manager/__init__.py](sdks/python/src/opik/decorator/context_manager/__init__.py)
- [sdks/python/src/opik/decorator/context_manager/span_context_manager.py](sdks/python/src/opik/decorator/context_manager/span_context_manager.py)
- [sdks/python/src/opik/decorator/context_manager/trace_context_manager.py](sdks/python/src/opik/decorator/context_manager/trace_context_manager.py)
- [sdks/python/src/opik/decorator/generator_wrappers.py](sdks/python/src/opik/decorator/generator_wrappers.py)
- [sdks/python/src/opik/decorator/inspect_helpers.py](sdks/python/src/opik/decorator/inspect_helpers.py)
- [sdks/python/src/opik/decorator/span_creation_handler.py](sdks/python/src/opik/decorator/span_creation_handler.py)
- [sdks/python/src/opik/decorator/tracker.py](sdks/python/src/opik/decorator/tracker.py)
- [sdks/python/src/opik/evaluation/engine/engine.py](sdks/python/src/opik/evaluation/engine/engine.py)
- [sdks/python/src/opik/evaluation/engine/evaluation_tasks_executor.py](sdks/python/src/opik/evaluation/engine/evaluation_tasks_executor.py)
- [sdks/python/src/opik/evaluation/engine/helpers.py](sdks/python/src/opik/evaluation/engine/helpers.py)
- [sdks/python/src/opik/evaluation/evaluation_result.py](sdks/python/src/opik/evaluation/evaluation_result.py)
- [sdks/python/src/opik/evaluation/evaluator.py](sdks/python/src/opik/evaluation/evaluator.py)
- [sdks/python/src/opik/evaluation/helpers.py](sdks/python/src/opik/evaluation/helpers.py)
- [sdks/python/src/opik/evaluation/report.py](sdks/python/src/opik/evaluation/report.py)
- [sdks/python/src/opik/evaluation/rest_operations.py](sdks/python/src/opik/evaluation/rest_operations.py)
- [sdks/python/src/opik/evaluation/resume/__init__.py](sdks/python/src/opik/evaluation/resume/__init__.py)
- [sdks/python/src/opik/evaluation/resume/checkpoint.py](sdks/python/src/opik/evaluation/resume/checkpoint.py)
- [sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/config.py](sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/config.py)
- [sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py](sdks/python/src/opik/message_processing/batching/batch_manager_constuctors.py)
- [sdks/python/src/opik/message_processing/batching/batchers.py](sdks/python/src/opik/message_processing/batching/batchers.py)
- [sdks/python/src/opik/message_processing/batching/sequence_splitter.py](sdks/python/src/opik/message_processing/batching/sequence_splitter.py)
- [sdks/python/src/opik/message_processing/messages.py](sdks/python/src/opik/message_processing/messages.py)
- [sdks/python/src/opik/opik_context.py](sdks/python/src/opik/opik_context.py)
- [sdks/python/tests/conftest.py](sdks/python/tests/conftest.py)
- [sdks/python/tests/e2e/compatibility_v1/evaluation/test_evaluate_streaming.py](sdks/python/tests/e2e/compatibility_v1/evaluation/test_evaluate_streaming.py)
- [sdks/python/tests/e2e/conftest.py](sdks/python/tests/e2e/conftest.py)
- [sdks/python/tests/e2e/evaluation/test_evaluate_streaming.py](sdks/python/tests/e2e/evaluation/test_evaluate_streaming.py)
- [sdks/python/tests/e2e/evaluation/test_experiment_evaluate.py](sdks/python/tests/e2e/evaluation/test_experiment_evaluate.py)
- [sdks/python/tests/e2e/test_dataset.py](sdks/python/tests/e2e/test_dataset.py)
- [sdks/python/tests/e2e/test_tracing.py](sdks/python/tests/e2e/test_tracing.py)
- [sdks/python/tests/e2e/verifiers.py](sdks/python/tests/e2e/verifiers.py)
- [sdks/python/tests/testlib/backend_emulator_message_processor.py](sdks/python/tests/testlib/backend_emulator_message_processor.py)
- [sdks/python/tests/testlib/models.py](sdks/python/tests/testlib/models.py)
- [sdks/python/tests/unit/api_objects/dataset/test_dataset_client.py](sdks/python/tests/unit/api_objects/dataset/test_dataset_client.py)
- [sdks/python/tests/unit/api_objects/dataset/test_dataset_items_count.py](sdks/python/tests/unit/api_objects/dataset/test_dataset_items_count.py)
- [sdks/python/tests/unit/api_objects/dataset/test_rest_operations.py](sdks/python/tests/unit/api_objects/dataset/test_rest_operations.py)
- [sdks/python/tests/unit/api_objects/dataset/test_stream_dataset_items_pagination.py](sdks/python/tests/unit/api_objects/dataset/test_stream_dataset_items_pagination.py)
- [sdks/python/tests/unit/api_objects/test_opik_client.py](sdks/python/tests/unit/api_objects/test_opik_client.py)
- [sdks/python/tests/unit/decorator/context_manager/test_trace_context_manager.py](sdks/python/tests/unit/decorator/context_manager/test_trace_context_manager.py)
- [sdks/python/tests/unit/decorator/test_inspect_helpers.py](sdks/python/tests/unit/decorator/test_inspect_helpers.py)
- [sdks/python/tests/unit/decorator/test_tracker.py](sdks/python/tests/unit/decorator/test_tracker.py)
- [sdks/python/tests/unit/decorator/test_tracker_outputs.py](sdks/python/tests/unit/decorator/test_tracker_outputs.py)
- [sdks/python/tests/unit/evaluation/test_evaluate.py](sdks/python/tests/unit/evaluation/test_evaluate.py)
- [sdks/python/tests/unit/evaluation/test_evaluate_experiment_name.py](sdks/python/tests/unit/evaluation/test_evaluate_experiment_name.py)
- [sdks/python/tests/unit/evaluation/test_evaluate_test_suite.py](sdks/python/tests/unit/evaluation/test_evaluate_test_suite.py)
- [sdks/python/tests/unit/evaluation/test_evaluation_result.py](sdks/python/tests/unit/evaluation/test_evaluation_result.py)
- [sdks/python/tests/unit/evaluation/test_experiment_item_project_name.py](sdks/python/tests/unit/evaluation/test_experiment_item_project_name.py)
- [sdks/python/tests/unit/evaluation/test_helpers.py](sdks/python/tests/unit/evaluation/test_helpers.py)
- [sdks/python/tests/unit/llm_usage/test_client_with_usage_logged.py](sdks/python/tests/unit/llm_usage/test_client_with_usage_logged.py)
- [sdks/python/tests/unit/message_processing/batching/test_batch_manager.py](sdks/python/tests/unit/message_processing/batching/test_batch_manager.py)
- [sdks/python/tests/unit/message_processing/batching/test_feedback_scores_batcher.py](sdks/python/tests/unit/message_processing/batching/test_feedback_scores_batcher.py)
- [sdks/python/tests/unit/message_processing/batching/test_sequence_splitter.py](sdks/python/tests/unit/message_processing/batching/test_sequence_splitter.py)
- [sdks/python/tests/unit/message_processing/test_message_streaming.py](sdks/python/tests/unit/message_processing/test_message_streaming.py)

</details>



## Purpose and Scope

This page covers the Python SDK tracing APIs: the `@opik.track` decorator (`BaseTrackDecorator`), manual `Trace` and `Span` handles via `Opik` client, context management through `opik_context`, dataset and experiment lifecycle management (`Dataset`, `DatasetItem`, `Experiment`), and the `evaluate` family of functions executed by `EvaluationEngine`. These are the primary developer-facing abstractions for instrumenting LLM applications, logging telemetry, and running evaluations.

For client initialization, configuration, and environment handling, see [Core Client and Configuration](#5.2.1). For the message processing pipeline and batching mechanisms, see [Message Processing and Batching](#5.2.2). For LLM framework integrations (LangChain, OpenAI, etc.), see [LLM Framework Integrations](#5.3).

Sources: [sdks/python/src/opik/api_objects/opik_client.py:108-155](), [sdks/python/src/opik/decorator/base_track_decorator.py:41-54](), [sdks/python/src/opik/evaluation/evaluator.py:138-161]()

---

## The `@opik.track` Decorator

The `@opik.track` decorator instruments Python functions without manual span management. It is implemented via `BaseTrackDecorator` in [sdks/python/src/opik/decorator/base_track_decorator.py:41-54]().

### Behavior and Execution Flow

- **Outermost call**: Creates a new `Trace` and a root `Span` using the function name [sdks/python/src/opik/decorator/base_track_decorator.py:166-170]().
- **Nested call**: Inspects active context via `context_storage` and creates a child `Span` under the active trace/span, setting `parent_span_id` [sdks/python/src/opik/decorator/base_track_decorator.py:166-170]().
- **Inputs and Outputs**: Function parameters are recorded as input via `arguments_helpers` [sdks/python/src/opik/decorator/arguments_helpers.py:34-45](). The return value is recorded as the output dict [sdks/python/src/opik/decorator/base_track_decorator.py:89-89]().
- **Exception Handling**: If an exception occurs, `error_info` is captured with the exception type, message, and traceback [sdks/python/src/opik/decorator/base_track_decorator.py:21-23]().
- **Project Scoping**: The `project_name` parameter on the outermost tracked function sets the project for the trace tree. Inner overrides are ignored [sdks/python/src/opik/decorator/base_track_decorator.py:112-126]().

Sources: [sdks/python/src/opik/decorator/base_track_decorator.py:60-149](), [sdks/python/src/opik/decorator/arguments_helpers.py:17-31](), [sdks/python/tests/unit/decorator/test_tracker_outputs.py:22-71]()

### Decorator Parameters

| Parameter | Type | Description |
|---|---|---|
| `name` | `str` | Override span name. Defaults to function `__name__`. |
| `type` | `SpanType` | Span type (`"general"`, `"llm"`, `"tool"`, `"embedding"`). |
| `tags` | `List[str]` | Tags attached to the span. |
| `metadata` | `Dict[str, Any]` | Arbitrary metadata dict attached to the span. |
| `project_name` | `str` | Target project name (outermost call only). |
| `ignore_arguments` | `List[str]` | Arguments excluded from input capture. |
| `capture_input` | `bool` | Whether to record function inputs (default `True`). |
| `capture_output` | `bool` | Whether to record return values (default `True`). |
| `flush` | `bool` | Whether to flush the client immediately after logging. |

Sources: [sdks/python/src/opik/decorator/base_track_decorator.py:60-111](), [sdks/python/src/opik/decorator/arguments_helpers.py:109]()

### Span Hierarchy Code-Entity Mapping Diagram

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["UserDecoratedFunction"] --> B["OuterTraceCreation"]
        B --> C["NestedInnerFunction"]
    end

    subgraph "CodeEntitySpace"
        D["BaseTrackDecorator.track()\nbase_track_decorator.py:61"] --> E["_decorate()\nbase_track_decorator.py:158"]
        E --> F["context_storage\ncontext_storage.py"]
        F --> G["span_creation_handler.py\nCreateSpanMessage"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```

Sources: [sdks/python/src/opik/decorator/base_track_decorator.py:41-162](), [sdks/python/src/opik/decorator/span_creation_handler.py:1-50]()

---

## Context Access via `opik_context`

The `opik_context` module exposes active trace and span data during tracked execution [sdks/python/src/opik/opik_context.py:21-41]().

| Function | Description |
|---|---|
| `opik_context.get_current_trace_data()` | Returns active `TraceData` object or `None` [sdks/python/src/opik/opik_context.py:32-41]() |
| `opik_context.get_current_span_data()` | Returns active `SpanData` object or `None` [sdks/python/src/opik/opik_context.py:21-30]() |
| `opik_context.get_distributed_trace_headers()` | Returns distributed tracing headers for remote propagation [sdks/python/src/opik/opik_context.py:43-56]() |
| `opik_context.update_current_trace(...)` | Mutates active trace fields [sdks/python/src/opik/opik_context.py:126-171]() |
| `opik_context.update_current_span(...)` | Mutates active span fields [sdks/python/src/opik/opik_context.py:59-124]() |

Sources: [sdks/python/src/opik/opik_context.py:1-171]()

---

## Manual Tracing: `Opik.trace()` and `Opik.span()`

For imperative logging when decorators cannot be used, the `Opik` client provides explicit methods.

### `Opik.trace()`

Defined in [sdks/python/src/opik/api_objects/opik_client.py:277-368](). Enqueues a `CreateTraceMessage` and returns a `Trace` handle. If `id` is omitted, UUIDv7 is generated via `id_helpers.generate_id()`.

### `Opik.span()`

Defined in [sdks/python/src/opik/api_objects/opik_client.py:437-549](). Enqueues a `CreateSpanMessage` and returns a `Span` handle. If `trace_id` is omitted, a parent trace is auto-created.

Sources: [sdks/python/src/opik/api_objects/opik_client.py:277-549](), [sdks/python/src/opik/id_helpers.py:1-20]()

---

## Trace and Span Handle Objects

Handles returned by tracing methods reference entity IDs and communicate with the underlying streamer.

- **`Trace` (`trace_data.py`)**: Exposes `.id`, `log_feedback_score()`, `update()`, and `end()` [sdks/python/src/opik/api_objects/opik_client.py:21-36]()
- **`Span` (`span_data.py`)**: Exposes `.id`, `log_feedback_score()`, `update()`, and `end()` [sdks/python/src/opik/api_objects/opik_client.py:21-36]()

Sources: [sdks/python/src/opik/api_objects/opik_client.py:21-36]()

---

## Message Flow and Batching Integration

Tracing methods convert client calls into messages pushed to the background streamer.

```mermaid
flowchart LR
    subgraph "PublicAPI"
        A["Opik.trace()"]
        B["Opik.span()"]
        C["opik_context.update_current_span()"]
    end

    subgraph "MessageProcessingLayer"
        D["CreateTraceMessage\nmessages.py"]
        E["CreateSpanMessage\nmessages.py"]
        F["UpdateSpanMessage\nmessages.py"]
        G["Streamer\nstreamer.py"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
```

Sources: [sdks/python/src/opik/api_objects/opik_client.py:200-210](), [sdks/python/src/opik/message_processing/messages.py:1-50]()

---

## Dataset Management

Datasets serve as evaluation inputs and are managed via the `Dataset` class [sdks/python/src/opik/api_objects/dataset/dataset.py:55-83]().

| Method | Description |
|---|---|
| `insert(items)` | Inserts dataset items into backend storage [sdks/python/src/opik/api_objects/dataset/dataset.py:55-83]() |
| `get_items(...)` | Retrieves items as dictionaries, supporting OQL filters [sdks/python/src/opik/api_objects/dataset/dataset.py:129-189]() |
| `to_pandas()` | Converts items into a `pandas.DataFrame` [sdks/python/src/opik/api_objects/dataset/dataset.py:107-118]() |
| `to_json()` | Exports items as a JSON string [sdks/python/src/opik/api_objects/dataset/dataset.py:119-128]() |

Sources: [sdks/python/src/opik/api_objects/dataset/dataset.py:55-189]()

---

## Experiment Management

Experiments link evaluation traces with dataset items and aggregate scores [sdks/python/src/opik/api_objects/experiment/experiment.py:119-141]().

| Method | Description |
|---|---|
| `insert(experiment_items_references)` | Links dataset items to trace IDs via `ExperimentItemMessage` [sdks/python/src/opik/api_objects/experiment/experiment.py:185-200]() |
| `get_experiment_data()` | Fetches experiment metadata from backend REST API [sdks/python/src/opik/api_objects/experiment/experiment.py:182-184]() |

Sources: [sdks/python/src/opik/api_objects/experiment/experiment.py:119-200]()

---

## The `evaluate` Function and `EvaluationEngine`

The `evaluate()` function runs an LLM task over a dataset and scores results [sdks/python/src/opik/evaluation/evaluator.py:138-161]().

### Evaluation Architecture Code-Entity Mapping

```mermaid
flowchart TD
    subgraph "EvaluationAPI"
        A["evaluate()\nevaluator.py:138"] --> B["EvaluationEngine\nengine.py:67"]
    end

    subgraph "ExecutionAndScoring"
        B --> C["EvaluationTasksExecutor\nevaluation_tasks_executor.py"]
        C --> D["LLMTask Execution\n(@opik.track)"]
        D --> E["_compute_test_result_for_test_case()\nengine.py:112"]
        E --> F["BaseMetric.score()\nbase_metric.py"]
    end

    subgraph "Persistence"
        F --> G["rest_operations.log_test_result_feedback_scores()\nevaluator.py"]
        G --> H["ExperimentItem & Feedback Scores"]
    end
```

Sources: [sdks/python/src/opik/evaluation/evaluator.py:138-161](), [sdks/python/src/opik/evaluation/engine/engine.py:67-161]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 2 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/test_otel_quickstart.ipynb](examples/experimental/test_otel_quickstart.ipynb)
- [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py](src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py)
- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/database/base.py](src/core/trulens/core/database/base.py)
- [src/core/trulens/core/database/connector/base.py](src/core/trulens/core/database/connector/base.py)
- [src/core/trulens/core/database/sqlalchemy.py](src/core/trulens/core/database/sqlalchemy.py)
- [src/core/trulens/core/feedback/feedback_function_input.py](src/core/trulens/core/feedback/feedback_function_input.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/session.py](src/core/trulens/core/session.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/session.py](src/core/trulens/experimental/otel_tracing/core/session.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/dashboard/trulens/dashboard/run.py](src/dashboard/trulens/dashboard/run.py)
- [src/dashboard/trulens/dashboard/utils/dashboard_utils.py](src/dashboard/trulens/dashboard/utils/dashboard_utils.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [src/trulens_eval/trulens_eval/tru_custom_app.py](src/trulens_eval/trulens_eval/tru_custom_app.py)
- [tests/e2e/test_snowflake_ai_observability.py](tests/e2e/test_snowflake_ai_observability.py)
- [tests/e2e/test_snowflake_dashboard.py](tests/e2e/test_snowflake_dashboard.py)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_get_records_and_feedback.py](tests/unit/test_otel_get_records_and_feedback.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



## Purpose and Scope

This document provides an overview of TruLens's fundamental architectural components and their interactions. It covers:

- The main system components (`App`, `TruSession`, `Metric`, `Selector`, `DBConnector`, `Evaluator`)
- Two operational modes (traditional ORM-based and OTEL-native tracing)
- Core interaction patterns for instrumentation, evaluation, and data persistence

For detailed information about specific subsystems, see:
- [Feedback Function System](#2.1) - LLM-based evaluation mechanics
- [Session and Database Management](#2.2) - Storage abstraction and lifecycle
- [Application Instrumentation and OTEL Integration](#2.3) - Tracing mechanics
- [Run Management System](#2.4) - Run lifecycle and state management
- [Evaluator and Background Processing](#2.5) - Deferred evaluation
- [Selector and Data Extraction](#2.6) - Trace query system

---

## System Components Overview

### Core Component Diagram

```mermaid
graph TB
    subgraph "User Code"
        UserApp["User's LLM Application<br/>(langchain.RunnableSequence,<br/>llama_index.QueryEngine, etc.)"]
    end
    
    subgraph "TruLens Core Components"
        App["App<br/>(trulens.apps.langchain.TruChain,<br/>trulens.apps.llamaindex.TruLlama,<br/>trulens.apps.app.TruApp)"]
        TruSession["TruSession<br/>(trulens.core.session.TruSession)"]
        Metric["Metric<br/>(trulens.core.metric.Metric)"]
        Selector["Selector<br/>(trulens.core.feedback.selector.Selector)"]
        InstrumentDec["@instrument<br/>(trulens.core.otel.instrument)"]
    end
    
    subgraph "Execution Layer"
        RecordingContext["OtelRecordingContext"]
        Span["opentelemetry.trace.Span"]
        TracerProvider["opentelemetry.sdk.trace.TracerProvider"]
    end
    
    subgraph "Evaluation Layer"
        Evaluator["Evaluator<br/>(trulens.core.utils.evaluator)"]
        LLMProvider["LLMProvider<br/>(trulens.feedback.llm_provider)"]
        Computer["compute_feedback_by_span_group<br/>(trulens.feedback.computer)"]
    end
    
    subgraph "Storage Layer"
        DBConnector["DBConnector<br/>(base class)"]
        SQLAlchemyDB["SQLAlchemyDB"]
        SnowflakeEventTableDB["SnowflakeEventTableDB"]
        EventsTable["trulens_events table"]
        RecordsTable["trulens_records table"]
    end
    
    UserApp --> App
    App --> TruSession
    App --> InstrumentDec
    App --> Metric
    
    InstrumentDec --> TracerProvider
    TracerProvider --> Span
    Span --> RecordingContext
    RecordingContext --> DBConnector
    
    Metric --> Selector
    Metric --> LLMProvider
    
    TruSession --> DBConnector
    TruSession --> Evaluator
    
    Evaluator --> Computer
    Computer --> Metric
    Computer --> Selector
    
    DBConnector --> SQLAlchemyDB
    DBConnector --> SnowflakeEventTableDB
    SQLAlchemyDB --> EventsTable
    SQLAlchemyDB --> RecordsTable
    SnowflakeEventTableDB --> EventsTable
```

**Sources:** [src/core/trulens/core/app.py:360-620](), [src/core/trulens/core/session.py:66-290](), [src/core/trulens/core/otel/instrument.py:198-240](), [src/core/trulens/core/database/sqlalchemy.py:65-132](), [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-32]()

---

### Component Responsibilities

| Component | Primary Role | Key File(s) |
|-----------|-------------|-------------|
| **`App`** | Wraps user applications via `App.__init__`, manages instrumentation via `_wrap_main_function`, coordinates record creation | [src/core/trulens/core/app.py:360-686]() |
| **`TruSession`** | Singleton session manager via `PydanticSingleton`, manages `TracerProvider` setup, evaluator orchestration | [src/core/trulens/core/session.py:66-290]() |
| **`Metric`** | Defines evaluation functions, maps `selectors` dict to implementation function, includes `agg` aggregator | [src/core/trulens/core/metric/metric.py:37-150]() |
| **`Selector`** | Extracts data via `matches_span` and `process_span` methods, navigates span attributes | [src/core/trulens/core/feedback/selector.py:90-350]() |
| **`@instrument`** | Decorator class creating OTEL spans, sets `SpanAttributes` via `set_span_attributes`, manages span lifecycle | [src/core/trulens/core/otel/instrument.py:198-480]() |
| **`DBConnector`** | Abstract interface via `add_record`, `add_feedback_definition`, batching via `_batch_loop` | [src/core/trulens/core/database/connector/base.py:35-200]() |
| **`Evaluator`** | Background thread via `_evaluate_loop`, queries unprocessed events, calls `compute_now` | [src/core/trulens/core/utils/evaluator.py:31-237]() |
| **`LLMProvider`** | Abstract base with `_create_chat_completion`, `generate_score` for normalization, endpoint rate limiting | [src/feedback/trulens/feedback/llm_provider.py:52-268]() |

**Sources:** [src/core/trulens/core/app.py](), [src/core/trulens/core/session.py](), [src/core/trulens/core/metric/metric.py](), [src/core/trulens/core/feedback/selector.py](), [src/core/trulens/core/otel/instrument.py](), [src/core/trulens/core/database/connector/base.py](), [src/core/trulens/core/utils/evaluator.py]()

---

## Two Operational Modes

TruLens supports two parallel data capture architectures that share most higher-level components but differ in how execution traces are recorded and stored.

### Mode Comparison

```mermaid
graph TB
    subgraph "Traditional Mode"
        AppT["App"]
        InstrumentT["Instrument class<br/>(core.instruments)"]
        RecordT["record_schema.Record"]
        ConnectorT["DBConnector.add_record"]
        ORMT["orm.Record<br/>(SQLAlchemy)"]
        RecordTableT["trulens_records"]
        FeedbackTableT["trulens_feedbacks"]
        
        AppT --> InstrumentT
        InstrumentT --> RecordT
        RecordT --> ConnectorT
        ConnectorT --> ORMT
        ORMT --> RecordTableT
        ORMT --> FeedbackTableT
    end
    
    subgraph "OTEL Mode"
        AppO["App"]
        InstrumentO["@instrument decorator<br/>(otel.instrument)"]
        SpanO["opentelemetry.trace.Span"]
        ExporterO["TruLensOtelSpanExporter or<br/>TruLensSnowflakeSpanExporter"]
        ProcessorO["TrulensOtelSpanProcessor<br/>(BatchSpanProcessor)"]
        EventTableO["trulens_events"]
        RecordViewO["_get_records_and_feedback_otel"]
        
        AppO --> InstrumentO
        InstrumentO --> SpanO
        SpanO --> ProcessorO
        ProcessorO --> ExporterO
        ExporterO --> EventTableO
        EventTableO --> RecordViewO
    end
```

**Sources:** [src/core/trulens/core/app.py:495-620](), [src/core/trulens/core/otel/instrument.py:1-480](), [src/core/trulens/experimental/otel_tracing/core/session.py:46-109](), [src/core/trulens/experimental/otel_tracing/core/exporter/connector.py]()

### Traditional Mode

In traditional mode, the `Instrument` class [src/core/trulens/core/instruments.py]() intercepts method calls and builds a `Record` schema object [src/core/trulens/core/schema/record.py]() containing:
- Serialized inputs/outputs
- Call hierarchy
- Timing information
- Cost tracking

Records are persisted via `DBConnector.add_record()` [src/core/trulens/core/database/connector/base.py:323]() to a `Record` table using SQLAlchemy ORM.

### OTEL Mode (Experimental)

When `Feature.OTEL_TRACING` is enabled [src/core/trulens/core/experimental.py](), the `@instrument` decorator [src/core/trulens/core/otel/instrument.py:198-480]() creates OpenTelemetry `Span` objects with TruLens-specific attributes defined in [trulens.otel.semconv.trace:SpanAttributes]() [src/otel/semconv/trulens/otel/semconv/trace.py:34-352]().

Spans flow through:
1. **TracerProvider** - OTEL SDK component
2. **SpanProcessor** - Custom `TrulensOtelSpanProcessor`
3. **SpanExporter** - Either generic `TruLensOtelSpanExporter` or `TruLensSnowflakeSpanExporter` [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py]()
4. **Event Table** - Stored as rows in database

Event tables are queried on-demand to reconstruct record-like views for evaluation and dashboard display.

**Sources:** [src/core/trulens/core/otel/instrument.py](), [src/otel/semconv/trulens/otel/semconv/trace.py](), [src/core/trulens/core/session.py:281-290]()

---

## Application Instrumentation Flow

### Initialization and Wrapping

```mermaid
sequenceDiagram
    participant User
    participant AppInit as "App.__init__"
    participant TruSession
    participant WrapMain as "App._wrap_main_function"
    participant InstrumentDec as "@instrument decorator"
    participant UserApp as "User's App Object"
    
    User->>AppInit: "App(app, feedbacks, main_method=app.invoke)"
    AppInit->>TruSession: "TruSession() singleton"
    AppInit->>AppInit: "Check experimental_feature(OTEL_TRACING)"
    
    alt OTEL Mode Enabled
        AppInit->>WrapMain: "_wrap_main_function(app, 'invoke')"
        WrapMain->>InstrumentDec: "instrument(is_app_specific_instrumentation=True)"
        InstrumentDec->>UserApp: "Wrap app.invoke with __call__"
        Note over UserApp: "Sets TRULENS_APP_SPECIFIC_INSTRUMENT_WRAPPER_FLAG"
    else Traditional Mode
        AppInit->>UserApp: "self.instrument.instrument_object(app)"
        Note over UserApp: "Uses Instrument.tracked_method_wrapper"
    end
    
    AppInit->>AppInit: "Store in instrumented_methods dict"
    AppInit->>AppInit: "_evaluator = Evaluator(self)"
    AppInit-->>User: "App instance ready"
```

**Sources:** [src/core/trulens/core/app.py:495-620](), [src/core/trulens/core/app.py:663-686](), [src/core/trulens/core/otel/instrument.py:198-240]()

The `App` class [src/core/trulens/core/app.py:359-620]() serves as the base for framework-specific wrappers (`TruChain`, `TruLlama`, `TruGraph`, etc.). During initialization:

1. **Session Resolution**: `TruSession` singleton is retrieved or created [src/core/trulens/core/session.py:222-267]()
2. **Main Method Wrapping**: If OTEL mode, the `main_method` is wrapped with `@instrument(is_app_specific_instrumentation=True)` [src/core/trulens/core/app.py:663-684]()
3. **Object Instrumentation**: The `instrument` field (if present) instruments the wrapped app via `instrument_object()` [src/core/trulens/core/app.py:599-604]()
4. **Feedback Definitions Stored**: `feedbacks` list is validated and attached [src/core/trulens/core/app.py:389-392]()
5. **Evaluator Started**: If `feedback_mode == WITH_APP_THREAD`, background evaluator thread launches [src/core/trulens/core/app.py:606-611]()

**Sources:** [src/core/trulens/core/app.py:495-620](), [src/core/trulens/core/otel/instrument.py:198-480]()

### Execution and Span Creation

```mermaid
sequenceDiagram
    participant User
    participant AppMethod as "app.invoke()"
    participant InstrumentWrapper as "@instrument.__call__"
    participant ContextManager as "create_function_call_context_manager"
    participant Span as "trace.get_current_span()"
    participant SetAttrs as "set_span_attributes"
    participant Processor as "TrulensOtelSpanProcessor"
    participant Exporter as "TruLensOtelSpanExporter"
    
    User->>AppMethod: "app.invoke('What is attention?')"
    AppMethod->>InstrumentWrapper: "Enter sync_wrapper"
    InstrumentWrapper->>ContextManager: "with context_manager"
    ContextManager->>Span: "tracer.start_as_current_span(func_name)"
    Note over Span: "set_baggage('__trulens_recording__')"
    
    ContextManager->>AppMethod: "Execute original function"
    AppMethod-->>ContextManager: "Return result"
    
    ContextManager->>SetAttrs: "set_span_attributes(span, span_type, ...)"
    SetAttrs->>Span: "set_attribute(SpanAttributes.SPAN_TYPE, ...)"
    SetAttrs->>Span: "set_attribute(SpanAttributes.CALL.RETURN, ret)"
    SetAttrs->>Span: "set_attribute(SpanAttributes.CALL.KWARGS.*, kwargs)"
    
    ContextManager->>Span: "End span"
    Span->>Processor: "on_end(span)"
    Processor->>Exporter: "export([span])"
    Exporter->>Exporter: "connector.db.insert_event(Event)"
    InstrumentWrapper-->>User: "Return result"
```

**Sources:** [src/core/trulens/core/otel/instrument.py:267-327](), [src/core/trulens/core/otel/function_call_context_manager.py](), [src/core/trulens/experimental/otel_tracing/core/span.py:105-190](), [src/core/trulens/experimental/otel_tracing/core/session.py:46-109]()

When an instrumented method executes:

1. **Context Setup**: OTEL baggage is populated with `record_id`, `app_name`, `app_version`, etc. [src/core/trulens/core/otel/instrument.py:333-379]()
2. **Span Creation**: Tracer creates a span with parent linkage [src/core/trulens/core/otel/instrument.py:384-410]()
3. **Attribute Population**: During/after execution, span attributes are set via `set_span_attributes()` [src/core/trulens/experimental/otel_tracing/core/span.py:138-187]()
4. **Nested Calls**: Child methods create child spans automatically through context propagation
5. **Span Export**: On span end, registered exporters batch and persist spans to storage [src/core/trulens/core/otel/instrument.py:436-442]()

**Sources:** [src/core/trulens/core/otel/instrument.py:290-480](), [src/core/trulens/experimental/otel_tracing/core/span.py:105-187]()

---

## Feedback Evaluation Flow

### Immediate vs Deferred Evaluation

```mermaid
graph TB
    subgraph "Record Creation"
        AppCall["app.invoke() or with_record()"]
        RecordCreated["Spans exported to trulens_events"]
    end
    
    subgraph "FeedbackMode Decision"
        ModeCheck{"feedback_mode?"}
    end
    
    subgraph "Immediate Evaluation"
        ExtractImmediate["Evaluator.compute_now(record_ids)"]
        ComputeFeedback["compute_feedback_by_span_group(events, metric)"]
        CallProvider["LLMProvider.generate_score()"]
        StoreResult["Insert EVAL_ROOT spans"]
    end
    
    subgraph "Deferred Evaluation"
        EvaluatorThread["Evaluator._evaluate_loop thread"]
        QueryPending["_get_record_id_to_unprocessed_events()"]
        ProcessBatch["Process up to DEFERRED_NUM_RUNS"]
        ComputeDeferred["compute_feedback_by_span_group per metric"]
        StoreDeferred["Insert EVAL_ROOT spans"]
    end
    
    AppCall --> RecordCreated
    RecordCreated --> ModeCheck
    
    ModeCheck -->|"FeedbackMode.WITH_APP or<br/>WITH_APP_THREAD"| ExtractImmediate
    ExtractImmediate --> ComputeFeedback
    ComputeFeedback --> CallProvider
    CallProvider --> StoreResult
    
    ModeCheck -->|"FeedbackMode.DEFERRED"| EvaluatorThread
    EvaluatorThread --> QueryPending
    QueryPending --> ProcessBatch
    ProcessBatch --> ComputeDeferred
    ComputeDeferred --> StoreDeferred
```

**Sources:** [src/core/trulens/core/app.py:606-612](), [src/core/trulens/core/utils/evaluator.py:135-179](), [src/feedback/trulens/feedback/computer.py:135-186]()

### Evaluation Execution

The `Metric` class [src/core/trulens/core/feedback/feedback.py:37-109]() combines three elements:

1. **Selectors**: Map argument names to trace extraction paths [src/core/trulens/core/feedback/selector.py]()
2. **Implementation**: The actual evaluation function (e.g., `LLMProvider.context_relevance`)
3. **Aggregator**: Function to combine multiple results (e.g., `np.mean`)

#### Selector Resolution and Feedback Computation

```mermaid
sequenceDiagram
    participant ComputeFunc as "compute_feedback_by_span_group"
    participant GroupKwargs as "_group_kwargs_by_selectors"
    participant CollectInputs as "_collect_inputs_from_events"
    participant Selector as "Selector.matches_span"
    participant Validate as "_validate_unflattened_inputs"
    participant Flatten as "_flatten_inputs"
    participant RunFeedback as "_run_feedback_on_inputs"
    participant CallFeedback as "_call_feedback_function_with_record_root_info"
    participant Provider as "LLMProvider.generate_score"
    participant ExportSpan as "Export EVAL_ROOT span"
    
    ComputeFunc->>GroupKwargs: "Group selectors by span matching"
    GroupKwargs-->>ComputeFunc: "kwarg_groups: List[Tuple[str]]"
    
    ComputeFunc->>CollectInputs: "_collect_inputs_from_events(events, kwarg_groups)"
    loop DFS through events
        CollectInputs->>Selector: "matches_span(span_name, record_attributes)"
        Selector-->>CollectInputs: "True/False"
        CollectInputs->>Selector: "process_span(span_id, attributes)"
        Selector-->>CollectInputs: "FeedbackFunctionInput(value, span_id, span_attribute)"
    end
    CollectInputs-->>ComputeFunc: "unflattened_inputs by (record_id, span_group)"
    
    ComputeFunc->>Validate: "_validate_unflattened_inputs"
    Validate-->>ComputeFunc: "validated inputs"
    
    ComputeFunc->>Flatten: "_flatten_inputs (cartesian product)"
    Flatten-->>ComputeFunc: "flattened_inputs"
    
    ComputeFunc->>RunFeedback: "_run_feedback_on_inputs"
    loop For each input combination
        RunFeedback->>CallFeedback: "Call feedback implementation"
        CallFeedback->>Provider: "generate_score(prompt, args)"
        Provider-->>CallFeedback: "score, metadata, reasoning"
        CallFeedback->>ExportSpan: "Create EVAL_ROOT span with score"
    end
```

**Sources:** [src/feedback/trulens/feedback/computer.py:135-186](), [src/feedback/trulens/feedback/computer.py:188-211](), [src/feedback/trulens/feedback/computer.py:214-272](), [src/feedback/trulens/feedback/computer.py:446-518](), [src/feedback/trulens/feedback/computer.py:519-587](), [src/feedback/trulens/feedback/computer.py:589-644]()

The `compute_feedback_by_span_group()` function [src/feedback/trulens/feedback/computer.py:135-186]() orchestrates:

1. **Grouping**: Group selectors that describe the same spans [src/feedback/trulens/feedback/computer.py:188-211]()
2. **Collection**: DFS through event tree, matching selectors to spans [src/feedback/trulens/feedback/computer.py:349-416]()
3. **Flattening**: Compute cartesian product when multiple span groups exist [src/feedback/trulens/feedback/computer.py:519-587]()
4. **Execution**: Call feedback implementation for each input combination [src/feedback/trulens/feedback/computer.py:589-644]()
5. **Persistence**: Store results as new `EVAL_ROOT` span events [src/feedback/trulens/feedback/computer.py:123-132]()

**Sources:** [src/feedback/trulens/feedback/computer.py:95-644](), [src/core/trulens/core/feedback/selector.py]()

---

## Data Persistence Architecture

### Database Abstraction Layers

```mermaid
graph TB
    subgraph "Application Layer"
        App["App"]
        TruSession["TruSession"]
    end
    
    subgraph "Connector Layer"
        DBConnector["DBConnector (abstract)<br/>src/core/.../connector/base.py"]
        DefaultDBConnector["DefaultDBConnector"]
        SnowflakeConnector["SnowflakeConnector"]
    end
    
    subgraph "DB Interface Layer"
        DB["DB (abstract)<br/>src/core/.../database/base.py"]
        SQLAlchemyDB["SQLAlchemyDB<br/>src/core/.../sqlalchemy.py"]
        SnowflakeEventTableDB["SnowflakeEventTableDB<br/>src/connectors/.../snowflake_event_table_db.py"]
    end
    
    subgraph "Storage Layer"
        SQLite["default.sqlite<br/>(SQLite file)"]
        Postgres["PostgreSQL database"]
        SnowflakeTables["Snowflake tables:<br/>trulens_records,<br/>trulens_feedbacks,<br/>trulens_events"]
        AccountEventTable["Snowflake Account Event Table<br/>(GET_AI_OBSERVABILITY_EVENTS)"]
    end
    
    App --> TruSession
    TruSession --> DBConnector
    DBConnector --> DB
    
    DefaultDBConnector -.implements.-> DBConnector
    SnowflakeConnector -.implements.-> DBConnector
    
    SQLAlchemyDB -.implements.-> DB
    SnowflakeEventTableDB -.implements.-> DB
    
    DefaultDBConnector --> SQLAlchemyDB
    SnowflakeConnector --> SQLAlchemyDB
    SnowflakeConnector --> SnowflakeEventTableDB
    
    SQLAlchemyDB --> SQLite
    SQLAlchemyDB --> Postgres
    SQLAlchemyDB --> SnowflakeTables
    SnowflakeEventTableDB --> AccountEventTable
```

**Sources:** [src/core/trulens/core/database/connector/base.py:35-200](), [src/core/trulens/core/database/connector/default.py:13-60](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:1-200](), [src/core/trulens/core/database/sqlalchemy.py:65-165](), [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-50]()

### Storage Schema

#### Traditional Mode Tables (SQLAlchemy ORM)

| Table Name | ORM Class | Purpose | Key Columns |
|------------|-----------|---------|-------------|
| `trulens_records` | `orm.Record` | Complete execution traces | `record_id`, `app_id`, `input`, `output`, `calls` (JSON) |
| `trulens_feedbacks` | `orm.FeedbackResult` | Evaluation results | `record_id`, `feedback_definition_id`, `result`, `status` |
| `trulens_apps` | `orm.AppDefinition` | App definitions | `app_id`, `app_name`, `app_version`, `app_json` |
| `trulens_feedback_defs` | `orm.FeedbackDefinition` | Metric definitions | `feedback_definition_id`, `feedback_json` |

#### OTEL Mode Tables

| Table Name | Schema Class | Purpose | Key Columns |
|------------|--------------|---------|-------------|
| `trulens_events` | `event_schema.Event` | Span/event storage | `event_id`, `record` (JSON), `record_attributes` (JSON), `trace` (JSON with span_id, parent_id) |

**Sources:** [src/core/trulens/core/database/orm.py](), [src/core/trulens/core/schema/event.py:9-50](), [src/core/trulens/core/database/sqlalchemy.py:65-165]()

The `Event` schema [src/core/trulens/core/schema/event.py:9-50]() stores:
- **`event_id`**: Unique identifier for the span
- **`record`**: JSON containing span metadata (`name`, `kind`, `parent_span_id`, `status`)
- **`record_attributes`**: JSON containing all span attributes (includes `SpanAttributes.SPAN_TYPE`, `SpanAttributes.RECORD_ID`, `SpanAttributes.CALL.*`, etc.)
- **`resource_attributes`**: JSON containing resource-level metadata (`ResourceAttributes.APP_ID`, `ResourceAttributes.APP_NAME`, `ResourceAttributes.APP_VERSION`)
- **`trace`**: JSON containing span linking info (`trace_id`, `span_id`, `parent_id`)
- **`start_timestamp`**: Span start time
- **`timestamp`**: Span end time

Events are reconstructed into Record-like views via `_get_records_and_feedback_otel` [src/core/trulens/core/database/sqlalchemy.py:947-1082]() by:
1. Querying events with `SpanAttributes.SPAN_TYPE == RECORD_ROOT` to find record roots
2. Building span trees using `trace.span_id` and `record.parent_span_id`
3. Extracting inputs/outputs from root span via `SpanAttributes.RECORD_ROOT.INPUT` and `SpanAttributes.RECORD_ROOT.OUTPUT`
4. Aggregating feedback spans (`EVAL_ROOT`) by matching `SpanAttributes.RECORD_ID`
5. Computing latency from span `start_timestamp` and `timestamp`

**Sources:** [src/core/trulens/core/schema/event.py:9-50](), [src/core/trulens/core/database/sqlalchemy.py:947-1082](), [src/otel/semconv/trulens/otel/semconv/trace.py:34-195]()

---

## Key Design Patterns

### 1. Instrumentation Pattern

The `@instrument` decorator [src/core/trulens/core/otel/instrument.py:198-240]() uses Python's function wrapping to inject tracing logic:

```python
@instrument(
    span_type=SpanAttributes.SpanType.GENERATION,
    attributes={"model": "gpt-4"}
)
def call_llm(prompt: str) -> str:
    # Original method executes within span context
    pass
```

Key mechanics [src/core/trulens/core/otel/instrument.py:241-480]():
- **`__call__` method**: Returns wrapped function via `wrapt.decorator` for sync, async, and async generator functions
- **`sync_wrapper`**: Checks `get_baggage("__trulens_recording__")` to enable/disable tracing [src/core/trulens/core/otel/instrument.py:268-283]()
- **Context Manager**: `create_function_call_context_manager` creates span with `tracer.start_as_current_span(func_name)` [src/core/trulens/core/otel/function_call_context_manager.py:13-60]()
- **`_finalize_span`**: Calls `_set_span_attributes` then `span_end_callbacks`, raises exceptions if any occurred [src/core/trulens/core/otel/instrument.py:158-196]()
- **Attribute Resolution**: Callable attributes invoked with `(ret, exception, args_with_self, all_kwargs)` [src/core/trulens/core/otel/instrument.py:76-94]()

**Sources:** [src/core/trulens/core/otel/instrument.py:198-480](), [src/core/trulens/core/otel/function_call_context_manager.py:13-60]()

### 2. Provider Pattern

`LLMProvider` [src/feedback/trulens/feedback/llm_provider.py:52-268]() defines an abstract interface for LLM-based evaluation:

- **`_create_chat_completion()`**: Subclasses implement provider-specific API calls
- **`generate_score()`**: Common normalization and prompt templating [src/feedback/trulens/feedback/llm_provider.py:166-267]()
- **`Endpoint`**: Rate limiting and cost tracking via `Endpoint.run_in_pace()` [src/core/trulens/core/feedback/endpoint.py:548-577]()

Implementations:
- `OpenAI` [src/providers/openai/trulens/providers/openai/provider.py]()
- `Bedrock` [src/providers/bedrock/trulens/providers/bedrock/provider.py]()
- `Cortex` [src/providers/cortex/trulens/providers/cortex/provider.py]()

**Sources:** [src/feedback/trulens/feedback/llm_provider.py:52-268](), [src/core/trulens/core/feedback/endpoint.py:548-577]()

### 3. Selector Pattern

`Selector` [src/core/trulens/core/feedback/selector.py]() provides a declarative query language for trace data:

```python
Selector(
    span_name="langchain.retriever.invoke",
    span_attribute="ai.observability.retrieval.retrieved_contexts"
)
```

Matching logic [src/feedback/trulens/feedback/computer.py:349-416]():
1. **Span Name Match**: Compare `span_name` (if set) with event's name
2. **Attribute Extraction**: Navigate to specified span attribute path
3. **None Handling**: Respect `ignore_none_values` flag
4. **Span Groups**: Honor `span_groups` for multi-invocation scenarios

**Sources:** [src/core/trulens/core/feedback/selector.py](), [src/feedback/trulens/feedback/computer.py:349-416]()

### 4. Evaluator Pattern

The `Evaluator` class [src/core/trulens/core/utils/evaluator.py:31-237]() implements a background processing pattern:

- **Initialization**: `__init__(app)` stores weak reference to app and initializes `_processed_time = None` [src/core/trulens/core/utils/evaluator.py:32-40]()
- **Thread Loop**: `_evaluate_loop` runs while `_stop_event` is not set [src/core/trulens/core/utils/evaluator.py:135-179]()
- **Query Unprocessed**: `_get_record_id_to_unprocessed_events` queries events where `timestamp > _processed_time - _PROCESSED_TIME_DELTA` [src/core/trulens/core/utils/evaluator.py:82-125]()
- **Batching**: Processes up to `TruSession.DEFERRED_NUM_RUNS` (default 32) records per iteration [src/core/trulens/core/session.py:135-136]()
- **Computation**: For each record, calls `compute_feedback_by_span_group` for each feedback in `app.feedbacks` [src/core/trulens/core/utils/evaluator.py:179-223]()
- **Deduplication**: Updates `_processed_time` after successful batch to avoid reprocessing [src/core/trulens/core/utils/evaluator.py:226-233]()
- **Lifecycle**: Managed by `App.start_evaluator()` / `App.stop_evaluator()` with `_stop_event.set()` [src/core/trulens/core/app.py:1555-1584]()

**Sources:** [src/core/trulens/core/utils/evaluator.py:31-237](), [src/core/trulens/core/session.py:135-136](), [src/core/trulens/core/app.py:1555-1584]()

---

## Summary

TruLens's core architecture centers on five pillars:

1. **`App`**: Wraps user applications with instrumentation hooks
2. **`TruSession`**: Manages singleton session, database, and evaluator lifecycle
3. **`Metric`**: Declarative evaluation definitions with `Selector`-based data extraction
4. **`@instrument`**: OTEL-based span creation with semantic attributes
5. **`Evaluator`**: Background thread for deferred feedback computation

The system operates in two modes (traditional ORM and OTEL-native) while maintaining a consistent high-level API. Data flows through instrumentation → storage → evaluation → dashboard visualization, with pluggable components at each layer.

**Sources:** [src/core/trulens/core/app.py](), [src/core/trulens/core/session.py](), [src/core/trulens/core/feedback/feedback.py](), [src/core/trulens/core/otel/instrument.py](), [src/core/trulens/core/utils/evaluator.py]()

---


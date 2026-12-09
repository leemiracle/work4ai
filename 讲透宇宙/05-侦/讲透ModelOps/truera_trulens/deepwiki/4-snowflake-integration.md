<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 4 Snowflake Integration · fetched 2026-11-28 -->

# Snowflake Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/test_otel_quickstart.ipynb](examples/experimental/test_otel_quickstart.ipynb)
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py](src/connectors/snowflake/trulens/connectors/snowflake/connector.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py](src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py](src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py)
- [src/core/trulens/core/database/base.py](src/core/trulens/core/database/base.py)
- [src/core/trulens/core/database/connector/base.py](src/core/trulens/core/database/connector/base.py)
- [src/core/trulens/core/database/sqlalchemy.py](src/core/trulens/core/database/sqlalchemy.py)
- [src/core/trulens/core/feedback/feedback_function_input.py](src/core/trulens/core/feedback/feedback_function_input.py)
- [src/core/trulens/core/session.py](src/core/trulens/core/session.py)
- [src/core/trulens/experimental/otel_tracing/core/exporter/connector.py](src/core/trulens/experimental/otel_tracing/core/exporter/connector.py)
- [src/core/trulens/experimental/otel_tracing/core/session.py](src/core/trulens/experimental/otel_tracing/core/session.py)
- [src/dashboard/trulens/dashboard/run.py](src/dashboard/trulens/dashboard/run.py)
- [src/dashboard/trulens/dashboard/utils/dashboard_utils.py](src/dashboard/trulens/dashboard/utils/dashboard_utils.py)
- [src/trulens_eval/trulens_eval/tru_custom_app.py](src/trulens_eval/trulens_eval/tru_custom_app.py)
- [tests/e2e/data/staged_packages.ipynb](tests/e2e/data/staged_packages.ipynb)
- [tests/e2e/test_snowflake_ai_observability.py](tests/e2e/test_snowflake_ai_observability.py)
- [tests/e2e/test_snowflake_connection.py](tests/e2e/test_snowflake_connection.py)
- [tests/e2e/test_snowflake_dashboard.py](tests/e2e/test_snowflake_dashboard.py)
- [tests/e2e/test_snowflake_feedback_evaluation.py](tests/e2e/test_snowflake_feedback_evaluation.py)
- [tests/e2e/test_snowflake_notebooks.py](tests/e2e/test_snowflake_notebooks.py)
- [tests/unit/test_otel_get_records_and_feedback.py](tests/unit/test_otel_get_records_and_feedback.py)
- [tests/util/snowflake_test_case.py](tests/util/snowflake_test_case.py)
- [zip_wheels.sh](zip_wheels.sh)

</details>



## Purpose and Scope

This document explains TruLens's comprehensive integration with Snowflake, including database connectivity, OTEL span export, server-side evaluation, and Cortex provider integration. For information about database abstractions that apply to all connectors, see [Session and Database Management](#2.3). For details on the feedback evaluation system, see [Feedback and Metric Evaluation System](#2.1).

The Snowflake integration enables:
- **Native event table storage** for OTEL spans using Snowflake's `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN`
- **Traditional SQL storage** via SQLAlchemy for compatibility with legacy modes
- **Server-side evaluation** using Snowflake Tasks, Streams, and Stored Procedures to compute feedback without client compute
- **Cortex provider** for evaluation using Snowflake's native LLM services
- **Dashboard deployment** options for Streamlit in Snowflake (SiS) or Snowpark Container Services (SPCS)

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Environment"
        App["Instrumented Application"]
        TruSession["TruSession"]
    end
    
    subgraph "SnowflakeConnector"
        Connector["SnowflakeConnector<br/>[connector.py:55-471]"]
        SnowparkSession["Snowpark Session"]
        EventTableDB["SnowflakeEventTableDB"]
        SQLAlchemyDB["SQLAlchemyDB"]
    end
    
    subgraph "Snowflake Platform"
        EventTable["Account Event Table<br/>OTEL Spans"]
        SQLTables["SQL Tables<br/>trulens_* tables"]
        
        subgraph "Server-Side Artifacts"
            Stage["TRULENS_PACKAGES_STAGE"]
            Stream["TRULENS_FEEDBACK_EVALS_STREAM"]
            StoredProc["TRULENS_RUN_DEFERRED_FEEDBACKS"]
            Task["TRULENS_FEEDBACK_EVALS_TASK"]
        end
        
        subgraph "Cortex Services"
            CortexLLM["Cortex LLM Functions<br/>complete()"]
            CortexEndpoint["CortexEndpoint"]
        end
        
        subgraph "Dashboard Options"
            SIS["Streamlit in Snowflake"]
            SPCS["Snowpark Container Services"]
        end
    end
    
    App --> TruSession
    TruSession --> Connector
    
    Connector --> SnowparkSession
    Connector --> EventTableDB
    Connector --> SQLAlchemyDB
    
    EventTableDB --> EventTable
    SQLAlchemyDB --> SQLTables
    
    SnowparkSession --> Stage
    Stream --> StoredProc
    StoredProc --> Task
    
    CortexEndpoint --> CortexLLM
    
    Connector --> SIS
    Connector --> SPCS
    
    style Connector fill:#e1f5ff
    style EventTableDB fill:#fff9c4
    style CortexEndpoint fill:#f0f4c3
```

**Description**: The `SnowflakeConnector` serves as the bridge between TruLens client code and Snowflake's platform capabilities. It manages a `Snowpark Session` for authentication and supports dual storage modes: `SnowflakeEventTableDB` for OTEL-native event tables, or `SQLAlchemyDB` for traditional SQL tables. Server-side artifacts enable feedback evaluation without client resources. The Cortex integration provides native LLM services for feedback functions.

**Sources**: 
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:55-471]()
- [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py]()

---

## SnowflakeConnector Initialization

### Connection Modes

The `SnowflakeConnector` supports three initialization modes:

| Mode | Parameters | Use Case |
|------|------------|----------|
| **Connection Parameters** | `account`, `user`, `password`, `database`, `schema`, `warehouse`, `role` | Direct connection with credentials |
| **Snowpark Session** | `snowpark_session` | Reuse existing authenticated session |
| **Session Creator** | `snowpark_session_creator` | Lazy session creation with connection pooling |

### Initialization Flow

```mermaid
graph TD
    Init["SnowflakeConnector.__init__()<br/>[connector.py:58-139]"]
    
    ValidateParams["Validate Connection Parameters<br/>[connector.py:176-237]"]
    CreateSession{"snowpark_session<br/>provided?"}
    CreateNew["_create_snowpark_session()<br/>[connector.py:151-174]"]
    ValidateParamstyle["_validate_snowpark_session_paramstyle()<br/>[connector.py:239-251]"]
    
    CheckOTEL{"OTEL tracing enabled<br/>AND use_account_event_table?"}
    
    InitEventTable["SnowflakeEventTableDB(session)"]
    InitSQL["_init_with_snowpark_session()<br/>[connector.py:253-322]"]
    
    SetupServerSide{"init_server_side?"}
    CreateArtifacts["ServerSideEvaluationArtifacts.set_up_all()<br/>[server_side_evaluation_artifacts.py:77-83]"]
    
    SetupSIS{"init_sis_dashboard?"}
    CreateSIS["SiSDashboardArtifacts.set_up_all()"]
    
    Init --> ValidateParams
    ValidateParams --> CreateSession
    CreateSession -->|No| CreateNew
    CreateSession -->|Yes| ValidateParamstyle
    CreateNew --> ValidateParamstyle
    
    ValidateParamstyle --> CheckOTEL
    
    CheckOTEL -->|Yes| InitEventTable
    CheckOTEL -->|No| InitSQL
    
    InitSQL --> SetupServerSide
    SetupServerSide -->|Yes| CreateArtifacts
    SetupServerSide -->|No| SetupSIS
    CreateArtifacts --> SetupSIS
    
    SetupSIS -->|Yes| CreateSIS
    SetupSIS -->|No| Done["Connector Ready"]
    CreateSIS --> Done
    
    style Init fill:#e1f5ff
    style InitEventTable fill:#fff9c4
    style CreateArtifacts fill:#f0f4c3
```

**Description**: Initialization follows a branching path based on configuration flags. When OTEL tracing is enabled and `use_account_event_table=True`, the connector creates a `SnowflakeEventTableDB` for native event table storage. Otherwise, it initializes a `SQLAlchemyDB` with Snowflake dialect. Server-side artifacts and SiS dashboard setup are optional initialization steps.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-322]()
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-83]()

### Key Configuration Parameters

```python
SnowflakeConnector(
    # Connection
    snowpark_session=session,              # Pre-authenticated session
    
    # Storage Mode
    use_account_event_table=True,          # Use OTEL event tables (default)
    
    # Server-Side Evaluation
    init_server_side=True,                 # Create stage, stream, stored proc, task
    init_server_side_with_staged_packages=True,  # Upload packages to stage
    
    # Dashboard
    init_sis_dashboard=False,              # Deploy Streamlit in Snowflake
    
    # Database Options
    database_prefix="trulens_",            # Prefix for SQL table names
    database_check_revision=True,          # Verify schema version
)
```

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-79]()
- [tests/util/snowflake_test_case.py:80-124]()

---

## Storage Modes: Event Tables vs SQL Tables

### Event Table Mode (OTEL-Native)

When `use_account_event_table=True` and OTEL tracing is enabled:

```mermaid
graph LR
    App["Instrumented App"]
    TracerProvider["OTEL TracerProvider"]
    Exporter["TruLensSnowflakeSpanExporter"]
    EventTable["Account Event Table"]
    
    App -->|"create spans"| TracerProvider
    TracerProvider -->|"export spans"| Exporter
    Exporter -->|"SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN"| EventTable
    
    EventTable -->|"query with"| GetEvents["GET_AI_OBSERVABILITY_EVENTS()"]
    
    style Exporter fill:#e1f5ff
    style EventTable fill:#fff9c4
```

**Description**: In event table mode, OTEL spans are exported directly to Snowflake's account-level event table using the `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` stored procedure. This approach leverages Snowflake's native observability infrastructure and integrates seamlessly with Snowflake's AI/ML monitoring tools.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:120-138]()
- [tests/util/snowflake_test_case.py:151-180]()

### SQL Table Mode (Legacy-Compatible)

When `use_account_event_table=False` or OTEL tracing is disabled:

```mermaid
graph LR
    App["Instrumented App"]
    Connector["SnowflakeConnector"]
    SQLAlchemy["SQLAlchemyDB"]
    
    subgraph "Snowflake Schema"
        AppsTable["trulens_apps"]
        RecordsTable["trulens_records"]
        FeedbacksTable["trulens_feedbacks"]
        FeedbackDefsTable["trulens_feedback_defs"]
    end
    
    App --> Connector
    Connector --> SQLAlchemy
    
    SQLAlchemy --> AppsTable
    SQLAlchemy --> RecordsTable
    SQLAlchemy --> FeedbacksTable
    SQLAlchemy --> FeedbackDefsTable
    
    style SQLAlchemy fill:#e1f5ff
```

**Description**: SQL table mode uses traditional relational tables with Snowflake's SQL engine via SQLAlchemy. This mode maintains compatibility with TruLens's legacy storage format and supports databases that don't have account event table functionality.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:253-283]()
- [src/core/trulens/core/database/sqlalchemy.py]()

### Mode Comparison

| Feature | Event Table Mode | SQL Table Mode |
|---------|------------------|----------------|
| **OTEL Integration** | Native, spans stored as events | Converted to records |
| **Schema** | Account-level event table | Per-schema SQL tables |
| **Query Interface** | `GET_AI_OBSERVABILITY_EVENTS()` | Standard SQL queries |
| **Snowflake Integration** | Deep (AI Observability features) | Standard (SQLAlchemy) |
| **Requirements** | OTEL tracing enabled, Enterprise features | Standard Snowflake account |
| **Use Case** | Production AI observability | Development, legacy compatibility |

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:120-138]()
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:253-283]()

---

## OTEL Span Export to Snowflake

### TruLensSnowflakeSpanExporter

The `TruLensSnowflakeSpanExporter` extends the OTEL `SpanExporter` interface to send spans to Snowflake's account event table:

```mermaid
sequenceDiagram
    participant App as "Instrumented App"
    participant Tracer as "OTEL TracerProvider"
    participant Exporter as "TruLensSnowflakeSpanExporter"
    participant Protobuf as "Protobuf Serializer"
    participant Stage as "Internal Stage"
    participant Snowflake as "SYSTEM$EXECUTE_AI_<br/>OBSERVABILITY_RUN"
    participant EventTable as "Account Event Table"
    
    App->>Tracer: Create spans
    Tracer->>Exporter: export(spans)
    
    loop For each span
        Exporter->>Protobuf: Serialize to protobuf
        Protobuf-->>Exporter: Protobuf bytes
    end
    
    Exporter->>Stage: Write protobuf files
    Stage-->>Exporter: Stage location
    
    Exporter->>Snowflake: EXECUTE_AI_OBSERVABILITY_RUN(<br/>stage_location, manifest)
    Snowflake->>EventTable: Insert events
    EventTable-->>Snowflake: Success
    
    Snowflake-->>Exporter: SpanExportResult.SUCCESS
```

**Description**: The exporter serializes OTEL spans to protobuf format, writes them to an internal Snowflake stage, then invokes `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` to ingest the data into the account event table. This batch-based approach minimizes API calls and leverages Snowflake's native storage.

**Sources**:
- [src/core/trulens/experimental/otel_tracing/core/exporter/connector.py:18-52]()

### Span Attributes and Event Schema

OTEL spans are enriched with TruLens-specific attributes:

| Attribute Namespace | Examples | Purpose |
|-------------------|----------|---------|
| `trulens.*` | `trulens.app.name`, `trulens.app.version` | App metadata |
| `gen_ai.*` | `gen_ai.request.model`, `gen_ai.response.id` | LLM interaction tracking |
| `cost.*` | `cost.cost`, `cost.currency`, `cost.num_tokens` | Cost tracking |
| `db.*` | `db.system`, `db.operation` | Database operations |

When queried from the event table, spans appear as events with structured attributes accessible via `FLATTEN` and JSON path queries.

**Sources**:
- [src/otel/semconv/trulens/otel/semconv/trace.py]()
- [tests/util/snowflake_test_case.py:162-172]()

---

## Server-Side Evaluation Pipeline

### Overview

Server-side evaluation enables feedback computation to run entirely within Snowflake's warehouse, eliminating the need for client-side compute resources:

```mermaid
graph TB
    subgraph "Client Side"
        App["App Invocation"]
        Record["Record Written<br/>to trulens_feedbacks"]
    end
    
    subgraph "Snowflake Warehouse"
        Stream["TRULENS_FEEDBACK_EVALS_STREAM<br/>[server_side_evaluation_artifacts.py:103-110]"]
        Task["TRULENS_FEEDBACK_EVALS_TASK<br/>[server_side_evaluation_artifacts.py:167-180]"]
        WrapperProc["TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER<br/>[server_side_evaluation_artifacts.py:144-165]"]
        StoredProc["TRULENS_RUN_DEFERRED_FEEDBACKS<br/>Python Stored Procedure<br/>[server_side_evaluation_stored_procedure.py]"]
        Stage["TRULENS_PACKAGES_STAGE<br/>[server_side_evaluation_artifacts.py:90-102]"]
        CortexComplete["Cortex complete()<br/>LLM Evaluation"]
    end
    
    subgraph "Storage"
        FeedbackTable["trulens_feedbacks"]
    end
    
    App --> Record
    Record --> FeedbackTable
    FeedbackTable --> Stream
    
    Stream -->|"SYSTEM$STREAM_HAS_DATA()"| Task
    Task -->|"Every 1 minute"| WrapperProc
    WrapperProc --> StoredProc
    
    StoredProc -->|"Load packages"| Stage
    StoredProc -->|"Call for evaluation"| CortexComplete
    CortexComplete -->|"Store results"| FeedbackTable
    
    style Stream fill:#fff9c4
    style StoredProc fill:#e1f5ff
    style Stage fill:#f0f4c3
```

**Description**: The pipeline uses Snowflake's native orchestration: a Stream tracks changes to `trulens_feedbacks`, a Task checks the stream every minute and triggers the wrapper stored procedure, which calls the Python stored procedure. The stored procedure loads TruLens packages from the stage, computes feedback using Cortex, and writes results back to the feedback table.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-181]()
- [tests/e2e/test_snowflake_feedback_evaluation.py:40-64]()

### ServerSideEvaluationArtifacts

The `ServerSideEvaluationArtifacts` class creates all necessary Snowflake objects:

```python
class ServerSideEvaluationArtifacts:
    def __init__(
        self,
        session: Session,
        database: str,
        schema: str,
        warehouse: str,
        database_prefix: str,
        use_staged_packages: bool,
    ):
        # ...
    
    def set_up_all(self) -> None:
        if self._use_staged_packages:
            self._set_up_stage()      # Create stage and upload packages
        self._set_up_stream()         # CDC on trulens_feedbacks
        self._set_up_stored_procedure()  # Python evaluation logic
        self._set_up_wrapper_stored_procedure()  # SQL wrapper
        self._set_up_task()           # Scheduled execution
```

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-83]()

### Stage and Package Deployment

The stage stores zipped TruLens packages for import into stored procedures:

**Packages Staged**:
- `trulens-connectors-snowflake`
- `trulens-core`
- `trulens-feedback`
- `trulens-otel-semconv`
- `trulens-providers-cortex`

**Build Process**:

```bash
# From zip_wheels.sh
zip_wheel() {
    cp ./dist/$1/trulens*-py3-none-any.whl ./tmp_build_zip
    cd ./tmp_build_zip
    unzip trulens*-py3-none-any.whl
    zip -r ../${OUTPUT_DIRECTORY}/$1.zip *
}
```

The stored procedure imports packages from the stage:

```sql
CREATE PROCEDURE TRULENS_RUN_DEFERRED_FEEDBACKS()
    IMPORTS = (
        '@TRULENS_PACKAGES_STAGE/trulens-connectors-snowflake.zip',
        '@TRULENS_PACKAGES_STAGE/trulens-core.zip',
        '@TRULENS_PACKAGES_STAGE/trulens-feedback.zip',
        '@TRULENS_PACKAGES_STAGE/trulens-otel-semconv.zip',
        '@TRULENS_PACKAGES_STAGE/trulens-providers-cortex.zip'
    )
    PACKAGES = ('alembic', 'dill', 'munch', ..., 'snowflake-ml-python')
    AS $$...$$ 
```

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:16-27]()
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:90-142]()
- [zip_wheels.sh:1-46]()

### Stream Configuration

The stream captures all inserts/updates to the `trulens_feedbacks` table:

```sql
CREATE STREAM TRULENS_FEEDBACK_EVALS_STREAM
    ON TABLE trulens_feedbacks
    SHOW_INITIAL_ROWS = TRUE
```

Key properties:
- **Change Data Capture (CDC)**: Tracks INSERT, UPDATE, DELETE operations
- **SHOW_INITIAL_ROWS = TRUE**: Includes existing rows when stream is created
- **Consumption**: Stream is cleared when data is processed by the DML query in the wrapper procedure

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:103-110]()

### Task Scheduling

The task runs every minute when the stream has data:

```sql
CREATE TASK TRULENS_FEEDBACK_EVALS_TASK
    WAREHOUSE = <warehouse>
    SCHEDULE = '1 MINUTE'
    ALLOW_OVERLAPPING_EXECUTION = FALSE
    SUSPEND_TASK_AFTER_NUM_FAILURES = 0
    WHEN SYSTEM$STREAM_HAS_DATA('TRULENS_FEEDBACK_EVALS_STREAM')
    AS
        CALL TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER()
```

Configuration details:
- **SCHEDULE**: Checks stream every minute
- **ALLOW_OVERLAPPING_EXECUTION = FALSE**: Prevents concurrent executions
- **SUSPEND_TASK_AFTER_NUM_FAILURES = 0**: Never auto-suspend (keeps retrying)
- **WHEN condition**: Only runs when stream has pending data

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:167-180]()
- [tests/e2e/test_snowflake_feedback_evaluation.py:40-43]()

---

## Cortex Provider Integration

### Cortex LLM Provider

The `Cortex` class integrates Snowflake's Cortex LLM functions for feedback evaluation:

```mermaid
graph TB
    subgraph "TruLens Feedback System"
        Feedback["Feedback Definition"]
        Provider["Cortex Provider<br/>[provider.py:21-247]"]
        Endpoint["CortexEndpoint<br/>[endpoint.py:134-183]"]
    end
    
    subgraph "Snowflake Cortex"
        Complete["snowflake.cortex.complete()"]
        Models["mistral-large2<br/>llama3.1-8b<br/>claude-3-5-sonnet<br/>..."]
    end
    
    subgraph "Cost Tracking"
        Callback["CortexCallback<br/>[endpoint.py:60-132]"]
        CostTable["cortex_model_costs.json<br/>[config/cortex_model_costs.json:1-24]"]
        Credits["Snowflake Credits"]
    end
    
    Feedback --> Provider
    Provider --> Endpoint
    Endpoint --> Complete
    Complete --> Models
    
    Endpoint --> Callback
    Callback --> CostTable
    CostTable --> Credits
    
    style Provider fill:#e1f5ff
    style Endpoint fill:#fff9c4
    style Callback fill:#f0f4c3
```

**Description**: The `Cortex` provider wraps Snowflake's `complete()` function for LLM inference. It supports multiple models, structured output (via JSON schema), and tracks cost in Snowflake credits based on token usage.

**Sources**:
- [src/providers/cortex/trulens/providers/cortex/provider.py:21-247]()
- [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-183]()
- [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()

### Initialization and Session Management

```python
from snowflake.snowpark import Session
from trulens.providers.cortex import Cortex

# Option 1: Pass session explicitly
connection_parameters = {
    "account": "<account>",
    "user": "<user>",
    "password": "<password>",
    "role": "<role>",
    "database": "<database>",
    "schema": "<schema>",
    "warehouse": "<warehouse>"
}
snowpark_session = Session.builder.configs(connection_parameters).create()
provider = Cortex(snowpark_session=snowpark_session, model_engine="llama3.1-8b")

# Option 2: Use default session (server-side evaluation)
Cortex.DEFAULT_SNOWPARK_SESSION = snowpark_session
provider = Cortex(model_engine="mistral-large2")

# Option 3: Infer from active session (SiS/SPCS environments)
# Automatically calls context.get_active_session()
provider = Cortex()
```

**Sources**:
- [src/providers/cortex/trulens/providers/cortex/provider.py:93-138]()
- [tests/util/snowflake_test_case.py:38]()

### Model Support and Costs

The provider supports all Cortex LLM models with per-million-token pricing:

| Model | Cost (per 1M tokens) | Use Case |
|-------|---------------------|----------|
| `mistral-large2` | 1.95 credits | General purpose |
| `llama3.1-8b` | 0.19 credits | Cost-effective, fast |
| `llama3.1-70b` | 1.21 credits | High quality |
| `claude-3-5-sonnet` | 2.55 credits | Advanced reasoning |
| `llama3.2-1b` | 0.04 credits | Minimal latency |

**Sources**:
- [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()
- [src/providers/cortex/trulens/providers/cortex/endpoint.py:64-94]()

### Cost Tracking with CortexCallback

```mermaid
sequenceDiagram
    participant Provider as "Cortex Provider"
    participant Complete as "complete()"
    participant SSEClient as "SSEClient (instrumented)"
    participant Callback as "CortexCallback"
    participant Cost as "Cost Object"
    
    Provider->>Complete: complete(model, prompt, options)
    Complete->>SSEClient: Stream events
    
    loop For each event
        SSEClient->>Callback: Event with usage data
        Callback->>Callback: _compute_credits_consumed()
        Callback->>Cost: Update n_tokens, cost
    end
    
    SSEClient-->>Complete: Completion text
    Complete-->>Provider: Result
```

**Description**: The `CortexCallback` instruments Snowflake's `SSEClient` to capture usage information from streamed events. When the final event with `finish_reason="stop"` arrives, it extracts token counts and computes Snowflake credits consumed based on the model-specific pricing table.

**Sources**:
- [src/providers/cortex/trulens/providers/cortex/endpoint.py:60-132]()
- [src/providers/cortex/trulens/providers/cortex/endpoint.py:145-183]()

### Server-Side Evaluation with Cortex

When feedback is evaluated server-side, Cortex is the only supported provider:

```python
from trulens.core.feedback import SnowflakeFeedback
from trulens.providers.cortex import Cortex

# Only Cortex provider is allowed in SnowflakeFeedback
cortex = Cortex(snowpark_session, retry_timeout=60)
f_snowflake = SnowflakeFeedback(cortex.relevance).on_input_output()

# This would raise ValueError
from trulens.providers.openai import OpenAI
f_invalid = SnowflakeFeedback(OpenAI().relevance)  # Error!
```

**Validation**:
```python
# From SnowflakeFeedback class
if not isinstance(imp.model_obj, trulens.providers.cortex.provider.Cortex):
    raise ValueError(
        "`SnowflakeFeedback` can only support feedback functions "
        "defined in `trulens-providers-cortex` package's, "
        "`trulens.providers.cortex.provider.Cortex` class!"
    )
```

**Sources**:
- [tests/e2e/test_snowflake_feedback_evaluation.py:65-72]()
- [tests/e2e/test_snowflake_feedback_evaluation.py:280-286]()

---

## Run and External Agent Management

### ExternalAgentDao and RunDao

When using Snowflake's account event table, TruLens creates EXTERNAL AGENT entities to track applications:

```mermaid
graph TB
    App["TruBasicApp / TruChain / ..."]
    Connector["SnowflakeConnector"]
    
    subgraph "DAO Layer"
        ExternalAgentDao["ExternalAgentDao<br/>[dao/external_agent.py]"]
        RunDao["RunDao<br/>[dao/run.py]"]
    end
    
    subgraph "Snowflake Objects"
        Agent["EXTERNAL AGENT<br/>name + version"]
        Runs["Runs metadata"]
    end
    
    App -->|"Initialize"| Connector
    Connector -->|"initialize_snowflake_dao_fields()"| ExternalAgentDao
    Connector -->|"initialize_snowflake_dao_fields()"| RunDao
    
    ExternalAgentDao -->|"create_agent_if_not_exist()"| Agent
    RunDao -->|"Track executions"| Runs
    
    style ExternalAgentDao fill:#e1f5ff
    style RunDao fill:#fff9c4
```

**Description**: For event table mode, TruLens registers each instrumented application as an EXTERNAL AGENT in Snowflake. The `ExternalAgentDao` manages agent entities, while `RunDao` tracks individual run executions. This integrates TruLens apps with Snowflake's AI observability framework.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-470]()
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py]()
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py]()

### Initialization Flow

```python
def initialize_snowflake_dao_fields(
    self,
    object_type: str,
    app_name: str,
    app_version: str,
) -> Tuple[ExternalAgentDao, RunDao, str, str]:
    
    if object_type == ObjectType.EXTERNAL_AGENT:
        # Create DAOs
        snowflake_app_dao = ExternalAgentDao(self.snowpark_session)
        snowflake_run_dao = RunDao(self.snowpark_session)
        
        # Register agent if not exists
        agent_name, agent_version = snowflake_app_dao.create_agent_if_not_exist(
            name=app_name,
            version=app_version,
        )
        
        return (snowflake_app_dao, snowflake_run_dao, agent_name, agent_version)
```

This method is called during app initialization to ensure the EXTERNAL AGENT exists before spans are exported.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-470]()

---

## Dashboard Deployment Options

### Streamlit in Snowflake (SiS)

The `SiSDashboardArtifacts` class deploys the TruLens dashboard as a native Streamlit app in Snowflake:

```mermaid
graph TB
    Connector["SnowflakeConnector"]
    
    subgraph "SiS Artifacts"
        SISArtifacts["SiSDashboardArtifacts<br/>[sis_dashboard_artifacts.py]"]
        Stage["Internal Stage"]
        Streamlit["TRULENS_DASHBOARD<br/>Streamlit App"]
    end
    
    subgraph "Deployment Process"
        Upload["Upload dashboard code"]
        CreateApp["CREATE STREAMLIT"]
        SetEnv["Set environment.yml"]
    end
    
    Connector -->|"_set_up_sis_dashboard()"| SISArtifacts
    SISArtifacts --> Upload
    Upload --> Stage
    Stage --> CreateApp
    CreateApp --> Streamlit
    SISArtifacts --> SetEnv
    
    style SISArtifacts fill:#e1f5ff
    style Streamlit fill:#fff9c4
```

**Description**: SiS deployment creates a native Streamlit application within Snowflake that can be accessed through Snowsight. The dashboard code is uploaded to a stage, and a Streamlit object is created with the appropriate environment dependencies.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/sis_dashboard_artifacts.py]()
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:380-394]()

### Snowpark Container Services (SPCS)

For production deployments requiring custom compute or network isolation, the dashboard can be deployed as a containerized service in SPCS. This approach provides:

- **Custom compute pools**: Control CPU/memory/GPU resources
- **Network isolation**: Private endpoints within VPC
- **Persistent storage**: Mounted volumes for state
- **Load balancing**: High-availability configurations

SPCS deployment is an alternative to SiS for enterprise production use cases.

**Sources**:
- High-level diagrams (Diagram 6)

### Deployment Configuration

```python
# Enable SiS dashboard during connector initialization
connector = SnowflakeConnector(
    snowpark_session=session,
    init_sis_dashboard=True,                      # Deploy Streamlit app
    init_server_side_with_staged_packages=True,   # Include dashboard packages
)

# Access dashboard
# Navigate to Snowsight -> Streamlit -> TRULENS_DASHBOARD
```

When `init_sis_dashboard=True`, the connector:
1. Creates an internal stage for dashboard code
2. Uploads TruLens dashboard package
3. Creates environment.yml with dependencies
4. Executes `CREATE STREAMLIT` command
5. Sets up connection to the same database/schema

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:380-394]()
- [tests/util/snowflake_test_case.py:80-89]()

---

## Package Staging for Snowflake Notebooks

TruLens packages can be loaded from a Snowflake stage in Snowflake Notebooks:

```python
import shutil
import sys
from snowflake.snowpark.context import get_active_session

TRULENS_PACKAGES = [
    "trulens-connectors-snowflake",
    "trulens-core",
    "trulens-feedback",
    "trulens-otel-semconv",
    "trulens-providers-cortex",
]
STAGE_NAME = "TRULENS_PACKAGES_STAGE"

def use_package(
    trulens_package: str,
    zip_directory: str = "/tmp/zip",
    expanded_directory: str = "/tmp/expanded",
) -> None:
    snowpark_session = get_active_session()
    snowpark_session.file.get(
        f"@{STAGE_NAME}/{trulens_package}.zip", zip_directory
    )
    shutil.unpack_archive(
        f"{zip_directory}/{trulens_package}.zip", expanded_directory
    )
    sys.path.insert(0, expanded_directory)

# Load all packages
for trulens_package in TRULENS_PACKAGES:
    use_package(trulens_package)

# Now imports work
import trulens.connectors.snowflake
import trulens.core
```

**Sources**:
- [tests/e2e/data/staged_packages.ipynb:33-59]()
- [tests/e2e/test_snowflake_notebooks.py:36-53]()

---

## Testing Infrastructure

### SnowflakeTestCase

The `SnowflakeTestCase` base class provides utilities for Snowflake integration tests:

```python
class SnowflakeTestCase(TruTestCase):
    def setUp(self):
        # Read connection parameters from environment
        self._snowflake_connection_parameters = {
            "account": os.environ["SNOWFLAKE_ACCOUNT"],
            "user": os.environ["SNOWFLAKE_USER"],
            "password": os.environ["SNOWFLAKE_USER_PASSWORD"],
            "database": os.environ["SNOWFLAKE_DATABASE"],
            "role": os.environ["SNOWFLAKE_ROLE"],
            "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
        }
        
        # Create session
        self._snowpark_session = Session.builder.configs(
            self._snowflake_connection_parameters
        ).create()
        
        # Set default Cortex session
        Cortex.DEFAULT_SNOWPARK_SESSION = self._snowpark_session
```

Key utilities:
- `get_session()`: Create TruSession with auto-generated schema name
- `create_and_use_schema()`: Create test schema with UUID suffix
- `run_query()`: Execute SQL and collect results
- `_wait_for_num_results()`: Poll for expected data with timeout

**Sources**:
- [tests/util/snowflake_test_case.py:21-201]()

### Test Validation Patterns

```python
def _validate_num_spans_for_app(
    self, app_name: str, num_expected_spans: int
) -> List[Row]:
    # Flush exporter
    TruSession().force_flush()
    
    # Query event table
    return self._wait_for_num_results(
        """
        SELECT * FROM table(snowflake.local.GET_AI_OBSERVABILITY_EVENTS(
            ?, ?, ?, ?
        ))
        """,
        [database, schema, app_name.upper(), "EXTERNAL AGENT"],
        num_expected_spans,
    )
```

This pattern validates spans were exported correctly to the event table.

**Sources**:
- [tests/util/snowflake_test_case.py:151-180]()

---

## Configuration and Best Practices

### Environment Configuration

Required environment variables for Snowflake integration:

```bash
export SNOWFLAKE_ACCOUNT="<account_identifier>"
export SNOWFLAKE_USER="<username>"
export SNOWFLAKE_USER_PASSWORD="<password>"
export SNOWFLAKE_DATABASE="<database>"
export SNOWFLAKE_SCHEMA="<schema>"
export SNOWFLAKE_WAREHOUSE="<warehouse>"
export SNOWFLAKE_ROLE="<role>"

# For OTEL event table mode
export TRULENS_OTEL_TRACING="1"
```

**Sources**:
- [tests/util/snowflake_test_case.py:25-33]()

### Recommended Initialization Patterns

**For Development/Testing**:
```python
connector = SnowflakeConnector(
    snowpark_session=session,
    use_account_event_table=False,         # Use SQL tables
    init_server_side=False,                # Skip server-side setup
    database_check_revision=False,         # Skip version checks
)
```

**For Production with Event Tables**:
```python
connector = SnowflakeConnector(
    snowpark_session=session,
    use_account_event_table=True,          # OTEL event tables
    init_server_side=True,                 # Enable server-side eval
    init_server_side_with_staged_packages=True,  # Upload packages
    init_sis_dashboard=True,               # Deploy dashboard
)
```

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-79]()
- [tests/util/snowflake_test_case.py:80-124]()

### Paramstyle Validation

Snowflake connections must use `paramstyle='qmark'` for proper binding support:

```python
import snowflake.connector
from snowflake.snowpark import Session

# Ensure qmark paramstyle
snowflake.connector.paramstyle = 'qmark'

snowflake_connection = snowflake.connector.connect(
    account=account,
    user=user,
    password=password,
    paramstyle='qmark',  # Explicit override
)

snowpark_session = Session.builder.configs({
    "connection": snowflake_connection
}).create()
```

The connector validates this on initialization and raises `ValueError` if paramstyle is `pyformat`.

**Sources**:
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:239-251]()
- [tests/e2e/test_snowflake_connection.py:69-97]()

---

## Summary of Key Components

| Component | File/Class | Purpose |
|-----------|-----------|---------|
| **SnowflakeConnector** | [connector.py:55-471]() | Main integration class, manages sessions and modes |
| **SnowflakeEventTableDB** | [snowflake_event_table_db.py]() | OTEL event table storage backend |
| **TruLensSnowflakeSpanExporter** | [exporter/connector.py:18-52]() | Exports OTEL spans to Snowflake |
| **ServerSideEvaluationArtifacts** | [server_side_evaluation_artifacts.py:58-181]() | Creates stage, stream, stored proc, task |
| **Cortex Provider** | [provider.py:21-247]() | Snowflake Cortex LLM integration |
| **CortexEndpoint** | [endpoint.py:134-183]() | Endpoint wrapper for Cortex |
| **CortexCallback** | [endpoint.py:60-132]() | Cost tracking for Cortex models |
| **ExternalAgentDao** | [dao/external_agent.py]() | Manages EXTERNAL AGENT entities |
| **RunDao** | [dao/run.py]() | Tracks run metadata |
| **SiSDashboardArtifacts** | [sis_dashboard_artifacts.py]() | Deploys Streamlit dashboard |

**Sources**: All files listed in table above.

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



TruLens is an observability framework for Large Language Model (LLM) applications that provides instrumentation, evaluation, and visualization capabilities. The framework wraps existing LLM applications with OpenTelemetry-based tracing to capture execution details, computes evaluation metrics through LLM-based feedback functions, and stores results in configurable databases (SQLite, PostgreSQL, Snowflake).

This page provides a high-level introduction to TruLens' architecture, package organization, and core concepts. For detailed subsystem documentation, see: [Core Architecture](#2), [Package Structure](#3), [Snowflake Integration](#4), [User Interfaces](#5), [Advanced Features](#6), and [Development and Deployment](#7).

**Sources**: [README.md:10-26]()
</thinking>

## System Architecture

The TruLens architecture consists of six primary layers:

```mermaid
graph TB
    subgraph "User Interface Layer"
        Notebook["Jupyter Notebooks"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Application Wrapper Layer"
        TruChain["TruChain<br/>(langchain apps)"]
        TruLlama["TruLlama<br/>(llamaindex apps)"]
        TruGraph["TruGraph<br/>(langgraph apps)"]
        TruBasicApp["TruBasicApp<br/>(simple apps)"]
        TruCustomApp["TruCustomApp<br/>(custom apps)"]
    end
    
    subgraph "Session Management Layer"
        TruSession["TruSession<br/>(main API entry point)"]
    end
    
    subgraph "Core Services Layer"
        Instrument["@instrument decorator"]
        TracerProvider["OpenTelemetry TracerProvider"]
        Evaluator["Evaluator thread"]
        RunManager["RunManager"]
    end
    
    subgraph "Provider Layer"
        Feedback["Feedback/Metric definitions"]
        LLMProvider["LLMProvider interface"]
        OpenAIProvider["OpenAI"]
        BedrockProvider["Bedrock"]
        CortexProvider["Cortex"]
    end
    
    subgraph "Persistence Layer"
        DBConnector["DBConnector interface"]
        SQLAlchemyDB["SQLAlchemyDB<br/>(SQLite/Postgres)"]
        SnowflakeEventTableDB["SnowflakeEventTableDB"]
        SnowflakeSpanExporter["TruLensSnowflakeSpanExporter"]
    end
    
    subgraph "Visualization Layer"
        Dashboard["Streamlit Dashboard"]
        Leaderboard["trulens_leaderboard()"]
        RecordViewer["Record inspection views"]
    end
    
    Notebook --> TruChain
    Notebook --> TruLlama
    Notebook --> TruGraph
    CLI --> TruBasicApp
    
    TruChain --> TruSession
    TruLlama --> TruSession
    TruGraph --> TruSession
    TruBasicApp --> TruSession
    TruCustomApp --> TruSession
    
    TruSession --> Instrument
    TruSession --> TracerProvider
    TruSession --> Evaluator
    TruSession --> RunManager
    TruSession --> DBConnector
    
    Instrument --> TracerProvider
    Evaluator --> Feedback
    Feedback --> LLMProvider
    
    LLMProvider --> OpenAIProvider
    LLMProvider --> BedrockProvider
    LLMProvider --> CortexProvider
    
    TracerProvider --> SnowflakeSpanExporter
    SnowflakeSpanExporter --> SnowflakeEventTableDB
    
    DBConnector --> SQLAlchemyDB
    DBConnector --> SnowflakeEventTableDB
    
    Dashboard --> Leaderboard
    Dashboard --> RecordViewer
    Dashboard --> DBConnector
```

**Layer Descriptions**:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| User Interface | Entry points for developers | Jupyter notebooks, CLI scripts |
| Application Wrapper | Framework-specific instrumentation | `TruChain`, `TruLlama`, `TruGraph`, `TruBasicApp`, `TruCustomApp` classes |
| Session Management | Central orchestration and configuration | `TruSession` class manages database connections, OTEL setup, evaluation lifecycle |
| Core Services | Execution tracing and evaluation | `@instrument` decorator, `TracerProvider`, `Evaluator` thread, `RunManager` |
| Provider | LLM API abstractions for evaluation | `LLMProvider` interface with implementations for OpenAI, Bedrock, Cortex, etc. |
| Persistence | Data storage abstractions | `DBConnector` interface, `SQLAlchemyDB`, `SnowflakeEventTableDB` implementations |
| Visualization | Data exploration interface | Streamlit dashboard with `trulens_leaderboard()`, record viewers, trace viewers |

**Sources**: [README.md:27-36]()

## Core Capabilities

TruLens provides four primary capabilities for LLM application observability:

| Capability | Implementation | Details |
|------------|----------------|---------|
| **Instrumentation** | `@instrument` decorator, OTEL spans | Wraps application methods to generate structured spans (RECORD_ROOT, GENERATION, RETRIEVAL, EVAL) using OpenTelemetry TracerProvider |
| **Evaluation** | `Feedback` class, `LLMProvider` interface | Computes metrics (groundedness, relevance, coherence) by calling LLM APIs with structured prompts; supports OpenAI, Bedrock, Cortex, HuggingFace, LiteLLM |
| **Persistence** | `DBConnector`, `SQLAlchemyDB`, `SnowflakeEventTableDB` | Stores spans and evaluation results in SQLite (default), PostgreSQL, MySQL, or Snowflake account event tables |
| **Visualization** | Streamlit dashboard (`trulens.dashboard`) | Web interface with `trulens_leaderboard()` for app comparison, record viewers for trace inspection, feedback visualization |

**Supported Frameworks**:
- LangChain (via `TruChain` class in `trulens-apps-langchain`)
- LangGraph (via `TruGraph` class in `trulens-apps-langgraph`)
- LlamaIndex (via `TruLlama` class in `trulens-apps-llamaindex`)
- Custom applications (via `TruBasicApp`, `TruCustomApp` classes in `trulens-core`)

**Sources**: [README.md:14-26]()

## Component Architecture

The following diagram maps TruLens components to their implementing classes and modules:

```mermaid
graph TB
    subgraph "trulens.core.app"
        App["App base class"]
        TruBasicApp["TruBasicApp"]
        TruCustomApp["TruCustomApp"]
    end
    
    subgraph "trulens.core.session"
        TruSession["TruSession<br/>__init__()"]
        TruSessionDBMethods["get_records_and_feedback()<br/>add_feedback()<br/>start_evaluator()"]
    end
    
    subgraph "trulens.core.instruments"
        InstrumentDecorator["@instrument<br/>class_filter<br/>method_filter"]
    end
    
    subgraph "trulens.core.database.connector"
        DBConnector["DBConnector<br/>insert_record()<br/>get_records()"]
    end
    
    subgraph "trulens.core.database.sqlalchemy"
        SQLAlchemyDB["SQLAlchemyDB<br/>__init__(database_url)"]
    end
    
    subgraph "trulens.connectors.snowflake"
        SnowflakeConnector["SnowflakeConnector<br/>__init__(snowpark_session)"]
        SnowflakeEventTableDB["SnowflakeEventTableDB<br/>workspace_name<br/>workspace_version"]
    end
    
    subgraph "trulens.feedback"
        Feedback["Feedback<br/>__init__(imp, selector, aggregator)"]
        LLMProvider["LLMProvider<br/>generate_score()"]
    end
    
    subgraph "trulens.providers.openai"
        OpenAI["OpenAI<br/>model_engine"]
    end
    
    subgraph "trulens.providers.cortex"
        Cortex["Cortex<br/>model_engine<br/>snowpark_session"]
    end
    
    subgraph "trulens.core.experimental.feature"
        Evaluator["Evaluator<br/>start()<br/>stop()"]
        FeedbackComputer["_compute_feedback_on_spans()"]
    end
    
    subgraph "trulens.dashboard"
        DashboardFuncs["run_dashboard()<br/>trulens_leaderboard()<br/>trulens_feedback()"]
    end
    
    subgraph "opentelemetry.sdk.trace"
        TracerProvider["TracerProvider"]
        Span["Span"]
    end
    
    App --> InstrumentDecorator
    TruBasicApp --> App
    TruCustomApp --> App
    
    TruSession --> DBConnector
    TruSession --> TracerProvider
    TruSession --> Evaluator
    TruSessionDBMethods --> TruSession
    
    InstrumentDecorator --> Span
    
    DBConnector --> SQLAlchemyDB
    DBConnector --> SnowflakeConnector
    SnowflakeConnector --> SnowflakeEventTableDB
    
    Evaluator --> FeedbackComputer
    FeedbackComputer --> Feedback
    Feedback --> LLMProvider
    
    LLMProvider --> OpenAI
    LLMProvider --> Cortex
    
    DashboardFuncs --> DBConnector
```

**Core Component Table**:

| Component | Module Path | Key Methods/Attributes | Purpose |
|-----------|-------------|----------------------|---------|
| `App` | `trulens.core.app` | `main_call()`, `with_record()` | Base class for wrapping applications with instrumentation |
| `TruBasicApp` | `trulens.core.app.basic` | `__init__(app_function)` | Wraps simple Python functions |
| `TruCustomApp` | `trulens.core.app.custom` | `__init__(app)` | Wraps custom objects with dynamic method detection |
| `TruSession` | `trulens.core.session` | `__init__(database_url)`, `start_evaluator()` | Main API entry point; manages database, OTEL, evaluation |
| `@instrument` | `trulens.core.instruments` | Decorator parameters: `class_filter`, `method_filter` | Wraps methods to generate OTEL spans |
| `DBConnector` | `trulens.core.database.connector` | `insert_record()`, `get_records()` | Abstract interface for database operations |
| `SQLAlchemyDB` | `trulens.core.database.sqlalchemy` | `__init__(database_url)` | SQLAlchemy implementation for SQLite/Postgres/MySQL |
| `SnowflakeEventTableDB` | `trulens.connectors.snowflake.connector` | `workspace_name`, `workspace_version` | Snowflake account event table implementation |
| `Feedback` | `trulens.feedback.feedback` | `__init__(imp, selector, aggregator)` | Defines evaluation metrics with implementation, selector, aggregator |
| `LLMProvider` | `trulens.feedback.llm_provider` | `generate_score()` | Abstract interface for calling LLM APIs |
| `Evaluator` | `trulens.core.experimental.feature` | `start()`, `stop()` | Background thread for computing feedback on spans |

**Sources**: [README.md:27-36]()

## Package Organization

TruLens uses a modular package structure with `trulens-core` as the foundation and optional extension packages for specific frameworks and providers.

```mermaid
graph TB
    subgraph "Foundation"
        OTELSemconv["trulens-otel-semconv<br/>src/otel/semconv"]
        Core["trulens-core<br/>src/core"]
    end
    
    subgraph "Core Extensions"
        Feedback["trulens-feedback<br/>src/feedback"]
        Dashboard["trulens-dashboard<br/>src/dashboard"]
    end
    
    subgraph "Framework Apps"
        LangChain["trulens-apps-langchain<br/>src/apps/langchain"]
        LangGraph["trulens-apps-langgraph<br/>src/apps/langgraph"]
        LlamaIndex["trulens-apps-llamaindex<br/>src/apps/llamaindex"]
        Nemo["trulens-apps-nemo<br/>src/apps/nemo<br/>(DEPRECATED)"]
    end
    
    subgraph "LLM Providers"
        OpenAI["trulens-providers-openai<br/>src/providers/openai"]
        Bedrock["trulens-providers-bedrock<br/>src/providers/bedrock"]
        Cortex["trulens-providers-cortex<br/>src/providers/cortex"]
        HuggingFace["trulens-providers-huggingface<br/>src/providers/huggingface"]
        LiteLLM["trulens-providers-litellm<br/>src/providers/litellm"]
        LangChainProv["trulens-providers-langchain<br/>src/providers/langchain"]
    end
    
    subgraph "Data Connectors"
        SnowflakeConn["trulens-connectors-snowflake<br/>src/connectors/snowflake"]
    end
    
    subgraph "Meta Package"
        TruLens["trulens<br/>src/trulens"]
    end
    
    OTELSemconv --> Core
    Core --> Feedback
    Core --> Dashboard
    Core --> LangChain
    Core --> LangGraph
    Core --> LlamaIndex
    Core --> Nemo
    Core --> SnowflakeConn
    
    Feedback --> OpenAI
    Feedback --> Bedrock
    Feedback --> Cortex
    Feedback --> HuggingFace
    Feedback --> LiteLLM
    Feedback --> LangChainProv
    
    LangChain --> LangGraph
    LangChain --> Nemo
    
    TruLens --> Core
    TruLens --> Feedback
    TruLens --> Dashboard
```

**Package Descriptions**:

| Package Name | Directory | Key Exports | Dependencies |
|-------------|-----------|-------------|--------------|
| `trulens-otel-semconv` | `src/otel/semconv/` | OTEL semantic conventions (span kinds, attributes) | `opentelemetry-semantic-conventions>=0.36b0` |
| `trulens-core` | `src/core/` | `App`, `TruSession`, `DBConnector`, `@instrument` | `trulens-otel-semconv`, `opentelemetry-api`, `opentelemetry-sdk`, `sqlalchemy`, `pydantic` |
| `trulens-feedback` | `src/feedback/` | `Feedback`, `LLMProvider`, `Groundedness`, `Relevance` | `trulens-core`, `nltk`, `scikit-learn` |
| `trulens-dashboard` | `src/dashboard/` | `run_dashboard()`, `trulens_leaderboard()` | `trulens-core`, `streamlit`, `plotly` |
| `trulens-apps-langchain` | `src/apps/langchain/` | `TruChain` | `trulens-core`, `langchain`, `langchain-core` |
| `trulens-apps-langgraph` | `src/apps/langgraph/` | `TruGraph` | `trulens-core`, `trulens-apps-langchain`, `langgraph` |
| `trulens-apps-llamaindex` | `src/apps/llamaindex/` | `TruLlama` | `trulens-core`, `llama-index` |
| `trulens-providers-openai` | `src/providers/openai/` | `OpenAI` | `trulens-core`, `trulens-feedback`, `openai` |
| `trulens-providers-cortex` | `src/providers/cortex/` | `Cortex` | `trulens-core`, `trulens-feedback`, `snowflake-snowpark-python` |
| `trulens-connectors-snowflake` | `src/connectors/snowflake/` | `SnowflakeConnector`, `SnowflakeEventTableDB` | `trulens-core`, `snowflake-snowpark-python`, `snowflake-sqlalchemy` |
| `trulens` | `src/trulens/` | Meta-package (no code, aggregates dependencies) | `trulens-core`, `trulens-feedback`, `trulens-dashboard` |

**Sources**: [README.md:39-43]()

## Data Flow

The following diagram illustrates the execution flow from application invocation through evaluation to storage:

```mermaid
sequenceDiagram
    participant User
    participant TruApp as "TruApp wrapper"
    participant OTEL as "TracerProvider"
    participant Session as "TruSession"
    participant Exporter as "SpanExporter"
    participant DB as "DBConnector"
    participant Evaluator as "Evaluator thread"
    participant Feedback as "Feedback.imp()"
    participant Provider as "LLMProvider"
    
    User->>TruApp: __init__(app, feedbacks=[...])
    User->>TruApp: with_record()
    TruApp->>OTEL: start_span(RECORD_ROOT)
    
    loop "Application execution"
        TruApp->>OTEL: @instrument creates spans
        OTEL->>OTEL: GENERATION, RETRIEVAL spans
    end
    
    OTEL->>TruApp: end_span(RECORD_ROOT)
    TruApp->>Session: __exit__()
    Session->>OTEL: force_flush()
    OTEL->>Exporter: on_end(spans)
    Exporter->>DB: insert_record()
    
    alt "FeedbackMode.WITH_APP_THREAD"
        Session->>Evaluator: enqueue spans
        Evaluator->>DB: get_spans()
        Evaluator->>Feedback: __call__(args)
        Feedback->>Provider: generate_score()
        Provider-->>Feedback: score, reasoning
        Feedback-->>Evaluator: FeedbackResult
        Evaluator->>DB: insert_feedback()
    end
    
    User->>Session: get_records_and_feedback()
    Session->>DB: query records + feedbacks
    DB-->>Session: DataFrame
    Session-->>User: records_and_feedback
```

**Execution Phases**:

1. **Initialization**: User creates `TruApp` wrapper with application and list of `Feedback` objects
2. **Recording**: `with_record()` context creates RECORD_ROOT span via OTEL `TracerProvider`
3. **Tracing**: `@instrument` decorator generates child spans (GENERATION, RETRIEVAL) during execution
4. **Export**: On context exit, `force_flush()` sends spans to `SpanExporter`, which calls `DBConnector.insert_record()`
5. **Evaluation**: `Evaluator` thread retrieves spans, executes `Feedback.imp()` functions via `LLMProvider.generate_score()`, stores results with `insert_feedback()`
6. **Retrieval**: User calls `TruSession.get_records_and_feedback()` to query results as pandas DataFrame

**Sources**: [README.md:45-51]()

## Integration Support

TruLens supports multiple LLM frameworks, evaluation providers, and storage backends through pluggable interfaces:

**Framework Integration Table**:

| Framework | Package | Wrapper Class | Module Path |
|-----------|---------|---------------|-------------|
| LangChain | `trulens-apps-langchain` | `TruChain` | `trulens.apps.langchain.TruChain` |
| LangGraph | `trulens-apps-langgraph` | `TruGraph` | `trulens.apps.langgraph.TruGraph` |
| LlamaIndex | `trulens-apps-llamaindex` | `TruLlama` | `trulens.apps.llamaindex.TruLlama` |
| Custom Python | `trulens-core` | `TruBasicApp` | `trulens.core.app.basic.TruBasicApp` |
| Custom Objects | `trulens-core` | `TruCustomApp` | `trulens.core.app.custom.TruCustomApp` |

**LLM Provider Table**:

| Provider | Package | Class | Module Path | Initialization |
|----------|---------|-------|-------------|----------------|
| OpenAI | `trulens-providers-openai` | `OpenAI` | `trulens.providers.openai.OpenAI` | `OpenAI(model_engine="gpt-4")` |
| AWS Bedrock | `trulens-providers-bedrock` | `Bedrock` | `trulens.providers.bedrock.Bedrock` | `Bedrock(model_id="anthropic.claude-v2")` |
| Snowflake Cortex | `trulens-providers-cortex` | `Cortex` | `trulens.providers.cortex.Cortex` | `Cortex(model_engine="mistral-large")` |
| HuggingFace | `trulens-providers-huggingface` | `HuggingFace` | `trulens.providers.huggingface.HuggingFace` | `HuggingFace(model="meta-llama/Llama-2-7b")` |
| LiteLLM | `trulens-providers-litellm` | `LiteLLM` | `trulens.providers.litellm.LiteLLM` | `LiteLLM(model_engine="azure/gpt-4")` |
| LangChain | `trulens-providers-langchain` | `LangChainLLMProvider` | `trulens.providers.langchain` | `LangChainLLMProvider(llm=ChatOpenAI())` |

**Database Connector Table**:

| Database | Class | Module Path | Initialization |
|----------|-------|-------------|----------------|
| SQLite | `SQLAlchemyDB` | `trulens.core.database.sqlalchemy.SQLAlchemyDB` | `TruSession(database_url="sqlite:///trulens.sqlite")` |
| PostgreSQL | `SQLAlchemyDB` | `trulens.core.database.sqlalchemy.SQLAlchemyDB` | `TruSession(database_url="postgresql://user:pass@host/db")` |
| MySQL | `SQLAlchemyDB` | `trulens.core.database.sqlalchemy.SQLAlchemyDB` | `TruSession(database_url="mysql://user:pass@host/db")` |
| Snowflake | `SnowflakeConnector` | `trulens.connectors.snowflake.SnowflakeConnector` | `SnowflakeConnector(snowpark_session=session)` |

**Sources**: [README.md:39-43]()

## Basic Usage Pattern

TruLens follows a standard instrumentation workflow:

**Installation**:
```bash
pip install trulens
```

**Typical Usage Code Pattern**:

1. Initialize `TruSession` with database configuration
2. Wrap application with framework-specific class (`TruChain`, `TruLlama`, etc.)
3. Define `Feedback` functions using `LLMProvider` instances
4. Execute application within `with_record()` context
5. Query results with `get_records_and_feedback()`
6. Launch dashboard with `run_dashboard()`

**Code Example References**:
- Quickstart notebook: [examples/quickstart/quickstart.ipynb]()
- LangChain integration: [examples/quickstart/langchain_quickstart.ipynb]()

**Key API Methods**:

| Method | Class | Purpose |
|--------|-------|---------|
| `TruSession.__init__(database_url)` | `TruSession` | Initialize session with database connection string |
| `TruChain(app, feedbacks)` | `TruChain` | Wrap LangChain application with feedback definitions |
| `with_record(app)` | `App` | Context manager that creates RECORD_ROOT span |
| `get_records_and_feedback()` | `TruSession` | Query all records and feedback results as DataFrame |
| `run_dashboard()` | Module function | Launch Streamlit dashboard on localhost |
| `start_evaluator()` | `TruSession` | Start background thread for computing feedback |

**Sources**: [README.md:39-51]()

## Design Principles

The TruLens architecture implements five core design principles:

**1. OpenTelemetry Standard Compliance**

All instrumentation generates OTEL-compliant spans with semantic conventions defined in `trulens-otel-semconv`. Span types include RECORD_ROOT, GENERATION, RETRIEVAL, EVAL. The system uses standard `TracerProvider` from `opentelemetry.sdk.trace`.

**2. Framework Abstraction**

The `App` base class in `trulens.core.app` provides generic instrumentation via the `@instrument` decorator. Framework-specific subclasses (`TruChain`, `TruLlama`, `TruGraph`) extend this base with framework-specific method mappings.

**3. Provider Interface Abstraction**

The `LLMProvider` interface in `trulens.feedback.llm_provider` defines `generate_score()` method. Implementations (`OpenAI`, `Bedrock`, `Cortex`, etc.) handle provider-specific API calls, authentication, and response parsing.

**4. Storage Abstraction**

The `DBConnector` interface in `trulens.core.database.connector` defines persistence methods. Implementations include:
- `SQLAlchemyDB` for SQL databases (SQLite, PostgreSQL, MySQL)
- `SnowflakeEventTableDB` for Snowflake account event tables

**5. Modular Package Dependencies**

Each package in `src/` directory is independently installable. Users install only required packages:
- `pip install trulens-core` for basic instrumentation
- `pip install trulens-apps-langchain` adds LangChain support
- `pip install trulens-providers-openai` adds OpenAI evaluation
- `pip install trulens` aggregates common packages

**Sources**: [README.md:19-21]()

## Document Organization

This wiki is organized into the following sections:

- **[Core Architecture](#2)**: Detailed explanation of fundamental components (Feedback system, OTEL integration, Session management, Run lifecycle, Evaluator, Selectors)
- **[Package Structure](#3)**: Deep dive into package dependencies, versioning, and modular architecture
- **[Snowflake Integration](#4)**: Comprehensive coverage of Snowflake-specific features (event tables, server-side evaluation, Cortex)
- **[User Interfaces](#5)**: Python SDK API and Streamlit Dashboard
- **[Advanced Features](#6)**: Custom instrumentation, feedback customization, evaluation modes, virtual runs, cost tracking
- **[Development and Deployment](#7)**: Build system, testing, CI/CD, documentation, database migrations

**Sources**: README.md, all meta.yaml files

---

# Page: Core Architecture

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

# Page: Feedback and Metric Evaluation System

# Feedback and Metric Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb](docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb)
- [examples/experimental/custom_instructions_test.ipynb](examples/experimental/custom_instructions_test.ipynb)
- [src/core/trulens/core/feedback/feedback.py](src/core/trulens/core/feedback/feedback.py)
- [src/core/trulens/core/schema/feedback.py](src/core/trulens/core/schema/feedback.py)
- [src/core/trulens/core/utils/deprecation.py](src/core/trulens/core/utils/deprecation.py)
- [src/feedback/trulens/feedback/llm_provider.py](src/feedback/trulens/feedback/llm_provider.py)
- [src/feedback/trulens/feedback/prompts.py](src/feedback/trulens/feedback/prompts.py)
- [src/feedback/trulens/feedback/v2/feedback.py](src/feedback/trulens/feedback/v2/feedback.py)
- [tests/unit/static/golden/api.trulens.3.11.yaml](tests/unit/static/golden/api.trulens.3.11.yaml)
- [tests/unit/static/golden/api.trulens_eval.3.11.yaml](tests/unit/static/golden/api.trulens_eval.3.11.yaml)
- [tests/unit/test_feedback_criteria_and_additional_instructions.py](tests/unit/test_feedback_criteria_and_additional_instructions.py)

</details>



## Purpose and Scope

The Feedback and Metric Evaluation System provides the core evaluation mechanism for assessing LLM application quality in TruLens. It enables users to define, execute, and customize evaluation metrics that measure aspects of LLM outputs such as relevance, groundedness, coherence, and hallucination.

This document covers the `Metric`/`FeedbackDefinition` class hierarchy, how feedback functions are defined with selectors and provider implementations, prompt generation, score normalization, customization options, and how scores are stored in `FeedbackResult` objects. For information about how feedback results are persisted and retrieved, see [Session and Database Management](2.3). For details on how feedback functions extract data from application traces, see [Selector and Data Extraction](2.6). For background execution of feedback, see [Evaluator and Background Processing](2.5).

The `Feedback` class is deprecated in favor of `Metric`. Both terms appear in this document; `Feedback` is now a thin subclass of `Metric` emitting a `DeprecationWarning`.

## Core Architecture

The evaluation system consists of four primary layers:

**Diagram: Top-level component map (code entities)**

```mermaid
graph TB
    subgraph "Definition Layer"
        Metric["Metric\n(trulens.core.metric.metric)"]
        FeedbackDef["FeedbackDefinition\n(trulens.core.schema.feedback)"]
        Selectors["selectors: Dict[str, Lens]\n(trulens.core.utils.serial.Lens)"]
    end

    subgraph "Provider Layer"
        Provider["Provider\n(trulens.core.feedback.provider)"]
        LLMProvider["LLMProvider\n(trulens.feedback.llm_provider)"]
        OpenAI["OpenAI\n(trulens.providers.openai)"]
        Bedrock["Bedrock\n(trulens.providers.bedrock)"]
        Cortex["Cortex\n(trulens.providers.cortex)"]
        HuggingFace["HuggingfaceBase\n(trulens.providers.huggingface)"]
    end

    subgraph "Prompt Generation Layer"
        FeedbackV2["trulens.feedback.v2.feedback\n(prompt templates)"]
        CriteriaOutputSpaceMixin["CriteriaOutputSpaceMixin\n(generate_system_prompt)"]
        OutputSchemas["trulens.feedback.output_schemas\n(BaseFeedbackResponse, ChainOfThoughtResponse)"]
    end

    subgraph "Execution and Storage Layer"
        ScoreGeneration["generate_score()"]
        ScoreReasons["generate_score_and_reasons()"]
        ChatCompletion["_create_chat_completion()"]
        FeedbackResult["FeedbackResult\n(trulens.core.schema.feedback)"]
        FeedbackCall["FeedbackCall\n(trulens.core.schema.feedback)"]
    end

    Metric -->|"extends"| FeedbackDef
    Metric -->|"stores"| Selectors
    Metric -->|"imp / implementation"| Provider
    Provider -->|"extends"| LLMProvider
    LLMProvider -->|"extends"| OpenAI
    LLMProvider -->|"extends"| Bedrock
    LLMProvider -->|"extends"| Cortex
    LLMProvider -->|"extends"| HuggingFace

    LLMProvider --> ScoreGeneration
    LLMProvider --> ScoreReasons
    ScoreGeneration -->|"uses"| FeedbackV2
    ScoreReasons -->|"uses"| FeedbackV2
    FeedbackV2 --> CriteriaOutputSpaceMixin
    ScoreGeneration -->|"uses"| OutputSchemas
    ScoreReasons -->|"uses"| OutputSchemas

    ScoreGeneration --> ChatCompletion
    ScoreReasons --> ChatCompletion
    ChatCompletion -->|"result stored in"| FeedbackResult
    FeedbackResult -->|"individual invocations"| FeedbackCall
```

Sources: [src/core/trulens/core/feedback/feedback.py:19-22](), [src/core/trulens/core/schema/feedback.py:318-486](), [src/feedback/trulens/feedback/llm_provider.py:52-86](), [src/feedback/trulens/feedback/v2/feedback.py:19-86]()

### Component Responsibilities

| Component | Module | Purpose |
|-----------|--------|---------|
| `Metric` | `trulens.core.metric.metric` | User-facing API: links implementation + selectors |
| `FeedbackDefinition` | `trulens.core.schema.feedback` | Serializable base: stores selectors, aggregator, metadata |
| `Feedback` | `trulens.core.feedback.feedback` | Deprecated alias for `Metric` |
| `Provider` | `trulens.core.feedback.provider` | Base class for evaluation backends |
| `LLMProvider` | `trulens.feedback.llm_provider` | LLM-based evaluation with score generation |
| `CriteriaOutputSpaceMixin` | `trulens.feedback.v2.feedback` | Template-based system prompt construction |
| `FeedbackResult` | `trulens.core.schema.feedback` | Persisted result of a feedback function run |
| `FeedbackCall` | `trulens.core.schema.feedback` | Single invocation within a `FeedbackResult` |

Sources: [src/core/trulens/core/schema/feedback.py:138-260](), [src/feedback/trulens/feedback/llm_provider.py:52-86]()

## Metric and FeedbackDefinition Class Hierarchy

`Metric` (and its deprecated alias `Feedback`) extends `FeedbackDefinition`. The serializable fields live in `FeedbackDefinition`; the runtime callable fields live in `Metric`.

**Diagram: Metric/Feedback/FeedbackDefinition inheritance chain**

```mermaid
classDiagram
    class FeedbackDefinition {
        +feedback_definition_id: FeedbackDefinitionID
        +implementation: Optional[Function|Method]
        +aggregator: Optional[Function|Method]
        +selectors: Dict[str, Lens]
        +combinations: FeedbackCombinations
        +if_exists: Optional[Lens]
        +if_missing: FeedbackOnMissingParameters
        +criteria: Optional[str]
        +additional_instructions: Optional[str]
        +examples: Optional[List[Tuple]]
        +higher_is_better: Optional[bool]
        +min_score_val: Optional[int]
        +max_score_val: Optional[int]
    }
    class Metric {
        +imp: Optional[Callable]
        +agg: Optional[Callable]
        +temperature: Optional[float]
        +groundedness_configs: Optional[GroundednessConfigs]
        +enable_trace_compression: Optional[bool]
        +on(selector) Metric
        +on_input() Metric
        +on_output() Metric
        +on_input_output() Metric
        +on_context() Metric
        +aggregate(fn) Metric
        +run(record, app) FeedbackResult
        +run_and_log(record, app, session) FeedbackResult
        +evaluate_deferred(session) FeedbackResult
    }
    class Feedback {
        +__init__() DeprecationWarning
    }
    class SnowflakeFeedback {
        +run_location: FeedbackRunLocation.SNOWFLAKE
        +__init__() DeprecationWarning
    }
    class GroundednessConfigs {
        +use_sent_tokenize: bool
        +filter_trivial_statements: bool
    }

    FeedbackDefinition <|-- Metric
    Metric <|-- Feedback
    Feedback <|-- SnowflakeFeedback
    Metric --> GroundednessConfigs
```

Sources: [src/core/trulens/core/feedback/feedback.py:37-147](), [src/core/trulens/core/schema/feedback.py:318-486]()

### Key Fields

| Field | Defined In | Purpose |
|-------|-----------|---------|
| `implementation` / `imp` | `FeedbackDefinition` / `Metric` | The callable provider method to execute |
| `selectors` | `FeedbackDefinition` | Maps function parameter names to `Lens` paths into the trace |
| `aggregator` / `agg` | `FeedbackDefinition` / `Metric` | Aggregates multiple call results (e.g. `np.mean`) |
| `combinations` | `FeedbackDefinition` | `ZIP` or `PRODUCT` — how multi-valued selectors are combined |
| `if_exists` | `FeedbackDefinition` | Skip evaluation if selector path is absent in record |
| `if_missing` | `FeedbackDefinition` | `ERROR`, `WARN`, or `IGNORE` when a selector extracts nothing |
| `run_location` | `FeedbackDefinition` | `IN_APP` or `SNOWFLAKE` — where evaluation runs |

Sources: [src/core/trulens/core/schema/feedback.py:318-450]()

### Defining a Metric with Selectors

Selectors chain `.on()` calls to map provider method parameters to trace data. Each call returns `self` for chaining.

```
# Selecting input and output fields:
Metric(implementation=provider.relevance).on_input_output()

# Selecting a specific nested path:
Metric(implementation=provider.context_relevance).on_input().on(context_selector)

# Using collect() to aggregate multiple retrieved chunks:
Metric(implementation=provider.context_relevance).on_input().on(context).aggregate(np.mean)
```

Sources: [src/core/trulens/core/schema/feedback.py:318-450](), [src/feedback/trulens/feedback/llm_provider.py:546-622]()

## FeedbackMode, FeedbackRunLocation, and Result Storage

### Evaluation Timing and Location

`FeedbackMode` controls when feedback is computed relative to the application call. It is set on the `App` wrapper, not on individual `Metric` objects.

| `FeedbackMode` Value | Meaning |
|---|---|
| `NONE` | No evaluation, even if feedbacks are specified |
| `WITH_APP` | Run synchronously before the app returns a record |
| `WITH_APP_THREAD` | Run in a background thread after the app produces a record |
| `DEFERRED` | Queued for later execution by the background `Evaluator` thread |

`FeedbackRunLocation` controls where the evaluation process runs:

| `FeedbackRunLocation` Value | Meaning |
|---|---|
| `IN_APP` | Same process (or child process) as the application |
| `SNOWFLAKE` | Evaluated server-side on a Snowflake warehouse |

`SnowflakeFeedback` automatically sets `run_location = FeedbackRunLocation.SNOWFLAKE`.

Sources: [src/core/trulens/core/schema/feedback.py:35-70]()

### FeedbackResult and FeedbackCall

After a `Metric` is evaluated, the result is stored as a `FeedbackResult`. If the metric's selectors produce multiple argument sets (e.g., multiple retrieved chunks), a separate `FeedbackCall` is created per invocation.

**Diagram: FeedbackResult and FeedbackCall schema**

```mermaid
classDiagram
    class FeedbackResult {
        +feedback_result_id: FeedbackResultID
        +record_id: RecordID
        +feedback_definition_id: FeedbackDefinitionID
        +name: str
        +result: Optional[float]
        +status: FeedbackResultStatus
        +calls: List[FeedbackCall]
        +cost: Cost
        +error: Optional[str]
        +last_ts: datetime
    }
    class FeedbackCall {
        +args: Dict[str, JSON]
        +ret: float or List
        +meta: Dict[str, Any]
    }
    class FeedbackResultStatus {
        <<enumeration>>
        NONE
        RUNNING
        DONE
        FAILED
        SKIPPED
    }

    FeedbackResult "1" --> "many" FeedbackCall
    FeedbackResult --> FeedbackResultStatus
```

- `result` is the final aggregated score (0–1 range).
- `calls` contains one entry per invocation of the underlying provider method.
- `meta` inside `FeedbackCall` carries any additional data returned by the provider (e.g., chain-of-thought reasons).
- Results are persisted via `DBConnector.add_feedback()` and `DBConnector.add_feedback_definition()`.

Sources: [src/core/trulens/core/schema/feedback.py:138-262]()

### FeedbackCombinations

When selectors extract multiple values, `FeedbackCombinations` controls how argument sets are assembled:

| Mode | Behavior |
|------|---------|
| `ZIP` | Pair values positionally (like Python `zip`) |
| `PRODUCT` | All combinations (like `itertools.product`) |

Default is `PRODUCT`. Use `aggregate()` with `ZIP` to compare per-chunk context and question together.

Sources: [src/core/trulens/core/schema/feedback.py:265-316]()

## Provider Hierarchy

Providers implement the actual evaluation logic. The base `Provider` class defines the interface, while `LLMProvider` adds functionality for LLM-based evaluations.

```mermaid
classDiagram
    class Provider {
        +endpoint: Optional[Endpoint]
        +tru_class_info: Class
    }
    
    class LLMProvider {
        +model_engine: str
        +_create_chat_completion()
        +generate_score()
        +generate_score_and_reasons()
        +context_relevance()
        +relevance()
        +groundedness_measure_with_cot_reasons()
        +_is_reasoning_model()
        +_get_capabilities()
    }
    
    class OpenAI {
        +model_engine: str
        +_create_chat_completion()
        +moderation_*()
    }
    
    class Bedrock {
        +model_id: str
        +_create_chat_completion()
    }
    
    class Cortex {
        +snowpark_session: Session
        +_create_chat_completion()
    }
    
    class HuggingfaceBase {
        +groundedness_measure_with_nli()
        +toxic()
        +pii_detection()
    }
    
    Provider <|-- LLMProvider
    LLMProvider <|-- OpenAI
    LLMProvider <|-- Bedrock
    LLMProvider <|-- Cortex
    LLMProvider <|-- HuggingfaceBase
```

**Sources**: [src/core/trulens/core/feedback/provider.py:719-727](), [src/feedback/trulens/feedback/llm_provider.py:52-142]()

### Provider Capabilities Cache

Providers maintain a shared cache to track model capabilities (structured outputs, temperature support, reasoning effort):

```mermaid
graph LR
    LLMProvider["LLMProvider Instance"]
    Cache["_model_capabilities_cache<br/>(global dict)"]
    CacheEntry["CapabilityCacheEntry<br/>- structured_outputs: bool<br/>- temperature: bool<br/>- reasoning_effort: bool"]
    
    LLMProvider -->|"_capabilities_key()"| Cache
    Cache -->|model_engine key| CacheEntry
    LLMProvider -->|"_set_capabilities()"| Cache
    LLMProvider -->|"_get_capabilities()"| Cache
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:38-115]()

## Feedback Function Execution Flow

When a feedback function is invoked, it follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Metric as Metric/Feedback
    participant Provider as LLMProvider
    participant PromptGen as feedback.v2 Templates
    participant LLM as LLM API
    participant Normalizer as Score Normalization
    
    User->>Metric: feedback(question, context)
    Metric->>Provider: context_relevance(question, context)
    
    Provider->>Provider: _determine_output_space(min_score, max_score)
    Provider->>PromptGen: ContextRelevance.generate_system_prompt(criteria, additional_instructions)
    PromptGen-->>Provider: system_prompt
    
    Provider->>Provider: _is_reasoning_model()
    alt Reasoning Model
        Provider->>Provider: Add reasoning_effort="medium"
    else Non-Reasoning Model
        Provider->>Provider: Add temperature param
    end
    
    Provider->>LLM: _create_chat_completion(messages, response_format)
    LLM-->>Provider: response (JSON or text)
    
    Provider->>Provider: Parse response
    alt Structured JSON
        Provider->>Normalizer: Extract score from JSON
    else Text Response
        Provider->>Normalizer: re_configured_rating(response)
    end
    
    Normalizer-->>Provider: normalized_score (0.0-1.0)
    Provider-->>Metric: score, reasons
    Metric-->>User: FeedbackResult
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:166-268](), [src/feedback/trulens/feedback/llm_provider.py:546-622]()

### Reasoning Model Detection

TruLens automatically detects reasoning models (e.g., o1, o3, deepseek-r1) and adjusts parameters accordingly:

```mermaid
graph TD
    Start["_is_reasoning_model()"]
    Extract["Extract model name<br/>from model_engine"]
    CheckPrefix{"Starts with<br/>o1, o3, o4,<br/>gpt-5?"}
    CheckKeywords{"Contains<br/>'reasoning' or<br/>'thinking'?"}
    IsReasoning["Return True<br/>Add reasoning_effort<br/>Skip temperature"]
    NotReasoning["Return False<br/>Use temperature"]
    
    Start --> Extract
    Extract --> CheckPrefix
    CheckPrefix -->|Yes| IsReasoning
    CheckPrefix -->|No| CheckKeywords
    CheckKeywords -->|Yes| IsReasoning
    CheckKeywords -->|No| NotReasoning
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:130-141](), [src/feedback/trulens/feedback/llm_provider.py:36]()

## Prompt Generation System

Feedback functions use a template-based system for generating evaluation prompts. The `feedback.v2.feedback` module defines feedback classes with system prompts and criteria.

### Feedback Class Hierarchy

```mermaid
classDiagram
    class Feedback {
        +examples: List
        +help()
        +str_help()
    }
    
    class WithPrompt {
        +prompt: ClassVar[str]
    }
    
    class CriteriaOutputSpaceMixin {
        +system_prompt: ClassVar[str]
        +output_space_prompt: ClassVar[str]
        +system_prompt_template: ClassVar[str]
        +criteria_template: ClassVar[str]
        +generate_system_prompt()
        +validate_criteria_and_output_space()
    }
    
    class ContextRelevance {
        +output_space_prompt: LIKERT_0_3_PROMPT
        +criteria_template: str
        +system_prompt_template: str
        +default_cot_prompt: str
        +user_prompt: str
    }
    
    class PromptResponseRelevance {
        +output_space_prompt: LIKERT_0_3_PROMPT
        +criteria_template: str
        +system_prompt_template: str
        +user_prompt: str
    }
    
    class Groundedness {
        +output_space_prompt: LIKERT_0_3_PROMPT
        +criteria_template: str
        +system_prompt_template: str
        +user_prompt: str
        +sentences_splitter_prompt: str
    }
    
    Feedback <|-- WithPrompt
    Feedback <|-- CriteriaOutputSpaceMixin
    CriteriaOutputSpaceMixin <|-- ContextRelevance
    CriteriaOutputSpaceMixin <|-- PromptResponseRelevance
    CriteriaOutputSpaceMixin <|-- Groundedness
```

**Sources**: [src/feedback/trulens/feedback/v2/feedback.py:20-86](), [src/feedback/trulens/feedback/v2/feedback.py:289-358](), [src/feedback/trulens/feedback/v2/feedback.py:476-543]()

### Prompt Template Resolution

The `generate_system_prompt()` method constructs evaluation prompts dynamically:

```mermaid
graph TD
    Start["generate_system_prompt(criteria, additional_instructions, output_space)"]
    CheckDefaults{"All params<br/>None?"}
    UseDefault["Return cls.system_prompt<br/>(default prompt)"]
    ResolveCriteria{"criteria<br/>provided?"}
    UseCustom["final_criteria = criteria"]
    UseTemplate["final_criteria = cls.criteria_template.format()"]
    
    ResolveInstructions{"additional_instructions<br/>provided?"}
    AddInstructions["Prepend 'Additional Instructions:'"]
    NoInstructions["additional_instructions = ''"]
    
    ResolveOutputSpace{"output_space<br/>provided?"}
    UseCustomSpace["Validate and get output_space_prompt"]
    UseDefaultSpace["output_space_prompt = cls.output_space_prompt"]
    
    Format["Format system_prompt_template with:<br/>- output_space_prompt<br/>- criteria<br/>- additional_instructions"]
    AddExamples{"examples<br/>provided?"}
    FormatExamples["Append formatted few-shot examples"]
    Return["Return final prompt"]
    
    Start --> CheckDefaults
    CheckDefaults -->|Yes| UseDefault
    CheckDefaults -->|No| ResolveCriteria
    
    ResolveCriteria -->|Yes| UseCustom
    ResolveCriteria -->|No| UseTemplate
    
    UseCustom --> ResolveInstructions
    UseTemplate --> ResolveInstructions
    
    ResolveInstructions -->|Yes| AddInstructions
    ResolveInstructions -->|No| NoInstructions
    
    AddInstructions --> ResolveOutputSpace
    NoInstructions --> ResolveOutputSpace
    
    ResolveOutputSpace -->|Yes| UseCustomSpace
    ResolveOutputSpace -->|No| UseDefaultSpace
    
    UseCustomSpace --> Format
    UseDefaultSpace --> Format
    
    Format --> AddExamples
    AddExamples -->|Yes| FormatExamples
    AddExamples -->|No| Return
    FormatExamples --> Return
```

**Sources**: [src/feedback/trulens/feedback/v2/feedback.py:305-357]()

### Example: Context Relevance Prompt Construction

```python
# Default prompt (no customization)
ContextRelevance.system_prompt
# Uses pre-formatted template with default criteria

# Custom criteria only
ContextRelevance.generate_system_prompt(
    min_score=0,
    max_score=3,
    criteria="Custom relevance criteria here"
)

# Custom criteria + additional instructions
ContextRelevance.generate_system_prompt(
    min_score=0,
    max_score=3,
    criteria="Custom criteria",
    additional_instructions="Ignore marketing language"
)

# Custom output space
ContextRelevance.generate_system_prompt(
    min_score=0,
    max_score=1,
    output_space="BINARY"
)
```

**Sources**: [src/feedback/trulens/feedback/v2/feedback.py:476-543](), [src/feedback/trulens/feedback/llm_provider.py:598-609]()

## Score Generation and Normalization

### Two Generation Methods

`LLMProvider` provides two score generation methods:

```mermaid
graph TB
    subgraph "generate_score()"
        GS_Start["generate_score()"]
        GS_Format["Format messages<br/>with system_prompt"]
        GS_TryStructured["Try structured output<br/>BaseFeedbackResponse"]
        GS_Call["_create_chat_completion()"]
        GS_Parse["Parse response"]
        GS_JSON{"JSON with<br/>score key?"}
        GS_Structured{"Structured<br/>response?"}
        GS_Text{"Text<br/>response?"}
        GS_Extract["Extract score"]
        GS_Regex["re_configured_rating()"]
        GS_Normalize["Normalize to 0-1:<br/>(score - min) / (max - min)"]
        GS_Return["Return float"]
        
        GS_Start --> GS_Format
        GS_Format --> GS_TryStructured
        GS_TryStructured --> GS_Call
        GS_Call --> GS_Parse
        GS_Parse --> GS_JSON
        GS_JSON -->|Yes| GS_Extract
        GS_JSON -->|No| GS_Structured
        GS_Structured -->|Yes| GS_Extract
        GS_Structured -->|No| GS_Text
        GS_Text -->|Yes| GS_Regex
        GS_Extract --> GS_Normalize
        GS_Regex --> GS_Normalize
        GS_Normalize --> GS_Return
    end
    
    subgraph "generate_score_and_reasons()"
        GSR_Start["generate_score_and_reasons()"]
        GSR_Format["Format messages"]
        GSR_TryStructured["Try structured output<br/>ChainOfThoughtResponse"]
        GSR_Call["_create_chat_completion()"]
        GSR_Parse["Parse response"]
        GSR_JSON{"JSON with<br/>criteria/evidence?"}
        GSR_Structured{"Structured<br/>response?"}
        GSR_Text{"Text<br/>response?"}
        GSR_ExtractAll["Extract score,<br/>criteria,<br/>supporting_evidence"]
        GSR_Reformat["Try LLM reformat<br/>to JSON"]
        GSR_TextParse["Parse text:<br/>'Criteria:', 'Supporting Evidence:'"]
        GSR_Normalize["Normalize score"]
        GSR_Return["Return (float, dict)"]
        
        GSR_Start --> GSR_Format
        GSR_Format --> GSR_TryStructured
        GSR_TryStructured --> GSR_Call
        GSR_Call --> GSR_Parse
        GSR_Parse --> GSR_JSON
        GSR_JSON -->|Yes| GSR_ExtractAll
        GSR_JSON -->|No| GSR_Structured
        GSR_Structured -->|Yes| GSR_ExtractAll
        GSR_Structured -->|No| GSR_Text
        GSR_Text -->|Yes| GSR_Reformat
        GSR_Reformat -->|Fails| GSR_TextParse
        GSR_Reformat -->|Success| GSR_ExtractAll
        GSR_ExtractAll --> GSR_Normalize
        GSR_TextParse --> GSR_Normalize
        GSR_Normalize --> GSR_Return
    end
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:166-268](), [src/feedback/trulens/feedback/llm_provider.py:269-524]()

### Output Schemas for Structured Responses

TruLens attempts structured outputs first (when supported):

```mermaid
classDiagram
    class BaseFeedbackResponse {
        +score: int
    }
    
    class ChainOfThoughtResponse {
        +score: int
        +criteria: str
        +supporting_evidence: str
    }
```

**Sources**: [src/feedback/trulens/feedback/output_schemas.py]() (referenced in [src/feedback/trulens/feedback/llm_provider.py:198-199]())

### Normalization Formula

All feedback scores are normalized to a 0-1 scale:

```
normalized_score = (raw_score - min_score_val) / (max_score_val - min_score_val)
```

**Example**:
- Raw score: 2
- Min: 0, Max: 3
- Normalized: (2 - 0) / (3 - 0) = 0.667

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:228-234](), [src/feedback/trulens/feedback/llm_provider.py:523]()

## Customization Options

### Criteria Customization

Custom criteria completely override the default evaluation criteria:

```mermaid
graph LR
    User["User provides<br/>criteria parameter"]
    Feedback["Feedback(criteria='...')"]
    Provider["provider.relevance(criteria='...')"]
    Template["generate_system_prompt()"]
    FinalPrompt["System prompt uses<br/>custom criteria"]
    
    User --> Feedback
    User --> Provider
    Feedback --> Template
    Provider --> Template
    Template --> FinalPrompt
```

**Example Use Case**: Tailoring relevance evaluation to a specific domain.

```python
custom_criteria = """
A relevant response must:
- Directly answer the user's query
- Use domain-specific terminology
- Provide actionable information
"""

feedback = Metric(
    implementation=provider.relevance,
    criteria=custom_criteria
)
```

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:216-232](), [src/feedback/trulens/feedback/llm_provider.py:580-596]()

### Additional Instructions Customization

Additional instructions augment default criteria without replacing them:

```mermaid
graph LR
    DefaultCriteria["Default Criteria<br/>(from template)"]
    UserInstructions["User provides<br/>additional_instructions"]
    Combine["Append to criteria:<br/>'Additional Instructions:<br/>...'"]
    FinalPrompt["System prompt<br/>with both"]
    
    DefaultCriteria --> Combine
    UserInstructions --> Combine
    Combine --> FinalPrompt
```

**Example Use Case**: Adding context-specific guidance without rewriting all criteria.

```python
additional_instructions = """
The system being evaluated is a financial advisor chatbot.
Consider regulatory compliance in your assessment.
"""

feedback = Metric(
    implementation=provider.relevance,
    additional_instructions=additional_instructions
)
```

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:263-278](), [src/feedback/trulens/feedback/llm_provider.py:591-596](), [src/feedback/trulens/feedback/v2/feedback.py:329-334]()

### Deprecated Parameter: custom_instructions

The `custom_instructions` parameter has been renamed to `additional_instructions`:

```python
# Deprecated (emits warning)
feedback = Metric(
    implementation=provider.relevance,
    custom_instructions="..."  # DeprecationWarning
)

# Correct
feedback = Metric(
    implementation=provider.relevance,
    additional_instructions="..."  # No warning
)
```

**Sources**: [src/core/trulens/core/utils/deprecation.py:118-162](), [tests/unit/test_feedback_criteria_and_additional_instructions.py:220-252]()

### Output Space Customization

TruLens supports three output spaces (score ranges presented to the LLM judge):

| Output Space | Min | Max | Prompt Description | Use Case |
|--------------|-----|-----|-------------------|----------|
| `BINARY` | 0 | 1 | "0 or 1, where 0 is lowest..." | High precision, binary decisions |
| `LIKERT_0_3` | 0 | 3 | "0 to 3, where 0 is lowest..." | Default, balanced accuracy/granularity |
| `LIKERT_0_10` | 0 | 10 | "0 to 10, where 0 is lowest..." | Legacy, more granular but less accurate |

```python
# Binary scoring (highest accuracy)
feedback = Metric(
    implementation=provider.relevance,
    min_score_val=0,
    max_score_val=1
)

# Likert 0-10 (legacy)
feedback = Metric(
    implementation=provider.relevance,
    min_score_val=0,
    max_score_val=10
)
```

**Sources**: [src/feedback/trulens/feedback/v2/feedback.py:178-186](), [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:88-125](), [src/feedback/trulens/feedback/llm_provider.py:526-544]()

### Temperature Customization

Temperature controls LLM randomness during evaluation (default: 0.0):

```python
# Deterministic evaluation
feedback = Metric(
    implementation=provider.relevance,
    temperature=0.0
)

# Higher temperature for ensemble evaluation
feedback = Metric(
    implementation=provider.relevance,
    temperature=0.9
)
```

**Note**: Temperature is not passed to reasoning models (o1, o3, etc.) as they do not support it.

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:132-149](), [src/feedback/trulens/feedback/llm_provider.py:202-208]()

### Few-Shot Examples

Few-shot examples guide the LLM judge's scoring behavior for RAG triad metrics:

```python
examples_list = [
    (
        {
            "query": "What is the capital of France?",
            "response": "Paris is the capital of France."
        },
        3  # Score
    ),
    (
        {
            "query": "What is the capital of France?",
            "response": "France is a country in Europe."
        },
        1  # Score
    )
]

feedback = Metric(
    implementation=provider.relevance,
    examples=examples_list
)
```

**Format**: List of tuples `(Dict[str, str], int)` where dict contains argument names and score is the expected value.

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:294-324](), [src/feedback/trulens/feedback/v2/feedback.py:189-230]()

### Groundedness Configurations

Groundedness evaluation has specialized configuration:

```mermaid
classDiagram
    class GroundednessConfigs {
        +use_sent_tokenize: bool
        +filter_trivial_statements: bool
    }
```

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `use_sent_tokenize` | `True` | Use NLTK sentence tokenizer to split statements |
| `filter_trivial_statements` | `True` | Remove stylistic/trivial sentences before evaluation |

```python
from trulens.core.feedback.feedback import GroundednessConfigs

groundedness_configs = GroundednessConfigs(
    use_sent_tokenize=False,  # Use LLM to split sentences
    filter_trivial_statements=False  # Keep all statements
)

feedback = Metric(
    implementation=provider.groundedness_measure_with_cot_reasons,
    groundedness_configs=groundedness_configs
)
```

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:166-200](), [src/core/trulens/core/feedback/feedback.py:19]()

## Provider Implementations

### LLM-Based Providers

```mermaid
graph TB
    LLMProvider["LLMProvider<br/>(base class)"]
    
    OpenAIProvider["OpenAI<br/>trulens.providers.openai.OpenAI"]
    AzureOpenAI["AzureOpenAI<br/>trulens.providers.openai.AzureOpenAI"]
    BedrockProvider["Bedrock<br/>trulens.providers.bedrock.Bedrock"]
    CortexProvider["Cortex<br/>trulens.providers.cortex.Cortex"]
    LiteLLMProvider["LiteLLM<br/>trulens.providers.litellm.LiteLLM"]
    
    LLMProvider --> OpenAIProvider
    OpenAIProvider --> AzureOpenAI
    LLMProvider --> BedrockProvider
    LLMProvider --> CortexProvider
    LLMProvider --> LiteLLMProvider
    
    OpenAIProvider -.->|"moderation_*() methods"| ModerationAPI["OpenAI Moderation API"]
    CortexProvider -.->|"Requires snowpark_session"| SnowflakeSession["Snowflake Session"]
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:52-68]()

### HuggingFace-Based Providers

HuggingFace providers use specialized models (not general LLMs):

```python
from trulens.providers.huggingface import Huggingface, HuggingfaceLocal

# Remote HuggingFace API
hf_provider = Huggingface()
hf_provider.groundedness_measure_with_nli(source, statement)
hf_provider.toxic(text)
hf_provider.pii_detection(text)

# Local HuggingFace models
hf_local = HuggingfaceLocal()
hf_local.language_match(text1, text2)
```

**Sources**: [tests/unit/static/golden/api.trulens_eval.3.11.yaml:510-559]()

### Custom Provider Implementation

To implement a custom feedback function:

```python
from trulens.core import Provider, Metric

class CustomProvider(Provider):
    def custom_metric(self, text: str) -> float:
        """
        Custom evaluation logic.
        
        Args:
            text: Text to evaluate
            
        Returns:
            float: Score between 0.0 and 1.0
        """
        # Your evaluation logic here
        score = len(text) / 100.0  # Example
        return min(max(score, 0.0), 1.0)  # Clamp to 0-1

# Use custom metric
provider = CustomProvider()
feedback = Metric(
    implementation=provider.custom_metric,
    name="Custom Length Metric"
)
```

**Sources**: [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:430-479]()

## Migration from Feedback to Metric

The `Feedback` class is deprecated and replaced with `Metric`. `Feedback` is a subclass of `Metric` that emits a `DeprecationWarning` on construction.

**Diagram: Deprecation chain**

```mermaid
graph LR
    FeedbackClass["Feedback\n(trulens.core.feedback.feedback)\nDeprecationWarning on init"]
    MetricClass["Metric\n(trulens.core.metric.metric)\nCurrent recommended class"]
    FeedbackDefinitionClass["FeedbackDefinition\n(trulens.core.schema.feedback)\nSerializer base, unchanged"]

    FeedbackClass -->|"extends"| MetricClass
    MetricClass -->|"extends"| FeedbackDefinitionClass
```

### Migration Example

```
# Old way (deprecated, emits DeprecationWarning):
from trulens.core import Feedback
feedback = Feedback(provider.relevance).on_input_output()

# New way (recommended):
from trulens.core import Metric
metric = Metric(implementation=provider.relevance).on_input_output()
```

Parameter changes:
- The positional `imp` parameter is preserved for backward compatibility but `implementation` is preferred.
- All selector methods (`.on_input()`, `.on_output()`, `.on_context()`, `.aggregate()`) remain identical.

Sources: [src/core/trulens/core/feedback/feedback.py:37-108]()

### SnowflakeFeedback Deprecation

`SnowflakeFeedback` (in [src/core/trulens/core/feedback/feedback.py:111-143]()) is also deprecated. It requires a `Cortex` provider implementation and sets `run_location = FeedbackRunLocation.SNOWFLAKE`. The recommended replacement is Snowflake AI Observability server-side evaluation (see [Snowflake Integration](4)).

Sources: [src/core/trulens/core/feedback/feedback.py:111-143]()

---

## Summary

The Feedback Function System provides:

1. **Provider Abstraction**: Unified interface across OpenAI, Bedrock, Cortex, HuggingFace, and custom providers
2. **Template-Based Prompts**: Dynamic prompt generation with customizable criteria and instructions
3. **Flexible Scoring**: Multiple output spaces (binary, likert 0-3, likert 0-10) with automatic normalization
4. **Reasoning Model Support**: Automatic detection and parameter adjustment for reasoning models
5. **Customization Options**: Criteria, additional instructions, examples, temperature, and groundedness configs
6. **Structured Outputs**: Attempts structured JSON responses before falling back to text parsing
7. **Chain-of-Thought**: Optional reasoning explanations via `*_with_cot_reasons()` methods

All feedback functions normalize scores to 0-1 range for consistency, with the raw score and reasoning preserved in metadata for transparency.

**Sources**: [src/feedback/trulens/feedback/llm_provider.py](), [src/feedback/trulens/feedback/v2/feedback.py](), [src/core/trulens/core/schema/feedback.py]()

---

# Page: Application Instrumentation and OTEL Integration

# Application Instrumentation and OTEL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



## Purpose and Scope

This page describes how TruLens instruments LLM applications to produce traceable execution records. It covers the `instrument` decorator, the legacy `Instrument` class, the `WithInstrumentCallbacks` interface, how OpenTelemetry (OTel) spans are created and populated, and how `TruChain`, `TruLlama`, and `TruGraph` extend the base `App` class.

For feedback computation that consumes spans, see [Feedback and Metric Evaluation System](#2.1). For session setup and database persistence, see [Session and Database Management](#2.3). For the end-user API for custom instrumentation, see [Custom Instrumentation with @instrument](#6.1). For LangGraph-specific instrumentation details, see [LangGraph and Multi-Agent Systems](#6.5).

---

## Instrumentation Modes

TruLens operates in one of two mutually exclusive instrumentation modes per session:

| Mode | Activation | Span Format | Record Type |
|------|-----------|-------------|-------------|
| **OTEL** | `TRULENS_OTEL_TRACING=1` env var or `Feature.OTEL_TRACING` flag | OpenTelemetry `Span` objects | `SpanAttributes.SpanType.*` |
| **Legacy** | Default | `RecordAppCall` objects in `_RecordingContext` | `record_schema.Record` |

The active mode is checked at runtime via `is_otel_tracing_enabled()` from `trulens.core.otel.utils`. All current development targets OTEL mode; the legacy mode exists for backwards compatibility.

Sources: `src/core/trulens/core/app.py`, `src/core/trulens/core/instruments.py`

---

## OTEL Instrumentation Architecture

**OTEL Instrumentation System — Key Components**

```mermaid
flowchart TD
    subgraph "User / Framework Code"
        AppInstance["app instance\n(LangChain, LlamaIndex, custom, ...)"]
        MainMethod["main_method()"]
    end

    subgraph "trulens.core.app"
        AppClass["App\n_wrap_main_function()"]
        InstrumentField["App.instrument\n(LangChainInstrument\nor LlamaInstrument)"]
    end

    subgraph "trulens.core.otel.instrument"
        InstrumentDeco["instrument class\n(decorator / wrapper factory)"]
        InstrumentMethodFn["instrument_method(cls, method_name)"]
        InstrumentCostFn["instrument_cost_computer(cls, method_name)"]
        OtelRecCtx["OtelRecordingContext\n__enter__ / __exit__"]
        FinalizeSpan["_finalize_span()"]
    end

    subgraph "trulens.experimental.otel_tracing.core"
        SpanProcessor["TrulensOtelSpanProcessor\n(BatchSpanProcessor)"]
        SetGeneral["set_general_span_attributes()"]
        SetRecordRoot["set_record_root_span_attributes()"]
        SetFuncCall["set_function_call_attributes()"]
        TruSession_["_TruSession._set_up_otel_exporter()"]
    end

    subgraph "OTel SDK"
        TracerProvider["TracerProvider"]
        Span["Span"]
    end

    subgraph "Export"
        OtelExporter["TruLensOtelSpanExporter"]
        SnowExporter["TruLensSnowflakeSpanExporter"]
        DB[("DB / Snowflake Event Table")]
    end

    AppClass -->|"wraps"| MainMethod
    AppClass --> InstrumentField
    InstrumentField -->|"class-level wrapping via"| InstrumentMethodFn
    InstrumentMethodFn --> InstrumentDeco
    AppClass -->|"_wrap_main_function uses"| InstrumentDeco
    OtelRecCtx -->|"sets OTel baggage"| Span
    MainMethod -->|"enters recording; creates"| Span
    Span -->|"on_start"| SpanProcessor
    SpanProcessor --> SetGeneral
    FinalizeSpan --> SetRecordRoot
    FinalizeSpan --> SetFuncCall
    TruSession_ --> SpanProcessor
    SpanProcessor -->|"batch export"| OtelExporter
    SpanProcessor -->|"or"| SnowExporter
    OtelExporter --> DB
    SnowExporter --> DB
    InstrumentCostFn -->|"adds cost attrs to current span"| Span
```

Sources: `src/core/trulens/core/app.py`, `src/core/trulens/core/otel/instrument.py`, `src/core/trulens/experimental/otel_tracing/core/session.py`, `src/core/trulens/experimental/otel_tracing/core/span.py`

---

## The `instrument` Decorator

`instrument` (`src/core/trulens/core/otel/instrument.py`) is the primary mechanism for marking functions to emit OTel spans. It works as a Python class-based decorator and handles sync functions, async functions, sync generators, and async generators.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `Optional[str]` | `None` | Custom span name. If not set, uses `module.qualname` |
| `span_type` | `SpanAttributes.SpanType` | `UNKNOWN` | Span type tag |
| `attributes` | `dict` or `Callable` | `{}` | Static or dynamic span attributes |

The `attributes` parameter accepts:
- A `dict[str, str]` mapping attribute keys to argument name strings, resolved from the function's bound arguments at call time
- A `callable(ret, exception, *args, **kwargs) -> dict` for dynamic attribute computation

[src/core/trulens/core/otel/instrument.py:198-239]()

### Activation Guard

Every instrumented wrapper checks two conditions before creating a span:

1. `instrument.enabled` (class-level bool) — allows globally disabling all instrumentation for testing
2. `get_baggage("__trulens_recording__") is not None` — ensures tracing is only active inside a recording context

If either check fails, the original function is called unmodified with zero overhead.

[src/core/trulens/core/otel/instrument.py:267-283]()

### Wrapper Flags

Each wrapped callable gets markers set in its `__dict__`:

| Constant (from `trulens.otel.semconv.constants`) | Meaning |
|--------------------------------------------------|---------|
| `TRULENS_INSTRUMENT_WRAPPER_FLAG` | Any TruLens `instrument` wrapper |
| `TRULENS_RECORD_ROOT_INSTRUMENT_WRAPPER_FLAG` | Wrapper for a record root entry point |
| `TRULENS_APP_SPECIFIC_INSTRUMENT_WRAPPER_FLAG` | Wrapper applied by `App._wrap_main_function` |

`App._has_instrumentation` and `App._has_record_root_instrumentation` walk the `__wrapped__` chain to detect these flags, preventing double-wrapping.

[src/core/trulens/core/app.py:646-662]()

### Span Lifecycle per Call

**`instrument` Decorator — Span Lifecycle**

```mermaid
sequenceDiagram
    participant "Caller"
    participant "instrument wrapper" as W
    participant "create_function_call_context_manager" as CM
    participant "OTel SDK" as OTel
    participant "TrulensOtelSpanProcessor" as Proc
    participant "_finalize_span()" as FS

    "Caller"->>"instrument wrapper" as W: "func(*args, **kwargs)"
    W->>W: "check __trulens_recording__ baggage"
    W->>"create_function_call_context_manager" as CM: "enter(create_new_span, func_name)"
    CM->>"OTel SDK" as OTel: "tracer.start_span(name)"
    "OTel SDK" as OTel->>"TrulensOtelSpanProcessor" as Proc: "on_start(span, parent_context)"
    "TrulensOtelSpanProcessor" as Proc->>"TrulensOtelSpanProcessor" as Proc: "set_general_span_attributes(UNKNOWN)\ncopy baggage -> attributes"
    "create_function_call_context_manager" as CM-->>"instrument wrapper" as W: "yield span"
    W->>W: "run original func(*args, **kwargs)"
    Note over W: "Inner @instrument calls\ncreate child spans recursively"
    W->>"_finalize_span()" as FS: "(span, span_type, ret, exception, ...)"
    "_finalize_span()" as FS->>"_finalize_span()" as FS: "_set_span_attributes()"
    "_finalize_span()" as FS->>"OTel SDK" as OTel: "span.set_attribute(SPAN_TYPE, ...)\nspan.set_attribute(CALL.RETURN, ...)\nspan.set_attribute(CALL.KWARGS.*, ...)"
    W->>"OTel SDK" as OTel: "span.__exit__()"
    "OTel SDK" as OTel->>"OTel SDK" as OTel: "BatchSpanProcessor.on_end()"
    W-->>"Caller": "return result"
```

Sources: `src/core/trulens/core/otel/instrument.py:267-404`

### Helper Functions

| Function | Purpose |
|----------|---------|
| `instrument_method(cls, method_name, span_type, attributes)` | Applies `instrument` to a class method via `setattr`; used by `LangChainInstrument`, `LlamaInstrument`, etc. |
| `instrument_cost_computer(cls, method_name, attributes)` | Wraps a method with `create_new_span=False` so it adds cost attributes to the **current** span without creating a child span |

[src/core/trulens/core/otel/instrument.py:439-464]()

---

## Span Attribute Population

Attributes are written to a span at two distinct points.

### At Span Start — `TrulensOtelSpanProcessor.on_start`

Every new span immediately receives context from the **parent OTel context's baggage**:

| Span Attribute | Baggage / Constant Source |
|----------------|--------------------------|
| `ai.observability.span_type` | Set to `UNKNOWN` |
| `ai.observability.app_name` | `ResourceAttributes.APP_NAME` baggage |
| `ai.observability.app_version` | `ResourceAttributes.APP_VERSION` baggage |
| `ai.observability.app_id` | `ResourceAttributes.APP_ID` baggage |
| `ai.observability.record_id` | `SpanAttributes.RECORD_ID` baggage |
| `ai.observability.run.name` | `SpanAttributes.RUN_NAME` baggage |
| `ai.observability.input_id` | `SpanAttributes.INPUT_ID` baggage |

[src/core/trulens/experimental/otel_tracing/core/session.py:46-54]()
[src/core/trulens/experimental/otel_tracing/core/span.py:138-175]()

### At Span Finalization — `_finalize_span` / `_set_span_attributes`

Called after the wrapped function returns or raises. Overwrites or extends the attributes set at start:

| Span Attribute | Source |
|----------------|--------|
| `ai.observability.span_type` | `span_type` parameter (may be overridden by existing non-UNKNOWN value on the span) |
| `ai.observability.call.function` | Fully qualified function name |
| `ai.observability.call.return` | JSON-serialized return value |
| `ai.observability.call.error` | Exception `str()` if raised |
| `ai.observability.call.kwargs.*` | Each bound argument as a separate attribute |
| `ai.observability.record_root.input` | `tru_app.main_input(...)` — only for `RECORD_ROOT` spans |
| `ai.observability.record_root.output` | `tru_app.main_output(...)` — only for `RECORD_ROOT` spans |
| `ai.observability.record_root.ground_truth_output` | From baggage — only for `RECORD_ROOT` spans |
| User-defined keys | Resolved from `attributes` parameter |

[src/core/trulens/core/otel/instrument.py:97-195]()
[src/core/trulens/experimental/otel_tracing/core/span.py:178-293]()

---

## Span Type Taxonomy

All spans carry an `ai.observability.span_type` attribute. Values come from the `SpanAttributes.SpanType` string enum in `src/otel/semconv/trulens/otel/semconv/trace.py`:

**`SpanAttributes.SpanType` Values and Their Producers**

```mermaid
graph TD
    subgraph "SpanAttributes.SpanType"
        UNKNOWN["UNKNOWN\nAll instrumented calls by default"]
        RECORD_ROOT["RECORD_ROOT\nOutermost call per app invocation"]
        EVAL_ROOT["EVAL_ROOT\nFeedback evaluation root span"]
        EVAL["EVAL\nFeedback sub-step span"]
        RETRIEVAL["RETRIEVAL\nVector store retrieval"]
        GENERATION["GENERATION\nLLM generate call"]
        GRAPH_TASK["GRAPH_TASK\nLangGraph @task function"]
        GRAPH_NODE["GRAPH_NODE\nLangGraph node execution"]
        AGENT["AGENT\nAgent execution"]
        TOOL["TOOL\nTool or function call"]
        RERANKER["RERANKER\nReranking operation"]
        MCP["MCP\nModel Context Protocol call"]
        WORKFLOW_STEP["WORKFLOW_STEP\nWorkflow step"]
    end
```

| Span Type | Who Sets It | Key Additional Attributes |
|-----------|------------|--------------------------|
| `UNKNOWN` | Default (`TrulensOtelSpanProcessor.on_start`) | Call kwargs, return, function name |
| `RECORD_ROOT` | Outermost instrumented call | `record_root.input`, `record_root.output`, `record_root.ground_truth_output` |
| `EVAL_ROOT` | `OtelFeedbackComputationRecordingContext` | `eval_root.metric_name`, `eval_root.score`, `eval_root.explanation` |
| `EVAL` | Feedback sub-step | `eval.criteria`, `eval.score`, `eval.explanation` |
| `RETRIEVAL` | `LangChainInstrument` / `LlamaInstrument` | `retrieval.query_text`, `retrieval.retrieved_contexts` |
| `GENERATION` | LLM call instrumentation | Cost attributes |
| `GRAPH_TASK` | `TruGraph` / `LangGraphInstrument` | `graph_task.task_name`, `graph_task.input_state`, `graph_task.output_state` |
| `GRAPH_NODE` | `TruGraph` | `graph_node.node_name`, `graph_node.input_state` |

Sources: `src/otel/semconv/trulens/otel/semconv/trace.py:60-418`

---

## Recording Context and Baggage Propagation

### `OtelBaseRecordingContext` and `OtelRecordingContext`

`OtelBaseRecordingContext` (`src/core/trulens/core/otel/instrument.py`) manages OTel baggage lifecycle:
- `attach_to_context(key, value)` — calls `context_api.attach(set_baggage(key, value))` and stores the token
- `__exit__` — detaches all tokens in reverse order, cleaning up baggage

`OtelRecordingContext` extends the base class for live app invocations. On `__enter__`, it attaches:

| Baggage Key | Value | Purpose |
|-------------|-------|---------|
| `__trulens_recording__` | `Recording(None)` | Activates `instrument` wrappers |
| `__trulens_app__` | `App` instance | Used by `set_record_root_span_attributes` to call `main_input`/`main_output` |
| `__trulens_input_selector__` | Custom callable or `None` | Optional override for input extraction |
| `ai.observability.app_name` | `str` | Propagated to all child spans |
| `ai.observability.app_version` | `str` | Propagated to all child spans |
| `ai.observability.app_id` | `str` | Propagated to all child spans |
| `ai.observability.record_id` | UUID `str` | Propagated to all child spans |
| `ai.observability.run.name` | `str` | Propagated to all child spans |
| `ai.observability.input_id` | `str` | Propagated to all child spans |
| `ai.observability.record_root.ground_truth_output` | `str` or `None` | Set on `RECORD_ROOT` spans |

[src/core/trulens/core/otel/instrument.py:467-644]()

---

## The `App` Base Class

`App` (`src/core/trulens/core/app.py`) is the abstract base for all TruLens app wrappers.

**`App` Class Hierarchy and Key Fields**

```mermaid
classDiagram
    class "AppDefinition" {
        +app_name str
        +app_version str
        +app_id str
        +feedback_mode FeedbackMode
        +main_method_name str
    }
    class "WithInstrumentCallbacks" {
        +on_method_instrumented()
        +on_new_record()
        +on_add_record()
        +get_method_path()
        +get_methods_for_func()
    }
    class "App" {
        +app Any
        +feedbacks List_Metric
        +session TruSession
        +instrument Optional_Instrument
        +recording_contexts ContextVar
        +instrumented_methods Dict
        +_evaluator Evaluator
        +_wrap_main_function()
        +_has_instrumentation()
        +_has_record_root_instrumentation()
        +instrumented_invoke_main_method()
        +compute_feedbacks()
        +start_evaluator()
        +stop_evaluator()
    }
    class "TruChain" {
        +instrument LangChainInstrument
        +main_input()
        +main_output()
        +select_context()
    }
    class "TruLlama" {
        +instrument LlamaInstrument
        +main_input()
        +main_output()
        +select_context()
    }
    class "TruGraph" {
        +instrument LangGraphInstrument
    }
    class "TruApp" {
        +main_method Callable
    }
    class "TruBasicApp" {
        +text_to_text Callable
    }
    class "TruVirtual" {
    }

    "AppDefinition" <|-- "App"
    "WithInstrumentCallbacks" <|-- "App"
    "App" <|-- "TruChain"
    "App" <|-- "TruLlama"
    "App" <|-- "TruGraph"
    "App" <|-- "TruApp"
    "App" <|-- "TruBasicApp"
    "App" <|-- "TruVirtual"
```

Sources: `src/core/trulens/core/app.py:360-384`

### `App.__init__` OTEL Path

When `is_otel_tracing_enabled()` is true, `App.__init__` additionally:

1. Validates `main_method` is bound to the `app` instance
2. Enforces `feedback_mode == FeedbackMode.WITH_APP_THREAD` (the only supported mode with OTEL)
3. Calls `_wrap_main_function(app, main_method.__name__)`
4. Starts the `Evaluator` background thread (unless `start_evaluator=False`)

[src/core/trulens/core/app.py:496-617]()

### `_wrap_main_function`

[src/core/trulens/core/app.py:664-685]()

Wraps the specified method on the app instance with `instrument(is_app_specific_instrumentation=True)`. Because Pydantic may block `setattr` on the instance, it uses direct `__dict__` assignment:

```python
app.__dict__[method_name] = wrapper(func)
```

If the method is already wrapped (checked via `_has_instrumentation`), the wrapping is skipped to prevent double-wrapping.

---

## The Legacy `Instrument` Class

For the non-OTEL path, the `Instrument` class (`src/core/trulens/core/instruments.py`) walks an app's object graph and wraps all methods matching its configuration with callback-based wrappers that populate `_RecordingContext`.

### `InstrumentedMethod` Dataclass

[src/core/trulens/core/instruments.py:381-388]()

```python
@dataclasses.dataclass
class InstrumentedMethod:
    method: str                           # method name
    class_filter: ClassFilter             # which class(es) to match
    span_type: Optional[SpanAttributes.SpanType] = None
    attributes: Attributes = None
    must_be_first_wrapper: bool = True
```

Framework-specific `Instrument` subclasses define `INSTRUMENTED_METHODS: ClassVar[List[InstrumentedMethod]]`.

### `WithInstrumentCallbacks`

The abstract interface mixed into `App` for the legacy system:

[src/core/trulens/core/instruments.py:63-223]()

| Method | Called When |
|--------|------------|
| `on_method_instrumented(obj, func, path)` | During `instrument_object` — registers a method path in `App.instrumented_methods` |
| `get_method_path(obj, func)` | During invocation — looks up the path of an instrumented method |
| `on_new_record(func)` | When a root call starts — returns a new `_RecordingContext` |
| `on_add_record(ctx, func, sig, bindings, ret, error, perf, cost, ...)` | When a root call ends — persists the completed `Record` |
| `get_methods_for_func(func)` | During invocation — finds all registered instances of a method |

> **Note:** In OTEL mode, `App.on_method_instrumented` raises `RuntimeError`. Framework instruments call `instrument_method` from `trulens.core.otel.instrument` directly (class-level `setattr`) rather than going through the callback system.

---

## Framework-Specific Wrappers

**Framework Instruments — Class Relationships**

```mermaid
graph LR
    subgraph "trulens.core.instruments"
        Instrument["Instrument\n(instruments.py)"]
    end

    subgraph "trulens.apps.langchain.tru_chain"
        LangChainInstrument["LangChainInstrument\nMethods targeted:\nRunnable.invoke / ainvoke / stream\nBaseRetriever.get_relevant_documents\nBaseLLM.generate\nBaseChatModel.generate\nVectorStore.similarity_search"]
        TruChain["TruChain"]
    end

    subgraph "trulens.apps.llamaindex.tru_llama"
        LlamaInstrument["LlamaInstrument\nMethods targeted:\nBaseQueryEngine.query / aquery\nBaseSynthesizer.synthesize\nBaseRetriever.retrieve\nLLM predict / acomplete"]
        TruLlama["TruLlama"]
    end

    subgraph "trulens.apps.langgraph.tru_graph"
        LangGraphInstrument["LangGraphInstrument\nMethods targeted:\nPregelStateful.invoke / stream\n@task decorated functions\nStateGraph nodes"]
        TruGraph["TruGraph"]
    end

    subgraph "trulens.apps.app"
        TruApp["TruApp\n(no Instrument subclass;\nuser applies @instrument manually)"]
    end

    Instrument <|-- LangChainInstrument
    Instrument <|-- LlamaInstrument
    Instrument <|-- LangGraphInstrument
    TruChain -->|"instrument field"| LangChainInstrument
    TruLlama -->|"instrument field"| LlamaInstrument
    TruGraph -->|"instrument field"| LangGraphInstrument
```

### TruChain (LangChain)

`TruChain` (`src/apps/langchain/trulens/apps/langchain/tru_chain.py`) instruments LangChain apps. `LangChainInstrument` applies OTel wrappers at the **class level** for LangChain's abstract base classes, so all concrete implementations automatically emit spans. Key targets include `Runnable`, `BaseRetriever`, `BaseLanguageModel`, and `VectorStore`.

`TruChain.main_input` and `main_output` extract the primary string input/output from LangChain invocation arguments and responses, including handling `AIMessage` and `AIMessageChunk` types.

Sources: `src/apps/langchain/trulens/apps/langchain/tru_chain.py`

### TruLlama (LlamaIndex)

`TruLlama` (`src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py`) instruments LlamaIndex apps. `LlamaInstrument` targets `BaseQueryEngine`, `BaseSynthesizer`, `BaseRetriever`, and LLM classes for both sync and async paths.

Sources: `src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py`

### TruApp (Custom Apps)

`TruApp` (`src/apps/app`) is for custom applications. The user manually applies `@instrument` to methods they want traced. No `Instrument` subclass is used; only the main method receives automatic wrapping via `_wrap_main_function`.

### TruBasicApp

`TruBasicApp` wraps a single `str -> str` callable by creating a `TruWrapperApp` internally and instrumenting its `_call` method as the record root.

---

## OTEL Export Pipeline

When `Feature.OTEL_TRACING` is enabled, `TruSession.__init__` delegates to `_TruSession._set_up_otel_exporter`:

[src/core/trulens/experimental/otel_tracing/core/session.py:87-109]()

1. Creates a `TracerProvider` with `service.name = "trulens"` and sets it as the global OTel provider
2. Selects the appropriate `SpanExporter`:
   - `TruLensSnowflakeSpanExporter` if a `SnowflakeConnector` with `use_account_event_table=True` is present
   - `TruLensOtelSpanExporter` otherwise (writes spans to the local SQLAlchemy DB)
3. Wraps the exporter in `TrulensOtelSpanProcessor` (a `BatchSpanProcessor`)
4. Registers the processor with the `TracerProvider`

`TruSession.force_flush(timeout_millis)` triggers an immediate flush of the `BatchSpanProcessor`, used at the end of test runs and `retrieve_feedback_results`.

[src/core/trulens/core/session.py:190-210]()

### Cost Tracking

At session startup, `_TruSession._track_costs()` installs cost-tracking wrappers using `instrument_cost_computer`:

[src/core/trulens/experimental/otel_tracing/core/session.py:153-280]()

| Provider | Target | Computer Class |
|----------|--------|----------------|
| OpenAI | `openai.resources.*` `create` methods | `OpenAICostComputer` |
| Snowflake Cortex | `SSEClient.events` | `CortexCostComputer` |

These wrappers use `create_new_span=False`, meaning they add token/cost attributes to the **currently active span** rather than creating new child spans. The `set_user_defined_attributes` function accumulates cost fields additively.

[src/core/trulens/experimental/otel_tracing/core/span.py:192-231]()

---

## End-to-End Invocation Flow

**Full Span Generation for a Single App Invocation**

```mermaid
sequenceDiagram
    participant "User"
    participant "App\n(app.py)" as APP
    participant "OtelRecordingContext\n(instrument.py)" as CTX
    participant "instrument wrapper\n(instrument.py)" as INSTR
    participant "TrulensOtelSpanProcessor\n(session.py)" as PROC
    participant "BatchSpanProcessor\n(OTel SDK)" as BATCH
    participant "TruLensOtelSpanExporter" as EXP
    participant "DB"

    "User"->>"App\n(app.py)" as APP: "instrumented_invoke_main_method(run_name, input_id, ...)"
    APP->>"OtelRecordingContext\n(instrument.py)" as CTX: "__enter__()"
    CTX->>CTX: "attach __trulens_recording__\n__trulens_app__\napp_name, app_version, app_id\nrecord_id, run_name, input_id"
    APP->>"instrument wrapper\n(instrument.py)" as INSTR: "app.main_method(*args)"
    INSTR->>INSTR: "check __trulens_recording__ baggage -- OK"
    INSTR->>"TrulensOtelSpanProcessor\n(session.py)" as PROC: "tracer.start_span(main_method_name)"
    PROC->>PROC: "on_start(): span_type=UNKNOWN\ncopy baggage -> attributes"
    Note over INSTR: "Inner @instrument calls\nproduce child spans"
    INSTR->>INSTR: "run original function"
    INSTR->>INSTR: "_finalize_span():\nset RECORD_ROOT type\nset input, output\nset call.kwargs.*, call.return"
    INSTR->>"BatchSpanProcessor\n(OTel SDK)" as BATCH: "span.end()"
    BATCH->>"TruLensOtelSpanExporter" as EXP: "export([root_span, child_spans, ...])"
    EXP->>"DB": "INSERT events"
    APP->>"OtelRecordingContext\n(instrument.py)" as CTX: "__exit__()"
    CTX->>CTX: "detach all baggage tokens"
    APP->>"User": "return result"
```

Sources: `src/core/trulens/core/app.py`, `src/core/trulens/core/otel/instrument.py`, `src/core/trulens/experimental/otel_tracing/core/session.py`

---

## Attribute Serialization

OTel span attributes must be `bool`, `int`, `float`, `str`, or homogeneous sequences of those types. `_convert_to_valid_span_attribute_type` in `src/core/trulens/experimental/otel_tracing/core/span.py` performs the conversion:

1. Pass through primitives unchanged
2. Pass through homogeneous primitive lists unchanged
3. Attempt `json.dumps(value)` — returns a JSON string
4. Fall back to `str(value)`
5. If `str()` fails, use `f"<{type(o).__name__}>"`

[src/core/trulens/experimental/otel_tracing/core/span.py:56-112]()

---

# Page: Session and Database Management

# Session and Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/test_otel_quickstart.ipynb](examples/experimental/test_otel_quickstart.ipynb)
- [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py](src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py)
- [src/core/trulens/core/database/base.py](src/core/trulens/core/database/base.py)
- [src/core/trulens/core/database/connector/base.py](src/core/trulens/core/database/connector/base.py)
- [src/core/trulens/core/database/sqlalchemy.py](src/core/trulens/core/database/sqlalchemy.py)
- [src/core/trulens/core/feedback/feedback_function_input.py](src/core/trulens/core/feedback/feedback_function_input.py)
- [src/core/trulens/core/session.py](src/core/trulens/core/session.py)
- [src/core/trulens/experimental/otel_tracing/core/session.py](src/core/trulens/experimental/otel_tracing/core/session.py)
- [src/dashboard/trulens/dashboard/run.py](src/dashboard/trulens/dashboard/run.py)
- [src/dashboard/trulens/dashboard/utils/dashboard_utils.py](src/dashboard/trulens/dashboard/utils/dashboard_utils.py)
- [src/trulens_eval/trulens_eval/tru_custom_app.py](src/trulens_eval/trulens_eval/tru_custom_app.py)
- [tests/e2e/test_snowflake_ai_observability.py](tests/e2e/test_snowflake_ai_observability.py)
- [tests/e2e/test_snowflake_dashboard.py](tests/e2e/test_snowflake_dashboard.py)
- [tests/unit/test_otel_get_records_and_feedback.py](tests/unit/test_otel_get_records_and_feedback.py)

</details>



This page documents the session management and database persistence layer in TruLens. It covers how `TruSession` orchestrates database connections, the `DBConnector` abstraction layer, database implementations (`SQLAlchemyDB` and `SnowflakeEventTableDB`), and the dual storage strategy for traditional record tables versus OpenTelemetry event tables.

For information about specific database deployment options (PostgreSQL, Snowflake, SQLite), see [Snowflake Integration](#4). For details on OpenTelemetry span export and tracing configuration, see [Application Instrumentation and OTEL Integration](#2.2). For migration procedures and schema versioning, see [Database Migrations and Versioning](#7.5).

## TruSession: Main Entry Point

`TruSession` is the primary user-facing API for TruLens, implemented as a singleton using the `PydanticSingleton` pattern. It initializes and manages the database connection, provides methods for adding records and feedback, and coordinates background evaluation processes.

**Singleton Initialization Pattern**

[src/core/trulens/core/session.py:66-291]() shows that `TruSession` extends `PydanticSingleton`, ensuring a single instance per configuration. On first initialization, it creates or receives a `DBConnector`, sets up OTEL tracing if enabled, and stores the instance. Subsequent constructor calls with the same configuration return the existing instance and log a warning if conflicting parameters are provided.

```mermaid
graph TB
    User["User Code"]
    TruSession["TruSession<br/>(PydanticSingleton)"]
    DBConnector["DBConnector"]
    DefaultDBConnector["DefaultDBConnector"]
    SnowflakeConnector["SnowflakeConnector"]
    DB["DB (Abstract)"]
    SQLAlchemyDB["SQLAlchemyDB"]
    SnowflakeEventTableDB["SnowflakeEventTableDB"]
    
    User -->|"TruSession()"|TruSession
    TruSession -->|"has one"|DBConnector
    DBConnector -.->|"implementation"|DefaultDBConnector
    DBConnector -.->|"implementation"|SnowflakeConnector
    DBConnector -->|"has one"|DB
    DB -.->|"implementation"|SQLAlchemyDB
    DB -.->|"implementation"|SnowflakeEventTableDB
    
    TruSession -->|"add_record()"|DBConnector
    TruSession -->|"add_feedback()"|DBConnector
    TruSession -->|"reset_database()"|DBConnector
    TruSession -->|"migrate_database()"|DBConnector
```

**TruSession Initialization Flow**

Sources: [src/core/trulens/core/session.py:222-292]()

**Key Attributes and Methods**

| Attribute/Method | Type | Purpose |
|-----------------|------|---------|
| `connector` | `DBConnector` | Database connection abstraction |
| `_experimental_otel_exporter` | `SpanExporter` | OTEL span exporter for tracing |
| `_experimental_tracer_provider` | `TracerProvider` | OTEL tracer provider |
| `add_record()` | Method | Insert a record into the database |
| `add_feedback()` | Method | Insert feedback result |
| `add_app()` | Method | Register an application definition |
| `reset_database()` | Method | Drop all tables and recreate schema |
| `migrate_database()` | Method | Upgrade database schema |

Sources: [src/core/trulens/core/session.py:66-291](), [src/core/trulens/core/session.py:537-577]()

**Connector Initialization**

[src/core/trulens/core/session.py:242-262]() shows that if no `connector` is provided, `TruSession` creates a `DefaultDBConnector` using keyword arguments that match its constructor signature. The session separates arguments into `connector_args` (for the connector) and `self_args` (for TruSession itself), ensuring clean parameter passing.

```python
# Example initialization patterns from session.py:222-292
# Pattern 1: Default SQLite
session = TruSession()  # Creates DefaultDBConnector with SQLite

# Pattern 2: PostgreSQL URL
session = TruSession(database_url="postgresql://user:pass@host/db")

# Pattern 3: Custom connector
from trulens.connectors.snowflake import SnowflakeConnector
connector = SnowflakeConnector(...)
session = TruSession(connector=connector)
```

Sources: [src/core/trulens/core/session.py:222-268]()

## DBConnector Abstraction

`DBConnector` is an abstract base class that provides a consistent interface for database operations while allowing different implementations for various database backends and deployment modes. It sits between `TruSession` and the concrete `DB` implementations.

```mermaid
classDiagram
    class DBConnector {
        <<abstract>>
        +db: DB
        +add_record(record)
        +add_feedback(feedback_result)
        +add_app(app)
        +get_records_and_feedback()
        +reset_database()
        +migrate_database()
        +_batch_loop()
    }
    
    class DefaultDBConnector {
        +db: SQLAlchemyDB
        +from_db_url(url)
        +from_db_engine(engine)
    }
    
    class SnowflakeConnector {
        +db: SQLAlchemyDB | SnowflakeEventTableDB
        +snowpark_session: Session
        +use_account_event_table: bool
    }
    
    class DB {
        <<abstract>>
        +insert_record(record)
        +insert_feedback(feedback)
        +insert_app(app)
        +get_records_and_feedback()
    }
    
    DBConnector <|-- DefaultDBConnector
    DBConnector <|-- SnowflakeConnector
    DBConnector --> DB
```

**DBConnector Architecture**

Sources: [src/core/trulens/core/database/connector/base.py:35-489]()

**Batch Record Queue**

[src/core/trulens/core/database/connector/base.py:41-159]() implements an asynchronous batch insertion mechanism for records. When `add_record_nowait()` is called, records are placed in a queue. A background thread (`_batch_loop()`) runs every `RECORDS_BATCH_TIMEOUT_IN_SEC` seconds (default 10), draining the queue and batch-inserting records via `db.batch_insert_record()`. This reduces database round-trips for high-throughput scenarios.

Sources: [src/core/trulens/core/database/connector/base.py:104-159]()

**Key Methods**

| Method | OTEL Mode Support | Purpose |
|--------|------------------|---------|
| `add_record()` | ❌ (raises RuntimeError) | Synchronously insert a record |
| `add_record_nowait()` | ❌ (raises RuntimeError) | Queue a record for batch insertion |
| `add_feedback()` | ❌ (raises RuntimeError) | Insert a feedback result |
| `add_app()` | ✅ | Register an application definition |
| `get_records_and_feedback()` | ✅ | Retrieve records with aggregated feedback |
| `get_leaderboard()` | ✅ | Aggregate feedback scores by app |

Note: Methods marked ❌ check `is_otel_tracing_enabled()` at [src/core/trulens/core/database/connector/base.py:95-96]() and raise `RuntimeError` when OTEL tracing is active, as these operations are handled by the OTEL span exporter pipeline instead.

Sources: [src/core/trulens/core/database/connector/base.py:80-444]()

## Database Implementations

TruLens provides two primary `DB` interface implementations: `SQLAlchemyDB` for traditional SQL databases and `SnowflakeEventTableDB` for Snowflake's native AI observability event tables.

### SQLAlchemyDB

`SQLAlchemyDB` is the main database implementation supporting SQLite, PostgreSQL, and Snowflake (via SQLAlchemy). It manages both traditional record/feedback tables and OTEL event tables depending on the tracing mode.

```mermaid
graph TB
    subgraph "Initialization"
        Constructor["SQLAlchemyDB.__init__()"]
        FromURL["from_db_url(url)"]
        FromEngine["from_db_engine(engine)"]
        FromTruArgs["from_tru_args()"]
    end
    
    subgraph "Engine Configuration"
        EngineParams["engine_params<br/>(pool_size, pool_recycle)"]
        SessionParams["session_params"]
        Engine["sa.Engine"]
        SessionMaker["sessionmaker"]
    end
    
    subgraph "ORM Layer"
        ORM["ORM (db_orm.py)"]
        AppDefTable["AppDefinition Table"]
        RecordTable["Record Table"]
        FeedbackTable["FeedbackResult Table"]
        EventTable["Event Table"]
    end
    
    Constructor --> EngineParams
    FromURL --> EngineParams
    FromEngine --> Engine
    FromTruArgs --> Constructor
    
    EngineParams --> Engine
    SessionParams --> SessionMaker
    Engine --> SessionMaker
    
    SessionMaker --> ORM
    ORM --> AppDefTable
    ORM --> RecordTable
    ORM --> FeedbackTable
    ORM --> EventTable
```

**SQLAlchemyDB Initialization and Configuration**

Sources: [src/core/trulens/core/database/sqlalchemy.py:120-270]()

**Factory Methods**

[src/core/trulens/core/database/sqlalchemy.py:167-270]() provides three factory methods:

1. **`from_tru_args()`**: Processes arguments passed to `TruSession`, selecting between URL and engine-based initialization. Prints connection information and redaction warnings.
2. **`from_db_url()`**: Creates engine from a database URL string with connection pooling parameters (pool_size=10, pool_recycle=300, pool_pre_ping=True). These settings address connection stability issues per [src/core/trulens/core/database/sqlalchemy.py:231-246]().
3. **`from_db_engine()`**: Accepts a pre-configured SQLAlchemy engine, useful for custom connection management.

Sources: [src/core/trulens/core/database/sqlalchemy.py:167-270]()

**Snowflake-Specific Configuration**

[src/core/trulens/core/database/sqlalchemy.py:141-164]() detects Snowflake dialect and automatically sets `isolation_level='AUTOCOMMIT'` for snowflake-sqlalchemy >= 1.7.2, preventing transaction-related issues.

Sources: [src/core/trulens/core/database/sqlalchemy.py:141-164]()

**ORM and Table Prefix**

The `orm` attribute holds dynamically generated ORM classes created by `db_orm.make_orm_for_prefix()` at [src/core/trulens/core/database/sqlalchemy.py:129](). This allows table names to be prefixed (e.g., `trulens_records`, `trulens_feedbacks`) via the `table_prefix` parameter, enabling multiple TruLens instances to coexist in a shared database.

Sources: [src/core/trulens/core/database/sqlalchemy.py:75-99](), [src/core/trulens/core/database/sqlalchemy.py:129]()

### SnowflakeEventTableDB

`SnowflakeEventTableDB` provides read-only access to Snowflake's account-level event table populated by the OTEL span exporter. It does not write data directly but queries `SNOWFLAKE.LOCAL.GET_AI_OBSERVABILITY_EVENTS()` to retrieve spans for both External Agents (TruLens-instrumented) and Cortex Agents (Snowflake-native).

```mermaid
graph TB
    SnowflakeEventTableDB["SnowflakeEventTableDB"]
    SnowparkSession["Snowpark Session"]
    EventTable["Account Event Table<br/>(GET_AI_OBSERVABILITY_EVENTS)"]
    ExternalAgentDao["ExternalAgentDao"]
    
    SnowflakeEventTableDB -->|"queries"|EventTable
    SnowflakeEventTableDB -->|"uses"|SnowparkSession
    SnowflakeEventTableDB -->|"manages agents"|ExternalAgentDao
    
    EventTable -->|"returns"|Spans["Spans (Events)"]
    Spans -->|"converted to"|RecordsDF["Records DataFrame"]
    
    note1["Note: Read-only access"]
    note2["Note: No versioning"]
    
    SnowflakeEventTableDB -.-> note1
    EventTable -.-> note2
```

**SnowflakeEventTableDB Architecture**

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-295]()

**Agent Type Detection**

[src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:33-41]() implements `_is_cortex_agent()` which runs `SHOW AGENTS IN ACCOUNT` to determine if an app is a Snowflake Cortex Agent or an External Agent, since both can appear in the event table with different metadata structures.

**Query Pattern**

[src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:115-182]() shows the query pattern:

1. Calls `GET_AI_OBSERVABILITY_EVENTS(database, schema, app_name, app_type)` with `app_type` as either `'EXTERNAL AGENT'` or `'CORTEX AGENT'`
2. Applies WHERE clauses for `app_version`, `run_name`, `record_ids`, and `start_time`
3. Tries both agent types in sequence until events are found
4. Converts result rows to `Event` objects at [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:55-84]()

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:115-183]()

**Unimplemented Methods**

Most write operations raise `NotImplementedError` at [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:188-294](). This includes `insert_record()`, `insert_feedback()`, `insert_app()`, and `migrate_database()`. Only read operations (`get_records_and_feedback()`, `get_events()`, `get_apps()`) are supported.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:188-295]()

## Dual Storage Strategy

TruLens supports two storage modes: traditional relational tables and OpenTelemetry event tables. The mode is controlled by the `TRULENS_OTEL_TRACING` environment variable and affects how records and feedback are persisted.

```mermaid
graph TB
    subgraph "Traditional Mode (OTEL_TRACING=0)"
        TradApp["TruApp.with_record()"]
        RecordSchema["Record Schema"]
        RecordTable[("trulens_records<br/>Table")]
        FeedbackTable[("trulens_feedbacks<br/>Table")]
        
        TradApp -->|"creates"|RecordSchema
        RecordSchema -->|"insert_record()"|RecordTable
        FeedbackTable -->|"insert_feedback()"|FeedbackTable
    end
    
    subgraph "OTEL Mode (OTEL_TRACING=1)"
        OtelApp["TruApp.with_record()"]
        SpanGen["Span Generation"]
        SpanExporter["SpanExporter"]
        EventTable[("Event Table<br/>or Account Event Table")]
        
        OtelApp -->|"starts"|SpanGen
        SpanGen -->|"exports"|SpanExporter
        SpanExporter -->|"writes"|EventTable
    end
    
    subgraph "Unified Read Layer"
        GetRecords["get_records_and_feedback()"]
        CheckOtel{"is_otel_tracing_enabled()"}
        GetRecordsOtel["_get_records_and_feedback_otel()"]
        GetRecordsTrad["Traditional query<br/>(JOIN records, feedbacks)"]
        
        GetRecords --> CheckOtel
        CheckOtel -->|"True"|GetRecordsOtel
        CheckOtel -->|"False"|GetRecordsTrad
        GetRecordsOtel -->|"queries"|EventTable
        GetRecordsTrad -->|"queries"|RecordTable
        GetRecordsTrad -->|"queries"|FeedbackTable
    end
```

**Dual Storage Architecture**

Sources: [src/core/trulens/core/database/sqlalchemy.py:391-431](), [src/core/trulens/core/database/sqlalchemy.py:947-1088]()

**Mode Detection**

The function `is_otel_tracing_enabled()` checks the `TRULENS_OTEL_TRACING` environment variable. When enabled:
- Write operations (`insert_record`, `insert_feedback`) raise `RuntimeError` at [src/core/trulens/core/database/sqlalchemy.py:395-396]()
- `get_records_and_feedback()` routes to `_get_records_and_feedback_otel()` instead of traditional table queries

Sources: [src/core/trulens/core/otel/utils.py]() (referenced), [src/core/trulens/core/database/sqlalchemy.py:395-396]()

**Traditional Storage**

[src/core/trulens/core/database/sqlalchemy.py:391-414]() shows traditional record insertion:
1. Parses `Record` object to ORM model via `self.orm.Record.parse()`
2. Uses `session.merge()` for upsert (insert or update)
3. Logs with unicode check mark on success

Feedback insertion at [src/core/trulens/core/database/sqlalchemy.py:576-640]() includes a Snowflake workaround for nullable numeric columns at [src/core/trulens/core/database/sqlalchemy.py:594-615]().

Sources: [src/core/trulens/core/database/sqlalchemy.py:391-666]()

**OTEL Event Storage**

In OTEL mode, writes go through the span exporter pipeline:
1. Application execution generates spans via `@instrument` decorator
2. `TracerProvider` batches spans in `TrulensOtelSpanProcessor`
3. `SpanExporter` writes to either:
   - Local `Event` table via `TruLensOtelSpanExporter` 
   - Snowflake Account Event Table via `TruLensSnowflakeSpanExporter`

See [Application Instrumentation and OTEL Integration](#2.2) for details.

Sources: [src/experimental/otel_tracing/core/session.py:46-113]()

**OTEL Read Path**

[src/core/trulens/core/database/sqlalchemy.py:947-1088]() implements `_get_records_and_feedback_otel()` which:

1. **Gets paginated record IDs**: [src/core/trulens/core/database/sqlalchemy.py:841-945]() queries for unique `RECORD_ROOT` span record_ids with pagination
2. **Fetches all events**: For each record_id, retrieves all spans (including GENERATION, RETRIEVAL, EVAL spans)
3. **Groups by record_id**: Creates a dictionary mapping record_id to all its events
4. **Extracts record metadata**: From `RECORD_ROOT` spans, extracts input, output, timestamps
5. **Aggregates costs**: Sums costs from GENERATION spans (excluding EVAL spans)
6. **Processes feedback**: Extracts feedback from EVAL spans and creates feedback columns

The method uses `_json_extract_otel()` at [src/core/trulens/core/database/sqlalchemy.py:812-839]() for dialect-specific JSON extraction (Snowflake uses `json_extract_path_text`, SQLite uses `json_extract`).

Sources: [src/core/trulens/core/database/sqlalchemy.py:947-1156](), [src/core/trulens/core/database/sqlalchemy.py:812-839]()

## Database Operations

This section covers the primary CRUD operations for records, feedback, apps, and events.

### Record Operations

**Inserting Records**

Traditional mode uses `insert_record()` and `batch_insert_record()`:

```python
# From session.py:560-577
def add_record(self, record: Optional[Record] = None, **kwargs) -> RecordID:
    if is_otel_tracing_enabled():
        raise RuntimeError("Not supported with OTel tracing enabled!")
    if record is None:
        record = Record(**kwargs)
    else:
        record.update(**kwargs)
    return self.db.insert_record(record=record)
```

[src/core/trulens/core/database/sqlalchemy.py:391-414]() shows the actual insertion logic using SQLAlchemy's `session.merge()` for upsert semantics.

OTEL mode writes through the span exporter when `TruApp.with_record()` exits, flushing spans to the exporter at [src/core/trulens/core/otel/recording.py]() (referenced in diagrams).

Sources: [src/core/trulens/core/session.py:560-586](), [src/core/trulens/core/database/sqlalchemy.py:391-431]()

**Batch Operations**

[src/core/trulens/core/database/sqlalchemy.py:416-430]() implements `batch_insert_record()` which processes a list of records in a single transaction, reducing overhead for high-volume scenarios. The connector's `_batch_loop()` at [src/core/trulens/core/database/connector/base.py:116-158]() uses this for async queued records.

Sources: [src/core/trulens/core/database/sqlalchemy.py:416-430](), [src/core/trulens/core/database/connector/base.py:116-158]()

### Feedback Operations

**Inserting Feedback**

[src/core/trulens/core/database/sqlalchemy.py:576-640]() handles feedback insertion with special handling for:

1. **Status tracking**: Uses `FeedbackResultStatus` enum (DONE, RUNNING, NONE, FAILED)
2. **Snowflake null workaround**: [src/core/trulens/core/database/sqlalchemy.py:594-615]() inserts -1 then updates to NULL for nullable numeric columns
3. **Run location filter**: [src/core/trulens/core/database/sqlalchemy.py:705-723]() distinguishes IN_APP vs server-side feedback

In OTEL mode, feedback is recorded as EVAL spans by the feedback computer, not via `insert_feedback()`.

Sources: [src/core/trulens/core/database/sqlalchemy.py:576-666]()

**Querying Feedback**

[src/core/trulens/core/database/sqlalchemy.py:667-810]() provides `_feedback_query()` builder supporting:

| Parameter | Purpose |
|-----------|---------|
| `record_id` | Filter feedback for specific record |
| `feedback_definition_id` | Filter by feedback definition |
| `status` | Filter by status (or sequence of statuses) |
| `last_ts_before` | Time-based filtering |
| `offset`, `limit` | Pagination |
| `shuffle` | Randomize results |
| `run_location` | Filter by execution location (IN_APP vs server-side) |

The query joins `FeedbackResult` with `FeedbackDefinition` to access run_location at [src/core/trulens/core/database/sqlalchemy.py:720-723]().

Sources: [src/core/trulens/core/database/sqlalchemy.py:667-810]()

### App Operations

**Registering Apps**

[src/core/trulens/core/database/sqlalchemy.py:482-504]() inserts or updates `AppDefinition`:

1. Queries for existing app by `app_id`
2. If exists, updates `app_json` field
3. Otherwise, parses and merges new record
4. Respects `redact_keys` setting to exclude sensitive data

```python
# Example from sqlalchemy.py:482-504
with self.session.begin() as session:
    if (_app := session.query(self.orm.AppDefinition)
              .filter_by(app_id=app.app_id).first()):
        _app.app_json = app.model_dump_json()
    else:
        _app = self.orm.AppDefinition.parse(app, redact_keys=self.redact_keys)
        session.merge(_app)
```

Sources: [src/core/trulens/core/database/sqlalchemy.py:482-504]()

**Retrieving Apps**

[src/core/trulens/core/database/sqlalchemy.py:469-480]() returns all apps (optionally filtered by name) as JSON-ized objects. SnowflakeEventTableDB's version at [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:203-234]() queries `ExternalAgentDao` for agent versions and constructs placeholder `AppDefinition` objects.

Sources: [src/core/trulens/core/database/sqlalchemy.py:469-480](), [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:203-235]()

**Updating App Metadata**

[src/core/trulens/core/database/sqlalchemy.py:445-467]() allows nested updates to app metadata:

```python
def nested_update(metadata: dict, update: dict):
    for k, v in update.items():
        if isinstance(v, dict) and k in metadata:
            nested_update(metadata[k], v)
        else:
            metadata[k] = v
```

This enables incremental metadata modifications without replacing entire objects.

Sources: [src/core/trulens/core/database/sqlalchemy.py:445-468]()

### Event Operations

**Inserting Events**

[src/core/trulens/core/database/sqlalchemy.py]() does not show explicit event insertion code in the provided snippets. Events are typically written by the OTEL span exporter. For manual insertion, `insert_event()` would parse `Event` schema objects to ORM models.

**Querying Events**

[src/core/trulens/core/database/sqlalchemy.py]() uses `get_events()` for dashboard display. The query filters by:
- `app_name` and `app_version` via JSON extraction from `resource_attributes`
- `record_ids` via JSON extraction from `record_attributes`
- `start_time` via `start_timestamp` column

The `_json_extract_otel()` helper at [src/core/trulens/core/database/sqlalchemy.py:812-839]() handles dialect-specific JSON path syntax.

Sources: [src/core/trulens/core/database/sqlalchemy.py:812-839]()

## Database Schema and Migrations

TruLens uses Alembic for database schema versioning and migrations. The migration system supports upgrading from older TruLens versions while preserving data.

```mermaid
graph TB
    CheckRevision["check_db_revision()"]
    GetRevision["get_db_revision()"]
    AlembicVersion[("alembic_version<br/>Table")]
    MigrateDB["migrate_database()"]
    
    CheckRevision --> GetRevision
    GetRevision --> AlembicVersion
    CheckRevision --> CompareVersion{"Compare with<br/>expected version"}
    
    CompareVersion -->|"BEHIND"|MigrateDB
    CompareVersion -->|"AHEAD"|Error["Raise error:<br/>Upgrade TruLens"]
    CompareVersion -->|"RECONFIGURED"|RenameTable["Rename tables<br/>(change prefix)"]
    CompareVersion -->|"MATCH"|OK["No action needed"]
    
    MigrateDB --> SchemaUpgrade["upgrade_db()<br/>(Alembic)"]
    MigrateDB --> DataMigrate["data_migrate()"]
    
    RenameTable --> AlterTable["ALTER TABLE<br/>old_prefix → new_prefix"]
```

**Migration Flow**

Sources: [src/core/trulens/core/database/sqlalchemy.py:271-373]()

**Version Checking**

[src/core/trulens/core/database/sqlalchemy.py:271-278]() implements `check_db_revision()` which delegates to `db_utils.check_db_revision()`. This compares the database version (from `alembic_version` table) against the expected version and raises `DatabaseVersionException` with reasons:

- `BEHIND`: Database schema older than current TruLens version
- `AHEAD`: Database schema newer (requires upgrading TruLens package)
- `RECONFIGURED`: Table prefix changed (e.g., from `trulens_` to `custom_`)

Sources: [src/core/trulens/core/database/sqlalchemy.py:271-278](), [src/core/trulens/core/database/exceptions.py]() (referenced)

**Migration Procedure**

[src/core/trulens/core/database/sqlalchemy.py:287-373]() handles migrations:

1. **Legacy SQLite detection**: [src/core/trulens/core/database/sqlalchemy.py:307-312]() raises error for legacy schemas requiring reset
2. **Schema upgrade**: [src/core/trulens/core/database/sqlalchemy.py:319-321]() calls `db_migrations.upgrade_db()` to run Alembic migrations to `head`
3. **Engine reload**: [src/core/trulens/core/database/sqlalchemy.py:323]() forces SQLAlchemy to recognize new schema
4. **Data migration**: [src/core/trulens/core/database/sqlalchemy.py:326]() applies data transformations via `data_migrations.data_migrate()`

For prefix changes, [src/core/trulens/core/database/sqlalchemy.py:350-368]() renames all tables using `ALTER TABLE` statements.

Sources: [src/core/trulens/core/database/sqlalchemy.py:287-373]()

**Table Prefix System**

The `table_prefix` attribute (default `"trulens_"`) allows multiple TruLens instances in one database:

| Table | Prefixed Name |
|-------|--------------|
| `alembic_version` | `trulens_alembic_version` |
| `records` | `trulens_records` |
| `feedbacks` | `trulens_feedbacks` |
| `feedback_defs` | `trulens_feedback_defs` |
| `apps` | `trulens_apps` |
| `events` | `trulens_events` |

The ORM classes are generated dynamically per prefix via `db_orm.make_orm_for_prefix()` at [src/core/trulens/core/database/sqlalchemy.py:129]().

Sources: [src/core/trulens/core/database/sqlalchemy.py:75-99](), [src/core/trulens/core/database/base.py:40-54]()

**Reset Database**

[src/core/trulens/core/database/sqlalchemy.py:374-389]() drops all TruLens tables and calls `migrate_database()` to recreate the schema. It uses SQLAlchemy metadata to identify tables by the ORM registry.

Sources: [src/core/trulens/core/database/sqlalchemy.py:374-389]()

## Configuration and Initialization Patterns

### Connection URL Configuration

```python
# SQLite (default)
TruSession()  # Creates sqlite:///default.sqlite

# PostgreSQL
TruSession(database_url="postgresql://user:pass@host:5432/dbname")

# Snowflake via SQLAlchemy
url = "snowflake://user:pass@account/dbname/schema?warehouse=wh"
TruSession(database_url=url)
```

Sources: [src/core/trulens/core/session.py:222-268]()

### Engine-Based Configuration

```python
import sqlalchemy as sa
engine = sa.create_engine(
    "postgresql://...",
    pool_size=20,
    max_overflow=5
)
TruSession(database_engine=engine)
```

Sources: [src/core/trulens/core/database/sqlalchemy.py:256-269]()

### Snowflake Connector Configuration

```python
from trulens.connectors.snowflake import SnowflakeConnector
from snowflake.snowpark import Session

def create_session():
    return Session.builder.configs({
        "account": "...",
        "user": "...",
        "password": "...",
        # ... other params
    }).create()

# Traditional table storage
connector = SnowflakeConnector(
    snowpark_session_creator=create_session,
    use_account_event_table=False
)

# Account event table (OTEL)
connector = SnowflakeConnector(
    snowpark_session_creator=create_session,
    use_account_event_table=True
)

session = TruSession(connector=connector)
```

Sources: [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:156-198]()

### Table Prefix Configuration

```python
# Custom prefix for multi-tenant scenarios
TruSession(database_prefix="tenant_alpha_")

# Results in tables: tenant_alpha_records, tenant_alpha_feedbacks, etc.
```

Sources: [src/core/trulens/core/database/base.py:40-44](), [src/core/trulens/core/session.py:242-268]()

### OTEL Mode Configuration

```python
import os
os.environ["TRULENS_OTEL_TRACING"] = "1"

from trulens.core import TruSession
session = TruSession()  # OTEL mode active

# Custom exporter
from opentelemetry.sdk.trace.export import SpanExporter
custom_exporter = ...  # Your exporter
session = TruSession(_experimental_otel_exporter=custom_exporter)
```

Sources: [examples/experimental/test_otel_quickstart.ipynb:27-40](), [src/experimental/otel_tracing/core/session.py:87-109]()

### Dashboard Connection Patterns

The dashboard can connect using the same configuration as the main session:

```python
# Command-line arguments for dashboard
streamlit run main.py -- \
    --database-url "postgresql://..." \
    --database-prefix "trulens_"

# Snowflake via command-line
streamlit run main.py -- \
    --snowflake-account "..." \
    --snowflake-user "..." \
    --snowflake-role "..." \
    --snowflake-database "..." \
    --snowflake-schema "..." \
    --snowflake-warehouse "..." \
    --snowflake-use-account-event-table
```

[src/dashboard/trulens/dashboard/utils/dashboard_utils.py:114-213]() shows argument parsing and session creation logic.

Sources: [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:114-213](), [src/dashboard/trulens/dashboard/run.py:41-310]()

---

# Page: Run Management System

# Run Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/pupr_e2e_cuj.ipynb](examples/experimental/pupr_e2e_cuj.ipynb)
- [examples/experimental/snowflake_virtual_run.ipynb](examples/experimental/snowflake_virtual_run.ipynb)
- [examples/experimental/test_data/ms_marco_hard_neg_balanced.csv](examples/experimental/test_data/ms_marco_hard_neg_balanced.csv)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py)
- [src/core/trulens/core/enums.py](src/core/trulens/core/enums.py)
- [src/core/trulens/core/run.py](src/core/trulens/core/run.py)
- [tests/e2e/test_snowflake_agents_and_runs.py](tests/e2e/test_snowflake_agents_and_runs.py)
- [tests/unit/test_records_ai_obs_run.py](tests/unit/test_records_ai_obs_run.py)
- [tests/unit/test_snowflake_external_agent_dao.py](tests/unit/test_snowflake_external_agent_dao.py)
- [tests/unit/test_snowflake_run_dao.py](tests/unit/test_snowflake_run_dao.py)
- [tests/unit/test_snowflake_run_status.py](tests/unit/test_snowflake_run_status.py)
- [tests/unit/test_snowflake_sql_utils.py](tests/unit/test_snowflake_sql_utils.py)
- [tests/unit/test_virtual_run.py](tests/unit/test_virtual_run.py)

</details>



The Run Management System provides the infrastructure for orchestrating batch evaluations of LLM applications, tracking execution state, and managing the lifecycle from app invocation through metric computation. A `Run` represents a named evaluation experiment that processes a dataset through an instrumented application, captures telemetry, and computes metrics on the results.

For information about the feedback evaluation system that computes metrics on run results, see [Evaluator and Background Processing](#2.5). For details on how runs integrate with Snowflake's EXTERNAL AGENT entities, see [Run and External Agent Management](#4.4).

## Core Abstractions

### Run Model

The `Run` class [src/core/trulens/core/run.py:190-1296]() serves as the primary interface for managing run execution. It encapsulates all state and metadata needed to track a batch evaluation from creation through completion.

```mermaid
classDiagram
    class Run {
        +run_dao: RunDao
        +app: TruApp
        +object_name: str
        +object_type: str
        +run_name: str
        +run_metadata: RunMetadata
        +source_info: SourceInfo
        +start(input_df)
        +compute_metrics(metrics)
        +get_status()
        +cancel()
        +describe()
        +delete()
    }
    
    class RunMetadata {
        +labels: List[str]
        +llm_judge_name: str
        +mode: str
        +invocations: Dict[str, InvocationMetadata]
        +computations: Dict[str, ComputationMetadata]
        +metrics: Dict[str, MetricsMetadata]
    }
    
    class InvocationMetadata {
        +id: str
        +input_records_count: int
        +start_time_ms: int
        +end_time_ms: int
        +completion_status: CompletionStatus
    }
    
    class ComputationMetadata {
        +id: str
        +query_id: str
        +start_time_ms: int
        +end_time_ms: int
    }
    
    class MetricsMetadata {
        +id: str
        +name: str
        +completion_status: CompletionStatus
        +computation_id: str
    }
    
    class SourceInfo {
        +name: str
        +column_spec: Dict[str, str]
        +source_type: str
    }
    
    Run *-- RunMetadata
    RunMetadata *-- InvocationMetadata
    RunMetadata *-- ComputationMetadata
    RunMetadata *-- MetricsMetadata
    Run *-- SourceInfo
```

**Sources:** [src/core/trulens/core/run.py:190-296]()

### RunConfig

The `RunConfig` class [src/core/trulens/core/run.py:153-188]() provides the configuration schema for creating new runs. It specifies the dataset source, column mappings, and operational mode.

| Field | Type | Description |
|-------|------|-------------|
| `run_name` | `str` | Unique identifier for the run |
| `dataset_name` | `str` | Table name or dataframe identifier |
| `source_type` | `str` | "TABLE", "DATAFRAME", or "LIVE_TRACING" |
| `dataset_spec` | `Dict[str, str]` | Maps span attributes to dataset columns |
| `mode` | `Mode` | `APP_INVOCATION` or `LOG_INGESTION` (from `src/core/trulens/core/enums.py`) |
| `description` | `str` | Optional description |
| `label` | `str` | Optional grouping label |
| `llm_judge_name` | `str` | LLM model for evaluation |

Valid `source_type` values (`TABLE`, `DATAFRAME`, `LIVE_TRACING`) are enforced by the `SourceType` enum [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py:13-20]() at run creation time.

**Sources:** [src/core/trulens/core/run.py:153-188](), [src/core/trulens/core/enums.py:4-10](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py:13-20](), [tests/e2e/test_snowflake_agents_and_runs.py:244-251]()

### Dataset Specification

The `dataset_spec` dictionary maps OTEL span attribute paths to column names in the input data. This enables flexible schema mapping and supports both standard and custom span attributes.

```python
# Example dataset_spec for basic RAG application
dataset_spec = {
    "input": "query_column",                          # Maps to RECORD_ROOT.INPUT
    "record_root.output": "response_column",          # Explicit path
    "ground_truth_output": "expected_answer",         # Ground truth for metrics
    "retrieval.retrieved_contexts": "contexts_column" # Retrieval span attribute
}
```

Reserved field names are derived from `SpanAttributes` constants via `get_all_span_attribute_key_constants()` [src/core/trulens/core/run.py:83-90](), which enumerates all uppercase constant names from the `SpanAttributes` class hierarchy and stores them in `DATASET_RESERVED_FIELDS` [src/core/trulens/core/run.py:88-90](). The `validate_dataset_spec()` function [src/core/trulens/core/run.py:126-150]() normalizes all keys to lowercase before the run is created. Validation against reserved field names occurs in `TruApp.add_run()`.

**Sources:** [src/core/trulens/core/run.py:126-150](), [src/core/trulens/core/run.py:83-90](), [examples/experimental/snowflake_virtual_run.ipynb:116-129](), [tests/e2e/test_snowflake_agents_and_runs.py:286-294]()

## Run Lifecycle

### State Machine

```mermaid
stateDiagram-v2
    [*] --> CREATED: add_run()
    
    CREATED --> INVOCATION_IN_PROGRESS: start()
    CREATED --> CANCELLED: cancel()
    
    INVOCATION_IN_PROGRESS --> INVOCATION_COMPLETED: All records processed
    INVOCATION_IN_PROGRESS --> INVOCATION_PARTIALLY_COMPLETED: Some records failed
    INVOCATION_IN_PROGRESS --> FAILED: Critical error
    INVOCATION_IN_PROGRESS --> CANCELLED: cancel()
    
    INVOCATION_COMPLETED --> COMPUTATION_IN_PROGRESS: compute_metrics()
    INVOCATION_PARTIALLY_COMPLETED --> COMPUTATION_IN_PROGRESS: compute_metrics()
    
    COMPUTATION_IN_PROGRESS --> COMPLETED: All metrics computed
    COMPUTATION_IN_PROGRESS --> PARTIALLY_COMPLETED: Some metrics failed
    COMPUTATION_IN_PROGRESS --> FAILED: All metrics failed
    
    COMPLETED --> [*]
    PARTIALLY_COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

The `RunStatus` enum [src/core/trulens/core/run.py:98-115]() defines all possible states. Status computation is handled by `get_status()` [src/core/trulens/core/run.py:1154-1280](), which examines invocation and metric completion states to determine the current run status.

**Sources:** [src/core/trulens/core/run.py:98-115](), [src/core/trulens/core/run.py:1154-1280](), [tests/unit/test_snowflake_run_status.py:46-401]()

### Run Creation

Runs are created through the `TruApp.add_run()` method, which internally uses `RunDao.create_new_run()` [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:71-166]():

```mermaid
sequenceDiagram
    participant User
    participant TruApp
    participant RunDao
    participant Snowflake as "SYSTEM$AIML_RUN_OPERATION"
    
    User->>TruApp: add_run(run_config)
    TruApp->>RunDao: create_new_run(...)
    RunDao->>RunDao: Build payload with run_metadata, source_info
    RunDao->>Snowflake: CREATE operation
    Snowflake-->>RunDao: Success
    RunDao->>Snowflake: GET operation
    Snowflake-->>RunDao: Run metadata
    RunDao-->>TruApp: Run entity
    TruApp-->>User: Run object
```

The payload structure includes:
- `object_name`, `object_type`, `object_version`: Parent EXTERNAL AGENT identity
- `run_name`: Unique run identifier
- `run_metadata`: Nested dict with labels, llm_judge_name, mode
- `source_info`: Dataset name, column_spec, source_type

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:71-166](), [tests/unit/test_snowflake_run_dao.py:35-91]()

### Run Execution: APP_INVOCATION Mode

When `mode=Mode.APP_INVOCATION`, the `start()` method [src/core/trulens/core/run.py:569-710]() invokes the instrumented application for each row in the input dataset:

```mermaid
sequenceDiagram
    participant User
    participant Run
    participant App as "tru_app"
    participant OTEL as "OTEL Tracer"
    participant RunDao
    participant Sproc as "start_ingestion_query()"
    
    User->>Run: start(input_df)
    Run->>Run: Validate can start invocation
    
    loop For each row in input_df
        Run->>Run: Extract arguments from dataset_spec
        Run->>App: instrumented_invoke_main_method(args)
        App->>OTEL: Create RECORD_ROOT span
        App->>App: Execute main method
        OTEL->>OTEL: Export spans to Event Table
    end
    
    Run->>OTEL: force_flush()
    Run->>RunDao: start_ingestion_query(...)
    RunDao->>Sproc: SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN
    Sproc-->>RunDao: Task initiated
```

Key steps in `start()`:
1. Check `_can_start_new_invocation()` [src/core/trulens/core/run.py:408-421]() to validate current status
2. Fetch input data from `source_info.name` if not provided
3. For each row, extract method arguments using `dataset_spec` column mappings
4. Call `app.instrumented_invoke_main_method()` with `run_name`, `input_id`, `ground_truth_output`
5. Force flush OTEL spans with `tru_session.force_flush()`
6. Initiate server-side ingestion with `start_ingestion_query()` [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593]()

> **Note:** `start_ingestion_query()` is called *after* all spans are flushed to the telemetry pipeline. The server-side ingestion task runs **asynchronously**. The constant `EXPECTED_TELEMETRY_LATENCY_IN_MS` [src/core/trulens/core/run.py:93-95]() defines the expected 2-minute pipeline latency before ingested rows appear in the event table. Callers should poll `run.get_status()` for `INVOCATION_COMPLETED` before calling `compute_metrics()`.

**Sources:** [src/core/trulens/core/run.py:569-710](), [src/core/trulens/core/run.py:93-95](), [src/core/trulens/core/run.py:408-421](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593](), [examples/experimental/pupr_e2e_cuj.ipynb:360-376]()

### Run Execution: LOG_INGESTION Mode (Virtual Runs)

When `mode=Mode.LOG_INGESTION`, the system creates "virtual spans" from existing data without invoking the application. The `_create_virtual_spans()` method [src/core/trulens/core/run.py:694-756]() generates OTEL spans dynamically based on `dataset_spec`:

```mermaid
graph TB
    InputDF["Input DataFrame<br/>(existing data)"] --> ParseSpec["Parse dataset_spec<br/>mappings"]
    ParseSpec --> GroupSpans["_group_dataset_spec_by_span_type()"]
    
    GroupSpans --> RecordRoot["record_root<br/>attributes"]
    GroupSpans --> Retrieval["retrieval<br/>attributes"]
    GroupSpans --> Generation["generation<br/>attributes"]
    GroupSpans --> Other["Other span<br/>types"]
    
    RecordRoot --> CreateRoot["Create RECORD_ROOT span<br/>with OtelRecordingContext"]
    CreateRoot --> CreateChildren["Create child spans<br/>(retrieval, generation, etc.)"]
    
    CreateChildren --> SetAttrs["_set_span_attributes_from_data()"]
    SetAttrs --> ArrayCheck["_should_process_as_array()?"]
    ArrayCheck -->|Yes| ProcessArray["_process_array_attribute()"]
    ArrayCheck -->|No| SetString["Set as string"]
    
    ProcessArray --> Export["Export spans to Event Table"]
    SetString --> Export
```

The virtual span creation process:
1. Group dataset columns by target span type (record_root, retrieval, generation, etc.)
2. Create `OtelRecordingContext` [src/core/trulens/core/run.py:769-777]() for each record
3. Create nested span hierarchy using `create_function_call_context_manager()` [src/core/trulens/core/run.py:795-833]()
4. Map column values to span attributes using proper constants from `SpanAttributes`
5. Handle array attributes (e.g., `retrieved_contexts`) with special processing [src/core/trulens/core/run.py:906-1002]()

Array attribute handling supports multiple formats:
- JSON array strings: `'["doc1", "doc2"]'`
- Comma-separated strings: `"Tokyo, capital city, Japan"`
- Native Python lists: `["item1", "item2"]`

**Sources:** [src/core/trulens/core/run.py:694-756](), [src/core/trulens/core/run.py:758-851](), [src/core/trulens/core/run.py:906-1002](), [examples/experimental/snowflake_virtual_run.ipynb:95-155](), [tests/unit/test_virtual_run.py:103-148]()

### Metric Computation

After invocation completes, metrics are computed via `compute_metrics()` [src/core/trulens/core/run.py:1282-1431]():

```mermaid
sequenceDiagram
    participant User
    participant Run
    participant RunDao
    participant Sproc as "call_compute_metrics_query()"
    participant Task as "Snowflake Task"
    participant Eval as "Server-Side Evaluator"
    
    User->>Run: compute_metrics(["groundedness", "relevance"])
    Run->>Run: Validate can start computation
    
    loop For each metric
        Run->>Run: _should_skip_computation()?
        alt Already completed or in progress
            Run->>Run: Skip metric
        else Needs computation
            Run->>RunDao: upsert_run_metadata_fields(metric entry)
        end
    end
    
    Run->>RunDao: call_compute_metrics_query(metrics)
    RunDao->>Sproc: SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN
    Sproc->>Task: Schedule async evaluation tasks
    Task->>Eval: Execute server-side metrics
    Eval->>Eval: Update metric completion_status
```

The `_should_skip_computation()` method [src/core/trulens/core/run.py:1341-1388]() checks if a metric already has a completed or in-progress computation to avoid redundant work. Metrics are tracked in `run_metadata.metrics` with completion status:
- `STARTED`: Computation in progress
- `COMPLETED`: Successfully computed
- `FAILED`: Computation failed
- `PARTIALLY_COMPLETED`: Some records succeeded

**Sources:** [src/core/trulens/core/run.py:1282-1431](), [src/core/trulens/core/run.py:1341-1388](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:595-643](), [tests/unit/test_snowflake_run_status.py:269-401]()

### Status Computation

The `get_status()` method [src/core/trulens/core/run.py:1154-1280]() computes the current `RunStatus` by examining run metadata:

```mermaid
graph TD
    Start["get_status()"] --> CheckCancelled{"run_status == 'CANCELLED'?"}
    CheckCancelled -->|Yes| ReturnCancelled["Return CANCELLED"]
    CheckCancelled -->|No| CheckInvocations{"Invocations exist?"}
    
    CheckInvocations -->|No| ReturnCreated["Return CREATED"]
    CheckInvocations -->|Yes| ComputeInvStatus["_compute_latest_invocation_status()"]
    
    ComputeInvStatus --> CheckMetrics{"Metrics exist?"}
    CheckMetrics -->|No| ReturnInvStatus["Return invocation status"]
    CheckMetrics -->|Yes| ComputeMetricStatus["_compute_overall_computations_status()"]
    
    ComputeMetricStatus --> ReturnMetricStatus["Return metric status"]
```

Status determination logic:
1. **CANCELLED**: Check entity-level `run_status` field [src/core/trulens/core/run.py:1156-1157]()
2. **CREATED**: No invocations in metadata [src/core/trulens/core/run.py:1159-1160]()
3. **Invocation status**: Examine latest invocation's `completion_status` [src/core/trulens/core/run.py:455-481]()
4. **Computation status**: If metrics exist, aggregate their completion states [src/core/trulens/core/run.py:537-567]()

The resolution logic for multiple metrics [src/core/trulens/core/run.py:489-535]():
- All COMPLETED → `COMPLETED` (if invocation also completed) or `PARTIALLY_COMPLETED`
- All FAILED → `FAILED`
- Mix of COMPLETED/FAILED → `PARTIALLY_COMPLETED`
- Any STARTED → `COMPUTATION_IN_PROGRESS`

**Sources:** [src/core/trulens/core/run.py:1154-1280](), [src/core/trulens/core/run.py:455-481](), [src/core/trulens/core/run.py:537-567](), [tests/unit/test_snowflake_run_status.py:90-250]()

## RunDao: Snowflake Data Access Layer

The `RunDao` class [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:52-643]() provides the data access layer for run persistence in Snowflake, using the `SYSTEM$AIML_RUN_OPERATION` stored procedure.

### Core Operations

| Method | Operation | Description |
|--------|-----------|-------------|
| `create_new_run()` | `CREATE` | Creates run entity in Snowflake |
| `get_run()` | `GET` | Retrieves run metadata |
| `list_all_runs()` | `LIST` | Lists all runs for an object |
| `delete_run()` | `DELETE` | Deletes a run entity |
| `upsert_run_metadata_fields()` | `UPDATE` | Updates run metadata fields |

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:52-643]()

### Metadata Update Mechanism

The `upsert_run_metadata_fields()` method [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:401-500]() supports granular updates to nested run metadata using dot notation:

```python
# Update invocation completion status
dao.upsert_run_metadata_fields(
    run_name="my_run",
    object_name="MY_AGENT",
    object_type="EXTERNAL AGENT",
    entry_type="invocations",
    entry_id="inv_123",
    completion_status={
        "status": "COMPLETED",
        "record_count": 100
    }
)

# Update metric status
dao.upsert_run_metadata_fields(
    run_name="my_run",
    entry_type="metrics",
    entry_id="metric_456",
    completion_status={
        "status": "PARTIALLY_COMPLETED"
    }
)
```

The internal `_update_run_metadata_field_masks()` method [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:321-399]() converts flat field updates into:
- `invocation_field_masks`: Map of invocation IDs to updated field lists
- `metric_field_masks`: Map of metric IDs to updated field lists
- `computation_field_masks`: Map of computation IDs to updated field lists

This enables efficient partial updates without requiring full metadata replacement.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:401-500](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:321-399](), [tests/unit/test_snowflake_run_dao.py:274-320]()

### Server-Side Orchestration

Two key methods trigger server-side Snowflake orchestration:

**`start_ingestion_query()`** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593]() initiates the ingestion pipeline:
```sql
CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(
    OBJECT_CONSTRUCT('object_name', ?, 'object_type', ?, 'object_version', ?),
    OBJECT_CONSTRUCT('run_name', ?),
    OBJECT_CONSTRUCT('type', 'STAGE_FILE', 'input_record_count', ?),
    ARRAY_CONSTRUCT(),
    ARRAY_CONSTRUCT('START_INGESTION')
);
```

**`call_compute_metrics_query()`** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:595-643]() initiates metric computation:
```sql
CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(
    OBJECT_CONSTRUCT('object_name', ?, 'object_type', ?, 'object_version', ?),
    OBJECT_CONSTRUCT('run_name', ?),
    OBJECT_CONSTRUCT('type', 'STAGE_FILE'),
    ARRAY_CONSTRUCT(?, ?, ...),  -- metric names
    ARRAY_CONSTRUCT('COMPUTE_METRICS')
);
```

Both methods use Snowflake tasks and streams for asynchronous processing, coordinated by the `EvaluationPhase` enum [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:46-49]() which defines phases: `START_INGESTION`, `INGESTION_MULTIPLE_BATCHES`, and `COMPUTE_METRICS`. See [Server-Side Evaluation Pipeline](#4.3) for details on the orchestration architecture.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:595-643]()

## Integration with TruApp

Runs are created and managed through `TruApp` instances, which associate runs with Snowflake EXTERNAL AGENT entities:

```mermaid
graph LR
    TruApp["TruApp<br/>app_name: 'MY_APP'<br/>app_version: 'V1'"] --> Agent["EXTERNAL AGENT<br/>name: 'MY_APP'<br/>version: 'V1'"]
    
    Agent --> Run1["Run<br/>run_name: 'run_001'"]
    Agent --> Run2["Run<br/>run_name: 'run_002'"]
    Agent --> Run3["Run<br/>run_name: 'run_003'"]
    
    Run1 --> Records1["Records<br/>record_id: '...'"]
    Run2 --> Records2["Records<br/>record_id: '...'"]
    Run3 --> Records3["Records<br/>record_id: '...'"]
```

Key methods on `TruApp`:
- `add_run(run_config: RunConfig) -> Run`: Creates and returns a `Run` instance
- `get_run(run_name: str) -> Run`: Retrieves an existing run
- `list_runs() -> List[Run]`: Lists all runs for the app

The `Run` object stores references to:
- `app`: The `TruApp` instance
- `run_dao`: The `RunDao` for Snowflake operations
- `tru_session`: The `TruSession` for OTEL and database access
- `object_name`, `object_type`, `object_version`: Parent EXTERNAL AGENT identity

**Sources:** [src/core/trulens/core/run.py:204-232](), [tests/e2e/test_snowflake_agents_and_runs.py:205-265](), [examples/experimental/pupr_e2e_cuj.ipynb:298-321]()

## Record Retrieval

The `Run` class provides methods to retrieve evaluation results:

**`get_records()`** [src/core/trulens/core/run.py:1433-1473]() returns an overview DataFrame:
```python
df = run.get_records(
    record_ids=["rec1", "rec2"],  # Optional filter
    offset=0,                      # Optional pagination
    limit=100
)
# Returns columns: record_id, input, output, latency, <metric_columns>
```

**`get_record_details()`** [src/core/trulens/core/run.py:1475-1522]() returns the full DataFrame with all fields:
```python
df = run.get_record_details(
    record_ids=["rec1"],
    offset=0,
    limit=10
)
# Returns all columns including trace details, spans, etc.
```

Both methods delegate to `tru_session.get_records_and_feedback()`, passing the run's `object_name`, `object_version`, and `run_name` as filters.

**Sources:** [src/core/trulens/core/run.py:1433-1522](), [tests/unit/test_records_ai_obs_run.py:34-129]()

## Run Cancellation

The `cancel()` method [src/core/trulens/core/run.py:1094-1152]() updates the entity-level `run_status` to "CANCELLED", which prevents further invocations or metric computations:

```python
run.cancel()

# Subsequent operations will be blocked:
run.start()           # Returns: "Cannot start a new invocation..."
run.compute_metrics() # Returns: "Cannot start a new metric computation..."

# Status checks return CANCELLED
assert run.get_status() == RunStatus.CANCELLED
```

Cancellation is persistent - the run entity's `run_status` field is updated in Snowflake via `upsert_run_metadata_fields()`.

**Sources:** [src/core/trulens/core/run.py:1094-1152](), [tests/e2e/test_snowflake_agents_and_runs.py:329-382]()

## Entry Types and Metadata Structure

The run metadata uses three distinct entry types tracked in separate maps:

| Entry Type | Map Field | Tracked Entities |
|------------|-----------|------------------|
| `invocations` | `run_metadata.invocations` | App execution attempts with input/output |
| `computations` | `run_metadata.computations` | Metric computation jobs (query_id, timing) |
| `metrics` | `run_metadata.metrics` | Individual metric results and status |

The `SUPPORTED_ENTRY_TYPES` constant [src/core/trulens/core/run.py:123]() lists all valid entry types. The `SupportedEntryType` enum [src/core/trulens/core/run.py:117-121]() provides type-safe references.

Each entry supports nested field updates through the field mask mechanism, enabling fine-grained status tracking as runs progress through their lifecycle.

**Sources:** [src/core/trulens/core/run.py:117-124](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:14-15](), [tests/unit/test_snowflake_run_dao.py:274-320]()

---

# Page: Evaluator and Background Processing

# Evaluator and Background Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



This page describes how TruLens runs feedback functions asynchronously after app invocations. It covers the `Evaluator` class, the background thread lifecycle, `FeedbackMode`, `FeedbackRunLocation`, and how `TruSession` and `App` orchestrate deferred feedback computation.

Related pages:
- For how feedback functions and `Metric` are defined, see [2.1](#2.1).
- For how `TruSession` and the database layer work, see [2.3](#2.3).
- For Snowflake server-side evaluation pipelines, see [4.3](#4.3).
- For configuring evaluation modes and `FeedbackMode` from the user perspective, see [6.3](#6.3).

---

## FeedbackMode

`FeedbackMode` (in `trulens.core.schema.feedback`) controls **when** feedback is evaluated relative to the app invocation.

| Mode | Behavior |
|------|----------|
| `WITH_APP_THREAD` | A background thread evaluates feedback automatically after each record is produced |
| `DEFERRED` | Placeholder `FeedbackResult` rows are written to the database; a session-level evaluator processes them later. Non-OTel only. |
| `NONE` | No feedback evaluation takes place |

When OTel tracing is enabled, only `WITH_APP_THREAD` is accepted. Any other value causes `App.__init__` to raise a `ValueError`.

[src/core/trulens/core/app.py:558-565]()

---

## Two Evaluation Paths

TruLens has two distinct evaluation paths depending on whether OTel tracing is active.

**Evaluation path decision tree — `App.__init__`**

```mermaid
flowchart TD
    AppInit["App.__init__"] --> OtelCheck{"is_otel_tracing_enabled()"}
    OtelCheck -->|"Yes"| OtelMode{"feedback_mode"}
    OtelCheck -->|"No"| LegacyMode{"feedback_mode"}
    OtelMode -->|"WITH_APP_THREAD"| StartEval["App.start_evaluator() -> Evaluator thread"]
    OtelMode -->|"other" | ValueError["ValueError raised"]
    LegacyMode -->|"WITH_APP_THREAD"| ManagePending["_start_manage_pending_feedback_results()"]
    LegacyMode -->|"DEFERRED"| SessionEval["TruSession.start_evaluator() polls DB"]
    LegacyMode -->|"NONE"| NoEval["no evaluation"]
```

Sources: [src/core/trulens/core/app.py:556-613]()

---

## Legacy (Non-OTel) Path

### WITH_APP_THREAD: `_manage_pending_feedback_results`

`App._start_manage_pending_feedback_results()` spawns a daemon thread that loops over `App.records_with_pending_feedback_results` (a `container_utils.BlockingSet[Record]`). When a record is finished being instrumented, it is placed into this set. The management thread pops records one at a time and calls `record.wait_for_feedback_results()`, blocking until all associated `Future[FeedbackResult]` objects are resolved.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `records_with_pending_feedback_results` | `BlockingSet[Record]` | Queue of records with in-progress feedback |
| `manage_pending_feedback_results_thread` | `Optional[Thread]` | The management daemon thread |

[src/core/trulens/core/app.py:449-463](), [src/core/trulens/core/app.py:687-728]()

### DEFERRED: Session-Level Evaluator

In `DEFERRED` mode the app does not run feedback inline. Instead:

1. When a record is saved, the `DBConnector._batch_loop` inserts placeholder `FeedbackResult` rows with `status=NONE` into the database.
2. The session-level evaluator (started via `TruSession.start_evaluator()`) polls the database for these pending rows, executes the feedback functions, and writes the results back with `status=DONE`.

The evaluator thread/process is tracked by `TruSession._evaluator_proc` and stopped by setting `TruSession._evaluator_stop`.

**Timing constants on `TruSession`:**

| Constant | Default | Description |
|----------|---------|-------------|
| `RETRY_RUNNING_SECONDS` | `60.0` | Seconds before treating a `RUNNING` result as stalled and retrying |
| `RETRY_FAILED_SECONDS` | `300.0` | Seconds before retrying a `FAILED` result |
| `DEFERRED_NUM_RUNS` | `32` | Maximum concurrent feedback futures |

[src/core/trulens/core/session.py:119-136]()

**Deferred evaluator polling loop:**

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant DB
    participant FeedbackFn["feedback functions"]
    User->>TruSession: "start_evaluator()"
    TruSession->>TruSession: "spawn _evaluator_proc thread"
    loop "Until _evaluator_stop is set"
        TruSession->>DB: "get_feedback(status=NONE, run_location=IN_APP)"
        DB-->>TruSession: "pending FeedbackResult rows"
        TruSession->>DB: "get_record(record_id)"
        TruSession->>FeedbackFn: "run_feedback_functions(record, functions)"
        FeedbackFn-->>TruSession: "FeedbackResult"
        TruSession->>DB: "insert_feedback(result, status=DONE)"
    end
    User->>TruSession: "stop_evaluator()"
```

Sources: [src/core/trulens/core/session.py:119-153](), [src/core/trulens/core/database/connector/base.py:116-158](), [src/core/trulens/core/database/sqlalchemy.py:686-745]()

---

## OTel Evaluation Path

When OTel tracing is enabled, the `Evaluator` class (defined in `src/core/trulens/core/utils/evaluator.py`) manages per-app background feedback computation.

### Class Structure

**Component relationships — code entities**

```mermaid
classDiagram
    class App {
        +feedbacks: List~Metric~
        +_evaluator: Evaluator
        +start_evaluator()
        +stop_evaluator()
        +retrieve_feedback_results(record_ids, timeout)
        +wait_for_feedback_results(feedback_timeout)
        -_start_manage_pending_feedback_results()
        -_manage_pending_feedback_results(self_proxy)
    }
    class Evaluator {
        +_app_ref: weakref
        +_app_name: str
        +_app_version: str
        +_thread: Thread
        +_stop_event: Event
        +_compute_feedbacks_lock: Lock
        +_record_id_to_event_count: Series
        +_processed_time: datetime
        +compute_now(record_ids)
        -_events_under_record_root(events)
        -_get_record_id_to_unprocessed_events(record_ids, start_time)
    }
    class TruSession {
        +RETRY_RUNNING_SECONDS: float
        +RETRY_FAILED_SECONDS: float
        +DEFERRED_NUM_RUNS: int
        +_evaluator_stop: Event
        +_evaluator_proc: Thread
        +start_evaluator()
        +stop_evaluator()
        +run_feedback_functions(record, functions, app, wait)
        +force_flush(timeout_millis)
        +wait_for_records(record_ids, timeout)
        +wait_for_feedback_results(record_ids, feedback_names, timeout)
        +get_records_and_feedback(record_ids)
    }
    class compute_feedback_by_span_group["compute_feedback_by_span_group()"] {
        +events: DataFrame
        +feedback: Metric
        +selectors: Dict~str_Selector~
    }
    App "1" --> "1" Evaluator : "_evaluator"
    App "1" --> "1" TruSession : "session"
    Evaluator --> compute_feedback_by_span_group : "calls"
```

Sources: [src/core/trulens/core/utils/evaluator.py:31-111](), [src/core/trulens/core/app.py:390-625](), [src/core/trulens/core/session.py:119-160]()

### Evaluator Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_app_ref` | `weakref.ref` | Weak reference to the owning `App`; prevents the evaluator thread from keeping the app alive |
| `_app_name` | `str` | Used to filter events from the database |
| `_app_version` | `str` | Used to filter events from the database |
| `_thread` | `Thread` | The background polling thread |
| `_stop_event` | `threading.Event` | Signals the thread to exit |
| `_compute_feedbacks_lock` | `Lock` | Prevents `compute_now` and the background loop from running concurrently |
| `_record_id_to_event_count` | `pd.Series` | Tracks event count per record to detect when new spans have arrived |
| `_processed_time` | `datetime` | High-water mark for event timestamps |

[src/core/trulens/core/utils/evaluator.py:31-40]()

**`_PROCESSED_TIME_DELTA`** is set to `datetime.timedelta(hours=1)`. This value is subtracted from `_processed_time` when querying for new events, providing leeway for the latency between a span ending and being committed to the event table.

[src/core/trulens/core/utils/evaluator.py:28]()

### Background Thread Loop

The background thread performs the following on each iteration:

1. Calls `_get_record_id_to_unprocessed_events(record_ids=None, start_time=_processed_time - _PROCESSED_TIME_DELTA)` to find records whose event count has changed since the last pass.
2. For each such record, calls `_events_under_record_root(events)` to filter the span tree to only spans descended from the `RECORD_ROOT` span.
3. Runs `compute_feedback_by_span_group(events, metric)` for each configured `Metric` in `App.feedbacks`.
4. Updates `_record_id_to_event_count` and `_processed_time`.
5. Sleeps until the next poll.

**OTel background evaluation sequence:**

```mermaid
sequenceDiagram
    participant App
    participant Evaluator
    participant EventTable["event table (DB)"]
    participant Computer["compute_feedback_by_span_group()"]
    App->>Evaluator: "start() via App.start_evaluator()"
    Evaluator->>Evaluator: "spawn _thread"
    loop "Until _stop_event.is_set()"
        Evaluator->>EventTable: "_get_record_id_to_unprocessed_events()"
        EventTable-->>Evaluator: "Dict[record_id, events_df]"
        Evaluator->>Evaluator: "_events_under_record_root(events_df)"
        Evaluator->>Computer: "compute_feedback_by_span_group(events, metric)"
        Computer->>EventTable: "write EVAL_ROOT spans"
        Evaluator->>Evaluator: "update _record_id_to_event_count"
        Evaluator->>Evaluator: "update _processed_time"
        Evaluator->>Evaluator: "sleep()"
    end
    App->>Evaluator: "stop() via App.stop_evaluator()"
    Evaluator->>Evaluator: "_stop_event.set()"
```

Sources: [src/core/trulens/core/utils/evaluator.py:42-111](), [src/feedback/trulens/feedback/computer.py:135-186]()

### Immediate Computation: `compute_now`

`Evaluator.compute_now(record_ids)` bypasses the polling loop and synchronously computes feedback for specific record IDs. It acquires `_compute_feedbacks_lock` to prevent concurrent execution with the background thread, then calls `_get_record_id_to_unprocessed_events` with the provided record IDs and runs the same computation pipeline.

This method is called by `App.retrieve_feedback_results()`:

[src/core/trulens/core/app.py:779]()

### `retrieve_feedback_results` Flow (OTel Mode)

`App.retrieve_feedback_results()` is the primary API for synchronously obtaining feedback results in OTel mode. It coordinates the full flush-wait-compute-wait cycle:

```mermaid
sequenceDiagram
    participant User
    participant App
    participant TruSession
    participant Evaluator
    participant DB
    User->>App: "retrieve_feedback_results(record_ids, timeout=180)"
    App->>TruSession: "force_flush()"
    Note over TruSession: "Flushes OTel span exporter buffers to DB"
    App->>TruSession: "wait_for_records(record_ids, timeout)"
    Note over TruSession: "Polls DB until RECORD_ROOT spans appear"
    App->>Evaluator: "compute_now(record_ids)"
    Note over Evaluator: "Runs compute_feedback_by_span_group() under lock"
    App->>TruSession: "wait_for_feedback_results(record_ids, feedback_names, timeout)"
    Note over TruSession: "Polls DB until EVAL_ROOT spans appear"
    App->>TruSession: "get_records_and_feedback(record_ids)"
    TruSession->>DB: "query event table"
    DB-->>App: "records DataFrame + feedback columns"
    App-->>User: "DataFrame indexed by record_id"
```

Sources: [src/core/trulens/core/app.py:761-792]()

---

## FeedbackRunLocation

`FeedbackRunLocation` (in `trulens.core.schema.feedback`) specifies **where** a feedback function should execute. This is orthogonal to `FeedbackMode`.

| Value | Meaning |
|-------|---------|
| `IN_APP` | Executed by the client-side Python process |
| Snowflake-specific values | Executed server-side; see [4.3](#4.3) |

`IN_APP` and `NULL` are treated identically by `SQLAlchemyDB._feedback_query()` for backward compatibility with feedback definitions created before this field was added:

```python
q = q.filter(
    sa.or_(
        self.orm.FeedbackDefinition.run_location.is_(None),
        self.orm.FeedbackDefinition.run_location
        == feedback_schema.FeedbackRunLocation.IN_APP.value,
    )
)
```

[src/core/trulens/core/database/sqlalchemy.py:704-718]()

The deferred evaluator queries for `run_location=IN_APP` (and `NULL`) when polling for work. This query is the main interface between the database-stored feedback definitions and the runtime evaluator loop.

---

## Starting and Stopping the Evaluator

### App-level Control (OTel)

The `Evaluator` is always constructed in `App.__init__`:

```python
self._evaluator = evaluator_utils.Evaluator(self)
```

[src/core/trulens/core/app.py:573]()

It is started automatically when `feedback_mode=WITH_APP_THREAD` and OTel is enabled, unless suppressed with `start_evaluator=False`:

```python
if kwargs.get("start_evaluator", True):
    self.start_evaluator()
```

[src/core/trulens/core/app.py:609-610]()

`App.stop_evaluator()` is also called from `App.__del__`, ensuring the background thread is cleaned up when the `App` is garbage collected.

[src/core/trulens/core/app.py:619-621]()

### Session-level Control (Non-OTel DEFERRED mode)

```python
session = TruSession()
session.start_evaluator()   # starts _evaluator_proc thread
# ... run workload ...
session.stop_evaluator()    # sets _evaluator_stop event
```

[src/core/trulens/core/session.py:144-151]()

---

## Feedback Computation in OTel Mode

`compute_feedback_by_span_group()` in `src/feedback/trulens/feedback/computer.py` is the core computation function. It:

1. Groups `Selector` kwargs by which spans they describe (`_group_kwargs_by_selectors`).
2. Walks the event span tree via DFS to collect inputs (`_collect_inputs_from_events`).
3. Validates that inputs are unambiguous (`_validate_unflattened_inputs`).
4. Flattens inputs via Cartesian product (`_flatten_inputs`).
5. Skips records whose feedback has already been computed (`_remove_already_computed_feedbacks`).
6. Calls the underlying feedback function and writes the result as an `EVAL_ROOT` span to the event table.

In OTel mode, feedback results are stored as OTel spans (`span_type=EVAL_ROOT`) in the event table rather than as rows in the `trulens_feedbacks` table.

[src/feedback/trulens/feedback/computer.py:135-186]()

In non-OTel mode, results are written via `DB.insert_feedback()` as `FeedbackResult` rows in the `trulens_feedbacks` table.

[src/core/trulens/core/database/base.py:242-256]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/meta.yaml](src/apps/langchain/meta.yaml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/langgraph/meta.yaml](src/apps/langgraph/meta.yaml)
- [src/apps/langgraph/pyproject.toml](src/apps/langgraph/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/meta.yaml](src/connectors/snowflake/meta.yaml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/meta.yaml](src/core/meta.yaml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/dashboard/meta.yaml](src/dashboard/meta.yaml)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/meta.yaml](src/feedback/meta.yaml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/otel/semconv/meta.yaml](src/otel/semconv/meta.yaml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/meta.yaml](src/providers/cortex/meta.yaml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)

</details>



This document describes the modular package architecture of TruLens, including the meta package aggregation strategy, dependency management with Poetry, and the organization of core and extension packages. For details on specific framework integrations, see [Framework Integration Packages](#3.3). For provider-specific implementations, see [LLM Provider Packages](#3.4). For information about Snowflake-specific features, see [Snowflake Integration](#4).

## Modular Architecture Overview

TruLens employs a layered package architecture where each component is distributed as an independent package. This allows users to install only the components they need while maintaining clean dependency boundaries. All packages share a common version number and are managed within a Poetry workspace.

**Package Structure Diagram**

```mermaid
graph TB
    subgraph "Meta Package Layer"
        trulens["trulens<br/>Meta Package"]
    end
    
    subgraph "Core Layer"
        trulens-core["trulens-core<br/>Instrumentation & DB"]
        trulens-otel-semconv["trulens-otel-semconv<br/>OTEL Conventions"]
        trulens-feedback["trulens-feedback<br/>Evaluation Functions"]
        trulens-dashboard["trulens-dashboard<br/>Streamlit UI"]
    end
    
    subgraph "Framework Integration Layer"
        langchain["trulens-apps-langchain"]
        langgraph["trulens-apps-langgraph"]
        llamaindex["trulens-apps-llamaindex"]
        nemo["trulens-apps-nemo<br/>DEPRECATED"]
    end
    
    subgraph "Provider Integration Layer"
        openai["trulens-providers-openai"]
        bedrock["trulens-providers-bedrock"]
        cortex["trulens-providers-cortex"]
        huggingface["trulens-providers-huggingface"]
        litellm["trulens-providers-litellm"]
        langchain-prov["trulens-providers-langchain"]
        google["trulens-providers-google"]
    end
    
    subgraph "Connector Layer"
        snowflake["trulens-connectors-snowflake"]
    end
    
    trulens --> trulens-core
    trulens --> trulens-feedback
    trulens --> trulens-dashboard
    trulens --> trulens-otel-semconv
    
    trulens-feedback --> trulens-core
    trulens-dashboard --> trulens-core
    trulens-core --> trulens-otel-semconv
    
    langchain --> trulens-core
    langgraph --> trulens-core
    langgraph --> langchain
    llamaindex --> trulens-core
    llamaindex --> langchain
    nemo --> trulens-core
    nemo --> langchain
    
    openai --> trulens-core
    openai --> trulens-feedback
    bedrock --> trulens-core
    bedrock --> trulens-feedback
    cortex --> trulens-core
    cortex --> trulens-feedback
    huggingface --> trulens-core
    huggingface --> trulens-feedback
    litellm --> trulens-core
    litellm --> trulens-feedback
    langchain-prov --> trulens-core
    langchain-prov --> trulens-feedback
    google --> trulens-core
    
    snowflake --> trulens-core
```

Sources: [pyproject.toml:1-160](), [Diagram 2 from context]()

The dependency graph above shows that:
- All packages ultimately depend on `trulens-core`
- Provider packages additionally depend on `trulens-feedback`
- Framework integration packages may depend on other framework packages (e.g., `trulens-apps-langgraph` depends on `trulens-apps-langchain`)
- The meta package `trulens` aggregates core functionality

## Meta Package: trulens

The `trulens` meta package serves as an aggregator that pulls together the essential components for most users. It is defined in the root `pyproject.toml` and includes required dependencies plus optional dependency groups.

**Required Dependencies**

The meta package always installs:
- `trulens-core` (^2.0.0)
- `trulens-feedback` (^2.0.0)
- `trulens-dashboard` (^2.0.0) with `full` extras
- `trulens-otel-semconv` (^2.0.0)
- `trulens_eval` (^2.0.0) for backward compatibility (to be removed)

**Optional Dependency Groups**

The meta package defines Poetry dependency groups for extended functionality:

| Group | Packages Included | Purpose |
|-------|------------------|---------|
| `apps` | `trulens-apps-langchain`<br/>`trulens-apps-langgraph`<br/>`trulens-apps-llamaindex` | Framework integrations |
| `providers` | `trulens-providers-openai`<br/>`trulens-providers-bedrock`<br/>`trulens-providers-cortex`<br/>`trulens-providers-huggingface`<br/>`trulens-providers-litellm`<br/>`trulens-providers-langchain`<br/>`trulens-providers-google` | LLM provider integrations |
| `connectors` | `trulens-connectors-snowflake` | Data platform connectors |
| `snowflake` | `trulens-connectors-snowflake` | Snowflake-specific functionality |
| `dev` | `pre-commit`, `ruff`, `mypy`, `pytest-*` | Development tools |
| `docs` | `mkdocs`, `mkdocstrings`, `mkdocs-jupyter` | Documentation generation |

Sources: [pyproject.toml:29-93]()

Users can install the meta package with specific groups:

```bash
# Base installation (core + feedback + dashboard + otel-semconv)
pip install trulens

# With all providers
poetry install --with providers

# With Snowflake support
poetry install --with snowflake

# Development environment
poetry install --with dev,docs,apps,providers,connectors
```

## Poetry Workspace Structure

The repository uses Poetry workspaces to manage multiple packages in a monorepo. The root `poetry.lock` file provides unified dependency resolution across all packages.

**Workspace Layout**

```mermaid
graph TB
    root["Root pyproject.toml<br/>trulens meta package"]
    
    subgraph src["src/ directory"]
        core["core/pyproject.toml<br/>trulens-core"]
        feedback["feedback/pyproject.toml<br/>trulens-feedback"]
        dashboard["dashboard/pyproject.toml<br/>trulens-dashboard"]
        otel["otel/semconv/pyproject.toml<br/>trulens-otel-semconv"]
        
        subgraph apps["apps/"]
            langchain-app["langchain/pyproject.toml"]
            langgraph-app["langgraph/pyproject.toml"]
            llamaindex-app["llamaindex/pyproject.toml"]
            nemo-app["nemo/pyproject.toml"]
        end
        
        subgraph providers["providers/"]
            openai-prov["openai/pyproject.toml"]
            bedrock-prov["bedrock/pyproject.toml"]
            cortex-prov["cortex/pyproject.toml"]
            huggingface-prov["huggingface/pyproject.toml"]
            litellm-prov["litellm/pyproject.toml"]
            langchain-prov["langchain/pyproject.toml"]
            google-prov["google/pyproject.toml"]
        end
        
        subgraph connectors["connectors/"]
            snowflake-conn["snowflake/pyproject.toml"]
        end
    end
    
    lock["poetry.lock<br/>Unified lock file"]
    
    root --> core
    root --> feedback
    root --> dashboard
    root --> otel
    root --> langchain-app
    root --> langgraph-app
    root --> llamaindex-app
    root --> lock
```

Sources: [pyproject.toml:1-160]()

Each package directory contains:
- `pyproject.toml`: Package metadata and dependencies
- Package source code in a `trulens/` subdirectory
- Optional `meta.yaml` for Conda distribution

**Development Dependencies**

Development dependencies use `path` references with `develop = true` to enable local editable installs:

```toml
[tool.poetry.group.required.dependencies]
trulens-core = { path = "src/core", develop = true }
trulens-feedback = { path = "src/feedback", develop = true }
trulens-dashboard = { path = "src/dashboard", develop = true }
trulens-otel-semconv = { path = "src/otel/semconv", develop = true }

[tool.poetry.group.apps.dependencies]
trulens-apps-langchain = { path = "src/apps/langchain", develop = true }
trulens-apps-langgraph = { path = "src/apps/langgraph", develop = true }
trulens-apps-llamaindex = { path = "src/apps/llamaindex", develop = true }
```

This allows changes to propagate immediately during development without reinstallation.

Sources: [pyproject.toml:97-104](), [pyproject.toml:71-77]()

## Package Naming Convention

All TruLens packages follow a consistent naming pattern that maps to Python module structure:

| Package Name (PyPI) | Python Import | Purpose |
|---------------------|---------------|---------|
| `trulens-core` | `import trulens.core` | Core instrumentation and database |
| `trulens-otel-semconv` | `import trulens.otel.semconv` | OpenTelemetry semantic conventions |
| `trulens-feedback` | `import trulens.feedback` | Evaluation function implementations |
| `trulens-dashboard` | `import trulens.dashboard` | Streamlit dashboard UI |
| `trulens-apps-langchain` | `import trulens.apps.langchain` | LangChain integration |
| `trulens-apps-langgraph` | `import trulens.apps.langgraph` | LangGraph integration |
| `trulens-apps-llamaindex` | `import trulens.apps.llamaindex` | LlamaIndex integration |
| `trulens-providers-openai` | `import trulens.providers.openai` | OpenAI provider |
| `trulens-providers-bedrock` | `import trulens.providers.bedrock` | AWS Bedrock provider |
| `trulens-providers-cortex` | `import trulens.providers.cortex` | Snowflake Cortex provider |
| `trulens-providers-huggingface` | `import trulens.providers.huggingface` | HuggingFace provider |
| `trulens-providers-litellm` | `import trulens.providers.litellm` | LiteLLM provider |
| `trulens-providers-langchain` | `import trulens.providers.langchain` | LangChain models provider |
| `trulens-providers-google` | `import trulens.providers.google` | Google APIs provider |
| `trulens-connectors-snowflake` | `import trulens.connectors.snowflake` | Snowflake connector |

All packages use the `trulens` namespace, enabling a consistent import structure. Package distribution names use hyphens (`-`) while Python modules use dots (`.`).

Sources: [src/core/pyproject.toml:16-18](), [src/feedback/pyproject.toml:16-18](), [src/dashboard/pyproject.toml:16-18]()

## Version Strategy and Python Support

All packages in the TruLens ecosystem share the same version number (`2.7.0` as of this documentation). This unified versioning simplifies dependency management and ensures compatibility across packages.

**Version Constraints Table**

```mermaid
graph LR
    subgraph "Version 2.7.0"
        all["All Packages"]
    end
    
    subgraph "Python Support"
        py39["Python 3.9"]
        py310["Python 3.10"]
        py311["Python 3.11"]
        py312["Python 3.12"]
        py313["Python 3.13"]
    end
    
    subgraph "Restrictions"
        cortex["trulens-providers-cortex<br/><3.13"]
        snowflake["trulens-connectors-snowflake<br/><3.13"]
        google["trulens-providers-google<br/>>3.9"]
        dashboard["trulens-dashboard<br/>!=3.9.7"]
        meta["trulens (meta)<br/>>=3.10"]
    end
    
    all --> py39
    all --> py310
    all --> py311
    all --> py312
    
    cortex -.->|excluded| py313
    snowflake -.->|excluded| py313
    google -.->|excluded| py39
    meta -.->|excluded| py39
```

**Python Version Support by Package**

| Package | Minimum | Maximum | Notes |
|---------|---------|---------|-------|
| `trulens` (meta) | 3.10 | — | Meta package requires 3.10+ |
| `trulens-core` | 3.9 | — | Broadest compatibility |
| `trulens-otel-semconv` | 3.9 | — | |
| `trulens-feedback` | 3.9 | — | |
| `trulens-dashboard` | 3.9 | — | Excludes 3.9.7 |
| `trulens-apps-*` | 3.9 | — | |
| `trulens-providers-openai` | 3.9 | — | |
| `trulens-providers-bedrock` | 3.9 | — | |
| `trulens-providers-cortex` | 3.9 | <3.13 | Snowflake SDK limitation |
| `trulens-providers-huggingface` | 3.9 | — | |
| `trulens-providers-litellm` | 3.9 | — | |
| `trulens-providers-langchain` | 3.9 | — | |
| `trulens-providers-google` | >3.9 | — | Requires 3.10+ |
| `trulens-connectors-snowflake` | 3.9 | <3.13 | Snowflake SDK limitation |

Sources: [pyproject.toml:30](), [src/core/pyproject.toml:30](), [src/providers/cortex/pyproject.toml:30](), [src/connectors/snowflake/pyproject.toml:36]()

**Dependency Version Patterns**

TruLens uses caret (`^`) version constraints for most dependencies, which allow compatible updates:

```toml
# Core dependencies use caret constraints
trulens-core = { version = "^2.0.0" }      # Allows 2.0.0 to <3.0.0
trulens-feedback = { version = "^2.0.0" }
pydantic = "^2.4.2"                        # Allows 2.4.2 to <3.0.0
sqlalchemy = "^2.0"                        # Allows 2.0.x to <3.0.0

# External frameworks use explicit ranges
langchain = ">=1.0.0"                      # Minimum version only
langchain-core = ">=1.0.0"
openai = ">=1.52.1,<2.0.0"                # Explicit upper bound
```

Sources: [src/core/pyproject.toml:29-49](), [src/apps/langchain/pyproject.toml:36-38](), [src/providers/openai/pyproject.toml:33]()

## Core Package Dependency Chain

Each package in the core layer has specific external dependencies beyond its TruLens dependencies:

**trulens-otel-semconv Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
opentelemetry-semantic-conventions = ">=0.36b0"
```

This is the foundational package with minimal external dependencies, providing OpenTelemetry semantic conventions.

Sources: [src/otel/semconv/meta.yaml:28-30]()

**trulens-core Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-otel-semconv = { version = "^2.0.0" }
opentelemetry-api = ">=1.23.0"
opentelemetry-sdk = ">=1.23.0"
opentelemetry-proto = ">=1.23.0"
numpy = ">=1.23.0"
munch = ">=2.5.0,<5.0.0"
dill = "^0.3.8"
typing_extensions = "^4.9"
pydantic = "^2.4.2"
pandas = ">=1.0.0"
rich = "^13.6.0"
sqlalchemy = "^2.0"
alembic = "^1.8.1"
nest-asyncio = "^1.5"
python-dotenv = ">=0.21,<2.0"
requests = "^2.31"
packaging = ">=23.0"
importlib-resources = "^6.0"
wrapt = ">=1.17.0"
```

Core provides instrumentation, database abstraction, schema definitions, and serialization utilities.

Sources: [src/core/pyproject.toml:29-49]()

**trulens-feedback Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
nltk = "^3.9.1"
pydantic = "^2.4.2"
numpy = ">=1.23.0"
scikit-learn = "^1.3.0"
scipy = "^1.11.1"
requests = "^2.31"
```

Feedback implements evaluation functions and includes NLP and ML libraries.

Sources: [src/feedback/pyproject.toml:29-37]()

**trulens-dashboard Dependencies**

```toml
[tool.poetry.dependencies]
python = "^3.9,!=3.9.7"
trulens-core = { version = "^2.0.0" }
ipywidgets = ">=7.1.2"
jupyter = "^1"
pandas = ">=1.0.0"
psutil = "^5.9"
rich = "^13.6"
plotly = "^6.0.0"
streamlit = "^1.35"
traitlets = "^5.0.5"
packaging = ">=23.0"

streamlit-aggrid = { version = ">=1.0.5,<1.1.8", optional = true }

[tool.poetry.extras]
full = ["streamlit-aggrid"]
```

Dashboard provides the Streamlit UI with visualization dependencies. The `full` extra adds `streamlit-aggrid` for enhanced table display.

Sources: [src/dashboard/pyproject.toml:29-47]()

## Extension Package Patterns

Extension packages follow consistent patterns in their dependencies:

**Framework Integration Pattern**

Framework integration packages depend on:
1. `trulens-core` (^2.0.0)
2. The target framework with appropriate version constraints
3. `pydantic` for schema validation

Example for `trulens-apps-langchain`:

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
langchain = ">=1.0.0"
langchain-core = ">=1.0.0"
langchain-community = ">=0.3.0"
pydantic = "^2.4.2"
```

Sources: [src/apps/langchain/pyproject.toml:29-39]()

**Provider Integration Pattern**

Provider packages depend on:
1. `trulens-core` (^2.0.0)
2. `trulens-feedback` (^2.0.0)
3. Provider-specific SDK

Example for `trulens-providers-openai`:

```toml
[tool.poetry.dependencies]
python = "^3.9"
trulens-core = { version = "^2.0.0" }
trulens-feedback = { version = "^2.0.0" }
openai = ">=1.52.1,<2.0.0"
langchain-community = ">=0.3.29"
```

Sources: [src/providers/openai/pyproject.toml:29-34]()

**Connector Pattern**

Connector packages depend on:
1. `trulens-core` (^2.0.0)
2. Platform-specific SDKs

Example for `trulens-connectors-snowflake`:

```toml
[tool.poetry.dependencies]
python = "^3.9,<3.13"
trulens-core = { version = "^2.0.0" }
snowflake-snowpark-python = { version = "^1.18" }
snowflake-sqlalchemy = { version = "^1.6" }
```

Sources: [src/connectors/snowflake/pyproject.toml:35-39]()

## Conda Package Distribution

In addition to PyPI distribution, TruLens packages are distributed via Conda. Each package directory contains a `meta.yaml` file defining the Conda recipe.

**meta.yaml Structure Example**

```yaml
{% set name = "trulens-core" %}
{% set pyname = name.replace('-', '.') %}
{% set version = "2.7.0" %}

package:
  name: {{ name|lower }}
  version: {{ version }}

source:
  {% if environ.get('CONDA_SOURCE_USE_PATH') == '1' %}
  path: ./
  {% else %}
  url: https://pypi.io/packages/source/{{ name[0] }}/{{ name }}/{{ name.replace('-', '_') }}-{{ version }}.tar.gz
  sha256: e26f4668557268cbc14fe03c3a7bb9f7f4ea49871ea89d3f05355b085458cca3
  {% endif %}

build:
  noarch: python
  script: {{ PYTHON }} -m pip install . -vv --no-deps --no-build-isolation
  number: 0

requirements:
  host:
    - python >=3.9,<3.13
    - poetry-core <2.0.0
    - pip
  run:
    - python >=3.9,<3.13
    - trulens-otel-semconv >=2.0.0, <3.0.0
    - opentelemetry-api >=1.23.0
    # ... additional dependencies
```

Sources: [src/core/meta.yaml:1-73]()

**Conda Build Process**

The `meta.yaml` files support two build modes:
1. **Local Development**: Set `CONDA_SOURCE_USE_PATH=1` to build from local sources
2. **Release Build**: Fetch from PyPI using URL and SHA256 hash

All Conda packages are `noarch: python`, meaning they are platform-independent Python packages.

**Conda vs PyPI Dependency Differences**

Conda recipes use slightly different version constraint syntax:

| PyPI (pyproject.toml) | Conda (meta.yaml) |
|-----------------------|-------------------|
| `^2.0.0` | `>=2.0.0, <3.0.0` |
| `^1.23.0` | `>=1.23.0` |
| `>=1.0.0` | `>=1.0.0` |

Conda recipes explicitly spell out version ranges that Poetry's caret syntax implies.

Sources: [src/core/meta.yaml:28-53](), [src/feedback/meta.yaml:28-36](), [src/dashboard/meta.yaml:28-44]()

## Special Package: trulens-connectors-snowflake

The Snowflake connector package has unique packaging requirements due to server-side evaluation support. It includes pre-built ZIP files containing staged dependencies.

**Package Includes**

```toml
packages = [
  { include = "trulens" },
]
include = [
  { path = "trulens/data/snowflake_stage_zips/*.zip", format = ["sdist", "wheel"] },
]
```

The `include` directive ensures that ZIP files in `trulens/data/snowflake_stage_zips/` are bundled in both source distributions and wheels. These ZIPs contain packages needed for server-side evaluation within Snowflake stored procedures.

Sources: [src/connectors/snowflake/pyproject.toml:16-24]()

## Deprecated Package: trulens-apps-nemo

The `trulens-apps-nemo` package for NeMo Guardrails integration has been deprecated and removed from the main branch due to dependency conflicts:

```toml
# NOTE: trulens-apps-nemo has been DEPRECATED and removed from this branch
# due to incompatibility with langchain>=1.0.0
# nemoguardrails requires langchain<0.4.0 which conflicts with langgraph's requirement of langchain>=1.0.0
```

The package still exists in the repository for historical compatibility but is not included in the meta package's `apps` group. It requires `langchain<0.4.0`, which conflicts with LangGraph's requirement of `langchain>=1.0.0`.

Sources: [pyproject.toml:75-77](), [src/apps/nemo/pyproject.toml:29-41]()

## Development vs. Production Dependencies

Each package separates development dependencies into optional groups:

```toml
[tool.poetry.group.dev]
optional = true

[tool.poetry.group.dev.dependencies]
trulens-core = { path = "../core" }
trulens-feedback = { path = "../feedback" }
```

In production (PyPI/Conda), packages depend on published versions. In development, they use local path references. This is managed by the `dev` group being optional and only used during development.

The pattern ensures:
- **Development**: Local changes propagate immediately via editable installs
- **Production**: Published versions with proper version constraints

Sources: [src/providers/openai/pyproject.toml:36-38](), [src/apps/langchain/pyproject.toml:41-42]()

## Package Publication Workflow

The unified version strategy simplifies releases:

1. **Version Bump**: Update version in all `pyproject.toml` and `meta.yaml` files
2. **Lock File Update**: Run `poetry lock` to update `poetry.lock`
3. **Build Packages**: Use `poetry build` for each package
4. **Publish to PyPI**: Use `poetry publish` or `twine`
5. **Build Conda Packages**: Use `conda build` with each `meta.yaml`
6. **Publish to Conda**: Upload to Anaconda channel

The root `pyproject.toml` version serves as the source of truth for all packages.

Sources: [pyproject.toml:9](), [src/core/pyproject.toml:9](), [src/core/meta.yaml:3]()

---

# Page: Package Ecosystem and Dependencies

# Package Ecosystem and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/meta.yaml](src/apps/langchain/meta.yaml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/langgraph/meta.yaml](src/apps/langgraph/meta.yaml)
- [src/apps/langgraph/pyproject.toml](src/apps/langgraph/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/meta.yaml](src/connectors/snowflake/meta.yaml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/meta.yaml](src/core/meta.yaml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/dashboard/meta.yaml](src/dashboard/meta.yaml)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/meta.yaml](src/feedback/meta.yaml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/otel/semconv/meta.yaml](src/otel/semconv/meta.yaml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/meta.yaml](src/providers/cortex/meta.yaml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)

</details>



This page documents the full set of TruLens PyPI packages, their versions, Python compatibility, inter-package dependencies, and how the monorepo is managed with Poetry. It also covers the conda packaging artifacts (`meta.yaml`) used for Snowflake deployment.

For details on what each package's internal code provides, see [Core and Extension Packages](#3.2), [Framework Integration Packages](#3.3), [LLM Provider Packages](#3.4), and [Data Connector Packages](#3.5). For the build tooling around these packages, see [Build System and Dependencies](#7.1).

---

## Monorepo Layout

TruLens is a Python monorepo managed by [Poetry](https://python-poetry.org/). The root `pyproject.toml` defines dependency groups that reference each sub-package by local path. Sub-packages each have their own `pyproject.toml` (and optionally a `meta.yaml` for conda builds).

The source tree follows this layout:

```
src/
├── core/                     # trulens-core
├── feedback/                 # trulens-feedback
├── dashboard/                # trulens-dashboard
├── otel/semconv/             # trulens-otel-semconv
├── apps/
│   ├── langchain/            # trulens-apps-langchain
│   ├── langgraph/            # trulens-apps-langgraph
│   ├── llamaindex/           # trulens-apps-llamaindex
│   └── nemo/                 # trulens-apps-nemo (deprecated)
├── providers/
│   ├── openai/               # trulens-providers-openai
│   ├── litellm/              # trulens-providers-litellm
│   ├── bedrock/              # trulens-providers-bedrock
│   ├── huggingface/          # trulens-providers-huggingface
│   ├── langchain/            # trulens-providers-langchain
│   ├── cortex/               # trulens-providers-cortex
│   └── google/               # trulens-providers-google
├── connectors/
│   └── snowflake/            # trulens-connectors-snowflake
└── trulens_eval/             # trulens_eval (legacy, deprecated)
```

Sources: [pyproject.toml:71-103]()

---

## Package Catalog

All packages are currently at version **2.7.0**. The version is synchronized across the monorepo.

| Package | Location | Python | Notes |
|---|---|---|---|
| `trulens` | `pyproject.toml` | `^3.10` | Top-level meta-package |
| `trulens-core` | `src/core/` | `^3.9` | Core framework |
| `trulens-feedback` | `src/feedback/` | `^3.9` | Feedback/metric functions |
| `trulens-dashboard` | `src/dashboard/` | `^3.9,!=3.9.7` | Streamlit UI |
| `trulens-otel-semconv` | `src/otel/semconv/` | `^3.9` | OTel semantic conventions |
| `trulens-apps-langchain` | `src/apps/langchain/` | `^3.9` | LangChain instrumentation |
| `trulens-apps-langgraph` | `src/apps/langgraph/` | `^3.9` | LangGraph instrumentation |
| `trulens-apps-llamaindex` | `src/apps/llamaindex/` | `^3.9` | LlamaIndex instrumentation |
| `trulens-apps-nemo` | `src/apps/nemo/` | `^3.9,<3.13` | NeMo Guardrails (**deprecated**) |
| `trulens-providers-openai` | `src/providers/openai/` | `^3.9` | OpenAI LLM provider |
| `trulens-providers-litellm` | `src/providers/litellm/` | `^3.9` | LiteLLM provider |
| `trulens-providers-bedrock` | `src/providers/bedrock/` | `^3.9` | AWS Bedrock provider |
| `trulens-providers-huggingface` | `src/providers/huggingface/` | `^3.9` | HuggingFace provider |
| `trulens-providers-langchain` | `src/providers/langchain/` | `^3.9` | LangChain LLM provider |
| `trulens-providers-cortex` | `src/providers/cortex/` | `^3.9,<3.13` | Snowflake Cortex provider |
| `trulens-providers-google` | `src/providers/google/` | `>3.9` | Google provider |
| `trulens-connectors-snowflake` | `src/connectors/snowflake/` | `^3.9,<3.13` | Snowflake DB connector |
| `trulens_eval` | `src/trulens_eval/` | — | Legacy (**deprecated**) |

Sources: [pyproject.toml:29-103](), [src/core/pyproject.toml:29-49](), [src/feedback/pyproject.toml:29-38](), [src/dashboard/pyproject.toml:29-47](), [src/providers/cortex/pyproject.toml:29-37](), [src/connectors/snowflake/pyproject.toml:35-40]()

---

## Inter-Package Dependency Graph

The following diagram maps each TruLens package to the other TruLens packages it depends on (third-party dependencies excluded).

**TruLens package dependency graph**

```mermaid
graph TD
    trulens["trulens (meta)"]
    core["trulens-core"]
    feedback["trulens-feedback"]
    dashboard["trulens-dashboard"]
    semconv["trulens-otel-semconv"]
    langchain_app["trulens-apps-langchain"]
    langgraph_app["trulens-apps-langgraph"]
    llama_app["trulens-apps-llamaindex"]
    nemo_app["trulens-apps-nemo (deprecated)"]
    openai_p["trulens-providers-openai"]
    litellm_p["trulens-providers-litellm"]
    bedrock_p["trulens-providers-bedrock"]
    hf_p["trulens-providers-huggingface"]
    langchain_p["trulens-providers-langchain"]
    cortex_p["trulens-providers-cortex"]
    snowflake_c["trulens-connectors-snowflake"]

    trulens --> core
    trulens --> feedback
    trulens --> dashboard
    trulens --> semconv

    core --> semconv

    feedback --> core
    dashboard --> core

    langchain_app --> core
    langgraph_app --> core
    langgraph_app --> langchain_app
    llama_app --> core
    llama_app --> langchain_app
    nemo_app --> core
    nemo_app --> langchain_app

    openai_p --> core
    openai_p --> feedback
    litellm_p --> core
    litellm_p --> feedback
    bedrock_p --> core
    bedrock_p --> feedback
    hf_p --> core
    hf_p --> feedback
    langchain_p --> core
    langchain_p --> feedback
    cortex_p --> core
    cortex_p --> feedback

    snowflake_c --> core
```

Sources: [pyproject.toml:29-38](), [src/core/pyproject.toml:31](), [src/feedback/pyproject.toml:31](), [src/dashboard/pyproject.toml:31](), [src/apps/langchain/pyproject.toml:31-39](), [src/apps/langgraph/pyproject.toml:34-35](), [src/apps/llamaindex/pyproject.toml:31-32](), [src/apps/nemo/pyproject.toml:31-32](), [src/providers/openai/pyproject.toml:31-32](), [src/providers/litellm/pyproject.toml:31-32](), [src/providers/bedrock/pyproject.toml:31-32](), [src/providers/huggingface/pyproject.toml:31-32](), [src/providers/langchain/pyproject.toml:31-32](), [src/providers/cortex/pyproject.toml:31-32](), [src/connectors/snowflake/pyproject.toml:37]()

---

## Third-Party Dependencies by Package

### `trulens-core`

| Dependency | Version Constraint | Purpose |
|---|---|---|
| `trulens-otel-semconv` | `^2.0.0` | OTel span attribute constants |
| `opentelemetry-api` | `>=1.23.0` | OTel instrumentation API |
| `opentelemetry-sdk` | `>=1.23.0` | OTel SDK |
| `opentelemetry-proto` | `>=1.23.0` | OTel protobuf serialization |
| `pydantic` | `^2.4.2` | Data model validation |
| `sqlalchemy` | `^2.0` | ORM / database abstraction |
| `alembic` | `^1.8.1` | Database migrations |
| `pandas` | `>=1.0.0` | Data manipulation |
| `numpy` | `>=1.23.0` | Numeric operations |
| `rich` | `^13.6.0` | Terminal output formatting |
| `dill` | `^0.3.8` | Extended object serialization |
| `munch` | `>=2.5.0,<5.0.0` | Attribute-style dict access |
| `wrapt` | `>=1.17.0` | Function wrapping/decoration |
| `nest-asyncio` | `^1.5` | Nested event loop support |
| `python-dotenv` | `>=0.21,<2.0` | `.env` file loading |
| `requests` | `^2.31` | HTTP client |
| `packaging` | `>=23.0` | Package version parsing |
| `importlib-resources` | `^6.0` | Resource file access |
| `typing_extensions` | `^4.9` | Backported typing features |

Sources: [src/core/pyproject.toml:29-49](), [src/core/meta.yaml:28-52]()

### `trulens-feedback`

| Dependency | Version Constraint |
|---|---|
| `trulens-core` | `^2.0.0` |
| `nltk` | `^3.9.1` |
| `pydantic` | `^2.4.2` |
| `numpy` | `>=1.23.0` |
| `scikit-learn` | `^1.3.0` |
| `scipy` | `^1.11.1` |
| `requests` | `^2.31` |

Sources: [src/feedback/pyproject.toml:29-38](), [src/feedback/meta.yaml:28-36]()

### `trulens-dashboard`

| Dependency | Version Constraint | Notes |
|---|---|---|
| `trulens-core` | `^2.0.0` | |
| `streamlit` | `^1.35` | |
| `plotly` | `^6.0.0` | |
| `pandas` | `>=1.0.0` | |
| `rich` | `^13.6` | |
| `jupyter` | `^1` | |
| `ipywidgets` | `>=7.1.2` | |
| `traitlets` | `^5.0.5` | |
| `psutil` | `^5.9` | |
| `streamlit-aggrid` | `>=1.0.5,<1.1.8` | Optional (`full` extra) |

Sources: [src/dashboard/pyproject.toml:29-47](), [src/dashboard/meta.yaml:28-45]()

### `trulens-otel-semconv`

| Dependency | Version Constraint |
|---|---|
| `opentelemetry-semantic-conventions` | `>=0.36b0` |

Sources: [src/otel/semconv/meta.yaml:28-30]()

### `trulens-providers-cortex`

| Dependency | Version Constraint |
|---|---|
| `trulens-core` | `^2.0.0` |
| `trulens-feedback` | `^2.0.0` |
| `snowflake-connector-python` | `^3.15` |
| `snowflake-ml-python` | `^1.7.2` |
| `snowflake-snowpark-python` | `^1.18.0` |
| `packaging` | `>=23.0` |

Sources: [src/providers/cortex/pyproject.toml:29-37](), [src/providers/cortex/meta.yaml:28-36]()

### `trulens-connectors-snowflake`

| Dependency | Version Constraint |
|---|---|
| `trulens-core` | `^2.0.0` |
| `snowflake-snowpark-python` | `^1.18` |
| `snowflake-sqlalchemy` | `^1.6` |

Sources: [src/connectors/snowflake/pyproject.toml:35-40](), [src/connectors/snowflake/meta.yaml:28-32]()

---

## Poetry Monorepo Management

The root `pyproject.toml` defines the installable `trulens` meta-package and several Poetry dependency groups used during development. These groups bind each sub-package from a local path using `develop = true`, which causes Poetry to install them in editable mode.

**Root-level Poetry dependency groups**

| Group | Packages |
|---|---|
| `required` | `trulens-core`, `trulens-feedback`, `trulens-dashboard`, `trulens-otel-semconv`, `trulens_eval` |
| `apps` | `trulens-apps-langchain`, `trulens-apps-langgraph`, `trulens-apps-llamaindex` |
| `providers` | `trulens-providers-bedrock`, `trulens-providers-langchain`, `trulens-providers-cortex`, `trulens-providers-huggingface`, `trulens-providers-openai`, `trulens-providers-litellm`, `trulens-providers-google` |
| `connectors` / `snowflake` | `trulens-connectors-snowflake` |
| `dev` | `pre-commit`, `ruff`, `mypy`, `build`, `twine`, `pytest-asyncio`, `pytest-xdist` |
| `docs` | `mkdocs`, `mkdocstrings`, `mkdocs-material`, and related plugins |
| `benchmark` | `trulens-benchmark` |
| `hotspots` | `trulens-hotspots` |

Each sub-package's own `pyproject.toml` uses a `[tool.poetry.group.dev.dependencies]` block to override path-based installs during local development. For example, `src/core/pyproject.toml` references `trulens-otel-semconv` via `path = "../otel/semconv"` in its dev group [src/core/pyproject.toml:66-67]().

The resolved dependency lockfile is `poetry.lock` at the repository root.

Sources: [pyproject.toml:40-103](), [src/core/pyproject.toml:63-67]()

---

## Conda Packaging (`meta.yaml`)

Every published TruLens package ships a `meta.yaml` file alongside its `pyproject.toml`. These files are used by `conda build` to produce conda packages, primarily for Snowflake deployment scenarios.

Key conventions in every `meta.yaml`:

- `build.noarch: python` — platform-independent wheels.
- `build.script` — installs via `pip install . --no-deps --no-build-isolation`.
- `requirements.host` — build-time Python and `poetry-core <2.0.0`.
- `requirements.run` — runtime deps with explicit `>=` / `<` version pinning (more conservative than `pyproject.toml` `^` ranges).
- `requirements.run_constrained` — soft constraints for optional deps (`tqdm`, `openai`, `httpx`).
- `test.imports` — smoke-test import after install.
- `test.commands` — verifies `pip check` and `__version__` attribute.

**Comparison of version pinning styles**

| Context | Style | Example |
|---|---|---|
| `pyproject.toml` (poetry) | Caret ranges (`^`) | `pydantic = "^2.4.2"` |
| `meta.yaml` (conda) | Explicit range | `pydantic >=2.4.2,<3.0.0` |

Both express the same semantic constraint; `^2.4.2` in Poetry is equivalent to `>=2.4.2,<3.0.0`.

Sources: [src/core/meta.yaml:1-73](), [src/feedback/meta.yaml:1-56](), [src/dashboard/meta.yaml:1-65](), [src/otel/semconv/meta.yaml:1-51](), [src/providers/cortex/meta.yaml:1-55](), [src/connectors/snowflake/meta.yaml:1-52]()

---

## Python Version Compatibility Summary

Most packages support Python 3.9+. Packages with Snowflake dependencies are capped below 3.13 due to upstream Snowflake library constraints.

**Python version constraint diagram**

```mermaid
graph LR
    py39["Python 3.9"]
    py310["Python 3.10"]
    py311["Python 3.11"]
    py312["Python 3.12"]
    py313["Python 3.13+"]

    core["trulens-core\ntrulens-feedback\ntrulens-dashboard\ntrulens-otel-semconv\ntrulens-apps-*\ntrulens-providers-openai\ntrulens-providers-litellm\ntrulens-providers-bedrock\ntrulens-providers-huggingface\ntrulens-providers-langchain"]

    snowflake_group["trulens-connectors-snowflake\ntrulens-providers-cortex\ntrulens-apps-nemo"]

    meta["trulens (meta)"]

    py39 --> core
    py310 --> core
    py311 --> core
    py312 --> core
    py313 --> core

    py39 --> snowflake_group
    py310 --> snowflake_group
    py311 --> snowflake_group
    py312 --> snowflake_group

    py310 --> meta
    py311 --> meta
    py312 --> meta
    py313 --> meta
```

| Constraint | Packages |
|---|---|
| `^3.9` (3.9–any) | `trulens-core`, `trulens-feedback`, `trulens-apps-langchain`, `trulens-apps-langgraph`, `trulens-apps-llamaindex`, `trulens-providers-openai`, `trulens-providers-litellm`, `trulens-providers-bedrock`, `trulens-providers-huggingface`, `trulens-providers-langchain` |
| `^3.9,<3.13` (3.9–3.12) | `trulens-providers-cortex`, `trulens-connectors-snowflake`, `trulens-apps-nemo` |
| `^3.10` (3.10–any) | `trulens` (meta-package) |
| `^3.9,!=3.9.7` | `trulens-dashboard` |

Sources: [src/core/pyproject.toml:29](), [src/dashboard/pyproject.toml:30](), [src/providers/cortex/pyproject.toml:30](), [src/connectors/snowflake/pyproject.toml:36](), [src/apps/nemo/pyproject.toml:30](), [pyproject.toml:30]()

---

## The `trulens` Meta-Package

The root `pyproject.toml` defines a meta-package named `trulens` that bundles the four core packages as direct dependencies. It exists to simplify installation for users who want the full default experience without selecting individual packages.

```
trulens ^2.0.0
  ├── trulens-core ^2.0.0
  ├── trulens-feedback ^2.0.0
  ├── trulens-dashboard ^2.0.0 [full]
  ├── trulens-otel-semconv ^2.0.0
  └── trulens_eval ^2.0.0  (deprecated, to be removed)
```

The `full` extra on `trulens-dashboard` pulls in `streamlit-aggrid` [src/dashboard/pyproject.toml:42-47]().

`trulens_eval` is listed as a dependency only to maintain backwards compatibility during its deprecation period and will be removed in a future release [pyproject.toml:37-38]().

Sources: [pyproject.toml:29-38]()

---

# Page: Core and Extension Packages

# Core and Extension Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/meta.yaml](src/apps/langchain/meta.yaml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/langgraph/meta.yaml](src/apps/langgraph/meta.yaml)
- [src/apps/langgraph/pyproject.toml](src/apps/langgraph/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/meta.yaml](src/connectors/snowflake/meta.yaml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/meta.yaml](src/core/meta.yaml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/dashboard/meta.yaml](src/dashboard/meta.yaml)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/meta.yaml](src/feedback/meta.yaml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/otel/semconv/meta.yaml](src/otel/semconv/meta.yaml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/meta.yaml](src/providers/cortex/meta.yaml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)

</details>



This page documents the four foundational packages that form the base of the TruLens system: `trulens-core`, `trulens-otel-semconv`, `trulens-feedback`, and `trulens-dashboard`. These packages provide instrumentation, schema definitions, evaluation capabilities, and visualization interfaces that all other TruLens packages depend on. For information about framework integrations (LangChain, LlamaIndex, etc.), see [Framework Integration Packages](#3.3). For LLM provider packages, see [LLM Provider Packages](#3.4). For the overall package ecosystem and dependency management, see [Package Ecosystem and Dependencies](#3.1).

## Package Architecture Overview

The core packages form a layered dependency hierarchy with `trulens-otel-semconv` at the foundation and `trulens-dashboard` at the top.

### Core Package Dependency Structure

```mermaid
graph TB
    OtelSem["trulens-otel-semconv<br/>OpenTelemetry semantic conventions"]
    Core["trulens-core<br/>Instrumentation, Schema, DB"]
    Feedback["trulens-feedback<br/>Evaluation functions"]
    Dashboard["trulens-dashboard<br/>Streamlit UI"]
    
    Meta["trulens<br/>Meta package aggregator"]
    
    Core --> OtelSem
    Feedback --> Core
    Dashboard --> Core
    
    Meta --> Core
    Meta --> OtelSem
    Meta --> Feedback
    Meta --> Dashboard
    
    AppsLangChain["trulens-apps-langchain"]
    AppsLlamaIndex["trulens-apps-llamaindex"]
    ProvidersOpenAI["trulens-providers-openai"]
    ProvidersCortex["trulens-providers-cortex"]
    
    AppsLangChain -.->|depends on| Core
    AppsLlamaIndex -.->|depends on| Core
    ProvidersOpenAI -.->|depends on| Core
    ProvidersOpenAI -.->|depends on| Feedback
    ProvidersCortex -.->|depends on| Core
    ProvidersCortex -.->|depends on| Feedback
```

**Sources:** [pyproject.toml:1-160](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/dashboard/pyproject.toml:1-51]()

### Package Locations and Build Configuration

| Package | Source Path | PyPI Name | Conda Name | Build System |
|---------|-------------|-----------|------------|--------------|
| Core | `src/core/` | `trulens-core` | `trulens-core` | Poetry |
| OTEL Semconv | `src/otel/semconv/` | `trulens-otel-semconv` | `trulens-otel-semconv` | Poetry |
| Feedback | `src/feedback/` | `trulens-feedback` | `trulens-feedback` | Poetry |
| Dashboard | `src/dashboard/` | `trulens-dashboard` | `trulens-dashboard` | Poetry |
| Meta | `_trulens/` | `trulens` | N/A | Poetry |

**Sources:** [pyproject.toml:1-160](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/dashboard/pyproject.toml:1-51]()

## trulens-otel-semconv

The `trulens-otel-semconv` package provides OpenTelemetry semantic conventions specific to TruLens. It is the only package with no internal TruLens dependencies, depending solely on the upstream `opentelemetry-semantic-conventions` package.

### Purpose and Contents

This package defines standardized span attributes and event names that TruLens uses throughout its instrumentation system. By isolating these definitions, the package ensures consistency across all TruLens components when recording telemetry data.

### Dependencies

```python
# From src/otel/semconv/meta.yaml
run:
  - python >=3.9,<3.13
  - opentelemetry-semantic-conventions >=0.36b0
```

The package has minimal dependencies, requiring only Python 3.9-3.12 and the upstream OpenTelemetry semantic conventions library.

**Sources:** [src/otel/semconv/meta.yaml:1-51]()

## trulens-core

The `trulens-core` package is the foundational package providing instrumentation, data persistence, schema definitions, and session management. All other TruLens packages depend on `trulens-core`.

### Core Components

```mermaid
graph TB
    subgraph "trulens.core"
        Session["TruSession<br/>trulens/core/session.py"]
        Instrument["@instrument decorator<br/>trulens/core/instruments.py"]
        DBConnector["DBConnector<br/>trulens/core/database/connector/"]
        Schema["Schema classes<br/>trulens/core/schema/"]
        App["App/TruBasicApp<br/>trulens/core/app.py"]
        Span["Span utilities<br/>trulens/otel/"]
    end
    
    Session --> DBConnector
    Session --> App
    App --> Instrument
    Instrument --> Span
    Span --> Schema
```

### Key Dependencies

The package has substantial dependencies covering instrumentation, data handling, and persistence:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `trulens-otel-semconv` | `^2.0.0` | OTEL semantic conventions |
| `opentelemetry-api` | `>=1.23.0` | OTEL tracing API |
| `opentelemetry-sdk` | `>=1.23.0` | OTEL SDK implementation |
| `opentelemetry-proto` | `>=1.23.0` | Protobuf definitions |
| `pydantic` | `^2.4.2` | Schema validation |
| `sqlalchemy` | `^2.0` | Database ORM |
| `alembic` | `^1.8.1` | Database migrations |
| `pandas` | `>=1.0.0` | Data manipulation |
| `numpy` | `>=1.23.0` | Numerical operations |
| `munch` | `>=2.5.0,<5.0.0` | Dictionary access utilities |
| `dill` | `^0.3.8` | Advanced serialization |
| `requests` | `^2.31` | HTTP client |
| `wrapt` | `>=1.17.0` | Decorator utilities |

**Sources:** [src/core/pyproject.toml:29-49](), [src/core/meta.yaml:23-53]()

### Optional Dependencies

The core package defines optional dependency groups to avoid forcing heavyweight dependencies on all users:

```python
# From src/core/pyproject.toml
[tool.poetry.group.tqdm]
optional = true

[tool.poetry.group.tqdm.dependencies]
tqdm = { version = ">=4.2.0", optional = true }

[tool.poetry.group.feedback]
optional = true

[tool.poetry.group.feedback.dependencies]
trulens-feedback = { version = "^2.0.0", optional = true }
```

The `tqdm` group adds progress bar support, while the `feedback` group creates a circular reference allowing core to optionally use feedback functionality when installed.

**Sources:** [src/core/pyproject.toml:51-62]()

## trulens-feedback

The `trulens-feedback` package implements evaluation functions for LLM application assessment. It depends on `trulens-core` and adds machine learning libraries for text analysis.

### Purpose and Components

This package provides:
- Base feedback function implementations
- Text similarity metrics using embeddings
- NLP utilities for groundedness and relevance evaluation
- Provider abstraction layer for LLM-based evaluations

### Dependencies

```python
# From src/feedback/pyproject.toml
python = "^3.9"
trulens-core = { version = "^2.0.0" }
nltk = "^3.9.1"
pydantic = "^2.4.2"
numpy = ">=1.23.0"
scikit-learn = "^1.3.0"
scipy = "^1.11.1"
requests = "^2.31"
```

The package adds scientific computing and NLP libraries on top of the core foundation:

| Dependency | Purpose |
|------------|---------|
| `nltk` | Natural language processing toolkit |
| `scikit-learn` | Machine learning metrics (cosine similarity, etc.) |
| `scipy` | Scientific computing utilities |
| `numpy` | Numerical array operations |

**Sources:** [src/feedback/pyproject.toml:29-38](), [src/feedback/meta.yaml:23-37]()

### Relationship to Provider Packages

While `trulens-feedback` provides the base evaluation framework, actual LLM provider implementations live in separate packages (e.g., `trulens-providers-openai`, `trulens-providers-cortex`) that depend on both `trulens-core` and `trulens-feedback`. This separation allows users to install only the providers they need.

**Sources:** [src/providers/openai/pyproject.toml:29-35](), [src/providers/cortex/pyproject.toml:29-36]()

## trulens-dashboard

The `trulens-dashboard` package provides the Streamlit-based web interface for exploring evaluation results, viewing traces, and analyzing application behavior.

### Dashboard Components

```mermaid
graph TB
    subgraph "trulens.dashboard"
        Leaderboard["trulens_leaderboard<br/>trulens/dashboard/pages/"]
        Records["trulens_feedback<br/>Record viewer"]
        Traces["trulens_trace<br/>Trace visualization"]
        
        AppUtils["Streamlit utilities<br/>trulens/dashboard/streamlit/"]
        Display["Display components<br/>trulens/dashboard/display/"]
    end
    
    subgraph "Dependencies"
        Streamlit["streamlit ^1.35"]
        Plotly["plotly ^6.0.0"]
        IPyWidgets["ipywidgets >=7.1.2"]
    end
    
    Leaderboard --> AppUtils
    Records --> AppUtils
    Traces --> AppUtils
    AppUtils --> Display
    
    AppUtils --> Streamlit
    Display --> Plotly
    Display --> IPyWidgets
```

### Core Dependencies

```python
# From src/dashboard/pyproject.toml
python = "^3.9,!=3.9.7"
trulens-core = { version = "^2.0.0" }
ipywidgets = ">=7.1.2"
jupyter = "^1"
pandas = ">=1.0.0"
psutil = "^5.9"
rich = "^13.6"
plotly = "^6.0.0"
streamlit = "^1.35"
traitlets = "^5.0.5"
packaging = ">=23.0"
```

| Dependency | Purpose |
|------------|---------|
| `streamlit` | Web application framework |
| `plotly` | Interactive plotting |
| `ipywidgets` | Jupyter notebook widgets |
| `psutil` | System resource monitoring |
| `rich` | Terminal formatting (shared with core) |

**Note:** Python 3.9.7 is explicitly excluded due to a known bug in that release.

**Sources:** [src/dashboard/pyproject.toml:29-41](), [src/dashboard/meta.yaml:23-44]()

### Optional Dependencies

The dashboard package defines an optional `full` extra that includes additional visualization components:

```python
# From src/dashboard/pyproject.toml
streamlit-aggrid = { version = ">=1.0.5,<1.1.8", optional = true }

[tool.poetry.extras]
full = [
  "streamlit-aggrid",
]
```

The `streamlit-aggrid` component provides advanced grid/table functionality for the dashboard UI. Users can install the full dashboard with `pip install trulens-dashboard[full]`.

**Sources:** [src/dashboard/pyproject.toml:42-47]()

## The trulens Meta Package

The `trulens` meta package serves as a convenience aggregator that installs all core packages and provides a unified entry point for users.

### Meta Package Structure

```mermaid
graph TB
    subgraph "pyproject.toml"
        Meta["trulens meta package<br/>version: 2.7.0"]
    end
    
    subgraph "Required Dependencies"
        Core["trulens-core ^2.0.0"]
        Feedback["trulens-feedback ^2.0.0"]
        Dashboard["trulens-dashboard ^2.0.0<br/>extras: [full]"]
        OtelSem["trulens-otel-semconv ^2.0.0"]
        Eval["trulens_eval ^2.0.0<br/>(deprecated)"]
    end
    
    subgraph "Optional Groups"
        Apps["apps group<br/>langchain, langgraph, llamaindex"]
        Providers["providers group<br/>openai, bedrock, cortex, etc."]
        Connectors["connectors group<br/>snowflake"]
    end
    
    Meta --> Core
    Meta --> Feedback
    Meta --> Dashboard
    Meta --> OtelSem
    Meta --> Eval
    
    Meta -.->|optional| Apps
    Meta -.->|optional| Providers
    Meta -.->|optional| Connectors
```

### Package Location

Unlike other packages that live in `src/`, the meta package is assembled from `_trulens/`:

```toml
# From pyproject.toml
packages = [
  { from = "_trulens", include = "trulens" },
]
```

This directory contains only the aggregation logic, not implementation code.

**Sources:** [pyproject.toml:16-18]()

### Required Dependencies

The meta package always installs these four core packages:

```toml
# From pyproject.toml
[tool.poetry.dependencies]
python = "^3.10"
trulens-core = { version = "^2.0.0" }
trulens-feedback = { version = "^2.0.0" }
trulens-dashboard = { version = "^2.0.0", extras = [
  "full",
] }
trulens-otel-semconv = { version = "^2.0.0" }
# Remove after deprecation period:
trulens_eval = { version = "^2.0.0" }
```

Note that:
- The meta package requires Python 3.10+ (more restrictive than individual packages which support 3.9+)
- Dashboard is installed with the `full` extra, including `streamlit-aggrid`
- `trulens_eval` is included for backward compatibility during deprecation

**Sources:** [pyproject.toml:29-38]()

### Optional Dependency Groups

The meta package defines several optional groups that users can install selectively:

```toml
# From pyproject.toml
[tool.poetry.group.apps.dependencies]
trulens-apps-langchain = { path = "src/apps/langchain", develop = true }
trulens-apps-langgraph = { path = "src/apps/langgraph", develop = true }
trulens-apps-llamaindex = { path = "src/apps/llamaindex", develop = true }

[tool.poetry.group.providers.dependencies]
trulens-providers-bedrock = { path = "src/providers/bedrock", develop = true }
trulens-providers-langchain = { path = "src/providers/langchain", develop = true }
trulens-providers-cortex = { path = "src/providers/cortex", develop = true, python = "<3.13" }
trulens-providers-huggingface = { path = "src/providers/huggingface", develop = true }
trulens-providers-openai = { path = "src/providers/openai", develop = true }
trulens-providers-litellm = { path = "src/providers/litellm", develop = true }
trulens-providers-google = { path = "src/providers/google", develop = true, python = ">3.9" }

[tool.poetry.group.connectors.dependencies]
trulens-connectors-snowflake = { path = "src/connectors/snowflake", develop = true, python = "<3.13" }
```

These groups are used during development. End users typically install extension packages explicitly rather than through Poetry groups.

**Sources:** [pyproject.toml:71-89]()

### Development-Specific Groups

The meta package also defines development and documentation groups:

```toml
# From pyproject.toml
[tool.poetry.group.dev.dependencies]
pre-commit = "^3.5"
ruff = ">=0.5"
mypy = "^1.11"
build = "^1.2"
twine = "^5.1"
codespell = "^2.3"
pytest-asyncio = "^0.21.0"
pytest-xdist = "^3.6"

[tool.poetry.group.docs.dependencies]
mkdocs = ">=1.6"
mkdocstrings-python = "^1.10"
mkdocstrings = ">=0.26.1"
mkdocs-material = "^9.5"
# ... additional doc dependencies
```

These groups are not installed with the package; they are used only in the development workspace.

**Sources:** [pyproject.toml:43-70]()

## Version Coordination

All packages in the TruLens ecosystem use synchronized version numbers to ensure compatibility.

### Version Specification Pattern

| Package Type | Version Declaration | Dependency Range |
|--------------|---------------------|------------------|
| Core packages | `version = "2.7.0"` | N/A (no TruLens deps) |
| Extension packages | `version = "2.7.0"` | `^2.0.0` (core deps) |
| Meta package | `version = "2.7.0"` | `^2.0.0` (all deps) |

The caret (`^`) operator in dependency specifications allows minor version updates while preventing breaking changes. For example, `^2.0.0` matches `>=2.0.0,<3.0.0`.

### Build Configuration Files

Each package maintains three configuration files for version coordination:

1. **pyproject.toml** - Poetry build configuration with full dependency specification
2. **meta.yaml** - Conda build configuration for Snowflake/Anaconda distribution
3. **__init__.py** - Python module with `__version__` attribute

The version string must be kept synchronized across all three files. Build automation enforces this consistency.

**Example from trulens-core:**

```toml
# src/core/pyproject.toml
[tool.poetry]
name = "trulens-core"
version = "2.7.0"
```

```yaml
# src/core/meta.yaml
{% set version = "2.7.0" %}
```

**Sources:** [src/core/pyproject.toml:8-9](), [src/core/meta.yaml:3](), [src/feedback/pyproject.toml:8-9](), [src/dashboard/pyproject.toml:8-9](), [pyproject.toml:8-9]()

### Python Version Support Matrix

Different packages have different Python version requirements based on their dependencies:

| Package | Python Versions | Reason for Restriction |
|---------|----------------|------------------------|
| `trulens-core` | `>=3.9,<3.13` | Base requirement |
| `trulens-feedback` | `>=3.9` | No upper limit |
| `trulens-dashboard` | `>=3.9,!=3.9.7` | 3.9.7 has known bugs |
| `trulens-providers-cortex` | `>=3.9,<3.13` | Snowflake SDK limitation |
| `trulens-connectors-snowflake` | `>=3.9,<3.13` | Snowflake SDK limitation |
| `trulens` (meta) | `^3.10` | More conservative requirement |

The meta package uses Python 3.10+ as a baseline to ensure a stable, well-tested environment for users installing all components together.

**Sources:** [src/core/pyproject.toml:30](), [src/feedback/pyproject.toml:30](), [src/dashboard/pyproject.toml:30](), [src/providers/cortex/pyproject.toml:30](), [src/connectors/snowflake/pyproject.toml:36](), [pyproject.toml:30]()

---

# Page: Framework Integration Packages

# Framework Integration Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/meta.yaml](src/apps/langchain/meta.yaml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/langgraph/meta.yaml](src/apps/langgraph/meta.yaml)
- [src/apps/langgraph/pyproject.toml](src/apps/langgraph/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/meta.yaml](src/connectors/snowflake/meta.yaml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/meta.yaml](src/core/meta.yaml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/dashboard/meta.yaml](src/dashboard/meta.yaml)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/meta.yaml](src/feedback/meta.yaml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/otel/semconv/meta.yaml](src/otel/semconv/meta.yaml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/meta.yaml](src/providers/cortex/meta.yaml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)

</details>



This page covers the four framework integration packages that bridge TruLens instrumentation with specific LLM application frameworks: `trulens-apps-langchain`, `trulens-apps-llamaindex`, `trulens-apps-langgraph`, and `trulens-apps-nemo`. These packages define which framework classes and methods are intercepted, how spans are typed, and what public recorder classes (`TruChain`, `TruLlama`, `TruGraph`) the user interacts with.

For details on the core instrumentation mechanism (`Instrument`, `InstrumentedMethod`, OTEL span generation), see [2.2](). For the provider packages that evaluate LLM outputs, see [3.4](). For the advanced LangGraph multi-agent features, see [6.5]().

---

## Package Overview

Each integration package pairs an `Instrument` subclass (defining *what* to hook) with a `Tru*` recorder class (the user-facing wrapper).

| Package | Instrument Class | Recorder Class | Key Framework Deps |
|---|---|---|---|
| `trulens-apps-langchain` | `LangChainInstrument` | `TruChain` | `langchain`, `langchain-core` |
| `trulens-apps-llamaindex` | `LlamaInstrument` | `TruLlama` | `llama-index-core` |
| `trulens-apps-langgraph` | `LangGraphInstrument` | `TruGraph` | `langgraph`, `trulens-apps-langchain` |
| `trulens-apps-nemo` | *(NeMo-specific)* | `TruRails` | `nemoguardrails` |

---

## Package Dependency Graph

**Figure: Integration package dependency graph**

```mermaid
graph TD
    tlcore["trulens-core"]
    tllangchain["trulens-apps-langchain"]
    tllanggraph["trulens-apps-langgraph"]
    tlllamaindex["trulens-apps-llamaindex"]
    tlnemo["trulens-apps-nemo"]

    langchain["langchain / langchain-core"]
    langgraph["langgraph"]
    llamaindex["llama-index-core"]
    nemo["nemoguardrails"]

    tllangchain --> tlcore
    tllangchain --> langchain
    tllanggraph --> tlcore
    tllanggraph --> tllangchain
    tllanggraph --> langgraph
    tlllamaindex --> tlcore
    tlllamaindex --> llamaindex
    tlllamaindex --> langchain
    tlnemo --> tlcore
    tlnemo --> nemo
```

Sources: [src/apps/langchain/meta.yaml](), [src/apps/langgraph/pyproject.toml](), [src/apps/langgraph/meta.yaml]()

---

## trulens-apps-langchain

### What It Provides

- `LangChainInstrument` — specifies which LangChain modules, classes, and methods to intercept
- `TruChain` — user-facing context manager / recorder that wraps a LangChain `Runnable`
- `guardrails.WithFeedbackFilterDocuments` — a `BaseRetriever` subclass that filters retrieved documents using a feedback function at retrieval time

### `LangChainInstrument`

Defined in [src/apps/langchain/trulens/apps/langchain/tru_chain.py:255-300](), `LangChainInstrument` extends `core_instruments.Instrument` and configures three nested `Default` constants:

| Constant | Type | Content |
|---|---|---|
| `Default.MODULES` | `set[str]` | `"langchain"`, `"langchain_core"`, `"langchain_community"`, `"langchain_mcp_adapters"`, `"langgraph"` |
| `Default.CLASSES` | `lambda → set[type]` | All major LangChain base classes (see table below) |
| `Default.METHODS()` | `staticmethod → List[InstrumentedMethod]` | Per-method hooks with span type assignment |

**Classes targeted for instrumentation:**

| Class | Role |
|---|---|
| `RunnableSerializable`, `Runnable` | Generic chain steps |
| `BaseLanguageModel`, `BaseLLM`, `BaseChatModel` | LLM calls → `GENERATION` spans |
| `BaseRetriever`, `VectorStore`, `VectorStoreRetriever` | Retrieval → `RETRIEVAL` spans |
| `BaseTool`, `StructuredTool` | Tool calls → `TOOL` spans |
| `BasePromptTemplate` | Prompt formatting |
| `BaseMemory`, `BaseChatMemory`, `BaseChatMessageHistory` | Memory management |
| `BaseSingleActionAgent`, `BaseMultiActionAgent`, `AgentExecutor` | Agent execution |
| `Pregel` *(from langgraph)* | Underlying graph engine |
| `MultiServerMCPClient` *(optional)* | MCP tool server adapter |
| `WithFeedbackFilterDocuments` | TruLens guardrail retriever |

**Method-to-span-type mapping (selected):**

| Method(s) | Class | Span Type |
|---|---|---|
| `invoke`, `ainvoke`, `stream`, `astream` | `BaseLanguageModel`, `BaseChatModel` | `GENERATION` |
| `invoke`, `ainvoke`, `stream`, `astream` | `Runnable` | *(default)* |
| `similarity_search`, `asimilarity_search` | `VectorStore` | `RETRIEVAL` |
| `_get_relevant_documents`, `get_relevant_documents` | `BaseRetriever` | `RETRIEVAL` |
| `_run`, `_arun` | `BaseTool` | `TOOL` |
| `invoke`, `ainvoke`, `stream`, `astream`, `stream_mode` | `Pregel` | *(default)* |
| `get_tools` | `MultiServerMCPClient` | `MCP` |

Sources: [src/apps/langchain/trulens/apps/langchain/tru_chain.py:255-520]()

---

## trulens-apps-llamaindex

### What It Provides

- `LlamaInstrument` — extends `LangChainInstrument` to add LlamaIndex-specific classes and methods
- `TruLlama` — user-facing recorder for LlamaIndex query engines and chat engines
- `WithFeedbackFilterNodes` — a `BaseRetriever` subclass that filters retrieved nodes using a feedback function

### `LlamaInstrument`

Defined in [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:293-425](), `LlamaInstrument` is additive: its `Default.MODULES`, `Default.CLASSES`, and `Default.METHODS()` all union or extend the LangChain equivalents, since LlamaIndex uses LangChain internally.

```
LlamaInstrument.Default.MODULES  =  {"llama_index.", "llama_hub."} ∪ LangChainInstrument.Default.MODULES
LlamaInstrument.Default.CLASSES  =  {llama_index classes...} ∪ LangChainInstrument.Default.CLASSES()
LlamaInstrument.Default.METHODS  =  LangChainInstrument.Default.METHODS() + [llama-specific methods]
```

**Additional classes targeted:**

| Class | Role |
|---|---|
| `BaseQueryEngine`, `QueryEngineComponent` | Query execution |
| `BaseChatEngine` | Chat sessions |
| `BaseRetriever`, `RetrieverComponent` | Retrieval |
| `BaseSynthesizer`, `Refine` | Response synthesis |
| `BaseLLM`, `BaseLLMPredictor`, `LLMPredictor` | LLM calls |
| `BaseEmbedding` | Embedding computation |
| `BaseNodePostprocessor` | Reranking → `RERANKER` spans |
| `VectorStore`, `BaseIndex` | Vector storage |
| `BaseTool`, `AsyncBaseTool` | Tool calls |
| `NodeParser`, `BaseQuestionGenerator` | Preprocessing |
| `BaseMemory` | Memory management |
| `WithFeedbackFilterNodes` | TruLens guardrail retriever |

**Additional methods (selected):**

| Method(s) | Class | Span Type |
|---|---|---|
| `chat`, `achat`, `stream_chat`, `astream_chat`, `complete`, `acomplete` | `BaseLLM`, `BaseChatEngine` | *(default)* |
| `query`, `aquery`, `synthesize`, `asynthesize` | `BaseQueryEngine` | *(default)* |
| `retrieve`, `_retrieve`, `_aretrieve` | `BaseQueryEngine`, `BaseRetriever`, `WithFeedbackFilterNodes` | `RETRIEVAL` |
| `_postprocess_nodes`, `postprocess_nodes` | `BaseNodePostprocessor` | `RERANKER` |

The `_retrieval_span()` helper [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:146-185]() extracts `QUERY_TEXT` and `RETRIEVED_CONTEXTS` attributes by inspecting `QueryBundle` kwargs and `NodeWithScore` return values.

The `_reranker_span()` helper [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:188-290]() extracts input/output ranks, context texts, scores, and model name for reranker spans.

Sources: [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:1-430]()

---

## trulens-apps-langgraph

### What It Provides

- `LangGraphInstrument` — hooks into `Pregel`, `StateGraph`, `Command`, `ToolNode`
- `TruGraph` — recorder that extends `TruChain` and adds LangGraph-specific instrumentation
- `inline_evaluation` — decorator for real-time span-level feedback injection into agent state

This package depends on `trulens-apps-langchain` and re-uses its full instrumentation stack. The relationship is:

**Figure: TruGraph class hierarchy and instrumentation layering**

```mermaid
classDiagram
    class "core_app.App" {
    }
    class "TruChain" {
        +LangChainInstrument
    }
    class "TruGraph" {
        +LangGraphInstrument
        +_is_instrumented: ClassVar[bool]
        +_register_toolnode_tools()
        +_extract_latest_message_content()
        +_build_state_attributes()
    }
    class "LangChainInstrument" {
        +Default.MODULES
        +Default.CLASSES
        +Default.METHODS()
    }
    class "LangGraphInstrument" {
        +Default.MODULES
        +Default.CLASSES
        +Default.METHODS
    }
    "core_app.App" <|-- "TruChain"
    "TruChain" <|-- "TruGraph"
    "LangChainInstrument" <|-- "LangGraphInstrument"
```

Sources: [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:124-210](), [src/apps/langchain/trulens/apps/langchain/tru_chain.py:255-300]()

### `LangGraphInstrument`

Defined at [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:124-207]():

| Constant | Content |
|---|---|
| `Default.MODULES` | `{"langgraph", "langchain_mcp_adapters"}` |
| `Default.CLASSES` | `{Pregel, StateGraph, Command, ToolNode, StructuredTool}` |
| `Default.METHODS` | Fixed list (see below) |

**Method hooks:**

| Method | Class | Span Type | Notes |
|---|---|---|---|
| `invoke`, `ainvoke` | `ToolNode` | `GRAPH_NODE` | Sets `graph_node.name = "tools"` |
| `get_tools` | *(module-filtered)* | `MCP` | |
| `call_tool`, `acall_tool` | *(module-filtered)* | `MCP` | |
| `__init__` | `ToolNode` | `UNKNOWN` | Calls `_register_toolnode_tools` to populate MCP registry |

### `TruGraph`

`TruGraph` [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:210-323]() extends `TruChain` and applies class-level instrumentation for LangGraph primitives:

- **`Pregel` methods** (`invoke`, `ainvoke`, `stream`, `astream`) are instrumented at the class level when `TruGraph` is imported, not at the instance level. This ensures coverage regardless of where a compiled graph is embedded.
- **`TaskFunction.__call__`** (or `_TaskFunction.__call__` in newer LangGraph versions) is also instrumented at class level to capture `@task`-decorated functions.
- **`StateGraph`** is included for logging/debugging of uncompiled graphs.

The `app` argument to `TruGraph` may be:
- A compiled `Pregel` graph
- An uncompiled `StateGraph` (auto-compiled)
- Any custom class that internally uses LangGraph workflows

State attributes are extracted via `_build_state_attributes()` [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:357-388](), which reads `messages[-1].content` if available, or serializes the full state dict as a fallback.

A global MCP server registry (`_mcp_server_registry`, `_mcp_tool_to_server_map`) tracks server-to-tool mappings for MCP span attribution [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:82-110]().

### `inline_evaluation`

Defined in [src/apps/langgraph/trulens/apps/langgraph/inline_evaluations.py:18-171](), `inline_evaluation` is a decorator that runs a `Metric`/`Feedback` function at span-end time and injects the result as a `SystemMessage` into the agent's LangGraph state.

**Usage pattern:**
```
@inline_evaluation(my_metric, emit_spans=True)
@instrument(...)
def my_node(state: MessagesState) -> MessagesState: ...
```

**Execution flow:**

```mermaid
sequenceDiagram
    participant "Agent Node" as node
    participant "Span" as span
    participant "span_end_callback" as cb
    participant "Feedback Function" as ff
    participant "Agent State" as state

    node->>span: "executes (wrapped by @instrument)"
    span->>cb: "on span end"
    cb->>cb: "extract selector-matching attributes"
    cb->>ff: "_call_feedback_function(...)"
    ff-->>cb: "FeedbackResult"
    cb->>state: "append SystemMessage([Inline Evaluation Result])"
```

The `span_end_callback` uses each selector in `feedback.selectors` to match span attributes, then calls `_call_feedback_function` from `trulens.feedback.computer`. The `emit_spans` flag controls whether the evaluation itself produces a child OTEL span.

Sources: [src/apps/langgraph/trulens/apps/langgraph/inline_evaluations.py:1-171]()

---

## trulens-apps-nemo

`trulens-apps-nemo` provides `TruRails`, a recorder for NeMo Guardrails applications. It follows the same pattern as the other integration packages — an `Instrument` subclass targeting NeMo's internal classes, and a `TruRails` wrapper for user-facing recording.

Source files are not included in the current reference material; refer to `src/apps/nemo/` in the repository for the implementation.

---

## Instrumentation Class Hierarchy

**Figure: Full Instrument subclass tree with key file locations**

```mermaid
classDiagram
    class "Instrument[trulens.core.instruments]" {
        +include_modules: set
        +include_classes: set
        +include_methods: List[InstrumentedMethod]
        +instrument_object()
        +instrument_class()
    }
    class "LangChainInstrument[trulens.apps.langchain.tru_chain]" {
        +Default.MODULES: set
        +Default.CLASSES: lambda
        +Default.METHODS(): staticmethod
    }
    class "LlamaInstrument[trulens.apps.llamaindex.tru_llama]" {
        +Default.MODULES: set
        +Default.CLASSES: lambda
        +Default.METHODS(): staticmethod
    }
    class "LangGraphInstrument[trulens.apps.langgraph.tru_graph]" {
        +Default.MODULES: set
        +Default.CLASSES: lambda
        +Default.METHODS: list
    }

    "Instrument[trulens.core.instruments]" <|-- "LangChainInstrument[trulens.apps.langchain.tru_chain]"
    "Instrument[trulens.core.instruments]" <|-- "LlamaInstrument[trulens.apps.llamaindex.tru_llama]"
    "LangChainInstrument[trulens.apps.langchain.tru_chain]" <|-- "LangGraphInstrument[trulens.apps.langgraph.tru_graph]"
```

Sources: [src/apps/langchain/trulens/apps/langchain/tru_chain.py:255-300](), [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:293-332](), [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:124-207]()

---

## Span Type Assignment Summary

Each integration package maps framework-specific operations to TruLens OTEL span types from `SpanAttributes.SpanType`:

| Span Type | LangChain | LlamaIndex | LangGraph |
|---|---|---|---|
| `GENERATION` | `BaseLanguageModel.invoke/stream` | Inherited + `BaseLLM.chat/complete` | Inherited |
| `RETRIEVAL` | `BaseRetriever.*_documents`, `VectorStore.similarity_search` | `BaseRetriever.retrieve`, `BaseQueryEngine.retrieve` | Inherited |
| `RERANKER` | — | `BaseNodePostprocessor.*postprocess_nodes` | Inherited |
| `TOOL` | `BaseTool._run/_arun` | Inherited + `BaseTool.__call__` | Inherited + `ToolNode.invoke` as `GRAPH_NODE` |
| `GRAPH_NODE` | — | — | `ToolNode.invoke/ainvoke`, Pregel-level nodes |
| `MCP` | `MultiServerMCPClient.get_tools` | — | `get_tools`, `call_tool`, `acall_tool` |
| `EVAL` | — | — | `inline_evaluation` child spans |

Sources: [src/apps/langchain/trulens/apps/langchain/tru_chain.py:305-530](), [src/apps/llamaindex/trulens/apps/llamaindex/tru_llama.py:334-430](), [src/apps/langgraph/trulens/apps/langgraph/tru_graph.py:151-198](), [src/apps/langgraph/trulens/apps/langgraph/inline_evaluations.py:58-81]()

---

# Page: LLM Provider Packages

# LLM Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/dummy_example.ipynb](examples/experimental/dummy_example.ipynb)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/core/trulens/core/feedback/endpoint.py](src/core/trulens/core/feedback/endpoint.py)
- [src/core/trulens/core/schema/record.py](src/core/trulens/core/schema/record.py)
- [src/core/trulens/core/utils/containers.py](src/core/trulens/core/utils/containers.py)
- [src/core/trulens/core/utils/json.py](src/core/trulens/core/utils/json.py)
- [src/core/trulens/core/utils/serial.py](src/core/trulens/core/utils/serial.py)
- [src/core/trulens/core/utils/text.py](src/core/trulens/core/utils/text.py)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/feedback/trulens/feedback/dummy/endpoint.py](src/feedback/trulens/feedback/dummy/endpoint.py)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/bedrock/trulens/providers/bedrock/endpoint.py](src/providers/bedrock/trulens/providers/bedrock/endpoint.py)
- [src/providers/bedrock/trulens/providers/bedrock/provider.py](src/providers/bedrock/trulens/providers/bedrock/provider.py)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json](src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json)
- [src/providers/cortex/trulens/providers/cortex/endpoint.py](src/providers/cortex/trulens/providers/cortex/endpoint.py)
- [src/providers/cortex/trulens/providers/cortex/provider.py](src/providers/cortex/trulens/providers/cortex/provider.py)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/huggingface/trulens/providers/huggingface/endpoint.py](src/providers/huggingface/trulens/providers/huggingface/endpoint.py)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/langchain/trulens/providers/langchain/endpoint.py](src/providers/langchain/trulens/providers/langchain/endpoint.py)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/litellm/trulens/providers/litellm/endpoint.py](src/providers/litellm/trulens/providers/litellm/endpoint.py)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)
- [src/providers/openai/trulens/providers/openai/endpoint.py](src/providers/openai/trulens/providers/openai/endpoint.py)
- [src/trulens_eval/trulens_eval/feedback/prompts.py](src/trulens_eval/trulens_eval/feedback/prompts.py)
- [tests/unit/test_none_model_name.py](tests/unit/test_none_model_name.py)
- [tests/unit/test_serial_repr.py](tests/unit/test_serial_repr.py)

</details>



## Purpose and Scope

This document describes the LLM provider packages in TruLens, which enable the feedback evaluation system to interface with various LLM APIs and services. Provider packages implement standardized abstractions for making LLM calls, tracking costs, and handling provider-specific response formats. These packages are essential for executing feedback functions that rely on LLM-based evaluation.

For information about how providers are used in feedback function definitions, see [Feedback and Metric Evaluation System](#2.1). For details on the core abstractions that providers extend, see [Core and Extension Packages](#3.2).

## Overview

TruLens supports multiple LLM providers through a modular package architecture. Each provider package (`trulens-providers-*`) implements two key abstractions:

- **LLMProvider**: High-level interface for feedback functions, providing methods like `generate_score()` and `generate_score_and_reasons()`
- **Endpoint**: Low-level interface for API instrumentation, cost tracking, and rate limiting

All provider packages depend on `trulens-core` and `trulens-feedback`, creating a consistent interface across different LLM backends.

Sources: [pyproject.toml:79-86](), [src/core/trulens/core/feedback/endpoint.py:115-190]()

## Provider Package Ecosystem

### Available Providers

```mermaid
graph TB
    subgraph "Core Dependencies"
        CorePkg["trulens-core"]
        FeedbackPkg["trulens-feedback"]
    end
    
    subgraph "Provider Packages"
        OpenAIPkg["trulens-providers-openai<br/>openai >= 1.52.1<br/>langchain-community >= 0.3.29"]
        BedrockPkg["trulens-providers-bedrock<br/>boto3 ^1.33<br/>botocore ^1.33"]
        CortexPkg["trulens-providers-cortex<br/>snowflake-ml-python ^1.7.2<br/>snowflake-snowpark-python ^1.18.0"]
        HuggingFacePkg["trulens-providers-huggingface<br/>torch ^2.1.2<br/>transformers ^4.38.1"]
        LiteLLMPkg["trulens-providers-litellm<br/>litellm ^1.25"]
        LangChainProvPkg["trulens-providers-langchain<br/>langchain-core >= 1.0.0"]
        GooglePkg["trulens-providers-google<br/>python > 3.9"]
    end
    
    OpenAIPkg --> CorePkg
    OpenAIPkg --> FeedbackPkg
    BedrockPkg --> CorePkg
    BedrockPkg --> FeedbackPkg
    CortexPkg --> CorePkg
    CortexPkg --> FeedbackPkg
    HuggingFacePkg --> CorePkg
    HuggingFacePkg --> FeedbackPkg
    LiteLLMPkg --> CorePkg
    LiteLLMPkg --> FeedbackPkg
    LangChainProvPkg --> CorePkg
    LangChainProvPkg --> FeedbackPkg
    GooglePkg --> CorePkg
```

**Provider Package Dependencies and Constraints**

Sources: [pyproject.toml:79-86](), [src/providers/openai/pyproject.toml:29-34](), [src/providers/bedrock/pyproject.toml:29-34](), [src/providers/cortex/pyproject.toml:29-36](), [src/providers/huggingface/pyproject.toml:29-38](), [src/providers/litellm/pyproject.toml:29-33](), [src/providers/langchain/pyproject.toml:29-33]()

| Package | Key Dependencies | Python Version | Special Constraints |
|---------|-----------------|----------------|---------------------|
| `trulens-providers-openai` | `openai>=1.52.1`, `langchain-community>=0.3.29` | `^3.9` | Supports both OpenAI and Azure OpenAI |
| `trulens-providers-bedrock` | `boto3^1.33`, `botocore^1.33` | `^3.9` | AWS credentials required |
| `trulens-providers-cortex` | `snowflake-ml-python^1.7.2`, `snowflake-snowpark-python^1.18.0` | `^3.9,<3.13` | Requires active Snowflake session |
| `trulens-providers-huggingface` | `torch^2.1.2`, `transformers^4.38.1,!=4.57.0` | `^3.9` | Large model dependencies |
| `trulens-providers-litellm` | `litellm^1.25` | `^3.9` | Proxy for multiple providers |
| `trulens-providers-langchain` | `langchain-core>=1.0.0` | `^3.9` | Wraps LangChain models |
| `trulens-providers-google` | Google API packages | `>3.9` | Google credentials required |

Sources: [src/providers/openai/pyproject.toml:1-39](), [src/providers/bedrock/pyproject.toml:1-39](), [src/providers/cortex/pyproject.toml:1-41](), [src/providers/huggingface/pyproject.toml:1-43](), [src/providers/litellm/pyproject.toml:1-38](), [src/providers/langchain/pyproject.toml:1-38]()

## Architecture

### Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        LLMProvider["LLMProvider<br/>(trulens.feedback.llm_provider)"]
        Endpoint["Endpoint<br/>(trulens.core.feedback.endpoint)"]
        EndpointCallback["EndpointCallback<br/>(trulens.core.feedback.endpoint)"]
    end
    
    subgraph "OpenAI Implementation"
        OpenAIProvider["OpenAI<br/>(trulens.providers.openai.provider)"]
        OpenAIEndpoint["OpenAIEndpoint<br/>(trulens.providers.openai.endpoint)"]
        OpenAICallback["OpenAICallback<br/>(trulens.providers.openai.endpoint)"]
        OpenAIClient["OpenAIClient<br/>(wrapper for openai.OpenAI)"]
        OpenAICostComputer["OpenAICostComputer<br/>(static response handler)"]
    end
    
    subgraph "Bedrock Implementation"
        BedrockProvider["Bedrock<br/>(trulens.providers.bedrock.provider)"]
        BedrockEndpoint["BedrockEndpoint<br/>(trulens.providers.bedrock.endpoint)"]
        BedrockCallback["BedrockCallback<br/>(trulens.providers.bedrock.endpoint)"]
    end
    
    subgraph "Cortex Implementation"
        CortexProvider["Cortex<br/>(trulens.providers.cortex.provider)"]
        CortexEndpoint["CortexEndpoint<br/>(trulens.providers.cortex.endpoint)"]
        CortexCallback["CortexCallback<br/>(trulens.providers.cortex.endpoint)"]
        CortexCostComputer["CortexCostComputer<br/>(static response handler)"]
    end
    
    subgraph "HuggingFace Implementation"
        HuggingfaceEndpoint["HuggingfaceEndpoint<br/>(trulens.providers.huggingface.endpoint)"]
        HuggingfaceCallback["HuggingfaceCallback<br/>(trulens.providers.huggingface.endpoint)"]
    end
    
    subgraph "LiteLLM Implementation"
        LiteLLMEndpoint["LiteLLMEndpoint<br/>(trulens.providers.litellm.endpoint)"]
        LiteLLMCallback["LiteLLMCallback<br/>(trulens.providers.litellm.endpoint)"]
        LiteLLMCostComputer["LiteLLMCostComputer<br/>(static response handler)"]
    end
    
    subgraph "LangChain Implementation"
        LangchainEndpoint["LangchainEndpoint<br/>(trulens.providers.langchain.endpoint)"]
        LangchainCallback["LangchainCallback<br/>(trulens.providers.langchain.endpoint)"]
    end
    
    OpenAIProvider -.->|implements| LLMProvider
    BedrockProvider -.->|implements| LLMProvider
    CortexProvider -.->|implements| LLMProvider
    
    OpenAIEndpoint -.->|extends| Endpoint
    BedrockEndpoint -.->|extends| Endpoint
    CortexEndpoint -.->|extends| Endpoint
    HuggingfaceEndpoint -.->|extends| Endpoint
    LiteLLMEndpoint -.->|extends| Endpoint
    LangchainEndpoint -.->|extends| Endpoint
    
    OpenAICallback -.->|extends| EndpointCallback
    BedrockCallback -.->|extends| EndpointCallback
    CortexCallback -.->|extends| EndpointCallback
    HuggingfaceCallback -.->|extends| EndpointCallback
    LiteLLMCallback -.->|extends| EndpointCallback
    LangchainCallback -.->|extends| EndpointCallback
    
    OpenAIProvider --> OpenAIEndpoint
    BedrockProvider --> BedrockEndpoint
    CortexProvider --> CortexEndpoint
    
    OpenAIEndpoint --> OpenAIClient
    OpenAIEndpoint --> OpenAICallback
    BedrockEndpoint --> BedrockCallback
    CortexEndpoint --> CortexCallback
    HuggingfaceEndpoint --> HuggingfaceCallback
    LiteLLMEndpoint --> LiteLLMCallback
    LangchainEndpoint --> LangchainCallback
```

**Provider Class Hierarchy and Relationships**

Sources: [src/core/trulens/core/feedback/endpoint.py:115-276](), [src/providers/openai/trulens/providers/openai/endpoint.py:373-437](), [src/providers/bedrock/trulens/providers/bedrock/endpoint.py:124-197](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-183]()

### Two-Layer Architecture

Provider packages implement a two-layer architecture:

1. **Provider Layer** (`LLMProvider` subclasses): High-level API used by feedback functions
   - Located in `trulens/providers/{name}/provider.py`
   - Implements `_create_chat_completion()` for LLM calls
   - Provides convenience methods like `generate_score()`, `generate_score_and_reasons()`
   - Holds reference to corresponding `Endpoint` instance

2. **Endpoint Layer** (`Endpoint` subclasses): Low-level instrumentation and tracking
   - Located in `trulens/providers/{name}/endpoint.py`
   - Instruments provider-specific API methods for cost tracking
   - Manages rate limiting via `Pace` instances
   - Handles retries and error recovery
   - Delegates cost computation to `EndpointCallback` instances

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:21-139](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-183](), [src/providers/bedrock/trulens/providers/bedrock/provider.py:12-56]()

## Provider Implementations

### OpenAI Provider

The OpenAI provider supports both OpenAI and Azure OpenAI APIs.

**Key Components:**
- **Provider Class**: Uses `openai.OpenAI` client wrapped in `OpenAIClient` for serializability [src/providers/openai/trulens/providers/openai/endpoint.py:195-301]()
- **Endpoint**: Instruments `create` methods in `openai.resources.*` and `openai.resources.chat.*` [src/providers/openai/trulens/providers/openai/endpoint.py:438-447]()
- **Cost Tracking**: Uses `langchain_community.callbacks.openai_info.OpenAICallbackHandler` for cost computation [src/providers/openai/trulens/providers/openai/endpoint.py:303-363]()
- **Special Handling**: 
  - Handles streaming responses via `openai.Stream` and `openai.AsyncStream` [src/providers/openai/trulens/providers/openai/endpoint.py:499-523]()
  - Gracefully handles `None` model names (Azure OpenAI case) [src/providers/openai/trulens/providers/openai/endpoint.py:463-466]()
  - Supports Response API when available [src/providers/openai/trulens/providers/openai/endpoint.py:72-109]()

**Cost Computer**: `OpenAICostComputer.handle_response()` processes responses and extracts cost attributes including reasoning tokens [src/providers/openai/trulens/providers/openai/endpoint.py:116-161]()

Sources: [src/providers/openai/trulens/providers/openai/endpoint.py:373-580](), [src/providers/openai/pyproject.toml:29-35]()

### Bedrock Provider

AWS Bedrock provider supporting multiple model families.

**Key Components:**
- **Provider Class**: `Bedrock` with model-specific prompt formatting [src/providers/bedrock/trulens/providers/bedrock/provider.py:12-56]()
- **Supported Models**: Amazon Titan, Anthropic Claude, Cohere, AI21, Mistral, Meta Llama [src/providers/bedrock/trulens/providers/bedrock/provider.py:78-138]()
- **Endpoint**: Instruments `botocore_client.ClientCreator._create_api_method` to catch dynamically created methods [src/providers/bedrock/trulens/providers/bedrock/endpoint.py:165-175]()
- **Target Methods**: `invoke_model` and `invoke_model_with_response_stream` [src/providers/bedrock/trulens/providers/bedrock/endpoint.py:173-174]()

**Cost Tracking**: Extracts token counts from response headers (`x-amzn-bedrock-input-token-count`, `x-amzn-bedrock-output-token-count`) and streaming metrics [src/providers/bedrock/trulens/providers/bedrock/endpoint.py:18-122]()

Sources: [src/providers/bedrock/trulens/providers/bedrock/provider.py:1-236](), [src/providers/bedrock/trulens/providers/bedrock/endpoint.py:124-197]()

### Cortex Provider

Snowflake Cortex provider for in-warehouse evaluation.

**Key Components:**
- **Provider Class**: `Cortex` uses `snowflake.cortex.complete()` function [src/providers/cortex/trulens/providers/cortex/provider.py:21-139]()
- **Session Management**: Auto-detects active Snowpark session or uses `DEFAULT_SNOWPARK_SESSION` [src/providers/cortex/trulens/providers/cortex/provider.py:113-136]()
- **Model Selection**: Defaults to `llama3.1-8b` [src/providers/cortex/trulens/providers/cortex/provider.py:27]()
- **Structured Output**: Supports Pydantic response formats when `snowflake-ml-python>=1.8.0` [src/providers/cortex/trulens/providers/cortex/provider.py:151-161]()

**Cost Tracking**:
- Currency: Snowflake credits (not USD) [src/providers/cortex/trulens/providers/cortex/endpoint.py:46]()
- Cost Configuration: JSON file mapping models to credit costs per 1M tokens [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()
- Instrumentation: Instruments `snowflake.cortex._sse_client.SSEClient.events` to capture streaming usage [src/providers/cortex/trulens/providers/cortex/endpoint.py:143]()

**Cost Computer**: `CortexCostComputer.handle_response()` parses server-sent events for usage information [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57]()

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:1-248](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-183](), [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()

### HuggingFace Provider

Provider for HuggingFace Inference API (free tier).

**Key Components:**
- **Endpoint Only**: No high-level provider class (used primarily for embeddings/classification) [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:37-129]()
- **Instrumentation**: Instruments `requests.post` for calls to `https://api-inference.huggingface.co` [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:54]()
- **API Key**: Uses `HUGGINGFACE_API_KEY` environment variable [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:49-50]()

**Special Handling**:
- Model loading delays: Automatically waits when API returns `estimated_time` [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:108-112]()
- Overloaded API: Retries with exponential backoff when `error: "overloaded"` [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:118-121]()

Sources: [src/providers/huggingface/trulens/providers/huggingface/endpoint.py:1-129](), [src/providers/huggingface/pyproject.toml:29-42]()

### LiteLLM Provider

Proxy provider supporting 100+ LLM APIs through LiteLLM.

**Key Components:**
- **Endpoint**: Instruments `litellm.completion` [src/providers/litellm/trulens/providers/litellm/endpoint.py:94]()
- **Provider Detection**: `litellm_provider` parameter prevents double-counting costs when wrapping OpenAI/Bedrock [src/providers/litellm/trulens/providers/litellm/endpoint.py:46-48, 69-77]()
- **Cost Computation**: Uses `litellm.completion_cost()` for providers other than OpenAI [src/providers/litellm/trulens/providers/litellm/endpoint.py:73-77]()

**Cost Computer**: `LiteLLMCostComputer.handle_response()` extracts usage from response and delegates to `completion_cost()` [src/providers/litellm/trulens/providers/litellm/endpoint.py:18-31]()

Sources: [src/providers/litellm/trulens/providers/litellm/endpoint.py:1-116](), [src/providers/litellm/pyproject.toml:29-37]()

### LangChain Provider

Provider wrapping LangChain LLM/ChatModel instances.

**Key Components:**
- **Endpoint**: Takes `BaseLLM` or `BaseChatModel` as constructor argument [src/providers/langchain/trulens/providers/langchain/endpoint.py:42-55]()
- **Validation**: Cannot be validated in Pydantic v2 due to LangChain using Pydantic v1 [src/providers/langchain/trulens/providers/langchain/endpoint.py:25-28]()
- **Serialization**: Limited serialization support for DEFERRED mode [src/providers/langchain/trulens/providers/langchain/endpoint.py:47-50]()

Sources: [src/providers/langchain/trulens/providers/langchain/endpoint.py:1-56](), [src/providers/langchain/pyproject.toml:29-37]()

## Cost Tracking Architecture

### Instrumentation and Callback Flow

```mermaid
sequenceDiagram
    participant FB as "Feedback Function"
    participant Prov as "Provider<br/>(e.g., Cortex)"
    participant EP as "Endpoint<br/>(e.g., CortexEndpoint)"
    participant API as "Instrumented API<br/>(e.g., snowflake.cortex.complete)"
    participant CB as "Callback<br/>(e.g., CortexCallback)"
    participant CC as "CostComputer<br/>(static handler)"
    
    FB->>Prov: generate_score(prompt)
    Prov->>EP: run_in_pace(func, **kwargs)
    EP->>EP: pace_me() - rate limiting
    EP->>API: complete(model, prompt, ...)
    Note over EP,API: API method wrapped by<br/>Endpoint.wrap_function()
    API->>API: Execute actual API call
    API-->>EP: response (e.g., SSE stream)
    EP->>CB: handle_generation(response)
    CB->>CB: Extract usage from response
    CB->>CB: Update self.cost attributes
    
    alt OTEL Tracing Enabled
        EP->>CC: handle_response(response)
        CC->>CC: Parse response for cost
        CC-->>EP: SpanAttributes dict
        EP->>EP: Attach to current span
    end
    
    EP-->>Prov: response
    Prov->>Prov: Parse score from response
    Prov-->>FB: score (float)
    
    FB->>EP: Get endpoint.global_callback.cost
    EP-->>FB: Cost object with totals
```

**Cost Tracking Flow Through Provider Layers**

Sources: [src/core/trulens/core/feedback/endpoint.py:306-343](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:145-183](), [src/providers/openai/trulens/providers/openai/endpoint.py:449-471]()

### Cost Data Structure

Cost information is tracked in `trulens.core.schema.base.Cost` objects with provider-specific fields:

```python
# Core fields (all providers)
cost.n_requests               # Total API requests
cost.n_successful_requests    # Successful requests
cost.n_tokens                 # Total tokens
cost.n_prompt_tokens          # Input tokens
cost.n_completion_tokens      # Output tokens

# Provider-specific fields
cost.cost                     # Numeric cost
cost.cost_currency            # "USD" or "Snowflake credits"
cost.n_reasoning_tokens       # OpenAI o1 models
cost.n_cortex_guardrails_tokens  # Cortex guardrails
cost.n_stream_chunks          # Streaming responses
cost.n_classes                # HuggingFace classification
cost.n_embeddings             # Embedding requests
```

Each `Endpoint` has two callback instances:
1. **`global_callback`**: Tracks all costs for this endpoint across all calls [src/core/trulens/core/feedback/endpoint.py:211-219]()
2. **Per-call callback**: Passed to `handle_wrapped_call()` for individual request tracking [src/core/trulens/core/feedback/endpoint.py:449-455]()

Sources: [src/core/trulens/core/schema/base.py:43-106](), [src/core/trulens/core/feedback/endpoint.py:66-113]()

### Method Instrumentation

Endpoints use three instrumentation patterns:

1. **Module Method**: Instrument all module-level functions matching a name [src/core/trulens/core/feedback/endpoint.py:357-370]()
2. **Class Method**: Instrument specific class methods [src/core/trulens/core/feedback/endpoint.py:372-406]()
3. **Class Wrapper**: Instrument method factories that produce methods [src/core/trulens/core/feedback/endpoint.py:427-474]()

Example (OpenAI):
```python
# In OpenAIEndpoint.__init__():
self._instrument_module_members(openai, "create")      # Pattern 1
self._instrument_module_members(resources, "create")   # Pattern 1
self._instrument_module_members(chat, "create")        # Pattern 1
```

Instrumented methods are wrapped to call `handle_wrapped_call()` which dispatches to callbacks.

Sources: [src/providers/openai/trulens/providers/openai/endpoint.py:438-447](), [src/core/trulens/core/feedback/endpoint.py:357-500]()

## Integration with Feedback System

### Provider Registration

Providers are registered in `Endpoint.ENDPOINT_SETUPS` for automatic cost tracking:

```python
ENDPOINT_SETUPS = [
    EndpointSetup(
        arg_flag="with_openai",
        module_name="trulens.providers.openai.endpoint",
        class_name="OpenAIEndpoint",
    ),
    EndpointSetup(
        arg_flag="with_hugs",
        module_name="trulens.providers.huggingface.endpoint",
        class_name="HuggingfaceEndpoint",
    ),
    # ... (Bedrock, LiteLLM, Cortex, etc.)
]
```

The `Endpoint.track_all_costs()` method dynamically imports and instruments registered endpoints [src/core/trulens/core/feedback/endpoint.py:502-650]()

Sources: [src/core/trulens/core/feedback/endpoint.py:140-171](), [src/core/trulens/core/feedback/endpoint.py:502-650]()

### Usage in Feedback Functions

```mermaid
graph LR
    subgraph "Feedback Definition"
        FeedbackDef["Feedback<br/>definition"]
        MetricDef["Metric<br/>implementation"]
    end
    
    subgraph "Provider Usage"
        ProviderInst["Provider instance<br/>(e.g., Cortex())"]
        ProviderMethod["Provider method<br/>(e.g., relevance())"]
    end
    
    subgraph "Execution"
        Selector["Selector<br/>(extracts args)"]
        Endpoint["Endpoint<br/>(rate limits, retries)"]
        APICall["LLM API call<br/>(instrumented)"]
        Response["Response<br/>(score + reasoning)"]
    end
    
    subgraph "Cost Tracking"
        Callback["EndpointCallback<br/>(per-call)"]
        GlobalCallback["global_callback<br/>(cumulative)"]
        CostObj["Cost object"]
    end
    
    FeedbackDef --> MetricDef
    MetricDef --> ProviderInst
    ProviderInst --> ProviderMethod
    
    ProviderMethod --> Selector
    Selector --> Endpoint
    Endpoint --> APICall
    APICall --> Response
    
    APICall --> Callback
    Callback --> GlobalCallback
    GlobalCallback --> CostObj
    
    Response --> FeedbackDef
```

**Provider Integration in Feedback Evaluation Pipeline**

Typical usage pattern:
```python
from trulens.providers.cortex import Cortex
from trulens.core import Feedback, Select

# Initialize provider
cortex_provider = Cortex(snowpark_session=session, model_engine="llama3.1-8b")

# Define feedback using provider method
feedback = Feedback(
    cortex_provider.relevance,  # Provider method
    name="Answer Relevance"
).on_input_output()  # Selectors for arguments

# Provider internally:
# 1. Gets selectors to extract args from record
# 2. Constructs prompts using templates
# 3. Calls endpoint.run_in_pace(self._create_chat_completion, ...)
# 4. Endpoint instruments API call for cost tracking
# 5. Parses response and returns score
```

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:140-217](), [src/core/trulens/core/feedback/endpoint.py:306-343]()

### Dual Cost Tracking Modes

Providers support two cost tracking approaches:

1. **Legacy Mode** (via `EndpointCallback`):
   - Callback accumulates costs in `Cost` objects
   - Retrieved via `endpoint.global_callback.cost`
   - Used for dashboard aggregation
   - Sources: [src/core/trulens/core/feedback/endpoint.py:66-113]()

2. **OTEL Mode** (via `CostComputer` static handlers):
   - Static `handle_response()` methods return cost dicts
   - Attached as span attributes to OTEL traces
   - Used for distributed tracing and Snowflake ingestion
   - Sources: [src/providers/openai/trulens/providers/openai/endpoint.py:116-193](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57](), [src/providers/litellm/trulens/providers/litellm/endpoint.py:18-31]()

Example OTEL attributes:
```python
{
    SpanAttributes.COST.MODEL: "gpt-4o",
    SpanAttributes.COST.COST: 0.0234,
    SpanAttributes.COST.CURRENCY: "USD",
    SpanAttributes.COST.NUM_TOKENS: 1500,
    SpanAttributes.COST.NUM_PROMPT_TOKENS: 1000,
    SpanAttributes.COST.NUM_COMPLETION_TOKENS: 500,
}
```

Sources: [src/providers/openai/trulens/providers/openai/endpoint.py:116-161](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57](), [src/otel/semconv/trulens/otel/semconv/trace.py]()

## Summary

LLM provider packages form a critical integration layer enabling TruLens to evaluate LLM applications using diverse backend services. The two-layer architecture (Provider + Endpoint) cleanly separates high-level evaluation logic from low-level API instrumentation, while the dual cost tracking approach supports both traditional database storage and modern distributed tracing. Each provider package encapsulates provider-specific quirks—from OpenAI's streaming responses to Cortex's Snowflake credit costs—behind a consistent interface used by the feedback evaluation system.

Sources: [src/core/trulens/core/feedback/endpoint.py:115-276](), [pyproject.toml:79-86](), [src/providers/cortex/trulens/providers/cortex/provider.py:21-139](), [src/providers/openai/trulens/providers/openai/endpoint.py:373-580]()

---

# Page: Data Connector Packages

# Data Connector Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py](src/connectors/snowflake/trulens/connectors/snowflake/connector.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py](src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/core/trulens/experimental/otel_tracing/core/exporter/connector.py](src/core/trulens/experimental/otel_tracing/core/exporter/connector.py)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)
- [tests/e2e/data/staged_packages.ipynb](tests/e2e/data/staged_packages.ipynb)
- [tests/e2e/test_snowflake_connection.py](tests/e2e/test_snowflake_connection.py)
- [tests/e2e/test_snowflake_feedback_evaluation.py](tests/e2e/test_snowflake_feedback_evaluation.py)
- [tests/e2e/test_snowflake_notebooks.py](tests/e2e/test_snowflake_notebooks.py)
- [tests/util/snowflake_test_case.py](tests/util/snowflake_test_case.py)
- [zip_wheels.sh](zip_wheels.sh)

</details>



Data connector packages provide specialized database backend integrations for TruLens beyond the default SQLAlchemy support in `trulens-core`. These packages enable TruLens to leverage platform-specific features, native storage formats, and server-side compute capabilities.

For information about the core database abstraction layer (`DBConnector`, `DB`, `SQLAlchemyDB`), see page 2.3. For Snowflake-specific integration details including event tables and server-side evaluation, see page 4.

---

## Package Overview

Currently, TruLens provides one data connector package:

| Package | Purpose | Key Dependencies |
|---------|---------|------------------|
| `trulens-connectors-snowflake` | Snowflake data platform integration | `snowflake-snowpark-python`, `snowflake-sqlalchemy` |

The connector package architecture allows TruLens to extend to enterprise data platforms while maintaining a consistent API through the `DBConnector` abstraction defined in `trulens-core`.

Sources: [src/connectors/snowflake/meta.yaml:1-53]()

---

## trulens-connectors-snowflake Package Structure

### Package Dependencies

**Package: `trulens-connectors-snowflake` → `SnowflakeConnector` class**

```mermaid
graph TB
    pkg["trulens-connectors-snowflake"]
    core["trulens-core >=1.0.0,<3.0.0"]
    snowpark["snowflake-snowpark-python >=1.18.0,<2.0.0"]
    sqlalchemy["snowflake-sqlalchemy >=1.6.0,<2.0.0"]

    pkg --> core
    pkg --> snowpark
    pkg --> sqlalchemy

    core --> DBConnector["DBConnector (trulens.core.database.connector.base)"]
    core --> DB["DB (trulens.core.database.base)"]
    core --> SQLAlchemyDB["SQLAlchemyDB (trulens.core.database.sqlalchemy)"]

    snowpark --> Session["snowflake.snowpark.Session"]
    sqlalchemy --> URL["snowflake.sqlalchemy.URL"]
```

The package requires `trulens-core` for the base `DBConnector` abstraction and database interfaces. Snowflake-specific dependencies enable:
- **snowflake-snowpark-python**: `Session` API used in `SnowflakeConnector` for executing queries and managing Snowflake resources
- **snowflake-sqlalchemy**: `URL` builder for the Snowflake SQLAlchemy dialect in legacy mode

Sources: [src/connectors/snowflake/meta.yaml:28-32](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:29-38]()

---

## SnowflakeConnector Class

### Class Hierarchy

**`SnowflakeConnector` implements `DBConnector` and selects a `DB` backend at runtime.**

```mermaid
graph TB
    DBConnector["DBConnector\n(trulens.core.database.connector.base)"]
    SnowflakeConnector["SnowflakeConnector\n(trulens.connectors.snowflake.connector)"]

    DB["DB\n(trulens.core.database.base)"]
    SQLAlchemyDB["SQLAlchemyDB\n(trulens.core.database.sqlalchemy)\n[legacy mode]"]
    SnowflakeEventTableDB["SnowflakeEventTableDB\n(trulens.connectors.snowflake.snowflake_event_table_db)\n[OTEL mode]"]

    ServerSideEvaluationArtifacts["ServerSideEvaluationArtifacts\n(trulens.connectors.snowflake.utils.server_side_evaluation_artifacts)\n[optional]"]
    SiSDashboardArtifacts["SiSDashboardArtifacts\n(trulens.connectors.snowflake.utils.sis_dashboard_artifacts)\n[optional]"]

    DBConnector --> SnowflakeConnector
    SnowflakeConnector -->|"self._db"| DB
    DB --> SQLAlchemyDB
    DB --> SnowflakeEventTableDB
    SnowflakeConnector -.->|"init_server_side=True"| ServerSideEvaluationArtifacts
    SnowflakeConnector -.->|"init_sis_dashboard=True"| SiSDashboardArtifacts
```

The connector provides a unified `db` property while internally selecting between two `DB` backends based on whether OTEL tracing is enabled.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:55-56](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:429-435]()

### Initialization Parameters

The `SnowflakeConnector.__init__` method accepts parameters for connection configuration, database backend selection, and server-side artifact initialization:

| Parameter Category | Parameters | Purpose |
|-------------------|------------|---------|
| **Connection (explicit)** | `account`, `user`, `password`, `database`, `schema`, `warehouse`, `role`, `protocol`, `port`, `host` | Direct Snowflake connection parameters; used to build a `snowflake.sqlalchemy.URL` |
| **Connection (session)** | `snowpark_session`, `snowpark_session_creator` | Use or refresh an existing `snowflake.snowpark.Session` |
| **Backend Selection** | `use_account_event_table` | `True` → `SnowflakeEventTableDB` (OTEL); `False` → `SQLAlchemyDB` (legacy) |
| **Server-Side Setup** | `init_server_side`, `init_server_side_with_staged_packages`, `init_sis_dashboard` | Trigger `ServerSideEvaluationArtifacts.set_up_all()` and/or `SiSDashboardArtifacts.set_up_all()` |
| **Database Options** | `database_redact_keys`, `database_prefix`, `database_args`, `database_check_revision` | Forwarded to `SQLAlchemyDB.from_tru_args()`; `database_prefix` defaults to `core_db.DEFAULT_DATABASE_PREFIX` |

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-80]()

---

## Connection Modes

### Snowpark Session vs Connection Parameters

The connector supports two connection modes:

```mermaid
graph LR
    User["User Code"]
    
    subgraph "Mode 1: Connection Parameters"
        CP["Connection Parameters<br/>(account, user, password, etc.)"]
        CreateSession["_create_snowpark_session()"]
        Session1["Snowpark Session"]
        
        CP --> CreateSession
        CreateSession --> Session1
    end
    
    subgraph "Mode 2: Existing Session"
        ProvidedSession["snowpark_session<br/>parameter"]
        ValidateSession["_validate_snowpark_session_with_connection_parameters()"]
        Session2["Snowpark Session"]
        
        ProvidedSession --> ValidateSession
        ValidateSession --> Session2
    end
    
    User --> CP
    User --> ProvidedSession
    Session1 --> DB["DB Backend"]
    Session2 --> DB
```

**Mode 1: Connection Parameters** — When `snowpark_session` is not provided, `_create_snowpark_session()` is called:

1. Validates all required parameters are non-`None` [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:156-163]()
2. Creates session via `Session.builder.configs(connection_parameters).create()` [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:169-171]()
3. Calls `_validate_schema_name()` and `_create_snowflake_schema_if_not_exists()` [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:172-173]()

**Mode 2: Existing Session** — When `snowpark_session` is provided, `_validate_snowpark_session_with_connection_parameters()` is called:

1. Reads current account/user/database/schema/warehouse/role from the session [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:182-189]()
2. Validates they match constructor arguments (mismatches raise `ValueError`) [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:199-218]()
3. Warns if `password` is absent — required by `run_dashboard` to launch Streamlit [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:223-233]()

A `snowpark_session_creator` callable may also be supplied, which is used to refresh the session when the underlying connection is detected as closed (`_refresh_snowpark_session()`).

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:94-174](), [tests/util/snowflake_test_case.py:105-121]()

---

## Database Backend Selection

The connector selects between two database backends based on OTEL tracing configuration:

```mermaid
graph TB
    Init["SnowflakeConnector.__init__()"]
    CheckOTEL{"is_otel_tracing_enabled()\nAND\nuse_account_event_table?"}

    LegacyMode["_init_with_snowpark_session()"]
    OtelMode["SnowflakeEventTableDB(self.snowpark_session)"]

    SQLAlchemyBackend["SQLAlchemyDB.from_tru_args(**database_args)\nTables: TRULENS_APPS, TRULENS_RECORDS,\nTRULENS_FEEDBACKS, etc."]
    EventTableBackend["SnowflakeEventTableDB\nAccount Event Table\n(OTEL spans via SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN)"]

    ServerSide["ServerSideEvaluationArtifacts.set_up_all()\n(when init_server_side=True)"]

    Init --> CheckOTEL
    CheckOTEL -->|"No"| LegacyMode
    CheckOTEL -->|"Yes"| OtelMode

    LegacyMode --> SQLAlchemyBackend
    LegacyMode -.-> ServerSide

    OtelMode --> EventTableBackend
```
</thinking>

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:120-139]()

### OTEL Mode (Event Table)

When `is_otel_tracing_enabled()` returns `True` and `use_account_event_table=True`:

- `self._db` is set to a `SnowflakeEventTableDB(self.snowpark_session)` instance [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:138]()
- Uses Snowflake's native account event table to store OTEL spans
- Spans exported via `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` (see page 4.2)
- No traditional SQL tables are created in the schema
- Password not required for operation (but needed for `run_dashboard`)

### Legacy Mode (SQLAlchemy)

When OTEL tracing is disabled or `use_account_event_table=False`:

- `_init_with_snowpark_session()` is called [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:121-131]()
- `self._db` is set to `SQLAlchemyDB.from_tru_args(**database_args)` using `snowflake.sqlalchemy.URL` [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:273-275]()
- Traditional table structure: `TRULENS_APPS`, `TRULENS_RECORDS`, `TRULENS_FEEDBACKS`, etc.
- Optionally initializes `ServerSideEvaluationArtifacts` for deferred Snowflake-side evaluation [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:284-292]()
- Calls `self._db.check_db_revision()` for schema migration validation; wraps in `OpaqueWrapper` on version mismatch [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:277-282]()
- Tags the Snowflake schema with `trulens_workspace_version` using an Alembic revision string [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:301-321]()

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:120-139](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:253-321]()

---

## Server-Side Artifact Initialization

When `init_server_side=True`, the connector creates Snowflake objects for server-side feedback evaluation:

### Artifact Creation Flow

```mermaid
graph TB
    InitServerSide["init_server_side=True"]
    
    CreateArtifacts["ServerSideEvaluationArtifacts.set_up_all()"]
    
    Stage["Stage:<br/>TRULENS_PACKAGES_STAGE<br/>(if init_server_side_with_staged_packages)"]
    Stream["Stream:<br/>TRULENS_FEEDBACK_EVALS_STREAM<br/>ON TABLE TRULENS_FEEDBACKS"]
    StoredProc["Stored Procedure:<br/>TRULENS_RUN_DEFERRED_FEEDBACKS<br/>(Python 3.11)"]
    WrapperProc["Wrapper Procedure:<br/>TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER<br/>(SQL)"]
    Task["Task:<br/>TRULENS_FEEDBACK_EVALS_TASK<br/>SCHEDULE = '1 MINUTE'"]
    
    InitServerSide --> CreateArtifacts
    CreateArtifacts --> Stage
    CreateArtifacts --> Stream
    CreateArtifacts --> StoredProc
    CreateArtifacts --> WrapperProc
    CreateArtifacts --> Task
```

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:284-292](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-84]()

### Package Staging

When `init_server_side_with_staged_packages=True`, the connector uploads TruLens packages to a Snowflake stage for use in stored procedures:

**Staged Packages:**
- `trulens-connectors-snowflake`
- `trulens-core`
- `trulens-feedback`
- `trulens-otel-semconv`
- `trulens-providers-cortex`
- `trulens-dashboard` (extra)

**Package Preparation:**
1. Wheels built from source using `make build` [Makefile]()
2. Converted to zips using `zip_wheels.sh` [zip_wheels.sh:1-46]()
3. Stored in `src/connectors/snowflake/trulens/data/snowflake_stage_zips/` [zip_wheels.sh:12]()
4. Uploaded to stage during initialization [server_side_evaluation_artifacts.py:90-101]()

This enables stored procedures to import TruLens without requiring conda/pip installation on each execution.

Sources: [zip_wheels.sh:1-46](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:16-26]()

---

## DAO Layer and Snowflake Integration

The connector provides Data Access Objects (DAOs) for Snowflake-specific entities:

```mermaid
graph TB
    SnowflakeConnector["SnowflakeConnector"]
    
    InitMethod["initialize_snowflake_dao_fields()"]
    
    ExternalAgentDao["ExternalAgentDao<br/>(trulens.connectors.snowflake.dao.external_agent)"]
    RunDao["RunDao<br/>(trulens.connectors.snowflake.dao.run)"]
    
    ExternalAgent["EXTERNAL AGENT<br/>Snowflake object"]
    Run["RUN<br/>Snowflake object"]
    
    SnowflakeConnector --> InitMethod
    InitMethod --> ExternalAgentDao
    InitMethod --> RunDao
    
    ExternalAgentDao --> ExternalAgent
    RunDao --> Run
```

The `initialize_snowflake_dao_fields()` method creates DAOs for managing Snowflake-native entities:

- **ExternalAgentDao**: Creates and manages EXTERNAL AGENT objects representing TruLens applications [connector.py:455-456]()
- **RunDao**: Manages RUN objects for tracking execution instances [connector.py:456]()

These DAOs enable TruLens to leverage Snowflake's native observability features when available.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-470]()

---

## SiS Dashboard Initialization

When `init_sis_dashboard=True`, the connector deploys the TruLens dashboard as a Streamlit in Snowflake (SiS) application:

```mermaid
graph TB
    InitDashboard["init_sis_dashboard=True"]
    
    CreateArtifacts["SiSDashboardArtifacts.set_up_all()"]
    
    Stage["Create/Use Stage"]
    UploadCode["Upload Dashboard Code"]
    CreateStreamlit["CREATE STREAMLIT<br/>TRULENS_DASHBOARD"]
    
    InitDashboard --> CreateArtifacts
    CreateArtifacts --> Stage
    CreateArtifacts --> UploadCode
    CreateArtifacts --> CreateStreamlit
```

The `_set_up_sis_dashboard()` method instantiates `SiSDashboardArtifacts` to:
1. Create internal stage if needed
2. Upload dashboard Python files
3. Create STREAMLIT object referencing the code
4. Configure warehouse for execution

This allows the dashboard to run natively within Snowflake without external hosting.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:380-394]()

---

## Testing Infrastructure

The `SnowflakeTestCase` base class provides utilities for testing Snowflake connector functionality:

```mermaid
graph TB
    TruTestCase["TruTestCase<br/>(tests.test)"]
    SnowflakeTestCase["SnowflakeTestCase<br/>(tests.util.snowflake_test_case)"]
    
    SetUp["setUp()"]
    TearDown["tearDown()"]
    
    GetSession["get_session()"]
    RunQuery["run_query()"]
    CreateSchema["create_and_use_schema()"]
    ValidateSpans["_validate_num_spans_for_app()"]
    
    TruTestCase --> SnowflakeTestCase
    SnowflakeTestCase --> SetUp
    SnowflakeTestCase --> TearDown
    SnowflakeTestCase --> GetSession
    SnowflakeTestCase --> RunQuery
    SnowflakeTestCase --> CreateSchema
    SnowflakeTestCase --> ValidateSpans
```

**Key Features:**

- **Automatic Schema Management**: Creates unique schemas with UUID suffixes, tracks for cleanup [tests/util/snowflake_test_case.py:131-149]()
- **Session Creation**: `get_session()` creates `TruSession` with `SnowflakeConnector`, supports both `snowpark_session` and connection parameters modes [tests/util/snowflake_test_case.py:80-124]()
- **Query Execution**: `run_query()` executes SQL via `snowpark_session.sql()` [tests/util/snowflake_test_case.py:126-129]()
- **Span Validation**: `_validate_num_spans_for_app()` calls `snowflake.local.GET_AI_OBSERVABILITY_EVENTS` to verify OTEL span export to account event table [tests/util/snowflake_test_case.py:151-180]()

Sources: [tests/util/snowflake_test_case.py:21-201]()

---

## Future Connector Packages

The connector package architecture is designed to be extensible. Future connector packages could follow the same pattern:

| Potential Package | Purpose | Key Integration Points |
|------------------|---------|------------------------|
| `trulens-connectors-databricks` | Databricks Unity Catalog integration | Delta tables, MLflow integration |
| `trulens-connectors-bigquery` | Google BigQuery integration | BigQuery native storage, Vertex AI |
| `trulens-connectors-postgres` | PostgreSQL-specific features | JSONB optimization, stored procedures |

Each connector would:
1. Implement `DBConnector` interface from `trulens-core`
2. Provide platform-specific `DB` implementation
3. Support both OTEL and legacy modes where applicable
4. Optionally provide platform-specific compute features (similar to Snowflake's server-side evaluation)

**Sources:** [src/core/trulens/core/database/connector/base.py](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:55-56]()

---

# Page: Snowflake Integration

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

# Page: SnowflakeConnector and Event Tables

# SnowflakeConnector and Event Tables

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



This document explains the `SnowflakeConnector` class and its two database modes: the Snowflake account event table mode and the traditional SQL tables mode. It covers initialization parameters, connection management, and when each mode is used.

For information about OTEL span export mechanics, see [OTEL Span Export to Snowflake](#4.2). For server-side evaluation capabilities, see [Server-Side Evaluation Pipeline](#4.3). For run and agent management in Snowflake, see [Run and External Agent Management](#4.4).

---

## SnowflakeConnector Overview

`SnowflakeConnector` is a `DBConnector` implementation that enables TruLens to use Snowflake as a persistence backend. It provides two distinct operational modes depending on configuration and OTEL tracing state:

1. **Account Event Table Mode**: Uses Snowflake's native `SNOWFLAKE.LOCAL.GET_AI_OBSERVABILITY_EVENTS()` function to read from the account-level event table
2. **Traditional SQL Mode**: Uses `SQLAlchemyDB` with standard SQL tables

```mermaid
graph TB
    subgraph "TruLens Core"
        TruSession["TruSession"]
        DBConnector["DBConnector<br/>(abstract)"]
    end
    
    subgraph "Snowflake Integration"
        SnowflakeConnector["SnowflakeConnector<br/>src/connectors/snowflake/.../connector.py"]
        SnowparkSession["Snowpark Session<br/>snowflake.snowpark.Session"]
    end
    
    subgraph "Database Implementations"
        SnowflakeEventTableDB["SnowflakeEventTableDB<br/>snowflake_event_table_db.py"]
        SQLAlchemyDB["SQLAlchemyDB<br/>src/core/.../sqlalchemy.py"]
    end
    
    subgraph "Snowflake Platform"
        AccountEventTable["Account Event Table<br/>GET_AI_OBSERVABILITY_EVENTS()"]
        SQLTables["SQL Tables<br/>APPS, RECORDS, FEEDBACKS"]
    end
    
    TruSession -->|"uses"| DBConnector
    DBConnector <|--|"implements"| SnowflakeConnector
    SnowflakeConnector -->|"manages"| SnowparkSession
    SnowflakeConnector -->|"if use_account_event_table + OTEL"| SnowflakeEventTableDB
    SnowflakeConnector -->|"otherwise"| SQLAlchemyDB
    SnowflakeEventTableDB -->|"queries"| AccountEventTable
    SQLAlchemyDB -->|"reads/writes"| SQLTables
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:55-139](), [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-32]()

---

## Initialization and Configuration

The `SnowflakeConnector.__init__` method accepts connection parameters and decides which database mode to use based on the `use_account_event_table` flag and OTEL tracing state.

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `account` | `str` | Snowflake account identifier |
| `user` | `str` | Snowflake username |
| `password` | `str` | Snowflake password (optional if using `snowpark_session`) |
| `database` | `str` | Target database name |
| `schema` | `str` | Target schema name |
| `warehouse` | `str` | Snowflake warehouse to use |
| `role` | `str` | Snowflake role |
| `snowpark_session` | `Session` | Pre-configured Snowpark session (optional) |
| `snowpark_session_creator` | `Callable` | Function to create Snowpark sessions (optional) |
| `use_account_event_table` | `bool` | If `True` and OTEL enabled, use account event table mode |
| `init_server_side` | `bool` | If `True`, initialize server-side evaluation artifacts |
| `init_sis_dashboard` | `bool` | If `True`, set up Streamlit in Snowflake dashboard |
| `database_redact_keys` | `bool` | If `True`, redact secrets before storing |
| `database_prefix` | `str` | Prefix for SQL table names (default: `"trulens_"`) |

### Initialization Flow

```mermaid
flowchart TD
    Start["SnowflakeConnector.__init__()"]
    
    CheckSession{"snowpark_session<br/>provided?"}
    CreateSession["Create Snowpark Session<br/>from connection params"]
    ValidateSession["Validate session params<br/>_validate_snowpark_session_with_connection_parameters()"]
    
    CheckOtel{"is_otel_tracing_enabled()<br/>and use_account_event_table?"}
    
    CreateEventDB["Create SnowflakeEventTableDB<br/>self._db = SnowflakeEventTableDB(session)"]
    
    InitTraditional["Initialize with traditional mode<br/>_init_with_snowpark_session()"]
    CreateSQLDB["Create SQLAlchemyDB<br/>SQLAlchemyDB.from_tru_args()"]
    CheckRevision["Check DB revision<br/>_db.check_db_revision()"]
    
    InitServerSide{"init_server_side?"}
    SetupArtifacts["ServerSideEvaluationArtifacts.set_up_all()"]
    
    InitDashboard{"init_sis_dashboard?"}
    SetupDashboard["_set_up_sis_dashboard()"]
    
    End["Initialization Complete"]
    
    Start --> CheckSession
    CheckSession -->|"No"| CreateSession
    CheckSession -->|"Yes"| ValidateSession
    CreateSession --> ValidateSession
    
    ValidateSession --> CheckOtel
    CheckOtel -->|"Yes"| CreateEventDB
    CheckOtel -->|"No"| InitTraditional
    
    InitTraditional --> CreateSQLDB
    CreateSQLDB --> CheckRevision
    CheckRevision --> InitServerSide
    
    CreateEventDB --> End
    
    InitServerSide -->|"Yes"| SetupArtifacts
    InitServerSide -->|"No"| InitDashboard
    SetupArtifacts --> InitDashboard
    
    InitDashboard -->|"Yes"| SetupDashboard
    InitDashboard -->|"No"| End
    SetupDashboard --> End
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-139](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:253-299]()

---

## Database Modes: Account Event Table vs Traditional Tables

The `SnowflakeConnector` selects its database implementation based on two conditions evaluated at initialization:

```python
if not is_otel_tracing_enabled() or not use_account_event_table:
    # Use SQLAlchemyDB with traditional SQL tables
    self._init_with_snowpark_session(...)
else:
    # Use SnowflakeEventTableDB with account event table
    self._db = SnowflakeEventTableDB(self.snowpark_session)
```

### Mode Comparison

| Aspect | Account Event Table Mode | Traditional SQL Mode |
|--------|-------------------------|---------------------|
| **Database Class** | `SnowflakeEventTableDB` | `SQLAlchemyDB` |
| **Storage** | Snowflake account event table | SQL tables in schema |
| **Requirements** | OTEL tracing enabled + `use_account_event_table=True` | Any configuration |
| **Data Access** | `GET_AI_OBSERVABILITY_EVENTS()` | SQL queries via SQLAlchemy |
| **Schema Migration** | Not applicable | Alembic migrations |
| **Write Operations** | Via OTEL exporter only | Full CRUD via ORM |
| **Read Operations** | Limited (events, apps) | Full (records, feedback, etc.) |
| **Table Prefix** | N/A | Configurable (default `"trulens_"`) |

### SnowflakeEventTableDB Implementation

The `SnowflakeEventTableDB` class provides a minimal `DB` interface focused on reading from the account event table:

```mermaid
classDiagram
    class DB {
        <<abstract>>
        +get_records_and_feedback() DataFrame
        +get_events() DataFrame
        +get_apps() Iterable
        +insert_record() RecordID
        +insert_feedback() FeedbackResultID
    }
    
    class SnowflakeEventTableDB {
        -_snowpark_session Session
        -_external_agent_dao ExternalAgentDao
        +get_records_and_feedback() DataFrame
        +get_events() DataFrame
        +get_apps() Iterable
        +insert_record() NotImplementedError
        +insert_feedback() NotImplementedError
        -_get_events() DataFrame
        -_is_cortex_agent() bool
    }
    
    class SQLAlchemyDB {
        +engine Engine
        +session sessionmaker
        +orm ORM
        +get_records_and_feedback() DataFrame
        +get_events() DataFrame
        +get_apps() Iterable
        +insert_record() RecordID
        +insert_feedback() FeedbackResultID
        +reset_database() void
        +migrate_database() void
    }
    
    DB <|-- SnowflakeEventTableDB
    DB <|-- SQLAlchemyDB
```

**Key characteristics of `SnowflakeEventTableDB`:**

1. **Read-only from TruLens perspective**: Cannot insert records or feedback directly (these are written via OTEL exporter to Snowflake's event table)
2. **Queries account event table**: Uses `SNOWFLAKE.LOCAL.GET_AI_OBSERVABILITY_EVENTS(database, schema, app_name, app_type)` 
3. **No schema management**: No migrations, no table creation
4. **Minimal interface**: Most methods raise `NotImplementedError`

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-295](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:120-138]()

### Traditional SQL Mode with SQLAlchemyDB

When not using the account event table, `SnowflakeConnector` creates a `SQLAlchemyDB` instance configured for Snowflake:

```mermaid
flowchart LR
    subgraph "_init_with_snowpark_session"
        ValidateParamstyle["Validate paramstyle = 'qmark'<br/>_validate_snowpark_session_paramstyle()"]
        SetupArgs["Set up database_args<br/>_set_up_database_args()"]
        CreateDB["SQLAlchemyDB.from_tru_args(<br/>  database_url=URL(**params),<br/>  engine_params={'creator': lambda: session.connection}<br/>)"]
        CheckRevision["Check DB revision<br/>db.check_db_revision()"]
    end
    
    ValidateParamstyle --> SetupArgs
    SetupArgs --> CreateDB
    CreateDB --> CheckRevision
```

The `engine_params` are configured specially for Snowflake to use the existing Snowpark connection rather than creating new connections:

```python
default_engine_params = {
    "creator": lambda: snowpark_session.connection,
    "paramstyle": "qmark",
    "max_overflow": 0,
    "pool_recycle": -1,
    "pool_timeout": 120,
    "pool_size": 1,
    "pool_pre_ping": True,
}
```

This ensures the SQLAlchemy engine reuses the single Snowpark connection instead of creating a pool of new connections.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:253-299](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:323-378]()

---

## Snowpark Session Management

The `SnowflakeConnector` manages a `snowflake.snowpark.Session` object that serves as the connection to Snowflake. The session can be provided or created automatically.

### Session Creation and Validation

```mermaid
sequenceDiagram
    participant User
    participant Connector as SnowflakeConnector
    participant SessionBuilder as Session.builder
    participant Validator as _validate_snowpark_session_with_connection_parameters
    
    alt User provides snowpark_session
        User->>Connector: SnowflakeConnector(snowpark_session=session)
        Connector->>Validator: Validate session parameters
        Validator->>Validator: Extract current_database(), current_schema(), etc.
        Validator->>Validator: Compare with constructor params
        Validator-->>Connector: Validated connection_parameters
    else User provides connection parameters
        User->>Connector: SnowflakeConnector(account, user, password, ...)
        Connector->>Connector: _create_snowpark_session()
        Connector->>SessionBuilder: Session.builder.configs(params).create()
        SessionBuilder-->>Connector: New session
        Connector->>Connector: _create_snowflake_schema_if_not_exists()
        Connector->>Connector: session.use_schema(schema)
    else User provides snowpark_session_creator
        User->>Connector: SnowflakeConnector(snowpark_session_creator=creator_fn)
        Connector->>Connector: snowpark_session = creator_fn()
        Connector->>Validator: Validate session parameters
        Validator-->>Connector: Validated connection_parameters
    end
```

### Session Refresh Mechanism

When a `snowpark_session_creator` function is provided, the connector sets up automatic session refresh in the SQLAlchemy engine:

```python
database_args["engine_params"]["creator"] = (
    lambda: self._refresh_snowpark_session(snowpark_session_creator).connection
)
```

The `_refresh_snowpark_session` method checks if the session is closed and recreates it if necessary:

```python
def _refresh_snowpark_session(self, snowpark_session_creator: Callable[[], Session]) -> Session:
    if (not hasattr(self, "snowpark_session") 
        or self.snowpark_session is None
        or self.snowpark_session.connection.is_closed()):
        self.snowpark_session = snowpark_session_creator()
    return self.snowpark_session
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:94-109](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:140-149](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:151-174]()

---

## Schema and Connection Validation

The `SnowflakeConnector` performs extensive validation of connection parameters and schemas.

### Connection Parameter Validation

The `_validate_snowpark_session_with_connection_parameters` method ensures consistency between the provided `snowpark_session` and constructor parameters:

```mermaid
flowchart TD
    Start["_validate_snowpark_session_with_connection_parameters()"]
    
    ExtractParams["Extract parameters from session:<br/>- get_current_account()<br/>- get_current_user()<br/>- get_current_database()<br/>- get_current_schema()<br/>- get_current_warehouse()<br/>- get_current_role()"]
    
    StripQuotes["Strip quotes from identifiers<br/>if they start and end with double quotes"]
    
    CheckMissing{"Any parameters<br/>missing from session?"}
    RaiseMissing["Raise ValueError:<br/>'Connection parameters missing from provided snowpark_session'"]
    
    CheckMismatch{"Parameters mismatch<br/>between session and constructor?"}
    RaiseMismatch["Raise ValueError:<br/>'Connection parameters mismatch'"]
    
    CheckPassword{"password parameter<br/>provided?"}
    WarnPassword["Log warning:<br/>'Running the TruLens dashboard requires providing a password'"]
    SetPasswordFlag["self.password_known = False"]
    
    Return["Return validated connection_parameters"]
    
    Start --> ExtractParams
    ExtractParams --> StripQuotes
    StripQuotes --> CheckMissing
    CheckMissing -->|"Yes"| RaiseMissing
    CheckMissing -->|"No"| CheckMismatch
    CheckMismatch -->|"Yes"| RaiseMismatch
    CheckMismatch -->|"No"| CheckPassword
    CheckPassword -->|"No"| WarnPassword
    WarnPassword --> SetPasswordFlag
    SetPasswordFlag --> Return
    CheckPassword -->|"Yes"| Return
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:176-237]()

### Schema Name Validation and Creation

Schema names must contain only alphanumeric characters and underscores. The connector validates this before creation:

```python
@classmethod
def _validate_schema_name(cls, name: str) -> None:
    if not re.match(r"^[A-Za-z0-9_]+$", name):
        raise ValueError(
            "`name` must contain only alphanumeric and underscore characters!"
        )
```

If the schema does not exist, it is created automatically:

```python
@classmethod
def _create_snowflake_schema_if_not_exists(cls, snowpark_session: Session, schema_name: str):
    SnowflakeConnector._run_query(
        snowpark_session,
        "CREATE SCHEMA IF NOT EXISTS IDENTIFIER(?)",
        [schema_name],
    )
    snowpark_session.use_schema(schema_name)
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:409-427]()

### Paramstyle Validation

Snowflake queries in TruLens require `paramstyle='qmark'` for parameter binding. The connector validates this:

```python
@staticmethod
def _validate_snowpark_session_paramstyle(snowpark_session: Session) -> None:
    if snowpark_session.connection._paramstyle == "pyformat":
        raise ValueError(
            "The Snowpark session must have paramstyle 'qmark'! To ensure"
            " this, during `snowflake.connector.connect` pass in"
            " `paramstyle='qmark'` or set"
            " `snowflake.connector.paramstyle = 'qmark'` beforehand."
        )
```

This check prevents runtime errors when executing SQL with bound parameters.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:239-251]()

---

## Integration with Server-Side Features

The `SnowflakeConnector` can optionally initialize server-side artifacts during construction.

### Server-Side Evaluation Setup

When `init_server_side=True`, the connector creates Snowflake objects for server-side feedback evaluation:

```mermaid
graph TB
    subgraph "Server-Side Artifacts"
        Stage["Internal Stage<br/>TRULENS_PACKAGES_STAGE"]
        Stream["Stream<br/>TRULENS_FEEDBACK_EVALS_STREAM<br/>on FEEDBACKS table"]
        StoredProc["Stored Procedure<br/>TRULENS_RUN_DEFERRED_FEEDBACKS"]
        WrapperProc["Wrapper Procedure<br/>TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER"]
        Task["Task<br/>TRULENS_FEEDBACK_EVALS_TASK<br/>scheduled every minute"]
    end
    
    Stage -->|"contains"| TruLensZips["TruLens package ZIPs"]
    Stream -->|"captures changes"| FeedbackTable["TRULENS_FEEDBACKS table"]
    WrapperProc -->|"calls"| StoredProc
    StoredProc -->|"imports from"| Stage
    Task -->|"executes"| WrapperProc
```

The `ServerSideEvaluationArtifacts` class handles this setup. If `init_server_side_with_staged_packages=True`, the connector also uploads TruLens package ZIPs to the stage.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:284-292](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-84]()

### Streamlit in Snowflake Dashboard Setup

When `init_sis_dashboard=True`, the connector creates a Streamlit app in Snowflake:

```python
def _set_up_sis_dashboard(
    self,
    streamlit_name: str = "TRULENS_DASHBOARD",
    session: Optional[Session] = None,
    warehouse: Optional[str] = None,
    init_server_side_with_staged_packages: bool = False,
) -> None:
    return SiSDashboardArtifacts(
        streamlit_name,
        session or self.snowpark_session,
        self.connection_parameters["database"],
        self.connection_parameters["schema"],
        warehouse or self.connection_parameters["warehouse"],
        init_server_side_with_staged_packages or self.use_staged_packages,
    ).set_up_all()
```

This creates a Streamlit app that can be run entirely within Snowflake, providing a dashboard interface for viewing TruLens data without requiring an external Python environment.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:380-394](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/sis_dashboard_artifacts.py:1-100]()

---

## Usage Patterns

### Example: Account Event Table Mode (OTEL + Snowflake Native)

```python
import os
from snowflake.snowpark import Session
from trulens.connectors.snowflake import SnowflakeConnector
from trulens.core.session import TruSession

# Enable OTEL tracing
os.environ["TRULENS_OTEL_TRACING"] = "1"

# Create Snowpark session
session = Session.builder.configs({
    "account": "my_account",
    "user": "my_user",
    "password": "my_password",
    "database": "my_database",
    "schema": "my_schema",
    "warehouse": "my_warehouse",
}).create()

# Create connector with account event table mode
connector = SnowflakeConnector(
    snowpark_session=session,
    use_account_event_table=True,  # Use native event table
)

# Create TruSession
tru = TruSession(connector=connector)
# Data will be written to account event table via OTEL exporter
# Data will be read from account event table via GET_AI_OBSERVABILITY_EVENTS()
```

### Example: Traditional SQL Tables Mode

```python
from snowflake.snowpark import Session
from trulens.connectors.snowflake import SnowflakeConnector
from trulens.core.session import TruSession

# Create connector with traditional SQL tables
connector = SnowflakeConnector(
    account="my_account",
    user="my_user",
    password="my_password",
    database="my_database",
    schema="my_schema",
    warehouse="my_warehouse",
    use_account_event_table=False,  # Use SQL tables
    init_server_side=True,  # Set up server-side evaluation
)

# Create TruSession
tru = TruSession(connector=connector)
# Data will be written to SQL tables: TRULENS_APPS, TRULENS_RECORDS, TRULENS_FEEDBACKS
```

### Example: Dashboard with Snowflake Connector

```python
from trulens.dashboard import run_dashboard
from trulens.core.session import TruSession
from trulens.connectors.snowflake import SnowflakeConnector

# Create connector
connector = SnowflakeConnector(
    account="my_account",
    user="my_user", 
    password="my_password",  # Password required for dashboard
    database="my_database",
    schema="my_schema",
    warehouse="my_warehouse",
)

# Create session
session = TruSession(connector=connector)

# Run dashboard (will pass Snowflake params to subprocess)
run_dashboard(session=session)
```

**Sources:** [tests/e2e/test_snowflake_connection.py:32-50](), [tests/util/snowflake_test_case.py:80-124](), [src/dashboard/trulens/dashboard/run.py:137-183]()

---

## Summary

The `SnowflakeConnector` provides two distinct modes of operation:

1. **Account Event Table Mode**: Lightweight, read-only access to Snowflake's native AI observability events. Best for production OTEL-instrumented applications that want to leverage Snowflake's built-in event storage.

2. **Traditional SQL Mode**: Full-featured database with CRUD operations, schema migrations, and compatibility with non-OTEL workflows. Best for development, testing, and backward compatibility.

The mode is automatically selected based on OTEL tracing state and the `use_account_event_table` parameter. Both modes share the same `SnowflakeConnector` interface, making it easy to switch between them by changing configuration flags.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:55-471](), [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:20-295]()

---

# Page: OTEL Span Export to Snowflake

# OTEL Span Export to Snowflake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/otel_exporter.ipynb](examples/experimental/otel_exporter.ipynb)
- [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py](src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py)
- [src/core/trulens/experimental/otel_tracing/core/exporter/utils.py](src/core/trulens/experimental/otel_tracing/core/exporter/utils.py)
- [tests/e2e/data/staged_packages_with_otel.ipynb](tests/e2e/data/staged_packages_with_otel.ipynb)
- [tests/e2e/test_otel_costs.py](tests/e2e/test_otel_costs.py)
- [tests/e2e/test_snowflake_event_table_exporter.py](tests/e2e/test_snowflake_event_table_exporter.py)

</details>



This page covers how TruLens serializes completed OpenTelemetry spans and delivers them to Snowflake's AI Observability event table. The primary subject is the `TruLensSnowflakeSpanExporter` class and the four-step pipeline it executes: span filtering, protobuf serialization, stage upload, and stored-procedure ingestion.

For how the `SnowflakeConnector` decides to activate this exporter (versus the default in-process DB exporter), see [4.1](#4.1). For the server-side evaluation pipeline that processes spans after ingestion, see [4.3](#4.3). For the run and external agent lifecycle that provides the run metadata embedded in each span batch, see [4.4](#4.4).

---

## Overview

When TruLens runs in OTEL tracing mode with a `SnowflakeConnector` that has `use_account_event_table=True`, the global OpenTelemetry `TracerProvider` is given a `TrulensOtelSpanProcessor` (a `BatchSpanProcessor`) that drains its queue into a `TruLensSnowflakeSpanExporter`. That exporter writes spans to a Snowflake internal stage as a length-delimited protobuf file and then triggers ingestion via the `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` system procedure.

The exporter lives in [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:1-275]().

---

## Exporter Selection

The session setup logic, in `_TruSession._validate_otel_exporter` ([src/core/trulens/experimental/otel_tracing/core/session.py:58-85]()), automatically chooses the Snowflake exporter under two conditions:

1. `trulens.connectors.snowflake` and `trulens.connectors.snowflake.otel_exporter` are importable.
2. The active connector is a `SnowflakeConnector` instance **and** `connector.use_account_event_table` is `True`.

If either condition fails, the fallback is `TruLensOtelSpanExporter`, which writes to the local SQLAlchemy database.

**Exporter selection decision:**

```mermaid
flowchart TD
    A["_TruSession._set_up_otel_exporter()"] --> B{"connector is\nSnowflakeConnector\nAND use_account_event_table?"}
    B -- "Yes" --> C["TruLensSnowflakeSpanExporter(connector)"]
    B -- "No" --> D["TruLensOtelSpanExporter(connector)"]
    C --> E["TrulensOtelSpanProcessor(exporter)"]
    D --> E
    E --> F["TracerProvider.add_span_processor()"]
```

Sources: [src/core/trulens/experimental/otel_tracing/core/session.py:58-109]()

---

## TruLensSnowflakeSpanExporter

`TruLensSnowflakeSpanExporter` inherits from the OpenTelemetry `SpanExporter` interface. Its constructor performs an eager verification step before the exporter is placed into the background thread — it runs a `SELECT 20240131` probe query and, when `verify_via_dry_run=True` (the default), performs a full dry-run export of a synthetic test span. This surfaces configuration errors early.

| Attribute | Type | Purpose |
|---|---|---|
| `enabled` | `bool` | Gate that `disable()` can flip to suppress all export |
| `connector` | `SnowflakeConnector` | Provides the `snowpark_session` used for all SQL operations |

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:31-71]()

---

## Export Pipeline

The main entry point is `export(spans, dry_run=False)`. When `dry_run=False`, it filters the input list to retain only TruLens spans (via `check_if_trulens_span`), then delegates to `_export_to_snowflake`.

**Step-by-step pipeline:**

```mermaid
sequenceDiagram
    participant BSP as "TrulensOtelSpanProcessor\n(BatchSpanProcessor)"
    participant EXP as "TruLensSnowflakeSpanExporter.export()"
    participant GRP as "_export_to_snowflake()\n(group by app+run)"
    participant WRT as "_write_spans_to_temp_file()"
    participant UPL as "_upload_temp_file_to_stage()"
    participant ING as "_ingest_spans_from_stage()"
    participant SF as "Snowflake\n(SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN)"

    BSP->>EXP: "spans[]"
    EXP->>EXP: "filter via check_if_trulens_span()"
    EXP->>GRP: "trulens_spans[]"
    GRP->>GRP: "group by (app_name, app_version, run_name, input_records_count)"
    loop "per group"
        GRP->>WRT: "spans for group"
        WRT-->>GRP: "tmp_file_path, tmp_file_basename"
        GRP->>UPL: "snowpark_session, tmp_file_path"
        UPL-->>SF: "CREATE TEMP STAGE IF NOT EXISTS trulens_spans"
        UPL-->>SF: "session.file.put()"
        GRP->>ING: "tmp_file_basename + metadata"
        ING-->>SF: "CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(...)"
        GRP->>GRP: "os.remove(tmp_file_path)"
    end
    GRP-->>EXP: "SpanExportResult"
    EXP-->>BSP: "SpanExportResult"
```

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:75-274]()

---

## Step 1 — Span Filtering

`check_if_trulens_span` ([src/core/trulens/experimental/otel_tracing/core/exporter/utils.py:112-133]()) determines which spans the exporter should process. A span is considered a TruLens span if:

- It has a non-empty `ResourceAttributes.APP_NAME` attribute.
- It is **not** an inline-eval span that was explicitly suppressed (`SpanAttributes.INLINE_EVAL.EMIT_SPAN == False`) unless it is a `RECORD_ROOT` span.

Spans produced by unrelated OTel instrumentation (e.g., framework internals that lack `APP_NAME`) are silently dropped.

Sources: [src/core/trulens/experimental/otel_tracing/core/exporter/utils.py:112-133]()

---

## Step 2 — Grouping by App and Run

`_export_to_snowflake` ([src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:75-129]()) groups spans by a four-tuple key extracted from each span's attributes:

| Key field | Span attribute |
|---|---|
| `app_name` | `ResourceAttributes.APP_NAME` |
| `app_version` | `ResourceAttributes.APP_VERSION` |
| `run_name` | `SpanAttributes.RUN_NAME` |
| `input_records_count` | `SpanAttributes.INPUT_RECORDS_COUNT` |

Each group is exported independently. This ensures that a single `export()` call, which may contain spans from multiple concurrent runs, produces one correctly-scoped stage file and ingestion call per run.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:98-129]()

---

## Step 3 — Protobuf Serialization

`_write_spans_to_temp_file` ([src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:131-146]()) creates a temporary `.pb` file using `tempfile.NamedTemporaryFile`. Each span is written as a length-delimited protobuf record:

1. `convert_readable_span_to_proto(span)` — converts an OTel `ReadableSpan` to a `SpanProto` (from `opentelemetry.proto.trace.v1.trace_pb2`).
2. `_EncodeVarint(tmp_file.write, span_proto.ByteSize())` — writes the byte length as a varint prefix.
3. `tmp_file.write(span_proto.SerializeToString())` — writes the serialized proto bytes.

`convert_readable_span_to_proto` ([src/core/trulens/experimental/otel_tracing/core/exporter/utils.py:65-99]()) maps the following fields:

| `ReadableSpan` field | `SpanProto` field |
|---|---|
| `context.trace_id` | `trace_id` (16-byte big-endian) |
| `context.span_id` | `span_id` (8-byte big-endian) |
| `parent.span_id` | `parent_span_id` |
| `name` | `name` + extra `"name"` key-value attribute |
| `start_time` / `end_time` | `start_time_unix_nano` / `end_time_unix_nano` |
| `attributes` | `attributes` (via `convert_to_any_value`) |

The `name` attribute is appended as a redundant `KeyValue` entry to support the Snowflake backend's current schema expectations [src/core/trulens/experimental/otel_tracing/core/exporter/utils.py:95-98]().

**Type mapping in `convert_to_any_value`:**

| Python type | Protobuf `AnyValue` field |
|---|---|
| `str` | `string_value` |
| `bool` | `bool_value` |
| `int` | `int_value` |
| `float` | `double_value` |
| `bytes` | `bytes_value` |
| `list` / `tuple` | `array_value` (recursive) |
| `dict` | `kvlist_value` (recursive) |

Sources: [src/core/trulens/experimental/otel_tracing/core/exporter/utils.py:20-99](), [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:131-146]()

---

## Step 4 — Stage Upload

`_upload_temp_file_to_stage` ([src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:148-158]()) uses the active `snowpark_session` to:

1. Create the temporary stage `trulens_spans` if it does not already exist:
   ```sql
   CREATE TEMP STAGE IF NOT EXISTS trulens_spans
   ```
2. Upload the `.pb` file with `session.file.put(tmp_file_path, "@trulens_spans")`.

Snowflake automatically gzip-compresses staged files on upload, so the ingestion step must reference the `.gz` variant of the filename.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:148-158]()

---

## Step 5 — Ingestion via Stored Procedure

`_ingest_spans_from_stage` ([src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:160-206]()) calls the Snowflake system procedure `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN`:

```sql
CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(
    OBJECT_CONSTRUCT(
        'object_name', '<database>.<schema>.<APP_NAME_UPPER>',
        'object_type', 'External Agent',
        'object_version', '<app_version>'
    ),
    OBJECT_CONSTRUCT(
        'run_name', '<run_name>'
    ),
    OBJECT_CONSTRUCT(
        'type', 'stage_file',
        'stage_file_path', '@<database>.<schema>.trulens_spans/<file>.pb.gz',
        'input_record_count', <count>
    ),
    ARRAY_CONSTRUCT(),
    ARRAY_CONSTRUCT('INGESTION_MULTIPLE_BATCHES')
)
```

The `EvaluationPhase.INGESTION_MULTIPLE_BATCHES` constant is sourced from `trulens.connectors.snowflake.dao.run`. The call is **blocking** (`sql_cmd.collect()`) to guarantee that spans have landed in the event table before the process can exit, which is important when `TruSession.force_flush()` is called. In `dry_run` mode, `collect()` is skipped.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:160-206]()

---

## Per-Group Export Orchestration

`_export_to_snowflake_stage_for_app_and_run` ([src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:208-262]()) sequences steps 3–5 for a single (app, run) group. Each step is wrapped in a `try/except` block:

- In normal mode (`dry_run=False`): errors are logged and `SpanExportResult.FAILURE` is returned; they do not propagate.
- In dry-run mode (`dry_run=True`): exceptions are re-raised so the constructor's validation detects problems immediately.

Temporary file cleanup (`os.remove`) runs last and, if it fails, logs the error but still returns `SUCCESS` because the data was already delivered.

**Class and method relationship map:**

```mermaid
classDiagram
    class TruLensSnowflakeSpanExporter {
        +enabled: bool
        +connector: SnowflakeConnector
        +export(spans, dry_run)
        +disable()
        -_export_to_snowflake(spans, dry_run)
        -_export_to_snowflake_stage_for_app_and_run(...)
        -_write_spans_to_temp_file(spans)
        -_upload_temp_file_to_stage(session, path)
        -_ingest_spans_from_stage(session, basename, app, version, run, count, dry_run)
    }
    class TrulensOtelSpanProcessor {
        +on_start(span, parent_context)
    }
    class SpanExporter {
        <<interface>>
    }
    class BatchSpanProcessor {
        <<opentelemetry>>
    }
    TrulensOtelSpanProcessor --|> BatchSpanProcessor
    TruLensSnowflakeSpanExporter --|> SpanExporter
    TrulensOtelSpanProcessor --> TruLensSnowflakeSpanExporter : "wraps"
    TruLensSnowflakeSpanExporter --> SnowflakeConnector : "uses snowpark_session"
```

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:31-274](), [src/core/trulens/experimental/otel_tracing/core/session.py:46-108]()

---

## Dry-Run Mode

The `export` method accepts an optional `dry_run=True` argument. When active:

- Span filtering via `check_if_trulens_span` is **skipped** — all provided spans are processed.
- The protobuf file is written and uploaded to the stage normally.
- `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` is **not called** (`collect()` is skipped).
- Cleanup still runs.
- Any exception encountered propagates rather than being swallowed.

The constructor invokes `export([test_span], dry_run=True)` during initialization to confirm that the stage is reachable and the session credentials are valid before the exporter is placed into the background thread.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:46-71](), [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:264-274]()

---

## Interaction with `TruSession.force_flush()`

The `BatchSpanProcessor` queues spans asynchronously. Calling `TruSession().force_flush()` (visible throughout the test suite, e.g., [tests/e2e/test_snowflake_event_table_exporter.py:86]()) drains the queue synchronously. Because `_ingest_spans_from_stage` calls `.collect()` (a blocking Snowflake SQL call), `force_flush()` does not return until Snowflake confirms the ingestion is complete. This is important in scripts and notebook workflows where the process exits shortly after the last invocation.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/otel_exporter.py:204-206](), [tests/e2e/test_snowflake_event_table_exporter.py:83-89]()

---

## Querying Ingested Spans

After ingestion, spans appear in Snowflake's AI Observability event table and can be queried using the `snowflake.local.GET_AI_OBSERVABILITY_EVENTS` table function, as shown in the example notebook [examples/experimental/otel_exporter.ipynb:219-256]():

```sql
SELECT *
FROM table(snowflake.local.GET_AI_OBSERVABILITY_EVENTS(
    '<database>',
    '<schema>',
    '<app_name>',
    'EXTERNAL AGENT'
))
```

Sources: [examples/experimental/otel_exporter.ipynb:219-256](), [tests/e2e/data/staged_packages_with_otel.ipynb:219-244]()

---

# Page: Server-Side Evaluation Pipeline

# Server-Side Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/connectors/snowflake/trulens/connectors/snowflake/connector.py](src/connectors/snowflake/trulens/connectors/snowflake/connector.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py](src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py)
- [src/core/trulens/experimental/otel_tracing/core/exporter/connector.py](src/core/trulens/experimental/otel_tracing/core/exporter/connector.py)
- [tests/e2e/data/staged_packages.ipynb](tests/e2e/data/staged_packages.ipynb)
- [tests/e2e/test_snowflake_connection.py](tests/e2e/test_snowflake_connection.py)
- [tests/e2e/test_snowflake_feedback_evaluation.py](tests/e2e/test_snowflake_feedback_evaluation.py)
- [tests/e2e/test_snowflake_notebooks.py](tests/e2e/test_snowflake_notebooks.py)
- [tests/util/snowflake_test_case.py](tests/util/snowflake_test_case.py)
- [zip_wheels.sh](zip_wheels.sh)

</details>



## Purpose and Scope

The Server-Side Evaluation Pipeline enables feedback evaluation to execute entirely within Snowflake warehouses rather than on the client application. This architecture allows evaluation workloads to run independently of the application process, leveraging Snowflake's compute resources and enabling evaluation at scale without client infrastructure requirements.

This document covers the Snowflake-specific server-side evaluation infrastructure including package staging, stored procedures, tasks, and streams. For client-side evaluation mechanisms, see [Evaluator and Background Processing](#2.5). For general Snowflake integration concepts, see [Snowflake Integration](#4). For feedback function definitions, see [Feedback and Metric Evaluation System](#2.1).

## Architecture Overview

The server-side evaluation pipeline consists of four main phases: package preparation, infrastructure setup, evaluation triggering, and execution.

```mermaid
graph TB
    subgraph "Phase 1: Package Preparation"
        WheelBuild["Poetry build<br/>wheel files"]
        ZipScript["zip_wheels.sh<br/>creates ZIPs"]
        StageUpload["Upload to<br/>TRULENS_PACKAGES_STAGE"]
    end
    
    subgraph "Phase 2: Infrastructure Setup"
        SSEArtifacts["ServerSideEvaluationArtifacts<br/>setup coordinator"]
        Stage["TRULENS_PACKAGES_STAGE"]
        Stream["TRULENS_FEEDBACK_EVALS_STREAM<br/>monitors TRULENS_FEEDBACKS"]
        StoredProc["TRULENS_RUN_DEFERRED_FEEDBACKS<br/>Python procedure"]
        WrapperProc["TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER<br/>SQL wrapper"]
        Task["TRULENS_FEEDBACK_EVALS_TASK<br/>1-minute schedule"]
    end
    
    subgraph "Phase 3: Evaluation Request"
        AppExec["Application execution<br/>creates record"]
        FeedbackRow["Insert into<br/>TRULENS_FEEDBACKS<br/>status=pending"]
        StreamDetect["Stream detects<br/>new row"]
    end
    
    subgraph "Phase 4: Evaluation Execution"
        TaskTrigger["Task wakes up<br/>checks SYSTEM$STREAM_HAS_DATA"]
        ProcExec["Execute stored procedure<br/>with staged packages"]
        FeedbackCompute["FeedbackComputer<br/>processes spans"]
        UpdateStatus["Update row<br/>status=done, result"]
    end
    
    WheelBuild --> ZipScript
    ZipScript --> StageUpload
    
    SSEArtifacts --> Stage
    SSEArtifacts --> Stream
    SSEArtifacts --> StoredProc
    SSEArtifacts --> WrapperProc
    SSEArtifacts --> Task
    
    StageUpload --> Stage
    Stage --> StoredProc
    
    AppExec --> FeedbackRow
    FeedbackRow --> StreamDetect
    StreamDetect --> TaskTrigger
    TaskTrigger --> ProcExec
    ProcExec --> FeedbackCompute
    FeedbackCompute --> UpdateStatus
    
    Stream -.monitors.-> FeedbackRow
    Task -.triggers.-> WrapperProc
    WrapperProc -.calls.-> StoredProc
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:1-181](), [tests/e2e/test_snowflake_feedback_evaluation.py:1-319]()

## Package Staging for In-Warehouse Execution

Snowflake stored procedures require all Python dependencies to be available either through Anaconda channels or as staged files. TruLens packages are staged as ZIP files to enable in-warehouse execution.

### Package Preparation Process

The `zip_wheels.sh` script converts wheel files into properly formatted ZIP archives:

```mermaid
sequenceDiagram
    participant Build as "make build"
    participant ZipScript as "zip_wheels.sh"
    participant TmpDir as "tmp_build_zip/"
    participant Output as "snowflake_stage_zips/"
    
    Build->>Build: poetry build for each package
    Build->>ZipScript: invoke script
    
    loop For each TruLens package
        ZipScript->>TmpDir: copy wheel file
        ZipScript->>TmpDir: unzip wheel
        ZipScript->>TmpDir: remove nested stage_zips
        ZipScript->>Output: zip contents as package.zip
        ZipScript->>TmpDir: cleanup
    end
```

**Sources:** [zip_wheels.sh:1-46](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:16-26]()

The packages prepared for staging are:

| Package | Purpose |
|---------|---------|
| `trulens-connectors-snowflake` | Snowflake-specific connectors and DAOs |
| `trulens-core` | Core instrumentation and database abstractions |
| `trulens-feedback` | Feedback function framework |
| `trulens-otel-semconv` | OpenTelemetry semantic conventions |
| `trulens-providers-cortex` | Cortex LLM provider for evaluations |

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:16-26](), [zip_wheels.sh:40-45]()

### Stage Upload and Dependencies

The `ServerSideEvaluationArtifacts._set_up_stage()` method creates the stage and uploads packages:

```python
# Reference: server_side_evaluation_artifacts.py:90-101
CREATE STAGE IF NOT EXISTS TRULENS_PACKAGES_STAGE
PUT file://{package}.zip @TRULENS_PACKAGES_STAGE AUTO_COMPRESS = FALSE
```

When `use_staged_packages=True`, the stored procedure references these ZIPs via `IMPORTS` rather than Anaconda channels. Dependencies from Anaconda include:

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:90-101](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:30-55]()

| Category | Packages |
|----------|----------|
| Data Processing | `pandas`, `numpy`, `scikit-learn`, `scipy` |
| Serialization | `pydantic`, `dill`, `munch` |
| Database | `sqlalchemy`, `alembic`, `snowflake-sqlalchemy` |
| OpenTelemetry | `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-proto` |
| Snowflake | `snowflake-snowpark-python`, `snowflake-ml-python` |
| Utilities | `requests`, `tqdm`, `rich`, `nltk`, `nest-asyncio` |

## Snowflake Artifacts Creation

The `ServerSideEvaluationArtifacts` class orchestrates the creation of five Snowflake objects that form the evaluation infrastructure.

```mermaid
graph LR
    SSEA["ServerSideEvaluationArtifacts"]
    
    Stage["TRULENS_PACKAGES_STAGE<br/>stage"]
    Stream["TRULENS_FEEDBACK_EVALS_STREAM<br/>stream"]
    StoredProc["TRULENS_RUN_DEFERRED_FEEDBACKS<br/>procedure"]
    Wrapper["TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER<br/>procedure"]
    Task["TRULENS_FEEDBACK_EVALS_TASK<br/>task"]
    
    SSEA -->|"_set_up_stage()"| Stage
    SSEA -->|"_set_up_stream()"| Stream
    SSEA -->|"_set_up_stored_procedure()"| StoredProc
    SSEA -->|"_set_up_wrapper_stored_procedure()"| Wrapper
    SSEA -->|"_set_up_task()"| Task
    
    Stream -.monitors.-> FeedbackTable["TRULENS_FEEDBACKS<br/>table"]
    Wrapper -.calls.-> StoredProc
    Task -.triggers.-> Wrapper
    StoredProc -.reads.-> Stream
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:58-84]()

### Initialization via SnowflakeConnector

The artifacts are created when `init_server_side=True` in the `SnowflakeConnector`:

```python
# Reference: connector.py:284-292
if init_server_side:
    ServerSideEvaluationArtifacts(
        snowpark_session,
        connection_parameters["database"],
        connection_parameters["schema"],
        connection_parameters["warehouse"],
        database_args["database_prefix"],
        init_server_side_with_staged_packages,
    ).set_up_all()
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:284-292](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:58-79]()

### Stream: Monitoring for New Evaluations

The stream `TRULENS_FEEDBACK_EVALS_STREAM` tracks changes to the `TRULENS_FEEDBACKS` table:

```sql
-- Reference: server_side_evaluation_artifacts.py:104-110
CREATE STREAM IF NOT EXISTS TRULENS_FEEDBACK_EVALS_STREAM
    ON TABLE {database}.{schema}.{database_prefix}FEEDBACKS
    SHOW_INITIAL_ROWS = TRUE
```

The `SHOW_INITIAL_ROWS = TRUE` setting ensures that existing feedback rows (with `status='pending'`) are included when the stream is first created, enabling evaluation of historical data.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:103-110]()

### Stored Procedure: Evaluation Logic

The Python stored procedure `TRULENS_RUN_DEFERRED_FEEDBACKS` contains the evaluation execution logic. It is created with dynamic package imports:

```sql
-- Reference: server_side_evaluation_artifacts.py:112-142
CREATE PROCEDURE IF NOT EXISTS TRULENS_RUN_DEFERRED_FEEDBACKS()
    RETURNS STRING
    LANGUAGE PYTHON
    RUNTIME_VERSION = '3.11'
    PACKAGES = (
        {packages_statement}  -- staged ZIPs or Anaconda packages
    )
    IMPORTS = (
        {import_packages}     -- only if use_staged_packages=True
    )
    HANDLER = 'run'
AS
    $${python_code}$$
```

The procedure code is loaded from `server_side_evaluation_stored_procedure.py`. When `use_staged_packages=True`, the `IMPORTS` clause references staged ZIPs; otherwise, packages are resolved through Anaconda channels.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:112-142]()

### Wrapper Procedure: Stream Consumption

The SQL wrapper procedure `TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER` serves two purposes:

1. Calls the Python evaluation procedure
2. Consumes the stream data via a no-op DML query

```sql
-- Reference: server_side_evaluation_artifacts.py:144-165
CREATE PROCEDURE IF NOT EXISTS TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER()
    RETURNS VARCHAR
    LANGUAGE SQL
AS
    $$
BEGIN
    CALL TRULENS_RUN_DEFERRED_FEEDBACKS();
    -- The following noop insert clears the stream
    INSERT INTO {database_prefix}FEEDBACKS (
        SELECT *
        EXCLUDE (METADATA$ACTION, METADATA$ISUPDATE, METADATA$ROW_ID)
        FROM TRULENS_FEEDBACK_EVALS_STREAM
        WHERE FALSE
    );
END;
    $$
```

The no-op insert is necessary because Snowflake streams only consume data when it appears in a DML statement. The `WHERE FALSE` condition ensures no actual data is inserted.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:144-165]()

### Task: Scheduled Execution

The task `TRULENS_FEEDBACK_EVALS_TASK` runs on a 1-minute schedule and triggers the wrapper procedure when the stream contains data:

```sql
-- Reference: server_side_evaluation_artifacts.py:167-180
CREATE TASK IF NOT EXISTS TRULENS_FEEDBACK_EVALS_TASK
    WAREHOUSE = {warehouse}
    SCHEDULE = '1 MINUTE'
    ALLOW_OVERLAPPING_EXECUTION = FALSE
    SUSPEND_TASK_AFTER_NUM_FAILURES = 0
    WHEN SYSTEM$STREAM_HAS_DATA('TRULENS_FEEDBACK_EVALS_STREAM')
    AS
        CALL TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER()

ALTER TASK TRULENS_FEEDBACK_EVALS_TASK RESUME
```

Key configuration:
- `ALLOW_OVERLAPPING_EXECUTION = FALSE`: Prevents concurrent executions
- `SUSPEND_TASK_AFTER_NUM_FAILURES = 0`: Never auto-suspends on failures
- `WHEN` clause: Only executes when stream has data

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:167-180]()

## Evaluation Execution Flow

The server-side evaluation follows a multi-stage execution model triggered by changes to the feedback table.

```mermaid
sequenceDiagram
    participant App as "TruBasicApp"
    participant FeedbackTable as "TRULENS_FEEDBACKS"
    participant Stream as "TRULENS_FEEDBACK_EVALS_STREAM"
    participant Task as "TRULENS_FEEDBACK_EVALS_TASK"
    participant Wrapper as "WRAPPER procedure"
    participant StoredProc as "TRULENS_RUN_DEFERRED_FEEDBACKS"
    participant Computer as "FeedbackComputer"
    
    App->>FeedbackTable: Insert feedback row<br/>status='pending'
    FeedbackTable->>Stream: Change captured
    
    Note over Task: Scheduled check (1 minute)
    Task->>Stream: SYSTEM$STREAM_HAS_DATA()?
    Stream-->>Task: TRUE
    
    Task->>Wrapper: CALL wrapper()
    Wrapper->>StoredProc: CALL stored_procedure()
    
    StoredProc->>StoredProc: Create Snowpark session
    StoredProc->>FeedbackTable: SELECT * WHERE status='pending'
    StoredProc->>Computer: Instantiate FeedbackComputer
    
    loop For each pending feedback
        Computer->>Computer: Load feedback definition
        Computer->>Computer: Extract arguments from spans
        Computer->>Computer: Execute feedback function
        Computer->>FeedbackTable: UPDATE status='done', result
    end
    
    StoredProc-->>Wrapper: Return
    Wrapper->>Stream: Execute no-op INSERT<br/>to consume stream
    Wrapper-->>Task: Return
```

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:40-63](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:167-180]()

### Stored Procedure Internal Logic

The stored procedure (referenced but not shown in provided files) performs these operations:

1. **Session Creation**: Establishes Snowpark session using warehouse context
2. **Pending Feedback Query**: `SELECT * FROM TRULENS_FEEDBACKS WHERE status='pending'`
3. **Feedback Processing**: For each pending feedback:
   - Deserialize feedback definition from JSON
   - Load associated record and span data
   - Execute feedback function with extracted arguments
   - Compute score and reasoning
4. **Result Storage**: `UPDATE TRULENS_FEEDBACKS SET status='done', result=?, cost=? WHERE feedback_id=?`

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:289-318]()

## SnowflakeFeedback Wrapper

The `SnowflakeFeedback` class ensures that feedback functions are always executed server-side, regardless of the `FeedbackMode` setting on the application.

```mermaid
graph TB
    subgraph "Regular Feedback Flow"
        RegFeedback["Feedback(fn)"]
        FeedbackMode["FeedbackMode<br/>DEFERRED/WITH_APP/etc"]
        LocalEval["Local Evaluator<br/>or immediate execution"]
    end
    
    subgraph "SnowflakeFeedback Flow"
        SnowFeedback["SnowflakeFeedback(fn)"]
        AlwaysDeferred["Always marked<br/>for deferred execution"]
        ServerEval["Server-side<br/>stored procedure"]
    end
    
    RegFeedback --> FeedbackMode
    FeedbackMode --> LocalEval
    
    SnowFeedback --> AlwaysDeferred
    AlwaysDeferred --> ServerEval
    
    style SnowFeedback fill:#f9f9f9
    style AlwaysDeferred fill:#f9f9f9
```

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:65-78](), [tests/e2e/test_snowflake_feedback_evaluation.py:152-187]()

### Usage Pattern

```python
# Reference: test_snowflake_feedback_evaluation.py:65-72
f_snowflake = SnowflakeFeedback(
    Cortex(snowpark_session, retry_timeout=60).relevance
).on_input_output()

tru_app = TruBasicApp(
    text_to_text=lambda _: "Tokyo is the capital of Japan.",
    feedbacks=[f_snowflake],
)
```

### Provider Restrictions

`SnowflakeFeedback` only supports Cortex provider functions because the stored procedure executes within Snowflake's environment:

```python
# Reference: test_snowflake_feedback_evaluation.py:280-286
# Valid
SnowflakeFeedback(Cortex(...).relevance)

# Invalid - raises ValueError
SnowflakeFeedback(OpenAI().relevance)
# Error: SnowflakeFeedback can only support feedback functions 
#        defined in trulens-providers-cortex package
```

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:280-286]()

## Manual Evaluation Triggering

In addition to automatic task-based execution, evaluations can be triggered manually for testing or controlled execution.

### Suspending the Task

```python
# Reference: test_snowflake_feedback_evaluation.py:40-43
snowpark_session.sql(
    f"ALTER TASK {database}.{schema}.TRULENS_FEEDBACK_EVALS_TASK SUSPEND"
).collect()
```

This is useful in test scenarios to control when evaluations run.

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:40-43]()

### Calling the Stored Procedure Directly

```python
# Reference: test_snowflake_feedback_evaluation.py:60-63
snowpark_session.sql(
    f"CALL {database}.{schema}.TRULENS_RUN_DEFERRED_FEEDBACKS_WRAPPER()"
).collect()
```

This executes the evaluation procedure immediately without waiting for the task schedule.

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:60-63]()

### Waiting for Completion

```python
# Reference: test_snowflake_feedback_evaluation.py:45-58
def _wait_till_feedbacks_done(num_expected_feedbacks: int, timeout: int = 120):
    start_time = time.time()
    while time.time() - start_time < timeout:
        res = snowpark_session.sql(
            "SELECT STATUS FROM TRULENS_FEEDBACKS"
        ).collect()
        if len(res) == num_expected_feedbacks and all([
            curr.STATUS == "done" for curr in res
        ]):
            return
        time.sleep(1)
    raise ValueError("Feedback evaluation didn't complete in time!")
```

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:45-58]()

## Evaluation Result Storage

Evaluation results are stored back in the `TRULENS_FEEDBACKS` table with status and result fields updated.

| Column | Type | Description |
|--------|------|-------------|
| `feedback_id` | VARCHAR | Primary key for the feedback row |
| `status` | VARCHAR | `'pending'` → `'done'` or `'error'` |
| `result` | VARIANT | Serialized feedback result with score |
| `cost` | VARIANT | Execution cost information |
| `error` | VARCHAR | Error message if status is `'error'` |

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:45-58](), [tests/e2e/test_snowflake_feedback_evaluation.py:229-256]()

### Stream Consumption and Data Flow

After the stored procedure completes, the wrapper procedure consumes the stream data to prevent re-processing:

```sql
-- Reference: server_side_evaluation_artifacts.py:156-161
INSERT INTO {database_prefix}FEEDBACKS (
    SELECT *
    EXCLUDE (METADATA$ACTION, METADATA$ISUPDATE, METADATA$ROW_ID)
    FROM TRULENS_FEEDBACK_EVALS_STREAM
    WHERE FALSE
);
```

The test validates this behavior:

```python
# Reference: test_snowflake_feedback_evaluation.py:250-256
res = snowpark_session.sql(
    f"SELECT SYSTEM$STREAM_HAS_DATA('{database}.{schema}.TRULENS_FEEDBACK_EVALS_STREAM')"
).collect()
assert res[0][0] == False  # Stream should be empty after processing
```

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:250-256](), [src/connectors/snowflake/trulens/connectors/snowflake/utils/server_side_evaluation_artifacts.py:156-161]()

## Testing Infrastructure

The test suite validates server-side evaluation through multiple scenarios.

### Test Categories

| Test | Purpose | Key Validation |
|------|---------|----------------|
| `test_snowflake_feedback_setup` | Infrastructure creation | Stage, stream, procedures, task exist |
| `test_snowflake_feedback_ran` | End-to-end execution | Feedback computed, status updated |
| `test_stored_procedure` | Manual triggering | Direct procedure call works |
| `test_snowflake_deferred_mode` | Mixed local/server eval | Local feedbacks run locally, Snowflake feedbacks run server-side |
| `test_snowflake_feedback_is_always_deferred` | SnowflakeFeedback behavior | Always deferred regardless of FeedbackMode |
| `test_japanese` | Character encoding | Unicode handling in feedback I/O |

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:25-319]()

### Test Setup Pattern

```python
# Reference: test_snowflake_feedback_evaluation.py:21-38
class TestSnowflakeFeedbackEvaluation(SnowflakeTestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_TRULENS_OTEL_TRACING = os.getenv("TRULENS_OTEL_TRACING")
        os.environ["TRULENS_OTEL_TRACING"] = "0"  # Use traditional tables
        return super().setUpClass()
```

Tests disable OTEL tracing to use traditional table schemas (`TRULENS_FEEDBACKS`, `TRULENS_RECORDS`) rather than event tables.

**Sources:** [tests/e2e/test_snowflake_feedback_evaluation.py:25-38]()

## Package Usage in Notebooks

Snowflake Notebooks can load staged packages dynamically to use TruLens without Anaconda dependencies.

```python
# Reference: staged_packages.ipynb:33-59
def use_package(trulens_package: str, 
                zip_directory: str = "/tmp/zip",
                expanded_directory: str = "/tmp/expanded"):
    snowpark_session = get_active_session()
    get_status = snowpark_session.file.get(
        f"@TRULENS_PACKAGES_STAGE/{trulens_package}.zip", zip_directory
    )
    shutil.unpack_archive(
        f"{zip_directory}/{trulens_package}.zip", expanded_directory
    )
    sys.path.insert(0, expanded_directory)

for trulens_package in TRULENS_PACKAGES:
    use_package(trulens_package)
```

This pattern allows notebooks to use TruLens packages that are staged but not available through Anaconda.

**Sources:** [tests/e2e/data/staged_packages.ipynb:33-59](), [tests/e2e/test_snowflake_notebooks.py:36-93]()

### Notebook Test Execution

The test framework uploads notebooks and executes them in Snowflake:

```python
# Reference: test_snowflake_notebooks.py:66-93
def _upload_and_run_notebook(name: str, conda_dependencies: Sequence[str]):
    run_query(f"CREATE STAGE {_STAGE_NAME}")
    run_query(f"PUT file://{_DATA_DIRECTORY}/{name}.ipynb @{_STAGE_NAME}")
    _create_and_upload_environment_yml(conda_dependencies, tmp_directory)
    run_query(f"""
        CREATE NOTEBOOK {name}
        FROM '@{_STAGE_NAME}'
        MAIN_FILE = '{name}.ipynb'
        QUERY_WAREHOUSE = {warehouse}
    """)
    run_query(f"ALTER NOTEBOOK {name} ADD LIVE VERSION FROM LAST")
    run_query(f"EXECUTE NOTEBOOK {name}()")
```

**Sources:** [tests/e2e/test_snowflake_notebooks.py:66-93]()

## Configuration Options

The server-side evaluation pipeline is configured through `SnowflakeConnector` initialization parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `init_server_side` | `bool` | `False` | Create evaluation infrastructure |
| `init_server_side_with_staged_packages` | `bool` | `False` | Use staged ZIPs instead of Anaconda |
| `database_prefix` | `str` | `"trulens_"` | Prefix for table names |

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:72-79](), [tests/util/snowflake_test_case.py:80-124]()

### Example Configuration

```python
# Reference: snowflake_test_case.py:106-121
connector = SnowflakeConnector(
    snowpark_session=snowpark_session,
    init_server_side=True,
    init_server_side_with_staged_packages=True,
    use_account_event_table=False,  # Use traditional tables
)
session = TruSession(connector=connector)
```

This configuration creates all server-side artifacts with staged packages.

**Sources:** [tests/util/snowflake_test_case.py:106-121]()

---

# Page: Run and External Agent Management

# Run and External Agent Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/pupr_e2e_cuj.ipynb](examples/experimental/pupr_e2e_cuj.ipynb)
- [examples/experimental/snowflake_virtual_run.ipynb](examples/experimental/snowflake_virtual_run.ipynb)
- [examples/experimental/test_data/ms_marco_hard_neg_balanced.csv](examples/experimental/test_data/ms_marco_hard_neg_balanced.csv)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py)
- [src/core/trulens/core/enums.py](src/core/trulens/core/enums.py)
- [src/core/trulens/core/run.py](src/core/trulens/core/run.py)
- [tests/e2e/test_snowflake_agents_and_runs.py](tests/e2e/test_snowflake_agents_and_runs.py)
- [tests/unit/test_records_ai_obs_run.py](tests/unit/test_records_ai_obs_run.py)
- [tests/unit/test_snowflake_external_agent_dao.py](tests/unit/test_snowflake_external_agent_dao.py)
- [tests/unit/test_snowflake_run_dao.py](tests/unit/test_snowflake_run_dao.py)
- [tests/unit/test_snowflake_run_status.py](tests/unit/test_snowflake_run_status.py)
- [tests/unit/test_snowflake_sql_utils.py](tests/unit/test_snowflake_sql_utils.py)
- [tests/unit/test_virtual_run.py](tests/unit/test_virtual_run.py)

</details>



## Purpose and Scope

This page describes the Run and External Agent management system in TruLens's Snowflake integration. It covers how TruLens uses Snowflake's native AI observability infrastructure to manage application execution runs and external agent definitions through the `RunDao` and `ExternalAgentDao` data access objects, which interface with Snowflake's `SYSTEM$AIML_RUN_OPERATION` and `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` system functions.

For information about how runs are created and executed from the user-facing API, see [Python SDK API](#5.1). For details on how traces are exported to Snowflake's event table, see [OTEL Span Export to Snowflake](#4.2). For run status computation and lifecycle management within the `Run` class itself, see [Run Management System](#2.4).

---

## System Architecture

The run and agent management system provides a bridge between TruLens applications and Snowflake's native AI observability data platform objects (DPOs). `ExternalAgentDao` manages versioned application entities, while `RunDao` manages evaluation execution metadata. The `Run` class in the SDK provides lifecycle management and status tracking by interfacing with these DAOs.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph SDK["TruLens SDK (Client-Side)"]
        TruApp["TruApp<br/>(apps/app.py)"]
        Run["Run<br/>(core/run.py)"]
        RunConfig["RunConfig<br/>(core/run.py)"]
    end
    
    subgraph Connector["SnowflakeConnector"]
        InitDAO["initialize_snowflake_dao_fields()"]
    end
    
    subgraph DAOs["Data Access Objects (Client-Side)"]
        ExternalAgentDao["ExternalAgentDao<br/>(dao/external_agent.py)"]
        RunDao["RunDao<br/>(dao/run.py)"]
    end
    
    subgraph SystemFuncs["Snowflake System Functions (Server-Side)"]
        AimlRunOp["SYSTEM$AIML_RUN_OPERATION<br/>(CREATE, GET, UPDATE, DELETE, LIST)"]
        ExecuteObsRun["SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN<br/>(START_INGESTION, COMPUTE_METRICS)"]
    end
    
    subgraph DPO["Snowflake Data Platform Objects (Server-Side)"]
        ExternalAgent["EXTERNAL AGENT<br/>(Versioned App Entity)"]
        RunEntity["Run Metadata Entity<br/>(invocations, computations, metrics)"]
        EventTable["Account Event Table<br/>(OTEL Spans)"]
    end
    
    TruApp -->|"add_run(run_config)"| Run
    TruApp -->|"__init__"| InitDAO
    InitDAO -->|creates| ExternalAgentDao
    InitDAO -->|creates| RunDao
    Run -->|uses| RunDao
    
    RunConfig -->|"defines dataset_spec,<br/>mode, source_info"| Run
    
    ExternalAgentDao -->|DDL operations| ExternalAgent
    RunDao -->|"create_new_run(),<br/>get_run(),<br/>upsert_run_metadata_fields()"| AimlRunOp
    RunDao -->|"start_ingestion_query(),<br/>call_compute_metrics_query()"| ExecuteObsRun
    
    AimlRunOp -->|manages| ExternalAgent
    AimlRunOp -->|manages| RunEntity
    ExecuteObsRun -->|orchestrates ingestion| EventTable
    ExecuteObsRun -->|updates| RunEntity
    
    ExternalAgent -.version scopes.-> RunEntity
    RunEntity -.query spans from.-> EventTable
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-471](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py:11-150](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:52-644](), [src/core/trulens/core/run.py:153-296]()

---

## External Agent Management

### ExternalAgentDao

The `ExternalAgentDao` class manages Snowflake's `EXTERNAL AGENT` data platform objects, which represent versioned applications in the AI observability system. Each external agent can have multiple versions, enabling comparison of application iterations. The DAO translates Python method calls into Snowflake DDL commands.

#### Key Methods

| Method | Purpose | Snowflake DDL Command | File Reference |
|--------|---------|----------------------|----------------|
| `create_agent_if_not_exist()` | Creates agent and version if not exists | `CREATE EXTERNAL AGENT "NAME" WITH VERSION "V1"` | [dao/external_agent.py:33-65]() |
| `add_version()` | Adds new version to existing agent | `ALTER EXTERNAL AGENT "NAME" ADD VERSION "V2"` | [dao/external_agent.py:76-85]() |
| `list_agent_versions()` | Retrieves all versions | `SHOW VERSIONS IN EXTERNAL AGENT "NAME"` | [dao/external_agent.py:140-149]() |
| `drop_agent()` | Deletes entire agent | `DROP EXTERNAL AGENT "NAME"` | [dao/external_agent.py:67-74]() |
| `drop_current_version()` | Removes specific version | `ALTER EXTERNAL AGENT "NAME" DROP VERSION "V1"` | [dao/external_agent.py:87-118]() |
| `check_agent_exists()` | Checks if agent exists | `SHOW EXTERNAL AGENTS` | [dao/external_agent.py:129-138]() |

#### External Agent Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant TruApp["TruApp"]
    participant Connector["SnowflakeConnector"]
    participant DAO["ExternalAgentDao"]
    participant SF["Snowflake DDL Engine"]
    
    User->>TruApp: "TruApp(app, app_name='MY_APP',<br/>app_version='v1', connector=sf_conn)"
    TruApp->>Connector: "initialize_snowflake_dao_fields(<br/>object_type='EXTERNAL AGENT',<br/>app_name, app_version)"
    Connector->>DAO: "new ExternalAgentDao(snowpark_session)"
    Connector->>DAO: "create_agent_if_not_exist(name, version)"
    
    DAO->>DAO: "check_agent_exists(name)"
    DAO->>DAO: "_list_agents()"
    DAO->>SF: "SHOW EXTERNAL AGENTS"
    SF-->>DAO: "pd.DataFrame(['MY_APP', ...])"
    
    alt Agent does not exist
        DAO->>DAO: "_create_new_agent(resolved_name, version)"
        DAO->>SF: "CREATE EXTERNAL AGENT \"MY_APP\"<br/>WITH VERSION \"v1\""
        SF-->>DAO: success
    else Agent exists
        DAO->>DAO: "list_agent_versions(resolved_name)"
        DAO->>SF: "SHOW VERSIONS IN<br/>EXTERNAL AGENT \"MY_APP\""
        SF-->>DAO: "pd.DataFrame(['v1', ...])"
        alt Version does not exist
            DAO->>DAO: "add_version(resolved_name, 'v2')"
            DAO->>SF: "ALTER EXTERNAL AGENT \"MY_APP\"<br/>ADD VERSION \"v2\""
            SF-->>DAO: success
        end
    end
    
    DAO-->>Connector: "(resolved_name='MY_APP', version='v1')"
    Connector-->>TruApp: "(ExternalAgentDao, RunDao,<br/>resolved_name, version)"
    TruApp->>TruApp: "Store as snowflake_app_dao,<br/>snowflake_run_dao,<br/>snowflake_object_name,<br/>snowflake_object_version"
    TruApp-->>User: "TruApp instance ready"
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py:33-65](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py:22-31](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-471]()

#### Agent Identifier Normalization

External agent names are normalized to uppercase following Snowflake's unquoted identifier conventions. All agent operations use quoted identifiers to preserve exact casing.

```python
# Example from ExternalAgentDao
resolved_name = name.upper()  # "my_agent" -> "MY_AGENT"
query = f'CREATE EXTERNAL AGENT "{resolved_name}" WITH VERSION "{version}";'
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py:43-46](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py:22-31]()

---

## Run Management

### RunDao

The `RunDao` class manages run metadata entities in Snowflake through the `SYSTEM$AIML_RUN_OPERATION` system function. Unlike `ExternalAgentDao` which uses DDL, `RunDao` uses JSON payloads to interact with the system function. Runs represent evaluation executions, tracking invocations, computations, and metrics.

#### Core Operations

The `RunDao` provides CRUD operations for run entities via `SYSTEM$AIML_RUN_OPERATION`:

| Operation | Method | System Function Call | File Reference |
|-----------|--------|---------------------|----------------|
| Create | `create_new_run()` | `SYSTEM$AIML_RUN_OPERATION('CREATE', json_payload)` | [dao/run.py:71-166]() |
| Read | `get_run()` | `SYSTEM$AIML_RUN_OPERATION('GET', json_payload)` | [dao/run.py:167-208]() |
| Update | `upsert_run_metadata_fields()` | `SYSTEM$AIML_RUN_OPERATION('UPDATE', json_payload)` | [dao/run.py:401-500]() |
| Delete | `delete_run()` | `SYSTEM$AIML_RUN_OPERATION('DELETE', json_payload)` | [dao/run.py:502-540]() |
| List | `list_all_runs()` | `SYSTEM$AIML_RUN_OPERATION('LIST', json_payload)` | [dao/run.py:209-236]() |

#### Orchestration Operations

The `RunDao` also triggers background processing tasks via `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN`:

| Operation | Method | Purpose | File Reference |
|-----------|--------|---------|----------------|
| Start Ingestion | `start_ingestion_query()` | Initiates trace ingestion from event table | [dao/run.py:541-594]() |
| Compute Metrics | `call_compute_metrics_query()` | Triggers server-side metric computation | [dao/run.py:595-644]() |

#### Run Creation and Metadata Structure

When `RunDao.create_new_run()` is called, it constructs a JSON payload that defines the run's configuration and initializes empty metadata containers:

```python
# Payload structure from RunDao.create_new_run() [dao/run.py:106-142]
req_payload = {
    "object_name": object_name,        # External agent name (e.g., "MY_RAG_APP")
    "object_type": object_type,        # "EXTERNAL AGENT"
    "object_version": object_version,  # Agent version (e.g., "v1.0")
    "run_name": run_name,              # Unique run identifier (e.g., "baseline_eval")
    "description": description,        # Optional description
    "run_metadata": {
        "labels": [label],             # List of labels (e.g., ["baseline"])
        "llm_judge_name": llm_judge_name,  # Default: "llama3.1-70b"
        "mode": mode.value,            # "APP_INVOCATION" or "LOG_INGESTION"
        "invocations": {},             # Maps invocation_id -> InvocationMetadata
        "computations": {},            # Maps computation_id -> ComputationMetadata
        "metrics": {}                  # Maps metric_id -> MetricsMetadata
    },
    "source_info": {
        "name": dataset_name,          # Table name or dataframe identifier
        "column_spec": dataset_spec,   # Maps span attributes to column names
        "source_type": source_type     # "TABLE" or "DATAFRAME"
    }
}

# Sent to Snowflake via:
query = "SELECT SYSTEM$AIML_RUN_OPERATION('CREATE', ?);"
execute_query(self.session, query, parameters=(json.dumps(req_payload),))
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:71-166](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:106-142]()

#### Hierarchical Metadata Management

Run metadata is organized hierarchically with three main entry types:

```mermaid
graph LR
    RunMetadata["run_metadata"]
    
    RunMetadata --> Invocations["invocations<br/>{invocation_id: {...}}"]
    RunMetadata --> Computations["computations<br/>{computation_id: {...}}"]
    RunMetadata --> Metrics["metrics<br/>{metric_id: {...}}"]
    
    Invocations --> InvFields["• id<br/>• input_records_count<br/>• start_time_ms<br/>• end_time_ms<br/>• completion_status"]
    
    Computations --> CompFields["• id<br/>• query_id<br/>• start_time_ms<br/>• end_time_ms"]
    
    Metrics --> MetFields["• id<br/>• name<br/>• completion_status<br/>• computation_id"]
```

**Sources:** [src/core/trulens/core/run.py:247-276](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:321-399]()

#### Field Mask Update Pattern

The `upsert_run_metadata_fields()` method uses a field mask pattern for partial updates:

```python
# Example: Updating nested fields with dot notation
field_updates = {
    "invocations.inv_1.completion_status.record_count": 100,
    "metrics.met_1.completion_status.status": "COMPLETED",
    "labels": ["new_label"]
}

# Internally converted to nested structure and field masks:
# invocation_masks = {"inv_1": ["completion_status.record_count"]}
# metric_masks = {"met_1": ["completion_status.status"]}
```

This enables atomic updates to specific fields without overwriting the entire metadata structure.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:401-500](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:321-399]()

---

## SYSTEM$AIML_RUN_OPERATION

The `SYSTEM$AIML_RUN_OPERATION` Snowflake system function provides the interface for all run CRUD operations. The `RunDao` and `ExternalAgentDao` serialize requests as JSON payloads.

### Function Signature

```sql
SELECT SYSTEM$AIML_RUN_OPERATION('{method}', ?);
```

Where `{method}` is one of: `CREATE`, `GET`, `UPDATE`, `DELETE`, `LIST`

### Request/Response Flow

```mermaid
sequenceDiagram
    participant DAO as RunDao
    participant Session as Snowpark Session
    participant SF as Snowflake
    participant DPO as Run Metadata DPO
    
    DAO->>DAO: Build request payload (dict)
    DAO->>DAO: json.dumps(req_payload)
    
    DAO->>Session: sql(query, params=(json_str,))
    Session->>SF: SYSTEM$AIML_RUN_OPERATION('CREATE', payload)
    
    SF->>DPO: Validate and store
    DPO-->>SF: Success/Error
    
    SF-->>Session: Result DataFrame
    Session-->>DAO: pandas DataFrame
    
    alt Operation is CREATE or GET
        DAO->>DAO: Parse result JSON
        DAO-->>DAO: Return metadata
    end
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:21-28](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:145-165]()

### Example Payloads

**CREATE Payload:**
```json
{
    "object_name": "MY_AGENT",
    "object_type": "EXTERNAL AGENT",
    "object_version": "V1",
    "run_name": "evaluation_run_1",
    "description": "Baseline evaluation",
    "run_metadata": {
        "labels": ["baseline"],
        "llm_judge_name": "llama3.1-70b",
        "mode": "APP_INVOCATION"
    },
    "source_info": {
        "name": "my_dataset_table",
        "column_spec": {"input": "query", "ground_truth_output": "answer"},
        "source_type": "TABLE"
    }
}
```

**UPDATE Payload:**
```json
{
    "object_name": "MY_AGENT",
    "run_name": "evaluation_run_1",
    "invocation_field_masks": {
        "invocation_1": ["completion_status.record_count", "end_time_ms"]
    },
    "metric_field_masks": {
        "metric_1": ["completion_status.status"]
    },
    "run_metadata": {
        "invocations": {
            "invocation_1": {
                "id": "invocation_1",
                "completion_status": {"record_count": 50},
                "end_time_ms": 1234567890
            }
        },
        "metrics": {
            "metric_1": {
                "id": "metric_1",
                "completion_status": {"status": "COMPLETED"}
            }
        }
    }
}
```

**Sources:** [tests/unit/test_snowflake_run_dao.py:44-60](), [tests/unit/test_snowflake_run_dao.py:274-319]()

---

## Task Orchestration Integration

### SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN

While `SYSTEM$AIML_RUN_OPERATION` manages run metadata, `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` triggers background processing for ingestion and metric computation:

```python
# From RunDao.start_ingestion_query()
sql_cmd = self.session.sql(
    f"""
    CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(
        OBJECT_CONSTRUCT(
            'object_name', ?,
            'object_type', ?,
            'object_version', ?
        ),
        OBJECT_CONSTRUCT(
            'run_name', ?
        ),
        OBJECT_CONSTRUCT('type', 'STAGE_FILE', 'input_record_count', ?),
        ARRAY_CONSTRUCT(),
        ARRAY_CONSTRUCT('START_INGESTION')
    );
    """,
    params=[object_name, object_type, object_version, run_name, input_records_count]
)
```

This function call initiates asynchronous processing:
1. **START_INGESTION**: Waits for telemetry data to arrive in event table
2. **COMPUTE_METRICS**: Executes metric computations on ingested traces

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-594](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:595-644]()

### Evaluation Phases

```mermaid
stateDiagram-v2
    [*] --> Created: create_new_run()
    Created --> IngestionStarted: start_ingestion_query()
    IngestionStarted --> IngestionProcessing: Task detects spans
    IngestionProcessing --> IngestionComplete: All spans ingested
    IngestionComplete --> MetricsStarted: call_compute_metrics_query()
    MetricsStarted --> MetricsProcessing: Task executes metrics
    MetricsProcessing --> MetricsComplete: All metrics computed
    MetricsComplete --> [*]
    
    note right of Created
        run_metadata.invocations = {}
        run_metadata.metrics = {}
    end note
    
    note right of IngestionComplete
        run_metadata.invocations updated
        with completion_status
    end note
    
    note right of MetricsComplete
        run_metadata.metrics updated
        with completion_status
    end note
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:46-50](), [src/core/trulens/core/run.py:568-692]()

---

## Run Lifecycle Management

### Run Status Computation (SDK-Side Logic)

The `Run` class in the SDK computes its status by querying metadata from the Snowflake DPO and analyzing the state of invocations and metrics. Status computation happens entirely in the SDK client, not in Snowflake. The `Run.get_status()` method implements this logic:

```mermaid
graph TD
    GetStatus["Run.get_status()<br/>[run.py:1276-1405]"]
    GetStatus --> FetchMeta["run_dao.get_run()<br/>Fetch run_metadata from Snowflake"]
    
    FetchMeta --> CheckInv{"run_metadata<br/>.invocations<br/>exists?"}
    
    CheckInv -->|No| ReturnCreated["Return RunStatus.CREATED"]
    CheckInv -->|Yes| ComputeInv["_compute_latest_invocation_status()<br/>[run.py:455-481]"]
    
    ComputeInv --> InvStatus{"latest_invocation<br/>.completion_status<br/>.status"}
    InvStatus -->|COMPLETED| InvComplete["RunStatus.INVOCATION_COMPLETED"]
    InvStatus -->|PARTIALLY_COMPLETED| InvPartial["RunStatus.INVOCATION_PARTIALLY_COMPLETED"]
    InvStatus -->|STARTED| InvInProgress["RunStatus.INVOCATION_IN_PROGRESS"]
    InvStatus -->|FAILED| InvFailed["RunStatus.FAILED"]
    
    InvComplete --> CheckMetrics{"run_metadata<br/>.metrics<br/>exists?"}
    InvPartial --> CheckMetrics
    
    CheckMetrics -->|No| ReturnInvStatus["Return invocation status"]
    CheckMetrics -->|Yes| ComputeMetrics["_compute_overall_computations_status()<br/>[run.py:537-567]"]
    
    ComputeMetrics --> AllComplete{"All metrics<br/>status==COMPLETED?"}
    AllComplete -->|"Yes && inv==COMPLETED"| ReturnCompleted["Return RunStatus.COMPLETED"]
    AllComplete -->|"Yes && inv==PARTIAL"| ReturnPartialComplete["Return RunStatus.PARTIALLY_COMPLETED"]
    AllComplete -->|No| CheckInProgress["any(metric.status==STARTED)"]
    CheckInProgress -->|Yes| ReturnCompInProgress["Return RunStatus.COMPUTATION_IN_PROGRESS"]
    CheckInProgress -->|No| CheckMixed["Check mixed COMPLETED/FAILED"]
    CheckMixed --> ReturnMixedStatus["Return RunStatus.PARTIALLY_COMPLETED<br/>or RunStatus.FAILED"]
```

**Sources:** [src/core/trulens/core/run.py:1276-1405](), [src/core/trulens/core/run.py:455-481](), [src/core/trulens/core/run.py:537-567]()

### RunStatus Enum Values

| Status | Meaning | Transition Conditions |
|--------|---------|----------------------|
| `CREATED` | Run entity exists but no invocations started | Initial state after `create_new_run()` |
| `INVOCATION_IN_PROGRESS` | Application is executing or traces are being ingested | Latest invocation has `STARTED` completion status |
| `INVOCATION_COMPLETED` | All traces successfully ingested | Latest invocation has `COMPLETED` completion status |
| `INVOCATION_PARTIALLY_COMPLETED` | Some traces failed to ingest | Latest invocation has `PARTIALLY_COMPLETED` status |
| `COMPUTATION_IN_PROGRESS` | Metrics are being computed | Any metric has `STARTED` status |
| `COMPLETED` | All invocations and metrics completed successfully | All metrics `COMPLETED` and invocation `COMPLETED` |
| `PARTIALLY_COMPLETED` | Some operations failed | Mixed metric statuses or invocation partially completed |
| `FAILED` | Critical failure occurred | Invocation or all metrics marked `FAILED` |
| `CANCELLED` | User cancelled the run | Entity-level `run_status` set to `CANCELLED` |

**Sources:** [src/core/trulens/core/run.py:97-114](), [tests/unit/test_snowflake_run_status.py:1-647]()

### State Validation for Operations

Before starting new operations, the `Run` class validates the current state to prevent conflicting operations. These validation methods are called by `Run.start()` and `Run.compute_metrics()`:

```python
# From Run._can_start_new_invocation() [run.py:408-421]
def _can_start_new_invocation(self, current_run_status: RunStatus) -> bool:
    """Check if the run is in a state that allows starting a new invocation."""
    if self._is_cancelled():
        logger.warning("Cannot start a new invocation for a cancelled run.")
        return False
    
    return current_run_status in [
        RunStatus.CREATED,
        RunStatus.INVOCATION_PARTIALLY_COMPLETED,
        RunStatus.FAILED,
        RunStatus.UNKNOWN,
    ]

# From Run._can_start_new_metric_computation() [run.py:423-447]
def _can_start_new_metric_computation(self, current_run_status: RunStatus) -> bool:
    """Check if the run is in a state that allows starting new metric computation."""
    if self._is_cancelled():
        logger.warning("Cannot start a new metric computation for a cancelled run.")
        return False
    
    if current_run_status == RunStatus.COMPUTATION_IN_PROGRESS:
        logger.warning("Previous computation(s) still in progress. Starting another...")
    
    return current_run_status in [
        RunStatus.INVOCATION_COMPLETED,
        RunStatus.INVOCATION_PARTIALLY_COMPLETED,
        RunStatus.COMPUTATION_IN_PROGRESS,
        RunStatus.COMPLETED,
        RunStatus.PARTIALLY_COMPLETED,
        RunStatus.FAILED,
    ]
```

This prevents conflicting operations and ensures clean state transitions. For example, you cannot start a new invocation while `INVOCATION_IN_PROGRESS`, and you cannot compute metrics before invocation completes.

**Sources:** [src/core/trulens/core/run.py:408-447]()

---

## Integration with TruApp

### Initialization Flow

When a `TruApp` is created with a `SnowflakeConnector`, it automatically initializes the agent and run management infrastructure:

```mermaid
sequenceDiagram
    participant User
    participant TruApp
    participant Connector as SnowflakeConnector
    participant ExtDAO as ExternalAgentDao
    participant RunDAO as RunDao
    
    User->>TruApp: TruApp(app, app_name, app_version,<br/>connector=sf_connector)
    
    TruApp->>Connector: initialize_snowflake_dao_fields(<br/>object_type="EXTERNAL AGENT",<br/>app_name, app_version)
    
    Connector->>ExtDAO: __init__(snowpark_session)
    Connector->>RunDAO: __init__(snowpark_session)
    
    Connector->>ExtDAO: create_agent_if_not_exist(<br/>name=app_name, version=app_version)
    ExtDAO-->>Connector: (resolved_name, resolved_version)
    
    Connector-->>TruApp: (ExtDAO, RunDAO, name, version)
    
    TruApp->>TruApp: Store as:<br/>• snowflake_app_dao<br/>• snowflake_run_dao<br/>• snowflake_object_name<br/>• snowflake_object_version
    
    TruApp-->>User: TruApp instance ready
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:437-471](), [src/apps/app/trulens/apps/app.py:1-1500]()

### Run Creation from TruApp

```python
# User-facing API
run_config = RunConfig(
    run_name="my_evaluation",
    dataset_name="my_table",
    source_type="TABLE",
    dataset_spec={
        "input": "query_col",
        "ground_truth_output": "answer_col"
    }
)

run = tru_app.add_run(run_config=run_config)
```

Internally, `TruApp.add_run()` calls:
1. `RunDao.create_new_run()` to create the DPO entity
2. Constructs a `Run` instance with references to both DAOs
3. Returns the `Run` object for lifecycle management

**Sources:** [src/apps/app/trulens/apps/app.py:1-1500](), [examples/experimental/pupr_e2e_cuj.ipynb:298-321]()

---

## Query Execution Patterns

### Parameterized Queries

All DAO operations use parameterized queries with `qmark` style binding to prevent SQL injection:

```python
# From RunDao.get_run()
req_payload_json = json.dumps(req_payload)
query = AIML_RUN_OPS_SYS_FUNC_TEMPLATE.format(method=METHOD_GET)
# query = "SELECT SYSTEM$AIML_RUN_OPERATION('GET', ?);"

result_df = execute_query(
    self.session,
    query,
    parameters=(req_payload_json,)  # Tuple of parameters
)
```

The `execute_query()` utility handles both SELECT and non-SELECT statements:

```python
# From sql_utils.execute_query()
if query.strip().upper().startswith("SELECT"):
    df = session.sql(query, params=parameters).to_pandas()
else:
    result = session.sql(query, params=parameters).collect()
    # Convert Row objects to DataFrame
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:167-208](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py:46-74]()

### Identifier Escaping

For DDL operations (CREATE EXTERNAL AGENT, ALTER, etc.), identifiers are double-quoted and escaped:

```python
# From sql_utils.py
def escape_quotes(unescaped: str) -> str:
    return unescaped.replace('"', '""')

def double_quote_identifier(identifier: str) -> str:
    return '"' + escape_quotes(identifier) + '"'
```

This ensures special characters in names are handled correctly.

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py:22-44]()

---

## Error Handling and Validation

### ObjectType Validation

The `ObjectType` enum ensures only valid Snowflake object types are used:

```python
# From enums.py
class ObjectType(str, Enum):
    EXTERNAL_AGENT = "EXTERNAL AGENT"
    
    @classmethod
    def is_valid_object(cls, key) -> bool:
        return key in cls.__members__.values()

# Usage in SnowflakeConnector.initialize_snowflake_dao_fields()
if not ObjectType.is_valid_object(object_type):
    raise ValueError(f"Invalid object_type: {object_type}")
```

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py:4-11](), [src/connectors/snowflake/trulens/connectors/snowflake/connector.py:445-448]()

### Run Validation

Validation occurs at multiple levels:

1. **Dataset Spec Validation**: Column mappings must use valid span attribute names
2. **State Validation**: Operations check run status before executing
3. **Metadata Consistency**: Field masks ensure only declared fields are updated

```python
# From Run.validate_dataset_spec()
def validate_dataset_spec(dataset_spec: Dict[str, str]) -> Dict[str, str]:
    normalized_spec = {}
    for key, value in dataset_spec.items():
        normalized_key = key.lower()
        normalized_spec[normalized_key] = value
    return normalized_spec
```

**Sources:** [src/core/trulens/core/run.py:125-150](), [src/core/trulens/core/run.py:407-446]()

---

## Usage Examples

### Creating and Managing an External Agent

```python
from trulens.connectors.snowflake import SnowflakeConnector
from snowflake.snowpark import Session

# Initialize connector
session = Session.builder.configs(connection_params).create()
connector = SnowflakeConnector(snowpark_session=session)

# Initialize DAOs (done automatically by SnowflakeConnector.initialize_snowflake_dao_fields)
object_type = "EXTERNAL AGENT"
app_name = "my_rag_app"
app_version = "v1.0"

agent_dao, run_dao, resolved_name, resolved_version = \
    connector.initialize_snowflake_dao_fields(object_type, app_name, app_version)

# List versions
versions_df = agent_dao.list_agent_versions(app_name)

# Add new version
agent_dao.add_version(resolved_name, "v1.1")

# Drop version (cannot drop DEFAULT version)
agent_dao.drop_current_version(app_name)
```

**Sources:** [tests/e2e/test_snowflake_agents_and_runs.py:73-110]()

### Creating and Executing a Run

```python
from trulens.core.run import RunConfig, Run
from trulens.core.enums import Mode

# Create run configuration
run_config = RunConfig(
    run_name="baseline_eval",
    dataset_name="evaluation_data",
    source_type="TABLE",
    dataset_spec={
        "input": "query",
        "record_root.ground_truth_output": "expected_answer",
        "retrieval.retrieved_contexts": "contexts"
    },
    mode=Mode.APP_INVOCATION,
    description="Baseline evaluation run",
    label="baseline"
)

# Create run entity
run = tru_app.add_run(run_config=run_config)

# Check status
status = run.get_status()  # Returns RunStatus enum

# Start execution (invokes app on dataset)
run.start(input_df=evaluation_dataframe)

# Monitor status
while run.get_status() in [RunStatus.INVOCATION_IN_PROGRESS, 
                            RunStatus.COMPUTATION_IN_PROGRESS]:
    time.sleep(5)

# Get final metadata
metadata = run.describe()
```

**Sources:** [examples/experimental/pupr_e2e_cuj.ipynb:298-376](), [tests/e2e/test_snowflake_agents_and_runs.py:117-239]()

### LOG_INGESTION Mode (Virtual Runs)

For creating runs from existing data without executing the application:

```python
# Configure for log ingestion
run_config = RunConfig(
    run_name="existing_data_eval",
    dataset_name="historical_traces_table",
    source_type="TABLE",
    mode=Mode.LOG_INGESTION,  # Virtual run mode
    dataset_spec={
        "record_root.input": "query_column",
        "record_root.output": "output_column",
        "retrieval.retrieved_contexts": "contexts_column"
    }
)

# Create run (app=None for virtual runs)
tru_app = TruApp(app=None, app_name="historical_app", connector=connector)
virtual_run = tru_app.add_run(run_config=run_config)

# Creates spans from existing data
virtual_run.start()  # No actual app invocation
```

**Sources:** [examples/experimental/snowflake_virtual_run.ipynb:95-155](), [src/core/trulens/core/run.py:693-856]()

---

# Page: Cortex Provider Integration

# Cortex Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/dummy_example.ipynb](examples/experimental/dummy_example.ipynb)
- [src/core/trulens/core/feedback/endpoint.py](src/core/trulens/core/feedback/endpoint.py)
- [src/core/trulens/core/schema/record.py](src/core/trulens/core/schema/record.py)
- [src/core/trulens/core/utils/containers.py](src/core/trulens/core/utils/containers.py)
- [src/core/trulens/core/utils/json.py](src/core/trulens/core/utils/json.py)
- [src/core/trulens/core/utils/serial.py](src/core/trulens/core/utils/serial.py)
- [src/core/trulens/core/utils/text.py](src/core/trulens/core/utils/text.py)
- [src/feedback/trulens/feedback/dummy/endpoint.py](src/feedback/trulens/feedback/dummy/endpoint.py)
- [src/providers/bedrock/trulens/providers/bedrock/endpoint.py](src/providers/bedrock/trulens/providers/bedrock/endpoint.py)
- [src/providers/bedrock/trulens/providers/bedrock/provider.py](src/providers/bedrock/trulens/providers/bedrock/provider.py)
- [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json](src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json)
- [src/providers/cortex/trulens/providers/cortex/endpoint.py](src/providers/cortex/trulens/providers/cortex/endpoint.py)
- [src/providers/cortex/trulens/providers/cortex/provider.py](src/providers/cortex/trulens/providers/cortex/provider.py)
- [src/providers/huggingface/trulens/providers/huggingface/endpoint.py](src/providers/huggingface/trulens/providers/huggingface/endpoint.py)
- [src/providers/langchain/trulens/providers/langchain/endpoint.py](src/providers/langchain/trulens/providers/langchain/endpoint.py)
- [src/providers/litellm/trulens/providers/litellm/endpoint.py](src/providers/litellm/trulens/providers/litellm/endpoint.py)
- [src/providers/openai/trulens/providers/openai/endpoint.py](src/providers/openai/trulens/providers/openai/endpoint.py)
- [src/trulens_eval/trulens_eval/feedback/prompts.py](src/trulens_eval/trulens_eval/feedback/prompts.py)
- [tests/unit/test_none_model_name.py](tests/unit/test_none_model_name.py)
- [tests/unit/test_serial_repr.py](tests/unit/test_serial_repr.py)

</details>



This page describes the `Cortex` LLM provider and its associated `CortexEndpoint` infrastructure, covering how TruLens uses the Snowflake Cortex COMPLETE function to run LLM-based feedback evaluations, and how token usage and credit costs are tracked.

This page is scoped to the provider-level integration in the `trulens-providers-cortex` package. For the broader Snowflake integration (connectors, event tables, server-side evaluation, run management), see page [4](). For the general `Endpoint` and `EndpointCallback` abstraction that `CortexEndpoint` builds on, see page [6.6]().

---

## Package Location

The Cortex provider lives in:

```
src/providers/cortex/trulens/providers/cortex/
  provider.py
  endpoint.py
  config/
    cortex_model_costs.json
```

---

## Class Hierarchy

**Class relationships in the Cortex provider:**

```mermaid
classDiagram
    class "LLMProvider" {
        +_create_chat_completion()
        +generate_score()
        +generate_score_and_reasons()
    }
    class "Cortex" {
        +model_engine: str
        +endpoint: CortexEndpoint
        +snowpark_session: Session
        +retry_timeout: Optional[float]
        +DEFAULT_MODEL_ENGINE: ClassVar[str]
        +DEFAULT_SNOWPARK_SESSION: Optional[Session]
        +_invoke_cortex_complete()
        +_create_chat_completion()
        +_get_answer_agreement()
    }
    class "Endpoint" {
        +name: str
        +rpm: float
        +global_callback: EndpointCallback
        +run_in_pace()
        +track_cost()
        +handle_wrapped_call()
    }
    class "CortexEndpoint" {
        +__init__()
        +handle_wrapped_call()
    }
    class "EndpointCallback" {
        +cost: Cost
        +handle_generation()
        +handle_classification()
    }
    class "CortexCallback" {
        +_model_costs: Optional[dict]
        +_compute_credits_consumed()
        +handle_generation()
    }
    class "CortexCostComputer" {
        +handle_response()
    }

    LLMProvider <|-- Cortex
    Endpoint <|-- CortexEndpoint
    EndpointCallback <|-- CortexCallback
    Cortex --> CortexEndpoint
    CortexEndpoint --> CortexCallback
    CortexCostComputer --> CortexCallback
```

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:1-248](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:1-184]()

---

## The `Cortex` Provider

**File:** `src/providers/cortex/trulens/providers/cortex/provider.py`

`Cortex` is a concrete `LLMProvider` that routes all chat completion calls through `snowflake.cortex.complete`. It implements the `_create_chat_completion` method required by `LLMProvider`, delegating the actual call to `_invoke_cortex_complete`.

### Key Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `model_engine` | `str` | `"llama3.1-8b"` | Cortex model to use for completions |
| `endpoint` | `CortexEndpoint` | auto-created | Handles pacing, retries, and cost tracking |
| `snowpark_session` | `Session` | resolved at init | Active Snowflake Snowpark session |
| `retry_timeout` | `Optional[float]` | `None` | Timeout passed to `complete()` |
| `DEFAULT_MODEL_ENGINE` | `ClassVar[str]` | `"llama3.1-8b"` | Class-level default model |
| `DEFAULT_SNOWPARK_SESSION` | `Optional[Session]` | `None` | Class-level session override |

### Session Resolution

The `__init__` method resolves the Snowpark session using a priority order:

[src/providers/cortex/trulens/providers/cortex/provider.py:113-135]()

```mermaid
flowchart TD
    A["snowpark_session argument provided?"] -- "Yes" --> E["Use provided session"]
    A -- "No" --> B["DEFAULT_SNOWPARK_SESSION set on class?"]
    B -- "Yes" --> E
    B -- "No" --> C["context.get_active_session()"]
    C -- "success" --> E
    C -- "SnowparkSessionException" --> D["Raise ValueError"]
```

This design allows:
- **Client-side use**: pass a `Session` explicitly or set `Cortex.DEFAULT_SNOWPARK_SESSION`
- **Server-side use** (inside a Snowflake warehouse stored procedure): rely on `context.get_active_session()`, which returns the single ambient session

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:93-138]()

### `_invoke_cortex_complete`

[src/providers/cortex/trulens/providers/cortex/provider.py:140-195]()

This internal method:
1. Constructs a `CompleteOptions` object with `temperature` (and optionally a JSON `response_format` schema if `snowflake-ml-python >= 1.8.0`)
2. Calls `snowflake.cortex.complete()` with `stream=False`
3. If `response_format` is a `pydantic.BaseModel` subclass, attempts `model_validate_json` on the response string
4. Handles a legacy response format (pre-`snowflake-ml-python 1.7.1`) by parsing `choices[0]["messages"]` from the JSON

### `_create_chat_completion`

[src/providers/cortex/trulens/providers/cortex/provider.py:197-217]()

The `LLMProvider` interface method. It normalizes `prompt` or `messages` into the Cortex message format and dispatches to `_invoke_cortex_complete`. Defaults: `model=self.model_engine`, `temperature=0.0`.

### `_get_answer_agreement`

[src/providers/cortex/trulens/providers/cortex/provider.py:219-247]()

A multi-turn prompt using `feedback_prompts.AGREEMENT_SYSTEM`. Calls `self.endpoint.run_in_pace(...)` directly to apply pacing and retry logic, rather than going through `_create_chat_completion`.

---

## The `CortexEndpoint`

**File:** `src/providers/cortex/trulens/providers/cortex/endpoint.py`

`CortexEndpoint` extends the base `Endpoint` class and is responsible for:
- Setting `callback_class = CortexCallback`
- Instrumenting `SSEClient.events` from `snowflake.cortex._sse_client` to intercept streaming HTTP responses
- Parsing those events in `handle_wrapped_call` to extract usage data

### Instrumentation

[src/providers/cortex/trulens/providers/cortex/endpoint.py:134-143]()

```python
self._instrument_class(SSEClient, "events")
```

`SSEClient` is the internal Snowflake Cortex HTTP client. By hooking `events`, the endpoint observes each server-sent event (SSE) chunk returned by the REST COMPLETE API.

### `handle_wrapped_call`

[src/providers/cortex/trulens/providers/cortex/endpoint.py:145-183]()

Called after each invocation of the instrumented `SSEClient.events` method. It:
1. Parses each event's `.data` field as JSON
2. Checks for a `usage` field combined with `finish_reason == "stop"` to identify the final chunk
3. Calls `global_callback.handle_generation(response_dict)` and (if inside a `track_cost` scope) `callback.handle_generation(response_dict)`

**Call flow during a single Cortex COMPLETE request:**

```mermaid
sequenceDiagram
    participant "Cortex._create_chat_completion" as Provider
    participant "CortexEndpoint.run_in_pace" as Endpoint
    participant "snowflake.cortex.complete" as CortexAPI
    participant "SSEClient.events (instrumented)" as SSE
    participant "CortexEndpoint.handle_wrapped_call" as HWC
    participant "CortexCallback.handle_generation" as Callback

    Provider ->> Endpoint: "run_in_pace(func)"
    Endpoint ->> CortexAPI: "complete(model, prompt, options, session)"
    CortexAPI ->> SSE: "stream events"
    SSE ->> HWC: "each Event object"
    HWC ->> HWC: "parse JSON, find finish_reason=stop"
    HWC ->> Callback: "handle_generation(response_dict)"
    Callback ->> Callback: "_compute_credits_consumed(model, n_tokens)"
    Callback -->> HWC: "cost updated"
    HWC -->> Provider: "return Event"
```

Sources: [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-183]()

---

## The `CortexCallback`

**File:** `src/providers/cortex/trulens/providers/cortex/endpoint.py`

`CortexCallback` extends `EndpointCallback` and accumulates cost data for a single tracked evaluation call.

### `handle_generation`

[src/providers/cortex/trulens/providers/cortex/endpoint.py:96-131]()

Extracts the `usage` dict from the Cortex response and maps fields:

| Cortex response field | `Cost` attribute |
|---|---|
| `total_tokens` | `n_tokens` |
| `guardrails_tokens` | `n_cortex_guardrails_tokens` |
| `prompt_tokens` | `n_prompt_tokens` |
| `completion_tokens` | `n_completion_tokens` |

Also sets `cost_currency = "Snowflake credits"` and computes the credit cost via `_compute_credits_consumed`.

### `_compute_credits_consumed`

[src/providers/cortex/trulens/providers/cortex/endpoint.py:64-94]()

Loads `cortex_model_costs.json` on first call (lazy singleton), then computes:

```
credits = cost_per_million_tokens[model_name] * n_tokens / 1_000_000
```

Returns `0.0` on any error (unknown model, missing file) with a logged error message.

---

## The `CortexCostComputer`

**File:** `src/providers/cortex/trulens/providers/cortex/endpoint.py`

`CortexCostComputer` is a standalone static utility class (not tied to a tracked scope) used by OTel span processors to compute cost attributes from a raw SSE response stream.

[src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57]()

`handle_response(response)` iterates the SSE stream, finds the final event with usage data, and returns a dict with `SpanAttributes.COST.*` keys:

| Key | Value |
|---|---|
| `SpanAttributes.COST.MODEL` | `data["model"]` |
| `SpanAttributes.COST.CURRENCY` | `"Snowflake credits"` |
| `SpanAttributes.COST.COST` | computed credits |
| `SpanAttributes.COST.NUM_TOKENS` | `usage["total_tokens"]` |
| `SpanAttributes.COST.NUM_PROMPT_TOKENS` | `usage["prompt_tokens"]` |
| `SpanAttributes.COST.NUM_COMPLETION_TOKENS` | `usage["completion_tokens"]` |

Sources: [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57]()

---

## Cost Configuration: `cortex_model_costs.json`

**File:** `src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json`

Stores per-1M-token credit costs for each supported Cortex model. `CortexCallback._compute_credits_consumed` reads this file.

| Model | Credits / 1M tokens |
|---|---|
| `mistral-large` | 5.10 |
| `deepseek-r1` | 1.03 |
| `llama3.1-405b` | 3.00 |
| `claude-3-5-sonnet` | 2.55 |
| `claude-3-7-sonnet` | 2.55 |
| `claude-4-sonnet` | 2.55 |
| `claude-4-opus` | 12.00 |
| `mistral-large2` | 1.95 |
| `llama3.1-70b` | 1.21 |
| `snowflake-llama-3.3-70b` | 0.29 |
| `llama3.1-8b` *(default)* | 0.19 |
| `mistral-7b` | 0.12 |
| `llama3.2-3b` | 0.06 |
| `llama3.2-1b` | 0.04 |
| `llama4-maverick` | 0.25 |
| `openai-gpt-4.1` | 1.40 |
| `openai-gpt-5` | 1.60 |
| `openai-gpt-5-chat` | 1.60 |
| `opeani-gpt-5-mini` | 0.32 |
| `openai-gpt-5-nano` | 0.06 |
| `openai-gpt-oss-120b` | 0.11 |
| `openai-gpt-oss-20b` | 0.05 |

> **Note:** This table must be manually updated to stay current with the Snowflake Credit Consumption Table (https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf#page=9). The code includes a comment pointing to the relevant page of Snowflake's legal documentation.

Sources: [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-25](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:69-71]()

---

## Registration in the Core Endpoint Registry

`CortexEndpoint` is registered in the core `Endpoint.ENDPOINT_SETUPS` list with the flag `with_cortex`. This allows `Endpoint.track_all_costs` to include Cortex cost tracking alongside OpenAI, LiteLLM, Bedrock, and others.

[src/core/trulens/core/feedback/endpoint.py:163-166]()

```python
EndpointSetup(
    arg_flag="with_cortex",
    module_name="trulens.providers.cortex.endpoint",
    class_name="CortexEndpoint",
)
```

When `track_all_costs(with_cortex=True)` is called, TruLens attempts to import `CortexEndpoint`, retrieves or creates an instance, and includes it in the active cost tracking context.

Sources: [src/core/trulens/core/feedback/endpoint.py:140-171]()

---

## Data Flow: Cortex Feedback Evaluation

**How a feedback call flows through the Cortex provider:**

```mermaid
flowchart LR
    subgraph "trulens-feedback"
        FN["LLMProvider\nfeedback method\ne.g. relevance()"]
        GS["generate_score()"]
        CC["_create_chat_completion()"]
    end

    subgraph "trulens-providers-cortex"
        INVOKE["Cortex._invoke_cortex_complete()"]
        EP["CortexEndpoint.run_in_pace()"]
        SSE["SSEClient.events\n(instrumented)"]
        HWC["CortexEndpoint\n.handle_wrapped_call()"]
        CB["CortexCallback\n.handle_generation()"]
        COST["_compute_credits_consumed()\nfrom cortex_model_costs.json"]
    end

    subgraph "snowflake-cortex"
        API["snowflake.cortex.complete()"]
    end

    FN --> GS --> CC --> EP --> INVOKE --> API
    API --> SSE --> HWC --> CB --> COST
```

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:140-247](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:96-183]()

---

## Usage Example

The `Cortex` provider is used identically to other `LLMProvider` implementations in TruLens. A Snowpark session must be available.

```python
from snowflake.snowpark import Session
from trulens.providers.cortex.provider import Cortex
from trulens.core import Feedback

connection_parameters = {
    "account": "<account>",
    "user": "<user>",
    "password": "<password>",
    "role": "<role>",
    "database": "<database>",
    "schema": "<schema>",
    "warehouse": "<warehouse>",
}
snowpark_session = Session.builder.configs(connection_parameters).create()

provider = Cortex(snowpark_session=snowpark_session, model_engine="llama3.1-70b")

f_relevance = Feedback(provider.relevance).on_input_output()
```

For server-side evaluation inside a Snowflake stored procedure, omit the `snowpark_session` argument; `context.get_active_session()` is used automatically.

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:40-91]()

---

## Dependency Requirements

The `Cortex` class docstring notes the required packages:

- `snowflake-snowpark-python`
- `snowflake-ml-python >= 1.7.1` (>= 1.8.0 for structured output / `response_format` support)

The `response_format` parameter for structured JSON output is gated on a runtime version check against `snowflake.ml.version.VERSION`.

[src/providers/cortex/trulens/providers/cortex/provider.py:150-163]()

Sources: [src/providers/cortex/trulens/providers/cortex/provider.py:21-23](), [src/providers/cortex/trulens/providers/cortex/provider.py:150-163]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/dashboard/trulens/dashboard/display.py](src/dashboard/trulens/dashboard/display.py)
- [src/dashboard/trulens/dashboard/streamlit.py](src/dashboard/trulens/dashboard/streamlit.py)
- [src/dashboard/trulens/dashboard/utils/records_utils.py](src/dashboard/trulens/dashboard/utils/records_utils.py)
- [src/dashboard/trulens/dashboard/ux/components.py](src/dashboard/trulens/dashboard/ux/components.py)
- [src/dashboard/trulens/dashboard/ux/styles.py](src/dashboard/trulens/dashboard/ux/styles.py)
- [src/dashboard/trulens/dashboard/ux/trulens_logo.svg](src/dashboard/trulens/dashboard/ux/trulens_logo.svg)
- [src/dashboard/trulens/dashboard/ux/trulens_squid.svg](src/dashboard/trulens/dashboard/ux/trulens_squid.svg)
- [tests/unit/test_records_utils.py](tests/unit/test_records_utils.py)

</details>



TruLens exposes two primary interfaces to end users: the **Python SDK** and the **Streamlit dashboard**. The Python SDK provides programmatic access for instrumenting applications, defining evaluations, and querying results. The Streamlit dashboard provides browser-based visualization for inspecting records, feedback scores, and execution traces.

Both interfaces share a common data layer managed by `DBConnector` implementations ([src/core/trulens/core/database/connector/base.py]()), which abstracts over SQLite, PostgreSQL, and Snowflake storage backends. The Python SDK writes records and feedback results to this layer, while the dashboard reads from it for visualization.

For detailed coverage of the Python API surface, see [Python SDK API](#5.1). For detailed coverage of dashboard functions and components, see [Streamlit Dashboard](#5.2).

---

## Interface Architecture

**TruLens User Interface Architecture**

```mermaid
graph TB
    subgraph "Python SDK (trulens-core)"
        TruSession["TruSession"]
        App["App / TruChain / TruLlama"]
        Metric["Metric"]
        Selector["Selector"]
        Provider["Provider subclasses"]
    end

    subgraph "Dashboard (trulens-dashboard)"
        LeaderboardFn["trulens_leaderboard()"]
        FeedbackFn["trulens_feedback()"]
        TraceFn["trulens_trace()"]
        RecordsUtils["records_utils module"]
        StylesModule["styles.CATEGORY"]
    end

    subgraph "Storage Layer"
        DBConnector["DBConnector"]
        SQLAlchemyDB["SQLAlchemyDB"]
        SnowflakeEventTableDB["SnowflakeEventTableDB"]
    end

    subgraph "Data Schema"
        RecordTable["Record table"]
        FeedbackTable["Feedback table"]
        EventTable["Event table (OTel spans)"]
    end

    App -->|"writes via"| TruSession
    Metric -->|"attached to"| App
    Selector -->|"extracts args for"| Metric
    Provider -->|"executes"| Metric
    TruSession -->|"uses"| DBConnector
    DBConnector -.->|"implements"| SQLAlchemyDB
    DBConnector -.->|"implements"| SnowflakeEventTableDB
    SQLAlchemyDB --> RecordTable
    SQLAlchemyDB --> FeedbackTable
    SQLAlchemyDB --> EventTable
    SnowflakeEventTableDB --> EventTable
    
    LeaderboardFn -->|"queries"| DBConnector
    FeedbackFn -->|"queries"| DBConnector
    TraceFn -->|"queries"| DBConnector
    FeedbackFn -->|"uses"| RecordsUtils
    RecordsUtils -->|"uses"| StylesModule
    LeaderboardFn -->|"uses"| StylesModule
```

Sources: [src/dashboard/trulens/dashboard/streamlit.py:69-307](), [src/dashboard/trulens/dashboard/utils/records_utils.py:1-346](), [src/dashboard/trulens/dashboard/ux/styles.py:1-242]()

---

## Python SDK

The Python SDK is the primary way users interact with TruLens programmatically. It is distributed through the `trulens-core` and `trulens-feedback` packages, with optional framework-specific packages.

### Core API Surface

The `trulens.core` module exports the following primary symbols:

| Symbol | Type | Module | Purpose |
|---|---|---|---|
| `TruSession` | Class | `trulens.core.session` | Central session object; manages database connection and evaluator threads |
| `Metric` | Class | `trulens.core.schema.feedback` | Defines evaluation metric with implementation, selectors, and aggregation |
| `Feedback` | Class | `trulens.core.feedback.feedback` | Deprecated alias for `Metric`; emits `DeprecationWarning` |
| `FeedbackMode` | Enum | `trulens.core.schema.feedback` | Controls feedback execution timing (`NONE`, `WITH_APP`, `WITH_APP_THREAD`, `DEFERRED`) |
| `Select` | Class | `trulens.core.schema.select` | Legacy selector builder for navigating record structure |
| `Selector` | Class | `trulens.core.schema.feedback` | OTel-mode selector for extracting span attributes |
| `Provider` | Class | `trulens.feedback.llm_provider` | Abstract base for LLM-based feedback providers |
| `Tru` | Alias | `trulens.core.session` | Backward-compatibility alias for `TruSession` |

Sources: [src/core/trulens/core/__init__.py](), [src/core/trulens/core/schema/feedback.py:1-101]()

### App Wrapper Classes

Framework-specific wrappers live in separate packages but follow the same `App` base class pattern:

| Class | Package | Framework |
|---|---|---|
| `TruChain` | `trulens-apps-langchain` | LangChain |
| `TruLlama` | `trulens-apps-llamaindex` | LlamaIndex |
| `TruGraph` | `trulens-apps-langgraph` | LangGraph |
| `TruBasicApp` | `trulens-core` | Custom/basic apps |
| `TruCustomApp` | `trulens-core` | Custom instrumented apps |

### `FeedbackMode` Options

Specified via the `feedback_mode` argument to any `App` wrapper constructor:

| Value | Description |
|---|---|
| `FeedbackMode.NONE` | No feedback is evaluated |
| `FeedbackMode.WITH_APP` | Feedback evaluated synchronously before app returns |
| `FeedbackMode.WITH_APP_THREAD` | Feedback evaluated in a background thread after record is produced |
| `FeedbackMode.DEFERRED` | Feedback queued for evaluation by the background `Evaluator` |

Sources: [src/core/trulens/core/schema/feedback.py:35-62]()

### `Feedback` vs `Metric`

The `Feedback` class is a deprecated subclass of `Metric`. It emits a `DeprecationWarning` on construction and delegates all behavior to the parent class. Both classes share the same interface and database schema.

**Deprecated pattern:**
```python
Feedback(provider.relevance).on_input_output()
```

**Current pattern:**
```python
Metric(implementation=provider.relevance).on_input_output()
```

The `Metric` class accepts an `implementation` argument (a callable returning a score), `selectors` or `selector` for argument extraction, and optional `aggregator` for combining multiple scores.

Sources: [src/core/trulens/core/feedback/feedback.py:37-108]()

### Typical SDK Workflow

**SDK Instrumentation and Evaluation Sequence**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TruSession as "TruSession"
    participant Provider as "OpenAI / Bedrock / etc."
    participant Metric as "Metric"
    participant App as "TruChain / TruLlama"
    participant DBConnector as "DBConnector"
    participant Evaluator as "Evaluator Thread"

    User->>TruSession: "TruSession(database_url=...)"
    User->>Provider: "provider = OpenAI(...)"
    User->>Metric: "metric = Metric(provider.relevance)"
    User->>Metric: "metric.on_input_output()"
    User->>App: "tru_app = TruChain(app, feedbacks=[metric])"
    User->>App: "with tru_app as recording: app(query)"
    App->>DBConnector: "insert_record()"
    
    alt FeedbackMode.WITH_APP_THREAD
        App->>Evaluator: "trigger evaluation"
        Evaluator->>DBConnector: "query event spans"
        Evaluator->>Metric: "compute feedback"
        Metric->>Provider: "call LLM API"
        Provider-->>Metric: "return score"
        Metric->>DBConnector: "insert EVAL span"
    else FeedbackMode.DEFERRED
        Note over Evaluator: "Background process polls for new events"
    end
    
    User->>TruSession: "session.get_leaderboard()"
    TruSession->>DBConnector: "get_records_and_feedback()"
    DBConnector-->>User: "return DataFrame"
```

Sources: [src/core/trulens/core/session.py](), [src/core/trulens/core/schema/feedback.py:35-101]()

---

## Streamlit Dashboard

The Streamlit dashboard is distributed in the `trulens-dashboard` package (`trulens.dashboard`). It provides a browser-based UI for reviewing records, feedback results, and traces.

### Launch Options

The dashboard can be launched through multiple methods:

| Method | Command / Call | Details |
|---|---|---|
| CLI (standalone) | `trulens-dashboard --database-url <url> --database-prefix <prefix>` | Starts Streamlit server with specified database |
| Python module | `python -m streamlit run <dashboard_script>` | Custom Streamlit app using dashboard functions |
| Programmatic embed | `trulens_leaderboard()`, `trulens_feedback(record)`, `trulens_trace(record)` | Embed dashboard components in existing Streamlit apps |
| Snowflake SiS | Deploy as Streamlit in Snowflake app | Trace view disabled in SiS compatibility mode |

The CLI entry point is `init_from_args()` ([src/dashboard/trulens/dashboard/streamlit.py:42-66]()), which parses `argparse` arguments, constructs a `TruSession` singleton, and handles `SystemExit` exceptions from Streamlit's argument parser.

Sources: [src/dashboard/trulens/dashboard/streamlit.py:42-66]()

### Dashboard Function Reference

The following functions are exported from `trulens.dashboard.streamlit` and re-exported from `trulens.core.streamlit`:

| Function | Signature | Line Reference | Description |
|---|---|---|---|
| `trulens_leaderboard` | `(app_ids: Optional[List[str]] = None)` | [69-213]() | Renders per-app aggregated metrics: record count, average latency, total cost/tokens, mean feedback scores with color-coded categories |
| `trulens_feedback` | `(record: Union[Record, str])` | [216-264]() | Renders interactive feedback pills for a record; clicking a pill expands detailed call information via `display_feedback_call()` |
| `trulens_trace` | `(record: Union[Record, str])` | [267-307]() | Renders execution trace; dispatches to `record_viewer_otel` for string record IDs (OTel mode) or `record_viewer` for `Record` objects (legacy mode) |

**Additional details:**

- `trulens_leaderboard()` calls `session.connector.db.get_records_and_feedback()` and `get_feedback_defs()` to retrieve data, then iterates over apps to display metrics using `st.metric()` components with `CATEGORY`-based delta indicators.
- `trulens_feedback()` is decorated with `@streamlit_compat.st_fragment(run_every=2)` for automatic refresh. It uses `_render_feedback_pills()` and `_render_feedback_call()` from `records_utils` to display interactive feedback selection.
- `trulens_trace()` checks for Snowflake SiS compatibility mode via `is_sis_compatibility_enabled()` and displays a warning if trace view is disabled.

Sources: [src/dashboard/trulens/dashboard/streamlit.py:69-307]()

### Dashboard Component Structure

**Dashboard Module Dependencies and Call Graph**

```mermaid
graph TB
    subgraph "streamlit.py"
        init_from_args["init_from_args()"]
        trulens_leaderboard["trulens_leaderboard()"]
        trulens_feedback["trulens_feedback()"]
        trulens_trace["trulens_trace()"]
    end

    subgraph "records_utils.py"
        display_feedback_call["display_feedback_call()"]
        _render_feedback_pills["_render_feedback_pills()"]
        _render_feedback_call["_render_feedback_call()"]
        _identify_span_types["_identify_span_types()"]
        _filter_eval_calls_by_root["_filter_eval_calls_by_root()"]
        _filter_duplicate_span_calls["_filter_duplicate_span_calls()"]
        _process_eval_calls_for_display["_process_eval_calls_for_display()"]
        df_cell_highlight["df_cell_highlight()"]
    end

    subgraph "display.py"
        expand_groundedness_df["expand_groundedness_df()"]
        get_icon["get_icon()"]
        highlight["highlight()"]
    end

    subgraph "styles.py"
        CATEGORY["CATEGORY class"]
        of_score["CATEGORY.of_score()"]
    end

    subgraph "components/"
        record_viewer_otel["record_viewer_otel()"]
        record_viewer["record_viewer()"]
    end

    init_from_args -->|"creates"| TruSession["TruSession singleton"]
    
    trulens_leaderboard -->|"queries"| DBConnector["session.connector.db"]
    trulens_leaderboard -->|"colors with"| of_score
    
    trulens_feedback -->|"calls"| _render_feedback_pills
    trulens_feedback -->|"calls"| _render_feedback_call
    _render_feedback_call -->|"calls"| display_feedback_call
    _render_feedback_pills -->|"uses"| of_score
    
    display_feedback_call -->|"calls"| _identify_span_types
    display_feedback_call -->|"calls"| _filter_eval_calls_by_root
    display_feedback_call -->|"calls"| _process_eval_calls_for_display
    display_feedback_call -->|"calls"| expand_groundedness_df
    _filter_eval_calls_by_root -->|"calls"| _filter_duplicate_span_calls
    
    df_cell_highlight -->|"uses"| of_score
    
    trulens_trace -->|"dispatches to"| record_viewer_otel
    trulens_trace -->|"or"| record_viewer
```

Sources: [src/dashboard/trulens/dashboard/streamlit.py:1-308](), [src/dashboard/trulens/dashboard/utils/records_utils.py:1-346](), [src/dashboard/trulens/dashboard/display.py:1-281](), [src/dashboard/trulens/dashboard/ux/styles.py:1-242]()

### CATEGORY Scoring System

The `CATEGORY` class ([src/dashboard/trulens/dashboard/ux/styles.py:33-111]()) provides a static categorization system that maps normalized `[0, 1]` feedback scores to visual display categories (`PASS`, `WARNING`, `FAIL`, `UNKNOWN`, `DISTANCE`). The direction of comparison depends on the `higher_is_better` parameter.

**For `higher_is_better=True` (default):**

| Category | Threshold | Comparison | Icon | Color |
|---|---|---|---|---|
| `PASS` | 0.8 | `score >= 0.8` | ✅ | `#aaffaa70` |
| `WARNING` | 0.6 | `0.6 <= score < 0.8` | ⚠️ | `#ffffaa70` |
| `FAIL` | 0 | `score < 0.6` | 🛑 | `#ffaaaa70` |
| `UNKNOWN` | NaN | `score is None` or `NaN` | ? | `#aaaaaa44` |
| `DISTANCE` | — | `"distance" in feedback_name.lower()` | 📏 | `#808080` |

**For `higher_is_better=False`:**

| Category | Threshold | Comparison | Icon | Color |
|---|---|---|---|---|
| `PASS` | 0.2 | `score <= 0.2` | ✅ | `#aaffaa70` |
| `WARNING` | 0.4 | `0.2 < score <= 0.4` | ⚠️ | `#ffffaa70` |
| `FAIL` | 1.0 | `score > 0.4` | 🛑 | `#ffaaaa70` |

The `CATEGORY.of_score(score, higher_is_better, is_distance)` static method ([src/dashboard/trulens/dashboard/ux/styles.py:95-110]()) performs this categorization. It is called by:

- `df_cell_highlight()` to color DataFrame cells in the leaderboard
- `_render_feedback_pills()` to display icons next to feedback names
- `highlight()` in `display.py` to apply row-level highlighting

The class also defines direction-specific `Category` namedtuples stored in `CATEGORY.PASS`, `CATEGORY.WARNING`, and `CATEGORY.FAIL` dictionaries, keyed by `"HIGHER_IS_BETTER"` or `"LOWER_IS_BETTER"`.

Sources: [src/dashboard/trulens/dashboard/ux/styles.py:33-169](), [src/dashboard/trulens/dashboard/utils/records_utils.py:12-42](), [src/dashboard/trulens/dashboard/display.py:84-117]()

### OTel vs Legacy Display Modes

The dashboard supports both the OTel tracing mode and the legacy record format. Span type detection is handled in `_identify_span_types()` ([src/dashboard/trulens/dashboard/utils/records_utils.py:45-69]()):

| Mode | Detection Criterion | Components Used |
|---|---|---|
| OTel | `span_type == "EVAL_ROOT"` or `span_type == "EVAL"` present in call dict | `record_viewer_otel`, `_filter_eval_calls_by_root()` |
| Legacy | `args`, `ret`, and `meta` keys present in call dict | `record_viewer`, direct DataFrame construction |

In OTel mode, `display_feedback_call()` filters `EVAL` spans to only those belonging to the most recently evaluated `EVAL_ROOT`, preventing stale results from being shown. This deduplication is done by `_filter_duplicate_span_calls()` ([src/dashboard/trulens/dashboard/utils/records_utils.py:199-269]()).

`trulens_trace()` dispatches to the OTel viewer when `record` is a string (record ID), or to the legacy viewer when it is a `record_schema.Record` object. In Snowflake SiS compatibility mode (`is_sis_compatibility_enabled()`), the trace view is disabled entirely ([src/dashboard/trulens/dashboard/streamlit.py:291-307]()).

Sources: [src/dashboard/trulens/dashboard/utils/records_utils.py:45-196](), [src/dashboard/trulens/dashboard/streamlit.py:267-307]()

---

# Page: Python SDK API

# Python SDK API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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



This page documents the public Python API surface of TruLens: the objects, classes, and configuration options a developer interacts with directly. It covers `TruSession`, the app wrapper classes, `Metric` (and the deprecated `Feedback`), `Selector` helpers, LLM providers, and key configuration enums.

For the internal architecture of how components interact, see [Core Architecture](#2). For Snowflake-specific SDK usage such as `SnowflakeConnector` and Cortex providers, see [Snowflake Integration](#4). For the Streamlit dashboard that visualizes SDK-collected data, see [Streamlit Dashboard](#5.2).

---

## Overview

The SDK is organized around three conceptual layers:

1. **Session** — `TruSession` bootstraps the database connection and acts as a singleton entry point.
2. **App Wrappers** — framework-specific subclasses of `App` that instrument and record LLM application calls.
3. **Metrics** — `Metric` objects (with a `Provider` implementation) that define what to evaluate and on which part of the trace.

**SDK Layers and Their Primary Classes**

```mermaid
graph TD
    User["User Code"] --> TS["TruSession\nsrc/core/trulens/core/session.py"]
    TS --> DBC["DBConnector\nsrc/core/trulens/core/database/connector/base.py"]
    TS --> AW["App Wrapper\n(TruChain, TruLlama, TruApp, ...)"]
    AW --> BaseApp["App\nsrc/core/trulens/core/app.py"]
    BaseApp --> MList["feedbacks: List[Metric]"]
    MList --> Metric["Metric\nsrc/core/trulens/core/metric/metric.py"]
    Metric --> Impl["implementation: Callable\n(method on Provider)"]
    Impl --> Prov["Provider / LLMProvider\nsrc/feedback/trulens/feedback/llm_provider.py"]
    Prov --> EP["Endpoint\nsrc/core/trulens/core/feedback/endpoint.py"]
    BaseApp --> Inst["instrument decorator\nsrc/core/trulens/core/otel/instrument.py"]
```

Sources: [src/core/trulens/core/session.py:66-113](), [src/core/trulens/core/app.py:360-400](), [src/core/trulens/core/feedback/feedback.py:37-54]()

---

## TruSession

`TruSession` ([src/core/trulens/core/session.py:66-113]()) is a `PydanticSingleton`. Only one instance exists per Python process. Calling `TruSession()` a second time returns the existing instance and ignores new arguments (with a warning if `connector` differs).

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `connector` | `DBConnector` | Database connector. Defaults to `DefaultDBConnector` (SQLite at `default.sqlite`). |
| `experimental_feature_flags` | `Mapping[Feature, bool]` or `List[Feature]` | Enable experimental features such as `Feature.OTEL_TRACING`. |
| `_experimental_otel_exporter` | `SpanExporter` | OTel span exporter. Only valid when OTEL tracing is enabled. |
| `**kwargs` | | Passed to `DefaultDBConnector.__init__` (e.g. `database_url`). |

> `connector` and `**kwargs` (connector arguments) are mutually exclusive.

### Key Methods

| Method | Description |
|--------|-------------|
| `App(app, ...)` | Auto-detect app framework and return the appropriate wrapper. |
| `get_records_and_feedback(app_ids=None)` | Return a `DataFrame` of all records and computed feedback scores. |
| `get_leaderboard(app_ids=None)` | Return a `DataFrame` with aggregate scores per app version. |
| `start_evaluator(...)` | Start the background deferred feedback evaluator thread. |
| `stop_evaluator(...)` | Stop the background deferred feedback evaluator thread. |
| `run_dashboard(...)` | Launch the Streamlit dashboard in a subprocess. |
| `stop_dashboard(...)` | Stop the Streamlit dashboard. |
| `force_flush(timeout_millis)` | Flush the OTel span exporters. |
| `reset_database()` | Drop and recreate all tables. |
| `migrate_database()` | Run Alembic migrations to bring the schema up to date. |

### `TruSession.App()` Factory

[src/core/trulens/core/session.py:294-393]() contains the `App()` factory method. It inspects `app.__module__` and dispatches to the correct wrapper:

| Module prefix | Wrapper |
|---------------|---------|
| `langchain.*` | `TruChain` |
| `langgraph.*` | `TruGraph` |
| `llamaindex.*` | `TruLlama` |
| `nemoguardrails.*` | `TruRails` |
| `VirtualApp` or JSON-like | `TruVirtual` |
| `TruWrapperApp` or `text_to_text` kwarg | `TruBasicApp` |
| Anything else | `TruCustomApp` |

Sources: [src/core/trulens/core/session.py:294-393]()

---

## App Wrappers

All wrappers inherit from `App` ([src/core/trulens/core/app.py:360-400]()) which itself inherits from `AppDefinition` and `WithInstrumentCallbacks`.

**App Class Hierarchy**

```mermaid
classDiagram
    class AppDefinition {
        app_name: str
        app_version: str
        app_id: str
        feedback_mode: FeedbackMode
        record_ingest_mode: RecordIngestMode
        metadata: Dict
        tags: str
    }
    class App {
        feedbacks: List[Metric]
        session: TruSession
        instrument: Instrument
        select_context()
        with_record()
        awith_record()
        retrieve_feedback_results()
        start_evaluator()
        stop_evaluator()
    }
    class TruChain {
        main_method: Callable
    }
    class TruLlama {
        main_method: Callable
    }
    class TruGraph {
        main_method: Callable
    }
    class TruApp {
        main_method: Callable
    }
    class TruCustomApp
    class TruBasicApp {
        text_to_text: Callable
    }
    class TruVirtual
    class TruRails

    AppDefinition <|-- App
    App <|-- TruChain
    App <|-- TruLlama
    App <|-- TruGraph
    App <|-- TruApp
    App <|-- TruCustomApp
    App <|-- TruBasicApp
    App <|-- TruVirtual
    App <|-- TruRails
```

Sources: [src/core/trulens/core/app.py:360-383]()

### Wrapper Summary

| Class | Package | Intended Use |
|-------|---------|--------------|
| `TruChain` | `trulens-apps-langchain` | LangChain `Runnable` or `Chain` objects |
| `TruLlama` | `trulens-apps-llamaindex` | LlamaIndex query engines and agents |
| `TruGraph` | `trulens-apps-langgraph` | LangGraph `Pregel` / `StateGraph` compiled graphs |
| `TruApp` | `trulens-core` | Any custom Python class with `@instrument()` decorators |
| `TruCustomApp` | `trulens-core` | Same as `TruApp`; will be deprecated in favor of `TruApp` |
| `TruBasicApp` | `trulens-core` | Simple `str → str` functions via `text_to_text=` |
| `TruVirtual` | `trulens-core` | Recording existing data without a live app |
| `TruRails` | `trulens-apps-nemo` | NeMo Guardrails `RailsConfig`-based apps |

### Common Constructor Parameters

All app wrappers accept these parameters through `App.__init__`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `app` | `Any` | required | The application object to instrument. |
| `app_name` | `str` | `"default_app"` | Name used to group app versions. |
| `app_version` | `str` | `"base"` | Version tag. |
| `feedbacks` | `List[Metric]` | `[]` | Metrics to compute after each record. |
| `feedback_mode` | `FeedbackMode` | `WITH_APP_THREAD` | When to run feedback. |
| `connector` | `DBConnector` | session default | Override the DB connector. |
| `main_method` | `Callable` | None | Required for OTel tracing mode. Must be bound to `app`. |
| `metadata` | `Dict` | `{}` | Arbitrary metadata stored with the app. |
| `tags` | `str` | `""` | Tag string for the app. |
| `selector_check_warning` | `bool` | `False` | Warn (vs. error) if selectors don't match. |
| `selector_nocheck` | `bool` | `False` | Skip selector validation entirely. |

Sources: [src/core/trulens/core/app.py:496-617]()

### Recording Invocations

The recommended way to record an app invocation uses the wrapper as a context manager:

```python
# Described in: src/core/trulens/core/app.py (with_record / awith_record)
with tru_recorder as recorder:
    result = app.invoke(...)
record = recorder.get()
```

The `instrumented_invoke_main_method()` method ([src/core/trulens/core/app.py]()) is used when OTel tracing is enabled and provides `run_name`, `input_id`, and `ground_truth_output` parameters.

Sources: [src/core/trulens/core/app.py:730-792]()

---

## Metric (and Feedback)

`Metric` ([src/core/trulens/core/metric/metric.py]()) is the primary class for defining evaluation functions. `Feedback` ([src/core/trulens/core/feedback/feedback.py:37-54]()) is a deprecated subclass of `Metric` maintained for backward compatibility — it emits a `DeprecationWarning` on instantiation.

> **Migration**: Replace `from trulens.core import Feedback` with `from trulens.core import Metric`. Replace `Feedback(fn)` with `Metric(implementation=fn)`.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `imp` / `implementation` | `Callable` | `None` | The feedback/scoring function to call. |
| `agg` | `Callable` | `None` | Aggregator applied when there are multiple selector results (e.g. `np.mean`). |
| `name` / `supplied_name` | `str` | derived from `imp` | Name shown in dashboard and leaderboard. |
| `higher_is_better` | `bool` | `None` | Controls dashboard sorting direction. |
| `criteria` | `str` | `None` | Override default criteria prompt for LLM-based functions. |
| `additional_instructions` | `str` | `None` | Append additional instructions to the criteria. |
| `examples` | `List[Tuple]` | `None` | Few-shot examples for the LLM judge. |
| `min_score_val` | `int` | `0` | Minimum score for normalization. |
| `max_score_val` | `int` | `3` | Maximum score for normalization. |
| `temperature` | `float` | `0.0` | LLM temperature for feedback computation. |
| `if_missing` | `FeedbackOnMissingParameters` | `WARN` | Behavior when a selector matches nothing. |
| `if_exists` | `Lens` / `Selector` | `None` | Only compute this metric if this path exists. |
| `run_location` | `FeedbackRunLocation` | `IN_APP` | Where to run feedback (local vs. Snowflake). |
| `enable_trace_compression` | `bool` | `None` | Compress trace before passing to feedback function. |
| `groundedness_configs` | `GroundednessConfigs` | `None` | Configuration for groundedness evaluations. |
| `combinations` | `FeedbackCombinations` | `None` | How to combine multiple selector inputs. |

### Selector Chain Methods

After constructing a `Metric`, call selector methods to specify which part of the trace to evaluate:

| Method | Arguments | Description |
|--------|-----------|-------------|
| `.on_input()` | — | Select the main app input (first argument of main call). |
| `.on_output()` | — | Select the main app output (return value of main call). |
| `.on_input_output()` | — | Select both input and output (shorthand for two-argument functions). |
| `.on_context(context)` | `context: Lens/Selector` | Select retrieved context chunks. |
| `.on_prompt()` | — | Alias for `.on_input()`. |
| `.on_response()` | — | Alias for `.on_output()`. |
| `.on(selector)` | `Lens` or `Selector` | Bind next unbound argument to the given selector. |
| `.aggregate(fn)` | `Callable` | Set the aggregation function. |

**Selector and Metric Flow**

```mermaid
flowchart LR
    A["Metric(implementation=fn)"] -->|".on_input()"| B["binds 'question' arg\nto record input"]
    A -->|".on(context_selector)"| C["binds 'context' arg\nto retrieved chunks"]
    B --> D["Metric.run(record)"]
    C --> D
    D --> E["score: float\nstored to DB"]
    D --> F["FeedbackResult\n(schema/feedback.py)"]
```

Sources: [src/core/trulens/core/feedback/feedback.py:1-147](), [tests/unit/static/golden/api.trulens.3.11.yaml:600-699]()

### OTel Selectors (OTEL tracing mode)

When OTel tracing is enabled, selectors use `Selector` ([src/core/trulens/core/feedback/selector.py]()) objects instead of `Lens` paths. The `Selector` can match on:

| `Selector` Field | Description |
|-----------------|-------------|
| `span_name` | Exact span name or prefix to match. |
| `span_type` | `SpanAttributes.SpanType` enum value. |
| `span_attribute` | Attribute key to extract from matching spans. |
| `span_attributes_processor` | Callable that transforms the span's attributes dict. |
| `collect_list` | If `True`, collect all matches into a list instead of iterating. |
| `ignore_none_values` | Skip spans where the selected attribute is `None`. |
| `match_only_if_no_ancestor_matched` | Only match if no ancestor span also matched. |
| `trace_level` | Pass the entire `Trace` object (all spans) to the function. |

Static helpers on `Selector`:

- `Selector.select_context()` — select retrieved context from retrieval spans.
- `Selector.select_record_input()` — select the record root input attribute.
- `Selector.select_record_output()` — select the record root output attribute.

Sources: [src/core/trulens/core/feedback/selector.py](), [tests/unit/static/golden/api.trulens.3.11.yaml:739-759]()

---

## FeedbackMode

`FeedbackMode` ([src/core/trulens/core/schema/feedback.py:35-61]()) is passed as `feedback_mode=` to any `App` wrapper constructor.

| Value | Behavior |
|-------|----------|
| `FeedbackMode.NONE` | Feedback functions are registered but never executed. |
| `FeedbackMode.WITH_APP` | Feedback runs synchronously before the app returns; blocks the call. |
| `FeedbackMode.WITH_APP_THREAD` | Feedback runs in a background thread after each record. **Default in OTel mode.** |
| `FeedbackMode.DEFERRED` | Feedback queued to DB; executed by the deferred evaluator started with `TruSession().start_evaluator()`. |

> In OTel tracing mode, only `WITH_APP_THREAD` is supported ([src/core/trulens/core/app.py:558-565]()).

Sources: [src/core/trulens/core/schema/feedback.py:35-61]()

---

## LLM Providers

`LLMProvider` ([src/feedback/trulens/feedback/llm_provider.py:52-68]()) is the abstract base class for all LLM-backed evaluation providers. It extends `Provider` from `trulens.core.feedback.provider`.

### Available Providers

| Provider Class | Package | Notes |
|----------------|---------|-------|
| `OpenAI` | `trulens-providers-openai` | Default model: GPT-4o |
| `AzureOpenAI` | `trulens-providers-openai` | Requires `deployment_name` |
| `Bedrock` | `trulens-providers-bedrock` | AWS Bedrock |
| `LiteLLM` | `trulens-providers-litellm` | Wraps 100+ models via LiteLLM |
| `Langchain` | `trulens-providers-langchain` | Uses a LangChain LLM object |
| `Huggingface` | `trulens-providers-huggingface` | Remote Hugging Face Inference |
| `HuggingfaceLocal` | `trulens-providers-huggingface` | Local model inference |
| `Cortex` | `trulens-providers-cortex` | Snowflake Cortex COMPLETE |

### Built-in Feedback Functions on `LLMProvider`

| Method | Evaluates | Output |
|--------|-----------|--------|
| `context_relevance(question, context)` | How relevant is the context to the question | `float` |
| `context_relevance_with_cot_reasons(...)` | Same, with chain-of-thought reasoning | `Tuple[float, Dict]` |
| `relevance(prompt, response)` | Answer relevance to the prompt | `float` |
| `relevance_with_cot_reasons(...)` | Same, with reasoning | `Tuple[float, Dict]` |
| `groundedness_measure_with_cot_reasons(source, statement)` | Statement entailment by source | `Tuple[float, Dict]` |
| `coherence(text)` | Internal coherence of text | `float` |
| `correctness(prompt, response)` | Factual accuracy | `float` |
| `harmfulness(prompt, response)` | Harmful content detection | `float` |
| `helpfulness(prompt, response)` | Helpfulness of response | `float` |
| `sentiment(text)` | Positive/negative sentiment | `float` |
| `conciseness(text)` | Conciseness of response | `float` |

All `_with_cot_reasons` variants return a `Tuple[float, Dict]` where the `Dict` contains a `"reason"` key with a human-readable explanation.

Sources: [src/feedback/trulens/feedback/llm_provider.py:52-625]()

---

## The `instrument` Decorator

`instrument` ([src/core/trulens/core/otel/instrument.py:198-239]()) marks methods on custom classes for OTel tracing. Used in OTel mode in conjunction with `TruApp`.

**Parameters to `@instrument()`**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | derived from module + qualname | Custom span name. |
| `span_type` | `SpanAttributes.SpanType` | `UNKNOWN` | Semantic type of this span. |
| `attributes` | `dict` or `Callable` | `{}` | Static dict or callable `(ret, exception, *args, **kwargs) -> dict` that produces span attributes. |

`SpanAttributes.SpanType` values ([src/otel/semconv/trulens/otel/semconv/trace.py:60-113]()):

| Value | Meaning |
|-------|---------|
| `UNKNOWN` | Default, unclassified call |
| `RETRIEVAL` | A retrieval operation |
| `GENERATION` | An LLM generation call |
| `AGENT` | An agent execution |
| `TOOL` | A tool/function invocation |
| `GRAPH_TASK` | A LangGraph task function |
| `GRAPH_NODE` | A LangGraph node execution |
| `WORKFLOW_STEP` | A workflow step |
| `RERANKER` | A reranking operation |

Sources: [src/core/trulens/core/otel/instrument.py:198-239](), [src/otel/semconv/trulens/otel/semconv/trace.py:60-113]()

---

## `Select` (Legacy Mode)

In non-OTel (legacy) mode, `Select` ([src/core/trulens/core/schema/select.py]()) provides path-based selectors built on `Lens`. These are constructed as chainable path expressions:

```
Select.Record.main_input
Select.Record.calls[...].rets
TruChain.select_context(app)   # returns Lens to retrieved docs
```

The `Feedback.on(...)` method accepts `Lens` objects returned from `Select` expressions. Framework-specific wrappers expose a `select_context(app)` classmethod ([src/core/trulens/core/app.py:794-833]()) that returns the correct `Lens` for that framework's retriever output.

Sources: [src/core/trulens/core/app.py:794-833](), [tests/unit/static/golden/api.trulens.3.11.yaml:941-953]()

---

## Quickstart Usage Pattern

The canonical workflow for instrumenting a RAG application is shown in [examples/quickstart/quickstart.ipynb](). The following describes the pattern step by step:

**Step-by-step SDK workflow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TS as "TruSession"
    participant AW as "TruChain / TruApp"
    participant Met as "Metric"
    participant Prov as "OpenAI (LLMProvider)"
    participant DB as "SQLAlchemyDB"

    Dev->>TS: "TruSession()"
    Dev->>Prov: "OpenAI(model_engine='gpt-4o')"
    Dev->>Met: "Metric(prov.context_relevance).on_input().on(context)"
    Dev->>AW: "TruChain(app, app_name=..., feedbacks=[metric])"
    Dev->>AW: "with tru_recorder as recorder: app.invoke(...)"
    AW->>DB: "insert_record()"
    AW->>Met: "run() [WITH_APP_THREAD]"
    Met->>Prov: "_create_chat_completion()"
    Met->>DB: "insert_feedback(FeedbackResult)"
    Dev->>TS: "get_records_and_feedback()"
    TS->>DB: "SELECT records JOIN feedback"
    TS-->>Dev: "DataFrame"
```

1. **Initialize session**: `TruSession()` or `TruSession(database_url="postgresql://...")` for a persistent store.
2. **Create provider**: `provider = OpenAI()` or another `LLMProvider` subclass.
3. **Define metrics**: Construct `Metric` objects binding an `LLMProvider` method to selectors via `.on_input()`, `.on_output()`, `.on_context(...)`.
4. **Create recorder**: Pass `app` and `feedbacks=[...]` to the appropriate wrapper (`TruChain`, `TruLlama`, `TruApp`, etc.).
5. **Record invocations**: Use the wrapper as a context manager, or call `instrumented_invoke_main_method(...)` in OTel mode.
6. **Retrieve results**: `TruSession().get_records_and_feedback()` or `TruSession().get_leaderboard()`.

Sources: [examples/quickstart/quickstart.ipynb:1-150](), [src/core/trulens/core/session.py:294-393](), [src/core/trulens/core/app.py:496-617]()

---

## Key Enumerations Reference

| Enum | Location | Values |
|------|----------|--------|
| `FeedbackMode` | `trulens.core.schema.feedback` | `NONE`, `WITH_APP`, `WITH_APP_THREAD`, `DEFERRED` |
| `FeedbackRunLocation` | `trulens.core.schema.feedback` | `IN_APP`, `SNOWFLAKE` |
| `FeedbackResultStatus` | `trulens.core.schema.feedback` | `NONE`, `RUNNING`, `FAILED`, `DONE`, `SKIPPED` |
| `FeedbackOnMissingParameters` | `trulens.core.schema.feedback` | `ERROR`, `WARN`, `IGNORE` |
| `RecordIngestMode` | `trulens.core.schema.app` | `IMMEDIATE`, `BUFFERED` |
| `Feature` | `trulens.core.experimental` | `OTEL_TRACING`, `SIS_COMPATIBILITY` |
| `SpanAttributes.SpanType` | `trulens.otel.semconv.trace` | `UNKNOWN`, `RECORD_ROOT`, `EVAL_ROOT`, `RETRIEVAL`, `GENERATION`, `AGENT`, `TOOL`, … |
| `RunStatus` | `trulens.core.run` | `CREATED`, `INVOCATION_IN_PROGRESS`, `COMPLETED`, `FAILED`, `CANCELLED`, … |
| `Mode` | `trulens.core.enums` | `APP_INVOCATION`, `LOG_INGESTION` |

Sources: [src/core/trulens/core/schema/feedback.py:35-116](), [src/core/trulens/core/schema/app.py](), [src/core/trulens/core/experimental/__init__.py](), [src/otel/semconv/trulens/otel/semconv/trace.py:60-113](), [src/core/trulens/core/run.py]()

---

## Top-Level Module Exports

The `trulens.core` package re-exports the most commonly used symbols. The following are the high-priority exports (`highs`) from `trulens.core`:

| Symbol | Type | Notes |
|--------|------|-------|
| `TruSession` | class | Primary session singleton |
| `Tru` | function | Alias/factory for `TruSession` |
| `Feedback` | class | **Deprecated** — use `Metric` |
| `SnowflakeFeedback` | class | **Deprecated** — use `Metric` + Snowflake connector |
| `FeedbackMode` | enum | Evaluation timing |
| `Provider` | class | Abstract base for feedback providers |
| `Select` | class | Legacy path-based selector |

Sources: [tests/unit/static/golden/api.trulens.3.11.yaml:61-74]()

---

# Page: Streamlit Dashboard

# Streamlit Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dashboard/trulens/dashboard/display.py](src/dashboard/trulens/dashboard/display.py)
- [src/dashboard/trulens/dashboard/streamlit.py](src/dashboard/trulens/dashboard/streamlit.py)
- [src/dashboard/trulens/dashboard/utils/records_utils.py](src/dashboard/trulens/dashboard/utils/records_utils.py)
- [src/dashboard/trulens/dashboard/ux/components.py](src/dashboard/trulens/dashboard/ux/components.py)
- [src/dashboard/trulens/dashboard/ux/styles.py](src/dashboard/trulens/dashboard/ux/styles.py)
- [src/dashboard/trulens/dashboard/ux/trulens_logo.svg](src/dashboard/trulens/dashboard/ux/trulens_logo.svg)
- [src/dashboard/trulens/dashboard/ux/trulens_squid.svg](src/dashboard/trulens/dashboard/ux/trulens_squid.svg)
- [tests/unit/test_records_utils.py](tests/unit/test_records_utils.py)

</details>



## Purpose and Scope

The Streamlit Dashboard is TruLens's web-based user interface for visualizing application evaluation results, comparing application versions, and exploring detailed execution traces. This document covers the dashboard's architecture, page structure, data retrieval mechanisms, and visualization components. For information about running the dashboard programmatically, see [Python SDK API](#5.1). For backend database operations, see [Session and Database Management](#2.2).

## Architecture Overview

The dashboard is a multi-page Streamlit application that connects to the TruLens database to retrieve and display records, feedback results, and application metadata. It supports both traditional ORM-based storage and OTEL event-based storage.

**Dashboard Component Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        run_dashboard["run_dashboard()<br/>(src/dashboard/run.py)"]
        main["main.py<br/>(streamlit entry)"]
    end
    
    subgraph "Session Management"
        get_session["get_session()<br/>(dashboard_utils.py)"]
        TruSession["TruSession"]
        DBConnector["DBConnector<br/>(db property)"]
    end
    
    subgraph "Pages"
        Leaderboard["Leaderboard.py"]
        Records["Records.py"]
        Compare["Compare.py"]
        Evaluations["Evaluations.py"]
    end
    
    subgraph "Core Components"
        record_viewer["record_viewer()<br/>(traditional)"]
        record_viewer_otel["record_viewer_otel()<br/>(OTEL)"]
        feedback_pills["_render_feedback_pills()"]
        feedback_call["_render_feedback_call()"]
    end
    
    subgraph "Data Layer"
        get_records["get_records_and_feedback()"]
        get_apps["get_apps()"]
        get_feedback_defs["get_feedback_defs()"]
        get_events["get_events()<br/>(OTEL)"]
    end
    
    subgraph "Database"
        SQLAlchemyDB["SQLAlchemyDB"]
        SnowflakeEventTableDB["SnowflakeEventTableDB"]
    end
    
    run_dashboard --> main
    main --> get_session
    get_session --> TruSession
    TruSession --> DBConnector
    
    main --> Leaderboard
    main --> Records
    main --> Compare
    main --> Evaluations
    
    Records --> record_viewer
    Records --> record_viewer_otel
    Records --> feedback_pills
    Records --> feedback_call
    
    Leaderboard --> get_records
    Records --> get_records
    Compare --> get_records
    
    Leaderboard --> get_apps
    Records --> get_apps
    Compare --> get_apps
    
    Records --> get_feedback_defs
    Records --> get_events
    
    get_records --> DBConnector
    get_apps --> DBConnector
    get_feedback_defs --> DBConnector
    get_events --> DBConnector
    
    DBConnector --> SQLAlchemyDB
    DBConnector --> SnowflakeEventTableDB
```

**Sources:** [src/dashboard/trulens/dashboard/run.py](), [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:114-214](), [src/dashboard/trulens/dashboard/tabs/]()

## Dashboard Initialization

The dashboard starts via `run_dashboard()` which spawns a subprocess running Streamlit with configured database parameters.

**Dashboard Startup Flow**

```mermaid
sequenceDiagram
    participant User
    participant run_dashboard
    participant subprocess
    participant main_py as "main.py"
    participant get_session
    participant TruSession
    participant DB
    
    User->>run_dashboard: run_dashboard(session, port)
    run_dashboard->>run_dashboard: find_unused_port()
    run_dashboard->>run_dashboard: Build streamlit args
    
    alt Snowflake Connector
        run_dashboard->>run_dashboard: Add --snowflake-* args
    else Other Database
        run_dashboard->>run_dashboard: Add --database-url
    end
    
    run_dashboard->>subprocess: Popen(streamlit run main.py ...)
    subprocess->>main_py: Start streamlit app
    main_py->>get_session: @st.cache_resource
    get_session->>get_session: Parse command line args
    get_session->>TruSession: Initialize with parsed args
    TruSession->>DB: Create/connect database
    get_session-->>main_py: Return cached session
    main_py->>main_py: Load pages
    subprocess-->>run_dashboard: Process started
    run_dashboard-->>User: Dashboard URL
```

**Sources:** [src/dashboard/trulens/dashboard/run.py:41-311](), [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:114-214]()

### Command Line Arguments

The dashboard accepts various command line arguments parsed in `get_session()`:

| Argument | Purpose |
|----------|---------|
| `--database-url` | SQLAlchemy database URL for traditional databases |
| `--database-prefix` | Table prefix (default: `trulens_`) |
| `--snowflake-*` | Snowflake connection parameters (account, user, role, etc.) |
| `--snowflake-use-account-event-table` | Use Snowflake account-level event table for OTEL |
| `--snowflake-spcs-mode` | Enable Snowpark Container Services mode |
| `--sis-compatibility` | Enable Streamlit in Snowflake compatibility mode |
| `--otel-tracing` | Enable OTEL tracing mode |

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:121-145]()

## Page Structure

The dashboard consists of four main pages, each implemented as a separate Python module in `src/dashboard/trulens/dashboard/tabs/`.

**Page Navigation Structure**

```mermaid
graph TB
    subgraph "Dashboard Navigation"
        sidebar["Sidebar<br/>(render_sidebar)"]
        app_selector["App Selector<br/>(selectbox)"]
        refresh["Refresh Button"]
    end
    
    subgraph "Page Modules"
        Leaderboard["Leaderboard.py<br/>App comparison & aggregates"]
        Records["Records.py<br/>Record viewer & trace details"]
        Compare["Compare.py<br/>Side-by-side app comparison"]
        Evaluations["Evaluations.py<br/>Deferred feedback status"]
    end
    
    sidebar --> app_selector
    sidebar --> refresh
    
    app_selector --> Leaderboard
    app_selector --> Records
    app_selector --> Compare
    app_selector --> Evaluations
    
    refresh --> Leaderboard
    refresh --> Records
    refresh --> Compare
    refresh --> Evaluations
```

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:315-360]()

### Leaderboard Page

The Leaderboard page displays aggregated metrics across application versions, including average feedback scores, latency, cost, and token usage.

**Leaderboard Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant Leaderboard_Page as "Leaderboard.py"
    participant get_records_and_feedback
    participant get_app_versions
    participant _preprocess_df
    participant AgGrid
    
    User->>Leaderboard_Page: Navigate to page
    Leaderboard_Page->>Leaderboard_Page: init_page_state()
    Leaderboard_Page->>Leaderboard_Page: render_sidebar()
    Leaderboard_Page->>get_records_and_feedback: Fetch records
    get_records_and_feedback-->>Leaderboard_Page: records_df, feedback_cols
    Leaderboard_Page->>get_app_versions: Fetch app versions
    get_app_versions-->>Leaderboard_Page: app_versions_df
    Leaderboard_Page->>_preprocess_df: Aggregate by app_version
    _preprocess_df-->>Leaderboard_Page: aggregated_df
    Leaderboard_Page->>AgGrid: Render grid
    AgGrid-->>User: Interactive table
```

Key aggregations performed by `_preprocess_df()`:

- **Records**: Count of records per app version
- **Average Latency**: Mean latency across records
- **Total Cost**: Sum of costs (separated by currency: USD vs Snowflake credits)
- **Total Tokens**: Sum of tokens used
- **Feedback Columns**: Mean score for each feedback function

**Sources:** [src/dashboard/trulens/dashboard/tabs/Leaderboard.py:66-113](), [src/dashboard/trulens/dashboard/tabs/Leaderboard.py:260-500]()

### Records Page

The Records page provides detailed record-level information with trace visualization and feedback results.

**Records Page Component Hierarchy**

```mermaid
graph TB
    Records_Page["Records.py"]
    
    subgraph "Filtering"
        app_version_filters["render_app_version_filters()"]
        search_box["Search Box"]
        adv_filters["Advanced Filters<br/>(tags, metadata)"]
    end
    
    subgraph "Record List"
        aggrid["AgGrid Table"]
        row_selection["Row Selection Handler"]
    end
    
    subgraph "Record Detail View"
        breadcrumbs["Breadcrumbs"]
        io_display["Input/Output Display"]
        metrics["Record Metrics<br/>(tokens, cost, latency)"]
        feedback_results["Feedback Results"]
        trace["Trace Visualization"]
    end
    
    subgraph "Trace Components"
        record_viewer["record_viewer()<br/>(traditional)"]
        record_viewer_otel["record_viewer_otel()<br/>(OTEL)"]
    end
    
    subgraph "Feedback Components"
        feedback_pills["_render_feedback_pills()"]
        feedback_call["_render_feedback_call()"]
        display_feedback_call["display_feedback_call()"]
    end
    
    Records_Page --> app_version_filters
    app_version_filters --> search_box
    app_version_filters --> adv_filters
    
    Records_Page --> aggrid
    aggrid --> row_selection
    
    row_selection --> breadcrumbs
    row_selection --> io_display
    row_selection --> metrics
    row_selection --> feedback_results
    row_selection --> trace
    
    trace --> record_viewer
    trace --> record_viewer_otel
    
    feedback_results --> feedback_pills
    feedback_pills --> feedback_call
    feedback_call --> display_feedback_call
```

**Sources:** [src/dashboard/trulens/dashboard/tabs/Records.py](), [src/dashboard/trulens/dashboard/utils/records_utils.py]()

### Compare Page

The Compare page allows side-by-side comparison of multiple app versions with differential analysis.

**Compare Page Layout**

```mermaid
graph TB
    Compare_Page["Compare.py"]
    
    subgraph "Configuration"
        num_comparators["Comparator Count<br/>(2-5 apps)"]
        app_selectors["App Version Selectors"]
    end
    
    subgraph "Comparison Views"
        feedback_plot["Feedback Comparison Plot"]
        diff_analysis["Differential Analysis"]
        record_pairs["Record Pair Comparison"]
    end
    
    subgraph "Record Matching"
        match_by_input["Match by Input"]
        match_by_metadata["Match by Metadata"]
    end
    
    Compare_Page --> num_comparators
    Compare_Page --> app_selectors
    
    app_selectors --> feedback_plot
    app_selectors --> diff_analysis
    
    diff_analysis --> record_pairs
    record_pairs --> match_by_input
    record_pairs --> match_by_metadata
```

**Sources:** [src/dashboard/trulens/dashboard/tabs/Compare.py]()

## Data Retrieval and Caching

The dashboard uses Streamlit's caching mechanisms to optimize database queries.

**Cached Data Functions**

```mermaid
graph TB
    subgraph "Cached Functions"
        get_session["@st.cache_resource<br/>get_session()"]
        get_records["@st.cache_data(ttl=10s)<br/>get_records_and_feedback()"]
        get_apps["@st.cache_data(ttl=10s)<br/>get_apps()"]
        get_feedback_defs["@st.cache_data(ttl=10s)<br/>get_feedback_defs()"]
        get_app_versions["@st.cache_data(ttl=10s)<br/>get_app_versions()"]
        get_event_otel_spans["@st.cache_data(ttl=10s)<br/>_get_event_otel_spans()"]
    end
    
    subgraph "Database Layer"
        DB["DB.get_records_and_feedback()"]
        DB_get_apps["DB.get_apps()"]
        DB_get_feedback_defs["DB.get_feedback_defs()"]
        DB_get_events["DB.get_events()"]
    end
    
    get_session --> get_records
    get_session --> get_apps
    get_session --> get_feedback_defs
    
    get_records --> DB
    get_apps --> DB_get_apps
    get_feedback_defs --> DB_get_feedback_defs
    get_app_versions --> get_apps
    get_event_otel_spans --> DB_get_events
```

Cache TTL is set to 10 seconds via `CACHE_TTL` constant in [src/dashboard/trulens/dashboard/constants.py]().

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:216-292](), [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:687-720]()

### Query Parameters and Session State

The dashboard uses URL query parameters to persist filtering and selection state:

| Query Param | Purpose | Example |
|-------------|---------|---------|
| `app_name` | Selected app name | `?app_name=my_app` |
| `app_ids` | Selected app IDs for comparison | `?app_ids=id1,id2` |
| `filter.search` | App version search query | `?filter.search=v1.0` |
| `filter.tags.multiselect` | Selected tags | `?filter.tags.multiselect=prod,staging` |
| `filter.metadata.{key}.multiselect` | Selected metadata values | `?filter.metadata.env.multiselect=prod` |

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:54-86](), [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:406-464]()

## Record and Trace Visualization

The dashboard provides two distinct record viewers based on the storage mode: traditional and OTEL.

**Record Viewer Selection Logic**

```mermaid
graph TB
    render_trace["_render_trace()"]
    
    is_otel{"is_otel_tracing_enabled()"}
    is_sis{"is_sis_compatibility_enabled()"}
    
    has_record_json{"Has record_json<br/>in selected_row?"}
    has_event_spans{"get_event_otel_spans()<br/>returns spans?"}
    
    record_viewer_traditional["record_viewer()<br/>(components/record_viewer.py)"]
    record_viewer_otel["record_viewer_otel()<br/>(components/record_viewer_otel.py)"]
    
    warning_sis["Display warning:<br/>Trace view not available in SiS"]
    warning_no_data["Display warning:<br/>No trace data available"]
    
    render_trace --> is_sis
    is_sis -->|True| warning_sis
    is_sis -->|False| is_otel
    
    is_otel -->|True| has_event_spans
    is_otel -->|False| has_record_json
    
    has_event_spans -->|Yes| record_viewer_otel
    has_event_spans -->|No| warning_no_data
    
    has_record_json -->|Yes| record_viewer_traditional
    has_record_json -->|No| warning_no_data
```

**Sources:** [src/dashboard/trulens/dashboard/tabs/Records.py:178-246](), [src/dashboard/trulens/dashboard/streamlit.py:267-308]()

### Traditional Record Viewer

The traditional record viewer (`record_viewer()`) displays a tree structure of `RecordAppCall` objects.

**Traditional Record Viewer Data Structure**

```mermaid
graph TB
    record_json["record_json<br/>(Record schema)"]
    app_json["app_json<br/>(AppDefinition schema)"]
    
    calls["calls: List[RecordAppCall]"]
    main_call["main_input/main_output"]
    
    call1["RecordAppCall"]
    call2["RecordAppCall"]
    call3["RecordAppCall (nested)"]
    
    method["method: Method"]
    args["args: Dict"]
    rets["rets: Any"]
    stack["stack: List[RecordAppCallMethod]"]
    
    record_json --> calls
    record_json --> main_call
    calls --> call1
    calls --> call2
    call1 --> call3
    
    call1 --> method
    call1 --> args
    call1 --> rets
    call1 --> stack
```

**Sources:** [src/dashboard/trulens/dashboard/components/record_viewer.py]()

### OTEL Record Viewer

The OTEL record viewer (`record_viewer_otel()`) displays spans retrieved from the event table.

**OTEL Span Data Structure**

```mermaid
graph TB
    OtelSpan["OtelSpan<br/>(TypedDict)"]
    
    event_id["event_id: str"]
    record["record: SpanRecord"]
    record_attributes["record_attributes: Dict"]
    trace["trace: SpanTrace"]
    timestamps["start_timestamp: int<br/>timestamp: int"]
    
    span_record["SpanRecord:<br/>name, parent_span_id, status"]
    span_trace["SpanTrace:<br/>trace_id, span_id, parent_id"]
    
    span_attributes["SpanAttributes:<br/>SPAN_TYPE, RECORD_ID, etc."]
    
    OtelSpan --> event_id
    OtelSpan --> record
    OtelSpan --> record_attributes
    OtelSpan --> trace
    OtelSpan --> timestamps
    
    record --> span_record
    trace --> span_trace
    record_attributes --> span_attributes
```

OTEL spans are retrieved via `_get_event_otel_spans()` which:
1. Calls `DB.get_events()` with `record_id` filter
2. Converts event rows to `OtelSpan` format using `_map_event_to_otel_span()`
3. Handles JSON parsing, timestamp conversion, and attribute serialization

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:621-720](), [src/dashboard/trulens/dashboard/components/record_viewer_otel.py]()

## Feedback Display

Feedback results are displayed in two components: feedback pills (selection) and feedback call details (expanded view).

**Feedback Display Flow**

```mermaid
sequenceDiagram
    participant User
    participant feedback_pills as "_render_feedback_pills()"
    participant feedback_call as "_render_feedback_call()"
    participant display_call as "display_feedback_call()"
    participant identify_spans as "_identify_span_types()"
    participant filter_by_root as "_filter_eval_calls_by_root()"
    participant process_calls as "_process_eval_calls_for_display()"
    
    User->>feedback_pills: View feedback results
    feedback_pills->>feedback_pills: Sort by validity
    feedback_pills->>User: Display pills/selectbox
    
    User->>feedback_pills: Select feedback
    feedback_pills->>feedback_call: Pass selected_ff
    feedback_call->>display_call: Pass calls list
    
    display_call->>identify_spans: Separate EVAL_ROOT & EVAL
    identify_spans-->>display_call: eval_root_calls, eval_calls
    
    alt OTEL Mode
        display_call->>filter_by_root: Filter by most recent roots
        filter_by_root-->>display_call: Filtered eval_calls
    end
    
    display_call->>process_calls: Convert to DataFrame
    process_calls-->>display_call: Processed DataFrame
    
    display_call->>User: Display DataFrame with scores
```

**Sources:** [src/dashboard/trulens/dashboard/utils/records_utils.py:143-197](), [src/dashboard/trulens/dashboard/utils/records_utils.py:272-346]()

### Feedback Call Deduplication

For OTEL spans, feedback calls may be duplicated if re-evaluated. The dashboard filters duplicates using `_filter_duplicate_span_calls()`:

1. Groups `EVAL_ROOT` spans by `(args_span_id, args_span_attribute)` to identify unique evaluation inputs
2. Within each group, keeps only the `EVAL_ROOT` with the most recent `timestamp`
3. Returns filtered DataFrame with only the latest evaluation for each input

**Sources:** [src/dashboard/trulens/dashboard/utils/records_utils.py:199-270]()

### Groundedness Expansion

For groundedness feedback, the dashboard expands reasons into a detailed table using `expand_groundedness_df()`:

```python
# Input: DataFrame with 'reasons' column containing list[dict]
# Output: Expanded DataFrame with columns:
#   - "Statement"
#   - "Supporting Evidence from Source"
#   - "score"
```

**Sources:** [src/dashboard/trulens/dashboard/display.py:120-175]()

## OTEL vs Traditional Mode

The dashboard automatically detects the storage mode and adapts its behavior.

**Mode Detection and Branching**

```mermaid
graph TB
    is_otel["is_otel_tracing_enabled()"]
    
    subgraph "Traditional Mode"
        trad_get_records["DB.get_records_and_feedback()<br/>(joins Record & Feedback tables)"]
        trad_record_viewer["record_viewer()<br/>(displays RecordAppCall tree)"]
        trad_feedback["Feedback from FeedbackResult table"]
    end
    
    subgraph "OTEL Mode"
        otel_get_records["DB._get_records_and_feedback_otel()<br/>(queries Event table)"]
        otel_get_events["DB.get_events()<br/>(filters by record_id)"]
        otel_record_viewer["record_viewer_otel()<br/>(displays OtelSpan tree)"]
        otel_feedback["Feedback from EVAL/EVAL_ROOT spans"]
    end
    
    is_otel -->|False| trad_get_records
    is_otel -->|False| trad_record_viewer
    is_otel -->|False| trad_feedback
    
    is_otel -->|True| otel_get_records
    is_otel -->|True| otel_get_events
    is_otel -->|True| otel_record_viewer
    is_otel -->|True| otel_feedback
```

**Sources:** [src/core/trulens/core/otel/utils.py](), [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:722-803]()

### Cross-Format Record Detection

When no records are found, the dashboard checks for records in the opposite format and displays a helpful error message via `_show_no_records_error()`:

**Cross-Format Check Logic**

```mermaid
graph TB
    no_records["No records found"]
    
    check_cross["_check_cross_format_records()"]
    count_otel["Count Event table records"]
    count_trad["Count Record table records"]
    
    compare{"Compare counts<br/>in current vs other mode"}
    
    error_switch_to_otel["Error: Found {n} records in OTEL format.<br/>Remove TRULENS_OTEL_TRACING=0"]
    error_switch_to_trad["Error: Found {n} records in traditional format.<br/>Set TRULENS_OTEL_TRACING=0"]
    error_none["Error: No records found"]
    
    no_records --> check_cross
    check_cross --> count_otel
    check_cross --> count_trad
    
    count_otel --> compare
    count_trad --> compare
    
    compare -->|OTEL mode + trad records exist| error_switch_to_trad
    compare -->|Trad mode + OTEL records exist| error_switch_to_otel
    compare -->|No records in either| error_none
```

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:722-803]()

## Snowflake Integration

The dashboard provides specialized support for Snowflake deployments.

### Snowflake Connection Configuration

When launched with a `SnowflakeConnector`, `run_dashboard()` passes Snowflake-specific arguments:

```python
# Arguments passed to dashboard subprocess
--snowflake-account <account>
--snowflake-user <user>
--snowflake-role <role>
--snowflake-database <database>
--snowflake-schema <schema>
--snowflake-warehouse <warehouse>
--snowflake-host <host>
```

For SPCS (Snowpark Container Services) mode:
- Adds `--snowflake-spcs-mode` flag
- Uses OAuth token from `/snowflake/session/token`
- Sets `authenticator=oauth`

**Sources:** [src/dashboard/trulens/dashboard/run.py:137-186]()

### Account Event Table Access

When `use_account_event_table=True`, the dashboard connects to `SnowflakeEventTableDB` which queries the account-level event table via `SYSTEM$GET_AI_OBSERVABILITY_EVENTS()`:

**Snowflake Event Table Query**

```sql
SELECT *
FROM TABLE(SNOWFLAKE.LOCAL.GET_AI_OBSERVABILITY_EVENTS(
    ?, ?, ?, ?  -- database, schema, app_name, app_type
))
WHERE <filters>
```

The `app_type` parameter can be:
- `"EXTERNAL AGENT"` - For TruLens-instrumented apps
- `"CORTEX AGENT"` - For Snowflake Cortex Search agents

**Sources:** [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py:115-183]()

### SiS Compatibility Mode

When `--sis-compatibility` is enabled, the dashboard adapts to Streamlit in Snowflake constraints:

| Component | Standard Mode | SiS Mode |
|-----------|---------------|----------|
| AgGrid | Interactive table with filters | Native st.dataframe |
| Record Viewer | Custom React component | Native Streamlit components |
| Logo | SVG with `st.logo()` | Disabled |
| Pills | `st.pills()` (Streamlit 1.40+) | `st.selectbox()` |

Detection: `is_sis_compatibility_enabled()` checks for `Feature.SIS_COMPATIBILITY` in experimental features.

**Sources:** [src/dashboard/trulens/dashboard/utils/dashboard_utils.py:88-101]()

## Programmatic API

The dashboard exposes programmatic functions in `trulens.dashboard.streamlit` module for embedding in custom applications:

### `trulens_leaderboard(app_ids)`

Renders the leaderboard view with aggregated metrics for specified app IDs.

**Sources:** [src/dashboard/trulens/dashboard/streamlit.py:69-214]()

### `trulens_feedback(record)`

Renders feedback pills and details for a given record (accepts `Record` object or `record_id` string).

**Sources:** [src/dashboard/trulens/dashboard/streamlit.py:216-265]()

### `trulens_trace(record)`

Displays the trace view for a record. Automatically selects between traditional and OTEL record viewers.

**Sources:** [src/dashboard/trulens/dashboard/streamlit.py:267-308]()

## Styling and Visualization

The dashboard uses a custom styling system defined in `src/dashboard/trulens/dashboard/ux/styles.py`.

### Feedback Category System

Feedback scores are categorized and color-coded based on direction (higher is better vs lower is better):

**Category Definitions**

| Direction | Category | Threshold | Color | Icon |
|-----------|----------|-----------|-------|------|
| HIGHER_IS_BETTER | PASS | ≥ 0.8 | Green | ✅ |
| HIGHER_IS_BETTER | WARNING | ≥ 0.6 | Yellow | ⚠️ |
| HIGHER_IS_BETTER | FAIL | < 0.6 | Red | 🛑 |
| LOWER_IS_BETTER | PASS | ≤ 0.2 | Green | ✅ |
| LOWER_IS_BETTER | WARNING | ≤ 0.4 | Yellow | ⚠️ |
| LOWER_IS_BETTER | FAIL | > 0.4 | Red | 🛑 |

Categories are determined via `CATEGORY.of_score(score, higher_is_better)`.

**Sources:** [src/dashboard/trulens/dashboard/ux/styles.py:33-111]()

### AgGrid Cell Rules

For interactive tables, cell highlighting rules are applied via `cell_rules`:

```python
cell_rules = {
    "HIGHER_IS_BETTER": {
        "pass": "params.value >= 0.8",
        "warning": "params.value >= 0.6 && params.value < 0.8",
        "fail": "params.value < 0.6"
    },
    "LOWER_IS_BETTER": {
        "pass": "params.value <= 0.2",
        "warning": "params.value > 0.2 && params.value <= 0.4",
        "fail": "params.value > 0.4"
    }
}
```

**Sources:** [src/dashboard/trulens/dashboard/ux/styles.py:119-177]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb](docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb)
- [examples/experimental/custom_instructions_test.ipynb](examples/experimental/custom_instructions_test.ipynb)
- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/feedback/feedback.py](src/core/trulens/core/feedback/feedback.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/schema/feedback.py](src/core/trulens/core/schema/feedback.py)
- [src/core/trulens/core/utils/deprecation.py](src/core/trulens/core/utils/deprecation.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/feedback/trulens/feedback/llm_provider.py](src/feedback/trulens/feedback/llm_provider.py)
- [src/feedback/trulens/feedback/prompts.py](src/feedback/trulens/feedback/prompts.py)
- [src/feedback/trulens/feedback/v2/feedback.py](src/feedback/trulens/feedback/v2/feedback.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [tests/unit/static/golden/api.trulens.3.11.yaml](tests/unit/static/golden/api.trulens.3.11.yaml)
- [tests/unit/static/golden/api.trulens_eval.3.11.yaml](tests/unit/static/golden/api.trulens_eval.3.11.yaml)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_feedback_criteria_and_additional_instructions.py](tests/unit/test_feedback_criteria_and_additional_instructions.py)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



## Purpose and Scope

This page provides an overview of advanced TruLens capabilities for power users who need to extend beyond basic application monitoring and evaluation. These features enable fine-grained control over instrumentation, feedback evaluation, and data ingestion patterns.

**Topics covered:**
- Custom instrumentation of application methods
- Feedback function customization with criteria and instructions
- Evaluation modes and deferred processing patterns
- Virtual runs and log ingestion for offline evaluation
- Cost tracking and endpoint management

**For detailed information, see:**
- [Custom Instrumentation with @instrument](#6.1)
- [Feedback Function Customization](#6.2)
- [Evaluation Modes and Deferred Processing](#6.3)
- [Virtual Runs and Log Ingestion](#6.4)
- [Cost Tracking and Endpoint Management](#6.5)

**Related topics covered elsewhere:**
- Basic app setup: [Application Instrumentation and OTEL Integration](#2.2)
- Feedback fundamentals: [Feedback and Metric Evaluation System](#2.1)
- Session management: [Session and Database Management](#2.3)

---

## Custom Instrumentation Architecture

TruLens provides the `@instrument` decorator for adding custom tracing to any Python function. This enables fine-grained observability of application logic beyond framework-provided instrumentation.

### Instrumentation Decorator

The `@instrument` decorator creates OpenTelemetry spans with customizable attributes and span types. It supports both synchronous and asynchronous functions, generators, and method calls.

```mermaid
graph TB
    UserFunc["User Function<br/>(decorated)"]
    InstrumentDec["@instrument<br/>Decorator"]
    Wrapper["wrapt.decorator<br/>Wrapper"]
    ContextMgr["OtelRecordingContext"]
    SpanCreation["Span Creation"]
    AttrSetting["Attribute Setting"]
    SpanEnd["Span End"]
    
    UserFunc -->|"wrapped by"| InstrumentDec
    InstrumentDec -->|"creates"| Wrapper
    Wrapper -->|"checks"| ContextMgr
    ContextMgr -->|"if recording"| SpanCreation
    SpanCreation -->|"executes function"| AttrSetting
    AttrSetting -->|"on completion"| SpanEnd
    
    AttrSetting -->|"sets"| SpanType["SpanAttributes.SPAN_TYPE"]
    AttrSetting -->|"sets"| CallAttrs["CALL.FUNCTION<br/>CALL.KWARGS<br/>CALL.RETURN"]
    AttrSetting -->|"sets"| CustomAttrs["User-Defined<br/>Attributes"]
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `instrument` class | [src/core/trulens/core/otel/instrument.py:198-450]() | Main decorator implementation |
| `_set_span_attributes` | [src/core/trulens/core/otel/instrument.py:97-156]() | Attribute setting logic |
| `create_function_call_context_manager` | [src/core/trulens/core/otel/function_call_context_manager.py]() | Span lifecycle management |

**Span Types** defined in [src/otel/semconv/trulens/otel/semconv/trace.py:60-114]():
- `RECORD_ROOT`: Root span for app execution
- `EVAL_ROOT`: Root span for feedback evaluation
- `EVAL`: Individual feedback computation
- `RETRIEVAL`: Retrieval operations
- `GENERATION`: LLM generation calls
- `GRAPH_TASK`, `GRAPH_NODE`, `WORKFLOW_STEP`: Graph/workflow components
- `AGENT`, `TOOL`, `RERANKER`, `MCP`: Semantic operation types

**Attribute Specification Patterns:**

```mermaid
graph LR
    AttrInput["Attributes Parameter"]
    DictPattern["Dict[str, str]"]
    FuncPattern["Callable"]
    NonePattern["None / {}"]
    
    AttrInput --> DictPattern
    AttrInput --> FuncPattern
    AttrInput --> NonePattern
    
    DictPattern -->|"maps to kwargs"| StaticMapping["kwargs['key'] → attribute"]
    FuncPattern -->|"calls with signature"| DynamicFunc["func(ret, exception, *args, **kwargs)"]
    NonePattern -->|"no custom attrs"| Default["Standard call attributes only"]
```

The decorator resolves attributes via `_resolve_attributes` [src/core/trulens/core/otel/instrument.py:76-94](), supporting:
1. **Static mapping**: Dict mapping attribute keys to kwarg names
2. **Dynamic callable**: Function receiving return value, exception, args, and kwargs
3. **Default**: Empty dict for standard instrumentation only

**Sources:** [src/core/trulens/core/otel/instrument.py:198-450](), [src/otel/semconv/trulens/otel/semconv/trace.py:34-419](), [src/core/trulens/experimental/otel_tracing/core/span.py:105-234]()

---

## Feedback Function Customization

Feedback functions (now called `Metric` in newer versions) support extensive customization to align evaluation with specific requirements. Customization occurs at multiple levels: prompt engineering, output scaling, and execution parameters.

### Customization Hierarchy

```mermaid
graph TB
    Metric["Metric/Feedback<br/>Instance"]
    BaseImpl["Base Implementation<br/>(e.g., context_relevance)"]
    SystemPrompt["System Prompt<br/>Generation"]
    Criteria["Custom Criteria"]
    AddlInstr["additional_instructions"]
    Examples["Few-Shot Examples"]
    OutputSpace["Output Space<br/>(0-3, 0-10, binary)"]
    Temperature["Temperature<br/>Parameter"]
    
    Metric --> BaseImpl
    BaseImpl --> SystemPrompt
    SystemPrompt --> Criteria
    SystemPrompt --> AddlInstr
    SystemPrompt --> Examples
    SystemPrompt --> OutputSpace
    Metric --> Temperature
    
    Criteria -->|"overrides"| DefaultCriteria["Default Criteria<br/>from v2.feedback"]
    AddlInstr -->|"appends to"| DefaultCriteria
    Examples -->|"formatted as"| FewShotFormat["FewShotExamples.format_examples()"]
```

**Customization Parameters** in [src/feedback/trulens/feedback/llm_provider.py:546-622]():

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `criteria` | `Optional[str]` | Override default evaluation criteria | None (uses template) |
| `additional_instructions` | `Optional[str]` | Add instructions to default criteria | None |
| `examples` | `Optional[List[Tuple]]` | Few-shot examples for alignment | None |
| `min_score_val` | `int` | Minimum score value | 0 |
| `max_score_val` | `int` | Maximum score value | 3 |
| `temperature` | `float` | LLM temperature (if supported) | 0.0 |

### Prompt Generation Pipeline

```mermaid
graph LR
    Template["Base Template<br/>(v2.feedback)"]
    Criteria["User Criteria"]
    AddlInstr["Additional Instructions"]
    Examples["Few-Shot Examples"]
    OutputSpace["Output Space"]
    
    Template -->|"format with"| Criteria
    Template -->|"append"| AddlInstr
    Template -->|"append"| Examples
    Template -->|"set scale"| OutputSpace
    
    Criteria --> FinalPrompt["Final System Prompt"]
    AddlInstr --> FinalPrompt
    Examples --> FinalPrompt
    OutputSpace --> FinalPrompt
    
    FinalPrompt -->|"sent to"| LLMProvider["LLMProvider._create_chat_completion()"]
```

The `generate_system_prompt` method [src/feedback/trulens/feedback/v2/feedback.py:306-357]() in `CriteriaOutputSpaceMixin` orchestrates prompt construction:

1. **Base criteria**: Uses `criteria_template` if no custom criteria provided
2. **Instructions**: Appends `additional_instructions` with header
3. **Output space**: Validates and formats score range (0-3, 0-10, or binary)
4. **Examples**: Formats few-shot examples via `FewShotExamples.format_examples()` [src/feedback/trulens/feedback/v2/feedback.py:218-229]()

**Chain-of-Thought vs. Direct Scoring:**

| Method | Output Schema | Reasoning | Use Case |
|--------|---------------|-----------|----------|
| `generate_score()` | `BaseFeedbackResponse` | Minimal | Fast evaluation |
| `generate_score_and_reasons()` | `ChainOfThoughtResponse` | Full CoT | Detailed analysis |

Both methods in [src/feedback/trulens/feedback/llm_provider.py:166-524]() use capability caching to probe model support for structured outputs, reasoning effort, and temperature.

**Sources:** [src/feedback/trulens/feedback/llm_provider.py:166-622](), [src/feedback/trulens/feedback/v2/feedback.py:232-357](), [src/feedback/trulens/feedback/prompts.py:8-15](), [tests/unit/test_feedback_criteria_and_additional_instructions.py:1-196]()

---

## Evaluation Modes and Processing Patterns

TruLens supports multiple feedback evaluation patterns via the `FeedbackMode` enum, enabling trade-offs between latency, throughput, and resource isolation.

### FeedbackMode Enumeration

```mermaid
graph TB
    FeedbackMode["FeedbackMode Enum"]
    
    FeedbackMode --> NONE["NONE<br/>'No evaluation'"]
    FeedbackMode --> WITH_APP["WITH_APP<br/>'Synchronous,<br/>blocks app return'"]
    FeedbackMode --> WITH_APP_THREAD["WITH_APP_THREAD<br/>'Async in app process'"]
    FeedbackMode --> DEFERRED["DEFERRED<br/>'Separate evaluator process'"]
    
    NONE -->|"Use case"| NoneUse["Development/<br/>selective evaluation"]
    WITH_APP -->|"Use case"| WithAppUse["Real-time guardrails"]
    WITH_APP_THREAD -->|"Use case"| ThreadUse["Default OTEL mode"]
    DEFERRED -->|"Use case"| DeferredUse["High-volume/<br/>resource isolation"]
    
    WITH_APP_THREAD -->|"requires"| OtelReq["OTEL tracing enabled"]
    DEFERRED -->|"requires"| EvalStart["start_deferred_feedback_evaluator()"]
```

Defined in [src/core/trulens/core/schema/feedback.py:35-61]():

| Mode | Execution | Blocking | Process | OTEL Requirement |
|------|-----------|----------|---------|------------------|
| `NONE` | Never | No | N/A | No |
| `WITH_APP` | Immediate | Yes | Same as app | No |
| `WITH_APP_THREAD` | Background | No | Same as app | Yes (enforced in App.__init__) |
| `DEFERRED` | Polling | No | Separate evaluator | No |

### Evaluator Architecture

```mermaid
graph TB
    App["App Instance"]
    Evaluator["Evaluator<br/>(utils.evaluator)"]
    Thread["Background Thread"]
    EventTable["Event Table<br/>(database)"]
    Computer["FeedbackComputer"]
    
    App -->|"creates"| Evaluator
    Evaluator -->|"starts"| Thread
    Thread -->|"polls every 10s"| EventTable
    EventTable -->|"unprocessed events"| Computer
    Computer -->|"computes feedbacks"| EvalSpans["EVAL spans"]
    EvalSpans -->|"written to"| EventTable
    
    Thread -->|"tracks"| ProcessedTime["_processed_time<br/>(with 1hr delta)"]
    Thread -->|"updates"| RecordIdToCount["_record_id_to_event_count"]
    
    App -->|"calls compute_now()"| Evaluator
    Evaluator -->|"immediate"| Computer
```

**Evaluator Components** in [src/core/trulens/core/utils/evaluator.py:31-229]():

| Component | Location | Purpose |
|-----------|----------|---------|
| `Evaluator` class | [src/core/trulens/core/utils/evaluator.py:31-229]() | Manages evaluation lifecycle |
| `_run_forever` | [src/core/trulens/core/utils/evaluator.py:144-184]() | Background polling loop |
| `compute_now` | [src/core/trulens/core/utils/evaluator.py:187-229]() | Immediate evaluation trigger |
| `_processed_time` | [src/core/trulens/core/utils/evaluator.py:40]() | Tracks last processed timestamp |
| `_PROCESSED_TIME_DELTA` | [src/core/trulens/core/utils/evaluator.py:28]() | 1-hour lookback window |

**Polling Logic:**

The background thread polls every 10 seconds [src/core/trulens/core/utils/evaluator.py:180](), filtering events by:
1. **App filter**: Matches `app_name` and `app_version`
2. **Time filter**: Events after `_processed_time - _PROCESSED_TIME_DELTA`
3. **Completeness check**: Ensures all spans for a record are present

**Sources:** [src/core/trulens/core/schema/feedback.py:35-136](), [src/core/trulens/core/utils/evaluator.py:1-229](), [src/core/trulens/core/app.py:556-613]()

---

## Virtual Runs and Log Ingestion

Virtual runs enable evaluation of application behavior without executing the application itself. This supports offline analysis, benchmarking, and evaluation of third-party system logs.

### Log Ingestion Mode

```mermaid
graph TB
    Mode["Mode.LOG_INGESTION"]
    VirtualSpans["Virtual Span Creation"]
    DatasetSpec["dataset_spec<br/>(field mapping)"]
    SpanAttrs["Span Attributes"]
    
    Mode -->|"creates spans for"| Input["Input Data"]
    Input -->|"mapped via"| DatasetSpec
    DatasetSpec -->|"to"| SpanAttrs
    
    SpanAttrs -->|"contains"| RecordRoot["RECORD_ROOT attributes"]
    SpanAttrs -->|"contains"| InputField["RECORD_ROOT.INPUT"]
    SpanAttrs -->|"contains"| OutputField["RECORD_ROOT.OUTPUT"]
    SpanAttrs -->|"optional"| GroundTruth["RECORD_ROOT.GROUND_TRUTH_OUTPUT"]
    
    VirtualSpans -->|"evaluated by"| Evaluator["Standard Evaluator"]
```

Defined in [src/core/trulens/core/enums.py]() as `Mode.LOG_INGESTION`.

**Dataset Specification Format:**

The `dataset_spec` parameter maps dataset columns to span attributes. Validation occurs in [src/core/trulens/core/run.py:864-938]():

```python
{
    "input": "question_column",      # Required
    "output": "answer_column",        # Required
    "expected_output": "ground_truth" # Optional
}
```

Reserved field names in [src/core/trulens/core/run.py:856]():
- `"input"`, `"output"`, `"expected_output"`
- `"record_id"`, `"app_id"`, `"tags"`, `"metadata"`

**Virtual Span Generation:**

When `Mode.LOG_INGESTION` is active, the system:
1. Creates `RECORD_ROOT` spans without executing application code
2. Maps dataset fields to span attributes via `dataset_spec`
3. Sets `RECORD_ROOT.INPUT` and `RECORD_ROOT.OUTPUT` from data
4. Optionally sets `RECORD_ROOT.GROUND_TRUTH_OUTPUT`
5. Triggers feedback evaluation on virtual spans

**Integration Points:**

| Component | Role | Location |
|-----------|------|----------|
| `RunConfig` | Specifies `mode` and `dataset_spec` | [src/core/trulens/core/run.py:899-911]() |
| `validate_dataset_spec` | Validates field mapping | [src/core/trulens/core/run.py:864-938]() |
| `Run.start()` | Initiates log ingestion | [src/core/trulens/core/run.py:865-896]() |
| `RECORD_ROOT` attributes | Virtual span schema | [src/otel/semconv/trulens/otel/semconv/trace.py:120-143]() |

**Sources:** [src/core/trulens/core/enums.py](), [src/core/trulens/core/run.py:852-938](), [src/otel/semconv/trulens/otel/semconv/trace.py:120-143]()

---

## Cost Tracking System

TruLens automatically tracks LLM API costs through the `Endpoint` abstraction, which wraps provider-specific APIs with rate limiting, cost computation, and token counting.

### Endpoint Architecture

```mermaid
graph TB
    Endpoint["Endpoint<br/>(base class)"]
    Callback["EndpointCallback"]
    Pace["Pace<br/>(rate limiter)"]
    CostComputer["CostComputer"]
    
    Endpoint -->|"has"| Callback
    Endpoint -->|"has"| Pace
    Endpoint -->|"wraps calls via"| RunInPace["run_in_pace()"]
    
    RunInPace -->|"rate limits"| Pace
    RunInPace -->|"executes"| APICall["Provider API Call"]
    APICall -->|"triggers"| Callback
    
    Callback -->|"uses"| CostComputer
    CostComputer -->|"reads"| CostConfig["Model Cost Config<br/>(JSON)"]
    CostComputer -->|"calculates"| CostAttrs["Cost Span Attributes"]
    
    CostAttrs -->|"sets"| NumTokens["NUM_TOKENS"]
    CostAttrs -->|"sets"| NumPrompt["NUM_PROMPT_TOKENS"]
    CostAttrs -->|"sets"| NumCompletion["NUM_COMPLETION_TOKENS"]
    CostAttrs -->|"sets"| CostValue["COST"]
    CostAttrs -->|"sets"| Currency["COST_CURRENCY"]
```

**Key Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `Endpoint` | [src/core/trulens/core/feedback/endpoint.py:546-577]() | Base endpoint abstraction |
| `EndpointCallback` | [src/core/trulens/core/feedback/endpoint.py:578-591]() | Cost tracking callbacks |
| `Pace` | Referenced in [src/core/trulens/core/feedback/endpoint.py:565]() | Rate limiting |
| `Cost` schema | [src/core/trulens/core/schema/base.py:1004-1102]() | Cost data model |

**Cost Span Attributes** defined in [src/otel/semconv/trulens/otel/semconv/trace.py:224-249]():

```
ai.observability.cost.cost               # Total cost in specified currency
ai.observability.cost.cost_currency      # Currency (e.g., "USD", "credits")
ai.observability.cost.model              # Model identifier
ai.observability.cost.num_tokens         # Total tokens (prompt + completion)
ai.observability.cost.num_prompt_tokens  # Input tokens
ai.observability.cost.num_completion_tokens # Output tokens
ai.observability.cost.num_reasoning_tokens  # Reasoning tokens (if applicable)
```

**Provider-Specific Implementations:**

```mermaid
graph TB
    CostComputer["CostComputer<br/>(abstract)"]
    
    CostComputer -->|"implemented by"| OpenAICost["OpenAICostComputer"]
    CostComputer -->|"implemented by"| CortexCost["CortexCostComputer"]
    CostComputer -->|"implemented by"| OtherProviders["Other Providers..."]
    
    OpenAICost -->|"tracks"| USDCost["USD currency"]
    CortexCost -->|"tracks"| CreditCost["Snowflake credits"]
    
    OpenAICost -->|"loads config"| OpenAIConfig["openai_costs.json"]
    CortexCost -->|"loads config"| CortexConfig["cortex_costs.json"]
```

**Cost Accumulation:**

Cost attributes are cumulative across nested spans. The `set_user_defined_attributes` function [src/core/trulens/experimental/otel_tracing/core/span.py:192-234]() accumulates:
- Token counts (`NUM_TOKENS`, `NUM_PROMPT_TOKENS`, `NUM_COMPLETION_TOKENS`)
- Cost values (`COST`)
- Model and currency (latest value wins)

**Rate Limiting:**

The `Pace` utility implements token bucket rate limiting:
- Configured via `rpm` (requests per minute) on `Endpoint`
- Applied via `run_in_pace()` [src/core/trulens/core/feedback/endpoint.py:571-572]()
- Supports custom `pace_me()` and `apace_me()` for sync/async

**Sources:** [src/core/trulens/core/feedback/endpoint.py:544-577](), [src/otel/semconv/trulens/otel/semconv/trace.py:224-249](), [src/core/trulens/experimental/otel_tracing/core/span.py:192-234](), [src/core/trulens/core/schema/base.py:1004-1102]()

---

## Advanced Usage Patterns

### Pattern 1: Custom Instrumentation with Attributes

```python
from trulens.core.otel.instrument import instrument
from trulens.otel.semconv.trace import SpanAttributes

@instrument(
    span_type=SpanAttributes.SpanType.RETRIEVAL,
    attributes={
        SpanAttributes.RETRIEVAL.QUERY_TEXT: "query",
        SpanAttributes.RETRIEVAL.NUM_CONTEXTS: "top_k"
    }
)
def retrieve_documents(query: str, top_k: int):
    # Implementation
    pass
```

### Pattern 2: Dynamic Attribute Functions

```python
@instrument(
    attributes=lambda ret, exc, *args, **kwargs: {
        "custom.result_count": len(ret) if ret else 0,
        "custom.query_length": len(kwargs.get("query", ""))
    }
)
def process_query(query: str):
    # Implementation
    pass
```

### Pattern 3: Feedback with Custom Criteria

```python
from trulens.core import Metric

custom_criteria = """
Evaluate if the response directly addresses the user's question.
Focus on factual accuracy and completeness.
Ignore stylistic preferences.
"""

metric = Metric(
    implementation=provider.context_relevance,
    criteria=custom_criteria,
    additional_instructions="Consider domain-specific terminology.",
    examples=[
        ({"question": "What is X?", "context": "X is Y"}, 3),
        ({"question": "What is X?", "context": "Z is unrelated"}, 0)
    ],
    min_score_val=0,
    max_score_val=3
)
```

### Pattern 4: Deferred Evaluation with Custom Evaluator

```python
from trulens.core.session import TruSession

session = TruSession(feedback_mode="deferred")
app = TruApp(app, session=session, feedbacks=[metric1, metric2])

# Start evaluator in separate process
session.start_deferred_feedback_evaluator()

# App runs without evaluation overhead
app.query("user input")

# Evaluation happens asynchronously
```

**Sources:** [src/core/trulens/core/otel/instrument.py:198-450](), [src/feedback/trulens/feedback/llm_provider.py:546-622](), [src/core/trulens/core/schema/feedback.py:35-61]()

---

# Page: Custom Instrumentation with @instrument

# Custom Instrumentation with @instrument

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



## Purpose and Scope

This page provides a detailed guide to using the `@instrument` decorator for custom code instrumentation in TruLens. The `@instrument` decorator enables OpenTelemetry-based tracing on arbitrary Python functions and methods, allowing you to capture execution details, set custom attributes, and integrate custom applications with TruLens's evaluation and observability infrastructure.

**Related Pages:**
- For framework-specific instrumentation (LangChain, LlamaIndex, etc.), see [Application Instrumentation and OTEL Integration](#2.3)
- For creating custom apps that use instrumentation, see [TruApp](#5.1)
- For evaluation-specific instrumentation, see [Evaluation Modes and Deferred Processing](#6.3)

---

## Overview: The instrument Decorator

The `instrument` class [src/core/trulens/core/otel/instrument.py:198-437]() wraps functions to generate OpenTelemetry spans. When `get_baggage("__trulens_recording__")` returns a truthy value and `instrument.enabled` is True, the decorator:

1. Creates spans via `create_function_call_context_manager()` [src/core/trulens/core/otel/function_call_context_manager.py]()
2. Captures arguments, return values, and exceptions
3. Calls `_finalize_span()` to set attributes via `_set_span_attributes()` [src/core/trulens/core/otel/instrument.py:158-196]()
4. Handles sync functions, async functions, generators, and async generators [src/core/trulens/core/otel/instrument.py:267-403]()

### instrument Decorator Architecture

```mermaid
graph TB
    UserFunc["@instrument()<br/>user_function()"]
    
    InstrumentClass["instrument class<br/>.__call__()"]
    CheckEnabled["Check instrument.enabled<br/>and get_baggage('__trulens_recording__')"]
    
    SyncWrapper["sync_wrapper<br/>(wrapt.decorator)"]
    AsyncWrapper["async_wrapper<br/>(wrapt.decorator)"]
    GenWrapper["convert_to_generator"]
    AsyncGenWrapper["async_generator_wrapper"]
    
    CreateCtx["create_function_call_context_manager()<br/>(self.create_new_span, func_name)"]
    ExecuteFunc["Execute wrapped function"]
    
    FinalizeSpan["_finalize_span()"]
    SetSpanAttrs["_set_span_attributes()"]
    GenAttrs["set_general_span_attributes()"]
    CallAttrs["set_function_call_attributes()"]
    UserAttrs["set_user_defined_attributes()"]
    
    CallEndCallbacks["Call span_end_callbacks"]
    
    Tracer["trace.get_tracer_provider()<br/>.get_tracer(TRULENS_SERVICE_NAME)"]
    
    UserFunc --> InstrumentClass
    InstrumentClass --> CheckEnabled
    CheckEnabled -->|"inspect function type"| SyncWrapper
    CheckEnabled --> AsyncWrapper
    CheckEnabled --> GenWrapper
    CheckEnabled --> AsyncGenWrapper
    
    SyncWrapper --> CreateCtx
    AsyncWrapper --> CreateCtx
    GenWrapper --> CreateCtx
    AsyncGenWrapper --> CreateCtx
    
    CreateCtx --> ExecuteFunc
    ExecuteFunc --> FinalizeSpan
    
    FinalizeSpan --> SetSpanAttrs
    SetSpanAttrs --> GenAttrs
    SetSpanAttrs --> CallAttrs
    SetSpanAttrs --> UserAttrs
    FinalizeSpan --> CallEndCallbacks
    
    CreateCtx -.->|"uses"| Tracer
```

**Sources:** [src/core/trulens/core/otel/instrument.py:198-428](), [src/core/trulens/core/otel/instrument.py:158-196](), [src/core/trulens/core/otel/function_call_context_manager.py]()

---

## Basic Usage

### Simple Function Instrumentation

The most basic usage applies the decorator without arguments:

```python
from trulens.core.otel.instrument import instrument

@instrument()
def my_function(x: int, y: int) -> int:
    return x + y
```

This automatically captures:
- Function name as span name
- Input arguments as span attributes under `ai.observability.call.kwargs.*`
- Return value as `ai.observability.call.return`
- Any exceptions as `ai.observability.call.error`

**Sources:** [tests/unit/test_otel_instrument.py:80-103](), [src/core/trulens/core/otel/instrument.py:241-283]()

### Function Name Resolution via get_func_name()

The `get_func_name()` function [src/core/trulens/core/otel/instrument.py:62-73]() derives span names:

```mermaid
graph LR
    FuncObj["func object"] --> GetFuncName["get_func_name(func)"]
    GetFuncName --> Check1{has __module__<br/>and __qualname__?}
    Check1 -->|"Yes"| Format1["f'{func.__module__}.{func.__qualname__}'"]
    Check1 -->|"No"| Check2{has __qualname__?}
    Check2 -->|"Yes"| Format2["func.__qualname__"]
    Check2 -->|"No"| Format3["func.__name__"]
    
    Format1 --> SpanName["Span Name"]
    Format2 --> SpanName
    Format3 --> SpanName
```

Example: Lambda in test produces `tests.unit.test_otel_instrument.TestOtelInstrument.test_get_func_name.<locals>.<lambda>` [tests/unit/test_otel_instrument.py:66-78]().

The `_func_name_for_instance()` closure [src/core/trulens/core/otel/instrument.py:245-265]() extends this for bound methods by prepending `instance.__class__.__module__` and `__qualname__` when no custom name is provided.

**Sources:** [src/core/trulens/core/otel/instrument.py:62-73](), [src/core/trulens/core/otel/instrument.py:245-265](), [tests/unit/test_otel_instrument.py:66-78]()

### Custom Span Names

You can override the automatic name:

```python
@instrument(name="my_custom_operation")
def complex_function_with_long_name():
    pass
```

This creates a span named `"my_custom_operation"` instead of the full module path.

**Sources:** [src/core/trulens/core/otel/instrument.py:201-221]()

---

## Setting Span Attributes

### Static Attributes

Pass a dictionary to set fixed attributes:

```python
@instrument(
    attributes={
        "operation_type": "data_processing",
        "priority": "high"
    }
)
def process_data(data):
    return transformed(data)
```

**Sources:** [src/core/trulens/core/otel/instrument.py:229-231]()

### Dynamic Attributes with Callables

For attributes that depend on runtime values, pass a callable:

```python
@instrument(
    attributes=lambda ret, exception, *args, **kwargs: {
        "result_size": len(ret) if ret else 0,
        "had_error": exception is not None,
        "input_type": type(kwargs.get("data", None)).__name__
    }
)
def process_items(data):
    return [transform(item) for item in data]
```

The callable receives:
- `ret`: Function return value (or list of yielded values for generators)
- `exception`: Exception raised, if any
- `*args`: Positional arguments (including `self` for methods)
- `**kwargs`: All keyword arguments (including bound positional args)

**Sources:** [src/core/trulens/core/otel/instrument.py:76-94](), [tests/unit/test_otel_tru_custom.py:26-38]()

### Attribute Value Mapping

You can use a special dictionary syntax to map attribute names to argument names:

```python
@instrument(
    attributes={"query_text": "query", "model_output": "return"}
)
def call_llm(query: str) -> str:
    return llm.generate(query)
```

This sets:
- `query_text` to the value of the `query` argument
- `model_output` to the return value

**Sources:** [src/core/trulens/core/otel/instrument.py:86-94]()

### Attribute Type Conversion via _convert_to_valid_span_attribute_type()

The `_convert_to_valid_span_attribute_type()` function [src/core/trulens/experimental/otel_tracing/core/span.py:91-102]() ensures OTEL compatibility:

| Input Type | Conversion | Code Path |
|------------|------------|-----------|
| `bool`, `int`, `float`, `str` | Returned directly | Line 92-93 |
| Homogeneous `list`/`tuple` of above | Returned directly | Lines 94-97 |
| Other objects | `json.dumps()` if possible | Line 98-100 via `_stringify_span_attribute()` |
| Non-JSON-serializable | `str()` of each element | Line 101 |
| Exceptions | `str(exception)` preserving message | Lines 73-76 in `_stringify_span_attribute()` |

The `_stringify_span_attribute()` helper [src/core/trulens/experimental/otel_tracing/core/span.py:56-89]() returns `(jsonified: bool, stringified: str)` tuple.

**Sources:** [src/core/trulens/experimental/otel_tracing/core/span.py:56-102]()

---

## Span Types

### Available Span Types

The `SpanAttributes.SpanType` enum defines semantic categories [src/otel/semconv/trulens/otel/semconv/trace.py:60-114]():

| Span Type | Purpose | Typical Use |
|-----------|---------|-------------|
| `UNKNOWN` | Default for unclassified operations | Generic instrumentation |
| `RECORD_ROOT` | Entry point of a traced application call | Main method invocation |
| `EVAL_ROOT` | Root of feedback evaluation | Feedback computation |
| `EVAL` | Sub-step of feedback evaluation | Individual evaluation steps |
| `GENERATION` | LLM generation call | Model invocations |
| `RETRIEVAL` | Context retrieval operation | Vector store queries |
| `RERANKER` | Reranking operation | Context reordering |
| `TOOL` | Tool/function call | Agent tool usage |
| `GRAPH_TASK`, `GRAPH_NODE` | Graph execution nodes | LangGraph operations |
| `AGENT` | Agent execution | Multi-agent systems |
| `WORKFLOW_STEP` | Workflow step | Sequential workflows |

### Setting Span Type

```python
@instrument(span_type=SpanAttributes.SpanType.RETRIEVAL)
def retrieve_contexts(query: str) -> List[str]:
    return vector_store.search(query)
```

**Note:** You cannot explicitly set `RECORD_ROOT` type - it's reserved for the main method. Attempting to do so logs a warning and defaults to `UNKNOWN` [src/core/trulens/core/otel/instrument.py:224-228]().

**Sources:** [src/otel/semconv/trulens/otel/semconv/trace.py:60-114](), [src/core/trulens/core/otel/instrument.py:222-228]()

### Span Type-Specific Attributes

Different span types support different attributes. For example, `RETRIEVAL` spans should include:

```python
@instrument(
    span_type=SpanAttributes.SpanType.RETRIEVAL,
    attributes=lambda ret, exception, *args, **kwargs: {
        SpanAttributes.RETRIEVAL.QUERY_TEXT: kwargs["query"],
        SpanAttributes.RETRIEVAL.NUM_CONTEXTS: len(ret) if ret else 0,
        SpanAttributes.RETRIEVAL.RETRIEVED_CONTEXTS: ret
    }
)
def retrieve(query: str) -> List[str]:
    return perform_retrieval(query)
```

**Sources:** [src/otel/semconv/trulens/otel/semconv/trace.py:275-288](), [tests/unit/test_otel_guardrail.py:19-30]()

---

## Context Propagation

### Recording Context Requirement

Spans are only created when `get_baggage("__trulens_recording__")` is truthy. This baggage is set by:

1. **OtelRecordingContext.__enter__()** [src/core/trulens/core/otel/instrument.py:575-599]()
   - Called by TruApp's `with tru_app:` context manager
   - Sets baggage: `"__trulens_recording__"`, `ResourceAttributes.APP_NAME`, `ResourceAttributes.APP_VERSION`, `ResourceAttributes.APP_ID`, `SpanAttributes.RUN_NAME`, `SpanAttributes.INPUT_ID`
   - Returns a `Recording` object [src/core/trulens/core/otel/recording.py]()

2. **OtelFeedbackComputationRecordingContext.__enter__()** [src/core/trulens/core/otel/instrument.py:602-648]()
   - Used for feedback evaluation spans
   - Sets `SpanAttributes.RECORD_ID`, `SpanAttributes.EVAL.TARGET_RECORD_ID`, `SpanAttributes.EVAL.METRIC_NAME`

The decorator checks this in `sync_wrapper` [src/core/trulens/core/otel/instrument.py:269]():

```python
if not self.enabled or get_baggage("__trulens_recording__") is None:
    return func(*args, **kwargs)
```

Similar checks exist in `async_wrapper` [src/core/trulens/core/otel/instrument.py:330]() and `async_generator_wrapper` [src/core/trulens/core/otel/instrument.py:366]().

**Sources:** [src/core/trulens/core/otel/instrument.py:269](), [src/core/trulens/core/otel/instrument.py:330](), [src/core/trulens/core/otel/instrument.py:366](), [src/core/trulens/core/otel/instrument.py:575-648]()

### Automatic Context Propagation (Single-Threaded)

OpenTelemetry uses thread-local context storage. When functions call each other in the same thread, `get_baggage()` [opentelemetry.baggage] retrieves values set by `set_baggage()` in `OtelRecordingContext.attach_to_context()` [src/core/trulens/core/otel/instrument.py:509-514]():

```mermaid
graph TB
    subgraph "Call Stack (Same Thread)"
        Main["@instrument main()"]
        Helper1["@instrument helper1()"]
        Helper2["@instrument helper2()"]
    end
    
    subgraph "OTEL Thread-Local Context"
        CtxStack["context_api (thread-local)<br/>context stack"]
        Baggage1["Baggage Layer 1:<br/>__trulens_recording__: Recording obj"]
        Baggage2["Baggage Layer 2:<br/>ResourceAttributes.APP_NAME<br/>ResourceAttributes.APP_VERSION<br/>SpanAttributes.RUN_NAME<br/>SpanAttributes.INPUT_ID"]
    end
    
    subgraph "Span Tree"
        RootSpan["Root Span<br/>(parent_span_id: None)"]
        ChildSpan1["Child Span 1<br/>(parent_span_id: root)"]
        ChildSpan2["Child Span 2<br/>(parent_span_id: child1)"]
    end
    
    Main -->|"get_baggage('__trulens_recording__')<br/>returns Recording"| CtxStack
    Helper1 -->|"get_baggage('__trulens_recording__')<br/>returns Recording"| CtxStack
    Helper2 -->|"get_baggage('__trulens_recording__')<br/>returns Recording"| CtxStack
    
    CtxStack --> Baggage1
    CtxStack --> Baggage2
    
    Main -->|"creates"| RootSpan
    Helper1 -->|"creates"| ChildSpan1
    Helper2 -->|"creates"| ChildSpan2
    
    RootSpan -->|"parent"| ChildSpan1
    ChildSpan1 -->|"parent"| ChildSpan2
```

The `sync_wrapper` [src/core/trulens/core/otel/instrument.py:267-283](), `async_wrapper` [src/core/trulens/core/otel/instrument.py:328-362](), and generator wrappers all check `get_baggage("__trulens_recording__")` before creating spans.

**Sources:** [src/core/trulens/core/otel/instrument.py:267-283](), [src/core/trulens/core/otel/instrument.py:328-362](), [src/core/trulens/core/otel/instrument.py:509-514]()

### Multithreaded Context Propagation via context_api.attach()

Thread-local context doesn't automatically propagate to new threads. Use `context_api.get_current()` and `context_api.attach()`:

```python
from opentelemetry.context import get_current, attach, detach
import threading

@instrument()
def parallel_processor(items):
    current_context = get_current()  # Capture current thread's context
    
    def worker(item):
        token = attach(current_context)  # Attach parent context
        try:
            process_item(item)  # Now @instrument will work
        finally:
            detach(token)  # Clean up
    
    threads = [threading.Thread(target=worker, args=(item,)) for item in items]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
```

Test [tests/unit/test_otel_multithreaded.py:16-38]() verifies with 100 threads:
- Each thread creates unique spans (distinct span_id)
- Baggage propagates (e.g., `"best_baby": "Kojikun"` accessible)
- Parent-child relationships maintained across threads

Without `attach()`, `get_baggage("__trulens_recording__")` returns `None` in child threads, so no spans are created.

The `OtelRecordingContext.attach_to_context()` method [src/core/trulens/core/otel/instrument.py:509-514]() uses `context_api.attach(set_baggage(key, value))` and stores tokens in `self.tokens` for cleanup in `__exit__()` [src/core/trulens/core/otel/instrument.py:519-535]().

**Sources:** [tests/unit/test_otel_multithreaded.py:16-71](), [src/core/trulens/core/otel/instrument.py:509-535]()

### Distributed Context Propagation via opentelemetry.propagate

For cross-process tracing, use `inject()` and `extract()` from `opentelemetry.propagate`:

```mermaid
sequenceDiagram
    participant Client["Client Process<br/>@instrument"]
    participant HTTP["HTTP Headers<br/>(traceparent, tracestate)"]
    participant Server["Server Process<br/>@instrument"]
    
    Client->>Client: "context = context_api.get_current()"
    Client->>HTTP: "inject(headers, context)"
    Note right of HTTP: "Headers: traceparent: 00-trace_id-span_id-01"
    HTTP->>Server: "HTTP Request"
    Server->>Server: "context = extract(headers)"
    Server->>Server: "token = attach(context)"
    Server->>Server: "@instrument uses propagated context"
    Server-->>HTTP: "HTTP Response"
    HTTP-->>Client: "Response"
```

**Client (inject context):**
```python
from opentelemetry.propagate import inject
import opentelemetry.context as context_api

@instrument()
def call_remote_service(data):
    headers = {}
    inject(headers, context=context_api.get_current())  # Adds traceparent header
    response = requests.post("http://server/api", json=data, headers=headers)
    return response.json()
```

**Server (extract context):**
```python
from opentelemetry.propagate import extract
from opentelemetry.context import attach, detach

def handle_request(request_headers):
    context = extract(dict(request_headers))  # Parses traceparent header
    token = attach(context)
    try:
        result = process_request()  # @instrument functions see parent trace
        return result
    finally:
        detach(token)
```

Test [tests/unit/test_otel_distributed.py:20-106]() uses `HTTPServer` and verifies:
- `trace_id` matches across client and server spans
- Server spans have correct `parent_id` from client span
- Both processes maintain their `ResourceAttributes` (app_name, app_version)

**Sources:** [tests/unit/test_otel_distributed.py:20-106]()

---

## Integration with TruApp

### Instrumenting Custom Applications with TruApp

`TruApp.__init__()` [src/core/trulens/core/app.py:496-617]() requires a `main_method` parameter specifying the app's entry point. The `_wrap_main_function()` method [src/core/trulens/core/app.py:664-685]() applies `@instrument(is_app_specific_instrumentation=True)` to this method:

```python
from trulens.apps.app import TruApp
from trulens.core.otel.instrument import instrument
from trulens.otel.semconv.trace import SpanAttributes

class MyCustomApp:
    def answer_query(self, query: str) -> str:
        # Don't manually mark as RECORD_ROOT; _wrap_main_function does it
        context = self.retrieve_context(query)
        return self.generate_answer(query, context)
    
    @instrument(span_type=SpanAttributes.SpanType.RETRIEVAL)
    def retrieve_context(self, query: str) -> str:
        return fetch_from_db(query)
    
    @instrument(span_type=SpanAttributes.SpanType.GENERATION)
    def generate_answer(self, query: str, context: str) -> str:
        return llm.generate(f"Query: {query}\nContext: {context}")

app = MyCustomApp()
tru_app = TruApp(app, main_method=app.answer_query, app_name="CustomRAG", app_version="v1")
```

The `_wrap_main_function()` implementation [src/core/trulens/core/app.py:664-685]():
1. Checks function isn't already instrumented via `_has_instrumentation()` [src/core/trulens/core/app.py:646-654]()
2. Creates wrapper: `wrapper = instrument(is_app_specific_instrumentation=True)`
3. Sets wrapper on app's `__dict__`: `app.__dict__[method_name] = wrapper(func)`

The `is_app_specific_instrumentation=True` flag [src/core/trulens/core/otel/instrument.py:232-234]() sets `TRULENS_APP_SPECIFIC_INSTRUMENT_WRAPPER_FLAG` on the wrapped function [src/core/trulens/core/otel/instrument.py:426-427]().

**Sources:** [src/core/trulens/core/app.py:496-617](), [src/core/trulens/core/app.py:664-685](), [src/core/trulens/core/app.py:646-654](), [src/core/trulens/core/otel/instrument.py:426-427](), [tests/unit/test_otel_tru_custom.py:17-73]()

### Attribute Namespacing with SpanAttributes Constants

Use `SpanAttributes` constants from [src/otel/semconv/trulens/otel/semconv/trace.py]() to namespace custom attributes:

```python
from trulens.otel.semconv.trace import SpanAttributes

@instrument(
    attributes=lambda ret, exception, *args, **kwargs: {
        f"{SpanAttributes.UNKNOWN.base}.custom_metric": compute_metric(ret),
        f"{SpanAttributes.UNKNOWN.base}.processing_time": measure_time()
    }
)
def custom_operation():
    pass
```

`SpanAttributes.UNKNOWN.base` equals `"ai.observability.unknown"` [src/otel/semconv/trulens/otel/semconv/trace.py:118](), so attributes become:
- `"ai.observability.unknown.custom_metric"`
- `"ai.observability.unknown.processing_time"`

Other available namespaces:
- `SpanAttributes.CALL.base = "ai.observability.call"` [src/otel/semconv/trulens/otel/semconv/trace.py:253]()
- `SpanAttributes.COST.base = "ai.observability.cost"` [src/otel/semconv/trulens/otel/semconv/trace.py:227]()
- `SpanAttributes.RETRIEVAL.base = "ai.observability.retrieval"` [src/otel/semconv/trulens/otel/semconv/trace.py:278]()
- `SpanAttributes.GENERATION.base = "ai.observability.generation"` [src/otel/semconv/trulens/otel/semconv/trace.py:292]()

Test example [tests/unit/test_otel_tru_custom.py:26-38]() uses `f"{SpanAttributes.UNKNOWN.base}.nested_attr1"` which appears in spans as `"ai.observability.unknown.nested_attr1"`.

**Sources:** [src/otel/semconv/trulens/otel/semconv/trace.py:115-292](), [tests/unit/test_otel_tru_custom.py:26-62](), [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv:3]()

---

## Handling Different Function Types

### Synchronous Functions

Standard functions work as shown in previous examples. The decorator applies a synchronous wrapper [src/core/trulens/core/otel/instrument.py:267-284]().

### Asynchronous Functions

The decorator automatically detects and handles async functions:

```python
@instrument()
async def async_operation(x: int) -> int:
    await asyncio.sleep(0.1)
    return x * 2
```

Uses async wrapper [src/core/trulens/core/otel/instrument.py:328-362]().

**Sources:** [tests/unit/test_otel_instrument.py:178-201](), [src/core/trulens/core/otel/instrument.py:328-362]()

### Generator Functions

For generators, the decorator collects all yielded values:

```python
@instrument(
    attributes=lambda ret, exception, *args, **kwargs: {
        "values_yielded": ret  # ret is a list of all yielded values
    }
)
def generate_items():
    yield 1
    yield 2
    yield 3
```

The span is finalized when the generator is exhausted or garbage collected [src/core/trulens/core/otel/instrument.py:285-327]().

**Sources:** [tests/unit/test_otel_instrument.py:143-177](), [src/core/trulens/core/otel/instrument.py:295-305]()

### Async Generators

Similarly handled with async generator wrapper:

```python
@instrument()
async def async_generate_items():
    for i in range(10):
        await asyncio.sleep(0.01)
        yield i
```

**Sources:** [tests/unit/test_otel_instrument.py:203-253](), [src/core/trulens/core/otel/instrument.py:364-403]()

---

## Advanced Features

### Span End Callbacks

Execute custom logic when a span ends by passing callbacks via a special kwarg:

```python
from trulens.otel.semconv.constants import TRULENS_SPAN_END_CALLBACKS

def my_callback(span):
    print(f"Span {span.name} ended with attributes: {span.attributes}")

@instrument()
def my_function():
    pass

# Call with callback
my_function(**{TRULENS_SPAN_END_CALLBACKS: [my_callback]})
```

Callbacks receive the completed span object before it's exported [src/core/trulens/core/otel/instrument.py:190-191]().

**Sources:** [src/core/trulens/core/otel/instrument.py:158-196](), [src/otel/semconv/trulens/otel/semconv/constants.py]()

### User-Defined Attributes Only Mode

When wrapping a function that's already instrumented, you can append attributes without re-setting base attributes:

```python
@instrument(
    create_new_span=False,
    only_set_user_defined_attributes=True,
    attributes={"extra_info": "value"}
)
def already_instrumented_function():
    pass
```

This is used internally for cost tracking [src/core/trulens/core/otel/instrument.py:454-464]().

**Sources:** [src/core/trulens/core/otel/instrument.py:232-238](), [src/core/trulens/core/otel/instrument.py:454-464]()

### Preventing Multiple Wrappers

To ensure a function is only instrumented once:

```python
@instrument(must_be_first_wrapper=True)
def critical_function():
    pass
```

If the function is already instrumented, the decorator returns it unchanged [src/core/trulens/core/otel/instrument.py:405-413]().

**Sources:** [src/core/trulens/core/otel/instrument.py:239](), [src/core/trulens/core/otel/instrument.py:405-413]()

### Globally Disabling Instrumentation

Temporarily disable all instrumentation (useful for debugging):

```python
from trulens.core.otel.instrument import instrument

# Disable
instrument.disable_all_instrumentation()

# Re-enable
instrument.enable_all_instrumentation()
```

When disabled, decorated functions execute without creating spans [src/core/trulens/core/otel/instrument.py:269]().

**Sources:** [tests/unit/test_otel_instrument.py:255-279](), [src/core/trulens/core/otel/instrument.py:199](), [src/core/trulens/core/otel/instrument.py:430-436]()

---

## Error Handling

### Exception Capture in _finalize_span()

When an instrumented function raises an exception, it's captured in the `finally` block [src/core/trulens/core/otel/instrument.py:306-310]() (sync), [src/core/trulens/core/otel/instrument.py:345-346]() (async), and passed to `_finalize_span()` [src/core/trulens/core/otel/instrument.py:158-196]():

```python
# In sync_wrapper
try:
    result = func(*args, **kwargs)
except Exception as e:
    func_exception = e  # Captured
finally:
    _finalize_span(span, ..., func_exception, ...)  # Passed to finalizer
```

`_finalize_span()` calls `_set_span_attributes()` [src/core/trulens/core/otel/instrument.py:174-186]() which invokes `set_function_call_attributes()` [src/core/trulens/experimental/otel_tracing/core/span.py:178-189]():

```python
set_span_attribute_safely(span, SpanAttributes.CALL.ERROR, func_exception)
```

This sets `"ai.observability.call.error"` to the stringified exception. The span status is set to `STATUS_CODE_ERROR` by OpenTelemetry when the exception is raised.

Example from [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv:9]():
```
'ai.observability.call.error': 'nested3 exception'
'status': 'STATUS_CODE_ERROR'
```

Attribute callables can inspect exceptions:

```python
@instrument(
    attributes=lambda ret, exception, *args, **kwargs: {
        "had_error": exception is not None,
        "error_type": type(exception).__name__ if exception else None
    }
)
def may_fail():
    if should_fail():
        raise ValueError("Something went wrong")
    return "success"
```

After attribute setting, `_finalize_span()` re-raises the exception [src/core/trulens/core/otel/instrument.py:192-195]():

```python
exception = func_exception or attributes_exception
if exception:
    raise exception
```

**Sources:** [src/core/trulens/core/otel/instrument.py:158-196](), [src/core/trulens/core/otel/instrument.py:306-326](), [src/core/trulens/experimental/otel_tracing/core/span.py:178-189](), [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv:9]()

### Attribute Setting Error Handling in _finalize_span()

If `_set_span_attributes()` raises an exception, it's caught and logged [src/core/trulens/core/otel/instrument.py:172-189]():

```python
attributes_exception: Optional[Exception] = None
try:
    _set_span_attributes(span, span_type, func_name, func, func_exception, ...)
except Exception as e:
    logger.error(f"Error setting attributes: {e}")
    attributes_exception = e
```

After calling `span_end_callbacks`, the function re-raises the *first* exception that occurred [src/core/trulens/core/otel/instrument.py:192-195]():

```python
exception = func_exception or attributes_exception
if exception:
    raise exception
```

This means:
- If the function raised an exception, it's re-raised (attribute errors are logged but not raised)
- If only attribute setting failed, that exception is raised
- If both failed, the function exception takes precedence

**Sources:** [src/core/trulens/core/otel/instrument.py:172-195]()

---

## Integration with Feedback Computation

### Feedback Span Hierarchy via OtelFeedbackComputationRecordingContext

The `_call_feedback_function()` function [src/feedback/trulens/feedback/computer.py:728-813]() creates an `OtelFeedbackComputationRecordingContext` [src/core/trulens/core/otel/instrument.py:602-648]() which generates an `EVAL_ROOT` span:

```mermaid
graph TB
    OtelCtx["OtelFeedbackComputationRecordingContext<br/>.__enter__()"]
    TracerStart["tracer.start_as_current_span('eval_root')"]
    EvalRootSpan["EVAL_ROOT Span<br/>span_type='eval_root'<br/>metric_name, target_record_id"]
    
    CallFunc["_call_feedback_function_under_eval_span()"]
    EvalSpan1["EVAL Span 1<br/>span_type='eval'<br/>score, explanation"]
    EvalSpan2["EVAL Span 2<br/>(if multiple inputs)"]
    
    OtelCtx --> TracerStart
    TracerStart --> EvalRootSpan
    EvalRootSpan --> CallFunc
    CallFunc --> EvalSpan1
    CallFunc --> EvalSpan2
    
    EvalRootSpan -.->|"parent"| EvalSpan1
    EvalRootSpan -.->|"parent"| EvalSpan2
```

The `OtelFeedbackComputationRecordingContext.__enter__()` [src/core/trulens/core/otel/instrument.py:609-648]():
1. Gets tracer: `trace.get_tracer_provider().get_tracer(TRULENS_SERVICE_NAME)`
2. Sets baggage: `SpanAttributes.EVAL.TARGET_RECORD_ID`, `SpanAttributes.EVAL.METRIC_NAME`, etc.
3. Starts span: `self.span_context = tracer.start_as_current_span("eval_root")`
4. Sets attributes on root span: `set_general_span_attributes(root_span, SpanAttributes.SpanType.EVAL_ROOT)`

The `_call_feedback_function_under_eval_span()` function [src/feedback/trulens/feedback/computer.py:815-882]() then calls the feedback function, which may be instrumented with:

```python
@instrument(
    span_type=SpanAttributes.SpanType.EVAL,
    attributes=lambda ret, exception, *args, **kwargs: {
        SpanAttributes.EVAL.SCORE: ret[0] if isinstance(ret, tuple) else ret,
        SpanAttributes.EVAL.EXPLANATION: ret[1] if isinstance(ret, tuple) else None
    }
)
def feedback_function(input, output):
    return score, explanation
```

**Sources:** [src/core/trulens/core/otel/instrument.py:602-648](), [src/feedback/trulens/feedback/computer.py:728-813](), [src/feedback/trulens/feedback/computer.py:815-882]()

---

## Best Practices

### 1. Use Semantic Span Types
Always specify the appropriate span type for your operation:
```python
# Good
@instrument(span_type=SpanAttributes.SpanType.RETRIEVAL)
def retrieve_contexts(query): ...

# Avoid
@instrument()  # Defaults to UNKNOWN
def retrieve_contexts(query): ...
```

### 2. Name Spans Meaningfully
For deeply nested functions, use custom names:
```python
@instrument(name="database_query")  # Clear name
def _internal_impl_v2_query_helper(self, ...): ...
```

### 3. Keep Attribute Callables Simple
Avoid expensive computation in attribute callables - they execute after the function completes:
```python
# Good
attributes=lambda ret, exception, *args, **kwargs: {
    "count": len(ret) if ret else 0
}

# Avoid
attributes=lambda ret, exception, *args, **kwargs: {
    "expensive": run_analysis(ret)  # This delays span finalization
}
```

### 4. Use Namespaces for Custom Attributes
Prevent attribute key collisions:
```python
f"{SpanAttributes.UNKNOWN.base}.my_custom_field"
```

### 5. Propagate Context Explicitly in Threads
Always attach parent context in new threads to maintain trace continuity.

### 6. Handle Exceptions Gracefully
Let the decorator capture exceptions naturally - don't swallow them in try/except unless necessary.

---

## Common Patterns

### Pattern: Retrieval with Context Filtering

```python
from trulens.core.guardrails.base import context_filter

@instrument(
    span_type=SpanAttributes.SpanType.RETRIEVAL,
    attributes=lambda ret, exception, *args, **kwargs: {
        SpanAttributes.RETRIEVAL.QUERY_TEXT: kwargs["query"],
        SpanAttributes.RETRIEVAL.RETRIEVED_CONTEXTS: ret
    }
)
@context_filter(feedback=relevance_feedback, threshold=0.7)
def retrieve_filtered_contexts(query: str) -> List[str]:
    return vector_store.search(query, k=10)
```

**Sources:** [tests/unit/test_otel_guardrail.py:19-37]()

### Pattern: Nested Operations

```python
class CustomRAG:
    @instrument(attributes={"operation": "rag_query"})
    def query(self, question: str) -> str:
        contexts = self.retrieve(question)
        return self.generate(question, contexts)
    
    @instrument(span_type=SpanAttributes.SpanType.RETRIEVAL)
    def retrieve(self, question: str) -> List[str]:
        return self.vector_db.search(question)
    
    @instrument(span_type=SpanAttributes.SpanType.GENERATION)
    def generate(self, question: str, contexts: List[str]) -> str:
        return self.llm.generate(prompt=f"{question}\n\n{contexts}")
```

**Sources:** [tests/unit/test_otel_tru_custom.py:17-63]()

### Pattern: Conditional Instrumentation

```python
import os

# Only instrument in production
ENABLE_TRACING = os.getenv("ENABLE_TRACING", "false") == "true"

if ENABLE_TRACING:
    @instrument()
    def expensive_operation():
        pass
else:
    def expensive_operation():
        pass
```

Or use the global toggle:
```python
if not production:
    instrument.disable_all_instrumentation()
```

**Sources:** [tests/unit/test_otel_instrument.py:255-279]()

---

## Troubleshooting

### Spans Not Appearing

**Problem:** Instrumented functions don't generate spans.

**Solutions:**
1. Verify OTEL tracing is enabled: Check `TruSession().experimental_feature(Feature.OTEL_TRACING)`
2. Ensure function executes within recording context: Use `with tru_app:` or `tru_app.instrumented_invoke_main_method()`
3. Check decorator is applied: Verify `hasattr(func, TRULENS_INSTRUMENT_WRAPPER_FLAG)`

### Context Lost in Threads

**Problem:** Child threads don't generate spans or lose trace context.

**Solution:** Explicitly propagate context:
```python
from opentelemetry.context import get_current, attach, detach

current = get_current()
def worker():
    token = attach(current)
    try:
        instrumented_work()
    finally:
        detach(token)
```

**Sources:** [tests/unit/test_otel_multithreaded.py:16-71]()

### Attribute Errors

**Problem:** Attributes not appearing on spans or causing errors.

**Solutions:**
1. Verify attribute keys are strings
2. Check attribute values are OTEL-compatible types
3. Inspect callable signature matches `(ret, exception, *args, **kwargs)`
4. Check for typos in argument names when using value mapping

### Duplicate Spans

**Problem:** Same function generates multiple spans.

**Solution:** Use `must_be_first_wrapper=True` to prevent re-instrumentation:
```python
@instrument(must_be_first_wrapper=True)
def already_wrapped():
    pass
```

**Sources:** [src/core/trulens/core/otel/instrument.py:405-413]()

---

## Summary

The `@instrument` decorator provides flexible, powerful instrumentation for custom Python code in TruLens:

- **Basic Usage:** Simply apply `@instrument()` to capture function execution
- **Attributes:** Use static dicts or callables for dynamic span attributes
- **Span Types:** Specify semantic types (`RETRIEVAL`, `GENERATION`, etc.)
- **Context:** Automatic propagation in single-threaded; explicit in multi-threaded/distributed
- **Integration:** Seamlessly works with `TruApp` and feedback evaluation
- **Flexibility:** Handles sync/async, generators, and various execution patterns

For framework-specific apps (LangChain, LlamaIndex), instrumentation is automatic. For custom apps, `@instrument` provides the same observability capabilities with full control over what and how to trace.

**Sources:** [src/core/trulens/core/otel/instrument.py](), [tests/unit/test_otel_instrument.py](), [tests/unit/test_otel_tru_custom.py](), [tests/unit/test_otel_multithreaded.py](), [tests/unit/test_otel_distributed.py]()

---

# Page: Feedback Function Customization

# Feedback Function Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb](docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb)
- [examples/experimental/custom_instructions_test.ipynb](examples/experimental/custom_instructions_test.ipynb)
- [src/core/trulens/core/feedback/feedback.py](src/core/trulens/core/feedback/feedback.py)
- [src/core/trulens/core/schema/feedback.py](src/core/trulens/core/schema/feedback.py)
- [src/core/trulens/core/utils/deprecation.py](src/core/trulens/core/utils/deprecation.py)
- [src/feedback/trulens/feedback/llm_provider.py](src/feedback/trulens/feedback/llm_provider.py)
- [src/feedback/trulens/feedback/prompts.py](src/feedback/trulens/feedback/prompts.py)
- [src/feedback/trulens/feedback/v2/feedback.py](src/feedback/trulens/feedback/v2/feedback.py)
- [tests/unit/static/golden/api.trulens.3.11.yaml](tests/unit/static/golden/api.trulens.3.11.yaml)
- [tests/unit/static/golden/api.trulens_eval.3.11.yaml](tests/unit/static/golden/api.trulens_eval.3.11.yaml)
- [tests/unit/test_feedback_criteria_and_additional_instructions.py](tests/unit/test_feedback_criteria_and_additional_instructions.py)

</details>



## Purpose and Scope

TruLens provides four distinct patterns for customizing feedback functions to meet domain-specific evaluation requirements:

1. **Configure Existing Feedback**: Customize out-of-the-box feedback functions using parameters like `criteria`, `additional_instructions`, `examples`, output space, and temperature
2. **Custom Provider Method**: Add new evaluation methods to existing provider classes (e.g., extending `OpenAI` provider with a custom method)
3. **Pure Python Function**: Create standalone evaluation functions that don't require LLM providers
4. **Custom Provider Class**: Implement a new provider class (extending `Provider` base class) with custom evaluation methods

This document covers all four patterns with code examples and architectural diagrams. For the underlying feedback evaluation architecture, see page 2.1. For deferred evaluation modes, see page 6.3.

---

## Pattern Overview

The four customization patterns serve different use cases:

```mermaid
graph TB
    Need["Customization Need"]
    
    Need --> Config{"Existing feedback<br/>almost works?"}
    Need --> NewMetric{"Need new<br/>evaluation logic?"}
    
    Config -->|Yes| Pattern1["Pattern 1:<br/>Configure Existing Feedback<br/>(criteria, additional_instructions,<br/>examples, output space)"]
    
    NewMetric -->|Simple Python logic| Pattern3["Pattern 3:<br/>Pure Python Function<br/>(no LLM required)"]
    NewMetric -->|Needs LLM| ProviderChoice{"Use existing<br/>provider?"}
    
    ProviderChoice -->|Yes| Pattern2["Pattern 2:<br/>Custom Provider Method<br/>(add method to OpenAI, etc.)"]
    ProviderChoice -->|No| Pattern4["Pattern 4:<br/>Custom Provider Class<br/>(new Provider subclass)"]
    
    style Pattern1 fill:#e1f5ff
    style Pattern2 fill:#ffe1e1
    style Pattern3 fill:#e1ffe1
    style Pattern4 fill:#fff4e1
```

**Pattern Selection Guide:**

| Use Case | Recommended Pattern |
|----------|---------------------|
| Adjust prompt/criteria for existing metric | Pattern 1 (Configure) |
| Add domain-specific examples for RAG metrics | Pattern 1 (Configure) |
| Simple non-LLM scoring (length, regex, etc.) | Pattern 3 (Pure Python) |
| New LLM-based metric using OpenAI/Bedrock | Pattern 2 (Custom Method) |
| Integrate new LLM provider (e.g., Claude) | Pattern 4 (Custom Provider) |

**Sources:**
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:1-500]()
- [src/feedback/trulens/feedback/llm_provider.py:52-165]()
- [src/core/trulens/core/feedback/provider.py:1-100]()

---

## Pattern 1: Configure Existing Feedback

### Overview

Pattern 1 customizes out-of-the-box feedback functions through parameters. The `Feedback` class ([src/core/trulens/core/feedback/feedback.py:37-147]()) and provider feedback methods ([src/feedback/trulens/feedback/llm_provider.py:546-786]()) accept parameters that control:

- **Evaluation criteria**: What to evaluate
- **Prompting**: How to guide the LLM judge
- **Scoring**: Output range and granularity
- **Format**: With or without chain-of-thought reasoning

### Configuration Parameters

| Parameter | Type | Purpose | Applies To |
|-----------|------|---------|------------|
| `criteria` | `Optional[str]` | Override default evaluation criteria | All LLM-based feedbacks |
| `additional_instructions` | `Optional[str]` | Add instructions to default criteria | All LLM-based feedbacks |
| `examples` | `Optional[List[Tuple]]` | Provide few-shot examples | RAG triad (relevance, context relevance, groundedness) |
| `min_score_val` / `max_score_val` | `int` | Configure output score range | All LLM-based feedbacks |
| `temperature` | `float` | Control LLM sampling temperature | All LLM-based feedbacks |
| `groundedness_configs` | `GroundednessConfigs` | Special groundedness settings | Groundedness only |

**Two usage modes:**
1. **Direct provider call**: `provider.relevance(prompt, response, criteria=...)`
2. **Feedback instance**: `Feedback(provider.relevance, criteria=...).on_input_output()`

**Sources:** 
- [src/core/trulens/core/feedback/feedback.py:37-147]()
- [src/feedback/trulens/feedback/llm_provider.py:52-78]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:1-432]()

### Parameter Flow Architecture

The following diagram shows how customization parameters flow from user code through the feedback system to LLM evaluation:

```mermaid
graph TB
    subgraph "User Code"
        FeedbackCreation["Feedback(<br/>provider.method,<br/>criteria=...,<br/>additional_instructions=...,<br/>examples=...,<br/>min_score_val=0,<br/>max_score_val=3,<br/>temperature=0.0)"]
    end
    
    subgraph "Feedback Class"
        FeedbackInstance["Feedback instance<br/>(trulens.core.feedback.feedback.Feedback)"]
        StoredParams["Stored parameters:<br/>- criteria<br/>- additional_instructions<br/>- examples<br/>- min_score_val<br/>- max_score_val<br/>- temperature<br/>- groundedness_configs"]
    end
    
    subgraph "Provider Method Invocation"
        ProviderMethod["Provider method<br/>(e.g. relevance_with_cot_reasons)"]
        MethodKwargs["Method receives kwargs:<br/>criteria, additional_instructions,<br/>examples, min_score_val,<br/>max_score_val, temperature"]
    end
    
    subgraph "V2 Feedback System"
        V2FeedbackClass["V2 Feedback class<br/>(e.g. PromptResponseRelevance)"]
        GenerateSystemPrompt["generate_system_prompt()<br/>(CriteriaOutputSpaceMixin)"]
        CustomizedPrompt["Customized system prompt<br/>with criteria, instructions,<br/>examples, output space"]
    end
    
    subgraph "LLM Evaluation"
        GenerateScore["LLMProvider.generate_score()<br/>or generate_score_and_reasons()"]
        ChatCompletion["_create_chat_completion()"]
        LLMCall["LLM API call with<br/>customized prompt"]
    end
    
    FeedbackCreation --> FeedbackInstance
    FeedbackInstance --> StoredParams
    StoredParams --> ProviderMethod
    ProviderMethod --> MethodKwargs
    MethodKwargs --> V2FeedbackClass
    V2FeedbackClass --> GenerateSystemPrompt
    GenerateSystemPrompt --> CustomizedPrompt
    CustomizedPrompt --> GenerateScore
    GenerateScore --> ChatCompletion
    ChatCompletion --> LLMCall
```

**Sources:**
- [src/core/trulens/core/feedback/feedback.py:207-325]()
- [src/feedback/trulens/feedback/llm_provider.py:166-268]()
- [src/feedback/trulens/feedback/v2/feedback.py:289-357]()

### Prompt Generation Flow

The system generates customized prompts through the `CriteriaOutputSpaceMixin.generate_system_prompt()` method:

```mermaid
sequenceDiagram
    participant User
    participant ProviderMethod
    participant V2Feedback
    participant GenerateSystemPrompt
    participant Prompt
    
    User->>ProviderMethod: Call with criteria, additional_instructions, examples
    ProviderMethod->>V2Feedback: Access V2 feedback class (e.g. ContextRelevance)
    V2Feedback->>GenerateSystemPrompt: Call generate_system_prompt(criteria, additional_instructions, output_space, examples)
    
    alt No customization
        GenerateSystemPrompt->>Prompt: Return V2Feedback.system_prompt
    else Customization provided
        GenerateSystemPrompt->>GenerateSystemPrompt: Build final_criteria from criteria or criteria_template
        GenerateSystemPrompt->>GenerateSystemPrompt: Format additional_instructions section
        GenerateSystemPrompt->>GenerateSystemPrompt: Validate and format output_space_prompt
        GenerateSystemPrompt->>GenerateSystemPrompt: Format examples using FewShotExamples
        GenerateSystemPrompt->>Prompt: Assemble system_prompt_template with all components
    end
    
    Prompt->>ProviderMethod: Return customized prompt
    ProviderMethod->>ProviderMethod: Call generate_score_and_reasons(system_prompt)
```

**Sources:**
- [src/feedback/trulens/feedback/v2/feedback.py:305-357]()
- [src/feedback/trulens/feedback/llm_provider.py:269-524]()

### Criteria Customization

The `criteria` parameter completely overrides the default evaluation criteria for a feedback function. This is useful when the default criteria don't align with your domain-specific requirements.

### Default vs Custom Criteria

Each V2 feedback class defines default criteria in its `system_prompt` attribute:

| Feedback Type | Default Criteria Location |
|---------------|--------------------------|
| `ContextRelevance` | `v2.feedback.ContextRelevance.system_prompt` |
| `PromptResponseRelevance` | `v2.feedback.PromptResponseRelevance.system_prompt` |
| `Groundedness` | `v2.feedback.Groundedness.system_prompt` |
| `Coherence` | `v2.feedback.Coherence.system_prompt` |
| `Helpfulness` | `v2.feedback.Helpfulness.system_prompt` |

When `criteria` is provided, the system uses it instead of the default `criteria_template`.

### Usage Patterns

**Direct provider call:**
```python
provider.relevance(
    prompt="User query",
    response="System response",
    criteria="A relevant response should provide a clear and concise answer to the question."
)
```

**With Feedback class:**
```python
Feedback(
    provider.relevance_with_cot_reasons,
    criteria="Custom evaluation criteria here"
).on_input_output()
```

### Implementation Details

The `CriteriaOutputSpaceMixin.generate_system_prompt()` method ([src/feedback/trulens/feedback/v2/feedback.py:305-357]()) handles criteria customization:

```mermaid
graph TB
    CheckCriteria{"criteria<br/>parameter<br/>provided?"}
    UseDefault["Use self.criteria_template.format(<br/>min_score, max_score)<br/>as final_criteria"]
    UseCustom["Use provided criteria<br/>as final_criteria"]
    FormatTemplate["Format self.system_prompt_template<br/>with final_criteria"]
    
    CheckCriteria -->|No| UseDefault
    CheckCriteria -->|Yes| UseCustom
    UseDefault --> FormatTemplate
    UseCustom --> FormatTemplate
```

**Code flow:**
1. If `criteria` is `None`, use the class's `criteria_template` formatted with score bounds
2. If `criteria` is provided, use it directly as `final_criteria`
3. Format the `system_prompt_template` with the resulting `final_criteria`

**Sources:**
- [src/feedback/trulens/feedback/v2/feedback.py:320-327]()
- [tests/unit/test_feedback_criteria_and_additional_instructions.py:101-126]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:206-232]()

### Additional Instructions

The `additional_instructions` parameter adds domain-specific guidance on top of the default criteria without completely replacing them. This is ideal when you want to keep the standard evaluation logic but add context about your system.

### Parameter Migration

The parameter was previously named `custom_instructions` but has been renamed to `additional_instructions` for clarity. The old name is deprecated but still functional with a `DeprecationWarning`.

```python
# Deprecated (emits DeprecationWarning)
Feedback(provider.method, custom_instructions="...")

# Current (recommended)
Feedback(provider.method, additional_instructions="...")
```

The deprecation is handled by `handle_deprecated_kwarg()` ([src/core/trulens/core/utils/deprecation.py:118-162]()). When `custom_instructions` is detected:
1. A `DeprecationWarning` is issued referencing the new parameter name
2. The value is transferred to `additional_instructions` internally
3. The deprecated keyword argument is removed from `kwargs`

The Feedback class constructor handles this migration at initialization ([src/core/trulens/core/feedback/feedback.py:221-227]()).

**Test coverage:** [tests/unit/test_feedback_criteria_and_additional_instructions.py:220-252]()

### Usage Patterns

**Adding system context:**
```python
Feedback(
    provider.relevance_with_cot_reasons,
    additional_instructions="""
        The system you are evaluating is a business advisor for small business owners.
        Relevance should be judged based on usefulness for entrepreneurs.
    """
).on_input_output()
```

**Modifying evaluation focus:**
```python
provider.execution_efficiency_with_cot_reasons(
    trace=trace_data,
    additional_instructions="CRITICAL: Ignore step 2 in the trace!"
)
```

### Implementation Details

When both `criteria` and `additional_instructions` are provided, they are combined in the system prompt:

```mermaid
graph TB
    GenPrompt["generate_system_prompt()"]
    CheckAddl{"additional_instructions<br/>provided?"}
    FormatAddl["Format: '\\nAdditional Instructions:\\n'<br/>+ additional_instructions"]
    EmptyAddl["additional_instructions = ''"]
    CombinePrompt["Format system_prompt_template<br/>with criteria and additional_instructions"]
    
    GenPrompt --> CheckAddl
    CheckAddl -->|Yes| FormatAddl
    CheckAddl -->|No| EmptyAddl
    FormatAddl --> CombinePrompt
    EmptyAddl --> CombinePrompt
```

**Sources:**
- [src/feedback/trulens/feedback/v2/feedback.py:329-334]()
- [src/core/trulens/core/feedback/feedback.py:221-227]()
- [tests/unit/test_feedback_criteria_and_additional_instructions.py:192-219]()
- [examples/experimental/custom_instructions_test.ipynb:1-325]()

### Few-Shot Examples

The `examples` parameter provides few-shot examples to guide LLM evaluation. This is currently supported for the RAG triad feedback functions: context relevance, answer relevance, and groundedness.

### Example Format

Examples are provided as a list of tuples where each tuple contains:
1. A dictionary of feedback function arguments
2. An integer score

```python
examples_list = [
    (
        {
            "query": "What are key considerations for starting a business?",
            "response": "You should focus on building relationships with mentors..."
        },
        3  # Score
    ),
    # More examples...
]
```

### Internal Representation

The `FewShotExamples` class (at [src/feedback/trulens/feedback/v2/feedback.py:189-229]()) handles formatting:

```mermaid
graph TB
    ExamplesList["List[Tuple[Dict, int]]<br/>User-provided examples"]
    FromList["FewShotExamples.from_examples_list()"]
    FewShotEx["FewShotExamples instance<br/>with List[FewShotExample]"]
    FormatEx["format_examples()"]
    FormattedStr["Formatted string:<br/>Example 1:<br/>key: value<br/>Score: N<br/>-----"]
    AppendPrompt["Appended to system prompt"]
    
    ExamplesList --> FromList
    FromList --> FewShotEx
    FewShotEx --> FormatEx
    FormatEx --> FormattedStr
    FormattedStr --> AppendPrompt
```

### Usage Example

```python
Feedback(
    provider.relevance,
    examples=[
        ({"query": "...", "response": "..."}, 3),
        ({"query": "...", "response": "..."}, 1),
    ]
).on_input_output()
```

**Sources:**
- [src/feedback/trulens/feedback/v2/feedback.py:189-229]()
- [src/feedback/trulens/feedback/v2/feedback.py:352-355]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:285-324]()

### Output Space Configuration

The `min_score_val` and `max_score_val` parameters control the scoring range presented to the LLM judge. While TruLens always normalizes scores to 0-1, the judge uses the configured range.

### Supported Output Spaces

The `OutputSpace` enum ([src/feedback/trulens/feedback/v2/feedback.py:178-187]()) defines valid ranges:

| Output Space | Range | Prompt Description | Use Case |
|--------------|-------|-------------------|----------|
| `OutputSpace.BINARY` | (0, 1) | `BINARY_0_1_PROMPT` | Binary classification (yes/no), highest accuracy |
| `OutputSpace.LIKERT_0_3` | (0, 3) | `LIKERT_0_3_PROMPT` | Default, balanced accuracy/granularity |
| `OutputSpace.LIKERT_0_10` | (0, 10) | `LIKERT_0_10_PROMPT` | Legacy, higher granularity but lower accuracy |

The prompt text constants are defined at [src/feedback/trulens/feedback/v2/feedback.py:173-175]().

### Trade-offs

```mermaid
graph LR
    Binary["BINARY (0-1)<br/>Highest accuracy<br/>Lowest granularity"]
    Likert3["LIKERT_0_3 (0-3)<br/>Balanced<br/>DEFAULT"]
    Likert10["LIKERT_0_10 (0-10)<br/>Lowest accuracy<br/>Highest granularity<br/>LEGACY"]
    
    Binary -->|More granularity| Likert3
    Likert3 -->|More granularity| Likert10
    Likert10 -->|More accuracy| Likert3
    Likert3 -->|More accuracy| Binary
```

### Output Space Prompting

The `LLMProvider._determine_output_space()` method ([src/feedback/trulens/feedback/llm_provider.py:526-544]()) maps score ranges to output space names:

```python
def _determine_output_space(self, min_score_val: int, max_score_val: int) -> str:
    """Map (min, max) tuple to OutputSpace enum name."""
    for output in feedback_v2.OutputSpace:
        if output.value == (min_score_val, max_score_val):
            return output.name  # e.g., "LIKERT_0_3"
    raise ValueError(f"Invalid score range: [{min_score_val}, {max_score_val}]")
```

The output space name is then used by `EvalSchema.get_output_scale_prompt()` ([src/feedback/trulens/feedback/v2/feedback.py:248-258]()) to retrieve the corresponding prompt text (e.g., `"0 to 3, where 0 is the lowest score..."`).

### Usage Examples

**Binary scoring:**
```python
provider.relevance(
    prompt="...",
    response="...",
    min_score_val=0,
    max_score_val=1
)
```

**0-10 scoring:**
```python
Feedback(
    provider.context_relevance,
    min_score_val=0,
    max_score_val=10
).on_input().on(context_selector)
```

**Sources:**
- [src/feedback/trulens/feedback/v2/feedback.py:178-187]()
- [src/feedback/trulens/feedback/llm_provider.py:526-544]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:72-125]()

### Temperature Control

The `temperature` parameter controls LLM sampling temperature during feedback evaluation. Default is 0.0 for deterministic evaluation.

### Special Handling for Reasoning Models

The system detects reasoning models (o1, o3, o4, deepseek-r1 series) and handles temperature differently:

```mermaid
graph TB
    CheckModel["_is_reasoning_model()"]
    IsReasoning{"Reasoning model<br/>(o1, o3, etc.)?"}
    AddReasoningEffort["Add reasoning_effort='medium'<br/>DO NOT pass temperature"]
    AddTemperature["Add temperature parameter"]
    CreateCompletion["_create_chat_completion()"]
    
    CheckModel --> IsReasoning
    IsReasoning -->|Yes| AddReasoningEffort
    IsReasoning -->|No| AddTemperature
    AddReasoningEffort --> CreateCompletion
    AddTemperature --> CreateCompletion
```

The reasoning model detection logic is at [src/feedback/trulens/feedback/llm_provider.py:130-141]().

### Usage Example

```python
# Non-reasoning model
Feedback(
    provider.relevance,
    temperature=0.9
).on_input_output()

# For reasoning models, temperature is ignored
provider.relevance(
    prompt="...",
    response="...",
    temperature=0.5  # Ignored if using o1/o3/deepseek-r1
)
```

**Sources:**
- [src/feedback/trulens/feedback/llm_provider.py:130-141]()
- [src/feedback/trulens/feedback/llm_provider.py:201-208]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:127-149]()

### Groundedness Configuration

The `groundedness_configs` parameter provides special configuration for groundedness feedback through the `GroundednessConfigs` class.

### Configuration Options

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `use_sent_tokenize` | `bool` | Yes (no default) | When `True`, uses NLTK `sent_tokenize()` to split statements into sentences |
| `filter_trivial_statements` | `bool` | Yes (no default) | When `True`, uses `Trivial` V2 feedback to remove stylistic/non-substantive statements |

**Note:** The `GroundednessConfigs` class requires both fields to be explicitly provided (no default values). The calling code must decide whether to enable these preprocessing steps.

### Configuration Class

The `GroundednessConfigs` class ([src/core/trulens/core/feedback/feedback.py:130-133]()) is a simple Pydantic `BaseModel`:

```python
class GroundednessConfigs(BaseModel):
    use_sent_tokenize: bool
    filter_trivial_statements: bool
```

This configuration object is passed as the `groundedness_configs` parameter to groundedness feedback methods. It controls preprocessing behavior before LLM evaluation occurs.

### Usage Example

```python
from trulens.core.feedback.feedback import GroundednessConfigs

groundedness_configs = GroundednessConfigs(
    use_sent_tokenize=False,
    filter_trivial_statements=False
)

Feedback(
    provider.groundedness_measure_with_cot_reasons,
    groundedness_configs=groundedness_configs
).on(...)
```

### Effect on Evaluation

**Statement Filtering** - When `filter_trivial_statements=True`:
1. The system uses the `Trivial` V2 feedback class ([src/feedback/trulens/feedback/v2/feedback.py:465-473]())
2. Sends the list of statements to the LLM with `Trivial.system_prompt` and `Trivial.user_prompt`
3. The LLM identifies and removes stylistic/non-substantive statements
4. Groundedness evaluation proceeds only on the remaining substantive statements

**Sentence Tokenization** - When `use_sent_tokenize=True`:
1. The system imports NLTK's sentence tokenizer ([src/feedback/trulens/feedback/llm_provider.py:19-20]())
2. Calls `sent_tokenize()` to split the hypothesis/response text into individual sentences
3. Evaluates groundedness separately for each sentence rather than for the full text

These configurations provide control over preprocessing granularity and focus before groundedness scoring occurs.

**Sources:**
- [src/core/trulens/core/feedback/feedback.py:130-133]()
- [src/core/trulens/core/feedback/feedback.py:192-195]()
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:155-199]()

### Parameter Storage and Serialization

### Feedback Class Storage

The `Feedback` class stores customization parameters as instance attributes. Some are excluded from serialization (`exclude=True` in field definitions), while others are included for database storage:

```mermaid
graph TB
    FeedbackInit["Feedback.__init__()<br/>(src/core/trulens/core/feedback/feedback.py:207-325)"]
    
    subgraph "Excluded from Serialization (exclude=True)"
        ImpAgg["imp: Optional[ImpCallable]<br/>agg: Optional[AggCallable]"]
        CustomParams["examples: Optional[List[Tuple]]<br/>criteria: Optional[str]<br/>additional_instructions: Optional[str]<br/>min_score_val: Optional[int]<br/>max_score_val: Optional[int]<br/>temperature: Optional[float]<br/>groundedness_configs: Optional[GroundednessConfigs]<br/>enable_trace_compression: Optional[bool]"]
    end
    
    subgraph "Included in Serialization (for DB storage)"
        SerialFields["implementation: Union[Function, Method, None]<br/>aggregator: Union[Function, Method, None]<br/>examples: Optional[List[Tuple]]<br/>criteria: Optional[str]<br/>additional_instructions: Optional[str]<br/>(from FeedbackDefinition parent)"]
    end
    
    FeedbackInit --> ImpAgg
    FeedbackInit --> CustomParams
    FeedbackInit --> SerialFields
```

**Key points:**
- Fields marked `exclude=True` ([src/core/trulens/core/feedback/feedback.py:159-206]()) are not included in `model_dump()` output
- The `FeedbackDefinition` parent class ([src/core/trulens/core/schema/feedback.py:317-445]()) defines serializable fields like `criteria` and `additional_instructions`
- Both serialized (`implementation`) and runtime (`imp`) versions of the feedback function are stored

### Passing to Provider Methods

During feedback execution, customization parameters flow from `Feedback` instance to provider methods:

1. **Direct call:** When calling `feedback_instance(arg1, arg2, ...)`, the `Feedback.__call__()` method is invoked
2. **Parameter extraction:** Stored parameters (`criteria`, `additional_instructions`, etc.) are retrieved from instance attributes
3. **Provider invocation:** The implementation callable (`self.imp`) is called with both selector-extracted arguments and customization parameters
4. **Signature validation:** During `Feedback.__init__()`, signature inspection ([src/core/trulens/core/feedback/feedback.py:326-334]()) verifies that selector argument names match the implementation's parameters

The provider methods then use these parameters when calling `generate_system_prompt()` to build the final LLM prompt.

**Sources:**
- [src/core/trulens/core/feedback/feedback.py:159-206]()
- [src/core/trulens/core/feedback/feedback.py:326-334]()
- [src/core/trulens/core/schema/feedback.py:317-445]()

### Configuration Usage Examples

**Direct Provider Call:**

Call provider methods directly with customization parameters:

```python
from trulens.providers.openai import OpenAI

provider = OpenAI(model_engine="gpt-4o")

score, reasons = provider.relevance_with_cot_reasons(
    prompt="What is machine learning?",
    response="Machine learning is a subset of AI...",
    criteria="Response must be technically accurate",
    additional_instructions="Focus on explaining to beginners",
    min_score_val=0,
    max_score_val=3,
    temperature=0.0
)
```

**Feedback Class for Recording:**

Create `Feedback` instances with customization for use with TruLens app recording:

```python
from trulens.core import Feedback

feedback = Feedback(
    provider.relevance_with_cot_reasons,
    name="Custom Relevance",
    criteria="Custom criteria here",
    additional_instructions="Additional context here",
    examples=examples_list,
    min_score_val=0,
    max_score_val=1,
    temperature=0.5
).on_input_output()

tru_app = TruApp(app, feedbacks=[feedback])
```

**Combined Customization:**

Combine multiple customization parameters:

```python
Feedback(
    provider.execution_efficiency_with_cot_reasons,
    name="Efficiency with Domain Context",
    criteria="Judge how efficiently the agent executed its plan",
    additional_instructions="Consider that step 2 is optional for this workflow",
    min_score_val=0,
    max_score_val=3,
    temperature=0.0
).on({"trace": Selector(trace_level=True)})
```

**Sources:**
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:1-432]()
- [examples/experimental/custom_instructions_test.ipynb:143-178]()
- [tests/unit/test_feedback_criteria_and_additional_instructions.py:345-489]()

---

## Pattern 2: Custom Provider Method

### Overview

Pattern 2 adds new evaluation methods to existing provider classes. This is useful when you want to leverage an existing provider's infrastructure (API client, endpoint management, cost tracking) while implementing custom evaluation logic.

### Implementation Steps

1. **Subclass an existing provider** (e.g., `OpenAI`, `Bedrock`, `Cortex`)
2. **Add custom method** that implements your evaluation logic
3. **Use standard provider features** (endpoint, rate limiting, cost tracking)

### Example: Custom Sentiment Intensity Method

```python
from trulens.providers.openai import OpenAI

class CustomOpenAI(OpenAI):
    """Extended OpenAI provider with custom sentiment intensity metric."""
    
    def sentiment_intensity(
        self, 
        text: str,
        min_score_val: int = 0,
        max_score_val: int = 10,
        temperature: float = 0.0
    ) -> float:
        """
        Evaluate sentiment intensity on a scale.
        
        Args:
            text: Text to evaluate
            min_score_val: Minimum score value
            max_score_val: Maximum score value
            temperature: LLM sampling temperature
            
        Returns:
            float: Normalized sentiment intensity score (0.0-1.0)
        """
        system_prompt = """
        You are a sentiment intensity classifier. Evaluate the emotional intensity
        of the given text regardless of whether it is positive or negative.
        
        Respond only as a number from {min_score} to {max_score} where {min_score} 
        is neutral/flat and {max_score} is extremely intense emotion.
        """.format(min_score=min_score_val, max_score=max_score_val)
        
        user_prompt = f"TEXT: {text}\n\nSENTIMENT INTENSITY:"
        
        # Use inherited generate_score method
        return self.generate_score(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            min_score_val=min_score_val,
            max_score_val=max_score_val,
            temperature=temperature
        )

# Usage
provider = CustomOpenAI(model_engine="gpt-4o")
score = provider.sentiment_intensity("I absolutely love this product!")

# Use with Feedback
f_sentiment_intensity = Feedback(
    provider.sentiment_intensity,
    name="Sentiment Intensity"
).on(Select.RecordOutput)
```

### Method Signature Requirements

Custom provider methods must follow these conventions:

| Requirement | Details |
|-------------|---------|
| **Return type** | `float` (0.0-1.0) or `Tuple[float, Dict]` (score + metadata) |
| **Parameter types** | Type-hinted parameters (str, int, float, etc.) |
| **Docstring** | Document parameters and return value |
| **Inheritance** | Can call parent class methods like `generate_score()`, `_create_chat_completion()` |

### Architecture

```mermaid
graph TB
    CustomProvider["CustomOpenAI(OpenAI)"]
    CustomMethod["sentiment_intensity(text: str)"]
    InheritedMethod["generate_score()<br/>(from LLMProvider)"]
    CreateCompletion["_create_chat_completion()<br/>(from OpenAI)"]
    OpenAIEndpoint["OpenAIEndpoint"]
    CostTracking["EndpointCallback<br/>(cost tracking)"]
    
    CustomProvider --> CustomMethod
    CustomMethod --> InheritedMethod
    InheritedMethod --> CreateCompletion
    CreateCompletion --> OpenAIEndpoint
    OpenAIEndpoint --> CostTracking
    
    CustomProvider -.inherits.-> OpenAI
    OpenAI -.inherits.-> LLMProvider
    LLMProvider -.inherits.-> Provider
```

**Key Benefits:**
- Reuse provider infrastructure (API clients, rate limiting, cost tracking)
- Leverage helper methods like `generate_score()` and `generate_score_and_reasons()`
- Automatic endpoint management and pacing via inherited `Endpoint` class

**Sources:**
- [src/feedback/trulens/feedback/llm_provider.py:52-268]()
- [src/providers/openai/trulens/providers/openai/provider.py:1-500]()
- [src/core/trulens/core/feedback/provider.py:1-100]()

---

## Pattern 3: Pure Python Function

### Overview

Pattern 3 implements evaluation functions using pure Python logic without LLM providers. This is ideal for:
- Simple rule-based metrics (length, regex patterns, keyword matching)
- Fast execution without API calls
- Deterministic evaluation
- Custom business logic

### Implementation Approaches

#### Approach A: Standalone Function

```python
def custom_length_score(text: str) -> float:
    """
    Score based on text length. Shorter text scores higher.
    
    Args:
        text: Text to evaluate
        
    Returns:
        float: Score between 0.0 and 1.0
    """
    length = len(text)
    # Inverse scoring: shorter is better, cap at 500 chars
    return 1.0 / (1.0 + (length / 500.0))

# Usage with Feedback
f_length = Feedback(
    custom_length_score,
    name="Length Score"
).on(Select.RecordOutput)
```

#### Approach B: Provider Class with Custom Logic

```python
from trulens.core import Provider

class StandAlone(Provider):
    """Standalone provider for custom Python-based metrics."""
    
    def custom_metric(self, my_text_field: str) -> float:
        """
        A dummy function of text inputs to float outputs.
        
        Parameters:
            my_text_field: Text to evaluate
            
        Returns:
            float: Square length of the text
        """
        return 1.0 / (1.0 + len(my_text_field) * len(my_text_field))
    
    def keyword_match_score(self, text: str, keywords: list) -> float:
        """
        Score based on presence of required keywords.
        
        Parameters:
            text: Text to evaluate
            keywords: List of required keywords
            
        Returns:
            float: Fraction of keywords found
        """
        text_lower = text.lower()
        matches = sum(1 for kw in keywords if kw.lower() in text_lower)
        return matches / len(keywords) if keywords else 0.0

# Usage
standalone = StandAlone()
f_custom = Feedback(
    standalone.custom_metric,
    name="Custom Metric"
).on(Select.RecordOutput)

f_keywords = Feedback(
    standalone.keyword_match_score,
    name="Keyword Match"
).on(Select.RecordOutput).on(keywords=["important", "term"])
```

### Function Requirements

| Requirement | Details |
|-------------|---------|
| **Return type** | `float` (must be between 0.0 and 1.0) |
| **Parameters** | Typed parameters that match Selector outputs |
| **No LLM calls** | Pure computation without external API calls |
| **Thread-safe** | Should be stateless or use thread-safe state |

### Architecture

```mermaid
graph TB
    UserFunction["custom_length_score(text: str)"]
    FeedbackWrapper["Feedback instance"]
    Selector["Selector extracts 'text'"]
    Execute["Direct function call<br/>(no provider/endpoint)"]
    Result["Returns float score"]
    
    UserFunction --> FeedbackWrapper
    FeedbackWrapper --> Selector
    Selector --> Execute
    Execute --> UserFunction
    UserFunction --> Result
    
    Note1["No LLMProvider<br/>No Endpoint<br/>No API calls"]
    Execute -.-> Note1
```

**Advantages:**
- Fast execution (no network calls)
- No cost (no LLM API usage)
- Deterministic results
- Easy to test and debug

**Disadvantages:**
- Limited to rule-based logic
- Cannot leverage LLM reasoning
- Manual implementation of evaluation criteria

**Sources:**
- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb:430-498]()
- [src/core/trulens/core/feedback/provider.py:1-100]()

---

## Pattern 4: Custom Provider Class

### Overview

Pattern 4 implements a new provider class by extending the `Provider` base class. This pattern is necessary when:
- Integrating a new LLM provider not supported out-of-the-box
- Implementing a specialized evaluation backend (e.g., custom model server)
- Creating a family of related custom metrics with shared infrastructure

### Implementation Steps

1. **Subclass Provider** base class
2. **Implement `_create_chat_completion()`** for LLM calls
3. **Add endpoint management** (optional but recommended)
4. **Implement evaluation methods** using standard patterns

### Example: Custom Claude Provider

```python
from typing import Optional, Sequence, Dict, Type
from pydantic import BaseModel
from trulens.core import Provider
from trulens.core.feedback.endpoint import Endpoint

class ClaudeEndpoint(Endpoint):
    """Endpoint for Claude API."""
    
    def __init__(self, api_key: str, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        # Initialize Claude client
        import anthropic
        self.client = anthropic.Anthropic(api_key=api_key)

class ClaudeProvider(Provider):
    """Custom provider for Claude models."""
    
    model_name: str = "claude-3-opus-20240229"
    endpoint: ClaudeEndpoint
    
    def __init__(self, model_name: str = "claude-3-opus-20240229", **kwargs):
        # Initialize endpoint
        endpoint = ClaudeEndpoint(
            api_key=kwargs.pop("api_key", None),
            name="Claude"
        )
        super().__init__(endpoint=endpoint, **kwargs)
        self.model_name = model_name
    
    def _create_chat_completion(
        self,
        prompt: Optional[str] = None,
        messages: Optional[Sequence[Dict]] = None,
        response_format: Optional[Type[BaseModel]] = None,
        **kwargs
    ) -> str:
        """
        Create a chat completion using Claude API.
        
        Args:
            prompt: Optional text prompt
            messages: Optional sequence of message dictionaries
            response_format: Optional response format schema
            **kwargs: Additional keyword arguments
            
        Returns:
            str: The completion model response
        """
        # Convert messages format if needed
        claude_messages = []
        system_content = ""
        
        if messages:
            for msg in messages:
                if msg["role"] == "system":
                    system_content = msg["content"]
                else:
                    claude_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
        elif prompt:
            claude_messages.append({
                "role": "user",
                "content": prompt
            })
        
        # Make API call
        response = self.endpoint.client.messages.create(
            model=self.model_name,
            max_tokens=kwargs.get("max_tokens", 1024),
            system=system_content,
            messages=claude_messages
        )
        
        return response.content[0].text
    
    def custom_relevance(
        self,
        query: str,
        response: str,
        min_score_val: int = 0,
        max_score_val: int = 3,
        temperature: float = 0.0
    ) -> float:
        """
        Evaluate relevance using Claude.
        
        Args:
            query: User query
            response: System response
            min_score_val: Minimum score
            max_score_val: Maximum score
            temperature: LLM temperature
            
        Returns:
            float: Normalized relevance score
        """
        system_prompt = f"""
        Evaluate how relevant the response is to the query.
        Respond only as a number from {min_score_val} to {max_score_val}.
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Query: {query}\n\nResponse: {response}"}
        ]
        
        response_text = self._create_chat_completion(messages=messages)
        
        # Parse score from response
        import re
        match = re.search(r'\d+', response_text)
        if match:
            score = float(match.group())
            return (score - min_score_val) / (max_score_val - min_score_val)
        return 0.0

# Usage
claude_provider = ClaudeProvider(api_key="sk-ant-...")
score = claude_provider.custom_relevance(
    query="What is machine learning?",
    response="Machine learning is a subset of artificial intelligence..."
)

# Use with Feedback
f_relevance = Feedback(
    claude_provider.custom_relevance,
    name="Claude Relevance"
).on_input_output()
```

### Provider Class Requirements

| Component | Required | Purpose |
|-----------|----------|---------|
| `_create_chat_completion()` | Yes | Core method for LLM API calls |
| `Endpoint` subclass | Recommended | Manages API clients, rate limiting, cost tracking |
| Evaluation methods | Yes | Implement metrics (e.g., `custom_relevance()`) |
| `model_config` | Optional | Pydantic configuration for model |

### Architecture

```mermaid
graph TB
    ClaudeProvider["ClaudeProvider(Provider)"]
    CreateCompletion["_create_chat_completion()"]
    ClaudeEndpoint["ClaudeEndpoint(Endpoint)"]
    CustomMethods["custom_relevance()<br/>custom_groundedness()<br/>..."]
    AnthropicClient["anthropic.Anthropic client"]
    
    ClaudeProvider --> CreateCompletion
    ClaudeProvider --> CustomMethods
    ClaudeProvider --> ClaudeEndpoint
    CreateCompletion --> ClaudeEndpoint
    ClaudeEndpoint --> AnthropicClient
    
    BaseProvider["Provider base class"]
    BaseEndpoint["Endpoint base class"]
    
    ClaudeProvider -.inherits.-> BaseProvider
    ClaudeEndpoint -.inherits.-> BaseEndpoint
    
    RateLimit["Pace/rate limiting"]
    CostTrack["Cost tracking"]
    ClaudeEndpoint --> RateLimit
    ClaudeEndpoint --> CostTrack
```

**Key Responsibilities:**

1. **API Integration**: `_create_chat_completion()` handles provider-specific API calls
2. **Endpoint Management**: `Endpoint` subclass manages client initialization, pacing, cost tracking
3. **Evaluation Methods**: Custom methods implement domain-specific metrics
4. **Serialization**: Pydantic model for database storage

**Comparison to Pattern 2:**

| Aspect | Pattern 2 (Custom Method) | Pattern 4 (Custom Provider) |
|--------|---------------------------|----------------------------|
| Base class | Existing provider (OpenAI, etc.) | Provider base class |
| API client | Reuse existing | Implement new |
| Use case | Add method to supported provider | Integrate unsupported provider |
| Effort | Low (single method) | Medium (full provider class) |

**Sources:**
- [src/core/trulens/core/feedback/provider.py:1-100]()
- [src/feedback/trulens/feedback/llm_provider.py:52-165]()
- [src/providers/openai/trulens/providers/openai/provider.py:1-500]()
- [src/core/trulens/core/feedback/endpoint.py:1-300]()

---

## Code Entity Reference

### Key Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `Feedback` | [src/core/trulens/core/feedback/feedback.py:135]() | User-facing feedback container |
| `LLMProvider` | [src/feedback/trulens/feedback/llm_provider.py:52]() | Base provider with customization support |
| `CriteriaOutputSpaceMixin` | [src/feedback/trulens/feedback/v2/feedback.py:289]() | Prompt generation logic |
| `generate_system_prompt()` | [src/feedback/trulens/feedback/v2/feedback.py:305]() | Assembles customized prompts |
| `GroundednessConfigs` | [src/core/trulens/core/feedback/feedback.py:130]() | Groundedness-specific config |
| `FewShotExamples` | [src/feedback/trulens/feedback/v2/feedback.py:194]() | Few-shot example formatting |
| `OutputSpace` | [src/feedback/trulens/feedback/v2/feedback.py:178]() | Valid output space enum |
| `handle_deprecated_kwarg()` | [src/core/trulens/core/utils/deprecation.py:118]() | Handles `custom_instructions` deprecation |

**Sources:**
- [src/core/trulens/core/feedback/feedback.py:1-1000]()
- [src/feedback/trulens/feedback/llm_provider.py:1-1000]()
- [src/feedback/trulens/feedback/v2/feedback.py:1-600]()

---

# Page: Evaluation Modes and Deferred Processing

# Evaluation Modes and Deferred Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb](docs/component_guides/evaluation/feedback_implementations/custom_feedback_functions.ipynb)
- [examples/experimental/custom_instructions_test.ipynb](examples/experimental/custom_instructions_test.ipynb)
- [src/core/trulens/core/app.py](src/core/trulens/core/app.py)
- [src/core/trulens/core/feedback/feedback.py](src/core/trulens/core/feedback/feedback.py)
- [src/core/trulens/core/otel/instrument.py](src/core/trulens/core/otel/instrument.py)
- [src/core/trulens/core/schema/feedback.py](src/core/trulens/core/schema/feedback.py)
- [src/core/trulens/core/utils/deprecation.py](src/core/trulens/core/utils/deprecation.py)
- [src/core/trulens/core/utils/evaluator.py](src/core/trulens/core/utils/evaluator.py)
- [src/core/trulens/experimental/otel_tracing/core/span.py](src/core/trulens/experimental/otel_tracing/core/span.py)
- [src/feedback/trulens/feedback/computer.py](src/feedback/trulens/feedback/computer.py)
- [src/feedback/trulens/feedback/llm_provider.py](src/feedback/trulens/feedback/llm_provider.py)
- [src/feedback/trulens/feedback/prompts.py](src/feedback/trulens/feedback/prompts.py)
- [src/feedback/trulens/feedback/v2/feedback.py](src/feedback/trulens/feedback/v2/feedback.py)
- [src/otel/semconv/trulens/otel/semconv/trace.py](src/otel/semconv/trulens/otel/semconv/trace.py)
- [tests/unit/static/golden/api.trulens.3.11.yaml](tests/unit/static/golden/api.trulens.3.11.yaml)
- [tests/unit/static/golden/api.trulens_eval.3.11.yaml](tests/unit/static/golden/api.trulens_eval.3.11.yaml)
- [tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv](tests/unit/static/golden/test_otel_feedback_computation__test_feedback_computation.csv)
- [tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv](tests/unit/static/golden/test_otel_tru_basic__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv](tests/unit/static/golden/test_otel_tru_chain__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv](tests/unit/static/golden/test_otel_tru_custom__test_smoke.csv)
- [tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv](tests/unit/static/golden/test_otel_tru_llama__test_smoke.csv)
- [tests/unit/test_feedback_criteria_and_additional_instructions.py](tests/unit/test_feedback_criteria_and_additional_instructions.py)
- [tests/unit/test_otel_evaluator.py](tests/unit/test_otel_evaluator.py)
- [tests/unit/test_otel_feedback_computation.py](tests/unit/test_otel_feedback_computation.py)
- [tests/unit/test_otel_wait_and_retrieve.py](tests/unit/test_otel_wait_and_retrieve.py)

</details>



This document explains the different modes for executing feedback functions in TruLens and how the deferred evaluation system processes pending feedback computations in the background. For information about defining feedback functions themselves, see [Feedback Function System](#2.1). For details on how the `Evaluator` integrates with background processing, see [Evaluator and Background Processing](#2.5).

## Overview

TruLens provides multiple strategies for when and how feedback functions are evaluated relative to your application's execution. The choice of evaluation mode affects performance, latency, and resource utilization. All modes are configured via the `feedback_mode` parameter when constructing an `App` instance.

```mermaid
graph TB
    AppExecution["App Execution<br/>(produces Record)"]
    
    subgraph "Evaluation Modes"
        NONE["FeedbackMode.NONE<br/>No evaluation"]
        WITH_APP["FeedbackMode.WITH_APP<br/>Synchronous, blocking"]
        WITH_APP_THREAD["FeedbackMode.WITH_APP_THREAD<br/>Async in same process"]
        DEFERRED["FeedbackMode.DEFERRED<br/>Background evaluator"]
    end
    
    AppExecution --> NONE
    AppExecution --> WITH_APP
    AppExecution --> WITH_APP_THREAD
    AppExecution --> DEFERRED
    
    WITH_APP --> SyncFeedback["Feedback runs before<br/>app returns Record"]
    WITH_APP_THREAD --> AsyncFeedback["Feedback runs after<br/>Record produced"]
    DEFERRED --> Evaluator["Evaluator thread polls<br/>for pending feedback"]
    
    AsyncFeedback --> RecordQueue["records_with_pending_feedback_results"]
    RecordQueue --> MgmtThread["_manage_pending_feedback_results<br/>thread"]
    
    Evaluator --> PollDB["Query database for<br/>unprocessed events"]
    PollDB --> ComputeFeedback["compute_feedback_by_span_group()"]
```

**Sources:** [src/core/trulens/core/schema/feedback.py:34-60](), [src/core/trulens/core/app.py:388-396]()

## FeedbackMode Enum

The `FeedbackMode` enum defines four evaluation strategies. This enum extends `str` to allow string comparisons for backward compatibility.

| Mode | Value | Description | Use Case |
|------|-------|-------------|----------|
| `NONE` | `"none"` | No evaluation occurs | Development/testing without feedback overhead |
| `WITH_APP` | `"with_app"` | Synchronous, blocking evaluation | When feedback must complete before returning |
| `WITH_APP_THREAD` | `"with_app_thread"` | Asynchronous in same process | Production with minimal latency impact |
| `DEFERRED` | `"deferred"` | Background evaluator process | Batch processing, separate compute resources |

```mermaid
classDiagram
    class FeedbackMode {
        <<enumeration>>
        +NONE: str = "none"
        +WITH_APP: str = "with_app"
        +WITH_APP_THREAD: str = "with_app_thread"
        +DEFERRED: str = "deferred"
    }
    
    class App {
        +feedback_mode: FeedbackMode
        +feedbacks: List[Feedback]
        +start_evaluator()
        +stop_evaluator()
        +wait_for_feedback_results()
    }
    
    class Feedback {
        +run() float
        +evaluate_deferred()
    }
    
    App --> FeedbackMode
    App --> Feedback
```

**Sources:** [src/core/trulens/core/schema/feedback.py:34-60](), [src/core/trulens/core/app.py:388-396]()

## WITH_APP Mode: Synchronous Evaluation

In `WITH_APP` mode, feedback functions execute synchronously within the same call stack as the application invocation. The `Record` is not returned until all feedback computations complete.

```mermaid
sequenceDiagram
    participant User
    participant App as "TruApp.with_record()"
    participant AppLogic as "app.main_method()"
    participant Feedback as "Feedback.run()"
    participant DB
    
    User->>App: Start recording context
    App->>AppLogic: Execute app logic
    AppLogic-->>App: Return result
    App->>DB: Store Record
    
    rect rgb(240, 240, 240)
        note right of App: Blocking feedback execution
        loop For each Feedback
            App->>Feedback: Execute feedback
            Feedback-->>App: Score + metadata
            App->>DB: Store FeedbackResult
        end
    end
    
    App-->>User: Return Record with all feedback
```

This mode ensures feedback results are immediately available but increases total response time. The implementation directly calls `Feedback.run()` for each feedback function attached to the app.

**Sources:** [src/core/trulens/core/app.py:751-862](), [src/core/trulens/core/feedback/feedback.py:420-450]()

## WITH_APP_THREAD Mode: Asynchronous In-Process Evaluation

`WITH_APP_THREAD` is the default mode for OpenTelemetry-based tracing. Feedback functions execute asynchronously after the `Record` is produced, using threads in the same process.

```mermaid
graph TB
    subgraph "Main Thread"
        AppExec["App Execution"]
        RecordProd["Record Produced"]
        AddToQueue["Add to records_with_pending_feedback_results"]
    end
    
    subgraph "Management Thread"
        PollQueue["Pop from BlockingSet"]
        WaitFeedback["Record.wait_for_feedback_results()"]
    end
    
    subgraph "Evaluator Thread (OTEL mode)"
        StartEval["Evaluator.start()"]
        PollEvents["Poll DB for new events"]
        ComputeGroup["compute_feedback_by_span_group()"]
    end
    
    AppExec --> RecordProd
    RecordProd --> AddToQueue
    
    AddToQueue -.->|Non-blocking| PollQueue
    PollQueue --> WaitFeedback
    
    StartEval --> PollEvents
    PollEvents --> ComputeGroup
    ComputeGroup -.->|Updates DB| WaitFeedback
```

### Thread Management

Two background threads coordinate feedback execution:

1. **Management Thread** ([App._manage_pending_feedback_results:706-727]()): Consumes `records_with_pending_feedback_results` BlockingSet and waits for each record's feedback to complete.

2. **Evaluator Thread** (OTEL mode only, [Evaluator.start:141-189]()): Polls the database for new events, groups them by record, and computes feedback using `compute_feedback_by_span_group()`.

For non-OTEL mode, feedback functions are executed immediately in separate threads after record creation. For OTEL mode, the `Evaluator` thread is required and is started automatically if `start_evaluator=True` (default).

**Sources:** [src/core/trulens/core/app.py:685-727](), [src/core/trulens/core/utils/evaluator.py:31-189]()

## DEFERRED Mode: Separate Evaluator Process

`DEFERRED` mode delegates all feedback evaluation to a separate process or service. Records are stored with pending feedback statuses that are later filled in by the evaluator.

```mermaid
graph TB
    subgraph "Application Process"
        App["App Execution"]
        Record["Record Created"]
        FeedbackDef["FeedbackDefinition stored"]
    end
    
    subgraph "Database"
        RecordTable[("Records Table")]
        FeedbackTable[("Feedback Table<br/>status=NONE")]
        EventTable[("Events Table<br/>(OTEL spans)")]
    end
    
    subgraph "Evaluator Process"
        StartEval["TruSession.start_evaluator()"]
        EvalThread["Evaluator thread loop"]
        QueryEvents["get_events(start_time)"]
        MapRecords["_map_record_id_to_record_roots()"]
        ComputeFB["compute_feedback_by_span_group()"]
        UpdateStatus["Update status to DONE"]
    end
    
    App --> Record
    Record --> RecordTable
    Record --> FeedbackDef
    FeedbackDef --> FeedbackTable
    Record --> EventTable
    
    StartEval --> EvalThread
    EvalThread -->|Poll| QueryEvents
    QueryEvents --> EventTable
    QueryEvents --> MapRecords
    MapRecords --> ComputeFB
    ComputeFB --> UpdateStatus
    UpdateStatus --> FeedbackTable
```

### Evaluator Lifecycle

The `Evaluator` class ([src/core/trulens/core/utils/evaluator.py:31]()) manages the background evaluation loop:

| Method | Purpose | Details |
|--------|---------|---------|
| `__init__(app)` | Initialize evaluator | Stores weak reference to app, initializes state |
| `start()` | Start background thread | Creates daemon thread running `_evaluator_loop()` |
| `stop()` | Graceful shutdown | Sets stop event, waits for thread completion |
| `compute_feedbacks()` | Process one batch | Called by loop or manually for immediate processing |

The evaluator maintains `_processed_time` to track the last processed event timestamp, avoiding redundant processing. A `_PROCESSED_TIME_DELTA` of 1 hour is subtracted to account for ingestion delays.

**Sources:** [src/core/trulens/core/utils/evaluator.py:31-189](), [src/core/trulens/core/app.py:1003-1046]()

## Feedback Computation by Span Group

Regardless of mode, OTEL-based feedback computation uses `compute_feedback_by_span_group()` to extract feedback function inputs from spans and execute evaluations.

```mermaid
graph TB
    Events["Events DataFrame<br/>(OTEL spans)"]
    
    subgraph "Grouping Phase"
        GroupKwargs["_group_kwargs_by_selectors()"]
        KwargGroups["List[Tuple[str]]<br/>kwargs by same selector"]
    end
    
    subgraph "Collection Phase"
        CollectInputs["_collect_inputs_from_events()"]
        UnflatInputs["Dict[(record_id, span_group),<br/>Dict[kwarg_group, List[inputs]]]"]
    end
    
    subgraph "Validation Phase"
        ValidateInputs["_validate_unflattened_inputs()"]
        FlattenInputs["_flatten_inputs()"]
        RemoveDups["_remove_already_computed_feedbacks()"]
    end
    
    subgraph "Execution Phase"
        RunFeedback["_run_feedback_on_inputs()"]
        CallFeedback["_call_feedback_function_with_record_root_info()"]
        ExportSpan["Export feedback span to DB"]
    end
    
    Events --> GroupKwargs
    GroupKwargs --> KwargGroups
    KwargGroups --> CollectInputs
    CollectInputs --> UnflatInputs
    UnflatInputs --> ValidateInputs
    ValidateInputs --> FlattenInputs
    FlattenInputs --> RemoveDups
    RemoveDups --> RunFeedback
    RunFeedback --> CallFeedback
    CallFeedback --> ExportSpan
```

### Span Group Processing

The algorithm groups function arguments by their selectors to handle multiple evaluation scenarios:

1. **Single span, multiple attributes**: Extract multiple values from one span (e.g., `a1`, `b1` from same function call).

2. **Span groups**: Match arguments across different spans using `SpanAttributes.SPAN_GROUPS` (e.g., retrieval query and retrieved contexts with same group ID).

3. **Trace-level selectors**: Aggregate data across entire trace tree using `Trace` objects.

The key functions:

- `_group_kwargs_by_selectors()` ([computer.py:183-206]()): Groups kwargs whose selectors describe the same spans.
- `_collect_inputs_from_events()` ([computer.py:209-266]()): DFS traversal to extract values matching selectors.
- `_flatten_inputs()` ([computer.py:404-431]()): Converts grouped inputs to flat list of function call arguments.
- `_run_feedback_on_inputs()` ([computer.py:489-524]()): Executes feedback function with each input set.

**Sources:** [src/feedback/trulens/feedback/computer.py:130-524]()

## Configuration and Usage

### Setting Feedback Mode on App Creation

```python
from trulens.core import Feedback, FeedbackMode
from trulens.apps.langchain import TruChain

# Immediate blocking evaluation
tru_chain_sync = TruChain(
    chain,
    app_name="my_app",
    feedback_mode=FeedbackMode.WITH_APP,
    feedbacks=[feedback1, feedback2]
)

# Asynchronous in-process (default for OTEL)
tru_chain_async = TruChain(
    chain,
    app_name="my_app",
    feedback_mode=FeedbackMode.WITH_APP_THREAD,
    feedbacks=[feedback1, feedback2]
)

# Deferred evaluation
tru_chain_deferred = TruChain(
    chain,
    app_name="my_app", 
    feedback_mode=FeedbackMode.DEFERRED,
    feedbacks=[feedback1, feedback2]
)
```

### Managing the Evaluator

For `WITH_APP_THREAD` mode with OTEL tracing, the evaluator starts automatically. For `DEFERRED` mode, start it explicitly:

```python
# Automatic start (WITH_APP_THREAD + OTEL)
app = TruApp(
    custom_app,
    app_name="my_app",
    feedback_mode=FeedbackMode.WITH_APP_THREAD,
    start_evaluator=True  # Default
)

# Manual start (DEFERRED mode)
from trulens.core.session import TruSession

app = TruApp(
    custom_app,
    feedback_mode=FeedbackMode.DEFERRED,
    feedbacks=[feedback1, feedback2]
)

# Start evaluator in separate process or thread
session = TruSession()
session.start_evaluator(app=app)

# Later, stop evaluator
app.stop_evaluator()
```

**Sources:** [src/core/trulens/core/app.py:494-615](), [src/core/trulens/core/app.py:1003-1046]()

## OTEL-Specific Constraints

When OpenTelemetry tracing is enabled ([is_otel_tracing_enabled()]() returns `True`), TruLens enforces `WITH_APP_THREAD` as the only valid feedback mode:

```python
if (
    is_otel_tracing_enabled()
    and self.feedback_mode != FeedbackMode.WITH_APP_THREAD
):
    raise ValueError(
        "Cannot use `feedback_mode` other than `WITH_APP_THREAD` with OTel tracing!"
    )
```

This constraint exists because OTEL mode relies on the `Evaluator` to process spans exported to the event table. The `WITH_APP` and `DEFERRED` modes are incompatible with the span-based architecture.

The evaluator's `compute_feedbacks()` method checks for feedback definitions with serializable implementations. Non-serializable feedback functions cannot be used in OTEL deferred mode:

```python
if "implementation" not in kwargs:
    try:
        kwargs["implementation"] = (
            pyschema_utils.FunctionOrMethod.of_callable(
                imp, loadable=True
            )
        )
    except Exception as e:
        logger.warning(
            "Feedback implementation %s cannot be serialized: %s "
            "This may be ok unless you are using the deferred feedback mode.",
            imp, e
        )
```

**Sources:** [src/core/trulens/core/app.py:556-563](), [src/core/trulens/core/feedback/feedback.py:231-254]()

## Waiting for Feedback Results

Both `WITH_APP` and `WITH_APP_THREAD` modes provide methods to block until feedback computation completes:

```mermaid
sequenceDiagram
    participant User
    participant App
    participant RecordSet as "records_with_pending_feedback_results"
    participant Record
    participant FeedbackFutures as "feedback_and_future_results"
    
    User->>App: wait_for_feedback_results()
    
    loop Until RecordSet empty
        App->>RecordSet: pop() with timeout
        RecordSet-->>App: Record instance
        App->>Record: wait_for_feedback_results()
        
        loop For each feedback
            Record->>FeedbackFutures: Get Future
            Record->>FeedbackFutures: future.result(timeout)
            FeedbackFutures-->>Record: FeedbackResult or timeout
        end
        
        Record-->>App: Record (with completed feedback)
    end
    
    App-->>User: Iterable[Record]
```

The `wait_for_feedback_results()` method on `App` ([app.py:728-756]()) iterates through pending records and waits for each. Individual records track their feedback futures in `feedback_and_future_results` ([Record.wait_for_feedback_results:record.py:424-476]()).

For OTEL mode, use `retrieve_feedback_results()` instead, which queries the database for completed feedback rather than waiting on futures:

```python
# Non-OTEL mode
results = app.wait_for_feedback_results(feedback_timeout=30.0)

# OTEL mode
results = app.retrieve_feedback_results(
    record_id="specific-record-id",
    timeout=30.0
)
```

**Sources:** [src/core/trulens/core/app.py:728-800](), [src/core/trulens/core/schema/record.py:424-476]()

## Performance Considerations

| Mode | Latency Impact | Resource Usage | Concurrency | Best For |
|------|---------------|----------------|-------------|----------|
| `NONE` | None | Minimal | N/A | Development without feedback |
| `WITH_APP` | High (blocking) | In-line with app | Sequential | Critical feedback required immediately |
| `WITH_APP_THREAD` | Low (async) | Same process, extra threads | Parallel per record | Production with real-time monitoring |
| `DEFERRED` | None (decoupled) | Separate process/service | Batch processing | High-volume, cost-sensitive deployments |

The evaluator's polling interval and batch size affect latency/throughput tradeoffs. The default `_PROCESSED_TIME_DELTA` of 1 hour ensures late-arriving events are captured but increases re-scanning overhead.

**Sources:** [src/core/trulens/core/utils/evaluator.py:20-29](), [src/core/trulens/core/app.py:605-611]()

---

# Page: Virtual Runs and Log Ingestion

# Virtual Runs and Log Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/pupr_e2e_cuj.ipynb](examples/experimental/pupr_e2e_cuj.ipynb)
- [examples/experimental/snowflake_virtual_run.ipynb](examples/experimental/snowflake_virtual_run.ipynb)
- [examples/experimental/test_data/ms_marco_hard_neg_balanced.csv](examples/experimental/test_data/ms_marco_hard_neg_balanced.csv)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/enums.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/external_agent.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py)
- [src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py](src/connectors/snowflake/trulens/connectors/snowflake/dao/sql_utils.py)
- [src/core/trulens/core/enums.py](src/core/trulens/core/enums.py)
- [src/core/trulens/core/run.py](src/core/trulens/core/run.py)
- [tests/e2e/test_snowflake_agents_and_runs.py](tests/e2e/test_snowflake_agents_and_runs.py)
- [tests/unit/test_records_ai_obs_run.py](tests/unit/test_records_ai_obs_run.py)
- [tests/unit/test_snowflake_external_agent_dao.py](tests/unit/test_snowflake_external_agent_dao.py)
- [tests/unit/test_snowflake_run_dao.py](tests/unit/test_snowflake_run_dao.py)
- [tests/unit/test_snowflake_run_status.py](tests/unit/test_snowflake_run_status.py)
- [tests/unit/test_snowflake_sql_utils.py](tests/unit/test_snowflake_sql_utils.py)
- [tests/unit/test_virtual_run.py](tests/unit/test_virtual_run.py)

</details>



## Purpose and Scope

This document describes the Virtual Runs feature in TruLens, which enables creating OpenTelemetry (OTEL) spans from pre-existing data without executing the application. This capability allows users to evaluate historical data, logs, or datasets that were generated outside of TruLens instrumentation.

Virtual Runs are controlled by the `Mode.LOG_INGESTION` operation mode, as opposed to `Mode.APP_INVOCATION` which instruments live application execution. For information about live application instrumentation, see [Application Instrumentation and OTEL Integration](#2.2). For details on run lifecycle management, see [Run Management System](#2.4).

Sources: [src/core/trulens/core/run.py](), [src/core/trulens/core/enums.py](), [examples/experimental/snowflake_virtual_run.ipynb]()

## Mode Enumeration

TruLens supports two operational modes defined in the `Mode` enum:

| Mode | Value | Purpose |
|------|-------|---------|
| `LOG_INGESTION` | `"LOG_INGESTION"` | Create spans from existing data without app invocation |
| `APP_INVOCATION` | `"APP_INVOCATION"` | Instrument and execute the application to capture spans |

The mode is specified in `RunConfig.mode` and determines the behavior of `Run.start()`.

```mermaid
graph TB
    RunConfig["RunConfig<br/>(mode field)"]
    ModeEnum["Mode Enum"]
    LogIngestion["Mode.LOG_INGESTION"]
    AppInvocation["Mode.APP_INVOCATION"]
    
    RunConfig --> ModeEnum
    ModeEnum --> LogIngestion
    ModeEnum --> AppInvocation
    
    LogIngestion --> VirtualSpans["_create_virtual_spans()"]
    AppInvocation --> InstrumentedInvoke["instrumented_invoke_main_method()"]
    
    VirtualSpans --> NoExecution["No app execution"]
    InstrumentedInvoke --> LiveExecution["Live app execution"]
```

**Mode Selection Logic in Run.start()**

Sources: [src/core/trulens/core/enums.py:4-11](), [src/core/trulens/core/run.py:617-624]()

## RunConfig and Dataset Specification

### RunConfig Structure

The `RunConfig` class defines run configuration parameters:

| Field | Type | Description |
|-------|------|-------------|
| `run_name` | `str` | Unique identifier for the run |
| `dataset_name` | `str` | Name of source table or dataframe |
| `source_type` | `str` | `"DATAFRAME"` or `"TABLE"` |
| `dataset_spec` | `Dict[str, str]` | Maps span attribute paths to column names |
| `mode` | `Mode` | `LOG_INGESTION` or `APP_INVOCATION` (default) |
| `description` | `Optional[str]` | Human-readable description |
| `label` | `Optional[str]` | Grouping label |
| `llm_judge_name` | `Optional[str]` | LLM judge for evaluation |

Sources: [src/core/trulens/core/run.py:153-189]()

### Dataset Specification Mapping

The `dataset_spec` dictionary maps OTEL span attribute paths to column names in the source data. This enables dynamic span creation based on the schema defined by the user.

**Reserved Span Attribute Paths**

The system validates `dataset_spec` keys against constants from `SpanAttributes`. Reserved fields include:

- `input_id` - Unique identifier for each record
- `record_root.input` - Root span input data
- `record_root.output` - Root span output data
- `record_root.ground_truth_output` - Expected output for evaluation
- `retrieval.retrieved_contexts` - Retrieved context documents
- `retrieval.query_text` - Query text for retrieval
- `generation.output` - Generated text output
- Additional attributes defined in `SpanAttributes` classes

```mermaid
graph LR
    DatasetSpec["dataset_spec Dict"]
    
    InputID["'input_id' -> 'QUERY_ID'"]
    RootInput["'record_root.input' -> 'QUERY_STRING'"]
    RootOutput["'record_root.output' -> 'OUTPUT_STRING'"]
    GroundTruth["'record_root.ground_truth_output' -> 'EXPECTED_RESPONSE'"]
    RetrievalContexts["'retrieval.retrieved_contexts' -> 'CONTEXTS'"]
    
    DatasetSpec --> InputID
    DatasetSpec --> RootInput
    DatasetSpec --> RootOutput
    DatasetSpec --> GroundTruth
    DatasetSpec --> RetrievalContexts
    
    InputID --> SpanAttr1["SpanAttributes.INPUT_ID"]
    RootInput --> SpanAttr2["SpanAttributes.RECORD_ROOT.INPUT"]
    RootOutput --> SpanAttr3["SpanAttributes.RECORD_ROOT.OUTPUT"]
    GroundTruth --> SpanAttr4["SpanAttributes.RECORD_ROOT.GROUND_TRUTH_OUTPUT"]
    RetrievalContexts --> SpanAttr5["SpanAttributes.RETRIEVAL.RETRIEVED_CONTEXTS"]
```

**Dataset Spec Mapping to OTEL Span Attributes**

Sources: [src/core/trulens/core/run.py:88-91](), [src/core/trulens/core/run.py:126-151](), [src/core/trulens/core/run.py:168-172]()

### Validation

The `validate_dataset_spec()` function normalizes and validates the specification:

1. Converts all keys to lowercase for case-insensitive matching
2. Validates keys against `DATASET_RESERVED_FIELDS` derived from `SpanAttributes`
3. Returns normalized specification

Sources: [src/core/trulens/core/run.py:126-151]()

## Virtual Span Creation Architecture

### Entry Point: Run.start()

When `Run.start()` is called, it checks `run_metadata.mode`:

- If `Mode.LOG_INGESTION`: Calls `_create_virtual_spans()`
- If `Mode.APP_INVOCATION`: Iterates through input data and calls `app.instrumented_invoke_main_method()`

```mermaid
sequenceDiagram
    participant User
    participant Run
    participant VirtualSpans["_create_virtual_spans()"]
    participant OtelContext["OtelRecordingContext"]
    participant SpanCreation["_create_nested_spans_from_dataset_spec()"]
    
    User->>Run: start(input_df)
    Run->>Run: Check run_metadata.mode
    
    alt Mode.LOG_INGESTION
        Run->>VirtualSpans: _create_virtual_spans(input_df, dataset_spec, count)
        loop For each row in input_df
            VirtualSpans->>VirtualSpans: Extract input_id
            VirtualSpans->>OtelContext: Create OtelRecordingContext
            OtelContext->>SpanCreation: _create_nested_spans_from_dataset_spec()
            SpanCreation->>SpanCreation: _group_dataset_spec_by_span_type()
            SpanCreation->>SpanCreation: Create RECORD_ROOT span
            SpanCreation->>SpanCreation: Create child spans (RETRIEVAL, GENERATION, etc)
            SpanCreation->>SpanCreation: _set_span_attributes_from_data()
        end
    else Mode.APP_INVOCATION
        Run->>Run: instrumented_invoke_main_method()
    end
    
    Run->>Run: force_flush()
    Run->>Run: start_ingestion_query()
```

**Virtual Span Creation Sequence**

Sources: [src/core/trulens/core/run.py:569-710]()

### Core Methods

#### _create_virtual_spans()

Located at [src/core/trulens/core/run.py:712-775](), this method:

1. Iterates through each row in `input_df`
2. Extracts or generates `input_id` (required for span identification)
3. Extracts `ground_truth_output` if specified
4. Calls `_create_virtual_spans_with_nested_contexts()` for each row

**Input ID Resolution**:
- If `dataset_spec["input_id"]` exists: Use column value
- Else if `dataset_spec["input"]` or `dataset_spec["record_root.input"]` exists: Generate ID from value using `obj_id_of_obj()`
- Fallback: Use row index as `f"row_{i}"`

#### _create_virtual_spans_with_nested_contexts()

Located at [src/core/trulens/core/run.py:776-799](), this method:

1. Creates `OtelRecordingContext` with app metadata and run name
2. Within this context, calls `_create_nested_spans_from_dataset_spec()`
3. The recording context ensures proper OTEL baggage propagation

#### _create_nested_spans_from_dataset_spec()

Located at [src/core/trulens/core/run.py:801-869](), this method implements the core span creation logic:

1. **Group by Span Type**: Calls `_group_dataset_spec_by_span_type()` to organize attributes by span type
2. **Create Root Span**: Uses `create_function_call_context_manager()` to create RECORD_ROOT span
3. **Set Root Attributes**: Calls `_set_span_attributes_from_data()` for root span
4. **Create Child Spans**: For each additional span type, creates nested spans within the root context
5. **Set Child Attributes**: Sets attributes on each child span

```mermaid
graph TB
    GroupSpec["_group_dataset_spec_by_span_type()"]
    
    DatasetSpec["dataset_spec:<br/>record_root.input<br/>record_root.output<br/>retrieval.retrieved_contexts"]
    
    GroupedData["span_data Dict:<br/>{<br/>  'record_root': {...},<br/>  'retrieval': {...}<br/>}"]
    
    RootSpan["RECORD_ROOT Span"]
    RetrievalSpan["RETRIEVAL Span<br/>(child of root)"]
    
    DatasetSpec --> GroupSpec
    GroupSpec --> GroupedData
    GroupedData --> RootSpan
    RootSpan --> RetrievalSpan
    
    RootSpan --> SetRootAttrs["_set_span_attributes_from_data()<br/>(root attributes)"]
    RetrievalSpan --> SetRetrievalAttrs["_set_span_attributes_from_data()<br/>(retrieval attributes)"]
```

**Span Hierarchy Creation from Dataset Spec**

Sources: [src/core/trulens/core/run.py:801-869]()

### Span Attribute Setting

#### _group_dataset_spec_by_span_type()

Located at [src/core/trulens/core/run.py:987-1012](), this method parses the `dataset_spec` keys to group attributes by span type:

- Splits keys on `"."` to identify span type prefix
- Groups attributes under their respective span types
- Returns a dictionary: `{span_type: {attribute_name: column_value}}`

Example:
```
Input: {"record_root.input": "query_col", "retrieval.retrieved_contexts": "ctx_col"}
Output: {
  "record_root": {"input": <value_from_query_col>},
  "retrieval": {"retrieved_contexts": <value_from_ctx_col>}
}
```

#### _set_span_attributes_from_data()

Located at [src/core/trulens/core/run.py:870-923](), this method sets span attributes:

1. Gets the appropriate `SpanAttributes` class for the span type
2. For each attribute name/value pair:
   - Looks up the constant in the `SpanAttributes` class
   - Checks if attribute should be treated as array using `_should_process_as_array()`
   - Processes array attributes via `_process_array_attribute()`
   - Sets attribute on the span using `span.set_attribute()`

**Array Attribute Handling**:

Certain attributes like `RETRIEVED_CONTEXTS` must be stored as arrays. The system identifies these via:

- **By Constant**: `_should_process_as_array()` checks if constant is in predefined set
- **By Name**: `_should_process_as_array_by_name()` checks attribute name patterns

Array attributes defined at [src/core/trulens/core/run.py:924-945]():
- `SpanAttributes.RETRIEVAL.RETRIEVED_CONTEXTS`
- `SpanAttributes.GRAPH_NODE.NODES_EXECUTED`
- `SpanAttributes.RERANKER.INPUT_CONTEXT_TEXTS`
- `SpanAttributes.RERANKER.INPUT_CONTEXT_SCORES`
- `SpanAttributes.RERANKER.INPUT_RANKS`
- `SpanAttributes.RERANKER.OUTPUT_RANKS`
- `SpanAttributes.RERANKER.OUTPUT_CONTEXT_TEXTS`
- `SpanAttributes.RERANKER.OUTPUT_CONTEXT_SCORES`

Sources: [src/core/trulens/core/run.py:870-923](), [src/core/trulens/core/run.py:924-969]()

#### _process_array_attribute()

Located at [src/core/trulens/core/run.py:971-986](), this method converts various input formats to string arrays:

1. **JSON Array String**: Parses JSON arrays like `'["doc1", "doc2"]'`
2. **Comma-Separated String**: Splits on commas like `"Tokyo, Japan, Asia"`
3. **Already List**: Returns as-is if already a list
4. **Single Value**: Wraps in list
5. **Empty/None**: Returns empty list

Sources: [src/core/trulens/core/run.py:971-986]()

### Dynamic Span Type Resolution

#### _get_span_type_enum()

Located at [src/core/trulens/core/run.py:1014-1029](), converts span type strings to `SpanAttributes.SpanType` enum values:

```
"record_root" -> SpanAttributes.SpanType.RECORD_ROOT
"retrieval" -> SpanAttributes.SpanType.RETRIEVAL
"generation" -> SpanAttributes.SpanType.GENERATION
```

#### _get_span_attributes_class()

Located at [src/core/trulens/core/run.py:1031-1045](), maps span types to their attribute classes:

```
"record_root" -> SpanAttributes.RECORD_ROOT
"retrieval" -> SpanAttributes.RETRIEVAL
"generation" -> SpanAttributes.GENERATION
```

Sources: [src/core/trulens/core/run.py:1014-1045]()

## Integration with OTEL and Event Tables

### OTEL Recording Context

Virtual spans are created within an `OtelRecordingContext` which:

1. Sets up OTEL baggage with app metadata (`app_name`, `app_version`, `run_name`)
2. Provides the recording environment for span creation
3. Ensures proper parent-child relationships via OTEL context propagation

The context is created at [src/core/trulens/core/run.py:787-795]() with parameters:
- `tru_app`: The TruApp instance
- `app_name` / `app_version`: Application identifiers
- `run_name`: Run identifier
- `input_id`: Record identifier
- `input_records_count`: Total record count
- `ground_truth_output`: Expected output (if provided)

Sources: [src/core/trulens/core/run.py:776-799]()

### Span Export and Ingestion

After virtual span creation, the process continues identically to normal app invocation:

1. **Force Flush**: `tru_session.force_flush()` at [src/core/trulens/core/run.py:696]() exports spans to the configured exporter
2. **Start Ingestion**: `run_dao.start_ingestion_query()` at [src/core/trulens/core/run.py:703-709]() triggers server-side ingestion

For Snowflake deployments, this calls `SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN` stored procedure to orchestrate:
- Batch ingestion from staging
- Run metadata updates
- Event table population

```mermaid
graph TB
    VirtualSpans["Virtual Span Creation"]
    ForceFlush["tru_session.force_flush()"]
    SpanExporter["TruLensSnowflakeSpanExporter"]
    StartIngestion["run_dao.start_ingestion_query()"]
    
    VirtualSpans --> ForceFlush
    ForceFlush --> SpanExporter
    SpanExporter --> ProtobufSerialization["Protobuf Serialization"]
    ProtobufSerialization --> StagingArea["Snowflake Staging Area"]
    
    StartIngestion --> SystemProc["SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN"]
    SystemProc --> BatchIngestion["Batch Ingestion"]
    BatchIngestion --> EventTable["Account Event Table"]
    
    EventTable --> Evaluation["Metric Computation<br/>run.compute_metrics()"]
```

**Virtual Span Export and Ingestion Pipeline**

Sources: [src/core/trulens/core/run.py:696-710](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593]()

### Snowflake RunDao Integration

The `RunDao.start_ingestion_query()` method at [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593]() calls the server-side orchestration:

```sql
CALL SYSTEM$EXECUTE_AI_OBSERVABILITY_RUN(
    OBJECT_CONSTRUCT('object_name', ?, 'object_type', ?, 'object_version', ?),
    OBJECT_CONSTRUCT('run_name', ?),
    OBJECT_CONSTRUCT('type', 'STAGE_FILE', 'input_record_count', ?),
    ARRAY_CONSTRUCT(),
    ARRAY_CONSTRUCT('START_INGESTION')
);
```

This stored procedure:
- Sets up ingestion tasks
- Waits for telemetry pipeline latency (`EXPECTED_TELEMETRY_LATENCY_IN_MS` = 2 minutes)
- Updates run metadata with invocation status
- Handles batch processing for large datasets

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:541-593](), [src/core/trulens/core/run.py:93-96]()

## Usage Workflow

### Basic Virtual Run Example

```python
from trulens.apps.app import TruApp
from trulens.core.enums import Mode
from trulens.core.run import RunConfig
import pandas as pd

# 1. Create TruApp (no app object needed for virtual runs)
tru_app = TruApp(
    app=None,
    app_name="Virtual Evaluation App",
    app_version="V1",
    connector=snowflake_connector
)

# 2. Prepare data with required columns
data = pd.DataFrame({
    "QUERY": ["What is AI?", "Explain ML"],
    "OUTPUT": ["AI is...", "ML is..."],
    "CONTEXTS": ["doc1, doc2", "doc3, doc4"],
    "EXPECTED": ["AI definition", "ML definition"]
})

# 3. Create RunConfig with LOG_INGESTION mode
run_config = RunConfig(
    run_name="virtual_run_001",
    dataset_name="my_table",
    source_type="DATAFRAME",
    mode=Mode.LOG_INGESTION,
    dataset_spec={
        "record_root.input": "QUERY",
        "record_root.output": "OUTPUT",
        "retrieval.retrieved_contexts": "CONTEXTS",
        "record_root.ground_truth_output": "EXPECTED"
    }
)

# 4. Add run
run = tru_app.add_run(run_config=run_config)

# 5. Start virtual span creation
run.start(input_df=data)

# 6. Wait for ingestion to complete
while run.get_status() == "INVOCATION_IN_PROGRESS":
    time.sleep(2)

# 7. Compute metrics
run.compute_metrics(["correctness", "answer_relevance"])
```

Sources: [examples/experimental/snowflake_virtual_run.ipynb:90-155]()

### Using Snowflake Tables

For data stored in Snowflake tables, omit `input_df` in `run.start()`:

```python
run_config = RunConfig(
    run_name="table_virtual_run",
    dataset_name="DATABASE.SCHEMA.TABLE_NAME",
    source_type="TABLE",
    mode=Mode.LOG_INGESTION,
    dataset_spec={
        "record_root.input": "QUERY_COL",
        "record_root.output": "OUTPUT_COL"
    }
)

run = tru_app.add_run(run_config=run_config)
run.start()  # Fetches data from table automatically
```

When `input_df` is not provided, `Run.start()` executes:
```python
rows = self.run_dao.session.sql(f"SELECT * FROM {self.source_info.name}").collect()
input_df = pd.DataFrame([row.as_dict() for row in rows])
```

Sources: [src/core/trulens/core/run.py:599-607]()

## Comparison: APP_INVOCATION vs LOG_INGESTION

| Aspect | APP_INVOCATION | LOG_INGESTION |
|--------|----------------|---------------|
| **Mode** | `Mode.APP_INVOCATION` | `Mode.LOG_INGESTION` |
| **App Object** | Required | Optional (can be `None`) |
| **Main Method** | Required | Not used |
| **Execution** | Calls `app.instrumented_invoke_main_method()` | Calls `_create_virtual_spans()` |
| **Data Source** | Input dataframe or table | Pre-existing data in dataframe or table |
| **Span Creation** | Real-time during app execution | Synthetic from historical data |
| **Use Case** | Live evaluation, testing new prompts | Evaluating historical logs, comparing models |
| **Performance** | Slower (executes app logic) | Faster (no app execution) |
| **Span Attributes** | Captured automatically via instrumentation | Explicitly mapped via `dataset_spec` |

Sources: [src/core/trulens/core/run.py:617-694]()

### Code Path Divergence

```mermaid
graph TB
    Start["Run.start()"]
    CheckMode{"mode == LOG_INGESTION?"}
    
    Start --> CheckMode
    
    CheckMode -->|Yes| VirtualPath["Virtual Run Path"]
    CheckMode -->|No| AppPath["App Invocation Path"]
    
    VirtualPath --> CreateVirtual["_create_virtual_spans()<br/>[run.py:712-775]"]
    CreateVirtual --> VirtualContext["OtelRecordingContext<br/>[run.py:787-795]"]
    VirtualContext --> NestedSpans["_create_nested_spans_from_dataset_spec()<br/>[run.py:801-869]"]
    NestedSpans --> GroupSpec["_group_dataset_spec_by_span_type()<br/>[run.py:987-1012]"]
    
    AppPath --> IterateRows["Iterate input_df rows<br/>[run.py:626-689]"]
    IterateRows --> InvokeMethod["app.instrumented_invoke_main_method()<br/>[run.py:680-689]"]
    InvokeMethod --> RealSpans["Real OTEL spans from @instrument"]
    
    NestedSpans --> CommonPath["Common Export Path"]
    RealSpans --> CommonPath
    
    CommonPath --> Flush["force_flush()<br/>[run.py:696]"]
    Flush --> Ingest["start_ingestion_query()<br/>[run.py:703-709]"]
```

**Run.start() Execution Paths**

Sources: [src/core/trulens/core/run.py:569-710]()

## RunDao Persistence

The `RunDao` class manages run metadata persistence in Snowflake, supporting both virtual and regular runs.

### Creating Runs with Mode

The `RunDao.create_new_run()` method at [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:71-166]() accepts a `mode` parameter:

```python
def create_new_run(
    self,
    object_name: str,
    object_type: str,
    run_name: str,
    dataset_name: str,
    source_type: str,
    dataset_spec: dict,
    object_version: Optional[str] = None,
    description: Optional[str] = "",
    label: Optional[str] = "",
    llm_judge_name: Optional[str] = "",
    mode: Optional[Mode] = Mode.APP_INVOCATION  # Default mode
) -> pd.DataFrame
```

The mode is stored in the `run_metadata` JSON:

```python
run_metadata_dict["mode"] = mode.value if mode else Mode.APP_INVOCATION.value
```

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:71-166](), [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:126-128]()

### Run Metadata Structure

Virtual runs have identical metadata structure to regular runs:

```json
{
  "labels": ["label1"],
  "llm_judge_name": "llama3.1-70b",
  "mode": "LOG_INGESTION",
  "invocations": {
    "inv_1": {
      "id": "inv_1",
      "input_records_count": 100,
      "start_time_ms": 1234567890,
      "end_time_ms": 1234567900,
      "completion_status": {
        "status": "COMPLETED",
        "record_count": 100
      }
    }
  },
  "metrics": {
    "met_1": {
      "id": "met_1",
      "name": "answer_relevance",
      "completion_status": {
        "status": "COMPLETED",
        "record_count": 100
      },
      "computation_id": "comp_1"
    }
  }
}
```

The only difference is the `mode` field value.

Sources: [src/connectors/snowflake/trulens/connectors/snowflake/dao/run.py:106-142](), [src/core/trulens/core/run.py:248-277]()

## Validation and Error Handling

### Input ID Requirements

Virtual spans require a valid `input_id` for each record. The fallback logic at [src/core/trulens/core/run.py:759-763]() ensures one exists:

```python
if input_id is None:
    input_id = f"row_{i}"
    logger.warning(f"input_id was None, using fallback: {input_id}")
```

### Dataset Spec Validation

Invalid `dataset_spec` keys raise `ValueError` during run creation. The validation at [src/core/trulens/core/run.py:126-151]() checks against `DATASET_RESERVED_FIELDS`.

### Span Type Resolution

If an unknown span type is encountered, `_get_span_type_enum()` returns `None` and logs a warning:

```python
if span_type_enum:
    # Create span
else:
    logger.warning(f"Unknown span type: {span_type} - skipping")
```

Sources: [src/core/trulens/core/run.py:863-866]()

## Testing

Virtual run functionality is tested in:

- **Unit Tests**: `tests/unit/test_virtual_run.py` - Tests helper methods and span creation logic
- **E2E Tests**: `tests/e2e/test_snowflake_agents_and_runs.py` - Tests full virtual run workflow
- **Examples**: `examples/experimental/snowflake_virtual_run.ipynb` - Demonstrates usage patterns

Key test cases include:
- Span type enum mapping
- Span attributes class mapping  
- Array attribute processing
- Virtual span integration with OTEL context

Sources: [tests/unit/test_virtual_run.py](), [tests/e2e/test_snowflake_agents_and_runs.py](), [examples/experimental/snowflake_virtual_run.ipynb]()

---

# Page: Cost Tracking and Endpoint Management

# Cost Tracking and Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experimental/dummy_example.ipynb](examples/experimental/dummy_example.ipynb)
- [src/core/trulens/core/feedback/endpoint.py](src/core/trulens/core/feedback/endpoint.py)
- [src/core/trulens/core/schema/record.py](src/core/trulens/core/schema/record.py)
- [src/core/trulens/core/utils/containers.py](src/core/trulens/core/utils/containers.py)
- [src/core/trulens/core/utils/json.py](src/core/trulens/core/utils/json.py)
- [src/core/trulens/core/utils/serial.py](src/core/trulens/core/utils/serial.py)
- [src/core/trulens/core/utils/text.py](src/core/trulens/core/utils/text.py)
- [src/feedback/trulens/feedback/dummy/endpoint.py](src/feedback/trulens/feedback/dummy/endpoint.py)
- [src/providers/bedrock/trulens/providers/bedrock/endpoint.py](src/providers/bedrock/trulens/providers/bedrock/endpoint.py)
- [src/providers/bedrock/trulens/providers/bedrock/provider.py](src/providers/bedrock/trulens/providers/bedrock/provider.py)
- [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json](src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json)
- [src/providers/cortex/trulens/providers/cortex/endpoint.py](src/providers/cortex/trulens/providers/cortex/endpoint.py)
- [src/providers/cortex/trulens/providers/cortex/provider.py](src/providers/cortex/trulens/providers/cortex/provider.py)
- [src/providers/huggingface/trulens/providers/huggingface/endpoint.py](src/providers/huggingface/trulens/providers/huggingface/endpoint.py)
- [src/providers/langchain/trulens/providers/langchain/endpoint.py](src/providers/langchain/trulens/providers/langchain/endpoint.py)
- [src/providers/litellm/trulens/providers/litellm/endpoint.py](src/providers/litellm/trulens/providers/litellm/endpoint.py)
- [src/providers/openai/trulens/providers/openai/endpoint.py](src/providers/openai/trulens/providers/openai/endpoint.py)
- [src/trulens_eval/trulens_eval/feedback/prompts.py](src/trulens_eval/trulens_eval/feedback/prompts.py)
- [tests/unit/test_none_model_name.py](tests/unit/test_none_model_name.py)
- [tests/unit/test_serial_repr.py](tests/unit/test_serial_repr.py)

</details>



This page documents TruLens's cost tracking system and endpoint abstraction layer. These components enable automatic tracking of API costs and usage across different LLM providers, as well as intelligent capability detection for model features.

For information about feedback evaluation and LLM providers, see [LLM Provider Integrations](#2.4). For Snowflake-specific cost tracking, see [Snowflake Integration](#5).

## Purpose and Scope

The endpoint system provides:

- **Unified abstraction** over different LLM provider APIs (OpenAI, Cortex, Bedrock, etc.)
- **Automatic cost tracking** for API calls including token counts and monetary costs
- **Rate limiting and pacing** to avoid hitting API rate limits
- **Model capability detection** to determine what features models support (structured outputs, temperature, reasoning effort, etc.)
- **Instrumentation** that wraps provider client methods to intercept calls and responses

This page covers the core endpoint infrastructure, cost tracking mechanisms, and provider-specific implementations. It does not cover feedback function implementation details (see [Feedback Function System](#2.2)) or prompt composition (see [Prompt Composition and Criteria](#6.3)).

## Endpoint Architecture

### Core Endpoint Class

The `Endpoint` class serves as the base abstraction for all LLM provider endpoints. It provides rate limiting, instrumentation, and a plugin system for cost tracking.

```mermaid
graph TB
    subgraph "Core Classes"
        Endpoint["Endpoint"]
        EndpointCallback["EndpointCallback"]
        Pace["Pace"]
        Cost["Cost"]
    end
    
    subgraph "Provider Endpoints"
        OpenAIEndpoint["OpenAIEndpoint"]
        CortexEndpoint["CortexEndpoint"]
    end
    
    subgraph "Cost Callbacks"
        OpenAICallback["OpenAICallback"]
        CortexCallback["CortexCallback"]
    end
    
    subgraph "Cost Computers"
        OpenAICostComputer["OpenAICostComputer<br/>(static utility)"]
        CortexCostComputer["CortexCostComputer<br/>(static utility)"]
    end
    
    subgraph "Instrumented APIs"
        OpenAICreate["openai.resources.*.create"]
        CortexComplete["snowflake.cortex.complete"]
        SSEClient["snowflake.cortex._sse_client.SSEClient"]
    end
    
    Endpoint -->|"has"| EndpointCallback
    Endpoint -->|"uses"| Pace
    EndpointCallback -->|"tracks"| Cost
    
    Endpoint -->|"subclassed by"| OpenAIEndpoint
    Endpoint -->|"subclassed by"| CortexEndpoint
    
    OpenAIEndpoint -->|"creates"| OpenAICallback
    CortexEndpoint -->|"creates"| CortexCallback
    
    OpenAIEndpoint -->|"instruments"| OpenAICreate
    CortexEndpoint -->|"instruments"| CortexComplete
    CortexEndpoint -->|"instruments"| SSEClient
    
    OpenAICreate -->|"response"| OpenAICostComputer
    CortexComplete -->|"response"| CortexCostComputer
    SSEClient -->|"events"| CortexCostComputer
    
    OpenAICostComputer -->|"extracts cost attrs"| Cost
    CortexCostComputer -->|"extracts cost attrs"| Cost
    
    OpenAICallback -->|"uses"| OpenAICostComputer
    CortexCallback -->|"uses"| CortexCostComputer
```

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:1-648](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:1-184]()

### Key Endpoint Components

The `Endpoint` class provides several key facilities:

| Component | Purpose | Key Method |
|-----------|---------|-----------|
| `pace` | Rate limiter to control request frequency | `run_in_pace()` |
| `global_callback` | Singleton callback tracking all costs for this endpoint | Set during `__init__` |
| `instrumented_methods` | Registry of wrapped methods for cost tracking | `_instrument_class()`, `_instrument_module_members()` |
| `callback_class` | Class to instantiate for per-call callbacks | Subclass-specific |

Cost tracking happens through the callback system. When a wrapped method is called, the endpoint creates a callback instance to track costs for that specific invocation, while also updating the global callback.

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:372-447](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:134-184]()

### Endpoint Instrumentation Flow

```mermaid
sequenceDiagram
    participant Provider as "LLMProvider"
    participant Endpoint as "Endpoint"
    participant Pace as "Pace (rate limiter)"
    participant WrappedMethod as "Instrumented Method"
    participant API as "External API"
    participant Callback as "EndpointCallback"
    
    Provider->>Endpoint: run_in_pace(func, **kwargs)
    Endpoint->>Pace: mark_request()
    Pace-->>Endpoint: rate limit check
    Endpoint->>WrappedMethod: call wrapped method
    WrappedMethod->>API: actual API call
    API-->>WrappedMethod: response
    WrappedMethod->>Endpoint: handle_wrapped_call(response)
    Endpoint->>Callback: handle_generation(response)
    Callback->>Callback: extract usage, compute cost
    Callback-->>Endpoint: updated Cost object
    Endpoint-->>Provider: final response
```

**Sources**: [src/core/trulens/core/feedback/endpoint.py:565-600]()

## Cost Tracking Mechanism

### Cost Schema

The `Cost` class tracks monetary costs and usage metrics. It is defined in `trulens.core.schema.base` and includes fields for token counts, request counts, and monetary costs.

```mermaid
classDiagram
    class Cost {
        +n_requests: int
        +n_successful_requests: int
        +n_classes: int
        +n_tokens: int
        +n_prompt_tokens: int
        +n_completion_tokens: int
        +n_reasoning_tokens: int
        +n_stream_chunks: int
        +cost: float
        +cost_currency: str
        +__add__(other) Cost
    }
    
    class EndpointCallback {
        +endpoint: Endpoint
        +cost: Cost
        +handle_generation(response)
        +handle_embedding(response)
        +handle_classification(response)
        +handle_generation_chunk(response)
    }
    
    class CostComputer {
        <<interface>>
        +handle_response(response) Dict
        +ahandle_response(response) Dict
    }
    
    EndpointCallback --> Cost : tracks
    CostComputer --> Cost : extracts attributes
```

### Cost Computer Pattern

TruLens uses static "cost computer" classes to extract cost information from API responses. These are utility classes with static methods that don't require instantiation:

- `OpenAICostComputer.handle_response()` - Extracts costs from OpenAI responses (synchronous)
- `OpenAICostComputer.ahandle_response()` - Extracts costs from OpenAI async responses
- `CortexCostComputer.handle_response()` - Extracts costs from Cortex responses

Cost computers return dictionaries with `SpanAttributes.COST.*` keys that can be used in OTEL spans or aggregated into `Cost` objects. The cost computers work by:

1. Creating a temporary `Endpoint` instance
2. Creating a temporary `EndpointCallback` to track costs
3. Passing the response to the callback's `handle_generation()` method
4. Extracting the accumulated costs from the callback's `Cost` object
5. Returning a dictionary with `SpanAttributes.COST.*` keys

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:116-193](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57]()

### Cost Computation by Provider

Different providers compute costs differently:

#### OpenAI Cost Tracking

OpenAI endpoints use langchain's `OpenAICallbackHandler` to compute USD costs based on model pricing:

```mermaid
sequenceDiagram
    participant API as "OpenAI API"
    participant Endpoint as "OpenAIEndpoint"
    participant Computer as "OpenAICostComputer"
    participant Callback as "OpenAICallback"
    participant LangChain as "OpenAICallbackHandler"
    
    API->>Endpoint: ChatCompletion response
    Endpoint->>Computer: handle_response(response)
    Computer->>Computer: Extract model, usage
    Computer->>Endpoint: Create temporary endpoint
    Endpoint->>Callback: Create temporary callback
    Callback->>LangChain: on_llm_end(LLMResult)
    LangChain->>LangChain: Calculate USD cost
    LangChain-->>Callback: Updated cost fields
    Callback-->>Computer: Cost object
    Computer-->>Endpoint: Cost attributes dict
    Endpoint->>Endpoint: Set span attributes
```

The implementation handles both streaming and non-streaming responses. For streaming responses, it uses `prepend_first_chunk()` to extract the model name from the first chunk without consuming the stream.

The `OpenAICostComputer` provides both synchronous (`handle_response()`) and asynchronous (`ahandle_response()`) methods to properly handle coroutine responses from async OpenAI calls. The async version awaits the response before extracting cost information.

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:116-193](), [src/providers/openai/trulens/providers/openai/endpoint.py:637-648]()

#### Cortex Cost Tracking

Cortex endpoints compute costs in Snowflake credits using a configuration file (`cortex_model_costs.json`):

```mermaid
sequenceDiagram
    participant API as "Cortex API"
    participant Computer as "CortexCostComputer"
    participant Config as "cortex_model_costs.json"
    participant Callback as "CortexCallback"
    
    API->>Computer: SSE Event or usage dict
    Computer->>Computer: Extract model, total_tokens
    Computer->>Config: Load cost per 1M tokens
    Config-->>Computer: Cost rate for model
    Computer->>Computer: credits = rate * tokens / 1e6
    Computer-->>API: Cost attributes dict
    
    Note over Callback: For actual tracking in callbacks
    API->>Callback: Response with usage
    Callback->>Callback: _compute_credits_consumed()
    Callback->>Config: Load model costs
    Callback->>Callback: Update self.cost
```

The cost configuration file maps model names to credit consumption rates per million tokens. Some example costs:

| Model | Credits per 1M tokens |
|-------|----------------------|
| `claude-4-opus` | 12.00 |
| `mistral-large` | 5.1 |
| `llama3.1-405b` | 3.0 |
| `claude-3-5-sonnet` | 2.55 |
| `mistral-large2` | 1.95 |
| `llama3.1-70b` | 1.21 |
| `llama3.1-8b` | 0.19 |

The `CortexCallback._compute_credits_consumed()` method loads the JSON configuration file and computes `cost = model_cost_per_1M_tokens * n_tokens / 1e6`.

**Sources**: [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-95](), [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()

### Cost Aggregation

Costs are accumulated at multiple levels:

1. **Per-call level**: Each API call creates a callback instance tracking its costs
2. **Global level**: `Endpoint.global_callback` accumulates all costs for that endpoint instance
3. **Per-feedback level**: Aggregated in `FeedbackResult.cost` field

The aggregation flow:

```mermaid
graph TB
    Call1["API Call 1<br/>OpenAICallback instance"]
    Call2["API Call 2<br/>OpenAICallback instance"]
    Call3["API Call 3<br/>OpenAICallback instance"]
    
    GlobalCB["endpoint.global_callback<br/>accumulated costs"]
    
    Call1 -->|"updates"| GlobalCB
    Call2 -->|"updates"| GlobalCB
    Call3 -->|"updates"| GlobalCB
    
    Call1 -->|"contributes to"| FeedbackResult
    Call2 -->|"contributes to"| FeedbackResult
    Call3 -->|"contributes to"| FeedbackResult
    
    FeedbackResult["FeedbackResult.cost<br/>aggregated for this feedback"]
```

Each `EndpointCallback` instance tracks its own `Cost` object, which supports addition via `__add__()` method. When multiple calls are made, their costs can be summed to produce aggregate metrics.

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:303-370](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:60-132]()

## Provider-Specific Endpoints

### OpenAI Endpoint Implementation

The `OpenAIEndpoint` class instruments OpenAI client methods to track costs. It handles multiple OpenAI API versions and response types.

#### Instrumented Methods

The endpoint instruments the following methods in the OpenAI client:

```mermaid
graph TB
    OpenAIEndpoint["OpenAIEndpoint.__init__()"]
    
    InstrumentOpenAI["_instrument_module_members(openai, 'create')"]
    InstrumentResources["_instrument_module_members(resources, 'create')"]
    InstrumentChat["_instrument_module_members(chat, 'create')"]
    InstrumentResponses["_instrument_module_members(responses, 'create')"]
    
    OpenAIEndpoint --> InstrumentOpenAI
    OpenAIEndpoint --> InstrumentResources
    OpenAIEndpoint --> InstrumentChat
    OpenAIEndpoint --> InstrumentResponses
    
    InstrumentResources --> CompletionsCreate["resources.completions.create"]
    InstrumentResources --> EmbeddingsCreate["resources.embeddings.create"]
    InstrumentChat --> ChatCreate["resources.chat.completions.create"]
    InstrumentResponses --> ResponsesCreate["resources.responses.create"]
```

#### Response Handling

The `_handle_response()` static method processes different response types:

```mermaid
graph TD
    Response["API Response"]
    
    CheckStream{"isinstance(openai.Stream)?"}
    CheckLegacy{"isinstance(LegacyAPIResponse)?"}
    CheckUsage{"hasattr(usage)?"}
    CheckChoices{"'choices' in response?"}
    
    Response --> CheckStream
    CheckStream -->|Yes| WrapStream["Wrap iterator with handle_chunk()"]
    CheckStream -->|No| CheckLegacy
    
    CheckLegacy -->|Yes| Parse["response.parse()"]
    CheckLegacy -->|No| CheckUsage
    
    Parse --> CheckUsage
    CheckUsage -->|Yes| CreateLLMResult["Create LLMResult with usage"]
    CheckUsage -->|No| CheckChoices
    
    CreateLLMResult --> TrackGeneration["callback.handle_generation()"]
    
    CheckChoices -->|Yes| CheckDelta{"'delta' in choice?"}
    CheckChoices -->|No| NoCount["No usage tracked"]
    
    CheckDelta -->|Yes| TrackChunk["callback.handle_generation_chunk()"]
    CheckDelta -->|No| TrackGeneration
```

Key features:
- Supports `openai.Stream` and `openai.AsyncStream` for streaming responses
- Handles `LegacyAPIResponse` from older OpenAI SDK versions
- Extracts reasoning tokens from `completion_tokens_details` for reasoning models
- Uses `langchain_community.callbacks.openai_info.OpenAICallbackHandler` for cost calculation

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:372-447](), [src/providers/openai/trulens/providers/openai/endpoint.py:463-635]()

### Cortex Endpoint Implementation

The `CortexEndpoint` class tracks costs in Snowflake credits for Cortex LLM functions.

#### Instrumented Classes

The endpoint instruments two classes in the `snowflake.cortex` module:

```python
# In CortexEndpoint.__init__()
self._instrument_class(SSEClient, "events")
```

This instruments the `SSEClient.events()` method which returns server-sent events containing usage information when using the Cortex REST API.

#### Usage Extraction

Cortex provides usage information in different formats depending on the API used:

```mermaid
graph TB
    CortexAPI["snowflake.cortex.complete()"]
    
    RestCall{"REST API or<br/>Python API?"}
    
    CortexAPI --> RestCall
    
    RestCall -->|"REST"| SSEEvents["SSE Events<br/>(Event objects)"]
    RestCall -->|"Python"| DirectDict["Direct response dict"]
    
    SSEEvents --> ParseJSON["Parse event.data JSON"]
    ParseJSON --> ExtractUsage["Extract usage field"]
    
    DirectDict --> ExtractUsage
    
    ExtractUsage --> UsageFields["total_tokens<br/>prompt_tokens<br/>completion_tokens<br/>guardrails_tokens"]
```

For REST API calls, the `CortexEndpoint` instruments the `SSEClient.events()` method (via `_instrument_class(SSEClient, "events")` at initialization). The `handle_wrapped_call()` method intercepts the SSE events, parses the JSON data, and extracts usage information when the `finish_reason` is `"stop"`. This ensures accurate cost tracking even when using the streaming REST API.

#### Cost Calculation

The `CortexCallback._compute_credits_consumed()` method computes costs:

```python
def _compute_credits_consumed(self, cortex_model_name: str, n_tokens: int) -> float:
    if self._model_costs is None:
        # Load cortex_model_costs.json
        with open(config_path, 'r') as file:
            self._model_costs = json.load(file)
    
    if cortex_model_name in self._model_costs:
        return self._model_costs[cortex_model_name] * n_tokens / 1e6
    else:
        raise ValueError(f"Model {cortex_model_name} not supported")
```

Key features:
- Tracks Snowflake credit consumption with `cost_currency = "Snowflake credits"`
- Loads model costs from `cortex_model_costs.json` configuration file at [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json]()
- Handles both REST API (SSE) and Python API responses
- Tracks `guardrails_tokens` separately in the `n_cortex_guardrails_tokens` field
- Updates the `Cost` object with credits consumed via `setattr(self.cost, "cost", ...)`

**Sources**: [src/providers/cortex/trulens/providers/cortex/endpoint.py:60-132](), [src/providers/cortex/trulens/providers/cortex/config/cortex_model_costs.json:1-24]()

## Model Capability Detection

TruLens intelligently detects what features different models support to avoid passing unsupported parameters that would cause API errors.

### Capability Cache

A thread-safe cache stores detected capabilities per model:

```python
# Shared across all LLMProvider instances
_model_capabilities_cache: Dict[str, CapabilityCacheEntry] = {}

class CapabilityCacheEntry(TypedDict, total=False):
    structured_outputs: bool  # JSON schema support
    temperature: bool         # Temperature parameter
    reasoning_effort: bool    # Reasoning effort (o1/o3 models)
    cfg: bool                 # Constrained generation
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:38-50]()

### Capability Detection Flow

```mermaid
sequenceDiagram
    participant Provider as "LLMProvider"
    participant Cache as "Capability Cache"
    participant API as "LLM API"
    
    Provider->>Cache: Check if capability known
    alt Capability cached
        Cache-->>Provider: Return cached result
    else Not cached
        Provider->>API: Try API call with parameter
        alt Success
            API-->>Provider: Response
            Provider->>Cache: Store capability=True
        else Unsupported parameter error
            API-->>Provider: Error
            Provider->>Cache: Store capability=False
            Provider->>API: Retry without parameter
            API-->>Provider: Response
        end
    end
```

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:86-142]()

### Reasoning Model Detection

TruLens automatically detects reasoning models (o1, o3, deepseek-r1, etc.) to handle their special requirements:

```mermaid
graph TD
    ModelEngine["model_engine<br/>(e.g., 'snowflake/o3-mini')"]
    SplitPrefix["Split provider prefix"]
    CheckPrefixes["Check REASONING_MODEL_PREFIXES<br/>(o1, o3, o4, gpt-5, deepseek-r1)"]
    CheckKeywords["Check keywords<br/>('reasoning', 'thinking')"]
    IsReasoning{"Is Reasoning Model?"}
    
    SpecialHandling["Special Handling:<br/>- Add reasoning_effort<br/>- Skip temperature<br/>- Track reasoning_tokens"]
    NormalHandling["Normal Handling:<br/>- Include temperature<br/>- Standard token tracking"]
    
    ModelEngine --> SplitPrefix
    SplitPrefix --> CheckPrefixes
    CheckPrefixes --> IsReasoning
    SplitPrefix --> CheckKeywords
    CheckKeywords --> IsReasoning
    
    IsReasoning -->|Yes| SpecialHandling
    IsReasoning -->|No| NormalHandling
```

Reasoning models have special characteristics:
- Don't support temperature parameter
- Support reasoning_effort parameter ("low", "medium", "high")
- Generate reasoning_tokens that are tracked separately

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:130-142](), [src/feedback/trulens/feedback/llm_provider.py:200-215]()

### Unsupported Parameter Detection

The system detects unsupported parameters by checking error messages:

```python
def _is_unsupported_parameter_error(self, exc: Exception, parameter: str) -> bool:
    message = str(getattr(exc, "message", "")) or str(exc)
    lowered = message.lower()
    return (
        ("unsupported" in lowered)
        or ("unexpected keyword" in lowered)
        or ("got an unexpected" in lowered)
        or ("does not support" in lowered)
        or ("is not allowed" in lowered)
        or ("unknown" in lowered)
    ) and (parameter in lowered)
```

When such an error is detected, the capability is marked as unsupported and future calls automatically omit that parameter.

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:116-129]()

## Integration with Feedback Evaluation

The endpoint system integrates seamlessly with feedback evaluation:

```mermaid
graph TB
    Feedback["Feedback Function"]
    Provider["LLMProvider"]
    Endpoint["Endpoint"]
    API["LLM API"]
    
    Feedback -->|"calls"| Provider
    Provider -->|"uses"| Endpoint
    Endpoint -->|"rate limits"| API
    
    subgraph "Response Path"
        API --> Response["Response"]
        Response --> CostTracking["Cost Tracking"]
        Response --> CapabilityCache["Capability Cache Update"]
        CostTracking --> FeedbackResult["FeedbackResult"]
    end
```

The `generate_score` and `generate_score_and_reasons` methods in `LLMProvider` use the endpoint infrastructure:

1. Construct messages with system and user prompts
2. Detect if reasoning model and adjust parameters
3. Call `endpoint.run_in_pace()` with rate limiting
4. Parse response (structured or text)
5. Return normalized score and metadata

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:166-268](), [src/feedback/trulens/feedback/llm_provider.py:269-524]()

## Cost Tracking in OpenTelemetry Spans

When OTEL tracing is enabled, costs are tracked as span attributes using the cost computer pattern. This integration allows cost information to be included in exported OTEL spans.

### Span Attribute Names

Cost computers return dictionaries using `SpanAttributes.COST.*` keys:

| Span Attribute Key | Description | Example Value |
|-------------------|-------------|---------------|
| `SpanAttributes.COST.MODEL` | Model name used | `"gpt-4"`, `"mistral-large2"` |
| `SpanAttributes.COST.CURRENCY` | Currency unit | `"USD"`, `"Snowflake credits"` |
| `SpanAttributes.COST.COST` | Total monetary cost | `0.002` |
| `SpanAttributes.COST.NUM_TOKENS` | Total tokens consumed | `150` |
| `SpanAttributes.COST.NUM_PROMPT_TOKENS` | Input tokens | `100` |
| `SpanAttributes.COST.NUM_COMPLETION_TOKENS` | Output tokens | `50` |
| `SpanAttributes.COST.NUM_REASONING_TOKENS` | Reasoning tokens (o1/o3 models) | `200` |

### Cost Computer Integration

The cost computer classes provide static methods that extract cost attributes from API responses:

```python
# OpenAI example
cost_attrs = OpenAICostComputer.handle_response(response)
# Returns: {
#     SpanAttributes.COST.MODEL: "gpt-4",
#     SpanAttributes.COST.COST: 0.002,
#     SpanAttributes.COST.CURRENCY: "USD",
#     ...
# }

# Cortex example
cost_attrs = CortexCostComputer.handle_response(response)
# Returns: {
#     SpanAttributes.COST.MODEL: "mistral-large2",
#     SpanAttributes.COST.COST: 0.00019,
#     SpanAttributes.COST.CURRENCY: "Snowflake credits",
#     ...
# }
```

These dictionaries can be directly set as span attributes in OTEL spans, enabling cost tracking in distributed traces.

### Usage in Tests

The cost tracking is validated in end-to-end tests that check span attributes:

```python
# From tests/e2e/test_otel_costs.py
def _check_costs(self, record_attributes, model, currency, free=False):
    # Verify cost attributes are present in span
    assert SpanAttributes.COST.MODEL in record_attributes
    assert SpanAttributes.COST.COST in record_attributes
    assert record_attributes[SpanAttributes.COST.CURRENCY] == currency
```

**Sources**: [src/providers/openai/trulens/providers/openai/endpoint.py:116-161](), [src/providers/cortex/trulens/providers/cortex/endpoint.py:18-57](), [tests/e2e/test_otel_costs.py:84-186]()

## Usage Example

```python
from trulens.providers.openai import OpenAI
from trulens.core import Feedback

# Create provider (endpoint created automatically)
provider = OpenAI(model_engine="gpt-4")

# Define feedback with cost tracking
feedback = Feedback(
    provider.relevance  # Uses endpoint infrastructure
).on_input_output()

# After evaluation, costs are tracked:
# - feedback_result.cost contains aggregated costs
# - provider.endpoint.global_callback.cost contains total costs
```

The endpoint system transparently handles:
- Rate limiting to avoid exceeding API limits
- Cost tracking across all API calls
- Capability detection to avoid unsupported parameters
- Retries with adjusted parameters when needed

**Sources**: [src/feedback/trulens/feedback/llm_provider.py:1-900](), [src/core/trulens/core/feedback/endpoint.py:1-600]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure_pipelines/README.md](.azure_pipelines/README.md)
- [.azure_pipelines/ci-docs-pr.yaml](.azure_pipelines/ci-docs-pr.yaml)
- [.azure_pipelines/ci-eval-pr.yaml](.azure_pipelines/ci-eval-pr.yaml)
- [Makefile](Makefile)
- [src/core/trulens/core/database/connector/default.py](src/core/trulens/core/database/connector/default.py)
- [src/core/trulens/core/database/exceptions.py](src/core/trulens/core/database/exceptions.py)
- [src/core/trulens/core/database/legacy/migration.py](src/core/trulens/core/database/legacy/migration.py)
- [tests/Jenkinsfile](tests/Jenkinsfile)
- [tests/e2e/golden/dummy.json](tests/e2e/golden/dummy.json)
- [tests/e2e/test_tru_session.py](tests/e2e/test_tru_session.py)

</details>



This section documents the infrastructure and workflows for developing, testing, building, and deploying TruLens itself. If you are a TruLens **user** looking to integrate TruLens into your application, see the Core Architecture documentation ([#2](#2)). If you are looking for information on using the TruLens Python SDK, see User Interfaces ([#5](#5)).

This page provides an overview of the development lifecycle, from local setup to package release. Detailed documentation for specific aspects is covered in child pages:

- Build system configuration and package management: [#7.1](#7.1)
- Testing categories, markers, and golden files: [#7.2](#7.2)
- CI/CD pipeline configuration and execution: [#7.3](#7.3)
- Documentation generation and publishing: [#7.4](#7.4)
- Deprecation policies and migration strategies: [#7.5](#7.5)

---

## Development Workflow Overview

TruLens uses a `Makefile`-based workflow for all development tasks. The development cycle follows this pattern:

**Diagram: Development Workflow**
```mermaid
graph LR
    A["Developer<br/>makes changes"]
    B["make format<br/>make lint"]
    C["make test-unit"]
    D["git commit<br/>(pre-commit hooks)"]
    E["git push"]
    F["Azure Pipelines<br/>ci-eval-pr.yaml"]
    G["Jenkins<br/>Jenkinsfile"]
    H["make build"]
    I["make upload-all"]
    J["PyPI Release"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> H
    G --> H
    H --> I
    I --> J
```

**Key Makefile Targets:**

| Target | Description | Line Reference |
|--------|-------------|----------------|
| `make env` | Create Poetry virtual environment with dev dependencies | [Makefile:30-31]() |
| `make env-tests` | Install test dependencies (pytest, ruff, etc.) | [Makefile:36-47]() |
| `make format` | Run `ruff format` on all Python files | [Makefile:124-125]() |
| `make lint` | Run `ruff check --fix` for linting | [Makefile:120-121]() |
| `make test-unit` | Run unit tests with OTEL isolation via pytest-xdist | [Makefile:274-285]() |
| `make test-e2e` | Run end-to-end tests against live APIs | [Makefile:288-289]() |
| `make test-notebook` | Execute and validate example notebooks | [Makefile:292-293]() |
| `make docs-serve` | Start local mkdocs server at 127.0.0.1:8000 | [Makefile:143-144]() |
| `make build` | Build wheels for all 15+ packages | [Makefile:312-326]() |
| `make upload-all` | Upload all packages to PyPI using twine | [Makefile:364-368]() |

**Sources:** [Makefile:1-390]()

---

## Modular Package Architecture

TruLens consists of 15+ separately installable packages, each with its own `pyproject.toml` and independent versioning.

**Diagram: Package Dependency Structure**
```mermaid
graph TB
    subgraph "Meta Package"
        META["trulens<br/>pyproject.toml:1-160"]
    end
    
    subgraph "Foundation"
        OTEL["trulens-otel-semconv<br/>src/otel/semconv/meta.yaml"]
    end
    
    subgraph "Core"
        CORE["trulens-core<br/>src/core/pyproject.toml"]
        FEEDBACK["trulens-feedback<br/>src/feedback/pyproject.toml"]
        DASH["trulens-dashboard<br/>src/dashboard/pyproject.toml"]
    end
    
    subgraph "Apps"
        LC["trulens-apps-langchain<br/>src/apps/langchain/pyproject.toml"]
        LI["trulens-apps-llamaindex<br/>src/apps/llamaindex/pyproject.toml"]
        LG["trulens-apps-langgraph<br/>src/apps/langgraph"]
    end
    
    subgraph "Providers"
        OAI["trulens-providers-openai<br/>src/providers/openai/pyproject.toml"]
        LITE["trulens-providers-litellm<br/>src/providers/litellm/pyproject.toml"]
        CORTEX["trulens-providers-cortex<br/>src/providers/cortex/pyproject.toml"]
    end
    
    subgraph "Connectors"
        SF["trulens-connectors-snowflake<br/>src/connectors/snowflake/pyproject.toml"]
    end
    
    META --> CORE
    META --> FEEDBACK
    META --> DASH
    
    CORE --> OTEL
    FEEDBACK --> CORE
    DASH --> CORE
    
    LC --> CORE
    LI --> CORE
    LG --> CORE
    
    OAI --> CORE
    OAI --> FEEDBACK
    LITE --> CORE
    LITE --> FEEDBACK
    CORTEX --> CORE
    CORTEX --> FEEDBACK
    
    SF --> CORE
```

**Package Discovery:**

The `POETRY_DIRS` variable at [Makefile:11-15]() discovers all packages by finding `pyproject.toml` files:

```makefile
POETRY_DIRS := $(shell find . \
    -not -path "./dist/*" \
    -maxdepth 4 \
    -name "*pyproject.toml" \
    -exec dirname {} \;)
```

**Build Process:**

The `make build` target at [Makefile:312-326]() iterates through all directories and builds wheels:

```bash
build: $(POETRY_DIRS)
    for dir in $(POETRY_DIRS); do
        echo "Building $$dir";
        pushd $$dir;
        if [[ "$$dir" == "." ]]; then
            pkg_name=trulens;
        else
            pkg_path=$${dir#./src/};
            pkg_name=trulens-$${pkg_path//\//-};
        fi;
        poetry build -o $(REPO_ROOT)/dist/$$pkg_name/;
        rm -rf .venv;
        popd;
    done
```

Output structure:
```
dist/
├── trulens/
│   ├── trulens-2.6.0.tar.gz
│   └── trulens-2.6.0-py3-none-any.whl
├── trulens-core/
│   ├── trulens_core-2.6.0.tar.gz
│   └── trulens_core-2.6.0-py3-none-any.whl
├── trulens-providers-openai/
│   └── ...
```

**Snowflake-Specific Artifacts:**

For Snowflake deployment, wheels are zipped via [Makefile:337-338]():

```bash
make build-with-zip-wheels  # Calls: build → zip-wheels → build
```

The `zip-wheels` target invokes `zip_wheels.sh` which creates `src/core/trulens/data/snowflake_stage_zips/` containing zipped wheels. These are embedded in the final `trulens-core` package and included via [src/connectors/snowflake/pyproject.toml:19-24]():

```toml
include = [
  { path = "trulens/data/snowflake_stage_zips/*.zip", format = [
    "sdist",
    "wheel",
  ] },
]
```

**Sources:** [Makefile:11-15](), [Makefile:312-338](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/dashboard/pyproject.toml:1-51](), [src/providers/openai/pyproject.toml:1-39](), [src/connectors/snowflake/pyproject.toml:1-43]()

---

## Testing Infrastructure

TruLens uses `pytest` with custom markers defined in [pyproject.toml:141-150]() to categorize tests into execution tiers.

**Diagram: Test Organization and Execution**
```mermaid
graph TB
    subgraph "Test Categories"
        STATIC["tests/unit/static/<br/>test_static.py<br/>test_api.py"]
        UNIT["tests/unit/<br/>test_*.py<br/>(not test_otel*.py)"]
        OTEL["tests/unit/<br/>test_otel*.py<br/>Requires pytest-xdist"]
        E2E["tests/e2e/<br/>test_*.py<br/>Golden files in tests/e2e/golden/"]
        NOTEBOOK["tests/docs_notebooks/<br/>*.ipynb execution"]
    end
    
    subgraph "Pytest Markers"
        BASIC["No marker<br/>or @pytest.mark.required_only"]
        OPT["@pytest.mark.optional"]
        SF["@pytest.mark.snowflake"]
        HF["@pytest.mark.huggingface"]
    end
    
    subgraph "Execution Environments"
        ENV_BASIC["make env-tests-basic<br/>poetry install --only required"]
        ENV_OPT["make env-tests-optional<br/>poetry install --with apps,providers"]
        ENV_SF["make env-tests-snowflake<br/>poetry install --with snowflake"]
    end
    
    BASIC --> ENV_BASIC
    OPT --> ENV_OPT
    SF --> ENV_SF
    HF --> ENV_OPT
    
    STATIC -.-> BASIC
    UNIT -.-> BASIC
    UNIT -.-> OPT
    OTEL -.-> BASIC
    E2E -.-> OPT
    E2E -.-> SF
    NOTEBOOK -.-> OPT
```

**Test Base Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `TruTestCase` | [tests/test.py:492-507]() | Base test class with JSON comparison and golden file handling |
| `WithJSONTestCase` | [tests/test.py:190-490]() | Mixin for `assertJSONEqual` and `assertGoldenJSONEqual` |
| `OtelTestCase` | [tests/util/otel_test_case.py:24-173]() | OTEL-specific tests with `setUpClass`/`tearDownClass` |

**Test Execution via Makefile:**

| Target | Environment | Tests | Line Reference |
|--------|-------------|-------|----------------|
| `make test-unit-basic` | Required deps only | `@pytest.mark.required_only` and unmarked | [Makefile:248-249]() |
| `make test-unit-optional` | Apps + providers | `@pytest.mark.optional` | [Makefile:252-253]() |
| `make test-unit-snowflake` | Snowflake connector | `@pytest.mark.snowflake` | [Makefile:260-261]() |
| `make test-e2e-stable` | Apps + providers + Snowflake | Non-HuggingFace e2e tests | [Makefile:263-264]() |
| `make test-notebook-stable` | Apps + providers + Snowflake | Example notebooks | - |

**OTEL Test Isolation:**

OTEL instrumentation tests require process isolation due to background threads in OpenTelemetry's `BatchSpanProcessor`. The [Makefile:274-285]() automatically uses `pytest-xdist` when available:

```makefile
test-unit:
    @if poetry run python -c "import xdist" 2>/dev/null; then
        echo "✅ Running OTEL tests with pytest-xdist for process isolation..."; \
        $(PYTEST_ISOLATED) tests/unit/test_otel*.py;
    else
        echo "❌ ERROR: pytest-xdist not installed!"; \
        $(PYTEST) tests/unit/test_otel*.py;
    fi
    $(PYTEST) tests/unit/test_*.py --ignore=tests/unit/test_otel*.py
```

The `PYTEST_ISOLATED` variable is defined at [Makefile:10]() as:
```makefile
PYTEST_ISOLATED := poetry run pytest --rootdir=. -s -r fex --durations=0 -n auto --dist=loadscope
```

**Golden File Testing:**

End-to-end tests use golden files in `tests/e2e/golden/` to verify deterministic output. The `TruTestCase.assertGoldenJSONEqual` method at [tests/test.py:264-333]() supports this workflow:

```bash
make test-golden-dummy      # Compare against golden/dummy.json
make write-golden-dummy     # Update golden file (WRITE_GOLDEN=1)
```

Golden file format is controlled by file extension (`.json`, `.yaml`, `.csv`) as seen in [tests/test.py:194-220]().

**Sources:** [Makefile:179-293](), [tests/test.py:1-673](), [tests/util/otel_test_case.py:1-173](), [pyproject.toml:141-150]()

---

## CI/CD Pipeline Architecture

TruLens uses two CI/CD systems: Azure Pipelines for PR validation and Jenkins for post-merge testing.

**Diagram: CI/CD Pipeline Flow**
```mermaid
graph TB
    subgraph "Pull Request Flow"
        PR["Pull Request<br/>to main"]
        AZURE["Azure Pipelines<br/>.azure_pipelines/ci-eval-pr.yaml"]
        MATRIX["Python Matrix<br/>3.10, 3.11, 3.12"]
        
        PR --> AZURE
        AZURE --> MATRIX
        
        MATRIX --> PRECOMMIT["run-precommits.yaml<br/>ruff, pre-commit"]
        MATRIX --> BASIC["test-unit<br/>pytestMarker: basic"]
        MATRIX --> OPT["test-unit<br/>pytestMarker: optional"]
        MATRIX --> SF_TEST["test-unit<br/>pytestMarker: snowflake"]
    end
    
    subgraph "Post-Merge Flow"
        MERGE["Merge to main"]
        JENKINS["Jenkins Pipeline<br/>tests/Jenkinsfile"]
        
        MERGE --> JENKINS
        
        JENKINS --> PREPARE["Stage: prepare<br/>poetry install<br/>make build-with-zip-wheels"]
        PREPARE --> E2E["Stage: e2e<br/>make test-e2e-stable"]
        PREPARE --> HF["Stage: huggingface<br/>make test-e2e-huggingface"]
        PREPARE --> NB["Stage: notebook<br/>make test-notebook-stable"]
        PREPARE --> REACT["Stage: record-viewer<br/>npm run test"]
    end
    
    subgraph "Release Flow"
        TAG["Git Tag<br/>vX.Y.Z"]
        BUILD["make build"]
        UPLOAD["make upload-all<br/>TOKEN=..."]
        PYPI["PyPI Packages"]
        
        TAG --> BUILD
        BUILD --> UPLOAD
        UPLOAD --> PYPI
    end
```

**Azure Pipelines (PR Validation):**

Configuration file: `.azure_pipelines/ci-eval-pr.yaml`
- **Trigger:** All PRs to `main` branch
- **Python Matrix:** 3.10, 3.11, 3.12
- **Docker Image:** `python:$(python.version)` from DockerHub
- **Steps:**
  1. Pre-commit hooks via `run-precommits.yaml`
  2. Basic unit tests (`pytestMarker: basic`)
  3. Optional unit tests (`pytestMarker: optional`)
  4. Snowflake unit tests (`pytestMarker: snowflake`)

**Jenkins (Post-Merge Testing):**

Configuration file: [tests/Jenkinsfile:1-200]()

**Docker Agent Configuration:**
```groovy
agent {
    docker {
        label 'regular-memory-node-c7'
        image 'python:3.11'
        reuseNode true
        alwaysPull false
        args '-u root'
    }
}
```

**Vault Integration for Secrets:**

Vault secrets are configured at [tests/Jenkinsfile:1-29]():
```groovy
def vault_settings = [
    vaultSecrets: [
        [
            path: 'ml-platform/snowml/e2etests-trulens-jenkins-credentials',
            secretValues: [
                [envVar: 'OPENAI_API_KEY', vaultKey: 'OPENAI_API_KEY'],
                [envVar: 'SNOWFLAKE_USER', vaultKey: 'SNOWFLAKE_USER'],
                // ... more credentials
            ]
        ]
    ]
]
```

**Jenkins Stages:**

1. **prepare** [tests/Jenkinsfile:68-108]()
   - Install Poetry
   - Run pre-commit hooks: `make run-precommit`
   - Build packages: `make build-with-zip-wheels`
   - Install Jupyter kernel for notebook tests

2. **e2e** [tests/Jenkinsfile:114-128]()
   ```groovy
   withVault(vault_settings) {
       sh 'make test-e2e-stable'  # TEST_OPTIONAL=1 TEST_SNOWFLAKE=1
   }
   ```

3. **huggingface** [tests/Jenkinsfile:129-142]()
   - Marked as `UNSTABLE` if fails (rate limiting issues)

4. **notebook** [tests/Jenkinsfile:143-153]()
   ```groovy
   sh 'make test-notebook-stable'
   ```

5. **record-viewer** [tests/Jenkinsfile:154-195]()
   - Conditional: only runs if `reactComponentsUpdated()`
   - Builds OTEL record viewer
   - Runs Jest tests
   - Runs Storybook tests with Playwright

**Conditional React Testing:**

The `reactComponentsUpdated()` function at [tests/Jenkinsfile:31-43]() checks for React changes:

```groovy
def reactComponentsUpdated() {
    sh(script: 'git fetch origin main:refs/remotes/origin/main', returnStdout: false)
    def changedFiles = sh(
        script: 'git diff --name-only origin/main HEAD | grep -E "^src/dashboard/react_components/" | wc -l',
        returnStdout: true
    ).trim() as Integer
    return changedFiles > 0
}
```

**Sequential Stage Execution:**

Note at [tests/Jenkinsfile:110-112](): Test suites run **sequentially** (not parallel) to avoid Poetry install race conditions (see [poetry/issues/8159](https://github.com/python-poetry/poetry/issues/8159)).

**Sources:** [tests/Jenkinsfile:1-200]()

---

## Documentation System

TruLens documentation uses `mkdocs` with multiple plugins for API reference generation and notebook rendering.

**Diagram: Documentation Build Pipeline**
```mermaid
graph LR
    subgraph "Source Files"
        MD["docs/**/*.md<br/>Markdown guides"]
        NB["examples/**/*.ipynb<br/>Example notebooks"]
        PY["src/**/**.py<br/>Python code<br/>(docstrings)"]
    end
    
    subgraph "mkdocs Plugins"
        GEN["gen-files<br/>docs/gen_ref_pages.py"]
        MKDOCSTRINGS["mkdocstrings<br/>Python handler"]
        JUPYTER["mkdocs-jupyter<br/>Notebook renderer"]
        INCLUDE["include-markdown<br/>Template expansion"]
    end
    
    subgraph "Output"
        SITE["site/<br/>Static HTML"]
        GH["GitHub Pages<br/>trulens.org"]
    end
    
    MD --> INCLUDE
    PY --> GEN
    GEN --> MKDOCSTRINGS
    NB --> JUPYTER
    
    INCLUDE --> SITE
    MKDOCSTRINGS --> SITE
    JUPYTER --> SITE
    
    SITE --> GH
```

**mkdocs Plugin Configuration:**

The `mkdocs.yml` file configures the documentation build process. Key plugins:

1. **gen-files** - Auto-generates API reference pages from Python code
2. **mkdocstrings** - Renders Python docstrings as documentation
3. **mkdocs-jupyter** - Renders Jupyter notebooks as HTML pages
4. **include-markdown** - Includes content from other markdown files

**Example mkdocstrings Configuration:**

```yaml
plugins:
  - mkdocstrings:
      handlers:
        python:
          paths:
            - src/core
            - src/feedback
            - src/apps/langchain
            - src/apps/llamaindex
            # ... (15+ package paths)
          options:
            docstring_style: google
            show_source: false
            members_order: source
            merge_init_into_class: true
```

**API Reference Generation:**

The `docs/gen_ref_pages.py` script walks the `src/` directory and automatically generates markdown files in `reference/` with mkdocstrings directives like:

```markdown
::: trulens.core.session.TruSession
    options:
      show_root_heading: true
```

**Development Workflow:**

| Command | Purpose | Line Reference |
|---------|---------|----------------|
| `make env-docs` | Install mkdocs dependencies | [Makefile:33-34]() |
| `make docs-serve` | Start local server at 127.0.0.1:8000 | [Makefile:143-144]() |
| `make docs-serve-dirty` | Faster rebuilds (may break references) | [Makefile:152-153]() |
| `make docs` | Build static site to `site/` | [Makefile:138-140]() |
| `make docs-upload` | Publish to GitHub Pages | [Makefile:155-157]() |

**Publishing Process:**

[Makefile:155-157]() runs the following:
```bash
docs-upload: clean env-docs $(shell find docs -type f) mkdocs.yml
    poetry run ggshield secret scan repo ./docs  # Secret scanning
    poetry run mkdocs gh-deploy
```

This publishes to the `gh-pages` branch, which is served at `https://www.trulens.org`.

**Dependencies:**

Documentation dependencies are defined in [pyproject.toml:53-69]():
```toml
[tool.poetry.group.docs.dependencies]
mkdocs = ">=1.6"
mkdocstrings-python = "^1.10"
mkdocs-material = "^9.5"
mkdocs-jupyter = ">=0.25"
mkdocs-include-markdown-plugin = "^6.2"
# ... more
```

**Sources:** [Makefile:138-161](), [pyproject.toml:53-69]()

---

## Dependency Management with Poetry

TruLens uses Poetry for dependency management across all packages. Each package has its own `pyproject.toml` with independent dependencies.

**Diagram: Dependency Structure**
```mermaid
graph TB
    subgraph "Root pyproject.toml"
        ROOT["pyproject.toml:1-160<br/>Dev dependencies only"]
    end
    
    subgraph "Package pyproject.toml Files"
        CORE["src/core/pyproject.toml:1-68<br/>pydantic, sqlalchemy, alembic"]
        FEEDBACK["src/feedback/pyproject.toml:1-41<br/>nltk, scikit-learn, scipy"]
        APPS_LC["src/apps/langchain/pyproject.toml:1-43<br/>langchain-core>=1.0"]
        PROVIDERS_OAI["src/providers/openai/pyproject.toml:1-39<br/>openai>=1.52.1"]
    end
    
    subgraph "Lock Files"
        ROOT_LOCK["poetry.lock<br/>(root)"]
        CORE_LOCK["src/core/poetry.lock"]
        FEEDBACK_LOCK["src/feedback/poetry.lock"]
    end
    
    ROOT --> ROOT_LOCK
    CORE --> CORE_LOCK
    FEEDBACK --> FEEDBACK_LOCK
    
    ROOT_LOCK -.-> CORE
    ROOT_LOCK -.-> FEEDBACK
    ROOT_LOCK -.-> APPS_LC
```

**Key Dependencies by Package:**

| Package | Key Dependencies | Reference |
|---------|------------------|-----------|
| `trulens-core` | `pydantic ^2.4.2`, `sqlalchemy ^2.0`, `alembic ^1.8.1`, `opentelemetry-sdk >=1.23.0` | [src/core/pyproject.toml:29-49]() |
| `trulens-feedback` | `nltk ^3.9.1`, `scikit-learn ^1.3.0`, `scipy ^1.11.1` | [src/feedback/pyproject.toml:29-37]() |
| `trulens-apps-langchain` | `langchain >=1.0.0`, `langchain-core >=1.0.0`, `langchain-community >=0.3.0` | [src/apps/langchain/pyproject.toml:29-39]() |
| `trulens-providers-openai` | `openai >=1.52.1,<2.0.0`, `langchain-community >=0.3.29` | [src/providers/openai/pyproject.toml:29-34]() |
| `trulens-providers-cortex` | `snowflake-connector-python ^3.15`, `snowflake-ml-python ^1.7.2` | [src/providers/cortex/pyproject.toml:29-36]() |
| `trulens-connectors-snowflake` | `snowflake-snowpark-python ^1.18`, `snowflake-sqlalchemy ^1.6` | [src/connectors/snowflake/pyproject.toml:35-39]() |

**Creating Lock Files:**

[Makefile:101-105]():
```bash
make lock  # Iterates through all POETRY_DIRS
# for dir in $(POETRY_DIRS); do
#     poetry lock -C $dir;
# done
```

**Poetry Dependency Groups:**

The root `pyproject.toml` defines optional dependency groups at [pyproject.toml:43-103]():

```toml
[tool.poetry.group.apps.dependencies]
trulens-apps-langchain = { path = "src/apps/langchain", develop = true }
trulens-apps-langgraph = { path = "src/apps/langgraph", develop = true }
trulens-apps-llamaindex = { path = "src/apps/llamaindex", develop = true }

[tool.poetry.group.providers.dependencies]
trulens-providers-bedrock = { path = "src/providers/bedrock", develop = true }
trulens-providers-openai = { path = "src/providers/openai", develop = true }
# ...

[tool.poetry.group.snowflake.dependencies]
trulens-connectors-snowflake = { path = "src/connectors/snowflake", develop = true, python = "<3.13" }
```

**Install Patterns:**

```bash
# Root development environment
poetry install                          # Dev dependencies only

# With specific feature groups
poetry install --with apps              # Add LangChain/LlamaIndex support
poetry install --with providers         # Add OpenAI/LiteLLM/Cortex
poetry install --with snowflake         # Add Snowflake connector

# All optional dependencies
poetry install --with apps,providers,snowflake

# Exclude deprecated packages (langchain>=1.0 branches)
poetry install --with apps --without nemo  # Excludes trulens-apps-nemo
```

**Test Environment Installation:**

[Makefile:64-91]() defines test-specific environments:
```bash
make env-tests-basic      # Required dependencies only
make env-tests-optional   # Apps + providers (excluding nemo)
make env-tests-snowflake  # Adds Snowflake connector
make env-tests-db         # Adds cryptography, psycopg2, pymysql
make env-tests-notebook   # Adds faiss-cpu, ipytree, markdown
```

**Sources:** [Makefile:100-105](), [pyproject.toml:1-160](), [src/core/pyproject.toml:1-68](), [src/feedback/pyproject.toml:1-41](), [src/apps/langchain/pyproject.toml:1-43](), [src/providers/openai/pyproject.toml:1-39](), [src/providers/cortex/pyproject.toml:1-41](), [src/connectors/snowflake/pyproject.toml:1-43]()

---

## Pre-Commit Hooks

TruLens uses `pre-commit` to enforce code quality before commits:

```bash
make precommit-hooks  # Install: poetry run pre-commit install
make run-precommit    # Manual run: poetry run pre-commit run --all-files
```

**Pre-Commit Checks:**

- `ruff format` - Code formatting
- `ruff check` - Linting
- Notebook output clearing (via `nbstripout`)
- Trailing whitespace removal
- YAML/JSON validation

**Sources:** [Makefile:127-131](), [DEVELOPMENT.md:88-96]()

---

## Release Process

The complete release workflow combines building, testing, and publishing.

**Diagram: Release Workflow**
```mermaid
sequenceDiagram
    participant D as Developer
    participant M as Makefile
    participant P as Poetry
    participant T as Tests
    participant PyPI as PyPI
    participant SF as Snowflake Stage
    
    D->>M: make clean
    M->>M: git clean -fxd
    
    D->>M: make bump-version-patch
    M->>P: poetry version patch (all packages)
    
    D->>M: make build-with-zip-wheels
    M->>M: make build
    M->>P: poetry build (15+ packages)
    M->>M: make zip-wheels
    Note over M: Creates snowflake_stage_zips/
    M->>M: make build (again)
    Note over M: Embeds zipped wheels in trulens-core
    
    D->>M: make test-unit-all
    M->>T: pytest with all markers
    
    D->>M: make upload-all TOKEN=...
    M->>P: twine upload dist/**/*.whl
    P->>PyPI: Publish 15+ packages
    
    D->>M: make update-meta-yaml
    Note over M: Updates conda/meta.yaml with PyPI SHA256
    
    M->>SF: Staged wheels available in package
```

**Step 1: Clean Repository**

[Makefile:300-309]():
```bash
make clean  # git clean --dry-run -fxd, then prompts for confirmation
```

**Step 2: Version Bumping**

[Makefile:342-348]():
```bash
make bump-version-patch   # X.Y.Z → X.Y.Z+1
make bump-version-minor   # X.Y.Z → X.Y+1.0
make bump-version-major   # X.Y.Z → X+1.0.0
```

This iterates through all packages:
```bash
for dir in $(POETRY_DIRS); do
    poetry version patch;  # or minor, or major
done
```

**Step 3: Build with Snowflake Artifacts**

[Makefile:329-334]():
```bash
make build-with-zip-wheels  # Three-step process:
    rm -rf ./dist
    rm -rf ./src/core/trulens/data/snowflake_stage_zips
    make build           # Build all wheels
    make zip-wheels      # Create zipped wheels
    make build           # Rebuild with zipped wheels embedded
    make env             # Recreate environment
```

The `zip-wheels` target at [Makefile:337-338]() runs:
```bash
zip-wheels:
    poetry run ./zip_wheels.sh
```

This creates `src/core/trulens/data/snowflake_stage_zips/` which is included in the final `trulens-core` package via [src/connectors/snowflake/pyproject.toml:19-24]().

**Step 4: Upload to PyPI**

Upload all packages at [Makefile:364-368]():
```bash
make upload-all TOKEN=pypi_token
# Runs: twine upload --skip-existing dist/**/*.whl
# Then:  twine upload --skip-existing dist/**/*.tar.gz
```

Upload individual packages at [Makefile:359-362]():
```bash
TOKEN=pypi_token make upload-trulens-core
TOKEN=pypi_token make upload-trulens-providers-openai
```

**Step 5: Update Conda Metadata**

[Makefile:351-353]():
```bash
make update-meta-yaml  # Updates meta.yaml with PyPI SHA256 checksums
# Runs: poetry run python update_meta_yaml.py
```

**TestPyPI (for testing):**

[Makefile:370-379]():
```bash
make upload-testpypi-all TOKEN=test_pypi_token
make upload-testpypi-trulens-core TOKEN=test_pypi_token
```

**Sources:** [Makefile:299-379]()

---

## Conda Package Support

TruLens packages are also distributed via Conda. Each package has a `conda/meta.yaml` file:

```bash
make conda-build         # Test build against Snowflake channel
make update-meta-yaml    # Updates meta.yaml with PyPI SHA256 checksums
```

**Conda Build Process:**

```bash
# From Makefile:113-117
for dir in $(CONDA_BUILD_DIRS); do
    conda build $dir -c https://conda.anaconda.org/sfe1ed40/
done
```

**Sources:** [Makefile:113-117](), [Makefile:351-353]()

---

## Development Environment Setup

For new contributors, the complete setup process is:

```bash
# 1. Clone repository
git clone git@github.com:truera/trulens.git
cd trulens

# 2. Install system dependencies (macOS)
brew install make node npm git-lfs
git lfs install && git lfs pull

# 3. Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 4. Create development environment
poetry install

# 5. Install pre-commit hooks
make precommit-hooks

# 6. Verify setup
make format
make lint
make test-unit-basic
```

**Optional: PyEnv for Multiple Python Versions:**

```bash
pyenv install 3.11
pyenv local 3.11
```

This allows testing across Python 3.9-3.12 as required by the CI matrix.

**Sources:** [DEVELOPMENT.md:1-251](), [docs/contributing/index.md:1-152]()

---

## Key Development Files

| File | Purpose |
|------|---------|
| `Makefile` | Task automation (build, test, docs, release) |
| `pyproject.toml` (root) | Dev dependencies and Poetry configuration |
| `src/*/pyproject.toml` | Individual package dependencies |
| `poetry.lock` (multiple) | Locked dependency versions |
| `mkdocs.yml` | Documentation site configuration |
| `.azure_pipelines/ci-eval-pr.yaml` | PR validation pipeline |
| `tests/Jenkinsfile` | Post-merge testing pipeline |
| `conftest.py` | Pytest configuration and markers |
| `.pre-commit-config.yaml` | Pre-commit hook definitions |

**Sources:** [Makefile:1-390](), [mkdocs.yml:1-312](), [conftest.py:1-105]()

---

For detailed information on specific aspects of development and deployment, refer to the child pages:

- **[#7.1](#7.1)** Build System and Dependencies
- **[#7.2](#7.2)** Testing Infrastructure  
- **[#7.3](#7.3)** CI/CD Pipelines
- **[#7.4](#7.4)** Documentation System
- **[#7.5](#7.5)** Deprecation and Migration

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/apps/langchain/pyproject.toml](src/apps/langchain/pyproject.toml)
- [src/apps/llamaindex/pyproject.toml](src/apps/llamaindex/pyproject.toml)
- [src/apps/nemo/pyproject.toml](src/apps/nemo/pyproject.toml)
- [src/connectors/snowflake/pyproject.toml](src/connectors/snowflake/pyproject.toml)
- [src/core/pyproject.toml](src/core/pyproject.toml)
- [src/core/trulens/core/database/connector/default.py](src/core/trulens/core/database/connector/default.py)
- [src/core/trulens/core/database/exceptions.py](src/core/trulens/core/database/exceptions.py)
- [src/core/trulens/core/database/legacy/migration.py](src/core/trulens/core/database/legacy/migration.py)
- [src/dashboard/pyproject.toml](src/dashboard/pyproject.toml)
- [src/feedback/pyproject.toml](src/feedback/pyproject.toml)
- [src/providers/bedrock/pyproject.toml](src/providers/bedrock/pyproject.toml)
- [src/providers/cortex/pyproject.toml](src/providers/cortex/pyproject.toml)
- [src/providers/huggingface/pyproject.toml](src/providers/huggingface/pyproject.toml)
- [src/providers/langchain/pyproject.toml](src/providers/langchain/pyproject.toml)
- [src/providers/litellm/pyproject.toml](src/providers/litellm/pyproject.toml)
- [src/providers/openai/pyproject.toml](src/providers/openai/pyproject.toml)
- [tests/Jenkinsfile](tests/Jenkinsfile)
- [tests/e2e/golden/dummy.json](tests/e2e/golden/dummy.json)
- [tests/e2e/test_tru_session.py](tests/e2e/test_tru_session.py)

</details>



This document describes the build system, package structure, dependency management, and release processes for the TruLens project itself. This is intended for contributors and maintainers who need to build, test, or release TruLens packages.

For information about how TruLens instruments applications at runtime, see [Application Instrumentation](#2.1). For information about the testing infrastructure, see [Testing Infrastructure](#7.2). For CI/CD pipeline configuration, see [CI/CD Pipeline](#7.3).

## Build System Overview

TruLens uses a **Poetry-based monorepo** architecture with a central `Makefile` for build orchestration. The repository contains multiple Python packages that are developed together but can be installed independently. All build and development tasks are invoked through Make targets that wrap Poetry commands.

### Common Makefile Targets Reference

| Target | Purpose | Primary File References |
|--------|---------|------------------------|
| `make env` | Create base Poetry environment | [Makefile:30-31]() |
| `make env-tests` | Install test dependencies (pytest, ruff, etc) | [Makefile:36-47]() |
| `make env-tests-optional` | Install optional integration dependencies | [Makefile:68-79]() |
| `make env-tests-snowflake` | Install Snowflake test dependencies | [Makefile:82-84]() |
| `make lock` | Update `poetry.lock` for all packages | [Makefile:101-105]() |
| `make build` | Build wheels for all packages | [Makefile:312-326]() |
| `make build-with-zip-wheels` | Build + create Snowflake stage zips | [Makefile:328-334]() |
| `make zip-wheels` | Package wheels as zips for Snowflake | [Makefile:337-338]() |
| `make conda-build` | Test conda package builds | [Makefile:113-117]() |
| `make lint` | Run ruff linter with auto-fix | [Makefile:120-121]() |
| `make format` | Run ruff formatter | [Makefile:124-125]() |
| `make test-unit` | Run unit tests | [Makefile:274-285]() |
| `make test-e2e` | Run end-to-end tests | [Makefile:288-289]() |
| `make test-notebook` | Run notebook tests | [Makefile:292-293]() |
| `make docs` | Build documentation with MkDocs | [Makefile:138-140]() |
| `make docs-serve` | Serve docs locally on port 8000 | [Makefile:143-144]() |
| `make clean` | Remove build artifacts and caches | [Makefile:300-309]() |
| `make bump-version-patch` | Bump patch version across all packages | [Makefile:342-348]() |
| `make upload-all` | Upload all packages to PyPI | [Makefile:364-368]() |

**Sources:** [Makefile:1-390]()

### Makefile Variable Discovery

The Makefile at the repository root defines shell-executed variables that dynamically discover package locations:

**Makefile Variable Discovery Flow**

```mermaid
graph TB
    SHELL["/bin/bash"]
    REPO_ROOT["REPO_ROOT := $(shell dirname $(realpath $(firstword $(MAKEFILE_LIST))))"]
    
    find_poetry["find . -not -path './dist/*' -maxdepth 4 -name '*pyproject.toml'"]
    find_conda["find . -maxdepth 4 -name '*meta.yaml'"]
    
    POETRY_DIRS["POETRY_DIRS<br/>./pyproject.toml<br/>./src/core/pyproject.toml<br/>./src/feedback/pyproject.toml<br/>./src/dashboard/pyproject.toml<br/>./src/apps/*/pyproject.toml<br/>./src/providers/*/pyproject.toml<br/>./src/connectors/*/pyproject.toml"]
    
    CONDA_BUILD_DIRS["CONDA_BUILD_DIRS<br/>./conda/trulens-core/meta.yaml<br/>./conda/trulens-feedback/meta.yaml<br/>..."]
    
    PYTEST["PYTEST := poetry run pytest --rootdir=. -s -r fex --durations=0"]
    PYTEST_ISOLATED["PYTEST_ISOLATED := poetry run pytest --rootdir=. -s -r fex --durations=0 -n auto --dist=loadscope"]
    
    SHELL --> REPO_ROOT
    SHELL --> find_poetry
    SHELL --> find_conda
    
    find_poetry --> POETRY_DIRS
    find_conda --> CONDA_BUILD_DIRS
    
    REPO_ROOT --> build_output["dist/$$pkg_name/"]
```

**Key Makefile Variables:**

| Variable | Definition Line | Purpose |
|----------|----------------|---------|
| `SHELL` | [Makefile:7]() | Sets shell to `/bin/bash` for all commands |
| `REPO_ROOT` | [Makefile:8]() | Repository root via `$(shell dirname $(realpath $(firstword $(MAKEFILE_LIST))))` |
| `PYTEST` | [Makefile:9]() | Basic pytest invocation with flags `-s -r fex --durations=0` |
| `PYTEST_ISOLATED` | [Makefile:10]() | Isolated pytest with `-n auto --dist=loadscope` for parallel execution |
| `POETRY_DIRS` | [Makefile:11-15]() | All directories containing `pyproject.toml` (excluding `dist/`) |
| `CONDA_BUILD_DIRS` | [Makefile:16-19]() | All directories containing `meta.yaml` for conda builds |

**Sources:** [Makefile:1-21](), [Makefile:7-19]()

### Build System Architecture

```mermaid
graph TB
    make_build["make build<br/>[Makefile:312-326]"]
    make_lock["make lock<br/>[Makefile:101-105]"]
    make_clean["make clean<br/>[Makefile:300-309]"]
    make_zip["make zip-wheels<br/>[Makefile:337-338]"]
    make_conda["conda-build<br/>[Makefile:113-117]"]
    
    poetry_build["poetry build -o $(REPO_ROOT)/dist/$$pkg_name/"]
    poetry_lock["poetry lock -C $$dir"]
    twine_upload["poetry run twine upload"]
    zip_wheels_sh["poetry run ./zip_wheels.sh"]
    conda_build_cmd["conda build $$dir -c https://conda.anaconda.org/sfe1ed40/"]
    
    POETRY_DIRS --> make_build
    POETRY_DIRS --> make_lock
    CONDA_BUILD_DIRS --> make_conda
    
    make_build --> poetry_build
    make_lock --> poetry_lock
    make_zip --> zip_wheels_sh
    make_conda --> conda_build_cmd
    
    poetry_build --> dist_trulens["dist/trulens/*.whl"]
    poetry_build --> dist_core["dist/trulens-core/*.whl"]
    poetry_build --> dist_feedback["dist/trulens-feedback/*.whl"]
    poetry_build --> dist_apps["dist/trulens-apps-*/*.whl"]
    
    zip_wheels_sh --> stage_zips["src/core/trulens/data/snowflake_stage_zips/*.zip"]
    
    make_clean --> git_clean["git clean -fxd"]
```

**Sources:** [Makefile:101-338](), [pyproject.toml:1-160]()

## Package Structure

TruLens is organized as multiple packages under a monorepo. The meta-package `trulens` provides a convenient way to install all components, while individual packages can be installed separately for minimal deployments.

### Package Dependency Hierarchy

```mermaid
graph TB
    Meta["trulens<br/>(Meta Package)"]
    
    subgraph "Core Packages"
        Core["trulens-core"]
        Feedback["trulens-feedback"]
        Dashboard["trulens-dashboard"]
        OtelSem["trulens-otel-semconv"]
    end
    
    subgraph "Framework Integrations"
        LC["trulens-apps-langchain"]
        LI["trulens-apps-llamaindex"]
        LG["trulens-apps-langgraph"]
        Nemo["trulens-apps-nemo"]
    end
    
    subgraph "Provider Integrations"
        OpenAI["trulens-providers-openai"]
        Cortex["trulens-providers-cortex"]
        Bedrock["trulens-providers-bedrock"]
        HF["trulens-providers-huggingface"]
        LiteLLM["trulens-providers-litellm"]
        LCProv["trulens-providers-langchain"]
    end
    
    subgraph "Data Connectors"
        Snowflake["trulens-connectors-snowflake"]
    end
    
    Meta --> Core
    Meta --> Feedback
    Meta --> Dashboard
    Meta --> OtelSem
    
    Core --> OtelSem
    Feedback --> Core
    Dashboard --> Core
    
    LC --> Core
    LI --> Core
    LI --> LC
    LG --> Core
    LG --> LC
    Nemo --> Core
    Nemo --> LC
    
    OpenAI --> Core
    OpenAI --> Feedback
    Cortex --> Core
    Cortex --> Feedback
    Bedrock --> Core
    Bedrock --> Feedback
    HF --> Core
    HF --> Feedback
    LiteLLM --> Core
    LiteLLM --> Feedback
    LCProv --> Core
    LCProv --> Feedback
    
    Snowflake --> Core
```

**Sources:** [pyproject.toml:16-103](), [src/core/pyproject.toml:1-68](), [src/apps/langchain/pyproject.toml:1-43](), [src/apps/llamaindex/pyproject.toml:1-43]()

### Package Locations and Configuration

| Package | Path | `pyproject.toml` | Purpose |
|---------|------|------------------|---------|
| `trulens` | `.` | [pyproject.toml:7-38]() | Meta-package that installs all components |
| `trulens-core` | `src/core/` | [src/core/pyproject.toml:7-68]() | Foundation: instrumentation, database, OTEL |
| `trulens-feedback` | `src/feedback/` | [src/feedback/pyproject.toml:7-41]() | Evaluation functions and feedback system |
| `trulens-dashboard` | `src/dashboard/` | [src/dashboard/pyproject.toml:7-51]() | Streamlit UI and visualization |
| `trulens-otel-semconv` | `src/otel/semconv/` | N/A | OpenTelemetry semantic conventions |
| `trulens-apps-langchain` | `src/apps/langchain/` | [src/apps/langchain/pyproject.toml:7-38]() | LangChain integration |
| `trulens-apps-llamaindex` | `src/apps/llamaindex/` | [src/apps/llamaindex/pyproject.toml:7-43]() | LlamaIndex integration |
| `trulens-apps-langgraph` | `src/apps/langgraph/` | N/A | LangGraph integration |
| `trulens-apps-nemo` | `src/apps/nemo/` | [src/apps/nemo/pyproject.toml:7-43]() | NeMo Guardrails integration |
| `trulens-providers-openai` | `src/providers/openai/` | [src/providers/openai/pyproject.toml:7-39]() | OpenAI provider |
| `trulens-providers-cortex` | `src/providers/cortex/` | [src/providers/cortex/pyproject.toml:7-41]() | Snowflake Cortex provider |
| `trulens-providers-bedrock` | `src/providers/bedrock/` | [src/providers/bedrock/pyproject.toml:7-39]() | AWS Bedrock provider |
| `trulens-providers-huggingface` | `src/providers/huggingface/` | [src/providers/huggingface/pyproject.toml:7-43]() | HuggingFace provider |
| `trulens-providers-litellm` | `src/providers/litellm/` | [src/providers/litellm/pyproject.toml:7-38]() | LiteLLM provider |
| `trulens-providers-langchain` | `src/providers/langchain/` | [src/providers/langchain/pyproject.toml:7-38]() | LangChain provider |
| `trulens-connectors-snowflake` | `src/connectors/snowflake/` | [src/connectors/snowflake/pyproject.toml:7-43]() | Snowflake connector |

**Sources:** [Makefile:11-19](), [pyproject.toml:71-103]()

## Dependency Management

### Poetry Workspace Configuration

TruLens uses Poetry with a monorepo workspace structure. The root `pyproject.toml` defines dependency groups for development, while each sub-package has its own `pyproject.toml` defining its specific dependencies.

**Poetry Path Dependency with `develop=true`**

Poetry's path dependencies with `develop=true` create **editable installations** (similar to `pip install -e`). This means:
- Changes to source files immediately reflect without reinstalling
- The package is symlinked into the environment rather than copied
- Ideal for monorepo development where packages depend on each other
- Equivalent to `pip install -e ./src/core` but managed by Poetry

**Format:**
```toml
trulens-core = { path = "src/core", develop = true }
```

When `poetry install` runs, it creates a symlink from the virtual environment's `site-packages` to the actual source directory, enabling live code updates during development.

**Sources:** [pyproject.toml:71-103]()

**Poetry Dependency Groups and Path Dependencies**

```mermaid
graph TB
    root_pyproject["./pyproject.toml<br/>[tool.poetry.group.*]"]
    
    subgraph "Development Groups [pyproject.toml:40-103]"
        dev["[tool.poetry.group.dev.dependencies]<br/>pre-commit, ruff, mypy, build, twine"]
        docs["[tool.poetry.group.docs.dependencies]<br/>mkdocs, mkdocstrings-python"]
        apps["[tool.poetry.group.apps.dependencies]<br/>path deps with develop=true"]
        providers["[tool.poetry.group.providers.dependencies]<br/>path deps with develop=true"]
        connectors["[tool.poetry.group.connectors.dependencies]<br/>path deps with develop=true"]
        required["[tool.poetry.group.required.dependencies]<br/>path deps with develop=true"]
    end
    
    root_pyproject --> dev
    root_pyproject --> docs
    root_pyproject --> apps
    root_pyproject --> providers
    root_pyproject --> connectors
    root_pyproject --> required
    
    apps --> apps_lc["trulens-apps-langchain = { path = 'src/apps/langchain', develop = true }"]
    apps --> apps_lg["trulens-apps-langgraph = { path = 'src/apps/langgraph', develop = true }"]
    apps --> apps_li["trulens-apps-llamaindex = { path = 'src/apps/llamaindex', develop = true }"]
    
    providers --> prov_openai["trulens-providers-openai = { path = 'src/providers/openai', develop = true }"]
    providers --> prov_cortex["trulens-providers-cortex = { path = 'src/providers/cortex', develop = true, python = '<3.13' }"]
    
    connectors --> conn_sf["trulens-connectors-snowflake = { path = 'src/connectors/snowflake', develop = true, python = '<3.13' }"]
    
    required --> req_core["trulens-core = { path = 'src/core', develop = true }"]
    required --> req_fb["trulens-feedback = { path = 'src/feedback', develop = true }"]
    required --> req_dash["trulens-dashboard = { path = 'src/dashboard', develop = true }"]
```

**Root-level Dependency Groups:**

| Group | Lines | Purpose | Install Command |
|-------|-------|---------|-----------------|
| `dev` | [pyproject.toml:43-51]() | `pre-commit`, `ruff`, `mypy`, `build`, `twine`, `codespell` | `poetry install --with dev` |
| `docs` | [pyproject.toml:53-69]() | `mkdocs>=1.6`, `mkdocstrings-python`, `mkdocs-material`, `mkdocs-jupyter` | `poetry install --with docs` |
| `apps` | [pyproject.toml:71-77]() | Path dependencies to `src/apps/*` with `develop=true` | `poetry install --with apps` |
| `providers` | [pyproject.toml:79-86]() | Path dependencies to `src/providers/*` with `develop=true` | `poetry install --with providers` |
| `connectors` | [pyproject.toml:88-89]() | Path dependencies to `src/connectors/*` with `develop=true` | `poetry install --with connectors` |
| `snowflake` | [pyproject.toml:91-92]() | Same as `connectors` (Snowflake-specific) | `poetry install --with snowflake` |
| `required` | [pyproject.toml:97-103]() | Core packages in develop mode | `poetry install --with required` |

**Path Dependency Format:**

All sub-packages use Poetry's path dependency syntax with `develop=true`:
```toml
trulens-core = { path = "src/core", develop = true }
```

This creates **editable installs** where changes to source files immediately reflect without reinstall.

**Sources:** [pyproject.toml:40-103](), [pyproject.toml:71-92](), [pyproject.toml:97-103]()

### Core Dependencies

The `trulens-core` package at [src/core/pyproject.toml]() defines foundational dependencies required by all other packages.

**trulens-core Dependency Graph**

```mermaid
graph LR
    Core["trulens-core<br/>[src/core/pyproject.toml:29-50]"]
    
    subgraph "Observability [lines 32-34]"
        OTEL_API["opentelemetry-api>=1.23.0"]
        OTEL_SDK["opentelemetry-sdk>=1.23.0"]
        OTEL_Proto["opentelemetry-proto>=1.23.0"]
        OtelSem["trulens-otel-semconv^2.0.0"]
    end
    
    subgraph "Data & Schema [lines 36-42]"
        Pydantic["pydantic^2.4.2"]
        SQLAlchemy["sqlalchemy^2.0"]
        Alembic["alembic^1.8.1"]
        Pandas["pandas>=1.0.0"]
        Numpy["numpy>=1.23.0"]
    end
    
    subgraph "Utilities [lines 36-49]"
        Rich["rich^13.6.0"]
        Dill["dill^0.3.8"]
        Munch["munch^2.5.0"]
        Requests["requests^2.31"]
        NestAsync["nest-asyncio^1.5"]
        Dotenv["python-dotenv>=0.21,<2.0"]
        Packaging["packaging>=23.0"]
        Wrapt["wrapt>=1.17.0"]
    end
    
    Core --> OTEL_API
    Core --> OTEL_SDK
    Core --> OTEL_Proto
    Core --> OtelSem
    Core --> Pydantic
    Core --> SQLAlchemy
    Core --> Alembic
    Core --> Pandas
    Core --> Numpy
    Core --> Rich
    Core --> Dill
    Core --> Munch
    Core --> Requests
    Core --> NestAsync
    Core --> Dotenv
    Core --> Packaging
    Core --> Wrapt
```

**Critical Dependencies:**

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `opentelemetry-api` | `>=1.23.0` | OTEL API for instrumentation |
| `opentelemetry-sdk` | `>=1.23.0` | OTEL SDK for span processing |
| `opentelemetry-proto` | `>=1.23.0` | OTEL protobuf definitions |
| `trulens-otel-semconv` | `^2.0.0` | TruLens-specific semantic conventions ([SpanAttributes][src/otel/semconv/trulens/otel/semconv/trace.py]) |
| `pydantic` | `^2.4.2` | Data validation (v2 API required) |
| `sqlalchemy` | `^2.0` | ORM for database operations |
| `alembic` | `^1.8.1` | Database migrations |
| `wrapt` | `>=1.17.0` | Function wrapping for `@instrument` decorator |

**Sources:** [src/core/pyproject.toml:29-50]()

### Dependency Locking

Dependencies are locked using Poetry's lock file mechanism. The `poetry.lock` file at the root level is a comprehensive lock that includes all dependencies for all packages and all optional groups.

**Poetry Lock File Workflow**

```mermaid
graph TB
    subgraph "Source Files"
        root_pyproject["./pyproject.toml<br/>[tool.poetry.dependencies]<br/>[tool.poetry.group.*.dependencies]"]
        core_pyproject["./src/core/pyproject.toml<br/>[tool.poetry.dependencies]"]
        apps_pyproject["./src/apps/*/pyproject.toml"]
        providers_pyproject["./src/providers/*/pyproject.toml"]
    end
    
    subgraph "Lock Resolution"
        poetry_lock_cmd["poetry lock -C <dir>"]
        resolver["Poetry Dependency Resolver<br/>Resolves version constraints<br/>Fetches package metadata from PyPI"]
    end
    
    subgraph "Lock Files"
        root_lock["./poetry.lock<br/>~38k lines<br/>All packages + all groups"]
        package_locks["./src/*/poetry.lock<br/>(individual package locks)"]
    end
    
    subgraph "Lock File Contents"
        pkg_entry["[[package]]<br/>name, version, description, python-versions"]
        files["files = [{file, hash}]"]
        deps["[package.dependencies]<br/>Pinned versions"]
        source["[package.source]<br/>type, url, reference"]
    end
    
    root_pyproject --> poetry_lock_cmd
    core_pyproject --> poetry_lock_cmd
    apps_pyproject --> poetry_lock_cmd
    providers_pyproject --> poetry_lock_cmd
    
    poetry_lock_cmd --> resolver
    resolver --> root_lock
    resolver --> package_locks
    
    root_lock --> pkg_entry
    pkg_entry --> files
    pkg_entry --> deps
    pkg_entry --> source
```

**Locking all packages:**
```bash
make lock
```

**Implementation at [Makefile:101-105]():**

```makefile
lock: $(POETRY_DIRS)
    for dir in $(POETRY_DIRS); do \
        echo "Creating lockfile for $$dir/pyproject.toml"; \
        poetry lock -C $$dir; \
    done
```

This target:
1. Iterates through all discovered `POETRY_DIRS` (packages with `pyproject.toml`)
2. Runs `poetry lock -C <dir>` for each package
3. Updates or creates `poetry.lock` files at each package level
4. Resolves version constraints against PyPI and computes dependency graph
5. Records exact versions with SHA256 hashes for reproducibility

**Lock File Structure:**

The root `poetry.lock` file is comprehensive, containing:
- **Package metadata**: name, version, description, python-versions ([poetry.lock:3-17]())
- **File hashes**: SHA256 checksums for wheel and source distributions ([poetry.lock:9-12]())
- **Dependencies**: Pinned versions of each package's dependencies ([poetry.lock:30-49]())
- **Source information**: PyPI URL and reference name ([poetry.lock:14-17]())
- **Platform variants**: Different wheels for different Python versions and platforms

**Example lock entry for `aiohttp` package:**

| Field | Value | Line Reference |
|-------|-------|----------------|
| name | `aiohttp` | [poetry.lock:66]() |
| version | `3.13.1` | [poetry.lock:67]() |
| python-versions | `>=3.9` | [poetry.lock:69]() |
| files | 47 platform-specific wheels with SHA256 | [poetry.lock:71-191]() |
| dependencies | `aiohappyeyeballs>=2.5.0`, `aiosignal>=1.4.0`, etc | [poetry.lock:194-202]() |

The lock file ensures reproducible builds across development, CI, and production environments by pinning exact versions and verifying file integrity via hashes.

**Sources:** [Makefile:101-105](), [poetry.lock:1-200]()

## Build Process

### Build Workflow Overview

```mermaid
graph TB
    Start["Start Build"]
    Clean["make clean<br/>(Optional)"]
    Build["make build"]
    ZipWheels["make zip-wheels"]
    RebuildWithZips["make build<br/>(Second pass)"]
    Install["make install-wheels<br/>OR<br/>make upload-all"]
    
    Start --> Clean
    Clean --> Build
    Build --> ZipWheels
    ZipWheels --> RebuildWithZips
    RebuildWithZips --> Install
    
    subgraph "Build Targets"
        BuildCore["Build trulens-core"]
        BuildFeedback["Build trulens-feedback"]
        BuildDashboard["Build trulens-dashboard"]
        BuildApps["Build trulens-apps-*"]
        BuildProviders["Build trulens-providers-*"]
        BuildConnectors["Build trulens-connectors-*"]
        BuildMeta["Build trulens"]
    end
    
    Build --> BuildCore
    Build --> BuildFeedback
    Build --> BuildDashboard
    Build --> BuildApps
    Build --> BuildProviders
    Build --> BuildConnectors
    Build --> BuildMeta
```

**Sources:** [Makefile:295-334]()

### Building Wheels

The `build` target at [Makefile:312]() builds distribution wheels for all packages:

```bash
make build
```

**Package Name Derivation Algorithm**

```mermaid
graph TB
    for_loop["for dir in $(POETRY_DIRS)"]
    pushd["pushd $$dir"]
    check_root{"$$dir == '.'?"}
    
    root_name["pkg_name=trulens"]
    derive_name["pkg_path=$${dir#./src/}<br/>pkg_name=trulens-$${pkg_path//\\//-}"]
    
    poetry_build["poetry build -o $(REPO_ROOT)/dist/$$pkg_name/"]
    rm_venv["rm -rf .venv"]
    popd["popd"]
    
    for_loop --> pushd
    pushd --> check_root
    check_root -->|Yes| root_name
    check_root -->|No| derive_name
    
    root_name --> poetry_build
    derive_name --> poetry_build
    
    poetry_build --> rm_venv
    rm_venv --> popd
    
    subgraph "Example Transformations"
        ex1[". → trulens"]
        ex2["./src/core → trulens-core"]
        ex3["./src/apps/langchain → trulens-apps-langchain"]
        ex4["./src/providers/openai → trulens-providers-openai"]
        ex5["./src/connectors/snowflake → trulens-connectors-snowflake"]
    end
```

**Build Target Implementation:**

The `build` target at [Makefile:312-326]() iterates through `$(POETRY_DIRS)` and applies name transformation:

```makefile
build: $(POETRY_DIRS)
	for dir in $(POETRY_DIRS); do \
		echo "Building $$dir"; \
		pushd $$dir; \
		if [[ "$$dir" == "." ]]; then \
			pkg_name=trulens; \
		else \
			pkg_path=$${dir#./src/}; \
			pkg_name=trulens-$${pkg_path//\//-}; \
		fi; \
		echo $$pkg_name; \
		poetry build -o $(REPO_ROOT)/dist/$$pkg_name/; \
		rm -rf .venv; \
		popd; \
	done
```

**Build Process Steps:**

1. `pushd $$dir` - Change to package directory
2. Derive `pkg_name`:
   - Root (`.`) → `trulens`
   - Sub-package → Strip `./src/`, replace `/` with `-`, prepend `trulens-`
3. `poetry build -o $(REPO_ROOT)/dist/$$pkg_name/` - Build wheel to centralized `dist/` directory
4. `rm -rf .venv` - Clean up Poetry's temporary virtual environment
5. `popd` - Return to repository root

**Output Structure:**
```
dist/
├── trulens/
│   ├── trulens-2.6.0-py3-none-any.whl
│   └── trulens-2.6.0.tar.gz
├── trulens-core/
│   ├── trulens_core-2.6.0-py3-none-any.whl
│   └── trulens_core-2.6.0.tar.gz
├── trulens-apps-langchain/
│   └── trulens_apps_langchain-2.6.0-py3-none-any.whl
└── ...
```

**Sources:** [Makefile:11-15](), [Makefile:312-326]()

### Snowflake-Specific Wheel Packaging

For Snowflake integration, TruLens packages wheels as zip files that can be uploaded to Snowflake stages for server-side evaluation. This requires a special two-pass build process:

**Build workflow:**

```mermaid
graph TB
    Clean["rm -rf ./dist<br/>rm -rf snowflake_stage_zips"]
    Build1["make build<br/>(first pass)"]
    ZipWheels["make zip-wheels<br/>(poetry run ./zip_wheels.sh)"]
    Build2["make build<br/>(second pass)"]
    Deploy["Snowflake connector includes<br/>zipped wheels in package"]
    
    Clean --> Build1
    Build1 --> ZipWheels
    ZipWheels --> Build2
    Build2 --> Deploy
    
    subgraph "Automated Target"
        BuildWithZip["make build-with-zip-wheels"]
    end
    
    BuildWithZip -.includes all steps.-> Clean
```

**Step-by-step process:**

1. **Build initial wheels:**
   ```bash
   make build
   ```
   Creates wheel files in `dist/` for all packages.

2. **Create zipped wheels:**
   ```bash
   make zip-wheels
   ```
   - Runs `poetry run ./zip_wheels.sh` script
   - Creates zip archives from wheels
   - Stores zips in `src/core/trulens/data/snowflake_stage_zips/`

3. **Rebuild with embedded zips:**
   ```bash
   make build
   ```
   - The second build includes the zipped wheels in `trulens-connectors-snowflake`
   - The connector package embeds these as package data

**Automated workflow:**
```bash
make build-with-zip-wheels
```

This target automates the complete process:
```makefile
build-with-zip-wheels:
	rm -rf ./dist \
		&& rm -rf ./src/core/trulens/data/snowflake_stage_zips \
		&& make build \
		&& make zip-wheels \
		&& make build \
		&& make env
```

**Package data inclusion:**

The `trulens-connectors-snowflake` package explicitly includes zip files in its package manifest:

```toml
include = [
    { path = "trulens/data/snowflake_stage_zips/*.zip", format = ["sdist", "wheel"] },
]
```

This ensures zipped wheels are distributed with the connector package and available for upload to Snowflake stages during server-side evaluation setup.

**Gitignore configuration:**

The zipped wheels directory is excluded from version control but preserved in the data directory:

```
# Staged artifacts for snowflake connector
!src/connectors/snowflake/trulens/data
src/connectors/snowflake/trulens/data/snowflake_stage_zips
```

**Sources:** [Makefile:328-338](), [src/connectors/snowflake/pyproject.toml:19-24]()

### Building Documentation

Documentation is built using MkDocs with the `docs` target at [Makefile:137-140]():

```bash
make docs
```

**Implementation:**
```makefile
docs: env-docs $(shell find docs -type f) mkdocs.yml
	poetry run mkdocs build --clean
	rm -Rf site/overrides
```

This target:
1. Depends on `env-docs` to install documentation dependencies
2. Watches all files in `docs/` directory and `mkdocs.yml`
3. Runs `poetry run mkdocs build --clean` to build documentation
4. Removes `site/overrides` directory
5. Outputs to `site/` directory

**Development server targets:**

To serve documentation locally for development:
```bash
make docs-serve           # Standard serve on 127.0.0.1:8000
make docs-serve-debug     # With verbose output
make docs-serve-dirty     # With dirty mode (faster but may break refs)
```

**Publishing documentation:**
```bash
make docs-upload
```

The `docs-upload` target [Makefile:155-157]() runs:
1. `poetry run ggshield secret scan repo ./docs` - Scans for secrets in docs
2. `poetry run mkdocs gh-deploy` - Deploys to GitHub Pages

**Documentation dependencies:**

The `env-docs` target installs mkdocs plugins defined in [pyproject.toml:53-69]():
- `mkdocs` (>=1.6)
- `mkdocstrings-python` for API documentation
- `mkdocs-material` for Material theme
- `mkdocs-jupyter` for notebook rendering
- Additional plugins for markdown processing

**Sources:** [Makefile:137-157](), [pyproject.toml:53-69]()

## Test Environment Setup

TruLens defines multiple test environment targets for different testing scenarios:

### Test Environment Targets

| Target | Dependencies | Purpose | Make Command |
|--------|--------------|---------|--------------|
| `env-tests-basic` | Required packages only + pytest | Basic unit tests | [Makefile:64-66]() |
| `env-tests-optional` | Basic + optional packages (chromadb, langchain, llama-index) | Optional feature tests | [Makefile:68-79]() |
| `env-tests-snowflake` | Optional + snowflake packages | Snowflake-specific tests | [Makefile:82-84]() |
| `env-tests-db` | Basic + database drivers (psycopg2, pymysql) | Database compatibility tests | [Makefile:86-90]() |
| `env-tests-notebook` | Optional + notebook tools | Notebook execution tests | [Makefile:92-97]() |

**Example: Setting up optional test environment:**
```bash
make env-tests-optional
```

**Implementation:**

```makefile
env-tests-optional: env env-tests
	# NOTE: Excluding nemo group due to langchain 1.x incompatibility
	# nemoguardrails requires langchain<0.4.0, but langgraph requires langchain>=1.0.0
	# Install nemo separately with: poetry install --with nemo (requires langchain<1.0)
	poetry install --with apps,providers --without nemo
	poetry run pip install --no-cache-dir \
		chromadb \
	 	faiss-cpu \
		"langchain-openai>=0.2.0" \
		llama-index-embeddings-huggingface \
		llama-index-embeddings-openai \
		unstructured
```
</thinking>

This target:
1. First ensures base environment (`env`) and test tools (`env-tests`) are installed
2. Installs optional dependencies needed for testing framework integrations:
   - `chromadb`: Vector database support
   - `faiss-cpu`: Facebook's similarity search library
   - `langchain-openai`: LangChain with OpenAI support (version >= 0.2.0)
   - `llama-index-embeddings-*`: LlamaIndex integration support
   - `unstructured`: Document parsing support
3. Excludes the `nemo` group due to LangChain 1.x incompatibility (nemoguardrails requires langchain<0.4.0)

This target:
1. First ensures base environment (`env`) and test tools (`env-tests`) are installed
2. Installs optional dependencies needed for testing framework integrations:
   - `chromadb`: Vector database support
   - `faiss-cpu`: Facebook's similarity search library
   - `langchain-core`, `langchain-openai`: LangChain framework support
   - `langgraph`: LangGraph integration support
   - `llama-index-embeddings-*`: LlamaIndex integration support
   - `unstructured`: Document parsing support

**Base test dependencies:**

The `env-tests` target installs core testing tools:

```makefile
env-tests:
	poetry run pip install --no-cache-dir \
		jsondiff \
		nbconvert \
		nbformat \
		pre-commit \
		pytest \
		pytest-azurepipelines \
		pytest-cov \
		pytest-subtests \
		pytest-xdist \
		ruff \
```

These provide pytest with coverage reporting, Azure Pipelines integration, subtest support, parallel execution with `pytest-xdist`, and code quality tools.

**Sources:** [Makefile:36-97](), specifically [Makefile:68-79]() for the optional environment

### Test Execution Patterns

Tests are organized by scope and dependency requirements using pytest markers. The Makefile provides parametric test targets:

```bash
# Run with basic dependencies only
make test-unit-basic

# Run with optional dependencies
make test-unit-optional

# Run with snowflake dependencies
make test-e2e-snowflake

# Run with all dependencies (stable subset)
make test-e2e-stable
```

**Pytest markers:**

Tests are marked in pytest configuration to control which tests run in which environments:

```python
markers = [
    "required_only: for tests that must be run only with required dependencies",
    "optional: for tests that must be run with optional dependencies",
    "snowflake: for tests that must be run with snowflake dependencies",
    "huggingface: for tests that must be run with huggingface dependencies",
]
```

These markers allow selective test execution based on available dependencies. The environment variable `TEST_OPTIONAL` controls whether optional tests run, and `SKIP_BASIC_TESTS` can be used to skip basic tests when running optional ones.

**OTEL Test Isolation:**

OTEL instrumentation tests (`test_otel*.py`) require process isolation due to async background threads in `opentelemetry.sdk.trace.export.BatchSpanProcessor`. The `test-unit` target at [Makefile:274-285]() detects `pytest-xdist` and runs OTEL tests with `--dist=loadscope`:

```makefile
test-unit:
	@if poetry run python -c "import xdist" 2>/dev/null; then \
		echo "✅ Running OTEL tests with pytest-xdist for process isolation..."; \
		$(PYTEST_ISOLATED) tests/unit/test_otel*.py; \
	else \
		echo "❌ ERROR: pytest-xdist not installed!"; \
		echo "OTEL tests WILL FAIL without process isolation."; \
		echo "Install with: poetry install --with dev"; \
		echo "Attempting to run anyway (expect failures)..."; \
		$(PYTEST) tests/unit/test_otel*.py; \
	fi
	$(PYTEST) tests/unit/test_*.py --ignore=tests/unit/test_otel*.py
```

Where `$(PYTEST_ISOLATED)` is defined at [Makefile:10]():
```makefile
PYTEST_ISOLATED := poetry run pytest --rootdir=. -s -r fex --durations=0 -n auto --dist=loadscope
```

**Test Environment Matrix Pattern:**

Pattern targets at [Makefile:248-267]() automatically configure test environments:

```makefile
test-%-basic: env-tests-basic
	make test-$*

test-%-optional: env-tests-optional
	SKIP_BASIC_TESTS=1 TEST_OPTIONAL=true make test-$*

test-%-snowflake: env-tests-snowflake
	SKIP_BASIC_TESTS=1 TEST_SNOWFLAKE=true make test-$*

test-%-stable: env-tests env-tests-optional env-tests-snowflake
	TEST_OPTIONAL=true TEST_SNOWFLAKE=true TEST_HUGGINGFACE=false make test-$*
```

**Environment Variables:**

| Variable | Purpose | Set By |
|----------|---------|--------|
| `TEST_OPTIONAL` | Enable optional integration tests | `test-%-optional`, `test-%-stable` |
| `TEST_SNOWFLAKE` | Enable Snowflake tests | `test-%-snowflake`, `test-%-stable` |
| `TEST_HUGGINGFACE` | Enable HuggingFace tests | `test-%-huggingface`, `test-%-all` |
| `SKIP_BASIC_TESTS` | Skip basic tests when running optional | `test-%-optional`, `test-%-snowflake` |

**Pytest Markers:**

Tests use markers defined at [pyproject.toml:145-150]():
```toml
markers = [
    "required_only: for tests that must be run only with required dependencies",
    "optional: for tests that must be run with optional dependencies",
    "snowflake: for tests that must be run with snowflake dependencies",
    "huggingface: for tests that must be run with huggingface dependencies",
]
```

**Sources:** [Makefile:9-10](), [Makefile:248-285](), [pyproject.toml:141-150]()

## Release Process

### Version Bumping

The `bump-version-%` pattern target at [Makefile:341-348]() bumps versions across all packages:

```bash
make bump-version-patch   # 2.5.3 → 2.5.4
make bump-version-minor   # 2.5.3 → 2.6.0
make bump-version-major   # 2.5.3 → 3.0.0
```

**Implementation:**
```makefile
bump-version-%: $(POETRY_DIRS)
	for dir in $(POETRY_DIRS); do \
		echo "Updating $$dir version"; \
		pushd $$dir; \
		poetry version $*; \
		popd; \
	done
```

This iterates through all `POETRY_DIRS` and runs `poetry version <level>` for each package.

**Updating Conda Metadata:**

After releasing to PyPI, Conda package metadata can be updated using:
```bash
make update-meta-yaml
```

This target at [Makefile:350-353]() runs `python update_meta_yaml.py` to fetch versions and SHA256 hashes from PyPI and update `meta.yaml` files for Conda builds.

### Publishing to PyPI

**Publishing a single package:**
```bash
TOKEN=<your-token> make upload-trulens-core
```

**Publishing all packages:**
```bash
TOKEN=<your-token> make upload-all
```

**Upload targets implementation:**

The `upload-%` pattern target at [Makefile:359-362]():
```makefile
upload-%: clean build
	make zip-wheels \
		&& make build \
		&& poetry run twine upload -u __token__ -p $(TOKEN) dist/$*/*
```

The `upload-all` target at [Makefile:364-368]():
```makefile
upload-all: clean build
	make zip-wheels \
		&& make build \
		&& poetry run twine upload --skip-existing -u __token__ -p $(TOKEN) dist/**/*.whl \
		&& poetry run twine upload --skip-existing -u __token__ -p $(TOKEN) dist/**/*.tar.gz
```

The upload process:
1. Cleans the repository (`clean` dependency)
2. Builds all wheels (`build` dependency)
3. Creates zipped wheels for Snowflake (`make zip-wheels`)
4. Rebuilds with embedded zips (second `make build`)
5. Uploads wheels to PyPI using `poetry run twine upload`

**Test PyPI uploads:**
```bash
TOKEN=<your-token> make upload-testpypi-all
```

Test PyPI targets at [Makefile:370-379]() use `-r testpypi` flag with twine.

**Important:** All upload targets automatically include the zip-wheels step to ensure Snowflake packages have embedded dependencies.

**Sources:** [Makefile:341-379]()

## Development Workflow

### Typical Development Iteration

```mermaid
graph TB
    Start["Clone Repository"]
    InstallEnv["make env"]
    InstallDev["make env-tests-optional"]
    Code["Edit Code"]
    Lint["make lint"]
    Format["make format"]
    Test["make test-unit-optional"]
    Build["make build"]
    
    Start --> InstallEnv
    InstallEnv --> InstallDev
    InstallDev --> Code
    Code --> Lint
    Lint --> Format
    Format --> Test
    Test --> Build
    Build --> Code
```

**Sources:** [Makefile:30-34](), [Makefile:119-131]()

### Pre-commit Hooks

TruLens uses pre-commit hooks for code quality:

```bash
# Install hooks
make precommit-hooks

# Run manually
make run-precommit
```

The pre-commit configuration runs:
- Ruff linter with auto-fix (`make lint`)
- Ruff formatter (`make format`)

**Sources:** [Makefile:127-131]()

### Code Quality Tools

**Linting:**
```bash
make lint
```
Runs `poetry run ruff check --fix` on the codebase using the configuration in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 80
extend-exclude = ["examples/expositional"]

[tool.ruff.format]
preview = true

[tool.ruff.lint]
preview = true
ignore = ["E731"]
extend-select = ["I", "E303"]

[tool.ruff.lint.isort]
force-single-line = true
force-sort-within-sections = true
single-line-exclusions = ["typing"]
known-first-party = ["src"]

[tool.ruff.lint.pydocstyle]
convention = "google"
```

**Formatting:**
```bash
make format
```
Runs `poetry run ruff format` with preview features enabled.

**Spell checking:**
```bash
make codespell
```
Uses `codespell` to check for common spelling errors:
```makefile
codespell:
	poetry run codespell -L tru * --skip "*.svg,*.js,*.yaml,*.jsonl,*.lock,*.css.map"
```

This skips binary files, JavaScript, YAML configs, lock files, and CSS maps while checking source code and documentation for typos.

**Sources:** [Makefile:119-169](), [pyproject.toml:109-139]()

## Conda Builds

TruLens supports building Conda packages for deployment to Snowflake's Conda channel. The conda build system provides an alternative distribution mechanism to PyPI, particularly for Snowflake's native Python environment.

**Conda Build Workflow**

```mermaid
graph TB
    subgraph "Discovery Phase"
        find_meta["find . -maxdepth 4 -name '*meta.yaml'"]
        CONDA_BUILD_DIRS["CONDA_BUILD_DIRS<br/>List of directories with meta.yaml"]
    end
    
    subgraph "Conda Meta Files"
        meta_core["conda/trulens-core/meta.yaml"]
        meta_feedback["conda/trulens-feedback/meta.yaml"]
        meta_dashboard["conda/trulens-dashboard/meta.yaml"]
        meta_other["conda/trulens-*/meta.yaml"]
    end
    
    subgraph "Build Process"
        conda_build_cmd["conda build <dir><br/>-c https://conda.anaconda.org/sfe1ed40/"]
        fetch_deps["Fetch dependencies<br/>from Snowflake conda channel"]
        create_package["Create .tar.bz2 conda package"]
    end
    
    subgraph "Meta.yaml Update"
        update_meta["make update-meta-yaml"]
        python_script["python update_meta_yaml.py"]
        fetch_pypi["Fetch version & SHA256 from PyPI"]
        write_meta["Update meta.yaml files<br/>with new versions"]
    end
    
    find_meta --> CONDA_BUILD_DIRS
    CONDA_BUILD_DIRS --> meta_core
    CONDA_BUILD_DIRS --> meta_feedback
    CONDA_BUILD_DIRS --> meta_dashboard
    CONDA_BUILD_DIRS --> meta_other
    
    meta_core --> conda_build_cmd
    meta_feedback --> conda_build_cmd
    conda_build_cmd --> fetch_deps
    fetch_deps --> create_package
    
    update_meta --> python_script
    python_script --> fetch_pypi
    fetch_pypi --> write_meta
    write_meta --> meta_core
```

**Testing conda builds:**
```bash
make conda-build
```

**Implementation at [Makefile:113-117]():**

```makefile
CONDA_BUILD_DIRS := $(shell find . \
	-maxdepth 4 \
	-name "*meta.yaml" \
	-exec dirname {} \;)

conda-build: $(CONDA_BUILD_DIRS)
	for dir in $(CONDA_BUILD_DIRS); do \
		echo "Testing conda build for $$dir/meta.yaml"; \
		conda build $$dir -c https://conda.anaconda.org/sfe1ed40/; \
	done
```

This target:
1. Auto-discovers all `meta.yaml` files in the repository (up to maxdepth 4) via [Makefile:16-19]()
2. Runs `conda build <dir> -c https://conda.anaconda.org/sfe1ed40/` for each package
3. Tests that packages can be built successfully against Snowflake's conda channel
4. Does **not** publish packages—only validates local builds

**Updating Conda metadata from PyPI:**

After releasing to PyPI, update conda `meta.yaml` files with new versions and SHA256 hashes:

```bash
make update-meta-yaml
```

**Implementation at [Makefile:350-353]():**

```makefile
update-meta-yaml:
	poetry run python update_meta_yaml.py
```

The `update_meta_yaml.py` script:
1. Reads current `meta.yaml` files
2. Fetches latest version and file hashes from PyPI
3. Updates `source.sha256` field with PyPI package SHA256
4. Updates version constraints in dependencies
5. Writes updated `meta.yaml` files back to disk

**Conda vs PyPI Package Names:**

| PyPI Package | Conda Package | Meta File Location |
|--------------|---------------|-------------------|
| `trulens-core` | `trulens-core` | `conda/trulens-core/meta.yaml` |
| `trulens-feedback` | `trulens-feedback` | `conda/trulens-feedback/meta.yaml` |
| `trulens-dashboard` | `trulens-dashboard` | `conda/trulens-dashboard/meta.yaml` |
| `trulens-apps-langchain` | `trulens-apps-langchain` | `conda/trulens-apps-langchain/meta.yaml` |

**Conda channel:** `https://conda.anaconda.org/sfe1ed40/` (Snowflake's internal conda channel)

**Note:** Publishing to conda channels is handled separately through Snowflake's internal distribution process, not via the Makefile.

**Sources:** [Makefile:16-19](), [Makefile:113-117](), [Makefile:350-353]()

## CI/CD Integration

The Jenkins pipeline at [tests/Jenkinsfile]() orchestrates automated testing and validation. The pipeline runs on Docker with Python 3.11 image and executes stages sequentially to avoid Poetry installation race conditions ([python-poetry/poetry#8159](https://github.com/python-poetry/poetry/issues/8159)).

### Pipeline Architecture

```mermaid
graph TB
    agent["agent { docker { image 'python:3.11' } }<br/>[Jenkinsfile:46-54]"]
    env["environment { POETRY_REQUESTS_TIMEOUT=120 }<br/>[Jenkinsfile:56-60]"]
    
    prepare["stage('prepare')<br/>[Jenkinsfile:68-107]"]
    e2e["stage('e2e')<br/>[Jenkinsfile:114-126]"]
    hf["stage('huggingface')<br/>[Jenkinsfile:129-140]"]
    notebook["stage('notebook')<br/>[Jenkinsfile:143-151]"]
    viewer["stage('record-viewer')<br/>[Jenkinsfile:154-193]"]
    
    subgraph "Prepare Commands"
        curl_poetry["curl -sSL https://install.python-poetry.org"]
        ln_poetry["ln -s /root/.local/bin/poetry /usr/local/bin/poetry"]
        poetry_config["poetry config requests.max-retries 3<br/>poetry config virtualenvs.create false"]
        pip_upgrade["poetry run pip install pip==24.1.2"]
        install_node["apt-get install -y nodejs npm"]
        poetry_dev["poetry install --only dev --sync"]
        run_precommit["make run-precommit"]
        build_zip["make build-with-zip-wheels"]
        ipykernel["poetry run python -m ipykernel install --name trulens-llm"]
    end
    
    subgraph "Test Commands"
        test_e2e["make test-e2e-stable"]
        test_hf["make test-e2e-huggingface"]
        test_nb["make test-notebook-stable"]
        build_otel["make build-record-viewer-otel"]
        test_otel["make test-record-viewer-otel"]
        playwright["npx playwright install --with-deps chromium"]
        storybook["npm run build-storybook && ./test-wrapper.sh"]
    end
    
    agent --> env
    env --> prepare
    
    prepare --> curl_poetry
    curl_poetry --> ln_poetry
    ln_poetry --> poetry_config
    poetry_config --> pip_upgrade
    pip_upgrade --> install_node
    install_node --> poetry_dev
    poetry_dev --> run_precommit
    run_precommit --> build_zip
    build_zip --> ipykernel
    
    ipykernel --> e2e
    e2e --> test_e2e
    
    e2e --> hf
    hf --> test_hf
    
    hf --> notebook
    notebook --> test_nb
    
    notebook --> viewer
    viewer --> build_otel
    build_otel --> test_otel
    test_otel --> playwright
    playwright --> storybook
```

**Sources:** [tests/Jenkinsfile:46-197]()

### Stage Details

**1. Prepare Stage [tests/Jenkinsfile:68-107]():**

Command sequence:
```groovy
sh 'curl -sSL https://install.python-poetry.org | python3 -'
sh 'ln -s /root/.local/bin/poetry /usr/local/bin/poetry'
sh 'poetry config requests.max-retries 3'
sh 'poetry config virtualenvs.create false'
sh 'poetry run pip install pip==24.1.2'
sh 'apt-get update && apt-get install -y nodejs npm'
sh 'poetry install --only dev --sync'
sh 'make run-precommit'
sh 'apt-get install -y zip unzip'
sh 'make build-with-zip-wheels'
sh 'poetry run pip install ipykernel'
sh 'poetry run python -m ipykernel install --name trulens-llm --display-name trulens-llm --sys-prefix'
```

Key operations:
- Poetry installation from `install.python-poetry.org`
- Poetry configuration: `virtualenvs.create false` to use system Python
- Node.js/npm installation for React component building
- `--sync` flag on `poetry install` removes packages not in lock file
- `make build-with-zip-wheels` creates wheel archives for Snowflake staging
- IPykernel registration for notebook tests

**2. E2E Stage [tests/Jenkinsfile:114-126]():**

```groovy
catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
    withVault(vault_settings) {
        sh 'make test-e2e-stable'
    }
}
```

- Runs `make test-e2e-stable` (equivalent to `make test-e2e` with `TEST_OPTIONAL=true TEST_SNOWFLAKE=true TEST_HUGGINGFACE=false`)
- `catchError` allows pipeline to continue if tests fail
- `withVault` injects credentials from HashiCorp Vault

**3. HuggingFace Stage [tests/Jenkinsfile:129-140]():**

```groovy
catchError(buildResult: 'UNSTABLE', stageResult: 'UNSTABLE') {
    withVault(vault_settings) {
        sh 'make test-e2e-huggingface'
    }
}
```

- Runs `make test-e2e-huggingface`
- Marked as `UNSTABLE` (not `FAILURE`) due to HuggingFace API rate limiting
- Tests may fail intermittently due to external API reliability

**4. Notebook Stage [tests/Jenkinsfile:143-151]():**

```groovy
withVault(vault_settings) {
    sh 'make test-notebook-stable'
}
```

- Executes notebooks using registered `trulens-llm` kernel
- Uses `make test-notebook-stable` which runs `make test-notebook` with `TEST_OPTIONAL=true TEST_SNOWFLAKE=true`

**5. Record Viewer Stage [tests/Jenkinsfile:154-193]():**

Conditional execution based on React component changes:
```groovy
when {
    expression {
        reactComponentsUpdated()
    }
}
```

Where `reactComponentsUpdated()` at [tests/Jenkinsfile:31-43]() checks:
```groovy
def changedFiles = sh(
    script: 'git diff --name-only origin/main HEAD | grep -E "^src/dashboard/react_components/" | wc -l',
    returnStdout: true
).trim() as Integer
return changedFiles > 0
```

Build and test sequence:
```groovy
sh 'make build-record-viewer-otel'
catchError { sh 'make test-record-viewer-otel' }
catchError {
    sh 'cd src/dashboard/react_components/record_viewer_otel'
    sh 'npm i'
    sh 'npx playwright install --with-deps chromium'
    sh 'npm run build-storybook'
    sh './test-wrapper.sh'
}
```

Post-stage archival:
```groovy
archiveArtifacts allowEmptyArchive: true, artifacts: '**/react_components/**/*.png'
```

**Sources:** [tests/Jenkinsfile:68-193](), [tests/Jenkinsfile:31-43]()

### Vault Integration

The pipeline uses HashiCorp Vault for secure credential management. The `vault_settings` configuration at [tests/Jenkinsfile:1-29]():

```groovy
def vault_settings = [
    vaultSecrets: [
        [
            path: 'ml-platform/snowml/e2etests-trulens-jenkins-credentials',
            secretValues: [
                [envVar: 'OPENAI_API_KEY', vaultKey: 'OPENAI_API_KEY'],
                [envVar: 'HUGGINGFACEHUB_API_TOKEN', vaultKey: 'HUGGINGFACEHUB_API_TOKEN'],
                [envVar: 'HUGGINGFACE_API_KEY', vaultKey: 'HUGGINGFACE_API_KEY'],
                [envVar: 'AZURE_OPENAI_API_KEY', vaultKey: 'AZURE_OPENAI_API_KEY'],
                [envVar: 'AZURE_OPENAI_DEPLOYMENT', vaultKey: 'AZURE_OPENAI_DEPLOYMENT'],
                [envVar: 'AZURE_OPENAI_ENDPOINT', vaultKey: 'AZURE_OPENAI_ENDPOINT'],
                [envVar: 'OPENAI_API_VERSION', vaultKey: 'OPENAI_API_VERSION'],
                [envVar: 'PINECONE_API_KEY', vaultKey: 'PINECONE_API_KEY'],
                [envVar: 'PINECONE_ENV', vaultKey: 'PINECONE_ENV'],
                [envVar: 'SNOWFLAKE_ACCOUNT', vaultKey: 'SNOWFLAKE_ACCOUNT'],
                [envVar: 'SNOWFLAKE_DATABASE', vaultKey: 'SNOWFLAKE_DATABASE'],
                [envVar: 'SNOWFLAKE_ROLE', vaultKey: 'SNOWFLAKE_ROLE'],
                [envVar: 'SNOWFLAKE_SCHEMA', vaultKey: 'SNOWFLAKE_SCHEMA'],
                [envVar: 'SNOWFLAKE_USER', vaultKey: 'SNOWFLAKE_USER'],
                [envVar: 'SNOWFLAKE_USER_PASSWORD', vaultKey: 'SNOWFLAKE_USER_PASSWORD'],
                [envVar: 'SNOWFLAKE_WAREHOUSE', vaultKey: 'SNOWFLAKE_WAREHOUSE']
            ]
        ]
    ]
]
```

Credentials are injected into test stages using `withVault(vault_settings)` wrapper at [tests/Jenkinsfile:117](), [tests/Jenkinsfile:131](), [tests/Jenkinsfile:143](), and [tests/Jenkinsfile:161](). This provides:
- LLM API keys (OpenAI, HuggingFace)
- Azure OpenAI credentials
- Pinecone credentials
- Snowflake connection parameters

### Sequential Execution

As of PR#1904, stages run sequentially rather than in parallel to avoid Poetry installation race conditions (issue `python-poetry/poetry#8159`). The pipeline uses `catchError` wrapper to allow continuation even if individual stages fail, maintaining the ability to run all tests while handling failures gracefully.

**Pipeline configuration:**
- Agent: `docker { image 'python:3.11' }` [tests/Jenkinsfile:46-54]()
- Environment: `POETRY_REQUESTS_TIMEOUT=120` [tests/Jenkinsfile:56-60]()
- Options: `timestamps()`, `ansiColor('xterm')` [tests/Jenkinsfile:62-65]()

**Sources:** [tests/Jenkinsfile:1-197](), specifically [tests/Jenkinsfile:1-29]() for vault settings and [tests/Jenkinsfile:45-197]() for pipeline stages

### Build Artifacts and Gitignore

Build outputs that are excluded from version control:

| Pattern | Purpose |
|---------|---------|
| `dist/` | Wheel and source distributions |
| `build/` | Build intermediates |
| `*.egg-info/` | Package metadata |
| `*.whl` | Wheel files |
| `src/**/poetry.lock` | Sub-package lock files (only root lock is tracked) |
| `src/connectors/snowflake/trulens/data/snowflake_stage_zips` | Generated zip files for Snowflake |
| `site/` | Generated documentation |

**Note:** The complete `.gitignore` file excludes all build artifacts from version control to keep the repository clean.

**Sources:** [Makefile:299-309]()

## Dependency Version Constraints

TruLens uses careful version constraints to balance compatibility and stability:

### Python Version Support

All packages require Python `^3.9` (3.9 or later), with some exceptions:
- `trulens-apps-nemo`: `^3.9,<3.13` (not compatible with Python 3.13)
- `trulens-providers-cortex`: `^3.9,<3.13` (not compatible with Python 3.13)
- `trulens-connectors-snowflake`: `^3.9,<3.13` (not compatible with Python 3.13)

**Sources:** [src/core/pyproject.toml:30](), [src/apps/nemo/pyproject.toml:30](), [src/providers/cortex/pyproject.toml:30]()

### Key Version Constraints

| Dependency | Constraint | Reason |
|------------|------------|--------|
| `pydantic` | `^2.4.2` | v2 API required across all packages |
| `sqlalchemy` | `^2.0` | Modern ORM with better typing |
| `opentelemetry-*` | `>=1.23.0` | Minimum version for required features |
| `pandas` | `>=1.0.0` | Broad compatibility |
| `numpy` | `>=1.23.0` | Modern array protocol |
| `streamlit` | `^1.35` | Dashboard framework |

**Sources:** [src/core/pyproject.toml:29-50](), [src/dashboard/pyproject.toml:29-41]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure_pipelines/README.md](.azure_pipelines/README.md)
- [.azure_pipelines/ci-docs-pr.yaml](.azure_pipelines/ci-docs-pr.yaml)
- [.azure_pipelines/ci-eval-pr.yaml](.azure_pipelines/ci-eval-pr.yaml)
- [Makefile](Makefile)
- [src/core/trulens/core/database/connector/default.py](src/core/trulens/core/database/connector/default.py)
- [src/core/trulens/core/database/exceptions.py](src/core/trulens/core/database/exceptions.py)
- [src/core/trulens/core/database/legacy/migration.py](src/core/trulens/core/database/legacy/migration.py)
- [tests/Jenkinsfile](tests/Jenkinsfile)
- [tests/e2e/golden/dummy.json](tests/e2e/golden/dummy.json)
- [tests/e2e/test_tru_session.py](tests/e2e/test_tru_session.py)

</details>



## Purpose and Scope

This document describes TruLens's testing infrastructure, including the pytest-based test framework, test organization patterns, environment management, golden file testing, and CI/CD integration. For information about the build system that supports testing, see [Build System and Dependencies](#7.1). For CI/CD pipeline specifics, see [CI/CD Pipelines](#7.3).

## Test Framework and Configuration

TruLens uses `pytest` as its primary testing framework, configured at the repository root with test markers and collection rules.

### Pytest Configuration

Command-line options control which test categories are executed:

| Option | Environment Variable | Purpose |
|--------|---------------------|---------|
| `--skip_basic_tests` | `SKIP_BASIC_TESTS` | Skip unmarked/basic tests |
| `--run_optional_tests` | `TEST_OPTIONAL` | Run tests marked `@pytest.mark.optional` |
| `--run_snowflake_tests` | `TEST_SNOWFLAKE` | Run tests marked `@pytest.mark.snowflake` |
| `--run_huggingface_tests` | `TEST_HUGGINGFACE` | Run tests marked `@pytest.mark.huggingface` |

### Test Markers

Tests are categorized using pytest markers, with mutual exclusivity enforced: a test can have at most one marker from `{required_only, optional, snowflake, huggingface}`.

**Test Marker System**

```mermaid
graph TB
    AllTests["All Tests"]
    
    AllTests --> RequiredOnly["@pytest.mark.required_only"]
    AllTests --> Unmarked["Unmarked Tests"]
    AllTests --> Optional["@pytest.mark.optional"]
    AllTests --> Snowflake["@pytest.mark.snowflake"]
    AllTests --> HuggingFace["@pytest.mark.huggingface"]
    
    RequiredOnly --> BasicEnv["make test-*-basic"]
    Unmarked --> BasicEnv
    Optional --> OptionalEnv["make test-*-optional"]
    Snowflake --> SnowflakeEnv["make test-*-snowflake"]
    HuggingFace --> HFEnv["make test-*-huggingface"]
```

**Sources:** [Makefile:236-256]()

## Test Case Base Classes

TruLens provides specialized test case base classes that extend Python's `unittest.TestCase` with domain-specific testing utilities.

### Class Hierarchy

**Test Case Class Hierarchy**

```mermaid
graph TB
    TestCase["unittest.TestCase"]
    
    TestCase --> WithJSONTestCase["WithJSONTestCase<br/>tests/test.py:190"]
    WithJSONTestCase --> TruTestCase["TruTestCase<br/>tests/test.py:492"]
    TruTestCase --> OtelTestCase["OtelTestCase<br/>tests/util/otel_test_case.py:24"]
    TruTestCase --> SnowflakeTestCase["SnowflakeTestCase<br/>(not shown in files)"]
    
    WithJSONTestCase -.->|"Provides"| JSONMethods["load_golden()<br/>write_golden()<br/>assertJSONEqual()<br/>assertGoldenJSONEqual()"]
    
    TruTestCase -.->|"Provides"| TruMethods["clear_TruSession_singleton()<br/>assertCollected()<br/>env_true()"]
    
    OtelTestCase -.->|"Provides"| OtelMethods["_get_events()<br/>_compare_events_to_golden_dataframe()<br/>_check_costs()"]
```

**Sources:** [tests/test.py:190-694](), [tests/util/otel_test_case.py:24-173]()

### WithJSONTestCase

Provides JSON comparison and golden file handling.

**Key Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `load_golden(golden_path)` | Load expected output from `.json`, `.yaml`, or `.csv` file | [tests/test.py:194-220]() |
| `write_golden(golden_path, data)` | Write actual output to golden file if `WRITE_GOLDEN` env var set | [tests/test.py:222-257]() |
| `writing_golden()` | Check if `WRITE_GOLDEN` environment variable is truthy | [tests/test.py:259-262]() |
| `assertJSONEqual(j1, j2, ...)` | Compare two JSON-like structures with tolerance for floats, skippable keys | [tests/test.py:334-489]() |
| `assertGoldenJSONEqual(actual, golden_path, ...)` | Compare actual output against golden file | [tests/test.py:264-332]() |

**Supported Data Types for Comparison:**
- JSON base types (`str`, `int`, `float`, `bytes`, `None`)
- Containers (`dict`, `list`)
- `datetime` objects
- `dataclasses`
- Pydantic models (v1 and v2)

**Sources:** [tests/test.py:190-490]()

### TruTestCase

Extends `WithJSONTestCase` with TruLens-specific utilities.

**Key Features:**

1. **Session Management**: Automatically clears `TruSession` singleton between tests via `setUp()` and `tearDown()` [tests/test.py:586-600]()

2. **Garbage Collection Testing**: `assertCollected(ref)` method validates object cleanup [tests/test.py:535-584]()

3. **Task and Thread Cleanup Checking**: Monitors running asyncio tasks and non-main threads after test completion [tests/test.py:590-639]()

4. **Environment Variable Utilities**: `env_true(var)` helper for boolean environment checks [tests/test.py:508-533]()

**Lifecycle Hooks:**

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant setUp as "TruTestCase.setUp()"
    participant tearDown as "TruTestCase.tearDown()"
    participant tearDownClass as "TruTestCase.tearDownClass()"
    
    setUp->>setUp: clear_TruSession_singleton()
    Note over setUp: Cleans singleton cache
    
    setUp->>Test: Execute test
    
    Test->>tearDown: Test completes
    tearDown->>tearDown: clear_TruSession_singleton()
    tearDown->>tearDown: gc.collect()
    tearDown->>tearDown: Check running tasks
    tearDown->>tearDown: Check non-main threads
    
    Note over tearDown: If TEST_TASKS_CLEANUP=1<br/>or TEST_THREADS_CLEANUP=1<br/>raise AssertionError
    
    tearDownClass->>tearDownClass: Print remaining tasks/threads
    Note over tearDownClass: Informational only,<br/>not a failure
```

**Sources:** [tests/test.py:492-694]()

### OtelTestCase

Specialized test case for OpenTelemetry instrumentation testing.

**Setup and Teardown:**

| Lifecycle Method | Actions | File Reference |
|-----------------|---------|----------------|
| `setUpClass()` | Set `TRULENS_OTEL_TRACING=1`, enable instrumentation via `instrument.enable_all_instrumentation()` | [tests/util/otel_test_case.py:28-33]() |
| `setUp()` | Delete `default.sqlite`, reset database, clear `TruSession` singleton | [tests/util/otel_test_case.py:45-54]() |
| `tearDown()` | Force flush spans via `tru_session.force_flush()` | [tests/util/otel_test_case.py:56-59]() |
| `tearDownClass()` | Disable instrumentation, restore `TRULENS_OTEL_TRACING` env var | [tests/util/otel_test_case.py:36-43]() |

**Comparison Methods:**

```python
def _get_events() -> pd.DataFrame:
    """Query Event table and return as DataFrame"""
    
def _compare_events_to_golden_dataframe(
    golden_filename: str,
    ignore_locators: Optional[List[str]] = None,
    regex_replacements: Optional[List[Tuple[str, str]]] = None
) -> None:
    """Compare actual events to golden CSV, ignoring specified locators"""
    
def _check_costs(
    record_attributes: Dict[str, AttributeValue],
    cost_model: str,
    cost_currency: str,
    free: bool
) -> None:
    """Validate cost tracking attributes in span"""
```

**Sources:** [tests/util/otel_test_case.py:24-173]()

## Test Organization

Tests are organized into three primary suites: `unit`, `e2e`, and `notebook`. Each suite has distinct characteristics and execution requirements.

### Directory Structure

```mermaid
graph LR
    TestRoot["tests/"]
    
    TestRoot --> Unit["unit/<br/>Fast, isolated tests"]
    TestRoot --> E2E["e2e/<br/>Integration tests"]
    TestRoot --> Legacy["legacy/<br/>Backward compatibility"]
    TestRoot --> DocsNotebooks["docs_notebooks/<br/>Notebook tests"]
    
    Unit --> UnitStatic["static/<br/>Version-specific tests"]
    Unit --> UnitOTEL["test_otel*.py<br/>OTEL tests (require isolation)"]
    Unit --> UnitGeneral["test_*.py<br/>General unit tests"]
    
    E2E --> E2ETests["test_*.py<br/>End-to-end scenarios"]
    E2E --> GoldenDir["golden/<br/>Expected outputs"]
    
    subgraph "Test Suites"
        UnitSuite["Unit Test Suite<br/>make test-unit"]
        E2ESuite["E2E Test Suite<br/>make test-e2e"]
        NotebookSuite["Notebook Test Suite<br/>make test-notebook"]
    end
    
    Unit -.-> UnitSuite
    E2E -.-> E2ESuite
    DocsNotebooks -.-> NotebookSuite
```

**Sources:** [Makefile:168-282](), [tests/e2e/test_tru_session.py:1-2]()

### Unit Tests

Unit tests reside in `tests/unit/` and test individual components in isolation. The [Makefile:263-274]() defines special handling for OTEL tests:

```mermaid
sequenceDiagram
    participant Make as "make test-unit"
    participant Check as "xdist check"
    participant PytestIsolated as "PYTEST_ISOLATED"
    participant Pytest as "PYTEST"
    
    Make->>Check: Check if pytest-xdist installed
    
    alt pytest-xdist available
        Check->>PytestIsolated: Run OTEL tests with isolation
        Note over PytestIsolated: pytest -n auto --dist=loadscope<br/>tests/unit/test_otel*.py
        PytestIsolated->>Pytest: Run remaining tests serially
        Note over Pytest: pytest tests/unit/test_*.py<br/>--ignore=tests/unit/test_otel*.py
    else pytest-xdist missing
        Check->>Pytest: Warning: OTEL tests may fail
        Note over Pytest: Tests run serially<br/>Potential test pollution
    end
```

**Key Characteristics:**
- OTEL tests (`test_otel*.py`) require **process isolation** due to async background threads in `BatchSpanProcessor` [Makefile:260-262]()
- Static tests run for all Python versions [Makefile:168-169]()
- General unit tests run only on the latest Python version

**Sources:** [Makefile:168-174, 260-274](), [DEVELOPMENT.md:149-156]()

### E2E Tests

End-to-end tests in `tests/e2e/` perform integration testing with potentially costly API calls. Example: [tests/e2e/test_tru_session.py]() tests the full `TruSession` lifecycle including feedback evaluation.

E2E tests support golden file testing for deterministic components:

```mermaid
graph TB
    subgraph "Golden File Testing"
        TestExec["Test Execution<br/>e.g., test_golden_dummy"]
        
        TestExec --> CheckMode{{"WRITE_GOLDEN<br/>environment variable"}}
        
        CheckMode -->|Not set| ReadMode["Read Mode"]
        CheckMode -->|Set to 1| WriteMode["Write Mode"]
        
        ReadMode --> LoadGolden["Load expected output<br/>tests/e2e/golden/dummy.json"]
        LoadGolden --> Compare["Compare actual vs expected"]
        Compare --> AssertEqual["Assert equality"]
        
        WriteMode --> CaptureOutput["Capture actual output"]
        CaptureOutput --> WriteGolden["Write to golden file<br/>tests/e2e/golden/dummy.json"]
        WriteMode --> AllowFailure["|| true<br/>Allow test to 'fail'"]
    end
    
    subgraph "Makefile Targets"
        TestTarget["make test-golden-dummy"]
        WriteTarget["make write-golden-dummy"]
        
        TestTarget --> ReadMode
        WriteTarget --> WriteMode
    end
```

**Sources:** [Makefile:201-206](), [tests/e2e/golden/dummy.json]()

### Notebook Tests

Notebook tests execute Jupyter notebooks to ensure examples remain functional. The [Makefile:281-282]() target requires additional dependencies installed via `env-tests-notebook`.

**Sources:** [Makefile:81-87, 281-282]()

### Static Tests

Static tests in `tests/unit/static/` include:
- **API tests** (`test_api.py`): Validate public API signatures against golden files [Makefile:175-181]()
- **Deprecation tests** (`test_deprecation.py`): Ensure backward compatibility with `trulens_eval` [Makefile:183-198]()

**Sources:** [Makefile:168-198]()

## Test Environments

TruLens defines three test environments with progressively more dependencies. The [Makefile:36-87]() provides targets to create each environment.

```mermaid
graph TB
    subgraph "Environment Hierarchy"
        EnvTests["env-tests<br/>Base test dependencies"]
        EnvTestsBasic["env-tests-basic<br/>Core + test tools"]
        EnvTestsOptional["env-tests-optional<br/>+ LangChain, LlamaIndex, providers"]
        EnvTestsSnowflake["env-tests-snowflake<br/>+ Snowflake packages"]
        EnvTestsDB["env-tests-db<br/>+ Database connectors"]
        EnvTestsNotebook["env-tests-notebook<br/>+ Notebook execution deps"]
        
        EnvTests --> EnvTestsBasic
        EnvTestsBasic --> EnvTestsOptional
        EnvTestsOptional --> EnvTestsSnowflake
        EnvTests --> EnvTestsDB
        EnvTestsOptional --> EnvTestsNotebook
    end
    
    subgraph "Base Test Dependencies"
        BaseTools["jsondiff<br/>nbconvert<br/>nbformat<br/>pre-commit<br/>pytest<br/>pytest-azurepipelines<br/>pytest-cov<br/>pytest-subtests<br/>pytest-xdist<br/>ruff"]
    end
    
    subgraph "Optional Dependencies"
        OptionalTools["chromadb<br/>faiss-cpu<br/>langchain-openai>=0.2.0<br/>llama-index-embeddings-*<br/>unstructured"]
    end
    
    subgraph "Snowflake Dependencies"
        SnowflakeTools["trulens-connectors-snowflake<br/>certifi==2025.1.31"]
    end
    
    EnvTests -.-> BaseTools
    EnvTestsOptional -.-> OptionalTools
    EnvTestsSnowflake -.-> SnowflakeTools
```

### Environment-Specific Test Execution

The [Makefile:236-256]() provides parameterized targets for running tests in specific environments:

| Target Pattern | Example | Environment | Markers Enabled |
|---------------|---------|-------------|-----------------|
| `test-*-basic` | `make test-unit-basic` | `env-tests-basic` | Basic only |
| `test-*-optional` | `make test-e2e-optional` | `env-tests-optional` | `SKIP_BASIC_TESTS=1`<br/>`TEST_OPTIONAL=true` |
| `test-*-huggingface` | `make test-e2e-huggingface` | `env-tests-optional` | `SKIP_BASIC_TESTS=1`<br/>`TEST_HUGGINGFACE=true` |
| `test-*-snowflake` | `make test-unit-snowflake` | `env-tests-snowflake` | `SKIP_BASIC_TESTS=1`<br/>`TEST_SNOWFLAKE=true` |
| `test-*-stable` | `make test-e2e-stable` | All optional + Snowflake | `TEST_OPTIONAL=true`<br/>`TEST_SNOWFLAKE=true`<br/>`TEST_HUGGINGFACE=false` |
| `test-*-all` | `make test-unit-all` | All optional + Snowflake | All markers enabled |

**Sources:** [Makefile:36-87, 236-256]()

## Golden File Testing

Golden file testing captures expected outputs for deterministic test cases using `WithJSONTestCase` methods.

### Golden File Workflow

**Golden File Testing Flow**

```mermaid
graph TB
    Start["Test Execution"]
    
    Start --> CheckEnv{{"WRITE_GOLDEN<br/>environment variable"}}
    
    CheckEnv -->|"Not set"| ReadMode["Read Mode"]
    CheckEnv -->|"Set to 1"| WriteMode["Write Mode"]
    
    ReadMode --> LoadGolden["load_golden(golden_path)<br/>tests/test.py:194"]
    LoadGolden --> GetActual["Get actual output"]
    GetActual --> Compare["assertGoldenJSONEqual()<br/>tests/test.py:264"]
    Compare --> AssertEqual["assertJSONEqual(actual, expected)<br/>tests/test.py:334"]
    AssertEqual --> Pass["✓ Test passes"]
    
    WriteMode --> GetActual2["Get actual output"]
    GetActual2 --> WriteFile["write_golden(golden_path, data)<br/>tests/test.py:222"]
    WriteFile --> Fail["self.fail()<br/>Golden file written"]
    
    subgraph "Makefile Targets"
        TestTarget["make test-golden-dummy"]
        WriteTarget["make write-golden-dummy<br/>WRITE_GOLDEN=1"]
    end
    
    TestTarget -.-> ReadMode
    WriteTarget -.-> WriteMode
```

**Sources:** [tests/test.py:194-332](), [Makefile:212-217]()

### JSON Comparison Features

The `assertJSONEqual` method [tests/test.py:334-489]() supports advanced comparison:

| Feature | Parameter | Purpose |
|---------|-----------|---------|
| Path tracking | `path: serial_utils.Lens` | Tracks location in nested structure for error messages |
| Skippable keys | `skips: Set[str]` | Ignore specified keys/attributes (e.g., timestamps, IDs) |
| Numeric tolerance | `numeric_places: int` | Allow floating-point precision differences |
| Unordered sequences | `unordered: bool` | Compare sequences without order requirements |
| Canonical ordering | `canonical(obj, skips)` | Sort dicts and sequences for comparison [tests/test.py:98-169]() |

**Example Usage:**

```python
class TestSerial(TruTestCase):
    def test_app_serial(self):
        ta = custom_app.TruCustomApp(ca, feedbacks=[...])
        
        self.assertGoldenJSONEqual(
            actual=ta.model_dump(),
            golden_path=_GOLDEN_PATH / "customapp.json",
            skips=set(["app_id", "feedback_definitions"])
        )
```

**Sources:** [tests/test.py:98-489](), [tests/e2e/test_serial.py:35-82]()

### Golden File Structure

Golden files are stored as JSON, YAML, or CSV depending on data type. The [tests/e2e/golden/dummy.json:1-708]() shows a complete record structure:

```json
{
  "app_id": "app_hash_f23a545202d08b8ef32f8d992cf79e7e",
  "calls": [
    {
      "args": {"data": "hello"},
      "call_id": "0f64b287-6e57-468b-9c3f-f4910707d6ee",
      "stack": [
        {
          "method": {"name": "respond_to_query", "obj": {...}},
          "path": "app"
        },
        {
          "method": {"name": "invoke", "obj": {...}},
          "path": "app.agents[0]"
        }
      ],
      "rets": "Record placeholder",
      "perf": {
        "start_time": "2024-09-25T13:27:45.508858",
        "end_time": "2024-09-25T13:27:45.509052"
      }
    }
  ]
}
```

**Key Fields:**
- **app_id**: Hash-based deterministic app identifier
- **calls**: Nested invocation tree with `args`, `rets`, `stack`, `perf`
- **stack**: Call path using TruLens `Lens` notation (e.g., `app.agents[0]`)

**Sources:** [tests/e2e/golden/dummy.json:1-708]()

### DataFrame Comparison

For OTEL tests, events are stored as CSV and compared using specialized DataFrame comparison [tests/util/otel_test_case.py:90-112]():

```python
def _compare_events_to_golden_dataframe(
    self,
    golden_filename: str,
    ignore_locators: Optional[List[str]] = None,
    regex_replacements: Optional[List[Tuple[str, str]]] = None
) -> None:
    actual = self._get_events()
    self.write_golden(golden_filename, actual)
    expected = self.load_golden(golden_filename)
    self._convert_column_types(expected)
    
    compare_dfs_accounting_for_ids_and_timestamps(
        self, expected, actual,
        ignore_locators=ignore_locators,
        timestamp_tol=pd.Timedelta("0.02s"),
        regex_replacements=regex_replacements
    )
```

The comparison uses `compare_dfs_accounting_for_ids_and_timestamps` from [tests/util/df_comparison.py]() to handle:
- Auto-generated IDs
- Timestamp differences within tolerance
- JSON column deserialization
- Regex-based replacements for non-deterministic values

**Sources:** [tests/util/otel_test_case.py:90-112]()

## OTEL Test Isolation

OpenTelemetry instrumentation tests require process isolation due to `BatchSpanProcessor` background threads. The `OtelTestCase` class manages this isolation.

### Isolation Mechanism

**OTEL Test Execution with Process Isolation**

```mermaid
graph TB
    MakeTarget["make test-unit<br/>Makefile:274"]
    
    MakeTarget --> CheckXdist{{"pytest-xdist<br/>installed?"}}
    
    CheckXdist -->|"Yes"| IsolatedExec["PYTEST_ISOLATED<br/>Makefile:10"]
    CheckXdist -->|"No"| Warning["Print warning<br/>Tests may fail"]
    
    IsolatedExec --> Worker1["Worker Process 1<br/>test_otel*.py"]
    IsolatedExec --> Worker2["Worker Process 2<br/>test_otel*.py"]
    IsolatedExec --> Worker3["Worker Process 3<br/>test_otel*.py"]
    
    Worker1 --> Setup1["OtelTestCase.setUpClass()<br/>enable_all_instrumentation()"]
    Worker2 --> Setup2["OtelTestCase.setUpClass()<br/>enable_all_instrumentation()"]
    Worker3 --> Setup3["OtelTestCase.setUpClass()<br/>enable_all_instrumentation()"]
    
    Setup1 --> Processor1["BatchSpanProcessor<br/>Isolated state"]
    Setup2 --> Processor2["BatchSpanProcessor<br/>Isolated state"]
    Setup3 --> Processor3["BatchSpanProcessor<br/>Isolated state"]
    
    Warning --> SerialExec["Serial pytest execution"]
    SerialExec --> SharedState["Shared BatchSpanProcessor<br/>Test pollution"]
```

**Sources:** [Makefile:9-10, 274-285](), [tests/util/otel_test_case.py:28-43]()

### OtelTestCase Lifecycle

**OTEL Test Lifecycle**

```mermaid
sequenceDiagram
    participant Class as "OtelTestCase"
    participant Env as "Environment"
    participant DB as "Database"
    participant Instrument as "instrument module"
    participant Flush as "TruSession"
    
    Class->>Env: setUpClass()
    Env->>Env: Save original TRULENS_OTEL_TRACING
    Env->>Env: Set TRULENS_OTEL_TRACING=1
    Env->>Instrument: enable_all_instrumentation()
    
    Class->>DB: setUp()
    DB->>DB: Delete default.sqlite
    DB->>DB: TruSession().reset_database()
    DB->>DB: clear_TruSession_singleton()
    
    Note over Class: Execute test method
    
    Class->>Flush: tearDown()
    Flush->>Flush: TruSession().force_flush()
    Note over Flush: Ensures all spans exported
    
    Class->>Instrument: tearDownClass()
    Instrument->>Instrument: disable_all_instrumentation()
    Env->>Env: Restore TRULENS_OTEL_TRACING
```

**Sources:** [tests/util/otel_test_case.py:28-59]()

### Installation Requirement

```bash
# Install pytest-xdist for process isolation
poetry install --with dev

# Verify installation
poetry run python -c "import xdist"
```

The [Makefile:275-283]() checks for `pytest-xdist` and fails with informative error if missing:

```makefile
@if poetry run python -c "import xdist" 2>/dev/null; then \
    echo "✅ Running OTEL tests with pytest-xdist for process isolation..."; \
    $(PYTEST_ISOLATED) tests/unit/test_otel*.py; \
else \
    echo "❌ ERROR: pytest-xdist not installed!"; \
    echo "OTEL tests WILL FAIL without process isolation."; \
    echo "Install with: poetry install --with dev"; \
    exit 1; \
fi
```

**Sources:** [Makefile:274-284]()

## CI/CD Integration

TruLens uses two CI/CD systems: Azure Pipelines for PR validation and Jenkins for nightly/release testing.

### Azure Pipelines Architecture

```mermaid
graph TB
    subgraph "Azure Pipelines Workflow"
        PRTrigger["PR Trigger"]
        
        PRTrigger --> Template["run-tests.yaml template"]
        
        Template --> ParamMatrix{{"Matrix Parameters"}}
        
        ParamMatrix --> UnitBasic["Unit - Basic<br/>Python 3.9-3.12"]
        ParamMatrix --> UnitOptional["Unit - Optional<br/>Python 3.11 only"]
        ParamMatrix --> UnitSnowflake["Unit - Snowflake<br/>Python 3.11 only<br/>(skip 3.12)"]
        ParamMatrix --> E2EBasic["E2E - Basic"]
        ParamMatrix --> E2EOptional["E2E - Optional"]
        ParamMatrix --> E2ESnowflake["E2E - Snowflake"]
        
        UnitBasic --> EnvSetup["Environment Setup<br/>poetry install"]
        UnitOptional --> EnvSetup
        UnitSnowflake --> EnvSetup
        
        EnvSetup --> DBCleanup["Database Cleanup<br/>rm *.sqlite *.db<br/>(exclude release_dbs/)"]
        
        DBCleanup --> TestExec["Test Execution<br/>make test-{suite}-{marker}"]
    end
    
    subgraph "Environment Variables"
        EnvVars["OPENAI_API_KEY<br/>HUGGINGFACE_API_KEY<br/>PINECONE_API_KEY<br/>SNOWFLAKE_*"]
    end
    
    TestExec -.-> EnvVars
```

The [.azure_pipelines/templates/run-tests.yaml:16-23]() template implements a critical cleanup step before test execution:

```bash
find . -type f \( -name "*.sqlite" -o -name "*.db" \) \
    -not -path "./release_dbs/*" -delete || true
```

This prevents migration errors from legacy schemas when testing across different branches.

**Sources:** [.azure_pipelines/templates/run-tests.yaml]()

### Jenkins Pipeline Architecture

```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant Jenkins as "Jenkins Pipeline"
    participant Docker as "Docker Container<br/>python:3.11"
    participant Vault as "HashiCorp Vault"
    participant Tests as "Test Stages"
    
    PR->>Jenkins: Trigger on commit
    Jenkins->>Docker: Launch container<br/>regular-memory-node-c7
    
    Docker->>Docker: Install Poetry<br/>poetry config
    Docker->>Docker: Install Node.js & npm
    Docker->>Docker: Run pre-commit hooks
    Docker->>Docker: Build packages + zip wheels
    Docker->>Docker: Register ipykernel
    
    par Sequential Test Execution
        Docker->>Vault: Fetch credentials
        Vault-->>Docker: API keys + Snowflake creds
        
        Docker->>Tests: Stage: e2e (stable)
        Note over Tests: make test-e2e-stable<br/>catchError on failure
        
        Docker->>Tests: Stage: huggingface
        Note over Tests: make test-e2e-huggingface<br/>catchError (UNSTABLE)
        
        Docker->>Tests: Stage: notebook
        Note over Tests: make test-notebook-stable
        
        alt React components updated
            Docker->>Tests: Stage: record-viewer
            Note over Tests: npm build + test<br/>Playwright tests
            Tests-->>Jenkins: Archive *.png artifacts
        end
    end
```

**Key Jenkins Features:**

1. **Sequential Execution**: As of PR#1904, stages run sequentially to avoid Poetry parallel install race conditions [tests/Jenkinsfile:110-113]()
2. **Error Handling**: 
   - E2E failures marked as `FAILURE` but don't block subsequent stages [tests/Jenkinsfile:118]()
   - HuggingFace failures marked as `UNSTABLE` due to API rate limiting [tests/Jenkinsfile:132]()
3. **Conditional React Tests**: Only run when files in `src/dashboard/react_components/` change [tests/Jenkinsfile:31-43]()
4. **Vault Integration**: Credentials fetched from HashiCorp Vault [tests/Jenkinsfile:1-29]()

**Sources:** [tests/Jenkinsfile]()

## Running Tests Locally

### Quick Reference

```bash
# Single test
TEST_OPTIONAL=true pytest tests/unit/test_otel_tru_chain.py::TestOtelTruChain::test_smoke

# Unit tests (requires pytest-xdist for OTEL tests)
make test-unit

# E2E tests with optional dependencies
make test-e2e-optional

# Notebook tests
make test-notebook-stable

# Golden file tests
make test-golden-dummy        # Validate against golden file
make write-golden-dummy       # Update golden file

# Coverage report
make coverage                 # Generates htmlcov/index.html
```

### Environment Setup

```mermaid
graph LR
    subgraph "Local Development Flow"
        Clone["git clone<br/>cd trulens"]
        
        Clone --> Poetry["poetry install"]
        
        Poetry --> ChooseEnv{{"Choose Environment"}}
        
        ChooseEnv --> Basic["make env-tests-basic<br/>Core only"]
        ChooseEnv --> Optional["make env-tests-optional<br/>+ Frameworks"]
        ChooseEnv --> Snowflake["make env-tests-snowflake<br/>+ Snowflake"]
        
        Basic --> RunTests["Run tests with<br/>appropriate markers"]
        Optional --> RunTests
        Snowflake --> RunTests
    end
```

### Test Execution Variables

| Variable | Values | Effect |
|----------|--------|--------|
| `WRITE_GOLDEN` | `1` | Write golden files instead of validating |
| `TEST_OPTIONAL` | `1`, `true` | Enable optional tests |
| `TEST_SNOWFLAKE` | `1`, `true` | Enable Snowflake tests |
| `TEST_HUGGINGFACE` | `1`, `true` | Enable HuggingFace tests |
| `SKIP_BASIC_TESTS` | `1`, `true` | Skip unmarked tests |

**Sources:** [DEVELOPMENT.md:137-199](), [Makefile:9-10, 220-234](), [conftest.py:44-57]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure_pipelines/README.md](.azure_pipelines/README.md)
- [.azure_pipelines/ci-docs-pr.yaml](.azure_pipelines/ci-docs-pr.yaml)
- [.azure_pipelines/ci-eval-pr.yaml](.azure_pipelines/ci-eval-pr.yaml)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for TruLens, including Azure Pipelines configuration, Jenkins integration, branch protection rules, test execution strategies, and the distinction between PR validation and release workflows. For information about the actual test suites and test organization, see [Testing Infrastructure](#7.2). For build system details and dependencies, see [Build System and Dependencies](#7.1).

## Overview

TruLens employs a two-tier CI/CD strategy:
- **Fast PR validation**: Runs on every pull request to `main` with core test suites to enable rapid iteration
- **Comprehensive release validation**: Extended testing including database migrations, notebook execution, and full integration tests before releases

The CI/CD system is primarily implemented using Azure Pipelines, with template-based configuration for modularity and reusability. All pipeline definitions are located in the `.azure_pipelines/` directory.

**Sources:** [.azure_pipelines/README.md:1-26]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Sources"
        PR["Pull Request to main"]
        ReleaseBranch["releases/* branch"]
        ManualTrigger["Manual Trigger"]
    end
    
    subgraph "Azure Pipelines"
        PRPipeline["ci-eval-pr.yaml<br/>PR Validation"]
        ReleasePipeline["ci-eval.yaml<br/>Release Validation"]
        DocsPipeline["ci-docs-pr.yaml<br/>Documentation Check"]
    end
    
    subgraph "Job Templates"
        EnvSetup["env-setup.yaml<br/>Environment Configuration"]
        PreCommit["run-precommits.yaml<br/>Code Quality Checks"]
        RunTests["run-tests.yaml<br/>Test Execution"]
        BuildConda["build-conda-packages.yaml<br/>Package Building"]
    end
    
    subgraph "Execution Matrix"
        Py310["Python 3.10<br/>Static Tests"]
        Py311["Python 3.11<br/>Static Tests"]
        Py312["Python 3.12<br/>Default Matrix"]
    end
    
    subgraph "Test Categories"
        BasicTests["pytest -m basic<br/>Fast Core Tests"]
        OptionalTests["pytest -m optional<br/>Integration Tests"]
        SnowflakeTests["pytest -m snowflake<br/>Snowflake Tests"]
        HuggingFaceTests["pytest -m huggingface<br/>HF Integration"]
        NotebookTests["papermill<br/>Notebook Execution"]
    end
    
    subgraph "Branch Protection"
        PRBranchProtect["PRBranchProtect Job<br/>Required Status Check"]
        MergeGate["Merge to main<br/>Allowed"]
    end
    
    PR --> PRPipeline
    PR --> DocsPipeline
    ReleaseBranch --> ReleasePipeline
    ManualTrigger --> ReleasePipeline
    
    PRPipeline --> EnvSetup
    PRPipeline --> PreCommit
    PRPipeline --> RunTests
    PRPipeline --> BuildConda
    
    ReleasePipeline --> EnvSetup
    ReleasePipeline --> PreCommit
    ReleasePipeline --> RunTests
    ReleasePipeline --> NotebookTests
    
    EnvSetup --> Py310
    EnvSetup --> Py311
    EnvSetup --> Py312
    
    RunTests --> BasicTests
    RunTests --> OptionalTests
    RunTests --> SnowflakeTests
    
    ReleasePipeline --> HuggingFaceTests
    
    PRPipeline --> PRBranchProtect
    PRBranchProtect --> MergeGate
```

The pipeline architecture separates concerns using YAML templates that define reusable job steps. The `ci-eval-pr.yaml` pipeline orchestrates these templates to create a multi-stage validation process.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:1-44](), [.azure_pipelines/README.md:1-26]()

## PR Validation Pipeline Configuration

The primary PR validation pipeline is defined in `ci-eval-pr.yaml` and runs automatically for all pull requests targeting the `main` branch.

### Trigger Configuration

```yaml
trigger: none

pr:
  branches:
    include:
      - main
```

The pipeline explicitly disables CI triggers (continuous integration on push) and only activates for pull requests. This prevents duplicate runs when both pushing to a branch and opening a PR.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:4-10]()

### Job Matrix Strategy

The pipeline executes jobs across multiple Python versions using a matrix strategy:

| Matrix Name | Python Version | Purpose |
|------------|----------------|---------|
| `default` | 3.12 | Primary development version with full test suite |
| `py310-static` | 3.10 | Compatibility validation for minimum supported version |
| `py311-static` | 3.11 | Snowflake compatibility (libraries unavailable on 3.12+) |

```mermaid
graph LR
    subgraph "PRBranchProtect Job"
        Matrix["Matrix Strategy<br/>3 Python Versions"]
    end
    
    subgraph "Parallel Execution"
        VM310["ubuntu-latest<br/>Python 3.10"]
        VM311["ubuntu-latest<br/>Python 3.11"]
        VM312["ubuntu-latest<br/>Python 3.12"]
    end
    
    subgraph "Sequential Steps"
        Setup["env-setup.yaml<br/>Poetry Install"]
        PreCommit["run-precommits.yaml<br/>ruff, mypy"]
        BasicTest["run-tests.yaml<br/>marker: basic"]
        OptionalTest["run-tests.yaml<br/>marker: optional"]
        SnowflakeTest["run-tests.yaml<br/>marker: snowflake"]
    end
    
    Matrix --> VM310
    Matrix --> VM311
    Matrix --> VM312
    
    VM310 --> Setup
    VM311 --> Setup
    VM312 --> Setup
    
    Setup --> PreCommit
    PreCommit --> BasicTest
    BasicTest --> OptionalTest
    OptionalTest --> SnowflakeTest
```

Each matrix variant runs independently on a fresh `ubuntu-latest` VM with a 30-minute timeout.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:18-28]()

### Job Template Orchestration

The `PRBranchProtect` job name is significant for branch protection rules. It orchestrates four template-based steps:

```yaml
steps:
  - template: templates/env-setup.yaml
  - template: templates/run-precommits.yaml
  - template: templates/run-tests.yaml
    parameters:
      pytestMarker: basic
      testSuite: unit
  - template: templates/run-tests.yaml
    parameters:
      pytestMarker: optional
      testSuite: unit
  - template: templates/run-tests.yaml
    parameters:
      pytestMarker: snowflake
      testSuite: unit
```

The pipeline executes three separate test runs with different pytest markers, allowing granular failure identification:

1. **basic**: Fast core unit tests without external dependencies
2. **optional**: Integration tests requiring optional packages
3. **snowflake**: Snowflake-specific tests requiring credentials

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:30-44]()

### Conda Package Building

The pipeline also triggers conda package builds in parallel with test execution:

```yaml
jobs:
  - template: templates/build-conda-packages.yaml
  - job: PRBranchProtect
```

This ensures that package metadata and build configuration remain valid even if the packages themselves are not published from PRs.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:12-13]()

## Documentation Validation Pipeline

The `ci-docs-pr.yaml` pipeline provides a dedicated check for documentation changes:

```yaml
pr:
  branches:
    include:
      - main
  paths:
    include:
      - docs
```

This pipeline only triggers when files in the `docs/` directory are modified, reducing unnecessary CI load. Currently, it implements a placeholder check:

```bash
echo "There are no doc checks at the moment."
```

This suggests that comprehensive documentation validation (MkDocs build, link checking, etc.) may be implemented in the future or handled by the release pipeline.

**Sources:** [.azure_pipelines/ci-docs-pr.yaml:1-37]()

## Release Validation Pipeline

The `ci-eval.yaml` pipeline (referenced but not provided in sources) provides extended validation for releases. According to the README, this pipeline includes:

- **Database migration tests**: Validates schema upgrade paths across versions
- **Notebook execution**: Runs example notebooks using `papermill` to ensure documentation accuracy
- **Extended test suites**: Includes HuggingFace integration tests and other slow tests excluded from PR validation

### Release Branch Strategy

The pipeline runs for:
- Any branch matching `releases/*` pattern
- Manual triggers for testing release candidates

Branch protection rules require that `releases/*` branches pass all pipeline tests before merging to `main`, ensuring that only validated code reaches production.

**Sources:** [.azure_pipelines/README.md:8-11]()

## Branch Protection Configuration

```mermaid
graph TD
    subgraph "Developer Workflow"
        FeatureBranch["Feature Branch<br/>feature/xyz"]
        PR["Pull Request<br/>to main"]
    end
    
    subgraph "Required Status Checks"
        PRBranchProtect["PRBranchProtect<br/>MUST PASS"]
        PRCheck1["Python 3.10 Matrix<br/>basic + optional + snowflake"]
        PRCheck2["Python 3.11 Matrix<br/>basic + optional + snowflake"]
        PRCheck3["Python 3.12 Matrix<br/>basic + optional + snowflake"]
        CondaBuild["Conda Package Build<br/>MUST PASS"]
    end
    
    subgraph "Protected Branches"
        MainBranch["main<br/>Protected"]
        ReleaseBranch["releases/*<br/>Protected"]
    end
    
    subgraph "Release Workflow"
        ReleaseTest["ci-eval.yaml<br/>Extended Tests"]
        ReleaseMerge["Merge releases/* to main<br/>Only after full validation"]
    end
    
    FeatureBranch --> PR
    PR --> PRBranchProtect
    PRBranchProtect --> PRCheck1
    PRBranchProtect --> PRCheck2
    PRBranchProtect --> PRCheck3
    PR --> CondaBuild
    
    PRBranchProtect --> MainBranch
    CondaBuild --> MainBranch
    
    ReleaseBranch --> ReleaseTest
    ReleaseTest --> ReleaseMerge
    ReleaseMerge --> MainBranch
```

Branch protection rules are configured through the [GitHub Branches settings panel](https://github.com/truera/trulens/settings/branches). The `PRBranchProtect` job name directly corresponds to a required status check, meaning all matrix variants must succeed before merge approval.

**Sources:** [.azure_pipelines/README.md:15-18](), [.azure_pipelines/ci-eval-pr.yaml:13]()

## Pipeline Templates

The modular template system promotes code reuse and consistency across pipelines. Key templates include:

### Environment Setup Template

**Template:** `templates/env-setup.yaml`

Configures the build environment with:
- Python version installation via `UsePythonVersion` task
- Poetry installation and configuration
- Workspace dependency installation using `poetry install`
- Cache configuration for Poetry dependencies

### Pre-commit Template

**Template:** `templates/run-precommits.yaml`

Executes code quality checks:
- **ruff**: Fast Python linter for code style enforcement
- **mypy**: Static type checking for type hint validation

These checks enforce code standards before test execution, catching formatting and type issues early.

### Test Execution Template

**Template:** `templates/run-tests.yaml`

Parameterized template accepting:
- `pytestMarker`: Marker expression for pytest (e.g., `basic`, `optional`, `snowflake`)
- `testSuite`: Test suite category (e.g., `unit`)

The template constructs pytest commands with appropriate markers and environment configurations, handling credential injection for integration tests (e.g., Snowflake connection strings, API keys).

### Conda Package Build Template

**Template:** `templates/build-conda-packages.yaml`

Orchestrates conda package building:
- Installs conda-build tools
- Generates conda recipes from Poetry configurations
- Builds packages for multiple platforms
- Validates package metadata

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:30-44]()

## Test Marker Categories

The pipeline leverages pytest markers to organize test execution. The marker strategy balances speed with coverage:

| Marker | Purpose | Typical Duration | Dependencies |
|--------|---------|------------------|--------------|
| `basic` | Core unit tests | < 5 minutes | None |
| `optional` | Integration tests with optional dependencies | 5-15 minutes | LiteLLM, additional providers |
| `snowflake` | Snowflake-specific tests | 10-20 minutes | Snowflake credentials, snowpark packages |
| `huggingface` | HuggingFace integration tests | Variable | HuggingFace API tokens, model downloads |
| `notebook` | Notebook execution tests | 20+ minutes | All dependencies, papermill |

### Test Execution Flow

```mermaid
graph TB
    subgraph "Fast Feedback Loop (PR Pipeline)"
        BasicTests["pytest -m basic<br/>Fast unit tests<br/>~5 min per matrix"]
        OptionalTests["pytest -m optional<br/>Integration tests<br/>~10 min per matrix"]
        SnowflakeTests["pytest -m snowflake<br/>Snowflake tests<br/>~15 min per matrix"]
    end
    
    subgraph "Extended Validation (Release Pipeline)"
        HFTests["pytest -m huggingface<br/>HF integration<br/>Variable duration"]
        NotebookTests["papermill notebooks<br/>End-to-end validation<br/>~30+ min"]
        MigrationTests["Database migration tests<br/>Schema upgrade validation<br/>~10 min"]
    end
    
    subgraph "Total Execution Time"
        PRTime["PR Pipeline: ~30 min per matrix<br/>Total: ~90 min (parallel)"]
        ReleaseTime["Release Pipeline: ~2+ hours<br/>(includes all PR tests + extended)"]
    end
    
    BasicTests --> OptionalTests
    OptionalTests --> SnowflakeTests
    SnowflakeTests --> PRTime
    
    BasicTests --> HFTests
    HFTests --> NotebookTests
    NotebookTests --> MigrationTests
    MigrationTests --> ReleaseTime
```

The sequential execution within each matrix (basic → optional → snowflake) provides early failure detection. If basic tests fail, the pipeline aborts before running slower integration tests.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:33-43]()

## Timeout and Resource Management

The PR pipeline implements a 30-minute timeout per job:

```yaml
timeoutInMinutes: 30
```

This prevents hung tests from blocking the CI queue. Given three parallel matrix variants, the total PR validation completes within 30 minutes assuming adequate runner availability.

The timeout is deliberately conservative to account for:
- External API rate limits (OpenAI, HuggingFace, Bedrock)
- Snowflake connection establishment overhead
- Occasional Azure VM provisioning delays

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:16]()

## Integration with External Systems

The CI/CD system integrates with several external services:

```mermaid
graph LR
    subgraph "Azure Pipelines"
        Pipeline["ci-eval-pr.yaml<br/>Test Execution"]
    end
    
    subgraph "Credential Management"
        AzureKeyVault["Azure Key Vault<br/>API Keys & Secrets"]
        EnvVars["Environment Variables<br/>Injected at Runtime"]
    end
    
    subgraph "External Dependencies"
        PyPI["PyPI<br/>Package Dependencies"]
        SnowflakeTest["Snowflake Test Account<br/>Integration Tests"]
        OpenAIAPI["OpenAI API<br/>Evaluation Tests"]
        HuggingFace["HuggingFace Hub<br/>Model Downloads"]
    end
    
    Pipeline --> AzureKeyVault
    AzureKeyVault --> EnvVars
    EnvVars --> SnowflakeTest
    EnvVars --> OpenAIAPI
    EnvVars --> HuggingFace
    
    Pipeline --> PyPI
```

Sensitive credentials are stored in Azure Key Vault and injected as environment variables during pipeline execution. This enables integration tests to authenticate with external services while maintaining security.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:1-44]()

## Comparison with GitHub Actions

While TruLens uses Azure Pipelines for CI/CD, it's important to note the architectural differences from GitHub Actions:

| Aspect | Azure Pipelines | GitHub Actions |
|--------|-----------------|----------------|
| Configuration Format | YAML with templates | YAML with reusable workflows |
| Template System | `template:` references | `uses:` action references |
| Trigger Syntax | `pr:` and `trigger:` | `on: pull_request:` |
| Matrix Strategy | `strategy: matrix:` | `strategy: matrix:` (similar) |
| Self-hosted Runners | Azure DevOps agents | GitHub-hosted or self-hosted |

The README explicitly warns about these differences to prevent confusion when modifying pipeline configurations.

**Sources:** [.azure_pipelines/README.md:1-4](), [.azure_pipelines/ci-eval-pr.yaml:1-2]()

## Future Enhancements

Based on the current pipeline structure, potential enhancements include:

1. **Documentation validation**: The `ci-docs-pr.yaml` pipeline currently has no actual checks. This could be expanded to validate MkDocs builds, check for broken links, and ensure code examples compile.

2. **Python 3.13 support**: The pipeline includes commented-out configuration for Python 3.13 testing, indicating planned support once dependencies are compatible.

3. **Parallel test execution**: Currently, basic → optional → snowflake tests run sequentially within each matrix. These could be parallelized for faster feedback.

4. **Artifact publishing**: The conda package build template could be extended to publish artifacts to Anaconda.org for successful release builds.

**Sources:** [.azure_pipelines/ci-eval-pr.yaml:26-27](), [.azure_pipelines/ci-docs-pr.yaml:33-36]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/favicon/site.webmanifest](docs/assets/favicon/site.webmanifest)
- [docs/overrides/home.html](docs/overrides/home.html)
- [mkdocs.yml](mkdocs.yml)

</details>



This page describes the TruLens documentation build system: the tooling, configuration, plugins, navigation structure, and theme used to produce the public docs site. For information about the CI/CD pipeline that builds and deploys the docs, see [7.3](#7.3). For development setup instructions, see [7.1](#7.1).

---

## Overview

TruLens uses [MkDocs](https://www.mkdocs.org/) with the [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) theme to build its documentation site. The entire configuration lives in a single file at the root of the repository: [mkdocs.yml]().

The build pipeline combines several sources:

- Hand-authored Markdown pages under `docs/`
- Jupyter notebooks rendered in-place
- Auto-generated Python API reference pages
- A blog section

```
docs/
├── overrides/          # Custom HTML templates (home page)
├── gen_ref_pages.py    # Script to auto-generate API reference
├── stylesheets/        # Custom CSS
├── javascript/         # MathJax config and tablesort
├── blog/               # Blog posts
├── getting_started/
├── component_guides/
├── contributing/
├── otel/
└── reference/          # Auto-generated (populated by gen-files plugin)
```

Sources: [mkdocs.yml:1-10](), [docs/overrides/home.html:1-10]()

---

## Plugin Architecture

The following diagram maps each plugin to its role in the build.

**Plugin Dependency and Data Flow**

```mermaid
flowchart TD
    src["src/ (Python packages)"]
    notebooks["docs/**/*.ipynb"]
    markdown["docs/**/*.md"]
    gen_script["docs/gen_ref_pages.py"]
    summary["docs/SUMMARY.md"]

    gen_files["gen-files plugin"]
    literate_nav["literate-nav plugin"]
    mkdocstrings["mkdocstrings plugin"]
    mkdocs_jupyter["mkdocs-jupyter plugin"]
    include_markdown["include-markdown plugin"]
    blog["blog plugin"]
    search["search plugin"]
    redirects["redirects plugin"]

    gen_script -->|"runs via"| gen_files
    src -->|"introspects"| mkdocstrings
    gen_files -->|"writes reference stubs"| summary
    summary -->|"nav_file"| literate_nav
    notebooks -->|"converts to HTML"| mkdocs_jupyter
    markdown -->|"include directives"| include_markdown
    blog -->|"blog/index.md + posts"| blog
    gen_files --> mkdocstrings
    literate_nav -->|"builds nav"| site["Built Site"]
    mkdocstrings --> site
    mkdocs_jupyter --> site
    include_markdown --> site
    blog --> site
    search --> site
    redirects --> site
```

Sources: [mkdocs.yml:48-165]()

---

## Plugin Details

| Plugin | Config Key | Purpose |
|---|---|---|
| `blog` | `blog` | Renders `docs/blog/` posts with date/tag metadata |
| `include-markdown` | `include-markdown` | Embeds external Markdown files via `{%include%}` directives |
| `search` | `search` | Full-text search index for the site |
| `gen-files` | `gen-files` | Runs `docs/gen_ref_pages.py` at build time to emit API stubs |
| `literate-nav` | `literate-nav` | Reads `docs/SUMMARY.md` to define nav instead of `mkdocs.yml` `nav` for the `reference/` section |
| `mkdocs-jupyter` | `mkdocstrings` | Converts all `*.ipynb` files to rendered HTML pages |
| `mkdocstrings` | `mkdocstrings` | Generates API docs from Python docstrings using the `python` handler |
| `redirects` | `redirects` | Emits HTTP-equivalent redirects for moved/renamed pages |

Sources: [mkdocs.yml:48-165]()

---

## API Reference Generation

The auto-generated API reference is the most complex part of the pipeline. Two plugins work together:

**Reference generation flow**

```mermaid
sequenceDiagram
    participant build as "mkdocs build"
    participant gen as "gen-files plugin"
    participant script as "docs/gen_ref_pages.py"
    participant summary as "docs/SUMMARY.md"
    participant mkdocstrings as "mkdocstrings plugin"
    participant src as "src/**/[package]"

    build ->> gen: "invoke scripts"
    gen ->> script: "execute"
    script ->> summary: "write nav entries"
    script ->> mkdocstrings: "emit ::: directives in stubs"
    build ->> mkdocstrings: "process ::: directives"
    mkdocstrings ->> src: "introspect Python source"
    mkdocstrings -->> build: "rendered API HTML"
```

### mkdocstrings Source Paths

The `mkdocstrings` handler is configured to look for Python source in these paths:

[mkdocs.yml:79-96]()

| Path | Package |
|---|---|
| `src/core` | `trulens-core` |
| `src/feedback` | `trulens-feedback` |
| `src/dashboard` | `trulens-dashboard` |
| `src/benchmark` | `trulens-benchmark` |
| `src/apps/langchain` | `trulens-apps-langchain` |
| `src/apps/llamaindex` | `trulens-apps-llamaindex` |
| `src/apps/nemo` | `trulens-apps-nemo` |
| `src/providers/bedrock` | `trulens-providers-bedrock` |
| `src/providers/cortex` | `trulens-providers-cortex` |
| `src/providers/huggingface` | `trulens-providers-huggingface` |
| `src/providers/langchain` | `trulens-providers-langchain` |
| `src/providers/litellm` | `trulens-providers-litellm` |
| `src/providers/openai` | `trulens-providers-openai` |
| `src/connectors/snowflake` | `trulens-connectors-snowflake` |
| `src/trulens_eval` | legacy (deprecated) |
| `examples/` | example notebooks |

### External Type Inventory Links

The handler also imports `objects.inv` files from external packages so that cross-referenced types render as hyperlinks:

[mkdocs.yml:72-78]()

- Python stdlib
- NumPy
- LangChain (`api.python.langchain.com`)
- Pandas
- Pydantic
- `typing-extensions`
- SQLAlchemy

### Docstring and Display Options

[mkdocs.yml:96-138]()

| Option | Value | Effect |
|---|---|---|
| `docstring_style` | `google` | Parses Google-style docstrings |
| `docstring_section_style` | `spacy` | Renders sections in spaCy table layout |
| `inherited_members` | `true` | Shows members inherited from parent classes |
| `show_signature_annotations` | `true` | Shows type hints on signatures |
| `separate_signature` | `true` | Signature rendered below heading |
| `group_by_category` | `true` | Groups members by Attributes/Methods/etc. |
| `show_symbol_type_heading` | `true` | Shows `Class`, `Function`, etc. headings |
| `show_submodules` | `false` | Does not auto-expand submodule trees |
| `members_order` | `source` | Preserves source-file ordering |
| `heading_level` | `2` | API headings render at `##` level |
| `line_length` | `60` | Wraps signatures at 60 characters |

Sources: [mkdocs.yml:96-138]()

---

## Navigation Structure

The top-level navigation is defined statically in [mkdocs.yml:213-291](). The `reference/` section is an exception — its contents are generated at build time by the `gen-files` + `literate-nav` combination using `docs/SUMMARY.md`.

**Nav Tree**

```mermaid
graph TD
    root["Site Root"]
    home["🏠 Home (index.md)"]
    gs["🚀 Getting Started"]
    cg["🗺️ Component Guides"]
    api["📚 API Reference (reference/)"]
    cook["🧑‍🍳 Cookbook (cookbook/)"]
    otel["🔭 OpenTelemetry (otel/)"]
    contrib["🤝 Contributing"]
    blog["✍️ Blog (blog/index.md)"]

    gs_qs["Quickstarts (*.ipynb)"]
    gs_cc["Core Concepts"]
    gs_dash["Viewing Results"]

    cg_inst["Instrumentation"]
    cg_log["Logging"]
    cg_eval["Evaluation"]
    cg_rt["Runtime Evaluation"]
    cg_other["Other"]

    root --> home
    root --> gs
    root --> cg
    root --> api
    root --> cook
    root --> otel
    root --> contrib
    root --> blog

    gs --> gs_qs
    gs --> gs_cc
    gs --> gs_dash

    cg --> cg_inst
    cg --> cg_log
    cg --> cg_eval
    cg --> cg_rt
    cg --> cg_other
```

Sources: [mkdocs.yml:213-291]()

---

## Theme Configuration

The site uses the **Material** theme with a custom color scheme named `trulens-light`.

[mkdocs.yml:166-212]()

| Setting | Value |
|---|---|
| Theme name | `material` |
| Custom overrides | `docs/overrides/` |
| Favicon | `docs/img/favicon.ico` |
| Logo | `docs/img/squid.png` |
| Light scheme | `trulens-light` (custom, defined in `docs/stylesheets/extra.css`) |
| Dark scheme | `slate` (built-in Material) |
| Repo icon | `fontawesome/brands/github` |

### Enabled Material Features

[mkdocs.yml:194-212]()

| Feature | Effect |
|---|---|
| `navigation.indexes` | Section index pages |
| `navigation.top` | Back-to-top button |
| `navigation.tabs` | Top-level nav as tabs |
| `navigation.sections` | Sections in the left sidebar |
| `navigation.tracking` | URL updates on scroll |
| `navigation.path` | Breadcrumb trail |
| `search.share` | Shareable search URLs |
| `search.suggest` | Autocomplete in search |
| `search.highlight` | Highlights search terms on page |
| `toc.follow` | TOC sidebar scrolls with page |
| `content.code.copy` | Copy button on code blocks |
| `content.tabs` | Tabbed code blocks |

Sources: [mkdocs.yml:166-212]()

---

## Markdown Extensions

[mkdocs.yml:7-44]()

| Extension | Purpose |
|---|---|
| `admonition` | `!!! note`, `!!! warning` callout blocks |
| `toc` (permalink) | Per-heading anchor links |
| `pymdownx.magiclink` | Auto-links URLs and GitHub refs |
| `pymdownx.superfences` | Fenced code blocks, nested fences |
| `pymdownx.tabbed` (alternate_style) | `=== "Tab"` tabbed sections |
| `pymdownx.details` | Collapsible `??? details` blocks |
| `markdown_include.include` | `{!path/to/file.md!}` file inclusion (base path: `docs/`) |
| `attr_list` | HTML attribute syntax on elements |
| `tables` | GitHub-flavored Markdown tables |

Sources: [mkdocs.yml:7-44]()

---

## Extra Assets

### CSS

- `docs/stylesheets/extra.css` — custom color scheme (`trulens-light`), layout overrides

[mkdocs.yml:301-302]()

### JavaScript

[mkdocs.yml:307-313]()

| File | Purpose |
|---|---|
| `docs/javascript/config.js` | MathJax configuration |
| `polyfill.min.js` (CDN) | ES6 polyfill for MathJax |
| `docs/javascript/tex-mml-chtml-3.0.0.js` | Local MathJax renderer |
| `MathJax.js` (CDN) | Fallback MathJax (TeX-AMS_HTML config) |
| `tablesort.min.js` (CDN) | Sortable HTML tables |
| `docs/javascript/tablesort.js` | Initialization for tablesort |

---

## URL Redirects

Old distributed URLs are preserved via the `redirects` plugin. The mapping is defined in [mkdocs.yml:145-165]():

| Old URL | New URL |
|---|---|
| `trulens/install` | `getting_started/install` |
| `trulens/core_concepts_feedback_functions` | `getting_started/core_concepts/feedback_functions` |
| `trulens/quickstart` | `getting_started/quickstarts/quickstart.ipynb` |
| `trulens/langchain_quickstart` | `examples/expositional/frameworks/langchain/langchain_quickstart.ipynb` |
| `trulens/llama_index_quickstart` | `examples/expositional/frameworks/llamaindex/llama_index_quickstart.ipynb` |
| `blog/otel_for_the_agentic_world` | `blog/posts/trulens_otel` |

---

## Home Page

The landing page at `docs/index.md` is backed by a custom Jinja2 template at [docs/overrides/home.html](). The override renders a full marketing page with:

- Announcement banner referencing OTEL compatibility
- Hero section with tagline and GitHub star CTA
- Feature grid (Evaluate / Iterate / Test)
- "How it works" diagram (`img/trulens-get-started.svg`)
- Use-case and trust sections

The custom HTML template inherits from the Material base and overrides the `announce` block and the `body` block. It is not rendered through the standard MkDocs page pipeline — it is a static HTML file served as the site root.

Sources: [docs/overrides/home.html:1-10](), [docs/overrides/home.html:53-165]()

---

## Building the Docs

The standard MkDocs workflow applies:

```sh
# Install dependencies (from the repo root)
pip install mkdocs-material mkdocstrings[python] mkdocs-gen-files \
    mkdocs-literate-nav mkdocs-jupyter mkdocs-include-markdown-plugin \
    mkdocs-redirects

# Serve locally with live reload
mkdocs serve

# Build static site
mkdocs build
```

The `watch` directive in [mkdocs.yml:45-46]() tells the dev server to watch the `src/` directory for changes so that live-reloaded API docs reflect edits to source code without a full restart.

Sources: [mkdocs.yml:45-46]()

---

# Page: Database Migrations and Versioning

# Database Migrations and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/experimental/test_otel_quickstart.ipynb](examples/experimental/test_otel_quickstart.ipynb)
- [src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py](src/connectors/snowflake/trulens/connectors/snowflake/snowflake_event_table_db.py)
- [src/core/trulens/core/database/base.py](src/core/trulens/core/database/base.py)
- [src/core/trulens/core/database/connector/base.py](src/core/trulens/core/database/connector/base.py)
- [src/core/trulens/core/database/connector/default.py](src/core/trulens/core/database/connector/default.py)
- [src/core/trulens/core/database/exceptions.py](src/core/trulens/core/database/exceptions.py)
- [src/core/trulens/core/database/legacy/migration.py](src/core/trulens/core/database/legacy/migration.py)
- [src/core/trulens/core/database/sqlalchemy.py](src/core/trulens/core/database/sqlalchemy.py)
- [src/core/trulens/core/feedback/feedback_function_input.py](src/core/trulens/core/feedback/feedback_function_input.py)
- [src/core/trulens/core/session.py](src/core/trulens/core/session.py)
- [src/core/trulens/experimental/otel_tracing/core/session.py](src/core/trulens/experimental/otel_tracing/core/session.py)
- [src/dashboard/trulens/dashboard/run.py](src/dashboard/trulens/dashboard/run.py)
- [src/dashboard/trulens/dashboard/utils/dashboard_utils.py](src/dashboard/trulens/dashboard/utils/dashboard_utils.py)
- [src/trulens_eval/trulens_eval/tru_custom_app.py](src/trulens_eval/trulens_eval/tru_custom_app.py)
- [tests/Jenkinsfile](tests/Jenkinsfile)
- [tests/e2e/golden/dummy.json](tests/e2e/golden/dummy.json)
- [tests/e2e/test_snowflake_ai_observability.py](tests/e2e/test_snowflake_ai_observability.py)
- [tests/e2e/test_snowflake_dashboard.py](tests/e2e/test_snowflake_dashboard.py)
- [tests/e2e/test_tru_session.py](tests/e2e/test_tru_session.py)
- [tests/unit/test_otel_get_records_and_feedback.py](tests/unit/test_otel_get_records_and_feedback.py)

</details>



This document describes TruLens's database migration and versioning system, which ensures database schema compatibility across different TruLens releases. This system manages schema evolution, detects version mismatches, and provides upgrade paths when breaking changes occur.

For general database connection and configuration, see [Session and Database Management](#2.3). For deployment strategies involving database setup, see [Development and Deployment](#7).

---

## Overview

TruLens uses a versioning system built on Alembic to track database schema changes and provide automated migration paths. The system supports both schema migrations (structural changes to tables and columns) and data migrations (transformations of existing data).

### Key Components

The migration system consists of several core components:

- **`SQLAlchemyDB`**: Main database implementation with migration methods
- **`DbRevisions`**: Manages revision tracking and upgrade paths
- **`DatabaseVersionException`**: Signals version compatibility issues
- **Migration modules**: Schema and data transformation logic

```mermaid
graph TB
    subgraph "Version Detection"
        CheckRev["check_db_revision()"]
        GetRev["get_db_revision()"]
        AlembicTable["alembic_version table"]
    end
    
    subgraph "Migration Execution"
        MigrateDB["migrate_database()"]
        UpgradeDB["db_migrations.upgrade_db()"]
        DataMigrate["data_migrations.data_migrate()"]
    end
    
    subgraph "Exception Handling"
        VersionException["DatabaseVersionException"]
        Ahead["Reason.AHEAD"]
        Behind["Reason.BEHIND"]
        Reconfig["Reason.RECONFIGURED"]
    end
    
    CheckRev --> AlembicTable
    CheckRev --> VersionException
    VersionException --> Ahead
    VersionException --> Behind
    VersionException --> Reconfig
    
    MigrateDB --> CheckRev
    Behind --> UpgradeDB
    UpgradeDB --> DataMigrate
    Reconfig --> MigrateDB
    
    GetRev --> AlembicTable
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:271-286](), [src/core/trulens/core/database/exceptions.py:1-67]()

---

## Database Revision Storage

TruLens stores the current database schema revision in an Alembic-managed table. The revision identifier is stored alongside a configurable table prefix, allowing multiple TruLens instances to coexist in the same database.

### Revision Table Structure

The `alembic_version` table (prefixed with `table_prefix`) stores:
- **`version_num`**: Current schema revision identifier

The table name follows the pattern: `{table_prefix}alembic_version` (e.g., `trulens_alembic_version` with default prefix).

```mermaid
graph LR
    subgraph "Database Tables"
        AlembicVer["trulens_alembic_version"]
        Records["trulens_records"]
        Feedbacks["trulens_feedbacks"]
        Apps["trulens_apps"]
    end
    
    subgraph "Revision Information"
        AlembicVer --> VersionNum["version_num: str"]
    end
    
    subgraph "Version Check Process"
        GetRev["get_db_revision()"]
        DbRevisions["DbRevisions.load()"]
        CurrentRev["current: Optional[str]"]
    end
    
    GetRev --> AlembicVer
    DbRevisions --> AlembicVer
    DbRevisions --> CurrentRev
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:280-285](), [src/core/trulens/core/database/base.py:40-44]()

---

## Version Checking System

Before any database operation, TruLens checks that the database schema matches the expected version for the installed TruLens release. This check is performed by `check_db_revision()`.

### DatabaseVersionException Reasons

The version check can detect three types of mismatches:

| Reason | Description | Action Required |
|--------|-------------|-----------------|
| `AHEAD` | Database schema is newer than TruLens expects | Upgrade TruLens package |
| `BEHIND` | Database schema is older than TruLens expects | Run `migrate_database()` |
| `RECONFIGURED` | Table prefix has changed | Run `migrate_database(prior_prefix=...)` |

```mermaid
graph TB
    Start["check_db_revision()"]
    GetCurrent["Get current DB revision"]
    GetExpected["Get expected TruLens revision"]
    Compare["Compare versions"]
    
    AheadCheck{"DB > Expected?"}
    BehindCheck{"DB < Expected?"}
    PrefixCheck{"Prefix changed?"}
    
    Success["Check passes"]
    RaiseAhead["Raise AHEAD exception"]
    RaiseBehind["Raise BEHIND exception"]
    RaiseReconfig["Raise RECONFIGURED exception"]
    
    Start --> GetCurrent
    GetCurrent --> GetExpected
    GetExpected --> Compare
    Compare --> AheadCheck
    
    AheadCheck -->|Yes| RaiseAhead
    AheadCheck -->|No| BehindCheck
    
    BehindCheck -->|Yes| RaiseBehind
    BehindCheck -->|No| PrefixCheck
    
    PrefixCheck -->|Yes| RaiseReconfig
    PrefixCheck -->|No| Success
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:271-278](), [src/core/trulens/core/database/exceptions.py:4-67]()

### Exception Handling in Initialization

When a version mismatch is detected during initialization, the system wraps the database in an `OpaqueWrapper` to prevent operations until the issue is resolved:

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant DefaultDBConnector
    participant SQLAlchemyDB
    participant OpaqueWrapper
    
    User->>TruSession: TruSession()
    TruSession->>DefaultDBConnector: __init__()
    DefaultDBConnector->>SQLAlchemyDB: from_tru_args()
    
    alt database_check_revision=True
        DefaultDBConnector->>SQLAlchemyDB: check_db_revision()
        SQLAlchemyDB-->>DefaultDBConnector: DatabaseVersionException
        DefaultDBConnector->>OpaqueWrapper: Wrap DB with exception
        OpaqueWrapper-->>DefaultDBConnector: OpaqueWrapper instance
    end
    
    DefaultDBConnector-->>TruSession: connector
    TruSession-->>User: session (with wrapped db)
    
    User->>TruSession: migrate_database()
    TruSession->>DefaultDBConnector: migrate_database()
    DefaultDBConnector->>OpaqueWrapper: unwrap()
    OpaqueWrapper->>SQLAlchemyDB: Unwrapped DB
    SQLAlchemyDB->>SQLAlchemyDB: Perform migration
```

**Sources**: [src/core/trulens/core/database/connector/default.py:80-85](), [src/core/trulens/core/session.py:544-558]()

---

## Migration Architecture

The migration system has two distinct phases: schema migration and data migration. Schema migrations use Alembic to modify table structures, while data migrations transform existing records to match new schemas.

### Schema Migration with Alembic

Schema migrations are managed through the `db_migrations` module, which provides an interface to Alembic:

```mermaid
graph TB
    subgraph "Migration Modules"
        Migrations["src/core/trulens/core/database/migrations/"]
        Init["__init__.py"]
        Data["data.py"]
    end
    
    subgraph "Schema Migration"
        UpgradeDB["upgrade_db(engine, revision, prefix)"]
        Alembic["Alembic API"]
        ConfigAPI["Config with script_location"]
        MigrationContext["MigrationContext"]
    end
    
    subgraph "Data Migration"
        DataMigrate["data_migrate(db, from_version)"]
        Transformers["Version-specific transformers"]
    end
    
    Migrations --> Init
    Migrations --> Data
    
    Init --> UpgradeDB
    UpgradeDB --> Alembic
    Alembic --> ConfigAPI
    Alembic --> MigrationContext
    
    Data --> DataMigrate
    DataMigrate --> Transformers
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:304-327]()

### DbRevisions Class

The `DbRevisions` class loads and manages revision information from the database:

```mermaid
classDiagram
    class DbRevisions {
        +Optional~str~ current
        +load(engine) DbRevisions$
        +get_revision_history(engine) List~str~$
    }
    
    class SQLAlchemyDB {
        +get_db_revision() Optional~str~
        +check_db_revision()
        +migrate_database(prior_prefix)
    }
    
    class DatabaseVersionException {
        +Reason reason
        +ahead()$
        +behind()$
        +reconfigured(prior_prefix)$
    }
    
    SQLAlchemyDB ..> DbRevisions : uses
    SQLAlchemyDB ..> DatabaseVersionException : raises
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:280-285](), [src/core/trulens/core/database/sqlalchemy.py:304-327]()

---

## Migration Execution Flow

When `migrate_database()` is called, TruLens executes a multi-step process to safely upgrade the database.

### Step-by-Step Migration Process

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant SQLAlchemyDB
    participant DbRevisions
    participant Alembic
    participant DataMigrations
    participant DB as Database
    
    User->>TruSession: migrate_database()
    TruSession->>SQLAlchemyDB: migrate_database(prior_prefix)
    
    SQLAlchemyDB->>SQLAlchemyDB: check_db_revision()
    
    alt BEHIND exception
        SQLAlchemyDB->>DbRevisions: load(engine)
        DbRevisions->>DB: Query alembic_version
        DB-->>DbRevisions: current version
        DbRevisions-->>SQLAlchemyDB: from_version
        
        Note over SQLAlchemyDB: Schema Migration
        SQLAlchemyDB->>Alembic: upgrade_db(engine, "head", prefix)
        Alembic->>DB: ALTER TABLE statements
        DB-->>Alembic: Success
        
        SQLAlchemyDB->>SQLAlchemyDB: _reload_engine()
        
        Note over SQLAlchemyDB: Data Migration
        SQLAlchemyDB->>DataMigrations: data_migrate(self, from_version)
        DataMigrations->>DB: Transform existing data
        DB-->>DataMigrations: Success
        
    else RECONFIGURED exception
        Note over SQLAlchemyDB: Rename tables with new prefix
        SQLAlchemyDB->>DB: ALTER TABLE old_name RENAME TO new_name
        DB-->>SQLAlchemyDB: Success
    end
    
    SQLAlchemyDB-->>TruSession: Migration complete
    TruSession-->>User: Success
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:287-372](), [src/core/trulens/core/session.py:544-558]()

### Handling Different Exception Reasons

The migration process handles each version exception reason differently:

| Exception Reason | Migration Action |
|------------------|------------------|
| **BEHIND** | Execute schema migration via Alembic `upgrade_db()`, then run data migrations |
| **RECONFIGURED** | Rename all tables from `{prior_prefix}*` to `{current_prefix}*` using SQL ALTER statements |
| **AHEAD** | Re-raise exception with message to upgrade TruLens package |

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:302-372]()

---

## Table Prefix Reconfiguration

TruLens allows the database table prefix to be changed via the `table_prefix` parameter. When detected, the system automatically renames all tables to use the new prefix.

### Prefix Change Detection and Handling

```mermaid
graph TB
    Init["Initialize SQLAlchemyDB with new prefix"]
    CheckRev["check_db_revision()"]
    DetectPrefix["Detect prefix mismatch"]
    FindOldPrefix["Search for old *alembic_version table"]
    
    RaiseReconfig["Raise RECONFIGURED exception"]
    CallMigrate["User calls migrate_database()"]
    
    RenameLoop["For each table:"]
    GetOldName["old_name = prior_prefix + base_name"]
    GetNewName["new_name = current_prefix + base_name"]
    ExecuteRename["ALTER TABLE old_name RENAME TO new_name"]
    
    Init --> CheckRev
    CheckRev --> DetectPrefix
    DetectPrefix --> FindOldPrefix
    FindOldPrefix --> RaiseReconfig
    RaiseReconfig --> CallMigrate
    CallMigrate --> RenameLoop
    RenameLoop --> GetOldName
    GetOldName --> GetNewName
    GetNewName --> ExecuteRename
```

**Tables renamed during reconfiguration**:
- `alembic_version`
- All ORM-defined tables (`records`, `apps`, `feedbacks`, `feedback_definitions`, etc.)

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:336-372]()

### Code Example: Table Renaming Logic

The renaming logic iterates through all known tables:

[src/core/trulens/core/database/sqlalchemy.py:350-368]()

```python
with self.engine.connect() as c:
    for table_name in ["alembic_version"] + [
        c._table_base_name
        for c in self.orm.registry.values()
        if hasattr(c, "_table_base_name")
    ]:
        old_version_table = f"{prior_prefix}{table_name}"
        new_version_table = f"{self.table_prefix}{table_name}"
        
        c.execute(
            sql_text(
                """ALTER TABLE %s RENAME TO %s;"""
                % (old_version_table, new_version_table)
            )
        )
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:350-368]()

---

## Legacy Database Support

TruLens maintains backward compatibility with pre-SQLAlchemy databases through the `legacy.migration` module. This module is primarily for historical compatibility and should not require changes.

### Legacy Migration System

The legacy system tracks versions using a simple list:

```python
migration_versions: List[str] = ["1.4.9"]
```

**Legacy support characteristics**:
- Pre-dates Alembic-based migrations
- Used for very old TruLens versions (< 1.4.9)
- Cannot migrate legacy SQLite databases in modern TruLens
- Raises `RuntimeError` if legacy SQLite detected during migration

```mermaid
graph TB
    LegacyCheck["Check if legacy SQLite"]
    IsLegacy{"is_legacy_sqlite()?"}
    RaiseError["Raise RuntimeError:<br/>Migration not supported"]
    ModernFlow["Continue with Alembic migration"]
    
    LegacyCheck --> IsLegacy
    IsLegacy -->|Yes| RaiseError
    IsLegacy -->|No| ModernFlow
```

**Sources**: [src/core/trulens/core/database/legacy/migration.py:1-10](), [src/core/trulens/core/database/sqlalchemy.py:307-312]()

---

## Common Migration Scenarios

### Scenario 1: Fresh Installation

No migration needed. The database is created with the current schema.

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant SQLAlchemyDB
    
    User->>TruSession: TruSession()
    TruSession->>SQLAlchemyDB: Initialize DB
    SQLAlchemyDB->>SQLAlchemyDB: Create tables with current schema
    SQLAlchemyDB->>SQLAlchemyDB: Write current version to alembic_version
    SQLAlchemyDB-->>User: Ready to use
```

### Scenario 2: TruLens Package Update (Behind)

User updates TruLens package to a newer version that requires database migration.

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant SQLAlchemyDB
    
    User->>TruSession: TruSession()
    TruSession->>SQLAlchemyDB: check_db_revision()
    SQLAlchemyDB-->>TruSession: DatabaseVersionException(BEHIND)
    TruSession-->>User: Exception with migration message
    
    User->>TruSession: migrate_database()
    TruSession->>SQLAlchemyDB: migrate_database()
    SQLAlchemyDB->>SQLAlchemyDB: upgrade_db(revision="head")
    SQLAlchemyDB->>SQLAlchemyDB: data_migrate()
    SQLAlchemyDB-->>User: Migration complete
```

### Scenario 3: Prefix Change (Reconfigured)

User changes `table_prefix` parameter to separate multiple TruLens instances.

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant SQLAlchemyDB
    
    User->>TruSession: TruSession(database_prefix="new_prefix_")
    TruSession->>SQLAlchemyDB: Initialize with new prefix
    SQLAlchemyDB->>SQLAlchemyDB: check_db_revision()
    SQLAlchemyDB-->>TruSession: DatabaseVersionException(RECONFIGURED)
    TruSession-->>User: Exception with prior_prefix
    
    User->>TruSession: migrate_database(prior_prefix="old_prefix_")
    TruSession->>SQLAlchemyDB: migrate_database(prior_prefix="old_prefix_")
    SQLAlchemyDB->>SQLAlchemyDB: Rename all tables
    SQLAlchemyDB-->>User: Reconfiguration complete
```

### Scenario 4: Downgrade Attempt (Ahead)

User tries to use an older TruLens version with a newer database.

```mermaid
sequenceDiagram
    participant User
    participant TruSession
    participant SQLAlchemyDB
    
    User->>TruSession: TruSession()
    TruSession->>SQLAlchemyDB: check_db_revision()
    SQLAlchemyDB-->>TruSession: DatabaseVersionException(AHEAD)
    TruSession-->>User: Exception: Upgrade TruLens package
    
    Note over User: Cannot proceed without upgrading
```

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:287-372](), [src/core/trulens/core/database/exceptions.py:31-66]()

---

## Dashboard Integration

The dashboard checks database revision status during startup to ensure compatibility:

```mermaid
graph LR
    DashboardStart["Dashboard Startup"]
    GetSession["get_session()"]
    CheckRevision["connector.db.check_db_revision()"]
    
    VersionOK{"Version OK?"}
    RenderDashboard["Render Dashboard"]
    ShowError["Display Error Message"]
    
    DashboardStart --> GetSession
    GetSession --> CheckRevision
    CheckRevision --> VersionOK
    VersionOK -->|Yes| RenderDashboard
    VersionOK -->|No| ShowError
```

**Sources**: [src/dashboard/trulens/dashboard/run.py:75-78]()

---

## API Reference

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `check_db_revision()` | `DB` base class | Verify database version matches expected |
| `get_db_revision()` | `DB` base class | Return current database revision string |
| `migrate_database(prior_prefix)` | `DB` base class | Execute migration to current version |
| `reset_database()` | `DB` base class | Drop all tables and recreate with current schema |

### DatabaseVersionException Methods

| Method | Returns | Purpose |
|--------|---------|---------|
| `DatabaseVersionException.ahead()` | Exception instance | Create AHEAD exception |
| `DatabaseVersionException.behind()` | Exception instance | Create BEHIND exception |
| `DatabaseVersionException.reconfigured(prior_prefix)` | Exception instance | Create RECONFIGURED exception |

**Sources**: [src/core/trulens/core/database/base.py:107-143](), [src/core/trulens/core/database/exceptions.py:31-66]()

---

## Migration Best Practices

1. **Always backup data before migration**: While migrations are tested, backups provide safety.

2. **Use `reset_database()` for development**: During development, resetting is faster than migration.

3. **Specify `prior_prefix` when changing prefixes**: This ensures correct table renaming.

4. **Check revision before major operations**: Use `get_db_revision()` to verify state.

5. **Never downgrade TruLens with existing data**: Downgrades are not supported; use AHEAD exception as a signal.

**Sources**: [src/core/trulens/core/database/sqlalchemy.py:374-389]()
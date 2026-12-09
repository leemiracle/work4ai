<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 1 Overview · fetched 2026-11-28 -->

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


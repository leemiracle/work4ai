<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 5 User Interfaces · fetched 2026-11-28 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 5 Tracing and Observability · fetched 2026-11-13 -->

# Tracing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/model_integrations/utils.py](deepeval/model_integrations/utils.py)
- [deepeval/openai/extractors.py](deepeval/openai/extractors.py)
- [deepeval/openai/patch.py](deepeval/openai/patch.py)
- [deepeval/openai/utils.py](deepeval/openai/utils.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/trace_context.py](deepeval/tracing/trace_context.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_anthropic/conftest.py](tests/test_integrations/test_anthropic/conftest.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_completion.py](tests/test_integrations/test_openai/test_tool_call_flow_completion.py)
- [tests/test_integrations/test_openai/test_tool_call_flow_response.py](tests/test_integrations/test_openai/test_tool_call_flow_response.py)

</details>



DeepEval's tracing system enables monitoring and evaluation of LLM applications at the component level through span-based instrumentation. The system captures execution traces, supports multiple framework integrations (LangChain, LlamaIndex, PydanticAI, OpenTelemetry), and enables both development-time evaluation and production monitoring.

The tracing system integrates with DeepEval's evaluation engine to enable component-level metrics, trace-based evaluations, and production observability through the Confident AI platform.

For the overall evaluation workflow, see [Core Evaluation System](#2). For metrics used within tracing, see [Metrics System](#3).

## Architecture Overview

DeepEval's tracing system uses a hierarchical span-based model managed by the `TraceManager` singleton (`trace_manager`). Each instrumented function creates a span within a trace, forming a tree structure that represents execution flow.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "User Code"
        UserApp["@observe decorated functions"]
        UpdateFns["update_current_span()<br/>update_current_trace()<br/>update_llm_span()"]
    end
    
    subgraph "Context Layer - deepeval.tracing.context"
        CSC["current_span_context:<br/>ContextVar[BaseSpan]"]
        CTC["current_trace_context:<br/>ContextVar[Trace]"]
    end
    
    subgraph "Core Engine - deepeval.tracing.tracing"
        Observer["Observer class<br/>__enter__/__exit__"]
        TM["trace_manager:<br/>TraceManager singleton"]
        Queue["_trace_queue:<br/>queue.Queue"]
        Worker["_worker_thread:<br/>_process_trace_queue()"]
    end
    
    subgraph "Span Hierarchy - deepeval.tracing.types"
        BaseSpan["BaseSpan"]
        AgentSpan["AgentSpan"]
        LlmSpan["LlmSpan"]
        RetrieverSpan["RetrieverSpan"]
        ToolSpan["ToolSpan"]
        Trace["Trace<br/>root_spans: List[BaseSpan]"]
    end
    
    subgraph "Integrations"
        OTEL["ConfidentSpanExporter<br/>(OpenTelemetry)"]
        LC["CallbackHandler<br/>(LangChain)"]
        PAI["DeepEvalInstrumentationSettings<br/>(PydanticAI)"]
    end
    
    subgraph "Persistence - deepeval.tracing.api"
        TraceApi["TraceApi<br/>create_trace_api()"]
        API["Confident AI API<br/>POST /traces"]
    end
    
    UserApp --> Observer
    UpdateFns --> CSC
    UpdateFns --> CTC
    
    Observer --> CSC
    Observer --> CTC
    Observer --> TM
    
    TM --> BaseSpan
    TM --> AgentSpan
    TM --> LlmSpan
    TM --> RetrieverSpan
    TM --> ToolSpan
    TM --> Trace
    
    TM --> Queue
    Queue --> Worker
    Worker --> TraceApi
    TraceApi --> API
    
    OTEL --> TM
    LC --> TM
    PAI --> OTEL
```

The system maintains active traces in `trace_manager.active_traces` (Dict[str, Trace]) and active spans in `trace_manager.active_spans` (Dict[str, BaseSpan]). Completed traces are moved to `trace_manager.traces` (List[Trace]).

Sources: [deepeval/tracing/tracing.py:170-212](), [deepeval/tracing/types.py:87-205](), [deepeval/tracing/context.py:18-61]()

### Span Type Hierarchy

```mermaid
classDiagram
    class BaseSpan {
        +uuid: str
        +status: TraceSpanStatus
        +children: List[BaseSpan]
        +trace_uuid: str
        +parent_uuid: Optional[str]
        +start_time: float
        +end_time: float
        +name: Optional[str]
        +input: Optional[Any]
        +output: Optional[Any]
        +metrics: Optional[List[BaseMetric]]
    }
    
    class AgentSpan {
        +available_tools: List[str]
        +agent_handoffs: List[str]
    }
    
    class LlmSpan {
        +model: Optional[str]
        +prompt: Optional[Prompt]
        +input_token_count: Optional[float]
        +output_token_count: Optional[float]
        +cost_per_input_token: Optional[float]
        +cost_per_output_token: Optional[float]
        +token_intervals: Optional[Dict]
    }
    
    class RetrieverSpan {
        +embedder: Optional[str]
        +top_k: Optional[int]
        +chunk_size: Optional[int]
    }
    
    class ToolSpan {
        +name: str
        +description: Optional[str]
    }
    
    BaseSpan <|-- AgentSpan
    BaseSpan <|-- LlmSpan
    BaseSpan <|-- RetrieverSpan
    BaseSpan <|-- ToolSpan
```

All span types inherit from `BaseSpan` (defined in `deepeval.tracing.types`). Each type-specific span adds fields relevant to its operation (e.g., `LlmSpan` tracks token counts and costs, `RetrieverSpan` tracks embedder settings).

Sources: [deepeval/tracing/types.py:87-180]()

### Trace Lifecycle

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Obs as "Observer.__enter__"
    participant CTX as "current_trace_context<br/>current_span_context"
    participant TM as "trace_manager"
    participant Trace as "Trace instance"
    
    App->>Obs: Call @observe function
    Obs->>CTX: current_trace_context.get()
    
    alt No active trace
        Obs->>TM: start_new_trace()
        TM->>Trace: Create Trace(uuid=...)
        TM->>TM: active_traces[uuid] = trace
        TM->>TM: traces.append(trace)
        Obs->>CTX: current_trace_context.set(trace)
    end
    
    Obs->>Obs: create_span_instance()
    Obs->>TM: add_span(span)
    Obs->>TM: add_span_to_trace(span)
    TM->>Trace: root_spans.append(span) OR<br/>parent.children.append(span)
    Obs->>CTX: current_span_context.set(span)
    
    Obs->>App: Execute function
    App-->>Obs: Return result
    
    Obs->>Obs: Observer.__exit__
    Obs->>TM: remove_span(uuid)
    Obs->>CTX: current_span_context.set(parent OR None)
    
    alt Root span completed
        Obs->>TM: end_trace(trace_uuid)
        TM->>TM: del active_traces[uuid]
        TM->>TM: post_trace(trace)
    end
```

The `Observer` class manages span lifecycle through context manager methods `__enter__` and `__exit__`. When a function with `@observe` executes, the Observer creates a span, sets it as the current span context, executes the function, then cleans up and restores the parent span context.

Sources: [deepeval/tracing/tracing.py:838-909](), [deepeval/tracing/tracing.py:910-992](), [deepeval/tracing/tracing.py:270-320]()

## The @observe Decorator

The `@observe` decorator is the primary instrumentation interface. It wraps functions to create spans automatically and supports sync/async functions, generators, and all span types.

### Decorator Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `type` | `str \| None` | Span type: "agent", "llm", "retriever", "tool" | `@observe(type="llm")` |
| `metrics` | `List[BaseMetric] \| List[str]` | Metrics to evaluate on this span | `@observe(metrics=[AnswerRelevancyMetric()])` |
| `metric_collection` | `str \| None` | Named metric collection from Confident AI | `@observe(metric_collection="My Collection")` |
| `name` | `str \| None` | Custom span name (defaults to function name) | `@observe(name="custom_retriever")` |
| `**kwargs` | `Any` | Type-specific attributes (e.g., `model`, `embedder`) | `@observe(type="llm", model="gpt-4o")` |

Type-specific kwargs are used to populate span fields based on span type (e.g., `model` for `LlmSpan`, `embedder` for `RetrieverSpan`).

### Function Type Detection and Wrapping

```mermaid
flowchart TD
    OD["@observe(type, metrics, ...)"] --> FI["inspect function"]
    
    FI --> IAG{"asyncio.iscoroutinefunction()?"}
    IAG -->|Yes| AW["async_wrapper()"]
    IAG -->|No| IAA{"inspect.isasyncgenfunction()?"}
    
    IAA -->|Yes| AGW["asyncgen_wrapper()"]
    IAA -->|No| ISG{"inspect.isgeneratorfunction()?"}
    
    ISG -->|Yes| SGW["syncgen_wrapper()"]
    ISG -->|No| SW["sync_wrapper()"]
    
    AW --> ObsEnter["Observer().__enter__"]
    AGW --> ObsEnter
    SGW --> ObsEnter
    SW --> ObsEnter
    
    ObsEnter --> FuncExec["Execute wrapped function"]
    FuncExec --> ObsExit["Observer().__exit__"]
    
    ObsExit --> Result["Return result"]
```

The decorator uses `inspect` module functions to detect function types and wraps them appropriately:
- `async_wrapper`: For async functions [deepeval/tracing/tracing.py:973-1073]()
- `asyncgen_wrapper`: For async generators (uses `_ObservedAsyncGenIter`) [deepeval/tracing/tracing.py:1074-1235]()
- `syncgen_wrapper`: For sync generators [deepeval/tracing/tracing.py:1237-1335]()
- `sync_wrapper`: For regular sync functions [deepeval/tracing/tracing.py:1337-1451]()

Sources: [deepeval/tracing/tracing.py:946-1451](), [deepeval/tracing/tracing.py:93-169]()

## TraceManager

The `TraceManager` class [deepeval/tracing/tracing.py:170-793]() is the singleton coordinator managing all tracing operations, trace lifecycle, span relationships, and asynchronous posting to Confident AI.

### TraceManager State and Configuration

Key state management:
- **Active execution**: `active_traces` and `active_spans` track in-progress traces/spans [deepeval/tracing/tracing.py:173-176]()
- **Completed traces**: `traces` stores all completed traces [deepeval/tracing/tracing.py:172]()
- **Worker thread**: `_trace_queue` holds traces to post, `_worker_thread` runs background processing [deepeval/tracing/tracing.py:180-181]()
- **Evaluation mode**: `eval_session` object groups per-evaluation-run state [deepeval/tracing/tracing.py:212]()

Sources: [deepeval/tracing/tracing.py:170-216]()

### Asynchronous Trace Posting

The worker thread system ensures non-blocking trace posting:
1. **post_trace()** [deepeval/tracing/tracing.py:411-432]() validates settings and adds trace to queue.
2. **_process_trace_queue()** [deepeval/tracing/tracing.py:434-549]() runs in background thread with async event loop.
3. **_a_send_trace()** [deepeval/tracing/tracing.py:447-503]() sends individual traces via async API calls to `Endpoints.TRACE_ENDPOINT`.

Sources: [deepeval/tracing/tracing.py:411-549](), [deepeval/confident/api.py:34]()

## Context Management

DeepEval uses Python's `contextvars` module [deepeval/tracing/context.py:18-61]() to maintain thread-safe and async-safe context for current spans and traces.

### Update Functions

| Function | Purpose | Key Parameters | Defined At |
|----------|---------|----------------|------------|
| `update_current_span()` | Updates current span fields | `input`, `output`, `metadata`, `test_case` | [deepeval/tracing/context.py:64-118]() |
| `update_current_trace()` | Updates current trace fields | `name`, `tags`, `metadata`, `thread_id` | [deepeval/tracing/context.py:120-185]() |
| `update_llm_span()` | Updates LlmSpan-specific fields | `model`, `prompt`, `input_token_count` | [deepeval/tracing/context.py:187-213]() |

Sources: [deepeval/tracing/context.py:64-213]()

## Framework Integrations

DeepEval integrates with LLM frameworks through specialized handlers and instrumentators.

### PydanticAI Integration
The `DeepEvalInstrumentationSettings` [deepeval/integrations/pydantic_ai/instrumentator.py:126-218]() wires DeepEval's OTel pipeline into PydanticAI agents. It registers the `ConfidentSpanExporter` and `ContextAwareSpanProcessor` to capture agent execution.

### OpenAI Integration
DeepEval provides monkey patching for OpenAI clients [deepeval/openai/patch.py:29-92](). It wraps `Completions.create` and `AsyncCompletions.create` to automatically generate `LlmSpan` objects within an active trace.

Sources: [deepeval/integrations/pydantic_ai/instrumentator.py:126-218](), [deepeval/openai/patch.py:29-92]()

## OpenTelemetry Integration

DeepEval supports OpenTelemetry through the `ConfidentSpanExporter` [deepeval/tracing/otel/exporter.py:96-261](). This exporter converts OTel `ReadableSpan` objects into DeepEval `BaseSpan` subtypes.

### Conversion Logic
- **Span Type Mapping**: `check_span_type_from_gen_ai_attributes` infers span types from OTel attributes [deepeval/tracing/otel/exporter.py:30]().
- **Metric Propagation**: Uses a `_pending_metrics_overlay` to side-channel `BaseMetric` objects into the OTel pipeline [deepeval/tracing/otel/utils.py:23-38]().

Sources: [deepeval/tracing/otel/exporter.py:96-261](), [deepeval/tracing/otel/utils.py:23-38]()

## Child Pages
- [Trace Manager and Observer](#5.1) — Document TraceManager, @observe decorator, span lifecycle, and context propagation
- [Span Types and Hierarchy](#5.2) — Explain BaseSpan, LlmSpan, AgentSpan, ToolSpan, RetrieverSpan and parent-child relationships
- [Framework Integrations](#5.3) — Document LangChain CallbackHandler, LlamaIndex integration, CrewAI handler, PydanticAI instrumentator, OpenAI Agents, Strands, Google ADK, AgentCore, and framework adapter patterns
- [OpenTelemetry Integration](#5.4) — Explain ConfidentSpanExporter, ReadableSpan processing, OTel instrumentation support, and AgentCore/OpenInference/Strands integrations
- [Traced Evaluation and Metrics](#5.5) — Document evaluating traces with metrics, span-level vs trace-level evaluation, offline evals (evaluate_span, evaluate_thread), and metric collections
- [Production Monitoring](#5.6) — Explain online evaluations, trace posting, human feedback annotation (send_annotation), and production monitoring with Confident AI

---


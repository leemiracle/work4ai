<!-- source: DeepWiki mcp.deepwiki.com · repo truera/trulens · page 6 Advanced Features · fetched 2026-11-28 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 9 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ragas/_analytics.py](src/ragas/_analytics.py)
- [src/ragas/evaluation.py](src/ragas/evaluation.py)
- [src/ragas/metrics/__init__.py](src/ragas/metrics/__init__.py)
- [src/ragas/metrics/base.py](src/ragas/metrics/base.py)
- [src/ragas/testset/graph.py](src/ragas/testset/graph.py)
- [src/ragas/testset/synthesizers/multi_hop/abstract.py](src/ragas/testset/synthesizers/multi_hop/abstract.py)
- [src/ragas/testset/synthesizers/multi_hop/specific.py](src/ragas/testset/synthesizers/multi_hop/specific.py)
- [src/ragas/testset/synthesizers/single_hop/specific.py](src/ragas/testset/synthesizers/single_hop/specific.py)
- [src/ragas/testset/transforms/splitters/headline.py](src/ragas/testset/transforms/splitters/headline.py)
- [src/ragas/utils.py](src/ragas/utils.py)
- [tests/benchmarks/benchmark_eval.py](tests/benchmarks/benchmark_eval.py)
- [tests/unit/test_analytics.py](tests/unit/test_analytics.py)
- [tests/unit/test_graph.py](tests/unit/test_graph.py)
- [tests/unit/test_knowledge_graph_clusters.py](tests/unit/test_knowledge_graph_clusters.py)
- [tests/unit/test_knowledge_graph_save.py](tests/unit/test_knowledge_graph_save.py)
- [tests/unit/test_multi_hop_query_synthesizer.py](tests/unit/test_multi_hop_query_synthesizer.py)
- [tests/unit/test_single_hop_query_synthesizer.py](tests/unit/test_single_hop_query_synthesizer.py)

</details>



This page documents advanced capabilities in Ragas for production deployments and human-in-the-loop workflows. These features enable cost monitoring, callback-based observability, annotation collection for metric training, and usage analytics.

For basic evaluation workflows, see [Core Evaluation System](#2). For prompt customization, see [Prompt Management System](#5). For framework integrations, see [Framework Integrations](#8).

---

## Overview of Advanced Capabilities

Ragas provides four main categories of advanced features:

| Feature Category | Primary Use Case | Key Components |
|-----------------|------------------|----------------|
| **Cost Tracking** | Monitor LLM token usage and costs | `TokenUsageParser`, `CostCallbackHandler`, `total_tokens()`, `total_cost()` |
| **Callbacks** | Observability and tracing | `RagasTracer`, `ChainRun`, `parse_run_traces()` |
| **Annotations** | Human feedback and metric training | `PromptAnnotation`, `SampleAnnotation`, `MetricAnnotation` |
| **Analytics** | Usage tracking and telemetry | `AnalyticsBatcher`, `BaseEvent`, `RAGAS_DO_NOT_TRACK` |

These features are designed to be optional and non-intrusive. All analytics tracking respects user privacy through opt-out mechanisms.

---

## Cost Tracking and Token Usage

### Token Usage Architecture

```mermaid
graph TB
    subgraph "User Code"
        Eval["evaluate()<br/>or TestsetGenerator"]
        Parser["TokenUsageParser<br/>(user-provided function)"]
    end
    
    subgraph "LLM Execution"
        LLMCall["LLM.generate_prompt()"]
        LLMResult["LLMResult<br/>(from langchain)"]
    end
    
    subgraph "Cost Tracking System"
        CostCB["CostCallbackHandler"]
        TokenUsage["TokenUsage<br/>(input_tokens, output_tokens, model)"]
    end
    
    subgraph "Results"
        EvalResult["EvaluationResult<br/>or Testset"]
        TotalTokens["total_tokens()"]
        TotalCost["total_cost()"]
    end
    
    Eval -->|"token_usage_parser=Parser"| CostCB
    LLMCall --> LLMResult
    LLMResult --> Parser
    Parser --> TokenUsage
    TokenUsage --> CostCB
    CostCB -->|"stored in cost_cb"| EvalResult
    EvalResult --> TotalTokens
    EvalResult --> TotalCost
```

**Token Usage Parser Pattern**

A `TokenUsageParser` is a function that extracts token counts from LLM responses:

```python
# Type signature
TokenUsageParser = Callable[[LLMResult], TokenUsage]
```

The system provides pre-built parsers like `get_token_usage_for_openai` for common providers. Custom parsers can be implemented for any LLM provider that returns token usage information.

Sources: [src/ragas/dataset_schema.py:412-553](), [docs/howtos/applications/_cost.md:1-148]()

---

### EvaluationResult Cost Methods

The `EvaluationResult` class provides two methods for cost analysis:

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `total_tokens()` | None | `TokenUsage` or `List[TokenUsage]` | Get total tokens consumed across all metrics |
| `total_cost()` | `cost_per_input_token`, `cost_per_output_token`, `per_model_costs` | `float` | Calculate total cost based on pricing |

**Key Implementation Details:**

1. **Cost Callback Requirement**: Both methods raise `ValueError` if `cost_cb` is `None`, which occurs when no `token_usage_parser` was provided to `evaluate()`

2. **Per-Model Pricing**: The `total_cost()` method accepts `per_model_costs` dictionary to handle scenarios where different models are used (e.g., GPT-4 for some metrics, GPT-3.5 for others)

3. **Storage**: Token usage is accumulated in the `CostCallbackHandler` instance stored in `EvaluationResult.cost_cb`

**Example Usage Pattern:**

```python
# During evaluation
result = evaluate(
    dataset,
    metrics=[Faithfulness(), ContextPrecision()],
    token_usage_parser=get_token_usage_for_openai
)

# After evaluation
tokens = result.total_tokens()  # TokenUsage(input_tokens=25097, output_tokens=3757)
cost = result.total_cost(
    cost_per_input_token=5/1e6,  # $5 per 1M tokens
    cost_per_output_token=15/1e6  # $15 per 1M tokens
)
```

Sources: [src/ragas/dataset_schema.py:498-553](), [docs/howtos/applications/_cost.md:36-97]()

---

### Testset Generation Cost Tracking

The `Testset` class provides identical cost tracking methods:

```mermaid
graph LR
    subgraph "TestsetGenerator"
        Gen["generate()<br/>token_usage_parser=parser"]
    end
    
    subgraph "Testset Result"
        TS["Testset<br/>cost_cb: CostCallbackHandler"]
        TT["total_tokens()"]
        TC["total_cost()"]
    end
    
    Gen --> TS
    TS --> TT
    TS --> TC
```

**Implementation Notes:**

- Cost tracking is **only for query generation**, not graph transformations
- The `token_usage_parser` is passed to `TestsetGenerator.generate()`, not the constructor
- Same error handling as `EvaluationResult`: raises `ValueError` if parser wasn't provided

Sources: [src/ragas/testset/synthesizers/testset_schema.py:110-136](), [docs/howtos/applications/_cost.md:99-147]()

---

## Annotation and Human Feedback

### Annotation Schema Hierarchy

```mermaid
graph TB
    subgraph "Root Container"
        MA["MetricAnnotation<br/>root: Dict[str, List[SampleAnnotation]]"]
    end
    
    subgraph "Metric-Specific Container"
        SMA["SingleMetricAnnotation<br/>name: str<br/>samples: List[SampleAnnotation]"]
    end
    
    subgraph "Sample-Level Annotation"
        SA["SampleAnnotation<br/>metric_input: Dict<br/>metric_output: float<br/>prompts: Dict[str, PromptAnnotation]<br/>is_accepted: bool<br/>target: Optional[float]"]
    end
    
    subgraph "Prompt-Level Annotation"
        PA["PromptAnnotation<br/>prompt_input: Dict<br/>prompt_output: Dict<br/>edited_output: Optional[Dict]"]
    end
    
    MA -->|"__getitem__(metric_name)"| SMA
    SMA -->|"samples[i]"| SA
    SA -->|"prompts[prompt_name]"| PA
```

**Annotation System Purpose:**

The annotation system enables human-in-the-loop metric refinement by capturing:

1. **Metric Evaluation Data**: Input features and computed scores
2. **Prompt Execution Details**: LLM inputs/outputs for each prompt used
3. **Human Feedback**: Acceptance status and corrected target values
4. **Edited Outputs**: Human-corrected prompt responses for training

Sources: [src/ragas/dataset_schema.py:555-661]()

---

### PromptAnnotation Structure

The `PromptAnnotation` class stores individual prompt execution details:

| Field | Type | Purpose |
|-------|------|---------|
| `prompt_input` | `Dict[str, Any]` | Variables passed to the prompt template |
| `prompt_output` | `Dict[str, Any]` | Structured output from LLM (parsed Pydantic model) |
| `edited_output` | `Optional[Dict[str, Any]]` | Human-corrected version of `prompt_output` |

**Key Characteristics:**

- Immutable input/output capture for reproducibility
- `edited_output` is `None` until human review occurs
- Dictionary access via `__getitem__` for convenient field access
- Used in metric training pipelines to align LLM outputs with human judgments

Sources: [src/ragas/dataset_schema.py:555-562]()

---

### SampleAnnotation and Acceptance Workflow

The `SampleAnnotation` class represents a single evaluation sample with human feedback:

```mermaid
graph LR
    subgraph "Sample Annotation"
        MI["metric_input<br/>{user_input, response, contexts, ...}"]
        MO["metric_output<br/>computed score"]
        Prompts["prompts<br/>Dict[str, PromptAnnotation]"]
        Accept["is_accepted<br/>bool"]
        Target["target<br/>Optional[float]"]
    end
    
    MI --> Prompts
    Prompts --> MO
    MO --> Accept
    Accept -->|"if rejected"| Target
```

**Workflow Pattern:**

1. **Automatic Collection**: During evaluation, Ragas captures `metric_input`, `metric_output`, and all `prompts` executed
2. **Human Review**: Annotator reviews the sample and sets `is_accepted = True/False`
3. **Target Correction**: If rejected, annotator provides correct `target` score
4. **Prompt Editing**: Annotator can set `edited_output` on individual `PromptAnnotation` objects to correct LLM reasoning

**Dictionary Access Pattern:**

```python
sample["metric_output"]  # Accesses sample.metric_output
sample["is_accepted"]    # Accesses sample.is_accepted
```

Sources: [src/ragas/dataset_schema.py:564-573]()

---

### MetricAnnotation and Batch Operations

The `MetricAnnotation` class provides root-level organization and I/O:

**Loading Annotations:**

```mermaid
graph TB
    JSON["JSON File<br/>{metric1: [...], metric2: [...]}"]
    MA["MetricAnnotation.from_json(path, metric_name)"]
    SMA["SingleMetricAnnotation"]
    
    JSON --> MA
    MA -->|"[metric_name]"| SMA
```

**SingleMetricAnnotation Operations:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `filter(function)` | Select samples matching predicate | `function: Callable[[SampleAnnotation], bool]` |
| `sample(n, stratify_key)` | Random sampling with optional stratification | `n: int`, `stratify_key: Optional[str]` |
| `batch(batch_size)` | Create simple batches | `batch_size: int`, `drop_last_batch: bool` |
| `stratified_batches()` | Create balanced batches by class | `batch_size: int`, `stratify_key: str`, `replace: bool` |
| `get_prompt_annotations()` | Extract all accepted prompt annotations | None |
| `to_evaluation_dataset()` | Convert back to `EvaluationDataset` | None |

**Stratified Sampling Algorithm:**

The `sample()` method with `stratify_key` ensures proportional representation:

1. Group samples by `stratify_key` value (e.g., `metric_output` for binary metrics)
2. Calculate class proportions in full dataset
3. Sample from each class proportionally to maintain distribution
4. Handle rounding to ensure exactly `n` samples

**Stratified Batching Algorithm:**

The `stratified_batches()` method creates balanced mini-batches:

1. Determine `samples_per_class_per_batch` based on class distribution
2. For each batch, take proportional samples from each class
3. Shuffle within batch to mix classes
4. Optional `replace=True` allows reusing samples to fill batches

Sources: [src/ragas/dataset_schema.py:575-838](), [tests/unit/test_dataset_schema.py:48-71]()

---

### Annotation Use Cases

**Metric Training Pipeline:**

```mermaid
graph TB
    Eval["Initial Evaluation<br/>Collect annotations"]
    Review["Human Review<br/>Set is_accepted, target, edited_output"]
    Export["SingleMetricAnnotation.get_prompt_annotations()"]
    Train["Metric Training<br/>Align with human judgments"]
    
    Eval --> Review
    Review --> Export
    Export --> Train
```

**Common Patterns:**

1. **Binary Metric Calibration**: Filter accepted samples, create stratified batches by `metric_output` (0/1)
2. **Regression Target Correction**: Filter rejected samples where `target != metric_output`, retrain on corrected values
3. **Prompt Engineering**: Extract `edited_output` from `PromptAnnotation` to build few-shot examples
4. **Dataset Subsetting**: Use `sample()` to create smaller labeled datasets for experiments

Sources: [src/ragas/dataset_schema.py:828-838]()

---

## Analytics and Usage Tracking

### Analytics System Architecture

```mermaid
graph TB
    subgraph "User Operations"
        Eval["evaluate()"]
        TestGen["TestsetGenerator.generate()"]
    end
    
    subgraph "Event Creation"
        EvalEvent["EvaluationEvent<br/>metrics, num_rows, evaluation_type"]
        TestEvent["TestsetGenerationEvent<br/>evolution_names, num_rows"]
    end
    
    subgraph "Batching Layer"
        Batcher["AnalyticsBatcher<br/>buffer, flush_interval=120s"]
        Join["_join_evaluation_events()<br/>group by properties"]
    end
    
    subgraph "Transmission"
        Track["track()<br/>POST to analytics endpoint"]
        DoNotTrack{"do_not_track()"}
    end
    
    subgraph "User Control"
        EnvVar["RAGAS_DO_NOT_TRACK=true"]
        UserID["get_userid()<br/>~/.ragas/uuid.json"]
    end
    
    Eval --> EvalEvent
    TestGen --> TestEvent
    EvalEvent --> Batcher
    TestEvent --> Track
    Batcher -->|"every 120s or 50 events"| Join
    Join --> Track
    Track --> DoNotTrack
    DoNotTrack -->|"false"| HTTP["POST t.explodinggradients.com"]
    DoNotTrack -->|"true"| Skip["Skip"]
    EnvVar --> DoNotTrack
    UserID --> EvalEvent
    UserID --> TestEvent
```

**Design Principles:**

1. **Privacy-First**: All tracking is opt-out via environment variable
2. **Non-Blocking**: Events queued in background thread, never block user operations
3. **Batched Transmission**: Multiple events aggregated to reduce network overhead
4. **Anonymous by Default**: User IDs are randomly generated UUIDs, not tied to personal information
5. **Silent Failures**: All analytics errors are caught and logged, never propagate to user code

Sources: [src/ragas/_analytics.py:1-290]()

---

### Event Types and Schema

**Base Event Structure:**

All events inherit from `BaseEvent` with automatic enrichment:

| Field | Type | Populated By | Purpose |
|-------|------|--------------|---------|
| `event_type` | `str` | Subclass | Discriminator ("evaluation", "testset_generation", etc.) |
| `user_id` | `str` | `get_userid()` | Anonymous user identifier for aggregation |
| `ragas_version` | `str` | `__version__` | Track feature usage across versions |

**EvaluationEvent Schema:**

```python
EvaluationEvent(
    metrics: List[str],           # ["faithfulness", "context_precision"]
    num_rows: int,                # Number of samples evaluated
    evaluation_type: "SINGLE_TURN" | "MULTI_TURN",
    language: str,                # "english", "spanish", etc.
    event_type: str = "evaluation"
)
```

**TestsetGenerationEvent Schema:**

```python
TestsetGenerationEvent(
    evolution_names: List[str],         # Synthesizer names
    evolution_percentages: List[float], # Distribution [0.33, 0.33, 0.33]
    num_rows: int,                      # Testset size
    language: str,
    is_experiment: bool = False,        # Experimental features flag
    version: str = "3"                  # Generation pipeline version
)
```

Sources: [src/ragas/_analytics.py:109-130]()

---

### AnalyticsBatcher Implementation

The `AnalyticsBatcher` class implements intelligent event aggregation:

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `batch_size` | 50 | Maximum events before forced flush |
| `flush_interval` | 120 seconds | Maximum time between flushes |

**Flush Triggers:**

```mermaid
graph TB
    Add["add_evaluation(event)"]
    Buffer["buffer: List[EvaluationEvent]"]
    Check1{"len(buffer) >= 50?"}
    Check2{"time_since_flush > 120s?"}
    Flush["flush()"]
    
    Add --> Buffer
    Buffer --> Check1
    Check1 -->|"yes"| Flush
    Check1 -->|"no"| Check2
    Check2 -->|"yes"| Flush
    Check2 -->|"no"| Wait["Wait"]
```

**Event Joining Logic:**

The `_join_evaluation_events()` method groups events to reduce network calls:

1. **Group by Properties**: Events with same `(event_type, metrics, evaluation_type)` are grouped
2. **Sum num_rows**: Aggregated event's `num_rows = sum(group.num_rows)`
3. **Example**: Ten `evaluate()` calls with same metrics → One event with `num_rows=sum(10 calls)`

**Background Thread:**

- Daemon thread checks every 1 second for flush conditions
- Survives for process lifetime, automatically terminated on exit
- `atexit` handler ensures final flush before process termination

Sources: [src/ragas/_analytics.py:132-220]()

---

### User ID Management

The `get_userid()` function implements persistent anonymous identification:

**Storage Location:**

```
~/.ragas/uuid.json
{
  "userid": "a-<uuid4-hex>"
}
```

**ID Generation Algorithm:**

```mermaid
graph TB
    Call["get_userid()"]
    Check{"uuid.json exists?"}
    Load["Load userid from file"]
    Generate["Generate a-<uuid4>"]
    Create["Create ~/.ragas/ directory"]
    Write["Write uuid.json"]
    Return["Return userid"]
    
    Call --> Check
    Check -->|"yes"| Load
    Check -->|"no"| Generate
    Load --> Return
    Generate --> Create
    Create --> Write
    Write --> Return
```

**Error Handling:**

If file operations fail (permissions, disk full, etc.), the function:
1. Logs the error at appropriate level (`DEBUG` by default, `ERROR` if `__RAGAS_DEBUG_TRACKING`)
2. Returns fallback ID: `"anonymous-<uuid4>"` (not persisted)
3. Never raises exceptions to user code

**LRU Cache:**

The function is decorated with `@lru_cache(maxsize=1)` for performance:
- First call reads from disk
- Subsequent calls return cached value
- Cache cleared only on process restart

Sources: [src/ragas/_analytics.py:80-106]()

---

### Opt-Out and Privacy Controls

**Environment Variable:**

```bash
export RAGAS_DO_NOT_TRACK=true
```

**Implementation:**

The `do_not_track()` function checks the environment:

```python
# Cached for performance
@lru_cache(maxsize=1)
def do_not_track() -> bool:
    return os.environ.get(RAGAS_DO_NOT_TRACK, str(False)).lower() == "true"
```

**Effect on Tracking:**

When `do_not_track()` returns `True`:
1. `track()` function returns immediately without network calls
2. `AnalyticsBatcher.flush()` still executes but `track()` is no-op
3. No user data is transmitted or logged

**Debug Mode:**

For Ragas developers:

```bash
export __RAGAS_DEBUG_TRACKING=true
```

Enables:
- Console logging of event payloads instead of transmission
- Full stack traces on tracking errors
- Useful for debugging event schema and batching logic

**Silence Decorator:**

All tracking functions are wrapped with `@silent` decorator:

```python
@silent
def track(event_properties: BaseEvent):
    # Implementation that might fail
    ...
```

The decorator:
1. Catches all exceptions
2. Logs at DEBUG level by default
3. Never propagates exceptions to user code
4. Optionally logs at ERROR level if `__RAGAS_DEBUG_TRACKING=true`

Sources: [src/ragas/_analytics.py:45-78](), [tests/unit/test_analytics.py:33-40]()

---

## Integration Patterns

### Cost Tracking Integration

**Evaluation Workflow:**

```python
from ragas import evaluate
from ragas.metrics import Faithfulness, ContextPrecision
from ragas.cost import get_token_usage_for_openai

# Enable cost tracking by providing parser
result = evaluate(
    dataset,
    metrics=[Faithfulness(), ContextPrecision()],
    llm=your_llm,
    token_usage_parser=get_token_usage_for_openai  # Required for cost tracking
)

# Access cost data
print(f"Tokens: {result.total_tokens()}")
print(f"Cost: ${result.total_cost(5/1e6, 15/1e6):.4f}")
```

**Testset Generation Workflow:**

```python
from ragas.testset import TestsetGenerator

generator = TestsetGenerator(llm=your_llm, knowledge_graph=kg)

# Pass parser to generate(), not constructor
testset = generator.generate(
    testset_size=100,
    token_usage_parser=get_token_usage_for_openai
)

print(f"Generation cost: ${testset.total_cost(5/1e6, 15/1e6):.4f}")
```

Sources: [docs/howtos/applications/_cost.md:55-97]()

---

### Annotation Collection Workflow

**Step 1: Evaluate and Capture**

```python
# Evaluation automatically captures annotation data
result = evaluate(dataset, metrics=[Faithfulness()])

# Annotations stored in traces (implementation-specific)
```

**Step 2: Load and Review**

```python
from ragas.dataset_schema import MetricAnnotation

# Load from JSON export
annotations = MetricAnnotation.from_json("annotations.json", metric_name="faithfulness")

# Get specific metric
faithfulness_annotations = annotations["faithfulness"]
print(f"Collected {len(faithfulness_annotations)} samples")
```

**Step 3: Filter and Sample**

```python
# Filter only rejected samples for retraining
rejected = faithfulness_annotations.filter(lambda s: not s.is_accepted)

# Create stratified training set
train_data = faithfulness_annotations.sample(
    n=100,
    stratify_key="metric_output"  # Balance 0/1 classes
)
```

**Step 4: Extract Prompt Edits**

```python
# Get all human-edited prompts for few-shot examples
prompt_edits = faithfulness_annotations.get_prompt_annotations()

for prompt_name, annotations in prompt_edits.items():
    print(f"Prompt: {prompt_name}, Edits: {len(annotations)}")
```

Sources: [src/ragas/dataset_schema.py:612-661]()

---

### Analytics Event Testing

**Testing Event Creation:**

```python
from ragas._analytics import EvaluationEvent

event = EvaluationEvent(
    metrics=["faithfulness", "context_precision"],
    num_rows=50,
    evaluation_type="SINGLE_TURN",
    language="english"
)

# Verify automatic enrichment
assert event.user_id is not None
assert event.ragas_version is not None
assert event.event_type == "evaluation"
```

**Testing Event Batching:**

The `AnalyticsBatcher._join_evaluation_events()` method consolidates events:

```python
# 5 identical events
events = [
    EvaluationEvent(metrics=["faithfulness"], num_rows=10, ...)
    for _ in range(5)
]

# Joined into 1 event with num_rows=50
joined = batcher._join_evaluation_events(events)
assert len(joined) == 1
assert joined[0].num_rows == 50
```

Sources: [tests/unit/test_analytics.py:196-264]()

---

## Summary

**Key Takeaways:**

| Feature | Enablement | Output Location |
|---------|-----------|-----------------|
| **Cost Tracking** | Pass `token_usage_parser` to `evaluate()` or `generate()` | `result.total_tokens()`, `result.total_cost()` |
| **Annotations** | Automatic during evaluation (implementation-specific) | `MetricAnnotation.from_json()` → `SingleMetricAnnotation` operations |
| **Analytics** | Enabled by default, opt-out via `RAGAS_DO_NOT_TRACK=true` | Background transmission to analytics endpoint |
| **Callbacks** | Automatic in evaluation pipeline | `result.ragas_traces`, `parse_run_traces()` |

**Best Practices:**

1. **Cost Monitoring**: Always provide `token_usage_parser` in production to track spending
2. **Privacy**: Set `RAGAS_DO_NOT_TRACK=true` in CI/CD and sensitive environments
3. **Annotations**: Use `stratify_key` in sampling/batching for balanced training sets
4. **Error Handling**: All advanced features fail silently - check return types (e.g., `cost_cb is None`)

Sources: [src/ragas/dataset_schema.py:412-838](), [src/ragas/_analytics.py:1-290](), [src/ragas/testset/synthesizers/testset_schema.py:46-152]()

---


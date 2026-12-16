<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 3 Datasets and Schemas · fetched 2026-11-19 -->

# Datasets and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/howtos/applications/_cost.md](docs/howtos/applications/_cost.md)
- [docs/howtos/applications/cost.ipynb](docs/howtos/applications/cost.ipynb)
- [docs/references/evaluation_schema.md](docs/references/evaluation_schema.md)
- [src/ragas/dataset_schema.py](src/ragas/dataset_schema.py)
- [src/ragas/messages.py](src/ragas/messages.py)
- [src/ragas/metrics/_rouge_score.py](src/ragas/metrics/_rouge_score.py)
- [src/ragas/sdk.py](src/ragas/sdk.py)
- [src/ragas/testset/synthesizers/testset_schema.py](src/ragas/testset/synthesizers/testset_schema.py)
- [tests/unit/test_dataset_schema.py](tests/unit/test_dataset_schema.py)
- [tests/unit/test_testset_schema.py](tests/unit/test_testset_schema.py)

</details>



This document describes the data structures for evaluation samples, datasets, and results in Ragas. These schemas define the input format for the evaluation system and the output format from test generation. All schemas use Pydantic for validation and type safety.

For the evaluation pipeline that processes these datasets, see [Core Evaluation System](#2). For test dataset generation, see [Testset Generation](#7).

## Overview

Ragas uses three core abstractions for data structures:

1. **Datasets**: Container classes (`EvaluationDataset`, `Testset`) holding collections of samples
2. **Samples**: Individual evaluation items (`SingleTurnSample`, `MultiTurnSample`, `TestsetSample`)
3. **Results**: Evaluation output structures (`EvaluationResult`)

All dataset classes inherit from `RagasDataset[Sample]` (defined at [src/ragas/dataset_schema.py:186-312]()), providing consistent interfaces for serialization, conversion, and iteration. The system supports single-turn (query-response) and multi-turn (conversational) patterns.

**Key Classes Overview:**

| Class | Module | Purpose |
|-------|--------|---------|
| `BaseSample` | `ragas.dataset_schema` | Abstract base for all sample types |
| `SingleTurnSample` | `ragas.dataset_schema` | Single query-response pairs |
| `MultiTurnSample` | `ragas.dataset_schema` | Conversational interactions |
| `EvaluationDataset` | `ragas.dataset_schema` | Primary evaluation dataset container |
| `Testset` | `ragas.testset.synthesizers.testset_schema` | Synthetic test data container |
| `EvaluationResult` | `ragas.dataset_schema` | Evaluation output with scores and traces |

Sources: [src/ragas/dataset_schema.py:1-312](), [src/ragas/testset/synthesizers/testset_schema.py:1-152]()

## Dataset Hierarchy

**Class Hierarchy and Relationships**

```mermaid
graph TB
    subgraph "Base Classes"
        BaseSample["BaseSample<br/>dataset_schema.py:29"]
        RagasDataset["RagasDataset[Sample]<br/>dataset_schema.py:186<br/>Generic ABC"]
    end
    
    subgraph "Sample Implementations"
        SingleTurnSample["SingleTurnSample<br/>dataset_schema.py:54<br/>user_input: str<br/>response: str<br/>retrieved_contexts: List[str]<br/>reference: str"]
        MultiTurnSample["MultiTurnSample<br/>dataset_schema.py:100<br/>user_input: List[Message]<br/>reference: str<br/>reference_tool_calls"]
        TestsetSample["TestsetSample<br/>testset_schema.py:20<br/>eval_sample: SingleTurn|MultiTurn<br/>synthesizer_name: str"]
    end
    
    subgraph "Dataset Implementations"
        EvaluationDataset["EvaluationDataset<br/>dataset_schema.py:318<br/>samples: List[SingleTurn|MultiTurn]<br/>backend: str<br/>name: str"]
        Testset["Testset<br/>testset_schema.py:47<br/>samples: List[TestsetSample]<br/>run_id: str<br/>cost_cb: CostCallbackHandler"]
    end
    
    subgraph "Message Types (messages.py)"
        Message["Message:6<br/>content<br/>metadata"]
        HumanMessage["HumanMessage:39<br/>type='human'"]
        AIMessage["AIMessage:83<br/>type='ai'<br/>tool_calls"]
        ToolMessage["ToolMessage:61<br/>type='tool'"]
        ToolCall["ToolCall:22<br/>name: str<br/>args: Dict"]
    end
    
    BaseSample --> SingleTurnSample
    BaseSample --> MultiTurnSample
    BaseSample --> TestsetSample
    
    RagasDataset --> EvaluationDataset
    RagasDataset --> Testset
    
    TestsetSample -->|wraps| SingleTurnSample
    TestsetSample -->|wraps| MultiTurnSample
    
    Message --> HumanMessage
    Message --> AIMessage
    Message --> ToolMessage
    
    MultiTurnSample -->|user_input contains| Message
    AIMessage -->|optional| ToolCall
    
    EvaluationDataset -->|samples: List| SingleTurnSample
    EvaluationDataset -->|samples: List| MultiTurnSample
    Testset -->|samples: List| TestsetSample
```

**Key Design Principles:**

- `BaseSample` provides `to_dict()`, `get_features()`, and `to_string()` methods ([src/ragas/dataset_schema.py:34-51]())
- `RagasDataset[Sample]` is a generic abstract base class with type parameter `Sample` ([src/ragas/dataset_schema.py:186]())
- `EvaluationDataset` enforces homogeneous sample types via `validate_samples()` ([src/ragas/dataset_schema.py:204-216]())
- `MultiTurnSample.validate_user_input()` enforces message ordering rules ([src/ragas/dataset_schema.py:124-167]())

Sources: [src/ragas/dataset_schema.py:29-312](), [src/ragas/testset/synthesizers/testset_schema.py:20-108](), [src/ragas/messages.py:6-135]()

## Sample Type Structure

### SingleTurnSample

`SingleTurnSample` ([src/ragas/dataset_schema.py:54-98]()) represents single query-response interactions. All fields are optional to accommodate different evaluation scenarios.

**Schema Definition:**

| Field | Type | Usage |
|-------|------|-------|
| `user_input` | `Optional[str]` | User query |
| `response` | `Optional[str]` | Generated response |
| `reference` | `Optional[str]` | Ground truth answer |
| `retrieved_contexts` | `Optional[List[str]]` | Retrieved context passages |
| `reference_contexts` | `Optional[List[str]]` | Ground truth relevant contexts |
| `retrieved_context_ids` | `Optional[List[Union[str, int]]]` | IDs of retrieved contexts |
| `reference_context_ids` | `Optional[List[Union[str, int]]]` | IDs of reference contexts |
| `multi_responses` | `Optional[List[str]]` | Multiple response candidates |
| `rubrics` | `Optional[Dict[str, str]]` | Custom evaluation rubrics |
| `persona_name` | `Optional[str]` | Persona for query generation |
| `query_style` | `Optional[str]` | Style (e.g., "formal", "casual") |
| `query_length` | `Optional[str]` | Length category (e.g., "short", "long") |

**Common Metric Requirements:**

- **Faithfulness**: Requires `response` and `retrieved_contexts`
- **ContextPrecision**: Requires `user_input`, `retrieved_contexts`, and `reference`
- **AnswerRelevancy**: Requires `user_input` and `response`
- **AnswerCorrectness**: Requires `response` and `reference`

The `to_dict()` method ([src/ragas/dataset_schema.py:34-38]()) excludes `None` fields from serialization.

Sources: [src/ragas/dataset_schema.py:54-98]()

### MultiTurnSample

`MultiTurnSample` ([src/ragas/dataset_schema.py:100-123]()) represents conversational interactions with multiple exchanges.

**Schema Definition:**

```mermaid
graph TB
    MultiTurnSample["MultiTurnSample<br/>dataset_schema.py:100"]
    
    subgraph "Required"
        user_input["user_input: List[Message]<br/>Conversation history"]
    end
    
    subgraph "Optional Fields"
        reference["reference: Optional[str]<br/>Expected outcome"]
        tool_calls["reference_tool_calls: Optional[List[ToolCall]]<br/>Expected tool usage"]
        rubrics["rubrics: Optional[Dict[str, str]]<br/>Evaluation criteria"]
        topics["reference_topics: Optional[List[str]]<br/>Expected topics"]
    end
    
    MultiTurnSample --> user_input
    MultiTurnSample --> reference
    MultiTurnSample --> tool_calls
    MultiTurnSample --> rubrics
    MultiTurnSample --> topics
    
    user_input --> HM["HumanMessage<br/>messages.py:39<br/>type='human'"]
    user_input --> AIM["AIMessage<br/>messages.py:83<br/>type='ai'<br/>tool_calls: Optional[List[ToolCall]]"]
    user_input --> TM["ToolMessage<br/>messages.py:61<br/>type='tool'"]
```

**Message Validation Rules**

The `validate_user_input()` Pydantic validator ([src/ragas/dataset_schema.py:124-167]()) enforces:

1. All messages must be `HumanMessage`, `AIMessage`, or `ToolMessage`
2. `ToolMessage` must be preceded by an `AIMessage` somewhere in conversation
3. `ToolMessage` must directly follow an `AIMessage` or another `ToolMessage`
4. If `ToolMessage` follows `AIMessage`, that `AIMessage` must have `tool_calls` defined

**Utility Methods:**

- `to_messages()` ([src/ragas/dataset_schema.py:169-171]()): Convert to list of dictionaries
- `pretty_repr()` ([src/ragas/dataset_schema.py:173-179]()): Human-readable string representation

Sources: [src/ragas/dataset_schema.py:100-180](), [src/ragas/messages.py:6-135]()

## Dataset Classes

### EvaluationDataset

`EvaluationDataset` ([src/ragas/dataset_schema.py:318-409]()) is the primary container for evaluation samples. It is generic over `SingleTurnSample | MultiTurnSample`, but enforces homogeneous sample types via `validate_samples()` ([src/ragas/dataset_schema.py:204-216]()).

**Class Definition:**

```python
@dataclass
class EvaluationDataset(RagasDataset[SingleTurnSampleOrMultiTurnSample]):
    samples: List[SingleTurnSampleOrMultiTurnSample]
    backend: Optional[str] = None  # e.g., "local/csv"
    name: Optional[str] = None
```

**Serialization Methods:**

| Method | Line | Description |
|--------|------|-------------|
| `from_list(data)` | 390-406 | Create from list of dicts (auto-detects type) |
| `from_hf_dataset(dataset)` | 234-236 | Create from HuggingFace Dataset |
| `from_pandas(df)` | 251-253 | Create from Pandas DataFrame |
| `from_jsonl(path)` | 295-299 | Load from JSONL file |
| `to_list()` | 377-388 | Convert to list of dicts |
| `to_hf_dataset()` | 222-231 | Convert to HuggingFace Dataset |
| `to_pandas()` | 238-248 | Convert to Pandas DataFrame |
| `to_csv(path)` | 272-286 | Save to CSV file |
| `to_jsonl(path)` | 288-292 | Save to JSONL file |

**Type Detection Methods:**

| Method | Line | Description |
|--------|------|-------------|
| `is_multi_turn()` | 374-375 | Check if contains `MultiTurnSample` |
| `get_sample_type()` | 218-220 | Get sample type class |

**Iteration Support:**

- `__getitem__(idx)` ([src/ragas/dataset_schema.py:364-372]()): Supports both `int` and `slice` indexing
- `__iter__()` ([src/ragas/dataset_schema.py:301-302]()): Iterate over samples
- `__len__()` ([src/ragas/dataset_schema.py:304-305]()): Get dataset length

Sources: [src/ragas/dataset_schema.py:318-409]()

### Testset

`Testset` ([src/ragas/testset/synthesizers/testset_schema.py:47-152]()) wraps `TestsetSample` objects from test generation. Each `TestsetSample` contains an `eval_sample` and a `synthesizer_name`.

**Class Definition:**

```python
@dataclass
class Testset(RagasDataset[TestsetSample]):
    samples: List[TestsetSample]
    run_id: str = field(default_factory=lambda: str(uuid4()))
    cost_cb: Optional[CostCallbackHandler] = field(default=None)
```

**TestsetSample Structure:**

```python
class TestsetSample(BaseSample):
    eval_sample: Union[SingleTurnSample, MultiTurnSample]
    synthesizer_name: str  # e.g., "SingleHopSpecificQuery"
```

**Key Methods:**

| Method | Line | Description |
|--------|------|-------------|
| `to_evaluation_dataset()` | 61-67 | Extract `eval_sample` fields into `EvaluationDataset` |
| `total_tokens()` | 110-118 | Get token usage (requires `cost_cb`) |
| `total_cost()` | 120-135 | Calculate cost from token usage |
| `from_annotated(path)` | 138-151 | Load from annotated JSON with approval filtering |

**Conversion to EvaluationDataset:**

```python
testset = Testset(samples=[...])
eval_dataset = testset.to_evaluation_dataset()
# Extracts eval_sample from each TestsetSample
```

The `run_id` field tracks generation runs, and `cost_cb` tracks LLM usage during generation. See [Cost Tracking](#9.2) for details.

Sources: [src/ragas/testset/synthesizers/testset_schema.py:20-152]()

## Serialization and Format Conversions

**Supported Format Conversion Matrix:**

```mermaid
graph TB
    subgraph "In-Memory"
        EvalDataset["EvaluationDataset<br/>dataset_schema.py:318"]
        Testset["Testset<br/>testset_schema.py:47"]
    end
    
    subgraph "File Formats"
        CSV["CSV File<br/>to_csv():272<br/>(write-only)"]
        JSONL["JSONL File<br/>to_jsonl():288<br/>from_jsonl():295"]
    end
    
    subgraph "Data Structures"
        HFDataset["HuggingFace Dataset<br/>to_hf_dataset():222<br/>from_hf_dataset():234"]
        PandasDF["Pandas DataFrame<br/>to_pandas():238<br/>from_pandas():251"]
        DictList["List[Dict]<br/>to_list():194<br/>from_list():200"]
    end
    
    EvalDataset <-->|"bidirectional"| JSONL
    EvalDataset <-->|"bidirectional"| HFDataset
    EvalDataset <-->|"bidirectional"| PandasDF
    EvalDataset <-->|"bidirectional"| DictList
    EvalDataset -->|"write-only"| CSV
    
    Testset <-->|"bidirectional"| JSONL
    Testset <-->|"bidirectional"| HFDataset
    Testset <-->|"bidirectional"| PandasDF
    Testset <-->|"bidirectional"| DictList
    Testset -->|"write-only"| CSV
    
    Testset -->|"to_evaluation_dataset():61"| EvalDataset
```

**Format Implementation Details:**

| Format | Read Method | Write Method | Notes |
|--------|-------------|--------------|-------|
| **JSONL** | `from_jsonl(path)` (295-299) | `to_jsonl(path)` (288-292) | One JSON object per line. `MultiTurnSample.user_input` serialized as message dicts |
| **CSV** | ❌ Not supported | `to_csv(path)` (272-286) | Uses Python `csv.DictWriter`. Complex fields become JSON strings |
| **HuggingFace** | `from_hf_dataset(ds)` (234-236) | `to_hf_dataset()` (222-231) | Calls `Dataset.from_list()` / `.to_list()` |
| **Pandas** | `from_pandas(df)` (251-253) | `to_pandas()` (238-248) | Uses `df.to_dict(orient="records")` |
| **Dict** | `from_list(data)` (200-202) | `to_list()` (194-196) | Core serialization format |

**MultiTurnSample Serialization**

For `MultiTurnSample`, the `to_list()` method ([src/ragas/dataset_schema.py:377-388]()) handles special serialization:

```python
# Line 380-386: Convert non-string content to JSON
if self.get_sample_type() == MultiTurnSample:
    for sample in rows:
        for item in sample["user_input"]:
            if not isinstance(item["content"], str):
                item["content"] = json.dumps(item["content"], ensure_ascii=False)
```

This ensures message content (which may include tool calls) is properly serialized.

Sources: [src/ragas/dataset_schema.py:222-299](), [src/ragas/dataset_schema.py:377-388]()

## EvaluationResult

`EvaluationResult` ([src/ragas/dataset_schema.py:412-553]()) stores evaluation output including scores, traces, and cost information.

**Class Structure:**

```mermaid
graph TB
    EvaluationResult["EvaluationResult<br/>dataset_schema.py:412"]
    
    subgraph "Input Data"
        scores["scores: List[Dict[str, Any]]<br/>One dict per sample<br/>e.g., [{'faithfulness': 0.8, ...}]"]
        dataset["dataset: EvaluationDataset<br/>Original input samples"]
    end
    
    subgraph "Metadata"
        binary_columns["binary_columns: List[str]<br/>Names of binary metrics"]
        run_id["run_id: Optional[UUID]<br/>Unique run identifier"]
    end
    
    subgraph "Observability"
        cost_cb["cost_cb: Optional[CostCallbackHandler]<br/>Token usage tracker"]
        traces["traces: List[Dict[str, Any]]<br/>Execution traces (parsed)"]
        ragas_traces["ragas_traces: Dict[str, ChainRun]<br/>Internal trace format"]
    end
    
    subgraph "Computed in __post_init__ (436-453)"
        scores_dict["_scores_dict<br/>Dict[str, List[float]]<br/>Transposed: metric -> [scores]"]
        repr_dict["_repr_dict<br/>Dict[str, float]<br/>Aggregated means"]
    end
    
    EvaluationResult --> scores
    EvaluationResult --> dataset
    EvaluationResult --> binary_columns
    EvaluationResult --> run_id
    EvaluationResult --> cost_cb
    EvaluationResult --> traces
    EvaluationResult --> ragas_traces
    EvaluationResult -->|"__post_init__()"| scores_dict
    EvaluationResult -->|"__post_init__()"| repr_dict
```

**Core Methods:**

| Method | Line | Signature | Description |
|--------|------|-----------|-------------|
| `to_pandas()` | 462-496 | `() -> DataFrame` | Concatenate dataset and scores DataFrames |
| `total_tokens()` | 498-516 | `() -> Union[List[TokenUsage], TokenUsage]` | Get token usage (requires `cost_cb`) |
| `total_cost()` | 518-552 | `(cost_per_input_token, cost_per_output_token, per_model_costs) -> float` | Calculate total cost |
| `__repr__()` | 455-457 | `() -> str` | Format as `{'metric': score, ...}` |
| `__getitem__()` | 459-460 | `(metric_name: str) -> List[float]` | Access per-sample scores for a metric |

**Post-Initialization Processing**

The `__post_init__` method ([src/ragas/dataset_schema.py:436-453]()) performs:

1. **Score Transposition** (lines 437-440): Converts `List[Dict]` to `Dict[str, List]` for efficient metric access
2. **Aggregation** (lines 442-449): Computes mean for each metric using `safe_nanmean()`
3. **Trace Parsing** (lines 451-453): Calls `parse_run_traces()` to convert `ragas_traces` to standard format

**Usage Example:**

```python
result = evaluate(dataset, metrics=[Faithfulness()])
# Access scores
result["faithfulness"]  # Returns List[float] of per-sample scores
# Get aggregated view
print(result)  # {'faithfulness': 0.8234}
# Export to DataFrame
df = result.to_pandas()  # Combines dataset + scores
```

Sources: [src/ragas/dataset_schema.py:412-553]()

## Annotation System

Ragas provides schemas for storing human annotations and feedback, primarily used for fine-tuning metrics:

```mermaid
graph TB
    MetricAnnotation["MetricAnnotation<br/>root: Dict[str, List[SampleAnnotation]]"]
    SingleMetricAnnotation["SingleMetricAnnotation<br/>name: str<br/>samples: List[SampleAnnotation]"]
    SampleAnnotation["SampleAnnotation<br/>metric_input<br/>metric_output<br/>prompts<br/>is_accepted<br/>target"]
    PromptAnnotation["PromptAnnotation<br/>prompt_input<br/>prompt_output<br/>edited_output"]
    
    MetricAnnotation -->|contains| SingleMetricAnnotation
    SingleMetricAnnotation -->|contains| SampleAnnotation
    SampleAnnotation -->|contains| PromptAnnotation
    
    SingleMetricAnnotation -->|to_evaluation_dataset| EvaluationDataset["EvaluationDataset"]
```

**Annotation Workflow:**

1. `MetricAnnotation.from_json(path, metric_name)` loads annotations from JSON
2. `MetricAnnotation[metric_name]` returns `SingleMetricAnnotation` for that metric
3. `SingleMetricAnnotation.filter()`, `.sample()`, `.batch()` provide data manipulation
4. `SingleMetricAnnotation.get_prompt_annotations()` extracts accepted prompt data for fine-tuning
5. `SingleMetricAnnotation.to_evaluation_dataset()` converts back to evaluation format

**Key Methods:**

| Class | Method | Description |
|-------|--------|-------------|
| `SingleMetricAnnotation` | `sample(n, stratify_key)` | Random or stratified sampling |
| | `batch(batch_size)` | Create random batches |
| | `stratified_batches(batch_size, stratify_key)` | Create stratified batches |
| | `filter(function)` | Filter samples by predicate |
| | `get_prompt_annotations()` | Extract accepted prompts by name |

Sources: [src/ragas/dataset_schema.py:555-838]()

## Type Detection and Validation

**Automatic Sample Type Detection**

The `from_list()` method ([src/ragas/dataset_schema.py:390-406]()) automatically detects sample types:

```mermaid
flowchart TD
    Input["List[Dict] data"]
    Check{"'user_input' in data[0]?"}
    TypeCheck{"isinstance(data[0]['user_input'], list)?"}
    CreateMulti["MultiTurnSample(**sample)<br/>for sample in data"]
    CreateSingle["SingleTurnSample(**sample)<br/>for sample in data"]
    Return["Return EvaluationDataset(samples=samples)"]
    
    Input --> Check
    Check -->|"Yes"| TypeCheck
    Check -->|"No"| CreateSingle
    TypeCheck -->|"Yes"| CreateMulti
    TypeCheck -->|"No"| CreateSingle
    CreateMulti --> Return
    CreateSingle --> Return
```

**Detection Logic** ([src/ragas/dataset_schema.py:398-404]()):

```python
if all("user_input" in item and isinstance(data[0]["user_input"], list) for item in data):
    samples.extend(MultiTurnSample(**sample) for sample in data)
else:
    samples.extend(SingleTurnSample(**sample) for sample in data)
```

**Homogeneity Validation**

The `validate_samples()` method ([src/ragas/dataset_schema.py:204-216]()) enforces that all samples in a dataset are the same type:

```python
def validate_samples(self, samples: List[Sample]) -> List[Sample]:
    if len(samples) == 0:
        return samples
    
    first_sample_type = type(samples[0])
    for i, sample in enumerate(samples):
        if not isinstance(sample, first_sample_type):
            raise ValueError(
                f"Sample at index {i} is of type {type(sample)}, "
                f"expected {first_sample_type}"
            )
    return samples
```

This validation is called in `__post_init__()` ([src/ragas/dataset_schema.py:190-191]()) ensuring type consistency at dataset creation.

Sources: [src/ragas/dataset_schema.py:190-191](), [src/ragas/dataset_schema.py:204-216](), [src/ragas/dataset_schema.py:390-406]()

## Usage in Evaluation Pipeline

**Evaluation Data Flow:**

```mermaid
flowchart TB
    subgraph "Input Stage"
        RawData["Raw Data<br/>CSV/JSONL/HF/Dict/Pandas"]
        FromMethods["from_list()<br/>from_hf_dataset()<br/>from_pandas()<br/>from_jsonl()"]
    end
    
    subgraph "Validation Stage (validation.py)"
        Remap["remap_column_names()<br/>question -> user_input"]
        ValidateSchema["validate_required_columns()<br/>Check metric requirements"]
        ValidateMetrics["validate_supported_metrics()<br/>Check sample type compatibility"]
    end
    
    subgraph "Dataset Stage"
        EvalDataset["EvaluationDataset<br/>samples: List[Sample]"]
        SampleType{"get_sample_type()"}
        STSample["SingleTurnSample"]
        MTSample["MultiTurnSample"]
    end
    
    subgraph "Execution Stage (executor.py)"
        Executor["Executor.submit_all()<br/>Async batch processing"]
        MetricDispatch{"Sample type dispatch"}
        SingleTurnScore["metric.single_turn_ascore(sample)"]
        MultiTurnScore["metric.multi_turn_ascore(sample)"]
    end
    
    subgraph "Output Stage"
        Scores["List[Dict[str, float]]<br/>scores per sample"]
        EvalResult["EvaluationResult<br/>dataset + scores + traces"]
        ToDF["to_pandas()<br/>Merge dataset + scores"]
    end
    
    RawData --> FromMethods
    FromMethods --> Remap
    Remap --> ValidateSchema
    ValidateSchema --> ValidateMetrics
    ValidateMetrics --> EvalDataset
    
    EvalDataset --> SampleType
    SampleType -->|"SingleTurnSample"| STSample
    SampleType -->|"MultiTurnSample"| MTSample
    
    STSample --> Executor
    MTSample --> Executor
    
    Executor --> MetricDispatch
    MetricDispatch -->|"SingleTurnSample"| SingleTurnScore
    MetricDispatch -->|"MultiTurnSample"| MultiTurnScore
    
    SingleTurnScore --> Scores
    MultiTurnScore --> Scores
    
    Scores --> EvalResult
    EvalDataset --> EvalResult
    EvalResult --> ToDF
```

**Sample Type-Based Metric Dispatch:**

The evaluation system calls different metric methods based on sample type:

| Sample Type | Metric Method | Signature |
|-------------|---------------|-----------|
| `SingleTurnSample` | `single_turn_ascore()` | `async (sample: SingleTurnSample, callbacks: Callbacks) -> float` |
| `MultiTurnSample` | `multi_turn_ascore()` | `async (sample: MultiTurnSample, callbacks: Callbacks) -> float` |

See [Evaluation Pipeline](#2.1) for executor details and [Metrics System](#4) for metric implementations.

Sources: [src/ragas/dataset_schema.py:318-409]()

## Related Documentation

- **Dataset Structure** ([#3.1](#3.1)): Detailed documentation of `RagasDataset`, `EvaluationDataset`, and their methods
- **Sample Types and Messages** ([#3.2](#3.2)): Complete specification of sample types and message validation
- **Data Serialization and Formats** ([#3.3](#3.3)): Format conversion implementations and examples
- **Evaluation Results and Cost Tracking** ([#3.4](#3.4)): `EvaluationResult` structure and cost calculation
- **Metrics System** ([#4](#4)): How metrics consume samples and produce scores
- **Testset Generation** ([#7](#7)): How `Testset` is generated from documents

---


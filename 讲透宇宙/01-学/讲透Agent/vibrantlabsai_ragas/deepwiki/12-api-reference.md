<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 12 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ragas/evaluation.py](src/ragas/evaluation.py)
- [src/ragas/metrics/__init__.py](src/ragas/metrics/__init__.py)
- [src/ragas/metrics/_datacompy_score.py](src/ragas/metrics/_datacompy_score.py)
- [src/ragas/metrics/base.py](src/ragas/metrics/base.py)
- [src/ragas/metrics/collections/__init__.py](src/ragas/metrics/collections/__init__.py)
- [src/ragas/metrics/collections/context_precision/__init__.py](src/ragas/metrics/collections/context_precision/__init__.py)
- [src/ragas/metrics/collections/context_precision/metric.py](src/ragas/metrics/collections/context_precision/metric.py)
- [src/ragas/metrics/collections/context_precision/util.py](src/ragas/metrics/collections/context_precision/util.py)
- [src/ragas/prompt/metrics/__init__.py](src/ragas/prompt/metrics/__init__.py)
- [src/ragas/prompt/metrics/answer_correctness.py](src/ragas/prompt/metrics/answer_correctness.py)
- [src/ragas/prompt/metrics/common.py](src/ragas/prompt/metrics/common.py)
- [src/ragas/prompt/metrics/noise_sensitivity.py](src/ragas/prompt/metrics/noise_sensitivity.py)
- [src/ragas/utils.py](src/ragas/utils.py)
- [tests/benchmarks/benchmark_eval.py](tests/benchmarks/benchmark_eval.py)
- [tests/e2e/metrics_migration/test_answer_correctness_migration.py](tests/e2e/metrics_migration/test_answer_correctness_migration.py)
- [tests/e2e/metrics_migration/test_context_precision_migration.py](tests/e2e/metrics_migration/test_context_precision_migration.py)
- [tests/e2e/metrics_migration/test_faithfulness_migration.py](tests/e2e/metrics_migration/test_faithfulness_migration.py)
- [tests/e2e/metrics_migration/test_noise_sensitivity_migration.py](tests/e2e/metrics_migration/test_noise_sensitivity_migration.py)
- [tests/unit/test_average_precision_algorithm.py](tests/unit/test_average_precision_algorithm.py)

</details>



## Purpose and Scope

This page provides comprehensive API reference documentation for all public Ragas interfaces, organized by functional area. Each section includes detailed parameter descriptions, return types, and code entity references. 

For conceptual understanding of the architecture, see [Architecture Overview](#1.1). For practical usage patterns and examples, see [Common Patterns and Examples](#11). For development workflows and contribution guidelines, see [Development Guide](#10).

---

## API Organization

The Ragas API is organized into seven functional areas, each providing a distinct set of capabilities for RAG evaluation workflows.

> **Deprecation notice:** `evaluate()` and `aevaluate()` both emit `DeprecationWarning` as of the current version. The recommended replacement is the `@experiment` decorator. See [src/ragas/evaluation.py:447-453]() and [src/ragas/evaluation.py:105-111]().

**User Entry Points and Subsystem Map**

```mermaid
graph TB
    subgraph "User Entry Points"
        EvaluateFunc["\"evaluate() [DEPRECATED]\n[evaluation.py:348-484]\""]
        AEvaluateFunc["\"aevaluate() [DEPRECATED]\n[evaluation.py:59-345]\""]
        ExperimentDec["\"@experiment decorator\n(recommended)\""]
    end

    subgraph "Metrics API"
        MetricBase["\"Metric (ABC)\n[metrics/base.py:74]\""]
        MetricWithLLM["\"MetricWithLLM\n[metrics/base.py:154]\""]
        SingleTurnMetric["\"SingleTurnMetric\n[metrics/base.py:392]\""]
        MultiTurnMetric["\"MultiTurnMetric\n[metrics/base.py:516]\""]
        SimpleBaseMetric["\"SimpleBaseMetric -> BaseMetric\n[metrics/base.py:688]\""]
        SimpleLLMMetric["\"SimpleLLMMetric -> LLMMetric\n[metrics/base.py:845]\""]
        CollectionsModule["\"ragas.metrics.collections\n[metrics/collections/__init__.py]\""]
    end

    subgraph "Dataset API"
        EvalDataset["\"EvaluationDataset\n[dataset_schema.py]\""]
        Samples["\"SingleTurnSample\nMultiTurnSample\n[dataset_schema.py]\""]
        Results["\"EvaluationResult\n[dataset_schema.py]\""]
    end

    subgraph "LLM/Embedding API"
        LLMFactory["\"llm_factory()\n[llms/base.py]\""]
        EmbedFactory["\"embedding_factory()\n[embeddings/base.py]\""]
    end

    subgraph "Testset API"
        TestsetGen["\"TestsetGenerator\n[testset/generator.py]\""]
        KG["\"KnowledgeGraph\n[testset/graph.py]\""]
    end

    subgraph "Prompt API"
        PydanticPrompt["\"PydanticPrompt\n[prompt/pydantic_prompt.py]\""]
        PromptMixin["\"PromptMixin\n[prompt/mixin.py]\""]
    end

    subgraph "Utilities API"
        ExecutorClass["\"Executor\n[executor.py]\""]
        RunConfig["\"RunConfig\n[run_config.py]\""]
        Validation["\"validate_required_columns()\nvalidate_supported_metrics()\n[validation.py]\""]
    end

    EvaluateFunc --> EvalDataset
    EvaluateFunc --> MetricBase
    EvaluateFunc --> Results
    EvaluateFunc --> ExecutorClass
    AEvaluateFunc --> EvaluateFunc

    MetricBase --> MetricWithLLM
    MetricBase --> SingleTurnMetric
    MetricBase --> MultiTurnMetric
    SimpleBaseMetric --> SimpleLLMMetric
    CollectionsModule --> MetricWithLLM
    CollectionsModule --> SingleTurnMetric

    MetricWithLLM --> LLMFactory
    TestsetGen --> LLMFactory

    EvalDataset --> Samples
    TestsetGen --> EvalDataset
```

**Sources:** [src/ragas/evaluation.py:1-484](), [src/ragas/metrics/base.py:1-843](), [src/ragas/metrics/__init__.py:1-200](), [src/ragas/metrics/collections/__init__.py:1-96](), [src/ragas/validation.py:1-64]()

---

## Core API Hierarchy

The following diagram maps the inheritance and composition relationships between core API classes, showing how code entities connect in the type system. The left column shows the legacy metric hierarchy; the right column shows the modern metric hierarchy introduced in V2.

**Metric Class Hierarchy**

```mermaid
graph TB
    subgraph "Legacy Metric Hierarchy [metrics/base.py]"
        Metric["\"Metric (ABC)\n[base.py:74]\""]
        MetricWithLLM["\"MetricWithLLM\n[base.py:154]\""]
        MetricWithEmbed["\"MetricWithEmbeddings\n[base.py:378]\""]
        SingleTurn["\"SingleTurnMetric\n[base.py:392]\""]
        MultiTurn["\"MultiTurnMetric\n[base.py:516]\""]

        Faithfulness_legacy["\"Faithfulness\n[metrics/_faithfulness.py]\""]
        ContextPrecision_legacy["\"LLMContextPrecision*\n[metrics/_context_precision.py]\""]
        AnswerCorrectness_legacy["\"AnswerCorrectness\n[metrics/_answer_correctness.py]\""]

        Metric --> MetricWithLLM
        Metric --> MetricWithEmbed
        Metric --> SingleTurn
        Metric --> MultiTurn
        MetricWithLLM --> Faithfulness_legacy
        SingleTurn --> Faithfulness_legacy
        MetricWithLLM --> ContextPrecision_legacy
        SingleTurn --> ContextPrecision_legacy
        MetricWithLLM --> AnswerCorrectness_legacy
        MetricWithEmbed --> AnswerCorrectness_legacy
        SingleTurn --> AnswerCorrectness_legacy
    end

    subgraph "Modern Metric Hierarchy [metrics/base.py + metrics/collections/]"
        SimpleBaseMetric["\"SimpleBaseMetric -> BaseMetric\n[base.py:688]\""]
        SimpleLLMMetric["\"SimpleLLMMetric -> LLMMetric\n[base.py:845]\""]
        DiscreteMetric["\"DiscreteMetric\n[metrics/discrete.py]\""]
        NumericMetric["\"NumericMetric\n[metrics/numeric.py]\""]
        RankingMetric["\"RankingMetric\n[metrics/ranking.py]\""]
        BaseMetricColl["\"BaseMetric\n[metrics/collections/base.py]\""]
        Faithfulness_v2["\"Faithfulness (V2)\n[collections/faithfulness.py]\""]
        ContextPrecision_v2["\"ContextPrecision (V2)\n[collections/context_precision/]\""]

        SimpleBaseMetric --> SimpleLLMMetric
        SimpleBaseMetric --> DiscreteMetric
        SimpleBaseMetric --> NumericMetric
        SimpleBaseMetric --> RankingMetric
        BaseMetricColl --> Faithfulness_v2
        BaseMetricColl --> ContextPrecision_v2
    end
```

**Sources:** [src/ragas/metrics/base.py:74-638](), [src/ragas/metrics/base.py:688-934](), [src/ragas/metrics/collections/__init__.py:1-96](), [src/ragas/metrics/collections/context_precision/metric.py:1-331]()

---

## 12.1 Evaluation API

### evaluate()

Primary synchronous evaluation function for scoring datasets with metrics.

**Location:** [src/ragas/evaluation.py:348-484]()

**Signature:**
```python
def evaluate(
    dataset: Union[Dataset, EvaluationDataset],
    metrics: Optional[Sequence[Metric]] = None,
    llm: Optional[BaseRagasLLM | LangchainLLM] = None,
    embeddings: Optional[BaseRagasEmbeddings | BaseRagasEmbedding | LangchainEmbeddings] = None,
    experiment_name: Optional[str] = None,
    callbacks: Callbacks = None,
    run_config: Optional[RunConfig] = None,
    token_usage_parser: Optional[TokenUsageParser] = None,
    raise_exceptions: bool = False,
    column_map: Optional[Dict[str, str]] = None,
    show_progress: bool = True,
    batch_size: Optional[int] = None,
    return_executor: bool = False,
    allow_nest_asyncio: bool = True,
) -> Union[EvaluationResult, Executor]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | `Union[Dataset, EvaluationDataset]` | Dataset containing evaluation samples. Accepts HuggingFace `Dataset` or Ragas `EvaluationDataset`. |
| `metrics` | `Optional[Sequence[Metric]]` | List of initialized metric objects. If `None`, uses default metrics: `[answer_relevancy, context_precision, faithfulness, context_recall]`. |
| `llm` | `Optional[BaseRagasLLM \| LangchainLLM]` | Language model for metrics requiring LLM. If `None`, defaults to `gpt-4o-mini` via OpenAI client. |
| `embeddings` | `Optional[BaseRagasEmbeddings \| BaseRagasEmbedding \| LangchainEmbeddings]` | Embedding model for metrics requiring embeddings. If `None`, inferred from LLM provider. |
| `experiment_name` | `Optional[str]` | Name for tracing and tracking the evaluation run. |
| `callbacks` | `Callbacks` | Langchain callbacks for lifecycle event handling. |
| `run_config` | `Optional[RunConfig]` | Runtime configuration for timeouts, retries, and random seeds. See [RunConfig](#runconfig). |
| `token_usage_parser` | `Optional[TokenUsageParser]` | Parser for extracting token usage from LLM responses for cost calculation. |
| `raise_exceptions` | `bool` | If `True`, raises exceptions on metric failure. If `False`, returns `np.nan` for failed rows. Default: `False`. |
| `column_map` | `Optional[Dict[str, str]]` | Maps dataset column names to Ragas expected names. Example: `{"contexts": "contexts_v1"}`. |
| `show_progress` | `bool` | Whether to display progress bar during evaluation. Default: `True`. |
| `batch_size` | `Optional[int]` | Batch size for processing. If `None`, no batching is used. |
| `return_executor` | `bool` | If `True`, returns `Executor` instance for cancellable execution. Default: `False`. |
| `allow_nest_asyncio` | `bool` | Whether to patch event loop with `nest_asyncio` for Jupyter compatibility. Set to `False` in production async apps. Default: `True`. |

**Returns:**

- `EvaluationResult`: Object containing scores, dataset, traces, and cost information (if `return_executor=False`)
- `Executor`: Async executor instance for cancellable execution (if `return_executor=True`)

**Raises:**

- `ValueError`: If dataset is `None`, metrics validation fails, or required columns are missing
- `TypeError`: If metrics are not properly initialized or of wrong type

**Example Usage:**

```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from datasets import Dataset

# Create dataset
dataset = Dataset.from_dict({
    "user_input": ["What is X?"],
    "response": ["X is Y"],
    "retrieved_contexts": [["X is a concept..."]]
})

# Evaluate
result = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy]
)

print(result.scores)  # Access scores DataFrame
```

**Sources:** [src/ragas/evaluation.py:348-484]()

---

### aevaluate()

Asynchronous evaluation function. **Deprecated** in favor of `@experiment` decorator.

**Location:** [src/ragas/evaluation.py:59-345]()

**Signature:**
```python
async def aevaluate(
    # Same parameters as evaluate()
) -> Union[EvaluationResult, Executor]
```

**Note:** This function is deprecated and will be removed in a future version. Use the `@experiment` decorator instead. See [Experiments documentation](https://docs.ragas.io/en/latest/concepts/experiment/) for migration guidance.

**Sources:** [src/ragas/evaluation.py:59-345]()

---

### EvaluationResult

Container for evaluation results, scores, traces, and cost information.

**Location:** [src/ragas/dataset_schema.py]()

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `scores` | `List[Dict[str, Any]]` | List of score dictionaries, one per sample |
| `dataset` | `EvaluationDataset` | Original dataset that was evaluated |
| `binary_columns` | `List[str]` | Names of metrics that produce binary outputs |
| `cost_cb` | `Optional[CostCallbackHandler]` | Cost tracking callback with token usage |
| `ragas_traces` | `Dict` | Execution traces for debugging |

**Methods:**

- `to_pandas()`: Convert scores to pandas DataFrame
- `total_tokens()`: Get total token count across all metrics
- `total_cost()`: Get total cost in USD (if token_usage_parser provided)

**Sources:** [src/ragas/dataset_schema.py]()

---

## 12.2 Metrics API

### Base Metric Classes

#### Metric

Abstract base class for all metrics.

**Location:** [src/ragas/metrics/base.py:74-151]()

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Metric identifier, auto-generated from class name if not provided |
| `_required_columns` | `Dict[MetricType, Set[str]]` | Columns required by this metric for each sample type |

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `init()` | `init(run_config: RunConfig) -> None` | Initialize metric with runtime configuration |
| `required_columns` | Property | Returns required columns without optional/ignored markers |
| `get_required_columns()` | `get_required_columns(with_optional: bool = False) -> Dict[str, Set[str]]` | Get required columns, optionally including optional columns |

**Sources:** [src/ragas/metrics/base.py:74-151]()

---

#### MetricWithLLM

Base class for metrics that require a language model.

**Location:** [src/ragas/metrics/base.py:154-376]()

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm` | `Optional[BaseRagasLLM]` | Language model instance. Accepts both `BaseRagasLLM` and `InstructorBaseRagasLLM` via duck typing |
| `output_type` | `Optional[MetricOutputType]` | Type of output: `BINARY`, `DISCRETE`, `CONTINUOUS`, or `RANKING` |

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `init()` | `init(run_config: RunConfig) -> None` | Initializes LLM with run config. Raises `ValueError` if `llm` is `None` |
| `train()` | `train(path: str, demonstration_config: Optional[DemonstrationConfig] = None, instruction_config: Optional[InstructionConfig] = None, ...) -> None` | Train metric using local JSON data with instruction optimization and/or demonstration examples |

**Example:**

```python
from ragas.metrics import Faithfulness
from ragas.llms import llm_factory
from openai import OpenAI

# Initialize LLM
llm = llm_factory("gpt-4o-mini", client=OpenAI())

# Create metric with LLM
faithfulness = Faithfulness(llm=llm)
```

**Sources:** [src/ragas/metrics/base.py:154-376]()

---

#### MetricWithEmbeddings

Base class for metrics that require embeddings.

**Location:** [src/ragas/metrics/base.py:378-390]()

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `embeddings` | `Optional[Union[BaseRagasEmbeddings, BaseRagasEmbedding]]` | Embedding model instance. Supports both legacy and modern interfaces |

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `init()` | `init(run_config: RunConfig) -> None` | Initializes embeddings with run config. Raises `ValueError` if `embeddings` is `None` |

**Sources:** [src/ragas/metrics/base.py:378-390]()

---

#### SingleTurnMetric

Base class for metrics evaluating single-turn (question-answer) interactions.

**Location:** [src/ragas/metrics/base.py:392-514]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `single_turn_score()` | `single_turn_score(sample: SingleTurnSample, callbacks: Callbacks = None) -> float` | Synchronous scoring method. May raise `ImportError` if `nest_asyncio` not installed in Jupyter |
| `single_turn_ascore()` | `async single_turn_ascore(sample: SingleTurnSample, callbacks: Callbacks = None, timeout: Optional[float] = None) -> float` | Asynchronous scoring method with optional timeout |
| `_single_turn_ascore()` | `async _single_turn_ascore(sample: SingleTurnSample, callbacks: Callbacks) -> float` | Abstract method to implement actual scoring logic |

**Example:**

```python
from ragas.dataset_schema import SingleTurnSample

sample = SingleTurnSample(
    user_input="What is X?",
    response="X is Y",
    retrieved_contexts=["Context about X..."]
)

score = await metric.single_turn_ascore(sample)
```

**Sources:** [src/ragas/metrics/base.py:392-514]()

---

#### MultiTurnMetric

Base class for metrics evaluating multi-turn conversations.

**Location:** [src/ragas/metrics/base.py:516-638]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `multi_turn_score()` | `multi_turn_score(sample: MultiTurnSample, callbacks: Callbacks = None) -> float` | Synchronous scoring method |
| `multi_turn_ascore()` | `async multi_turn_ascore(sample: MultiTurnSample, callbacks: Callbacks = None, timeout: Optional[float] = None) -> float` | Asynchronous scoring method with optional timeout |
| `_multi_turn_ascore()` | `async _multi_turn_ascore(sample: MultiTurnSample, callbacks: Callbacks) -> float` | Abstract method to implement actual scoring logic |

**Sources:** [src/ragas/metrics/base.py:516-638]()

---

### Concrete Metrics

The following table summarizes key concrete metrics available in Ragas. For detailed metric documentation, see [RAG Evaluation Metrics](#4.2).

| Metric | Class | Required Columns | Output Type | Description |
|--------|-------|------------------|-------------|-------------|
| `faithfulness` | `Faithfulness` | `user_input`, `response`, `retrieved_contexts` | Continuous | Measures groundedness of response in retrieved contexts |
| `context_precision` | `ContextPrecision` | `user_input`, `retrieved_contexts`, `reference` | Continuous | Measures ranking quality of retrieved contexts |
| `context_recall` | `ContextRecall` | `user_input`, `retrieved_contexts`, `reference` | Continuous | Measures coverage of reference in retrieved contexts |
| `answer_relevancy` | `AnswerRelevancy` | `user_input`, `response` | Continuous | Measures relevance of response to user input |
| `answer_correctness` | `AnswerCorrectness` | `user_input`, `response`, `reference` | Continuous | Combines factuality and semantic similarity vs reference |
| `context_utilization` | `ContextUtilization` | `user_input`, `response`, `retrieved_contexts` | Continuous | Measures how well response utilizes retrieved contexts |

**Import Locations:**

```python
# Modern import (recommended)
from ragas.metrics.collections import (
    faithfulness,
    context_precision,
    context_recall,
    answer_relevancy,
    answer_correctness,
)

# Deprecated import (still works but will be removed in v1.0)
from ragas.metrics import faithfulness, context_precision
```

**Sources:** [src/ragas/metrics/__init__.py:1-200](), [src/ragas/metrics/_faithfulness.py:134-276](), [src/ragas/metrics/_context_precision.py:82-331]()

---

## 12.3 LLM and Embedding API

### llm_factory()

Factory function for creating LLM instances with automatic adapter detection.

**Location:** [src/ragas/llms/base.py]()

**Signature:**
```python
def llm_factory(
    model: str = "gpt-4o-mini",
    provider: Optional[str] = None,
    client: Optional[Any] = None,
    **kwargs
) -> Union[InstructorLLM, LiteLLMStructuredLLM]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Model identifier (e.g., `"gpt-4o-mini"`, `"claude-3-5-sonnet-20241022"`) |
| `provider` | `Optional[str]` | Provider name. If `None`, inferred from client or model string |
| `client` | `Optional[Any]` | Client instance (e.g., `openai.OpenAI()`, `anthropic.Anthropic()`) |
| `**kwargs` | `Any` | Additional provider-specific parameters |

**Returns:**

- `InstructorLLM`: For providers with native instructor support (OpenAI, Anthropic, Azure, Groq, Mistral)
- `LiteLLMStructuredLLM`: For providers supported via LiteLLM (Google, 100+ others)

**Adapter Selection Logic:**

```mermaid
graph TB
    Factory["llm_factory()"]
    CheckClient["Check client type"]
    
    OpenAIClient["OpenAI client?"]
    AnthropicClient["Anthropic client?"]
    GoogleClient["Google client?"]
    LangChainClient["LangChain client?"]
    
    InstructorAdapter["InstructorAdapter<br/>Patches client with<br/>instructor library"]
    LiteLLMAdapter["LiteLLMAdapter<br/>Uses litellm.completion"]
    
    InstructorLLM["InstructorLLM<br/>[llms/base.py]"]
    LiteLLMStructured["LiteLLMStructuredLLM<br/>[llms/base.py]"]
    
    Factory --> CheckClient
    CheckClient --> OpenAIClient
    CheckClient --> AnthropicClient
    CheckClient --> GoogleClient
    CheckClient --> LangChainClient
    
    OpenAIClient -->|Yes| InstructorAdapter
    AnthropicClient -->|Yes| InstructorAdapter
    GoogleClient -->|Yes| LiteLLMAdapter
    LangChainClient --> InstructorAdapter
    
    InstructorAdapter --> InstructorLLM
    LiteLLMAdapter --> LiteLLMStructured
```

**Example Usage:**

```python
from ragas.llms import llm_factory
from openai import OpenAI

# OpenAI
llm = llm_factory("gpt-4o-mini", client=OpenAI())

# Anthropic
from anthropic import Anthropic
llm = llm_factory("claude-3-5-sonnet-20241022", client=Anthropic())

# Google (via LiteLLM)
llm = llm_factory("gemini/gemini-2.0-flash-exp")

# With provider-specific parameters
llm = llm_factory(
    "gpt-4o-mini",
    client=OpenAI(),
    temperature=0.7,
    max_tokens=1000
)
```

**Sources:** [src/ragas/llms/base.py]()

---

### embedding_factory()

Factory function for creating embedding instances.

**Location:** [src/ragas/embeddings/base.py]()

**Signature:**
```python
def embedding_factory(
    model: str = "text-embedding-3-small",
    provider: Optional[str] = None,
    client: Optional[Any] = None,
    **kwargs
) -> BaseRagasEmbedding
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Embedding model identifier (e.g., `"text-embedding-3-small"`) |
| `provider` | `Optional[str]` | Provider name. If `None`, inferred from client |
| `client` | `Optional[Any]` | Client instance (e.g., `openai.OpenAI()`) |
| `**kwargs` | `Any` | Additional provider-specific parameters |

**Returns:**

- `BaseRagasEmbedding`: Modern embedding interface with `embed_text()` and `aembed_text()` methods

**Example Usage:**

```python
from ragas.embeddings import embedding_factory
from openai import OpenAI

# OpenAI embeddings
embeddings = embedding_factory(
    "text-embedding-3-small",
    client=OpenAI()
)

# Use in metrics
from ragas.metrics import AnswerSimilarity
metric = AnswerSimilarity(embeddings=embeddings)
```

**Sources:** [src/ragas/embeddings/base.py]()

---

### InstructorLLM

LLM wrapper providing structured output via the instructor library.

**Location:** [src/ragas/llms/base.py]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `generate()` | `generate(prompt: str, response_model: Type[BaseModel], **kwargs) -> BaseModel` | Synchronous generation with structured output |
| `agenerate()` | `async agenerate(prompt: str, response_model: Type[BaseModel], **kwargs) -> BaseModel` | Asynchronous generation with structured output |

**Provider-Specific Parameters:**

The `InstructorLLM` class handles provider-specific parameter mapping automatically:

- **OpenAI reasoning models** (o1, o3): Maps `temperature` → `reasoning_effort`, removes unsupported params
- **Google Gemini**: Wraps parameters in `generation_config` dict
- **Anthropic**: Supports native structured output

**Sources:** [src/ragas/llms/base.py]()

---

## 12.4 Dataset and Schema API

### EvaluationDataset

Container for evaluation samples with validation and serialization.

**Location:** [src/ragas/dataset_schema.py]()

**Signature:**
```python
class EvaluationDataset:
    samples: List[Union[SingleTurnSample, MultiTurnSample]]
```

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `from_list()` | `@classmethod from_list(cls, data: List[Dict]) -> EvaluationDataset` | Create dataset from list of dictionaries |
| `from_pandas()` | `@classmethod from_pandas(cls, df: pd.DataFrame) -> EvaluationDataset` | Create dataset from pandas DataFrame |
| `from_hf_dataset()` | `@classmethod from_hf_dataset(cls, dataset: Dataset) -> EvaluationDataset` | Create from HuggingFace Dataset |
| `to_hf_dataset()` | `to_hf_dataset() -> Dataset` | Convert to HuggingFace Dataset |
| `to_pandas()` | `to_pandas() -> pd.DataFrame` | Convert to pandas DataFrame |
| `get_sample_type()` | `get_sample_type() -> Type[Union[SingleTurnSample, MultiTurnSample]]` | Get the sample type (single-turn or multi-turn) |
| `features()` | `features() -> Set[str]` | Get set of all available column names |

**Example Usage:**

```python
from ragas.dataset_schema import EvaluationDataset

# From list of dicts
data = [
    {
        "user_input": "What is X?",
        "response": "X is Y",
        "retrieved_contexts": ["Context..."]
    }
]
dataset = EvaluationDataset.from_list(data)

# From pandas
import pandas as pd
df = pd.DataFrame(data)
dataset = EvaluationDataset.from_pandas(df)

# Check sample type
sample_type = dataset.get_sample_type()  # SingleTurnSample

# Get available columns
columns = dataset.features()  # {"user_input", "response", "retrieved_contexts"}
```

**Sources:** [src/ragas/dataset_schema.py]()

---

### SingleTurnSample

Data class representing a single question-answer interaction.

**Location:** [src/ragas/dataset_schema.py]()

**Attributes:**

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_input` | `Optional[str]` | No | User's question or input |
| `response` | `Optional[str]` | No | System's response/answer |
| `retrieved_contexts` | `Optional[List[str]]` | No | Retrieved context chunks |
| `reference_contexts` | `Optional[List[str]]` | No | Ground truth reference contexts |
| `reference` | `Optional[str]` | No | Ground truth reference answer |
| `rubric` | `Optional[Dict[str, str]]` | No | Evaluation rubric for custom metrics |
| `retrieved_context_ids` | `Optional[List[Union[str, int]]]` | No | IDs of retrieved contexts (for ID-based metrics) |
| `reference_context_ids` | `Optional[List[Union[str, int]]]` | No | IDs of reference contexts (for ID-based metrics) |

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `to_dict()` | `to_dict() -> Dict` | Convert to dictionary |
| `model_dump()` | `model_dump(include: Set[str] = None) -> Dict` | Pydantic serialization with optional field filtering |

**Example:**

```python
from ragas.dataset_schema import SingleTurnSample

sample = SingleTurnSample(
    user_input="What is the capital of France?",
    response="Paris",
    retrieved_contexts=["Paris is the capital of France."],
    reference="The capital of France is Paris."
)
```

**Sources:** [src/ragas/dataset_schema.py]()

---

### MultiTurnSample

Data class representing a multi-turn conversation.

**Location:** [src/ragas/dataset_schema.py]()

**Attributes:**

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_input` | `List[Union[HumanMessage, AIMessage, ToolMessage]]` | Yes | Conversation messages |
| `reference` | `Optional[str]` | No | Ground truth reference for final response |

**Message Types:**

- `HumanMessage`: User message with `content` field
- `AIMessage`: Assistant message with `content` field
- `ToolMessage`: Tool call result with `content` and `tool_call_id` fields

**Example:**

```python
from ragas.dataset_schema import MultiTurnSample
from ragas.messages import HumanMessage, AIMessage, ToolMessage

sample = MultiTurnSample(
    user_input=[
        HumanMessage(content="What's the weather?"),
        ToolMessage(
            content="Sunny, 72°F",
            tool_call_id="call_1"
        ),
        AIMessage(content="It's sunny and 72 degrees."),
        HumanMessage(content="Should I bring an umbrella?"),
        AIMessage(content="No need for an umbrella today.")
    ]
)
```

**Sources:** [src/ragas/dataset_schema.py]()

---

## 12.5 Testset Generation API

### TestsetGenerator

Generates synthetic evaluation datasets from documents using knowledge graphs and query evolution strategies.

**Location:** [src/ragas/testset/]()

**Signature:**
```python
class TestsetGenerator:
    def __init__(
        self,
        llm: BaseRagasLLM,
        knowledge_graph: KnowledgeGraph,
        embedding_model: Optional[BaseRagasEmbedding] = None
    )
```

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `generate()` | `generate(test_size: int, query_distribution: Dict[str, float] = None, run_config: RunConfig = None) -> Testset` | Generate synthetic test samples |
| `generate_with_langchain_docs()` | `generate_with_langchain_docs(documents: List[Document], test_size: int, ...) -> Testset` | Generate from LangChain documents |
| `generate_with_llamaindex_docs()` | `generate_with_llamaindex_docs(documents: List[Document], test_size: int, ...) -> Testset` | Generate from LlamaIndex documents |

**Query Distribution:**

Controls the distribution of query complexity types:

| Evolution Strategy | Description | Typical Percentage |
|-------------------|-------------|-------------------|
| `SingleHopSpecificQuery` | Direct fact retrieval | 30% |
| `MultiHopAbstractQuery` | Abstract reasoning across documents | 20% |
| `MultiHopSpecificQuery` | Complex fact combination | 20% |
| `ReasoningQuery` | Requires inference | 20% |
| `ConditionalQuery` | If-then scenarios | 10% |

**Example Usage:**

```python
from ragas.testset import TestsetGenerator
from ragas.llms import llm_factory
from ragas.embeddings import embedding_factory

# Initialize generator
llm = llm_factory("gpt-4o-mini")
embeddings = embedding_factory("text-embedding-3-small")

generator = TestsetGenerator(
    llm=llm,
    knowledge_graph=knowledge_graph,
    embedding_model=embeddings
)

# Generate with custom distribution
testset = generator.generate(
    test_size=50,
    query_distribution={
        "single_hop": 0.4,
        "multi_hop": 0.3,
        "reasoning": 0.3
    }
)

# Convert to evaluation dataset
eval_dataset = testset.to_evaluation_dataset()
```

**Sources:** [src/ragas/testset/]()

---

### KnowledgeGraph

Graph structure for representing documents and their relationships.

**Location:** [src/ragas/testset/graph.py]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `from_documents()` | `@classmethod from_documents(cls, documents: List[Document], llm: BaseRagasLLM, ...) -> KnowledgeGraph` | Build knowledge graph from documents |
| `add_node()` | `add_node(node: Node) -> None` | Add node to graph |
| `add_edge()` | `add_edge(source: str, target: str, relationship: str) -> None` | Add relationship edge |
| `get_node()` | `get_node(node_id: str) -> Optional[Node]` | Retrieve node by ID |

**Node Types:**

- `CHUNK`: Document chunk/passage
- `DOCUMENT`: Full document
- `SUMMARY`: Document summary
- `KEYPHRASE`: Extracted keyphrase
- `THEME`: Identified theme

**Sources:** [src/ragas/testset/graph.py]()

---

### Testset

Container for generated test samples.

**Location:** [src/ragas/testset/]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `to_evaluation_dataset()` | `to_evaluation_dataset() -> EvaluationDataset` | Convert to `EvaluationDataset` for evaluation |
| `to_pandas()` | `to_pandas() -> pd.DataFrame` | Convert to pandas DataFrame |
| `to_hf_dataset()` | `to_hf_dataset() -> Dataset` | Convert to HuggingFace Dataset |

**Sample Structure:**

Each `TestsetSample` contains:
- `user_input`: Generated question
- `reference`: Ground truth answer
- `reference_contexts`: Source contexts used to generate the question
- `metadata`: Evolution strategy and other metadata

**Sources:** [src/ragas/testset/]()

---

## 12.6 Prompt System API

### PydanticPrompt

Type-safe prompt template with structured input/output via Pydantic models.

**Location:** [src/ragas/prompt/pydantic_prompt.py]()

**Signature:**
```python
class PydanticPrompt(Generic[InputModel, OutputModel]):
    instruction: str
    input_model: Type[InputModel]
    output_model: Type[OutputModel]
    examples: List[Tuple[InputModel, OutputModel]]
    language: str = "english"
```

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `generate()` | `async generate(data: InputModel, llm: BaseRagasLLM, callbacks: Callbacks = None) -> OutputModel` | Generate output from single input |
| `generate_multiple()` | `async generate_multiple(data: InputModel, llm: BaseRagasLLM, n: int = 1, ...) -> List[OutputModel]` | Generate multiple outputs (for ensembling) |
| `to_string()` | `to_string(data: InputModel) -> str` | Format prompt as string |

**Example Usage:**

```python
from pydantic import BaseModel, Field
from ragas.prompt import PydanticPrompt

# Define models
class QuestionInput(BaseModel):
    context: str = Field(description="Context to generate question from")

class QuestionOutput(BaseModel):
    question: str = Field(description="Generated question")

# Create prompt
class QuestionGenerationPrompt(PydanticPrompt[QuestionInput, QuestionOutput]):
    instruction = "Generate a question based on the given context."
    input_model = QuestionInput
    output_model = QuestionOutput
    examples = [
        (
            QuestionInput(context="Paris is the capital of France."),
            QuestionOutput(question="What is the capital of France?")
        )
    ]

# Use prompt
prompt = QuestionGenerationPrompt()
output = await prompt.generate(
    data=QuestionInput(context="Rome is in Italy."),
    llm=llm
)
print(output.question)  # "Where is Rome located?"
```

**Sources:** [src/ragas/prompt/pydantic_prompt.py]()

---

### PromptMixin

Mixin class for components with multiple prompts, enabling bulk operations.

**Location:** [src/ragas/prompt/mixin.py]()

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `get_prompts()` | `get_prompts() -> Dict[str, PydanticPrompt]` | Get all prompts from the component |
| `set_prompts()` | `set_prompts(**prompts: PydanticPrompt) -> None` | Set multiple prompts at once |
| `adapt_prompts()` | `adapt_prompts(language: str, llm: BaseRagasLLM, adapt_instruction: bool = True) -> None` | Translate prompts to different language |

**Example:**

```python
# Metrics inherit from PromptMixin
from ragas.metrics import Faithfulness

metric = Faithfulness()

# Get all prompts
prompts = metric.get_prompts()
# {"nli_statements_prompt": ..., "statement_generator_prompt": ...}

# Adapt to different language
metric.adapt_prompts(
    language="french",
    llm=llm,
    adapt_instruction=True
)
```

**Sources:** [src/ragas/prompt/mixin.py]()

---

## 12.7 Utilities API

### Executor

Async executor for parallel metric computation with progress tracking.

**Location:** [src/ragas/executor.py]()

**Signature:**
```python
class Executor:
    def __init__(
        self,
        desc: str = "Evaluating",
        keep_progress_bar: bool = True,
        raise_exceptions: bool = False,
        run_config: RunConfig = None,
        show_progress: bool = True,
        batch_size: Optional[int] = None,
        pbar: Optional[tqdm] = None
    )
```

**Key Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `submit()` | `submit(func: Callable, *args, name: str = None, timeout: float = None, **kwargs) -> None` | Submit async task for execution |
| `results()` | `results() -> List[Any]` | Get results synchronously (blocks) |
| `aresults()` | `async aresults() -> List[Any]` | Get results asynchronously |
| `cancel()` | `cancel() -> None` | Cancel all pending tasks |

**Example:**

```python
from ragas.executor import Executor
from ragas.run_config import RunConfig

executor = Executor(
    desc="Custom evaluation",
    show_progress=True,
    batch_size=10,
    run_config=RunConfig(timeout=60)
)

# Submit tasks
for sample in samples:
    executor.submit(
        metric.single_turn_ascore,
        sample,
        callbacks=callbacks,
        name=f"{metric.name}-{i}",
        timeout=30
    )

# Get results
results = await executor.aresults()
```

**Sources:** [src/ragas/executor.py]()

---

### RunConfig

Runtime configuration for controlling execution behavior.

**Location:** [src/ragas/run_config.py]()

**Attributes:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `timeout` | `Optional[float]` | `None` | Timeout in seconds for async operations |
| `max_retries` | `int` | `1` | Maximum retry attempts for failed operations |
| `max_workers` | `int` | `16` | Maximum concurrent workers |
| `max_wait` | `int` | `60` | Maximum wait time between retries (seconds) |
| `seed` | `Optional[int]` | `None` | Random seed for reproducibility |

**Example:**

```python
from ragas.run_config import RunConfig
from ragas import evaluate

run_config = RunConfig(
    timeout=120,
    max_retries=3,
    max_workers=8,
    seed=42
)

result = evaluate(
    dataset,
    metrics=metrics,
    run_config=run_config
)
```

**Sources:** [src/ragas/run_config.py]()

---

### Validation Functions

Utility functions for validating datasets before evaluation.

**Location:** [src/ragas/validation.py:1-64]()

#### remap_column_names()

```python
def remap_column_names(
    dataset: Dataset,
    column_map: Dict[str, str]
) -> Dataset
```

Remaps dataset column names to match Ragas expected names.

**Parameters:**
- `dataset`: HuggingFace Dataset
- `column_map`: Mapping from Ragas expected names to dataset column names

**Example:**

```python
from ragas.validation import remap_column_names

dataset = remap_column_names(
    dataset,
    column_map={"retrieved_contexts": "contexts_v1"}
)
```

---

#### validate_required_columns()

```python
def validate_required_columns(
    ds: EvaluationDataset,
    metrics: Sequence[Metric]
) -> None
```

Validates that dataset contains all columns required by metrics. Raises `ValueError` if validation fails.

**Sources:** [src/ragas/validation.py:37-47]()

---

#### validate_supported_metrics()

```python
def validate_supported_metrics(
    ds: EvaluationDataset,
    metrics: Sequence[Metric]
) -> None
```

Validates that all metrics support the dataset's sample type (single-turn vs multi-turn). Raises `ValueError` if validation fails.

**Sources:** [src/ragas/validation.py:50-63]()

---

## API Usage Patterns

### Pattern 1: Basic Evaluation

```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from datasets import Dataset

# Create dataset
dataset = Dataset.from_dict({
    "user_input": ["What is X?"],
    "response": ["X is Y"],
    "retrieved_contexts": [["Context about X"]]
})

# Evaluate with default LLM
result = evaluate(dataset, metrics=[faithfulness, answer_relevancy])
print(result.scores)
```

---

### Pattern 2: Custom LLM and Embeddings

```python
from ragas import evaluate
from ragas.llms import llm_factory
from ragas.embeddings import embedding_factory
from openai import OpenAI

# Configure models
llm = llm_factory("gpt-4o", client=OpenAI())
embeddings = embedding_factory("text-embedding-3-large", client=OpenAI())

# Evaluate
result = evaluate(
    dataset,
    metrics=metrics,
    llm=llm,
    embeddings=embeddings
)
```

---

### Pattern 3: Column Remapping

```python
from ragas import evaluate

# Dataset has non-standard column names
result = evaluate(
    dataset,
    metrics=metrics,
    column_map={
        "user_input": "question",
        "retrieved_contexts": "contexts_v1",
        "response": "answer"
    }
)
```

---

### Pattern 4: Cancellable Execution

```python
from ragas import evaluate

# Get executor for cancellable execution
executor = evaluate(
    dataset,
    metrics=metrics,
    return_executor=True
)

# Cancel if needed
executor.cancel()

# Or get results
results = await executor.aresults()
```

---

**Sources:** [src/ragas/evaluation.py:348-484](), [src/ragas/validation.py:14-20]()

---


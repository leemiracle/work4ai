<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 11 Common Patterns and Examples · fetched 2026-11-13 -->

# Common Patterns and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/js/commonroom.js](docs/_static/js/commonroom.js)
- [docs/_static/qasper_data_collection.png](docs/_static/qasper_data_collection.png)
- [docs/concepts/feedback/index.md](docs/concepts/feedback/index.md)
- [docs/concepts/test_data_generation/agents.md](docs/concepts/test_data_generation/agents.md)
- [docs/extra/overrides/main.html](docs/extra/overrides/main.html)
- [docs/howtos/applications/index.md](docs/howtos/applications/index.md)
- [docs/howtos/applications/prompt_optimization.md](docs/howtos/applications/prompt_optimization.md)
- [docs/howtos/applications/singlehop_testset_gen.md](docs/howtos/applications/singlehop_testset_gen.md)
- [docs/howtos/customizations/testgenerator/index.md](docs/howtos/customizations/testgenerator/index.md)
- [examples/iterate_prompt/evals.py](examples/iterate_prompt/evals.py)
- [examples/iterate_prompt/run_prompt.py](examples/iterate_prompt/run_prompt.py)
- [examples/ragas_examples/agent_evals/evals.py](examples/ragas_examples/agent_evals/evals.py)
- [examples/ragas_examples/benchmark_llm/evals.py](examples/ragas_examples/benchmark_llm/evals.py)
- [examples/ragas_examples/benchmark_llm/prompt.py](examples/ragas_examples/benchmark_llm/prompt.py)

</details>



This page provides practical examples and reusable patterns for common Ragas use cases. It demonstrates how to structure evaluation code, configure metrics, handle datasets, and integrate LLMs for typical scenarios. The examples shown here use actual code constructs from the framework to illustrate best practices.

For detailed walkthroughs of specific workflows, see:
- Basic evaluation setup: [#11.1](#11.1)
- RAG pipeline evaluation: [#11.2](#11.2)
- Multi-turn agent evaluation: [#11.3](#11.3)
- Test data generation: [#11.4](#11.4)
- Custom metric creation: [#11.5](#11.5)

## Core Evaluation Pattern

The fundamental pattern in Ragas involves three components: a dataset containing samples to evaluate, metrics to compute scores, and an LLM to power the evaluation. The `evaluate()` function orchestrates this workflow.

### Basic Evaluation Flow

```mermaid
graph LR
    Dataset["EvaluationDataset<br/>(SingleTurnSample[])"]
    MetricList["List[Metric]<br/>e.g. [faithfulness, context_precision]"]
    LLM["BaseRagasLLM<br/>from llm_factory()"]
    
    Evaluate["evaluate()<br/>src/ragas/evaluation.py:349"]
    
    Validation["validate_required_columns()<br/>validate_supported_metrics()"]
    Init["metric.init(run_config)"]
    Executor["Executor.submit()<br/>metric.single_turn_ascore()"]
    
    Result["EvaluationResult<br/>scores + traces + costs"]
    
    Dataset --> Evaluate
    MetricList --> Evaluate
    LLM --> Evaluate
    
    Evaluate --> Validation
    Validation --> Init
    Init --> Executor
    Executor --> Result
```

**Sources:** [src/ragas/evaluation.py:349-484](), [src/ragas/dataset_schema.py]()

### Code Example: Minimal Evaluation

```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from ragas.dataset_schema import SingleTurnSample, EvaluationDataset
from ragas.llms import llm_factory
from openai import OpenAI

# Create dataset with SingleTurnSample objects
samples = [
    SingleTurnSample(
        user_input="What is the capital of France?",
        response="Paris is the capital of France.",
        retrieved_contexts=["Paris is the capital and largest city of France."]
    )
]
dataset = EvaluationDataset(samples=samples)

# Configure LLM via llm_factory
client = OpenAI()
llm = llm_factory("gpt-4o-mini", client=client)

# Run evaluation
result = evaluate(
    dataset=dataset,
    metrics=[faithfulness, answer_relevancy],
    llm=llm
)

# Access results
print(result.scores)  # List of score dictionaries
```

**Sources:** [README.md:97-134](), [src/ragas/evaluation.py:369-445]()

## Metric Configuration Patterns

Metrics in Ragas follow inheritance patterns based on their requirements and sample types they support.

### Metric Hierarchy Pattern

```mermaid
graph TB
    Metric["Metric<br/>base class<br/>required_columns, init()"]
    
    MetricWithLLM["MetricWithLLM<br/>+llm: BaseRagasLLM<br/>+output_type"]
    MetricWithEmb["MetricWithEmbeddings<br/>+embeddings"]
    
    SingleTurn["SingleTurnMetric<br/>single_turn_score()<br/>_single_turn_ascore()"]
    MultiTurn["MultiTurnMetric<br/>multi_turn_score()<br/>_multi_turn_ascore()"]
    
    Faithfulness["Faithfulness<br/>MetricWithLLM + SingleTurnMetric"]
    AnswerRel["AnswerRelevancy<br/>MetricWithLLM + SingleTurnMetric"]
    AnswerSim["AnswerSimilarity<br/>MetricWithEmbeddings + SingleTurnMetric"]
    
    Metric --> MetricWithLLM
    Metric --> MetricWithEmb
    Metric --> SingleTurn
    Metric --> MultiTurn
    
    MetricWithLLM --> Faithfulness
    SingleTurn --> Faithfulness
    
    MetricWithLLM --> AnswerRel
    SingleTurn --> AnswerRel
    
    MetricWithEmb --> AnswerSim
    SingleTurn --> AnswerSim
```

**Sources:** [src/ragas/metrics/base.py:75-152](), [src/ragas/metrics/base.py:154-189](), [src/ragas/metrics/base.py:378-390]()

### Pattern: Metric Initialization

Metrics require initialization with a `RunConfig` before evaluation. The pattern automatically assigns LLMs and embeddings if not explicitly set.

```python
from ragas.metrics import Faithfulness
from ragas.llms import llm_factory
from ragas.run_config import RunConfig
from openai import OpenAI

# Pattern 1: Explicit LLM assignment
metric = Faithfulness()
client = OpenAI()
metric.llm = llm_factory("gpt-4o-mini", client=client)

# Pattern 2: Auto-assignment during evaluate()
# If metric.llm is None, evaluate() assigns default LLM
result = evaluate(
    dataset=dataset,
    metrics=[Faithfulness()],  # LLM auto-assigned
    llm=llm_factory("gpt-4o-mini", client=client)
)

# Pattern 3: Custom RunConfig
run_config = RunConfig(
    timeout=120,
    max_retries=3,
    max_workers=4
)
metric.init(run_config)
```

**Sources:** [src/ragas/evaluation.py:169-200](), [src/ragas/metrics/base.py:169-189](), [src/ragas/run_config.py]()

## Dataset Handling Patterns

Ragas supports multiple dataset formats with automatic conversion.

### Dataset Type Mapping

```mermaid
graph LR
    subgraph "Input Formats"
        HF["HuggingFace Dataset<br/>Dataset.from_dict()"]
        Pandas["Pandas DataFrame<br/>df.to_dict('records')"]
        List["List[Dict]<br/>raw Python"]
    end
    
    subgraph "Internal Format"
        EvalDataset["EvaluationDataset<br/>from_list() / from_pandas()"]
        Samples["List[SingleTurnSample]<br/>or List[MultiTurnSample]"]
    end
    
    subgraph "Conversion Layer"
        Convert["convert_v1_to_v2_dataset()<br/>remap_column_names()"]
    end
    
    HF --> Convert
    Pandas --> Convert
    List --> Convert
    
    Convert --> EvalDataset
    EvalDataset --> Samples
```

**Sources:** [src/ragas/evaluation.py:146-155](), [src/ragas/dataset_schema.py](), [src/ragas/utils.py:213-239]()

### Pattern: Dataset Creation

```python
from ragas.dataset_schema import SingleTurnSample, EvaluationDataset
import pandas as pd

# Pattern 1: From list of samples
samples = [
    SingleTurnSample(
        user_input="Question 1",
        response="Answer 1",
        retrieved_contexts=["Context 1"]
    ),
    SingleTurnSample(
        user_input="Question 2",
        response="Answer 2",
        retrieved_contexts=["Context 2"]
    )
]
dataset = EvaluationDataset(samples=samples)

# Pattern 2: From pandas DataFrame
df = pd.DataFrame({
    "user_input": ["Question 1", "Question 2"],
    "response": ["Answer 1", "Answer 2"],
    "retrieved_contexts": [["Context 1"], ["Context 2"]]
})
dataset = EvaluationDataset.from_pandas(df)

# Pattern 3: Legacy v1 format (auto-converted)
from datasets import Dataset
hf_dataset = Dataset.from_dict({
    "question": ["Question 1"],        # v1 column name
    "answer": ["Answer 1"],           # v1 column name
    "contexts": [["Context 1"]]       # v1 column name
})
# evaluate() auto-converts v1 -> v2 column names
result = evaluate(hf_dataset, metrics=[faithfulness])
```

**Sources:** [src/ragas/dataset_schema.py](), [src/ragas/evaluation.py:146-151](), [src/ragas/utils.py:227-234]()

### Pattern: Column Mapping

```python
# Custom column names via column_map
dataset = Dataset.from_dict({
    "query": ["What is AI?"],           # Custom name
    "model_output": ["AI is..."],       # Custom name
    "docs": [["Document 1"]]            # Custom name
})

result = evaluate(
    dataset,
    metrics=[faithfulness],
    column_map={
        "user_input": "query",
        "response": "model_output",
        "retrieved_contexts": "docs"
    }
)
```

**Sources:** [src/ragas/evaluation.py:147-148](), [src/ragas/validation.py]()

## LLM and Embeddings Setup Patterns

The `llm_factory` provides provider-agnostic LLM initialization with automatic adapter detection.

### LLM Factory Pattern

```mermaid
graph TB
    Client["Client Object<br/>OpenAI, Anthropic, etc."]
    ModelName["Model Name<br/>'gpt-4o', 'claude-3', etc."]
    
    Factory["llm_factory(model, client)<br/>src/ragas/llms/llm_factory.py"]
    
    Detection["Adapter Detection<br/>inspect client type"]
    
    Instructor["InstructorAdapter<br/>OpenAI, Anthropic, Google"]
    LiteLLM["LiteLLMAdapter<br/>100+ providers"]
    
    RagasLLM["InstructorBaseRagasLLM<br/>Unified interface"]
    
    Client --> Factory
    ModelName --> Factory
    Factory --> Detection
    
    Detection --> Instructor
    Detection --> LiteLLM
    
    Instructor --> RagasLLM
    LiteLLM --> RagasLLM
```

**Sources:** [src/ragas/llms/llm_factory.py](), [src/ragas/llms/base.py]()

### Code Example: LLM Patterns

```python
from ragas.llms import llm_factory

# Pattern 1: OpenAI
from openai import OpenAI
client = OpenAI()
llm = llm_factory("gpt-4o-mini", client=client)

# Pattern 2: OpenAI with async
from openai import AsyncOpenAI
client = AsyncOpenAI()
llm = llm_factory("gpt-4o", client=client)

# Pattern 3: Anthropic
from anthropic import Anthropic
client = Anthropic()
llm = llm_factory("claude-3-opus-20240229", client=client)

# Pattern 4: Google
import google.generativeai as genai
genai.configure(api_key="your-key")
llm = llm_factory("gemini-1.5-pro")

# Pattern 5: Any LiteLLM-supported provider
from litellm import completion
llm = llm_factory("groq/mixtral-8x7b-32768")
```

**Sources:** [src/ragas/llms/llm_factory.py](), [README.md:107-109]()

### Embeddings Factory Pattern

```python
from ragas.embeddings import embedding_factory

# Pattern 1: Default (inferred from LLM provider)
# If using OpenAI LLM, auto-uses OpenAI embeddings
embeddings = embedding_factory()

# Pattern 2: Explicit provider with client
from openai import OpenAI
client = OpenAI()
embeddings = embedding_factory(
    provider="openai",
    model="text-embedding-3-small",
    client=client
)

# Pattern 3: Auto-inference during evaluate()
result = evaluate(
    dataset,
    metrics=[answer_similarity],  # Requires embeddings
    llm=llm  # Embeddings inferred from LLM provider
)
```

**Sources:** [src/ragas/evaluation.py:182-194](), [src/ragas/embeddings/base.py]()

## Single-Turn vs Multi-Turn Patterns

The framework differentiates between simple Q&A (single-turn) and conversational flows (multi-turn).

### Sample Type Decision Flow

```mermaid
graph TD
    Input["Evaluation Input"]
    
    Check{"Sample Type?"}
    
    ST["SingleTurnSample<br/>user_input, response,<br/>retrieved_contexts, reference"]
    MT["MultiTurnSample<br/>user_input, messages[]"]
    
    STMetric["SingleTurnMetric<br/>_single_turn_ascore(sample)"]
    MTMetric["MultiTurnMetric<br/>_multi_turn_ascore(sample)"]
    
    Executor["Executor.submit()<br/>parallel evaluation"]
    
    Input --> Check
    Check -->|"Simple Q&A"| ST
    Check -->|"Conversation"| MT
    
    ST --> STMetric
    MT --> MTMetric
    
    STMetric --> Executor
    MTMetric --> Executor
```

**Sources:** [src/ragas/evaluation.py:243-278](), [src/ragas/metrics/base.py:392-514](), [src/ragas/metrics/base.py:516-638]()

### Pattern: Single-Turn Sample

```python
from ragas.dataset_schema import SingleTurnSample

# Pattern: Simple Q&A evaluation
sample = SingleTurnSample(
    user_input="What causes rain?",
    response="Rain is caused by water vapor condensing in the atmosphere.",
    retrieved_contexts=[
        "Water evaporates from oceans and lakes.",
        "Water vapor condenses into clouds when air cools."
    ],
    reference="Rain forms when water vapor condenses."  # Optional ground truth
)

# Use with single-turn metrics
from ragas.metrics import faithfulness, answer_relevancy
score = faithfulness.single_turn_score(sample)
```

**Sources:** [src/ragas/dataset_schema.py](), [src/ragas/metrics/base.py:412-458]()

### Pattern: Multi-Turn Sample

```python
from ragas.dataset_schema import MultiTurnSample, HumanMessage, AIMessage, ToolMessage

# Pattern: Conversational evaluation
sample = MultiTurnSample(
    user_input="Help me book a flight",
    messages=[
        HumanMessage(content="I need to fly from NYC to SF"),
        AIMessage(
            content="I'll search for flights.",
            tool_calls=[{"name": "search_flights", "args": {"from": "NYC", "to": "SF"}}]
        ),
        ToolMessage(
            content='{"flights": [...]}',
            tool_call_id="call_123"
        ),
        AIMessage(content="Here are available flights: ...")
    ]
)

# Use with multi-turn metrics
from ragas.metrics import ToolCallAccuracy
metric = ToolCallAccuracy()
score = metric.multi_turn_score(sample)
```

**Sources:** [src/ragas/dataset_schema.py](), [src/ragas/metrics/base.py:537-582]()

## Simple Metric Pattern (Discrete/Numeric/Ranking)

Ragas provides simplified metric creation for common evaluation types using decorator patterns.

### SimpleLLMMetric Class Structure

```mermaid
graph TB
    SimpleBase["SimpleBaseMetric<br/>name, allowed_values<br/>score(), ascore()"]
    
    SimpleLLM["SimpleLLMMetric<br/>+prompt: str | Prompt<br/>+_response_model"]
    
    Discrete["DiscreteMetric<br/>discrete_metric() decorator<br/>allowed_values: List[str]"]
    
    Numeric["NumericMetric<br/>numeric_metric() decorator<br/>allowed_values: (min, max)"]
    
    Ranking["RankingMetric<br/>ranking_metric() decorator<br/>allowed_values: int (choices)"]
    
    SimpleBase --> SimpleLLM
    SimpleLLM --> Discrete
    SimpleLLM --> Numeric
    SimpleLLM --> Ranking
```

**Sources:** [src/ragas/metrics/base.py:688-934](), [src/ragas/metrics/discrete.py](), [src/ragas/metrics/numeric.py](), [src/ragas/metrics/ranking.py]()

### Code Example: DiscreteMetric from README

```python
from ragas.metrics import DiscreteMetric
from ragas.llms import llm_factory
from openai import AsyncOpenAI

# Create custom discrete metric
metric = DiscreteMetric(
    name="summary_accuracy",
    allowed_values=["accurate", "inaccurate"],
    prompt="""Evaluate if the summary is accurate and captures key information.

Response: {response}

Answer with only 'accurate' or 'inaccurate'."""
)

# Score with LLM
client = AsyncOpenAI()
llm = llm_factory("gpt-4o", client=client)

result = await metric.ascore(
    llm=llm,
    response="The summary of the text is..."
)
print(result.value)   # 'accurate' or 'inaccurate'
print(result.reason)  # Explanation
```

**Sources:** [README.md:102-133](), [src/ragas/metrics/discrete.py]()

### Pattern: Custom Function-Based Metric

```python
from ragas.metrics import discrete_metric

# Pattern: Decorator for custom evaluation logic
@discrete_metric(name="sentiment", allowed_values=["positive", "negative", "neutral"])
def sentiment_evaluator(user_input: str, response: str) -> str:
    """Synchronous evaluation function"""
    if "good" in response.lower():
        return "positive"
    elif "bad" in response.lower():
        return "negative"
    return "neutral"

# Usage
result = sentiment_evaluator.score(
    user_input="How was the experience?",
    response="It was really good!"
)
```

**Sources:** [src/ragas/metrics/discrete.py](), [src/ragas/metrics/base.py:689-752]()

## Async Execution Patterns

Ragas uses async execution internally for parallel processing. The `Executor` class manages this.

### Executor Flow

```mermaid
graph LR
    Submit["Executor.submit()<br/>metric tasks"]
    Queue["Task Queue<br/>asyncio.Queue"]
    Workers["Worker Pool<br/>max_workers"]
    
    Batch["Batch Processing<br/>batch_size"]
    Progress["Progress Bars<br/>tqdm"]
    
    Results["executor.aresults()<br/>await completion"]
    
    Submit --> Queue
    Queue --> Batch
    Batch --> Workers
    Workers --> Progress
    Progress --> Results
```

**Sources:** [src/ragas/executor.py](), [src/ragas/evaluation.py:202-287]()

### Pattern: Sync vs Async Evaluation

```python
import asyncio

# Pattern 1: Synchronous (uses nest_asyncio for Jupyter)
result = evaluate(
    dataset,
    metrics=[faithfulness],
    allow_nest_asyncio=True  # Default, enables Jupyter support
)

# Pattern 2: True async (production environments)
async def run_evaluation():
    result = await aevaluate(
        dataset,
        metrics=[faithfulness]
    )
    return result

# Run in async context
result = asyncio.run(run_evaluation())

# Pattern 3: Sync without nest_asyncio
result = evaluate(
    dataset,
    metrics=[faithfulness],
    allow_nest_asyncio=False  # Safer for production async apps
)
```

**Sources:** [src/ragas/evaluation.py:59-104](), [src/ragas/evaluation.py:455-484]()

## Callback and Tracing Patterns

The callback system enables observability, cost tracking, and integration with external tools.

### Callback Architecture

```mermaid
graph TB
    Evaluate["evaluate()<br/>callbacks param"]
    
    RagasTracer["RagasTracer<br/>captures execution traces"]
    CostCB["CostCallbackHandler<br/>token_usage_parser"]
    Custom["Custom Callbacks<br/>BaseCallbackHandler"]
    
    Groups["new_group()<br/>hierarchical chains"]
    
    EvalChain["Evaluation Chain<br/>ChainType.EVALUATION"]
    RowChain["Row Chain<br/>ChainType.ROW"]
    MetricChain["Metric Chain<br/>ChainType.METRIC"]
    
    Result["EvaluationResult<br/>scores, traces, costs"]
    
    Evaluate --> RagasTracer
    Evaluate --> CostCB
    Evaluate --> Custom
    
    RagasTracer --> Groups
    CostCB --> Groups
    
    Groups --> EvalChain
    EvalChain --> RowChain
    RowChain --> MetricChain
    
    MetricChain --> Result
```

**Sources:** [src/ragas/evaluation.py:214-241](), [src/ragas/callbacks.py](), [src/ragas/cost.py]()

### Pattern: Cost Tracking

```python
from ragas.cost import TokenUsageParser, CostCallbackHandler

# Define custom token parser
class OpenAITokenParser(TokenUsageParser):
    def get_cost_per_token(self, response):
        # Extract cost info from response
        return {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens
        }

# Use in evaluation
parser = OpenAITokenParser()
result = evaluate(
    dataset,
    metrics=[faithfulness],
    token_usage_parser=parser
)

# Access cost data
print(f"Total tokens: {result.total_tokens()}")
print(f"Total cost: ${result.total_cost():.4f}")
```

**Sources:** [src/ragas/evaluation.py:221-225](), [src/ragas/cost.py](), [src/ragas/dataset_schema.py]()

## RunConfig Pattern

`RunConfig` controls execution parameters like timeouts, retries, and parallelism.

```python
from ragas.run_config import RunConfig

# Pattern: Custom execution configuration
run_config = RunConfig(
    timeout=120,              # Timeout per metric call (seconds)
    max_retries=3,            # Retry failed calls
    max_workers=8,            # Parallel workers
    max_wait=180,             # Total wait time
    seed=42                   # Reproducibility
)

result = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy],
    run_config=run_config,
    batch_size=10,            # Process 10 samples per batch
    show_progress=True        # Show progress bars
)
```

**Sources:** [src/ragas/evaluation.py:115](), [src/ragas/run_config.py]()

## Exception Handling Patterns

```python
# Pattern 1: Graceful failure (default)
result = evaluate(
    dataset,
    metrics=[faithfulness],
    raise_exceptions=False  # Returns np.nan for failed rows
)

# Check for failures
import numpy as np
failed_rows = [
    i for i, row in enumerate(result.scores)
    if any(np.isnan(v) if isinstance(v, float) else False for v in row.values())
]

# Pattern 2: Fail-fast mode
try:
    result = evaluate(
        dataset,
        metrics=[faithfulness],
        raise_exceptions=True  # Raises on first error
    )
except Exception as e:
    print(f"Evaluation failed: {e}")
```

**Sources:** [src/ragas/evaluation.py:398-400](), [src/ragas/exceptions.py]()

## Complete Example: End-to-End Evaluation

```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision
from ragas.dataset_schema import SingleTurnSample, EvaluationDataset
from ragas.llms import llm_factory
from ragas.run_config import RunConfig
from openai import OpenAI
import pandas as pd

# Step 1: Create dataset
samples = [
    SingleTurnSample(
        user_input="What is machine learning?",
        response="Machine learning is a subset of AI...",
        retrieved_contexts=["ML is a field of study...", "AI encompasses..."],
        reference="Machine learning enables computers to learn from data."
    ),
    SingleTurnSample(
        user_input="What are neural networks?",
        response="Neural networks are computing systems...",
        retrieved_contexts=["Neural networks mimic biological neurons..."],
        reference="Neural networks are AI models inspired by the brain."
    )
]
dataset = EvaluationDataset(samples=samples)

# Step 2: Configure LLM
client = OpenAI()
llm = llm_factory("gpt-4o-mini", client=client)

# Step 3: Setup metrics
metrics = [
    faithfulness,           # Measures response-context consistency
    answer_relevancy,       # Measures response-question relevance
    context_precision       # Measures context ranking quality
]

# Step 4: Configure execution
run_config = RunConfig(
    timeout=120,
    max_retries=2,
    max_workers=4
)

# Step 5: Run evaluation
result = evaluate(
    dataset=dataset,
    metrics=metrics,
    llm=llm,
    run_config=run_config,
    show_progress=True,
    raise_exceptions=False
)

# Step 6: Analyze results
df = result.to_pandas()
print(df[["faithfulness", "answer_relevancy", "context_precision"]])

# Step 7: Access detailed traces
for trace in result.ragas_traces:
    print(f"Metric: {trace.name}")
    print(f"Duration: {trace.duration}s")
```

**Sources:** [src/ragas/evaluation.py:349-484](), [README.md:97-134](), [src/ragas/dataset_schema.py]()

---


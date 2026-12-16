<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 8 Framework Integrations · fetched 2026-11-19 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/howtos/integrations/arize.ipynb](docs/howtos/integrations/arize.ipynb)
- [docs/howtos/integrations/athina.ipynb](docs/howtos/integrations/athina.ipynb)
- [docs/howtos/integrations/haystack.ipynb](docs/howtos/integrations/haystack.ipynb)
- [docs/howtos/integrations/index.md](docs/howtos/integrations/index.md)
- [docs/howtos/integrations/langchain.ipynb](docs/howtos/integrations/langchain.ipynb)
- [docs/howtos/integrations/langsmith.ipynb](docs/howtos/integrations/langsmith.ipynb)
- [docs/howtos/integrations/openlayer.ipynb](docs/howtos/integrations/openlayer.ipynb)
- [docs/howtos/integrations/tonic-validate.ipynb](docs/howtos/integrations/tonic-validate.ipynb)
- [docs/howtos/integrations/zeno.ipynb](docs/howtos/integrations/zeno.ipynb)

</details>



This page provides an overview of how Ragas integrates with external LLM frameworks and observability platforms. It describes the integration categories, the components involved, and how data flows between Ragas and each external system.

For implementation details, see the child pages:
- LangChain adapter classes and `RagasEvaluatorChain`: [page 8.1](#8.1)
- LlamaIndex adapter classes and `evaluate()`: [page 8.2](#8.2)
- Dataset serialization (HuggingFace, pandas, CSV, JSONL): [page 8.3](#8.3)
- Observability integrations (OpikTracer, Langfuse, LangSmith, Arize Phoenix): [page 8.4](#8.4)

For the LLM and embedding adapter classes themselves (e.g., `LangchainLLMWrapper`, `LlamaIndexLLMWrapper`), see [page 6](#6).

---

## Integration Categories

Ragas integrations fall into two distinct categories:

| Category | Purpose | Examples |
|---|---|---|
| **LLM Framework Integrations** | Use Ragas metrics inside an existing LLM application framework's pipeline | LangChain, LlamaIndex, Haystack, Amazon Bedrock, Griptape, LlamaStack, OCI Gen AI, R2R, Swarm |
| **Observability / Tracing** | Ship Ragas evaluation scores and traces to a monitoring platform | Arize Phoenix, LangSmith, Athina AI, Zeno, Openlayer, Tonic Validate |

These two categories serve different roles. Framework integrations let you embed Ragas evaluation steps *inside a running pipeline*. Observability integrations let you *export evaluation scores and LLM traces* to an external UI for analysis.

Sources: [docs/howtos/integrations/index.md:1-27]()

---

## Architecture Overview

The diagram below shows how Ragas integrations relate to the core Ragas evaluation system.

**Integration Layer Architecture**

```mermaid
flowchart TD
    subgraph "External LLM Frameworks"
        LC["LangChain Pipeline"]
        LI["LlamaIndex Pipeline"]
        HS["Haystack Pipeline"]
    end

    subgraph "Ragas Integration Adapters"
        REC["RagasEvaluatorChain\n(ragas.langchain.evalchain)"]
        LIEVAL["ragas.integrations.llama_index.evaluate()"]
        HSEVAL["haystack_integrations\n.components.evaluators.ragas\n.RagasEvaluator"]
    end

    subgraph "Ragas Core"
        EVAL["evaluate() / aevaluate()"]
        METRICS["Metric classes\n(Faithfulness, ContextPrecision, etc.)"]
        LLMW["LangchainLLMWrapper\nLlamaIndexLLMWrapper"]
    end

    subgraph "Observability Platforms"
        LS["LangSmith"]
        AP["Arize Phoenix"]
        ATH["Athina AI"]
        ZENO["Zeno"]
    end

    LC --> REC
    LI --> LIEVAL
    HS --> HSEVAL

    REC --> METRICS
    LIEVAL --> EVAL
    HSEVAL --> METRICS

    EVAL --> METRICS
    METRICS --> LLMW

    EVAL -->|"traces / scores"| LS
    EVAL -->|"SpanEvaluations"| AP
    EVAL -->|"upload_results()"| ATH
    EVAL -->|"to_pandas()"| ZENO
```

Sources: [docs/howtos/integrations/index.md:1-27](), [docs/howtos/integrations/langchain.ipynb:204-216](), [docs/howtos/integrations/haystack.ipynb:240-253](), [docs/howtos/integrations/arize.ipynb:481-530]()

---

## Supported Framework Integrations

The table below maps each framework to the Ragas component used to bridge it.

| Framework | Integration Mechanism | Key Class / Function |
|---|---|---|
| LangChain | Wraps metrics in a LangChain-compatible chain | `RagasEvaluatorChain` (`ragas.langchain.evalchain`) |
| LlamaIndex | Direct `evaluate()` adapter | `ragas.integrations.llama_index.evaluate()` |
| Haystack | Haystack Pipeline component | `RagasEvaluator` (`haystack_integrations.components.evaluators.ragas`) |
| Amazon Bedrock | LLM provider via LiteLLM/Bedrock SDK | `llm_factory()` with Bedrock model strings |
| LlamaStack | LLM provider via adapter | `llm_factory()` |
| OCI Gen AI | LLM provider via adapter | `llm_factory()` |
| R2R | RAG pipeline outputs fed to `evaluate()` | `evaluate()` directly |
| Swarm | Agent outputs fed to `evaluate()` | `evaluate()` directly |
| Griptape | LLM orchestration outputs fed to `evaluate()` | `evaluate()` directly |

Sources: [docs/howtos/integrations/index.md:9-20](), [docs/howtos/integrations/haystack.ipynb:240-253](), [docs/howtos/integrations/langchain.ipynb:204-216]()

---

## LangChain Integration Pattern

The `RagasEvaluatorChain` class wraps any Ragas metric into a LangChain `Chain`, allowing it to be invoked directly on LangChain QA chain outputs or used as a custom evaluator in LangSmith.

**LangChain Integration Data Flow**

```mermaid
sequenceDiagram
    participant QAChain as "RetrievalQA (LangChain)"
    participant REC as "RagasEvaluatorChain"
    participant METRIC as "Ragas Metric\n(e.g., Faithfulness)"
    participant LS as "LangSmith"

    QAChain->>QAChain: "qa_chain({query})"
    QAChain-->>REC: "result dict\n(result, source_documents)"
    REC->>METRIC: "ascore(SingleTurnSample)"
    METRIC-->>REC: "float score"
    REC-->>REC: "return {metric_score: float}"
    REC->>LS: "evaluate_run() (optional)"
```

The chain's output key follows the pattern `{metric_name}_score`. For example, `faithfulness_chain(result)` returns a dict with key `faithfulness_score`.

Three invocation modes are supported:

| Method | Use Case |
|---|---|
| `__call__(result)` | Score a single QA chain result |
| `evaluate(examples, predictions)` | Batch evaluation over a list of examples |
| `evaluate_run(run, example)` | LangSmith-compatible evaluator interface |

Sources: [docs/howtos/integrations/langchain.ipynb:162-216](), [docs/howtos/integrations/langchain.ipynb:330-349](), [docs/howtos/integrations/langchain.ipynb:457-477]()

---

## Haystack Integration Pattern

The Haystack integration uses a dedicated `RagasEvaluator` component from the `ragas-haystack` package. It is added to a Haystack `Pipeline` object just like any other component, and receives its inputs from upstream components via Haystack's connection system.

**Haystack Pipeline with RagasEvaluator**

```mermaid
flowchart LR
    TE["text_embedder\n(OpenAITextEmbedder)"] --> RET["retriever\n(InMemoryEmbeddingRetriever)"]
    RET --> PB["prompt_builder\n(ChatPromptBuilder)"]
    PB --> LLM["llm\n(OpenAIChatGenerator)"]
    LLM --> AB["answer_builder\n(AnswerBuilder)"]
    RET -->|"documents"| RAGAS["ragas_evaluator\n(RagasEvaluator)"]
    LLM -->|"response"| RAGAS
```

The `RagasEvaluator` is instantiated with a list of Ragas metric instances and an `evaluator_llm`:

```python
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import AnswerRelevancy, ContextPrecision, Faithfulness

evaluator_llm = LangchainLLMWrapper(llm)
ragas_evaluator = RagasEvaluator(
    ragas_metrics=[AnswerRelevancy(), ContextPrecision(), Faithfulness()],
    evaluator_llm=evaluator_llm,
)
```

The result is accessed as `result["ragas_evaluator"]["result"]`, which returns a dict of `{metric_name: score}`.

Sources: [docs/howtos/integrations/haystack.ipynb:222-401]()

---

## Observability / Tracing Integrations

These integrations export scores and traces produced by Ragas to external monitoring platforms.

### LangSmith

LangSmith tracing is automatic when LangChain is used as the LLM backend inside Ragas. Setting the following environment variables is sufficient:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=<your-api-key>
LANGCHAIN_PROJECT=<your-project>
```

After that, calling `evaluate()` normally will log all evaluator LLM calls to LangSmith.

Sources: [docs/howtos/integrations/langsmith.ipynb:8-31]()

### Arize Phoenix

Arize Phoenix collects OpenTelemetry-compatible traces from LLM applications and accepts Ragas evaluation scores as span annotations. The integration pattern is:

1. Run Ragas `evaluate()` on a dataset derived from Phoenix-traced spans.
2. Align scores back to span IDs.
3. Upload via `px.Client().log_evaluations(SpanEvaluations(...))`.

**Arize Phoenix Integration Flow**

```mermaid
flowchart TD
    APP["LlamaIndex / LangChain App"] -->|"OpenInference traces"| PX["Arize Phoenix\n(px.launch_app())"]
    PX -->|"get_qa_with_reference(client)"| SPANS["spans_dataframe"]
    SPANS -->|"Dataset"| REVAL["ragas.evaluate()"]
    REVAL -->|"EvaluationResult.scores"| SCORES["eval_scores_df"]
    SCORES -->|"SpanEvaluations"| PX
```

Sources: [docs/howtos/integrations/arize.ipynb:481-530]()

### Athina AI

Athina wraps Ragas metrics through its own SDK (`athina` package). It loads data via `RagasLoader` and runs metrics through `EvalRunner.run_suite()`. Results appear in the Athina dashboard.

Sources: [docs/howtos/integrations/athina.ipynb:46-86]()

### Zeno

Zeno accepts Ragas evaluation results as a pandas DataFrame. The typical workflow calls `result.to_pandas()` after `evaluate()`, then uploads to a Zeno project via `ZenoClient` with metric columns named after each metric.

Sources: [docs/howtos/integrations/zeno.ipynb:62-75](), [docs/howtos/integrations/zeno.ipynb:86-199]()

### Tonic Validate

Tonic Validate accepts an `EvaluationResult` object (the return value of `evaluate()`) directly via the `tonic-ragas-logger` package:

```python
validate_api = RagasValidateApi("<Validate API Key>")
validate_api.upload_results("<Project ID>", scores)
```

Sources: [docs/howtos/integrations/tonic-validate.ipynb:8-43]()

---

## Integration Pattern Summary

The table below captures the three distinct integration patterns used across all supported external systems.

| Pattern | Description | Examples |
|---|---|---|
| **Adapter / Wrapper** | Ragas wraps its metrics in a class conforming to the external framework's API | `RagasEvaluatorChain` for LangChain, `RagasEvaluator` for Haystack |
| **Direct `evaluate()` Call** | The external framework produces output; Ragas evaluates it directly | LlamaIndex, R2R, Swarm, Griptape |
| **Score Export** | Ragas produces an `EvaluationResult`; scores are pushed to an external platform | LangSmith, Arize Phoenix, Athina, Zeno, Tonic Validate |

The LLM and embedding wrappers (`LangchainLLMWrapper`, `LlamaIndexLLMWrapper`) used by Ragas internally are covered in [page 6.1](#6.1) and [page 6.2](#6.2).

Sources: [docs/howtos/integrations/index.md:1-27](), [docs/howtos/integrations/langchain.ipynb:204-216](), [docs/howtos/integrations/haystack.ipynb:240-253](), [docs/howtos/integrations/arize.ipynb:481-530]()

---


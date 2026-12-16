<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_integrations.yml](.github/workflows/test_integrations.yml)
- [CITATION.cff](CITATION.cff)
- [deepeval/__init__.py](deepeval/__init__.py)
- [deepeval/_version.py](deepeval/_version.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/compare.py](deepeval/evaluate/compare.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/integrations/pydantic_ai/__init__.py](deepeval/integrations/pydantic_ai/__init__.py)
- [deepeval/integrations/pydantic_ai/instrumentator.py](deepeval/integrations/pydantic_ai/instrumentator.py)
- [deepeval/integrations/pydantic_ai/otel.py](deepeval/integrations/pydantic_ai/otel.py)
- [deepeval/metrics/answer_relevancy/answer_relevancy.py](deepeval/metrics/answer_relevancy/answer_relevancy.py)
- [deepeval/metrics/arena_g_eval/__init__.py](deepeval/metrics/arena_g_eval/__init__.py)
- [deepeval/metrics/arena_g_eval/arena_g_eval.py](deepeval/metrics/arena_g_eval/arena_g_eval.py)
- [deepeval/metrics/arena_g_eval/schema.py](deepeval/metrics/arena_g_eval/schema.py)
- [deepeval/metrics/arena_g_eval/template.py](deepeval/metrics/arena_g_eval/template.py)
- [deepeval/metrics/arena_g_eval/utils.py](deepeval/metrics/arena_g_eval/utils.py)
- [deepeval/metrics/bias/bias.py](deepeval/metrics/bias/bias.py)
- [deepeval/metrics/contextual_precision/contextual_precision.py](deepeval/metrics/contextual_precision/contextual_precision.py)
- [deepeval/metrics/contextual_recall/contextual_recall.py](deepeval/metrics/contextual_recall/contextual_recall.py)
- [deepeval/metrics/contextual_relevancy/contextual_relevancy.py](deepeval/metrics/contextual_relevancy/contextual_relevancy.py)
- [deepeval/metrics/faithfulness/faithfulness.py](deepeval/metrics/faithfulness/faithfulness.py)
- [deepeval/metrics/g_eval/g_eval.py](deepeval/metrics/g_eval/g_eval.py)
- [deepeval/metrics/hallucination/hallucination.py](deepeval/metrics/hallucination/hallucination.py)
- [deepeval/metrics/knowledge_retention/knowledge_retention.py](deepeval/metrics/knowledge_retention/knowledge_retention.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/summarization/summarization.py](deepeval/metrics/summarization/summarization.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/metrics/toxicity/toxicity.py](deepeval/metrics/toxicity/toxicity.py)
- [deepeval/plugins/plugin.py](deepeval/plugins/plugin.py)
- [deepeval/progress_context.py](deepeval/progress_context.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/synthesizer/chunking/context_generator.py](deepeval/synthesizer/chunking/context_generator.py)
- [deepeval/synthesizer/chunking/doc_chunker.py](deepeval/synthesizer/chunking/doc_chunker.py)
- [deepeval/synthesizer/synthesizer.py](deepeval/synthesizer/synthesizer.py)
- [deepeval/synthesizer/utils.py](deepeval/synthesizer/utils.py)
- [deepeval/telemetry.py](deepeval/telemetry.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/arena_test_case.py](deepeval/test_case/arena_test_case.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/tracing/__init__.py](deepeval/tracing/__init__.py)
- [deepeval/tracing/api.py](deepeval/tracing/api.py)
- [deepeval/tracing/context.py](deepeval/tracing/context.py)
- [deepeval/tracing/integrations.py](deepeval/tracing/integrations.py)
- [deepeval/tracing/otel/exporter.py](deepeval/tracing/otel/exporter.py)
- [deepeval/tracing/otel/utils.py](deepeval/tracing/otel/utils.py)
- [deepeval/tracing/tracing.py](deepeval/tracing/tracing.py)
- [deepeval/tracing/types.py](deepeval/tracing/types.py)
- [deepeval/tracing/utils.py](deepeval/tracing/utils.py)
- [deepeval/utils.py](deepeval/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/test_confident/test_compare.py](tests/test_confident/test_compare.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)
- [tests/test_core/test_synthesizer/test_doc_chunker.py](tests/test_core/test_synthesizer/test_doc_chunker.py)
- [tests/test_core/test_tracing/example_e2e_trace_evals.py](tests/test_core/test_tracing/example_e2e_trace_evals.py)
- [tests/test_integrations/test_exporter/readable_spans.py](tests/test_integrations/test_exporter/readable_spans.py)
- [tests/test_integrations/test_exporter/test_pydantic_ai.py](tests/test_integrations/test_exporter/test_pydantic_ai.py)
- [tests/test_integrations/test_langgraph/apps/main.py](tests/test_integrations/test_langgraph/apps/main.py)
- [tests/test_integrations/test_langgraph/test_create_task.py](tests/test_integrations/test_langgraph/test_create_task.py)

</details>



This glossary defines technical terms, domain-specific jargon, and core entities within the `deepeval` codebase. It serves as a reference for onboarding engineers to understand the relationships between high-level evaluation concepts and their concrete implementations.

## Core Evaluation Entities

The evaluation system is built on a hierarchy of data structures that represent different stages of the testing lifecycle, from raw data to executed test results.

### Test Case
A `test_case` is the atomic unit of evaluation in `deepeval`. It represents a single interaction or a full conversation with an LLM application.
- **LLMTestCase**: Represents a single-turn interaction. It requires an `input` and `actual_output` at minimum [deepeval/test_case/llm_test_case.py:169-215](). It can include optional fields like `retrieval_context` for RAG or `tools_called` for agents [deepeval/test_case/llm_test_case.py:174-187]().
- **ConversationalTestCase**: Represents a multi-turn interaction consisting of a list of `LLMTestCase` objects acting as turns [deepeval/test_case/conversational_test_case.py:14-25]().

### Golden
A `Golden` is a precursor to a `test_case`. It contains the data needed to generate a test case (like `input` and `expected_output`) but lacks the `actual_output` from the LLM being tested [deepeval/dataset/golden.py:1-30](). Goldens are typically stored in datasets and "hydrated" into test cases during an evaluation run via `EvaluationDataset` methods [deepeval/dataset/dataset.py:156-168]().

### Metric
A `Metric` is the "ruler" used to score a test case. All metrics inherit from `BaseMetric` and implement a `measure` (and `a_measure` for async) method that returns a score between 0 and 1 [deepeval/metrics/base_metric.py:1-20]().
- **G-Eval**: A flexible LLM-as-a-judge metric that uses a natural language criteria to evaluate outputs [deepeval/metrics/g_eval/g_eval.py:43-81]().
- **DAGMetric**: A deterministic graph-based LLM-as-a-judge metric builder.

### Natural Language to Code Entity Mapping
The following diagram bridges the gap between evaluation concepts and the specific Python classes used in the codebase.

**Evaluation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input"]
        LLMResponse["LLM Response"]
        IdealResponse["Reference Answer"]
        Criteria["Evaluation Criteria"]
    end

    subgraph "Code Entity Space (deepeval)"
        TC["LLMTestCase (llm_test_case.py)"]
        G["Golden (golden.py)"]
        M["BaseMetric (base_metric.py)"]
        GE["GEval (g_eval.py)"]
    end

    UserQuery -->|mapped to| TC
    LLMResponse -->|mapped to| TC
    IdealResponse -->|stored in| G
    G -->|converted to| TC
    Criteria -->|defined in| GE
    TC -->|evaluated by| M
```
Sources: [deepeval/test_case/llm_test_case.py:169-215](), [deepeval/dataset/golden.py:1-30](), [deepeval/metrics/g_eval/g_eval.py:43-81]()

---

## Tracing and Observability

`deepeval` includes a sophisticated tracing system to monitor internal LLM application steps (like retrieval or tool calls) for component-level evaluation.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Trace** | A collection of spans representing a single execution path of an LLM app. | [deepeval/tracing/types.py:58-61]() |
| **Span** | A single unit of work within a trace (e.g., an LLM call, a retrieval step). | [deepeval/tracing/types.py:51-57]() |
| **TraceManager** | Singleton responsible for managing active traces, spans, and flushing data to the API. | [deepeval/tracing/tracing.py:170-213]() |
| **@observe** | A decorator used to automatically wrap functions into spans for tracing. | [deepeval/tracing/tracing.py:420-460]() |

**Trace Execution Flow**
```mermaid
sequenceDiagram
    participant App as LLM Application
    participant TM as TraceManager (tracing.py)
    participant API as Confident AI (api.py)

    App->>TM: start_trace()
    Note over TM: Generates trace_uuid
    App->>TM: create_span(LlmSpan)
    TM-->>App: Span Context
    App->>TM: end_span()
    App->>TM: end_trace()
    TM->>TM: _trace_queue.put(trace)
    TM->>API: POST /v1/traces
```
Sources: [deepeval/tracing/tracing.py:170-213](), [deepeval/tracing/api.py:37-43](), [deepeval/confident/api.py:34-34]()

---

## Data Synthesis and Management

### Synthesizer
The `Synthesizer` class is used to programmatically generate `Golden` records from source documents using "evolution" techniques to increase complexity [deepeval/synthesizer/synthesizer.py:110-153]().

### Evolution
A technique used during synthesis to transform a simple prompt into a more complex one (e.g., Reasoning, Multi-context, or Constraints) to better test LLM edge cases [deepeval/synthesizer/synthesizer.py:68-76]().

### EvaluationDataset
A stateful container for `Golden` records. It handles persistence to local files (`.json`, `.csv`, `.jsonl`) and synchronization with the Confident AI platform [deepeval/dataset/dataset.py:69-108]().

---

## System Infrastructure

### Confident AI
The cloud platform (SaaS) that acts as the backend for `deepeval`. It stores test runs, datasets, and traces for visualization and monitoring [deepeval/confident/api.py:34-34]().

### DeepEvalBaseLLM
An abstract base class that allows users to plug in any LLM provider (OpenAI, Anthropic, custom local models) for use as a "judge" in metrics [deepeval/models/base_model.py:1-20]().

### MCP (Model Context Protocol)
Integration for standardized tool and resource calling. `deepeval` supports evaluating MCP tool calls via specialized parameters in `LLMTestCase` [deepeval/test_case/llm_test_case.py:23-29]().

### Prompt Object
A managed entity for prompt engineering that supports versioning, interpolation (F-strings), and synchronization with the cloud platform [deepeval/prompt/prompt.py:118-164]().

**Prompt Lifecycle and Code Integration**
```mermaid
graph LR
    subgraph "Local Development"
        P["Prompt Class (prompt.py)"]
        PC["Cache (.deepeval-prompt-cache.json)"]
    end

    subgraph "Confident AI Platform"
        API["Endpoints.PROMPTS_ENDPOINT"]
        PV["Prompt Versions"]
    end

    P -->|load/save| PC
    P -->|push()| API
    API -->|pull()| P
    P -->|interpolate()| FinalStr["Formatted String"]
```
Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/prompt/api.py:16-35](), [deepeval/confident/api.py:34-34]()
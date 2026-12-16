<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Evaluation Metrics and LLM Judges · fetched 2026-11-19 -->

# Evaluation Metrics and LLM Judges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-documentation/python-sdk-docs/source/simulation/SimulatedUser.rst](apps/opik-documentation/python-sdk-docs/source/simulation/SimulatedUser.rst)
- [apps/opik-documentation/python-sdk-docs/source/simulation/index.rst](apps/opik-documentation/python-sdk-docs/source/simulation/index.rst)
- [apps/opik-documentation/python-sdk-docs/source/simulation/run_simulation.rst](apps/opik-documentation/python-sdk-docs/source/simulation/run_simulation.rst)
- [sdks/python/examples/metrics.py](sdks/python/examples/metrics.py)
- [sdks/python/examples/trajectory_accuracy_evaluation.py](sdks/python/examples/trajectory_accuracy_evaluation.py)
- [sdks/python/examples/trajectory_accuracy_judge_example.py](sdks/python/examples/trajectory_accuracy_judge_example.py)
- [sdks/python/src/opik/__init__.py](sdks/python/src/opik/__init__.py)
- [sdks/python/src/opik/evaluation/__init__.py](sdks/python/src/opik/evaluation/__init__.py)
- [sdks/python/src/opik/evaluation/metrics/__init__.py](sdks/python/src/opik/evaluation/metrics/__init__.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/bertscore.py](sdks/python/src/opik/evaluation/metrics/heuristics/bertscore.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/bleu.py](sdks/python/src/opik/evaluation/metrics/heuristics/bleu.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/chrf.py](sdks/python/src/opik/evaluation/metrics/heuristics/chrf.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/contains.py](sdks/python/src/opik/evaluation/metrics/heuristics/contains.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/equals.py](sdks/python/src/opik/evaluation/metrics/heuristics/equals.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/is_json.py](sdks/python/src/opik/evaluation/metrics/heuristics/is_json.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/levenshtein_ratio.py](sdks/python/src/opik/evaluation/metrics/heuristics/levenshtein_ratio.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/readability.py](sdks/python/src/opik/evaluation/metrics/heuristics/readability.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/regex_match.py](sdks/python/src/opik/evaluation/metrics/heuristics/regex_match.py)
- [sdks/python/src/opik/evaluation/metrics/heuristics/spearman.py](sdks/python/src/opik/evaluation/metrics/heuristics/spearman.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/answer_relevance/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/answer_relevance/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/context_precision/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/context_precision/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/context_recall/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/context_recall/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/factuality/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/factuality/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/g_eval/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/g_eval/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/hallucination/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/hallucination/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/moderation/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/moderation/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/schema.py](sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/schema.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/template.py](sdks/python/src/opik/evaluation/metrics/llm_judges/structure_output_compliance/template.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/__init__.py](sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/__init__.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/template.py](sdks/python/src/opik/evaluation/metrics/llm_judges/syc_eval/template.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/__init__.py](sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/__init__.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/metric.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/parser.py](sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/parser.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/templates.py](sdks/python/src/opik/evaluation/metrics/llm_judges/trajectory_accuracy/templates.py)
- [sdks/python/src/opik/evaluation/metrics/llm_judges/usefulness/metric.py](sdks/python/src/opik/evaluation/metrics/llm_judges/usefulness/metric.py)
- [sdks/python/src/opik/evaluation/models/__init__.py](sdks/python/src/opik/evaluation/models/__init__.py)
- [sdks/python/src/opik/evaluation/models/anthropic/__init__.py](sdks/python/src/opik/evaluation/models/anthropic/__init__.py)
- [sdks/python/src/opik/evaluation/models/base_model.py](sdks/python/src/opik/evaluation/models/base_model.py)
- [sdks/python/src/opik/evaluation/models/langchain/langchain_chat_model.py](sdks/python/src/opik/evaluation/models/langchain/langchain_chat_model.py)
- [sdks/python/src/opik/evaluation/models/langchain/message_converters.py](sdks/python/src/opik/evaluation/models/langchain/message_converters.py)
- [sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py](sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py)
- [sdks/python/src/opik/evaluation/models/litellm/util.py](sdks/python/src/opik/evaluation/models/litellm/util.py)
- [sdks/python/src/opik/evaluation/models/models_factory.py](sdks/python/src/opik/evaluation/models/models_factory.py)
- [sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/__init__.py](sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/__init__.py)
- [sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/metric.py](sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/metric.py)
- [sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/parsers.py](sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/parsers.py)
- [sdks/python/src/opik/exceptions.py](sdks/python/src/opik/exceptions.py)
- [sdks/python/src/opik/simulation/simulated_user.py](sdks/python/src/opik/simulation/simulated_user.py)
- [sdks/python/src/opik/simulation/simulator.py](sdks/python/src/opik/simulation/simulator.py)
- [sdks/python/tests/library_integration/langchain/test_opik_langchain_chat_model.py](sdks/python/tests/library_integration/langchain/test_opik_langchain_chat_model.py)
- [sdks/python/tests/library_integration/litellm/test_litellm_chat_model.py](sdks/python/tests/library_integration/litellm/test_litellm_chat_model.py)
- [sdks/python/tests/library_integration/metrics_with_llm_judge/requirements.txt](sdks/python/tests/library_integration/metrics_with_llm_judge/requirements.txt)
- [sdks/python/tests/library_integration/metrics_with_llm_judge/test_evaluation_metrics.py](sdks/python/tests/library_integration/metrics_with_llm_judge/test_evaluation_metrics.py)
- [sdks/python/tests/library_integration/metrics_with_llm_judge/test_llm_judge.py](sdks/python/tests/library_integration/metrics_with_llm_judge/test_llm_judge.py)
- [sdks/python/tests/unit/evaluation/metrics/llm_judges/structure_output_compliance/test_metric.py](sdks/python/tests/unit/evaluation/metrics/llm_judges/structure_output_compliance/test_metric.py)
- [sdks/python/tests/unit/evaluation/metrics/llm_judges/structure_output_compliance/test_template.py](sdks/python/tests/unit/evaluation/metrics/llm_judges/structure_output_compliance/test_template.py)
- [sdks/python/tests/unit/evaluation/metrics/llm_judges/syc_eval/__init__.py](sdks/python/tests/unit/evaluation/metrics/llm_judges/syc_eval/__init__.py)
- [sdks/python/tests/unit/evaluation/metrics/llm_judges/trajectory_accuracy/test_metric.py](sdks/python/tests/unit/evaluation/metrics/llm_judges/trajectory_accuracy/test_metric.py)
- [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py](sdks/python/tests/unit/evaluation/metrics/test_heuristics.py)
- [sdks/python/tests/unit/evaluation/models/test_langchain_chat_model.py](sdks/python/tests/unit/evaluation/models/test_langchain_chat_model.py)
- [sdks/python/tests/unit/evaluation/models/test_litellm_chat_model.py](sdks/python/tests/unit/evaluation/models/test_litellm_chat_model.py)
- [sdks/python/tests/unit/evaluation/suite_evaluators/test_llm_judge.py](sdks/python/tests/unit/evaluation/suite_evaluators/test_llm_judge.py)
- [sdks/python/tests/unit/evaluation/suite_evaluators/test_llm_judge_parsers.py](sdks/python/tests/unit/evaluation/suite_evaluators/test_llm_judge_parsers.py)

</details>



This page covers the implementation, architecture, and data flow of evaluation metrics and LLM judges within the Opik Python SDK (`opik.evaluation`). It details heuristic metrics, LLM-as-a-judge metrics (such as G-Eval, hallucination detection, moderation, context precision, and context recall), the base model abstraction, and the LiteLLM chat model integration.

---

## 1. Heuristic Metrics Subsystem

All evaluation metrics inherit from `BaseMetric` (`sdks/python/src/opik/evaluation/metrics/base_metric.py`), which defines the standard interface for computing scores. Heuristic metrics perform deterministic string, semantic, or statistical comparisons between model outputs and reference/ground truth data without invoking an LLM.

Key heuristic classes exported by `opik.evaluation.metrics` include:
- `Contains`: Checks if a reference substring is present in the output [sdks/python/src/opik/evaluation/metrics/heuristics/contains.py](), supporting case-sensitivity configuration [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:51-57]().
- `Equals`: Performs exact string or normalized numeric equality checks [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:127-168]().
- `RegexMatch`: Validates outputs against regular expression patterns [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:170-175]().
- `LevenshteinRatio`: Computes string edit-distance similarity ratios [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:13]().
- Statistical and NLP metrics: `SentenceBLEU`, `CorpusBLEU`, `ROUGE`, `BERTScore`, `ChrF`, `GLEU`, `METEOR`, `IsJson`, `Readability`, `Tone`, `PromptInjection`, and distribution metrics (`JSDivergence`, `KLDivergence`) [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:19-32]().

Each metric returns a `ScoreResult` object containing a `name`, numeric `value`, optional `reason`, and `metadata` [sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:18,131-133]().

Title: Heuristic Metric Evaluation Flow
```mermaid
graph TD
    A["DatasetItem / Output"] --> B["BaseMetric.score()"]
    B --> C{"Metric Type"}
    C -->|"Contains / Equals / RegexMatch"| D["sdks/python/src/opik/evaluation/metrics/heuristics/"]
    C -->|"BLEU / ROUGE / BERTScore"| E["Statistical / NLP Evaluator"]
    D --> F["ScoreResult"]
    E --> F["ScoreResult"]
```
Sources: `sdks/python/tests/unit/evaluation/metrics/test_heuristics.py:11-33`, `sdks/python/src/opik/evaluation/metrics/__init__.py:30-52`

---

## 2. LLM-Judge Metrics Architecture

LLM-as-a-judge metrics use an underlying language model to evaluate text outputs against criteria, context, or reference answers. These metrics implement both synchronous (`score()`) and asynchronous (`ascore()`) execution patterns.

### Major LLM-Judge Classes
- `GEval`: Implements a generalized evaluation metric that prompts an LLM using custom task introductions and evaluation criteria, backed by a chain-of-thought cache (`GEval._CHAIN_OF_THOUGHT_CACHE`) [sdks/python/src/opik/evaluation/metrics/llm_judges/g_eval/metric.py:32-111]().
- `Hallucination`: Evaluates whether an LLM output contains factual contradictions against provided context, parsing structured output into `HallucinationResponseFormat` [sdks/python/src/opik/evaluation/metrics/llm_judges/hallucination/metric.py:10-142]().
- `Moderation`: Assesses input-output pairs for safety and moderation levels, returning scores between `0.0` and `1.0` via `ModerationResponseFormat` [sdks/python/src/opik/evaluation/metrics/llm_judges/moderation/metric.py:9-122]().
- `ContextPrecision` & `ContextRecall`: Evaluate RAG pipeline retrieval performance by measuring how well the output aligns with context and expected answers [sdks/python/src/opik/evaluation/metrics/llm_judges/context_precision/metric.py:10-159](), [sdks/python/src/opik/evaluation/metrics/llm_judges/context_recall/metric.py:10-157]().
- `LLMJudge`: Evaluates assertions against agent inputs and outputs within test suites using retry policies (`_RETRY_POLICY`) for transient parsing or empty response errors [sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/metric.py:27-100]().

Title: LLM Judge Execution Pipeline
```mermaid
graph TD
    A["Input / Output / Context"] --> B["BaseMetric.score() / ascore()"]
    B --> C["Template Builder (template.py)"]
    C --> D["LiteLLMChatModel.generate_chat_completion()"]
    D --> E["Parsed Response (Pydantic BaseModel)"]
    E --> F["ScoreResult"]
```
Sources: `sdks/python/src/opik/evaluation/metrics/llm_judges/hallucination/metric.py:80-142`, `sdks/python/src/opik/evaluation/metrics/llm_judges/g_eval/metric.py:32-111`, `sdks/python/src/opik/evaluation/suite_evaluators/llm_judge/metric.py:75-100`

---

## 3. Base Models and LiteLLM Chat Model

To support arbitrary LLM providers as judges, Opik defines an abstract base model class (`OpikBaseModel`) and a factory (`models_factory`) [sdks/python/src/opik/evaluation/models/base_model.py](), [sdks/python/tests/unit/evaluation/models/test_litellm_chat_model.py:73-77]().

### LiteLLMChatModel Implementation
`LiteLLMChatModel` wraps `litellm.completion` and `litellm.acompletion` to provide uniform access across OpenAI, Anthropic, Gemini, Vertex AI, OpenRouter, and local models [sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py:53-116]().

- **Timeouts and Retries**: Enforces strict timeout bounds (`DEFAULT_CONNECT_TIMEOUT_SECONDS = 10.0`, `DEFAULT_READ_TIMEOUT_SECONDS = 60.0`) to prevent hanging evaluations [sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py:25-36]().
- **Parameter Validation**: Validates model-supported parameters using `litellm.get_supported_openai_params()` and strips unsupported arguments (such as `response_format` or incompatible temperatures for reasoning models like `gpt-5`) [sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py:118-175]().
- **Monitoring Integration**: Automatically instruments calls with Opik tracing when enabled via configuration (`config.enable_litellm_models_monitoring`) [sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py:99-112]().

Title: Model Factory and LiteLLM Integration
```mermaid
graph TD
    A["models_factory.get()"] --> B{"Model Type Check"}
    B -->|String or None| C["LiteLLMChatModel"]
    B -->|OpikBaseModel Instance| D["Direct Model Reference"]
    C --> E["litellm.get_supported_openai_params()"]
    E --> F["litellm.completion() / litellm.acompletion()"]
    F --> G["Opik Monitoring & Tracing"]
```
Sources: `sdks/python/src/opik/evaluation/models/litellm/litellm_chat_model.py:53-116`, `sdks/python/tests/unit/evaluation/models/test_litellm_chat_model.py:73-118`

---


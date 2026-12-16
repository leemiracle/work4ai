<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 9 Advanced Features · fetched 2026-11-13 -->

# 9. Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/benchmarks/arc/arc.py](deepeval/benchmarks/arc/arc.py)
- [deepeval/benchmarks/bbq/bbq.py](deepeval/benchmarks/bbq/bbq.py)
- [deepeval/benchmarks/big_bench_hard/big_bench_hard.py](deepeval/benchmarks/big_bench_hard/big_bench_hard.py)
- [deepeval/benchmarks/bool_q/bool_q.py](deepeval/benchmarks/bool_q/bool_q.py)
- [deepeval/benchmarks/drop/drop.py](deepeval/benchmarks/drop/drop.py)
- [deepeval/benchmarks/equity_med_qa/equity_med_qa.py](deepeval/benchmarks/equity_med_qa/equity_med_qa.py)
- [deepeval/benchmarks/gsm8k/gsm8k.py](deepeval/benchmarks/gsm8k/gsm8k.py)
- [deepeval/benchmarks/hellaswag/hellaswag.py](deepeval/benchmarks/hellaswag/hellaswag.py)
- [deepeval/benchmarks/human_eval/human_eval.py](deepeval/benchmarks/human_eval/human_eval.py)
- [deepeval/benchmarks/lambada/lambada.py](deepeval/benchmarks/lambada/lambada.py)
- [deepeval/benchmarks/logi_qa/logi_qa.py](deepeval/benchmarks/logi_qa/logi_qa.py)
- [deepeval/benchmarks/math_qa/math_qa.py](deepeval/benchmarks/math_qa/math_qa.py)
- [deepeval/benchmarks/mmlu/mmlu.py](deepeval/benchmarks/mmlu/mmlu.py)
- [deepeval/benchmarks/squad/squad.py](deepeval/benchmarks/squad/squad.py)
- [deepeval/benchmarks/truthful_qa/truthful_qa.py](deepeval/benchmarks/truthful_qa/truthful_qa.py)
- [deepeval/benchmarks/winogrande/winogrande.py](deepeval/benchmarks/winogrande/winogrande.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/metrics/arena_g_eval/__init__.py](deepeval/metrics/arena_g_eval/__init__.py)
- [deepeval/metrics/arena_g_eval/arena_g_eval.py](deepeval/metrics/arena_g_eval/arena_g_eval.py)
- [deepeval/metrics/arena_g_eval/schema.py](deepeval/metrics/arena_g_eval/schema.py)
- [deepeval/metrics/arena_g_eval/template.py](deepeval/metrics/arena_g_eval/template.py)
- [deepeval/metrics/arena_g_eval/utils.py](deepeval/metrics/arena_g_eval/utils.py)
- [deepeval/optimizer/configs.py](deepeval/optimizer/configs.py)
- [deepeval/optimizer/policies.py](deepeval/optimizer/policies.py)
- [deepeval/optimizer/prompt_optimizer.py](deepeval/optimizer/prompt_optimizer.py)
- [deepeval/optimizer/scorer/base.py](deepeval/optimizer/scorer/base.py)
- [deepeval/optimizer/scorer/schema.py](deepeval/optimizer/scorer/schema.py)
- [deepeval/optimizer/scorer/scorer.py](deepeval/optimizer/scorer/scorer.py)
- [deepeval/optimizer/scorer/template.py](deepeval/optimizer/scorer/template.py)
- [deepeval/optimizer/types.py](deepeval/optimizer/types.py)
- [deepeval/optimizer/utils.py](deepeval/optimizer/utils.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [deepeval/test_case/arena_test_case.py](deepeval/test_case/arena_test_case.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



DeepEval provides a suite of advanced capabilities designed to move beyond simple evaluation into proactive model improvement, standardized performance tracking, and production-grade prompt management. These features include a comprehensive benchmarking suite for model comparison, algorithmic prompt optimization, a robust prompt management system, and an Arena for model-to-model comparison.

## Benchmarks
DeepEval includes a comprehensive benchmarking suite that implements standardized research-backed evaluations. These benchmarks allow you to compare your model's performance against industry standards using the `DeepEvalBaseBenchmark` class [deepeval/benchmarks/base_benchmark.py:5-8]().

### Supported Benchmarks
| Benchmark | Focus Area | Code Entity |
| :--- | :--- | :--- |
| **MMLU** | General Knowledge | `MMLU` [deepeval/benchmarks/mmlu/mmlu.py:17]() |
| **Big Bench Hard** | Complex Reasoning | `BigBenchHard` [deepeval/benchmarks/big_bench_hard/big_bench_hard.py:47]() |
| **HumanEval** | Code Generation | `HumanEval` [deepeval/benchmarks/human_eval/human_eval.py:86]() |
| **GSM8K** | Math Word Problems | `GSM8K` [deepeval/benchmarks/gsm8k/gsm8k.py:15]() |
| **HellaSwag** | Commonsense Reasoning | `HellaSwag` [deepeval/benchmarks/hellaswag/hellaswag.py:17]() |
| **TruthfulQA** | Hallucination/Truthfulness | `TruthfulQA` [deepeval/benchmarks/truthful_qa/truthful_qa.py:23]() |
| **DROP** | Reading Comprehension | `DROP` [deepeval/benchmarks/drop/drop.py:28]() |

### Benchmark Architecture
The following diagram illustrates how benchmark classes interact with the scoring system and LLM providers to produce a `DeepEvalBaseBenchmarkResult`.

**Benchmark Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Golden.input"]
        Expected["Golden.expected_output"]
    end

    subgraph "Code Entity Space"
        Benchmark["MMLU / GSM8K / HumanEval"]
        Model["DeepEvalBaseLLM"]
        Scorer["Scorer Class"]
        Result["DeepEvalBaseBenchmarkResult"]
    end

    Benchmark -- "calls" --> Model
    Model -- "returns" --> Prediction["prediction"]
    Benchmark -- "passes to" --> Scorer
    Scorer -- "compares Prediction vs Expected" --> Score["score"]
    Benchmark -- "aggregates scores into" --> Result
```
Sources: [deepeval/benchmarks/mmlu/mmlu.py:48-164](), [deepeval/benchmarks/gsm8k/gsm8k.py:45-92](), [deepeval/benchmarks/human_eval/human_eval.py:111-180]()

For details, see [Benchmarks](#9.1).

## Prompt Optimization
The `PromptOptimizer` automates the iterative process of prompt engineering. Instead of manual tweaking, it uses evaluation metrics to drive algorithmic improvements to prompt templates.

DeepEval supports multiple optimization algorithms:
*   **GEPA**: A genetic-Pareto search algorithm that maintains a frontier of high-performing prompts.
*   **MIPROv2**: A surrogate-based search algorithm that explores an unbounded pool of prompt variations.
*   **COPRO**: Collaborative Prompt Optimization for iterative refinement.
*   **SIMBA**: Similarity-based prompt optimization.

**Optimization Workflow**
```mermaid
graph LR
    subgraph "Optimization Loop"
        P["Prompt Class"]
        G["Golden Dataset"]
        MC["model_callback"]
        M["Metrics (e.g. AnswerRelevancyMetric)"]
    end

    subgraph "Code Components"
        PO["PromptOptimizer"]
        Alg["GEPA / MIPROv2 / COPRO / SIMBA"]
    end

    P --> PO
    G --> PO
    PO -- "uses" --> Alg
    Alg -- "iterates with" --> MC
    MC -- "evaluated by" --> M
    M -- "feedback to" --> Alg
    Alg -- "returns" --> OP["Optimized Prompt"]
```
Sources: [deepeval/optimizer/prompt_optimizer.py:1-20](), [deepeval/optimizer/types.py:4-10]()

For details, see [Prompt Optimization](#9.2).

## Prompt Management
DeepEval provides a `Prompt` class [deepeval/prompt/prompt.py:118]() to manage prompt templates, versioning, and deployment. This system allows for decoupling prompt logic from application code, supporting features like interpolation [deepeval/prompt/prompt.py:37](), background polling for updates [deepeval/prompt/prompt.py:67-87](), and cloud synchronization via the `Api` [deepeval/confident/api.py:168]().

### Prompt Entity Mapping
The following diagram maps high-level prompt management concepts to the internal code structures used for synchronization and version control.

**Prompt Management Internals**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Template["Prompt Template (f-string/Mustache)"]
        Variables["Interpolation Variables"]
    end

    subgraph "Code Entity Space"
        P["Prompt Class"]
        CP["CachedPrompt"]
        MS["ModelSettings"]
        OT["OutputType"]
        OS["OutputSchema"]
        API["Confident AI Api"]
    end

    P -- "stores locally in" --> CP
    P -- "configures LLM via" --> MS
    P -- "defines structure with" --> OT
    OT -- "uses" --> OS
    P -- "syncs via" --> API
    API -- "calls" --> EP["Endpoints.PROMPTS_ENDPOINT"]
```
Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/prompt/api.py:50-89](), [deepeval/prompt/api.py:96-100](), [deepeval/confident/api.py:135]()

For details, see [Prompt Management](#9.3).

## Arena Model Comparison
The Arena system allows for side-by-side comparison of different models or model versions. It uses `ArenaTestCase` to define comparison scenarios and `Contestant` objects to represent the models being compared. The system can utilize the `ArenaGEval` metric to act as a judge in head-to-head competitions.

For details, see [Arena Model Comparison](#9.4).

## Agent Skills for Coding Assistants
DeepEval offers specialized "skills" for coding assistants like Claude and Cursor. These skills (including `deepeval`, `deepeval-tracing`, and `deepeval-otel`) provide the assistant with the context and capabilities needed to write, run, and debug evaluations and traces directly within the development environment.

For details, see [Agent Skills for Coding Assistants](#9.5).

---


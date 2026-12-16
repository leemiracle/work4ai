<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 5 Model Evaluation · fetched 2026-11-19 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/llama-cpp/README.md](ai-framework/llama-cpp/README.md)
- [llm-eval/.DS_Store](llm-eval/.DS_Store)
- [llm-eval/EvalScope.md](llm-eval/EvalScope.md)
- [llm-eval/README.md](llm-eval/README.md)
- [llm-eval/eval-data/longtext_L115433-question.txt](llm-eval/eval-data/longtext_L115433-question.txt)
- [llm-eval/eval-data/longtext_L115433.txt](llm-eval/eval-data/longtext_L115433.txt)
- [llm-eval/eval-data/longtext_L32503_answer.txt](llm-eval/eval-data/longtext_L32503_answer.txt)
- [llm-eval/eval-data/longtext_L32503_question.txt](llm-eval/eval-data/longtext_L32503_question.txt)
- [llm-eval/eval-data/longtext_L64031.txt](llm-eval/eval-data/longtext_L64031.txt)
- [llm-eval/eval-data/longtext_L64031_question.txt](llm-eval/eval-data/longtext_L64031_question.txt)
- [llm-eval/evalscope_framework.png](llm-eval/evalscope_framework.png)
- [llm-eval/llm-precision/README.md](llm-eval/llm-precision/README.md)
- [llm-eval/opencompass.md](llm-eval/opencompass.md)
- [llm-inference/openai.md](llm-inference/openai.md)

</details>



## Purpose and Scope

This page documents the model evaluation frameworks and methods supported by the `llm-action` repository. Evaluation is a critical phase in the LLM lifecycle, ensuring that models meet both quality (accuracy, reasoning, safety) and efficiency (latency, throughput) requirements. The repository provides a unified approach to benchmarking using industry-standard suites and specialized performance testing tools.

For detailed technical guides, see the following child pages:
*   **[Accuracy Benchmarks](#5.1)**: Detailed coverage of evaluation suites like C-Eval, CMMLU, and OpenCompass.
*   **[Performance Benchmarking](#5.2)**: Technical details on stress testing and inference metrics using tools like GenAI-Perf and EvalScope.

## Evaluation Architecture

The evaluation ecosystem in `llm-action` bridges the gap between raw model weights and production-ready performance data. It integrates multiple backends to support diverse tasks ranging from code generation to long-context retrieval.

### Logic to Code Entity Mapping
The following diagram illustrates how high-level evaluation concepts map to specific frameworks and tools used in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Concepts)"
        Acc["Accuracy Evaluation"]
        Perf["Performance Stress Testing"]
        LongCtx["Long Context Evaluation"]
    end

    subgraph "Code Entity Space (Frameworks & Tools)"
        ES["EvalScope Framework"]
        OC["OpenCompass Backend"]
        GP["GenAI-Perf Tool"]
        LE["LVEval / LongBench"]
    end

    Acc --> ES
    Acc --> OC
    Perf --> ES
    Perf --> GP
    LongCtx --> LE

    ES -.-> |"implements"| NativeBackend["Native Backend"]
    ES -.-> |"wraps"| OC
    ES -.-> |"includes"| PerformanceEvaluator["Performance Evaluator"]
```
Sources: [llm-eval/EvalScope.md:21-48](), [llm-eval/opencompass.md:5-265]()

## Evaluation Frameworks

The repository primarily leverages two major frameworks to handle the complexity of modern LLM assessment.

### EvalScope
`EvalScope` serves as a versatile evaluation platform. It utilizes a modular architecture including a `Model Adapter` to handle various model formats and a `Data Adapter` for input processing [llm-eval/EvalScope.md:31-33](). It supports multiple backends:
*   **Native**: The default internal framework [llm-eval/EvalScope.md:36]().
*   **OpenCompass**: High-level encapsulation for simplified task submission [llm-eval/EvalScope.md:37]().
*   **VLMEvalKit**: Dedicated to multi-modal model evaluation [llm-eval/EvalScope.md:38]().
*   **RAGEval**: Specifically for Retrieval-Augmented Generation (RAG) and embedding models [llm-eval/EvalScope.md:39]().

### OpenCompass (司南)
`OpenCompass` is a comprehensive evaluation system (Compass 2.0) focusing on multi-dimensional benchmarks including language, knowledge, reasoning, and exams [llm-eval/opencompass.md:5-24](). It categorizes datasets into specific domains such as:
*   **Reasoning**: GSM8K, MATH, and BBH [llm-eval/opencompass.md:121-142]().
*   **Code**: HumanEval, MBPP, and APPs [llm-eval/opencompass.md:251-260]().
*   **Exams**: C-Eval, CMMLU, and MMLU [llm-eval/opencompass.md:146-156]().

For details, see [Accuracy Benchmarks](#5.1).

## Metrics and Benchmarks

Evaluation is performed across several key dimensions using specialized metrics and datasets.

### Core Metrics
*   **Perplexity (PPL)**: A standard metric for language model quality; lower PPL indicates better modeling of the test set [llm-eval/llm-precision/README.md:8-15]().
*   **Accuracy Metrics**: Includes Exact Match, F1 score, and Pass@1 (for code) [llm-eval/llm-precision/README.md:48-63]().
*   **ROUGE**: Commonly used for summarization tasks [llm-eval/llm-precision/README.md:31-34]().

### Accuracy Benchmarks vs. Performance Metrics
The following diagram bridges the relationship between evaluation data entities and the performance measurement tools.

```mermaid
flowchart LR
    subgraph "Data Entities"
        Dataset["Dataset (e.g., gsm8k, cmmlu)"]
        Prompt["Input Prompts"]
    end

    subgraph "Evaluation Processes"
        Precision["Precision/Accuracy Check"]
        Stress["Stress Testing"]
    end

    subgraph "Output Entities"
        PPL["Perplexity Score"]
        TPS["Tokens Per Second (TPS)"]
        TTFT["Time to First Token (TTFT)"]
    end

    Dataset --> Precision --> PPL
    Prompt --> Stress --> TPS
    Prompt --> Stress --> TTFT

    Precision -.-> |"managed by"| EvalScope["EvalScope"]
    Stress -.-> |"measured by"| GenAIPerf["GenAI-Perf"]
```
Sources: [llm-eval/llm-precision/README.md:8-166](), [llm-eval/EvalScope.md:9-11](), [llm-eval/EvalScope.md:52-57]()

## Performance and Stress Testing

Beyond accuracy, models must be evaluated for production readiness. This involves measuring:
*   **Throughput**: Request throughput and token throughput (TPS) [llm-eval/EvalScope.md:42]().
*   **Latency**: Specifically Time to First Token (TTFT) and Inter-token latency.
*   **Concurrency**: How performance degrades under heavy user load [llm-eval/EvalScope.md:11]().

For details, see [Performance Benchmarking](#5.2).

## Long-Context Evaluation
As models move towards 128k+ context windows, benchmarks like `LVEval` and `LongBench` are used to verify retrieval accuracy and coherence over long distances [llm-eval/opencompass.md:221-229](). The repository includes sample long-text data for testing these capabilities [llm-eval/eval-data/longtext_L64031.txt:1-20]().

Sources:
*   [llm-eval/README.md:6-17]()
*   [llm-eval/EvalScope.md:21-48]()
*   [llm-eval/opencompass.md:5-265]()
*   [llm-eval/llm-precision/README.md:8-166]()

---


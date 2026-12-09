<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 4 LLM Evaluation · fetched 2026-11-28 -->

# LLM Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/legacy/_registry.py](src/evidently/legacy/_registry.py)
- [src/evidently/legacy/features/llm_judge.py](src/evidently/legacy/features/llm_judge.py)
- [src/evidently/legacy/utils/llm/__init__.py](src/evidently/legacy/utils/llm/__init__.py)
- [src/evidently/legacy/utils/llm/base.py](src/evidently/legacy/utils/llm/base.py)
- [src/evidently/legacy/utils/llm/errors.py](src/evidently/legacy/utils/llm/errors.py)
- [src/evidently/legacy/utils/llm/prompts.py](src/evidently/legacy/utils/llm/prompts.py)
- [src/evidently/llm/models.py](src/evidently/llm/models.py)
- [src/evidently/llm/templates.py](src/evidently/llm/templates.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)

</details>



This document describes Evidently's capabilities for evaluating Large Language Model (LLM) outputs using specialized LLM-as-a-judge techniques and LLM-specific metrics. Evidently provides a comprehensive framework for assessing LLM-generated text across dimensions like content quality, safety, factual correctness, and context alignment.

## Overview of LLM Evaluation in Evidently

Evidently's LLM evaluation system enables automated assessment of LLM outputs through specialized evaluation techniques:

1.  **LLM-as-Judge**: Using `LLMEval` and `LLMJudge` classes to leverage external LLMs for evaluation [src/evidently/descriptors/llm_judges.py:119-146]().
2.  **Pre-built LLM Evaluators**: Specialized descriptors like `ToxicityLLMEval`, `BiasLLMEval`, and `FaithfulnessLLMEval` [src/evidently/descriptors/generated_descriptors.py:444-720]().
3.  **Context-aware Evaluation**: Classes like `ContextRelevance` and `ContextQualityLLMEval` for RAG and context-based tasks [src/evidently/descriptors/_context_relevance.py:1-116]().
4.  **Configurable Providers**: Support for OpenAI, Anthropic, and other LLM providers via `LLMWrapper` [src/evidently/descriptors/llm_judges.py:64-68]().

The system integrates with Evidently's `Dataset`, `Report`, and `Test Suite` frameworks through the descriptor pattern.

Sources: [src/evidently/descriptors/__init__.py:1-28](), [src/evidently/descriptors/llm_judges.py:33-62]()

## LLM Evaluation Architecture

The following diagrams illustrate how Evidently bridges high-level evaluation concepts with specific code entities.

**LLM Evaluation Processing Flow**

```mermaid
flowchart TD
    subgraph "Data Input Space"
        DataFrame["pd.DataFrame"]
        Dataset["evidently.core.datasets.Dataset"]
    end

    subgraph "Evaluation Logic (Code Entity Space)"
        Descriptor["evidently.core.datasets.Descriptor"]
        LLMEval["evidently.descriptors.llm_judges.LLMEval"]
        LLMJudge["evidently.legacy.features.llm_judge.LLMJudge"]
    end

    subgraph "Execution Space"
        LLMWrapper["evidently.legacy.utils.llm.wrapper.LLMWrapper"]
        PromptTemplate["evidently.llm.templates.BaseLLMPromptTemplate"]
        LLMRequest["evidently.legacy.utils.llm.wrapper.LLMRequest"]
    end

    DataFrame --> Dataset
    Dataset -- "add_descriptors()" --> Descriptor
    Descriptor <|-- LLMEval
    LLMEval -- "instantiates" --> LLMJudge
    LLMJudge -- "uses" --> PromptTemplate
    LLMJudge -- "calls run_batch_sync()" --> LLMWrapper
    LLMWrapper -- "sends" --> LLMRequest
```

**LLM Evaluation Category Mapping**

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        Task_Safety["Safety & Bias"]
        Task_Quality["Content Quality"]
        Task_RAG["RAG / Context"]
    end

    subgraph "Code Entity Space (Descriptors)"
        PIILLMEval["evidently.descriptors.PIILLMEval"]
        ToxicityLLMEval["evidently.descriptors.ToxicityLLMEval"]
        CorrectnessLLMEval["evidently.descriptors.CorrectnessLLMEval"]
        FaithfulnessLLMEval["evidently.descriptors.FaithfulnessLLMEval"]
        ContextRelevance["evidently.descriptors.ContextRelevance"]
    end

    Task_Safety --> PIILLMEval
    Task_Safety --> ToxicityLLMEval
    Task_Quality --> CorrectnessLLMEval
    Task_Quality --> FaithfulnessLLMEval
    Task_RAG --> ContextRelevance
```

Sources: [src/evidently/descriptors/llm_judges.py:119-146](), [src/evidently/legacy/features/llm_judge.py:24-60](), [src/evidently/descriptors/_context_relevance.py:192-195]()

## Core Components

### LLM Descriptors and Judges
The `GenericLLMDescriptor` [src/evidently/descriptors/llm_judges.py:33-43]() and `LLMEval` [src/evidently/descriptors/llm_judges.py:119-131]() classes are the primary entry points for LLM-based evaluations. They manage the mapping of dataset columns to prompt variables via `input_columns` [src/evidently/descriptors/llm_judges.py:52-53]().

The underlying execution logic is often handled by `LLMJudge` [src/evidently/legacy/features/llm_judge.py:24-38](), which uses an `LLMWrapper` to communicate with providers like OpenAI or Anthropic [src/evidently/legacy/features/llm_judge.py:41-44]().

### Prompt Templates
Evidently uses structured templates to define the evaluation task.
*   **BinaryClassificationPromptTemplate**: For yes/no or target/non-target labels [src/evidently/descriptors/_context_relevance.py:79-101]().
*   **MulticlassClassificationPromptTemplate**: For categorizing outputs into multiple buckets [src/evidently/legacy/features/llm_judge.py:18-18]().

For details on configuring prompts, see [LLM Judges and Prompt Templates](#4.2).

## Pre-built LLM Evaluators

Evidently includes a library of pre-configured LLM descriptors for common tasks:

| Category | Class | Purpose |
| :--- | :--- | :--- |
| **Safety** | `PIILLMEval` | Detects PII in text [src/evidently/descriptors/generated_descriptors.py:611-628]() |
| **Safety** | `ToxicityLLMEval` | Detects harmful/toxic content [src/evidently/descriptors/generated_descriptors.py:703-720]() |
| **Quality** | `CorrectnessLLMEval` | Compares response against a reference [src/evidently/descriptors/generated_descriptors.py:511-529]() |
| **Quality** | `FaithfulnessLLMEval` | Checks if response is grounded in context [src/evidently/descriptors/generated_descriptors.py:578-596]() |
| **RAG** | `ContextRelevance` | Scores context vs question relevance [src/evidently/descriptors/_context_relevance.py:1-27]() |

For a full list and parameter details, see [Descriptors and Text Analysis](#4.1).

## Guardrails

Guardrails provide runtime validation for LLM outputs. They can be applied to functions using the `@guard` decorator [src/evidently/guardrails/decorators.py:27-27](). If a guard (e.g., `PIICheck`, `ToxicityGuard`) fails, a `GuardException` is raised [src/evidently/guardrails/core.py:26-26]().

**Available Guards:**
*   `PIICheck`: Blocks PII [src/evidently/guardrails/__init__.py:29-29]().
*   `IncludesWords`: Blocks or allows specific word presence [src/evidently/guardrails/__init__.py:28-28]().
*   `PythonFunction`: Allows custom validation logic [src/evidently/guardrails/__init__.py:30-30]().

For details on runtime validation, see [Guardrails](#4.3).

## Prompt Optimization and Data Generation

Evidently provides tools to improve LLM systems beyond just evaluation:
*   **Prompt Optimization**: Systematically testing and improving prompt templates based on scores.
*   **Synthetic Data Generation**: Using `FewShotDatasetGenerator` or `RAGDatasetGenerator` to create evaluation datasets.
*   **Prompt Registry**: Managing and versioning prompt templates for deployment.

For details on these advanced features, see [Prompt Optimization and Data Generation](#4.4).

Sources: [src/evidently/descriptors/llm_judges.py:119-171](), [src/evidently/guardrails/__init__.py:1-33](), [src/evidently/descriptors/generated_descriptors.py:444-720]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 10 Evaluation and Testing · fetched 2026-11-19 -->

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/references/testing.md](.agents/skills/adk-agent-builder/references/testing.md)
- [.agents/skills/adk-style/references/testing.md](.agents/skills/adk-style/references/testing.md)

</details>



This page provides a high-level overview of the evaluation and testing framework in the ADK Python repository (`https://github.com/google/adk-python`). The evaluation system measures agent quality through a two-phase architecture: local inference generation via `EvaluationGenerator` [src/google/adk/evaluation/evaluation_generator.py:36-60]() and automated metric evaluation via `LocalEvalService` [src/google/adk/evaluation/local_eval_service.py:158-174]() and `BaseEvalService` [src/google/adk/evaluation/base_eval_service.py:209-233]().

As a parent page, this document outlines the major subsystems and links to detailed child pages for implementation specifics.

---

## Overview

The ADK evaluation framework coordinates test execution, data management, metric scoring, conformance checking, and agent prompt optimization.

### Evaluation Architecture (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph NL["Natural Language Space"]
        A["Agent Quality Evaluation"]
        B["Test Dataset Execution"]
        C["Scored Verdicts"]
    end

    subgraph CE["Code Entity Space"]
        D["LocalEvalService [src/google/adk/evaluation/local_eval_service.py:158-174]"]
        E["EvaluationGenerator [src/google/adk/evaluation/evaluation_generator.py:36-60]"]
        F["BaseEvalService [src/google/adk/evaluation/base_eval_service.py:209-234]"]
    end

    A --> D
    B --> E
    E --> F
```
**Sources:** [src/google/adk/evaluation/local_eval_service.py:158-174](), [src/google/adk/evaluation/evaluation_generator.py:36-60](), [src/google/adk/evaluation/base_eval_service.py:209-233]()

---

## 10.1. Evaluation Framework

The evaluation framework orchestrates the end-to-end testing workflow via `LocalEvalService`, `EvaluationGenerator`, and the `adk eval` command-line interface [src/google/adk/evaluation/local_eval_service.py:158-174](), [src/google/adk/evaluation/evaluation_generator.py:36-60](). The `EvaluationGenerator` is responsible for running the agent against `EvalCase` instances and collecting invocation events [src/google/adk/evaluation/eval_case.py:190-194](). It handles asynchronous inference collection, parallelism control via semaphores, and structured reporting [src/google/adk/evaluation/local_eval_service.py:76-86]().

For details on the execution lifecycle and CLI commands, see [Evaluation Framework](#10.1).

**Sources:** [src/google/adk/evaluation/local_eval_service.py:76-174](), [src/google/adk/evaluation/evaluation_generator.py:36-60](), [src/google/adk/evaluation/eval_case.py:190-194]()

---

## 10.2. Evaluation Sets and Cases

Test cases are structured using `EvalSet` and `EvalCase` models, which capture conversation scenarios, user inputs, session initialization states, and expected intermediate tool trajectories [src/google/adk/evaluation/eval_case.py:161-194](). Local and Google Cloud Storage (GCS) managers handle persistence and retrieval of test suites. Eval configuration is defined by `EvaluateConfig` and `InferenceConfig` which specify metrics and execution parameters [src/google/adk/evaluation/base_eval_service.py:34-109]().

For details on dataset schemas and storage managers, see [Evaluation Sets and Cases](#10.2).

**Sources:** [src/google/adk/evaluation/eval_case.py:161-194](), [src/google/adk/evaluation/base_eval_service.py:34-109]()

---

## 10.3. Evaluation Metrics and User Personas

ADK provides a registry of metric evaluators supporting deterministic checks, response comparisons, hallucination detection, safety classifiers, and LLM-as-a-judge scoring [src/google/adk/evaluation/local_eval_service.py:58-60](). The `EvaluateConfig` class defines the structure for evaluation metrics, including parallel execution limits and selected criteria [src/google/adk/evaluation/base_eval_service.py:34-57](). Additionally, user simulators enable multi-turn conversation testing using configurable personas [src/google/adk/evaluation/evaluation_generator.py:72-75]().

### Metric Evaluation Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph NL2["Natural Language Space"]
        G["Agent Response Output"]
        H["Metric Evaluation Criteria"]
    end

    subgraph CE2["Code Entity Space"]
        I["LocalEvalService [src/google/adk/evaluation/local_eval_service.py:158-174]"]
        J["MetricEvaluatorRegistry [src/google/adk/evaluation/local_eval_service.py:58-60]"]
        K["EvaluateRequest [src/google/adk/evaluation/base_eval_service.py:194-208]"]
    end

    G --> I
    H --> J
    I --> K
```
**Sources:** [src/google/adk/evaluation/local_eval_service.py:58-174](), [src/google/adk/evaluation/base_eval_service.py:194-208]()

For details on metrics, rubrics, and user simulators, see [Evaluation Metrics and User Personas](#10.3).

**Sources:** [src/google/adk/evaluation/local_eval_service.py:58-174](), [src/google/adk/evaluation/base_eval_service.py:194-208]()

---

## 10.4. Conformance Testing

Conformance testing utilizes `adk conformance` to record agent interactions into YAML files and replay them in subsequent test runs. This ensures regression testing stability across code changes through replay validation and automated markdown report generation.

For details on recording plugins and replay modes, see [Conformance Testing](#10.4).

**Sources:** [src/google/adk/evaluation/local_eval_service.py:158-174]()

---

## 10.5. Optimization

Automated prompt and agent optimization is driven by the `adk optimize` CLI and optimization components [src/google/adk/evaluation/evaluation_generator.py:36-60](). It uses customizable samplers and optimizers to iteratively improve agent trajectories.

For details on optimization workflows and samplers, see [Optimization](#10.5).

**Sources:** [src/google/adk/evaluation/evaluation_generator.py:36-60]()

---

## Key Classes and Interfaces

| Class | File | Purpose |
| :--- | :--- | :--- |
| `LocalEvalService` | `local_eval_service.py` | Orchestrates local inference execution and metric evaluation [src/google/adk/evaluation/local_eval_service.py:158]() |
| `EvaluationGenerator` | `evaluation_generator.py` | Runs agents against evaluation cases and collects invocation telemetry [src/google/adk/evaluation/evaluation_generator.py:36]() |
| `BaseEvalService` | `base_eval_service.py` | Abstract base class defining inference and evaluation service contracts [src/google/adk/evaluation/base_eval_service.py:209]() |
| `EvalCase` | `eval_case.py` | Pydantic model representing individual evaluation test cases [src/google/adk/evaluation/eval_case.py:190]() |
| `EvaluateConfig` | `base_eval_service.py` | Defines evaluation metrics and parallelism configurations [src/google/adk/evaluation/base_eval_service.py:34]() |
| `MetricEvaluatorRegistry` | `metric_evaluator_registry.py` | Manages the registration and retrieval of metric evaluators [src/google/adk/evaluation/local_eval_service.py:58]() |

**Sources:** [src/google/adk/evaluation/local_eval_service.py:58-158](), [src/google/adk/evaluation/evaluation_generator.py:36](), [src/google/adk/evaluation/base_eval_service.py:34-209](), [src/google/adk/evaluation/eval_case.py:190]()

---


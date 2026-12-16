<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 9 Evaluation Framework · fetched 2026-11-25 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals/evaluators/standard-quality-metrics.md](docs/evals/evaluators/standard-quality-metrics.md)
- [pydantic_ai_slim/pydantic_ai/agent/spec.py](pydantic_ai_slim/pydantic_ai/agent/spec.py)
- [pydantic_evals/pydantic_evals/dataset.py](pydantic_evals/pydantic_evals/dataset.py)
- [pydantic_evals/pydantic_evals/evaluators/__init__.py](pydantic_evals/pydantic_evals/evaluators/__init__.py)
- [pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py](pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py)
- [pydantic_evals/pydantic_evals/evaluators/common.py](pydantic_evals/pydantic_evals/evaluators/common.py)
- [pydantic_evals/pydantic_evals/evaluators/evaluator.py](pydantic_evals/pydantic_evals/evaluators/evaluator.py)
- [pydantic_evals/pydantic_evals/evaluators/llm_as_a_judge.py](pydantic_evals/pydantic_evals/evaluators/llm_as_a_judge.py)
- [pydantic_evals/pydantic_evals/reporting/__init__.py](pydantic_evals/pydantic_evals/reporting/__init__.py)
- [pydantic_evals/pydantic_evals/reporting/render_numbers.py](pydantic_evals/pydantic_evals/reporting/render_numbers.py)
- [tests/evals/test_dataset.py](tests/evals/test_dataset.py)
- [tests/evals/test_evaluator_base.py](tests/evals/test_evaluator_base.py)
- [tests/evals/test_evaluator_common.py](tests/evals/test_evaluator_common.py)
- [tests/evals/test_evaluators.py](tests/evals/test_evaluators.py)
- [tests/evals/test_llm_as_a_judge.py](tests/evals/test_llm_as_a_judge.py)
- [tests/evals/test_render_numbers.py](tests/evals/test_render_numbers.py)
- [tests/evals/test_reporting.py](tests/evals/test_reporting.py)
- [tests/evals/test_reports.py](tests/evals/test_reports.py)
- [tests/evals/utils.py](tests/evals/utils.py)

</details>



## Purpose and scope

`pydantic-evals` provides a systematic way to test task and agent performance: organize test scenarios into datasets, run a task against them, apply evaluators, and collect results in reports. This page introduces how those core abstractions fit together; for implementation details, see [Datasets and Test Cases](#9.1), [Evaluators](#9.2), and [Reports and Analysis](#9.3) [pydantic_evals/pydantic_evals/dataset.py:1-8]().

Sources: [pydantic_evals/pydantic_evals/dataset.py:1-8]()

## Core architecture

The evaluation workflow connects three primary components. A `Dataset` instance groups `Case` objects and can define global evaluators shared across all test scenarios. Each `Case` defines inputs along with optional expected output, metadata, and case-specific evaluators. Evaluators inspect task results via `EvaluatorContext` and return values that are categorized into assertions, scores, or labels. [pydantic_evals/pydantic_evals/dataset.py:85-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()

### Natural-language concepts and code entities

This diagram bridges natural language evaluation concepts to the concrete classes and symbols defined in the codebase.

**Diagram: Evaluation concepts to code entities**

```mermaid
flowchart LR
    Scenario["TestScenario"] --> Case["Case"]
    Collection["DatasetCollection"] --> Dataset["Dataset"]
    Assessment["EvaluationCriterion"] --> Evaluator["Evaluator"]
    Results["RecordedResult"] --> EvaluationResult["EvaluationResult"]
    Summary["ReportSummary"] --> EvaluationReport["EvaluationReport"]
```

Sources: [pydantic_evals/pydantic_evals/dataset.py:106-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:36-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:61-83]()[pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()

### From a task run to an evaluation report

During evaluation, a `Dataset` runs a task function for each `Case`, capturing execution metrics and span trees into an `EvaluatorContext` which is processed by `run_evaluator`. The resulting data feeds into `ReportCase` and aggregates into an `EvaluationReport`. [pydantic_evals/pydantic_evals/dataset.py:37-52]()

**Diagram: Evaluation workflow in code entities**

```mermaid
flowchart LR
    Dataset["Dataset"] --> Case["Case"]
    Case --> Task["TaskFunction"]
    Task --> Context["EvaluatorContext"]
    Context --> Run["run_evaluator"]
    Run --> Result["EvaluationResult"]
    Result --> ReportCase["ReportCase"]
    ReportCase --> Report["EvaluationReport"]
```

Sources: [pydantic_evals/pydantic_evals/dataset.py:37-52]()[pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py:52-68]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

## Datasets and test cases

The `Case` class captures an individual test scenario, including required `inputs` and optional `expected_output`, `metadata`, and case-specific `evaluators`. A `Dataset` aggregates multiple `Case` instances and supports serialization to and from YAML or JSON formats. [pydantic_evals/pydantic_evals/dataset.py:1-7]()[pydantic_evals/pydantic_evals/dataset.py:85-142]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()

For dataset authoring, schema validation, management, and LLM-based test generation, see [Datasets and Test Cases](#9.1).

Sources: [pydantic_evals/pydantic_evals/dataset.py:1-7]()[pydantic_evals/pydantic_evals/dataset.py:85-142]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()

## Evaluators

The `Evaluator` base class defines the interface for assessing task execution outputs using an `EvaluatorContext`. Subclasses implement `evaluate` to return scalar assertions (`bool`), scores (`int` or `float`), labels (`str`), or structured mappings. Built-in evaluators include exact matches (`Equals`, `EqualsExpected`), substring/containment checks (`Contains`), type validation (`IsInstance`), duration limits (`MaxDuration`), and LLM-based judges (`LLMJudge`, `GEval`). [pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/evaluators/__init__.py:1-39]()

For evaluator interfaces, built-in libraries, LLM judge configurations, span-based checks, and report evaluators, see [Evaluators](#9.2).

Sources: [pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/evaluators/__init__.py:1-39]()

## Reports and analysis

The reporting layer captures successful evaluations via `ReportCase` and exceptions via `ReportCaseFailure`. An `EvaluationReport` organizes these records alongside task outputs, evaluation results, metrics, attributes, durations, and OpenTelemetry trace identifiers. The reporting package also supplies analytical primitives such as `ConfusionMatrix`, `LinePlot`, and `PrecisionRecall`. [pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()[pydantic_evals/pydantic_evals/reporting/__init__.py:20-29]()

For report rendering, metric aggregation, multi-run comparisons, OTel span trees, and online evaluation sinks, see [Reports and Analysis](#9.3).

Sources: [pydantic_evals/pydantic_evals/reporting/__init__.py:20-29]()[pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

## Summary

The evaluation framework decouples test configuration (`Dataset` and `Case`), evaluation logic (`Evaluator`), and output inspection (`EvaluationReport`). This modular design enables systematic validation of GenAI agents across diverse workloads while retaining detailed case-level diagnostics. [pydantic_evals/pydantic_evals/dataset.py:85-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

Sources: [pydantic_evals/pydantic_evals/dataset.py:85-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

---


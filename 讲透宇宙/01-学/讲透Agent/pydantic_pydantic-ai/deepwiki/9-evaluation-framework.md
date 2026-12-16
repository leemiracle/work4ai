<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 9 Evaluation Framework · fetched 2026-11-13 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals/evaluators/built-in.md](docs/evals/evaluators/built-in.md)
- [docs/evals/evaluators/standard-quality-metrics.md](docs/evals/evaluators/standard-quality-metrics.md)
- [examples/pydantic_ai_examples/evals/example_01_generate_dataset.py](examples/pydantic_ai_examples/evals/example_01_generate_dataset.py)
- [pydantic_evals/pydantic_evals/dataset.py](pydantic_evals/pydantic_evals/dataset.py)
- [pydantic_evals/pydantic_evals/evaluators/__init__.py](pydantic_evals/pydantic_evals/evaluators/__init__.py)
- [pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py](pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py)
- [pydantic_evals/pydantic_evals/evaluators/common.py](pydantic_evals/pydantic_evals/evaluators/common.py)
- [pydantic_evals/pydantic_evals/evaluators/evaluator.py](pydantic_evals/pydantic_evals/evaluators/evaluator.py)
- [pydantic_evals/pydantic_evals/evaluators/llm_as_a_judge.py](pydantic_evals/pydantic_evals/evaluators/llm_as_a_judge.py)
- [pydantic_evals/pydantic_evals/generation.py](pydantic_evals/pydantic_evals/generation.py)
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

`pydantic-evals` provides a systematic way to test task or agent performance: organize test scenarios into datasets, run a task against them, apply evaluators, and collect results in reports. This page introduces how those pieces fit together; for implementation details, see [Datasets and Test Cases](#9.1), [Evaluators](#9.2), and [Reports and Analysis](#9.3). [pydantic_evals/pydantic_evals/dataset.py:1-7]()

Sources: [pydantic_evals/pydantic_evals/dataset.py:1-7]()

## Core architecture

The evaluation workflow connects three main concepts. A `Dataset` groups `Case` objects and can define evaluators shared across cases. Each case describes inputs and may include expected output, metadata, and its own evaluators. Evaluators assess task results and return values that can be recorded as assertions, scores, or labels. [pydantic_evals/pydantic_evals/dataset.py:85-103]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()

### Natural-language concepts and code entities

This diagram maps the framework’s evaluation concepts to the symbols that represent them in the codebase.

**Diagram: Evaluation concepts to code entities**

```mermaid
flowchart LR
    Scenario["Test scenario"] --> Case["Case"]
    Collection["Dataset of scenarios"] --> Dataset["Dataset"]
    Assessment["Evaluation criteria"] --> Evaluator["Evaluator"]
    Results["Recorded evaluation result"] --> EvaluationResult["EvaluationResult"]
    Summary["Results for analysis"] --> EvaluationReport["EvaluationReport"]
```

Sources: [pydantic_evals/pydantic_evals/dataset.py:106-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:36-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:61-83]()[pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()

### From a task run to an evaluation report

At a high level, a dataset is evaluated against a task function. Evaluators receive context about a case and its result; the resulting values and any failures can then be analyzed through the report layer. The dataset module imports the report and evaluator components used by this workflow. [pydantic_evals/pydantic_evals/dataset.py:37-52]()

**Diagram: Evaluation workflow in code entities**

```mermaid
flowchart LR
    Dataset["Dataset"] --> Case["Case"]
    Case --> Task["Task function"]
    Task --> Context["EvaluatorContext"]
    Context --> Run["run_evaluator"]
    Run --> Result["EvaluationResult"]
    Result --> ReportCase["ReportCase"]
    ReportCase --> Report["EvaluationReport"]
```

Sources: [pydantic_evals/pydantic_evals/dataset.py:37-52]()[pydantic_evals/pydantic_evals/evaluators/_run_evaluator.py:52-68]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

## Datasets and test cases

`Case` captures an individual scenario, including required inputs and optional expected output, metadata, and case-specific evaluators. Dataset-level configuration provides a way to apply evaluation criteria across the collection. Datasets can be loaded from and saved to YAML or JSON, and evaluated against a task function. [pydantic_evals/pydantic_evals/dataset.py:1-7]()[pydantic_evals/pydantic_evals/dataset.py:85-103]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()

For dataset authoring, serialization, management, and LLM-based generation, see [Datasets and Test Cases](#9.1).

Sources: [pydantic_evals/pydantic_evals/dataset.py:1-7]()[pydantic_evals/pydantic_evals/dataset.py:85-103]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()

## Evaluators

An `Evaluator` assesses a task using an `EvaluatorContext`. Results may be simple scalar values, values with an explanatory reason, or mappings of named results. Built-in options include direct comparisons, duration and span checks, agentic checks, and LLM-based evaluation. [pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/evaluators/__init__.py:1-39]()

For evaluator interfaces, built-ins, LLM judges, span-based evaluation, and report evaluators, see [Evaluators](#9.2).

Sources: [pydantic_evals/pydantic_evals/evaluators/evaluator.py:29-52]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/evaluators/__init__.py:1-39]()

## Reports and analysis

The reporting layer represents successful case results with `ReportCase`, and task-execution failures with `ReportCaseFailure`. A report case can include task output, evaluation results, metrics, attributes, durations, and trace identifiers. The report package also exposes analysis types such as `ConfusionMatrix`, `LinePlot`, and `PrecisionRecall`. [pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()[pydantic_evals/pydantic_evals/reporting/__init__.py:20-29]()

For report rendering, metric aggregation, multi-run comparisons, OpenTelemetry span trees, and online evaluation, see [Reports and Analysis](#9.3).

Sources: [pydantic_evals/pydantic_evals/reporting/__init__.py:20-29]()[pydantic_evals/pydantic_evals/reporting/__init__.py:38-58]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

## Summary

The framework separates evaluation into reusable datasets and cases, evaluator logic, and reports for inspecting results. This structure supports applying consistent criteria across test scenarios while retaining case-level details for analysis. [pydantic_evals/pydantic_evals/dataset.py:85-103]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

Sources: [pydantic_evals/pydantic_evals/dataset.py:85-103]()[pydantic_evals/pydantic_evals/dataset.py:106-142]()[pydantic_evals/pydantic_evals/evaluators/evaluator.py:134-153]()[pydantic_evals/pydantic_evals/reporting/__init__.py:103-137]()

---


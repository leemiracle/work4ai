<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 8 Development and Contribution · fetched 2026-11-18 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODEOWNERS](CODEOWNERS)
- [README.md](README.md)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/utils.py](tests/utils.py)

</details>



This page outlines the development and contribution resources for `lm-evaluation-harness`. For deeper technical details, refer to the child pages:
- [Testing Infrastructure](#8.1) — pytest setup, CI/CD workflows, test organization, `DummyLM` mock model
- [Utility Scripts](#8.2) — `write_out.py`, `model_comparator.py`, `cost_estimate.py`, `make_table.py`, `requests_caching.py`, decontamination tooling
- [Contributing Guidelines](#8.3) — Contributing tasks, models, filters, metrics, docs; `new_yaml_task` template

---

## Testing Infrastructure

The testing suite utilizes `pytest` [.github/workflows/unit_tests.yml:82-85]() and GitHub Actions [.github/workflows/unit_tests.yml:4-13]() for continuous integration. Developers can set up their environment using development extras specified in `pyproject.toml` [pyproject.toml:108-114]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PR["PullRequestOrPush"]
        LintJob["LinterJob"]
        CPUTestJob["CPUTestsJob"]
        TaskCheck["TaskModifiedScan"]
    end
    subgraph "CodeEntitySpace"
        PR --> LintJob
        PR --> CPUTestJob
        PR --> TaskCheck
        LintJob --> Ruff["ruff"]
        LintJob --> Codespell["codespell"]
        CPUTestJob --> PytestExec["pytest"]
        TaskCheck --> TaskTestMod["tests/test_tasks.py:TestNewTasksElseDefault"]
    end
```
**Diagram: CI Pipeline and Code Entities**

Sources: [.github/workflows/unit_tests.yml:4-95](), [.github/workflows/new_tasks.yml:1-76]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskValidation["TaskValidation"]
        EvalIntegration["EvaluationIntegration"]
        ModelTesting["HuggingFaceModelTesting"]
    end
    subgraph "CodeEntitySpace"
        TaskValidation --> ConfigTask["tests/test_tasks.py:BaseTasks"]
        EvalIntegration --> EvalScript["tests/test_evaluator.py:test_evaluator"]
        ModelTesting --> HFLMClass["tests/models/test_huggingface.py:Test_HFLM"]
    end
```
**Diagram: Test Suite Structure and Entities**

Sources: [tests/test_tasks.py:53-164](), [tests/test_evaluator.py:39-68](), [tests/models/test_huggingface.py:29-166]()

For details, see [Testing Infrastructure](#8.1).

---

## Utility Scripts

The codebase provides several helper utilities for evaluation diagnostics, mock modeling, and result formatting.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MockModel["MockModelBackend"]
        PromptInspection["PromptInspection"]
        ResultFormatting["ResultFormatting"]
    end
    subgraph "CodeEntitySpace"
        MockModel --> Dummy["lm_eval/models/dummy.py:DummyLM"]
        PromptInspection --> WriteOut["lm_eval/utils.py:write_out"]
        ResultFormatting --> MakeTable["lm_eval/utils.py:make_table"]
    end
```
**Diagram: Utility Scripts and Code Entities**

Sources: [lm_eval/models/dummy.py:10-67](), [tests/test_evaluator.py:11-11]()

For details, see [Utility Scripts](#8.2).

---

## Contributing Guidelines

Contributions such as tasks, model backends, metrics, or filters follow structured contribution processes. New models must be registered in `MODEL_MAPPING` [lm_eval/models/__init__.py:25-63]() and discovered through the plugin or registry architecture [lm_eval/models/__init__.py:66-78]().

For details, see [Contributing Guidelines](#8.3).

Sources: [README.md:1-115](), [pyproject.toml:52-101](), [lm_eval/models/__init__.py:25-79]()

---


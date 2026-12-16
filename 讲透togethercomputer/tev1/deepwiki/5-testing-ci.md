<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 5 Testing & CI · fetched 2026-12-02 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [test_workflow.py](test_workflow.py)

</details>



This page provides an overview of the offline test suites and GitHub Actions CI gating used in `tev1-4B-experimental`. The codebase relies on automated regression checks that validate workflow behaviors, dataset building order, SDK recipe serialization, and evaluation metrics without requiring paid external API calls.

Sources: [.github/workflows/checks.yml:1-18](), [test_workflow.py:1-116]()

## Workflow Regression Tests

Workflow regression tests are implemented in `test_workflow.py` and cover offline checks for previewing models without the SDK, validating file upload ingestion loops, verifying completion-only LoRA recipe serialization via the Together SDK, and matching evaluation reports against saved `results.jsonl` artifacts.

For details, see [Workflow Regression Tests](#5.1).

Title: Workflow Test Classes and Functions

```mermaid
graph TD
    WorkflowTests[""WorkflowTests""] --> previewFunc[""test_preview_does_not_require_sdk_or_credentials""]
    WorkflowTests --> uploadFunc[""test_upload_waits_for_ingestion_and_rejects_failed_files""]
    WorkflowTests --> sdkFunc[""test_sdk_serializes_completion_only_lora_recipe""]
    WorkflowTests --> savedFunc[""test_saved_results_match_report""]
    BlogWorkflowTests[""BlogWorkflowTests""] --> wrapperFunc[""test_wrapper_orders_builders_and_stops_on_failure""]
    BlogWorkflowTests --> preserveFunc[""test_wrapper_preserves_existing_data_before_any_build""]
    BlogWorkflowTests --> aliasFunc[""test_blog_model_alias_and_example_contracts""]
```
Sources: [test_workflow.py:17-113]()

## Dataset Tests

Dataset tests verify builder and validator invariants, ensuring that source datasets are correctly formatted, options are permuted properly, and data partitions do not suffer from leakage across splits.

For details, see [Dataset Tests](#5.2).

Sources: [test_workflow.py:76-113]()

## CI Pipeline

The CI pipeline is defined in `.github/workflows/checks.yml` and triggers on every push and pull request. It boots a Python 3.12 environment, installs dependencies using `uv sync --locked`, and executes the offline `unittest` suite.

For details, see [CI Pipeline](#5.3).

Title: CI Workflow Execution Pipeline

```mermaid
graph TD
    checksYml["".github/workflows/checks.yml""] --> pushPr[""push, pull_request""]
    pushPr --> testJob[""job: test""]
    testJob --> setupPython[""actions/setup-python@v5""]
    setupPython --> installLocked[""uv sync --locked""]
    installLocked --> unitTests[""uv run python -m unittest -v""]
```
Sources: [.github/workflows/checks.yml:1-18]()

---


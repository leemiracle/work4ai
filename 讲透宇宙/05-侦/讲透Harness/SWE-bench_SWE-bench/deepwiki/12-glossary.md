<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/harness/constants/__init__.py](swebench/harness/constants/__init__.py)
- [swebench/harness/constants/java.py](swebench/harness/constants/java.py)
- [swebench/harness/constants/rust.py](swebench/harness/constants/rust.py)
- [swebench/harness/docker_build.py](swebench/harness/docker_build.py)
- [swebench/harness/docker_utils.py](swebench/harness/docker_utils.py)
- [swebench/harness/dockerfiles/c.py](swebench/harness/dockerfiles/c.py)
- [swebench/harness/grading.py](swebench/harness/grading.py)
- [swebench/harness/log_parsers/__init__.py](swebench/harness/log_parsers/__init__.py)
- [swebench/harness/log_parsers/java.py](swebench/harness/log_parsers/java.py)
- [swebench/harness/log_parsers/javascript.py](swebench/harness/log_parsers/javascript.py)
- [swebench/harness/log_parsers/python.py](swebench/harness/log_parsers/python.py)
- [swebench/harness/prepare_images.py](swebench/harness/prepare_images.py)
- [swebench/harness/reporting.py](swebench/harness/reporting.py)
- [swebench/harness/run_evaluation.py](swebench/harness/run_evaluation.py)
- [tests/test_evaluation.py](tests/test_evaluation.py)
- [tests/test_log_parsers_java.py](tests/test_log_parsers_java.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SWE-bench ecosystem. It serves as a technical reference for onboarding engineers to understand the evaluation metrics, system components, and data structures.

## Evaluation Terminology

The following terms define how model performance is measured and categorized during the evaluation process.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **F2P (Fail-to-Pass)** | A set of test cases that failed in the original codebase (the "gold" state) but must pass after the fix is applied. This is the primary metric for **Resolution**. | [swebench/harness/grading.py:8]() |
| **P2P (Pass-to-Pass)** | A set of test cases that passed in the original codebase and must continue to pass after the fix. This measures **Maintenance** and ensures no regressions. | [swebench/harness/grading.py:13]() |
| **Gold Patch** | The original human-written solution (Pull Request) that resolved the issue on GitHub. Used as a ground-truth reference. | [swebench/harness/run_evaluation.py:68]() |
| **Resolved Status** | A categorical result of an evaluation instance, indicating if the model's patch successfully fixed the issue. | [swebench/harness/grading.py:215-240]() |

### ResolvedStatus Categories
Defined in `swebench/harness/constants/__init__.py`, the `ResolvedStatus` enum classifies the outcome:
*   **`FULL`**: All F2P tests pass AND all P2P tests pass.
*   **`PARTIAL`**: Some F2P tests pass, but not all.
*   **`NO`**: No F2P tests pass.

**Sources:** [swebench/harness/grading.py:110-121](), [swebench/harness/grading.py:215-240](), [swebench/harness/constants/__init__.py:19]()

---

## System Components & Data Structures

### TestSpec
The `TestSpec` is a dataclass that contains all the necessary instructions to build a Docker environment and run tests for a specific instance. It acts as the "blueprint" for the evaluation harness.

*   **Generation**: Created via `make_test_spec` which dispatches to language-specific logic.
*   **Contents**: Includes `env_script`, `repo_script`, `eval_script`, and base image requirements.

### SWEbenchInstance
A `TypedDict` representing a single task in the dataset. Key fields include:
*   `instance_id`: Unique identifier (e.g., `django__django-11157`).
*   `patch`: The gold patch.
*   `test_patch`: The tests that verify the fix.
*   `problem_statement`: The text from the GitHub issue.

### MAP_REPO_VERSION_TO_SPECS
A central registry mapping repository names and versions to their specific installation and testing requirements (e.g., `pip_install` commands, `test_cmd`).

**Sources:** [swebench/harness/test_spec/test_spec.py:54](), [swebench/harness/constants/__init__.py:11](), [swebench/harness/run_evaluation.py:71-80]()

---

## Docker Image Hierarchy

SWE-bench uses a three-tier Docker image hierarchy to optimize build times and storage.

```mermaid
graph TD
    subgraph "Docker Image Hierarchy"
    A["Base Image (e.g., swebench/python:3.9)"] --> B["Env Image (Repository + Dependencies)"]
    B --> C["Instance Image (Specific Commit/Version)"]
    end

    subgraph "Code Entity Mapping"
    A_CODE["swebench/harness/docker_build.py: build_base_images"]
    B_CODE["swebench/harness/docker_build.py: build_env_images"]
    C_CODE["swebench/harness/docker_build.py: build_instance_images"]
    
    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE
    end
```

| Image Type | Description | Implementation |
| :--- | :--- | :--- |
| **Base Image** | OS-level dependencies and language runtimes. | `build_base_images` |
| **Env Image** | Shared environment for a specific repo/version (e.g., all Django 2.2 instances). | `build_env_images` |
| **Instance Image** | The specific state of the repo at the `base_commit` for one task. | `build_instance_image` |

**Sources:** [swebench/harness/docker_build.py:14-19](), [swebench/harness/docker_build.py:162-187](), [README.md:54-57]()

---

## Data Flow: From Prediction to Report

This diagram bridges the natural language concept of "grading" to the specific functions and constants in the code.

```mermaid
sequenceDiagram
    participant P as Prediction (JSONL)
    participant H as run_evaluation.py
    participant D as Docker Container
    participant G as grading.py
    participant R as reporting.py

    P->>H: load_swebench_dataset()
    H->>D: exec_run_with_timeout("/eval.sh")
    D->>H: LOG_TEST_OUTPUT (test_output.log)
    H->>G: get_eval_report(test_spec, prediction, test_log_path)
    G->>G: MAP_REPO_TO_PARSER[repo](content)
    G->>G: get_eval_tests_report()
    G->>H: ResolvedStatus (FULL/PARTIAL/NO)
    H->>R: make_run_report()
    R->>H: results.json
```

**Sources:** [swebench/harness/run_evaluation.py:206-213](), [swebench/harness/grading.py:39-91](), [swebench/harness/grading.py:94-191](), [swebench/harness/reporting.py:49]()

---

## Multi-Language Concepts

SWE-bench supports multiple languages by dispatching to specific parsers and constants based on the repository name.

*   **`MAP_REPO_TO_PARSER`**: A registry in `swebench/harness/log_parsers/__init__.py` that routes raw test logs to the correct parsing function (e.g., `parse_log_pytest`, `parse_log_jest`, `parse_log_cargo`).
*   **`MAP_REPO_TO_EXT`**: Maps repository names to their primary file extensions to help the model focus on relevant files.
*   **Language-Specific Constants**: Files like `swebench/harness/constants/rust.py` or `swebench/harness/constants/java.py` define the unique build systems (Cargo, Maven/Gradle) used for those languages.

**Sources:** [swebench/harness/grading.py:53](), [swebench/harness/log_parsers/javascript.py:8-182](), [swebench/harness/constants/rust.py:1-10]()

---

## Dataset Variants

*   **SWE-bench Full**: The original 2,294 instances.
*   **SWE-bench Lite**: A subset of 534 instances selected for being self-contained and easier to evaluate.
*   **SWE-bench Verified**: 500 instances manually verified by software engineers to be solvable.
*   **SWE-bench Multimodal**: Instances requiring visual reasoning (e.g., UI/UX issues).
*   **Oracle RAG**: A variant where the model is given the exact files changed in the gold patch as context.

**Sources:** [README.md:30-40](), [README.md:121-130]()
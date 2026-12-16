<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_review.yml](.github/workflows/pr_review.yml)
- [.github/workflows/project_check.yml](.github/workflows/project_check.yml)
- [kirara_ai/media/metadata.py](kirara_ai/media/metadata.py)
- [kirara_ai/workflow/implementations/blocks/im/user_profile.py](kirara_ai/workflow/implementations/blocks/im/user_profile.py)
- [kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py](kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py)
- [tests/test_system_blocks.py](tests/test_system_blocks.py)
- [tests/tracing/test_decorator.py](tests/tracing/test_decorator.py)
- [tests/utils/auth_test_utils.py](tests/utils/auth_test_utils.py)
- [tests/web/api/im/test_im.py](tests/web/api/im/test_im.py)
- [tests/web/api/llm/test_llm.py](tests/web/api/llm/test_llm.py)
- [tests/web/api/plugin/test_plugin.py](tests/web/api/plugin/test_plugin.py)
- [tests/web/api/workflow/test_workflow.py](tests/web/api/workflow/test_workflow.py)
- [tests/web/auth/test_auth.py](tests/web/auth/test_auth.py)

</details>



## Purpose and Scope

This page serves as the high-level guide for developers working on or extending the `kirara-ai` codebase. It outlines the development environment setup, the overarching project workflows, and links to detailed child pages covering automation pipelines, testing procedures, and contribution guidelines.

For deployment documentation, see [Deployment](#4).

Sources: [.github/workflows/pr_review.yml:24-38](), [.github/workflows/project_check.yml:28-38]()

---

## Development Environment Setup

To begin developing with `kirara-ai`, developers need a Python environment configured with the required dependencies and type-checking tools. 

### Prerequisites

- Python 3.10 or higher (Python 3.12 recommended for MyPy type checking compatibility)
- Git for version control

### Quick Setup

1. Clone the repository and navigate to the root directory:
   ```bash
   git clone https://github.com/lss233/kirara-ai
   cd kirara-ai
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install the project in editable mode along with required development packages:
   ```bash
   pip install -e .
   pip install mypy types-requests types-setuptools
   ```

Sources: [.github/workflows/pr_review.yml:24-38](), [.github/workflows/project_check.yml:28-38]()

---

## CI/CD Pipeline

The `kirara-ai` repository utilizes GitHub Actions to automate pull request code reviews, static type checking via `mypy`, project analysis, stale handling, and release builds. 

For comprehensive details on workflow configurations, branch protection rules, and automated issue reporting, see [CI/CD Pipeline](#5.1).

### CI/CD Workflow Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["pull_request_target"] --> MyPyReview["mypy-review job (.github/workflows/pr_review.yml)"]
        Push["push / merge_group"] --> ProjectCheck["analyze job (.github/workflows/project_check.yml)"]
    end
    
    subgraph "Execution"
        MyPyReview --> RunMypyChanged["Run mypy on changed python files"]
        ProjectCheck --> RunMypyAll["Run full mypy check on kirara_ai/"]
        
        RunMypyChanged --> DiffAnalysis["Parse git diff and filter line errors"]
        RunMypyAll --> IssueGeneration["Generate JSON error statistics"]
        
        DiffAnalysis --> GHReview["Post line-level PR review comments"]
        IssueGeneration --> GHIssue["Create automated type-check GitHub Issue"]
    end
```

Sources: [.github/workflows/pr_review.yml:1-181](), [.github/workflows/project_check.yml:1-180]()

---

## Testing Guide

The testing suite for `kirara-ai` is built on `pytest` and covers LLM adapter mock applications, FastAPI web API endpoints (`WebServer`), conversational memory, tracing subsystems (`LLMTracer`), system workflow blocks, and execution runtimes (`WorkflowExecutor`).

For instructions on running tests, configuring test fixtures, and writing new test cases, see [Testing Guide](#5.2).

### Test Suite Architecture

```mermaid
flowchart TD
    subgraph "Test Suite Layout"
        PyTest["pytest root"] --> WebAPITests["tests/web/api/ - FastAPI TestClient"]
        PyTest --> TracingTests["tests/tracing/ - Tracing Subsystem & Decorators"]
        PyTest --> SystemBlockTests["tests/ - System & Block Execution Tests"]
    end
    
    subgraph "Core Test Components"
        WebAPITests --> TestClient["TestClient(WebServer.app)"]
        TracingTests --> TracingTestBase["TracingTestBase & LLMTracer"]
        SystemBlockTests --> DependencyContainer["DependencyContainer & DispatchRuleRegistry"]
    end
```

Sources: [tests/web/api/llm/test_llm.py:1-106](), [tests/tracing/test_decorator.py:25-37](), [tests/test_system_blocks.py:11-16]()

---

## Contributing Guide

Contributions to `kirara-ai` are welcome via pull requests. Contributors are expected to follow established code styles, maintain strict type-checking compliance using `mypy`, and include appropriate tests for new features.

For guidelines on code formatting, issue templates, pull request workflows, and extension development (such as adding custom `IMAdapter`, `LLMBackendAdapter`, or `Block` implementations), see [Contributing Guide](#5.3).

### Contribution & Extension Workflow

```mermaid
flowchart LR
    Dev["Developer"] --> FeatureBranch["Create Feature Branch"]
    FeatureBranch --> LocalImpl["Implement Adapter / Block / Plugin"]
    LocalImpl --> LocalTest["Run pytest & mypy locally"]
    LocalTest --> PushPR["Push & Open Pull Request"]
    PushPR --> CIValidation["Automated CI/CD Validation"]
    CIValidation --> Merge["Merge to master"]
```

Sources: [.github/workflows/pr_review.yml:1-327](), [.github/workflows/project_check.yml:1-180]()

---


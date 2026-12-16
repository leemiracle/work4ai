<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 6 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides a high-level overview for developers contributing to the TensorRT-Edge-LLM project. It outlines the end-to-end development lifecycle, including environment setup, coding standards, contribution workflows, automated quality gates, testing infrastructure, and debugging tools. This guide serves both internal NVIDIA developers and external open-source contributors.

For detailed instructions on setting up your environment, see [Setting Up Development Environment](#6.1). For comprehensive style rules, see [Coding Standards](#6.2). For contribution steps, see [Contributing Workflow](#6.3). For automated checks, see [Code Quality Tools](#6.4). For testing and CI pipelines, see [Testing and Continuous Integration](#6.5). For engine accuracy verification, see [Debugging and Accuracy Validation](#6.6).

**Sources:** [CONTRIBUTING.md:1-8]()

## Development Workflow Overview

The contribution lifecycle relies on a fork-and-pull-request model where local changes are validated against automated style checkers and pre-commit hooks before being submitted upstream via `git push` [CONTRIBUTING.md:80-98](). 

### Workflow: From Code to Merge

```mermaid
graph TB
    subgraph "LocalDevelopment"
        [FORK]["fork"] --> [CLONE]["git clone"]
        [CLONE] --> [SETUP]["pip install pre-commit"]
        [SETUP] --> [ISSUE]["IssueRequest"]
        [ISSUE] --> [BRANCH]["git checkout"]
        [BRANCH] --> [CODE]["Write Code"]
        [CODE] --> [COMMIT]["git commit -s"]
        [COMMIT] --> [PRECOMMIT]["pre-commit hooks"]
    end
    
    subgraph "ValidationAndReview"
        [PRECOMMIT] -- "Passed" --> [PUSH]["git push"]
        [PRECOMMIT] -- "Failed" --> [FIX]["git diff"]
        [FIX] --> [CODE]
        [PUSH] --> [PR]["Pull Request"]
        [PR] --> [CI]["GitHub CI Pipeline"]
        [CI] --> [REVIEW]["Maintainer Review"]
        [REVIEW] -- "Approved" --> [MERGE]["Merge PR"]
    end
```
**Sources:** [CONTRIBUTING.md:80-98]()

## Repository Structure for Development

Key development configuration files and documentation resources are distributed throughout the repository roots.

| Resource | File Path | Purpose |
|----------|-----------|---------|
| Contribution Rules | `CONTRIBUTING.md` | PR process, commit guidelines, and developer workflow |
| Pre-commit Config | `.pre-commit-config.yaml` | Automated formatting, linting, and license checking rules |
| C++ Formatting | `.clang-format` | clang-format style configuration |
| Issue Templates | `.github/ISSUE_TEMPLATE/` | Templates for reporting bugs and requesting features |

**Sources:** [CONTRIBUTING.md:9-13](), [.pre-commit-config.yaml:1-72]()

## Setting Up Development Environment

To start contributing, developers must clone the repository, install Python dependencies, and activate local `pre-commit` hooks. This guarantees that contributions adhere to formatting rules before commits are finalized.

For detailed instructions on cloning, setting up pre-commit hooks, and configuring development tools, see [Setting Up Development Environment](#6.1).

**Sources:** [CONTRIBUTING.md:36-43](), [CONTRIBUTING.md:82-91]()

## Coding Standards

TensorRT-Edge-LLM enforces strict coding guidelines for both C++ and Python codebases to maintain readability, performance, and correctness. C++ formatting is guided by `.clang-format`, while Python code is formatted using `black` and `yapf`.

For detailed C++ and Python coding guidelines, naming conventions, and formatting rules, see [Coding Standards](#6.2).

**Sources:** [CONTRIBUTING.md:9-29](), [.clang-format:1-50]()

## Contributing Workflow

All changes follow a structured path starting with issue creation, branching, conventional commits, and review routing via `CODEOWNERS`.

For step-by-step guidance on the contribution process, issues, branches, PRs, reviews, and conventional commit naming, see [Contributing Workflow](#6.3).

**Sources:** [CONTRIBUTING.md:4-7](), [CONTRIBUTING.md:77-132]()

## Code Quality Tools

Automated quality checks run locally via `pre-commit` and remotely via GitHub Actions workflows. These tools run linters, formatters, license header checks, and spelling validators.

### Quality Tool Execution Flow

```mermaid
graph LR
    subgraph "QualityTools"
        [git_commit]["git commit"] --> [pre_commit_run]["pre-commit run"]
        [pre_commit_run] --> [isort_tool["isort"]]
        [pre_commit_run] --> [yapf_tool["yapf"]]
        [pre_commit_run] --> [clang_format_tool["clang-format"]]
        [pre_commit_run] --> [codespell_tool["codespell"]]
        [isort_tool] --> [pass_check["Pass or Fail"]]
        [yapf_tool] --> [pass_check]
        [clang_format_tool] --> [pass_check]
        [codespell_tool] --> [pass_check]
    end
```
**Sources:** [.pre-commit-config.yaml:1-72](), [CONTRIBUTING.md:44-72]()

For detailed documentation on automated quality checks, see [Code Quality Tools](#6.4).

**Sources:** [.pre-commit-config.yaml:1-72](), [CONTRIBUTING.md:44-72]()

## Testing and Continuous Integration

The testing infrastructure spans C++ Google Test unit tests, Python unit tests, integration test lists, and automated GitHub Actions CI pipelines ensuring regressions are caught early.

For a complete overview of the test pyramid, C++ `gtest` suites, integration definitions, and CI workflows, see [Testing and Continuous Integration](#6.5).

**Sources:** [CONTRIBUTING.md:94-98]()

## Debugging and Accuracy Validation

Accuracy validation ensures that TensorRT inference engines match HuggingFace reference models within acceptable numerical tolerances. This workflow leverages `IDebugListener` for tensor inspection and `compare_hf_trt_tensors.py` for automated discrepancy analysis.

For details on the debug agent workflow and tensor comparison utilities, see [Debugging and Accuracy Validation](#6.6).

---

## Summary of Child Pages

For detailed information on specific development topics, refer to the following child pages:
- [Setting Up Development Environment](#6.1) — Guide to cloning, setting up pre-commit hooks, and configuring development tools.
- [Coding Standards](#6.2) — Document C++ and Python coding guidelines, naming conventions, and formatting rules.
- [Contributing Workflow](#6.3) — Step-by-step guide to the contribution process: issues, branches, PRs, reviews.
- [Code Quality Tools](#6.4) — Document automated quality checks: pre-commit hooks, formatters, linters.
- [Testing and Continuous Integration](#6.5) — Overview of the test pyramid: C++ gtest unit tests, Python unit tests, and GitHub Actions pipelines.
- [Debugging and Accuracy Validation](#6.6) — Document the inject-debug-tensors workflow and `compare_hf_trt_tensors.py`.

---


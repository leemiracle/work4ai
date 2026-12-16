<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 5 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [pettingzoo/test/api_test.py](pettingzoo/test/api_test.py)
- [pettingzoo/test/parallel_test.py](pettingzoo/test/parallel_test.py)
- [pettingzoo/test/seed_test.py](pettingzoo/test/seed_test.py)
- [test/doc_examples_test.py](test/doc_examples_test.py)
- [test/variable_env_test.py](test/variable_env_test.py)

</details>



This page provides an overview of the development workflow, testing infrastructure, continuous integration pipelines, and contribution processes for PettingZoo. As a parent page, it introduces the core components of development and testing and links to detailed child pages for each topic:
- For environment validation and test suites, see [Testing Framework](#5.1).
- For instructions on building environments, see [Creating Custom Environments](#5.2).
- For contributor guidelines and workflow commands, see [Contributing Guidelines](#5.3).
- For CI/CD workflows and documentation building, see [CI/CD and Documentation Build](#5.4).

---

## Overview of Development and Testing Architecture

The development and testing lifecycle relies on standard utilities, `pytest` test suites, pre-commit checks, and Makefile automation.

```mermaid
graph TD
    Dev["DeveloperWorkflow"] --> PreCommit["Pre-Commit Hooks\nCONTRIBUTING.md:31-36"]
    Dev --> MakeCmds["Makefile Targets\nMakefile:7-36"]
    MakeCmds --> PytestRunner["Pytest Test Suite\nMakefile:10-35"]
    PytestRunner --> ApiTest["api_test\npettingzoo/test/api_test.py:1-197"]
    PytestRunner --> ParTest["parallel_api_test\npettingzoo/test/parallel_test.py:26-125"]
    PytestRunner --> SeedTest["seed_test\npettingzoo/test/seed_test.py:132-144"]
    PytestRunner --> VarTest["variable_env_test\ntest/variable_env_test.py:20-78"]
```
Sources: [Makefile:7-36](), [CONTRIBUTING.md:31-36](), [pettingzoo/test/api_test.py:1-197](), [pettingzoo/test/parallel_test.py:26-124](), [pettingzoo/test/seed_test.py:132-143](), [test/variable_env_test.py:20-77]()

---

## 5.1 Testing Framework

PettingZoo includes a rigorous testing suite covering API conformance for both AEC and Parallel environments, determinism via seed tests, state tests, and environment-specific verifications. 

For full details on `api_test`, `parallel_api_test`, `seed_test`, and repo-level test suites, see [Testing Framework](#5.1).

Sources: [pettingzoo/test/api_test.py:1-641](), [pettingzoo/test/parallel_test.py:26-124](), [pettingzoo/test/seed_test.py:1-143](), [test/variable_env_test.py:20-77]()

---

## 5.2 Creating Custom Environments

Building custom multi-agent environments requires choosing between the AEC (Agent Environment Cycle) API and the Parallel API, setting up action masks, managing observation/action spaces, and validating implementations against the test suites.

For a complete step-by-step guide, see [Creating Custom Environments](#5.2).

Sources: [test/variable_env_test.py:20-50](), [CONTRIBUTING.md:12-29]()

---

## 5.3 Contributing Guidelines

Contributing code, bug fixes, or documentation involves standard GitHub workflows combined with code formatting hooks and test verification shortcuts provided via `Makefile` targets.

```mermaid
graph TD
    PrCode["Contribution Code"] --> GitHook["Pre-Commit Checks\nCONTRIBUTING.md:31-36"]
    PrCode --> MakeTest["Makefile Test Suite\nMakefile:10-36"]
    MakeTest --> TestAll["test-all\nMakefile:10-11"]
    MakeTest --> TestVar["test-variable-env\nMakefile:28-29"]
    MakeTest --> TestDoc["test-doc-examples\nMakefile:31-32"]
    PrCode --> PrTemplate["Pull Request Template\n.github/PULL_REQUEST_TEMPLATE.md:1-38"]
```
Sources: [Makefile:10-36](), [CONTRIBUTING.md:31-36](), [.github/PULL_REQUEST_TEMPLATE.md:1-37]()

For detailed contribution workflows, `ruff`/`pre-commit` setups, and PR requirements, see [Contributing Guidelines](#5.3).

---

## 5.4 CI/CD and Documentation Build

Continuous Integration workflows validate pull requests across multiple operating systems and Python versions, run code linters, and build Sphinx documentation.

For details on GitHub Actions workflows and the documentation build pipeline, see [CI/CD and Documentation Build](#5.4).

Sources: [.github/workflows/linux-test.yml:1-38](), [.github/workflows/pre-commit.yml:1-23]()

---


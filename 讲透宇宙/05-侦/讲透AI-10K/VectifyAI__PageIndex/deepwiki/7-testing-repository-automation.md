<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 7 Testing & Repository Automation · fetched 2026-11-19 -->

# Testing & Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/test_issue_163.py](tests/test_issue_163.py)
- [tests/test_page_index.py](tests/test_page_index.py)

</details>



This page provides a high-level overview of the test suite and the GitHub Actions automation workflows that maintain the repository, ensure code quality, and handle package distribution for the PageIndex codebase.

As a parent page, this section introduces the core automation and testing pillars. For comprehensive details, see the child pages:
- For layout of test files, fixtures, and contract data, see [Test Suite](#7.1).
- For workflows covering CI, publishing, and security scanning, see [CI/CD & Security Workflows](#7.2).

---

### Automation Architecture & Code Entity Mapping

The following diagram bridges the natural language description of testing and repository automation to the concrete code entities and workflow files defined in the repository.

**Repository Automation and Test Pipeline Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Continuous Integration Test Matrix"]
        NS2["Classic Page Index Tests"]
        NS3["Issue Regression Tests"]
    end

    subgraph "CodeEntitySpace"
        CE1[".github/workflows/tests.yml"]
        CE2["tests/test_page_index.py"]
        CE3["tests/test_issue_163.py"]
        CE4["pageindex.page_index_classic"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
    CE2 --> CE4
    CE3 --> CE4
```
Sources: [.github/workflows/tests.yml:1-56](), [tests/test_page_index.py:1-69](), [tests/test_issue_163.py:1-135]()

---

### Test Suite Overview

The PageIndex repository contains a comprehensive test suite located in the `tests/` directory [tests/test_page_index.py:1-69](). The test suite validates client interactions, local chat features, agent tools, classic and Markdown indexing engines, flash extraction pipelines, imaging utilities, naming conventions, and package surfaces.

- **Unit and Regression Coverage**: Tests such as `ProcessTocNoPageNumbersTest` in `tests/test_page_index.py` and `TestRobustKeyAccess` in `tests/test_issue_163.py` verify robust key access, table of contents transformations, and edge cases like malformed LLM responses or missing TOC pages [tests/test_page_index.py:11-66](), [tests/test_issue_163.py:18-58]().
- **Fixtures and Configuration**: Tests utilize `pytest` alongside shared fixtures configured in `conftest.py` and dedicated contract test data.

For details on test layout, conftest fixtures, and fixture data files, see [Test Suite](#7.1).

Sources: [tests/test_page_index.py:1-69](), [tests/test_issue_163.py:1-135]()

---

### CI/CD & Security Workflows

Automated workflows defined under `.github/workflows/` ensure ongoing code health, security compliance, and automated releases.

* **Continuous Integration (`tests.yml`)**: Runs matrix-based test suites across multiple Python versions (`3.10`, `3.13`), optional agent frameworks (`without`, `with`), and `pypdfium2` package versions (`4`, `5`) on every push and pull request [.github/workflows/tests.yml:1-47](). A required `gate` job ensures correct evaluation even under workflow cancellation [.github/workflows/tests.yml:48-56]().
* **Security & Maintenance**: Integrates CodeQL static analysis, dependency reviews, and Dependabot automation to scan for vulnerabilities.

For details on workflow definitions, the PyPI release process (`publish.yml`), and security checks, see [CI/CD & Security Workflows](#7.2).

**CI/CD Workflow Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_CI["Continuous Integration"]
        NL_Gate["Status Gate"]
    end

    subgraph "CodeEntitySpace"
        CE_Tests[".github/workflows/tests.yml"]
        CE_Job["jobs.tests"]
        CE_Gate["jobs.gate"]
        CE_Pytest["pytest"]
    end

    NL_CI --> CE_Tests
    CE_Tests --> CE_Job
    CE_Job --> CE_Pytest
    CE_Job --> CE_Gate
    NL_Gate --> CE_Gate
```
Sources: [.github/workflows/tests.yml:1-56]()

---


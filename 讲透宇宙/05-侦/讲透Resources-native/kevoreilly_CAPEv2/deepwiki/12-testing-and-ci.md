<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 12 Testing and CI · fetched 2026-11-16 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actrc](.actrc)
- [.github/actions/python-setup/action.yml](.github/actions/python-setup/action.yml)
- [.github/workflows/export-requirements.yml](.github/workflows/export-requirements.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/yara-audit.yml](.github/workflows/yara-audit.yml)
- [docs/book/src/development/code_style.rst](docs/book/src/development/code_style.rst)
- [lib/cuckoo/common/files.py](lib/cuckoo/common/files.py)
- [tests/test_files.py](tests/test_files.py)
- [web/web/headers.py](web/web/headers.py)

</details>



This page provides a high-level overview of CAPEv2's testing strategy and continuous integration (CI) pipelines. A robust test suite and automated CI workflows maintain code quality, prevent regressions, and ensure the reliability of the malware analysis sandbox. CAPEv2 utilizes `pytest` as its testing framework and GitHub Actions for continuous integration [docs/book/src/development/code_style.rst:172-187] [.github/workflows/python-package.yml:13-64]().

For detailed information on the organization and structure of the test suite, fixtures, tenancy vectors, and sample-fetching helpers, refer to [Test Suite Organization](#12.1). For an in-depth look at the GitHub Actions workflows, shared composite setup actions, code style tooling, and YARA rule linters, see [Continuous Integration Workflows](#12.2).

## Test Suite Organization

CAPEv2 employs a comprehensive test suite to validate core backend logic (`lib/cuckoo/common/files.py`), file handlers (`tests/test_files.py`), database models, and web components. Tests are implemented via `pytest` and divided across multiple functional areas [.github/workflows/python-package.yml:48-60]().

Key test suites include:
- Core unit and integration tests under `tests/` covering configuration handling, database models, and file utilities [tests/test_files.py:30-167] [lib/cuckoo/common/files.py:1-202]().
- Django-based web and API suites under `web/` ensuring proper REST behavior and multi-tenancy vectors [.github/workflows/python-package.yml:56-58]().
- Specialized analyzer tests, including Linux sandbox components (`analyzer/linux/tests/`) [.github/workflows/python-package.yml:59-60]().

For a detailed breakdown of test fixtures, tenancy vectors, and analyzer tests, see [Test Suite Organization](#12.1).

### Test Suite Layout
```mermaid
graph TD
    Root["CAPEv2 Test Root"] --> Tests["tests/"]
    Root --> Web["web/"]
    Root --> Linux["analyzer/linux/tests/"]

    Tests --> Files["lib/cuckoo/common/files.py"]
    Tests --> TestFiles["tests/test_files.py"]

    Web --> WebSuite["web/ (Django Tests)"]
    Linux --> LinuxTest["analyzer/linux/tests/"]

    subgraph "Core and Utility Tests"
        TestFiles
        Files
    end

    subgraph "Web and API Tests"
        WebSuite
    end

    subgraph "Guest Analyzer Tests"
        LinuxTest
    end
```
Sources:
- [tests/test_files.py:30-166]()
- [.github/workflows/python-package.yml:48-60]()
- [lib/cuckoo/common/files.py:1-202]()

## Continuous Integration Workflows

CAPEv2 relies on GitHub Actions workflows to automate code validation, style enforcement, vulnerability auditing, and multi-version test execution on pushes and pull requests [.github/workflows/python-package.yml:1-94](). These checks enforce adherence to the coding style rules outlined in `docs/book/src/development/code_style.rst`.

Primary workflows comprise:
- `python-package.yml`: Executes the main `pytest` suites, web tests, Linux analyzer checks, `Ruff` formatting verification, and `mypy` type validation [.github/workflows/python-package.yml:13-64]().
- `pip-audit.yml`: Scheduled weekly workflow inspecting dependencies for known vulnerabilities via `pypa/gh-action-pip-audit` [.github/workflows/pip-audit.yml:1-21]().
- `yara-audit.yml`: Scheduled weekly workflow executing YARA compilation and rule checks [.github/workflows/yara-audit.yml:1-36]().
- `export-requirements.yml`: Automatically synchronizes `requirements.txt` when `pyproject.toml` or `poetry.lock` updates [.github/workflows/export-requirements.yml:1-46]().

A shared composite action [`.github/actions/python-setup/action.yml`](.github/actions/python-setup/action.yml) standardizes system package installation, Poetry setup, and environment caching [.github/actions/python-setup/action.yml:1-32]().

For a detailed explanation of each workflow, environment configurations, and rule linters, refer to [Continuous Integration Workflows](#12.2).

### GitHub Actions Workflow Overview
```mermaid
graph TD
    TriggerPush["Push or Pull Request"] --> WorkflowPkg[".github/workflows/python-package.yml"]
    TriggerPush --> WorkflowReq[".github/workflows/export-requirements.yml"]
    TriggerSched["Weekly Schedule"] --> WorkflowAudit[".github/workflows/pip-audit.yml"]
    TriggerSched --> WorkflowYara[".github/workflows/yara-audit.yml"]

    WorkflowPkg --> CheckoutRepo["actions/checkout@v4 (main)"]
    WorkflowPkg --> CheckoutTestFiles["actions/checkout@v4 (CAPE-TestFiles)"]
    WorkflowPkg --> PythonSetupAction[".github/actions/python-setup/"]
    WorkflowPkg --> Setup7zz["Setup 7zz binary"]
    WorkflowPkg --> InstallPyattck["Install pyattck"]
    WorkflowPkg --> RunRuff["Run Ruff"]
    WorkflowPkg --> RunUnitTests["Run unit tests (pytest)"]
    WorkflowPkg --> RunWebUnitTests["Run web unit tests (pytest web/)"]
    WorkflowPkg --> RunLinuxAnalyzerTests["Run Linux analyzer unit tests"]
    WorkflowPkg --> RunMypy["Run mypy"]

    PythonSetupAction --> InstallAptDeps["Install apt dependencies"]
    PythonSetupAction --> InstallPoetry["Install poetry"]
    PythonSetupAction --> SetupPython["actions/setup-python@v5"]
    PythonSetupAction --> InstallRequirements["poetry install --no-interaction"]

    WorkflowAudit --> CheckoutAuditRepo["actions/checkout@v4"]
    WorkflowAudit --> PipAudit["pypa/gh-action-pip-audit@v1.0.8"]

    WorkflowYara --> CheckoutYaraRepo["actions/checkout@v4 (main)"]
    WorkflowYara --> CheckoutYaraTestFiles["actions/checkout@v4 (CAPE-TestFiles)"]
    WorkflowYara --> YaraPythonSetup[".github/actions/python-setup/"]
    WorkflowYara --> InstallYaraDeps["Install YARA dependencies"]
    WorkflowYara --> RunYaraTests["Run YARA unit tests"]

    WorkflowReq --> CheckoutReqRepo["actions/checkout@v4"]
    WorkflowReq --> InstallReqPoetry["Install poetry"]
    WorkflowReq --> SetupReqPython["actions/setup-python@v5"]
    WorkflowReq --> ExportRequirements["poetry export --format requirements.txt"]
    WorkflowReq --> CommitReqChanges["Commit changes if any"]

    subgraph "python-package.yml"
        CheckoutRepo
        CheckoutTestFiles
        PythonSetupAction
        Setup7zz
        InstallPyattck
        RunRuff
        RunUnitTests
        RunWebUnitTests
        RunLinuxAnalyzerTests
        RunMypy
    end

    subgraph "Python Setup Action"
        InstallAptDeps
        InstallPoetry
        SetupPython
        InstallRequirements
    end

    subgraph "pip-audit.yml"
        CheckoutAuditRepo
        PipAudit
    end

    subgraph "yara-audit.yml"
        CheckoutYaraRepo
        CheckoutYaraTestFiles
        YaraPythonSetup
        InstallYaraDeps
        RunYaraTests
    end

    subgraph "export-requirements.yml"
        CheckoutReqRepo
        InstallReqPoetry
        SetupReqPython
        ExportRequirements
        CommitReqChanges
    end
```
Sources:
- [.github/workflows/python-package.yml:13-64]()
- [.github/actions/python-setup/action.yml:1-32]()
- [.github/workflows/pip-audit.yml:1-21]()
- [.github/workflows/yara-audit.yml:1-36]()
- [.github/workflows/export-requirements.yml:1-46]()

---


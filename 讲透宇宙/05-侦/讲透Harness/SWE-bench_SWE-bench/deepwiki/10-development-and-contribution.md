<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 10 Development and Contribution · fetched 2026-11-13 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)
- [codecov.yml](codecov.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [mkdocs.yml](mkdocs.yml)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page provides guidance for developers who want to contribute to the SWE-bench project. It covers development setup, testing infrastructure, documentation systems, CI/CD workflows, and contribution guidelines. For details on using SWE-bench as an end user, see [Installation and Setup](#9.1) and [Running Evaluations](#9.2).

## Purpose and Scope

This documentation helps contributors:

- Set up a local development environment
- Understand the repository structure and development tools
- Run tests and verify code changes
- Build and preview documentation locally
- Navigate the CI/CD pipeline
- Follow contribution best practices

The three child pages provide detailed information:
- [Testing Infrastructure](#10.1) — Document the test suite, pytest configuration, and coverage requirements.
- [Documentation System](#10.2) — Explain the MkDocs-based documentation site and auto-generated API reference.
- [CI/CD Workflows](#10.3) — Document GitHub Actions workflows for testing and deployment.

## Development Environment Setup

### Installation for Development

Install SWE-bench in editable mode with development dependencies. The project uses `uv` for fast dependency management as seen in the CI configuration [ .github/workflows/pytest.yaml:38-46]().

```bash
# Clone the repository
git clone https://github.com/SWE-bench/SWE-bench.git
cd SWE-bench

# Install with uv (recommended)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv pip install --python ${Python_ROOT_DIR} '.'
uv pip install --python ${Python_ROOT_DIR} pytest pytest-cov

# Or with pip
pip install -e .
pip install pytest pytest-cov
```

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.10 or higher [ .github/workflows/pytest.yaml:37-37]() |
| Docker | Required for evaluation harness testing |
| Git | For version control |
| Storage | ~120GB for full Docker image cache |

Sources: [.github/workflows/pytest.yaml:37-46]()

## Repository Structure for Contributors

The SWE-bench repository is organized into functional modules for collection, evaluation (harness), and inference.

### Code to System Mapping

This diagram maps specific code entities to the high-level systems described in the documentation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        EV[Evaluation System]
        DC[Data Collection]
        DS[Documentation System]
        CI[CI/CD Pipeline]
    end

    subgraph "Code Entity Space"
        RUN_EVAL["swebench.harness.run_evaluation"]
        DOCKER_UTILS["swebench.harness.docker_utils"]
        GET_TASKS["swebench.collect.get_tasks_pipeline"]
        MKDOCS_CONFIG["mkdocs.yml"]
        PYTEST_WF[".github/workflows/pytest.yaml"]
    end

    EV --> RUN_EVAL
    EV --> DOCKER_UTILS
    DC --> GET_TASKS
    DS --> MKDOCS_CONFIG
    CI --> PYTEST_WF
```

Sources: [mkdocs.yml:1-5]() , [.github/workflows/pytest.yaml:1-5]() , [tests/test_cli.py:5-5]()

## Testing Infrastructure Overview

SWE-bench uses `pytest` for testing with coverage reporting via Codecov. The testing infrastructure ensures code quality and prevents regressions.

### Test Execution Logic

The CI environment executes tests using `sjvrijn/pytest-last-failed` to prioritize previously failed tests [ .github/workflows/pytest.yaml:55-57]().

```mermaid
graph LR
    subgraph "tests/ directory"
        T_CLI["test_cli.py"]
        T_HARNESS["test_harness_utils.py"]
    end

    subgraph "Execution"
        PYTEST["pytest --cov"]
        COV_XML["coverage xml"]
    end

    T_CLI --> PYTEST
    T_HARNESS --> PYTEST
    PYTEST --> COV_XML
    COV_XML --> CODECOV["Codecov Upload"]
```

### Coverage Configuration
The project maintains a minimum coverage target of 45% as configured in `codecov.yml` [ codecov.yml:4-7](). Patch coverage is marked as informational [ codecov.yml:12-12]().

For detailed information on test structure and pytest configuration, see [Testing Infrastructure](#10.1).

Sources: [tests/test_cli.py:1-30]() , [codecov.yml:1-16]() , [.github/workflows/pytest.yaml:54-63]()

## Documentation System Overview

SWE-bench uses MkDocs with the Material theme for documentation [ mkdocs.yml:1-4](). The documentation includes user guides, API references, and a blog [ docs/blog/index.md:1-1]().

### Documentation Configuration

The system uses `mkdocstrings` to generate API documentation directly from Python docstrings [ mkdocs.yml:79-83]().

| Feature | Configuration / Path |
|---------|---------|
| Theme | Material [ mkdocs.yml:4-4]() |
| API Path | `swebench` [ mkdocs.yml:83-83]() |
| Blog | `plugins: - blog` [ mkdocs.yml:75-75]() |
| Custom CSS | `css/custom.css` [ mkdocs.yml:100-100]() |

### Building Documentation Locally

```bash
# Serve documentation with live reload
mkdocs serve
```

For comprehensive documentation system details, see [Documentation System](#10.2).

Sources: [mkdocs.yml:1-109]() , [docs/blog/index.md:1-3]()

## CI/CD Workflows Overview

SWE-bench uses GitHub Actions for continuous integration. The primary workflow is `pytest.yaml` which triggers on pushes and pull requests to the `main` branch [ .github/workflows/pytest.yaml:8-18]().

### CI/CD Pipeline Flow

```mermaid
graph TD
    TRIGGER["Push/PR to main"]
    CLEAN["Clean Python Cache"]
    INSTALL["Install uv & deps"]
    TEST["Run pytest --cov"]
    UPLOAD["Upload to Codecov"]

    TRIGGER --> CLEAN
    CLEAN --> INSTALL
    INSTALL --> TEST
    TEST --> UPLOAD
```

### Path Exclusions
To save resources, the CI does not run for changes only affecting documentation or the README [ .github/workflows/pytest.yaml:12-15]().

For detailed workflow configuration and secrets management, see [CI/CD Workflows](#10.3).

Sources: [.github/workflows/pytest.yaml:1-64]()

## Contribution Guidelines

### Reporting Issues
The project provides templates for bug reports and feature requests [ .github/ISSUE_TEMPLATE/bug_report.yml:1-3](). Users are encouraged to search past issues before submitting [ .github/ISSUE_TEMPLATE/bug_report.yml:9-10]().

### Community Support
- **Discord**: For real-time discussion with developers [ .github/ISSUE_TEMPLATE/config.yml:3-5]().
- **GitHub Issues**: For formal bug reports and feature tracking [ .github/ISSUE_TEMPLATE/config.yml:7-8]().

### Code Quality Standards
- **Testing**: Add tests for new functionality in the `tests/` directory.
- **Coverage**: Maintain or improve code coverage (target: 45%+).
- **Documentation**: Update docstrings (Google style) and guides in `docs/`.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-60]() , [.github/ISSUE_TEMPLATE/config.yml:1-9]() , [mkdocs.yml:85-85]()

---


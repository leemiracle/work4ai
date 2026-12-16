<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 9 CI/CD, Testing, and Developer Tooling · fetched 2026-11-19 -->

# CI/CD, Testing, and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [contrib/cli/requirements.txt](contrib/cli/requirements.txt)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [pyproject.toml](pyproject.toml)
- [reqs/requirements-dev-contrib.txt](reqs/requirements-dev-contrib.txt)
- [reqs/requirements-dev-gx-redshift.txt](reqs/requirements-dev-gx-redshift.txt)
- [reqs/requirements-dev-lite.txt](reqs/requirements-dev-lite.txt)
- [reqs/requirements-dev-sqlalchemy.txt](reqs/requirements-dev-sqlalchemy.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tasks.py](tasks.py)
- [tests/integration/data_sources_and_expectations/test_schemas.py](tests/integration/data_sources_and_expectations/test_schemas.py)
- [tests/test_packaging.py](tests/test_packaging.py)

</details>



This section provides a high-level overview of the infrastructure supporting Great Expectations (GX) Core development. It covers the automation pipelines, the multi-backend testing strategy, and the tools used to maintain code quality and package integrity.

## System Architecture: Developer Workflow to Code Entities

The following diagram bridges the natural language concepts of the developer workflow to the specific code entities and scripts that implement them.

**Developer Tooling Map**

```mermaid
graph TD
    subgraph "Developer Interface"
        [PyInvoke] --> |"inv lint"| ["tasks.py:lint()"]
        [PyInvoke] --> |"inv type-check"| ["tasks.py:type_check()"]
        [PyInvoke] --> |"inv marker-coverage"| ["tasks.py:marker_coverage()"]
    end

    subgraph "Automation & CI"
        ["ci.yml"] --> |"Triggers"| ["static-analysis"]
        ["ci.yml"] --> |"Triggers"| ["unit-tests"]
        ["static-analysis"] --> |"Executes"| ["tasks.py:lint()"]
    end

    subgraph "Packaging & Deps"
        ["setup.py"] --> |"Parses"| ["reqs/*.txt"]
        ["setup.py"] --> |"Parses"| ["requirements.txt"]
        ["test_packaging.py"] --> |"Validates"| ["setup.py:get_extras_require()"]
    end

    ["tasks.py:lint()"] --> ["ruff"]
    ["tasks.py:type_check()"] --> ["mypy"]
    ["tasks.py:marker_coverage()"] --> ["pytest"]
```
**Sources:** [.github/workflows/ci.yml:119-150](), [tasks.py:120-146](), [tasks.py:225-245](), [setup.py:48-124](), [tests/test_packaging.py:72-133]()

## CI/CD Pipelines and GitHub Actions
The GX CI/CD system is primarily hosted on GitHub Actions, orchestrated by `ci.yml`. It is designed to provide full test coverage for Open Source Software (OSS) contributions while managing resource-intensive integration tests.

Key components include:
*   **Static Analysis**: Automated linting with `ruff` and type-checking with `mypy` [tasks.py:120-146](), [pyproject.toml:5-33]().
*   **Change Detection**: A `detect-changes` job that identifies if a PR only affects documentation to skip unnecessary compute-heavy tests [.github/workflows/ci.yml:32-58]().
*   **Release Workflows**: Automated tagging and publishing to PyPI using `versioneer` and semantic versioning [.github/workflows/ci.yml:21-30](), [setup.py:8-9]().
*   **Environment Management**: Specialized workflows for Azure Pipelines (SQLAlchemy compatibility) and automated cleanup of ephemeral data sources.

For details, see [CI/CD Pipelines and GitHub Actions](#9.1).

**Sources:** [.github/workflows/ci.yml:1-30](), [pyproject.toml:1-33](), [setup.py:133-143]()

## Test Infrastructure and Backend Matrix
GX maintains a massive test suite that validates compatibility across multiple Python versions (3.10 to 3.13) and a wide array of data backends (Pandas, Spark, and various SQL dialects) [docs/docusaurus/docs/components/_data.jsx:1-5](), [setup.py:156-170]().

The infrastructure relies on:
*   **Pytest Markers**: Tests are categorized using markers like `@pytest.mark.unit`, `@pytest.mark.integration`, and backend-specific tags (e.g., `bigquery`, `snowflake`) to allow selective execution [.github/workflows/ci.yml:146-147](), [tasks.py:218-223]().
*   **Backend Dependencies**: The `reqs/` directory contains segmented requirement files (e.g., `requirements-dev-sqlalchemy.txt`, `requirements-dev-spark.txt`) to support testing isolated environments [reqs/requirements-dev-sqlalchemy.txt](), [reqs/requirements-dev-spark.txt]().
*   **Integration Fixtures**: Standardized fixtures for spinning up Docker-based or cloud-based data assets for validation testing.

For details, see [Test Infrastructure and Backend Matrix](#9.2).

**Sources:** [docs/docusaurus/docs/components/_data.jsx:1-5](), [setup.py:10-11](), [tests/test_packaging.py:14-22](), [tasks.py:218-223]()

## Packaging, Dependencies, and Static Analysis
Packaging is managed via `setup.py` and `pyproject.toml`. GX uses an extensive `extras_require` mapping to allow users to install only the dependencies needed for their specific data sources (e.g., `pip install great_expectations[snowflake]`) [setup.py:48-124]().

**Packaging Integrity Pipeline**
```mermaid
graph LR
    subgraph "Metadata"
        [versioneer] --> ["_version.py"]
        ["deployment_version"] --> ["Package Version"]
    end
    
    subgraph "Dependency Resolution"
        ["requirements.txt"] --> ["install_requires"]
        ["reqs/requirements-dev-*.txt"] --> ["extras_require"]
    end

    ["install_requires"] --> ["setup.py"]
    ["extras_require"] --> ["setup.py"]
    ["Package Version"] --> ["setup.py"]
```
**Sources:** [great_expectations/deployment_version:1](), [setup.py:127-142](), [setup.py:48-75](), [pyproject.toml:1-3]()

Static analysis is enforced via `pre-commit` hooks and `PyInvoke` tasks:
*   **Ruff**: Used for both linting and formatting [.pre-commit-config.yaml:20-26](), [tasks.py:88-107]().
*   **Mypy**: Configured in `pyproject.toml` with strict rules for core modules while allowing gradual typing for legacy areas [pyproject.toml:5-33]().
*   **Packaging Tests**: `tests/test_packaging.py` ensures that `requirements.txt` remains a subset of `requirements-dev.txt` and that no circular dependencies are introduced [tests/test_packaging.py:72-133]().

For details, see [Packaging, Dependencies, and Static Analysis](#9.3).

**Sources:** [pyproject.toml:5-52](), [tasks.py:50-75](), [.pre-commit-config.yaml:1-32](), [tests/test_packaging.py:72-133]()

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.github/DISCUSSION_TEMPLATE/request-for-comment.yml](.github/DISCUSSION_TEMPLATE/request-for-comment.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/LABELS.md](.github/LABELS.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [AGENTS.md](AGENTS.md)
- [CLA.md](CLA.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CODE.md](CONTRIBUTING_CODE.md)
- [CONTRIBUTING_WORKFLOWS.md](CONTRIBUTING_WORKFLOWS.md)
- [README.md](README.md)
- [ci/checks/check_repo_root_size.sh](ci/checks/check_repo_root_size.sh)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/core/introduction/community_resources.md](docs/docusaurus/docs/core/introduction/community_resources.md)
- [docs/docusaurus/docs/core/introduction/try_gx.md](docs/docusaurus/docs/core/introduction/try_gx.md)
- [docs/docusaurus/docs/gx_welcome.md](docs/docusaurus/docs/gx_welcome.md)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/delivery.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/delivery.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/gx_in_your_data_pipeline_lp.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/gx_in_your_data_pipeline_lp.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/ingestion.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/ingestion.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/transformation.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/transformation.md)
- [docs/docusaurus/docs/reference/learn/reference_overview.md](docs/docusaurus/docs/reference/learn/reference_overview.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [great_expectations/__init__.py](great_expectations/__init__.py)
- [great_expectations/data_context/__init__.py](great_expectations/data_context/__init__.py)
- [great_expectations/data_context/data_context/__init__.py](great_expectations/data_context/data_context/__init__.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)

</details>



GX Core is a Python-based library designed for data quality, enabling data teams to treat their data like software through unit testing, documentation, and automated validation. It provides a common language for expressing data quality requirements and automates the generation of human-readable documentation from validation results.

The project follows Semantic Versioning 2.0.0 [docs/docusaurus/docs/oss/changelog.md:9-9]() and supports Python versions `3.10` through `3.13` [docs/docusaurus/docs/components/_data.jsx:3-4]().

## Key Concepts

The GX ecosystem is built around four primary abstractions that define the lifecycle of data quality:

| Concept | Description | Code Entity |
| :--- | :--- | :--- |
| **Expectations** | Declarative unit tests for your data (e.g., "this column must not be null"). | `Expectation` |
| **Validations** | The process of running Expectations against a specific Batch of data. | `ValidationDefinition` |
| **Data Docs** | Automatically generated HTML reports of validation results. | `SiteBuilder` |
| **Data Context** | The central entry point that manages project configuration and state. | `AbstractDataContext` |

Sources: [README.md:18-22](), [great_expectations/data_context/data_context/__init__.py:1-9]()

## Public API Surface

The public API is designed to be expressive and simple, primarily accessed through the top-level `gx` namespace.

### Entry Point: `gx.get_context`
The `get_context()` function is the primary entry point for all GX operations [great_expectations/__init__.py:18-18](). It returns a Data Context (either `FileDataContext`, `EphemeralDataContext`, or `CloudDataContext`) which manages the lifecycle of all other objects [great_expectations/data_context/data_context/__init__.py:1-9]().

### Core Workflow Entities
*   **`ExpectationSuite`**: A collection of Expectations grouped together for a specific data asset [great_expectations/__init__.py:20-20]().
*   **`ValidationDefinition`**: A persistent object that pairs a `BatchDefinition` with an `ExpectationSuite` to define what should be validated [great_expectations/__init__.py:23-23]().
*   **`Checkpoint`**: An orchestrator that runs one or more `ValidationDefinitions` and triggers actions (like sending Slack notifications or updating Data Docs) based on the results [great_expectations/__init__.py:19-19]().

### Natural Language to Code Mapping
The following diagram maps high-level data quality concepts to their specific implementations within the `great_expectations` package.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Unit Test for Data'"]
        B["'Group of Tests'"]
        C["'Connection to Data'"]
        D["'Validation Run'"]
    end

    subgraph "Code Entity Space"
        A --> E["Expectation"]
        B --> F["ExpectationSuite"]
        C --> G["Datasource"]
        D --> H["Checkpoint"]
    end

    E -- "defined in" --> E_FILE["great_expectations/expectations/"]
    F -- "defined in" --> F_FILE["great_expectations/core/expectation_suite.py"]
    H -- "defined in" --> H_FILE["great_expectations/checkpoint/checkpoint.py"]
```
Sources: [great_expectations/__init__.py:11-32](), [great_expectations/data_context/data_context/context_factory.py:18-18]()

## Major Subsystems Relationship

GX Core operates by connecting to a data source, defining what "good" data looks like, and executing those checks via an execution engine.

**Subsystem Interaction Diagram**
```mermaid
graph LR
    subgraph "Configuration & State"
        CTX["gx.get_context()"]
    end

    subgraph "Data Connectivity"
        DS["Datasource"] --> BD["BatchDefinition"]
    end

    subgraph "Logic"
        ES["ExpectationSuite"] --> VD["ValidationDefinition"]
    end

    subgraph "Execution"
        CP["Checkpoint"] --> EE["ExecutionEngine"]
        EE --> RES["ValidationResult"]
    end

    CTX --> DS
    CTX --> ES
    BD --> VD
    ES --> VD
    VD --> CP
```
Sources: [great_expectations/__init__.py:18-32](), [README.md:40-46]()

## Getting Started
To begin using GX Core, you must install the package via `pip` and initialize a Data Context.
For details, see [Getting Started & Installation](#1.1).

## Contributing
GX welcomes community contributions. Contributors are required to sign a Contributor License Agreement (CLA) [CONTRIBUTING.md:63-66]() and follow the defined Ruff and Mypy standards [CONTRIBUTING.md:8-9]().
For details, see [Contributing to GX Core](#1.2).

Sources: [README.md:35-46](), [CONTRIBUTING.md:1-17]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.github/DISCUSSION_TEMPLATE/request-for-comment.yml](.github/DISCUSSION_TEMPLATE/request-for-comment.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/LABELS.md](.github/LABELS.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [AGENTS.md](AGENTS.md)
- [CLA.md](CLA.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CODE.md](CONTRIBUTING_CODE.md)
- [CONTRIBUTING_WORKFLOWS.md](CONTRIBUTING_WORKFLOWS.md)
- [README.md](README.md)
- [assets/docker/clickhouse/docker-compose.yml](assets/docker/clickhouse/docker-compose.yml)
- [assets/docker/databricks/docker-compose.yml](assets/docker/databricks/docker-compose.yml)
- [assets/docker/linkchecker/docker-compose.yml](assets/docker/linkchecker/docker-compose.yml)
- [assets/docker/mssql/README.md](assets/docker/mssql/README.md)
- [assets/docker/mssql/docker-compose.yml](assets/docker/mssql/docker-compose.yml)
- [assets/docker/mysql/docker-compose.yml](assets/docker/mysql/docker-compose.yml)
- [assets/docker/postgresql/docker-compose.yml](assets/docker/postgresql/docker-compose.yml)
- [assets/docker/readthedocs/docker-compose.yml](assets/docker/readthedocs/docker-compose.yml)
- [assets/docker/spark/docker-compose.yml](assets/docker/spark/docker-compose.yml)
- [assets/docker/trino/docker-compose.yml](assets/docker/trino/docker-compose.yml)
- [ci/checks/check_repo_root_size.sh](ci/checks/check_repo_root_size.sh)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/core/configure_project_settings/configure_credentials/configure_credentials.md](docs/docusaurus/docs/core/configure_project_settings/configure_credentials/configure_credentials.md)
- [docs/docusaurus/docs/core/connect_to_data/configure_credentials/_configure_credentials.md](docs/docusaurus/docs/core/connect_to_data/configure_credentials/_configure_credentials.md)
- [docs/docusaurus/docs/core/connect_to_data/configure_credentials/_connection_string.md](docs/docusaurus/docs/core/connect_to_data/configure_credentials/_connection_string.md)
- [docs/docusaurus/docs/core/connect_to_data/configure_credentials/_connection_string_reference_table.mdx](docs/docusaurus/docs/core/connect_to_data/configure_credentials/_connection_string_reference_table.mdx)
- [docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/_create_a_data_source.md](docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/_create_a_data_source.md)
- [docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/_datasource_method_reference_table.md](docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/_datasource_method_reference_table.md)
- [docs/docusaurus/docs/core/connect_to_data/sql_data/sql_data.md](docs/docusaurus/docs/core/connect_to_data/sql_data/sql_data.md)
- [docs/docusaurus/docs/core/introduction/community_resources.md](docs/docusaurus/docs/core/introduction/community_resources.md)
- [docs/docusaurus/docs/core/set_up_a_gx_environment/install_python.md](docs/docusaurus/docs/core/set_up_a_gx_environment/install_python.md)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)

</details>



This page covers the initial setup and configuration required to begin using Great Expectations (GX) Core. It details the system requirements, installation procedures, and the initialization of a GX project using the public API.

## System Requirements and Compatibility

GX Core is a Python-based library designed to integrate with various data backends.

### Supported Python Versions
GX Core officially supports the following Python versions:
*   **Minimum:** 3.10 [docs/docusaurus/docs/components/_data.jsx:3-3]()
*   **Maximum:** 3.13 [docs/docusaurus/docs/components/_data.jsx:4-4]()

Experimental support for Python `3.14+` can be enabled by setting the `GX_PYTHON_EXPERIMENTAL` environment variable during installation [README.md:26-27]().

### Integration Support
GX supports a wide range of data sources, including:
*   **SQL Databases:** PostgreSQL, MySQL, SQLite, Snowflake, BigQuery, Redshift, MSSQL, and Databricks SQL.
*   **File Systems:** Local filesystem, S3, GCS, and Azure Blob Storage.
*   **Execution Engines:** Pandas, SQLAlchemy, and Spark (including Spark 4 support as of version 1.19.0) [docs/docusaurus/docs/oss/changelog.md:58-58]().

## Installation

GX recommends deploying GX Core within a **virtual environment** (e.g., `venv`, `conda`, or `poetry`) to prevent dependency conflicts [README.md:33-33]().

### Standard Installation
To install the latest stable version of GX Core via `pip`:

```bash
pip install great_expectations
```
[README.md:38-38]()

### Versioning Policy
GX Core follows **Semantic Versioning 2.0.0**. Minor releases may include deprecations of public functionality, which are documented and maintained for at least one minor release cycle before removal in a major version [docs/docusaurus/docs/oss/changelog.md:9-17](). The current deployment version is tracked in the repository root [great_expectations/deployment_version:1-1]().

## Initializing a GX Project

The entry point for any GX workflow is the `DataContext`. The `DataContext` manages project configurations, storage for Expectations, and validation results.

### The `gx.get_context()` Factory
The simplest way to start is by calling `gx.get_context()`. This function serves as a factory that returns the appropriate `DataContext` implementation based on the environment.

```python
import great_expectations as gx

# Initializes a DataContext
context = gx.get_context()
```
[README.md:43-46]()

### Context Modes
1.  **EphemeralDataContext:** Created when `gx.get_context()` is called in a directory without a pre-existing configuration. It exists only in memory and is ideal for interactive exploration or CI/CD pipelines where persistence isn't required.
2.  **FileDataContext:** Created when a `great_expectations.yml` file or a `gx/` directory structure exists. This mode persists configurations to the local filesystem.

### Project Directory Structure
When a project is initialized in a persistent mode, GX creates a `gx/` (formerly `great_expectations/`) directory. The standard structure includes:

| Component | Description |
| :--- | :--- |
| `great_expectations.yml` | The primary configuration file for the Data Context. |
| `expectations/` | Stores Expectation Suites in JSON format. |
| `checkpoints/` | Stores Checkpoint configurations. |
| `uncommitted/` | Contains files that should not be version controlled (e.g., local Data Docs, validaton results). |
| `plugins/` | Custom code for user-defined Expectations or Actions. |

## Quickstart Workflow

The standard technical workflow for validating data involves four primary entities:

1.  **Datasource:** Defines how to connect to data (e.g., a SQL database or S3 bucket).
2.  **Expectation Suite:** A collection of Expectations (assertions) about the data.
3.  **Validation Definition:** Pairs a specific Batch of data with an Expectation Suite.
4.  **Checkpoint:** Orchestrates the execution of one or more Validation Definitions and triggers Actions (like updating Data Docs).

### Data Flow Diagram: Initialization to Validation

The following diagram illustrates the relationship between the Natural Language concepts and the specific Code Entities used during project startup.

Title: GX Core Initialization and Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Setup["Environment Setup"]
        Init["Initialize Project"]
        Conn["Connect to Data"]
        Define["Define Rules"]
        Run["Run Validation"]
    end

    subgraph "Code Entity Space"
        PIP["pip install great_expectations"]
        GetCtx["gx.get_context()"]
        Ctx["AbstractDataContext"]
        DS["Datasource / DataAsset"]
        Suite["ExpectationSuite"]
        VD["ValidationDefinition"]
        CP["Checkpoint"]
    end

    Setup -.-> PIP
    Init -.-> GetCtx
    GetCtx --> Ctx
    Conn -.-> DS
    Define -.-> Suite
    Run -.-> CP

    Ctx --> DS
    Ctx --> Suite
    DS --> VD
    Suite --> VD
    VD --> CP
    CP -->|execute| Result["CheckpointResult"]
```

**Sources:**
*   `README.md:31-47` (Installation and `get_context`)
*   `docs/docusaurus/docs/core/introduction/introduction.md` (Workflow overview)
*   `great_expectations/deployment_version:1-1` (Version tracking)

## Development Environment (For Contributors)
If you are installing GX to contribute to the source code rather than just using the library, additional setup is required. This involves cloning the repository and installing development dependencies.

```bash
git clone https://github.com/great-expectations/great_expectations.git
cd great_expectations
pip install -e ".[dev]"
```
[CONTRIBUTING.md:40-42]()

Contributors must also sign the **Contributor License Agreement (CLA)** before PRs can be merged [CONTRIBUTING.md:113-117](). The project uses `ruff` for linting and formatting [README.md:10-10]().

**Sources:**
*   `CONTRIBUTING.md:1-71`
*   `DEVELOPMENT.md` (referenced via `CONTRIBUTING_CODE.md:10-15`)
*   `.github/pull_request_template.md:6-9` (Linting and CI requirements)

---

# Page: Contributing to GX Core

# Contributing to GX Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/DISCUSSION_TEMPLATE/request-for-comment.yml](.github/DISCUSSION_TEMPLATE/request-for-comment.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/LABELS.md](.github/LABELS.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLA.md](CLA.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CODE.md](CONTRIBUTING_CODE.md)
- [CONTRIBUTING_WORKFLOWS.md](CONTRIBUTING_WORKFLOWS.md)
- [README.md](README.md)
- [ci/checks/check_repo_root_size.sh](ci/checks/check_repo_root_size.sh)
- [contrib/cli/requirements.txt](contrib/cli/requirements.txt)
- [contrib/ruff.toml](contrib/ruff.toml)
- [docs/docusaurus/docs/core/introduction/community_resources.md](docs/docusaurus/docs/core/introduction/community_resources.md)
- [pyproject.toml](pyproject.toml)
- [reqs/requirements-dev-contrib.txt](reqs/requirements-dev-contrib.txt)
- [reqs/requirements-dev-gx-redshift.txt](reqs/requirements-dev-gx-redshift.txt)
- [reqs/requirements-dev-lite.txt](reqs/requirements-dev-lite.txt)
- [reqs/requirements-dev-sqlalchemy.txt](reqs/requirements-dev-sqlalchemy.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tasks.py](tasks.py)
- [tests/integration/data_sources_and_expectations/test_schemas.py](tests/integration/data_sources_and_expectations/test_schemas.py)
- [tests/ruff.toml](tests/ruff.toml)
- [tests/test_packaging.py](tests/test_packaging.py)

</details>



This page provides a technical guide for developers contributing to the Great Expectations (GX) Core codebase. It covers the environment setup, static analysis tools, pull request (PR) workflows, and specific code conventions like the `@public_api` decorator.

## Developer Tooling and Code Style

GX Core enforces strict code quality standards using a suite of static analysis tools managed primarily through `PyInvoke` tasks and `pre-commit` hooks.

### Static Analysis Stack
The project uses the following tools to maintain code health:
*   **Ruff**: Used for both linting and code formatting. It replaces several previous tools (like Flake8, Black, and isort) for faster execution. Configuration is defined in `pyproject.toml` [[pyproject.toml:196-413]()] and specific overrides exist for `tests/` [[tests/ruff.toml:1-5]()] and `contrib/` [[contrib/ruff.toml:1-2]()] directories.
*   **Mypy**: Performs static type checking. The project is incrementally adopting strict typing. Modules excluded from type checking are listed in the `tool.mypy` section of `pyproject.toml` [[pyproject.toml:34-194]()].
*   **PyInvoke**: A task runner used to execute common developer commands. Available tasks include `lint`, `fmt`, `type-check`, and `sort` [[tasks.py:50-264]()].

### The PyInvoke Workflow
Contributors should use the following `invoke` (or `inv`) commands locally:

| Command | Description |
| :--- | :--- |
| `inv fmt` | Runs `ruff format` and sorts imports [[tasks.py:78-108]()]. |
| `inv lint` | Runs `ruff check` to find linting violations [[tasks.py:110-147]()]. |
| `inv fix` | Automatically fixes safe and unsafe lint violations [[tasks.py:149-159]()]. |
| `inv type-check` | Runs `mypy` on the codebase [[tasks.py:225-264]()]. |

### Pre-commit Hooks
The project uses `pre-commit` to ensure code meets standards before being committed. The configuration includes AST checks, JSON/YAML validation, and `ruff` integration [[.pre-commit-config.yaml:1-39]()]. It also prevents direct commits to `develop` and `main` branches [[.pre-commit-config.yaml:16-17]()].

**Sources:**
*   [tasks.py:50-264]()
*   [pyproject.toml:5-413]()
*   [.pre-commit-config.yaml:1-39]()
*   [reqs/requirements-dev-contrib.txt:3-6]()

---

## PR Workflow and Branch Strategy

GX follows a structured workflow for contributions to ensure stability and legal compliance.

### Branching Strategy
*   **develop**: The primary integration branch. All PRs should target `develop` unless they are critical hotfixes for a release.
*   **main**: Represents the latest stable release.
*   **Feature Branches**: Contributors should create branches from `develop` for their changes.

### Pull Request Requirements
1.  **Contributor License Agreement (CLA)**: All contributors must sign the GX CLA before a PR can be merged. This is automated via a GitHub check [[.clabot:1-5]()].
2.  **CI Pipeline**: Every PR triggers the `ci.yml` workflow, which includes `static-analysis`, `unit-tests`, and `docs-snippets` verification [[.github/workflows/ci.yml:1-151]()].
3.  **Permission Check**: PRs from forks require a maintainer with write permissions to approve the execution of CI jobs for security reasons [[.github/workflows/ci.yml:59-112]()].

### PR Lifecycle Diagram

The following diagram illustrates the transition from local development to the integrated codebase.

**PR Data Flow: Local to Develop**
```mermaid
graph TD
    subgraph "Natural Language / Local Space"
        DEV["Contributor Code Change"]
        CMT["git commit -m '...'"]
        PRE["pre-commit hooks"]
    end

    subgraph "Code Entity Space (GitHub / CI)"
        PR["Pull Request (Target: develop)"]
        CLA["CLA Check (.clabot)"]
        SA["static-analysis (tasks.py: lint/type-check)"]
        UT["unit-tests (pytest)"]
        DS["docs-snippets (examples_under_test.py)"]
        MRG["Merge to 'develop' branch"]
    end

    DEV --> CMT
    CMT --> PRE
    PRE --> PR
    PR --> CLA
    CLA --> SA
    SA --> UT
    UT --> DS
    DS --> MRG
```

**Sources:**
*   [.github/workflows/ci.yml:1-151]()
*   [.pre-commit-config.yaml:16-17]()
*   [CONTRIBUTING.md:1-50]()

---

## Public API Governance

GX uses a formal system to define which parts of the codebase are considered stable and supported for end-users.

### The `@public_api` Decorator
Functions and classes intended for end-user consumption are marked with the `@public_api` decorator. This decorator serves two purposes:
1.  **Documentation**: It signals to the Sphinx documentation builder that this entity should be included in the API Reference [[tasks.py:27-28]()].
2.  **Stability**: It indicates a commitment to semantic versioning and backward compatibility.

### Public API Reporting
The project includes tools to track the health of the public API:
*   `public_api_report.py`: Generates a report of all decorated entities.
*   `check_public_api_docstrings.py`: Ensures that all public API entities have valid docstrings [[tasks.py:27-28]()].
*   `invoke docstrings`: A developer task to run these checks locally [[tasks.py:194-216]()].

**API Governance Components**
```mermaid
graph LR
    subgraph "Source Code"
        CODE["Class/Function Definition"]
        DEC["@public_api Decorator"]
    end

    subgraph "Governance Tools"
        RPT["public_api_report.py"]
        CHK["check_public_api_docstrings.py"]
        SPH["SphinxInvokeDocsBuilder"]
    end

    subgraph "Output"
        DOCS["API Reference Documentation"]
        HEALTH["Public API Health Report"]
    end

    CODE --> DEC
    DEC --> RPT
    DEC --> CHK
    DEC --> SPH
    SPH --> DOCS
    RPT --> HEALTH
    CHK --> HEALTH
```

**Sources:**
*   [tasks.py:27-28]()
*   [tasks.py:194-216]()

---

## Dependency Management

GX manages dependencies through segmented requirement files located in the `reqs/` directory.

### Requirement Segments
*   **`requirements.txt`**: Core dependencies required for the base installation [[requirements.txt:1-23]()].
*   **`reqs/requirements-dev-contrib.txt`**: Tools for contributors (Ruff, Mypy, Invoke) [[reqs/requirements-dev-contrib.txt:1-8]()].
*   **`reqs/requirements-dev-lite.txt`**: Basic testing requirements (Pytest, Coverage, SQLAlchemy) [[reqs/requirements-dev-lite.txt:1-23]()].
*   **Backend Extras**: Specific files like `requirements-dev-spark.txt` or `requirements-dev-sqlalchemy.txt` for backend-specific testing [[setup.py:57-75]()].

### Packaging Integrity
The `tests/test_packaging.py` file contains tests to ensure that the relationship between these files remains consistent (e.g., `requirements.txt` must be a subset of `requirements-dev.txt`) [[tests/test_packaging.py:72-160]()].

**Sources:**
*   [requirements.txt:1-23]()
*   [setup.py:48-124]()
*   [tests/test_packaging.py:72-160]()
*   [reqs/requirements-dev-contrib.txt:1-8]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/util.py](great_expectations/util.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)

</details>



The Great Expectations (GX) core architecture is designed around a decoupled, modular system that separates object configuration from persistence and execution. At the center is the `DataContext`, which orchestrates the lifecycle of major entities like `ExpectationSuite`, `BatchDefinition`, `ValidationDefinition`, and `Checkpoint`.

### System Overview Diagram
The following diagram illustrates the relationship between the user-facing API, the management factories, and the underlying persistence layer.

```mermaid
graph TD
    subgraph "Public API Space"
        User["User Script"]
        GX_CTX["gx.get_context()"]
    end

    subgraph "Management Layer (Code Entity Space)"
        DC["AbstractDataContext"]
        PM["ProjectManager"]
        
        subgraph "Factories"
            SF["SuiteFactory"]
            CF["CheckpointFactory"]
            VDF["ValidationDefinitionFactory"]
        end
    end

    subgraph "Persistence Layer"
        Store["Store (e.g., ExpectationsStore)"]
        SB["StoreBackend (e.g., TupleFilesystemStoreBackend)"]
        Config["great_expectations.yml"]
    end

    User --> GX_CTX
    GX_CTX --> PM
    PM --> DC
    DC --> SF & CF & VDF
    SF --> Store
    Store --> SB
    SB --> Config
```
**Sources:** [great_expectations/data_context/data_context/abstract_data_context.py:135-177](), [great_expectations/data_context/data_context/context_factory.py:43-44](), [great_expectations/data_context/store/store.py:62-73]()

---

### DataContext: The Central Hub
The `AbstractDataContext` is the primary entry point for managing a GX project. It handles the initialization of configurations, variable substitution, and provides access to factories for CRUD operations.

*   **Modes**: GX supports different modes including `FileDataContext` (filesystem-backed) and `EphemeralDataContext` (in-memory).
*   **Lifecycle**: Contexts are typically instantiated via `gx.get_context()`, which uses a `ProjectManager` to manage the singleton instance.

For details, see [DataContext: Modes and Lifecycle](#2.1).

**Sources:** [great_expectations/data_context/data_context/abstract_data_context.py:191-213](), [great_expectations/data_context/data_context/file_data_context.py:16-18](), [great_expectations/data_context/data_context/ephemeral_data_context.py:68-70]()

---

### Store and Persistence Layer
GX uses a specialized `Store` pattern to decouple how objects are represented in memory from how they are persisted.

| Component | Responsibility |
| :--- | :--- |
| **Store** | Handles serialization/deserialization (e.g., `ExpectationsStore`, `CheckpointStore`). |
| **StoreBackend** | Manages the actual I/O (e.g., `TupleFilesystemStoreBackend`, `InMemoryStoreBackend`). |
| **Identifier** | Strongly typed keys used to locate objects (e.g., `ExpectationSuiteIdentifier`). |

For details, see [Store and Persistence Layer](#2.2).

**Sources:** [great_expectations/data_context/store/store.py:62-102](), [great_expectations/data_context/store/store_backend.py:20-30]()

---

### Configuration and Variable Substitution
The configuration system allows GX to remain portable across environments. It uses `DataContextConfig` to define the project structure and supports dynamic variable substitution using `${VAR}` syntax.

*   **Config Providers**: The `_ConfigurationProvider` aggregates variables from environment variables, `config_variables.yml`, and runtime overrides.
*   **Marshmallow Integration**: Configurations are validated and serialized using Marshmallow schemas (e.g., `dataContextConfigSchema`).

For details, see [Configuration System and Variable Substitution](#2.3).

**Sources:** [great_expectations/data_context/types/base.py:87-121](), [great_expectations/data_context/data_context/abstract_data_context.py:47-52](), [great_expectations/data_context/types/base.py:66-69]()

---

### Factory Pattern for CRUD Objects
Modern GX (v1.0+) utilizes a Factory pattern to manage the lifecycle of top-level objects. These factories (`SuiteFactory`, `CheckpointFactory`, etc.) provide a consistent API for `add()`, `get()`, `delete()`, and `list()`.

```mermaid
sequenceDiagram
    participant U as User
    participant F as SuiteFactory
    participant S as ExpectationsStore
    participant B as StoreBackend

    U->>F: add(ExpectationSuite)
    F->>F: is_fresh() check
    F->>S: add_expectation(suite)
    S->>B: set(key, value)
    B-->>U: Saved Object
```

*   **Freshness**: The `is_fresh()` check ensures that an object being saved does not conflict with unsaved changes in its dependencies (e.g., a Checkpoint referencing an unsaved Suite).
*   **Identifiers**: Objects are serialized using `identifier_bundle()` which captures the name and unique ID for store operations.

For details, see [Factory Pattern and CRUD Objects](#2.4).

**Sources:** [great_expectations/core/factory.py:54-58](), [great_expectations/checkpoint/checkpoint.py:130-132](), [great_expectations/core/expectation_suite.py:109-110]()

---

# Page: DataContext: Modes and Lifecycle

# DataContext: Modes and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/gx_cloud_store_backend.py](great_expectations/data_context/store/gx_cloud_store_backend.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/data_context/templates.py](great_expectations/data_context/templates.py)
- [great_expectations/data_context/util.py](great_expectations/data_context/util.py)
- [great_expectations/datasource/fluent/sources.py](great_expectations/datasource/fluent/sources.py)
- [great_expectations/util.py](great_expectations/util.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/data_context/conftest.py](tests/data_context/conftest.py)
- [tests/data_context/test_configuration_storage.py](tests/data_context/test_configuration_storage.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_config_variables.py](tests/data_context/test_data_context_config_variables.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_data_context_store_configs.py](tests/data_context/test_data_context_store_configs.py)
- [tests/data_context/test_data_context_utils.py](tests/data_context/test_data_context_utils.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/datasource/fluent/conftest.py](tests/datasource/fluent/conftest.py)
- [tests/datasource/fluent/test_contexts.py](tests/datasource/fluent/test_contexts.py)
- [tests/datasource/fluent/test_metadatasource.py](tests/datasource/fluent/test_metadatasource.py)
- [tests/datasource/fluent/test_viral_snippets.py](tests/datasource/fluent/test_viral_snippets.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/test_fixtures/great_expectations_basic.yml](tests/test_fixtures/great_expectations_basic.yml)
- [tests/test_fixtures/great_expectations_basic_with_variables.yml](tests/test_fixtures/great_expectations_basic_with_variables.yml)
- [tests/test_fixtures/great_expectations_basic_without_config_variables_filepath.yml](tests/test_fixtures/great_expectations_basic_without_config_variables_filepath.yml)
- [tests/test_fixtures/great_expectations_titanic.yml](tests/test_fixtures/great_expectations_titanic.yml)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The `DataContext` is the primary entry point for the Great Expectations (GX) SDK. it manages the lifecycle and configuration of all major components, including Datasources, Expectation Suites, Checkpoints, and Validation Definitions. It serves as the central orchestration layer that connects the persistence layer (Stores) to the execution layer.

## DataContext Hierarchy and Implementation

GX provides several specialized `DataContext` implementations derived from the `AbstractDataContext` base class. These implementations differ primarily in how they handle configuration persistence and where they store metadata.

### Class Structure

| Class | Purpose | Persistence |
| :--- | :--- | :--- |
| `AbstractDataContext` | Base class defining the shared CRUD interface for GX objects. | Abstract |
| `EphemeralDataContext` | In-memory context for interactive sessions or temporary pipelines. | None (In-memory) |
| `SerializableDataContext` | Intermediate base class for contexts that can be serialized to a configuration format. | Varies |
| `FileDataContext` | The standard filesystem-based context managed via a `great_expectations.yml` file. | Filesystem |
| `CloudDataContext` | **Deprecated.** Previously used for GX Cloud connectivity. Now raises `GreatExpectationsError`. | GX Cloud (Defunct) |

**Sources:**
- `great_expectations/data_context/data_context/abstract_data_context.py:135-177`
- `great_expectations/data_context/data_context/file_data_context.py:48-60`
- `great_expectations/data_context/data_context/cloud_data_context.py:57-64`

### DataContext Inheritance and Relationships

This diagram maps the logical context modes to their corresponding Python entities.

```mermaid
classDiagram
    class AbstractDataContext {
        <<abstract>>
        +_init_variables()
        +_init_config_provider()
        +add_store()
        +add_datasource()
    }
    class EphemeralDataContext {
        +mode: "ephemeral"
    }
    class SerializableDataContext {
        <<abstract>>
        +_save_project_config()
    }
    class FileDataContext {
        +GX_DIR: "great_expectations"
        +GX_YML: "great_expectations.yml"
        +mode: "file"
    }
    class CloudDataContext {
        <<deprecated>>
    }

    AbstractDataContext <|-- EphemeralDataContext
    AbstractDataContext <|-- SerializableDataContext
    SerializableDataContext <|-- FileDataContext
    SerializableDataContext <|-- CloudDataContext
```

**Sources:**
- `great_expectations/data_context/data_context/abstract_data_context.py:135-135`
- `great_expectations/data_context/data_context/ephemeral_data_context.py`
- `great_expectations/data_context/data_context/file_data_context.py:48-48`
- `great_expectations/data_context/data_context/cloud_data_context.py:57-57`

---

## The `gx.get_context()` Factory

The standard way to obtain a context is through the `gx.get_context()` method. This factory function abstracts the instantiation logic and determines the appropriate `DataContext` type based on the provided arguments and environment variables.

### Initialization Logic
1. **Explicit Mode:** If `mode="file"` or `mode="ephemeral"` is passed, that specific type is initialized.
2. **Environment Discovery:** The factory checks for `GX_HOME` or the presence of a `great_expectations/` directory in the current or parent paths using `FileDataContext.find_context_root_dir()`.
3. **Cloud Check:** It evaluates if GX Cloud environment variables (like `GX_CLOUD_ACCESS_TOKEN`) are set. Note that `CloudDataContext` now raises a shutdown error.
4. **Fallback:** If no configuration is found, it returns an `EphemeralDataContext`.

**Sources:**
- `great_expectations/data_context/data_context/context_factory.py`
- `great_expectations/data_context/data_context/file_data_context.py:149-174`
- `great_expectations/data_context/data_context/cloud_data_context.py:107-145`

---

## Project Scaffolding and `great_expectations.yml`

The `FileDataContext` relies on a specific directory structure and a central YAML configuration file. When a new project is initialized, GX scaffolds the following:

### Directory Structure
- `great_expectations/`
    - `great_expectations.yml`: Main configuration file.
    - `expectations/`: Default store for Expectation Suite JSON files.
    - `checkpoints/`: Default store for Checkpoint configurations.
    - `plugins/`: Custom extension code.
    - `uncommitted/`: Contains artifacts not intended for version control.
        - `config_variables.yml`: Sensitive credentials and environment-specific variables.
        - `data_docs/`: Generated HTML documentation.
        - `validations/`: Validation Result JSON files.

### Configuration Template
The `great_expectations.yml` file is generated from a template that defines default `stores` and `data_docs_sites`. It uses `DataContextConfigDefaults` to populate standard backend paths.

**Sources:**
- `great_expectations/data_context/templates.py:35-131`
- `great_expectations/data_context/data_context/file_data_context.py:55-57`
- `tests/data_context/test_data_context.py:148-174`

---

## ProjectManager and Global State

GX utilizes a `ProjectManager` singleton to maintain state across the application lifecycle. This is primarily used by the `gx.get_context()` factory to ensure that if a context has already been initialized in the current process, it can be retrieved efficiently.

### Data Flow: Context Retrieval

The following diagram illustrates the flow of `gx.get_context()` and its interaction with the `ProjectManager` and the filesystem.

```mermaid
sequenceDiagram
    participant User
    participant Factory as "gx.get_context()"
    participant PM as "ProjectManager"
    participant FDC as "FileDataContext"
    participant FS as "Filesystem (great_expectations.yml)"

    User->>Factory: get_context(project_root_dir=path)
    Factory->>PM: get_cached_context(path)
    alt Context Not Cached
        Factory->>FS: find_context_root_dir()
        FS-->>Factory: context_root_dir
        Factory->>FDC: __init__(context_root_dir)
        FDC->>FS: load YAML config
        FDC-->>Factory: context_instance
        Factory->>PM: set_cached_context(context_instance)
    else Context Cached
        PM-->>Factory: cached_instance
    end
    Factory-->>User: context_instance
```

**Sources:**
- `great_expectations/data_context/data_context/context_factory.py`
- `tests/conftest.py:42-44`
- `tests/data_context/test_project_manager.py`

---

## Configuration Provider and Variable Substitution

The `AbstractDataContext` initializes a `_ConfigurationProvider` to handle variable substitution within the configuration files. This allows users to use syntax like `${MY_VAR}` or `$MY_VAR` in their YAML files.

### Precedence Order
1. **Runtime Environment:** Variables passed directly to the `DataContext` constructor.
2. **Environment Variables:** System environment variables.
3. **Config Variables File:** Values defined in `uncommitted/config_variables.yml`.

The substitution logic is handled by `parse_substitution_variable` and the `ConfigSubstitutor`.

**Sources:**
- `great_expectations/data_context/data_context/abstract_data_context.py:210-213`
- `great_expectations/data_context/util.py:135-156`
- `great_expectations/data_context/templates.py:49-67`

---

## Lifecycle and CRUD Operations

The `DataContext` provides a unified API for managing the lifecycle of GX objects. Internally, these methods delegate to specific `Store` instances (e.g., `ExpectationsStore`, `CheckpointStore`).

### Key CRUD Methods in `AbstractDataContext`
- `add_datasource()`: Registers a new datasource and persists its configuration.
- `add_or_update_expectation_suite()`: Saves a suite to the `expectations_store`.
- `add_or_update_checkpoint()`: Saves a checkpoint to the `checkpoint_store`.
- `add_or_update_validation_definition()`: Persists a validation definition.

These methods often utilize the `instantiate_class_from_config` utility to build objects from their stored configurations using `module_name` and `class_name` identifiers.

**Sources:**
- `great_expectations/data_context/data_context/abstract_data_context.py:141-177`
- `great_expectations/data_context/util.py:34-104`
- `tests/data_context/test_data_context.py:96-110`

---

# Page: Store and Persistence Layer

# Store and Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/gx_cloud_store_backend.py](great_expectations/data_context/store/gx_cloud_store_backend.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/data_context/store/validation_definition_store.py](great_expectations/data_context/store/validation_definition_store.py)
- [great_expectations/data_context/store/validation_results_store.py](great_expectations/data_context/store/validation_results_store.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/datasource/fluent/sources.py](great_expectations/datasource/fluent/sources.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [tests/checkpoint/conftest.py](tests/checkpoint/conftest.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/store/test_v1_checkpoint_store.py](tests/data_context/store/test_v1_checkpoint_store.py)
- [tests/data_context/store/test_validation_definition_store.py](tests/data_context/store/test_validation_definition_store.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/datasource/fluent/conftest.py](tests/datasource/fluent/conftest.py)
- [tests/datasource/fluent/test_contexts.py](tests/datasource/fluent/test_contexts.py)
- [tests/datasource/fluent/test_metadatasource.py](tests/datasource/fluent/test_metadatasource.py)
- [tests/datasource/fluent/test_viral_snippets.py](tests/datasource/fluent/test_viral_snippets.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)

</details>



The Store and Persistence layer is the foundational subsystem in Great Expectations (GX) responsible for the lifecycle of GX objects. It abstracts the complexities of different storage mediums (Local Filesystem, S3, Azure, GCS, InMemory, or GX Cloud) behind a unified API. This allows the `DataContext` and various Factory classes to perform CRUD operations on `ExpectationSuites`, `Checkpoints`, `ValidationDefinitions`, and `ValidationResults` without needing to know the underlying storage implementation.

## Architecture Overview

The persistence layer follows a two-tier architectural pattern:
1.  **Store (Frontend):** High-level classes (e.g., `ExpectationsStore`, `CheckpointStore`) that handle domain-specific logic, serialization, and validation.
2.  **StoreBackend (Backend):** Low-level classes (e.g., `TupleFilesystemStoreBackend`, `GXCloudStoreBackend`) that handle the physical I/O operations and path mapping.

### Data Flow Mapping

The following diagram illustrates how a high-level GX object is translated into a persisted state.

**Diagram: Entity to Persistence Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Code Entities"
        Suite["ExpectationSuite Object"]
        Check["Checkpoint Object"]
        Def["ValidationDefinition Object"]
    end

    subgraph "Store Layer (Logic & Serialization)"
        ExpStore["ExpectationsStore"]
        ChkStore["CheckpointStore"]
        ValDefStore["ValidationDefinitionStore"]
    end

    subgraph "StoreBackend Layer (I/O)"
        TFSB["TupleFilesystemStoreBackend"]
        IMSB["InMemoryStoreBackend"]
        GCSB["GXCloudStoreBackend"]
    end

    Suite --> ExpStore
    Check --> ChkStore
    Def --> ValDefStore

    ExpStore --> TFSB
    ChkStore --> GCSB
    ValDefStore --> IMSB

    TFSB --> FS["Local Filesystem (.json)"]
    GCSB --> Cloud["GX Cloud API (REST)"]
    IMSB --> RAM["Python Dictionary (RAM)"]
```
**Sources:** [great_expectations/data_context/store/store.py:62-73](), [great_expectations/data_context/store/__init__.py:1-23]()

---

## The `Store` Base Class

The `Store` class is the base implementation for all specific stores. It defines the interface for `get`, `set`, `list`, and `remove` operations.

### Key Responsibilities:
*   **Serialization/Deserialization:** Converts GX objects to and from the format required by the backend (usually JSON or YAML strings) [great_expectations/data_context/store/store.py:68-69]().
*   **Key Validation:** Ensures that the keys used for lookups are instances of the correct `DataContextKey` subclass [great_expectations/data_context/store/store.py:157-165]().
*   **Backend Management:** Instantiates the appropriate `StoreBackend` based on the configuration provided in `great_expectations.yml` [great_expectations/data_context/store/store.py:90-102]().

**Sources:** [great_expectations/data_context/store/store.py:62-112]()

---

## StoreBackend Implementations

`StoreBackend` classes provide the actual implementation for persisting data. They are designed to be interchangeable.

| Backend Implementation | Role | Typical Use Case |
| :--- | :--- | :--- |
| `InMemoryStoreBackend` | Stores objects in a volatile Python dictionary. | `EphemeralDataContext`, unit testing. |
| `TupleFilesystemStoreBackend` | Maps keys to file paths on a local disk. | `FileDataContext`, local development. |
| `GXCloudStoreBackend` | Communicates with the GX Cloud REST API. | Managed GX Cloud environments. |
| `InlineStoreBackend` | Reads/writes directly from the `DataContext` configuration. | Storing small configs inside `great_expectations.yml`. |

**Sources:** [great_expectations/data_context/store/store_backend.py:1-11](), [great_expectations/data_context/store/tuple_store_backend.py:23-30](), [great_expectations/data_context/store/gx_cloud_store_backend.py:5-5]()

### TupleStoreBackend and Path Mapping
The `TupleStoreBackend` uses a template-based system to map a `DataContextKey` (which is essentially a tuple of strings) to a physical path [great_expectations/data_context/store/tuple_store_backend.py:24-30]().

*   **`filepath_template`**: A string with placeholders (e.g., `expectations/{0}/{1}.json`) where indices correspond to the tuple elements of the key [great_expectations/data_context/store/tuple_store_backend.py:59-74]().
*   **`_convert_key_to_filepath`**: The internal function that performs the mapping [great_expectations/data_context/store/tuple_store_backend.py:103-123]().

**Sources:** [great_expectations/data_context/store/tuple_store_backend.py:59-123]()

---

## Identifiers and Keys

GX uses specific identifier classes to ensure type safety when interacting with stores. These identifiers are converted into tuples for the `StoreBackend`.

*   **`ExpectationSuiteIdentifier`**: Used for Expectation Suites. Converts a suite name (e.g., "users.warning") into a tuple `("users", "warning")` [great_expectations/data_context/types/resource_identifiers.py:21-35]().
*   **`ValidationResultIdentifier`**: A complex key including `ExpectationSuiteIdentifier`, `RunIdentifier`, and `BatchIdentifier` [great_expectations/data_context/types/resource_identifiers.py:106-127]().
*   **`GXCloudIdentifier`**: Used when `cloud_mode` is enabled; it typically wraps a UUID for the resource [great_expectations/data_context/types/resource_identifiers.py:22-22]().

**Sources:** [great_expectations/data_context/types/resource_identifiers.py:21-162]()

---

## Data Docs Persistence

Data Docs are a unique case where the store does not persist GX objects, but rather rendered HTML content. The `SiteBuilder` orchestrates this process using the `HtmlSiteStore` [great_expectations/render/renderer/site_builder.py:47-53]().

### Data Docs Store Structure
The `SiteBuilder` configures a `TupleStoreBackend` to map validation results and suites to a directory structure suitable for static hosting.

**Diagram: Data Docs Persistence Flow**
```mermaid
sequenceDiagram
    participant SB as SiteBuilder
    participant HSS as HtmlSiteStore
    participant TSB as TupleFilesystemStoreBackend
    participant FS as Filesystem

    SB->>HSS: write(key, html_content)
    HSS->>TSB: set(key_tuple, html_str)
    Note over TSB: _convert_key_to_filepath()
    TSB->>FS: Write to "uncommitted/data_docs/local_site/index.html"
```
**Sources:** [great_expectations/render/renderer/site_builder.py:170-181](), [great_expectations/data_context/store/tuple_store_backend.py:103-123]()

### SiteBuilder Configuration
Users define Data Docs sites in the `great_expectations.yml`. The `SiteBuilder` uses these configurations to instantiate the `target_store` (either `HtmlSiteStore` for local/cloud storage or `JsonSiteStore` for GX Cloud) [great_expectations/render/renderer/site_builder.py:68-119]().

**Sources:** [great_expectations/render/renderer/site_builder.py:68-181]()

---

# Page: Configuration System and Variable Substitution

# Configuration System and Variable Substitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/config_substitutor.py](great_expectations/core/config_substitutor.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/templates.py](great_expectations/data_context/templates.py)
- [great_expectations/data_context/types/__init__.py](great_expectations/data_context/types/__init__.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/datasource/fluent/config_str.py](great_expectations/datasource/fluent/config_str.py)
- [great_expectations/datasource/fluent/databricks_sql_datasource.py](great_expectations/datasource/fluent/databricks_sql_datasource.py)
- [great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource.json](great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource.json)
- [great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/SnowflakeDatasource.json](great_expectations/datasource/fluent/schemas/SnowflakeDatasource.json)
- [great_expectations/datasource/fluent/snowflake_datasource.py](great_expectations/datasource/fluent/snowflake_datasource.py)
- [great_expectations/types/__init__.py](great_expectations/types/__init__.py)
- [great_expectations/types/base.py](great_expectations/types/base.py)
- [great_expectations/types/configurations.py](great_expectations/types/configurations.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [reqs/requirements-dev-databricks.txt](reqs/requirements-dev-databricks.txt)
- [requirements-types.txt](requirements-types.txt)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_config_substitutor.py](tests/core/test_config_substitutor.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/test_configuration_storage.py](tests/data_context/test_configuration_storage.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/data_context/test_data_context_on_teams.py](tests/data_context/test_data_context_on_teams.py)
- [tests/data_context/test_data_context_store_configs.py](tests/data_context/test_data_context_store_configs.py)
- [tests/data_context/test_data_context_types.py](tests/data_context/test_data_context_types.py)
- [tests/datasource/fluent/great_expectations.yml](tests/datasource/fluent/great_expectations.yml)
- [tests/datasource/fluent/test_config_str.py](tests/datasource/fluent/test_config_str.py)
- [tests/datasource/fluent/test_databricks_sql_datasource.py](tests/datasource/fluent/test_databricks_sql_datasource.py)
- [tests/datasource/fluent/test_snowflake_datasource.py](tests/datasource/fluent/test_snowflake_datasource.py)
- [tests/test_fixtures/great_expectations_basic.yml](tests/test_fixtures/great_expectations_basic.yml)
- [tests/test_fixtures/great_expectations_basic_with_variables.yml](tests/test_fixtures/great_expectations_basic_with_variables.yml)
- [tests/test_fixtures/great_expectations_basic_without_config_variables_filepath.yml](tests/test_fixtures/great_expectations_basic_without_config_variables_filepath.yml)
- [tests/test_fixtures/great_expectations_titanic.yml](tests/test_fixtures/great_expectations_titanic.yml)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)

</details>



The Great Expectations (GX) configuration system provides a robust framework for defining, persisting, and dynamically modifying project settings. It utilizes a layered approach where static YAML configurations are parsed into typed objects, allowing for environment-specific overrides through variable substitution.

## Core Configuration Architecture

The configuration system is built upon a hierarchy of classes that handle serialization, validation, and in-memory representation of GX settings.

### BaseYamlConfig and Marshmallow Schemas
`BaseYamlConfig` is the foundational class for objects that can be represented as YAML. It inherits from `SerializableDictDot`, providing both dot-notation access and JSON/YAML serialization capabilities [great_expectations/data_context/types/base.py:87-92]().

Key features include:
*   **Schema Validation**: It uses Marshmallow schemas (via `_config_schema_class`) to validate configuration structures during loading and dumping [great_expectations/data_context/types/base.py:99-122]().
*   **Comment Preservation**: By utilizing `ruamel.yaml`'s `CommentedMap`, the system attempts to preserve user comments when reading and writing `great_expectations.yml` [great_expectations/data_context/types/base.py:94-97]().
*   **Data Flow**: The `from_commented_map` method serves as the entry point for converting raw YAML data into typed configuration objects [great_expectations/data_context/types/base.py:124-136]().

### DataContextConfig
`DataContextConfig` (defined in `great_expectations/data_context/types/base.py`) is the primary container for a GX project's settings. It encapsulates:
*   **Stores**: Configuration for Expectations, Validations, and Checkpoints [great_expectations/data_context/templates.py:104-111]().
*   **Data Docs Sites**: Definitions for rendering validation results into HTML [great_expectations/data_context/templates.py:116-130]().
*   **Config Variables Path**: The location of the `config_variables.yml` file [great_expectations/data_context/templates.py:98]().

**Sources:** [great_expectations/data_context/types/base.py:87-177](), [great_expectations/data_context/templates.py:95-130]()

---

## Variable Substitution Mechanism

GX allows users to use placeholders (e.g., `${MY_VAR}` or `$MY_VAR`) within configuration files to keep secrets out of source control and manage environment-specific values [great_expectations/data_context/templates.py:49-59]().

### The Substitution Pipeline

The resolution of variables follows a specific precedence:
1.  **Environment Variables**: The system first checks the host environment for a matching key.
2.  **Config Variables File**: If not found in the environment, it looks in `config_variables.yml` (typically located in `uncommitted/`).
3.  **Runtime Environment**: Specific runtime overrides passed during context initialization.

### Implementation Entities

| Class | Responsibility |
| :--- | :--- |
| `ConfigSubstitutor` | The engine responsible for scanning configuration strings and replacing placeholders with resolved values. |
| `_ConfigurationProvider` | Manages the collection of available variables from environment and file sources. |
| `DataContextVariables` | Provides an interface to access resolved configuration values within a `DataContext`. |

### Natural Language to Code Entity Mapping: Configuration Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        YML["great_expectations.yml"]
        CV_YML["config_variables.yml"]
        ENV["Environment Variables"]
    end

    subgraph "Code Entity Space"
        BC["BaseYamlConfig"]
        MS["Marshmallow Schema"]
        CS["ConfigSubstitutor"]
        CP["_ConfigurationProvider"]
        DCC["DataContextConfig"]
    end

    YML -->|Read as CommentedMap| BC
    BC -->|Validate| MS
    MS -->|Load| DCC
    
    ENV --> CP
    CV_YML --> CP
    CP -->|Supply Values| CS
    DCC -->|Pass Strings| CS
    CS -->|Return Resolved Config| DCC
```

**Sources:** [great_expectations/data_context/templates.py:49-67](), [great_expectations/core/config_substitutor.py:1-50](), [great_expectations/data_context/types/base.py:124-143]()

---

## Persistence and Stores

Configuration objects are persisted using the Store abstraction, which decouples the configuration logic from the storage backend.

### InlineStoreBackend
The `InlineStoreBackend` is a specialized backend used primarily for objects that are stored directly within the parent configuration rather than as separate files. This is common for `Fluent Datasources` where the asset and datasource definitions are part of the `DataContextConfig` itself.

### DataContextVariables
This entity acts as a proxy for the configuration state. It handles the logic of whether a variable should be persisted to the `great_expectations.yml` or kept in-memory (ephemeral).

### Entity Mapping: Serialization and Storage

```mermaid
graph LR
    subgraph "Code Entity Space"
        C["Checkpoint"]
        VD["ValidationDefinition"]
        ES["ExpectationSuite"]
        S["Store"]
        SB["StoreBackend"]
        ISB["InlineStoreBackend"]
    end

    C -->|References| VD
    VD -->|References| ES
    
    C -->|identifier_bundle| S
    S -->|persist| SB
    
    subgraph "Persistence Layer"
        Y["YAML File"]
        CL["GX Cloud"]
        MEM["In-Memory"]
    end

    SB --> Y
    SB --> CL
    ISB --> MEM
```

**Sources:** [great_expectations/checkpoint/checkpoint.py:69-132](), [great_expectations/core/validation_definition.py:65-120](), [great_expectations/data_context/types/base.py:144-155]()

---

## The config_variables.yml File

The `config_variables.yml` file is the standard location for storing sensitive credentials (like database passwords or S3 keys) that should not be committed to version control.

*   **Template**: When a new project is initialized, GX generates a template including an `instance_id` [great_expectations/data_context/templates.py:69-70]().
*   **Usage**: Placeholders in `great_expectations.yml` are mapped to keys in this file. For example, `password: ${DB_PW}` in the main config will look for `DB_PW: my_password` in the variables file [great_expectations/data_context/templates.py:50-58]().

**Sources:** [great_expectations/data_context/templates.py:49-70](), [great_expectations/data_context/types/base.py:98]()

---

# Page: Factory Pattern and CRUD Objects

# Factory Pattern and CRUD Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/core/factory/checkpoint_factory.py](great_expectations/core/factory/checkpoint_factory.py)
- [great_expectations/core/factory/factory.py](great_expectations/core/factory/factory.py)
- [great_expectations/core/factory/suite_factory.py](great_expectations/core/factory/suite_factory.py)
- [great_expectations/core/factory/validation_definition_factory.py](great_expectations/core/factory/validation_definition_factory.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [tests/core/factory/test_checkpoint_factory.py](tests/core/factory/test_checkpoint_factory.py)
- [tests/core/factory/test_suite_factory.py](tests/core/factory/test_suite_factory.py)
- [tests/core/factory/test_validation_definition_factory.py](tests/core/factory/test_validation_definition_factory.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)

</details>



Great Expectations (GX) manages the lifecycle of top-level architectural objects—such as `ExpectationSuite`, `Checkpoint`, and `ValidationDefinition`—through a **Factory Pattern**. These factories provide a consistent CRUD (Create, Read, Update, Delete) interface while abstracting the underlying persistence logic handled by the `Store` layer.

## Overview of Factories

Factories serve as the primary entry point for users interacting with the `DataContext` to manage resources. Each factory is responsible for a specific domain object and delegates the actual persistence to a corresponding `Store` implementation.

| Factory | Target Object | Backing Store |
| :--- | :--- | :--- |
| `SuiteFactory` | `ExpectationSuite` | `ExpectationsStore` |
| `CheckpointFactory` | `Checkpoint` | `CheckpointStore` |
| `ValidationDefinitionFactory` | `ValidationDefinition` | `ValidationDefinitionStore` |

### The `Factory` Base Class
All factories inherit from a generic `Factory[T]` base class, which defines the standard interface for CRUD operations: `add()`, `get()`, `all()`, `delete()`, and `add_or_update()` [great_expectations/core/factory/factory.py:1-1]().

**Sources:**
- [great_expectations/core/factory/suite_factory.py:18-24]()
- [great_expectations/core/factory/checkpoint_factory.py:8-13]()
- [great_expectations/core/factory/validation_definition_factory.py:1-1]()
- [great_expectations/core/factory/factory.py:1-1]()

---

## CRUD Implementation and Data Flow

The interaction between a Factory and a Store follows a strict pattern: the Factory handles validation and business logic, while the Store handles serialization and communication with the `StoreBackend`.

### Object Creation (`add`)
When `add()` is called, the factory first checks if the object already exists using the store's `has_key()` method. If it does, a `DataContextError` is raised to prevent accidental overwrites [great_expectations/core/factory/suite_factory.py:42-45](). If the object is new, the factory passes the object to the store's `add()` method.

### Object Retrieval (`get`)
Retrieval involves converting a human-readable name into a `DataContextKey` (or `GXCloudIdentifier` in cloud mode). The factory calls `store.get(key)`, which returns a serialized dictionary. The factory (or the store, depending on the implementation) then deserializes this into the appropriate GX object [great_expectations/core/factory/suite_factory.py:84-88]().

### CRUD Interaction Diagram
"Natural Language Space" (Names/Actions) to "Code Entity Space" (Classes/Methods).

```mermaid
sequenceDiagram
    participant User as "User/DataContext"
    participant Factory as "SuiteFactory"
    participant Store as "ExpectationsStore"
    participant Backend as "StoreBackend (e.g. TupleFilesystemStoreBackend)"

    User->>Factory: add(suite)
    Factory->>Store: get_key(name=suite.name)
    Store-->>Factory: ExpectationSuiteIdentifier
    Factory->>Store: has_key(key)
    Store->>Backend: has_key(tuple)
    
    alt Object Exists
        Store-->>Factory: True
        Factory-->>User: raise DataContextError
    else Object is New
        Store-->>Factory: False
        Factory->>Store: add(key, value=suite)
        Store->>Store: serialize(suite)
        Store->>Backend: set(tuple, serialized_data)
        Factory->>Factory: get(name)
        Factory-->>User: ExpectationSuite (Refetched)
    end
```

**Sources:**
- [great_expectations/core/factory/suite_factory.py:32-50]()
- [great_expectations/data_context/store/store.py:62-73]()
- [great_expectations/data_context/store/expectations_store.py:59-64]()

---

## Freshness and Synchronization

GX objects maintain a relationship with their backing stores to ensure that updates are persisted and that the local state remains "fresh" relative to the store.

### `is_fresh()` and Freshness Checks
The system includes diagnostics to check if a local object is out of sync with the store. For example, `ExpectationSuite` uses `ExpectationSuiteFreshnessDiagnostics` to compare the local state against the persisted version [great_expectations/core/expectation_suite.py:26-28](). If a suite has been modified elsewhere (e.g., in GX Cloud), calling methods that require synchronization may raise an `ExpectationSuiteNotFreshError` [great_expectations/core/expectation_suite.py:35-37]().

### The `save_callback` Pattern
To allow objects to persist themselves without having a direct reference to the `DataContext`, GX uses a callback mechanism. When a suite is added to a context, the context registers a `_save_expectation` callback on the suite. When an individual `Expectation` is updated and `save()` is called, it triggers this callback to update the suite in the store [great_expectations/core/expectation_suite.py:150-152]().

**Sources:**
- [great_expectations/core/expectation_suite.py:109-111]()
- [great_expectations/core/expectation_suite.py:139-152]()
- [great_expectations/data_context/store/expectations_store.py:140-166]()

---

## Serialization and Identifier Bundles

Serialization is the process of converting complex GX objects into a format suitable for the `StoreBackend` (e.g., JSON for Cloud/Filesystem or YAML for configurations).

### `identifier_bundle()`
The `_IdentifierBundle` is a specialized serialization structure used to represent an object's identity and its configuration [great_expectations/core/expectation_suite.py:29-29](). It typically contains the object's `id` and `name`, allowing the store to correctly map the object to its persistent location.

### Store-Level Serialization
Stores implement `serialize()` and `deserialize()` methods to handle the translation:
*   **CheckpointStore:** Uses Pydantic's `json()` method with `models_as_dict=False` to handle self-referencing models during serialization [great_expectations/data_context/store/checkpoint_store.py:80-87]().
*   **ConfigurationStore:** Handles YAML serialization for objects inheriting from `BaseYamlConfig` [great_expectations/data_context/store/configuration_store.py:90-95]().
*   **ExpectationsStore:** Uses Marshmallow schemas (`ExpectationSuiteSchema`) to validate and dump suite data [great_expectations/data_context/store/expectations_store.py:73-74]().

### Object Lifecycle and Serialization Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        ObjName["Object Name (str)"]
        Action["CRUD Action (add/update)"]
    end

    subgraph "Code Entity Space"
        Factory["SuiteFactory / CheckpointFactory"]
        Store["ExpectationsStore / CheckpointStore"]
        Key["ExpectationSuiteIdentifier / StringKey"]
        Backend["TupleStoreBackend / GXCloudStoreBackend"]
    end

    ObjName --> Factory
    Action --> Factory
    Factory -->|1. Generate Key| Key
    Factory -->|2. Pass Object| Store
    Store -->|3. Serialize| Serialized["JSON / YAML String"]
    Serialized -->|4. Persist| Backend
    Backend -->|5. Path Mapping| Storage["Disk / Cloud Bucket"]

    style Serialized stroke-dasharray: 5 5
```

**Sources:**
- [great_expectations/data_context/store/checkpoint_store.py:80-97]()
- [great_expectations/data_context/store/configuration_store.py:90-110]()
- [great_expectations/data_context/store/expectations_store.py:102-138]()
- [great_expectations/data_context/store/store.py:94-102]()

---

## Store Interaction Details

Factories interact with stores using specific key types defined by `_key_class`.

| Store | Key Class | Default Suffix |
| :--- | :--- | :--- |
| `ExpectationsStore` | `ExpectationSuiteIdentifier` | `.json` |
| `CheckpointStore` | `StringKey` | `.json` |
| `ConfigurationStore` | `ConfigurationIdentifier` | `.yml` |

### Key to Path Mapping
For filesystem-backed stores, the `TupleStoreBackend` maps the `DataContextKey` to a file path. For example, an `ExpectationSuiteIdentifier` with the name `"a.b.c"` is converted to a tuple `("a", "b", "c")`, which the backend translates into the path `a/b/c.json` [great_expectations/data_context/types/resource_identifiers.py:34-35]().

**Sources:**
- [great_expectations/data_context/store/expectations_store.py:64-81]()
- [great_expectations/data_context/store/checkpoint_store.py:27-37]()
- [great_expectations/data_context/store/configuration_store.py:41-68]()
- [great_expectations/data_context/types/resource_identifiers.py:21-39]()

---

# Page: Expectations

# Expectations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/__init__.py](great_expectations/core/__init__.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/metrics/__init__.py](great_expectations/expectations/metrics/__init__.py)
- [great_expectations/expectations/metrics/column_aggregate_metric_provider.py](great_expectations/expectations/metrics/column_aggregate_metric_provider.py)
- [great_expectations/expectations/metrics/meta_metric_provider.py](great_expectations/expectations/metrics/meta_metric_provider.py)
- [great_expectations/expectations/metrics/metric_provider.py](great_expectations/expectations/metrics/metric_provider.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/expectations/registry.py](great_expectations/expectations/registry.py)
- [great_expectations/render/renderer/inline_renderer.py](great_expectations/render/renderer/inline_renderer.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



Expectations are the fundamental unit of data quality in Great Expectations (GX). They are declarative assertions about data that can be expressed in a language-agnostic way and validated against different execution engines. The Expectation system handles the registration, configuration, and execution of these assertions, bridging the gap between high-level business logic and low-level metric computation.

### The Expectation System Lifecycle

The following diagram illustrates how an Expectation transitions from a code definition to a validated result.

**Expectation Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Column A should never be null'"]
    end

    subgraph "Code Entity Space"
        E_Class["Expectation Class (e.g., ExpectColumnValuesToNotBeNull)"]
        E_Config["ExpectationConfiguration"]
        E_Suite["ExpectationSuite"]
        Validator["Validator.validate()"]
        EVR["ExpectationValidationResult"]
    end

    UserIntent --> E_Class
    E_Class --> E_Config
    E_Config --> E_Suite
    E_Suite --> Validator
    Validator --> EVR
```
**Sources:** [great_expectations/expectations/expectation.py:1-41](), [great_expectations/core/expectation_suite.py:4-8](), [great_expectations/validator/validator.py:84-84]()

---

### Core Components

#### 1. The Expectation Base Class
All expectations inherit from the `Expectation` base class [great_expectations/expectations/expectation.py:30-30](). This class leverages Pydantic for schema validation and provides the interface for:
*   **Configuration**: Managing `domain_kwargs` (what data to look at) and `success_kwargs` (what criteria to meet).
*   **Validation**: Interacting with the `Validator` to resolve metrics.
*   **Rendering**: Transforming technical results into human-readable Data Docs.

For a deep dive into base classes and the configuration schema, see [Expectation Base Classes and Configuration](#3.1).

#### 2. The MetaExpectation Registry
Expectations are automatically registered upon definition via the `MetaExpectation` metaclass. This allows the system to look up expectation classes by their `expectation_type` string (e.g., `expect_table_row_count_to_equal`) during deserialization or when running a suite.

**Registry Mechanism**
```mermaid
graph LR
    subgraph "Registry Logic"
        ME["MetaExpectation.__new__"]
        Reg["_registered_expectations"]
    end

    subgraph "Expectation Definitions"
        E1["ExpectColumnMeanToBeBetween"]
        E2["ExpectTableRowCountToEqual"]
    end

    E1 -- "registers" --> ME
    E2 -- "registers" --> ME
    ME -- "populates" --> Reg
```
**Sources:** [great_expectations/expectations/registry.py:41-41](), [great_expectations/expectations/registry.py:150-161]()

#### 3. Metrics: The Engine of Validation
Expectations do not usually calculate data statistics directly. Instead, they define dependencies on **Metrics**. A metric is a specific property of the data (like `column.mean` or `table.row_count`) computed by an `ExecutionEngine`.

For details on how metrics are defined and resolved, see [Metrics System](#3.3).

---

### Expectation Categories

Built-in expectations are organized into functional families based on the data domain they address:

| Category | Description | Example |
| :--- | :--- | :--- |
| **Table** | Assertions about the whole table. | `expect_table_row_count_to_be_between` |
| **Column Map** | Row-by-row assertions (often using `mostly`). | `expect_column_values_to_match_regex` |
| **Column Aggregate** | Assertions on summary statistics. | `expect_column_mean_to_be_between` |
| **Column Pair** | Relations between two columns in the same row. | `expect_column_pair_values_A_to_be_greater_than_B` |
| **Multi-Column** | Assertions involving a set of columns. | `expect_multicolumn_values_to_be_unique` |

A full catalog is available in [Built-in Expectation Library](#3.2).

---

### Customization and Diagnostics

The system is designed to be extensible. Developers can create **Custom Expectations** by subclassing `Expectation` or specialized providers like `ColumnMapExpectation`. GX provides the `ExpectationDoctor` and diagnostic tools to ensure custom expectations work across all supported backends (Pandas, Spark, and SQL).

For instructions on authoring and testing new expectations, see [Custom Expectations and Diagnostics](#3.4).

**Sources:** [great_expectations/expectations/expectation.py:46-55](), [great_expectations/expectations/registry.py:189-200](), [assets/scripts/build_gallery.py:23-30]()

---

# Page: Expectation Base Classes and Configuration

# Expectation Base Classes and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/datasource/fluent/data_asset/path/directory_asset.py](great_expectations/datasource/fluent/data_asset/path/directory_asset.py)
- [great_expectations/datasource/fluent/data_asset/path/file_asset.py](great_expectations/datasource/fluent/data_asset/path/file_asset.py)
- [great_expectations/datasource/fluent/data_asset/path/path_data_asset.py](great_expectations/datasource/fluent/data_asset/path/path_data_asset.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/conditions.py](great_expectations/expectations/conditions.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/expectation_configuration.py](great_expectations/expectations/expectation_configuration.py)
- [great_expectations/expectations/metrics/map_metric_provider/map_condition_auxilliary_methods.py](great_expectations/expectations/metrics/map_metric_provider/map_condition_auxilliary_methods.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/expectations/row_conditions.py](great_expectations/expectations/row_conditions.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [tests/core/test_evaluation_parameters.py](tests/core/test_evaluation_parameters.py)
- [tests/core/test_expectation_configuration.py](tests/core/test_expectation_configuration.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/datasource/fluent/data_asset/test_path_asset.py](tests/datasource/fluent/data_asset/test_path_asset.py)
- [tests/expectations/test_condition_validators.py](tests/expectations/test_condition_validators.py)
- [tests/expectations/test_conditions.py](tests/expectations/test_conditions.py)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/expectations/test_row_conditions.py](tests/expectations/test_row_conditions.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_pair_values_a_to_be_greater_than_b.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_pair_values_a_to_be_greater_than_b.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_pair_values_to_be_equal.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_pair_values_to_be_equal.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_proportion_of_unique_values_to_be_between.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_proportion_of_unique_values_to_be_between.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_in_set.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_in_set.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_in_type_list.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_in_type_list.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_null.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_null.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_of_type.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_be_of_type.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_not_be_null.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_values_to_not_be_null.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_compound_column_values_to_be_unique.py](tests/integration/data_sources_and_expectations/expectations/test_expect_compound_column_values_to_be_unique.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_multicolumn_sum_to_equal.py](tests/integration/data_sources_and_expectations/expectations/test_expect_multicolumn_sum_to_equal.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_select_column_values_to_be_unique_within_record.py](tests/integration/data_sources_and_expectations/expectations/test_expect_select_column_values_to_be_unique_within_record.py)
- [tests/integration/data_sources_and_expectations/test_expectation_conditions.py](tests/integration/data_sources_and_expectations/test_expectation_conditions.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



This page provides a technical deep dive into the core classes and configuration mechanisms that define Great Expectations (GX). It covers the hierarchy of `Expectation` base classes, the serialization logic within `ExpectationConfiguration`, and the advanced APIs for row filtering, suite parameters, and the renderer system.

## Expectation Base Classes

The `Expectation` class is the abstract base for all expectations in GX [great_expectations/expectations/expectation.py:1414-1415](). It leverages Pydantic for validation and serialization [great_expectations/expectations/expectation.py:36-37]().

### Class Hierarchy and Specializations

Expectations are categorized by their "domain" (the subset of data they apply to) and their "functional" type (how they calculate success).

| Class | Purpose | Key Metric/Attribute |
| :--- | :--- | :--- |
| `Expectation` | Base class for all expectations | `expectation_type` |
| `BatchExpectation` | Operates on an entire Batch (e.g., row counts) | `_validate` |
| `ColumnExpectation` | Operates on a single column | `column` |
| `ColumnMapExpectation` | Evaluates a boolean condition for each row in a column | `map_metric` |
| `ColumnAggregateExpectation` | Evaluates an aggregate property of a column | `aggregate_metric` |
| `ColumnPairMapExpectation` | Evaluates a condition between two columns per row | `column_A`, `column_B` |
| `MulticolumnMapExpectation` | Evaluates a condition across multiple columns per row | `column_list` |

Sources: [great_expectations/expectations/expectation.py:1414-1415](), [great_expectations/expectations/expectation.py:1768-1770](), [great_expectations/expectations/expectation.py:1991-1993](), [great_expectations/expectations/expectation.py:2272-2274]().

### Domain and Success Keys

The behavior of an expectation is governed by two types of keys:
1.  **Domain Keys**: Define the data the expectation is applied to (e.g., `column`, `column_list`, `row_condition`) [great_expectations/expectations/expectation.py:1493-1495]().
2.  **Success Keys**: Define the thresholds or parameters for passing (e.g., `min_value`, `max_value`, `mostly`) [great_expectations/expectations/expectation.py:1500-1502]().

### Code Entity Association: Expectation Logic

The following diagram maps the conceptual components of an Expectation to their implementation entities in the `expectation.py` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["What data are we looking at?"]
        B["What defines a pass?"]
        C["How do we show this to users?"]
    end

    subgraph "Code Entity Space (expectation.py)"
        A --> D["get_domain_kwargs()"]
        B --> E["get_success_kwargs()"]
        C --> F["@renderer decorator"]
        
        G["Expectation Base Class"]
        G --> D
        G --> E
        G --> F
        
        H["ExpectationConfiguration"]
        H -- "persists" --> G
    end
```
Sources: [great_expectations/expectations/expectation.py:1414-1502](), [great_expectations/expectations/expectation.py:108-112]().

## ExpectationConfiguration

`ExpectationConfiguration` is the serialized representation of an expectation [great_expectations/expectations/expectation_configuration.py:46-48](). It acts as the "DTO" (Data Transfer Object) used for storage in `ExpectationSuites` and persistence in `ExpectationsStore` [great_expectations/data_context/store/expectations_store.py:32-44]().

Key attributes include:
*   `expectation_type`: The snake_case name of the expectation class [great_expectations/expectations/expectation_configuration.py:141-143]().
*   `kwargs`: A dictionary containing both domain and success arguments [great_expectations/expectations/expectation_configuration.py:144-146]().
*   `meta`: Metadata for the expectation, such as notes or profiling info [great_expectations/expectations/expectation_configuration.py:147-149]().

Sources: [great_expectations/expectations/expectation_configuration.py:46-150](), [great_expectations/data_context/store/expectations_store.py:59-64]().

## Row Filtering with the Condition API

The `Condition` API allows expectations to be applied to a subset of rows using `row_condition` and `condition_parser` [great_expectations/expectations/expectation.py:82-91]().

### Condition Types
*   **`ComparisonCondition`**: Filters rows based on operators like `==`, `!=`, `>`, `<` [great_expectations/expectations/row_conditions.py:152-154]().
*   **`NullityCondition`**: Filters for null or non-null values [great_expectations/expectations/row_conditions.py:214-216]().
*   **`PassThroughCondition`**: Allows raw string expressions for specific parsers like `pandas` or `spark` [great_expectations/expectations/row_conditions.py:118-120]().

### Condition Parsers
GX supports multiple parsers via the `ConditionParser` enum:
1.  `great_expectations`: The internal domain-specific language [great_expectations/expectations/model_field_types.py:19-21]().
2.  `pandas`: Direct `df.query()` syntax [great_expectations/expectations/model_field_types.py:23-25]().
3.  `spark`: Spark SQL boolean expressions.

Sources: [great_expectations/expectations/row_conditions.py:82-91](), [great_expectations/expectations/model_field_types.py:18-28]().

## Success Parameters: `mostly`

The `mostly` parameter is a special success key available for Map Expectations (Column, Column Pair, and Multicolumn) [great_expectations/expectations/expectation.py:75-76](). It defines the minimum fraction of rows that must satisfy the expectation for the overall expectation to pass [great_expectations/expectations/expectation.py:1924-1926]().

*   **Type**: `MostlyField` (float between 0 and 1) [great_expectations/expectations/model_field_types.py:58-60]().
*   **Default**: If not provided, it defaults to `1.0` (all rows must pass) [great_expectations/expectations/expectation.py:1930-1932]().

Sources: [great_expectations/expectations/expectation.py:1924-1935](), [great_expectations/expectations/model_field_types.py:58-60]().

## Suite Parameters and Evaluation

Suite Parameters (formerly Evaluation Parameters) allow Expectations to be dynamic by using values that are only known at runtime [great_expectations/core/expectation_suite.py:65-66]().

### Implementation
Values in `kwargs` can be marked as parameters using the `$PARAMETER` syntax [great_expectations/expectations/expectation.py:47-50](). During validation, the `Validator` resolves these keys against the `suite_parameters` dictionary provided in the `ExpectationSuite` or passed at runtime [great_expectations/core/expectation_suite.py:93-95]().

The `@render_suite_parameter_string` decorator ensures that when these dynamic expectations are rendered into Data Docs, the resolved value is displayed alongside the parameter name [great_expectations/expectations/expectation.py:142-153]().

Sources: [great_expectations/expectations/expectation.py:142-160](), [great_expectations/core/expectation_suite.py:59-78]().

## The `@renderer` Decorator System

GX uses a decoupled rendering system to generate human-readable strings and HTML from expectations [great_expectations/expectations/expectation.py:108-112]().

### Renderer Types
Expectations can register multiple renderers using the `@renderer` decorator:
*   **`renderer.prescriptive`**: Generates a description of what the expectation requires (e.g., "values must be between 1 and 10") [great_expectations/render/__init__.py:98]().
*   **`renderer.diagnostic`**: Generates a summary of the validation result [great_expectations/render/__init__.py:97]().

Renderers typically return `RenderedStringTemplateContent` or `RenderedAtomicContent` which are then converted to HTML by the Data Docs system [great_expectations/expectations/expectation.py:102-105]().

Sources: [great_expectations/expectations/expectation.py:108-112](), [great_expectations/render/renderer/renderer.py:10-15]().

## ExpectationSuite and CRUD Operations

An `ExpectationSuite` is a collection of `ExpectationConfiguration` objects [great_expectations/core/expectation_suite.py:59-61]().

### The `save_callback` Pattern
Expectations within a suite can be saved individually. When an expectation is added to a suite via `add_expectation()`, it is registered with a `save_callback` [great_expectations/core/expectation_suite.py:129-150]().

```mermaid
sequenceDiagram
    participant User
    participant Exp as Expectation
    participant Suite as ExpectationSuite
    participant Store as ExpectationsStore

    User->>Suite: add_expectation(Exp)
    Suite->>Exp: register_save_callback(Suite._save_expectation)
    User->>Exp: Exp.mostly = 0.95
    User->>Exp: Exp.save()
    Exp->>Suite: _save_expectation(Exp)
    Suite->>Store: update(suite_key, suite_with_updated_exp)
```

### Persistence Logic
The `ExpectationsStore` manages the persistence of suites [great_expectations/data_context/store/expectations_store.py:59-62](). It uses an `ExpectationSuiteIdentifier` (composed of the suite name) to map the suite to a backend location (e.g., a JSON file on S3 or a row in GX Cloud) [great_expectations/data_context/types/resource_identifiers.py:21-29]().

Sources: [great_expectations/core/expectation_suite.py:129-152](), [great_expectations/data_context/store/expectations_store.py:140-152](), [great_expectations/data_context/types/resource_identifiers.py:21-38]().

---

# Page: Built-in Expectation Library

# Built-in Expectation Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_expectations.py](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_expectations.py)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_strict_and_relaxed.py](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_strict_and_relaxed.py)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_validation_over_time.py](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema_resources/schema_validation_over_time.py)
- [great_expectations/compatibility/postgresql.py](great_expectations/compatibility/postgresql.py)
- [great_expectations/exceptions/__init__.py](great_expectations/exceptions/__init__.py)
- [great_expectations/exceptions/exceptions.py](great_expectations/exceptions/exceptions.py)
- [great_expectations/execution_engine/partition_and_sample/sqlalchemy_data_partitioner.py](great_expectations/execution_engine/partition_and_sample/sqlalchemy_data_partitioner.py)
- [great_expectations/expectations/core/expect_column_distinct_values_to_be_in_set.py](great_expectations/expectations/core/expect_column_distinct_values_to_be_in_set.py)
- [great_expectations/expectations/core/expect_column_distinct_values_to_contain_set.py](great_expectations/expectations/core/expect_column_distinct_values_to_contain_set.py)
- [great_expectations/expectations/core/expect_column_distinct_values_to_equal_set.py](great_expectations/expectations/core/expect_column_distinct_values_to_equal_set.py)
- [great_expectations/expectations/core/expect_column_kl_divergence_to_be_less_than.py](great_expectations/expectations/core/expect_column_kl_divergence_to_be_less_than.py)
- [great_expectations/expectations/core/expect_column_max_to_be_between.py](great_expectations/expectations/core/expect_column_max_to_be_between.py)
- [great_expectations/expectations/core/expect_column_mean_to_be_between.py](great_expectations/expectations/core/expect_column_mean_to_be_between.py)
- [great_expectations/expectations/core/expect_column_median_to_be_between.py](great_expectations/expectations/core/expect_column_median_to_be_between.py)
- [great_expectations/expectations/core/expect_column_min_to_be_between.py](great_expectations/expectations/core/expect_column_min_to_be_between.py)
- [great_expectations/expectations/core/expect_column_most_common_value_to_be_in_set.py](great_expectations/expectations/core/expect_column_most_common_value_to_be_in_set.py)
- [great_expectations/expectations/core/expect_column_pair_values_a_to_be_greater_than_b.py](great_expectations/expectations/core/expect_column_pair_values_a_to_be_greater_than_b.py)
- [great_expectations/expectations/core/expect_column_pair_values_to_be_equal.py](great_expectations/expectations/core/expect_column_pair_values_to_be_equal.py)
- [great_expectations/expectations/core/expect_column_pair_values_to_be_in_set.py](great_expectations/expectations/core/expect_column_pair_values_to_be_in_set.py)
- [great_expectations/expectations/core/expect_column_proportion_of_unique_values_to_be_between.py](great_expectations/expectations/core/expect_column_proportion_of_unique_values_to_be_between.py)
- [great_expectations/expectations/core/expect_column_quantile_values_to_be_between.py](great_expectations/expectations/core/expect_column_quantile_values_to_be_between.py)
- [great_expectations/expectations/core/expect_column_stdev_to_be_between.py](great_expectations/expectations/core/expect_column_stdev_to_be_between.py)
- [great_expectations/expectations/core/expect_column_sum_to_be_between.py](great_expectations/expectations/core/expect_column_sum_to_be_between.py)
- [great_expectations/expectations/core/expect_column_to_exist.py](great_expectations/expectations/core/expect_column_to_exist.py)
- [great_expectations/expectations/core/expect_column_unique_value_count_to_be_between.py](great_expectations/expectations/core/expect_column_unique_value_count_to_be_between.py)
- [great_expectations/expectations/core/expect_column_value_lengths_to_be_between.py](great_expectations/expectations/core/expect_column_value_lengths_to_be_between.py)
- [great_expectations/expectations/core/expect_column_value_lengths_to_equal.py](great_expectations/expectations/core/expect_column_value_lengths_to_equal.py)
- [great_expectations/expectations/core/expect_column_value_z_scores_to_be_less_than.py](great_expectations/expectations/core/expect_column_value_z_scores_to_be_less_than.py)
- [great_expectations/expectations/core/expect_column_values_to_be_between.py](great_expectations/expectations/core/expect_column_values_to_be_between.py)
- [great_expectations/expectations/core/expect_column_values_to_be_dateutil_parseable.py](great_expectations/expectations/core/expect_column_values_to_be_dateutil_parseable.py)
- [great_expectations/expectations/core/expect_column_values_to_be_decreasing.py](great_expectations/expectations/core/expect_column_values_to_be_decreasing.py)
- [great_expectations/expectations/core/expect_column_values_to_be_in_set.py](great_expectations/expectations/core/expect_column_values_to_be_in_set.py)
- [great_expectations/expectations/core/expect_column_values_to_be_in_type_list.py](great_expectations/expectations/core/expect_column_values_to_be_in_type_list.py)
- [great_expectations/expectations/core/expect_column_values_to_be_increasing.py](great_expectations/expectations/core/expect_column_values_to_be_increasing.py)
- [great_expectations/expectations/core/expect_column_values_to_be_json_parseable.py](great_expectations/expectations/core/expect_column_values_to_be_json_parseable.py)
- [great_expectations/expectations/core/expect_column_values_to_be_null.py](great_expectations/expectations/core/expect_column_values_to_be_null.py)
- [great_expectations/expectations/core/expect_column_values_to_be_of_type.py](great_expectations/expectations/core/expect_column_values_to_be_of_type.py)
- [great_expectations/expectations/core/expect_column_values_to_be_unique.py](great_expectations/expectations/core/expect_column_values_to_be_unique.py)
- [great_expectations/expectations/core/expect_column_values_to_match_json_schema.py](great_expectations/expectations/core/expect_column_values_to_match_json_schema.py)
- [great_expectations/expectations/core/expect_column_values_to_match_like_pattern.py](great_expectations/expectations/core/expect_column_values_to_match_like_pattern.py)
- [great_expectations/expectations/core/expect_column_values_to_match_like_pattern_list.py](great_expectations/expectations/core/expect_column_values_to_match_like_pattern_list.py)
- [great_expectations/expectations/core/expect_column_values_to_match_regex.py](great_expectations/expectations/core/expect_column_values_to_match_regex.py)
- [great_expectations/expectations/core/expect_column_values_to_match_regex_list.py](great_expectations/expectations/core/expect_column_values_to_match_regex_list.py)
- [great_expectations/expectations/core/expect_column_values_to_match_strftime_format.py](great_expectations/expectations/core/expect_column_values_to_match_strftime_format.py)
- [great_expectations/expectations/core/expect_column_values_to_not_be_in_set.py](great_expectations/expectations/core/expect_column_values_to_not_be_in_set.py)
- [great_expectations/expectations/core/expect_column_values_to_not_be_null.py](great_expectations/expectations/core/expect_column_values_to_not_be_null.py)
- [great_expectations/expectations/core/expect_column_values_to_not_match_like_pattern.py](great_expectations/expectations/core/expect_column_values_to_not_match_like_pattern.py)
- [great_expectations/expectations/core/expect_column_values_to_not_match_like_pattern_list.py](great_expectations/expectations/core/expect_column_values_to_not_match_like_pattern_list.py)
- [great_expectations/expectations/core/expect_column_values_to_not_match_regex.py](great_expectations/expectations/core/expect_column_values_to_not_match_regex.py)
- [great_expectations/expectations/core/expect_column_values_to_not_match_regex_list.py](great_expectations/expectations/core/expect_column_values_to_not_match_regex_list.py)
- [great_expectations/expectations/core/expect_compound_columns_to_be_unique.py](great_expectations/expectations/core/expect_compound_columns_to_be_unique.py)
- [great_expectations/expectations/core/expect_multicolumn_sum_to_equal.py](great_expectations/expectations/core/expect_multicolumn_sum_to_equal.py)
- [great_expectations/expectations/core/expect_multicolumn_values_to_be_unique.py](great_expectations/expectations/core/expect_multicolumn_values_to_be_unique.py)
- [great_expectations/expectations/core/expect_query_results_to_match_comparison.py](great_expectations/expectations/core/expect_query_results_to_match_comparison.py)
- [great_expectations/expectations/core/expect_select_column_values_to_be_unique_within_record.py](great_expectations/expectations/core/expect_select_column_values_to_be_unique_within_record.py)
- [great_expectations/expectations/core/expect_table_column_count_to_be_between.py](great_expectations/expectations/core/expect_table_column_count_to_be_between.py)
- [great_expectations/expectations/core/expect_table_column_count_to_equal.py](great_expectations/expectations/core/expect_table_column_count_to_equal.py)
- [great_expectations/expectations/core/expect_table_columns_to_match_ordered_list.py](great_expectations/expectations/core/expect_table_columns_to_match_ordered_list.py)
- [great_expectations/expectations/core/expect_table_columns_to_match_set.py](great_expectations/expectations/core/expect_table_columns_to_match_set.py)
- [great_expectations/expectations/core/expect_table_row_count_to_be_between.py](great_expectations/expectations/core/expect_table_row_count_to_be_between.py)
- [great_expectations/expectations/core/expect_table_row_count_to_equal.py](great_expectations/expectations/core/expect_table_row_count_to_equal.py)
- [great_expectations/expectations/core/expect_table_row_count_to_equal_other_table.py](great_expectations/expectations/core/expect_table_row_count_to_equal_other_table.py)
- [great_expectations/expectations/core/schemas/ExpectQueryResultsToMatchComparison.json](great_expectations/expectations/core/schemas/ExpectQueryResultsToMatchComparison.json)
- [great_expectations/expectations/core/schemas/ExpectTableColumnCountToBeBetween.json](great_expectations/expectations/core/schemas/ExpectTableColumnCountToBeBetween.json)
- [great_expectations/expectations/core/schemas/ExpectTableColumnsToMatchOrderedList.json](great_expectations/expectations/core/schemas/ExpectTableColumnsToMatchOrderedList.json)
- [great_expectations/expectations/core/schemas/ExpectTableColumnsToMatchSet.json](great_expectations/expectations/core/schemas/ExpectTableColumnsToMatchSet.json)
- [great_expectations/expectations/core/schemas/UnexpectedRowsExpectation.json](great_expectations/expectations/core/schemas/UnexpectedRowsExpectation.json)
- [great_expectations/expectations/core/unexpected_rows_expectation.py](great_expectations/expectations/core/unexpected_rows_expectation.py)
- [great_expectations/expectations/metrics/query_metrics/query_data_source_table/comparison_query_data_source_table.py](great_expectations/expectations/metrics/query_metrics/query_data_source_table/comparison_query_data_source_table.py)
- [great_expectations/expectations/metrics/query_metrics/query_table/base_query_table.py](great_expectations/expectations/metrics/query_metrics/query_table/base_query_table.py)
- [great_expectations/expectations/metrics/util.py](great_expectations/expectations/metrics/util.py)
- [great_expectations/render/components.py](great_expectations/render/components.py)
- [great_expectations/render/renderer/observed_value_renderer.py](great_expectations/render/renderer/observed_value_renderer.py)
- [great_expectations/render/renderer_configuration.py](great_expectations/render/renderer_configuration.py)
- [tests/expectations/core/test_unexpected_rows_expectation.py](tests/expectations/core/test_unexpected_rows_expectation.py)
- [tests/expectations/test_expectation_atomic_renderers.py](tests/expectations/test_expectation_atomic_renderers.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_query_results_to_match_comparison.py](tests/integration/data_sources_and_expectations/expectations/test_expect_query_results_to_match_comparison.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_table_columns_to_match_set.py](tests/integration/data_sources_and_expectations/expectations/test_expect_table_columns_to_match_set.py)
- [tests/render/test_inline_renderer.py](tests/render/test_inline_renderer.py)
- [tests/render/test_renderer_configuration.py](tests/render/test_renderer_configuration.py)

</details>



The Built-in Expectation Library is a comprehensive collection of pre-defined data quality checks provided by Great Expectations (GX). These expectations are implemented as Python classes that inherit from base types like `BatchExpectation`, `ColumnMapExpectation`, and `ColumnAggregateExpectation`. They leverage the underlying `ExecutionEngine` to compute metrics across various backends (Pandas, Spark, SQLAlchemy) and validate data against user-defined thresholds.

## Architectural Overview

Built-in expectations are organized into functional domains based on the scope of the data they validate. Each expectation encapsulates the logic for metric dependency declaration, validation criteria, and rendering for Data Docs.

### Data Flow for Built-in Expectations

The following diagram illustrates how a built-in expectation (e.g., `ExpectColumnValuesToBeBetween`) moves from configuration to validation result.

**Expectation Validation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Column X values should be between 1 and 10'"]
    end

    subgraph "Code Entity Space"
        Config["ExpectationConfiguration"]
        ExpClass["Expect_Column_Values_To_Be_Between"]
        MetricConf["MetricConfiguration"]
        Engine["ExecutionEngine (Pandas/SQL/Spark)"]
        Result["ExpectationValidationResult"]
    end

    User -->|Instantiate| Config
    Config -->|Dispatched to| ExpClass
    ExpClass -->|Defines| MetricConf
    MetricConf -->|Resolved by| Engine
    Engine -->|Returns Metrics| ExpClass
    ExpClass -->|Evaluates Success| Result
```
Sources: [great_expectations/expectations/core/expect_column_values_to_be_between.py:70-110](), [great_expectations/expectations/expectation.py:14-40]()

## Table-Level Expectations

Table-level expectations (inheriting from `BatchExpectation`) validate properties of the entire dataset, such as row counts and schema structure.

| Expectation Class | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `ExpectTableRowCountToBeBetween` | Validates that the total number of rows falls within a range. | `min_value`, `max_value`, `strict_min`, `strict_max` |
| `ExpectTableRowCountToEqual` | Validates that the row count matches a specific value. | `value` |
| `ExpectTableColumnCountToBeBetween` | Validates the number of columns in the table. | `min_value`, `max_value` |
| `ExpectTableColumnsToMatchSet` | Validates that the set of column names matches an expected set. | `column_set`, `exact_match` |

Sources: [great_expectations/expectations/core/expect_table_row_count_to_be_between.py:71-105](), [great_expectations/expectations/core/expect_table_column_count_to_be_between.py:1-20]()

## Column Aggregate Expectations

These expectations compute a single aggregate metric for a column (like mean, min, or max) and compare it to a threshold.

### Implementation Pattern
These classes inherit from `ColumnAggregateExpectation`. They typically define a `metric_name` that the `Validator` resolves using the `MetricsCalculator`.

**Aggregate Metric Resolution**
```mermaid
graph LR
    subgraph "Expectation Logic"
        Exp["ExpectColumnMeanToBeBetween"]
        Val["_validate()"]
    end

    subgraph "Metric System"
        Calc["MetricsCalculator"]
        MeanMetric["column.mean"]
    end

    Exp -->|Requests| MeanMetric
    Calc -->|Computes| MeanMetric
    MeanMetric -->|Returns Value| Val
    Val -->|Compares to min/max| Success["Validation Success/Failure"]
```
Sources: [great_expectations/expectations/core/expect_column_mean_to_be_between.py:1-30](), [great_expectations/expectations/core/expect_column_max_to_be_between.py:85-125]()

### Common Aggregate Expectations
*   **Numeric Aggregates**: `ExpectColumnMeanToBeBetween`, `ExpectColumnMedianToBeBetween`, `ExpectColumnSumToBeBetween`, `ExpectColumnStdevToBeBetween`.
*   **Extrema**: `ExpectColumnMinToBeBetween`, `ExpectColumnMaxToBeBetween`.
*   **Quantiles**: `ExpectColumnQuantileValuesToBeBetween` uses an array of quantiles and value ranges [great_expectations/expectations/core/expect_column_quantile_values_to_be_between.py:95-135]().
*   **Uniqueness**: `ExpectColumnUniqueValueCountToBeBetween`, `ExpectColumnProportionOfUniqueValuesToBeBetween`.

## Column Map Expectations

Column Map Expectations (`ColumnMapExpectation`) are evaluated row-by-row. They produce a boolean map where each row is marked as "unexpected" if it fails the criteria.

### Nullity and Uniqueness
*   `ExpectColumnValuesToNotBeNull`: Fails if any value is null [great_expectations/expectations/core/expect_column_values_to_not_be_null.py:1-20]().
*   `ExpectColumnValuesToBeUnique`: Fails if values are duplicated in the column.

### Type Validation
*   `ExpectColumnValuesToBeOfType`: Checks if column entries match a specific backend type (e.g., `int64` for Pandas, `StringType` for Spark) [great_expectations/expectations/core/expect_column_values_to_be_of_type.py:77-128]().
*   `ExpectColumnValuesToBeInTypeList`: Checks if entries belong to any type in a provided list [great_expectations/expectations/core/expect_column_values_to_be_in_type_list.py:78-125]().

### String and Regex
*   `ExpectColumnValuesToMatchRegex`: Validates strings against a regular expression.
*   `ExpectColumnValueLengthsToBeBetween`: Validates the length of string entries.
*   `ExpectColumnValuesToMatchStrftimeFormat`: Validates that date/time strings match a specific format.

### Set Membership
*   `ExpectColumnValuesToBeInSet`: Validates that each value is present in a provided `value_set`.
*   `ExpectColumnValuesToNotBeInSet`: Validates that no value is present in the `value_set`.

## Column Pair and Multicolumn Expectations

These expectations validate relationships between two or more columns within the same row.

*   **Column Pairs**: `ExpectColumnPairValuesToBeEqual`, `ExpectColumnPairValuesAToBeGreaterThanB`.
*   **Multicolumn**:
    *   `ExpectCompoundColumnsToBeUnique`: Validates that the combination of values across multiple columns is unique.
    *   `ExpectMulticolumnSumToEqual`: Validates that the sum of values across specific columns equals a target value.

## Specialized Query and Row Expectations

### UnexpectedRowsExpectation
This expectation allows users to define custom "unexpected" criteria using raw SQL or backend-specific expressions. It is highly flexible for complex business logic that cannot be expressed via standard map expectations.
Sources: [great_expectations/expectations/core/unexpected_rows_expectation.py:1-50]()

### ExpectQueryResultsToMatchComparison
This expectation executes a SQL query and compares the result set against a reference table or another query result. It is primarily used for regression testing or validating data transformations.
Sources: [great_expectations/expectations/core/expect_query_results_to_match_comparison.py:1-60]()

## Implementation Details: Regex and Dialects

Built-in expectations that rely on regex (like `ExpectColumnValuesToMatchRegex`) must handle dialect-specific syntax. The utility function `get_dialect_regex_expression` maps generic regex requests to specific SQL operators (e.g., `~` for Postgres, `REGEXP` for MySQL/Snowflake, `REGEXP_CONTAINS` for BigQuery).

| Dialect | Regex Operator / Function |
| :--- | :--- |
| **PostgreSQL** | `column ~ regex` |
| **MySQL** | `column REGEXP regex` |
| **BigQuery** | `REGEXP_CONTAINS(column, regex)` |
| **Databricks** | `regexp_like(column, regex)` |

Sources: [great_expectations/expectations/metrics/util.py:115-210]()

---

# Page: Metrics System

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constraints-dev.txt](constraints-dev.txt)
- [contrib/experimental/great_expectations_experimental/expectations/expect_query_to_have_no_duplicate_value_combinations.py](contrib/experimental/great_expectations_experimental/expectations/expect_query_to_have_no_duplicate_value_combinations.py)
- [great_expectations/compatibility/sqlalchemy_and_pandas.py](great_expectations/compatibility/sqlalchemy_and_pandas.py)
- [great_expectations/execution_engine/redshift_execution_engine.py](great_expectations/execution_engine/redshift_execution_engine.py)
- [great_expectations/expectations/metrics/__init__.py](great_expectations/expectations/metrics/__init__.py)
- [great_expectations/expectations/metrics/column_aggregate_metric_provider.py](great_expectations/expectations/metrics/column_aggregate_metric_provider.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_bootstrapped_ks_test_p_value.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_bootstrapped_ks_test_p_value.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_histogram.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_histogram.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_max.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_max.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_mean.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_mean.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_median.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_median.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_min.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_min.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_most_common_value.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_most_common_value.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_parameterized_distribution_ks_test_p_value.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_parameterized_distribution_ks_test_p_value.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_partition.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_partition.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_proportion_of_unique_values.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_proportion_of_unique_values.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_quantile_values.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_quantile_values.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_standard_deviation.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_standard_deviation.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_sum.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_sum.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_value_counts.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_value_counts.py)
- [great_expectations/expectations/metrics/column_aggregate_metrics/column_values_between_count.py](great_expectations/expectations/metrics/column_aggregate_metrics/column_values_between_count.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_between.py](great_expectations/expectations/metrics/column_map_metrics/column_values_between.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_decreasing.py](great_expectations/expectations/metrics/column_map_metrics/column_values_decreasing.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_in_set.py](great_expectations/expectations/metrics/column_map_metrics/column_values_in_set.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_increasing.py](great_expectations/expectations/metrics/column_map_metrics/column_values_increasing.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_not_in_set.py](great_expectations/expectations/metrics/column_map_metrics/column_values_not_in_set.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_equal.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_equal.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_greater.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_greater.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_condition_partial.py](great_expectations/expectations/metrics/map_metric_provider/column_condition_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_function_partial.py](great_expectations/expectations/metrics/map_metric_provider/column_function_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_map_condition_auxilliary_methods.py](great_expectations/expectations/metrics/map_metric_provider/column_map_condition_auxilliary_methods.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_pair_condition_partial.py](great_expectations/expectations/metrics/map_metric_provider/column_pair_condition_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_pair_function_partial.py](great_expectations/expectations/metrics/map_metric_provider/column_pair_function_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/column_pair_map_condition_auxilliary_methods.py](great_expectations/expectations/metrics/map_metric_provider/column_pair_map_condition_auxilliary_methods.py)
- [great_expectations/expectations/metrics/map_metric_provider/multicolumn_condition_partial.py](great_expectations/expectations/metrics/map_metric_provider/multicolumn_condition_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/multicolumn_function_partial.py](great_expectations/expectations/metrics/map_metric_provider/multicolumn_function_partial.py)
- [great_expectations/expectations/metrics/map_metric_provider/multicolumn_map_condition_auxilliary_methods.py](great_expectations/expectations/metrics/map_metric_provider/multicolumn_map_condition_auxilliary_methods.py)
- [great_expectations/expectations/metrics/meta_metric_provider.py](great_expectations/expectations/metrics/meta_metric_provider.py)
- [great_expectations/expectations/metrics/metric_provider.py](great_expectations/expectations/metrics/metric_provider.py)
- [great_expectations/expectations/metrics/multicolumn_map_metrics/__init__.py](great_expectations/expectations/metrics/multicolumn_map_metrics/__init__.py)
- [great_expectations/expectations/metrics/multicolumn_map_metrics/compound_columns_unique.py](great_expectations/expectations/metrics/multicolumn_map_metrics/compound_columns_unique.py)
- [great_expectations/expectations/metrics/multicolumn_map_metrics/multicolumn_sum_equal.py](great_expectations/expectations/metrics/multicolumn_map_metrics/multicolumn_sum_equal.py)
- [great_expectations/expectations/metrics/multicolumn_map_metrics/select_column_values_unique_within_record.py](great_expectations/expectations/metrics/multicolumn_map_metrics/select_column_values_unique_within_record.py)
- [great_expectations/expectations/metrics/query_metric_provider.py](great_expectations/expectations/metrics/query_metric_provider.py)
- [great_expectations/expectations/metrics/query_metrics/__init__.py](great_expectations/expectations/metrics/query_metrics/__init__.py)
- [great_expectations/expectations/metrics/query_metrics/query_column.py](great_expectations/expectations/metrics/query_metrics/query_column.py)
- [great_expectations/expectations/metrics/query_metrics/query_column_pair.py](great_expectations/expectations/metrics/query_metrics/query_column_pair.py)
- [great_expectations/expectations/metrics/query_metrics/query_multiple_columns.py](great_expectations/expectations/metrics/query_metrics/query_multiple_columns.py)
- [great_expectations/expectations/metrics/query_metrics/query_row_count/query_row_count.py](great_expectations/expectations/metrics/query_metrics/query_row_count/query_row_count.py)
- [great_expectations/expectations/metrics/query_metrics/query_table/query_table.py](great_expectations/expectations/metrics/query_metrics/query_table/query_table.py)
- [great_expectations/expectations/metrics/query_metrics/query_template_values.py](great_expectations/expectations/metrics/query_metrics/query_template_values.py)
- [great_expectations/expectations/metrics/table_metrics/table_column_count.py](great_expectations/expectations/metrics/table_metrics/table_column_count.py)
- [great_expectations/expectations/metrics/table_metrics/table_column_types.py](great_expectations/expectations/metrics/table_metrics/table_column_types.py)
- [great_expectations/expectations/metrics/table_metrics/table_columns.py](great_expectations/expectations/metrics/table_metrics/table_columns.py)
- [great_expectations/expectations/metrics/table_metrics/table_head.py](great_expectations/expectations/metrics/table_metrics/table_head.py)
- [great_expectations/expectations/metrics/table_metrics/table_row_count.py](great_expectations/expectations/metrics/table_metrics/table_row_count.py)
- [great_expectations/expectations/registry.py](great_expectations/expectations/registry.py)
- [great_expectations/metrics/__init__.py](great_expectations/metrics/__init__.py)
- [great_expectations/metrics/batch/__init__.py](great_expectations/metrics/batch/__init__.py)
- [great_expectations/metrics/batch/batch.py](great_expectations/metrics/batch/batch.py)
- [great_expectations/metrics/batch/row_count.py](great_expectations/metrics/batch/row_count.py)
- [great_expectations/metrics/column/__init__.py](great_expectations/metrics/column/__init__.py)
- [great_expectations/metrics/column/column.py](great_expectations/metrics/column/column.py)
- [great_expectations/metrics/column/mean.py](great_expectations/metrics/column/mean.py)
- [great_expectations/metrics/column/values_non_null.py](great_expectations/metrics/column/values_non_null.py)
- [great_expectations/metrics/column_pair/column_pair.py](great_expectations/metrics/column_pair/column_pair.py)
- [great_expectations/metrics/metric.py](great_expectations/metrics/metric.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/metrics/multi_column/__init__.py](great_expectations/metrics/multi_column/__init__.py)
- [great_expectations/metrics/multi_column/multi_column.py](great_expectations/metrics/multi_column/multi_column.py)
- [great_expectations/metrics/multi_column/sum_equal.py](great_expectations/metrics/multi_column/sum_equal.py)
- [great_expectations/metrics/query/batch_table.py](great_expectations/metrics/query/batch_table.py)
- [great_expectations/render/renderer/inline_renderer.py](great_expectations/render/renderer/inline_renderer.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [reqs/requirements-dev-bigquery.txt](reqs/requirements-dev-bigquery.txt)
- [tests/datasource/fluent/test_batch.py](tests/datasource/fluent/test_batch.py)
- [tests/expectations/metrics/column_map_metrics/test_column_values_in_set.py](tests/expectations/metrics/column_map_metrics/test_column_values_in_set.py)
- [tests/expectations/metrics/conftest.py](tests/expectations/metrics/conftest.py)
- [tests/expectations/metrics/query_metrics/test_query_metrics.py](tests/expectations/metrics/query_metrics/test_query_metrics.py)
- [tests/expectations/metrics/table_metrics/test_table_head.py](tests/expectations/metrics/table_metrics/test_table_head.py)
- [tests/expectations/metrics/test_metrics_util.py](tests/expectations/metrics/test_metrics_util.py)
- [tests/integration/data_sources_and_expectations/data_sources/test_redshift.py](tests/integration/data_sources_and_expectations/data_sources/test_redshift.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_column_quantile_values_to_be_between.py](tests/integration/data_sources_and_expectations/expectations/test_expect_column_quantile_values_to_be_between.py)
- [tests/integration/data_sources_and_expectations/expectations/test_unexpected_rows_expectation.py](tests/integration/data_sources_and_expectations/expectations/test_unexpected_rows_expectation.py)
- [tests/integration/metrics/multi_column/__init__.py](tests/integration/metrics/multi_column/__init__.py)
- [tests/integration/metrics/query/test_data_source_table.py](tests/integration/metrics/query/test_data_source_table.py)
- [tests/metrics/test_metric.py](tests/metrics/test_metric.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



The Metrics System is the computational backbone of Great Expectations (GX). It decouples the definition of "what to measure" (Metrics) from "how to verify it" (Expectations). Metrics provide a standardized way to query data backends—including Pandas, SQLAlchemy, and Spark—while allowing for complex dependency resolution and query optimization.

## Core Abstractions

Metrics are defined using `MetricProvider` classes and are requested via `MetricConfiguration` objects.

### MetricConfiguration
A `MetricConfiguration` is a descriptor that uniquely identifies a metric instance by its name and the specific domain/values it applies to [great_expectations/validator/metric_configuration.py:1-26]().
*   **Metric Name**: The global identifier (e.g., `column.mean`).
*   **Metric Domain Kwargs**: Define the scope of the data (e.g., `batch_id`, `column`).
*   **Metric Value Kwargs**: Parameters for the calculation (e.g., `bins` for a histogram, `quantiles` for quantile values).

### MetricProvider
`MetricProvider` is the base class for all metric implementations [great_expectations/expectations/metrics/metric_provider.py:112-137](). It uses the `MetaMetricProvider` metaclass to automatically register metrics into a global registry when the class is defined [great_expectations/expectations/metrics/metric_provider.py:144-187]().

| Provider Type | Purpose | Key Decorators |
| :--- | :--- | :--- |
| `TableMetricProvider` | Metrics concerning the whole table (e.g., row count). | `@metric_value` |
| `ColumnAggregateMetricProvider` | Metrics that aggregate a column into a single value (e.g., mean, max). | `@column_aggregate_value`, `@column_aggregate_partial` |
| `MapMetricProvider` | Metrics evaluated per-row, usually returning a boolean or count of violations. | `@column_condition_partial` |
| `QueryMetricProvider` | Metrics that wrap custom SQL queries. | N/A |

### Registration and Discovery
The `great_expectations/expectations/registry.py` module maintains the `_registered_metrics` dictionary. Core metrics are loaded via `register_core_metrics()` which imports the `great_expectations.expectations.metrics` package [great_expectations/expectations/registry.py:164-187]().

**Sources:** [great_expectations/expectations/metrics/metric_provider.py:112-187](), [great_expectations/expectations/registry.py:42-54](), [great_expectations/expectations/metrics/column_aggregate_metric_provider.py:42-126](), [great_expectations/expectations/metrics/query_metric_provider.py:116-137]().

---

## Metric Resolution Pipeline

The `Validator` orchestrates metric computation using a `MetricsCalculator` and a `ValidationGraph`.

### Natural Language to Code Entity Space: Metric Resolution
This diagram shows how an Expectation's natural language requirement (e.g., "The mean must be 10") is translated into code entities for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Expect column mean to be between 5 and 15'"]
    end

    subgraph "Code Entity Space"
        EC["ExpectationConfiguration"]
        VD["ValidationDependencies"]
        MC["MetricConfiguration"]
        VG["ValidationGraph"]
        MCalc["MetricsCalculator"]
        EE["ExecutionEngine"]
    end

    NL --> EC
    EC -- "get_validation_dependencies()" --> VD
    VD -- "contains" --> MC
    MC -- "build_metric_dependency_graph()" --> VG
    VG -- "resolve()" --> MCalc
    MCalc -- "resolve_metric_bundle()" --> EE
```
**Sources:** [great_expectations/validator/validator.py:90-128](), [great_expectations/validator/validation_graph.py:127-181](), [great_expectations/validator/metrics_calculator.py:148-180]().

### ValidationGraph and Dependency Resolution
The `ValidationGraph` resolves complex metric dependencies (e.g., a "mean" metric might depend on "sum" and "count" metrics).
1.  **Graph Construction**: `build_metric_dependency_graph` recursively identifies requirements using `MetricProvider.get_evaluation_dependencies` [great_expectations/validator/validation_graph.py:127-181]().
2.  **Edge Creation**: Metrics are linked via `MetricEdge` objects, representing the relationship between a parent metric and its required dependencies [great_expectations/validator/validation_graph.py:61-85]().
3.  **Resolution**: The graph is resolved in topological order. Metrics with no dependencies are computed first [great_expectations/validator/validation_graph.py:206-250]().

**Sources:** [great_expectations/validator/validation_graph.py:61-250]().

---

## Backend Execution

Metrics are implemented using engine-specific decorators that handle the boilerplate of data access.

### Execution Flow
```mermaid
sequenceDiagram
    participant V as Validator
    participant MC as MetricsCalculator
    participant VG as ValidationGraph
    participant EE as SqlAlchemyExecutionEngine
    participant MP as ColumnQuantileValues (MetricProvider)

    V->>MC: get_metric(MetricConfiguration)
    MC->>VG: build_metric_dependency_graph()
    VG->>MP: get_evaluation_dependencies()
    VG-->>MC: Graph Ready
    MC->>EE: resolve_metric_bundle(MetricConfigurations)
    EE->>MP: _sqlalchemy() implementation
    MP-->>EE: SQL Alchemy Expression
    EE->>EE: execute()
    EE-->>V: MetricValue
```
**Sources:** [great_expectations/validator/metrics_calculator.py:117-146](), [great_expectations/expectations/metrics/column_aggregate_metrics/column_quantile_values.py:64-163](), [great_expectations/validator/validation_graph.py:127-154]().

### ColumnAggregateMetricProvider Implementation
Implementations often vary significantly by dialect. For example, `ColumnQuantileValues` provides custom logic for `GXSqlDialect.SQL_SERVER`, `BIGQUERY`, and `SQLITE` within the same `_sqlalchemy` method to account for different window function support [great_expectations/expectations/metrics/column_aggregate_metrics/column_quantile_values.py:85-156]().

### Query Metrics
`QueryMetricProvider` allows users to execute arbitrary SQL. It handles template substitution, allowing the `{batch}` placeholder to be replaced with the actual table name or subquery at runtime [great_expectations/expectations/metrics/query_metric_provider.py:171-196](). It also includes logic to strip top-level `ORDER BY` clauses when wrapping queries in `COUNT(*)` for compatibility with certain SQL dialects [great_expectations/expectations/metrics/query_metric_provider.py:73-89]().

**Sources:** [great_expectations/expectations/metrics/column_aggregate_metrics/column_quantile_values.py:44-163](), [great_expectations/expectations/metrics/query_metric_provider.py:116-196]().

---

## Metrics Calculator
The `MetricsCalculator` is the primary interface used by the `Validator` to fetch values. It provides convenience methods for common metrics:
*   `columns()`: Returns the list of columns for a batch using the `table.columns` metric [great_expectations/validator/metrics_calculator.py:57-80]().
*   `head()`: Returns a sample of data using the `table.head` metric [great_expectations/validator/metrics_calculator.py:82-115]().
*   `get_metrics()`: Resolves a dictionary of `MetricConfiguration` objects into a dictionary of values [great_expectations/validator/metrics_calculator.py:126-146]().

**Sources:** [great_expectations/validator/metrics_calculator.py:33-146]().

---

# Page: Custom Expectations and Diagnostics

# Custom Expectations and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [assets/scripts/build_package_gallery.py](assets/scripts/build_package_gallery.py)
- [ci/constraints-test/py313-min-install.txt](ci/constraints-test/py313-min-install.txt)
- [contrib/cli/README.md](contrib/cli/README.md)
- [contrib/cli/great_expectations_contrib/cli.py](contrib/cli/great_expectations_contrib/cli.py)
- [contrib/cli/great_expectations_contrib/commands.py](contrib/cli/great_expectations_contrib/commands.py)
- [contrib/cli/great_expectations_contrib/package.py](contrib/cli/great_expectations_contrib/package.py)
- [contrib/cli/setup.py](contrib/cli/setup.py)
- [contrib/cli/tests/test_package.py](contrib/cli/tests/test_package.py)
- [docs/docusaurus/docs/core/customize_expectations/_examples/use_sql_to_define_a_custom_expectation.py](docs/docusaurus/docs/core/customize_expectations/_examples/use_sql_to_define_a_custom_expectation.py)
- [docs/docusaurus/docs/core/customize_expectations/define_a_custom_expectation_class.md](docs/docusaurus/docs/core/customize_expectations/define_a_custom_expectation_class.md)
- [docs/docusaurus/docs/core/customize_expectations/use_sql_to_define_a_custom_expectation.md](docs/docusaurus/docs/core/customize_expectations/use_sql_to_define_a_custom_expectation.md)
- [docs/docusaurus/docs/core/define_expectations/_examples/test_an_expectation.py](docs/docusaurus/docs/core/define_expectations/_examples/test_an_expectation.py)
- [docs/docusaurus/docs/core/run_validations/_examples/retrieve_all_unexpected_rows.py](docs/docusaurus/docs/core/run_validations/_examples/retrieve_all_unexpected_rows.py)
- [docs/docusaurus/docs/core/run_validations/retrieve_all_unexpected_rows.md](docs/docusaurus/docs/core/run_validations/retrieve_all_unexpected_rows.md)
- [docs/docusaurus/docs/core/run_validations/run_validations.md](docs/docusaurus/docs/core/run_validations/run_validations.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_BOOLEAN_ONLY.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_BOOLEAN_ONLY.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_BASIC.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_BASIC.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_COMPLETE.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_COMPLETE.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_SUMMARY.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_additional_settings/_SUMMARY.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_optional_key_reference_table.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_optional_key_reference_table.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_result_output_reference_table.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_result_output_reference_table.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_result_verbosity_reference_table.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/_result_verbosity_reference_table.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/choose_a_result_format.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/choose_a_result_format/choose_a_result_format.md)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/expectation_diagnostics/expectation_diagnostics.py](great_expectations/core/expectation_diagnostics/expectation_diagnostics.py)
- [great_expectations/core/expectation_diagnostics/expectation_doctor.py](great_expectations/core/expectation_diagnostics/expectation_doctor.py)
- [great_expectations/core/expectation_diagnostics/supporting_types.py](great_expectations/core/expectation_diagnostics/supporting_types.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [tests/core/test__docs_decorators.py](tests/core/test__docs_decorators.py)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/expectations/test_generate_diagnostic_checklist.py](tests/expectations/test_generate_diagnostic_checklist.py)
- [tests/expectations/test_run_diagnostics.py](tests/expectations/test_run_diagnostics.py)
- [tests/expectations/test_run_diagnostics_supporting_methods.py](tests/expectations/test_run_diagnostics_supporting_methods.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



Custom Expectations allow developers to extend Great Expectations (GX) by defining domain-specific validation logic that is not covered by the built-in library. This page covers the technical implementation of custom Expectations, the diagnostic tools used to verify them, and the infrastructure for publishing them to the Expectation Gallery.

## Creating Custom Expectations

To create a custom Expectation, you must subclass the base `Expectation` class or one of its specialized variants (e.g., `ColumnMapExpectation`, `BatchExpectation`).

### Subclassing and Validation Logic
The core validation logic is typically defined by overriding the `_validate` method or by associating the Expectation with specific metrics.

*   **`Expectation`**: The base class for all Expectations `[great_expectations/expectations/expectation.py:1228-1230]()`.
*   **`_validate`**: A method that receives a dictionary of resolved metrics and returns an `ExpectationValidationResult` `[great_expectations/expectations/expectation.py:1186-1188]()`.
*   **Domain and Success Keys**: Expectations use `domain_keys` to define the data scope (e.g., a specific column) and `success_keys` to define parameters for validation (e.g., a threshold) `[great_expectations/expectations/expectation.py:653-656]()`.

### Data Flow: Custom Expectation Execution
The following diagram illustrates how a custom Expectation interacts with the `Validator` and `ExecutionEngine`.

**Expectation Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Requirement" --> "Expectation Definition"
    end

    subgraph "Code Entity Space"
        "Expectation Definition" --> "CustomExpectationClass[Expectation Subclass]"
        "CustomExpectationClass" --> "metrics[MetricConfiguration]"
        "Validator[Validator.py]" -- "requests" --> "metrics"
        "ExecutionEngine[ExecutionEngine.py]" -- "resolves" --> "MetricValue"
        "MetricValue" -- "passed to" --> "ValidateMethod[_validate]"
        "ValidateMethod" --> "EVR[ExpectationValidationResult]"
    end
```
Sources: `[great_expectations/expectations/expectation.py:1186-1188]()`, `[great_expectations/validator/validator.py:130-131]()`.

---

## Registration and Rendering

### Registering Expectations
Expectations must be registered with the GX registry to be recognized by name during serialization and Data Docs rendering. This is handled by the `register_expectation` decorator `[great_expectations/expectations/registry.py:79-81]()`.

### Custom Renderers
Renderers transform `ExpectationValidationResult` objects into human-readable content for Data Docs.
*   **`@renderer`**: A decorator used to register a method as a specific type of renderer (e.g., `renderer.prescriptive`, `renderer.diagnostic.observed_value`) `[great_expectations/expectations/expectation.py:108-112]()`.
*   **Atomic Renderers**: Newer Expectations use atomic renderers (`AtomicPrescriptiveRendererType`) to provide modular, schema-validated UI components `[great_expectations/render/__init__.py:98-102]()`.

---

## Expectation Diagnostics and ExpectationDoctor

The `ExpectationDoctor` is a diagnostic tool used to inspect the health, completeness, and test coverage of an Expectation class.

### Key Diagnostic Classes
| Class | Role |
| :--- | :--- |
| `ExpectationDoctor` | Orchestrates diagnostic runs on an Expectation instance `[great_expectations/core/expectation_diagnostics/expectation_doctor.py:46-48]()`. |
| `ExpectationDiagnostics` | A dataclass containing the results of a diagnostic run, including docstrings, tests, and engine support `[great_expectations/core/expectation_diagnostics/expectation_diagnostics.py:15-17]()`. |
| `Maturity` | An Enum representing the development stage: `CONCEPT_ONLY`, `EXPERIMENTAL`, `BETA`, or `PRODUCTION` `[contrib/cli/great_expectations_contrib/package.py:71-76]()`. |

### Diagnostic Workflow
The `run_diagnostics()` method on an Expectation class triggers the `ExpectationDoctor` to perform several checks:
1.  **Library Metadata**: Checks for the `library_metadata` attribute `[great_expectations/core/expectation_diagnostics/expectation_doctor.py:28-30]()`.
2.  **Docstring Validation**: Ensures the class has a properly formatted docstring `[great_expectations/core/expectation_diagnostics/expectation_doctor.py:101-103]()`.
3.  **Example Testing**: Executes test cases defined in the `examples` attribute against available `ExecutionEngines` `[great_expectations/core/expectation_diagnostics/expectation_doctor.py:64-66]()`.

**Diagnostic Entity Relationship**
```mermaid
graph LR
    subgraph "Diagnostic Tools"
        "EDoctor[ExpectationDoctor]" -- "inspects" --> "ExpectationObj[Expectation Instance]"
        "EDoctor" -- "generates" --> "EDiag[ExpectationDiagnostics]"
    end

    subgraph "Output Components"
        "EDiag" --> "Checklist[MaturityChecklist]"
        "EDiag" --> "TestResults[ExpectationBackendTestResultCounts]"
        "EDiag" --> "Renderers[ExpectationRendererDiagnostics]"
    end
```
Sources: `[great_expectations/core/expectation_diagnostics/expectation_doctor.py:46-48]()`, `[great_expectations/core/expectation_diagnostics/supporting_types.py:11-16]()`.

---

## Contrib Packages and Gallery Infrastructure

GX provides a `contrib/` directory and a dedicated CLI for community-contributed Expectations.

### The Contrib CLI
The `great_expectations_contrib` CLI facilitates the packaging and publication of custom Expectations.
*   **`PackageCompletenessStatus`**: Tracks the count of Expectations in a package by maturity level `[contrib/cli/great_expectations_contrib/package.py:27-32]()`.
*   **`GreatExpectationsContribPackageManifest`**: A manifest file (`package_info.yml`) that defines metadata, owners, and dependencies for a contrib package `[contrib/cli/great_expectations_contrib/package.py:79-88]()`.

### Building the Gallery
The `build_gallery.py` script is used to generate the Expectation Gallery by scanning the codebase for all registered Expectations and their diagnostic reports.
*   **`get_expectations_info_dict`**: Scans `great_expectations/expectations/core/` and `contrib/` for Expectation files `[assets/scripts/build_gallery.py:120-124]()`.
*   **Execution Engine Support**: The script identifies which backends (Pandas, Spark, SQL dialects) each Expectation supports by running diagnostic tests `[assets/scripts/build_gallery.py:50-61]()`.

Sources: `[assets/scripts/build_gallery.py:1-30]()`, `[contrib/cli/great_expectations_contrib/package.py:1-100]()`.

---

# Page: Data Sources and Connectivity

# Data Sources and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/datasource/__init__.py](great_expectations/datasource/__init__.py)
- [great_expectations/datasource/fluent/__init__.py](great_expectations/datasource/fluent/__init__.py)
- [great_expectations/datasource/fluent/fabric_datasource.py](great_expectations/datasource/fluent/fabric_datasource.py)
- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource.json](great_expectations/datasource/fluent/schemas/FabricDatasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLServerDatasource.json](great_expectations/datasource/fluent/schemas/SQLServerDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/sources.pyi](great_expectations/datasource/fluent/sources.pyi)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/datasource/fluent/sql_server_datasource.py](great_expectations/datasource/fluent/sql_server_datasource.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_fabric_datasource.py](tests/datasource/fluent/test_fabric_datasource.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/datasource/fluent/test_sql_server_datasource.py](tests/datasource/fluent/test_sql_server_datasource.py)

</details>



This page provides a high-level overview of the Fluent Datasource API, the modern interface for connecting Great Expectations (GX) to external data systems. The Fluent API utilizes a hierarchical structure to navigate from a broad connection down to specific slices of data ready for validation.

## The Fluent Hierarchy

GX organizes connectivity through a four-tier hierarchy. This structure allows for clear separation between connection management, asset definition, and data partitioning.

1.  **`Datasource`**: Represents a connection to a data system (e.g., a PostgreSQL database, an S3 bucket, or a local filesystem). It manages the `ExecutionEngine` required to interact with that system [great_expectations/datasource/fluent/interfaces.py:615-625]().
2.  **`DataAsset`**: A logical collection of data within a Datasource (e.g., a specific SQL table, a set of CSV files matching a regex, or a Spark DataFrame) [great_expectations/datasource/fluent/interfaces.py:174-180]().
3.  **`BatchDefinition`**: A configuration that describes how to slice or partition a `DataAsset` into discrete `Batches` [great_expectations/core/batch_definition.py:22-30]().
4.  **`Batch`**: The actual data object (and its associated metadata) that is passed to a `Validator` for checking against Expectations [great_expectations/datasource/fluent/interfaces.py:75-90]().

### Conceptual to Code Mapping

The following diagram maps natural language data concepts to the specific Fluent API classes used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database / Storage System"]
        B["Table / File Collection"]
        C["Partitioning Logic"]
        D["Data Slice"]
    end

    subgraph "Code Entity Space"
        A1["Datasource"]
        B1["DataAsset"]
        C1["BatchDefinition"]
        D1["Batch"]
    end

    A -- "implements" --> A1
    B -- "implements" --> B1
    C -- "implements" --> C1
    D -- "implements" --> D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
    
    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
**Sources:** [great_expectations/datasource/fluent/interfaces.py:174-650](), [great_expectations/core/batch_definition.py:22-50]()

---

## Supported Backends

Fluent Datasources are categorized by their execution environment and how they access data.

| Category | Key Implementations | Execution Engine |
| :--- | :--- | :--- |
| **SQL** | `PostgresDatasource`, `SnowflakeDatasource`, `SqliteDatasource`, `BigQueryDatasource`, `SQLServerDatasource` | `SqlAlchemyExecutionEngine` |
| **File-based** | `PandasFilesystemDatasource`, `SparkFilesystemDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |
| **Cloud Storage** | `PandasS3Datasource`, `SparkAzureBlobStorageDatasource`, `PandasGoogleCloudStorageDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |
| **In-Memory** | `PandasDatasource`, `SparkDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |

**Sources:** [great_expectations/datasource/fluent/sources.pyi:26-47](), [great_expectations/datasource/fluent/__init__.py:43-112]()

---

## The Batch Retrieval Pipeline

Retrieving data in the Fluent API involves a coordinated flow where the `DataAsset` interacts with a `DataConnector` and the `ExecutionEngine`.

```mermaid
sequenceDiagram
    participant User
    participant BD as BatchDefinition
    participant DA as DataAsset
    participant DC as DataConnector
    participant EE as ExecutionEngine

    User->>BD: get_batch(batch_parameters)
    BD->>DA: get_batch(batch_request)
    DA->>DC: get_batch_data(batch_spec)
    DC->>EE: get_batch_data_and_markers(batch_spec)
    EE-->>DA: BatchData + Markers
    DA-->>User: Batch Object
```
**Sources:** [great_expectations/datasource/fluent/interfaces.py:530-550](), [great_expectations/datasource/fluent/pandas_datasource.py:133-172]()

---

## Detailed Implementation Guides

For deep dives into specific datasource types and the underlying retrieval mechanics, refer to the following child pages:

### [Fluent Datasource Interfaces and Batch Retrieval](#4.1)
Covers the base abstractions including `MetaDatasource` registration, `FluentBaseModel`, and the roles of `Partitioner` and `Sorter` in the batch retrieval pipeline.
*See [Fluent Datasource Interfaces and Batch Retrieval](#4.1) for details.*

### [SQL Datasources](#4.2)
Details SQL-specific assets like `TableAsset` and `QueryAsset`, connection string handling via Pydantic (e.g., `SqlServerDsn`), and dialect-specific implementations for Snowflake, BigQuery, and others.
*See [SQL Datasources](#4.2) for details.*

### [Pandas and Spark Datasources](#4.3)
Explains how GX handles file-based data (Filesystem, S3, GCS) and in-memory DataFrames. Covers dynamic asset generation for `PandasDatasource` using `_generate_pandas_data_asset_models`.
*See [Pandas and Spark Datasources](#4.3) for details.*

**Sources:** [great_expectations/datasource/fluent/interfaces.py:1-50](), [great_expectations/datasource/fluent/sql_datasource.py:1-40](), [great_expectations/datasource/fluent/pandas_datasource.py:44-55]()

---

# Page: Fluent Datasource Interfaces and Batch Retrieval

# Fluent Datasource Interfaces and Batch Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sphinx_api_docs_source/include_exclude_definition.py](docs/sphinx_api_docs_source/include_exclude_definition.py)
- [docs/sphinx_api_docs_source/printable_definition.py](docs/sphinx_api_docs_source/printable_definition.py)
- [docs/sphinx_api_docs_source/public_api_includes.py](docs/sphinx_api_docs_source/public_api_includes.py)
- [docs/sphinx_api_docs_source/public_api_report.py](docs/sphinx_api_docs_source/public_api_report.py)
- [great_expectations/core/http.py](great_expectations/core/http.py)
- [great_expectations/data_context/store/gx_cloud_store_backend.py](great_expectations/data_context/store/gx_cloud_store_backend.py)
- [great_expectations/datasource/fluent/__init__.py](great_expectations/datasource/fluent/__init__.py)
- [great_expectations/datasource/fluent/config.py](great_expectations/datasource/fluent/config.py)
- [great_expectations/datasource/fluent/constants.py](great_expectations/datasource/fluent/constants.py)
- [great_expectations/datasource/fluent/fabric_datasource.py](great_expectations/datasource/fluent/fabric_datasource.py)
- [great_expectations/datasource/fluent/fluent_base_model.py](great_expectations/datasource/fluent/fluent_base_model.py)
- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource.json](great_expectations/datasource/fluent/schemas/FabricDatasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLServerDatasource.json](great_expectations/datasource/fluent/schemas/SQLServerDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/sources.py](great_expectations/datasource/fluent/sources.py)
- [great_expectations/datasource/fluent/sources.pyi](great_expectations/datasource/fluent/sources.pyi)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/datasource/fluent/sql_server_datasource.py](great_expectations/datasource/fluent/sql_server_datasource.py)
- [tests/core/test_http.py](tests/core/test_http.py)
- [tests/datasource/fluent/conftest.py](tests/datasource/fluent/conftest.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_config.py](tests/datasource/fluent/test_config.py)
- [tests/datasource/fluent/test_contexts.py](tests/datasource/fluent/test_contexts.py)
- [tests/datasource/fluent/test_fabric_datasource.py](tests/datasource/fluent/test_fabric_datasource.py)
- [tests/datasource/fluent/test_metadatasource.py](tests/datasource/fluent/test_metadatasource.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/datasource/fluent/test_sql_server_datasource.py](tests/datasource/fluent/test_sql_server_datasource.py)
- [tests/datasource/fluent/test_viral_snippets.py](tests/datasource/fluent/test_viral_snippets.py)

</details>



The Fluent Datasource API represents the modern interface for connecting Great Expectations (GX) to external data systems. It utilizes a hierarchical structure—`Datasource` → `DataAsset` → `BatchDefinition` → `Batch`—to provide a type-safe, discoverable, and configuration-driven approach to data access. This system leverages Pydantic for validation and serialization, ensuring that datasource configurations are both robust and easily persistable.

## Core Abstractions and Hierarchy

The Fluent API is built upon several key classes that manage the lifecycle of data from connection to individual data batches.

### Datasource
The `Datasource` is the top-level entry point. It manages the `ExecutionEngine` and provides a factory for creating `DataAsset` objects.
*   **Implementation**: Defined in `great_expectations.datasource.fluent.interfaces.Datasource` [great_expectations/datasource/fluent/interfaces.py:598-601]().
*   **Execution Engine**: Each datasource maintains an execution engine (e.g., `PandasExecutionEngine`, `SqlAlchemyExecutionEngine`) to perform the actual data processing [great_expectations/datasource/fluent/interfaces.py:660-664]().

### DataAsset
A `DataAsset` represents a specific collection of data within a datasource (e.g., a SQL table, a set of CSV files, or a Spark DataFrame).
*   **Implementation**: Defined in `great_expectations.datasource.fluent.interfaces.DataAsset` [great_expectations/datasource/fluent/interfaces.py:381-384]().
*   **Batch Retrieval**: Assets are responsible for building `BatchRequest` objects via `build_batch_request()` [great_expectations/datasource/fluent/interfaces.py:504-510]().

### BatchDefinition and Batch
*   **BatchDefinition**: A persistent configuration that defines how to slice a `DataAsset` into batches [great_expectations/core/batch_definition.py:34]().
*   **Batch**: The actual object containing the data and metadata retrieved from the source [great_expectations/datasource/fluent/interfaces.py:79-84]().

### Bridge: Natural Language to Code Entities
The following diagram maps user-facing concepts to the specific classes and methods used in the codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Connect to my Postgres DB'"]
        B["'I want the 'Yellow Taxi' table'"]
        C["'Give me data for January 2024'"]
    end

    subgraph "Code Entity Space"
        A1["PostgresDatasource"]
        B1["TableAsset"]
        C1["BatchRequest / BatchDefinition"]
        
        A1 -- "add_table_asset()" --> B1
        B1 -- "build_batch_request(options={'month': 1})" --> C1
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
```
Sources: [great_expectations/datasource/fluent/interfaces.py:381-601](), [great_expectations/datasource/fluent/sources.py:102-141]().

## Type Registration and MetaDatasource

Fluent datasources use a sophisticated registration system to dynamically add factory methods to the `DataContext`.

### MetaDatasource
`MetaDatasource` is a metaclass that intercepts class definitions for datasources and assets. It ensures that every new datasource type is registered in a global lookup table [great_expectations/datasource/fluent/metadatasource.py:20]().

### DataSourceManager
The `DataSourceManager` (accessed via `context.data_sources`) dynamically generates methods like `add_pandas()`, `add_postgres()`, etc., based on registered types [great_expectations/datasource/fluent/sources.py:80-94]().
*   **Registration**: When `register_datasource` is called, it creates CRUD methods (add, update, delete) for that specific type [great_expectations/datasource/fluent/sources.py:102-141]().

**Datasource Registration Flow**
```mermaid
sequenceDiagram
    participant DS as Datasource Class
    participant Meta as MetaDatasource
    participant Mgr as DataSourceManager
    participant Ctx as DataContext

    DS->>Meta: Define class (e.g., PostgresDatasource)
    Meta->>Mgr: register_datasource(PostgresDatasource)
    Note over Mgr: Generates add_postgres(),<br/>update_postgres(), etc.
    Ctx->>Mgr: context.data_sources.add_postgres(...)
    Mgr->>DS: Instantiate and persist
```
Sources: [great_expectations/datasource/fluent/metadatasource.py:20](), [great_expectations/datasource/fluent/sources.py:102-167]().

## Configuration and Variable Substitution

Fluent objects inherit from `FluentBaseModel` (a Pydantic wrapper), which facilitates serialization and configuration handling [great_expectations/datasource/fluent/fluent_base_model.py:15]().

### Config Variable Substitution
GX supports placeholders like `${MY_VAR}` in datasource configurations.
*   **Mechanism**: The `_ConfigurationSubstitutor` is used during serialization and initialization to replace placeholders with values from environment variables or `config_variables.yml` [great_expectations/datasource/fluent/interfaces.py:45]().
*   **Resolution**: Substitution typically happens when the `ExecutionEngine` is initialized or when `dict()` is called on a model with a `config_provider` [great_expectations/datasource/fluent/pandas_datasource.py:138-143]().

## Batch Retrieval Pipeline

Retrieving data follows a strict pipeline from a request to a populated `Batch` object.

### 1. BatchRequest Construction
A `BatchRequest` is created by passing `options` (partitioning keys) to a `DataAsset` [great_expectations/datasource/fluent/interfaces.py:504-510]().

### 2. Partitioning and Sorting
*   **Partitioner**: Defines how data is split (e.g., by column value, datepart). The `PartitionerProtocol` ensures consistency across different data types [great_expectations/datasource/fluent/interfaces.py:133-156]().
*   **Sorter**: Controls the order of batches when multiple batches are returned [great_expectations/datasource/fluent/interfaces.py:118-121]().

### 3. Execution Engine Resolution
The `DataAsset` passes the `BatchRequest` details to the `ExecutionEngine`. For example, in `PandasDatasource`, it builds a `PandasBatchSpec` which the engine uses to load a DataFrame [great_expectations/datasource/fluent/pandas_datasource.py:136-146]().

### 4. Batch Object Creation
The engine returns `BatchData` and `BatchMarkers`, which are wrapped into a `Batch` object along with the original request and metadata [great_expectations/datasource/fluent/pandas_datasource.py:163-172]().

**Batch Retrieval Data Flow**
```mermaid
graph LR
    subgraph "User Interface"
        BR["BatchRequest(options)"]
    end

    subgraph "DataAsset Layer"
        DA["DataAsset.get_batch(BR)"]
        BS["BatchSpec"]
    end

    subgraph "Execution Layer"
        EE["ExecutionEngine"]
        BD["BatchData"]
    end

    BR --> DA
    DA --> BS
    BS --> EE
    EE --> BD
    BD --> B["Batch Object"]
```
Sources: [great_expectations/datasource/fluent/interfaces.py:504-510](), [great_expectations/datasource/fluent/pandas_datasource.py:133-172]().

## Key Classes and Functions Summary

| Class/Function | Role | Source |
| :--- | :--- | :--- |
| `Datasource` | Base class for all fluent connection types. | [interfaces.py:598]() |
| `DataAsset` | Base class for data entities (Tables, Files). | [interfaces.py:381]() |
| `DataSourceManager` | Manages the dynamic `add_<type>` factory methods. | [sources.py:80]() |
| `FluentBaseModel` | Pydantic base for config serialization/validation. | [fluent_base_model.py:15]() |
| `build_batch_request` | Method on `DataAsset` to define data slices. | [interfaces.py:504]() |
| `get_batch` | Executes the request to return a `Batch`. | [pandas_datasource.py:133]() |

Sources: [great_expectations/datasource/fluent/interfaces.py](), [great_expectations/datasource/fluent/sources.py](), [great_expectations/datasource/fluent/fluent_base_model.py](), [great_expectations/datasource/fluent/pandas_datasource.py]().

---

# Page: SQL Datasources

# SQL Datasources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/compatibility/aws.py](great_expectations/compatibility/aws.py)
- [great_expectations/core/config_substitutor.py](great_expectations/core/config_substitutor.py)
- [great_expectations/datasource/fluent/__init__.py](great_expectations/datasource/fluent/__init__.py)
- [great_expectations/datasource/fluent/bigquery_datasource.py](great_expectations/datasource/fluent/bigquery_datasource.py)
- [great_expectations/datasource/fluent/config_str.py](great_expectations/datasource/fluent/config_str.py)
- [great_expectations/datasource/fluent/databricks_sql_datasource.py](great_expectations/datasource/fluent/databricks_sql_datasource.py)
- [great_expectations/datasource/fluent/fabric_datasource.py](great_expectations/datasource/fluent/fabric_datasource.py)
- [great_expectations/datasource/fluent/redshift_datasource.py](great_expectations/datasource/fluent/redshift_datasource.py)
- [great_expectations/datasource/fluent/schemas/BigQueryDatasource.json](great_expectations/datasource/fluent/schemas/BigQueryDatasource.json)
- [great_expectations/datasource/fluent/schemas/BigQueryDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/BigQueryDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/BigQueryDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/BigQueryDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource.json](great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource.json)
- [great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/DatabricksSQLDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource.json](great_expectations/datasource/fluent/schemas/FabricDatasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/PostgresDatasource.json](great_expectations/datasource/fluent/schemas/PostgresDatasource.json)
- [great_expectations/datasource/fluent/schemas/PostgresDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/PostgresDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/PostgresDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/PostgresDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/RedshiftDatasource.json](great_expectations/datasource/fluent/schemas/RedshiftDatasource.json)
- [great_expectations/datasource/fluent/schemas/RedshiftDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/RedshiftDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/RedshiftDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/RedshiftDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLDatasource.json](great_expectations/datasource/fluent/schemas/SQLDatasource.json)
- [great_expectations/datasource/fluent/schemas/SQLDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/SQLDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/SQLDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLServerDatasource.json](great_expectations/datasource/fluent/schemas/SQLServerDatasource.json)
- [great_expectations/datasource/fluent/schemas/SnowflakeDatasource.json](great_expectations/datasource/fluent/schemas/SnowflakeDatasource.json)
- [great_expectations/datasource/fluent/schemas/SqliteDatasource.json](great_expectations/datasource/fluent/schemas/SqliteDatasource.json)
- [great_expectations/datasource/fluent/schemas/SqliteDatasource/SqliteQueryAsset.json](great_expectations/datasource/fluent/schemas/SqliteDatasource/SqliteQueryAsset.json)
- [great_expectations/datasource/fluent/schemas/SqliteDatasource/SqliteTableAsset.json](great_expectations/datasource/fluent/schemas/SqliteDatasource/SqliteTableAsset.json)
- [great_expectations/datasource/fluent/snowflake_datasource.py](great_expectations/datasource/fluent/snowflake_datasource.py)
- [great_expectations/datasource/fluent/sources.pyi](great_expectations/datasource/fluent/sources.pyi)
- [great_expectations/datasource/fluent/sql_datasource.py](great_expectations/datasource/fluent/sql_datasource.py)
- [great_expectations/datasource/fluent/sql_server_datasource.py](great_expectations/datasource/fluent/sql_server_datasource.py)
- [great_expectations/datasource/fluent/sqlite_datasource.py](great_expectations/datasource/fluent/sqlite_datasource.py)
- [great_expectations/execution_engine/sqlalchemy_batch_data.py](great_expectations/execution_engine/sqlalchemy_batch_data.py)
- [great_expectations/execution_engine/sqlalchemy_dialect.py](great_expectations/execution_engine/sqlalchemy_dialect.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_unique.py](great_expectations/expectations/metrics/column_map_metrics/column_values_unique.py)
- [reqs/requirements-dev-databricks.txt](reqs/requirements-dev-databricks.txt)
- [requirements-types.txt](requirements-types.txt)
- [tests/core/test_config_substitutor.py](tests/core/test_config_substitutor.py)
- [tests/data_context/test_data_context_on_teams.py](tests/data_context/test_data_context_on_teams.py)
- [tests/datasource/conftest.py](tests/datasource/conftest.py)
- [tests/datasource/fluent/great_expectations.yml](tests/datasource/fluent/great_expectations.yml)
- [tests/datasource/fluent/test_bigquery_datasource.py](tests/datasource/fluent/test_bigquery_datasource.py)
- [tests/datasource/fluent/test_config_str.py](tests/datasource/fluent/test_config_str.py)
- [tests/datasource/fluent/test_databricks_sql_datasource.py](tests/datasource/fluent/test_databricks_sql_datasource.py)
- [tests/datasource/fluent/test_fabric_datasource.py](tests/datasource/fluent/test_fabric_datasource.py)
- [tests/datasource/fluent/test_postgres_datasource.py](tests/datasource/fluent/test_postgres_datasource.py)
- [tests/datasource/fluent/test_redshift_datasource.py](tests/datasource/fluent/test_redshift_datasource.py)
- [tests/datasource/fluent/test_snowflake_datasource.py](tests/datasource/fluent/test_snowflake_datasource.py)
- [tests/datasource/fluent/test_sql_datasources.py](tests/datasource/fluent/test_sql_datasources.py)
- [tests/datasource/fluent/test_sql_server_datasource.py](tests/datasource/fluent/test_sql_server_datasource.py)
- [tests/datasource/fluent/test_sqlite_datasource.py](tests/datasource/fluent/test_sqlite_datasource.py)
- [tests/execution_engine/test_sqlalchemy_batch_data.py](tests/execution_engine/test_sqlalchemy_batch_data.py)
- [tests/execution_engine/test_sqlalchemy_dialect.py](tests/execution_engine/test_sqlalchemy_dialect.py)
- [tests/integration/fluent/test_sql_datasources.py](tests/integration/fluent/test_sql_datasources.py)
- [tests/integration/test_utils/data_source_config/sql_server.py](tests/integration/test_utils/data_source_config/sql_server.py)

</details>



SQL Datasources provide the connectivity layer between Great Expectations (GX) and relational databases via SQLAlchemy. They leverage the Fluent API to manage the hierarchy of `Datasource` -> `DataAsset` -> `BatchDefinition` -> `Batch`.

### Purpose and Scope
The SQL datasource system abstracts dialect-specific connection logic and query generation. It supports both table-based assets (`TableAsset`) and query-based assets (`QueryAsset`). Key implementations include specialized classes for PostgreSQL, SQLite, Snowflake, BigQuery, Redshift, and MS SQL Server.

---

## Architecture and Data Flow

The SQL datasource lifecycle involves three main stages: connection establishment, asset definition, and batch retrieval.

### Code Entity Space to SQL Space
The following diagram maps internal GX class entities to their corresponding representations in a SQL environment.

**Entity Mapping: GX Core to SQL Backend**
```mermaid
graph TD
    subgraph "GX Code Entity Space"
        DS["SQLDatasource Implementation"]
        TA["TableAsset"]
        QA["QueryAsset"]
        BD["BatchDefinition"]
        PE["SqlAlchemyExecutionEngine"]
    end

    subgraph "SQL Database Space"
        CONN["SQLAlchemy Engine / Connection"]
        TAB["Physical Table / View"]
        QRY["SQL SELECT Statement"]
        ROW["Result Set (Rows)"]
    end

    DS -- "manages" --> CONN
    TA -- "references" --> TAB
    QA -- "wraps" --> QY["SQL Query String"]
    BD -- "partitions" --> ROW
    PE -- "executes" --> QRY
    
    style DS stroke-width:2px
    style PE stroke-width:2px
```
Sources: `[great_expectations/datasource/fluent/sql_datasource.py:66-86]()`, `[great_expectations/execution_engine/sqlalchemy_batch_data.py:18-135]()`

### Data Flow: From Datasource to Batch
1.  **Initialization**: A `SQLDatasource` is created with a `connection_string` or connection details.
2.  **Asset Creation**: A `TableAsset` or `QueryAsset` is added to the datasource.
3.  **Batch Request**: A `BatchRequest` is generated from a `BatchDefinition`.
4.  **Execution**: The `SqlAlchemyExecutionEngine` translates the request into a SQLAlchemy `Selectable` or `TextClause`.
5.  **Data Loading**: `SqlAlchemyBatchData` wraps the resulting engine/query to provide data to the Validator.

Sources: `[great_expectations/datasource/fluent/sql_datasource.py:220-222]()`, `[great_expectations/execution_engine/sqlalchemy_batch_data.py:124-135]()`

---

## Core Classes and Implementation

### SQLDatasource Base Class
The `SQLDatasource` class is the base for all SQL-based datasources. It manages the `SqlAlchemyExecutionEngine` and provides factory methods for assets.

*   **Key Function**: `get_execution_engine()` initializes and returns the engine using the provided connection string and execution engine arguments [great_expectations/datasource/fluent/sql_datasource.py:220-222]().
*   **Case Sensitivity**: The helper `to_lower_if_not_quoted` handles case-insensitivity standards for different DBMS (e.g., Snowflake's preference for uppercase vs SQLAlchemy's lowercase default) [great_expectations/datasource/fluent/sql_datasource.py:151-170]().

### SQL Data Assets
SQL Datasources support two primary asset types:
1.  **`TableAsset`**: References a physical table or view in the database schema [great_expectations/datasource/fluent/sql_datasource.py:16-17]().
2.  **`QueryAsset`**: Defines an asset based on a custom SQL query string, allowing for complex joins or pre-filtering [great_expectations/datasource/fluent/sql_datasource.py:32-33]().

### Dialect Handling
GX uses the `GXSqlDialect` enum to manage behavior across different SQL flavors.

| Dialect | Enum Value | Quote Characters |
| :--- | :--- | :--- |
| PostgreSQL | `postgresql` | `"` `"` |
| SQL Server | `mssql` | `[` `]` |
| MySQL | `mysql` | `` ` `` `` ` `` |
| Snowflake | `snowflake` | `"` `"` |

Sources: `[great_expectations/execution_engine/sqlalchemy_dialect.py:10-32]()`, `[great_expectations/execution_engine/sqlalchemy_dialect.py:67-76]()`

---

## Specialized SQL Datasources

### SnowflakeDatasource
The `SnowflakeDatasource` handles specific Snowflake requirements, such as the `AccountIdentifier` and partner application headers.
*   **Connection Options**: Supports both `connection_string` (DSN) and individual connection details (user, password, account, warehouse, etc.) [great_expectations/datasource/fluent/snowflake_datasource.py:121-155]().
*   **Key Pair Auth**: Supports RSA private key authentication via `private_key` connection arguments [great_expectations/datasource/fluent/snowflake_datasource.py:55-77]().

### SQLServerDatasource & FabricDatasource
The `SQLServerDatasource` provides robust support for Microsoft SQL Server, including specialized authentication methods.
*   **Entra ID Support**: Implements `EntraIDServicePrincipalAuthConnectionDetails` for Azure-native authentication [great_expectations/datasource/fluent/sql_server_datasource.py:114-141]().
*   **Fabric**: The `FabricDatasource` extends SQL Server capabilities for Microsoft Fabric (PowerBI/Synapse) environments [great_expectations/datasource/fluent/fabric_datasource.py:50-52]().

### Other Implementations
*   **`PostgresDatasource`**: Standard PostgreSQL connectivity [great_expectations/datasource/fluent/postgres_datasource.py:42-44]().
*   **`SqliteDatasource`**: Lightweight file-based SQL [great_expectations/datasource/fluent/sqlite_datasource.py:44-45]().
*   **`BigQueryDatasource`**: Google BigQuery integration [great_expectations/datasource/fluent/sources.pyi:27-27]().
*   **`RedshiftDatasource`**: AWS Redshift specialized handling [great_expectations/datasource/fluent/redshift_datasource.py:57-60]().

---

## Connection and Configuration

### Connection Strings and Config Substitution
SQL Datasources utilize `ConfigStr` to allow for environment variable substitution in connection strings. This prevents sensitive credentials from being hardcoded in configuration files.

**Configuration Flow Diagram**
```mermaid
graph LR
    subgraph "Configuration Layer"
        YAML["great_expectations.yml"]
        ENV["Environment Variables"]
    end

    subgraph "GX Core Logic"
        CS["ConfigSubstitutor"]
        DS_CONF["SQLDatasource Configuration"]
    end

    subgraph "Execution Layer"
        SAE["SQLAlchemy Engine"]
    end

    YAML -- "contains ${VAR}" --> CS
    ENV -- "provides value" --> CS
    CS -- "injects" --> DS_CONF
    DS_CONF -- "build_connection_string()" --> SAE
```
Sources: `[great_expectations/datasource/fluent/config_str.py:60-63]()`, `[great_expectations/datasource/fluent/sql_server_datasource.py:52-58]()`, `[tests/datasource/fluent/great_expectations.yml:49-52]()`

### SqlAlchemyBatchData
The `SqlAlchemyBatchData` class is the final object produced when a Batch is retrieved. It contains the logic to handle:
*   **`table_name`**: Direct table access [great_expectations/execution_engine/sqlalchemy_batch_data.py:29-29]().
*   **`query`**: Execution of raw SQL strings [great_expectations/execution_engine/sqlalchemy_batch_data.py:49-49]().
*   **`selectable`**: Execution of SQLAlchemy Core selectable objects [great_expectations/execution_engine/sqlalchemy_batch_data.py:69-69]().
*   **Temporary Tables**: If `create_temp_table` is True, GX will attempt to materialize query results into a temp table for performance [great_expectations/execution_engine/sqlalchemy_batch_data.py:87-87]().

Sources: `[great_expectations/execution_engine/sqlalchemy_batch_data.py:77-135]()`

---

# Page: Pandas and Spark Datasources

# Pandas and Spark Datasources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_azure_blob_storage_datasource.py](great_expectations/datasource/fluent/pandas_azure_blob_storage_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/pandas_dbfs_datasource.py](great_expectations/datasource/fluent/pandas_dbfs_datasource.py)
- [great_expectations/datasource/fluent/pandas_filesystem_datasource.py](great_expectations/datasource/fluent/pandas_filesystem_datasource.py)
- [great_expectations/datasource/fluent/pandas_google_cloud_storage_datasource.py](great_expectations/datasource/fluent/pandas_google_cloud_storage_datasource.py)
- [great_expectations/datasource/fluent/pandas_s3_datasource.py](great_expectations/datasource/fluent/pandas_s3_datasource.py)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/PandasAzureBlobStorageDatasource.json](great_expectations/datasource/fluent/schemas/PandasAzureBlobStorageDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDBFSDatasource.json](great_expectations/datasource/fluent/schemas/PandasDBFSDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/PandasFilesystemDatasource.json](great_expectations/datasource/fluent/schemas/PandasFilesystemDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasGoogleCloudStorageDatasource.json](great_expectations/datasource/fluent/schemas/PandasGoogleCloudStorageDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasS3Datasource.json](great_expectations/datasource/fluent/schemas/PandasS3Datasource.json)
- [great_expectations/datasource/fluent/schemas/SparkAzureBlobStorageDatasource.json](great_expectations/datasource/fluent/schemas/SparkAzureBlobStorageDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDBFSDatasource.json](great_expectations/datasource/fluent/schemas/SparkDBFSDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SparkFilesystemDatasource.json](great_expectations/datasource/fluent/schemas/SparkFilesystemDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkGoogleCloudStorageDatasource.json](great_expectations/datasource/fluent/schemas/SparkGoogleCloudStorageDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkS3Datasource.json](great_expectations/datasource/fluent/schemas/SparkS3Datasource.json)
- [great_expectations/datasource/fluent/spark_azure_blob_storage_datasource.py](great_expectations/datasource/fluent/spark_azure_blob_storage_datasource.py)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/datasource/fluent/spark_dbfs_datasource.py](great_expectations/datasource/fluent/spark_dbfs_datasource.py)
- [great_expectations/datasource/fluent/spark_file_path_datasource.py](great_expectations/datasource/fluent/spark_file_path_datasource.py)
- [great_expectations/datasource/fluent/spark_filesystem_datasource.py](great_expectations/datasource/fluent/spark_filesystem_datasource.py)
- [great_expectations/datasource/fluent/spark_filesystem_datasource.pyi](great_expectations/datasource/fluent/spark_filesystem_datasource.pyi)
- [great_expectations/datasource/fluent/spark_google_cloud_storage_datasource.py](great_expectations/datasource/fluent/spark_google_cloud_storage_datasource.py)
- [great_expectations/datasource/fluent/spark_s3_datasource.py](great_expectations/datasource/fluent/spark_s3_datasource.py)
- [tests/datasource/fluent/data_asset/data_connector/test_azure_blob_storage_data_connector.py](tests/datasource/fluent/data_asset/data_connector/test_azure_blob_storage_data_connector.py)
- [tests/datasource/fluent/data_asset/data_connector/test_dbfs_data_connector.py](tests/datasource/fluent/data_asset/data_connector/test_dbfs_data_connector.py)
- [tests/datasource/fluent/data_asset/data_connector/test_filesystem_data_connector.py](tests/datasource/fluent/data_asset/data_connector/test_filesystem_data_connector.py)
- [tests/datasource/fluent/data_asset/data_connector/test_google_cloud_storage_data_connector.py](tests/datasource/fluent/data_asset/data_connector/test_google_cloud_storage_data_connector.py)
- [tests/datasource/fluent/data_asset/data_connector/test_s3_data_connector.py](tests/datasource/fluent/data_asset/data_connector/test_s3_data_connector.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_pandas_azure_blob_storage_datasource.py](tests/datasource/fluent/test_pandas_azure_blob_storage_datasource.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_dbfs_datasource.py](tests/datasource/fluent/test_pandas_dbfs_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_pandas_google_cloud_storage_datasource.py](tests/datasource/fluent/test_pandas_google_cloud_storage_datasource.py)
- [tests/datasource/fluent/test_pandas_s3_datasource.py](tests/datasource/fluent/test_pandas_s3_datasource.py)
- [tests/datasource/fluent/test_spark_azure_blob_storage_datasource.py](tests/datasource/fluent/test_spark_azure_blob_storage_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/datasource/fluent/test_spark_dbfs_datasource.py](tests/datasource/fluent/test_spark_dbfs_datasource.py)
- [tests/datasource/fluent/test_spark_filesystem_datasource.py](tests/datasource/fluent/test_spark_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_google_cloud_storage_datasource.py](tests/datasource/fluent/test_spark_google_cloud_storage_datasource.py)
- [tests/datasource/fluent/test_spark_s3_datasource.py](tests/datasource/fluent/test_spark_s3_datasource.py)

</details>



This page describes the architecture and implementation of Pandas and Spark-based datasources within the Great Expectations (GX) Fluent API. These datasources support in-memory DataFrames, local filesystem files, and cloud storage providers (S3, GCS, Azure Blob, and DBFS).

## Overview of Data Access Patterns

Pandas and Spark datasources share a common hierarchy: `Datasource` -> `DataAsset` -> `BatchDefinition` -> `Batch`. However, they differ significantly in how they resolve data:
- **In-Memory Assets**: Use `DataFrameAsset` to wrap existing objects in a Python session.
- **File-Based Assets**: Use `DataConnector` implementations to scan paths and generate batches from files (CSV, Parquet, JSON, etc.).

### Entity Relationship: Fluent Datasource to Execution Engine
The following diagram illustrates how high-level Fluent Datasource entities map to the internal Execution Engines and Data Connectors.

**Data Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DS_NAME["'my_pandas_s3'"]
        ASSET_NAME["'yellow_tripdata_csv'"]
        BATCH_DEF["'monthly_partition'"]
    end

    subgraph "Code Entity Space"
        DS["PandasS3Datasource"]
        ASSET["CSVAsset"]
        BD["BatchDefinition"]
        DC["S3DataConnector"]
        EE["PandasExecutionEngine"]
    end

    DS_NAME --> DS
    ASSET_NAME --> ASSET
    BATCH_DEF --> BD
    DS --> EE
    ASSET --> DC
    BD --> ASSET
    DC -.-> EE
```
Sources: [great_expectations/datasource/fluent/pandas_s3_datasource.py:35-53](), [great_expectations/datasource/fluent/interfaces.py:44-54]()

---

## Pandas Datasources

The `PandasDatasource` handles both in-memory DataFrames and a variety of IO-based assets.

### Dynamic Asset Generation
GX uses dynamic model generation to create asset types that match Pandas' `read_*` methods. This ensures that the arguments available in `PandasDatasource.add_csv_asset()` or `add_parquet_asset()` stay in sync with the installed Pandas version [great_expectations/datasource/fluent/pandas_datasource.py:44-46]().

Supported dynamic assets include:
- `CSVAsset`, `ParquetAsset`, `JSONAsset`, `ExcelAsset`, `SQLAsset`, `TableAsset`, and others [great_expectations/datasource/fluent/pandas_datasource.pyi:102-121]().

### DataFrameAsset (In-Memory)
The `DataFrameAsset` is designed for data already loaded into memory. Unlike file-based assets, it does not use a `DataConnector`. Instead, the `dataframe` object is passed during the `build_batch_request` or `get_batch` call [great_expectations/datasource/fluent/pandas_datasource.py:121-126]().

**Key Functions:**
- `get_batch()`: Retrieves the data and markers from the `PandasExecutionEngine` [great_expectations/datasource/fluent/pandas_datasource.py:133-172]().
- `_get_reader_method()`: For IO assets, this returns the string name of the Pandas read function (e.g., `"read_csv"`) [great_expectations/datasource/fluent/pandas_datasource.py:111-115]().

Sources: [great_expectations/datasource/fluent/pandas_datasource.py:87-172](), [great_expectations/datasource/fluent/pandas_datasource.pyi:123-137]()

---

## Spark Datasources

The `_SparkDatasource` base class manages the `SparkSession` lifecycle and provides the interface for Spark-backed data assets [great_expectations/datasource/fluent/spark_datasource.py:73-80]().

### Spark Execution Engine Integration
The `SparkDatasource` initializes a `SparkDFExecutionEngine`. It can be configured to reuse an existing `SparkContext` or start a new one based on the `spark_config` provided [great_expectations/datasource/fluent/spark_datasource.py:121-128]().

### Spark File Path Assets
Spark datasources support several file formats via specialized asset classes:
- `CSVAsset`, `ParquetAsset`, `DeltaAsset`, `JSONAsset`, `ORCAsset`, and `TextAsset` [tests/datasource/fluent/test_spark_filesystem_datasource.py:25-48]().
- These assets support directory-level loading (e.g., `DirectoryCSVAsset`), allowing Spark to read a folder of partitioned files as a single asset [tests/datasource/fluent/test_spark_filesystem_datasource.py:27-28]().

Sources: [great_expectations/datasource/fluent/spark_datasource.py:73-152](), [tests/datasource/fluent/test_spark_filesystem_datasource.py:25-60]()

---

## Cloud Storage and Filesystem Variants

GX provides specialized datasources for cloud providers that inherit from either `_PandasFilePathDatasource` or `_SparkFilePathDatasource`.

### Cloud Storage Implementations
| Provider | Pandas Implementation | Spark Implementation | Key Configuration |
| :--- | :--- | :--- | :--- |
| **Local FS** | `PandasFilesystemDatasource` | `SparkFilesystemDatasource` | `base_directory` |
| **S3** | `PandasS3Datasource` | `SparkS3Datasource` | `bucket`, `boto3_options` |
| **Azure** | `PandasAzureBlobStorageDatasource` | `SparkAzureBlobStorageDatasource` | `azure_options`, `conn_str` |
| **GCS** | `PandasGoogleCloudStorageDatasource`| `SparkGoogleCloudStorageDatasource` | `bucket`, `gcs_options` |
| **DBFS** | `PandasDBFSDatasource` | `SparkDBFSDatasource` | `base_directory` |

### Data Connectors and Path Mapping
File-based assets use a `DataConnector` to resolve file paths into batches. For example, the `S3DataConnector` uses the `boto3` client to list objects in a bucket based on a prefix and regex [great_expectations/datasource/fluent/pandas_s3_datasource.py:151-161]().

**Batch Retrieval Flow**
```mermaid
sequenceDiagram
    participant User
    participant Asset as DataAsset (e.g. CSVAsset)
    participant DC as DataConnector (e.g. S3DataConnector)
    participant EE as ExecutionEngine (Pandas/Spark)

    User->>Asset: get_batch(batch_request)
    Asset->>DC: get_matched_data_references()
    DC-->>Asset: List of file paths/keys
    Asset->>EE: get_batch_data_and_markers(batch_spec)
    EE->>EE: reader_fn(path, **reader_options)
    EE-->>Asset: BatchData object
    Asset-->>User: Batch object
```
Sources: [great_expectations/datasource/fluent/pandas_s3_datasource.py:135-174](), [great_expectations/datasource/fluent/pandas_datasource.py:133-146](), [great_expectations/datasource/fluent/spark_azure_blob_storage_datasource.py:141-165]()

---

## Partitioning Strategies

Partitioning allows users to split a large `DataAsset` into multiple `Batches`.

### Column Partitioning
Used primarily for in-memory or SQL-like assets where data is filtered by column values.
- `ColumnPartitionerYearly`, `ColumnPartitionerMonthly`, `ColumnPartitionerDaily` [tests/datasource/fluent/data_asset/test_data_asset.py:79-82]().

### Path/FileName Partitioning
Used for file-based assets where the file structure itself represents the partitions.
- **Regex-based**: Assets like `CSVAsset` use a `batching_regex` to capture groups from file paths (e.g., `yellow_tripdata_sample_(?P<year>\d{4})-(?P<month>\d{2}).csv`) [tests/datasource/fluent/test_pandas_filesystem_datasource.py:165]().
- **Standard Partitioners**: `FileNamePartitionerMonthly`, `FileNamePartitionerYearly` [tests/datasource/fluent/test_spark_filesystem_datasource.py:22-23]().

### Batch Definitions
A `BatchDefinition` associates a `DataAsset` with a specific `Partitioner`. This allows for persistent, named configurations that can be reused to retrieve specific slices of data [tests/datasource/fluent/data_asset/test_data_asset.py:67-83]().

Sources: [great_expectations/datasource/fluent/interfaces.py:133-190](), [tests/datasource/fluent/data_asset/test_data_asset.py:77-83](), [tests/datasource/fluent/test_pandas_filesystem_datasource.py:163-167]()

---

# Page: Execution Engines

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)

</details>



The **Execution Engine** layer is the computational heart of Great Expectations (GX). It abstracts the underlying data processing backend (Pandas, Spark, or SQL) so that Expectations and Metrics can be defined once and executed across different environments. 

The primary responsibility of an `ExecutionEngine` is to resolve `MetricConfiguration` requests into actual `MetricValue` results by interacting with `BatchData`.

### Core Architecture

The `ExecutionEngine` base class defines the interface for loading batches, sampling, partitioning, and resolving metrics [great_expectations/execution_engine/execution_engine.py:126-154]().

#### Metric Translation Flow
When a `Validator` needs to compute a metric, it passes a `MetricConfiguration` to the engine. The engine then:
1.  Identifies the `MetricProvider` registered for that metric name [great_expectations/execution_engine/execution_engine.py:30]().
2.  Determines the **Domain** (e.g., a specific column or the whole table) using `domain_kwargs`.
3.  Executes the backend-specific computation (e.g., a SQLAlchemy query or a Pandas `apply`).

#### Entity Relationship: From Request to Result
This diagram illustrates how high-level metric requests are mapped to code entities within the engine layer.

**Metric Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Calculate the max of column A'"]
        BACKEND["'Run this on my SQL database'"]
    end

    subgraph "Code Entity Space"
        MC["MetricConfiguration"]
        EE["ExecutionEngine (Base Class)"]
        SAEE["SqlAlchemyExecutionEngine"]
        BD["SqlAlchemyBatchData"]
        MP["MetricProvider"]
        MV["MetricValue (Result)"]

        MC -- "Defines name & domain" --> EE
        EE -- "Subclassed by" --> SAEE
        SAEE -- "References" --> BD
        SAEE -- "Look up" --> MP
        MP -- "Computes" --> MV
    end

    REQ -.-> MC
    BACKEND -.-> SAEE
```
**Sources:** [great_expectations/execution_engine/execution_engine.py:84-123](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:84-88]()

---

### Key Engine Implementations

GX provides three primary engine implementations, each optimized for its respective backend.

| Engine | Backend | Key Feature |
| :--- | :--- | :--- |
| `PandasExecutionEngine` | In-memory Python | Immediate execution using standard Pandas API [great_expectations/execution_engine/pandas_execution_engine.py:84-117](). |
| `SparkDFExecutionEngine` | Apache Spark | Distributed computation using `pyspark.sql.DataFrame` [great_expectations/execution_engine/sparkdf_execution_engine.py:118-146](). |
| `SqlAlchemyExecutionEngine` | SQL Databases | Translates metrics into SQL queries via SQLAlchemy `selectable` objects [great_expectations/execution_engine/sqlalchemy_execution_engine.py:228-260](). |

#### Engine Inheritance and Components
Each engine utilizes specialized components for data partitioning and sampling.

```mermaid
graph DT
    subgraph "ExecutionEngine Hierarchy"
        Base["ExecutionEngine (ABC)"]
        Pandas["PandasExecutionEngine"]
        Spark["SparkDFExecutionEngine"]
        SQL["SqlAlchemyExecutionEngine"]
    end

    Base <|-- Pandas
    Base <|-- Spark
    Base <|-- SQL

    subgraph "Internal Components"
        P_Part["PandasDataPartitioner"]
        S_Part["SparkDataPartitioner"]
        SQL_Part["SqlAlchemyDataPartitioner"]
    end

    Pandas --> P_Part
    Spark --> S_Part
    SQL --> SQL_Part
```
**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:151-152](), [great_expectations/execution_engine/sparkdf_execution_engine.py:55-60](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:53-58]()

---

### Metric Bundling and Optimization

One of the most critical roles of the `ExecutionEngine` is performance optimization. 

*   **Deferred Execution (SQL & Spark):** These engines support "bundling." Multiple metrics (like `column.max`, `column.min`, and `column.mean`) can be combined into a single query or Spark job to minimize data passes [great_expectations/execution_engine/execution_engine.py:139-142]().
*   **Immediate Execution (Pandas):** Computations are executed immediately as they are requested [great_expectations/execution_engine/execution_engine.py:142]().

For details on SQL optimization and dialect handling, see [SQLAlchemy Execution Engine](#5.1).

---

### Data Handling and Cloud Storage

Execution engines are responsible for translating cloud storage URLs (S3, GCS, Azure) into a format the backend can read. 

*   **Pandas:** Uses `boto3`, `google-cloud-storage`, or `azure-storage-blob` to stream data into memory [great_expectations/execution_engine/pandas_execution_engine.py:154-200]().
*   **Spark:** Configures the `SparkSession` to handle protocols like `s3a://` or `wasbs://` [great_expectations/execution_engine/sparkdf_execution_engine.py:42-43]().

For details on cloud storage initialization and reader functions, see [Pandas and Spark Execution Engines](#5.2).

### Sources:
- [great_expectations/execution_engine/execution_engine.py:1-180]()
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py:1-100]()
- [great_expectations/execution_engine/pandas_execution_engine.py:84-200]()
- [great_expectations/execution_engine/sparkdf_execution_engine.py:118-180]()

---

# Page: SQLAlchemy Execution Engine

# SQLAlchemy Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/compatibility/sqlalchemy.py](great_expectations/compatibility/sqlalchemy.py)
- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_batch_data.py](great_expectations/execution_engine/sqlalchemy_batch_data.py)
- [great_expectations/execution_engine/sqlalchemy_dialect.py](great_expectations/execution_engine/sqlalchemy_dialect.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/metrics/column_map_metrics/column_values_unique.py](great_expectations/expectations/metrics/column_map_metrics/column_values_unique.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/datasource/conftest.py](tests/datasource/conftest.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_batch_data.py](tests/execution_engine/test_sqlalchemy_batch_data.py)
- [tests/execution_engine/test_sqlalchemy_dialect.py](tests/execution_engine/test_sqlalchemy_dialect.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/data_sources_and_expectations/test_canonical_expectations.py](tests/integration/data_sources_and_expectations/test_canonical_expectations.py)
- [tests/integration/data_sources_and_expectations/test_test_performance.py](tests/integration/data_sources_and_expectations/test_test_performance.py)
- [tests/integration/fluent/test_sql_datasources.py](tests/integration/fluent/test_sql_datasources.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)
- [tests/integration/test_utils/data_source_config/__init__.py](tests/integration/test_utils/data_source_config/__init__.py)
- [tests/integration/test_utils/data_source_config/base.py](tests/integration/test_utils/data_source_config/base.py)
- [tests/integration/test_utils/data_source_config/big_query.py](tests/integration/test_utils/data_source_config/big_query.py)
- [tests/integration/test_utils/data_source_config/databricks.py](tests/integration/test_utils/data_source_config/databricks.py)
- [tests/integration/test_utils/data_source_config/mysql.py](tests/integration/test_utils/data_source_config/mysql.py)
- [tests/integration/test_utils/data_source_config/pandas_data_frame.py](tests/integration/test_utils/data_source_config/pandas_data_frame.py)
- [tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py](tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/postgres.py](tests/integration/test_utils/data_source_config/postgres.py)
- [tests/integration/test_utils/data_source_config/redshift.py](tests/integration/test_utils/data_source_config/redshift.py)
- [tests/integration/test_utils/data_source_config/snowflake.py](tests/integration/test_utils/data_source_config/snowflake.py)
- [tests/integration/test_utils/data_source_config/spark_filesystem_csv.py](tests/integration/test_utils/data_source_config/spark_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/sql.py](tests/integration/test_utils/data_source_config/sql.py)
- [tests/integration/test_utils/data_source_config/sql_server.py](tests/integration/test_utils/data_source_config/sql_server.py)
- [tests/integration/test_utils/data_source_config/sqlite.py](tests/integration/test_utils/data_source_config/sqlite.py)

</details>



The `SqlAlchemyExecutionEngine` is the core component responsible for translating Great Expectations (GX) metrics and validations into SQLAlchemy-compatible queries. Unlike the Pandas engine, which performs immediate in-memory computations, the SQLAlchemy engine leverages deferred execution, allowing for query optimization and bundling of multiple metrics into a single database round-trip [great_expectations/execution_engine/execution_engine.py:139-143]().

### Engine Initialization

The `SqlAlchemyExecutionEngine` can be initialized through several pathways, typically mediated by a `SQLDatasource`. It supports connection via connection strings, credential dictionaries, or existing SQLAlchemy `Engine` objects [great_expectations/execution_engine/sqlalchemy_execution_engine.py:228-266]().

| Initialization Method | Description |
| :--- | :--- |
| `connection_string` | A standard SQLAlchemy URL string (e.g., `postgresql://user:pass@host/db`) [great_expectations/execution_engine/sqlalchemy_execution_engine.py:230](). |
| `credentials` | A dictionary containing connection parameters like `drivername`, `username`, `password`, `host`, `port`, and `database` [great_expectations/execution_engine/sqlalchemy_execution_engine.py:231](). |
| `url` | A `sqlalchemy.engine.url.URL` object [great_expectations/execution_engine/sqlalchemy_execution_engine.py:232](). |
| `engine` | An existing `sqlalchemy.engine.Engine` instance [great_expectations/execution_engine/sqlalchemy_execution_engine.py:233](). |

**Dialect Persistence:** Certain dialects, such as SQLite, SQL Server, BigQuery, and Databricks, require a persisted connection during the engine's lifecycle to maintain temporary tables or session state [great_expectations/execution_engine/sqlalchemy_execution_engine.py:177-183]().

**Sources:** [great_expectations/execution_engine/sqlalchemy_execution_engine.py:228-300](), [tests/execution_engine/test_sqlalchemy_execution_engine.py:74-110]()

---

### Metric Resolution and Bundling

The primary responsibility of the engine is `resolve_metrics`. For SQLAlchemy, this involves a specialized optimization called **Metric Bundling**.

#### The Bundling Process
1.  **Metric Identification:** The engine receives a set of `MetricConfiguration` objects to resolve.
2.  **Provider Lookup:** It identifies the `MetricProvider` for each metric [great_expectations/execution_engine/execution_engine.py:30-30]().
3.  **Bundle Construction:** Metrics that share the same `compute_domain_kwargs` (e.g., the same table and row filters) are bundled together [great_expectations/execution_engine/sqlalchemy_execution_engine.py:794-810]().
4.  **Query Generation:** The engine calls `resolve_metric_bundle`, which aggregates multiple metric functions into a single SQL `SELECT` statement [great_expectations/execution_engine/sqlalchemy_execution_engine.py:820-850]().
5.  **Execution:** The combined query is executed, and the results are unbundled and returned to the `Validator`.

#### Diagram: SQL Metric Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["'Calculate Mean and Max of Column A'"]
    end

    subgraph "Code Entity Space"
        VC["Validator.resolve_metrics()"]
        SEE["SqlAlchemyExecutionEngine"]
        MB["MetricBundle"]
        SA_FUNC["sqlalchemy.func"]
        
        VC -->|"List[MetricConfiguration]"| SEE
        SEE -->|"group by domain"| MB
        MB -->|"aggregate"| SA_FUNC
        SA_FUNC -->|"execute()"| DB[("SQL Database")]
    end
    
    Req -.-> VC
```
**Sources:** [great_expectations/execution_engine/sqlalchemy_execution_engine.py:794-870](), [great_expectations/execution_engine/execution_engine.py:139-143]()

---

### SqlAlchemyBatchData

`SqlAlchemyBatchData` acts as a wrapper around the data being validated. It represents a specific "Batch" of data within the database [great_expectations/execution_engine/sqlalchemy_batch_data.py:18-20]().

It supports three primary ways of defining data:
1.  **Table Name:** A direct reference to a table and optional schema [great_expectations/execution_engine/sqlalchemy_batch_data.py:126-126]().
2.  **Query:** A raw SQL string that is executed (often as a subselect or temporary table) [great_expectations/execution_engine/sqlalchemy_batch_data.py:127-127]().
3.  **Selectable:** A SQLAlchemy `Selectable` or `TextClause` object [great_expectations/execution_engine/sqlalchemy_batch_data.py:128-128]().

**Temporary Tables:** When using queries or selectables, the engine can be configured to create a temporary table (`create_temp_table=True`) to improve performance for subsequent metric calculations [great_expectations/execution_engine/sqlalchemy_batch_data.py:108-111]().

**Sources:** [great_expectations/execution_engine/sqlalchemy_batch_data.py:77-150](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:85-87]()

---

### GXSqlDialect and Dialect Handling

The `GXSqlDialect` enum provides a unified way to reference supported SQL backends. The engine uses this to apply dialect-specific logic for identifiers, types, and query syntax [great_expectations/execution_engine/sqlalchemy_dialect.py:12-30]().

#### Dialect-Specific Logic
*   **Snowflake:** Explicitly registers the `snowflake-sqlalchemy` dialect if not automatically detected [great_expectations/execution_engine/sqlalchemy_execution_engine.py:148-152]().
*   **BigQuery:** Handles specific identifier quoting and registers the `sqlalchemy-bigquery` dialect [great_expectations/execution_engine/sqlalchemy_execution_engine.py:154-162]().
*   **MSSQL:** Manages specific behaviors for temporary tables (e.g., `#` prefixing) and `SELECT INTO` syntax [great_expectations/execution_engine/sqlalchemy_batch_data.py:51-54]().
*   **Databricks:** Limits the number of parameters per query to 256 to avoid backend constraints [great_expectations/execution_engine/sqlalchemy_execution_engine.py:127-127]().
*   **Redshift:** Inherits much of the PostgreSQL logic but handles specific distribution and sort key metadata.

#### Diagram: Dialect Translation
```mermaid
graph LR
    subgraph "Dialect Enum"
        GXSD["GXSqlDialect"]
    end

    subgraph "Backend Implementations"
        SF["SnowflakeDialect"]
        BQ["BigQueryDialect"]
        PG["PostgresDialect"]
        MS["MSSQLDialect"]
    end

    GXSD -->|"SNOWFLAKE"| SF
    GXSD -->|"BIGQUERY"| BQ
    GXSD -->|"POSTGRESQL"| PG
    GXSD -->|"MSSQL"| MS
```
**Sources:** [great_expectations/execution_engine/sqlalchemy_dialect.py:1-40](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:140-168]()

---

### Data Partitioning and Sampling

The engine delegates data subsetting tasks to the `SqlAlchemyDataPartitioner` and `SqlAlchemyDataSampler`.

*   **SqlAlchemyDataPartitioner:** Used to split data into batches based on column values (e.g., `partition_on_year_and_month`) [great_expectations/execution_engine/sqlalchemy_execution_engine.py:53-55]().
*   **SqlAlchemyDataSampler:** Used to limit the amount of data processed during validation (e.g., `_sample_using_limit` or `_sample_using_random`) [great_expectations/execution_engine/sqlalchemy_execution_engine.py:56-58]().

These components generate SQLAlchemy `where` clauses or `limit` statements that are injected into the `SqlAlchemyBatchData` selectable [great_expectations/execution_engine/sqlalchemy_execution_engine.py:650-680]().

**Sources:** [great_expectations/execution_engine/sqlalchemy_execution_engine.py:53-58](), [tests/execution_engine/test_sqlalchemy_execution_engine.py:80-87]()

---

# Page: Pandas and Spark Execution Engines

# Pandas and Spark Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/compatibility/sqlalchemy.py](great_expectations/compatibility/sqlalchemy.py)
- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/data_sources_and_expectations/test_canonical_expectations.py](tests/integration/data_sources_and_expectations/test_canonical_expectations.py)
- [tests/integration/data_sources_and_expectations/test_test_performance.py](tests/integration/data_sources_and_expectations/test_test_performance.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)
- [tests/integration/test_utils/data_source_config/__init__.py](tests/integration/test_utils/data_source_config/__init__.py)
- [tests/integration/test_utils/data_source_config/base.py](tests/integration/test_utils/data_source_config/base.py)
- [tests/integration/test_utils/data_source_config/big_query.py](tests/integration/test_utils/data_source_config/big_query.py)
- [tests/integration/test_utils/data_source_config/databricks.py](tests/integration/test_utils/data_source_config/databricks.py)
- [tests/integration/test_utils/data_source_config/mysql.py](tests/integration/test_utils/data_source_config/mysql.py)
- [tests/integration/test_utils/data_source_config/pandas_data_frame.py](tests/integration/test_utils/data_source_config/pandas_data_frame.py)
- [tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py](tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/postgres.py](tests/integration/test_utils/data_source_config/postgres.py)
- [tests/integration/test_utils/data_source_config/redshift.py](tests/integration/test_utils/data_source_config/redshift.py)
- [tests/integration/test_utils/data_source_config/snowflake.py](tests/integration/test_utils/data_source_config/snowflake.py)
- [tests/integration/test_utils/data_source_config/spark_filesystem_csv.py](tests/integration/test_utils/data_source_config/spark_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/sql.py](tests/integration/test_utils/data_source_config/sql.py)
- [tests/integration/test_utils/data_source_config/sqlite.py](tests/integration/test_utils/data_source_config/sqlite.py)

</details>



The `PandasExecutionEngine` and `SparkDFExecutionEngine` provide the computational backend for Great Expectations when working with in-memory DataFrames or distributed Spark clusters. These engines are responsible for loading data from various sources (local filesystems, S3, GCS, Azure), managing the underlying data objects, and resolving metrics by executing operations directly on Pandas or Spark DataFrames.

## Engine Architecture and Implementation

Both engines inherit from the base `ExecutionEngine` class, which defines the interface for batch loading and metric resolution [great_expectations/execution_engine/execution_engine.py:125-154](). While the `SqlAlchemyExecutionEngine` relies on deferred execution and query bundling, the Pandas engine performs immediate execution, and the Spark engine utilizes Spark's lazy evaluation and distributed execution plan.

### Data Flow: Natural Language to Code Entity Space

The following diagram maps the high-level data loading and filtering concepts to the specific classes and methods implemented in the Pandas and Spark engines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Batch Data"]
        B["Cloud Storage Access"]
        C["Row Filtering"]
        D["Metric Computation"]
    end

    subgraph "Code Entity Space"
        A --> E["get_batch_data_and_markers()"]
        E --> F["_get_reader_fn()"]
        
        B --> G["_instantiate_s3_client()"]
        B --> H["_instantiate_gcs_client()"]
        B --> I["_instantiate_azure_client()"]
        
        C --> J["get_domain_records()"]
        J --> K["df.query() (Pandas)"]
        J --> L["df.filter() (Spark)"]
        
        D --> M["resolve_metrics()"]
    end

    style E stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:84-153](), [great_expectations/execution_engine/sparkdf_execution_engine.py:117-180](), [great_expectations/execution_engine/execution_engine.py:125-145]()

---

## Batch Data Loading and Reader Selection

Both engines use a `BatchSpec` to determine how to retrieve data. The `get_batch_data_and_markers` method is the entry point for this process.

### Reader Function Selection
The engines dynamically select a reader function based on the file extension or an explicit `reader_method` provided in the `BatchSpec`.

*   **Pandas:** Uses `_get_reader_fn` to map extensions like `.csv`, `.xlsx`, `.sas7bdat` to `pd.read_csv`, `pd.read_excel`, etc. [great_expectations/execution_engine/pandas_execution_engine.py:530-565]().
*   **Spark:** Uses `_get_reader_fn` to access `spark.read` methods such as `spark.read.csv` or `spark.read.parquet` [great_expectations/execution_engine/sparkdf_execution_engine.py:545-580]().

### Cloud Storage Client Initialization
For cloud-based assets (S3, GCS, Azure), the engines initialize the respective SDK clients using options provided in the engine configuration:

| Storage | Client Class / Library | Initialization Method |
| :--- | :--- | :--- |
| **S3** | `boto3.client("s3")` | `_instantiate_s3_client` [great_expectations/execution_engine/pandas_execution_engine.py:167-171]() |
| **GCS** | `google.cloud.storage.Client` | `_instantiate_gcs_client` [great_expectations/execution_engine/pandas_execution_engine.py:173-200]() |
| **Azure** | `azure.storage.blob.BlobServiceClient` | `_instantiate_azure_client` [great_expectations/execution_engine/pandas_execution_engine.py:154-165]() |

**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:124-200](), [great_expectations/execution_engine/sparkdf_execution_engine.py:545-580]()

---

## Spark Session Management and Persistence

The `SparkDFExecutionEngine` manages the lifecycle of the `SparkSession`. It attempts to reuse existing sessions where possible but can restart the context if `spark_config` changes are detected in local environments [great_expectations/execution_engine/sparkdf_execution_engine.py:110-131]().

### The `persist` Flag
The engine includes a `persist` parameter (defaulting to `True`). When data is loaded into the engine, this flag determines whether the underlying Spark DataFrame should be persisted in memory/disk to optimize multiple metric computations [great_expectations/execution_engine/sparkdf_execution_engine.py:117-131]().

```mermaid
sequenceDiagram
    participant User
    participant SparkEngine as SparkDFExecutionEngine
    participant Spark as SparkSession
    
    User->>SparkEngine: load_batch_data(batch_data)
    alt persist is True
        SparkEngine->>Spark: batch_data.persist()
    end
    SparkEngine->>SparkEngine: Register as SparkDFBatchData
```
**Sources:** [great_expectations/execution_engine/sparkdf_execution_engine.py:117-145](), [great_expectations/execution_engine/sparkdf_batch_data.py:1-20]()

---

## Domain Filtering and Row Conditions

Expectations often apply to a subset of data defined by a `Domain`. The engines use `get_domain_records` to filter the base DataFrame before computing metrics.

### Implementation Details
*   **Pandas:** Uses `df.query()` for string-based conditions. It also supports complex `Condition` objects by translating them into boolean masks [great_expectations/execution_engine/pandas_execution_engine.py:330-360]().
*   **Spark:** Uses `df.filter()` or `df.where()`. It translates `great_expectations` row conditions into Spark SQL expressions using `parse_condition_to_spark` [great_expectations/execution_engine/sparkdf_execution_engine.py:350-380]().

### Row Condition Parsers
The engines support multiple parser types:
1.  `great_expectations`: Standard GX condition format.
2.  `pandas`: Native Pandas `.query()` syntax [great_expectations/expectations/model_field_types.py:58]().
3.  `spark`: Native Spark SQL syntax [great_expectations/expectations/model_field_types.py:70]().

| Feature | Pandas Implementation | Spark Implementation |
| :--- | :--- | :--- |
| **Filter Method** | `df.query(row_condition)` | `df.filter(F.expr(row_condition))` |
| **Access Control** | `get_domain_records` | `get_domain_records` |
| **Condition Parser** | `CONDITION_PARSER_PANDAS` | `CONDITION_PARSER_SPARK` |

**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:330-400](), [great_expectations/execution_engine/sparkdf_execution_engine.py:350-420](), [great_expectations/execution_engine/execution_engine.py:79-82]()

---

## Metric Resolution

Metric resolution is the process of turning a `MetricConfiguration` into a result (e.g., a mean, a count, or a list of unexpected values).

*   **PandasExecutionEngine:** Computations are immediate. When `resolve_metrics` is called, the engine iterates through the configurations and executes the metric functions against the `PandasBatchData` [great_expectations/execution_engine/pandas_execution_engine.py:460-490]().
*   **SparkDFExecutionEngine:** Leverages Spark's aggregation functions. For aggregate metrics, the engine often bundles multiple metrics into a single `.agg()` call to minimize passes over the distributed data [great_expectations/execution_engine/sparkdf_execution_engine.py:480-520]().

**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:460-500](), [great_expectations/execution_engine/sparkdf_execution_engine.py:480-530](), [tests/expectations/metrics/test_core.py:49-169]()

---

# Page: Validation Pipeline

# Validation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



The **Validation Pipeline** in Great Expectations (GX) is the end-to-end orchestration process that verifies data against defined Expectations. It transforms raw data into structured `ExpectationSuiteValidationResult` objects through a series of coordinated steps involving Batch retrieval, metric computation, and result aggregation.

## Pipeline Overview

The pipeline typically starts at the `Checkpoint` level, which acts as the entry point for production workflows. It flows down through `ValidationDefinition` to the `Validator`, which utilizes the `ExecutionEngine` to resolve data metrics.

### High-Level Execution Flow

The following diagram maps the logical flow of validation to the primary code entities responsible for each stage:

```mermaid
graph TD
    subgraph "Orchestration Layer"
        CP["Checkpoint.run()"] -- "Iterates over" --> VD["ValidationDefinition.run()"]
    end

    subgraph "Execution Layer"
        VD -- "Instantiates" --> V["Validator"]
        V -- "Builds" --> VG["ValidationGraph"]
        VG -- "Resolves via" --> MC["MetricsCalculator"]
        MC -- "Executes on" --> EE["ExecutionEngine"]
    end

    subgraph "Aggregation & Action Layer"
        MC -- "Metrics" --> EVR["ExpectationValidationResult"]
        EVR -- "Collected into" --> ESVR["ExpectationSuiteValidationResult"]
        ESVR -- "Returned to" --> CR["CheckpointResult"]
        CR -- "Triggers" --> VA["ValidationAction (e.g., Slack, Data Docs)"]
    end

    style CP stroke-width:2px
    style VD stroke-width:2px
    style V stroke-width:2px
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:270-320](), [great_expectations/core/validation_definition.py:215-260](), [great_expectations/validator/validator.py:900-950]()

---

## Key Components

### 1. Checkpoint and ValidationDefinition
The `Checkpoint` is the top-level orchestrator. It manages one or more `ValidationDefinition` objects, which pair a `BatchDefinition` (the data) with an `ExpectationSuite` (the rules).

*   **Checkpoint**: Handles the `run()` lifecycle, ensures all resources are "fresh" (persisted and up-to-date), and manages the execution of `ValidationAction` plugins after results are generated.
*   **ValidationDefinition**: The atomic unit of validation. It is responsible for retrieving the `Batch` and calling the `Validator`.

For details on orchestration and freshness checks, see **[Checkpoint and ValidationDefinition](#6.1)**.

**Sources:** [great_expectations/checkpoint/checkpoint.py:69-89](), [great_expectations/core/validation_definition.py:65-75]()

### 2. Validator and Metric Resolution
The `Validator` is the workhorse of the pipeline. It does not calculate values directly but coordinates the translation of Expectations into a `ValidationGraph`.

*   **Metric Resolution**: The `ValidationGraph` breaks down Expectations into a tree of required metrics (e.g., `column.mean`, `column.max`).
*   **MetricsCalculator**: Resolves the graph by dispatching requests to the `ExecutionEngine` (Pandas, Spark, or SQLAlchemy).
*   **Result Aggregation**: Once metrics are resolved, the `Validator` evaluates the Expectation's success logic and populates an `ExpectationValidationResult`.

For details on the graph resolution and metrics, see **[Validator and Metric Resolution](#6.2)**.

**Sources:** [great_expectations/validator/validator.py:130-141](), [great_expectations/validator/validation_graph.py:20-50]()

### 3. Validation Actions and Notifications
Once validation is complete, the `Checkpoint` processes the `CheckpointResult` using `ValidationAction` objects. These are configurable plugins that allow the system to respond to data quality events.

*   **Notifications**: Built-in actions for Slack, Microsoft Teams, Email, PagerDuty, and Opsgenie.
*   **Data Docs**: The `UpdateDataDocsAction` automatically regenerates human-readable HTML reports.
*   **Context Sharing**: The `ActionContext` allows actions to share state or results (e.g., a notification action including a link generated by a previous Data Docs action).

For details on built-in actions and the plugin framework, see **[Validation Actions and Notifications](#6.3)**.

**Sources:** [great_expectations/checkpoint/actions.py:92-121](), [great_expectations/checkpoint/actions.py:194-200]()

---

## Entity Mapping: Code to Logic

This diagram bridges the natural language concepts of the pipeline to the specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant User
    participant CP as Checkpoint
    participant VD as ValidationDefinition
    participant V as Validator
    participant MC as MetricsCalculator
    participant EE as ExecutionEngine

    User->>CP: run()
    activate CP
    CP->>CP: _run_validation_definitions()
    CP->>VD: run()
    activate VD
    VD->>V: graph_validate()
    activate V
    V->>MC: resolve_metrics()
    activate MC
    MC->>EE: resolve_metric_bundle()
    EE-->>MC: Metric Values
    deactivate MC
    V-->>VD: ExpectationSuiteValidationResult
    deactivate V
    VD-->>CP: Validation Result
    deactivate VD
    CP->>CP: _run_actions()
    CP-->>User: CheckpointResult
    deactivate CP
```

**Sources:** [great_expectations/checkpoint/checkpoint.py:270-350](), [great_expectations/core/validation_definition.py:215-250](), [great_expectations/validator/validator.py:960-1000](), [great_expectations/validator/metrics_calculator.py:250-300]()

---

# Page: Checkpoint and ValidationDefinition

# Checkpoint and ValidationDefinition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docusaurus/docs/core/configure_project_settings/_examples/configure_metadata_stores.py](docs/docusaurus/docs/core/configure_project_settings/_examples/configure_metadata_stores.py)
- [docs/docusaurus/docs/core/configure_project_settings/_examples/toggle_analytics_events.py](docs/docusaurus/docs/core/configure_project_settings/_examples/toggle_analytics_events.py)
- [docs/docusaurus/docs/core/configure_project_settings/configure_metadata_stores/configure_metadata_stores.md](docs/docusaurus/docs/core/configure_project_settings/configure_metadata_stores/configure_metadata_stores.md)
- [docs/docusaurus/docs/core/configure_project_settings/configure_project_settings.md](docs/docusaurus/docs/core/configure_project_settings/configure_project_settings.md)
- [docs/docusaurus/docs/core/configure_project_settings/toggle_analytics_events/_tab_context_variable.md](docs/docusaurus/docs/core/configure_project_settings/toggle_analytics_events/_tab_context_variable.md)
- [docs/docusaurus/docs/core/configure_project_settings/toggle_analytics_events/_tab_environment_variable.md](docs/docusaurus/docs/core/configure_project_settings/toggle_analytics_events/_tab_environment_variable.md)
- [docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/postgres.py](docs/docusaurus/docs/core/connect_to_data/sql_data/_create_a_data_source/postgres.py)
- [docs/docusaurus/docs/core/run_validations/_examples/create_a_validation_definition.py](docs/docusaurus/docs/core/run_validations/_examples/create_a_validation_definition.py)
- [docs/docusaurus/docs/core/run_validations/_examples/run_a_validation_definition.py](docs/docusaurus/docs/core/run_validations/_examples/run_a_validation_definition.py)
- [docs/docusaurus/docs/core/run_validations/create_a_validation_definition.md](docs/docusaurus/docs/core/run_validations/create_a_validation_definition.md)
- [docs/docusaurus/docs/core/run_validations/run_a_validation_definition.md](docs/docusaurus/docs/core/run_validations/run_a_validation_definition.md)
- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/store/validation_definition_store.py](great_expectations/data_context/store/validation_definition_store.py)
- [great_expectations/data_context/store/validation_results_store.py](great_expectations/data_context/store/validation_results_store.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [tests/checkpoint/conftest.py](tests/checkpoint/conftest.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/store/test_v1_checkpoint_store.py](tests/data_context/store/test_v1_checkpoint_store.py)
- [tests/data_context/store/test_validation_definition_store.py](tests/data_context/store/test_validation_definition_store.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)

</details>



The validation pipeline in Great Expectations (GX) Core is orchestrated by two primary entities: the `Checkpoint` and the `ValidationDefinition`. A `Checkpoint` serves as the top-level execution entry point, managing the execution of multiple validations and post-validation actions. A `ValidationDefinition` provides the specific pairing of a `BatchDefinition` (the data) with an `ExpectationSuite` (the rules).

## ValidationDefinition

The `ValidationDefinition` class is responsible for running a specific `ExpectationSuite` against a specific `BatchDefinition` and returning an `ExpectationSuiteValidationResult` [great_expectations/core/validation_definition.py:65-75]().

### Core Responsibilities
*   **Data/Suite Pairing**: It encapsulates the relationship between data assets and the expectations that should be applied to them [great_expectations/core/validation_definition.py:117-120]().
*   **Validator Interaction**: It instantiates a `Validator` to perform the actual computation [great_expectations/core/validation_definition.py:228-232]().
*   **Result Persistence**: It handles the saving of validation results to the `ValidationResultsStore` [great_expectations/core/validation_definition.py:246-249]().

### The `run()` Lifecycle
When `ValidationDefinition.run()` is called, the following sequence occurs:
1.  **Freshness Check**: The object verifies that its constituent parts (Suite and BatchDefinition) are persisted and up-to-date in the `DataContext` [great_expectations/core/validation_definition.py:218-220]().
2.  **Validator Instantiation**: A `Validator` is created using the `BatchDefinition` and any provided `batch_parameters` [great_expectations/core/validation_definition.py:228-232]().
3.  **Validation Execution**: The `Validator.validate_expectation_suite()` method is invoked [great_expectations/core/validation_definition.py:234-237]().
4.  **Metadata Augmentation**: Metadata such as `run_id`, `run_time`, and identifiers for the suite and batch are attached to the result [great_expectations/core/validation_definition.py:239-244]().
5.  **Persistence**: The result is saved to the store [great_expectations/core/validation_definition.py:246-249]().

### Unexpected Rows and Result Format
`ValidationDefinition` supports specialized methods for data exploration:
*   **`get_unexpected_rows()`**: A convenience method that uses an `UnexpectedRowsExpectation` to return the actual data rows that failed validation [great_expectations/core/validation_definition.py:255-296]().
*   **`ResultFormat`**: Controls the verbosity of the output. Options include `BOOLEAN_ONLY`, `BASIC`, `SUMMARY`, and `COMPLETE` [great_expectations/validator/v1_validator.py:12-15]().

**Sources:** [great_expectations/core/validation_definition.py:65-296](), [great_expectations/validator/v1_validator.py:12-143]()

---

## Checkpoint

A `Checkpoint` is the primary means for validating data in production. It orchestrates one or more `ValidationDefinitions` and triggers a set of `ValidationActions` (e.g., updating Data Docs, sending Slack notifications) based on the results [great_expectations/checkpoint/checkpoint.py:69-83]().

### Checkpoint Execution Flow
The `run()` method of a `Checkpoint` follows this lifecycle:

1.  **Freshness Validation**: Before execution, the `Checkpoint` ensures that all associated `ValidationDefinitions` are persisted and match the versions in the store [great_expectations/checkpoint/checkpoint.py:234-236]().
2.  **Validation Execution**: Iterates through the `validation_definitions` list, calling `run()` on each.
3.  **ActionContext Creation**: An `ActionContext` is generated, containing the `Checkpoint` name and the aggregated `ValidationResult` objects [great_expectations/checkpoint/checkpoint.py:260-264]().
4.  **ValidationAction Execution**: Post-validation actions are executed in the order they are defined in the `actions` list [great_expectations/checkpoint/checkpoint.py:266-269]().
5.  **Result Aggregation**: Returns a `CheckpointResult` which contains all validation results and information about the actions taken [great_expectations/checkpoint/checkpoint.py:271-277]().

### ValidationAction Execution Order
Actions are processed sequentially. Common actions include:
*   `UpdateDataDocsAction`: Regenerates HTML documentation [great_expectations/checkpoint/actions.py:24]().
*   `SlackNotificationAction`: Sends alerts to Slack [great_expectations/checkpoint/checkpoint.py:111-118]().

**Sources:** [great_expectations/checkpoint/checkpoint.py:69-277](), [great_expectations/checkpoint/actions.py:21-26]()

---

## Implementation Diagrams

### Entity Association: Natural Language to Code
This diagram maps high-level concepts to the specific Pydantic models and logic classes used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Data Validation Job"]
        B["Validation Rule Set"]
        C["Data Reference"]
        D["Post-Validation Tasks"]
    end

    subgraph "Code Entity Space"
        A1["Checkpoint"]
        B1["ExpectationSuite"]
        C1["BatchDefinition"]
        D1["ValidationAction"]
        E1["ValidationDefinition"]
    end

    A -- "implemented by" --> A1
    B -- "implemented by" --> B1
    C -- "implemented by" --> C1
    D -- "implemented by" --> D1
    
    A1 -- "contains list of" --> E1
    E1 -- "pairs" --> B1
    E1 -- "pairs" --> C1
    A1 -- "triggers" --> D1
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:85-90](), [great_expectations/core/validation_definition.py:117-120]()

### Validation Execution Lifecycle
This diagram details the internal data flow during a `Checkpoint.run()` call.

```mermaid
sequenceDiagram
    participant C as Checkpoint
    participant VD as ValidationDefinition
    participant V as Validator
    participant S as ValidationResultsStore
    participant A as ValidationAction

    C->>C: is_fresh() check
    Note over C: great_expectations/checkpoint/checkpoint.py:234
    loop For each ValidationDefinition
        C->>VD: run()
        VD->>V: validate_expectation_suite()
        Note over VD: great_expectations/core/validation_definition.py:234
        V-->>VD: ExpectationSuiteValidationResult
        VD->>S: save(result)
        VD-->>C: result
    end
    C->>C: Create ActionContext
    loop For each ValidationAction
        C->>A: run(ActionContext)
        Note over C: great_expectations/checkpoint/checkpoint.py:266
    end
    C-->>User: CheckpointResult
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:230-277](), [great_expectations/core/validation_definition.py:217-253]()

---

## Serialization and Freshness

Both `Checkpoint` and `ValidationDefinition` utilize a "Foreign Key" serialization pattern. When these objects are saved to a store, they do not embed the full configuration of their child objects (like `ExpectationSuite` or `BatchDefinition`). Instead, they store an `identifier_bundle` [great_expectations/checkpoint/checkpoint.py:129-132](), [great_expectations/core/validation_definition.py:112-115]().

### Freshness Checks
Because GX allows in-memory modification of objects, the `is_fresh()` method is critical. It compares the current in-memory state of the object (and its children) against what is persisted in the `DataContext` stores [great_expectations/core/validation_definition.py:146-174](). If a user modifies a suite but does not call `.save()`, the `Checkpoint` will raise a `CheckpointNotFreshError` during `run()` to prevent inconsistent validation results [great_expectations/checkpoint/checkpoint.py:235-236]().

| Class | Freshness Logic Location |
| :--- | :--- |
| `BatchDefinition` | `great_expectations/core/batch_definition.py:114-165` |
| `ValidationDefinition` | `great_expectations/core/validation_definition.py:146-174` |
| `Checkpoint` | `great_expectations/checkpoint/checkpoint.py:207-224` |

**Sources:** [great_expectations/core/batch_definition.py:114-165](), [great_expectations/core/validation_definition.py:146-174](), [great_expectations/checkpoint/checkpoint.py:207-224]()

---

# Page: Validator and Metric Resolution

# Validator and Metric Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/experimental/metric_repository/batch_inspector.py](great_expectations/experimental/metric_repository/batch_inspector.py)
- [great_expectations/experimental/metric_repository/cloud_data_store.py](great_expectations/experimental/metric_repository/cloud_data_store.py)
- [great_expectations/experimental/metric_repository/data_store.py](great_expectations/experimental/metric_repository/data_store.py)
- [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py](great_expectations/experimental/metric_repository/metric_list_metric_retriever.py)
- [great_expectations/experimental/metric_repository/metric_repository.py](great_expectations/experimental/metric_repository/metric_repository.py)
- [great_expectations/experimental/metric_repository/metric_retriever.py](great_expectations/experimental/metric_repository/metric_retriever.py)
- [great_expectations/experimental/metric_repository/metrics.py](great_expectations/experimental/metric_repository/metrics.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/validator/metric_configuration.py](great_expectations/validator/metric_configuration.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [tests/experimental/metric_repository/test_batch_inspector.py](tests/experimental/metric_repository/test_batch_inspector.py)
- [tests/experimental/metric_repository/test_metric_list_metric_retriever.py](tests/experimental/metric_repository/test_metric_list_metric_retriever.py)
- [tests/experimental/metric_repository/test_metric_repository.py](tests/experimental/metric_repository/test_metric_repository.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/validator/test_exception_info.py](tests/validator/test_exception_info.py)
- [tests/validator/test_metric_configuration.py](tests/validator/test_metric_configuration.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



The `Validator` is the central object in Great Expectations used to create Expectations, validate data, and resolve Metrics. It serves as the interface between high-level Expectation definitions and the low-level execution engines that perform computations on data batches [great_expectations/validator/validator.py:130-141]().

## Overview of Metric Resolution

Metric resolution is the process of transforming a `MetricConfiguration` into a concrete value. This process is orchestrated by the `Validator` using a `ValidationGraph` to manage dependencies and a `MetricsCalculator` to execute the required computations [great_expectations/validator/validator.py:162-165](), [great_expectations/validator/validation_graph.py:87-93]().

### Data Flow: From Expectation to Metric Value

1.  **Dependency Discovery**: An Expectation identifies the metrics it requires (e.g., `column.mean`).
2.  **Graph Construction**: The `ValidationGraph` builds a directed acyclic graph (DAG) of these metrics and their sub-dependencies (e.g., `column.mean` depends on `column.sum` and `column.count`).
3.  **Iterative Resolution**: The `ExecutionEngine` resolves the metrics in topological order, starting from the leaves (raw data) up to the requested metrics.
4.  **Result Aggregation**: The `Validator` uses these resolved values to determine the success or failure of the Expectation.

### Implementation Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Validator` | Public API for interactive evaluation and suite validation. | [great_expectations/validator/validator.py:129]() |
| `MetricConfiguration` | Defines a metric by name, domain (e.g., column), and value kwargs. | [great_expectations/validator/metric_configuration.py:20]() |
| `ValidationGraph` | Manages the DAG of `MetricEdge` objects and handles resolution order. | [great_expectations/validator/validation_graph.py:87]() |
| `MetricsCalculator` | Provides convenience methods and triggers graph resolution. | [great_expectations/validator/metrics_calculator.py:33]() |
| `MetricEdge` | Represents a dependency relationship between two `MetricConfiguration` objects. | [great_expectations/validator/validation_graph.py:61]() |

## ValidationGraph and Dependency Resolution

The `ValidationGraph` is responsible for ensuring that all required metrics are calculated in the correct order.

### Graph Construction
When a metric is requested, `build_metric_dependency_graph` recursively identifies dependencies by calling `get_evaluation_dependencies` on the `MetricProvider` associated with the metric name [great_expectations/validator/validation_graph.py:127-154](). Each dependency is added as a `MetricEdge` [great_expectations/validator/validation_graph.py:61]().

### Iterative Resolution
The `resolve` method in `ValidationGraph` processes the graph. It identifies "ready" metrics (those whose dependencies are already resolved) and bundles them for the `ExecutionEngine` to compute efficiently in a single pass [great_expectations/validator/validation_graph.py:206-250]().

**Validation Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'I need the mean of column A'"]
    end

    subgraph "Code Entity Space"
        VC["Validator.get_metric()"]
        MC["MetricConfiguration(metric_name='column.mean', ...)"]
        VG["ValidationGraph.build_metric_dependency_graph()"]
        EE["ExecutionEngine.resolve_metrics()"]
        
        VC --> MC
        MC --> VG
        VG --> EE
    end
    
    REQ -.-> VC
    Sources["Sources: [great_expectations/validator/validator.py:130-165](), [great_expectations/validator/validation_graph.py:127-181]()"]
```

## MetricsCalculator

The `MetricsCalculator` acts as a bridge between the `Validator` and the `ExecutionEngine`. It provides high-level methods for common metrics:

*   `columns()`: Resolves the `table.columns` metric [great_expectations/validator/metrics_calculator.py:57-80]().
*   `head()`: Resolves the `table.head` metric to return sample rows [great_expectations/validator/metrics_calculator.py:82-115]().
*   `compute_metrics()`: The core method that builds the `ValidationGraph` and triggers resolution [great_expectations/validator/metrics_calculator.py:148-180]().

## Error Handling and Aborted Metrics

During resolution, if a metric fails to compute (e.g., a column is missing), Great Expectations can be configured to catch the exception and mark the metric as "aborted" rather than failing the entire validation process [great_expectations/validator/validator.py:143-146]().

*   **`catch_exceptions`**: A runtime configuration that, when True, allows the validator to continue even if specific metrics fail [great_expectations/validator/validator.py:1071-1075]().
*   **`_AbortedMetricsInfoDict`**: A dictionary that stores `ExceptionInfo` for metrics that failed during the resolution process [great_expectations/validator/metrics_calculator.py:27-30]().
*   **Metric Resolution Retries**: The system attempts to resolve metrics up to 3 times (`MAX_METRIC_COMPUTATION_RETRIES`) before aborting [great_expectations/validator/validation_graph.py:58]().

**Metric Resolution and Error Handling Flow**
```mermaid
sequenceDiagram
    participant V as Validator
    participant VG as ValidationGraph
    participant EE as ExecutionEngine
    
    V->>VG: resolve(runtime_config)
    loop until all metrics resolved
        VG->>EE: resolve_metrics(bundle)
        alt Success
            EE-->>VG: MetricValues
        else Failure (catch_exceptions=True)
            EE-->>VG: Raise MetricResolutionError
            VG->>VG: Mark metrics as aborted
        end
    end
    VG-->>V: (ResolvedMetrics, AbortedMetrics)
```
Sources: [great_expectations/validator/validation_graph.py:206-300](), [great_expectations/validator/metrics_calculator.py:148-180]()

## Interactive Evaluation Mode

The `Validator` supports an `interactive_evaluation` mode (default: `True`). In this mode, when an Expectation is added to the `Validator` via methods like `expect_column_values_to_be_in_set`, the `Validator` immediately resolves the necessary metrics and evaluates the Expectation against the loaded Batches [great_expectations/validator/validator.py:153-174]().

If `interactive_evaluation` is `False`, Expectations are simply added to the internal `ExpectationSuite` without immediate execution.

### Saving the Suite
The `save_expectation_suite()` method persists the current state of the `Validator`'s `ExpectationSuite` to the `DataContext`'s store [great_expectations/validator/validator.py:1477-1510]().

## Statistics and Results

Upon completing a validation run, the `Validator` produces an `ExpectationSuiteValidationResult`. This object contains:
*   A list of `ExpectValidationResult` objects for every Expectation in the suite [great_expectations/core/expectation_validation_result.py:36-38]().
*   **Validation Statistics**: Calculated via `calc_validation_statistics`, including `success_percent`, `evaluated_expectations`, and `successful_expectations` [great_expectations/validator/validation_statistics.py:67-69]().

Sources: [great_expectations/validator/validator.py:150-186](), [great_expectations/validator/validator.py:1477-1510](), [great_expectations/validator/validation_graph.py:58-120](), [great_expectations/validator/metrics_calculator.py:33-55](), [great_expectations/validator/metric_configuration.py:20-63]().

---

# Page: Validation Actions and Notifications

# Validation Actions and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docusaurus/docs/core/trigger_actions_based_on_results/_examples/create_a_custom_action.py](docs/docusaurus/docs/core/trigger_actions_based_on_results/_examples/create_a_custom_action.py)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/create_a_custom_action.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/create_a_custom_action.md)
- [docs/docusaurus/docs/core/trigger_actions_based_on_results/trigger_actions_based_on_results.md](docs/docusaurus/docs/core/trigger_actions_based_on_results/trigger_actions_based_on_results.md)
- [docs/docusaurus/docs/help/get_support.md](docs/docusaurus/docs/help/get_support.md)
- [docs/docusaurus/docs/reference/learn/integrations/data_pipeline_tutorial.md](docs/docusaurus/docs/reference/learn/integrations/data_pipeline_tutorial.md)
- [docs/docusaurus/docs/reference/learn/integrations/dbt_tutorial.md](docs/docusaurus/docs/reference/learn/integrations/dbt_tutorial.md)
- [great_expectations/checkpoint/__init__.py](great_expectations/checkpoint/__init__.py)
- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)

</details>



Validation Actions are a plugin framework within Great Expectations (GX) that define a set of steps to run after a `ValidationResult` is produced [great_expectations/checkpoint/actions.py:194-200](). Orchestrated through a `Checkpoint`, these actions allow users to automate notifications, update Data Docs, or trigger external workflows based on the outcome of data validation.

## Core Framework Architecture

The framework relies on a registry system and a shared state context to manage the lifecycle of actions during a Checkpoint run.

### MetaValidationAction and Registry
Actions are managed by the `ValidationActionRegistry`, which maps a string `type` (used in configuration) to a specific `ValidationAction` class [great_expectations/checkpoint/actions.py:122-131](). 

The `MetaValidationAction` metaclass automatically handles this registration. Any class inheriting from `ValidationAction` that defines a `type` class attribute is added to the global `_VALIDATION_ACTION_REGISTRY` [great_expectations/checkpoint/actions.py:173-190]().

### ActionContext
The `ActionContext` provides a mechanism for state sharing between actions. Since actions are executed in the order they are defined in the Checkpoint configuration, subsequent actions can access the results of previous actions [great_expectations/checkpoint/actions.py:92-100]().

- **`update(action, action_result)`**: Appends a result to the context after an action completes [great_expectations/checkpoint/actions.py:105-106]().
- **`filter_results(class_)`**: Allows an action to retrieve results from previously run actions of a specific class type [great_expectations/checkpoint/actions.py:109-119]().

### Data Flow: Checkpoint to Action
The following diagram illustrates how a `CheckpointResult` flows into the action framework.

**Validation Action Execution Flow**
```mermaid
graph TD
    CP["Checkpoint.run()"] --> VR["ValidationResults Generated"]
    VR --> AC["ActionContext Initialized"]
    AC --> Loop["Iterate Actions in Config"]
    Loop --> TA["ValidationAction.run()"]
    TA --> SN{"should_notify()?"}
    SN -- Yes --> EXEC["take_action()"]
    EXEC --> UPD["ActionContext.update()"]
    UPD --> Loop
    Loop -- "All Actions Done" --> CR["CheckpointResult Returned"]

    subgraph "Entity Mapping"
        TA_ENTITY["great_expectations.checkpoint.actions.ValidationAction"]
        AC_ENTITY["great_expectations.checkpoint.actions.ActionContext"]
    end
```
**Sources:** [great_expectations/checkpoint/actions.py:92-120](), [great_expectations/checkpoint/actions.py:194-220]()

---

## Notification Logic and Severity

Actions utilize the `should_notify` utility to determine if they should execute based on the validation outcome [great_expectations/checkpoint/actions.py:1477-1478]().

### NotifyOn Conditions
The `NotifyOn` type defines the valid triggers for an action [great_expectations/checkpoint/actions.py:73-73]():
- `all`: Always trigger.
- `success`: Trigger if `CheckpointResult.success` is `True`.
- `failure`: Trigger if `CheckpointResult.success` is `False`.
- `info`, `warning`, `critical`: Trigger based on the `FailureSeverity` of failed expectations.

### FailureSeverity
Expectations can be configured with a `severity` level in their `meta` block or `expectation_config` [great_expectations/core/expectation_validation_result.py:89-94](). If a validation fails, the action framework inspects the `FailureSeverity` to decide if a notification (like PagerDuty or Opsgenie) should be dispatched [tests/actions/test_core_actions.py:118-129]().

**Sources:** [great_expectations/checkpoint/actions.py:73-73](), [great_expectations/checkpoint/actions.py:1477-1510](), [tests/actions/test_core_actions.py:118-129]()

---

## Built-in Validation Actions

GX provides several built-in actions for common operational tasks.

| Action Class | Type Identifier | Purpose |
| :--- | :--- | :--- |
| `UpdateDataDocsAction` | `update_data_docs` | Rebuilds Data Docs sites with the latest results [great_expectations/checkpoint/actions.py:270](). |
| `SlackNotificationAction` | `slack` | Sends formatted validation summaries to Slack webhooks [great_expectations/checkpoint/actions.py:465](). |
| `MicrosoftTeamsNotificationAction` | `microsoft_teams` | Sends Adaptive Cards to Microsoft Teams [great_expectations/checkpoint/actions.py:755](). |
| `EmailAction` | `email` | Sends HTML/Text validation reports via SMTP [great_expectations/checkpoint/actions.py:942](). |
| `PagerdutyAlertAction` | `pagerduty` | Triggers or resolves PagerDuty incidents [great_expectations/checkpoint/actions.py:1181](). |
| `OpsgenieAlertAction` | `opsgenie` | Sends alerts to Opsgenie API [great_expectations/checkpoint/actions.py:1274](). |
| `SNSNotificationAction` | `sns` | Publishes results to an AWS SNS Topic [great_expectations/checkpoint/actions.py:1396](). |

### UpdateDataDocsAction
This action is unique because it updates the `ActionContext` with the URLs of the generated docs [great_expectations/checkpoint/actions.py:328-335](). Subsequent notification actions (like Slack or Email) use these URLs to provide direct links to the validation results in their messages [great_expectations/render/renderer/slack_renderer.py:25-28]().

### Notification Renderers
Most notification actions delegate the message formatting to specialized `Renderer` classes:
- **`SlackRenderer`**: Generates Slack "Block Kit" JSON [great_expectations/render/renderer/slack_renderer.py:21-47]().
- **`MicrosoftTeamsRenderer`**: Generates Adaptive Card JSON [great_expectations/render/renderer/microsoft_teams_renderer.py:22-68]().
- **`EmailRenderer`**: Generates HTML bodies using `textwrap` and inline CSS [great_expectations/render/renderer/email_renderer.py:20-56]().

**Sources:** [great_expectations/checkpoint/actions.py:270-1450](), [great_expectations/render/renderer/slack_renderer.py:21-47](), [great_expectations/render/renderer/email_renderer.py:20-56]()

---

## Integration and Rendering Flow

The following diagram maps the relationship between the Action classes and their corresponding Renderers.

**Notification Rendering Architecture**
```mermaid
graph LR
    subgraph "Actions (Logic)"
        SNA["SlackNotificationAction"]
        MTA["MicrosoftTeamsNotificationAction"]
        EA["EmailAction"]
    end

    subgraph "Renderers (Formatting)"
        SR["SlackRenderer"]
        MTR["MicrosoftTeamsRenderer"]
        ER["EmailRenderer"]
    end

    SNA -- "calls" --> SR
    MTA -- "calls" --> MTR
    EA -- "calls" --> ER

    SR -- "outputs" --> S_JSON["Slack Block Kit JSON"]
    MTR -- "outputs" --> MT_JSON["Adaptive Card JSON"]
    ER -- "outputs" --> E_HTML["MIME/HTML Content"]

    subgraph "Code Entities"
        SNA_C["great_expectations.checkpoint.actions.SlackNotificationAction"]
        SR_C["great_expectations.render.renderer.slack_renderer.SlackRenderer"]
    end
```
**Sources:** [great_expectations/checkpoint/actions.py:465-470](), [great_expectations/checkpoint/actions.py:755-760](), [great_expectations/render/renderer/slack_renderer.py:21-28](), [great_expectations/render/renderer/microsoft_teams_renderer.py:22-46]()

---

# Page: Data Docs (Rendering System)

# Data Docs (Rendering System)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/render/__init__.py](great_expectations/render/__init__.py)
- [great_expectations/render/renderer/column_section_renderer.py](great_expectations/render/renderer/column_section_renderer.py)
- [great_expectations/render/renderer/content_block/__init__.py](great_expectations/render/renderer/content_block/__init__.py)
- [great_expectations/render/renderer/content_block/bullet_list_content_block.py](great_expectations/render/renderer/content_block/bullet_list_content_block.py)
- [great_expectations/render/renderer/content_block/content_block.py](great_expectations/render/renderer/content_block/content_block.py)
- [great_expectations/render/renderer/content_block/exception_list_content_block.py](great_expectations/render/renderer/content_block/exception_list_content_block.py)
- [great_expectations/render/renderer/content_block/expectation_string.py](great_expectations/render/renderer/content_block/expectation_string.py)
- [great_expectations/render/renderer/content_block/validation_results_table_content_block.py](great_expectations/render/renderer/content_block/validation_results_table_content_block.py)
- [great_expectations/render/renderer/page_renderer.py](great_expectations/render/renderer/page_renderer.py)
- [great_expectations/render/renderer/renderer.py](great_expectations/render/renderer/renderer.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [great_expectations/render/view/__init__.py](great_expectations/render/view/__init__.py)
- [great_expectations/render/view/templates/component.j2](great_expectations/render/view/templates/component.j2)
- [great_expectations/render/view/templates/ge_info.j2](great_expectations/render/view/templates/ge_info.j2)
- [great_expectations/render/view/view.py](great_expectations/render/view/view.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/render/test_column_section_renderer.py](tests/render/test_column_section_renderer.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)
- [tests/render/test_default_jinja_view.py](tests/render/test_default_jinja_view.py)
- [tests/render/test_page_renderer.py](tests/render/test_page_renderer.py)
- [tests/render/test_render.py](tests/render/test_render.py)
- [tests/render/test_render_BulletListContentBlock.py](tests/render/test_render_BulletListContentBlock.py)
- [tests/render/test_renderer.py](tests/render/test_renderer.py)

</details>



The **Data Docs** system is responsible for transforming technical Great Expectations objects—such as `ExpectationSuite` and `ExpectationSuiteValidationResult`—into human-readable HTML documentation. This system allows teams to share data quality results and expectation definitions in a visual format that includes statistics, diagnostic information, and interactive elements.

## System Overview

The rendering process follows a decoupled architecture where data retrieval, content transformation, and visual presentation are handled by separate components.

1.  **Orchestration**: `SiteBuilder` coordinates the high-level process of reading data from stores and writing HTML files to a target location [great_expectations/render/renderer/site_builder.py:47-53]().
2.  **Transformation (Renderers)**: A hierarchy of `Renderer` classes converts internal GX objects into a standardized intermediate representation called `RenderedContent` [great_expectations/render/renderer/renderer.py]().
3.  **View Layer**: The `DefaultJinjaView` takes the intermediate `RenderedContent` and applies Jinja2 templates to produce the final HTML strings [great_expectations/render/view/view.py:48-61]().
4.  **Persistence**: The `HtmlSiteStore` manages the storage of the generated HTML, typically using a `TupleStoreBackend` to map resource identifiers to file paths [great_expectations/data_context/store/html_site_store.py]().

### Data Docs Architecture

The following diagram illustrates the flow from code entities to the final documentation site.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DC["DataContext"]
        SB["SiteBuilder"]
        HSS["HtmlSiteStore"]
        VPR["ValidationResultsPageRenderer"]
        CSR["ColumnSectionRenderer"]
        CBR["ContentBlockRenderer"]
        DJV["DefaultJinjaView"]
    end

    subgraph "Natural Language Space (Output)"
        Index["index.html (Site Index)"]
        SuiteDoc["Expectation Suite Page"]
        ValDoc["Validation Results Page"]
    end

    DC -->|Configures| SB
    SB -->|Uses| HSS
    SB -->|Orchestrates| VPR
    VPR -->|Calls| CSR
    CSR -->|Calls| CBR
    CBR -->|Produces| RenderedContent["RenderedContent (JSON-like)"]
    RenderedContent -->|Input to| DJV
    DJV -->|Renders HTML| HSS
    HSS --> Index
    HSS --> SuiteDoc
    HSS --> ValDoc
```
**Sources:** [great_expectations/render/renderer/site_builder.py:47-119](), [great_expectations/render/renderer/page_renderer.py:38-70](), [great_expectations/render/view/view.py:48-110]()

## Key Components

### SiteBuilder and Storage
The `SiteBuilder` is the entry point for generating a documentation site. It utilizes `SiteSectionBuilders` to handle specific parts of the site (e.g., all Expectations or all Validations) and a `SiteIndexBuilder` to create the landing page [great_expectations/render/renderer/site_builder.py:167-190]().

The generated files are stored via the `HtmlSiteStore`, which often wraps a `TupleFilesystemStoreBackend`. This backend uses templates to determine where a specific validation result should live on disk (e.g., `validations/my_suite/run_id/my_asset.html`) [great_expectations/data_context/store/tuple_store_backend.py:23-30]().

For details on configuration and storage backends, see **[SiteBuilder and HtmlSiteStore](#7.1)**.

### The Rendering Pipeline
Rendering is performed in a nested fashion:
1.  **Page Renderers**: (e.g., `ValidationResultsPageRenderer`) Create the top-level document structure [great_expectations/render/renderer/page_renderer.py:38-44]().
2.  **Section Renderers**: (e.g., `ColumnSectionRenderer`) Group results by column or other logical segments [great_expectations/render/renderer/column_section_renderer.py:37-40]().
3.  **Content Block Renderers**: (e.g., `ValidationResultsTableContentBlockRenderer`) Convert individual expectations or results into specific UI components like tables or bullet lists [great_expectations/render/renderer/content_block/validation_results_table_content_block.py:27-30]().

For details on the transformation logic and Jinja2 integration, see **[Rendering Pipeline: Renderers and Views](#7.2)**.

### Notification Renderers
Beyond HTML Data Docs, GX uses specialized renderers to format results for external platforms like Slack, Microsoft Teams, and Email. These renderers translate validation outcomes into platform-specific schemas, such as Slack's Block Kit or Teams' Adaptive Cards [great_expectations/render/renderer/site_builder.py:34-44]().

For details on external notifications, see **[Notification Renderers](#7.3)**.

## Rendering Data Flow

This diagram maps the internal class methods to the data transformation stages.

```mermaid
graph LR
    subgraph "Input Objects"
        EVR["ExpectationSuiteValidationResult"]
        ES["ExpectationSuite"]
    end

    subgraph "Renderer Layer"
        VPR_R["ValidationResultsPageRenderer.render()"]
        CSR_R["ColumnSectionRenderer.render()"]
        CBR_R["ContentBlockRenderer.render()"]
    end

    subgraph "View Layer"
        DJV_R["DefaultJinjaView.render()"]
        J2["Jinja2 Templates (.j2)"]
    end

    EVR --> VPR_R
    ES --> VPR_R
    VPR_R --> CSR_R
    CSR_R --> CBR_R
    CBR_R -->|RenderedDocumentContent| DJV_R
    J2 --> DJV_R
    DJV_R -->|HTML String| Output["HTML Data Docs"]
```
**Sources:** [great_expectations/render/renderer/page_renderer.py:72-131](), [great_expectations/render/renderer/column_section_renderer.py:94-130](), [great_expectations/render/view/view.py:112-121]()

## Child Pages
*   **[SiteBuilder and HtmlSiteStore](#7.1)**: Detailed look at site orchestration, incremental builds, and the `TupleStoreBackend` path-mapping system.
*   **[Rendering Pipeline: Renderers and Views](#7.2)**: Deep dive into the `Renderer` hierarchy, the `string_template` schema, and the Jinja2 environment.
*   **[Notification Renderers](#7.3)**: Coverage of platform-specific renderers for Slack, Teams, and atomic prescriptive rendering.

---

# Page: SiteBuilder and HtmlSiteStore

# SiteBuilder and HtmlSiteStore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/test_data_context_data_docs_api.py](tests/data_context/test_data_context_data_docs_api.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)

</details>



The `SiteBuilder` is the primary orchestrator for generating Data Docs in Great Expectations. It manages the end-to-end process of reading metadata (Expectation Suites and Validation Results), transforming them into human-readable HTML through various renderers, and persisting the resulting artifacts into a target store.

### Overview of Site Generation
The generation process is divided into sections (e.g., Expectations, Validations, Profiling) and an index. Each section is handled by a `SiteSectionBuilder`, while the overall navigation is managed by a `SiteIndexBuilder`. The `HtmlSiteStore` acts as a specialized wrapper around persistence backends to handle the specific path-mapping requirements of a documentation site.

```mermaid
graph TD
    subgraph "SiteBuilder Orchestration"
        SB["SiteBuilder"]
        DSB["DefaultSiteSectionBuilder"]
        DIB["DefaultSiteIndexBuilder"]
    end

    subgraph "Storage Layer"
        HSS["HtmlSiteStore"]
        TSB["TupleStoreBackend"]
    end

    SB -->|Configures| DSB
    SB -->|Configures| DIB
    SB -->|Persists via| HSS
    HSS -->|Wraps| TSB
    DSB -->|Writes HTML| HSS
    DIB -->|Writes index.html| HSS
    
    style SB stroke-width:2px
    style HSS stroke-width:2px
```
Sources: [great_expectations/render/renderer/site_builder.py:47-119](), [great_expectations/data_context/store/html_site_store.py:37-104]()

---

## SiteBuilder Orchestration

The `SiteBuilder` class is initialized with a `DataContext` and a configuration that defines which stores to read from and where to write the HTML files [great_expectations/render/renderer/site_builder.py:121-134]().

### Key Components
1.  **`DefaultSiteSectionBuilder`**: Iterates through a source store (like an `ExpectationsStore`), calls the appropriate `PageRenderer`, and saves the output to the `HtmlSiteStore` [great_expectations/render/renderer/site_builder.py:183-190]().
2.  **`DefaultSiteIndexBuilder`**: Collects identifiers for all generated pages and uses the `SiteIndexPageRenderer` to create the site's entry point (`index.html`) [great_expectations/render/renderer/site_builder.py:167-168]().
3.  **Static Assets**: The `SiteBuilder` ensures that necessary CSS, JS, and image files are copied to the target store via `copy_static_assets()` to ensure the HTML renders correctly [great_expectations/render/renderer/site_builder.py:465-470]().

### Data Flow: Site Building
The following diagram illustrates how the `SiteBuilder` coordinates the movement of data from source stores to the final HTML site.

```mermaid
sequenceDiagram
    participant SB as SiteBuilder
    participant SSB as DefaultSiteSectionBuilder
    participant R as PageRenderer
    participant HSS as HtmlSiteStore
    participant SIB as DefaultSiteIndexBuilder

    SB->>SB: copy_static_assets()
    SB->>SSB: build()
    SSB->>R: render(resource)
    R-->>SSB: RenderedDocumentContent
    SSB->>HSS: set(SiteSectionIdentifier, html_str)
    SB->>SIB: build()
    SIB->>HSS: set(index_key, index_html_str)
```
Sources: [great_expectations/render/renderer/site_builder.py:326-360](), [great_expectations/render/renderer/site_builder.py:410-440]()

---

## HtmlSiteStore and Backends

The `HtmlSiteStore` is a composition of several `TupleStoreBackend` instances. Unlike standard stores that use a single backend, `HtmlSiteStore` manages different path-mapping logic for different resource types within the same site [great_expectations/data_context/store/html_site_store.py:108-180]().

### Backend Composition
The store utilizes four primary backend configurations to map `SiteSectionIdentifier` keys to file paths:
*   **Expectations**: Prefixed with `expectations/`, suffix `.html`.
*   **Validations**: Prefixed with `validations/`, suffix `.html`.
*   **Profiling**: Prefixed with `profiling/`, suffix `.html`.
*   **Static Assets**: Manages the `static/` directory for CSS/JS.

### TupleStoreBackend Key-to-Path Mapping
The `TupleStoreBackend` is responsible for translating a tuple-based key into a physical path [great_expectations/data_context/store/tuple_store_backend.py:23-30](). It supports `filepath_template` for complex mappings or simple concatenation using `filepath_prefix` and `filepath_suffix` [great_expectations/data_context/store/tuple_store_backend.py:103-123]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Prefix/Suffix** | Adds directory nesting and file extensions. | `_convert_key_to_filepath` [great_expectations/data_context/store/tuple_store_backend.py:103-123]() |
| **Templating** | Uses `{0}`, `{1}` markers for dynamic path segments. | `filepath_template` [great_expectations/data_context/store/tuple_store_backend.py:72-78]() |
| **Reversibility** | Ensures a path can be mapped back to a key. | `_convert_filepath_to_key` [great_expectations/data_context/store/tuple_store_backend.py:125-154]() |

Sources: [great_expectations/data_context/store/html_site_store.py:136-170](), [great_expectations/data_context/store/tuple_store_backend.py:23-44]()

---

## Incremental Builds and Performance

`SiteBuilder` supports incremental builds to avoid re-rendering the entire site when only one validation result is added.

1.  **Run Name Filtering**: `SiteSectionBuilder` can be configured with a `run_name_filter` to only process specific validation runs [great_expectations/render/renderer/site_builder.py:26-27]().
2.  **CallToActionRenderer**: Used during the build process to inject actionable items (like "How to Edit This Suite" buttons) into the rendered pages, improving the developer experience without requiring a full site rebuild [great_expectations/render/renderer/site_index_page_renderer.py:20-22]().
3.  **SiteIndexBuilder**: Even if sections are built incrementally, the `DefaultSiteIndexBuilder` typically re-scans the target store to ensure the `index.html` reflects all currently available documentation [great_expectations/render/renderer/site_builder.py:430-445]().

Sources: [great_expectations/render/renderer/site_builder.py:380-405](), [great_expectations/render/renderer/site_index_page_renderer.py:30-44]()

---

## Configuration and Customization

Data Docs sites are configured in the `data_docs_sites` section of the `DataContext` variables [great_expectations/data_context/data_context_variables.py:48]().

### Custom Styles and Views
`SiteBuilder` checks the `plugins/` directory for custom overrides:
*   **Styles**: `plugins/custom_data_docs/styles/` [great_expectations/render/renderer/site_builder.py:148-156]().
*   **Views**: `plugins/custom_data_docs/views/` [great_expectations/render/renderer/site_builder.py:159-166]().

### Minimal Configuration Example
```yaml
local_site:
    class_name: SiteBuilder
    show_how_to_buttons: true
    store_backend:
        class_name: TupleFilesystemStoreBackend
        base_directory: uncommitted/data_docs/local_site/
```
Sources: [great_expectations/render/renderer/site_builder.py:68-76](), [tests/data_context/test_data_context_variables.py:143-153]()

---

# Page: Rendering Pipeline: Renderers and Views

# Rendering Pipeline: Renderers and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/compatibility/pandas_compatibility.py](great_expectations/compatibility/pandas_compatibility.py)
- [great_expectations/compatibility/pyparsing.py](great_expectations/compatibility/pyparsing.py)
- [great_expectations/core/suite_parameters.py](great_expectations/core/suite_parameters.py)
- [great_expectations/expectations/legacy_row_conditions.py](great_expectations/expectations/legacy_row_conditions.py)
- [great_expectations/render/__init__.py](great_expectations/render/__init__.py)
- [great_expectations/render/renderer/column_section_renderer.py](great_expectations/render/renderer/column_section_renderer.py)
- [great_expectations/render/renderer/content_block/__init__.py](great_expectations/render/renderer/content_block/__init__.py)
- [great_expectations/render/renderer/content_block/bullet_list_content_block.py](great_expectations/render/renderer/content_block/bullet_list_content_block.py)
- [great_expectations/render/renderer/content_block/content_block.py](great_expectations/render/renderer/content_block/content_block.py)
- [great_expectations/render/renderer/content_block/exception_list_content_block.py](great_expectations/render/renderer/content_block/exception_list_content_block.py)
- [great_expectations/render/renderer/content_block/expectation_string.py](great_expectations/render/renderer/content_block/expectation_string.py)
- [great_expectations/render/renderer/content_block/validation_results_table_content_block.py](great_expectations/render/renderer/content_block/validation_results_table_content_block.py)
- [great_expectations/render/renderer/page_renderer.py](great_expectations/render/renderer/page_renderer.py)
- [great_expectations/render/renderer/renderer.py](great_expectations/render/renderer/renderer.py)
- [great_expectations/render/util.py](great_expectations/render/util.py)
- [great_expectations/render/view/__init__.py](great_expectations/render/view/__init__.py)
- [great_expectations/render/view/static/styles/data_docs_custom_styles_template.css](great_expectations/render/view/static/styles/data_docs_custom_styles_template.css)
- [great_expectations/render/view/static/styles/data_docs_default_styles.css](great_expectations/render/view/static/styles/data_docs_default_styles.css)
- [great_expectations/render/view/templates/bullet_list.j2](great_expectations/render/view/templates/bullet_list.j2)
- [great_expectations/render/view/templates/cloud-footer.j2](great_expectations/render/view/templates/cloud-footer.j2)
- [great_expectations/render/view/templates/component.j2](great_expectations/render/view/templates/component.j2)
- [great_expectations/render/view/templates/content_block_header.j2](great_expectations/render/view/templates/content_block_header.j2)
- [great_expectations/render/view/templates/edit_expectations_instructions_modal.j2](great_expectations/render/view/templates/edit_expectations_instructions_modal.j2)
- [great_expectations/render/view/templates/favicon.j2](great_expectations/render/view/templates/favicon.j2)
- [great_expectations/render/view/templates/ge_info.j2](great_expectations/render/view/templates/ge_info.j2)
- [great_expectations/render/view/templates/graph.j2](great_expectations/render/view/templates/graph.j2)
- [great_expectations/render/view/templates/header.j2](great_expectations/render/view/templates/header.j2)
- [great_expectations/render/view/templates/index_page.j2](great_expectations/render/view/templates/index_page.j2)
- [great_expectations/render/view/templates/js_script_imports.j2](great_expectations/render/view/templates/js_script_imports.j2)
- [great_expectations/render/view/templates/page.j2](great_expectations/render/view/templates/page.j2)
- [great_expectations/render/view/templates/page_action_card.j2](great_expectations/render/view/templates/page_action_card.j2)
- [great_expectations/render/view/templates/section.j2](great_expectations/render/view/templates/section.j2)
- [great_expectations/render/view/templates/sidebar.j2](great_expectations/render/view/templates/sidebar.j2)
- [great_expectations/render/view/templates/string_template.j2](great_expectations/render/view/templates/string_template.j2)
- [great_expectations/render/view/templates/table.j2](great_expectations/render/view/templates/table.j2)
- [great_expectations/render/view/templates/table_of_contents.j2](great_expectations/render/view/templates/table_of_contents.j2)
- [great_expectations/render/view/templates/text.j2](great_expectations/render/view/templates/text.j2)
- [great_expectations/render/view/templates/top_navbar.j2](great_expectations/render/view/templates/top_navbar.j2)
- [great_expectations/render/view/templates/value_list.j2](great_expectations/render/view/templates/value_list.j2)
- [great_expectations/render/view/view.py](great_expectations/render/view/view.py)
- [tests/data_context/fixtures/contexts/incomplete_uncommitted/great_expectations/great_expectations.yml](tests/data_context/fixtures/contexts/incomplete_uncommitted/great_expectations/great_expectations.yml)
- [tests/data_context/fixtures/version_2-0_but_no_version_defined/great_expectations.yml](tests/data_context/fixtures/version_2-0_but_no_version_defined/great_expectations.yml)
- [tests/data_context/test_templates.py](tests/data_context/test_templates.py)
- [tests/datasource/test_sqlalchemy_datasource_workarounds.py](tests/datasource/test_sqlalchemy_datasource_workarounds.py)
- [tests/integration/data_sources_and_expectations/test_data_docs_jquery_version.py](tests/integration/data_sources_and_expectations/test_data_docs_jquery_version.py)
- [tests/render/fixtures/BasicDatasetProfiler_evrs.json](tests/render/fixtures/BasicDatasetProfiler_evrs.json)
- [tests/render/fixtures/BasicDatasetProfiler_evrs_with_exception.json](tests/render/fixtures/BasicDatasetProfiler_evrs_with_exception.json)
- [tests/render/fixtures/BasicDatasetProfiler_expectations.json](tests/render/fixtures/BasicDatasetProfiler_expectations.json)
- [tests/render/fixtures/BasicDatasetProfiler_expectations_with_distribution.json](tests/render/fixtures/BasicDatasetProfiler_expectations_with_distribution.json)
- [tests/render/fixtures/ValidationResultsPageRenderer_render_with_run_info_at_end.json](tests/render/fixtures/ValidationResultsPageRenderer_render_with_run_info_at_end.json)
- [tests/render/fixtures/ValidationResultsPageRenderer_render_with_run_info_at_start.json](tests/render/fixtures/ValidationResultsPageRenderer_render_with_run_info_at_start.json)
- [tests/render/test_column_section_renderer.py](tests/render/test_column_section_renderer.py)
- [tests/render/test_default_jinja_view.py](tests/render/test_default_jinja_view.py)
- [tests/render/test_default_markdown_view.py](tests/render/test_default_markdown_view.py)
- [tests/render/test_page_renderer.py](tests/render/test_page_renderer.py)
- [tests/render/test_render.py](tests/render/test_render.py)
- [tests/render/test_render_BulletListContentBlock.py](tests/render/test_render_BulletListContentBlock.py)
- [tests/render/test_render_ValidationResultsTableContentBlockRenderer.py](tests/render/test_render_ValidationResultsTableContentBlockRenderer.py)
- [tests/render/test_renderer.py](tests/render/test_renderer.py)
- [tests/render/test_util.py](tests/render/test_util.py)
- [tests/test_fixtures/great_expectations_bad_datasource.yml](tests/test_fixtures/great_expectations_bad_datasource.yml)
- [tests/test_fixtures/great_expectations_titanic_pre_v013_no_data_docs.yml](tests/test_fixtures/great_expectations_titanic_pre_v013_no_data_docs.yml)
- [tests/validator/test_metrics_calculator.py](tests/validator/test_metrics_calculator.py)

</details>



The Rendering Pipeline is a multi-layered system responsible for transforming technical objects, such as `ExpectationSuiteValidationResult` and `ExpectationSuite`, into human-readable formats, primarily HTML Data Docs. It operates by decomposing documents into sections, content blocks, and finally atomic strings or templates, which are then rendered through a Jinja2-based view layer.

## Overview of the Rendering Flow

The pipeline follows a hierarchical decomposition pattern. A top-level `PageRenderer` receives a GX object and produces a `RenderedDocumentContent` object. This document is composed of `RenderedSectionContent`, which in turn contains `RenderedComponentContent` (Content Blocks).

### Natural Language to Code Entity Space: Rendering Hierarchy

The following diagram maps the conceptual components of a Data Doc page to their corresponding implementation classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Page["Full HTML Page"]
        Section["Column/Table Section"]
        Block["Content Block (Table/List)"]
        Atom["Expectation String/Status"]
    end

    subgraph "Code Entity Space"
        PageRenderer["ValidationResultsPageRenderer"]
        SectionRenderer["ColumnSectionRenderer"]
        CB_Renderer["ContentBlockRenderer"]
        StringRenderer["ExpectationStringRenderer"]
    end

    Page -.-> PageRenderer
    Section -.-> SectionRenderer
    Block -.-> CB_Renderer
    Atom -.-> StringRenderer

    PageRenderer --> SectionRenderer
    SectionRenderer --> CB_Renderer
    CB_Renderer --> StringRenderer
```
**Sources:** [great_expectations/render/renderer/page_renderer.py:38-69](), [great_expectations/render/renderer/column_section_renderer.py:37-60](), [great_expectations/render/renderer/content_block/content_block.py:33-40]()

## Page Renderers

Page Renderers are the entry points for the pipeline. They orchestrate the high-level structure of the output document.

### ValidationResultsPageRenderer
The `ValidationResultsPageRenderer` transforms an `ExpectationSuiteValidationResult` into a `RenderedDocumentContent` [great_expectations/render/renderer/page_renderer.py:38-76]().
- **Grouping:** It groups results by column using `_group_evrs_by_column` [great_expectations/render/renderer/page_renderer.py:156-180]().
- **Sections:** It delegates column-specific rendering to a `column_section_renderer` (typically `ValidationResultsColumnSectionRenderer`) [great_expectations/render/renderer/page_renderer.py:52-61]().
- **Metadata:** It extracts run identifiers (name, time) and batch information to populate the page header [great_expectations/render/renderer/page_renderer.py:133-154]().

**Sources:** [great_expectations/render/renderer/page_renderer.py:38-131]()

## Section and Content Block Renderers

### ColumnSectionRenderer
Sections represent logical groupings in the report, usually per column. The `ColumnSectionRenderer` creates `RenderedSectionContent` containing multiple content blocks like headers, statistics tables, and expectation lists [great_expectations/render/renderer/column_section_renderer.py:94-130]().

### ContentBlockRenderer
`ContentBlockRenderer` is the base class for rendering specific UI components [great_expectations/render/renderer/content_block/content_block.py:33-40]().
- **Bullet Lists:** `ExpectationSuiteBulletListContentBlockRenderer` renders expectations as a list of descriptive strings [great_expectations/render/renderer/content_block/bullet_list_content_block.py:9-17]().
- **Validation Tables:** `ValidationResultsTableContentBlockRenderer` creates the standard results table seen in Data Docs, including status icons, expectation descriptions, and observed values [great_expectations/render/renderer/content_block/validation_results_table_content_block.py:27-42]().

### ExpectationStringRenderer
This level handles the "Prescriptive" rendering of expectations (e.g., "must be between 5 and 10"). It uses the `_get_content_block_fn` to look up specific rendering functions for an expectation type [great_expectations/render/renderer/content_block/content_block.py:105-125]().

**Sources:** [great_expectations/render/renderer/column_section_renderer.py:37-60](), [great_expectations/render/renderer/content_block/content_block.py:33-75](), [great_expectations/render/renderer/content_block/validation_results_table_content_block.py:83-100]()

## The View Layer: DefaultJinjaView

The `DefaultJinjaView` is responsible for the final conversion of `RenderedContent` objects into HTML using Jinja2 templates [great_expectations/render/view/view.py:48-61]().

### Data Flow: From Results to HTML

```mermaid
graph LR
    VR["ValidationResults"] --> PR["ValidationResultsPageRenderer"]
    PR --> RDC["RenderedDocumentContent (JSON-like)"]
    RDC --> DJV["DefaultJinjaView.render()"]
    DJV --> HTML["Final HTML Output"]

    subgraph "Jinja Environment"
        DJV -- "Uses" --> Filters["Jinja Filters (render_styling, etc.)"]
        DJV -- "Loads" --> Templates["page.j2, section.j2, etc."]
    end
```
**Sources:** [great_expectations/render/view/view.py:112-121](), [great_expectations/render/renderer/page_renderer.py:72-131]()

### HTML Escaping and Security
GX implements a specific escaping strategy to balance security with the need for rich rendering:
- **Auto-escape:** The Jinja2 environment is configured with `select_autoescape(["html", "xml"])` [great_expectations/render/view/view.py:92]().
- **Trusted Params:** Certain parameters are exempt from escaping via `_TRUSTED_HTML_PARAMS`. These include `html_success_icon` and `formatted_json`, which are generated by GX's internal renderers rather than user input [great_expectations/render/view/view.py:73-75]().
- **String Templates:** The `string_template` schema allows renderers to pass templates with associated styling. The `render_string_template` filter handles the final assembly of these strings [great_expectations/render/view/view.py:96-99]().

### Custom Jinja Filters
The `DefaultJinjaView` registers several custom filters to handle GX-specific rendering logic:
| Filter Name | Function |
| :--- | :--- |
| `render_content_block` | Recursively renders nested content blocks [great_expectations/render/view/view.py:101](). |
| `render_styling` | Applies CSS classes and styles to elements [great_expectations/render/view/view.py:100](). |
| `render_markdown` | Converts markdown strings to HTML using `mistune` [great_expectations/render/view/view.py:102](). |
| `generate_html_element_uuid` | Generates unique IDs for HTML elements [great_expectations/render/view/view.py:106](). |

**Sources:** [great_expectations/render/view/view.py:90-110](), [great_expectations/render/view/view.py:145-180]()

## Templates
The rendering system relies on a set of `.j2` templates located in `great_expectations/render/view/templates/`.
- **page.j2:** The base HTML wrapper including Bootstrap and static assets [great_expectations/render/view/templates/page.j2:1-22]().
- **section.j2:** Orchestrates the layout of content blocks within a section [great_expectations/render/view/templates/page.j2:49-52]().
- **table.j2:** Renders `RenderedTableContent` using Bootstrap Table [great_expectations/render/view/templates/table.j2]().

**Sources:** [great_expectations/render/view/view.py:81-84](), [great_expectations/render/view/templates/page.j2:1-58]()

---

# Page: Notification Renderers

# Notification Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/exceptions/__init__.py](great_expectations/exceptions/__init__.py)
- [great_expectations/exceptions/exceptions.py](great_expectations/exceptions/exceptions.py)
- [great_expectations/execution_engine/partition_and_sample/sqlalchemy_data_partitioner.py](great_expectations/execution_engine/partition_and_sample/sqlalchemy_data_partitioner.py)
- [great_expectations/expectations/core/expect_query_results_to_match_comparison.py](great_expectations/expectations/core/expect_query_results_to_match_comparison.py)
- [great_expectations/expectations/core/schemas/ExpectQueryResultsToMatchComparison.json](great_expectations/expectations/core/schemas/ExpectQueryResultsToMatchComparison.json)
- [great_expectations/expectations/core/schemas/UnexpectedRowsExpectation.json](great_expectations/expectations/core/schemas/UnexpectedRowsExpectation.json)
- [great_expectations/expectations/core/unexpected_rows_expectation.py](great_expectations/expectations/core/unexpected_rows_expectation.py)
- [great_expectations/expectations/metrics/query_metrics/query_data_source_table/comparison_query_data_source_table.py](great_expectations/expectations/metrics/query_metrics/query_data_source_table/comparison_query_data_source_table.py)
- [great_expectations/expectations/metrics/query_metrics/query_table/base_query_table.py](great_expectations/expectations/metrics/query_metrics/query_table/base_query_table.py)
- [great_expectations/render/components.py](great_expectations/render/components.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [great_expectations/render/renderer_configuration.py](great_expectations/render/renderer_configuration.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/expectations/core/test_unexpected_rows_expectation.py](tests/expectations/core/test_unexpected_rows_expectation.py)
- [tests/integration/data_sources_and_expectations/expectations/test_expect_query_results_to_match_comparison.py](tests/integration/data_sources_and_expectations/expectations/test_expect_query_results_to_match_comparison.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_inline_renderer.py](tests/render/test_inline_renderer.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_renderer_configuration.py](tests/render/test_renderer_configuration.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)

</details>



Notification Renderers are specialized components within the Great Expectations rendering ecosystem designed to transform `ExpectationSuiteValidationResult` or `CheckpointResult` objects into specific formats required by external communication platforms. Unlike Data Docs renderers which produce full HTML sites, Notification Renderers target messaging payloads such as Slack's Block Kit JSON, Microsoft Teams' Adaptive Cards, or MIME-encoded emails.

## Architecture and Integration

Notification Renderers are primarily invoked by `ValidationAction` subclasses during the Checkpoint execution lifecycle. When a Checkpoint completes, actions like `SlackNotificationAction` or `MicrosoftTeamsNotificationAction` use these renderers to generate the message body before sending it to the respective API endpoints.

### Data Flow for Notifications

The following diagram illustrates how validation results are processed into platform-specific notification payloads.

**Notification Rendering Pipeline**
```mermaid
graph TD
    subgraph "Execution Space"
        A["Checkpoint.run()"] --> B["ValidationAction"]
        B --> C["ActionContext"]
    end

    subgraph "Renderer Space"
        B --> D["SlackRenderer"]
        B --> E["MicrosoftTeamsRenderer"]
        B --> F["EmailRenderer"]
        
        D --> D1["Block Kit JSON"]
        E --> E1["Adaptive Card JSON"]
        F --> F1["HTML/MIME Content"]
    end

    subgraph "Platform Space"
        D1 --> G["Slack Webhook"]
        E1 --> H["Teams Webhook"]
        F1 --> I["SMTP Server"]
    end

    style D1 stroke-dasharray: 5 5
    style E1 stroke-dasharray: 5 5
    style F1 stroke-dasharray: 5 5
```
Sources: [great_expectations/checkpoint/actions.py:194-200](), [great_expectations/render/renderer/slack_renderer.py:21-28](), [great_expectations/render/renderer/microsoft_teams_renderer.py:22-46]()

## Core Renderers

### SlackRenderer
The `SlackRenderer` transforms validation results into Slack's **Block Kit** format. It constructs a series of layout blocks, including headers, section blocks with markdown for summary statistics, and context blocks for metadata.

*   **Key Functions**:
    *   `render()`: Entry point that coordinates the building of description blocks and Data Docs links [great_expectations/render/renderer/slack_renderer.py:22-47]().
    *   `_build_description_block()`: Generates the primary summary including the Data Asset name, Expectation Suite name, and the "n of m Expectations met" text [great_expectations/render/renderer/slack_renderer.py:49-85]().
    *   `concatenate_text_blocks()`: Combines multiple validation results into a single Slack message with a unified header and timestamp [great_expectations/render/renderer/slack_renderer.py:87-103]().

### MicrosoftTeamsRenderer
The `MicrosoftTeamsRenderer` produces **Adaptive Cards** (JSON). It follows a structured schema required by Microsoft Teams webhooks.

*   **Implementation Details**:
    *   Uses `ColumnSet` for headers to display the GX logo alongside the Checkpoint status [great_expectations/render/renderer/microsoft_teams_renderer.py:70-111]().
    *   Utilizes `FactSet` to display key-value pairs like Asset Name and Run Name [great_expectations/render/renderer/microsoft_teams_renderer.py:160-177]().
    *   Supports `Action.OpenUrl` to provide direct buttons for viewing results in Data Docs [great_expectations/render/renderer/microsoft_teams_renderer.py:144-157]().

### EmailRenderer and OpsgenieRenderer
*   **EmailRenderer**: Generates `MIMEMultipart` messages. It typically renders an HTML body using Jinja2 templates, often embedding a summary table of the validation results [great_expectations/checkpoint/actions.py:55-59]().
*   **OpsgenieRenderer**: Formats alerts for the Opsgenie API, focusing on severity levels and alert descriptions derived from validation failures [great_expectations/render/renderer/opsgenie_renderer.py:1-10]().

---

## Renderer Configuration

The `RendererConfiguration` class provides a unified interface for managing parameters passed to renderers. It ensures that values (strings, numbers, dates) are correctly typed and formatted before being injected into templates.

### Renderer Value Types
The system uses the `RendererValueType` enum to validate inputs:
| Type | Python Equivalent |
| :--- | :--- |
| `ARRAY` | `list`, `tuple`, `set` |
| `BOOLEAN` | `bool` |
| `DATETIME` | `datetime`, `date` |
| `NUMBER` | `int`, `float`, `Number` |
| `STRING` | `str`, `uuid.UUID` |

Sources: [great_expectations/render/renderer_configuration.py:53-81](), [great_expectations/render/renderer_configuration.py:215-237]()

---

## Inline and Atomic Rendering

For fine-grained, prescriptive, or diagnostic rendering (often used in UI components or detailed notifications), GX uses the `InlineRenderer` and `AtomicRenderer` system.

### InlineRenderer
The `InlineRenderer` is designed for atomic rendering of a single `ExpectationConfiguration` or `ExpectationValidationResult` [tests/render/test_inline_renderer.py:18-18](). It bypasses the large-scale page rendering logic to provide immediate, context-specific strings or tables.

### AtomicPrescriptiveRendererType
This enum defines the types of prescriptive content (what *should* happen) that can be rendered:
*   `SUMMARY`: A concise string describing the expectation (e.g., "Must have exactly 3 rows").
*   `DESCRIPTION`: A more detailed explanation.
*   `BULLET_LIST`: A list of requirements.

### AtomicDiagnosticRendererType
This enum defines diagnostic content (what *did* happen):
*   `OBSERVED_VALUE`: The actual value found during validation (e.g., "Observed row count: 5") [tests/render/test_inline_renderer.py:60-67]().

**Atomic Rendering Entity Map**
```mermaid
graph LR
    subgraph "Code Entities"
        EVR["ExpectationValidationResult"]
        IR["InlineRenderer"]
        RC["RendererConfiguration"]
    end

    subgraph "Renderer Types"
        APRT["AtomicPrescriptiveRendererType"]
        ADRT["AtomicDiagnosticRendererType"]
    end

    EVR --> IR
    IR --> RC
    RC --> APRT
    RC --> ADRT

    APRT --> S["SUMMARY"]
    ADRT --> OV["OBSERVED_VALUE"]
```
Sources: [great_expectations/core/expectation_validation_result.py:69-96](), [great_expectations/render/renderer_configuration.py:240-260](), [tests/render/test_inline_renderer.py:49-81]()

## Implementation of Custom Notification Logic

Notification actions use the `_build_renderer` utility to instantiate the appropriate renderer from a configuration dictionary [great_expectations/checkpoint/actions.py:76-88]().

The `should_notify` logic determines if a renderer should even be invoked based on the `NotifyOn` criteria:
*   `all`: Always notify.
*   `success`: Only on successful validation.
*   `failure`: Only on failed validation.
*   `warning`/`critical`: Based on the `FailureSeverity` defined in the Expectation [great_expectations/checkpoint/actions.py:73-73](), [tests/actions/test_core_actions.py:118-129]().

Sources: [great_expectations/checkpoint/actions.py:1-20](), [tests/actions/test_core_actions.py:16-29]()

---

# Page: Experimental Features

# Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/experimental/metric_repository/batch_inspector.py](great_expectations/experimental/metric_repository/batch_inspector.py)
- [great_expectations/experimental/metric_repository/cloud_data_store.py](great_expectations/experimental/metric_repository/cloud_data_store.py)
- [great_expectations/experimental/metric_repository/data_store.py](great_expectations/experimental/metric_repository/data_store.py)
- [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py](great_expectations/experimental/metric_repository/metric_list_metric_retriever.py)
- [great_expectations/experimental/metric_repository/metric_repository.py](great_expectations/experimental/metric_repository/metric_repository.py)
- [great_expectations/experimental/metric_repository/metric_retriever.py](great_expectations/experimental/metric_repository/metric_retriever.py)
- [great_expectations/experimental/metric_repository/metrics.py](great_expectations/experimental/metric_repository/metrics.py)
- [great_expectations/validator/metric_configuration.py](great_expectations/validator/metric_configuration.py)
- [tests/experimental/metric_repository/test_batch_inspector.py](tests/experimental/metric_repository/test_batch_inspector.py)
- [tests/experimental/metric_repository/test_metric_list_metric_retriever.py](tests/experimental/metric_repository/test_metric_list_metric_retriever.py)
- [tests/experimental/metric_repository/test_metric_repository.py](tests/experimental/metric_repository/test_metric_repository.py)
- [tests/validator/test_exception_info.py](tests/validator/test_exception_info.py)
- [tests/validator/test_metric_configuration.py](tests/validator/test_metric_configuration.py)

</details>



Experimental features in Great Expectations (GX) represent subsystems that are under active development and not yet part of the stable public API. These features allow for early adoption and feedback on new capabilities, such as advanced metric persistence and specialized data profiling.

The primary experimental system currently in development is the **Metric Repository**.

## Metric Repository

The `MetricRepository` system provides a structured way to compute, store, and retrieve metrics independently of the standard Validation process. Unlike traditional Expectations that return boolean success results, the Metric Repository focuses on the raw computed values (e.g., mean, null counts, row counts) and their persistence for longitudinal analysis.

### Core Components

The system is built around a few central abstractions:

*   **`Metric`**: The base generic class for all computed values. It is specialized into `TableMetric` (e.g., row counts) and `ColumnMetric` (e.g., column mean).
*   **`MetricRetriever`**: Responsible for orchestrating the computation of metrics via a `Validator`. The `MetricListMetricRetriever` specifically handles batches and maps requested `MetricTypes` to execution engine calls.
*   **`BatchInspector`**: A high-level coordinator that uses one or more `MetricRetriever` instances to produce a `MetricRun`.
*   **`MetricRepository` and `DataStore`**: Handle the persistence of `MetricRun` objects. The `CloudDataStore` implementation enables streaming these metrics to GX Cloud using JSON:API.

### Metric Computation Flow

The following diagram illustrates how the experimental classes bridge the gap between high-level requests and the internal GX `Validator`.

**Metric Retrieval Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Request: 'Compute Mean for Column A'"]
    end

    subgraph "Code Entity Space"
        [MetricListMetricRetriever] --> [MetricConfiguration]
        [MetricConfiguration] --> [Validator]
        [Validator] -- "computes" --> [Metric]
        [Metric] -- "encapsulated in" --> [MetricRun]
    end

    REQ --> [MetricListMetricRetriever]
```
Sources: [great_expectations/experimental/metric_repository/metric_retriever.py:41-58](), [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py:33-43](), [great_expectations/experimental/metric_repository/batch_inspector.py:20-35]()

### Persistence Architecture

The `MetricRepository` acts as a facade over a `DataStore`, which abstracts the underlying storage mechanism (e.g., GX Cloud).

**Metric Persistence System**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MR["MetricRepository"]
        DS["DataStore (ABC)"]
        CDS["CloudDataStore"]
        ORJ["orjson_dumps"]
        
        MR -- "uses" --> DS
        DS <|-- CDS
        CDS -- "serializes with" --> ORJ
    end

    subgraph "External Space"
        GXCloud["GX Cloud API"]
    end

    CDS -- "POST /metric-runs" --> GXCloud
```
Sources: [great_expectations/experimental/metric_repository/metric_repository.py:11-23](), [great_expectations/experimental/metric_repository/data_store.py:13-30](), [great_expectations/experimental/metric_repository/cloud_data_store.py:52-106]()

### Key Features
*   **Partial Failure Handling**: The `MetricRetriever` captures exceptions during computation into a `MetricException` object rather than failing the entire run [great_expectations/experimental/metric_repository/metric_retriever.py:71-108]().
*   **NumPy Serialization**: The `CloudDataStore` utilizes `orjson` with `OPT_SERIALIZE_NUMPY` to handle high-performance serialization of numeric data types common in data science workflows [great_expectations/experimental/metric_repository/cloud_data_store.py:26-34]().
*   **Typed Metrics**: The `MetricTypes` enum defines the supported surface area for column and table-level descriptive statistics [great_expectations/experimental/metric_repository/metrics.py:34-54]().

For deep technical details on implementation, serialization, and partial failure handling, see the child page:
*   **[Metric Repository](#8.1)**

Sources: [great_expectations/experimental/metric_repository/metrics.py:70-89](), [great_expectations/experimental/metric_repository/metric_retriever.py:121-142](), [great_expectations/validator/metric_configuration.py:20-63]()

---

# Page: Metric Repository

# Metric Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/experimental/metric_repository/batch_inspector.py](great_expectations/experimental/metric_repository/batch_inspector.py)
- [great_expectations/experimental/metric_repository/cloud_data_store.py](great_expectations/experimental/metric_repository/cloud_data_store.py)
- [great_expectations/experimental/metric_repository/data_store.py](great_expectations/experimental/metric_repository/data_store.py)
- [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py](great_expectations/experimental/metric_repository/metric_list_metric_retriever.py)
- [great_expectations/experimental/metric_repository/metric_repository.py](great_expectations/experimental/metric_repository/metric_repository.py)
- [great_expectations/experimental/metric_repository/metric_retriever.py](great_expectations/experimental/metric_repository/metric_retriever.py)
- [great_expectations/experimental/metric_repository/metrics.py](great_expectations/experimental/metric_repository/metrics.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/validator/metric_configuration.py](great_expectations/validator/metric_configuration.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [tests/experimental/metric_repository/test_batch_inspector.py](tests/experimental/metric_repository/test_batch_inspector.py)
- [tests/experimental/metric_repository/test_metric_list_metric_retriever.py](tests/experimental/metric_repository/test_metric_list_metric_retriever.py)
- [tests/experimental/metric_repository/test_metric_repository.py](tests/experimental/metric_repository/test_metric_repository.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/validator/test_exception_info.py](tests/validator/test_exception_info.py)
- [tests/validator/test_metric_configuration.py](tests/validator/test_metric_configuration.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



The `MetricRepository` system is an experimental framework designed to provide a structured way to retrieve, store, and manage computed data metrics. Unlike the traditional Validation pipeline which focuses on Expectation success/failure, the Metric Repository focuses on the raw metric values themselves, such as row counts, column means, and null proportions.

## Core Concepts and Data Models

The system relies on a set of Pydantic-based models to define the structure of metrics across different domains (Table, Column, etc.).

### Metric Hierarchy
All metrics inherit from the abstract `Metric` base class [great_expectations/experimental/metric_repository/metrics.py:70-71](). It defines common fields such as `batch_id`, `metric_name`, `value`, and optional `exception` information [great_expectations/experimental/metric_repository/metrics.py:83-88]().

| Class | Description | Key Fields |
| :--- | :--- | :--- |
| `Metric` | Abstract base for all computed metrics. | `batch_id`, `metric_name`, `value` |
| `TableMetric` | Metrics applied to an entire table domain. | Inherits from `Metric` |
| `ColumnMetric` | Metrics applied to a specific column. | `column` [great_expectations/experimental/metric_repository/metrics.py:177-177]() |
| `MetricRun` | A collection of metrics computed for one or more batches. | `metrics`, `data_asset_id` |

### MetricTypes Enum
The `MetricTypes` enum defines the supported strings for metric identification within this subsystem [great_expectations/experimental/metric_repository/metrics.py:34-53]():
- **Table Metrics**: `table.columns`, `table.row_count`, `table.column_types`.
- **Column Metrics**: `column.min`, `column.max`, `column.mean`, `column.median`, `column_values.null.count`, `column.non_null_count`, `column.unique_proportion`.

### Sources:
- [great_expectations/experimental/metric_repository/metrics.py:34-192]()
- [great_expectations/validator/metric_configuration.py:10-10]()

---

## Metric Retrieval Flow

The `MetricRetriever` and its implementation `MetricListMetricRetriever` act as the bridge between the high-level metric requests and the `Validator`'s computation engine.

### Natural Language to Code Entity Mapping: Retrieval
This diagram shows how a request for "Table Metrics" translates into internal GX objects.

```mermaid
graph TD
    User["User/Agent Request"] -- "List[MetricTypes]" --> MLMR["MetricListMetricRetriever.get_metrics()"]
    MLMR -- "batch_request" --> GV["MetricRetriever.get_validator()"]
    GV -- "calls" --> CTX["AbstractDataContext.get_validator()"]
    MLMR -- "List[MetricConfiguration]" --> VC["Validator.compute_metrics()"]
    VC -- "returns" --> RM["_MetricsDict (Raw Values)"]
    RM -- "mapped to" --> TM["TableMetric / ColumnMetric objects"]
    TM -- "result" --> User
```
**Sources:**
- [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py:39-102]()
- [great_expectations/experimental/metric_repository/metric_retriever.py:50-58]()
- [great_expectations/validator/validator.py:1024-1030]()

### Partial Failure Handling
The system is designed to be resilient. When `MetricRetriever` calls `Validator.compute_metrics`, it explicitly sets `catch_exceptions: True` in the `runtime_configuration` [great_expectations/experimental/metric_retriever.py:133-134]().
- Successfully computed metrics are stored in `computed_metrics`.
- Failed metrics are captured in `aborted_metrics` as `MetricException` objects containing the error message [great_expectations/experimental/metric_repository/metric_retriever.py:93-101]().

---

## Persistence: CloudDataStore

The `CloudDataStore` provides a mechanism to persist `MetricRun` objects to GX Cloud using the JSON:API specification [great_expectations/experimental/metric_repository/cloud_data_store.py:52-56]().

### NumPy Serialization
Because many metrics are computed via Pandas or Spark, they often return NumPy data types (e.g., `numpy.int64`) which are not natively JSON serializable. The `CloudDataStore` uses `orjson` with the `OPT_SERIALIZE_NUMPY` flag to handle these conversions during the payload build process [great_expectations/experimental/metric_repository/cloud_data_store.py:26-34]().

### Data Flow to Cloud
```mermaid
graph LR
    subgraph "Local Execution"
        MR["MetricRun"]
        CDS["CloudDataStore.add(MetricRun)"]
    end

    subgraph "Payload Preparation"
        ORJ["orjson.dumps(OPT_SERIALIZE_NUMPY)"]
        PL["Payload (JSON:API)"]
    end

    subgraph "Network"
        POST["HTTP POST /metric-runs"]
    end

    MR --> CDS
    CDS --> ORJ
    ORJ --> PL
    PL --> POST
```

### Sources:
- [great_expectations/experimental/metric_repository/cloud_data_store.py:26-50]()
- [great_expectations/experimental/metric_repository/cloud_data_store.py:90-105]()

---

## Metric Resolution Engine

At the lowest level, the `MetricRepository` relies on the `ValidationGraph` and `MetricsCalculator` to perform the actual work.

### MetricConfiguration
The `MetricConfiguration` class is the unique identifier for a metric request, consisting of:
1. `metric_name`: The name of the metric (e.g., `column.mean`).
2. `metric_domain_kwargs`: The scope (e.g., `batch_id`, `column`).
3. `metric_value_kwargs`: Parameters for the calculation (e.g., `n_rows` for `table.head`).

These are hashed into a `MetricConfigurationID` [great_expectations/validator/metric_configuration.py:14-18]().

### The Validation Graph
When `Validator.compute_metrics` is called, it performs the following steps:
1. **Dependency Resolution**: `ValidationGraph.build_metric_dependency_graph` recursively finds all parent metrics required to compute the requested ones [great_expectations/validator/validation_graph.py:127-134]().
2. **Graph Construction**: Metrics are linked via `MetricEdge` objects [great_expectations/validator/validation_graph.py:61-66]().
3. **Resolution**: The `ExecutionEngine` resolves the metrics in topological order. If a metric fails, the engine retries up to `MAX_METRIC_COMPUTATION_RETRIES` (default: 3) [great_expectations/validator/validation_graph.py:58-58]().

### Sources:
- [great_expectations/validator/metric_configuration.py:20-63]()
- [great_expectations/validator/validation_graph.py:87-181]()
- [great_expectations/validator/metrics_calculator.py:148-180]()

---

# Page: CI/CD, Testing, and Developer Tooling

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

# Page: CI/CD Pipelines and GitHub Actions

# CI/CD Pipelines and GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign.yml](.github/workflows/assign.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/data_source_cleanup.yml](.github/workflows/data_source_cleanup.yml)
- [.github/workflows/ge_releaser-prep.yml](.github/workflows/ge_releaser-prep.yml)
- [.github/workflows/ge_releaser-publish.yml](.github/workflows/ge_releaser-publish.yml)
- [.github/workflows/ge_releaser-tag.yml](.github/workflows/ge_releaser-tag.yml)
- [.github/workflows/pr-title-checker.yml](.github/workflows/pr-title-checker.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/azure-pipelines-sqlalchemy-compatibility.yml](ci/azure-pipelines-sqlalchemy-compatibility.yml)
- [ci/dev-install-matrix.yml](ci/dev-install-matrix.yml)
- [ci/user-install-matrix.yml](ci/user-install-matrix.yml)
- [contrib/cli/requirements.txt](contrib/cli/requirements.txt)
- [docs/expectation_gallery/azure-pipelines-manual-staging-json-to-prod.yml](docs/expectation_gallery/azure-pipelines-manual-staging-json-to-prod.yml)
- [pyproject.toml](pyproject.toml)
- [reqs/requirements-dev-contrib.txt](reqs/requirements-dev-contrib.txt)
- [reqs/requirements-dev-gx-redshift.txt](reqs/requirements-dev-gx-redshift.txt)
- [reqs/requirements-dev-lite.txt](reqs/requirements-dev-lite.txt)
- [reqs/requirements-dev-sqlalchemy.txt](reqs/requirements-dev-sqlalchemy.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/cleanup/cleanup_big_query.py](scripts/cleanup/cleanup_big_query.py)
- [scripts/cleanup/cleanup_databricks.py](scripts/cleanup/cleanup_databricks.py)
- [scripts/cleanup/cleanup_redshift.py](scripts/cleanup/cleanup_redshift.py)
- [scripts/cleanup/cleanup_snowflake.py](scripts/cleanup/cleanup_snowflake.py)
- [scripts/install_mssql_odbc_driver.sh](scripts/install_mssql_odbc_driver.sh)
- [scripts/mint_databricks_token.py](scripts/mint_databricks_token.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tasks.py](tasks.py)
- [tests/integration/data_sources_and_expectations/data_sources/test_postgresql.py](tests/integration/data_sources_and_expectations/data_sources/test_postgresql.py)
- [tests/integration/data_sources_and_expectations/data_sources/test_snowflake.py](tests/integration/data_sources_and_expectations/data_sources/test_snowflake.py)
- [tests/integration/data_sources_and_expectations/test_schemas.py](tests/integration/data_sources_and_expectations/test_schemas.py)
- [tests/integration/execution_engine/test_databricks_execution_engine.py](tests/integration/execution_engine/test_databricks_execution_engine.py)
- [tests/test_packaging.py](tests/test_packaging.py)

</details>



This page details the Continuous Integration and Continuous Delivery (CI/CD) infrastructure for the Great Expectations (GX) codebase. The system leverages GitHub Actions for primary validation and Azure Pipelines for specialized cross-version compatibility testing.

## GitHub Actions Workflow: `ci.yml`

The primary CI pipeline is defined in `.github/workflows/ci.yml`. It is triggered by merge groups, pull requests, scheduled runs (every 3 hours), and semantic version tags [[.github/workflows/ci.yml:9-29]]().

### Core Jobs and Data Flow

The pipeline uses a tiered approach to validate changes, starting with permission checks and change detection before proceeding to resource-intensive tests.

| Job | Responsibility | Key Code Entities / Tools |
| :--- | :--- | :--- |
| `detect-changes` | Determines if the PR contains only documentation changes to skip code tests. | `actions/github-script` [[.github/workflows/ci.yml:32-57]]() |
| `check-actor-permissions` | Verifies the user has write access; notifies maintainers via Slack for external forks. | `actions-cool/check-user-permission` [[.github/workflows/ci.yml:59-112]]() |
| `static-analysis` | Runs linters, formatters, and type checkers. | `invoke lint`, `invoke type-check`, `ruff`, `mypy` [[.github/workflows/ci.yml:119-150]]() |
| `unit-tests` | Executes fast, isolated tests using a partitioned strategy. | `pytest`, `pytest-split` [[.github/workflows/ci.yml:236-285]]() |
| `marker-tests` | Runs tests filtered by specific backend markers (e.g., `snowflake`, `bigquery`). | `pytest -m <marker>` [[.github/workflows/ci.yml:335-375]]() |
| `docs-snippets` | Validates that code snippets within documentation remain functional. | `docs-basic`, `docs-spark`, `docs-creds-needed` [[.github/workflows/ci.yml:151-178]]() |

### Static Analysis Implementation
Static analysis is orchestrated via `PyInvoke` tasks defined in `tasks.py`. The `static-analysis` job specifically executes:
1.  **Linting/Formatting**: `invoke lint --no-fmt` and `invoke fmt --check` which call `ruff` [[tasks.py:88-147]]().
2.  **Type Checking**: `invoke type-check` calls `mypy` using configurations in `pyproject.toml` [[pyproject.toml:5-34]]() [[tasks.py:225-250]]().
3.  **Marker Coverage**: `invoke marker-coverage` ensures new tests are appropriately tagged for the CI matrix [[tasks.py:218-223]]().

### CI Workflow Architecture
The following diagram illustrates the job dependency graph and the transition from GitHub Action triggers to internal `PyInvoke` tasks.

**Diagram: CI Job Orchestration**
```mermaid
graph TD
    Trigger["GitHub Trigger (PR/Push/Tag)"] --> Detect["detect-changes (.github/workflows/ci.yml)"]
    Detect --> Permission["check-actor-permissions"]
    Permission --> Static["static-analysis (Job)"]
    
    subgraph "tasks.py Execution"
        Static --> Lint["invoke lint (ruff)"]
        Static --> Type["invoke type-check (mypy)"]
        Static --> Marker["invoke marker-coverage (pytest)"]
    end
    
    Static --> Unit["unit-tests (pytest-split)"]
    Unit --> Markers["marker-tests (Backend Matrix)"]
    Unit --> Snippets["docs-snippets (Integration)"]
    
    Markers --> Cleanup["data-source-cleanup (Workflow)"]
```
Sources: [[.github/workflows/ci.yml:31-150]](), [[tasks.py:50-250]]()

---

## Azure Pipelines: SQLAlchemy Compatibility

While GitHub Actions handles the bulk of testing, Azure Pipelines is utilized for the `sqlalchemy-compatibility` suite [[ci/azure-pipelines-sqlalchemy-compatibility.yml:1-10]](). This pipeline specifically tests GX against a matrix of SQLAlchemy versions (e.g., 1.4.x vs 2.x) across different database dialects to ensure the `SqlAlchemyExecutionEngine` remains robust during the library's transition to newer SQLAlchemy APIs.

Sources: [[ci/azure-pipelines-sqlalchemy-compatibility.yml:1-20]]()

---

## Release Workflows (`ge_releaser`)

GX uses a specialized set of workflows for managing releases, ensuring that version tagging, package preparation, and PyPI publishing are handled atomically.

1.  **`ge_releaser-tag.yml`**: Automates the creation of git tags based on semantic versioning [[.github/workflows/ge_releaser-tag.yml:1-15]]().
2.  **`ge_releaser-prep.yml`**: Prepares the environment, updates `CHANGELOG.md`, and handles version bumping via `versioneer` [[pyproject.toml:2]]() [[.github/workflows/ge_releaser-prep.yml:1-20]]().
3.  **`ge_releaser-publish.yml`**: The final stage that builds the wheel and sdist using `setuptools` and publishes to PyPI [[setup.py:173-174]]() [[.github/workflows/ge_releaser-publish.yml:1-25]]().

Sources: [[.github/workflows/ge_releaser-tag.yml:1-15]](), [[.github/workflows/ge_releaser-publish.yml:1-25]](), [[setup.py:133-174]]()

---

## Data Source Cleanup and Token Management

Testing against live cloud backends requires automated lifecycle management of credentials and infrastructure.

### Cleanup Automation
The `data_source_cleanup.yml` workflow runs on a schedule to remove stale assets (tables, datasets, schemas) created during CI runs [[.github/workflows/data_source_cleanup.yml:1-15]](). It invokes backend-specific scripts:
*   **BigQuery**: `scripts/cleanup/cleanup_big_query.py`
*   **Snowflake**: `scripts/cleanup/cleanup_snowflake.py`
*   **Redshift**: `scripts/cleanup/cleanup_redshift.py`
*   **Databricks**: `scripts/cleanup/cleanup_databricks.py`

### Databricks Token Minting
For Databricks integration tests, the CI system uses `scripts/mint_databricks_token.py` to generate short-lived Personal Access Tokens (PATs). This ensures that tests running in `test_databricks_execution_engine.py` have valid authentication without storing long-lived secrets in GitHub [[scripts/mint_databricks_token.py:1-20]]() [[tests/integration/execution_engine/test_databricks_execution_engine.py:1-30]]().

**Diagram: External Resource Lifecycle**
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions (ci.yml)
    participant Minter as mint_databricks_token.py
    participant DBX as Databricks Workspace
    participant Cleanup as data_source_cleanup.yml
    
    GHA->>Minter: Request temporary token
    Minter->>DBX: Generate OIDC Token
    DBX-->>Minter: Return PAT
    Minter-->>GHA: Export DATABRICKS_TOKEN
    GHA->>DBX: Run Integration Tests
    Note over GHA,DBX: Create temporary tables/schemas
    Cleanup->>DBX: scripts/cleanup/cleanup_databricks.py
    Note right of Cleanup: Delete stale "ci_test_..." assets
```
Sources: [[scripts/mint_databricks_token.py:1-20]](), [[.github/workflows/data_source_cleanup.yml:1-20]](), [[scripts/cleanup/cleanup_databricks.py:1-50]]()

---

## Dependency Management and Packaging Tests

GX maintains a complex dependency tree managed through segmented requirement files in the `reqs/` directory.

### Requirement Segregation
Dependencies are split to allow minimal installs for specific backends:
*   **Core**: `requirements.txt` [[requirements.txt:1-24]]()
*   **Dev/Test**: `reqs/requirements-dev-test.txt` and `reqs/requirements-dev-lite.txt` [[reqs/requirements-dev-lite.txt:1-23]]()
*   **Backends**: Files like `reqs/requirements-dev-sqlalchemy.txt` or `reqs/requirements-dev-spark.txt` [[requirements-dev.txt:5-13]]().

### Packaging Integrity
The `tests/test_packaging.py` suite contains unit tests that verify the integrity of these requirement files. Specifically, `test_requirements_files` ensures that `requirements.txt` is always a subset of `requirements-dev.txt` and that there are no overlapping dependencies between incompatible backend extras (e.g., Spark vs. SQLAlchemy) [[tests/test_packaging.py:72-160]]().

Sources: [[requirements.txt:1-24]](), [[setup.py:48-124]](), [[tests/test_packaging.py:72-160]]()

---

# Page: Test Infrastructure and Backend Matrix

# Test Infrastructure and Backend Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docker/clickhouse/docker-compose.yml](assets/docker/clickhouse/docker-compose.yml)
- [assets/docker/databricks/docker-compose.yml](assets/docker/databricks/docker-compose.yml)
- [assets/docker/linkchecker/docker-compose.yml](assets/docker/linkchecker/docker-compose.yml)
- [assets/docker/mssql/README.md](assets/docker/mssql/README.md)
- [assets/docker/mssql/docker-compose.yml](assets/docker/mssql/docker-compose.yml)
- [assets/docker/mysql/docker-compose.yml](assets/docker/mysql/docker-compose.yml)
- [assets/docker/postgresql/docker-compose.yml](assets/docker/postgresql/docker-compose.yml)
- [assets/docker/readthedocs/docker-compose.yml](assets/docker/readthedocs/docker-compose.yml)
- [assets/docker/spark/docker-compose.yml](assets/docker/spark/docker-compose.yml)
- [assets/docker/trino/docker-compose.yml](assets/docker/trino/docker-compose.yml)
- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/core/set_up_a_gx_environment/install_python.md](docs/docusaurus/docs/core/set_up_a_gx_environment/install_python.md)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/compatibility/sqlalchemy.py](great_expectations/compatibility/sqlalchemy.py)
- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [great_expectations/util.py](great_expectations/util.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/execution_engine/partition_and_sample/test_sqlalchemy_execution_engine_partitioning.py](tests/execution_engine/partition_and_sample/test_sqlalchemy_execution_engine_partitioning.py)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/data_sources_and_expectations/test_canonical_expectations.py](tests/integration/data_sources_and_expectations/test_canonical_expectations.py)
- [tests/integration/data_sources_and_expectations/test_test_performance.py](tests/integration/data_sources_and_expectations/test_test_performance.py)
- [tests/integration/fixtures/partition_and_sample_data/partitioner_test_cases_and_fixtures.py](tests/integration/fixtures/partition_and_sample_data/partitioner_test_cases_and_fixtures.py)
- [tests/integration/test_definitions/abs/integration_tests.py](tests/integration/test_definitions/abs/integration_tests.py)
- [tests/integration/test_definitions/abs/partitioned_on_datetime.py](tests/integration/test_definitions/abs/partitioned_on_datetime.py)
- [tests/integration/test_definitions/abs/select_batch_by_path.py](tests/integration/test_definitions/abs/select_batch_by_path.py)
- [tests/integration/test_definitions/athena/integration_tests.py](tests/integration/test_definitions/athena/integration_tests.py)
- [tests/integration/test_definitions/bigquery/integration_tests.py](tests/integration/test_definitions/bigquery/integration_tests.py)
- [tests/integration/test_definitions/gcs/integration_tests.py](tests/integration/test_definitions/gcs/integration_tests.py)
- [tests/integration/test_definitions/multiple_backend/integration_tests.py](tests/integration/test_definitions/multiple_backend/integration_tests.py)
- [tests/integration/test_definitions/mysql/integration_tests.py](tests/integration/test_definitions/mysql/integration_tests.py)
- [tests/integration/test_definitions/postgresql/integration_tests.py](tests/integration/test_definitions/postgresql/integration_tests.py)
- [tests/integration/test_definitions/redshift/integration_tests.py](tests/integration/test_definitions/redshift/integration_tests.py)
- [tests/integration/test_definitions/s3/integration_tests.py](tests/integration/test_definitions/s3/integration_tests.py)
- [tests/integration/test_definitions/s3/partition_on_datetime.py](tests/integration/test_definitions/s3/partition_on_datetime.py)
- [tests/integration/test_definitions/s3/select_batch_by_path.py](tests/integration/test_definitions/s3/select_batch_by_path.py)
- [tests/integration/test_definitions/snowflake/integration_tests.py](tests/integration/test_definitions/snowflake/integration_tests.py)
- [tests/integration/test_definitions/spark/integration_tests.py](tests/integration/test_definitions/spark/integration_tests.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/integration/test_utils/data_source_config/__init__.py](tests/integration/test_utils/data_source_config/__init__.py)
- [tests/integration/test_utils/data_source_config/base.py](tests/integration/test_utils/data_source_config/base.py)
- [tests/integration/test_utils/data_source_config/big_query.py](tests/integration/test_utils/data_source_config/big_query.py)
- [tests/integration/test_utils/data_source_config/databricks.py](tests/integration/test_utils/data_source_config/databricks.py)
- [tests/integration/test_utils/data_source_config/mysql.py](tests/integration/test_utils/data_source_config/mysql.py)
- [tests/integration/test_utils/data_source_config/pandas_data_frame.py](tests/integration/test_utils/data_source_config/pandas_data_frame.py)
- [tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py](tests/integration/test_utils/data_source_config/pandas_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/postgres.py](tests/integration/test_utils/data_source_config/postgres.py)
- [tests/integration/test_utils/data_source_config/redshift.py](tests/integration/test_utils/data_source_config/redshift.py)
- [tests/integration/test_utils/data_source_config/snowflake.py](tests/integration/test_utils/data_source_config/snowflake.py)
- [tests/integration/test_utils/data_source_config/spark_filesystem_csv.py](tests/integration/test_utils/data_source_config/spark_filesystem_csv.py)
- [tests/integration/test_utils/data_source_config/sql.py](tests/integration/test_utils/data_source_config/sql.py)
- [tests/integration/test_utils/data_source_config/sqlite.py](tests/integration/test_utils/data_source_config/sqlite.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Great Expectations (GX) test infrastructure is a multi-layered system designed to ensure cross-platform compatibility across various data backends (Pandas, Spark, and numerous SQL dialects). It leverages `pytest` with extensive custom markers, a robust fixture system, and a specialized integration testing framework that pairs user-flow scripts with specific backend dependencies.

## Test Suite Organization and Markers

The test suite is categorized using `pytest` markers to control execution flow and environment requirements. These markers are strictly enforced to ensure that tests targeting specific backends or infrastructure (like AWS or GX Cloud) only run when the environment is properly configured.

### Primary Markers
*   `unit`: Isolated tests for logic that do not require external services or complex data structures [tests/conftest.py:140]().
*   `integration`: Tests that exercise multiple components or end-to-end workflows [tests/conftest.py:125]().
*   `filesystem`: Tests requiring local disk I/O [tests/conftest.py:123]().
*   `all_backends`: A marker for tests that must pass across every supported execution engine [tests/conftest.py:112]().

### Backend-Specific Markers
Tests are frequently marked by the specific database or engine they require:
*   **SQL Dialects**: `postgresql`, `mysql`, `sqlite`, `snowflake`, `bigquery`, `redshift`, `sql_server`, `athena`, `trino`, `clickhouse` [tests/conftest.py:113-139]().
*   **Engines**: `spark`, `spark_connect`, `pandas` (implicit via lack of SQL/Spark markers in many cases) [tests/conftest.py:135-136]().

Sources: [tests/conftest.py:111-141](), [tests/conftest.py:165-183]()

---

## The Integration Test Framework

Integration tests in GX often involve running actual Python scripts against live backends. This is orchestrated through the `IntegrationTestFixture` and the `BackendDependencies` enum.

### IntegrationTestFixture
The `IntegrationTestFixture` class defines the parameters for an integration test, including the script to run, the data context to use, and the required backends.

| Attribute | Description |
| :--- | :--- |
| `name` | Unique identifier for the test case. |
| `user_flow_script` | Path to the `.py` script that contains the GX workflow logic. |
| `data_dir` | Path to sample data (e.g., Taxi data) required for the test. |
| `backend_dependencies` | List of `BackendDependencies` required to run the script. |

### BackendDependencies Enum
This enum maps logical requirements to the infrastructure needed:
*   `PANDAS`, `SPARK`, `POSTGRESQL`, `SNOWFLAKE`, `BIGQUERY`, etc. [tests/integration/backend_dependencies.py]() (referenced in [tests/integration/test_script_runner.py:30]()).

### Mapping Natural Language to Code Entities (Integration Runner)

Title: Integration Test Script Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Integration Test Definition"]
        B["Data Requirement"]
        C["Engine Requirement"]
    end

    subgraph "Code Entity Space"
        A --> D["IntegrationTestFixture"]
        B --> E["data_dir"]
        C --> F["BackendDependencies"]
        
        D --> G["test_script_runner.py"]
        G --> H["execute_shell_command()"]
        H --> I["Python Process (User Script)"]
    end
    
    style D stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```
Sources: [tests/integration/test_script_runner.py:96-173](), [tests/integration/integration_test_fixture.py]() (referenced in [tests/integration/test_script_runner.py:31]())

---

## Test Backend Management

To dynamically determine which tests can run in a given environment, GX uses `build_test_backends_list_v3`.

### build_test_backends_list_v3
This function inspects the environment (installed libraries, environment variables, and Docker availability) to return a list of active backends [tests/conftest.py:68-69](). It is used by `pytest` to parameterize tests that are marked with `@pytest.mark.all_backends`.

### Local Backend Infrastructure (Docker)
For local development and CI, GX provides Docker Compose services for various backends located in `assets/docker/`:
*   **PostgreSQL**: `assets/docker/postgresql/docker-compose.yml`
*   **MySQL**: `assets/docker/mysql/docker-compose.yml`
*   **MSSQL**: `assets/docker/mssql/docker-compose.yml`
*   **Trino**: `assets/docker/trino/docker-compose.yml`
*   **Spark**: `assets/docker/spark/docker-compose.yml`

Sources: [tests/conftest.py:68-69](), [great_expectations/self_check/util.py:68-70](), [assets/docker/postgresql/docker-compose.yml](), [assets/docker/mysql/docker-compose.yml]()

---

## Utility Functions for Validation Testing

GX provides high-level helpers to create ephemeral environments for testing Expectations.

### get_test_validator_with_data
This utility is the primary way to get a `Validator` instance pre-loaded with specific data for testing Expectation logic. It abstracts away the creation of a `DataContext`, `Datasource`, and `Batch` [great_expectations/self_check/util.py:84]().

### Data and Engine Mapping

Title: Validator Creation for Self-Check
```mermaid
graph LR
    subgraph "Data Inputs"
        DF["Pandas DataFrame"]
        SQL["SQL Table"]
    end

    subgraph "Core Helpers"
        GTV["get_test_validator_with_data"]
        BTB["build_test_backends_list_v3"]
    end

    subgraph "Execution Engine Space"
        PEE["PandasExecutionEngine"]
        SAE["SqlAlchemyExecutionEngine"]
        SEE["SparkDFExecutionEngine"]
    end

    DF --> GTV
    GTV --> PEE
    SQL --> GTV
    GTV --> SAE
    BTB -.-> GTV
```
Sources: [great_expectations/self_check/util.py:66-70](), [great_expectations/self_check/util.py:84]()

---

## Canonical Expectations Test Matrix

The "Canonical Expectations" suite ensures that every Expectation behaves identically across all supported backends. This is implemented in `tests/integration/data_sources_and_expectations/test_canonical_expectations.py`.

1.  **Test Data**: A standard set of data (often including nulls, outliers, and various types) is defined.
2.  **Backend Parameterization**: The test suite iterates through the list generated by `build_test_backends_list_v3`.
3.  **Validation**: For each backend, the Expectation is run, and the `ExpectationValidationResult` is compared against a "canonical" expected result [great_expectations/self_check/util.py:70-72]().

### Result Validation
The system uses `expectationSuiteValidationResultSchema` to validate that the output of an expectation execution matches the standard GX schema regardless of whether the underlying engine was Spark, SQLAlchemy, or Pandas [tests/conftest.py:70-72]().

Sources: [tests/integration/data_sources_and_expectations/test_canonical_expectations.py](), [great_expectations/self_check/util.py:49-54](), [tests/conftest.py:70-72]()

---

# Page: Packaging, Dependencies, and Static Analysis

# Packaging, Dependencies, and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [assets/docker/clickhouse/info.csv](assets/docker/clickhouse/info.csv)
- [ci/constraints-test/py312-min-install.txt](ci/constraints-test/py312-min-install.txt)
- [constraints-dev.txt](constraints-dev.txt)
- [contrib/cli/requirements.txt](contrib/cli/requirements.txt)
- [great_expectations/metrics/batch/__init__.py](great_expectations/metrics/batch/__init__.py)
- [great_expectations/metrics/batch/batch.py](great_expectations/metrics/batch/batch.py)
- [great_expectations/metrics/column/__init__.py](great_expectations/metrics/column/__init__.py)
- [great_expectations/metrics/column/column.py](great_expectations/metrics/column/column.py)
- [great_expectations/metrics/column_pair/column_pair.py](great_expectations/metrics/column_pair/column_pair.py)
- [great_expectations/metrics/metric.py](great_expectations/metrics/metric.py)
- [great_expectations/metrics/multi_column/__init__.py](great_expectations/metrics/multi_column/__init__.py)
- [great_expectations/metrics/multi_column/multi_column.py](great_expectations/metrics/multi_column/multi_column.py)
- [great_expectations/metrics/multi_column/sum_equal.py](great_expectations/metrics/multi_column/sum_equal.py)
- [pyproject.toml](pyproject.toml)
- [reqs/requirements-dev-arrow.txt](reqs/requirements-dev-arrow.txt)
- [reqs/requirements-dev-bigquery.txt](reqs/requirements-dev-bigquery.txt)
- [reqs/requirements-dev-clickhouse.txt](reqs/requirements-dev-clickhouse.txt)
- [reqs/requirements-dev-contrib.txt](reqs/requirements-dev-contrib.txt)
- [reqs/requirements-dev-gx-redshift.txt](reqs/requirements-dev-gx-redshift.txt)
- [reqs/requirements-dev-lite.txt](reqs/requirements-dev-lite.txt)
- [reqs/requirements-dev-snowflake.txt](reqs/requirements-dev-snowflake.txt)
- [reqs/requirements-dev-sqlalchemy.txt](reqs/requirements-dev-sqlalchemy.txt)
- [reqs/requirements-dev-sqlalchemy2.txt](reqs/requirements-dev-sqlalchemy2.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tasks.py](tasks.py)
- [tests/integration/data_sources_and_expectations/test_schemas.py](tests/integration/data_sources_and_expectations/test_schemas.py)
- [tests/integration/metrics/multi_column/__init__.py](tests/integration/metrics/multi_column/__init__.py)
- [tests/metrics/test_metric.py](tests/metrics/test_metric.py)
- [tests/test_packaging.py](tests/test_packaging.py)

</details>



This page details the infrastructure used to package Great Expectations (GX), manage its complex dependency matrix, and enforce code quality through static analysis and integrity testing.

## Packaging and Dependency Management

GX uses a combination of `setup.py` and segmented requirement files to manage a large surface area of optional dependencies (e.g., specific SQL dialects, cloud providers, and execution engines).

### The `setup.py` and Extras Mapping
The `setup.py` file dynamically constructs the `extras_require` dictionary by parsing files in the `reqs/` directory [setup.py:84-101](). It uses a mapping system to alias internal requirement filenames to user-facing install targets.

| Extra Key | Description / Mapping | Source File |
| :--- | :--- | :--- |
| `aws_secrets` | Aliased to `boto` | [setup.py:51]() |
| `s3` | Aliased to `boto` | [setup.py:55]() |
| `bigquery` | Includes `sqlalchemy2` + `google-cloud-bigquery` | [setup.py:54,75,116]() |
| `test` | Combines `lite`, `contrib`, `docs_test`, and `arrow` | [setup.py:109]() |
| `sqlalchemy2` | Parsed from `reqs/requirements-dev-lite.txt` | [setup.py:108]() |

The `get_extras_require` function identifies SQL-related extras and automatically appends the appropriate SQLAlchemy version requirements (1.x or 2.x) based on the dialect's compatibility [setup.py:113-116]().

### Requirement Segmentation
Dependencies are split into granular files within the `reqs/` directory to facilitate targeted CI environments and minimize bloat.
*   **`requirements.txt`**: The core dependencies required for the base GX installation [requirements.txt:1-23]().
*   **`reqs/requirements-dev-lite.txt`**: Minimal development dependencies, including `pytest`, `boto3`, and `sqlalchemy` [reqs/requirements-dev-lite.txt:1-23]().
*   **`reqs/requirements-dev-contrib.txt`**: Tools for project maintenance like `ruff`, `mypy`, and `invoke` [reqs/requirements-dev-contrib.txt:1-8]().

### Packaging Entity Map
The following diagram shows how the packaging configuration files relate to the final distribution.

```mermaid
graph TD
    subgraph "Input Space (Files)"
        A["setup.py"]
        B["requirements.txt"]
        C["reqs/requirements-dev-*.txt"]
        D["pyproject.toml"]
        E["MANIFEST.in"]
    end

    subgraph "Logic (Code Entities)"
        F["parse_requirements()"]
        G["get_extras_require()"]
        H["versioneer.get_version()"]
    end

    subgraph "Output (Distribution)"
        I["great_expectations Wheel"]
        J["PyPI Package Metadata"]
    end

    A -- "calls" --> F
    A -- "calls" --> G
    F -- "reads" --> B
    G -- "reads" --> C
    A -- "uses" --> H
    E -- "defines included files" --> I
    D -- "build-system config" --> I
    A -- "populates" --> J
```
**Sources:** [setup.py:13-35](), [setup.py:48-124](), [MANIFEST.in:1-18](), [pyproject.toml:1-3]()

## Static Analysis Configuration

GX enforces strict linting and type-checking rules defined in `pyproject.toml`.

### Ruff (Linting and Formatting)
The codebase uses **Ruff** for both linting and code formatting. The configuration is managed via the `[tool.ruff]` section in `pyproject.toml`.
*   **Linter**: The `lint` task in `tasks.py` executes `ruff check` [tasks.py:135]().
*   **Formatter**: The `format` task executes `ruff format` [tasks.py:102]().
*   **Imports**: Import sorting is handled via Ruff's `I` (isort) rules [tasks.py:70]().

### Mypy (Type Checking)
Mypy is configured with strict settings, including Pydantic and SQLAlchemy plugins [pyproject.toml:5-10]().
*   **Exclusions**: Legacy modules (e.g., `v012`) and modules pending full typing are explicitly excluded to maintain a passing CI state [pyproject.toml:34-99]().
*   **CI Enforcement**: The `static-analysis` job in GitHub Actions runs `invoke type-check --ci` [ .github/workflows/ci.yml:144]().

**Sources:** [pyproject.toml:5-33](), [tasks.py:130-146](), [.github/workflows/ci.yml:119-150]()

## Developer Tooling: PyInvoke

The `tasks.py` file defines a suite of `PyInvoke` commands that standardize developer workflows across local and CI environments.

| Command | Function | Code Reference |
| :--- | :--- | :--- |
| `invoke lint` | Runs Ruff linter and formatter. | [tasks.py:120]() |
| `invoke type-check` | Runs Mypy with optional daemon (`dmypy`) support. | [tasks.py:225]() |
| `invoke ci-tests` | Orchestrates pytest runs for CI, handling markers. | [tasks.py:341]() |
| `invoke public-api` | Generates a report on `@public_api` coverage. | [tasks.py:532]() |
| `invoke schema` | Validates or generates JSON schemas for GX objects. | [tasks.py:491]() |

### PyInvoke Task Workflow
This diagram illustrates how `tasks.py` acts as a facade for the underlying static analysis tools.

```mermaid
graph LR
    User["Developer / CI"] -- "inv lint" --> TaskLint["tasks.py:lint()"]
    User["Developer / CI"] -- "inv type-check" --> TaskType["tasks.py:type_check()"]
    
    subgraph "Tooling Layer"
        Ruff["Ruff (Linter/Formatter)"]
        Mypy["Mypy (Type Checker)"]
    end

    TaskLint -- "ctx.run('ruff check ...')" --> Ruff
    TaskType -- "ctx.run('mypy ...')" --> Mypy
    
    subgraph "CI Pipeline"
        GHA[".github/workflows/ci.yml"]
    end
    
    GHA -- "step: invoke lint" --> TaskLint
    GHA -- "step: invoke type-check" --> TaskType
```
**Sources:** [tasks.py:50-166](), [tasks.py:225-250](), [.github/workflows/ci.yml:140-145]()

## Packaging Integrity Tests

To ensure that the complex dependency tree remains consistent, GX includes specialized packaging tests in `tests/test_packaging.py`.

### Requirements Validation
The test `test_requirements_files` ensures that the various requirement files are subsets of each other where expected [tests/test_packaging.py:72-160](). For example:
*   `requirements.txt` must be a subset of `requirements-dev.txt` [tests/test_packaging.py:78]().
*   Specific database extras (e.g., `snowflake`, `postgresql`) must be subsets of the aggregate `requirements-dev-sqlalchemy.txt` [tests/test_packaging.py:106-121]().

### Dependency Ratcheting
The function `test_polish_and_ratchet_pins_and_upper_bounds` scans all requirement files for version pins (`==`) or upper bounds (`<`, `<=`). This serves as a "ratchet" to prevent the accidental introduction of new dependency constraints and to encourage moving toward flexible version ranges [tests/test_packaging.py:163-190]().

**Sources:** [tests/test_packaging.py:14-22](), [tests/test_packaging.py:72-133](), [tests/test_packaging.py:175-189]()

---

# Page: Documentation Infrastructure

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/components/examples_under_test.py](docs/docusaurus/docs/components/examples_under_test.py)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/sidebars.js](docs/docusaurus/sidebars.js)
- [docs/docusaurus/static/_redirects](docs/docusaurus/static/_redirects)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [docs/sphinx_api_docs_source/public_api_excludes.py](docs/sphinx_api_docs_source/public_api_excludes.py)
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py](docs/sphinx_api_docs_source/public_api_missing_threshold.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)

</details>



The Documentation Infrastructure for Great Expectations (GX) is a multi-layered system designed to provide high-quality, versioned, and verified technical guidance. It consists of a user-facing Docusaurus site, a formal Sphinx-based API reference, and a validation pipeline that ensures code snippets in the documentation remain functional and accurate against the current codebase.

## Documentation Ecosystem Overview

The documentation system bridges the gap between high-level conceptual guides and the low-level Python API. The infrastructure is managed through three primary subsystems:

| Subsystem | Technology | Primary Purpose |
| :--- | :--- | :--- |
| **User Documentation** | [Docusaurus](https://docusaurus.io/) | Conceptual guides, tutorials, and use-case references. |
| **API Reference** | [Sphinx](https://www.sphinx-doc.org/) | Technical reference for classes, methods, and the `@public_api`. |
| **Validation Pipeline** | Pytest / Custom Scripts | Testing documentation snippets to prevent "docs rot". |

### System Integration Diagram
The following diagram illustrates how the documentation sources are processed and validated.

**Documentation Build & Validation Flow**
```mermaid
graph TD
    subgraph "Source Content"
        MD["Markdown Docs (.md)"]
        PY_SNIP["Python Snippets (.py)"]
        CODE["GX Source Code"]
    end

    subgraph "Processing Engines"
        Docusaurus["Docusaurus Engine"]
        Sphinx["Sphinx / build_sphinx_api_docs.py"]
        SnippetValidator["validate_docs_snippets.py"]
    end

    subgraph "Output Artifacts"
        WebSite["docs.greatexpectations.io"]
        API_Ref["API Reference Section"]
        CI_Report["CI Snippet Status"]
    end

    MD --> Docusaurus
    PY_SNIP --> SnippetValidator
    PY_SNIP -- "remark-named-snippets" --> Docusaurus
    CODE -- "@public_api decorator" --> Sphinx
    Sphinx --> Docusaurus
    SnippetValidator --> CI_Report
    Docusaurus --> WebSite
    WebSite --> API_Ref
```
**Sources:** [docs/docusaurus/docusaurus.config.js:1-100](), [docs/docusaurus/docs/components/examples_under_test.py:1-20]()

---

## Docusaurus Site and Content Structure
The primary documentation site is built with Docusaurus, serving as the hub for all user-facing content. It utilizes a versioning system to support legacy releases (e.g., v0.17 and v0.18) while maintaining the current `gx-core` focus.

Key components include:
*   **Navigation:** Managed via `sidebars.js`, which defines the structure for "GX Core", "Learn", and "GX API" sections [docs/docusaurus/sidebars.js:1-204]().
*   **Plugins:** Integration with Algolia for search, PostHog for analytics, and Sentry for error tracking [docs/docusaurus/docusaurus.config.js:22-66]().
*   **Dynamic Data:** Versioning and environment variables (like `min_python`) are injected via React components [docs/docusaurus/docs/components/_data.jsx:1-5]().

For details, see **[Docusaurus Site and Content Structure](#10.1)**.

---

## Sphinx API Reference and Public API Governance
The API reference is generated from the source code docstrings using Sphinx. A strict governance model is enforced via the `@public_api` decorator to distinguish stable interfaces from internal utilities.

The build process involves:
*   **Public API Reporting:** Scripts like `public_api_report.py` track which methods are exposed [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-11]().
*   **Exclusion Logic:** `public_api_excludes.py` filters out internal Fluent interfaces and Marshmallow boilerplate to keep the reference clean [docs/sphinx_api_docs_source/public_api_excludes.py:15-35]().

For details, see **[Sphinx API Reference and Public API Governance](#10.2)**.

---

## Documentation Validation and Snippet Testing
To ensure that the code examples provided in the documentation actually work, GX employs a "snippets under test" architecture.

**Code-to-Docs Association Diagram**
```mermaid
graph LR
    subgraph "Code Entity Space"
        ITF["IntegrationTestFixture"]
        BED["BackendDependencies"]
        EUT["examples_under_test.py"]
    end

    subgraph "Natural Language Space"
        SNIP_TAG["# <snippet_name>"]
        DOC_PAGE["Markdown Guide"]
    end

    EUT -- "references" --> ITF
    ITF -- "requires" --> BED
    ITF -- "validates" --> SNIP_TAG
    SNIP_TAG -- "embedded in" --> DOC_PAGE
```

Key validation mechanisms:
*   **Registry:** `examples_under_test.py` maps documentation scripts to `IntegrationTestFixture` objects for CI execution [docs/docusaurus/docs/components/examples_under_test.py:11-40]().
*   **Snippet Injection:** The `remark-named-snippets` plugin pulls tagged code blocks directly into Markdown files [docs/docusaurus/docusaurus.config.js:3-3]().
*   **CI Enforcement:** The `docs-snippets` job runs these fixtures against various backends (PostgreSQL, Spark, etc.) to verify correctness [docs/docusaurus/docs/components/examples_under_test.py:31-38]().

For details, see **[Documentation Validation and Snippet Testing](#10.3)**.

---

## Use Case Reference Pages
A significant portion of the "Learn" section is dedicated to Data Quality use cases, providing standardized patterns for common validation tasks:
*   **Schema Validation:** Ensuring structural integrity [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md:6-17]().
*   **Missingness:** Managing null values and intermittent data gaps [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md:6-10]().
*   **Other Dimensions:** Coverage for Volume, Distribution, Freshness, Integrity, and Uniqueness.

**Sources:**
* [docs/docusaurus/docusaurus.config.js:1-200]()
* [docs/docusaurus/sidebars.js:151-204]()
* [docs/docusaurus/docs/components/examples_under_test.py:1-100]()
* [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-50]()
* [docs/sphinx_api_docs_source/public_api_excludes.py:1-50]()

---

# Page: Docusaurus Site and Content Structure

# Docusaurus Site and Content Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [docs/docusaurus/.env.example](docs/docusaurus/.env.example)
- [docs/docusaurus/.gitignore](docs/docusaurus/.gitignore)
- [docs/docusaurus/___test___/githubBadge.test.js](docs/docusaurus/___test___/githubBadge.test.js)
- [docs/docusaurus/___test___/wasThisHelpful.test.js](docs/docusaurus/___test___/wasThisHelpful.test.js)
- [docs/docusaurus/__mocks__/@docusaurus/router.js](docs/docusaurus/__mocks__/@docusaurus/router.js)
- [docs/docusaurus/babel.config.js](docs/docusaurus/babel.config.js)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/components/examples_under_test.py](docs/docusaurus/docs/components/examples_under_test.py)
- [docs/docusaurus/docs/core/introduction/try_gx.md](docs/docusaurus/docs/core/introduction/try_gx.md)
- [docs/docusaurus/docs/gx_welcome.md](docs/docusaurus/docs/gx_welcome.md)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/delivery.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/delivery.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/gx_in_your_data_pipeline_lp.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/gx_in_your_data_pipeline_lp.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/ingestion.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/ingestion.md)
- [docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/transformation.md](docs/docusaurus/docs/reference/learn/gx_in_your_data_pipeline/transformation.md)
- [docs/docusaurus/docs/reference/learn/reference_overview.md](docs/docusaurus/docs/reference/learn/reference_overview.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/jest.config.js](docs/docusaurus/jest.config.js)
- [docs/docusaurus/jest.setup.js](docs/docusaurus/jest.setup.js)
- [docs/docusaurus/netlify/functions/createJiraTicketInDocsBoard.js](docs/docusaurus/netlify/functions/createJiraTicketInDocsBoard.js)
- [docs/docusaurus/package.json](docs/docusaurus/package.json)
- [docs/docusaurus/scripts/remark-named-snippets/common.js](docs/docusaurus/scripts/remark-named-snippets/common.js)
- [docs/docusaurus/scripts/remark-named-snippets/index.js](docs/docusaurus/scripts/remark-named-snippets/index.js)
- [docs/docusaurus/scripts/remark-named-snippets/snippet.js](docs/docusaurus/scripts/remark-named-snippets/snippet.js)
- [docs/docusaurus/sidebars.js](docs/docusaurus/sidebars.js)
- [docs/docusaurus/src/components/NavbarItems/GithubNavbarItem/index.js](docs/docusaurus/src/components/NavbarItems/GithubNavbarItem/index.js)
- [docs/docusaurus/src/components/NavbarItems/GithubNavbarItem/styles.module.scss](docs/docusaurus/src/components/NavbarItems/GithubNavbarItem/styles.module.scss)
- [docs/docusaurus/src/components/WasThisHelpful/index.js](docs/docusaurus/src/components/WasThisHelpful/index.js)
- [docs/docusaurus/src/components/WasThisHelpful/styles.module.scss](docs/docusaurus/src/components/WasThisHelpful/styles.module.scss)
- [docs/docusaurus/src/css/custom.scss](docs/docusaurus/src/css/custom.scss)
- [docs/docusaurus/src/css/left_navigation.scss](docs/docusaurus/src/css/left_navigation.scss)
- [docs/docusaurus/src/css/navbar.scss](docs/docusaurus/src/css/navbar.scss)
- [docs/docusaurus/src/css/sass_variables.scss](docs/docusaurus/src/css/sass_variables.scss)
- [docs/docusaurus/src/css/tabs.scss](docs/docusaurus/src/css/tabs.scss)
- [docs/docusaurus/src/sentry.js](docs/docusaurus/src/sentry.js)
- [docs/docusaurus/src/theme/DocCard/index.js](docs/docusaurus/src/theme/DocCard/index.js)
- [docs/docusaurus/src/theme/DocSidebarItems/index.js](docs/docusaurus/src/theme/DocSidebarItems/index.js)
- [docs/docusaurus/src/theme/MDXContent/index.js](docs/docusaurus/src/theme/MDXContent/index.js)
- [docs/docusaurus/src/theme/NavbarItem/ComponentTypes.js](docs/docusaurus/src/theme/NavbarItem/ComponentTypes.js)
- [docs/docusaurus/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js](docs/docusaurus/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js)
- [docs/docusaurus/src/theme/Root/index.js](docs/docusaurus/src/theme/Root/index.js)
- [docs/docusaurus/src/theme/SearchBar/index.js](docs/docusaurus/src/theme/SearchBar/index.js)
- [docs/docusaurus/src/theme/SearchBar/styles.module.scss](docs/docusaurus/src/theme/SearchBar/styles.module.scss)
- [docs/docusaurus/static/_redirects](docs/docusaurus/static/_redirects)
- [docs/docusaurus/static/img/close_icon.svg](docs/docusaurus/static/img/close_icon.svg)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/components/_prerequisites.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_prerequisites.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/oss/contributing/components/prerequisites.jsx](docs/docusaurus/versioned_docs/version-0.18/oss/contributing/components/prerequisites.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/oss/deployment_patterns/components/deployment_pattern_prerequisites.jsx](docs/docusaurus/versioned_docs/version-0.18/oss/deployment_patterns/components/deployment_pattern_prerequisites.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/oss/guides/connecting_to_your_data/components/prerequisites.jsx](docs/docusaurus/versioned_docs/version-0.18/oss/guides/connecting_to_your_data/components/prerequisites.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/oss/guides/expectations/creating_custom_expectations/components/prerequisites.jsx](docs/docusaurus/versioned_docs/version-0.18/oss/guides/expectations/creating_custom_expectations/components/prerequisites.jsx)
- [docs/docusaurus/versioned_docs/version-0.18/oss/guides/setup/installation/components_local/_install_great_expectations.mdx](docs/docusaurus/versioned_docs/version-0.18/oss/guides/setup/installation/components_local/_install_great_expectations.mdx)
- [docs/docusaurus/yarn.lock](docs/docusaurus/yarn.lock)
- [docs/sphinx_api_docs_source/public_api_excludes.py](docs/sphinx_api_docs_source/public_api_excludes.py)
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py](docs/sphinx_api_docs_source/public_api_missing_threshold.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)

</details>



The Great Expectations (GX) documentation site is built using [Docusaurus](https://docusaurus.io/), a React-based static site generator. It serves as the primary interface for GX Core documentation, API references, and learning resources. The infrastructure integrates several third-party services for analytics, search, and error tracking, while employing custom remark plugins to maintain synchronization between the codebase and documentation snippets.

## Core Configuration and Services

The site's behavior and integrations are defined in `docs/docusaurus/docusaurus.config.js`. This configuration manages the visual theme, navigation, and external service providers.

### Integrated Services
The documentation site leverages a suite of tools to monitor and enhance user experience:
*   **Algolia Search**: Provides contextual search capabilities. The configuration specifies `appId`, `apiKey`, and `indexName` [docs/docusaurus/docusaurus.config.js:58-66]().
*   **PostHog**: Used for documentation analytics, tracking page views via the `history_change` method for SPA (Single Page Application) tracking [docs/docusaurus/docusaurus.config.js:31-41]().
*   **Sentry**: Integrated for error reporting using a DSN provided via environment variables and a custom client module [docs/docusaurus/docusaurus.config.js:18-21]().
*   **Google Tag Manager (GTM)**: Managed via `docusaurus-gtm-plugin` with a specific container ID (`GTM-K63L45F`) [docs/docusaurus/docusaurus.config.js:25-30]().

### Navigation and Sidebars
Navigation is structured through `docs/docusaurus/sidebars.js`, which defines three primary sections:
1.  **`gx_core`**: The main user guide covering environment setup, connecting to data, and running validations [docs/docusaurus/sidebars.js:2-150]().
2.  **`gx_apis`**: A section that uses the `autogenerated` type to pull in API references from the `reference/api` directory [docs/docusaurus/sidebars.js:151-166]().
3.  **`learn`**: High-level conceptual content, including data quality use cases and integration tutorials [docs/docusaurus/sidebars.js:167-204]().

**Sources:**
*   [docs/docusaurus/docusaurus.config.js:1-188]()
*   [docs/docusaurus/sidebars.js:1-204]()

## Content Management and Versioning

### Versioning Strategy
The site supports versioned documentation to accommodate legacy users. The `docsVersionDropdown` in the navbar allows users to switch between the current version and older releases, specifically highlighting "0.17.x and earlier" [docs/docusaurus/docusaurus.config.js:106-117](). The deployment version is tracked globally in the `great_expectations/deployment_version` file [great_expectations/deployment_version:1-1]().

### Global Data Components
Reusable data points, such as the current release version and supported Python versions, are managed in `docs/docusaurus/docs/components/_data.jsx`. This allows documentation pages to dynamically reference these values (e.g., `min_python: "3.10"`) without manual updates across multiple markdown files [docs/docusaurus/docs/components/_data.jsx:1-5]().

### Redirect Manifest
To prevent broken links after site restructuring, a redirect manifest is maintained at `docs/docusaurus/static/_redirects`. This file contains mappings from legacy URL patterns (like `/en/latest/`) to the current Docusaurus structure [docs/docusaurus/static/_redirects:1-82]().

**Sources:**
*   [great_expectations/deployment_version:1-1]()
*   [docs/docusaurus/docs/components/_data.jsx:1-5]()
*   [docs/docusaurus/static/_redirects:1-82]()

## Code Snippet Synchronization

GX uses a custom documentation pipeline to ensure that code examples in the docs remain functional and accurate.

### `remark-named-snippets` Plugin
The site utilizes a custom Remark plugin, `remark-named-snippets`, to import code from actual Python scripts into markdown files [docs/docusaurus/docusaurus.config.js:3-4](). This ensures that the documentation always reflects the latest tested code.

### Snippet Testing Infrastructure
Documentation examples are treated as integration tests. The file `docs/docusaurus/docs/components/examples_under_test.py` registers scripts that are executed during CI.
*   **`IntegrationTestFixture`**: Used to define a test case for a documentation script, specifying the `user_flow_script` path and any `backend_dependencies` (e.g., `POSTGRESQL`, `SPARK`) [docs/docusaurus/docs/components/examples_under_test.py:12-38]().
*   **Snippet Validation**: The `package.json` includes a `snippet-check` script that runs `node scripts/remark-named-snippets/snippet.js` to verify that all referenced snippets exist and are correctly tagged [docs/docusaurus/package.json:16-16]().

### Code Snippet Data Flow
The following diagram illustrates how a Python script becomes a documentation snippet.

**Diagram: Snippet Extraction and Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Docs)"
        MD["Markdown File (.md)"]
        SNIP_REF["remark-code-import syntax"]
    end

    subgraph "Code Entity Space (Source)"
        PY_FILE["Python Example Script (.py)"]
        TAG["# <snippet name>"]
        FIXTURE["IntegrationTestFixture"]
    end

    subgraph "Build & CI Pipeline"
        REMARK["remark-named-snippets plugin"]
        PYTEST["pytest --docs-tests"]
        CHECK["snippet-check (Node.js)"]
    end

    PY_FILE -->|Contains| TAG
    MD -->|References| SNIP_REF
    SNIP_REF -->|Resolved by| REMARK
    REMARK -->|Extracts from| TAG
    PY_FILE -->|Registered in| FIXTURE
    FIXTURE -->|Executed by| PYTEST
    CHECK -->|Validates| MD
    CHECK -->|Validates| PY_FILE
```
**Sources:**
*   [docs/docusaurus/docusaurus.config.js:3-4]()
*   [docs/docusaurus/docs/components/examples_under_test.py:9-38]()
*   [docs/docusaurus/package.json:16-17]()

## Data Quality Use Cases
The documentation includes a specialized section for "Data Quality use cases" located under the `learn` sidebar [docs/docusaurus/sidebars.js:179-191](). These pages provide conceptual references for common data validation patterns:
*   **Distribution**: Validating statistical properties.
*   **Freshness**: Ensuring data is up-to-date.
*   **Integrity**: Checking relationships between datasets.
*   **Missingness**: Handling nulls and empty values.
*   **Schema**: Validating data types and structures.
*   **Uniqueness**: Ensuring no duplicate records.
*   **Volume**: Monitoring row counts and data size.

### Infrastructure Integration Diagram
This diagram shows the relationship between the Docusaurus configuration and the external services/plugins used to render the site.

**Diagram: Docusaurus System Architecture**
```mermaid
graph LR
    subgraph "Docusaurus Config (docusaurus.config.js)"
        PLUGINS["Plugins Array"]
        THEME["themeConfig"]
        SCRIPTS["scripts Array"]
    end

    subgraph "Analytics & Monitoring"
        PH["posthog-docusaurus"]
        GTM["docusaurus-gtm-plugin"]
        SENTRY["sentry.js (Client Module)"]
    end

    subgraph "Search & Navigation"
        ALGOLIA["Algolia Search API"]
        SIDEBARS["sidebars.js"]
    end

    subgraph "Content Processing"
        RNM["remark-named-snippets"]
        RCI["remark-code-import"]
    end

    PLUGINS --> PH
    PLUGINS --> GTM
    THEME --> ALGOLIA
    THEME --> SIDEBARS
    SCRIPTS -->|set-tab.js| THEME
    RNM -->|Processes| PLUGINS
    RCI -->|Processes| PLUGINS
    SENTRY -->|customFields| DocusaurusConfig["DocusaurusConfig Object"]
```
**Sources:**
*   [docs/docusaurus/docusaurus.config.js:18-66]()
*   [docs/docusaurus/sidebars.js:1-204]()
*   [docs/docusaurus/package.json:19-48]()

---

# Page: Sphinx API Reference and Public API Governance

# Sphinx API Reference and Public API Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docusaurus/docs/components/examples_under_test.py](docs/docusaurus/docs/components/examples_under_test.py)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md)
- [docs/docusaurus/sidebars.js](docs/docusaurus/sidebars.js)
- [docs/docusaurus/src/css/api_docs/api_docs.scss](docs/docusaurus/src/css/api_docs/api_docs.scss)
- [docs/docusaurus/static/_redirects](docs/docusaurus/static/_redirects)
- [docs/docusaurus/versions.json](docs/docusaurus/versions.json)
- [docs/sphinx_api_docs_source/README.md](docs/sphinx_api_docs_source/README.md)
- [docs/sphinx_api_docs_source/__init__.py](docs/sphinx_api_docs_source/__init__.py)
- [docs/sphinx_api_docs_source/build_sphinx_api_docs.py](docs/sphinx_api_docs_source/build_sphinx_api_docs.py)
- [docs/sphinx_api_docs_source/conf.py](docs/sphinx_api_docs_source/conf.py)
- [docs/sphinx_api_docs_source/include_exclude_definition.py](docs/sphinx_api_docs_source/include_exclude_definition.py)
- [docs/sphinx_api_docs_source/printable_definition.py](docs/sphinx_api_docs_source/printable_definition.py)
- [docs/sphinx_api_docs_source/public_api_excludes.py](docs/sphinx_api_docs_source/public_api_excludes.py)
- [docs/sphinx_api_docs_source/public_api_includes.py](docs/sphinx_api_docs_source/public_api_includes.py)
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py](docs/sphinx_api_docs_source/public_api_missing_threshold.py)
- [docs/sphinx_api_docs_source/public_api_report.py](docs/sphinx_api_docs_source/public_api_report.py)
- [docs/sphinx_api_docs_source/test_build_sphinx_api_docs.py](docs/sphinx_api_docs_source/test_build_sphinx_api_docs.py)
- [docs/sphinx_api_docs_source/utils.py](docs/sphinx_api_docs_source/utils.py)
- [great_expectations/core/http.py](great_expectations/core/http.py)
- [great_expectations/datasource/fluent/config.py](great_expectations/datasource/fluent/config.py)
- [great_expectations/datasource/fluent/constants.py](great_expectations/datasource/fluent/constants.py)
- [great_expectations/datasource/fluent/fluent_base_model.py](great_expectations/datasource/fluent/fluent_base_model.py)
- [tests/core/test_http.py](tests/core/test_http.py)
- [tests/datasource/fluent/test_config.py](tests/datasource/fluent/test_config.py)
- [tests/scripts/test_public_api_report.py](tests/scripts/test_public_api_report.py)

</details>



The Sphinx-based API reference serves as the technical source of truth for the Great Expectations (GX) Public API. It automates the generation of documentation by scanning the codebase for entities marked with the `@public_api` decorator and verifying their usage against documentation examples. This ensures that the published API documentation is both accurate and reflective of the stable surface area guaranteed to users.

## Architecture Overview

The documentation infrastructure bridges the gap between the Python source code and the Docusaurus-based documentation site. The process involves three main phases:
1.  **Governance**: Identifying what constitutes the Public API using decorators and inclusion/exclusion lists.
2.  **Validation**: Comparing the identified Public API against actual usage in documentation snippets to ensure everything documented is governed.
3.  **Generation**: Using Sphinx to build HTML stubs, which are then transformed into MDX files for Docusaurus.

### Data Flow: Code to API Reference

The following diagram illustrates how code entities are processed into the final API documentation.

**API Documentation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Docs)"
        DOCS_EXAMPLES["Documentation Examples (Python Snippets)"]
        DOCUSAURUS["Docusaurus MDX Files"]
    end

    subgraph "Code Entity Space (GX Core)"
        SOURCE_CODE["GX Source Code (*.py)"]
        PUBLIC_API_DECORATOR["@public_api Decorator"]
        EXCLUDES["public_api_excludes.py"]
        INCLUDES["public_api_includes.py"]
        THRESHOLD["public_api_missing_threshold.py"]
    end

    subgraph "Processing Layer"
        PARSER["DocsExampleParser"]
        CHECKER["PublicAPIChecker"]
        BUILDER["SphinxInvokeDocsBuilder"]
    end

    SOURCE_CODE -->|Decorated with| PUBLIC_API_DECORATOR
    PUBLIC_API_DECORATOR --> CHECKER
    DOCS_EXAMPLES -->|Parsed by| PARSER
    
    PARSER -->|Usages| CHECKER
    EXCLUDES -->|Filter| CHECKER
    INCLUDES -->|Manual Additions| CHECKER
    THRESHOLD -->|Legacy Grace List| CHECKER

    CHECKER -->|Validated Definitions| BUILDER
    BUILDER -->|sphinx-build| DOCUSAURUS
```

**Sources:**
- [docs/sphinx_api_docs_source/public_api_report.py:7-51]()
- [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:71-103]()
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-5]()

---

## Public API Governance Tools

### The `@public_api` Decorator
The primary mechanism for marking a class or function as public is the `@public_api` decorator. The `PublicAPIChecker` scans the AST (Abstract Syntax Tree) for this decorator to build the baseline of supported features [docs/sphinx_api_docs_source/public_api_report.py:79-80]().

### Inclusion and Exclusion Logic
Because AST parsing and string matching in documentation can produce false positives or negatives, GX uses configuration files to fine-tune the API surface:

*   **`public_api_excludes.py` (`DEFAULT_EXCLUDES`)**: Contains `IncludeExcludeDefinition` objects to ignore specific files or names. For example, internal Marshmallow `dump` methods or Fluent interfaces not yet ready for public consumption are excluded here [docs/sphinx_api_docs_source/public_api_excludes.py:15-36]().
*   **`public_api_includes.py`**: Explicitly adds items to the public API that might not be easily caught by the decorator scanner.
*   **`public_api_missing_threshold.py` (`ITEMS_IGNORED_FROM_PUBLIC_API`)**: A "grace list" of items that appear in documentation but lack the `@public_api` decorator. This list is intended to be driven to zero over time [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-11]().

**Key Classes for Governance**
| Class | Responsibility |
| :--- | :--- |
| `Definition` | A dataclass storing the name, filepath, and AST node of a code entity [docs/sphinx_api_docs_source/public_api_report.py:84-96](). |
| `DocsExampleParser` | Scans documentation examples to find all imports and method calls [docs/sphinx_api_docs_source/public_api_report.py:122-142](). |
| `CodeParser` | Walks the GX codebase to find all class and function definitions [docs/sphinx_api_docs_source/public_api_report.py:18-21](). |
| `PublicAPIChecker` | The engine that reconciles `DocsExampleParser` results with `@public_api` definitions and exclude lists [docs/sphinx_api_docs_source/public_api_report.py:23-41](). |

**Sources:**
- [docs/sphinx_api_docs_source/public_api_report.py:84-142]()
- [docs/sphinx_api_docs_source/public_api_excludes.py:15-168]()
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py:11-151]()

---

## Sphinx Build Process

The build is orchestrated by the `SphinxInvokeDocsBuilder` class, typically triggered via a PyInvoke task.

### Implementation Details
The builder performs the following steps:
1.  **Dependency Check**: Ensures `sphinx`, `myst_parser`, and `bs4` are installed [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:125-141]().
2.  **Stub Generation**: Creates temporary `.rst` or `.md` stubs for classes and modules to guide Sphinx [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:112-113]().
3.  **Sphinx Execution**: Runs `sphinx-build -M html` to generate raw HTML documentation in a temporary directory [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:144-153]().
4.  **MDX Conversion**: Parses the generated HTML (specifically the `<section>` tags) and converts it into `.mdx` files compatible with Docusaurus [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:162-187]().

### Data Entity Association

This diagram shows the relationship between the build script classes and the file system entities they manage.

**Builder Entity Mapping**
```mermaid
classDiagram
    class SphinxInvokeDocsBuilder {
        +repo_root: Path
        +api_docs_source_path: Path
        +docusaurus_api_docs_path: Path
        +build_docs()
        -_build_html_api_docs_in_temp_folder()
        -_create_mdx_files_for_docusaurus_from_sphinx_html()
    }

    class SidebarEntry {
        +name: str
        +md_relpath: Path
        +type: SidebarEntryType
    }

    class PrintableDefinition {
        +file: Path
        +name: str
    }

    SphinxInvokeDocsBuilder "1" --> "*" SidebarEntry : generates
    SphinxInvokeDocsBuilder ..> PrintableDefinition : references via threshold
    
    note for SphinxInvokeDocsBuilder "Located in build_sphinx_api_docs.py"
    note for SidebarEntry "Located in build_sphinx_api_docs.py"
    note for PrintableDefinition "Located in printable_definition.py"
```

**Sources:**
- [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:71-101]()
- [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:59-68]()
- [docs/sphinx_api_docs_source/printable_definition.py:1-10]()

---

## Developer Workflows

### The `public-api` PyInvoke Task
Developers use the `public-api` task to verify governance compliance. This task executes the `PublicAPIReport` logic to identify:
*   Items marked `@public_api` but not used in docs.
*   Items used in docs but not marked `@public_api`.
*   Violations of the missing threshold.

### Adding to Public API
To expose a new class or method:
1.  Apply the `@public_api` decorator to the definition.
2.  Ensure the entity is imported or used in at least one documentation example script (e.g., in `docs/docusaurus/docs/core/`).
3.  Run the build script to verify the entity appears in `docs/docusaurus/docs/reference/api/`.

**Sources:**
- [docs/sphinx_api_docs_source/public_api_report.py:46-51]()
- [docs/sphinx_api_docs_source/build_sphinx_api_docs.py:1-16]()
- [docs/docusaurus/sidebars.js:151-166]()

---

# Page: Documentation Validation and Snippet Testing

# Documentation Validation and Snippet Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/checks/check_name_tag_snippets_referenced.py](ci/checks/check_name_tag_snippets_referenced.py)
- [ci/checks/check_no_line_number_snippets.py](ci/checks/check_no_line_number_snippets.py)
- [ci/checks/check_only_name_tag_snippets.py](ci/checks/check_only_name_tag_snippets.py)
- [ci/checks/validate_docs_snippets.py](ci/checks/validate_docs_snippets.py)
- [docs/build_docs](docs/build_docs)
- [docs/docs_build.py](docs/docs_build.py)
- [docs/docusaurus/README.md](docs/docusaurus/README.md)
- [docs/docusaurus/docs/components/examples_under_test.py](docs/docusaurus/docs/components/examples_under_test.py)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md)
- [docs/docusaurus/sidebars.js](docs/docusaurus/sidebars.js)
- [docs/docusaurus/static/_redirects](docs/docusaurus/static/_redirects)
- [docs/logging.py](docs/logging.py)
- [docs/sphinx_api_docs_source/public_api_excludes.py](docs/sphinx_api_docs_source/public_api_excludes.py)
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py](docs/sphinx_api_docs_source/public_api_missing_threshold.py)

</details>



The documentation validation infrastructure ensures that code examples within the Great Expectations (GX) documentation remain accurate, functional, and synchronized with the core library. This is achieved through a multi-layered system that treats documentation snippets as first-class integration tests, validates snippet referencing, and enforces naming conventions.

## Overview of the Validation Pipeline

The validation process ensures that every Python code example shown to users has been executed against a real backend (e.g., Pandas, PostgreSQL, Spark) and that all snippets defined in the codebase are actually used in the Docusaurus site.

### High-Level Data Flow

The following diagram illustrates how code moves from source files into the documentation while being validated by the CI pipeline.

**Snippet Validation and Testing Flow**
```mermaid
graph TD
    subgraph "Source Code Space"
        A["Python Example Scripts"] -- "Contains # <snippet_name>" --> B["Snippet Registry"]
        C["examples_under_test.py"] -- "Defines" --> D["IntegrationTestFixture"]
    end

    subgraph "Testing & Validation"
        E["pytest --docs-tests"] -- "Runs" --> F["test_script_runner.py"]
        F -- "Executes" --> A
        G["validate_docs_snippets.py"] -- "Verifies" --> H["Snippet Integrity"]
        I["check_name_tag_snippets_referenced.py"] -- "Cross-checks" --> J["Docusaurus MD Files"]
    end

    subgraph "Documentation Space"
        J -- "Includes" --> K["Named Snippets"]
        K -- "Rendered by" --> L["Docusaurus Remark Plugin"]
    end

    D --> F
    A --> G
    A --> I
```
Sources: [docs/docusaurus/docs/components/examples_under_test.py:1-9](), [ci/checks/check_name_tag_snippets_referenced.py:1-20]().

## Integration Testing for Examples

Documentation examples are registered in `docs/docusaurus/docs/components/examples_under_test.py` using the `IntegrationTestFixture` class. This allows the CI system to treat documentation scripts as integration tests.

### IntegrationTestFixture and BackendDependencies

Each test fixture specifies the script path and the infrastructure required to run it.

- **`IntegrationTestFixture`**: A configuration object that defines the `name` of the test, the `user_flow_script` (the actual `.py` file), and optional data directories [docs/docusaurus/docs/components/examples_under_test.py:11-21]().
- **`BackendDependencies`**: An Enum used to signal which external services (PostgreSQL, Spark, AWS, Azure, etc.) must be available for the test to execute [docs/docusaurus/docs/components/examples_under_test.py:33-37]().

| Feature | Description |
| :--- | :--- |
| **User Flow Script** | The relative path to the Python script used in docs. |
| **Backend Dependencies** | List of `BackendDependencies` (e.g., `POSTGRESQL`, `SPARK`). |
| **Data Directories** | Paths to sample datasets required by the script. |

Sources: [docs/docusaurus/docs/components/examples_under_test.py:6-38]().

## Snippet Management and Validation Tools

GX uses "named snippets" (code blocks wrapped in `# <name>` and `# </name>` comments) to pull specific lines of code into Docusaurus Markdown files. Several scripts enforce the integrity of these snippets.

### Key Validation Scripts

1.  **`validate_docs_snippets.py`**: Ensures that snippets within Python files are syntactically correct and follow the required tagging format.
2.  **`check_name_tag_snippets_referenced.py`**: Scans all `.md` and `.mdx` files in the `docs/` directory to ensure that every named snippet defined in the Python example scripts is actually referenced in the documentation. This prevents "dead" code examples from lingering in the codebase.
3.  **`check_only_name_tag_snippets.py`**: Enforces the use of named snippets over older, line-number-based snippets, which are fragile and break when code is reformatted.
4.  **`check_no_line_number_snippets.py`**: Specifically blocks the use of the `line=` attribute in Docusaurus code blocks to ensure maintainability.

**Code Entity Mapping: Snippet Validation**
```mermaid
graph LR
    subgraph "Validation Logic"
        VDS["validate_docs_snippets.py"]
        CNTS["check_name_tag_snippets_referenced.py"]
        CONTS["check_only_name_tag_snippets.py"]
    end

    subgraph "Filesystem Entities"
        PY["example_script.py"]
        MD["documentation.md"]
    end

    VDS -- "Validates Tags" --> PY
    CNTS -- "Matches Tag to Reference" --> MD
    CNTS -- "Matches Tag to Reference" --> PY
    CONTS -- "Forbids line-number refs" --> MD
```
Sources: [ci/checks/check_name_tag_snippets_referenced.py:1-20](), [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md:52-53]().

## Continuous Integration (CI) Integration

The `docs-snippets` job in the CI pipeline orchestrates these checks.

### Execution Workflow
1.  **Dependency Installation**: The `docs/build_docs` script installs library dev dependencies and Sphinx API doc requirements [docs/build_docs:1-8]().
2.  **Invoke Tasks**: The `tasks.py` file provides `invoke docs --build` which triggers the Docusaurus build and runs the validation scripts [docs/docusaurus/README.md:18-20](), [docs/docs_build.py:27-33]().
3.  **Pytest Runner**: The command `pytest --docs-tests -k <test_name> tests/integration/test_script_runner.py` is used to execute specific documentation scripts registered in `examples_under_test.py` [docs/docusaurus/docs/components/examples_under_test.py:14-15]().

### Public API Cross-Referencing
The validation system also interacts with the Public API governance. Files like `public_api_excludes.py` and `public_api_missing_threshold.py` help the documentation builder determine which methods should be surfaced in the API reference, ensuring that snippets only demonstrate supported `@public_api` methods [docs/sphinx_api_docs_source/public_api_excludes.py:1-15](), [docs/sphinx_api_docs_source/public_api_missing_threshold.py:11-40]().

Sources: [docs/build_docs:1-12](), [docs/docs_build.py:27-33](), [docs/docusaurus/README.md:44-50]().

---

# Page: Contrib and Extension Packages

# Contrib and Extension Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_package_gallery.py](assets/scripts/build_package_gallery.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py)
- [contrib/cli/README.md](contrib/cli/README.md)
- [contrib/cli/great_expectations_contrib/cli.py](contrib/cli/great_expectations_contrib/cli.py)
- [contrib/cli/great_expectations_contrib/commands.py](contrib/cli/great_expectations_contrib/commands.py)
- [contrib/cli/great_expectations_contrib/package.py](contrib/cli/great_expectations_contrib/package.py)
- [contrib/cli/setup.py](contrib/cli/setup.py)
- [contrib/cli/tests/test_package.py](contrib/cli/tests/test_package.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py)

</details>



The `contrib/` directory serves as the primary hub for community-driven extensions to Great Expectations (GX). This ecosystem allows users to share custom Expectations, Profilers, and integrations without requiring them to be part of the core library. The framework includes a dedicated CLI for package management, a standardized manifest system for metadata, and an experimental gallery for discovery.

### Contrib Ecosystem Overview

The contrib architecture is designed to bridge the gap between user-defined code and the formal GX Expectation library. Packages within `contrib/` typically include custom `Expectation` classes, specialized `MetricProvider` implementations, and often integration with external data science libraries like `scipy` or `DataProfiler`.

#### Contrib vs. Core
| Feature | Core GX | Contrib Packages |
| :--- | :--- | :--- |
| **Maintenance** | GX Core Team | Community Contributors |
| **Stability** | Production-ready | Variable (Concept to Production) |
| **Testing** | Full CI/CD suite | Package-specific tests |
| **Maturity** | `Maturity.PRODUCTION` | Defined in `package_info.yml` |

**Sources:**
- [contrib/cli/great_expectations_contrib/package.py:71-76]()
- [contrib/cli/great_expectations_contrib/package.py:79-94]()

---

### Package Management and Metadata

Every contrib package is governed by a manifest system that tracks its maturity, dependencies, and contributors. The `GreatExpectationsContribPackageManifest` class [contrib/cli/great_expectations_contrib/package.py:79-97]() acts as the central data structure for this metadata.

#### Manifest Components
- **Maturity Status**: Packages progress through `CONCEPT_ONLY`, `EXPERIMENTAL`, `BETA`, and `PRODUCTION` [contrib/cli/great_expectations_contrib/package.py:71-76]().
- **Expectation Diagnostics**: The system automatically parses Expectations to generate diagnostic reports [contrib/cli/great_expectations_contrib/package.py:106-113]().
- **Social Metadata**: Tracks `DomainExpert` [contrib/cli/great_expectations_contrib/package.py:62-69]() and `GitHubUser` [contrib/cli/great_expectations_contrib/package.py:42-46]() info for community recognition.

For details on using the management tools, see [Contrib CLI and Package Management](#11.1).

**Sources:**
- [contrib/cli/great_expectations_contrib/package.py:1-120]()
- [assets/scripts/build_package_gallery.py:25-40]()

---

### Notable Extension Families

The `contrib/` directory hosts several high-impact integrations and experimental statistical suites.

#### 1. DataProfiler Integration
The `capitalone_dataprofiler_expectations` package provides a deep integration with Capital One's DataProfiler. It includes:
- **`DataProfilerColumnDomainBuilder`**: Emits domains based on DataProfiler reports [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py:29-32]().
- **`DataProfilerStructuredDataAssistant`**: A specialized Data Assistant for automated profiling [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:34-37]().

#### 2. Experimental Statistical Expectations
The `great_expectations_experimental` suite contains advanced statistical Expectations such as:
- **Kurtosis & Skew**: `ExpectColumnKurtosisToBeBetween` [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:102]() and `ExpectColumnSkewToBeBetween` [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py:160]().
- **Distributional Distance**: `ExpectColumnWassersteinDistanceToBeLessThan` [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:134]().
- **Normality Tests**: `ExpectColumnValuesToBeNormallyDistributed` [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py:123]().

For a full list of available extensions, see [Notable Contrib Packages](#11.2).

**Sources:**
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:34-70]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-58]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:16-38]()

---

### Architecture: From Contrib Code to Gallery

The following diagrams illustrate how community-contributed code is processed into the global GX ecosystem.

#### Package Discovery and Registration
This diagram shows how the `build_package_gallery.py` script bridges the physical file structure to the serialized manifest used by the web gallery.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contrib Directory"]
        B["Package Info"]
        C["Expectation Gallery"]
    end

    subgraph "Code Entity Space"
        A --> D["contrib/ (File System)"]
        D --> E["gather_all_contrib_package_paths()"]
        E --> F["package_info.yml"]
        F --> G["GreatExpectationsContribPackageManifest"]
        G --> H["sync_package()"]
        H --> I["package_manifests--staging.json"]
        I --> C
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:**
- [assets/scripts/build_package_gallery.py:25-40]()
- [assets/scripts/build_package_gallery.py:43-76]()
- [contrib/cli/great_expectations_contrib/package.py:79-97]()

#### Metric Implementation Flow
This diagram maps how experimental expectations utilize the `ExecutionEngine` to resolve custom metrics defined in `contrib/`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        J["Custom Expectation"]
        K["Metric Calculation"]
        L["Data Backend"]
    end

    subgraph "Code Entity Space"
        J --> M["ColumnAggregateExpectation"]
        M --> N["metric_dependencies"]
        N --> O["ColumnAggregateMetricProvider"]
        O --> P["@column_aggregate_value"]
        P --> Q["PandasExecutionEngine"]
        P --> R["SparkDFExecutionEngine"]
        Q --> L
        R --> L
    end

    style J stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
    style L stroke-dasharray: 5 5
```
**Sources:**
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-26]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:55-57]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py:39-49]()

---

### Child Pages
- **[Contrib CLI and Package Management](#11.1)**: Deep dive into the `great_expectations_contrib` tool, automated diagnostic generation, and the publishing workflow.
- **[Notable Contrib Packages](#11.2)**: Detailed breakdown of the DataProfiler integration, statistical suites, and specialized geospatial/time-series packages.

---

# Page: Contrib CLI and Package Management

# Contrib CLI and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_package_gallery.py](assets/scripts/build_package_gallery.py)
- [contrib/cli/README.md](contrib/cli/README.md)
- [contrib/cli/great_expectations_contrib/cli.py](contrib/cli/great_expectations_contrib/cli.py)
- [contrib/cli/great_expectations_contrib/commands.py](contrib/cli/great_expectations_contrib/commands.py)
- [contrib/cli/great_expectations_contrib/package.py](contrib/cli/great_expectations_contrib/package.py)
- [contrib/cli/setup.py](contrib/cli/setup.py)
- [contrib/cli/tests/test_package.py](contrib/cli/tests/test_package.py)

</details>



The `great_expectations_contrib` toolset provides a command-line interface and supporting logic for managing community-contributed Expectation packages. It facilitates the initialization of new packages, automated diagnostics of Expectation maturity, and the synchronization of package metadata for the Expectation Gallery.

## Overview of the Contrib CLI

The CLI is defined in `contrib/cli/great_expectations_contrib/cli.py` and provides a suite of commands to manage the lifecycle of a contrib package. It uses `click` for command routing and `cookiecutter` for project scaffolding.

### Key CLI Commands
*   **`init`**: Initializes a new contributor package using a standard Cookiecutter template [contrib/cli/great_expectations_contrib/cli.py:37-38](). It hydrates the template from a remote repository [contrib/cli/great_expectations_contrib/cli.py:14-14]().
*   **`check`**: Runs a series of quality gates including `ruff format`, `pytest`, and `mypy` to ensure the package meets GX standards [contrib/cli/great_expectations_contrib/commands.py:61-84]().
*   **`sync`**: Updates the `.great_expectations_package.json` manifest by running diagnostics on all Expectations contained within the package [contrib/cli/great_expectations_contrib/cli.py:57-58]().
*   **`publish`**: Validates the package and, if successful, uploads it to PyPI using `twine` [contrib/cli/great_expectations_contrib/commands.py:43-58]().

### Data Flow: CLI to Command Execution

The following diagram illustrates how the CLI entrypoints map to internal command logic and external tool execution.

**CLI Command Mapping**
```mermaid
graph TD
    subgraph "CLI Layer (cli.py)"
        CLI["great_expectations_contrib"]
        INIT["init()"]
        CHECK["check()"]
        SYNC["sync()"]
        PUB["publish()"]
    end

    subgraph "Command Logic (commands.py)"
        ICMD["init_cmd()"]
        CCMD["check_cmd()"]
        SCMD["sync_package()"]
        PCMD["publish_cmd()"]
        RUN["run_command()"]
    end

    subgraph "External Tools"
        CC["cookiecutter"]
        RF["ruff format"]
        PT["pytest"]
        MY["mypy"]
        TW["twine"]
    end

    CLI --> INIT & CHECK & SYNC & PUB
    INIT --> ICMD --> CC
    CHECK --> CCMD --> RUN
    SYNC --> SCMD
    PUB --> PCMD --> RUN
    RUN --> RF & PT & MY & TW
```
Sources: [contrib/cli/great_expectations_contrib/cli.py:21-60](), [contrib/cli/great_expectations_contrib/commands.py:25-121]()

## Package Manifest and Diagnostics

The core of the contrib system is the `GreatExpectationsContribPackageManifest`. This class aggregates metadata about the package, including its owners, dependencies, and the maturity status of its Expectations.

### The Manifest Lifecycle
The manifest is typically stored as `.great_expectations_package.json` in the package root [contrib/cli/great_expectations_contrib/cli.py:15-18](). When `sync_package` is called, the manifest undergoes an update process:
1.  **Diagnostic Retrieval**: The tool uses `retrieve_package_expectations_diagnostics` to find all `Expectation` classes in the current environment [contrib/cli/great_expectations_contrib/package.py:110-112]().
2.  **Maturity Assessment**: It inspects `library_metadata.maturity` for each expectation to calculate the overall package status (Concept, Experimental, Beta, or Production) [contrib/cli/great_expectations_contrib/package.py:186-205]().
3.  **Dependency Resolution**: It parses `requirements.txt` to identify external dependencies and generate PyPI links [contrib/cli/great_expectations_contrib/package.py:207-227]().
4.  **Metadata Merging**: It reads `package_info.yml` for human-readable metadata like icons, descriptions, and domain experts [contrib/cli/great_expectations_contrib/package.py:121-185]().

**Entity Mapping: Manifest Data Structures**
```mermaid
classDiagram
    class GreatExpectationsContribPackageManifest {
        +package_name: str
        +expectations: Dict[str, ExpectationDiagnostics]
        +status: PackageCompletenessStatus
        +maturity: Maturity
        +update_package_state()
    }
    class ExpectationDiagnostics {
        +description: ExpectationDescription
        +library_metadata: ExpectationLibraryMetadata
        +tests: List[ExpectationTestData]
    }
    class PackageCompletenessStatus {
        +experimental: int
        +beta: int
        +production: int
        +total: int
    }
    
    GreatExpectationsContribPackageManifest *-- ExpectationDiagnostics
    GreatExpectationsContribPackageManifest *-- PackageCompletenessStatus
```
Sources: [contrib/cli/great_expectations_contrib/package.py:79-97](), [contrib/cli/great_expectations_contrib/package.py:26-32]()

## Gallery Generation

The Expectation Gallery is populated by aggregating manifests from all packages in the `contrib/` directory. This is handled by `assets/scripts/build_package_gallery.py`.

### Execution Steps
1.  **Discovery**: `gather_all_contrib_package_paths` walks the `contrib/` directory looking for `package_info.yml` files [assets/scripts/build_package_gallery.py:25-40]().
2.  **Environment Setup**: For each discovered package, the script changes directory and runs `pip install -r requirements.txt` to ensure diagnostics can be executed [assets/scripts/build_package_gallery.py:57-58]().
3.  **Synchronization**: It calls `sync_package` to generate the latest `.great_expectations_package.json` for that specific package [assets/scripts/build_package_gallery.py:62-62]().
4.  **Aggregation**: All individual manifests are serialized into a single `package_manifests--staging.json` file [assets/scripts/build_package_gallery.py:87-98]().

| Function | Responsibility |
| :--- | :--- |
| `gather_all_contrib_package_paths` | Scans `contrib/` for subdirectories containing `package_info.yml`. |
| `gather_all_package_manifests` | Iterates through paths, installs dependencies, and calls `sync_package`. |
| `write_results_to_disk` | Serializes the list of manifests to JSON for the web gallery. |

Sources: [assets/scripts/build_package_gallery.py:25-98]()

## Publishing a Contrib Package

The publishing workflow ensures that only high-quality, tested Expectations are released to the community.

1.  **Local Check**: The user runs `great_expectations_contrib check`. This executes `perform_check`, which validates formatting, types, and tests [contrib/cli/great_expectations_contrib/commands.py:35-40]().
2.  **Build**: `publish_to_pypi` runs `python setup.py sdist bdist_wheel` to create distribution archives [contrib/cli/great_expectations_contrib/commands.py:98-104]().
3.  **Upload**: The tool uses `twine upload` to push the archives to PyPI (defaulting to `testpypi` for safety in some configurations) [contrib/cli/great_expectations_contrib/commands.py:105-110]().
4.  **Manifest Sync**: After a successful upload, the local manifest is synced to reflect the latest state [contrib/cli/great_expectations_contrib/cli.py:43-46]().

Sources: [contrib/cli/great_expectations_contrib/commands.py:43-121](), [contrib/cli/great_expectations_contrib/cli.py:43-46]()

---

# Page: Notable Contrib Packages

# Notable Contrib Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/example_profiles/expect_profile_diff_less_than_threshold_profile.pkl](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/example_profiles/expect_profile_diff_less_than_threshold_profile.pkl)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_between_exclusive_threshold_range.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_between_exclusive_threshold_range.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_between_inclusive_threshold_range.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_between_inclusive_threshold_range.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_greater_than_or_equal_to_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_greater_than_or_equal_to_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_greater_than_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_greater_than_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_less_than_or_equal_to_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_less_than_or_equal_to_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_less_than_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_diff_less_than_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_between_exclusive_threshold_range.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_between_exclusive_threshold_range.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_between_inclusive_threshold_range.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_between_inclusive_threshold_range.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_greater_than_or_equal_to_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_greater_than_or_equal_to_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_greater_than_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_greater_than_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_less_than_or_equal_to_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_less_than_or_equal_to_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_less_than_threshold.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/expectations/expect_profile_numeric_columns_percent_diff_less_than_threshold.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_to_have_no_days_missing.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_to_have_no_days_missing.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_match_thai.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_match_thai.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_day_count_to_be_close_to_equivalent_week_day_mean.py](contrib/experimental/great_expectations_experimental/expectations/expect_day_count_to_be_close_to_equivalent_week_day_mean.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_day_sum_to_be_close_to_equivalent_week_day_mean.py](contrib/experimental/great_expectations_experimental/expectations/expect_day_sum_to_be_close_to_equivalent_week_day_mean.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_equal_to_single_column.py](contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_equal_to_single_column.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_values_not_to_be_all_null.py](contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_values_not_to_be_all_null.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_list_to_be_unique.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_list_to_be_unique.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_pair_values_to_be_both_filled_or_null.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_pair_values_to_be_both_filled_or_null.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_to_be_unique_with_condition.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_to_be_unique_with_condition.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_to_have_n_distinct_values_with_condition.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_to_have_n_distinct_values_with_condition.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_value_frequency_to_meet_threshold.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_value_frequency_to_meet_threshold.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_values_to_exist_in_second_table_column.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_column_values_to_exist_in_second_table_column.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_custom_query_to_return_num_rows.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_custom_query_to_return_num_rows.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_slowly_changing_table_to_have_no_gaps.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_slowly_changing_table_to_have_no_gaps.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_queried_table_row_count_to_be.py](contrib/experimental/great_expectations_experimental/expectations/expect_queried_table_row_count_to_be.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_query_count_with_filter_to_meet_threshold.py](contrib/experimental/great_expectations_experimental/expectations/expect_query_count_with_filter_to_meet_threshold.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_table_checksum_to_equal_other_table.py](contrib/experimental/great_expectations_experimental/expectations/expect_table_checksum_to_equal_other_table.py)
- [contrib/great_expectations_geospatial_expectations/great_expectations_geospatial_expectations/expectations/expect_column_pair_values_lat_lng_matches_geohash.py](contrib/great_expectations_geospatial_expectations/great_expectations_geospatial_expectations/expectations/expect_column_pair_values_lat_lng_matches_geohash.py)
- [contrib/time_series_expectations/time_series_expectations/expectations/expect_batch_row_count_to_match_prophet_date_model.py](contrib/time_series_expectations/time_series_expectations/expectations/expect_batch_row_count_to_match_prophet_date_model.py)
- [contrib/time_series_expectations/time_series_expectations/expectations/expect_column_max_to_match_prophet_date_model.py](contrib/time_series_expectations/time_series_expectations/expectations/expect_column_max_to_match_prophet_date_model.py)
- [contrib/time_series_expectations/time_series_expectations/expectations/expect_column_pair_values_to_match_prophet_date_model.py](contrib/time_series_expectations/time_series_expectations/expectations/expect_column_pair_values_to_match_prophet_date_model.py)

</details>



The `contrib/` directory serves as a repository for community-contributed extensions that enhance Great Expectations (GX) with specialized statistical, domain-specific, and integration-focused capabilities. These packages leverage the GX plugin architecture, including custom `Expectations`, `MetricProviders`, and `RuleBasedProfilers`.

## CapitalOne DataProfiler Integration

The `capitalone_dataprofiler_expectations` package integrates the [CapitalOne DataProfiler](https://github.com/capitalone/DataProfiler) library into GX. This integration allows users to generate Expectations based on profiles created by the DataProfiler and to validate data against these profiles.

### DataProfiler Rule-Based Profiler
The package implements a specialized `DataProfilerStructuredDataAssistant` that automates the creation of Expectation Suites by analyzing DataProfiler reports [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:34-37]().

#### Implementation Details
- **Domain Builder**: `DataProfilerColumnDomainBuilder` identifies columns present in both the DataProfiler report and the current Batch [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py:29-32]().
- **Parameter Builders**: Uses `build_metric_single_batch_parameter_builder` to fetch the `data_profiler.column_profile_report` metric, which extracts statistics like `min`, `max`, and `data_type` from the profile [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:104-111]().
- **Rules**: The assistant defines rules like `numeric_rule` and `float_rule` to map profile statistics to standard Expectations such as `expect_column_min_to_be_between` [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:88-133]().

### DataProfiler Data Flow
The following diagram illustrates how DataProfiler metrics are resolved through the GX execution engine to drive validations.

**DataProfiler Metric Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Data Profile Report"["Data Profile Report (.pkl)"]
        "Profile Comparison"["Profile Comparison (Diff)"]
    end

    subgraph "Code Entity Space"
        "DataProfilerColumnDomainBuilder"["DataProfilerColumnDomainBuilder"]
        "DataProfilerMetric"["data_profiler.column_profile_report"]
        "Expectation"["ExpectColumnValuesToBeEqualToOrGreaterThanProfileMin"]
        "Validator"["Validator.get_metric()"]
    end

    "Data Profile Report" -.-> "DataProfilerMetric"
    "DataProfilerColumnDomainBuilder" --> "Expectation"
    "Expectation" --> "Validator"
    "Validator" -- "Calls" --> "DataProfilerMetric"
    "DataProfilerMetric" -- "Loads" --> "Data Profile Report"
```
**Sources:** [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py:77-142](), [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:99-111]()

## Experimental Statistical Expectations

The `great_expectations_experimental` package contains high-order statistical expectations that extend beyond simple aggregate checks. These often rely on `scipy.stats` for computation.

### Distributional and Shape Metrics
- **Kurtosis**: `ExpectColumnKurtosisToBeBetween` uses `scipy.stats.kurtosis` for Pandas and `F.kurtosis` for Spark to validate the "tailedness" of a distribution [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-57]().
- **Skewness**: `ExpectColumnSkewToBeBetween` implements a manual calculation for SQLAlchemy engines to support dialects like MSSQL, using third moments and standard deviation [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py:49-101]().
- **Wasserstein Distance**: `ExpectColumnWassersteinDistanceToBeLessThan` measures the distance between two distributions (the current batch vs. a provided `partition` or `raw_values`) [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:134-140]().

### Statistical Expectation Structure
| Class | Metric Name | Engine Support |
| :--- | :--- | :--- |
| `ColumnKurtosis` | `column.custom.kurtosis` | Pandas, Spark [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:22-57]() |
| `ColumnSkew` | `column.custom.skew` | Pandas, Spark, SQLAlchemy [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py:34-101]() |
| `ColumnWassersteinDistance` | `column.custom.wasserstein` | Pandas [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:19-38]() |

**Sources:** [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-102](), [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py:31-160](), [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:16-134]()

## Time-Series and Query Expectations

Specialized expectations for time-series data and complex SQL-based validations are provided to handle temporal drift and cross-table consistency.

### Temporal Validations
- **Day Count Consistency**: `ExpectDayCountToBeCloseToEquivalentWeekDayMean` calculates the average row count for the same day of the week over the previous four weeks and validates the current day's count against this mean within a threshold [contrib/experimental/great_expectations_experimental/expectations/expect_day_count_to_be_close_to_equivalent_week_day_mean.py:42-85]().
- **Missing Days**: `ExpectColumnToHaveNoDaysMissing` ensures a date column contains a continuous sequence of dates without gaps.

### Query-Based Expectations
These expectations inherit from `QueryExpectation` and allow for direct SQL template execution.
- **Slowly Changing Dimensions (SCD) Type II**: `ExpectQueriedSlowlyChangingTableToHaveNoGaps` uses a `LEAD` window function to ensure the `close_date` of a record matches the `open_date` of the subsequent record for the same primary key [contrib/experimental/great_expectations_experimental/expectations/expect_queried_slowly_changing_table_to_have_no_gaps.py:32-38]().
- **Table Checksums**: `ExpectTableChecksumToEqualOtherTable` computes a hash of table contents (using `FARM_FINGERPRINT` in BigQuery or `length` concatenations in SQLite) to verify data parity between two tables [contrib/experimental/great_expectations_experimental/expectations/expect_table_checksum_to_equal_other_table.py:135-156]().

**Query Expectation Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "SCD_Gaps"["Check for Gaps in SCD Table"]
        "Table_Parity"["Compare Table A to Table B"]
    end

    subgraph "Code Entity Space"
        "QueryExpectation"["QueryExpectation Class"]
        "SCD_Expectation"["ExpectQueriedSlowlyChangingTableToHaveNoGaps"]
        "Checksum_Metric"["TableChecksum Metric"]
        "SqlAlchemyExecutionEngine"["SqlAlchemyExecutionEngine.execute_query()"]
    end

    "SCD_Gaps" --> "SCD_Expectation"
    "Table_Parity" --> "Checksum_Metric"
    "SCD_Expectation" -- "Inherits" --> "QueryExpectation"
    "QueryExpectation" -- "Uses" --> "SqlAlchemyExecutionEngine"
    "Checksum_Metric" -- "Executes SQL" --> "SqlAlchemyExecutionEngine"
```
**Sources:** [contrib/experimental/great_expectations_experimental/expectations/expect_queried_slowly_changing_table_to_have_no_gaps.py:18-60](), [contrib/experimental/great_expectations_experimental/expectations/expect_table_checksum_to_equal_other_table.py:52-106]()

## Multicolumn Map Expectations

These expectations validate relationships between multiple columns within the same row, inheriting from `MulticolumnMapExpectation`.

- **Sum Validation**: `ExpectMulticolumnSumValuesToBeEqualToSingleColumn` validates that the sum of $N-1$ columns (plus an optional `additional_value`) equals the $N$-th column [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_equal_to_single_column.py:72-88]().
- **Implementation**: The metric `MulticolumnValuesSumValuesEqualToSingleColumn` uses `functools.reduce(operator.add, ...)` for Spark and `dataframe.sum(axis=1)` for Pandas to perform the row-wise summation [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_equal_to_single_column.py:49-67]().

**Sources:** [contrib/experimental/great_expectations_experimental/expectations/expect_multicolumn_sum_values_to_be_equal_to_single_column.py:21-88]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [great_expectations/util.py](great_expectations/util.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts within the Great Expectations (GX) framework. It is intended to help onboarding engineers navigate the relationships between natural language concepts and their underlying code implementations.

## Core Concepts

### Data Context
The primary entry point for a GX project. It manages configurations, stores (for Expectations, Checkpoints, etc.), and provides the factory methods for creating other GX objects.
*   **Implementation**: `AbstractDataContext` [great_expectations/data_context/data_context/abstract_data_context.py:135-177]().
*   **Modes**:
    *   **Ephemeral**: In-memory context, non-persistent.
    *   **File**: Persisted to a local filesystem via a `great_expectations.yml` file [great_expectations/data_context/data_context/file_data_context.py:45-47]().
    *   **Cloud**: (Deprecated) Connected to the GX Cloud backend.

### Expectation
A verifiable assertion about data. Expectations are defined as Python classes that inherit from a base `Expectation` class and are grouped into Suites.
*   **Implementation**: `Expectation` [great_expectations/expectations/expectation.py:135-141]().
*   **Configuration**: Stored as `ExpectationConfiguration` objects [great_expectations/expectations/expectation_configuration.py:64-66]().

### Validation Definition
A pairing of a **Batch Definition** (what data to validate) and an **Expectation Suite** (what rules to apply).
*   **Implementation**: `ValidationDefinition` [great_expectations/core/validation_definition.py:32-32]().
*   **Usage**: Replaces older patterns where Suites were passed directly to Validators.

### Checkpoint
The primary means for validating data in a production environment. A Checkpoint bundles one or more `ValidationDefinitions` and triggers **Actions** (like Slack notifications or Data Docs updates) based on the results.
*   **Implementation**: `Checkpoint` [great_expectations/checkpoint/checkpoint.py:91-91]().

---

## Technical Jargon & Abbreviations

### Store & StoreBackend
The persistence abstraction layer. A `Store` manages a specific type of object (e.g., `ExpectationsStore`), while a `StoreBackend` handles the physical storage (Filesystem, S3, In-Memory).
*   **Implementation**: `Store` [great_expectations/data_context/store/store.py:60-60]() and `StoreBackend` [great_expectations/data_context/store/store_backend.py:28-28]().
*   **Key Logic**: `TupleStoreBackend` maps keys to hierarchical paths [great_expectations/data_context/store/tuple_store_backend.py:60-60]().

### Execution Engine
The component responsible for computing metrics against a specific data backend (Pandas, Spark, or SQLAlchemy).
*   **Implementation**: `ExecutionEngine` [great_expectations/execution_engine/execution_engine.py:127-129]().
*   **Specific Engines**: `SqlAlchemyExecutionEngine` [great_expectations/execution_engine/sqlalchemy_execution_engine.py:35-35](), `PandasExecutionEngine`, and `SparkDFExecutionEngine` [great_expectations/execution_engine/sparkdf_execution_engine.py:63-63]().

### Metric
A specific value computed from data (e.g., `column.mean`, `column.max`). Expectations use one or more metrics to determine success or failure.
*   **Implementation**: `MetricConfiguration` [great_expectations/validator/metric_configuration.py:76-76]().

---

## Natural Language to Code Mapping

### System Flow: Validation Orchestration
This diagram maps the conceptual "Run a Checkpoint" workflow to the specific classes and methods that handle the data flow.

Title: Validation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User triggers Validation"]
        Data["Raw Data Source"]
        Rules["Expectation Rules"]
    end

    subgraph "Code Entity Space"
        CP["Checkpoint.run()"]
        VD["ValidationDefinition.run()"]
        VAL["Validator.validate()"]
        EE["ExecutionEngine.resolve_metrics()"]
        AS["Action.run()"]
    end

    User --> CP
    CP --> VD
    VD --> VAL
    VAL --> EE
    Data -.-> EE
    Rules -.-> VAL
    VAL --> AS
    AS --> Results["ExpectationValidationResult"]
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:91-91](), [great_expectations/core/validation_definition.py:32-32](), [great_expectations/validator/validator.py:77-77](), [great_expectations/execution_engine/execution_engine.py:127-129]().

### Persistence Mapping
This diagram shows how system concepts map to the Store architecture.

Title: Configuration and Persistence Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Suite["Expectation Suite"]
        Check["Checkpoint Config"]
        Res["Validation Result"]
    end

    subgraph "Code Entity Space"
        ES["ExpectationsStore"]
        CS["CheckpointStore"]
        VRS["ValidationResultsStore"]
        TSB["TupleStoreBackend"]
        FS["Filesystem / S3 / Cloud"]
    end

    Suite --> ES
    Check --> CS
    Res --> VRS

    ES --> TSB
    CS --> TSB
    VRS --> TSB
    TSB --> FS
```
**Sources:** [great_expectations/data_context/store/expectations_store.py:101-103](), [great_expectations/data_context/store/checkpoint_store.py:99-99](), [great_expectations/data_context/store/validation_results_store.py:111-113](), [great_expectations/data_context/store/tuple_store_backend.py:60-60]().

---

## Domain Concepts Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Batch** | A specific slice of data (e.g., a specific partition or file) retrieved for validation. | `Batch` [great_expectations/core/batch.py:41-41]() |
| **Data Asset** | A logical collection of data (e.g., a SQL table, a folder of CSVs). | `DataAsset` [great_expectations/datasource/fluent/interfaces.py:81-83]() |
| **Data Docs** | Human-readable HTML documentation generated from Expectations and Validation Results. | `SiteBuilder` [great_expectations/render/renderer/site_builder.py:122-122]() |
| **Mostly** | A parameter in Map Expectations defining the minimum percentage of rows that must succeed. | `MostlyField` [great_expectations/expectations/model_field_types.py:75-75]() |
| **Renderer** | A class or function that converts GX objects into specific formats (HTML, Slack blocks, etc.). | `@renderer` decorator [great_expectations/render/renderer/renderer.py:28-28]() |
| **Suite Parameter** | A placeholder in an Expectation that is resolved at runtime (e.g., using a value from a previous step). | `is_suite_parameter` [great_expectations/expectations/expectation.py:49-49]() |

**Sources:** [great_expectations/core/batch.py:41-41](), [great_expectations/datasource/fluent/interfaces.py:81-83](), [great_expectations/render/renderer/site_builder.py:122-122](), [great_expectations/expectations/expectation.py:49-49]().
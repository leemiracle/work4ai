<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 1 Overview · fetched 2026-11-19 -->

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


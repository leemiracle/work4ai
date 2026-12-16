<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/code-standards-enforcer.md](.claude/agents/code-standards-enforcer.md)
- [.claude/coding_conventions.md](.claude/coding_conventions.md)
- [.claude/commands/diagnose_bk_failure.md](.claude/commands/diagnose_bk_failure.md)
- [.claude/commands/enforce_standards.md](.claude/commands/enforce_standards.md)
- [.claude/commands/migrate-nt-to-record.md](.claude/commands/migrate-nt-to-record.md)
- [.claude/dev_workflow.md](.claude/dev_workflow.md)
- [.claude/ui_workflow.md](.claude/ui_workflow.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CHANGES.md](CHANGES.md)
- [CLAUDE.md](CLAUDE.md)
- [MIGRATION.md](MIGRATION.md)
- [copy.bara.sky](copy.bara.sky)
- [docs/docs/deployment/oss/deployment-options/kubernetes/migrating-while-upgrading.md](docs/docs/deployment/oss/deployment-options/kubernetes/migrating-while-upgrading.md)
- [docs/docs/examples/full-pipelines/datastage/defining-assets.md](docs/docs/examples/full-pipelines/datastage/defining-assets.md)
- [docs/docs/integrations/libraries/adbc.md](docs/docs/integrations/libraries/adbc.md)
- [docs/docs/integrations/libraries/snowflake/reference.md](docs/docs/integrations/libraries/snowflake/reference.md)
- [docs/docs/migration/airflow-to-dagster/basic-migration.md](docs/docs/migration/airflow-to-dagster/basic-migration.md)
- [docs/docs/migration/airflow-to-dagster/index.md](docs/docs/migration/airflow-to-dagster/index.md)
- [docs/docs/migration/index.md](docs/docs/migration/index.md)
- [docs/docs/migration/migrating-to-dagster.md](docs/docs/migration/migrating-to-dagster.md)
- [docs/docs/migration/prefect-to-dagster.md](docs/docs/migration/prefect-to-dagster.md)
- [docs/docs/migration/python-to-dagster.md](docs/docs/migration/python-to-dagster.md)
- [docs/docs/migration/upgrading.md](docs/docs/migration/upgrading.md)
- [docs/sphinx/sections/api/dagster/pipes.rst](docs/sphinx/sections/api/dagster/pipes.rst)
- [docs/static/images/integrations/adbc.svg](docs/static/images/integrations/adbc.svg)
- [docs/vercel.ts](docs/vercel.ts)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/__init__.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/__init__.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/airflow_migration.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/airflow_migration.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/prefect_migration.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/prefect_migration.py)
- [examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/python_script.py](examples/docs_projects/project_mini/src/project_mini/defs/migrating_to_dagster/python_script.py)
- [helm/dagster/schema/schema/cli.py](helm/dagster/schema/schema/cli.py)
- [helm/dagster/schema/schema/utils/helm_template.py](helm/dagster/schema/schema/utils/helm_template.py)
- [python_modules/automation/automation/dagster_docs/docstring_rules/__init__.py](python_modules/automation/automation/dagster_docs/docstring_rules/__init__.py)
- [python_modules/automation/automation/dagster_docs/docstring_rules/python_ast_rule.py](python_modules/automation/automation/dagster_docs/docstring_rules/python_ast_rule.py)
- [python_modules/automation/automation/dagster_docs/public_packages.py](python_modules/automation/automation/dagster_docs/public_packages.py)
- [python_modules/automation/automation/docker/dagster_docker.py](python_modules/automation/automation/docker/dagster_docker.py)
- [python_modules/automation/automation/utils.py](python_modules/automation/automation/utils.py)
- [python_modules/automation/automation_tests/dagster_docs_tests/test_python_ast_rule.py](python_modules/automation/automation_tests/dagster_docs_tests/test_python_ast_rule.py)
- [python_modules/dagster-test/dagster_test_tests/test_package_registry.py](python_modules/dagster-test/dagster_test_tests/test_package_registry.py)
- [python_modules/dagster-webserver/dagster_webserver_tests/test_app.py](python_modules/dagster-webserver/dagster_webserver_tests/test_app.py)
- [python_modules/dagster/dagster/__init__.py](python_modules/dagster/dagster/__init__.py)
- [python_modules/dagster/dagster/_core/telemetry.py](python_modules/dagster/dagster/_core/telemetry.py)
- [python_modules/dagster/dagster/_loggers/__init__.py](python_modules/dagster/dagster/_loggers/__init__.py)
- [python_modules/dagster/dagster/components/__init__.py](python_modules/dagster/dagster/components/__init__.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py)
- [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py](python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py)
- [python_modules/dagster/dagster_tests/core_tests/test_telemetry_upload.py](python_modules/dagster/dagster_tests/core_tests/test_telemetry_upload.py)
- [python_modules/dagster/dagster_tests/logging_tests/test_logging.py](python_modules/dagster/dagster_tests/logging_tests/test_logging.py)
- [python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/test_telemetry.py](python_modules/libraries/dagster-dg-cli/dagster_dg_cli_tests/cli_tests/test_telemetry.py)
- [python_modules/libraries/dagster-k8s/pyproject.toml](python_modules/libraries/dagster-k8s/pyproject.toml)
- [python_modules/libraries/dagster-k8s/tox.ini](python_modules/libraries/dagster-k8s/tox.ini)
- [python_modules/libraries/dagster-k8s/uv.lock](python_modules/libraries/dagster-k8s/uv.lock)
- [python_modules/libraries/dagster-shared/dagster_shared/plus/config.py](python_modules/libraries/dagster-shared/dagster_shared/plus/config.py)
- [python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py](python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py)
- [python_modules/libraries/dagster-shared/dagster_shared/utils/config.py](python_modules/libraries/dagster-shared/dagster_shared/utils/config.py)
- [scripts/check_schemas.py](scripts/check_schemas.py)
- [scripts/create_dagster_package.py](scripts/create_dagster_package.py)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)

</details>



## Purpose and Scope

Dagster is a data orchestration platform for building, testing, and managing data pipelines. This document provides a high-level introduction to the Dagster codebase, its major architectural components, and how they work together to enable data orchestration. It covers the core abstractions users interact with (assets, jobs, ops, resources) and the underlying systems that execute, monitor, and automate data workflows.

For detailed information about specific subsystems, see:
- Core concepts and data model: [Core Concepts](#1.1)
- Repository organization and packages: [Repository Structure and Packages](#1.2)
- Asset-centric orchestration: [Asset System](#3)
- Automation and scheduling mechanisms: [Automation and Scheduling](#4)
- GraphQL API implementation: [GraphQL API](#6)
- Web interface architecture: [User Interface](#7)

---

## What is Dagster?

Dagster is an orchestration platform designed around **software-defined assets** (SDAs), where data assets are defined declaratively in Python code along with the computations that produce them. The platform manages the execution, monitoring, and automation of data pipelines across distributed environments.

**Key Characteristics:**
- **Asset-centric**: Assets (tables, files, ML models) are first-class concepts with explicit dependencies. [python_modules/dagster/dagster/__init__.py:118-126]()
- **Code-first**: Pipelines are defined in Python using decorators like `@asset`, `@job`, and `@op`. [python_modules/dagster/dagster/__init__.py:124-157]()
- **Type-aware**: Built-in metadata system for tracking data versions, lineage, and quality. [python_modules/dagster/dagster/__init__.py:145-149]()
- **Declarative automation**: Policies for when assets should be materialized based on conditions. [python_modules/dagster/dagster/__init__.py:129-134]()
- **Multi-tenant**: Supports multiple code locations and repositories in a single deployment. [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:12]()

Sources: [python_modules/dagster/dagster/__init__.py:40-160](), [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:9-30]()

---

## Core Abstractions

### Primary User-Facing Concepts

Dagster exposes several key abstractions that users interact with when defining pipelines:

| Abstraction | Python Decorator | Purpose | Core Class |
|------------|------------------|---------|------------|
| **Asset** | `@asset` | A data object that can be produced and consumed | `AssetsDefinition` |
| **Op** | `@op` | A unit of computation (function) | `OpDefinition` |
| **Job** | `@job` | An execution graph of ops or assets | `JobDefinition` |
| **Resource** | `@resource` | Reusable external service connection | `ResourceDefinition` |
| **Schedule** | `@schedule` | Time-based execution trigger | `ScheduleDefinition` |
| **Sensor** | `@sensor` | Event-driven execution trigger | `SensorDefinition` |

**Software-Defined Asset** is the central abstraction. An asset definition combines an asset key (unique identifier), a function that computes the asset, and metadata such as dependencies on upstream assets. [python_modules/dagster/dagster/__init__.py:118-126]()

Sources: [python_modules/dagster/dagster/__init__.py:40-230](), [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:62-90]()

---

## High-Level Architecture

### System Components and Data Flow

```mermaid
graph TB
    subgraph "User Code Space"
        AssetDecorator["@dg.asset"]
        JobDecorator["@dg.job"]
        OpDecorator["@dg.op"]
        DefsClass["Definitions"]
    end
    
    subgraph "Definition Layer"
        AssetsDefinition["AssetsDefinition"]
        JobDefinition["JobDefinition"]
        OpDefinition["OpDefinition"]
        AssetGraph["AssetGraph"]
    end
    
    subgraph "Workspace Layer"
        RemoteRepository["RemoteRepository"]
        CodeLocation["CodeLocation"]
        WorkspaceRequestContext["WorkspaceRequestContext"]
    end
    
    subgraph "Execution Layer"
        RunCoordinator["RunCoordinator"]
        Executor["Executor"]
        DagsterRun["DagsterRun"]
        ExecutionPlan["ExecutionPlan"]
    end
    
    subgraph "Background Services"
        AssetDaemon["AssetDaemon"]
        SensorDaemon["SensorDaemon"]
        ScheduleDaemon["SchedulerDaemon"]
    end
    
    subgraph "Storage Layer"
        DagsterInstance["DagsterInstance"]
        EventLogStorage["EventLogStorage"]
        RunStorage["RunStorage"]
    end
    
    subgraph "API Layer"
        GraphQLSchema["GraphQL Schema"]
    end
    
    subgraph "UI Layer"
        ReactApp["React UI"]
        ApolloClient["Apollo Client"]
    end
    
    AssetDecorator -->|creates| AssetsDefinition
    JobDecorator -->|creates| JobDefinition
    OpDecorator -->|creates| OpDefinition
    
    AssetsDefinition -->|loaded into| RemoteRepository
    JobDefinition -->|loaded into| RemoteRepository
    
    RemoteRepository -->|hosted in| CodeLocation
    CodeLocation -->|aggregated in| WorkspaceRequestContext
    
    WorkspaceRequestContext -->|launches| DagsterRun
    
    AssetDaemon -->|creates| DagsterRun
    SensorDaemon -->|evaluates| RemoteRepository
    ScheduleDaemon -->|evaluates| RemoteRepository
    
    DagsterRun -->|coordinated by| RunCoordinator
    DagsterRun -->|executed by| Executor
    DagsterRun -->|generates| ExecutionPlan
    
    Executor -->|writes events to| EventLogStorage
    DagsterRun -->|persisted in| RunStorage
    
    EventLogStorage -->|accessed via| DagsterInstance
    RunStorage -->|accessed via| DagsterInstance
    
    WorkspaceRequestContext -->|serves| GraphQLSchema
    
    GraphQLSchema -->|queried by| ApolloClient
    ApolloClient -->|powers| ReactApp
```

**Sources:** [python_modules/dagster/dagster/__init__.py:40-160](), [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:9-30]()

---

## Major System Components

### 1. Definitions Layer

The definitions layer is where users declare their data pipelines using Python decorators and classes.

**Key Classes:**
- `AssetsDefinition` - Represents one or more assets and the computation that produces them. [python_modules/dagster/dagster/__init__.py:124-126]()
- `OpDefinition` - Represents a computation unit (building block for jobs). [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:69]()
- `JobDefinition` - Represents an executable graph of ops or assets. [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:68]()
- `ResourceDefinition` - Represents external dependencies (databases, APIs). [python_modules/dagster/dagster/__init__.py:161]()

**Sources:** [python_modules/dagster/dagster/__init__.py:118-161](), [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:62-102]()

---

### 2. Execution Layer

When a run is launched, Dagster:
1. Creates a `DagsterRun` object with metadata and configuration.
2. Generates an `ExecutionPlan` from the job definition. [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:22]()
3. Submits the run to the `RunCoordinator` for queueing.
4. The `Executor` executes the plan's steps. [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:21]()
5. Events are streamed to `EventLogStorage`.

**Key Classes:**
- `DagsterRun` - Represents a single execution with status, config, and tags.
- `RunCoordinator` - Manages run queueing and concurrency limits.
- `Executor` - Executes steps (in-process, multiprocess, or custom). [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:21]()

**Sources:** [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_job.py:21-30](), [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py:11-30]()

---

### 3. Storage and Persistence

Dagster persists state to SQL databases (SQLite, PostgreSQL, MySQL) through storage abstractions. The `DagsterInstance` serves as the central coordination point. [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py:66-86]()

| Storage Interface | Purpose |
|------------------|---------|
| `EventLogStorage` | Immutable event stream (materializations, observations). |
| `RunStorage` | Run metadata (configurations, status, tags). [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py:20]() |
| `SqlRunStorage` | SQL-based implementation of run storage. [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py:20]() |

**Sources:** [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_telemetry.py:20-86](), [python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py:112-140]()

---

## Repository Organization

The Dagster codebase is organized as a monorepo:

```
dagster/
├── python_modules/
│   ├── dagster/                    # Core Python library
│   │   ├── dagster/
│   │   │   ├── __init__.py         # Public API surface
│   │   │   ├── _core/              # Core orchestration logic
│   │   │   └── components/         # Component framework [python_modules/dagster/dagster/components/__init__.py:1-20]
│   ├── dagster-graphql/            # GraphQL API server
│   ├── dagster-webserver/          # Web server hosting UI and API
│   ├── dagster-pipes/              # External process integration
│   └── libraries/                  # Integration libraries
│       ├── dagster-shared/         # Shared utilities and telemetry [python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py:1-15]
│       ├── dagster-dbt/            # dbt integration
│       └── ...
├── js_modules/                     # React UI application
├── docs/                           # Documentation and Sphinx setup
└── scripts/                        # Automation and dev scripts [scripts/generate_changelog.py:1-40]
```

**Key Packages:**
- **dagster**: Core library with decorators and execution engine. [python_modules/dagster/dagster/__init__.py:1-40]()
- **dagster-shared**: Shared telemetry and library registry infrastructure. [python_modules/dagster/dagster/__init__.py:41]()
- **dagster-components**: Framework for configuration-driven pipeline definitions. [python_modules/dagster/dagster/components/__init__.py:1-20]()

**Sources:** [python_modules/dagster/dagster/__init__.py:1-50](), [python_modules/dagster/dagster/components/__init__.py:1-20](), [python_modules/libraries/dagster-shared/dagster_shared/telemetry/__init__.py:1-20]()

---


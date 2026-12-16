<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 3 Data Sources and Connectors · fetched 2026-11-19 -->

# Data Sources and Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/connectors.md](.agents/feature-map/components/connectors.md)
- [backend/onyx/background/celery/tasks/capability_checks/tasks.py](backend/onyx/background/celery/tasks/capability_checks/tasks.py)
- [backend/onyx/connectors/capability_checks/creation.py](backend/onyx/connectors/capability_checks/creation.py)
- [backend/onyx/connectors/capability_checks/draft_runs.py](backend/onyx/connectors/capability_checks/draft_runs.py)
- [backend/onyx/connectors/capability_checks/findings.py](backend/onyx/connectors/capability_checks/findings.py)
- [backend/onyx/connectors/capability_checks/models.py](backend/onyx/connectors/capability_checks/models.py)
- [backend/onyx/connectors/capability_checks/runner.py](backend/onyx/connectors/capability_checks/runner.py)
- [backend/onyx/connectors/confluence/capability_checks.py](backend/onyx/connectors/confluence/capability_checks.py)
- [backend/onyx/connectors/exceptions.py](backend/onyx/connectors/exceptions.py)
- [backend/onyx/server/documents/capability_check_runs.py](backend/onyx/server/documents/capability_check_runs.py)
- [backend/onyx/server/documents/credential_capabilities.py](backend/onyx/server/documents/credential_capabilities.py)
- [backend/tests/daily/connectors/confluence/test_confluence_capability_checks_live.py](backend/tests/daily/connectors/confluence/test_confluence_capability_checks_live.py)
- [backend/tests/external_dependency_unit/connectors/capability_checks/test_cc_pair_dry_run_checks.py](backend/tests/external_dependency_unit/connectors/capability_checks/test_cc_pair_dry_run_checks.py)
- [backend/tests/external_dependency_unit/connectors/capability_checks/test_draft_check_runs.py](backend/tests/external_dependency_unit/connectors/capability_checks/test_draft_check_runs.py)
- [backend/tests/external_dependency_unit/connectors/capability_checks/test_named_checks_at_creation.py](backend/tests/external_dependency_unit/connectors/capability_checks/test_named_checks_at_creation.py)
- [backend/tests/external_dependency_unit/connectors/capability_checks/test_proposed_pairing_validation.py](backend/tests/external_dependency_unit/connectors/capability_checks/test_proposed_pairing_validation.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_check_findings.py](backend/tests/unit/onyx/connectors/capability_checks/test_check_findings.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_check_row_text.py](backend/tests/unit/onyx/connectors/capability_checks/test_check_row_text.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_check_waves.py](backend/tests/unit/onyx/connectors/capability_checks/test_check_waves.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_discovery_checks.py](backend/tests/unit/onyx/connectors/capability_checks/test_discovery_checks.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_draft_check_actions.py](backend/tests/unit/onyx/connectors/capability_checks/test_draft_check_actions.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_findings_review_fixes.py](backend/tests/unit/onyx/connectors/capability_checks/test_findings_review_fixes.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_findings_setting.py](backend/tests/unit/onyx/connectors/capability_checks/test_findings_setting.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_stored_run_progress.py](backend/tests/unit/onyx/connectors/capability_checks/test_stored_run_progress.py)
- [backend/tests/unit/onyx/connectors/confluence/test_confluence_capability_checks.py](backend/tests/unit/onyx/connectors/confluence/test_confluence_capability_checks.py)
- [backend/tests/unit/onyx/connectors/confluence/test_confluence_check_row_text.py](backend/tests/unit/onyx/connectors/confluence/test_confluence_check_row_text.py)
- [backend/tests/unit/onyx/connectors/confluence/test_confluence_perm_sync_checks.py](backend/tests/unit/onyx/connectors/confluence/test_confluence_perm_sync_checks.py)
- [backend/tests/unit/onyx/connectors/github/test_github_check_row_text.py](backend/tests/unit/onyx/connectors/github/test_github_check_row_text.py)
- [backend/tests/unit/onyx/connectors/linear/test_linear_check_row_text.py](backend/tests/unit/onyx/connectors/linear/test_linear_check_row_text.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Onyx's connector system, enabling integration with over 60 external data sources such as Slack, GitHub, Google Drive, Confluence, Jira, and many others [.agents/feature-map/components/connectors.md:1-3](). Connectors define the boundary between Onyx and external platforms, yielding documents, hierarchy nodes, and failures while delegating chunking, embedding, and indexing to downstream pipelines [.agents/feature-map/components/connectors.md:3-6]().

As a parent page, this document outlines core abstractions and architectural patterns. For detailed technical information, refer to the child pages:
- [Connector Framework Overview](#3.1) — Connector abstraction, factory pattern, configuration schemas, checkpointing, and `ConnectorRunner` [.agents/feature-map/components/connectors.md:37-39]().
- [Connector Types and Lifecycle](#3.2) — `ValidSources` enumeration, CCPair lifecycle, indexing statuses, federated vs. indexed connectors.
- [Credential Management](#3.3) — Credential storage, templates, OAuth/API key/certificate authentication methods, and capability checks.
- [Supported Data Sources](#3.4) — Catalog of supported sources with `SOURCE_METADATA_MAP` entries [.agents/feature-map/components/connectors.md:40-42]().
- [Connector Administration UI](#3.5) — Admin UI for creating/managing connectors, dynamic form generation, credential linking, and CCPair status pages.

Sources: [.agents/feature-map/components/connectors.md:1-43]()

---

## System Overview

Onyx's connector system orchestrates ingestion and synchronization via three primary entities:
1. **Connectors**: Define a data source type and specific configuration parameters (e.g., workspace IDs, repositories) [web/src/lib/types.ts:5]().
2. **Credentials**: Store authentication and authorization data required for access, such as OAuth tokens, API keys, or service-account keys [.agents/feature-map/components/connectors.md:16-17]().
3. **Connector-Credential Pairs (CCPairs)**: Bind a connector instance with a credential, forming the atomic unit monitored and indexed by background workers [.agents/feature-map/components/connectors.md:19-20]().

Documents retrieved by connectors undergo parsing, chunking, and embedding generation before being indexed into Vespa.

Sources: [.agents/feature-map/components/connectors.md:16-20](), [web/src/lib/types.ts:5-6]()

---

## Connector Architecture

The connector architecture relies on a registry and factory pattern to instantiate appropriate Python classes based on the requested source type [backend/onyx/connectors/factory.py:94-148]().

Diagram: Connector System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["Admin Adds Connector"]
        DataSource["External Data Source"]
        IndexPipeline["Indexing Pipeline"]
    end

    subgraph "Code Entity Space"
        ValidSources["ValidSources enum<br/>(web/src/lib/types.ts)"]
        SOURCE_METADATA_MAP["SOURCE_METADATA_MAP<br/>(web/src/lib/sources.ts)"]
        CONNECTOR_CLASS_MAP["CONNECTOR_CLASS_MAP<br/>(backend/onyx/connectors/registry.py)"]
        instantiate_connector["instantiate_connector()<br/>(backend/onyx/connectors/factory.py)"]
        ConnectorRunner["ConnectorRunner.run()<br/>(backend/onyx/connectors/connector_runner.py)"]
        BaseConnector["BaseConnector<br/>(backend/onyx/connectors/interfaces.py)"]
    end

    UserAction --> ValidSources
    ValidSources --> SOURCE_METADATA_MAP
    ValidSources --> CONNECTOR_CLASS_MAP
    CONNECTOR_CLASS_MAP --> instantiate_connector
    instantiate_connector --> BaseConnector
    BaseConnector --> ConnectorRunner
    DataSource --> ConnectorRunner
    ConnectorRunner --> IndexPipeline
```

Sources: [.agents/feature-map/components/connectors.md:54-70](), [backend/onyx/connectors/factory.py:94-148]()

---

## Connector Registry and Factory Pattern

The backend maps external source identifiers to concrete connector implementations using `CONNECTOR_CLASS_MAP` [.agents/feature-map/components/connectors.md:57](). The factory function `instantiate_connector` builds execution arguments, binds credentials (either via a database provider or decrypted JSON), and configures image/file callbacks [.agents/feature-map/components/connectors.md:59-63]().

For detailed mechanics on the factory pattern, input type checks, and edit planning, see [Connector Framework Overview](#3.1).

Sources: [.agents/feature-map/components/connectors.md:57-78]()

---

## Input Types and Connector Modes

Connectors utilize different input abstractions defined in `backend/onyx/connectors/interfaces.py`:
- **Load Connectors (`LoadConnector`)**: Perform bulk one-time or scheduled full retrievals.
- **Poll Connectors (`PollConnector`)**: Regularly poll the external API for updates.
- **Checkpointed Connectors (`CheckpointedConnector`)**: Return execution checkpoints to support resumable indexing after interruptions [.agents/feature-map/components/connectors.md:81-83]().
- **Slim Connectors (`SlimConnector`)**: Optimized for metadata or permission listing without downloading full document bodies [.agents/feature-map/components/connectors.md:88-91]().

Sources: [.agents/feature-map/components/connectors.md:81-96]()

---

## Data Model and Relationships

Key backend models and frontend types define the persistence and runtime state of connectors:
- `Connector`: Stores configuration JSON and source type [.agents/feature-map/components/connectors.md:38]().
- `Credential`: Manages encrypted authentication secrets [.agents/feature-map/components/connectors.md:48]().
- `ConnectorCredentialPair`: Links a connector and credential, tracking sync schedules and health statuses.

Sources: [.agents/feature-map/components/connectors.md:48-49]()

---

## Frontend Configuration System

The admin UI renders dynamic configuration forms using the `ConnectionConfiguration` schema and `SOURCE_METADATA_MAP` [.agents/feature-map/components/connectors.md:16-19](). These schemas define required fields, tabs, dropdowns, and validation rules for each supported source.

For UI layout and component interactions, see [Connector Administration UI](#3.5).

Sources: [.agents/feature-map/components/connectors.md:16-19]()

---

## Access Control and Capability Checks

Before creating a CCPair or updating credentials, Onyx executes capability checks to verify that the credentials and configuration provide sufficient permissions (e.g., `CredentialCapability.INDEXING`, `CredentialCapability.DOC_PERMISSION_SYNC`) [backend/onyx/connectors/capability_checks/models.py:21]().

Diagram: Capability Check Execution and Task Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UIForm["Admin Form Submission"]
        AsyncWorker["Background Celery Worker"]
    end

    subgraph "Code Entity Space"
        start_capability_check_run["start_capability_check_run()<br/>(backend/onyx/server/documents/capability_check_runs.py)"]
        run_capability_checks_task["run_capability_checks_task<br/>(backend/onyx/background/celery/tasks/capability_checks/tasks.py)"]
        runner["run_capability_checks()<br/>(backend/onyx/connectors/capability_checks/runner.py)"]
        models["CredentialCapabilityReport<br/>(backend/onyx/connectors/capability_checks/models.py)"]
        db_upsert["upsert_completed_capability_report()<br/>(backend/onyx/db/credential_capability.py)"]
    end

    UIForm --> start_capability_check_run
    start_capability_check_run --> run_capability_checks_task
    run_capability_checks_task --> runner
    runner --> models
    models --> db_upsert
```

For detailed auth mechanisms and capability verification across sources, refer to [Credential Management](#3.3).

Sources: [backend/onyx/connectors/capability_checks/models.py:21](), [backend/onyx/background/celery/tasks/capability_checks/tasks.py:187-195](), [backend/onyx/server/documents/capability_check_runs.py:144-154]()

---


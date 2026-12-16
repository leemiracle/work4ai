<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 15 Integrations Hub and Catalog · fetched 2026-11-19 -->

# Integrations Hub and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/modules/integrations/ingestion.py](cognee/modules/integrations/ingestion.py)
- [cognee/tasks/ingestion/connectors/__init__.py](cognee/tasks/ingestion/connectors/__init__.py)
- [cognee/tasks/ingestion/connectors/asana.md](cognee/tasks/ingestion/connectors/asana.md)
- [cognee/tasks/ingestion/connectors/asana.py](cognee/tasks/ingestion/connectors/asana.py)
- [cognee/tests/integration/tasks/connectors/test_asana_forget.py](cognee/tests/integration/tasks/connectors/test_asana_forget.py)
- [cognee/tests/integration/tasks/connectors/test_asana_ingestion.py](cognee/tests/integration/tasks/connectors/test_asana_ingestion.py)
- [cognee/tests/unit/modules/integrations/test_ingestion_contract.py](cognee/tests/unit/modules/integrations/test_ingestion_contract.py)
- [cognee/tests/unit/tasks/connectors/fake_asana.py](cognee/tests/unit/tasks/connectors/fake_asana.py)
- [cognee/tests/unit/tasks/connectors/test_asana_client.py](cognee/tests/unit/tasks/connectors/test_asana_client.py)
- [cognee/tests/unit/tasks/connectors/test_asana_source.py](cognee/tests/unit/tasks/connectors/test_asana_source.py)
- [examples/integrations/README.md](examples/integrations/README.md)

</details>



The Integrations Hub and Catalog serves as the central repository for extending Cognee's capabilities. It organizes pre-built connectors, IDE plugins, and framework integrations alongside a gallery of specialized use cases. This structure allows developers to quickly discover how to connect Cognee to their existing AI stack and implement advanced memory patterns.

The catalog is physically located in the `catalog/` directory and is divided into two primary sections:
1. **Integrations**: Bridges to external platforms like IDEs (Claude Code, Codex) and agent frameworks (LangGraph).
2. **Use Cases**: Template implementations for specific cognitive tasks like temporal reasoning or custom ontologies.

As a parent page, this section provides a high-level overview. For detailed child pages, see [Integration Entries](#15.1), [Use-Case Gallery](#15.2), and [External Service Connectors](#15.3).

Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:1-38](), [cognee/modules/integrations/base.py:1-24]()

## Integration Architecture

Cognee integrations follow a standardized schema to ensure consistency across the ecosystem. Whether it is a local IDE plugin or a cloud-based external service connector (`OAuthIntegration`), each entry defines its requirements, installation steps, and configuration parameters via generic endpoints and database models.

### Bridging Natural Language to Code Entities

The following diagrams illustrate how the Integrations Hub connects high-level user concepts to specific codebase entities within the `cognee` ecosystem.

**Integration Hub Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConcept["\"I want to connect Google Calendar or Slack\""]
        UserConcept2["\"I want to build a LangGraph agent\""]
        UserConcept3["\"I want to use Cognee in Cursor\""]
        UserConcept4["\"I want to sync Asana tasks\""]
    end

    subgraph "Code Entity Space"
        CatalogEntry["catalog/entries/integrations/"]
        IntegrationsRouter["cognee/api/v1/integrations/routers/get_integrations_router.py"]
        OAuthIntegration["cognee/modules/integrations/base.py:OAuthIntegration"]
        GoogleCalendarAdapter["cognee/modules/integrations/google_calendar/adapter.py:GoogleCalendarIntegration"]
        AsanaConnector["cognee/tasks/ingestion/connectors/asana.py:asana_source"]
        CredentialsModule["cognee/modules/integrations/credentials.py"]
    end

    UserConcept -->|"Initiates OAuth"| IntegrationsRouter
    UserConcept2 -->|"Uses SDK"| OAuthIntegration
    UserConcept3 -->|"Consults Catalog"| CatalogEntry
    UserConcept4 -->|"Uses SDK"| AsanaConnector
    IntegrationsRouter -->|"Dispatches"| GoogleCalendarAdapter
    GoogleCalendarAdapter -->|"Persists tokens via"| CredentialsModule
```
Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:1-38](), [cognee/modules/integrations/base.py:76-92](), [cognee/modules/integrations/google_calendar/adapter.py:15-28](), [cognee/tasks/ingestion/connectors/asana.py:1-91]()

## Integration Entries

The integrations catalog provides the necessary metadata to connect Cognee to external environments and development tools. Key integrations currently supported include:

*   **Claude Code Plugin**: Allows Anthropic's CLI tool to interact with Cognee memory.
*   **Codex & IDE Connectors**: Support for Cursor and VS Code via the Model Context Protocol (MCP).
*   **LangGraph**: Patterns for using Cognee as a persistent memory layer within LangChain's LangGraph agents.
*   **OpenClaw Plugin**: Integration for the OpenClaw agent ecosystem.

For detailed configuration schemas, YAML definitions, and validation rules, see [Integration Entries](#15.1).

Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:30-40]()

## Use-Case Gallery

The Use-Case Gallery provides functional examples and blueprints for common AI memory challenges. These entries go beyond simple API calls to demonstrate how to combine Cognee tasks into specialized workflows.

| Use Case | Core Logic Location | Description |
| :--- | :--- | :--- |
| **Agent Memory** | `cognee/modules/agents/` | Implementing persistent session-based memory for agents. |
| **Custom Ontology** | `cognee/modules/ontology/` | Grounding knowledge extraction in specific domain schemas. |
| **Document QA** | `cognee/tasks/ingestion/` | Standard RAG and GraphRAG workflows for document analysis. |
| **Temporal Reasoning** | `cognee/modules/search/types/` | Querying events and knowledge based on time intervals. |

For implementation snippets, quickstart guides, and difficulty ratings, see [Use-Case Gallery](#15.2).

Sources: [cognee/modules/integrations/google_calendar/sync.py:1-16]()

## External Service Connectors

Cognee provides robust mechanisms for integrating with external services, featuring OAuth flows, encrypted credential management, and scheduled syncs for providers such as Google Drive, Google Calendar (`GoogleCalendarIntegration`), Gmail, GitHub, Asana, Linear, Notion, Apollo, OneNote, and Obsidian. These connectors are built on the `dlt` ingestion subsystem, ensuring incremental re-sync, forget-on-source-deletion, and document-mode ingestion [examples/integrations/README.md:8-19]().

### OAuth and Synchronization Flow

The OAuth flow is managed by `get_integrations_router` [cognee/api/v1/integrations/routers/get_integrations_router.py:1-48]() and the concrete adapters (e.g., `GoogleCalendarIntegration` [cognee/modules/integrations/google_calendar/adapter.py:15-28]()), ensuring secure authentication with state verification and install-nonce cookie binding. The `cognee.remember` function is used to ingest data from these sources [cognee/tasks/ingestion/connectors/asana.py:12-22]().

**External Service Synchronization Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SyncConcept["\"Sync my Google Calendar or Gmail inbox into memory\""]
        SyncConcept2["\"Sync my Asana tasks\""]
    end

    subgraph "Code Entity Space"
        Router["cognee/api/v1/integrations/routers/get_integrations_router.py"]
        CalendarAdapter["cognee/modules/integrations/google_calendar/adapter.py:GoogleCalendarIntegration"]
        CalendarSync["cognee/modules/integrations/google_calendar/sync.py:sync_google_calendar"]
        AsanaSource["cognee/tasks/ingestion/connectors/asana.py:asana_source"]
        IngestionModule["cognee/modules/integrations/ingestion.py"]
        Creds["cognee/modules/integrations/credentials.py"]
        CogneeRemember["cognee.remember()"]
    end

    SyncConcept -->|"Triggers sync_now()"| CalendarAdapter
    CalendarAdapter -->|"Delegates to"| CalendarSync
    CalendarSync -->|"Executes run_sync()"| IngestionModule
    IngestionModule -->|"Validates credentials via"| Creds
    Router -->|"Dispatches provider"| CalendarAdapter

    SyncConcept2 -->|"Calls"| CogneeRemember
    CogneeRemember -->|"Uses dlt source"| AsanaSource
    AsanaSource -->|"Fetches data from"| "Asana API"
    AsanaSource -->|"Generates documents with"| "cognee_node_set"
    AsanaSource -->|"Handles incremental updates and deletions"| "dlt_utils"
```
Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:1-48](), [cognee/modules/integrations/credentials.py:1-25](), [cognee/modules/integrations/google_calendar/adapter.py:15-33](), [cognee/modules/integrations/google_calendar/sync.py:13-16](), [cognee/tasks/ingestion/connectors/asana.py:1-91](), [cognee/tasks/ingestion/connectors/__init__.py:1-17](), [cognee/modules/integrations/ingestion.py:67-117]()

For more details on OAuth flows, Google Drive/Gmail/GitHub sync, Slack channels/events, and credential storage, see [External Service Connectors](#15.3).

Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:1-76](), [cognee/modules/integrations/credentials.py:1-25](), [cognee/modules/integrations/google_calendar/adapter.py:1-55]()

## Adding New Catalog Entries

The catalog is designed to be extensible via YAML metadata definitions and registration mechanisms. Adding a new entry involves creating a configuration definition in `catalog/entries/`, implementing any required connectors subclassing `OAuthIntegration` [cognee/modules/integrations/base.py:76-85](), and registering the integration via `use_integration` [cognee/modules/integrations/google_calendar/__init__.py:4-6]().

Sources: [cognee/api/v1/integrations/routers/get_integrations_router.py:24-38](), [cognee/modules/integrations/base.py:76-85](), [cognee/modules/integrations/google_calendar/__init__.py:4-6]()

---


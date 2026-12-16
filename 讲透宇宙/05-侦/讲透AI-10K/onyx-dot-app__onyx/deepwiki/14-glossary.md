<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee/onyx/background/celery/apps/primary.py](backend/ee/onyx/background/celery/apps/primary.py)
- [backend/ee/onyx/background/celery/tasks/beat_schedule.py](backend/ee/onyx/background/celery/tasks/beat_schedule.py)
- [backend/onyx/background/celery/apps/app_base.py](backend/onyx/background/celery/apps/app_base.py)
- [backend/onyx/background/celery/apps/beat.py](backend/onyx/background/celery/apps/beat.py)
- [backend/onyx/background/celery/apps/heavy.py](backend/onyx/background/celery/apps/heavy.py)
- [backend/onyx/background/celery/apps/light.py](backend/onyx/background/celery/apps/light.py)
- [backend/onyx/background/celery/apps/primary.py](backend/onyx/background/celery/apps/primary.py)
- [backend/onyx/background/celery/tasks/beat_schedule.py](backend/onyx/background/celery/tasks/beat_schedule.py)
- [backend/onyx/background/celery/tasks/monitoring/tasks.py](backend/onyx/background/celery/tasks/monitoring/tasks.py)
- [backend/onyx/configs/constants.py](backend/onyx/configs/constants.py)
- [backend/onyx/db/cc_pair_runs.py](backend/onyx/db/cc_pair_runs.py)
- [backend/onyx/db/connector_credential_pair.py](backend/onyx/db/connector_credential_pair.py)
- [backend/onyx/db/enums.py](backend/onyx/db/enums.py)
- [backend/onyx/db/index_attempt.py](backend/onyx/db/index_attempt.py)
- [backend/onyx/db/models.py](backend/onyx/db/models.py)
- [backend/onyx/document_index/factory.py](backend/onyx/document_index/factory.py)
- [backend/onyx/server/documents/cc_pair.py](backend/onyx/server/documents/cc_pair.py)
- [backend/onyx/server/documents/cc_pair_runs_feed.py](backend/onyx/server/documents/cc_pair_runs_feed.py)
- [backend/onyx/server/documents/cc_pair_throughput.py](backend/onyx/server/documents/cc_pair_throughput.py)
- [backend/onyx/server/documents/connector.py](backend/onyx/server/documents/connector.py)
- [backend/onyx/server/documents/index_monitoring.py](backend/onyx/server/documents/index_monitoring.py)
- [backend/onyx/server/documents/models.py](backend/onyx/server/documents/models.py)
- [backend/onyx/utils/telemetry.py](backend/onyx/utils/telemetry.py)
- [backend/scripts/dev_run_background_jobs.py](backend/scripts/dev_run_background_jobs.py)
- [backend/supervisord.conf](backend/supervisord.conf)
- [backend/tests/external_dependency_unit/indexing/test_cc_pair_run_history.py](backend/tests/external_dependency_unit/indexing/test_cc_pair_run_history.py)
- [backend/tests/external_dependency_unit/indexing/test_cc_pair_runs_route.py](backend/tests/external_dependency_unit/indexing/test_cc_pair_runs_route.py)
- [backend/tests/external_dependency_unit/indexing/test_cc_pair_throughput_bins_route.py](backend/tests/external_dependency_unit/indexing/test_cc_pair_throughput_bins_route.py)
- [backend/tests/external_dependency_unit/indexing/test_index_monitoring_overview_route.py](backend/tests/external_dependency_unit/indexing/test_index_monitoring_overview_route.py)
- [backend/tests/external_dependency_unit/indexing_helpers.py](backend/tests/external_dependency_unit/indexing_helpers.py)
- [backend/tests/unit/onyx/server/documents/test_cc_pair_throughput_slices.py](backend/tests/unit/onyx/server/documents/test_cc_pair_throughput_slices.py)
- [backend/tests/unit/onyx/utils/test_telemetry.py](backend/tests/unit/onyx/utils/test_telemetry.py)
- [web/src/components/icons/icons.tsx](web/src/components/icons/icons.tsx)
- [web/src/lib/connectors/connectors.tsx](web/src/lib/connectors/connectors.tsx)
- [web/src/lib/types.ts](web/src/lib/types.ts)

</details>



## Purpose and Scope
This page defines the key domain-specific terms, jargon, abbreviations, and system components used across the Onyx codebase. It clarifies how high-level concepts map to implementation entities, providing references to key classes, enums, and modules in the backend, frontend, background processing, and UI layers. The glossary is critical for developers integrating, debugging, or extending Onyx with a consistent understanding of its architecture and terminology.

Sources: [backend/onyx/db/models.py:1-50](), [backend/onyx/configs/constants.py:1-40]()

---

## Core Domain Entities

### CCPair (Connector-Credential Pair)
A **CCPair** uniquely identifies a connection between a data source (`Connector`) and authentication credentials (`Credential`). It configures *how* Onyx accesses and indexes external data for a specific external account or resource. CCPairs are the primary unit for indexing, pruning, and permission syncing operations.

- **Implementation**: SQLAlchemy model `ConnectorCredentialPair` tracks CCPair state and metadata, including status, timestamps, sync info, and error handling [backend/onyx/db/models.py:541-594]().
- **Status Enum**: `ConnectorCredentialPairStatus` represents lifecycle states such as active, invalid, or deleting [backend/onyx/db/enums.py:78]().
- **Default CCPair**: The system includes a default CCPair with ID defined by `DEFAULT_CC_PAIR_ID` constant [backend/onyx/configs/constants.py:74]().

Sources: [backend/onyx/db/models.py:541-594](), [backend/onyx/db/enums.py:78](), [backend/onyx/configs/constants.py:74]()

### Persona (Assistant)
A **Persona** configures an AI assistant including its system prompt, tools it can invoke, and the knowledge sources it references. Personas drive the behavior and capabilities of AI interactions. In the UI, Personas are called **Assistants**.

- **Implementation**: The `Persona` SQLAlchemy model encapsulates configuration data such as prompts, persona name, associated document sets, and flags [backend/onyx/db/models.py:1010-1110]().
- **Default Persona**: The default persona uses ID `DEFAULT_PERSONA_ID` = 0 [backend/onyx/configs/constants.py:72]().
- **Persona Access Control**: Personas can have granulated sharing and permission settings [backend/onyx/db/enums.py:104]().

Sources: [backend/onyx/db/models.py:1010-1110](), [backend/onyx/configs/constants.py:72](), [backend/onyx/db/enums.py:104]()

### Document Set
A **Document Set** groups multiple documents across connectors for targeted search and access control. Personas can be scoped to specific Document Sets to limit their knowledge base.

- **Implementation**: Modelled as `DocumentSet` in the database, holding metadata and relations to documents and users [backend/onyx/db/models.py:740-762]().
- Document Sets are key in fine-tuning knowledge boundaries and tenant isolation.

Sources: [backend/onyx/db/models.py:740-762]()

### User Role and Permissions
Onyx implements a fine-grained Role-Based Access Control (RBAC) system governing UI capabilities and API privileges.

- **Backend Enums**: Permissions are enumerated in `Permission` [backend/onyx/db/enums.py:66-87]() and user roles managed via `UserRole` enum [backend/onyx/auth/schemas.py:8]().
- **Frontend Types**: Permissions and account types (e.g., admin, bot, anonymous) are mirrored as TypeScript enums [web/src/lib/types.ts:58-87]().
- **Action Scopes**: Permissions cover connectors, document sets, agents, and more (e.g., `MANAGE_AGENTS`, `READ_CONNECTORS`).

Sources: [backend/onyx/db/enums.py:66-87](), [web/src/lib/types.ts:58-87]()

---

## Advanced Architecture & Subsystems

### Craft
**Craft** is Onyx's feature for AI application building with sandboxed AI sessions and skill bundles.

- **Implementation**: Managed via build sessions with statuses such as `BuildSessionStatus` enum [backend/onyx/db/enums.py:75]().

Sources: [backend/onyx/db/enums.py:75]()

### Knowledge Graph (KG)
The **KG** subsystem extracts entity types, attribute clusters, and relationship data from indexed documents for enhanced search and semantic insights.

- **Implementation**: KG attributes and extraction stages defined via `KGEntityTypeAttributes` and `KGStage` models [backend/onyx/db/models.py:130]().
- **Config Store**: KG configuration is saved in key-value store with key `KV_KG_CONFIG_KEY` [backend/onyx/configs/constants.py:124]().

Sources: [backend/onyx/db/models.py:130](), [backend/onyx/configs/constants.py:124]()

### Model Context Protocol (MCP)
**MCP** standardizes interactions between LLMs and external resources, including tool discovery, authentication, and server communication.

- **Implementation Enums**: MCP server statuses (`MCPServerStatus`) and transport mechanisms (`MCPTransport`) described in enums [backend/onyx/db/enums.py:198-214]().
- MCP supports multiple authentication modes, including OAuth and API tokens.

Sources: [backend/onyx/db/enums.py:198-214]()

### Opal
**Opal** is the React component library and design system powering Onyx's web UI. It includes core UI elements, icons, and styling primitives.

- **Usage**: Opal's logos and icons are imported in frontend source files, e.g., `@opal/icons` and `@opal/logos` [web/src/components/icons/icons.tsx:1-40]().
- Provides consistent theming and reusable UI components that integrate with Next.js.

Sources: [web/src/components/icons/icons.tsx:1-40]()

### ods
**ods** is an internal CLI and dev environment tool facilitating container orchestration, testing setups, and developer workflow automation.

Sources: [backend/onyx/background/celery/tasks/beat_schedule.py:1-25]()

---

## Chat & Orchestration Jargon

### LLM Loop
The `run_llm_loop` function orchestrates the conversation by alternating between LLM text generation and tool execution steps, handling partial outputs streaming and multi-turn dialog management.

### Deep Research Mode
An advanced orchestration workflow with multiple phases: initial user question clarification, research plan generation, agent-driven web/document search, and comprehensive final report generation.

### Packet
Packets are atomic units of streaming data sent incrementally to the frontend, including tokens, actions, and search citations.

Sources: [backend/onyx/db/models.py:1183-1288](), [backend/onyx/configs/constants.py:52-54]()

### Code Entity Mapping: Chat Request to LLM

```mermaid
graph TD
    API_Space["handle_stream_message_objects"] --> B["ChatStateContainer"]
    A_req["SendMessageRequest"] --> API_Space
    B --> C["run_llm_loop"]
    C -->|"LLM Step"| D["run_llm_step"]
    C -->|"Tool Execution"| F["run_tool_calls"]
    F -->|"Search Tool"| G["SearchTool"]
    G -->|"Results"| C
    C -->|"Deep Research"| H["run_deep_research_llm_loop"]
    D --> J["LLMStream"]
    J --> J_config["LLMConfig"]
    B -->|"Load History"| K["ChatSession"]
    C -->|"Save Turn"| L["ChatMessage"]
```
*This flow illustrates the progression from client message through internal orchestration layers to LLM invocation, tool usage, and persistence.*

Sources: [backend/onyx/db/models.py:1183-1288](), [backend/onyx/configs/app_configs.py:52-54]()

---

## Background Infrastructure & Coordination

### Celery Workers
Onyx employs a segregated Celery worker architecture with multiple queues for task specialization:

- `celery_worker_primary`: General-purpose tasks; queue named `celery` [backend/supervisord.conf:30-40]().
- `celery_worker_light`: Light tasks like metadata sync, deletions [backend/supervisord.conf:44-54]().
- `celery_worker_heavy`: Heavy/long tasks such as pruning, permissions sync [backend/supervisord.conf:55-64]().
- `celery_worker_docprocessing`: For document text extraction, chunking [backend/supervisord.conf:66-76]().
- `celery_worker_docfetching`: Network-heavy connector fetch tasks [backend/supervisord.conf:102-112]().

Sources: [backend/supervisord.conf:30-112]()

### Redis Fence
A **fence** is a distributed Redis lock pattern used extensively to ensure single-instance execution of background tasks such as indexing or pruning per CCPair.

- Lock timeouts and behavior are controlled by constants like `CELERY_GENERIC_BEAT_LOCK_TIMEOUT` [backend/onyx/configs/constants.py:162]().

Sources: [backend/onyx/configs/constants.py:162]()

---

## Connector & Indexing Concepts

### Indexing Pipeline
The pipeline transforms raw external items to searchable text chunks and embeddings indexed for retrieval:

1. **Fetch**: External API document retrieval by the Connector.
2. **Parse**: Extraction of textual content (from formats like PDFs, emails).
3. **Chunk**: Text segmentation optimized for retrieval.
4. **Embed**: Creation of vector embeddings via model server.
5. **Upsert**: Storage in Vespa or OpenSearch indexes.

- Pipeline stages tracked by enum `IndexAttemptStage` and frontend `INDEX_ATTEMPT_STAGES` [web/src/lib/types.ts:211-250]().
- Connectors declare configuration via `ConnectionConfiguration` [web/src/lib/connectors/connectors.tsx:54-132]().

Sources: [web/src/lib/types.ts:211-250](), [web/src/lib/connectors/connectors.tsx:54-132]()

### Pruning
Pruning removes stale or deleted documents from the search indexes based on source deletions.

- The pruning lock timeout is controlled for task synchronization [backend/onyx/configs/constants.py:150-167]().

Sources: [backend/onyx/configs/constants.py:150-167]()

### Code Entity Mapping: Document Ingestion Pipeline

```mermaid
graph LR
    Connector_Space["Connector"] --> B["DocumentBatch"]
    Connector_Space -->|"Connection Config"| A_cfg["ConnectionConfiguration"]
    B --> C["indexing_pipeline"]
    C -->|"Chunking"| D["ChunkingEngine"]
    D -->|"Embedding"| E["EmbeddingModelServer"]
    E --> F["VespaIndex"]
    E -->|"Alternative"| H["OpenSearchIndex"]
```
*This diagram connects the data ingestion conceptual flow with backend code entities and storage engines.*

Sources: [web/src/lib/types.ts:211-250](), [backend/onyx/configs/constants.py:150-167](), [web/src/lib/connectors/connectors.tsx:54-132]()

---

## Technical Abbreviations

| Abbreviation | Full Term               | Definition                                                                                         | Code Pointer                                             |
|--------------|------------------------|--------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| **MT**       | Multi-Tenancy          | Architecture supporting multiple tenant isolated Postgres schemas per deployment.                | `MULTI_TENANT` [backend/onyx/db/models.py:170]() |
| **PAT**      | Personal Access Token  | User or service-generated token for API authentication and access delegation.                     | `PatType` enum [backend/onyx/db/enums.py:113]()       |
| **OIDC**     | OpenID Connect         | Identity federation protocol on top of OAuth 2.0 for secure user authentication.                 | `SSOProviderType` enum [backend/onyx/db/enums.py:128]()       |
| **SWR**      | Stale-While-Revalidate | React frontend data fetching strategy used in state management hooks.                            | `useSWR` (Frontend integration)                           |
| **MCP**      | Model Context Protocol | Protocol standardizing tool/resource exposure for LLMs, including authentication and streaming. | `MCPServerStatus` and `MCPTransport` enums [backend/onyx/db/enums.py:110-111]() |

Sources: [backend/onyx/db/models.py:170](), [backend/onyx/db/enums.py:110-128]()

---

## Database Models Reference

| Model Name                 | Purpose                                               | File Path                         |
|----------------------------|-------------------------------------------------------|----------------------------------|
| `User`                     | User identity, roles, account types, and preferences. | [backend/onyx/db/models.py:355]()|
| `ChatSession`              | Root entity for chat conversations.                   | [backend/onyx/db/models.py:1183]()|
| `ChatMessage`              | Individual messages or turns within sessions.         | [backend/onyx/db/models.py:1288]()|
| `Document`                 | Metadata record for indexed documents.                 | [backend/onyx/db/models.py:612]() |
| `Connector`                | External data source configurations.                   | [backend/onyx/db/models.py:476]() |
| `Credential`               | Authentication secrets linked to a connector.          | [backend/onyx/db/models.py:433]() |
| `AccessToken`              | User session and API token records.                     | [backend/onyx/db/models.py:10]()  |
| `Persona`                  | Assistant configuration including prompts and tools.   | [backend/onyx/db/models.py:1010]()|

Sources: [backend/onyx/db/models.py:10-1515]()
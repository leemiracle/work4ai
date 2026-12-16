<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/docs.instructions.md](.github/instructions/docs.instructions.md)
- [docs/README.md](docs/README.md)
- [docs/docs/assets/css/custom.css](docs/docs/assets/css/custom.css)
- [docs/docs/assets/images/favicon.png](docs/docs/assets/images/favicon.png)
- [docs/docs/assets/logo.png](docs/docs/assets/logo.png)
- [docs/docs/deployment/assets/cluster-mode.png](docs/docs/deployment/assets/cluster-mode.png)
- [docs/docs/deployment/assets/csv.png](docs/docs/deployment/assets/csv.png)
- [docs/docs/deployment/assets/streams.png](docs/docs/deployment/assets/streams.png)
- [docs/docs/deployment/assets/taxii.png](docs/docs/deployment/assets/taxii.png)
- [docs/docs/deployment/authentication.md](docs/docs/deployment/authentication.md)
- [docs/docs/deployment/breaking-changes.md](docs/docs/deployment/breaking-changes.md)
- [docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md](docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md)
- [docs/docs/deployment/connectors.md](docs/docs/deployment/connectors.md)
- [docs/docs/deployment/installation.md](docs/docs/deployment/installation.md)
- [docs/docs/deployment/integrations.md](docs/docs/deployment/integrations.md)
- [docs/docs/deployment/mcp-server.md](docs/docs/deployment/mcp-server.md)
- [docs/docs/deployment/overview.md](docs/docs/deployment/overview.md)
- [docs/docs/deployment/resources.md](docs/docs/deployment/resources.md)
- [docs/docs/deployment/upgrade.md](docs/docs/deployment/upgrade.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/main.html](docs/overrides/main.html)
- [opencti-platform/opencti-front/lang/back/de.json](opencti-platform/opencti-front/lang/back/de.json)
- [opencti-platform/opencti-front/lang/back/en.json](opencti-platform/opencti-front/lang/back/en.json)
- [opencti-platform/opencti-front/lang/back/es.json](opencti-platform/opencti-front/lang/back/es.json)
- [opencti-platform/opencti-front/lang/back/fr.json](opencti-platform/opencti-front/lang/back/fr.json)
- [opencti-platform/opencti-front/lang/back/it.json](opencti-platform/opencti-front/lang/back/it.json)
- [opencti-platform/opencti-front/lang/back/ja.json](opencti-platform/opencti-front/lang/back/ja.json)
- [opencti-platform/opencti-front/lang/back/ko.json](opencti-platform/opencti-front/lang/back/ko.json)
- [opencti-platform/opencti-front/lang/back/ru.json](opencti-platform/opencti-front/lang/back/ru.json)
- [opencti-platform/opencti-front/lang/back/zh.json](opencti-platform/opencti-front/lang/back/zh.json)
- [opencti-platform/opencti-front/lang/front/de.json](opencti-platform/opencti-front/lang/front/de.json)
- [opencti-platform/opencti-front/lang/front/en.json](opencti-platform/opencti-front/lang/front/en.json)
- [opencti-platform/opencti-front/lang/front/es.json](opencti-platform/opencti-front/lang/front/es.json)
- [opencti-platform/opencti-front/lang/front/fr.json](opencti-platform/opencti-front/lang/front/fr.json)
- [opencti-platform/opencti-front/lang/front/it.json](opencti-platform/opencti-front/lang/front/it.json)
- [opencti-platform/opencti-front/lang/front/ja.json](opencti-platform/opencti-front/lang/front/ja.json)
- [opencti-platform/opencti-front/lang/front/ko.json](opencti-platform/opencti-front/lang/front/ko.json)
- [opencti-platform/opencti-front/lang/front/ru.json](opencti-platform/opencti-front/lang/front/ru.json)
- [opencti-platform/opencti-front/lang/front/zh.json](opencti-platform/opencti-front/lang/front/zh.json)
- [opencti-platform/opencti-front/src/schema/relay.schema.graphql](opencti-platform/opencti-front/src/schema/relay.schema.graphql)
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql](opencti-platform/opencti-graphql/config/schema/opencti.graphql)
- [opencti-platform/opencti-graphql/src/generated/graphql.ts](opencti-platform/opencti-graphql/src/generated/graphql.ts)

</details>



This page provides definitions for codebase-specific terms, abbreviations, jargon, and domain concepts used throughout the OpenCTI platform. It is intended as a detailed technical reference for onboarding engineers to understand how domain concepts map to concrete code implementations and data flows within the system. Each entry contains pointers to relevant files, classes, or functions to facilitate further exploration of the codebase.

---

## Core Domain Terms

### SDO (STIX Domain Object)
A **STIX Domain Object** represents a contextual entity in the cyber threat intelligence (CTI) graph, such as Threat Actors, Intrusion Sets, Malware, or Reports. SDOs model real-world threat concepts and group related data. In OpenCTI, SDOs are implemented as classes extending the `StixDomainObject` base, managing CRUD, validation, enrichment, and relationships.

- **Implementation & Logic:**
  - Core SDO behaviors, including data model representation and business logic for attributes specific to domain objects.
- **Schema:**
  - The GraphQL schema defines the `StixDomainObject` type and implements access control capabilities via the `@auth` directive [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3]().
- **TypeScript Types:**
  - SDO types can be found in generated TypeScript definitions, facilitating type-safe API usage [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]().

**Code Pointers:**
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3]()
- [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]()

---

### SCO (STIX Cyber Observable)
A **STIX Cyber Observable** captures technical artifacts or observable facts about a network or host environment, such as IP addresses, domain names, file hashes, or email messages. Unlike SDOs which represent threat entities, SCOs represent concrete technical observations.

- **Implementation & Logic:**
  - Core logic managing SCOs resides in domain modules, including specialized validation and persistence logic.
- **Schema:**
  - Defined across GraphQL schemas supporting polymorphic SCO types.
- **Mappings:**
  - The Python SDK (`pycti`) includes mapping utilities to correlate observable types to their STIX equivalents.

**Code Pointers:**
- Relay Schema: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:31-43]()
- Generated Types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-98]()

Sources: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:31-43](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-98]()

---

### Internal ID vs. STIX ID
OpenCTI utilizes two identifier systems to balance internal performance needs with STIX interoperability:

1. **Internal ID:**  
   A random UUIDv4 generated internally for database indexing, fast lookups, and internal referencing.

2. **STIX ID:**  
   A deterministic UUIDv5 computed from object type and intrinsic attributes, following STIX 2.1 standards (e.g., `indicator--<UUID>`), enabling consistent interchange between OpenCTI instances and other CTI systems.

Identification logic is carefully encapsulated, enabling seamless translation between these IDs in API, database, and the GraphQL layer via specialized scalars.

**Code Pointers:**
- GraphQL scalar `StixId`: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:32-32]()
- GraphQL scalar `StixRef`: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:33-33]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:32-33]()

---

## System Components & Services

### Manager Services
Manager services are backend workers running within the OpenCTI backend or as separate nodes handling asynchronous tasks, data synchronization, and maintenance operations.

- **History Manager:**  
  Tracks entity changes for auditability and history UI tabs. It subscribes to Redis Streams events for change logs.

- **Task Manager:**  
  Controls and schedules bulk operations like merges, enrichment, and rules application.

- **Sync Manager:**  
  Handles synchronization between multiple OpenCTI instances by streaming events in real-time with SSE.

- **Publisher Manager:**  
  Manages notification deliveries (email, webhook, UI notifications) based on platform triggers.

- **Decay Manager:**  
  Applies automatic decay to indicator scores based on configured rules.

**Code Pointers:**
- Generated Manager Configuration Types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25]()

Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25]()

---

### Connector
Connectors are external Python processes that ingest, enrich, or export data by interacting with OpenCTI via RabbitMQ queues and the GraphQL API. There are distinct connector types:

- **Import Connectors:** ingest external data sources (e.g., TAXII, CSV).
- **Enrichment Connectors:** augment existing data with additional context.
- **Stream Connectors:** export data to external systems in real time.

Connectors use the Python SDK and are integrated into the worker system for asynchronous processing.

**Code Pointers:**
- GraphQL Connector Definition: [opencti-platform/opencti-graphql/src/generated/graphql.ts:87-87]()

Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:87-87]()

---

## Code Patterns & Jargon

### EditInput / EditOperation
OpenCTI adopts a generic GraphQL input pattern to perform edits on entities rather than defining distinct mutations for every attribute. 

- `EditInput` describes the target field, operation, and values.
- `EditOperation` enum supports `add`, `replace`, and `remove`.

This pattern enables flexibility in mutations, allowing batch updates on nested or complex fields.

**Code Pointers:**
- GraphQL input and enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:200-210]()
- Relay Schema edit input: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:211-222]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:200-210](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:211-222]()

---

### FilterGroup
`FilterGroup` is a recursive GraphQL input type that enables construction of complex nested logical queries using `AND` / `OR` semantics. This mechanism underpins the platform's advanced filtering features in API queries and UI search.

- Supports logical grouping of filters for granular queries.
- Manages combination of multiple conditions with different operators (e.g., `contains`, `search`).
- Backend utilities transform these filter groups into middleware queries targeting Elasticsearch or OpenSearch.

**Code Pointers:**
- GraphQL input: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:159-163]()
- Filter operators: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()
- Relay Schema filter definition: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-163](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

---

## Technical Abbreviations

| Abbreviation | Full Term                          | Context in Code                                                                                      |
|--------------|----------------------------------|----------------------------------------------------------------------------------------------------|
| **RBAC**     | Role-Based Access Control         | Managed using GraphQL `Capabilities` enums and roles defined in user and access domains [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95](). |
| **SSE**      | Server-Sent Events                | Used for real-time streaming of data updates to the frontend UI and Sync manager.                   |
| **TTL**      | Time To Live                     | Used for cache expiration, Redis session timeouts, and indicator score decay.                       |
| **EE**       | Enterprise Edition                | Special features gated by license checks and enabled only for Enterprise subscriptions.             |
| **TAXII**    | Trusted Automated Exchange of Intelligence Information | Protocol implemented in backend API for standardized threat data sharing.                           |
| **NLQ**      | Natural Language Query            | AI-powered query interface converting text into filter groups for search.                           |
| **PIR**      | Priority Intelligence Requirement | Intelligence collection priorities managed via a dedicated module and related APIs [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44](). |

**Code Pointers:**
- `Capabilities` enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()
- PIR types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44]()

---

## Data Flow Diagrams

### Query Resolution Data Flow: From Natural Language UI to Code Entity

Shows how a user-generated filter in the React UI propagates through the system layers to produce filtered data from the search engine.

```mermaid
graph TD
    User["UserInterfaceReactUI"] -->|SelectsFilterGroup| Relay["RelayGraphQLClient"]
    Relay -->|GraphQLQuery| Apollo["ApolloServerOpenCTIGraphQL"]
    Apollo -->|CallsResolverLogic| Resolver["stixCoreObjectResolver"]
    Resolver -->|InvokesDomain| Domain["stixCoreObjectDomain"]
    Domain -->|ProxiesToMiddleware| Middleware["middlewareLoader"]
    Middleware -->|ExecutesQuery| SearchEngine["ElasticsearchOpenSearch"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        Relay
        Apollo
        Resolver
        Domain
        Middleware
        SearchEngine
    end
```
Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-163](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

---

### Connector Ingestion Lifecycle: From External Connector to Core Storage

Illustrates how an external Python connector pushes a STIX bundle into OpenCTI, which is processed by the worker, ingested into the database, and triggers manager updates and synchronization.

```mermaid
graph LR
    Connector["ExternalPythonConnector"] -->|PushesSTIXBundle| RabbitMQ["RabbitMQPushQueue"]
    RabbitMQ -->|ConsumedByWorker| Worker["openctiWorkerPython"]
    Worker -->|CallsGraphQLMutation| API["openctiGraphqlHttpApi"]
    API -->|ProcessesImport| ImportLogic["stixCoreObjectDomain"]
    ImportLogic -->|PublishesEvent| Redis["RedisStreamsEventBus"]
    Redis -->|NotifiesManagers| Managers["taskManagerHistoryManager"]

    subgraph "External Space"
        Connector
    end

    subgraph "Processing Space"
        Worker
        API
        ImportLogic
        Redis
        Managers
    end
```
Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25](), [opencti-platform/opencti-graphql/config/schema/opencti.graphql:87-87]()

---

## Additional Terminology

### Capabilities
Authorization capabilities enumerate fine-grained permissions for different API and UI functionalities (e.g., `KNOWLEDGE_KNUPDATE`, `CONNECTORAPI`). These enumerated capabilities are used with the GraphQL `@auth` directive to enforce role-based access on schema fields and mutations.

**Source:**  
- `Capabilities` enum in schema: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()

---

### Filters and Filter Operators
Filters define criteria for querying objects using operators like `eq` (equals), `contains`, `search`, `starts_with`, etc. Supported operators facilitate expressive querying capabilities exposed in APIs and UI search.

**Source:**  
- FilterOperator enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()

---

### GraphQL Directives in OpenCTI Schema
- `@auth`: Authorization directive to restrict access based on capabilities.
- `@constraint`: Input validation (e.g., minLength, pattern).
- `@ff`: Feature flags to enable/disable APIs or fields dynamically.
- `@public`: Marks publicly accessible fields.

**Source:**  
- Schema directives: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-25]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-25]()
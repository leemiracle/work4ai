# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/docs.json](docs-site/docs.json)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/run-quivr/deploy.mdx](docs-site/run-quivr/deploy.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [docs/inventory.toml](docs/inventory.toml)
- [docs/start/contributor.md](docs/start/contributor.md)
- [docs/start/functional.md](docs/start/functional.md)

</details>



## Purpose and Scope

Quivr 2 is an open-source Go engine designed for continuous content streams, providing robust capabilities for document ingestion, hybrid search, change feeds, and automated alerting [README.md:5-11]. Applications interact with Quivr over a versioned HTTP API (`/v0`), while the engine handles background processing, version control, vector indexing, and webhook delivery asynchronously [README.md:16,37-47]. 

The engine architecture relies on three primary binary commands compiled from `cmd/quivr/` (`api`, `worker`, `migrate`) and operates across four core backing services: PostgreSQL, Weaviate, Temporal, and S3-compatible object storage [README.md:92, docs-site/run-quivr/deploy.mdx:8-22].

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_API["Public HTTP API"]
        NL_Worker["Background Processing Worker"]
        NL_Migrate["Database Schema Migration"]
    end
    subgraph "Code Entity Space"
        NL_API -->|Executes| BinAPI["cmd/quivr api"]
        NL_Worker -->|Executes| BinWorker["cmd/quivr worker"]
        NL_Migrate -->|Executes| BinMigrate["cmd/quivr migrate"]
    end
```
*Sources: [README.md:92](), [docs-site/run-quivr/deploy.mdx:8-18]()*

---

## Architecture and Backing Services

Quivr separates synchronous API requests from asynchronous background orchestration. The `quivr api` process serves the public HTTP contract (`/v0`), validating requests and committing initial states. The `quivr worker` process manages long-running pipelines via Temporal workflows, coordinating with pluggable HTTP services for normalization, embedding generation, retrieval ranking, and alert evaluation [README.md:39-47, docs-site/run-quivr/deploy.mdx:14-23].

```mermaid
flowchart LR
    App["Client Application"] -->|"/v0/*"| API["internal/transport/httpapi"]
    API --> Store[("PostgreSQL\nState & Journals")]
    API --> BlobStore[("S3 Storage\nBlobs & Artifacts")]
    Store --> Temporal["Temporal\ninternal/orchestration/temporal"]
    Temporal --> Worker["quivr worker"]
    Worker <--> Plugins["plugins/\nHTTP Plugin Services"]
    Worker --> Index[("Weaviate\nSearch Index")]
```
*Sources: [README.md:39-47](), [docs-site/run-quivr/deploy.mdx:14-24]*

---

## Child Pages

For detailed technical references, refer to the child pages:

- [Getting Started](#1.1) — Quickstart guide, local harness setup (`make dev`, `scripts/local.py`), single-machine Compose deployments, configuration via `QUIVR_CONFIG`, and initial ingestion/search cycles.
- [Core Concepts](#1.2) — Domain model definitions including Organizations, Corpora, Records, Versions, Blobs, Generations, Vector Spaces, Projections, Change Feeds, Pipeline Plans, Retrieval Profiles, and Alerts.
- [Repository Layout and Build](#1.3) — Complete directory map, Go module structures across `internal/`, `plugins/`, and `sdks/`, `cmd/` binaries, Makefile targets, and code generation protocols (`oapi-codegen`).

Sources: [README.md:1-118](), [docs-site/run-quivr/deploy.mdx:1-107]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verify-single-machine.yml](.github/workflows/verify-single-machine.yml)
- [Makefile](Makefile)
- [cmd/quivr-autoscaler/Dockerfile](cmd/quivr-autoscaler/Dockerfile)
- [conformance/README.md](conformance/README.md)
- [contracts/http/v0/checks/go.mod](contracts/http/v0/checks/go.mod)
- [deploy/compose/compose.macos.yaml](deploy/compose/compose.macos.yaml)
- [deploy/images/plugin.Dockerfile](deploy/images/plugin.Dockerfile)
- [deploy/images/quivr.Dockerfile](deploy/images/quivr.Dockerfile)
- [deploy/railway/postgres.Dockerfile](deploy/railway/postgres.Dockerfile)
- [deploy/railway/seaweed.Dockerfile](deploy/railway/seaweed.Dockerfile)
- [deploy/railway/tei.Dockerfile](deploy/railway/tei.Dockerfile)
- [deploy/railway/web.Dockerfile](deploy/railway/web.Dockerfile)
- [deploy/seaweed/source-lock.json](deploy/seaweed/source-lock.json)
- [deploy/single-machine/.env.example](deploy/single-machine/.env.example)
- [deploy/single-machine/compose.yaml](deploy/single-machine/compose.yaml)
- [docs-site/guides/ai-agents.mdx](docs-site/guides/ai-agents.mdx)
- [docs-site/plugins/first-plugin.mdx](docs-site/plugins/first-plugin.mdx)
- [docs-site/quickstart.mdx](docs-site/quickstart.mdx)
- [docs-site/run-quivr/single-machine.mdx](docs-site/run-quivr/single-machine.mdx)
- [docs/quivr-v2-local-harness.md](docs/quivr-v2-local-harness.md)
- [docs/quivr-v2-remaining-limits.md](docs/quivr-v2-remaining-limits.md)
- [scripts/check.py](scripts/check.py)
- [scripts/ci_summary.py](scripts/ci_summary.py)
- [scripts/gotest.py](scripts/gotest.py)
- [scripts/inventory.py](scripts/inventory.py)
- [scripts/local.py](scripts/local.py)
- [scripts/plugin_sdk_go.sh](scripts/plugin_sdk_go.sh)
- [scripts/test_ci_output.py](scripts/test_ci_output.py)
- [scripts/test_local.py](scripts/test_local.py)
- [scripts/verify_report.py](scripts/verify_report.py)
- [tests/acceptance/delivery_retry_test.go](tests/acceptance/delivery_retry_test.go)
- [tests/acceptance/delivery_test.go](tests/acceptance/delivery_test.go)
- [third_party/README.md](third_party/README.md)

</details>



## Purpose and Scope
This page provides a technical overview of setting up, running, and interacting with Quivr 2 locally using its development harness (`scripts/local.py`) and single-machine Docker Compose setup (`deploy/compose/compose.yaml`). It details how the local stack manages service isolation, port allocation, configuration basics via environment variables, and executing your first content ingestion and search calls against the HTTP API [scripts/local.py:1-115](), [docs/quivr-v2-local-harness.md:1-41]().

Sources: [scripts/local.py:1-115](), [docs/quivr-v2-local-harness.md:1-41]()

---

## Local Development Harness and Stack Initialization
Quivr provides an automated local harness orchestrated by Python and Make targets to spin up required backing services (PostgreSQL, Weaviate, Temporal, and SeaweedFS/S3) along with the core engine binaries (`quivr api`, `quivr worker`) [scripts/local.py:79-115](), [Makefile:4-25]().

The `scripts/local.py` script defines the `Stack` class, which manages isolated scratch directories, port allocation, and state files under `.scratch/<name>/state.json` [scripts/local.py:79-110](). 

### Diagram: Local Stack Initialization Flow
The following diagram bridges natural language user intents for local development to the underlying code entities in `scripts/local.py` and `Makefile`.

```mermaid
graph TD
    sub1["Natural Language: User runs make dev to spin up the isolated local engine stack"] --> A["MakefileTarget: make dev"]
    A --> B["ScriptInvocation: scripts/local.py dev"]
    B --> C["StackInitialization: local.Stack.__init__"]
    C --> D["PortAllocation: ports.allocate"]
    C --> E["DockerComposeLaunch: Stack.compose"]
    E --> F["BackingServicesReady: PostgreSQL, Weaviate, Temporal, SeaweedFS"]
    F --> G["EngineBootstrap: quivr api and quivr worker"]

    sub1 -.-> sub2["Code Entity Space"]
    sub2 -.-> A
    sub2 -.-> B
    sub2 -.-> C
    sub2 -.-> D
    sub2 -.-> E
    sub2 -.-> G
```

Sources: [scripts/local.py:79-110](), [Makefile:4-25]()

### Harness Commands
The `Makefile` exposes standardized targets for local operations [Makefile:4-41]():
- `make dev`: Builds artifacts, starts backing services, runs schema migrations, and launches the API and worker processes [docs/quivr-v2-local-harness.md:32-34]().
- `make verify`: Executes code checks followed by isolated acceptance scenarios [Makefile:19-25](), [docs/quivr-v2-local-harness.md:35-36]().
- `make down`: Stops processes and containers while preserving data volumes [Makefile:4](), [docs/quivr-v2-local-harness.md:37]()`.
- `make reset`: Stops project containers and purges data volumes and stack-bound state [Makefile:4](), [docs/quivr-v2-local-harness.md:38]().

Sources: [Makefile:4-41](), [docs/quivr-v2-local-harness.md:32-41]()

---

## Single-Machine Compose Setup
For single-machine production or staging evaluations, Quivr uses Docker Compose configurations located in `deploy/compose/compose.yaml` (with platform-specific overrides such as `deploy/compose/compose.macos.yaml`) [scripts/local.py:111-113](). 

The compose architecture provisions:
- **PostgreSQL**: Canonical relational store for transactional metadata, organizations, corpora, records, versions, and change journals [docs/quivr-v2-local-harness.md:98-102]().
- **Weaviate**: Vector database adapter for semantic and hybrid search indexing [docs/quivr-v2-local-harness.md:54-67]().
- **Temporal**: Durable execution engine for background workflows and orchestration [docs/quivr-v2-local-harness.md:100-102]().
- **SeaweedFS / S3**: Blob storage backend for raw record blobs and asset management [scripts/local.py:102-108]().
- **TEI (Text Embeddings Inference)**: Local embedding generation service using pinned models [scripts/local.py:29-48]().

Sources: [scripts/local.py:29-113](), [docs/quivr-v2-local-harness.md:54-102]()

---

## Configuration and Environment Basics
Quivr services are configured through environment variables and configuration objects. When running via the local harness, `scripts/local.py` automatically generates secure tokens, database connection strings, S3 credentials, and API keys stored inside `.scratch/<name>/state.json` [scripts/local.py:90-110]().

To export environment variables required for client interactions (such as running CLI tools or scripts against the local harness), use the environment export command [Makefile:6-8]():
```bash
eval "$(make -s env)"
```

Key configuration parameters include:
- `QUIVR_API_URL`: HTTP endpoint for the Quivr API server.
- `QUIVR_API_KEY`: Bearer token credential with appropriate administrative or scoped permissions [docs-site/guides/ai-agents.mdx:36-45]().
- `QUIVR_PROJECT`: Selects an isolated project namespace for harness commands [docs/quivr-v2-local-harness.md:50-51]().

Sources: [Makefile:6-8](), [scripts/local.py:90-110](), [docs-site/guides/ai-agents.mdx:36-45](), [docs/quivr-v2-local-harness.md:50-51]()

---

## First Ingest and Search Call Flow
Once the engine is running and environment variables are populated, content ingestion and retrieval are performed via RESTful endpoints exposed by the HTTP API layer (`internal/transport/httpapi`) [docs-site/guides/ai-agents.mdx:146-155]().

### Diagram: Ingest and Search Execution Flow
This diagram illustrates the data flow when a client submits content for ingestion and subsequently executes a semantic/lexical search query.

```mermaid
graph TD
    sub3["Natural Language: User ingests a document and queries the search API"] --> A["ClientAPIRequest: POST /v0/corpora/{corpus_id}/records"]
    A --> B["HTTPAPIHandler: internal/transport/httpapi"]
    B --> C["ContentPipeline: Ingest -> Normalize -> Segment -> Embed"]
    C --> D["StorageAdapter: PostgreSQL & Weaviate Vector Index"]
    
    sub3 --> E["ClientSearchRequest: GET /v0/corpora/{corpus_id}/search"]
    E --> F["SearchExecutionHandler: httpapi search handlers"]
    F --> G["RetrievalPlugin: internal/processing enrichment"]
    G --> H["ResponseHydration: Excerpts and Sources"]

    sub3 -.-> sub4["Code Entity Space"]
    sub4 -.-> B
    sub4 -.-> C
    sub4 -.-> D
    sub4 -.-> F
    sub4 -.-> G
```

Sources: [docs-site/guides/ai-agents.mdx:146-155]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/adapters/postgres/content_test.go](internal/adapters/postgres/content_test.go)
- [internal/app/run.go](internal/app/run.go)
- [internal/connectors/push_test.go](internal/connectors/push_test.go)
- [internal/content/content.go](internal/content/content.go)
- [internal/content/content_test.go](internal/content/content_test.go)
- [internal/operations/operations.go](internal/operations/operations.go)
- [internal/operations/operations_test.go](internal/operations/operations_test.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)
- [internal/transport/httpapi/batch_test.go](internal/transport/httpapi/batch_test.go)
- [internal/transport/httpapi/catalog.go](internal/transport/httpapi/catalog.go)
- [internal/transport/httpapi/catalog_test.go](internal/transport/httpapi/catalog_test.go)
- [internal/transport/httpapi/content.go](internal/transport/httpapi/content.go)
- [internal/transport/httpapi/content_mapping.go](internal/transport/httpapi/content_mapping.go)
- [internal/transport/httpapi/matches.go](internal/transport/httpapi/matches.go)
- [internal/transport/httpapi/matches_test.go](internal/transport/httpapi/matches_test.go)
- [internal/transport/httpapi/operations.go](internal/transport/httpapi/operations.go)
- [internal/transport/httpapi/operations_test.go](internal/transport/httpapi/operations_test.go)
- [internal/transport/httpapi/uploads_test.go](internal/transport/httpapi/uploads_test.go)
- [internal/transport/httpapi/webhooks_test.go](internal/transport/httpapi/webhooks_test.go)
- [scripts/operation_control.py](scripts/operation_control.py)
- [tests/acceptance/ingestion_test.go](tests/acceptance/ingestion_test.go)

</details>



## Purpose and Scope

This document defines the core domain model and foundational data structures of Quivr 2. It bridges natural language architecture concepts to exact Go code entities, packages, and transport contracts. Quivr operates as an open-source continuous content engine handling ingestion, normalization, segmentation, embeddings, vector projection, search, change streaming, and alerting.

---

## Core Domain Entities

Quivr's storage and execution model is organized around strict tenant, structural, and content hierarchies. 

### Organization, Corpus, Record, Version, and Blob

*   **Organization**: The root multi-tenant boundary. Authorization is derived from API keys processed by `corpus.Scope` [internal/app/run.go:82] which scopes all queries to designated organizations and corpora.
*   **Corpus**: A logical collection of documents managed via `corpus.Service` [internal/app/run.go:31, internal/transport/httpapi/api.go:65]. Corpora isolate content streams, vector spaces, and retrieval profiles.
*   **Record**: A unique document identity within a Corpus, defined by its `Source` coordinates (`corpus_id`, `namespace`, `record_key`) [internal/content/content.go:42]. A Record persists across updates, maintaining a linear history of immutable revisions.
*   **Version**: An immutable, atomically published content state. A Version contains a `Manifest` describing its hierarchical `Part` elements and inter-record `Relation` edges [internal/content/content.go:93].
*   **Blob**: Raw, uninterpreted binary data referenced via content-addressed digests and stored through object storage adapters (`s3store.Config`) [internal/app/run.go:69, internal/content/content.go:51].

```mermaid
graph TD
    Org["OrganizationScope"] -->|contains| Corpus["corpus.Service"]
    Corpus -->|manages| Record["content.Source"]
    Record -->|has versions| Version["content.Manifest"]
    Version -->|comprises| Part["content.Part"]
    Part -->|references| Blob["VerifiedBlob"]

    sub-graph "Code Entity Space"
        Org -.-> A[internal/app/run.go:82]
        Corpus -.-> B[internal/transport/httpapi/api.go:65]
        Record -.-> C[internal/content/content.go:42]
        Version -.-> D[internal/content/content.go:93]
        Blob -.-> E[internal/content/content.go:99]
    end
```
*Sources: internal/app/run.go:82, internal/transport/httpapi/api.go:31-65, internal/content/content.go:42-109*

---

## Processing and Transformation Infrastructure

### Generation, Vector Space, Projection, and Pipeline Plan

*   **Generation**: The transformation lineage version assigned during ingestion or batch normalization. Generations isolate schema and embedding iterations before route cutover.
*   **Vector Space**: The semantic embedding index configuration stored within external vector indexes like Weaviate (`weaviate_url`, `VectorIndexConfig`) [internal/app/run.go:66-119].
*   **Projection**: Materialized search index views (`internal/transport/httpapi/api.go:42`) that combine lexical inverted indexes and vector spaces for serving.
*   **Pipeline Plan**: The active plugin pipeline specification polled by workers to coordinate text normalization, enrichment, and connector synchronization (`PluginPlanPoll`) [internal/app/run.go:124].

```mermaid
graph LR
    Plan["PipelinePlan"] -->|drives| Ingest["content.Command"]
    Ingest -->|produces| Gen["Generation"]
    Gen -->|embeds into| VSpace["VectorSpace"]
    VSpace -->|materializes| Proj["ServingProjectionStore"]

    sub-graph "Code Entity Space"
        Plan -.-> F[internal/app/run.go:124]
        Ingest -.-> G[internal/content/content.go:117]
        Gen -.-> H[internal/app/run.go:63]
        VSpace -.-> I[internal/app/run.go:118]
        Proj -.-> J[internal/app/run.go:31]
    end
```
*Sources: internal/app/run.go:63-126, internal/content/content.go:117-132*

---

## Streaming, Retrieval, and Notification

### Change Feed, Retrieval Profile, and Alerts

*   **Change Feed**: A cursor-based event journal (`changes.Service`) [internal/transport/httpapi/api.go:61] tracking real-time record acceptances, materializations, and withdrawals for downstream synchronization.
*   **Retrieval Profile**: Encapsulates search scoring configurations, field weights, and hybrid ranking parameters managed by `retrieval.Service` [internal/transport/httpapi/api.go:57].
*   **Alerts**: Monitoring constructs comprising saved queries and event subscriptions (`monitoring.Service`) [internal/transport/httpapi/api.go:62] that evaluate incoming content against criteria and dispatch webhooks.

| Concept | Go Package / Class | Transport / API Route | Description |
| :--- | :--- | :--- | :--- |
| **Change Feed** | `changes.Service` [internal/transport/httpapi/api.go:61] | `GET /v0/changes`<br>`GET /v0/changes/stream` | Polling and Server-Sent Events (SSE) stream of incremental mutations [docs/reference/http-api.md:53-54]. |
| **Retrieval Profile** | `retrieval.Service` [internal/transport/httpapi/api.go:57] | `PUT /v0/corpora/{corpus_id}/retrieval` [docs/reference/http-api.md:40] | Configures lexical and semantic hybrid search parameters and field boosts. |
| **Alerts / Subscriptions** | `monitoring.Service` [internal/transport/httpapi/api.go:62] | `POST /v0/subscriptions`<br>`GET /v0/matches` [docs/reference/http-api.md:62,71] | Evaluates queries against ingested records and dispatches authenticated webhooks. |

*Sources: internal/transport/httpapi/api.go:57-62, docs/reference/http-api.md:40-71*

---

## System Architecture and Data Flow

The following diagram illustrates how inbound requests traverse transport handlers, interact with the domain model stores, and emit notifications through the change journal.

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant API as httpapi.API
    participant Content as content.Service
    participant Store as corpus.Store
    participant Changes as changes.Service

    Client->>API: POST /v0/records (ingestRecord)
    Note over API: [internal/transport/httpapi/api.go:115]
    API->>Content: Commit Version & Manifest
    Note over Content: [internal/content/content.go:1]
    Content->>Store: Persist Record & Version
    Store-->>Content: Transaction Committed
    Content->>Changes: Append Journal Event
    Note over Changes: [internal/changes]
    Changes-->>API: Return Receipt
    API-->>Client: 200 OK (Receipt)
```
*Sources: internal/transport/httpapi/api.go:98-125, internal/content/content.go:1-20, internal/app/run.go:28*

---

# Page: Repository Layout and Build

# Repository Layout and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/quivr-reference/sources.go](cmd/quivr-reference/sources.go)
- [cmd/quivr/main.go](cmd/quivr/main.go)
- [docs-site/reference/cli.mdx](docs-site/reference/cli.mdx)
- [docs/reference/cli.md](docs/reference/cli.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [plugins/core-ingest/go.mod](plugins/core-ingest/go.mod)
- [plugins/core-ingest/go.sum](plugins/core-ingest/go.sum)
- [plugins/core-retrieve/go.mod](plugins/core-retrieve/go.mod)
- [plugins/core-retrieve/go.sum](plugins/core-retrieve/go.sum)
- [plugins/m365-mail/go.mod](plugins/m365-mail/go.mod)
- [plugins/m365-mail/go.sum](plugins/m365-mail/go.sum)
- [plugins/object-storage-archive/go.mod](plugins/object-storage-archive/go.mod)
- [plugins/rss/go.mod](plugins/rss/go.mod)
- [plugins/rss/go.sum](plugins/rss/go.sum)
- [sdks/go/go.mod](sdks/go/go.mod)
- [sdks/go/go.sum](sdks/go/go.sum)
- [tests/fakes/go.mod](tests/fakes/go.mod)
- [tests/fakes/go.sum](tests/fakes/go.sum)
- [tests/fakes/load-plugin/go.mod](tests/fakes/load-plugin/go.mod)
- [tests/fakes/load-plugin/go.sum](tests/fakes/load-plugin/go.sum)

</details>



## Purpose and Scope
This page details the repository layout, Go module organization, binary entrypoints under `cmd/`, Makefile automation targets, and code generation pipelines for the Quivr 2 engine. Quivr is an open-source Go engine for continuous content streams featuring ingestion, search, change feeds, and alerting.

Sources: `[go.mod:1-33]()`, `[cmd/quivr/main.go:1-44]()`

---

## Directory Map and Repository Structure
The Quivr repository is structured around a modular Go workspace architecture, separating core engine logic, plugins, SDKs, deployment tooling, and frontend facades.

```mermaid
graph TD
    Root["quivr/"] --> Internal["internal/"]
    Root --> Cmd["cmd/"]
    Root --> Sdks["sdks/"]
    Root --> Plugins["plugins/"]
    Root --> Deploy["deploy/"]
    Root --> Docs["docs-site/"]
    
    Internal --> App["app/ (run.go bootstrap)"]
    Internal --> Transport["transport/ (httpapi handlers)"]
    Internal --> Orchestration["orchestration/ (temporal workflows)"]
    Internal --> PluginsReg["plugins/ (registry & client)"]
    
    Cmd --> QuivrCmd["quivr/ (main.go entrypoint)"]
    Cmd --> RefCmd["quivr-reference/"]
    
    Sdks --> GoSdk["go/ (Go plugin SDK)"]
    Sdks --> PySdk["python/ (Python SDK)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level architectural directory mapping of the Quivr codebase to major code entities.*

Sources: `[cmd/quivr/main.go:1-44]()`, `[go.mod:1-33]()`

---

## Go Modules and Multi-Module Structure
Quivr employs a modular Go structure. While the root module (`github.com/The-Vibe-Company/quivr`) defines the core engine and binaries, individual plugins and SDKs maintain their own `go.mod` files with local module replacements.

- **Root Module**: `[go.mod:1-33]()` defines dependencies for PostgreSQL (`pgx/v5`), AWS S3 (`aws-sdk-go-v2`), Temporal (`go.temporal.io/sdk`), OpenTelemetry, and `oapi-codegen` runtime.
- **Plugin and SDK Modules**: Subdirectories such as `[plugins/object-storage-archive/go.mod:1-35]()` and `[plugins/m365-mail/go.mod:1-27]()` maintain independent dependency definitions while pointing back to the core Go SDK via `replace` directives (e.g., `replace github.com/The-Vibe-Company/quivr/sdks/go => ../../sdks/go`).

```mermaid
graph TD
    RootMod["github.com/The-Vibe-Company/quivr (go.mod)"] --> SdkGo["sdks/go (go.mod)"]
    SdkGo --> PluginArchive["plugins/object-storage-archive (go.mod)"]
    SdkGo --> PluginMail["plugins/m365-mail (go.mod)"]
    
    PluginArchive -.->|"replace sdks/go"| SdkGo
    PluginMail -.->|"replace sdks/go"| SdkGo

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Go module dependency topology and local replacement mapping across core, SDKs, and plugins.*

Sources: `[go.mod:1-33]()`, `[plugins/object-storage-archive/go.mod:1-35]()`, `[plugins/m365-mail/go.mod:1-27]()`

---

## Binaries and `cmd/` Entrypoints
The `cmd/` directory contains executable entrypoints for the Quivr distribution. The primary binary is `quivr`, dispatched via `[cmd/quivr/main.go:1-44]()`.

- `quivr api`: Serves the public HTTP API `[docs/reference/cli.md:13]()`.
- `quivr worker`: Runs background ingestion, connector polling, and event dispatch `[docs/reference/cli.md:14]()`.
- `quivr migrate`: Prepares PostgreSQL, object storage, and search projections `[docs/reference/cli.md:17]()`.
- `quivr storage` & `quivr journal`: Inspect database schema readiness and change publication state `[docs/reference/cli.md:15-16]()`.
- `quivr plugin`: Offers offline tooling to inspect, initialize, test, and run plugins locally `[docs/reference/cli.md:19-22]()`.

```mermaid
graph TD
    Main["cmd/quivr/main.go: main()"] --> CheckVer["buildinfo.VersionFlag"]
    Main --> CheckPlugin["cli.Run()"]
    Main --> CheckOnline["online.Run()"]
    Main --> RunEngine["app.Run()"]

    RunEngine --> Boot["internal/app/run.go"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Command dispatch control flow from `cmd/quivr/main.go` into engine bootstrap and subsystem runners.*

Sources: `[cmd/quivr/main.go:1-44]()`, `[docs/reference/cli.md:1-27]()`

---

## Makefile Targets and Build Automation
Quivr relies on standard Makefile targets to manage development, verification, code generation, and test execution. 
- `make dev` / `make verify`: Triggers local harness stacks and static analysis suites.
- `make generate`: Triggers OpenAPI code generation, schema validations, and documentation synchronization.

Sources: `[docs/reference/cli.md:1]()`

---

## Code Generation (`oapi-codegen`, Transport, and Client Generation)
Quivr utilizes automated code generation to maintain strict API contracts between HTTP handlers, generated Go clients, and OpenAPI specifications.
- **OpenAPI & CodeGen**: Specifications defined in OpenAPI contracts (`contracts/http/v0/openapi.yaml`) drive code generation via `oapi-codegen` to produce strict server interfaces (`transport.gen.go`) and client SDKs (`client.gen.go`).
- **Plugin Manifest Validation**: JSON schemas validate plugin manifests (`quivr-plugin.yaml`) during build and inspection stages (`quivr plugin inspect`) `[docs/reference/cli.md:21]()`.

Sources: `[go.mod:12]`, `[docs/reference/cli.md:19-22]()`

---

## Third-Party Assets and Dependencies
The engine integrates robust external backing services and libraries:
- **Storage & Databases**: `jackc/pgx/v5` for PostgreSQL interaction `[go.mod:10]()`, AWS SDK v2 (`aws-sdk-go-v2/service/s3`) for object storage blobs `[go.mod:6-8]()`.
- **Orchestration**: `go.temporal.io/sdk` for durable workflow execution `[go.mod:26]()`.
- **Telemetry**: OpenTelemetry modules (`go.opentelemetry.io/otel`) for distributed tracing and metrics `[go.opentelemetry.io/otel:15-23]()`.

Sources: `[go.mod:5-33]()`

---

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [cmd/quivr/main_test.go](cmd/quivr/main_test.go)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/app/audit_config.go](internal/app/audit_config.go)
- [internal/app/backfill.go](internal/app/backfill.go)
- [internal/app/config_error.go](internal/app/config_error.go)
- [internal/app/monitoring.go](internal/app/monitoring.go)
- [internal/app/monitoring_test.go](internal/app/monitoring_test.go)
- [internal/app/process_config.go](internal/app/process_config.go)
- [internal/app/prune.go](internal/app/prune.go)
- [internal/app/run.go](internal/app/run.go)
- [internal/app/tls.go](internal/app/tls.go)
- [internal/logging/logger.go](internal/logging/logger.go)
- [internal/logging/logger_test.go](internal/logging/logger_test.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)

</details>



The Quivr engine runs as a unified Go binary with three distinct operational roles: `api` (serving HTTP clients and public endpoints), `worker` (processing asynchronous ingestion, background tasks, and Temporal orchestration workflows), and `migrate` (applying PostgreSQL schema migrations and initial indexes) [docs-site/reference/configuration.mdx:7-8](). 

The engine bootstrap sequence is coordinated by `Run()` in `internal/app/run.go`, which handles command dispatch, decodes configuration strictly into the `Config` struct, sets up OpenTelemetry telemetry, and orchestrates clean signal handling and graceful shutdowns [internal/app/run.go:1-133]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["API Process Role"]
    B["Worker Process Role"]
    C["Migration CLI Role"]
  end
  subgraph "Code Entity Space"
    D["app.Run internal/app/run.go"]
    E["workqueue.Worker internal/workqueue/"]
    F["postgres.Migrate internal/adapters/postgres/"]
  end
  A --> D
  B --> D
  C --> F
```

Sources: `internal/app/run.go:1-133`, `docs-site/reference/configuration.mdx:7-8`

---

## 2.1. Application Bootstrap and Configuration

The application bootstrap initializes foundational services by reading a unified JSON configuration file specified via the `QUIVR_CONFIG` environment variable [docs-site/reference/configuration.mdx:7-10](). The `internal/app` package handles strict configuration decoding, command dispatch (`run.go`), PostgreSQL database wiring (`postgres`), object storage initialization (`s3`), vector indexing adapters (`weaviate`), TLS configurations, and log directory routing [internal/app/run.go:53-125]().

For detailed information on configuration fields, strict decoding policies, and wiring specifics, see [Application Bootstrap and Configuration](#2.1).

Sources: `internal/app/run.go:53-125`, `docs-site/reference/configuration.mdx:7-10`

---

## 2.2. HTTP API Layer

The HTTP API layer processes incoming client requests using a multiplexed router built on top of generated strict server interfaces [internal/transport/httpapi/api.go:98-125](). Handlers defined in `internal/transport/httpapi` enforce authentication via bearer keys mapped to corpus scopes, bound request timeouts, concurrency limits for heavy search and facet operations, and return structured errors mapped from the public error catalog (`publicerr`) [internal/transport/httpapi/api.go:127-193]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    H1["HTTP Client Request"]
    H2["Bearer Token Authentication"]
    H3["OpenAPI Strict Routing"]
  end
  subgraph "Code Entity Space"
    I1["httpapi.API.serve internal/transport/httpapi/api.go"]
    I2["httpapi.API.serveAccess internal/transport/httpapi/api.go"]
    I3["transport.HandlerWithOptions internal/transport/generated/transport.gen.go"]
  end
  H1 --> I1
  H2 --> I2
  H3 --> I3
```

For detailed protocol definitions, change feed polling and Server-Sent Events (SSE) streaming, webhooks, and Model Context Protocol (MCP) surfaces, see [HTTP API Layer](#2.2).

Sources: `internal/transport/httpapi/api.go:98-193`, `contracts/http/v0/openapi.yaml:1-50`, `internal/transport/generated/transport.gen.go:1-20`

---

## 2.3. Background Workers and Orchestration

Background worker processes consume queued operations and execute durable asynchronous workflows using Temporal (`internal/orchestration/temporal`) [internal/app/run.go:38](). Workers manage ingestion batches, dispatch connector polling tasks across live and bulk queues, track workqueue backlogs, and enforce retry policies for external integrations [docs-site/reference/configuration.mdx:15-16]().

For details on queue concurrency, Temporal workflow definitions, and backlog telemetry metrics, see [Background Workers and Orchestration](#2.3).

Sources: `internal/app/run.go:38`, `docs-site/reference/configuration.mdx:15-16`

---

# Page: Application Bootstrap and Configuration

# Application Bootstrap and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [cmd/quivr/main_test.go](cmd/quivr/main_test.go)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs-site/run-quivr/upgrade-quivr.mdx](docs-site/run-quivr/upgrade-quivr.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/adapters/postgres/compact_embeddings_test.go](internal/adapters/postgres/compact_embeddings_test.go)
- [internal/adapters/postgres/indexes.go](internal/adapters/postgres/indexes.go)
- [internal/adapters/postgres/migrate.go](internal/adapters/postgres/migrate.go)
- [internal/adapters/postgres/migrate_test.go](internal/adapters/postgres/migrate_test.go)
- [internal/app/audit_config.go](internal/app/audit_config.go)
- [internal/app/backfill.go](internal/app/backfill.go)
- [internal/app/config_error.go](internal/app/config_error.go)
- [internal/app/database.go](internal/app/database.go)
- [internal/app/failure.go](internal/app/failure.go)
- [internal/app/monitoring.go](internal/app/monitoring.go)
- [internal/app/monitoring_test.go](internal/app/monitoring_test.go)
- [internal/app/process_config.go](internal/app/process_config.go)
- [internal/app/process_config_test.go](internal/app/process_config_test.go)
- [internal/app/prune.go](internal/app/prune.go)
- [internal/app/run.go](internal/app/run.go)
- [internal/app/storage.go](internal/app/storage.go)
- [internal/app/tls.go](internal/app/tls.go)
- [internal/logging/logger.go](internal/logging/logger.go)
- [internal/logging/logger_test.go](internal/logging/logger_test.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)

</details>



## Purpose and Scope

This page covers the engine process model and initialization sequence implemented in `internal/app` [internal/app/run.go:1-51](). It details command dispatch (`quivr api`, `quivr worker`, `quivr migrate`), the configuration schema and strict decoding rules (`Config` in `run.go` and `docs-site/reference/configuration.mdx`), backing service wiring (`database.go`, `storage.go`, `vector_index.go`), initialization warming (`warm.go`), outbound TLS encryption (`tls.go`), and structured logging/failure handling (`failure.go`, `internal/logging/logger.go`).

Sources: `[internal/app/run.go:1-51]`, `[docs-site/reference/configuration.mdx:1-56]`

---

## Command Dispatch and Process Model

Quivr binaries (`api`, `worker`, `migrate`) share a unified bootstrap entrypoint located in `internal/app` [internal/app/run.go:1-51](). Depending on the command invocation, `run.go` orchestrates configuration loading, validation, telemetry registration, storage connection pools, plugin registry initialization, and signal monitoring for graceful shutdown.

```mermaid
graph TD
    sub5["Natural Language Space: Engine Binaries"]
    sub5_api["API Server Role"]
    sub5_worker["Background Worker Role"]
    sub5_migrate["Schema Migrator Role"]

    sub6["Code Entity Space"]
    sub6_run["internal/app/run.go"]
    sub6_db["internal/adapters/postgres"]
    sub6_api["internal/transport/httpapi"]
    sub6_queue["internal/workqueue"]

    sub5_api --> sub6_run
    sub5_worker --> sub6_run
    sub5_migrate --> sub6_db
    sub6_run --> sub6_api
    sub6_run --> sub6_queue
    sub6_run --> sub6_db
```

Sources: `[internal/app/run.go:1-51]`

---

## Configuration Schema and Strict Decoding

The engine reads a single JSON file whose path is provided via the `QUIVR_CONFIG` environment variable [docs-site/reference/configuration.mdx:7-9](). The `Config` struct defined in `internal/app/run.go` maps top-level properties such as database connectivity, workers, cursors, API keys, and external service endpoints [internal/app/run.go:53-133]().

The configuration parser enforces strict decoding rules to reject unknown fields or malformed values. Key top-level configuration items include:

| Field | Type | Description |
| --- | --- | --- |
| `database_url` | string | PostgreSQL connection URL [docs-site/reference/configuration.mdx:18]() |
| `cursor_key` | string | Secret (>=32 bytes) used to sign change-feed cursors [docs-site/reference/configuration.mdx:20]() |
| `keys` | map[string]corpus.Scope | Bearer tokens mapped to organization and corpus scopes [docs-site/reference/configuration.mdx:21]() |
| `temporal_address` | string | Temporal frontend address [docs-site/reference/configuration.mdx:22]() |
| `weaviate_url` | string | Weaviate vector search index URL [docs-site/reference/configuration.mdx:25]() |
| `s3` | s3store.Config | Object storage configuration for blobs and derived artifacts [docs-site/reference/configuration.mdx:28]() |
| `listen` | string | Public HTTP API address (default `127.0.0.1:8080`) [docs-site/reference/configuration.mdx:29]() |
| `probe_listen` | string | Private diagnostic address for `/healthz`, `/readyz`, and `/metrics` [docs-site/reference/configuration.mdx:30]() |

Sources: `[internal/app/run.go:53-133]`, `[docs-site/reference/configuration.mdx:1-56]`

---

## Database, Storage, and Vector Wiring

During bootstrap, the engine initializes and wires its persistence and indexing adapters:
- **Postgres Database (`database.go`)**: Establishes a `pgxpool.Pool` connection pool using `database_url`, applying sizing and transaction limits defined in `PostgresConfig` [internal/app/run.go:55](), [docs-site/reference/configuration.mdx:18-19]().
- **Object Storage (`storage.go`)**: Initializes the S3 adapter (`s3store.Config`) to manage immutable raw content blobs and object storage artifacts [internal/app/run.go:23](), [docs-site/reference/configuration.mdx:28]().
- **Vector Index (`vector_index.go`)**: Connects to Weaviate (`weaviate_url`, `weaviate_api_key`) and configures quantization parameters via `VectorIndexConfig` [internal/app/run.go:25,66-67,119](), [docs-site/reference/configuration.mdx:25-27]().

```mermaid
graph TD
    Config["app.Config"] --> DB["postgres.NewPool()"]
    Config --> S3["s3store.New()"]
    Config --> Weaviate["weaviate.NewClient()"]
    DB --> AppStore["corpus.Store"]
    S3 --> BlobStore["uploads.Service"]
    Weaviate --> Search["retrieval.Service"]
```

Sources: `[internal/app/run.go:21-49]`, `[docs-site/reference/configuration.mdx:18-28]`

---

## Warming, TLS, and Telemetry

Before marking instances ready via `/readyz`, bootstrap routines execute optional warming and security handshakes:
- **Warming (`warm.go`)**: Preloads frequently accessed projection routes and cache schemas.
- **TLS Configuration (`tls.go`)**: Configures custom client certificates, outbound TLS connections, and certificate trust pools defined in the `tls` block [internal/app/run.go:61](), [docs-site/reference/configuration.mdx:24]().
- **Telemetry (`telemetry.Config`)**: Binds OpenTelemetry (OTLP) tracing and metrics exporters for load metrics and health metrics collection [internal/app/run.go:62](), [docs-site/reference/configuration.mdx:23]().

Sources: `[internal/app/run.go:61-62]`, `[docs-site/reference/configuration.mdx:23-24]`

---

## Logging and Failure Handling

Structured logging uses `log/slog` [internal/app/run.go:10]() initialized through `internal/logging/logger.go`. The logging subsystem handles minimum levels (`debug`, `info`, `warn`, `error`) [docs-site/reference/configuration.mdx:31]() and supports rotating file sinks alongside standard output (`log_directory`) [docs-site/reference/configuration.mdx:35]().

Failure handling and graceful shutdown are managed via signal interception (`SIGTERM`, `SIGINT`) [internal/app/run.go:15,18](). Upon receiving a termination signal, the engine respects the configured `shutdown_grace` duration to drain active HTTP requests and background worker tasks before closing database pools and exiting [internal/app/run.go:73](), [docs-site/reference/configuration.mdx:34]().

Sources: `[internal/app/run.go:10-19,73]`, `[docs-site/reference/configuration.mdx:31-35]`

---

# Page: HTTP API Layer

# HTTP API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/adapters/postgres/content_test.go](internal/adapters/postgres/content_test.go)
- [internal/app/run.go](internal/app/run.go)
- [internal/connectors/push_test.go](internal/connectors/push_test.go)
- [internal/content/content.go](internal/content/content.go)
- [internal/content/content_test.go](internal/content/content_test.go)
- [internal/monitoring/preview.go](internal/monitoring/preview.go)
- [internal/monitoring/preview_test.go](internal/monitoring/preview_test.go)
- [internal/operations/operations.go](internal/operations/operations.go)
- [internal/operations/operations_test.go](internal/operations/operations_test.go)
- [internal/publicerr/catalog.go](internal/publicerr/catalog.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)
- [internal/transport/httpapi/batch_test.go](internal/transport/httpapi/batch_test.go)
- [internal/transport/httpapi/catalog.go](internal/transport/httpapi/catalog.go)
- [internal/transport/httpapi/catalog_test.go](internal/transport/httpapi/catalog_test.go)
- [internal/transport/httpapi/content.go](internal/transport/httpapi/content.go)
- [internal/transport/httpapi/content_mapping.go](internal/transport/httpapi/content_mapping.go)
- [internal/transport/httpapi/errors.go](internal/transport/httpapi/errors.go)
- [internal/transport/httpapi/extensions_test.go](internal/transport/httpapi/extensions_test.go)
- [internal/transport/httpapi/matches.go](internal/transport/httpapi/matches.go)
- [internal/transport/httpapi/matches_test.go](internal/transport/httpapi/matches_test.go)
- [internal/transport/httpapi/operations.go](internal/transport/httpapi/operations.go)
- [internal/transport/httpapi/operations_test.go](internal/transport/httpapi/operations_test.go)
- [internal/transport/httpapi/public_codes_test.go](internal/transport/httpapi/public_codes_test.go)
- [internal/transport/httpapi/retrieval_config_test.go](internal/transport/httpapi/retrieval_config_test.go)
- [internal/transport/httpapi/uploads_test.go](internal/transport/httpapi/uploads_test.go)
- [internal/transport/httpapi/webhooks_test.go](internal/transport/httpapi/webhooks_test.go)
- [scripts/operation_control.py](scripts/operation_control.py)
- [tests/acceptance/ingestion_test.go](tests/acceptance/ingestion_test.go)

</details>



## Purpose and Scope

The HTTP API Layer (`internal/transport/httpapi`) provides the transport boundary for Quivr, exposing RESTful endpoints, Server-Sent Events (SSE) change streams, and webhook delivery relays. It implements a generated strict server interface [internal/transport/generated/transport.gen.go:1-6]() derived from the OpenAPI 3.1 contract (`contracts/http/v0/openapi.yaml`), ensuring strict adherence to transport shapes, parameter validation, and public error codes.

This parent page summarizes API bootstrapping, route multiplexing, bearer key authorization, concurrency guards, and the error catalog (`publicerr`). For granular details on OpenAPI contracts, client SDK generation, change feeds, webhooks, and the Model Context Protocol (MCP) surface, see the child pages:
- For details on contracts and client code generation, see [HTTP v0 Contract and Clients](#2.2.1).
- For details on change feeds, SSE streaming, and webhooks, see [Change Feed, Webhooks and MCP](#2.2.2).

```mermaid
graph TD
  Client[""Client Application""] -->|"HTTP Request + Bearer Token"| Router[""http.HandlerFunc serveAccess (internal/transport/httpapi/api.go)""]
  Router -->|"Validate Scope"| ScopeCheck[""corpus.Scope Lookup (internal/transport/httpapi/api.go)""]
  ScopeCheck -->|"Strict Server Handler"| StrictServer[""transport.NewStrictHandler (internal/transport/generated/transport.gen.go)""]
  StrictServer -->|"Route Dispatch"| APIHandlers[""API Methods (internal/transport/httpapi/api.go)""]
  APIHandlers -->|"Domain Calls"| EngineCore[""Engine Subsystems (internal/content, retrieval, etc.)""]

  subgraph ""Natural Language & Code Mapping""
    Router -.->|"implements serveAccess"| F1[""internal/transport/httpapi/api.go:159""]
    StrictServer -.->|"generated adapter"| F2[""internal/transport/generated/transport.gen.go:1""]
    APIHandlers -.->|"handler logic"| F3[""internal/transport/httpapi/content.go""]
  end
```
*Sources: [internal/transport/httpapi/api.go:98-125](), [internal/transport/generated/transport.gen.go:1-19]()*

---

## Routing and Handler Architecture

The HTTP server is initialized via `httpapi.New()`, which loads the contract schema, registers custom middleware, and binds the generated strict handler router [internal/transport/httpapi/api.go:98-125](). Routing rules combine static endpoint paths with custom alias handling managed by `routing.Mux` [internal/transport/httpapi/api.go:114-121]().

Incoming requests pass through a root access dispatcher (`serveAccess`), which filters unauthenticated routes (such as health probes, webhook deliveries, and connector integration relays) before enforcing bearer token authentication [internal/transport/httpapi/api.go:159-173]().

```mermaid
graph TD
  HTTPReq[""Incoming HTTP Request""] --> PathCheck{""Is Webhook or Connector Path?"}
  PathCheck -->|Yes| RawServe[""Serve via transport.Handler (internal/transport/httpapi/api.go)""]
  PathCheck -->|No| AuthCheck{""Has Bearer Token?"}
  AuthCheck -->|No| ErrAuth[""Write 401/403 publicerr.InvalidApiKey""]
  AuthCheck -->|Yes| ScopeLookup[""Lookup Corpus Scope (internal/app/run.go)""]
  ScopeLookup --> TimeoutAssign[""Assign Context Timeout (internal/transport/httpapi/api.go)""]
  TimeoutAssign --> StrictRoute[""Dispatch to Generated Handler""]

  subgraph ""Code Entities""
    RawServe -.-> E1[""internal/transport/httpapi/api.go:160""]
    ScopeLookup -.-> E2[""internal/app/run.go:82""]
    TimeoutAssign -.-> E3[""internal/transport/httpapi/api.go:181-188""]
  end
```
*Sources: [internal/transport/httpapi/api.go:159-192](), [internal/app/run.go:82]()*

---

## Authentication, Bearer Keys and Corpus Scopes

The API layer utilizes static bearer tokens mapped directly to `corpus.Scope` configurations [internal/app/run.go:82](). When a request arrives with an `Authorization: Bearer <token>` header, the API inspects the configured `Keys` map [internal/transport/httpapi/api.go:169-170](). 

If valid, the resolved `corpus.Scope` is injected into the request context (`scopeContextKey`) [internal/transport/httpapi/api.go:174](), determining which organizations, actions, and corpus partitions the client is authorized to access. Source-scoped tokens (`InstanceToken`) are similarly restricted to their declared instance routes [docs/reference/http-api.md:15-18]().

*Sources: [internal/app/run.go:82](), [internal/transport/httpapi/api.go:164-174](), [docs/reference/http-api.md:15-18]*

---

## Concurrency Limits and Timeouts

To prevent resource exhaustion under heavy load, the API layer enforces strict concurrency limits and request timeouts:
- **Search & Facet Limits**: Searches and facet enumerations are bounded by buffered channels (`maxConcurrentSearches`, `maxConcurrentFacets`) [internal/transport/httpapi/api.go:53-54,103]().
- **Timeouts**: Standard requests enforce a default `requestTimeout` of `5s` [internal/transport/httpapi/api.go:133](), while batch ingestions (`/v0/records/batch`) and facets use extended windows (`batchTimeout` of `8s` and `facetTimeout`) [internal/transport/httpapi/api.go:182-188]().

*Sources: [internal/transport/httpapi/api.go:53-54,127-193]*

---

## Error Catalog (`publicerr`) and Public Error Codes

Errors encountered during request processing are mapped to standardized public error codes defined in the `x-public-errors` extension block of the OpenAPI contract (`contracts/http/v0/openapi.yaml`) and managed by the `publicerr` package [internal/transport/httpapi/api.go:31]().

Each error mapping specifies an HTTP status class, retryability flag, and the operations permitted to return it [contracts/http/v0/openapi.yaml:16-47](). Domain errors (such as `content.ErrInvalid` or `connectors.ErrCredentialsUnavailable`) preserve their canonical public codes regardless of internal error wrapping [internal/transport/httpapi/public_codes_test.go:76-122]().

```mermaid
graph TD
  DomainErr[""Domain Sentinel Error (e.g. content.ErrInvalid)""] --> WriteErr[""writeError() (internal/transport/httpapi/errors.go)""]
  WriteErr --> MapCatalog[""Map to publicerr Code & Status""]
  MapCatalog --> OpenAPIContract[""x-public-errors (contracts/http/v0/openapi.yaml)""]
  OpenAPIContract --> WireResponse[""JSON Error Envelope (Code, Message, Retryable)""]

  subgraph ""Mapping Code Entities""
    DomainErr -.-> C1[""internal/transport/httpapi/public_codes_test.go:82""]
    WriteErr -.-> C2[""internal/transport/httpapi/api.go:153""]
    OpenAPIContract -.-> C3[""contracts/http/v0/openapi.yaml:16""]
  end
```
*Sources: [contracts/http/v0/openapi.yaml:16-47](), [internal/transport/httpapi/public_codes_test.go:76-122]()*

---

## Child Pages

For further technical specifics, refer to the child sections:
- [HTTP v0 Contract and Clients](#2.2.1)
- [Change Feed, Webhooks and MCP](#2.2.2)

---

# Page: HTTP v0 Contract and Clients

# HTTP v0 Contract and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [contracts/http/v0/README.md](contracts/http/v0/README.md)
- [contracts/http/v0/checks/roundtrip.cjs](contracts/http/v0/checks/roundtrip.cjs)
- [contracts/http/v0/checks/roundtrip_test.go](contracts/http/v0/checks/roundtrip_test.go)
- [contracts/http/v0/checks/validate.py](contracts/http/v0/checks/validate.py)
- [contracts/http/v0/checks/webhook.cjs](contracts/http/v0/checks/webhook.cjs)
- [contracts/http/v0/client_schema.py](contracts/http/v0/client_schema.py)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [contracts/http/v0/webhook-vector.json](contracts/http/v0/webhook-vector.json)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/app/run.go](internal/app/run.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)

</details>



## Purpose and Scope

Section 2.2.1 covers the HTTP v0 transport contract (`contracts/http/v0/openapi.yaml`), its reference fixtures (`contracts/http/v0/examples.json`), roundtrip validation suites (`contracts/http/v0/checks/roundtrip_test.go`), generated client SDKs (`client/`), server transport bindings (`internal/transport/generated/transport.gen.go`), and public API reference documentation (`docs/reference/http-api.md`). The HTTP v0 contract defines the rigid wire boundaries for Quivr's continuous content streams, ingestion pipelines, search queries, change feeds, and administrative operations.

Sources: [contracts/http/v0/openapi.yaml:1-10](), [contracts/http/v0/README.md:1-11](), [internal/transport/httpapi/api.go:1-42]()

---

## 1. The Transport Contract (`openapi.yaml` and Shared Schemas)

The core specification governing all HTTP interactions is defined in `contracts/http/v0/openapi.yaml` as an OpenAPI 3.1.0 document (`[contracts/http/v0/openapi.yaml:1-10]()`). It establishes the public text foundation contract, detailing endpoint paths, request bodies, response envelopes, authentication requirements via Bearer API keys, and error mappings.

A key aspect of the transport contract is the integration of shared manifest schemas. Components like `SourceIdentity`, `Extensions`, `TextContent`, `BlobContent`, `Part`, `RelationInput`, `ManifestContent`, and `Provenance` are aliased directly from `contracts/shared/v0/manifest.schema.json`, maintaining structural parity with the Quivr Plugin Protocol (`[contracts/http/v0/README.md:12-22]()`).

The contract embeds an explicit public error catalog (`x-public-errors`) mapping domain failure codes to HTTP status classes, retry flags, and affected operations (`[contracts/http/v0/openapi.yaml:16-47]()`). For example:
- `record_count_too_broad`: status class `422`, retryable `false`, operation `countRecords` (`[contracts/http/v0/openapi.yaml:17-20]()`).
- `corpus_archived`: status class `409`, retryable `false`, operations including `searchRecords` and `pollChanges` (`[contracts/http/v0/openapi.yaml:21-24]()`).
- `batch_too_large`: status class `413`, retryable `false`, operation `ingestBatch` (`[contracts/http/v0/openapi.yaml:52-55]()`).

```mermaid
graph TD
    subgraph "Contract Sources"
        O["openapi.yaml"]
        M["manifest.schema.json"]
    end
    subgraph "Validation & Generation"
        V["validate.py & roundtrip_test.go"]
        CG["oapi-codegen & OpenAPI Generator"]
    end
    subgraph "Code & Docs Artifacts"
        TG["transport.gen.go"]
        CL["client/client.gen.go"]
        DOC["http-api.md"]
    end
    O --> V
    M --> V
    O --> CG
    CG --> TG
    CG --> CL
    O --> DOC
```
*Sources: [contracts/http/v0/openapi.yaml:1-47](), [contracts/http/v0/README.md:12-38]()*

---

## 2. Fixtures and Roundtrip Validation (`examples.json` and Checks)

To guarantee contract compliance across language ecosystems, `contracts/http/v0/examples.json` provides a comprehensive catalog of JSON fixtures covering every request and response schema (`[contracts/http/v0/examples.json:1-36]()`). Fixtures include structured inline ingest commands, manifest inputs, blob inputs, pending and resolved receipts, mixed batch requests, and search queries (`[contracts/http/v0/examples.json:3-252]()`).

Contract integrity is automatically tested using `contracts/http/v0/checks/roundtrip_test.go` (`[contracts/http/v0/checks/roundtrip_test.go:11-153]()`). The test harness reads `examples.json`, unmarshals each fixture into its corresponding generated Go struct target based on its declared schema name (such as `IngestCommand`, `Receipt`, `SearchRequest`, `SearchResponse`, `BatchRequest`, or `Error`), performs specialized field normalization (such as facet numeric bucket checks), marshals the object back to JSON, and verifies lossless roundtripping via `reflect.DeepEqual` (`[contracts/http/v0/checks/roundtrip_test.go:23-152]()`).

```mermaid
graph TD
    subgraph "Test Execution"
        EX["examples.json"] --> RT["TestContractRoundTrips"]
        RT --> SW["Switch Schema Selector"]
        SW -->|IngestCommand| IC["&IngestCommand{}"]
        SW -->|Receipt| RC["&Receipt{}"]
        SW -->|SearchRequest| SR["&SearchRequest{}"]
        IC & RC & SR --> UM["json.Unmarshal()"]
        UM --> MA["json.Marshal()"]
        MA --> DE["reflect.DeepEqual()"]
    end
```
*Sources: [contracts/http/v0/examples.json:1-252](), [contracts/http/v0/checks/roundtrip_test.go:11-153]()*

---

## 3. Code Generation and Client SDKs (`client/` and `transport.gen.go`)

Quivr utilizes automated code generators (`oapi-codegen` for Go and OpenAPI Generator for Python/TypeScript) to derive strongly typed client and server stubs directly from `openapi.yaml` (`[contracts/http/v0/README.md:32-38](), [internal/transport/generated/transport.gen.go:1-6]()`).

### Generated Go Client (`client/`)
The `client/` package provides primitives and request methods allowing external Go applications to interact securely with the Quivr HTTP API. It defines enum types with validation methods (e.g., `AdminDocumentEvaluation.Valid()`, `AdminDocumentState.Valid()`, `AvailabilityState.Valid()`) and complete request/response bindings (`[client/client.gen.go:1-67]()`).

### Server Transport Bindings (`transport.gen.go`)
Internal server routing and handler interfaces are generated into `internal/transport/generated/transport.gen.go` (`[internal/transport/generated/transport.gen.go:1-6]()`). The engine initializes its HTTP routes by combining a strict server implementation with middleware routers (`[internal/transport/httpapi/api.go:98-125]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        API_GO["internal/transport/httpapi/api.go:New()"] -->|registers routes| MUX["routing.New()"]
        MUX -->|binds strict server| TRANS["transport.HandlerWithOptions()"]
        TRANS --> STG["transport.NewStrictHandler()"]
        STG -->|implements interface| TGEN["internal/transport/generated/transport.gen.go"]
        CLI["client/client.gen.go"] -->|invokes endpoints| API_GO
    end
```
*Sources: [client/client.gen.go:1-40](), [internal/transport/generated/transport.gen.go:1-19](), [internal/transport/httpapi/api.go:98-125]()*

---

## 4. Documentation Generation and API Reference

Documentation for human developers and AI agent integration is synchronized with the transport contract. The primary reference document `docs/reference/http-api.md` is automatically generated from `contracts/http/v0/openapi.yaml` via `make generate` and verified for freshness by `make contracts` (`[docs/reference/http-api.md:1-10]()`). 

Additionally, `docs-site/openapi.yaml` serves as the OpenAPI specification utilized by frontend documentation portals and developer tooling, mirroring the structural requirements, authentication schemes, and public error mappings of the core engine contract (`[docs-site/openapi.yaml:1-10]()`).

Sources: [docs/reference/http-api.md:1-10](), [docs-site/openapi.yaml:1-15](), [contracts/http/v0/README.md:1-11]()

---

# Page: Change Feed, Webhooks and MCP

# Change Feed, Webhooks and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/changes.go](internal/adapters/postgres/changes.go)
- [internal/adapters/postgres/changes_measurement_test.go](internal/adapters/postgres/changes_measurement_test.go)
- [internal/adapters/postgres/changes_test.go](internal/adapters/postgres/changes_test.go)
- [internal/adapters/postgres/delivery_batch.go](internal/adapters/postgres/delivery_batch.go)
- [internal/adapters/postgres/match_batch.go](internal/adapters/postgres/match_batch.go)
- [internal/changes/changes.go](internal/changes/changes.go)
- [internal/online/mcp.go](internal/online/mcp.go)
- [internal/online/mcp_catalogue.go](internal/online/mcp_catalogue.go)
- [internal/online/mcp_stdio.go](internal/online/mcp_stdio.go)
- [internal/online/online.go](internal/online/online.go)
- [internal/online/search.go](internal/online/search.go)
- [internal/online/search_test.go](internal/online/search_test.go)
- [internal/transport/httpapi/changes.go](internal/transport/httpapi/changes.go)
- [internal/transport/httpapi/changes_test.go](internal/transport/httpapi/changes_test.go)
- [scripts/contracts.sh](scripts/contracts.sh)
- [tests/acceptance/catalog_test.go](tests/acceptance/catalog_test.go)
- [tests/acceptance/changes_test.go](tests/acceptance/changes_test.go)
- [tests/acceptance/ingestion_batch_test.go](tests/acceptance/ingestion_batch_test.go)
- [tests/acceptance/search_mcp_test.go](tests/acceptance/search_mcp_test.go)
- [tests/acceptance/upload_test.go](tests/acceptance/upload_test.go)

</details>



This page covers the technical implementation of Quivr's real-time and online integration surfaces: the durable change feed via `/v0/changes` polling and Server-Sent Events (SSE) streaming, cursor lifecycle management (expiry, resync, and pruning), webhook delivery mechanics with outbox leasing and signatures, and the Model Context Protocol (MCP) surface enabling AI agents to interact with running Quivr engines.

---

## 1. Change Feed Polling and SSE Streaming

The change feed exposes a commit-ordered event journal (`internal/changes/changes.go`) via HTTP endpoints managed by `internal/transport/httpapi/changes.go`. Clients consume either by polling paginated results (`pollChanges`) or by maintaining a persistent Server-Sent Events stream (`streamChanges`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Client Polls Changes"] --> B["Client Opens SSE Stream"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        C["httpapi.(*API).pollChanges"] --> D["changes.Service.Poll"]
        E["httpapi.(*API).streamChanges"] --> F["changes.Service.Start"]
        F --> G["changes.Service.Read"]
    end
    A --> C
    B --> E

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/transport/httpapi/changes.go:72-191]`, `[internal/changes/changes.go:119-193]()`

When an HTTP request hits `/v0/changes`, `changeRequest` validates query parameters (`corpus_id`, `cursor`, `limit`) and authorizes the operation against the caller's `corpus.Scope` (`[internal/transport/httpapi/changes.go:52-70]()`). 

For SSE streaming (`streamChanges`), the connection bypasses standard request timeouts, registers read/write deadlines (`streamWriteTimeout = 10 * time.Second`, `streamKeepalive = 15 * time.Second`), and flushes frames (`event: checkpoint`, `event: change`, `: keepalive`, `event: stream_error`) using `http.NewResponseController` (`[internal/transport/httpapi/changes.go:101-191]()`).

Sources: `[internal/transport/httpapi/changes.go:30-191]`, `[internal/changes/changes.go:119-193]()`

---

## 2. Cursor Expiry, Resync, and Journal Pruning

Durability and synchronization over large spans of time require managing cursor state. The PostgreSQL adapter (`internal/adapters/postgres/changes.go`) implements `changes.SnapshotJournal`, managing short-lived snapshot references (`change_feed_starts`) and prunes (`change_journal_prunes`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Cursor Expires Due to Age"] --> I["Resynchronize via Catalog"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        J["postgres.ChangeStore.ReadChangesResume"] --> K["Table: change_feed_starts"]
        J --> L["Table: change_journal_prunes"]
        I --> M["changes.ResyncURL"]
    end
    H --> J
    I --> M

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/adapters/postgres/changes.go:22-153]`, `[internal/changes/changes.go:34-36]()`

`ReadChangesResume` evaluates cursor validity within a single transaction snapshot (`[internal/adapters/postgres/changes.go:87-153]()`). A cursor is marked `Expired` if:
1. It precedes the organization's pruned watermark (`change_journal_prunes`).
2. The events immediately following the cursor are older than the retention window (`changes.DefaultRetention = 7 * 24 * time.Hour`).
3. Its associated short-lived snapshot reference (`start_id` in `change_feed_starts`) has expired (`expires_at`).

When a cursor expires, the client must resynchronize by querying the record catalog using `changes.ResyncURL(corpusID)` (`[internal/changes/changes.go:34-36]()`).

Sources: `[internal/adapters/postgres/changes.go:22-153]`, `[internal/changes/changes.go:20-117]()`

---

## 3. Webhook Delivery and Retries

Outbound webhook execution relies on an outbox pattern implemented in `internal/adapters/postgres/delivery_batch.go`. Deliveries are queued, leased, and admitted in batches to guarantee atomicity and ordering across worker pools.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N["Lease Due Deliveries"] --> O["Admit Batch & Dispatch"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        P["postgres.DeliveryStore.ClaimDeliveries"] --> Q["Table: delivery_outbox"]
        R["postgres.DeliveryStore.AdmitDeliveries"] --> S["Table: deliveries"]
        R --> T["Table: monitoring_notices"]
    end
    N --> P
    O --> R

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/adapters/postgres/delivery_batch.go:21-147]()`

`ClaimDeliveries` queries `delivery_outbox` using `FOR UPDATE SKIP LOCKED` ordered by `available_at` and organization (`[internal/adapters/postgres/delivery_batch.go:21-35]()`). Leased delivery items are processed, signed according to Standard Webhooks conventions, and retried upon failure with exponential backoff.

Sources: `[internal/adapters/postgres/delivery_batch.go:14-147]()`

---

## 4. Model Context Protocol (MCP) and Online Search Surface

Quivr provides an MCP server interface via `quivr mcp` (`internal/online/mcp.go`) which exposes an AI-agent-friendly tool surface over standard input/output using JSON-RPC.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        U["AI Agent Invokes Tool"] --> V["Receive Tool Error / Payload"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        W["online.serveMCP"] --> X["mcp.NewServer"]
        Y["online.newMCPServer"] --> Z["online.searchTool"]
        Y --> AA["online.readRecordTool"]
        AB["client.ClientWithResponses"] --> AC["Public HTTP API /v0/*"]
    end
    U --> W
    Z --> AB
    AA --> AB

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/online/mcp.go:59-185]`, `[internal/online/online.go:137-167]()`

The MCP command reads connection parameters from `QUIVR_API_URL` and `QUIVR_API_KEY` (`[internal/online/online.go:29-34]()`), configuring a generated client (`client.ClientWithResponses`) to communicate strictly through the public HTTP API (`[internal/online/online.go:137-167]()`). Profiles such as `read` restrict available tools to non-destructive actions (`list_corpora`, `search`, `read_record`) (`[internal/online/mcp.go:111-147]()`).

Sources: `[internal/online/mcp.go:19-185]`, `[internal/online/online.go:29-167]()`

---

# Page: Background Workers and Orchestration

# Background Workers and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/ingestion_batches.go](internal/adapters/postgres/ingestion_batches.go)
- [internal/adapters/postgres/parallel_queue_test.go](internal/adapters/postgres/parallel_queue_test.go)
- [internal/adapters/postgres/queue_operation_counts_test.go](internal/adapters/postgres/queue_operation_counts_test.go)
- [internal/adapters/postgres/queue_snapshot_refresh_test.go](internal/adapters/postgres/queue_snapshot_refresh_test.go)
- [internal/adapters/postgres/queue_snapshots.go](internal/adapters/postgres/queue_snapshots.go)
- [internal/adapters/postgres/queue_work_test.go](internal/adapters/postgres/queue_work_test.go)
- [internal/adapters/postgres/queues.go](internal/adapters/postgres/queues.go)
- [internal/adapters/postgres/queues_test.go](internal/adapters/postgres/queues_test.go)
- [internal/orchestration/temporal/connectors.go](internal/orchestration/temporal/connectors.go)
- [internal/orchestration/temporal/connectors_test.go](internal/orchestration/temporal/connectors_test.go)
- [internal/orchestration/temporal/dispatch.go](internal/orchestration/temporal/dispatch.go)
- [internal/orchestration/temporal/dispatch_test.go](internal/orchestration/temporal/dispatch_test.go)
- [internal/orchestration/temporal/ingestion.go](internal/orchestration/temporal/ingestion.go)
- [internal/orchestration/temporal/ingestion_batches.go](internal/orchestration/temporal/ingestion_batches.go)
- [internal/orchestration/temporal/ingestion_batches_test.go](internal/orchestration/temporal/ingestion_batches_test.go)
- [internal/orchestration/temporal/operation_test.go](internal/orchestration/temporal/operation_test.go)
- [internal/orchestration/temporal/testdata/legacy/capture.txt](internal/orchestration/temporal/testdata/legacy/capture.txt)
- [internal/orchestration/temporal/testdata/legacy/connector-canceled.json.gz](internal/orchestration/temporal/testdata/legacy/connector-canceled.json.gz)
- [internal/orchestration/temporal/testdata/legacy/connector-shared.json.gz](internal/orchestration/temporal/testdata/legacy/connector-shared.json.gz)
- [migrations/20261002T1559Z_ingestion_dispatch_batches.sql](migrations/20261002T1559Z_ingestion_dispatch_batches.sql)
- [migrations/20261013T1237Z_queue_snapshot_freshness.sql](migrations/20261013T1237Z_queue_snapshot_freshness.sql)
- [scripts/load.py](scripts/load.py)
- [scripts/load_report.py](scripts/load_report.py)
- [scripts/load_scenarios.py](scripts/load_scenarios.py)
- [scripts/load_stack.py](scripts/load_stack.py)
- [scripts/test_load.py](scripts/test_load.py)

</details>



### Purpose and Scope
This section covers the background worker role and orchestration layer within Quivr (`internal/orchestration/temporal`), detailing Temporal workflows, ingestion batches, dispatcher mechanisms, connector polling, work queue management, live versus bulk queue separation, and backlog metrics (`[internal/orchestration/temporal/ingestion.go:1-88]()`).

---

### 1. Worker Role and Temporal Architecture
The background worker process (`quivr worker`) initializes a Temporal client connection and registers workflow and activity definitions across multiple dedicated task queues (`[internal/orchestration/temporal/ingestion.go:80-168]`). 

The primary orchestration entrypoint is `Start`, which spins up worker instances for each configured queue class (`live` and `bulk`), applying concurrency caps, graceful shutdown timeouts, and activity interceptors (`[internal/orchestration/temporal/ingestion.go:95-138]()`).

```mermaid
graph TD
    sub5[""Temporal Client (client.Client)""] --> sub6[""Worker Pool (worker.Worker)""]
    sub6 --> sub7[""Task Queue Routing (queueClass)""]
    sub7 --> sub8[""Core Workflow Registration (registerCore)""]
    sub8 --> sub9[""Ingestion Batch Workflow (ingestionBatchWorkflow)""]
    sub8 --> sub10[""Rebuild Workflow (registerRebuild)""]
    sub8 --> sub11[""Connector Polling (registerConnectors)""]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping the worker orchestration bootstrap.*

Sources: `[internal/orchestration/temporal/ingestion.go:80-168]()`

#### The Pinner Interface
To ensure multi-step workflows evaluate plugins against the exact Pipeline Plan active when work was initiated, the orchestration layer relies on the `Pinner` interface (`[internal/orchestration/temporal/ingestion.go:58-65]()`). 
- `Pin(ctx, kind, org, id)`: Binds the context to the original plan version (`[internal/orchestration/temporal/ingestion.go:61]()`).
- `Release(ctx, kind, org, id)`: Cleans up finished items so stale plugin registrations can drain (`[internal/orchestration/temporal/ingestion.go:64]()`).

Sources: `[internal/orchestration/temporal/ingestion.go:58-79]()`

---

### 2. Ingestion Batches and Workflow Execution
Ingestion workloads are orchestrated using batched Temporal workflows (`ingestionBatch` defined in `[internal/orchestration/temporal/ingestion_batches.go:19-63]()`). Rather than executing individual single-item activities for every record submission, receipts are gathered into batches (`content.DispatchBatch`), processing up to 16 concurrent receipt items per worker activity slice (`[internal/orchestration/temporal/ingestion_batches.go:22-145]()`).

```mermaid
graph TD
    sub12[""Dispatch Batch (content.DispatchBatch)""] --> sub13[""ingestionBatch (Workflow)""]
    sub13 --> sub14[""ingestionBatchActivity (Activity)""]
    sub14 --> sub15[""processBatchedReceipt""]
    sub15 --> sub16[""workqueue.Track (QueueTracker)""]
    sub16 --> sub17[""ingestionBatchReleaseActivity (Release)""]
```
*Diagram 2: Data flow for batched receipt processing and tracking.*

Sources: `[internal/orchestration/temporal/ingestion_batches.go:19-158]`, `[internal/adapters/postgres/queues.go:66-129]()`

#### Heartbeating and Failure Isolation
Activities employ periodic heartbeating (`stepHeartbeatTimeout`) to detect worker stalls or dropped tasks (`[internal/orchestration/temporal/ingestion_batches.go:76-105]()`). If a receipt processing step encounters normalization prerequisites (`content.ErrNormalizationPending`), it triggers normalization rounds up to `maxNormalizationRounds` before throwing a non-retryable application error (`[internal/orchestration/temporal/ingestion.go:45-48]`, `[internal/orchestration/temporal/ingestion_batches.go:172-187]()`).

Sources: `[internal/orchestration/temporal/ingestion_batches.go:67-187]()`, `[internal/orchestration/temporal/ingestion.go:33-54]()`

---

### 3. Work Queues, Live vs. Bulk Backlogs, and Metrics
Quivr separates work into **live** (interactive, low-latency) and **bulk** (background migration, backfill, and bulk ingestion) queues (`[internal/adapters/postgres/queue_snapshots.go:95-122]()`). 

The `QueueSnapshots` struct calculates and caches backlog status, reducing heavy table scans by utilizing atomic materialized observation snapshots (`[internal/adapters/postgres/queue_snapshots.go:13-70]()`).

| Queue Class | Purpose | Concurrency / Scaling Signal |
| :--- | :--- | :--- |
| `live` | Real-time user submissions and high-priority api traffic | Low latency, bounded worker task size (`[internal/adapters/postgres/queue_snapshots.go:95-122]()`) |
| `bulk` | Bulk imports, historical backfills, quarantine reprocesses | High throughput, utilizes remaining cluster headroom (`[internal/adapters/postgres/queue_snapshots.go:95-122]()`) |

Sources: `[internal/adapters/postgres/queue_snapshots.go:13-122]()`

#### Lease Management via QueueTracker
Document processing attempts are governed by the `QueueTracker` struct (`[internal/adapters/postgres/queues.go:22-25]()`), which acquires a durable row-level lease token in `queue_document_attempts` (`[internal/adapters/postgres/queues.go:154-163]()`). A background ticker periodically renews active leases to prevent dead worker lockups while ensuring competing workers do not pick up duplicate records (`[internal/adapters/postgres/queues.go:90-114]()`).

```mermaid
graph TD
    sub18[""QueueTracker.Track""] --> sub19[""QueueTracker.canonicalDocumentID""]
    sub19 --> sub20[""QueueTracker.claim (Insert Attempt Token)""]
    sub20 --> sub21[""Background Lease Renewal Ticker""]
    sub21 --> sub22[""QueueTracker.release (Delete Attempt Token)""]
```
*Diagram 3: Code entity workflow for durable document lease tracking.*

Sources: `[internal/adapters/postgres/queues.go:66-187]()`

---

# Page: Content Pipeline

# Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/quivr-v2-flow-animated.svg](docs/assets/quivr-v2-flow-animated.svg)
- [docs/assets/quivr-v2-plugins-animated.svg](docs/assets/quivr-v2-plugins-animated.svg)
- [internal/adapters/postgres/content_test.go](internal/adapters/postgres/content_test.go)
- [internal/adapters/postgres/embeddings_test.go](internal/adapters/postgres/embeddings_test.go)
- [internal/connectors/push_test.go](internal/connectors/push_test.go)
- [internal/content/content.go](internal/content/content.go)
- [internal/content/content_test.go](internal/content/content_test.go)
- [internal/content/embeddings.go](internal/content/embeddings.go)
- [internal/operations/operations.go](internal/operations/operations.go)
- [internal/operations/operations_test.go](internal/operations/operations_test.go)
- [internal/processing/enrichment.go](internal/processing/enrichment.go)
- [internal/processing/enrichment_test.go](internal/processing/enrichment_test.go)
- [internal/processing/fill_test.go](internal/processing/fill_test.go)
- [internal/processing/plugin.go](internal/processing/plugin.go)
- [internal/processing/processing.go](internal/processing/processing.go)
- [internal/retrieval/retrieval.go](internal/retrieval/retrieval.go)
- [internal/transport/httpapi/batch_test.go](internal/transport/httpapi/batch_test.go)
- [internal/transport/httpapi/catalog.go](internal/transport/httpapi/catalog.go)
- [internal/transport/httpapi/catalog_test.go](internal/transport/httpapi/catalog_test.go)
- [internal/transport/httpapi/content.go](internal/transport/httpapi/content.go)
- [internal/transport/httpapi/content_mapping.go](internal/transport/httpapi/content_mapping.go)
- [internal/transport/httpapi/matches.go](internal/transport/httpapi/matches.go)
- [internal/transport/httpapi/matches_test.go](internal/transport/httpapi/matches_test.go)
- [internal/transport/httpapi/operations.go](internal/transport/httpapi/operations.go)
- [internal/transport/httpapi/operations_test.go](internal/transport/httpapi/operations_test.go)
- [internal/transport/httpapi/search.go](internal/transport/httpapi/search.go)
- [internal/transport/httpapi/uploads_test.go](internal/transport/httpapi/uploads_test.go)
- [internal/transport/httpapi/webhooks_test.go](internal/transport/httpapi/webhooks_test.go)
- [scripts/operation_control.py](scripts/operation_control.py)
- [tests/acceptance/ingestion_test.go](tests/acceptance/ingestion_test.go)

</details>



## Purpose and Scope

The Content Pipeline subsystem within Quivr 2 provides the core Go architecture for continuous content ingestion, normalization, segmentation, embedding generation, projection routing, and serving [internal/content/content.go:1-2]() [internal/processing/processing.go:1-3]() [internal/retrieval/retrieval.go:1-2](). The engine decouples durable acceptance from derived enrichment, ensuring immutable version publication and idempotent state transitions across distributed workers.

This page serves as a high-level parent overview of the ingest→normalize→segment→embed→project→serve lifecycle and generation routing. For detailed technical specifications, consult the child pages:
- For record version commitments, blob S3 adapters, normalization, and idempotency, see [Ingestion and Normalization](#3.1).
- For internal processing enrichment, embedding stores, derivation identity, and TEI paths, see [Segmentation, Embeddings and Enrichment](#3.2).
- For connector services, acquisition loops, archive imports, and push sources, see [Connectors](#3.3).
- For keyword and described alerts, matching engines, and delivery stores, see [Alerts and Monitoring Engine](#3.4).

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Raw Document / Payload"]
    end
    subgraph Code_Entity_Space
        B["content.Service.Accept"] --> C["content.BlobSource"]
        C --> D["processing.Service.Enrich"]
        D --> E["processing.PluginDeriver.SegmentAndEmbed"]
        E --> F["retrieval.Projection.Publish"]
    end
    A --> B
```
Sources: [internal/content/content.go:42-132](), [internal/processing/processing.go:26-45](), [internal/retrieval/retrieval.go:157-163]()

## Pipeline Architecture and Flow

The content pipeline operates as a sequence of discrete transformation phases managed under strict engine ownership:
1. **Ingestion**: Raw commands or blobs are accepted via `content.Service.Accept`, validating idempotency keys and generating immutable receipts [internal/content/content.go:42-132]().
2. **Normalization**: Blob references are verified against object storage adapters and mapped to canonical text structures [internal/content/content.go:48-60]().
3. **Segmentation**: Text parts are sliced into discrete segments via pinned ingestion plugins [internal/processing/plugin.go:16-23]().
4. **Embeddings & Enrichment**: Vectors are derived per space using registered models (e.g., TEI or hosted embedders) and stored durably [internal/processing/enrichment.go:13-15](), [internal/content/embeddings.go:89-109]().
5. **Projection & Serving**: Segments and embeddings are published into vector store projections (`retrieval.Projection`) mapped by generations and routing policies [internal/retrieval/retrieval.go:157-163]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Corpus Generation & Routing Context"]
    end
    subgraph Code_Entity_Space
        B["content.Generation"] --> C["content.GenerationRouter"]
        C --> D["processing.Service.route"]
        D --> E["retrieval.Routing"]
    end
    A --> B
```
Sources: [internal/content/embeddings.go:15-47](), [internal/processing/processing.go:47-50](), [internal/retrieval/retrieval.go:153-156]()

## Summary of Child Pages

| Child Page | Topics Covered | Key Classes / Files |
| :--- | :--- | :--- |
| **[Ingestion and Normalization](#3.1)** | Record and version commits, blob S3 adapters, normalization rules, idempotency keys, and quarantine handling. | `content.Service`, `content.Command`, `content.Receipt` [internal/content/content.go]() |
| **[Segmentation, Embeddings and Enrichment](#3.2)** | Enrichment workers, embedding repositories, derivation identity, packed files, compaction, and TEI integrations. | `processing.Service`, `content.EmbeddingRepository`, `PluginDeriver` [internal/processing/processing.go](), [internal/content/embeddings.go]() |
| **[Connectors](#3.3)** | Connector service implementations, polling acquisition loops, archive imports with backpressure, and RSS/X/M365 plugins. | `connectors` package |
| **[Alerts and Monitoring Engine](#3.4)** | Keyword and rule matching engines, batch processing, match committers, and delivery evaluation stores. | Alerts engine components |

Sources: [internal/content/content.go:1-176](), [internal/processing/processing.go:1-46](), [internal/content/embeddings.go:1-124](), [internal/retrieval/retrieval.go:1-177]()

---

# Page: Ingestion and Normalization

# Ingestion and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/pluginhttp/ingestion_pages_test.go](internal/adapters/pluginhttp/ingestion_pages_test.go)
- [internal/adapters/postgres/archive_acquisition_test.go](internal/adapters/postgres/archive_acquisition_test.go)
- [internal/adapters/postgres/first_revision.go](internal/adapters/postgres/first_revision.go)
- [internal/adapters/postgres/ingestion_page_sweep.go](internal/adapters/postgres/ingestion_page_sweep.go)
- [internal/adapters/postgres/ingestion_pages.go](internal/adapters/postgres/ingestion_pages.go)
- [internal/adapters/postgres/ingestion_pages_test.go](internal/adapters/postgres/ingestion_pages_test.go)
- [internal/adapters/postgres/metadata.go](internal/adapters/postgres/metadata.go)
- [internal/adapters/postgres/metadata_catalog_index_test.go](internal/adapters/postgres/metadata_catalog_index_test.go)
- [internal/adapters/postgres/metadata_test.go](internal/adapters/postgres/metadata_test.go)
- [internal/adapters/postgres/submissions.go](internal/adapters/postgres/submissions.go)
- [internal/adapters/postgres/uploads.go](internal/adapters/postgres/uploads.go)
- [internal/adapters/postgres/uploads_test.go](internal/adapters/postgres/uploads_test.go)
- [internal/adapters/s3/uploads.go](internal/adapters/s3/uploads.go)
- [internal/adapters/s3/uploads_test.go](internal/adapters/s3/uploads_test.go)
- [internal/content/ingestion_pages.go](internal/content/ingestion_pages.go)
- [internal/normalization/normalization.go](internal/normalization/normalization.go)
- [internal/normalization/normalization_test.go](internal/normalization/normalization_test.go)
- [internal/plugins/call/call.go](internal/plugins/call/call.go)
- [internal/plugins/call/call_test.go](internal/plugins/call/call_test.go)
- [internal/plugins/connector.go](internal/plugins/connector.go)
- [internal/processing/ingestion_page_sweep.go](internal/processing/ingestion_page_sweep.go)
- [internal/processing/ingestion_pages.go](internal/processing/ingestion_pages.go)
- [internal/processing/ingestion_pages_test.go](internal/processing/ingestion_pages_test.go)
- [internal/uploads/service_test.go](internal/uploads/service_test.go)
- [internal/uploads/uploads.go](internal/uploads/uploads.go)
- [plugins/object-storage-archive/archive_test.go](plugins/object-storage-archive/archive_test.go)
- [plugins/object-storage-archive/connector.go](plugins/object-storage-archive/connector.go)
- [tests/acceptance/archive_source_test.go](tests/acceptance/archive_source_test.go)
- [tests/acceptance/hosted_embedding_test.go](tests/acceptance/hosted_embedding_test.go)
- [tests/acceptance/rebuild_test.go](tests/acceptance/rebuild_test.go)

</details>



## Purpose and Scope
This page details the ingestion and normalization subsystem in Quivr 2. This subsystem governs how raw content submissions, files, and binary assets enter the engine. It manages presigned object storage uploads, blob deduplication, transaction-safe record/version creation (`SubmissionStore`), external normalizer plugin execution (`normalization.Service`), paged ingestion flows, rich metadata storage, idempotency safeguards, and quarantine handling for corrupted or failed versions.

---

## 1. Upload Lifecycle and Blob Adapter
The upload subsystem separates metadata registration from byte transfer using presigned URLs. Clients request an upload session via `uploads.Service`, which issues a presigned capabilities token backed by the object storage adapter (`internal/adapters/s3`).

### Key Classes and Functions
- `uploads.Service`: Implements upload validation, token generation, and the state machine (`Create`, `Grant`, `Confirm`) [internal/uploads/uploads.go:92-104]().
- `uploads.Request`: Bounds client expectations for size, SHA-256 checksum, media type, and key [internal/uploads/uploads.go:34-40]().
- `store.Store` (`internal/adapters/s3`): Implements `PresignPut`, `Verify`, and `PresignGet` using the AWS SDK for Go v2 [internal/adapters/s3/uploads.go:23-117]().

```mermaid
graph TD
    Client["Client"] -->|"POST /v0/uploads"| UploadService["uploads.Service"]
    UploadService -->|"Store.Create"| UploadStore["postgres.UploadStore"]
    UploadService -->|"PresignPut"| S3Adapter["s3.Store"]
    S3Adapter -->|"Presigned URL"| Client
    Client -->|"PUT (Binary Stream)"| ObjectStore["S3 Object Store"]
    Client -->|"POST /v0/uploads/{id}/confirm"| UploadService
    UploadService -->|"Verify"| S3Adapter
    S3Adapter -->|"HeadObject / GetObject"| ObjectStore
    UploadService -->|"SaveBlob / SetState"| UploadStore
```
*Sources: [internal/uploads/uploads.go:128-202](), [internal/adapters/s3/uploads.go:23-102]()*

---

## 2. Record and Version Commit
Once bytes reside in object storage or arrive inline, submissions pass to `SubmissionStore.Accept` [internal/adapters/postgres/submissions.go:50-58](). The engine uses optimized transactional paths (`acceptFirstRevision`) to reserve records, write ingestion receipts, compute content digests, and populate routing tables [internal/adapters/postgres/first_revision.go:13-77]().

### Transaction Discipline and Slots
- **Digest Slots**: Content deduplication uses `digestSlot` to map identical SHA-256 hashes to existing or new Version slots depending on reversal/desired position rules [internal/adapters/postgres/submissions.go:32-48]().
- **Outbox Pattern**: Successful commits emit events to `ingestion_outbox` or `bulk_ingestion_outbox` for asynchronous background orchestration [internal/adapters/postgres/first_revision.go:41-46]().

```mermaid
graph TD
    API["httpapi.IngestHandler"] -->|Call| SubStore["postgres.SubmissionStore.Accept"]
    SubStore -->|Retry Wrapper| Retry["retryJournalWrite"]
    Retry -->|Begin Tx & Lock| AcceptFirst["postgres.acceptFirstRevision"]
    AcceptFirst -->|Insert Record| RecordsTable["records"]
    AcceptFirst -->|Insert Revision| RevisionsTable["accepted_revisions"]
    AcceptFirst -->|Insert Receipt| ReceiptsTable["ingestion_receipts"]
    AcceptFirst -->|Insert Outbox| OutboxTable["ingestion_outbox"]
    AcceptFirst -->|Commit Tx| Commit["pgx.Tx.Commit"]
```
*Sources: [internal/adapters/postgres/submissions.go:50-163](), [internal/adapters/postgres/first_revision.go:13-77]()*

---

## 3. Normalization Pipeline
Between acceptance and vector segmentation, accepted routed blobs undergo normalization via `normalization.Service` [internal/normalization/normalization.go:89-100](). The service executes the pinned normalizer plugin, validates manifest outputs, and records durable invocation outcomes.

### Error Classification and Retry Budgets
- **Timeouts**: Bounded by `TimeoutCap` (matching `plugins.NormalizerTimeoutCap`) [internal/normalization/normalization.go:35]().
- **Attempts**: Bounded by `MaxAttemptsCap` (default max attempts = 5) [internal/normalization/normalization.go:36-39]().
- **Quarantine**: Terminal errors, invalid output schemas, or exhausted retry budgets result in a failed outcome, leading publication to quarantine the version [internal/normalization/normalization.go:11-13]().

```mermaid
graph TD
    NormService["normalization.Service"] -->|Check Materialized Work| Materialization["content.Service.Materialization"]
    NormService -->|Resolve Pinned Normalizer| Router["plugins.Router"]
    NormService -->|Invoke Plugin| NormalizerPlugin["plugins.Plugin.Normalize"]
    NormalizerPlugin -->|Success| SaveNormalized["Store.SaveNormalized"]
    NormalizerPlugin -->|Retryable Error / Timeout| CountAttempt["Store.CountAttempt"]
    CountAttempt -->|Budget Exceeded| Quarantine["Quarantine Version"]
```
*Sources: [internal/normalization/normalization.go:145-200]()*

---

## 4. Metadata and Paged Ingestion
Metadata and structured properties are stored via `RecordStore.SaveProjectionMetadata` [internal/adapters/postgres/metadata.go:12-47]() and queried via dynamic JSONB filters in catalog queries [internal/adapters/postgres/metadata.go:51-131]().

### Paged Ingestion Support
For large payloads that exceed single-call limits, `processing.PluginDeriver` coordinates with `content.IngestionPageStore` to process content page-by-page [internal/processing/ingestion_pages.go:12-91]():
- Checkpoints cursors across restarts.
- Sweeps incomplete page states via `IngestionPageSweeper` [internal/processing/ingestion_page_sweep.go]() [internal/adapters/postgres/ingestion_page_sweep.go]().

```mermaid
graph TD
    Deriver["processing.PluginDeriver"] -->|Check Paged Flag| PagedCheck["descriptor.Paged"]
    PagedCheck -->|True| CheckStore["content.IngestionPageStore"]
    CheckStore -->|Get Page / Save Page| PageTable["ingestion_pages"]
    PageTable -->|Cursor Iteration| PagedPlugin["PagedIngestionPlugin.SegmentAndEmbedPage"]
    PagedPlugin -->|Combined Segments| EmbeddingStore["embedding_files"]
```
*Sources: [internal/processing/ingestion_pages.go:12-91](), [internal/adapters/postgres/ingestion_pages_test.go]()*

---

## 5. Idempotency and Quarantine Discipline
- **Idempotency Keys**: Requests include an idempotency key mapped against `ingestion_receipts`. Replays of identical requests return previously minted receipts without duplicating records [internal/adapters/postgres/submissions.go:109-125](). Conflicting requests with differing payloads return `publicerr.IdempotencyConflict` [internal/uploads/uploads.go:22]().
- **Quarantine**: Versions failing normalization or validation rules are isolated in quarantine stores, preventing malformed content from polluting search projections while allowing administrative re-processing via `Renormalize` [internal/normalization/normalization.go:141-143]().

```mermaid
graph TD
    Inbound["Inbound Request"] --> CheckReceipt["Query ingestion_receipts"]
    CheckReceipt -->|Match Found & Identical| ReplayReceipt["Return Stored Receipt"]
    CheckReceipt -->|Match Found & Different| Conflict["Return IdempotencyConflict"]
    CheckReceipt -->|No Match| ProceedAccept["Proceed to Record Acceptance"]
```
*Sources: [internal/adapters/postgres/submissions.go:109-125](), [internal/uploads/uploads.go:22]()*

---

# Page: Segmentation, Embeddings and Enrichment

# Segmentation, Embeddings and Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/backfill.go](internal/adapters/postgres/backfill.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/embeddings_test.go](internal/adapters/postgres/embeddings_test.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/promote.go](internal/adapters/postgres/promote.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/adapters/postgres/spaces.go](internal/adapters/postgres/spaces.go)
- [internal/adapters/postgres/subscription_vectors.go](internal/adapters/postgres/subscription_vectors.go)
- [internal/adapters/postgres/versions.go](internal/adapters/postgres/versions.go)
- [internal/content/embeddings.go](internal/content/embeddings.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)
- [internal/processing/enrichment.go](internal/processing/enrichment.go)
- [internal/processing/enrichment_test.go](internal/processing/enrichment_test.go)
- [internal/processing/fill_test.go](internal/processing/fill_test.go)
- [internal/processing/plugin.go](internal/processing/plugin.go)
- [internal/processing/processing.go](internal/processing/processing.go)
- [internal/retrieval/retrieval.go](internal/retrieval/retrieval.go)
- [internal/transport/httpapi/search.go](internal/transport/httpapi/search.go)

</details>



## Purpose and Scope

This section covers the internal processing pipeline that transforms raw content versions into structured segments, generates vector embeddings via plugins, and manages enrichment states within Quivr 2. Specifically, it details `internal/processing` [internal/processing/processing.go:1-46](), the derivation and indexing architecture, embedding stores (`internal/content/embeddings.go`), PostgreSQL persistence adapters (`internal/adapters/postgres/embeddings.go`), derivation identities, packed embedding files, and vector quantization configurations (`content.VectorIndex`).

---

## 1. Processing Engine Architecture and Data Flow

The processing engine is orchestrated by `processing.Service` [internal/processing/processing.go:26-45](), which delegates tokenization, segmentation, and embedding generation to pinned ingestion plugins through `processing.PluginDeriver` [internal/processing/plugin.go:81-89](). The engine itself does not segment or embed text directly.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Ingest[""internal/processing.Service.Enrich""] --> Route[""internal/processing.Service.route""]
    Route --> Deriver[""internal/processing.PluginDeriver""]
    Deriver --> SegmentAPI[""IngestionPlugin.SegmentAndEmbed""]
    SegmentAPI --> Store[""postgres.EmbeddingStore.CommitEnrichment""]
    Store --> Indexer[""postgres.ProjectionStore""]
```
*Sources: [internal/processing/processing.go:26-45](), [internal/processing/plugin.go:81-89](), [internal/processing/enrichment.go:17-48]()*, [internal/adapters/postgres/embeddings.go:1-120]()

When a record version reaches retrieval readiness, `processing.Service.Enrich` [internal/processing/enrichment.go:17-48]() evaluates its routing context and executes the derivation pipeline:

1. **Route Resolution**: `Service.route` [internal/processing/processing.go:87-127]() resolves the corpus generation and verifies plugin ownership.
2. **Segment and Embed**: The pinned plugin's `SegmentAndEmbed` method returns token slices along with high-dimensional float vectors (`PluginSegment`) [internal/processing/plugin.go:16-23]().
3. **Commitment**: Derived artifacts are committed via `EmbeddingRepository.CommitEnrichment` [internal/content/embeddings.go:119]().

Sources: [internal/processing/processing.go:26-127](), [internal/processing/enrichment.go:17-114]()

---

## 2. Derivation Identity and Artifact Stores

Embeddings and segments are tracked via deterministic identifiers generated from normalized content hashes, slice hashes, model inputs, and producer metadata.

```go
func EmbeddingInput(org, corpusID string, v Version, seg Segmentation, p Segment, space VectorSpace, producer string) Embedding {
    return Embedding{
        DerivationID:   StableID("embedding-derivation", org, p.ID, space.ID, p.Derivation.ModelInputSHA256, producer),
        Organization:   org,
        CorpusID:       corpusID,
        VersionID:      v.ID,
        SegmentID:      p.ID,
        PartKey:        p.PartKey,
        SegmentationID: seg.ID,
        Recipe:         seg.Recipe,
        SourceSHA:      p.Derivation.NormalizedSHA256,
        SliceSHA:       Hash([]byte(p.Text)),
        InputSHA:       p.Derivation.ModelInputSHA256,
        InputBytes:     len(p.Derivation.ModelInput),
        SpaceID:        space.ID,
        Producer:       producer,
    }
}
```
*(Excerpt from `internal/content/embeddings.go` [internal/content/embeddings.go:159-161]())*

Each `Embedding` struct [internal/content/embeddings.go:89-109]() encapsulates byte payloads (`Blob`), manifests, file references (`EmbeddingFile`), and ordinals. The `EmbeddingRepository` interface manages state transitions, timeout accounting, and enrichment blocks [internal/content/embeddings.go:110-123]().

Sources: [internal/content/embeddings.go:89-161]()

---

## 3. Quantization, Vector Spaces, and Indexing

Vector spaces are defined by their dimensionality, validation rules, and index quantization tiers (`QuantizationRQ8`, `QuantizationRQ1`, `QuantizationNone`) [internal/content/embeddings.go:15-67]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    VS[""content.VectorSpace""] --> VI[""content.VectorIndex""]
    VI --> Quant[""content.VectorIndex.Validate""]
    Quant --> PS[""postgres.ProjectionStore.BootstrapGeneration""]
    PS --> Align[""postgres.ProjectionStore.AlignDefaultGeneration""]
```
*Sources: [internal/content/embeddings.go:15-87](), [internal/adapters/postgres/searchable.go:21-120]()*, [internal/adapters/postgres/ingestion_promotion.go:1-35]()

Default quantization (`QuantizationRQ8`) compresses full-precision vectors into 8-bit rotational representations while preserving a rescore limit [internal/content/embeddings.go:64-70](). 

The database layer handles multi-space alignments and generation management:
* `ProjectionStore.BootstrapGeneration` [internal/adapters/postgres/searchable.go:21-42]() sets up initial collection spaces.
* `ProjectionStore.AlignDefaultGeneration` [internal/adapters/postgres/searchable.go:68-120]() manages zero-downtime generation cutovers when vector space definitions or ingestion plugins change.

Sources: [internal/content/embeddings.go:15-87](), [internal/adapters/postgres/searchable.go:21-120]()

---

## 4. Enrichment Execution, Timeouts, and Blocks

Enrichment runs asynchronously via worker loops. If a plugin call exceeds deadline limits or fails, the engine tracks failure counts and moves versions into blocked or retrying states.

| State | Transition Trigger | Operational Meaning |
| :--- | :--- | :--- |
| `idle` | Initial / settled | Version awaiting enrichment queue scheduling. |
| `running` | `EnrichmentProgress` [internal/adapters/postgres/embeddings.go:19-24]() | Active generation of embeddings via ingestion plugin. |
| `retrying` | Transient plugin error | Temporary outage or network timeout; backoff applied. |
| `blocked` | `BlockEnrichment` [internal/adapters/postgres/embeddings.go:50-82]() | Terminal failure (e.g., `CodeRebuildRequired`, derivation conflict). |

`EmbeddingStore.BlockEnrichment` records structured diagnostics [internal/adapters/postgres/embeddings.go:50-82]():

```go
func (s EmbeddingStore) BlockEnrichment(ctx context.Context, org, id string, reason content.Diagnostic) error {
    raw, err := json.Marshal(reason)
    if err != nil {
        return err
    }
    // ... handles CodeRebuildRequired by queuing serving projections
    return updatePinnedVersion(ctx, s.Pool, org, id, `UPDATE record_versions SET enrichment_state='blocked',enrichment_error=$3,enrichment_reason=$4 WHERE organization=$1 AND id=$2 AND baseline_ready AND NOT quarantined AND enrichment_state!='idle'`, reason.Code, raw)
}
```
*(Excerpt from `internal/adapters/postgres/embeddings.go` [internal/adapters/postgres/embeddings.go:50-82]())*

Sources: [internal/adapters/postgres/embeddings.go:1-164](), [internal/processing/enrichment.go:1-114]()

---

# Page: Connectors

# Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/guides/archive-import.mdx](docs-site/guides/archive-import.mdx)
- [internal/adapters/pluginhttp/connector.go](internal/adapters/pluginhttp/connector.go)
- [internal/adapters/pluginhttp/connector_test.go](internal/adapters/pluginhttp/connector_test.go)
- [internal/adapters/postgres/connectors.go](internal/adapters/postgres/connectors.go)
- [internal/adapters/postgres/connectors_test.go](internal/adapters/postgres/connectors_test.go)
- [internal/connectors/acquire.go](internal/connectors/acquire.go)
- [internal/connectors/acquire_test.go](internal/connectors/acquire_test.go)
- [internal/connectors/attachments_test.go](internal/connectors/attachments_test.go)
- [internal/connectors/connector.go](internal/connectors/connector.go)
- [internal/connectors/kinds_test.go](internal/connectors/kinds_test.go)
- [internal/connectors/service.go](internal/connectors/service.go)
- [internal/connectors/service_test.go](internal/connectors/service_test.go)
- [internal/connectors/timing.go](internal/connectors/timing.go)
- [internal/transport/httpapi/connectors.go](internal/transport/httpapi/connectors.go)
- [internal/transport/httpapi/connectors_test.go](internal/transport/httpapi/connectors_test.go)
- [internal/workqueue/queue.go](internal/workqueue/queue.go)
- [plugins/hosted-embed/document_batches.go](plugins/hosted-embed/document_batches.go)
- [plugins/object-storage-archive/README.md](plugins/object-storage-archive/README.md)
- [plugins/x-list/README.md](plugins/x-list/README.md)
- [plugins/x-list/quivr-plugin.yaml](plugins/x-list/quivr-plugin.yaml)
- [plugins/x-list/xapi.go](plugins/x-list/xapi.go)
- [plugins/x-list/xlist.go](plugins/x-list/xlist.go)
- [plugins/x-list/xlist_test.go](plugins/x-list/xlist_test.go)
- [scripts/connector_plugin.py](scripts/connector_plugin.py)
- [scripts/measure_archive.py](scripts/measure_archive.py)
- [tests/acceptance/connectors_x_push_test.go](tests/acceptance/connectors_x_push_test.go)
- [tests/acceptance/connectors_x_test.go](tests/acceptance/connectors_x_test.go)

</details>



## Overview and Scope

The Connector subsystem is responsible for discovering, fetching, and ingesting external content streams into Quivr corpora. It bridges external data sources (such as object storage archives, RSS feeds, social media platforms, and mail servers) with the engine's internal ingestion pipeline via a pluggable connector architecture. 

The scope of this subsystem includes:
- **Connector Service Management**: CRUD operations for connector instances, configuration validation, lifecycle states (enabled, disabled, paused), and credential management (`internal/connectors/service.go:123-134]`).
- **Acquisition Engine**: Scheduled execution loops, pagination control, timing metrics, and backpressure monitoring (`internal/connectors/acquire.go:161-179]`).
- **Attachment Handling**: Blob upload grants, checksum verifications, and size budgeting (`internal/connectors/acquire.go:41-46]`, `internal/connectors/acquire.go:54-60]`).
- **Push and Pull Modes**: Support for polling sources and webhook-driven push sources with rate limiting and signature verification (`internal/adapters/postgres/connectors.go:28-35]`).

Sources: `internal/connectors/acquire.go:1-179]`, `internal/connectors/service.go:123-134]`

---

## Connector Service, Instances, and Kinds

The connector service layer manages persistent connector definitions, organization-scoped access control, and credential isolation.

### Core Data Structures
- **`Instance`**: Represents a configured connector instance, including its associated corpus, source namespace, kind, raw configuration JSON, scheduling intervals, and health status (`internal/connectors/service.go:35-55]`).
- **`Store`**: Interface defining persistence operations for connector metadata, credential deposits, and schedule leases (`internal/connectors/service.go:105-121]`).
- **`ConnectorStore`**: PostgreSQL implementation managing atomic database transactions, advisory locks, and health re-evaluations (`internal/adapters/postgres/connectors.go:22-26]`).

### Instance Lifecycle and Health Evaluation
Connector instances track health states (`health_state`) and emit change events (`connector.health_changed`) when their status transitions. Health evaluation inspects credentials expiration, consecutive acquisition failures, and silence duration thresholds (`internal/adapters/postgres/connectors.go:116-152]`).

```mermaid
graph TD
    subgraph "Service Layer"
    A["connectors.Service"] --> B["connectors.Store"]
    end
    subgraph "Persistence Layer"
    B --> C["postgres.ConnectorStore"]
    C --> D["connector_instances"]
    C --> E["connector_credentials"]
    end
    subgraph "Evaluation"
    C --> F["connectors.Evaluate"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Connector instance metadata and health evaluation architecture.*

Sources: `internal/connectors/service.go:35-121]`, `internal/adapters/postgres/connectors.go:22-152]`

---

## Acquisition Loop, Timing, and Backpressure

The acquisition loop is executed by background workers via `Acquirer.Run()` [internal/connectors/acquire.go:161-179] using leased run sequences.

### Acquisition Lifecycle and Timing
Each acquisition run fetches a bounded number of pages (`DefaultMaxPages = 10`) [internal/connectors/acquire.go:35-36] and submits items through the internal ingestion engine. Execution timing is measured across specific stages (`grant`, `upload`, `verify`, `accept`, `receipt`, `describe`) using `pageTimings` [internal/connectors/timing.go:23-28].

```mermaid
graph TD
    subgraph "Acquisition Engine"
    X["connectors.Acquirer.Run"] --> Y["connectors.Acquirer.beginPoll"]
    Y --> Z["connector.Fetch"]
    Z --> W["connectors.Acquirer.measure"]
    W --> V["Ingestor.TrustedAccept"]
    V --> U["RunStore.CommitCheckpoint"]
    end

    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:2px
    style Z fill:none,stroke:#000,stroke-width:2px
    style W fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
    style U fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Execution flow of a single acquisition run page.*

### Backpressure and Queue Watermarks
Bulk ingestion connectors respect queue backpressure. When the number of waiting items in the work queue exceeds `DefaultMaxBulkIngestionWaiting` (1,000 items) [internal/workqueue/queue.go:13-15], acquisition fetching defers to prevent worker exhaustion.

Sources: `internal/connectors/acquire.go:32-53]`, `internal/connectors/timing.go:23-54]`, `internal/workqueue/queue.go:13-16]`

---

## Attachments and Blob Grants

Connectors can reference external binary attachments associated with records. The acquirer coordinates upload sessions to store attachment bytes securely without passing raw binaries through the main API path.

- **Blob Grants (`BlobGrants`)**: Issues upload sessions via `uploads.Service` and verifies storage completion (`internal/connectors/acquire.go:54-60]`).
- **Budgets and Limits**: Individual attachments are bounded by `MaxAttachmentBytes` (25 MiB) [internal/connectors/acquire.go:41-42]. Total run attachments are limited by `DefaultAttachmentBudget` (200 MiB) [internal/connectors/acquire.go:45-46].

```mermaid
graph TD
    subgraph "Attachment Subsystem"
    A["connectors.Acquirer"] -->|"Request Grant"| B["uploads.BlobGrants"]
    B -->|"Return Upload Session"| A
    A -->|"Upload Bytes"| C["Storage Target"]
    A -->|"Confirm Upload"| B
    B -->|"Verify & Return BlobID"| A
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Attachment upload grant and verification lifecycle.*

Sources: `internal/connectors/acquire.go:41-60]`

---

## Archive Import and Backpressure Mechanics

The `object_storage_archive` plugin streams immutable `.tar.gz` and `.zip` archives from S3-compatible object storage [docs-site/guides/archive-import.mdx:6-9]. 

### Key Mechanics
- **Revision Identity and Ordering**: Archives are processed in lexicographic object-key order [docs-site/guides/archive-import.mdx:25-26]. Regular expression patterns extract record keys and source positions [docs-site/guides/archive-import.mdx:48-49].
- **Memory Caching**: A live gzip stream and up to 64 MiB of matching member bytes are cached per page [plugins/object-storage-archive/README.md:16-17]. ZIP files use ranged reads with a 4 MiB directory limit [plugins/object-storage-archive/README.md:109].
- **Backpressure**: Bulk imports defer automatically when queue backlog or pending ingestion receipts exceed watermarks [plugins/object-storage-archive/README.md:88-92].

Sources: `docs-site/guides/archive-import.mdx:6-111]`, `plugins/object-storage-archive/README.md:1-112]`

---

## Push Sources and Receiver Endpoints

Push sources allow external producers to send content updates directly to Quivr via webhooks, bypassing the polling loop.

- **Webhook Routing**: The API exposes instance-specific webhook endpoints resolved through `Service.WebhookURL()` [internal/connectors/service.go:135-143].
- **Push Policies**: Instances define `PushPolicy` configurations including rate limits, burst capacity, and allowed CIDR blocks (`internal/transport/httpapi/connectors.go:27-41]`).

Sources: `internal/connectors/service.go:135-143]`, `internal/transport/httpapi/connectors.go:27-41]`

---

## Built-in Connector Plugins

Quivr includes several first-party connector plugins located in the `plugins/` directory:
- **`rss`**: Feed parsing for RSS and Atom content streams.
- **`x-list`**: Social media list ingestion connector.
- **`m365-mail`**: Microsoft 365 mail synchronization plugin.
- **`object-storage-archive`**: High-performance S3 archive import connector.

Sources: `plugins/object-storage-archive/README.md:1-12]`

---

# Page: Alerts and Monitoring Engine

# Alerts and Monitoring Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/delivery.go](internal/adapters/postgres/delivery.go)
- [internal/adapters/postgres/delivery_batch.go](internal/adapters/postgres/delivery_batch.go)
- [internal/adapters/postgres/eligibility.go](internal/adapters/postgres/eligibility.go)
- [internal/adapters/postgres/evaluation.go](internal/adapters/postgres/evaluation.go)
- [internal/adapters/postgres/evaluation_retirement.go](internal/adapters/postgres/evaluation_retirement.go)
- [internal/adapters/postgres/match_batch.go](internal/adapters/postgres/match_batch.go)
- [internal/adapters/postgres/match_groups_test.go](internal/adapters/postgres/match_groups_test.go)
- [internal/adapters/postgres/monitoring.go](internal/adapters/postgres/monitoring.go)
- [internal/adapters/postgres/quarantine.go](internal/adapters/postgres/quarantine.go)
- [internal/monitoring/batch.go](internal/monitoring/batch.go)
- [internal/monitoring/engine.go](internal/monitoring/engine.go)
- [internal/monitoring/match_committer.go](internal/monitoring/match_committer.go)
- [internal/monitoring/match_committer_test.go](internal/monitoring/match_committer_test.go)
- [internal/monitoring/monitoring.go](internal/monitoring/monitoring.go)
- [internal/monitoring/monitoring_test.go](internal/monitoring/monitoring_test.go)
- [internal/transport/httpapi/monitoring.go](internal/transport/httpapi/monitoring.go)
- [internal/transport/httpapi/monitoring_test.go](internal/transport/httpapi/monitoring_test.go)

</details>



## Purpose and Scope

The Alerts and Monitoring Engine is responsible for real-time continuous evaluation of record streams against user-defined queries and subscriptions. It operates as an event-driven subsystem within Quivr, processing change feed events (`record.retrieval_ready`, `record.enrichment_available`, `record.withdrawn`), matching records against saved query criteria using pluggable evaluators, batching evaluations, committing matches atomically, and managing downstream webhook delivery outboxes. 

This page details the implementation of saved queries, subscription versions, the evaluation dispatch loop (`FanOut`), matching batchers, match committers, delivery leasing, and eligibility/retirement semantics.

---

## 1. Domain Model and Definitions (Keyword and Described Alerts)

Alerts in Quivr are modeled around two primary immutable versioned abstractions: **Saved Queries** and **Subscriptions**. 

- **Saved Queries**: Represent a stable query identity whose definition changes only by publishing a new immutable version. A Saved Query contains corpus scopes, an expression tree, a retrieval profile, and temporal policies [internal/monitoring/monitoring.go:53-74]().
- **Subscriptions**: Separate mutable enabled and deleted state from their immutable versions. Each subscription version binds to a Saved Query version, an installed `Evaluator` plugin, and an optional webhook `DestinationID` [internal/monitoring/monitoring.go:83-116]().

```
+-------------------------------------------------------------------+
                  Domain Model Entities & Relations
+-------------------------------------------------------------------+
| SavedQuery                                                        |
|   - ID, Name, Deleted                                            |
|   - Current: SavedQueryVersion                                    |
|       - Definition (CorpusIDs, Expression, RetrievalProfile)      |
+-------------------------------------------------------------------+
                                   | pins
                                   v
+-------------------------------------------------------------------+
| Subscription                                                      |
|   - ID, Name, Owner, Enabled, Deleted                             |
|   - Current: SubscriptionVersion                                  |
|       - SavedQueryVersionID                                       |
|       - Evaluator (PluginID, Version, Configuration)              |
|       - DestinationID, ActivationPosition                         |
+-------------------------------------------------------------------+
```

Sources: `internal/monitoring/monitoring.go:53-116`

---

## 2. Evaluation Store & Dispatch (`FanOut` and Checkpoints)

The `EvaluationStore` interface manages durable dispatch checkpoints, intent claims, and atomic match commits [internal/monitoring/engine.go:104-135](). 

### Dispatch FanOut
The evaluation loop starts with `FanOut`, which initializes organization checkpoints at the first subscription activation boundary and steps through unvouched change events [internal/adapters/postgres/evaluation.go:39-83]().

```
Title: "Evaluation Dispatch FanOut Data Flow"
graph TD
    A["ChangeFeedEvents"] --> B["EvaluationStore.FanOut()"]
    B --> C["monitoring_checkpoints"]
    C --> D["dispatchStep()"]
    D --> E["evaluation_intents"]
    E --> F["Engine.Step()"]
```
Sources: `internal/adapters/postgres/evaluation.go:39-124`, `internal/monitoring/batch.go:139-156`

`dispatchStep` turns one trigger event into individual `evaluation_intents` for all eligible, enabled subscription versions whose corpus scope matches the record [internal/adapters/postgres/evaluation.go:87-159]().

Sources: `internal/adapters/postgres/evaluation.go:16-159`

---

## 3. Matching Engine and Batching

The `monitoring.Engine` runs evaluation loops with bounded concurrency [internal/monitoring/batch.go:25-44](). Workers poll for due intents using `Store.Claim` and process them using `processIntent` [internal/monitoring/batch.go:143-156]().

### Match Candidate Evaluation
For evaluation intents, the engine loads the target version article, retrieves necessary vector spaces, and invokes the pinned evaluator plugin. Eligible candidates are validated and committed in batches via `CommitMatches` using `matchCandidatesSQL` to ensure single-decision guards under organization journal locks [internal/adapters/postgres/match_batch.go:29-88]().

```
Title: "Natural Language Space to Code Entity Mapping for Matching Engine"
graph TD
    NLP1[""Natural Language: Workers claim intent & load article""] --> CE1[""Code: internal/monitoring/batch.go:Engine.Step()""]
    NLP2[""Natural Language: Evaluator plugin execution""] --> CE2[""Code: internal/monitoring/batch.go:processIntent()""]
    NLP3[""Natural Language: Atomic candidate matching & validation""] --> CE3[""Code: internal/adapters/postgres/match_batch.go:matchCandidatesSQL""]
    CE3 --> CE4[""Code: internal/adapters/postgres/match_batch.go:CommitMatches()""]
```
Sources: `internal/monitoring/batch.go:143-205`, `internal/adapters/postgres/match_batch.go:29-88`

Sources: `internal/monitoring/batch.go:25-205`, `internal/adapters/postgres/match_batch.go:17-88`

---

## 4. Match Committer & Delivery Store

When positive matches are verified, `CommitMatches` writes the match records, inserts notification logs, and queues webhook delivery jobs in `delivery_outbox` [internal/adapters/postgres/match_batch.go:63-160]().

### Delivery Claim and Admission
The `DeliveryStore` leases due outbox rows via `ClaimDeliveries` [internal/adapters/postgres/delivery_batch.go:21-48]() and admits attempts via `Admit` or `AdmitDeliveries` [internal/adapters/postgres/delivery.go:78-145]().

```
Title: "Delivery Outbox and Admission Flow"
graph TD
    A["delivery_outbox"] --> B["DeliveryStore.ClaimDeliveries()"]
    B --> C["DeliveryStore.AdmitDeliveries()"]
    C --> D{{"Canonical Admission Valid?"}}
    D -- Yes --> E["Record Attempt & Deliver Webhook"]
    D -- No --> F["Park Delivery / Exhaust"]
```
Sources: `internal/adapters/postgres/delivery_batch.go:21-48`, `internal/adapters/postgres/delivery.go:78-145`

Sources: `internal/adapters/postgres/delivery.go:18-145`, `internal/adapters/postgres/delivery_batch.go:21-118`

---

## 5. Eligibility, Versioning, and Retirement

Evaluation decisions depend strictly on core version eligibility predicates and journal sequencing.

- **Eligibility**: Defined by `eligibleVersionSQL` and `eligibleVersionPointSQL`, requiring baseline readiness, absence of quarantine, and no matching tombstone or withdrawal [internal/adapters/postgres/eligibility.go:7-24]().
- **Routing**: `routedGenerationSQL` identifies the logical projection generation serving a corpus [internal/adapters/postgres/eligibility.go:29-31]().
- **Retirement**: When an evaluator version is retired, pending or future evaluation intents yield an `evaluator_retired` outcome, freezing further evaluations for that version without invalidating historical matches [internal/adapters/postgres/match_match.go:39-40]().

Sources: `internal/adapters/postgres/eligibility.go:1-40`, `internal/adapters/postgres/match_batch.go:29-61`, `internal/adapters/postgres/evaluation_retire.go`

---

# Page: Search and Retrieval

# Search and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/plugins/write-a-retrieval-plugin.mdx](docs-site/plugins/write-a-retrieval-plugin.mdx)
- [docs-site/run-quivr/search-profiles.mdx](docs-site/run-quivr/search-profiles.mdx)
- [internal/adapters/postgres/embeddings_test.go](internal/adapters/postgres/embeddings_test.go)
- [internal/content/embeddings.go](internal/content/embeddings.go)
- [internal/processing/enrichment.go](internal/processing/enrichment.go)
- [internal/processing/enrichment_test.go](internal/processing/enrichment_test.go)
- [internal/processing/fill_test.go](internal/processing/fill_test.go)
- [internal/processing/plugin.go](internal/processing/plugin.go)
- [internal/processing/processing.go](internal/processing/processing.go)
- [internal/retrieval/retrieval.go](internal/retrieval/retrieval.go)
- [internal/transport/httpapi/search.go](internal/transport/httpapi/search.go)
- [plugins/jev-rerank/README.md](plugins/jev-rerank/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the search and retrieval subsystem in Quivr, encompassing lexical, semantic, and hybrid search strategies, retrieval profiles, faceting, projection rebuilds, and vector indexing adapters. Quivr decouples content ingestion and normalization from search execution, routing queries across generational projections backed by Weaviate and PostgreSQL stores `[internal/retrieval/retrieval.go:1-3]()`, `[internal/transport/httpapi/search.go:78-78]()`.

As a parent page, this document outlines the high-level architecture and sub-topic relationships. For detailed implementation mechanics, refer to the child pages:
- **4.1** [Search Execution and Facets](#4.1) — httpapi search/facets handlers, retrieval plugin invocation, candidate hydration, and profiles.
- **4.2** [Projection Rebuilds and Route Cutover](#4.2) — Rebuilder worker, RebuildStore/OperationStore, validation ledgers, and atomic activation.
- **4.3** [Weaviate Vector Index Adapter](#4.3) — internal/adapters/weaviate projection writes, item mapping, quantization, and purge limits.

---

## 1. Search and Retrieval Architecture Overview

The retrieval subsystem handles user queries by resolving corpus routing, invoking configured retrieval plugins (`core.retrieve`, `jev.rerank`), querying underlying vector and lexical indexes, and hydrating candidates with canonical metadata `[internal/retrieval/retrieval.go:1-3]`, `[internal/transport/httpapi/search.go:78-83]()`.

### Search Pipeline Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserSearchQuery"] --> B["ProfileResolutionAndRouting"]
        B --> C["CandidateRetrievalAndFusion"]
        C --> D["HydrationAndReranking"]
        D --> E["RankedSearchHitsAndFacets"]
    end
    subgraph "CodeEntitySpace"
        F["internal/transport/httpapi/search.go:search"] --> G["internal/retrieval/retrieval.go:Service"]
        G --> H["internal/transport/httpapi/search.go:QueryEncoder"]
        H --> I["internal/adapters/weaviate:Projection"]
        I --> J["internal/content/embeddings.go:VectorIndex"]
    end
    A -.-> F
    B -.-> G
    C -.-> I
    D -.-> H
    E -.-> J
```
Sources: `[internal/transport/httpapi/search.go:18-120]()`, `[internal/retrieval/retrieval.go:1-177]()`, `[internal/content/embeddings.go:1-71]()`

---

## 2. Core Sub-Topics and Child References

### 4.1 Search Execution and Facets

Search requests enter via HTTP API handlers (`[internal/transport/httpapi/search.go:18-18]()`), where request payloads are validated, rate-limited via active search concurrency constraints (`maxConcurrentSearches` bounded at 64), and dispatched to the retrieval service (`[internal/transport/httpapi/search.go:68-78]()`). Queries support multiple modes (lexical, vector, hybrid), search profiles (`default`, `deep`), and source/metadata filters (`[internal/retrieval/retrieval.go:76-103]()`). Retrieval plugins execute iterative rounds, fetching candidates, applying reciprocal rank fusion (RRF) or relative score fusion, and optionally re-ranking candidates using advanced models like Jev (`plugins/jev-rerank/README.md:1-81`).

For detailed implementation of search handlers, retrieval plugin invocation, candidate hydration, facet counting, and profiles, see [Search Execution and Facets](#4.1).

Sources: `[internal/transport/httpapi/search.go:1-155]()`, `[internal/retrieval/retrieval.go:1-177]()`, `[plugins/jev-rerank/README.md:1-80]()`

### 4.2 Projection Rebuilds and Route Cutover

Corpus generation projections organize searchable versions into immutable indices. When vector spaces, tokenization policies, or embedding models change, rebuilder workers execute background rebuild operations using `RebuildStore` and `OperationStore`. Candidates and checkpoints track indexing progress against validation ledgers before an atomic cutover swaps generation routing pointers inside `corpus_projection_routes`. Failed or conflicting projections are safely quarantined without disrupting live query traffic.

For deep technical details on the rebuilder worker, state checkpoints, validation ledgers, and atomic route activation, see [Projection Rebuilds and Route Cutover](#4.2).

Sources: `[internal/processing/processing.go:1-45]()`, `[internal/retrieval/retrieval.go:145-163]()`

### 4.3 Weaviate Vector Index Adapter

The vector index adapter (`internal/adapters/weaviate`) bridges Quivr's projection model with Weaviate's vector database. It manages projection writes, item mapping between Quivr segments and Weaviate objects, vector index configuration, rotational quantization settings (`rq-8`, `rq-1`, `none`), rescore limits, and purge paths `[internal/content/embeddings.go:49-87]()`.

For configuration specifics, projection write pipelines, index quantization tuning, and purge constraints, see [Weaviate Vector Index Adapter](#4.3).

Sources: `[internal/content/embeddings.go:49-87]()`, `[internal/retrieval/retrieval.go:157-163]()`

---

# Page: Search Execution and Facets

# Search Execution and Facets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/plugins/write-a-retrieval-plugin.mdx](docs-site/plugins/write-a-retrieval-plugin.mdx)
- [docs-site/run-quivr/search-profiles.mdx](docs-site/run-quivr/search-profiles.mdx)
- [internal/adapters/postgres/facets.go](internal/adapters/postgres/facets.go)
- [internal/adapters/postgres/facets_test.go](internal/adapters/postgres/facets_test.go)
- [internal/content/facets.go](internal/content/facets.go)
- [internal/retrieval/plugin.go](internal/retrieval/plugin.go)
- [internal/retrieval/plugin_test.go](internal/retrieval/plugin_test.go)
- [internal/transport/httpapi/facets.go](internal/transport/httpapi/facets.go)
- [internal/transport/httpapi/facets_test.go](internal/transport/httpapi/facets_test.go)
- [plugins/jev-rerank/README.md](plugins/jev-rerank/README.md)
- [tests/acceptance/keyword_alerts_test.go](tests/acceptance/keyword_alerts_test.go)
- [tests/acceptance/monitoring_plugin_test.go](tests/acceptance/monitoring_plugin_test.go)

</details>



## Purpose and Scope
This page details the implementation of search execution, candidate retrieval, ranking profiles, and facet aggregation within the Quivr engine. It covers the HTTP API transport layer (`internal/transport/httpapi`), the retrieval plugin subsystem (`internal/retrieval`), vector and lexical candidate handling, search profile resolution (`default` and `deep`), PostgreSQL facet counting (`internal/adapters/postgres`), and third-party or advanced re-ranking integrations such as `jev-rerank`.

---

## 1. HTTP API Search and Facet Handlers

The HTTP transport layer exposes search and facet capabilities via strict OpenAPI-generated handlers. Facet requests are managed concurrently using a semaphore bounded by `maxConcurrentFacets` and guarded by a write deadline (`facetTimeout`) to protect database connection pools from exhaustion under heavy aggregation pressure [internal/transport/httpapi/facets.go:17-21]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["System Operation Space"]
        ClientRequest[""POST /v0/facets request""] --> APIEndpoint[""HTTP Facet Handler""]
    end

    subgraph CodeEntitySpace["Code Entity Implementation"]
        APIEndpoint -->|"calls"| CountFacetsFunc[""httpapi.API.CountFacets()""]
        CountFacetsFunc -->|"acquires semaphore"| FacetGate[""a.facets chan struct{}""]
        FacetGate -->|"delegates to"| ContentSvc[""content.Service.CountFacets()""]
        ContentSvc -->|"routes via"| FacetRoutes[""httpapi.API.facetRoutes()""]
        ContentSvc -->|"reads storage"| PostgresReader[""postgres.RecordStore.CountFacets()""]
    end

    Sources: internal/transport/httpapi/facets.go:17-113, internal/content/facets.go:59-93
```

Incoming facet requests undergo schema validation, field duplicate checking, limit clamping (defaulting to 20 if omitted), and time boundary validations (`accepted_after` and `accepted_before`) [internal/transport/httpapi/facets.go:27-80]().

Sources: `internal/transport/httpapi/facets.go:17-182`, `internal/content/facets.go:59-93`

---

## 2. Retrieval Plugin Invocation and Search Rounds

Retrieval operations are delegated to a pinned `Ranker` plugin. Search execution proceeds in up to three discrete rounds coordinated by `Service.rank()` and `Service.rankProfile()` [internal/retrieval/plugin.go:31-41, 147-151]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Retrieval Life Cycle"]
        SearchStart[""Client initiates search query""] --> Round1[""Round 1: Plugin requests candidates""]
    end

    subgraph CodeEntitySpace["Retrieval Plugin Code Flow"]
        Round1 -->|"calls"| RankerRound[""retrieval.Ranker.Round()""]
        RankerRound -->|"returns requests"| SearchSpaces[""retrieval.Service.searchSpaces()""]
        SearchSpaces -->|"fetches & authorizes"| Projections[""Projection Store / Index""]
        Projections -->|"serves candidates"| Round2[""Round 2+: Plugin receives served candidates""]
        Round2 -->|"returns final hits"| ResultBuilder[""retrieval.Result construction""]
    end

    Sources: internal/retrieval/plugin.go:31-184, internal/retrieval/plugin_test.go:42-82
```

In the first round, the plugin analyzes the query text, corpora, and vector spaces, requesting primitives such as `bm25`, `near_vector`, or `hybrid` [docs-site/plugins/write-a-retrieval-plugin.mdx:13-21](). The engine executes these requests against the underlying indices, validates authorization, strips withdrawn or quarantined records, and returns the filtered items back to the plugin in subsequent rounds [internal/retrieval/plugin.go:142-149]().

Sources: `internal/retrieval/plugin.go:1-184`, `internal/retrieval/plugin_test.go:1-141`, `docs-site/plugins/write-a-retrieval-plugin.mdx:13-137`

---

## 3. Search Profiles and Routing

Quivr supports named search profiles (such as `default` and `deep`) that map short names to fully qualified profile identifiers [docs-site/run-quivr/search-profiles.mdx:9-20](). 

| Profile Full Name | Default Latency Objective | Max Cost Limit | Description |
| :--- | :--- | :--- | :--- |
| `core.retrieve/default` | 500 ms | 0 cents | Standard keyword, semantic, or hybrid search. |
| `core.retrieve/deep` | 3,000 ms | 1 cent | Extended shortlist retrieval with larger depth. |
| `jev.rerank/deep` | 3,000 ms | 1 cent | Re-ranks `core.retrieve/default` candidates using Jev models. |

Deployments configure short-to-full name mappings via `retrieval.profiles` in the engine startup configuration [docs-site/run-quivr/search-profiles.mdx:34-40](). Full names bypass mapping translation and go directly to the designated plugin provider [docs-site/run-quivr/search-profiles.mdx:32]().

Sources: `docs-site/run-quivr/search-profiles.mdx:1-100`, `internal/retrieval/plugin.go:79-132`

---

## 4. Candidate Hydration and Filtering

Before candidates reach the retrieval plugin, the engine executes stringent security and consistency filters:
* **Authorization Filtering**: Verifies that the querying scope possesses read permissions for the target corpus [internal/content/facets.go:72-76]().
* **Withdrawal Fences**: Excludes records marked with `withdrawn=true` [internal/adapters/postgres/facets.go:47-64]().
* **Quarantine Exclusion**: Filters out unready versions or quarantined records (`quarantined=true`, `baseline_ready=false`) [internal/adapters/postgres/facets_test.go:50-57]().

Sources: `internal/retrieval/plugin.go:142-184`, `internal/adapters/postgres/facets.go:47-64`

---

## 5. Facet Counting and PostgreSQL Aggregation

Facet aggregation is handled by `RecordStore.CountFacets()`, which executes a single consolidated SQL statement to aggregate eligible record versions across multiple fields simultaneously [internal/adapters/postgres/facets.go:14-22]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Facet Aggregation Logic"]
        FacetQuery[""Client requests multi-field facets""] --> ValidateQuery[""Validate intervals and types""]
    end

    subgraph CodeEntitySpace["PostgreSQL Adapter Implementation"]
        ValidateQuery -->|"invokes"| CountFacetsMethod[""postgres.RecordStore.CountFacets()""]
        CountFacetsMethod -->|"constructs query"| FacetRows[""postgres.facetRows()""]
        FacetRows -->|"executes query"| DBQuery[""db.Query(ctx, sql, args...)""]
        DBQuery -->|"parses raw bytes"| DecodeFacets[""postgres.decodeFacets()""]
        DecodeFacets -->|"returns buckets"| FacetResult["[]content.Facet"]
    end

    Sources: internal/adapters/postgres/facets.go:14-131, internal/content/facets.go:59-93
```

For `datetime` fields, database values are normalized using `date_trunc()` with supported intervals (`day`, `month`, `year`) transformed into UTC format strings [internal/adapters/postgres/facets.go:89-91, internal/adapters/postgres/facets_test.go:82](). Array fields (`string_array`) utilize `jsonb_array_elements()` to count distinct member occurrences rather than parent documents [internal/adapters/postgres/facets.go:85-88]().

Sources: `internal/adapters/postgres/facets.go:1-131`, `internal/content/facets.go:1-94`, `internal/adapters/postgres/facets_test.go:1-134`

---

## 6. Re-ranking and Advanced Profiles (`jev-rerank`)

The optional `jev.rerank` plugin integrates as an advanced retrieval provider for the `deep` profile [plugins/jev-rerank/README.md:3-6](). 
* **Round 1 Execution**: Dispatches a hybrid search request to `core.retrieve/default` to gather an initial candidate shortlist (configured typically to 30 items) [plugins/jev-rerank/README.md:26-27]().
* **Round 2 Execution**: Scores candidates against explicit untrusted-material rubrics (`answers-query-v1`) using bounded batch requests [plugins/jev-rerank/README.md:28-30]().
* **Caching and Fallback**: Successful pair evaluations are stored in a locked, bounded LRU cache scoped by organization, model, rubric, and normalized query [plugins/jev-rerank/README.md:36-38](). If provider errors or timeouts occur, the plugin gracefully falls back to hybrid ranking orders with an explicit failure reason [plugins/jev-rerank/README.md:47-49]().

Sources: `plugins/jev-rerank/README.md:1-81`

---

# Page: Projection Rebuilds and Route Cutover

# Projection Rebuilds and Route Cutover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/AGENTS.md](internal/adapters/postgres/AGENTS.md)
- [internal/adapters/postgres/activation_order_test.go](internal/adapters/postgres/activation_order_test.go)
- [internal/adapters/postgres/backfill_test.go](internal/adapters/postgres/backfill_test.go)
- [internal/adapters/postgres/corrections_test.go](internal/adapters/postgres/corrections_test.go)
- [internal/adapters/postgres/ingestion_batch_commit_test.go](internal/adapters/postgres/ingestion_batch_commit_test.go)
- [internal/adapters/postgres/ingestion_evaluation_test.go](internal/adapters/postgres/ingestion_evaluation_test.go)
- [internal/adapters/postgres/ingestion_publication_batches.go](internal/adapters/postgres/ingestion_publication_batches.go)
- [internal/adapters/postgres/journal_round_trips_test.go](internal/adapters/postgres/journal_round_trips_test.go)
- [internal/adapters/postgres/normalizations_test.go](internal/adapters/postgres/normalizations_test.go)
- [internal/adapters/postgres/operation_control_test.go](internal/adapters/postgres/operation_control_test.go)
- [internal/adapters/postgres/operations.go](internal/adapters/postgres/operations.go)
- [internal/adapters/postgres/rebuild.go](internal/adapters/postgres/rebuild.go)
- [internal/adapters/postgres/rebuild_test.go](internal/adapters/postgres/rebuild_test.go)
- [internal/adapters/postgres/rebuild_validation.go](internal/adapters/postgres/rebuild_validation.go)
- [internal/adapters/postgres/routing_settings.go](internal/adapters/postgres/routing_settings.go)
- [internal/adapters/postgres/spaces_test.go](internal/adapters/postgres/spaces_test.go)
- [internal/adapters/postgres/withdrawal_disabled_test.go](internal/adapters/postgres/withdrawal_disabled_test.go)
- [internal/retrieval/rebuild.go](internal/retrieval/rebuild.go)
- [internal/retrieval/rebuild_test.go](internal/retrieval/rebuild_test.go)
- [migrations/20261012T1505Z_rebuild_validation.sql](migrations/20261012T1505Z_rebuild_validation.sql)
- [tests/acceptance/corrections_test.go](tests/acceptance/corrections_test.go)

</details>



Projection rebuilds in Quivr provide a robust mechanism to reconstruct corpus search indexes, tokenizations, and vector embeddings from canonical text and stored vector artifacts without downtime. The rebuilder worker manages progress through durable cursors, checks gaps using PostgreSQL-backed validation ledgers, reuses artifacts where possible via the pinned ingestion plugin, and executes an atomic route cutover into `corpus_projection_routes`.

---

## 1. Rebuilder Worker and Control Loop

The `Rebuilder` struct located in `[internal/retrieval/rebuild.go:113-126]()` orchestrates the reconstruction of corpus projections. It interacts with `RebuildStore` for state management, `RebuildContent` for fetching trusted versions, `SpaceDeriver` for segmentation/embedding execution, and `GenerationRouter` for resolving target generation topologies.

The core execution unit is the `Step` method [[internal/retrieval/rebuild.go:139-147]()], which processes bounded pages of work concurrently (bounded by `Concurrency`, defaulting to `DefaultRebuildConcurrency` = 8, capped at `MaxRebuildConcurrency` = 256) [[internal/retrieval/rebuild.go:101-104]().

```mermaid
graph TD
    subgraph "Code Entity Space: Rebuilder Control Loop"
        A["Rebuilder.Step"] --> B["RebuildStore.BeginRebuild"]
        B --> C["RebuildStore.RebuildCandidates"]
        C --> D["SpaceDeriver.Derive / Segment"]
        D --> E["RebuildStore.CoverRebuild"]
        E --> F["RebuildStore.CheckpointRebuild"]
        F --> G["RebuildStore.ActivateRebuild"]
    end
```
*Diagram 1: Rebuilder worker step progression bridging operation states to storage functions.*

Sources: `[internal/retrieval/rebuild.go:17-147]()`

---

## 2. RebuildStore and OperationStore Interfaces

The storage layer split between operations and rebuild execution is implemented via `RebuildStore` [[internal/retrieval/rebuild.go:37-66]()] and `OperationStore` [[internal/adapters/postgres/operations.go:62-71]()]. 

| Function / Method | Role / Responsibility |
| :--- | :--- |
| `BeginRebuild` | Moves a queued `operations.Operation` to `running`, returns target configuration and cursor [[internal/retrieval/rebuild.go:38](), `[internal/adapters/postgres/rebuild.go:40-48]()]. |
| `RebuildCandidates` | Lists current eligible versions missing target projection/vector coverage in stable order [[internal/retrieval/rebuild.go:41-43]()]. |
| `RebuildCandidatesAfter` | Scans forward from an explicit exclusive scan cursor without wrapping [[internal/retrieval/rebuild.go:44-46]()]. |
| `CheckpointRebuild` | Persists a verified exclusive resume position (`after`) below all finished work [[internal/retrieval/rebuild.go:50-52]()]. |
| `CoverRebuild` | Records target coverage for a verified segmentation and artifacts [[internal/retrieval/rebuild.go:53-55]()]. |
| `ActivateRebuild` | Validates coverage, swaps generation routes atomically, and finalizes success [[internal/retrieval/rebuild.go:56-60]()]. |
| `QuarantineRebuild` | Atomically holds terminal per-version failures with bounded diagnostics [[internal/retrieval/rebuild.go:63-65]()]. |

Sources: `[internal/retrieval/rebuild.go:35-66]`, `[internal/adapters/postgres/operations.go:62-71]`, `[internal/adapters/postgres/rebuild.go:40-148]()`

---

## 3. Candidates, Gaps, and Checkpoints

The database-side gap detection uses `rebuildGapSQL` [[internal/adapters/postgres/rebuild.go:26-32]()], which determines if an eligible version lacks projection coverage on the target generation, or if segment vector artifacts from a different routed generation are missing from the target generation's index spaces.

```mermaid
graph TD
    subgraph "Code Entity Space: Gap Detection & Cursors"
        H["RebuildStore.RebuildCandidates"] --> I["postgres.rebuildGapSQL"]
        I --> J{"Missing Projection or Vector Coverage?"}
        J -- Yes --> K["Return RebuildCandidate"]
        J -- No --> L["Advance Scan / Checkpoint"]
        K --> M["RebuildStore.CheckpointRebuild"]
        M --> N["Update operation.rebuild_cursor"]
    end
```
*Diagram 2: Candidate selection and cursor checkpointing flow.*

Sources: `[internal/adapters/postgres/rebuild.go:17-48]`, `[internal/retrieval/rebuild.go:37-52]()`

---

## 4. Validation Ledger and Coverage Reconciliation

During a rebuild, upstream promotions or enrichments may land on the old generation, reopening coverage gaps. The validation ledger (`rebuildValidationCandidates`) ensures that activation checks match gap calculation logic [[internal/adapters/postgres/rebuild.go:21-23]()]. 

When `CoverRebuild` is invoked, it validates that the submitted segmentation matches immutable version blobs and stores chunk/artifact embeddings:
- Divergent segmentations return `content.ErrConflict` [[internal/adapters/postgres/rebuild_test.go:109-113]()].
- Artifact reuse avoids degrading rich vectors to lexical-only states when re-indexing modified corpora [[internal/retrieval/rebuild.go:26-27]()].

Sources: `[internal/adapters/postgres/rebuild.go:17-33]`, `[internal/adapters/postgres/rebuild_test.go:100-164]()`

---

## 5. Atomic Route Cutover

Once all candidates are covered, `ActivateRebuild` performs a final validation pass. If all versions are covered and no synchronization gaps remain, the operation performs an atomic swap in `corpus_projection_routes` [[internal/adapters/postgres/rebuild_test.go:100-106]()]. 

If concurrent promotions or schema changes outrank the target generation, activation yields or fails with `operations.ErrNotRunning` [[internal/retrieval/rebuild.go:56-60](), `[internal/adapters/postgres/rebuild.go:65-79]()].

Sources: `[internal/retrieval/rebuild.go:56-60]`, `[internal/adapters/postgres/rebuild.go:65-118]()`

---

## 6. Cancellation and Quarantine

Operations can be canceled externally or internally via status transitions (`operations.StateCancelRequested`). The rebuilder worker checks cancellation states and finalizes them via `ConfirmCancel` [[internal/retrieval/rebuild.go:107-109](), `[internal/adapters/postgres/rebuild_test.go:62-70]()].

If a version encounters a deterministic, unrecoverable failure (such as `content.ErrIngestionRefused`), `QuarantineRebuild` records the diagnostic reason against that specific version ID without aborting the entire rebuild corpus operation [[internal/retrieval/rebuild.go:63-65](), `[internal/adapters/postgres/rebuild_test.go:131-156]()].

Sources: `[internal/retrieval/rebuild.go:107-109]`, `[internal/adapters/postgres/rebuild.go:142-156]`, `[internal/adapters/postgres/rebuild_test.go:62-70, 131-156]()`

---

# Page: Weaviate Vector Index Adapter

# Weaviate Vector Index Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/eligibility_test.go](internal/adapters/postgres/eligibility_test.go)
- [internal/adapters/postgres/normalizations.go](internal/adapters/postgres/normalizations.go)
- [internal/adapters/postgres/purge.go](internal/adapters/postgres/purge.go)
- [internal/adapters/postgres/purge_test.go](internal/adapters/postgres/purge_test.go)
- [internal/adapters/weaviate/attach_test.go](internal/adapters/weaviate/attach_test.go)
- [internal/adapters/weaviate/item.go](internal/adapters/weaviate/item.go)
- [internal/adapters/weaviate/item_test.go](internal/adapters/weaviate/item_test.go)
- [internal/adapters/weaviate/parity_test.go](internal/adapters/weaviate/parity_test.go)
- [internal/adapters/weaviate/projection.go](internal/adapters/weaviate/projection.go)
- [internal/adapters/weaviate/purge.go](internal/adapters/weaviate/purge.go)
- [internal/adapters/weaviate/purge_limit_test.go](internal/adapters/weaviate/purge_limit_test.go)
- [internal/adapters/weaviate/purge_test.go](internal/adapters/weaviate/purge_test.go)
- [internal/adapters/weaviate/vector_index_test.go](internal/adapters/weaviate/vector_index_test.go)
- [internal/app/purge_config_test.go](internal/app/purge_config_test.go)
- [internal/app/vector_index.go](internal/app/vector_index.go)
- [internal/content/normalized_test.go](internal/content/normalized_test.go)
- [internal/retrieval/purge.go](internal/retrieval/purge.go)
- [internal/retrieval/purge_test.go](internal/retrieval/purge_test.go)
- [scripts/measure_cold_index.py](scripts/measure_cold_index.py)

</details>



## Purpose and Scope

This page details the implementation of the Weaviate Vector Index Adapter located in `internal/adapters/weaviate`. The adapter serves as the primary bridge between Quivr's content pipeline/retrieval engine and the Weaviate vector database. It covers projection writes, item mapping, vector index configuration and quantization (including RQ-8 and RQ-1 compression settings), as well as purge paths, slow-store adaptation limits, and lease accounting.

Sources:
- `internal/adapters/weaviate/projection.go` [internal/adapters/weaviate/projection.go:1-50]()
- `internal/adapters/weaviate/item.go` [internal/adapters/weaviate/item.go:1-57]()

---

## 1. Adapter Architecture and Data Flow

The Weaviate adapter translates logical structures such as `content.Generation`, `content.Segmentation`, and `content.Version` into physical Weaviate collections, object properties, and named HNSW vector spaces. 

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[Content Pipeline / Ingest] -->|Segmentation| B(Quivr Engine)
        B -->|Publish / PublishEmbeddings| C[internal/adapters/weaviate/Store]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C -->|Ensure Schema & Properties| D[internal/adapters/weaviate/item.go]
        C -->|Vector Configuration & Quantization| E[internal/adapters/weaviate/projection.go]
        C -->|Purge & Batch Deletion Limits| F[internal/adapters/weaviate/purge.go]
    end

    subgraph BackingService ["Backing Service"]
        D -->|HTTP /v1/schema & /v1/graphql| W[(Weaviate DB)]
        E -->|PUT /v1/schema/collection| W
        F -->|DELETE /v1/batch/objects| W
    end
```
Sources:
- `internal/adapters/weaviate/projection.go` [internal/adapters/weaviate/projection.go:33-75]()
- `internal/adapters/weaviate/item.go` [internal/adapters/weaviate/item.go:45-57]()

---

## 2. Projection Writes and Item Mapping

Projections are written to collections mapped to specific logical generations (`content.Generation`). The default collection root constant is defined as `InitialCollection = "QuivrTextV4"` [internal/adapters/weaviate/projection.go:27-29]().

### Item Properties and Analyzers
Items mapped via `internal/adapters/weaviate/item.go` support custom keyword analyzers and structured properties. 
- `itemKind` and `recordId` fields are indexed as filterable properties [internal/adapters/weaviate/item.go:45-49]().
- Fields designated with search roles have their text mapped to hashed properties (`k_<hash>`) along with analyzed variants using configurations from `keywords.Analyzer` [internal/adapters/weaviate/item.go:22-57]().

```mermaid
graph TD
    subgraph DataMapping ["Item Mapping & Publishing"]
        V[content.Version] -->|ItemText / Fields| P[PublishItem Properties]
        P -->|Generate Stable UUID| U[uuidOf content.StableID]
        U -->|Check Existing Object| E{Object Found?}
        E -->|Yes & Match| M1[Return Immutable Match]
        E -->|Yes & Mismatch| M2[Return Error Mismatch]
        E -->|No| I[Insert Object via /v1/graphql]
    end
```
Sources:
- `internal/adapters/weaviate/item.go` [internal/adapters/weaviate/item.go:18-149]()

---

## 3. Vector Index Configuration and Quantization

The adapter manages named vectors via `Store.VectorName` [internal/adapters/weaviate/projection.go:64-75](). Depending on whether named spaces are enabled and what index configurations are supplied, it returns either the legacy vector (`semantic_text_v1`) or a derived hashed name combining the space key, quantization type, and rescore limit [internal/adapters/weaviate/projection.go:51-75]().

### Vector Configuration Settings
Vector indexes utilize HNSW graph configurations with selectable distance metrics (`cosine`, `dot`, `l2-squared`) and product/residual quantization options (`RQ-8`, `RQ-1`, or `none`) [internal/adapters/weaviate/projection.go:88-120]().

| Quantization Type | Configuration Property | Bit Depth / Settings |
| :--- | :--- | :--- |
| `content.QuantizationRQ8` | `rq` map | `enabled: true`, `bits: 8`, `rescoreLimit` |
| `content.QuantizationRQ1` | `rq` map | `enabled: true`, `bits: 1`, `rescoreLimit` (if set) |
| `content.QuantizationNone` | `skipDefaultQuantization` | `true` |

```mermaid
graph TD
    subgraph VectorConfigFlow ["Vector Index & Quantization Flow"]
        G[content.Generation] -->|Spaces & VectorIndex| S[spaceIndex lookup]
        S -->|Metric & Index Config| VC[vectorConfig func]
        VC -->|Check Quantization Mode| Q{Quantization Kind?}
        Q -->|RQ-8 / RQ-1| R1[Enable RQ with bits=8/1 and rescoreLimit]
        Q -->|None| R2[Set skipDefaultQuantization = true]
        VC -->|Return Map| WC[Weaviate vectorConfig payload]
    end
```
Sources:
- `internal/adapters/weaviate/projection.go` [internal/adapters/weaviate/projection.go:64-120]()

---

## 4. Purge Paths, Slow-Store Adaptation, and Limits

To prevent memory and storage bloat from abandoned generations and dead record versions, the adapter implements bounded purge mechanisms (`purgeGenerationWindow` in `internal/adapters/weaviate/purge.go`) [internal/adapters/weaviate/purge.go:44-99]().

### Adaptive Batching and Timeout Backoff
The purge pathway dynamically scales its deletion window based on backend performance:
- **Default Batch Size**: `generationPurgeBatch = 256` [internal/adapters/weaviate/purge.go:19-21]()
- **Floor Limit**: `generationPurgeFloor = 16` [internal/adapters/weaviate/purge.go:19-21]()
- **Maximum Selection Limit**: `maximumPurgeSelection = 10000` [internal/adapters/weaviate/purge.go:19-21]()
- **Timeout Handling**: If a network timeout occurs during deletion (`net.Error` timeout), the active batch size is halved (bounded by the floor) to accommodate slower backend performance [internal/adapters/weaviate/purge.go:56-63](). Conversely, successful full-batch deletions increment the batch size [internal/adapters/weaviate/purge.go:60-62]().

```mermaid
graph TD
    subgraph PurgePipeline ["Purge & Slow-Store Adaptation"]
        P[Purger Sweep / ClaimPurges] -->|PurgeGeneration call| W[purgeGenerationWindow]
        W -->|Dry Run / Select IDs| S[selectPurgeIDs]
        S -->|Check Max Limit & Objects| D[deleteWhere /v1/batch/objects]
        D -->|Response Timeout?| T{Timeout Occurred?}
        T -->|Yes| HB[Halve Batch Size down to Floor]
        T -->|No & Full Success| IB[Increment Batch Size up to 256]
    end
```
Sources:
- `internal/adapters/weaviate/purge.go` [internal/adapters/weaviate/purge.go:18-128]()
- `internal/adapters/weaviate/purge_limit_test.go` [internal/adapters/weaviate/purge_limit_test.go:21-67]()

---

## 5. Summary of Key Files and Symbols

- `internal/adapters/weaviate/projection.go`: Defines `Store`, `InitialCollection`, `VectorName()`, `vectorConfig()`, and `ensureVectors()`.
- `internal/adapters/weaviate/item.go`: Defines `ensureItemSchema()`, `ensureProperties()`, `publishItem()`, and item query structures.
- `internal/adapters/weaviate/purge.go`: Defines `purgeGenerationWindow()`, `selectPurgeIDs()`, and adaptive backoff logic.

Sources:
- `internal/adapters/weaviate/projection.go` [internal/adapters/weaviate/projection.go:27-120]()
- `internal/adapters/weaviate/item.go` [internal/adapters/weaviate/item.go:45-149]()
- `internal/adapters/weaviate/purge.go` [internal/adapters/weaviate/purge.go:44-128]()

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/migrations.md](docs/agents/migrations.md)
- [internal/adapters/postgres/catalog_access_test.go](internal/adapters/postgres/catalog_access_test.go)
- [internal/adapters/postgres/catalog_order_test.go](internal/adapters/postgres/catalog_order_test.go)
- [internal/adapters/postgres/compact_coverage.go](internal/adapters/postgres/compact_coverage.go)
- [internal/adapters/postgres/compact_relations.go](internal/adapters/postgres/compact_relations.go)
- [internal/adapters/postgres/compact_relations_test.go](internal/adapters/postgres/compact_relations_test.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/dispatch_test.go](internal/adapters/postgres/dispatch_test.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/preview.go](internal/adapters/postgres/preview.go)
- [internal/adapters/postgres/preview_test.go](internal/adapters/postgres/preview_test.go)
- [internal/adapters/postgres/queue_churn_test.go](internal/adapters/postgres/queue_churn_test.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/records.go](internal/adapters/postgres/records.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)
- [migrations/20261008T0750Z_hot_small_tables.sql](migrations/20261008T0750Z_hot_small_tables.sql)
- [migrations/20261009T0815Z_control_table_statistics.sql](migrations/20261009T0815Z_control_table_statistics.sql)
- [scripts/migration_policy.py](scripts/migration_policy.py)
- [scripts/test_migration_policy.py](scripts/test_migration_policy.py)

</details>



The persistence layer of Quivr is driven by the PostgreSQL adapter package (`internal/adapters/postgres/`), housing nearly two hundred files that manage transactional state, content storage, projection generations, journaling, work queues, and schema migrations. 

The architecture coordinates multiple dedicated stores (`ProjectionStore`, `EmbeddingStore`, `MaterializationStore`, `ServingProjectionStore`, and `IngestionEvaluationStore`) under strict locking disciplines and advisory transaction latches to maintain high concurrency without sacrificing data consistency.

For detailed technical dives into specific persistence subsystems, refer to the child pages:
- [Stores and Transaction Discipline](#5.1) — ProjectionStore, EmbeddingStore, MaterializationStore, ServingProjectionStore, IngestionEvaluationStore; advisory locks, journal fences, generations and routing.
- [Queues and Work Scheduling](#5.2) — queues.go, queue snapshots and freshness, claim/dispatch/timeout accounting, operation counts, parallel queue behaviour, autoscaler signals.
- [Migrations and Schema Maintenance](#5.3) — migrations/ directory conventions, migration policy script, quivr migrate, indexes.go, compaction/purge/prune jobs, upgrade constraints between alpha releases.

---

### Store Architecture and Transaction Control

The persistence layer separates responsibilities across explicit store structs. `ProjectionStore` manages logical generation layouts and route cutovers via `BootstrapGeneration` and `AlignDefaultGeneration` [internal/adapters/postgres/searchable.go:21-68] under the `projectionRoutingLock` advisory fence [internal/adapters/postgres/ingestion_promotion.go:17-23]. `MaterializationStore` records receipt work, batches, and journal sequences [internal/adapters/postgres/content.go:15-32]. `EmbeddingStore` oversees enrichment progress, state tracking, and reconciliation [internal/adapters/postgres/embeddings.go:19-86].

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NS1["Projection Generations & Route Alignment"]
        NS2["Journal Writing & Event Append"]
        NS3["Embedding Enrichment & Vector Coverage"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS1["ProjectionStore.AlignDefaultGeneration internal/adapters/postgres/searchable.go:68"]
        CS2["MaterializationStore.Work internal/adapters/postgres/content.go:16"]
        CS3["EmbeddingStore.EnrichmentProgress internal/adapters/postgres/embeddings.go:19"]
        CS4["lockJournal internal/adapters/postgres/content.go:18"]
    end

    NS1 --> CS1
    NS2 --> CS4
    NS2 --> CS2
    NS3 --> CS3
```
*Figure 5.1: Mapping conceptual persistence operations to PostgreSQL adapter functions.*

Sources: `internal/adapters/postgres/searchable.go:21-68`, `internal/adapters/postgres/embeddings.go:19-86`, `internal/adapters/postgres/content.go:15-32`.

---

### Locking Disciplines and Journal Fences

Writers interact with organization journals using precise locking orders to prevent deadlocks and ensure transactional isolation. The function `lockJournal` acquires shared routing locks and journal mode latches [internal/adapters/postgres/content.go:18-23], while `readJournal` coordinates batching of fence checks and snapshot reads [internal/adapters/postgres/content.go:37-57]. Events are sequentially appended using `appendEventAt` [internal/adapters/postgres/content.go:98-120], integrating queue observations cleanly into transaction commit boundaries.

```mermaid
graph TD
    A[Client Transaction Request] --> B[lockJournal internal/adapters/postgres/content.go:18]
    B --> C[journalBatch internal/adapters/postgres/content.go:25]
    C --> D[readJournal internal/adapters/postgres/content.go:37]
    D --> E[appendEventAt internal/adapters/postgres/content.go:98]
    E --> F[Commit Transaction]
```
*Figure 5.2: Sequence of journal locking and event appending inside write transactions.*

Sources: `internal/adapters/postgres/content.go:18-120`.

---

### Subsystem Overviews and Child Links

#### 5.1 Stores and Transaction Discipline
For details, see [Stores and Transaction Discipline](#5.1). This subsystem covers `ProjectionStore`, `EmbeddingStore`, `MaterializationStore`, `ServingProjectionStore`, and `IngestionEvaluationStore`. It details how advisory locks (`projectionRoutingLock`), journal fences, and generation routing govern atomic state transitions and route cutovers.

Sources: `internal/adapters/postgres/searchable.go:21-120`, `internal/adapters/postgres/embeddings.go:19-145`, `internal/adapters/postgres/content.go:15-57`.

#### 5.2 Queues and Work Scheduling
For details, see [Queues and Work Scheduling](#5.2). This component handles queue snapshots, freshness, claim/dispatch/timeout accounting, operation counts, and parallel queue behaviors that feed into autoscaler signals.

Sources: `internal/adapters/postgres/queue_observations.go:1-114`, `internal/adapters/postgres/dispatch_test.go:22-71`.

#### 5.3 Migrations and Schema Maintenance
For details, see [Migrations and Schema Maintenance](#5.3). This area governs convention scripts in `migrations/`, migration policies, schema upgrades via `quivr migrate`, index maintenance (`indexes.go`), and background compaction/purge/prune tasks.

Sources: `migrations/20261009T0815Z_control_table_statistics.sql:1-1`, `migrations/20261008T0750Z_hot_small_tables.sql:1-1`.

---

# Page: Stores and Transaction Discipline

# Stores and Transaction Discipline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/backfill.go](internal/adapters/postgres/backfill.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/promote.go](internal/adapters/postgres/promote.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/adapters/postgres/space_descriptions.go](internal/adapters/postgres/space_descriptions.go)
- [internal/adapters/postgres/space_descriptions_test.go](internal/adapters/postgres/space_descriptions_test.go)
- [internal/adapters/postgres/spaces.go](internal/adapters/postgres/spaces.go)
- [internal/adapters/postgres/subscription_vectors.go](internal/adapters/postgres/subscription_vectors.go)
- [internal/adapters/postgres/versions.go](internal/adapters/postgres/versions.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)

</details>



## Purpose and Scope
This section details the persistence layer architecture implemented in the PostgreSQL adapter package (`internal/adapters/postgres/`). It covers the primary domain stores—`ProjectionStore`, `EmbeddingStore`, `MaterializationStore`, `ServingProjectionStore`, and `IngestionEvaluationStore`—along with the strict transaction disciplines, advisory locking protocols, journal fences, and logical generation/routing mechanisms that guarantee data consistency and isolation under concurrent ingestion and search workflows.

Sources: `[internal/adapters/postgres/searchable.go:1-42]`, `[internal/adapters/postgres/content.go:1-17]`, `[internal/adapters/postgres/embeddings.go:1-24]`, `[internal/adapters/postgres/serving_projection.go:1-16]`, `[internal/adapters/postgres/ingestion_evaluation.go:1-21]`

---

## Core Store Types and Responsibilities

The PostgreSQL adapter exposes several specialized stores, each responsible for isolating specific transactional domains of the Quivr engine:

*   **`ProjectionStore`**: Manages logical projection generations, vector space mappings, routing alignment (`AlignDefaultGeneration`), and bootstrapping (`BootstrapGeneration`).
*   **`EmbeddingStore`**: Controls version enrichment state transitions (`EnrichmentProgress`, `BlockEnrichment`, `ReconcileServingEnrichment`), handling retries and timeouts for derived vector attributes.
*   **`MaterializationStore`**: Persists receipt work, command states, and canonical content publication records.
*   **`ServingProjectionStore`**: Queues and tracks serving projections for valid record versions, managing plan-pinned routing handoffs.
*   **`IngestionEvaluationStore`**: Coordinates independent model coverage evaluations, preflight checks, and multi-space additions to routed generations without violating primary serving guarantees.

```mermaid
graph TD
    PS["ProjectionStore"] -->|Manages| GEN["Projection Generations & Routing"]
    ES["EmbeddingStore"] -->|Tracks| ENR["Enrichment Progress & State"]
    MS["MaterializationStore"] -->|Persists| REC["Receipts & Canonical Work"]
    SPS["ServingProjectionStore"] -->|Queues| SP["Serving Projections"]
    IES["IngestionEvaluationStore"] -->|Coordinates| EVAL["Evaluation Coverage & Preflight"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Core Store Architecture and Domain Isolation*

Sources: `[internal/adapters/postgres/searchable.go:16-123]`, `[internal/adapters/postgres/embeddings.go:19-54]`, `[internal/adapters/postgres/content.go:15-17]`, `[internal/adapters/postgres/serving_projection.go:75-137]`, `[internal/adapters/postgres/ingestion_evaluation.go:16-24]`

---

## Transaction Discipline and Advisory Locks

To prevent race conditions between concurrent API handlers, background workers, and migration routines, Quivr employs a strict advisory locking and journal-fencing discipline.

### Advisory Lock Constants
Critical sections are guarded by fixed integer advisory locks (`pg_advisory_xact_lock` and `pg_advisory_xact_lock_shared`) to serialize high-risk DDL and routing shifts:
*   `projectionRoutingLock` (`642003`): Serializes route cutovers, activation preflights, and generation updates (`[internal/adapters/postgres/ingestion_promotion.go:15-23]()`).
*   `spacesLock` (`7760001`): Serializes vector space registrations across concurrent API, worker, and migration startup paths (`[internal/adapters/postgres/spaces.go:15-18]()`).
*   `journalModeLock`: Coordinates journal parallelization modes.

### Journal Fences and Batched Writes
Writers must acquire journal synchronization primitives via `readJournal` or `lockJournal` before touching organization-scoped mutable state. The database layer uses `pgx.Batch` structures to combine advisory locking, sequence advancement, and state reads into minimal network round-trips:

```go
func journalBatch(org string) *pgx.Batch {
	batch := &pgx.Batch{}
	batch.Queue(`WITH mode AS MATERIALIZED (SELECT pg_advisory_xact_lock_shared($2))
 SELECT pg_advisory_xact_lock_shared($1) FROM mode`, projectionRoutingLock, journalModeLock)
	batch.Queue(`INSERT INTO organization_journals(organization) SELECT $1 WHERE NOT `+parallelJournalSQL+` ON CONFLICT DO NOTHING`, org)
	batch.Queue(`SELECT last_sequence FROM organization_journals WHERE organization=$1 AND NOT `+parallelJournalSQL+` FOR UPDATE`, org)
	return batch
}
```

```mermaid
graph TD
    Client["WriterClient"] -->|Begin Transaction| Tx["PostgreSQL Transaction"]
    Tx -->|Acquire Lock| Lock["projectionRoutingLock & journalModeLock"]
    Lock -->|Queue Batch| Batch["pgx.Batch Statement Execution"]
    Batch -->|Read Snapshot| Snapshot["Organization Journal Snapshot"]
    Snapshot -->|Commit/Rollback| End["Transaction Settlement"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Natural Language Space to Code Entity Space — Journal Fencing and Locking Protocol*

Sources: `[internal/adapters/postgres/content.go:18-57]`, `[internal/adapters/postgres/ingestion_promotion.go:15-23]`, `[internal/adapters/postgres/spaces.go:15-18]`

---

## Generations, Vector Spaces, and Routing

A logical **Generation** (`content.Generation`) pins retrieval mappings, text projection rules, and vector space configurations. It ensures that inflight operations retain the exact vector space definitions and ingestion routes they started with, even during live migrations or model upgrades.

### Generation Alignment and Bootstrapping
When the engine boots or registers new vector spaces, `ProjectionStore.AlignDefaultGeneration` evaluates whether the active default generation matches the registry's current served and evaluation spaces. If a mismatch is found:
1. It acquires the `projectionRoutingLock` and `spacesLock` (`[internal/adapters/postgres/searchable.go:68-81]()`).
2. Existing unrouted corpora are pinned to the previous generation via `corpus_projection_routes` (`[internal/adapters/postgres/searchable.go:98-106]()`).
3. The previous generation is deactivated, and a new generation is inserted with the updated vector spaces (`[internal/adapters/postgres/searchable.go:107-119]()`).

### Route Cutovers and Space Promotion
Route switches (such as changing the active ingestion plugin or promoting an evaluation space via `BackfillStore.PromoteSpace`) undergo strict preflight validation. The engine measures coverage gaps across all corpora before modifying `vector_spaces` and `projection_generations`:

```go
func (s BackfillStore) PromoteSpace(ctx context.Context, space string, force bool) (backfill.Promotion, error) {
    // Takes projectionRoutingLock and spacesLock, checks gaps, and updates roles.
}
```

```mermaid
graph TD
    API["API / Worker / Migrate"] -->|Calls| Align["ProjectionStore.AlignDefaultGeneration"]
    Align -->|Acquires Locks| L1["projectionRoutingLock (642003)"]
    Align -->|Acquires Locks| L2["spacesLock (7760001)"]
    Align -->|Pins Corpora| CPR["corpus_projection_routes"]
    Align -->|Rotates Active| PG["projection_generations"]
    PG -->|Commits| DB[(PostgreSQL Database)]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Natural Language Space to Code Entity Space — Generation Alignment & Routing Cutover Flow*

Sources: `[internal/adapters/postgres/searchable.go:16-120]`, `[internal/adapters/postgres/promote.go:33-94]`, `[internal/content/searchable.go:122-142]`

---

# Page: Queues and Work Scheduling

# Queues and Work Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/activity.go](internal/adapters/postgres/activity.go)
- [internal/adapters/postgres/evaluation_test.go](internal/adapters/postgres/evaluation_test.go)
- [internal/adapters/postgres/parallel_queue_test.go](internal/adapters/postgres/parallel_queue_test.go)
- [internal/adapters/postgres/queue_operation_counts_test.go](internal/adapters/postgres/queue_operation_counts_test.go)
- [internal/adapters/postgres/queue_snapshot_refresh_test.go](internal/adapters/postgres/queue_snapshot_refresh_test.go)
- [internal/adapters/postgres/queue_snapshots.go](internal/adapters/postgres/queue_snapshots.go)
- [internal/adapters/postgres/queue_work_test.go](internal/adapters/postgres/queue_work_test.go)
- [internal/adapters/postgres/queues.go](internal/adapters/postgres/queues.go)
- [internal/adapters/postgres/queues_test.go](internal/adapters/postgres/queues_test.go)
- [internal/content/steps.go](internal/content/steps.go)
- [internal/transport/httpapi/admin.go](internal/transport/httpapi/admin.go)
- [internal/transport/httpapi/admin_test.go](internal/transport/httpapi/admin_test.go)
- [migrations/20261013T1237Z_queue_snapshot_freshness.sql](migrations/20261013T1237Z_queue_snapshot_freshness.sql)

</details>



## Purpose and Scope

This page details the implementation of Quivr's background work scheduling, queue tracking, backpressure accounting, and autoscaler signals. Quivr utilizes a PostgreSQL-backed durable work queue architecture (`internal/adapters/postgres/queues.go` and `internal/adapters/postgres/queue_snapshots.go`) that ensures exact-once processing semantics, distributed lease management, low-latency snapshot caching for autoscalers, and parallel stripe execution without lock inversion.

Sources:
- `internal/adapters/postgres/queues.go:1-41`
- `internal/adapters/postgres/queue_snapshots.go:1-26`

---

## 1. Architecture and Core Data Flow

Quivr separates work execution tracking from high-frequency telemetry observation. The work queue manages two primary classes of queues: `live` (low-latency user-facing streams) and `bulk` (large ingestion batches and re-indexing tasks). 

The following diagram bridges the high-level concepts of Quivr's queue subsystems to the precise code entities and database structures found in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Work Queue Tracker"] --> B["Snapshot Refresher"]
        B --> C["Autoscaler Signal Monitor"]
        D["Operation Scope Counter"] --> E["Parallel Queue Reconciler"]
    end

    subgraph "Code Entity Space"
        F["postgres.QueueTracker<br/>internal/adapters/postgres/queues.go"] --> G["queue_document_attempts<br/>table"]
        H["postgres.QueueSnapshots<br/>internal/adapters/postgres/queue_snapshots.go"] --> I["queue_backlog_snapshots<br/>table"]
        J["advanceQueueOperationScopes<br/>internal/adapters/postgres/queue_operation_counts_test.go"] --> K["operations.counters<br/>jsonb"]
        L["ReconcileParallelQueue<br/>internal/adapters/postgres/parallel_queue_test.go"] --> M["parallel_queue_observations<br/>table"]
    end

    A -.-> F
    B -.-> H
    D -.-> J
    E -.-> L
```
Sources:
- `internal/adapters/postgres/queues.go:19-25`
- `internal/adapters/postgres/queue_snapshots.go:13-19`
- `internal/adapters/postgres/queue_work_test.go:46-48`
- `internal/adapters/postgres/parallel_queue_test.go:170-179`

---

## 2. Queue Snapshots and Freshness

To prevent expensive real-time table scans across millions of records and operations during autoscaling metrics collection, Quivr uses cached backlog snapshots stored in `queue_backlog_snapshots`. 

### Snapshot Maintenance and Advisory Locks
The `QueueSnapshots` struct (`internal/adapters/postgres/queue_snapshots.go`) coordinates observations across worker and API nodes. Only one refresher process is admitted at a time across the installation by acquiring an advisory transaction lock using `pg_try_advisory_xact_lock` keyed on a stable hash (`quivr.queue-backlog-snapshot.v1`) [internal/adapters/postgres/queue_snapshots.go:73-93]().

```go
type QueueSnapshots struct {
	Pool            *pgxpool.Pool
	RefreshInterval time.Duration
}
```
*[internal/adapters/postgres/queue_snapshots.go:13-19]()*

The freshness of counters is verified via an indexed cutoff clause (`queueCountersCutoffSQL`) that evaluates `parallel_queue_observations` without requiring full table scans [internal/adapters/postgres/queue_snapshots.go:31-34]().

```mermaid
sequenceDiagram
    participant Worker as "Worker / API Node<br/>postgres.QueueSnapshots"
    participant DB as "PostgreSQL DB<br/>queue_backlog_snapshots"

    Worker->>DB: "BEGIN TRANSACTION"
    Worker->>DB: "SELECT pg_try_advisory_xact_lock('quivr.queue-backlog-snapshot.v1')"
    alt Lock Acquired & Refresh Due
        Worker->>DB: "WITH cutoff AS MATERIALIZED (...) INSERT INTO queue_backlog_snapshots SELECT ..."
        Worker->>DB: "UPDATE queue_backlog_snapshots SET published_at = clock_timestamp()"
        Worker->>DB: "COMMIT"
    else Lock Held or Fresh
        Worker->>DB: "ROLLBACK"
    end
    Worker->>DB: "SELECT queue, waiting, in_progress, oldest_waiting_age_seconds FROM queue_backlog_snapshots"
    DB-->>Worker: "Return cached Status rows"
```
Sources:
- `internal/adapters/postgres/queue_snapshots.go:13-93`

---

## 3. Claim, Dispatch, and Timeout Accounting

Document attempt leasing and concurrency control are handled by `QueueTracker` (`internal/adapters/postgres/queues.go`). When a worker claims a work item, it registers an active lease in `queue_document_attempts` with a fencing token [internal/adapters/postgres/queues.go:19-25]().

### Lease Lifecycle & Automatic Renewal
1. **Claim**: `QueueTracker.Track` resolves the canonical document ID (mapping ingestion receipts to their reserved versions via `canonicalDocumentID`) and inserts/updates a lease with a TTL token [internal/adapters/postgres/queues.go:66-87]() [internal/adapters/postgres/queues.go:136-152]().
2. **Renewal**: A background Goroutine spawned inside `Track` periodically renews the lease at intervals equal to `lease/3` (minimum 10ms), updating `lease_until` [internal/adapters/postgres/queues.go:89-114]().
3. **Release**: Upon completion or cancellation of the context, the lease is explicitly deleted using the matching fencing token. If a worker crashes, the lease expires after `maxQueueAttemptLease` (capped at 5 minutes) without blocking other workers [internal/adapters/postgres/queues.go:14-17]() [internal/adapters/postgres/queues.go:115-127]().

```go
func (t QueueTracker) Track(ctx context.Context, org, kind, workID, documentID string, run func(context.Context) error) error {
	// ...
	token, err := t.claim(ctx, org, kind, workID, documentID, lease)
	// spawns renewal goroutine, runs execution, and releases token
}
```
*[internal/adapters/postgres/queues.go:66-129]()*

Sources:
- `internal/adapters/postgres/queues.go:14-187`

---

## 4. Operation Counts and Scope Progress

Heavy administrative operations like projection rebuilds (`projection_rebuild`) and backfills (`backfill`) track their progression asynchronously using JSONB counters (`counters` column on the `operations` table) and paged tracking tables (`queue_operation_scope_progress`) [internal/adapters/postgres/queue_operation_counts_test.go:32-37]() [internal/adapters/postgres/queue_operation_counts_test.go:110-119]().

### Key Operation Counters
- `versions_in_scope`: Total document versions targeted by the operation.
- `versions_covered` / `versions_done`: Number of successfully processed versions.
- `versions_quarantined`: Number of versions failing validation checks and quarantined.
- `versions_skipped`: Versions skipped due to withdrawal or policy constraints.

Operation backlog waiting counts combine these persisted scope/progress counters rather than repeatedly joining raw record tables, allowing instant backlog reads even for large multi-million document corpora [internal/adapters/postgres/queue_operation_counts_test.go:12-15]().

Sources:
- `internal/adapters/postgres/queue_operation_counts_test.go:1-164`

---

## 5. Parallel Queue Behavior and Stripe Concurrency

To ensure parallel producers can commit data concurrently without blocking on maintenance reconcilers, Quivr utilizes a sharded stripe architecture.

### Concurrency Discipline & Lock Ordering
A key design constraint tested in `TestParallelQueueProducersStayAvailableUntilBoundedDrain` is preventing lock inversion between record observation locks and aggregate stripe locks [internal/adapters/postgres/parallel_queue_test.go:20-29](). 
- Reconcilers acquire locks on aggregate stripe tables (`queue_backlog_totals` and `queue_metric_totals`) hashed by organization name [internal/adapters/postgres/parallel_queue_test.go:130-161]().
- Individual correction writes can update dirty records independently without waiting for the reconciler to finish scanning unrelated aggregate rows.

```mermaid
classDiagram
    class QueueSnapshots {
        +Pool *pgxpool.Pool
        +Refresh(ctx) error
        +QueueBacklog(ctx) []Status
        +ReconcileParallelQueue(ctx, limit) (bool, error)
    }

    class QueueTracker {
        +Pool *pgxpool.Pool
        +Lease time.Duration
        +Track(ctx, org, kind, workID, docID, run) error
        -claim(ctx, org, kind, workID, docID, lease) int64
        -renew(...) (int64, error)
        -release(...) error
    }

    class DatabaseTables {
        <<PostgreSQL>>
        +queue_backlog_snapshots
        +queue_document_attempts
        +operations
        +parallel_queue_observations
    }

    QueueSnapshots --> DatabaseTables : "Reads & Writes Snapshots"
    QueueTracker --> DatabaseTables : "Acquires & Renews Leases"
```
Sources:
- `internal/adapters/postgres/queue_snapshots.go:13-19`
- `internal/adapters/postgres/queues.go:19-25`
- `internal/adapters/postgres/parallel_queue_test.go:170-179`

---

## 6. Autoscaler Signals and Observability

Autoscalers and monitoring daemons inspect queue lag and backlog depth through administrative endpoints backed by `QueueSnapshots.QueueBacklog` [internal/adapters/postgres/queue_snapshots.go:98-122]().

### Status Metrics Exported
- `Queue`: Queue identifier (`live` or `bulk`).
- `Waiting`: Number of unassigned distinct documents waiting for processing.
- `InProgress`: Number of active leased attempts currently being handled by workers.
- `OldestAgeSeconds`: Calculated age of the oldest waiting item, incorporating observation timestamps to detect stale backlogs [internal/adapters/postgres/queue_snapshots.go:102-106]().
- `IngestionWaiting`: Split count for pending ingestion receipts.

If snapshot data exceeds two refresh intervals without successful publication, it is treated as unavailable rather than reporting false zeroes, protecting the autoscaler from scaling down prematurely during database stalls [internal/adapters/postgres/queue_snapshots.go:95-97]().

Sources:
- `internal/adapters/postgres/queue_snapshots.go:95-122`

---

# Page: Migrations and Schema Maintenance

# Migrations and Schema Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/run-quivr/upgrade-quivr.mdx](docs-site/run-quivr/upgrade-quivr.mdx)
- [docs/agents/migrations.md](docs/agents/migrations.md)
- [internal/adapters/postgres/catalog_access_test.go](internal/adapters/postgres/catalog_access_test.go)
- [internal/adapters/postgres/catalog_order_test.go](internal/adapters/postgres/catalog_order_test.go)
- [internal/adapters/postgres/compact_coverage.go](internal/adapters/postgres/compact_coverage.go)
- [internal/adapters/postgres/compact_embeddings_test.go](internal/adapters/postgres/compact_embeddings_test.go)
- [internal/adapters/postgres/compact_relations.go](internal/adapters/postgres/compact_relations.go)
- [internal/adapters/postgres/compact_relations_test.go](internal/adapters/postgres/compact_relations_test.go)
- [internal/adapters/postgres/dispatch_test.go](internal/adapters/postgres/dispatch_test.go)
- [internal/adapters/postgres/indexes.go](internal/adapters/postgres/indexes.go)
- [internal/adapters/postgres/migrate.go](internal/adapters/postgres/migrate.go)
- [internal/adapters/postgres/migrate_test.go](internal/adapters/postgres/migrate_test.go)
- [internal/adapters/postgres/preview.go](internal/adapters/postgres/preview.go)
- [internal/adapters/postgres/preview_test.go](internal/adapters/postgres/preview_test.go)
- [internal/adapters/postgres/purge.go](internal/adapters/postgres/purge.go)
- [internal/adapters/postgres/purge_test.go](internal/adapters/postgres/purge_test.go)
- [internal/adapters/postgres/queue_churn_test.go](internal/adapters/postgres/queue_churn_test.go)
- [internal/adapters/postgres/records.go](internal/adapters/postgres/records.go)
- [internal/adapters/weaviate/projection.go](internal/adapters/weaviate/projection.go)
- [internal/adapters/weaviate/purge.go](internal/adapters/weaviate/purge.go)
- [internal/adapters/weaviate/purge_limit_test.go](internal/adapters/weaviate/purge_limit_test.go)
- [internal/adapters/weaviate/purge_test.go](internal/adapters/weaviate/purge_test.go)
- [internal/app/database.go](internal/app/database.go)
- [internal/app/failure.go](internal/app/failure.go)
- [internal/app/process_config_test.go](internal/app/process_config_test.go)
- [internal/app/purge_config_test.go](internal/app/purge_config_test.go)
- [internal/app/storage.go](internal/app/storage.go)
- [internal/retrieval/purge.go](internal/retrieval/purge.go)
- [internal/retrieval/purge_test.go](internal/retrieval/purge_test.go)
- [migrations/20261008T0750Z_hot_small_tables.sql](migrations/20261008T0750Z_hot_small_tables.sql)
- [migrations/20261009T0815Z_control_table_statistics.sql](migrations/20261009T0815Z_control_table_statistics.sql)
- [scripts/migration_policy.py](scripts/migration_policy.py)
- [scripts/test_migration_policy.py](scripts/test_migration_policy.py)

</details>



## Purpose and Scope
This page details the database migration workflows, schema versioning conventions, background indexing mechanics, and pruning/compaction processes used across the Quivr 2 persistence layer. It covers file layouts in the `migrations/` directory, execution flows for `quivr migrate`, index maintenance via `internal/adapters/postgres/indexes.go`, and lifecycle retention enforcement through purge jobs.

---

## 1. Migration Directory Conventions and `quivr migrate` Execution

Schema updates follow an additive-first policy. Migration files are stored under the root `migrations/` directory using timestamp-prefixed naming conventions (e.g., `migrations/20261009T0815Z_control_table_statistics.sql` [docs-site/run-quivr/upgrade-quivr.mdx:16-18]()). 

The entrypoint command `quivr migrate` delegates to the bootstrap engine to execute pending migrations sequentially within strict transaction boundaries.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["Quivr CLI Command"]
        DB["PostgreSQL Database"]
    end
    subgraph "CodeEntitySpace"
        QMigrate["quivr migrate"] --> Bootstrap["app.BootstrapDatabase"]
        Bootstrap --> PGMigrate["postgres.Migrate"]
        PGFSchema["migrations/ Files"] --> PGMigrate
        PGMigrate --> ExecDB["pool.Exec()"]
    end
    CLI --> QMigrate
    ExecDB --> DB
```
*Figure 1: Migration Execution Flow from CLI to Code Entities.*

**Sources:**
- `docs-site/run-quivr/upgrade-quivr.mdx:14-19`
- `internal/app/database.go:23-29`

SQL migration execution bounds lock acquisition to a maximum of two seconds, and individual statement execution to five seconds. If a transaction blocks longer than these constraints, the operation rolls back and returns a retryable failure [docs-site/run-quivr/upgrade-quivr.mdx:18()]. 

Running `quivr migrate --contract` applies destructive contract cleanups (dropping removed columns or constraints), which permanently closes the rollback window. Prior to running contract migrations, operators must ensure that all legacy application instances have drained and stopped [docs-site/run-quivr/upgrade-quivr.mdx:42-44()].

**Sources:**
- `docs-site/run-quivr/upgrade-quivr.mdx:16-19`, `42-44`

---

## 2. Database Bootstrap and Upgrade Workflow

The core database preparation routine is implemented in `app.BootstrapDatabase` (`internal/app/database.go`). It coordinates schema expansion, journal bridge initialization, space registrations, and default projection generation alignment [internal/app/database.go:23-53()].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BootstrapStep["Database Initialization"]
        JournalSetup["Journal Bridge Setup"]
        SpaceReg["Vector Space Registration"]
    end
    subgraph "CodeEntitySpace"
        AppBoot["app.BootstrapDatabase"] --> RunMigrate["postgres.Migrate"]
        RunMigrate --> InitJournal["postgres.JournalStore.Initialize"]
        InitJournal --> CheckPlan["postgres.PluginStore.ActivePlanID"]
        CheckPlan --> RegSpaces["postgres.SpaceStore.RegisterSpaces"]
        RegSpaces --> BootGen["postgres.ProjectionStore.BootstrapGeneration"]
        BootGen --> AlignGen["alignDefaultGeneration"]
    end
    BootstrapStep --> AppBoot
    JournalSetup --> InitJournal
    SpaceReg --> RegSpaces
```
*Figure 2: Bootstrap Sequence and Code Entity Routing.*

**Sources:**
- `internal/app/database.go:23-53`

### Upgrade Constraints and Document Statistics
When upgrading between alpha releases, operators must respect rolling deployment constraints:
1. **Additive Phase**: Run `quivr migrate` with the new binary while old API and worker instances remain active. Destructive cleanup is deferred [docs-site/run-quivr/upgrade-quivr.mdx:6()].
2. **Worker/API Rollout**: Drain and terminate older workers and API processes after verifying `/readyz` health endpoints on the new instances [docs-site/run-quivr/upgrade-quivr.mdx:22-26()].
3. **Document Statistics Bootstrapping**: Document rollups are added empty. New writers maintain totals in publication transactions. Setting `corpus_stats.bootstrap_enabled` to `true` after all legacy writers have drained triggers historical backfilling in bounded chunks (`1,000` records per transaction) [docs-site/run-quivr/upgrade-quivr.mdx:28-32()].

**Sources:**
- `docs-site/run-quivr/upgrade-quivr.mdx:6-34`

---

## 3. Index Management and Concurrency (`indexes.go`)

Performance indexes are managed separately from core schema expansions to avoid blocking migrations. These are defined declaratively in `internal/adapters/postgres/indexes.go` via the `concurrentIndexes` slice [internal/adapters/postgres/indexes.go:24-53()].

```go
var concurrentIndexes = []indexDefinition{
	{Name: "parallel_queue_observations_by_age", Table: "parallel_queue_observations", Columns: []string{"dirty_since"}, Predicate: "(revision <> applied_revision)"},
	{Name: "change_events_by_corpus", Table: "change_events", Columns: []string{"organization", "corpus_id", "sequence"}},
	// ...
}
```
*Citation: `internal/adapters/postgres/indexes.go:24-28`()*

### Index Maintenance and Concurrency Controls
- **Advisory Locks**: Index setup utilizes a dedicated advisory lock (`indexAdvisoryLock = 642004`) to prevent concurrent installer collisions without interfering with migration locks (`642001`) [internal/adapters/postgres/indexes.go:79()].
- **Concurrent Building**: Indexes are built using `CREATE INDEX CONCURRENTLY` in background maintenance workers (`app.IndexMaintenance`), allowing read and write operations to continue uninterrupted [internal/adapters/postgres/indexes.go:84-87(), internal/adapters/postgres/migrate_test.go:116-119()].
- **Retired Indexes**: Legacy performance indexes are tracked in `retiredIndexes` and are cleaned up concurrently only after their validated replacements are operational [internal/adapters/postgres/indexes.go:59-67()].

**Sources:**
- `internal/adapters/postgres/indexes.go:15-80`
- `internal/adapters/postgres/migrate_test.go:106-120`

---

## 4. Compaction, Purge, and Prune Jobs

Data retention and garbage collection are handled by the `Purger` engine (`internal/retrieval/purge.go`) working alongside the PostgreSQL purge store adapter (`internal/adapters/postgres/purge.go`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Discovery["Notice Dead Entities"]
        Leasing["Lease Purge Items"]
        Execution["Delete Physical Records"]
    end
    subgraph "CodeEntitySpace"
        PurgerRun["retrieval.Purger.Run"] --> Notice["postgres.PurgeStore.NoticePurges"]
        Notice --> Claim["postgres.PurgeStore.ClaimPurges"]
        Claim --> PurgeProj["retrieval.PurgeProjection.PurgeGeneration"]
        PurgeProj --> RecordOutcome["postgres.PurgeStore.RecordPurge"]
    end
    Discovery --> Notice
    Leasing --> Claim
    Execution --> PurgeProj
```
*Figure 3: Purge Execution Lifecycle.*

**Sources:**
- `internal/retrieval/purge.go:120-184`
- `internal/adapters/postgres/purge.go:57-91`

### Purge Policies and Flow
1. **Notice Stage**: `NoticePurges` identifies abandoned generation triples and dead record versions (withdrawn, tombstoned, or superseded) that can no longer be reached by active routes [internal/adapters/postgres/purge.go:14-34(), `internal/adapters/postgres/purge.go:57-74()].
2. **Grace Period & Leases**: Items remain in a grace period (`DefaultPurgeGrace = 1 hour`) before being eligible for leasing, ensuring in-flight queries complete safely [internal/retrieval/purge.go:22-25()]. `ClaimPurges` leases items for up to 5 minutes [internal/adapters/postgres/purge.go:79-91()].
3. **Execution**: The `Purger` processes vector storage deletions through adapters like Weaviate (`internal/adapters/weaviate/purge.go`) in bounded batches, recording progress back to PostgreSQL via `RecordPurge` [internal/retrieval/purge.go:176-184()].

**Sources:**
- `internal/retrieval/purge.go:17-64`
- `internal/adapters/postgres/purge.go:14-91`

---

## 5. Error Catalog and Failure Handling

Process initialization and migration failures map internal database and plugin states to stable issue codes in `internal/app/failure.go` [internal/app/failure.go:13-15()]. 

| Error Condition | Mapped Engine Code | Description |
| --- | --- | --- |
| `postgres.ErrIndexConflict` | `index_definition_conflict` | Performance index name conflicts with an existing object holding a differing definition [internal/adapters/postgres/indexes.go:74(), internal/app/failure.go:27-28()]. |
| `postgres.ErrMigrationBusy` | `migration_busy` | Another migration runner held the exclusive advisory lock beyond the allowed timeout window [internal/adapters/postgres/indexes.go:73(), internal/app/failure.go:29-30()]. |
| `postgres.ErrIndexSetup` | `index_setup_failed` | Concurrent index installation failed; background maintenance will retry with exponential backoff [internal/adapters/postgres/indexes.go:72(), internal/app/failure.go:31-32()]. |

Structured event logs (`quivr.failed`) emit these diagnostic codes without serializing raw connection strings or credential data [internal/app/failure.go:13-18()].

**Sources:**
- `internal/adapters/postgres/indexes.go:69-75`
- `internal/app/failure.go:13-55`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/plugins/v0/README.md](contracts/plugins/v0/README.md)
- [contracts/plugins/v0/fixtures/index.json](contracts/plugins/v0/fixtures/index.json)
- [docs-site/reference/plugin-protocol.mdx](docs-site/reference/plugin-protocol.mdx)
- [docs-site/run-quivr/upgrade-a-plugin.mdx](docs-site/run-quivr/upgrade-a-plugin.mdx)
- [internal/adapters/pluginhttp/ingestion.go](internal/adapters/pluginhttp/ingestion.go)
- [internal/adapters/pluginhttp/ingestion_pages.go](internal/adapters/pluginhttp/ingestion_pages.go)
- [internal/adapters/pluginhttp/ingestion_test.go](internal/adapters/pluginhttp/ingestion_test.go)
- [internal/adapters/pluginhttp/live.go](internal/adapters/pluginhttp/live.go)
- [internal/adapters/postgres/plugins_test.go](internal/adapters/postgres/plugins_test.go)
- [internal/adapters/postgres/rebuild_model_test.go](internal/adapters/postgres/rebuild_model_test.go)
- [internal/content/plugin.go](internal/content/plugin.go)
- [internal/plugins/features.go](internal/plugins/features.go)
- [internal/plugins/features_test.go](internal/plugins/features_test.go)
- [internal/plugins/live_test.go](internal/plugins/live_test.go)
- [internal/plugins/registry/recipe.go](internal/plugins/registry/recipe.go)
- [internal/plugins/registry/registry.go](internal/plugins/registry/registry.go)
- [internal/plugins/registry/registry_test.go](internal/plugins/registry/registry_test.go)
- [internal/plugins/work.go](internal/plugins/work.go)
- [sdks/go/README.md](sdks/go/README.md)
- [sdks/go/quivrplugin/api.gen.go](sdks/go/quivrplugin/api.gen.go)
- [sdks/python/README.md](sdks/python/README.md)
- [sdks/python/src/quivr_plugin/api_versions.py](sdks/python/src/quivr_plugin/api_versions.py)
- [sdks/python/src/quivr_plugin/models.py](sdks/python/src/quivr_plugin/models.py)

</details>



## Purpose and Scope

The Plugin System in Quivr provides an extensible HTTP-based plugin architecture that decouples core engine capabilities—such as normalization, ingestion, vector embedding, retrieval, connectors, and alerting—from the Go execution engine (`github.com/The-Vibe-Company/quivr`) [contracts/plugins/v0/README.md:1-4](). Plugins run as independent HTTP services communicating via language-neutral Plugin Protocol v0 schemas and manifests [contracts/plugins/v0/README.md:1-8]().

For detailed technical specifications, configuration options, and implementation specifics, refer to the child pages:
- [Plugin Protocol and Manifests](#6.1) — Contracts, `quivr-plugin.yaml` schemas, API version ranges, and conformance suites.
- [Registry, Pinning and Activation](#6.2) — Internal registries (`internal/plugins/registry`), recipes, plans, rollback, live client layer, and admin activation endpoints [internal/plugins/registry/registry.go:1-8]().
- [Plugin SDKs and Developer Tooling](#6.3) — Go (`sdks/go`) and Python (`sdks/python`) SDK packages, scaffolding templates, devhost, and fake plugins [sdks/python/src/quivr_plugin/models.py:1-5]().
- [First-Party Plugins](#6.4) — Core ingestion, retrieval, reranking, alerts, and connector plugins under `plugins/` [internal/adapters/postgres/plugins_test.go:23-26]().

---

## Architecture Overview

Quivr never spawns or manages plugin child processes directly; operators run plugins externally at designated HTTP addresses and register them with the engine [internal/plugins/registry/registry.go:1-6](). The engine validates registered plugins using built-in contract runners, records immutable Pipeline Plans, and dispatches contributions dynamically through adapters like `pluginhttp.Ingestor` [internal/adapters/pluginhttp/ingestion.go:21-29]().

### Plugin Engine Interaction Architecture

```mermaid
graph TD
    A["Quivr Engine API / Worker"] -->|"Call Contribution"| B["pluginhttp.Ingestor / Live Client"]
    B -->|"Signed HTTP Request"| C["External Plugin Service"]
    C -->|"JSON Response / Segments"| B
    B -->|"Contract Validation"| D["Ingestion Pipeline"]
```
Sources: `[internal/adapters/pluginhttp/ingestion.go:140-153]`, `[internal/adapters/postgres/plugins_test.go:78-85]()`

---

## Plugin Protocol and Manifests

The foundation of Quivr's extensibility is the versioned Plugin Protocol v0, defined by authoritative JSON schemas in `contracts/plugins/v0/` and shared shapes in `contracts/shared/v0/manifest.schema.json` [contracts/plugins/v0/README.md:1-70](). Each plugin provides a `quivr-plugin.yaml` manifest specifying its contributions (normalizer, subscription, connector, ingestion, retrieval) [contracts/plugins/v0/README.md:44-61](), engine compatibility ranges, and configuration schemas.

For deep technical details on schema definitions, version negotiation, and fixture testing, see [Plugin Protocol and Manifests](#6.1).

Sources: `[contracts/plugins/v0/README.md:1-64]()`

---

## Registry, Pinning and Activation

Managed by `internal/plugins/registry`, the plugin registry tracks known plugins, active Pipeline Plans, and registration lifecycles (`registered`, `validated`, `active`, `draining`, `inactive`, `rejected`) [internal/plugins/registry/registry.go:39-46](). Operators promote validated plugins via admin endpoints (`/v0/admin/plugins`), generating atomic plan transitions that workers poll and follow without engine restarts [docs-site/run-quivr/upgrade-a-plugin.mdx:30-55](). Work items pin to their active plan to guarantee consistent execution during upgrades [internal/plugins/work.go:32-35]().

For details on recipes, rolling back plans, and live client invocation layers, see [Registry, Pinning and Activation](#6.2).

Sources: `[internal/plugins/registry/registry.go:1-8]`, `[docs-site/run-quivr/upgrade-a-plugin.mdx:30-55]`, `[internal/plugins/work.go:32-35]()`

---

## Plugin SDKs and Developer Tooling

To facilitate external plugin development, Quivr provides official SDK packages in Go (`sdks/go`) and Python (`sdks/python`) [sdks/python/src/quivr_plugin/models.py:1-5](). These libraries implement protocol codecs, HTTP servers, tracing integration, and testing harnesses. Developer tooling includes the `quivr plugin dev` CLI command and test suites to validate plugin conformance before deployment [docs-site/run-quivr/upgrade-a-plugin.mdx:70-75]().

For scaffolding templates, fake plugins, and CLI commands, see [Plugin SDKs and Developer Tooling](#6.3).

Sources: `[sdks/python/src/quivr_plugin/models.py:1-5]`, `[docs-site/run-quivr/upgrade-a-plugin.mdx:70-75]()`

---

## First-Party Plugins

Quivr includes a suite of first-party plugins located in the `plugins/` directory [internal/adapters/postgres/plugins_test.go:23-26](). These cover core engine capabilities such as text normalization (`pdf-text`), ingestion and embedding generation (`core-ingest`, `hosted-embed`), search reranking (`jev-rerank`), monitoring and alerts (`alerts`), and data acquisition connectors (`rss`, `x-list`, `m365-mail`, `object-storage-archive`).

For implementation roles, configuration specifications, and tokenizers for each first-party plugin, see [First-Party Plugins](#6.4).

Sources: `[internal/adapters/postgres/plugins_test.go:23-26]()`

---

# Page: Plugin Protocol and Manifests

# Plugin Protocol and Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/quivr-autoscaler/Dockerfile](cmd/quivr-autoscaler/Dockerfile)
- [conformance/README.md](conformance/README.md)
- [contracts/http/v0/checks/go.mod](contracts/http/v0/checks/go.mod)
- [contracts/plugins/v0/README.md](contracts/plugins/v0/README.md)
- [contracts/plugins/v0/fixtures/index.json](contracts/plugins/v0/fixtures/index.json)
- [contracts/plugins/v0/plugin-manifest.schema.json](contracts/plugins/v0/plugin-manifest.schema.json)
- [deploy/images/plugin.Dockerfile](deploy/images/plugin.Dockerfile)
- [deploy/images/quivr.Dockerfile](deploy/images/quivr.Dockerfile)
- [docs-site/guides/ai-agents.mdx](docs-site/guides/ai-agents.mdx)
- [docs-site/quickstart.mdx](docs-site/quickstart.mdx)
- [docs-site/reference/plugin-manifest.mdx](docs-site/reference/plugin-manifest.mdx)
- [docs-site/reference/plugin-protocol.mdx](docs-site/reference/plugin-protocol.mdx)
- [internal/plugins/features.go](internal/plugins/features.go)
- [internal/plugins/features_test.go](internal/plugins/features_test.go)
- [internal/plugins/manifest.go](internal/plugins/manifest.go)
- [internal/plugins/plugins_test.go](internal/plugins/plugins_test.go)
- [sdks/go/README.md](sdks/go/README.md)
- [sdks/go/quivrplugin/api.gen.go](sdks/go/quivrplugin/api.gen.go)
- [sdks/go/quivrplugin/manifest.go](sdks/go/quivrplugin/manifest.go)
- [sdks/go/quivrplugin/schemas/plugins/v0/plugin-manifest.schema.json](sdks/go/quivrplugin/schemas/plugins/v0/plugin-manifest.schema.json)
- [sdks/python/README.md](sdks/python/README.md)
- [sdks/python/src/quivr_plugin/api_versions.py](sdks/python/src/quivr_plugin/api_versions.py)
- [sdks/python/src/quivr_plugin/models.py](sdks/python/src/quivr_plugin/models.py)
- [sdks/python/src/quivr_plugin/schemas/plugins/v0/plugin-manifest.schema.json](sdks/python/src/quivr_plugin/schemas/plugins/v0/plugin-manifest.schema.json)

</details>



The purpose and scope of this page is to detail the language-neutral Plugin Protocol v0 contract between the Quivr core engine and external plugins. This encompasses the authoritative JSON schemas and test fixtures in `contracts/plugins/v0/`, the `quivr-plugin.yaml` manifest structure and validation engine in `internal/plugins/manifest.go`, API version ranges and feature negotiation via `/v0/discovery`, secure signed JWS requests, W3C trace propagation, and conformance suites.

---

## 1. Authoritative Schemas and Protocol Contracts

The language-neutral contract between the Quivr engine and plugins is defined by JSON Schemas housed in `contracts/plugins/v0/`. These schemas serve as the authoritative source of truth for runtime payload validation, while SDKs and contract test runners derive their models directly from them [contracts/plugins/v0/README.md:1-8]().

Every plugin interaction occurs over HTTP under the `/v0` namespace prefix. Non-2xx responses must return the standard error envelope defined in `error.schema.json` [contracts/plugins/v0/README.md:56](). The primary route schemas include:
- `discovery.schema.json`: Governs the `GET /v0/discovery` handshake [contracts/plugins/v0/README.md:45]().
- `health.schema.json`: Governs the `GET /v0/health` readiness probe [contracts/plugins/v0/README.md:46]().
- `normalizer-request.schema.json` and `normalizer-response.schema.json`: Govern normalizer contribution invocations [contracts/plugins/v0/README.md:47-48]().
- `subscription-request.schema.json` and `subscription-response.schema.json`: Govern alert rule evaluation [contracts/plugins/v0/README.md:49-50]().
- `connector-fetch-request.schema.json`, `connector-receive-request.schema.json`: Govern data acquisition loops [contracts/plugins/v0/README.md:51-53]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Engine Discovery Request"]
        B["Normalizer Payload Execution"]
        C["Standardized Error Envelope"]
    end
    subgraph "Code Entity Space"
        D["GetDiscovery() contracts/plugins/v0/discovery.schema.json"]
        E["NormalizerHandler() contracts/plugins/v0/normalizer-request.schema.json"]
        F["ErrorEnvelope contracts/plugins/v0/error.schema.json"]
    end
    A --> D
    B --> E
    C --> F
```
*Sources: [contracts/plugins/v0/README.md:42-64](), [sdks/python/src/quivr_plugin/models.py:124-190]()*

Sources: [contracts/plugins/v0/README.md:1-64](), [sdks/python/src/quivr_plugin/models.py:124-190]()

---

## 2. Plugin Manifests (`quivr-plugin.yaml`)

The plugin manifest (`quivr-plugin.yaml`) describes a plugin's identity, compatibility bounds, exposed contributions, configurations, secrets, and requirements. Parsing and validation of manifests without network or engine I/O is implemented in `internal/plugins/manifest.go` [internal/plugins/manifest.go:1-4]().

The core structure of a parsed manifest is represented by the `Manifest` struct, which groups compatibility parameters, contribution definitions, and validation metadata [internal/plugins/manifest.go:94-106]().

```go
type Manifest struct {
	ID            string                                `json:"id"`
	Version       string                                `json:"version"`
	Description   string                                `json:"description,omitempty"`
	Compatibility Compatibility                         `json:"compatibility"`
	Contributions Contributions                         `json:"contributions"`
	Configuration *Configuration                        `json:"configuration,omitempty"`
	Secrets       []Secret                              `json:"secrets,omitempty"`
	Extensions    map[string]map[string]json.RawMessage `json:"extensions,omitempty"`
	Run           *Run                                  `json:"run,omitempty"`
	Requires      []Requirement                         `json:"requires,omitempty"`
}
```
[internal/plugins/manifest.go:94-106]()

The validator enforces strict rules against malformed YAML, missing schema pointers, foreign namespaces, and duplicate secrets, reporting actionable `Issue` diagnostics tagged with stable error codes like `CodeUnreadable`, `CodeSchema`, and `CodeInvalidConfigSchema` [internal/plugins/manifest.go:60-80](). Default execution parameters such as `DefaultTimeoutMS` (30000ms), `DefaultMaxAttempts` (3), and `DefaultMaxResponseBytes` (4 MB) are applied if omitted [internal/plugins/manifest.go:40-57]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["Raw YAML Manifest File"]
        H["Manifest Validation Check"]
        I["Effective Typed Manifest Struct"]
    end
    subgraph "Code Entity Space"
        J["ManifestFile internal/plugins/manifest.go"]
        K["ValidateManifest() internal/plugins/manifest.go"]
        L["Manifest internal/plugins/manifest.go"]
    end
    G --> J --> K
    K --> L
    H --> K
    I --> L
```
*Sources: [internal/plugins/manifest.go:28-106]()*

Sources: [internal/plugins/manifest.go:1-106]()

---

## 3. API Version Ranges and Feature Negotiation

The Plugin API utilizes semantic versioning ranging from `0.1.0` up to `0.19.0` [contracts/plugins/v0/README.md:10-13](). Each version introduces specific capabilities and contribution hooks negotiated during the `GET /v0/discovery` handshake [contracts/plugins/v0/README.md:15-40]().

| Feature | Since Version | Contribution / Scope |
| --- | --- | --- |
| Normalizer Contribution | `0.1.0` | `normalizer` [contracts/plugins/v0/README.md:17]() |
| Subscription Contribution | `0.2.0` | `subscription` [contracts/plugins/v0/README.md:18]() |
| Connector Contribution | `0.3.0` | `connector` [contracts/plugins/v0/README.md:19]() |
| Ingestion Contribution | `0.6.0` | `ingestion` [contracts/plugins/v0/README.md:23]() |
| Retrieval Contribution | `0.7.0` | `retrieval` [contracts/plugins/v0/README.md:24]() |

During discovery, the plugin returns a `Discovery` payload containing its exact manifest `manifest_digest` (SHA-256 over raw `quivr-plugin.yaml` bytes), its supported `plugin_api` level, and a list of active contributions [sdks/python/src/quivr_plugin/models.py:164-172](). The engine validates this digest against its registry pin before scheduling execution tasks.

Sources: [contracts/plugins/v0/README.md:10-40](), [sdks/python/src/quivr_plugin/models.py:164-172]()

---

## 4. Authentication, Signed Engine Requests, and Trace Context

Plugin API version `0.14.0` and later mandate that every engine request to a plugin carries an `Authorization: Bearer <compact JWS>` token for discovery and all contribution routes [contracts/plugins/v0/README.md:101-105](). Public readiness checks (`GET /v0/health`) remain unsigned [docs-site/reference/plugin-protocol.mdx:63-68]()].

### JWS Validation Claims
The SDK HTTP servers verify incoming JSON Web Tokens using a configured key ring (`QUIVR_PLUGIN_SIGNING_KEYS`) under the `HS256` algorithm. The protected header must specify `alg: "HS256"`, `typ: "quivr-engine+jwt"`, and the correct key ID (`kid`) [docs-site/reference/plugin-protocol.mdx:83-87]()]. The verified payload must satisfy the following claims:

- `aud` and `plugin_id`: Must both match the plugin's manifest ID [docs-site/reference/plugin-protocol.mdx:88-90]()].
- `contribution`: Must match `discovery` or the active contribution name [docs-site/reference/plugin-protocol.mdx:91]()].
- `method` and `target`: Must exactly match the HTTP method, path, and query string [docs-site/reference/plugin-protocol.mdx:92-93]()].
- `body_sha256`: Lowercase SHA-256 hex digest of the transmitted body bytes [docs-site/reference/plugin-protocol.mdx:94]()].
- `iat` and `exp`: Unix timestamp bounds enforcing a maximum lifetime window of 60 seconds (`0 < exp - iat <= 60`) [docs-site/reference/plugin-protocol.mdx:95]()].

### Trace Context Propagation
Engines attach W3C `traceparent` and `tracestate` headers along with `X-Request-ID` to all outgoing requests [contracts/plugins/v0/README.md:79-81](). SDK HTTP adapters extract these headers to continue spans within OpenTelemetry (`plugin.request`) [contracts/plugins/v0/README.md:84-87](). Handlers propagate this context using `quivrplugin.InjectTrace` (Go) or `quivr_plugin.tracing.inject_headers` (Python) [contracts/plugins/v0/README.md:92-96]().

Sources: [contracts/plugins/v0/README.md:76-105](), [docs-site/reference/plugin-protocol.mdx:40-119]()

---

## 5. Conformance Suites and Plugin-Contract Fixtures

To ensure cross-language and cross-version compliance, the repository maintains test fixtures under `contracts/plugins/v0/fixtures/`. These JSON fixtures simulate local test inputs that testing tools convert into contribution requests [contracts/plugins/v0/README.md:57-62]().

Contract validation runs via `go test ./contracts/`, which verifies that OpenAPI specification components correctly mirror shared schemas without divergence [contracts/plugins/v0/README.md:70-74](). Tooling execution reports are validated against `reports/contract-report.schema.json` [contracts/plugins/v0/README.md:63]().

Sources: [contracts/plugins/v0/README.md:57-74]()

---

# Page: Registry, Pinning and Activation

# Registry, Pinning and Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/railway/hosted-embeddings.md](deploy/railway/hosted-embeddings.md)
- [docs-site/run-quivr/upgrade-a-plugin.mdx](docs-site/run-quivr/upgrade-a-plugin.mdx)
- [internal/adapters/pluginhttp/ingestion.go](internal/adapters/pluginhttp/ingestion.go)
- [internal/adapters/pluginhttp/ingestion_pages.go](internal/adapters/pluginhttp/ingestion_pages.go)
- [internal/adapters/pluginhttp/ingestion_test.go](internal/adapters/pluginhttp/ingestion_test.go)
- [internal/adapters/pluginhttp/live.go](internal/adapters/pluginhttp/live.go)
- [internal/adapters/postgres/plugins.go](internal/adapters/postgres/plugins.go)
- [internal/adapters/postgres/plugins_test.go](internal/adapters/postgres/plugins_test.go)
- [internal/adapters/postgres/rebuild_model_test.go](internal/adapters/postgres/rebuild_model_test.go)
- [internal/content/plugin.go](internal/content/plugin.go)
- [internal/plugins/cli/dev.go](internal/plugins/cli/dev.go)
- [internal/plugins/cli/dev_test.go](internal/plugins/cli/dev_test.go)
- [internal/plugins/devhost/subscription_test.go](internal/plugins/devhost/subscription_test.go)
- [internal/plugins/live_test.go](internal/plugins/live_test.go)
- [internal/plugins/output.go](internal/plugins/output.go)
- [internal/plugins/output_test.go](internal/plugins/output_test.go)
- [internal/plugins/pin.go](internal/plugins/pin.go)
- [internal/plugins/pin_test.go](internal/plugins/pin_test.go)
- [internal/plugins/pins.go](internal/plugins/pins.go)
- [internal/plugins/pins_test.go](internal/plugins/pins_test.go)
- [internal/plugins/registry/coverage.go](internal/plugins/registry/coverage.go)
- [internal/plugins/registry/plan.go](internal/plugins/registry/plan.go)
- [internal/plugins/registry/recipe.go](internal/plugins/registry/recipe.go)
- [internal/plugins/registry/registry.go](internal/plugins/registry/registry.go)
- [internal/plugins/registry/registry_test.go](internal/plugins/registry/registry_test.go)
- [internal/plugins/registry/rollback.go](internal/plugins/registry/rollback.go)
- [internal/plugins/scaffold/scaffold_test.go](internal/plugins/scaffold/scaffold_test.go)
- [internal/plugins/work.go](internal/plugins/work.go)
- [internal/transport/httpapi/backfills.go](internal/transport/httpapi/backfills.go)
- [internal/transport/httpapi/plugins.go](internal/transport/httpapi/plugins.go)
- [internal/transport/httpapi/public_details.go](internal/transport/httpapi/public_details.go)
- [internal/transport/httpapi/public_messages_test.go](internal/transport/httpapi/public_messages_test.go)
- [internal/transport/httpapi/quarantine.go](internal/transport/httpapi/quarantine.go)
- [scripts/hosted_embed_plugin.py](scripts/hosted_embed_plugin.py)
- [scripts/ingestion_plugin.py](scripts/ingestion_plugin.py)
- [tests/acceptance/hosted_redeploy_test.go](tests/acceptance/hosted_redeploy_test.go)
- [tests/acceptance/plugin_activation_test.go](tests/acceptance/plugin_activation_test.go)

</details>



## Purpose and Scope
This page details the internal plugin registry, pinning mechanisms, pipeline plans, activation workflows, rollback guarantees, vector coverage calculations, and the live client/call execution layer (`internal/plugins` and `internal/plugins/registry`). It covers how plugins are registered, verified via contract runners, activated via admin endpoints returning asynchronous operations or immediate plans, and how work is isolated across plan generations [internal/plugins/registry/registry.go:1-8]().

Sources: [internal/plugins/registry/registry.go:1-8]()

---

## 1. Pins and Plugin Manifest Configuration

Plugins are configured in Quivr via declarations known as **Pins**. A `Pin` combines a static plugin manifest (`quivr-plugin.yaml`), a network endpoint, and configuration settings (environment limits, model names, execution keys, and token budgets) [docs-site/run-quivr/upgrade-a-plugin.mdx:76-90]().

The core configuration structures are handled by `plugins.PinConfig` and loaded into immutable `plugins.Pin` instances [internal/plugins/registry/registry.go:100-118](). Each pin computes a canonical digest of its configuration and settings using SHA-256 over canonicalized JSON to guarantee reproducible derivation identification across restarts and database relocations [internal/plugins/registry/registry.go:152-167]().

```mermaid
graph TD
    subgraph "Configuration Space"
    PC["plugins.PinConfig"] -->|"LoadPinManifest"| P["plugins.Pin"]
    end
    subgraph "Derivation & Recipe"
    P -->|"SettingsOf"| S["registry.Settings"]
    S -->|"Digest"| D["Digest sha256"]
    P -->|"IngestionRecipe"| R["IngestionRecipe string"]
    end
    style PC fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style R fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Plugin pin loading, settings canonicalization, and recipe derivation mapping.*

Sources: [docs-site/run-quivr/upgrade-a-plugin.mdx:76-90](), [internal/plugins/registry/registry.go:100-167]()

---

## 2. Pipeline Plans, Roles, and Registration States

The registry manages the active **Pipeline Plan** (`registry.Plan`), which maps system roles (such as normalizers, ingestion contributors, connectors, retrieval plugins, and subscriptions/alerts) to specific registered plugin instances [internal/plugins/registry/registry.go:34-46]().

### Registration State Machine
Registrations advance through strict lifecycle states enforced by the database storage and validation logic:

| State | Description | Transition Triggers |
| :--- | :--- | :--- |
| `StateRegistered` | Newly posted plugin registration pending contract runner validation. | Initial `POST /v0/admin/plugins` [tests/acceptance/plugin_activation_test.go:82-87]() |
| `StateValidated` | Certified successfully by the contract runner discovery suites. | Passing contract checks [docs-site/run-quivr/upgrade-a-plugin.mdx:38-40]() |
| `StateActive` | Included in the current active `registry.Plan` serving live traffic. | Operator activation endpoint [docs-site/run-quivr/upgrade-a-plugin.mdx:40-41]() |
| `StateDraining` | Removed from the active plan, but retaining active work or subscriptions. | Plan transition with in-flight pinned work [docs-site/run-quivr/upgrade-a-plugin.mdx:41-42]() |
| `StateInactive` | Fully drained of all pinned work and alerts; eligible for garbage collection. | Work counter reaches zero [docs-site/run-quivr/upgrade-a-plugin.mdx:42-43]() |
| `StateRejected` | Failed contract validation or discovery checks. | Contract runner failure [tests/acceptance/plugin_activation_test.go:90-103]() |

```mermaid
graph TD
    Reg["StateRegistered"] -->|"RecordCheck (certified)"| Val["StateValidated"]
    Reg -->|"RecordCheck (failed)"| Rej["StateRejected"]
    Val -->|"Activate"| Act["StateActive"]
    Act -->|"Plan replacement (has pins)"| Drain["StateDraining"]
    Act -->|"Plan replacement (no pins)"| Inact["StateInactive"]
    Drain -->|"All work/alerts finished"| Inact
    Drain -->|"Re-activate / Rollback"| Act
    Inact -->|"Re-activate / Rollback"| Act
    
    style Reg fill:none,stroke:#000,stroke-width:1px
    style Val fill:none,stroke:#000,stroke-width:1px
    style Rej fill:none,stroke:#000,stroke-width:1px
    style Act fill:none,stroke:#000,stroke-width:1px
    style Drain fill:none,stroke:#000,stroke-width:1px
    style Inact fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: State machine transitions for plugin registrations managed by `registry` package.*

Sources: [internal/plugins/registry/registry.go:34-46](), [docs-site/run-quivr/upgrade-a-plugin.mdx:36-46](), [tests/acceptance/plugin_activation_test.go:82-103]()

---

## 3. Live Client and Call Isolation Layer

When background workers or API request handlers execute operations, they are bound to a specific Pipeline Plan using `plugins.Work` and managed via `plugins.Live` [internal/plugins/work.go:32-56]().

### Plan Pinning and Work Contexts
Work items (such as ingestion batches, connector runs, or rebuild operations) carry an immutable plan ID in their execution context [internal/plugins/work.go:35-38](). When plugins are called:
1. `plugins.WorkOf(ctx)` extracts the work descriptor [internal/plugins/work.go:60-64]().
2. `plugins.Unreachable` evaluates whether the target plugin remains active or is draining [internal/plugins/work.go:76-84]().
3. If an outgoing plugin has left the active plan and a rollback or eviction occurs, call failures trigger bounded retries up to a configured failure budget (`w.budget`), after which `CodePinnedPluginUnavailable` or `CodePinnedPlanStopped` is raised [internal/plugins/work.go:84-110]().

Sources: [internal/plugins/work.go:32-134](), [internal/plugins/live_test.go:38-108]()

---

## 4. Activation, Rollback, and Coverage Checks

Activating a new plugin version or rolling back to a previous plan requires evaluating schema compatibility and primary-vector coverage [docs-site/run-quivr/upgrade-a-plugin.mdx:50-54]().

### Activation Semantics (`registry.PlanActivation`)
When an operator calls `POST /v0/admin/plugins/{id}/activate`:
* The engine verifies that the target registration is in `StateValidated` [tests/acceptance/plugin_activation_test.go:104-107]().
* For ingestion plugins, **complete primary-vector coverage** across all active document revisions in corpora must be confirmed, or the activation enforces necessary backfill/reprojection prerequisites [docs-site/run-quivr/upgrade-a-plugin.mdx:52-53]().
* A new immutable `registry.Plan` record is committed with source `"activation"` [tests/acceptance/plugin_activation_test.go:121-124]().

### Rollback Semantics (`registry.PlanRollback`)
* Rollback reverts the active plan to either a specified target plan ID or the immediate predecessor plan [docs-site/run-quivr/upgrade-a-plugin.mdx:62]() [internal/adapters/postgres/plugins_test.go:126-135]().
* Rollback preserves lineage recipes and allows coverage gaps while initiating recovery workers, ensuring searchable data remains intact without requiring engine restarts [docs-site/run-quivr/upgrade-a-plugin.mdx:53]().

```mermaid
graph TD
    subgraph "API & Transport Layer"
        Req["POST /v0/admin/plugins/{id}/activate"] --> Handler["httpapi.ActivatePluginHandler"]
    end
    subgraph "Registry & Storage Layer"
        Handler --> Store["postgres.PluginStore.Activate"]
        Store --> CheckVal["Verify StateValidated"]
        CheckVal --> Cov["registry.Coverage Check"]
        Cov --> NewPlan["registry.PlanActivation"]
        NewPlan --> Commit["Commit pipeline_plan row"]
    end
    subgraph "Execution Layer"
        Commit --> Live["plugins.Live Plan Update"]
        Live --> Workers["API / Worker Poll 2s interval"]
    end

    style Req fill:none,stroke:#000,stroke-width:1px
    style Handler fill:none,stroke:#000,stroke-width:1px
    style Store fill:none,stroke:#000,stroke-width:1px
    style CheckVal fill:none,stroke:#000,stroke-width:1px
    style Cov fill:none,stroke:#000,stroke-width:1px
    style NewPlan fill:none,stroke:#000,stroke-width:1px
    style Commit fill:none,stroke:#000,stroke-width:1px
    style Live fill:none,stroke:#000,stroke-width:1px
    style Workers fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: End-to-end activation data flow from the admin HTTP endpoint to database persistence and live worker propagation.*

Sources: [docs-site/run-quivr/upgrade-a-plugin.mdx:50-54](), [tests/acceptance/plugin_activation_test.go:104-127](), [internal/adapters/postgres/plugins_test.go:112-135]()

---

## 5. Admin Endpoints and Operational Lifecycle

Administrative interactions with the plugin registry are exposed through `internal/transport/httpapi/plugins.go` under strict operator bearer authentication requiring the `plugins:admin` scope [docs-site/run-quivr/upgrade-a-plugin.mdx:21]().

### Key Admin Endpoints
* `GET /v0/admin/plugins/plan`: Returns the active plan ID, source, and role mappings [docs-site/run-quivr/upgrade-a-plugin.mdx:62-67]().
* `POST /v0/admin/plugins`: Registers a new plugin package manifest, endpoint, and test fixtures, returning a `202 Accepted` status with registration metadata [docs-site/run-quivr/upgrade-a-plugin.mdx:88-93]().
* `POST /v0/admin/plugins/{registration_id}/activate`: Promotes a validated registration into the active plan, returning `200 OK` with the new plan descriptor [tests/acceptance/plugin_activation_test.go:118-124]().
* `POST /v0/admin/plugins/rollback`: Reverts the deployment to a previous plan version [docs-site/run-quivr/upgrade-a-plugin.mdx:62]().

Sources: [docs-site/run-quivr/upgrade-a-plugin.mdx:60-93](), [tests/acceptance/plugin_activation_test.go:82-124]()

---

# Page: Plugin SDKs and Developer Tooling

# Plugin SDKs and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/start/plugin-author.md](docs/start/plugin-author.md)
- [internal/adapters/postgres/normalization_failures_test.go](internal/adapters/postgres/normalization_failures_test.go)
- [internal/changes/prune_test.go](internal/changes/prune_test.go)
- [internal/orchestration/temporal/shutdown_test.go](internal/orchestration/temporal/shutdown_test.go)
- [internal/plugins/devhost/devhost.go](internal/plugins/devhost/devhost.go)
- [internal/plugins/devhost/devhost_test.go](internal/plugins/devhost/devhost_test.go)
- [internal/plugins/devhost/fakeplugin/fakeplugin.go](internal/plugins/devhost/fakeplugin/fakeplugin.go)
- [internal/plugins/devhost/port_linux.go](internal/plugins/devhost/port_linux.go)
- [internal/plugins/devhost/port_linux_test.go](internal/plugins/devhost/port_linux_test.go)
- [internal/plugins/devhost/port_other.go](internal/plugins/devhost/port_other.go)
- [internal/plugins/scaffold/templates/connector/pyproject.toml](internal/plugins/scaffold/templates/connector/pyproject.toml)
- [internal/plugins/scaffold/templates/normalizer/pyproject.toml](internal/plugins/scaffold/templates/normalizer/pyproject.toml)
- [internal/plugins/scaffold/templates/subscription/pyproject.toml](internal/plugins/scaffold/templates/subscription/pyproject.toml)
- [internal/transport/httpapi/profiles_test.go](internal/transport/httpapi/profiles_test.go)
- [plugins/alerts/pyproject.toml](plugins/alerts/pyproject.toml)
- [plugins/newsml-g2/fixtures/message.json](plugins/newsml-g2/fixtures/message.json)
- [plugins/newsml-g2/fixtures/message.xml](plugins/newsml-g2/fixtures/message.xml)
- [plugins/newsml-g2/fixtures/sample.json](plugins/newsml-g2/fixtures/sample.json)
- [plugins/newsml-g2/fixtures/sample.xml](plugins/newsml-g2/fixtures/sample.xml)
- [plugins/newsml-g2/newsml_g2/__init__.py](plugins/newsml-g2/newsml_g2/__init__.py)
- [scripts/failure_drill.py](scripts/failure_drill.py)
- [scripts/subscription_plugin.py](scripts/subscription_plugin.py)
- [scripts/test_subscription_plugin.py](scripts/test_subscription_plugin.py)
- [sdks/python/examples/static-source/pyproject.toml](sdks/python/examples/static-source/pyproject.toml)
- [sdks/python/pyproject.toml](sdks/python/pyproject.toml)
- [sdks/python/src/quivr_plugin/__init__.py](sdks/python/src/quivr_plugin/__init__.py)
- [sdks/python/src/quivr_plugin/schema.py](sdks/python/src/quivr_plugin/schema.py)
- [sdks/python/src/quivr_plugin/server.py](sdks/python/src/quivr_plugin/server.py)
- [sdks/python/tests/test_server.py](sdks/python/tests/test_server.py)
- [tests/acceptance/README.md](tests/acceptance/README.md)
- [tests/acceptance/described_alerts_test.go](tests/acceptance/described_alerts_test.go)
- [tests/acceptance/journey_test.go](tests/acceptance/journey_test.go)

</details>



## Purpose and Scope
This page details the implementation and usage of the Quivr Plugin SDKs (`sdks/go` and `sdks/python`), local development tools (`internal/plugins/devhost`), language-neutral test stubs (`internal/plugins/devhost/fakeplugin`), scaffolding templates, and CLI development workflows [docs/start/plugin-author.md:1-30](). These tooling packages allow developers to write, test, validate, and certify first-party and third-party plugins adhering to the Plugin Protocol v0.

Sources: [docs/start/plugin-author.md:1-30]()

---

## 1. Python and Go Plugin SDKs
The SDK packages (such as `sdks/python/src/quivr_plugin/server.py`) expose a high-level idiom for binding manifests to contribution handlers (normalizers, subscriptions, retrievals, and connectors) while managing HTTP routing, payload size limits, and error translation [sdks/python/src/quivr_plugin/server.py:1-183]().

### Plugin Server Architecture
The `Plugin` class loads a `quivr-plugin.yaml` manifest and serves the Plugin Protocol v0 HTTP routes using Python's standard library `ThreadingHTTPServer` [sdks/python/src/quivr_plugin/server.py:1-134]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HTTP Request from Engine"] --> B["Plugin Protocol v0 Router"]
        B --> C["Configuration Validation"]
        C --> D["User Contribution Handler"]
        D --> E["Protocol Error / Envelope"]
    end
    subgraph "Code Entity Space"
        A2["http.server.BaseHTTPRequestHandler"] --> B2["quivr_plugin.server.Plugin.handle()"]
        B22["quivr_plugin.server.max_request_bytes()"] --> C2["quivr_plugin.server.validate_configuration()"]
        C2 --> D2["quivr_plugin.server.Invocation"]
        D2 --> E2["quivr_plugin.server.Reply"]
    end
    A --- A2
    B --- B2
    C --- C2
    D --- D2
    E --- E2
```
Sources: [sdks/python/src/quivr_plugin/server.py:1-183]()

### Request Routing and Byte Limits
Routes enforce strict content limits through `max_request_bytes()` depending on the contribution type [sdks/python/src/quivr_plugin/server.py:65-78]()`:
- Normalizer & Discovery: 1 MiB (`MAX_REQUEST_BYTES`) [sdks/python/src/quivr_plugin/server.py:59]()
- Subscription & Retrieval: 16 MiB (`MAX_SUBSCRIPTION_REQUEST_BYTES`, `MAX_RETRIEVAL_REQUEST_BYTES`) [sdks/python/src/quivr_plugin/server.py:60-77]()
- Connectors: Managed via `MAX_CONNECTOR_REQUEST_BYTES` [sdks/python/src/quivr_plugin/server.py:68-71]()

### Error-Class Mapping and Envelopes
Plugin errors translate into structured JSON envelopes containing status codes, machine-readable error codes, messages, and retry flags [sdks/python/tests/test_server.py:37-43]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        F["Python Exception Raised"] --> G["Error Mapping"]
        G --> H["HTTP Status & JSON Envelope"]
    end
    subgraph "Code Entity Space"
        F2["quivr_plugin.RetryableError / TerminalError"] --> G2["quivr_plugin.server._from_exception()"]
        G2 --> H2["quivr_plugin.server.Reply"]
    end
    F --- F2
    G --- G2
    H --- H2
```
Sources: [sdks/python/tests/test_server.py:37-43](), [sdks/python/src/quivr_plugin/server.py:125-132]()

Sources: [sdks/python/src/quivr_plugin/server.py:1-183](), [sdks/python/tests/test_server.py:1-152]()

---

## 2. Scaffolding and Harness Scripts
Plugins are bootstrapped via scaffolding utilities (`quivr plugin init`) which create manifests, test harnesses, and project layouts. Local stacks use integration scripts (`scripts/subscription_plugin.py`) to run and pin these plugins during development [scripts/subscription_plugin.py:1-46]().

### Local Stack Plugin Configuration
The subscription plugin script configures running instances and pins them into `QUIVR_CONFIG` [scripts/subscription_plugin.py:88-100]()`:
- **`alerts`**: First-party keyword and described alert plugin (`plugins/alerts`) [scripts/subscription_plugin.py:7-14]()
- **`alert-rules`**: Scaffolded template from `quivr plugin init --kind subscription` [scripts/subscription_plugin.py:16-17]()

Sources: [scripts/subscription_plugin.py:1-157]()

---

## 3. Devhost and Fake Plugins
The `internal/plugins/devhost` package runs plugins locally for testing without requiring a full Quivr deployment [internal/plugins/devhost/devhost.go:1-6]().

### Devhost Process Management
`devhost.Start` spawns the plugin command, injects environment variables (`QUIVR_PLUGIN_HOST`, `QUIVR_PLUGIN_PORT`, `QUIVR_PLUGIN_MANIFEST`), reserves a free port via `FreePort`, and monitors process health [internal/plugins/devhost/devhost.go:45-176]().

```go
// Options describe how to launch a plugin process.
type Options struct {
	Dir      string    // working directory, normally the plugin directory
	Command  []string  // argv, normally the manifest's run.command
	Manifest string    // manifest path passed as QUIVR_PLUGIN_MANIFEST
	Host     string    // defaults to 127.0.0.1
	Port     int       // 0 picks a free port
	Env      []string  // extra environment entries
	Output   io.Writer // receives the plugin's stdout and stderr; nil discards
}
```
*Cited from [internal/plugins/devhost/devhost.go:52-60]().*

### Fake Plugin Test Stubs
`internal/plugins/devhost/fakeplugin` acts as a language-neutral stand-in for testing the plugin tooling [internal/plugins/devhost/fakeplugin/fakeplugin.go:1-6](). It responds to Plugin Protocol v0 calls based on the `QUIVR_FAKE_PLUGIN_MODE` environment variable (supporting behaviors such as `ok`, `retry`, `terminal`, `hang`, `exit`, and `nondeterministic`) [internal/plugins/devhost/fakeplugin/fakeplugin.go:26-43]().

Sources: [internal/plugins/devhost/devhost.go:1-216](), [internal/plugins/devhost/fakeplugin/fakeplugin.go:1-189]()

---

## 4. CLI Development Commands & Test Harness
Developer commands like `quivr plugin dev` rely on `devhost` to validate discovery responses, check manifest digests, and run compliance fixtures [internal/plugins/devhost/devhost.go:1-6](), [internal/plugins/devhost/devhost_test.go:78-121]().

### Discovery Verification Tests
The `devhost` test suite (`internal/plugins/devhost/devhost_test.go`) validates manifest matching, handling of unexpected exits, and health polling intervals [internal/plugins/devhost/devhost_test.go:78-164]().

```go
func TestDiscoveryIsComparedWithTheManifest(t *testing.T) {
    // Compares manifest digest, Plugin API version, and contributions
}
```
*Cited from [internal/plugins/devhost/devhost_test.go:78-81]().*

Sources: [internal/plugins/devhost/devhost_test.go:1-189]()

---

# Page: First-Party Plugins

# First-Party Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/plugins/write-an-ingestion-plugin.mdx](docs-site/plugins/write-an-ingestion-plugin.mdx)
- [docs-site/run-quivr/catalog.mdx](docs-site/run-quivr/catalog.mdx)
- [docs-site/run-quivr/switch-a-vector-model.mdx](docs-site/run-quivr/switch-a-vector-model.mdx)
- [internal/app/warm.go](internal/app/warm.go)
- [internal/app/warm_test.go](internal/app/warm_test.go)
- [internal/processing/baseline_test.go](internal/processing/baseline_test.go)
- [plugins/core-ingest/README.md](plugins/core-ingest/README.md)
- [plugins/core-ingest/main.go](plugins/core-ingest/main.go)
- [plugins/core-ingest/newsml_test.go](plugins/core-ingest/newsml_test.go)
- [plugins/core-ingest/parity_test.go](plugins/core-ingest/parity_test.go)
- [plugins/core-ingest/tokenizer.go](plugins/core-ingest/tokenizer.go)
- [plugins/core-ingest/tokenizer_test.go](plugins/core-ingest/tokenizer_test.go)
- [plugins/core-ingest/windows.go](plugins/core-ingest/windows.go)
- [plugins/core-retrieve/README.md](plugins/core-retrieve/README.md)
- [plugins/core-retrieve/main.go](plugins/core-retrieve/main.go)
- [plugins/core-retrieve/main_test.go](plugins/core-retrieve/main_test.go)
- [plugins/core-retrieve/quivr-plugin.yaml](plugins/core-retrieve/quivr-plugin.yaml)
- [plugins/hosted-embed/README.md](plugins/hosted-embed/README.md)
- [plugins/hosted-embed/configuration.go](plugins/hosted-embed/configuration.go)
- [plugins/hosted-embed/ingestion.go](plugins/hosted-embed/ingestion.go)
- [plugins/hosted-embed/ingestion_test.go](plugins/hosted-embed/ingestion_test.go)
- [plugins/hosted-embed/main.go](plugins/hosted-embed/main.go)
- [plugins/hosted-embed/provider.go](plugins/hosted-embed/provider.go)
- [plugins/hosted-embed/provider_gate.go](plugins/hosted-embed/provider_gate.go)
- [plugins/hosted-embed/quivr-plugin.yaml](plugins/hosted-embed/quivr-plugin.yaml)
- [plugins/hosted-embed/tokenizer.go](plugins/hosted-embed/tokenizer.go)
- [plugins/hosted-embed/tokenizer_test.go](plugins/hosted-embed/tokenizer_test.go)
- [plugins/newsml-g2/README.md](plugins/newsml-g2/README.md)
- [plugins/newsml-g2/fixtures/multi-item.json](plugins/newsml-g2/fixtures/multi-item.json)
- [plugins/newsml-g2/fixtures/multi-item.xml](plugins/newsml-g2/fixtures/multi-item.xml)
- [plugins/newsml-g2/fixtures/oversized-header.json](plugins/newsml-g2/fixtures/oversized-header.json)
- [plugins/newsml-g2/fixtures/oversized-header.xml](plugins/newsml-g2/fixtures/oversized-header.xml)
- [plugins/newsml-g2/newsml_g2/normalizer.py](plugins/newsml-g2/newsml_g2/normalizer.py)
- [plugins/newsml-g2/pyproject.toml](plugins/newsml-g2/pyproject.toml)
- [plugins/newsml-g2/quivr-plugin.yaml](plugins/newsml-g2/quivr-plugin.yaml)
- [plugins/newsml-g2/tests/data/sample.expected.json](plugins/newsml-g2/tests/data/sample.expected.json)
- [plugins/newsml-g2/tests/test_normalizer.py](plugins/newsml-g2/tests/test_normalizer.py)
- [scripts/core_ingest_plugin.py](scripts/core_ingest_plugin.py)
- [scripts/hosted_tokenizer_smoke.py](scripts/hosted_tokenizer_smoke.py)
- [scripts/plugin_sdk.sh](scripts/plugin_sdk.sh)
- [scripts/prepare_tokenizer.py](scripts/prepare_tokenizer.py)
- [tests/acceptance/connectors_m365_test.go](tests/acceptance/connectors_m365_test.go)

</details>



## Purpose and Scope

This page details the first-party plugins residing in the `plugins/` directory of the Quivr codebase. These plugins implement concrete ingestion, normalization, retrieval, reranking, alerting, and connector capabilities using the public Go and Python plugin protocols without being compiled directly into the core engine binary. Operators configure and pin these plugins via manifests (`quivr-plugin.yaml`) while the engine manages their life cycle, communication boundaries, and validation.

---

## 1. Catalog and Architecture Overview

First-party plugins are isolated processes or extension handlers communicating with the Quivr engine over standardized gRPC/HTTP protocol bindings. They cover multiple subsystem roles: normalizers (`pdf-text`, `newsml-g2`), ingestion and embedding handlers (`core-ingest`, `hosted-embed`), retrieval and reranking (`core-retrieve`, `jev-rerank`), alert evaluation (`alerts`), and data connectors (`rss`, `m365-mail`, `x-list`, `object-storage-archive`, `push-source`).

| Plugin Name | Identifier | Role / Type | Description |
| :--- | :--- | :--- | :--- |
| `newsml-g2` | `newsml-g2` | Normalizer | IPTC NewsML-G2 text items, metadata, and raw XML [docs-site/run-quivr/catalog.mdx:9-12]() |
| `pdf-text` | `pdf-text` | Normalizer | Parses `application/pdf` into one part per page [docs-site/run-quivr/catalog.mdx:9-13]() |
| `alerts` | `alerts` | Alert Rule | Evaluates keyword and meaning alert rules [docs-site/run-quivr/catalog.mdx:9-14]() |
| `core-ingest` | `core.ingest` | Ingestion | Token windows embedded using `multilingual-e5-small` [docs-site/run-quivr/catalog.mdx:9-15]() |
| `hosted-embed` | `hosted.embed` | Ingestion | Configured hosted or OpenAI/Cohere-compatible text model [docs-site/run-quivr/catalog.mdx:9-16]() |
| `core-retrieve` | `core.retrieve` | Retrieval | Default and deep keyword, vector, or hybrid search [docs-site/run-quivr/catalog.mdx:9-17]() |
| `jev-rerank` | `jev.rerank` | Retrieval | Deep Jev re-ranking of hybrid shortlists [docs-site/run-quivr/catalog.mdx:9-18]() |
| `rss` | `connector.rss` | Connector | RSS, Atom, and JSON Feed ingestion [docs-site/run-quivr/catalog.mdx:9-19]() |
| `m365-mail` | `connector.m365_mail` | Connector | Microsoft 365 mailbox folder ingestion [docs-site/run-quivr/catalog.mdx:9-20]() |
| `x-list` | `connector.x_list` | Connector | Post ingestion from X (Twitter) lists [docs-site/run-quivr/catalog.mdx:9-21]() |
| `object-storage-archive` | `connector.object_storage_archive` | Connector | Resumable `tar.gz` and `ZIP` imports from S3 storage [docs-site/run-quivr/catalog.mdx:9-22]() |
| `push-source` | `push-source` | Connector | Versioned text records received via instance tokens [docs-site/run-quivr/catalog.mdx:9-23]() |

Title: Plugin Architecture and Code Space Mapping
```mermaid
graph TD
    Engine["Quivr Engine Runtime"] -->|"RPC / HTTP Boundary"| PluginProcess["First-Party Plugin Process"]
    subgraph CodeSpace ["Code Entity Space"]
        PluginProcess --> Ingester["ingester struct\nplugins/hosted-embed/ingestion.go"]
        PluginProcess --> Config["configuration struct\nplugins/hosted-embed/configuration.go"]
        PluginProcess --> Provider["provider struct\nplugins/hosted-embed/provider.go"]
        PluginProcess --> Tokenizer["localTokenizer struct\nplugins/hosted-embed/tokenizer.go"]
    end
    Ingester -->|SegmentAndEmbed| Provider
    Provider -->|Encode / Tokenize| Tokenizer
```
Sources: [plugins/hosted-embed/README.md:1-127](), [plugins/hosted-embed/ingestion.go:17-42](), [plugins/hosted-embed/configuration.go:17-50](), [plugins/hosted-embed/provider.go:22-30](), [plugins/hosted-embed/tokenizer.go:60-68]()

---

## 2. Ingestion and Hosting Plugins

### Hosted Embedding (`hosted.embed`)
The `hosted.embed` plugin cuts text into segments and embeds them through OpenAI-compatible or Cohere v2 HTTP APIs [plugins/hosted-embed/README.md:1-10](). 

Key configuration parameters and structures include:
- `configuration`: Defines model identifiers, base URLs, authentication modes (`bearer`, `api-key`, `none`), dimensions, and tokenization bounds [plugins/hosted-embed/configuration.go:17-50]().
- `ingester`: Manages memory caching of vectors (`cache` map with least-recently-used eviction), batching via `documentBatcher`, and token counting [plugins/hosted-embed/ingestion.go:17-42]().
- `provider`: Handles HTTP client execution, API request formatting, retries, concurrency limiting via `providerGate`, and telemetry usage logging [plugins/hosted-embed/provider.go:22-30]().

Title: Hosted Embedding Data Flow
```mermaid
graph TD
    Req["quivrplugin.IngestRequest"] --> Ingester["ingester.SegmentAndEmbed\nplugins/hosted-embed/ingestion.go"]
    Ingester --> Packed["c.packedSegments()\nTokenizer Evaluation"]
    Packed --> CacheCheck{"Cache hit?"}
    CacheCheck -->|Yes| ReturnVec["Return Cached Vector"]
    CacheCheck -->|No| Batch["documentBatcher.embed()\nBatch Queue"]
    Batch --> Provider["provider.requestWithCost()\nHTTP POST /embeddings"]
    Provider --> Gate["providerGate.acquire()\nConcurrency Limit"]
    Gate --> Remote["Remote API Provider"]
```
Sources: [plugins/hosted-embed/README.md:1-137](), [plugins/hosted-embed/ingestion.go:68-141](), [plugins/hosted-embed/provider.go:86-178]()

### Tokenizer Integration and Helpers
To ensure accurate length calculation and budgeting, `hosted.embed` and `core-ingest` support hash-pinned Python tokenizers via `localTokenizer` [plugins/hosted-embed/tokenizer.go:60-68](). A bounded pool of helper subprocesses executes python-based tokenization (`tokenizers` library v0.23.2) communicating over stdin/stdout pipes [plugins/hosted-embed/tokenizer.go:110-142]().

Sources: [plugins/hosted-embed/README.md:62-91](), [plugins/hosted-embed/tokenizer.go:1-224](), [scripts/prepare_tokenizer.py:1-76]()

### PDF Normalizer (`pdf-text`)
The `pdf-text` plugin parses `application/pdf` payloads, yielding one body part per page with associated text and metadata extensions (`pdf-text.document`) holding page counts and text page statistics [docs-site/run-quivr/catalog.mdx:24-34](). Damaged or encrypted PDFs are quarantined with diagnostic error codes (`encrypted_pdf`, `corrupt_pdf`) [docs-site/run-quivr/catalog.mdx:24-34]().

### NewsML-G2 Normalizer (`newsml-g2`)
The `newsml-g2` plugin normalizes IPTC NewsML-G2 XML messages and items into structured headline, slugline, and paragraph parts [docs-site/run-quivr/catalog.mdx:36-63](). It exposes metadata extensions (`newsml-g2.document` and `newsml-g2.headers`) while storing the raw XML payload as an un-truncated source blob [docs-site/run-quivr/catalog.mdx:36-63]().

Sources: [docs-site/run-quivr/catalog.mdx:24-64]()

---

## 3. Retrieval and Reranking Plugins

### Core Retrieval (`core.retrieve`)
The `core.retrieve` plugin (`core.retrieve` 1.2.0) implements serving profiles (`default` and `deep`) supporting lexical keyword search, dense vector similarity, and hybrid combinations with configurable weights, depths, and fusion algorithms [docs-site/run-quivr/catalog.mdx:9-17]().

### Jev Reranker (`jev-rerank`)
The `jev-rerank` plugin (`jev.rerank` 1.0.1) provides the `deep` profile capability by applying Jev re-ranking models to an initial hybrid candidate shortlist, complete with an unpaid hybrid fallback mechanism upon failure or timeout [docs-site/run-quivr/catalog.mdx:9-18]().

Title: Retrieval and Reranking Pipeline
```mermaid
graph TD
    Query["Search Query Request"] --> Retrieve["core.retrieve\nDefault / Deep Profiles"]
    Retrieve --> Shortlist["Hybrid Candidate Shortlist"]
    Shortlist --> RerankCheck{"Deep Profile with jev-rerank?"}
    RerankCheck -->|Yes| JevRerank["jev.rerank\nJev Re-ranking Model"]
    JevRerank -->|Fallback on error| Final["Final Ranked Results"]
    RerankCheck -->|No| Final
```
Sources: [docs-site/run-quivr/catalog.mdx:9-18]()

---

## 4. Connectors and Sources

First-party connector plugins ingest external streams and archives into Quivr ingestion pipelines:
- **RSS (`connector.rss`)**: Processes RSS, Atom, and JSON feeds [docs-site/run-quivr/catalog.mdx:18]().
- **Microsoft 365 Mail (`connector.m365_mail`)**: Ingests folders from Microsoft 365 mailboxes [docs-site/run-quivr/catalog.mdx:19]().
- **X List (`connector.x_list`)**: Pulls posts from designated X (Twitter) lists [docs-site/run-quivr/catalog.mdx:20]().
- **Object Storage Archive (`connector.object_storage_archive`)**: Performs resumable tar.gz and ZIP archive imports from S3-compatible prefixes [docs-site/run-quivr/catalog.mdx:21]().
- **Push Source (`push-source`)**: Accepts versioned text records pushed through authenticated instance-token HTTP routes [docs-site/run-quivr/catalog.mdx:22]().

Sources: [docs-site/run-quivr/catalog.mdx:18-23]()

---

## 5. Alerting Engine Plugin

### Alerts Plugin (`alerts`)
The `alerts` plugin (`alerts` 0.4.0) evaluates keyword filters, metadata constraints, and local or hosted meaning alerts [docs-site/run-quivr/catalog.mdx:13,65-90]().

| Alert Kind | Evaluation Mechanism | Requires External API Key? |
| :--- | :--- | :--- |
| `keywords` | Boolean queries and metadata filters | No [docs-site/run-quivr/catalog.mdx:69-72]() |
| `meaning` | Local stored vector similarity checks (`meaning_check: vectors`) | No [docs-site/run-quivr/catalog.mdx:69-73]() |
| `described` | Evaluates natural language descriptions via Jev (or local vectors if configured) | Yes (`TYPESAFE_API_KEY`) [docs-site/run-quivr/catalog.mdx:69-74]() |
| `keywords_or_meaning` / `keywords_and_meaning` | Combined keyword and meaning checks with explicit `meaning_check` settings | Optional (depends on check type) [docs-site/run-quivr/catalog.mdx:69-75]() |

Sources: [docs-site/run-quivr/catalog.mdx:13,65-90]()

---

# Page: Quivr Search Web App

# Quivr Search Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quivr-search/README.md](quivr-search/README.md)
- [quivr-search/feed.mjs](quivr-search/feed.mjs)
- [quivr-search/package-lock.json](quivr-search/package-lock.json)
- [quivr-search/package.json](quivr-search/package.json)
- [quivr-search/server.mjs](quivr-search/server.mjs)
- [quivr-search/src/App.tsx](quivr-search/src/App.tsx)
- [quivr-search/src/components/feed/FeedPage.tsx](quivr-search/src/components/feed/FeedPage.tsx)
- [quivr-search/src/components/feed/Reader.tsx](quivr-search/src/components/feed/Reader.tsx)
- [quivr-search/src/components/feed/SideColumn.tsx](quivr-search/src/components/feed/SideColumn.tsx)
- [quivr-search/src/dashboard.css](quivr-search/src/dashboard.css)
- [quivr-search/src/lib/feed.ts](quivr-search/src/lib/feed.ts)
- [quivr-search/src/lib/search.ts](quivr-search/src/lib/search.ts)
- [quivr-search/src/vite-env.d.ts](quivr-search/src/vite-env.d.ts)
- [quivr-search/tests/dashboard.spec.ts](quivr-search/tests/dashboard.spec.ts)
- [quivr-search/tests/feed.spec.ts](quivr-search/tests/feed.spec.ts)
- [quivr-search/tests/server.test.mjs](quivr-search/tests/server.test.mjs)
- [scripts/demo.py](scripts/demo.py)

</details>



Overview of the `quivr-search` Node/React facade and dashboard sitting in front of the engine [quivr-search/README.md:1-3](). This page covers the architecture of the web application layer, which provides a monitoring dashboard [quivr-search/README.md:3](), ingestion handlers, live Server-Sent Events (SSE) change streams, and explorer tools. 

For details, see the child pages:
- [Facade Server](#7.1) — server.mjs auth/session cookies, proxying to `QUIVR_API_URL`, SSE multiplexing, feed.mjs catalog hydration and resync, explore.mjs, admin.mjs, alerts.mjs, caching and CSRF protections.
- [React UI Components](#7.2) — App.tsx view switching, Feed/Alerts/Sources/Admin/Explorer views, lib/ clients, styling and theme, RailIcons and shared ui.tsx.
- [Frontend Testing](#7.3) — node:test server suites, Playwright specs (dashboard, feed, explorer, connectors, admin-health-live), journeys e2e config, fake engine harness, perf scripts.

---

## Architecture Overview

The Quivr Search application (`quivr-search/`) bridges browser clients to the underlying Go engine through an isomorphic Node.js facade (`server.mjs`) [quivr-search/server.mjs:1-3]() and a React 19 single-page application (`src/App.tsx`) [quivr-search/src/App.tsx:1-12](). Engine credentials (`QUIVR_API_KEY`) and internal topology remain strictly server-side, protecting downstream components from direct browser exposure [quivr-search/server.mjs:1]().

```mermaid
title "Quivr Search Request Flow"
graph TD
  Browser["Browser Client (React / Vite)"] -->|"/v0/* or /demo/*"| Facade["Facade Server (server.mjs)"]
  Facade -->|"Proxy / Resync / SSE Multiplex"| Engine["Quivr Go Core Engine (QUIVR_API_URL)"]
  
  subgraph "Facade Subsystems"
    Facade --> Feed["feed.mjs (Catalog & Feed)"]
    Facade --> Explore["explore.mjs (Explorer & Facets)"]
    Facade --> Admin["admin.mjs (Admin & Metrics)"]
    Facade --> Alerts["alerts.mjs (Alerts & Matches)"]
  end

  classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class Browser,Facade,Engine primary;
```
Sources: [quivr-search/README.md:1-15](), [quivr-search/server.mjs:1-176]()

---

## Subsystem Summary

### 1. Facade Server (`server.mjs`)
The Node.js backend handles session cookies, proxies requests to `QUIVR_API_URL`, manages SSE multiplexing, coordinates catalog resynchronization, and enforces CSRF and same-origin policies. For implementation details, see [Facade Server](#7.1).

### 2. React UI Components (`src/App.tsx`)
Built with React 19 and Vite, the frontend features a slim navigation rail, view routing (`Feed`, `Alerts`, `Sources`, `Admin`, and `Explorer`), and unified state management libraries. For UI layouts and styling paradigms, see [React UI Components](#7.2).

### 3. Frontend Testing Framework (`tests/`)
Comprises `node:test` server test suites, Playwright functional specs against real or fake engine harnesses (`tests/dashboard.spec.ts`), end-to-end user journeys, and bundle performance regression metrics. For testing methodologies, see [Frontend Testing](#7.3).

```mermaid
title "Frontend Component to Code Entity Mapping"
graph LR
  UI["React View (App.tsx)"] --> APIClient["HTTP Client (src/lib/search.ts)"]
  APIClient --> FacadeRoute["Facade Route (server.mjs)"]
  FacadeRoute --> CoreAPI["Engine API Handler"]

  classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class UI,APIClient,FacadeRoute,CoreAPI code;
```
Sources: [quivr-search/server.mjs:1-50](), [quivr-search/src/App.tsx:1-100](), [quivr-search/src/lib/search.ts:1-77]()

---

# Page: Facade Server

# Facade Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quivr-search/README.md](quivr-search/README.md)
- [quivr-search/admin.mjs](quivr-search/admin.mjs)
- [quivr-search/explore.mjs](quivr-search/explore.mjs)
- [quivr-search/feed.mjs](quivr-search/feed.mjs)
- [quivr-search/server.mjs](quivr-search/server.mjs)
- [quivr-search/src/App.tsx](quivr-search/src/App.tsx)
- [quivr-search/src/admin.css](quivr-search/src/admin.css)
- [quivr-search/src/assets/quivr-tree.png](quivr-search/src/assets/quivr-tree.png)
- [quivr-search/src/components/RailIcons.tsx](quivr-search/src/components/RailIcons.tsx)
- [quivr-search/src/components/admin/AdminView.tsx](quivr-search/src/components/admin/AdminView.tsx)
- [quivr-search/src/components/admin/TimelinePanel.tsx](quivr-search/src/components/admin/TimelinePanel.tsx)
- [quivr-search/src/components/explorer/ExplorerView.tsx](quivr-search/src/components/explorer/ExplorerView.tsx)
- [quivr-search/src/components/explorer/Facets.tsx](quivr-search/src/components/explorer/Facets.tsx)
- [quivr-search/src/components/explorer/Timeline.tsx](quivr-search/src/components/explorer/Timeline.tsx)
- [quivr-search/src/components/feed/FeedPage.tsx](quivr-search/src/components/feed/FeedPage.tsx)
- [quivr-search/src/components/feed/Reader.tsx](quivr-search/src/components/feed/Reader.tsx)
- [quivr-search/src/components/feed/SideColumn.tsx](quivr-search/src/components/feed/SideColumn.tsx)
- [quivr-search/src/dashboard.css](quivr-search/src/dashboard.css)
- [quivr-search/src/explorer.css](quivr-search/src/explorer.css)
- [quivr-search/src/lib/admin.ts](quivr-search/src/lib/admin.ts)
- [quivr-search/src/lib/explore.ts](quivr-search/src/lib/explore.ts)
- [quivr-search/src/lib/feed.ts](quivr-search/src/lib/feed.ts)
- [quivr-search/src/lib/search.ts](quivr-search/src/lib/search.ts)
- [quivr-search/src/lib/theme.ts](quivr-search/src/lib/theme.ts)
- [quivr-search/src/usage.css](quivr-search/src/usage.css)
- [quivr-search/tests/admin.test.mjs](quivr-search/tests/admin.test.mjs)
- [quivr-search/tests/dashboard.spec.ts](quivr-search/tests/dashboard.spec.ts)
- [quivr-search/tests/explore.test.mjs](quivr-search/tests/explore.test.mjs)
- [quivr-search/tests/explorer.spec.ts](quivr-search/tests/explorer.spec.ts)
- [quivr-search/tests/fake-engine.ts](quivr-search/tests/fake-engine.ts)
- [quivr-search/tests/feed.spec.ts](quivr-search/tests/feed.spec.ts)
- [quivr-search/tests/server.test.mjs](quivr-search/tests/server.test.mjs)
- [scripts/demo.py](scripts/demo.py)

</details>



## Purpose and Scope

The Facade Server (`server.mjs`) is a Node.js-based HTTP gateway and monitoring dashboard backend deployed in front of the Quivr Go engine (`QUIVR_API_URL`) [quivr-search/server.mjs:21](). It shields raw administrative keys (`QUIVR_API_KEY`) [quivr-search/server.mjs:22]() from browser clients, isolates access to authorized demo corpora [quivr-search/server.mjs:33-36](), multiplexes Server-Sent Events (SSE) for real-time content feeds, and serves specialized backend routes for exploration (`explore.mjs`), administrative rollups (`admin.mjs`), and alerts (`alerts.mjs`). 

Sources: `quivr-search/server.mjs:1-36`

---

## Authentication, Session Cookies, and CSRF Protection

The facade manages user authentication locally using secure session cookies backed by a shared password configuration (`DEMO_PASSWORD`) [quivr-search/server.mjs:23](). Credentials and upstream API keys never leave the server boundary [quivr-search/server.mjs:1]().

```
+---------+         POST /demo/login         +---------------+          Forward API Key         +-------------------+
| Browser | -------------------------------> | server.mjs    | -------------------------------> | Quivr Go Engine   |
|         | <------------------------------- | (Facade HTTP) | <------------------------------- | (QUIVR_API_URL)   |
+---------+          Session Cookie          +---------------+          Response Data           +-------------------+
```

Mutating HTTP requests (POST, PUT, DELETE) are restricted via strict same-origin and request-header validations to mitigate Cross-Site Request Forgery (CSRF). Client applications interact with session endpoints through helper utilities defined in `quivr-search/src/lib/search.ts` [quivr-search/src/lib/search.ts:78-80]().

Sources: `quivr-search/server.mjs:1-36`, `quivr-search/src/lib/search.ts:78-80`

---

## Upstream Proxying and Route Fencing

The facade intercepts calls from the client application and proxies them to the core engine while enforcing strict corpus boundaries. Requests targeting out-of-corpus resources are intercepted and resolved locally or dropped with `404` or `503` error codes to prevent data leakage across private corpora [quivr-search/tests/server.test.mjs:13-60]().

```mermaid
graph TD
    Client["Browser Client"] -->|"/v0/records/*"| Server["server.mjs Proxy Handler"]
    Server -->|Check Corpus Scope| Fencing{"Within Demo Corpora?"}
    Fencing -->|Yes| Core["Quivr Engine (QUIVR_API_URL)"]
    Fencing -->|No| Block["Return 404 / 503"]
```
*Diagram 1: Upstream Proxying and Fencing Architecture*

Sources: `quivr-search/server.mjs:33-47`, `quivr-search/tests/server.test.mjs:13-60`

---

## SSE Multiplexing and Feed Catalog Hydration

Real-time content ingestion is handled by `feed.mjs`, which polls or streams change feeds from the core engine, maintains an in-memory catalog index (`catalog.mjs`), and multiplexes events over SSE connections to connected browser clients.

```mermaid
graph TD
    CoreChange["Quivr /v0/changes SSE"] -->|Stream Events| FeedEngine["feed.mjs"]
    FeedEngine -->|Update Index| Catalog["catalog.mjs In-Memory Index"]
    FeedEngine -->|Multiplex Stream| SSEClient["Browser EventSource Client"]
```
*Diagram 2: Feed Catalog Hydration and SSE Multiplexing*

Sources: `quivr-search/server.mjs:127-166`, `quivr-search/feed.mjs`

---

## Explorer, Admin, and Alert Subsystems

The facade aggregates data from multiple engine endpoints to power specialized dashboard views:
- **Explorer (`explore.mjs`)**: Translates frontend metadata filters into engine predicate payloads (`POST /v0/search` and `POST /v0/facets`), computes timeline distributions, and manages document version histories [quivr-search/explore.mjs:1-39]().
- **Admin (`admin.mjs`)**: Consumes step rollups (`GET /v0/admin/stats/steps`) and ingestion queues to calculate p95 processing latencies, system throughput, and quarantine metrics [quivr-search/admin.mjs:1-47]().
- **Alerts (`alerts.mjs`)**: Manages keyword and described alert subscriptions bound to the demo corpus.

Sources: `quivr-search/explore.mjs:1-52`, `quivr-search/admin.mjs:1-47`, `quivr-search/server.mjs:10-18`

---

# Page: React UI Components

# React UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quivr-search/admin.mjs](quivr-search/admin.mjs)
- [quivr-search/alerts.mjs](quivr-search/alerts.mjs)
- [quivr-search/explore.mjs](quivr-search/explore.mjs)
- [quivr-search/src/admin.css](quivr-search/src/admin.css)
- [quivr-search/src/alerts.css](quivr-search/src/alerts.css)
- [quivr-search/src/assets/quivr-tree.png](quivr-search/src/assets/quivr-tree.png)
- [quivr-search/src/components/RailIcons.tsx](quivr-search/src/components/RailIcons.tsx)
- [quivr-search/src/components/admin/AdminView.tsx](quivr-search/src/components/admin/AdminView.tsx)
- [quivr-search/src/components/admin/TimelinePanel.tsx](quivr-search/src/components/admin/TimelinePanel.tsx)
- [quivr-search/src/components/alerts/AlertsView.tsx](quivr-search/src/components/alerts/AlertsView.tsx)
- [quivr-search/src/components/alerts/CaughtItem.tsx](quivr-search/src/components/alerts/CaughtItem.tsx)
- [quivr-search/src/components/alerts/DescribedNote.tsx](quivr-search/src/components/alerts/DescribedNote.tsx)
- [quivr-search/src/components/connectors/ConnectorsView.tsx](quivr-search/src/components/connectors/ConnectorsView.tsx)
- [quivr-search/src/components/connectors/SourceList.tsx](quivr-search/src/components/connectors/SourceList.tsx)
- [quivr-search/src/components/explorer/ExplorerView.tsx](quivr-search/src/components/explorer/ExplorerView.tsx)
- [quivr-search/src/components/explorer/Facets.tsx](quivr-search/src/components/explorer/Facets.tsx)
- [quivr-search/src/components/explorer/Preview.tsx](quivr-search/src/components/explorer/Preview.tsx)
- [quivr-search/src/components/explorer/Timeline.tsx](quivr-search/src/components/explorer/Timeline.tsx)
- [quivr-search/src/components/explorer/WireList.tsx](quivr-search/src/components/explorer/WireList.tsx)
- [quivr-search/src/components/ui.tsx](quivr-search/src/components/ui.tsx)
- [quivr-search/src/explorer.css](quivr-search/src/explorer.css)
- [quivr-search/src/lib/admin.ts](quivr-search/src/lib/admin.ts)
- [quivr-search/src/lib/alerts.ts](quivr-search/src/lib/alerts.ts)
- [quivr-search/src/lib/explore.ts](quivr-search/src/lib/explore.ts)
- [quivr-search/src/lib/numbers.ts](quivr-search/src/lib/numbers.ts)
- [quivr-search/src/lib/theme.ts](quivr-search/src/lib/theme.ts)
- [quivr-search/src/main.tsx](quivr-search/src/main.tsx)
- [quivr-search/src/styles.css](quivr-search/src/styles.css)
- [quivr-search/src/usage.css](quivr-search/src/usage.css)
- [quivr-search/tests/admin.test.mjs](quivr-search/tests/admin.test.mjs)
- [quivr-search/tests/alerts.spec.ts](quivr-search/tests/alerts.spec.ts)
- [quivr-search/tests/alerts.test.mjs](quivr-search/tests/alerts.test.mjs)
- [quivr-search/tests/explore.test.mjs](quivr-search/tests/explore.test.mjs)
- [quivr-search/tests/explorer.spec.ts](quivr-search/tests/explorer.spec.ts)
- [quivr-search/tests/fake-engine.ts](quivr-search/tests/fake-engine.ts)

</details>



This page documents the architecture and implementation of the React-based frontend facade (`quivr-search`), which provides the user interface for Quivr 2. It covers view switching managed by `App.tsx`, the primary application views (Feed, Alerts, Sources, Admin, and Explorer), client-side data fetching and state modules under `src/lib/`, the design token and theming system (`styles.css`), and shared UI primitives (`ui.tsx` and `RailIcons.tsx`).

---

## 7.2.1 App.tsx and View Switching

The application root (`App.tsx`) manages global layout state, active view switching, user authentication sessions, and synchronization between browser history state and internal view components. View switching is driven by URL query parameters (such as `?view=explorer`, `?view=alerts`, or `?view=admin`), allowing deep-linking and state preservation across page reloads.

```mermaid
graph TD
    subgraph "Browser Space"
      A[URLSearchParams] -->|Initial State| B[App.tsx]
      B -->|onState Callback| C[History PushState]
    end
    subgraph "Code Entity Space"
      B -->|View Switch| D[ExplorerView.tsx]
      B -->|View Switch| E[AdminView.tsx]
      B -->|View Switch| F[AlertsView.tsx]
      B -->|View Switch| G[ConnectorsView.tsx]
    end
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```
*Diagram 1: View Routing and State Synchronization across `App.tsx` and sub-views.*

Sources: `quivr-search/src/components/explorer/ExplorerView.tsx:75-90`(), `quivr-search/src/explorer.css:6-24`()

---

## 7.2.2 Core Views: Feed, Alerts, Sources, Admin, and Explorer

The Quivr user interface is organized around five operational views:

1. **Feed (`feed.mjs`)**: Displays the continuous content stream, consuming live updates via Server-Sent Events (SSE) and hydrating catalog items.
2. **Alerts (`AlertsView.tsx`)**: Manages keyword and described alert subscriptions, previewing expressions against historical data and tracking matches [quivr-search/tests/alerts.spec.ts:58-103]().
3. **Sources (`ConnectorsView.tsx` & `SourceList.tsx`)**: Configures ingestion connectors (RSS, object storage, webhooks), schedules polling intervals, and monitors health policies.
4. **Admin (`AdminView.tsx` & `TimelinePanel.tsx`)**: Provides real-time visibility into ingestion step rollups, latency metrics (received-to-searchable p95), throughput histograms, and quarantined versions [quivr-search/admin.mjs:71-111]().
5. **Explorer (`ExplorerView.tsx`)**: Implements a faceted reading room for corpus documents, complete with an interactive timeline histogram and document preview panel [quivr-search/src/components/explorer/ExplorerView.tsx:41-74]().

```mermaid
graph TD
    subgraph "Core Views"
      EV[ExplorerView.tsx] -->|Facets & Search| ES[explore.ts]
      AV[AdminView.tsx] -->|Rollups & KPIs| AM[admin.mjs]
      ALV[AlertsView.tsx] -->|Subscriptions| ALS[alerts.ts]
      CV[ConnectorsView.tsx] -->|Sources & Health| SL[SourceList.tsx]
    end

    style EV fill:none,stroke:none
    style ES fill:none,stroke:none
    style AV fill:none,stroke:none
    style AM fill:none,stroke:none
    style ALV fill:none,stroke:none
    style ALS fill:none,stroke:none
    style CV fill:none,stroke:none
    style SL fill:none,stroke:none
```
*Diagram 2: Relationship between React view components and their supporting client libraries.*

Sources: `quivr-search/admin.mjs:71-111](), [quivr-search/src/components/explorer/ExplorerView.tsx:41-74](), [quivr-search/tests/alerts.spec.ts:58-103`()

---

## 7.2.3 Client Modules in `lib/`

The frontend communicates with the facade server and engine through specialized client modules located in `src/lib/`:

* **`explore.ts`**: Translates user UI selections into structured metadata predicates (`predicatesOf`), handles UTC period bounds calculation (`periodBounds`), and structures exploration queries [quivr-search/src/lib/explore.ts:121-179]().
* **`search.ts`**: Provides low-level fetch wrappers and error classification for search queries.
* **`feed.ts`**: Manages change-feed subscriptions and real-time SSE multiplexing.
* **`admin.ts`**: Computes time-series aggregations, step failure states, and percentile limits.
* **`alerts.ts`**: Interfaces with subscription management and preview endpoints.

Sources: `quivr-search/src/lib/explore.ts:121-179](), [quivr-search/src/lib/explore.ts:1-5`()

---

## 7.2.4 Styling, Design Tokens, and Theming

The user interface uses a unified design system implemented in `src/styles.css` and modular component stylesheets like `src/explorer.css`. 

* **Typography**: Uses the *Geist* variable font family served locally to comply with strict Content Security Policy (CSP) rules [quivr-search/src/styles.css:1-10]().
* **Design Tokens**: Color palettes, spacing scales (based on a 4px grid), border radii, and motion curves are defined as CSS variables on `:root` [quivr-search/src/styles.css:13-80]().
* **Theming**: Supports light and dark modes natively via CSS media queries (`prefers-color-scheme`) and manual overrides using `[data-theme="dark"]` or `[data-theme="light"]` attributes on the root HTML element [quivr-search/src/styles.css:81-132]().

Sources: `quivr-search/src/styles.css:1-132](), [quivr-search/src/explorer.css:1-13`()

---

## 7.2.5 Shared Components: `RailIcons` and `ui.tsx`

Shared UI primitives and navigation assets ensure visual consistency across all views:

* **`ui.tsx`**: Exports reusable layout and status primitives such as `EmptyState`, `Notice`, `InBar`, and structural card containers.
* **`RailIcons.tsx`**: Renders SVG icons used in the primary navigation rail for switching between Feed, Explorer, Alerts, Sources, and Admin views.

Sources: `quivr-search/src/components/explorer/ExplorerView.tsx:20-20](), [quivr-search/src/styles.css:258-288`()

---

# Page: Frontend Testing

# Frontend Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quivr-search/AGENTS.md](quivr-search/AGENTS.md)
- [quivr-search/explore.mjs](quivr-search/explore.mjs)
- [quivr-search/journeys/.gitignore](quivr-search/journeys/.gitignore)
- [quivr-search/journeys/e2e.config.ts](quivr-search/journeys/e2e.config.ts)
- [quivr-search/journeys/package-lock.json](quivr-search/journeys/package-lock.json)
- [quivr-search/journeys/package.json](quivr-search/journeys/package.json)
- [quivr-search/journeys/support/model.ts](quivr-search/journeys/support/model.ts)
- [quivr-search/journeys/support/password.ts](quivr-search/journeys/support/password.ts)
- [quivr-search/journeys/tests/auth.setup.e2e.ts](quivr-search/journeys/tests/auth.setup.e2e.ts)
- [quivr-search/journeys/tests/feed.e2e.ts](quivr-search/journeys/tests/feed.e2e.ts)
- [quivr-search/src/components/connectors/useSubmit.ts](quivr-search/src/components/connectors/useSubmit.ts)
- [quivr-search/src/components/explorer/ExplorerView.tsx](quivr-search/src/components/explorer/ExplorerView.tsx)
- [quivr-search/src/components/explorer/Facets.tsx](quivr-search/src/components/explorer/Facets.tsx)
- [quivr-search/src/components/explorer/Timeline.tsx](quivr-search/src/components/explorer/Timeline.tsx)
- [quivr-search/src/explorer.css](quivr-search/src/explorer.css)
- [quivr-search/src/lib/explore.ts](quivr-search/src/lib/explore.ts)
- [quivr-search/tests/admin-health-live.spec.ts](quivr-search/tests/admin-health-live.spec.ts)
- [quivr-search/tests/alertStats.spec.ts](quivr-search/tests/alertStats.spec.ts)
- [quivr-search/tests/connectors.spec.ts](quivr-search/tests/connectors.spec.ts)
- [quivr-search/tests/explore.test.mjs](quivr-search/tests/explore.test.mjs)
- [quivr-search/tests/explorer.spec.ts](quivr-search/tests/explorer.spec.ts)
- [quivr-search/tests/fake-engine.ts](quivr-search/tests/fake-engine.ts)
- [quivr-search/tests/sources.spec.ts](quivr-search/tests/sources.spec.ts)

</details>



The purpose and scope of this page cover the testing architecture of the Quivr Search Node/React facade (`quivr-search`). This encompasses server-side test suites driven by `node:test` [quivr-search/tests/explore.test.mjs:1-142](), browser-based acceptance specs executed via Playwright (`explorer.spec.ts`, `connectors.spec.ts`, `admin-health-live.spec.ts`) [quivr-search/tests/explorer.spec.ts:1-42](), end-to-end user journey configurations, the in-memory `fake-engine` harness [quivr-search/tests/fake-engine.ts:1-50](), and performance verification scripts.

---

## Server-Side Facade Testing (`node:test`)

Server-side verification for transport logic, data normalization, facet computation, and URL parameter decoding is implemented using Node's native test runner (`node:test`) alongside `node:assert` [quivr-search/tests/explore.test.mjs:1-10](). These unit suites validate the facade modules without spinning up a full browser environment.

For instance, `quivr-search/tests/explore.test.mjs` verifies the server-side `createExplorer` module [quivr-search/tests/explore.test.mjs:3-3](). It evaluates how the facade handles upstream degradation flags (such as `vectors_unavailable`), translates structural error codes like `unsupported_search` into localized messaging [quivr-search/tests/explore.test.mjs:13-33](), and computes date histograms across dynamic time intervals (`day`, `month`, `year`) [quivr-search/tests/explore.test.mjs:89-138]().

```mermaid
title "Facade Test Flow To Code Entities"
graph TD
    A["TestRunner [explore.test.mjs]"] -->|Calls| B["createExplorer [explore.mjs]"]
    B -->|Invokes| C["predicatesOf [explore.mjs]"]
    B -->|Invokes| D["windowOf [explore.mjs]"]
    B -->|Mocks Upstream| E["Upstream Router [/v0/search]"]
    E -->|Returns Response| B
    B -->|Asserts Behavior| F["Assertion Engine [assert/strict]"]
```
Sources: [quivr-search/tests/explore.test.mjs:1-142](), [quivr-search/explore.mjs:1-167]()

---

## Playwright Spec Architecture

Browser-driven functional validation is organized into specialized Playwright specification suites located under `quivr-search/tests/`. These test real DOM interactions, client-side state transitions, and asynchronous network sync against both mock and live backends.

### Explorer and Dashboard Specs
`explorer.spec.ts` exercises the Explorer reading room interface (`ExplorerView.tsx`), validating corpus switching, facet rendering, pill generation, and filter exclusions (`excluded_corpora`) [quivr-search/tests/explorer.spec.ts:5-133](). The tests intercept HTTP GET and POST requests to assert that the UI correctly serializes query parameters and updates the address state (`ExplorerState`) [quivr-search/src/lib/explore.ts:184-193]().

```mermaid
title "Playwright Explorer Spec Execution Flow"
graph TD
    A["Playwright Test [explorer.spec.ts]"] -->|Navigates| B["ExplorerView [ExplorerView.tsx]"]
    B -->|Reads State| C["readState [explore.ts]"]
    B -->|Computes Predicates| D["predicatesOf [explore.ts]"]
    B -->|Fetches Facets| E["useFacetCounts [useFacetCounts.ts]"]
    E -->|Requests| F["Fake Engine [/demo/explore]"]
    F -->|Returns Payload| B
    B -->|Updates DOM| G["DOM Assertions [Playwright expect]"]
```
Sources: [quivr-search/tests/explorer.spec.ts:1-133](), [quivr-search/src/lib/explore.ts:161-179](), [quivr-search/src/components/explorer/ExplorerView.tsx:48-140]()

### Connectors and Sources Specs
`connectors.spec.ts` and `sources.spec.ts` test connector creation, schedule configurations, health polling, and security constraints [quivr-search/tests/connectors.spec.ts:59-152](), [quivr-search/tests/sources.spec.ts:52-91](). A key utility function, `expectNoSecret()`, inspects document markup, active form values, and web storage (`sessionStorage`, `localStorage`) to guarantee that sensitive credential tokens (such as API keys or passwords) do not leak into client-side stores or rendered HTML [quivr-search/tests/connectors.spec.ts:24-37]().

Sources: [quivr-search/tests/connectors.spec.ts:1-167](), [quivr-search/tests/sources.spec.ts:1-165]()

---

## The Fake Engine Harness

To support fast, deterministic dashboard and explorer specs without relying on external databases or live engine services, `quivr-search/tests/fake-engine.ts` implements an in-memory test harness [quivr-search/tests/fake-engine.ts:1-50](). 

The `fakeEngine` helper boots a local Node `http` server that intercepts all `/demo/*` and `/v0/*` requests made by the browser bundle [quivr-search/tests/fake-engine.ts:1-8](). It maintains a synthetic workspace containing structured `Article` records, metadata extension fields, alert definitions, and connector instances [quivr-search/tests/fake-engine.ts:24-150](). It also provisions a local Server-Sent Events (SSE) endpoint to simulate real-time article ingestion streams during test execution [quivr-search/tests/fake-engine.ts:1-4]().

```mermaid
title "Fake Engine Harness Architecture"
graph TD
    A["Playwright Test Run"] -->|Boots| B["fakeEngine [fake-engine.ts]"]
    B -->|Spawns| C["Node HTTP Server [http.createServer]"]
    C -->|Intercepts Routes| D["/demo/* & /v0/*"]
    D -->|Queries Workspace| E["In-Memory Article Workspace"]
    D -->|Streams Events| F["Local SSE Server"]
    A -->|Asserts UI via Browser| G["Playwright Page Object"]
```
Sources: [quivr-search/tests/fake-engine.ts:1-150]()

---

## End-to-End Journeys Configuration

End-to-end user workflows are structured within the `quivr-search/journeys/` directory, managed via dedicated Playwright configuration (`journeys/e2e.config.ts`) and setup suites (`auth.setup.e2e.ts`) [quivr-search/journeys/e2e.config.ts:1-1](), [quivr-search/journeys/tests/auth.setup.e2e.ts:1-1](). 

The journey configuration defines multi-stage environments where authentication cookies and session state are provisioned prior to running high-level user flows (such as feed consumption, source management, and search queries) in `feed.e2e.ts` [quivr-search/journeys/tests/feed.e2e.ts:1-1]().

Sources: [quivr-search/journeys/e2e.config.ts:1-1](), [quivr-search/journeys/tests/auth.setup.e2e.ts:1-1](), [quivr-search/journeys/tests/feed.e2e.ts:1-1]()

---

## Performance, Health, and Analytics Specs

Integration specs like `admin-health-live.spec.ts` verify telemetry reporting, ingestion bottlenecks, and worker health rollups against a live engine instance [quivr-search/tests/admin-health-live.spec.ts:8-145](). 

These specs perform the following validation steps:
1. Inject records directly through the `/v0/records` ingestion endpoint using idempotency keys [quivr-search/tests/admin-health-live.spec.ts:29-46]().
2. Poll ingestion receipts (`/v0/ingestion-receipts/{receipt}`) until `availability.searchable` becomes `true` [quivr-search/tests/admin-health-live.spec.ts:107-116]().
3. Query admin metrics (`/demo/admin/stats/steps` and `/demo/admin/stats/plugins`) to confirm that latency step summaries (`materialized`, `segmented`, `retrieval_ready`) and plugin operation counts publish correctly [quivr-search/tests/admin-health-live.spec.ts:60-106]().
4. Assert that the Admin view renders correct bottleneck cards (`Goulots par étape`) and operational plugin status badges [quivr-search/tests/admin-health-live.spec.ts:118-145]().

Sources: [quivr-search/tests/admin-health-live.spec.ts:1-145]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/infrastructure.json](deploy/infrastructure.json)
- [deploy/infrastructure.md](deploy/infrastructure.md)
- [deploy/infrastructure.py](deploy/infrastructure.py)
- [deploy/postgres/check-settings.sql](deploy/postgres/check-settings.sql)
- [deploy/postgres/defaults.sh](deploy/postgres/defaults.sh)
- [deploy/postgres/report.sql](deploy/postgres/report.sql)
- [deploy/postgres/start.sh](deploy/postgres/start.sh)
- [deploy/railway/infrastructure.py](deploy/railway/infrastructure.py)
- [docs-site/docs.json](docs-site/docs.json)
- [docs-site/run-quivr/deploy.mdx](docs-site/run-quivr/deploy.mdx)
- [docs-site/run-quivr/scale-quivr.mdx](docs-site/run-quivr/scale-quivr.mdx)
- [docs/inventory.toml](docs/inventory.toml)
- [docs/start/contributor.md](docs/start/contributor.md)
- [docs/start/functional.md](docs/start/functional.md)
- [internal/adapters/postgres/searchable_test.go](internal/adapters/postgres/searchable_test.go)
- [scripts/test_infrastructure.py](scripts/test_infrastructure.py)
- [scripts/test_postgres_start.py](scripts/test_postgres_start.py)

</details>



The purpose of this page is to provide a high-level overview of Quivr 2's deployment architecture, infrastructure profiles, runtime operations, and runtime targets. Quivr runs a single `quivr` binary capable of acting as an API server (`quivr api`), a background processor (`quivr worker`), or a schema initializer (`quivr migrate`), operating alongside backing dependencies (PostgreSQL, Weaviate, Temporal, and S3-compatible object storage) and independent HTTP plugins [docs-site/run-quivr/deploy.mdx:8-24]().

For detailed deployment guides and runbooks, refer to the child pages:
- [Railway Deployment](#8.1) — covers `deploy/railway` configuration translation, sidecar supervision, and CLI deployment workflows.
- [Compose and Single-Machine Installs](#8.2) — covers `deploy/compose` and single-machine initialization scripts (`setup.py`), pinned digests, and `.env` generation.
- [Infrastructure Profiles and Scaling](#8.3) — covers `deploy/infrastructure.py` and `deploy/infrastructure.json` resolution, sizing profiles, and the `quivr-autoscaler` policy.
- [Observability and Runbooks](#8.4) — covers health/readiness/metrics probes, OpenTelemetry, `/v0/admin/queues`, and quarantine handling.
- [Hosted Embedding Services](#8.5) — covers `deploy/modal`, EmbeddingGemma integration, and provider tokenization/warming paths.

```mermaid
flowchart TD
    subgraph "DeploymentTargets"
        Compose["compose.yaml<br/>deploy/compose/compose.yaml"]
        Railway["railwayServices<br/>deploy/railway/"]
        Single["singleMachine<br/>deploy/single-machine/"]
    end
    subgraph "EngineAndBackingServices"
        Migrate["quivrMigrate<br/>cmd/quivr/"]
        Api["quivrApi<br/>internal/transport/httpapi"]
        Worker["quivrWorker<br/>internal/orchestration/temporal"]
        Postgres[(PostgreSQL)]
        Weaviate[(Weaviate)]
    end
    Compose --> Migrate
    Railway --> Migrate
    Single --> Migrate
    Migrate --> Postgres
    Migrate --> Weaviate
    Api --> Postgres
    Worker --> Weaviate
```
*Figure 1: Deployment targets mapping to engine commands and backing stores.*

Sources: `docs-site/run-quivr/deploy.mdx:8-24()`, `deploy/infrastructure.json:1-50()`

---

## 8.1 Railway Deployment

Railway deployments orchestrate Quivr components using automated configuration translations and sidecar supervision defined in `deploy/railway`. This target packages core API, worker, text embedding inference (TEI), SeaweedFS object storage, and PostgreSQL services into managed containers using specialized Dockerfiles and a `services.json` specification. 

For full details on service provisioning, environment translation, and public health checks, see [Railway Deployment](#8.1).

Sources: `docs-site/run-quivr/deploy.mdx:68-82()`, `docs/inventory.toml:76-77()`

---

## 8.2 Compose and Single-Machine Installs

Single-machine and local containerized installations rely on the assets under `deploy/compose` and `deploy/single-machine`. The `setup.py` utility handles initialization, environment preparation (`.env` generation), and upgrade sequencing. Services use pinned image digests for supply-chain reproducibility and enforce strict PostgreSQL connection sizing and tuning during startup [docs-site/run-quivr/single-machine.mdx]().

For step-by-step instructions on running a complete CPU evaluation stack, generating environment configs, and executing reset-and-reload workflows, see [Compose and Single-Machine Installs](#8.2).

```mermaid
flowchart LR
    SetupPy["setup.py<br/>deploy/single-machine/"] --> EnvGen["dotEnvGen<br/>deploy/compose/"]
    EnvGen --> ComposeYaml["composeYaml<br/>deploy/compose/compose.yaml"]
    ComposeYaml --> PostgresInit["postgresInit<br/>deploy/postgres/start.sh"]
    PostgresInit --> QuivrStart["quivrMigrate<br/>cmd/quivr/"]
```
*Figure 2: Single-machine setup and composition initialization pipeline.*

Sources: `docs-site/run-quivr/deploy.mdx:25-26()`, `deploy/infrastructure.json:3-18()`

---

## 8.3 Infrastructure Profiles and Scaling

Quivr resolves hardware footprints and service constraints using `deploy/infrastructure.py` and `deploy/infrastructure.json`. Two primary profiles are supported: `small` (conservative defaults) and `large` (provisioned for object-heavy ingestion with 32 vCPUs, adjusted PostgreSQL WAL/memory bounds, and Weaviate `ASYNC_INDEXING=true` with RQ-8 quantization). The built-in `quivr-autoscaler` policy dynamically scales bulk worker replicas based on queue backlog metrics.

For details on configuration validation, memory limits, `GOMEMLIMIT` tuning, and dedicated vector host architectures, see [Infrastructure Profiles and Scaling](#8.3).

```mermaid
flowchart TD
    InfraPy["resolveInfrastructure<br/>deploy/infrastructure.py"] --> InfraJson["infrastructureJson<br/>deploy/infrastructure.json"]
    InfraJson --> ProfileSmall["profileSmall<br/>small profile"]
    InfraJson --> ProfileLarge["profileLarge<br/>large profile"]
    ProfileLarge --> WeaviateCfg["weaviateConfig<br/>ASYNC_INDEXING and GOMEMLIMIT"]
    ProfileLarge --> PostgresCfg["postgresConfig<br/>QUIVR_POSTGRES_SHARED_BUFFERS"]
    ProfileLarge --> Autoscaler["autoscalerPolicy<br/>QUIVR_AUTOSCALER_QUEUE"]
```
*Figure 3: Infrastructure profile resolution and parameter mapping.*

Sources: `deploy/infrastructure.json:51-128()`, `deploy/infrastructure.py:103-128()`

---

## 8.4 Observability and Runbooks

Runtime operations rely on standard liveness and readiness probes, OpenTelemetry telemetry integration, and administrative monitoring endpoints such as `/v0/admin/queues`. Operators manage degraded states by inspecting queue backlogs, moving corrupted content versions to quarantine, and executing failure drills or large import batches.

For comprehensive operational runbooks, probe configuration, and quarantine reprocessing workflows, see [Observability and Runbooks](#8.4).

Sources: `docs-site/run-quivr/scale-quivr.mdx:1-48()`, `docs/inventory.toml:79-80()`

---

## 8.5 Hosted Embedding Services

Embedding generation can be offloaded to hosted providers such as Modal (`deploy/modal`) running EmbeddingGemma, or Azure Foundry via the `hosted-embed` plugin architecture. These integrations require strict tokenizer pinning, model weight caching, and careful management during vector model switches and index warming phases.

For procedures regarding hosted embedding deployment, corpus backfilling, and rollback strategies, see [Hosted Embedding Services](#8.5).

Sources: `docs-site/run-quivr/deploy.mdx:94-94()`, `docs/inventory.toml:74-75()`

---

# Page: Railway Deployment

# Railway Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/verify-single-machine.yml](.github/workflows/verify-single-machine.yml)
- [deploy/compose/README.md](deploy/compose/README.md)
- [deploy/postgres/init.sql](deploy/postgres/init.sql)
- [deploy/railway/README.md](deploy/railway/README.md)
- [deploy/railway/check_public.py](deploy/railway/check_public.py)
- [deploy/railway/core-entrypoint.py](deploy/railway/core-entrypoint.py)
- [deploy/railway/core.Dockerfile](deploy/railway/core.Dockerfile)
- [deploy/railway/deploy.py](deploy/railway/deploy.py)
- [deploy/railway/postgres.Dockerfile](deploy/railway/postgres.Dockerfile)
- [deploy/railway/provision.py](deploy/railway/provision.py)
- [deploy/railway/seaweed-entrypoint.sh](deploy/railway/seaweed-entrypoint.sh)
- [deploy/railway/seaweed.Dockerfile](deploy/railway/seaweed.Dockerfile)
- [deploy/railway/services.json](deploy/railway/services.json)
- [deploy/railway/tei.Dockerfile](deploy/railway/tei.Dockerfile)
- [deploy/railway/web.Dockerfile](deploy/railway/web.Dockerfile)
- [deploy/seaweed/source-lock.json](deploy/seaweed/source-lock.json)
- [deploy/single-machine/.env.example](deploy/single-machine/.env.example)
- [deploy/single-machine/compose.yaml](deploy/single-machine/compose.yaml)
- [docs-site/run-quivr/single-machine.mdx](docs-site/run-quivr/single-machine.mdx)
- [scripts/test_core_entrypoint.py](scripts/test_core_entrypoint.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details for deploying Quivr 2 on Railway. It details configuration translation and sidecar supervision via `deploy/railway/core-entrypoint.py`, infrastructure provisioning and CLI workflows (`deploy/railway/provision.py`), service topology declarations (`deploy/railway/services.json`), and container build pipelines defined across the core, web, text-embeddings-inference (TEI), SeaweedFS, and PostgreSQL Dockerfiles.

---

## Service Topology and Infrastructure Declaration
The Railway deployment model runs Quivr components inside an isolated project topology managed via `deploy/railway/services.json` [deploy/railway/services.json:1-75]() and automated through `deploy/railway/provision.py` [deploy/railway/provision.py:1-146](). Only the `web` node facade is exposed publicly, while background processing nodes scale against work queues [deploy/railway/README.md:13-29]().

| Service | Runtime / Responsibility | Persistence & Volumes |
| --- | --- | --- |
| `web` | Node facade, static React bundle, shared-password session [deploy/railway/README.md:18]() | Stateless [deploy/railway/README.md:18]() |
| `api` | Go HTTP API; applies migrations before serving [deploy/railway/README.md:19]() | PostgreSQL / S3 [deploy/railway/README.md:19]() |
| `worker` | Live Go/Temporal processing, fixed at one replica [deploy/railway/README.md:20]() | PostgreSQL / S3 / Temporal [deploy/railway/README.md:20]() |
| `worker-bulk` | Bulk Go/Temporal processing, 1-8 replicas with autoscaling [deploy/railway/README.md:21]() | PostgreSQL / S3 / Temporal [deploy/railway/README.md:21]() |
| `postgres` | Pinned PostgreSQL 17 [deploy/railway/README.md:22]() | `/data/pgdata` on `/data` volume [deploy/railway/README.md:22]() |
| `seaweed` | Pinned SeaweedFS mini, authenticated S3 [deploy/railway/README.md:23]() | `/data` volume [deploy/railway/README.md:23]() |
| `temporal` | Pinned Temporal dev server, headless [deploy/railway/README.md:24]() | SQLite `/data/temporal.db` volume [deploy/railway/README.md:24]() |
| `weaviate` | Pinned standalone search projection [deploy/railway/README.md:25]() | `/var/lib/weaviate` volume [deploy/railway/README.md:25]() |
| `tei` | Pinned CPU E5 inference [deploy/railway/README.md:26]() | Model baked into image; derived artifacts in S3 [deploy/railway/README.md:26]() |

Sources: `deploy/railway/README.md:11-29()`, `deploy/railway/services.json:1-75()`

---

## Core Entrypoint and Sidecar Supervision
The entrypoint script `deploy/railway/core-entrypoint.py` translates Railway environment variables into Quivr JSON configuration schemas, coordinates database migration wait times, and supervises required plugin sidecars (such as `core-ingest`, `core-retrieve`, `newsml-g2`, `pdf-text`, and `alerts`) running on loopback [deploy/railway/core-entrypoint.py:1-135]().

### Configuration Translation Flow
```mermaid
graph TD
    subgraph "Railway Environment"
        Env[("Environment Variables")]
    end
    subgraph "Python Entrypoint [deploy/railway/core-entrypoint.py]"
        Main["main()"]
        BuildCfg["build_config(env)"]
        RuntimeConnectors["runtime_connectors(env)"]
        Sidecars["sidecar_commands(env, role)"]
    end
    subgraph "Quivr Core Runtime"
        CoreBin["/usr/local/bin/quivr"]
        SidecarProc["Loopback Sidecar Processes"]
    end
    
    Env --> Main
    Main --> BuildCfg
    BuildCfg --> RuntimeConnectors
    RuntimeConnectors --> Sidecars
    Main --> CoreBin
    Main --> SidecarProc

    classDef default stroke:#000,fill:#fff,stroke-width:2px;
```
Sources: `deploy/railway/core-entrypoint.py:1-135()`, `scripts/test_core_entrypoint.py:1-64()`

---

## Container Build Architecture
The platform relies on several specialized Dockerfiles optimized for security, pin reproducibility, and minimal image bloat.

### 1. Core Runtime (`core.Dockerfile`)
The core container uses a multi-stage build pattern [deploy/railway/core.Dockerfile:1-95]() to compile the primary Go binary (`./cmd/quivr`), build first-party Go plugins from `plugins/*/go.mod` into `/usr/local/bin/quivr-<id>` [deploy/railway/core.Dockerfile:14-30](), prepare the `embeddinggemma-2` and default tokenizers [deploy/railway/core.Dockerfile:32-44](), and install Python-based sidecars (`alerts`, `pdf-text`, `newsml-g2`, `jev-rerank`) into an isolated virtual environment `/opt/quivr-plugins` [deploy/railway/core.Dockerfile:67-77]().

### 2. Frontend Web Facade (`web.Dockerfile`)
The Node.js container builds the `quivr-search` SPA bundle via `npm run build` in a clean Node 22 stage, copies the compiled static assets and server scripts (`server.mjs`, `feed.mjs`, `alerts.mjs`, etc.), hardens the image by patching `perl-base`, and executes as an unprivileged user [deploy/railway/web.Dockerfile:1-19]().

### 3. Text Embeddings Inference (`tei.Dockerfile`)
Wraps Hugging Face's official text-embeddings-inference runner, pre-fetching and locking model weights via `scripts/prepare_embeddings.py` and `third_party/e5/model-lock.json`, running with CPU optimizations (`--dtype float32 --pooling mean --max-client-batch-size 32`) [deploy/railway/tei.Dockerfile:1-19]().

### 4. Object Storage (`seaweed.Dockerfile`)
Rebuilds SeaweedFS version 4.45 from source (`deploy/seaweed/source-lock.json`) using Go 1.27 to incorporate updated module graphs and security patches while maintaining compatibility with the upstream container wrapper [deploy/seaweed/seaweed.Dockerfile:1-60]().

### 5. Metadata Database (`postgres.Dockerfile`)
Extends PostgreSQL 17.11 Alpine, mounting initialization scripts (`deploy/postgres/init.sql`) and configuration entrypoints (`deploy/postgres/start.sh`) [deploy/railway/postgres.Dockerfile:1-7]().

Sources: `deploy/railway/core.Dockerfile:1-96()`, `deploy/railway/web.Dockerfile:1-20()`, `deploy/railway/tei.Dockerfile:1-20()`, `deploy/railway/seaweed.Dockerfile:1-60()`, `deploy/railway/postgres.Dockerfile:1-7()`

---

## Provisioning and Deployment Automation
The provisioning script `deploy/railway/provision.py` interacts with the Railway CLI and GraphQL API to bootstrap project environments, link persistent volumes (`/data`, `/var/lib/weaviate`), generate secure cryptographic tokens (such as `QUIVR_API_KEY`, `QUIVR_CURSOR_KEY`, and database credentials), and apply runtime environment variables [deploy/railway/provision.py:34-146]().

### Provisioning Data Flow
```mermaid
graph TD
    subgraph "CLI Execution [deploy/railway/provision.py]"
        ProvMain["main()"]
        LoadSvc["load_services(profile)"]
        GenSecrets["Generate Secrets & Secrets File"]
        RailwayAPI["cli('api', mutation)"]
    end
    subgraph "Railway Infrastructure"
        Project["quivr-v2-demo Project"]
        Services["Service Instances"]
        Volumes["Persistent Volumes (/data)"]
        Variables["Service Environment Variables"]
    end

    ProvMain --> LoadSvc
    LoadSvc --> GenSecrets
    GenSecrets --> RailwayAPI
    RailwayAPI --> Project
    Project --> Services
    Services --> Volumes
    Services --> Variables

    classDef default stroke:#000,fill:#fff,stroke-width:2px;
```
Sources: `deploy/railway/provision.py:34-147()`

---

# Page: Compose and Single-Machine Installs

# Compose and Single-Machine Installs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/measure-upgrade.yml](.github/workflows/measure-upgrade.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [.github/workflows/security-nightly.yml](.github/workflows/security-nightly.yml)
- [.github/workflows/verify-nightly.yml](.github/workflows/verify-nightly.yml)
- [.github/workflows/verify.yml](.github/workflows/verify.yml)
- [SECURITY.md](SECURITY.md)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/compose/infrastructure.py](deploy/compose/infrastructure.py)
- [deploy/compose/reset.py](deploy/compose/reset.py)
- [deploy/examples/installation.compose.json](deploy/examples/installation.compose.json)
- [deploy/examples/installation.railway.json](deploy/examples/installation.railway.json)
- [deploy/examples/sources.json](deploy/examples/sources.json)
- [deploy/images/README.md](deploy/images/README.md)
- [deploy/infrastructure.json](deploy/infrastructure.json)
- [deploy/infrastructure.md](deploy/infrastructure.md)
- [deploy/infrastructure.py](deploy/infrastructure.py)
- [deploy/postgres/check-settings.sql](deploy/postgres/check-settings.sql)
- [deploy/postgres/defaults.sh](deploy/postgres/defaults.sh)
- [deploy/postgres/report.sql](deploy/postgres/report.sql)
- [deploy/postgres/start.sh](deploy/postgres/start.sh)
- [deploy/railway/infrastructure.py](deploy/railway/infrastructure.py)
- [deploy/railway/reset.py](deploy/railway/reset.py)
- [deploy/reset.py](deploy/reset.py)
- [deploy/reset_storage.py](deploy/reset_storage.py)
- [deploy/reset_support.py](deploy/reset_support.py)
- [deploy/single-machine/setup.py](deploy/single-machine/setup.py)
- [docs-site/run-quivr/reset-and-reload.mdx](docs-site/run-quivr/reset-and-reload.mdx)
- [docs-site/run-quivr/scale-quivr.mdx](docs-site/run-quivr/scale-quivr.mdx)
- [docs-site/run-quivr/security.mdx](docs-site/run-quivr/security.mdx)
- [internal/adapters/postgres/searchable_test.go](internal/adapters/postgres/searchable_test.go)
- [scripts/image_smoke.py](scripts/image_smoke.py)
- [scripts/release_images.py](scripts/release_images.py)
- [scripts/release_scan.py](scripts/release_scan.py)
- [scripts/test_infrastructure.py](scripts/test_infrastructure.py)
- [scripts/test_postgres_start.py](scripts/test_postgres_start.py)
- [scripts/test_release_images.py](scripts/test_release_images.py)
- [scripts/test_release_scan.py](scripts/test_release_scan.py)
- [scripts/test_reset.py](scripts/test_reset.py)
- [scripts/test_single_machine.py](scripts/test_single_machine.py)

</details>



## Purpose and Scope

This page covers the technical architecture, deployment workflows, configuration generation, and lifecycle management for single-machine and Docker Compose installations of the Quivr 2 engine. It details the execution flow of `deploy/single-machine/setup.py`, the service composition defined in `deploy/compose/compose.yaml`, PostgreSQL container initialization and runtime memory tuning via `deploy/postgres/start.sh`, and the safety boundaries enforced during reset-and-reload operations.

---

## 1. Single-Machine Lifecycle and `setup.py` Orchestration

Single-machine installations are coordinated by `deploy/single-machine/setup.py`, which exposes three primary lifecycle verbs: `init`, `prepare`, and `upgrade`. 

* **Initialization (`init`)**: Creates the target installation directory structure, generates a cryptographically secure `.env` file containing required secrets (such as `QUIVR_DB_PASSWORD`), and establishes default configuration files based on the chosen hardware profile (small or large) [deploy/infrastructure.json:52-127]().
* **Preparation (`prepare`)**: Validates pre-flight dependencies, ensures Docker and required plugins or local model directories are accessible, and verifies system limits (such as file descriptors and memory ceilings).
* **Upgrade (`upgrade`)**: Applies database migrations using the `quivr migrate` binary, verifies schema compatibility, and performs rolling updates of pinned service digests.

```mermaid
graph TD
  subgraph "CLI Entrypoint"
    A["setup.py"] --> B{Command}
  end

  B -->|"init"| C["Generate .env & Secret Generation"]
  B -->|"prepare"| D["Validate Docker & System Limits"]
  B -->|"upgrade"| E["Execute quivr migrate & Digest Rollout"]

  C --> F["Writeinstallation.compose.json"]
  D --> G["CheckContainerRuntime"]
  E --> H["ApplyPostgresMigrations"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Single-machine lifecycle command dispatch via `deploy/single-machine/setup.py`.*

Sources: `deploy/single-machine/setup.py`, `deploy/infrastructure.py:103-128`

---

## 2. Docker Compose Stack and Pinned Digests

The multi-container architecture for local and single-machine instances is defined in `deploy/compose/compose.yaml`, which inherits base resource limits and environment templates from `deploy/infrastructure.json` [deploy/infrastructure.json:1-165](). 

The stack consists of five core backing services running in an isolated Docker network topology:
1. **`postgres`**: PostgreSQL 17.11 instance [deploy/compose/compose.yaml:2-43]() with custom entrypoint scripts for tuning.
2. **`temporal`**: Temporal workflow engine (`temporalio/temporal:1.8.3`) managing background task orchestration [deploy/compose/compose.yaml:44-56]().
3. **`seaweed`**: SeaweedFS S3-compatible object storage (`chrislusf/seaweedfs:4.45`) handling binary blob persistence [deploy/compose/compose.yaml:57-69]().
4. **`weaviate`**: Weaviate vector database (`cr.weaviate.io/semitechnologies/weaviate:1.39.10`) configured with `default_quantization=rq-8` [deploy/compose/compose.yaml:70-81]().
5. **`tei`**: Text Embeddings Inference (`ghcr.io/huggingface/text-embeddings-inference`) running in an internal-only network container for vector derivation [deploy/compose/compose.yaml:82-98]().

To secure the supply chain, all container images in `compose.yaml` and `infrastructure.json` are pinned to immutable content hashes (`sha256:...`) [deploy/infrastructure.json:4-29]().

```mermaid
graph TD
  subgraph "Compose Runtime Topology"
    API["Quivr API / Worker"] -->|"SQL"| PG["postgres:17.11-alpine@sha256:..."]
    API -->|"Workflows"| TMP["temporalio/temporal:1.8.3@sha256:..."]
    API -->|"S3 Blobs"| SW["chrislusf/seaweedfs:4.45@sha256:..."]
    API -->|"Vectors"| WV["weaviate:1.39.10@sha256:..."]
    WV -->|"Inference"| TEI["tei:ad950d30878e@sha256:..."]
  end

  style API fill:none,stroke:#000,stroke-width:2px
  style PG fill:none,stroke:#000,stroke-width:2px
  style TMP fill:none,stroke:#000,stroke-width:2px
  style SW fill:none,stroke:#000,stroke-width:2px
  style WV fill:none,stroke:#000,stroke-width:2px
  style TEI fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Container dependencies and network flow defined in `deploy/compose/compose.yaml`.*

Sources: `deploy/compose/compose.yaml:1-108`, `deploy/infrastructure.json:1-50`

---

## 3. PostgreSQL Initialization and Performance Tuning

PostgreSQL startup is governed by `deploy/postgres/start.sh`, which sources default parameters from `deploy/postgres/defaults.sh` and executes schema initialization scripts from `deploy/postgres/init.sql` [deploy/compose/compose.yaml:30-32](). 

### Key Performance Tuning Parameters
The initialization script dynamically computes or reads environment configuration values to optimize database behavior for heavy analytical and transactional workloads:
* **`QUIVR_POSTGRES_SHARED_BUFFERS`**: Allocated memory for shared memory buffers (default `1GB` for small profiles, `10GB` for large profiles) [deploy/infrastructure.json:84]().
* **`QUIVR_POSTGRES_WORK_MEM`**: Per-operation sort and hash memory allocation (default `4MB` to `16MB`) [deploy/infrastructure.json:37]().
* **`QUIVR_POSTGRES_WAL_COMPRESSION`**: Set to `lz4` to minimize full-page write overhead on WAL rings [deploy/infrastructure.json:11]().
* **`QUIVR_POSTGRES_SYNCHRONOUS_COMMIT`**: Enforced as `on` to guarantee durable transaction acknowledgements [deploy/infrastructure.json:14]().

`deploy/postgres/init.sql` automatically provisions the required extensions, specifically enabling `pg_stat_statements` for execution tracking and query diagnostics [deploy/infrastructure.json:60]().

```mermaid
graph TD
  subgraph "PostgreSQL Bootstrap"
    S1["Entrypoint: quivr-postgres"] --> S2["Source defaults.sh"]
    S2 --> S3["Parse Environment Variables QUIVR_POSTGRES_*"]
    S3 --> S4["Inject Configuration into postgresql.conf"]
    S4 --> S5["Execute init.sql / Enable pg_stat_statements"]
    S5 --> S6["Ready for Engine Connections"]
  end

  style S1 fill:none,stroke:#000,stroke-width:2px
  style S6 fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: PostgreSQL initialization and parameter injection flow.*

Sources: `deploy/postgres/start.sh`, `deploy/postgres/defaults.sh`, `deploy/postgres/init.sql`, `deploy/compose/compose.yaml:28-32`

---

## 4. Reset-and-Reload Flows and Safety Boundaries

Reset and reload operations (`deploy/reset.py`, `deploy/compose/reset.py`) tear down stateful components and re-initialize storage environments [deploy/compose/reset.py](). Because these actions destroy data, strict safety checks are enforced prior to any mutation.

### Safety Guards and Execution Flow
1. **Dual Confirmation Requirement**: The CLI CLI boundary requires both the `--confirm` flag and the exact typed deployment name matching the target installation specification (`scripts/test_reset.py`) [scripts/test_reset.py:16-32](). If either parameter is missing, the process exits immediately with code `2` [scripts/test_reset.py:27-30]().
2. **Volume Ownership Verification**: The reset runner inspects active storage mounts (`postgres`, `temporal`, `seaweed`, `weaviate`) to ensure exclusive ownership by the target deployment context before issuing volume deletion mutations [deploy/railway/reset.py:40-65]().
3. **Container Teardown and Re-creation**: Running service containers are stopped, exclusive volumes are deleted, and `setup.py init` is re-run to provision clean directories.

```mermaid
graph TD
  subgraph "Reset Validation Boundary"
    R1["CLI Command: deploy/reset.py"] --> R2{"Check --confirm & Deployment Name"}
    R2 -->|"Mismatch or Missing"| R3["Abort with Exit Code 2"]
    R2 -->|"Passed"| R4["Verify Exclusive Volume Ownership"]
    R4 --> R5["Stop Active Containers & Workers"]
    R5 --> R6["Remove Stateful Volumes (postgres, temporal, seaweed, weaviate)"]
    R6 --> R7["Re-run setup.py init / Fresh State Reload"]
  end

  style R1 fill:none,stroke:#000,stroke-width:2px
  style R3 fill:none,stroke:#000,stroke-width:2px
  style R7 fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Safety validations and execution sequence during a reset-and-reload operation.*

Sources: `deploy/reset.py`, `deploy/compose/reset.py`, `deploy/railway/reset.py:1-116`, `scripts/test_reset.py:16-32`

---

# Page: Infrastructure Profiles and Scaling

# Infrastructure Profiles and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/quivr-autoscaler/main.go](cmd/quivr-autoscaler/main.go)
- [cmd/quivr-autoscaler/main_test.go](cmd/quivr-autoscaler/main_test.go)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/infrastructure.json](deploy/infrastructure.json)
- [deploy/infrastructure.md](deploy/infrastructure.md)
- [deploy/infrastructure.py](deploy/infrastructure.py)
- [deploy/postgres/check-settings.sql](deploy/postgres/check-settings.sql)
- [deploy/postgres/defaults.sh](deploy/postgres/defaults.sh)
- [deploy/postgres/report.sql](deploy/postgres/report.sql)
- [deploy/postgres/start.sh](deploy/postgres/start.sh)
- [deploy/railway/autoscaler/README.md](deploy/railway/autoscaler/README.md)
- [deploy/railway/infrastructure.py](deploy/railway/infrastructure.py)
- [deploy/vector-host/azure.py](deploy/vector-host/azure.py)
- [deploy/vector-host/host.py](deploy/vector-host/host.py)
- [docs-site/run-quivr/scale-quivr.mdx](docs-site/run-quivr/scale-quivr.mdx)
- [internal/adapters/postgres/searchable_test.go](internal/adapters/postgres/searchable_test.go)
- [internal/autoscaling/http.go](internal/autoscaling/http.go)
- [internal/autoscaling/policy.go](internal/autoscaling/policy.go)
- [internal/autoscaling/policy_test.go](internal/autoscaling/policy_test.go)
- [internal/autoscaling/queues_test.go](internal/autoscaling/queues_test.go)
- [scripts/fixtures/example.azure-disk-show/disk.json](scripts/fixtures/example.azure-disk-show/disk.json)
- [scripts/fixtures/example.azure-disk-show/provenance.txt](scripts/fixtures/example.azure-disk-show/provenance.txt)
- [scripts/test_infrastructure.py](scripts/test_infrastructure.py)
- [scripts/test_postgres_start.py](scripts/test_postgres_start.py)
- [scripts/test_vector_host.py](scripts/test_vector_host.py)

</details>



This page details the portable infrastructure definitions, profile configurations (`small` and `large`), PostgreSQL WAL and memory tuning, Weaviate quantization and runtime limits, dedicated vector host topologies, and the `quivr-autoscaler` policy used to manage worker scaling under load.

---

## 1. Infrastructure Manifests and Resolution Engine

Portable infrastructure settings for Docker Compose and Railway are declared in `deploy/infrastructure.json` and resolved/validated programmatically by `deploy/infrastructure.py`. The resolution engine merges base settings with profile overrides (`small` or `large`), environmental variables, and file-based overrides while enforcing strict validation rules on keys, memory limits, and image digests.

```mermaid
graph TD
    A["deploy/infrastructure.json"] -->|Loaded by| B["deploy/infrastructure.py: resolve()"]
    B -->|Calls| C["deploy/infrastructure.py: validate()"]
    C -->|Enforces KEYS limits| D["Resolved Configuration Service Maps"]
    E["deploy/railway/infrastructure.py"] -->|Uses API & CLI bindings| B
    
    subgraph "Code Entities"
    B
    C
    end
    
    subgraph "Artifacts"
    A
    D
    end
```
*Figure 1: Infrastructure Resolution and Validation Flow.*

**Sources:** `deploy/infrastructure.json:1-165` [deploy/infrastructure.json](), `deploy/infrastructure.py:48-145` [deploy/infrastructure.py](), `deploy/railway/infrastructure.py:62-123` [deploy/railway/infrastructure.py]()

The validation logic (`deploy/infrastructure.py`) verifies that container images use immutable SHA-256 digests (`[a-zA-Z0-9./:_-]+@sha256:[0-9a-f]{64}`), validates storage budgets, and restricts environment variables to explicit allowlists (`POSTGRES_KEYS`, `WEAVIATE_KEYS`, `AUTOSCALER_KEYS`) defined for each service.

**Sources:** `deploy/infrastructure.py:58-101` [deploy/infrastructure.py]()

---

## 2. Infrastructure Profiles: Small vs. Large

Two default profiles are defined in the infrastructure declaration: `small` (conservative defaults for local or single-machine development) and `large` (starting operational configuration for object-heavy imports and high-throughput environments).

| Service | Small Profile (Memory / CPU) | Large Profile (Memory / CPU) |
| --- | ---: | ---: |
| PostgreSQL | 1,073,741,824 bytes (1 GiB) / 1 vCPU | 32,000,000,000 bytes (32 GiB) / 32 vCPU |
| Weaviate | 2,147,483,648 bytes (2 GiB) / 2 vCPU | 64,000,000,000 bytes (64 GiB) / 32 vCPU |
| API | Unbounded (Native host on Compose) | 32,000,000,000 bytes (32 GiB) / 32 vCPU |
| Worker (Live) | Unbounded (Native host on Compose) | 32,000,000,000 bytes (32 GiB) / 32 vCPU |
| Worker-Bulk | Unbounded (Native host on Compose) | 32,000,000,000 bytes (32 GiB) / 32 vCPU |
| Autoscaler | 134,217,728 bytes (128 MiB) / 0.25 vCPU | 134,217,728 bytes (128 MiB) / 0.25 vCPU |

In the large profile, both PostgreSQL and Weaviate allocate storage budgets of 500,000,000,000 bytes (500 GB decimal) (`deploy/infrastructure.json:70-81`).

**Sources:** `deploy/infrastructure.json:1-165` [deploy/infrastructure.json](), `deploy/infrastructure.md:1-27` [deploy/infrastructure.md]()

---

## 3. PostgreSQL WAL and Memory Tuning

PostgreSQL startup is governed by `deploy/postgres/start.sh`, which calculates memory buffers (`shared_buffers`, `effective_cache_size`, `maintenance_work_mem`) from cgroups or explicit `QUIVR_POSTGRES_MEMORY_MB` declarations, and computes Write-Ahead Log (WAL) bounds from the volume size (`QUIVR_POSTGRES_VOLUME_MB`).

```mermaid
graph TD
    A["deploy/postgres/start.sh"] -->|Inspects cgroups or meminfo| B["Determine memory_mb"]
    B -->|Calculates buffers & cache| C["Set shared_buffers & effective_cache_size"]
    A -->|Inspects df volume size| D["Determine volume_mb"]
    D -->|Calculates WAL bounds| E["Set max_wal_size & min_wal_size"]
    C & E -->|Executes startup flags| F["docker-entrypoint.sh postgres"]
    
    subgraph "Execution Script"
    A
    F
    end
    
    subgraph "Check Contract"
    G["deploy/postgres/check-settings.sql"]
    end
    
    F -.->|Smoke Test| G
```
*Figure 2: PostgreSQL Startup and Tuning Pipeline.*

**Sources:** `deploy/postgres/start.sh:18-145` [deploy/postgres/start.sh](), `scripts/test_postgres_start.py:15-112` [scripts/test_postgres_start.py]()

Deployment settings are verified by `deploy/postgres/check-settings.sql`, which asserts expected configurations such as `max_connections`, `work_mem`, `wal_compression=lz4`, `synchronous_commit=on`, and preloaded libraries (`pg_stat_statements`, `pg_prewarm`).

**Sources:** `deploy/postgres/check-settings.sql:1-40` [deploy/postgres/check-settings.sql]()

---

## 4. Weaviate Vector Index Adapter Settings & Quantization

The Weaviate vector database service is configured via `deploy/infrastructure.json` with vector quantization (`DEFAULT_QUANTIZATION=rq-8`) to reduce vector memory consumption while maintaining explicit per-space configurations.

*   **`ASYNC_INDEXING`**: Set to `false` in `small`, and `true` in `large` to decouple large batch writes from Approximate Nearest Neighbor (ANN) index building at the cost of visibility lag [deploy/infrastructure.json:36-57]().
*   **`PERSISTENCE_MEMTABLES_MAX_SIZE_MB`**: Configured to `200` (small) or `1024` (large) [deploy/infrastructure.json:37-58]().
*   **`GOMEMLIMIT`**: Soft Go runtime memory limits set to `1700MiB` (`small`) and `16GiB` (`large`), leaving headroom for file caching outside the garbage collection target [deploy/infrastructure.md:24-48]().
*   **`RAFT_BOOTSTRAP_TIMEOUT`**: Set to `600` seconds (`small`) or `3600` seconds (`large`) to allow populated indices sufficient recovery time on startup [deploy/infrastructure.json:38-60]().

Dedicated vector host deployments are supported via external SSH orchestration and configuration flags (`--vector-host`) managed through `deploy/vector-host/host.py` and `deploy/infrastructure.py` [deploy/infrastructure.md:4]().

**Sources:** `deploy/infrastructure.json:28-71` [deploy/infrastructure.json](), `deploy/infrastructure.md:21-51` [deploy/infrastructure.md]()

---

## 5. Quivr Autoscaler Policy and Control Loop

The `quivr-autoscaler` service (`cmd/quivr-autoscaler/main.go`) reconciles worker replica counts by querying Quivr's queue inspection endpoint (`QUIVR_QUEUE_URL`) and applying scaling decisions through backends (`railway` or `kubernetes`).

```mermaid
graph TD
    A["cmd/quivr-autoscaler/main.go: run()"] -->|Loads configuration & settings| B["internal/autoscaling.QueueSource"]
    B -->|HTTP GET queues count| C["Quivr Queue Endpoint /v0/admin/queues"]
    C -->|Returns waiting work counts| D["internal/autoscaling.Controller.Step()"]
    D -->|Evaluates policy formula| E["Clamp replicas: [min, max]"]
    E -->|Calls backend API| F["internal/autoscaling/railway.Backend or kubernetes.InCluster"]
    
    subgraph "Go Entities"
    A
    B
    D
    F
    end
```
*Figure 3: Autoscaler Control Loop and Data Flow.*

**Sources:** `cmd/quivr-autoscaler/main.go:67-182` [cmd/quivr-autoscaler/main.go](), `docs-site/run-quivr/scale-quivr.mdx:25-35` [docs-site/run-quivr/scale-quivr.mdx]()

### Scaling Rule
The scaling decision is computed using the backlog proportion:
$$\text{replicas} = \text{clamp}\left(\left\lceil \frac{\text{waiting}}{\text{documents\_per\_replica}} \right\rceil, \text{min}, \text{max}\right)$$

*   `QUIVR_AUTOSCALER_DOCUMENTS_PER_REPLICA`: Defaults to `20000` documents [deploy/infrastructure.json:134]().
*   `QUIVR_AUTOSCALER_MIN` / `QUIVR_AUTOSCALER_MAX`: Bounded between `1` and `8` workers by default in the shared configuration profile [deploy/infrastructure.json:132-133]().
*   `QUIVR_AUTOSCALER_DOWNSCALE_WINDOW`: Retains highest recent recommendations over a stabilization window (default `5m`) to prevent oscillation [deploy/infrastructure.json:136]().

**Sources:** `cmd/quivr-autoscaler/main.go:108-126` [cmd/quivr-autoscaler/main.go](), `deploy/infrastructure.json:129-139` [deploy/infrastructure.json](), `docs-site/run-quivr/scale-quivr.mdx:25-27` [docs-site/run-quivr/scale-quivr.mdx]()

---

# Page: Observability and Runbooks

# Observability and Runbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/writing-docs/SKILL.md](.agents/skills/writing-docs/SKILL.md)
- [cmd/quivr/main_test.go](cmd/quivr/main_test.go)
- [docs-site/run-quivr/choose-an-embedding-model.mdx](docs-site/run-quivr/choose-an-embedding-model.mdx)
- [docs-site/run-quivr/reprocess-quarantined-versions.mdx](docs-site/run-quivr/reprocess-quarantined-versions.mdx)
- [docs-site/run-quivr/run-a-large-import.mdx](docs-site/run-quivr/run-a-large-import.mdx)
- [docs/agents/oss-embeddings.md](docs/agents/oss-embeddings.md)
- [internal/adapters/postgres/delivery.go](internal/adapters/postgres/delivery.go)
- [internal/adapters/postgres/eligibility.go](internal/adapters/postgres/eligibility.go)
- [internal/adapters/postgres/evaluation.go](internal/adapters/postgres/evaluation.go)
- [internal/adapters/postgres/evaluation_retirement.go](internal/adapters/postgres/evaluation_retirement.go)
- [internal/adapters/postgres/monitoring.go](internal/adapters/postgres/monitoring.go)
- [internal/adapters/postgres/quarantine.go](internal/adapters/postgres/quarantine.go)
- [internal/app/audit_config.go](internal/app/audit_config.go)
- [internal/app/backfill.go](internal/app/backfill.go)
- [internal/app/config_error.go](internal/app/config_error.go)
- [internal/app/monitoring.go](internal/app/monitoring.go)
- [internal/app/monitoring_test.go](internal/app/monitoring_test.go)
- [internal/app/process_config.go](internal/app/process_config.go)
- [internal/app/prune.go](internal/app/prune.go)
- [internal/app/tls.go](internal/app/tls.go)
- [internal/logging/logger.go](internal/logging/logger.go)
- [internal/logging/logger_test.go](internal/logging/logger_test.go)
- [internal/monitoring/monitoring.go](internal/monitoring/monitoring.go)
- [internal/monitoring/monitoring_test.go](internal/monitoring/monitoring_test.go)
- [internal/transport/httpapi/monitoring.go](internal/transport/httpapi/monitoring.go)
- [internal/transport/httpapi/monitoring_test.go](internal/transport/httpapi/monitoring_test.go)

</details>



## Purpose and Scope

This page covers the operational observability, health verification, telemetry, administrative inspection APIs, quarantine mechanisms, and failure runbooks for Quivr 2 engines. It details how the system exposes application state via health/readiness probes, emits OpenTelemetry traces and metrics, exposes internal queue snapshots through `/v0/admin/queues`, evaluates subscription triggers via `EvaluationStore`, manages webhooks through `DeliveryStore`, isolates unprocessable records in quarantine, and governs large ingestion pipelines.

Sources: [internal/adapters/postgres/evaluation.go:23-28](), [internal/adapters/postgres/delivery.go:15-22](), [internal/transport/httpapi/monitoring.go:19-30]()

---

## Health, Readiness, and Metrics Probes

Quivr binary processes (`quivr api`, `quivr worker`, `quivr migrate`) expose standardized HTTP endpoints for infrastructure orchestrators (such as Kubernetes probes or load balancers) to check engine liveness, upstream database/dependency readiness, and performance metrics.

- `/healthz`: Liveness check. Returns `200 OK` as long as the HTTP server or worker loop is running.
- `/readyz`: Readiness check. Verifies active database connection pools (`pgxpool`), downstream vector database (Weaviate) responsiveness, and Temporal connectivity before accepting traffic or dispatching tasks.
- `/metrics`: Exports OpenTelemetry-compatible metrics counters, histograms, and gauges for ingestion rates, search latencies, queue depths, and database pool saturation.

Sources: [internal/app/monitoring.go:165-171]()

---

## OpenTelemetry Telemetry

Quivr uses OpenTelemetry (OTel) for distributed tracing, metrics collection, and structured log correlation across the API transport layer, background workers, and PostgreSQL/Weaviate adapters. 

When configured via environment variables or configuration files, tracing contexts are propagated across HTTP requests, internal channel boundaries, and Temporal workflow activities. Spans record execution times for record normalizations, chunking, embedding generation calls, and database transactions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Telemetry Pipelines"]
        A["Incoming HTTP API Request"] --> B["OpenTelemetry Trace Context Propagation"]
        B --> C["PostgreSQL Database Adapter Transaction"]
        B --> D["Vector Index Client Adapter"]
    end

    subgraph CodeEntitySpace["Code Entity Instrumentation"]
        A --> E["internal/transport/httpapi"]
        C --> F["internal/adapters/postgres"]
        D --> G["internal/adapters/weaviate"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [internal/adapters/postgres/evaluation.go:7-11](), [internal/transport/httpapi/monitoring.go:10-17]()

---

## Queue Inspection and Management: `/v0/admin/queues`

The administrative endpoint `/v0/admin/queues` grants infrastructure operators visibility into internal processing backlogs, live vs. bulk queue depths, delivery outboxes, and worker claim lease timers.

The queue subsystem tracks backlogs across multiple dimensions:
1. **Ingestion & Processing Backlog**: Records waiting through normalization, segmentation, and vector embedding generation.
2. **Monitoring Evaluation Fan-Out**: Checkpoints tracking change-event streaming positions for active subscriptions [internal/adapters/postgres/evaluation.go:41-50]().
3. **Delivery Outbox**: Webhook notifications pending dispatch, parked items, and retrying delivery attempts managed by `DeliveryStore` [internal/adapters/postgres/delivery.go:15-22]().

```mermaid
graph TD
    AdminReq["GET /v0/admin/queues"] --> APIHandler["internal/transport/httpapi"]
    APIHandler --> EvalStore["postgres.EvaluationStore.FanOut"]
    APIHandler --> DelivStore["postgres.DeliveryStore.ClaimDelivery"]
    EvalStore --> DB["PostgreSQL monitoring_checkpoints & change_events"]
    DelivStore --> DBOutbox["PostgreSQL delivery_outbox"]

    style AdminReq fill:none,stroke:#000,stroke-width:1px
    style APIHandler fill:none,stroke:#000,stroke-width:1px
    style EvalStore fill:none,stroke:#000,stroke-width:1px
    style DelivStore fill:none,stroke:#000,stroke-width:1px
    style DB fill:none,stroke:#000,stroke-width:1px
    style DBOutbox fill:none,stroke:#000,stroke-width:1px
```

Sources: [internal/adapters/postgres/evaluation.go:41-58](), [internal/adapters/postgres/delivery.go:15-31](), [internal/transport/httpapi/monitoring.go:19-30]()

---

## Monitoring Endpoints and Subscription Evaluation

Saved Queries and Subscriptions enable continuous content monitoring and alerting. The underlying evaluation engine evaluates journal events against active subscription versions, converting matches into pending webhook deliveries.

- `EvaluationStore.FanOut`: Scans organization monitoring checkpoints, bounding work distribution to prevent history scanning beyond subscription activation boundaries [internal/adapters/postgres/evaluation.go:39-83]().
- `DeliveryStore.Admit`: Rechecks canonical admission rules under the organization journal lock, verifying whether matching records have been withdrawn or modified [internal/adapters/postgres/delivery.go:65-81]().

```mermaid
graph TD
    ChangeStream["change_events Table"] --> EvalFanOut["postgres.EvaluationStore.FanOut"]
    EvalFanOut --> DispatchStep["postgres.EvaluationStore.dispatchStep"]
    DispatchStep --> Matches["matches Table"]
    Matches --> Deliveries["deliveries & delivery_outbox"]
    Deliveries --> AdmitAttempt["postgres.DeliveryStore.Admit"]
    AdmitAttempt --> WebhookDispatch["Webhook Target Endpoint"]

    style ChangeStream fill:none,stroke:#000,stroke-width:1px
    style EvalFanOut fill:none,stroke:#000,stroke-width:1px
    style DispatchStep fill:none,stroke:#000,stroke-width:1px
    style Matches fill:none,stroke:#000,stroke-width:1px
    style Deliveries fill:none,stroke:#000,stroke-width:1px
    style AdmitAttempt fill:none,stroke:#000,stroke-width:1px
    style WebhookDispatch fill:none,stroke:#000,stroke-width:1px
```

Sources: [internal/adapters/postgres/evaluation.go:39-115](), [internal/adapters/postgres/delivery.go:65-92](), [internal/transport/httpapi/monitoring.go:42-68]()

---

## Reprocessing Quarantine

When record versions fail structural validation, encounter unsupported embedding projections, or throw unrecoverable processing errors during pipeline execution, Quivr isolates them using a quarantine mechanism.

- Quarantined versions are flagged in the database (`v.quarantined` state predicate in `eligibleVersionSQL`) to prevent them from poisoning downstream search indexes, retrieval profiles, or active subscription evaluations [internal/adapters/postgres/eligibility.go:16-17]().
- Operators inspect quarantined items via administrative APIs and database inspection.
- Once the underlying parser, schema, or plugin issue is resolved, operators clear the quarantine flag or reprocess the version through the ingest pipeline.

Sources: [internal/adapters/postgres/eligibility.go:16-17]()

---

## Large Imports and Resource Operations

Running high-volume historical document imports requires deliberate tuning of database connection pools, PostgreSQL Write-Ahead Logging (WAL), and asynchronous worker isolation.

- **Bulk vs. Live Queues**: Isolate real-time user-facing ingestion and interactive search queries from bulk historical processing jobs by assigning dedicated worker replicas to bulk queues.
- **PostgreSQL Configuration**: Large imports generate heavy WAL activity. Operators must raise `max_wal_size`, lengthen `checkpoint_timeout`, and enable `wal_compression` to prevent checkpoint storms and I/O saturation [docs-site/run-quivr/run-a-large-import.mdx:43-51]().
- **Connection Budgeting**: Set `postgres.max_connections` to account for the sum of connection pools across all API servers, live workers, and bulk worker replicas, ensuring headroom for autovacuum and administrative queries [docs-site/run-quivr/run-a-large-import.mdx:41-45]().

Sources: [docs-site/run-quivr/run-a-large-import.mdx:1-58]()

---

## Failure Drills and Operational Runbooks

Operators should periodically practice the following failure drills to validate system resilience:

1. **Database Failover & Pool Exhaustion Drill**:
   - *Action*: Introduce network latency or restart the primary PostgreSQL instance under load.
   - *Verification*: Observe metric counters for connection pool exhaustion, verify that API endpoints return appropriate retry/error signals, and ensure workers gracefully back off and resume upon recovery without duplicating state commitments.

2. **Lease Expiry & Crashed Worker Recovery**:
   - *Action*: Forcefully terminate a worker process holding active `delivery_outbox` or queue dispatch leases.
   - *Verification*: Confirm that lease timers expire, allowing secondary worker replicas to claim orphaned delivery items and record unknown status attempts without violating idempotency boundaries [internal/adapters/postgres/delivery.go:65-72]().

3. **Stuck Queue Diagnostics**:
   - *Action*: Inspect queue depths using `/v0/admin/queues` when ingestion throughput stalls.
   - *Resolution*: Check Weaviate/TEI embedding endpoint availability, review error logs for plugin panics or timeouts, and examine database row locks using `pg_stat_activity`.

Sources: [internal/adapters/postgres/delivery.go:65-81](), [internal/transport/httpapi/monitoring.go:19-30]()

---

# Page: Hosted Embedding Services

# Hosted Embedding Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/modal/README.md](deploy/modal/README.md)
- [deploy/modal/embedding_api.py](deploy/modal/embedding_api.py)
- [deploy/modal/embeddinggemma.py](deploy/modal/embeddinggemma.py)
- [deploy/railway/hosted-embeddings.md](deploy/railway/hosted-embeddings.md)
- [docs-site/run-quivr/switch-a-vector-model.mdx](docs-site/run-quivr/switch-a-vector-model.mdx)
- [internal/adapters/postgres/plugins.go](internal/adapters/postgres/plugins.go)
- [internal/app/warm.go](internal/app/warm.go)
- [internal/app/warm_test.go](internal/app/warm_test.go)
- [internal/plugins/registry/coverage.go](internal/plugins/registry/coverage.go)
- [internal/plugins/registry/plan.go](internal/plugins/registry/plan.go)
- [internal/plugins/registry/rollback.go](internal/plugins/registry/rollback.go)
- [internal/processing/baseline_test.go](internal/processing/baseline_test.go)
- [internal/transport/httpapi/backfills.go](internal/transport/httpapi/backfills.go)
- [internal/transport/httpapi/plugins.go](internal/transport/httpapi/plugins.go)
- [internal/transport/httpapi/public_details.go](internal/transport/httpapi/public_details.go)
- [internal/transport/httpapi/public_messages_test.go](internal/transport/httpapi/public_messages_test.go)
- [internal/transport/httpapi/quarantine.go](internal/transport/httpapi/quarantine.go)
- [plugins/hosted-embed/README.md](plugins/hosted-embed/README.md)
- [plugins/hosted-embed/configuration.go](plugins/hosted-embed/configuration.go)
- [plugins/hosted-embed/ingestion.go](plugins/hosted-embed/ingestion.go)
- [plugins/hosted-embed/ingestion_test.go](plugins/hosted-embed/ingestion_test.go)
- [plugins/hosted-embed/main.go](plugins/hosted-embed/main.go)
- [plugins/hosted-embed/provider.go](plugins/hosted-embed/provider.go)
- [plugins/hosted-embed/provider_gate.go](plugins/hosted-embed/provider_gate.go)
- [plugins/hosted-embed/quivr-plugin.yaml](plugins/hosted-embed/quivr-plugin.yaml)
- [plugins/hosted-embed/tokenizer.go](plugins/hosted-embed/tokenizer.go)
- [plugins/hosted-embed/tokenizer_test.go](plugins/hosted-embed/tokenizer_test.go)
- [scripts/hosted_embed_plugin.py](scripts/hosted_embed_plugin.py)
- [scripts/test_embedding_api.py](scripts/test_embedding_api.py)
- [tests/acceptance/hosted_redeploy_test.go](tests/acceptance/hosted_redeploy_test.go)

</details>



## Purpose and Scope
This page details the implementation, architecture, and operational lifecycle of Quivr's hosted embedding services. It covers the `hosted.embed` Go ingestion plugin (`plugins/hosted-embed/`), Modal-hosted GPU models like EmbeddingGemma (`deploy/modal/`), tokenizer pinning and helper subprocesses (`plugins/hosted-embed/tokenizer.go`), vector model switching, backfills, corpus promotion, rollback, and service warming routines.

---

## 1. Hosted-Embed Plugin Architecture and Providers

The `hosted.embed` plugin is an independent Go executable that implements the Quivr plugin contract [plugins/hosted-embed/README.md:1-8](). It routes document segmentation and vector generation to OpenAI-compatible or Cohere v2 HTTP APIs [plugins/hosted-embed/README.md:3-5](). 

The configuration is parsed and validated in `plugins/hosted-embed/configuration.go` [plugins/hosted-embed/configuration.go:52-133](), enforcing strict bounds on dimensions, batch sizes, and timeout parameters. The primary runtime loop is governed by the `ingester` structure in `plugins/hosted-embed/ingestion.go`:

```go
type ingester struct {
	config    configuration
	provider  provider
	queries   *provider
	documents *documentBatcher
	mu        sync.Mutex
	cache     map[[32]byte]*list.Element
	order     *list.List
	bytes     int
	tokenizer tokenCounter
}
```
[plugins/hosted-embed/ingestion.go:17-27]()

Document processing relies on `SegmentAndEmbed`, which batches text inputs according to `BatchSize` and `BatchTokens`, consulting an LRU cache before invoking the remote provider [plugins/hosted-embed/ingestion.go:68-141](). Query routing is handled separately via `EmbedQuery`, which applies distinct timeout and admission disciplines [plugins/hosted-embed/ingestion.go:142-187]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL["Natural Language Space"] -->|"IngestRequest"| S1["ingester.SegmentAndEmbed"]
    S1 -->|"tokenCounter"| S2["localTokenizer.Encode"]
    S2 -->|"Batching & Hashing"| S3["provider.embed"]
    S3 -->|"HTTP POST /embeddings"| S4["RemoteProviderEndpoint"]
    S4 -->|"Vector Output"| S1
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for ingestion embedding in `hosted.embed`.*

**Sources:** `plugins/hosted-embed/README.md:1-8()`, `plugins/hosted-embed/ingestion.go:17-27()`, `plugins/hosted-embed/ingestion.go:68-187()`, `plugins/hosted-embed/configuration.go:52-133()`

---

## 2. Modal Deployment and EmbeddingGemma Service

For deployments requiring GPU acceleration, Quivr provides a Modal-based server package under `deploy/modal/` [deploy/modal/embeddinggemma.py:1-84](). The service hosts `google/embeddinggemma-2` on an L4, A10G, or L40S GPU container using SentenceTransformers and PyTorch [deploy/modal/embeddinggemma.py:43-57]().

The HTTP boundary is implemented in `deploy/modal/embedding_api.py`, which defines an authenticated ASGI application independent of Modal-specific container imports [deploy/modal/embedding_api.py:1-12]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL["Client Request"] -->|"HTTP POST /v1/embeddings"| A1["create_app()"]
    A1 -->|"Bearer Token Check"| A2["request_texts()"]
    A2 -->|"Batching Hook"| A3["Encoder.encode()"]
    A3 -->|"SentenceTransformer.encode"| A4["GPU Kernel"]
    A4 -->|"Float Vectors"| A1

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for the Modal EmbeddingGemma ASGI gateway.*

The `create_app` function validates headers against `EMBED_API_KEY` before reading request bodies [deploy/modal/embedding_api.py:72-105]() and ensures input text size boundaries (`MAX_TEXT_BYTES`) and vector dimensions are strictly maintained [deploy/modal/embedding_api.py:29-50]().

**Sources:** `deploy/modal/embeddinggemma.py:1-85()`, `deploy/modal/embedding_api.py:1-142()`, `deploy/modal/README.md:1-92()`

---

## 3. Tokenizer Pinning and Local Helper Pools

To guarantee precise token budgeting without remote round-trips during segmentation, `hosted.embed` supports a hash-pinned local tokenizer runner (`plugins/hosted-embed/tokenizer.go`) [plugins/hosted-embed/tokenizer.go:1-224](). 

The `localTokenizer` struct maintains a pool of persistent Python subprocesses executing tokenization via `tokenizers==0.23.2`:

```go
type localTokenizer struct {
	slots     chan *tokenizerProcess
	closed    chan struct{}
	closeOnce sync.Once
	ready     chan struct{}
	log       *slog.Logger
	helpers   atomic.Int64
	restarts  atomic.Int64
}
```
[plugins/hosted-embed/tokenizer.go:60-68]()

Each helper process validates the model file SHA256 checksum and enforces strict version checks (`0.23.2`) upon startup [plugins/hosted-embed/tokenizer.go:110-130](). Communication occurs over JSON lines streamed via standard input and output pipes with strict byte limits and execution timeouts [plugins/hosted-embed/tokenizer.go:144-221]().

**Sources:** `plugins/hosted-embed/tokenizer.go:1-224()`, `plugins/hosted-embed/README.md:62-88()`

---

## 4. Vector Model Switching, Backfills, Promotion, and Rollback

Switching vector models requires running a secondary model alongside the primary one, backfilling historical documents, comparing performance, and cutting over search traffic [docs-site/run-quivr/switch-a-vector-model.mdx:1-39]().

```mermaid
graph TD
    subcode["Deployment Lifecycle"]
    A["Deploy Secondary Model Plugin"] -->|"Ingestion Route Evaluation"| B["Backfill / Rebuild Corpus"]
    B -->|"POST /v0/corpora/{id}/rebuilds"| C["Verify Coverage Statistics"]
    C -->|"GET /v0/corpora/{id}/vector-spaces"| D["Atomic Route Cutover"]
    D -->|"Retain Previous Plugin"| E["Rollback Ready"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Corpus rebuild and model promotion state machine.*

### Rebuild Workflow
1. **Prepare Manifest**: Register the secondary model with a distinct `plugin_id` and configuration [plugins/hosted-embed/README.md:131-137]().
2. **Backfill Execution**: For each target corpus, trigger a rebuild via the operator API:
   ```http
   POST /v0/corpora/{corpus_id}/rebuilds
   ```
   [deploy/modal/README.md:70-74]()
3. **Coverage Validation**: Poll `GET /v0/corpora/{corpus_id}/vector-spaces` to confirm that `coverage.segments` matches `coverage.total_segments` [deploy/modal/README.md:76-79]().
4. **Rollback Discipline**: Retain the prior model's runner and endpoints to allow reverting generation routes if divergence is detected [docs-site/run-quivr/switch-a-vector-model.mdx:39-40]().

**Sources:** `docs-site/run-quivr/switch-a-vector-model.mdx:1-118()`, `deploy/modal/README.md:57-92()`

---

## 5. Warming and Local Query Path

To optimize search query latency, an OpenAI-format deployment can execute a pinned local text encoder on a loopback interface (`QUIVR_HOSTED_QUERY_URL`) [plugins/hosted-embed/README.md:62-70](). 

The local query binding is initialized in `internal/app/warm.go` and verified during startup via `localQueries` [plugins/hosted-embed/provider.go:34-75](). The local readiness probe checks `/health`, confirming that the model identifier, dimension count, and hexadecimal `source_revision` match the immutable pin requirements [plugins/hosted-embed/provider.go:59-70](). 

Queries routed to this local endpoint bypass remote bearer authentication keys and operate under isolated request slots with a strict 1-second ceiling [plugins/hosted-embed/README.md:66-70]().

**Sources:** `plugins/hosted-embed/README.md:62-90()`, `plugins/hosted-embed/provider.go:34-75()`, `internal/app/warm.go:1-50()`

---

# Page: Testing, CI and Release

# Testing, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/measure-upgrade.yml](.github/workflows/measure-upgrade.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [.github/workflows/security-nightly.yml](.github/workflows/security-nightly.yml)
- [.github/workflows/verify-nightly.yml](.github/workflows/verify-nightly.yml)
- [.github/workflows/verify.yml](.github/workflows/verify.yml)
- [SECURITY.md](SECURITY.md)
- [deploy/images/README.md](deploy/images/README.md)
- [deploy/single-machine/setup.py](deploy/single-machine/setup.py)
- [docs-site/run-quivr/security.mdx](docs-site/run-quivr/security.mdx)
- [docs/agents/testing.md](docs/agents/testing.md)
- [internal/content/registry_test.go](internal/content/registry_test.go)
- [plugins/rss/README.md](plugins/rss/README.md)
- [plugins/rss/parity_test.go](plugins/rss/parity_test.go)
- [plugins/rss/rss.go](plugins/rss/rss.go)
- [plugins/rss/rss_test.go](plugins/rss/rss_test.go)
- [scripts/image_smoke.py](scripts/image_smoke.py)
- [scripts/release_images.py](scripts/release_images.py)
- [scripts/release_scan.py](scripts/release_scan.py)
- [scripts/test_release_images.py](scripts/test_release_images.py)
- [scripts/test_release_scan.py](scripts/test_release_scan.py)
- [scripts/test_single_machine.py](scripts/test_single_machine.py)
- [tests/acceptance/connectors_rss_test.go](tests/acceptance/connectors_rss_test.go)

</details>



## Purpose and Scope
This page provides a high-level overview of the verification strategy, continuous integration (CI) workflows, supply chain security, and release automation for the Quivr 2 engine. Quivr employs a robust verification architecture spanning unit tests, PostgreSQL storage adapters, acceptance test suites, nightly correctness proofs, and automated container image releases signed with Cosign and inventoried with Syft/Grype.

For comprehensive details on specific sub-topics, refer to the child pages:
- [Test Suites and Local Harness](#9.1) — covers `tests/acceptance`, `tests/fakes`, load scenarios, and `scripts/local.py`.
- [CI Workflows and Supply Chain Security](#9.2) — covers GitHub Actions (`verify.yml`, `release-images.yml`), `ci_select.py`, vulnerability scanning, and signing.
- [Versioning and Releases](#9.3) — covers Release Please configuration, `version.txt`, and rolling image aliases.
- [Search Quality Evaluation](#9.4) — covers `scripts/eval`, search trials, campaigns, and MLflow result tracking.

Sources:
- [.github/workflows/verify.yml:1-40]()
- [docs/agents/testing.md:1-42]()

---

## Verification and CI Architecture

Quivr's verification framework is designed to run fast feedback loops locally and comprehensive end-to-end matrix validations in GitHub Actions. The test runner infrastructure categorizes tests by boundary level—from pure unit rules up to live acceptance user journeys (`docs/agents/testing.md:28-38`).

Title: Verification and CI Pipeline Architecture
```mermaid
graph TD
    PR["PullRequestEvent"] --> PathsFilter["workflows/verify.yml paths-filter"]
    PathsFilter --> CiSelect["scripts/ci_select.py"]
    CiSelect --> MatrixJobs["check-group matrix"]
    MatrixJobs --> UnitTests["Go/Python Unit Tests"]
    MatrixJobs --> PostgresAdapters["make adapter-postgres"]
    MatrixJobs --> Acceptance["tests/acceptance local stack"]
    
    ReleaseEvent["ReleasePublishedEvent"] --> ReleaseWorkflow["workflows/release-images.yml"]
    ReleaseWorkflow --> ReleaseInv["scripts/release_images.py inventory"]
    ReleaseInv --> DockerBuild["docker/build-push-action"]
    DockerBuild --> SmokeTest["scripts/image_smoke.py"]
    SmokeTest --> SBOM["syft SPDX Generation"]
    SBOM --> GrypeScan["scripts/scan_image.sh grype"]
    GrypeScan --> CosignSign["scripts/sign_image.sh cosign"]
```
Sources:
- [.github/workflows/verify.yml:1-77]()
- [.github/workflows/release-images.yml:1-53]()
- [docs/agents/testing.md:28-38]()

---

## 9.1 Test Suites and Local Harness
The local verification harness coordinates multi-container test environments via `scripts/local.py` and supports targeted test execution through `make verify` [.github/workflows/verify-nightly.yml:33-33](). Tests are structured across multiple layers: pure unit checks, persistent PostgreSQL adapter storage tests, and acceptance suites (`tests/acceptance`) validating cross-component boundaries against a local stack.

For details on local test execution, `gotest.py` reporting, and acceptance harness rules, see [Test Suites and Local Harness](#9.1).

Sources:
- [.github/workflows/verify-nightly.yml:33-33]()
- [docs/agents/testing.md:28-43]()

---

## 9.2 CI Workflows and Supply Chain Security
Continuous integration is driven by GitHub Actions workflows including `verify.yml`, `verify-nightly.yml`, and `security-nightly.yml` [.github/workflows/verify.yml:1-13](), [.github/workflows/verify-nightly.yml:1-5](), [.github/workflows/security-nightly.yml:1-5](). When container images are published on release, `.github/workflows/release-images.yml` generates Syft Software Bills of Materials (SBOMs), scans containers using Grype (`scripts/scan_image.sh`), runs runtime smoke checks (`scripts/image_smoke.py`), and signs artifacts using Cosign (`scripts/sign_image.sh`) [.github/workflows/release-images.yml:100-150]().

For details on path filtering, `govulncheck`, SBOM generation, and cryptographic attestation, see [CI Workflows and Supply Chain Security](#9.2).

Sources:
- [.github/workflows/verify.yml:1-13]()
- [.github/workflows/release-images.yml:100-150]()
- [.github/workflows/security-nightly.yml:1-5]()

---

## 9.3 Versioning and Releases
Releases are managed via Release Please, tracking version manifests, `version.txt`, and conventional commit conventions [deploy/images/README.md:1-33](). First-party container images and runtime plugins are discovered dynamically (`scripts/release_images.py`), pushed to GitHub Container Registry (GHCR) with immutable digests, and tagged alongside rolling version aliases [deploy/images/README.md:34-57]().

Title: Container Release and Artifact Pipeline
```mermaid
graph TD
    ReleasePlease["Release-Please Manifest"] --> VersionFile["version.txt"]
    VersionFile --> ReleaseScript["scripts/release_images.py"]
    ReleaseScript --> ImageMatrix["Matrix of First-Party Images"]
    ImageMatrix --> GHCR["ghcr.io/the-vibe-company/*"]
    GHCR --> SyftSBOM["syft spdx json"]
    GHCR --> GrypeVerify["grype vulnerability rejection"]
    GHCR --> CosignSign["cosign/GitHub OIDC Attestation"]
    CosignSign --> ReleaseAssets["GitHub Release Assets & images.txt"]
```
Sources:
- [deploy/images/README.md:1-57]()
- [scripts/release_images.py:26-54]()

For details on version numbering, upgrade measurements, and compatibility docs, see [Versioning and Releases](#9.3).

Sources:
- [deploy/images/README.md:1-57]()
- [scripts/release_images.py:26-54]()

---

## 9.4 Search Quality Evaluation
Search relevance, latency, and cost trade-offs are evaluated using search trials and campaigns under `scripts/eval`. These evaluations utilize control and campaign stores, promotion gates, and MLflow result tracking to protect core search quality against regressions.

For details on search campaign setup, Modal runners, and bakeoff metrics, see [Search Quality Evaluation](#9.4).

Sources:
- [docs/agents/testing.md:36-37]()

---

# Page: Test Suites and Local Harness

# Test Suites and Local Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [deploy/compose/compose.macos.yaml](deploy/compose/compose.macos.yaml)
- [docs-site/plugins/first-plugin.mdx](docs-site/plugins/first-plugin.mdx)
- [docs/agents/testing.md](docs/agents/testing.md)
- [docs/quivr-v2-local-harness.md](docs/quivr-v2-local-harness.md)
- [docs/quivr-v2-remaining-limits.md](docs/quivr-v2-remaining-limits.md)
- [internal/content/registry_test.go](internal/content/registry_test.go)
- [internal/orchestration/temporal/ingestion_batches.go](internal/orchestration/temporal/ingestion_batches.go)
- [internal/orchestration/temporal/ingestion_batches_test.go](internal/orchestration/temporal/ingestion_batches_test.go)
- [plugins/core-ingest/go.mod](plugins/core-ingest/go.mod)
- [plugins/core-ingest/go.sum](plugins/core-ingest/go.sum)
- [plugins/core-retrieve/go.mod](plugins/core-retrieve/go.mod)
- [plugins/core-retrieve/go.sum](plugins/core-retrieve/go.sum)
- [plugins/rss/README.md](plugins/rss/README.md)
- [plugins/rss/parity_test.go](plugins/rss/parity_test.go)
- [plugins/rss/rss.go](plugins/rss/rss.go)
- [plugins/rss/rss_test.go](plugins/rss/rss_test.go)
- [scripts/check.py](scripts/check.py)
- [scripts/ci_summary.py](scripts/ci_summary.py)
- [scripts/gotest.py](scripts/gotest.py)
- [scripts/inventory.py](scripts/inventory.py)
- [scripts/load.py](scripts/load.py)
- [scripts/load_report.py](scripts/load_report.py)
- [scripts/load_scenarios.py](scripts/load_scenarios.py)
- [scripts/load_stack.py](scripts/load_stack.py)
- [scripts/local.py](scripts/local.py)
- [scripts/plugin_sdk_go.sh](scripts/plugin_sdk_go.sh)
- [scripts/test_ci_output.py](scripts/test_ci_output.py)
- [scripts/test_load.py](scripts/test_load.py)
- [scripts/test_local.py](scripts/test_local.py)
- [scripts/verify_report.py](scripts/verify_report.py)
- [sdks/go/go.mod](sdks/go/go.mod)
- [sdks/go/go.sum](sdks/go/go.sum)
- [tests/acceptance/connectors_rss_test.go](tests/acceptance/connectors_rss_test.go)
- [tests/acceptance/delivery_retry_test.go](tests/acceptance/delivery_retry_test.go)
- [tests/acceptance/delivery_test.go](tests/acceptance/delivery_test.go)
- [tests/fakes/load-plugin/go.mod](tests/fakes/load-plugin/go.mod)
- [tests/fakes/load-plugin/go.sum](tests/fakes/load-plugin/go.sum)
- [third_party/README.md](third_party/README.md)

</details>



The local verification harness and test suites provide an isolated, deterministic runtime environment to validate Quivr 2 core components, HTTP contracts, background orchestration, webhook deliveries, and plugin boundaries. This page details the implementation of `scripts/local.py`, the `Stack` management architecture, `make verify` flows, acceptance suites in `tests/acceptance/`, test fakes, and synthetic load tooling.

---

## 1. Local Harness and Stack Architecture (`scripts/local.py`)

The local harness orchestrates host Go processes (the core API, workers, and migration tools) alongside isolated backing services (PostgreSQL, Weaviate, Temporal, and SeaweedFS) via Docker Compose [scripts/local.py:2-3](). 

Every verification or development session instantiates a `Stack` object defined in `scripts/local.py`. The `Stack` class manages a secure, private per-stack directory under `.scratch/` with strict permissions (`0700` for directories, `0600` for `state.json`) [scripts/local.py:86-90]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS["Developer request: make dev / make verify"] -->|Invokes| CLI["scripts/local.py Stack"]
    end
    subgraph "CodeEntitySpace"
        CLI -->|Initializes| SDIR[".scratch/<name> directory 0700"]
        SDIR -->|Writes State| SFILE["state.json 0600"]
        SFILE -->|Allocates Ports| PortAlloc["ports.allocate (scripts/ports.py)"]
        CLI -->|Executes Compose| ComposeCmd["Stack.compose() -> deploy/compose/compose.yaml"]
    end
```
*Figure 1: Natural Language Space to Code Entity Space for Stack bootstrap and isolation.*

Sources: `[scripts/local.py:79-112]()`, `[docs/quivr-v2-local-harness.md:32-38]()`

### Key Harness Configuration Overrides
To avoid wall-clock timeouts during automated verification, the harness injects shortened timing profiles and behavior overrides:
- **Delivery Overrides (`DELIVERY_OVERRIDES`)**: Reduces initial retry interval to `2s`, cap to `2s`, and delivery window to `20s`, allowing rapid verification of retry mechanics [scripts/local.py:50]().
- **Prune Overrides (`PRUNE_OVERRIDES`)**: Forces short-retention change journal pruning on organization `org_r` (`1s` interval, `2s` retention) to prove cursor expiry and journal cleanup [scripts/local.py:53]().
- **Port Allocation (`ports.allocate`)**: Ensures all service ports are leased from a dedicated range outside ephemeral bands to avoid port collision across parallel test runs [scripts/local.py:61-63]() [docs/quivr-v2-local-harness.md:77-89]().

Sources: `[scripts/local.py:42-63]()`, `[docs/quivr-v2-local-harness.md:77-89]()`

---

## 2. Test Levels and Verification Strategy

Quivr 2 enforces a strict tiering of test levels based on execution speed, isolation, and boundaries [docs/agents/testing.md:30-38]().

| Level | Tool | Target / Scope | Budget |
| --- | --- | --- | --- |
| **Unit** | `go test`, `scripts/test_*.py`, `node --test` | Parsing, validation, mapping, pure rules | Seconds per package (no network/Docker) |
| **Adapter** | `make adapter-postgres` | SQL and storage behavior on real PostgreSQL | ~1 minute for suite |
| **Acceptance** | `tests/acceptance` on local stack | User journeys, cross-component contracts, recovery | ~10s per test |
| **Browser** | Playwright in `quivr-search/tests` | Critical UI paths and search views | ~15s per spec |
| **Measurement** | `make measure`, `make eval` | Relevance, latency, cost metrics | Outside PR path |

The top-level verification target `make verify` runs `make check` (unit tests, contract checks, documentation inventory validation, Go vet) followed by the acceptance scenario runner inside an isolated Compose project [Makefile:19-25]() [docs/quivr-v2-local-harness.md:32-41]().

Sources: `[Makefile:19-25]()`, `[docs/agents/testing.md:30-38]()`, `[docs/quivr-v2-local-harness.md:32-41]()`

---

## 3. Acceptance Suites and Webhook Delivery Recovery

Acceptance tests in `tests/acceptance/` communicate exclusively with the public HTTP API and verify end-to-end multi-component integration [docs/agents/testing.md:34]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS["End-to-end webhook retry & recovery scenario"] -->|Runs| TestCode["tests/acceptance/delivery_retry_test.go"]
    end
    subgraph "CodeEntitySpace"
        TestCode -->|Calls HTTP API| API["/v0/subscriptions & /v0/records"]
        API -->|Dispatches via Temporal| Workflow["ingestionBatchWorkflow (internal/orchestration/temporal/ingestion_batches.go)"]
        Workflow -->|Commits Match| MatchStore["Database / Change Feed"]
        MatchStore -->|Attempts Delivery| Receiver["captureReceiver (local HTTP sink)"]
        Receiver -->|Returns 503 / 204| DeliveryLoop["Delivery Worker / Retry Engine"]
    end
```
*Figure 2: Natural Language Space to Code Entity Space mapping for webhook delivery retry acceptance workflows.*

Sources: `[tests/acceptance/delivery_retry_test.go:99-127]()`, `[internal/orchestration/temporal/ingestion_batches.go:19-63]()`

### Delivery Retry Recovery Verification
`TestMonitoringDeliveryRecoversFromTemporaryFailure` validates that a webhook destination responding with `503 Service Unavailable` twice followed by `204 No Content` successfully recovers on the same logical Delivery and Match [tests/acceptance/delivery_retry_test.go:99-127](). Each retry attempt generates an append-only attempt history record (`retryable_error`, `retryable_error`, `acknowledged`) while preserving identical event payload bytes and cryptographic signatures [tests/acceptance/delivery_retry_test.go:74-127]().

Sources: `[tests/acceptance/delivery_retry_test.go:74-127]()`

---

## 4. Harness Fakes, Load Scenarios, and Conformance

In addition to core acceptance tests, the codebase maintains specialized fakes and load drivers:
- **Test Fakes (`tests/fakes/`)**: Includes mock plugin implementations (`load-plugin`) used to test SDK boundaries, manifest validation, and plugin protocol version negotiation [tests/fakes/load-plugin/go.mod:1-21]().
- **Synthetic Load Harness (`scripts/load.py`)**: Executes open-loop concurrency workloads against running stacks, tracking arrival offsets, burst multipliers, and webhook arrival latencies through a dedicated thread-safe `Receiver` [scripts/load.py:54-112]() [scripts/load.py:155-175]().
- **Temporal Workflow Unit Tests (`internal/orchestration/temporal/ingestion_batches_test.go`)**: Exercises workflow batching, concurrency limits (`ingestionReceiptConcurrency`), activity heartbeating, and error isolation without requiring a live Temporal server [internal/orchestration/temporal/ingestion_batches_test.go:27-133]().

Sources: `[tests/fakes/load-plugin/go.mod:1-22]`, `[scripts/load.py:54-175]()`, `[internal/orchestration/temporal/ingestion_batches_test.go:27-133]()`

---

# Page: CI Workflows and Supply Chain Security

# CI Workflows and Supply Chain Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/grype-database-restore/action.yml](.github/actions/grype-database-restore/action.yml)
- [.github/actions/grype-database/action.yml](.github/actions/grype-database/action.yml)
- [.github/workflows/measure-upgrade.yml](.github/workflows/measure-upgrade.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [.github/workflows/security-nightly.yml](.github/workflows/security-nightly.yml)
- [.github/workflows/verify-metadata.yml](.github/workflows/verify-metadata.yml)
- [.github/workflows/verify-nightly.yml](.github/workflows/verify-nightly.yml)
- [.github/workflows/verify.yml](.github/workflows/verify.yml)
- [SECURITY.md](SECURITY.md)
- [deploy/images/README.md](deploy/images/README.md)
- [deploy/single-machine/setup.py](deploy/single-machine/setup.py)
- [docs-site/run-quivr/security.mdx](docs-site/run-quivr/security.mdx)
- [scripts/ci_select.py](scripts/ci_select.py)
- [scripts/image_context.py](scripts/image_context.py)
- [scripts/image_smoke.py](scripts/image_smoke.py)
- [scripts/install_cosign.sh](scripts/install_cosign.sh)
- [scripts/release_images.py](scripts/release_images.py)
- [scripts/release_scan.py](scripts/release_scan.py)
- [scripts/sign_image.sh](scripts/sign_image.sh)
- [scripts/test_ci_select.py](scripts/test_ci_select.py)
- [scripts/test_image_context.py](scripts/test_image_context.py)
- [scripts/test_release_images.py](scripts/test_release_images.py)
- [scripts/test_release_scan.py](scripts/test_release_scan.py)
- [scripts/test_sign_image.py](scripts/test_sign_image.py)
- [scripts/test_single_machine.py](scripts/test_single_machine.py)
- [tools/cosign/conflict_test.go](tools/cosign/conflict_test.go)
- [tools/cosign/go.mod](tools/cosign/go.mod)
- [tools/cosign/go.sum](tools/cosign/go.sum)

</details>



## Purpose and Scope
This page details the Continuous Integration (CI), automated verification pipelines, and supply chain security architecture for Quivr 2 (`https://github.com/The-Vibe-Company/quivr`). It covers GitHub Actions workflows (`verify.yml`, `verify-nightly.yml`, `security-nightly.yml`, `release-images.yml`), path-filtering and dynamic matrix selection via `scripts/ci_select.py`, vulnerability scanning (`govulncheck`, Grype), SBOM generation (Syft), container image smoke tests (`scripts/image_smoke.py`), and Cosign OIDC image signing.

---

## GitHub Actions Workflows Overview
Quivr uses structured GitHub Actions workflows to manage continuous integration, nightly correctness checks, security scans, and immutable image releases.

```mermaid
graph TD
    Trigger["Push / PR / Dispatch"] --> PathsFilter["paths-filter job .github/workflows/verify.yml"]
    PathsFilter --> CiSelect["scripts/ci_select.py .github/workflows/verify.yml"]
    CiSelect --> CheckGroup["check matrix.group .github/workflows/verify.yml"]
    
    ReleaseTrigger["Release Published v2.*"] --> VerifyRelease["verification job .github/workflows/release-images.yml"]
    VerifyRelease --> PrepareImages["prepare job scripts/release_images.py"]
    PrepareImages --> BuildImages["build & push digest docker/build-push-action"]
    BuildImages --> SmokeTest["scripts/image_smoke.py"]
    SmokeTest --> SbomScan["Syft SBOM & Grype Scan"]
    SbomScan --> SignImage["Cosign OIDC Sign scripts/sign_image.sh"]
```
*Sources: [.github/workflows/verify.yml:1-168](), [.github/workflows/release-images.yml:1-160]()*

The primary workflows include:
- `verify.yml`: Runs merge-base selectors and feeds PR/main test matrices across backend components [.github/workflows/verify.yml:1-24]().
- `verify-nightly.yml`: Executes nightly correctness proofs, including ingestion parity vectors and Weaviate upgrade tests [.github/workflows/verify-nightly.yml:1-72]().
- `security-nightly.yml`: Runs scheduled vulnerability scans against published image releases using Grype [.github/workflows/security-nightly.yml:1-79]().
- `release-images.yml`: Triggers on published `v2.*` releases to build, scan, SBOM, smoke-test, and sign immutable container images [.github/workflows/release-images.yml:1-160]().

*Sources: [.github/workflows/verify.yml:1-24](), [.github/workflows/verify-nightly.yml:1-72](), [.github/workflows/security-nightly.yml:1-79](), [.github/workflows/release-images.yml:1-160]()*

---

## Path Filtering and `ci_select.py`
To optimize CI feedback and avoid running expensive verification suites on unrelated changes, Quivr uses an intelligent path-filtering mechanism driven by `scripts/ci_select.py` [.github/workflows/verify.yml:25-70]().

The `paths-filter` job resolves the immutable commit and runs `scripts/ci_select.py` to inspect changed paths via git diffs (`scripts/test_ci_select.py`) [.github/workflows/verify.yml:46-70](), [scripts/test_ci_select.py:81-100](). It dynamically outputs group matrices, site flags, and container image build targets [scripts/test_ci_select.py:35-58]().

```mermaid
graph TD
    GitDiff["Git Changed Paths scripts/test_ci_select.py"] --> CiSelect["scripts/ci_select.py"]
    CiSelect --> Evaluate["Classify Paths: docs, core, plugins, sdks, eval"]
    Evaluate --> SelectGroups["Select Test Matrices & Groups .github/workflows/verify.yml"]
    SelectGroups --> SelectImages["Determine Image Build Matrix scripts/release_images.py"]
```
*Sources: [.github/workflows/verify.yml:25-70](), [scripts/test_ci_select.py:35-100]()*, [scripts/ci_select.py:1-191]()

*Sources: [.github/workflows/verify.yml:25-70](), [scripts/test_ci_select.py:35-100](), [scripts/ci_select.py:1-191]()*

---

## Supply Chain Security and Vulnerability Scanning
Supply chain security is enforced through static vulnerability checks and dependency analysis across Go and Python modules, as well as container images.

- **Go Vulnerability Check**: Evaluates Go dependencies for known vulnerabilities using `govulncheck`.
- **Syft SBOM Generation**: Generates comprehensive SPDX SBOMs (`.spdx.json`) for every built component and plugin image (`.github/workflows/release-images.yml`) [sources/inventory](.github/workflows/release-images.yml:108-115)().
- **Grype Scanning**: Scans immutable image digests using Grype (`scripts/scan_image.sh`) to reject critical vulnerabilities with an available fix [sources/grype](.github/workflows/release-images.yml:116-121](), [.github/workflows/security-nightly.yml:63-67]().

```mermaid
graph TD
    ImageBuild["Immutable Image Digest ghcr.io/...@sha256:..."] --> SyftSBOM["syft registry:IMAGE SPDX SBOM .github/workflows/release-images.yml"]
    SyftSBOM --> GrypeScan["scripts/scan_image.sh Grype vulnerability scan"]
    GrypeScan --> CheckFindings{"Critical Vuln with Fix?"}
    CheckFindings -- "Yes" --> FailPipeline["Reject Build & Pack Artifacts"]
    CheckFindings -- "No" --> ProceedSign["Proceed to Cosign Signing"]
```
*Sources: [.github/workflows/release-images.yml:108-121](), [.github/workflows/security-nightly.yml:63-67]()*

*Sources: [.github/workflows/release-images.yml:108-121](), [.github/workflows/security-nightly.yml:63-67]()*

---

## Image Verification, Smoke Tests, and Cosign Signing
Once images are built, pushed by digest, and scanned, they undergo rigorous runtime validation before being cryptographically signed.

1. **Image Context Guard (`scripts/image_context.py`)**: Ensures that Dockerfiles correctly copy all required transitive Go packages, python modules, and web server imports (`scripts/test_image_context.py`) [scripts/image_context.py:1-112](), [scripts/test_image_context.py:24-103]().
2. **Runtime Smoke Tests (`scripts/image_smoke.py`)**: Executes `scripts/image_smoke.py` to verify the published runtime container as UID/GID 10001 with a read-only root filesystem [.github/workflows/release-images.yml:92-100](), [deploy/images/README.md:43-44]().
3. **Cosign OIDC Signing (`scripts/sign_image.sh`)**: Cryptographically signs the immutable image reference and its corresponding SBOM attestation using Cosign backed by GitHub Actions OIDC tokens [sources/cosign](.github/workflows/release-images.yml:133-150](), [deploy/images/README.md:46]().

```mermaid
graph TD
    BuiltImage["Published Image Digest .github/workflows/release-images.yml"] --> ContextGuard["scripts/image_context.py Validation"]
    ContextGuard --> SmokeTest["scripts/image_smoke.py Runtime Smoke Test"]
    SmokeTest --> CosignSign["scripts/sign_image.sh Cosign OIDC Signature & SBOM Attestation"]
    CosignSign --> RecordImage["Record Signed Image in signed-images/"]
```
*Sources: [.github/workflows/release-images.yml:92-155](), [scripts/image_context.py:1-112](), [deploy/images/README.md:43-46]()*

*Sources: [.github/workflows/release-images.yml:92-155](), [scripts/image_context.py:1-112](), [deploy/images/README.md:43-46]()*

---

# Page: Versioning and Releases

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [contracts/shared/v0/manifest.schema.json](contracts/shared/v0/manifest.schema.json)
- [internal/orchestration/temporal/ingestion_test.go](internal/orchestration/temporal/ingestion_test.go)
- [release-please-config.json](release-please-config.json)
- [scripts/measure_upgrade.py](scripts/measure_upgrade.py)
- [scripts/test_measure_upgrade.py](scripts/test_measure_upgrade.py)
- [sdks/python/src/quivr_plugin/schemas/shared/v0/manifest.schema.json](sdks/python/src/quivr_plugin/schemas/shared/v0/manifest.schema.json)
- [tests/acceptance/normalizer_failures_test.go](tests/acceptance/normalizer_failures_test.go)
- [version.txt](version.txt)

</details>



This page documents the versioning schema, release automation pipelines, changelog conventions, image aliasing strategies, compatibility constraints, and upgrade measurement mechanisms used in the Quivr engine.

---

## 1. Release Automation and Configuration

Quivr automates its release lifecycle using Google's Release Please action. The release configuration defines how packages are versioned, how pull requests are generated from Conventional Commits, and how version files are synchronized across the repository.

The configuration is anchored by `release-please-config.json` [.release-please-config.json:1-12]() and `.release-please-manifest.json` [.release-please-manifest.json:1-3](). The GitHub Actions workflow `.github/workflows/release-please.yml` [.github/workflows/release-please.yml:1-25]() triggers on pushes to the `main` branch, evaluating commits to produce automated release PRs.

```mermaid
graph TD
    A["PushToMainBranch"] --> B["GitHubActionsWorkflow"]
    B --> C["ReleasePleaseAction"]
    C --> D["ReleasePleaseConfig"]
    C --> E["ReleaseManifest"]
    D --> F["UpdateVersionTxt"]
    E --> G["UpdateChangelogMd"]
    F --> H["CreateReleasePR"]
    G --> H

    subgraph "Code Entity Space"
        B["[.github/workflows/release-please.yml]()"]
        C["googleapis/release-please-action"]
        D["[release-please-config.json]()"]
        E["[.release-please-manifest.json]()"]
        F["[version.txt]()"]
        G["[CHANGELOG.md]()"]
    end

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```
*Figure 1: Release Automation Pipeline mapping workflow invocation to configuration files.*

Sources: [.github/workflows/release-please.yml:1-25](), [.release-please-manifest.json:1-3](), [release-please-config.json:1-12]()

---

## 2. Versioning Conventions and Changelogs

Quivr follows Semantic Versioning 2.0.0, currently operating within the `2.0.0-alpha.x` release lineage. The single source of truth for the engine's current release version is maintained in `version.txt` [version.txt:1]().

Changelogs are generated automatically via Conventional Commits interpreted by Release Please. Breaking changes, features, and bug fixes are categorized in `CHANGELOG.md` [CHANGELOG.md:1-46](). When breaking changes occur (such as storage schema or queue protocol updates), footers indicate incompatible upgrade paths that require data exports or resets [CHANGELOG.md:6-11]().

Sources: [version.txt:1](), [CHANGELOG.md:1-46]()

---

## 3. Rolling Image Aliases and Distribution

Container images for the core binaries (`quivr api`, `quivr worker`, `quivr migrate`) as well as supporting components are tagged and pushed during release pipelines. 

- **Exact Version Tags**: Every release produces immutable tags corresponding to the version string (e.g., `v2.0.0-alpha.7`).
- **Rolling Aliases**: Major and minor rolling tags (`v2`, `v2.0`, `latest-alpha`) point to the most recent stable or pre-release builds on the primary branch, facilitating continuous deployments and Helm/Compose updates without pinning verbose tags.

Sources: [.github/workflows/release-please.yml:1-25]()

---

## 4. Compatibility and Known Limits

Due to the rapid iteration cycle in pre-production alpha phases (`2.0.0-alpha.x`), backward compatibility guarantees are strictly bounded:
- **In-Place Upgrades**: In-place upgrades across certain alpha boundaries (e.g., from `2.0.0-alpha.6` and earlier) are unsupported [CHANGELOG.md:8-9]() due to breaking storage engine and work queue structural changes. Installations must be reset or migrated via export/import cycles [CHANGELOG.md:8-9]().
- **Routing and Protocol Locks**: Plugin activation, plan rollbacks, and vector space promotions return asynchronous `202 Accepted` operations requiring poll-based state validation rather than immediate synchronous completions [CHANGELOG.md:10]().

Sources: [CHANGELOG.md:1-46]()

---

## 5. Upgrade Measurement and Verification

To ensure zero-downtime plugin upgrades, rollbacks, and backfills perform correctly under live production load, Quivr uses a specialized test harness defined in `scripts/measure_upgrade.py` [scripts/measure_upgrade.py:1-153]() and validated via unit checks in `scripts/test_measure_upgrade.py` [scripts/test_measure_upgrade.py:1-68]().

```mermaid
graph TD
    A["ExecuteMakeMeasureUpgrade"] --> B["InitializeIsolatedStack"]
    B --> C["RunUpgradeScript"]
    C --> D["InjectLoadAndProxy"]
    D --> E["PerformPluginUpgradeAndDrain"]
    E --> F["RollbackAndVerifyPlanSurvival"]
    F --> G["EvaluateVerdictRules"]
    G --> H["GenerateJsonMarkdownReports"]

    subgraph "Code Entity Space"
        C["[scripts/measure_upgrade.py]()"]
        G["[scripts/test_measure_upgrade.py]()"]
    end

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```
*Figure 2: Upgrade measurement execution and verification feedback loop.*

The measurement runner executes a rigorous 4-phase verification sequence:
1. **Baseline Operation**: Runs version A of an ingestion plugin under normal client write loads.
2. **Hot Upgrade**: Registers and activates version B, observing the graceful drain of version A while workers restart.
3. **Rollback**: Rolls back to version A, testing plan persistence across restarts.
4. **Re-activation and Backfill**: Reactivates version B and triggers a historical record backfill over large vector spaces.

The verdict engine (`m.verdict()`) validates assertions including record uniqueness, zero data loss, adherence to worker heartbeat timeouts during worker termination (`KILLED_DRAIN_BOUND`), and strict separation of API availability failures during controlled restarts [scripts/test_measure_upgrade.py:1-68]().

Sources: [scripts/measure_upgrade.py:1-153](), [scripts/test_measure_upgrade.py:1-68]()

---

# Page: Search Quality Evaluation

# Search Quality Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/mlflow/Dockerfile](deploy/mlflow/Dockerfile)
- [deploy/mlflow/README.md](deploy/mlflow/README.md)
- [deploy/mlflow/entrypoint.py](deploy/mlflow/entrypoint.py)
- [deploy/mlflow/eval-control.sql](deploy/mlflow/eval-control.sql)
- [docs-site/run-quivr/run-search-campaign.mdx](docs-site/run-quivr/run-search-campaign.mdx)
- [docs/agents/evaluation.md](docs/agents/evaluation.md)
- [docs/agents/news-set.md](docs/agents/news-set.md)
- [docs/eval-engine-confirmation.md](docs/eval-engine-confirmation.md)
- [docs/eval-engine-smoke.md](docs/eval-engine-smoke.md)
- [docs/eval-modal.md](docs/eval-modal.md)
- [docs/eval-private-working.md](docs/eval-private-working.md)
- [docs/eval-results.md](docs/eval-results.md)
- [docs/search-campaign-reporting.md](docs/search-campaign-reporting.md)
- [docs/search-campaigns.md](docs/search-campaigns.md)
- [scripts/eval/campaign.py](scripts/eval/campaign.py)
- [scripts/eval/campaign_compute.py](scripts/eval/campaign_compute.py)
- [scripts/eval/campaign_promotion.py](scripts/eval/campaign_promotion.py)
- [scripts/eval/campaign_reporting.py](scripts/eval/campaign_reporting.py)
- [scripts/eval/campaign_store.py](scripts/eval/campaign_store.py)
- [scripts/eval/control_store.py](scripts/eval/control_store.py)
- [scripts/eval/direct_bakeoff.py](scripts/eval/direct_bakeoff.py)
- [scripts/eval/embeddinggemma_server.py](scripts/eval/embeddinggemma_server.py)
- [scripts/eval/embeddings.py](scripts/eval/embeddings.py)
- [scripts/eval/engine_confirm_runner.py](scripts/eval/engine_confirm_runner.py)
- [scripts/eval/engine_confirmation.py](scripts/eval/engine_confirmation.py)
- [scripts/eval/engine_measurement.py](scripts/eval/engine_measurement.py)
- [scripts/eval/engine_stack.py](scripts/eval/engine_stack.py)
- [scripts/eval/gates.py](scripts/eval/gates.py)
- [scripts/eval/modal_engine.py](scripts/eval/modal_engine.py)
- [scripts/eval/modal_search.py](scripts/eval/modal_search.py)
- [scripts/eval/news-article.schema.json](scripts/eval/news-article.schema.json)
- [scripts/eval/news-report.schema.json](scripts/eval/news-report.schema.json)
- [scripts/eval/news_cache.py](scripts/eval/news_cache.py)
- [scripts/eval/news_providers.py](scripts/eval/news_providers.py)
- [scripts/eval/news_set.py](scripts/eval/news_set.py)
- [scripts/eval/oss_bakeoff.py](scripts/eval/oss_bakeoff.py)
- [scripts/eval/oss_image_check.py](scripts/eval/oss_image_check.py)
- [scripts/eval/oss_modal.py](scripts/eval/oss_modal.py)
- [scripts/eval/private_working.py](scripts/eval/private_working.py)
- [scripts/eval/public_sets.py](scripts/eval/public_sets.py)
- [scripts/eval/report.py](scripts/eval/report.py)
- [scripts/eval/run.py](scripts/eval/run.py)
- [scripts/eval/scoring.py](scripts/eval/scoring.py)
- [scripts/eval/search_campaign.py](scripts/eval/search_campaign.py)
- [scripts/eval/search_trial.py](scripts/eval/search_trial.py)
- [scripts/eval/test_campaign.py](scripts/eval/test_campaign.py)
- [scripts/eval/test_campaign_confirmation.py](scripts/eval/test_campaign_confirmation.py)
- [scripts/eval/test_campaign_promotion.py](scripts/eval/test_campaign_promotion.py)
- [scripts/eval/test_campaign_reporting.py](scripts/eval/test_campaign_reporting.py)
- [scripts/eval/test_control_store.py](scripts/eval/test_control_store.py)
- [scripts/eval/test_direct_bakeoff.py](scripts/eval/test_direct_bakeoff.py)
- [scripts/eval/test_embeddings.py](scripts/eval/test_embeddings.py)
- [scripts/eval/test_engine_confirmation.py](scripts/eval/test_engine_confirmation.py)
- [scripts/eval/test_gates.py](scripts/eval/test_gates.py)
- [scripts/eval/test_modal_engine.py](scripts/eval/test_modal_engine.py)
- [scripts/eval/test_modal_search.py](scripts/eval/test_modal_search.py)
- [scripts/eval/test_news_providers.py](scripts/eval/test_news_providers.py)
- [scripts/eval/test_news_set.py](scripts/eval/test_news_set.py)
- [scripts/eval/test_oss_bakeoff.py](scripts/eval/test_oss_bakeoff.py)
- [scripts/eval/test_oss_modal.py](scripts/eval/test_oss_modal.py)
- [scripts/eval/test_private_working.py](scripts/eval/test_private_working.py)
- [scripts/eval/test_public_sets.py](scripts/eval/test_public_sets.py)
- [scripts/eval/test_report.py](scripts/eval/test_report.py)
- [scripts/eval/test_run.py](scripts/eval/test_run.py)
- [scripts/eval/test_scoring.py](scripts/eval/test_scoring.py)
- [scripts/eval/test_search_campaign.py](scripts/eval/test_search_campaign.py)
- [scripts/eval/test_search_trial.py](scripts/eval/test_search_trial.py)
- [scripts/eval/test_trec.py](scripts/eval/test_trec.py)
- [scripts/test_mlflow_entrypoint.py](scripts/test_mlflow_entrypoint.py)

</details>



## Purpose and Scope
This page documents the search quality evaluation framework located in `scripts/eval/` [scripts/eval/modal_search.py:1-26](). The evaluation engine provides end-to-end measurement, configuration sweeps, control and campaign stores, promotion gates, news sets and providers, open-source (OSS) versus direct bakeoffs, Modal remote runners, and MLflow result tracking [docs/agents/evaluation.md:1-15](). It enables systematic scoring of lexical, semantic, and hybrid search pipelines over standard public and encrypted private working sets [docs-site/run-quivr/run-search-campaign.mdx:11-16]().

---

## 1. Search Trials and Campaigns
The evaluation framework distinguishes between single local evaluation runs (`run.py` [scripts/eval/run.py:1](), `search_trial.py` [scripts/eval/search_trial.py:1]()) and long-running, multi-day parameter search campaigns (`search_campaign.py` [scripts/eval/search_campaign.py:1](), `modal_search.py` [scripts/eval/modal_search.py:1]()). 

A search trial executes a specific configuration across defined query sets, calculating metrics such as `nDCG@10`, `Recall@10`, `MRR@10`, serving costs, and latency percentiles [docs/agents/evaluation.md:1-5](). A campaign uses an Optuna-driven hyperparameter search space (`space`) combined with strict resource caps, daily cost limits, and automated promotion gates to discover optimal configurations [docs-site/run-quivr/run-search-campaign.mdx:11-50]().

```mermaid
graph TD
    A["search_campaign.py"] -->|Suggests Config| B["modal_search.py"]
    B -->|Invokes Remote Container| C["Modal Runners"]
    C -->|Executes Trial| D["search_trial.py"]
    D -->|Evaluates Corpora| E["Search Index & BM25"]
    D -->|Measures Latency/Cost| F["embeddings.Budget"]
    F -->|Persists Receipts| G["Control & Campaign Stores"]
    G -->|Tracks Metrics| H["MLflow Result Tracking"]

    subgraph "Natural Language Space"
        N1["Query Text & Intent"]
    end
    N1 -->|Tokens / Prompts| D

    subgraph "Code Entity Space"
        C1["scripts/eval/modal_search.py"]
        C2["scripts/eval/search_trial.py"]
        C3["scripts/eval/control_store.py"]
    end
    B -.-> C1
    D -.-> C2
    G -.-> C3
```
*Sources: `scripts/eval/modal_search.py:1-26`, `scripts/eval/search_campaign.py:1-25`, `scripts/eval/search_trial.py:1-35`*

---

## 2. Control and Campaign Stores
Persistence for evaluation metadata, leases, and campaign state is managed through PostgreSQL-backed stores. 

- **Control Store (`control_store.py`)**: Manages distributed leases, admission ledgers, and transaction boundaries for paid API and Modal compute resources [docs/eval-modal.md:28-34](). It enforces strict owner validation where expired claims cannot admit or publish work [docs/eval-modal.md:104-108]().
- **Campaign Store (`campaign_store.py`)**: Tracks multi-day campaign progress, trial states, hyperparameter suggestions, and aggregate set performance without exposing raw record texts or sensitive credentials [scripts/eval/search_campaign.py:91-120]().

| Store Module | Primary Responsibility | Backing Technology |
| --- | --- | --- |
| `control_store.py` | Lease allocation, cost ledgers, rate caps | PostgreSQL (`eval_control` schema) [docs/eval-modal.md:17-23]() |
| `campaign_store.py` | Campaign state persistence, trial queue | PostgreSQL / File State |
| `results.py` | Result fingerprinting, encoding, serialization | JSON / Filesystem / MLflow |

*Sources: `scripts/eval/control_store.py:1-1`, `scripts/eval/campaign_store.py:1-1`, `scripts/eval/results.py:1-1`*

---

## 3. Promotion and Gates
Candidates evaluated in campaigns or direct bakeoffs must pass strict quality and regression gates before achieving promotion status (such as becoming an `exploration_finalist`) [docs/eval-modal.md:4-6]().

- **Quality Gate**: Requires a statistically significant improvement (at least $+0.01$ `nDCG@10` with Holm-corrected paired significance) over the frozen dataset family [docs/eval-modal.md:110-113]().
- **Regression and Diagnostic Sets**: Certain datasets (`mldr-fr`, `webfaq-fr`, `trec-covid`, `mkqa-fr`) are designated as diagnostic due to saturation, small query samples, or short-answer proxies [scripts/eval/modal_search.py:30-33](). Diagnostic failures are reported but do not supply the qualifying gain [docs/eval-modal.md:113-116]().
- **Cost and Latency Gates**: Ensure that candidate models do not exceed per-search cost limits or latency degradation thresholds relative to the baseline [docs-site/run-quivr/run-search-campaign.mdx:45-50]().

```mermaid
graph TD
    A["Raw Campaign Trial Results"] --> B{Quality Gate: nDCG@10 Gain >= 0.01?}
    B -->|No| C[Rejected / Capped]
    B -->|Yes| D{Holm-Corrected Significance Check}
    D -->|Failed| C
    D -->|Passed| E{Cost & Latency Thresholds Met?}
    E -->|No| C
    E -->|Yes| F["Status: exploration_finalist"]
```
*Sources: `scripts/eval/gates.py:1-1`, `scripts/eval/modal_search.py:30-33`, `docs/eval-modal.md:110-116`*

---

## 4. News Sets and Providers
Private and public news evaluation sets (`news_set.py`) test retrieval against specialized journalistic and temporal corpora [scripts/eval/news_set.py:1-5](). 

- **News Providers (`news_providers.py`)**: Capped live adapters for LLM judges and chat completion endpoints. They handle strict response validation, token usage accounting, and spend caps [scripts/eval/news_providers.py:1-135]().
- **Safety and Sanitization**: Provider payloads are scrubbed of credentials, endpoint URLs, and raw exception tracebacks to prevent information leakage [scripts/eval/news_providers.py:160-169](). Refusals and content filters are categorized cleanly into bounded diagnostic reason codes [scripts/eval/news_set.py:40-50]().

```mermaid
graph TD
    A["news_set.py (Question Generation)"] -->|Candidates & Articles| B["news_providers.py (Chat Judge)"]
    B -->|API Request via urllib| C["External LLM Provider"]
    C -->|Response / Usage Data| B
    B -->|Bounded Diagnostics & Grades| D["news-report.schema.json validation"]
    
    subgraph "Natural Language Space"
        N2["News Articles & French Questions"]
    end
    N2 --> A

    subgraph "Code Entity Space"
        E1["scripts/eval/news_set.py"]
        E2["scripts/eval/news_providers.py"]
    end
    A -.-> E1
    B -.-> E2
```
*Sources: `scripts/eval/news_set.py:1-50`, `scripts/eval/news_providers.py:1-145`, `scripts/eval/news-report.schema.json:1-15`*

---

## 5. OSS Versus Direct Bakeoffs
The framework supports comparative evaluation between direct embedding/retrieval implementations (`direct_bakeoff.py`) and open-source server runtimes (`oss_bakeoff.py`, `oss_modal.py`) [scripts/eval/direct_bakeoff.py:1-1]().

- **Direct Bakeoff (`direct_bakeoff.py`)**: Implements in-memory normalization, cosine similarity matrix multiplication using NumPy, and batched evaluation without requiring a running engine container [scripts/eval/direct_bakeoff.py:1-1]().
- **OSS Bakeoff (`oss_bakeoff.py`)**: Manages containerized or hosted open-source model runners (such as Text Embeddings Inference - TEI, EmbeddingGemma) to ensure parity checks between managed APIs and direct execution [scripts/eval/oss_bakeoff.py:1-1]().

```mermaid
graph LR
    A["Evaluation Query Set"] --> B["direct_bakeoff.py"]
    A --> C["oss_bakeoff.py"]
    B --> D["In-Memory NumPy Matrix Math"]
    C --> E["Containerized TEI / EmbeddingGemma"]
    D --> F["Comparative Quality & Latency Report"]
    E --> F
```
*Sources: `scripts/eval/direct_bakeoff.py:1-1`, `scripts/eval/oss_bakeoff.py:1-1`, `scripts/eval/oss_modal.py:1-1`*

---

## 6. Modal Runners and MLflow Result Tracking
Scalable execution is offloaded to Modal via remote runners (`modal_search.py`, `modal_engine.py`) [scripts/eval/modal_search.py:1-25]().

- **Remote Invocations (`modal_search.py`)**: Serializes trials by value, spawns remote Modal function calls, and handles transient network recovery via `network_recovery.py` [scripts/eval/modal_search.py:40-46](). It tracks acknowledged call IDs to reattach without respawning or duplicating paid compute reservations [scripts/eval/test_modal_search.py:71-125]().
- **MLflow Tracking**: Aggregated metrics, ledger totals, and execution receipts are synchronized with MLflow tracking URIs specified in the `quivr-eval-results` secret [docs/eval-modal.md:42-50]().

```mermaid
graph TD
    A["modal_search.py (Local Dispatcher)"] -->|Spawns Remote Function| B["Modal Container Runner"]
    B -->|Executes search_trial.py| C["Weaviate / Embeddings API"]
    B -->|Tracks Spend & Usage| D["embeddings.Budget"]
    A -->|Reads/Writes State| E["Control Store PostgreSQL"]
    A -->|Syncs Metrics & Artifacts| F["MLflow Tracking URI"]

    subgraph "Code Entity Space"
        M1["scripts/eval/modal_search.py"]
        M2["scripts/eval/modal_engine.py"]
        M3["scripts/eval/control_store.py"]
    end
    A -.-> M1
    B -.-> M2
    E -.-> M3
```
*Sources: `scripts/eval/modal_search.py:1-25`, `scripts/eval/modal_engine.py:1-1`, `docs/eval-modal.md:40-50`*

---

## Sources
- `scripts/eval/modal_search.py`
- `scripts/eval/news_providers.py`
- `scripts/eval/news_set.py`
- `scripts/eval/test_modal_search.py`
- `scripts/eval/search_trial.py`
- `docs/agents/evaluation.md`
- `scripts/eval/test_search_trial.py`
- `docs-site/run-quivr/run-search-campaign.mdx`
- `scripts/eval/search_campaign.py`
- `docs/eval-modal.md`
- `scripts/eval/news-report.schema.json`

---

# Page: Documentation and Agent Workflows

# Documentation and Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs-site/api-reference/overview.mdx](docs-site/api-reference/overview.mdx)
- [docs-site/guides/described-alerts.mdx](docs-site/guides/described-alerts.mdx)
- [docs-site/index.mdx](docs-site/index.mdx)
- [docs-site/reference/compatibility.mdx](docs-site/reference/compatibility.mdx)
- [docs-site/reference/known-limits.mdx](docs-site/reference/known-limits.mdx)
- [docs-site/run-quivr/dedicated-vector-host.mdx](docs-site/run-quivr/dedicated-vector-host.mdx)
- [docs-site/run-quivr/record-search-measurements.mdx](docs-site/run-quivr/record-search-measurements.mdx)
- [docs-site/run-quivr/rerank-with-jev.mdx](docs-site/run-quivr/rerank-with-jev.mdx)
- [docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md](docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md)
- [docs/agents/documentation.md](docs/agents/documentation.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/fleet-workflow.md](docs/agents/fleet-workflow.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [scripts/docs.py](scripts/docs.py)
- [scripts/test_docs.py](scripts/test_docs.py)

</details>



## Purpose and Scope

This parent page provides an overview of the documentation infrastructure, publishing systems, and AI-agent development workflows used across the Quivr repository. Quivr maintains strict automated controls over both its human-facing documentation (`docs-site/`) and internal contributor notes (`docs/`), enforcing compliance via automated verification scripts [scripts/docs.py:1-46](). Concurrently, the repository implements a structured multi-agent fleet protocol governed by repository instructions [AGENTS.md:1-43]() and task definitions [docs/agents/issue-tracker.md:1-101]() to coordinate autonomous workers and human operators.

For deep technical details on documentation site structures, inventories, and agent coordination protocols, refer to the child pages:
- [Docs Sites and Inventory](#10.1)
- [Agent Skills and Fleet Workflow](#10.2)

```mermaid
graph TD
    Title["Documentation Infrastructure Mapping"]
    NL_Inventory["Documentation Inventory"] --> CE_InventoryToml["docs/inventory.toml:1-44"]
    NL_Enforcement["Documentation Verification Script"] --> CE_DocsPy["scripts/docs.py:1-46"]
    NL_PublicSite["Mintlify Site Source"] --> CE_DocsSite["docs-site/index.mdx:1-84"]

    CE_InventoryToml --> CE_DocsPy
    CE_DocsPy --> CE_DocsSite
```
*Sources: [docs/inventory.toml:1-44](), [scripts/docs.py:1-46](), [docs-site/index.mdx:1-84]()*

---

## 10.1. Docs Sites and Inventory

The repository separates internal architectural documentation from the public user-facing documentation site (`docs-site/`). Public documentation is structured around Mintlify configurations, providing guides, API references, and plugin catalogs. Internal notes, architectural decision records (ADRs), and domain inventories are strictly enforced by automated Python linting tools [scripts/docs.py:1-46]() which validate page budgets, relative link integrity, and inventory mappings in `docs/inventory.toml`.

For full details on Mintlify layouts, configuration files, and documentation validation enforcement, see [Docs Sites and Inventory](#10.1).

```mermaid
graph TD
    Title["Agent Fleet Workflow Mapping"]
    NL_Instructions["Repository Agent Rules"] --> CE_AgentsMd["AGENTS.md:1-44"]
    NL_Workflow["Fleet Workflow Protocol"] --> CE_FleetWorkflow["docs/agents/fleet-workflow.md:1-61"]
    NL_Tracker["Issue Tracker Guide"] --> CE_IssueTracker["docs/agents/issue-tracker.md:1-102"]

    CE_AgentsMd --> CE_FleetWorkflow
    CE_FleetWorkflow --> CE_IssueTracker
```
*Sources: [AGENTS.md:1-43](), [docs/agents/fleet-workflow.md:1-60](), [docs/agents/issue-tracker.md:1-101]()*

---

## 10.2. Agent Skills and Fleet Workflow

Autonomous coding agents and human developers operate under a strict fleet workflow protocol defined in repository instructions [AGENTS.md:1-43]() and fleet coordination specifications [docs/agents/fleet-workflow.md:1-60](). Linear serves as the central database for agent claims, tracking phases, and runtime assignments, while task decomposition and specifications follow standardized templates outlined in issue tracker documentation [docs/agents/issue-tracker.md:1-101](). Workers plan, implement, and ship pull requests without merging, leaving branch integration exclusively to designated coordinators.

For comprehensive details on agent skills, runtimes, triage labels, and fleet synchronization protocols, see [Agent Skills and Fleet Workflow](#10.2).

*Sources: [AGENTS.md:1-43](), [docs/agents/fleet-workflow.md:1-60](), [docs/agents/issue-tracker.md:1-101]() *

---

# Page: Docs Sites and Inventory

# Docs Sites and Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/audit-tests-dev/CAMPAIGN.md](.agents/skills/audit-tests-dev/CAMPAIGN.md)
- [.agents/skills/audit-tests-dev/LICENSE](.agents/skills/audit-tests-dev/LICENSE)
- [.agents/skills/audit-tests-dev/SKILL.md](.agents/skills/audit-tests-dev/SKILL.md)
- [.agents/skills/audit-tests-dev/SOURCE.md](.agents/skills/audit-tests-dev/SOURCE.md)
- [.agents/skills/coordinate-fleet/MERGE.md](.agents/skills/coordinate-fleet/MERGE.md)
- [.agents/skills/coordinate-fleet/OPERATIONS.md](.agents/skills/coordinate-fleet/OPERATIONS.md)
- [.agents/skills/coordinate-fleet/SKILL.md](.agents/skills/coordinate-fleet/SKILL.md)
- [.agents/skills/coordinate-fleet/WORKER-BRIEF.md](.agents/skills/coordinate-fleet/WORKER-BRIEF.md)
- [.agents/skills/documentation-writer/LICENSE](.agents/skills/documentation-writer/LICENSE)
- [.agents/skills/documentation-writer/SKILL.md](.agents/skills/documentation-writer/SKILL.md)
- [.agents/skills/humanizer/LICENSE](.agents/skills/humanizer/LICENSE)
- [.agents/skills/writing-docs/PAGE-TYPES.md](.agents/skills/writing-docs/PAGE-TYPES.md)
- [.agents/skills/writing-docs/STYLE.md](.agents/skills/writing-docs/STYLE.md)
- [README.md](README.md)
- [docs-site/api-reference/overview.mdx](docs-site/api-reference/overview.mdx)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/docs.json](docs-site/docs.json)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/described-alerts.mdx](docs-site/guides/described-alerts.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/index.mdx](docs-site/index.mdx)
- [docs-site/reference/compatibility.mdx](docs-site/reference/compatibility.mdx)
- [docs-site/reference/known-limits.mdx](docs-site/reference/known-limits.mdx)
- [docs-site/run-quivr/dedicated-vector-host.mdx](docs-site/run-quivr/dedicated-vector-host.mdx)
- [docs-site/run-quivr/deploy.mdx](docs-site/run-quivr/deploy.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [docs-site/run-quivr/record-search-measurements.mdx](docs-site/run-quivr/record-search-measurements.mdx)
- [docs-site/run-quivr/rerank-with-jev.mdx](docs-site/run-quivr/rerank-with-jev.mdx)
- [docs/inventory.toml](docs/inventory.toml)
- [docs/start/contributor.md](docs/start/contributor.md)
- [docs/start/functional.md](docs/start/functional.md)

</details>



This page documents the architecture, configuration, and enforcement mechanisms of Quivr's documentation infrastructure. Quivr utilizes a Mintlify-powered public documentation portal housed in `docs-site/` [README.md:86](), comprehensive contributor notes and Architectural Decision Records (ADRs) under `docs/` [README.md:102](), and a strict automated documentation inventory (`docs/inventory.toml` [docs/inventory.toml:1-6]) enforced by validation scripts (`scripts/docs.py`).

---

## Mintlify Documentation Site Structure (`docs-site/`)

The public documentation portal is hosted at `https://docs.quivr.thevibecompany.co` [README.md:16-19] and authored using Mintlify Markdown (`.mdx`) files located in the `docs-site/` directory. The structure separates functional user guides from technical operator documentation and reference material.

The major logical sub-directories under `docs-site/` include:
- **`guides/`**: Task-oriented walkthroughs for adding content [docs-site/docs.json:52](), running searches [docs-site/docs.json:53](), configuring alerts [docs-site/docs.json:55-60](), following change feeds [docs-site/docs.json:62](), and collecting from connectors [docs-site/docs.json:64-70]().
- **`run-quivr/`**: Operator guides covering single-machine evaluation bundles [docs-site/run-quivr/single-machine.mdx:1-11](), deployment setup [docs-site/run-quivr/deploy.mdx:1-10](), TLS [docs-site/docs.json:85](), scaling [docs-site/run-quivr/scale-quivr.mdx:1-10](), and dedicated vector hosting [docs-site/run-quivr/dedicated-vector-host.mdx:1-11]().
- **`plugins/`**: Documentation for understanding plugin roles, manifests, and writing custom extensions [docs-site/docs.json:144-159]().
- **`reference/`**: API compatibility [docs-site/docs.json:169](), known limits [docs-site/docs.json:170](), CLI commands, configuration options [docs-site/docs.json:200](), and plugin protocol specs [docs-site/docs.json:194]().

```mermaid
graph TD
    Title["Mintlify Documentation Site Layout"]
    NL_SiteRoot["Mintlify Source Root"] --> CE_DocsSiteDir["docs-site/"]
    CE_DocsSiteDir --> CE_Guides["docs-site/guides/"]
    CE_DocsSiteDir --> CE_RunQuivr["docs-site/run-quivr/"]
    CE_DocsSiteDir --> CE_Plugins["docs-site/plugins/"]
    CE_DocsSiteDir --> CE_Reference["docs-site/reference/"]
    CE_DocsSiteDir --> CE_DocsJson["docs-site/docs.json"]

    CE_Guides --> CE_AddContent["docs-site/guides/add-content.mdx"]
    CE_RunQuivr --> CE_SingleMachine["docs-site/run-quivr/single-machine.mdx"]
    CE_RunQuivr --> CE_DeployMdx["docs-site/run-quivr/deploy.mdx"]
```
*Sources: [README.md:86](), [docs-site/docs.json:34-205](), [docs-site/run-quivr/deploy.mdx:1-10]() *

---

## Site Configuration and Navigation (`docs-site/docs.json`)

The site layout, theme branding, contextual search integrations, analytics, and navigation tree are centrally defined in `docs-site/docs.json` [docs-site/docs.json:1-206]. 

Key attributes in `docs.json` include:
- **Theme & Branding**: Configures the Mintlify theme (`mint`), primary colors (`#5b3fd6`), and dark/light variants [docs-site/docs.json:1-10].
- **Integrations**: Embeds third-party telemetry services such as PostHog (`apiHost`, `apiKey`) for visitor analytics [docs-site/docs.json:27-33].
- **Contextual Actions**: Exposes AI assistant connectors and IDE integrations (`copy`, `view`, `chatgpt`, `claude`, `mcp`, `cursor`, `vscode`) [docs-site/docs.json:16-26].
- **Navigation Tabs**: Splits documentation into top-level tabs: `Documentation` (Get started, Use Quivr, Run Quivr, Extend Quivr) and `Reference` (Quivr 2, HTTP API, OpenAPI specs, Command line, Plugins, Deployment) [docs-site/docs.json:34-206].

```mermaid
graph TD
    Title["Mintlify Configuration Mapping"]
    NL_SiteConfig["Site Configuration Schema"] --> CE_DocsJsonSchema["docs-site/docs.json"]
    CE_DocsJsonSchema --> CE_ThemeBlock["theme and colors"]
    CE_DocsJsonSchema --> CE_Integrations["integrations.posthog"]
    CE_DocsJsonSchema --> CE_NavTree["navigation.tabs"]
    CE_NavTree --> CE_TabDocs["Documentation Tab Group"]
    CE_NavTree --> CE_TabRef["Reference Tab Group"]
```
*Sources: [docs-site/docs.json:1-206]*

---

## Documentation Inventory and Enforcement (`docs/inventory.toml`)

To prevent documentation drift, broken relative links, and orphaned Markdown files, Quivr enforces a strict inventory mechanism via `docs/inventory.toml` and verification tooling executed through `scripts/docs.py` (invoked via `make docs` or `make verify`) [README.md:109-110](), [docs/inventory.toml:1-6].

The inventory lists every active living Markdown document within the repository, categorized by audience (`functional`, `plugin-author`, `contributor`) and kind (`guide`, `concept`, `index`, `generated-reference`, `start-page`) [docs/inventory.toml:21-32].

The validation script `scripts/docs.py` checks that:
1. Every Markdown file in the repository is explicitly declared in `docs/inventory.toml`, matched by the `dated` glob pattern (`docs/adr/*.md`, `docs/dated/*/*`), or listed in `excluded` [docs/inventory.toml:40-61].
2. Declared pages physically exist on disk and contain no broken relative links [docs/inventory.toml:1-8].
3. Repository paths and code references cited within documentation files are valid [docs/inventory.toml:1-8].
4. Line budgets set for living guides (`AGENTS.md`, `CONTEXT.md`, and guides) are not exceeded [docs/inventory.toml:35-38].

```mermaid
graph TD
    Title["Inventory Validation Pipeline"]
    NL_MakeTarget["Build Verification Target"] --> CE_MakeDocs["make docs / make verify"]
    CE_MakeDocs --> CE_ScriptsDocs["scripts/docs.py"]
    CE_ScriptsDocs --> CE_InventoryToml["docs/inventory.toml"]
    CE_ScriptsDocs --> CE_DatedGlobs["dated glob check"]
    CE_ScriptsDocs --> CE_ExcludedGlobs["excluded glob check"]
    CE_ScriptsDocs --> CE_LinkValidator["Relative Link and Path Validator"]
```
*Sources: [README.md:109-110](), [docs/inventory.toml:1-61]*

---

## Internal Notes, ADRs, and Contributor Guidelines (`docs/`)

Engineering decisions, architectural patterns, and deep contributor workflows reside in the `docs/` directory [README.md:102](). 

Key areas under `docs/`:
- **`docs/adr/`**: Immutable Architectural Decision Records detailing design choices for Quivr's core engine components.
- **`docs/dated/`**: Frozen point-in-time design documents, benchmark evidence, and historical research [docs/inventory.toml:40-45].
- **`docs/start/`**: Auto-generated audience start pages (`functional.md` [docs/start/functional.md:1-38](), `contributor.md` [docs/start/contributor.md:1-51]()) derived directly from `docs/inventory.toml` definitions.
- **`docs/agents/`**: Operational specifications for coding agents and fleet workflows (e.g., `documentation.md` [docs/inventory.toml:82](), `domain.md` [docs/inventory.toml:83](), `evaluation.md` [docs/inventory.toml:84](), `fleet-workflow.md` [docs/inventory.toml:86](), `migrations.md` [docs/inventory.toml:88]()).

```mermaid
graph TD
    Title["Internal Documentation Layout"]
    NL_ContributorDocs["Contributor Documentation Root"] --> CE_DocsDir["docs/"]
    CE_DocsDir --> CE_AdrDir["docs/adr/"]
    CE_DocsDir --> CE_DatedDir["docs/dated/"]
    CE_DocsDir --> CE_StartPages["docs/start/"]
    CE_DocsDir --> CE_AgentSpecs["docs/agents/"]

    CE_StartPages --> CE_FuncMd["docs/start/functional.md"]
    CE_StartPages --> CE_ContribMd["docs/start/contributor.md"]
```
*Sources: [README.md:102](), [docs/inventory.toml:40-49](), [docs/start/functional.md:1-38](), [docs/start/contributor.md:1-51]() *

---

# Page: Agent Skills and Fleet Workflow

# Agent Skills and Fleet Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/armada-coordinator/SKILL.md](.agents/skills/armada-coordinator/SKILL.md)
- [.agents/skills/armada-runtime-claude-code/SKILL.md](.agents/skills/armada-runtime-claude-code/SKILL.md)
- [.agents/skills/armada-runtime-conductor/SKILL.md](.agents/skills/armada-runtime-conductor/SKILL.md)
- [.agents/skills/armada-runtime-herdr/SKILL.md](.agents/skills/armada-runtime-herdr/SKILL.md)
- [.agents/skills/armada-worker/SKILL.md](.agents/skills/armada-worker/SKILL.md)
- [.agents/skills/writing-docs/SKILL.md](.agents/skills/writing-docs/SKILL.md)
- [.claude/settings.json](.claude/settings.json)
- [.conductor/settings.toml](.conductor/settings.toml)
- [AGENTS.md](AGENTS.md)
- [armada.toml](armada.toml)
- [docs-site/run-quivr/choose-an-embedding-model.mdx](docs-site/run-quivr/choose-an-embedding-model.mdx)
- [docs-site/run-quivr/reprocess-quarantined-versions.mdx](docs-site/run-quivr/reprocess-quarantined-versions.mdx)
- [docs-site/run-quivr/run-a-large-import.mdx](docs-site/run-quivr/run-a-large-import.mdx)
- [docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md](docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md)
- [docs/agents/documentation.md](docs/agents/documentation.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/fleet-workflow.md](docs/agents/fleet-workflow.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/agents/oss-embeddings.md](docs/agents/oss-embeddings.md)
- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [scripts/docs.py](scripts/docs.py)
- [scripts/test_docs.py](scripts/test_docs.py)
- [skills-lock.json](skills-lock.json)

</details>



## Purpose and Scope

This page documents the agent skill system, dependency locking, fleet runtime configuration, and development conventions governing autonomous and human coding workflows in the Quivr repository. It covers `.agents/skills`, `.claude` settings, `skills-lock.json` package pinning, `armada.toml` coordinator/worker multi-agent infrastructure, `AGENTS.md` engineering mandates, and Linear issue tracker integration under program root `THE-531`.

---

## 1. Repository Conventions and AGENTS.md Architecture

The codebase enforces strict operational boundaries via `AGENTS.md` and related documentation rules [AGENTS.md:1-43](). The core principles include:

- **Engine vs Product Separation**: Quivr operates strictly as a continuous content ingestion and search engine. Core primitives (records, versions, change feeds, vectors, projections) remain neutral; business rules, quotas, billing, pricing, and entitlements must be implemented in upstream layers [AGENTS.md:5-5]().
- **Open-Source Neutrals**: Customer-specific names, accounts, volumes, configurations, or private logs are strictly prohibited. The test suite and codebase run through `make denylist` and `scripts/denylist.py` to ensure salted hashes block unauthorized identifiers [AGENTS.md:4-4]().
- **Documentation and ADR Immutability**: Accepted ADRs in `docs/adr/` and historical notes in `docs/dated/` are immutable and can only be superseded by newer dated documents [AGENTS.md:8-8](). Line budgets and inventories (`docs/inventory.toml`) are strictly validated via `make docs` and CI checks [AGENTS.md:7-7]().

```mermaid
graph TD
    sub5["Linear Workspace (THE-531)"]
    sub4["armada.toml"]
    sub3["AGENTS.md Conventions"]
    sub2["skills-lock.json"]
    sub1[".agents/skills/"]
    
    sub1 -->|Pinned Hashes| sub2
    sub2 -->|Runtime Profiles| sub4
    sub4 -->|Fleet Protocol| sub5
    sub3 -->|Engineering Mandates| sub5

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `AGENTS.md:1-44](), [armada.toml:1-98](), [skills-lock.json:1-170]()`

---

## 2. Skill Dependencies and Locking (`skills-lock.json`)

All third-party and first-party agent skills are tracked and version-locked via `skills-lock.json` [skills-lock.json:1-170](). The lockfile utilizes a schema version `1` object mapping skill identifiers to their upstream sources, reference tags or commit hashes, paths, and cryptographic `computedHash` strings [skills-lock.json:1-170]().

Key skill bindings include:
- **Armada Infrastructure Skills**: `armada-coordinator`, `armada-worker`, `armada-runtime-claude-code`, `armada-runtime-conductor`, and `armada-runtime-herdr`, pulled from `The-Vibe-Company/armada` at ref `v0.2.57` [skills-lock.json:4-38]().
- **Engineering and Review Skills**: `code-review`, `codebase-design`, `diagnosing-bugs`, `domain-modeling`, and `implement` sourced from upstream repositories like `mattpocock/skills` [skills-lock.json:67-142]().
- **Documentation and UI Skills**: `documentation-writer`, `mintlify`, `better-ui`, and `emil-design-eng` [skills-lock.json:85-104]().

```mermaid
graph TD
    SKILLS["skills-lock.json"] --> AC["armada-coordinator"]
    SKILLS --> AW["armada-worker"]
    SKILLS --> RC["armada-runtime-conductor"]
    SKILLS --> RH["armada-runtime-herdr"]
    SKILLS --> DW["documentation-writer"]
    
    AC -->|v0.2.57| ARMADA["The-Vibe-Company/armada"]
    AW -->|v0.2.57| ARMADA
    RC -->|v0.2.57| ARMADA
    RH -->|v0.2.57| ARMADA
    DW -->|caab1f6| GITHUB["github/awesome-copilot"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `skills-lock.json:1-170]()`

---

## 3. Armada Fleet Configuration (`armada.toml`)

Multi-agent coordination is driven by `armada.toml`, defining the project workspace, tracker hierarchy, agent execution profiles, known flaky failures, and Railway deployment synchronization targets [armada.toml:1-98]().

### Project and Tracker Settings
The root project is registered as `Quivr V2` with slug `quivr-v2` under the Linear program root `THE-531` [armada.toml:4-12](). Required tracking labels include `Agent phase` and `Agent runtime`, supporting runtimes `Claude Code`, `Codex`, and `Conductor` [armada.toml:13-17]().

### Conductor and Herdr Execution Profiles
Agents execute under isolated profiles specifying harnesses, models, effort levels, and permission boundaries [armada.toml:29-62]().
- **Opus Profile**: Maps to agent `claude`, model `opus-5-5-1m` with high effort, utilized for frontend and complex interface tasks via label routing [armada.toml:32-45]().
- **Codex Profile**: Maps to agent `codex`, model `gpt-6.1-sol` with high effort for general backend and engine execution [armada.toml:37-41]().
- **Herdr Local Runtime**: Fallback execution environment using local CLI harnesses with full permissions and disabled startup updates [armada.toml:47-62]().

### Deployment Target Integration
`armada.toml` declares automated pipeline validation rules and Railway deployment targets (`railway-api`, `railway-worker`, `railway-web`) [armada.toml:73-98](). Each target monitors specific watch paths (e.g., `cmd/**`, `internal/**`, `quivr-search/**`), enforces timeouts, and queries the live deployment status via `railway deployment list` JSON output [armada.toml:73-98]().

```mermaid
graph TD
    ARMADA_CFG["armada.toml"] --> TRK["[tracker] THE-531"]
    ARMADA_CFG --> COND["[conductor] Profiles"]
    ARMADA_CFG --> HERD["[herdr] Local Fallback"]
    ARMADA_CFG --> DEPL["[deploy.target] Railway"]
    
    COND --> OPUS["opus: claude / opus-5-5-1m"]
    COND --> CODEX["codex: codex / gpt-6.1-sol"]
    
    DEPL --> API["railway-api"]
    DEPL --> WRK["railway-worker"]
    DEPL --> WEB["railway-web"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `armada.toml:1-99]()`

---

## 4. Fleet Workflow, Roles, and Linear Integration

The agent fleet operates on strict protocol rules defined in `docs/agents/fleet-workflow.md` and `AGENTS.md` [docs/agents/fleet-workflow.md:1-60](). Linear serves as the central database for agent claims, phases, and hand-offs [docs/agents/fleet-workflow.md:3-3]().

### Worker vs. Coordinator Roles
- **Worker**: Plans, implements, and ships one assigned ticket as a green pull request. Workers never merge pull requests, never enable auto-merge, and never approve their own plans [docs/agents/fleet-workflow.md:7-7]().
- **Coordinator**: Dispatches frontier tickets, approves plans, merges green pull requests, and manages branch synchronization on `main` [docs/agents/fleet-workflow.md:8-8]().

### Worker Lifecycle
1. **Pick & Claim**: Claim an unassigned frontier ticket labeled `ready-for-agent` under `THE-531`. Update Linear labels to **Agent phase = `planning`** and **Agent runtime = <tool>** [docs/agents/fleet-workflow.md:12-13]().
2. **Branch**: Create a branch named after the ticket (`feature/the-<number>-…`) from `origin/main` [docs/agents/fleet-workflow.md:13-13]().
3. **Plan**: Produce an implementation plan, post it to Linear with status `awaiting-approval`, and await coordinator sign-off [docs/agents/fleet-workflow.md:15-15]().
4. **Implement**: Execute the plan test-first, maintaining strict adherence to the engine architecture [docs/agents/fleet-workflow.md:16-16]().
5. **Ship**: Run validation suites (`make verify`), open a pull request following Commitizen conventions, and update documentation if user-visible behavior changes [docs/agents/fleet-workflow.md:17-17]().
6. **Hand-back**: Rebase on `origin/main`, set the phase label to `ready-to-merge`, and post a summary comment containing PR details and CI status [docs/agents/fleet-workflow.md:18-19]().

```mermaid
sequenceDiagram
    participant W as Worker Agent
    participant L as Linear (THE-531)
    participant C as Coordinator
    participant G as GitHub PR / CI

    W->>L: Claim ticket, set phase=planning, runtime
    W->>L: Post plan, set phase=awaiting-approval
    C->>L: Review and approve plan
    W->>L: Set phase=implementing, build test-first
    W->>G: Run make verify, open pull request
    W->>L: Set phase=shipping, link PR
    G-->>W: CI checks pass (green)
    W->>L: Set phase=ready-to-merge, post status line
    C->>G: Squash-merge PR on verified head
    C->>L: Move ticket to Done, close branch
```

### Collision Rules and Migrations
To prevent parallel branch conflicts in shared codebase areas:
- **Database Migrations**: New migrations must be named using UTC timestamps (`migrations/<YYYYMMDDTHHMMZ>_<slug>.sql`) via `make migration name=<slug>` [docs/agents/fleet-workflow.md:54-54](). Numbered legacy files (`0xx_`) are closed [docs/agents/fleet-workflow.md:54-54](). If a rebase reveals out-of-order sorting, restamp the migration using `make migration-restamp file=<name>.sql` [docs/agents/fleet-workflow.md:54-54]().
- **Shared Files**: Files such as `internal/transport/httpapi/api.go`, `contracts/http/v0/openapi.yaml`, and `scripts/local.py` require localized edits and code regeneration [docs/agents/fleet-workflow.md:55-55]().

**Sources:** `AGENTS.md:1-44](), [docs/agents/fleet-workflow.md:1-60]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/plugins/v0/README.md](contracts/plugins/v0/README.md)
- [contracts/plugins/v0/fixtures/index.json](contracts/plugins/v0/fixtures/index.json)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/reference/plugin-protocol.mdx](docs-site/reference/plugin-protocol.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [internal/adapters/postgres/activation_order_test.go](internal/adapters/postgres/activation_order_test.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/operation_control_test.go](internal/adapters/postgres/operation_control_test.go)
- [internal/adapters/postgres/operations.go](internal/adapters/postgres/operations.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/rebuild.go](internal/adapters/postgres/rebuild.go)
- [internal/adapters/postgres/rebuild_test.go](internal/adapters/postgres/rebuild_test.go)
- [internal/adapters/postgres/rebuild_validation.go](internal/adapters/postgres/rebuild_validation.go)
- [internal/adapters/postgres/routing_settings.go](internal/adapters/postgres/routing_settings.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)
- [internal/plugins/features.go](internal/plugins/features.go)
- [internal/plugins/features_test.go](internal/plugins/features_test.go)
- [internal/retrieval/rebuild.go](internal/retrieval/rebuild.go)
- [internal/retrieval/rebuild_test.go](internal/retrieval/rebuild_test.go)
- [migrations/20261012T1505Z_rebuild_validation.sql](migrations/20261012T1505Z_rebuild_validation.sql)
- [sdks/go/README.md](sdks/go/README.md)
- [sdks/go/quivrplugin/api.gen.go](sdks/go/quivrplugin/api.gen.go)
- [sdks/python/README.md](sdks/python/README.md)
- [sdks/python/src/quivr_plugin/api_versions.py](sdks/python/src/quivr_plugin/api_versions.py)
- [sdks/python/src/quivr_plugin/models.py](sdks/python/src/quivr_plugin/models.py)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for core Quivr 2 engine terms, architectural abstractions, data structures, and supporting infrastructure components. Each entry includes implementation context and direct code pointers to navigate the Go codebase (`https://github.com/The-Vibe-Company/quivr`) efficiently.

---

## Term Definitions and Code Pointers

### Corpus
- **Definition**: A logical collection or namespace containing records, versions, projections, and change feeds. Corresponds to user-facing isolation units for documents and alerts.
- **Code Pointer**: `internal/corpus/` [internal/adapters/postgres/searchable.go:122-126]()

### Record
- **Definition**: A distinct logical document entity within a Corpus. Records maintain pointers to their current and desired versions, tracking identity across updates.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/content.go:167-170]()

### Version
- **Definition**: An immutable snapshot of a Record's content, metadata, and ingestion output. Versions never change once committed; updates produce new version identifiers.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/embeddings.go:16-18]()

### Blob
- **Definition**: Raw binary payload content (e.g., PDFs, source files) stored via object storage adapters (S3 or SeaweedFS) and referenced by records/versions.
- **Code Pointer**: `deploy/railway/` [internal/adapters/postgres/content.go:1-15]()

### Generation
- **Definition**: A logical schema and vector space configuration grouping used to route corpus projections and govern search execution compatibility.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/searchable.go:16-42]()

### Segmentation
- **Definition**: The structural division of text content into ordered passages or chunks performed by ingestion plugins before vector embedding.
- **Code Pointer**: `internal/processing/` [internal/retrieval/rebuild.go:73-89]()

### Projection
- **Definition**: Derived search representations (inverted indices, lexical keywords, and vector embeddings) written to databases (PostgreSQL/Weaviate) for query execution.
- **Code Pointer**: `internal/retrieval/` [internal/adapters/postgres/rebuild.go:26-33]()

### Serving Projection
- **Definition**: A projection specifically materialized and queued for active serving routing under an accepted plugin plan and model selection.
- **Code Pointer**: `internal/adapters/postgres/serving_projection.go:75-139]()

### Enrichment
- **Definition**: The asynchronous background pipeline stage responsible for generating vector embeddings and resolving metadata for record versions.
- **Code Pointer**: `internal/adapters/postgres/embeddings.go:19-46]()

### Hydration
- **Definition**: The phase of search execution where lightweight search candidate identifiers are expanded into full record metadata, snippets, and content objects.
- **Code Pointer**: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-20]()

### Quarantine
- **Definition**: A durable holding area and state for versions encountering terminal ingestion, segmentation, or embedding errors, preventing infinite retry loops.
- **Code Pointer**: `internal/quarantine/` [internal/adapters/postgres/rebuild_test.go:145-156]()

### Change Journal
- **Definition**: An ordered, immutable append-only event log recording mutations (creations, updates, withdrawals) across collections for real-time change feeds and SSE streams.
- **Code Pointer**: `internal/adapters/postgres/content.go:72-92]()

### Cursor
- **Definition**: An opaque, durable string token marking a reader's exact position in a collection's change feed, supporting resumption and resync detection.
- **Code Pointer**: `docs-site/guides/follow-changes.mdx:13-165]()

### Pipeline Plan
- **Definition**: A registered configuration topology defining active plugin registrations, roles, ingestion recipes, and processing rules.
- **Code Pointer**: `internal/plugins/` [internal/adapters/postgres/serving_projection.go:18-27]()

### Retrieval Profile
- **Definition**: Search execution configurations (e.g., default vs. deep) governing vector search budgets, reranking, and plugin dependencies.
- **Code Pointer**: `internal/retrieval/` [internal/retrieval/rebuild.go:17-23]()

### Vector Space
- **Definition**: A defined vector dimension, metric (e.g., cosine), and index configuration associated with an embedding model or plugin owner.
- **Code Pointer**: `internal/adapters/postgres/searchable.go:83-89]()

### RQ-8 quantization
- **Definition**: Residual Quantization (8-bit) configuration applied to Weaviate vector indexes to reduce memory footprint while preserving vector search recall.
- **Code Pointer**: `deploy/infrastructure.json` [internal/adapters/weaviate/]()

### Rebuild / Route Cutover
- **Definition**: The process of re-indexing corpus versions against a new target generation and atomically switching routing pointers once coverage validation passes.
- **Code Pointer**: `internal/retrieval/rebuild.go:113-126]() [internal/adapters/postgres/rebuild.go:17-33]()

### Operation
- **Definition**: An asynchronous background task (such as a corpus rebuild or backfill) tracked durably in PostgreSQL with state machines (queued, running, completed, failed).
- **Code Pointer**: `internal/operations/` [internal/adapters/postgres/rebuild.go:36-38]()

### Facets
- **Definition**: Count aggregations returned over metadata attributes and keyword categories during search execution to support faceted filtering interfaces.
- **Code Pointer**: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-15]()

### Connector
- **Definition**: A specialized plugin component responsible for external source acquisition, polling intervals, attachment handling, and push subscription ingestion.
- **Code Pointer**: `plugins/` [contracts/plugins/v0/README.md:19-22]()

### Sidecar
- **Definition**: A supporting container or supervision process deployed alongside the core engine (e.g., TEI embedding servers or storage proxies).
- **Code Pointer**: `deploy/railway/` [deploy/railway/core-entrypoint.py:1-50]()

### Plugin Manifest
- **Definition**: The `quivr-plugin.yaml` specification file declaring a plugin's identity, supported API versions, contribution capabilities, and settings schema.
- **Code Pointer**: `contracts/plugins/v0/` [contracts/plugins/v0/README.md:44-46]()

### Pin
- **Definition**: A locked configuration representation of a plugin registration, version, and enabled spaces used to anchor reproducible pipeline executions.
- **Code Pointer**: `internal/plugins/` [internal/adapters/postgres/serving_projection.go:98-104]()

### Devhost
- **Definition**: Local development harness component used to test, scaffold, and run external plugins against the Quivr engine.
- **Code Pointer**: `sdks/go/` [sdks/python/README.md:1-20]()

### Stack
- **Definition**: The local orchestration harness (`scripts/local.py`) used to spin up backing services, migrations, and engine binaries for testing and development.
- **Code Pointer**: `scripts/local.py` [internal/app/run.go:1-30]()

### TEI
- **Definition**: Text Embeddings Inference, an optimized serving backend utilized by hosted-embed plugins for fast embedding generation.
- **Code Pointer**: `deploy/railway/` [deploy/railway/Dockerfiles]()

### Idempotency Key
- **Definition**: A client-provided unique key included in mutation requests ensuring deterministic replay safety and preventing duplicate work injection.
- **Code Pointer**: `docs-site/guides/follow-changes.mdx:49-55]() [internal/adapters/postgres/rebuild_test.go:73-76]()

### Live vs Bulk Queues
- **Definition**: Work queue priority tiers (`live` for real-time ingestion/updates and `bulk` for large historical imports and backfills).
- **Code Pointer**: `internal/adapters/postgres/serving_projection.go:137-138]()

### Autoscaler Signal
- **Definition**: Metric indicators derived from queue backlogs, processing rates, and worker latency driving autoscaling decisions.
- **Code Pointer**: `deploy/infrastructure.json` [internal/adapters/postgres/queue_observations.go:63-70]()

### SBOM / Cosign / Grype
- **Definition**: Supply chain security toolchain components (Syft for Software Bill of Materials generation, Grype for vulnerability scanning, and Cosign for cryptographic container signing).
- **Code Pointer**: `internal/app/` [deploy/compose/]()

### Release Please
- **Definition**: Automation workflow and configuration managing semantic versioning updates, changelog maintenance, and signed GitHub releases.
- **Code Pointer**: `README.md` [README.md:1-118]()

---

## Conceptual Architecture Mappings

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserQueryOrPrompt"]
        NL2["CorpusAndRecordStream"]
        NL3["DocumentContentBlob"]
    end

    subgraph "CodeEntitySpace"
        CE1["httpapi.SearchHandler / retrieval.Rebuilder"]
        CE2["content.Record / content.Version"]
        CE3["MaterializationStore / S3Adapter"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    style NL1 fill:#f9f,stroke:#333,stroke-width:2px
    style NL2 fill:#f9f,stroke:#333,stroke-width:2px
    style NL3 fill:#f9f,stroke:#333,stroke-width:2px
    style CE1 fill:#bbf,stroke:#333,stroke-width:2px
    style CE2 fill:#bbf,stroke:#333,stroke-width:2px
    style CE3 fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-20](), `internal/content/` [internal/adapters/postgres/content.go:167-170]()*

```mermaid
graph TD
    subgraph "PipelineConcepts"
        PC1["IngestionRecord"]
        PC2["SegmentationPassages"]
        PC3["VectorEnrichment"]
        PC4["ServingProjectionCutover"]
    end

    subgraph "EngineGoCode"
        GC1["MaterializationStore.Work"]
        GC2["processing.Segment"]
        GC3["EmbeddingStore.EnrichmentProgress"]
        GC4["Rebuilder.ActivateRebuild"]
    end

    PC1 --> GC1
    PC2 --> GC2
    PC3 --> GC3
    PC4 --> GC4

    style PC1 fill:#f9f,stroke:#333,stroke-width:2px
    style PC2 fill:#f9f,stroke:#333,stroke-width:2px
    style PC3 fill:#f9f,stroke:#333,stroke-width:2px
    style PC4 fill:#f9f,stroke:#333,stroke-width:2px
    style GC1 fill:#bbf,stroke:#333,stroke-width:2px
    style GC2 fill:#bbf,stroke:#333,stroke-width:2px
    style GC3 fill:#bbf,stroke:#333,stroke-width:2px
    style GC4 fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: `internal/adapters/postgres/content.go` [internal/adapters/postgres/content.go:167-170](), `internal/retrieval/rebuild.go` [internal/retrieval/rebuild.go:113-126]()*

---

## Summary Table of Key Quivr 2 Entities

| Term / Entity | Role / Domain | Code Location |
| :--- | :--- | :--- |
| `Corpus` | Document collection namespace | `internal/corpus/` [internal/adapters/postgres/searchable.go:122-126]() |
| `Record` / `Version` | Logical document and immutable snapshot | `internal/content/` [internal/adapters/postgres/content.go:167-170]() |
| `Generation` | Schema and index space mapping | `internal/content/` [internal/adapters/postgres/searchable.go:16-42]() |
| `Rebuilder` | Corpus projection reconstruction | `internal/retrieval/` [internal/retrieval/rebuild.go:113-126]() |
| `Change Journal` | Ordered mutation event log | `internal/adapters/postgres/` [internal/adapters/postgres/content.go:72-92]() |
| `Plugin Manifest` | Plugin capabilities and contract spec | `contracts/plugins/v0/` [contracts/plugins/v0/README.md:44-46]() |

*Sources: `internal/adapters/postgres/searchable.go` [internal/adapters/postgres/searchable.go:16-126](), `internal/retrieval/rebuild.go` [internal/retrieval/rebuild.go:113-126]()*, `contracts/plugins/v0/README.md` [contracts/plugins/v0/README.md:44-46]()
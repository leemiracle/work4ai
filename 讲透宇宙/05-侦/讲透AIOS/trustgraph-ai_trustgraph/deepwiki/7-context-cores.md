<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 7 Context Cores · fetched 2026-11-16 -->

# Context Cores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/knowledge-core-completeness.md](docs/tech-specs/knowledge-core-completeness.md)
- [tests/unit/test_cores/__init__.py](tests/unit/test_cores/__init__.py)
- [tests/unit/test_cores/test_knowledge_manager.py](tests/unit/test_cores/test_knowledge_manager.py)
- [trustgraph-base/trustgraph/messaging/translators/knowledge.py](trustgraph-base/trustgraph/messaging/translators/knowledge.py)
- [trustgraph-base/trustgraph/schema/knowledge/knowledge.py](trustgraph-base/trustgraph/schema/knowledge/knowledge.py)
- [trustgraph-cli/trustgraph/cli/get_kg_core.py](trustgraph-cli/trustgraph/cli/get_kg_core.py)
- [trustgraph-cli/trustgraph/cli/put_kg_core.py](trustgraph-cli/trustgraph/cli/put_kg_core.py)
- [trustgraph-flow/trustgraph/cores/knowledge.py](trustgraph-flow/trustgraph/cores/knowledge.py)
- [trustgraph-flow/trustgraph/cores/service.py](trustgraph-flow/trustgraph/cores/service.py)
- [trustgraph-flow/trustgraph/tables/knowledge.py](trustgraph-flow/trustgraph/tables/knowledge.py)

</details>



Context Cores are portable, versioned bundles of knowledge that package domain-specific information for reliable AI agent operation. This page provides a high-level overview of Context Cores in TrustGraph, describing their purpose, core components, and how the knowledge service manages these bundles.

For detailed operational and integration aspects, refer to the linked child pages:
- [Loading and Managing Cores](#7.1)
- [Workspace Import & Export](#7.2)

---

## What is a Context Core?

A **Context Core** is a versioned artifact encapsulating a snapshot of extracted knowledge including triples, embeddings, and source metadata. They are scoped within a workspace and identified by a unique document ID, enabling precise version control and portability of domain knowledge.

These cores are designed to be treated like software artifacts, supporting workflows such as build, test, promote, and rollback. This facilitates reliable and consistent knowledge provisioning for downstream AI components such as Retrieval-Augmented Generation (RAG) pipelines or agents that depend on stable context.

The core management logic resides in the `KnowledgeManager` class [trustgraph-flow/trustgraph/cores/knowledge.py:29-48](), which interfaces with Cassandra-backed storage via `KnowledgeTableStore` [trustgraph-flow/trustgraph/tables/knowledge.py:116-153]() ensuring persistent storage of core data.

Sources:
- [trustgraph-flow/trustgraph/cores/knowledge.py:29-48]()
- [trustgraph-flow/trustgraph/tables/knowledge.py:116-153]()

---

## Context Core Components

Context Cores contain several types of artifacts, defined in the schema `KnowledgeResponse` and related data classes [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:24-75]():

- **Context Graph (Triples):** RDF-style triples representing structured knowledge. Managed via methods like `put_kg_core` and accessed with `get_kg_core` [trustgraph-flow/trustgraph/cores/knowledge.py:145-149, 67-86]().
- **Graph and Document Embeddings:** Vectorized semantic representations of entities and document chunks, facilitating scalable similarity search and retrieval [trustgraph-flow/trustgraph/cores/knowledge.py:150-153, 222-244]().
- **Library Metadata & Blobs:** Encapsulates source material information and binary documents linked to knowledge via provenance, supporting traceability and explainability [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:25-38, trustgraph-flow/trustgraph/cores/knowledge.py:157-171]().

This modular composition ensures comprehensive knowledge capture, allowing downstream retrieval, reasoning, and agent systems to utilize rich, contextually complete information.

Sources:
- [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:24-75]()
- [trustgraph-flow/trustgraph/cores/knowledge.py:67-171]()

---

## System Architecture: Knowledge Service

Context Core operations are orchestrated by the `Knowledge Service`, implemented as a `Processor` class [trustgraph-flow/trustgraph/cores/service.py:42-214](). The `Processor` instantiates a `KnowledgeManager` which handles core CRUD operations, listing, and load/unload lifecycle events.

The high-level messaging and storage flow is:

```mermaid
title Knowledge Service Message Flow

graph TD
    subgraph "ClientLayer"
        CLI["tg-get-kg-core [trustgraph-cli/trustgraph/cli/get_kg_core.py:75]"]
    end

    subgraph "KnowledgeServiceCode"
        K_PROC["Processor [trustgraph-flow/trustgraph/cores/service.py:42]"]
        KM["KnowledgeManager [trustgraph-flow/trustgraph/cores/knowledge.py:29]"]
        KTS["KnowledgeTableStore [trustgraph-flow/trustgraph/tables/knowledge.py:116]"]
    end

    subgraph "MessagingAndStorage"
        CASS["Cassandra triples/embeddings tables [trustgraph-flow/trustgraph/tables/knowledge.py:173]"]
        REQ_Q["knowledge_request_queue [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:77]"]
        RESP_Q["knowledge_response_queue [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:78]"]
    end

    CLI -->|"request"| REQ_Q
    REQ_Q -->|"handle request"| K_PROC
    K_PROC -->|"delegates operations"| KM
    KM -->|"persist/retrieve"| KTS
    KTS -->|"execute CQL"| CASS
    KM -->|"send response"| RESP_Q
    RESP_Q -->|"stream results"| CLI
```

This architecture supports asynchronous, workspace-scoped messaging for isolation and scalability. Core operations include loading cores into active topics, exporting to files, and managing core versions.

Sources:
- [trustgraph-flow/trustgraph/cores/service.py:42-214]()
- [trustgraph-flow/trustgraph/cores/knowledge.py:29-48]()
- [trustgraph-flow/trustgraph/tables/knowledge.py:116-207]()
- [trustgraph-cli/trustgraph/cli/get_kg_core.py:75-113]()

---

## Loading and Managing Cores

The core lifecycle supports listing, retrieval, insertion, loading into runtime indexing and retrieval systems, and unloading (currently not implemented).

- The `KnowledgeManager` methods like `load_kg_core`, `unload_kg_core`, `put_kg_core`, `get_kg_core`, and `list_kg_cores` implement these operations [trustgraph-flow/trustgraph/cores/knowledge.py:49-206]().
- Portable core archives are encoded using `msgpack` and manipulated by CLI commands such as `tg-get-kg-core` and `tg-put-kg-core` [trustgraph-cli/trustgraph/cli/get_kg_core.py:16-73]() [trustgraph-cli/trustgraph/cli/put_kg_core.py:15-110]().
- Loading a core streams knowledge triples and embeddings into the messaging topics for consumption by graph stores and vector search engines.
- The core loader uses background tasks and producers to handle these async operations, integrating tightly with the flow configuration and workspace isolation.

For detailed command usage, core file formats, and integration with flows, see the child page [Loading and Managing Cores](#7.1).

Sources:
- [trustgraph-flow/trustgraph/cores/knowledge.py:49-206]()
- [trustgraph-cli/trustgraph/cli/get_kg_core.py:16-113]()
- [trustgraph-cli/trustgraph/cli/put_kg_core.py:15-110]()

---

## Workspace Import & Export

Workspaces represent a logical grouping of cores and contextual data. The system supports exporting and importing these workspace bundles.

- Export/import CLI commands allow serializing entire workspaces to/from formats like N-Quads and Turtle, enabling interoperability with RDF tools.
- This facilitates migration of knowledge environments between TrustGraph instances or backup/restoration workflows.
- Workspace import/export commands and serialization details are documented in the child page [Workspace Import & Export](#7.2).

This capability ensures that richer contextual and provenance information can be preserved and transferred, enhancing reliability and explainability for AI reasoning.

Sources:
- [trustgraph-flow/trustgraph/cores/service.py:42-166]()

---

## Multi-Tenancy and Data Isolation

Context Core data is strictly isolated per workspace to support multi-tenant deployments:

```mermaid
title Context Core Data Isolation

graph LR
    subgraph "KnowledgeTableStore Storage"
        T_WS["triples_table [trustgraph-flow/trustgraph/tables/knowledge.py:173]"]
        GE_WS["graph_embeddings_table [trustgraph-flow/trustgraph/tables/knowledge.py:192]"]
        DE_WS["document_embeddings_table [trustgraph-flow/trustgraph/tables/knowledge.py:218]"]
    end

    subgraph "Processor Logic"
        P_REQ["process_request [trustgraph-flow/trustgraph/cores/service.py:186]"]
    end

    P_REQ -->|"passes workspace ID"| T_WS
    P_REQ -->|"passes workspace ID"| GE_WS
    P_REQ -->|"passes workspace ID"| DE_WS
```

Triples and embeddings data models use composite primary keys combining workspace and document identifiers to ensure strict partitioning within Cassandra [trustgraph-flow/trustgraph/tables/knowledge.py:185-186]().

This approach prevents data leakage between tenants and allows secure context management at scale.

Sources:
- [trustgraph-flow/trustgraph/tables/knowledge.py:173-218]()
- [trustgraph-flow/trustgraph/cores/service.py:186-214]()

---

## Relationship Between Natural Language and Code Entities

To illustrate the bridging of natural language systems (such as CLI commands or API calls) to code entities managing Context Cores, the following diagrams map user-facing commands to underlying classes and methods in the codebase.

### Diagram 1: CLI Command `tg-get-kg-core` to Core Retrieval Components

```mermaid
title tg-get-kg-core Command to Core Retrieval Components

graph LR
    CLI_cmd["tg-get-kg-core CLI [trustgraph-cli/trustgraph/cli/get_kg_core.py]"]
    API_client["Api.socket() Client"]
    Processor["Knowledge Processor [trustgraph-flow/trustgraph/cores/service.py:42]"]
    KM["KnowledgeManager [trustgraph-flow/trustgraph/cores/knowledge.py:29]"]
    TableStore["KnowledgeTableStore [trustgraph-flow/trustgraph/tables/knowledge.py:116]"]
    Cassandra["Cassandra Tables (triples, embeddings)"]

    CLI_cmd --> API_client --> Processor --> KM --> TableStore --> Cassandra
```

This highlights how the CLI fetch command invokes the API client, which sends requests to the core processor. The processor delegates to `KnowledgeManager`, which interacts with the database layer.

Sources:
- [trustgraph-cli/trustgraph/cli/get_kg_core.py:75-113]()
- [trustgraph-flow/trustgraph/cores/service.py:42-214]()
- [trustgraph-flow/trustgraph/cores/knowledge.py:29-48]()
- [trustgraph-flow/trustgraph/tables/knowledge.py:116-207]()

---

### Diagram 2: Core Loading Flow from API to Storage

```mermaid
title Context Core Loading Flow

graph TD
    API_socket["API Socket Handler"]
    Processor["Processor [trustgraph-flow/trustgraph/cores/service.py:42]"]
    KnowledgeManager["KnowledgeManager.load_kg_core() [trustgraph-flow/trustgraph/cores/knowledge.py:182]"]
    LoaderQueue["Loader Queue"]
    BackgroundTask["Background Loading Task"]
    PubSub["PubSub Producers via flow_config.pubsub"]
    GraphStore["Graph Store & Vector Store Consumers"]

    API_socket --> Processor --> KnowledgeManager --> LoaderQueue --> BackgroundTask --> PubSub --> GraphStore
```

This flow shows that core loading is asynchronous — the request queues a loader task which streams triples and embeddings onto pub-sub topics consumed by downstream graph/vector stores.

Sources:
- [trustgraph-flow/trustgraph/cores/knowledge.py:182-206]()
- [trustgraph-flow/trustgraph/cores/service.py:42-214]()

---

## Child Pages

- [Loading and Managing Cores](#7.1) — Detailed explanation of Context Core structure, CLI commands like `tg-load-kg-core`, loading/unloading cores, and flow integration.
- [Workspace Import & Export](#7.2) — Documentation of workspace bundle export/import commands, N-Quads serialization format, and RDF graph export options.

---

# Summary

Context Cores are foundational building blocks in TrustGraph enabling manageable, portable, and versioned domain knowledge delivery. They integrate structured triples, embeddings, and provenance metadata, stored securely per workspace. The knowledge service implements lifecycle operations and bridges storage with retrieval and agent workflows. CLI and API tools facilitate core transfer and inspection. This modular and isolated design underpins robust, explainable AI context orchestration.

Sources:
- [trustgraph-flow/trustgraph/cores/service.py:1-214]()
- [trustgraph-flow/trustgraph/cores/knowledge.py:1-227]()
- [trustgraph-flow/trustgraph/tables/knowledge.py:1-220]()
- [trustgraph-base/trustgraph/schema/knowledge/knowledge.py:24-78]()
- [trustgraph-cli/trustgraph/cli/get_kg_core.py:1-117]()
- [trustgraph-cli/trustgraph/cli/put_kg_core.py:1-165]()

---


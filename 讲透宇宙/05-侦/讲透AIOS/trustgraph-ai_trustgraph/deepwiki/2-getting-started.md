<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.dev-install.md](README.dev-install.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [context7.json](context7.json)
- [install_trustgraph.sh](install_trustgraph.sh)

</details>



This page provides high-level quickstart instructions for deploying and using TrustGraph. TrustGraph operates as an agent runtime platform anchored around **Context Cores**—structured, queryable domain knowledge bundles that ground agent actions in verified, explainable facts. It supports multi-model storage, various Retrieval-Augmented Generation (RAG) paradigms, and multi-pattern agentic execution.  
[README.md:23-32](), [README.md:54-57]()

The recommended deployment workflow utilizes the **Configuration Builder** to generate deployment manifests. For local environments, particularly macOS, the `install_trustgraph.sh` script automates prerequisite checks, local model setup, and environment generation. Once deployed, the **Workbench Interface** (hosted on port `8888`) provides a browser-based console for system administration, knowledge inspection, and agent execution.  
[README.dev-install.md:3-6](), [install_trustgraph.sh:6-10]()

---

## System Overview

TrustGraph is structured as a distributed microservices ecosystem where core processors communicate asynchronously via an event broker. These services rely on decoupled storage backends combining vector similarity databases, graph triple stores, and object storage.

### Deployment Architecture Overview

```mermaid
graph TB
    subgraph ClientSpace ["Client Space"]
        WB["Workbench_UI<br/>port_8888"]
        CLI["trustgraph_cli.main<br/>tg_Commands"]
        SDK["trustgraph.client.Api<br/>Python_SDK"]
    end

    subgraph APIGateway ["API Gateway Layer"]
        GW["trustgraph.gateway:run<br/>ApiGateway"]
    end

    subgraph MessageFabric ["Message Fabric"]
        PUL["Apache_Pulsar<br/>BrokerService"]
    end

    subgraph CoreProcessors ["Core Processors"]
        AGENT["trustgraph.agent.react:run<br/>AgentService"]
        GRAG["trustgraph.retrieval.graph_rag:run<br/>GraphRag"]
        DRAG["trustgraph.retrieval.document_rag:run<br/>DocumentRag"]
        LIB["trustgraph.librarian:run<br/>LibrarianService"]
    end

    subgraph StorageSpace ["Storage Space"]
        QDR["Qdrant_Vector_DB<br/>VectorQueryService"]
        CASS["Cassandra_DB<br/>TriplesStoreService"]
        S3["BlobStore<br/>S3ObjectStore"]
    end

    WB --> GW
    CLI --> GW
    SDK --> GW
    GW <-->|"Async Messaging"| PUL
    PUL <--> AGENT
    PUL <--> GRAG
    PUL <--> DRAG
    PUL <--> LIB
    GRAG --> QDR
    GRAG --> CASS
    DRAG --> QDR
    LIB --> S3
```

This diagram maps client endpoints (`Workbench_UI`, `trustgraph_cli.main`, `trustgraph.client.Api`) through the API Gateway (`trustgraph.gateway:run`), message distribution via `Apache_Pulsar`, core microservice processors (`trustgraph.agent.react:run`, `trustgraph.retrieval.graph_rag:run`, `trustgraph.librarian:run`), down to database persistence classes (`VectorQueryService`, `TriplesStoreService`).  
[README.md:78-86](), [install_trustgraph.sh:6-10]()

Sources:  
[README.md:78-86]()  
[install_trustgraph.sh:6-10]()

---

## 2.1 Configuration Builder

The **Configuration Builder** subsystem provides interactive workflows—both CLI-driven and web-based—to produce complete deployment manifests. Administrators configure parameters including LLM provider integrations, authentication keys, and storage backend selection.

- **CLI Tool:** Executing `npx @trustgraph/config` launches a command-line generation wizard that outputs a `deploy.zip` containing target environment descriptions, such as `docker-compose.yaml`.  
- **Browser Terminal:** The browser-based interface at `https://config-ui.demo.trustgraph.ai/` provides an interactive topology canvas for building customized configurations.

For details, see [Configuration Builder](#2.1).

Sources:  
[README.md:10]()  
[README.dev-install.md:28-29]()  
[install_trustgraph.sh:60-64]()

---

## 2.2 Development Tooling

TrustGraph features local development utilities designed to streamline building, testing, and service orchestration.

- **Developer Setup Script:** The `install_trustgraph.sh` utility detects host operating systems, CPU architecture, memory thresholds, and GPU capabilities, recommending appropriate execution profiles (e.g., local Ollama vs. hosted OpenAI). It validates prerequisites via Homebrew, builds Python virtual environments, and caches necessary tokenizer and NLTK assets.  
- **Runner & Test Suites:** Integrates `pytest` validation pipelines and single-process runners (`proc-group`) to execute end-to-end tests locally against the source code tree.

For details, see [Development Tooling](#2.2).

Sources:  
[README.dev-install.md:3-6]()  
[README.dev-install.md:46-50]()  
[install_trustgraph.sh:9-21]()  

---

## 2.3 Workbench Interface

The **Workbench Interface** is the unified web application operating on port `8888`. It exposes administrative tools, graph visualizations, ingestion consoles, and real-time agent dialog panels.

### Major Workbench Components

| Tool Category         | Codebase Subsystem / Role                                                                       |
|-----------------------|-------------------------------------------------------------------------------------------------|
| **Document Ingestion**| `trustgraph.librarian` & `trustgraph.decoding` — Manages document uploads and raw parsing.       |
| **Agent Console**     | `trustgraph.agent.react` — Interacts with ReAct agents, observing thought-action-answer loops.   |
| **GraphRAG View**     | `trustgraph.retrieval.graph_rag` — 3D/2D visualization of extracted semantic triples.          |
| **Ontology Workbench**| Schema loading and taxonomy definitions for semantic alignment.                                 |

### Document Ingestion & Embeddings Pipeline Workflow

```mermaid
sequenceDiagram
    participant User as "Workbench_User"
    participant Lib as "trustgraph.librarian:run<br/>LibrarianService"
    participant Dec as "trustgraph.decoding.universal:run<br/>UniversalDecoder"
    participant Chk as "trustgraph.chunking.recursive:run<br/>ChunkerRecursive"
    participant Emb as "trustgraph.embeddings.document_embeddings:run<br/>DocumentEmbeddings"
    participant Store as "Qdrant_Vector_DB<br/>VectorQueryService"

    User->>Lib: "Upload Document"
    Lib->>Dec: "Request Text Extraction"
    Dec->>Chk: "Request Chunking"
    Chk->>Emb: "Request Vector Embeddings"
    Emb->>Store: "Store Vectors"
    Store-->>User: "Indexed Document Ready for Search"
```

This sequence maps the path of data ingestion from `trustgraph.librarian:run` through text decoding (`trustgraph.decoding.universal:run`), recursive chunking (`trustgraph.chunking.recursive:run`), vector generation (`trustgraph.embeddings.document_embeddings:run`), and indexing into vector storage (`VectorQueryService`).  
[README.md:27-32](), [README.md:58-65]()

For details, see [Workbench Interface](#2.3).

Sources:  
[README.md:27-32]()  
[README.md:54-76]()  
[README.dev-install.md:19-20]()

---

# Summary

The **Getting Started** guide establishes foundational setup pathways for TrustGraph:

1. Generate target deployment configurations using the **Configuration Builder** [Configuration Builder](#2.1).  
2. Execute the local installation workflow via `install_trustgraph.sh` [Development Tooling](#2.2).  
3. Manage and interact with deployed services using the **Workbench Interface** [Workbench Interface](#2.3).

The child pages below provide deeper technical documentation for each subsystem:
- [Configuration Builder](#2.1)
- [Development Tooling](#2.2)
- [Workbench Interface](#2.3)

---

Sources:  
[README.md:10-86]()  
[README.dev-install.md:3-52]()  
[install_trustgraph.sh:6-64]()

---


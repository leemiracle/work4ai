<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/about/01-about-us.md](docs/en/about/01-about-us.md)
- [docs/en/api/17-tasks.md](docs/en/api/17-tasks.md)
- [docs/en/context-compilation/01-overview.md](docs/en/context-compilation/01-overview.md)
- [docs/en/context-compilation/02-llm-wiki.md](docs/en/context-compilation/02-llm-wiki.md)
- [docs/en/context-compilation/03-knowledge-graph.md](docs/en/context-compilation/03-knowledge-graph.md)
- [docs/en/context-compilation/04-daily-report.md](docs/en/context-compilation/04-daily-report.md)
- [docs/en/context-compilation/05-knowledge-distillation.md](docs/en/context-compilation/05-knowledge-distillation.md)
- [docs/en/faq/faq.md](docs/en/faq/faq.md)
- [docs/zh/about/01-about-us.md](docs/zh/about/01-about-us.md)
- [docs/zh/api/17-tasks.md](docs/zh/api/17-tasks.md)
- [docs/zh/context-compilation/01-overview.md](docs/zh/context-compilation/01-overview.md)
- [docs/zh/context-compilation/02-llm-wiki.md](docs/zh/context-compilation/02-llm-wiki.md)
- [docs/zh/context-compilation/03-knowledge-graph.md](docs/zh/context-compilation/03-knowledge-graph.md)
- [docs/zh/context-compilation/04-daily-report.md](docs/zh/context-compilation/04-daily-report.md)
- [docs/zh/context-compilation/05-knowledge-distillation.md](docs/zh/context-compilation/05-knowledge-distillation.md)
- [docs/zh/faq/faq.md](docs/zh/faq/faq.md)

</details>



This document provides a high-level introduction to OpenViking, an open-source agent-native context database. It explains the system's purpose, design philosophy, and high-level architecture.

For detailed explanations of fundamental concepts like the Viking URI system and tiered information model, see [Key Concepts](#1.2). For installation and usage instructions, see [Getting Started](#2). For in-depth technical documentation of individual subsystems, see [Subsystems](#4).

---

## Purpose and Scope

OpenViking is an open-source context database designed specifically for AI agents. It organizes an agent's memories, resources, and skills into a unified virtual filesystem accessible via the `viking://` URI scheme. This allows AI agents to browse, search, and read their knowledge as if navigating a filesystem. Unlike traditional vector stores where data is a black box of embeddings, OpenViking exposes structured, human-readable, and editable context elements for improved transparency and control. Content is automatically processed into a three-tier hierarchy—L0 abstracts for quick filtering, L1 overviews for planning, and L2 full details for in-depth access—optimizing token usage and relevance control.

**Sources:** [README.md:9-46](), [docs/zh/faq/faq.md:5-14]()

---

## Problems OpenViking Solves

OpenViking directly addresses key challenges in AI context management:

| Challenge              | Description                                                                                      | OpenViking Solution                                                                                      |
|------------------------|--------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| **Fragmented Context** | Agent context often scattered as separate memories, resources, and skills in disparate stores   | Unified virtual filesystem with comprehensive `viking://` URI space for all context types.                |
| **Token Consumption**  | Large data volumes overwhelm LLM context windows, causing high latency and cost                  | Tiered L0/L1/L2 loading: summaries first, full content only on demand, reducing token usage drastically.  |
| **Poor Retrieval**     | Flat vector search loses document structure and context, harming relevance of search results    | Directory recursive retrieval that drills down relevant directories with intent analysis and reranking.   |
| **Opaque Operations**  | Vector search mechanisms are black boxes, hard to debug or explain                              | Observable retrieval paths showing query traversal through URI space; richly logged and traceable.        |
| **Memory Extraction**  | Capturing useful long-term memories from raw session logs is complex and brittle                 | Session commit triggers asynchronous extraction and consolidation of memories as editable Markdown files. |

This design allows agents to work more naturally with their knowledge, reuse prior experience, and maintain interpretable context.

**Sources:** [README.md:40-46](), [docs/zh/faq/faq.md:5-14]()

---

## System Architecture

OpenViking is composed of layered components implemented using a polyglot stack with Python for orchestration, native Rust and C++ for filesystem and vector index backends, and Go for storage services.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["ov CLI<br/>openviking_cli/rust_cli.py"]
        SDK["AsyncOpenViking<br/>openviking/async_client.py"]
        HTTP["AsyncHTTPClient<br/>openviking_sdk/client.py"]
        WebStudio["Web Studio<br/>web_studio/"]
    end

    subgraph "Service Layer"
        Server["openviking-server<br/>openviking_cli/server_bootstrap.py"]
        OVService["OpenVikingService<br/>openviking/service/service.py"]

        FS["FSService<br/>openviking/service/fs_service.py"]
        Resources["ResourceService<br/>openviking/service/resource_service.py"]
        Search["SearchService<br/>openviking/service/search_service.py"]
        Sessions["SessionService<br/>openviking/service/session_service.py"]
    end

    subgraph "Storage Layer"
        VikingFS["VikingFS<br/>openviking/storage/vikingfs.py"]
        RAGFS["RAGFS Rust Binding<br/>crates/ragfs-python/"]
        VectorDB["VikingVectorIndexBackend<br/>openviking/storage/vectordb/backend.py"]
    end

    subgraph "AI Services"
        VLM["VLM Providers<br/>(Volcengine, OpenAI, etc.)"]
        Embedder["Embedding Providers<br/>(Dense, Sparse, Hybrid)"]
    end

    CLI --> Server
    SDK --> OVService
    HTTP --> Server
    WebStudio --> Server

    Server --> OVService
    OVService --> FS
    OVService --> Resources
    OVService --> Search
    OVService --> Sessions

    FS --> VikingFS
    Resources --> VikingFS
    Search --> VikingFS
    Sessions --> VikingFS

    VikingFS --> RAGFS
    VikingFS --> VectorDB

    Resources --> VLM
    Resources --> Embedder
    Sessions --> VLM
    Search --> Embedder
```

**Sources:** [pyproject.toml:198-200](), [setup.py:106-116](), [CONTRIBUTING.md:82-94](), [docs/zh/faq/faq.md:71-76]()

---

## Viking Filesystem Paradigm

OpenViking's core innovation is its virtual filesystem exposing all agent contexts as files and directories using the `viking://` URI scheme. This unified namespace formalizes how context types are organized, accessed, and related.

### Viking URI Structure

```mermaid
graph TD
    Root["viking://"]

    Resources["resources/<br/>Docs, repos, web pages"]
    User["user/{user_id}/<br/>Private context"]
    Agent["agent/<br/>Global skills"]
    Session["session/{session_id}/<br/>Active conversation context"]

    Root --> Resources
    Root --> User
    Root --> Agent
    Root --> Session

    User --> UserMem["memories/"]
    User --> UserRes["resources/"]
    User --> UserSkills["skills/"]
    User --> UserPeers["peers/"]
```

- **resources/**: Shared knowledge bases, project files, code repositories, and web pages.
- **user/{user_id}/**: Private per-user contexts including:
  - **memories/**: Stored user preferences and learned experience.
  - **resources/**: User-specific documents or projects.
  - **skills/**: Custom or shared skills/code segments.
  - **peers/**: Contexts belonging to other agents or visitors.
- **agent/**: Optional global account-wide abilities and shared skills.
- **session/**: Active conversational or task sessions as ephemeral context.

This filesystem paradigm enables standard operations (`ls`, `read`, `write`, `grep`) and hierarchical browsing to manage and inspect agent context transparently.

**Sources:** [README.md:50-71](), [docs/zh/faq/faq.md:39-58]()

---

## Tiered Information Model (L0/L1/L2)

To optimize retrieval efficiency and cost, OpenViking divides content into three layers:

| Layer  | Description                  | Storage Format       | Purpose                                  |
|--------|------------------------------|---------------------|------------------------------------------|
| **L0** | Directory Abstract           | `.abstract.md`      | One-sentence summary for quick filtering and relevance estimation during search.                 |
| **L1** | Directory Overview           | `.overview.md`      | A few thousand characters outlining key structure and usage for navigation and reranking.       |
| **L2** | Full Content                | Original or parsed  | Complete files or parsed content, retrieved on-demand to minimize token usage and latency.       |

Agents typically scan L0 L1 summaries to decide which directories or documents to explore deeper, saving tokens and improving contextual relevance. These sidecar files are generated asynchronously after resource ingestion.

**Sources:** [README.md:73-91](), [docs/zh/faq/faq.md:27-37]()

---

## Deployment Modes

OpenViking is designed for flexible deployment, supporting both embedded and server modes to suit diverse application architectures.

### Deployment Architecture Comparison

```mermaid
graph TD
    subgraph "Embedded Mode (SDK)"
        App["Python Application"]
        LocalClient["LocalClient<br/>(openviking.client.local)"]
        RAGFSBinding["ragfs_python.so<br/>(Rust Binding)"]
        LocalVector["Vector Engine<br/>(C++ Extension)"]

        App --> LocalClient
        LocalClient --> RAGFSBinding
        LocalClient --> LocalVector
    end

    subgraph "Server Mode"
        OVServer["openviking-server"]
        RemoteDB["Vector DB<br/>(VikingDB / Volcengine)"]
        S3["Object Storage<br/>(S3 / AGFS)"]

        OVServer --> RemoteDB
        OVServer --> S3
    end

    subgraph "Remote Client"
        CLI["ov CLI"]
        HTTPClient["AsyncHTTPClient"]

        CLI --> OVServer
        HTTPClient --> OVServer
    end
```

- **Embedded Mode** runs the complete database logic within the application's Python process. Native Rust bindings (`ragfs_python.so`) handle filesystem operations, while C++ extensions implement fast vector engines. This offers low-latency and no network overhead for standalone or embedded use.

- **Server Mode** exposes OpenViking as a centralized HTTP API (`openviking-server`) supporting multi-tenant applications. It integrates with scalable storage backends (S3, AGFS) and vector indexes like VikingDB or Volcengine’s Vector DB, providing cloud-native management and access control.

**Sources:** [docs/zh/faq/faq.md:71-76](), [pyproject.toml:198-200](), [setup.py:106-116](), [CONTRIBUTING.md:84]()

---

## Technology Stack

OpenViking employs a multi-language polyglot technology stack:

- **Python 3.10+**: Orchestration, service layer, AI model integration, and SDKs. Serves as the main control plane. [pyproject.toml:16-25]()

- **Rust**: High-performance CLI tool (`ov`), core RAGFS filesystem implementation, and AGFS plugins, providing safe concurrent filesystem access and storage adapters. [setup.py:176-180](), [CONTRIBUTING.md:90-107]()

- **Go**: Backend implementations for the AGFS object storage server and supporting distributed storage logic. [CONTRIBUTING.md:101-108]()

- **C++17**: Native vector index extensions compiled with Pybind11 for dense and sparse vector similarity search with minimal overhead. Provides efficient retrieval backends for embeddings. [setup.py:34-35](), [CONTRIBUTING.md:90-108]()

This stack balances developer productivity and runtime performance, enabling scalable, modular, and extensible architecture.

**Sources:** [pyproject.toml:1-25](), [setup.py:20-35,106-116,176-180](), [CONTRIBUTING.md:90-108]()

---

## Next Steps

This page offers a summary introduction to OpenViking. For deeper insight into its design and usage, you may refer to the child pages:

- [What is OpenViking](#1.1) — In-depth exploration of OpenViking’s role as an agent-native context database, key innovations, and core ideas like the L0/L1/L2 model and recursive directory retrieval.

- [Key Concepts](#1.2) — Definitions and explanations of Viking URI, context types (resources, memories, skills), hierarchical context layers, LLM vs embedding roles, and multi-tenancy.

- [Architecture at a Glance](#1.3) — Visual overview of OpenViking’s client modes, service orchestration, storage backends, and AI service integration.

---

**This concludes the Overview page.**  
For practical installation and usage, see [Getting Started](#2). For deep dives into components, see [Subsystems](#4).

---

**Sources:**  
[README.md:9-110](), [docs/zh/faq/faq.md:1-222](), [pyproject.toml:1-25,198-200](), [setup.py:20-35,106-116,176-180](), [CONTRIBUTING.md:82-108]()

---


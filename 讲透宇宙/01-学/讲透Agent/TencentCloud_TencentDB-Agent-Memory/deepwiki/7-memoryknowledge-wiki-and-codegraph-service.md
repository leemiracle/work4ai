<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 7 MemoryKnowledge: Wiki and CodeGraph Service · fetched 2026-11-13 -->

# MemoryKnowledge: Wiki and CodeGraph Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)

</details>



The **MemoryKnowledge** service (running by default on port `8424`) is the structured knowledge management hub for AI agents within the TencentDB Agent Memory ecosystem. While **MemoryCore** focuses on dynamic conversation history and synthesized personas, MemoryKnowledge provides agents with access to static but evolving organizational assets: structured documentation (Wiki) and technical source code structures (CodeGraph) [CONTRIBUTING.md:22-22]().

This service acts as a specialized RAG (Retrieval-Augmented Generation) engine that bridges the gap between natural language documentation and technical code entities, allowing agents to perform multi-hop searches across documentation and impact analysis across codebases.

### Architecture Overview

MemoryKnowledge is composed of two primary engines managed via a unified REST API layer. It utilizes a per-asset storage strategy where each Wiki or CodeGraph repository maintains its own index for isolation and performance.

| Component | Role | Primary Technologies |
|:---|:---|:---|
| **Wiki Engine** | Manages document ingestion, full-text search, and relationship mapping. | SQLite (FTS5), BM25, Graphology |
| **CodeGraph Engine** | Maps source code into symbol/call graphs for technical impact analysis. | Code Analysis Tools, Symbol Normalization |
| **MCP Server** | Exposes knowledge as 12 standardized tools for LLM agents. | Model Context Protocol, Stdio/HTTP |

MemoryKnowledge interacts with the broader system by providing context to the **MemoryProxy** during LLM request interception, ensuring the agent has the necessary background knowledge to complete tasks.

**Sources:** [CONTRIBUTING.md:5-7](), [CONTRIBUTING.md:22-22]()

### Core Service Components

#### 1. Wiki Engine
The Wiki engine transforms raw documents into a searchable graph of knowledge. It moves beyond simple vector search by implementing a hybrid approach:
*   **Document Ingestion (v2):** Processes files into structured pages with metadata.
*   **Hybrid Search:** Combines BM25 full-text search with a graph-based multi-hop search using `graphology` for Breadth-First Search (BFS) discovery of related concepts.
*   **Local Indexing:** Every wiki asset uses a dedicated `index.db` containing `wiki_fts` for search, `page_meta` for attributes, and `graph_edge` for relationships.

For details on ingestion pipelines and search algorithms, see [Wiki Engine](#7.1).

#### 2. CodeGraph Engine
The CodeGraph engine provides agents with a "map" of a source code repository. It allows an agent to understand how a change in one function might affect the rest of the system:
*   **Symbol Mapping:** Indexes repositories into symbol and call graphs.
*   **Normalization:** Ensures symbol names are consistent across different languages and analysis tools (e.g., via `normalize.ts`).
*   **Impact Analysis:** Enables agents to query dependencies (callers/callees) before performing code modifications, reducing regression risks.

For details on repository indexing and symbol resolution, see [CodeGraph Engine](#7.2).

#### 3. MCP Server Interface
The service exposes its capabilities via the **Model Context Protocol (MCP)**. This allows agents like Claude Code to "discover" knowledge capabilities as standard tools:
*   **12 Tools:** Includes 8 for CodeGraph (e.g., `code_impact`, `code_search`) and 4 for Wiki (e.g., `wiki_search`, `wiki_graph`).
*   **Bridge:** Acts as an HTTP-to-MCP bridge, allowing remote agents to query local knowledge indices via stdio or HTTP transport.

For tool schemas and connection details, see [MCP Server Interface](#7.3).

### Knowledge Mapping Architecture

The following diagram illustrates how the MemoryKnowledge service bridges "Natural Language Space" (Wiki) and "Code Entity Space" (CodeGraph) to provide a unified context for the agent.

**Knowledge Mapping Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WikiDoc["Wiki Document (.md)"]
        WikiEngine["WikiEngine"]
        FTS["SQLite FTS5 (wiki_fts)"]
    end

    subgraph "CodeEntitySpace"
        SourceCode["Source Repository"]
        CodeGraphEngine["CodeGraphEngine"]
        SymbolMap["Symbol/Call Graph"]
    end

    subgraph "MemoryKnowledge_Service_Port_8424"
        V3Wiki["/v3/wiki REST API"]
        V3Code["/v3/code-graph REST API"]
        MCPServer["MCP Tool Interface"]
    end

    WikiDoc --> WikiEngine
    WikiEngine --> FTS
    SourceCode --> CodeGraphEngine
    CodeGraphEngine --> SymbolMap

    FTS -- "References (normalize.ts)" --> SymbolMap
    V3Wiki --> FTS
    V3Code --> SymbolMap
    MCPServer --> V3Wiki
    MCPServer --> V3Code
```
**Sources:** [CONTRIBUTING.md:22-22]()

### Interaction with MemoryProxy

Knowledge assets are injected into agent conversations via specialized injectors within the **MemoryProxy**. This allows agents to call specific tools to query the Wiki or CodeGraph when they encounter unknown terms or complex code structures.

**Agent Query Flow**
```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (e.g. Claude Code)"
    participant Proxy as "MemoryProxy (Port 8096)"
    participant Knowledge as "MemoryKnowledge (Port 8424)"
    participant DB as "SQLite (index.db)"

    Agent->>Proxy: "How does the login flow work?"
    Proxy->>Knowledge: GET /v3/wiki/search?q=login
    Knowledge->>DB: SELECT * FROM wiki_fts WHERE content MATCH 'login'
    DB-->>Knowledge: Return page_meta + graph_edges
    Knowledge-->>Proxy: Return Structured Context
    Proxy->>Agent: Injected Knowledge Context (via system prompt)
```
**Sources:** [CONTRIBUTING.md:19-23]()

### Service Management

The MemoryKnowledge service is typically deployed as part of the `memory-hub` Docker image, which combines the management panel and knowledge services [CONTRIBUTING.md:28-28]().

*   **Port:** 8424 [INSTALL.md:61-61]()
*   **Environment:** Runs on **Node.js ≥ 22.16.0** [CONTRIBUTING.md:38-39]().
*   **Deployment:** Can be started using the `start-all.sh` script in `deploy/global-images` [CONTRIBUTING.md:51-53]().
*   **Storage:** Persists data in per-wiki/per-repo SQLite databases to ensure zero-config portability.

---
**Child Pages:**
*   [Wiki Engine](#7.1) — Deep dive into document ingestion, BM25 search, and graph traversal.
*   [CodeGraph Engine](#7.2) — Technical details on symbol normalization, repository indexing, and call graph construction.
*   [MCP Server Interface](#7.3) — Documentation for the 12 query tools exposed via Model Context Protocol.

---


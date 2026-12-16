<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 4 Graph-RAG Knowledge System · fetched 2026-11-16 -->

# Graph-RAG Knowledge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java](src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java)
- [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java](src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java)
- [src/main/java/ghidrassist/graphrag/nodes/NodeType.java](src/main/java/ghidrassist/graphrag/nodes/NodeType.java)
- [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java](src/main/java/ghidrassist/workers/SymGraphApplyWorker.java)

</details>



The **Graph-RAG Knowledge System** is a sophisticated semantic analysis layer that transforms a flat binary into a structured, hierarchical knowledge graph. Unlike traditional RAG (Retrieval-Augmented Generation) which relies on raw text chunks, Graph-RAG leverages the inherent structure of code—calls, data flows, and functional groupings—to provide the LLM with high-fidelity context. It combines **SQLite** for persistence, **JGraphT** for graph theory algorithms, and **FTS5** for semantic search.

### System Architecture Overview

The system bridges the gap between the "Natural Language Space" (summaries, intent, security risks) and the "Code Entity Space" (functions, addresses, call graphs).

#### Code Entity to Semantic Mapping
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["Program (SHA256)"] --> B["Function (Address)"]
        B --> C["Call Graph (Edges)"]
        B --> D["External/Import"]
    }

    subgraph "Natural Language Space (LLM/Analysis)"
        E["llmSummary"]
        F["activityProfile"]
        G["riskLevel"]
        H["Community Summary"]
    }

    B -- "Indexed by" --> K["KnowledgeNode"]
    K -- "Stores" --> E
    K -- "Analyzed as" --> F
    K -- "Classified as" --> G
    
    C -- "Mapped to" --> L["LabeledEdge"]
    
    subgraph "Storage Layer (AnalysisDB)"
        DB_N["graph_nodes table"]
        DB_E["graph_edges table"]
        DB_FTS["node_fts (FTS5)"]
    end

    K --> DB_N
    L --> DB_E
    E --> DB_FTS
```
**Sources:** [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:12-23](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:20-29](), [src/main/java/ghidrassist/AnalysisDB.java:1-50]()

---

### The 5-Level Semantic Hierarchy

The `BinaryKnowledgeGraph` organizes information into a hierarchy defined by `NodeType`. This allows the system to answer questions at varying levels of abstraction, from specific function behavior to overall binary purpose.

| Level | NodeType | Description |
| :--- | :--- | :--- |
| **2** | `BINARY` | Top-level summary of the entire program and its attack surface. |
| **1** | `MODULE` / `COMMUNITY` | Logical subsystems detected via the Leiden algorithm (e.g., "Network Stack", "File Parser"). |
| **0** | `FUNCTION` | The primary unit of analysis; contains decompiled code and LLM-generated summaries. |
| **0** | `EXTERNAL` | Imported functions (PLT stubs, library imports) used for activity profiling. |

**Sources:** [src/main/java/ghidrassist/graphrag/nodes/NodeType.java:6-43](), [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:32-37]()

---

### Core Components

#### 1. BinaryKnowledgeGraph
The central storage engine. It maintains a `memoryGraph` using the **JGraphT** library for fast traversal (BFS/DFS) while ensuring all data is persisted in the `AnalysisDB` (SQLite). It supports batch inserts and LRU caching for performance during heavy extraction tasks.
*   **Storage:** `graph_nodes` and `graph_edges` tables.
*   **Search:** Integrated **FTS5** (Full-Text Search) for querying `llmSummary` and security annotations.
*   **Sources:** [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:30-52](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:93-100]()

#### 2. Extraction & Analysis Pipeline
The system populates the graph through a multi-stage pipeline:
*   **Structure Extraction:** Maps the call graph and identifies code entities.
*   **Semantic Extraction:** Uses the LLM to generate summaries for every function.
*   **Security Feature Extraction:** Identifies risky APIs (Network, Crypto, File I/O) and assigns a `riskLevel` (LOW/MEDIUM/HIGH).
*   **For details, see [Knowledge Graph Extraction Pipeline](#4.1).**

#### 3. Community Detection
To handle large binaries, the system uses the **Leiden Algorithm** via the `CommunityDetector`. This groups related functions into "Communities" or "Modules," which are then summarized as a single unit.
*   **For details, see [Community Detection & Taint Analysis](#4.3).**

#### 4. Graph-RAG Engine
The `GraphRAGEngine` enables "LLM-free" initial queries. It uses the pre-computed summaries and graph topology to find similar functions or relevant context without consuming LLM tokens until the final synthesis phase.
*   **For details, see [Graph Query Engine & Semantic Tools](#4.2).**

---

### Data Flow: From Binary to Knowledge
The following diagram illustrates how raw Ghidra data is transformed into the semantic graph stored in `AnalysisDB`.

```mermaid
graph LR
    subgraph "Ghidra Program"
        P["Program"] --> F["Functions"]
        F --> C["Calls/Refs"]
    end

    subgraph "Extraction Layer"
        SE["StructureExtractor"]
        SM["SemanticExtractor (LLM)"]
        SFE["SecurityFeatureExtractor"]
    end

    subgraph "Persistence (SQLite)"
        GN["graph_nodes"]
        GE["graph_edges"]
        FTS["node_fts"]
    end

    F --> SE
    C --> SE
    SE --> GN
    SE --> GE

    GN -- "Function Context" --> SM
    SM -- "llmSummary" --> GN
    SM -- "Index" --> FTS

    GN -- "API Usage" --> SFE
    SFE -- "riskLevel" --> GN
```
**Sources:** [README.md:19-34](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:105-147](), [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:114-126]()

---

### Key Capabilities

*   **Semantic Search:** Querying for "encryption" or "backdoor" searches the `node_fts` table across all LLM-generated summaries.
*   **N-Hop Exploration:** Users can visualize the graph with configurable depth (N-hops) from a center node.
*   **Security Profiling:** Automatic detection of `activityProfile` (e.g., `NETWORK_CLIENT`, `FILE_WRITER`) based on static API analysis.
*   **Persistence:** All analysis is stored in `ghidrassist_analysis.db`, allowing for instant context retrieval across Ghidra sessions.

**Sources:** [README.md:35-40](), [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:65-74](), [docs/workflows/semantic-graph-workflow.md:1-15]()

---

### Child Pages

*   **[Knowledge Graph Extraction Pipeline](#4.1)**: Multi-threaded extraction, signature generation, and LLM batch processing.
*   **[Graph Query Engine & Semantic Tools](#4.2)**: LLM-free similarity queries, Map-Reduce global queries, and MCP tool definitions.
*   **[Community Detection & Taint Analysis](#4.3)**: Leiden algorithm implementation, data-flow taint propagation, and module discovery.

---


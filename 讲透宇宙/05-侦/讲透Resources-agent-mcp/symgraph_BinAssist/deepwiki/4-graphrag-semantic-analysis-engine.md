<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 4 GraphRAG & Semantic Analysis Engine · fetched 2026-11-16 -->

# GraphRAG & Semantic Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



The **GraphRAG (Graph Retrieval-Augmented Generation)** subsystem is BinAssist's core engine for transforming raw binary structures into a queryable, semantically enriched knowledge graph. It bridges the gap between low-level assembly/IL and high-level conceptual understanding by combining structural analysis from Binary Ninja with LLM-powered summarization and security-focused data flow analysis.

### System Architecture Overview

The GraphRAG pipeline operates as a multi-stage transformation process. It begins with structural extraction, proceeds to semantic enrichment, performs specialized security analysis, and finally clusters the resulting graph into logical communities.

Binary Structure to Knowledge Graph Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space (Binary Ninja)"
        BV["BinaryView"]
        Funcs["Functions & MLIL"]
        Xrefs["Cross References"]
    end

    subgraph "GraphRAG Engine"
        SE["StructureExtractor"]
        SemE["SemanticExtractor"]
        TA["TaintAnalyzer"]
        CD["CommunityDetector"]
    end

    subgraph "Natural Language Space (LLM & UI)"
        LLM["LLM Provider"]
        GQE["GraphRAGQueryEngine"]
        GS["GraphStore (SQLite)"]
    end

    BV --> SE
    Funcs --> SE
    Xrefs --> SE

    SE -->|"Structural Edges"| GS
    GS --> SemE
    SemE <-->|"Summarization"| LLM
    SemE -->|"Semantic Edges"| GS
    
    GS --> TA
    TA -->|"Security Edges"| GS
    
    GS --> CD
    CD -->|"Community Edges"| GS
    
    GS <--> GQE
    GQE <-->|"Semantic Search"| LLM
```
Sources: [src/services/graphrag/graphrag_service.py:15-60](), [src/controllers/semantic_graph_controller.py:35-50]()

---

### Core Components

#### 4.1 Graph Store & Data Model
The `GraphStore` manages the persistence of the Binary Knowledge Graph within the `analysis.db` SQLite database. It utilizes a 4-level semantic hierarchy—ranging from `FUNCTION` (Level 0) to `BINARY` (Level 2)—and categorizes relationships into Structural, Semantic, Security, and Community edges. The store includes an FTS5 virtual table for rapid full-text searching of decompiled code and LLM-generated summaries.

For details, see [Graph Store & Data Model](#4.1).

Sources: [src/services/graphrag/models.py:8-79](), [src/services/graphrag/graph_store.py:20-50]()

#### 4.2 Structure & Semantic Extraction
The `StructureExtractor` maps the physical reality of the binary (call graphs, thunks, and xrefs) into the graph schema. Once the structure is established, the `SemanticExtractor` iterates through functions to generate high-level summaries using the configured LLM. This process populates the `llm_summary` field and creates `SIMILAR_PURPOSE` or `DEPENDS_ON` edges based on functional logic.

For details, see [Structure & Semantic Extraction](#4.2).

Sources: [src/services/graphrag/graphrag_service.py:110-145](), [src/services/graphrag/models.py:103-117]()

#### 4.3 Security Analysis: Taint & Network Flow
The engine performs automated security auditing via the `TaintAnalyzer` and `NetworkFlowAnalyzer`. It identifies "sources" (e.g., `recv`, `read`) and "sinks" (e.g., `system`, `memcpy`) to find potential vulnerability paths. These paths are materialized in the graph as `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edges, allowing the LLM to reason about reachability and attack surface.

For details, see [Security Analysis: Taint & Network Flow](#4.3).

Sources: [src/services/graphrag/taint_analyzer.py:40-82](), [src/services/graphrag/taint_analyzer.py:92-115]()

#### 4.4 Community Detection & Query Engine
To handle large binaries, the `CommunityDetector` uses the Leiden/Label Propagation algorithm to group related functions into `MODULE` or `COMMUNITY` nodes. The `GraphRAGQueryEngine` then uses these groupings to provide context-aware answers. It can answer complex questions like "What is the overall purpose of the network subsystem?" by traversing the hierarchy rather than just looking at individual functions.

For details, see [Community Detection & Query Engine](#4.4).

Sources: [src/services/graphrag/community_detector.py:15-40](), [src/services/graphrag/query_engine.py:20-60]()

---

### Integration with UI

The `SemanticGraphTabView` provides a visual interface for the GraphRAG engine, allowing users to trigger reindexing, view N-hop neighborhoods of the current function, and search the graph using semantic queries.

UI to Engine Mapping
```mermaid
graph LR
    subgraph "SemanticGraphTabView (UI)"
        List["List View"]
        Graph["Visual Graph"]
        Search["Search View"]
    end

    subgraph "Controllers & Services"
        SGC["SemanticGraphController"]
        GRS["GraphRAGService"]
        GQE["GraphRAGQueryEngine"]
    end

    List -->|"navigate_requested"| SGC
    Graph -->|"visual_refresh_requested"| SGC
    Search -->|"search_query_requested"| SGC
    
    SGC --> GRS
    SGC --> GQE
```
Sources: [src/views/semantic_graph_tab_view.py:43-60](), [src/controllers/semantic_graph_controller.py:54-71]()

---


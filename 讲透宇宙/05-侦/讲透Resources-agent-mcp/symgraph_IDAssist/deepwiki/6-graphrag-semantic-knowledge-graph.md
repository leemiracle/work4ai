<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 6 GraphRAG Semantic Knowledge Graph · fetched 2026-11-16 -->

# GraphRAG Semantic Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/graphrag_service.py](src/services/graphrag/graphrag_service.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)

</details>



The GraphRAG Semantic Knowledge Graph is a core component of IDAssist, providing a structured representation of the analyzed binary. This graph enables advanced semantic querying, RAG (Retrieval Augmented Generation) for LLMs, and various analyses such as security feature extraction and community detection. It bridges the gap between raw binary data and high-level semantic understanding, allowing LLMs to reason about the codebase more effectively.

The subsystem is broadly divided into two main parts: the **Extraction Pipeline**, responsible for populating the graph with data from the binary, and the **Graph Store and Query Engine**, which handles persistence, retrieval, and querying of the graph data.

For details on how data is extracted and transformed into graph entities, see [Extraction Pipeline](#6.1).
For details on how the graph is stored, queried, and exposed to LLMs, see [Graph Store and Query Engine](#6.2).

## Overview of the GraphRAG Subsystem

The GraphRAG subsystem constructs and maintains a knowledge graph for each analyzed binary. This graph is not merely a call graph; it's a rich semantic representation that includes structural information (functions, calls, cross-references), semantic relationships (LLM-derived similarities, dependencies), security-relevant features (taint paths, vulnerable calls), and community groupings.

The primary goal is to provide a structured context for LLMs, allowing them to perform tasks like:
*   **Semantic Search**: Finding functions based on their purpose, not just their names or code.
*   **Contextual Understanding**: Providing relevant callers, callees, and related functions when analyzing a specific function.
*   **Security Analysis**: Identifying potential vulnerabilities, taint flows, and attack surfaces.
*   **Code Summarization**: Generating high-level summaries of functions, modules, or the entire binary.

The graph uses a hierarchical structure for nodes, ranging from fine-grained `FUNCTION` nodes to coarser `BINARY` nodes [src/services/graphrag/models.py:8-40](). Edges represent various relationships, categorized into structural, semantic, security, and community types [src/services/graphrag/models.py:70-147]().

### GraphRAG Subsystem Architecture

The following diagram illustrates the high-level architecture of the GraphRAG subsystem and its interaction with other IDAssist components.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA[("IDA Pro API")]
    end

    subgraph "IDAssist Plugin"
        direction LR
        IDA_COMPAT[src/ida_compat.py]
        GRAPH_RAG_SERVICE[src/services/graphrag/graphrag_service.py]
        GRAPH_STORE[src/services/graphrag/graph_store.py]
        QUERY_ENGINE[src/services/graphrag/query_engine.py]
        EXTRACTION_PIPELINE[Extraction Pipeline]
        LLM_PROVIDER[LLM Provider Layer]
        ANALYSIS_DB[src/services/analysis_db_service.py]
        GRAPH_MODELS[src/services/graphrag/models.py]
    end

    IDA -- "Function/Xref/Decompilation" --> IDA_COMPAT
    IDA_COMPAT -- "execute_on_main_thread" --> EXTRACTION_PIPELINE
    EXTRACTION_PIPELINE -- "Populates" --> GRAPH_STORE
    GRAPH_STORE -- "Persists to" --> ANALYSIS_DB
    GRAPH_RAG_SERVICE -- "Orchestrates" --> EXTRACTION_PIPELINE
    GRAPH_RAG_SERVICE -- "Manages" --> GRAPH_STORE
    GRAPH_RAG_SERVICE -- "Exposes Querying" --> QUERY_ENGINE
    QUERY_ENGINE -- "Retrieves from" --> GRAPH_STORE
    LLM_PROVIDER -- "Used by" --> EXTRACTION_PIPELINE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> GRAPH_STORE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> EXTRACTION_PIPELINE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> QUERY_ENGINE

    subgraph "LLM Interaction"
        LLM_AGENT[LLM Agent (ReAct)]
        GRAPH_RAG_TOOLS[GraphRAG Tools]
    end

    LLM_AGENT -- "Invokes" --> GRAPH_RAG_TOOLS
    GRAPH_RAG_TOOLS -- "Uses" --> QUERY_ENGINE
```
Sources:
- [src/services/graphrag/models.py:8-40]()
- [src/services/graphrag/models.py:70-147]()
- [src/services/graphrag/graphrag_service.py]()
- [src/services/graphrag/graph_store.py]()
- [src/services/graphrag/query_engine.py]()
- [src/services/analysis_db_service.py]()

## Extraction Pipeline

The Extraction Pipeline is responsible for populating the GraphRAG store with data derived from the binary. This involves several specialized extractors that analyze different aspects of the code and generate graph nodes and edges. The process combines structural analysis (from IDA Pro) with semantic analysis (using LLMs) and security-specific feature extraction.

Key components of the extraction pipeline include:
*   **Structure Extractor**: Gathers basic function information, call graphs, and decompiled code [src/services/graphrag/structure_extractor.py](). It also generates canonical function signatures [src/services/graphrag/function_signature_generator.py]().
*   **Semantic Extractor**: Uses LLMs to summarize functions and identify semantic relationships.
*   **Security Feature Extractor**: Identifies security-relevant patterns, APIs, and data (e.g., network APIs, file paths, IP addresses) [src/services/graphrag/security_feature_extractor.py]().
*   **Community Detector**: Groups related functions into modules or communities.
*   **Taint Analyzer & Network Flow Analyzer**: (Planned) These will identify data flow paths and network interactions.

The `GraphRAGService` orchestrates the extraction process, particularly the `index_function` method for structural extraction [src/services/graphrag/graphrag_service.py:46-47]() and `summarize_stale_nodes` for semantic analysis [src/services/graphrag/graphrag_service.py:50-52]().

For a detailed breakdown of each extractor and its role, see [Extraction Pipeline](#6.1).

Sources:
- [src/services/graphrag/structure_extractor.py]()
- [src/services/graphrag/function_signature_generator.py]()
- [src/services/graphrag/security_feature_extractor.py]()
- [src/services/graphrag/graphrag_service.py:46-47]()
- [src/services/graphrag/graphrag_service.py:50-52]()

## Graph Store and Query Engine

The Graph Store is the persistence layer for the GraphRAG data, storing `GraphNode` and `GraphEdge` objects [src/services/graphrag/models.py:196-276](). It leverages the `AnalysisDBService` for underlying storage. The `GraphStore` class provides methods for upserting nodes and edges, and retrieving them by various criteria.

The `GraphRAGQueryEngine` [src/services/graphrag/query_engine.py]() provides a high-level interface for querying the graph. It exposes methods like `get_semantic_analysis` to retrieve detailed information about a function, `search_semantic` for full-text search on summaries, `get_similar_functions` to find related code, and `get_call_context` to explore call graphs [src/services/graphrag/query_engine.py:14-146](). These query capabilities are crucial for the RAG aspect, allowing the LLM to retrieve relevant context.

The `GraphRAGService` acts as a facade, simplifying interactions with both the `GraphStore` and the `GraphRAGQueryEngine` [src/services/graphrag/graphrag_service.py:34-44](). It ensures that the graph data is consistently managed and accessible. The query engine's functionalities are exposed to the LLM through specialized GraphRAG tools, enabling the LLM to dynamically query the graph during its reasoning process.

For a detailed explanation of the graph schema, persistence mechanisms, and the specific query methods available, see [Graph Store and Query Engine](#6.2).

Sources:
- [src/services/graphrag/models.py:196-276]()
- [src/services/graphrag/query_engine.py]()
- [src/services/graphrag/query_engine.py:14-146]()
- [src/services/graphrag/graphrag_service.py:34-44]()

---


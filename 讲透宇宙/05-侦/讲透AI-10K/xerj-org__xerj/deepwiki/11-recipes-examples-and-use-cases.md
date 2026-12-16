<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 11 Recipes, Examples, and Use Cases · fetched 2026-11-19 -->

# Recipes, Examples, and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/README.md](docs/recipes/README.md)
- [docs/recipes/second-brain-agent.md](docs/recipes/second-brain-agent.md)
- [landing/benchmarks/index.html](landing/benchmarks/index.html)
- [landing/product.html](landing/product.html)
- [landing/sitemap.xml](landing/sitemap.xml)
- [landing/solutions/index.html](landing/solutions/index.html)
- [landing/use-cases.html](landing/use-cases.html)
- [landing/use-cases/ai-search-retrieval.html](landing/use-cases/ai-search-retrieval.html)
- [landing/use-cases/code-security-audit.html](landing/use-cases/code-security-audit.html)
- [landing/use-cases/elasticsearch-replacement.html](landing/use-cases/elasticsearch-replacement.html)
- [landing/use-cases/operational-intelligence.html](landing/use-cases/operational-intelligence.html)
- [landing/use-cases/security-analytics.html](landing/use-cases/security-analytics.html)
- [landing/use-cases/unified-observability.html](landing/use-cases/unified-observability.html)
- [recipes/README.md](recipes/README.md)
- [recipes/log_anomaly.py](recipes/log_anomaly.py)
- [recipes/memory_agent.py](recipes/memory_agent.py)
- [recipes/rag_app.py](recipes/rag_app.py)
- [recipes/run_all.sh](recipes/run_all.sh)
- [recipes/semantic_search.py](recipes/semantic_search.py)

</details>





This page provides a high-level overview of the runnable recipes, documented use cases, and case studies available in the XERJ codebase. These resources demonstrate how to leverage XERJ's capabilities for various AI-native applications, from semantic search and agent memory to security audits and operational intelligence. For detailed instructions and deeper technical insights, please refer to the linked child pages.

## Runnable Recipes

The `recipes/` directory contains a collection of small, dependency-free programs that illustrate practical applications of XERJ. These recipes are designed to be runnable against a stock XERJ binary and use real data shipped within the repository, ensuring reproducibility and ease of use. They showcase XERJ's offline-first design, allowing for semantic search and agent memory functions without external services, though optional neural embedding models and LLMs can be integrated.

The recipes cover a range of functionalities, including:
*   **Semantic Search:** Demonstrating the power of `semantic_text` fields for meaning-based retrieval [recipes/semantic_search.py]().
*   **All-Way Search:** Indexing data once and retrieving it using full-text (BM25), semantic, vector kNN, hybrid (RRF), and semantic-scoped-by-filter methods [recipes/all_way_search.py]().
*   **Passage Retrieval:** Handling long documents by auto-embedding overlapping passages for improved relevance [recipes/passage_search.py]().
*   **RAG Applications:** A full Retrieval-Augmented Generation pipeline from HTML to text, chunking, indexing, hybrid retrieval, and answering with citations [recipes/rag_app.py]().
*   **Agent Memory:** Utilizing the `/_memory` API for persistent long-term memory, enabling agents to recall past incidents and decisions [recipes/memory_agent.py]().
*   **Log Anomaly Detection:** Applying statistical `_ml` detectors to identify spikes in metrics or logs [recipes/log_anomaly.py]().
*   **Continuous Anomaly Datafeeds:** Setting up live `_ml` datafeeds that continuously re-score an index and store new anomaly records [recipes/anomaly_datafeed.py]().
*   **Vector Quantization:** Optimizing `dense_vector` fields using scalar8 (`int8_hnsw`) for efficient kNN search [recipes/vector_quantization.py]().
*   **Zero-Config Semantic Autoindexing:** Automatically indexing a mixed folder and enabling neural semantic search on its content [recipes/autoindex_semantic.sh]().

Each recipe highlights specific features of the XERJ engine, such as `semantic_text` auto-embedding, ingest-time chunk-embedding, hybrid queries, the Agent-Memory API, and `_ml` anomaly detection. They also demonstrate the use of ordinary Elasticsearch aggregations alongside AI features.

For details, see [Runnable Recipes](#11.1).

Sources:
- [docs/recipes/README.md:1-27]()
- [recipes/README.md:1-57]()

### Recipe Execution Flow
```mermaid
graph TD
    A[Start XERJ Server] --> B{Choose Recipe};
    B -- "semantic_search.py" --> C[Semantic Search Demo];
    B -- "all_way_search.py" --> D[All-Way Search Demo];
    B -- "passage_search.py" --> E[Passage Retrieval Demo];
    B -- "rag_app.py" --> F[RAG Application Demo];
    B -- "memory_agent.py" --> G[Agent Memory Demo];
    B -- "log_anomaly.py" --> H[Log Anomaly Detection Demo];
    B -- "anomaly_datafeed.py" --> I[Continuous Anomaly Datafeed Demo];
    B -- "vector_quantization.py" --> J[Vector Quantization Demo];
    B -- "autoindex_semantic.sh" --> K[Zero-Config Semantic Autoindex Demo];

    C --> L[Query XERJ with Semantic Query];
    D --> M[Query XERJ with BM25, Semantic, Vector, Hybrid, Filter];
    E --> N[Index Long Docs, Query Passages];
    F --> O[Ingest HTML, Chunk, Index, Hybrid Retrieve, Answer];
    G --> P[Store/Recall via /_memory API];
    H --> Q[Index Logs, Detect Anomalies via /_ml];
    I --> R[Start /_ml Datafeed, Poll Results];
    J --> S[Index Dense Vectors, Apply Scalar8 Quantization];
    K --> T[Run xerj autoindex --embed-mode neural];

    L --> U[Display Semantic Results];
    M --> V[Display Multi-Modal Results];
    N --> W[Display Best Passage Results];
    O --> X[Display RAG Answer with Citations];
    P --> Y[Display Agent Memory Recall];
    Q --> Z[Display Anomaly Detection Results];
    R --> AA[Display Continuous Anomaly Records];
    S --> BB[Display Quantized Vector Search Results];
    T --> CC[Search Autoindexed Content Semantically];

    subgraph "XERJ Server"
        A
        L, M, N, O, P, Q, R, S, T
    end

    subgraph "Recipes (Python/Shell)"
        C, D, E, F, G, H, I, J, K
    end
```
**Title: XERJ Recipe Execution Flow**
Sources:
- [recipes/README.md:1-57]()

## Reference Coding Workflow

The `xerj-code` toolkit, located in `tools/xerj-code/`, provides a specialized workflow for indexing and querying codebases. This is particularly useful for AI agents to understand and interact with code, reducing token consumption by providing a structured, queryable representation of source code.

Key components of this workflow include:
*   `xc.py`: The main Python script for interacting with the `xerj-code` toolkit.
*   `xc-index.sh`: A shell script for indexing code.
*   `xc-corpus.sh`: A shell script for managing code corpora.
*   Corpus definition files: These files, often with pinned commit SHAs, define the codebases to be indexed.
*   State ledger: Tracks the state of indexed code.
*   SWE-bench `gen_predictions.py` integration: Facilitates integration with code evaluation benchmarks.

A primary use case for this workflow is indexing similar open-source repositories. By doing so, an AI agent can query the indexed code for specific functions, definitions, or patterns, significantly reducing the need to load entire codebases into its context window, thereby lowering token consumption.

For details, see [Reference Coding Workflow](#11.2).

Sources:
- [landing/use-cases/zero-token-ai-search.html:99]()
- [landing/use-cases/code-security-audit.html:55]()
- [landing/for-agents.html:56-61]()

### Code Indexing and Querying Workflow
```mermaid
graph TD
    A[Codebase (e.g., GitHub Repo)] --> B{Corpus Definition File};
    B -- "Pinned Commit SHA" --> C[xc-corpus.sh];
    C --> D[Code Files];
    D --> E[xc-index.sh];
    E --> F[XERJ Server];
    F -- "AST-based indexing" --> G[Indexed Code (XERJ)];
    G -- "Query for functions, defs, patterns" --> H[AI Agent];
    H -- "Reduced Token Consumption" --> I[Agent Task Completion];
    F -- "State Ledger" --> J[Indexed State Tracking];
```
**Title: Reference Coding Workflow for AI Agents**
Sources:
- [landing/use-cases/zero-token-ai-search.html:99]()
- [landing/use-cases/code-security-audit.html:55]()
- [landing/for-agents.html:56-61]()

## Case Studies

XERJ has been applied to several real-world scenarios, demonstrating its capabilities in diverse domains. These case studies provide concrete examples of how XERJ can be used to solve complex problems.

*   **WordPress Security Audit:** This case study involved an AST-based PHP taint analysis of WordPress core. XERJ was used as the retrieval substrate for an AI agent to identify potential vulnerabilities, such as missing-capability IDOR and SSRF gaps [landing/use-cases.html:160-162](). The audit highlighted significant token cost savings compared to traditional methods [landing/use-cases.html:141]().
*   **XERJ Self-Audit:** XERJ was used to audit its own Rust engine. This self-audit successfully identified and led to the fixing of real vulnerabilities, including an unauthenticated `/_sql` stack-overflow, a search-template injection, and a snapshot path-traversal issue [landing/use-cases/code-security-audit.html:141]().
*   **daily.dev Postgres CDC:** This use case demonstrates XERJ's application in Change Data Capture (CDC) from a PostgreSQL database, likely for real-time indexing and search of evolving data.
*   **Calltree Analytics:** XERJ can be used for analyzing call trees, which is crucial for understanding code execution flow, performance bottlenecks, and potential security vulnerabilities in complex software systems.

These case studies underscore XERJ's versatility and efficiency in handling large-scale data analysis and retrieval tasks, particularly in security and operational intelligence contexts.

For details, see [Case Studies](#11.3).

Sources:
- [landing/use-cases.html:141]()
- [landing/use-cases.html:160-162]()
- [landing/use-cases/code-security-audit.html:141]()
- [landing/use-cases/security-analytics.html:52-55]()
- [landing/use-cases/operational-intelligence.html:52-56]()
- [landing/use-cases/ai-search-retrieval.html:53-56]()
- [landing/use-cases/elasticsearch-replacement.html:55-56]()
- [landing/use-cases/unified-observability.html:54-56]()

### XERJ Use Case Categories
```mermaid
graph TD
    A[XERJ Capabilities] --> B[Runnable Recipes];
    A --> C[Reference Coding Workflow];
    A --> D[Case Studies];

    B --> B1["semantic_search.py"];
    B --> B2["memory_agent.py"];
    B --> B3["log_anomaly.py"];
    B --> B4["vector_quantization.py"];
    B --> B5["autoindex_semantic.sh"];

    C --> C1["Code Indexing"];
    C --> C2["Token Reduction for Agents"];
    C --> C3["SWE-bench Integration"];

    D --> D1["WordPress Security Audit"];
    D --> D2["XERJ Self-Audit"];
    D --> D3["daily.dev Postgres CDC"];
    D --> D4["Calltree Analytics"];

    D1 -- "AST-based PHP Taint Analysis" --> D1a["Gadget Chains"];
    D1 -- "AST-based PHP Taint Analysis" --> D1b["Sink Census"];
    D2 -- "Rust AST Indexing" --> D2a["Detection Quality"];
```
**Title: XERJ Use Case Categories**
Sources:
- [docs/recipes/README.md:1-27]()
- [recipes/README.md:1-57]()
- [landing/use-cases.html:141]()
- [landing/use-cases.html:160-162]()
- [landing/use-cases/code-security-audit.html:141]()

---


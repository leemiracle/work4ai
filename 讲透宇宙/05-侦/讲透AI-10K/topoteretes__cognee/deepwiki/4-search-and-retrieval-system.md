<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 4 Search and Retrieval System · fetched 2026-11-19 -->

# Search and Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/api/v1/search/search.py](cognee/api/v1/search/search.py)
- [cognee/cli/config.py](cognee/cli/config.py)
- [cognee/infrastructure/llm/prompts/search_type_selector_prompt.txt](cognee/infrastructure/llm/prompts/search_type_selector_prompt.txt)
- [cognee/modules/search/methods/get_search_type_retriever_instance.py](cognee/modules/search/methods/get_search_type_retriever_instance.py)
- [cognee/modules/search/methods/search.py](cognee/modules/search/methods/search.py)
- [cognee/modules/search/types/SearchType.py](cognee/modules/search/types/SearchType.py)
- [cognee/tests/cli_tests/cli_unit_tests/test_cli_utils.py](cognee/tests/cli_tests/cli_unit_tests/test_cli_utils.py)
- [cognee/tests/journeys/api_routes_snapshot.json](cognee/tests/journeys/api_routes_snapshot.json)
- [cognee/tests/unit/modules/retrieval/hybrid/test_truth_context.py](cognee/tests/unit/modules/retrieval/hybrid/test_truth_context.py)
- [cognee/tests/unit/modules/retrieval/hybrid_batch_test.py](cognee/tests/unit/modules/retrieval/hybrid_batch_test.py)
- [cognee/tests/unit/modules/retrieval/test_hybrid_truth_context.py](cognee/tests/unit/modules/retrieval/test_hybrid_truth_context.py)
- [cognee/tests/unit/modules/search/test_get_search_type_retriever_instance.py](cognee/tests/unit/modules/search/test_get_search_type_retriever_instance.py)
- [cognee/tests/unit/modules/search/test_hybrid_deferral.py](cognee/tests/unit/modules/search/test_hybrid_deferral.py)

</details>



The Search and Retrieval System is the final phase in Cognee's data processing pipeline, enabling users to query and extract insights from processed knowledge graphs and vector stores. This system provides a multi-strategy retrieval architecture optimized for diverse use cases—ranging from semantic similarity search via vector databases and relationship-based traversal through graph databases, to deterministic code graph analysis and LLM-augmented reasoning combining these approaches [cognee/api/v1/search/search.py:73-125]().

The primary entry points are `search()` and `recall()`. While `search()` acts as the low-level execution engine that fans out concurrent queries across authorized datasets, `recall()` provides higher-level memory API routing and session-cache integration [cognee/modules/search/methods/search.py:79-96]().

## Search System Overview

The search architecture resolves dataset permissions, selects the appropriate retrieval strategy via a factory pattern, executes queries against the unified engine, and records search history [cognee/modules/search/methods/search.py:79-96](). The `get_search_type_retriever_instance()` function maps each `SearchType` enum member to its corresponding retriever class [cognee/modules/search/methods/get_search_type_retriever_instance.py:54-150]().

### Search Request Flow Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["QueryText: str<br/>QueryType: SearchType"]
    end

    subgraph "API & Orchestration Layer"
        SearchAPI["search()<br/>cognee/api/v1/search/search.py:41"]
        InternalSearch["search()<br/>cognee/modules/search/methods/search.py:55"]
        RetrieverFactory["get_search_type_retriever_instance()<br/>cognee/modules/search/methods/get_search_type_retriever_instance.py:54"]
    end

    subgraph "Code Entity Space"
        HybridRet["HybridRetriever<br/>cognee/modules/retrieval/hybrid_retriever.py:48"]
        GraphRet["GraphCompletionRetriever<br/>cognee/modules/retrieval/graph_completion_retriever.py:56"]
        VectorRet["CompletionRetriever<br/>cognee/modules/retrieval/completion_retriever.py:88"]
        ChunksRet["ChunksRetriever<br/>cognee/modules/retrieval/chunks_retriever.py"]
        CodeRet["CodeRetriever<br/>cognee/modules/retrieval/code_retriever.py"]
    end

    UserQuery --> SearchAPI
    SearchAPI --> InternalSearch
    InternalSearch --> RetrieverFactory
    RetrieverFactory --> HybridRet
    RetrieverFactory --> GraphRet
    RetrieverFactory --> VectorRet
    RetrieverFactory --> ChunksRet
    RetrieverFactory --> CodeRet
```

Sources: [cognee/modules/search/methods/search.py:55-140](), [cognee/api/v1/search/search.py:41-72](), [cognee/modules/search/methods/get_search_type_retriever_instance.py:54-150]()

### Retrieval Strategy Routing Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLRequest["User Natural Language Question"]
    end

    subgraph "API & Orchestration Layer"
        SearchRoute["cognee.api.v1.search.search()"]
        SearchMethod["cognee.modules.search.methods.search()"]
        Resolver["get_search_type_retriever_instance()"]
    end

    subgraph "Code Entity Space"
        CotRet["GraphCompletionCotRetriever<br/>cognee/modules/retrieval/graph_completion_cot_retriever.py:38"]
        ExtRet["GraphCompletionContextExtensionRetriever<br/>cognee/modules/retrieval/graph_completion_context_extension_retriever.py:14"]
        AgentRet["AgenticRetriever<br/>cognee/modules/retrieval/agentic_retriever.py:7"]
    end

    NLRequest --> SearchRoute
    SearchRoute --> SearchMethod
    SearchMethod --> Resolver
    Resolver --> CotRet
    Resolver --> ExtRet
    Resolver --> AgentRet
```

Sources: [cognee/api/v1/search/search.py:42-73](), [cognee/modules/search/methods/search.py:56-98](), [cognee/modules/search/methods/get_search_type_retriever_instance.py:1-150]()

---

## 4.1. Search Types Overview

Cognee supports an extensive range of search types defined in the `SearchType` enum [cognee/modules/search/types/SearchType.py:4-24](). These include completion-based retrievers (`HYBRID_COMPLETION`, `GRAPH_COMPLETION`, `RAG_COMPLETION`), direct data retrievers (`CHUNKS`, `SUMMARIES`, `CODE`), and dynamic selectors like `FEELING_LUCKY`. The internal `search()` method handles dataset fan-out, permission checks, and logging through `log_search_history()` [cognee/modules/search/methods/search.py:79-96]().

For details, see [Search Types Overview](#4.1).

Sources: [cognee/modules/search/types/SearchType.py:4-24](), [cognee/modules/search/methods/search.py:55-140]()

---

## 4.2. Graph-Based Search

Graph-based search strategies leverage graph topology and relationship semantics. Implementations such as `GraphCompletionRetriever` and `brute_force_triplet_search` query the graph engine, utilizing in-memory projections (`CogneeGraph`) and distance-weighted triplet scoring to rank connections alongside semantic similarities [cognee/modules/search/methods/get_search_type_retriever_instance.py:25]().

For details, see [Graph-Based Search](#4.2).

Sources: [cognee/modules/search/methods/get_search_type_retriever_instance.py:25](), [cognee/modules/retrieval/graph_completion_retriever.py:56-117]()

---

## 4.3. Vector Search and RAG

Vector search handles semantic retrieval over document chunks, summaries, and entity text collections. The `HybridRetriever` combines vector search lanes across chunk passages and entity neighborhoods with BM25 lexical rankers and truth weightings, forming the default `HYBRID_COMPLETION` strategy [cognee/modules/retrieval/hybrid_retriever.py:48-99]().

For details, see [Vector Search and RAG](#4.3).

Sources: [cognee/modules/retrieval/hybrid_retriever.py:48-99](), [cognee/modules/search/methods/get_search_type_retriever_instance.py:135-150]()

---

## 4.4. Advanced Retrieval Strategies

Advanced strategies provide specialized reasoning mechanisms, including Chain-of-Thought (`GraphCompletionCotRetriever`), Context Extension (`GraphCompletionContextExtensionRetriever`), Cypher query execution (`CypherSearchRetriever`), and deterministic code graph traversals (`CodeRetriever`) [cognee/modules/search/methods/get_search_type_retriever_instance.py:13-21]().

For details, see [Advanced Retrieval Strategies](#4.4).

Sources: [cognee/modules/search/methods/get_search_type_retriever_instance.py:13-21](), [cognee/modules/retrieval/graph_completion_cot_retriever.py:38-52]()

---

## 4.5. User Feedback and Interaction Tracking

Interaction tracking mechanisms record session turns, maintain conversation histories, and detect user feedback to dynamically adjust ranking weights via `save_interaction` and feedback influence parameters [cognee/modules/search/methods/search.py:70]().

For details, see [User Feedback and Interaction Tracking](#4.5).

Sources: [cognee/modules/search/methods/search.py:70]()

---

## 4.6. Agentic and Skill-Based Retrieval

Agentic retrieval leverages `AgenticRetriever` and `AGENTIC_COMPLETION` to parse skills, register tools, execute multi-step tool calls, and track `SkillRun` execution metrics for autonomous agents [cognee/modules/retrieval/agentic_retriever.py:7]().

For details, see [Agentic and Skill-Based Retrieval](#4.6).

Sources: [cognee/modules/retrieval/agentic_retriever.py:7]()

---

## 4.7. Session Distillation and Truth Subspace

The session distillation module and `truth_subspace` system project session learnings and maintain centroid-slot coordinates to anchor and refine recall precision over time [cognee/tests/unit/modules/retrieval/test_hybrid_truth_context.py:35-70]().

For details, see [Session Distillation and Truth Subspace](#4.7).

Sources: [cognee/modules/retrieval/hybrid/truth.py](), [cognee/tests/unit/modules/retrieval/test_hybrid_truth_context.py:35-70]()

---


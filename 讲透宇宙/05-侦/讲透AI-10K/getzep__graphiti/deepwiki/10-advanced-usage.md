<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 10 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphiti_core/graphiti.py](graphiti_core/graphiti.py)
- [graphiti_core/prompts/prompt_helpers.py](graphiti_core/prompts/prompt_helpers.py)
- [graphiti_core/search/search_config.py](graphiti_core/search/search_config.py)
- [graphiti_core/search/search_config_recipes.py](graphiti_core/search/search_config_recipes.py)
- [graphiti_core/search/search_helpers.py](graphiti_core/search/search_helpers.py)
- [graphiti_core/utils/bulk_utils.py](graphiti_core/utils/bulk_utils.py)
- [graphiti_core/utils/maintenance/edge_operations.py](graphiti_core/utils/maintenance/edge_operations.py)
- [graphiti_core/utils/maintenance/node_operations.py](graphiti_core/utils/maintenance/node_operations.py)
- [tests/utils/maintenance/test_edge_operations.py](tests/utils/maintenance/test_edge_operations.py)

</details>



This document covers advanced features and optimization techniques for power users of Graphiti. It serves as a high-level entry point for complex topics including community detection, search tuning, custom schemas, and temporal reasoning.

For basic setup, see [Getting Started](#2). For core system architecture, see [System Architecture](#4).

## Community Detection and Clustering

Graphiti implements automated community detection to identify clusters of related entities, enabling hierarchical knowledge representation and global summarization of the knowledge graph.

### Label Propagation and Summarization
The system identifies communities using a `label_propagation` algorithm [graphiti_core/utils/maintenance/community_operations.py:93-138]() that clusters entities based on their relationship density. Once clusters are identified via `get_community_clusters` [graphiti_core/utils/maintenance/community_operations.py:30-90](), Graphiti performs hierarchical LLM-based summarization to generate `CommunityNode` instances [graphiti_core/nodes.py:52-52](). These communities can then be updated incrementally via `update_community` [graphiti_core/utils/maintenance/community_operations.py:89-89]().

**Community Pipeline Architecture:**

```mermaid
graph TB
    subgraph "Code Entity Space: Community Pipeline"
        BC["build_communities()"]
        GCC["get_community_clusters()"]
        LP["label_propagation()"]
        UC["update_community()"]
    end
    
    subgraph "Natural Language Space: Concepts"
        ENT["EntityNode"]
        CLUST["Entity Clusters"]
        SUMM["Hierarchical Summary"]
        COMM["CommunityNode"]
    end
    
    ENT --> GCC
    GCC --> LP
    LP --> CLUST
    CLUST --> BC
    BC --> SUMM
    SUMM --> COMM
    COMM -.-> UC
```

For details, see [Community Detection and Clustering](#10.1).

**Sources:** [graphiti_core/utils/maintenance/community_operations.py:30-138](), [graphiti_core/utils/maintenance/community_operations.py:87-90](), [graphiti_core/nodes.py:52-52]()

## Search Configuration and Tuning

Graphiti provides a sophisticated hybrid search system that combines BM25, vector similarity, and graph traversal. Power users can tune this behavior using the `SearchConfig` class [graphiti_core/search/search_config.py:112-119]() and entity-specific configurations.

### Configuration Components
- **Search Methods**: Select between `bm25`, `cosine_similarity`, and `breadth_first_search` (bfs) for nodes [graphiti_core/search/search_config.py:38-42]() and edges [graphiti_core/search/search_config.py:32-36]().
- **Reranking Strategies**: Use `reciprocal_rank_fusion` (rrf), `mmr` (Maximal Marginal Relevance), `node_distance`, or `cross_encoder` [graphiti_core/search/search_config.py:53-59]() for high-precision results.
- **Recipes**: Pre-defined configurations like `COMBINED_HYBRID_SEARCH_CROSS_ENCODER` [graphiti_core/search/search_config_recipes.py:81-108]() or `EDGE_HYBRID_SEARCH_RRF` [graphiti_core/search/search_config_recipes.py:67-67]() provide optimized defaults for common use cases.

For details, see [Search Configuration and Tuning](#10.2).

**Sources:** [graphiti_core/search/search_config.py:32-119](), [graphiti_core/search/search_config_recipes.py:81-108](), [graphiti_core/search/search_config_recipes.py:67-67]()

## Custom Entity Types and Attributes

Beyond generic entities, Graphiti allows the definition of domain-specific schemas using Pydantic models. This enables structured extraction of attributes and relationship constraints.

### Schema Integration
When providing `entity_types` or `edge_types` to `add_episode` [graphiti_core/graphiti.py:625-630](), the extraction pipeline uses these models to generate specific prompts for the LLM via `_build_entity_types_context` [graphiti_core/utils/maintenance/node_operations.py:152-181](). The system validates these types using `validate_entity_types` [graphiti_core/utils/ontology_utils/entity_types_utils.py:106-106]() and supports mapping specific edge types to node pairs via `edge_type_map` [graphiti_core/graphiti.py:631-631](). Attributes are automatically capped to prevent context window overflow using `apply_capped_attributes` [graphiti_core/utils/maintenance/attribute_utils.py:45-45]().

For details, see [Custom Entity Types and Attributes](#10.3).

**Sources:** [graphiti_core/graphiti.py:625-631](), [graphiti_core/utils/ontology_utils/entity_types_utils.py:106-106](), [graphiti_core/utils/maintenance/node_operations.py:152-181](), [graphiti_core/utils/maintenance/attribute_utils.py:45-45]()

## SearchFilters and Temporal Queries

The `SearchFilters` system [graphiti_core/search/search_filters.py:48-48]() provides a powerful way to restrict search results based on node labels, properties, and complex temporal logic.

### Temporal Awareness
Graphiti's bi-temporal model uses dimensions such as `created_at`, `valid_at`, and `invalid_at` [graphiti_core/nodes.py:51-57](), [graphiti_core/edges.py:31-37](). The `search` function [graphiti_core/search/search.py:98-108]() applies these filters to query specific points in time or state. Results can be formatted for LLM consumption using `search_results_to_context_string` [graphiti_core/search/search_helpers.py:27-72](), which includes temporal validity metadata in the context.

For details, see [SearchFilters and Temporal Queries](#10.4).

**Sources:** [graphiti_core/search/search_filters.py:48-48](), [graphiti_core/search/search.py:98-108](), [graphiti_core/search/search_helpers.py:27-72]()

## Saga Episode Chains

Sagas allow for the creation of structured narrative sequences. By using `SagaNode` [graphiti_core/nodes.py:57-57](), `HasEpisodeEdge` [graphiti_core/edges.py:36-36](), and `NextEpisodeEdge` [graphiti_core/edges.py:37-37](), you can maintain strict ordering and context for a series of related events.

### Episode Management
The `Graphiti.add_episode` method accepts a `saga` parameter [graphiti_core/graphiti.py:633-633]() which automatically handles the retrieval of previous context and the creation of structural edges to maintain the chain. Complex narratives can be summarized using `SagaSummary` [graphiti_core/prompts/summarize_sagas.py:61-61]().

**Saga Narrative Structure:**

```mermaid
graph LR
    subgraph "Code Entity Space: Saga Structure"
        SN["SagaNode"]
        HEE["HasEpisodeEdge"]
        NEE["NextEpisodeEdge"]
        EN["EpisodicNode"]
    end

    subgraph "Natural Language Space: Narrative"
        STORY["Narrative Sequence (Saga)"]
        EP1["Episode 1"]
        EP2["Episode 2"]
    end

    SN -- "HasEpisodeEdge" --> EN
    EN -- "NextEpisodeEdge" --> EN
    STORY --> SN
    EP1 --> EN
```

For details, see [Saga Episode Chains](#10.5).

**Sources:** [graphiti_core/graphiti.py:633-633](), [graphiti_core/nodes.py:57-57](), [graphiti_core/edges.py:36-37](), [graphiti_core/prompts/summarize_sagas.py:61-61]()

## Concurrency and Rate Limit Management

To handle high-throughput ingestion and search, Graphiti uses a semaphore-based concurrency model to protect upstream LLM and database providers.

### Semaphore Control
The `SEMAPHORE_LIMIT` environment variable or the `max_coroutines` parameter in the `Graphiti` constructor [graphiti_core/graphiti.py:148-151]() controls the number of concurrent operations. The system uses `semaphore_gather` [graphiti_core/helpers.py:45-45]() to execute batch tasks like `extract_nodes_and_edges_bulk` [graphiti_core/utils/bulk_utils.py:81-81]() while staying within provider limits. For FalkorDB specifically, the `handle_multiple_group_ids` decorator [graphiti_core/decorators.py:28-28]() ensures thread safety across group namespaces.

For details, see [Concurrency and Rate Limit Management](#10.6).

**Sources:** [graphiti_core/graphiti.py:148-151](), [graphiti_core/helpers.py:45-45](), [graphiti_core/utils/bulk_utils.py:81-81](), [graphiti_core/decorators.py:28-28]()

## OpenTelemetry Tracing and Observability

Graphiti includes built-in support for distributed tracing using OpenTelemetry, allowing you to monitor the performance of the extraction and retrieval pipelines.

### Observability Stack
- **Tracer Interface**: Abstract interface for recording spans [graphiti_core/tracer.py:75-75]().
- **Implementations**: The system supports custom tracers like `OpenTelemetryTracer` or `NoOpTracer` passed to the `Graphiti` constructor [graphiti_core/graphiti.py:149-149]().
- **Search Tracing**: The `search` function includes detailed tracing of phases like `embed_query_vector` and `execute_scopes` [graphiti_core/search/search.py:137-167]().
- **Telemetry**: Optional anonymous telemetry via `capture_event` [graphiti_core/telemetry.py:74-74]().

For details, see [OpenTelemetry Tracing and Observability](#10.7).

**Sources:** [graphiti_core/graphiti.py:149-149](), [graphiti_core/tracer.py:75-75](), [graphiti_core/search/search.py:137-167](), [graphiti_core/telemetry.py:74-74]()

---


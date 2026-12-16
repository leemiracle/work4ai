<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 4 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphiti_core/driver/driver.py](graphiti_core/driver/driver.py)
- [graphiti_core/driver/falkordb/operations/search_ops.py](graphiti_core/driver/falkordb/operations/search_ops.py)
- [graphiti_core/driver/falkordb_driver.py](graphiti_core/driver/falkordb_driver.py)
- [graphiti_core/driver/neo4j_driver.py](graphiti_core/driver/neo4j_driver.py)
- [graphiti_core/graphiti.py](graphiti_core/graphiti.py)
- [graphiti_core/graphiti_types.py](graphiti_core/graphiti_types.py)
- [graphiti_core/helpers.py](graphiti_core/helpers.py)
- [graphiti_core/prompts/eval.py](graphiti_core/prompts/eval.py)
- [graphiti_core/utils/bulk_utils.py](graphiti_core/utils/bulk_utils.py)
- [graphiti_core/utils/maintenance/edge_operations.py](graphiti_core/utils/maintenance/edge_operations.py)
- [graphiti_core/utils/maintenance/node_operations.py](graphiti_core/utils/maintenance/node_operations.py)
- [tests/driver/test_falkordb_driver.py](tests/driver/test_falkordb_driver.py)
- [tests/utils/maintenance/test_edge_operations.py](tests/utils/maintenance/test_edge_operations.py)
- [tests/utils/search/test_search_security.py](tests/utils/search/test_search_security.py)

</details>



This page covers the high-level architecture of **graphiti-core**: the central `Graphiti` orchestrator class, the `GraphitiClients` service container, the pluggable AI provider and database driver system, and the overall data flow from episode ingestion to graph storage and retrieval.

For detailed API documentation of individual subsystems, see: [Graphiti Core Client](#4.1), [Data Models and Schemas](#4.2), [Search and Retrieval System](#4.3), [Multi-Provider Plugin Architecture](#4.4), [Database Abstraction Layer](#4.5). For the step-by-step episode processing pipeline, see [Data Processing Pipeline](#5).

---

## Architecture Overview

Graphiti follows a three-tier architecture where user-facing operations flow through the `Graphiti` orchestrator class [[graphiti_core/graphiti.py:137-151]](), which coordinates knowledge extraction pipelines, search operations, and community detection. All AI service calls and database operations are routed through pluggable provider interfaces, making the graph backend, LLM provider, and embedding service independently swappable.

**Three-Tier Architecture**

```mermaid
graph TB
    subgraph tier1["Tier 1: User Interface Layer"]
        Graphiti["Graphiti class<br/>(graphiti.py:137)"]
        NodeNamespace["NodeNamespace<br/>(namespaces.py:50)"]
        EdgeNamespace["EdgeNamespace<br/>(namespaces.py:50)"]
    end
    
    subgraph tier2["Tier 2: Service Orchestration"]
        GraphitiClients["GraphitiClients<br/>(graphiti_types.py:42)"]
        EpisodeProcessor["Episode Processing<br/>extract_nodes()<br/>extract_edges()<br/>(utils/maintenance/)"]
        SearchEngine["Search Engine<br/>search()<br/>(search/search.py:62)"]
        CommunityBuilder["Community Builder<br/>build_communities()<br/>(utils/maintenance/community_operations.py:87)"]
    end
    
    subgraph tier3["Tier 3: Pluggable Providers"]
        LLMClient["LLMClient<br/>OpenAIClient<br/>AnthropicClient<br/>GeminiClient<br/>GroqClient"]
        EmbedderClient["EmbedderClient<br/>OpenAIEmbedder<br/>VoyageAIEmbedder<br/>GeminiEmbedder"]
        CrossEncoderClient["CrossEncoderClient<br/>OpenAIRerankerClient<br/>GeminiRerankerClient"]
        GraphDriver["GraphDriver<br/>Neo4jDriver<br/>FalkorDriver<br/>KuzuDriver<br/>NeptuneDriver"]
    end
    
    Graphiti --> GraphitiClients
    Graphiti --> NodeNamespace
    Graphiti [[graphiti_core/graphiti.py:137]] --> EdgeNamespace
    
    GraphitiClients [[graphiti_core/graphiti_types.py:42]] --> LLMClient
    GraphitiClients --> EmbedderClient
    GraphitiClients --> CrossEncoderClient
    GraphitiClients --> GraphDriver
    
    EpisodeProcessor --> GraphitiClients
    SearchEngine [[graphiti_core/search/search.py:62]] --> GraphitiClients
    CommunityBuilder [[graphiti_core/utils/maintenance/community_operations.py:87]] --> GraphitiClients
    
    Graphiti --> EpisodeProcessor
    Graphiti --> SearchEngine
    Graphiti --> CommunityBuilder
```

Sources: [[graphiti_core/graphiti.py:137-246]](), [[graphiti_core/graphiti_types.py:42-42]](), [[graphiti_core/utils/maintenance/node_operations.py:70-77]](), [[graphiti_core/utils/maintenance/edge_operations.py:117-126]](), [[graphiti_core/utils/maintenance/community_operations.py:87-87]]()

---

## The `Graphiti` Orchestrator

`Graphiti` [[graphiti_core/graphiti.py:137]]() is the top-level class. Construction accepts direct connection credentials (for a default `Neo4jDriver`) or a pre-configured `GraphDriver` instance via `graph_driver` [[graphiti_core/graphiti.py:147]](). All service clients default to OpenAI-backed implementations if not provided [[graphiti_core/graphiti.py:166-174]]().

### Constructor Parameters

| Parameter | Type | Default | Purpose |
|---|---|---|---|
| `uri` | `str \| None` | — | Graph database URI (used when `graph_driver` is `None`) |
| `user` | `str \| None` | — | Database username |
| `password` | `str \| None` | — | Database password |
| `llm_client` | `LLMClient \| None` | `OpenAIClient()` | LLM for entity/edge extraction and deduplication |
| `embedder` | `EmbedderClient \| None` | `OpenAIEmbedder()` | Vector embedding service |
| `cross_encoder` | `CrossEncoderClient \| None` | `OpenAIRerankerClient()` | Reranker for search result scoring |
| `store_raw_episode_content` | `bool` | `True` | Whether to persist raw episode text in the graph |
| `graph_driver` | `GraphDriver \| None` | `Neo4jDriver(...)` | Inject a pre-configured driver directly |
| `max_coroutines` | `int \| None` | env `SEMAPHORE_LIMIT` | Concurrency cap for async operations |
| `tracer` | `Tracer \| None` | no-op | OpenTelemetry tracer instance |
| `trace_span_prefix` | `str` | `'graphiti'` | Prefix applied to all trace span names |

Sources: [[graphiti_core/graphiti.py:138-186]](), [[graphiti_core/helpers.py:38-38]]()

### Key Public Methods

| Method | Returns | Description |
|---|---|---|
| `add_episode(...)` | `AddEpisodeResults` | Ingest one episode; extract, resolve, and persist entities and relationships |
| `add_episode_bulk(...)` | `AddBulkEpisodeResults` | Batch-ingest a list of `RawEpisode` objects with shared deduplication |
| `add_triplet(...)` | `AddTripletResults` | Directly add a relationship between two nodes with attribute merging |
| `search(...)` | `SearchResults` | Hybrid search returning edges, nodes, episodes, and communities |
| `retrieve_episodes(...)` | `list[EpisodicNode]` | Fetch the `n` most recent episodes relative to a reference time |
| `build_indices_and_constraints()` | `None` | Create database indexes and constraints (run once during setup) |
| `close()` | `None` | Gracefully close the underlying graph driver connection |

Sources: [[graphiti_core/graphiti.py:114-136]](), [[graphiti_core/graphiti.py:311-342]](), [[graphiti_core/graphiti.py:393-426]](), [[graphiti_core/graphiti.py:735-786]](), [[graphiti_core/graphiti.py:788-806]]()

### `GraphitiClients` Container

`GraphitiClients` [[graphiti_core/graphiti_types.py:42]]() is a dataclass that bundles the service clients into a single object passed to all internal pipeline functions. This eliminates redundant parameter passing through the call stack.

```python
# Created in Graphiti.__init__
self.clients = GraphitiClients(
    driver=self.driver,           # GraphDriver instance
    llm_client=self.llm_client,   # LLMClient instance
    embedder=self.embedder,       # EmbedderClient instance
    cross_encoder=self.cross_encoder,  # CrossEncoderClient instance
    tracer=self.tracer,           # Tracer instance
)
```

Functions consuming `GraphitiClients`:
- `extract_nodes(clients, ...)` - [[graphiti_core/utils/maintenance/node_operations.py:70-71]]()
- `resolve_extracted_nodes(clients, ...)` - [[graphiti_core/utils/maintenance/node_operations.py:104]]()
- `extract_edges(clients, ...)` - [[graphiti_core/utils/maintenance/edge_operations.py:117-118]]()
- `resolve_extracted_edges(clients, ...)` - [[graphiti_core/utils/maintenance/edge_operations.py:14-15]]()
- `search(clients, ...)` - [[graphiti_core/search/search.py:62]]()

Sources: [[graphiti_core/graphiti.py:232-238]](), [[graphiti_core/graphiti_types.py:42-42]]()

---

## Pluggable Provider System

All service interfaces are defined as abstract base classes. Concrete implementations are injected at `Graphiti` construction time, enabling independent swapping of providers.

**Provider Interface Mapping**

```mermaid
graph LR
    subgraph interfaces["Abstract Interfaces"]
        LLMClient["LLMClient<br/>(llm_client.py:49)"]
        EmbedderClient["EmbedderClient<br/>(embedder/client.py)"]
        CrossEncoderClient["CrossEncoderClient<br/>(cross_encoder/client.py)"]
        GraphDriver["GraphDriver<br/>(driver/driver.py:90)"]
    end
    
    subgraph llm_impls["LLM Implementations"]
        OpenAIClient["OpenAIClient<br/>(llm_client.py:49)"]
        AnthropicClient["AnthropicClient"]
        GeminiClient["GeminiClient"]
        GroqClient["GroqClient"]
    end
    
    subgraph emb_impls["Embedder Implementations"]
        OpenAIEmbedder["OpenAIEmbedder<br/>(embedder/__init__.py)"]
        VoyageAIEmbedder["VoyageAIEmbedder"]
        GeminiEmbedder["GeminiEmbedder"]
    end
    
    subgraph db_impls["Database Implementations"]
        Neo4jDriver["Neo4jDriver<br/>(driver/neo4j_driver.py:60)"]
        FalkorDriver["FalkorDriver<br/>(driver/falkordb_driver.py:125)"]
        KuzuDriver["KuzuDriver"]
        NeptuneDriver["NeptuneDriver"]
    end
    
    LLMClient -.->|implements| OpenAIClient
    LLMClient -.->|implements| AnthropicClient
    LLMClient -.->|implements| GeminiClient
    LLMClient -.->|implements| GroqClient
    
    EmbedderClient -.->|implements| OpenAIEmbedder
    EmbedderClient -.->|implements| VoyageAIEmbedder
    EmbedderClient -.->|implements| GeminiEmbedder
    
    GraphDriver -.->|implements| Neo4jDriver
    GraphDriver -.->|implements| FalkorDriver
    GraphDriver -.->|implements| KuzuDriver
    GraphDriver -.->|implements| NeptuneDriver
```

| Role | Abstract Base Class | Default Implementation | File Path |
|---|---|---|---|
| LLM inference | `LLMClient` | `OpenAIClient` | [[graphiti_core/llm_client/__init__.py]]() |
| Vector embedding | `EmbedderClient` | `OpenAIEmbedder` | [[graphiti_core/embedder/__init__.py]]() |
| Search reranking | `CrossEncoderClient` | `OpenAIRerankerClient` | [[graphiti_core/cross_encoder/openai_reranker_client.py]]() |
| Graph database | `GraphDriver` | `Neo4jDriver` | [[graphiti_core/driver/neo4j_driver.py:60]]() |

Sources: [[graphiti_core/graphiti.py:203-238]](), [[graphiti_core/driver/driver.py:59-64]](), [[graphiti_core/driver/driver.py:90-96]]()

---

## Database Abstraction Layer

The graph database layer uses a three-tier architecture to support multiple backends like Neo4j, FalkorDB, and Neptune.

**GraphDriver Architecture**

```mermaid
graph TD
    subgraph tier1 ["Tier 1: Core ABC (driver/driver.py)"]
        GraphDriver["GraphDriver (ABC)<br/>(driver.py:90)"]
        GraphProvider["GraphProvider (Enum):<br/>NEO4J, FALKORDB, KUZU, NEPTUNE<br/>(driver.py:59)"]
        GraphDriverSession["GraphDriverSession (ABC)<br/>(driver.py:66)"]
        QueryExecutor["QueryExecutor (Protocol)<br/>(driver/query_executor.py)"]
    end

    subgraph tier2 ["Tier 2: Operations ABCs (driver/operations/)"]
        NodeOps["EntityNodeOperations<br/>EpisodeNodeOperations<br/>CommunityNodeOperations<br/>SagaNodeOperations"]
        EdgeOps["EntityEdgeOperations<br/>EpisodicEdgeOperations<br/>CommunityEdgeOperations<br/>HasEpisodeEdgeOperations<br/>NextEpisodeEdgeOperations"]
        SvcOps["SearchOperations<br/>GraphMaintenanceOperations"]
    end

    subgraph tier3 ["Tier 3: Concrete Drivers"]
        Neo4jDriver["Neo4jDriver<br/>(neo4j_driver.py:60)"]
        FalkorDriver["FalkorDriver<br/>(falkordb_driver.py:125)"]
        KuzuDriver["KuzuDriver"]
        NeptuneDriver["NeptuneDriver"]
    end

    GraphDriver --> Neo4jDriver
    GraphDriver --> FalkorDriver
    GraphDriver --> KuzuDriver
    GraphDriver --> NeptuneDriver
    Neo4jDriver --> |"exposes via @property"| tier2
    FalkorDriver --> |"exposes via @property"| tier2
```

### Operations Interfaces

Each concrete driver instantiates operations classes in `__init__` and exposes them as `@property` accessors. For example, `Neo4jDriver` instantiates `Neo4jEntityNodeOperations` and others [[graphiti_core/driver/neo4j_driver.py:79-89]]() and exposes them through properties like `entity_node_ops` [[graphiti_core/driver/neo4j_driver.py:105-106]]().

| Category | ABCs |
|---|---|
| Node operations | `EntityNodeOperations`, `EpisodeNodeOperations`, `CommunityNodeOperations`, `SagaNodeOperations` |
| Edge operations | `EntityEdgeOperations`, `EpisodicEdgeOperations`, `CommunityEdgeOperations`, `HasEpisodeEdgeOperations`, `NextEpisodeEdgeOperations` |
| Search & maintenance | `SearchOperations`, `GraphMaintenanceOperations` |

Sources: [[graphiti_core/driver/driver.py:59-212]](), [[graphiti_core/driver/neo4j_driver.py:60-150]](), [[graphiti_core/driver/falkordb_driver.py:125-200]]()

---

## Episode Ingestion Data Flow

The `add_episode` method [[graphiti_core/graphiti.py:788]]() orchestrates a multi-phase pipeline from raw text to structured graph data.

**Episode Processing Pipeline with Function Calls**

```mermaid
flowchart TD
    A["Graphiti.add_episode()<br/>(graphiti.py:788)"] --> B["validate_entity_types()<br/>validate_excluded_entity_types()<br/>(helpers.py:189)"]
    B --> C["resolve group_id<br/>clone driver if needed<br/>(graphiti.py:881)"]
    
    C --> D["Phase 1: Context Retrieval"]
    D --> E["retrieve_episodes()<br/>(utils/maintenance/graph_data_operations.py:99)"]
    E --> F["create EpisodicNode<br/>(nodes.py:55)"]
    
    F --> G["Phase 2: Node Extraction & Resolution"]
    G --> H["extract_nodes()<br/>(utils/maintenance/node_operations.py:70)"]
    H --> I["resolve_extracted_nodes()<br/>(utils/maintenance/node_operations.py:104)"]
    
    I --> J["Phase 3: Edge Extraction & Resolution"]
    J --> K["extract_edges()<br/>(utils/maintenance/edge_operations.py:117)"]
    K --> L["resolve_edge_pointers()<br/>(utils/bulk_utils.py:82)"]
    L --> M["resolve_extracted_edges()<br/>(utils/maintenance/edge_operations.py:14)"]
    
    M --> N["Phase 4: Attribute Enrichment"]
    N --> O["extract_attributes_from_nodes()<br/>(utils/maintenance/node_operations.py:102)"]
    
    O --> P["Phase 5: Persistence"]
    P --> Q["build_episodic_edges()<br/>(utils/maintenance/edge_operations.py:52)"]
    Q --> R["add_nodes_and_edges_bulk()<br/>(utils/bulk_utils.py:128)"]
    
    R --> S{"saga provided?"}
    S -->|yes| T["_get_or_create_saga()<br/>save HasEpisodeEdge<br/>save NextEpisodeEdge<br/>(graphiti.py:343)"]
    S -->|no| U{"update_communities?"}
    T --> U
    U -->|yes| V["update_community()<br/>(utils/maintenance/community_operations.py:89)"]
    U -->|no| W["return AddEpisodeResults<br/>(graphiti.py:114)"]
    V --> W
```

Sources: [[graphiti_core/graphiti.py:788-1000]](), [[graphiti_core/utils/maintenance/node_operations.py:70-150]](), [[graphiti_core/utils/maintenance/edge_operations.py:52-126]](), [[graphiti_core/utils/bulk_utils.py:128-149]]()

---

## Search Architecture

The `Graphiti.search()` method delegates to `search()` in `graphiti_core/search/search.py`, which executes concurrent search strategies and fuses results using reciprocal rank fusion (RRF) and other reranking methods.

**Hybrid Search Pipeline**

```mermaid
graph TB
    subgraph input["Search Input"]
        query["query: str"]
        config["SearchConfig<br/>(search/search.py:62)"]
        filters["SearchFilters<br/>(search/search_filters.py:69)"]
    end
    
    subgraph methods["Concurrent Search Methods"]
        bm25["fulltext_search()<br/>BM25 via DB indices"]
        vector["vector_search()<br/>Cosine similarity"]
        bfs["bfs_search()<br/>Graph traversal"]
    end
    
    subgraph fusion["Result Fusion"]
        rrf["reciprocal_rank_fusion()"]
        mmr["maximal_marginal_relevance()"]
    end
    
    subgraph rerank["Reranking Strategies"]
        cross_encoder["rerank_with_cross_encoder()<br/>LLM relevance scoring"]
        node_dist["node_distance_reranker()"]
    end
    
    subgraph output["Search Output"]
        SearchResults["SearchResults<br/>(search/search_config.py:63)"]
    end
    
    query --> bm25
    query --> vector
    query --> bfs
    
    bm25 --> rrf
    vector --> rrf
    bfs --> rrf
    
    rrf --> mmr
    mmr --> cross_encoder
    cross_encoder --> node_dist
    node_dist --> SearchResults
```

Sources: [[graphiti_core/search/search.py:62-62]](), [[graphiti_core/search/search_config.py:63-63]](), [[graphiti_core/search/search_filters.py:69-69]](), [[graphiti_core/search/search_config_recipes.py:64-68]]()

---

## Concurrency Model

All concurrent operations, including LLM extractions and database queries, are coordinated by `semaphore_gather` [[graphiti_core/helpers.py:123-133]](). This utility wraps `asyncio.gather` with an `asyncio.Semaphore` bounded by `SEMAPHORE_LIMIT` [[graphiti_core/helpers.py:38]]() or the `max_coroutines` constructor parameter [[graphiti_core/graphiti.py:180-182]]().

Sources: [[graphiti_core/helpers.py:123-133]](), [[graphiti_core/helpers.py:38-38]](), [[graphiti_core/graphiti.py:180-182]]()

---


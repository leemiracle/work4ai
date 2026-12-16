<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/podcast/podcast_runner.py](examples/podcast/podcast_runner.py)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [graphiti_core/driver/driver.py](graphiti_core/driver/driver.py)
- [graphiti_core/driver/falkordb/operations/search_ops.py](graphiti_core/driver/falkordb/operations/search_ops.py)
- [graphiti_core/driver/falkordb_driver.py](graphiti_core/driver/falkordb_driver.py)
- [graphiti_core/driver/neo4j_driver.py](graphiti_core/driver/neo4j_driver.py)
- [graphiti_core/edges.py](graphiti_core/edges.py)
- [graphiti_core/helpers.py](graphiti_core/helpers.py)
- [graphiti_core/nodes.py](graphiti_core/nodes.py)
- [graphiti_core/search/search.py](graphiti_core/search/search.py)
- [graphiti_core/search/search_filters.py](graphiti_core/search/search_filters.py)
- [graphiti_core/search/search_utils.py](graphiti_core/search/search_utils.py)
- [graphiti_core/utils/maintenance/community_operations.py](graphiti_core/utils/maintenance/community_operations.py)
- [graphiti_core/utils/maintenance/dedup_helpers.py](graphiti_core/utils/maintenance/dedup_helpers.py)
- [graphiti_core/utils/maintenance/graph_data_operations.py](graphiti_core/utils/maintenance/graph_data_operations.py)
- [pyproject.toml](pyproject.toml)
- [signatures/version1/cla.json](signatures/version1/cla.json)
- [tests/driver/test_falkordb_driver.py](tests/driver/test_falkordb_driver.py)
- [tests/test_graphiti_int.py](tests/test_graphiti_int.py)
- [tests/utils/search/test_search_security.py](tests/utils/search/test_search_security.py)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Graphiti framework. It serves as a technical reference for engineers to understand the mapping between high-level temporal graph concepts and their implementation in the code.

## Core Domain Concepts

### Episode
An **Episode** is the fundamental unit of ingestion in Graphiti. It represents a discrete event or piece of raw data (e.g., a chat message, a document chunk, or a JSON object) from which entities and relationships are extracted [README.md:67-71](). Every fact in the graph maintains provenance by linking back to the episode(s) that produced it [README.md:127-128]().

*   **Implementation**: Represented by the `EpisodicNode` class [graphiti_core/nodes.py:270-345]().
*   **Types**: Defined in the `EpisodeType` enum: `message`, `json`, `text`, and `fact_triple` [graphiti_core/nodes.py:54-78]().

### Context Graph
A **Context Graph** is a temporal knowledge graph that tracks how facts and entities evolve over time [README.md:42-44](). Unlike static knowledge graphs, it preserves historical states using a bi-temporal model, allowing users to query "what was true at time X" versus "what is true now" [README.md:125-126]().

### Bi-Temporal Model
Graphiti uses four specific timestamps to manage the lifecycle of facts and nodes:
1.  `created_at`: When the record was first written to the database [graphiti_core/nodes.py:98]().
2.  `valid_at`: When the fact became true in the real world [graphiti_core/nodes.py:284]().
3.  `invalid_at`: When a fact was superseded or became false [graphiti_core/edges.py:341]().
4.  `expired_at`: Used for data retention and TTL management.

## Node Types

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Entity Node** | `EntityNode` | Represents a real-world object like a Person, Organization, or Concept. Includes a name, summary, and embedding [graphiti_core/nodes.py:355-443](). |
| **Episodic Node** | `EpisodicNode` | Represents the source data/event. Acts as the anchor for provenance and temporal validity [graphiti_core/nodes.py:270-345](). |
| **Community Node** | `CommunityNode` | A high-level node representing a cluster of related entities, used for global summarization and hierarchical search [graphiti_core/nodes.py:446-521](). |
| **Saga Node** | `SagaNode` | A specialized node used to group a sequence of episodes into a narrative chain or session [graphiti_core/nodes.py:524-585](). |

**Sources:** [graphiti_core/nodes.py:270-585](), [README.md:77-83]()

## Edge Types

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Entity Edge** | `EntityEdge` | A relationship between two `EntityNodes` (e.g., "WORKS_AT"). Contains temporal validity and relationship facts [graphiti_core/edges.py:330-466](). |
| **Episodic Edge** | `EpisodicEdge` | A `MENTIONS` relationship connecting an `EpisodicNode` to an `EntityNode` [graphiti_core/edges.py:143-241](). |
| **Community Edge** | `CommunityEdge` | A `HAS_MEMBER` relationship connecting a `CommunityNode` to its constituent `EntityNodes` [graphiti_core/edges.py:244-327](). |
| **Has Episode** | `HasEpisodeEdge` | Connects a `SagaNode` to its constituent `EpisodicNodes` [graphiti_core/edges.py:541](). |
| **Next Episode** | `NextEpisodeEdge` | Creates a chronological link between episodes in a sequence [graphiti_core/edges.py:587](). |

**Sources:** [graphiti_core/edges.py:143-631]()

## Technical Terms & Jargon

### Group ID
A `group_id` is a string used to partition the graph into logical namespaces (e.g., one per user or one per organization). Most operations in Graphiti require a `group_id` to ensure data isolation [graphiti_core/helpers.py:136-159]().
*   **Implementation**: Validated via `validate_group_id` [graphiti_core/helpers.py:136-159]().
*   **Provider Specifics**: FalkorDB defaults to `_`, while others default to an empty string [graphiti_core/helpers.py:68-76]().

### Label Propagation
An algorithm used during community detection to cluster nodes based on their connection density. It iteratively assigns nodes to the community most frequent among their neighbors [graphiti_core/utils/maintenance/community_operations.py:93-138]().
*   **Function**: `label_propagation` in [graphiti_core/utils/maintenance/community_operations.py:93]().

### MMR (Maximal Marginal Relevance)
A reranking strategy used in search to balance query relevance with result diversity, preventing redundant information in the retrieved context [graphiti_core/search/search_utils.py:66]().
*   **Function**: `maximal_marginal_relevance` in [graphiti_core/search/search_utils.py:60]().

### Semaphore Gather
A utility function used throughout the codebase to run multiple coroutines concurrently while respecting a global concurrency limit (`SEMAPHORE_LIMIT`) to prevent overloading LLM APIs or databases [graphiti_core/helpers.py:123-133]().
*   **Implementation**: `semaphore_gather` in [graphiti_core/helpers.py:123-133]().

### RRF (Reciprocal Rank Fusion)
A hybrid search strategy that combines rankings from multiple search methods (e.g., fulltext and vector similarity) into a single unified result set [graphiti_core/search/search_utils.py:65]().
*   **Function**: `rrf` in [graphiti_core/search/search_utils.py:65]().

### Content Chunking
A strategy to handle large or entity-dense inputs by splitting them into smaller overlapping windows before extraction [graphiti_core/helpers.py:41-55]().
*   **Config**: Controlled by `CHUNK_TOKEN_SIZE`, `CHUNK_OVERLAP_TOKENS`, and `CHUNK_DENSITY_THRESHOLD` [graphiti_core/helpers.py:45-55]().

### Attribute Capping
A safety mechanism that truncates entity and edge attribute values to a maximum character length to prevent database bloat and context window overflow [graphiti_core/utils/maintenance/attribute_utils.py:28-40]().
*   **Function**: `apply_capped_attributes` in [graphiti_core/utils/maintenance/attribute_utils.py:45]().

### GraphitiClients
A container class that holds the various provider clients (LLM, Embedder, Driver, Cross-Encoder) required for Graphiti operations [graphiti_core/graphiti_types.py:1-40]().

## Natural Language to Code Entity Mapping

### Search and Retrieval Space
The following diagram maps search concepts to the specific code functions and classes that implement them.

"Search Concept to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Find information about X'"]
        B["'Rerank by diversity'"]
        C["'Filter by time'"]
    end

    subgraph "Code_Entity_Space"
        direction LR
        A1["search()"]
        A2["node_similarity_search()"]
        A3["edge_fulltext_search()"]
        
        B1["maximal_marginal_relevance()"]
        B2["rrf()"]
        
        C1["SearchFilters"]
        C2["node_search_filter_query_constructor()"]
    end

    A --> A1
    A1 --> A2
    A1 --> A3
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [graphiti_core/search/search.py:98-108](), [graphiti_core/search/search_utils.py:60-65](), [graphiti_core/search/search_filters.py:56-60]()

### Database Abstraction Space
The following diagram illustrates how high-level graph operations are translated into provider-specific drivers via the `GraphDriver` interface.

"Database Operation to Driver Mapping"
```mermaid
graph TD
    subgraph "Graphiti_Core"
        G["Graphiti"]
        D["GraphDriver"]
        GOI["GraphOperationsInterface"]
    end

    subgraph "Driver_Implementations"
        N["Neo4jDriver"]
        F["FalkorDriver"]
        K["KuzuDriver"]
        NP["NeptuneDriver"]
    end

    subgraph "Database_Entities"
        DB1[("Neo4j_DB")]
        DB2[("FalkorDB")]
        DB3[("Kuzu_DB")]
        DB4[("AWS_Neptune")]
    end

    G --> D
    D --> GOI
    D --> N
    D --> F
    D --> K
    D --> NP
    
    N --> DB1
    F --> DB2
    K --> DB3
    NP --> DB4
```
**Sources:** [graphiti_core/driver/driver.py:26-29](), [graphiti_core/driver/neo4j_driver.py:1](), [graphiti_core/driver/falkordb_driver.py:127-163](), [graphiti_core/driver/kuzu_driver.py:1](), [graphiti_core/driver/neptune_driver.py:1]()
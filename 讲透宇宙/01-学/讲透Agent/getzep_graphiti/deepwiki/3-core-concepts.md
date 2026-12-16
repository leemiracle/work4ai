<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [graphiti_core/edges.py](graphiti_core/edges.py)
- [graphiti_core/graphiti.py](graphiti_core/graphiti.py)
- [graphiti_core/nodes.py](graphiti_core/nodes.py)
- [graphiti_core/utils/bulk_utils.py](graphiti_core/utils/bulk_utils.py)
- [graphiti_core/utils/maintenance/community_operations.py](graphiti_core/utils/maintenance/community_operations.py)
- [graphiti_core/utils/maintenance/dedup_helpers.py](graphiti_core/utils/maintenance/dedup_helpers.py)
- [graphiti_core/utils/maintenance/edge_operations.py](graphiti_core/utils/maintenance/edge_operations.py)
- [graphiti_core/utils/maintenance/graph_data_operations.py](graphiti_core/utils/maintenance/graph_data_operations.py)
- [graphiti_core/utils/maintenance/node_operations.py](graphiti_core/utils/maintenance/node_operations.py)
- [signatures/version1/cla.json](signatures/version1/cla.json)
- [tests/utils/maintenance/test_edge_operations.py](tests/utils/maintenance/test_edge_operations.py)

</details>



## Purpose and Scope

This page introduces the fundamental architectural concepts and mental models that underpin Graphiti's design. It covers the three-layer knowledge graph architecture, the episode processing pipeline, temporal data modeling, and the distinction between episodic and entity data. Graphiti is designed as a temporal context graph framework for AI agents, tracking how facts change over time while maintaining provenance to source data [README.md:42-49]().

For implementation details about specific components:
- **Data model schemas and node/edge types**: See [Knowledge Graph Data Model](#3.1)
- **Bi-temporal timestamp handling**: See [Temporal Awareness and Bi-Temporal Model](#3.2)
- **LLM-based extraction process**: See [Entity and Relationship Extraction](#3.3)
- **Duplicate prevention strategies**: See [Deduplication and Resolution](#3.4)

For system architecture details about how these concepts are implemented, see [System Architecture](#4).

Sources: [README.md:42-74](), [graphiti_core/nodes.py:93-104]()

---

## The Three-Layer Knowledge Graph Architecture

Graphiti implements a three-layer graph architecture where each layer serves a distinct purpose in knowledge representation and retrieval.

### Layer Architecture

```mermaid
graph TB
    subgraph L1["Layer 1: Episodic Memory"]
        [EpisodicNode] -->|"EpisodicEdge<br/>:MENTIONS"| [EntityNode]
    end
    
    subgraph L2["Layer 2: Entity Knowledge"]
        [EntityNode] -->|"EntityEdge<br/>:RELATES_TO"| [EntityNode2]
    end
    
    subgraph L3["Layer 3: Community Clusters"]
        [CommunityNode] -->|"CommunityEdge<br/>:HAS_MEMBER"| [EntityNode]
    end
```

**Layer 1: Episodic Memory** - `EpisodicNode` instances store raw episode content with temporal context [graphiti_core/nodes.py:54-78](). `EpisodicEdge` relationships with relationship type `:MENTIONS` connect episodes to extracted entities [graphiti_core/edges.py:143-158]().

**Layer 2: Entity Knowledge** - `EntityNode` instances represent deduplicated entities with semantic embeddings. The `name` field stores the canonical entity name, while `labels` contains entity type classifications [graphiti_core/nodes.py:93-104](). `EntityEdge` relationships with type `:RELATES_TO` store natural language facts in the `fact` field, along with bi-temporal fields (`valid_at`, `invalid_at`, `expired_at`, `created_at`) [graphiti_core/edges.py:32-43]().

**Layer 3: Community Clusters** - `CommunityNode` instances group semantically related entities using the `label_propagation` algorithm [graphiti_core/utils/maintenance/community_operations.py:93-138](). Communities have generated names and summaries based on member entities [graphiti_core/utils/maintenance/community_operations.py:174-200](). `CommunityEdge` relationships with type `:HAS_MEMBER` indicate cluster membership [graphiti_core/edges.py:33-33]().

### Node and Edge Classes

| Class | Base Class | Database Label | Key Fields |
|-------|------------|----------------|------------|
| `EpisodicNode` | `Node` | `:Episodic` | `content`, `valid_at`, `source` |
| `EntityNode` | `Node` | `:Entity` | `name`, `summary`, `labels` |
| `CommunityNode` | `Node` | `:Community` | `name`, `summary` |
| `SagaNode` | `Node` | `:Saga` | `name`, `group_id` |
| `EpisodicEdge` | `Edge` | `:MENTIONS` | `source_node_uuid`, `target_node_uuid` |
| `EntityEdge` | `Edge` | `:RELATES_TO` | `fact`, `valid_at`, `invalid_at` |
| `CommunityEdge` | `Edge` | `:HAS_MEMBER` | `source_node_uuid`, `target_node_uuid` |

All node classes inherit from the abstract `Node` base class [graphiti_core/nodes.py:93-104](), which provides `uuid`, `name`, `group_id`, `labels`, and `created_at`. All edge classes inherit from `Edge` [graphiti_core/edges.py:49-58](), providing `uuid`, `group_id`, `source_node_uuid`, `target_node_uuid`, and `created_at`.

Sources: [graphiti_core/nodes.py:54-104](), [graphiti_core/edges.py:49-158](), [graphiti_core/utils/maintenance/community_operations.py:93-200]()

---

## Episode Types and Format-Specific Extraction

Graphiti processes different episode formats defined by the `EpisodeType` enum [graphiti_core/nodes.py:54-88]():

### EpisodeType Enumeration and Extraction Flow

```mermaid
graph TB
    ["graphiti_core.graphiti.Graphiti"] --> ["graphiti_core.nodes.EpisodeType"]
    
    ["graphiti_core.nodes.EpisodeType"] -->|"message"| ["graphiti_core.utils.maintenance.node_operations.extract_nodes"]
    ["graphiti_core.nodes.EpisodeType"] -->|"json"| ["graphiti_core.utils.maintenance.node_operations.extract_nodes"]
    ["graphiti_core.nodes.EpisodeType"] -->|"text"| ["graphiti_core.utils.maintenance.node_operations.extract_nodes"]
    ["graphiti_core.nodes.EpisodeType"] -->|"fact_triple"| ["graphiti_core.graphiti.Graphiti.add_triplets"]
    
    ["graphiti_core.utils.maintenance.node_operations.extract_nodes"] --> ["graphiti_core.llm_client.LLMClient.generate_response"]
```

### Episode Type Details

| Episode Type | Enum Value | Format | Special Handling |
|--------------|------------|--------|------------------|
| `message` | `'message'` | `"actor: content"` | Speaker identification and conversation context [graphiti_core/nodes.py:64-67]() |
| `json` | `'json'` | JSON string | Structured data traversal and object mapping [graphiti_core/nodes.py:68-69]() |
| `text` | `'text'` | Plain text | Narrative context and narrative flow [graphiti_core/nodes.py:70-71]() |
| `fact_triple` | `'fact_triple'` | Triplet format | Direct ingestion of pre-extracted facts [graphiti_core/nodes.py:77-77]() |

The `EpisodeType` is used to categorize input data and route it to specific extraction logic [graphiti_core/nodes.py:54-78]().

Sources: [graphiti_core/nodes.py:54-88](), [graphiti_core/utils/maintenance/node_operations.py:70-149]()

---

## Episode Processing Pipeline Overview

The pipeline transforms raw episodes into structured knowledge graph data through several stages.

### Pipeline Stages

```mermaid
flowchart TB
    ["graphiti_core.graphiti.Graphiti.add_episode"] --> ["graphiti_core.utils.maintenance.graph_data_operations.retrieve_episodes"]
    ["graphiti_core.utils.maintenance.graph_data_operations.retrieve_episodes"] --> ["graphiti_core.utils.maintenance.node_operations.extract_nodes"]
    ["graphiti_core.utils.maintenance.node_operations.extract_nodes"] --> ["graphiti_core.utils.maintenance.node_operations.resolve_extracted_nodes"]
    ["graphiti_core.utils.maintenance.node_operations.resolve_extracted_nodes"] --> ["graphiti_core.utils.maintenance.edge_operations.resolve_extracted_edges"]
    ["graphiti_core.utils.maintenance.edge_operations.resolve_extracted_edges"] --> ["graphiti_core.driver.driver.GraphDriver.execute_query"]
```

### Processing Phases

**Phase 1: Context Retrieval** - `retrieve_episodes()` fetches the last `EPISODE_WINDOW_LEN` (default 3) episodes relative to a `reference_time` to provide temporal context for extraction [graphiti_core/utils/maintenance/graph_data_operations.py:29-30](), [graphiti_core/utils/maintenance/graph_data_operations.py:67-100]().

**Phase 2: Node Resolution** - Entities are deduplicated using `resolve_extracted_nodes()`, which applies a multi-tier strategy: exact matches, fuzzy similarity, and LLM reasoning [graphiti_core/utils/maintenance/node_operations.py:104-104]().

**Phase 3: Edge Resolution and Contradictions** - Relationships are extracted and checked for contradictions using `resolve_extracted_edges()`. If a new fact contradicts an existing one, temporal invalidation is applied [graphiti_core/utils/maintenance/edge_operations.py:93-95]().

**Phase 4: Community Update** - Communities are updated using `build_communities()` which leverages `label_propagation` to cluster nodes based on their connections [graphiti_core/utils/maintenance/community_operations.py:86-87](), [graphiti_core/utils/maintenance/community_operations.py:93-138]().

Sources: [graphiti_core/utils/maintenance/graph_data_operations.py:29-100](), [graphiti_core/utils/maintenance/community_operations.py:93-138](), [graphiti_core/utils/maintenance/node_operations.py:104](), [graphiti_core/utils/maintenance/edge_operations.py:93-95]()

---

## Temporal Data Model

Graphiti implements a bi-temporal data model that tracks timestamps across two temporal dimensions: Event Time and System Time.

### Temporal Fields on EntityEdge

| Field | Dimension | Purpose |
|-------|-----------|---------|
| `valid_at` | Event time | When fact became true in the real world |
| `invalid_at` | Event time | When fact stopped being true in the real world |
| `created_at` | System time | When fact was ingested into the system |
| `expired_at` | System time | When fact was superseded by a contradiction |

**Event Time Dimension** - Tracks when facts are true in reality. `EpisodicNode` uses `valid_at` to mark the occurrence of an event [graphiti_core/nodes.py:98]().

**System Time Dimension** - Tracks when data was modified in the database. `created_at` is automatically set for all nodes and edges upon initialization [graphiti_core/nodes.py:98](), [graphiti_core/edges.py:54]().

Sources: [graphiti_core/nodes.py:98](), [graphiti_core/edges.py:54](), [graphiti_core/utils/datetime_utils.py:44-45]()

---

## Group Partitioning for Multi-Tenancy

All nodes and edges include a `group_id: str` field that partitions the graph, enabling multi-tenancy and data isolation.

### Group Isolation

```mermaid
graph TB
    [Graphiti_Core] --> [Node_group_id]
    [Node_group_id] --> [GraphDriver_execute_query]
    [GraphDriver_execute_query] --> [MATCH_WHERE_group_id]
```

Operations such as `delete_by_group_id` [graphiti_core/nodes.py:178-199]() and `get_by_group_ids` [graphiti_core/nodes.py:218-243]() use `group_id` to ensure data isolation. Community detection also runs independently per group, fetching clusters only for specified group IDs [graphiti_core/utils/maintenance/community_operations.py:30-53]().

Sources: [graphiti_core/nodes.py:96](), [graphiti_core/edges.py:51](), [graphiti_core/utils/maintenance/community_operations.py:30-53]()

---

## Relationship to Child Pages

- **[Knowledge Graph Data Model](#3.1)** - Detailed schemas for `EpisodicNode`, `EntityNode`, `CommunityNode`, `SagaNode`, and their respective edges.
- **[Temporal Awareness and Bi-Temporal Model](#3.2)** - Explanation of the four temporal dimensions and point-in-time query support.
- **[Entity and Relationship Extraction](#3.3)** - Details on how LLMs extract structured data from raw episodes.
- **[Deduplication and Resolution](#3.4)** - Three-tier strategy for resolving nodes and detecting edge contradictions.

---


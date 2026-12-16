<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 5 Data Processing Pipeline · fetched 2026-11-19 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphiti_core/edges.py](graphiti_core/edges.py)
- [graphiti_core/graphiti.py](graphiti_core/graphiti.py)
- [graphiti_core/nodes.py](graphiti_core/nodes.py)
- [graphiti_core/utils/bulk_utils.py](graphiti_core/utils/bulk_utils.py)
- [graphiti_core/utils/maintenance/community_operations.py](graphiti_core/utils/maintenance/community_operations.py)
- [graphiti_core/utils/maintenance/edge_operations.py](graphiti_core/utils/maintenance/edge_operations.py)
- [graphiti_core/utils/maintenance/graph_data_operations.py](graphiti_core/utils/maintenance/graph_data_operations.py)
- [graphiti_core/utils/maintenance/node_operations.py](graphiti_core/utils/maintenance/node_operations.py)
- [tests/utils/maintenance/test_edge_operations.py](tests/utils/maintenance/test_edge_operations.py)

</details>



This page documents the multi-phase pipeline that processes episodes through extraction, resolution, and persistence stages. For high-level architecture context, see [System Architecture](#4). For details on specific LLM prompts used during extraction, see [Prompt Library and Templates](#6.3).

## Overview

The data processing pipeline transforms raw episode content (messages, text, or JSON) into a structured knowledge graph through three primary phases:

1.  **Node Extraction and Resolution**: Extracts entities, deduplicates them against existing nodes using a three-tier strategy, and enriches them with attributes and summaries.
2.  **Edge Extraction and Resolution**: Extracts relationships between entities, handles temporal information, and resolves duplicates and contradictions with temporal invalidation.
3.  **Persistence**: Saves nodes, edges, and episodic metadata to the graph database in optimized batches.

The pipeline is implemented in two variants:
*   **Single episode processing** via `add_episode()` [graphiti_core/graphiti.py:788-1024](): Sequential processing with full context retrieval for high accuracy.
*   **Bulk episode processing** via `add_episode_bulk()` [graphiti_core/graphiti.py:1026-1198](): Optimized two-pass deduplication for high-throughput ingestion.

## Episode Processing Workflow

### Single Episode Flow

The `add_episode()` method orchestrates the complete pipeline:

**Figure 1: `add_episode` Logic Flow**
```mermaid
graph TB
    A["Graphiti.add_episode(name, content, reference_time)"]
    B["retrieve_episodes(reference_time, last_n=3)"]
    C["extract_nodes(episode, previous_episodes)"]
    D["resolve_extracted_nodes(extracted_nodes)"]
    E["extract_edges(episode, nodes)"]
    F["resolve_extracted_edges(extracted_edges)"]
    G["extract_attributes_from_nodes(nodes, new_edges)"]
    H["add_nodes_and_edges_bulk(episode, nodes, edges)"]
    I["update_community (optional)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Phase Breakdown**

| Phase | Operation | Function | LLM Calls |
| :--- | :--- | :--- | :--- |
| Context Retrieval | Fetch previous episodes | `retrieve_episodes()` [graphiti_core/utils/maintenance/graph_data_operations.py:67-168]() | 0 |
| Node Extraction | Extract entities from content | `extract_nodes()` [graphiti_core/utils/maintenance/node_operations.py:70-149]() | 1 |
| Node Resolution | Deduplicate against graph | `resolve_extracted_nodes()` [graphiti_core/utils/maintenance/node_operations.py:104]() | 0-N (only for unresolved) |
| Edge Extraction | Extract relationships | `extract_edges()` [graphiti_core/utils/maintenance/edge_operations.py:117-248]() | 1 |
| Edge Resolution | Deduplicate and detect contradictions | `resolve_extracted_edges()` [graphiti_core/utils/maintenance/edge_operations.py:251-314]() | 1 per edge |
| Attribute Extraction | Extract entity attributes | `extract_attributes_from_nodes()` [graphiti_core/utils/maintenance/node_operations.py:102]() | 1 per entity type |
| Summary Generation | Generate entity summaries | `_extract_entity_summaries_batch()` [graphiti_core/utils/maintenance/node_operations.py:63]() | 1 per batch (max 30 entities) |
| Persistence | Save to database | `add_nodes_and_edges_bulk()` [graphiti_core/utils/bulk_utils.py:128-149]() | 0 |

Sources: [graphiti_core/graphiti.py:788-1024](), [graphiti_core/utils/maintenance/graph_data_operations.py:67-168](), [graphiti_core/utils/maintenance/node_operations.py:70-149](), [graphiti_core/utils/maintenance/edge_operations.py:117-248]()

### Context Retrieval

Before processing a new episode, the system retrieves the `last_n` most recent episodes (default 3) relative to the `reference_time`. This context is used to disambiguate pronoun references and provide continuity for entity extraction [graphiti_core/utils/maintenance/graph_data_operations.py:29](), [graphiti_core/utils/maintenance/graph_data_operations.py:98]().

```python
# Context retrieval in Graphiti.add_episode
previous_episodes = await retrieve_episodes(
    self.driver,
    reference_time,
    last_n=EPISODE_WINDOW_LEN, # 3
    group_ids=[group_id],
)
```

Sources: [graphiti_core/graphiti.py:895-904](), [graphiti_core/utils/maintenance/graph_data_operations.py:29](), [graphiti_core/utils/maintenance/graph_data_operations.py:67-168]()

## Node Extraction and Resolution

Node extraction converts episode content into `EntityNode` objects through format-specific extraction, classification, and deduplication.

For details, see [Node Extraction and Resolution](#5.2).

### Format-Specific Extraction

The `extract_nodes()` function routes to different prompt templates based on `EpisodeType` [graphiti_core/utils/maintenance/node_operations.py:70-149]():

**Figure 2: Extraction Path by `EpisodeType`**
```mermaid
graph LR
    A["extract_nodes(episode, previous_episodes)"]
    B["EpisodeType.message"]
    C["EpisodeType.json"]
    D["EpisodeType.text"]
    E["extract_message prompt"]
    F["extract_json prompt"]
    G["extract_text prompt"]
    H["ExtractedEntities response"]
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
```

*   **Message Format**: Disambiguates pronouns using conversational context and extracts the speaker as the primary entity [graphiti_core/nodes.py:74]().
*   **JSON Format**: Extracts entities from hierarchical properties, excluding dates [graphiti_core/nodes.py:75]().
*   **Text Format**: Generic entity extraction from prose [graphiti_core/nodes.py:76]().

Sources: [graphiti_core/utils/maintenance/node_operations.py:70-149](), [graphiti_core/nodes.py:54-78]()

### Three-Tier Deduplication Strategy

Node resolution uses a cascading strategy to minimize expensive LLM calls:

1.  **Tier 1: Exact String Match**: Normalized lowercase name comparison via `_normalize_string_exact` [graphiti_core/utils/maintenance/dedup_helpers.py:50]().
2.  **Tier 2: Fuzzy Similarity**: Uses MinHash signatures and LSH banding to find candidates [graphiti_core/utils/maintenance/dedup_helpers.py:49](), [graphiti_core/utils/maintenance/node_operations.py:52]().
3.  **Tier 3: LLM Reasoning**: For unresolved nodes, the system compares extracted entities against candidates with full context using `NodeResolutions` schema [graphiti_core/utils/maintenance/node_operations.py:36]().

Sources: [graphiti_core/utils/maintenance/dedup_helpers.py:46-53](), [graphiti_core/utils/maintenance/node_operations.py:104]()

## Edge Extraction and Resolution

Edge extraction transforms entity relationships into `EntityEdge` objects with temporal semantics and contradiction detection.

For details, see [Edge Extraction and Resolution](#5.3).

### Relationship Extraction

The `extract_edges()` function calls the LLM with entity context and `reference_time` [graphiti_core/utils/maintenance/edge_operations.py:117-248]():

```python
# Context passed to LLM for edge extraction in extract_edges
latest_episode = max(episodes, key=lambda ep: ep.valid_at)
context = {
    'episode_content': concatenate_episodes(episodes),
    'nodes': [{'name': node.name, 'entity_types': node.labels} for node in nodes],
    'reference_time': latest_episode.valid_at.isoformat(),
}
```

The extraction process instructs the LLM to extract facts in `SCREAMING_SNAKE_CASE` and resolve relative time mentions using the `reference_time`.

Sources: [graphiti_core/utils/maintenance/edge_operations.py:117-248]()

### Edge Resolution and Contradiction

Edge resolution handles both duplicate detection and temporal contradictions [graphiti_core/utils/maintenance/edge_operations.py:251-314]():

1.  **Fast Path**: Deduplicates exact matches within the extracted batch [graphiti_core/utils/maintenance/edge_operations.py:317-360]().
2.  **LLM Resolution**: Identifies duplicates and contradictions from existing facts in the graph [graphiti_core/utils/maintenance/edge_operations.py:363-448]().
3.  **Temporal Invalidation**: If a new fact contradicts an existing one, the system updates the old edge's `invalid_at` and `expired_at` fields [graphiti_core/utils/maintenance/edge_operations.py:438-444]().

Sources: [graphiti_core/utils/maintenance/edge_operations.py:251-448]()

## Bulk Processing and Optimization

The `add_episode_bulk()` method processes multiple episodes using a two-pass deduplication strategy to handle intra-batch duplicates [graphiti_core/graphiti.py:1026-1198]().

For details, see [Bulk Operations and Optimization](#5.4).

### Two-Pass Node Deduplication

**Figure 3: `dedupe_nodes_bulk` Logic**
```mermaid
graph TB
    A["dedupe_nodes_bulk(extracted_nodes)"]
    B["Pass 1: resolve_extracted_nodes (parallel per episode)"]
    C["Collect per-episode uuid_maps and duplicates"]
    D["Pass 2: Build in-memory canonical pool"]
    E["Re-run similarity deduplication across pool"]
    F["Build compressed uuid_map"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

*   **Pass 1**: Resolves each episode's nodes against the graph independently [graphiti_core/graphiti.py:1108-1114]().
*   **Pass 2**: Compares resolved nodes against each other using in-memory similarity to find duplicates within the batch [graphiti_core/graphiti.py:1116-1120]().
*   **UUID Map Compression**: Uses a directed union-find with path compression via `_build_directed_uuid_map` to collapse transitive alias chains [graphiti_core/utils/bulk_utils.py:69-98]().

Sources: [graphiti_core/graphiti.py:1108-1120](), [graphiti_core/utils/bulk_utils.py:69-98]()

### Bulk Persistence

Persistence is handled via `add_nodes_and_edges_bulk()`. This function uses optimized database transactions and batch save queries to minimize round-trips [graphiti_core/utils/bulk_utils.py:128-149](). It prepares dictionaries for episodic nodes [graphiti_core/utils/bulk_utils.py:160-163](), entity nodes with embeddings [graphiti_core/utils/bulk_utils.py:167-189](), and entity edges with embeddings [graphiti_core/utils/bulk_utils.py:192-214]().

Sources: [graphiti_core/utils/bulk_utils.py:128-149](), [graphiti_core/utils/bulk_utils.py:35-42]()

---


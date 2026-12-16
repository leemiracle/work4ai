<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Entity Resolution and Deduplication · fetched 2026-11-22 -->

# Entity Resolution and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.test.yml](docker-compose.test.yml)
- [examples/entity_resolution.py](examples/entity_resolution.py)
- [src/neo4j_agent_memory/cli/main.py](src/neo4j_agent_memory/cli/main.py)
- [src/neo4j_agent_memory/extraction/__init__.py](src/neo4j_agent_memory/extraction/__init__.py)
- [src/neo4j_agent_memory/extraction/gliner_extractor.py](src/neo4j_agent_memory/extraction/gliner_extractor.py)
- [src/neo4j_agent_memory/extraction/pipeline.py](src/neo4j_agent_memory/extraction/pipeline.py)
- [src/neo4j_agent_memory/extraction/streaming.py](src/neo4j_agent_memory/extraction/streaming.py)
- [src/neo4j_agent_memory/graph/query_builder.py](src/neo4j_agent_memory/graph/query_builder.py)
- [src/neo4j_agent_memory/memory/long_term.py](src/neo4j_agent_memory/memory/long_term.py)
- [src/neo4j_agent_memory/observability/base.py](src/neo4j_agent_memory/observability/base.py)
- [tests/integration/test_long_term_memory.py](tests/integration/test_long_term_memory.py)
- [tests/integration/test_poleo_integration.py](tests/integration/test_poleo_integration.py)
- [tests/unit/mcp/test_mcp_cli.py](tests/unit/mcp/test_mcp_cli.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)
- [tests/unit/test_entity_deduplication.py](tests/unit/test_entity_deduplication.py)
- [tests/unit/test_glirel_extractor.py](tests/unit/test_glirel_extractor.py)
- [tests/unit/test_poleo_schema.py](tests/unit/test_poleo_schema.py)
- [tests/unit/test_query_builder.py](tests/unit/test_query_builder.py)

</details>



**Purpose**: This page documents the entity deduplication system that automatically detects and handles duplicate entities during ingestion. It covers the three-threshold strategy, configuration options, match types, and duplicate management workflows.

**Scope**: This page focuses on the deduplication logic that runs when entities are added to long-term memory. For information about the entity extraction pipeline that produces entities, see [Multi-Stage Extraction Pipeline](#3.3.1). For information about enriching entities with external data, see [Entity Enrichment and Geocoding](#3.3.3).

---

## Overview

The deduplication system prevents duplicate entities from cluttering the knowledge graph by identifying potential matches during entity ingestion. When adding an entity, the system compares it against existing entities using embedding similarity and optional fuzzy string matching. Based on configurable thresholds, entities are either:

1. **Auto-merged** (high similarity ≥ 0.95): The new name is added as an alias to the existing entity.
2. **Flagged for review** (medium similarity ≥ 0.85): A `SAME_AS` relationship is created for manual review.
3. **Created as new** (low similarity < 0.85): Treated as a distinct entity.

This approach balances automation with human oversight, automatically handling clear duplicates while flagging ambiguous cases.

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-62](), [src/neo4j_agent_memory/memory/long_term.py:65-83]()

---

## Deduplication Configuration

### DeduplicationConfig

The `DeduplicationConfig` dataclass in `src/neo4j_agent_memory/memory/long_term.py` controls all aspects of the deduplication process.

```python
@dataclass
class DeduplicationConfig:
    enabled: bool = True                    # Enable/disable deduplication
    auto_merge_threshold: float = 0.95     # Similarity for auto-merge
    flag_threshold: float = 0.85            # Similarity for flagging
    use_fuzzy_matching: bool = True        # Also check string similarity
    fuzzy_threshold: float = 0.9            # Fuzzy match threshold
    max_candidates: int = 10                # Max candidates to check
    match_same_type_only: bool = True      # Only match same entity type
```

**Key Configuration Options**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `enabled` | `True` | Master switch for deduplication |
| `auto_merge_threshold` | `0.95` | Minimum similarity (0-1) to automatically merge entities |
| `flag_threshold` | `0.85` | Minimum similarity to flag for review (must be ≤ `auto_merge_threshold`) |
| `use_fuzzy_matching` | `True` | Enable fuzzy string matching in addition to embeddings |
| `fuzzy_threshold` | `0.9` | Minimum fuzzy match ratio (0-1) |
| `max_candidates` | `10` | Maximum number of existing entities to compare against |
| `match_same_type_only` | `True` | Restrict matches to entities of the same type (e.g., PERSON vs PERSON) |

The configuration is validated on initialization in `__post_init__` to ensure `auto_merge_threshold >= flag_threshold` and all values are in valid ranges [0, 1].

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-62]()

---

## The Three-Threshold Strategy

### Threshold Behavior

The system utilizes a tiered logic based on the calculated similarity score.

"Threshold Decision Logic"
```mermaid
graph TB
    NewEntity["New Entity<br/>(name, type, embedding)"]
    Search["Vector Similarity Search<br/>max_candidates=10"]
    CheckType{"match_same_type_only?"}
    FilterType["Filter to same type"]
    CalcSim["Calculate Similarity<br/>(embedding + fuzzy)"]
    
    ThresholdCheck{"Similarity Score"}
    AutoMerge["Auto-Merge<br/>(≥ 0.95)"]
    Flag["Flag for Review<br/>(0.85-0.95)"]
    CreateNew["Create New Entity<br/>(< 0.85)"]
    
    AddAlias["Add name as alias<br/>to existing entity"]
    CreateSameAs["CREATE SAME_AS<br/>relationship"]
    CreateEntity["CREATE Entity node"]
    
    ReturnExisting["Return existing entity"]
    ReturnNew["Return new entity"]
    
    NewEntity --> Search
    Search --> CheckType
    CheckType -->|Yes| FilterType
    CheckType -->|No| CalcSim
    FilterType --> CalcSim
    CalcSim --> ThresholdCheck
    
    ThresholdCheck -->|"≥ 0.95"| AutoMerge
    ThresholdCheck -->|"0.85-0.95"| Flag
    ThresholdCheck -->|"< 0.85"| CreateNew
    
    AutoMerge --> AddAlias
    AddAlias --> ReturnExisting
    
    Flag --> CreateEntity
    CreateEntity --> CreateSameAs
    CreateSameAs --> ReturnNew
    
    CreateNew --> CreateEntity
    CreateEntity --> ReturnNew
```

1. **Auto-Merge (≥ 0.95)**: 
   - High confidence that entities are the same.
   - New name added as alias to existing entity.
   - Existing entity returned; no new node created.

2. **Flag for Review (0.85-0.95)**:
   - Moderate confidence of duplication.
   - New entity created.
   - `SAME_AS` relationship with `status="pending"` created.

3. **Create New (< 0.85)**:
   - Low confidence, likely distinct entities.
   - New entity created without flagging.

Sources: [src/neo4j_agent_memory/memory/long_term.py:42-49](), [src/neo4j_agent_memory/memory/long_term.py:65-83]()

---

## Match Types

The deduplication system uses two complementary matching strategies to identify duplicates:

### Embedding Similarity
Uses vector embeddings to measure semantic similarity between entity names. This is the primary matching strategy.
**Implementation**: Vector similarity search via Neo4j vector indexes using cosine distance.

### Fuzzy String Matching
Uses string similarity to catch simple typos and variations that embeddings might miss. Examples: "Airbnb" vs "AirBnB".
**Configuration**: Controlled by `use_fuzzy_matching` and `fuzzy_threshold` in `DeduplicationConfig`.

### Combined Scoring
When both strategies are enabled, the system uses the maximum score from either method:
`final_score = max(embedding_similarity, fuzzy_score)`

Sources: [src/neo4j_agent_memory/memory/long_term.py:45-48](), [src/neo4j_agent_memory/memory/long_term.py:74-82]()

---

## The Deduplication Flow

### Entity Addition with Deduplication

"Natural Language to Code Mapping: Entity Ingestion"
```mermaid
graph TB
    AddEntity["LongTermMemory.add_entity()"]
    CheckConfig{"deduplication.enabled?"}
    GenEmbed["Embedder.embed(name)"]
    
    CheckDupes["LongTermMemory._check_for_duplicates()"]
    VectorSearch["CALL db.index.vector.queryNodes"]
    TypeFilter{"match_same_type_only?"}
    
    FindBest["Select highest scoring candidate"]
    DecisionThreshold{"DeduplicationResult.action"}
    
    AutoMergeAction["action = 'merged'"]
    FlagAction["action = 'flagged'"]
    NoneAction["action = 'none'"]
    
    AddAlias["_add_alias_to_entity()"]
    CreateNode["build_create_entity_query()"]
    CreateSameAsRel["CREATE SAME_AS"]
    
    AddEntity --> CheckConfig
    CheckConfig -->|Yes| GenEmbed
    GenEmbed --> CheckDupes
    
    CheckDupes --> VectorSearch
    VectorSearch --> TypeFilter
    TypeFilter --> FindBest
    
    FindBest --> DecisionThreshold
    DecisionThreshold -->|"≥ auto_merge"| AutoMergeAction
    DecisionThreshold -->|"≥ flag"| FlagAction
    DecisionThreshold -->|"< flag"| NoneAction
    
    AutoMergeAction --> AddAlias
    FlagAction --> CreateNode
    NoneAction --> CreateNode
    CreateNode -->|flagged| CreateSameAsRel
```

### Code Entity Mapping

| Natural Language Concept | Code Entity | Location |
|-------------------------|-------------|----------|
| Deduplication Configuration | `DeduplicationConfig` | [src/neo4j_agent_memory/memory/long_term.py:23-62]() |
| Deduplication Result | `DeduplicationResult` | [src/neo4j_agent_memory/memory/long_term.py:65-83]() |
| Duplicate Candidate | `DuplicateCandidate` | [src/neo4j_agent_memory/memory/long_term.py:86-106]() |
| Add Entity with Dedup | `LongTermMemory.add_entity()` | [src/neo4j_agent_memory/memory/long_term.py:15-16]() |
| Query Construction | `build_create_entity_query` | [src/neo4j_agent_memory/graph/query_builder.py:207-231]() |

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-106](), [src/neo4j_agent_memory/graph/query_builder.py:207-231]()

---

## SAME_AS Relationships

When entities are flagged for review, a `SAME_AS` relationship is created to track the potential duplicate.

### Relationship Schema

```cypher
(Entity {id: "uuid-1", name: "John Smith"})
-[:SAME_AS {
    confidence: 0.88,           // Similarity score
    match_type: "embedding",    // "embedding" | "fuzzy" | "both"
    status: "pending",          // "pending" | "confirmed" | "rejected"
    created_at: datetime()
}]->
(Entity {id: "uuid-2", name: "J. Smith"})
```

### Status Values

| Status | Meaning |
|--------|---------|
| `pending` | Initial state after flagging, awaiting manual review |
| `confirmed` | Human verified as duplicate; candidate for merging |
| `rejected` | Human verified as distinct |

Sources: [src/neo4j_agent_memory/memory/long_term.py:96-105]()

---

## Managing Duplicates

### Statistics and Monitoring

The `DeduplicationStats` dataclass provides aggregate statistics about the deduplication system.

| Field | Type | Description |
|-------|------|-------------|
| `total_entities` | `int` | Total number of entity nodes |
| `merged_entities` | `int` | Number of entities that were auto-merged |
| `same_as_relationships` | `int` | Total count of `SAME_AS` relationships |
| `pending_reviews` | `int` | Count of `SAME_AS` relationships with `status="pending"` |

Sources: [src/neo4j_agent_memory/memory/long_term.py:109-123]()

---

## Best Practices

1. **Threshold Tuning**: Start with default thresholds (0.95/0.85) and adjust based on the merge rate observed in `DeduplicationStats`.
2. **Entity Type Strategy**: Keep `match_same_type_only=True` (default) to prevent semantic collisions (e.g., "Apple" the company vs "Apple" the fruit).
3. **PascalCase Normalization**: The system automatically converts entity labels to PascalCase via `to_pascal_case` in the query builder to maintain Neo4j naming conventions.

Sources: [src/neo4j_agent_memory/graph/query_builder.py:76-104](), [src/neo4j_agent_memory/memory/long_term.py:48-48]()

---


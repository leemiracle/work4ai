<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Long-Term Memory · fetched 2026-11-22 -->

# Long-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/how-to/preferences.adoc](docs/modules/ROOT/pages/how-to/preferences.adoc)
- [docs/modules/ROOT/pages/reference/api/long-term.adoc](docs/modules/ROOT/pages/reference/api/long-term.adoc)
- [src/neo4j_agent_memory/graph/query_builder.py](src/neo4j_agent_memory/graph/query_builder.py)
- [src/neo4j_agent_memory/memory/long_term.py](src/neo4j_agent_memory/memory/long_term.py)
- [tests/integration/test_long_term_memory.py](tests/integration/test_long_term_memory.py)
- [tests/unit/test_glirel_extractor.py](tests/unit/test_glirel_extractor.py)
- [tests/unit/test_poleo_schema.py](tests/unit/test_poleo_schema.py)
- [tests/unit/test_query_builder.py](tests/unit/test_query_builder.py)

</details>



## Purpose and Scope

Long-Term Memory (`LongTermMemory`) stores persistent, declarative knowledge extracted from conversations and documents. It maintains entities, user preferences, factual statements, and relationships between entities as a knowledge graph in Neo4j. This enables agents to accumulate domain knowledge over time and personalize interactions based on learned preferences.

For conversation history and recent context, see [Short-Term Memory](#3.1.1). For tracking agent reasoning and decision patterns, see [Reasoning Memory](#3.1.3).

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1-323](), [src/neo4j_agent_memory/__init__.py:9-10]()

---

## Architecture Overview

The following diagram shows the main components of Long-Term Memory and how they interact with the Neo4j database:

```mermaid
graph TB
    LTM["LongTermMemory"]
    
    subgraph "Data Models"
        Entity["Entity<br/>POLE+O Model"]
        Preference["Preference<br/>Category-based"]
        Fact["Fact<br/>Triple"]
        Relationship["Relationship<br/>Typed Edge"]
    end
    
    subgraph "Services"
        Embedder["Embedder<br/>Semantic Search"]
        Extractor["EntityExtractor<br/>Multi-stage Pipeline"]
        Resolver["EntityResolver<br/>Deduplication"]
        Geocoder["Geocoder<br/>Location Coords"]
        Enrichment["EnrichmentService<br/>Wikipedia/Diffbot"]
    end
    
    subgraph "Neo4j Database"
        EntityNode[("(Entity) Nodes<br/>Dynamic Labels")]
        PrefNode[("(Preference) Nodes")]
        FactNode[("(Fact) Nodes")]
        RelEdge[("[:RELATED_TO] Edges")]
    end
    
    LTM --> Entity
    LTM --> Preference
    LTM --> Fact
    LTM --> Relationship
    
    LTM --> Embedder
    LTM --> Extractor
    LTM --> Resolver
    LTM --> Geocoder
    LTM --> Enrichment
    
    Entity --> EntityNode
    Preference --> PrefNode
    Fact --> FactNode
    Relationship --> RelEdge
    
    Resolver --> EntityNode
    Geocoder --> EntityNode
    Enrichment --> EntityNode
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:311-356](), [src/neo4j_agent_memory/__init__.py:109-116]()

---

## Data Models

### Entity Model

The `Entity` class represents a knowledge graph entity using the **POLE+O** data model (Person, Object, Location, Event, Organization). Each entity supports optional subtypes for finer classification.

```mermaid
classDiagram
    class Entity {
        +UUID id
        +str name
        +str canonical_name
        +str type
        +str subtype
        +str description
        +float confidence
        +list~str~ aliases
        +dict attributes
        +UUID source_id
        +list~float~ embedding
        +dict metadata
        +display_name() str
        +full_type() str
    }
    
    class EntityType {
        <<enumeration>>
        PERSON
        OBJECT
        LOCATION
        EVENT
        ORGANIZATION
    }
    
    Entity --> EntityType
```

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Original entity name as extracted |
| `canonical_name` | `str` | Resolved canonical form after deduplication |
| `type` | `str` | Base type (PERSON, OBJECT, LOCATION, EVENT, ORGANIZATION) |
| `subtype` | `str` | Optional subtype (e.g., VEHICLE for OBJECT, CITY for LOCATION) |
| `confidence` | `float` | Extraction/resolution confidence score (0.0-1.0) |
| `aliases` | `list[str]` | Alternative names from deduplication |
| `embedding` | `list[float]` | Semantic embedding vector for similarity search |

**Type String Format:**
- Simple: `"PERSON"`, `"LOCATION"`
- With subtype: `"OBJECT:VEHICLE"`, `"LOCATION:CITY"`

The `parse_entity_type()` function at [src/neo4j_agent_memory/memory/long_term.py:200-213]() handles parsing type strings into `(type, subtype)` tuples.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:216-267]()

---

### Preference Model

The `Preference` class stores user preferences organized by category, enabling personalization of agent responses.

```mermaid
classDiagram
    class Preference {
        +UUID id
        +str category
        +str preference
        +str context
        +float confidence
        +list~UUID~ linked_entities
        +list~float~ embedding
        +dict metadata
    }
```

**Example Preferences:**

| Category | Preference | Context |
|----------|------------|---------|
| `"food"` | `"Vegetarian, prefers Mediterranean"` | `"general"` |
| `"communication"` | `"Likes concise responses"` | `"chat interactions"` |
| `"location"` | `"Lives in San Francisco"` | `null` |

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:284-292]()

---

### Fact Model

The `Fact` class represents declarative knowledge as subject-predicate-object triples with temporal validity bounds.

```mermaid
classDiagram
    class Fact {
        +UUID id
        +str subject
        +str predicate
        +str object
        +float confidence
        +UUID source_id
        +datetime valid_from
        +datetime valid_until
        +list~float~ embedding
        +dict metadata
        +as_triple() tuple~str~
    }
```

**Example Facts:**

```python
fact = Fact(
    subject="Neo4j",
    predicate="is_type_of",
    object="graph database",
    confidence=1.0,
    valid_from=datetime(2010, 1, 1)
)
```

Facts enable temporal reasoning by tracking when knowledge is valid through `valid_from` and `valid_until` fields.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:294-308]()

---

### Relationship Model

The `Relationship` class connects entities with typed, temporal edges in the knowledge graph.

```mermaid
classDiagram
    class Relationship {
        +UUID id
        +UUID source_id
        +UUID target_id
        +str type
        +str description
        +float confidence
        +datetime valid_from
        +datetime valid_until
        +dict attributes
        +dict metadata
    }
```

**Example Relationships:**

```
(Entity:PERSON "Alice") -[WORKS_AT {valid_from: 2020-01-01}]-> (Entity:ORGANIZATION "Acme Corp")
(Entity:PERSON "Alice") -[KNOWS {confidence: 0.9}]-> (Entity:PERSON "Bob")
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:269-282]()

---

## POLE+O Entity Classification

The POLE+O model (Person, Object, Location, Event, Organization) is a standard adapted for knowledge graph construction. It provides a consistent taxonomy while allowing flexible subtypes.

```mermaid
graph TB
    POLEO["POLE+O Model"]
    
    P["PERSON<br/>Individuals, Personas"]
    O["OBJECT<br/>Physical/Digital Items"]
    L["LOCATION<br/>Geographic Places"]
    E["EVENT<br/>Incidents, Occurrences"]
    ORG["ORGANIZATION<br/>Companies, Groups"]
    
    POLEO --> P
    POLEO --> O
    POLEO --> L
    POLEO --> E
    POLEO --> ORG
    
    P --> P1["INDIVIDUAL, ALIAS, PERSONA"]
    O --> O1["VEHICLE, DOCUMENT,<br/>PHONE, SOFTWARE"]
    L --> L1["CITY, COUNTRY,<br/>ADDRESS, LANDMARK"]
    E --> E1["MEETING, TRANSACTION,<br/>INCIDENT, CRIME"]
    ORG --> ORG1["COMPANY, NONPROFIT,<br/>GOVERNMENT, GROUP"]
```

**Type Validation and Sanitization:**

The system uses `query_builder.py` to ensure labels are safe for Cypher injection and follow Neo4j conventions.

1. **Normalization:** `validate_entity_type` converts strings to PascalCase labels (e.g., `"PERSON"` -> `"Person"`) [src/neo4j_agent_memory/graph/query_builder.py:162-176]().
2. **Subtype Validation:** `validate_subtype` checks if a subtype is valid for a given POLE+O type (e.g., `"VEHICLE"` is valid for `"OBJECT"`) [src/neo4j_agent_memory/graph/query_builder.py:177-206]().
3. **Label Sanitization:** `sanitize_label` uses `VALID_LABEL_PATTERN` to ensure labels start with a letter and contain only alphanumeric characters/underscores [src/neo4j_agent_memory/graph/query_builder.py:107-133]().

**Dynamic Label Creation:**

When an entity is stored, `build_create_entity_query` constructs a Cypher query with dynamic labels:
- `PERSON` entity gets label `:Person`
- `OBJECT:VEHICLE` entity gets labels `:Object:Vehicle`

**Sources:** [src/neo4j_agent_memory/graph/query_builder.py:16-69](), [src/neo4j_agent_memory/graph/query_builder.py:76-133](), [src/neo4j_agent_memory/graph/query_builder.py:245-283]()

---

## Entity Storage and Management

### Adding Entities

The `add_entity()` method provides comprehensive entity creation with optional resolution, deduplication, geocoding, and enrichment:

```mermaid
sequenceDiagram
    participant App
    participant LTM as LongTermMemory
    participant Resolver
    participant Dedup as _check_for_duplicates
    participant Geocoder
    participant Neo4j
    participant Queue as EnrichmentQueue
    
    App->>LTM: add_entity("San Francisco", "LOCATION:CITY")
    
    LTM->>LTM: Validate and parse type
    
    alt resolve=True
        LTM->>Resolver: resolve("San Francisco", existing)
        Resolver-->>LTM: canonical_name, confidence
    end
    
    LTM->>LTM: Generate embedding
    
    alt deduplicate=True
        LTM->>Dedup: _check_for_duplicates()
        Dedup-->>Neo4j: Vector similarity search
        Neo4j-->>Dedup: Potential matches
        alt similarity >= auto_merge_threshold
            Dedup-->>LTM: auto-merge with existing
            LTM-->>App: Return existing entity
        else similarity >= flag_threshold
            Dedup-->>Neo4j: Create SAME_AS relationship
        end
    end
    
    alt type=LOCATION and geocode=True
        LTM->>Geocoder: geocode("San Francisco")
        Geocoder-->>LTM: (lat, lng)
        LTM->>LTM: Create Neo4j Point
    end
    
    LTM->>Neo4j: build_create_entity_query()
    
    alt enrich=True
        LTM->>Queue: Enqueue for background enrichment
    end
    
    LTM-->>App: Return Entity + DeduplicationResult
```

**Method Signature:**

```python
async def add_entity(
    self,
    name: str,
    entity_type: EntityType | str,
    *,
    subtype: str | None = None,
    description: str | None = None,
    aliases: list[str] | None = None,
    attributes: dict[str, Any] | None = None,
    resolve: bool = True,
    generate_embedding: bool = True,
    deduplicate: bool = True,
    geocode: bool = True,
    enrich: bool = True,
    coordinates: tuple[float, float] | None = None,
    metadata: dict[str, Any] | None = None,
) -> tuple[Entity, DeduplicationResult]
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:376-553]()

---

### Entity Resolution and Deduplication

The deduplication system uses a three-threshold strategy to handle duplicate entities automatically:

#### Deduplication Configuration

```python
@dataclass
class DeduplicationConfig:
    enabled: bool = True
    auto_merge_threshold: float = 0.95  # Auto-merge if similarity >= 0.95
    flag_threshold: float = 0.85        # Flag for review if >= 0.85
    use_fuzzy_matching: bool = True
    fuzzy_threshold: float = 0.9
    max_candidates: int = 10
    match_same_type_only: bool = True
```

#### Three-Threshold Strategy

```mermaid
graph LR
    NewEntity["New Entity<br/>'Tesla Model S'"]
    
    VectorSearch["Vector<br/>Similarity<br/>Search"]
    
    Decision{"Similarity<br/>Score?"}
    
    AutoMerge["Auto-Merge<br/>≥ 0.95<br/>Add as alias"]
    FlagReview["Flag for Review<br/>≥ 0.85<br/>Create SAME_AS<br/>status=pending"]
    CreateNew["Create New<br/>< 0.85<br/>Distinct entity"]
    
    NewEntity --> VectorSearch
    VectorSearch --> Decision
    Decision -->|">= 0.95"| AutoMerge
    Decision -->|">= 0.85"| FlagReview
    Decision -->|"< 0.85"| CreateNew
```

**Deduplication Result:**

The `DeduplicationResult` [src/neo4j_agent_memory/memory/long_term.py:64-83]() tracks the action taken: `none`, `merged`, or `flagged`.

**Implementation:**

The `_check_for_duplicates()` method at [src/neo4j_agent_memory/memory/long_term.py:832-932]() performs:

1. **Vector similarity search** using embeddings (cosine similarity).
2. **Optional fuzzy string matching** using RapidFuzz for name variations.
3. **Auto-merge** for high-confidence matches:
   - Returns existing entity.
   - Adds new name as alias via `_add_alias_to_entity()` [src/neo4j_agent_memory/memory/long_term.py:1123-1138]().
4. **Flag for review** for medium-confidence matches:
   - Creates `SAME_AS` relationship with `status: "pending"`.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:22-107](), [src/neo4j_agent_memory/memory/long_term.py:832-932]()

---

### Entity Enrichment

The enrichment system adds external knowledge from Wikipedia and Diffbot asynchronously.

**Background Service:**

The `BackgroundEnrichmentService` runs as an asyncio task, processing a queue of entity IDs with rate limiting [src/neo4j_agent_memory/memory/long_term.py:1140-1219]().

**Manual Enrichment:**

For batch enrichment of existing entities:

```python
# Enrich all unenriched entities
stats = await client.long_term.enrich_unenriched_entities(
    batch_size=10,
    rate_limit=0.5
)
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1140-1219]()

---

### Geocoding for Locations

Location entities can be automatically geocoded to add latitude/longitude coordinates as Neo4j `Point` properties.

**Usage:**

```python
# Automatic geocoding on entity creation
entity, _ = await client.long_term.add_entity(
    name="Golden Gate Bridge",
    entity_type="LOCATION",
    geocode=True
)
```

**Spatial Queries:**

The `search_locations_near` method [src/neo4j_agent_memory/memory/long_term.py:1366-1394]() enables finding entities within a specific radius using Neo4j's `point.distance` function.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1366-1394](), [src/neo4j_agent_memory/graph/queries.py]()

---

## Preference Management

Preferences enable personalization by tracking user likes, dislikes, and behavioral patterns.

### Adding Preferences

```python
async def add_preference(
    self,
    category: str,
    preference: str,
    *,
    context: str | None = None,
    confidence: float = 1.0,
    linked_entities: list[UUID] | None = None,
    generate_embedding: bool = True,
    metadata: dict[str, Any] | None = None,
) -> Preference
```

### Extracting Preferences

The `extract_and_store_preferences()` method [src/neo4j_agent_memory/memory/long_term.py:682-749]() uses an LLM to detect preferences in text and store them in the graph.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:555-749]()

---

## Fact Storage

Facts represent declarative knowledge as subject-predicate-object triples with temporal validity.

### Adding Facts

```python
async def add_fact(
    self,
    subject: str,
    predicate: str,
    object: str,
    *,
    confidence: float = 1.0,
    source_id: UUID | None = None,
    valid_from: datetime | None = None,
    valid_until: datetime | None = None,
    generate_embedding: bool = True,
    metadata: dict[str, Any] | None = None,
) -> Fact
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:751-830]()

---

## Search and Retrieval

Long-Term Memory supports multiple search strategies for retrieving relevant knowledge.

### Vector Similarity Search

The system uses `db.index.vector.queryNodes` to perform semantic search on entities, preferences, and facts [src/neo4j_agent_memory/memory/long_term.py:1221-1364]().

**Context Retrieval:**

The `get_context()` method [src/neo4j_agent_memory/memory/long_term.py:1440-1510]() provides a combined, formatted string of relevant entities, preferences, and facts for injection into LLM prompts.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1221-1364](), [src/neo4j_agent_memory/memory/long_term.py:1440-1510]()

---


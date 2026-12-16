<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Data Ingestion Pipeline · fetched 2026-11-22 -->

# Data Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/Makefile](examples/lennys-memory/Makefile)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/backend/uv.lock](examples/lennys-memory/backend/uv.lock)
- [examples/lennys-memory/frontend/src/components/chat/cards/index.ts](examples/lennys-memory/frontend/src/components/chat/cards/index.ts)
- [examples/lennys-memory/scripts/backfill_embeddings.py](examples/lennys-memory/scripts/backfill_embeddings.py)
- [examples/lennys-memory/scripts/backfill_relationships.py](examples/lennys-memory/scripts/backfill_relationships.py)
- [examples/lennys-memory/scripts/enrich_entities.py](examples/lennys-memory/scripts/enrich_entities.py)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)

</details>



## Purpose and Scope

This document describes the data ingestion pipeline for Lenny's Memory demo application, which loads 299 podcast transcript files into the Neo4j graph database through the `neo4j-agent-memory` library. The pipeline handles transcript parsing, batch message insertion, entity extraction, relationship extraction, and post-processing enrichment.

For information about the agent system that queries this data, see [Agent System and Tools](#4.2.1). For details on the API endpoints that expose this data, see [API Routes and SSE Streaming](#4.2.2).

## Pipeline Architecture

The ingestion pipeline consists of three main stages:

```mermaid
graph TB
    subgraph "Stage 1: Transcript Loading"
        TranscriptFiles["Transcript Files<br/>data/*.txt"]
        ParseTranscript["parse_transcript()<br/>Parse speaker turns"]
        CreateSession["Session ID Generation<br/>lenny-podcast-{slug}"]
        BatchInsert["add_messages_batch()<br/>ShortTermMemory"]
        
        TranscriptFiles --> ParseTranscript
        ParseTranscript --> CreateSession
        CreateSession --> BatchInsert
    end
    
    subgraph "Stage 2: Entity Processing"
        ExtractEntities["ExtractionPipeline<br/>spaCy → GLiNER → LLM"]
        ExtractRelations["GLiREL<br/>Relationship Extraction"]
        StoreEntities["LongTermMemory<br/>add_entity()"]
        StoreRelations["RELATED_TO<br/>Relationships"]
        LinkMessages["MENTIONS<br/>Relationships"]
        
        BatchInsert --> ExtractEntities
        BatchInsert --> ExtractRelations
        ExtractEntities --> StoreEntities
        ExtractRelations --> StoreRelations
        StoreEntities --> LinkMessages
    end
    
    subgraph "Stage 3: Post-Processing"
        EnrichScript["enrich_entities.py<br/>Wikipedia/Wikimedia"]
        GeocodeScript["geocode_locations.py<br/>Nominatim/Google"]
        BackfillRel["backfill_relationships.py<br/>GLiREL Retrospective"]
        BackfillEmb["backfill_embeddings.py<br/>Vector Indexing"]
        
        StoreEntities --> EnrichScript
        StoreEntities --> GeocodeScript
        StoreEntities --> BackfillEmb
        StoreRelations --> BackfillRel
    end
    
    subgraph "Neo4j Database"
        Conversations["(Conversation)<br/>FIRST_MESSAGE chain"]
        Messages["(Message)<br/>NEXT_MESSAGE chain"]
        Entities["(Entity)<br/>POLE+O Labels"]
        Relations["RELATED_TO<br/>relation_type, confidence"]
    end
    
    BatchInsert --> Conversations
    BatchInsert --> Messages
    StoreEntities --> Entities
    LinkMessages --> Messages
    LinkMessages --> Entities
    StoreRelations --> Relations
    EnrichScript --> Entities
    GeocodeScript --> Entities
    BackfillEmb --> Entities
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:1-11]() [examples/lennys-memory/scripts/backfill_relationships.py:1-16]() [examples/lennys-memory/scripts/backfill_embeddings.py:1-9]() [examples/lennys-memory/scripts/enrich_entities.py:1-16]()

## Transcript File Format

Transcript files use a structured text format with speaker attribution and timestamps:

```
Speaker Name (HH:MM:SS):
Content of the speaker's turn...

(HH:MM:SS):
Continuation of same speaker...

Next Speaker (HH:MM:SS):
Different speaker's content...
```

The `parse_transcript()` function parses this format into `SpeakerTurn` objects:

| Field | Description | Example |
|-------|-------------|---------|
| `speaker` | Speaker name from file | `"Lenny"`, `"Brian Chesky"` |
| `timestamp` | Episode timestamp | `"01:23:45"` |
| `content` | Turn content | Multi-line text |
| `episode_guest` | Guest name from filename | `"Brian Chesky"` |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:359-419]()

## Main Loading Script: `load_transcripts.py`

### Core Functions

```mermaid
graph LR
    main["main()<br/>CLI Entry Point"]
    setup["setup_database_schema()<br/>Create indexes"]
    checkExisting["check_sessions_exist_batch()<br/>Resume capability"]
    loadTranscript["load_transcript()<br/>Process single file"]
    parseTranscript["parse_transcript()<br/>Extract turns"]
    batchInsert["add_messages_batch()<br/>Bulk insert"]
    
    main --> setup
    main --> checkExisting
    main --> loadTranscript
    loadTranscript --> parseTranscript
    loadTranscript --> batchInsert
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:471-563]()

### Loading Workflow

The `load_transcript()` function processes a single transcript file:

1. **Parse File**: Extract `SpeakerTurn` objects with `parse_transcript()` [examples/lennys-memory/scripts/load_transcripts.py:496-501]()
2. **Generate Session ID**: Create slug from filename (`lenny-podcast-{slugify(guest_name)}`) [examples/lennys-memory/scripts/load_transcripts.py:504-505]()
3. **Build Message Batch**: Convert turns to message dicts with metadata [examples/lennys-memory/scripts/load_transcripts.py:507-522]()
4. **Batch Insert**: Call `memory.short_term.add_messages_batch()` with retry logic [examples/lennys-memory/scripts/load_transcripts.py:540-561]()
5. **Progress Tracking**: Report progress via callback [examples/lennys-memory/scripts/load_transcripts.py:563]()

**Message Metadata Structure:**

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `episode_guest` | Guest identification | `"Brian Chesky"` |
| `speaker` | Speaker name | `"Lenny"` |
| `timestamp` | Episode time | `"01:23:45"` |
| `source` | Data source identifier | `"lenny_podcast"` |
| `turn_index` | Turn sequence number | `42` |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:507-522]()

### Concurrent Loading Strategy

The script processes multiple transcripts concurrently using `asyncio.Semaphore`:

```mermaid
graph TB
    Semaphore["asyncio.Semaphore(concurrency)<br/>Default: 3 concurrent"]
    Queue["Queue of Transcript Files"]
    Worker1["Worker 1<br/>load_transcript()"]
    Worker2["Worker 2<br/>load_transcript()"]
    Worker3["Worker 3<br/>load_transcript()"]
    Progress["ProgressBar<br/>Real-time ETA"]
    
    Queue --> Semaphore
    Semaphore --> Worker1
    Semaphore --> Worker2
    Semaphore --> Worker3
    Worker1 --> Progress
    Worker2 --> Progress
    Worker3 --> Progress
```

**Concurrency Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--concurrency` | 3 | Max parallel transcript loaders [examples/lennys-memory/scripts/load_transcripts.py:843]() |
| `--batch-size` | 100 | Messages per Neo4j batch [examples/lennys-memory/scripts/load_transcripts.py:840]() |
| `max_retries` | 3 | Retry attempts for failures [examples/lennys-memory/scripts/load_transcripts.py:493]() |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:565-800]()

### Progress Tracking

The `ProgressBar` class provides real-time feedback with buffered logging to prevent display disruption [examples/lennys-memory/scripts/load_transcripts.py:100-110]().

```python
# From load_transcripts.py:226-325
class ProgressBar:
    def __init__(
        self,
        total: int,
        prefix: str = "",
        width: int = 30,
        show_eta: bool = True,
    )
    
    def update(self, current: int | None = None, suffix: str = "") -> None
    def finish(self, message: str = "") -> None
    def set_status(self, status: str) -> None
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:226-325]()

## Command-Line Options

### Ingestion Commands (Makefile)

The `Makefile` provides high-level aliases for the complex script arguments:

| Command | Action |
|---------|--------|
| `make load-sample` | Loads 5 sample transcripts [examples/lennys-memory/Makefile:57-60]() |
| `make load-full` | Loads all 299 transcripts [examples/lennys-memory/Makefile:63-65]() |
| `make load-fast` | Loads without entity extraction [examples/lennys-memory/Makefile:68-71]() |
| `make load-resume` | Skips already loaded transcripts [examples/lennys-memory/Makefile:74-77]() |
| `make extract-entities` | Runs extraction on existing sessions [examples/lennys-memory/Makefile:86-89]() |

**Sources:** [examples/lennys-memory/Makefile:56-90]()

### Resume Capability

The `--resume` flag uses `check_sessions_exist_batch()` to skip loaded transcripts:

```python
# From load_transcripts.py:436-468
async def check_sessions_exist_batch(
    memory: MemoryClient, 
    session_ids: list[str]
) -> set[str]:
    """Check which sessions exist via batch query."""
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:436-468]()

## Post-Processing Workflows

### 1. Entity Enrichment (`enrich_entities.py`)

Fetches descriptions, Wikipedia URLs, and images from Wikipedia/Wikimedia. It includes rate limiting (default 2 req/sec) to respect Wikimedia ToS [examples/lennys-memory/scripts/enrich_entities.py:11-16]().

| Feature | Implementation |
|---------|----------------|
| **Provider** | `WikimediaProvider` [examples/lennys-memory/scripts/enrich_entities.py:33]() |
| **Status** | `get_enrichment_status()` [examples/lennys-memory/scripts/enrich_entities.py:189-211]() |
| **Storage** | `update_entity_enrichment()` [examples/lennys-memory/scripts/enrich_entities.py:214-244]() |

**Sources:** [examples/lennys-memory/scripts/enrich_entities.py:18-244]()

### 2. Relationship Backfilling (`backfill_relationships.py`)

Extracts `RELATED_TO` relationships between existing entities using GLiREL. This is critical for building the knowledge graph structure after the initial flat message load [examples/lennys-memory/scripts/backfill_relationships.py:2-16]().

| Query Type | Cypher Implementation |
|------------|----------------------|
| **Source Messages** | `GET_MESSAGES_WITHOUT_RELATIONSHIPS` [examples/lennys-memory/scripts/backfill_relationships.py:116-139]() |
| **Stats** | `GET_RELATIONSHIP_STATS` [examples/lennys-memory/scripts/backfill_relationships.py:161-166]() |
| **Creation** | `CREATE_ENTITY_RELATION_BY_ID` [examples/lennys-memory/scripts/backfill_relationships.py:238]() |

**Sources:** [examples/lennys-memory/scripts/backfill_relationships.py:98-240]()

### 3. Embedding Backfill (`backfill_embeddings.py`)

Generates vector embeddings for entities to enable semantic search [examples/lennys-memory/scripts/backfill_embeddings.py:2-6]().

- **Text Source**: Combines `name` and `description` for the embedding vector [examples/lennys-memory/scripts/backfill_embeddings.py:138-140]().
- **Batching**: Processes in configurable batches (default 100) [examples/lennys-memory/scripts/backfill_embeddings.py:91]().
- **Update**: Uses `UPDATE_ENTITY_EMBEDDING` query [examples/lennys-memory/scripts/backfill_embeddings.py:146-149]().

**Sources:** [examples/lennys-memory/scripts/backfill_embeddings.py:89-175]()

## Error Handling and Retry Logic

The pipeline implements exponential backoff for Neo4j operations:

```python
# From load_transcripts.py:540-561
for attempt in range(max_retries):
    try:
        await memory.short_term.add_messages_batch(...)
        return stats
    except Exception as e:
        if attempt < max_retries - 1:
            wait_time = 2**attempt  # Exponential backoff
            await asyncio.sleep(wait_time)
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:540-561]()

---


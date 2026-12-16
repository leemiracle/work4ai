<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Entity Enrichment and Geocoding · fetched 2026-11-22 -->

# Entity Enrichment and Geocoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/enrichment_example.py](examples/enrichment_example.py)
- [examples/google_cloud_integration/adk_memory_service.py](examples/google_cloud_integration/adk_memory_service.py)
- [examples/langchain_agent.py](examples/langchain_agent.py)
- [src/neo4j_agent_memory/enrichment/background.py](src/neo4j_agent_memory/enrichment/background.py)
- [src/neo4j_agent_memory/enrichment/factory.py](src/neo4j_agent_memory/enrichment/factory.py)
- [tests/examples/test_enrichment_example.py](tests/examples/test_enrichment_example.py)
- [tests/integration/test_location_queries.py](tests/integration/test_location_queries.py)

</details>



This document covers the background enrichment and geocoding subsystems that augment entities with external data after extraction. Entity enrichment adds descriptions, images, and external links from Wikipedia/Diffbot, while geocoding adds latitude/longitude coordinates to location entities for spatial queries.

**Scope**: This page focuses on post-extraction entity augmentation. For entity extraction itself, see [Multi-Stage Extraction Pipeline](3.3.1). For entity deduplication, see [Entity Resolution and Deduplication](3.3.2).

## Overview

The enrichment and geocoding systems run asynchronously after entity creation to avoid blocking the extraction pipeline. Both systems use rate-limited API calls and maintain their own queues to respect external service terms of service.

**Key Features**:
- Non-blocking background enrichment using `BackgroundEnrichmentService` [src/neo4j_agent_memory/enrichment/background.py:28-47]().
- Multiple provider support (Wikipedia/Wikidata, Diffbot) via `EnrichmentProvider` interface [src/neo4j_agent_memory/enrichment/base.py:16-20]().
- Configurable rate limiting and caching via `CachedEnrichmentProvider` [src/neo4j_agent_memory/enrichment/factory.py:126-145]().
- Automatic retry with exponential backoff [src/neo4j_agent_memory/enrichment/background.py:214-230]().
- Entity type filtering and confidence-based eligibility [src/neo4j_agent_memory/enrichment/background.py:147-165]().

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:28-47](), [src/neo4j_agent_memory/enrichment/factory.py:126-145](), [src/neo4j_agent_memory/enrichment/base.py:16-20]()

## Enrichment Architecture

### Component Diagram

The following diagram bridges the "Natural Language Space" (Entity names/types) to the "Code Entity Space" (Classes and Methods).

```mermaid
graph TB
    subgraph "Entity Creation Flow"
        AddEntity["LongTermMemory.add_entity()"]
        StoreEntity["Neo4jClient.execute_query()"]
        EnqueueCheck{"enrich=True?<br/>BackgroundEnrichmentService.is_running?"}
    end
    
    subgraph "BackgroundEnrichmentService"
        Queue["asyncio.PriorityQueue<br/>EnrichmentTask"]
        Worker["_worker_loop()"]
        RateLimiter["_process_task() + await sleep()"]
    end
    
    subgraph "Enrichment Providers"
        WikimediaProvider["WikimediaProvider"]
        DiffbotProvider["DiffbotProvider"]
        CachedProvider["CachedEnrichmentProvider"]
    end
    
    subgraph "Neo4j Storage"
        EntityNode["(:Entity)"]
        EnrichedProps["enriched_description<br/>wikipedia_url<br/>wikidata_id<br/>image_url<br/>enriched_at"]
    end
    
    AddEntity --> StoreEntity
    StoreEntity --> EnqueueCheck
    EnqueueCheck -->|Yes| Queue
    
    Queue --> Worker
    Worker --> CachedProvider
    CachedProvider --> WikimediaProvider
    CachedProvider --> DiffbotProvider
    
    WikimediaProvider --> EntityNode
    DiffbotProvider --> EntityNode
    
    EntityNode --> EnrichedProps
```

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:193-212](), [src/neo4j_agent_memory/enrichment/factory.py:126-145](), [src/neo4j_agent_memory/enrichment/background.py:83-85]()

### Background Service Lifecycle

The `BackgroundEnrichmentService` is managed as part of the `MemoryClient` lifecycle. It maintains an internal `asyncio.PriorityQueue` to ensure important entities are enriched first [src/neo4j_agent_memory/enrichment/background.py:83-85]().

```mermaid
sequenceDiagram
    participant Client as MemoryClient
    participant Service as BackgroundEnrichmentService
    participant Queue as asyncio.PriorityQueue
    participant Worker as _worker_loop
    participant Provider as EnrichmentProvider
    
    Client->>Service: start()
    Service->>Worker: asyncio.create_task()
    
    Note over Client,Worker: Service is now processing
    
    Client->>Service: enqueue(entity_id, name, type)
    Service->>Queue: put((-priority, EnrichmentTask))
    
    Worker->>Queue: get()
    Worker->>Service: _process_task(task)
    Service->>Provider: enrich(name, type)
    Provider-->>Service: EnrichmentResult
    Service->>Client: Update Neo4j properties
    
    Client->>Service: stop()
    Service->>Worker: cancel()
```

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:90-121](), [src/neo4j_agent_memory/enrichment/background.py:123-191](), [src/neo4j_agent_memory/enrichment/background.py:193-212]()

### Enrichment Providers

#### WikimediaProvider
The `WikimediaProvider` is the primary free provider. It performs a multi-step enrichment:
1. Searches Wikipedia for the entity name [examples/enrichment_example.py:83-84]().
2. Retrieves the page summary and canonical URL [examples/enrichment_example.py:89-93]().
3. Attempts to resolve the Wikidata ID and associated images [examples/enrichment_example.py:94-97]().

**Sources**: [examples/enrichment_example.py:70-101](), [src/neo4j_agent_memory/enrichment/factory.py:28-51]()

#### DiffbotProvider
The `DiffbotProvider` utilizes the Diffbot Knowledge Graph. It requires an API key and provides more structured metadata, including importance scores and related entities [examples/enrichment_example.py:156-184]().

**Sources**: [examples/enrichment_example.py:156-184](), [src/neo4j_agent_memory/enrichment/factory.py:54-80]()

## Geocoding System

Geocoding transforms location names into spatial coordinates. In `neo4j-agent-memory`, geocoding is typically performed during the `add_entity` call for `LOCATION` types [tests/integration/test_location_queries.py:16-40]().

### Geocoding Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'London' (LOCATION)"]
    end

    subgraph "Code Entity Space"
        LTM["LongTermMemory.add_entity()"]
        Client["MemoryClient.get_locations()"]
    end

    subgraph "External Services"
        Nominatim["Nominatim API"]
        Google["Google Maps API"]
    end

    subgraph "Neo4j Spatial"
        Point["point({latitude: ..., longitude: ...})"]
        Index["Point Index"]
    end

    Input --> LTM
    LTM --> Nominatim
    LTM --> Google
    Nominatim --> Point
    Google --> Point
    Point --> Index
    Client --> Index
```

**Sources**: [tests/integration/test_location_queries.py:16-40](), [tests/integration/test_location_queries.py:122-138](), [tests/integration/test_location_queries.py:42-45]()

### Spatial Queries
Once geocoded, entities can be queried using spatial filters. The `MemoryClient.get_locations` method supports filtering by `has_coordinates` and `session_id` [tests/integration/test_location_queries.py:89-121]().

**Example Geocoding Integration**:
```python
# From tests/integration/test_location_queries.py:123-130
london, _ = await clean_memory_client.long_term.add_entity(
    name="London",
    entity_type=EntityType.LOCATION,
    subtype="CITY",
    coordinates=(51.5074, -0.1278),
    resolve=False,
    generate_embedding=False,
)
```

**Sources**: [tests/integration/test_location_queries.py:123-130](), [tests/integration/test_location_queries.py:152-160]()

## Configuration and Rate Limiting

### Enrichment Configuration
Enrichment is configured via `EnrichmentConfig` and `EnrichmentProvider` constants [tests/examples/test_enrichment_example.py:33-36]().

| Setting | Default | Purpose |
|---------|---------|---------|
| `rate_limit` | 0.5s | Minimum delay between requests to avoid API bans [src/neo4j_agent_memory/enrichment/factory.py:31](). |
| `ttl_hours` | 168 (1 wk) | Cache duration for `CachedEnrichmentProvider` [src/neo4j_agent_memory/enrichment/factory.py:144](). |
| `max_retries` | 3 | Number of attempts for transient errors [src/neo4j_agent_memory/enrichment/background.py:55](). |
| `min_confidence` | 0.7 | Only enrich entities with high extraction confidence [src/neo4j_agent_memory/enrichment/background.py:57](). |

**Sources**: [src/neo4j_agent_memory/enrichment/factory.py:31-51](), [src/neo4j_agent_memory/enrichment/background.py:49-60]()

### Caching and Composites
The system provides a `CompositeEnrichmentProvider` which allows for fallback logic (e.g., try Diffbot, then Wikipedia) [examples/enrichment_example.py:199-204]().

```python
# From examples/enrichment_example.py:209-212
base_provider = WikimediaProvider()
cached_provider = CachedEnrichmentProvider(
    base_provider,
    ttl_hours=24,
)
```

**Sources**: [examples/enrichment_example.py:207-212](), [src/neo4j_agent_memory/enrichment/factory.py:126-137]()

## Enrichment Status Handling

The `EnrichmentResult` object tracks the outcome of an enrichment attempt [src/neo4j_agent_memory/enrichment/base.py:18]().

| Status | Code Symbol | Meaning |
|--------|-------------|---------|
| Success | `EnrichmentStatus.SUCCESS` | Data retrieved and stored [examples/enrichment_example.py:86](). |
| Not Found | `EnrichmentStatus.NOT_FOUND` | No matching entry in external service [src/neo4j_agent_memory/enrichment/factory.py:201](). |
| Skipped | `EnrichmentStatus.SKIPPED` | Entity type not supported by provider [examples/enrichment_example.py:135](). |
| Error | `EnrichmentStatus.ERROR` | Network or API failure [examples/enrichment_example.py:100](). |

**Sources**: [examples/enrichment_example.py:84-101](), [src/neo4j_agent_memory/enrichment/factory.py:201-210](), [examples/enrichment_example.py:133-135]()

---


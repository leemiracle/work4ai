<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 10 Data Layer · fetched 2026-11-16 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/database/redis_client.py](mirix/database/redis_client.py)
- [mirix/orm/client.py](mirix/orm/client.py)
- [mirix/schemas/client.py](mirix/schemas/client.py)
- [mirix/services/episodic_memory_manager.py](mirix/services/episodic_memory_manager.py)
- [mirix/services/procedural_memory_manager.py](mirix/services/procedural_memory_manager.py)
- [mirix/services/resource_memory_manager.py](mirix/services/resource_memory_manager.py)
- [mirix/services/semantic_memory_manager.py](mirix/services/semantic_memory_manager.py)
- [samples/poetry.lock](samples/poetry.lock)
- [samples/pyproject.toml](samples/pyproject.toml)
- [tests/test_search_all_users.py](tests/test_search_all_users.py)

</details>



## Purpose and Scope

The Data Layer encompasses MIRIX's database schema, ORM models, and persistence strategy. This includes the multi-tenant data model, dual storage architecture (PostgreSQL + Redis), memory type schemas with vector embeddings, and data isolation mechanisms.

For API-level database operations and endpoints, see [REST API Server](#5). For memory-specific business logic and retrieval algorithms, see [Memory System](#7). For Redis caching implementation details, see [Redis Caching Layer](#7.4).

---

## Multi-Tenant Data Model

MIRIX implements a three-tier hierarchical tenancy model to support enterprise deployments with strong data isolation guarantees.

### Hierarchy Structure

```mermaid
graph TD
    Org["Organization<br/>(organization_id)"]
    
    Org --> Client1["Client<br/>(client_id)<br/>scope: 'read_write'<br/>API Keys<br/>Credits: float"]
    Org --> Client2["Client<br/>(client_id)<br/>scope: 'admin'<br/>API Keys<br/>Credits: float"]
    
    Client1 --> User1["User<br/>(user_id)<br/>name<br/>timezone<br/>is_admin"]
    Client1 --> User2["User<br/>(user_id)<br/>name<br/>timezone<br/>is_admin"]
    
    Client2 --> User3["User<br/>(user_id)<br/>name<br/>timezone<br/>is_admin"]
    
    User1 --> Memories1["Memories<br/>episodic, semantic<br/>procedural, resource<br/>knowledge"]
    User2 --> Memories2["Memories<br/>episodic, semantic<br/>procedural, resource<br/>knowledge"]
    User3 --> Memories3["Memories<br/>episodic, semantic<br/>procedural, resource<br/>knowledge"]
    
    Memories1 --> FilterTags1["filter_tags:<br/>{scope: 'read_write'<br/>custom_key: 'value'}"]
    Memories2 --> FilterTags2["filter_tags:<br/>{scope: 'read_write'<br/>custom_key: 'value'}"]
    Memories3 --> FilterTags3["filter_tags:<br/>{scope: 'admin'<br/>custom_key: 'value'}"]
```

**Sources:** [mirix/orm/client.py:1-82](), [mirix/schemas/client.py:1-88](), [tests/test_search_all_users.py:1-820]()

### ORM Classes

MIRIX uses SQLAlchemy ORM with Pydantic schemas for type safety and validation.

| Entity | ORM Class | Pydantic Schema | Key Fields |
|--------|-----------|-----------------|------------|
| Organization | `Organization` | `schemas.organization.Organization` | `id`, `name`, `created_at` |
| Client | `Client` | `schemas.client.Client` | `id`, `organization_id`, `name`, `scope`, `credits`, `email`, `password_hash` |
| User | `User` | `schemas.user.User` | `id`, `organization_id`, `client_id`, `name`, `timezone`, `is_admin` |
| Agent | `AgentState` | `schemas.agent.AgentState` | `id`, `organization_id`, `agent_type`, `parent_id` |
| Block | `Block` | `schemas.block.Block` | `id`, `organization_id`, `agent_id`, `user_id`, `label`, `value` |
| Message | `Message` | `schemas.message.Message` | `id`, `organization_id`, `agent_id`, `user_id`, `role`, `text` |

The `Client` class includes authentication and billing fields:

**Client Authentication and Credits:**
- `email`: Optional email for dashboard login [mirix/orm/client.py:37-42]()
- `password_hash`: Bcrypt-hashed password for dashboard authentication [mirix/orm/client.py:43-46]()
- `last_login`: Timestamp of last dashboard login [mirix/orm/client.py:47-50]()
- `credits`: Float representing available LLM API credits (1 credit = $1 USD) [mirix/orm/client.py:52-57]()
- New clients start with 10.0 credits by default [mirix/schemas/client.py:52-56]()

**Sources:** [mirix/orm/client.py:17-82](), [mirix/schemas/client.py:21-88]()

### Data Isolation Levels

MIRIX enforces isolation at three levels:

1. **Organization-level**: Hard boundary enforced in all database queries via `organization_id` filter
2. **Client-level**: Soft boundary using `filter_tags.scope` matching the client's `scope` field
3. **User-level**: Per-user memory isolation via `user_id` foreign keys

All memory queries automatically filter by: `organization_id AND filter_tags.scope AND user_id`

**Sources:** [tests/test_search_all_users.py:378-416](), [tests/test_search_all_users.py:560-584]()

---

## Dual Storage Architecture

MIRIX uses a dual storage strategy optimizing for both performance (Redis) and durability (PostgreSQL).

### Storage Strategy Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        MemMgr["Memory Manager<br/>(e.g., EpisodicMemoryManager)"]
    end
    
    subgraph "Cache Layer"
        Redis["Redis<br/>JSON + Vector Indexes<br/>TTL-based expiration"]
        RedisHash["Redis Hash<br/>(blocks, messages, agents)"]
        RedisJSON["Redis JSON<br/>(memory types with embeddings)"]
    end
    
    subgraph "Persistence Layer"
        PG["PostgreSQL<br/>Source of Truth<br/>pgvector extension"]
    end
    
    MemMgr -->|"1. Check cache"| Redis
    Redis -->|"Cache HIT"| MemMgr
    Redis -->|"Cache MISS"| PG
    PG -->|"2. Fetch data"| Redis
    Redis -->|"3. Populate cache<br/>(TTL seconds)"| MemMgr
    
    MemMgr -->|"Write: Persist"| PG
    PG -->|"Write: Update cache"| Redis
    
    Redis -.->|"10-40x faster<br/>vector search"| RedisJSON
    Redis -.->|"40-60% faster<br/>hash operations"| RedisHash
```

**Sources:** [mirix/services/episodic_memory_manager.py:138-220](), [mirix/database/redis_client.py:1-13]()

### Cache-Aside Pattern Implementation

Memory managers implement the cache-aside pattern with automatic cache invalidation:

**Read Flow:**
1. Check Redis cache by key (e.g., `episodic:ep_abc123`)
2. On cache HIT: Return cached data [mirix/services/episodic_memory_manager.py:150-176]()
3. On cache MISS: Query PostgreSQL [mirix/services/episodic_memory_manager.py:182-220]()
4. Populate cache with TTL (default from `settings.redis_ttl_default`) [mirix/services/episodic_memory_manager.py:209-216]()

**Write Flow:**
1. Persist to PostgreSQL first (source of truth) [mirix/services/episodic_memory_manager.py:328-331]()
2. Update Redis cache via `create_with_redis()` or `update_with_redis()` methods
3. On delete: Remove from both PostgreSQL and Redis [mirix/services/episodic_memory_manager.py:347-368]()

**Conditional Caching:**
All create/update operations accept `use_cache: bool = True` parameter to bypass Redis when needed [mirix/services/episodic_memory_manager.py:267-268](), [mirix/services/episodic_memory_manager.py:629-630]().

**Sources:** [mirix/services/episodic_memory_manager.py:128-331](), [mirix/services/semantic_memory_manager.py:414-456]()

### Storage Types

MIRIX uses different Redis data structures based on the entity type:

| Entity Type | Redis Structure | Reason | Performance Gain |
|-------------|-----------------|--------|------------------|
| Blocks | Hash (`HSET/HGET`) | Flat structure, no embeddings | 40-60% faster |
| Messages | Hash (`HSET/HGET`) | Mostly flat, no embeddings | 40-60% faster |
| Organizations | Hash (`HSET/HGET`) | Simple metadata | 40-60% faster |
| Users | Hash (`HSET/HGET`) | Simple metadata | 40-60% faster |
| Agents | Hash (`HSET/HGET`) | Nested but no embeddings | 40-60% faster |
| Tools | Hash (`HSET/HGET`) | Simple metadata | 40-60% faster |
| Episodic Memory | JSON + Vectors | 2 embedding vectors (32KB) | 10-40x faster search |
| Semantic Memory | JSON + Vectors | 3 embedding vectors (48KB) | 10-40x faster search |
| Procedural Memory | JSON + Vectors | 2 embedding vectors (32KB) | 10-40x faster search |
| Resource Memory | JSON + Vectors | 1 embedding vector (16KB) | 10-40x faster search |
| Knowledge | JSON + Vectors | 1 embedding vector (16KB) | 10-40x faster search |

**Sources:** [mirix/database/redis_client.py:26-61](), [mirix/database/redis_client.py:240-456]()

---

## Memory Storage Schema

MIRIX stores six types of memory, each with specialized schemas optimized for their use cases.

### Memory Types and Table Schema

```mermaid
erDiagram
    EPISODIC_MEMORY {
        string id PK
        string organization_id FK
        string client_id FK
        string user_id FK
        string agent_id FK
        datetime occurred_at
        string event_type
        string actor
        string summary
        text details
        vector summary_embedding
        vector details_embedding
        json embedding_config
        json filter_tags
        json last_modify
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
    
    SEMANTIC_MEMORY {
        string id PK
        string organization_id FK
        string client_id FK
        string user_id FK
        string name
        text summary
        text details
        string source
        vector name_embedding
        vector summary_embedding
        vector details_embedding
        json embedding_config
        json filter_tags
        json last_modify
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
    
    PROCEDURAL_MEMORY {
        string id PK
        string organization_id FK
        string client_id FK
        string user_id FK
        string entry_type
        text summary
        json steps
        vector summary_embedding
        vector steps_embedding
        json embedding_config
        json filter_tags
        json last_modify
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
    
    RESOURCE_MEMORY {
        string id PK
        string organization_id FK
        string client_id FK
        string user_id FK
        string title
        text summary
        text content
        string resource_type
        vector summary_embedding
        json embedding_config
        json filter_tags
        json last_modify
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
    
    KNOWLEDGE {
        string id PK
        string organization_id FK
        string client_id FK
        string user_id FK
        string caption
        text secret_value
        string sensitivity
        vector caption_embedding
        json embedding_config
        json filter_tags
        json last_modify
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
    
    BLOCKS {
        string id PK
        string organization_id FK
        string agent_id FK
        string user_id FK
        string label
        text value
        integer limit
        datetime created_at
        datetime updated_at
        boolean is_deleted
    }
```

**Sources:** [mirix/services/episodic_memory_manager.py:1-26](), [mirix/services/semantic_memory_manager.py:1-28](), [mirix/services/procedural_memory_manager.py:1-27](), [mirix/services/resource_memory_manager.py:1-27]()

### Vector Embedding Storage

Memory types that require semantic search store embeddings using PostgreSQL's `pgvector` extension. The `MAX_EMBEDDING_DIM` constant defines the padded vector dimension [mirix/services/episodic_memory_manager.py:848-856]().

**Embedding Configuration:**
Each memory record stores an `embedding_config` JSON field that captures the model and parameters used to generate embeddings [mirix/services/episodic_memory_manager.py:648-653](). This enables:
- Model version tracking
- Embedding dimension validation
- Re-embedding migration support

**Conditional Embedding Generation:**
Embeddings are only generated when `settings.build_embeddings_for_memory` is True [mirix/services/episodic_memory_manager.py:643-653](). This allows disabling embeddings for development or cost optimization.

**Sources:** [mirix/services/episodic_memory_manager.py:643-688]()

### Last Modify Tracking

All memory types include a `last_modify` JSON field that tracks modification history:

```python
{
    "timestamp": "2025-11-20T14:00:00Z",
    "operation": "created" | "updated" | "deleted"
}
```

This field enables:
- Audit trails for memory modifications
- Ordering by most recent modification [mirix/services/episodic_memory_manager.py:224-258]()
- Synchronization between systems

**Sources:** [mirix/services/episodic_memory_manager.py:670-673]()

---

## Data Isolation and Filter Tags

MIRIX uses `filter_tags` as a flexible JSON field for soft data isolation within clients.

### Filter Tags Mechanism

```mermaid
graph LR
    subgraph "Request Layer"
        API["API Request<br/>X-API-Key header"]
    end
    
    subgraph "Middleware"
        Auth["inject_client_org_headers<br/>Resolves API key"]
    end
    
    subgraph "Request Processing"
        Headers["Headers:<br/>X-Client-Id<br/>X-Org-Id"]
        Client["Client Record:<br/>scope='read_write'"]
    end
    
    subgraph "Filter Tags Injection"
        AutoInject["Auto-inject scope:<br/>filter_tags['scope'] = client.scope"]
    end
    
    subgraph "Database Query"
        Query["WHERE organization_id = ?<br/>AND client_id = ?<br/>AND user_id = ?<br/>AND filter_tags @> ?"]
    end
    
    API --> Auth
    Auth --> Headers
    Headers --> Client
    Client --> AutoInject
    AutoInject --> Query
```

**Sources:** [tests/test_search_all_users.py:330-376]()

### Filter Tags Structure

Filter tags are stored as JSON and support arbitrary key-value pairs:

```json
{
  "scope": "read_write",
  "project": "alpha",
  "environment": "production",
  "team": "engineering"
}
```

**Automatic Scope Injection:**
The server automatically injects the client's `scope` field into `filter_tags` during memory creation [mirix/services/episodic_memory_manager.py:302-309](). This ensures memories inherit the client's data isolation scope.

**Query Filtering:**
Memory search operations filter by `filter_tags` using PostgreSQL's JSON containment operator (`@>`) or Redis FT.SEARCH filters [tests/test_search_all_users.py:700-721]().

**Sources:** [mirix/services/episodic_memory_manager.py:617-688](), [tests/test_search_all_users.py:39-176]()

### Cross-User Search with Scope Filtering

The `search_all_users` API demonstrates multi-tenant filtering in action:

**Test Case: Same Organization, Same Scope**
- Client 1 (scope=`read_write`) searches across all users
- Returns memories from User 1 and User 2 (both have `filter_tags.scope='read_write'`)
- Excludes User 3 (has `filter_tags.scope='read_only'`)
- Excludes User 4 (different organization)

[tests/test_search_all_users.py:378-416]()

**Test Case: Different Scope in Same Organization**
- Client 3 (scope=`read_only`) searches across all users
- Returns only User 3 memories (matching `filter_tags.scope='read_only'`)
- Excludes User 1 and User 2 (different scope: `read_write`)

[tests/test_search_all_users.py:502-528]()

**Sources:** [tests/test_search_all_users.py:179-820]()

---

## Memory Manager Pattern

Each memory type has a dedicated manager class that encapsulates CRUD operations and caching logic.

### Manager Class Structure

```mermaid
classDiagram
    class BaseManager {
        <<abstract>>
        +session_maker
        +__init__()
    }
    
    class EpisodicMemoryManager {
        +session_maker
        +get_episodic_memory_by_id()
        +create_episodic_memory()
        +delete_event_by_id()
        +delete_by_client_id()
        +delete_by_user_id()
        +soft_delete_by_client_id()
        +soft_delete_by_user_id()
        +insert_event()
        +list_episodic_memory()
        +list_episodic_memory_around_timestamp()
        +delete_expired_memories()
        +get_most_recently_updated_event()
        +get_total_number_of_items()
        -_clean_text_for_search()
        -_preprocess_text_for_bm25()
        -_count_word_matches()
        -_postgresql_fulltext_search()
    }
    
    class SemanticMemoryManager {
        +session_maker
        +get_semantic_item_by_id()
        +create_item()
        +update_item()
        +create_many_items()
        +list_semantic_items()
        +get_most_recently_updated_item()
        +get_total_number_of_items()
        -_clean_text_for_search()
        -_preprocess_text_for_bm25()
        -_parse_embedding_field()
        -_count_word_matches()
        -_postgresql_fulltext_search()
    }
    
    class ProceduralMemoryManager {
        +session_maker
        +get_item_by_id()
        +create_item()
        +update_item()
        +list_procedures()
        +get_most_recently_updated_item()
        +get_total_number_of_items()
        -_clean_text_for_search()
        -_preprocess_text_for_bm25()
        -_parse_embedding_field()
        -_count_word_matches()
        -_postgresql_fulltext_search()
    }
    
    class ResourceMemoryManager {
        +session_maker
        +get_item_by_id()
        +create_item()
        +update_item()
        +list_resources()
        +get_most_recently_updated_item()
        +get_total_number_of_items()
        -_clean_text_for_search()
        -_preprocess_text_for_bm25()
        -_parse_embedding_field()
        -_postgresql_fulltext_search()
    }
    
    BaseManager <|-- EpisodicMemoryManager
    BaseManager <|-- SemanticMemoryManager
    BaseManager <|-- ProceduralMemoryManager
    BaseManager <|-- ResourceMemoryManager
```

**Sources:** [mirix/services/episodic_memory_manager.py:27-34](), [mirix/services/semantic_memory_manager.py:29-35]()

### CRUD Operations with Caching

All manager classes follow the same pattern for CRUD operations:

**Create with Redis:**
```python
def create_episodic_memory(
    self,
    episodic_memory: PydanticEpisodicEvent,
    actor: PydanticClient,
    client_id: Optional[str] = None,
    user_id: Optional[str] = None,
    use_cache: bool = True
) -> PydanticEpisodicEvent
```
[mirix/services/episodic_memory_manager.py:261-331]()

The `use_cache` parameter allows conditional caching. When `True`, the ORM's `create_with_redis()` method persists to PostgreSQL and updates Redis atomically.

**Read with Redis:**
```python
def get_episodic_memory_by_id(
    self,
    episodic_memory_id: str,
    actor: PydanticClient,
    user_id: str,
    timezone_str: str = None
) -> Optional[PydanticEpisodicEvent]
```
[mirix/services/episodic_memory_manager.py:130-220]()

Implements cache-aside pattern:
1. Try Redis cache first [mirix/services/episodic_memory_manager.py:149-180]()
2. On cache MISS, query PostgreSQL [mirix/services/episodic_memory_manager.py:182-206]()
3. Populate Redis cache for next time [mirix/services/episodic_memory_manager.py:209-216]()

**Update with Redis:**
```python
def update_item(
    self,
    item_update: SemanticMemoryItemUpdate,
    user: PydanticUser
) -> PydanticSemanticMemoryItem
```
[mirix/services/semantic_memory_manager.py:543-559]()

Uses `update_with_redis()` to persist changes to both PostgreSQL and Redis [mirix/services/semantic_memory_manager.py:556]().

**Delete with Redis:**
```python
def delete_event_by_id(
    self,
    id: str,
    actor: PydanticClient
) -> None
```
[mirix/services/episodic_memory_manager.py:347-368]()

Removes from both Redis cache and PostgreSQL [mirix/services/episodic_memory_manager.py:357-362]().

**Sources:** [mirix/services/episodic_memory_manager.py:261-368](), [mirix/services/semantic_memory_manager.py:490-559]()

### Bulk Operations with Optimized Caching

Manager classes provide bulk delete operations optimized for Redis:

**Bulk Delete by Client:**
```python
def delete_by_client_id(
    self,
    actor: PydanticClient
) -> int
```
[mirix/services/episodic_memory_manager.py:371-412]()

Optimizations:
1. Single database query to fetch IDs [mirix/services/episodic_memory_manager.py:386-388]()
2. Bulk DELETE statement [mirix/services/episodic_memory_manager.py:395-398]()
3. Batch Redis deletion (1000 keys per batch) [mirix/services/episodic_memory_manager.py:406-411]()

**Bulk Soft Delete by User:**
```python
def soft_delete_by_user_id(
    self,
    user_id: str
) -> int
```
[mirix/services/episodic_memory_manager.py:460-521]()

Optimizations:
1. Single SQL UPDATE for all records [mirix/services/episodic_memory_manager.py:486-496]()
2. Redis pipeline for batch cache updates [mirix/services/episodic_memory_manager.py:504-508]()
3. Fallback to individual deletions on pipeline failure [mirix/services/episodic_memory_manager.py:510-519]()

**Sources:** [mirix/services/episodic_memory_manager.py:371-564]()

### Search Methods

Memory managers support three search methods:

| Method | Implementation | Use Case | Sources |
|--------|---------------|----------|---------|
| `embedding` | Vector similarity with Redis KNN or PostgreSQL pgvector | Semantic/conceptual queries | [mirix/services/episodic_memory_manager.py:843-876]() |
| `bm25` | PostgreSQL `ts_rank_cd` full-text search | Keyword-based queries | [mirix/services/episodic_memory_manager.py:879-898]() |
| `string_match` | PostgreSQL `ILIKE` containment | Simple substring matching | [mirix/services/episodic_memory_manager.py:879-898]() |

**Redis Search Priority:**
When `use_cache=True` and Redis is available, managers attempt Redis search first before falling back to PostgreSQL [mirix/services/episodic_memory_manager.py:818-902](). This provides 10-40x faster vector searches.

**Sources:** [mirix/services/episodic_memory_manager.py:737-902](), [mirix/services/semantic_memory_manager.py:581-730]()

---

## Database Dependencies and Configuration

### Required Dependencies

MIRIX requires the following database-related packages:

| Package | Purpose | Source |
|---------|---------|--------|
| `sqlalchemy` | ORM framework | [samples/pyproject.toml:49]() |
| `psycopg2-binary` | PostgreSQL driver | [samples/pyproject.toml:75]() |
| `pgvector` | Vector similarity extension | [samples/pyproject.toml:72]() |
| `redis[hiredis]` | Redis client with C parser | [mirix/database/redis_client.py:122-124]() |

**Sources:** [samples/pyproject.toml:33-87]()

### Database Connection Configuration

**PostgreSQL:**
- Connection managed via `db_context` session maker [mirix/services/episodic_memory_manager.py:31-33]()
- Supports both SQLite (development) and PostgreSQL (production)
- pgvector extension required for vector similarity search

**Redis:**
- Initialized via `RedisMemoryClient` with connection pooling [mirix/database/redis_client.py:62-127]()
- Pool settings: max 50 connections per container, 5s timeout, TCP keepalive [mirix/database/redis_client.py:72-109]()
- Automatic reconnection on timeout errors [mirix/database/redis_client.py:106]()

**Connection Pool Monitoring:**
The Redis client provides connection statistics via `get_connection_info()` and `log_connection_stats()` methods [mirix/database/redis_client.py:155-213]().

**Sources:** [mirix/database/redis_client.py:62-213]()

---


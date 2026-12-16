<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 7 Memory System · fetched 2026-11-18 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/constants.py](mirix/constants.py)
- [mirix/database/redis_client.py](mirix/database/redis_client.py)
- [mirix/functions/function_sets/memory_tools.py](mirix/functions/function_sets/memory_tools.py)
- [mirix/sdk.py](mirix/sdk.py)
- [mirix/server/server.py](mirix/server/server.py)
- [mirix/services/episodic_memory_manager.py](mirix/services/episodic_memory_manager.py)
- [mirix/services/procedural_memory_manager.py](mirix/services/procedural_memory_manager.py)
- [mirix/services/resource_memory_manager.py](mirix/services/resource_memory_manager.py)
- [mirix/services/semantic_memory_manager.py](mirix/services/semantic_memory_manager.py)
- [mirix/services/tool_manager.py](mirix/services/tool_manager.py)
- [mirix/utils.py](mirix/utils.py)
- [tests/test_search_all_users.py](tests/test_search_all_users.py)

</details>



MIRIX's memory system provides persistent, searchable storage across six specialized memory types. Each memory type is managed by dedicated memory managers that handle CRUD operations, caching, and search. The system uses a dual-storage architecture with Redis for high-speed caching and PostgreSQL for durable persistence.

Related documentation:
- Agent system and tool execution: See page 6
- Memory manager implementation details: See page 7.2
- Redis caching architecture: See page 7.4

## Memory Architecture Overview

MIRIX implements a six-type memory system where each memory type is managed by a dedicated `*MemoryManager` class. The system uses a dual-storage strategy: Redis for 10-40x faster vector searches and PostgreSQL with pgvector as the source of truth.

### Dual Storage Architecture

```mermaid
graph TB
    subgraph "Memory Types"
        Core["Core Memory (Blocks)"]
        Episodic["Episodic Memory"]
        Semantic["Semantic Memory"]
        Procedural["Procedural Memory"]
        Resource["Resource Memory"]
        Knowledge["Knowledge Memory"]
    end
    
    subgraph "Memory Managers"
        BM["BlockManager"]
        EMM["EpisodicMemoryManager"]
        SMM["SemanticMemoryManager"]
        PMM["ProceduralMemoryManager"]
        RMM["ResourceMemoryManager"]
        KMM["KnowledgeMemoryManager"]
    end
    
    subgraph "Cache Layer (Redis)"
        RedisHash["Hash Indexes (blocks, messages)"]
        RedisJSON["JSON+Vector Indexes (memory tables)"]
    end
    
    subgraph "Persistence Layer (PostgreSQL)"
        PGTables["PostgreSQL Tables"]
        PGVector["pgvector Extension"]
        FullText["Full-Text Search (ts_rank_cd)"]
    end
    
    Core --> BM
    Episodic --> EMM
    Semantic --> SMM
    Procedural --> PMM
    Resource --> RMM
    Knowledge --> KMM
    
    BM --> RedisHash
    EMM --> RedisJSON
    SMM --> RedisJSON
    PMM --> RedisJSON
    RMM --> RedisJSON
    KMM --> RedisJSON
    
    BM --> PGTables
    EMM --> PGTables
    SMM --> PGTables
    PMM --> PGTables
    RMM --> PGTables
    KMM --> PGTables
    
    RedisHash -.cache miss.-> PGTables
    RedisJSON -.cache miss.-> PGTables
    RedisJSON --> PGVector
    PGTables --> FullText
```

Sources: [mirix/server/server.py:486-490](), [mirix/database/redis_client.py:26-60](), [mirix/services/episodic_memory_manager.py:27-33]()

## Memory Types

MIRIX provides six specialized memory types, each with dedicated storage, search capabilities, and tool functions. All memory types except Core Memory support embedding-based vector search and full-text search.

### Memory Type Comparison Table

| Memory Type | Purpose | Key Fields | Manager Class | Storage |
|------------|---------|-----------|---------------|---------|
| Core | Agent identity & persona | `label`, `value`, `limit` | `BlockManager` | Redis Hash + PostgreSQL |
| Episodic | Time-based events | `occurred_at`, `event_type`, `actor`, `summary`, `details` | `EpisodicMemoryManager` | Redis JSON+Vector + PostgreSQL |
| Semantic | Concepts & facts | `name`, `summary`, `details`, `source` | `SemanticMemoryManager` | Redis JSON+Vector + PostgreSQL |
| Procedural | Step-by-step processes | `entry_type`, `summary`, `steps` | `ProceduralMemoryManager` | Redis JSON+Vector + PostgreSQL |
| Resource | Documents & files | `title`, `summary`, `resource_type`, `content` | `ResourceMemoryManager` | Redis JSON+Vector + PostgreSQL |
| Knowledge | Sensitive data | `entry_type`, `caption`, `secret_value`, `sensitivity` | `KnowledgeMemoryManager` | Redis JSON+Vector + PostgreSQL |

### Core Memory
Core memory stores agent identity information in fixed-size character-limited blocks managed by `BlockManager`. Uses Redis Hash for 40-60% faster operations.

**Tool Functions:**
- `core_memory_append()` - Append to blocks, with overflow detection [mirix/functions/function_sets/memory_tools.py:16-59]()
- `core_memory_rewrite()` - Replace entire block content [mirix/functions/function_sets/memory_tools.py:62-97]()

**Default Blocks:**
- `persona` - Agent personality (limit: 5000 chars)
- `human` - User information (limit: 5000 chars)

**Example Error Handling:**
```python
# core_memory_append returns error string if limit exceeded
error = core_memory_append(agent, agent_state, "persona", "very long text...")
if error:
    # Error format: "ERROR: Cannot append - would exceed {limit} character limit..."
    # Suggests using core_memory_rewrite to condense
```

Sources: [mirix/functions/function_sets/memory_tools.py:16-97](), [mirix/constants.py:18-19]()

### Episodic Memory
Episodic memory stores time-based events managed by `EpisodicMemoryManager`. Each event has 2 embedding vectors (summary, details) for semantic search, stored as 32KB per item in Redis JSON format.

**Schema Fields:**
- `occurred_at` - Event timestamp (required, used for temporal filtering)
- `event_type` - Category of event
- `actor` - Who performed the action (user, assistant)
- `summary` - Brief description with embedding
- `details` - Comprehensive information with embedding
- `user_id` - End-user who owns this memory
- `client_id` - Client application identifier
- `filter_tags` - Custom key-value pairs for data isolation

**Tool Functions:**
- `episodic_memory_insert(items: List[EpisodicEventForLLM])` - Add events [mirix/functions/function_sets/memory_tools.py:100-146]()
- `episodic_memory_merge(event_id, combined_summary, combined_details)` - Update event [mirix/functions/function_sets/memory_tools.py:149-184]()
- `episodic_memory_replace(event_ids, new_items)` - Replace or delete [mirix/functions/function_sets/memory_tools.py:187-243]()
- `check_episodic_memory(event_ids, timezone_str)` - Retrieve specific events [mirix/functions/function_sets/memory_tools.py:246-278]()

**Multi-Tenancy Support:**
- `filter_tags` automatically injected from agent context [mirix/functions/function_sets/memory_tools.py:116-143]()
- `occurred_at` can be overridden via API parameter [mirix/functions/function_sets/memory_tools.py:120-129]()

**Redis Caching:**
- Cache key: `episodic:{event_id}` [mirix/database/redis_client.py:51]()
- TTL: `settings.redis_ttl_default` [mirix/services/episodic_memory_manager.py:213]()
- Index: `idx:episodic_memory` with JSON+Vector fields [mirix/database/redis_client.py:38]()

Sources: [mirix/functions/function_sets/memory_tools.py:100-278](), [mirix/services/episodic_memory_manager.py:128-220]()

### Procedural Memory
Procedural memory stores step-by-step processes managed by `ProceduralMemoryManager`. Each procedure has 2 embedding vectors (summary, steps) stored as 32KB per item in Redis.

**Schema Fields:**
- `entry_type` - Process category
- `summary` - Description with embedding
- `steps` - JSON array of ordered action steps with embedding
- `user_id` - End-user owner
- `filter_tags` - Data isolation tags

**Tool Functions:**
- `procedural_memory_insert(items: List[ProceduralMemoryItemBase])` - Add procedures with duplicate detection [mirix/functions/function_sets/memory_tools.py:400-470]()
- `procedural_memory_update(old_ids, new_items)` - Replace or delete [mirix/functions/function_sets/memory_tools.py:473-514]()

**Duplicate Detection:**
The insert function checks existing procedures by `summary` and `steps` to prevent redundant entries [mirix/functions/function_sets/memory_tools.py:426-444]().

**Redis Caching:**
- Cache key: `procedural:{procedure_id}` [mirix/database/redis_client.py:53]()
- Index: `idx:procedural_memory` with JSON+Vector fields [mirix/database/redis_client.py:40]()

Sources: [mirix/functions/function_sets/memory_tools.py:400-514](), [mirix/services/procedural_memory_manager.py:29-35]()

### Resource Memory
Resource memory stores documents and files managed by `ResourceMemoryManager`. Each resource has 1 embedding vector (summary) stored as 16KB per item in Redis.

**Schema Fields:**
- `title` - Resource name (checked for duplicates)
- `summary` - Brief description with embedding
- `resource_type` - Category (documentation, reference, etc.)
- `content` - Full resource content (no embedding)
- `user_id` - End-user owner
- `filter_tags` - Data isolation tags

**Tool Functions:**
- `resource_memory_insert(items: List[ResourceMemoryItemBase])` - Add resources with duplicate detection [mirix/functions/function_sets/memory_tools.py:281-355]()
- `resource_memory_update(old_ids, new_items)` - Replace or delete [mirix/functions/function_sets/memory_tools.py:358-397]()

**Duplicate Detection:**
Checks existing resources by `title`, `summary`, and `content` to prevent redundant entries [mirix/functions/function_sets/memory_tools.py:310-328]().

**Redis Caching:**
- Cache key: `resource:{resource_id}` [mirix/database/redis_client.py:54]()
- Index: `idx:resource_memory` with JSON+Vector field [mirix/database/redis_client.py:41]()

Sources: [mirix/functions/function_sets/memory_tools.py:281-397](), [mirix/services/resource_memory_manager.py:29-35]()

### Knowledge Memory
Knowledge memory stores sensitive information managed by `KnowledgeMemoryManager`. Each item has 1 embedding vector (caption) stored as 16KB per item in Redis.

**Schema Fields:**
- `entry_type` - Type of sensitive information
- `caption` - Description with embedding
- `source` - Origin of the information
- `sensitivity` - Security level (low, medium, high) for filtering
- `secret_value` - The sensitive content (no embedding)
- `user_id` - End-user owner
- `filter_tags` - Data isolation tags

**Tool Functions:**
- `knowledge_insert(items: List[KnowledgeItemBase])` - Add sensitive data with duplicate detection [mirix/functions/function_sets/memory_tools.py:681-754]()
- `knowledge_update(old_ids, new_items)` - Replace or delete [mirix/functions/function_sets/memory_tools.py:757-800]()

**Duplicate Detection:**
Checks existing knowledge by `caption`, `source`, and `secret_value` [mirix/functions/function_sets/memory_tools.py:708-726]().

**Redis Caching:**
- Cache key: `knowledge:{knowledge_id}` [mirix/database/redis_client.py:55]()
- Index: `idx:knowledge` with JSON+Vector field [mirix/database/redis_client.py:42]()

Sources: [mirix/functions/function_sets/memory_tools.py:681-800](), [mirix/constants.py:119]()

### Semantic Memory
Semantic memory stores conceptual knowledge managed by `SemanticMemoryManager`. Each item has 3 embedding vectors (name, summary, details) stored as 48KB per item in Redis - the largest memory type.

**Schema Fields:**
- `name` - Concept or entity name with embedding
- `summary` - Brief description with embedding
- `details` - Comprehensive information with embedding
- `source` - Information origin
- `user_id` - End-user owner
- `filter_tags` - Data isolation tags

**Tool Functions:**
- `semantic_memory_insert(items: List[SemanticMemoryItemBase])` - Add concepts with duplicate detection [mirix/functions/function_sets/memory_tools.py:550-622]()
- `semantic_memory_update(old_semantic_item_ids, new_items)` - Replace or delete [mirix/functions/function_sets/memory_tools.py:625-678]()
- `check_semantic_memory(semantic_item_ids, timezone_str)` - Retrieve specific concepts [mirix/functions/function_sets/memory_tools.py:517-547]()

**Duplicate Detection:**
Checks existing items by `name`, `summary`, and `details` [mirix/functions/function_sets/memory_tools.py:576-595]().

**Redis Caching:**
- Cache key: `semantic:{semantic_id}` [mirix/database/redis_client.py:52]()
- Index: `idx:semantic_memory` with JSON+3 Vector fields [mirix/database/redis_client.py:39]()

Sources: [mirix/functions/function_sets/memory_tools.py:517-678](), [mirix/services/semantic_memory_manager.py:29-35]()

## Memory Tool Functions

Memory updates are performed through tool functions that agents call during execution. The system provides a hierarchical triggering mechanism and direct memory manipulation functions.

### Memory Triggering Functions

**`trigger_memory_update(user_message, memory_types: List[str])`**
Used by meta memory agent to delegate memory updates to specialized agents [mirix/functions/function_sets/memory_tools.py:905-1015]().

**Supported memory types:**
- `"core"` → `core_memory_agent`
- `"episodic"` → `episodic_memory_agent`
- `"semantic"` → `semantic_memory_agent`
- `"procedural"` → `procedural_memory_agent`
- `"resource"` → `resource_memory_agent`
- `"knowledge"` → `knowledge_memory_agent`

**Process flow:**
```mermaid
graph LR
    MetaAgent["meta_memory_agent"] --> TriggerFn["trigger_memory_update()"]
    TriggerFn --> AgentMgr["AgentManager.list_agents()"]
    AgentMgr --> FindAgent["Find agent by agent_type"]
    FindAgent --> SendMsg["server.send_messages()"]
    SendMsg --> SpecAgent["Specialized Memory Agent"]
    SpecAgent --> ToolFn["episodic_memory_insert, etc."]
```

**Tool constants:**
The system defines tool sets for each agent type in `mirix/constants.py`:
- `META_MEMORY_TOOLS = ["trigger_memory_update"]` [mirix/constants.py:130]()
- `EPISODIC_MEMORY_TOOLS = ["episodic_memory_insert", "episodic_memory_merge", ...]` [mirix/constants.py:111-116]()
- `SEMANTIC_MEMORY_TOOLS = ["semantic_memory_insert", "semantic_memory_update", ...]` [mirix/constants.py:120-124]()

Sources: [mirix/functions/function_sets/memory_tools.py:905-1015](), [mirix/constants.py:111-146]()

### Filter Tags and Multi-Tenancy

All memory tool functions automatically inject `filter_tags`, `client_id`, and `user_id` from the agent context:

```python
# Example from episodic_memory_insert
filter_tags = getattr(self, 'filter_tags', None)  # From agent instance
user_id = getattr(self, 'user_id', None)  # From agent instance
client_id = actor.id  # From actor parameter
```

**Data isolation hierarchy:**
1. `organization_id` - Top-level tenant boundary (hard filter in queries)
2. `filter_tags.scope` - Client application scope (e.g., "project_alpha")
3. `user_id` - End-user identifier for per-user privacy

Sources: [mirix/functions/function_sets/memory_tools.py:116-143](), [mirix/functions/function_sets/memory_tools.py:299-302]()

## Memory Search and Retrieval

Memory managers provide unified search interfaces with three primary methods: `bm25` (PostgreSQL full-text), `embedding` (vector similarity), and `string_match` (substring). Redis caching provides 10-40x faster searches for memory types with embeddings.

### Search Methods

**PostgreSQL BM25 (Recommended for Text Search):**
Uses `ts_rank_cd` for BM25-like ranking with PostgreSQL's native full-text search [mirix/services/episodic_memory_manager.py:796-866]().

```python
# Example: Episodic memory BM25 search
results = episodic_memory_manager.list_episodic_memory(
    agent_state=agent_state,
    user=user,
    query="machine learning",
    search_method='bm25',  # PostgreSQL native full-text
    search_field='summary',  # or 'details', 'actor', 'event_type'
    limit=10
)
```

**Vector Embedding Search:**
Uses cosine similarity via pgvector or Redis vector search [mirix/services/semantic_memory_manager.py:458-555]().

**Search Method Routing:**
```mermaid
graph TB
    Query["Search Query + Method"]
    
    Query --> CheckCache{"Redis Available?"}
    CheckCache -->|Yes| UseRedis["Redis Search<br/>(10-40x faster)"]
    CheckCache -->|No| UsePG["PostgreSQL Search"]
    
    UseRedis --> Method{"Search Method?"}
    UsePG --> Method
    
    Method --> BM25["'bm25'<br/>ts_rank_cd full-text"]
    Method --> Embed["'embedding'<br/>Vector similarity"]
    Method --> String["'string_match'<br/>ILIKE substring"]
    
    BM25 --> Results["Ranked Results"]
    Embed --> Results
    String --> Results
```

**BM25 Implementation:**
- Splits query into tokens and creates `tsquery` with AND/OR logic
- Uses weighted fields (e.g., name='A', summary='B', details='C') [mirix/services/semantic_memory_manager.py:263-277]()
- Falls back to OR logic if AND returns insufficient results [mirix/services/semantic_memory_manager.py:280-334]()

**Vector Search Implementation:**
- Computes query embedding via `embedding_model` [mirix/services/episodic_memory_manager.py:1013-1017]()
- Uses cosine distance with `<=>` operator for pgvector [mirix/services/episodic_memory_manager.py:1023-1043]()
- Redis provides faster KNN search via `FT.SEARCH` [mirix/database/redis_client.py:683-763]()

Sources: [mirix/services/episodic_memory_manager.py:736-866](), [mirix/services/semantic_memory_manager.py:195-412]()

### Search Parameters by Memory Type

Each `list_*` method supports consistent search parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | `str` | Search query text |
| `search_method` | `str` | `'bm25'`, `'embedding'`, `'string_match'`, `'fuzzy_match'` |
| `search_field` | `str` | Specific field or empty for all fields |
| `limit` | `int` | Maximum results (default: 50) |
| `use_cache` | `bool` | Try Redis cache first (default: `True`) |
| `filter_tags` | `dict` | Filter by tags (e.g., `{"scope": "project_alpha"}`) |
| `start_date` | `datetime` | Filter by time range (episodic only) |
| `end_date` | `datetime` | Filter by time range (episodic only) |

**Searchable Fields by Memory Type:**

| Memory Type | Manager Method | Searchable Fields |
|-------------|----------------|-------------------|
| Episodic | `list_episodic_memory()` | `summary`, `details`, `actor`, `event_type` |
| Semantic | `list_semantic_items()` | `name`, `summary`, `details`, `source` |
| Procedural | `list_procedures()` | `summary`, `steps`, `entry_type` |
| Resource | `list_resources()` | `title`, `summary`, `content`, `resource_type` |
| Knowledge | `list_knowledge()` | `caption`, `secret_value` (filtered by `sensitivity`) |

**Example with Filter Tags:**
```python
# Search episodic memory for specific user with scope filtering
results = episodic_memory_manager.list_episodic_memory(
    agent_state=agent_state,
    user=user,
    query="project meeting",
    search_method='bm25',
    limit=10,
    filter_tags={"scope": "project_alpha"},  # Filter by client scope
    start_date=datetime(2025, 11, 1),
    end_date=datetime(2025, 11, 30)
)
```

Sources: [mirix/services/episodic_memory_manager.py:736-866](), [mirix/services/semantic_memory_manager.py:458-555](), [mirix/services/resource_memory_manager.py:393-518]()

### Redis Cache Performance

Redis caching provides significant performance improvements for memory search:

**Performance Gains:**
- Vector search: **10-40x faster** than PostgreSQL pgvector [mirix/database/redis_client.py:1-13]()
- Block/message operations: **40-60% faster** via Hash storage [mirix/database/redis_client.py:1-13]()

**Cache Strategy:**
1. **Read Path**: Try Redis first, fall back to PostgreSQL on miss [mirix/services/episodic_memory_manager.py:149-180]()
2. **Write Path**: Write to PostgreSQL, then populate Redis [mirix/services/episodic_memory_manager.py:328-331]()
3. **TTL**: Configurable via `settings.redis_ttl_default` [mirix/services/episodic_memory_manager.py:213]()

**Redis Index Types:**
- Hash indexes for blocks, messages (no embeddings) [mirix/database/redis_client.py:244-313]()
- JSON+Vector indexes for memory tables (with embeddings) [mirix/database/redis_client.py:315-534]()

Sources: [mirix/database/redis_client.py:26-238](), [mirix/services/episodic_memory_manager.py:128-220]()

## SDK and Programmatic Interface

The memory system provides both high-level SDK interfaces and direct agent interaction methods for different use cases.

### Mirix SDK Interface

The `Mirix` class provides a simplified interface for common memory operations:

**Core Methods:**
- `add(content, **kwargs)` - Add information to memory with immediate processing
- `chat(message, **kwargs)` - Query the agent without memorization
- `save(path)` - Create backup of entire memory state
- `load(path)` - Restore from backup
- `clear_conversation_history()` - Reset chat history while preserving memories

**Example Usage:**
```python
from mirix import Mirix

memory_agent = Mirix(api_key="your-api-key")
memory_agent.add("The meeting is scheduled for 3pm tomorrow")
response = memory_agent.chat("When is my meeting?")
```

Sources: [mirix/sdk.py:15-441]()

### Direct Agent Interaction

For advanced use cases, direct interaction with memory agents provides full control:

**Memory Tool Functions:**
- `trigger_memory_update()` - Route content to specific memory types
- `trigger_memory_update_with_instruction()` - Add specific instructions
- Memory-specific functions: `episodic_memory_insert()`, `semantic_memory_update()`, etc.

**Message Queue System:**
The `MessageQueue` class handles parallel processing of memory updates:
- Queued message delivery to prevent conflicts  
- Parallel execution across memory agents
- Progress tracking with `tqdm` integration

Sources: [mirix/functions/function_sets/memory_tools.py:404-586](), [mirix/agent/message_queue.py]()

### AgentWrapper Integration

The `AgentWrapper` serves as the primary orchestrator integrating all memory components:

**Memory-Related Initialization:**
- Creates all six memory agents with proper configurations
- Initializes `TemporaryMessageAccumulator` for content buffering
- Sets up model-specific upload managers (Gemini file handling)
- Configures timezone and persona settings

**Key Memory Methods:**
- `send_message()` with `memorizing=True` for memory storage
- `absorb_content_into_memory()` for processing accumulated content  
- `set_model()` and `set_memory_model()` for LLM configuration

Sources: [mirix/agent/agent_wrapper.py:96-262](), [mirix/agent/agent_wrapper.py:809-925]()

---


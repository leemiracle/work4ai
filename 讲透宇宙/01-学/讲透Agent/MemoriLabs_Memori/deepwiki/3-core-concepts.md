<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/__init__.py](memori/__init__.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



This page provides a deep dive into Memori's fundamental concepts and architectural design. It explains the three-dimensional attribution model, memory types and their scoping rules, the complete memory lifecycle from capture to retrieval, and the dual representation system using both vector embeddings and knowledge graphs.

For implementation details and code examples, see [Getting Started](#2). For specific integration guides, see [LLM Integrations](#4) and [Database Integrations](#5).

---

## Three-Dimensional Attribution Model

Memori organizes all memories using a three-dimensional attribution system. Every memory must be attributed along three orthogonal axes to enable precise context retrieval and memory scoping.

### Attribution Dimensions

```mermaid
graph TD
    subgraph Attribution["Attribution Dimensions"]
        ENTITY["Entity ID<br/>WHO: Person, place, or thing"]
        PROCESS["Process ID<br/>WHAT: Agent, program, or interaction"]
        SESSION["Session ID<br/>WHEN: Conversation group (auto-managed)"]
    end
    
    subgraph Tables["Database Tables"]
        E_TABLE["memori_entity"]
        P_TABLE["memori_process"]
        S_TABLE["memori_session"]
    end
    
    subgraph API["Memori API"]
        ATTR["mem.attribution(entity_id, process_id)"]
        NEW_SESS["mem.new_session()"]
        SET_SESS["mem.set_session(session_id)"]
        GET_SESS["mem.config.session_id"]
    end
    
    ENTITY --> E_TABLE
    PROCESS --> P_TABLE
    SESSION --> S_TABLE
    
    ATTR --> ENTITY
    ATTR --> PROCESS
    NEW_SESS --> SESSION
    SET_SESS --> SESSION
    GET_SESS --> SESSION
```

**Sources:** [README.md:72-100](), [docs/getting-started/basic-usage.md:37-167](), [docs/advanced-augmentation.md:42-52]()

### Attribution Properties

| Dimension | Purpose | Example Values | Scope | Management |
|-----------|---------|----------------|-------|------------|
| **Entity ID** | Identifies who the memory belongs to | `"user-123"`, `"customer-456"`, `"device-abc"` | User/customer/device | Developer-provided |
| **Process ID** | Identifies what created the memory | `"chatbot-v2"`, `"support-agent"`, `"analytics-bot"` | Application/agent | Developer-provided |
| **Session ID** | Groups related conversations | Auto-generated UUID | Conversation group | Auto-managed or manual |

**Sources:** [README.md:73-80](), [docs/getting-started/basic-usage.md:39-44]()

### Code Interface

The attribution system is accessed through the `Memori` class defined in [memori/__init__.py](). Setting attribution is required before any memories can be created:

```python
# Setting attribution (required)
mem.attribution(entity_id="user-123", process_id="my-app")

# Session management (optional - auto-managed by default)
mem.new_session()                    # Start new conversation group
session_id = mem.config.session_id   # Get current session
mem.set_session(session_id)          # Resume previous session
```

**Sources:** [README.md:78-100](), [docs/getting-started/basic-usage.md:145-167]()

---

## Memory Types and Scoping

Memori extracts eight distinct types of structured information from conversations. Memory types are **scoped differently** based on whether they describe the entity or the process.

### Memory Type Classification

```mermaid
graph LR
    subgraph EntityScoped["Entity-Scoped Memories"]
        FACTS["Facts<br/>memori_entity_fact"]
        PREFS["Preferences<br/>memori_entity_preference"]
        PEOPLE["People<br/>memori_entity_people"]
        EVENTS["Events<br/>memori_entity_event"]
    end
    
    subgraph ProcessScoped["Process-Scoped Memories"]
        SKILLS["Skills<br/>memori_process_skill"]
        RULES["Rules<br/>memori_process_rule"]
        ATTRS["Attributes<br/>memori_process_attribute"]
        RELS["Relationships<br/>memori_relationship"]
    end
    
    subgraph EntityTable["memori_entity<br/>(entity_id)"]
    end
    
    subgraph ProcessTable["memori_process<br/>(process_id)"]
    end
    
    EntityTable --> FACTS
    EntityTable --> PREFS
    EntityTable --> PEOPLE
    EntityTable --> EVENTS
    
    ProcessTable --> SKILLS
    ProcessTable --> RULES
    ProcessTable --> ATTRS
    ProcessTable --> RELS
```

**Sources:** [README.md:200-218](), [docs/advanced-augmentation.md:54-80](), [docs/getting-started/basic-usage.md:46-56]()

### Entity-Scoped Memory Types

These memory types describe characteristics and information **about the entity** (user, customer, device):

| Type | Purpose | Example | Table |
|------|---------|---------|-------|
| **Facts** | Objective information about the entity | "Uses PostgreSQL database", "Based in San Francisco" | `memori_entity_fact` |
| **Preferences** | User choices and likes/dislikes | "Prefers Python over JavaScript", "Likes minimal UI" | `memori_entity_preference` |
| **People** | Relationships with other people | "Works with Sarah on backend team" | `memori_entity_people` |
| **Events** | Important occurrences in entity's life | "Launched product on Nov 15", "Started new job Q1 2024" | `memori_entity_event` |

**Sources:** [README.md:211-215](), [docs/advanced-augmentation.md:54-64](), [docs/getting-started/basic-usage.md:46-56]()

### Process-Scoped Memory Types

These memory types describe characteristics and capabilities **of the process** (agent, bot, application):

| Type | Purpose | Example | Table |
|------|---------|---------|-------|
| **Skills** | Process capabilities and knowledge areas | "Can analyze SQL queries", "Knows AWS architecture" | `memori_process_skill` |
| **Rules** | Process constraints and guidelines | "Always validates input", "Never stores PII" | `memori_process_rule` |
| **Attributes** | Process characteristics | "Technical support bot", "Responds in formal tone" | `memori_process_attribute` |
| **Relationships** | Cross-entity relationships | Links between entities and processes | `memori_relationship` |

**Sources:** [README.md:210-217](), [docs/advanced-augmentation.md:66-71]()

### Storage Structure

All memory types share common fields:

- **Content**: The extracted memory text
- **Embedding**: 768-dimensional vector (using `all-mpnet-base-v2` model)
- **Mention Count**: Number of times referenced
- **Last Mentioned**: Timestamp of most recent mention
- **Created At**: Initial creation timestamp

**Sources:** [docs/advanced-augmentation.md:56-60]()

---

## Memory Lifecycle

Memories progress through a three-phase lifecycle: **Capture**, **Augmentation**, and **Retrieval**. The system is architected to maintain zero latency for end users by performing augmentation asynchronously.

### Complete Lifecycle Flow

```mermaid
stateDiagram-v2
    [*] --> Initialized: Memori(conn=factory)
    
    Initialized --> Attributed: mem.attribution(entity_id, process_id)
    
    state Attributed {
        [*] --> SessionActive
        SessionActive --> ConversationCapture: LLM call
        
        state ConversationCapture {
            [*] --> StoreMessage: Store user message
            StoreMessage --> ForwardToLLM: Forward to actual LLM
            ForwardToLLM --> StoreResponse: Store LLM response
            StoreResponse --> QueueAugmentation: Queue for processing
            QueueAugmentation --> [*]
        }
    }
    
    Attributed --> Augmenting: Async background process
    
    state Augmenting {
        [*] --> NER: Named Entity Recognition
        NER --> ExtractFacts: Extract structured memories
        ExtractFacts --> GenerateEmbeddings: all-mpnet-base-v2 (768-dim)
        GenerateEmbeddings --> BuildTriples: Build semantic triples
        BuildTriples --> UpdateKG: Update knowledge graph
        UpdateKG --> IndexVectors: Update FAISS index
        IndexVectors --> [*]
    }
    
    Augmenting --> MemoryReady
    
    state MemoryReady {
        [*] --> Available
        Available --> AutoRecall: Next LLM call (automatic)
        Available --> ManualRecall: mem.recall(query)
        AutoRecall --> Available
        ManualRecall --> Available
    }
    
    note right of Augmenting
        Zero latency -
        runs in background
    end note
```

**Sources:** [README.md:152-165](), [docs/advanced-augmentation.md:8-97](), [docs/getting-started/basic-usage.md:58-72]()

### Phase 1: Capture (Synchronous, Zero Latency)

The capture phase occurs synchronously during LLM calls but adds **no perceivable latency** to the end user. When an LLM client is registered via `.register()`, Memori wraps the client and intercepts all API calls.

**Capture Sequence:**

1. User application calls LLM via wrapped client
2. Memori intercepts and stores message in `memori_conversation_message` table
3. Request forwarded immediately to actual LLM (OpenAI, Anthropic, etc.)
4. LLM response received and stored in `memori_conversation_message` table
5. Response returned to user application
6. Conversation queued for background augmentation

**Database Tables Involved:**
- `memori_conversation`: Groups messages into conversations
- `memori_conversation_message`: Stores individual messages and responses
- `memori_session`: Links conversations to sessions

**Sources:** [README.md:64-70](), [docs/advanced-augmentation.md:27-41]()

### Phase 2: Augmentation (Asynchronous, Background)

After a conversation is captured, augmentation runs asynchronously in a background thread. This phase extracts structured information and builds indices for semantic search.

**Augmentation Pipeline:**

```mermaid
graph LR
    CONV["memori_conversation_message"] --> NER["Named Entity Recognition"]
    NER --> EXTRACT["Memory Extraction"]
    EXTRACT --> FACTS["Facts"]
    EXTRACT --> PREFS["Preferences"]
    EXTRACT --> SKILLS["Skills"]
    EXTRACT --> RULES["Rules"]
    EXTRACT --> PEOPLE["People"]
    EXTRACT --> EVENTS["Events"]
    
    FACTS --> EMBED["Generate Embeddings<br/>all-mpnet-base-v2<br/>768 dimensions"]
    PREFS --> EMBED
    SKILLS --> EMBED
    RULES --> EMBED
    PEOPLE --> EMBED
    EVENTS --> EMBED
    
    EMBED --> FAISS["FAISS Index<br/>Cosine Similarity"]
    
    NER --> TRIPLES["Semantic Triples<br/>Subject-Predicate-Object"]
    TRIPLES --> SUBJ["memori_subject"]
    TRIPLES --> PRED["memori_predicate"]
    TRIPLES --> OBJ["memori_object"]
    TRIPLES --> KG["memori_knowledge_graph"]
```

**Sources:** [docs/advanced-augmentation.md:54-84]()

**Augmentation Steps:**

1. **Named Entity Recognition (NER)**: Identifies entities, relationships, and semantic structure
2. **Memory Extraction**: Extracts facts, preferences, skills, rules, people, and events
3. **Embedding Generation**: Creates 768-dimensional vectors using `all-mpnet-base-v2` sentence transformer
4. **Knowledge Graph Construction**: Builds semantic triples (subject-predicate-object) and stores in graph tables
5. **Vector Indexing**: Updates FAISS index for fast cosine similarity search

**Database Tables Written:**
- `memori_entity_fact`, `memori_entity_preference`, `memori_entity_people`, `memori_entity_event`
- `memori_process_skill`, `memori_process_rule`, `memori_process_attribute`
- `memori_subject`, `memori_predicate`, `memori_object`, `memori_knowledge_graph`

**Sources:** [docs/advanced-augmentation.md:54-84](), [README.md:52-53]()

### Phase 3: Retrieval (Automatic and Manual)

Once memories are augmented, they become available for retrieval through two mechanisms: **automatic context injection** and **manual recall API**.

#### Automatic Retrieval

By default, Memori automatically enhances LLM calls with relevant context:

1. Intercept outbound LLM call
2. Extract query intent from user message
3. Generate query embedding (768-dim)
4. Perform FAISS vector similarity search against stored memory embeddings
5. Retrieve top N most relevant memories (ranked by cosine similarity)
6. Inject memories into system prompt before forwarding to LLM
7. LLM receives enhanced context automatically

**Sources:** [docs/advanced-augmentation.md:82-85](), [docs/getting-started/basic-usage.md:110-142]()

#### Manual Retrieval

The `mem.recall()` API enables explicit memory retrieval for custom workflows:

```python
# Semantic search across memories
facts = mem.recall("What are my coding preferences?", limit=5)

# Returns list of dictionaries with:
# - content: Memory text
# - similarity: Cosine similarity score (0-1)
# - created_at: Timestamp
# - mention_count: Number of references
```

**Use cases for manual recall:**
- Building custom context for prompts
- Displaying memories in UI
- Debugging what the system learned
- Filtering memories by criteria
- Non-LLM workflows requiring memory access

**Sources:** [docs/getting-started/basic-usage.md:110-189]()

---

## Semantic Search Architecture

Memori implements semantic search using vector embeddings and FAISS (Facebook AI Similarity Search) for efficient nearest-neighbor retrieval.

### Embedding Pipeline

```mermaid
graph TD
    INPUT["Memory Content<br/>(text)"] --> TOKENIZE["Tokenization"]
    TOKENIZE --> MODEL["all-mpnet-base-v2<br/>Sentence Transformer"]
    MODEL --> EMBED["768-dimensional Vector<br/>Float32 array"]
    EMBED --> NORMALIZE["L2 Normalization"]
    NORMALIZE --> STORE["Store in database<br/>+ memory type table"]
    NORMALIZE --> INDEX["FAISS Index<br/>IndexFlatIP (Inner Product)"]
    
    QUERY["Query Text"] --> TOKENIZE
    
    INDEX --> SEARCH["Cosine Similarity Search"]
    SEARCH --> RANK["Ranked Results"]
    RANK --> TOPN["Top N Memories"]
```

**Sources:** [docs/advanced-augmentation.md:56-60](), [docs/getting-started/basic-usage.md:183-189](), [README.md:57]()

### Embedding Model

- **Model**: `all-mpnet-base-v2` (sentence-transformers)
- **Dimensions**: 768
- **Output**: L2-normalized float32 vectors
- **Similarity Metric**: Cosine similarity (via inner product on normalized vectors)

The model is downloaded and cached on first use. To pre-cache, run: `python -m memori setup`

**Sources:** [README.md:104-110](), [docs/cli.md:45-50]()

### FAISS Indexing

FAISS provides in-memory vector search for sub-millisecond retrieval:

- **Index Type**: `IndexFlatIP` (Inner Product on normalized vectors = Cosine Similarity)
- **Search Algorithm**: Exhaustive search (exact nearest neighbors)
- **Storage**: In-memory during recall operations
- **Rebuild**: Index rebuilt from database on `mem.recall()` calls

**Retrieval Flow:**

1. Query text → embedding (768-dim vector)
2. Search FAISS index for K nearest neighbors
3. Retrieve top N memories by similarity score
4. Return with similarity scores (0.0 to 1.0)

**Sources:** [docs/advanced-augmentation.md:82-85](), [README.md:57]()

---

## Knowledge Graph Construction

Parallel to vector embeddings, Memori builds a structured knowledge graph using semantic triples extracted via Named Entity Recognition (NER).

### Semantic Triple Structure

```mermaid
graph LR
    MESSAGE["Conversation Message"] --> NER["Named Entity Recognition"]
    
    NER --> TRIPLE["Semantic Triple"]
    
    TRIPLE --> SUBJ["Subject"]
    TRIPLE --> PRED["Predicate"]
    TRIPLE --> OBJ["Object"]
    
    SUBJ --> SUBJ_TABLE["memori_subject<br/>Unique subjects"]
    PRED --> PRED_TABLE["memori_predicate<br/>Unique predicates"]
    OBJ --> OBJ_TABLE["memori_object<br/>Unique objects"]
    
    SUBJ_TABLE --> KG["memori_knowledge_graph"]
    PRED_TABLE --> KG
    OBJ_TABLE --> KG
    
    KG --> FACT["Entity Facts"]
    KG --> PREF["Entity Preferences"]
    KG --> SKILL["Process Skills"]
```

**Sources:** [docs/advanced-augmentation.md:72-81]()

### Triple Extraction Process

1. **NER Analysis**: Conversation text analyzed to identify entities and relationships
2. **Triple Generation**: Extracted relationships expressed as (subject, predicate, object) tuples
3. **Deduplication**: Subjects, predicates, and objects stored as unique entries
4. **Graph Storage**: Triples stored in `memori_knowledge_graph` linking to unique entity tables
5. **Memory Generation**: Triples used to generate facts, preferences, skills, etc.

**Example Extraction:**

| Input | Subject | Predicate | Object |
|-------|---------|-----------|--------|
| "I use PostgreSQL for databases" | "I" | "use" | "PostgreSQL" |
| "I prefer clean code" | "I" | "prefer" | "clean code" |
| "The bot can analyze SQL" | "bot" | "can analyze" | "SQL" |

**Database Schema:**

- `memori_subject`: Unique subject entities
- `memori_predicate`: Unique relationship types
- `memori_object`: Unique object entities  
- `memori_knowledge_graph`: Links subjects, predicates, and objects with attribution

**Sources:** [docs/advanced-augmentation.md:72-81]()

### Graph vs. Vector Dual Representation

Memori maintains **two parallel representations** of memories:

| Aspect | Vector Embeddings | Knowledge Graph |
|--------|------------------|-----------------|
| **Purpose** | Semantic similarity search | Structured reasoning |
| **Structure** | 768-dim float vectors | Subject-predicate-object triples |
| **Query Method** | Cosine similarity | Graph traversal |
| **Strength** | Fuzzy matching, semantic understanding | Precise relationships, logical queries |
| **Storage** | FAISS index + database | Normalized relational tables |
| **Use Case** | Context retrieval for LLMs | Future: explicit relationship queries |

**Current Implementation**: Vector embeddings are actively used for automatic context injection. Knowledge graph is built and stored for future structured query capabilities.

**Sources:** [docs/advanced-augmentation.md:72-85](), [README.md:57-58]()

---

## Attribution and Scoping Rules

Understanding how attribution affects memory scope is critical for correct system behavior.

### Scoping Rules

```mermaid
graph TD
    ENTITY["Entity: user-123"] --> E_FACTS["Facts about user-123"]
    ENTITY --> E_PREFS["Preferences of user-123"]
    ENTITY --> E_PEOPLE["People known by user-123"]
    ENTITY --> E_EVENTS["Events in user-123's life"]
    
    PROCESS["Process: chatbot-v2"] --> P_SKILLS["Skills of chatbot-v2"]
    PROCESS --> P_RULES["Rules for chatbot-v2"]
    PROCESS --> P_ATTRS["Attributes of chatbot-v2"]
    
    SESSION["Session: abc-123"] --> CONV["Conversations in session"]
    CONV --> MSG["Messages in conversation"]
    
    E_FACTS -.->|"Recalled for"| ENTITY
    P_SKILLS -.->|"Recalled for"| PROCESS
    CONV -.->|"Grouped by"| SESSION
```

**Key Rules:**

1. **Entity-scoped memories** (facts, preferences, people, events) are **retrieved only for that specific entity**
2. **Process-scoped memories** (skills, rules, attributes) are **retrieved only for that specific process**
3. **Cross-entity isolation**: User A's facts are never recalled for User B
4. **Cross-process isolation**: Bot A's skills are never recalled for Bot B
5. **Sessions group conversations** but don't affect memory retrieval scope

**Sources:** [docs/getting-started/basic-usage.md:39-44](), [docs/advanced-augmentation.md:42-52]()

### Memory Matching Logic

When a new LLM call is made, Memori retrieves relevant context using:

1. **Entity match**: Only memories attributed to current `entity_id`
2. **Process match**: Only memories attributed to current `process_id`  
3. **Semantic relevance**: Top N memories by embedding similarity to query
4. **Combined ranking**: Intersection of entity scope, process scope, and semantic relevance

This ensures users only see their own information, and each process operates within its defined capabilities.

**Sources:** [docs/advanced-augmentation.md:82-85](), [docs/getting-started/basic-usage.md:145-154]()

---

## Configuration and Management

### Memori Class API

The `Memori` class in [memori/__init__.py]() serves as the central orchestrator:

| Method | Purpose | Required |
|--------|---------|----------|
| `Memori(conn=factory)` | Initialize with database connection factory | Yes |
| `.attribution(entity_id, process_id)` | Set entity and process attribution | Yes (before LLM calls) |
| `.new_session()` | Start new session | Optional (auto-managed) |
| `.set_session(session_id)` | Resume specific session | Optional |
| `.recall(query, limit)` | Manual memory retrieval | Optional |
| `.config.session_id` | Get current session ID | Read-only |
| `.config.storage.build()` | Create/update database schema | Once per deployment |

**Sources:** [README.md:116-150]()

### Configuration Object

The `.config` attribute provides access to:

- **session_id**: Current active session UUID
- **storage**: Storage manager for schema operations
- Attribution settings (entity_id, process_id)

**Sources:** [README.md:95-100](), [docs/getting-started/basic-usage.md:159-167]()

---

## Summary

Memori's core concepts form a cohesive system:

1. **Three-dimensional attribution** (entity, process, session) provides precise memory scoping
2. **Eight memory types** capture different aspects of entity and process characteristics
3. **Three-phase lifecycle** (capture, augmentation, retrieval) maintains zero latency through async processing
4. **Dual representation** using vector embeddings and knowledge graphs enables both semantic and structured reasoning
5. **Automatic context injection** transparently enhances LLM calls with relevant memories

Understanding these concepts is essential for effectively integrating Memori into applications. For implementation details, see [Getting Started](#2). For API reference, see [API Reference](#10).

**Sources:** [README.md:1-285](), [docs/advanced-augmentation.md:1-109](), [docs/getting-started/basic-usage.md:1-189]()

---


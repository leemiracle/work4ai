<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 7 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/locomo/_run_impl.py](benchmarks/locomo/_run_impl.py)
- [memori/_config.py](memori/_config.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)
- [memori/memory/recall.py](memori/memory/recall.py)
- [tests/memory/test_recall.py](tests/memory/test_recall.py)
- [tests/memory/test_recall_eval_harness.py](tests/memory/test_recall_eval_harness.py)

</details>



This document provides an overview of Memori's advanced capabilities that enable intelligent, context-aware AI interactions. These features operate asynchronously in the background to enhance memories without adding latency to LLM calls.

For detailed information on specific advanced features, see:
- Advanced Augmentation service details: [Advanced Augmentation](#7.1)
- Manual memory retrieval: [Recall API](#7.2)
- Semantic triple storage: [Knowledge Graph](#7.3)
- Embedding generation and similarity search: [Vector Search and Embeddings](#7.4)

## Overview of Advanced Capabilities

Memori provides four interconnected advanced features that work together to create a comprehensive memory system:

| Feature | Purpose | Implementation | Output |
|---------|---------|----------------|--------|
| **Advanced Augmentation** | Extract structured information from conversations | Background API service | Facts, preferences, skills, rules, events, attributes, people, relationships |
| **Recall API** | Semantic search across memories | Vector similarity using FAISS | Ranked list of relevant memories |
| **Knowledge Graph** | Store relationships between entities | Subject-predicate-object triples | Queryable semantic graph |
| **Vector Search** | Enable similarity-based retrieval | 768-dimensional embeddings | Cosine similarity scores |

Sources: [README.md:50-61](), [docs/advanced-augmentation.md:1-109]()

## Architecture: Zero-Latency Design

**Diagram: Advanced Features Data Flow and Code Components**

```mermaid
graph TB
    subgraph "LLM Wrapper Layer"
        OpenAIWrapper["memori/llm/clients/oss/openai"]
        AnthropicWrapper["memori/llm/clients/oss/anthropic"]
        GoogleWrapper["memori/llm/clients/oss/google"]
    end
    
    subgraph "Storage Manager"
        StorageManager["memori/storage/manager.py"]
        DBAdapters["memori/storage/adapters/"]
    end
    
    subgraph "Augmentation Pipeline - Async"
        AugmentManager["memori/memory/augment.py"]
        MemoriAPI["memori/api/client.py<br/>MemoriAdvancedAugmentation"]
        EmbedService["sentence_transformers<br/>all-mpnet-base-v2"]
    end
    
    subgraph "Retrieval Systems"
        RecallAPI["memori.recall()<br/>method"]
        FAISSIndex["FAISS vector index<br/>cosine similarity"]
    end
    
    subgraph "Database Tables"
        ConvMsg["memori_conversation_message"]
        EntityFact["memori_entity_fact<br/>+ embedding[768]"]
        KnowledgeGraph["memori_knowledge_graph<br/>subject-predicate-object"]
        ProcessAttr["memori_process_attribute"]
    end
    
    OpenAIWrapper --> StorageManager
    AnthropicWrapper --> StorageManager
    GoogleWrapper --> StorageManager
    
    StorageManager --> ConvMsg
    StorageManager -.->|"async trigger"| AugmentManager
    
    AugmentManager --> MemoriAPI
    MemoriAPI --> EmbedService
    MemoriAPI --> EntityFact
    MemoriAPI --> KnowledgeGraph
    MemoriAPI --> ProcessAttr
    
    RecallAPI --> FAISSIndex
    FAISSIndex --> EntityFact
    
    EntityFact --> DBAdapters
    KnowledgeGraph --> DBAdapters
    ProcessAttr --> DBAdapters
```

The architecture ensures that conversation capture remains synchronous (immediate storage) while all enhancement operations occur asynchronously. This design prevents Advanced Augmentation from adding latency to user-facing LLM interactions.

Sources: [README.md:52-53](), [docs/advanced-augmentation.md:8-16]()

## Advanced Augmentation Service

Advanced Augmentation is an AI/ML-driven system that processes conversations to extract structured information. The service operates through the `MemoriAdvancedAugmentation` API client located in [memori/api/client.py]().

### How It Works

**Diagram: Augmentation Processing Pipeline**

```mermaid
sequenceDiagram
    participant Storage as "StorageManager"
    participant Augment as "memori/memory/augment.py"
    participant API as "MemoriAdvancedAugmentation"
    participant NER as "Named Entity Recognition"
    participant Embed as "sentence-transformers"
    participant DB as "Database Tables"
    
    Storage->>Augment: "Async trigger after message storage"
    Augment->>NER: "Extract entities from conversation"
    NER-->>Augment: "Subject-Predicate-Object triples"
    
    Augment->>API: "POST /augment with conversation"
    API->>API: "Extract facts, preferences, skills, rules"
    API->>Embed: "Generate 768-dim embeddings"
    Embed-->>API: "Vector embeddings"
    API-->>Augment: "Enhanced memory objects"
    
    Augment->>DB: "Store entity_fact with embedding"
    Augment->>DB: "Store knowledge_graph triples"
    Augment->>DB: "Store process_attribute"
```

The augmentation process runs in a background thread, triggered asynchronously after conversation messages are stored. This ensures zero latency impact on the LLM request-response cycle.

Sources: [docs/advanced-augmentation.md:8-27](), [README.md:200-219]()

### Memory Enhancement Types

Advanced Augmentation extracts eight types of structured information:

| Type | Scope | Table | Purpose |
|------|-------|-------|---------|
| **Facts** | Entity | `memori_entity_fact` | Objective information about the entity |
| **Preferences** | Entity | `memori_entity_fact` | User choices and likes/dislikes |
| **Skills** | Process | `memori_process_attribute` | Capabilities the process possesses |
| **Rules** | Process | `memori_process_attribute` | Constraints and guidelines for the process |
| **Events** | Entity | `memori_entity_fact` | Important occurrences in entity's timeline |
| **Attributes** | Process | `memori_process_attribute` | Characteristics of the process |
| **People** | Entity | `memori_entity_fact` | Relationships and people known to entity |
| **Relationships** | Entity | `memori_knowledge_graph` | Semantic connections between entities |

Each memory type is stored with a 768-dimensional embedding generated using the `all-mpnet-base-v2` sentence transformer model. The embeddings enable semantic similarity search for context retrieval.

Sources: [README.md:208-217](), [docs/advanced-augmentation.md:44-81]()

## Service Tiers and API Keys

**Diagram: Service Tier Architecture**

```mermaid
graph LR
    subgraph "Free Tier"
        FreeTier["IP-based rate limiting<br/>No API key required"]
    end
    
    subgraph "Developer Tier"
        APIKey["MEMORI_API_KEY<br/>environment variable"]
        DevTier["Increased rate limits<br/>Always free for developers"]
    end
    
    subgraph "CLI Management"
        SignUp["python -m memori sign-up"]
        Quota["python -m memori quota"]
    end
    
    FreeTier -->|"Rate limit exceeded"| SignUp
    SignUp --> APIKey
    APIKey --> DevTier
    DevTier --> Quota
```

Advanced Augmentation provides two service tiers:

| Tier | Authentication | Rate Limits | Cost |
|------|---------------|-------------|------|
| Free | IP address | Lower limits | Free |
| Developer | API key via `MEMORI_API_KEY` | Higher limits | Free |

To obtain an API key:

```bash
python -m memori sign-up <email_address>
```

Configure the API key:

```bash
export MEMORI_API_KEY=[api_key]
```

Check current quota usage:

```bash
python -m memori quota
```

Sources: [README.md:221-243](), [docs/cli.md:37-59]()

## Recall API

The Recall API provides programmatic access to stored memories through semantic search. While Memori automatically injects relevant context into LLM calls, the Recall API enables manual memory retrieval for custom workflows.

**Diagram: Recall API Flow**

```mermaid
graph TB
    Application["Application Code"]
    RecallMethod["mem.recall(query, limit)"]
    Embedding["Generate query embedding<br/>all-mpnet-base-v2"]
    FAISS["FAISS Index Search<br/>cosine similarity"]
    EntityFacts["memori_entity_fact table<br/>WHERE entity_id = ?"]
    Results["Sorted results by similarity"]
    
    Application --> RecallMethod
    RecallMethod --> Embedding
    Embedding --> FAISS
    FAISS --> EntityFacts
    EntityFacts --> Results
    Results --> Application
```

### Usage Example

The `recall()` method is available on the `Memori` instance:

```python
# Search for relevant facts
facts = mem.recall("What are my coding preferences?", limit=5)

for fact in facts:
    print(f"Fact: {fact['content']}")
    print(f"Similarity: {fact['similarity']:.4f}")
    print(f"Created: {fact['created_at']}")
```

The method returns memories ranked by cosine similarity to the query embedding. For detailed usage patterns, see [Recall API](#7.2).

Sources: [docs/getting-started/basic-usage.md:169-189](), [docs/advanced-augmentation.md:82-84]()

## Knowledge Graph

Memori constructs a knowledge graph by extracting semantic triples (subject-predicate-object) from conversations using named-entity recognition. These triples are stored in database tables that form a queryable graph structure.

### Schema Structure

**Diagram: Knowledge Graph Table Relationships**

```mermaid
erDiagram
    memori_knowledge_graph ||--|| memori_subject : "references"
    memori_knowledge_graph ||--|| memori_predicate : "references"
    memori_knowledge_graph ||--|| memori_object : "references"
    memori_knowledge_graph ||--|| memori_entity : "scoped to"
    
    memori_subject {
        string id PK
        string value
        timestamp created_at
    }
    
    memori_predicate {
        string id PK
        string value
        timestamp created_at
    }
    
    memori_object {
        string id PK
        string value
        timestamp created_at
    }
    
    memori_knowledge_graph {
        string id PK
        string entity_id FK
        string subject_id FK
        string predicate_id FK
        string object_id FK
        timestamp created_at
    }
```

The knowledge graph enables structured reasoning by representing relationships as explicit semantic triples. For example, the statement "User prefers Python for backend development" might be stored as:

- Subject: "User"
- Predicate: "prefers"
- Object: "Python for backend development"

This structure supports complex queries across entity relationships. For detailed information on knowledge graph construction and querying, see [Knowledge Graph](#7.3).

Sources: [docs/advanced-augmentation.md:72-80]()

## Vector Search and Embeddings

All memories stored by Advanced Augmentation are converted to 768-dimensional vector embeddings using the `all-mpnet-base-v2` sentence transformer model. These embeddings enable semantic similarity search through FAISS (Facebook AI Similarity Search).

### Embedding Pipeline

**Diagram: Embedding Generation and Indexing**

```mermaid
graph LR
    subgraph "Input"
        Memory["Fact or Attribute text"]
    end
    
    subgraph "Embedding Generation"
        Model["sentence-transformers<br/>all-mpnet-base-v2"]
        Vector["768-dimensional vector"]
    end
    
    subgraph "Storage"
        DBColumn["memori_entity_fact.embedding<br/>VECTOR(768)"]
    end
    
    subgraph "Indexing"
        FAISSBuild["FAISS index construction<br/>IndexFlatIP"]
    end
    
    subgraph "Search"
        Query["Query embedding"]
        Similarity["Cosine similarity search"]
        TopN["Top N results"]
    end
    
    Memory --> Model
    Model --> Vector
    Vector --> DBColumn
    DBColumn --> FAISSBuild
    Query --> Similarity
    FAISSBuild --> Similarity
    Similarity --> TopN
```

### Implementation Details

The embedding system operates in several phases:

1. **Generation**: When Advanced Augmentation extracts a fact or attribute, the text is passed to the `all-mpnet-base-v2` model to generate a 768-dimensional embedding vector
2. **Storage**: The embedding is stored in the `memori_entity_fact` or `memori_process_attribute` table alongside the text content
3. **Indexing**: FAISS builds an in-memory index using `IndexFlatIP` (inner product) for efficient similarity search
4. **Retrieval**: Query embeddings are compared against stored embeddings using cosine similarity, returning the top N most similar memories

The vector search system enables semantic rather than keyword-based retrieval. For example, "What are my favorite technologies?" will match facts about preferred programming languages, frameworks, and tools even if the word "favorite" never appeared in the original conversation.

For detailed information on the embedding model, FAISS configuration, and similarity scoring, see [Vector Search and Embeddings](#7.4).

Sources: [README.md:57](), [docs/advanced-augmentation.md:56-61](), [docs/getting-started/basic-usage.md:183-188]()

## Context Injection

Advanced Augmentation's primary purpose is to enhance LLM interactions by automatically injecting relevant context. When a wrapped LLM client receives a new request, Memori performs semantic search to find the most relevant memories and injects them into the system prompt.

### Injection Flow

**Diagram: Automatic Context Injection**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Wrapper as "LLM Wrapper"
    participant Recall as "Recall System"
    participant FAISS as "FAISS Index"
    participant LLM as "External LLM"
    
    App->>Wrapper: "client.chat.completions.create()"
    Wrapper->>Wrapper: "Extract user message"
    Wrapper->>Recall: "Find relevant context"
    Recall->>FAISS: "Vector similarity search"
    FAISS-->>Recall: "Top N facts (sorted by similarity)"
    Recall-->>Wrapper: "Relevant memories"
    Wrapper->>Wrapper: "Inject into system prompt"
    Note over Wrapper: "Enriched prompt with context"
    Wrapper->>LLM: "Forward enhanced request"
    LLM-->>Wrapper: "LLM response"
    Wrapper-->>App: "Return response"
```

The injection occurs transparently:

1. The LLM wrapper intercepts the outbound request
2. The most recent user message is extracted and embedded
3. FAISS performs similarity search against stored `entity_fact` embeddings
4. The top N most relevant facts are retrieved
5. Facts are formatted and prepended to the system prompt
6. The enhanced prompt is forwarded to the actual LLM

This process adds negligible latency (typically <50ms) because:
- Vector search with FAISS is highly optimized
- Only the top N facts are retrieved (default: 5-10)
- Embedding generation uses a lightweight model
- The injection occurs during the request preparation phase

Users never need to manually manage conversation history or context - Memori handles this automatically based on semantic relevance rather than recency.

Sources: [docs/advanced-augmentation.md:82-84](), [docs/getting-started/basic-usage.md:112-118]()

## Environment Setup

The Advanced Augmentation system requires downloading the sentence transformer model on first use. The `setup` command pre-caches this data to optimize performance.

```bash
python -m memori setup
```

Without running setup, the first execution of Memori will automatically download required models, causing a one-time delay. Subsequent executions will use the cached models.

The setup command:
- Downloads `all-mpnet-base-v2` model weights
- Caches the model in the local environment
- Verifies model integrity
- Prepares FAISS dependencies

For production deployments, include the setup command in your CI/CD pipeline or container build process to avoid first-run delays.

Sources: [README.md:102-110](), [docs/getting-started/basic-usage.md:9-17](), [docs/cli.md:44-51]()

---


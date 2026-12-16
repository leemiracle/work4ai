<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a high-level introduction to the Memori SDK, a memory fabric system for enterprise AI applications. It covers the system's purpose, architecture, and core components.

For detailed explanations of individual topics, see:
- [What is Memori?](#1.1) for conceptual introduction
- [Key Features](#1.2) for capability summary
- [Architecture Overview](#1.3) for detailed architectural diagrams
- [Getting Started](#2) for installation and setup
- [Core Concepts](#3) for fundamental concepts
- [LLM Integrations](#4) for provider-specific details
- [Database Integrations](#5) for datastore configuration

## Purpose

Memori is an open-source memory layer that plugs into existing AI applications to automatically capture, augment, and recall LLM interactions. It is LLM-agnostic, database-agnostic, and framework-agnostic, integrating seamlessly with infrastructure already in production.

The system intercepts LLM API calls, persists conversations with attribution metadata, extracts structured facts through Advanced Augmentation, and provides semantic search capabilities through the Recall API.

**Sources:** [README.md:1-10](), [docs/introduction.md:1-11]()

## Core Value Proposition

| Capability | Implementation |
|------------|----------------|
| **Zero Code Changes** | Wraps existing LLM clients via `.llm.register()` |
| **Universal LLM Support** | OpenAI, Anthropic, Google, xAI, Bedrock |
| **Universal Database Support** | PostgreSQL, MySQL, MongoDB, SQLite, CockroachDB, Oracle |
| **Framework Integration** | LangChain, Pydantic AI, Agno |
| **Zero Latency** | Augmentation runs asynchronously in background threads |
| **Enterprise Ready** | Type-safe, SQL-native, battle-tested |

**Sources:** [README.md:180-217](), [docs/introduction.md:36-46](), [pyproject.toml:6-27]()

## System Architecture

### Component Diagram

The following diagram shows the core classes and their relationships in the Memori system:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        LLMClient["LLM Client<br/>(OpenAI, Anthropic, etc.)"]
    end
    
    subgraph "Memori Core"
        MemoriClass["Memori"]
        ConfigClass["Config"]
        LLMRegistry["LLM.registry"]
        
        MemoriClass --> ConfigClass
        MemoriClass --> LLMRegistry
    end
    
    subgraph "LLM Integration"
        BaseClient["BaseClient"]
        BaseInvoke["BaseInvoke"]
        OpenAIWrapper["OpenAIClient"]
        AnthropicWrapper["AnthropicClient"]
        GoogleWrapper["GoogleClient"]
        
        LLMRegistry --> BaseClient
        BaseClient --> OpenAIWrapper
        BaseClient --> AnthropicWrapper
        BaseClient --> GoogleWrapper
        OpenAIWrapper --> BaseInvoke
        AnthropicWrapper --> BaseInvoke
        GoogleWrapper --> BaseInvoke
    end
    
    subgraph "Memory Management"
        MemoryManager["MemoryManager"]
        AugmentationManager["AugmentationManager"]
        RecallAPI["Recall"]
        
        BaseInvoke --> MemoryManager
        MemoryManager --> AugmentationManager
        MemoriClass --> RecallAPI
    end
    
    subgraph "Storage Layer"
        StorageManager["StorageManager"]
        SQLAdapter["SQLAdapter"]
        MongoAdapter["MongoAdapter"]
        DriverPG["PostgreSQLDriver"]
        DriverMySQL["MySQLDriver"]
        DriverMongo["MongoDBDriver"]
        DriverSQLite["SQLiteDriver"]
        
        MemoryManager --> StorageManager
        AugmentationManager --> StorageManager
        RecallAPI --> StorageManager
        StorageManager --> SQLAdapter
        StorageManager --> MongoAdapter
        SQLAdapter --> DriverPG
        SQLAdapter --> DriverMySQL
        SQLAdapter --> DriverSQLite
        MongoAdapter --> DriverMongo
    end
    
    subgraph "External Services"
        LLMProvider["LLM Provider APIs"]
        MemoriAPI["Memori Augmentation API"]
        Database["Database<br/>(PG/MySQL/Mongo/etc.)"]
    end
    
    App --> LLMClient
    LLMClient --> MemoriClass
    OpenAIWrapper -.intercepts.-> LLMProvider
    AnthropicWrapper -.intercepts.-> LLMProvider
    GoogleWrapper -.intercepts.-> LLMProvider
    AugmentationManager --> MemoriAPI
    DriverPG --> Database
    DriverMySQL --> Database
    DriverMongo --> Database
    DriverSQLite --> Database
```

**Sources:** [README.md:52-99](), [docs/features/architecture.md:8-36]()

## Data Flow

### LLM Interaction Lifecycle

The following sequence diagram shows how an LLM call flows through Memori using actual method names:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "client.chat.completions.create()"
    participant Invoke as "BaseInvoke._invoke()"
    participant LLM as "LLM Provider API"
    participant MemMgr as "MemoryManager.execute()"
    participant Storage as "StorageManager"
    participant AugMgr as "AugmentationManager.enqueue()"
    participant DB as "Database"
    
    App->>Client: "messages=[...]"
    Note over Client: "Wrapped by Memori.llm.register()"
    
    Client->>Invoke: "Intercept call"
    Invoke->>Invoke: "inject_conversation_messages()"
    Invoke->>Invoke: "inject_recalled_facts()"
    
    Invoke->>LLM: "Enhanced request"
    LLM-->>Invoke: "Response"
    
    rect rgb(240, 240, 240)
        Note over Invoke,DB: "Synchronous Storage"
        Invoke->>MemMgr: "payload with attribution"
        MemMgr->>Storage: "store_conversation()"
        MemMgr->>Storage: "store_messages()"
        Storage->>DB: "INSERT queries"
    end
    
    rect rgb(240, 240, 240)
        Note over Invoke,DB: "Asynchronous Augmentation"
        Invoke->>AugMgr: "AugmentationInput"
        Note over AugMgr: "Background thread pool"
        AugMgr->>AugMgr: "augmentation_async()"
        AugMgr->>DB: "Batch writes (entity_facts, knowledge_graph)"
    end
    
    Invoke-->>App: "Return response (unmodified)"
```

**Sources:** [README.md:70-83](), [docs/features/architecture.md:85-149]()

## Core Components

### Memori Class

The `Memori` class is the primary entry point. Located at [memori/__init__.py](), it provides:

- **`.llm.register(client)`** - Wraps LLM clients to intercept calls
- **`.attribution(entity_id, process_id)`** - Sets attribution metadata
- **`.new_session()`** - Creates new conversation session
- **`.set_session(session_id)`** - Restores previous session
- **`.recall(query, limit)`** - Semantic search over facts
- **`.config.storage.build()`** - Initializes database schema
- **`.augmentation.wait()`** - Blocks until background augmentation completes

**Sources:** [README.md:66-68](), [docs/getting-started/basic-usage.md:23-35]()

### LLM Registry and Adapters

The system uses a registry pattern to match LLM clients to appropriate wrappers:

| Provider | Client Class | Wrapper Class | Location |
|----------|-------------|---------------|----------|
| OpenAI | `openai.OpenAI` | `OpenAIClient` | `memori/llm/providers/openai/` |
| Anthropic | `anthropic.Anthropic` | `AnthropicClient` | `memori/llm/providers/anthropic/` |
| Google | `google.generativeai.GenerativeModel` | `GoogleClient` | `memori/llm/providers/google/` |
| xAI | `xai.XAI` | `XAIClient` | `memori/llm/providers/xai/` |
| Bedrock | `boto3.client('bedrock-runtime')` | `BedrockClient` | `memori/llm/providers/bedrock/` |

All wrappers extend `BaseClient` and `BaseInvoke` classes for consistent interception behavior.

**Sources:** [README.md:180-194](), [docs/introduction.md:38]()

### Storage System

The `StorageManager` class provides database-agnostic persistence through adapters and drivers:

#### Connection Methods

| Method | Description | Example |
|--------|-------------|---------|
| **SQLAlchemy** | `sessionmaker` factory | `sessionmaker(bind=engine)` |
| **DB API 2.0** | PEP 249 connections | `sqlite3.connect()` |
| **Django** | Django ORM connections | Django database routing |
| **PyMongo** | MongoDB database object | `MongoClient()['database']` |

#### Supported Drivers

- **PostgreSQL**: `psycopg` (binary) - `PostgreSQLDriver`
- **MySQL**: `pymysql` - `MySQLDriver`
- **MongoDB**: `pymongo` - `MongoDBDriver`
- **SQLite**: `sqlite3` - `SQLiteDriver`
- **CockroachDB**: `psycopg` - `CockroachDBDriver`
- **OceanBase**: `pyobvector` - OceanBase support via SQLAlchemy
- **Oracle**: `oracledb` - `OracleDriver`

**Sources:** [README.md:199-217](), [docs/features/databases.md:3-10](), [pyproject.toml:29-40]()

## Attribution System

Memories are organized across three dimensions:

```mermaid
graph LR
    Entity["entity_id<br/>(Person/User)"]
    Process["process_id<br/>(Agent/Program)"]
    Session["session_id<br/>(Conversation)"]
    
    Conversation["memori_conversation"]
    Messages["memori_conversation_message"]
    EntityFacts["memori_entity_fact"]
    ProcessAttrs["memori_process_attribute"]
    KnowledgeGraph["memori_knowledge_graph"]
    
    Entity --> Session
    Process --> Session
    Session --> Conversation
    Conversation --> Messages
    
    Entity -.describes.-> EntityFacts
    Process -.describes.-> ProcessAttrs
    Entity -.relationships.-> KnowledgeGraph
    Process -.relationships.-> KnowledgeGraph
```

### Attribution Flow

```python
# Set attribution before LLM calls
mem.attribution(entity_id="user-123", process_id="chatbot-v2")

# Attribution is automatically attached to all conversations
response = client.chat.completions.create(...)
```

All memories stored in the database include `entity_id`, `process_id`, and `session_id` for filtering and recall.

**Sources:** [README.md:122-150](), [docs/getting-started/basic-usage.md:37-44](), [docs/introduction.md:48-56]()

## Memory Types and Storage Schema

### Augmentation Types

Advanced Augmentation extracts structured information from conversations:

| Type | Storage Table | Description |
|------|---------------|-------------|
| **Facts** | `memori_entity_fact` | Objective information about entities |
| **Preferences** | `memori_entity_fact` | User choices and preferences |
| **Skills** | `memori_process_attribute` | Process capabilities |
| **Rules** | `memori_process_attribute` | Constraints and guidelines |
| **Events** | `memori_entity_fact` | Important occurrences |
| **People** | `memori_knowledge_graph` | Person entities |
| **Relationships** | `memori_knowledge_graph` | Subject-predicate-object triples |

### Database Schema

The system creates the following tables via `config.storage.build()`:

- **`memori_conversation`** - Groups messages into conversations
- **`memori_conversation_message`** - Raw LLM interaction messages
- **`memori_entity_fact`** - Facts about entities with 768-dim embeddings
- **`memori_process_attribute`** - Process-level attributes and skills
- **`memori_knowledge_graph`** - Semantic triples (subject-predicate-object)

**Sources:** [README.md:222-241](), [docs/getting-started/basic-usage.md:45-55](), [README.md:101-108]()

## Advanced Augmentation

The `AugmentationManager` class runs asynchronously in a background thread pool to extract structured information without adding latency to LLM calls.

### Process Flow

1. LLM interaction completes and is stored synchronously
2. Conversation payload is enqueued to `AugmentationManager`
3. Background thread calls Memori Augmentation API
4. Facts, preferences, skills, and relationships are extracted
5. Embeddings generated using `sentence-transformers/all-mpnet-base-v2`
6. Batch writes to database via `DbWriterRuntime`

### API Key Management

Advanced Augmentation is rate-limited by IP address without an API key. To obtain increased limits:

```bash
# Sign up via CLI
python -m memori sign-up email@example.com

# Set environment variable
export MEMORI_API_KEY="your-key"

# Check quota
python -m memori quota
```

For short-lived scripts, call `mem.augmentation.wait()` to block until background processing completes.

**Sources:** [README.md:78-83](), [README.md:242-268](), [docs/getting-started/quickstart.md:69-73]()

## Recall API

The `Recall` class provides semantic search over stored facts using vector embeddings.

### Recall Process

```mermaid
graph LR
    Query["Query string"]
    Embed["embed_texts()<br/>(all-mpnet-base-v2)"]
    Vector["768-dim vector"]
    FAISS["FAISS similarity search"]
    Results["Top N facts by cosine similarity"]
    
    Query --> Embed
    Embed --> Vector
    Vector --> FAISS
    FAISS --> Results
```

### Usage

```python
# Automatic recall (default)
# Memori automatically injects relevant facts into LLM context

# Manual recall (explicit)
facts = mem.recall("What are my coding preferences?", limit=5)
for fact in facts:
    print(f"{fact['content']} (similarity: {fact['similarity']:.2f})")
```

### Configuration

- **`config.recall_facts_limit`** - Maximum facts to return (default: 5)
- **`config.recall_relevance_threshold`** - Minimum similarity score (default: 0.1)
- **`config.recall_embeddings_limit`** - Maximum embeddings to load (default: 1000)

**Sources:** [docs/getting-started/basic-usage.md:124-203](), [docs/troubleshooting.md:338-369]()

## Getting Started

To use Memori in an application:

```python
import sqlite3
from memori import Memori
from openai import OpenAI

# 1. Define connection factory
def get_sqlite_connection():
    return sqlite3.connect("memori.db")

# 2. Initialize and register LLM client
client = OpenAI()
mem = Memori(conn=get_sqlite_connection).llm.register(client)

# 3. Set attribution
mem.attribution(entity_id="user-123", process_id="my-app")

# 4. Build schema (run once)
mem.config.storage.build()

# 5. Use normally - Memori automatically captures and recalls
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "My favorite color is blue."}]
)
```

For detailed setup instructions, see [Getting Started](#2).

**Sources:** [README.md:42-99](), [docs/getting-started/quickstart.md:40-100]()

## Development Infrastructure

The project uses modern Python tooling for development and CI/CD:

| Component | Tool | Purpose |
|-----------|------|---------|
| **Package Manager** | `uv` | Fast dependency resolution and environment management |
| **Linting** | `ruff` | Fast Python linter and formatter |
| **Testing** | `pytest` | Unit and integration tests |
| **Type Checking** | `pyright` | Static type analysis |
| **Security** | `bandit`, `pip-audit` | Security vulnerability scanning |
| **CI/CD** | GitHub Actions | Automated testing and PyPI publishing |

Docker Compose provides development databases (PostgreSQL, MySQL, MongoDB, OceanBase, Oracle) for integration testing.

**Sources:** [pyproject.toml:58-93](), [docker-compose.yml:1-145](), [pyproject.toml:140-173]()

---


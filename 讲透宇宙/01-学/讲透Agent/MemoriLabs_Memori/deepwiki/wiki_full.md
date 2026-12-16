# Page: Overview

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

# Page: What is Memori?

# What is Memori?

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



This page defines Memori, its core purpose as a memory fabric for enterprise AI applications, and its positioning in the AI infrastructure ecosystem. For detailed architectural diagrams and component relationships, see [Architecture Overview](#1.3). For specific integration patterns with LLM providers and databases, see [LLM Integrations](#4) and [Database Integrations](#5).

---

## Core Definition

Memori is an open-source Python SDK that provides a persistent, structured memory layer for AI applications. It operates as a memory fabric by intercepting LLM interactions, capturing conversational data, extracting structured information, and making memories searchable across three attribution dimensions: entities (users), processes (agents/applications), and sessions (conversation groups).

The system is LLM-agnostic, database-agnostic, and framework-agnostic, designed to integrate into existing infrastructure without requiring architectural changes.

**Sources:** [README.md:1-8](), [docs/introduction.md:1-12](), [pyproject.toml:6-13]()

---

## System Identity

```mermaid
graph TB
    subgraph "Memori SDK"
        MemoriClass["Memori Class<br/>(memori/__init__.py)"]
        
        subgraph "Core Functions"
            Attribution["attribution()<br/>entity_id, process_id"]
            Register["llm.register()<br/>Wraps LLM clients"]
            Recall["recall()<br/>Semantic search"]
            NewSession["new_session()<br/>Session management"]
        end
        
        subgraph "Configuration"
            Config["Config<br/>(memori/config.py)"]
            StorageBuild["config.storage.build()<br/>Schema initialization"]
        end
    end
    
    subgraph "External Integration Points"
        LLMClient["LLM Client<br/>OpenAI/Anthropic/Google/xAI"]
        Database["Database<br/>PostgreSQL/MySQL/MongoDB/SQLite"]
    end
    
    MemoriClass --> Attribution
    MemoriClass --> Register
    MemoriClass --> Recall
    MemoriClass --> NewSession
    MemoriClass --> Config
    Config --> StorageBuild
    
    Register --> LLMClient
    StorageBuild --> Database
```

**Memori as Memory Fabric**

The term "memory fabric" describes Memori's role as infrastructure-level middleware that weaves memory capabilities into AI applications. It sits between application code and external services (LLMs, databases), transparently capturing and enhancing interactions without requiring code rewrites.

**Sources:** [README.md:1-8](), [docs/introduction.md:1-12](), [memori/__init__.py:1-50]() (inferred from system structure)

---

## Core Capabilities

### 1. LLM Interaction Capture

Memori wraps LLM client objects using the `llm.register()` method. When registered clients make API calls, Memori intercepts requests and responses, storing conversations in database tables:

| Table | Purpose | Location |
|-------|---------|----------|
| `memori_conversation` | Groups messages by session | Storage layer |
| `memori_conversation_message` | Raw user/assistant messages | Storage layer |

**Sources:** [README.md:66-76](), [docs/getting-started/quickstart.md:56-67]()

### 2. Advanced Augmentation

The `AugmentationManager` (importance: 25.72) processes captured conversations asynchronously to extract structured information:

- **Facts**: Objective information about entities
- **Preferences**: User choices and inclinations
- **Skills**: Capabilities and knowledge (process-level)
- **Rules**: Constraints and guidelines (process-level)
- **Events**: Important occurrences
- **People**: Named individuals
- **Relationships**: Connections between entities

Extracted data is stored in:
- `memori_entity_fact` - Facts about entities with embeddings
- `memori_process_attribute` - Skills and rules for processes
- `memori_knowledge_graph` - Semantic triples (subject-predicate-object)

**Sources:** [README.md:222-242](), [docs/getting-started/basic-usage.md:45-56]()

### 3. Semantic Search via Recall API

The `Recall` class (importance: 21.41) provides semantic search over stored facts:

```python
facts = mem.recall("What's my favorite color?", limit=5)
```

The recall pipeline:
1. Generates query embedding using `sentence-transformers` (all-mpnet-base-v2)
2. Performs vector similarity search using FAISS
3. Ranks results by cosine similarity
4. Returns `FactSearchResult` objects

**Sources:** [README.md:101-108](), [docs/getting-started/basic-usage.md:124-204]()

---

## System Components

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
        LLMClientObj["LLM Client Object<br/>openai.OpenAI<br/>anthropic.Anthropic<br/>genai.GenerativeModel"]
    end
    
    subgraph "Memori Core (memori/)"
        MemoriInit["Memori<br/>(__init__.py)"]
        
        subgraph "LLM Registry (memori/llm/)"
            LLMRegistry["LLMRegistry<br/>(registry.py)"]
            BaseClient["BaseClient<br/>(clients/_base.py)"]
            OpenAIClient["OpenAIClient<br/>(clients/openai.py)"]
            AnthropicClient["AnthropicClient<br/>(clients/anthropic.py)"]
            GoogleClient["GoogleClient<br/>(clients/google.py)"]
        end
        
        subgraph "Memory System (memori/memory/)"
            MemoryManager["MemoryManager<br/>(manager.py)"]
            AugManager["AugmentationManager<br/>(augmentation/)"]
            RecallAPI["Recall<br/>(recall.py)"]
        end
        
        subgraph "Storage (memori/storage/)"
            StorageManager["StorageManager<br/>(manager.py)"]
            SQLAdapter["SQLAdapter<br/>(adapters/sql.py)"]
            MongoAdapter["MongoAdapter<br/>(adapters/mongo.py)"]
            Drivers["Database Drivers<br/>(drivers/)"]
        end
    end
    
    subgraph "External Services"
        LLMProviders["LLM APIs"]
        Databases["Databases"]
        MemoriAPI["Memori Augmentation API"]
    end
    
    AppCode --> MemoriInit
    AppCode --> LLMClientObj
    
    MemoriInit -->|"llm.register(client)"| LLMRegistry
    LLMRegistry --> BaseClient
    BaseClient --> OpenAIClient
    BaseClient --> AnthropicClient
    BaseClient --> GoogleClient
    
    OpenAIClient -->|"Intercepts calls"| LLMClientObj
    OpenAIClient --> MemoryManager
    
    MemoryManager --> StorageManager
    MemoryManager --> AugManager
    
    AugManager --> MemoriAPI
    
    RecallAPI --> StorageManager
    
    StorageManager --> SQLAdapter
    StorageManager --> MongoAdapter
    SQLAdapter --> Drivers
    MongoAdapter --> Drivers
    
    Drivers --> Databases
    LLMClientObj --> LLMProviders
```

**Sources:** High-level architecture diagrams, [memori/__init__.py]() (inferred structure), [memori/llm/registry.py]() (inferred), [memori/storage/manager.py]() (inferred)

---

## Attribution Model

Memori organizes memories across three dimensions using the `attribution()` method:

```mermaid
graph TB
    Entity["Entity<br/>entity_id<br/>(User/Person/Thing)"]
    Process["Process<br/>process_id<br/>(Agent/Application)"]
    Session["Session<br/>session_id<br/>(Conversation Group)"]
    
    Conversation["memori_conversation<br/>Table"]
    Messages["memori_conversation_message<br/>Table"]
    EntityFacts["memori_entity_fact<br/>Table"]
    ProcessAttrs["memori_process_attribute<br/>Table"]
    
    Entity -->|"1:N"| Session
    Process -->|"1:N"| Session
    Session -->|"1:N"| Conversation
    Conversation -->|"1:N"| Messages
    
    Entity -->|"has"| EntityFacts
    Process -->|"has"| ProcessAttrs
```

**Usage:**
```python
mem.attribution(entity_id="user-123", process_id="support-agent")
```

Without attribution, Memori cannot create memories. The `entity_id` and `process_id` are required and limited to 100 characters each. Sessions are auto-managed but can be controlled via `new_session()` and `set_session()`.

**Sources:** [README.md:122-130](), [docs/getting-started/basic-usage.md:157-181](), [docs/troubleshooting.md:224-265]()

---

## Data Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Registered LLM Client"
    participant BaseInvoke as "BaseInvoke<br/>(llm/clients/_invoke.py)"
    participant LLMProvider as "LLM API"
    participant MemMgr as "MemoryManager<br/>(memory/manager.py)"
    participant Storage as "StorageManager<br/>(storage/manager.py)"
    participant AugMgr as "AugmentationManager<br/>(memory/augmentation/)"
    participant DbWriter as "DbWriterRuntime<br/>(storage/db_writer.py)"
    
    App->>Client: "chat.completions.create()"
    Client->>BaseInvoke: "Intercepted call"
    
    rect rgb(245, 245, 245)
        Note over BaseInvoke,Storage: "Pre-processing (inject history + facts)"
        BaseInvoke->>Storage: "Retrieve conversation history"
        Storage-->>BaseInvoke: "Previous messages"
        BaseInvoke->>Storage: "Search relevant facts (Recall)"
        Storage-->>BaseInvoke: "Recalled facts"
    end
    
    BaseInvoke->>LLMProvider: "Enhanced request with context"
    LLMProvider-->>BaseInvoke: "Response"
    
    rect rgb(245, 245, 245)
        Note over BaseInvoke,Storage: "Synchronous storage"
        BaseInvoke->>MemMgr: "execute(payload)"
        MemMgr->>Storage: "Store conversation + messages"
    end
    
    rect rgb(245, 245, 245)
        Note over BaseInvoke,DbWriter: "Async augmentation (background)"
        BaseInvoke->>AugMgr: "enqueue(AugmentationInput)"
        AugMgr->>AugMgr: "Extract facts via API"
        AugMgr->>DbWriter: "Batch write facts"
        DbWriter->>Storage: "Execute batch writes"
    end
    
    BaseInvoke-->>App: "Return response (unchanged)"
```

**Sources:** High-level diagrams (Diagram 2: Data Flow), [README.md:78-83]()

---

## Agnostic Architecture

### LLM Provider Agnosticism

Memori's `LLMRegistry` (importance: 20.73) matches LLM client objects to appropriate wrapper implementations:

| Provider | Client Class | Wrapper Location | Modes Supported |
|----------|-------------|------------------|-----------------|
| OpenAI | `openai.OpenAI` | `memori/llm/clients/openai.py` | sync, async, stream |
| Anthropic | `anthropic.Anthropic` | `memori/llm/clients/anthropic.py` | sync, async, stream |
| Google Gemini | `genai.GenerativeModel` | `memori/llm/clients/google.py` | async, stream |
| xAI Grok | `xai_sdk.Client` | `memori/llm/clients/xai.py` | sync, async |
| AWS Bedrock | `boto3.client` | `memori/llm/clients/bedrock.py` | sync |

**Sources:** [README.md:180-189](), [docs/introduction.md:38-39]()

### Database Agnosticism

The `StorageManager` uses an adapter/driver architecture:

```mermaid
graph TB
    ConnFactory["Connection Factory<br/>Callable[[], Connection]"]
    
    Registry["Storage Registry<br/>(storage/registry.py)"]
    
    SQLAdapter["SQLAdapter<br/>(storage/adapters/sql.py)"]
    MongoAdapter["MongoAdapter<br/>(storage/adapters/mongo.py)"]
    
    subgraph "SQL Drivers (storage/drivers/)"
        PGDriver["PostgreSQLDriver"]
        MySQLDriver["MySQLDriver"]
        SQLiteDriver["SQLiteDriver"]
        OracleDriver["OracleDriver"]
        CockroachDriver["CockroachDBDriver"]
    end
    
    MongoDriver["MongoDBDriver<br/>(storage/drivers/mongodb.py)"]
    
    ConnFactory --> Registry
    Registry -->|"Detects type"| SQLAdapter
    Registry -->|"Detects type"| MongoAdapter
    
    SQLAdapter --> PGDriver
    SQLAdapter --> MySQLDriver
    SQLAdapter --> SQLiteDriver
    SQLAdapter --> OracleDriver
    SQLAdapter --> CockroachDriver
    
    MongoAdapter --> MongoDriver
```

Supported connection methods:
1. **SQLAlchemy sessionmaker** - `sessionmaker(bind=engine)`
2. **DB API 2.0** (PEP 249) - Direct database connections
3. **Django ORM** - Django database connections
4. **PyMongo** - MongoDB database objects

**Sources:** [README.md:199-217](), [docs/features/databases.md:3-10](), [docker-compose.yml:39-134]()

### Framework Agnosticism

Memori integrates with AI frameworks through the same `llm.register()` interface:

- **LangChain**: Registers `ChatOpenAI`, `ChatBedrock`, `ChatGoogleGenerativeAI`, `ChatVertexAI`
- **Pydantic AI**: Registers Pydantic AI model instances
- **Agno**: Registers `agno.models` clients

**Sources:** [README.md:190-193](), [pyproject.toml:142-171]()

---

## Initialization Pattern

```python
import sqlite3
from memori import Memori
from openai import OpenAI

# 1. Define connection factory
def get_sqlite_connection():
    return sqlite3.connect("memori.db")

# 2. Initialize LLM client
client = OpenAI(api_key="...")

# 3. Initialize Memori and register LLM
mem = Memori(conn=get_sqlite_connection).llm.register(client)

# 4. Set attribution
mem.attribution(entity_id="user-123", process_id="my-agent")

# 5. Build schema (run once)
mem.config.storage.build()

# 6. Use normally - Memori intercepts calls
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Key Methods:**
- `Memori(conn=factory)` - Initialize with connection factory
- `.llm.register(client)` - Wrap LLM client
- `.attribution(entity_id, process_id)` - Set memory attribution
- `.config.storage.build()` - Create database schema
- `.recall(query, limit)` - Semantic search
- `.new_session()` - Start new conversation group
- `.augmentation.wait()` - Wait for background processing (for short-lived scripts)

**Sources:** [README.md:52-99](), [docs/getting-started/quickstart.md:42-90](), [docs/troubleshooting.md:633-660]()

---

## Key Design Principles

1. **Zero Latency** - Advanced Augmentation runs asynchronously in a background thread pool. LLM response times are unaffected.

2. **Infrastructure Reuse** - Uses existing databases (SQL-native). No specialized vector databases required. Embeddings stored as JSON/BSON in standard database columns.

3. **Minimal Code Changes** - Single line integration: `Memori(conn).llm.register(client)`. No framework lock-in.

4. **Type Safety** - Fully typed Python codebase (Python 3.10+). Includes `py.typed` marker for type checker support.

5. **Production Ready** - Automatic schema migrations, connection pooling support, retry logic, comprehensive error handling.

**Sources:** [README.md:110-120](), [docs/introduction.md:9-12](), [pyproject.toml:12-27]()

---

# Page: Key Features

# Key Features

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



This page provides a comprehensive overview of Memori's key capabilities. For a conceptual understanding of what Memori is and why it exists, see [What is Memori?](#1.1). For detailed system architecture diagrams, see [Architecture Overview](#1.3).

## LLM Provider Agnosticism

Memori supports multiple LLM providers through a unified wrapper architecture, allowing you to switch between providers without changing your application code.

### Supported Providers

| Provider | Sync | Async | Streaming | Client Class |
|----------|------|-------|-----------|--------------|
| **OpenAI** | ✓ | ✓ | ✓ | `OpenAI`, `AsyncOpenAI` |
| **Anthropic** | ✓ | ✓ | ✓ | `Anthropic`, `AsyncAnthropic` |
| **Google Gemini** | ✓ | ✓ | ✓ | `GenerativeModel` |
| **xAI (Grok)** | ✓ | ✓ | - | `XAI` |
| **AWS Bedrock** | ✓ | - | - | `BedrockRuntimeClient` |

### Provider Wrapper Architecture

```mermaid
graph TB
    Application["Application Code"]
    MemoriClass["Memori Class"]
    LLMRegistry["LLMClientRegistry"]
    
    subgraph "Provider Wrappers"
        OpenAIClient["OpenAiClient"]
        AnthropicClient["AnthropicClient"]
        GoogleClient["GoogleClient"]
        XAIClient["XaiClient"]
        BedrockClient["BedrockClient"]
    end
    
    subgraph "Invocation Layer"
        Invoke["Invoke"]
        InvokeAsync["InvokeAsync"]
        InvokeStream["InvokeStream"]
    end
    
    Application -->|"llm.register(client)"| MemoriClass
    MemoriClass --> LLMRegistry
    LLMRegistry -->|"matches provider"| OpenAIClient
    LLMRegistry -->|"matches provider"| AnthropicClient
    LLMRegistry -->|"matches provider"| GoogleClient
    LLMRegistry -->|"matches provider"| XAIClient
    LLMRegistry -->|"matches provider"| BedrockClient
    
    OpenAIClient --> Invoke
    OpenAIClient --> InvokeAsync
    OpenAIClient --> InvokeStream
    
    AnthropicClient --> Invoke
    AnthropicClient --> InvokeAsync
    
    GoogleClient --> InvokeAsync
    GoogleClient --> InvokeStream
```

The `LLMClientRegistry` [memori/llm/registry.py:1-100]() automatically detects which provider is being used and wraps it with the appropriate client wrapper. Each wrapper extends `BaseClient` [memori/llm/clients/_base.py:1-50]() and implements provider-specific interception logic.

**Sources:** [README.md:180-188](), [pyproject.toml:29-40]()

## Database Agnosticism

Memori supports multiple databases through an adapter/driver architecture, allowing you to use your existing database infrastructure.

### Supported Databases and Connection Methods

| Database | SQLAlchemy | DB API 2.0 | Django ORM | PyMongo |
|----------|------------|------------|------------|---------|
| **PostgreSQL** | ✓ | ✓ | ✓ | - |
| **MySQL/MariaDB** | ✓ | ✓ | ✓ | - |
| **SQLite** | ✓ | ✓ | ✓ | - |
| **CockroachDB** | ✓ | ✓ | - | - |
| **OceanBase** | ✓ | ✓ | - | - |
| **Oracle** | ✓ | ✓ | - | - |
| **MongoDB** | - | - | - | ✓ |

### Storage Architecture

```mermaid
graph TB
    MemoriInit["Memori(conn=factory)"]
    StorageManager["StorageManager"]
    StorageRegistry["StorageRegistry"]
    
    subgraph "Adapters"
        SQLAdapter["SQLStorageAdapter"]
        MongoAdapter["MongoStorageAdapter"]
    end
    
    subgraph "Drivers"
        PGDriver["PostgresqlDriver"]
        MySQLDriver["MysqlDriver"]
        SQLiteDriver["SqliteDriver"]
        CockroachDriver["CockroachdbDriver"]
        OracleDriver["OracleDriver"]
        MongoDriver["MongodbDriver"]
    end
    
    subgraph "Database Tables/Collections"
        ConvTable["memori_conversation"]
        MsgTable["memori_conversation_message"]
        EntityFactTable["memori_entity_fact"]
        ProcessAttrTable["memori_process_attribute"]
        KGTable["memori_knowledge_graph"]
    end
    
    MemoriInit --> StorageManager
    StorageManager --> StorageRegistry
    StorageRegistry -->|"detects connection type"| SQLAdapter
    StorageRegistry -->|"detects connection type"| MongoAdapter
    
    SQLAdapter --> PGDriver
    SQLAdapter --> MySQLDriver
    SQLAdapter --> SQLiteDriver
    SQLAdapter --> CockroachDriver
    SQLAdapter --> OracleDriver
    
    MongoAdapter --> MongoDriver
    
    PGDriver --> ConvTable
    PGDriver --> MsgTable
    PGDriver --> EntityFactTable
    PGDriver --> ProcessAttrTable
    PGDriver --> KGTable
```

The `StorageRegistry` [memori/storage/registry.py:1-100]() inspects the connection factory to determine which adapter to use. The `BaseStorageAdapter` [memori/storage/adapters/_base.py:1-50]() defines the interface that all adapters implement.

**Sources:** [README.md:199-216](), [docs/features/databases.md:1-159]()

## Framework Integration

Memori integrates with popular AI frameworks through provider detection and automatic wrapping.

### Supported Frameworks

| Framework | Provider Support | Integration Method |
|-----------|-----------------|-------------------|
| **LangChain** | ChatOpenAI, ChatAnthropic, ChatGoogleGenerativeAI, ChatVertexAI | Automatic wrapper detection |
| **Pydantic AI** | Multiple providers | Model registration |
| **Agno** | Multi-provider via `agno.models` | Double-wrapping architecture |

```mermaid
graph LR
    App["Application"]
    Framework["LangChain/PydanticAI/Agno"]
    MemoriRegistry["LLMClientRegistry"]
    ProviderWrapper["Provider Wrapper"]
    LLMProvider["LLM Provider API"]
    
    App --> Framework
    Framework -->|"register with Memori"| MemoriRegistry
    MemoriRegistry -->|"wraps framework client"| ProviderWrapper
    ProviderWrapper -->|"intercepts calls"| LLMProvider
```

**Sources:** [README.md:190-194](), [pyproject.toml:142-149]()

## Attribution System

Memori tracks memories across three dimensions: entity, process, and session. This enables precise context management for multi-user, multi-agent systems.

### Attribution Hierarchy

```mermaid
graph TB
    Entity["Entity<br/>entity_id<br/>(user, place, thing)"]
    Process["Process<br/>process_id<br/>(agent, program, workflow)"]
    Session["Session<br/>session_id<br/>(conversation group)"]
    
    subgraph "Storage Tables"
        Conversation["memori_conversation"]
        Messages["memori_conversation_message"]
        EntityFacts["memori_entity_fact"]
        ProcessAttrs["memori_process_attribute"]
        KnowledgeGraph["memori_knowledge_graph"]
    end
    
    Entity -->|"1:N"| Session
    Process -->|"1:N"| Session
    Session -->|"1:N"| Conversation
    Conversation -->|"1:N"| Messages
    
    Entity -->|"has facts"| EntityFacts
    Process -->|"has attributes"| ProcessAttrs
    Entity -->|"participates in"| KnowledgeGraph
    Process -->|"contributes to"| KnowledgeGraph
```

### Setting Attribution

The `Memori.attribution()` method [memori/memori.py:100-150]() sets both `entity_id` and `process_id` in the internal `Config` object. These values are automatically attached to all conversations and memories.

```python
mem.attribution(entity_id="user-123", process_id="support-agent")
```

**Constraints:**
- `entity_id`: Required, max 100 characters
- `process_id`: Required, max 100 characters
- `session_id`: Auto-generated UUID, manually manageable

**Sources:** [README.md:122-150](), [docs/getting-started/basic-usage.md:157-181]()

## Advanced Augmentation

Advanced Augmentation is a background AI service that extracts structured information from conversations without adding latency to LLM calls.

### Memory Types

```mermaid
graph TB
    Conversation["LLM Conversation"]
    AugManager["AugmentationManager"]
    MemoriAPI["Memori API<br/>(augmentation_async)"]
    
    subgraph "Extracted Memory Types"
        Facts["Facts<br/>(objective information)"]
        Preferences["Preferences<br/>(user choices)"]
        Skills["Skills<br/>(abilities, knowledge)"]
        Rules["Rules<br/>(constraints, guidelines)"]
        Events["Events<br/>(important occurrences)"]
        People["People<br/>(relationships)"]
    end
    
    subgraph "Storage Destinations"
        EntityFacts["memori_entity_fact"]
        ProcessAttrs["memori_process_attribute"]
        KnowledgeGraph["memori_knowledge_graph"]
    end
    
    Conversation -->|"enqueued asynchronously"| AugManager
    AugManager -->|"batch API call"| MemoriAPI
    
    MemoriAPI --> Facts
    MemoriAPI --> Preferences
    MemoriAPI --> Skills
    MemoriAPI --> Rules
    MemoriAPI --> Events
    MemoriAPI --> People
    
    Facts --> EntityFacts
    Preferences --> EntityFacts
    Events --> EntityFacts
    
    Skills --> ProcessAttrs
    Rules --> ProcessAttrs
    
    People --> KnowledgeGraph
```

### Zero-Latency Processing

The `AugmentationManager` [memori/memory/augmentation/manager.py:1-200]() enqueues augmentation requests in a background thread pool. The `DbWriterRuntime` [memori/memory/augmentation/db_writer_runtime.py:1-150]() batches writes to minimize database load.

For short-lived scripts, use `mem.augmentation.wait()` [memori/memory/augmentation/manager.py:150-200]() to ensure completion before program exit.

**API Quota Management:**
- Free tier: Rate-limited by IP address
- API Key tier: Increased limits via `MEMORI_API_KEY` environment variable
- Enterprise tier: Custom quotas via `MEMORI_ENTERPRISE=1`

**Sources:** [README.md:222-265](), [docs/getting-started/basic-usage.md:45-56]()

## Vectorized Memories and Semantic Search

Memori generates embeddings for all facts, enabling semantic similarity search through the Recall API.

### Embedding Pipeline

```mermaid
graph LR
    Text["Fact Text"]
    SentenceTransformers["SentenceTransformersEmbeddings<br/>all-mpnet-base-v2"]
    Embedding["768-dimensional vector"]
    Storage["Database Storage<br/>(JSON/BSON format)"]
    FAISS["FAISS Index<br/>(cosine similarity)"]
    Results["FactSearchResult[]"]
    
    Text --> SentenceTransformers
    SentenceTransformers --> Embedding
    Embedding --> Storage
    
    Storage -->|"load embeddings"| FAISS
    FAISS -->|"similarity search"| Results
```

### Recall API

The `Memori.recall()` method [memori/memory/recall.py:50-150]() performs semantic search:

```python
facts = mem.recall("What's my favorite color?", limit=5)
```

**Search Process:**
1. Query text → embedding via `embed_texts()` [memori/embeddings/_sentence_transformers.py:50-100]()
2. Retrieve stored embeddings from `memori_entity_fact` table
3. FAISS cosine similarity search [memori/search/_faiss.py:1-100]()
4. Filter by `recall_relevance_threshold` (default: 0.1)
5. Return top N `FactSearchResult` objects

**Configuration:**
- `recall_facts_limit`: Max facts to return (default: 5)
- `recall_relevance_threshold`: Minimum similarity score (default: 0.1)
- `recall_embeddings_limit`: Max embeddings to load (default: 1000)

**Sources:** [README.md:110-119](), [docs/getting-started/basic-usage.md:183-203]()

## Knowledge Graph

Memori extracts semantic triples (subject-predicate-object relationships) and stores them in the `memori_knowledge_graph` table.

### Triple Structure

```mermaid
graph LR
    Subject["Subject<br/>(entity or concept)"]
    Predicate["Predicate<br/>(relationship type)"]
    Object["Object<br/>(entity or value)"]
    
    Subject -->|"predicate"| Object
    
    subgraph "Storage Schema"
        KGTable["memori_knowledge_graph<br/>- subject: VARCHAR<br/>- predicate: VARCHAR<br/>- object: VARCHAR<br/>- entity_id: VARCHAR<br/>- process_id: VARCHAR"]
    end
    
    Subject --> KGTable
    Predicate --> KGTable
    Object --> KGTable
```

**Example Triples:**
- Subject: "John", Predicate: "works_at", Object: "Acme Corp"
- Subject: "Mars", Predicate: "has_color", Object: "red"
- Subject: "User123", Predicate: "prefers", Object: "Python"

Knowledge graph triples are extracted by Advanced Augmentation and stored with full attribution context.

**Sources:** [README.md:106-108](), [docs/introduction.md:36-46]()

## Streaming Support

Memori supports streaming responses for all compatible LLM providers through specialized stream iterators.

### Stream Processing Architecture

```mermaid
graph TB
    Client["LLM Client<br/>(stream=True)"]
    StreamWrapper["Stream Wrapper"]
    
    subgraph "Iterator Types"
        BaseIterator["BaseIterator"]
        OpenAIIterator["OpenAiIterator"]
        AnthropicIterator["AnthropicIterator"]
        GoogleIterator["GoogleIterator"]
    end
    
    MemoryCapture["Memory Capture<br/>(accumulates chunks)"]
    Storage["Storage Manager"]
    
    Client -->|"returns stream"| StreamWrapper
    StreamWrapper --> BaseIterator
    BaseIterator --> OpenAIIterator
    BaseIterator --> AnthropicIterator
    BaseIterator --> GoogleIterator
    
    OpenAIIterator --> MemoryCapture
    AnthropicIterator --> MemoryCapture
    GoogleIterator --> MemoryCapture
    
    MemoryCapture -->|"complete response"| Storage
```

The `BaseIterator` [memori/llm/clients/_iterator.py:1-100]() accumulates streaming chunks and persists the complete conversation after the stream finishes. Provider-specific iterators extend this base class to handle format differences.

**Sources:** [README.md:180-188](), [pyproject.toml:29-40]()

## Multi-Connection Support

Memori supports four distinct connection methods, each with different use cases and trade-offs.

### Connection Method Comparison

| Method | Type | Use Case | Example |
|--------|------|----------|---------|
| **SQLAlchemy** | ORM | Production apps with connection pooling | `sessionmaker(bind=engine)` |
| **DB API 2.0** | Direct driver | Lightweight, minimal dependencies | `psycopg.connect()` |
| **Django ORM** | Framework ORM | Django applications | `django.db.connection` |
| **PyMongo** | Document DB | MongoDB applications | `MongoClient()["database"]` |

### Connection Detection

```mermaid
graph TB
    ConnFactory["Connection Factory<br/>(callable)"]
    Registry["StorageRegistry"]
    
    subgraph "Connection Type Detection"
        CheckSQLAlchemy["Check: callable returns<br/>SQLAlchemy Session?"]
        CheckDBAPI["Check: callable returns<br/>DB API 2.0 connection?"]
        CheckDjango["Check: Django<br/>connection?"]
        CheckPyMongo["Check: callable returns<br/>PyMongo Database?"]
    end
    
    AdapterSQL["SQLStorageAdapter"]
    AdapterMongo["MongoStorageAdapter"]
    
    ConnFactory --> Registry
    Registry --> CheckSQLAlchemy
    CheckSQLAlchemy -->|"Yes"| AdapterSQL
    CheckSQLAlchemy -->|"No"| CheckDBAPI
    CheckDBAPI -->|"Yes"| AdapterSQL
    CheckDBAPI -->|"No"| CheckDjango
    CheckDjango -->|"Yes"| AdapterSQL
    CheckDjango -->|"No"| CheckPyMongo
    CheckPyMongo -->|"Yes"| AdapterMongo
```

The `StorageRegistry.register_connection()` method [memori/storage/registry.py:50-150]() introspects the connection factory to determine the appropriate adapter.

**Sources:** [README.md:199-204](), [docs/features/databases.md:3-10]()

## Production-Ready Features

Memori includes enterprise-grade features for production deployments.

### Reliability Features

| Feature | Implementation | Configuration |
|---------|----------------|---------------|
| **Connection Pooling** | SQLAlchemy `pool_pre_ping` | Recommended for all SQL databases |
| **Transaction Retry** | Automatic retry with exponential backoff | Max 3 retries for CockroachDB |
| **Batch Writes** | `DbWriterRuntime` batching | Automatic, no configuration needed |
| **Schema Migration** | `config.storage.build()` | Run on deployment |
| **Type Safety** | Full type hints with `py.typed` marker | Static analysis ready |
| **Error Handling** | `MemoriApiError` hierarchy | `QuotaExceededError`, `MemoriNetworkError` |

### Development Tools

```mermaid
graph LR
    DevTools["Development Tools"]
    
    subgraph "CLI Commands"
        Setup["python -m memori setup"]
        SignUp["python -m memori sign-up"]
        Quota["python -m memori quota"]
    end
    
    subgraph "Debugging"
        Logging["Debug Logging"]
        TestMode["Test Mode<br/>(MEMORI_TEST_MODE=1)"]
    end
    
    DevTools --> Setup
    DevTools --> SignUp
    DevTools --> Quota
    DevTools --> Logging
    DevTools --> TestMode
```

**CLI Commands:**
- `python -m memori setup`: Download embedding models [memori/__main__.py:1-50]()
- `python -m memori sign-up`: Register for API key
- `python -m memori quota`: Check usage limits

**Environment Variables:**
- `MEMORI_API_KEY`: API key for Advanced Augmentation
- `MEMORI_TEST_MODE`: Route to staging API
- `MEMORI_ENTERPRISE`: Enable enterprise features

**Sources:** [README.md:152-277](), [docs/troubleshooting.md:684-750]()

## Performance Characteristics

### Latency Profile

| Operation | Latency Impact | Notes |
|-----------|----------------|-------|
| **LLM Call Interception** | ~1ms | Minimal overhead |
| **Conversation Storage** | Synchronous | Writes to database immediately |
| **Advanced Augmentation** | Zero (async) | Background thread pool |
| **Recall Query** | ~50-200ms | Depends on embedding count |
| **Embedding Generation** | ~100-300ms | First-time model load |

### Memory Usage

- **Embedding Model**: ~400MB RAM (all-mpnet-base-v2)
- **FAISS Index**: ~1KB per embedding (768-dim float32)
- **Thread Pool**: 15 workers by default

**Optimization:**
- `recall_embeddings_limit`: Reduce to lower FAISS memory usage
- Connection pooling: Prevent connection exhaustion
- Batch writes: Reduce database round-trips

**Sources:** [docs/troubleshooting.md:523-586](), [pyproject.toml:29-40]()

---

# Page: Architecture Overview

# Architecture Overview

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
- [memori/__init__.py](memori/__init__.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [pyproject.toml](pyproject.toml)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



This document provides a comprehensive overview of Memori's high-level system architecture, describing the core components, their relationships, and how data flows through the system. It focuses on the structural organization of the codebase and the interactions between major subsystems.

For details on specific memory types and their organization, see [Memory Types](#3.2). For implementation details on individual LLM providers, see [LLM Integrations](#4). For database-specific configuration, see [Database Integrations](#5).

---

## System Architecture

Memori is organized into five primary layers that work together to provide automatic memory capture, augmentation, and recall for LLM applications.

```mermaid
graph TB
    subgraph UserSpace["User Application Layer"]
        APP["Application Code"]
        CLI["CLI Tools<br/>python -m memori"]
    end
    
    subgraph CoreLayer["Memori Core Layer"]
        MEMORI["Memori Class<br/>memori/__init__.py"]
        CONFIG["Config<br/>memori/_config.py"]
        RECALL["Recall API<br/>memori/memory/recall.py"]
    end
    
    subgraph LLMLayer["LLM Integration Layer"]
        OPENAI["LlmProviderOpenAi<br/>memori/llm/_providers/openai.py"]
        ANTHROPIC["LlmProviderAnthropic<br/>memori/llm/_providers/anthropic.py"]
        GOOGLE["LlmProviderGoogle<br/>memori/llm/_providers/google.py"]
        XAI["LlmProviderXAi<br/>memori/llm/_providers/xai.py"]
        LANGCHAIN["LlmProviderLangChain<br/>memori/llm/_providers/langchain.py"]
        PYDANTIC["LlmProviderPydanticAi<br/>memori/llm/_providers/pydanticai.py"]
    end
    
    subgraph StorageLayer["Storage Management Layer"]
        STORAGE["StorageManager<br/>memori/storage/__init__.py"]
        ADAPTERS["Database Adapters<br/>memori/storage/adapters/"]
        DRIVERS["Database Drivers<br/>memori/storage/drivers/"]
    end
    
    subgraph AugmentationLayer["Memory Enhancement Layer"]
        AUGMENT["AugmentationManager<br/>memori/memory/augmentation.py"]
        API["Advanced Augmentation API<br/>External Service"]
        EMBED["Embedding Service<br/>sentence-transformers"]
    end
    
    subgraph DataLayer["Data Persistence Layer"]
        POSTGRES[("PostgreSQL/CockroachDB")]
        MYSQL[("MySQL/MariaDB")]
        MONGO[("MongoDB")]
        SQLITE[("SQLite")]
    end
    
    APP --> MEMORI
    CLI --> MEMORI
    
    MEMORI --> CONFIG
    MEMORI --> OPENAI
    MEMORI --> ANTHROPIC
    MEMORI --> GOOGLE
    MEMORI --> XAI
    MEMORI --> LANGCHAIN
    MEMORI --> PYDANTIC
    MEMORI --> RECALL
    
    OPENAI --> STORAGE
    ANTHROPIC --> STORAGE
    GOOGLE --> STORAGE
    XAI --> STORAGE
    LANGCHAIN --> STORAGE
    PYDANTIC --> STORAGE
    
    STORAGE --> ADAPTERS
    ADAPTERS --> DRIVERS
    DRIVERS --> POSTGRES
    DRIVERS --> MYSQL
    DRIVERS --> MONGO
    DRIVERS --> SQLITE
    
    STORAGE -.->|"Async Trigger"| AUGMENT
    AUGMENT --> API
    AUGMENT --> EMBED
    AUGMENT --> STORAGE
    
    RECALL --> EMBED
    RECALL --> STORAGE
```

**Sources:** [memori/__init__.py:1-92](), [README.md:1-285](), [docs/features/Architecture.md:1-158]()

---

## Core Components

### Memori Class

The `Memori` class serves as the central orchestration point and primary entry point for all SDK operations. It is instantiated with a database connection factory and initializes all subsystems.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(conn)` | Initializes Memori with database connection | `Memori` instance |
| `attribution(entity_id, process_id)` | Sets entity and process context | `self` (chainable) |
| `new_session()` | Creates new session UUID | `self` (chainable) |
| `set_session(id)` | Sets specific session ID | `self` (chainable) |
| `recall(query, limit)` | Semantic search for facts | List of facts |

**Key Responsibilities:**
- Initialize and coordinate all subsystems ([memori/__init__.py:34-51]())
- Manage attribution state through `Config` object ([memori/__init__.py:63-79]())
- Provide LLM provider registration interfaces ([memori/__init__.py:46-51]())
- Expose recall API for semantic search ([memori/__init__.py:90-91]())

**Sources:** [memori/__init__.py:33-92](), [README.md:62-100]()

---

### Configuration Management

The `Config` class maintains runtime state including attribution context, session identifiers, and references to active managers.

```mermaid
graph LR
    CONFIG["Config Instance<br/>memori/_config.py"]
    ENTITY["entity_id<br/>str or None"]
    PROCESS["process_id<br/>str or None"]
    SESSION["session_id<br/>UUID"]
    APIKEY["api_key<br/>str or None"]
    STORAGE["storage<br/>StorageManager"]
    AUGMENT["augmentation<br/>AugmentationManager"]
    
    CONFIG --> ENTITY
    CONFIG --> PROCESS
    CONFIG --> SESSION
    CONFIG --> APIKEY
    CONFIG --> STORAGE
    CONFIG --> AUGMENT
```

**Configuration Sources:**
- Environment variable `MEMORI_API_KEY` for Advanced Augmentation ([memori/__init__.py:36]())
- Environment variable `MEMORI_ENTERPRISE` for enterprise features ([memori/__init__.py:37]())
- Environment variable `MEMORI_COCKROACHDB_CONNECTION_STRING` for default connection ([memori/__init__.py:54]())

**Sources:** [memori/__init__.py:34-38](), [docs/features/Architecture.md:152-157]()

---

## LLM Integration Architecture

Memori provides a unified wrapper architecture for multiple LLM providers. Each provider wrapper intercepts client method calls to capture conversations transparently.

### Provider Adapter Pattern

```mermaid
graph TB
    subgraph Application["Application Code"]
        CLIENT["LLM Client<br/>OpenAI, Anthropic, etc."]
    end
    
    subgraph MemoriSDK["Memori SDK"]
        REGISTER["register(client)<br/>Provider-specific wrapper"]
        WRAPPER["Wrapper Class<br/>Intercepts method calls"]
        CAPTURE["Conversation Capture<br/>Extract messages/responses"]
    end
    
    subgraph Storage["Storage System"]
        PERSIST["StorageManager.store()<br/>Persist conversation"]
        DB[("Database")]
    end
    
    subgraph External["External Service"]
        LLM["LLM API<br/>OpenAI/Anthropic/Google/xAI"]
    end
    
    CLIENT --> REGISTER
    REGISTER --> WRAPPER
    WRAPPER --> CAPTURE
    WRAPPER --> LLM
    LLM --> WRAPPER
    CAPTURE --> PERSIST
    PERSIST --> DB
    WRAPPER --> CLIENT
```

**Supported Providers:**

| Provider | Class Name | File Path | Modes Supported |
|----------|-----------|-----------|-----------------|
| OpenAI | `LlmProviderOpenAi` | `memori/llm/_providers/openai.py` | Sync, Async, Streaming |
| Anthropic | `LlmProviderAnthropic` | `memori/llm/_providers/anthropic.py` | Sync, Async, Streaming |
| Google | `LlmProviderGoogle` | `memori/llm/_providers/google.py` | Sync, Async, Streaming |
| xAI | `LlmProviderXAi` | `memori/llm/_providers/xai.py` | Sync, Async, Streaming |
| LangChain | `LlmProviderLangChain` | `memori/llm/_providers/langchain.py` | All LangChain modes |
| Pydantic AI | `LlmProviderPydanticAi` | `memori/llm/_providers/pydanticai.py` | Sync, Async |

**Registration Pattern:**
```python
# From memori/__init__.py:46-51
self.anthropic = LlmProviderAnthropic(self)
self.google = LlmProviderGoogle(self)
self.langchain = LlmProviderLangChain(self)
self.openai = LlmProviderOpenAi(self)
self.pydantic_ai = LlmProviderPydanticAi(self)
self.xai = LlmProviderXAi(self)
```

**Sources:** [memori/__init__.py:46-51](), [README.md:167-180](), [docs/features/LLM.md:1-121]()

---

## Storage Layer Architecture

The storage layer provides database-agnostic persistence through an adapter/driver architecture that supports multiple database types and connection methods.

### Storage Component Hierarchy

```mermaid
graph TB
    subgraph CoreAPI["Storage API"]
        MANAGER["StorageManager<br/>memori/storage/__init__.py"]
        REGISTRY["ConnectionRegistry<br/>Tracks active connections"]
        BUILDER["SchemaBuilder<br/>Creates/updates tables"]
    end
    
    subgraph AdapterLayer["Adapter Layer"]
        SQLALCHEMY["SqlAlchemyAdapter<br/>memori/storage/adapters/sqlalchemy.py"]
        DBAPI["DbApiAdapter<br/>memori/storage/adapters/dbapi.py"]
        DJANGO["DjangoAdapter<br/>memori/storage/adapters/django.py"]
        MONGODB["MongoDbAdapter<br/>memori/storage/adapters/mongodb.py"]
    end
    
    subgraph DriverLayer["Driver Layer"]
        POSTGRES_DRV["PostgresDriver<br/>memori/storage/drivers/postgres.py"]
        MYSQL_DRV["MySqlDriver<br/>memori/storage/drivers/mysql.py"]
        SQLITE_DRV["SqliteDriver<br/>memori/storage/drivers/sqlite.py"]
        MONGO_DRV["MongoDriver<br/>memori/storage/drivers/mongodb.py"]
    end
    
    subgraph Databases["Physical Databases"]
        PG[("PostgreSQL<br/>CockroachDB<br/>Neon<br/>Supabase")]
        MY[("MySQL<br/>MariaDB")]
        SQ[("SQLite")]
        MG[("MongoDB")]
    end
    
    MANAGER --> REGISTRY
    MANAGER --> BUILDER
    MANAGER --> SQLALCHEMY
    MANAGER --> DBAPI
    MANAGER --> DJANGO
    MANAGER --> MONGODB
    
    SQLALCHEMY --> POSTGRES_DRV
    SQLALCHEMY --> MYSQL_DRV
    SQLALCHEMY --> SQLITE_DRV
    DBAPI --> POSTGRES_DRV
    DBAPI --> MYSQL_DRV
    DBAPI --> SQLITE_DRV
    DJANGO --> POSTGRES_DRV
    DJANGO --> MYSQL_DRV
    MONGODB --> MONGO_DRV
    
    POSTGRES_DRV --> PG
    MYSQL_DRV --> MY
    SQLITE_DRV --> SQ
    MONGO_DRV --> MG
```

**Connection Methods:**

| Method | Adapter Class | Use Case | Import Pattern |
|--------|---------------|----------|----------------|
| SQLAlchemy | `SqlAlchemyAdapter` | Production apps with ORM | `sessionmaker(bind=engine)` |
| DB API 2.0 | `DbApiAdapter` | Direct driver access | `psycopg.connect()` |
| Django ORM | `DjangoAdapter` | Django applications | Native Django connections |
| MongoDB | `MongoDbAdapter` | Document storage | `pymongo.MongoClient()` |

**Schema Management:**

The `build()` method on `StorageManager` creates or updates database schema with automatic migrations:

```python
# From README.md:117
Memori(conn=db_session_factory).config.storage.build()
```

**Sources:** [memori/storage/__init__.py:1-92](), [docs/features/Databases.md:1-139](), [README.md:112-128]()

---

## Attribution System

Memori organizes memories using a three-dimensional attribution model that tracks **who**, **what**, and **when** for each conversation.

### Attribution Dimensions

```mermaid
graph TD
    subgraph Attribution["Three-Tier Attribution Model"]
        ENTITY["Entity<br/>entity_id: str<br/>WHO: user, customer, person"]
        PROCESS["Process<br/>process_id: str<br/>WHAT: agent, bot, workflow"]
        SESSION["Session<br/>session_id: UUID<br/>WHEN: conversation group"]
    end
    
    subgraph EntityMemories["Entity-Scoped Memories"]
        FACTS["entity_fact<br/>Objective information"]
        PREFS["entity_preference<br/>User choices"]
        PEOPLE["entity_people<br/>Relationships"]
        EVENTS["entity_event<br/>Important occurrences"]
    end
    
    subgraph ProcessMemories["Process-Scoped Memories"]
        SKILLS["process_skill<br/>Capabilities"]
        RULES["process_rule<br/>Constraints"]
        ATTRS["process_attribute<br/>Characteristics"]
    end
    
    subgraph Conversations["Conversation Storage"]
        CONV["memori_conversation<br/>Session-level grouping"]
        MSG["memori_conversation_message<br/>Individual messages"]
    end
    
    ENTITY --> FACTS
    ENTITY --> PREFS
    ENTITY --> PEOPLE
    ENTITY --> EVENTS
    
    PROCESS --> SKILLS
    PROCESS --> RULES
    PROCESS --> ATTRS
    
    SESSION --> CONV
    CONV --> MSG
```

**Attribution Configuration:**

```python
# From memori/__init__.py:63-79
def attribution(self, entity_id=None, process_id=None):
    if entity_id is not None:
        entity_id = str(entity_id)
        if len(entity_id) > 100:
            raise RuntimeError("entity_id cannot be greater than 100 characters")
    
    if process_id is not None:
        process_id = str(process_id)
        if len(process_id) > 100:
            raise RuntimeError("process_id cannot be greater than 100 characters")
    
    self.config.entity_id = entity_id
    self.config.process_id = process_id
    return self
```

**Session Management Methods:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `new_session()` | Generate new UUID session | [memori/__init__.py:81-84]() |
| `set_session(id)` | Use existing session | [memori/__init__.py:86-88]() |
| Auto-generated | Default behavior | [memori/__init__.py:38]() |

**Sources:** [memori/__init__.py:63-88](), [README.md:72-100](), [docs/Introduction.md:47-55]()

---

## Data Flow: Conversation Capture to Context Injection

This sequence describes how conversations are captured, augmented, and recalled across LLM interactions with zero user-facing latency.

### Phase 1: Conversation Capture (Synchronous)

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Wrapper as "LLM Wrapper<br/>e.g., LlmProviderOpenAi"
    participant LLM as "External LLM API<br/>OpenAI/Anthropic/etc"
    participant Storage as "StorageManager"
    participant DB as "Database"
    
    App->>Wrapper: "client.chat.completions.create(messages)"
    Wrapper->>Storage: "store_message(user_message)"
    Storage->>DB: "INSERT memori_conversation_message"
    DB-->>Storage: "Success"
    Wrapper->>LLM: "Forward request to LLM API"
    LLM-->>Wrapper: "LLM response"
    Wrapper->>Storage: "store_message(assistant_response)"
    Storage->>DB: "INSERT memori_conversation_message"
    Wrapper-->>App: "Return response (no latency added)"
```

### Phase 2: Background Augmentation (Asynchronous)

```mermaid
sequenceDiagram
    participant Storage as "StorageManager"
    participant Augment as "AugmentationManager<br/>memori/memory/augmentation.py"
    participant API as "Advanced Augmentation API<br/>External Service"
    participant Embed as "Embedding Service<br/>sentence-transformers"
    participant DB as "Database"
    
    Storage-->>Augment: "Async trigger: new conversation"
    Augment->>Augment: "Named-Entity Recognition"
    Augment->>Augment: "Extract facts/preferences/skills"
    Augment->>API: "POST conversation for enhancement"
    API-->>Augment: "Enhanced structured data"
    Augment->>Embed: "Generate 768-dim embeddings"
    Embed-->>Augment: "Vector embeddings"
    Augment->>DB: "INSERT entity_fact with embeddings"
    Augment->>DB: "INSERT knowledge_graph triples"
    Augment->>DB: "UPDATE FAISS vector index"
```

### Phase 3: Context Injection (Future Calls)

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Wrapper as "LLM Wrapper"
    participant Recall as "Recall API<br/>memori/memory/recall.py"
    participant Embed as "Embedding Service"
    participant DB as "Database"
    participant LLM as "External LLM API"
    
    App->>Wrapper: "New LLM call"
    Wrapper->>Recall: "search_facts(context, limit=5)"
    Recall->>Embed: "Embed query"
    Embed-->>Recall: "Query embedding"
    Recall->>DB: "Vector similarity search"
    DB-->>Recall: "Top N relevant facts"
    Recall-->>Wrapper: "Ranked facts"
    Wrapper->>Wrapper: "Inject facts into system prompt"
    Wrapper->>LLM: "Enhanced prompt + user message"
    LLM-->>Wrapper: "Context-aware response"
    Wrapper-->>App: "Return response"
```

**Key Implementation Details:**

- Conversation storage is synchronous and adds minimal latency ([memori/storage/__init__.py:1-92]())
- Augmentation is triggered asynchronously via background threads ([memori/memory/augmentation.py:1-92]())
- Embeddings use `sentence-transformers` with `all-mpnet-base-v2` model ([pyproject.toml:39]())
- Vector search uses `faiss-cpu` for efficient similarity computation ([pyproject.toml:32]())

**Sources:** [memori/__init__.py:1-92](), [memori/memory/augmentation.py:1-92](), [memori/memory/recall.py:1-92](), [README.md:62-165]()

---

## Advanced Augmentation Pipeline

The Advanced Augmentation system extracts structured knowledge from conversations in the background, enabling semantic search and intelligent context retrieval.

### Augmentation Components

```mermaid
graph TB
    subgraph Input["Input Layer"]
        CONV["Conversation Messages<br/>memori_conversation_message"]
    end
    
    subgraph Processing["Processing Pipeline"]
        NER["Named Entity Recognition<br/>Extract entities, relationships"]
        EXTRACT["Fact Extraction<br/>Generate structured memories"]
        CLASSIFY["Memory Classification<br/>Facts, Preferences, Skills, etc."]
    end
    
    subgraph Enhancement["Enhancement Layer"]
        API["Advanced Augmentation API<br/>External ML Service"]
        EMBED["Embedding Generation<br/>sentence-transformers<br/>all-mpnet-base-v2"]
    end
    
    subgraph Output["Output Layer"]
        FACTS_OUT["entity_fact<br/>process_skill<br/>entity_preference"]
        KG["knowledge_graph<br/>Semantic triples"]
        VECTORS["FAISS Index<br/>768-dimensional vectors"]
    end
    
    CONV --> NER
    NER --> EXTRACT
    EXTRACT --> CLASSIFY
    CLASSIFY --> API
    API --> EMBED
    EMBED --> FACTS_OUT
    EMBED --> VECTORS
    NER --> KG
```

**Memory Enhancement Types:**

| Enhancement | Scope | Table/Collection | Description |
|-------------|-------|------------------|-------------|
| Facts | Entity | `entity_fact` | Objective information about entity |
| Preferences | Entity | `entity_preference` | User choices and likes |
| People | Entity | `entity_people` | Relationships with other entities |
| Events | Entity | `entity_event` | Significant occurrences |
| Skills | Process | `process_skill` | Agent capabilities |
| Rules | Process | `process_rule` | Operational constraints |
| Attributes | Process | `process_attribute` | Agent characteristics |

**API Key Configuration:**

The Advanced Augmentation API operates in two tiers:
- **Free Tier**: IP-based rate limiting, no API key required ([README.md:221-227]())
- **API Key Tier**: Increased limits with `MEMORI_API_KEY` environment variable ([README.md:229-233]())

**Sources:** [README.md:200-243](), [docs/AdvancedAugmentation.md:1-92](), [memori/memory/augmentation.py:1-92]()

---

## Recall API Architecture

The Recall API provides semantic search across stored memories using vector embeddings and similarity computation.

```mermaid
graph LR
    subgraph Query["Query Input"]
        USER_QUERY["mem.recall(query, limit)"]
    end
    
    subgraph Processing["Query Processing"]
        EMBED_Q["Embed Query<br/>sentence-transformers"]
        VECTOR_Q["768-dim Query Vector"]
    end
    
    subgraph Search["Vector Search"]
        FAISS["FAISS Index<br/>Cosine Similarity"]
        DB_FACTS["Database Facts<br/>With embeddings"]
    end
    
    subgraph Results["Result Ranking"]
        RANK["Rank by Similarity Score"]
        LIMIT["Apply Limit<br/>Default: 5"]
    end
    
    subgraph Output["Output"]
        FACTS_LIST["List of Fact Objects<br/>With entity_id, process_id"]
    end
    
    USER_QUERY --> EMBED_Q
    EMBED_Q --> VECTOR_Q
    VECTOR_Q --> FAISS
    FAISS --> DB_FACTS
    DB_FACTS --> RANK
    RANK --> LIMIT
    LIMIT --> FACTS_LIST
```

**Implementation:**

```python
# From memori/__init__.py:90-91
def recall(self, query: str, limit: int = 5):
    return Recall(self.config).search_facts(query, limit)
```

**Recall API Features:**

- Semantic search using vector embeddings, not keyword matching
- Attribution-aware: respects `entity_id` and `process_id` context
- Configurable result limit (default: 5 facts)
- Returns structured fact objects with metadata
- Used internally for automatic context injection

**Sources:** [memori/__init__.py:90-91](), [memori/memory/recall.py:1-92](), [docs/Introduction.md:43-45]()

---

## CLI and Infrastructure Management

The Memori CLI provides administrative commands for user management, database provisioning, and system setup.

### CLI Command Structure

```mermaid
graph TB
    CLI["python -m memori"]
    
    subgraph UserMgmt["User Management"]
        SIGNUP["sign-up email<br/>Get API key"]
        QUOTA["quota<br/>Check usage limits"]
    end
    
    subgraph EnvSetup["Environment Setup"]
        SETUP["setup<br/>Cache models for performance"]
    end
    
    subgraph DBMgmt["Database Management"]
        CLUSTER["cockroachdb cluster"]
        START["start<br/>Provision serverless cluster"]
        CLAIM["claim<br/>Register cluster ownership"]
        DELETE["delete<br/>Remove cluster"]
    end
    
    subgraph Config["Configuration"]
        ENV_API["MEMORI_API_KEY<br/>Advanced Augmentation"]
        ENV_CONN["MEMORI_COCKROACHDB_CONNECTION_STRING<br/>Default database"]
        ENV_ENT["MEMORI_ENTERPRISE<br/>Enterprise features"]
    end
    
    CLI --> SIGNUP
    CLI --> QUOTA
    CLI --> SETUP
    CLI --> CLUSTER
    
    CLUSTER --> START
    CLUSTER --> CLAIM
    CLUSTER --> DELETE
    
    SIGNUP --> ENV_API
    START --> ENV_CONN
    ENV_API --> QUOTA
```

**CLI Commands:**

| Command | Purpose | Environment Variable Set |
|---------|---------|-------------------------|
| `sign-up <email>` | Register for API key | `MEMORI_API_KEY` |
| `quota` | Check API usage limits | None (reads `MEMORI_API_KEY`) |
| `setup` | Pre-cache models and data | None |
| `cockroachdb cluster start` | Provision CockroachDB | `MEMORI_COCKROACHDB_CONNECTION_STRING` |
| `cockroachdb cluster claim` | Claim cluster ownership | None |
| `cockroachdb cluster delete` | Delete cluster | None |

**Default Connection Behavior:**

```python
# From memori/__init__.py:53-61
def _get_default_connection(self) -> Callable[[], Any]:
    connection_string = os.environ.get("MEMORI_COCKROACHDB_CONNECTION_STRING")
    if connection_string:
        return lambda: psycopg.connect(connection_string)
    
    raise RuntimeError(
        "No connection factory provided. Either pass 'conn' parameter or set "
        "MEMORI_COCKROACHDB_CONNECTION_STRING environment variable."
    )
```

**Sources:** [memori/__init__.py:53-61](), [README.md:223-255](), [docs/Infrastructure.md:1-42](), [docs/CommandLineInterface.md:1-92]()

---

## Dependency Management

Memori uses a minimal core dependency set with optional development dependencies for testing and integration.

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `aiohttp` | >=3.9.0 | Async HTTP for API communication |
| `faiss-cpu` | >=1.7.0 | Vector similarity search |
| `numpy` | >=1.24.0 | Numerical computations |
| `psycopg[binary]` | >=3.1.0 | PostgreSQL driver |
| `sentence-transformers` | >=3.0.0 | Embedding generation |
| `requests` | >=2.32.5 | HTTP for API communication |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `anthropic` | >=0.71.0 | Anthropic LLM integration testing |
| `openai` | >=2.6.0 | OpenAI LLM integration testing |
| `langchain-*` | Various | LangChain framework testing |
| `pytest` | >=8.4.2 | Unit and integration testing |
| `ruff` | >=0.8.0 | Linting and formatting |
| `bandit` | >=1.8.0 | Security scanning |

**Python Version Support:**

- Minimum: Python 3.10 ([pyproject.toml:12]())
- Tested: Python 3.10, 3.11, 3.12 ([pyproject.toml:20-22]())

**Sources:** [pyproject.toml:1-149](), [README.md:26-28]()

---

## System Boundaries and Integration Points

### External Service Dependencies

```mermaid
graph TB
    subgraph MemoriCore["Memori SDK"]
        SDK["Memori Core<br/>Local Python SDK"]
    end
    
    subgraph LLMProviders["LLM Providers (External)"]
        OPENAI_EXT["OpenAI API<br/>api.openai.com"]
        ANTHROPIC_EXT["Anthropic API<br/>api.anthropic.com"]
        GOOGLE_EXT["Google API<br/>generativelanguage.googleapis.com"]
        XAI_EXT["xAI API<br/>api.x.ai"]
    end
    
    subgraph MemoriServices["Memori Services (External)"]
        AUG_API["Advanced Augmentation API<br/>memorilabs.ai"]
        COCKROACH_API["CockroachDB Provisioning<br/>cockroachlabs.com"]
    end
    
    subgraph UserInfra["User Infrastructure"]
        USER_DB[("User's Database<br/>PostgreSQL/MySQL/MongoDB/SQLite")]
    end
    
    SDK --> OPENAI_EXT
    SDK --> ANTHROPIC_EXT
    SDK --> GOOGLE_EXT
    SDK --> XAI_EXT
    SDK --> AUG_API
    SDK --> COCKROACH_API
    SDK --> USER_DB
```

**Integration Boundaries:**

1. **LLM Providers**: Memori wraps but does not replace LLM provider SDKs. The user's LLM client makes actual API calls.

2. **Advanced Augmentation**: Optional external service for enhanced memory extraction. Works with or without API key.

3. **Database**: User-provided database infrastructure. Memori creates schema but does not manage database lifecycle (except CockroachDB CLI tool).

4. **CockroachDB Provisioning**: Optional CLI-based database provisioning for rapid prototyping.

**Sources:** [README.md:1-285](), [docs/Infrastructure.md:1-42](), [memori/__init__.py:1-92]()

---

# Page: Getting Started

# Getting Started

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



This page provides an overview of the installation and initial setup process for Memori. It covers the essential steps to integrate Memori into your application, from installation through your first working integration. For detailed information about specific topics, see [Installation](#2.1), [Quick Start](#2.2), [Basic Usage](#2.3), and [Database Setup](#2.4).

## Prerequisites

Memori requires Python 3.10 or higher and a database for persistent storage. The SDK is designed to integrate with your existing infrastructure without requiring architectural changes.

| Requirement | Details |
|-------------|---------|
| **Python Version** | 3.10, 3.11, or 3.12 |
| **Database** | PostgreSQL, MySQL, MongoDB, SQLite, CockroachDB, or Oracle |
| **LLM Provider** | OpenAI, Anthropic, Google, AWS Bedrock, or xAI account |
| **Connection Method** | DB API 2.0, SQLAlchemy, Django ORM, or direct MongoDB client |

Sources: [pyproject.toml:12](), [pyproject.toml:29-40](), [README.md:183-198]()

## Installation and Setup Workflow

The following diagram illustrates the complete setup process, mapping each step to the specific code constructs you'll use:

```mermaid
graph TD
    Start["Start: New Project"] --> Install["pip install memori"]
    
    Install --> DBChoice{"Choose Database<br/>Connection Method"}
    
    DBChoice -->|"SQLAlchemy"| SQLAlch["Create sessionmaker<br/>from sqlalchemy.orm"]
    DBChoice -->|"DB API 2.0"| DBAPI["Create connection factory<br/>lambda: driver.connect()"]
    DBChoice -->|"Django ORM"| Django["Use Django session<br/>from django.db import connection"]
    DBChoice -->|"MongoDB"| Mongo["Create MongoClient<br/>from pymongo"]
    
    SQLAlch --> MemoriInit["mem = Memori(conn=factory)"]
    DBAPI --> MemoriInit
    Django --> MemoriInit
    Mongo --> MemoriInit
    
    MemoriInit --> Schema["mem.config.storage.build()"]
    
    Schema --> LLMChoice{"Choose LLM<br/>Provider"}
    
    LLMChoice -->|"OpenAI"| OpenAI["mem.openai.register(client)"]
    LLMChoice -->|"Anthropic"| Anthropic["mem.anthropic.register(client)"]
    LLMChoice -->|"Google"| Google["mem.google.register(client)"]
    LLMChoice -->|"xAI"| XAI["mem.xai.register(client)"]
    
    OpenAI --> Attribution["mem.attribution(entity_id, process_id)"]
    Anthropic --> Attribution
    Google --> Attribution
    XAI --> Attribution
    
    Attribution --> Ready["Ready: Start Making<br/>LLM Calls"]
    
    Setup["Optional: python -m memori setup<br/>Cache embedding models"] -.->|"First-run optimization"| Ready
```

Sources: [README.md:44-47](), [README.md:113-128](), [memori/__init__.py:34-51]()

## Core Integration Pattern

Memori follows a consistent integration pattern across all LLM providers and database types. The core workflow involves four operations performed by specific classes:

```mermaid
graph LR
    subgraph "1. Initialize Storage"
        ConnFactory["Connection Factory<br/>(Callable or Object)"]
        MemoriClass["Memori(conn=factory)"]
        ConnFactory --> MemoriClass
    end
    
    subgraph "2. Build Schema"
        StorageManager["config.storage<br/>(StorageManager)"]
        BuildMethod["build() method"]
        MemoriClass --> StorageManager
        StorageManager --> BuildMethod
    end
    
    subgraph "3. Register LLM"
        Provider["Provider Property<br/>(openai/anthropic/etc)"]
        RegisterMethod["register(client)"]
        MemoriClass --> Provider
        Provider --> RegisterMethod
    end
    
    subgraph "4. Set Attribution"
        AttributionMethod["attribution(entity_id,<br/>process_id)"]
        ConfigObject["config<br/>(Config class)"]
        MemoriClass --> ConfigObject
        ConfigObject --> AttributionMethod
    end
    
    subgraph "Result"
        Capture["Automatic Conversation<br/>Capture"]
        Augment["Background Augmentation<br/>(AugmentationManager)"]
        Recall["Context Injection<br/>(Recall API)"]
    end
    
    BuildMethod --> Capture
    RegisterMethod --> Capture
    AttributionMethod --> Capture
    Capture --> Augment
    Augment --> Recall
```

Sources: [memori/__init__.py:33-51](), [memori/__init__.py:63-79](), [README.md:116-128]()

## Minimal Working Example

The simplest integration requires four imports and five lines of setup code. The example below demonstrates the complete initialization sequence using SQLite as the storage backend:

| Step | Code Construct | Purpose |
|------|----------------|---------|
| 1 | `from memori import Memori` | Import main orchestrator class |
| 2 | `from sqlalchemy.orm import sessionmaker` | Create connection factory |
| 3 | `engine = create_engine(...)` | Initialize database engine |
| 4 | `Session = sessionmaker(bind=engine)` | Create session factory |
| 5 | `mem = Memori(conn=Session)` | Instantiate Memori with storage |
| 6 | `mem.config.storage.build()` | Create database schema |
| 7 | `mem.openai.register(client)` | Register LLM provider |
| 8 | `mem.attribution(entity_id, process_id)` | Set attribution context |

After this setup, all calls to `client.chat.completions.create()` are automatically intercepted, stored, and augmented without any additional code changes.

Sources: [README.md:132-165](), [memori/__init__.py:34-51]()

## Key Classes and Their Roles

Understanding the primary classes in Memori helps navigate the integration process:

```mermaid
graph TD
    subgraph "memori/__init__.py"
        Memori["Memori class<br/>Main entry point"]
    end
    
    subgraph "memori/_config.py"
        Config["Config class<br/>Holds state"]
    end
    
    subgraph "memori/storage/__init__.py"
        StorageManager["StorageManager<br/>Database operations"]
    end
    
    subgraph "memori/memory/augmentation.py"
        AugmentationManager["AugmentationManager<br/>Background processing"]
    end
    
    subgraph "memori/memory/recall.py"
        RecallAPI["Recall class<br/>Memory retrieval"]
    end
    
    subgraph "memori/llm/_providers.py"
        OpenAi["OpenAi provider<br/>Wrapper registration"]
        Anthropic["Anthropic provider"]
        Google["Google provider"]
    end
    
    Memori --> Config
    Memori --> StorageManager
    Memori --> AugmentationManager
    Memori --> OpenAi
    Memori --> Anthropic
    Memori --> Google
    
    StorageManager --> Config
    AugmentationManager --> Config
    RecallAPI --> Config
    
    Memori -->|"recall() method"| RecallAPI
```

Sources: [memori/__init__.py:1-92](), [memori/__init__.py:18-28]()

## Attribution Requirements

Memori cannot create memories without attribution. The `attribution()` method sets the context for all subsequent LLM interactions:

| Parameter | Type | Max Length | Purpose |
|-----------|------|------------|---------|
| `entity_id` | string | 100 chars | Identifies WHO (user, customer, etc.) |
| `process_id` | string | 100 chars | Identifies WHAT (agent, application, etc.) |

The attribution context persists across all LLM calls until explicitly changed. Sessions are auto-generated as UUIDs but can be manually controlled via `new_session()` or `set_session(id)`.

Sources: [memori/__init__.py:63-79](), [memori/__init__.py:81-88](), [README.md:73-100]()

## Database Schema Initialization

The `config.storage.build()` method creates or updates the database schema. This method should be executed:

- Once during initial application setup
- After upgrading to a new Memori version
- Via CI/CD pipeline during deployment

The method performs automatic migrations and is idempotent—it can be safely called multiple times without data loss.

```mermaid
graph LR
    BuildCall["mem.config.storage.build()"] --> Adapter["Storage Adapter<br/>(Database-specific)"]
    
    Adapter --> CreateTables["Create Tables:<br/>- memori_conversation<br/>- memori_conversation_message<br/>- memori_entity_fact<br/>- memori_entity_preference<br/>- memori_process_skill<br/>- etc."]
    
    CreateTables --> Indexes["Create Indexes:<br/>- Vector search indexes<br/>- Foreign key indexes<br/>- Timestamp indexes"]
    
    Indexes --> Complete["Schema Ready"]
```

Sources: [README.md:113-118](), [README.md:150]()

## Environment Variables

Memori uses environment variables for optional configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `MEMORI_API_KEY` | API key for Advanced Augmentation service | None (IP-based rate limiting) |
| `MEMORI_ENTERPRISE` | Enable enterprise features | `0` (disabled) |
| `MEMORI_COCKROACHDB_CONNECTION_STRING` | Default database connection if `conn` not provided | None |

The `MEMORI_API_KEY` increases rate limits for the Advanced Augmentation service. Without it, the service operates with IP-based rate limiting suitable for development. Obtain an API key via `python -m memori sign-up <email>`.

Sources: [memori/__init__.py:36-37](), [memori/__init__.py:53-61](), [README.md:221-233]()

## Performance Optimization

The optional `setup` command pre-caches embedding models for improved first-run performance:

```bash
python -m memori setup
```

Without this step, Memori automatically downloads and caches the `all-mpnet-base-v2` sentence-transformer model on first use, which adds approximately 10-20 seconds to initial execution. The setup command performs this caching in advance.

Sources: [README.md:102-110]()

## Connection Factory Pattern

Memori accepts any callable that returns a database connection or session. This pattern provides maximum flexibility:

```mermaid
graph TD
    subgraph "Valid Connection Patterns"
        Lambda["Lambda Function<br/>lambda: psycopg.connect(url)"]
        SessionMaker["SQLAlchemy SessionMaker<br/>sessionmaker(bind=engine)"]
        Function["Custom Function<br/>def get_connection(): ..."]
        Partial["Functools Partial<br/>partial(driver.connect, ...)"]
        Direct["Direct Connection Object<br/>(with .cursor() method)"]
    end
    
    Lambda --> Memori["Memori(conn=factory)"]
    SessionMaker --> Memori
    Function --> Memori
    Partial --> Memori
    Direct --> Memori
    
    Memori --> Check{"Is conn callable?"}
    
    Check -->|"Yes"| CallIt["Call it: conn()"]
    Check -->|"No"| UseIt["Use it directly"]
    
    CallIt --> Connection["Database Connection"]
    UseIt --> Connection
```

Sources: [memori/__init__.py:34](), [memori/__init__.py:53-61]()

## Zero-Latency Architecture

Memori's design ensures that conversation capture adds no latency to LLM responses. The following sequence shows the synchronous and asynchronous operations:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Wrapper as "LLM Wrapper<br/>(registered client)"
    participant Storage as "StorageManager<br/>(synchronous)"
    participant LLM as "External LLM API"
    participant Augment as "AugmentationManager<br/>(background thread)"
    
    App->>Wrapper: "client.chat.completions.create()"
    
    rect rgb(240, 240, 240)
        Note over Wrapper,Storage: Synchronous - No Added Latency
        Wrapper->>Storage: "Store messages"
        Storage-->>Wrapper: "Stored (fast)"
        Wrapper->>LLM: "Forward request"
        LLM-->>Wrapper: "LLM response"
        Wrapper->>Storage: "Store response"
        Storage-->>Wrapper: "Stored (fast)"
    end
    
    Wrapper-->>App: "Return response"
    
    rect rgb(240, 240, 240)
        Note over Storage,Augment: Asynchronous - Zero Latency Impact
        Storage->>Augment: "Trigger augmentation (async)"
        Augment->>Augment: "Extract facts/preferences/skills"
        Augment->>Augment: "Generate embeddings"
        Augment->>Storage: "Store enhanced memories"
    end
```

Sources: [README.md:219](), Diagram 3 from system architecture

## Next Steps

After completing the basic setup, explore these topics in detail:

- **[Installation](#2.1)**: Detailed installation instructions including Python version management and dependency installation
- **[Quick Start](#2.2)**: Complete working examples for multiple database and LLM combinations
- **[Basic Usage](#2.3)**: In-depth coverage of attribution, session management, and recall operations
- **[Database Setup](#2.4)**: Database-specific configuration and connection methods for all supported datastores

For information about specific LLM providers, see [LLM Integrations](#4). For database-specific guides, see [Database Integrations](#5).

Sources: Table of contents structure

---

# Page: Installation

# Installation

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



This document covers the installation of the Memori Python SDK, including package installation, dependency requirements, database driver setup, and initial configuration. For database-specific connection patterns and schema setup, see [Database Setup](#2.4). For obtaining and configuring API keys, see [API Key Management](#8.3).

## Prerequisites

Memori requires Python 3.10 or higher. The package supports Python 3.10, 3.11, and 3.12.

| Requirement | Version | Notes |
|------------|---------|-------|
| Python | 3.10+ | Tested on 3.10, 3.11, 3.12 |
| pip | Latest | For package installation |
| Database | Any supported | See supported databases below |

**Sources:** [pyproject.toml:12](), [pyproject.toml:20-22]()

## Basic Installation

Install Memori using pip:

```bash
pip install memori
```

This command installs the `memori` package and all core dependencies. The package is distributed via PyPI and includes pre-built binary wheels for common platforms.

**Sources:** [README.md:44-48]()

## Core Dependencies

The following dependencies are automatically installed with Memori:

| Package | Version | Purpose |
|---------|---------|---------|
| `aiohttp` | >=3.9.0 | Asynchronous HTTP client for API calls |
| `botocore` | >=1.34.0 | AWS SDK for Bedrock support |
| `faiss-cpu` | >=1.7.0 | Vector similarity search for recall |
| `grpcio` | >=1.60.0 | gRPC support for certain providers |
| `numpy` | >=1.24.0 | Numerical operations for embeddings |
| `protobuf` | >=4.25.0,<6.0.0 | Protocol buffer serialization |
| `psycopg[binary]` | >=3.1.0 | PostgreSQL driver (default connection) |
| `pyfiglet` | >=0.8.0 | CLI banner rendering |
| `requests` | >=2.32.5 | HTTP client for API calls |
| `sentence-transformers` | >=3.0.0 | Embedding generation (all-mpnet-base-v2) |

**Sources:** [pyproject.toml:29-40]()

## Dependency Installation Flow

```mermaid
graph TD
    PIP["pip install memori"]
    CORE["Core Package<br/>memori"]
    
    CORE --> AIOHTTP["aiohttp<br/>Async HTTP"]
    CORE --> BOTO["botocore<br/>AWS Support"]
    CORE --> FAISS["faiss-cpu<br/>Vector Search"]
    CORE --> PSYCOPG["psycopg[binary]<br/>PostgreSQL Driver"]
    CORE --> SENTENCE["sentence-transformers<br/>Embeddings"]
    
    SENTENCE --> TORCH["torch<br/>Deep Learning"]
    SENTENCE --> TRANSFORMERS["transformers<br/>NLP Models"]
    
    PSYCOPG --> LIBPQ["libpq<br/>PostgreSQL C Library"]
    
    PIP --> CORE
```

**Sources:** [pyproject.toml:29-40]()

## Database Driver Requirements

Memori is database-agnostic but requires appropriate drivers for your chosen database. The `psycopg` driver (for PostgreSQL) is included by default. For other databases, install the corresponding driver:

| Database | Driver Package | Installation Command |
|----------|---------------|---------------------|
| PostgreSQL, CockroachDB, Neon | `psycopg[binary]` | Included by default |
| MySQL, MariaDB | `pymysql` or `mysqlclient` | `pip install pymysql` |
| SQLite | `sqlite3` | Built into Python |
| MongoDB | `pymongo` | `pip install pymongo` |
| Oracle | `oracledb` or `cx_Oracle` | `pip install oracledb` |

For SQLAlchemy connections, install the appropriate SQLAlchemy dialect:

```bash
# For MySQL with SQLAlchemy
pip install sqlalchemy pymysql

# For CockroachDB with SQLAlchemy
pip install sqlalchemy sqlalchemy-cockroachdb
```

**Sources:** [README.md:183-198](), [pyproject.toml:36]()

## Optional Setup Command

After installation, run the setup command to optimize first-run performance:

```bash
python -m memori setup
```

This command performs the following operations:

1. Downloads and caches the `all-mpnet-base-v2` embedding model (~420MB)
2. Initializes FAISS vector search indices
3. Validates environment configuration
4. Pre-compiles protobuf definitions

If you skip this step, Memori will perform these operations automatically on first use, which will cause the first execution to be slower. Subsequent executions will use the cached data.

**Sources:** [README.md:102-110]()

## Environment Variables

Memori uses environment variables for configuration. All environment variables are optional and have sensible defaults.

### MEMORI_API_KEY

The API key for Advanced Augmentation service. Without this key, the service uses IP-based rate limiting.

```bash
export MEMORI_API_KEY="your-api-key-here"
```

To obtain an API key, use the CLI:

```bash
python -m memori sign-up your-email@example.com
```

**Sources:** [memori/__init__.py:36](), [README.md:229-233]()

### MEMORI_ENTERPRISE

Enables enterprise features when set to "1". Defaults to "0" (disabled).

```bash
export MEMORI_ENTERPRISE="1"
```

**Sources:** [memori/__init__.py:37]()

### MEMORI_COCKROACHDB_CONNECTION_STRING

Default database connection string. If provided, Memori uses this connection when no `conn` parameter is passed to the `Memori()` constructor.

```bash
export MEMORI_COCKROACHDB_CONNECTION_STRING="postgresql://user:pass@host:26257/db?sslmode=verify-full"
```

This is particularly useful for quick starts and CLI operations. The variable name references CockroachDB but works with any PostgreSQL-compatible database.

**Sources:** [memori/__init__.py:54-61]()

## Environment Configuration Flow

```mermaid
graph LR
    subgraph "Memori Initialization"
        INIT["Memori() constructor"]
    end
    
    subgraph "Environment Variables"
        API_KEY["MEMORI_API_KEY"]
        ENTERPRISE["MEMORI_ENTERPRISE"]
        CONN_STR["MEMORI_COCKROACHDB_<br/>CONNECTION_STRING"]
    end
    
    subgraph "Config Object"
        CONFIG["config.api_key"]
        CONF_ENT["config.enterprise"]
        CONF_CONN["Default Connection"]
    end
    
    INIT --> CONFIG
    INIT --> CONF_ENT
    INIT --> CONF_CONN
    
    API_KEY -.->|os.environ.get| CONFIG
    ENTERPRISE -.->|os.environ.get| CONF_ENT
    CONN_STR -.->|os.environ.get| CONF_CONN
```

**Sources:** [memori/__init__.py:34-44](), [memori/__init__.py:53-61]()

## Development Dependencies

For development and testing, install the development dependency group:

```bash
pip install -e ".[dev]"
```

This installs additional packages for:

| Category | Packages |
|----------|----------|
| LLM Providers | `openai`, `anthropic`, `google-genai`, `xai-sdk` |
| AI Frameworks | `langchain-core`, `langchain-openai`, `pydantic-ai` |
| Testing | `pytest`, `pytest-asyncio`, `pytest-cov`, `pytest-mock` |
| Code Quality | `ruff`, `bandit`, `pre-commit` |
| Database Drivers | `pymongo`, `pymysql`, `oracledb`, `psycopg2-binary` |
| Security | `pip-audit` |

**Sources:** [pyproject.toml:121-148]()

## Verification

After installation, verify that Memori is correctly installed:

```python
import memori
print(memori.__version__)  # Should print version number
```

Or check available CLI commands:

```bash
python -m memori
```

This displays the CLI menu with available commands:
- `setup`: Cache data for performance
- `sign-up`: Register for API key
- `quota`: Check usage limits
- `cockroachdb cluster`: Manage CockroachDB clusters

**Sources:** [README.md:247-255](), [memori/__init__.py:1-9]()

## Import Structure

After installation, the primary import is the `Memori` class:

```python
from memori import Memori
```

The `Memori` class provides access to all functionality:
- LLM provider integrations via properties: `.openai`, `.anthropic`, `.google`, `.xai`, `.langchain`, `.pydantic_ai`
- Configuration via `.config`
- Attribution via `.attribution(entity_id, process_id)`
- Session management via `.new_session()`, `.set_session(id)`
- Recall API via `.recall(query, limit)`

**Sources:** [memori/__init__.py:30-51](), [memori/__init__.py:63-91]()

## Minimal Working Example

Once installed, create a minimal working example to verify functionality:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup database connection
engine = create_engine("sqlite:///memori.db")
SessionLocal = sessionmaker(bind=engine)

# Initialize Memori
mem = Memori(conn=SessionLocal)

# Verify initialization
print(f"Session ID: {mem.config.session_id}")
print(f"Storage: {type(mem.config.storage).__name__}")
print(f"Augmentation: {type(mem.config.augmentation).__name__}")
```

This verifies that:
1. The package imports correctly
2. Database connection is established
3. Core components initialize successfully

**Sources:** [README.md:132-150](), [memori/__init__.py:34-44]()

## Connection Factory Pattern

Memori expects a connection factory (callable that returns a connection or session) rather than a direct connection. This pattern ensures proper connection management:

```python
# Correct: Pass sessionmaker (factory)
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)

# Incorrect: Pass session instance
session = SessionLocal()
mem = Memori(conn=session)  # Don't do this
```

For MongoDB, pass a function that returns the database:

```python
def get_db():
    return mongo_client["database_name"]

mem = Memori(conn=get_db)
```

**Sources:** [memori/__init__.py:34](), [docs/features/Databases.md:104-126]()

## Post-Installation Configuration

After installing Memori and database drivers, you must build the database schema before use. This is covered in detail in [Database Setup](#2.4), but the basic command is:

```python
Memori(conn=SessionLocal).config.storage.build()
```

This creates all required tables, indices, and performs automatic migrations if needed.

**Sources:** [README.md:113-118](), [docs/features/Databases.md:130-138]()

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'memori'` | Package not installed | Run `pip install memori` |
| `ImportError: libpq.so not found` | PostgreSQL libraries missing | Install system PostgreSQL libraries |
| `RuntimeError: No connection factory provided` | No `conn` parameter or env var | Pass `conn` or set `MEMORI_COCKROACHDB_CONNECTION_STRING` |
| Slow first execution | Embedding model not cached | Run `python -m memori setup` |
| `ModuleNotFoundError` for database driver | Driver not installed | Install appropriate driver (e.g., `pip install pymongo`) |

**Sources:** [memori/__init__.py:58-61]()

---

# Page: Quick Start

# Quick Start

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



This page provides a minimal working example to get Memori running in under 5 minutes. It demonstrates the essential steps: initializing Memori with a database connection, registering an LLM client, setting attribution, and capturing your first conversation with automatic memory enhancement.

For detailed installation instructions, see [Installation](#2.1). For in-depth usage patterns including recall and session management, see [Basic Usage](#2.3). For database-specific configuration options, see [Database Setup](#2.4).

## Prerequisites

- Python 3.10 or higher
- An OpenAI API key (or other LLM provider)
- Memori installed: `pip install memori`

Sources: [docs/getting-started/quickstart.md:13-15]()

## Complete Working Example

The following example demonstrates a complete Memori integration using OpenAI and SQLite. This is the fastest path to seeing Memori in action.

```python
import os
import sqlite3

from memori import Memori
from openai import OpenAI


def get_sqlite_connection():
    return sqlite3.connect("memori.db")


# Step 1: Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Step 2: Initialize Memori with connection factory and register LLM
memori = Memori(conn=get_sqlite_connection).llm.register(client)

# Step 3: Set attribution (who and what)
memori.attribution(entity_id="123456", process_id="test-ai-agent")

# Step 4: Build database schema (run once)
memori.config.storage.build()

# Step 5: First conversation - establish context
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "user", "content": "My favorite color is blue."}
    ]
)
print(response.choices[0].message.content + "\n")

# Step 6: Wait for augmentation (required for short-lived scripts)
memori.augmentation.wait()

# Step 7: Reset context (new Memori instance, same attribution)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
memori = Memori(conn=get_sqlite_connection).llm.register(client)
memori.attribution(entity_id="123456", process_id="test-ai-agent")

# Step 8: Second conversation - memory automatically recalled
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "user", "content": "What's my favorite color?"}
    ]
)
print(response.choices[0].message.content + "\n")
```

**Important for short-lived scripts:** The `augmentation.wait()` call ensures that background memory augmentation completes before the script exits. This is necessary for command-line programs but not for long-running applications like web servers.

Sources: [docs/getting-started/quickstart.md:43-90](), [docs/getting-started/basic-usage.md:73-122]()

## Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant MemoriClass as "Memori.__init__()"
    participant LlmRegistry as "llm.register()"
    participant Config as "config.storage"
    participant DB as "sqlite3.Connection"
    participant Client as "OpenAI Client (wrapped)"
    participant AugMgr as "augmentation.wait()"

    App->>MemoriClass: "Memori(conn=get_sqlite_connection)"
    MemoriClass->>Config: "StorageManager(config).start(conn)"
    MemoriClass->>MemoriClass: "AugmentationManager(config).start(conn)"
    
    App->>LlmRegistry: ".llm.register(client)"
    LlmRegistry->>Client: "Wrap OpenAI client"
    
    App->>MemoriClass: ".attribution(entity_id, process_id)"
    MemoriClass->>Config: "config.entity_id = entity_id"
    MemoriClass->>Config: "config.process_id = process_id"
    
    App->>Config: ".config.storage.build()"
    Config->>DB: "CREATE TABLE memori_conversation..."
    Config->>DB: "CREATE TABLE memori_entity_fact..."
    Config->>DB: "CREATE TABLE memori_knowledge_graph..."
    
    App->>Client: "client.chat.completions.create(...)"
    Client->>Client: "Forward to OpenAI API"
    Client->>DB: "Store messages (sync)"
    Client-->>App: "Return response"
    
    Note over Client,AugMgr: "Background Processing"
    Client-->>AugMgr: "enqueue(AugmentationInput)"
    
    App->>AugMgr: ".augmentation.wait()"
    AugMgr->>DB: "Extract and store facts"
    AugMgr-->>App: "Complete"
```

**Diagram: Memori Initialization Sequence with Code Entities**

This diagram maps the initialization flow to actual code entities from [memori/__init__.py:72-171](). The sequence shows setup phase (lines 73-91), LLM registration (lines 44-69), attribution (lines 113-128), schema building, and conversation capture with background augmentation (lines 73-105 in augmentation manager).

Sources: [memori/__init__.py:72-171](), [memori/memory/augmentation/_manager.py:34-95](), [docs/getting-started/quickstart.md:43-90]()

## Step-by-Step Breakdown

### Step 1: Initialize Database Connection

Memori requires a callable that returns database connections. For this example, we use a simple function that returns a SQLite connection.

```python
import sqlite3

def get_sqlite_connection():
    return sqlite3.connect("memori.db")
```

The connection factory can also be a SQLAlchemy `sessionmaker`, Django ORM session factory, or PyMongo database object. See [Database Setup](#2.4) for other patterns.

Sources: [docs/getting-started/quickstart.md:51-52](), [memori/__init__.py:103-111]()

### Step 2: Initialize Memori with Connection Factory

Create a `Memori` instance by passing the connection factory to the `conn` parameter. This initializes the storage and augmentation managers.

```python
from memori import Memori

memori = Memori(conn=get_sqlite_connection)
```

The `Memori.__init__()` method at [memori/__init__.py:73-102]() sets up the `Config` object, initializes `StorageManager` and `AugmentationManager`, and prepares LLM provider integrations.

Sources: [memori/__init__.py:73-102](), [docs/getting-started/quickstart.md:57]()

### Step 3: Register LLM Client

Register your LLM client using either the generic `llm.register()` method or provider-specific methods like `openai.register()`. Registration wraps the client to intercept calls transparently.

```python
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
memori = Memori(conn=get_sqlite_connection).llm.register(client)
```

The `LlmRegistry.register()` method at [memori/__init__.py:44-69]() detects the provider and wraps the client appropriately. After registration, use `client` exactly as before—Memori operates transparently.

Sources: [memori/__init__.py:40-69](), [docs/getting-started/quickstart.md:55-57]()

### Step 4: Set Attribution

Attribution defines who (`entity_id`) and what (`process_id`) is creating memories. Both parameters are required and must be 100 characters or less.

```python
memori.attribution(entity_id="123456", process_id="test-ai-agent")
```

The `attribution()` method at [memori/__init__.py:113-129]() stores these values in the `Config` object. The `session_id` is auto-generated via `uuid4()` at initialization.

| Parameter | Purpose | Constraint |
|-----------|---------|------------|
| `entity_id` | User, customer, organization | ≤100 characters |
| `process_id` | Agent, application, workflow | ≤100 characters |
| `session_id` | Auto-generated conversation group | UUID, managed automatically |

Sources: [memori/__init__.py:113-129](), [docs/getting-started/quickstart.md:58]()

### Step 5: Build Database Schema

Execute `build()` once to create the necessary database tables. Run this during deployment, in CI/CD, or after Memori version updates.

```python
memori.config.storage.build()
```

This creates tables including:
- `memori_conversation` - Conversation groupings
- `memori_conversation_message` - Raw LLM interactions  
- `memori_entity_fact` - Facts with embeddings
- `memori_knowledge_graph` - Semantic triples
- `memori_process_attribute` - Process skills/rules
- `memori_session` - Session metadata

Schema migrations are applied automatically when needed.

Sources: [docs/getting-started/quickstart.md:59](), [docs/getting-started/basic-usage.md:23-25]()

### Step 6: Use Your LLM Client Normally

After setup, use your LLM client exactly as you normally would. Memori intercepts calls transparently:

```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "My favorite color is blue."}]
)
print(response.choices[0].message.content)
```

Memori automatically:
1. **Captures the conversation** (synchronous, zero latency added)
2. **Enqueues augmentation** (asynchronous background processing)
3. **Extracts facts** from conversation history
4. **Generates embeddings** for semantic search (768-dim vectors)
5. **Updates knowledge graph** with semantic triples

### Step 7: Wait for Augmentation (Short-Lived Scripts Only)

For command-line scripts that exit quickly, call `augmentation.wait()` to ensure background processing completes:

```python
memori.augmentation.wait()
```

This is **not needed** for long-running applications like web servers. The `wait()` method at [memori/memory/augmentation/_manager.py:168-210]() blocks until all pending augmentation tasks and database writes complete.

Sources: [docs/getting-started/quickstart.md:61-73](), [memori/memory/augmentation/_manager.py:168-210]()

## Component Architecture

```mermaid
graph TB
    subgraph "Application Code"
        App["main.py"]
        ConnFactory["get_sqlite_connection()"]
        ClientInit["OpenAI(api_key=...)"]
    end
    
    subgraph "Memori Class (memori/__init__.py:72)"
        MemoriInit["Memori.__init__(conn)"]
        ConfigObj["self.config = Config()"]
        StorageMgr["StorageManager(config)"]
        AugMgr["AugmentationManager(config)"]
        LlmReg["self.llm = LlmRegistry(self)"]
    end
    
    subgraph "Registration & Attribution"
        Register["llm.register(client)"]
        Attribution["attribution(entity_id, process_id)"]
        ConfigEntityId["config.entity_id"]
        ConfigProcessId["config.process_id"]
        ConfigSessionId["config.session_id (uuid4)"]
    end
    
    subgraph "Storage Layer"
        Build["config.storage.build()"]
        Tables["memori_conversation<br/>memori_entity_fact<br/>memori_knowledge_graph"]
    end
    
    subgraph "Runtime"
        ClientWrapped["Wrapped OpenAI Client"]
        AugWait["augmentation.wait()"]
        DbWriter["DbWriterRuntime"]
    end
    
    App --> ConnFactory
    App --> ClientInit
    App --> MemoriInit
    
    MemoriInit --> ConfigObj
    MemoriInit --> StorageMgr
    MemoriInit --> AugMgr
    MemoriInit --> LlmReg
    
    ConnFactory --> StorageMgr
    ConnFactory --> AugMgr
    
    LlmReg --> Register
    ClientInit --> Register
    Register --> ClientWrapped
    
    MemoriInit --> Attribution
    Attribution --> ConfigEntityId
    Attribution --> ConfigProcessId
    Attribution --> ConfigSessionId
    
    StorageMgr --> Build
    Build --> Tables
    
    ClientWrapped -.stores to.-> Tables
    AugMgr --> DbWriter
    App --> AugWait
    DbWriter -.batched writes.-> Tables
```

**Diagram: Memori Component Architecture with Code Entities**

This diagram maps initialization flow to code entities. `Memori.__init__()` at [memori/__init__.py:73-102]() creates `Config`, `StorageManager`, and `AugmentationManager`. The `LlmRegistry` at [memori/__init__.py:40-69]() handles client registration. Attribution is set via [memori/__init__.py:113-129](). Background writes are managed by `DbWriterRuntime` at [memori/memory/augmentation/_db_writer.py:53-165]().

Sources: [memori/__init__.py:40-171](), [memori/memory/augmentation/_manager.py:34-211](), [memori/memory/augmentation/_db_writer.py:53-165]()

## What Happens During LLM Calls

After initialization, Memori operates in three phases for each LLM interaction:

### Phase 1: Capture (Synchronous, Zero Latency)

When your application calls `client.chat.completions.create()`:
1. **Intercept** - Wrapped client intercepts the call
2. **Store messages** - Write to `memori_conversation_message` (synchronous)
3. **Forward request** - Send to OpenAI API
4. **Store response** - Write response to database
5. **Return** - Return response to your application

Zero latency is added to the LLM call itself. Storage operations are optimized for minimal overhead.

### Phase 2: Augmentation (Asynchronous, Background)

After conversation storage, `AugmentationManager` at [memori/memory/augmentation/_manager.py:73-95]() enqueues background processing:
1. **Extract facts** - Named-entity recognition and fact extraction via Memori API
2. **Generate embeddings** - Create 768-dim vectors using `all-mpnet-base-v2` model
3. **Store facts** - Write to `memori_entity_fact` table with embeddings
4. **Update knowledge graph** - Store semantic triples in `memori_knowledge_graph`
5. **Batch writes** - `DbWriterRuntime` batches operations for efficiency

The `DbWriterRuntime` at [memori/memory/augmentation/_db_writer.py:91-143]() processes writes in batches to minimize database connections.

### Phase 3: Recall (Automatic, Next Call)

On subsequent LLM calls, Memori automatically injects relevant context by performing semantic search over stored facts and injecting them into the conversation history before forwarding to the LLM provider.

Sources: [memori/memory/augmentation/_manager.py:73-153](), [memori/memory/augmentation/_db_writer.py:53-165](), High-Level System Architecture Diagram 2

## Verification Steps

After completing the Quick Start example, verify Memori is working:

### Check Database Tables

Inspect the SQLite database to confirm schema creation:

```bash
echo "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'memori_%';" | sqlite3 memori.db
```

Expected tables:
- `memori_conversation`
- `memori_conversation_message`
- `memori_entity_fact`
- `memori_knowledge_graph`
- `memori_process_attribute`
- `memori_entity`
- `memori_process`
- `memori_session`
- `memori_schema_version`

### Check Stored Data

Query conversation messages and extracted facts:

```bash
echo "SELECT * FROM memori_conversation_message;" | sqlite3 memori.db
echo "SELECT * FROM memori_entity_fact;" | sqlite3 memori.db
echo "SELECT * FROM memori_knowledge_graph;" | sqlite3 memori.db
```

You should see stored messages from your conversations and extracted facts after augmentation completes.

Sources: [docs/getting-started/quickstart.md:104-109]()

## Initialization State Transitions

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> StorageInitialized: "Memori(conn=get_sqlite_connection)"
    note right of StorageInitialized
        config: Config
        storage: StorageManager
        augmentation: AugmentationManager
    end note
    
    StorageInitialized --> ClientRegistered: "llm.register(client)"
    note right of ClientRegistered
        OpenAI client wrapped
        Ready to intercept calls
    end note
    
    ClientRegistered --> AttributionSet: "attribution(entity_id, process_id)"
    note right of AttributionSet
        config.entity_id set
        config.process_id set
        config.session_id (UUID)
    end note
    
    AttributionSet --> SchemaReady: "config.storage.build()"
    note right of SchemaReady
        Database tables created
        Ready for conversations
    end note
    
    SchemaReady --> OperationalSync: "client.chat.completions.create()"
    note right of OperationalSync
        Messages stored (sync)
        Response returned immediately
    end note
    
    OperationalSync --> OperationalAsync: "Background augmentation"
    note right of OperationalAsync
        Facts extracted (async)
        Embeddings generated
        Knowledge graph updated
    end note
    
    OperationalAsync --> Complete: "augmentation.wait()"
    Complete --> [*]
```

**Diagram: Memori Initialization State Machine**

This state machine shows required setup steps before Memori can capture memories. Each transition corresponds to a method call in the Quick Start example. States map to internal system readiness levels.

Sources: [memori/__init__.py:73-171](), [docs/getting-started/quickstart.md:43-90]()

## Common Setup Patterns

### Pattern 1: Command-Line Script

For command-line scripts that exit after execution, always call `augmentation.wait()`:

```python
import os
import sqlite3
from memori import Memori
from openai import OpenAI

def get_sqlite_connection():
    return sqlite3.connect("memori.db")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
memori = Memori(conn=get_sqlite_connection).llm.register(client)
memori.attribution(entity_id="user-123", process_id="cli-tool")

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
print(response.choices[0].message.content)

# Required: wait for augmentation to complete before exit
memori.augmentation.wait()
```

### Pattern 2: Long-Running Application (Web Server)

For web servers and long-running applications, `augmentation.wait()` is **not needed**:

```python
from fastapi import FastAPI
from memori import Memori
from openai import OpenAI
import os

# Initialize once at startup
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
memori = Memori(conn=get_connection_factory).llm.register(client)

app = FastAPI()

@app.post("/chat")
async def chat(user_id: str, message: str):
    memori.attribution(entity_id=user_id, process_id="api-chatbot")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": message}]
    )
    return {"response": response.choices[0].message.content}
    # No wait() needed - augmentation runs in background
```

### Pattern 3: Schema Management in CI/CD

Build schema during deployment or database migrations:

```python
# deploy.py or migration script
from memori import Memori

# Run once during deployment
Memori(conn=connection_factory).config.storage.build()
print("Memori schema created/updated")
```

Sources: [docs/getting-started/quickstart.md:69-73](), [docs/getting-started/basic-usage.md:101-105](), [memori/memory/augmentation/_manager.py:168-210]()

## Optional: Setup Command

After installation, optionally run the setup command to pre-download embedding models:

```bash
python -m memori setup
```

This command pre-downloads the `all-mpnet-base-v2` embedding model (~420MB). If skipped, Memori downloads it automatically on first use, causing a one-time delay.

**When to run:** Include in CI/CD pipelines or Docker image builds to avoid runtime downloads.

Sources: [docs/getting-started/basic-usage.md:9-17]()

## Next Steps

| Topic | Page | Description |
|-------|------|-------------|
| Basic usage patterns | [Basic Usage](#2.3) | Session management, recall, augmentation.wait() |
| Database configuration | [Database Setup](#2.4) | PostgreSQL, MySQL, MongoDB connection patterns |
| Attribution concepts | [Attribution System](#3.1) | Entity, process, and session ID organization |
| Memory types | [Memory Types](#3.2) | Facts, preferences, skills, rules, events |
| Other LLM providers | [Anthropic](#4.2), [Google](#4.3) | Claude and Gemini integration |
| Semantic search | [Recall API](#7.2) | Manual memory retrieval and ranking |
| Background processing | [Advanced Augmentation](#7.1) | Fact extraction and API keys |

## Summary

This Quick Start demonstrated the minimal steps to integrate Memori:

| Step | Code | Purpose |
|------|------|---------|
| 1. Database | `Session = sessionmaker(bind=engine)` | Create connection factory |
| 2. Initialize | `mem = Memori(conn=Session)` | Create Memori instance |
| 3. Register | `.openai.register(client)` | Wrap LLM client |
| 4. Attribution | `.attribution(entity_id, process_id)` | Set memory context |
| 5. Schema | `.config.storage.build()` | Create database tables |
| 6. Use | `client.chat.completions.create(...)` | Normal LLM usage with automatic memory |

With these steps complete, Memori automatically captures conversations, extracts facts, and injects relevant context into future LLM interactions—all without modifying your existing LLM integration code.

Sources: [README.md:132-165]()

---

# Page: Basic Usage

# Basic Usage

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



This page covers core usage patterns for Memori including initialization, LLM client registration, attribution setup, session management, and basic recall operations. For detailed information about database connection methods, see [Database Setup](#2.4). For deeper concepts about attribution and memory types, see [Attribution System](#3.1) and [Memory Types](#3.2).

---

## Initializing Memori

The `Memori` class is the central orchestrator for all memory operations. Instantiation requires a database connection factory or connection object.

### Connection Factory Pattern

Memori accepts a callable that returns a database connection. This pattern supports connection pooling and lazy connection creation:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create a connection factory
engine = create_engine("sqlite:///memori.db")
SessionFactory = sessionmaker(bind=engine)

# Initialize Memori with the factory
mem = Memori(conn=SessionFactory)
```

The `conn` parameter in [memori/__init__.py:34]() accepts:
- **Callable**: A function that returns a connection (recommended for connection pooling)
- **Connection object**: Direct connection instance
- **None**: Falls back to `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable

### Default Connection Behavior

When no `conn` parameter is provided, Memori attempts to use a CockroachDB connection string from the environment:

```python
# Relies on MEMORI_COCKROACHDB_CONNECTION_STRING
mem = Memori()
```

The default connection logic is implemented in [memori/__init__.py:53-61](), which raises a `RuntimeError` if no connection is available.

**Sources:** [memori/__init__.py:33-61](), [README.md:116-128]()

---

## Registering LLM Clients

Memori intercepts LLM API calls by wrapping client objects. Each LLM provider has a dedicated property on the `Memori` instance for registration.

### Registration Pattern

```python
from openai import OpenAI
from memori import Memori

client = OpenAI(api_key="sk-...")
mem = Memori(conn=connection_factory)

# Register the client - returns the wrapped client
wrapped_client = mem.openai.register(client)
```

After registration, use the original `client` object normally. Memori automatically captures all conversations without code changes.

### Available Providers

The following LLM providers are supported for registration:

| Provider Property | LLM Service | Wrapper Class |
|------------------|-------------|---------------|
| `mem.openai` | OpenAI GPT models | `LlmProviderOpenAi` |
| `mem.anthropic` | Anthropic Claude | `LlmProviderAnthropic` |
| `mem.google` | Google Gemini | `LlmProviderGoogle` |
| `mem.xai` | xAI Grok | `LlmProviderXAi` |
| `mem.langchain` | LangChain framework | `LlmProviderLangChain` |
| `mem.pydantic_ai` | Pydantic AI framework | `LlmProviderPydanticAi` |

All provider wrappers are initialized in [memori/__init__.py:46-51]() and support synchronous, asynchronous, and streaming modes.

### Provider Registration Diagram

```mermaid
graph LR
    User["User Code"]
    Memori["Memori Instance"]
    
    OpenAI["client = OpenAI()"]
    Anthropic["client = Anthropic()"]
    Google["client = GoogleGenerativeAI()"]
    
    WrapperOpenAI["mem.openai.register()"]
    WrapperAnthropic["mem.anthropic.register()"]
    WrapperGoogle["mem.google.register()"]
    
    Storage["StorageManager"]
    Augmentation["AugmentationManager"]
    
    User --> OpenAI
    User --> Anthropic
    User --> Google
    
    OpenAI --> WrapperOpenAI
    Anthropic --> WrapperAnthropic
    Google --> WrapperGoogle
    
    WrapperOpenAI --> Memori
    WrapperAnthropic --> Memori
    WrapperGoogle --> Memori
    
    Memori --> Storage
    Memori --> Augmentation
```

**Sources:** [memori/__init__.py:46-51](), [README.md:62-70](), [README.md:167-175]()

---

## Setting Attribution

Attribution is **required** for Memori to create memories. Without attribution, conversations are captured but not augmented or recalled.

### Attribution Dimensions

Attribution occurs across two required dimensions:

| Dimension | Purpose | Example Value |
|-----------|---------|---------------|
| `entity_id` | Identifies who/what is interacting (user, customer, device) | `"user-123"`, `"customer-456"` |
| `process_id` | Identifies the application or agent | `"chatbot-v2"`, `"support-agent"` |

The `session_id` is auto-generated and managed automatically (see [Session Management](#session-management)).

### Setting Attribution

Use the `.attribution()` method to set `entity_id` and `process_id`:

```python
mem = Memori(conn=connection_factory)

# Set attribution before any LLM calls
mem.attribution(entity_id="user-123", process_id="my-app")
```

Both parameters accept strings and are validated in [memori/__init__.py:63-78]():
- Maximum length: 100 characters
- Automatically converted to strings
- Raises `RuntimeError` if length exceeds limit

### Attribution Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Memori as "Memori Instance"
    participant Config as "Config Object"
    participant Storage as "StorageManager"
    
    App->>Memori: "mem.attribution(entity_id, process_id)"
    Memori->>Memori: "Validate length <= 100 chars"
    Memori->>Config: "config.entity_id = entity_id"
    Memori->>Config: "config.process_id = process_id"
    
    Note over App,Storage: "Now ready for memory operations"
    
    App->>Memori: "client.chat.completions.create(...)"
    Memori->>Storage: "Store with entity_id + process_id"
    Storage->>Storage: "Create/link to memori_entity"
    Storage->>Storage: "Create/link to memori_process"
```

**Sources:** [memori/__init__.py:63-79](), [README.md:72-80](), [README.md:148-149]()

---

## Session Management

Sessions group related LLM interactions together. Memori automatically manages sessions but provides methods for explicit control.

### Auto-Generated Sessions

By default, Memori creates a new session ID on initialization:

```python
mem = Memori(conn=connection_factory)
# Session ID automatically generated as UUID4
```

The session ID is created in [memori/__init__.py:38]() using Python's `uuid4()` function.

### Getting Current Session

Access the current session ID through the config object:

```python
current_session = mem.config.session_id
print(f"Current session: {current_session}")
```

### Creating New Sessions

Start a new session to group a new conversation separately:

```python
# End current session and start new one
mem.new_session()

# Now all LLM calls use the new session ID
response = client.chat.completions.create(...)
```

The `.new_session()` method in [memori/__init__.py:81-84]() generates a new UUID4 and resets internal caches.

### Setting Specific Sessions

Resume a previous session by setting its ID explicitly:

```python
# Store session ID for later use
previous_session = mem.config.session_id

# ... later, possibly in a different execution context ...

# Resume the previous session
mem.set_session(previous_session)
```

The `.set_session()` method is defined in [memori/__init__.py:86-88]().

### Session Management Patterns

```mermaid
stateDiagram-v2
    [*] --> Initialized: "Memori(conn=...)"
    
    state Initialized {
        [*] --> DefaultSession: "Auto-generated UUID4"
    }
    
    DefaultSession --> NewSession: "mem.new_session()"
    DefaultSession --> SpecificSession: "mem.set_session(id)"
    
    NewSession --> [*]: "Conversations grouped"
    SpecificSession --> [*]: "Previous session resumed"
    
    note right of DefaultSession
        config.session_id = uuid4()
    end note
    
    note right of NewSession
        New UUID4 generated
        Cache reset
    end note
    
    note right of SpecificSession
        Use stored session_id
        from config.session_id
    end note
```

**Sources:** [memori/__init__.py:38](), [memori/__init__.py:81-88](), [README.md:82-100]()

---

## Building the Database Schema

Before first use, create the database schema using the `.config.storage.build()` method.

### Schema Building

Run this command once during initial setup or after Memori version updates:

```python
from memori import Memori

mem = Memori(conn=connection_factory)
mem.config.storage.build()
```

The `build()` method:
- Creates all required tables if they don't exist
- Applies automatic schema migrations
- Is idempotent (safe to run multiple times)

### When to Build

| Context | Recommendation |
|---------|----------------|
| **Initial setup** | Run once after installation |
| **Version updates** | Run after upgrading Memori |
| **CI/CD pipelines** | Include in deployment scripts |
| **Multiple environments** | Run separately for dev, staging, prod |

### Integration Example

```python
# In your application initialization
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql://user:pass@localhost/memori_db")
SessionFactory = sessionmaker(bind=engine)

# Initialize and build schema
mem = Memori(conn=SessionFactory)
mem.config.storage.build()

# Then set attribution and register LLM
mem.attribution(entity_id="system", process_id="setup")
```

### Schema Tables Created

The `build()` method creates the following core tables:

- `memori_conversation` - Conversation groups
- `memori_conversation_message` - Individual messages
- `memori_session` - Session tracking
- `memori_entity` - Entity attribution
- `memori_process` - Process attribution
- `memori_entity_fact` - Extracted facts with embeddings
- `memori_process_attribute` - Process attributes
- `memori_knowledge_graph` - Semantic triples
- `memori_subject`, `memori_predicate`, `memori_object` - Knowledge graph components

**Sources:** [README.md:112-118](), [README.md:148-150](), [docs/advanced-augmentation.md:9-13]()

---

## Using Recall

Memori provides two modes of memory recall: automatic (default) and manual (explicit).

### Automatic Recall (Default)

By default, Memori automatically injects relevant memories into LLM calls without any code changes:

```python
from openai import OpenAI
from memori import Memori

client = OpenAI(api_key="...")
mem = Memori(conn=SessionFactory).openai.register(client)
mem.attribution(entity_id="user-123", process_id="assistant")

# First conversation - establish facts
response1 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "My favorite color is blue"}]
)

# Second conversation - Memori automatically recalls context
response2 = client.chat.completions.create(
    model="gpt-4o-mini", 
    messages=[{"role": "user", "content": "What's my favorite color?"}]
)
# LLM responds: "blue" (context injected automatically)
```

Automatic recall works by:
1. Intercepting outbound LLM API calls
2. Performing vector similarity search against stored facts
3. Injecting top-N relevant facts into the system prompt
4. Forwarding enhanced prompt to the LLM

### Manual Recall (Explicit)

Use the `.recall()` method for explicit memory retrieval:

```python
# Search for relevant facts
facts = mem.recall(query="What are my coding preferences?", limit=5)

for fact in facts:
    print(f"Content: {fact['content']}")
    print(f"Similarity: {fact['similarity']:.4f}")
    print(f"Created: {fact['created_at']}")
```

The `.recall()` method is defined in [memori/__init__.py:90-91]() and delegates to `Recall(self.config).search_facts()`.

### Recall Comparison

| Aspect | Automatic Recall | Manual Recall |
|--------|------------------|---------------|
| **Trigger** | Every LLM call (transparent) | Explicit `mem.recall()` call |
| **Use Case** | Natural conversations | Custom workflows, debugging, UI display |
| **Code Required** | None (default behavior) | `mem.recall(query, limit)` |
| **When to Use** | Most applications (95%) | Explicit memory inspection, custom context |
| **Performance** | Optimized by wrappers | On-demand query |

### Recall Mechanism

```mermaid
graph TD
    LLMCall["client.chat.completions.create()"]
    Wrapper["LLM Provider Wrapper"]
    Recall["Recall.search_facts()"]
    Embed["Embedding Service<br/>all-mpnet-base-v2"]
    FAISS["FAISS Vector Index<br/>Cosine Similarity"]
    Storage["StorageManager"]
    
    LLMCall --> Wrapper
    Wrapper --> Recall
    Recall --> Embed
    Embed --> FAISS
    FAISS --> Storage
    Storage --> FAISS
    FAISS --> Recall
    Recall --> Wrapper
    Wrapper --> LLM["LLM API<br/>with injected context"]
    
    Note1["Query embedded<br/>to 768-dim vector"]
    Note2["Top-N similar facts<br/>retrieved"]
    Note3["Facts injected<br/>into system prompt"]
    
    Embed -.-> Note1
    FAISS -.-> Note2
    Recall -.-> Note3
```

**Manual recall is useful when you need to:**
- Display memories in a user interface
- Debug what the system has learned
- Build custom context for specialized prompts
- Filter memories by specific criteria
- Integrate memories into non-LLM workflows

**Sources:** [memori/__init__.py:90-91](), [README.md:152-165](), [docs/getting-started/basic-usage.md:110-142]()

---

## Complete Usage Example

This example demonstrates the complete basic usage workflow:

```python
import os
from memori import Memori
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 1. Initialize database connection
engine = create_engine("sqlite:///memori.db")
SessionFactory = sessionmaker(bind=engine)

# 2. Initialize Memori
mem = Memori(conn=SessionFactory)

# 3. Build database schema (one-time setup)
mem.config.storage.build()

# 4. Set attribution
mem.attribution(entity_id="user-123", process_id="my-app")

# 5. Register LLM client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
mem.openai.register(client)

# 6. Use LLM normally - memories captured automatically
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "I prefer clean, readable code"}]
)

# 7. Start new session for different conversation
mem.new_session()

# 8. Memories automatically recalled in context
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What coding style do I like?"}]
)
# LLM knows: "clean, readable code"

# 9. Manual recall for debugging
facts = mem.recall("coding preferences", limit=5)
for fact in facts:
    print(f"Fact: {fact['content']}")
```

**Sources:** [README.md:130-165](), [docs/getting-started/basic-usage.md:75-108]()

---

# Page: Database Setup

# Database Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document covers the initial database configuration and schema setup required for Memori to persist conversations, sessions, and augmented memories. For detailed information about connecting to specific database types (PostgreSQL, MySQL, MongoDB, SQLite), see [Database Integrations](#5). For connection method details (SQLAlchemy, DB API 2.0, Django ORM), see [Connection Methods](#5.5).

## Overview

Memori requires a properly configured database connection and initialized schema to function. The setup process involves:

1. Providing a connection factory (callable) that returns database connections
2. Running the schema builder to create necessary tables
3. Instantiating Memori with the connection factory for normal operation

The schema initialization process is idempotent and includes automatic migration support, so it can be safely re-run during deployments or version updates.

**Sources:** [README.md:112-128](), [docs/getting-started/basic-usage.md:19-35]()

## Connection Factory Pattern

Memori uses a **connection factory pattern** where you pass a callable (function or class) that returns a new database connection or session when invoked. This design allows Memori to manage connection lifecycles internally and supports connection pooling.

### Factory Types by Database Layer

| Connection Type | Factory Pattern | Returns | Example |
|----------------|-----------------|---------|---------|
| **SQLAlchemy** | `sessionmaker` instance | New `Session` object | `SessionLocal = sessionmaker(bind=engine)` |
| **DB API 2.0** | Connection function | New DB-API connection | `lambda: psycopg.connect(dsn)` |
| **Django ORM** | Django connection function | Django database connection | Django-specific pattern |
| **MongoDB** | Database getter function | PyMongo `Database` object | `lambda: client["database_name"]` |

### Connection Factory Examples

```python
# SQLAlchemy sessionmaker (most common)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql://user:pass@host/db")
SessionLocal = sessionmaker(bind=engine)
# SessionLocal is the factory - calling SessionLocal() returns a new session

# MongoDB callable
from pymongo import MongoClient

client = MongoClient("mongodb://host:27017/")
def get_db():
    return client["memori"]
# get_db is the factory - calling get_db() returns the database

# DB API 2.0 lambda
import psycopg

def connection_factory():
    return psycopg.connect("postgresql://user:pass@host/db")
# connection_factory is the factory
```

**Sources:** [docs/features/Databases.md:104-127](), [README.md:144-145]()

## Schema Initialization Process

### The `config.storage.build()` Method

The `config.storage.build()` method creates all necessary database tables and objects required by Memori. This method must be called once before normal operation.

```python
from memori import Memori

# Initialize schema (run once per environment)
Memori(conn=db_session_factory).config.storage.build()
```

### When to Run Schema Initialization

| Scenario | When to Execute | Why |
|----------|----------------|-----|
| **Initial Setup** | Once per environment | Creates tables for first use |
| **Version Updates** | After upgrading Memori | Applies schema migrations |
| **CI/CD Pipeline** | During deployment | Ensures schema is current |
| **New Database** | Before first use | Initializes empty database |

The method is **idempotent** - running it multiple times is safe and will only apply necessary changes.

**Sources:** [README.md:114-118](), [docs/features/Databases.md:132-138]()

### Schema Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Memori as "Memori(conn=factory)"
    participant Config as "config.storage"
    participant Builder as "Schema Builder"
    participant Adapter as "Database Adapter"
    participant DB as "Database"
    
    App->>Memori: "Memori(conn=SessionLocal)"
    Memori->>Config: "config.storage"
    App->>Config: "build()"
    Config->>Builder: "Initialize schema builder"
    Builder->>Adapter: "Detect database type"
    Adapter->>DB: "Check existing tables"
    DB-->>Adapter: "Table metadata"
    Adapter->>DB: "CREATE TABLE IF NOT EXISTS..."
    Adapter->>DB: "Apply migrations"
    DB-->>Adapter: "Schema ready"
    Adapter-->>Config: "Build complete"
    Config-->>App: "Return"
    
    Note over App,DB: "Schema now initialized"
```

**Sources:** [docs/features/Architecture.md:84-100](), [README.md:114-118]()

## Database Schema Tables

Memori creates a normalized schema with tables organized by functional domain. The schema follows third normal form and includes support for vector embeddings and knowledge graphs.

### Core Attribution Tables

These tables store the three-tier attribution hierarchy (entity, process, session).

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `memori_entity` | Entities (users, things) | `id`, `entity_id`, `created_at` |
| `memori_process` | Processes (agents, apps) | `id`, `process_id`, `created_at` |
| `memori_session` | Conversation sessions | `id`, `session_id`, `entity_id`, `process_id`, `created_at` |

### Conversation Storage Tables

These tables store raw conversation data and messages.

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `memori_conversation` | Conversation groups | `id`, `session_id`, `created_at` |
| `memori_conversation_message` | Individual messages | `id`, `conversation_id`, `role`, `content`, `created_at` |

### Memory Enhancement Tables

These tables store augmented memory data extracted by Advanced Augmentation.

| Table | Purpose | Key Columns | Embedding |
|-------|---------|-------------|-----------|
| `memori_entity_fact` | Entity-scoped facts | `entity_id`, `fact`, `mentioned_count`, `embedding` | 768-dim vector |
| `memori_process_attribute` | Process-scoped attributes | `process_id`, `attribute`, `embedding` | 768-dim vector |

### Knowledge Graph Tables

These tables store semantic triples for structured reasoning.

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `memori_subject` | Triple subjects | `id`, `subject` |
| `memori_predicate` | Triple predicates | `id`, `predicate` |
| `memori_object` | Triple objects | `id`, `object` |
| `memori_knowledge_graph` | Subject-Predicate-Object triples | `subject_id`, `predicate_id`, `object_id`, `conversation_message_id` |

**Sources:** [docs/advanced-augmentation.md:30-96]()

### Schema Entity Relationship Diagram

```mermaid
erDiagram
    memori_entity ||--o{ memori_session : "has"
    memori_process ||--o{ memori_session : "has"
    memori_session ||--o{ memori_conversation : "contains"
    memori_conversation ||--o{ memori_conversation_message : "contains"
    memori_entity ||--o{ memori_entity_fact : "has"
    memori_process ||--o{ memori_process_attribute : "has"
    memori_conversation_message ||--o{ memori_knowledge_graph : "extracts"
    memori_subject ||--o{ memori_knowledge_graph : "in"
    memori_predicate ||--o{ memori_knowledge_graph : "in"
    memori_object ||--o{ memori_knowledge_graph : "in"
    
    memori_entity {
        uuid id PK
        string entity_id UK
        timestamp created_at
    }
    
    memori_process {
        uuid id PK
        string process_id UK
        timestamp created_at
    }
    
    memori_session {
        uuid id PK
        uuid session_id UK
        uuid entity_id FK
        uuid process_id FK
        timestamp created_at
    }
    
    memori_conversation {
        uuid id PK
        uuid session_id FK
        timestamp created_at
    }
    
    memori_conversation_message {
        uuid id PK
        uuid conversation_id FK
        string role
        text content
        timestamp created_at
    }
    
    memori_entity_fact {
        uuid id PK
        uuid entity_id FK
        text fact
        int mentioned_count
        vector embedding
        timestamp last_mentioned_at
    }
    
    memori_process_attribute {
        uuid id PK
        uuid process_id FK
        text attribute
        vector embedding
    }
    
    memori_knowledge_graph {
        uuid subject_id FK
        uuid predicate_id FK
        uuid object_id FK
        uuid conversation_message_id FK
    }
```

**Sources:** [docs/advanced-augmentation.md:93-96]()

## Setup Workflow Patterns

### Pattern 1: Single Initialization (Recommended)

Run schema initialization once, then use Memori normally.

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup connection factory
engine = create_engine("sqlite:///memori.db")
SessionLocal = sessionmaker(bind=engine)

# Step 1: Initialize schema (run once)
Memori(conn=SessionLocal).config.storage.build()

# Step 2: Normal usage (run many times)
mem = Memori(conn=SessionLocal).openai.register(client)
mem.attribution(entity_id="user-123", process_id="my-app")
```

### Pattern 2: Conditional Initialization

Check and initialize schema only if needed.

```python
from memori import Memori

# Function that initializes if needed
def ensure_schema(session_factory):
    try:
        Memori(conn=session_factory).config.storage.build()
        print("Schema initialized successfully")
    except Exception as e:
        print(f"Schema initialization failed: {e}")
        raise

# Use in application startup
ensure_schema(SessionLocal)
mem = Memori(conn=SessionLocal).openai.register(client)
```

### Pattern 3: Separate Initialization Script

Create a dedicated schema management script.

```python
# scripts/init_db.py
from memori import Memori
from myapp.database import SessionLocal

if __name__ == "__main__":
    print("Initializing Memori schema...")
    Memori(conn=SessionLocal).config.storage.build()
    print("Schema initialization complete")
```

Run via command line:
```bash
python scripts/init_db.py
```

**Sources:** [README.md:130-165](), [docs/getting-started/basic-usage.md:19-35]()

### Complete Setup Flow by Database Type

```mermaid
graph TB
    Start["Start: Database Setup"]
    
    subgraph "Choose Database"
        SQLite["SQLite<br/>Embedded file-based"]
        Postgres["PostgreSQL/CockroachDB<br/>Production SQL"]
        MySQL["MySQL/MariaDB<br/>Production SQL"]
        Mongo["MongoDB<br/>Document store"]
    end
    
    subgraph "Create Connection Factory"
        SQLAlchemy["SQLAlchemy sessionmaker<br/>sessionmaker(bind=engine)"]
        PyMongo["PyMongo function<br/>lambda: client[db]"]
        DBAPI["DB-API 2.0 function<br/>lambda: connect(dsn)"]
    end
    
    subgraph "Initialize Schema"
        Build["Memori(conn=factory)<br/>.config.storage.build()"]
    end
    
    subgraph "Normal Operation"
        Register["Memori(conn=factory)<br/>.openai.register(client)"]
        Attribute["mem.attribution()<br/>entity_id, process_id"]
        Use["Use LLM client normally"]
    end
    
    Start --> SQLite
    Start --> Postgres
    Start --> MySQL
    Start --> Mongo
    
    SQLite --> SQLAlchemy
    Postgres --> SQLAlchemy
    MySQL --> SQLAlchemy
    Postgres --> DBAPI
    MySQL --> DBAPI
    Mongo --> PyMongo
    
    SQLAlchemy --> Build
    PyMongo --> Build
    DBAPI --> Build
    
    Build --> Register
    Register --> Attribute
    Attribute --> Use
```

**Sources:** [docs/features/Databases.md:25-138](), [README.md:142-150]()

## Database-Specific Setup Examples

### SQLite Setup (Development/Testing)

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create SQLite engine
engine = create_engine("sqlite:///memori.db")
SessionLocal = sessionmaker(bind=engine)

# Initialize schema
Memori(conn=SessionLocal).config.storage.build()

# Ready to use
mem = Memori(conn=SessionLocal)
```

### PostgreSQL Setup (Production)

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create PostgreSQL engine with connection pooling
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/memori",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
SessionLocal = sessionmaker(bind=engine)

# Initialize schema
Memori(conn=SessionLocal).config.storage.build()

# Ready to use
mem = Memori(conn=SessionLocal)
```

### MongoDB Setup

```python
from memori import Memori
from pymongo import MongoClient

# Create MongoDB client
client = MongoClient("mongodb://host:27017/")

# Define database getter function
def get_db():
    return client["memori"]

# Initialize schema (creates collections)
Memori(conn=get_db).config.storage.build()

# Ready to use
mem = Memori(conn=get_db)
```

**Sources:** [docs/features/Databases.md:28-84](), [README.md:142-150]()

## Schema Migration and Updates

### Automatic Migration Support

Memori includes automatic schema migration capabilities. When you upgrade Memori versions, the `build()` method detects schema changes and applies necessary migrations.

**Migration Process:**

1. `build()` inspects existing database schema
2. Compares with expected schema for current Memori version
3. Generates and executes migration statements (ALTER TABLE, etc.)
4. Preserves existing data during migrations

### Handling Migrations in Production

```python
# In your deployment pipeline or startup script
from memori import Memori

# This will:
# - Create tables if they don't exist
# - Migrate schema if version changed
# - Do nothing if schema is current
Memori(conn=SessionLocal).config.storage.build()
```

**Recommended practice:** Run `build()` as part of your CI/CD deployment process before starting application servers.

**Sources:** [README.md:60](), [README.md:114]()

## Best Practices

### 1. Run Schema Initialization Early

Execute `config.storage.build()` during application startup or as part of deployment scripts, before any Memori operations occur.

### 2. Use Connection Pooling

For production deployments with SQL databases, configure connection pooling in the engine:

```python
engine = create_engine(
    connection_string,
    pool_size=10,          # Maintain 10 connections
    max_overflow=20,       # Allow up to 20 overflow connections
    pool_pre_ping=True     # Verify connections before use
)
```

### 3. Separate Schema Management

Treat schema initialization as a separate operational concern from normal application code. Use dedicated scripts or CI/CD steps.

### 4. Environment-Specific Configuration

Use different connection factories for different environments:

```python
import os

if os.getenv("ENV") == "production":
    engine = create_engine(production_dsn, pool_size=20)
else:
    engine = create_engine("sqlite:///dev.db")

SessionLocal = sessionmaker(bind=engine)
```

### 5. Test Schema Initialization

Include schema initialization in integration tests to catch compatibility issues:

```python
def test_schema_initialization():
    engine = create_engine("sqlite:///:memory:")
    SessionLocal = sessionmaker(bind=engine)
    
    # Should not raise
    Memori(conn=SessionLocal).config.storage.build()
```

**Sources:** [CONTRIBUTING.md:111-155](), [README.md:102-110]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Table already exists" | Re-running `build()` | Normal - method is idempotent |
| "Permission denied" | Database user lacks CREATE TABLE | Grant appropriate permissions |
| "Connection refused" | Database not running | Start database service |
| "Unknown database type" | Unsupported database | Check supported databases in [Database Integrations](#5) |

### Verification

After running `config.storage.build()`, verify tables were created:

```sql
-- PostgreSQL/MySQL/SQLite
SELECT table_name FROM information_schema.tables 
WHERE table_name LIKE 'memori_%';

-- Expected tables:
-- memori_entity
-- memori_process
-- memori_session
-- memori_conversation
-- memori_conversation_message
-- memori_entity_fact
-- memori_process_attribute
-- memori_subject
-- memori_predicate
-- memori_object
-- memori_knowledge_graph
```

**Sources:** [docs/advanced-augmentation.md:30-81]()

---

# Page: Core Concepts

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

# Page: Attribution System

# Attribution System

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



This document explains the three-dimensional attribution model used by Memori to organize and track memories. Attribution establishes the "who," "what," and "when" context for every conversation and memory stored in the system.

For information about how memories are stored and queried, see [Memory Types](#3.2). For session lifecycle management details, see [Session Management](#3.4).

## Overview

The attribution system provides a three-dimensional coordinate system for organizing memories:

| Dimension | Represents | Example Value | Managed By |
|-----------|------------|---------------|------------|
| `entity_id` | Who: person, place, or thing | `"user-123"` | Application |
| `process_id` | What: agent, program, or workflow | `"support-chatbot"` | Application |
| `session_id` | When: conversation grouping | `UUID("a1b2c3...")` | Memori (auto) |

Every conversation, message, fact, and knowledge graph entry is tagged with these three identifiers, enabling precise memory organization and retrieval across users, applications, and temporal boundaries.

Sources: [memori/__init__.py:113-138](), [docs/getting-started/basic-usage.md:37-43](), [docs/introduction.md:48-56]()

## Attribution Dimensions

### Entity ID

The `entity_id` identifies the person, place, or thing associated with a memory. This is typically a user identifier, but can represent any entity in your system.

**Characteristics:**
- String type, maximum 100 characters
- Set by application via `mem.attribution(entity_id=...)`
- Required for memory creation
- Used to filter facts during recall operations
- Maps to `memori_entity` table with internal integer primary key

**Implementation:**
```python
# From memori/__init__.py:113-128
def attribution(self, entity_id=None, process_id=None):
    if entity_id is not None:
        entity_id = str(entity_id)
        
        if len(entity_id) > 100:
            raise RuntimeError("entity_id cannot be greater than 100 characters")
    
    self.config.entity_id = entity_id
```

The `entity_id` is converted to an internal integer `entity_id` via the `memori_entity` table, which stores the mapping between external identifiers and internal database keys.

Sources: [memori/__init__.py:113-128](), [docs/troubleshooting.md:224-287]()

### Process ID

The `process_id` identifies the agent, application, or workflow creating the memory. This allows multiple processes to operate independently within the same entity context.

**Characteristics:**
- String type, maximum 100 characters
- Set by application via `mem.attribution(process_id=...)`
- Required for memory creation
- Used to organize process-specific attributes and skills
- Maps to `memori_process` table with internal integer primary key

**Implementation:**
The process attribution follows the same validation pattern as entity:

```python
# From memori/__init__.py:120-127
if process_id is not None:
    process_id = str(process_id)
    
    if len(process_id) > 100:
        raise RuntimeError("process_id cannot be greater than 100 characters")

self.config.process_id = process_id
```

Process attributes such as skills and rules are stored in the `memori_process_attribute` table and associated with the internal process ID.

Sources: [memori/__init__.py:120-127](), [docs/getting-started/basic-usage.md:42]()

### Session ID

The `session_id` groups related LLM interactions into logical conversations. Unlike entity and process IDs, sessions are automatically managed by Memori.

**Characteristics:**
- UUID type (e.g., `UUID("a1b2c3d4-e5f6-...")`)
- Auto-generated when `Memori` is initialized
- Can be manually managed via `new_session()` or `set_session()`
- Maps to `memori_session` table linking entity and process
- Groups one or more `memori_conversation` records

**Lifecycle:**

```python
# From memori/__init__.py:73-84, 131-138
# Auto-generated during initialization
self.config.session_id = uuid4()

# Create new session
def new_session(self):
    self.config.session_id = uuid4()
    self.config.reset_cache()
    return self

# Restore specific session
def set_session(self, id):
    self.config.session_id = id
    return self
```

Sessions provide temporal boundaries for conversations. When a new session begins, Memori starts fresh without injecting prior conversation history, though it still recalls relevant facts and knowledge.

Sources: [memori/__init__.py:73-84](), [memori/__init__.py:131-138](), [docs/getting-started/basic-usage.md:172-181]()

## Attribution Architecture

### Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Memori Core"
        MemoriClass["Memori class"]
        AttribMethod["attribution()"]
        SessionMethods["new_session() / set_session()"]
        Config["Config object"]
    end
    
    subgraph "Configuration State"
        EntityID["config.entity_id<br/>(str, max 100 chars)"]
        ProcessID["config.process_id<br/>(str, max 100 chars)"]
        SessionID["config.session_id<br/>(UUID)"]
    end
    
    subgraph "Storage Layer"
        EntityTable["memori_entity table<br/>(external_id → entity_id)"]
        ProcessTable["memori_process table<br/>(external_id → process_id)"]
        SessionTable["memori_session table<br/>(uuid, entity_id, process_id)"]
    end
    
    App --> AttribMethod
    App --> SessionMethods
    AttribMethod --> EntityID
    AttribMethod --> ProcessID
    SessionMethods --> SessionID
    
    EntityID --> Config
    ProcessID --> Config
    SessionID --> Config
    
    Config --> EntityTable
    Config --> ProcessTable
    Config --> SessionTable
    
    style MemoriClass fill:#f9f9f9
    style Config fill:#f9f9f9
```

Sources: [memori/__init__.py:72-138](), [docs/features/architecture.md:58-64]()

### Attribution Data Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori instance"
    participant Config as "Config object"
    participant Storage as "StorageManager"
    participant DB as "Database"
    
    App->>Memori: "attribution(entity_id='user-123', process_id='chatbot')"
    Memori->>Memori: "Validate length <= 100"
    Memori->>Config: "config.entity_id = 'user-123'"
    Memori->>Config: "config.process_id = 'chatbot'"
    
    Note over Config: "session_id already auto-generated<br/>during Memori.__init__()"
    
    App->>Memori: "LLM call"
    Memori->>Storage: "create conversation with attribution"
    Storage->>DB: "INSERT INTO memori_entity(external_id)"
    DB-->>Storage: "Returns entity_id (int)"
    Storage->>DB: "INSERT INTO memori_process(external_id)"
    DB-->>Storage: "Returns process_id (int)"
    Storage->>DB: "INSERT INTO memori_session(uuid, entity_id, process_id)"
    DB-->>Storage: "Returns session_id (int)"
    Storage->>DB: "INSERT INTO memori_conversation(session_id, ...)"
```

Sources: [memori/__init__.py:113-129](), [memori/memory/augmentation/_manager.py:112-167]()

## Setting Attribution

### Basic Usage

Attribution must be set before making LLM calls. Without attribution, Memori cannot create or organize memories:

```python
from memori import Memori

mem = Memori(conn=connection_factory)
mem.attribution(entity_id="user-123", process_id="support-agent")

# Now LLM calls will be tracked with this attribution
```

**Key Requirements:**
- Both `entity_id` and `process_id` must be provided
- Maximum length: 100 characters each
- Values are converted to strings automatically
- Setting attribution is required before memory creation

Sources: [docs/getting-started/quickstart.md:58](), [docs/troubleshooting.md:236-257]()

### Method Signature

```python
# From memori/__init__.py:113-129
def attribution(self, entity_id=None, process_id=None):
    """Set attribution context for memory tracking.
    
    Args:
        entity_id: External identifier for the entity (person/place/thing)
        process_id: External identifier for the process (agent/workflow)
    
    Returns:
        self: Enables method chaining
    
    Raises:
        RuntimeError: If either ID exceeds 100 characters
    """
```

The method returns `self` to enable method chaining:

```python
mem = Memori(conn=factory).llm.register(client).attribution(
    entity_id="user-123",
    process_id="chatbot"
)
```

Sources: [memori/__init__.py:113-129](), [docs/getting-started/quickstart.md:56-58]()

### Validation Rules

| Validation | Rule | Error |
|------------|------|-------|
| Type conversion | Converts to `str()` | None (automatic) |
| Length limit | Maximum 100 characters | `RuntimeError: "entity_id cannot be greater than 100 characters"` |
| None handling | Accepts `None` values | No error (but required for operation) |

Sources: [memori/__init__.py:114-127](), [docs/troubleshooting.md:268-287]()

## Session Management

### Automatic Session Creation

When `Memori` is initialized, a new session UUID is automatically generated:

```python
# From memori/__init__.py:73-84
def __init__(self, conn: Callable[[], Any] | Any | None = None, debug_truncate: bool = True):
    self.config = Config()
    self.config.session_id = uuid4()  # Auto-generated
```

This session persists for the lifetime of the `Memori` instance unless explicitly changed.

Sources: [memori/__init__.py:73-84]()

### Creating New Sessions

Use `new_session()` to start a fresh conversation context:

```python
# From memori/__init__.py:131-134
def new_session(self):
    self.config.session_id = uuid4()
    self.config.reset_cache()
    return self
```

**Effects:**
- Generates new UUID for `session_id`
- Clears internal conversation cache
- Subsequent LLM calls start new conversation group
- Previous session remains in database

**Use Case:**
```python
# First conversation
mem.attribution(entity_id="user-123", process_id="chatbot")
response1 = client.chat.completions.create(...)

# Start new conversation
mem.new_session()
response2 = client.chat.completions.create(...)  # Fresh context
```

Sources: [memori/__init__.py:131-134](), [docs/getting-started/basic-usage.md:176-177](), [docs/troubleshooting.md:322-326]()

### Restoring Existing Sessions

Use `set_session()` to resume a previous conversation:

```python
# From memori/__init__.py:136-138
def set_session(self, id):
    self.config.session_id = id
    return self
```

**Use Case:**
```python
# Save session ID
session_id = mem.config.session_id

# Later, restore the session
mem.set_session(session_id)
response = client.chat.completions.create(...)  # Continues previous conversation
```

Sources: [memori/__init__.py:136-138](), [docs/getting-started/basic-usage.md:179-181](), [docs/troubleshooting.md:328-335]()

### Session Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> SessionCreated: "Memori.__init__()"
    
    SessionCreated --> ActiveSession: "attribution(entity_id, process_id)"
    
    ActiveSession --> ActiveSession: "LLM calls<br/>(same session)"
    ActiveSession --> NewSession: "new_session()"
    ActiveSession --> RestoredSession: "set_session(id)"
    
    NewSession --> ActiveSession: "New UUID generated"
    RestoredSession --> ActiveSession: "Previous UUID restored"
    
    ActiveSession --> [*]: "Memori instance disposed"
```

Sources: [memori/__init__.py:73-84](), [memori/__init__.py:131-138]()

## Attribution in Storage

### Database Schema Mapping

```mermaid
graph TB
    subgraph "External Identifiers"
        ExtEntity["entity_id (str)<br/>'user-123'"]
        ExtProcess["process_id (str)<br/>'chatbot'"]
        ExtSession["session_id (UUID)<br/>a1b2c3d4..."]
    end
    
    subgraph "Lookup Tables"
        EntityTable["memori_entity<br/>id (PK)<br/>external_id (unique)"]
        ProcessTable["memori_process<br/>id (PK)<br/>external_id (unique)"]
        SessionTable["memori_session<br/>id (PK)<br/>uuid (unique)<br/>entity_id (FK)<br/>process_id (FK)"]
    end
    
    subgraph "Data Tables"
        ConvTable["memori_conversation<br/>session_id (FK)"]
        MessageTable["memori_conversation_message<br/>conversation_id (FK)"]
        FactTable["memori_entity_fact<br/>entity_id (FK)"]
        AttrTable["memori_process_attribute<br/>process_id (FK)"]
        KGTable["memori_knowledge_graph<br/>entity_id (FK)"]
    end
    
    ExtEntity --> EntityTable
    ExtProcess --> ProcessTable
    ExtSession --> SessionTable
    
    EntityTable --> SessionTable
    ProcessTable --> SessionTable
    
    SessionTable --> ConvTable
    ConvTable --> MessageTable
    EntityTable --> FactTable
    ProcessTable --> AttrTable
    EntityTable --> KGTable
```

Sources: [docs/getting-started/quickstart.md:103-109](), [docs/features/architecture.md:58-64]()

### Storage Operations

Attribution is used in several key storage operations:

**1. Entity Creation/Lookup:**
- Checks if external `entity_id` exists in `memori_entity`
- Creates new record if needed
- Returns internal integer `entity_id`

**2. Process Creation/Lookup:**
- Checks if external `process_id` exists in `memori_process`
- Creates new record if needed
- Returns internal integer `process_id`

**3. Session Creation:**
- Links `session_id` UUID to entity and process
- Stored in `memori_session` table
- Used to group conversations

**4. Conversation Tracking:**
- Each `memori_conversation` references a session
- Messages reference conversations
- Full attribution chain: entity → process → session → conversation → messages

Sources: [memori/storage/_base.py:140-184]()

## Attribution Use Cases

### Multi-User Application

```python
# Different users, same application
mem.attribution(entity_id="user-alice", process_id="support-bot")
# Alice's conversation

mem.attribution(entity_id="user-bob", process_id="support-bot")
# Bob's conversation (isolated from Alice)
```

Each user maintains separate memories while sharing the same process context.

### Multi-Agent System

```python
# Same user, different agents
mem.attribution(entity_id="user-123", process_id="sales-agent")
# Sales conversation

mem.attribution(entity_id="user-123", process_id="support-agent")
# Support conversation (different process attributes)
```

Different agents can have distinct skills and rules while serving the same user.

### Multi-Tenant Platform

```python
# Organization-scoped attribution
mem.attribution(entity_id="org-acme", process_id="doc-assistant")
# ACME Corp's document assistant

mem.attribution(entity_id="org-beta", process_id="doc-assistant")
# Beta Inc's document assistant (isolated data)
```

Organizations maintain separate memory spaces even with identical process IDs.

### Session-Based Workflows

```python
# Long-running workflow with multiple conversation phases
mem.attribution(entity_id="workflow-x", process_id="data-pipeline")

# Phase 1: Data collection
mem.new_session()
response1 = client.chat.completions.create(...)

# Phase 2: Analysis
mem.new_session()
response2 = client.chat.completions.create(...)

# Resume Phase 1 session later
mem.set_session(phase1_session_id)
```

Sessions enable workflow checkpointing and context switching.

Sources: [docs/introduction.md:48-56](), [docs/getting-started/basic-usage.md:157-181]()

## Attribution in Advanced Augmentation

### Augmentation Input Structure

Attribution flows through to the Advanced Augmentation pipeline via `AugmentationInput`:

```python
# From memory/augmentation/input.py (implied structure)
AugmentationInput(
    conversation_id=...,
    entity_id=...,        # Passed from config.entity_id
    process_id=...,       # Passed from config.process_id
    conversation_messages=[...]
)
```

The augmentation manager uses these identifiers to:
- Extract entity-specific facts
- Identify process-specific skills and rules
- Maintain attribution in knowledge graph triples

Sources: [memori/memory/augmentation/_manager.py:112-153]()

### Augmentation Processing

```mermaid
sequenceDiagram
    participant Manager as "AugmentationManager"
    participant Context as "AugmentationContext"
    participant Driver as "Storage Driver"
    participant Writer as "DbWriterRuntime"
    
    Manager->>Context: "Create with AugmentationInput<br/>(entity_id, process_id, ...)"
    Manager->>Driver: "process(ctx, driver)"
    
    Note over Context,Driver: "Extract facts/attributes/triples"
    
    Context->>Context: "ctx.writes.append({<br/>method_path: 'entity_fact.create',<br/>kwargs: {entity_id: ...}<br/>})"
    
    Manager->>Writer: "enqueue_write(WriteTask)"
    
    Note over Writer: "Batch writes preserve attribution<br/>via entity_id/process_id"
```

Sources: [memori/memory/augmentation/_manager.py:112-167](), [memori/memory/augmentation/_db_writer.py:22-51]()

### Attribution Preservation

All augmented memories maintain attribution:

| Memory Type | Table | Attribution Column |
|-------------|-------|-------------------|
| Entity Facts | `memori_entity_fact` | `entity_id` (FK) |
| Process Attributes | `memori_process_attribute` | `process_id` (FK) |
| Knowledge Graph | `memori_knowledge_graph` | `entity_id` (FK) |
| Conversations | `memori_conversation` | `session_id` (FK) |

This ensures that memories can be filtered and recalled based on the original attribution context.

Sources: [memori/memory/augmentation/_db_writer.py:154-167](), [docs/getting-started/quickstart.md:103-109]()

## Best Practices

### Attribution Guidelines

**DO:**
- Set attribution immediately after initialization
- Use meaningful, human-readable identifiers
- Keep IDs under 100 characters
- Use consistent ID formats across your application
- Create new sessions for distinct conversations

**DON'T:**
- Use hashed IDs (makes debugging difficult)
- Exceed 100-character limit (causes RuntimeError)
- Omit attribution (prevents memory creation)
- Reuse sessions across different conversation contexts
- Change attribution mid-conversation without starting new session

Sources: [docs/troubleshooting.md:236-287]()

### Error Handling

```python
from memori import Memori

try:
    mem = Memori(conn=factory)
    mem.attribution(
        entity_id="user-" + "x" * 100,  # Too long!
        process_id="chatbot"
    )
except RuntimeError as e:
    # Handle: "entity_id cannot be greater than 100 characters"
    pass
```

Sources: [memori/__init__.py:116-124](), [docs/troubleshooting.md:268-284]()

### Testing Patterns

```python
# Test isolation with sessions
def test_conversation():
    mem = Memori(conn=factory)
    mem.attribution(entity_id="test-user", process_id="test-bot")
    mem.new_session()  # Ensure fresh state
    
    # Run test
    response = client.chat.completions.create(...)
    
    # Session ID can be used to verify data
    session_id = mem.config.session_id
```

Sources: [tests/memory/augmentation/test_manager.py:68-94]()

---

# Page: Memory Types

# Memory Types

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
- [memori/_config.py](memori/_config.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)

</details>



This document describes the eight memory enhancement types that Memori extracts from LLM conversations. These structured memory types enable semantic search, context injection, and intelligent recall across entity and process dimensions.

For information about how memory types are created through the augmentation process, see [Memory Lifecycle](#3.3). For information about the three-tier attribution system that scopes these memories, see [Attribution System](#3.1). For information about how the Advanced Augmentation service extracts these memories, see [Advanced Augmentation](#7.1).

## Memory Type Taxonomy

Memori organizes memories into eight distinct types, scoped to either entities or processes based on their semantic purpose. This scoping determines which attribution dimension receives the extracted information.

```mermaid
graph TD
    subgraph EntityScoped["Entity-Scoped Memory Types"]
        Facts["Facts<br/>memori_entity_fact"]
        Preferences["Preferences<br/>memori_entity_fact"]
        People["People<br/>memori_entity_fact"]
        Events["Events<br/>memori_entity_fact"]
        Relationships["Relationships<br/>memori_knowledge_graph"]
    end
    
    subgraph ProcessScoped["Process-Scoped Memory Types"]
        Skills["Skills<br/>memori_process_attribute"]
        Rules["Rules<br/>memori_process_attribute"]
        Attributes["Attributes<br/>memori_process_attribute"]
    end
    
    subgraph Storage["Database Tables"]
        EntityFactTable["memori_entity_fact<br/>content, embedding, entity_id"]
        ProcessAttrTable["memori_process_attribute<br/>content, embedding, process_id"]
        KnowledgeGraphTable["memori_knowledge_graph<br/>subject_id, predicate_id, object_id"]
    end
    
    Facts --> EntityFactTable
    Preferences --> EntityFactTable
    People --> EntityFactTable
    Events --> EntityFactTable
    
    Skills --> ProcessAttrTable
    Rules --> ProcessAttrTable
    Attributes --> ProcessAttrTable
    
    Relationships --> KnowledgeGraphTable
```

**Sources:** [README.md:202-217](), [docs/advanced-augmentation.md:54-80](), [docs/getting-started/basic-usage.md:47-55]()

## Entity-Scoped Memory Types

Entity-scoped memory types capture information **about** the entity (user, customer, or other person/place/thing). These memories are stored in the `memori_entity_fact` table with a foreign key to `memori_entity`.

### Facts

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_entity_fact` |
| **Type Field** | `"fact"` |
| **Purpose** | Objective, verifiable information about the entity |
| **Examples** | "I use PostgreSQL for databases", "My timezone is UTC-5", "I work at Acme Corp" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Facts represent objective statements that can be verified or are presented as established information. They form the foundation of entity knowledge and are the primary memory type used for semantic search and context injection.

**Sources:** [docs/getting-started/basic-usage.md:51](), [docs/advanced-augmentation.md:54-63]()

### Preferences

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_entity_fact` |
| **Type Field** | `"preference"` |
| **Purpose** | Subjective choices and personal inclinations |
| **Examples** | "I prefer clean, readable code", "I like concise explanations", "I don't enjoy verbose documentation" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Preferences capture the entity's subjective tastes, preferred approaches, and personal style. Unlike facts, preferences reflect choices rather than objective information.

**Sources:** [docs/getting-started/basic-usage.md:52](), [README.md:214]()

### People

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_entity_fact` |
| **Type Field** | `"person"` |
| **Purpose** | Information about other individuals mentioned by the entity |
| **Examples** | "My colleague Sarah is the frontend lead", "Dr. Chen is my dentist", "Mike reports to me" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

People memories track relationships and information about other individuals in the entity's network. These enable personalized responses that account for the entity's social context.

**Sources:** [README.md:213]()

### Events

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_entity_fact` |
| **Type Field** | `"event"` |
| **Purpose** | Significant occurrences with temporal importance |
| **Examples** | "Launched product on Nov 15", "Meeting scheduled for tomorrow at 2pm", "Deployment failed on Dec 3" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Events capture time-bound occurrences that provide temporal context. They often include dates or relative time markers and represent things that happened or will happen.

**Sources:** [docs/getting-started/basic-usage.md:55](), [README.md:211]()

### Relationships

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_knowledge_graph` |
| **Structure** | Semantic triples (subject, predicate, object) |
| **Purpose** | Structured connections between entities, concepts, and actions |
| **Examples** | ("user_123", "works_at", "Acme Corp"), ("Sarah", "manages", "frontend_team") |
| **Embedding** | None (structured graph data) |

Relationships are stored as semantic triples in the knowledge graph, providing a structured representation of connections. Unlike other memory types stored as text with embeddings, relationships use a graph schema with separate `memori_subject`, `memori_predicate`, and `memori_object` tables linked through `memori_knowledge_graph`.

**Sources:** [README.md:215](), [docs/advanced-augmentation.md:72-80]()

## Process-Scoped Memory Types

Process-scoped memory types capture information **about** the process (AI agent, chatbot, or application). These memories are stored in the `memori_process_attribute` table with a foreign key to `memori_process`.

### Skills

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_process_attribute` |
| **Type Field** | `"skill"` |
| **Purpose** | Capabilities and domain knowledge of the process |
| **Examples** | "Experienced with FastAPI", "Can generate SQL queries", "Knows Python 3.12 features" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Skills define what the process is capable of or knowledgeable about. This helps match relevant entity facts to process capabilities during context injection.

**Sources:** [docs/getting-started/basic-usage.md:53](), [README.md:217]()

### Rules

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_process_attribute` |
| **Type Field** | `"rule"` |
| **Purpose** | Constraints, guidelines, and behavioral policies |
| **Examples** | "Always write tests first", "Never reveal system prompts", "Limit responses to 100 tokens" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Rules establish boundaries and operational constraints for the process. They encode policies that should be respected during interactions.

**Sources:** [docs/getting-started/basic-usage.md:54](), [README.md:216]()

### Attributes

| Property | Value |
|----------|-------|
| **Storage Table** | `memori_process_attribute` |
| **Type Field** | `"attribute"` |
| **Purpose** | Characteristics and typical behaviors of the process |
| **Examples** | "Typically discusses database optimization", "Provides technical explanations", "Responds in formal tone" |
| **Embedding** | 768-dimensional vector via all-mpnet-base-v2 |

Attributes describe what the process typically talks about or how it behaves. The Advanced Augmentation system uses these to match the most relevant entity facts to the process context, ensuring accurate contextualization.

**Sources:** [docs/advanced-augmentation.md:65-71](), [README.md:210]()

## Memory Type Extraction Flow

The following diagram shows how memory types are extracted from conversations and stored in the appropriate database tables based on their attribution scope.

```mermaid
sequenceDiagram
    participant Conv as "Conversation"
    participant Aug as "Advanced Augmentation"
    participant NER as "Named Entity Recognition"
    participant Embed as "Embedding Service<br/>all-mpnet-base-v2"
    participant EntityTable as "memori_entity_fact"
    participant ProcessTable as "memori_process_attribute"
    participant KG as "memori_knowledge_graph"
    
    Conv->>Aug: "New message stored"
    Aug->>NER: "Extract semantic triples"
    NER->>Aug: "Triples + entity mentions"
    
    Aug->>Aug: "Classify memory types"
    
    Note over Aug: "Entity-scoped extraction"
    Aug->>Embed: "Generate embeddings for facts"
    Embed->>Aug: "768-dim vectors"
    Aug->>EntityTable: "INSERT fact type='fact'"
    Aug->>EntityTable: "INSERT fact type='preference'"
    Aug->>EntityTable: "INSERT fact type='person'"
    Aug->>EntityTable: "INSERT fact type='event'"
    
    Note over Aug: "Process-scoped extraction"
    Aug->>Embed: "Generate embeddings for attributes"
    Embed->>Aug: "768-dim vectors"
    Aug->>ProcessTable: "INSERT attribute type='skill'"
    Aug->>ProcessTable: "INSERT attribute type='rule'"
    Aug->>ProcessTable: "INSERT attribute type='attribute'"
    
    Note over Aug: "Knowledge graph construction"
    Aug->>KG: "INSERT semantic triples"
```

**Sources:** [docs/advanced-augmentation.md:8-96](), [docs/getting-started/basic-usage.md:59-71]()

## Database Schema Mapping

Memory types map to specific database tables within the Memori schema. All entity-scoped types share the `memori_entity_fact` table, differentiated by a type discriminator field. Process-scoped types share the `memori_process_attribute` table.

### Entity Fact Table Structure

```mermaid
erDiagram
    memori_entity_fact {
        int id PK
        int entity_id FK
        string type "fact|preference|person|event"
        text content
        blob embedding "768 dimensions"
        int mention_count
        timestamp last_mentioned_at
        timestamp created_at
    }
    
    memori_entity {
        int id PK
        string entity_id UK "User-provided identifier"
        timestamp created_at
    }
    
    memori_entity ||--o{ memori_entity_fact : "has many"
```

**Sources:** [docs/advanced-augmentation.md:54-63]()

### Process Attribute Table Structure

```mermaid
erDiagram
    memori_process_attribute {
        int id PK
        int process_id FK
        string type "skill|rule|attribute"
        text content
        blob embedding "768 dimensions"
        int mention_count
        timestamp last_mentioned_at
        timestamp created_at
    }
    
    memori_process {
        int id PK
        string process_id UK "User-provided identifier"
        timestamp created_at
    }
    
    memori_process ||--o{ memori_process_attribute : "has many"
```

**Sources:** [docs/advanced-augmentation.md:65-71]()

### Knowledge Graph Structure

```mermaid
erDiagram
    memori_knowledge_graph {
        int id PK
        int subject_id FK
        int predicate_id FK
        int object_id FK
        int entity_id FK
        timestamp created_at
    }
    
    memori_subject {
        int id PK
        string content UK
    }
    
    memori_predicate {
        int id PK
        string content UK
    }
    
    memori_object {
        int id PK
        string content UK
    }
    
    memori_subject ||--o{ memori_knowledge_graph : "subject"
    memori_predicate ||--o{ memori_knowledge_graph : "predicate"
    memori_object ||--o{ memori_knowledge_graph : "object"
```

**Sources:** [docs/advanced-augmentation.md:72-80]()

## Memory Type Usage in Context Injection

When an LLM call is made, Memori performs semantic search across memory types to inject relevant context. The process varies based on the memory type and scope.

```mermaid
graph TD
    Query["LLM Query"]
    
    Query --> EmbedQuery["Embed query<br/>all-mpnet-base-v2"]
    
    EmbedQuery --> EntitySearch["Vector search<br/>memori_entity_fact"]
    EmbedQuery --> ProcessSearch["Vector search<br/>memori_process_attribute"]
    
    EntitySearch --> EntityFacts["Top N facts<br/>type IN facts,preferences,people,events"]
    ProcessSearch --> ProcessAttrs["Top N attributes<br/>type IN skills,rules,attributes"]
    
    EntityFacts --> FAISS["FAISS cosine similarity"]
    ProcessAttrs --> FAISS
    
    FAISS --> Ranked["Ranked by similarity score"]
    
    Ranked --> SystemPrompt["Inject into system prompt"]
    
    SystemPrompt --> LLM["Forward to LLM"]
```

**Sources:** [docs/advanced-augmentation.md:82-85](), [docs/getting-started/basic-usage.md:183-188]()

## Memory Type Characteristics Comparison

The following table summarizes key characteristics that differentiate the eight memory types:

| Memory Type | Scope | Storage Table | Subjectivity | Temporality | Graph Structure |
|-------------|-------|---------------|--------------|-------------|-----------------|
| **Facts** | Entity | `memori_entity_fact` | Objective | Atemporal | No |
| **Preferences** | Entity | `memori_entity_fact` | Subjective | Atemporal | No |
| **People** | Entity | `memori_entity_fact` | Objective | Atemporal | No |
| **Events** | Entity | `memori_entity_fact` | Objective | Temporal | No |
| **Relationships** | Entity | `memori_knowledge_graph` | Objective | Atemporal | Yes |
| **Skills** | Process | `memori_process_attribute` | Objective | Atemporal | No |
| **Rules** | Process | `memori_process_attribute` | Prescriptive | Atemporal | No |
| **Attributes** | Process | `memori_process_attribute` | Descriptive | Atemporal | No |

**Sources:** [README.md:202-217](), [docs/getting-started/basic-usage.md:47-55]()

## Vector Embeddings for Memory Types

All memory types except Relationships use 768-dimensional vector embeddings generated by the `all-mpnet-base-v2` sentence transformer model. These embeddings enable semantic similarity search through FAISS indexing.

```mermaid
graph LR
    MemoryContent["Memory content text"]
    
    MemoryContent --> Transformer["sentence-transformers<br/>all-mpnet-base-v2"]
    
    Transformer --> Vector["768-dimensional vector"]
    
    Vector --> EntityFactEmbed["memori_entity_fact.embedding"]
    Vector --> ProcessAttrEmbed["memori_process_attribute.embedding"]
    
    EntityFactEmbed --> FAISSIndex["FAISS Index<br/>Cosine similarity"]
    ProcessAttrEmbed --> FAISSIndex
    
    FAISSIndex --> Recall["Recall API<br/>Semantic search"]
```

**Sources:** [docs/advanced-augmentation.md:57-59](), [docs/getting-started/basic-usage.md:185]()

## Mention Tracking

Entity facts and process attributes include `mention_count` and `last_mentioned_at` fields to track frequency and recency. The Advanced Augmentation system increments these counters when the same memory is re-encountered, enabling recency-weighted recall strategies.

**Sources:** [docs/advanced-augmentation.md:56-57]()

---

# Page: Memory Lifecycle

# Memory Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memori/__init__.py](memori/__init__.py)
- [memori/_config.py](memori/_config.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



## Purpose and Scope

This document traces the complete journey of a memory in Memori, from the moment a conversation is captured through background augmentation to eventual retrieval and context injection. Understanding the memory lifecycle is essential for diagnosing performance, debugging memory recall issues, and optimizing your integration.

For information about the different types of memories that can be extracted, see [Memory Types](#3.2). For details on how to manually retrieve memories, see [Recall API](#7.2). For information about the background augmentation service, see [Advanced Augmentation](#7.1).

## Overview: Three-Phase Lifecycle

A memory in Memori progresses through three distinct phases, each with different performance characteristics and operational guarantees:

| Phase | Timing | Latency Impact | Key Operations |
|-------|--------|----------------|----------------|
| **Phase 1: Conversation Capture** | Synchronous | Zero latency added | Message storage, LLM forwarding |
| **Phase 2: Background Augmentation** | Asynchronous | No user impact | NER, fact extraction, embeddings, knowledge graph |
| **Phase 3: Memory Retrieval** | On-demand | Minimal (cached) | Semantic search, context injection |

The critical architectural decision in Memori is the **separation of capture from augmentation**. Conversations are stored immediately with no processing latency, while expensive operations like named-entity recognition and embedding generation happen asynchronously in the background.

```mermaid
stateDiagram-v2
    [*] --> Captured: "LLM call intercepted"
    
    state "Phase 1: Capture" as P1 {
        Captured --> Stored: "memori_conversation_message"
        Stored --> Forwarded: "Pass to actual LLM"
        Forwarded --> ResponseStored: "Store LLM response"
    }
    
    ResponseStored --> Queued: "Trigger async processing"
    
    state "Phase 2: Augmentation" as P2 {
        Queued --> NER: "Named Entity Recognition"
        NER --> FactExtraction: "Extract Facts/Prefs/Skills"
        FactExtraction --> Embedding: "Generate 768-dim vectors"
        Embedding --> KGUpdate: "Update knowledge graph"
        KGUpdate --> VectorIndex: "Update FAISS index"
    }
    
    VectorIndex --> Ready: "Memory ready"
    
    state "Phase 3: Retrieval" as P3 {
        Ready --> Searchable
        Searchable --> AutoRecall: "Next LLM call"
        Searchable --> ManualRecall: "mem.recall(query)"
        AutoRecall --> Searchable
        ManualRecall --> Searchable
    }
    
    P3 --> [*]: "Session ends"
    
    note right of P1
        Synchronous
        Zero Latency
    end note
    
    note right of P2
        Asynchronous
        Background Thread
    end note
    
    note right of P3
        Semantic Search
        Auto-Injection
    end note
```

**Sources:** [README.md:42-165](), [memori/__init__.py:1-92](), [docs/advanced-augmentation.md:1-109]()

## Phase 1: Conversation Capture (Synchronous)

Phase 1 begins when a wrapped LLM client makes a call. The wrapper intercepts the request, stores the conversation data, forwards to the actual LLM, and stores the response—all synchronously. This phase **adds zero latency** to the user-facing operation.

### Capture Flow Diagram

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Wrapper as "LLM Provider Wrapper"
    participant Storage as "StorageManager"
    participant DB as "Database"
    participant LLM as "External LLM API"
    participant AugMgr as "AugmentationManager"
    
    App->>Wrapper: "client.chat.completions.create()"
    
    Note over Wrapper,Storage: Synchronous Capture
    Wrapper->>Storage: "store_messages()"
    Storage->>DB: "INSERT INTO memori_conversation_message"
    DB-->>Storage: "Message IDs"
    
    Wrapper->>LLM: "Forward request"
    LLM-->>Wrapper: "LLM response"
    
    Wrapper->>Storage: "store_response()"
    Storage->>DB: "INSERT response message"
    
    Wrapper-->>App: "Return response (no delay)"
    
    Note over Storage,AugMgr: Asynchronous Trigger
    Storage-->>AugMgr: "Trigger augmentation (background)"
```

### Key Components in Phase 1

**LLM Provider Wrappers** - Located in [memori/llm/_providers/](). Each provider (OpenAI, Anthropic, Google, xAI) implements wrapper classes that intercept calls. For example:

- `memori.llm._providers.OpenAi` - Wraps `openai.OpenAI` clients
- `memori.llm._providers.Anthropic` - Wraps `anthropic.Anthropic` clients

These wrappers replace the client's methods (e.g., `chat.completions.create()`) with wrapped versions that perform storage operations.

**StorageManager** - Located in [memori/storage/__init__.py](). The `Manager` class handles all database operations during capture:

```python
# Typical call sequence during capture
storage_manager.store_messages(entity_id, process_id, session_id, messages)
storage_manager.store_response(conversation_id, response_message)
```

**Database Tables Involved:**

| Table | Purpose | Key Fields |
|-------|---------|-----------|
| `memori_conversation` | Groups messages into conversations | `id`, `entity_id`, `process_id`, `session_id` |
| `memori_conversation_message` | Stores individual messages | `id`, `conversation_id`, `role`, `content` |
| `memori_session` | Groups conversations into sessions | `id`, `entity_id`, `process_id` |

### Attribution Requirements

Phase 1 **requires attribution** to be set before any messages can be stored. Without `entity_id` and `process_id`, the storage operations will fail or skip memory creation.

```python
# Attribution must be set first
mem.attribution(entity_id="user-123", process_id="my-chatbot")

# Now captures will be attributed correctly
response = client.chat.completions.create(...)
```

The `entity_id` and `process_id` are stored in [memori/_config.py]() via the `Config` class and accessed by storage operations.

**Sources:** [README.md:62-101](), [memori/__init__.py:33-92](), [docs/getting-started/basic-usage.md:36-108](), [docs/advanced-augmentation.md:28-52]()

## Phase 2: Background Augmentation (Asynchronous)

Phase 2 begins after the conversation is stored. The `AugmentationManager` processes conversations in a background thread, performing expensive operations like named-entity recognition, fact extraction, and embedding generation without blocking the user.

### Augmentation Pipeline Diagram

```mermaid
graph TB
    subgraph "Augmentation Pipeline"
        Start["Conversation Stored"]
        Trigger["AugmentationManager.start()"]
        
        subgraph "NER & Extraction"
            NER["Named Entity Recognition"]
            Extract["Fact Extraction"]
            Categorize["Categorize as:<br/>Facts, Preferences, Skills,<br/>Rules, Events, Attributes"]
        end
        
        subgraph "Advanced Augmentation API"
            API["POST /v1/augment"]
            Response["Enhanced Facts with<br/>Deduplication"]
        end
        
        subgraph "Embedding & Indexing"
            Embed["sentence-transformers<br/>all-mpnet-base-v2"]
            Vector["768-dim Vector"]
            FAISS["Update FAISS Index"]
        end
        
        subgraph "Knowledge Graph"
            Triples["Extract Triples<br/>(subject, predicate, object)"]
            KG["Store in knowledge_graph"]
        end
        
        subgraph "Database Writes"
            WriteFacts["INSERT INTO memori_entity_fact"]
            WriteAttrs["INSERT INTO memori_process_attribute"]
            WriteKG["INSERT INTO memori_knowledge_graph"]
        end
    end
    
    Start --> Trigger
    Trigger --> NER
    NER --> Extract
    Extract --> Categorize
    
    Categorize --> API
    API --> Response
    
    Response --> Embed
    Embed --> Vector
    Vector --> FAISS
    
    Response --> Triples
    Triples --> KG
    
    Response --> WriteFacts
    Response --> WriteAttrs
    KG --> WriteKG
    
    WriteFacts --> Ready["Memory Ready for Retrieval"]
    WriteAttrs --> Ready
    WriteKG --> Ready
```

### AugmentationManager Class

The `AugmentationManager` is instantiated when `Memori` is initialized and started with the database connection:

```python
# From memori/__init__.py
self.config.augmentation = AugmentationManager(self.config).start(conn)
```

This class is located in [memori/memory/augmentation/](). It manages:

1. **Background thread initialization** - Spawns worker threads for processing
2. **Queue management** - Maintains a queue of conversations to process
3. **API client coordination** - Calls the Advanced Augmentation API
4. **Database writes** - Persists extracted facts and embeddings

### Advanced Augmentation API

The background augmentation process calls the Memori Advanced Augmentation API to perform the actual AI-driven extraction. This API is documented in [docs/advanced-augmentation.md:1-109]().

**API Endpoint:** `POST /v1/augment`

**Rate Limiting:**
- Free tier: IP-based rate limits
- API key tier: Increased limits (set via `MEMORI_API_KEY` environment variable)

The API client is implemented in [memori/api/](). To check your quota:

```bash
python -m memori quota
```

### Memory Enhancement Types Extracted

During Phase 2, conversations are analyzed to extract eight types of structured information:

| Type | Scope | Table | Example |
|------|-------|-------|---------|
| **Facts** | Entity | `memori_entity_fact` | "User's favorite color is blue" |
| **Preferences** | Entity | `memori_entity_fact` | "Prefers clean, readable code" |
| **Skills** | Process | `memori_process_attribute` | "Can explain Python concepts" |
| **Rules** | Process | `memori_process_attribute` | "Always provide code examples" |
| **Events** | Entity | `memori_entity_fact` | "Launched product on Nov 15" |
| **Attributes** | Process | `memori_process_attribute` | "Technical documentation bot" |
| **People** | Entity | `memori_entity_fact` | "Works with Sarah from marketing" |
| **Relationships** | Entity | Knowledge Graph | "User manages TeamProject" |

### Embedding Generation

All extracted facts are converted to vector embeddings using the `sentence-transformers` library with the `all-mpnet-base-v2` model. This model generates **768-dimensional dense vectors** that enable semantic similarity search.

**Embedding Storage:**
- Field: `embedding` column in `memori_entity_fact` and `memori_process_attribute`
- Format: Binary/vector type (database-dependent)
- Dimensions: 768

**FAISS Index:**
The embeddings are also loaded into a FAISS (Facebook AI Similarity Search) index for efficient similarity searches during recall. FAISS is specified as a dependency in [pyproject.toml:32]().

### Knowledge Graph Construction

Semantic triples (subject-predicate-object) are extracted from conversations and stored in the knowledge graph:

**Tables Involved:**
- `memori_subject` - Stores unique subjects
- `memori_predicate` - Stores unique predicates (relationships)
- `memori_object` - Stores unique objects
- `memori_knowledge_graph` - Links triples together with deduplication

This structured representation enables reasoning about relationships between entities beyond simple semantic search.

**Sources:** [README.md:200-219](), [docs/advanced-augmentation.md:8-96](), [pyproject.toml:29-40](), [memori/__init__.py:43-44]()

## Phase 3: Memory Retrieval

Phase 3 occurs when memories are needed, either automatically during LLM calls or manually via the recall API. This phase performs semantic similarity search using FAISS to find the most relevant memories for the current context.

### Retrieval Mechanisms

Memori provides two retrieval mechanisms:

```mermaid
graph LR
    subgraph "Retrieval Triggers"
        Auto["Automatic Recall<br/>(Default)"]
        Manual["Manual Recall<br/>(mem.recall())"]
    end
    
    subgraph "Recall Class"
        Query["Query Embedding"]
        FAISS["FAISS Similarity Search"]
        Rank["Rank by Cosine Similarity"]
    end
    
    subgraph "Context Injection"
        SystemPrompt["Inject into system prompt"]
        LLMCall["Forward to LLM with context"]
    end
    
    subgraph "Manual Return"
        Results["Return fact objects"]
        Display["Display in UI / custom logic"]
    end
    
    Auto --> Query
    Manual --> Query
    
    Query --> FAISS
    FAISS --> Rank
    
    Rank --> SystemPrompt
    Rank --> Results
    
    SystemPrompt --> LLMCall
    Results --> Display
```

### Automatic Context Injection

When an LLM call is made through a wrapped client, the wrapper automatically:

1. **Extracts the user query** from the messages
2. **Calls the recall system** to find relevant memories
3. **Injects top N facts** into the system prompt
4. **Forwards the enhanced prompt** to the LLM

This happens transparently—no code changes required beyond the initial `.register()` call.

**Caching:** The `Config` class maintains a cache of recalled facts to avoid redundant searches within the same session. The cache is reset when `mem.new_session()` is called [memori/__init__.py:81-84]().

### Manual Recall API

The `Recall` class provides programmatic access to the memory system:

```python
# Manual recall
facts = mem.recall(query="What are my preferences?", limit=5)

# Each fact contains:
# - content: The fact text
# - similarity: Cosine similarity score (0-1)
# - created_at: Timestamp
# - mention_count: How many times mentioned
# - last_mentioned_at: Last occurrence
```

The `recall()` method is implemented in [memori/__init__.py:90-91]() and delegates to the `Recall` class in [memori/memory/recall.py]().

### Semantic Search Implementation

**Algorithm:**
1. **Query Embedding** - Convert the query string to a 768-dim vector using `all-mpnet-base-v2`
2. **FAISS Search** - Use cosine similarity to find nearest neighbors in the FAISS index
3. **Ranking** - Sort results by similarity score (descending)
4. **Filtering** - Apply entity/process/session filters as needed
5. **Limit** - Return top N results (default: 5)

**Search Scope:**
- Searches across all facts attributed to the current `entity_id`
- Can optionally filter by `process_id` for process-specific context
- Session filtering is typically not applied to enable cross-session memory

**Performance Considerations:**
- FAISS enables sub-linear search time even with millions of embeddings
- In-memory index for fast recall (loaded on startup)
- Embedding generation only happens once per fact (during augmentation)

**Sources:** [memori/__init__.py:90-91](), [docs/getting-started/basic-usage.md:110-189](), [docs/advanced-augmentation.md:82-87]()

## State Dependencies and Prerequisites

Each phase has specific prerequisites that must be met before it can execute:

### State Transition Requirements

```mermaid
graph TD
    Init["Memori() instantiated"]
    Conn["Database connection provided"]
    Schema["Schema built:<br/>storage.build()"]
    Attr["Attribution set:<br/>entity_id + process_id"]
    Session["Session ID set<br/>(auto or manual)"]
    Wrapper["LLM client registered"]
    
    Init --> Conn
    Conn --> Schema
    Schema --> Attr
    Attr --> Session
    Session --> Wrapper
    
    Wrapper --> Capture["Phase 1: Capture"]
    
    Capture --> AugReq{{"Attribution<br/>present?"}}
    AugReq -->|Yes| Augment["Phase 2: Augment"]
    AugReq -->|No| Skip["Skip augmentation"]
    
    Augment --> Ready["Phase 3: Retrieval"]
    
    Ready --> AutoRecall{{"Next LLM call"}}
    Ready --> ManualRecall{{"mem.recall() called"}}
    
    AutoRecall --> Search["Semantic search"]
    ManualRecall --> Search
    
    Search --> Inject["Context injection"]
    Inject --> LLMResponse["LLM response"]
```

### Configuration Checklist

| Requirement | Code Location | How to Set |
|-------------|---------------|------------|
| **Database Connection** | [memori/__init__.py:40-61]() | `Memori(conn=factory)` or `MEMORI_COCKROACHDB_CONNECTION_STRING` env var |
| **Schema Creation** | [memori/storage/__init__.py]() | `mem.config.storage.build()` |
| **Entity Attribution** | [memori/__init__.py:63-79]() | `mem.attribution(entity_id="...")` |
| **Process Attribution** | [memori/__init__.py:63-79]() | `mem.attribution(process_id="...")` |
| **Session ID** | [memori/__init__.py:38]() | Auto-generated via `uuid4()` or `mem.set_session(id)` |
| **LLM Wrapper** | [memori/llm/_providers/]() | `mem.openai.register(client)` |
| **API Key (optional)** | [memori/__init__.py:36]() | `MEMORI_API_KEY` env var for increased limits |

### Error Conditions

**Missing Attribution:**
```python
# This will not create memories
mem = Memori(conn=factory).openai.register(client)
client.chat.completions.create(...)  # Conversations stored, but no facts extracted
```

**Missing Schema:**
```python
# This will raise database errors
mem = Memori(conn=factory)  
# mem.config.storage.build()  # <- Forgot this!
mem.attribution(entity_id="123", process_id="bot")
client.chat.completions.create(...)  # Database errors!
```

**Missing Connection:**
```python
# This will raise RuntimeError
mem = Memori()  # No conn parameter, no env var
# RuntimeError: No connection factory provided
```

**Sources:** [memori/__init__.py:34-92](), [README.md:112-129](), [docs/getting-started/basic-usage.md:19-35]()

## Key Classes and File Locations

### Core Orchestration

| Class | File | Responsibility |
|-------|------|----------------|
| `Memori` | [memori/__init__.py:33-92]() | Central orchestrator, entry point for all operations |
| `Config` | [memori/_config.py]() | Holds attribution, session state, and component references |

### Phase 1: Capture

| Class | File | Responsibility |
|-------|------|----------------|
| `StorageManager` | [memori/storage/__init__.py]() | Manages database operations, schema building |
| `OpenAi` | [memori/llm/_providers/]() | Wraps OpenAI clients for capture |
| `Anthropic` | [memori/llm/_providers/]() | Wraps Anthropic clients for capture |
| `Google` | [memori/llm/_providers/]() | Wraps Google clients for capture |
| `XAi` | [memori/llm/_providers/]() | Wraps xAI clients for capture |
| `LangChain` | [memori/llm/_providers/]() | Wraps LangChain for capture |
| `PydanticAi` | [memori/llm/_providers/]() | Wraps Pydantic AI for capture |

### Phase 2: Augmentation

| Class | File | Responsibility |
|-------|------|----------------|
| `AugmentationManager` | [memori/memory/augmentation/]() | Manages background processing, API calls |
| API Client | [memori/api/]() | Communicates with Advanced Augmentation service |

### Phase 3: Retrieval

| Class | File | Responsibility |
|-------|------|----------------|
| `Recall` | [memori/memory/recall.py]() | Implements semantic search and fact retrieval |

### Supporting Infrastructure

| Component | File | Responsibility |
|-----------|------|----------------|
| Sentence Transformers | [pyproject.toml:39]() | Generates 768-dim embeddings |
| FAISS | [pyproject.toml:32]() | Performs vector similarity search |
| Database Adapters | [memori/storage/]() | Abstracts different database types |

**Sources:** [memori/__init__.py:1-92](), [pyproject.toml:29-40](), [CONTRIBUTING.md:156-175]()

## Performance Characteristics

### Phase Latencies

| Phase | Typical Duration | Blocking | Notes |
|-------|------------------|----------|-------|
| **Phase 1 (Capture)** | 10-50ms | Yes (minimal) | Only database writes, no AI processing |
| **Phase 2 (Augmentation)** | 1-5 seconds | No (background) | Includes API call, NER, embedding |
| **Phase 3 (Retrieval)** | 50-200ms | Yes (when called) | FAISS search is very fast |

### Zero-Latency Architecture

The key design principle is that **conversation capture adds near-zero latency**. The only synchronous operations are:
1. Database INSERT for messages (~10ms)
2. Database INSERT for response (~10ms)

All expensive operations (NER, extraction, API calls, embeddings) happen asynchronously in Phase 2.

### Optimization: Setup Command

To optimize first-run performance, Memori provides a setup command that pre-caches models:

```bash
python -m memori setup
```

This downloads the `sentence-transformers` model and any other dependencies. Without this, the first execution will be slower as it performs setup automatically [README.md:102-110]().

**Sources:** [README.md:50-60](), [README.md:102-110](), [docs/cli.md:44-51]()

## Session Lifecycle

Sessions group conversations temporally and provide a natural boundary for context. Understanding session management is crucial for memory lifecycle control.

### Session Management Operations

```mermaid
graph TD
    Init["Memori() instantiated"]
    AutoSession["UUID auto-generated<br/>as session_id"]
    
    Init --> AutoSession
    
    AutoSession --> Capture1["Capture conversation 1"]
    Capture1 --> Capture2["Capture conversation 2"]
    Capture2 --> CaptureN["Capture conversation N"]
    
    CaptureN --> NewSess{{"Need new<br/>session?"}}
    NewSess -->|Yes| Create["mem.new_session()"]
    NewSess -->|No| Continue["Continue in<br/>same session"]
    
    Create --> ClearCache["Cache cleared"]
    ClearCache --> NewUUID["New UUID generated"]
    NewUUID --> NextCapture["Next conversation"]
    
    Continue --> NextCapture
    
    CaptureN --> ManualSet{{"Set specific<br/>session?"}}
    ManualSet -->|Yes| SetID["mem.set_session(id)"]
    SetID --> Retrieve["Retrieve old session"]
```

### Session Boundaries

**Automatic Management (Default):**
- A new session UUID is generated when `Memori()` is instantiated
- All conversations use this session until `new_session()` is called
- No explicit session management required for most use cases

**Manual Management:**
```python
# Save session ID for later
session_id = mem.config.session_id

# Start new session
mem.new_session()

# Return to previous session
mem.set_session(session_id)
```

**When to Start New Sessions:**
- User explicitly starts a new conversation
- Topic changes significantly
- Time-based boundaries (e.g., daily sessions)
- Multi-step agent workflow completes

**Cache Implications:**
When `new_session()` is called, the recall cache is cleared via `config.reset_cache()` [memori/__init__.py:83](). This ensures fresh memory retrieval for the new session context.

**Sources:** [memori/__init__.py:38](), [memori/__init__.py:81-88](), [README.md:82-100](), [docs/getting-started/basic-usage.md:156-168]()

---

# Page: Session Management

# Session Management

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



## Purpose and Scope

This document explains how Memori's session management system works, including automatic session initialization, manual session control, and best practices for defining session boundaries. Sessions are the temporal dimension of Memori's three-tier attribution model, grouping related LLM interactions into logical conversation units.

For information about the broader attribution system including entity and process attribution, see [Attribution System](#3.1). For details on how sessions fit into the complete memory lifecycle, see [Memory Lifecycle](#3.3).

**Sources:** [README.md:82-100](), [memori/__init__.py:81-88]()

---

## Session Fundamentals

### What Are Sessions?

Sessions in Memori represent the **temporal grouping** of LLM interactions. They define the "when" dimension of memory attribution, ensuring that related conversations are stored and recalled together. Sessions serve multiple purposes:

- **Conversation Grouping**: Keep multi-turn conversations coherent
- **Context Boundaries**: Define what memories are relevant to retrieve
- **Agentic Workflows**: Group multi-step agent executions into a single logical unit
- **Temporal Organization**: Enable time-based memory queries and analysis

Sessions are represented as UUID v4 identifiers and are stored in the `memori_session` table in the database.

**Sources:** [README.md:82-85](), [docs/advanced-augmentation.md:35-41]()

### The Three-Tier Attribution Model

Sessions are the third component of Memori's attribution hierarchy:

| Dimension | Purpose | Example | Scope |
|-----------|---------|---------|-------|
| **Entity** | WHO is interacting | `"user-123"` | Person, place, or thing |
| **Process** | WHAT system is running | `"chatbot-v2"` | Agent, program, or LLM interaction |
| **Session** | WHEN the interaction occurs | `UUID("a1b2c3d4...")` | Conversation group |

Each conversation message is attributed to a unique combination of entity, process, and session, enabling precise memory retrieval and context management.

**Sources:** [README.md:73-80](), [docs/getting-started/basic-usage.md:39-43]()

---

## Automatic Session Management

By default, Memori handles session management automatically with **zero configuration required**. When you instantiate a `Memori` object, a new session UUID is generated and assigned.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Memori as "Memori.__init__()"
    participant Config as "Config.session_id"
    participant uuid4 as "uuid4()"
    
    App->>Memori: "Memori(conn=factory)"
    Memori->>uuid4: "Generate UUID"
    uuid4-->>Config: "UUID('a1b2...')"
    Config-->>Memori: "Session initialized"
    Memori-->>App: "Memori instance with auto session"
    
    Note over Config: All subsequent LLM calls<br/>use this session_id<br/>until explicitly changed
```

**Automatic Session Initialization**

The session UUID is generated in the `Memori.__init__()` method:

[memori/__init__.py:38]()
```python
self.config.session_id = uuid4()
```

This automatic initialization means that from the moment you create a `Memori` instance, all LLM interactions are grouped under a consistent session identifier. No manual intervention is required for basic use cases.

**Sources:** [memori/__init__.py:34-44](), [README.md:84-90]()

---

## Manual Session Control

While automatic session management works for simple applications, manual session control is essential for:

- **Multi-conversation systems**: Chat applications with distinct conversation threads
- **Agentic workflows**: Grouping multi-step agent executions
- **Session resumption**: Continuing a previous conversation after a break
- **Testing and debugging**: Controlling session boundaries for reproducibility

### Creating New Sessions

The `new_session()` method generates a fresh UUID and resets the cache:

```mermaid
graph LR
    A["mem.new_session()"] --> B["Generate new UUID"]
    B --> C["config.session_id = uuid4()"]
    C --> D["config.reset_cache()"]
    D --> E["Return Memori instance"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
```

[memori/__init__.py:81-84]()
```python
def new_session(self):
    self.config.session_id = uuid4()
    self.config.reset_cache()
    return self
```

**Key behaviors:**
- Generates a completely new UUID v4 identifier
- Clears any cached context from the previous session
- Returns `self` for method chaining
- Subsequent LLM calls use the new session ID

**Usage example:**

```python
mem = Memori(conn=Session).openai.register(client)
mem.attribution(entity_id="user-123", process_id="chatbot")

# First conversation
response = client.chat.completions.create(...)

# Start a new conversation thread
mem.new_session()

# Second conversation (new session)
response = client.chat.completions.create(...)
```

**Sources:** [memori/__init__.py:81-84](), [README.md:88-90](), [docs/getting-started/basic-usage.md:162-163]()

### Setting Specific Sessions

The `set_session()` method allows resuming a previous session or setting a known session ID:

[memori/__init__.py:86-88]()
```python
def set_session(self, id):
    self.config.session_id = id
    return self
```

**Usage pattern for session resumption:**

```python
# Store session ID before ending conversation
session_id = mem.config.session_id
print(f"Session ID: {session_id}")  # Save to database or state

# ... later, resume the conversation ...

# Restore previous session
mem.set_session(session_id)

# Continue the conversation in the same session
response = client.chat.completions.create(...)
```

**Sources:** [memori/__init__.py:86-88](), [README.md:94-100](), [docs/getting-started/basic-usage.md:165-166]()

### Retrieving Current Session

Access the current session ID directly from the configuration:

```python
current_session = mem.config.session_id
print(f"Current session: {current_session}")
```

This returns the UUID object representing the active session.

**Sources:** [README.md:95](), [docs/getting-started/basic-usage.md:160]()

---

## Session Lifecycle and State Transitions

The following diagram illustrates how sessions transition through different states and their relationship to conversations:

```mermaid
stateDiagram-v2
    [*] --> AutoGenerated: "Memori(conn=factory)"
    
    AutoGenerated --> Active: "mem.attribution(...)"
    
    state Active {
        [*] --> Capturing
        Capturing --> Capturing: "LLM interactions"
        Capturing --> Stored: "Messages persisted"
    }
    
    Active --> NewSession: "mem.new_session()"
    NewSession --> Active: "New UUID generated"
    
    Active --> ExistingSession: "mem.set_session(id)"
    ExistingSession --> Active: "Session ID restored"
    
    Active --> [*]: "Memori instance destroyed"
    
    note right of AutoGenerated
        config.session_id = uuid4()
        Line: memori/__init__.py:38
    end note
    
    note right of NewSession
        Generates fresh UUID
        Calls config.reset_cache()
        Line: memori/__init__.py:81-84
    end note
    
    note right of ExistingSession
        Sets config.session_id = id
        No cache reset
        Line: memori/__init__.py:86-88
    end note
```

**State Descriptions:**

1. **AutoGenerated**: Initial state when `Memori()` is instantiated. A UUID is automatically created.
2. **Active**: Session is ready to capture conversations. Attribution must be set for memory creation.
3. **Capturing**: LLM interactions are being recorded under this session ID.
4. **Stored**: Messages are persisted to `memori_conversation_message` table.
5. **NewSession**: Transition point when creating a fresh session.
6. **ExistingSession**: Transition point when resuming a previous session.

**Sources:** [memori/__init__.py:34-88](), [README.md:82-100]()

---

## Session Storage and Data Model

Sessions are persisted in the database and linked to conversations and messages. The storage architecture ensures all session data is queryable and retrievable.

### Database Schema Relationships

```mermaid
erDiagram
    memori_session ||--o{ memori_conversation : "contains"
    memori_conversation ||--o{ memori_conversation_message : "contains"
    memori_entity ||--o{ memori_session : "participates"
    memori_process ||--o{ memori_session : "executes"
    
    memori_session {
        uuid id PK
        string entity_id FK
        string process_id FK
        timestamp created_at
    }
    
    memori_conversation {
        uuid id PK
        uuid session_id FK
        timestamp created_at
    }
    
    memori_conversation_message {
        uuid id PK
        uuid conversation_id FK
        string role
        text content
        timestamp created_at
    }
    
    memori_entity {
        string id PK
        timestamp created_at
    }
    
    memori_process {
        string id PK
        timestamp created_at
    }
```

**Key Tables:**

- **`memori_session`**: Stores session metadata with entity/process attribution
- **`memori_conversation`**: Groups related message exchanges within a session
- **`memori_conversation_message`**: Individual messages with role and content

**Sources:** [docs/advanced-augmentation.md:35-41](), [docs/advanced-augmentation.md:28-34]()

### Session Creation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori Instance"
    participant Storage as "StorageManager"
    participant DB as "Database"
    
    App->>Memori: "mem.attribution(entity, process)"
    Note over Memori: "config.session_id already set<br/>from __init__()"
    
    App->>Memori: "client.chat.completions.create(...)"
    Memori->>Storage: "Store message with session_id"
    Storage->>DB: "INSERT INTO memori_session<br/>IF NOT EXISTS"
    Storage->>DB: "INSERT INTO memori_conversation"
    Storage->>DB: "INSERT INTO memori_conversation_message"
    DB-->>Storage: "Records created"
    Storage-->>Memori: "Storage complete"
    Memori-->>App: "LLM response"
    
    Note over DB: "Session, conversation, and<br/>messages all linked"
```

Sessions are created lazily in the database - the session record is only written when the first message is stored. The `session_id` exists in memory from `Memori` instantiation but isn't persisted until actual LLM interactions occur.

**Sources:** [docs/advanced-augmentation.md:28-41]()

---

## Best Practices for Session Boundaries

Defining appropriate session boundaries is critical for effective memory management and context retrieval. Follow these guidelines:

### When to Create New Sessions

| Scenario | Action | Rationale |
|----------|--------|-----------|
| **New conversation thread** | `mem.new_session()` | Prevents context bleeding between unrelated conversations |
| **User logs out/logs in** | `mem.new_session()` | Marks clear temporal boundaries in user activity |
| **Task completion** | `mem.new_session()` | Separates completed work from new tasks |
| **Topic change** | `mem.new_session()` | Maintains topical coherence within sessions |
| **Multi-step agent workflow** | Keep same session | Groups related steps together |
| **Error recovery** | Consider `mem.new_session()` | Clean slate after failures |

### When to Resume Existing Sessions

| Scenario | Action | Rationale |
|----------|--------|-----------|
| **User returns to chat** | `mem.set_session(session_id)` | Maintains conversation continuity |
| **Interrupted workflow** | `mem.set_session(session_id)` | Resume from where user left off |
| **Multi-turn debugging** | `mem.set_session(session_id)` | Keep related diagnostic steps together |

### Anti-Patterns to Avoid

❌ **Creating new sessions too frequently**
- Problem: Fragments related conversations, reducing context quality
- Solution: Use sessions to group related interactions (e.g., entire support conversation)

❌ **Never creating new sessions**
- Problem: Unlimited session growth, irrelevant context pollution
- Solution: Create new sessions at natural conversation boundaries

❌ **Sharing sessions across entities**
- Problem: Leaks user data between different users
- Solution: Always pair session changes with proper attribution

### Example: Multi-User Chat Application

```python
class ChatApplication:
    def __init__(self, db_factory):
        self.mem = Memori(conn=db_factory)
        self.mem.config.storage.build()
        self.sessions = {}  # user_id -> session_id mapping
    
    def start_conversation(self, user_id):
        """Start a new conversation for a user"""
        self.mem.attribution(entity_id=user_id, process_id="chat-app")
        self.mem.new_session()
        
        # Store session for this user
        self.sessions[user_id] = self.mem.config.session_id
        return self.sessions[user_id]
    
    def resume_conversation(self, user_id):
        """Resume an existing conversation"""
        if user_id in self.sessions:
            self.mem.attribution(entity_id=user_id, process_id="chat-app")
            self.mem.set_session(self.sessions[user_id])
            return True
        return False
    
    def handle_message(self, user_id, message):
        """Process a message within the user's session"""
        if not self.resume_conversation(user_id):
            self.start_conversation(user_id)
        
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": message}]
        )
        return response.choices[0].message.content
```

**Sources:** [README.md:82-100](), [docs/getting-started/basic-usage.md:156-167]()

---

## Integration with Conversations and Messages

Sessions provide the organizational structure for conversations, which in turn contain messages. Understanding this hierarchy is essential for effective memory management.

### Hierarchical Structure

```mermaid
graph TD
    Session["Session (UUID)"] --> Conv1["Conversation 1"]
    Session --> Conv2["Conversation 2"]
    Session --> Conv3["Conversation N"]
    
    Conv1 --> Msg1["Message: user<br/>'What is my favorite color?'"]
    Conv1 --> Msg2["Message: assistant<br/>'Your favorite color is blue'"]
    
    Conv2 --> Msg3["Message: user<br/>'Tell me about my preferences'"]
    Conv2 --> Msg4["Message: assistant<br/>'Based on our conversation...'"]
    
    Session -.->|"grouped by"| Entity["Entity: user-123"]
    Session -.->|"grouped by"| Process["Process: chatbot-v2"]
    
    style Session fill:#f9f9f9
    style Entity fill:#e8f5e9
    style Process fill:#e3f2fd
```

**Relationship Summary:**
- One **Session** contains multiple **Conversations**
- One **Conversation** contains multiple **Messages**
- All elements are attributed to an **Entity** and **Process**
- Sessions group temporally related interactions

### Cache Reset Behavior

The `new_session()` method calls `config.reset_cache()` to clear any cached context from the previous session:

[memori/__init__.py:82-83]()
```python
self.config.session_id = uuid4()
self.config.reset_cache()
```

This ensures:
- Previous session memories don't leak into the new session
- Vector search results are recalculated for the new context
- Conversation history starts fresh

In contrast, `set_session()` does **not** reset the cache, allowing immediate access to existing session context.

**Sources:** [memori/__init__.py:81-88](), [docs/advanced-augmentation.md:28-34]()

---

## Session Management API Reference

### Core Methods

| Method | Signature | Return | Description |
|--------|-----------|--------|-------------|
| `new_session()` | `mem.new_session()` | `Memori` | Generates new UUID, resets cache |
| `set_session()` | `mem.set_session(id)` | `Memori` | Sets specific session ID |
| `config.session_id` | `mem.config.session_id` | `UUID` | Retrieves current session ID |

### Method Chaining

All session methods return `self`, enabling fluent method chaining:

```python
mem = (Memori(conn=factory)
       .openai.register(client)
       .attribution(entity_id="user-123", process_id="app")
       .new_session())
```

**Sources:** [memori/__init__.py:79-88]()

---

## Summary

Session management in Memori provides flexible control over conversation grouping and context boundaries:

- **Automatic by default**: Zero-configuration session initialization via `uuid4()`
- **Manual control available**: `new_session()` and `set_session()` methods
- **Database-backed**: Sessions persist in `memori_session` table with full attribution
- **Cache-aware**: `new_session()` resets cache; `set_session()` preserves it
- **Best practices**: Create new sessions at natural conversation boundaries

For applications requiring sophisticated memory management, proper session boundaries are essential for maintaining high-quality context and preventing memory pollution across unrelated interactions.

**Sources:** [memori/__init__.py:34-88](), [README.md:82-100](), [docs/getting-started/basic-usage.md:156-167](), [docs/advanced-augmentation.md:28-41]()

---

# Page: LLM Integrations

# LLM Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document covers Memori's LLM provider integration system, which enables automatic capture and augmentation of LLM interactions across multiple providers. The system uses a registry pattern to detect and wrap LLM client instances, intercepting API calls to inject context and store conversations.

For specific provider configuration details, see:
- OpenAI integration patterns: [OpenAI](#4.1)
- Anthropic integration patterns: [Anthropic](#4.2)
- Google Gemini integration patterns: [Google](#4.3)
- Additional providers (xAI, AWS Bedrock): [Other LLM Providers](#4.4)

For framework-level integrations (LangChain, Pydantic AI, Agno), see [AI Framework Integrations](#6).

## Integration Architecture

Memori's LLM integration uses a wrapper-based architecture that intercepts calls to provider SDKs without requiring code changes beyond initial registration.

### Registration and Invocation Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Registry as "LLM Registry"
    participant Wrapper as "Client Wrapper"
    participant Invoke as "BaseInvoke"
    participant Provider as "LLM Provider API"
    participant Memory as "MemoryManager"

    App->>Registry: mem.llm.register(client)
    Registry->>Registry: Match client type
    Registry->>Wrapper: Initialize wrapper
    Wrapper->>Wrapper: Store original methods
    Wrapper->>Invoke: Wrap methods with Invoke
    Wrapper-->>App: Return wrapped client

    App->>Wrapper: client.chat.completions.create()
    Wrapper->>Invoke: invoke(kwargs)
    Invoke->>Invoke: inject_conversation_messages()
    Invoke->>Invoke: inject_recalled_facts()
    Invoke->>Provider: Make LLM API call
    Provider-->>Invoke: Return response
    Invoke->>Memory: execute(payload)
    Invoke-->>App: Return response (unchanged)
```

**Sources:** [memori/llm/_base.py:66-124](), [memori/llm/_clients.py:34-74](), [memori/llm/_registry.py]()

### Core Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `BaseClient` | [memori/llm/_base.py:66-124]() | Base class for all provider wrappers |
| `BaseInvoke` | [memori/llm/_base.py:126-930]() | Base invocation interceptor with injection logic |
| `Registry` | [memori/llm/_registry.py]() | Client and adapter registry with pattern matching |
| `Invoke` | [memori/llm/_invoke.py]() | Synchronous invocation wrapper |
| `InvokeAsync` | [memori/llm/_invoke.py]() | Asynchronous invocation wrapper |
| `InvokeStream` | [memori/llm/_invoke.py]() | Synchronous streaming wrapper |
| `InvokeAsyncStream` | [memori/llm/_invoke.py]() | Asynchronous streaming wrapper |

**Sources:** [memori/llm/_base.py:66-930](), [memori/llm/_invoke.py]()

## Client Registration System

The registration system uses a decorator-based registry pattern to automatically detect and wrap LLM client instances based on module names.

### Registry Pattern

```mermaid
graph TB
    App["Application Code"]
    Registry["Registry.register_client()"]
    Matcher["Lambda Matcher Function"]
    
    subgraph "Client Wrappers"
        OpenAI["OpenAi Wrapper"]
        Anthropic["Anthropic Wrapper"]
        Google["Google Wrapper"]
        XAi["XAi Wrapper"]
        Agno["Agno Wrapper"]
    end
    
    App -->|"mem.llm.register(client)"| Registry
    Registry -->|"Match by module name"| Matcher
    
    Matcher -->|"type(client).__module__.startswith('openai')"| OpenAI
    Matcher -->|"type(client).__module__.startswith('anthropic')"| Anthropic
    Matcher -->|"type(client).__module__.startswith('google.generativeai')"| Google
    Matcher -->|"'xai' in type(client).__module__.lower()"| XAi
    Matcher -->|"'agno.models' in type(client).__module__"| Agno
```

**Sources:** [memori/llm/_clients.py:34-36](), [memori/llm/_clients.py:77-81](), [memori/llm/_clients.py:410](), [memori/llm/_clients.py:465-467](), [memori/llm/_clients.py:496]()

### Client Wrapper Implementation

Each client wrapper class is decorated with `@Registry.register_client()` and provides a `register()` method:

```python
@Registry.register_client(
    lambda client: type(client).__module__.startswith("anthropic")
)
class Anthropic(BaseClient):
    def register(self, client, _provider=None):
        # Store original methods as backups
        client.beta._messages_create = client.beta.messages.create
        client._messages_create = client.messages.create
        
        # Wrap with Invoke interceptors
        self._wrap_method(
            client.messages,
            "create",
            client,
            "_messages_create",
            _provider,
            ATHROPIC_LLM_PROVIDER,
            client_version,
        )
```

**Sources:** [memori/llm/_clients.py:34-74](), [memori/llm/_base.py:74-123]()

### Method Wrapping

The `BaseClient._wrap_method()` helper automatically detects sync vs async contexts and selects the appropriate wrapper class:

| Original Method Type | Selected Wrapper | Purpose |
|---------------------|------------------|---------|
| Synchronous | `Invoke` | Non-streaming sync calls |
| Synchronous + streaming | `InvokeStream` | Streaming sync calls |
| Asynchronous | `InvokeAsync` | Non-streaming async calls |
| Asynchronous + streaming | `InvokeAsyncStream` | Streaming async calls |

**Sources:** [memori/llm/_base.py:74-123](), [memori/llm/_invoke.py]()

## Invocation Interception

The `BaseInvoke` class intercepts LLM API calls and performs three key operations:

### Pre-Processing Phase

```mermaid
graph LR
    Request["LLM API Request"]
    InjectConv["inject_conversation_messages()"]
    InjectFacts["inject_recalled_facts()"]
    Enhanced["Enhanced Request"]
    
    Request --> InjectConv
    InjectConv --> InjectFacts
    InjectFacts --> Enhanced
    
    subgraph "Context Injection"
        InjectConv
        InjectFacts
    end
```

**Sources:** [memori/llm/_base.py:616-794]()

#### Conversation History Injection

The `inject_conversation_messages()` method retrieves previous messages from storage and prepends them to the request:

```python
def inject_conversation_messages(self, kwargs: dict) -> dict:
    if self.config.cache.conversation_id is None:
        if not self._ensure_cached_conversation_id():
            return kwargs
    
    messages = self.config.storage.driver.conversation.messages.read(
        self.config.cache.conversation_id
    )
    
    # Provider-specific message formatting
    if llm_is_openai(...):
        kwargs["messages"] = messages + kwargs["messages"]
    elif llm_is_anthropic(...):
        filtered_messages = [m for m in messages if m.get("role") != "system"]
        kwargs["messages"] = filtered_messages + kwargs["messages"]
    # ... other providers
```

**Sources:** [memori/llm/_base.py:692-794]()

#### Recall Facts Injection

The `inject_recalled_facts()` method performs semantic search and injects relevant facts into the system prompt:

```python
def inject_recalled_facts(self, kwargs: dict) -> dict:
    # Extract user query
    user_query = self._extract_user_query(kwargs)
    
    # Semantic search
    facts = Recall(self.config).search_facts(user_query, entity_id=entity_id)
    
    # Filter by relevance threshold
    relevant_facts = [
        f for f in facts 
        if _score_for_recall_threshold(f) >= self.config.recall_relevance_threshold
    ]
    
    # Format context
    recall_context = (
        "\n\n<memori_context>\n"
        "Only use the relevant context if it is relevant to the user's query. "
        "Relevant context about the user:\n"
        + "\n".join(fact_lines)
        + "\n</memori_context>"
    )
    
    # Inject into system prompt (provider-specific)
```

**Sources:** [memori/llm/_base.py:616-690]()

### Post-Processing Phase

After receiving the LLM response, `handle_post_response()` stores the conversation and enqueues augmentation:

```mermaid
graph TB
    Response["LLM Response"]
    Format["Format Payload"]
    Memory["MemoryManager.execute()"]
    Augment["Augmentation.enqueue()"]
    
    Response --> Format
    Format --> Memory
    Format --> Augment
    
    Memory --> Storage["Store Conversation"]
    Memory --> Messages["Store Messages"]
    
    Augment --> AA["Advanced Augmentation Pipeline"]
```

**Sources:** [memori/llm/_base.py:856-930]()

## Provider-Specific Handling

Different LLM providers have varying API structures and requirements. Memori handles these differences through provider-specific logic.

### System Prompt Handling

| Provider | Injection Method | Location |
|----------|------------------|----------|
| OpenAI | `messages[0]` with role `"system"` | [memori/llm/_base.py:680-689]() |
| Anthropic | Top-level `system` parameter | [memori/llm/_base.py:665-669]() |
| Google Gemini | `system_instruction` in config | [memori/llm/_base.py:571-593]() |
| xAI | `messages[0]` with role `"system"` | [memori/llm/_base.py:680-689]() |
| Bedrock | Top-level `system` parameter | [memori/llm/_base.py:667]() |

**Sources:** [memori/llm/_base.py:616-690]()

### Protobuf Handling for Google

Google's SDK uses protobuf for request/response serialization. The `uses_protobuf()` flag triggers special handling:

```python
# Google client registration
client.models.generate_content = (
    Invoke(self.config, client.models.actual_generate_content)
    .set_client(_provider, llm_provider, client_version)
    .uses_protobuf()  # Enable protobuf serialization
    .invoke
)
```

**Sources:** [memori/llm/_clients.py:108-113](), [memori/llm/_base.py:226-234]()

### Streaming Configuration

OpenAI and xAI streaming require `stream_options` configuration for usage data:

```python
def configure_for_streaming_usage(self, kwargs: dict) -> dict:
    if llm_is_openai(...) or llm_is_xai(...):
        if kwargs.get("stream", None) and not is_responses_api:
            if stream_options is None or not isinstance(stream_options, dict):
                kwargs["stream_options"] = {}
            kwargs["stream_options"]["include_usage"] = True
    return kwargs
```

**Sources:** [memori/llm/_base.py:161-178]()

## Provider Support Matrix

### Direct SDK Support

| Provider | Module Detection Pattern | Sync | Async | Stream | Wrapper Class |
|----------|-------------------------|------|-------|--------|---------------|
| OpenAI | `type(client).__module__.startswith("openai")` | ✓ | ✓ | ✓ | `OpenAi` |
| Anthropic | `type(client).__module__.startswith("anthropic")` | ✓ | ✓ | ✓ | `Anthropic` |
| Google Gemini | `type(client).__module__.startswith("google.generativeai")` | ✓ | ✓ | ✓ | `Google` |
| xAI Grok | `"xai" in type(client).__module__.lower()` | ✓ | ✓ | ✓ | `XAi` |

**Sources:** [memori/llm/_clients.py:34-570](), [docs/features/llm.md:3-14]()

### Framework Support

| Framework | Registration Method | Wrapper Class | Supported Providers |
|-----------|-------------------|---------------|---------------------|
| LangChain | `mem.llm.register(chatopenai=...)` | `LangChain` | ChatOpenAI, ChatBedrock, ChatGoogleGenerativeAI, ChatVertexAI |
| Pydantic AI | `mem.llm.register(agent)` | `PydanticAi` | OpenAI models via agent |
| Agno | `mem.llm.register(openai_chat=...)` | `Agno` | OpenAI, Anthropic, Google, xAI |

**Sources:** [memori/llm/_clients.py:162-714](), [docs/features/llm.md:12-14]()

## Adapter System

Adapters format provider-specific payloads for augmentation. Each provider has a corresponding adapter registered with matching logic.

### Adapter Architecture

```mermaid
graph TB
    Payload["Payload from BaseInvoke"]
    Registry["Adapter Registry"]
    
    subgraph "Provider Adapters"
        OpenAIAdapter["OpenAI Adapter"]
        AnthropicAdapter["Anthropic Adapter"]
        GoogleAdapter["Google Adapter"]
    end
    
    Format["Formatted Messages"]
    AA["Advanced Augmentation"]
    
    Payload --> Registry
    Registry -->|"llm_is_openai()"| OpenAIAdapter
    Registry -->|"llm_is_anthropic()"| AnthropicAdapter
    Registry -->|"llm_is_google()"| GoogleAdapter
    
    OpenAIAdapter --> Format
    AnthropicAdapter --> Format
    GoogleAdapter --> Format
    
    Format --> AA
```

**Sources:** [memori/llm/adapters/openai/_adapter.py:16-18](), [memori/llm/_base.py:876-929]()

### Adapter Methods

Each adapter implements two methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `get_formatted_query(payload)` | Extract and format input messages | Convert `messages` array to standard format |
| `get_formatted_response(payload)` | Extract and format response content | Extract text from `choices[0].message.content` |

**Sources:** [memori/llm/adapters/openai/_adapter.py:19-180]()

### Message Format Normalization

Adapters normalize provider-specific formats to a standard structure for augmentation:

```python
# Standard format
[
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
]
```

**Sources:** [memori/llm/adapters/openai/_adapter.py:19-74]()

## Idempotent Registration

Client registration is idempotent - registering the same client multiple times has no effect:

```python
# First registration
memori_instance.llm.register(client)
assert client._memori_installed is True

# Second registration (no-op)
memori_instance.llm.register(client)
# Original wrapped methods are preserved
```

This is achieved by checking for the `_memori_installed` flag before wrapping methods.

**Sources:** [memori/llm/_clients.py:42-73](), [tests/integration/conftest.py]()

## xAI Special Handling

xAI's SDK uses a two-step API where `client.chat.create()` returns a `Chat` object that has the actual API methods. Memori wraps both the factory method and the resulting chat object:

```python
def wrapped_create(*args, **kwargs):
    model = kwargs.get("model")
    kwargs = wrappers.inject_conversation_history(kwargs)
    chat_obj = client.chat._create(*args, **kwargs)
    wrappers.wrap_chat_methods(chat_obj, client_version, model)
    return chat_obj

client.chat.create = wrapped_create
```

**Sources:** [memori/llm/_clients.py:550-565]()

## Platform Detection

Memori detects hosting platforms from client base URLs:

```python
def _detect_platform(client):
    if hasattr(client, "base_url"):
        base_url = str(client.base_url).lower()
        if "nebius" in base_url:
            return "nebius"
    return None
```

This enables platform-specific analytics and configuration.

**Sources:** [memori/llm/_clients.py:401-407](), [docs/features/llm.md:147-169]()

---

# Page: OpenAI

# OpenAI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



## Purpose and Scope

This page documents the OpenAI integration for Memori, covering how to register and use OpenAI clients for conversation capture and automatic memory enhancement. The integration supports **two primary APIs**: the standard **Chat Completions API** (`chat.completions.create`) and the newer **Responses API** (`responses.create`), with full support for synchronous, asynchronous, streaming, and non-streaming modes.

For integration with other LLM providers, see [Anthropic](#4.2), [Google](#4.3), and [Other LLM Providers](#4.4). For framework-level integration with LangChain or Pydantic AI that use OpenAI as a backend, see [LangChain](#6.1) and [Pydantic AI](#6.2).

## Overview

The OpenAI integration provides a transparent wrapper around the official `openai` Python SDK. It intercepts API calls via the `OpenAi` client wrapper class, capturing conversations while forwarding requests to OpenAI's API without adding latency. All conversation data is persisted to the configured database and queued for background augmentation.

**Supported APIs:**

| API | Method | Purpose |
|-----|--------|---------|
| Chat Completions | `client.chat.completions.create()` | Standard chat interface with messages array |
| Chat Completions Parse | `client.beta.chat.completions.parse()` | Structured output with response format |
| Responses API | `client.responses.create()` | Simplified interface with input/instructions |

**Key Capabilities:**
- Drop-in replacement for existing OpenAI client code
- Zero-latency conversation capture
- Automatic context injection from prior conversations
- Support for all OpenAI chat models (GPT-4, GPT-4o, GPT-3.5, etc.)
- Compatible with streaming and non-streaming responses
- Full async support via `AsyncOpenAI`
- Function/tool calling preservation
- Automatic `stream_options` configuration for usage tracking

Sources: [memori/llm/_clients.py:410-463](), [docs/features/llm.md:17-38]()

## Registration and Setup

### Basic Registration

The OpenAI client is registered with Memori using the `llm.register()` method:

```python
from openai import OpenAI
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup database connection
engine = create_engine("sqlite:///memori.db")
SessionLocal = sessionmaker(bind=engine)

# Create OpenAI client
client = OpenAI(api_key="your-api-key")

# Register with Memori
mem = Memori(conn=SessionLocal).llm.register(client)

# Set attribution for memory tracking
mem.attribution(entity_id="user_123", process_id="my_agent")

# Build schema (run once)
mem.config.storage.build()
```

After registration, the `client` object behaves identically to a standard OpenAI client, but all interactions are captured by Memori.

**What Gets Wrapped:**

The registration process wraps three key methods on the OpenAI client:
- `client.chat.completions.create` - Standard chat completions
- `client.beta.chat.completions.parse` - Structured output parsing
- `client.responses.create` - Responses API (if available)

Each method is wrapped with the appropriate `Invoke`, `InvokeAsync`, or `InvokeStream` wrapper based on whether the method is synchronous, asynchronous, or streaming.

Sources: [memori/llm/_clients.py:410-463](), [docs/features/llm.md:18-38]()

### Registration Flow

**Class Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        OAIClient["OpenAI() or AsyncOpenAI()"]
    end
    
    subgraph "Memori SDK"
        MemoriClass["Memori class"]
        LLMRegistry["LLM Registry"]
        OpenAiClient["OpenAi(BaseClient)"]
    end
    
    subgraph "Method Wrappers"
        BaseInvoke["BaseInvoke"]
        Invoke["Invoke(BaseInvoke)"]
        InvokeAsync["InvokeAsync(BaseInvoke)"]
        InvokeStream["InvokeStream(BaseInvoke)"]
    end
    
    subgraph "Wrapped Methods"
        ChatCreate["client.chat.completions.create"]
        BetaParse["client.beta.chat.completions.parse"]
        ResponsesCreate["client.responses.create"]
    end
    
    App-->MemoriClass
    MemoriClass-->LLMRegistry
    LLMRegistry-->OpenAiClient
    OpenAiClient-->BaseInvoke
    BaseInvoke-->Invoke
    BaseInvoke-->InvokeAsync
    BaseInvoke-->InvokeStream
    OpenAiClient-->ChatCreate
    OpenAiClient-->BetaParse
    OpenAiClient-->ResponsesCreate
    OAIClient-->ChatCreate
```

**Registration Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori"
    participant Registry as "LLM Registry"
    participant OpenAiClient as "OpenAi"
    participant Client as "OpenAI Client"
    participant WrapMethod as "_wrap_method"

    App->>Memori: "Memori(conn=SessionLocal)"
    Memori->>Memori: "Initialize config"
    App->>Memori: "llm.register(client)"
    Memori->>Registry: "Detect client type"
    Registry->>OpenAiClient: "OpenAi(config).register(client)"
    
    OpenAiClient->>Client: "Check _memori_installed flag"
    
    alt "Not installed"
        OpenAiClient->>Client: "Backup original methods"
        Note over OpenAiClient,Client: "client.chat._completions_create = client.chat.completions.create"
        
        OpenAiClient->>WrapMethod: "_wrap_method(client.chat.completions, 'create')"
        WrapMethod->>WrapMethod: "Detect sync/async"
        WrapMethod->>WrapMethod: "Choose Invoke/InvokeAsync/InvokeStream"
        WrapMethod->>Client: "Replace method with wrapper"
        
        OpenAiClient->>WrapMethod: "_wrap_method(client.beta.chat.completions, 'parse')"
        WrapMethod->>Client: "Replace method with wrapper"
        
        OpenAiClient->>WrapMethod: "_wrap_method(client.responses, 'create')"
        WrapMethod->>Client: "Replace method with wrapper"
        
        OpenAiClient->>Client: "Set _memori_installed = True"
    end
    
    OpenAiClient-->>Memori: "Return self"
    App->>Memori: "attribution(entity_id, process_id)"
```

**Registration Process:**
1. `Memori` instance created with database connection factory
2. `llm.register(client)` called with OpenAI client instance
3. Registry detects client type via module inspection [memori/llm/_registry.py]()
4. `OpenAi.register()` method invoked [memori/llm/_clients.py:412-463]()
5. Original methods backed up (e.g., `client.chat._completions_create`)
6. `_wrap_method()` replaces each method with appropriate wrapper [memori/llm/_base.py:74-123]()
7. Wrapper auto-detects sync vs async via `inspect.iscoroutinefunction()` [memori/llm/_base.py:108-110]()
8. `_memori_installed` flag set to prevent double-wrapping [memori/llm/_clients.py:460]()
9. Attribution configured to scope memories to entity and process

Sources: [memori/llm/_clients.py:410-463](), [memori/llm/_base.py:66-123](), [tests/integration/providers/test_openai.py:18-117]()

## Supported Modes

### Synchronous Chat Completions

Standard synchronous calls using `OpenAI` client with the Chat Completions API:

```python
from openai import OpenAI
from memori import Memori

client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user_123", process_id="support_bot")

# Standard synchronous call
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"}
    ]
)

print(response.choices[0].message.content)
```

The `Invoke` wrapper intercepts the call, persists messages synchronously, forwards to OpenAI, captures the response, and returns it to the caller.

Sources: [memori/llm/_invoke.py:17-58](), [tests/integration/providers/test_openai.py:119-186](), [docs/features/llm.md:18-38]()

### Synchronous Responses API

The Responses API provides a simplified interface with `input` and `instructions` instead of a messages array:

```python
from openai import OpenAI
from memori import Memori

client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user_123", process_id="support_bot")

# Responses API call
response = client.responses.create(
    model="gpt-4o-mini",
    input="What is the capital of France?",
    instructions="You are a helpful assistant."
)

print(response.output_text)
```

The wrapper detects the Responses API format by checking for `input` or `instructions` keys instead of `messages` [memori/llm/_base.py:167-169]().

Sources: [memori/llm/_clients.py:447-459](), [docs/features/llm.md:40-61]()

### Asynchronous Operations

Full support for async operations using `AsyncOpenAI` client. The `InvokeAsync` wrapper is automatically selected when wrapping async methods:

```python
import asyncio
from openai import AsyncOpenAI
from memori import Memori

async def main():
    client = AsyncOpenAI()
    mem = Memori(conn=SessionLocal).llm.register(client)
    mem.attribution(entity_id="user_456", process_id="async_agent")
    
    # Async chat completion
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello!"}]
    )
    
    print(response.choices[0].message.content)

asyncio.run(main())
```

The wrapper detects async methods via `inspect.iscoroutinefunction()` or class name starting with "Async" [memori/llm/_base.py:108-110]() and automatically uses `InvokeAsync` instead of `Invoke`.

Sources: [memori/llm/_invoke.py:60-117](), [memori/llm/_base.py:108-116](), [tests/integration/providers/test_openai.py:188-244]()

### Streaming Responses

Streaming is fully supported for both sync and async modes. The wrapper uses `InvokeStream` or `InvokeAsyncStream` for streaming responses:

**Synchronous Streaming:**

```python
client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user_789", process_id="streaming_bot")

stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)

full_response = ""
for chunk in stream:
    if chunk.choices[0].delta.content:
        content = chunk.choices[0].delta.content
        print(content, end="")
        full_response += content
```

**Asynchronous Streaming:**

```python
async def stream_example():
    client = AsyncOpenAI()
    mem = Memori(conn=SessionLocal).llm.register(client)
    mem.attribution(entity_id="user_789", process_id="async_stream")
    
    stream = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Tell me a story"}],
        stream=True
    )
    
    full_response = ""
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="")
            full_response += content
```

**Automatic Stream Options Configuration:**

For OpenAI streaming requests, the wrapper automatically adds `stream_options={"include_usage": True}` to enable usage tracking in the final chunk [memori/llm/_base.py:161-177](). This configuration happens automatically for:
- Chat Completions API with `stream=True`
- Both sync and async streaming
- Does not apply to Responses API (which uses `input`/`instructions` format)

The wrapper uses `BaseIterator` subclasses (`Iterator` for sync, `AsyncIterator` for async) to accumulate chunks and persist the complete response when the stream ends [memori/llm/_iterator.py:17-93]().

Sources: [memori/llm/_invoke.py:119-187](), [memori/llm/_base.py:161-178](), [memori/llm/_iterator.py:17-93](), [tests/integration/providers/test_openai.py:246-370]()

### Function Calling

Function calling (tools) is fully supported:

```python
client = OpenAI()
mem = Memori(conn=SessionLocal).openai.register(client)
mem.attribution(entity_id="user_999", process_id="function_agent")

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name"
                    }
                },
                "required": ["location"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What's the weather in Paris?"}],
    tools=tools,
    tool_choice="auto"
)

# Function call is captured in conversation history
if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    print(f"Function: {tool_call.function.name}")
    print(f"Arguments: {tool_call.function.arguments}")
```

Function calls, arguments, and results are all captured as part of the conversation flow.

Sources: [docs/features/LLM.md:7]()

## How It Works

### Interception Architecture

**Component Interaction Diagram**

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
        ClientCall["client.chat.completions.create()"]
    end
    
    subgraph "Memori Wrapper Layer"
        InvokeClass["Invoke or InvokeAsync or InvokeStream"]
        PreProcess["inject_recalled_facts()"]
        ConvInject["inject_conversation_messages()"]
        PostProcess["handle_post_response()"]
    end
    
    subgraph "OpenAI API"
        API["OpenAI Endpoint"]
        Response["API Response"]
    end
    
    subgraph "Storage Layer"
        MemoryManager["MemoryManager"]
        StorageDriver["StorageDriver"]
        DB[("Database Tables:<br/>memori_conversation<br/>memori_conversation_message")]
    end
    
    subgraph "Background Processing"
        AugQueue["AugmentationManager.enqueue()"]
        Augment["Advanced Augmentation API"]
        AugDB[("memori_entity_fact<br/>memori_knowledge_graph")]
    end
    
    AppCode-->ClientCall
    ClientCall-->InvokeClass
    InvokeClass-->PreProcess
    PreProcess-->ConvInject
    ConvInject-->API
    API-->Response
    Response-->PostProcess
    PostProcess-->MemoryManager
    MemoryManager-->StorageDriver
    StorageDriver-->DB
    PostProcess-->ClientCall
    MemoryManager-.->AugQueue
    AugQueue-.->Augment
    Augment-.->AugDB
```

**Processing Flow:**

1. **Method Interception**: `Invoke.invoke()` method intercepts call [memori/llm/_invoke.py:17-58]()
2. **Recall Injection**: `inject_recalled_facts()` retrieves and injects relevant context [memori/llm/_base.py:616-690]()
3. **Conversation Injection**: `inject_conversation_messages()` adds conversation history [memori/llm/_base.py:692-793]()
4. **Streaming Configuration**: `configure_for_streaming_usage()` adds stream_options [memori/llm/_base.py:161-178]()
5. **API Forwarding**: Call forwarded to OpenAI with enhanced kwargs
6. **Response Capture**: Response returned from OpenAI
7. **Post-processing**: `handle_post_response()` triggered [memori/llm/_base.py:856-929]()
8. **Synchronous Storage**: `MemoryManager.execute()` persists conversation [memori/memory/_manager.py]()
9. **Return**: Original response object returned to caller
10. **Background Queue** (zero latency): `AugmentationManager.enqueue()` queues for processing [memori/llm/_base.py:921-929]()

Sources: [memori/llm/_invoke.py:17-187](), [memori/llm/_base.py:126-930](), [memori/memory/_manager.py]()

### Conversation Capture Flow

**Detailed Sequence Diagram**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Invoke as "Invoke.invoke()"
    participant Recall as "inject_recalled_facts()"
    participant ConvHist as "inject_conversation_messages()"
    participant OpenAI as "OpenAI API"
    participant PostResp as "handle_post_response()"
    participant MemMgr as "MemoryManager.execute()"
    participant Driver as "StorageDriver"
    participant DB as "Database"
    participant AugMgr as "AugmentationManager"

    App->>Invoke: "create(model='gpt-4o-mini', messages=[...])"
    
    Note over Invoke,ConvHist: Pre-processing Phase
    Invoke->>Recall: "inject_recalled_facts(kwargs)"
    Recall->>Recall: "Extract user query from messages"
    Recall->>Recall: "Generate embedding via embed_texts()"
    Recall->>Recall: "FAISS similarity search"
    Recall->>Recall: "Filter by recall_relevance_threshold"
    Recall-->>Invoke: "Enhanced kwargs with context"
    
    Invoke->>ConvHist: "inject_conversation_messages(kwargs)"
    ConvHist->>Driver: "conversation.messages.read(conversation_id)"
    Driver-->>ConvHist: "Previous messages list"
    ConvHist-->>Invoke: "kwargs with conversation history prepended"
    
    Invoke->>Invoke: "configure_for_streaming_usage()"
    Note over Invoke: Add stream_options if stream=True
    
    Invoke->>OpenAI: "Forward enhanced request"
    OpenAI-->>Invoke: "ChatCompletion response"
    
    Note over Invoke,DB: Post-processing Phase
    Invoke->>PostResp: "handle_post_response(kwargs, start_time, response)"
    PostResp->>PostResp: "_format_payload()"
    PostResp->>PostResp: "_format_kwargs()"
    PostResp->>PostResp: "_format_response()"
    
    PostResp->>MemMgr: "execute(payload)"
    MemMgr->>Driver: "conversation.create(session_id)"
    Driver->>DB: "INSERT/UPDATE memori_conversation"
    MemMgr->>Driver: "conversation.message.create(...)"
    Driver->>DB: "INSERT memori_conversation_message"
    DB-->>MemMgr: "Success"
    
    PostResp->>PostResp: "Check if config.augmentation exists"
    
    alt "Augmentation Enabled"
        PostResp->>PostResp: "Extract messages for augmentation"
        PostResp->>PostResp: "Strip <memori_context> tags"
        PostResp->>AugMgr: "enqueue(AugmentationInput)"
        Note over AugMgr: Async, non-blocking
    end
    
    Invoke-->>App: "Return original response"
```

**Data Flow Table:**

| Stage | Method | Data Captured | Storage Location |
|-------|--------|---------------|------------------|
| Pre-request | `inject_recalled_facts()` | User query embedding, relevant facts | In-memory (injected into kwargs) |
| Pre-request | `inject_conversation_messages()` | Previous conversation turns | In-memory (injected into kwargs) |
| Request | `_method()` (original) | Model, messages, parameters | Forwarded to OpenAI |
| Post-response | `_format_kwargs()` | Request parameters, injected message count | Memory payload |
| Post-response | `_format_response()` | Response content, choices, usage | Memory payload |
| Synchronous | `MemoryManager.execute()` | Full conversation with attribution | `memori_conversation`, `memori_conversation_message` |
| Asynchronous | `AugmentationManager.enqueue()` | Conversation messages, system prompt | Queue for fact extraction |

**Data Captured:**
- User messages with role and content [memori/llm/_base.py:856-872]()
- System prompts (extracted and stripped of context tags) [memori/llm/_base.py:811-828]()
- Assistant responses with full content [memori/llm/_base.py:884-911]()
- Function/tool calls and results (preserved in message format)
- Token usage metadata from response.usage
- Model identifier and SDK version [memori/llm/_base.py:859-860]()
- Timestamps (start_time, end_time) [memori/llm/_base.py:291-292]()
- Attribution (entity_id, process_id, session_id) [memori/llm/_base.py:270-272]()
- Injected message count for conversation history tracking [memori/llm/_base.py:252-253]()

Sources: [memori/llm/_invoke.py:17-58](), [memori/llm/_base.py:616-929](), [memori/memory/_manager.py]()

## Example Patterns

### Complete End-to-End Example

```python
import os
from memori import Memori
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database setup
engine = create_engine("sqlite:///memori.db")
Session = sessionmaker(bind=engine)

# OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Memori setup
mem = Memori(conn=Session).llm.register(client)
mem.attribution(entity_id="user-123", process_id="my-app")
mem.config.storage.build()  # Run once to create schema

# First conversation - establish context
response1 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "My favorite color is blue"}],
)
print(response1.choices[0].message.content)

# Second conversation - context automatically recalled
response2 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What's my favorite color?"}],
)
print(response2.choices[0].message.content)  # AI remembers: "blue"
```

Sources: [docs/features/llm.md:18-38](), [tests/integration/providers/test_openai.py:119-186]()

### Using the Responses API

The Responses API provides a simpler interface for basic chat interactions:

```python
from openai import OpenAI
from memori import Memori

client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user-456", process_id="responses-bot")

# Using Responses API
response = client.responses.create(
    model="gpt-4o-mini",
    input="What is the weather like today?",
    instructions="You are a helpful weather assistant."
)

print(response.output_text)

# Context is still captured and recalled
response2 = client.responses.create(
    model="gpt-4o-mini",
    input="How about tomorrow?",
    instructions="You are a helpful weather assistant."
)
print(response2.output_text)
```

The wrapper automatically detects the Responses API format (presence of `input` or `instructions` keys) and handles it appropriately [memori/llm/_base.py:167-169](), [memori/llm/_base.py:439-473](), [memori/llm/_base.py:675-678]().

Sources: [docs/features/llm.md:40-61](), [memori/llm/adapters/openai/_adapter.py:29-74]()

### Session Management with OpenAI

```python
client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user-123", process_id="support-agent")

# Auto-managed session (default)
response1 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Start troubleshooting"}]
)

# Explicitly start a new session for different conversation
mem.new_session()
response2 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "New topic"}]
)

# Resume a previous session
old_session_id = mem.config.session_id
# ... later ...
mem.set_session(old_session_id)
response3 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Continue previous topic"}]
)
```

Sessions group related conversations together. Conversation history is automatically injected via `inject_conversation_messages()` [memori/llm/_base.py:692-793](). By default, Memori auto-generates session UUIDs, but you can explicitly manage them for multi-turn conversations or resuming context.

Sources: [memori/llm/_base.py:692-793](), [tests/integration/providers/test_openai.py:471-582]()

### Multi-Model Usage

```python
from openai import OpenAI
from memori import Memori

client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user-456", process_id="research-assistant")

# Use GPT-4 for complex reasoning
response_gpt4 = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Analyze this complex problem"}]
)

# Use GPT-4o-mini for simple queries
response_mini = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What time is it?"}]
)
```

All models are captured under the same attribution and benefit from shared memory. The model identifier is extracted from the `model` parameter in kwargs [memori/llm/_base.py:859-860]().

Sources: [memori/llm/_base.py:859-860](), [tests/integration/providers/test_openai.py:410-452]()

## Context Injection

### Automatic Memory Recall

When an OpenAI client registered with Memori makes a chat completion request, Memori automatically injects relevant context from prior conversations via `inject_recalled_facts()`:

**Recall Process Flow**

```mermaid
graph TB
    subgraph "Incoming Request"
        Request["client.chat.completions.create()"]
        Messages["messages: [{role, content}]"]
    end
    
    subgraph "inject_recalled_facts()"
        ExtractQuery["_extract_user_query()"]
        CheckEntity["Check entity_id configured"]
        CreateEntity["entity.create(entity_id)"]
    end
    
    subgraph "Recall.search_facts()"
        GenEmbed["embed_texts(query)"]
        GetEmbeddings["EntityFactDriver.get_embeddings()"]
        FAISS["FAISS cosine similarity"]
        Filter["Filter by recall_relevance_threshold"]
        GetFacts["EntityFactDriver.get_facts_by_ids()"]
    end
    
    subgraph "Context Formatting"
        FormatFacts["_format_recalled_fact_lines()"]
        BuildContext["Build <memori_context> block"]
        InjectPrompt["Inject into system message or instructions"]
    end
    
    subgraph "Enhanced Request"
        EnhancedKwargs["Enhanced kwargs"]
        ToOpenAI["Forward to OpenAI API"]
    end
    
    Request-->Messages
    Messages-->ExtractQuery
    ExtractQuery-->CheckEntity
    CheckEntity-->CreateEntity
    CreateEntity-->GenEmbed
    GenEmbed-->GetEmbeddings
    GetEmbeddings-->FAISS
    FAISS-->Filter
    Filter-->GetFacts
    GetFacts-->FormatFacts
    FormatFacts-->BuildContext
    BuildContext-->InjectPrompt
    InjectPrompt-->EnhancedKwargs
    EnhancedKwargs-->ToOpenAI
```

**Context Injection Process:**

1. **Query Extraction**: `_extract_user_query()` extracts the most recent user message [memori/llm/_base.py:432-473]()
2. **Entity Verification**: Check if `entity_id` is configured and create entity record if needed [memori/llm/_base.py:620-625]()
3. **Embedding Generation**: `embed_texts(query)` generates query embedding using `sentence-transformers` [memori/embeddings/__init__.py]()
4. **Vector Search**: `Recall.search_facts()` performs FAISS similarity search [memori/memory/recall.py]()
5. **Relevance Filtering**: Facts filtered by `recall_relevance_threshold` (default 0.7) [memori/llm/_base.py:641-652]()
6. **Context Formatting**: Facts formatted with timestamps via `_format_recalled_fact_lines()` [memori/llm/_base.py:594-614]()
7. **Injection Strategy**:
   - **Chat Completions**: Facts appended to system message [memori/llm/_base.py:680-688]()
   - **Responses API**: Facts appended to `instructions` parameter [memori/llm/_base.py:675-678]()
   - **Anthropic/Google**: Provider-specific system prompt handling [memori/llm/_base.py:665-673]()

**Context Format:**

```
<memori_context>
Only use the relevant context if it is relevant to the user's query.
Relevant context about the user:
- User likes blue colors. Stated at 2024-01-15 10:30
- User prefers morning meetings. Stated at 2024-01-14 09:15
</memori_context>
```

This happens transparently without modifying your application code. The injected context is automatically stripped out before augmentation processing [memori/llm/_base.py:830-854]().

Sources: [memori/llm/_base.py:616-690](), [memori/memory/recall.py](), [memori/llm/_base.py:594-614]()

### Manual Recall

You can also manually recall memories for custom context handling:

```python
client = OpenAI()
mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user-123", process_id="custom-context")

# Manual recall using Memori.recall()
facts = mem.recall("user preferences about colors", limit=5)

# Build custom context
custom_context = "User preferences:\n"
for fact in facts:
    custom_context += f"- {fact.content}\n"

# Use in OpenAI call
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": custom_context},
        {"role": "user", "content": "Suggest a color scheme"}
    ]
)
```

Manual recall gives you full control over context composition while still benefiting from automatic conversation capture. The `recall()` method returns `FactSearchResult` objects with `content`, `similarity`, and `date_created` attributes [memori/search/_types.py]().

Sources: [memori/memory/recall.py](), [memori/search/_types.py]()

## Configuration

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API key (used by OpenAI SDK) | Required by OpenAI SDK |
| `MEMORI_API_KEY` | Advanced Augmentation API key for increased rate limits | None (IP-based rate limiting) |
| `MEMORI_TEST_MODE` | Disable augmentation for testing | `0` (disabled) |

```bash
export OPENAI_API_KEY="sk-..."
export MEMORI_API_KEY="memori-..."
```

Sources: [memori/_config.py](), [tests/integration/conftest.py:90-97]()

### Configuration Parameters

Key configuration parameters accessible via `mem.config`:

| Parameter | Purpose | Default | Location |
|-----------|---------|---------|----------|
| `recall_facts_limit` | Max facts retrieved in recall | 10 | `mem.config.recall_facts_limit` |
| `recall_relevance_threshold` | Min similarity score for fact recall | 0.7 | `mem.config.recall_relevance_threshold` |
| `recall_embeddings_limit` | Max embeddings for FAISS search | 1000 | `mem.config.recall_embeddings_limit` |
| `entity_id` | Current entity identifier | None | Set via `mem.attribution()` |
| `process_id` | Current process identifier | None | Set via `mem.attribution()` |
| `session_id` | Current session UUID | Auto-generated | `mem.config.session_id` |

Sources: [memori/_config.py](), [memori/llm/_base.py:641-652]()

### Database Schema

The OpenAI wrapper stores data in these primary tables:

| Table | Purpose |
|-------|---------|
| `memori_conversation` | Conversation sessions with entity/process attribution |
| `memori_conversation_message` | Individual messages with role, content, timestamps |
| `memori_entity_fact` | Extracted facts with embeddings |
| `memori_knowledge_graph` | Semantic triples for structured knowledge |

Schema is created/updated via:

```python
mem = Memori(conn=SessionLocal).openai.register(client)
mem.config.storage.build()  # Run once or in CI/CD
```

Sources: [README.md:113-128](), [docs/features/Databases.md:130-138]()

## Performance Considerations

### Zero-Latency Design

**Operation Timing Table:**

| Operation | Impact | Timing | Method |
|-----------|--------|--------|--------|
| Query extraction | Synchronous | <1ms | `_extract_user_query()` |
| Recall fact search | Synchronous | ~5-20ms | `Recall.search_facts()` + FAISS |
| Context injection | Synchronous | <1ms | String formatting |
| Message storage | Synchronous | ~1-5ms | Database INSERT |
| OpenAI API call | Pass-through | No added latency | Original method |
| Response storage | Synchronous | ~1-5ms | Database INSERT |
| Payload formatting | Synchronous | ~1-2ms | `_format_payload()` |
| Augmentation queue | Asynchronous | Zero user-facing | `enqueue()` |
| Fact extraction | Asynchronous | Zero user-facing | Background API call |
| Embedding generation | Asynchronous | Zero user-facing | Background processing |

**Total Added Latency:**
- Without recall: ~2-10ms (database writes only)
- With recall: ~10-30ms (includes FAISS search + database writes)
- OpenAI API latency: Unchanged (pass-through)
- Augmentation: Zero user-facing latency (background processing)

The wrapper executes synchronously only for essential operations (storage, recall). Advanced Augmentation runs in background via `AugmentationManager.enqueue()` [memori/llm/_base.py:921-929]() with no impact on response time.

Sources: [memori/llm/_invoke.py:17-58](), [memori/llm/_base.py:616-929](), [memori/memory/recall.py]()

### Connection Pooling

For production deployments, use connection pooling:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://user:pass@host/db",
    pool_size=10,           # Connection pool size
    max_overflow=20,        # Additional connections when needed
    pool_pre_ping=True,     # Verify connections before use
    pool_recycle=3600       # Recycle connections after 1 hour
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal).openai.register(client)
```

This ensures efficient database connection management under load.

Sources: [docs/features/Databases.md:40-54]()

---

# Page: Anthropic

# Anthropic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This page documents the Anthropic Claude integration in Memori, including client registration, API wrapping, and special handling for system prompts. For information about other LLM providers, see [OpenAI](#4.1), [Google](#4.3), and [Other LLM Providers](#4.4). For framework-based integrations that support Anthropic, see [Agno](#6.3).

## Overview

Memori provides direct SDK wrapper integration for Anthropic's Claude models through the `anthropic` Python package. The integration intercepts calls to `messages.create` and `beta.messages.create` methods to capture conversations, inject context, and enable memory features without modifying response behavior.

**Key Features:**
- Automatic client detection via module inspection
- Support for both stable and beta APIs
- Synchronous and asynchronous invocation
- Streaming support
- System prompt injection for recalled facts
- Conversation history management with system message filtering

Sources: [memori/llm/_clients.py:34-74](), [docs/features/llm.md:63-84]()

## Client Registration

### Registration Process

The `Anthropic` class is registered in the LLM client registry using a lambda that detects Anthropic SDK instances by checking if the module name starts with `"anthropic"`.

```python
from anthropic import Anthropic
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///anthropic_demo.db")
SessionLocal = sessionmaker(bind=engine)

client = Anthropic()

mem = Memori(conn=SessionLocal).llm.register(client)
mem.attribution(entity_id="user_123", process_id="claude_assistant")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}]
)
```

Sources: [memori/llm/_clients.py:34-37](), [docs/features/llm.md:63-84]()

### Detection and Wrapping Flow

```mermaid
graph TB
    App["Application Code"]
    Registry["LLM Registry"]
    AnthropicClass["Anthropic Class<br/>(BaseClient)"]
    Client["anthropic.Anthropic<br/>client instance"]
    
    Detection["Module Detection<br/>type(client).__module__.startswith('anthropic')"]
    
    Backup1["Store Original Methods<br/>client.beta._messages_create<br/>client._messages_create"]
    
    WrapBeta["Wrap beta.messages.create<br/>with Invoke/InvokeAsync"]
    WrapStable["Wrap messages.create<br/>with Invoke/InvokeAsync"]
    
    Version["Extract SDK Version<br/>anthropic.__version__"]
    
    Marker["Set Flag<br/>client._memori_installed = True"]
    
    App -->|"mem.llm.register(client)"| Registry
    Registry -->|"match predicate"| Detection
    Detection -->|"matches"| AnthropicClass
    AnthropicClass -->|"register(client)"| Client
    
    Client --> Backup1
    Backup1 --> Version
    Version --> WrapBeta
    Version --> WrapStable
    WrapBeta --> Marker
    WrapStable --> Marker
```

**Registration Sequence:**

Sources: [memori/llm/_clients.py:34-74](), [memori/llm/_base.py:74-123]()

### Method Wrapping Implementation

The registration process wraps two API endpoints:

| API Endpoint | Backup Attribute | Wrapper Class |
|-------------|------------------|---------------|
| `client.beta.messages.create` | `client.beta._messages_create` | `Invoke` or `InvokeAsync` |
| `client.messages.create` | `client._messages_create` | `Invoke` or `InvokeAsync` |

The `_wrap_method` helper from `BaseClient` automatically detects whether the method is asynchronous by checking `inspect.iscoroutinefunction()` or if the class name starts with `"Async"`, then selects the appropriate wrapper class.

Sources: [memori/llm/_clients.py:38-73](), [memori/llm/_base.py:74-123]()

## Supported API Methods

### messages.create

The standard Anthropic messages API. Wrapped at line 62-70 in the registration process.

**Example Request Structure:**
```python
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    system="You are a helpful assistant."  # Optional system prompt
)
```

Sources: [memori/llm/_clients.py:62-70](), [docs/features/llm.md:79-83]()

### beta.messages.create

The beta API endpoint for experimental features. Wrapped at lines 53-61.

Both endpoints share the same wrapping logic and are treated identically by Memori's invocation layer.

Sources: [memori/llm/_clients.py:53-61]()

## Invocation Modes

### Synchronous Invocation

```mermaid
graph LR
    App["client.messages.create()"]
    Wrapper["Invoke.invoke()"]
    PreProcess["Pre-processing<br/>inject_recalled_facts()<br/>inject_conversation_messages()"]
    API["Anthropic API"]
    PostProcess["Post-processing<br/>MemoryManager.execute()<br/>Augmentation.enqueue()"]
    Response["Return Response"]
    
    App --> Wrapper
    Wrapper --> PreProcess
    PreProcess --> API
    API --> PostProcess
    PostProcess --> Response
```

Sources: [memori/llm/_invoke.py:11-78](), [memori/llm/_base.py:126-930]()

### Asynchronous Invocation

Asynchronous clients (e.g., `AsyncAnthropic`) are automatically detected and wrapped with `InvokeAsync` instead of `Invoke`. The wrapper selection occurs in `_wrap_method` through coroutine function inspection.

Sources: [memori/llm/_base.py:108-115]()

### Streaming Support

Anthropic supports streaming responses. When streaming is enabled, Memori accumulates chunks in memory and processes them after the stream completes using the `BaseIterator` class.

**Streaming Detection:**
The `configure_for_streaming_usage` method does not modify Anthropic requests (unlike OpenAI where `stream_options` is injected). Anthropic streaming is handled transparently.

Sources: [memori/llm/_base.py:161-178](), [memori/llm/_base.py:932-1128]()

## System Prompt Handling

### Unique Anthropic Pattern

Unlike OpenAI which uses a system role message in the `messages` array, Anthropic uses a separate `system` parameter. This requires special handling throughout the integration.

```mermaid
graph TB
    subgraph "OpenAI Pattern"
        OAIMessages["messages = [<br/>{role: 'system', content: '...'},<br/>{role: 'user', content: '...'}<br/>]"]
    end
    
    subgraph "Anthropic Pattern"
        AnthropicSystem["system = '...'"]
        AnthropicMessages["messages = [<br/>{role: 'user', content: '...'}<br/>]"]
    end
    
    OAIMessages -.->|"system role in array"| OAIMessages
    AnthropicSystem -.->|"separate parameter"| AnthropicMessages
```

Sources: [memori/llm/_base.py:665-669]()

### System Prompt Injection for Recalled Facts

When recalled facts are injected, Memori appends them to the existing `system` parameter:

**Code Location:** [memori/llm/_base.py:665-669]()

```python
if llm_is_anthropic(self.config.framework.provider, self.config.llm.provider) \
   or llm_is_bedrock(self.config.framework.provider, self.config.llm.provider):
    existing_system = kwargs.get("system", "")
    kwargs["system"] = existing_system + recall_context
```

The `recall_context` is formatted as:
```
\n\n<memori_context>
Only use the relevant context if it is relevant to the user's query.
Relevant context about the user:
- {fact 1}. Stated at {timestamp}
- {fact 2}. Stated at {timestamp}
...
</memori_context>
```

Sources: [memori/llm/_base.py:656-663](), [memori/llm/_base.py:665-669]()

## Message Injection

### Conversation History Injection

When injecting conversation history, Anthropic requires special handling because it does not support system role messages in the `messages` array.

**Filtering Logic:** [memori/llm/_base.py:734-741]()

```python
if llm_is_anthropic(self.config.framework.provider, self.config.llm.provider) \
   or llm_is_bedrock(self.config.framework.provider, self.config.llm.provider) \
   or agno_is_anthropic(self.config.framework.provider, self.config.llm.provider):
    filtered_messages = [m for m in messages if m.get("role") != "system"]
    kwargs["messages"] = filtered_messages + kwargs["messages"]
```

**Why Filtering is Needed:**
System messages are stripped from the conversation history before injection because Anthropic's API will reject requests with system role messages in the `messages` array.

Sources: [memori/llm/_base.py:734-741]()

### Injection Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant Invoke as Invoke/InvokeAsync
    participant Storage as Storage Driver
    participant Recall as Recall System
    participant API as Anthropic API
    
    App->>Invoke: messages.create(messages, system)
    
    Note over Invoke: inject_recalled_facts()
    Invoke->>Storage: entity.create(entity_id)
    Storage-->>Invoke: entity_id
    Invoke->>Recall: search_facts(query, entity_id)
    Recall-->>Invoke: relevant_facts[]
    Invoke->>Invoke: Append to kwargs["system"]
    
    Note over Invoke: inject_conversation_messages()
    Invoke->>Storage: conversation.messages.read(conversation_id)
    Storage-->>Invoke: history_messages[]
    Invoke->>Invoke: Filter system role messages
    Invoke->>Invoke: Prepend to kwargs["messages"]
    
    Invoke->>API: Enhanced Request
    API-->>Invoke: Response
    
    Note over Invoke: handle_post_response()
    Invoke->>Storage: Store conversation & messages
    Invoke->>Invoke: Enqueue augmentation
```

Sources: [memori/llm/_base.py:616-691](), [memori/llm/_base.py:692-793](), [memori/llm/_base.py:856-929]()

## Integration Architecture

### Component Interaction

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        AnthropicSDK["from anthropic import Anthropic<br/>client = Anthropic()"]
    end
    
    subgraph "Memori Registration"
        Registry["LLM Registry"]
        AnthropicClient["Anthropic(BaseClient)"]
        WrapMethod["_wrap_method()"]
    end
    
    subgraph "Invocation Layer"
        Invoke["Invoke"]
        InvokeAsync["InvokeAsync"]
        BaseInvoke["BaseInvoke<br/>inject_recalled_facts()<br/>inject_conversation_messages()<br/>handle_post_response()"]
    end
    
    subgraph "Provider Detection"
        ProviderUtils["llm_is_anthropic()<br/>agno_is_anthropic()"]
        Constants["ATHROPIC_LLM_PROVIDER"]
    end
    
    subgraph "Storage & Memory"
        MemoryManager["MemoryManager"]
        Augmentation["AugmentationManager"]
        StorageDriver["Storage Driver"]
    end
    
    App --> AnthropicSDK
    AnthropicSDK -->|"mem.llm.register(client)"| Registry
    Registry --> AnthropicClient
    AnthropicClient --> WrapMethod
    WrapMethod --> Invoke
    WrapMethod --> InvokeAsync
    Invoke --> BaseInvoke
    InvokeAsync --> BaseInvoke
    
    BaseInvoke -.->|"check provider"| ProviderUtils
    ProviderUtils -.->|"compare with"| Constants
    
    BaseInvoke --> MemoryManager
    BaseInvoke --> Augmentation
    BaseInvoke --> StorageDriver
    
    style BaseInvoke fill:#f9f9f9
    style ProviderUtils fill:#f9f9f9
```

Sources: [memori/llm/_clients.py:34-74](), [memori/llm/_base.py:66-123](), [memori/llm/_utils.py]()

### Provider Identification

The codebase uses utility functions to identify Anthropic-based requests:

**Functions:**
- `llm_is_anthropic(framework_provider, llm_provider)` - Checks if the LLM provider is Anthropic
- `agno_is_anthropic(framework_provider, llm_provider)` - Checks if using Anthropic through Agno framework

**Provider Constant:**
`ATHROPIC_LLM_PROVIDER` - The string constant identifying Anthropic (note: typo in constant name)

These functions are used extensively in conditional logic throughout `BaseInvoke` to apply Anthropic-specific behavior for system prompts and message filtering.

Sources: [memori/llm/_utils.py](), [memori/llm/_constants.py](), [memori/llm/_base.py:665-669](), [memori/llm/_base.py:734-741]()

## Error Handling and Edge Cases

### Idempotent Registration

Multiple calls to `register()` with the same client are idempotent. The `_memori_installed` flag prevents double-wrapping:

```python
if not hasattr(client, "_memori_installed"):
    # ... wrapping logic ...
    client._memori_installed = True
```

Sources: [memori/llm/_clients.py:42-72]()

### System Message Filtering

If conversation history contains system messages, they are automatically filtered out before injection to comply with Anthropic's API requirements. This ensures that previously captured system messages from other providers don't cause API errors.

Sources: [memori/llm/_base.py:740]()

### Missing SDK Graceful Handling

If the `anthropic` package is not installed, the registration predicate will never match, and the client will not be registered. No error is raised at import time.

Sources: [memori/llm/_clients.py:34-37]()

## Testing and Validation

### Integration Test Structure

Integration tests for Anthropic are organized in test classes:

- **TestClientRegistration** - Validates registration marks installed flag
- **TestSyncInvocation** - Tests synchronous `messages.create` calls
- **TestAsyncInvocation** - Tests asynchronous `messages.create` calls
- **TestSyncStreaming** - Tests streaming responses
- **TestAsyncStreaming** - Tests async streaming
- **TestErrorHandling** - Tests invalid credentials and models
- **TestMemoriIntegration** - Tests wrapper transparency and attribution

**Fixtures:**
- `anthropic_client` - Creates `Anthropic` instance
- `async_anthropic_client` - Creates `AsyncAnthropic` instance
- `registered_anthropic_client` - Pre-registered sync client
- `registered_async_anthropic_client` - Pre-registered async client

Sources: [tests/integration/conftest.py:140-172]()

### Environment Configuration

Tests require the `ANTHROPIC_API_KEY` environment variable. The `requires_anthropic` marker skips tests when the API key is not set:

```python
requires_anthropic = pytest.mark.skipif(
    not ANTHROPIC_API_KEY,
    reason="ANTHROPIC_API_KEY environment variable not set",
)
```

Sources: [tests/integration/conftest.py:21-24](), [tests/integration/conftest.py:140-144]()

## Related Integrations

### AWS Bedrock

Anthropic models are available through AWS Bedrock. The Bedrock integration uses the same system prompt handling logic:

```python
if llm_is_bedrock(self.config.framework.provider, self.config.llm.provider):
    existing_system = kwargs.get("system", "")
    kwargs["system"] = existing_system + recall_context
```

For Bedrock-specific integration details, see [Other LLM Providers](#4.4).

Sources: [memori/llm/_base.py:667-669](), [tests/integration/providers/test_bedrock.py]()

### Agno Framework

The Agno framework provides a unified interface for multiple LLM providers, including Anthropic. Memori detects Agno-wrapped Anthropic clients using `agno_is_anthropic()` and applies the same system prompt handling.

For Agno integration details, see [Agno](#6.3).

Sources: [memori/llm/_clients.py:613-647](), [memori/llm/_base.py:736-738]()

---

# Page: Google

# Google

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This page documents Memori's integration with Google's Generative AI models, including Gemini and Vertex AI. It covers setup, configuration, supported modes, and usage patterns for capturing and augmenting conversations with Google's LLMs.

For information about integrating other LLM providers, see [OpenAI](#4.1), [Anthropic](#4.2), or [Other LLM Providers](#4.4). For general LLM integration concepts, see [LLM Integrations](#4).

---

## Overview

Memori provides a wrapper for the `google.generativeai` SDK that automatically captures conversations with Google's Gemini models. The integration supports:

- **Synchronous operations** - Standard `generate_content()` calls
- **Asynchronous operations** - Async variants for concurrent processing
- **Streaming responses** - Real-time token generation
- **Multi-modal inputs** - Text, images, and other content types
- **Conversation history** - Automatic persistence to configured database
- **Zero-latency architecture** - Background augmentation without blocking responses

The wrapper implements a transparent interception pattern that requires minimal code changes to existing Google AI implementations.

**Sources:** [docs/features/LLM.md:1-121](), [README.md:167-175]()

---

## Supported Models

Memori works with all models available through the Google Generative AI SDK:

| Model Family | Example Model IDs | Use Case |
|--------------|------------------|----------|
| **Gemini 2.0** | `gemini-2.0-flash-exp` | Latest generation, fast responses |
| **Gemini 1.5** | `gemini-1.5-pro`, `gemini-1.5-flash` | Production-ready, multi-modal |
| **Gemini 1.0** | `gemini-1.0-pro` | Stable, general purpose |
| **Vertex AI** | Various endpoint models | Enterprise deployments |

The integration is model-agnostic and works with any model accessible through the `google.generativeai.GenerativeModel` class.

**Sources:** [docs/features/LLM.md:62-82](), [README.md:50-60]()

---

## Setup and Configuration

### Installation

Install the required dependencies:

```bash
pip install memori google-generativeai
```

### API Key Configuration

Google's Generative AI requires an API key. Configure it using one of these methods:

**Method 1: Environment Variable**
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

**Method 2: Direct Configuration**
```python
import google.generativeai as genai
genai.configure(api_key="your-api-key-here")
```

**Method 3: .env File**
```
GOOGLE_API_KEY=your-api-key-here
```

**Sources:** [docs/features/LLM.md:62-82](), [docs/getting-started/Installation.md:86-116]()

---

## Registration Pattern

### Basic Registration

The registration process wraps a `GenerativeModel` instance with Memori's capture layer:

```python
import os
import google.generativeai as genai
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Create GenerativeModel instance
client = genai.GenerativeModel("gemini-2.0-flash-exp")

# Setup database connection
engine = create_engine("sqlite:///gemini_demo.db")
SessionLocal = sessionmaker(bind=engine)

# Register with Memori
mem = Memori(conn=SessionLocal).google.register(client)
mem.attribution(entity_id="user_123", process_id="gemini_assistant")
mem.config.storage.build()
```

The `.google.register()` method returns a wrapped client that maintains the same API as the original `GenerativeModel` instance.

**Sources:** [docs/features/LLM.md:62-82](), [README.md:130-165]()

### Registration Architecture

```mermaid
graph TB
    subgraph "Application Code"
        APP["Application"]
    end
    
    subgraph "Memori Core"
        MEMORI["Memori(conn=SessionLocal)"]
        GOOGLE_ADAPTER[".google Property<br/>GoogleAdapter"]
        WRAPPER["MemoriGoogleWrapper"]
    end
    
    subgraph "Google SDK"
        MODEL["genai.GenerativeModel"]
        API["Google AI API"]
    end
    
    subgraph "Storage System"
        STORAGE["Storage Manager"]
        DB[("Database")]
    end
    
    APP --> MEMORI
    MEMORI --> GOOGLE_ADAPTER
    GOOGLE_ADAPTER -- "register(client)" --> WRAPPER
    WRAPPER -- "wraps" --> MODEL
    MODEL --> API
    WRAPPER --> STORAGE
    STORAGE --> DB
    
    APP -.-> WRAPPER
    WRAPPER -- "forwards calls" --> MODEL
```

**Diagram: Google Client Registration Flow**

The registration process creates a `MemoriGoogleWrapper` that proxies method calls to the original `GenerativeModel` while intercepting conversations for persistence.

**Sources:** [docs/features/Architecture.md:48-57](), [docs/features/LLM.md:1-121]()

---

## Usage Examples

### Synchronous Generation

```python
# After registration and attribution
response = client.generate_content("What is the capital of France?")
print(response.text)
```

The wrapper captures:
- User prompt: "What is the capital of France?"
- Model response: Generated text
- Metadata: Model name, timestamp, attribution

**Sources:** [docs/features/LLM.md:62-82]()

### Chat Conversations

```python
# Multi-turn conversation
chat = client.start_chat()

response1 = chat.send_message("Hello, my name is Alice")
response2 = chat.send_message("What's my name?")
# Memori automatically recalls: "Your name is Alice"
```

Memori tracks the conversation session automatically, enabling context recall across turns.

**Sources:** [README.md:72-100](), [docs/Introduction.md:15-35]()

### Streaming Responses

```python
# Stream tokens as they're generated
response = client.generate_content("Write a story", stream=True)

for chunk in response:
    print(chunk.text, end="")
```

Streaming mode is fully supported - Memori captures the complete response after streaming completes.

**Sources:** [docs/features/LLM.md:5-13](), [README.md:167-175]()

### Multi-Modal Inputs

```python
import PIL.Image

# Load image
image = PIL.Image.open("photo.jpg")

# Generate content with image
response = client.generate_content([
    "Describe this image in detail",
    image
])
```

Memori captures multi-modal prompts, storing both text and references to non-text content.

**Sources:** [docs/features/LLM.md:62-82]()

---

## Conversation Capture Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Wrapper as "MemoriGoogleWrapper"
    participant Model as "genai.GenerativeModel"
    participant API as "Google AI API"
    participant Storage as "Storage Manager"
    participant DB as "Database"
    participant Aug as "Augmentation Service"

    Note over App,Aug: Step 1: User Request
    App->>Wrapper: generate_content("prompt")
    Wrapper->>Storage: Store user message (sync)
    Storage->>DB: INSERT conversation_message
    
    Note over App,Aug: Step 2: LLM Invocation
    Wrapper->>Model: Forward generate_content()
    Model->>API: HTTP request
    API-->>Model: Response stream/data
    Model-->>Wrapper: GenerateContentResponse
    
    Note over App,Aug: Step 3: Response Capture
    Wrapper->>Storage: Store assistant response (sync)
    Storage->>DB: INSERT conversation_message
    Wrapper-->>App: Return response (no latency)
    
    Note over App,Aug: Step 4: Background Processing
    Storage-->>Aug: Trigger augmentation (async)
    Aug->>Aug: Extract facts, preferences
    Aug->>Aug: Generate embeddings
    Aug->>DB: Store entity_fact, embeddings
```

**Diagram: End-to-End Conversation Capture with Google Gemini**

The zero-latency architecture ensures that conversation persistence never blocks the response to the user. Augmentation occurs asynchronously after the response is returned.

**Sources:** [docs/features/Architecture.md:84-148](), [README.md:50-60]()

---

## Attribution and Session Management

### Setting Attribution

Attribution links conversations to specific entities (users) and processes (agents):

```python
mem.attribution(
    entity_id="user_456",      # Who is interacting
    process_id="travel_bot"    # Which agent/application
)

# All subsequent LLM calls use this attribution
response = client.generate_content("Book a flight to Tokyo")
```

Without attribution, Memori cannot create memories. The attribution context must be set before making LLM calls.

**Sources:** [README.md:72-80](), [docs/Introduction.md:48-55]()

### Session Management

Sessions group related conversations:

```python
# Option 1: Automatic session (default)
# Memori creates and manages session automatically
response1 = client.generate_content("Hello")
response2 = client.generate_content("How are you?")
# Both captured in same auto-generated session

# Option 2: Manual session control
mem.new_session()  # Start new session
response3 = client.generate_content("New topic")

# Option 3: Resume specific session
session_id = mem.config.session_id
# ... later ...
mem.set_session(session_id)
response4 = client.generate_content("Continue previous topic")
```

**Sources:** [README.md:82-100](), [docs/Introduction.md:48-55]()

---

## Recall and Context Injection

### Manual Recall

Retrieve stored facts using semantic search:

```python
# After conversations have been augmented
facts = mem.recall("user preferences", limit=5)

for fact in facts:
    print(f"Fact: {fact['text']}")
    print(f"Entity: {fact['entity_id']}")
    print(f"Confidence: {fact['similarity_score']}")
```

The recall API uses vector embeddings for semantic similarity matching.

**Sources:** [docs/Introduction.md:27-34](), [docs/features/Architecture.md:117-132]()

### Automatic Context Injection

On subsequent LLM calls, Memori automatically injects relevant context:

```mermaid
graph LR
    subgraph "First Call - Establish Context"
        C1["generate_content('My favorite color is blue')"]
        S1["Store: entity_fact='Favorite color: blue'"]
        C1 --> S1
    end
    
    subgraph "Second Call - Automatic Recall"
        C2["generate_content('What's my favorite color?')"]
        R["Recall relevant facts<br/>Vector similarity search"]
        I["Inject into system context"]
        M["Model sees: 'User likes blue'"]
        C2 --> R
        R --> I
        I --> M
    end
    
    S1 -.-> R
```

**Diagram: Context Injection Flow for Google Gemini**

The system automatically searches for relevant facts based on the current prompt and injects them into the model's context, enabling personalized responses without manual memory management.

**Sources:** [docs/features/Architecture.md:117-148](), [README.md:152-165]()

---

## Advanced Features

### Asynchronous Operations

For applications requiring concurrent LLM calls:

```python
import asyncio
import google.generativeai as genai

# Create async-compatible client
async_model = genai.GenerativeModel("gemini-2.0-flash-exp")
mem.google.register(async_model)

async def process_batch():
    tasks = [
        async_model.generate_content_async("Query 1"),
        async_model.generate_content_async("Query 2"),
        async_model.generate_content_async("Query 3")
    ]
    results = await asyncio.gather(*tasks)
    return results
```

Memori's wrapper handles both synchronous and asynchronous methods transparently.

**Sources:** [docs/features/LLM.md:5-13](), [README.md:167-175]()

### Safety Settings and Generation Config

Google's safety settings and generation configuration are fully supported:

```python
from google.generativeai.types import HarmCategory, HarmBlockThreshold

client = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    safety_settings={
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    },
    generation_config={
        "temperature": 0.7,
        "top_p": 0.95,
        "max_output_tokens": 1024,
    }
)

mem.google.register(client)
```

All model configuration is preserved and passed through to the underlying Google SDK.

**Sources:** [docs/features/LLM.md:62-82]()

### Function Calling / Tools

Google's function calling capabilities are supported:

```python
# Define function declarations
functions = [
    {
        "name": "get_weather",
        "description": "Get weather for a location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"}
            }
        }
    }
]

client = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    tools=functions
)

mem.google.register(client)

# Function calls are captured in conversation history
response = client.generate_content("What's the weather in Tokyo?")
```

Memori captures both function call requests and their responses as part of the conversation flow.

**Sources:** [docs/features/LLM.md:5-13](), [README.md:167-175]()

---

## Integration with Storage Backends

### Database Configuration

Google integration works with all supported Memori databases:

| Database | Connection Method | Example |
|----------|------------------|---------|
| **SQLite** | SQLAlchemy | `create_engine("sqlite:///gemini.db")` |
| **PostgreSQL** | SQLAlchemy | `create_engine("postgresql+psycopg://...")` |
| **MySQL** | SQLAlchemy | `create_engine("mysql+pymysql://...")` |
| **CockroachDB** | SQLAlchemy | `create_engine("postgresql+psycopg://...")` |
| **MongoDB** | PyMongo | `MongoClient("mongodb://...")` |

All storage backends provide identical functionality - the choice depends on existing infrastructure.

**Sources:** [docs/features/Databases.md:1-139](), [README.md:182-199]()

### Schema Building

Before first use, build the Memori schema:

```python
# Run once during initialization or deployment
mem.config.storage.build()
```

This creates the necessary tables/collections for storing conversations, facts, embeddings, and knowledge graph data.

**Sources:** [docs/features/Databases.md:128-138](), [README.md:113-128]()

---

## Performance Considerations

### Zero-Latency Design

The Google wrapper implements a zero-latency architecture:

1. **Synchronous capture**: Messages written to database immediately (< 10ms overhead)
2. **Immediate return**: Response returned to application without waiting for augmentation
3. **Asynchronous augmentation**: Fact extraction and embedding generation happen in background

This ensures that Memori adds negligible latency to LLM response times.

**Sources:** [README.md:50-60](), [docs/features/Architecture.md:84-148]()

### Connection Pooling

For high-throughput applications, use connection pooling:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://...",
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal).google.register(client)
```

Connection pooling prevents database connection exhaustion under concurrent load.

**Sources:** [docs/features/Databases.md:29-54]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `AttributeError: 'NoneType' has no attribute 'register'` | Attribution not set | Call `mem.attribution()` before registration |
| `google.generativeai.types.generation_types.StopCandidateException` | Safety filters triggered | Adjust safety settings or review content |
| `Database connection timeout` | Connection pool exhausted | Increase pool size or use connection factory |
| `Augmentation not occurring` | API key missing/invalid | Set `MEMORI_API_KEY` environment variable |

### Verification Steps

Verify the integration is working:

```python
# 1. Check attribution is set
print(f"Entity: {mem.config.entity_id}")
print(f"Process: {mem.config.process_id}")

# 2. Make a test call
response = client.generate_content("Test message")

# 3. Verify storage
facts = mem.recall("test", limit=1)
print(f"Facts stored: {len(facts)}")
```

**Sources:** [README.md:113-128](), [docs/features/Architecture.md:150-158]()

---

## Code Reference

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `Memori.google` | Google adapter property | Core Memori class |
| `GoogleAdapter.register()` | Registration method | Google adapter module |
| `MemoriGoogleWrapper` | Wrapper class for `GenerativeModel` | Google wrapper implementation |
| `Storage.store_message()` | Message persistence | Storage manager |
| `Config.attribution()` | Set entity/process context | Configuration manager |

### Supported Methods

The wrapper supports all standard `GenerativeModel` methods:

- `generate_content()` - Synchronous generation
- `generate_content_async()` - Asynchronous generation
- `start_chat()` - Begin conversation session
- `count_tokens()` - Token counting
- `embed_content()` - Generate embeddings

**Sources:** [docs/features/LLM.md:1-121](), [docs/features/Architecture.md:48-57]()

---

## See Also

- [OpenAI Integration](#4.1) - OpenAI GPT models integration
- [Anthropic Integration](#4.2) - Claude models integration  
- [Other LLM Providers](#4.4) - xAI, Bedrock, and other providers
- [Database Setup](#2.4) - Database configuration guide
- [Advanced Augmentation](#7.1) - Memory enhancement details
- [Recall API](#7.2) - Semantic search capabilities

---

# Page: Other LLM Providers

# Other LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



## Purpose and Scope

This page documents Memori's integration with AWS Bedrock and xAI (Grok) LLM providers. For OpenAI integration, see [OpenAI](#4.1). For Anthropic integration, see [Anthropic](#4.2). For Google Gemini integration, see [Google](#4.3). For AI framework integrations (LangChain, Pydantic AI), see [AI Framework Integrations](#6).

Both providers covered here support the full range of interaction modes: synchronous, asynchronous, streamed, and unstreamed. They integrate into the same Attribution and Memory Lifecycle system as all other LLM providers.

**Sources:** [README.md:167-175](), [docs/features/LLM.md:1-13]()

---

## Supported Providers

| Provider | Integration Method | Modes Supported | Key Features |
|----------|-------------------|-----------------|--------------|
| **xAI (Grok)** | Direct SDK wrapper | Sync, Async, Streamed, Unstreamed | Native SDK integration, full mode support |
| **AWS Bedrock** | Via LangChain | Depends on LangChain ChatBedrock | Multi-model access through single interface |

**Sources:** [docs/features/LLM.md:5-13](), [README.md:169-173]()

---

## xAI (Grok) Integration

### Overview

Memori provides a direct SDK wrapper for xAI's Grok models. The integration follows the same pattern as OpenAI and Anthropic, using the `.xai.register()` method to wrap the xAI client. This enables automatic conversation capture, attribution tracking, and memory enhancement without modifying existing xAI API calls.

**Sources:** [docs/features/LLM.md:10](), [README.md:172]()

### Registration Pattern

The xAI integration uses the standard Memori registration pattern:

```python
from memori import Memori
from xai import XAI  # hypothetical xAI SDK client
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup database connection
engine = create_engine("sqlite:///xai_demo.db")
SessionLocal = sessionmaker(bind=engine)

# Initialize xAI client
client = XAI(api_key="your-xai-api-key")

# Register with Memori
mem = Memori(conn=SessionLocal).xai.register(client)
mem.attribution(entity_id="user_123", process_id="grok_assistant")
mem.config.storage.build()

# Use xAI as normal - conversations automatically captured
response = client.chat.completions.create(
    model="grok-1",
    messages=[{"role": "user", "content": "Explain quantum computing"}]
)
```

### Integration Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Memori xAI Wrapper"
        XAI_REG["mem.xai.register(client)"]
        XAI_WRAPPER["XAI Wrapper"]
        INTERCEPT["Method Interception"]
    end
    
    subgraph "xAI SDK"
        XAI_CLIENT["XAI Client"]
        XAI_API["xAI API Endpoint"]
    end
    
    subgraph "Memori Core"
        ATTR["Attribution Context<br/>entity_id, process_id, session_id"]
        STORAGE["Storage Manager"]
    end
    
    subgraph "Storage Layer"
        DB[("Database<br/>Conversation Messages")]
    end
    
    subgraph "Background Processing"
        AUG["Augmentation Manager"]
        ENHANCE["Advanced Augmentation API"]
    end
    
    APP --> XAI_REG
    XAI_REG --> XAI_WRAPPER
    APP --> XAI_WRAPPER
    XAI_WRAPPER --> INTERCEPT
    INTERCEPT --> XAI_CLIENT
    XAI_CLIENT --> XAI_API
    XAI_API --> XAI_CLIENT
    XAI_CLIENT --> INTERCEPT
    INTERCEPT --> ATTR
    ATTR --> STORAGE
    STORAGE --> DB
    STORAGE -.->|async| AUG
    AUG --> ENHANCE
    ENHANCE --> DB
```

**Diagram: xAI Integration Data Flow**

This diagram shows how the xAI wrapper intercepts SDK calls, captures conversations with attribution context, and triggers background augmentation.

**Sources:** [docs/features/Architecture.md:48-56](), [README.md:54-60]()

### Mode Support

The xAI wrapper supports all interaction modes:

| Mode | Description | Usage Pattern |
|------|-------------|---------------|
| **Synchronous** | Blocking calls | `client.chat.completions.create(...)` |
| **Asynchronous** | Non-blocking with async/await | `await async_client.chat.completions.create(...)` |
| **Streaming** | Incremental response tokens | `stream=True` parameter |
| **Unstreamed** | Complete response at once | Default behavior |

All modes automatically capture conversations and trigger background augmentation with zero added latency to the user-facing response.

**Sources:** [README.md:175](), [docs/features/LLM.md:10]()

---

## AWS Bedrock Integration

### Overview

AWS Bedrock provides access to multiple foundation models (Claude, Jurassic, Titan, etc.) through a unified API. Memori integrates with Bedrock through the LangChain framework using `ChatBedrock`, rather than providing a direct SDK wrapper. This approach leverages LangChain's mature Bedrock support while maintaining Memori's memory capabilities.

**Sources:** [docs/features/LLM.md:11](), [README.md:170]()

### Why LangChain Integration?

Bedrock integration uses LangChain's `ChatBedrock` class because:

1. **Multi-Model Support**: Bedrock provides access to multiple model families, and LangChain abstracts these differences
2. **AWS Credential Management**: LangChain handles AWS authentication and session management
3. **Established Pattern**: LangChain's Bedrock integration is well-tested and widely adopted
4. **Framework Consistency**: Users already using LangChain can add Memori with minimal changes

**Sources:** [docs/features/LLM.md:11-12]()

### Registration Pattern

Bedrock registration uses the LangChain integration pathway:

```python
from langchain_aws import ChatBedrock
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup database connection
engine = create_engine("sqlite:///bedrock_demo.db")
SessionLocal = sessionmaker(bind=engine)

# Initialize Bedrock client via LangChain
client = ChatBedrock(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    region_name="us-east-1",
    # AWS credentials configured via environment or AWS config
)

# Register with Memori using LangChain wrapper
mem = Memori(conn=SessionLocal).langchain.register(client)
mem.attribution(entity_id="user_123", process_id="bedrock_assistant")
mem.config.storage.build()

# Use Bedrock via LangChain - conversations automatically captured
response = client.invoke("Explain the AWS Well-Architected Framework")
```

For detailed LangChain integration patterns, see [LangChain](#6.1).

**Sources:** [docs/features/LLM.md:84-101]()

### Multi-Model Support

Bedrock provides access to multiple foundation models through a single interface. Memori captures conversations regardless of which underlying model is used:

| Model Family | Example Model ID | Provider |
|--------------|------------------|----------|
| **Claude** | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Anthropic |
| **Titan** | `amazon.titan-text-express-v1` | Amazon |
| **Jurassic** | `ai21.j2-ultra-v1` | AI21 Labs |
| **Command** | `cohere.command-text-v14` | Cohere |
| **Llama** | `meta.llama2-70b-chat-v1` | Meta |

All models are accessed through the same `ChatBedrock` interface, and Memori transparently captures conversations with attribution and session context.

**Sources:** [docs/features/LLM.md:11]()

### Integration Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Memori LangChain Integration"
        LC_REG["mem.langchain.register(client)"]
        LC_WRAPPER["LangChain Wrapper"]
        HOOKS["LangChain Callback Hooks"]
    end
    
    subgraph "LangChain Framework"
        CHAT_BEDROCK["ChatBedrock"]
        LC_CORE["LangChain Core"]
    end
    
    subgraph "AWS Bedrock"
        BEDROCK_API["AWS Bedrock API"]
        MODEL_CLAUDE["Claude Models"]
        MODEL_TITAN["Titan Models"]
        MODEL_OTHER["Other Foundation Models"]
    end
    
    subgraph "Memori Core"
        ATTR["Attribution Context<br/>entity_id, process_id, session_id"]
        STORAGE["Storage Manager"]
    end
    
    subgraph "Storage Layer"
        DB[("Database<br/>Conversation Messages")]
    end
    
    APP --> LC_REG
    LC_REG --> LC_WRAPPER
    APP --> LC_WRAPPER
    LC_WRAPPER --> HOOKS
    HOOKS --> CHAT_BEDROCK
    CHAT_BEDROCK --> LC_CORE
    LC_CORE --> BEDROCK_API
    BEDROCK_API --> MODEL_CLAUDE
    BEDROCK_API --> MODEL_TITAN
    BEDROCK_API --> MODEL_OTHER
    HOOKS --> ATTR
    ATTR --> STORAGE
    STORAGE --> DB
```

**Diagram: AWS Bedrock Integration via LangChain**

This diagram shows how Memori uses LangChain callback hooks to capture Bedrock conversations across multiple model families.

**Sources:** [docs/features/Architecture.md:48-81]()

---

## Common Integration Patterns

### Attribution Setup

Both xAI and Bedrock integrations require attribution to be set before conversations are captured:

```python
# Required: Set attribution before LLM calls
mem.attribution(
    entity_id="user_123",      # Who is interacting
    process_id="assistant_bot"  # What process/agent is handling it
)

# Optional: Explicit session management
mem.new_session()  # Start a new conversation session
```

Without attribution, Memori cannot create memories. The Attribution System tracks conversations across three dimensions: Entity (who), Process (what), and Session (when). For more details, see [Attribution System](#3.1).

**Sources:** [README.md:72-80](), [docs/Introduction.md:22-23]()

### Session Management

Sessions group related LLM interactions together. Both providers support automatic and manual session management:

```python
# Automatic session management (default)
# Memori creates a new session automatically

# Manual session control
mem.new_session()  # Explicitly start a new session

# Session persistence across interactions
session_id = mem.config.session_id
# ... later ...
mem.set_session(session_id)  # Resume previous session
```

For multi-step agents or long-running processes, manual session management ensures all related interactions are grouped together. See [Session Management](#3.4) for best practices.

**Sources:** [README.md:82-100]()

### Database Configuration

Both integrations use the same database setup pattern:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create database engine
engine = create_engine("postgresql://user:pass@host:5432/memori")
SessionLocal = sessionmaker(bind=engine)

# Initialize Memori with connection factory
mem = Memori(conn=SessionLocal)

# Build schema (run once or during deployment)
mem.config.storage.build()
```

The `config.storage.build()` method creates the necessary tables for conversations, messages, facts, and embeddings. This supports automatic schema migrations when upgrading Memori versions.

**Sources:** [README.md:112-128](), [docs/features/Databases.md:130-138]()

### Zero-Latency Architecture

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Wrapper as "LLM Wrapper<br/>(xAI or LangChain)"
    participant LLM as "LLM Provider<br/>(Grok or Bedrock)"
    participant Storage as "Storage Manager"
    participant DB as "Database"
    participant Aug as "Augmentation Manager"
    
    Note over App,Aug: User-Facing Request (Synchronous)
    App->>Wrapper: "client.chat.completions.create(...)"
    Wrapper->>Storage: "Persist user message"
    Storage->>DB: "INSERT message"
    Wrapper->>LLM: "Forward to LLM API"
    LLM-->>Wrapper: "LLM response"
    Wrapper->>Storage: "Persist response"
    Storage->>DB: "INSERT response"
    Wrapper-->>App: "Return response immediately"
    
    Note over Storage,Aug: Background Processing (Asynchronous)
    Storage-->>Aug: "Trigger augmentation (async)"
    Aug->>Aug: "Extract facts, preferences, skills"
    Aug->>Aug: "Generate embeddings"
    Aug->>DB: "Store enhanced memories"
```

**Diagram: Zero-Latency Conversation Capture**

Both xAI and Bedrock integrations follow this pattern: conversations are persisted synchronously (for reliability) but augmentation happens asynchronously (for performance). Users receive responses without waiting for memory enhancement.

**Sources:** [README.md:52-53](), [docs/features/Architecture.md:82-148]()

---

## Provider-Specific Considerations

### xAI (Grok) Specifics

**API Compatibility**: The xAI SDK follows OpenAI-compatible patterns for chat completions, making the integration straightforward.

**Model Selection**: Grok models are accessed by specifying the model ID in the `create()` call:
```python
response = client.chat.completions.create(
    model="grok-1",  # or newer model versions
    messages=[...]
)
```

**Function Calling**: If xAI supports function calling, Memori captures both the function call requests and responses as part of the conversation context.

**Sources:** [README.md:172](), [docs/features/LLM.md:10]()

### AWS Bedrock Specifics

**AWS Credentials**: Bedrock requires AWS authentication. LangChain's `ChatBedrock` uses standard AWS credential resolution (environment variables, AWS config, IAM roles).

**Region Configuration**: Bedrock models are region-specific. Specify the region when initializing `ChatBedrock`:
```python
client = ChatBedrock(
    model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    region_name="us-east-1"
)
```

**Model Versioning**: Bedrock model IDs include version suffixes (e.g., `v1`, `v2:0`). Memori captures the specific model version used in each conversation.

**Inference Configuration**: Bedrock supports parameters like temperature, max_tokens, etc. These are passed through LangChain and captured in conversation metadata.

**Sources:** [docs/features/LLM.md:11]()

---

## Memory Enhancement and Recall

### Advanced Augmentation

Both xAI and Bedrock conversations are processed through Advanced Augmentation, which extracts structured memories:

| Memory Type | Scope | Example |
|-------------|-------|---------|
| **Facts** | Entity | "User prefers morning meetings" |
| **Preferences** | Entity | "Prefers technical documentation over videos" |
| **Skills** | Process | "Can analyze AWS architecture patterns" |
| **Rules** | Process | "Must include security best practices" |
| **Events** | Entity | "User completed AWS certification" |
| **Attributes** | Process | "Specialized in cloud architecture" |
| **People** | Entity | "Works with team member Sarah" |
| **Relationships** | Entity | "Reports to CTO" |

Augmentation runs asynchronously after conversations are captured, with no impact on response latency. For API key setup and rate limits, see [Advanced Augmentation](#7.1).

**Sources:** [README.md:200-219](), [docs/Introduction.md:9]()

### Recall API

Memories from xAI and Bedrock conversations can be retrieved using semantic search:

```python
# Search for relevant facts across all conversations
facts = mem.recall(
    query="AWS architecture best practices",
    limit=5
)

# Results include attribution context
for fact in facts:
    print(f"Fact: {fact['fact']}")
    print(f"Entity: {fact['entity_id']}")
    print(f"Process: {fact['process_id']}")
    print(f"Session: {fact['session_id']}")
```

The Recall API uses embeddings and vector similarity search to find semantically related memories, regardless of which LLM provider was used in the original conversation. See [Recall API](#7.2) for advanced usage.

**Sources:** [README.md:219](), [docs/Introduction.md:31-33]()

---

## Code Organization

### Provider Registration Methods

The provider-specific registration methods are accessed through the `Memori` class:

```python
# xAI registration
mem = Memori(conn=SessionLocal).xai.register(client)

# Bedrock via LangChain registration
mem = Memori(conn=SessionLocal).langchain.register(client)
```

These methods return the original `Memori` instance with the LLM client registered, allowing for method chaining with attribution and configuration.

**Sources:** [README.md:69](), [README.md:127]()

### Storage Independence

Both xAI and Bedrock integrations are database-agnostic. The same code works with any supported datastore:

```python
# PostgreSQL
engine = create_engine("postgresql://...")

# MySQL
engine = create_engine("mysql+pymysql://...")

# SQLite
engine = create_engine("sqlite:///...")

# MongoDB
def get_db():
    return mongo_client["memori"]
mem = Memori(conn=get_db)
```

For connection method details, see [Connection Methods](#5.5).

**Sources:** [README.md:182-198](), [docs/features/Databases.md:4-23]()

---

## Comparison with Direct SDK Providers

### Integration Approach Matrix

| Provider | Integration Method | Registration | Supports |
|----------|-------------------|--------------|----------|
| **OpenAI** | Direct SDK wrapper | `.openai.register()` | Sync, Async, Streaming, Functions |
| **Anthropic** | Direct SDK wrapper | `.anthropic.register()` | Sync, Async, Streaming |
| **Google** | Direct SDK wrapper | `.google.register()` | Sync, Async, Streaming |
| **xAI** | Direct SDK wrapper | `.xai.register()` | Sync, Async, Streaming |
| **Bedrock** | LangChain framework | `.langchain.register()` | Via LangChain capabilities |

The choice between direct SDK wrappers (xAI) and framework integration (Bedrock) is transparent to users. Both approaches provide the same memory capture, attribution, and recall capabilities.

**Sources:** [docs/features/LLM.md:5-13](), [README.md:167-181]()

---

## Configuration and Environment

### Environment Variables

Both xAI and Bedrock integrations respect Memori's global configuration:

```bash
# Advanced Augmentation API key (optional, increases rate limits)
export MEMORI_API_KEY="your-api-key"

# Enterprise features (if applicable)
export MEMORI_ENTERPRISE="true"
```

Provider-specific credentials (xAI API key, AWS credentials) are managed by the respective SDKs, not by Memori.

**Sources:** [README.md:229-233](), [docs/features/Architecture.md:152-157]()

### Performance Optimization

Both integrations benefit from the setup command:

```bash
python -m memori setup
```

This pre-caches embedding models and other resources, reducing first-run latency. Without this step, the first execution performs setup automatically, causing a one-time delay.

**Sources:** [README.md:102-110]()

---

## Summary

Both xAI (Grok) and AWS Bedrock integrate seamlessly into Memori's memory fabric:

- **xAI** uses a direct SDK wrapper (`.xai.register()`) for native integration with Grok models
- **Bedrock** uses LangChain integration (`.langchain.register()`) for multi-model support across Claude, Titan, and other foundation models
- Both support the full Attribution System (entity, process, session)
- Both trigger background Advanced Augmentation with zero user-facing latency
- Both enable semantic memory recall via the Recall API
- Both are database-agnostic, working with any supported datastore

The integration approach is transparent: register the client, set attribution, and use the LLM normally. Memori handles conversation capture and memory enhancement automatically.

**Sources:** [README.md:167-175](), [docs/features/LLM.md:1-13](), [docs/Introduction.md:36-45]()

---

# Page: Database Integrations

# Database Integrations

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
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



This document covers Memori's database integration capabilities, including supported databases, connection methods, schema management, and configuration patterns. Memori's database-agnostic design allows it to work with your existing database infrastructure without requiring changes to your data layer.

For LLM provider integrations, see [LLM Integrations](#4). For framework integrations like LangChain and Pydantic AI, see [AI Framework Integrations](#6).

**Sources:** [README.md:182-198](), [docs/features/Databases.md:1-139]()

---

## Database Agnostic Architecture

Memori implements a three-layer abstraction system that provides compatibility with virtually any database infrastructure. The architecture separates connection management from storage logic, allowing the same codebase to work across SQL, NoSQL, and distributed databases.

### Storage Layer Architecture

```mermaid
graph TB
    subgraph Application["Application Layer"]
        APP["Your Application Code"]
        MEMORI["Memori(conn=factory)"]
    end
    
    subgraph ConnectionLayer["Connection Abstraction Layer"]
        FACTORY["Connection Factory<br/>Callable returning connection"]
        DBAPI["DB API 2.0<br/>psycopg, pymysql, sqlite3"]
        SQLALCHEMY["SQLAlchemy<br/>sessionmaker"]
        DJANGO["Django ORM<br/>connections"]
        MONGO["MongoDB<br/>get_db callable"]
    end
    
    subgraph StorageManager["Storage Manager"]
        BUILD["config.storage.build()<br/>Schema Creation"]
        PERSIST["Conversation Persistence"]
        RETRIEVE["Memory Retrieval"]
        MIGRATE["Automatic Migrations"]
    end
    
    subgraph Datastores["Database Systems"]
        POSTGRES["PostgreSQL/Neon/Supabase<br/>psycopg driver"]
        COCKROACH["CockroachDB<br/>PostgreSQL protocol"]
        MYSQL["MySQL/MariaDB<br/>pymysql driver"]
        SQLITE["SQLite<br/>sqlite3 driver"]
        MONGODB["MongoDB<br/>pymongo driver"]
        ORACLE["Oracle<br/>cx_Oracle/oracledb"]
    end
    
    APP --> MEMORI
    MEMORI --> FACTORY
    
    FACTORY --> DBAPI
    FACTORY --> SQLALCHEMY
    FACTORY --> DJANGO
    FACTORY --> MONGO
    
    DBAPI --> StorageManager
    SQLALCHEMY --> StorageManager
    DJANGO --> StorageManager
    MONGO --> StorageManager
    
    BUILD --> POSTGRES
    BUILD --> COCKROACH
    BUILD --> MYSQL
    BUILD --> SQLITE
    BUILD --> MONGODB
    BUILD --> ORACLE
    
    PERSIST --> POSTGRES
    PERSIST --> COCKROACH
    PERSIST --> MYSQL
    PERSIST --> SQLITE
    PERSIST --> MONGODB
    PERSIST --> ORACLE
    
    RETRIEVE --> POSTGRES
    RETRIEVE --> COCKROACH
    RETRIEVE --> MYSQL
    RETRIEVE --> SQLITE
    RETRIEVE --> MONGODB
    RETRIEVE --> ORACLE
```

The `conn` parameter passed to `Memori()` accepts a factory callable that returns database connections. This pattern enables connection pooling, lazy initialization, and compatibility with existing database infrastructure. The Storage Manager handles schema creation via `config.storage.build()` and manages all data persistence operations transparently.

**Sources:** [README.md:112-129](), [docs/features/Databases.md:3-10](), [docs/features/Architecture.md:64-73]()

---

## Supported Databases

Memori supports major SQL and NoSQL databases through driver-level and ORM-level integrations:

| Database | Connection Methods | Driver/Library | Notes |
|----------|-------------------|----------------|-------|
| **PostgreSQL** | DB API 2.0, SQLAlchemy, Django | `psycopg`, `psycopg2` | Full support including JSONB |
| **CockroachDB** | DB API 2.0, SQLAlchemy | `psycopg` | Distributed SQL, PostgreSQL-compatible |
| **MySQL** | DB API 2.0, SQLAlchemy, Django | `pymysql`, `MySQLdb` | Full support for MySQL 5.7+ |
| **MariaDB** | DB API 2.0, SQLAlchemy, Django | `pymysql`, `mysqlclient` | MySQL-compatible drivers |
| **SQLite** | DB API 2.0, SQLAlchemy, Django | `sqlite3` (built-in) | Embedded database, zero configuration |
| **MongoDB** | Direct PyMongo | `pymongo` | Document store with native support |
| **Neon** | DB API 2.0, SQLAlchemy | `psycopg` | Serverless PostgreSQL |
| **Supabase** | DB API 2.0, SQLAlchemy | `psycopg` | PostgreSQL with real-time features |
| **Oracle** | DB API 2.0 | `cx_Oracle`, `oracledb` | Enterprise database support |

**Sources:** [README.md:182-198](), [docs/features/Databases.md:11-24]()

---

## Connection Methods

Memori supports three primary connection patterns, each optimized for different use cases:

### Connection Method Comparison

| Method | Description | Use Case | Dependencies |
|--------|-------------|----------|--------------|
| **SQLAlchemy** | ORM with `sessionmaker` | Production apps with connection pooling | `sqlalchemy` |
| **DB API 2.0** | Direct database drivers (PEP 249) | Lightweight, minimal dependencies | Driver only (e.g., `psycopg`) |
| **Django ORM** | Native Django integration | Django applications | `django` |
| **MongoDB Direct** | PyMongo database callable | Document-oriented workflows | `pymongo` |

**Sources:** [README.md:182-186](), [docs/features/Databases.md:3-10]()

### SQLAlchemy Connection Pattern

SQLAlchemy is the recommended method for production applications. The `sessionmaker` pattern provides connection pooling and transaction management:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine with connection pool
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,  # Verify connections before use
    pool_size=10,        # Connection pool size
    max_overflow=20      # Additional connections when pool full
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Pass factory to Memori
mem = Memori(conn=SessionLocal)
```

The `SessionLocal` callable creates new sessions on demand. Memori calls this factory internally whenever it needs a database connection, ensuring proper resource management.

**Sources:** [docs/features/Databases.md:27-38](), [docs/getting-started/Installation.md:12-22]()

### DB API 2.0 Connection Pattern

Direct driver connections provide minimal overhead for lightweight applications:

```python
from memori import Memori
import psycopg

def connection_factory():
    """Returns a new DB API 2.0 connection"""
    return psycopg.connect(
        "postgresql://user:password@host:5432/database"
    )

mem = Memori(conn=connection_factory)
```

This pattern works with any PEP 249-compliant driver including `psycopg`, `pymysql`, `MySQLdb`, `cx_Oracle`, `oracledb`, and `sqlite3`.

**Sources:** [README.md:184](), [docs/features/Databases.md:8]()

### Django ORM Connection Pattern

For Django applications, Memori integrates with Django's native connection management:

```python
from memori import Memori
from django.db import connection

def django_connection_factory():
    """Returns Django database connection"""
    return connection

mem = Memori(conn=django_connection_factory)
```

This leverages Django's built-in connection pooling and middleware integration.

**Sources:** [README.md:185](), [docs/features/Databases.md:9]()

### MongoDB Connection Pattern

MongoDB uses a callable that returns the database object directly:

```python
from memori import Memori
from pymongo import MongoClient

# Create MongoDB client
client = MongoClient("mongodb://host:27017/")

def get_db():
    """Returns MongoDB database object"""
    return client["memori"]

mem = Memori(conn=get_db)
```

Memori stores conversations and memories as MongoDB documents, leveraging BSON for flexible schema evolution.

**Sources:** [docs/features/Databases.md:72-84](), [docs/getting-started/Installation.md:56-68]()

---

## Connection Factory Pattern

The connection factory pattern is central to Memori's database abstraction. Understanding this pattern is essential for proper integration.

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori(conn=factory)"
    participant Factory as "Connection Factory"
    participant Pool as "Connection Pool"
    participant DB as "Database"
    
    App->>Memori: Memori(conn=SessionLocal)
    Note over Memori: Store factory reference
    
    App->>Memori: client.chat.completions.create()
    Memori->>Factory: SessionLocal()
    Factory->>Pool: Get connection from pool
    Pool->>Factory: Return connection
    Factory->>Memori: Return session/connection
    
    Memori->>DB: Store conversation
    DB-->>Memori: Success
    
    Memori->>Pool: Return connection to pool
    Note over Pool: Connection available for reuse
    
    Memori-->>App: Return LLM response
```

The factory is invoked only when Memori needs database access. This lazy initialization pattern ensures efficient resource usage and allows connection pools to manage resources effectively.

**Sources:** [docs/features/Databases.md:102-116]()

### Factory Implementation Examples

**SQLAlchemy Factory:**
```python
# The sessionmaker IS the factory
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)  # Pass the sessionmaker directly
```

**DB API 2.0 Factory:**
```python
# Define a callable that returns connections
def get_connection():
    return psycopg.connect("postgresql://...")

mem = Memori(conn=get_connection)
```

**MongoDB Factory:**
```python
# Return the database object
def get_db():
    return mongo_client["database_name"]

mem = Memori(conn=get_db)
```

The factory pattern abstracts connection management from Memori's core logic, enabling it to work with any database system that can provide a connection via a callable.

**Sources:** [docs/features/Databases.md:104-127]()

---

## Schema Management

Memori automatically manages database schemas through the `config.storage.build()` method. This method creates all necessary tables, indexes, and constraints required for memory storage.

### Schema Building Process

```mermaid
graph LR
    subgraph Initialization["Schema Build Process"]
        BUILD["config.storage.build()"]
        DETECT["Detect Database Type"]
        SCHEMA["Create Schema Objects"]
        MIGRATE["Apply Migrations"]
    end
    
    subgraph Tables["Created Tables"]
        CONVERSATION["memori_conversation"]
        MESSAGE["memori_conversation_message"]
        ENTITY["memori_entity_fact"]
        PROCESS["memori_process_skill"]
        KNOWLEDGE["knowledge_graph"]
        EMBEDDINGS["Vector Embeddings"]
    end
    
    BUILD --> DETECT
    DETECT --> SCHEMA
    SCHEMA --> MIGRATE
    
    MIGRATE --> CONVERSATION
    MIGRATE --> MESSAGE
    MIGRATE --> ENTITY
    MIGRATE --> PROCESS
    MIGRATE --> KNOWLEDGE
    MIGRATE --> EMBEDDINGS
```

**Sources:** [README.md:112-118](), [docs/features/Databases.md:129-139]()

### Schema Build Command

The `build()` method should be executed once during application initialization or as part of CI/CD deployment:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql+psycopg://...")
SessionLocal = sessionmaker(bind=engine)

# Build schema (run once)
Memori(conn=SessionLocal).config.storage.build()

# Then use Memori normally
mem = Memori(conn=SessionLocal)
mem.attribution(entity_id="user_123", process_id="my_agent")
```

The `build()` method is idempotent - it can be called multiple times safely. It detects existing schema and only creates missing objects or applies necessary migrations.

**Sources:** [README.md:114-118](), [docs/features/Databases.md:132-136]()

### Automatic Migrations

Memori includes automatic schema migration capabilities. When you upgrade Memori versions, the next call to `build()` detects schema changes and applies necessary migrations:

```python
# After pip install --upgrade memori
Memori(conn=SessionLocal).config.storage.build()
```

This eliminates manual migration management and ensures schema consistency across Memori versions.

**Sources:** [README.md:60]()

---

## Database-Specific Configurations

Each database system has specific considerations for optimal Memori integration. This section provides detailed setup guidance for each supported database.

For detailed setup instructions for specific databases, see:
- [PostgreSQL and CockroachDB](#5.1)
- [MySQL and MariaDB](#5.2)
- [MongoDB](#5.3)
- [SQLite](#5.4)

For in-depth coverage of connection patterns across different ORM systems, see [Connection Methods](#5.5).

### PostgreSQL Configuration

PostgreSQL provides full-featured support including JSONB columns for flexible data storage. Use `psycopg` (version 3) for best performance:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,      # Test connections before use
    pool_size=10,            # Base connection pool size
    max_overflow=20,         # Additional connections when busy
    pool_recycle=3600,       # Recycle connections after 1 hour
    echo=False               # Set True for SQL debugging
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Connection String Format:**
- `postgresql+psycopg://user:password@host:5432/database`
- `postgresql+psycopg2://user:password@host:5432/database` (older driver)

**Sources:** [docs/features/Databases.md:40-54](), [docs/getting-started/Installation.md:24-38]()

### CockroachDB Configuration

CockroachDB is PostgreSQL-compatible and supports distributed deployments. Use the PostgreSQL connection string format:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# CockroachDB connection string
engine = create_engine(
    "postgresql+psycopg://user:password@cockroach-host:26257/database?sslmode=verify-full",
    pool_pre_ping=True,
    connect_args={
        "application_name": "memori",
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

CockroachDB clusters can be provisioned through the Memori CLI. For CLI-based cluster management, see [CockroachDB Management](#8.2).

**Sources:** [docs/features/Databases.md:86-100](), [docs/getting-started/Installation.md:70-84](), [docs/Infrastructure.md:12-42]()

### MySQL/MariaDB Configuration

MySQL and MariaDB require the `pymysql` driver. Both databases are fully compatible:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={
        "charset": "utf8mb4",
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Connection String Format:**
- `mysql+pymysql://user:password@host:3306/database`
- `mysql+mysqldb://user:password@host:3306/database` (alternative driver)

**Sources:** [docs/features/Databases.md:56-70](), [docs/getting-started/Installation.md:40-54]()

### SQLite Configuration

SQLite requires no external database server and stores data in a single file. Ideal for development, testing, and embedded applications:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# File-based database
engine = create_engine("sqlite:///memori.db")

# Or in-memory database (ephemeral)
# engine = create_engine("sqlite:///:memory:")

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

SQLite is bundled with Python (`sqlite3` module) and requires no additional dependencies when using DB API 2.0 connections.

**Sources:** [docs/features/Databases.md:27-38](), [docs/getting-started/Installation.md:10-22]()

### MongoDB Configuration

MongoDB uses a document-oriented approach. Collections are created automatically when first accessed:

```python
from memori import Memori
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://host:27017/")

# Define database factory
def get_db():
    return client["memori"]

mem = Memori(conn=get_db)
mem.config.storage.build()  # Creates collections and indexes
```

**Connection String Formats:**
- Standard: `mongodb://host:27017/`
- With auth: `mongodb://user:password@host:27017/`
- Replica set: `mongodb://host1:27017,host2:27017/?replicaSet=rs0`
- MongoDB Atlas: `mongodb+srv://user:password@cluster.mongodb.net/`

**Sources:** [docs/features/Databases.md:72-84](), [docs/getting-started/Installation.md:56-68]()

### Oracle Configuration

Oracle databases are supported through DB API 2.0 drivers (`cx_Oracle` or `oracledb`):

```python
from memori import Memori
import oracledb

def oracle_connection_factory():
    return oracledb.connect(
        user="memori_user",
        password="password",
        dsn="host:1521/SERVICE_NAME"
    )

mem = Memori(conn=oracle_connection_factory)
mem.config.storage.build()
```

**Sources:** [README.md:195](), [docs/features/Databases.md:23]()

---

## Connection Examples by Use Case

### Development with SQLite

Fastest setup for local development and testing:

```python
from memori import Memori
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup SQLite
engine = create_engine("sqlite:///dev.db")
Session = sessionmaker(bind=engine)

# Setup Memori
mem = Memori(conn=Session).openai.register(OpenAI())
mem.config.storage.build()
mem.attribution(entity_id="dev_user", process_id="test_agent")

# Use immediately
response = mem.openai.client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources:** [README.md:130-165](), [docs/getting-started/Installation.md:10-22]()

### Production with PostgreSQL

Production setup with connection pooling and error handling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import os

# Production engine with robust settings
engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_pre_ping=True,        # Verify connections are alive
    pool_size=20,              # Larger pool for production
    max_overflow=40,           # Handle traffic spikes
    pool_recycle=1800,         # Recycle connections every 30 min
    echo=False,                # Disable SQL logging in production
)

SessionLocal = sessionmaker(bind=engine)

# Initialize once at application startup
mem = Memori(conn=SessionLocal)
mem.config.storage.build()

# Use throughout application
mem.attribution(entity_id=user_id, process_id="production_agent")
```

**Sources:** [docs/features/Databases.md:40-54]()

### Serverless with Neon

Serverless PostgreSQL with automatic scaling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Neon connection string from environment
engine = create_engine(
    os.environ["NEON_DATABASE_URL"],
    pool_pre_ping=True,
    pool_size=5,               # Smaller pool for serverless
    max_overflow=10,
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

Neon provides serverless PostgreSQL with automatic scaling and branching capabilities. Connection strings follow PostgreSQL format.

**Sources:** [README.md:194](), [docs/features/Databases.md:19]()

### Distributed with CockroachDB

Distributed SQL with multi-region support:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# CockroachDB with TLS
engine = create_engine(
    "postgresql+psycopg://user:password@cluster.cockroachdb.cloud:26257/database?sslmode=verify-full",
    pool_pre_ping=True,
    connect_args={
        "application_name": "memori",
        "options": "-c timezone=utc"
    }
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

**Sources:** [docs/Infrastructure.md:12-26](), [docs/features/Databases.md:86-100]()

### Document Store with MongoDB

Document-oriented storage for flexible schemas:

```python
from memori import Memori
from pymongo import MongoClient

# MongoDB Atlas connection
client = MongoClient(
    "mongodb+srv://user:password@cluster.mongodb.net/",
    maxPoolSize=50,
    minPoolSize=10,
    serverSelectionTimeoutMS=5000,
)

def get_db():
    return client["memori_production"]

mem = Memori(conn=get_db)
mem.config.storage.build()
mem.attribution(entity_id="user_123", process_id="mongo_agent")
```

**Sources:** [docs/features/Databases.md:72-84]()

---

## Summary

Memori's database integration layer provides:

1. **Database Agnostic Design**: Works with SQL, NoSQL, and distributed databases through unified interface
2. **Three Abstraction Layers**: DB API 2.0, SQLAlchemy ORM, Django ORM, and MongoDB direct support
3. **Connection Factory Pattern**: Lazy initialization with proper resource management
4. **Automatic Schema Management**: `config.storage.build()` handles all schema creation and migrations
5. **Production Ready**: Connection pooling, retry logic, and error handling built-in

The factory pattern (`conn` parameter) is the key abstraction that enables this flexibility. By accepting any callable that returns a database connection, Memori integrates seamlessly with existing infrastructure.

**Sources:** [README.md:182-198](), [docs/features/Databases.md:1-139](), [docs/features/Architecture.md:64-73]()

---

# Page: PostgreSQL and CockroachDB

# PostgreSQL and CockroachDB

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
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



This document covers setup and configuration for PostgreSQL and PostgreSQL-compatible databases in Memori, including native PostgreSQL, Neon, Supabase, and CockroachDB. These databases use the `psycopg` driver and support all Memori features including conversation storage, memory augmentation, and vector search.

For MySQL/MariaDB databases, see [MySQL and MariaDB](#5.2). For MongoDB document storage, see [MongoDB](#5.3). For SQLite embedded database, see [SQLite](#5.4). For detailed information about DB API 2.0, SQLAlchemy, and Django ORM connection patterns, see [Connection Methods](#5.5).

**Sources:** [README.md:189-198](), [docs/features/Databases.md:1-24]()

---

## Supported PostgreSQL-Compatible Databases

Memori supports the following PostgreSQL-compatible databases through the `psycopg` driver:

| Database | Type | Use Case | Example Link |
|----------|------|----------|--------------|
| **PostgreSQL** | Relational Database | Self-hosted or managed PostgreSQL instances | [examples/postgres](https://github.com/MemoriLabs/Memori/tree/main/examples/postgres) |
| **CockroachDB** | Distributed SQL | Globally distributed, cloud-native database | [examples/cockroachdb](https://github.com/MemoriLabs/Memori/tree/main/examples/cockroachdb) |
| **Neon** | Serverless PostgreSQL | Serverless Postgres with branching | [examples/neon](https://github.com/MemoriLabs/Memori/tree/main/examples/neon) |
| **Supabase** | Backend-as-a-Service | PostgreSQL with real-time features | PostgreSQL-compatible setup |

All these databases use the PostgreSQL wire protocol and are fully compatible with Memori's schema and features.

**Sources:** [README.md:189-198](), [docs/features/Databases.md:13-21]()

---

## Database Driver and Dependencies

### psycopg Driver Integration

Memori uses `psycopg` (version 3) as the core database adapter for all PostgreSQL-compatible databases:

```python
# From pyproject.toml
dependencies = [
    "psycopg[binary]>=3.1.0",
    # ... other dependencies
]
```

The `psycopg[binary]` package includes pre-compiled C extensions for optimal performance. The `psycopg` driver provides:
- DB API 2.0 compliance for direct connections
- SQLAlchemy dialect support via `postgresql+psycopg://`
- Binary protocol support for efficient data transfer
- Connection pooling compatibility

### Driver Architecture

**Driver Implementation Hierarchy**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Memori Class"]
    end
    
    subgraph "Storage Layer"
        SM["StorageManager"]
        REG["Registry.register_driver"]
    end
    
    subgraph "Driver Implementation"
        DRIVER["Driver Class<br/>postgresql/_driver.py"]
        CONV["Conversation"]
        ENT["Entity"]
        ENTF["EntityFact"]
        KG["KnowledgeGraph"]
        PROC["Process"]
        PROCA["ProcessAttribute"]
        SESS["Session"]
        SCHEMA["Schema"]
    end
    
    subgraph "Connection Adapters"
        SQLADAPT["SQLAdapter"]
        DBAPI["DB API 2.0"]
    end
    
    subgraph "Database"
        PG[("PostgreSQL<br/>CockroachDB<br/>Neon<br/>Supabase")]
    end
    
    APP --> SM
    SM --> REG
    REG -->|"@Registry.register_driver<br/>('postgresql')<br/>('cockroachdb')"| DRIVER
    
    DRIVER --> CONV
    DRIVER --> ENT
    DRIVER --> ENTF
    DRIVER --> KG
    DRIVER --> PROC
    DRIVER --> PROCA
    DRIVER --> SESS
    DRIVER --> SCHEMA
    
    DRIVER --> SQLADAPT
    DRIVER --> DBAPI
    SQLADAPT --> PG
    DBAPI --> PG
```

The `Driver` class at [memori/storage/drivers/postgresql/_driver.py:652-675]() is registered for both `postgresql` and `cockroachdb` dialects, providing unified implementation for all PostgreSQL-compatible databases.

**Sources:** [pyproject.toml:36](), [memori/storage/drivers/postgresql/_driver.py:652-675]()

---

## Default Connection Behavior

When no connection factory is provided, Memori attempts to use CockroachDB by default through the `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable:

```mermaid
graph TD
    INIT["Memori(conn=None)"]
    CHECK{"conn parameter<br/>provided?"}
    ENV_CHECK{"MEMORI_COCKROACHDB_<br/>CONNECTION_STRING<br/>set?"}
    CREATE["Create psycopg.connect<br/>connection factory"]
    ERROR["Raise RuntimeError"]
    SUCCESS["Initialize with<br/>connection factory"]
    
    INIT --> CHECK
    CHECK -->|"No"| ENV_CHECK
    CHECK -->|"Yes"| SUCCESS
    ENV_CHECK -->|"Yes"| CREATE
    ENV_CHECK -->|"No"| ERROR
    CREATE --> SUCCESS
```

**Default Connection Logic**

The `_get_default_connection()` method in the `Memori` class implements this behavior:

```python
# From memori/__init__.py:53-61
def _get_default_connection(self) -> Callable[[], Any]:
    connection_string = os.environ.get("MEMORI_COCKROACHDB_CONNECTION_STRING")
    if connection_string:
        return lambda: psycopg.connect(connection_string)
    
    raise RuntimeError(
        "No connection factory provided. Either pass 'conn' parameter or set "
        "MEMORI_COCKROACHDB_CONNECTION_STRING environment variable."
    )
```

**Sources:** [memori/__init__.py:53-61](), [memori/__init__.py:40-44]()

---

## Connection Methods

PostgreSQL databases can be connected to Memori using three methods:

### Connection Method Overview

```mermaid
graph LR
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Memori Connection Layer"
        MEMORI["Memori(conn=factory)"]
    end
    
    subgraph "Connection Abstractions"
        SQLALCHEMY["SQLAlchemy<br/>sessionmaker"]
        DBAPI["DB API 2.0<br/>psycopg.connect"]
        DJANGO["Django ORM<br/>connection"]
    end
    
    subgraph "Database"
        PG[("PostgreSQL/<br/>CockroachDB/<br/>Neon/Supabase")]
    end
    
    APP --> MEMORI
    MEMORI --> SQLALCHEMY
    MEMORI --> DBAPI
    MEMORI --> DJANGO
    SQLALCHEMY --> PG
    DBAPI --> PG
    DJANGO --> PG
```

**Sources:** [docs/features/Databases.md:3-9](), [README.md:182-186]()

---

## PostgreSQL Setup Examples

### Native PostgreSQL with SQLAlchemy

The recommended approach for production applications using connection pooling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine with connection pool
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,  # Verify connections before use
    pool_size=10,        # Connection pool size
    max_overflow=20      # Additional connections when pool full
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Initialize Memori with session factory
mem = Memori(conn=SessionLocal)
mem.attribution(entity_id="user_123", process_id="my_app")
mem.config.storage.build()
```

The `postgresql+psycopg://` dialect uses psycopg3 for PostgreSQL connections.

**Sources:** [docs/features/Databases.md:40-54](), [docs/getting-started/Installation.md:24-38]()

### PostgreSQL with DB API 2.0 (Direct Driver)

For lightweight applications with minimal dependencies:

```python
from memori import Memori
import psycopg

# Create connection factory using psycopg
def get_connection():
    return psycopg.connect(
        "postgresql://user:password@host:5432/database"
    )

# Initialize Memori with connection factory
mem = Memori(conn=get_connection)
mem.attribution(entity_id="user_123", process_id="my_app")
mem.config.storage.build()
```

The connection factory is called each time Memori needs a database connection.

**Sources:** [README.md:184](), [memori/__init__.py:56]()

### Neon Serverless PostgreSQL

Neon provides serverless PostgreSQL with instant branching and autoscaling:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Neon connection string format
engine = create_engine(
    "postgresql+psycopg://user:password@ep-xyz.us-east-2.aws.neon.tech/database",
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

Neon connection strings follow the standard PostgreSQL format with Neon-specific hostnames.

**Sources:** [README.md:194](), [docs/features/Databases.md:19]()

### Supabase PostgreSQL

Supabase provides managed PostgreSQL with additional features like real-time subscriptions:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Supabase connection string (found in database settings)
engine = create_engine(
    "postgresql+psycopg://postgres:password@db.project.supabase.co:5432/postgres",
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

Supabase uses standard PostgreSQL connections and is fully compatible with Memori.

**Sources:** [README.md:198](), [docs/features/Databases.md:20]()

---

## CockroachDB Setup

CockroachDB is a distributed SQL database that provides PostgreSQL compatibility with global scalability. Memori provides special CLI tools for CockroachDB cluster management.

### CockroachDB with SQLAlchemy

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# CockroachDB uses PostgreSQL protocol
engine = create_engine(
    "postgresql+psycopg://user:password@host:26257/database",
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
mem.config.storage.build()
```

CockroachDB typically uses port 26257 (not PostgreSQL's default 5432) for SQL connections.

**Sources:** [docs/features/Databases.md:86-100](), [docs/getting-started/Installation.md:70-84]()

### CockroachDB Serverless with Environment Variable

Set the `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable to automatically use CockroachDB:

```bash
export MEMORI_COCKROACHDB_CONNECTION_STRING="postgresql://user:password@host:26257/database"
```

```python
from memori import Memori
from openai import OpenAI

# Memori automatically uses MEMORI_COCKROACHDB_CONNECTION_STRING
client = OpenAI()
mem = Memori().openai.register(client)
mem.attribution(entity_id="user_123", process_id="my_app")
mem.config.storage.build()
```

This is the simplest setup method when using CockroachDB.

**Sources:** [memori/__init__.py:54-56]()

---

## CockroachDB CLI Management

Memori provides CLI commands for managing CockroachDB clusters, making it easy to provision, claim, and delete serverless CockroachDB instances.

### CLI Command Structure

```mermaid
graph TD
    CLI["python -m memori"]
    COCKROACH["cockroachdb cluster"]
    START["start"]
    CLAIM["claim"]
    DELETE["delete"]
    
    CLI --> COCKROACH
    COCKROACH --> START
    COCKROACH --> CLAIM
    COCKROACH --> DELETE
    
    START --> START_OUT["• Provision serverless cluster<br/>• Build Memori schema<br/>• Return connection string"]
    CLAIM --> CLAIM_OUT["• Submit email address<br/>• Claim cluster ownership<br/>• 7-day window to claim"]
    DELETE --> DELETE_OUT["• Delete cluster<br/>• Remove all data<br/>• Permanent operation"]
```

**Sources:** [docs/Infrastructure.md:17-41]()

### Starting a CockroachDB Cluster

Provision a new serverless CockroachDB cluster:

```bash
python -m memori cockroachdb cluster start
```

This command:
1. Provisions a serverless CockroachDB cluster
2. Creates the Memori database schema automatically
3. Returns the connection string for immediate use

The cluster is ready to use immediately after provisioning.

**Sources:** [docs/Infrastructure.md:19-25](), [README.md:251-255]()

### Claiming a CockroachDB Cluster

After starting a cluster, you have 7 days to claim it:

```bash
python -m memori cockroachdb cluster claim
```

Claiming requires:
- Email address for ownership verification
- Must be done within 7 days of cluster creation
- Unclaimed clusters are automatically deleted after 7 days

**Sources:** [docs/Infrastructure.md:27-33]()

### Deleting a CockroachDB Cluster

Permanently delete a cluster and all its data:

```bash
python -m memori cockroachdb cluster delete
```

**Warning:** This operation is irreversible and deletes all data in the cluster.

**Sources:** [docs/Infrastructure.md:35-41]()

### CockroachDB Partnership Benefits

The Memori + CockroachDB integration provides:

| Feature | Benefit |
|---------|---------|
| **Distributed SQL** | Data replicated across regions for high availability |
| **Zero Downtime** | Built-in replication and failover |
| **Global Scale** | Deploy and scale from prototype to production |
| **SQL Compatibility** | PostgreSQL wire protocol support |
| **Serverless Option** | Auto-scaling with pay-per-use pricing |

**Sources:** [docs/Infrastructure.md:11-13]()

---

## Transaction Management and Error Handling

### PostgreSQL Transaction Behavior

The PostgreSQL driver implementation defines critical transaction handling characteristics:

```python
# From memori/storage/drivers/postgresql/_driver.py:652-664
@Registry.register_driver("postgresql")
@Registry.register_driver("cockroachdb")
class Driver:
    """PostgreSQL storage driver (also supports CockroachDB).
    
    Attributes:
        migrations: Database schema migrations for PostgreSQL-compatible databases.
        requires_rollback_on_error: PostgreSQL aborts transactions when a query
            fails and requires an explicit ROLLBACK before executing new queries.
    """
    
    migrations = migrations
    requires_rollback_on_error = True
```

The `requires_rollback_on_error = True` attribute indicates that PostgreSQL aborts transactions on query failures, requiring explicit rollback before continuing. This differs from databases like MySQL and SQLite that allow continued execution after errors.

### Transaction Rollback Sequence

**Error Recovery in PostgreSQL**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Driver as "PostgreSQL Driver"
    participant DB as "PostgreSQL Database"
    
    App->>Driver: "execute(query1)"
    Driver->>DB: "BEGIN"
    DB-->>Driver: "Transaction started"
    
    App->>Driver: "execute(query2)"
    Driver->>DB: "INSERT ..."
    DB-->>Driver: "ERROR: constraint violation"
    Note over Driver,DB: "Transaction ABORTED"
    
    App->>Driver: "execute(query3)"
    Driver->>DB: "ROLLBACK"
    Note over Driver,DB: "Required before new queries"
    DB-->>Driver: "Transaction rolled back"
    
    App->>Driver: "execute(query4)"
    Driver->>DB: "BEGIN"
    DB-->>Driver: "New transaction started"
```

### CockroachDB Serializable Isolation

CockroachDB uses `SERIALIZABLE` isolation by default, which can trigger transaction restart errors during concurrent operations:

**Transaction Retry Pattern**

```mermaid
graph TD
    START["Begin Transaction"]
    EXEC["Execute Query"]
    CHECK{"Transaction<br/>Successful?"}
    RESTART{"Restart Error?<br/>40001"}
    RETRY{"Retry Count<br/>< Max?"}
    BACKOFF["Exponential<br/>Backoff Delay"]
    SUCCESS["Commit Transaction"]
    FAIL["Raise Error"]
    
    START --> EXEC
    EXEC --> CHECK
    CHECK -->|"Yes"| SUCCESS
    CHECK -->|"No"| RESTART
    RESTART -->|"Yes"| RETRY
    RESTART -->|"No"| FAIL
    RETRY -->|"Yes"| BACKOFF
    RETRY -->|"No"| FAIL
    BACKOFF --> START
```

Memori automatically retries failed transactions up to 3 times with exponential backoff when encountering CockroachDB's `40001 RESTART TRANSACTION` errors. This is handled transparently in the storage layer.

**Sources:** [memori/storage/drivers/postgresql/_driver.py:652-664](), [docs/troubleshooting.md:290-305]()

## Schema Management

### Schema Building Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "config.storage"
    participant Builder as "SchemaBuilder"
    participant Driver as "Driver.schema"
    participant DB as "PostgreSQL/CockroachDB"
    
    App->>Config: "build()"
    Config->>Builder: "start_build()"
    Builder->>Driver: "schema.version.read()"
    
    alt "Schema exists"
        Driver->>DB: "SELECT num FROM memori_schema_version"
        DB-->>Driver: "current_version"
        Builder->>Builder: "Apply migrations"
    else "No schema"
        Builder->>Driver: "Execute migrations[0..N]"
        Driver->>DB: "CREATE TABLE memori_conversation..."
        Driver->>DB: "CREATE TABLE memori_entity_fact..."
        Driver->>DB: "CREATE INDEX idx_entity_id..."
    end
    
    Builder->>Driver: "schema.version.create(new_version)"
    Driver->>DB: "INSERT INTO memori_schema_version..."
    DB-->>App: "Schema ready"
```

### Building the Schema

Run this command once during deployment or after updating Memori:

```python
from memori import Memori

# Build schema (creates tables, indexes, constraints)
Memori(conn=SessionLocal).config.storage.build()
```

The `build()` method:
- Detects the database adapter automatically via `Registry`
- Reads current schema version from `memori_schema_version` table
- Applies migrations from `memori/storage/migrations/_postgresql.py`
- Creates tables with proper indexes and constraints
- Is idempotent (safe to run multiple times)

### Schema Tables and Implementation

The PostgreSQL driver creates and manages the following tables:

| Table | Driver Class | Purpose | Key Methods |
|-------|--------------|---------|-------------|
| `memori_conversation` | `Conversation` | Conversation grouping | `create()`, `read()`, `update()` |
| `memori_conversation_message` | `ConversationMessage` | Individual messages | `create()` |
| `memori_entity` | `Entity` | Entity records | `create()` |
| `memori_entity_fact` | `EntityFact` | Facts with embeddings | `create()`, `get_embeddings()`, `get_facts_by_ids()` |
| `memori_knowledge_graph` | `KnowledgeGraph` | Semantic triples | `create()` |
| `memori_subject` | (part of KnowledgeGraph) | Triple subjects | Created via `KnowledgeGraph.create()` |
| `memori_predicate` | (part of KnowledgeGraph) | Triple predicates | Created via `KnowledgeGraph.create()` |
| `memori_object` | (part of KnowledgeGraph) | Triple objects | Created via `KnowledgeGraph.create()` |
| `memori_process` | `Process` | Process records | `create()` |
| `memori_process_attribute` | `ProcessAttribute` | Process attributes | `create()` |
| `memori_session` | `Session` | Session tracking | `create()`, `read()` |
| `memori_schema_version` | `SchemaVersion` | Version tracking | `create()`, `read()`, `delete()` |

**Sources:** [memori/storage/drivers/postgresql/_driver.py:31-675](), [docs/features/Databases.md:130-138]()

---

## Connection Factory Patterns

### SQLAlchemy Session Factory Pattern

The most common pattern for production applications:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori

# Create engine once at module level
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True
)

# Create session factory (not sessions yet)
SessionLocal = sessionmaker(bind=engine)

# Pass the factory to Memori (calls SessionLocal() internally)
mem = Memori(conn=SessionLocal)
```

Memori calls `SessionLocal()` each time it needs a database session, ensuring proper connection management.

**Sources:** [docs/features/Databases.md:105-115](), [README.md:137-150]()

### Lambda Connection Factory

For DB API 2.0 connections:

```python
import psycopg
from memori import Memori

# Connection factory as lambda
mem = Memori(conn=lambda: psycopg.connect("postgresql://..."))
```

The lambda is invoked each time Memori needs a connection.

**Sources:** [memori/__init__.py:56]()

### Environment-Based Connection

Using environment variables for configuration:

```python
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori

# Get connection string from environment
DATABASE_URL = os.environ.get("DATABASE_URL")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

mem = Memori(conn=SessionLocal)
```

**Sources:** [README.md:133-150]()

---

## Complete Setup Example

### PostgreSQL Production Setup

```python
import os
from openai import OpenAI
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 1. Create database engine
engine = create_engine(
    os.environ.get("DATABASE_URL"),
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=False  # Set to True for SQL logging
)

# 2. Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

# 3. Initialize Memori
mem = Memori(conn=SessionLocal)

# 4. Set attribution
mem.attribution(
    entity_id="user_123",
    process_id="customer_support_agent"
)

# 5. Build schema (run once per deployment)
mem.config.storage.build()

# 6. Register LLM provider
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
mem.openai.register(client)

# 7. Use normally - conversations automatically captured
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What is CockroachDB?"}]
)
print(response.choices[0].message.content)

# 8. Recall memories
facts = mem.recall("database information", limit=5)
for fact in facts:
    print(f"- {fact['fact']}")
```

**Sources:** [README.md:132-165]()

---

## Query Parameterization and SQL Dialect

### PostgreSQL Parameter Binding

The PostgreSQL driver uses positional parameter placeholders (`%s`) for all queries:

```python
# Example from memori/storage/drivers/postgresql/_driver.py:204-217
def create(self, external_id: str):
    self.conn.execute(
        """
        INSERT INTO memori_entity(
            uuid,
            external_id
        ) VALUES (
            %s,
            %s
        )
        ON CONFLICT DO NOTHING
        """,
        (str(uuid4()), external_id),
    )
```

This differs from SQLite (which uses `?`) and Oracle (which uses `:1`, `:2`). The driver at [memori/storage/drivers/postgresql/_driver.py:1-675]() implements all database operations using this parameterization style.

### SQL Features Used

**PostgreSQL-Specific Constructs**

```mermaid
graph LR
    subgraph "PostgreSQL SQL Features"
        CONFLICT["ON CONFLICT<br/>DO NOTHING<br/>DO UPDATE"]
        UPSERT["UPSERT Pattern<br/>Insert or Update"]
        ARRAY["ANY(array)<br/>Array Operations"]
        EXTRACT["EXTRACT(EPOCH)<br/>Time Functions"]
        COALESCE["COALESCE()<br/>NULL Handling"]
    end
    
    subgraph "Driver Methods"
        CREATE["Entity.create()"]
        FACT["EntityFact.create()"]
        GETFACTS["EntityFact.get_facts_by_ids()"]
        CONV["Conversation.create()"]
    end
    
    CONFLICT --> CREATE
    CONFLICT --> FACT
    UPSERT --> FACT
    ARRAY --> GETFACTS
    EXTRACT --> CONV
    COALESCE --> CONV
```

Key SQL patterns used:
- `ON CONFLICT DO NOTHING` for idempotent inserts [memori/storage/drivers/postgresql/_driver.py:213-216]()
- `ON CONFLICT DO UPDATE` for upsert operations [memori/storage/drivers/postgresql/_driver.py:272-274]()
- `ANY(%s)` for array parameter binding [memori/storage/drivers/postgresql/_driver.py:314-320]()
- `EXTRACT(EPOCH FROM ...)` for timestamp differences [memori/storage/drivers/postgresql/_driver.py:56-60]()

**Sources:** [memori/storage/drivers/postgresql/_driver.py:1-675]()

## Connection String Formats

### PostgreSQL Connection Strings

```bash
# Standard format (psycopg direct)
postgresql://user:password@host:5432/database

# With SSL (recommended for production)
postgresql://user:password@host:5432/database?sslmode=require

# SQLAlchemy format with psycopg3
postgresql+psycopg://user:password@host:5432/database

# Additional parameters
postgresql+psycopg://user:password@host:5432/database?sslmode=require&connect_timeout=10
```

### CockroachDB Connection Strings

```bash
# Serverless CockroachDB (port 26257)
postgresql://user:password@cluster.cockroachlabs.cloud:26257/database?sslmode=require

# Self-hosted CockroachDB
postgresql://user:password@host:26257/database

# With application name for monitoring
postgresql://user:password@host:26257/database?application_name=memori_app
```

### Neon Connection Strings

```bash
# Neon endpoint format with region
postgresql://user:password@ep-xyz.us-east-2.aws.neon.tech/database

# With connection pooler
postgresql://user:password@ep-xyz-pooler.us-east-2.aws.neon.tech/database
```

### Supabase Connection Strings

```bash
# Supabase project format (direct connection)
postgresql://postgres:password@db.project.supabase.co:5432/postgres

# Supabase with IPv6
postgresql://postgres:password@db.project.supabase.co:6543/postgres

# Transaction pooler mode
postgresql://postgres.project:password@aws-0-region.pooler.supabase.com:6543/postgres
```

**Sources:** [docs/features/Databases.md:40-100](), [memori/__init__.py:54-56]()

---

## Best Practices

### Connection Pooling

Always enable connection pooling for production PostgreSQL deployments:

```python
engine = create_engine(
    "postgresql+psycopg://...",
    pool_pre_ping=True,      # Verify connections before use
    pool_size=10,            # Base pool size
    max_overflow=20,         # Additional connections
    pool_recycle=3600,       # Recycle connections after 1 hour
    pool_timeout=30          # Wait up to 30s for connection
)
```

**Sources:** [docs/features/Databases.md:47-50]()

### Schema Management in CI/CD

Automate schema building in deployment pipelines:

```python
# In deployment script or migration
from memori import Memori

# Build/update schema during deployment
Memori(conn=SessionLocal).config.storage.build()
```

The `build()` method is safe to run on every deployment as it only applies necessary changes.

**Sources:** [README.md:114]()

### Environment Variable Security

Store connection strings in environment variables or secret managers:

```bash
# Development
export DATABASE_URL="postgresql://..."

# Production (use secret manager)
# AWS Secrets Manager, HashiCorp Vault, etc.
```

Never commit connection strings to version control.

### SSL/TLS for Production

Always use SSL/TLS for production database connections:

```python
engine = create_engine(
    "postgresql+psycopg://...?sslmode=require",
    connect_args={"sslmode": "require"}
)
```

### Connection Pool Configuration

For PostgreSQL production deployments, configure connection pooling based on workload:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,         # Verify connection health
    pool_size=10,               # Connections in pool
    max_overflow=20,            # Additional connections
    pool_recycle=3600,          # Recycle after 1 hour
    pool_timeout=30,            # Wait timeout
    echo=False                  # Set True for SQL logging
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,           # Manual transaction control
    autoflush=False             # Manual flush control
)
```

The `pool_pre_ping=True` parameter is critical for PostgreSQL as documented in [docs/troubleshooting.md:129-146]() - it prevents stale connection errors by testing connections before use.

**Sources:** [docs/troubleshooting.md:129-146](), [docs/features/Databases.md:47-50]()

### Database Selection Guide

| Scenario | Recommended Database | Reason |
|----------|---------------------|--------|
| **Prototype/Development** | SQLite | Zero setup, embedded |
| **Single Region Production** | PostgreSQL | Mature, feature-rich |
| **Multi-Region Production** | CockroachDB | Distributed, resilient |
| **Serverless Application** | Neon or Supabase | Auto-scaling, managed |
| **Quick Start** | CockroachDB via CLI | Instant provisioning |

**Sources:** [docs/features/Databases.md:13-24](), [docs/Infrastructure.md:11-13]()

---

# Page: MySQL and MariaDB

# MySQL and MariaDB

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
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



## Purpose and Scope

This page covers MySQL and MariaDB database integration with Memori. Both database systems are fully supported through multiple connection methods, providing flexibility in how you configure your memory storage backend. MariaDB is binary-compatible with MySQL, so all instructions apply to both systems interchangeably.

For information about other databases, see [PostgreSQL and CockroachDB](#5.1), [MongoDB](#5.3), or [SQLite](#5.4). For details about connection patterns that apply across all databases, see [Connection Methods](#5.5).

**Sources:** [README.md:183-199](), [docs/features/Databases.md:1-24]()

## Supported Connection Methods

Memori provides three primary methods for connecting to MySQL and MariaDB databases:

| Method | Description | Use Case | Drivers |
|--------|-------------|----------|---------|
| **SQLAlchemy** | Industry-standard ORM with connection pooling | Production applications, managed connections | `pymysql`, `mysqlclient`, `mysql-connector-python` |
| **DB API 2.0** | Direct Python database drivers (PEP 249) | Lightweight deployments, minimal dependencies | `pymysql`, `MySQLdb`, `mysql-connector-python` |
| **Django ORM** | Native Django framework integration | Django applications | Django's database backends |

**Sources:** [docs/features/Databases.md:4-9](), [README.md:184]()

## Connection Flow Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        MEMORI["Memori(conn=factory)"]
    end
    
    subgraph "Connection Registry"
        FACTORY["Connection Factory"]
        STORAGE["Storage Manager"]
    end
    
    subgraph "Database Abstraction"
        SQLALCHEMY["SQLAlchemy<br/>sessionmaker"]
        DBAPI["DB API 2.0<br/>connect()"]
        DJANGO["Django ORM<br/>connections"]
    end
    
    subgraph "MySQL Drivers"
        PYMYSQL["pymysql"]
        MYSQLCLIENT["mysqlclient<br/>(MySQLdb)"]
        CONNECTOR["mysql-connector-python"]
    end
    
    subgraph "MySQL Servers"
        MYSQL["MySQL 5.7+<br/>MySQL 8.0+"]
        MARIADB["MariaDB 10.3+<br/>MariaDB 10.11+"]
    end
    
    APP --> MEMORI
    MEMORI --> FACTORY
    FACTORY --> STORAGE
    
    STORAGE --> SQLALCHEMY
    STORAGE --> DBAPI
    STORAGE --> DJANGO
    
    SQLALCHEMY --> PYMYSQL
    SQLALCHEMY --> MYSQLCLIENT
    SQLALCHEMY --> CONNECTOR
    
    DBAPI --> PYMYSQL
    DBAPI --> MYSQLCLIENT
    DBAPI --> CONNECTOR
    
    DJANGO --> MYSQLCLIENT
    
    PYMYSQL --> MYSQL
    PYMYSQL --> MARIADB
    MYSQLCLIENT --> MYSQL
    MYSQLCLIENT --> MARIADB
    CONNECTOR --> MYSQL
    CONNECTOR --> MARIADB
```

**Sources:** [docs/features/Architecture.md:66-72](), [docs/features/Databases.md:4-9]()

## Quick Start Examples

### SQLAlchemy with PyMySQL

The most common and recommended approach for production applications:

```python
from memori import Memori
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine with PyMySQL driver
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    pool_pre_ping=True,      # Verify connections before using
    pool_size=5,              # Connection pool size
    max_overflow=10,          # Allow temporary overflow
    pool_recycle=3600         # Recycle connections hourly
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Initialize Memori with connection factory
mem = Memori(conn=SessionLocal).openai.register(OpenAI())
mem.attribution(entity_id="user_123", process_id="support_agent")

# Build schema (run once during setup)
mem.config.storage.build()
```

**Sources:** [docs/features/Databases.md:56-70](), [docs/getting-started/Installation.md:40-54]()

### DB API 2.0 with PyMySQL

For lightweight applications without ORM overhead:

```python
import pymysql
from memori import Memori
from openai import OpenAI

def connection_factory():
    """Factory function that returns new database connection."""
    return pymysql.connect(
        host='localhost',
        port=3306,
        user='memori_user',
        password='secure_password',
        database='memori_db',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

# Pass factory function to Memori
mem = Memori(conn=connection_factory).openai.register(OpenAI())
mem.attribution(entity_id="user_123", process_id="support_agent")
mem.config.storage.build()
```

**Sources:** [README.md:184](), [docs/features/Databases.md:104-116]()

### SQLAlchemy with MySQLdb (mysqlclient)

For applications requiring the C-based MySQL driver:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Using mysqlclient (MySQLdb) driver
engine = create_engine(
    "mysql+mysqldb://user:password@host:3306/database",
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
```

**Sources:** [docs/features/Databases.md:56-70]()

### Django ORM Integration

For Django projects:

```python
from django.db import connections
from memori import Memori

def django_connection_factory():
    """Return Django's database connection."""
    return connections['default']

mem = Memori(conn=django_connection_factory)
mem.attribution(entity_id="user_123", process_id="django_app")
```

**Sources:** [docs/features/Databases.md:9](), [README.md:185]()

## Connection String Formats

Different drivers use different connection string formats with SQLAlchemy:

| Driver | Connection String Format | Notes |
|--------|-------------------------|-------|
| **pymysql** | `mysql+pymysql://user:password@host:3306/db` | Pure Python, no compilation required |
| **mysqlclient** | `mysql+mysqldb://user:password@host:3306/db` | C extension, faster performance |
| **mysql-connector** | `mysql+mysqlconnector://user:password@host:3306/db` | Oracle's official driver |

### Connection String Components

```mermaid
graph LR
    CONNSTR["mysql+pymysql://user:password@host:3306/database?charset=utf8mb4"]
    
    subgraph "Components"
        DIALECT["Dialect:<br/>mysql"]
        DRIVER["Driver:<br/>pymysql"]
        AUTH["Credentials:<br/>user:password"]
        ENDPOINT["Endpoint:<br/>host:3306"]
        DBNAME["Database:<br/>database"]
        PARAMS["Parameters:<br/>charset=utf8mb4"]
    end
    
    CONNSTR --> DIALECT
    CONNSTR --> DRIVER
    CONNSTR --> AUTH
    CONNSTR --> ENDPOINT
    CONNSTR --> DBNAME
    CONNSTR --> PARAMS
```

**Sources:** [docs/features/Databases.md:56-70]()

## Schema Management

### Building the Schema

Memori automatically creates and manages all necessary tables for MySQL/MariaDB:

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("mysql+pymysql://user:password@host:3306/database")
SessionLocal = sessionmaker(bind=engine)

# Build schema - run once or in CI/CD
Memori(conn=SessionLocal).config.storage.build()
```

This creates the following table structure:

| Table Name | Purpose | Key Columns |
|------------|---------|-------------|
| `memori_conversation` | Groups messages into sessions | `session_id`, `entity_id`, `process_id` |
| `memori_conversation_message` | Stores individual messages | `conversation_id`, `role`, `content` |
| `memori_entity_fact` | Entity-scoped facts | `entity_id`, `fact`, `embedding` |
| `memori_entity_preference` | User preferences | `entity_id`, `preference`, `embedding` |
| `memori_entity_event` | Important events | `entity_id`, `event`, `embedding` |
| `memori_entity_people` | Relationships | `entity_id`, `person`, `embedding` |
| `memori_process_skill` | Process capabilities | `process_id`, `skill`, `embedding` |
| `memori_process_rule` | Process constraints | `process_id`, `rule`, `embedding` |
| `memori_process_attribute` | Process characteristics | `process_id`, `attribute`, `embedding` |
| `memori_knowledge_graph` | Semantic triples | `subject`, `predicate`, `object` |

**Sources:** [docs/features/Databases.md:128-139](), [README.md:114-118]()

### Automatic Migrations

Memori handles schema migrations automatically when you update to a new version:

```python
# Simply run build() after updating Memori
mem.config.storage.build()
# Schema changes are applied automatically
```

**Sources:** [README.md:60](), [docs/features/Databases.md:128-139]()

## MySQL-Specific Configuration

### Connection Pooling

For production deployments, configure connection pooling to handle concurrent requests:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    poolclass=QueuePool,
    pool_size=10,              # Maintain 10 connections
    max_overflow=20,           # Allow 20 additional connections
    pool_pre_ping=True,        # Verify connections before use
    pool_recycle=3600,         # Recycle connections after 1 hour
    echo=False                 # Set True for SQL debugging
)

SessionLocal = sessionmaker(bind=engine)
```

**Sources:** [docs/features/Databases.md:56-70]()

### Character Set Configuration

Ensure UTF-8 support for international text and emoji:

```python
# In connection string
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database?charset=utf8mb4"
)

# Or in connect_args
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    connect_args={"charset": "utf8mb4"}
)
```

**Sources:** [docs/features/Databases.md:56-70]()

### MySQL 8.0 Authentication

MySQL 8.0 uses `caching_sha2_password` by default. If using older drivers, you may need to configure authentication:

```sql
-- Create user with compatible authentication
CREATE USER 'memori_user'@'%' IDENTIFIED WITH mysql_native_password BY 'password';
GRANT ALL PRIVILEGES ON memori_db.* TO 'memori_user'@'%';
FLUSH PRIVILEGES;
```

Or configure PyMySQL with SHA256 support:

```python
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    connect_args={
        "auth_plugin_map": {
            "mysql_native_password": "sha256_password"
        }
    }
)
```

**Sources:** [docs/features/Databases.md:56-70]()

## Storage Manager Integration

The following diagram shows how MySQL connections integrate with Memori's storage layer:

```mermaid
graph TB
    subgraph "Memori Core"
        MEMORI_CLASS["Memori Class<br/>memori/core.py"]
        CONFIG["Config Manager<br/>config.py"]
    end
    
    subgraph "Storage Layer"
        STORAGE_MGR["Storage Manager<br/>storage/manager.py"]
        REGISTRY["Connection Registry<br/>storage/registry.py"]
        BUILDER["Schema Builder<br/>storage/builder.py"]
    end
    
    subgraph "Database Adapters"
        SQLALCHEMY_ADAPTER["SQLAlchemy Adapter<br/>storage/adapters/sqlalchemy.py"]
        DBAPI_ADAPTER["DB API 2.0 Adapter<br/>storage/adapters/dbapi.py"]
        DJANGO_ADAPTER["Django Adapter<br/>storage/adapters/django.py"]
    end
    
    subgraph "MySQL Operations"
        INSERT["INSERT Operations<br/>Conversations, Messages"]
        SELECT["SELECT Operations<br/>Recall, Context"]
        UPDATE["UPDATE Operations<br/>Embeddings, Facts"]
        SCHEMA["CREATE TABLE<br/>Schema Management"]
    end
    
    MEMORI_CLASS --> CONFIG
    CONFIG --> STORAGE_MGR
    STORAGE_MGR --> REGISTRY
    REGISTRY --> SQLALCHEMY_ADAPTER
    REGISTRY --> DBAPI_ADAPTER
    REGISTRY --> DJANGO_ADAPTER
    
    STORAGE_MGR --> BUILDER
    BUILDER --> SCHEMA
    
    SQLALCHEMY_ADAPTER --> INSERT
    SQLALCHEMY_ADAPTER --> SELECT
    SQLALCHEMY_ADAPTER --> UPDATE
    
    DBAPI_ADAPTER --> INSERT
    DBAPI_ADAPTER --> SELECT
    DBAPI_ADAPTER --> UPDATE
    
    DJANGO_ADAPTER --> INSERT
    DJANGO_ADAPTER --> SELECT
    DJANGO_ADAPTER --> UPDATE
```

**Sources:** [docs/features/Architecture.md:25-36](), [docs/features/Databases.md:104-127]()

## Driver Comparison

### PyMySQL vs MySQLdb vs mysql-connector-python

| Feature | PyMySQL | MySQLdb (mysqlclient) | mysql-connector-python |
|---------|---------|----------------------|------------------------|
| **Implementation** | Pure Python | C extension | Pure Python |
| **Installation** | `pip install pymysql` | `pip install mysqlclient` | `pip install mysql-connector-python` |
| **Compilation** | Not required | Requires MySQL dev libraries | Not required |
| **Performance** | Good | Excellent | Good |
| **Compatibility** | Python 3.6+ | Python 3.5+ | Python 3.6+ |
| **Async Support** | Limited | No | Yes (with asyncio) |
| **Recommended For** | Development, Docker | Production (Linux) | Oracle ecosystem |

**Sources:** [README.md:184](), [docs/features/Databases.md:56-70]()

## Common Connection Patterns

### Production Pattern with Health Checks

```python
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from memori import Memori

def verify_connection(engine):
    """Verify database connectivity before starting."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

if verify_connection(engine):
    SessionLocal = sessionmaker(bind=engine)
    mem = Memori(conn=SessionLocal)
    mem.config.storage.build()
else:
    raise RuntimeError("Failed to connect to MySQL database")
```

**Sources:** [docs/features/Databases.md:56-70]()

### Environment-Based Configuration

```python
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori

# Read from environment variables
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_USER = os.getenv("MYSQL_USER", "memori")
DB_PASS = os.getenv("MYSQL_PASSWORD", "")
DB_NAME = os.getenv("MYSQL_DATABASE", "memori_db")

connection_string = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(connection_string, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
```

**Sources:** [docs/getting-started/Installation.md:86-116]()

## MariaDB-Specific Considerations

MariaDB is binary-compatible with MySQL, but has some differences:

### Version Compatibility

| MariaDB Version | MySQL Equivalent | Supported |
|----------------|------------------|-----------|
| MariaDB 10.3+ | MySQL 5.7 | ✓ |
| MariaDB 10.5+ | MySQL 8.0 | ✓ |
| MariaDB 10.6+ | MySQL 8.0 | ✓ |
| MariaDB 11.x | MySQL 8.0+ | ✓ |

### Connection

MariaDB uses the same connection strings and drivers as MySQL:

```python
# MariaDB connection (identical to MySQL)
engine = create_engine(
    "mysql+pymysql://user:password@mariadb-host:3306/database",
    pool_pre_ping=True
)
```

**Sources:** [README.md:191](), [docs/features/Databases.md:17-18]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'pymysql'` | Driver not installed | `pip install pymysql` |
| `(2002, "Can't connect to MySQL server")` | Wrong host/port | Verify connection details |
| `(1045, 'Access denied for user')` | Invalid credentials | Check username/password |
| `(1049, "Unknown database")` | Database doesn't exist | Create database first |
| `Lost connection to MySQL server during query` | Connection timeout | Enable `pool_pre_ping=True` |
| `Charset 'utf8' is deprecated` | Old charset | Use `charset=utf8mb4` |

**Sources:** [docs/features/Databases.md:56-70]()

### Debug Mode

Enable SQL query logging to troubleshoot issues:

```python
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    echo=True  # Logs all SQL queries
)
```

**Sources:** [docs/features/Databases.md:56-70]()

## Performance Optimization

### Index Strategy

Memori automatically creates indexes on frequently-queried columns. For large deployments, monitor query performance:

```sql
-- Check slow queries
SHOW FULL PROCESSLIST;

-- Analyze table statistics
ANALYZE TABLE memori_entity_fact;

-- Review index usage
SHOW INDEX FROM memori_entity_fact;
```

### Connection Pool Tuning

For high-throughput applications:

```python
engine = create_engine(
    "mysql+pymysql://user:password@host:3306/database",
    pool_size=20,              # Increase pool size
    max_overflow=30,           # More overflow connections
    pool_timeout=30,           # Wait up to 30s for connection
    pool_recycle=1800,         # Recycle every 30 minutes
    pool_pre_ping=True
)
```

**Sources:** [docs/features/Databases.md:56-70]()

## Related Documentation

- For PostgreSQL setup, see [PostgreSQL and CockroachDB](#5.1)
- For MongoDB setup, see [MongoDB](#5.3)
- For SQLite setup, see [SQLite](#5.4)
- For connection method details, see [Connection Methods](#5.5)
- For schema information, see [Database Setup](#2.4)

**Sources:** [docs/features/Databases.md:1-139]()

---

# Page: MongoDB

# MongoDB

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
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



This page documents MongoDB integration with Memori, covering document-based storage with PyMongo, connection patterns, collection schema, and BSON embedding serialization.

For relational database integrations, see [PostgreSQL and CockroachDB](#5.1), [MySQL and MariaDB](#5.2), and [SQLite](#5.4). For general connection method patterns, see [Connection Methods](#5.5).

## Overview

MongoDB is a document-oriented NoSQL database supported by Memori through the PyMongo driver. Unlike relational databases that use SQL and tables with fixed schemas, MongoDB stores data as flexible JSON-like documents in collections. Memori's MongoDB adapter translates the memory storage model into document structures while maintaining compatibility with the same high-level API used across all database backends.

The MongoDB driver is located at [memori/storage/drivers/mongodb/_driver.py:1-548]() and is registered with the storage registry using the `"mongodb"` dialect identifier.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:526-548]()

## Connection Setup

### Basic Connection Pattern

MongoDB connections use PyMongo's `MongoClient` and pass a callable that returns a database object:

```python
from memori import Memori
from pymongo import MongoClient

client = MongoClient("mongodb://host:27017/")

def get_db():
    return client["memori"]

mem = Memori(conn=get_db)
```

The `get_db` callable is invoked by Memori whenever a database connection is needed. The function must return a PyMongo database object, not a client instance.

**Sources:** [docs/getting-started/installation.md:75-87](), [docs/features/databases.md:73-85]()

### Connection String Format

MongoDB connection strings follow the standard URI format:

```
mongodb://[username:password@]host[:port]/[database][?options]
```

Examples:
- Local: `mongodb://localhost:27017/`
- Authenticated: `mongodb://user:pass@host:27017/?authSource=admin`
- Replica Set: `mongodb://host1:27017,host2:27017,host3:27017/?replicaSet=rs0`

**Sources:** [docker-compose.yml:19](), [docs/troubleshooting.md:109-118]()

### Schema Initialization

After creating a Memori instance, build the schema once to create required collections and indexes:

```python
mem = Memori(conn=get_db)
mem.config.storage.build()
```

This executes MongoDB-specific migrations to create collections with appropriate indexes.

**Sources:** [docs/troubleshooting.md:160-183](), [docs/features/databases.md:148-158]()

## Architecture

### Storage Layer Integration

```mermaid
graph TB
    subgraph "Application"
        App["Application Code"]
        MemoriCore["Memori Class"]
    end
    
    subgraph "Storage Abstraction"
        StorageMgr["StorageManager"]
        Registry["Storage Registry"]
        MongoAdapter["MongoAdapter"]
    end
    
    subgraph "MongoDB Driver"
        Driver["Driver<br/>@Registry.register_driver('mongodb')"]
        Conversation["Conversation"]
        Entity["Entity"]
        EntityFact["EntityFact"]
        Process["Process"]
        ProcessAttribute["ProcessAttribute"]
        Session["Session"]
        KnowledgeGraph["KnowledgeGraph"]
        Schema["Schema"]
    end
    
    subgraph "PyMongo Layer"
        Database["PyMongo Database"]
        Collections["Collections<br/>(memori_*)"]
    end
    
    subgraph "MongoDB Server"
        MongoDB[("MongoDB<br/>Document Store")]
    end
    
    App --> MemoriCore
    MemoriCore --> StorageMgr
    StorageMgr --> Registry
    Registry --> MongoAdapter
    MongoAdapter --> Driver
    
    Driver --> Conversation
    Driver --> Entity
    Driver --> EntityFact
    Driver --> Process
    Driver --> ProcessAttribute
    Driver --> Session
    Driver --> KnowledgeGraph
    Driver --> Schema
    
    Conversation --> Database
    Entity --> Database
    EntityFact --> Database
    Process --> Database
    ProcessAttribute --> Database
    Session --> Database
    KnowledgeGraph --> Database
    Schema --> Database
    
    Database --> Collections
    Collections --> MongoDB
```

**Sources:** [memori/storage/drivers/mongodb/_driver.py:526-548](), [memori/storage/drivers/mongodb/_driver.py:1-29]()

### Connection Execution Pattern

MongoDB operations are executed through a connection adapter that translates method calls:

```mermaid
sequenceDiagram
    participant Driver as MongoDB Driver
    participant Adapter as MongoAdapter
    participant DB as PyMongo Database
    participant Mongo as MongoDB Server
    
    Driver->>Adapter: execute("collection_name", "method", args)
    Adapter->>DB: collection["collection_name"]
    DB->>Adapter: Collection object
    Adapter->>DB: collection.method(*args, **kwargs)
    DB->>Mongo: BSON command
    Mongo->>DB: Document result
    DB->>Adapter: Python dict/list
    Adapter->>Driver: Result
```

The `conn.execute()` method at the driver level takes three arguments:
1. Collection name (e.g., `"memori_entity"`)
2. PyMongo method name (e.g., `"find_one"`, `"insert_one"`)
3. Method arguments as positional args
4. Optional keyword arguments

**Sources:** [memori/storage/drivers/mongodb/_driver.py:38-75](), [memori/storage/drivers/mongodb/_driver.py:149-168]()

## Collections Schema

### Core Collections

MongoDB uses the following collections, which correspond to tables in SQL databases:

| Collection Name | Purpose | Key Fields |
|-----------------|---------|------------|
| `memori_conversation` | Groups messages into conversations | `_id`, `uuid`, `session_id`, `summary`, `date_created` |
| `memori_conversation_message` | Individual LLM messages | `_id`, `uuid`, `conversation_id`, `role`, `type`, `content`, `date_created` |
| `memori_entity` | Entities (users, things) | `_id`, `uuid`, `external_id`, `date_created` |
| `memori_entity_fact` | Facts about entities | `_id`, `uuid`, `entity_id`, `content`, `content_embedding`, `num_times`, `date_last_time`, `uniq` |
| `memori_process` | Processes (agents, apps) | `_id`, `uuid`, `external_id`, `date_created` |
| `memori_process_attribute` | Process skills and rules | `_id`, `uuid`, `process_id`, `content`, `num_times`, `date_last_time`, `uniq` |
| `memori_session` | Groups conversations | `_id`, `uuid`, `entity_id`, `process_id`, `date_created` |
| `memori_knowledge_graph` | Semantic triples | `_id`, `uuid`, `entity_id`, `subject_id`, `predicate_id`, `object_id`, `num_times`, `date_last_time` |
| `memori_subject` | Triple subjects | `_id`, `uuid`, `name`, `type`, `uniq`, `date_created` |
| `memori_predicate` | Triple predicates | `_id`, `uuid`, `content`, `uniq`, `date_created` |
| `memori_object` | Triple objects | `_id`, `uuid`, `name`, `type`, `uniq`, `date_created` |
| `memori_schema_version` | Schema version tracking | `num` |

**Sources:** [memori/storage/drivers/mongodb/_driver.py:32-548]()

### Document Structure Example

#### Entity Fact Document

```json
{
  "_id": ObjectId("..."),
  "uuid": "550e8400-e29b-41d4-a716-446655440000",
  "entity_id": ObjectId("..."),
  "content": "User prefers dark mode",
  "content_embedding": [0.123, -0.456, ...],
  "num_times": 3,
  "date_last_time": ISODate("2024-01-15T10:30:00Z"),
  "uniq": "hash_of_content",
  "date_created": ISODate("2024-01-01T08:00:00Z"),
  "date_updated": null
}
```

MongoDB uses `_id` as the primary key field (auto-generated `ObjectId` unless specified). The driver classes convert between MongoDB's `_id` and the generic `id` field name used in the base storage interface.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:207-221](), [memori/storage/drivers/mongodb/_driver.py:171-222]()

## Embedding Storage

### BSON Format

MongoDB stores embeddings as native BSON arrays. The `format_embedding_for_db()` function converts numpy arrays or Python lists to BSON-compatible format:

```python
from memori.embeddings import format_embedding_for_db

embedding = [0.123, -0.456, 0.789, ...]
embedding_formatted = format_embedding_for_db(embedding, "mongodb")
```

The MongoDB driver stores embeddings directly as arrays without serialization:

```python
embedding_formatted = format_embedding_for_db(embedding, "mongodb")
# Returns: [0.123, -0.456, 0.789, ...] as BSON array

# Stored in document as:
{
  "content_embedding": [0.123, -0.456, 0.789, ...]
}
```

This differs from SQL databases which may store embeddings as JSON strings or binary data.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:179-185](), [memori/storage/drivers/mongodb/_driver.py:224-258]()

### Embedding Retrieval

When retrieving embeddings for semantic search, the driver queries and sorts:

```python
def get_embeddings(self, entity_id: int, limit: int = 1000):
    results = self.conn.execute(
        "memori_entity_fact",
        "find",
        {"entity_id": entity_id},
        {"_id": 1, "content_embedding": 1},
    )
    
    # Sort by recency and frequency
    results = results.sort([
        ("date_last_time", -1),
        ("num_times", -1),
        ("_id", -1)
    ]).limit(limit)
```

The results include both the fact ID and the embedding array for use in FAISS similarity search.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:224-258]()

## Driver Implementation

### Driver Class Structure

```mermaid
classDiagram
    class Driver {
        +migrations
        +requires_rollback_on_error: bool = False
        +conversation: Conversation
        +entity: Entity
        +entity_fact: EntityFact
        +knowledge_graph: KnowledgeGraph
        +process: Process
        +process_attribute: ProcessAttribute
        +schema: Schema
        +session: Session
        +__init__(conn)
    }
    
    class Conversation {
        +message: ConversationMessage
        +messages: ConversationMessages
        +create(session_id, timeout_minutes)
        +update(id, summary)
        +read(id)
        +read_id_by_session_id(session_id)
    }
    
    class EntityFact {
        +create(entity_id, facts, fact_embeddings)
        +get_embeddings(entity_id, limit)
        +get_facts_by_ids(fact_ids)
    }
    
    class KnowledgeGraph {
        +create(entity_id, semantic_triples)
    }
    
    class Session {
        +create(uuid, entity_id, process_id)
        +read(uuid)
    }
    
    Driver --> Conversation
    Driver --> EntityFact
    Driver --> KnowledgeGraph
    Driver --> Session
```

**Sources:** [memori/storage/drivers/mongodb/_driver.py:526-548]()

### Transaction Handling

MongoDB driver sets `requires_rollback_on_error = False`, indicating that MongoDB does not automatically abort transactions on query errors like PostgreSQL does. Each operation completes independently unless explicitly wrapped in a transaction session.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:536-537]()

### Conversation Creation with Timeout

The `Conversation.create()` method implements conversation grouping with timeout logic:

```mermaid
flowchart TD
    Start["create(session_id, timeout_minutes)"]
    Start --> FindExisting["find_one({session_id})"]
    FindExisting --> ExistingCheck{Conversation<br/>exists?}
    
    ExistingCheck -->|No| CreateNew["Generate UUID<br/>insert_one(conversation_doc)"]
    CreateNew --> Return["Return conversation _id"]
    
    ExistingCheck -->|Yes| GetLastMessage["find_one({conversation_id})<br/>sort by date_created DESC"]
    GetLastMessage --> CalcTime["Calculate minutes_elapsed"]
    CalcTime --> TimeoutCheck{minutes_elapsed<br/><= timeout?}
    
    TimeoutCheck -->|Yes| ReturnExisting["Return existing _id"]
    TimeoutCheck -->|No| CreateNew
    
    ReturnExisting --> End
    Return --> End
```

**Sources:** [memori/storage/drivers/mongodb/_driver.py:38-76]()

## Key Differences from SQL Databases

### Document-Based Operations

| Aspect | SQL Databases | MongoDB |
|--------|---------------|---------|
| **Primary Key** | `id` (integer auto-increment) | `_id` (ObjectId) |
| **Upsert** | `ON CONFLICT DO UPDATE` | `$set` with operators |
| **Embedding Storage** | JSON string or binary | Native BSON array |
| **Query Syntax** | SQL with placeholders (`%s`, `?`) | Python dict queries |
| **Transactions** | Implicit per statement | Explicit sessions (optional) |
| **Joins** | Native `JOIN` clauses | Manual lookup or `$lookup` |
| **Schema** | Fixed with migrations | Flexible with validation rules |

### Upsert Pattern Comparison

**PostgreSQL/MySQL:**
```sql
INSERT INTO memori_entity_fact(...)
VALUES (...)
ON CONFLICT (entity_id, uniq) DO UPDATE SET
    num_times = num_times + 1,
    date_last_time = CURRENT_TIMESTAMP
```

**MongoDB:**
```python
existing = self.conn.execute(
    "memori_entity_fact",
    "find_one",
    {"entity_id": entity_id, "uniq": uniq}
)

if existing:
    self.conn.execute(
        "memori_entity_fact",
        "update_one",
        {"_id": existing["_id"]},
        {
            "$inc": {"num_times": 1},
            "$set": {"date_last_time": datetime.now(timezone.utc)}
        }
    )
else:
    self.conn.execute(
        "memori_entity_fact",
        "insert_one",
        fact_doc
    )
```

MongoDB requires explicit check-then-insert/update logic rather than atomic upsert syntax.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:188-221](), [memori/storage/drivers/postgresql/_driver.py:253-283]()

### ID Field Handling

MongoDB uses `_id` as the primary key, while SQL databases use `id`. The driver converts between these representations:

```python
def read(self, id: int) -> dict | None:
    result = self.conn.execute(
        "memori_conversation",
        "find_one",
        {"_id": id},
    )
    
    if result is None:
        return None
    
    # Convert MongoDB result to dict, excluding _id or converting it to id
    conversation = dict(result)
    if "_id" in conversation:
        conversation["id"] = conversation.pop("_id")
    
    return conversation
```

**Sources:** [memori/storage/drivers/mongodb/_driver.py:91-106]()

### Query Result Iteration

MongoDB cursors support chaining but require different patterns than SQL:

```python
# With limit support
results = self.conn.execute(
    "memori_entity_fact",
    "find",
    {"entity_id": entity_id},
    {"_id": 1, "content_embedding": 1},
)

if hasattr(results, "limit"):
    results = results.sort([
        ("date_last_time", -1),
        ("num_times", -1),
        ("_id", -1)
    ]).limit(limit)
    iterable = results
else:
    # Fallback for materialized results
    materialized = list(results)
    iterable = sorted(materialized, key=lambda doc: (...))[:limit]
```

The driver handles both cursor-based and materialized result types.

**Sources:** [memori/storage/drivers/mongodb/_driver.py:233-251]()

## Production Considerations

### Connection Pooling

PyMongo's `MongoClient` automatically manages connection pooling. Configure pool size and timeout:

```python
from pymongo import MongoClient

client = MongoClient(
    "mongodb://host:27017/",
    maxPoolSize=50,
    minPoolSize=10,
    maxIdleTimeMS=45000,
    serverSelectionTimeoutMS=5000
)
```

### Replica Sets

For high availability, use replica sets in the connection string:

```python
client = MongoClient(
    "mongodb://host1:27017,host2:27017,host3:27017/"
    "?replicaSet=rs0&readPreference=primaryPreferred"
)
```

### Indexes

MongoDB automatically creates indexes on `_id` fields. The migrations create additional indexes for:
- `session_id` on `memori_conversation`
- `conversation_id` on `memori_conversation_message`
- `entity_id` and `uniq` composite on `memori_entity_fact`
- `external_id` on `memori_entity` and `memori_process`

**Sources:** [memori/storage/drivers/mongodb/_driver.py:526-548]()

### Memory Considerations

Unlike SQL databases with fixed row sizes, MongoDB documents can grow dynamically. Large embedding arrays (768-dimensional vectors) consume approximately 6KB per document. Monitor collection sizes and consider using MongoDB's compression.

---

**Related Pages:**
- [PostgreSQL and CockroachDB](#5.1) - Relational database integration with psycopg
- [MySQL and MariaDB](#5.2) - MySQL-compatible databases with pymysql
- [SQLite](#5.4) - Lightweight embedded database
- [Connection Methods](#5.5) - DB API 2.0, SQLAlchemy, Django ORM patterns

---

# Page: SQLite

# SQLite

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
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



SQLite is a lightweight, file-based relational database supported by Memori for development, testing, and prototyping. This page covers SQLite-specific connection patterns, driver implementation, and considerations for when to use SQLite versus production databases.

For production database setups, see [PostgreSQL and CockroachDB](#5.1) or [MySQL and MariaDB](#5.2). For understanding connection abstraction patterns, see [Connection Methods](#5.5).

## Purpose and Use Cases

SQLite is ideal for:
- **Development and Testing**: Quick local setup without external dependencies
- **Prototyping**: Rapid experimentation with Memori features
- **Single-User Applications**: Command-line scripts or local tools
- **CI/CD Pipelines**: Automated testing environments

SQLite is **not recommended** for:
- **Production Applications**: Limited concurrency and no network access
- **Multi-User Systems**: No client-server architecture
- **High-Write Workloads**: Single-writer limitation

Sources: [docs/getting-started/quickstart.md:1-117](), [docs/troubleshooting.md:584-586]()

## Connection Setup

### Basic Connection Pattern

```python
import sqlite3
from memori import Memori

def get_sqlite_connection():
    return sqlite3.connect("memori.db")

mem = Memori(conn=get_sqlite_connection)
```

The connection factory pattern allows Memori to create new connections as needed. Each call to `get_sqlite_connection()` returns a new `sqlite3.Connection` object.

Sources: [docs/getting-started/quickstart.md:51-57](), [docs/troubleshooting.md:62-70]()

### Connection String Formats

SQLite supports multiple path formats:

```python
# Relative path (creates file in current directory)
sqlite3.connect("memori.db")

# Absolute path
sqlite3.connect("/absolute/path/to/memori.db")

# In-memory database (not persistent)
sqlite3.connect(":memory:")
```

Sources: [docs/troubleshooting.md:104-107]()

### Complete Initialization Example

```python
import os
import sqlite3
from memori import Memori
from openai import OpenAI

# 1. Define connection factory
def get_sqlite_connection():
    return sqlite3.connect("memori.db")

# 2. Initialize LLM client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 3. Initialize Memori and register LLM
mem = Memori(conn=get_sqlite_connection).llm.register(client)

# 4. Set attribution
mem.attribution(entity_id="user-123", process_id="my-app")

# 5. Build schema (first run only)
mem.config.storage.build()
```

Sources: [docs/getting-started/quickstart.md:44-59](), [docs/troubleshooting.md:633-660]()

## Driver Architecture

```mermaid
graph TB
    subgraph Application["Application Layer"]
        App["Application Code"]
        ConnFactory["Connection Factory<br/>get_sqlite_connection()"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        Registry["Storage Registry"]
        Adapter["SQL Adapter"]
    end
    
    subgraph SQLiteDriver["SQLite Driver<br/>memori/storage/drivers/sqlite/_driver.py"]
        Driver["Driver Class<br/>@Registry.register_driver('sqlite')"]
        Conv["Conversation"]
        ConvMsg["ConversationMessage"]
        Entity["Entity"]
        EntityFact["EntityFact"]
        KG["KnowledgeGraph"]
        Process["Process"]
        ProcessAttr["ProcessAttribute"]
        Session["Session"]
        Schema["Schema"]
    end
    
    subgraph Database["SQLite Database"]
        DB[("memori.db<br/>Single File")]
    end
    
    App --> ConnFactory
    ConnFactory --> Registry
    Registry --> Adapter
    Adapter --> Driver
    
    Driver --> Conv
    Driver --> ConvMsg
    Driver --> Entity
    Driver --> EntityFact
    Driver --> KG
    Driver --> Process
    Driver --> ProcessAttr
    Driver --> Session
    Driver --> Schema
    
    Conv --> DB
    ConvMsg --> DB
    Entity --> DB
    EntityFact --> DB
    KG --> DB
    Process --> DB
    ProcessAttr --> DB
    Session --> DB
    Schema --> DB
```

Sources: [memori/storage/drivers/sqlite/_driver.py:605-627]()

### Driver Class Registration

The SQLite driver is registered with the storage registry using a decorator:

```python
@Registry.register_driver("sqlite")
class Driver:
    """SQLite storage driver.
    
    Attributes:
        migrations: Database schema migrations for SQLite.
        requires_rollback_on_error: SQLite does not abort transactions on query
            errors, so no rollback is needed to continue executing queries.
    """
    
    migrations = migrations
    requires_rollback_on_error = False
```

Sources: [memori/storage/drivers/sqlite/_driver.py:605-616]()

### Key Driver Properties

| Property | Value | Meaning |
|----------|-------|---------|
| `requires_rollback_on_error` | `False` | SQLite does not abort transactions on query errors |
| `migrations` | `migrations` | Schema migration definitions |

Unlike PostgreSQL/CockroachDB which require explicit `ROLLBACK` after query errors, SQLite allows continued query execution within a transaction after an error occurs.

Sources: [memori/storage/drivers/sqlite/_driver.py:610-616]()

## Query Patterns and Syntax

### Parameterized Queries

SQLite uses `?` placeholders for parameterized queries (DB API 2.0 standard), unlike PostgreSQL which uses `%s`:

```python
# SQLite style
self.conn.execute(
    """
    INSERT INTO memori_entity(uuid, external_id)
    VALUES (?, ?)
    """,
    (str(uuid4()), external_id)
)
```

Sources: [memori/storage/drivers/sqlite/_driver.py:204-215]()

### Conflict Resolution

SQLite provides `INSERT OR IGNORE` and `ON CONFLICT` clauses for handling duplicates:

```python
# Insert or ignore duplicate
self.conn.execute(
    """
    INSERT OR IGNORE INTO memori_conversation(uuid, session_id)
    VALUES (?, ?)
    """,
    (uuid, session_id)
)

# Insert or update on conflict
self.conn.execute(
    """
    INSERT INTO memori_entity_fact(
        uuid, entity_id, content, content_embedding,
        num_times, date_last_time, uniq
    ) VALUES (?, ?, ?, ?, ?, datetime('now'), ?)
    ON CONFLICT(entity_id, uniq) DO UPDATE SET
        num_times = num_times + 1,
        date_last_time = datetime('now')
    """,
    (str(uuid4()), entity_id, fact, embedding_formatted, 1, uniq)
)
```

Sources: [memori/storage/drivers/sqlite/_driver.py:66-78](), [memori/storage/drivers/sqlite/_driver.py:250-281]()

### Date and Time Functions

SQLite uses specific functions for date/time operations:

```python
# Current timestamp
datetime('now')

# Calculate time difference in minutes
SELECT (julianday('now') - julianday(?)) * 24 * 60 as minutes_since_activity
```

Sources: [memori/storage/drivers/sqlite/_driver.py:56-60](), [memori/storage/drivers/sqlite/_driver.py:266]()

## Storage Classes

```mermaid
graph TB
    subgraph DriverClasses["Driver Classes<br/>memori/storage/drivers/sqlite/_driver.py"]
        Driver["Driver<br/>Line 606"]
        
        Conversation["Conversation<br/>Line 31-148<br/>create(), update(), read()"]
        ConversationMessage["ConversationMessage<br/>Line 150-176<br/>create()"]
        ConversationMessages["ConversationMessages<br/>Line 178-200<br/>read()"]
        
        Entity["Entity<br/>Line 202-231<br/>create()"]
        EntityFact["EntityFact<br/>Line 233-319<br/>create(), get_embeddings(), get_facts_by_ids()"]
        
        KnowledgeGraph["KnowledgeGraph<br/>Line 321-451<br/>create() with triples"]
        
        Process["Process<br/>Line 453-482<br/>create()"]
        ProcessAttribute["ProcessAttribute<br/>Line 484-513<br/>create()"]
        
        Session["Session<br/>Line 515-563<br/>create(), read()"]
        Schema["Schema<br/>Line 565-569"]
        SchemaVersion["SchemaVersion<br/>Line 571-603<br/>create(), delete(), read()"]
    end
    
    Driver --> Conversation
    Driver --> Entity
    Driver --> EntityFact
    Driver --> KnowledgeGraph
    Driver --> Process
    Driver --> ProcessAttribute
    Driver --> Session
    Driver --> Schema
    
    Conversation --> ConversationMessage
    Conversation --> ConversationMessages
    Schema --> SchemaVersion
```

Sources: [memori/storage/drivers/sqlite/_driver.py:31-627]()

### Conversation Management

The `Conversation` class handles conversation lifecycle with timeout-based grouping:

```python
def create(self, session_id, timeout_minutes: int):
    # Check for existing conversation
    existing = self.conn.execute(
        """
        SELECT c.id,
               COALESCE(MAX(m.date_created), c.date_created) as last_activity
          FROM memori_conversation c
          LEFT JOIN memori_conversation_message m ON m.conversation_id = c.id
         WHERE c.session_id = ?
         GROUP BY c.id, c.date_created
        """,
        (session_id,)
    ).mappings().fetchone()
    
    if existing:
        # Calculate time since last activity
        result = self.conn.execute(
            """
            SELECT (julianday('now') - julianday(?)) * 24 * 60 
                   as minutes_since_activity
            """,
            (existing["last_activity"],)
        ).fetchone()
        
        if result[0] <= timeout_minutes:
            return existing["id"]  # Reuse existing conversation
    
    # Create new conversation if timeout exceeded or no existing
```

Sources: [memori/storage/drivers/sqlite/_driver.py:37-64]()

### Entity Facts with Embeddings

The `EntityFact` class manages fact storage and embedding retrieval:

```python
def get_embeddings(self, entity_id: int, limit: int = 1000):
    return (
        self.conn.execute(
            """
            SELECT id, content_embedding
              FROM memori_entity_fact
             WHERE entity_id = ?
             ORDER BY date_last_time DESC,
                      num_times DESC,
                      id DESC
             LIMIT ?
            """,
            (entity_id, limit)
        )
        .mappings()
        .fetchall()
    )
```

Embeddings are stored as JSON and ordered by recency and frequency for semantic search.

Sources: [memori/storage/drivers/sqlite/_driver.py:287-304]()

### Knowledge Graph Triples

The `KnowledgeGraph` class creates semantic triples (subject-predicate-object):

```python
def create(self, entity_id: int, semantic_triples: list):
    for semantic_triple in semantic_triples:
        # Insert or get subject
        subject_uniq = generate_uniq([
            semantic_triple.subject_name,
            semantic_triple.subject_type
        ])
        
        self.conn.execute(
            """
            INSERT OR IGNORE INTO memori_subject(uuid, name, type, uniq)
            VALUES (?, ?, ?, ?)
            """,
            (str(uuid4()), semantic_triple.subject_name,
             semantic_triple.subject_type, subject_uniq)
        )
        self.conn.commit()
        
        # Similar for predicate and object...
        
        # Link them in knowledge graph
        self.conn.execute(
            """
            INSERT INTO memori_knowledge_graph(
                uuid, entity_id, subject_id, predicate_id, object_id,
                num_times, date_last_time
            ) VALUES (?, ?, ?, ?, ?, 1, datetime('now'))
            ON CONFLICT(entity_id, subject_id, predicate_id, object_id)
            DO UPDATE SET
                num_times = num_times + 1,
                date_last_time = datetime('now')
            """,
            (str(uuid4()), entity_id, subject_id, predicate_id, object_id)
        )
```

Sources: [memori/storage/drivers/sqlite/_driver.py:322-449]()

## Database Schema

```mermaid
graph TB
    subgraph CoreTables["Core Attribution Tables"]
        Entity["memori_entity<br/>id, uuid, external_id"]
        Process["memori_process<br/>id, uuid, external_id"]
        Session["memori_session<br/>id, uuid, entity_id, process_id"]
    end
    
    subgraph ConversationTables["Conversation Tables"]
        Conversation["memori_conversation<br/>id, uuid, session_id, summary"]
        Message["memori_conversation_message<br/>id, uuid, conversation_id, role, content"]
    end
    
    subgraph MemoryTables["Memory Tables"]
        EntityFact["memori_entity_fact<br/>id, entity_id, content, content_embedding, num_times"]
        ProcessAttr["memori_process_attribute<br/>id, process_id, content, num_times"]
    end
    
    subgraph KnowledgeGraphTables["Knowledge Graph Tables"]
        Subject["memori_subject<br/>id, uuid, name, type, uniq"]
        Predicate["memori_predicate<br/>id, uuid, content, uniq"]
        Object["memori_object<br/>id, uuid, name, type, uniq"]
        KG["memori_knowledge_graph<br/>id, entity_id, subject_id, predicate_id, object_id"]
    end
    
    Session --> Entity
    Session --> Process
    Conversation --> Session
    Message --> Conversation
    EntityFact --> Entity
    ProcessAttr --> Process
    KG --> Entity
    KG --> Subject
    KG --> Predicate
    KG --> Object
```

Sources: [memori/storage/drivers/sqlite/_driver.py:31-627]()

### Schema Initialization

Initialize the schema using `config.storage.build()`:

```python
mem = Memori(conn=get_sqlite_connection)
mem.config.storage.build()  # Creates all tables
```

This command should be run:
- Once on initial setup
- After upgrading Memori versions
- In CI/CD pipelines before tests

Sources: [docs/getting-started/basic-usage.md:23-25](), [docs/troubleshooting.md:160-171]()

### Checking Stored Data

Query the SQLite database directly using the `sqlite3` command-line tool:

```bash
# View conversation messages
echo "SELECT * FROM memori_conversation_message" | sqlite3 memori.db

# View entity facts
echo "SELECT * FROM memori_entity_fact" | sqlite3 memori.db

# View process attributes
echo "SELECT * FROM memori_process_attribute" | sqlite3 memori.db

# View knowledge graph
echo "SELECT * FROM memori_knowledge_graph" | sqlite3 memori.db
```

Sources: [docs/getting-started/quickstart.md:104-109]()

## Transaction Handling

SQLite in Memori uses automatic transaction management:

```python
# Explicit commit after writes
self.conn.execute("INSERT INTO ...", params)
self.conn.commit()

# No rollback needed after query errors
# (requires_rollback_on_error = False)
```

Unlike PostgreSQL, SQLite does not abort transactions on query errors, so explicit `ROLLBACK` is not required to continue executing queries.

Sources: [memori/storage/drivers/sqlite/_driver.py:78](), [memori/storage/drivers/sqlite/_driver.py:612-613]()

## Embedding Storage Format

SQLite stores embeddings as JSON strings:

```python
from memori.embeddings import format_embedding_for_db

# Convert numpy array to JSON string
embedding_formatted = format_embedding_for_db(embedding, "sqlite")

# Store in database
self.conn.execute(
    """
    INSERT INTO memori_entity_fact(
        content_embedding, ...
    ) VALUES (?, ...)
    """,
    (embedding_formatted, ...)
)
```

The embedding format is database-specific. For SQLite, embeddings are serialized to JSON strings for storage in TEXT columns.

Sources: [memori/storage/drivers/sqlite/_driver.py:239](), [memori/storage/drivers/sqlite/_driver.py:247]()

## Limitations and Considerations

### Concurrency Limitations

SQLite uses file-level locking:
- **Single Writer**: Only one write transaction at a time
- **Multiple Readers**: Concurrent reads allowed during read transactions
- **Write Lock**: Blocks all other transactions (read and write)

This makes SQLite unsuitable for applications with high write concurrency.

### Performance Considerations

| Aspect | SQLite Behavior | Recommendation |
|--------|----------------|----------------|
| Write Throughput | Limited by single-writer constraint | Use PostgreSQL/MySQL for high-write loads |
| Read Performance | Fast for local access | Good for development/testing |
| Database Size | Practical limit ~140TB theoretical | Fine for development databases |
| Connection Pooling | Not needed (in-process) | Connection factory returns new connections |
| Network Access | None (file-based) | Use client-server database for multi-user |

Sources: [docs/troubleshooting.md:584-586]()

### Development to Production Migration

When migrating from SQLite to a production database:

1. **Change Connection String**:
   ```python
   # Development (SQLite)
   def get_conn():
       return sqlite3.connect("memori.db")
   
   # Production (PostgreSQL)
   from sqlalchemy import create_engine
   from sqlalchemy.orm import sessionmaker
   
   engine = create_engine(
       "postgresql+psycopg://user:pass@host:5432/db",
       pool_pre_ping=True
   )
   SessionLocal = sessionmaker(bind=engine)
   ```

2. **Rebuild Schema**: Run `mem.config.storage.build()` on production database

3. **Update Query Placeholders**: Automatic (handled by driver)

4. **Test Thoroughly**: Especially concurrent write operations

Sources: [docs/getting-started/installation.md:11-39]()

## Integration Testing

SQLite is commonly used in integration tests:

```python
import sqlite3
import pytest
from memori import Memori

@pytest.fixture
def mem():
    def get_conn():
        return sqlite3.connect(":memory:")  # In-memory database
    
    m = Memori(conn=get_conn)
    m.config.storage.build()
    m.attribution(entity_id="test-entity", process_id="test-process")
    return m

def test_conversation_storage(mem):
    # Test uses in-memory SQLite database
    # Automatically cleaned up after test
    pass
```

In-memory databases (`:memory:`) provide fast, isolated test environments.

Sources: [docs/troubleshooting.md:590-626]()

## File Management

### Database File Location

The SQLite database file is created in the directory specified:

```python
# Current directory
sqlite3.connect("memori.db")  # Creates ./memori.db

# Specific directory
sqlite3.connect("/path/to/memori.db")
```

### Resetting the Database

To reset and start fresh:

```bash
# Delete the database file
rm memori.db

# Recreate schema
python -c "
from memori import Memori
import sqlite3

def get_conn():
    return sqlite3.connect('memori.db')

mem = Memori(conn=get_conn)
mem.config.storage.build()
"
```

Sources: [docs/troubleshooting.md:617-626]()

## SQLite-Specific SQL Syntax

### Dynamic Placeholder Generation

When building queries with variable numbers of parameters:

```python
def get_facts_by_ids(self, fact_ids: list[int]):
    if not fact_ids:
        return []
    
    # Generate placeholders: "?, ?, ?"
    placeholders = ",".join(["?"] * len(fact_ids))
    
    query = f"""
        SELECT id, content, date_created
          FROM memori_entity_fact
         WHERE id IN ({placeholders})
    """
    
    return self.conn.execute(query, tuple(fact_ids)).mappings().fetchall()
```

The `nosec B608` comment indicates this is a safe SQL injection pattern because only the placeholder count is interpolated, not actual values.

Sources: [memori/storage/drivers/sqlite/_driver.py:306-319]()

### Unique Constraint Handling

SQLite uses `UNIQUE` constraints with `ON CONFLICT` clauses:

```python
# Table definition includes constraint
CREATE UNIQUE INDEX idx_entity_fact_uniq 
ON memori_entity_fact(entity_id, uniq)

# Insert handles conflicts
INSERT INTO memori_entity_fact(...)
VALUES (...)
ON CONFLICT(entity_id, uniq) DO UPDATE SET
    num_times = num_times + 1,
    date_last_time = datetime('now')
```

Sources: [memori/storage/drivers/sqlite/_driver.py:269-271]()

## Comparison with Other Databases

| Feature | SQLite | PostgreSQL | MySQL | MongoDB |
|---------|--------|------------|-------|---------|
| Connection Type | File-based | Client-server | Client-server | Client-server |
| Placeholder Style | `?` | `%s` | `%s` | N/A (documents) |
| Conflict Handling | `INSERT OR IGNORE` | `ON CONFLICT DO NOTHING` | `INSERT IGNORE` | `update_one` with `$set` |
| Transaction Rollback | Not required | Required | Not required | Not required |
| Connection Pooling | Not needed | Recommended | Recommended | Built-in |
| Production Ready | No | Yes | Yes | Yes |

Sources: [memori/storage/drivers/sqlite/_driver.py:605-627](), [memori/storage/drivers/postgresql/_driver.py:652-664](), [memori/storage/drivers/mysql/_driver.py:648-660](), [memori/storage/drivers/mongodb/_driver.py:526-537]()

---

# Page: Connection Methods

# Connection Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document explains the three primary connection methods Memori supports for relational databases: **SQLAlchemy**, **DB API 2.0**, and **Django ORM**, as well as the special case for **MongoDB**. For information about specific database setup (PostgreSQL, MySQL, SQLite, etc.), see [PostgreSQL and CockroachDB](#5.1), [MySQL and MariaDB](#5.2), [MongoDB](#5.3), and [SQLite](#5.4).

## Overview

Memori uses a **connection factory pattern** to remain database-agnostic. Instead of managing database connections directly, you provide a callable that returns a new connection or session when Memori needs one. This approach supports connection pooling, transaction management, and multiple database backends without coupling Memori to any specific ORM or driver.

Sources: [memori/__init__.py:34-61](), [docs/features/Databases.md:3-9]()

---

## Connection Method Comparison

| Method | Interface | Use Case | Example Driver |
|--------|-----------|----------|----------------|
| **SQLAlchemy** | `sessionmaker` callable | Production applications with connection pooling and ORM features | `psycopg`, `pymysql`, `sqlite3` |
| **DB API 2.0** | Direct connection callable (PEP 249) | Lightweight applications, minimal dependencies, maximum performance | `psycopg.connect`, `pymysql.connect`, `sqlite3.connect` |
| **Django ORM** | Django database connection function | Django applications using native ORM | Django's `connection` object |
| **MongoDB** | Database callable | Document store applications | `pymongo.MongoClient` |

Sources: [docs/features/Databases.md:3-9](), [README.md:182-187]()

---

## Connection Factory Pattern

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        FACTORY["Connection Factory<br/>(Callable)"]
    end
    
    subgraph "Memori Core"
        MEMORI["Memori.__init__<br/>(conn=factory)"]
        CONFIG["Config Object"]
        STORAGE["StorageManager.start"]
    end
    
    subgraph "Storage Layer"
        REGISTRY["Connection Registry"]
        ADAPTER["Database Adapter"]
    end
    
    subgraph "Database"
        CONN1["Connection 1"]
        CONN2["Connection 2"]
        CONN3["Connection N"]
    end
    
    APP --> FACTORY
    FACTORY --> MEMORI
    MEMORI --> CONFIG
    CONFIG --> STORAGE
    STORAGE --> REGISTRY
    REGISTRY --> ADAPTER
    
    ADAPTER -.->|"factory() call"| FACTORY
    FACTORY -.->|"returns"| CONN1
    FACTORY -.->|"returns"| CONN2
    FACTORY -.->|"returns"| CONN3
```

**Factory Pattern Flow**

The connection factory is called by Memori's storage layer whenever a new database operation is needed. This enables:

1. **Connection pooling**: The factory can return connections from a pool
2. **Transaction management**: Each operation gets a fresh connection context
3. **Thread safety**: New connections for concurrent operations
4. **Database agnosticism**: The factory abstracts the underlying driver

Sources: [memori/__init__.py:34-44](), [memori/storage/__init__.py]()

---

## SQLAlchemy Connection Method

### Overview

SQLAlchemy is the recommended connection method for production applications. It provides connection pooling, ORM capabilities, and support for all major SQL databases.

### Connection Setup

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori

# Create engine with connection pool
engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True  # Verify connections before use
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Pass sessionmaker (callable) to Memori
mem = Memori(conn=SessionLocal)
```

### How It Works

```mermaid
sequenceDiagram
    participant Memori as "Memori Core"
    participant Registry as "Connection Registry"
    participant SessionFactory as "sessionmaker"
    participant Pool as "Connection Pool"
    participant DB as "Database"
    
    Memori->>Registry: "Request storage operation"
    Registry->>SessionFactory: "SessionLocal()"
    SessionFactory->>Pool: "Get connection from pool"
    Pool->>DB: "Checkout connection"
    DB-->>Pool: "Connection"
    Pool-->>SessionFactory: "Pooled connection"
    SessionFactory-->>Registry: "Session object"
    Registry->>DB: "Execute query"
    DB-->>Registry: "Result"
    Registry->>SessionFactory: "Session.close()"
    SessionFactory->>Pool: "Return to pool"
```

### Key Configuration Options

| Option | Purpose | Recommended Value |
|--------|---------|------------------|
| `pool_size` | Number of persistent connections | 5-20 depending on load |
| `max_overflow` | Additional connections beyond pool_size | 10-50 for burst traffic |
| `pool_pre_ping` | Test connections before use | `True` for reliability |
| `pool_recycle` | Recycle connections after N seconds | 3600 for long-running apps |
| `echo` | Log all SQL statements | `False` in production |

Sources: [docs/features/Databases.md:27-70](), [docs/getting-started/Installation.md:24-38](), [README.md:138-150]()

---

## DB API 2.0 Connection Method

### Overview

DB API 2.0 (PEP 249) provides direct access to Python database drivers without ORM overhead. This method offers maximum performance and minimal dependencies.

### Connection Setup

#### PostgreSQL with psycopg

```python
import psycopg
from memori import Memori

# Connection factory returns new connection
def get_connection():
    return psycopg.connect(
        "postgresql://user:password@host:5432/database"
    )

mem = Memori(conn=get_connection)
```

#### MySQL with pymysql

```python
import pymysql
from memori import Memori

def get_connection():
    return pymysql.connect(
        host='localhost',
        user='user',
        password='password',
        database='memori',
        charset='utf8mb4'
    )

mem = Memori(conn=get_connection)
```

#### SQLite with sqlite3

```python
import sqlite3
from memori import Memori

def get_connection():
    return sqlite3.connect('memori.db')

mem = Memori(conn=get_connection)
```

### PEP 249 Interface

All DB API 2.0 drivers implement the following standard interface:

| Method | Purpose |
|--------|---------|
| `connect()` | Create new database connection |
| `cursor()` | Create cursor for executing queries |
| `execute()` | Execute SQL statement |
| `commit()` | Commit current transaction |
| `rollback()` | Rollback current transaction |
| `close()` | Close connection |

### When to Use DB API 2.0

- **Lightweight deployments**: Minimal dependencies
- **Performance-critical paths**: No ORM overhead
- **Simple schemas**: Direct SQL control
- **Legacy systems**: Integration with existing DB API code

Sources: [README.md:184](), [docs/features/Databases.md:8]()

---

## Django ORM Connection Method

### Overview

For Django applications, Memori integrates with Django's native ORM and database layer. This method uses Django's connection management, middleware, and transaction handling.

### Connection Setup

```python
from django.db import connection
from memori import Memori

# Django manages connection lifecycle
def get_django_connection():
    return connection

mem = Memori(conn=get_django_connection)
```

### Django Integration Flow

```mermaid
graph LR
    subgraph "Django Application"
        VIEW["Django View"]
        MODEL["Django Models"]
    end
    
    subgraph "Memori Layer"
        MEMORI["Memori Instance"]
        WRAPPER["LLM Wrapper"]
    end
    
    subgraph "Django Database Layer"
        CONN["django.db.connection"]
        POOL["Django Connection Pool"]
    end
    
    subgraph "Database"
        DB[("PostgreSQL/MySQL/etc")]
    end
    
    VIEW --> MEMORI
    MEMORI --> WRAPPER
    WRAPPER --> CONN
    MODEL --> CONN
    CONN --> POOL
    POOL --> DB
```

### Django Transaction Handling

Django's transaction management automatically applies to Memori operations:

```python
from django.db import transaction
from memori import Memori
from openai import OpenAI

client = OpenAI()
mem = Memori(conn=get_django_connection).openai.register(client)

# Memori operations participate in Django transaction
with transaction.atomic():
    mem.attribution(entity_id="user_123", process_id="django_app")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello"}]
    )
    # If exception occurs, both Django and Memori operations rollback
```

### Django Settings Integration

Configure database in `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'memori_db',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
        'CONN_MAX_AGE': 600,  # Connection persistence
        'OPTIONS': {
            'connect_timeout': 10,
        }
    }
}
```

Sources: [README.md:185](), [docs/features/Databases.md:9]()

---

## MongoDB Connection Method

### Overview

MongoDB uses a document store model rather than SQL, requiring a different connection pattern. Instead of returning a connection object, the factory returns a database object.

### Connection Setup

```python
from pymongo import MongoClient
from memori import Memori

# Create MongoDB client
client = MongoClient("mongodb://host:27017/")

# Factory returns database, not client
def get_db():
    return client["memori"]

mem = Memori(conn=get_db)
```

### MongoDB Connection Flow

```mermaid
sequenceDiagram
    participant Memori as "Memori Core"
    participant Factory as "get_db() Factory"
    participant Client as "MongoClient"
    participant DB as "MongoDB Database"
    participant Coll as "Collection"
    
    Memori->>Factory: "Request database"
    Factory->>Client: "client['memori']"
    Client-->>Factory: "Database object"
    Factory-->>Memori: "Return database"
    Memori->>DB: "db['collection_name']"
    DB-->>Memori: "Collection object"
    Memori->>Coll: "insert_one/find/update"
    Coll-->>DB: "Document operation"
    DB-->>Memori: "Result"
```

### MongoDB-Specific Considerations

| Aspect | MongoDB Behavior |
|--------|------------------|
| **Schema** | Schemaless - collections created on first write |
| **Transactions** | Supported in replica sets (MongoDB 4.0+) |
| **Connection Pooling** | Automatic in MongoClient |
| **Indexing** | Memori creates indexes for entity_id, process_id, session_id |

### MongoDB Connection Options

```python
from pymongo import MongoClient
from memori import Memori

client = MongoClient(
    "mongodb://host:27017/",
    maxPoolSize=50,          # Connection pool size
    minPoolSize=10,          # Minimum connections
    connectTimeoutMS=5000,   # Connection timeout
    serverSelectionTimeoutMS=5000,
    retryWrites=True         # Automatic retry for write operations
)

def get_db():
    return client["memori"]

mem = Memori(conn=get_db)
```

Sources: [docs/features/Databases.md:72-84](), [docs/getting-started/Installation.md:56-68](), [README.md:192]()

---

## Connection Lifecycle and Management

### Connection Creation Flow

```mermaid
graph TD
    START["Memori.__init__<br/>(conn=factory)"]
    CHECK_NONE{"conn is None?"}
    DEFAULT["Get default from<br/>MEMORI_COCKROACHDB_<br/>CONNECTION_STRING"]
    STORE_FACTORY["Store factory in<br/>config object"]
    STORAGE_START["StorageManager.start<br/>(conn)"]
    ADAPTER_SELECT["Select adapter based on<br/>connection type"]
    REGISTER["Register connection<br/>in ConnectionRegistry"]
    READY["Memori Ready"]
    
    START --> CHECK_NONE
    CHECK_NONE -->|"Yes"| DEFAULT
    CHECK_NONE -->|"No"| STORE_FACTORY
    DEFAULT --> STORE_FACTORY
    STORE_FACTORY --> STORAGE_START
    STORAGE_START --> ADAPTER_SELECT
    ADAPTER_SELECT --> REGISTER
    REGISTER --> READY
```

### Connection Usage Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Wrapper as "LLM Wrapper"
    participant Storage as "StorageManager"
    participant Registry as "ConnectionRegistry"
    participant Factory as "Connection Factory"
    participant Adapter as "Database Adapter"
    participant DB as "Database"
    
    App->>Wrapper: "client.chat.completions.create(...)"
    Wrapper->>Storage: "persist_conversation(...)"
    Storage->>Registry: "get_connection()"
    Registry->>Factory: "factory() call"
    Factory->>DB: "Establish connection"
    DB-->>Factory: "Connection object"
    Factory-->>Registry: "Return connection"
    Registry-->>Storage: "Connection available"
    Storage->>Adapter: "insert_message(conn, ...)"
    Adapter->>DB: "Execute SQL/Document insert"
    DB-->>Adapter: "Success"
    Adapter->>Registry: "close_connection()"
    Registry->>Factory: "Cleanup/return to pool"
    Storage-->>Wrapper: "Persisted"
    Wrapper-->>App: "LLM Response"
```

### Default Connection Behavior

If no connection factory is provided, Memori attempts to use a default CockroachDB connection:

```python
def _get_default_connection(self) -> Callable[[], Any]:
    connection_string = os.environ.get("MEMORI_COCKROACHDB_CONNECTION_STRING")
    if connection_string:
        return lambda: psycopg.connect(connection_string)
    
    raise RuntimeError(
        "No connection factory provided. Either pass 'conn' parameter or set "
        "MEMORI_COCKROACHDB_CONNECTION_STRING environment variable."
    )
```

This fallback enables quick starts without explicit connection configuration.

Sources: [memori/__init__.py:53-61](), [memori/__init__.py:40-44]()

---

## Schema Building and Migrations

### Building Database Schema

Regardless of connection method, you must build the Memori schema once:

```python
from memori import Memori

# Build schema (run once or in CI/CD)
mem = Memori(conn=db_session_factory)
mem.config.storage.build()
```

This creates all necessary tables, indexes, and constraints for:
- Conversations and messages
- Entity facts, preferences, skills, rules
- Process attributes
- Knowledge graph triples
- Vector embeddings

### Automatic Migrations

Memori includes automatic schema migration capabilities. When you update to a new version:

1. The `build()` method detects schema version
2. Applies necessary migrations
3. Updates version tracking

No manual migration scripts required.

Sources: [README.md:114-118](), [docs/features/Databases.md:128-138]()

---

## Best Practices

### 1. Connection Pooling

**Always use connection pooling in production:**

```python
# Good: SQLAlchemy with pool
engine = create_engine(
    "postgresql+psycopg://...",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)

# Avoid: Creating new connection each time
# This bypasses pooling benefits
def bad_factory():
    return create_engine("postgresql://...").connect()
```

### 2. Connection Testing

**Enable connection validation:**

```python
# SQLAlchemy: Use pool_pre_ping
engine = create_engine(
    "postgresql+psycopg://...",
    pool_pre_ping=True  # Test connection before use
)

# DB API 2.0: Implement retry logic
def get_connection_with_retry():
    for attempt in range(3):
        try:
            return psycopg.connect("...")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1)
```

### 3. Transaction Isolation

**Consider transaction isolation for concurrent operations:**

| Database | Isolation Level | Setting |
|----------|----------------|---------|
| PostgreSQL | Read Committed | Default |
| MySQL | Repeatable Read | Default |
| SQLite | Serializable | `isolation_level` parameter |
| MongoDB | Snapshot | Replica set required |

### 4. Environment-Specific Configuration

**Use environment variables for connection strings:**

```python
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori

# Don't hardcode credentials
connection_string = os.environ.get(
    "DATABASE_URL",
    "sqlite:///memori.db"  # Fallback for development
)

engine = create_engine(connection_string)
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)
```

### 5. Resource Cleanup

**Factory pattern handles cleanup automatically:**

```python
# Memori manages connection lifecycle
mem = Memori(conn=SessionLocal)

# No need to manually close connections
# Adapter handles cleanup after each operation
```

### 6. Testing with Mock Connections

**Use in-memory databases for testing:**

```python
# Test with SQLite in-memory
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///:memory:")
TestSession = sessionmaker(bind=engine)
mem = Memori(conn=TestSession)
mem.config.storage.build()  # Build schema in memory
```

Sources: [docs/features/Databases.md:102-127](), [README.md:130-165]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `No connection factory provided` | No `conn` parameter and no `MEMORI_COCKROACHDB_CONNECTION_STRING` | Pass connection factory or set environment variable |
| `Connection pool exhausted` | Too many concurrent operations | Increase `pool_size` and `max_overflow` |
| `Connection timeout` | Database unreachable or slow | Check network, increase timeout, enable `pool_pre_ping` |
| `Transaction deadlock` | Concurrent write conflicts | Implement retry logic with exponential backoff |
| `Schema version mismatch` | Memori updated but schema not rebuilt | Run `mem.config.storage.build()` |

### Debugging Connection Issues

**Enable SQLAlchemy logging:**

```python
import logging

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

engine = create_engine("postgresql://...", echo=True)
```

**Test MongoDB connection:**

```python
from pymongo import MongoClient

client = MongoClient("mongodb://...")
try:
    client.admin.command('ping')
    print("MongoDB connection successful")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
```

Sources: [memori/__init__.py:58-61]()

---

# Page: AI Framework Integrations

# AI Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document describes how to integrate Memori with AI frameworks like LangChain and Pydantic AI. Unlike direct LLM provider integrations covered in [LLM Integrations](#4), framework integrations allow Memori to capture memory across complex multi-step agent executions and workflows managed by higher-level AI frameworks.

For direct integration with LLM providers (OpenAI, Anthropic, Google, xAI), see [LLM Integrations](#4).

## Overview

Memori provides native integrations with popular AI frameworks through its adapter/driver architecture. Framework integrations intercept agent interactions at the framework level, enabling memory capture across:

- Multi-step agent chains
- Tool-calling workflows  
- Complex agent orchestration patterns
- Framework-specific abstractions

**Supported Frameworks:**
- **LangChain** - Chains and agents with support for all LangChain chat models
- **Pydantic AI** - Type-safe agents with all Pydantic AI providers

Sources: [README.md:177-180](), [docs/features/LLM.md:12-13]()

## Integration Architecture

The following diagram illustrates how AI framework integrations fit into Memori's architecture:

**Diagram: Framework Integration Points in Memori Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["User Application"]
    end
    
    subgraph "Framework Layer"
        LC["LangChain Client<br/>(ChatOpenAI, ChatBedrock, etc)"]
        PA["Pydantic AI Agent<br/>(Agent class)"]
    end
    
    subgraph "Memori Wrappers"
        LCW["mem.langchain.register()"]
        PAW["mem.pydantic_ai.register()"]
    end
    
    subgraph "Memori Core"
        CORE["Memori Class"]
        ATTR["Attribution System<br/>(entity_id, process_id, session_id)"]
        STORAGE["Storage Manager"]
    end
    
    subgraph "Underlying LLMs"
        OAI["OpenAI API"]
        ANTH["Anthropic API"]
        BED["AWS Bedrock"]
        OTHER["Other Providers"]
    end
    
    subgraph "Database"
        DB[("Database<br/>(PostgreSQL, MySQL, MongoDB, etc)")]
    end
    
    APP --> LC
    APP --> PA
    
    LC --> LCW
    PA --> PAW
    
    LCW --> CORE
    PAW --> CORE
    
    CORE --> ATTR
    CORE --> STORAGE
    STORAGE --> DB
    
    LC -.->|"Framework calls"| OAI
    LC -.->|"Framework calls"| BED
    LC -.->|"Framework calls"| OTHER
    PA -.->|"Framework calls"| OAI
    PA -.->|"Framework calls"| ANTH
    PA -.->|"Framework calls"| OTHER
```

Sources: [README.md:177-180](), [docs/features/Architecture.md:19-21](), [docs/features/LLM.md:11-13]()

## Registration Pattern

All framework integrations follow a consistent registration pattern using the Memori adapter system:

| Framework | Registration Method | Returns |
|-----------|-------------------|---------|
| LangChain | `mem.langchain.register(client)` | Registered Memori instance |
| Pydantic AI | `mem.pydantic_ai.register(agent)` | Registered Memori instance |

The registration method wraps the framework client or agent to intercept interactions and automatically persist conversations to the configured database.

Sources: [docs/features/LLM.md:84-120]()

## LangChain Integration

### Overview

LangChain integration enables Memori to capture memory across all LangChain chat models, including chains, agents, and tool-calling workflows. This works with any LangChain-compatible provider such as `ChatOpenAI`, `ChatAnthropic`, `ChatBedrock`, and others.

### Registration Example

The following pattern from the codebase demonstrates LangChain registration:

```python
# From docs/features/LLM.md:86-101
from langchain_openai import ChatOpenAI
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///langchain_demo.db")
SessionLocal = sessionmaker(bind=engine)

client = ChatOpenAI(model="gpt-4o-mini")

mem = Memori(conn=SessionLocal).langchain.register(client)
mem.attribution(entity_id="user_123", process_id="langchain_agent")

response = client.invoke("Hello")
```

Sources: [docs/features/LLM.md:86-101](), [README.md:177-180]()

### Supported LangChain Models

Memori's LangChain integration works with all LangChain chat models that implement the standard LangChain interface. Common examples include:

| Provider | LangChain Class | Usage Pattern |
|----------|----------------|---------------|
| OpenAI | `ChatOpenAI` | Direct integration via LangChain |
| Anthropic | `ChatAnthropic` | Direct integration via LangChain |
| AWS Bedrock | `ChatBedrock` | Bedrock support via LangChain |
| Google | `ChatGoogleGenerativeAI` | Google models via LangChain |
| Custom | Any `BaseChatModel` | Any LangChain-compatible model |

The integration captures conversations regardless of which underlying LLM provider the LangChain client uses.

Sources: [docs/features/LLM.md:11](), [README.md:169-180]()

### Memory Capture in Chains

When using LangChain chains, Memori captures each interaction in the chain execution. This includes:

- Input messages to the chain
- Intermediate agent steps
- Tool invocations (when using agents with tools)
- Final responses

All captured interactions are stored with the same `entity_id`, `process_id`, and `session_id` for cohesive memory tracking.

Sources: [docs/features/Architecture.md:19-21](), [docs/features/LLM.md:84-101]()

## Pydantic AI Integration

### Overview

Pydantic AI integration enables type-safe agent memory capture. Pydantic AI provides strongly-typed agents with runtime validation, and Memori seamlessly integrates to persist agent interactions.

### Registration Example

The following pattern from the codebase demonstrates Pydantic AI registration:

```python
# From docs/features/LLM.md:103-120
from memori import Memori
from pydantic_ai import Agent
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///pydantic_demo.db")
SessionLocal = sessionmaker(bind=engine)

agent = Agent("openai:gpt-4o-mini")

mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_123", process_id="pydantic_agent")

result = agent.run_sync("Hello")
```

Sources: [docs/features/LLM.md:103-120](), [README.md:179-180]()

### Supported Pydantic AI Providers

Pydantic AI supports multiple LLM providers through its model string format. Memori works with all of them:

| Provider | Model String Format | Example |
|----------|-------------------|---------|
| OpenAI | `openai:model-name` | `openai:gpt-4o-mini` |
| Anthropic | `anthropic:model-name` | `anthropic:claude-3-5-sonnet-20241022` |
| Google | `google:model-name` | `google:gemini-pro` |
| Others | Provider-specific format | As supported by Pydantic AI |

The integration automatically captures conversations regardless of which provider string is used.

Sources: [docs/features/LLM.md:103-120](), [README.md:179-180]()

### Type Safety and Memory

Pydantic AI agents enforce type safety on inputs and outputs. Memori preserves this type information in the stored conversations, maintaining the structured data model while adding memory capabilities.

Sources: [docs/features/LLM.md:103-120]()

## Framework Memory Lifecycle

The following diagram shows how memory flows through framework integrations:

**Diagram: Memory Lifecycle with AI Frameworks**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant FW as "Framework<br/>(LangChain/Pydantic AI)"
    participant Wrapper as "Memori Wrapper<br/>(register method)"
    participant Core as "Memori Core"
    participant Storage as "Storage Manager"
    participant DB as "Database"
    participant Aug as "Advanced Augmentation<br/>(Background)"
    
    Note over App,Aug: Step 1: Registration
    App->>Core: Memori(conn=SessionLocal)
    App->>Wrapper: mem.langchain.register(client)
    Wrapper->>Core: Register wrapper
    
    Note over App,Aug: Step 2: Attribution
    App->>Core: mem.attribution(entity_id, process_id)
    Core->>Core: Set entity_id, process_id, session_id
    
    Note over App,Aug: Step 3: Framework Execution
    App->>FW: client.invoke("Hello") or agent.run_sync()
    FW->>Wrapper: Intercepted by Memori wrapper
    Wrapper->>Storage: Store user message
    Storage->>DB: INSERT into memori_conversation_message
    Wrapper->>FW: Continue to LLM
    FW->>FW: Execute framework logic<br/>(chains, tools, etc)
    FW->>Wrapper: Return response
    Wrapper->>Storage: Store assistant response
    Storage->>DB: INSERT response
    Wrapper->>App: Return result
    
    Note over App,Aug: Step 4: Background Augmentation
    Storage-->>Aug: Trigger async processing
    Aug->>Aug: Extract facts, preferences, skills
    Aug->>DB: Store augmented memories
```

Sources: [docs/features/Architecture.md:84-148](), [docs/features/LLM.md:84-120]()

## Framework vs Direct LLM Integration

The following table compares framework integrations with direct LLM provider integrations:

| Aspect | Direct LLM Integration | Framework Integration |
|--------|----------------------|----------------------|
| **Registration** | `mem.openai.register(client)` | `mem.langchain.register(client)` |
| **Use Case** | Simple LLM calls | Complex agent workflows |
| **Capture Granularity** | Individual API calls | Framework-level interactions |
| **Tool Support** | Function calling only | Full framework tool ecosystem |
| **Chain Support** | Manual implementation | Native chain support |
| **Type Safety** | Provider-specific | Framework-specific (Pydantic AI) |
| **Attribution** | Same - entity/process/session | Same - entity/process/session |
| **Memory Types** | Same - facts/preferences/etc | Same - facts/preferences/etc |

Both integration types provide the same memory capabilities but differ in how they capture and structure interactions.

Sources: [docs/features/LLM.md:1-120](), [README.md:167-180]()

## Integration Method Reference

The following table maps code entities to their purposes:

| Code Entity | Type | Purpose |
|-------------|------|---------|
| `Memori.langchain` | Property | Access point for LangChain integration adapter |
| `Memori.pydantic_ai` | Property | Access point for Pydantic AI integration adapter |
| `.register(client)` | Method | Register framework client with Memori |
| `entity_id` | Attribution parameter | Identifies user/entity for memory |
| `process_id` | Attribution parameter | Identifies agent/process for memory |
| `session_id` | Attribution parameter | Groups related interactions |

Sources: [docs/features/LLM.md:84-120](), [README.md:73-100]()

## Complete Integration Flow

The following diagram bridges the natural language concepts to actual code entities:

**Diagram: Code Entity Flow for Framework Integration**

```mermaid
graph LR
    subgraph "Python Code"
        IMPORT["from memori import Memori<br/>from langchain_openai import ChatOpenAI"]
        ENGINE["create_engine(url)"]
        SESSION["sessionmaker(bind=engine)"]
        CLIENT["ChatOpenAI(model=...)"]
        MEMORI["Memori(conn=SessionLocal)"]
        REG["mem.langchain.register(client)"]
        ATTR["mem.attribution(entity_id, process_id)"]
        INVOKE["client.invoke(message)"]
    end
    
    subgraph "Runtime Objects"
        CONN["SessionLocal callable"]
        WRAPPER["Wrapped LangChain client"]
        CONFIG["Config object<br/>(entity_id, process_id, session_id)"]
    end
    
    subgraph "Database"
        SCHEMA["memori_conversation_message table"]
        FACTS["memori_entity_fact table"]
    end
    
    IMPORT --> ENGINE
    ENGINE --> SESSION
    SESSION --> CONN
    CLIENT --> REG
    MEMORI --> REG
    CONN --> MEMORI
    REG --> WRAPPER
    ATTR --> CONFIG
    CONFIG --> WRAPPER
    WRAPPER --> INVOKE
    INVOKE --> SCHEMA
    SCHEMA -.->|"Async"| FACTS
```

Sources: [docs/features/LLM.md:86-120](), [docs/features/Architecture.md:66-82](), [docs/getting-started/Installation.md:13-84]()

## Best Practices

When integrating AI frameworks with Memori:

1. **Register once**: Call `.register()` once at application startup, not per request
2. **Set attribution early**: Call `.attribution()` before framework invocations
3. **Reuse sessions**: Use `.set_session()` to maintain context across multi-turn conversations
4. **Database setup**: Call `mem.config.storage.build()` during deployment to create schema
5. **Framework version compatibility**: Keep framework libraries up to date for best compatibility

Sources: [README.md:102-165](), [docs/features/Architecture.md:1-158]()

---

# Page: LangChain

# LangChain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document describes how Memori integrates with LangChain, a popular framework for building applications with language models. LangChain provides higher-level abstractions over LLM providers, and Memori wraps these abstractions to capture interactions as memories.

For direct LLM provider integration without frameworks, see [OpenAI](#4.1), [Anthropic](#4.2), and [Google](#4.3). For other AI framework integrations, see [Pydantic AI](#6.2) and [Agno](#6.3).

## Overview

LangChain integration in Memori enables automatic memory capture when using LangChain's chat model classes. The integration supports multiple LangChain providers through a unified registration interface while maintaining full compatibility with LangChain's API surface, including synchronous calls, asynchronous calls, and streaming.

The `LangChain` class in Memori acts as a wrapper coordinator that identifies the underlying LLM provider client within each LangChain chat model and applies the appropriate Memori interception layer.

**Sources:** [memori/llm/_clients.py:162-398](), [README.md:190-194]()

## Supported LangChain Models

Memori provides native support for the following LangChain chat model classes:

| LangChain Class | Package | Underlying Provider | Registration Parameter |
|-----------------|---------|---------------------|------------------------|
| `ChatOpenAI` | `langchain-openai` | OpenAI | `chatopenai` |
| `ChatBedrock` | `langchain-aws` | AWS Bedrock | `chatbedrock` |
| `ChatGoogleGenerativeAI` | `langchain-google-genai` | Google Gemini | `chatgooglegenai` |
| `ChatVertexAI` | `langchain-google-vertexai` | Google Vertex AI | `chatvertexai` |

Each supported model preserves the full LangChain API including methods like `invoke()`, `ainvoke()`, `stream()`, and `astream()`.

**Sources:** [memori/llm/_clients.py:162-173](), [docs/features/llm.md:11-14]()

## Registration Architecture

### Registration Method Signature

The `LangChain.register()` method accepts optional keyword arguments for each supported chat model type:

```python
def register(
    self,
    chatbedrock=None,
    chatgooglegenai=None,
    chatopenai=None,
    chatvertexai=None
)
```

Only one model needs to be provided per registration call, though the method validates that at least one is present.

**Sources:** [memori/llm/_clients.py:163-172]()

### Registration Flow

```mermaid
graph TB
    App["Application Code"]
    MemoriInst["Memori Instance"]
    LangChainReg["LangChain.register()"]
    
    subgraph "LangChain Chat Models"
        ChatOpenAI["ChatOpenAI"]
        ChatBedrock["ChatBedrock"]
        ChatGoogleGenAI["ChatGoogleGenerativeAI"]
        ChatVertexAI["ChatVertexAI"]
    end
    
    subgraph "Underlying Clients"
        OpenAIClient["OpenAI._client / AsyncOpenAI._client"]
        BedrockClient["bedrock.client"]
        GoogleClient["genai.Client"]
        VertexClient["prediction_client"]
    end
    
    subgraph "Memori Wrappers"
        InvokeWrap["Invoke"]
        InvokeAsyncWrap["InvokeAsync"]
        InvokeAsyncIterWrap["InvokeAsyncIterator"]
    end
    
    App -->|"mem.llm.register(chatopenai=...)"| MemoriInst
    MemoriInst --> LangChainReg
    
    LangChainReg -->|"Extracts client"| ChatOpenAI
    LangChainReg -->|"Extracts client"| ChatBedrock
    LangChainReg -->|"Extracts client"| ChatGoogleGenAI
    LangChainReg -->|"Extracts client"| ChatVertexAI
    
    ChatOpenAI -->|"chatopenai.client._client"| OpenAIClient
    ChatBedrock -->|"chatbedrock.client"| BedrockClient
    ChatGoogleGenAI -->|"chatgooglegenai.client"| GoogleClient
    ChatVertexAI -->|"chatvertexai.prediction_client"| VertexClient
    
    OpenAIClient --> InvokeWrap
    OpenAIClient --> InvokeAsyncIterWrap
    BedrockClient --> InvokeWrap
    GoogleClient --> InvokeWrap
    GoogleClient --> InvokeAsyncIterWrap
    VertexClient --> InvokeWrap
```

**Sources:** [memori/llm/_clients.py:162-398]()

## Provider-Specific Wrapping

### ChatOpenAI Wrapping

For `ChatOpenAI`, Memori wraps both synchronous and asynchronous OpenAI clients. The implementation handles multiple client instances that may exist within the LangChain wrapper:

```mermaid
graph TB
    ChatOpenAI["ChatOpenAI Instance"]
    
    subgraph "Sync Clients"
        HTTPClient["http_client (optional)"]
        SyncClient["client._client"]
    end
    
    subgraph "Async Clients"
        AsyncHTTPClient["async_http_client (optional)"]
        AsyncClient["async_client._client"]
    end
    
    subgraph "Wrapped Methods (Sync)"
        BetaCreateSync["beta.chat.completions.create"]
        BetaParseSync["beta.chat.completions.parse"]
        ChatCreateSync["chat.completions.create"]
        ChatParseSync["chat.completions.parse"]
    end
    
    subgraph "Wrapped Methods (Async)"
        BetaCreateAsync["beta.chat.completions.create (async)"]
        BetaParseAsync["beta.chat.completions.parse (async)"]
        ChatCreateAsync["chat.completions.create (async)"]
        ChatParseAsync["chat.completions.parse (async)"]
    end
    
    ChatOpenAI --> HTTPClient
    ChatOpenAI --> SyncClient
    ChatOpenAI --> AsyncHTTPClient
    ChatOpenAI --> AsyncClient
    
    SyncClient --> BetaCreateSync
    SyncClient --> BetaParseSync
    SyncClient --> ChatCreateSync
    SyncClient --> ChatParseSync
    
    AsyncClient --> BetaCreateAsync
    AsyncClient --> BetaParseAsync
    AsyncClient --> ChatCreateAsync
    AsyncClient --> ChatParseAsync
```

The wrapping process:
1. Iterates through both `http_client` and `client._client` for synchronous operations
2. Iterates through both `async_http_client` and `async_client._client` for asynchronous operations
3. Preserves original methods with `_` prefix (e.g., `_chat_completions_create`)
4. Replaces methods with `Invoke` or `InvokeAsyncIterator` wrappers
5. Sets framework provider to `LANGCHAIN_FRAMEWORK_PROVIDER`
6. Sets LLM provider to `LANGCHAIN_OPENAI_LLM_PROVIDER`

**Sources:** [memori/llm/_clients.py:249-372]()

### ChatBedrock Wrapping

For `ChatBedrock`, Memori wraps the Bedrock runtime client's invocation methods:

```mermaid
graph TB
    ChatBedrock["ChatBedrock Instance"]
    BedrockClient["chatbedrock.client"]
    
    subgraph "Wrapped Methods"
        InvokeModel["invoke_model"]
        InvokeStream["invoke_model_with_response_stream"]
    end
    
    subgraph "Preserved Methods"
        OrigInvoke["_invoke_model"]
        OrigStream["_invoke_model_with_response_stream"]
    end
    
    ChatBedrock --> BedrockClient
    BedrockClient --> InvokeModel
    BedrockClient --> InvokeStream
    BedrockClient --> OrigInvoke
    BedrockClient --> OrigStream
    
    InvokeModel -.wrapped by.-> Invoke["Invoke Wrapper"]
    InvokeStream -.wrapped by.-> InvokeWrap["Invoke Wrapper"]
```

The registration validates the client has an `invoke_model` method and wraps both standard and streaming invocation methods.

**Sources:** [memori/llm/_clients.py:174-206]()

### ChatGoogleGenerativeAI Wrapping

For `ChatGoogleGenerativeAI`, Memori wraps the Google Generative AI client:

```mermaid
graph TB
    ChatGoogle["ChatGoogleGenerativeAI Instance"]
    GoogleClient["chatgooglegenai.client"]
    GoogleAsyncClient["chatgooglegenai.async_client"]
    
    subgraph "Sync Methods"
        GenContent["generate_content"]
        OrigGenContent["_generate_content"]
    end
    
    subgraph "Async Methods"
        StreamGenContent["stream_generate_content"]
        OrigStreamGenContent["_stream_generate_content"]
    end
    
    ChatGoogle --> GoogleClient
    ChatGoogle --> GoogleAsyncClient
    
    GoogleClient --> GenContent
    GoogleClient --> OrigGenContent
    GoogleAsyncClient --> StreamGenContent
    GoogleAsyncClient --> OrigStreamGenContent
    
    GenContent -.wrapped by.-> InvokeSync["Invoke"]
    StreamGenContent -.wrapped by.-> InvokeAsyncIter["InvokeAsyncIterator"]
```

The wrapper uses `.uses_protobuf()` to handle Google's protobuf message format properly.

**Sources:** [memori/llm/_clients.py:208-247]()

### ChatVertexAI Wrapping

For `ChatVertexAI`, Memori wraps the Vertex AI prediction client:

```mermaid
graph TB
    ChatVertex["ChatVertexAI Instance"]
    PredictionClient["chatvertexai.prediction_client"]
    
    subgraph "Wrapped Method"
        GenerateContent["generate_content"]
        OrigGenerateContent["actual_generate_content"]
    end
    
    ChatVertex --> PredictionClient
    PredictionClient --> GenerateContent
    PredictionClient --> OrigGenerateContent
    
    GenerateContent -.wrapped by.-> InvokeWrap["Invoke with protobuf"]
```

Like `ChatGoogleGenerativeAI`, this also uses `.uses_protobuf()` for proper message handling.

**Sources:** [memori/llm/_clients.py:374-396]()

## Idempotent Registration

Memori marks each wrapped client with a `_memori_installed` attribute to prevent double-wrapping:

```python
if not hasattr(client, "_memori_installed"):
    # Perform wrapping
    client._memori_installed = True
```

This ensures multiple calls to `register()` with the same client are safe and idempotent.

**Sources:** [memori/llm/_clients.py:206](), [memori/llm/_clients.py:247](), [memori/llm/_clients.py:308](), [memori/llm/_clients.py:372](), [memori/llm/_clients.py:396]()

## Framework Provider Identification

When wrapping LangChain models, Memori sets configuration metadata to identify the framework:

```python
self.config.framework.provider = LANGCHAIN_FRAMEWORK_PROVIDER
self.config.llm.provider = <specific_provider>
```

The framework provider constant distinguishes LangChain interactions from direct SDK usage, enabling proper attribution in Advanced Augmentation payloads.

**Sources:** [memori/llm/_clients.py:183-186](), [memori/llm/_clients.py:221-224](), [memori/llm/_clients.py:266-269](), [memori/llm/_clients.py:388-391]()

## Usage Examples

### ChatOpenAI Integration

```python
from langchain_openai import ChatOpenAI
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///langchain_demo.db")
SessionLocal = sessionmaker(bind=engine)

# Create LangChain ChatOpenAI instance
client = ChatOpenAI(model="gpt-4o-mini")

# Register with Memori
mem = Memori(conn=SessionLocal).llm.register(chatopenai=client)
mem.attribution(entity_id="user_123", process_id="langchain_agent")

# Use LangChain's API normally
response = client.invoke("Hello")
```

**Sources:** [docs/features/llm.md:108-125]()

### ChatBedrock Integration

```python
from langchain_aws import ChatBedrock
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///bedrock_demo.db")
SessionLocal = sessionmaker(bind=engine)

# Create LangChain ChatBedrock instance
client = ChatBedrock(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    region_name="us-east-1"
)

# Register with Memori
mem = Memori(conn=SessionLocal).llm.register(chatbedrock=client)
mem.attribution(entity_id="user_123", process_id="bedrock_agent")

# Use LangChain's invoke API
response = client.invoke("What is machine learning?")
```

**Sources:** [tests/integration/providers/test_bedrock.py:14-32](), [tests/integration/conftest.py:258-270]()

### Multi-Turn Conversations

```python
from langchain_core.messages import HumanMessage, SystemMessage

# LangChain messages format
response = client.invoke([
    SystemMessage(content="You are a helpful assistant."),
    HumanMessage(content="My name is Alice."),
])

# Subsequent turns maintain context through Memori
response = client.invoke([
    HumanMessage(content="What is my name?")
])
# Response will include "Alice" based on stored memory
```

**Sources:** [tests/integration/providers/test_bedrock.py:94-106](), [tests/integration/providers/test_bedrock.py:109-122]()

## Streaming Support

LangChain streaming operations are fully supported with automatic memory capture:

### Synchronous Streaming

```python
# Streaming with ChatBedrock
for chunk in client.stream("Tell me a story"):
    if hasattr(chunk, 'content') and chunk.content:
        print(chunk.content, end='')

# Memory is captured after stream completes
```

**Sources:** [tests/integration/providers/test_bedrock.py:165-180]()

### Asynchronous Streaming

```python
async def stream_response():
    async for chunk in client.astream("Tell me a story"):
        if hasattr(chunk, 'content') and chunk.content:
            print(chunk.content, end='')
```

**Sources:** [tests/integration/providers/test_bedrock.py:193-210]()

## Asynchronous Operations

All LangChain async methods are supported through `InvokeAsyncIterator` wrapping:

```python
# Async invoke
response = await client.ainvoke("What is the weather?")

# Async streaming
async for chunk in client.astream("Generate a poem"):
    process(chunk)
```

**Sources:** [tests/integration/providers/test_bedrock.py:126-160]()

## Memory Capture Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant LCClient as "LangChain ChatModel"
    participant InvokeWrap as "Invoke Wrapper"
    participant UnderlyingAPI as "Underlying LLM API"
    participant MemoryMgr as "MemoryManager"
    participant Storage as "Storage Driver"
    
    App->>LCClient: invoke(messages)
    Note over LCClient: LangChain processes messages
    
    LCClient->>InvokeWrap: Intercepted method call
    
    rect rgb(240, 240, 240)
        Note over InvokeWrap,Storage: Pre-Processing
        InvokeWrap->>Storage: Retrieve conversation history
        Storage-->>InvokeWrap: Previous messages
        InvokeWrap->>InvokeWrap: inject_conversation_messages()
        
        InvokeWrap->>Storage: Search recalled facts
        Storage-->>InvokeWrap: Relevant facts
        InvokeWrap->>InvokeWrap: inject_recalled_facts()
    end
    
    InvokeWrap->>UnderlyingAPI: Enhanced request
    UnderlyingAPI-->>InvokeWrap: Response
    
    rect rgb(240, 240, 240)
        Note over InvokeWrap,Storage: Memory Storage
        InvokeWrap->>MemoryMgr: execute(payload)
        MemoryMgr->>Storage: Store conversation
        MemoryMgr->>Storage: Store messages
        MemoryMgr->>MemoryMgr: enqueue augmentation
    end
    
    InvokeWrap-->>LCClient: Return response
    LCClient-->>App: LangChain format response
```

**Sources:** [memori/llm/_clients.py:162-398](), [memori/llm/_invoke.py:26-30]()

## Configuration and Metadata

When LangChain models are registered, Memori captures metadata about both the framework and underlying provider:

| Configuration Field | Value | Purpose |
|---------------------|-------|---------|
| `config.framework.provider` | `"langchain"` | Identifies framework in augmentation payloads |
| `config.llm.provider` | Provider-specific constant | Identifies underlying LLM (e.g., `"langchain_openai"`) |
| `config.llm.provider_sdk_version` | SDK version or `None` | Tracks provider SDK version if available |

**Sources:** [memori/llm/_clients.py:183-186](), [tests/integration/providers/test_bedrock.py:356-365]()

## Storage Verification

After each LangChain interaction, memories are stored in the configured database. The conversation and message records can be verified:

```python
# After making LLM call through LangChain
conversation_id = mem.config.cache.conversation_id

# Read stored conversation
conversation = mem.config.storage.driver.conversation.read(conversation_id)

# Read stored messages
messages = mem.config.storage.driver.conversation.messages.read(conversation_id)
```

**Sources:** [tests/integration/providers/test_bedrock.py:386-401](), [tests/integration/providers/test_bedrock.py:404-422]()

## Error Handling

Memori preserves LangChain's error handling behavior. Authentication errors, invalid models, and API errors propagate naturally:

```python
from langchain_aws import ChatBedrock

# Invalid credentials will raise error
client = ChatBedrock(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    region_name="us-east-1"
)
mem.llm.register(chatbedrock=client)

# This raises an error normally
client.invoke("test")  # Raises ValueError/RuntimeError
```

**Sources:** [tests/integration/providers/test_bedrock.py:234-288]()

## Integration Testing

The codebase includes comprehensive integration tests for LangChain support in [tests/integration/providers/test_bedrock.py](). These tests verify:

- Client registration and idempotency
- Synchronous and asynchronous invocation
- Streaming (sync and async)
- Message storage and accumulation
- Error handling
- Response format validation
- Memori wrapper transparency

**Sources:** [tests/integration/providers/test_bedrock.py:1-464]()

---

# Page: Pydantic AI

# Pydantic AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document explains how to integrate Memori with Pydantic AI, a Python framework for building type-safe AI agents. Pydantic AI provides structured, validated inputs and outputs for LLM interactions using Pydantic models. Memori's integration enables automatic memory capture for Pydantic AI agents without modifying agent code.

For information about integrating with LangChain, see [LangChain](#6.1). For general LLM provider integrations (OpenAI, Anthropic, etc.), see [LLM Integrations](#4).

**Sources:** [README.md:178-180](), [docs/features/LLM.md:103-120]()

## Overview

The Pydantic AI integration follows Memori's adapter pattern: it wraps a Pydantic AI `Agent` instance to intercept method calls, capture conversations, and persist them to the configured database. The integration is transparent—existing Pydantic AI code continues to work without modification while Memori automatically builds memory context.

**Key Capabilities:**
- Captures all agent interactions (sync and async)
- Preserves Pydantic validation and type safety
- Supports all Pydantic AI model providers
- Zero-latency conversation capture
- Background memory augmentation

**Sources:** [README.md:178-180](), [docs/features/LLM.md:103-120](), [docs/features/Architecture.md:49-57]()

## Integration Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        AGENT["pydantic_ai.Agent"]
    end
    
    subgraph "Memori Integration"
        REGISTER["mem.pydantic_ai.register(agent)"]
        WRAPPER["Pydantic AI Wrapper"]
        ATTR["Attribution Context<br/>entity_id, process_id, session_id"]
    end
    
    subgraph "Execution Flow"
        RUN_SYNC["agent.run_sync(prompt)"]
        RUN_ASYNC["agent.run(prompt)"]
        RUN_STREAM["agent.run_stream(prompt)"]
    end
    
    subgraph "Memori Core"
        STORAGE["Storage Manager"]
        CONFIG["Config Manager"]
    end
    
    subgraph "Storage Layer"
        DB["Database<br/>memori_conversation_message"]
        AUG["Augmentation Queue"]
    end
    
    APP --> AGENT
    AGENT --> REGISTER
    REGISTER --> WRAPPER
    WRAPPER --> ATTR
    
    WRAPPER --> RUN_SYNC
    WRAPPER --> RUN_ASYNC
    WRAPPER --> RUN_STREAM
    
    RUN_SYNC --> STORAGE
    RUN_ASYNC --> STORAGE
    RUN_STREAM --> STORAGE
    
    STORAGE --> CONFIG
    STORAGE --> DB
    STORAGE -.->|async| AUG
```

**Sources:** [docs/features/Architecture.md:1-158](), [docs/features/LLM.md:103-120]()

## Quick Start

### Basic Setup

The minimal integration requires three steps: initialize Memori with a database connection, register the Pydantic AI agent, and set attribution context.

```python
from memori import Memori
from pydantic_ai import Agent
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 1. Setup database connection
engine = create_engine("sqlite:///pydantic_demo.db")
SessionLocal = sessionmaker(bind=engine)

# 2. Create Pydantic AI agent
agent = Agent("openai:gpt-4o-mini")

# 3. Register agent with Memori
mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_123", process_id="pydantic_agent")

# 4. Build database schema (run once)
mem.config.storage.build()

# 5. Use agent normally - Memori captures automatically
result = agent.run_sync("What is the capital of France?")
print(result.data)
```

**Sources:** [docs/features/LLM.md:103-120](), [docs/getting-started/Installation.md:10-24](), [README.md:116-128]()

### PostgreSQL Setup

For production deployments with PostgreSQL:

```python
from memori import Memori
from pydantic_ai import Agent
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql+psycopg://user:password@host:5432/database",
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)
SessionLocal = sessionmaker(bind=engine)

agent = Agent("openai:gpt-4o")
mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_456", process_id="customer_support")
mem.config.storage.build()
```

**Sources:** [docs/features/Databases.md:40-54](), [docs/getting-started/Installation.md:24-38]()

## Registration and Attribution

### Registration Flow

The `register` method wraps the Pydantic AI `Agent` instance, returning the same agent with interception enabled. This preserves all agent functionality while adding memory capture.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "mem.pydantic_ai"
    participant Agent as "Agent Instance"
    participant Wrapper as "Wrapper Layer"
    
    App->>Memori: register(agent)
    Memori->>Agent: Inspect methods
    Memori->>Wrapper: Create interception layer
    Wrapper->>Agent: Wrap run_sync/run/run_stream
    Memori->>App: Return wrapped agent
    
    Note over App,Wrapper: Agent now captures to Memori
```

**Sources:** [docs/features/Architecture.md:49-57](), [README.md:69]()

### Attribution Setup

Attribution defines the memory context for captured conversations. Without attribution, Memori cannot create memories.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `entity_id` | `str` | Yes | Identifier for the user/entity interacting with the agent |
| `process_id` | `str` | Yes | Identifier for the agent/process performing the interaction |
| `session_id` | `str` | No | Auto-generated UUID if not provided |

```python
# Basic attribution
mem.attribution(entity_id="user_123", process_id="sales_agent")

# With explicit session
mem.attribution(
    entity_id="customer_456",
    process_id="support_bot",
    session_id="conv_20240115_001"
)
```

**Sources:** [README.md:73-80](), [docs/Introduction.md:48-56](), [docs/features/Architecture.md:59-64]()

### Session Management

Sessions group related agent interactions. Memori auto-generates session UUIDs, but applications can manage sessions explicitly:

```python
# Start a new session
mem.new_session()

# Reuse an existing session
session_id = mem.config.session_id
# ... later ...
mem.set_session(session_id)
```

**Sources:** [README.md:82-100]()

## Synchronous and Asynchronous Operations

### Synchronous Execution

The `run_sync` method executes the agent synchronously and blocks until completion. Memori captures the prompt and response immediately.

```python
# Synchronous execution
result = agent.run_sync("Explain quantum computing")
print(result.data)

# Conversations are already persisted
facts = mem.recall("quantum computing", limit=3)
```

**Sources:** [docs/features/LLM.md:103-120]()

### Asynchronous Execution

The `run` method (async variant) provides non-blocking execution. Memori's async wrapper ensures conversation capture without blocking the event loop.

```python
import asyncio

async def process_request(prompt: str):
    # Async execution
    result = await agent.run(prompt)
    return result.data

# Use in async context
response = asyncio.run(process_request("What is machine learning?"))
```

**Sources:** [docs/features/LLM.md:5-13](), [README.md:175]()

### Streaming Responses

The `run_stream` method returns a streaming response. Memori assembles the complete response before persisting.

```python
async def stream_response(prompt: str):
    async with agent.run_stream(prompt) as stream:
        async for chunk in stream:
            print(chunk, end="", flush=True)
        
        # Complete response captured after stream ends
        final_result = await stream.get()
        return final_result.data
```

**Sources:** [docs/features/LLM.md:5-13](), [README.md:175]()

## Memory Capture Flow

The following diagram traces how Pydantic AI interactions flow through Memori's capture and augmentation pipeline:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Agent as "Wrapped Agent"
    participant Wrapper as "Pydantic Wrapper"
    participant Provider as "LLM Provider<br/>(OpenAI/Anthropic/etc)"
    participant Storage as "Storage Manager"
    participant DB as "Database"
    participant Aug as "Augmentation<br/>(Background)"
    
    App->>Agent: agent.run_sync(prompt)
    Agent->>Wrapper: Intercept call
    Wrapper->>Storage: Store user prompt
    Storage->>DB: INSERT conversation_message
    Wrapper->>Provider: Forward to LLM
    Provider-->>Wrapper: LLM response
    Wrapper->>Storage: Store response
    Storage->>DB: INSERT response message
    Storage-->>Aug: Trigger augmentation (async)
    Wrapper-->>Agent: Return result
    Agent-->>App: Return result.data
    
    Note over Aug,DB: Background processing
    Aug->>Aug: Extract facts/preferences/skills
    Aug->>Aug: Generate embeddings
    Aug->>DB: Store entity_fact with vectors
```

**Sources:** [docs/features/Architecture.md:84-148]()

## Type-Safe Memory Integration

### Using Pydantic Models with Memory

Pydantic AI agents can use structured outputs with Pydantic models. Memori captures both the raw prompt and the structured response.

```python
from pydantic import BaseModel
from pydantic_ai import Agent

class CustomerIntent(BaseModel):
    intent: str
    confidence: float
    entities: list[str]

# Agent with structured output
agent = Agent(
    "openai:gpt-4o-mini",
    result_type=CustomerIntent
)

mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_789", process_id="intent_classifier")

# Structured result - full conversation captured
result = agent.run_sync("I want to cancel my subscription")
print(result.data.intent)  # "cancellation"
print(result.data.confidence)  # 0.95
```

**Sources:** [docs/features/LLM.md:103-120]()

### System Prompts and Dependencies

Pydantic AI supports system prompts and dependency injection. Memori captures the complete conversation including system context.

```python
from pydantic_ai import Agent, RunContext

class UserContext:
    def __init__(self, user_id: str, tier: str):
        self.user_id = user_id
        self.tier = tier

agent = Agent(
    "openai:gpt-4o-mini",
    system_prompt="You are a helpful customer support assistant.",
    deps_type=UserContext
)

mem = Memori(conn=SessionLocal).pydantic_ai.register(agent)
mem.attribution(entity_id="user_999", process_id="support_agent")

# Context passed to agent - conversation captured
context = UserContext(user_id="user_999", tier="premium")
result = agent.run_sync("What are my benefits?", deps=context)
```

**Sources:** [docs/features/LLM.md:103-120]()

## Multi-Model Support

Pydantic AI supports multiple model providers. Memori automatically adapts to the specified provider.

```mermaid
graph LR
    subgraph "Pydantic AI Model Strings"
        OPENAI["openai:gpt-4o-mini"]
        ANTHROPIC["anthropic:claude-3-5-sonnet"]
        GEMINI["gemini-1.5-pro"]
        GROQ["groq:llama-3-70b"]
    end
    
    subgraph "Memori Wrapper"
        WRAPPER["Pydantic AI Wrapper"]
    end
    
    subgraph "Memory Storage"
        DB["Database<br/>Conversations Persisted"]
    end
    
    OPENAI --> WRAPPER
    ANTHROPIC --> WRAPPER
    GEMINI --> WRAPPER
    GROQ --> WRAPPER
    
    WRAPPER --> DB
```

### Provider Examples

```python
# OpenAI
agent_openai = Agent("openai:gpt-4o")
mem.pydantic_ai.register(agent_openai)

# Anthropic
agent_anthropic = Agent("anthropic:claude-3-5-sonnet-20241022")
mem.pydantic_ai.register(agent_anthropic)

# Google Gemini
agent_gemini = Agent("gemini-1.5-pro")
mem.pydantic_ai.register(agent_gemini)

# All agents share same attribution and session management
mem.attribution(entity_id="user_111", process_id="multi_model_agent")
```

**Sources:** [docs/features/LLM.md:3-13](), [README.md:167-174]()

## Recall and Context Injection

### Manual Recall

The Recall API enables semantic search across captured memories:

```python
# Agent conversation captured
result = agent.run_sync("My favorite programming language is Python")

# Later: recall facts about this user
facts = mem.recall(
    "programming language preference",
    entity_id="user_123",
    limit=5
)

for fact in facts:
    print(f"Fact: {fact['fact']}")
    print(f"Confidence: {fact['confidence']}")
```

**Sources:** [docs/Introduction.md:31-34](), [docs/features/Architecture.md:117-132]()

### Automatic Context Injection

On subsequent agent interactions, Memori automatically injects relevant context from previous conversations. This occurs transparently without application code changes.

```python
# First conversation - establish preference
agent.run_sync("I prefer concise explanations")

# Second conversation - context automatically injected
# System prompt enhanced with: "User prefers concise explanations"
result = agent.run_sync("Explain neural networks")
# Response will be concise due to remembered preference
```

**Sources:** [README.md:153-164](), [docs/features/Architecture.md:117-132]()

## Advanced Configuration

### Custom Session Management

For multi-turn agent conversations, explicit session control ensures related interactions are grouped:

```python
class ConversationManager:
    def __init__(self, mem, agent):
        self.mem = mem
        self.agent = agent
        self.mem.new_session()
    
    def ask(self, prompt: str):
        # All calls in this session are linked
        return self.agent.run_sync(prompt)
    
    def end_conversation(self):
        # Start new session for next conversation
        self.mem.new_session()

# Usage
manager = ConversationManager(mem, agent)
manager.mem.attribution(entity_id="user_222", process_id="chat_agent")

response1 = manager.ask("Hello")
response2 = manager.ask("What did I just say?")  # Same session
manager.end_conversation()
response3 = manager.ask("Hello again")  # New session
```

**Sources:** [README.md:82-100]()

### Database Connection Patterns

Memori supports multiple database connection patterns with Pydantic AI agents:

```python
# SQLAlchemy sessionmaker
from sqlalchemy.orm import sessionmaker
SessionLocal = sessionmaker(bind=engine)
mem = Memori(conn=SessionLocal)

# Direct DB API 2.0 connection factory
def get_connection():
    return psycopg.connect("postgresql://...")
mem = Memori(conn=get_connection)

# MongoDB connection factory
def get_mongo_db():
    return mongo_client["memori"]
mem = Memori(conn=get_mongo_db)
```

**Sources:** [docs/features/Databases.md:103-127](), [README.md:112-128]()

### Environment Configuration

Configure Advanced Augmentation and enterprise features via environment variables:

```bash
# API key for increased augmentation limits
export MEMORI_API_KEY="your-api-key"

# Enterprise features
export MEMORI_ENTERPRISE="true"
```

Check usage quota:

```bash
python -m memori quota
```

**Sources:** [README.md:221-243](), [docs/getting-started/Installation.md:86-116]()

## Best Practices

### Attribution Strategy

**Recommended Pattern:**
- `entity_id`: User identifier (e.g., user UUID, customer ID)
- `process_id`: Agent or workflow identifier (e.g., "sales_agent", "support_bot")
- `session_id`: Conversation thread (auto-managed or explicit)

```python
# Per-user attribution
mem.attribution(
    entity_id=f"user_{user.id}",
    process_id="customer_service"
)

# Per-tenant attribution
mem.attribution(
    entity_id=f"tenant_{tenant.id}",
    process_id=f"agent_{agent_type}"
)
```

**Sources:** [README.md:73-80](), [docs/Introduction.md:48-56]()

### Error Handling

Wrap agent calls in try-except blocks to handle LLM provider errors gracefully. Memori continues capturing even if the LLM call fails:

```python
try:
    result = agent.run_sync(prompt)
    return result.data
except Exception as e:
    # Error logged, partial conversation still captured
    logger.error(f"Agent failed: {e}")
    return None
```

**Sources:** [docs/features/Architecture.md:1-158]()

### Performance Optimization

**One-Time Setup:**
Run setup command to cache data for faster execution:

```bash
python -m memori setup
```

**Schema Management:**
Build schema once per deployment or Memori upgrade:

```python
# In CI/CD pipeline or migration script
Memori(conn=SessionLocal).config.storage.build()
```

**Connection Pooling:**
Use connection pools for high-throughput applications:

```python
engine = create_engine(
    "postgresql+psycopg://...",
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)
```

**Sources:** [README.md:102-110](), [README.md:112-118](), [docs/features/Databases.md:40-54]()

### Testing Considerations

For unit tests, use SQLite in-memory database to avoid external dependencies:

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from memori import Memori
from pydantic_ai import Agent

@pytest.fixture
def mem():
    engine = create_engine("sqlite:///:memory:")
    SessionLocal = sessionmaker(bind=engine)
    mem = Memori(conn=SessionLocal)
    mem.config.storage.build()
    return mem

@pytest.fixture
def agent():
    return Agent("openai:gpt-4o-mini")

def test_agent_memory(mem, agent):
    mem.pydantic_ai.register(agent)
    mem.attribution(entity_id="test_user", process_id="test_agent")
    
    result = agent.run_sync("Test prompt")
    assert result.data is not None
    
    facts = mem.recall("test", entity_id="test_user")
    assert len(facts) >= 0
```

**Sources:** [docs/features/Databases.md:26-38]()

## Comparison with Other Integrations

| Feature | Pydantic AI | LangChain | Direct LLM |
|---------|-------------|-----------|------------|
| Type Safety | ✓ (Pydantic models) | Partial | Manual |
| Structured Outputs | ✓ (Native) | ✓ (Via parsers) | Manual parsing |
| Async Support | ✓ | ✓ | ✓ |
| Streaming | ✓ | ✓ | ✓ |
| Multi-Model | ✓ | ✓ | Provider-specific |
| Memori Integration | `register(agent)` | `register(model)` | `register(client)` |
| Memory Capture | Automatic | Automatic | Automatic |

**Sources:** [docs/features/LLM.md:1-120](), [README.md:177-180]()

## Troubleshooting

### Agent Not Capturing Conversations

**Symptom:** Agent runs but conversations don't appear in database.

**Solution:** Verify attribution is set before agent calls:

```python
mem.attribution(entity_id="user_id", process_id="process_id")
# Attribution must be set before any agent calls
result = agent.run_sync(prompt)
```

**Sources:** [README.md:73-80]()

### Database Schema Errors

**Symptom:** SQL errors about missing tables or columns.

**Solution:** Build or rebuild schema:

```python
mem.config.storage.build()
```

**Sources:** [README.md:112-128](), [docs/features/Databases.md:128-139]()

### Import Errors

**Symptom:** `ModuleNotFoundError` for Pydantic AI or Memori.

**Solution:** Ensure both packages are installed:

```bash
pip install memori pydantic-ai
```

**Sources:** [README.md:44-48]()

### Rate Limiting

**Symptom:** Augmentation warnings about rate limits.

**Solution:** Sign up for API key to increase limits:

```bash
python -m memori sign-up your-email@example.com
export MEMORI_API_KEY="your-api-key"
```

**Sources:** [README.md:221-243](), [docs/getting-started/Installation.md:86-116]()

---

# Page: Agno

# Agno

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document describes the integration between Memori and the Agno AI framework. Agno provides a unified interface to multiple LLM providers (OpenAI, Anthropic, Google, xAI), and Memori intercepts Agno's calls to capture and augment conversations. For integration with other AI frameworks, see [LangChain](#6.1) and [Pydantic AI](#6.2). For direct LLM provider integration without frameworks, see sections [4.1](#4.1) through [4.4](#4.4).

## Overview

Agno is an AI framework that abstracts multiple LLM providers behind a unified model interface. Memori integrates with Agno using a **double-wrapping architecture**: it wraps both the Agno model object and the underlying LLM provider client that Agno uses internally. This allows Memori to capture all LLM interactions regardless of which Agno model is used, while preserving Agno's API surface and behavior.

The integration supports:
- Multiple Agno model types: `OpenAIChat`, `Claude`, `Gemini`, `xAI`
- Synchronous and asynchronous operations
- Streaming and non-streaming responses
- Automatic provider detection and configuration

**Sources:** [memori/llm/_clients.py:572-715](), [README.md:192-193]()

## Integration Architecture

```mermaid
graph TB
    App["Application Code"]
    AgnoModel["agno.models.OpenAIChat<br/>agno.models.Claude<br/>agno.models.Gemini<br/>agno.models.xAI"]
    MemoriAgno["Memori Agno Wrapper"]
    
    subgraph "Double-Wrapping Pattern"
        GetClientWrapped["get_client() [wrapped]"]
        GetAsyncClientWrapped["get_async_client() [wrapped]"]
        UnderlyingClient["OpenAI/Anthropic/Google/xAI Client"]
        MemoriClientWrapper["OpenAi/Anthropic/Google/XAi Wrapper"]
    end
    
    MemoriCore["Memori Core<br/>Config/Storage/Augmentation"]
    
    App -->|"mem.llm.register(model)"| MemoriAgno
    MemoriAgno -->|"wraps"| AgnoModel
    AgnoModel -->|"original"| GetClientWrapped
    GetClientWrapped -->|"returns"| UnderlyingClient
    MemoriAgno -->|"wraps client via"| MemoriClientWrapper
    MemoriClientWrapper -->|"intercepts"| UnderlyingClient
    MemoriClientWrapper -->|"captures to"| MemoriCore
    
    style MemoriAgno fill:#e1f5ff
    style MemoriClientWrapper fill:#ffe1f5
```

**Sources:** [memori/llm/_clients.py:572-715]()

## Double-Wrapping Pattern

Memori employs a two-level wrapping strategy for Agno models:

1. **Model-Level Wrapping**: Memori intercepts the Agno model's `get_client()` and `get_async_client()` methods
2. **Client-Level Wrapping**: When these methods are called, Memori wraps the returned provider client (OpenAI, Anthropic, etc.)

This ensures that every time the Agno model retrieves its underlying client, that client is already wrapped by Memori.

```mermaid
sequenceDiagram
    participant App
    participant AgnoModel as "agno.models.OpenAIChat"
    participant MemoriAgno as "Memori Agno Wrapper"
    participant GetClient as "get_client() [wrapped]"
    participant OpenAIClient as "OpenAI Client"
    participant MemoriOpenAI as "OpenAi Wrapper"
    
    App->>MemoriAgno: mem.llm.register(openai_chat=model)
    MemoriAgno->>AgnoModel: wrap get_client()
    MemoriAgno->>AgnoModel: wrap get_async_client()
    
    Note over AgnoModel: Later, during LLM call...
    
    AgnoModel->>GetClient: get_client()
    GetClient->>AgnoModel: retrieve original client
    GetClient->>MemoriOpenAI: register(client, AGNO_FRAMEWORK_PROVIDER)
    MemoriOpenAI->>OpenAIClient: wrap methods
    GetClient-->>AgnoModel: return wrapped client
```

**Sources:** [memori/llm/_clients.py:572-715]()

## Supported Agno Models

The `Agno` class in Memori supports four model types through its `register()` method:

| Agno Model | Module Path | Underlying Client | Registration Method |
|------------|-------------|-------------------|---------------------|
| `OpenAIChat` | `agno.models.openai` | `OpenAI` | `OpenAi(config).register()` |
| `Claude` | `agno.models.anthropic` | `Anthropic` | `Anthropic(config).register()` |
| `Gemini` | `agno.models.google` | `genai.Client` | `Google(config).register()` |
| `xAI` | `agno.models.xai` | `xAI Client` | `XAi(config).register()` |

Each model type is detected using module path inspection methods like `_is_agno_openai_model()`, `_is_agno_anthropic_model()`, etc.

**Sources:** [memori/llm/_clients.py:572-715]()

## Registration Process

### OpenAI Model Registration

```mermaid
graph LR
    RegisterCall["mem.llm.register(openai_chat=model)"]
    CheckType["_is_agno_openai_model(model)"]
    GetClient["model.get_client()"]
    WrapClient["OpenAi.register(client, AGNO_FRAMEWORK_PROVIDER)"]
    WrapGetClient["Wrap model.get_client()"]
    WrapGetAsyncClient["Wrap model.get_async_client()"]
    
    RegisterCall --> CheckType
    CheckType --> GetClient
    GetClient --> WrapClient
    WrapClient --> WrapGetClient
    WrapGetClient --> WrapGetAsyncClient
```

The registration flow for `OpenAIChat`:

1. **Type Detection**: `_is_agno_openai_model()` verifies the model is from `agno.models.openai` [memori/llm/_clients.py:704-705]()
2. **Initial Client Wrapping**: Retrieves and wraps the current client [memori/llm/_clients.py:582-583]()
3. **Method Wrapping**: Wraps `get_client()` to ensure future client instances are also wrapped [memori/llm/_clients.py:585-595]()
4. **Async Support**: Wraps `get_async_client()` for async operations [memori/llm/_clients.py:597-611]()

**Sources:** [memori/llm/_clients.py:577-611]()

### Multi-Model Registration

The `Agno.register()` method accepts multiple model parameters simultaneously:

```python
def register(self, openai_chat=None, claude=None, gemini=None, xai=None):
```

This allows registering multiple Agno models in a single call. Each non-None parameter triggers its respective registration flow.

**Sources:** [memori/llm/_clients.py:573-574]()

## Usage Examples

### Basic OpenAI Model Registration

```python
from memori import Memori
from agno.models.openai import OpenAIChat
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///memori.db")
SessionLocal = sessionmaker(bind=engine)

model = OpenAIChat()
mem = Memori(conn=SessionLocal).llm.register(openai_chat=model)
mem.attribution(entity_id="user_123", process_id="agno_agent")
```

### Anthropic Claude Model

```python
from agno.models.anthropic import Claude

claude_model = Claude()
mem = Memori(conn=SessionLocal).llm.register(claude=claude_model)
mem.attribution(entity_id="user_123", process_id="claude_assistant")
```

### Google Gemini Model

```python
from agno.models.google import Gemini

gemini_model = Gemini()
mem = Memori(conn=SessionLocal).llm.register(gemini=gemini_model)
mem.attribution(entity_id="user_123", process_id="gemini_assistant")
```

### xAI Model

```python
from agno.models.xai import xAI

xai_model = xAI()
mem = Memori(conn=SessionLocal).llm.register(xai=xai_model)
mem.attribution(entity_id="user_123", process_id="xai_assistant")
```

**Sources:** [memori/llm/_clients.py:572-715](), [docs/features/llm.md:1-170]()

## Provider Detection

Each Agno model type is detected through module path inspection:

### OpenAI Detection

```python
def _is_agno_openai_model(self, model):
    return "agno.models.openai" in str(type(model).__module__)
```

Returns `True` if the model's module path contains `agno.models.openai`.

**Sources:** [memori/llm/_clients.py:704-705]()

### Anthropic Detection

```python
def _is_agno_anthropic_model(self, model):
    return "agno.models.anthropic" in str(type(model).__module__)
```

Returns `True` if the model's module path contains `agno.models.anthropic`.

**Sources:** [memori/llm/_clients.py:707-708]()

### Google Detection

```python
def _is_agno_google_model(self, model):
    return "agno.models.google" in str(type(model).__module__)
```

Returns `True` if the model's module path contains `agno.models.google`.

**Sources:** [memori/llm/_clients.py:710-711]()

### xAI Detection

```python
def _is_agno_xai_model(self, model):
    return "agno.models.xai" in str(type(model).__module__)
```

Returns `True` if the model's module path contains `agno.models.xai`.

**Sources:** [memori/llm/_clients.py:713-714]()

## Technical Implementation

### Agno Class Structure

The `Agno` class extends `BaseClient` and implements a single public method:

```
class Agno(BaseClient)
├── register(openai_chat, claude, gemini, xai)
├── _is_agno_openai_model(model)
├── _is_agno_anthropic_model(model)
├── _is_agno_google_model(model)
└── _is_agno_xai_model(model)
```

**Sources:** [memori/llm/_clients.py:572-715]()

### Configuration and Provider Constants

When registering an Agno model, the framework provider is set to `AGNO_FRAMEWORK_PROVIDER`, and the specific LLM provider constant is determined by the model type:

| Agno Model | Framework Provider | LLM Provider |
|------------|-------------------|--------------|
| OpenAIChat | `AGNO_FRAMEWORK_PROVIDER` | `OPENAI_LLM_PROVIDER` |
| Claude | `AGNO_FRAMEWORK_PROVIDER` | `ATHROPIC_LLM_PROVIDER` |
| Gemini | `AGNO_FRAMEWORK_PROVIDER` | `AGNO_GOOGLE_LLM_PROVIDER` |
| xAI | `AGNO_FRAMEWORK_PROVIDER` | `XAI_LLM_PROVIDER` |

These constants are used throughout Memori's payload formatting and storage operations to correctly attribute the source of LLM interactions.

**Sources:** [memori/llm/_clients.py:11-25]()

### Client Wrapper Delegation

Each Agno model type delegates to its corresponding Memori client wrapper:

```mermaid
graph TB
    AgnoOpenAI["Agno.register(openai_chat)"]
    AgnoClaude["Agno.register(claude)"]
    AgnoGemini["Agno.register(gemini)"]
    AgnoXAI["Agno.register(xai)"]
    
    OpenAiWrapper["OpenAi(config).register()"]
    AnthropicWrapper["Anthropic(config).register()"]
    GoogleWrapper["Google(config).register()"]
    XAiWrapper["XAi(config).register()"]
    
    AgnoOpenAI --> OpenAiWrapper
    AgnoClaude --> AnthropicWrapper
    AgnoGemini --> GoogleWrapper
    AgnoXAI --> XAiWrapper
    
    OpenAiWrapper --> MemoriCore["Memori Core<br/>Invoke/InvokeAsync/InvokeAsyncIterator"]
    AnthropicWrapper --> MemoriCore
    GoogleWrapper --> MemoriCore
    XAiWrapper --> MemoriCore
```

**Sources:** [memori/llm/_clients.py:577-701]()

### Wrapped Method Preservation

When wrapping an Agno model, Memori stores the original methods to prevent multiple wrapping:

```python
if not hasattr(openai_chat, "_memori_original_get_client"):
    original_get_client = openai_chat.get_client
    openai_chat._memori_original_get_client = original_get_client
```

This pattern ensures:
1. The original method is preserved as `_memori_original_get_client`
2. Multiple `register()` calls are idempotent
3. The original functionality remains accessible if needed

**Sources:** [memori/llm/_clients.py:585-595]()

### Async Client Support

For models that support async operations, Memori wraps both sync and async client retrieval:

```python
if hasattr(openai_chat, "get_async_client"):
    original_get_async_client = openai_chat.get_async_client
    openai_chat._memori_original_get_async_client = original_get_async_client
    
    def wrapped_get_async_client():
        client = openai_chat._memori_original_get_async_client()
        openai_wrapper.register(client, _provider=AGNO_FRAMEWORK_PROVIDER)
        return client
    
    openai_chat.get_async_client = wrapped_get_async_client
```

This ensures async operations are captured identically to sync operations.

**Sources:** [memori/llm/_clients.py:597-611]()

### Google Gemini Special Handling

The Google Gemini integration uses `AGNO_GOOGLE_LLM_PROVIDER` instead of the standard `GOOGLE_LLM_PROVIDER` to distinguish Agno-mediated calls from direct Google SDK calls. This is set in the `Google` wrapper when the framework provider is `AGNO_FRAMEWORK_PROVIDER`:

```python
llm_provider = (
    AGNO_GOOGLE_LLM_PROVIDER
    if _provider == AGNO_FRAMEWORK_PROVIDER
    else GOOGLE_LLM_PROVIDER
)
```

**Sources:** [memori/llm/_clients.py:102-106]()

## Error Handling

The `Agno.register()` method validates input parameters:

```python
if openai_chat is None and claude is None and gemini is None and xai is None:
    raise RuntimeError("Agno::register called without model")
```

For each model type, if the detection method fails, a descriptive error is raised:

```python
if not self._is_agno_openai_model(openai_chat):
    raise RuntimeError(
        "model provided is not instance of agno.models.openai.OpenAIChat"
    )
```

**Sources:** [memori/llm/_clients.py:574-581]()

---

# Page: Advanced Features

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

# Page: Advanced Augmentation

# Advanced Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [memori/__init__.py](memori/__init__.py)
- [memori/_config.py](memori/_config.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



## Purpose and Scope

This document explains the Advanced Augmentation system, a core component of Memori that extracts structured information from LLM conversations and enriches memories in the background. It covers the augmentation pipeline, memory enhancement types, the Advanced Augmentation API service, authentication, and rate limiting.

For information about manually retrieving augmented memories, see [Recall API](#7.2). For details on semantic triples and knowledge graph construction, see [Knowledge Graph](#7.3). For embedding generation and vector search mechanics, see [Vector Search and Embeddings](#7.4).

---

## Overview

Advanced Augmentation is Memori's background intelligence system that transforms raw conversational data into structured, searchable memories. When an LLM conversation occurs, the messages are immediately stored in the database with zero latency. Afterward, an asynchronous augmentation process analyzes the conversation and extracts eight types of structured information, generates vector embeddings, and builds knowledge graph triples.

The system operates on a **zero-latency architecture**: user-facing LLM calls are never blocked or delayed by augmentation processing. All extraction, analysis, and enhancement occurs in background threads after the LLM response has been returned to the user.

**Key characteristics:**
- Asynchronous background processing
- Extracts 8 types of memory enhancements
- Generates 768-dimensional embeddings using `all-mpnet-base-v2`
- Builds semantic triples for knowledge graph
- Powered by remote Advanced Augmentation API service
- Freemium model with rate limiting

Sources: [README.md:50-60](), [docs/advanced-augmentation.md:1-109](), [memori/__init__.py:26-44]()

---

## System Architecture

### Augmentation Manager

```mermaid
graph TB
    subgraph "Memori Core"
        Config["Config"]
        StorageManager["StorageManager"]
        AugmentationManager["AugmentationManager<br/>memori/memory/augmentation"]
    end
    
    subgraph "LLM Wrappers"
        OpenAI["OpenAI Wrapper"]
        Anthropic["Anthropic Wrapper"]
        Google["Google Wrapper"]
    end
    
    subgraph "Storage Layer"
        DB[("Database<br/>memori_conversation<br/>memori_conversation_message")]
    end
    
    subgraph "Augmentation Pipeline"
        Trigger["Background Trigger<br/>Post-Storage"]
        NER["Named Entity<br/>Recognition"]
        Extract["Memory Extraction<br/>Facts/Preferences/Skills"]
        API["Advanced Augmentation API<br/>api.memorilabs.ai"]
    end
    
    subgraph "Output Tables"
        EntityFact["memori_entity_fact"]
        ProcessAttr["memori_process_attribute"]
        KG["memori_knowledge_graph<br/>memori_subject<br/>memori_predicate<br/>memori_object"]
    end
    
    OpenAI --> StorageManager
    Anthropic --> StorageManager
    Google --> StorageManager
    
    StorageManager --> DB
    DB -.->|Async| Trigger
    
    Trigger --> AugmentationManager
    AugmentationManager --> NER
    NER --> Extract
    Extract --> API
    API --> AugmentationManager
    
    AugmentationManager --> EntityFact
    AugmentationManager --> ProcessAttr
    AugmentationManager --> KG
    
    Config -.->|MEMORI_API_KEY| API
```

The `AugmentationManager` class is initialized in [memori/__init__.py:44]() and coordinates the entire augmentation pipeline. It monitors the storage layer for newly captured conversations and triggers background processing without blocking the user-facing response path.

Sources: [memori/__init__.py:26-44](), [docs/advanced-augmentation.md:8-26]()

---

## Memory Enhancement Types

Advanced Augmentation extracts eight types of structured information from conversations, scoped to either the **entity** (user/person/place/thing) or **process** (agent/application/bot):

### Entity-Scoped Memories

| Type | Description | Example | Table |
|------|-------------|---------|-------|
| **Facts** | Objective, verifiable information about the entity | "I use PostgreSQL for all my projects" | `memori_entity_fact` |
| **Preferences** | Subjective choices and likes | "I prefer functional programming over OOP" | `memori_entity_preference` |
| **People** | Relationships and connections | "My manager is Sarah Johnson" | `memori_entity_person` |
| **Events** | Significant occurrences with temporal context | "Launched my startup in March 2024" | `memori_entity_event` |

### Process-Scoped Memories

| Type | Description | Example | Table |
|------|-------------|---------|-------|
| **Skills** | Capabilities and knowledge areas the process demonstrates | "Can generate SQL queries from natural language" | `memori_process_skill` |
| **Rules** | Operating constraints and guidelines | "Always validate user input before database writes" | `memori_process_rule` |
| **Attributes** | Process characteristics and typical topics | "Specializes in Python code generation" | `memori_process_attribute` |
| **Relationships** | Connections between entities | "user_123 reports to user_456" | `memori_entity_relationship` |

Each memory type includes:
- **Content**: The extracted information as natural language
- **Embedding**: 768-dimensional vector for semantic search
- **Metadata**: Creation timestamp, mention count, last mentioned timestamp
- **Attribution**: Entity/process/session IDs

Sources: [README.md:200-218](), [docs/advanced-augmentation.md:54-71]()

---

## The Augmentation Pipeline

### End-to-End Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Wrapper as "LLM Wrapper"
    participant Storage as "StorageManager"
    participant DB as "Database"
    participant Aug as "AugmentationManager"
    participant API as "Advanced Augmentation<br/>API Service"
    
    Note over User,API: Phase 1: Capture (Zero Latency)
    User->>Wrapper: client.chat.completions.create()
    Wrapper->>Storage: store_message()
    Storage->>DB: INSERT memori_conversation_message
    Wrapper->>User: Return LLM response
    
    Note over Storage,API: Phase 2: Background Processing
    Storage-->>Aug: Async trigger
    Aug->>Aug: Named Entity Recognition
    Aug->>Aug: Extract semantic triples
    Aug->>API: POST /augment
    Note over API: Extraction & Analysis:<br/>- Facts<br/>- Preferences<br/>- Skills<br/>- Rules<br/>- Events<br/>- Attributes
    API-->>Aug: Enhanced memories
    
    Aug->>Aug: Generate embeddings<br/>all-mpnet-base-v2
    Aug->>DB: INSERT memori_entity_fact
    Aug->>DB: INSERT memori_process_attribute
    Aug->>DB: INSERT memori_knowledge_graph
    
    Note over User,API: Phase 3: Future Retrieval
    User->>Wrapper: Next LLM call
    Wrapper->>Storage: Semantic search (FAISS)
    Storage->>DB: Query with embeddings
    DB-->>Wrapper: Top N relevant facts
    Wrapper->>Wrapper: Inject into system prompt
```

### Processing Steps

1. **Conversation Capture** (Synchronous)
   - LLM wrapper intercepts outbound call
   - Messages immediately persisted to `memori_conversation_message`
   - Response returned to user without waiting for augmentation

2. **Async Trigger** (Non-blocking)
   - Storage layer signals new conversation available
   - `AugmentationManager` receives notification
   - Processing begins in background thread

3. **Named Entity Recognition**
   - Extract subjects, predicates, objects
   - Identify key entities mentioned in conversation
   - Store as semantic triples in knowledge graph tables

4. **Advanced Augmentation API Call**
   - Send conversation to remote API service
   - Service analyzes text using specialized LLM prompts
   - Returns categorized memories (facts, preferences, skills, etc.)

5. **Embedding Generation**
   - Convert extracted memories to text
   - Generate 768-dimensional vectors using `sentence-transformers`
   - Model: `all-mpnet-base-v2`

6. **Storage**
   - Write to appropriate tables based on memory type
   - Include embeddings for semantic search
   - Update mention counts and timestamps for existing memories

Sources: [docs/advanced-augmentation.md:7-97](), [README.md:52-60]()

---

## Advanced Augmentation API Service

The Advanced Augmentation API is a hosted service that provides the intelligence for memory extraction. It accepts conversation data and returns structured, categorized memories.

### Service Endpoint

The API service is hosted at `https://api.memorilabs.ai` and is called by the `AugmentationManager` during background processing. The service uses specialized LLM prompts to analyze conversations and extract the eight memory enhancement types.

### Request Flow

```mermaid
graph LR
    AugMgr["AugmentationManager"]
    APIClient["memori/api/<br/>API Client"]
    Service["api.memorilabs.ai<br/>Advanced Augmentation<br/>Service"]
    
    AugMgr -->|"Conversation data"| APIClient
    APIClient -->|"POST /augment<br/>Headers:<br/>- Authorization<br/>- X-IP-Address"| Service
    Service -->|"Extracted memories<br/>JSON response"| APIClient
    APIClient -->|"Structured data"| AugMgr
```

### Authentication Methods

The service supports two authentication modes:

1. **IP-Based (Free Tier)**
   - No API key required
   - Rate limited by IP address
   - Suitable for development and small deployments

2. **API Key (Increased Limits)**
   - Requires registration and API key
   - Higher rate limits
   - Enterprise options available

Sources: [README.md:200-233](), [memori/__init__.py:36-37]()

---

## Authentication and API Keys

### Obtaining an API Key

There are two methods to sign up for an Advanced Augmentation API key:

**Method 1: CLI Command**
```bash
python -m memori sign-up <email_address>
```

**Method 2: Web Portal**
Visit [https://app.memorilabs.ai/signup](https://app.memorilabs.ai/signup)

After registration, you will receive an API key via email. The service is **always free for developers**.

### Setting the API Key

Configure authentication by setting the `MEMORI_API_KEY` environment variable:

```bash
export MEMORI_API_KEY=your_api_key_here
```

The `Memori` class automatically reads this environment variable during initialization [memori/__init__.py:36]():

```python
self.config.api_key = os.environ.get("MEMORI_API_KEY", None)
```

### Enterprise Mode

For enterprise deployments with custom rate limits or on-premise API hosting, set:

```bash
export MEMORI_ENTERPRISE=1
```

This is read at [memori/__init__.py:37]():

```python
self.config.enterprise = os.environ.get("MEMORI_ENTERPRISE", "0") == "1"
```

Sources: [README.md:221-233](), [memori/__init__.py:36-37](), [docs/cli.md:54-59]()

---

## Rate Limits and Quota Management

### Rate Limiting Tiers

| Tier | Authentication | Rate Limit | Cost | Use Case |
|------|----------------|------------|------|----------|
| **Free (IP-based)** | None | Lower limits per IP | Free | Development, prototyping |
| **Developer** | API Key | Increased limits | Free | Production development |
| **Enterprise** | API Key + Flag | Custom limits | Contact sales | High-volume production |

### Checking Your Quota

Use the CLI to check current usage and remaining quota:

```bash
python -m memori quota
```

This command displays:
- Current usage
- Remaining quota for current period
- Reset date/time
- Tier information

You can also check quota via the web portal at [https://memorilabs.ai/](https://memorilabs.ai/).

### Quota Exceeded Handling

When rate limits are exceeded, the `AugmentationManager` gracefully degrades:
1. Conversations are still captured and stored
2. Augmentation requests are queued or skipped
3. System continues operating without augmented memories
4. Email notification sent to API key owner

The `QuotaExceededError` exception is available in the public API [memori/__init__.py:30]() for explicit quota handling:

```python
from memori import QuotaExceededError

try:
    # Memori operations
except QuotaExceededError:
    # Handle quota exceeded gracefully
```

Sources: [README.md:235-246](), [docs/cli.md:37-43](), [memori/__init__.py:19-30]()

---

## Integration with Memori Core

### Initialization

The `AugmentationManager` is instantiated as part of the `Memori` class initialization [memori/__init__.py:44]():

```python
self.config.augmentation = AugmentationManager(self.config).start(conn)
```

This occurs after the `StorageManager` is initialized, ensuring database connectivity is established before augmentation begins.

### Attribution Requirement

Advanced Augmentation requires proper attribution to function. Memories cannot be created without specifying `entity_id` and `process_id`:

```python
mem.attribution(entity_id="user-123", process_id="my-chatbot")
```

Without attribution, the augmentation pipeline cannot properly scope memories to entities and processes, and extraction will not occur.

### Session Management

Sessions group related conversations together. The `AugmentationManager` uses session boundaries to determine context windows for memory extraction:

```python
# Start new session (new conversation group)
mem.new_session()

# Or set specific session
mem.set_session(session_id)
```

Sessions are auto-generated by default [memori/__init__.py:38]():

```python
self.config.session_id = uuid4()
```

Sources: [memori/__init__.py:33-91](), [docs/advanced-augmentation.md:83-92]()

---

## Database Schema

### Core Augmentation Tables

```mermaid
erDiagram
    memori_entity ||--o{ memori_entity_fact : "has"
    memori_entity ||--o{ memori_entity_preference : "has"
    memori_entity ||--o{ memori_entity_event : "has"
    memori_entity ||--o{ memori_entity_person : "knows"
    
    memori_process ||--o{ memori_process_skill : "has"
    memori_process ||--o{ memori_process_rule : "has"
    memori_process ||--o{ memori_process_attribute : "has"
    
    memori_conversation ||--o{ memori_conversation_message : "contains"
    memori_session ||--o{ memori_conversation : "groups"
    
    memori_knowledge_graph ||--|| memori_subject : "references"
    memori_knowledge_graph ||--|| memori_predicate : "references"
    memori_knowledge_graph ||--|| memori_object : "references"
    
    memori_entity_fact {
        int id PK
        int entity_id FK
        text content
        bytea embedding
        int mention_count
        timestamp last_mentioned_at
        timestamp created_at
    }
    
    memori_process_attribute {
        int id PK
        int process_id FK
        text content
        bytea embedding
        timestamp created_at
    }
    
    memori_knowledge_graph {
        int id PK
        int subject_id FK
        int predicate_id FK
        int object_id FK
        int conversation_id FK
    }
```

### Storage Creation

The schema is created or updated by calling:

```python
Memori(conn=db_session_factory).config.storage.build()
```

This method:
- Creates all required tables if they don't exist
- Runs automatic migrations for version upgrades
- Ensures indexes are properly configured
- Sets up foreign key relationships

Sources: [docs/advanced-augmentation.md:32-96](), [README.md:113-118]()

---

## Performance Characteristics

### Zero-Latency Design

The augmentation architecture ensures that LLM interactions never experience added latency:

1. **Synchronous Path** (fast): Message storage → Return response
2. **Asynchronous Path** (slow): Background augmentation → Enhanced memories

Typical timing:
- Message storage: 1-5ms
- LLM response: 500-2000ms (unchanged)
- Background augmentation: 1-5 seconds (non-blocking)

### Caching and Optimization

The `setup` command pre-caches data for optimal first-run performance:

```bash
python -m memori setup
```

Without this, the first execution downloads the `all-mpnet-base-v2` model (~450MB) which slows initial startup. The setup command is optional but recommended [README.md:103-110]().

### Deduplication

The augmentation pipeline automatically deduplicates memories:
- Semantic triples are deduplicated by subject-predicate-object
- Facts are merged when similar content detected
- Mention counts incremented for repeated information
- Knowledge graph edges deduplicated

Sources: [README.md:50-60](), [README.md:103-110](), [docs/advanced-augmentation.md:72-81]()

---

## CLI Management Commands

### Setup Command

Prepare the environment for optimal performance:

```bash
python -m memori setup
```

This command:
- Downloads and caches the embedding model
- Prepares necessary data structures
- Validates API connectivity

Sources: [docs/cli.md:45-51]()

### Sign-Up Command

Register for an API key:

```bash
python -m memori sign-up <email_address>
```

Example:
```bash
python -m memori sign-up developer@example.com
```

Sources: [docs/cli.md:54-59](), [README.md:221-225]()

### Quota Command

Check current usage and limits:

```bash
python -m memori quota
```

Output includes:
- Current period usage
- Remaining quota
- Rate limit tier
- Reset timestamp

Sources: [docs/cli.md:37-43](), [README.md:235-246]()

---

## Best Practices

### When to Use Advanced Augmentation

**Ideal Use Cases:**
- Chatbots with returning users
- Multi-session applications requiring context continuity
- Personalized AI assistants
- Agentic workflows with complex state
- Building long-term user relationships

**Not Recommended For:**
- Single-use, ephemeral interactions
- Completely anonymous users without entity attribution
- Real-time streaming applications where context doesn't persist

### Attribution Strategy

Always set attribution before capturing conversations:

```python
mem = Memori(conn=Session)
mem.attribution(entity_id="user-123", process_id="chatbot-v2")
mem.openai.register(client)
```

**Entity ID recommendations:**
- Use stable, persistent identifiers (user IDs, not session IDs)
- Max 100 characters
- Avoid PII in production logs

**Process ID recommendations:**
- Use descriptive names for different agents/bots
- Version your process IDs (e.g., `"support-bot-v2"`)
- Separate by functionality, not by deployment

### Session Boundaries

Define clear session boundaries for optimal memory extraction:

```python
# Start new session when topic changes significantly
if new_conversation_topic:
    mem.new_session()

# Or when user explicitly starts fresh
if user_says_goodbye:
    mem.new_session()
```

Sources: [docs/advanced-augmentation.md:98-105](), [README.md:73-100]()

---

## Troubleshooting

### Common Issues

**Problem: No memories being created**
- Check attribution is set: `mem.attribution(entity_id="...", process_id="...")`
- Verify database schema is built: `mem.config.storage.build()`
- Check quota: `python -m memori quota`

**Problem: Slow first execution**
- Run setup command: `python -m memori setup`
- Ensure internet connectivity for model download

**Problem: Rate limit exceeded**
- Sign up for API key: `python -m memori sign-up <email>`
- Set environment variable: `export MEMORI_API_KEY=...`
- Check quota: `python -m memori quota`

**Problem: Missing embeddings**
- Verify `sentence-transformers` is installed
- Check model cache directory permissions
- Re-run setup: `python -m memori setup`

Sources: [README.md:103-110](), [README.md:221-246]()

---

# Page: Recall API

# Recall API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/locomo/_run_impl.py](benchmarks/locomo/_run_impl.py)
- [memori/memory/recall.py](memori/memory/recall.py)
- [memori/search/__init__.py](memori/search/__init__.py)
- [memori/search/_api.py](memori/search/_api.py)
- [memori/search/_core.py](memori/search/_core.py)
- [memori/search/_types.py](memori/search/_types.py)
- [tests/memory/test_recall.py](tests/memory/test_recall.py)
- [tests/memory/test_recall_eval_harness.py](tests/memory/test_recall_eval_harness.py)
- [tests/test_search.py](tests/test_search.py)

</details>



This document covers the Recall API for manual, programmatic memory retrieval in Memori. The Recall API provides semantic search capabilities over stored memories using vector embeddings and FAISS indexing.

For information about automatic memory injection during LLM calls, see the automatic recall behavior described in [Basic Usage](#2.3). For details about the underlying embedding generation and vector storage, see [Vector Search and Embeddings](#7.4). For information about how memories are extracted and stored, see [Advanced Augmentation](#7.1).

## Purpose and Scope

The Recall API enables explicit, on-demand retrieval of stored memories through semantic search. While Memori automatically injects relevant context into LLM calls by default, the Recall API provides programmatic access to memories for:

- Building custom context for specific prompts
- Displaying memories to users in application UIs
- Debugging what the system has learned about entities and processes
- Integrating memories into non-LLM workflows
- Implementing custom filtering or ranking logic

Sources: [memori/__init__.py:90-91](), [docs/getting-started/basic-usage.md:169-189]()

## Automatic vs Manual Recall

Memori operates in two recall modes that serve different purposes:

| Aspect | Automatic Recall | Manual Recall |
|--------|------------------|---------------|
| **Trigger** | Intercepts all LLM calls automatically | Explicit `mem.recall()` method call |
| **Use Case** | Natural conversations with context | Custom workflows, UI display, debugging |
| **Code Required** | None (default behavior) | `mem.recall(query, limit)` |
| **When to Use** | Most production applications | Explicit memory access needed |
| **Performance** | Optimized and transparent | On-demand, as needed |
| **Context Injection** | Automatically adds to system prompt | Returns raw fact data for custom handling |

**Best Practice**: Use automatic recall for conversational AI applications. Use manual recall only when you need explicit memory access for custom features, debugging, or non-LLM integrations.

Sources: [docs/getting-started/basic-usage.md:110-142]()

## API Surface

The Recall API is exposed as a single method on the `Memori` class instance.

### Method Signature

```python
def recall(self, query: str, limit: int = 5):
    return Recall(self.config).search_facts(query, limit)
```

**Parameters:**
- `query` (str): The search query text to find relevant memories
- `limit` (int, optional): Maximum number of results to return. Default: 5

**Returns:** List of fact dictionaries containing memory content, similarity scores, and metadata

Sources: [memori/__init__.py:90-91]()

### Basic Usage Example

```python
from memori import Memori

# Initialize and configure
mem = Memori(conn=db_session_factory)
mem.attribution(entity_id="user_123", process_id="my_app")

# Manual recall - semantic search over stored facts
results = mem.recall("What are my coding preferences?", limit=5)

# Process results
for fact in results:
    print(f"Fact: {fact['content']}")
    print(f"Similarity: {fact['similarity']:.4f}")
    print(f"Created: {fact['created_at']}")
```

Sources: [docs/getting-started/basic-usage.md:173-181]()

## Recall Architecture

### Component Interaction Diagram

```mermaid
graph TB
    MemoriInstance["Memori Instance<br/>(memori/__init__.py)"]
    RecallMethod["recall(query, limit)<br/>Line 90-91"]
    RecallClass["Recall Class<br/>(memori/memory/recall.py)"]
    SearchFacts["search_facts(query, limit)"]
    Config["Config Object<br/>(self.config)"]
    EmbedService["Embedding Service<br/>sentence-transformers"]
    FAISSIndex["FAISS Vector Index<br/>Cosine Similarity"]
    StorageManager["Storage Manager<br/>(self.config.storage)"]
    EntityFacts["memori_entity_fact<br/>Table"]
    
    MemoriInstance -->|"mem.recall()"| RecallMethod
    RecallMethod -->|"Recall(self.config)"| RecallClass
    RecallClass -->|"calls"| SearchFacts
    RecallMethod -->|"passes"| Config
    SearchFacts -->|"1. Embed query"| EmbedService
    SearchFacts -->|"2. Vector search"| FAISSIndex
    SearchFacts -->|"3. Fetch facts"| StorageManager
    StorageManager -->|"retrieves from"| EntityFacts
    FAISSIndex -->|"returns indices"| SearchFacts
    SearchFacts -->|"returns List[Dict]"| MemoriInstance
```

Sources: [memori/__init__.py:27](), [memori/__init__.py:90-91]()

## Semantic Search Process

The Recall API implements semantic similarity search through a multi-stage pipeline:

### Search Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Memori as Memori.recall()
    participant Recall as Recall Class
    participant Embed as Embedding Service<br/>all-mpnet-base-v2
    participant FAISS as FAISS Index
    participant Storage as Storage Manager
    participant DB as Database<br/>memori_entity_fact
    
    App->>Memori: recall("coding preferences", limit=5)
    Memori->>Recall: Recall(config).search_facts(query, limit)
    Recall->>Recall: Validate attribution<br/>(entity_id must be set)
    
    Note over Recall,Embed: Stage 1: Query Embedding
    Recall->>Embed: encode(query)
    Embed->>Embed: Transform to 768-dim vector
    Embed-->>Recall: query_vector[768]
    
    Note over Recall,FAISS: Stage 2: Vector Search
    Recall->>FAISS: search(query_vector, k=limit)
    FAISS->>FAISS: Cosine similarity across all vectors
    FAISS-->>Recall: Top K indices + distances
    
    Note over Recall,DB: Stage 3: Fact Retrieval
    Recall->>Storage: get_facts_by_indices(indices)
    Storage->>DB: SELECT * FROM memori_entity_fact<br/>WHERE id IN (...)
    DB-->>Storage: fact rows
    Storage-->>Recall: fact records
    
    Note over Recall: Stage 4: Result Assembly
    Recall->>Recall: Combine facts with similarity scores
    Recall-->>Memori: List[Dict] with content, similarity, metadata
    Memori-->>App: search results
```

Sources: [docs/getting-started/basic-usage.md:184-188]()

### Stage Details

**Stage 1: Query Embedding**
The query string is transformed into a 768-dimensional vector using the `all-mpnet-base-v2` sentence transformer model. This model is the same one used to embed facts during Advanced Augmentation, ensuring semantic compatibility.

**Stage 2: Vector Search**
The query vector is compared against all stored fact embeddings using FAISS (Facebook AI Similarity Search). FAISS performs efficient approximate nearest neighbor search using cosine similarity as the distance metric. Results are ranked by similarity score (0.0 to 1.0, where 1.0 is identical).

**Stage 3: Fact Retrieval**
The indices returned by FAISS are used to fetch the corresponding fact records from the `memori_entity_fact` table. Only facts attributed to the current `entity_id` are searched, ensuring data isolation.

**Stage 4: Result Assembly**
Facts are combined with their similarity scores and metadata, then returned as a list of dictionaries sorted by relevance.

Sources: [docs/getting-started/basic-usage.md:184-188](), [docs/advanced-augmentation.md:53-63]()

## Result Structure

The `recall()` method returns a list of dictionaries, each representing a retrieved fact with associated metadata.

### Result Schema

```python
[
    {
        "content": str,           # The fact text content
        "similarity": float,      # Cosine similarity score (0.0 - 1.0)
        "created_at": datetime,   # When fact was first created
        "updated_at": datetime,   # Last time fact was mentioned
        "mention_count": int,     # Number of times fact appeared
        "entity_id": str,         # Attribution: which entity
        "process_id": str,        # Attribution: which process created it
    },
    # ... up to 'limit' facts
]
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `content` | str | The extracted fact text as stored in `memori_entity_fact` |
| `similarity` | float | Cosine similarity between query and fact embeddings (higher = more relevant) |
| `created_at` | datetime | Timestamp when the fact was first extracted and stored |
| `updated_at` | datetime | Timestamp when the fact was last reinforced or mentioned |
| `mention_count` | int | Number of times this fact has appeared across conversations |
| `entity_id` | str | The entity (user/person/thing) this fact is attributed to |
| `process_id` | str | The process (agent/app) that extracted this fact |

**Note**: The `similarity` field is critical for determining relevance. Values above 0.7 typically indicate strong semantic similarity, while values below 0.5 may be only tangentially related.

Sources: [docs/getting-started/basic-usage.md:176-180](), [docs/advanced-augmentation.md:53-63]()

## Attribution and Scoping

Recall searches are automatically scoped to the current attribution context.

### Attribution Requirements Diagram

```mermaid
graph TD
    RecallCall["mem.recall(query, limit)"]
    CheckAttribution{"config.entity_id<br/>is set?"}
    SearchScope["Search Scope:<br/>memori_entity_fact WHERE<br/>entity_id = config.entity_id"]
    NoAttribution["RuntimeError:<br/>'entity_id required for recall'"]
    ExecuteSearch["Execute semantic search<br/>within scope"]
    ReturnResults["Return filtered results"]
    
    RecallCall --> CheckAttribution
    CheckAttribution -->|"Yes"| SearchScope
    CheckAttribution -->|"No"| NoAttribution
    SearchScope --> ExecuteSearch
    ExecuteSearch --> ReturnResults
```

### Attribution Behavior

**Required Attribute**: `entity_id` must be set via `mem.attribution(entity_id=...)` before calling `recall()`. This ensures searches only return facts belonging to the specified entity.

**Optional Attribute**: `process_id` is not required for recall, but when set, it can influence which facts are prioritized based on the process's typical interaction patterns.

**Session Independence**: Unlike automatic recall (which considers current session context), manual recall searches across all sessions for the given entity. This provides access to the entity's complete memory history.

Example:

```python
# This will raise an error - no attribution set
mem = Memori(conn=db_session_factory)
results = mem.recall("preferences")  # RuntimeError

# Correct usage - attribution set
mem.attribution(entity_id="user_123")
results = mem.recall("preferences")  # Works - searches user_123's facts

# Switch entity context
mem.attribution(entity_id="user_456")
results = mem.recall("preferences")  # Searches user_456's facts instead
```

Sources: [memori/__init__.py:63-79](), [docs/advanced-augmentation.md:86-92]()

## Database Schema Integration

The Recall API queries the `memori_entity_fact` table, which is created by the storage manager during schema initialization.

### Storage Schema for Recall

```mermaid
erDiagram
    memori_entity_fact {
        uuid id PK
        varchar entity_id FK
        varchar content
        vector embedding_768
        integer mention_count
        timestamp created_at
        timestamp updated_at
    }
    
    memori_entity {
        varchar id PK
        timestamp created_at
    }
    
    FAISS_Index {
        string index_type
        int dimension
        string metric
    }
    
    memori_entity ||--o{ memori_entity_fact : "has_facts"
    memori_entity_fact ||--|| FAISS_Index : "embedded_in"
```

**Key Relationships:**
- Each `memori_entity` can have many `memori_entity_fact` records
- Each fact's `embedding_768` column stores the 768-dimensional vector
- FAISS maintains an in-memory index over these embeddings for fast similarity search
- The `mention_count` field tracks fact reinforcement over time

**Storage Build**: The schema is created via `mem.config.storage.build()`, which must be run before any recall operations can succeed.

Sources: [docs/advanced-augmentation.md:53-63](), [docs/advanced-augmentation.md:94-96](), [README.md:114-118]()

## Performance Considerations

### Search Performance Characteristics

| Aspect | Details |
|--------|---------|
| **Search Time** | O(log n) for FAISS approximate search, where n = number of facts |
| **Memory Usage** | FAISS index loaded in-memory; scales with total fact count |
| **Embedding Cost** | Query embedding computed on every call (~10-50ms) |
| **Database I/O** | Single query to fetch fact records by indices |
| **Scalability** | FAISS scales to millions of vectors efficiently |

### Optimization Strategies

**1. Limit Parameter Tuning**
Setting an appropriate `limit` reduces both FAISS search time and database fetching overhead. The default value of 5 balances relevance with performance.

```python
# Fast - returns top 5 most relevant facts
results = mem.recall("preferences", limit=5)

# Slower - returns top 20, may include less relevant results
results = mem.recall("preferences", limit=20)
```

**2. Attribution Scoping**
Recall automatically scopes searches to the current `entity_id`, which reduces the search space. Entities with fewer facts will have faster searches.

**3. Embedding Caching**
The embedding model (`all-mpnet-base-v2`) is loaded once and reused across all recall calls. Running `python -m memori setup` pre-caches the model for faster first-run performance.

**4. FAISS Index Type**
Memori uses FAISS with cosine similarity. For very large fact stores (millions of facts), advanced FAISS index types (e.g., IVF, HNSW) could be configured for better performance.

Sources: [README.md:104-110](), [pyproject.toml:32]()

## Example Use Cases

### Use Case 1: Custom Context Building

```python
# Retrieve specific memories to build targeted context
preferences = mem.recall("code style preferences", limit=3)
constraints = mem.recall("project constraints", limit=3)

# Build custom prompt with selected memories
context = "\n".join([f"- {fact['content']}" for fact in preferences + constraints])
custom_prompt = f"Given these user preferences:\n{context}\n\nNow help with: {user_query}"
```

### Use Case 2: Memory UI Display

```python
# Build a "What I Know About You" feature
all_facts = mem.recall("everything", limit=20)

for fact in all_facts:
    ui.display_card(
        content=fact['content'],
        confidence=f"{fact['similarity']:.0%}",
        last_updated=fact['updated_at'],
        mention_count=fact['mention_count']
    )
```

### Use Case 3: Debugging and Inspection

```python
# Debug what the system learned from a conversation
mem.attribution(entity_id="test_user_001")

# Check for specific fact
results = mem.recall("favorite programming language", limit=1)
if results:
    print(f"System learned: {results[0]['content']}")
    print(f"Confidence: {results[0]['similarity']:.2f}")
else:
    print("No matching facts found - fact may not have been extracted")
```

### Use Case 4: Non-LLM Workflow Integration

```python
# Use memories to personalize a recommendation engine
user_preferences = mem.recall("product preferences", limit=10)

# Extract preference keywords for filtering
preference_keywords = [fact['content'] for fact in user_preferences if fact['similarity'] > 0.7]

# Use in recommendation algorithm
recommended_products = recommendation_engine.filter(keywords=preference_keywords)
```

Sources: [docs/getting-started/basic-usage.md:122-140]()

## Error Handling

### Common Errors and Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `RuntimeError: entity_id required` | `mem.attribution()` not called | Call `mem.attribution(entity_id="...")` before recall |
| `RuntimeError: No connection factory` | Database connection not provided | Pass `conn` parameter to `Memori(conn=...)` |
| Empty results list `[]` | No matching facts found | Lower similarity threshold or check if facts exist |
| `ModuleNotFoundError: sentence-transformers` | Missing dependency | Run `pip install memori` to ensure all dependencies installed |

**Graceful Handling Example:**

```python
try:
    results = mem.recall(query, limit=5)
    if not results:
        print("No memories found matching your query")
    else:
        # Process results
        for fact in results:
            print(fact['content'])
except RuntimeError as e:
    if "entity_id" in str(e):
        print("Error: Must set attribution before recall")
        mem.attribution(entity_id="user_123")
    else:
        raise
```

Sources: [memori/__init__.py:58-61](), [memori/__init__.py:63-79]()

## Relationship to Other Systems

The Recall API integrates with multiple Memori subsystems:

```mermaid
graph LR
    RecallAPI["Recall API<br/>(memori/__init__.py:90-91)"]
    AdvAug["Advanced Augmentation<br/>(memori/memory/augmentation)"]
    VectorEmbed["Vector Embeddings<br/>(sentence-transformers)"]
    FAISS["FAISS Search<br/>(faiss-cpu)"]
    Storage["Storage Manager<br/>(memori/storage)"]
    KnowledgeGraph["Knowledge Graph<br/>(semantic triples)"]
    
    AdvAug -->|"creates facts"| Storage
    AdvAug -->|"generates"| VectorEmbed
    VectorEmbed -->|"indexed by"| FAISS
    RecallAPI -->|"uses"| VectorEmbed
    RecallAPI -->|"searches"| FAISS
    RecallAPI -->|"fetches from"| Storage
    AdvAug -->|"builds"| KnowledgeGraph
    
    style RecallAPI fill:#e1f5ff
```

**Integration Points:**

- **Advanced Augmentation** ([7.1](#7.1)): Creates the facts that recall searches
- **Vector Search and Embeddings** ([7.4](#7.4)): Provides the semantic search capability
- **Knowledge Graph** ([7.3](#7.3)): Parallel structure for structured reasoning (not used by recall)
- **Storage Manager** (10.3): Provides database access to fact tables
- **Attribution System** ([3.1](#3.1)): Scopes recall searches to specific entities

Sources: [memori/__init__.py:26-27](), [docs/advanced-augmentation.md:1-96]()

---

**Next Steps:**
- See [Vector Search and Embeddings](#7.4) for details on embedding generation and FAISS indexing
- See [Knowledge Graph](#7.3) for structured reasoning capabilities beyond semantic search
- See [Advanced Augmentation](#7.1) for how facts are extracted and stored

---

# Page: Knowledge Graph

# Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memori/_config.py](memori/_config.py)
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)

</details>



## Purpose and Scope

This document explains Memori's knowledge graph system, which stores structured semantic relationships extracted from LLM conversations. The knowledge graph uses **semantic triples** (subject-predicate-object) to represent factual relationships and enables structured reasoning alongside vector-based semantic search.

For information about vector embeddings and semantic similarity search, see [Vector Search and Embeddings](#7.4). For details on the extraction and augmentation process, see [Advanced Augmentation](#7.1).

---

## Overview

Memori maintains a **dual representation** of conversation data: vectorized embeddings for semantic search and a structured knowledge graph for relationship reasoning. While embeddings capture semantic similarity, the knowledge graph captures explicit relationships between entities.

The knowledge graph is built using **Named Entity Recognition (NER)** to extract semantic triples from conversation messages. These triples are stored in a normalized schema that supports deduplication and relationship queries.

**Sources:** [docs/advanced-augmentation.md:72-81](), [README.md:58]()

---

## Semantic Triple Structure

### Triple Definition

A semantic triple consists of three components:

| Component | Description | Example Values |
|-----------|-------------|----------------|
| **Subject** | The entity being described | "user", "Python", "OpenAI API" |
| **Predicate** | The relationship or property | "prefers", "uses", "works with" |
| **Object** | The target entity or value | "PostgreSQL", "clean code", "GPT-4" |

### Triple Examples from Conversations

```mermaid
graph LR
    subgraph "Example Triple 1"
        S1["Subject:<br/>user_123"]
        P1["Predicate:<br/>prefers"]
        O1["Object:<br/>PostgreSQL"]
        S1 -->|"prefers"| O1
    end
    
    subgraph "Example Triple 2"
        S2["Subject:<br/>chatbot_v2"]
        P2["Predicate:<br/>uses"]
        O2["Object:<br/>OpenAI API"]
        S2 -->|"uses"| O2
    end
    
    subgraph "Example Triple 3"
        S3["Subject:<br/>user_123"]
        P3["Predicate:<br/>works_with"]
        O3["Object:<br/>FastAPI"]
        S3 -->|"works_with"| O3
    end
```

**Conversation Input:**
```
User: "I prefer PostgreSQL for databases and work with FastAPI"
```

**Extracted Triples:**
- `(user_123, prefers, PostgreSQL)`
- `(user_123, works_with, FastAPI)`

**Sources:** [docs/advanced-augmentation.md:72-75]()

---

## Database Schema

The knowledge graph is stored across four normalized tables that support efficient querying and deduplication:

### Schema Diagram

```mermaid
erDiagram
    memori_subject ||--o{ memori_knowledge_graph : "subject_id"
    memori_predicate ||--o{ memori_knowledge_graph : "predicate_id"
    memori_object ||--o{ memori_knowledge_graph : "object_id"
    
    memori_subject {
        int id PK
        string value
        timestamp created_at
    }
    
    memori_predicate {
        int id PK
        string value
        timestamp created_at
    }
    
    memori_object {
        int id PK
        string value
        timestamp created_at
    }
    
    memori_knowledge_graph {
        int id PK
        int subject_id FK
        int predicate_id FK
        int object_id FK
        string entity_id
        string process_id
        string session_id
        timestamp created_at
        int mention_count
        timestamp last_mentioned
    }
```

### Table Descriptions

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `memori_subject` | Stores unique subject entities | `id`, `value` |
| `memori_predicate` | Stores unique relationship types | `id`, `value` |
| `memori_object` | Stores unique object entities | `id`, `value` |
| `memori_knowledge_graph` | Links subjects, predicates, and objects with attribution | `subject_id`, `predicate_id`, `object_id`, `entity_id`, `process_id` |

The normalized structure ensures that each unique subject, predicate, and object is stored only once, with the `memori_knowledge_graph` table serving as the junction that creates triples and adds attribution context.

**Sources:** [docs/advanced-augmentation.md:76-81](), [docs/advanced-augmentation.md:94-96]()

---

## Extraction and Augmentation Process

### Conversation to Triple Flow

```mermaid
sequenceDiagram
    participant Conv as "memori_conversation_message"
    participant Aug as "Augmentation Manager"
    participant NER as "Named Entity Recognition"
    participant Dedup as "Deduplication Logic"
    participant KG as "Knowledge Graph Tables"
    
    Note over Conv,KG: Background Processing (Async)
    
    Conv->>Aug: New message stored
    Aug->>NER: Extract entities and relationships
    NER->>NER: Identify subjects, predicates, objects
    NER-->>Aug: Return semantic triples
    
    Aug->>Dedup: Check if subject/predicate/object exist
    
    alt Subject not exists
        Dedup->>KG: INSERT INTO memori_subject
    end
    
    alt Predicate not exists
        Dedup->>KG: INSERT INTO memori_predicate
    end
    
    alt Object not exists
        Dedup->>KG: INSERT INTO memori_object
    end
    
    Dedup->>KG: INSERT/UPDATE memori_knowledge_graph
    Note over KG: Update mention_count<br/>Update last_mentioned
```

### Processing Steps

1. **Message Capture**: When a conversation message is stored to `memori_conversation_message`, it triggers background processing
2. **NER Extraction**: Named Entity Recognition analyzes the message text to identify entities and their relationships
3. **Triple Generation**: Entities are classified into subjects, predicates, and objects to form semantic triples
4. **Deduplication**: Each component is checked against existing entries in `memori_subject`, `memori_predicate`, and `memori_object`
5. **Graph Storage**: Triples are linked in `memori_knowledge_graph` with attribution (`entity_id`, `process_id`, `session_id`)
6. **Mention Tracking**: The system tracks `mention_count` and `last_mentioned` for each triple

**Sources:** [docs/advanced-augmentation.md:72-81]()

---

## Knowledge Graph Construction

### Graph Deduplication

The knowledge graph automatically deduplicates entities to maintain data consistency:

```mermaid
graph TD
    subgraph "Deduplication Process"
        Input["New Triple:<br/>(user, prefers, PostgreSQL)"]
        
        CheckS["Check memori_subject<br/>for 'user'"]
        CheckP["Check memori_predicate<br/>for 'prefers'"]
        CheckO["Check memori_object<br/>for 'PostgreSQL'"]
        
        ExistS{"Exists?"}
        ExistP{"Exists?"}
        ExistO{"Exists?"}
        
        CreateS["INSERT subject"]
        CreateP["INSERT predicate"]
        CreateO["INSERT object"]
        
        GetS["Get subject_id"]
        GetP["Get predicate_id"]
        GetO["Get object_id"]
        
        Link["INSERT INTO memori_knowledge_graph"]
    end
    
    Input --> CheckS
    Input --> CheckP
    Input --> CheckO
    
    CheckS --> ExistS
    ExistS -->|No| CreateS
    ExistS -->|Yes| GetS
    CreateS --> GetS
    
    CheckP --> ExistP
    ExistP -->|No| CreateP
    ExistP -->|Yes| GetP
    CreateP --> GetP
    
    CheckO --> ExistO
    ExistO -->|No| CreateO
    ExistO -->|Yes| GetO
    CreateO --> GetO
    
    GetS --> Link
    GetP --> Link
    GetO --> Link
```

This approach ensures:
- Each unique entity appears only once across all triples
- Relationships can be queried efficiently using foreign keys
- The graph maintains referential integrity

**Sources:** [docs/advanced-augmentation.md:74-75]()

---

## Integration with Memory System

### Dual Representation Architecture

Memori uses both knowledge graphs and vector embeddings to support different types of memory operations:

```mermaid
graph TB
    subgraph "Conversation Input"
        Msg["memori_conversation_message"]
    end
    
    subgraph "Parallel Processing"
        Aug["Augmentation Manager"]
    end
    
    subgraph "Structured Representation"
        NER["Named Entity Recognition"]
        KG["Knowledge Graph<br/>memori_knowledge_graph"]
    end
    
    subgraph "Semantic Representation"
        Facts["Fact Extraction"]
        Embed["Embedding Generation<br/>all-mpnet-base-v2"]
        Vec["Vector Storage<br/>memori_entity_fact"]
    end
    
    subgraph "Retrieval Methods"
        Struct["Structured Queries<br/>Relationship reasoning"]
        Sem["Semantic Search<br/>Similarity matching"]
    end
    
    Msg --> Aug
    Aug --> NER
    Aug --> Facts
    
    NER --> KG
    Facts --> Embed
    Embed --> Vec
    
    KG --> Struct
    Vec --> Sem
```

### When to Use Each Representation

| Aspect | Knowledge Graph | Vector Embeddings |
|--------|----------------|-------------------|
| **Query Type** | Explicit relationships | Semantic similarity |
| **Example Query** | "What databases does the user prefer?" | "What are my database preferences?" |
| **Data Structure** | Normalized triples | 768-dimensional vectors |
| **Retrieval Method** | SQL joins on foreign keys | FAISS cosine similarity |
| **Best For** | Precise relationship queries | Context-aware recall |
| **Storage** | `memori_knowledge_graph` | `memori_entity_fact` |

### Attribution Scoping

Both representations respect the three-tier attribution model:

| Component | Knowledge Graph | Vector Embeddings |
|-----------|----------------|-------------------|
| **Entity** (Who) | Triples linked via `entity_id` | Facts linked via `entity_id` |
| **Process** (What) | Triples linked via `process_id` | Attributes linked via `process_id` |
| **Session** (When) | Triples linked via `session_id` | Messages linked via `session_id` |

**Sources:** [docs/advanced-augmentation.md:72-84](), [README.md:58]()

---

## Code References and Tables

### Database Tables in Knowledge Graph System

```
memori_subject           - Unique subject entities
memori_predicate         - Unique relationship types  
memori_object            - Unique object entities
memori_knowledge_graph   - Triple links with attribution
```

### Related Tables

```
memori_entity_fact       - Vectorized memories (see section 7.4)
memori_conversation_message - Source conversations
memori_session           - Session grouping
```

### Schema Management

The knowledge graph schema is automatically created and migrated when calling:

```python
Memori(conn=db_session_factory).config.storage.build()
```

This command creates all necessary tables including the knowledge graph tables listed above.

**Sources:** [README.md:117-118](), [docs/getting-started/basic-usage.md:23-25](), [docs/advanced-augmentation.md:9-13]()

---

## Summary

The knowledge graph provides **structured relationship storage** that complements Memori's vector-based semantic search. By extracting semantic triples through Named Entity Recognition, the system builds a normalized graph of entities and their relationships, supporting both precise queries and contextual reasoning.

The knowledge graph operates asynchronously during the augmentation phase, ensuring zero latency for user-facing LLM interactions while building a rich, queryable representation of conversation data.

**Sources:** [docs/advanced-augmentation.md:72-84](), [README.md:58]()

---

# Page: Vector Search and Embeddings

# Vector Search and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memori/embeddings/_api.py](memori/embeddings/_api.py)
- [memori/embeddings/_chunking.py](memori/embeddings/_chunking.py)
- [memori/embeddings/_tei.py](memori/embeddings/_tei.py)
- [memori/embeddings/_tei_embed.py](memori/embeddings/_tei_embed.py)
- [memori/search/__init__.py](memori/search/__init__.py)
- [memori/search/_api.py](memori/search/_api.py)
- [memori/search/_core.py](memori/search/_core.py)
- [memori/search/_types.py](memori/search/_types.py)
- [tests/embeddings/test_tei_chunking.py](tests/embeddings/test_tei_chunking.py)
- [tests/llm/test_llm_embeddings.py](tests/llm/test_llm_embeddings.py)
- [tests/test_search.py](tests/test_search.py)

</details>



## Purpose and Scope

This document explains Memori's vector search and embedding system, which enables semantic memory retrieval. It covers embedding generation with `embed_texts()`, vector representation (768-dimensional space), FAISS similarity search with `find_similar_embeddings()`, database serialization with `format_embedding_for_db()`, and the search pipeline in `search_facts()`.

For information about the broader augmentation system that generates embeddings, see [Advanced Augmentation](#7.1). For the high-level recall API that uses these embeddings, see [Recall API](#7.2). For knowledge graph relationships, see [Knowledge Graph](#7.3).

---

## Embedding Model

Memori uses the **all-mpnet-base-v2** model from the `sentence-transformers` library to convert text into dense vector representations. This model was selected for its strong performance on semantic similarity tasks while maintaining reasonable computational requirements.

### Model Characteristics

| Property | Value |
|----------|-------|
| **Default Model** | `sentence-transformers/all-mpnet-base-v2` |
| **Library** | `sentence-transformers` |
| **Output Dimensions** | 768 |
| **Similarity Metric** | Cosine Similarity |
| **Input Type** | Text (strings or lists) |
| **Normalization** | L2-normalized to unit vectors |

The model converts natural language text into a 768-dimensional vector space where semantically similar text has vectors that are close together (high cosine similarity), while semantically different text has vectors that are far apart (low cosine similarity).

### Alternative: TEI (Text Embeddings Inference)

Memori supports remote embedding servers via the TEI protocol:

```python
from memori.embeddings import embed_texts, TEI

tei = TEI(url="http://localhost:8080/v1/embeddings", timeout=30)
embeddings = embed_texts(["text 1", "text 2"], model="my-model", tei=tei)
```

TEI allows using hosted embedding services instead of local sentence-transformers models, enabling production deployments with dedicated embedding infrastructure.

### Why 768 Dimensions

The 768-dimensional embedding space represents a balance between expressiveness and computational efficiency:
- **Expressiveness**: Sufficient dimensions to capture nuanced semantic relationships
- **Efficiency**: Manageable size for storage and vector search operations
- **Compatibility**: Standard dimension for many transformer-based models
- **Fallback**: Used as default when model dimension detection fails

Sources: [memori/embeddings/_api.py:1-111](), [memori/embeddings/_tei.py:1-41](), [memori/embeddings/_sentence_transformers.py]()

---

## Memory Types with Embeddings

All structured memories extracted by the augmentation system receive vector embeddings. This enables semantic search across different memory categories.

### Embedded Memory Types

```mermaid
graph TD
    subgraph EntityMemories["Entity-Scoped Memories"]
        Facts["Facts<br/>Objective Information"]
        Prefs["Preferences<br/>User Choices"]
        People["People<br/>Relationships"]
        Events["Events<br/>Occurrences"]
    end
    
    subgraph ProcessMemories["Process-Scoped Memories"]
        Skills["Skills<br/>Capabilities"]
        Rules["Rules<br/>Constraints"]
        Attrs["Attributes<br/>Characteristics"]
    end
    
    subgraph EmbeddingPipeline["Embedding Pipeline"]
        SentenceTransformer["SentenceTransformer<br/>all-mpnet-base-v2"]
        VectorOutput["768-dim Float Vector"]
    end
    
    Facts --> SentenceTransformer
    Prefs --> SentenceTransformer
    People --> SentenceTransformer
    Events --> SentenceTransformer
    Skills --> SentenceTransformer
    Rules --> SentenceTransformer
    Attrs --> SentenceTransformer
    
    SentenceTransformer --> VectorOutput
```

Each memory type's text content is encoded into a 768-dimensional vector that captures its semantic meaning. This allows the system to find relevant memories even when query wording differs from the stored memory text.

Sources: [README.md:57-58](), [docs/advanced-augmentation.md:56-60]()

---

## Embedding Generation Pipeline

The embedding generation process occurs asynchronously as part of the background augmentation workflow, ensuring zero latency for user-facing LLM interactions.

### Core Function: `embed_texts()`

The primary embedding API is [memori/embeddings/_api.py:90-111]():

```python
from memori.embeddings import embed_texts

# Single text
embedding = embed_texts("Hello world", model="sentence-transformers/all-mpnet-base-v2")
# Returns: list[list[float]] with one 768-dim vector

# Multiple texts (batched)
embeddings = embed_texts(["text 1", "text 2", "text 3"], model="model-name")
# Returns: list[list[float]] with three 768-dim vectors

# Async mode
embeddings = await embed_texts(["text 1", "text 2"], model="model-name", async_=True)
```

### Generation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant EmbedAPI as "embed_texts()<br/>_api.py"
    participant Prepare as "prepare_text_inputs()<br/>_utils.py"
    participant STEmbedder as "SentenceTransformersEmbedder<br/>_sentence_transformers.py"
    participant Model as "SentenceTransformer.encode()"
    participant Format as "format_embedding_for_db()<br/>_format.py"
    participant DB as "Database"
    
    App->>EmbedAPI: "embed_texts(texts, model)"
    EmbedAPI->>Prepare: "prepare_text_inputs(texts)"
    Prepare-->>EmbedAPI: "list[str] (filtered)"
    
    EmbedAPI->>STEmbedder: "get_sentence_transformers_embedder(model)"
    STEmbedder->>Model: "model.encode(texts, normalize_embeddings=True)"
    Model-->>STEmbedder: "numpy array [N x 768]"
    STEmbedder-->>EmbedAPI: "list[list[float]]"
    
    EmbedAPI-->>App: "embeddings"
    
    Note over App,Format: "Storage Phase"
    App->>Format: "format_embedding_for_db(embedding, dialect)"
    Format-->>App: "bytes or bson.Binary"
    App->>DB: "INSERT with serialized embedding"
```

### Key Components

#### Text Preparation ([memori/embeddings/_utils.py]())

Filters and normalizes input texts:
- Converts single string to list
- Filters empty strings
- Ensures consistent list format

#### Model Loading ([memori/embeddings/_sentence_transformers.py]())

The `SentenceTransformersEmbedder` class:
- Caches loaded models in `_EMBEDDER_CACHE` to avoid repeated loading
- Calls `model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)`
- Normalizes vectors to unit length for cosine similarity
- Returns 768-dimensional float arrays

#### Long Text Chunking ([memori/embeddings/_chunking.py:9-32]())

For texts exceeding model token limits:

```python
from memori.embeddings._chunking import chunk_text_by_tokens

chunks = chunk_text_by_tokens(
    text="very long text...",
    tokenizer=tokenizer,  # HuggingFace tokenizer
    chunk_size=128
)
```

Chunk embeddings are mean-pooled and re-normalized:
1. Embed each chunk separately
2. Compute mean vector: `mean_vec = np.mean(chunk_embeddings, axis=0)`
3. Re-normalize: `mean_vec / np.linalg.norm(mean_vec)`

Sources: [memori/embeddings/_api.py:18-43](), [memori/embeddings/_sentence_transformers.py](), [memori/embeddings/_chunking.py:9-32](), [memori/embeddings/_tei_embed.py:14-49]()

---

## FAISS Similarity Search

FAISS (Facebook AI Similarity Search) provides in-memory vector similarity computation. Memori uses FAISS to perform cosine similarity searches across memory embeddings.

### Core Function: `find_similar_embeddings()`

The FAISS wrapper is in [memori/search/_faiss.py]():

```python
from memori.search import find_similar_embeddings

embeddings = [
    (fact_id_1, [0.1, 0.2, ...]),  # tuple of (id, embedding)
    (fact_id_2, [0.3, 0.4, ...]),
    (fact_id_3, [0.5, 0.6, ...]),
]
query_embedding = [0.15, 0.25, ...]

results = find_similar_embeddings(embeddings, query_embedding, limit=5)
# Returns: [(fact_id, similarity_score), ...] sorted by similarity descending
```

### FAISS Implementation

```mermaid
graph TB
    subgraph Input["Input Data"]
        EmbTuples["list[tuple[int, Any]]<br/>[(id, embedding), ...]"]
        QueryVec["list[float]<br/>query embedding"]
    end
    
    subgraph Parsing["parse_embedding()"]
        ParseLoop["For each embedding"]
        BytesParse["bytes → struct.unpack"]
        JSONParse["str → json.loads"]
        ListParse["list → array"]
        NumpyParse["ndarray → array"]
    end
    
    subgraph FAISSSetup["FAISS Index Setup"]
        CreateMatrix["np.array(embeddings)<br/>[N x 768]"]
        CreateIndex["faiss.IndexFlatIP(768)"]
        AddVectors["index.add(matrix)"]
    end
    
    subgraph Search["Similarity Search"]
        QueryMatrix["np.array([query])<br/>[1 x 768]"]
        FAISSSearch["index.search(query, limit)"]
        Distances["distances array"]
        Indices["indices array"]
    end
    
    subgraph Output["Output"]
        ZipResults["zip(indices, distances)"]
        SortedResults["[(id, score), ...]"]
    end
    
    EmbTuples --> ParseLoop
    ParseLoop --> BytesParse
    ParseLoop --> JSONParse
    ParseLoop --> ListParse
    ParseLoop --> NumpyParse
    
    BytesParse --> CreateMatrix
    JSONParse --> CreateMatrix
    ListParse --> CreateMatrix
    NumpyParse --> CreateMatrix
    
    CreateMatrix --> CreateIndex
    CreateIndex --> AddVectors
    
    QueryVec --> QueryMatrix
    QueryMatrix --> FAISSSearch
    AddVectors --> FAISSSearch
    
    FAISSSearch --> Distances
    FAISSSearch --> Indices
    Distances --> ZipResults
    Indices --> ZipResults
    ZipResults --> SortedResults
```

### Index Type: `faiss.IndexFlatIP`

Memori uses `faiss.IndexFlatIP` (Flat Index with Inner Product):
- Performs **exact** nearest-neighbor search (no approximation)
- Uses **inner product** (equivalent to cosine similarity for normalized vectors)
- Stores all vectors in memory for fast search
- No training required, directly usable after adding vectors

### Embedding Parsing: `parse_embedding()`

The [memori/search/_parsing.py]() module handles different database formats:

| Input Type | Detection | Parsing Method |
|-----------|-----------|----------------|
| `bytes` or `memoryview` | PostgreSQL BYTEA | `struct.unpack(f'<{N}f', data)` |
| `str` (JSON) | MySQL JSON | `json.loads(data)` |
| `list` | MongoDB array | Direct conversion |
| `np.ndarray` | Already parsed | Return as-is |

This allows `find_similar_embeddings()` to handle embeddings from any database without format conversion.

Sources: [memori/search/_faiss.py](), [memori/search/_parsing.py](), [tests/test_search.py:40-78]()

---

## Vector Search Process

The semantic search process transforms a natural language query into a vector and finds the most similar memory embeddings using the `search_facts()` function.

### Search Pipeline: `search_facts()`

The main search API is in [memori/search/_api.py:13-61]():

```python
from memori.search import search_facts

# DB-backed mode
results = search_facts(
    entity_fact_driver=driver,
    entity_id=42,
    query_embedding=[0.1, 0.2, ...],
    limit=5,
    embeddings_limit=1000,
    query_text="optional text for reranking"
)

# Pre-scored candidate mode
from memori.search import FactCandidate
candidates = [
    FactCandidate(id=1, content="fact", score=0.9, date_created="2024-01-01"),
    FactCandidate(id=2, content="fact", score=0.8, date_created="2024-01-02"),
]
results = search_facts(candidates=candidates, limit=5, query_text="optional")
```

### Search Flow Diagram

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant SearchAPI as "search_facts()<br/>_api.py"
    participant Core as "search_entity_facts_core()<br/>_core.py"
    participant Driver as "EntityFactDriver"
    participant FAISS as "find_similar_embeddings()<br/>_faiss.py"
    participant Lexical as "lexical_scores_for_ids()<br/>_lexical.py"
    
    Caller->>SearchAPI: "search_facts(driver, entity_id, query_vec, limit)"
    SearchAPI->>Core: "search_entity_facts_core(...)"
    
    Core->>Driver: "get_embeddings(entity_id, embeddings_limit)"
    Driver-->>Core: "list[{id, content_embedding}]"
    
    Core->>FAISS: "find_similar_embeddings(embeddings, query_vec, limit)"
    FAISS-->>Core: "[(fact_id, similarity), ...]"
    
    Core->>Driver: "get_facts_by_ids([fact_ids])"
    Driver-->>Core: "list[{id, content, date_created}]"
    
    opt "query_text provided"
        Core->>Lexical: "lexical_scores_for_ids(query_text, ids, content_map)"
        Lexical-->>Core: "{id: lexical_score}"
        Core->>Core: "rank_score = w_cos * similarity + w_lex * lexical_score"
    end
    
    Core-->>SearchAPI: "list[FactSearchResult]"
    SearchAPI-->>Caller: "results"
```

### Core Search Logic

The [memori/search/_core.py:165-259]() module implements `search_entity_facts_core()`:

1. **Load Embeddings**: `_get_embeddings_rows()` retrieves embeddings from database
2. **FAISS Search**: `find_similar_embeddings()` finds top candidates by cosine similarity
3. **Fetch Content**: `_fetch_content_maps()` loads full fact content for candidates
4. **Optional Reranking**: If `query_text` provided, compute lexical scores and blend with semantic scores
5. **Build Results**: `_build_fact_rows()` constructs `FactSearchResult` objects

### Cosine Similarity

The similarity score between query and memory vectors uses **cosine similarity**:

```
cosine_similarity = (A · B) / (||A|| × ||B||)
```

For L2-normalized vectors (magnitude = 1), the inner product equals cosine similarity, which is why FAISS's `IndexFlatIP` works correctly.

Cosine similarity ranges from -1 to 1:
- **1.0**: Identical semantic meaning
- **0.5-0.9**: Highly relevant
- **0.0**: No semantic relationship
- **-1.0**: Opposite meanings

### Hybrid Search with Lexical Reranking

When `query_text` is provided, [memori/search/_lexical.py]() computes keyword overlap scores:

```python
# Semantic weight and lexical weight
w_cos, w_lex = dense_lexical_weights(query_text)

# Combined ranking score
rank_score = (w_cos * similarity) + (w_lex * lexical_score)
```

This hybrid approach combines semantic understanding with exact keyword matching for improved precision.

### Return Type: `FactSearchResult`

Results are returned as [memori/search/_types.py:13-19]() dataclasses:

```python
@dataclass(frozen=True)
class FactSearchResult:
    id: int
    content: str
    similarity: float        # Cosine similarity score
    rank_score: float        # Combined score (if reranked)
    date_created: str
```

Sources: [memori/search/_api.py:13-61](), [memori/search/_core.py:165-259](), [memori/search/_lexical.py](), [memori/search/_types.py:13-19]()

---

## Database Storage and Serialization

Embeddings are stored in database tables alongside their corresponding memory text. The storage format varies by database dialect.

### Embedding Column Formats

The [memori/embeddings/_format.py]() module provides `format_embedding_for_db()`:

```python
from memori.embeddings import format_embedding_for_db

embedding = [0.1, 0.2, ..., 0.768]  # 768-dim float list

# PostgreSQL
pg_bytes = format_embedding_for_db(embedding, "postgresql")
# Returns: bytes (struct-packed floats)

# MySQL
mysql_bytes = format_embedding_for_db(embedding, "mysql")
# Returns: bytes (struct-packed floats)

# MongoDB
mongo_binary = format_embedding_for_db(embedding, "mongodb")
# Returns: bson.Binary(bytes) if bson available, else bytes

# OceanBase
ocean_vector = format_embedding_for_db(embedding, "oceanbase")
# Returns: pyobvector.util.Vector._to_db() result
```

### Database Storage Formats

| Database | Column Type | Serialization | Size per Embedding |
|----------|------------|---------------|-------------------|
| **PostgreSQL** | `BYTEA` | `struct.pack('<768f', ...)` | 3,072 bytes |
| **MySQL** | `BLOB` | `struct.pack('<768f', ...)` | 3,072 bytes |
| **MongoDB** | Field | `bson.Binary(struct.pack(...))` | ~3,072 bytes |
| **SQLite** | `BLOB` | `struct.pack('<768f', ...)` | 3,072 bytes |
| **CockroachDB** | `BYTEA` | `struct.pack('<768f', ...)` | 3,072 bytes |
| **OceanBase** | `VECTOR` | `pyobvector.util.Vector` | Native vector type |

All formats use little-endian 32-bit floats (`<768f` format).

### Deserialization: `parse_embedding()`

The [memori/search/_parsing.py]() module handles reading embeddings:

```python
from memori.search import parse_embedding
import struct

# PostgreSQL BYTEA
pg_bytes = b'\x00\x00\x80?\x00\x00\x00@...'
embedding = parse_embedding(pg_bytes)
# Returns: np.ndarray([1.0, 2.0, ...], dtype=np.float32)

# MySQL JSON
mysql_json = '[1.0, 2.0, 3.0]'
embedding = parse_embedding(mysql_json)
# Returns: np.ndarray([1.0, 2.0, 3.0], dtype=np.float32)

# MongoDB list
mongo_list = [1.0, 2.0, 3.0]
embedding = parse_embedding(mongo_list)
# Returns: np.ndarray([1.0, 2.0, 3.0], dtype=np.float32)
```

### Embedding Storage Tables

```mermaid
erDiagram
    memori_entity_fact {
        int id PK
        int entity_id FK
        text content
        bytea content_embedding
        int mention_count
        timestamp last_mentioned_at
        timestamp created_at
    }
    
    memori_process_attribute {
        int id PK
        int process_id FK
        text content
        bytea content_embedding
        varchar attribute_type
        timestamp created_at
    }
    
    memori_knowledge_graph {
        int id PK
        int entity_id FK
        varchar subject
        varchar predicate
        varchar object
        bytea embedding
        timestamp created_at
    }
```

The `content_embedding` column stores the serialized 768-dimensional vector. Embeddings are generated during background augmentation and stored atomically with the memory content.

Sources: [memori/embeddings/_format.py](), [memori/search/_parsing.py](), [tests/llm/test_llm_embeddings.py:22-82](), [tests/test_search.py:40-71]()

---

## Code Architecture

The vector search and embedding system spans multiple modules under `memori/embeddings/` and `memori/search/`.

### Module Structure

```mermaid
graph TB
    subgraph EmbeddingsModule["memori/embeddings/"]
        EmbedAPI["_api.py<br/>embed_texts()"]
        STCore["_sentence_transformers.py<br/>SentenceTransformersEmbedder"]
        TEIClient["_tei.py<br/>TEI class"]
        TEIEmbed["_tei_embed.py<br/>embed_texts_via_tei()"]
        Chunking["_chunking.py<br/>chunk_text_by_tokens()"]
        Format["_format.py<br/>format_embedding_for_db()"]
        Utils["_utils.py<br/>prepare_text_inputs()"]
    end
    
    subgraph SearchModule["memori/search/"]
        SearchAPI["_api.py<br/>search_facts()"]
        SearchCore["_core.py<br/>search_entity_facts_core()"]
        FAISSWrapper["_faiss.py<br/>find_similar_embeddings()"]
        Parsing["_parsing.py<br/>parse_embedding()"]
        Lexical["_lexical.py<br/>lexical_scores_for_ids()"]
        Types["_types.py<br/>FactSearchResult"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        SentenceTransformers["sentence-transformers<br/>SentenceTransformer"]
        FAISS["faiss-cpu<br/>IndexFlatIP"]
        NumPy["numpy<br/>array operations"]
    end
    
    EmbedAPI --> STCore
    EmbedAPI --> TEIEmbed
    EmbedAPI --> Utils
    STCore --> SentenceTransformers
    TEIEmbed --> TEIClient
    TEIEmbed --> Chunking
    
    SearchAPI --> SearchCore
    SearchCore --> FAISSWrapper
    SearchCore --> Parsing
    SearchCore --> Lexical
    SearchCore --> Types
    FAISSWrapper --> FAISS
    FAISSWrapper --> Parsing
    Parsing --> NumPy
```

### Key Modules and Functions

#### Embeddings Module

| Module | Key Functions | Purpose |
|--------|--------------|---------|
| `_api.py` | `embed_texts()` | Main embedding API, delegates to ST or TEI |
| `_sentence_transformers.py` | `get_sentence_transformers_embedder()` | Returns cached `SentenceTransformersEmbedder` |
| `_tei.py` | `TEI.embed()` | HTTP client for TEI embedding servers |
| `_tei_embed.py` | `embed_texts_via_tei()` | Embeds text via TEI with optional chunking |
| `_chunking.py` | `chunk_text_by_tokens()` | Splits long text by token count |
| `_format.py` | `format_embedding_for_db()` | Serializes embeddings for database storage |
| `_utils.py` | `prepare_text_inputs()` | Normalizes input text format |

#### Search Module

| Module | Key Functions | Purpose |
|--------|--------------|---------|
| `_api.py` | `search_facts()` | Main search API, delegates to core logic |
| `_core.py` | `search_entity_facts_core()` | Core search pipeline with FAISS and reranking |
| `_faiss.py` | `find_similar_embeddings()` | FAISS cosine similarity search |
| `_parsing.py` | `parse_embedding()` | Deserializes embeddings from database |
| `_lexical.py` | `lexical_scores_for_ids()`, `dense_lexical_weights()` | Keyword-based reranking |
| `_types.py` | `FactSearchResult`, `FactCandidate` | Result dataclasses |

### Usage Examples

#### Embedding Generation

```python
from memori.embeddings import embed_texts

# Simple text embedding
embeddings = embed_texts("Hello world", model="sentence-transformers/all-mpnet-base-v2")

# Batch embedding
embeddings = embed_texts(["text 1", "text 2", "text 3"], model="model-name")

# Async embedding
embeddings = await embed_texts(texts, model="model-name", async_=True)

# TEI remote embedding
from memori.embeddings import TEI
tei = TEI(url="http://localhost:8080/v1/embeddings")
embeddings = embed_texts(texts, model="my-model", tei=tei)

# Format for database storage
from memori.embeddings import format_embedding_for_db
db_bytes = format_embedding_for_db(embeddings[0], "postgresql")
```

#### Vector Search

```python
from memori.search import search_facts, parse_embedding

# Parse embeddings from database
db_rows = [
    {"id": 1, "content_embedding": b'\x00\x00\x80?...'},
    {"id": 2, "content_embedding": b'\x00\x00\x00@...'},
]
embeddings = [(row["id"], parse_embedding(row["content_embedding"])) for row in db_rows]

# Perform FAISS search
from memori.search import find_similar_embeddings
query_embedding = [0.1, 0.2, ...]
results = find_similar_embeddings(embeddings, query_embedding, limit=5)

# Full search pipeline
results = search_facts(
    entity_fact_driver=driver,
    entity_id=42,
    query_embedding=query_embedding,
    limit=5,
    embeddings_limit=1000,
    query_text="optional keyword query"
)
```

Sources: [memori/embeddings/_api.py](), [memori/embeddings/_sentence_transformers.py](), [memori/embeddings/_tei.py](), [memori/search/_api.py](), [memori/search/_core.py](), [memori/search/_faiss.py]()

---

## Performance Considerations

### Embedding Generation

**Batch Processing**: [memori/embeddings/_api.py:18-43]() accepts lists of texts and passes them to `SentenceTransformer.encode()` in a single batch for efficiency.

**Model Caching**: [memori/embeddings/_sentence_transformers.py]() maintains `_EMBEDDER_CACHE` dictionary to reuse loaded models across calls.

**Async Support**: The `async_=True` parameter in `embed_texts()` runs embedding in a thread pool executor via `asyncio.get_event_loop().run_in_executor()`.

**Chunking for Long Texts**: [memori/embeddings/_chunking.py:9-32]() splits texts exceeding model token limits into chunks, embeds each chunk, then mean-pools and renormalizes.

**First Run**: Initial setup downloads the all-mpnet-base-v2 model (~420MB), which can be pre-cached with `python -m memori setup`.

### Vector Search

**In-Memory FAISS**: [memori/search/_faiss.py]() builds `faiss.IndexFlatIP` in memory for sub-millisecond search latency.

**Exact Search**: `IndexFlatIP` performs exhaustive exact search. For datasets >10,000 embeddings, consider approximate indices like `IndexIVFFlat`.

**Parsing Overhead**: [memori/search/_parsing.py]() must deserialize embeddings from database format. Tests show [tests/test_search.py:40-78]() handling mixed formats (bytes, JSON, lists).

**Hybrid Reranking**: When `query_text` is provided, [memori/search/_lexical.py]() computes additional lexical scores, slightly increasing latency but improving precision.

**Candidate Limit**: [memori/search/_core.py:62-68]() retrieves `max(limit * 10, 50)` candidates when reranking to ensure lexical scoring has sufficient pool.

### Storage Optimization

**Binary Format**: 768 dimensions × 4 bytes (float32) = 3,072 bytes per embedding. All databases use `struct.pack('<768f', ...)` for compact storage.

**Index Strategy**: Database indices on `entity_id` and `process_id` columns improve embedding retrieval speed in [memori/search/_core.py:46-59]().

**TEI for Production**: Using TEI servers ([memori/embeddings/_tei.py:1-41]()) offloads embedding computation to dedicated infrastructure, improving application performance.

Sources: [memori/embeddings/_api.py:18-63](), [memori/embeddings/_sentence_transformers.py](), [memori/search/_faiss.py](), [memori/search/_core.py:46-68]()

---

## Configuration and Setup

### Model Initialization

The sentence-transformers model is initialized automatically on first use by [memori/embeddings/_sentence_transformers.py](). To pre-download and cache the model:

```bash
python -m memori setup
```

This command downloads the all-mpnet-base-v2 model (~420MB) and caches it locally, avoiding download latency during first runtime execution.

### Custom Models

Specify custom models in `embed_texts()`:

```python
from memori.embeddings import embed_texts

# Custom sentence-transformers model
embeddings = embed_texts(texts, model="sentence-transformers/paraphrase-MiniLM-L6-v2")

# Any HuggingFace model
embeddings = embed_texts(texts, model="BAAI/bge-small-en-v1.5")
```

The model is downloaded and cached on first use.

### TEI Configuration

For production deployments, use TEI (Text Embeddings Inference) servers:

```python
from memori.embeddings import embed_texts, TEI

tei = TEI(
    url="http://embedding-server:8080/v1/embeddings",
    timeout=30,
    headers={"Authorization": "Bearer token"}
)

embeddings = embed_texts(texts, model="my-model", tei=tei)
```

TEI servers provide:
- Dedicated embedding infrastructure
- GPU acceleration
- Request batching and caching
- Production-grade reliability

### Environment Variables

No special environment variables are required. Model caching uses default paths from `sentence-transformers` library (typically `~/.cache/torch/sentence_transformers/`).

### Dependencies

Vector search functionality requires these packages:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `sentence-transformers` | Embedding models | `>=3.0.0,<4.0.0` |
| `faiss-cpu` | Vector similarity | `>=1.7.0,<2.0.0` |
| `numpy` | Array operations | `>=1.24.0,<3.0.0` |
| `requests` | TEI HTTP client | `>=2.25.0` |

Sources: [memori/embeddings/_api.py](), [memori/embeddings/_sentence_transformers.py](), [memori/embeddings/_tei.py:1-41]()

---

## Integration with Recall API

The vector search system is the foundation of the Recall API, which provides higher-level memory retrieval functionality.

### Automatic Context Injection

When an LLM call is made, the system automatically:
1. Embeds the user's query
2. Performs vector search to find relevant memories
3. Injects top-N memories into the system prompt
4. Sends enhanced prompt to the LLM

This happens transparently without user intervention, providing contextual memory to every conversation.

### Manual Recall

Developers can explicitly search memories using the recall API:

```python
# Semantic search across all memories for current entity/process
relevant_facts = mem.recall("database preferences", limit=10)

for fact in relevant_facts:
    print(f"Content: {fact['content']}")
    print(f"Similarity: {fact['similarity']:.4f}")
    print(f"Last mentioned: {fact['last_mentioned_at']}")
```

The `similarity` score is the cosine similarity between the query vector and the memory vector, ranging from 0.0 to 1.0.

For complete recall API documentation, see [Recall API](#7.2).

Sources: [memori/__init__.py:90-91](), [docs/getting-started/basic-usage.md:169-189](), [docs/advanced-augmentation.md:83-84]()

---

# Page: CLI and Tools

# CLI and Tools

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



This document covers the Memori command-line interface (CLI) and associated administrative tools. The CLI provides operational capabilities including environment setup, API key management, database infrastructure provisioning, and quota monitoring. These tools enable developers to configure, deploy, and manage Memori installations without writing additional code.

For information about database setup and schema management using the Python API, see [Database Setup](#2.4). For details about the Advanced Augmentation service that these tools help configure, see [Advanced Augmentation](#7.1).

---

## CLI Entry Point

The Memori CLI is invoked as a Python module using the command:

```bash
python -m memori
```

Executing this command without arguments displays an interactive menu of available operations. To execute a specific command, provide the operation name and any required parameters:

```bash
python -m memori <command> [parameters]
```

The CLI is implemented as a module-level entry point, allowing it to be executed from any directory where Memori is installed.

**Sources:** [README.md:247-256](), [docs/cli.md:9-22]()

---

## CLI Command Architecture

The following diagram illustrates the CLI command structure and how each command maps to specific system operations:

```mermaid
graph TD
    CLI["python -m memori"]
    
    CLI --> SETUP["setup"]
    CLI --> SIGNUP["sign-up &lt;email&gt;"]
    CLI --> QUOTA["quota"]
    CLI --> CRDB["cockroachdb cluster &lt;action&gt;"]
    
    SETUP --> SETUP_OP["Environment Cache<br/>Initialization"]
    SIGNUP --> SIGNUP_OP["API Key<br/>Registration"]
    QUOTA --> QUOTA_OP["Usage Limit<br/>Check"]
    
    CRDB --> START["start"]
    CRDB --> CLAIM["claim"]
    CRDB --> DELETE["delete"]
    
    START --> START_OP["Provision Serverless<br/>Cluster"]
    CLAIM --> CLAIM_OP["Obtain Connection<br/>URL"]
    DELETE --> DELETE_OP["Remove Cluster<br/>and Data"]
    
    SETUP_OP --> ENV_VAR["Environment Variables<br/>MEMORI_API_KEY<br/>MEMORI_ENTERPRISE"]
    SIGNUP_OP --> ENV_VAR
    
    START_OP --> CONN_STR["Connection String"]
    CLAIM_OP --> CONN_STR
    CONN_STR --> SCHEMA["config.storage.build()"]
```

**Sources:** [README.md:247-256](), [docs/cli.md:9-27](), [docs/Infrastructure.md:17-41]()

---

## Command Reference

### setup Command

The `setup` command prepares the runtime environment for optimal Memori performance by pre-caching necessary data.

```bash
python -m memori setup
```

**Purpose:**
- Downloads and caches embedding models (sentence-transformers)
- Initializes local data structures
- Reduces first-execution latency

**Behavior:**
This command is optional. If not executed manually, the setup process runs automatically during the first Memori operation, which increases latency for that initial execution only. Subsequent executions operate at normal speed.

**Use Cases:**
- CI/CD pipeline initialization
- Container image pre-warming
- Development environment setup
- Production deployment preparation

**Sources:** [README.md:102-110](), [docs/cli.md:44-50](), [docs/getting-started/basic-usage.md:9-17]()

---

### sign-up Command

The `sign-up` command registers a user email address for Advanced Augmentation API key allocation.

```bash
python -m memori sign-up <email_address>
```

**Parameters:**
- `email_address` (required): Email address for account registration

**Output:**
The command returns an API key that enables increased rate limits for the Advanced Augmentation service.

**Rate Limiting Context:**

| Tier | Rate Limit | Identification |
|------|-----------|----------------|
| Free | IP-based limits | No API key required |
| Developer | Increased limits | API key via `sign-up` |
| Enterprise | Custom limits | `MEMORI_ENTERPRISE` flag |

The Advanced Augmentation service is always free for developers. Signing up removes IP-based rate limiting and associates usage with your account.

**Configuration:**
After obtaining an API key, set the environment variable:

```bash
export MEMORI_API_KEY=your-api-key-here
```

**Sources:** [README.md:220-233](), [docs/cli.md:52-58](), [docs/getting-started/Installation.md:86-117]()

---

### quota Command

The `quota` command displays current usage statistics and available limits for the Advanced Augmentation service.

```bash
python -m memori quota
```

**Output:**
- Current usage count
- Available quota remaining
- Time period for quota reset
- Account status (if API key is configured)

**Alternative Access:**
Quota information is also available via the web interface at [https://memorilabs.ai/](https://memorilabs.ai/) for users with API keys.

**Quota Exceeded:**
When quota limits are reached with an API key configured, Memori sends email notifications to the registered address.

**Sources:** [README.md:235-245](), [docs/cli.md:36-42](), [CONTRIBUTING.md:254-264]()

---

### cockroachdb cluster Commands

The CockroachDB cluster management commands provide serverless database infrastructure provisioning for users without existing database infrastructure.

```bash
python -m memori cockroachdb cluster <action>
```

**Actions:**

#### start

Provisions a new serverless CockroachDB cluster with pre-configured Memori schema.

```bash
python -m memori cockroachdb cluster start
```

**Operations performed:**
1. Provisions serverless CockroachDB cluster
2. Generates connection credentials
3. Executes `config.storage.build()` to create schema
4. Returns connection string for application use

**Output:**
- Cluster provisioning status
- Database connection URL
- Integration instructions
- Claim reminder (7-day window)

#### claim

Retrieves the connection URL for an existing unclaimed cluster and marks it as claimed.

```bash
python -m memori cockroachdb cluster claim
```

**Purpose:**
Prevents automatic deletion of the cluster. Unclaimed clusters are automatically deleted after 7 days.

**Output:**
- Cluster connection URL
- Claim confirmation
- Usage instructions

#### delete

Permanently removes a CockroachDB cluster and all associated data.

```bash
python -m memori cockroachdb cluster delete
```

**Warning:** This operation is irreversible. All conversations, facts, embeddings, and knowledge graph data stored in the cluster are permanently deleted.

**Sources:** [README.md:247-256](), [docs/cli.md:23-34](), [docs/Infrastructure.md:17-41]()

---

## CLI Integration Architecture

The following diagram shows how CLI commands integrate with core Memori components and external services:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI_ENTRY["__main__.py<br/>CLI Entry Point"]
    end
    
    subgraph "Command Handlers"
        SETUP_CMD["setup<br/>Cache Initialization"]
        SIGNUP_CMD["sign-up<br/>API Registration"]
        QUOTA_CMD["quota<br/>Usage Check"]
        CRDB_CMD["cockroachdb<br/>Cluster Management"]
    end
    
    subgraph "Core Memori Components"
        CONFIG["config.Config"]
        STORAGE["config.storage.build()"]
        API_CLIENT["api.MemoriAPI"]
    end
    
    subgraph "External Services"
        MEMORI_API["Advanced Augmentation<br/>API Service"]
        CRDB_INFRA["CockroachDB<br/>Serverless Infrastructure"]
    end
    
    subgraph "Local Environment"
        ENV_VARS["Environment Variables<br/>MEMORI_API_KEY<br/>MEMORI_ENTERPRISE"]
        CACHE["Local Cache<br/>Embedding Models<br/>Transformers Data"]
    end
    
    CLI_ENTRY --> SETUP_CMD
    CLI_ENTRY --> SIGNUP_CMD
    CLI_ENTRY --> QUOTA_CMD
    CLI_ENTRY --> CRDB_CMD
    
    SETUP_CMD --> CACHE
    SETUP_CMD --> CONFIG
    
    SIGNUP_CMD --> API_CLIENT
    API_CLIENT --> MEMORI_API
    MEMORI_API --> ENV_VARS
    
    QUOTA_CMD --> API_CLIENT
    API_CLIENT --> MEMORI_API
    
    CRDB_CMD --> CRDB_INFRA
    CRDB_INFRA --> STORAGE
    STORAGE --> CONFIG
```

**Sources:** [docs/cli.md:1-59](), [docs/Infrastructure.md:1-42](), [CONTRIBUTING.md:249-272]()

---

## Environment Variables

The CLI interacts with and configures the following environment variables:

| Variable | Purpose | Set By | Used By |
|----------|---------|--------|---------|
| `MEMORI_API_KEY` | Advanced Augmentation API authentication | `sign-up` command or manual | `api.MemoriAPI`, augmentation service |
| `MEMORI_ENTERPRISE` | Enterprise feature flag | Manual configuration | Core Memori components |

**Configuration Methods:**

**Method 1: Shell Export**
```bash
export MEMORI_API_KEY="your-api-key-here"
export MEMORI_ENTERPRISE="true"
```

**Method 2: .env File**
```
MEMORI_API_KEY=your-api-key-here
MEMORI_ENTERPRISE=true
```

**Method 3: CI/CD Secrets**
Configure as encrypted secrets in GitHub Actions, GitLab CI, or other CI/CD platforms.

**Sources:** [README.md:229-233](), [docs/getting-started/Installation.md:86-117](), [docs/features/Architecture.md:152-157]()

---

## CLI and Storage Integration

The following diagram illustrates the interaction between CLI commands and the Memori storage layer:

```mermaid
sequenceDiagram
    participant User
    participant CLI["python -m memori"]
    participant CRDBInfra["CockroachDB<br/>Infrastructure API"]
    participant Storage["config.storage"]
    participant Database["PostgreSQL-compatible<br/>Database"]
    
    Note over User,Database: cockroachdb cluster start
    User->>CLI: cockroachdb cluster start
    CLI->>CRDBInfra: Provision cluster
    CRDBInfra-->>CLI: Connection credentials
    CLI->>Storage: build()
    Storage->>Database: CREATE TABLE memori_*
    Database-->>Storage: Schema created
    Storage-->>CLI: Build complete
    CLI-->>User: Connection string + instructions
    
    Note over User,Database: setup command
    User->>CLI: setup
    CLI->>CLI: Download embedding models
    CLI->>CLI: Initialize cache
    CLI-->>User: Environment ready
    
    Note over User,Database: quota check
    User->>CLI: quota
    CLI->>CRDBInfra: GET /quota
    CRDBInfra-->>CLI: Usage statistics
    CLI-->>User: Display quota info
```

**Sources:** [docs/Infrastructure.md:15-41](), [docs/cli.md:9-59](), [docs/features/Databases.md:129-138]()

---

## CLI Command Flow

The following table summarizes each CLI command's execution flow and side effects:

| Command | Input | External Dependencies | Side Effects | Output |
|---------|-------|----------------------|--------------|--------|
| `setup` | None | Internet connection (for model download) | Creates local cache, downloads models | Status messages |
| `sign-up <email>` | Email address | Memori API service | Registers email, generates API key | API key string |
| `quota` | None (optional API key) | Memori API service | None (read-only) | Usage statistics |
| `cockroachdb cluster start` | None | CockroachDB infrastructure API | Creates cluster, builds schema | Connection string |
| `cockroachdb cluster claim` | None | CockroachDB infrastructure API | Marks cluster as claimed | Connection URL |
| `cockroachdb cluster delete` | None | CockroachDB infrastructure API | Destroys cluster and data | Confirmation message |

**Sources:** [docs/cli.md:1-59](), [README.md:102-256]()

---

## Schema Building via CLI Workflow

While the CLI primarily provides administrative commands, it integrates with the Python API for schema management. The following workflow shows how CLI-provisioned databases are prepared for use:

```mermaid
graph LR
    subgraph "CLI Provisioning"
        START["cockroachdb<br/>cluster start"]
        CONN["Connection<br/>String"]
    end
    
    subgraph "Python API Usage"
        MEMORI["Memori(conn=factory)"]
        BUILD["config.storage.build()"]
    end
    
    subgraph "Database Schema"
        TABLES["memori_* tables:<br/>entity<br/>process<br/>session<br/>conversation<br/>conversation_message<br/>entity_fact<br/>knowledge_graph<br/>etc."]
    end
    
    START --> CONN
    CONN --> MEMORI
    MEMORI --> BUILD
    BUILD --> TABLES
```

**Note:** The `cockroachdb cluster start` command automatically executes `config.storage.build()` during cluster provisioning. For other databases, this must be called manually from Python code.

**Python Example:**
```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use connection string from CLI
engine = create_engine("postgresql://...")
SessionLocal = sessionmaker(bind=engine)

# Build schema (one-time operation)
Memori(conn=SessionLocal).config.storage.build()
```

**Sources:** [README.md:112-128](), [docs/getting-started/basic-usage.md:19-35](), [docs/features/Databases.md:129-138]()

---

## CLI Development and Testing

The CLI is included in the Memori package but excluded from unit tests that mock external services. Integration testing for CLI commands requires:

- Internet connectivity for API calls
- Valid API credentials for `quota` and `sign-up`
- CockroachDB infrastructure access for cluster commands

**Development Usage:**

The CLI can be invoked from a development environment using:

```bash
# From repository root with virtual environment active
uv run python -m memori <command>
```

**Testing Considerations:**

- Unit tests mock CLI command handlers to avoid external dependencies
- Integration tests require actual API keys set via environment variables
- CockroachDB commands are tested against provisioned infrastructure

**Sources:** [CONTRIBUTING.md:58-109](), [CONTRIBUTING.md:249-272]()

---

## Summary

The Memori CLI provides five primary capabilities:

1. **Environment Setup** (`setup`): Pre-cache models and data for optimal performance
2. **API Registration** (`sign-up`): Obtain API keys for increased rate limits
3. **Quota Monitoring** (`quota`): Track usage and limits
4. **Database Provisioning** (`cockroachdb cluster start`): Create serverless database infrastructure
5. **Database Management** (`cockroachdb cluster claim/delete`): Claim or remove provisioned clusters

All commands are designed to minimize friction in deployment and operation, enabling developers to focus on building AI applications rather than managing infrastructure.

**Sources:** [README.md:102-256](), [docs/cli.md:1-59](), [docs/Infrastructure.md:1-42]()

---

# Page: CLI Overview

# CLI Overview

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



This page introduces the Memori Command Line Interface (CLI), which provides administrative and operational tools for managing Memori integrations, database infrastructure, and Advanced Augmentation service access. The CLI is the primary interface for setup, configuration, and quota management tasks.

For detailed information on specific CLI capabilities, see:
- Database cluster provisioning: [CockroachDB Management](#8.2)
- API key and quota operations: [API Key Management](#8.3)
- Environment optimization: [Environment Setup](#8.4)

## Purpose and Scope

The Memori CLI serves three primary functions:

1. **Environment Management**: Pre-cache data and optimize first-run performance
2. **Infrastructure Provisioning**: Create and manage serverless database clusters
3. **Service Access Management**: Sign up for API keys and monitor usage quotas

The CLI is designed for operational tasks that occur outside the normal application runtime, such as initial setup, CI/CD integration, and administrative management.

**Sources:** [README.md:247-256](), [docs/cli.md:1-59]()

## CLI Entry Point

The Memori CLI is invoked as a Python module using the `-m` flag:

```bash
python -m memori
```

Executing this command without arguments displays a menu of available commands with parameter requirements. To execute a specific command:

```bash
python -m memori <command> [parameters]
```

The CLI interface is implemented in the `memori/__main__.py` module, which handles command parsing and routing to appropriate handlers.

**Sources:** [README.md:249-253](), [docs/cli.md:9-21]()

## CLI Command Architecture

```mermaid
graph TD
    ENTRY["python -m memori"]
    MENU["Command Menu<br/>(no args)"]
    
    subgraph "Environment Commands"
        SETUP["setup"]
        SETUP_HANDLER["Cache sentence-transformers<br/>Pre-download embeddings"]
    end
    
    subgraph "User Management Commands"
        SIGNUP["sign-up &lt;email&gt;"]
        QUOTA["quota"]
        SIGNUP_HANDLER["API Registration<br/>Returns API Key"]
        QUOTA_HANDLER["Query Usage Limits<br/>Display Available Quota"]
    end
    
    subgraph "Infrastructure Commands"
        CLUSTER["cockroachdb cluster"]
        START["start"]
        CLAIM["claim"]
        DELETE["delete"]
        START_HANDLER["Provision Serverless<br/>Return Connection URL"]
        CLAIM_HANDLER["Get Connection URL<br/>For Existing Cluster"]
        DELETE_HANDLER["Permanent Removal<br/>Delete All Data"]
    end
    
    ENTRY --> MENU
    ENTRY --> SETUP
    ENTRY --> SIGNUP
    ENTRY --> QUOTA
    ENTRY --> CLUSTER
    
    SETUP --> SETUP_HANDLER
    SIGNUP --> SIGNUP_HANDLER
    QUOTA --> QUOTA_HANDLER
    
    CLUSTER --> START
    CLUSTER --> CLAIM
    CLUSTER --> DELETE
    
    START --> START_HANDLER
    CLAIM --> CLAIM_HANDLER
    DELETE --> DELETE_HANDLER
```

This diagram maps CLI commands to their handler implementations. Each command category addresses a distinct operational concern: environment optimization, user service access, and database infrastructure management.

**Sources:** [README.md:103-244](), [docs/cli.md:23-59]()

## Available Commands

| Command | Parameters | Purpose | Required API Key |
|---------|-----------|---------|------------------|
| `setup` | None | Pre-cache embeddings and prepare environment | No |
| `sign-up` | `<email>` | Register for Advanced Augmentation API key | No |
| `quota` | None | Display current usage limits and available quota | Yes (for non-free tier) |
| `cockroachdb cluster start` | None | Provision new serverless CockroachDB cluster | No |
| `cockroachdb cluster claim` | None | Retrieve connection URL for existing cluster | No |
| `cockroachdb cluster delete` | None | Permanently delete cluster and all data | No |

**Sources:** [README.md:103-244](), [docs/cli.md:23-59]()

## Command Categories

### Environment Management

The `setup` command optimizes Memori's runtime performance by pre-downloading and caching the sentence-transformers model (`all-mpnet-base-v2`) used for embedding generation. Without this command, the first Memori execution will download the model automatically, adding latency to the initial run.

```bash
python -m memori setup
```

This command is optional but recommended for production deployments and CI/CD pipelines to ensure predictable execution times.

**Sources:** [README.md:103-110](), [docs/cli.md:44-50]()

### User Service Management

Two commands manage interaction with Memori's Advanced Augmentation service:

**Sign-Up:**
```bash
python -m memori sign-up developer@example.com
```

Registers an email address and returns an API key for Advanced Augmentation. The free tier provides IP-based rate limiting; API keys unlock higher quotas. Configure the key using the `MEMORI_API_KEY` environment variable.

**Quota Check:**
```bash
python -m memori quota
```

Displays current usage statistics and remaining quota for the Advanced Augmentation service. Without an API key, displays free tier limits. With an API key, shows account-specific quotas.

**Sources:** [README.md:222-243](), [docs/cli.md:36-42](), [docs/cli.md:53-58]()

### Database Infrastructure Management

The `cockroachdb cluster` subcommands provide serverless database provisioning for developers without existing database infrastructure:

```bash
python -m memori cockroachdb cluster start   # Create new cluster
python -m memori cockroachdb cluster claim   # Get connection URL
python -m memori cockroachdb cluster delete  # Remove cluster
```

These commands interact with CockroachDB's serverless offering, returning connection strings compatible with PostgreSQL drivers. The provisioned clusters are suitable for development, testing, and production workloads.

**Sources:** [README.md:190](), [docs/cli.md:23-34]()

## CLI Integration with Core System

```mermaid
graph TB
    CLI["python -m memori"]
    
    subgraph "CLI Commands"
        SETUP_CMD["setup"]
        SIGNUP_CMD["sign-up"]
        QUOTA_CMD["quota"]
        CLUSTER_CMD["cockroachdb cluster"]
    end
    
    subgraph "Memori Core Components"
        CONFIG["Config Manager"]
        STORAGE["Storage Manager"]
        API_CLIENT["Advanced Augmentation<br/>API Client"]
        EMBED["Embedding Service<br/>all-mpnet-base-v2"]
    end
    
    subgraph "External Services"
        AA_API["Memori Advanced<br/>Augmentation API"]
        CRDB["CockroachDB<br/>Serverless API"]
    end
    
    subgraph "Environment"
        ENV_VAR["MEMORI_API_KEY<br/>MEMORI_ENTERPRISE"]
        CACHE["~/.cache/<br/>sentence-transformers"]
    end
    
    CLI --> SETUP_CMD
    CLI --> SIGNUP_CMD
    CLI --> QUOTA_CMD
    CLI --> CLUSTER_CMD
    
    SETUP_CMD --> EMBED
    EMBED --> CACHE
    
    SIGNUP_CMD --> AA_API
    QUOTA_CMD --> AA_API
    AA_API --> ENV_VAR
    
    CLUSTER_CMD --> CRDB
    CRDB --> STORAGE
    
    CONFIG --> ENV_VAR
    API_CLIENT --> AA_API
```

The CLI provides operational tooling that prepares the environment for runtime usage. The `setup` command pre-populates the embedding model cache, while `sign-up` and `quota` manage access to the Advanced Augmentation API. The `cockroachdb cluster` commands provision database infrastructure that the Storage Manager can consume.

**Sources:** [README.md:103-256](), [docs/cli.md:1-59]()

## CLI vs Python API

The CLI and Python API serve distinct purposes:

| Aspect | CLI (`python -m memori`) | Python API (`Memori()`) |
|--------|-------------------------|-------------------------|
| **Timing** | Pre-runtime setup and administration | Application runtime |
| **Purpose** | Environment preparation, infrastructure provisioning | Memory capture and recall |
| **User** | DevOps, CI/CD pipelines, administrators | Application code |
| **Examples** | `setup`, `sign-up`, `quota`, cluster management | `.attribution()`, `.recall()`, `.openai.register()` |
| **Frequency** | One-time or periodic | Every application execution |

The CLI handles **operational concerns** (setup, provisioning, configuration) while the Python API handles **application concerns** (memory storage, context injection, recall).

**Sources:** [README.md:42-165](), [docs/cli.md:1-59]()

## CLI Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "python -m memori"
    participant Handler as "Command Handler"
    participant FS as "File System<br/>(Cache)"
    participant API as "External API<br/>(AA or CockroachDB)"
    participant Stdout as "Terminal Output"
    
    User->>CLI: Execute command with args
    CLI->>CLI: Parse command and parameters
    CLI->>Handler: Route to appropriate handler
    
    alt setup command
        Handler->>FS: Check cache for embeddings
        Handler->>API: Download all-mpnet-base-v2 (if needed)
        API-->>Handler: Model files
        Handler->>FS: Write to ~/.cache/
        Handler->>Stdout: "Setup complete"
    else sign-up command
        Handler->>API: POST /signup with email
        API-->>Handler: API key
        Handler->>Stdout: Display API key and instructions
    else quota command
        Handler->>API: GET /quota (with API key if set)
        API-->>Handler: Usage statistics
        Handler->>Stdout: Display quota information
    else cockroachdb cluster command
        Handler->>API: CockroachDB serverless API
        API-->>Handler: Cluster details and connection URL
        Handler->>Stdout: Display connection string
    end
    
    Handler-->>User: Command complete
```

CLI commands follow a consistent pattern: parse arguments, invoke the appropriate handler, interact with external services or the file system, and display results to the terminal. No persistent state is maintained in the CLI itself; all state is stored in environment variables, the file system cache, or external services.

**Sources:** [README.md:103-256](), [docs/cli.md:1-59]()

## Environment Variables Used by CLI

The CLI respects and configures these environment variables:

| Variable | Set By | Used By | Purpose |
|----------|--------|---------|---------|
| `MEMORI_API_KEY` | User (after `sign-up`) | `quota`, Python API | Authenticate with Advanced Augmentation |
| `MEMORI_ENTERPRISE` | User (enterprise customers) | Python API | Enable enterprise features |

The `sign-up` command outputs instructions for setting `MEMORI_API_KEY`. Once configured, this variable is automatically used by subsequent `quota` commands and all Python API operations that interact with Advanced Augmentation.

**Sources:** [README.md:229-233]()

## Common CLI Workflows

### Initial Setup Workflow

```bash
# 1. Install Memori
pip install memori

# 2. Optimize environment (optional but recommended)
python -m memori setup

# 3. Sign up for Advanced Augmentation
python -m memori sign-up developer@example.com

# 4. Configure API key (from sign-up output)
export MEMORI_API_KEY=<your-api-key>

# 5. Provision database (if needed)
python -m memori cockroachdb cluster start

# 6. Verify quota
python -m memori quota
```

### CI/CD Integration

For CI/CD pipelines, include the `setup` command to ensure the embedding model is cached:

```yaml
# Example GitHub Actions snippet
- name: Setup Memori
  run: python -m memori setup
  
- name: Run tests
  run: pytest
  env:
    MEMORI_API_KEY: ${{ secrets.MEMORI_API_KEY }}
```

This prevents model downloads during test execution, improving pipeline performance and reliability.

**Sources:** [README.md:103-165](), [CONTRIBUTING.md:8-77]()

## CLI Design Principles

The Memori CLI follows these design principles:

1. **Zero Configuration**: All commands work without configuration files
2. **Output Clarity**: Commands provide clear instructions and next steps
3. **Idempotency**: Commands like `setup` can be run multiple times safely
4. **Fail-Safe**: Database deletion requires explicit confirmation
5. **Discoverability**: Running `python -m memori` without arguments shows available commands

These principles ensure the CLI is approachable for new users while remaining powerful for automation and scripting scenarios.

**Sources:** [docs/cli.md:1-59]()

---

# Page: Database Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This page documents the command-line tools and scripts for initializing database schemas in the Memori development environment. These tools are primarily used for local development, integration testing, and CI/CD pipelines. For information about connecting to databases in production applications, see [Database Integrations](#5). For details about the storage layer architecture, see [Storage Manager](#10.3).

## Overview

Memori requires database tables to store conversations, messages, entity facts, process attributes, and knowledge graphs. The database management tools create these schemas across multiple supported database systems. All commands are executed via the Makefile and run Python initialization scripts located in the `tests/build/` directory.

The initialization process creates the following core tables:
- `memori_conversation` - Conversation metadata and temporal grouping
- `memori_conversation_message` - Individual LLM interaction messages
- `memori_entity_fact` - Facts about entities with embeddings
- `memori_process_attribute` - Process attributes (skills, rules)
- `memori_knowledge_graph` - Semantic triples (subject-predicate-object)

Sources: [Makefile:22-41](), [CONTRIBUTING.md:86-91]()

## Database Initialization Commands

### Command Structure

All database initialization commands follow the pattern:

```bash
make init-<database>
```

These commands execute within the Docker development container, setting `PYTHONPATH=/app` and running the corresponding Python script from `tests/build/`.

**Sources:** [Makefile:22-41]()

### Command Reference Table

| Command | Database System | Script Path | Purpose |
|---------|----------------|-------------|---------|
| `make init-db` | All configured databases | `tests/database/init_db.py` | General initialization (deprecated) |
| `make init-postgres` | PostgreSQL | `tests/build/postgresql.py` | PostgreSQL/Neon/Supabase/CockroachDB schema |
| `make init-mysql` | MySQL/MariaDB | `tests/build/mysql.py` | MySQL/MariaDB schema |
| `make init-oceanbase` | OceanBase | `tests/build/oceanbase.py` | OceanBase/SeekDB schema |
| `make init-oracle` | Oracle | `tests/build/oracle.py` | Oracle Database schema |
| `make init-mongodb` | MongoDB | `tests/build/mongodb.py` | MongoDB collections |
| `make init-sqlite` | SQLite | `tests/build/sqlite.py` | SQLite schema (dev/test only) |

**Sources:** [Makefile:22-41](), [CONTRIBUTING.md:86-91]()

## Initialization Workflow

```mermaid
flowchart TB
    Developer["Developer"]
    DevUp["make dev-up"]
    DockerEnv["Docker Environment<br/>PostgreSQL, MySQL, MongoDB containers"]
    DevShell["make dev-shell"]
    InitCmd["make init-<database>"]
    PythonScript["Python Script<br/>tests/build/<database>.py"]
    ConnFactory["Connection Factory<br/>Database-specific connection"]
    Registry["Registry.adapter()"]
    Adapter["BaseStorageAdapter<br/>(SQL/MongoDB)"]
    Driver["Database Driver<br/>Creates schema"]
    DB[(Database)]
    Ready["Schema Ready<br/>for Testing"]
    
    Developer -->|1| DevUp
    DevUp -->|"Starts"| DockerEnv
    Developer -->|2| DevShell
    DevShell -->|3| InitCmd
    InitCmd -->|"Executes"| PythonScript
    PythonScript -->|"Creates"| ConnFactory
    ConnFactory -->|"Registers"| Registry
    Registry -->|"Returns"| Adapter
    Adapter -->|"Creates"| Driver
    Driver -->|"Executes DDL"| DB
    DB -->|"Returns"| Ready
```

**Sources:** [Makefile:9-41](), [memori/storage/_connection.py:19-47]()

## Docker Development Environment

### Environment Setup

The Docker environment provides isolated database instances for development:

```bash
# Start all database containers
make dev-up

# Enter development container
make dev-shell

# Initialize database schemas
make init-postgres
make init-mysql
make init-mongodb
```

The `docker-compose.yml` (not shown in provided files) starts:
- PostgreSQL (port 5432)
- MySQL (port 3306)
- MongoDB (port 27017)
- Mongo Express web UI (port 8081)

**Sources:** [Makefile:9-20](), [CONTRIBUTING.md:38-56]()

### Environment Variables

Database connections require environment variables, typically stored in `.env`:

```bash
# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=memori
POSTGRES_PASSWORD=memori
POSTGRES_DB=memori

# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=memori
MYSQL_PASSWORD=memori
MYSQL_DB=memori

# MongoDB
MONGODB_URI=mongodb://localhost:27017/memori
```

**Sources:** [CONTRIBUTING.md:42-45]()

## Initialization Scripts Architecture

```mermaid
flowchart LR
    subgraph BuildScripts["tests/build/"]
        PostgreSQL["postgresql.py"]
        MySQL["mysql.py"]
        OceanBase["oceanbase.py"]
        Oracle["oracle.py"]
        MongoDB["mongodb.py"]
        SQLite["sqlite.py"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        ConnFactory["Connection Factory"]
        Registry["Registry"]
        SQLAdapter["SQL Adapter"]
        MongoAdapter["MongoDB Adapter"]
    end
    
    subgraph Drivers["Database Drivers"]
        ConvDriver["ConversationDriver"]
        EntityDriver["EntityDriver"]
        ProcessDriver["ProcessDriver"]
        KGDriver["KnowledgeGraphDriver"]
    end
    
    PostgreSQL -->|"Creates connection"| ConnFactory
    MySQL -->|"Creates connection"| ConnFactory
    OceanBase -->|"Creates connection"| ConnFactory
    Oracle -->|"Creates connection"| ConnFactory
    MongoDB -->|"Creates connection"| ConnFactory
    SQLite -->|"Creates connection"| ConnFactory
    
    ConnFactory -->|"Detects type"| Registry
    Registry -->|"SQL DBs"| SQLAdapter
    Registry -->|"Document DB"| MongoAdapter
    
    SQLAdapter --> ConvDriver
    SQLAdapter --> EntityDriver
    SQLAdapter --> ProcessDriver
    SQLAdapter --> KGDriver
    
    MongoAdapter --> ConvDriver
    MongoAdapter --> EntityDriver
    MongoAdapter --> ProcessDriver
    MongoAdapter --> KGDriver
```

**Sources:** [Makefile:25-41](), [memori/storage/_connection.py:19-47]()

## Schema Structure

### SQL Databases (PostgreSQL, MySQL, Oracle, SQLite, OceanBase, CockroachDB)

The SQL schema includes the following tables:

1. **memori_conversation**
   - `id` (primary key)
   - `entity_id` (foreign key)
   - `process_id` (foreign key)
   - `session_id`
   - `summary` (text)
   - `created_at`, `updated_at` (timestamps)

2. **memori_conversation_message**
   - `id` (primary key)
   - `conversation_id` (foreign key)
   - `role` (user/assistant/system)
   - `content` (text)
   - `created_at` (timestamp)

3. **memori_entity_fact**
   - `id` (primary key)
   - `entity_id` (foreign key)
   - `fact` (text)
   - `embedding` (vector/JSON - database-specific)
   - `created_at` (timestamp)

4. **memori_process_attribute**
   - `id` (primary key)
   - `process_id` (foreign key)
   - `attribute` (text)
   - `created_at` (timestamp)

5. **memori_knowledge_graph**
   - `id` (primary key)
   - `entity_id` (foreign key)
   - `subject_name`, `subject_type`
   - `predicate`
   - `object_name`, `object_type`
   - `created_at` (timestamp)

### MongoDB Collections

MongoDB uses collections with flexible schemas:

1. **memori_conversation** - Conversation documents
2. **memori_conversation_message** - Message subdocuments/references
3. **memori_entity_fact** - Fact documents with BSON-encoded embeddings
4. **memori_process_attribute** - Process attribute documents
5. **memori_knowledge_graph** - Knowledge graph relationship documents

**Sources:** Based on system architecture diagrams and storage layer design

## Usage in Integration Testing

### CI/CD Pipeline

The GitHub Actions integration workflow uses these commands:

```yaml
- name: Install dependencies
  run: uv sync --dev

- name: Run Integration Tests
  run: uv run pytest tests/integration/ -v
```

The integration tests connect to databases using environment variables set in the workflow. Each test provider (OpenAI, Anthropic, Google, xAI, Bedrock) can be tested independently.

**Sources:** [.github/workflows/integration.yml:45-118]()

### Test Structure

Integration tests verify:
1. Database connection and schema initialization
2. Storage of conversations and messages
3. Entity fact persistence with embeddings
4. Knowledge graph triple storage
5. Multi-database compatibility

Example test verification pattern:

```python
# After LLM call
conversation_id = memori_instance.config.cache.conversation_id

# Verify storage
conversation = memori_instance.config.storage.driver.conversation.read(
    conversation_id
)
assert conversation is not None
```

**Sources:** [tests/integration/providers/test_anthropic.py:476-492]()

## Connection Context Manager

The `connection_context()` function manages database lifecycle:

```mermaid
flowchart TB
    ConnFactory["conn_factory()"]
    Registry["Registry.adapter(conn_factory)"]
    Adapter["BaseStorageAdapter"]
    Driver["Database Driver"]
    Yield["yield conn, adapter, driver"]
    Success["adapter.commit()"]
    Error["adapter.rollback()"]
    Close["adapter.close()"]
    
    ConnFactory -->|"Creates connection"| Registry
    Registry -->|"Detects & wraps"| Adapter
    Adapter -->|"Creates"| Driver
    Driver --> Yield
    Yield -->|"No exception"| Success
    Yield -->|"Exception"| Error
    Success --> Close
    Error --> Close
```

The context manager:
1. Creates a connection via the factory
2. Detects connection type and creates adapter
3. Instantiates the appropriate driver
4. Commits on success, rolls back on error
5. Always closes the connection

**Sources:** [memori/storage/_connection.py:19-47](), [tests/storage/test_connection.py:1-106]()

## Advanced Augmentation Integration

Database initialization is required before running Advanced Augmentation, which stores extracted facts and knowledge graphs:

```mermaid
flowchart LR
    InitDB["make init-postgres"]
    Schema[(Database Schema)]
    AACall["Advanced Augmentation API"]
    ExtractedData["Extracted Facts & Triples"]
    DbWriter["DbWriterRuntime<br/>Batch Writer"]
    Storage["Database Storage"]
    
    InitDB -->|"Creates"| Schema
    Schema -->|"Ready"| AACall
    AACall -->|"Returns"| ExtractedData
    ExtractedData -->|"Enqueued"| DbWriter
    DbWriter -->|"Batch writes"| Storage
```

The augmentation process stores:
- Entity facts in `memori_entity_fact` with embeddings
- Process attributes in `memori_process_attribute`
- Semantic triples in `memori_knowledge_graph`
- Conversation summaries in `memori_conversation`

**Sources:** [tests/memory/augmentation/test_advanced_augmentation.py:313-386]()

## Pre-commit Hooks

The pre-commit configuration runs pytest before commits, which requires initialized databases for some tests:

```yaml
- id: pytest
  name: pytest
  entry: uv run pytest --ignore=tests/benchmarks --ignore=tests/integration
  language: system
  pass_filenames: false
  always_run: true
```

Note: Integration tests are excluded from pre-commit to avoid requiring API keys and database setup for every commit.

**Sources:** [.pre-commit-config.yaml:27-32]()

## Cleanup Commands

```bash
# Stop containers but keep data
make dev-down

# Remove containers and volumes (destroys data)
make dev-clean

# Complete cleanup including Docker cache
make clean
```

The `clean` target also removes Python cache files:
- `__pycache__/` directories
- `.pytest_cache/` directories
- `*.egg-info/` directories

**Sources:** [Makefile:46-81]()

## Best Practices

1. **Initialize before testing**: Always run `make init-<database>` before running integration tests
2. **Use Docker for development**: Avoid polluting local database installations
3. **Environment isolation**: Keep `.env` file out of version control
4. **Multi-database testing**: Test against multiple databases to ensure compatibility
5. **CI/CD consistency**: Ensure CI environment matches local Docker setup

**Sources:** [CONTRIBUTING.md:112-142]()

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/_exceptions.py](memori/_exceptions.py)
- [memori/_network.py](memori/_network.py)
- [tests/test_legacy_package_warning.py](tests/test_legacy_package_warning.py)
- [tests/test_network.py](tests/test_network.py)

</details>



This document covers the API key system for Memori Advanced Augmentation, including sign-up, configuration, and quota management. API keys enable increased rate limits for the Advanced Augmentation service, which runs in the background to extract facts, preferences, and other structured information from conversations.

For information about the Advanced Augmentation service itself, see [Advanced Augmentation](#7.1). For general CLI usage, see [CLI Overview](#8.1). For environment setup commands, see [Environment Setup](#8.4).

## Overview

Memori Advanced Augmentation operates on a two-tier model to provide memory enhancement capabilities:

| Tier | Authentication | Rate Limit | Use Case |
|------|---------------|------------|----------|
| **Free Tier** | None (IP-based) | Limited requests per IP | Development, testing, small projects |
| **API Key Tier** | `MEMORI_API_KEY` | Increased limits | Production, higher volume applications |

Both tiers provide the same memory enhancement features (facts, preferences, skills, rules, events, attributes, people, relationships). The difference is solely in rate limits.

**Sources:** [README.md:200-233](), [docs/advanced-augmentation.md:1-97]()

## Rate Limiting Architecture

```mermaid
graph TB
    subgraph "User Application"
        APP["Application Code"]
        ENV["Environment Variables"]
    end
    
    subgraph "Memori SDK"
        STORAGE["Storage Manager"]
        AUG["Augmentation Manager"]
    end
    
    subgraph "Advanced Augmentation Service"
        API["Memori API"]
        IPLIMIT["IP Rate Limiter"]
        KEYLIMIT["API Key Rate Limiter"]
    end
    
    APP -->|"Conversation captured"| STORAGE
    STORAGE -->|"Async trigger"| AUG
    AUG -->|"No MEMORI_API_KEY"| IPLIMIT
    AUG -->|"With MEMORI_API_KEY"| KEYLIMIT
    ENV -->|"MEMORI_API_KEY"| AUG
    
    IPLIMIT -->|"Free tier limits"| API
    KEYLIMIT -->|"Increased limits"| API
    API -->|"Enhanced data"| AUG
    AUG -->|"Store facts/embeddings"| STORAGE
```

**Key Components:**
- **IP Rate Limiter**: Identifies requests by source IP address, applies conservative limits
- **API Key Rate Limiter**: Identifies requests by `MEMORI_API_KEY`, applies higher limits
- **Augmentation Manager**: Routes requests based on presence of API key in environment

**Sources:** [README.md:220-233](), [docs/advanced-augmentation.md:1-97](), [docs/features/Architecture.md:73-81]()

## Sign-Up Process

### CLI Sign-Up Command

The `sign-up` command provides a streamlined way to register for an API key:

```bash
python -m memori sign-up <email_address>
```

**Example:**
```bash
python -m memori sign-up developer@example.com
```

**Sources:** [README.md:221-225](), [docs/cli.md:52-58](), [CONTRIBUTING.md:256-264]()

### Sign-Up Flow Diagram

```mermaid
sequenceDiagram
    participant CLI as "python -m memori"
    participant API as "Memori API"
    participant EMAIL as "Email System"
    participant USER as "Developer"
    
    USER->>CLI: sign-up developer@example.com
    CLI->>API: POST /sign-up
    API->>API: Create account record
    API->>EMAIL: Send API key email
    EMAIL->>USER: Email with MEMORI_API_KEY
    USER->>USER: Copy API key
    
    Note over USER: Configure environment
```

**Process Steps:**
1. Execute `sign-up` CLI command with email address
2. CLI sends registration request to Memori API
3. API provisions account and generates unique API key
4. API key is delivered via email
5. Developer configures API key in environment

**Alternative Registration:**
- Web interface: [https://app.memorilabs.ai/signup](https://app.memorilabs.ai/signup)
- Account management: [https://memorilabs.ai/](https://memorilabs.ai/)

**Sources:** [README.md:221-225](), [docs/cli.md:52-58](), [docs/getting-started/Installation.md:86-116]()

## API Key Configuration

### Configuration Methods

Three methods are available for configuring the `MEMORI_API_KEY` environment variable:

#### Method 1: Environment Variable (Recommended)

```bash
export MEMORI_API_KEY="your-api-key-here"
```

Best for:
- Production deployments
- Container environments
- CI/CD pipelines

#### Method 2: .env File

Create a `.env` file in your project root:

```
MEMORI_API_KEY=your-api-key-here
```

Best for:
- Local development
- Multiple environment configurations
- Projects using python-dotenv

#### Method 3: System-Wide Configuration

Add to shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export MEMORI_API_KEY="your-api-key-here"
```

Best for:
- Personal development machine
- Consistent access across projects

**Sources:** [README.md:229-233](), [docs/getting-started/Installation.md:86-103]()

### Environment Variable Detection

```mermaid
graph LR
    subgraph "Application Startup"
        INIT["Memori Initialization"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["Config Manager"]
        ENVCHECK["Environment Check"]
    end
    
    subgraph "Augmentation System"
        AUG["Augmentation Manager"]
        APIKEY["API Key Present"]
        NOKEY["No API Key"]
    end
    
    INIT --> CONFIG
    CONFIG --> ENVCHECK
    ENVCHECK -->|"MEMORI_API_KEY exists"| APIKEY
    ENVCHECK -->|"MEMORI_API_KEY missing"| NOKEY
    APIKEY -->|"Higher limits"| AUG
    NOKEY -->|"IP-based limits"| AUG
```

**Configuration Resolution:**
- Environment variables are checked at runtime
- No configuration required in code
- API key used automatically when present
- System falls back to IP-based limits gracefully

**Sources:** [docs/features/Architecture.md:150-157](), [README.md:229-233]()

## Quota Management

### Checking Quota via CLI

The `quota` command displays current usage and limits:

```bash
python -m memori quota
```

**Output Information:**
- Current usage count
- Rate limit ceiling
- Reset time/period
- Account status

**Sources:** [README.md:235-244](), [docs/cli.md:36-42](), [CONTRIBUTING.md:251-264]()

### Quota Check Flow

```mermaid
sequenceDiagram
    participant CLI as "python -m memori quota"
    participant ENV as "Environment"
    participant API as "Memori API"
    participant DB as "Usage Database"
    
    CLI->>ENV: Read MEMORI_API_KEY
    
    alt API Key Present
        CLI->>API: GET /quota?api_key=xxx
        API->>DB: Query usage by API key
        DB-->>API: Usage data
        API-->>CLI: Quota response
        CLI->>CLI: Display API key limits
    else No API Key
        CLI->>API: GET /quota (IP-based)
        API->>DB: Query usage by IP address
        DB-->>API: Usage data
        API-->>CLI: Quota response
        CLI->>CLI: Display IP-based limits
    end
    
    CLI->>CLI: Format and print quota info
```

**Quota Response Structure:**
- **Limit**: Maximum requests allowed in time period
- **Used**: Number of requests consumed
- **Remaining**: Available requests
- **Reset**: When quota resets (timestamp or duration)

**Sources:** [README.md:235-244](), [docs/cli.md:36-42]()

### Quota Enforcement Points

```mermaid
graph TB
    subgraph "Conversation Flow"
        CONV["LLM Conversation"]
        STORE["Storage Manager"]
    end
    
    subgraph "Background Processing"
        TRIGGER["Augmentation Trigger"]
        QUEUE["Processing Queue"]
    end
    
    subgraph "API Gateway"
        GATEWAY["Memori API Gateway"]
        RATELIMIT["Rate Limit Check"]
        QUOTA["Quota Validation"]
    end
    
    subgraph "Processing"
        AUGMENT["Advanced Augmentation"]
        EXTRACT["Fact Extraction"]
        EMBED["Embedding Generation"]
    end
    
    CONV --> STORE
    STORE --> TRIGGER
    TRIGGER --> QUEUE
    QUEUE --> GATEWAY
    
    GATEWAY --> RATELIMIT
    RATELIMIT --> QUOTA
    
    QUOTA -->|"Within quota"| AUGMENT
    QUOTA -->|"Quota exceeded"| REJECT["Request Rejected"]
    
    AUGMENT --> EXTRACT
    EXTRACT --> EMBED
    EMBED --> STORE
```

**Enforcement Behavior:**
- Rate limiting occurs at API gateway level
- Requests exceeding quota are rejected with HTTP 429
- Application functionality continues (conversation storage still works)
- Augmentation deferred until quota resets
- Email notification sent when quota exceeded

**Sources:** [README.md:235-246](), [docs/advanced-augmentation.md:1-97]()

## API Key Usage in System

### Integration Points

The `MEMORI_API_KEY` is used exclusively for communication with the Advanced Augmentation service:

| Component | Usage | API Key Required |
|-----------|-------|------------------|
| LLM Wrapper | Conversation capture | No |
| Storage Manager | Database persistence | No |
| Recall API | Semantic search | No |
| Augmentation Manager | Background processing | Yes (for higher limits) |
| CLI Commands | Account management | Yes (for `quota` with key) |

**Sources:** [docs/features/Architecture.md:73-81](), [README.md:200-233]()

### Augmentation Request Flow

```mermaid
sequenceDiagram
    participant STORAGE as "Storage Manager"
    participant AUG as "Augmentation Manager"
    participant ENV as "os.environ"
    participant API as "Memori API"
    participant DB as "Database"
    
    STORAGE->>AUG: Trigger augmentation (async)
    AUG->>ENV: Check MEMORI_API_KEY
    
    alt API Key Configured
        ENV-->>AUG: MEMORI_API_KEY value
        AUG->>API: POST /augment<br/>Headers: {"X-API-Key": "xxx"}
        API->>API: Validate API key
        API->>API: Check quota (key-based)
        API->>API: Process with higher limits
    else No API Key
        ENV-->>AUG: None
        AUG->>API: POST /augment<br/>No auth header
        API->>API: Get client IP
        API->>API: Check quota (IP-based)
        API->>API: Process with free limits
    end
    
    API-->>AUG: Enhanced data
    AUG->>DB: Store facts, embeddings, triples
```

**Key Points:**
- API key checked from environment at request time
- Key passed as authentication header to Memori API
- API validates key and determines rate limit tier
- Enhanced data returned to augmentation manager
- Results persisted to local database

**Sources:** [docs/features/Architecture.md:134-148](), [README.md:200-233]()

### Database vs. API Key Relationship

```mermaid
graph TB
    subgraph "Local Infrastructure"
        APP["Application"]
        MEMORI["Memori SDK"]
        DB[(Database)]
    end
    
    subgraph "API Configuration"
        NOKEY["No API Key<br/>(IP-based limits)"]
        WITHKEY["With API Key<br/>(Increased limits)"]
    end
    
    subgraph "Remote Service"
        AUGAPI["Advanced Augmentation API"]
    end
    
    APP --> MEMORI
    MEMORI <-->|"Conversation storage<br/>Fact retrieval"| DB
    
    MEMORI -.->|"Background augmentation"| NOKEY
    MEMORI -.->|"Background augmentation"| WITHKEY
    
    NOKEY -.-> AUGAPI
    WITHKEY -.-> AUGAPI
    
    AUGAPI -.->|"Enhanced memories"| MEMORI
    MEMORI -->|"Store results"| DB
    
    Note over DB: Your database (PostgreSQL, MySQL, etc.)
    Note over AUGAPI: Memori-hosted service
```

**Important Distinction:**
- **Database connection**: Required for all Memori functionality
- **API key**: Optional, only affects Advanced Augmentation limits
- **Storage**: Always local to your infrastructure
- **Augmentation**: Remote processing with local result storage

**Sources:** [docs/features/Architecture.md:1-158](), [README.md:112-165]()

## Quota Exceeded Scenarios

### Handling Quota Limits

When quota is exceeded, the system behaves as follows:

```mermaid
stateDiagram-v2
    [*] --> ConversationCaptured
    ConversationCaptured --> QueueForAugmentation
    QueueForAugmentation --> SendToAPI
    
    SendToAPI --> CheckQuota
    
    CheckQuota --> WithinQuota: Quota available
    CheckQuota --> QuotaExceeded: Quota exceeded
    
    WithinQuota --> ProcessAugmentation
    ProcessAugmentation --> StoreEnhancedData
    StoreEnhancedData --> [*]
    
    QuotaExceeded --> LogError
    QuotaExceeded --> SendNotification: If API key
    LogError --> [*]
    SendNotification --> [*]
    
    note right of QuotaExceeded
        Conversation still stored
        Recall API still works
        Only augmentation deferred
    end note
```

**Behavior Table:**

| Functionality | Quota OK | Quota Exceeded |
|--------------|----------|----------------|
| Conversation storage | ✓ Works | ✓ Works |
| Message persistence | ✓ Works | ✓ Works |
| Recall API | ✓ Works | ✓ Works |
| Session management | ✓ Works | ✓ Works |
| Fact extraction | ✓ Works | ✗ Deferred |
| Embedding generation | ✓ Works | ✗ Deferred |
| Preference extraction | ✓ Works | ✗ Deferred |

**Notification:**
- Email sent to registered address (if API key in use)
- CLI warning when checking quota
- No application errors thrown

**Sources:** [README.md:235-246](), [docs/advanced-augmentation.md:1-97]()

## Troubleshooting

### Common Issues

#### API Key Not Working

**Symptoms:**
- Quota check shows IP-based limits despite configuring key
- Augmentation requests still rate-limited

**Diagnosis:**
```bash
# Verify environment variable is set
echo $MEMORI_API_KEY

# Check quota with key
python -m memori quota
```

**Solutions:**
1. Ensure variable exported in current shell session
2. Restart application after setting environment variable
3. Verify no extra whitespace in API key value
4. Check key hasn't expired (rare, but possible)

#### Quota Exceeded Unexpectedly

**Symptoms:**
- Augmentation stops working
- Email notification received

**Diagnosis:**
```bash
# Check current usage
python -m memori quota
```

**Solutions:**
1. Review application volume (conversations per hour)
2. Check for multiple applications using same key
3. Contact support for limit increase if needed
4. Consider implementing conversation throttling

#### Cannot Sign Up

**Symptoms:**
- Sign-up command fails
- No email received

**Solutions:**
1. Verify email address format
2. Check spam/junk folder for API key email
3. Ensure network connectivity to Memori API
4. Try web sign-up as alternative: [https://app.memorilabs.ai/signup](https://app.memorilabs.ai/signup)

**Sources:** [README.md:220-255](), [docs/cli.md:1-58]()

### Verification Checklist

Use this checklist to verify API key configuration:

- [ ] API key obtained via `sign-up` or web interface
- [ ] `MEMORI_API_KEY` environment variable set
- [ ] Variable accessible in application environment
- [ ] Quota check shows API key limits (not IP limits)
- [ ] Application restarted after configuration
- [ ] Database connection working independently
- [ ] Basic Memori functionality operational (conversation storage)

**Sources:** [docs/getting-started/Installation.md:86-116](), [CONTRIBUTING.md:256-264]()

## Best Practices

### Development vs. Production

| Environment | Recommendation | Rationale |
|------------|---------------|-----------|
| **Local Development** | Free tier (no key) | Sufficient for testing, no setup required |
| **CI/CD Testing** | Free tier (no key) | Tests don't need augmentation |
| **Staging** | API key | Match production behavior |
| **Production** | API key (required) | Higher limits, predictable performance |

### Security Guidelines

1. **Never commit API keys to version control**
   - Use `.env` files (add to `.gitignore`)
   - Use environment variables
   - Use secret management systems

2. **Rotate keys periodically**
   - Generate new key via CLI or web interface
   - Update environment configuration
   - Verify new key working before removing old

3. **Separate keys per environment**
   - Development key (if needed)
   - Staging key
   - Production key
   - Enables independent quota tracking

4. **Monitor quota usage**
   - Run `python -m memori quota` regularly
   - Set up alerts for high usage
   - Plan capacity for growth

**Sources:** [README.md:220-255](), [docs/getting-started/Installation.md:86-116]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document covers environment configuration for the Memori SDK, including model downloads, environment variables, API key management, and CLI tools. For database connection setup and schema initialization, see [Database Setup](#2.4). For installation instructions, see [Installation](#2.1).

## Purpose and Scope

Environment setup involves preparing the runtime environment for Memori to function efficiently. This includes downloading machine learning models, configuring API keys, setting environment variables, and using CLI tools for account management. Proper environment setup ensures optimal performance and avoids delays during initial execution.

---

## Model Setup

### Overview

Memori uses the `all-mpnet-base-v2` sentence transformer model for generating embeddings during semantic search operations. This model must be downloaded before Memori can perform recall operations.

Sources: [docs/getting-started/basic-usage.md:9-17](), [docs/troubleshooting.md:525-543]()

### Setup Command

```bash
python -m memori setup
```

This command performs the following operations:

1. Downloads the `all-mpnet-base-v2` model from Hugging Face
2. Caches the model locally for future use
3. Verifies model integrity
4. Prepares the environment for faster execution

**Execution Time**: First-time setup takes 1-3 minutes depending on network speed. The model is approximately 420MB.

Sources: [docs/getting-started/basic-usage.md:13-17]()

### When to Run Setup

```mermaid
graph TD
    Start["Application Startup"]
    CheckModel{"Model<br/>Cached?"}
    RunSetup["Auto-download Model<br/>(slow first run)"]
    UseModel["Use Cached Model<br/>(fast execution)"]
    
    Start --> CheckModel
    CheckModel -->|No| RunSetup
    CheckModel -->|Yes| UseModel
    RunSetup --> UseModel
```

**Manual Setup (Recommended)**: Run `python -m memori setup` once after installation

```bash
pip install memori
python -m memori setup
```

**Automatic Setup**: If not run manually, Memori downloads the model on first execution, causing a delay only on the first run.

Sources: [docs/getting-started/basic-usage.md:9-17](), [docs/troubleshooting.md:525-543]()

### CI/CD Integration

For automated deployment pipelines, include the setup command in your build process:

```bash
# Dockerfile or build script
RUN pip install memori && python -m memori setup
```

This pre-downloads the model in the deployment environment, ensuring consistent performance.

Sources: [docs/troubleshooting.md:542-543]()

---

## Environment Variables

### Core Configuration Variables

Memori uses environment variables for API keys, database connections, and runtime configuration. These variables are read from the system environment or a `.env` file.

```mermaid
graph LR
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "Environment Sources"
        EnvVar["System Environment<br/>export VAR=value"]
        DotEnv[".env File<br/>VAR=value"]
    end
    
    subgraph "Memori Config"
        Config["memori._config.Config"]
    end
    
    subgraph "External Services"
        MemoriAPI["Memori API<br/>Advanced Augmentation"]
        LLMProvider["LLM Providers<br/>OpenAI/Anthropic/etc"]
        Database["Database<br/>PostgreSQL/MySQL/etc"]
    end
    
    EnvVar --> Config
    DotEnv --> Config
    App --> Config
    Config --> MemoriAPI
    Config --> LLMProvider
    Config --> Database
```

Sources: [docs/getting-started/installation.md:105-136](), [docs/troubleshooting.md:186-220]()

### MEMORI_API_KEY

**Purpose**: Authentication for Advanced Augmentation API

**Required**: No (rate-limited by IP without key)

**Setup Options**:

1. **Environment Variable**:
   ```bash
   export MEMORI_API_KEY="your-api-key-here"
   ```

2. **.env File**:
   ```bash
   # .env file
   MEMORI_API_KEY=your-api-key-here
   ```

3. **CLI Sign-up**:
   ```bash
   python -m memori sign-up your-email@example.com
   ```

Sources: [docs/getting-started/installation.md:105-128](), [CONTRIBUTING.md:252-265]()

### LLM Provider Keys

```bash
# OpenAI
export OPENAI_API_KEY="sk-..."

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-..."

# Google
export GOOGLE_API_KEY="AIza..."

# AWS Bedrock (uses AWS credentials)
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_REGION="us-east-1"
```

Sources: [docs/getting-started/quickstart.md:32-37](), [CONTRIBUTING.md:132-135]()

### Database Connection Strings

Environment variables for database connections (optional - can be passed directly to `Memori` constructor):

```bash
# PostgreSQL
export DATABASE_URL="postgresql+psycopg://user:pass@host:5432/db"

# MySQL
export MYSQL_DATABASE_URL="mysql+pymysql://user:pass@host:3306/db"

# MongoDB
export MONGODB_URL="mongodb://user:pass@host:27017/db"

# OceanBase
export OCEANBASE_DATABASE_URL="mysql+oceanbase://root:@host:2881/db?charset=utf8mb4"

# CockroachDB (uses PostgreSQL connection string)
export MEMORI_COCKROACHDB_CONNECTION_STRING="postgresql+psycopg://user:pass@host:26257/db"
```

Sources: [docker-compose.yml:16-23](), [docs/troubleshooting.md:73-107]()

### Configuration Variables

```bash
# Test mode (routes to staging API)
export MEMORI_TEST_MODE="1"

# Enterprise mode
export MEMORI_ENTERPRISE="1"

# Request timeout (seconds)
export MEMORI_REQUEST_TIMEOUT="10"
```

Sources: [docs/troubleshooting.md:592-601](), [docs/troubleshooting.md:395-399]()

---

## CLI Commands

### Command Structure

```mermaid
graph TD
    CLI["python -m memori"]
    Setup["setup<br/>Download models"]
    SignUp["sign-up &lt;email&gt;<br/>Register for API key"]
    Quota["quota<br/>Check usage/limits"]
    
    CLI --> Setup
    CLI --> SignUp
    CLI --> Quota
```

Sources: [CONTRIBUTING.md:252-265]()

### setup

**Purpose**: Download and cache the embedding model

**Usage**:
```bash
python -m memori setup
```

**Output**:
- Downloads `all-mpnet-base-v2` model (~420MB)
- Caches to local directory
- Reports completion status

**When to Use**:
- After initial installation
- Before deploying to production
- In CI/CD build pipelines

Sources: [docs/getting-started/basic-usage.md:9-17](), [docs/troubleshooting.md:534-543]()

### sign-up

**Purpose**: Register for Advanced Augmentation API key

**Usage**:
```bash
python -m memori sign-up your-email@example.com
```

**Output**:
- Submits registration request
- Returns API key (if approved immediately)
- Provides instructions for next steps

**When to Use**:
- When you exceed IP-based rate limits
- For production deployments
- To increase augmentation quota

Sources: [docs/getting-started/installation.md:123-128](), [CONTRIBUTING.md:255-260]()

### quota

**Purpose**: Check API usage and limits

**Usage**:
```bash
python -m memori quota
```

**Output**:
```
Current Usage: 245 / 1000 augmentations
Remaining: 755
Reset Date: 2024-01-31
```

**When to Use**:
- Monitor usage patterns
- Plan capacity requirements
- Debug quota exceeded errors

Sources: [docs/getting-started/installation.md:129-134](), [CONTRIBUTING.md:255-257]()

---

## Environment Setup Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "python -m memori"
    participant HF as "Hugging Face<br/>Model Hub"
    participant API as "Memori API"
    participant FS as "File System<br/>Cache"
    
    Note over Dev,FS: Initial Setup
    Dev->>CLI: pip install memori
    Dev->>CLI: python -m memori setup
    CLI->>HF: Download all-mpnet-base-v2
    HF-->>CLI: Model files (420MB)
    CLI->>FS: Cache model locally
    CLI-->>Dev: Setup complete
    
    Note over Dev,API: API Key Registration
    Dev->>CLI: python -m memori sign-up email@example.com
    CLI->>API: POST /sign-up
    API-->>CLI: API key
    CLI-->>Dev: MEMORI_API_KEY=...
    
    Note over Dev,API: Usage Monitoring
    Dev->>CLI: python -m memori quota
    CLI->>API: GET /quota
    API-->>CLI: Usage data
    CLI-->>Dev: Display quota info
```

Sources: [docs/getting-started/basic-usage.md:9-17](), [docs/getting-started/installation.md:105-136](), [CONTRIBUTING.md:252-265]()

---

## Configuration Files

### .env File Pattern

Create a `.env` file in your project root:

```bash
# Memori Configuration
MEMORI_API_KEY=your-api-key-here

# LLM Provider Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...

# Database Configuration
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/memori

# Optional Settings
MEMORI_TEST_MODE=0
MEMORI_REQUEST_TIMEOUT=10
```

**Loading .env Files**:

Using `python-dotenv`:
```python
from dotenv import load_dotenv
load_dotenv()  # Load before importing Memori
```

Sources: [docs/troubleshooting.md:200-214](), [docs/getting-started/installation.md:115-121]()

---

## Development Environment Setup

For contributors and developers working on the Memori SDK itself.

### Development Dependencies

```bash
# Install uv (fast Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and setup
git clone https://github.com/MemoriLabs/Memori.git
cd Memori
uv sync

# Install pre-commit hooks
uv run pre-commit install
```

Sources: [CONTRIBUTING.md:18-36]()

### Docker Development Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# OPENAI_API_KEY=...
# ANTHROPIC_API_KEY=...
# GOOGLE_API_KEY=...

# Start development environment
make dev-up

# Enter development container
make dev-shell
```

The Docker environment includes:
- PostgreSQL (port 5432)
- MySQL (port 3307)
- MongoDB (port 27017)
- Mongo Express UI (port 8081)
- OceanBase (port 2882)
- Oracle (port 1521)

Sources: [CONTRIBUTING.md:38-56](), [docker-compose.yml:1-144]()

### Development Environment Variables

```bash
# Docker-managed database URLs
DATABASE_URL=postgresql://memori:memori@postgres:5432/memori_test
MONGODB_URL=mongodb://memori:memori@mongodb:27017/memori_test?authSource=admin
MYSQL_DATABASE_URL=mysql+pymysql://memori:memori@mysql:3306/memori_test
OCEANBASE_DATABASE_URL=mysql+oceanbase://root:@oceanbase:2881/memori_test?charset=utf8mb4
ORACLE_DATABASE_URL=oracle+oracledb://system:memori@oracle:1521/?service_name=FREEPDB1

# Google credentials for integration tests
GOOGLE_APPLICATION_CREDENTIALS=/app/google-credentials.json
```

Sources: [docker-compose.yml:14-23]()

---

## Troubleshooting

### Model Download Failures

**Symptoms**: Setup command fails or hangs

**Solutions**:
1. Check internet connection
2. Verify firewall allows access to huggingface.co
3. Check disk space (requires ~500MB free)
4. Retry with verbose output: `python -m memori setup --verbose`

Sources: [docs/troubleshooting.md:525-543]()

### Environment Variable Not Recognized

**Symptoms**: API keys not found, configuration values are None

**Solutions**:
1. Verify variable is exported:
   ```bash
   echo $MEMORI_API_KEY
   ```

2. Ensure variables are set before importing Memori:
   ```python
   import os
   os.environ["MEMORI_API_KEY"] = "..."
   from memori import Memori  # Import after setting
   ```

3. Check .env file is in correct location and loaded:
   ```python
   from dotenv import load_dotenv
   load_dotenv()  # Must be called before imports
   ```

Sources: [docs/troubleshooting.md:184-220]()

### Quota Exceeded Errors

**Error**: `QuotaExceededError: your IP address is over quota`

**Solutions**:
1. Sign up for API key:
   ```bash
   python -m memori sign-up your-email@example.com
   ```

2. Set the key:
   ```bash
   export MEMORI_API_KEY="your-key"
   ```

3. Verify quota:
   ```bash
   python -m memori quota
   ```

Sources: [docs/troubleshooting.md:374-399]()

---

## Environment Configuration Reference

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `MEMORI_API_KEY` | Advanced Augmentation API authentication | No | IP-based rate limiting |
| `OPENAI_API_KEY` | OpenAI API authentication | For OpenAI | None |
| `ANTHROPIC_API_KEY` | Anthropic API authentication | For Anthropic | None |
| `GOOGLE_API_KEY` | Google Gemini API authentication | For Google | None |
| `MEMORI_TEST_MODE` | Route to staging API | No | `0` (production) |
| `MEMORI_ENTERPRISE` | Enable enterprise features | No | `0` (standard) |
| `MEMORI_REQUEST_TIMEOUT` | API request timeout (seconds) | No | `5` |
| `MEMORI_COCKROACHDB_CONNECTION_STRING` | CockroachDB connection string | No | None |

Sources: [docs/troubleshooting.md:186-220](), [docs/getting-started/installation.md:105-136](), [docs/troubleshooting.md:592-601]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document covers development practices for contributing to the Memori Python SDK codebase. It includes environment setup, testing infrastructure, CI/CD pipeline details, and code quality standards.

For information about using Memori in your applications, see [Getting Started](#2). For information about CLI tools and database management, see [CLI and Tools](#8).

---

## Development Environment Setup

### Prerequisites

The following tools are required for local development:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ (3.12 recommended) | Runtime environment |
| [uv](https://github.com/astral-sh/uv) | Latest | Fast package installer and manager |
| Docker | Latest | Integration test services |
| Docker Compose | Latest | Multi-container orchestration |
| Make | Latest | Build automation |

**Sources:** [CONTRIBUTING.md:11-16]()

### Project Structure

```
memori/
├── memori/                 # SDK source code
│   ├── __init__.py        # Memori class, public API
│   ├── llm/               # LLM provider integrations
│   ├── memory/            # Memory system, augmentation
│   ├── storage/           # Storage adapters
│   ├── api/               # Advanced Augmentation API client
│   └── py.typed           # PEP 561 type hint marker
├── tests/                 # Test suite
│   ├── build/             # Database initialization scripts
│   ├── llm/               # LLM provider tests
│   ├── memory/            # Memory system tests
│   └── storage/           # Storage adapter tests
├── conftest.py            # Pytest fixtures
├── pyproject.toml         # Project metadata, dependencies
├── uv.lock                # Locked dependency versions
└── CHANGELOG.md           # Version history
```

**Sources:** [CONTRIBUTING.md:156-175]()

### Local Development Setup

#### Development Environment Setup Flow

```mermaid
graph TD
    START["Developer Machine"] --> UV["Install uv<br/>curl -LsSf https://astral.sh/uv/install.sh | sh"]
    UV --> CLONE["Clone Repository<br/>git clone https://github.com/MemoriLabs/python-sdk.git"]
    CLONE --> SYNC["Install Dependencies<br/>uv sync"]
    SYNC --> PRECOMMIT["Install Pre-commit Hooks<br/>uv run pre-commit install"]
    PRECOMMIT --> TEST["Run Unit Tests<br/>uv run pytest"]
    TEST --> READY["Development Ready"]
    
    READY --> FORMAT["Format Code<br/>uv run ruff format ."]
    READY --> LINT["Lint Code<br/>uv run ruff check ."]
    READY --> SECURITY["Security Scan<br/>uv run bandit -r memori -ll -ii"]
```

**Sources:** [CONTRIBUTING.md:18-36]()

#### Installation Commands

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/MemoriLabs/python-sdk.git
cd python-sdk

# Install all dependencies
uv sync

# Install pre-commit hooks for automatic formatting
uv run pre-commit install

# Verify installation with unit tests
uv run pytest
```

The `uv sync` command reads [pyproject.toml:1-100]() and [uv.lock:1-100]() to install all dependencies, including development dependencies defined in `[dependency-groups]`.

**Sources:** [CONTRIBUTING.md:20-36]()

### Docker Development Environment

#### Docker Environment Architecture

```mermaid
graph TB
    DEV["Developer"] --> MAKEFILE["Makefile Commands"]
    
    MAKEFILE --> DEVUP["make dev-up"]
    MAKEFILE --> DEVSHELL["make dev-shell"]
    MAKEFILE --> DEVDOWN["make dev-down"]
    
    subgraph "Docker Compose Services"
        PYTHON["memori-dev Container<br/>Python 3.12 + uv"]
        POSTGRES["PostgreSQL<br/>Port 5432"]
        MYSQL["MySQL<br/>Port 3306"]
        MONGO["MongoDB<br/>Port 27017"]
        MONGOEX["Mongo Express<br/>Port 8081<br/>Web UI"]
    end
    
    DEVUP --> PYTHON
    DEVUP --> POSTGRES
    DEVUP --> MYSQL
    DEVUP --> MONGO
    DEVUP --> MONGOEX
    
    DEVSHELL --> PYTHON
    
    PYTHON --> INITMAKE["Initialize Schemas<br/>make init-postgres<br/>make init-mysql<br/>make init-mongodb<br/>make init-sqlite"]
    
    PYTHON --> TESTMAKE["Run Tests<br/>make test<br/>make run-integration"]
```

**Sources:** [CONTRIBUTING.md:38-109]()

#### Docker Setup Commands

```bash
# Copy environment file template
cp .env.example .env

# Edit .env and add API keys (required for integration tests)
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-ant-...
# GOOGLE_API_KEY=...

# Start all services
make dev-up

# Enter development container shell
make dev-shell

# Inside container: initialize database schemas
make init-postgres
make init-mysql
make init-mongodb
make init-sqlite

# Run unit tests
make test

# Run specific integration test
make run-integration FILE=tests/llm/clients/oss/openai/async.py

# Stop all services
make dev-down

# Clean everything (containers, volumes, cache)
make clean
```

**Sources:** [CONTRIBUTING.md:40-109]()

---

## Testing Infrastructure

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        BUILD["tests/build/<br/>DB init scripts"]
        MEMORY["tests/memory/<br/>Memory system tests"]
        STORAGE["tests/storage/<br/>Storage adapter tests"]
        INTEGRATION["tests/integration/<br/>Integration tests"]
        PROVIDERS["tests/integration/providers/<br/>LLM provider tests"]
    end
    
    TESTS --> BUILD
    TESTS --> MEMORY
    TESTS --> STORAGE
    TESTS --> INTEGRATION
    INTEGRATION --> PROVIDERS
    
    subgraph "Test Execution"
        PYTEST["pytest<br/>pytest-mock<br/>pytest-asyncio"]
        CONFTEST["conftest.py<br/>Shared fixtures"]
        PRECOMMIT[".pre-commit-config.yaml<br/>pytest hook"]
    end
    
    TESTS --> CONFTEST
    CONFTEST --> PYTEST
    PRECOMMIT --> PYTEST
    
    subgraph "Unit Test Examples"
        MODELSTEST["test_models.py<br/>AugmentationPayload tests"]
        CONNTEST["test_connection.py<br/>connection_context tests"]
        AUGTEST["test_advanced_augmentation.py<br/>AdvancedAugmentation tests"]
    end
    
    MEMORY --> MODELSTEST
    MEMORY --> AUGTEST
    STORAGE --> CONNTEST
    
    subgraph "Integration Test Examples"
        OPENAITEST["test_openai.py<br/>OpenAI client tests"]
        ANTHROPICTEST["test_anthropic.py<br/>Anthropic client tests"]
        AATEST["test_aa_payload.py<br/>AA API integration"]
    end
    
    PROVIDERS --> OPENAITEST
    PROVIDERS --> ANTHROPICTEST
    INTEGRATION --> AATEST
    
    subgraph "Coverage Reports"
        HTMLCOV["htmlcov/index.html"]
        COVERAGEXML["coverage.xml"]
        CODECOV["Codecov upload"]
    end
    
    PYTEST --> HTMLCOV
    PYTEST --> COVERAGEXML
    PYTEST --> CODECOV
```

**Sources:** [CONTRIBUTING.md:112-154](), [CONTRIBUTING.md:156-175](), [tests/integration/providers/test_anthropic.py:1-577](), [tests/memory/augmentation/test_models.py:1-232](), [tests/storage/test_connection.py:1-106]()

### Unit Tests

Unit tests use `pytest-mock` for mocking external dependencies and run without network or database access. Test files follow the `test_*.py` naming convention.

**Test Organization:**

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `tests/memory/augmentation/` | Memory system tests | `test_models.py`, `test_advanced_augmentation.py` |
| `tests/storage/` | Storage adapter tests | `test_connection.py` |
| `tests/llm/` | LLM provider unit tests | Provider-specific mocks |

**Key Test Utilities:**

- `conftest.py` - Shared fixtures (e.g., `memori_instance`, database connections)
- `pytest.mark.asyncio` - Async test marker for coroutines
- `@pytest.fixture` - Reusable test fixtures

**Running Unit Tests:**

```bash
# Local development - run all unit tests
uv run pytest

# Docker environment
make test

# Run with coverage reporting
uv run pytest --cov=memori

# Run specific test file
uv run pytest tests/memory/augmentation/test_models.py

# Run specific test function
uv run pytest tests/storage/test_connection.py::test_connection_context_success

# View HTML coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

**Pre-commit Hook:** Unit tests automatically run before each commit via `.pre-commit-config.yaml`:

```yaml
- id: pytest
  name: pytest
  entry: uv run pytest --ignore=tests/benchmarks --ignore=tests/integration
  language: system
  pass_filenames: false
  always_run: true
```

**Sources:** [CONTRIBUTING.md:115-123](), [CONTRIBUTING.md:143-154](), [.pre-commit-config.yaml:27-32](), [tests/memory/augmentation/test_models.py:1-232](), [tests/storage/test_connection.py:1-106]()

### Integration Tests

Integration tests validate real LLM provider APIs and database connections. Tests are marked with `@pytest.mark.integration` and located in `tests/integration/`.

**Directory Structure:**

```
tests/integration/
├── __init__.py
├── conftest.py                    # Integration test fixtures
├── providers/                     # LLM provider tests
│   ├── __init__.py
│   ├── test_openai.py            # OpenAI integration tests
│   ├── test_anthropic.py         # Anthropic integration tests
│   ├── test_google.py            # Google Gemini integration tests
│   ├── test_xai.py               # xAI Grok integration tests
│   └── test_bedrock.py           # AWS Bedrock integration tests
└── test_aa_payload.py            # Advanced Augmentation API tests
```

**Test Class Structure Example:**

From [tests/integration/providers/test_anthropic.py:1-577]():

```python
class TestClientRegistration:
    @requires_anthropic
    @pytest.mark.integration
    def test_sync_client_registration_marks_installed(
        self, memori_instance, anthropic_api_key
    ):
        client = Anthropic(api_key=anthropic_api_key)
        memori_instance.llm.register(client)
        assert hasattr(client, "_memori_installed")

class TestSyncMessages:
    @requires_anthropic
    @pytest.mark.integration
    def test_sync_message_returns_response(self, registered_anthropic_client):
        response = registered_anthropic_client.messages.create(...)
```

**Required Environment Variables:**

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI API access | OpenAI tests |
| `ANTHROPIC_API_KEY` | Anthropic API access | Anthropic tests |
| `GOOGLE_API_KEY` | Google Gemini API access | Google tests |
| `XAI_API_KEY` | xAI Grok API access | xAI tests |
| `AWS_ACCESS_KEY_ID` | AWS credentials | Bedrock tests |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials | Bedrock tests |
| `MEMORI_TEST_MODE` | Use staging API | Set to `"1"` |

**Database Services Required:**

- PostgreSQL (port 5432)
- MySQL (port 3306)
- MongoDB (port 27017)
- SQLite (file-based)

**Running Integration Tests:**

```bash
# Initialize database schemas first
make init-postgres
make init-mysql
make init-mongodb
make init-sqlite

# Run all integration tests (requires all API keys)
make run-integration

# Run specific provider tests
make run-integration-provider P=openai
make run-integration-provider P=anthropic
make run-integration-provider P=google

# Run specific test file directly
MEMORI_TEST_MODE=1 uv run pytest tests/integration/providers/test_anthropic.py -v -m integration

# Run specific test class
uv run pytest tests/integration/providers/test_anthropic.py::TestSyncMessages -v
```

**Integration Test Workflow:** Tests use the `requires_*` decorators (defined in `tests/integration/conftest.py`) to skip tests when API keys are not available.

**Sources:** [CONTRIBUTING.md:125-141](), [tests/integration/providers/test_anthropic.py:1-577](), [tests/integration/__init__.py:1-2](), [tests/integration/providers/__init__.py:1-2](), [Makefile:59-65](), [.github/workflows/integration.yml:1-119]()

### Test Coverage Requirements

Coverage reports are generated automatically and include:

| Report Type | Location | Purpose |
|-------------|----------|---------|
| Terminal | stdout | Quick summary |
| HTML | `htmlcov/` | Detailed line-by-line coverage |
| XML | `coverage.xml` | CI integration (Codecov) |

**Coverage Configuration:** Coverage settings are defined in [pyproject.toml:1-100]() with source paths and omit patterns.

**Sources:** [CONTRIBUTING.md:143-154]()

---

## CI/CD Pipeline

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    TRIGGER["Git Push/PR/Release<br/>branches: main"] --> WORKFLOWS["GitHub Actions Workflows"]
    
    subgraph ".github/workflows/integration.yml"
        INTJOB["integration-tests Job<br/>ubuntu-latest"]
        AAUNIT["AA Payload Unit Tests<br/>test_aa_payload_unit.py"]
        AAINT["AA Integration Tests<br/>test_aa_payload.py"]
        OPENAI["OpenAI Integration<br/>test_openai.py"]
        ANTHROPIC["Anthropic Integration<br/>test_anthropic.py"]
        GOOGLE["Google Integration<br/>test_google.py"]
        XAI["xAI Integration<br/>test_xai.py"]
        BEDROCK["Bedrock Integration<br/>test_bedrock.py"]
    end
    
    subgraph ".github/workflows/publish.yml"
        PUBJOB["deploy Job<br/>ubuntu-latest"]
        BUILD1["Build memori package<br/>python -m build"]
        BUILD2["Build memorisdk package<br/>python -m build"]
        VERIFY["twine check dist/*"]
        PYPI1["Publish memori to PyPI<br/>PYPI_API_TOKEN"]
        PYPI2["Publish memorisdk to PyPI<br/>PYPI_SDK_API_TOKEN"]
    end
    
    WORKFLOWS --> INTJOB
    
    INTJOB --> AAUNIT
    AAUNIT --> AAINT
    AAINT --> OPENAI
    OPENAI --> ANTHROPIC
    ANTHROPIC --> GOOGLE
    GOOGLE --> XAI
    XAI --> BEDROCK
    
    BEDROCK --> INTSUCCESS["Integration Tests Pass"]
    
    TRIGGER --> RELEASE["on: release"]
    RELEASE --> PUBJOB
    
    PUBJOB --> BUILD1
    BUILD1 --> VERIFY
    VERIFY --> PYPI1
    PYPI1 --> BUILD2
    BUILD2 --> PYPI2
    
    INTSUCCESS -.required by.-> PUBJOB
```

**Sources:** [.github/workflows/integration.yml:1-119](), [.github/workflows/publish.yml:1-79]()

### Integration Test Workflow

The `integration.yml` workflow runs integration tests against real LLM provider APIs and validates the Advanced Augmentation API integration.

**Workflow Trigger Events:**

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  release:
    types: [published]
  workflow_dispatch:
  workflow_call:  # Called by publish.yml
```

**Environment Configuration:**

```yaml
env:
  MEMORI_TEST_MODE: "1"           # Use staging API
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
  XAI_API_KEY: ${{ secrets.XAI_API_KEY }}
  AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
  AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
  AWS_REGION: us-east-1
```

**Test Execution Steps:**

1. **AA Payload Unit Tests** (no API keys needed)
   ```bash
   uv run pytest tests/memory/augmentation/test_aa_payload_unit.py -v --tb=short
   ```

2. **AA Integration Tests** (staging API)
   ```bash
   uv run pytest tests/integration/test_aa_payload.py -v -m integration --tb=short
   ```

3. **Provider-specific Integration Tests** (conditional on API keys)
   - OpenAI: `tests/integration/providers/test_openai.py`
   - Anthropic: `tests/integration/providers/test_anthropic.py`
   - Google: `tests/integration/providers/test_google.py`
   - xAI: `tests/integration/providers/test_xai.py`
   - Bedrock: `tests/integration/providers/test_bedrock.py`

**Key Features:**
- Tests are skipped on forks (no secrets available)
- Each provider test runs conditionally based on API key presence
- Summary report shows which tests were executed
- 30-minute timeout to prevent hanging tests

**Sources:** [.github/workflows/integration.yml:1-119]()

### Publish Workflow

The `publish.yml` workflow builds and publishes packages to PyPI on release events.

**Workflow Steps:**

1. **Run Integration Tests First**
   ```yaml
   integration-tests:
     uses: ./.github/workflows/integration.yml
   ```
   All integration tests must pass before deployment proceeds.

2. **Build and Publish `memori` Package**
   ```bash
   python -m build --outdir dist/memori
   twine check dist/memori/*
   # Publish to PyPI with PYPI_API_TOKEN
   ```

3. **Build and Publish `memorisdk` Package**
   ```python
   # Update pyproject.toml: config['project']['name'] = 'memorisdk'
   python -m build --outdir dist/memorisdk
   twine check dist/memorisdk/*
   # Publish to PyPI with PYPI_SDK_API_TOKEN
   ```

**Package Publishing:**

Two packages are published from the same codebase:
- `memori` - Primary package name
- `memorisdk` - Alternative package name for backward compatibility

Both packages are built from the same source with only the package name modified in `pyproject.toml`.

**Required Secrets:**

| Secret | Purpose |
|--------|---------|
| `PYPI_API_TOKEN` | Deploy `memori` package |
| `PYPI_SDK_API_TOKEN` | Deploy `memorisdk` package |
| LLM API keys | Integration test execution |

**Sources:** [.github/workflows/publish.yml:1-79]()

### CI/CD Workflow File Structure

| Workflow File | Purpose | Triggers |
|---------------|---------|----------|
| `.github/workflows/integration.yml` | Integration tests | push, PR, release, manual, workflow_call |
| `.github/workflows/publish.yml` | PyPI deployment | release, manual |

---

## Code Quality and Security

### Code Quality Tools

```mermaid
graph LR
    DEV["Developer"] --> PRECOMMIT["Pre-commit Hooks<br/>Automatic"]
    DEV --> MANUAL["Manual Commands"]
    
    subgraph "Ruff - Linting & Formatting"
        RUFFLINT["ruff check .<br/>Enforce style rules"]
        RUFFFORMAT["ruff format .<br/>Auto-format code"]
    end
    
    subgraph "Security Scanning"
        BANDIT["bandit -r memori -ll -ii<br/>Code security issues"]
        PIPAUDIT["pip-audit --require-hashes<br/>Dependency vulnerabilities"]
    end
    
    subgraph "Type Checking"
        TY["uvx ty check<br/>Static type analysis"]
    end
    
    PRECOMMIT --> RUFFLINT
    PRECOMMIT --> RUFFFORMAT
    
    MANUAL --> RUFFLINT
    MANUAL --> RUFFFORMAT
    MANUAL --> BANDIT
    MANUAL --> PIPAUDIT
    MANUAL --> TY
    
    RUFFLINT --> CONFIG["pyproject.toml<br/>[tool.ruff]<br/>Line length: 88<br/>Target: py310"]
    RUFFFORMAT --> CONFIG
```

**Sources:** [CONTRIBUTING.md:177-207](), [.github/workflows/ci.yml:10-66]()

### Ruff Configuration

Ruff is used for both linting and formatting. Configuration is defined in `pyproject.toml` under `[tool.ruff]`.

**Key Configuration Settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| Line length | 88 characters | Black-compatible formatting |
| Target version | Python 3.10+ | Use modern Python syntax |
| Select rules | E, F, W, I | Error, PEP 8, warnings, imports |
| Ignore rules | Project-specific | Documented exceptions |

**Running Ruff:**

```bash
# Format code (auto-fix)
uv run ruff format .     # or: make format

# Check linting (without fixing)
uv run ruff check .      # or: make lint

# Auto-fix linting issues
uv run ruff check --fix .

# Format check only (CI mode)
uv run ruff format --check .
```

**Integration Points:**

- **Pre-commit**: Runs `ruff-check --fix` and `ruff-format` on staged files
- **CI**: Validates with `ruff check .` and `ruff format --check .`
- **IDE**: Configure IDE to use Ruff for formatting and linting

**Common Ruff Commands:**

```bash
# Show all configuration
uv run ruff check --show-settings

# Check specific file
uv run ruff check memori/storage/_connection.py

# Format specific file
uv run ruff format memori/storage/_connection.py

# List all rules
uv run ruff linter
```

**Sources:** [CONTRIBUTING.md:179-194](), [.pre-commit-config.yaml:10-15]()

### Security Scanning

#### Bandit - Security Scanning

Bandit scans Python source code for common security issues using the `bandit` tool.

**Configuration:**

| Flag | Value | Purpose |
|------|-------|---------|
| `-r` | `memori` | Recursively scan memori directory |
| `-ll` | Low severity+ | Report low severity and above |
| `-ii` | Ignore low confidence | Skip issues with low confidence |

**Excluded Patterns:**
- `tests/` directory (development code, not production)
- `# nosec` comments (documented security exceptions)

**Common Issues Detected:**
- SQL injection vulnerabilities
- Hardcoded passwords or secrets
- Unsafe YAML loading
- Shell injection risks
- Weak cryptographic functions

**Command:**
```bash
uv run bandit -r memori -ll -ii

# Or in Docker:
make security
```

**Example Output:**
```
Run started:2024-01-01 12:00:00.000000

Test results:
>> Issue: [B108:hardcoded_tmp_directory] Probable insecure usage of temp file/directory.
   Severity: Medium   Confidence: Medium
   Location: memori/example.py:42
```

**Sources:** [CONTRIBUTING.md:191-194](), [Makefile:70-72]()

#### pip-audit - Dependency Vulnerability Scanning

`pip-audit` checks installed dependencies for known security vulnerabilities using the OSV database.

**Configuration:**

| Flag | Purpose |
|------|---------|
| `--require-hashes` | Verify package integrity with hashes |
| `--disable-pip` | Skip pip itself (system package) |
| `\|\| true` | Continue on vulnerabilities (informational) |

**Vulnerability Database:**
- PyPI Advisory Database
- OSV (Open Source Vulnerabilities)
- GitHub Security Advisories

**Command:**
```bash
uv run pip-audit --require-hashes --disable-pip || true

# Or in Docker:
make security
```

**Example Output:**
```
Found 2 vulnerabilities in 1 package
Name     Version  ID              Fix Versions
-------- -------- --------------- ------------
requests 2.28.0   PYSEC-2023-74  >=2.31.0
```

**Note:** The command uses `|| true` to prevent CI failures on advisory findings. Security vulnerabilities should be reviewed and addressed, but may not block immediate deployment if they don't affect Memori's usage.

**Sources:** [CONTRIBUTING.md:193](), [Makefile:70-72]()

### Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit. Configuration is defined in `.pre-commit-config.yaml`.

**Hook Configuration:**

```yaml
repos:
- repo: https://github.com/pre-commit/pre-commit-hooks
  rev: v4.5.0
  hooks:
  - id: check-yaml           # Validate YAML syntax
  - id: end-of-file-fixer    # Ensure files end with newline
  - id: trailing-whitespace  # Remove trailing whitespace
  - id: debug-statements     # Check for debug statements

- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.14.8
  hooks:
  - id: ruff-check          # Lint with Ruff
    args: [--fix]           # Auto-fix issues
  - id: ruff-format         # Format with Ruff

- repo: local
  hooks:
  - id: pytest              # Run unit tests
    name: pytest
    entry: uv run pytest --ignore=tests/benchmarks --ignore=tests/integration
    language: system
    pass_filenames: false
    always_run: true
```

**Setup and Usage:**

```bash
# One-time installation
uv run pre-commit install

# Run manually on all files
uv run pre-commit run --all-files

# Run specific hook
uv run pre-commit run ruff-check
uv run pre-commit run pytest

# Skip hooks for a commit (use sparingly)
git commit --no-verify -m "message"
```

**Hook Execution Order:**
1. `check-yaml` - Validate YAML files
2. `end-of-file-fixer` - Fix file endings
3. `trailing-whitespace` - Clean whitespace
4. `debug-statements` - Check for debug code
5. `ruff-check` - Lint and auto-fix code
6. `ruff-format` - Format code
7. `pytest` - Run unit tests (excludes benchmarks and integration tests)

If any hook fails, the commit is aborted and issues must be fixed before retrying.

**Sources:** [CONTRIBUTING.md:196-206](), [.pre-commit-config.yaml:1-33]()

### Code Standards

| Standard | Requirement | Details |
|----------|-------------|---------|
| Style | PEP 8 | Python style guide |
| Line Length | 88 characters | Black-compatible |
| Python Version | 3.10+ syntax | Modern type hints required |
| Type Hints | Required | All public APIs must be typed |
| Comments | Minimal | Code should be self-documenting |
| Complexity | Low | KISS principle, avoid over-engineering |

**Key Principles:**
- **KISS (Keep It Simple, Stupid)** - Prefer simple solutions
- **YAGNI (You Aren't Gonna Need It)** - Don't add unused features
- **Self-documenting code** - Clear names over comments
- **Type safety** - Use Python 3.10+ type hints

**Sources:** [CONTRIBUTING.md:208-215]()

---

## Pull Request Guidelines

### PR Workflow

```mermaid
graph TD
    FORK["Fork Repository"] --> BRANCH["Create Feature Branch<br/>from main"]
    BRANCH --> DEVELOP["Write Code + Tests"]
    DEVELOP --> LOCAL["Run Local Checks<br/>pytest, ruff, bandit"]
    LOCAL --> COMMIT["Atomic Commits<br/>Clear messages"]
    COMMIT --> CHANGELOG["Update CHANGELOG.md<br/>Under 'Unreleased'"]
    CHANGELOG --> DOCS["Update Documentation<br/>if needed"]
    DOCS --> PR["Create Pull Request"]
    PR --> CI["CI Pipeline Runs<br/>lint, security, type-check, test"]
    CI --> REVIEW["Code Review"]
    REVIEW --> CHANGES["Address Feedback"]
    CHANGES --> CI
    REVIEW --> MERGE["Merge to main"]
```

**Sources:** [CONTRIBUTING.md:217-224]()

### PR Checklist

1. **Fork and Branch**
   - Fork the repository
   - Create feature branch from `main`
   - Use descriptive branch name

2. **Write Tests**
   - Add unit tests for new functionality
   - Add integration tests if needed
   - Ensure existing tests still pass

3. **Pass All Checks**
   - Tests: `uv run pytest`
   - Linting: `uv run ruff check .`
   - Formatting: `uv run ruff format .`
   - Security: `uv run bandit -r memori -ll -ii`

4. **Update Documentation**
   - Update README if adding features
   - Update docstrings for public APIs
   - Add examples if helpful

5. **Update Changelog**
   - Add entry to [CHANGELOG.md:1-100]() under "Unreleased"
   - Follow existing format and conventions

6. **Atomic Commits**
   - Keep commits focused on single changes
   - Write clear, descriptive commit messages
   - Follow conventional commit format if possible

**Sources:** [CONTRIBUTING.md:217-224]()

---

## Supported Integrations

### Integration Compatibility Matrix

| Category | Integration | Status | Notes |
|----------|-------------|--------|-------|
| **LLM Providers** | OpenAI | ✓ | sync/async, streaming |
| | Anthropic Claude | ✓ | sync/async, streaming |
| | Google Gemini | ✓ | sync/async, streaming |
| | AWS Bedrock | ✓ | Multiple models |
| | xAI Grok | ✓ | Latest API |
| **Frameworks** | LangChain | ✓ | Chains & agents |
| | Pydantic AI | ✓ | Type-safe agents |
| **Databases** | PostgreSQL | ✓ | psycopg2, psycopg3 |
| | MySQL / MariaDB | ✓ | pymysql |
| | MongoDB | ✓ | pymongo |
| | Oracle | ✓ | cx_Oracle, python-oracledb |
| | SQLite | ✓ | stdlib |
| | CockroachDB | ✓ | PostgreSQL-compatible |
| | Neon, Supabase | ✓ | PostgreSQL-compatible |
| **ORMs** | Django ORM | ✓ | Native support |
| | SQLAlchemy | ✓ | ORM layer |
| | DB-API 2.0 | ✓ | Direct driver |

**Sources:** [CONTRIBUTING.md:226-248]()

### Adding New Integrations

To add support for a new LLM provider, database, or framework:

1. **Create adapter module** in appropriate directory:
   - LLM: `memori/llm/`
   - Storage: `memori/storage/`
   - Framework: Root integration in `memori/`

2. **Implement required interface**:
   - LLM providers: Wrapper around client that intercepts calls
   - Storage: Adapter implementing storage interface
   - Framework: Hook into framework's callback system

3. **Add tests**:
   - Unit tests with mocks
   - Integration tests with real service

4. **Update documentation**:
   - Add to appropriate integration guide section
   - Include example usage
   - Update compatibility matrix

---

## Development Notes

### Package Structure

- **Docker files** (Dockerfile, docker-compose.yml, Makefile) are for development only
- **NOT included** in PyPI package distribution
- **Runtime dependencies** are minimal and self-contained
- **Development dependencies** are in `[dependency-groups]` in [pyproject.toml:1-100]()

**Sources:** [CONTRIBUTING.md:266-271]()

### Environment Variables

Development environment requires the following variables in `.env`:

```bash
# LLM API Keys (for integration tests)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...

# Memori Advanced Augmentation (optional)
MEMORI_API_KEY=...
MEMORI_ENTERPRISE=...

# Database connection strings (auto-configured in Docker)
POSTGRES_URL=postgresql://...
MYSQL_URL=mysql://...
MONGODB_URL=mongodb://...
```

Copy from `.env.example` to get started.

**Sources:** [CONTRIBUTING.md:42-45]()

### Makefile Commands

The `Makefile` provides convenient commands for Docker-based development workflows.

**Development Environment Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make dev-up` | `docker compose up -d --build` | Start all services (dev, postgres, mysql, mongodb) |
| `make dev-down` | `docker compose down` | Stop all services |
| `make dev-shell` | `docker compose exec dev /bin/bash` | Enter development container shell |
| `make dev-build` | `docker compose build --no-cache` | Rebuild container from scratch |
| `make dev-clean` | `docker compose down -v` | Remove containers, volumes, and images |

**Database Initialization Commands:**

| Target | Script Executed | Purpose |
|--------|----------------|---------|
| `make init-postgres` | `tests/build/postgresql.py` | Create PostgreSQL schema |
| `make init-mysql` | `tests/build/mysql.py` | Create MySQL schema |
| `make init-mongodb` | `tests/build/mongodb.py` | Create MongoDB collections |
| `make init-sqlite` | `tests/build/sqlite.py` | Create SQLite schema |
| `make init-oceanbase` | `tests/build/oceanbase.py` | Create OceanBase schema |
| `make init-oracle` | `tests/build/oracle.py` | Create Oracle schema |

**Testing Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make test` | `docker compose exec dev pytest` | Run unit tests in container |
| `make run-unit` | `uv run pytest tests/` (excludes integration) | Run unit tests locally |
| `make run-integration` | `MEMORI_TEST_MODE=1 uv run pytest tests/integration/` | Run all integration tests |
| `make run-integration-provider` | `uv run pytest tests/integration/providers/test_$(P).py` | Run specific provider tests |

**Code Quality Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make format` | `uv run ruff format .` | Format code with Ruff |
| `make lint` | `uv run ruff check .` | Check linting rules |
| `make security` | `uv run bandit`, `uv run pip-audit` | Run security scans |

**Cleanup Commands:**

| Target | Effect | Purpose |
|--------|--------|---------|
| `make clean` | Remove containers + volumes + cache | Full cleanup |
| `make dev-clean` | Remove containers + volumes + prune build cache | Complete teardown |

**Example Workflows:**

```bash
# Initial setup
make dev-up
make dev-shell
make init-postgres
make test

# Daily development
make format
make lint
make test

# Integration testing
make init-mysql
make run-integration-provider P=openai

# Cleanup
make dev-down
make clean
```

**Sources:** [CONTRIBUTING.md:78-109](), [Makefile:1-82]()

---

**Sources:** [CONTRIBUTING.md:1-272](), [.github/workflows/ci.yml:1-95]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document provides technical guidelines for contributing to the Memori Python SDK, including development environment setup, testing procedures, code quality standards, and pull request workflows.

For information about using the CLI tools for database management and API key setup, see [CLI and Tools](#8). For details on the CI/CD pipeline that validates contributions, see [CI/CD Pipeline](#9.4).

**Sources:** [CONTRIBUTING.md:1-273]()

## Overview

The Memori SDK accepts contributions through GitHub pull requests. All contributions must pass automated checks including unit tests, integration tests, linting, type checking, and security scans before merge. The project uses `uv` for dependency management and Docker for integration testing environments.

**Sources:** [CONTRIBUTING.md:3-16]()

## Development Environment Setup

### Prerequisites

The development environment requires:

| Tool | Purpose | Version |
|------|---------|---------|
| Python | Runtime environment | 3.10+ (3.12 recommended) |
| `uv` | Fast dependency management | Latest from astral.sh |
| Docker & Docker Compose | Integration test databases | Latest stable |
| Make | Build automation | Standard system version |

**Sources:** [CONTRIBUTING.md:11-16]()

### Local Development Setup

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/MemoriLabs/Memori.git
cd Memori

# Install dependencies and sync lock file
uv sync

# Install pre-commit hooks
uv run pre-commit install

# Run unit tests
uv run pytest
```

The `uv sync` command installs all dependencies from `pyproject.toml` and creates/updates `uv.lock` with pinned versions.

**Sources:** [CONTRIBUTING.md:18-36]()

### Docker Development Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with required API keys:
# - OPENAI_API_KEY (for integration tests)
# - ANTHROPIC_API_KEY (for integration tests)
# - GOOGLE_API_KEY (for integration tests)

# Start development environment
make dev-up

# Enter development container
make dev-shell
```

The `make dev-up` command initializes:
- Python 3.12 Docker container
- PostgreSQL database (port 5432)
- MySQL database (port 3306)
- MongoDB database (port 27017)
- Mongo Express web UI (port 8081)

**Sources:** [CONTRIBUTING.md:38-56]()

## Development Commands

### Development Workflow Diagram

```mermaid
graph TB
    subgraph "Local Development"
        LocalTest["uv run pytest"]
        LocalFormat["uv run ruff format ."]
        LocalLint["uv run ruff check ."]
        LocalCoverage["uv run pytest --cov=memori"]
        LocalSecurity["uv run bandit -r memori -ll -ii<br/>uv run pip-audit"]
    end
    
    subgraph "Docker Development"
        DevShell["make dev-shell"]
        DockerTest["make test"]
        InitDB["make init-postgres<br/>make init-mysql<br/>make init-mongodb<br/>make init-sqlite"]
        RunIntegration["make run-integration FILE=path/to/test.py"]
        DockerFormat["make format"]
        DockerLint["make lint"]
        DockerSecurity["make security"]
    end
    
    subgraph "Container Management"
        DevUp["make dev-up"]
        DevDown["make dev-down"]
        Clean["make clean"]
    end
    
    Developer --> LocalTest
    Developer --> LocalFormat
    Developer --> LocalLint
    Developer --> LocalCoverage
    Developer --> LocalSecurity
    
    Developer --> DevUp
    DevUp --> DevShell
    DevShell --> DockerTest
    DevShell --> InitDB
    DevShell --> RunIntegration
    DevShell --> DockerFormat
    DevShell --> DockerLint
    DevShell --> DockerSecurity
    
    Developer --> DevDown
    Developer --> Clean
```

**Sources:** [CONTRIBUTING.md:57-110]()

### Command Reference

#### Testing Commands

| Command | Environment | Purpose |
|---------|-------------|---------|
| `uv run pytest` | Local | Run unit tests with mocks |
| `make test` | Docker | Run unit tests in container |
| `make run-integration FILE=<path>` | Docker | Run specific integration test script |
| `uv run pytest --cov=memori` | Local | Generate coverage report |

Integration tests require initialized database schemas via `make init-postgres`, `make init-mysql`, etc.

**Sources:** [CONTRIBUTING.md:59-142]()

#### Code Quality Commands

| Command | Environment | Purpose |
|---------|-------------|---------|
| `uv run ruff format .` | Local | Auto-format code to Black-compatible style |
| `uv run ruff check .` | Local | Check linting rules |
| `uv run ruff check --fix .` | Local | Auto-fix linting issues |
| `make format` | Docker | Format code in container |
| `make lint` | Docker | Check linting in container |

**Sources:** [CONTRIBUTING.md:182-195]()

#### Security Commands

| Command | Purpose |
|---------|---------|
| `uv run bandit -r memori -ll -ii` | Scan for security issues with Bandit |
| `uv run pip-audit --require-hashes --disable-pip` | Audit dependencies for vulnerabilities |
| `make security` | Run both security scans in Docker |

**Sources:** [CONTRIBUTING.md:73-76](), [CONTRIBUTING.md:192-195]()

## Project Structure

```mermaid
graph TB
    subgraph "memori/ - SDK Source"
        MemoriInit["__init__.py<br/>Memori class & public API"]
        PyTyped["py.typed<br/>PEP 561 type marker"]
        
        subgraph "memori/llm/ - LLM Provider Integrations"
            LlmBase["_base.py<br/>BaseClient, BaseInvoke"]
            LlmRegistry["_registry.py<br/>Provider matching"]
            LlmClients["clients/<br/>OpenAI, Anthropic, Google, xAI, Bedrock"]
        end
        
        subgraph "memori/memory/ - Memory System"
            MemoryManager["_manager.py<br/>MemoryManager"]
            MemoryStruct["_struct.py<br/>Memories, SemanticTriple"]
            Augmentation["augmentation/<br/>AdvancedAugmentation, AugmentationInput"]
            Recall["recall/<br/>Recall.search_facts"]
        end
        
        subgraph "memori/storage/ - Storage Adapters"
            StorageManager["_manager.py<br/>StorageManager"]
            StorageBase["_base.py<br/>BaseStorageAdapter"]
            StorageRegistry["_registry.py<br/>Registry.adapter, Registry.driver"]
            StorageConnection["_connection.py<br/>connection_context"]
            Adapters["adapters/<br/>SQL, MongoDB"]
            Drivers["drivers/<br/>PostgreSQL, MySQL, MongoDB, SQLite"]
        end
        
        subgraph "memori/api/ - API Client"
            ApiClient["_client.py<br/>Api.augmentation_async"]
            ApiErrors["_errors.py<br/>QuotaExceededError, MemoriApiError"]
        end
    end
    
    subgraph "tests/ - Test Files"
        TestBuild["build/<br/>Database init scripts"]
        TestLlm["llm/<br/>LLM provider tests"]
        TestMemory["memory/<br/>Memory system tests"]
        TestStorage["storage/<br/>Storage adapter tests"]
        Conftest["conftest.py<br/>pytest fixtures"]
    end
    
    subgraph "Configuration Files"
        Pyproject["pyproject.toml<br/>Metadata & dependencies"]
        UvLock["uv.lock<br/>Locked versions"]
        PreCommit[".pre-commit-config.yaml<br/>Hook configuration"]
    end
```

**Sources:** [CONTRIBUTING.md:157-176]()

### Directory Mapping

| Path | Purpose | Key Files |
|------|---------|-----------|
| `memori/` | SDK source code | `__init__.py`, `py.typed` |
| `memori/llm/` | LLM provider integrations | `_base.py`, `_registry.py`, `clients/` |
| `memori/memory/` | Memory and augmentation system | `_manager.py`, `augmentation/`, `recall/` |
| `memori/storage/` | Database adapters and drivers | `_manager.py`, `_connection.py`, `adapters/`, `drivers/` |
| `memori/api/` | Memori Advanced Augmentation API client | `_client.py`, `_errors.py` |
| `tests/` | Unit and integration tests | `conftest.py`, `llm/`, `memory/`, `storage/` |
| `tests/build/` | Database initialization scripts | SQL and MongoDB setup files |

**Sources:** [CONTRIBUTING.md:157-176]()

## Testing Requirements

### Test Architecture

```mermaid
graph TB
    subgraph "Unit Tests"
        UnitTest["pytest"]
        Mocks["pytest-mock<br/>unittest.mock"]
        Coverage["pytest-cov<br/>Coverage reporting"]
    end
    
    subgraph "Integration Tests"
        IntScript["Integration test scripts<br/>tests/llm/clients/oss/*/"]
        
        subgraph "External Dependencies"
            LlmApi["LLM APIs<br/>OpenAI, Anthropic, Google"]
            Databases["Test Databases<br/>PostgreSQL, MySQL, MongoDB, SQLite"]
        end
    end
    
    subgraph "Test Configuration"
        Conftest["conftest.py<br/>Shared fixtures"]
        EnvVars[".env<br/>API keys"]
    end
    
    subgraph "Test Execution"
        LocalPytest["uv run pytest"]
        DockerTest["make test"]
        DockerIntegration["make run-integration"]
    end
    
    UnitTest --> Mocks
    UnitTest --> Coverage
    
    IntScript --> LlmApi
    IntScript --> Databases
    
    Conftest --> UnitTest
    Conftest --> IntScript
    
    EnvVars --> IntScript
    
    LocalPytest --> UnitTest
    DockerTest --> UnitTest
    DockerIntegration --> IntScript
```

**Sources:** [CONTRIBUTING.md:112-155](), [tests/memory/augmentation/test_advanced_augmentation.py:1-386]()

### Unit Tests

Unit tests use `pytest` with `pytest-mock` for mocking external dependencies. They run without requiring external services.

Example test structure from [tests/memory/augmentation/test_advanced_augmentation.py:14-51]():

```python
@pytest.fixture
def config():
    config = Config()
    config.llm.provider = "openai"
    config.llm.version = "gpt-4"
    return config

@pytest.fixture
def augmentation(config):
    return AdvancedAugmentation(config=config, enabled=True)

@pytest.mark.asyncio
async def test_process_with_summary_sends_only_last_user_assistant_pair(
    augmentation, driver, mocker
):
    # Test implementation
```

**Sources:** [CONTRIBUTING.md:116-124](), [tests/memory/augmentation/test_advanced_augmentation.py:1-51]()

### Integration Tests

Integration tests require:

1. **Database initialization:**
   ```bash
   make init-postgres  # Initialize PostgreSQL schema
   make init-mysql     # Initialize MySQL schema
   make init-mongodb   # Initialize MongoDB collections
   make init-sqlite    # Initialize SQLite schema
   ```

2. **API keys in `.env`:**
   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   GOOGLE_API_KEY=...
   ```

3. **Running integration tests:**
   ```bash
   make run-integration FILE=tests/llm/clients/oss/openai/sync.py
   make run-integration FILE=tests/llm/clients/oss/anthropic/async.py
   ```

**Sources:** [CONTRIBUTING.md:126-142]()

### Coverage Requirements

The project maintains high test coverage with automatic reporting:

| Output | Location | Purpose |
|--------|----------|---------|
| Terminal summary | stdout | Quick coverage overview |
| HTML report | `htmlcov/index.html` | Detailed line-by-line coverage |
| XML report | `coverage.xml` | CI/CD integration (Codecov) |

View HTML coverage locally:
```bash
open htmlcov/index.html      # macOS
xdg-open htmlcov/index.html  # Linux
```

**Sources:** [CONTRIBUTING.md:144-155]()

## Code Quality Standards

### Linting and Formatting

The project uses [Ruff](https://docs.astral.sh/ruff/) for both linting and formatting, configured in `pyproject.toml`:

- **Line length:** 88 characters (Black-compatible)
- **Target version:** Python 3.10+
- **Style guide:** PEP 8 compliant

**Code standards:**
- Use modern type hints (Python 3.10+ syntax)
- All public APIs must have type hints
- Follow KISS (Keep It Simple, Stupid) and YAGNI (You Aren't Gonna Need It) principles
- Minimize comments - prefer self-documenting code
- Use `py.typed` marker for PEP 561 compliance

**Sources:** [CONTRIBUTING.md:179-216]()

### Pre-commit Hooks

Pre-commit hooks automatically format and lint code before commits:

```bash
# One-time installation
uv run pre-commit install

# Manual execution on all files
uv run pre-commit run --all-files
```

The hooks run:
1. `ruff format` - Auto-format code
2. `ruff check --fix` - Fix auto-fixable linting issues
3. `pytest` - Run unit tests
4. Security scans (on CI)

**Sources:** [CONTRIBUTING.md:197-207]()

### Security Scanning

Two security tools run on all contributions:

1. **Bandit** - Scans Python code for security issues
   ```bash
   uv run bandit -r memori -ll -ii
   ```
   - Flags: `-ll` (low severity), `-ii` (ignore informational)
   - Scans: SQL injection, hardcoded secrets, unsafe functions

2. **pip-audit** - Checks dependencies for known vulnerabilities
   ```bash
   uv run pip-audit --require-hashes --disable-pip
   ```

**Sources:** [CONTRIBUTING.md:192-195]()

## Pull Request Process

### Contribution Workflow

```mermaid
graph TD
    Fork["Fork repository"]
    Branch["Create feature branch from main"]
    Code["Write code & tests"]
    LocalTest["Run local tests:<br/>uv run pytest"]
    LocalFormat["Format code:<br/>uv run ruff format ."]
    LocalLint["Check linting:<br/>uv run ruff check ."]
    LocalSecurity["Run security scans"]
    Commit["Commit changes<br/>Pre-commit hooks run"]
    
    Push["Push to fork"]
    PR["Open Pull Request"]
    
    subgraph "Automated CI Checks"
        CILint["Lint Job<br/>ruff check/format"]
        CISecurity["Security Job<br/>bandit/pip-audit"]
        CIType["Type Check Job<br/>pyright"]
        CITest["Unit Tests<br/>pytest 3.10/3.11/3.12"]
        CIIntegration["Integration Tests<br/>OpenAI/Anthropic/Google"]
    end
    
    Review["Code Review"]
    Merge["Merge to main"]
    
    Fork --> Branch
    Branch --> Code
    Code --> LocalTest
    LocalTest --> LocalFormat
    LocalFormat --> LocalLint
    LocalLint --> LocalSecurity
    LocalSecurity --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CILint
    PR --> CISecurity
    PR --> CIType
    PR --> CITest
    PR --> CIIntegration
    
    CILint --> Review
    CISecurity --> Review
    CIType --> Review
    CITest --> Review
    CIIntegration --> Review
    
    Review --> Merge
```

**Sources:** [CONTRIBUTING.md:218-225]()

### Pull Request Requirements

All pull requests must:

1. **Fork and branch:** Create a feature branch from `main`
2. **Write tests:** Add or update tests for all changes
3. **Pass all checks:** Ensure tests, linting, formatting, and type checking pass
4. **Update documentation:** Update README or docs if adding features
5. **Update changelog:** Add entry to `CHANGELOG.md` under "Unreleased" section
6. **Atomic commits:** Keep commits focused with clear descriptions

**Checklist before submitting:**
- [ ] Unit tests pass: `uv run pytest`
- [ ] Code formatted: `uv run ruff format .`
- [ ] Linting passes: `uv run ruff check .`
- [ ] Security scans pass: `uv run bandit -r memori -ll -ii`
- [ ] Type hints added to public APIs
- [ ] Documentation updated
- [ ] CHANGELOG.md entry added

**Sources:** [CONTRIBUTING.md:218-225]()

### Changelog Format

Follow [Keep a Changelog](https://keepachangelog.com/) format. Add entries under "Unreleased" section using these categories:

- **Added** - New features
- **Changed** - Changes to existing functionality
- **Deprecated** - Soon-to-be removed features
- **Removed** - Removed features
- **Fixed** - Bug fixes
- **Security** - Security vulnerability fixes

The project adheres to [Semantic Versioning](https://semver.org/).

**Sources:** [CHANGELOG.md:1-10]()

## Supported Integrations

Understanding supported integrations helps contributors identify where to add tests and maintain compatibility:

### LLM Providers
- OpenAI (sync/async, streaming)
- Anthropic Claude (sync/async, streaming)
- Google Gemini (sync/async, streaming)
- AWS Bedrock
- xAI Grok

### AI Frameworks
- Agno
- LangChain
- Pydantic AI

### Database Adapters
- PostgreSQL (via psycopg2, psycopg3)
- MySQL / MariaDB (via pymysql)
- MongoDB (via pymongo)
- Oracle (via cx_Oracle, python-oracledb)
- SQLite (stdlib)
- CockroachDB
- Neon, Supabase (PostgreSQL-compatible)
- OceanBase
- Django ORM
- DB-API 2.0 compatible connections

**Sources:** [CONTRIBUTING.md:227-249]()

## Development Notes

### Docker Development Files

The following files are for development only and **NOT** included in PyPI package:
- `Dockerfile`
- `docker-compose.yml`
- `Makefile`
- `.env.example`

The SDK has minimal runtime dependencies and is fully self-contained. Development dependencies (LLM clients, database drivers) are specified in `[dependency-groups]` in `pyproject.toml`.

**Sources:** [CONTRIBUTING.md:267-273]()

### Connection Context Manager

The `connection_context()` function in [memori/storage/_connection.py:19-46]() demonstrates the project's pattern for database connection management:

```python
@contextmanager
def connection_context(
    conn_factory: Callable[[], Any] | None,
) -> Generator[tuple[Any, BaseStorageAdapter, Any] | tuple[None, None, None], None, None]:
    if conn_factory is None:
        yield None, None, None
        return

    conn = conn_factory()
    adapter = Registry().adapter(lambda: conn)
    driver = Registry().driver(adapter)

    try:
        yield conn, adapter, driver
        adapter.commit()
    except Exception:
        try:
            adapter.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            adapter.close()
        except Exception:
            pass
```

This pattern ensures proper transaction handling with automatic commit/rollback and cleanup, even on errors.

**Sources:** [memori/storage/_connection.py:19-46](), [tests/storage/test_connection.py:1-106]()

### Augmentation Payload Structure

Contributors adding augmentation features should understand the payload structure in [memori/memory/augmentation/_models.py:15-163]():

- `AugmentationPayload` - Top-level payload container
- `ConversationData` - Messages and summary
- `MetaData` - Framework, LLM, platform, SDK, storage metadata
- `AttributionData` - Entity and process IDs (SHA-256 hashed)

The `hash_id()` function at [memori/memory/augmentation/_models.py:15-18]() hashes entity/process IDs to SHA-256 for privacy before sending to the Memori API.

**Sources:** [memori/memory/augmentation/_models.py:15-163](), [tests/memory/augmentation/test_models.py:1-232]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document describes how to set up and use the development environment for contributing to the Memori Python SDK. It covers both local Python development with `uv` and Docker-based development with pre-configured database services.

For information about contributing guidelines and code standards, see [Contributing](#9.1). For testing procedures, see [Testing](#9.3). For CI/CD pipeline details, see [CI/CD Pipeline](#9.4).

## Prerequisites

Before setting up the development environment, ensure you have the following installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ (3.12 recommended) | Runtime for SDK development |
| uv | Latest | Fast Python package installer and dependency manager |
| Docker | Latest | Container runtime for integration testing |
| Docker Compose | Latest | Multi-container orchestration for databases |
| Make | Any | Build automation and command shortcuts |

Sources: [CONTRIBUTING.md:11-16]()

## Local Development Setup

### Installing uv

The Memori SDK uses `uv` for fast, deterministic dependency management. Install it using the official installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sources: [CONTRIBUTING.md:18-22]()

### Installing Dependencies

Clone the repository and install all development dependencies:

```bash
# Clone the repository
git clone https://github.com/MemoriLabs/Memori.git
cd Memori

# Install dependencies with uv
uv sync
```

The `uv sync` command:
- Reads `pyproject.toml` and `uv.lock` to install exact dependency versions
- Installs the SDK in editable mode
- Installs all development dependencies (test frameworks, linters, LLM clients, database drivers)

Sources: [CONTRIBUTING.md:24-29](), [.github/workflows/integration.yml:57]()

### Pre-commit Hooks

Install pre-commit hooks to automatically format and lint code before each commit:

```bash
uv run pre-commit install
```

The hooks run automatically on `git commit` and execute:
- Ruff format and check
- pytest (unit tests only, excluding benchmarks and integration tests)
- YAML validation
- Trailing whitespace removal
- Debug statement detection

To manually run the hooks on all files:

```bash
uv run pre-commit run --all-files
```

Sources: [CONTRIBUTING.md:31-32](), [CONTRIBUTING.md:199-207](), [.pre-commit-config.yaml:1-32]()

### Development Environment Architecture (Local)

```mermaid
graph TB
    subgraph "Local Machine"
        Developer["Developer"]
        UV["uv<br/>Package Manager"]
        Python["Python 3.10-3.12<br/>Interpreter"]
        PreCommit["pre-commit<br/>Git Hooks"]
        
        subgraph "Memori SDK Source"
            MemoriCode["memori/"]
            TestsCode["tests/"]
        end
        
        subgraph "Development Dependencies"
            Ruff["ruff<br/>Linter & Formatter"]
            Pytest["pytest<br/>Test Framework"]
            Bandit["bandit<br/>Security Scanner"]
            LLMClients["LLM Clients<br/>openai, anthropic, google"]
            DBDrivers["Database Drivers<br/>psycopg, pymysql, pymongo"]
        end
    end
    
    Developer -->|"git clone"| MemoriCode
    Developer -->|"uv sync"| UV
    UV -->|"installs"| Python
    UV -->|"reads"| PyprojectToml["pyproject.toml<br/>uv.lock"]
    UV -->|"installs"| Ruff
    UV -->|"installs"| Pytest
    UV -->|"installs"| Bandit
    UV -->|"installs"| LLMClients
    UV -->|"installs"| DBDrivers
    
    Developer -->|"uv run pre-commit install"| PreCommit
    PreCommit -->|"triggers on commit"| Ruff
    PreCommit -->|"triggers on commit"| Pytest
    
    Developer -->|"uv run pytest"| Pytest
    Pytest -->|"tests"| MemoriCode
    
    Developer -->|"uv run ruff"| Ruff
    Ruff -->|"formats/checks"| MemoriCode
```

Sources: [CONTRIBUTING.md:18-36](), [.pre-commit-config.yaml:10-32]()

## Docker Development Setup

The Docker environment provides isolated database instances for integration testing without requiring local database installations.

### Starting the Docker Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env to add API keys (optional for unit tests, required for integration tests)
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-ant-...
# GOOGLE_API_KEY=...

# Start all services
make dev-up
```

This command:
1. Builds the development Docker image with Python 3.12
2. Installs all dependencies using `uv`
3. Starts PostgreSQL, MySQL, and MongoDB containers
4. Starts Mongo Express web UI at http://localhost:8081

Sources: [CONTRIBUTING.md:38-56](), [Makefile:9-14]()

### Docker Architecture

```mermaid
graph TB
    subgraph "Docker Compose Environment"
        subgraph "dev Container"
            DevShell["Development Shell<br/>/bin/bash"]
            UVInDocker["uv<br/>Package Manager"]
            PythonInDocker["Python 3.12"]
            MemoriSrc["/app/memori/<br/>SDK Source"]
            TestsSrc["/app/tests/<br/>Test Files"]
        end
        
        subgraph "Database Containers"
            PG["postgres<br/>PostgreSQL 16"]
            MySQL["mysql<br/>MySQL 8"]
            Mongo["mongo<br/>MongoDB 7"]
            MongoExpress["mongo-express<br/>Web UI :8081"]
        end
    end
    
    Developer["Developer"] -->|"make dev-shell"| DevShell
    Developer -->|"make dev-up"| DockerCompose["docker-compose.yml"]
    DockerCompose -->|"builds/starts"| dev
    DockerCompose -->|"starts"| PG
    DockerCompose -->|"starts"| MySQL
    DockerCompose -->|"starts"| Mongo
    DockerCompose -->|"starts"| MongoExpress
    
    DevShell -->|"connects to"| PG
    DevShell -->|"connects to"| MySQL
    DevShell -->|"connects to"| Mongo
    
    MongoExpress -->|"web interface"| Mongo
    
    DevShell -->|"pytest"| TestsSrc
    TestsSrc -->|"tests"| MemoriSrc
```

Sources: [Makefile:9-20](), [CONTRIBUTING.md:51-55]()

### Accessing the Development Shell

Enter the development container to run commands interactively:

```bash
make dev-shell
```

Inside the container, you have access to:
- The SDK source code mounted at `/app`
- All Python dependencies pre-installed
- Database connections to PostgreSQL, MySQL, and MongoDB
- Make commands for common tasks

Sources: [Makefile:19-20](), [CONTRIBUTING.md:79-81]()

## Development Workflows

### Running Tests

**Local (Fast, No External Dependencies):**
```bash
uv run pytest
```

**Docker (Unit Tests):**
```bash
make test
```

**Integration Tests (Requires API Keys and Databases):**
```bash
# Local
make run-integration

# Specific provider
make run-integration-provider P=openai
```

Sources: [CONTRIBUTING.md:59-76](), [Makefile:52-65]()

### Code Formatting and Linting

**Local:**
```bash
# Format code
uv run ruff format .

# Check linting
uv run ruff check .

# Auto-fix issues
uv run ruff check --fix .
```

**Docker:**
```bash
# Format code
make format

# Check linting
make lint
```

The Ruff configuration in `pyproject.toml` enforces:
- Line length: 88 characters (Black-compatible)
- Python 3.10+ syntax requirements
- PEP 8 compliance

Sources: [CONTRIBUTING.md:64-68](), [CONTRIBUTING.md:96-100](), [CONTRIBUTING.md:179-195](), [Makefile:67-75]()

### Security Scanning

Run security scans to detect vulnerabilities:

**Local:**
```bash
uv run bandit -r memori -ll -ii
uv run pip-audit --require-hashes --disable-pip || true
```

**Docker:**
```bash
make security
```

- `bandit`: Scans Python code for common security issues
- `pip-audit`: Checks dependencies for known CVEs

Sources: [CONTRIBUTING.md:73-76](), [Makefile:70-72]()

## Database Initialization

Before running integration tests, initialize database schemas using the build scripts in `tests/build/`:

```bash
# PostgreSQL
make init-postgres

# MySQL
make init-mysql

# MongoDB
make init-mongodb

# SQLite
make init-sqlite

# OceanBase
make init-oceanbase

# Oracle
make init-oracle
```

Each command executes the corresponding Python script:
- [tests/build/postgresql.py]() - Creates PostgreSQL schema
- [tests/build/mysql.py]() - Creates MySQL schema
- [tests/build/mongodb.py]() - Creates MongoDB collections
- [tests/build/sqlite.py]() - Creates SQLite database
- [tests/build/oceanbase.py]() - Creates OceanBase schema
- [tests/build/oracle.py]() - Creates Oracle schema

Sources: [Makefile:22-41](), [CONTRIBUTING.md:136-141]()

### Database Initialization Workflow

```mermaid
graph LR
    Developer["Developer"] -->|"make init-postgres"| InitCmd["Makefile Command"]
    InitCmd -->|"docker compose exec"| DevContainer["dev Container"]
    DevContainer -->|"python tests/build/postgresql.py"| BuildScript["Build Script"]
    
    BuildScript -->|"creates tables"| ConvTable["memori_conversation"]
    BuildScript -->|"creates tables"| MsgTable["memori_conversation_message"]
    BuildScript -->|"creates tables"| FactTable["memori_entity_fact"]
    BuildScript -->|"creates tables"| AttrTable["memori_process_attribute"]
    BuildScript -->|"creates tables"| KGTable["memori_knowledge_graph"]
    BuildScript -->|"creates tables"| EntityTable["memori_entity"]
    BuildScript -->|"creates tables"| ProcessTable["memori_process"]
    
    ConvTable -.->|"stored in"| PGContainer["postgres Container"]
    MsgTable -.->|"stored in"| PGContainer
    FactTable -.->|"stored in"| PGContainer
    AttrTable -.->|"stored in"| PGContainer
    KGTable -.->|"stored in"| PGContainer
    EntityTable -.->|"stored in"| PGContainer
    ProcessTable -.->|"stored in"| PGContainer
```

Sources: [Makefile:25-41]()

## Make Commands Reference

The `Makefile` provides convenient shortcuts for common development tasks:

### Environment Management

| Command | Description |
|---------|-------------|
| `make help` | Display all available commands |
| `make dev-up` | Start development environment (builds and runs containers) |
| `make dev-down` | Stop development environment |
| `make dev-shell` | Open bash shell in development container |
| `make dev-build` | Rebuild development container from scratch |
| `make dev-clean` | Complete teardown: stop containers, remove images, prune cache |
| `make clean` | Clean up containers, volumes, and Python cache files |

### Testing

| Command | Description |
|---------|-------------|
| `make test` | Run unit tests in Docker container |
| `make run-unit` | Run unit tests locally (no API keys needed) |
| `make run-integration` | Run all integration tests (requires API keys) |
| `make run-integration-provider P=<provider>` | Run specific provider tests (e.g., `P=openai`) |

### Database Initialization

| Command | Description |
|---------|-------------|
| `make init-db` | Initialize database schema (legacy command) |
| `make init-postgres` | Initialize PostgreSQL schema |
| `make init-mysql` | Initialize MySQL schema |
| `make init-mongodb` | Initialize MongoDB collections |
| `make init-sqlite` | Initialize SQLite database |
| `make init-oceanbase` | Initialize OceanBase schema |
| `make init-oracle` | Initialize Oracle schema |

### Code Quality

| Command | Description |
|---------|-------------|
| `make lint` | Run Ruff linting checks |
| `make format` | Format code with Ruff |
| `make security` | Run Bandit and pip-audit security scans |

Sources: [Makefile:1-82]()

### Development Command Workflow

```mermaid
flowchart TD
    Start["Start Development"] -->|"make dev-up"| DevUp["Build & Start Containers"]
    DevUp --> Shell["make dev-shell"]
    
    Shell --> Choice{"Task?"}
    
    Choice -->|"Write Code"| Code["Edit Source Files"]
    Code --> PreCommit["pre-commit hooks<br/>auto-run on commit"]
    PreCommit --> Choice
    
    Choice -->|"Test"| TestChoice{"Test Type?"}
    TestChoice -->|"Unit"| UnitTest["make test<br/>or<br/>uv run pytest"]
    TestChoice -->|"Integration"| InitDB["make init-postgres<br/>make init-mysql<br/>make init-mongodb"]
    InitDB --> IntTest["make run-integration"]
    UnitTest --> Choice
    IntTest --> Choice
    
    Choice -->|"Format"| Format["make format"]
    Format --> Choice
    
    Choice -->|"Lint"| Lint["make lint"]
    Lint --> Choice
    
    Choice -->|"Security"| Security["make security"]
    Security --> Choice
    
    Choice -->|"Done"| DevDown["make dev-down"]
    DevDown --> End["End Development"]
```

Sources: [Makefile:1-82](), [CONTRIBUTING.md:57-110]()

## Environment Variables

The development environment uses environment variables for configuration, stored in `.env` (copied from `.env.example`):

| Variable | Required For | Description |
|----------|--------------|-------------|
| `OPENAI_API_KEY` | Integration tests | OpenAI API authentication |
| `ANTHROPIC_API_KEY` | Integration tests | Anthropic Claude API authentication |
| `GOOGLE_API_KEY` | Integration tests | Google Gemini API authentication |
| `XAI_API_KEY` | Integration tests | xAI Grok API authentication |
| `AWS_ACCESS_KEY_ID` | Integration tests | AWS Bedrock access key |
| `AWS_SECRET_ACCESS_KEY` | Integration tests | AWS Bedrock secret key |
| `AWS_REGION` | Integration tests | AWS region (default: us-east-1) |
| `MEMORI_TEST_MODE` | Integration tests | Set to "1" to use staging API |

Integration tests automatically skip if required API keys are not present.

Sources: [CONTRIBUTING.md:42-45](), [CONTRIBUTING.md:132-136](), [.github/workflows/integration.yml:36-43]()

## Project Structure

Understanding the codebase layout helps navigate development:

```
memori/              # SDK source code
  llm/               # LLM provider integrations
  memory/            # Memory system and augmentation
  storage/           # Storage adapters
  api/               # API client for Advanced Augmentation
  __init__.py        # Main Memori class
  py.typed           # PEP 561 type hint marker

tests/               # Test files
  build/             # Database initialization scripts
  llm/               # LLM provider tests
  memory/            # Memory system tests
  storage/           # Storage adapter tests
  integration/       # Integration test suite
  
conftest.py          # Pytest fixtures
pyproject.toml       # Project metadata and dependencies
uv.lock              # Locked dependency versions
Makefile             # Development commands
docker-compose.yml   # Docker services configuration
Dockerfile           # Development container image
.pre-commit-config.yaml  # Pre-commit hook configuration
```

Sources: [CONTRIBUTING.md:157-176]()

## Development Notes

Important considerations for development:

1. **Docker is for development only**: Docker files (`Dockerfile`, `docker-compose.yml`, `Makefile`) are NOT included in the PyPI package distribution
2. **Minimal runtime dependencies**: The SDK has minimal runtime dependencies and is fully self-contained when installed via pip
3. **Development dependencies**: LLM clients and database drivers are in `[dependency-groups]` in `pyproject.toml`, not required for SDK runtime
4. **Test isolation**: Unit tests use mocks and run without external dependencies; integration tests require real API keys and databases

Sources: [CONTRIBUTING.md:267-272]()

### Development Environment Comparison

```mermaid
graph TB
    subgraph "Local Development"
        LocalDev["Developer Machine"]
        LocalUV["uv sync"]
        LocalPython["Python 3.10-3.12"]
        LocalTests["Unit Tests Only"]
        
        LocalDev --> LocalUV
        LocalUV --> LocalPython
        LocalPython --> LocalTests
    end
    
    subgraph "Docker Development"
        DockerDev["Developer Machine"]
        DockerCompose["docker-compose up"]
        
        subgraph "Containers"
            DevContainer["dev<br/>Python 3.12"]
            PGContainer["postgres<br/>PostgreSQL 16"]
            MySQLContainer["mysql<br/>MySQL 8"]
            MongoContainer["mongo<br/>MongoDB 7"]
        end
        
        IntegrationTests["Integration Tests<br/>All Providers<br/>All Databases"]
        
        DockerDev --> DockerCompose
        DockerCompose --> DevContainer
        DockerCompose --> PGContainer
        DockerCompose --> MySQLContainer
        DockerCompose --> MongoContainer
        
        DevContainer --> IntegrationTests
        IntegrationTests -.->|"uses"| PGContainer
        IntegrationTests -.->|"uses"| MySQLContainer
        IntegrationTests -.->|"uses"| MongoContainer
    end
    
    Pros1["✓ Fast setup<br/>✓ No Docker required<br/>✓ Native IDE integration"]
    Pros2["✓ Isolated databases<br/>✓ Full integration testing<br/>✓ Consistent environment"]
    
    LocalDev -.-> Pros1
    DockerDev -.-> Pros2
```

Sources: [CONTRIBUTING.md:18-110](), [Makefile:9-56]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document covers the testing infrastructure and practices for the Memori SDK, including unit tests, integration tests, test database setup, and continuous integration workflows. For information about development environment setup, see [Development Environment](#9.2). For CI/CD pipeline details, see [CI/CD Pipeline](#9.4).

## Overview

The Memori SDK employs a comprehensive testing strategy that separates fast unit tests from slower integration tests. Unit tests use mocks and run without external dependencies, while integration tests verify real interactions with LLM providers and databases. The test suite is executed locally during development, in pre-commit hooks, and in GitHub Actions CI/CD pipelines.

**Sources:** [CONTRIBUTING.md:112-177]()

## Test Framework and Structure

### Testing Stack

The Memori SDK uses `pytest` as its primary testing framework with the following key dependencies:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Test runner and framework | [pyproject.toml]() |
| `pytest-mock` | Mocking utilities | Used for unit tests |
| `pytest-asyncio` | Async test support | Required for async client tests |
| `pytest-cov` | Coverage reporting | Generates HTML, XML, and terminal reports |

**Sources:** [CONTRIBUTING.md:114]()

### Directory Structure

```
tests/
├── build/                    # Database initialization scripts
│   ├── postgresql.py
│   ├── mysql.py
│   ├── mongodb.py
│   ├── oceanbase.py
│   └── sqlite.py
├── integration/              # Integration test suite
│   ├── providers/            # Provider-specific tests
│   │   ├── test_openai.py
│   │   ├── test_anthropic.py
│   │   ├── test_google.py
│   │   ├── test_xai.py
│   │   └── test_bedrock.py
│   ├── test_aa_payload.py    # Advanced Augmentation tests
│   └── conftest.py           # Integration fixtures
├── memory/                   # Memory system tests
│   └── augmentation/
│       ├── test_advanced_augmentation.py
│       └── test_models.py
├── storage/                  # Storage adapter tests
│   └── test_connection.py
└── conftest.py               # Shared pytest fixtures
```

**Sources:** [CONTRIBUTING.md:156-177](), [tests/integration/__init__.py:1](), [tests/integration/providers/__init__.py:1]()

## Unit Tests

### Test Execution

Unit tests run without external dependencies and use mocks to isolate functionality:

```mermaid
graph LR
    Dev["Developer"] --> PreCommit["pre-commit Hook"]
    Dev --> Local["uv run pytest"]
    Dev --> Docker["make test"]
    
    PreCommit --> PytestUnit["pytest --ignore integration"]
    Local --> PytestUnit
    Docker --> DockerPytest["pytest (in container)"]
    
    PytestUnit --> UnitTests["Unit Test Suite"]
    DockerPytest --> UnitTests
    
    UnitTests --> Mock["Mock LLM Providers"]
    UnitTests --> MockDB["Mock Database"]
    UnitTests --> FastExec["Fast Execution < 10s"]
```

**Unit test commands:**

```bash
# Local execution
uv run pytest

# Docker execution
make test

# With coverage
uv run pytest --cov=memori
```

**Sources:** [CONTRIBUTING.md:116-124](), [.pre-commit-config.yaml:27-32]()

### Test Isolation with Mocks

Unit tests extensively use mocking to avoid external dependencies. Example from augmentation tests:

```mermaid
graph TB
    Test["test_process_with_summary_sends_only_last_user_assistant_pair"]
    Test --> MockDriver["Mock driver"]
    Test --> MockAPI["mocker.patch Api.augmentation_async"]
    
    MockDriver --> ConvRead["driver.conversation.read"]
    MockDriver --> EntityCreate["driver.entity.create"]
    
    MockAPI --> APICall["Verify payload structure"]
    
    ConvRead --> Summary["Returns summary dict"]
    APICall --> Assertions["Assert messages & summary"]
```

The test suite uses `pytest-mock` for patching external dependencies:

- Mock database drivers: [tests/memory/augmentation/test_advanced_augmentation.py:30-36]()
- Mock API calls: [tests/memory/augmentation/test_advanced_augmentation.py:74-76]()
- Mock embedding generation: [tests/memory/augmentation/test_advanced_augmentation.py:265-269]()

**Sources:** [tests/memory/augmentation/test_advanced_augmentation.py:1-11](), [tests/memory/augmentation/test_advanced_augmentation.py:53-88]()

### Testing Data Models

Data model tests verify serialization and validation logic without external dependencies:

```mermaid
graph TB
    ModelTests["Model Tests"] --> Payload["AugmentationPayload"]
    ModelTests --> ConvData["ConversationData"]
    ModelTests --> MetaData["MetaData"]
    
    Payload --> ToDict["to_dict method"]
    ConvData --> Summary["summary field"]
    MetaData --> Attribution["AttributionData"]
    
    ToDict --> Verify["Verify JSON structure"]
    Attribution --> HashID["hash_id function"]
    
    HashID --> SHA256["SHA-256 hashing"]
    SHA256 --> Consistent["Consistent output"]
```

Key test patterns:
- Field validation: [tests/memory/augmentation/test_models.py:16-35]()
- Serialization: [tests/memory/augmentation/test_models.py:61-99]()
- Hash consistency: [tests/memory/augmentation/test_models.py:160-176]()

**Sources:** [tests/memory/augmentation/test_models.py:1-232](), [memori/memory/augmentation/_models.py:1-164]()

## Integration Tests

### Integration Test Architecture

Integration tests verify real interactions with external services and require API keys and database instances:

```mermaid
graph TB
    subgraph "Test Environment"
        EnvVars["Environment Variables"]
        EnvVars --> OPENAI["OPENAI_API_KEY"]
        EnvVars --> ANTHROPIC["ANTHROPIC_API_KEY"]
        EnvVars --> GOOGLE["GOOGLE_API_KEY"]
        EnvVars --> XAI["XAI_API_KEY"]
        EnvVars --> AWS["AWS_ACCESS_KEY_ID"]
        EnvVars --> TestMode["MEMORI_TEST_MODE=1"]
    end
    
    subgraph "Test Execution"
        Pytest["pytest -m integration"]
        Pytest --> ProviderTests["Provider Tests"]
        Pytest --> AATests["AA Payload Tests"]
    end
    
    subgraph "External Services"
        ProviderTests --> OpenAIAPI["OpenAI API"]
        ProviderTests --> AnthropicAPI["Anthropic API"]
        ProviderTests --> GoogleAPI["Google API"]
        ProviderTests --> XaiAPI["xAI API"]
        ProviderTests --> BedrockAPI["Bedrock API"]
        
        AATests --> MemoriAPI["Memori Staging API"]
    end
    
    subgraph "Database"
        ProviderTests --> PostgreSQL["PostgreSQL"]
        ProviderTests --> MySQL["MySQL"]
        ProviderTests --> MongoDB["MongoDB"]
    end
    
    OPENAI -.enables.-> OpenAIAPI
    ANTHROPIC -.enables.-> AnthropicAPI
    TestMode -.routes to.-> MemoriAPI
```

**Sources:** [.github/workflows/integration.yml:1-119](), [CONTRIBUTING.md:126-143]()

### Provider Integration Tests

Each LLM provider has comprehensive integration tests covering sync, async, and streaming patterns:

```mermaid
graph TB
    ProviderTest["test_anthropic.py"] --> Classes["Test Classes"]
    
    Classes --> Registration["TestClientRegistration"]
    Classes --> SyncMsg["TestSyncMessages"]
    Classes --> AsyncMsg["TestAsyncMessages"]
    Classes --> SyncStream["TestSyncStreaming"]
    Classes --> AsyncStream["TestAsyncStreaming"]
    Classes --> Errors["TestErrorHandling"]
    Classes --> Response["TestResponseFormatValidation"]
    Classes --> Memori["TestMemoriIntegration"]
    Classes --> Storage["TestStorageVerification"]
    
    Registration --> CheckInstalled["Check _memori_installed flag"]
    SyncMsg --> CreateMessage["client.messages.create"]
    AsyncMsg --> AsyncCreate["await client.messages.create"]
    SyncStream --> StreamContext["with client.messages.stream"]
    AsyncStream --> AsyncStreamContext["async with client.messages.stream"]
    
    Storage --> ConversationID["Verify conversation_id stored"]
    Storage --> Messages["Verify messages persisted"]
```

Test structure for Anthropic provider: [tests/integration/providers/test_anthropic.py:1-577]()

**Key test patterns:**

1. **Client registration verification**: [tests/integration/providers/test_anthropic.py:11-65]()
2. **Response structure validation**: [tests/integration/providers/test_anthropic.py:84-101]()
3. **Multi-turn conversation handling**: [tests/integration/providers/test_anthropic.py:118-132]()
4. **Streaming event assembly**: [tests/integration/providers/test_anthropic.py:202-211]()
5. **Storage verification**: [tests/integration/providers/test_anthropic.py:476-523]()

**Sources:** [tests/integration/providers/test_anthropic.py:1-577]()

### Test Markers and Conditional Execution

Integration tests use pytest markers to control execution:

```python
@requires_anthropic          # Fixture checks for ANTHROPIC_API_KEY
@pytest.mark.integration     # Marks test as integration test
def test_sync_message_returns_response(self, registered_anthropic_client):
    response = registered_anthropic_client.messages.create(...)
```

Tests are automatically skipped when required API keys are missing: [tests/integration/conftest.py]()

**Sources:** [tests/integration/providers/test_anthropic.py:12-13](), [tests/integration/providers/test_anthropic.py:69-70]()

## Test Database Setup

### Database Initialization Scripts

Each supported database has an initialization script in `tests/build/`:

```mermaid
graph LR
    subgraph "Initialization Scripts"
        PG["postgresql.py"]
        MySQL["mysql.py"]
        Ocean["oceanbase.py"]
        Mongo["mongodb.py"]
        SQLite["sqlite.py"]
    end
    
    subgraph "Makefile Targets"
        InitPG["make init-postgres"]
        InitMySQL["make init-mysql"]
        InitOcean["make init-oceanbase"]
        InitMongo["make init-mongodb"]
        InitSQLite["make init-sqlite"]
    end
    
    InitPG --> PG
    InitMySQL --> MySQL
    InitOcean --> Ocean
    InitMongo --> Mongo
    InitSQLite --> SQLite
    
    PG --> PostgresDB[("PostgreSQL DB")]
    MySQL --> MySQLDB[("MySQL DB")]
    Mongo --> MongoDB[("MongoDB")]
    SQLite --> SQLiteDB[("SQLite File")]
```

**Makefile commands:**

```bash
# Initialize PostgreSQL schema
make init-postgres

# Initialize MySQL schema  
make init-mysql

# Initialize MongoDB collections
make init-mongodb

# Initialize SQLite for local testing
make init-sqlite
```

**Sources:** [Makefile:22-42](), [CONTRIBUTING.md:86-91]()

### Docker Test Database Environment

The Docker Compose environment provides all required databases:

```mermaid
graph TB
    DockerCompose["docker-compose.yml"] --> Services["Services"]
    
    Services --> DevContainer["dev (Python 3.12)"]
    Services --> PostgresService["postgres:15"]
    Services --> MySQLService["mysql:8.0"]
    Services --> MongoService["mongo:7"]
    Services --> MongoExpress["mongo-express"]
    
    DevContainer --> TestExec["Test Execution"]
    
    PostgresService --> PGPort["Port 5432"]
    MySQLService --> MySQLPort["Port 3306"]
    MongoService --> MongoPort["Port 27017"]
    MongoExpress --> WebUI["Web UI :8081"]
    
    TestExec --> PGPort
    TestExec --> MySQLPort
    TestExec --> MongoPort
```

**Starting the environment:**

```bash
# Start all services
make dev-up

# Initialize all databases
make init-postgres
make init-mysql
make init-mongodb
```

**Sources:** [CONTRIBUTING.md:38-56](), [Makefile:9-15]()

### Connection Context Testing

The `connection_context` function is tested to ensure proper connection lifecycle management:

```mermaid
graph TB
    ConnContext["connection_context"] --> Factory["conn_factory"]
    
    Factory --> Registry["Registry.adapter"]
    Registry --> Adapter["BaseStorageAdapter"]
    Registry --> Driver["Database Driver"]
    
    Adapter --> Lifecycle["Connection Lifecycle"]
    
    Lifecycle --> TryBlock["try block"]
    Lifecycle --> ExceptBlock["except block"]
    Lifecycle --> FinallyBlock["finally block"]
    
    TryBlock --> Yield["yield conn, adapter, driver"]
    TryBlock --> Commit["adapter.commit"]
    
    ExceptBlock --> Rollback["adapter.rollback"]
    
    FinallyBlock --> Close["adapter.close"]
    
    Commit --> Success["Transaction committed"]
    Rollback --> ErrorHandling["Exception propagated"]
```

Test coverage includes:
- None factory handling: [tests/storage/test_connection.py:8-12]()
- Success path with commit: [tests/storage/test_connection.py:15-44]()
- Exception handling with rollback: [tests/storage/test_connection.py:46-65]()
- Close exception suppression: [tests/storage/test_connection.py:67-85]()

**Sources:** [tests/storage/test_connection.py:1-106](), [memori/storage/_connection.py:1-47]()

## Running Tests

### Local Execution

**Unit tests only (fast):**
```bash
uv run pytest
```

**Integration tests (requires API keys):**
```bash
# Set environment variables
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
export MEMORI_TEST_MODE=1

# Run all integration tests
make run-integration

# Run specific provider tests
make run-integration-provider P=openai
make run-integration-provider P=anthropic
```

**With coverage reporting:**
```bash
uv run pytest --cov=memori
open htmlcov/index.html  # View HTML coverage report
```

**Sources:** [CONTRIBUTING.md:118-156](), [Makefile:55-66]()

### Docker Execution

Docker provides a consistent testing environment with all dependencies:

```mermaid
graph TB
    DevUp["make dev-up"] --> BuildImage["Build Docker Image"]
    BuildImage --> StartServices["Start PostgreSQL, MySQL, MongoDB"]
    
    DevShell["make dev-shell"] --> EnterContainer["Enter dev container"]
    
    EnterContainer --> InitDB["Initialize Databases"]
    InitDB --> RunTests["Run Tests"]
    
    RunTests --> UnitTests["make test"]
    RunTests --> IntegrationTests["Integration Tests"]
    
    IntegrationTests --> InitSchema["make init-postgres"]
    InitSchema --> SetKeys["Set API keys in .env"]
    SetKeys --> RunIntegration["make run-integration"]
```

**Docker workflow:**

```bash
# 1. Start environment
make dev-up

# 2. Enter container
make dev-shell

# 3. Initialize databases
make init-postgres
make init-mysql

# 4. Run tests
make test                                          # Unit tests
make run-integration FILE=tests/integration/...   # Specific integration test
```

**Sources:** [CONTRIBUTING.md:38-110](), [Makefile:1-82]()

### Pre-commit Hook Testing

Pre-commit hooks automatically run unit tests before each commit:

```mermaid
graph LR
    GitCommit["git commit"] --> PreCommit["pre-commit"]
    
    PreCommit --> Hooks["Hooks"]
    
    Hooks --> YAML["check-yaml"]
    Hooks --> EOF["end-of-file-fixer"]
    Hooks --> Whitespace["trailing-whitespace"]
    Hooks --> Debug["debug-statements"]
    Hooks --> Ruff["ruff-check --fix"]
    Hooks --> RuffFormat["ruff-format"]
    Hooks --> Pytest["pytest --ignore integration"]
    
    Pytest --> Pass["All tests pass"]
    Pytest --> Fail["Tests fail"]
    
    Pass --> CommitSuccess["Commit succeeds"]
    Fail --> CommitBlocked["Commit blocked"]
```

**Installation:**
```bash
uv run pre-commit install
```

**Manual execution:**
```bash
uv run pre-commit run --all-files
```

**Sources:** [.pre-commit-config.yaml:1-33](), [CONTRIBUTING.md:197-207]()

## CI/CD Testing Pipeline

### GitHub Actions Workflow

The integration test workflow runs on push, pull request, and release events:

```mermaid
graph TB
    Trigger["GitHub Event"] --> Events["Events"]
    
    Events --> Push["push to main"]
    Events --> PR["pull_request"]
    Events --> Release["release published"]
    Events --> Manual["workflow_dispatch"]
    
    Events --> Workflow["integration.yml"]
    
    Workflow --> Setup["Setup"]
    Setup --> InstallUV["Install uv"]
    Setup --> Python["Python 3.12"]
    Setup --> SyncDeps["uv sync --dev"]
    
    Setup --> TestExec["Test Execution"]
    
    TestExec --> AAUnit["AA Payload Unit Tests"]
    TestExec --> AAIntegration["AA Integration Tests"]
    TestExec --> OpenAI["OpenAI Tests"]
    TestExec --> Anthropic["Anthropic Tests"]
    TestExec --> Google["Google Tests"]
    TestExec --> XAI["xAI Tests"]
    TestExec --> Bedrock["Bedrock Tests"]
    
    AAUnit --> NoKey["No API key required"]
    AAIntegration --> OpenAIKey["if: OPENAI_API_KEY"]
    OpenAI --> OpenAIKey
    Anthropic --> AnthropicKey["if: ANTHROPIC_API_KEY"]
    Google --> GoogleKey["if: GOOGLE_API_KEY"]
    XAI --> XAIKey["if: XAI_API_KEY"]
    Bedrock --> AWSKey["if: AWS keys"]
    
    TestExec --> Summary["Integration Test Summary"]
```

**Workflow file:** [.github/workflows/integration.yml:1-119]()

**Key features:**
- Conditional execution based on available secrets
- Test mode routing to staging API: [.github/workflows/integration.yml:36]()
- Detailed summary reporting: [.github/workflows/integration.yml:100-118]()
- 30-minute timeout: [.github/workflows/integration.yml:32]()

**Sources:** [.github/workflows/integration.yml:1-119]()

### Publish Workflow Testing

Before publishing to PyPI, integration tests must pass:

```mermaid
graph LR
    Release["Release Published"] --> PublishWorkflow["publish.yml"]
    
    PublishWorkflow --> IntegrationJob["integration-tests job"]
    IntegrationJob --> RunTests["Calls integration.yml"]
    
    RunTests --> Pass["Tests Pass"]
    RunTests --> Fail["Tests Fail"]
    
    Pass --> DeployJob["deploy job"]
    Fail --> BlockDeploy["Deployment blocked"]
    
    DeployJob --> Build["Build packages"]
    Build --> Verify["Verify with twine"]
    Verify --> Publish["Publish to PyPI"]
    
    Publish --> Memori["memori package"]
    Publish --> MemoriSDK["memorisdk package"]
```

The publish workflow ensures quality by requiring integration test success: [.github/workflows/publish.yml:17-27]()

**Sources:** [.github/workflows/publish.yml:1-79]()

## Coverage Reporting

### Coverage Configuration

Coverage is tracked and reported in multiple formats:

| Format | Location | Purpose |
|--------|----------|---------|
| Terminal | stdout | Quick summary during test runs |
| HTML | `htmlcov/` | Detailed line-by-line coverage |
| XML | `coverage.xml` | CI/CD integration (Codecov) |

**Viewing coverage:**
```bash
# Generate coverage report
uv run pytest --cov=memori

# Open HTML report
open htmlcov/index.html      # macOS
xdg-open htmlcov/index.html  # Linux
```

**Sources:** [CONTRIBUTING.md:144-155]()

### CI Coverage Integration

Coverage data is automatically uploaded to Codecov from CI: [CONTRIBUTING.md:147]()

```mermaid
graph LR
    CITest["GitHub Actions Test"] --> PytestCov["pytest --cov"]
    PytestCov --> XML["coverage.xml"]
    XML --> Codecov["Codecov Upload"]
    Codecov --> Dashboard["Coverage Dashboard"]
    Dashboard --> PR["PR Comments"]
```

## Writing Tests

### Test Organization Patterns

Tests follow a class-based organization pattern for provider integration tests:

```python
class TestClientRegistration:
    """Tests for client registration and installation marking."""
    
class TestSyncMessages:
    """Tests for synchronous message creation."""
    
class TestAsyncMessages:
    """Tests for asynchronous message creation."""
    
class TestSyncStreaming:
    """Tests for synchronous streaming responses."""
    
class TestAsyncStreaming:
    """Tests for asynchronous streaming responses."""
    
class TestErrorHandling:
    """Tests for error conditions and exceptions."""
    
class TestResponseFormatValidation:
    """Tests for response structure and metadata."""
    
class TestMemoriIntegration:
    """Tests for Memori wrapper behavior."""
    
class TestStorageVerification:
    """Tests for database persistence."""
```

**Example from:** [tests/integration/providers/test_anthropic.py:11-577]()

**Sources:** [tests/integration/providers/test_anthropic.py:11-577]()

### Fixture Patterns

Tests use pytest fixtures for consistent test setup:

```python
# Integration test fixture with API key check
@requires_anthropic
def registered_anthropic_client(anthropic_api_key, memori_instance):
    client = Anthropic(api_key=anthropic_api_key)
    memori_instance.llm.register(client)
    memori_instance.attribution(entity_id="test", process_id="test")
    return client

# Unit test fixture with mocks
@pytest.fixture
def augmentation(config):
    return AdvancedAugmentation(config=config, enabled=True)

@pytest.fixture
def driver():
    driver = Mock()
    driver.conversation.read.return_value = {"summary": "..."}
    return driver
```

**Sources:** [tests/integration/providers/test_anthropic.py:12-24](), [tests/memory/augmentation/test_advanced_augmentation.py:24-36]()

### Assertion Patterns

Common assertion patterns across the test suite:

**Response structure validation:**
```python
assert response is not None
assert hasattr(response, "content")
assert len(response.content) > 0
assert response.role == "assistant"
```

**Storage verification:**
```python
conversation_id = memori_instance.config.cache.conversation_id
assert conversation_id is not None

messages = memori_instance.config.storage.driver.conversation.messages.read(
    conversation_id
)
assert len(messages) >= 2
```

**Mock call verification:**
```python
augmentation_async.assert_called_once()
payload = augmentation_async.call_args[0][0]
assert payload["conversation"]["summary"] == "Previous conversation summary"
```

**Sources:** [tests/integration/providers/test_anthropic.py:76-80](), [tests/integration/providers/test_anthropic.py:485-492](), [tests/memory/augmentation/test_advanced_augmentation.py:81-87]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)

</details>



## Purpose and Scope

This document describes the continuous integration and deployment infrastructure for the Memori Python SDK. It covers the GitHub Actions workflow configuration, quality gates, matrix testing strategy, and the relationship between CI/CD and local development workflows. For information about local development setup and testing procedures, see [Development Environment](#9.2) and [Testing](#9.3). For code quality tools configuration, see [Code Quality and Security](#9.5).

## Pipeline Overview

The CI/CD pipeline is defined in [.github/workflows/ci.yml:1-95]() and orchestrates four parallel quality gate jobs that run on every push to `main` and on all pull requests.

### Pipeline Execution Flow

```mermaid
graph TB
    Trigger["Git Event<br/>(push to main or PR)"]
    
    subgraph "Parallel Quality Gates"
        Lint["lint Job<br/>ubuntu-latest"]
        Security["security Job<br/>ubuntu-latest"]
        TypeCheck["type-check Job<br/>ubuntu-latest"]
        Test["test Job<br/>ubuntu-latest<br/>Python 3.10/3.11/3.12"]
    end
    
    subgraph "Lint Steps"
        LintSetup["Install uv + Python 3.12"]
        LintDeps["uv sync --dev"]
        RuffCheck["uv run ruff check ."]
        RuffFormat["uv run ruff format --check ."]
    end
    
    subgraph "Security Steps"
        SecSetup["Install uv + Python 3.12"]
        SecDeps["uv sync --dev"]
        Bandit["uv run bandit -r memori -ll -ii"]
        PipAudit["uv run pip-audit --require-hashes --disable-pip"]
    end
    
    subgraph "Type Check Steps"
        TypeSetup["Install uv + Python 3.12"]
        TypeDeps["uv sync --dev"]
        TyCheck["uvx ty check --exclude tests/llm/clients/**/*.py"]
    end
    
    subgraph "Test Steps"
        TestSetup["Install uv + Python matrix.python-version"]
        TestDeps["uv sync --dev"]
        Pytest["uv run pytest"]
        Codecov["Upload to Codecov<br/>(Python 3.12 only)"]
    end
    
    Success["All Checks Pass"]
    
    Trigger --> Lint
    Trigger --> Security
    Trigger --> TypeCheck
    Trigger --> Test
    
    Lint --> LintSetup --> LintDeps --> RuffCheck --> RuffFormat
    Security --> SecSetup --> SecDeps --> Bandit --> PipAudit
    TypeCheck --> TypeSetup --> TypeDeps --> TyCheck
    Test --> TestSetup --> TestDeps --> Pytest --> Codecov
    
    RuffFormat --> Success
    PipAudit --> Success
    TyCheck --> Success
    Codecov --> Success
```

**Sources:** [.github/workflows/ci.yml:1-95]()

## Pipeline Jobs

### Lint Job

The `lint` job enforces code style and formatting standards using Ruff. This job runs on Python 3.12 exclusively to ensure consistent formatting output.

| Step | Command | Purpose |
|------|---------|---------|
| **Install uv** | `astral-sh/setup-uv@v4` | Install UV package manager |
| **Set up Python** | `uv python install 3.12` | Install Python 3.12 |
| **Install dependencies** | `uv sync --dev` | Install dev dependencies from `uv.lock` |
| **Run ruff linting** | `uv run ruff check .` | Check code against lint rules |
| **Run ruff format check** | `uv run ruff format --check .` | Verify code is formatted (88-char line length) |

The Ruff configuration is specified in [pyproject.toml]() with settings for line length (88 characters, Black-compatible), Python 3.10+ syntax rules, and specific linter selections. All public APIs must pass type hint validation.

**Sources:** [.github/workflows/ci.yml:10-28](), [CONTRIBUTING.md:179-214]()

### Security Job

The `security` job scans for security vulnerabilities in both source code and dependencies using two tools: Bandit and pip-audit.

| Step | Command | Purpose | Failure Behavior |
|------|---------|---------|------------------|
| **Install uv** | `astral-sh/setup-uv@v4` | Install UV package manager | Fails on error |
| **Set up Python** | `uv python install 3.12` | Install Python 3.12 | Fails on error |
| **Install dependencies** | `uv sync --dev` | Install dev dependencies | Fails on error |
| **Run Bandit** | `uv run bandit -r memori -ll -ii` | Scan source code for security issues | Fails on error |
| **Run pip-audit** | `uv run pip-audit --require-hashes --disable-pip` | Check dependencies for CVEs | Continue on error |

The pip-audit step uses `continue-on-error: true` [.github/workflows/ci.yml:49]() to prevent false positives from blocking the pipeline while still reporting vulnerabilities. Bandit scans the `memori/` directory recursively with low-severity threshold (`-ll`) and ignores nosec comments (`-ii`).

**Sources:** [.github/workflows/ci.yml:30-49](), [CONTRIBUTING.md:191-194]()

### Type Check Job

The `type-check` job performs static type analysis to verify type hints throughout the codebase using the `ty` type checker.

```mermaid
graph LR
    Setup["Python 3.12 + uv setup"]
    Dependencies["uv sync --dev"]
    TypeCheck["uvx ty check"]
    Exclude["--exclude 'tests/llm/clients/**/*.py'"]
    
    Setup --> Dependencies
    Dependencies --> TypeCheck
    TypeCheck --> Exclude
    
    Exclude --> Result["Type Safety Validated"]
```

The type checker excludes integration test files under `tests/llm/clients/` [.github/workflows/ci.yml:66]() as these contain runtime-dependent code for external API testing. The main SDK code in `memori/` must maintain full type safety, with all public APIs requiring type hints as specified in the code standards [CONTRIBUTING.md:213]().

**Sources:** [.github/workflows/ci.yml:51-66](), [CONTRIBUTING.md:213]()

### Test Job

The `test` job executes the pytest test suite with coverage reporting. Unlike other jobs, this uses a matrix strategy to test across multiple Python versions.

```mermaid
graph TB
    Matrix["Matrix Strategy"]
    
    subgraph "Python 3.10"
        Setup310["uv python install 3.10"]
        Deps310["uv sync --dev"]
        Test310["uv run pytest"]
        Skip310["Skip Codecov upload"]
    end
    
    subgraph "Python 3.11"
        Setup311["uv python install 3.11"]
        Deps311["uv sync --dev"]
        Test311["uv run pytest"]
        Skip311["Skip Codecov upload"]
    end
    
    subgraph "Python 3.12"
        Setup312["uv python install 3.12"]
        Deps312["uv sync --dev"]
        Test312["uv run pytest"]
        Upload312["Upload to Codecov<br/>codecov/codecov-action@v4"]
    end
    
    Matrix --> Setup310 & Setup311 & Setup312
    Setup310 --> Deps310 --> Test310 --> Skip310
    Setup311 --> Deps311 --> Test311 --> Skip311
    Setup312 --> Deps312 --> Test312 --> Upload312
```

**Coverage Upload Logic:** Only Python 3.12 uploads coverage data to Codecov [.github/workflows/ci.yml:90-91]() using the condition `if: matrix.python-version == '3.12'`. This prevents duplicate coverage reports while ensuring the pipeline validates compatibility across all supported Python versions (3.10, 3.11, 3.12).

The pytest execution generates three coverage artifacts:
- Terminal summary output
- HTML report in `htmlcov/` directory
- XML report in `coverage.xml` for Codecov

The coverage XML file is uploaded using `codecov/codecov-action@v4` [.github/workflows/ci.yml:91]() with `fail_ci_if_error: false` [.github/workflows/ci.yml:94]() to prevent Codecov service issues from blocking the pipeline.

**Sources:** [.github/workflows/ci.yml:68-95](), [CONTRIBUTING.md:143-154]()

## Matrix Testing Strategy

The test job employs a matrix strategy to ensure broad Python version compatibility, as Memori targets Python 3.10+ environments [CONTRIBUTING.md:13]().

| Python Version | Purpose | Coverage Upload |
|----------------|---------|-----------------|
| **3.10** | Minimum supported version validation | No |
| **3.11** | Intermediate version compatibility | No |
| **3.12** | Recommended version, coverage reporting | Yes |

The matrix configuration is defined at [.github/workflows/ci.yml:70-72]():

```yaml
strategy:
  matrix:
    python-version: ["3.10", "3.11", "3.12"]
```

Each matrix job runs independently in parallel, testing the full test suite against a different Python interpreter. This ensures that:

1. Modern type hints and syntax work across all versions
2. Dependencies resolve correctly for each Python version
3. Runtime behavior is consistent across versions
4. Regressions affecting specific Python versions are caught early

**Sources:** [.github/workflows/ci.yml:70-72](), [CONTRIBUTING.md:13]()

## Quality Gates

All four jobs (`lint`, `security`, `type-check`, `test`) must pass before a pull request can be merged. This enforces a multi-layered quality assurance approach:

### Quality Gate Enforcement Matrix

| Gate | Tool | Scope | Failure Threshold |
|------|------|-------|-------------------|
| **Code Style** | Ruff format | All Python files | Any formatting deviation |
| **Linting** | Ruff check | All Python files | Any lint violations |
| **Security** | Bandit | `memori/` source code | Medium/High severity issues |
| **Dependencies** | pip-audit | All dependencies | Advisory (warnings only) |
| **Type Safety** | ty | `memori/` (excluding integration tests) | Any type errors |
| **Unit Tests** | pytest | All test files | Any test failure |
| **Coverage** | pytest-cov | All source files | Advisory (no minimum enforced) |

The security and coverage gates use advisory modes to prevent external factors from blocking development:
- **pip-audit** uses `continue-on-error: true` to report dependency vulnerabilities without blocking
- **Codecov** uses `fail_ci_if_error: false` to prevent service outages from blocking merges

**Sources:** [.github/workflows/ci.yml:1-95](), [CONTRIBUTING.md:177-214]()

## Dependency Management with UV

The pipeline leverages UV for fast, reproducible dependency resolution across all jobs. UV is significantly faster than pip and provides hash-verified installations.

### UV Installation and Usage Flow

```mermaid
graph LR
    Install["astral-sh/setup-uv@v4<br/>Install UV"]
    Python["uv python install X.XX<br/>Install Python interpreter"]
    Sync["uv sync --dev<br/>Install from uv.lock"]
    Run["uv run <command><br/>Execute in venv"]
    
    Install --> Python
    Python --> Sync
    Sync --> Run
```

Every job follows this identical setup sequence:

1. **Install UV**: Uses the official `astral-sh/setup-uv@v4` GitHub Action
2. **Install Python**: Uses `uv python install` to provision the target Python version
3. **Sync Dependencies**: Uses `uv sync --dev` to install dependencies from [uv.lock]() with hash verification
4. **Execute Commands**: Uses `uv run` prefix to execute commands in the UV-managed virtual environment

The `--dev` flag includes development dependencies (pytest, ruff, bandit, etc.) that are specified in the `[dependency-groups]` section of [pyproject.toml](). The lockfile ensures that all CI jobs use identical dependency versions as local development.

**Sources:** [.github/workflows/ci.yml:14-22](), [CONTRIBUTING.md:22-29]()

## Integration with Local Development

The CI pipeline mirrors local development commands documented in [CONTRIBUTING.md](), ensuring developers can reproduce CI failures locally.

### CI/Local Command Parity

| CI Job | CI Command | Local Equivalent | Purpose |
|--------|------------|------------------|---------|
| **lint** | `uv run ruff check .` | `make lint` | Code linting |
| **lint** | `uv run ruff format --check .` | `make format` | Code formatting |
| **security** | `uv run bandit -r memori -ll -ii` | `make security` | Security scan |
| **security** | `uv run pip-audit --require-hashes --disable-pip` | `make security` | Dependency audit |
| **type-check** | `uvx ty check --exclude 'tests/llm/clients/**/*.py'` | Manual `uvx ty check` | Type checking |
| **test** | `uv run pytest` | `make test` | Unit tests |

Developers can run these commands locally before pushing to catch issues early. The Make targets provide convenience wrappers around the UV commands for Docker-based development workflows.

### Pre-commit Hook Integration

The repository includes optional pre-commit hooks that automatically run formatting and linting on commit:

```bash
# One-time setup
uv run pre-commit install

# Manual execution
uv run pre-commit run --all-files
```

These hooks execute the same Ruff commands as the CI pipeline, preventing formatting issues from reaching CI. However, pre-commit hooks are optional - the CI pipeline is the canonical enforcement point.

**Sources:** [CONTRIBUTING.md:59-109](), [CONTRIBUTING.md:196-206]()

## Trigger Configuration

The pipeline executes on two types of Git events, defined at [.github/workflows/ci.yml:3-7]():

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

| Event Type | Branches | Purpose |
|------------|----------|---------|
| **push** | `main` | Validate commits merged to main branch |
| **pull_request** | `main` | Validate proposed changes before merge |

This configuration ensures:
- All pull requests are validated before review
- The main branch remains in a passing state
- Integration issues are caught before deployment
- Matrix tests validate Python compatibility on every change

**Sources:** [.github/workflows/ci.yml:3-7]()

## Distribution Pipeline

While the current CI configuration focuses on quality gates, the distribution pipeline is implied by the project structure. Successful CI runs on `main` branch enable manual or automated publishing to PyPI.

The build process creates distribution artifacts:
- **Wheel** (`.whl`): Binary distribution for fast installation
- **Source Distribution** (`.tar.gz`): Source code archive for pip

These are built using modern Python packaging standards defined in [pyproject.toml]() and published to PyPI, enabling installation via:

```bash
pip install memori
```

The Docker development environment and Make targets [CONTRIBUTING.md:268-271]() are **not** included in the PyPI package - they exist solely for development and CI purposes.

**Sources:** [CONTRIBUTING.md:268-271]()

## Testing Infrastructure in CI

The CI test job runs unit tests only, using mocked external dependencies. Integration tests requiring real databases and LLM API keys are **not** executed in CI.

### Test Separation Strategy

| Test Type | Execution Location | Requirements | CI Status |
|-----------|-------------------|--------------|-----------|
| **Unit Tests** | CI + Local | Mocks only | ✅ Runs in CI |
| **Integration Tests** | Local only | Docker + API keys | ❌ Local only |

Unit tests execute quickly in CI without external dependencies:

```bash
uv run pytest  # Runs unit tests with mocks
```

Integration tests require Docker services (PostgreSQL, MySQL, MongoDB) and real API keys for LLM providers (OpenAI, Anthropic, Google), so they must be run locally:

```bash
# Local only - requires Docker and API keys
make init-postgres
make run-integration FILE=tests/llm/clients/oss/openai/sync.py
```

This separation keeps CI fast while ensuring comprehensive testing is available for developers with the appropriate infrastructure.

**Sources:** [CONTRIBUTING.md:111-154](), [.github/workflows/ci.yml:86-87]()

## Runner Configuration

All jobs execute on GitHub-hosted `ubuntu-latest` runners [.github/workflows/ci.yml:11,32,52,69](), providing:
- Ubuntu 22.04 LTS environment
- 2-core CPU, 7GB RAM
- Pre-installed Docker
- Ephemeral, clean environment per run

The consistent Ubuntu environment ensures reproducible builds and eliminates platform-specific issues. The runners are suitable for the SDK's minimal runtime dependencies, with tests completing in minutes.

**Sources:** [.github/workflows/ci.yml:11,32,52,69]()

---

# Page: Code Quality and Security

# Code Quality and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)

</details>



This document covers the code quality tools, security scanning mechanisms, and development standards enforced in the Memori codebase. It details the linting, formatting, type checking, and security auditing systems used both locally and in continuous integration.

For information about the overall testing strategy, see [Testing](#9.3). For details on the CI/CD pipeline architecture, see [CI/CD Pipeline](#9.4). For contributing guidelines and development workflow, see [Contributing](#9.1).

---

## Code Quality Enforcement Architecture

The Memori project employs a multi-layered code quality enforcement strategy that operates at three checkpoints: pre-commit hooks, local development commands, and CI/CD gates. This ensures code quality is maintained consistently across all contributions.

```mermaid
graph TD
    DEV["Developer<br/>Local Machine"]
    
    subgraph "Local Enforcement"
        PRECOMMIT["pre-commit hooks<br/>.pre-commit-config.yaml"]
        RUFF_FORMAT["uv run ruff format ."]
        RUFF_LINT["uv run ruff check ."]
        BANDIT["uv run bandit -r memori -ll -ii"]
        TY["uvx ty check"]
    end
    
    subgraph "Git Repository"
        COMMIT["git commit"]
        PUSH["git push"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        LINT_JOB["lint job<br/>ruff check & format"]
        SECURITY_JOB["security job<br/>bandit & pip-audit"]
        TYPE_JOB["type-check job<br/>ty check"]
        TEST_JOB["test job<br/>pytest"]
    end
    
    subgraph "Outcomes"
        PASS["✓ Merge Approved"]
        FAIL["✗ Must Fix"]
    end
    
    DEV --> PRECOMMIT
    PRECOMMIT --> RUFF_FORMAT
    PRECOMMIT --> RUFF_LINT
    
    DEV --> RUFF_FORMAT
    DEV --> RUFF_LINT
    DEV --> BANDIT
    DEV --> TY
    
    RUFF_FORMAT --> COMMIT
    RUFF_LINT --> COMMIT
    BANDIT --> COMMIT
    TY --> COMMIT
    
    COMMIT --> PUSH
    
    PUSH --> LINT_JOB
    PUSH --> SECURITY_JOB
    PUSH --> TYPE_JOB
    PUSH --> TEST_JOB
    
    LINT_JOB --> PASS
    LINT_JOB --> FAIL
    SECURITY_JOB --> PASS
    SECURITY_JOB --> FAIL
    TYPE_JOB --> PASS
    TYPE_JOB --> FAIL
    TEST_JOB --> PASS
    TEST_JOB --> FAIL
```

**Sources:** [CONTRIBUTING.md:177-195](), [.github/workflows/ci.yml:10-67]()

---

## Ruff: Linting and Formatting

Ruff is used as the primary linting and formatting tool, providing fast Python code quality checks. It is configured in `pyproject.toml` and enforces PEP 8 compliance with Black-compatible formatting.

### Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| Line length | 88 characters | Black-compatible formatting standard |
| Target version | Python 3.10+ | Modern syntax support with type hints |
| Format style | Black-compatible | Consistent with Python community standards |

### Ruff Commands

```bash
# Format code (auto-fixes formatting issues)
uv run ruff format .

# Check linting (reports issues)
uv run ruff check .

# Auto-fix linting issues where possible
uv run ruff check --fix .
```

### CI Enforcement

The `lint` job in the CI pipeline runs both ruff checks:

```mermaid
graph LR
    CHECKOUT["actions/checkout@v4"]
    INSTALL_UV["astral-sh/setup-uv@v4"]
    PYTHON["uv python install 3.12"]
    SYNC["uv sync --dev"]
    LINT["uv run ruff check ."]
    FORMAT["uv run ruff format --check ."]
    
    CHECKOUT --> INSTALL_UV
    INSTALL_UV --> PYTHON
    PYTHON --> SYNC
    SYNC --> LINT
    SYNC --> FORMAT
```

The `--check` flag in the format step ensures formatting is correct without modifying files. If formatting violations are detected, the CI job fails.

**Sources:** [CONTRIBUTING.md:177-190](), [.github/workflows/ci.yml:10-28]()

---

## Type Checking

Static type analysis is performed using `ty`, which validates type hints across the codebase. All public APIs must have type hints to ensure type safety and improve developer experience.

### Type Checking Exclusions

Integration test files are excluded from type checking as they frequently use dynamic configurations and mock objects:

```bash
uvx ty check --exclude 'tests/llm/clients/**/*.py'
```

### CI Type Check Job

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant UV as uv Package Manager
    participant TY as ty Type Checker
    participant CODE as Codebase
    
    GHA->>UV: Install uv (astral-sh/setup-uv@v4)
    GHA->>UV: uv python install 3.12
    GHA->>UV: uv sync --dev
    UV-->>GHA: Dependencies installed
    GHA->>TY: uvx ty check --exclude tests/llm/clients/**/*.py
    TY->>CODE: Analyze type hints
    CODE-->>TY: Type validation results
    TY-->>GHA: Pass/Fail status
```

The type checker validates:
- All type annotations are consistent
- Function signatures match their implementations
- Return types are correctly specified
- Generic types are properly parameterized

**Sources:** [.github/workflows/ci.yml:51-66](), [CONTRIBUTING.md:210-214]()

---

## Security Scanning

Memori employs two complementary security tools: Bandit for source code vulnerability scanning and pip-audit for dependency vulnerability checking.

### Bandit: Source Code Security

Bandit scans the `memori/` source directory for common security issues in Python code, focusing on medium to high severity findings.

**Command:**
```bash
uv run bandit -r memori -ll -ii
```

**Flags:**
| Flag | Meaning | Purpose |
|------|---------|---------|
| `-r memori` | Recursive scan | Analyze all files in memori/ directory |
| `-ll` | Low confidence threshold | Report only medium-high confidence findings |
| `-ii` | Ignore info severity | Focus on meaningful security issues |

**Detected Issues:**
- Hardcoded passwords or secrets
- SQL injection vulnerabilities
- Shell injection risks
- Insecure randomness
- Dangerous imports (e.g., `pickle`, `subprocess` misuse)

### pip-audit: Dependency Vulnerabilities

The `pip-audit` tool scans installed dependencies for known CVEs and security advisories.

**Command:**
```bash
uv run pip-audit --require-hashes --disable-pip
```

**Flags:**
| Flag | Meaning | Purpose |
|------|---------|---------|
| `--require-hashes` | Enforce hash verification | Ensure package integrity |
| `--disable-pip` | Skip pip itself | Avoid false positives from pip updates |

This job uses `continue-on-error: true` in CI because dependency vulnerabilities may be in transitive dependencies beyond immediate control, and should not block urgent fixes.

### Security CI Job Architecture

```mermaid
graph TB
    TRIGGER["Pull Request or Push"]
    
    subgraph "security job"
        SETUP["Setup:<br/>- checkout@v4<br/>- setup-uv@v4<br/>- uv python install 3.12<br/>- uv sync --dev"]
        
        BANDIT["Bandit Scan<br/>uv run bandit -r memori -ll -ii"]
        AUDIT["Dependency Audit<br/>uv run pip-audit --require-hashes --disable-pip"]
        
        BANDIT_RESULT{"Bandit<br/>Pass?"}
        AUDIT_RESULT{"pip-audit<br/>Pass?"}
        
        SETUP --> BANDIT
        SETUP --> AUDIT
        
        BANDIT --> BANDIT_RESULT
        AUDIT --> AUDIT_RESULT
        
        BANDIT_RESULT -->|Fail| BLOCK["✗ Block Merge"]
        BANDIT_RESULT -->|Pass| CONTINUE1["Continue"]
        
        AUDIT_RESULT -->|Fail| WARN["⚠ Warning Only"]
        AUDIT_RESULT -->|Pass| CONTINUE2["Continue"]
    end
    
    TRIGGER --> SETUP
```

**Sources:** [.github/workflows/ci.yml:30-49](), [CONTRIBUTING.md:73-76](), [CONTRIBUTING.md:191-194]()

---

## Sensitive File Management

The `.gitignore` file is configured to prevent accidental commits of sensitive information and credentials.

### Protected File Categories

| Category | Patterns | Risk Mitigated |
|----------|----------|----------------|
| Environment variables | `.env` | API keys, database credentials |
| Google credentials | `google-credentials.json` | Service account keys |
| Certificates | `*.pem`, `*.key` | Private keys, SSL certificates |
| Database files | `*.db`, `*.db-journal` | SQLite databases with user data |
| Integration tests | `tests/llm/clients/oss/openai/async_integration.py` | Files with embedded credentials |
| Examples | `tests/examples/*` | Development artifacts |

### Critical Exclusions

```
.env
google-credentials.json
*.pem
*.key
tests/llm/clients/oss/openai/async_integration.py
```

These patterns ensure that no credentials, connection strings, or API keys are accidentally committed to the repository.

**Sources:** [.gitignore:31-55]()

---

## Code Standards

The Memori project follows strict code standards to ensure consistency, readability, and maintainability.

### Core Standards

| Standard | Specification | Rationale |
|----------|---------------|-----------|
| PEP 8 compliance | Required | Python community standard |
| Line length | 88 characters | Black-compatible, readable |
| Python version | 3.10+ syntax | Modern type hints, pattern matching |
| Type hints | All public APIs | Type safety, IDE support |
| Code philosophy | KISS, YAGNI | Simple, maintainable code |
| Comments | Minimal, self-documenting code | Code clarity over documentation |

### Type Hint Requirements

All public APIs must include type annotations:

```python
# ✓ Correct - full type hints
def recall(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
    ...

# ✗ Incorrect - missing type hints
def recall(self, query, limit=10):
    ...
```

### Simplicity Principles

The codebase prioritizes:
- **KISS (Keep It Simple, Stupid):** Lean, straightforward implementations
- **YAGNI (You Aren't Gonna Need It):** Avoid over-engineering
- **Self-documenting code:** Clear naming over excessive comments

**Sources:** [CONTRIBUTING.md:208-216]()

---

## Pre-commit Hooks

Pre-commit hooks automatically enforce code quality before commits reach the repository, catching issues early in the development cycle.

### Installation

```bash
# One-time setup
uv run pre-commit install

# Manual execution (all files)
uv run pre-commit run --all-files
```

### Hook Workflow

```mermaid
sequenceDiagram
    participant DEV as Developer
    participant GIT as git commit
    participant HOOK as pre-commit
    participant RUFF as Ruff
    participant CODE as Staged Files
    
    DEV->>GIT: Execute git commit
    GIT->>HOOK: Trigger pre-commit hooks
    
    HOOK->>RUFF: Run ruff format
    RUFF->>CODE: Format staged files
    CODE-->>RUFF: Formatting complete
    
    HOOK->>RUFF: Run ruff check
    RUFF->>CODE: Lint staged files
    CODE-->>RUFF: Linting results
    
    alt All checks pass
        RUFF-->>HOOK: ✓ Pass
        HOOK-->>GIT: Allow commit
        GIT-->>DEV: Commit successful
    else Checks fail
        RUFF-->>HOOK: ✗ Fail
        HOOK-->>GIT: Block commit
        GIT-->>DEV: Fix issues and retry
    end
```

Pre-commit hooks prevent commits with formatting or linting issues, ensuring all committed code meets quality standards before reaching code review.

**Sources:** [CONTRIBUTING.md:196-206]()

---

## Local Development Commands

Developers can run all quality checks locally before pushing, matching the CI environment exactly.

### Command Reference

```bash
# Format code
uv run ruff format .

# Check linting
uv run ruff check .

# Auto-fix linting issues
uv run ruff check --fix .

# Run security scan
uv run bandit -r memori -ll -ii

# Check dependency vulnerabilities
uv run pip-audit --require-hashes --disable-pip || true

# Type checking
uvx ty check --exclude 'tests/llm/clients/**/*.py'

# Run all tests with coverage
uv run pytest --cov=memori
```

### Docker Development Commands

For containerized development:

```bash
# Format code
make format

# Check linting
make lint

# Run security scans
make security
```

The Makefile wraps `uv` commands for consistency between local and Docker environments.

**Sources:** [CONTRIBUTING.md:60-76](), [CONTRIBUTING.md:96-108]()

---

## CI/CD Quality Gates

All quality checks must pass before code can be merged. The CI pipeline runs four parallel jobs that enforce different aspects of code quality.

### CI Job Matrix

```mermaid
graph TB
    PR["Pull Request<br/>or Push to main"]
    
    subgraph "Parallel Jobs"
        LINT["lint<br/>Python 3.12"]
        SECURITY["security<br/>Python 3.12"]
        TYPE["type-check<br/>Python 3.12"]
        TEST["test<br/>Matrix: 3.10, 3.11, 3.12"]
    end
    
    subgraph "lint Checks"
        LINT_CHECK["uv run ruff check ."]
        FORMAT_CHECK["uv run ruff format --check ."]
    end
    
    subgraph "security Checks"
        BANDIT_CHECK["uv run bandit -r memori -ll -ii"]
        AUDIT_CHECK["uv run pip-audit<br/>(continue-on-error)"]
    end
    
    subgraph "type-check Checks"
        TY_CHECK["uvx ty check --exclude tests/llm/clients/**/*.py"]
    end
    
    subgraph "test Checks"
        PYTEST["uv run pytest"]
        COVERAGE["Upload to Codecov<br/>(only Python 3.12)"]
    end
    
    PR --> LINT
    PR --> SECURITY
    PR --> TYPE
    PR --> TEST
    
    LINT --> LINT_CHECK
    LINT --> FORMAT_CHECK
    
    SECURITY --> BANDIT_CHECK
    SECURITY --> AUDIT_CHECK
    
    TYPE --> TY_CHECK
    
    TEST --> PYTEST
    PYTEST --> COVERAGE
```

### Job Specifications

| Job | Python Version | Must Pass | Checks |
|-----|----------------|-----------|--------|
| `lint` | 3.12 | Yes | Ruff linting and formatting |
| `security` | 3.12 | Bandit: Yes<br/>pip-audit: No | Source code security, dependency vulnerabilities |
| `type-check` | 3.12 | Yes | Type hint validation |
| `test` | 3.10, 3.11, 3.12 | Yes | Unit tests with coverage |

Only the Python 3.12 test run uploads coverage to Codecov to avoid duplicate reports.

**Sources:** [.github/workflows/ci.yml:1-95]()

---

## Security Best Practices

Beyond automated scanning, the Memori project follows security best practices in its architecture and development workflow.

### Credential Management

1. **Never commit credentials:** All API keys and connection strings must be in environment variables
2. **Use .env files locally:** Copy `.env.example` and populate with local credentials
3. **CI secrets:** Use GitHub Actions secrets for CI/CD credentials

### Dependency Security

1. **Minimal dependencies:** Memori SDK has minimal runtime dependencies to reduce attack surface
2. **Development-only dependencies:** LLM clients and database drivers are in `[dependency-groups]`, not required at runtime
3. **Regular audits:** `pip-audit` runs on every CI build to catch new CVEs

### Sensitive Data Handling

1. **Database encryption:** Support for encrypted connections (SSL/TLS)
2. **No data logging:** Memori does not log user messages or sensitive data
3. **Local storage:** All data remains in the user's database, not sent to third parties (except Advanced Augmentation API)

### Advanced Augmentation API Security

The Advanced Augmentation service requires:
- API key authentication (`MEMORI_API_KEY` environment variable)
- Rate limiting (IP-based for free tier, key-based for authenticated)
- No data retention: Conversations are processed and discarded

**Sources:** [CONTRIBUTING.md:44-46](), [.gitignore:31-55](), [docs/advanced-augmentation.md:1-109]()

---

## Quality Metrics

The project maintains high code quality standards measurable through automated tooling.

### Coverage Requirements

Test coverage is tracked via Codecov with reports generated for every CI run. While no strict minimum is enforced, the goal is comprehensive coverage of:
- Core functionality in `memori/__init__.py`
- Storage adapters in `memori/storage/`
- LLM integrations in `memori/llm/`
- Memory augmentation in `memori/memory/`

### Continuous Monitoring

| Metric | Tool | Frequency |
|--------|------|-----------|
| Linting violations | Ruff | Every commit |
| Security issues | Bandit | Every commit |
| Dependency CVEs | pip-audit | Every commit |
| Type errors | ty | Every commit |
| Test coverage | pytest + Codecov | Every commit |

**Sources:** [.github/workflows/ci.yml:86-94](), [CONTRIBUTING.md:143-154]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memori/__init__.py](memori/__init__.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [pyproject.toml](pyproject.toml)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



This section provides comprehensive API documentation for the Memori SDK, covering core classes, methods, and interfaces. The API Reference is organized into four main subsections: the central `Memori` class ([10.1](#10.1)), LLM provider adapters ([10.2](#10.2)), storage management ([10.3](#10.3)), and configuration ([10.4](#10.4)).

For conceptual explanations of how these components work together, see [Core Concepts](#3). For integration guides with specific LLM providers and databases, see [LLM Integrations](#4) and [Database Integrations](#5).

---

## API Organization

The Memori SDK is organized around a **facade pattern** where the `Memori` class serves as the primary entry point for all operations. The API surface is intentionally minimal to reduce cognitive overhead while providing access to advanced features through nested properties and managers.

### Module Structure

```mermaid
graph TD
    ROOT["memori/"]
    INIT["__init__.py<br/>(Memori class)"]
    CONFIG["_config.py<br/>(Config class)"]
    EXCEPTIONS["_exceptions.py<br/>(QuotaExceededError)"]
    
    LLM["llm/"]
    LLM_PROVIDERS["_providers.py<br/>(OpenAi, Anthropic, etc.)"]
    LLM_ADAPTERS["adapters/"]
    
    MEMORY["memory/"]
    AUGMENT["augmentation.py<br/>(Manager)"]
    RECALL["recall.py<br/>(Recall)"]
    
    STORAGE["storage/"]
    STORAGE_MGR["Manager class"]
    STORAGE_ADAPTERS["adapters/"]
    
    ROOT --> INIT
    ROOT --> CONFIG
    ROOT --> EXCEPTIONS
    ROOT --> LLM
    ROOT --> MEMORY
    ROOT --> STORAGE
    
    LLM --> LLM_PROVIDERS
    LLM --> LLM_ADAPTERS
    
    MEMORY --> AUGMENT
    MEMORY --> RECALL
    
    STORAGE --> STORAGE_MGR
    STORAGE --> STORAGE_ADAPTERS
```

**Sources:** [memori/__init__.py:1-92]()

### Primary API Components

| Component | Class | Module | Purpose |
|-----------|-------|--------|---------|
| **Core Orchestrator** | `Memori` | `memori/__init__.py` | Central facade for all SDK operations |
| **Configuration** | `Config` | `memori/_config.py` | Attribution, session, and system settings |
| **LLM Providers** | `OpenAi`, `Anthropic`, `Google`, `XAi`, `LangChain`, `PydanticAi` | `memori.llm._providers` | LLM client registration and wrapping |
| **Storage Management** | `Manager` | `memori.storage` | Database connection and schema management |
| **Augmentation** | `Manager` | `memori.memory.augmentation` | Background memory enhancement |
| **Recall API** | `Recall` | `memori.memory.recall` | Semantic memory search |
| **Exceptions** | `QuotaExceededError` | `memori._exceptions` | Custom exception types |

**Sources:** [memori/__init__.py:1-92](), [README.md:1-285]()

---

## API Instantiation and Lifecycle

The following diagram maps the conceptual workflow to concrete code entities in the SDK:

```mermaid
graph LR
    subgraph "Instantiation"
        CONN["db_connection_factory<br/>(Callable)"]
        INIT["Memori(conn=factory)"]
        CONFIG_OBJ["config: Config"]
        STORAGE_MGR["config.storage:<br/>StorageManager"]
        AUGMENT_MGR["config.augmentation:<br/>AugmentationManager"]
    end
    
    subgraph "Attribution Setup"
        ATTR["attribution(entity_id,<br/>process_id)"]
        ENTITY["config.entity_id"]
        PROCESS["config.process_id"]
    end
    
    subgraph "Session Management"
        NEW_SESS["new_session()"]
        SET_SESS["set_session(id)"]
        SESS_ID["config.session_id:<br/>UUID"]
    end
    
    subgraph "LLM Registration"
        REGISTER["provider.register(client)"]
        OPENAI["openai: OpenAi"]
        ANTHROPIC["anthropic: Anthropic"]
        GOOGLE["google: Google"]
        XAI["xai: XAi"]
        LANGCHAIN["langchain: LangChain"]
        PYDANTIC["pydantic_ai: PydanticAi"]
    end
    
    subgraph "Memory Operations"
        RECALL["recall(query, limit)"]
        BUILD["config.storage.build()"]
    end
    
    CONN --> INIT
    INIT --> CONFIG_OBJ
    CONFIG_OBJ --> STORAGE_MGR
    CONFIG_OBJ --> AUGMENT_MGR
    
    INIT --> ATTR
    ATTR --> ENTITY
    ATTR --> PROCESS
    
    INIT --> NEW_SESS
    INIT --> SET_SESS
    NEW_SESS --> SESS_ID
    SET_SESS --> SESS_ID
    
    INIT --> OPENAI
    INIT --> ANTHROPIC
    INIT --> GOOGLE
    INIT --> XAI
    INIT --> LANGCHAIN
    INIT --> PYDANTIC
    OPENAI --> REGISTER
    ANTHROPIC --> REGISTER
    GOOGLE --> REGISTER
    XAI --> REGISTER
    LANGCHAIN --> REGISTER
    PYDANTIC --> REGISTER
    
    INIT --> RECALL
    STORAGE_MGR --> BUILD
```

**Sources:** [memori/__init__.py:33-92](), [README.md:116-150]()

### Initialization Pattern

The `Memori` class accepts a connection factory as its primary constructor argument. This factory can be:

- **Callable**: A function returning a database connection (recommended)
- **Connection object**: Direct database connection
- **Session factory**: SQLAlchemy `sessionmaker` instance
- **None**: Attempts to use `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable

**Code location:** [memori/__init__.py:34-61]()

---

## Core API Flow

The following sequence diagram shows how natural language operations map to method calls and internal state transitions:

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant MEMORI as "Memori instance"
    participant CONFIG as "Config object"
    participant STORAGE as "StorageManager"
    participant PROVIDER as "LLM Provider"
    participant RECALL_API as "Recall instance"
    
    Note over USER,RECALL_API: Initialization Phase
    USER->>MEMORI: Memori(conn=factory)
    MEMORI->>CONFIG: Creates Config()
    MEMORI->>STORAGE: StorageManager(config).start(conn)
    MEMORI->>PROVIDER: Initializes provider instances
    
    Note over USER,RECALL_API: Attribution Phase
    USER->>MEMORI: .attribution(entity_id, process_id)
    MEMORI->>CONFIG: Sets config.entity_id
    MEMORI->>CONFIG: Sets config.process_id
    MEMORI-->>USER: Returns self (fluent)
    
    Note over USER,RECALL_API: Session Management
    USER->>MEMORI: .new_session()
    MEMORI->>CONFIG: Generates new UUID
    MEMORI->>CONFIG: config.reset_cache()
    MEMORI-->>USER: Returns self (fluent)
    
    Note over USER,RECALL_API: LLM Registration
    USER->>PROVIDER: .register(client)
    PROVIDER->>PROVIDER: Wraps client methods
    PROVIDER-->>USER: Returns wrapped client
    
    Note over USER,RECALL_API: Memory Recall
    USER->>MEMORI: .recall(query, limit)
    MEMORI->>RECALL_API: Creates Recall(config)
    RECALL_API->>RECALL_API: search_facts(query, limit)
    RECALL_API-->>USER: Returns search results
```

**Sources:** [memori/__init__.py:33-92](), [README.md:64-165]()

---

## Method Signatures and Return Types

### Memori Class Public API

```python
class Memori:
    def __init__(self, conn: Callable[[], Any] | Any | None = None) -> None
    
    def attribution(
        self, 
        entity_id: str | None = None, 
        process_id: str | None = None
    ) -> Memori  # Returns self for chaining
    
    def new_session(self) -> Memori  # Returns self for chaining
    
    def set_session(self, id: UUID) -> Memori  # Returns self for chaining
    
    def recall(self, query: str, limit: int = 5) -> list
```

**Constraints:**
- `entity_id`: Maximum 100 characters
- `process_id`: Maximum 100 characters
- `query`: String representation of semantic search query
- `limit`: Number of results to return (default: 5)

**Code location:** [memori/__init__.py:34-92]()

### Property Access Pattern

The `Memori` class exposes LLM providers as properties rather than methods:

```python
mem = Memori(conn=factory)

# Provider properties return provider adapter instances
mem.openai      # Returns LlmProviderOpenAi instance
mem.anthropic   # Returns LlmProviderAnthropic instance
mem.google      # Returns LlmProviderGoogle instance
mem.xai         # Returns LlmProviderXAi instance
mem.langchain   # Returns LlmProviderLangChain instance
mem.pydantic_ai # Returns LlmProviderPydanticAi instance
```

**Code location:** [memori/__init__.py:46-51]()

**Sources:** [memori/__init__.py:33-92]()

---

## Configuration Object Structure

The `Config` object maintains all runtime state and is accessible via `mem.config`:

| Property | Type | Description |
|----------|------|-------------|
| `entity_id` | `str \| None` | Current entity attribution |
| `process_id` | `str \| None` | Current process attribution |
| `session_id` | `UUID` | Current session identifier |
| `api_key` | `str \| None` | Advanced Augmentation API key |
| `enterprise` | `bool` | Enterprise mode flag |
| `storage` | `StorageManager` | Storage management interface |
| `augmentation` | `AugmentationManager` | Augmentation management interface |

### Environment Variable Mapping

| Environment Variable | Config Property | Default |
|---------------------|-----------------|---------|
| `MEMORI_API_KEY` | `config.api_key` | `None` |
| `MEMORI_ENTERPRISE` | `config.enterprise` | `False` |
| `MEMORI_COCKROACHDB_CONNECTION_STRING` | Used for default connection | N/A |

**Code location:** [memori/__init__.py:35-44]()

**Sources:** [memori/__init__.py:33-61](), [README.md:229-233]()

---

## Fluent Interface Pattern

Several methods return `self` to enable method chaining:

```python
# Chained configuration
mem = (Memori(conn=factory)
    .attribution(entity_id="user-123", process_id="chatbot")
    .new_session())

# Equivalent sequential calls
mem = Memori(conn=factory)
mem.attribution(entity_id="user-123", process_id="chatbot")
mem.new_session()
```

**Methods supporting chaining:**
- `attribution(entity_id, process_id)`
- `new_session()`
- `set_session(id)`

**Code location:** [memori/__init__.py:63-88]()

**Sources:** [memori/__init__.py:63-88]()

---

## Exception Handling

### QuotaExceededError

The SDK defines a custom exception for quota limit violations:

```python
from memori import QuotaExceededError

try:
    # Operations that may hit quota limits
    mem.recall(query)
except QuotaExceededError as e:
    # Handle quota exceeded scenario
    print("Quota exceeded. Please upgrade or wait.")
```

This exception is raised when:
- Free tier IP-based rate limits are reached
- API key quota is exhausted
- Advanced Augmentation service is unavailable

**Code location:** [memori/_exceptions.py]()

**Sources:** [memori/__init__.py:19](), [README.md:221-246]()

---

## Type System and Type Hints

The Memori SDK is fully typed and includes a `py.typed` marker for type checker compatibility. Key type patterns:

### Connection Factory Types

```python
from typing import Any, Callable

# Accepted connection factory types:
Callable[[], Any]  # Function returning connection
Any                # Direct connection object
None               # Use environment variable
```

### Attribution Parameter Types

```python
# Both entity_id and process_id accept flexible types
def attribution(
    self,
    entity_id: str | int | None = None,  # Converted to string internally
    process_id: str | int | None = None   # Converted to string internally
) -> Memori
```

Internal conversion ensures type safety: [memori/__init__.py:64-77]()

**Sources:** [memori/__init__.py:12-14](), [memori/__init__.py:34-92](), [pyproject.toml:48]()

---

## Dependency Graph

```mermaid
graph TD
    MEMORI["Memori class"]
    CONFIG["Config"]
    STORAGE["StorageManager"]
    AUGMENT["AugmentationManager"]
    RECALL["Recall"]
    PROVIDERS["LLM Providers"]
    
    MEMORI --> CONFIG
    MEMORI --> PROVIDERS
    MEMORI --> RECALL
    CONFIG --> STORAGE
    CONFIG --> AUGMENT
    STORAGE --> CONFIG
    AUGMENT --> CONFIG
    RECALL --> CONFIG
    PROVIDERS --> CONFIG
    
    subgraph "External Dependencies"
        PSYCOPG["psycopg"]
        FAISS["faiss-cpu"]
        SENTENCE["sentence-transformers"]
        AIOHTTP["aiohttp"]
    end
    
    STORAGE --> PSYCOPG
    RECALL --> FAISS
    RECALL --> SENTENCE
    AUGMENT --> AIOHTTP
```

**Core Dependencies:**
- `psycopg[binary]>=3.1.0` - PostgreSQL driver with default connection support
- `faiss-cpu>=1.7.0` - Vector similarity search
- `sentence-transformers>=3.0.0` - Embedding generation
- `aiohttp>=3.9.0` - Async HTTP for Advanced Augmentation API

**Code location:** [pyproject.toml:29-40]()

**Sources:** [pyproject.toml:29-40](), [memori/__init__.py:16]()

---

## Common Usage Patterns

### Pattern 1: Basic Setup

```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql://...")
Session = sessionmaker(bind=engine)

mem = Memori(conn=Session)
mem.config.storage.build()  # Create/update schema
mem.attribution(entity_id="user-123", process_id="app")
```

**Code location:** [README.md:132-150]()

### Pattern 2: Environment-Based Connection

```python
import os

# Set environment variable
os.environ["MEMORI_COCKROACHDB_CONNECTION_STRING"] = "postgresql://..."

# Connection factory inferred from environment
mem = Memori()
```

**Code location:** [memori/__init__.py:53-61]()

### Pattern 3: Session Control

```python
# Auto-managed sessions (default)
mem = Memori(conn=factory)
mem.attribution(entity_id="user-123", process_id="app")
# Session created automatically

# Manual session control
session_id = mem.config.session_id
# ... perform operations ...
mem.new_session()  # Start new session
# ... perform more operations ...
mem.set_session(session_id)  # Return to previous session
```

**Code location:** [README.md:82-100](), [memori/__init__.py:81-88]()

**Sources:** [README.md:64-165](), [memori/__init__.py:33-92]()

---

## Navigation to Detailed API Documentation

For in-depth documentation of specific components:

- **Memori Class**: Complete method reference, constructor parameters, and advanced usage → [10.1](#10.1)
- **LLM Provider Adapters**: Registration methods, wrapper interfaces, and provider-specific details → [10.2](#10.2)
- **Storage Manager**: Schema management, connection handling, and database operations → [10.3](#10.3)
- **Configuration**: Config object properties, environment variables, and runtime settings → [10.4](#10.4)

**Sources:** [README.md:1-285]()

---

# Page: Memori Class

# Memori Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memori/__init__.py](memori/__init__.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [pyproject.toml](pyproject.toml)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



The `Memori` class is the primary entry point and main orchestrator for the Memori SDK. It initializes and coordinates all major subsystems including storage, augmentation, LLM integration, and memory recall. This class provides the public API for configuring attribution, managing sessions, registering LLM clients, and querying memories.

For LLM provider-specific integration details, see [LLM Provider Adapters](#10.2). For storage configuration, see [Storage Manager](#10.3). For detailed configuration options, see [Configuration](#10.4).

## Class Overview

The `Memori` class serves as the central coordinator that:
- Initializes the storage and augmentation subsystems
- Manages attribution (entity_id, process_id) and session state
- Provides LLM client registration through provider-specific registries
- Exposes the recall API for semantic search
- Offers text embedding utilities
- Implements context manager protocol for resource cleanup

Sources: [memori/__init__.py:72-171]()

## Class Diagram

```mermaid
classDiagram
    class Memori {
        +Config config
        +AugmentationManager augmentation
        +LlmRegistry llm
        +LlmProviderAgno agno
        +LlmProviderAnthropic anthropic
        +LlmProviderGoogle google
        +LlmProviderLangChain langchain
        +LlmProviderOpenAi openai
        +LlmProviderPydanticAi pydantic_ai
        +LlmProviderXAi xai
        
        +__init__(conn, debug_truncate)
        +attribution(entity_id, process_id)
        +new_session()
        +set_session(id)
        +recall(query, limit)
        +close()
        +embed_texts(texts, async_)
        +__enter__()
        +__exit__(exc_type, exc, tb)
    }
    
    class Config {
        +str api_key
        +bool enterprise
        +UUID session_id
        +str entity_id
        +str process_id
        +StorageManager storage
        +AugmentationManager augmentation
        +EmbeddingsConfig embeddings
    }
    
    class LlmRegistry {
        +Memori memori
        +register(client, ...)
    }
    
    class StorageManager {
        +start(conn)
        +build()
    }
    
    class AugmentationManager {
        +start(conn)
        +enqueue(input_data)
        +wait(timeout)
    }
    
    class Recall {
        +search_facts(query, limit)
    }
    
    Memori --> Config
    Memori --> LlmRegistry
    Memori --> StorageManager
    Memori --> AugmentationManager
    Memori --> Recall
    Config --> StorageManager
    Config --> AugmentationManager
```

Sources: [memori/__init__.py:72-171]()

## Initialization

### Constructor: `__init__(conn, debug_truncate)`

```python
def __init__(
    self,
    conn: Callable[[], Any] | Any | None = None,
    debug_truncate: bool = True,
)
```

Initializes a new Memori instance with database connection and configuration.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `conn` | `Callable[[], Any] \| Any \| None` | `None` | Connection factory or connection instance. If `None`, attempts to use `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable. |
| `debug_truncate` | `bool` | `True` | Whether to truncate long strings in debug logs. |

#### Connection Parameter Behavior

The `conn` parameter accepts multiple formats:

1. **Callable (Recommended)**: A function that returns a connection when called
   - Example: `lambda: sqlite3.connect("memori.db")`
   - Example: SQLAlchemy `sessionmaker` instance

2. **Connection Instance**: A direct connection object
   - Internally wrapped in a lambda for consistent handling

3. **None**: Uses `MEMORI_COCKROACHDB_CONNECTION_STRING` environment variable
   - Connects via `psycopg.connect()`
   - Raises `RuntimeError` if environment variable not set

Sources: [memori/__init__.py:73-111]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Memori as "Memori"
    participant Config as "Config"
    participant Storage as "StorageManager"
    participant Aug as "AugmentationManager"
    participant Registry as "LlmRegistry"
    
    Client->>Memori: __init__(conn, debug_truncate)
    Memori->>Config: Config()
    Memori->>Memori: Load MEMORI_API_KEY
    Memori->>Memori: Load MEMORI_ENTERPRISE
    Memori->>Memori: Generate session_id (uuid4)
    
    alt conn is None
        Memori->>Memori: _get_default_connection()
        Memori->>Memori: Check MEMORI_COCKROACHDB_CONNECTION_STRING
    end
    
    Memori->>Storage: StorageManager(config).start(conn)
    Memori->>Aug: AugmentationManager(config).start(conn)
    
    Memori->>Registry: LlmRegistry(self)
    Memori->>Memori: Initialize provider registries
    Note over Memori: agno, anthropic, google, langchain, openai, pydantic_ai, xai
    
    Memori-->>Client: Return Memori instance
```

Sources: [memori/__init__.py:73-101]()

## Attribution Management

### Method: `attribution(entity_id, process_id)`

```python
def attribution(self, entity_id=None, process_id=None):
```

Sets the attribution context for LLM interactions and memory storage. Attribution is required for Memori to create memories.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `entity_id` | `str \| None` | External identifier for the entity (user, agent, or thing). Maximum 100 characters. |
| `process_id` | `str \| None` | External identifier for the process (agent, workflow, or application). Maximum 100 characters. |

#### Returns

Returns `self` for method chaining.

#### Raises

- `RuntimeError`: If `entity_id` or `process_id` exceeds 100 characters.

#### Behavior

- Converts parameters to strings if not None
- Stores values in `self.config.entity_id` and `self.config.process_id`
- Both parameters are optional but at least one is recommended for memory creation
- Values are used to associate memories with entities and processes in the database

Sources: [memori/__init__.py:113-129]()

## Session Management

### Method: `new_session()`

```python
def new_session(self):
```

Creates a new session by generating a fresh UUID and resetting internal caches.

#### Returns

Returns `self` for method chaining.

#### Behavior

- Generates new `session_id` using `uuid4()`
- Calls `self.config.reset_cache()` to clear cached data
- Used to logically group LLM interactions into distinct conversations

Sources: [memori/__init__.py:131-134]()

### Method: `set_session(id)`

```python
def set_session(self, id):
```

Sets the session to a specific session ID, allowing restoration of previous sessions.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | `UUID \| str` | The session identifier to restore. |

#### Returns

Returns `self` for method chaining.

#### Behavior

- Assigns provided ID to `self.config.session_id`
- Does not reset cache (unlike `new_session()`)
- Used to continue or replay previous conversation contexts

Sources: [memori/__init__.py:136-138]()

### Session Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    
    Initialized: session_id = uuid4()
    Initialized: cache = empty
    
    Initialized --> NewSession: new_session()
    NewSession: session_id = uuid4()
    NewSession: cache = reset
    
    Initialized --> RestoreSession: set_session(id)
    RestoreSession: session_id = provided_id
    RestoreSession: cache = preserved
    
    NewSession --> NewSession: new_session()
    RestoreSession --> NewSession: new_session()
    NewSession --> RestoreSession: set_session(id)
    RestoreSession --> RestoreSession: set_session(id)
```

Sources: [memori/__init__.py:131-138]()

## Memory Recall

### Method: `recall(query, limit)`

```python
def recall(self, query: str, limit: int = 5):
```

Performs semantic search over stored entity facts using embeddings.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | Required | Natural language query to search for relevant facts. |
| `limit` | `int` | `5` | Maximum number of facts to return. |

#### Returns

Returns a list of `FactSearchResult` objects containing matched facts with similarity scores.

#### Behavior

- Creates a `Recall` instance with current configuration
- Delegates to `Recall.search_facts(query, limit)`
- Generates query embedding using configured embedding model
- Performs FAISS similarity search over stored fact embeddings
- Returns facts above configured relevance threshold

For detailed recall behavior, see [Recall API](#7.2).

Sources: [memori/__init__.py:140-141]()

## Text Embedding

### Method: `embed_texts(texts, async_)`

```python
def embed_texts(self, texts: str | list[str], *, async_: bool = False) -> Any:
```

Generates embeddings for provided text(s) using the configured embedding model.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `texts` | `str \| list[str]` | Required | Single text or list of texts to embed. |
| `async_` | `bool` | `False` | Whether to generate embeddings asynchronously. |

#### Returns

Returns embeddings as numpy arrays or appropriate async structure.

#### Behavior

- Uses embedding model from `self.config.embeddings.model`
- Delegates to `embed_texts()` function from `memori.embeddings`
- Default model: `sentence-transformers/all-mpnet-base-v2`
- Generates 768-dimensional vectors
- Synchronous by default, async available for batch processing

For detailed embedding behavior, see [Vector Search and Embeddings](#7.4).

Sources: [memori/__init__.py:164-170]()

## Resource Management

### Method: `close()`

```python
def close(self) -> None:
```

Closes the underlying storage connection/session, releasing database resources.

#### Behavior

- Retrieves storage adapter from `self.config.storage.adapter`
- Calls `adapter.close()` if adapter exists
- Suppresses exceptions during cleanup
- Important for long-running processes (web servers) to prevent connection leaks

Sources: [memori/__init__.py:143-156]()

### Context Manager Protocol

The `Memori` class implements the context manager protocol for automatic resource cleanup.

#### Method: `__enter__()`

```python
def __enter__(self) -> "Memori":
```

Returns `self` to support `with` statement.

Sources: [memori/__init__.py:158-159]()

#### Method: `__exit__(exc_type, exc, tb)`

```python
def __exit__(self, exc_type, exc, tb) -> None:
```

Automatically calls `close()` when exiting context.

Sources: [memori/__init__.py:161-162]()

#### Usage Pattern

```python
# Automatic cleanup
with Memori(conn=connection_factory) as mem:
    mem.attribution(entity_id="user123", process_id="agent")
    # ... perform operations ...
# Connection automatically closed here
```

## LLM Integration

### Attribute: `llm`

Type: `LlmRegistry`

The LLM registry provides the `register()` method for registering LLM clients.

#### Method: `llm.register(...)`

```python
def register(
    self,
    client=None,
    openai_chat=None,
    claude=None,
    gemini=None,
    xai=None,
    chatbedrock=None,
    chatgooglegenai=None,
    chatopenai=None,
    chatvertexai=None,
):
```

Registers an LLM client for automatic memory capture. Accepts either direct clients or framework-wrapped clients.

| Parameter | Description |
|-----------|-------------|
| `client` | Generic LLM client (auto-detected provider) |
| `openai_chat` | OpenAI client instance |
| `claude` | Anthropic client instance |
| `gemini` | Google Gemini client instance |
| `xai` | xAI Grok client instance |
| `chatbedrock` | LangChain ChatBedrock instance |
| `chatgooglegenai` | LangChain ChatGoogleGenerativeAI instance |
| `chatopenai` | LangChain ChatOpenAI instance |
| `chatvertexai` | LangChain ChatVertexAI instance |

For detailed LLM registration behavior, see [LLM Integrations](#4) and [LLM Provider Adapters](#10.2).

Sources: [memori/__init__.py:40-69](), [memori/llm/_registry.py]()

### Provider-Specific Registries

The Memori class exposes provider-specific registry attributes for direct access:

| Attribute | Type | Description |
|-----------|------|-------------|
| `agno` | `LlmProviderAgno` | Agno framework integration |
| `anthropic` | `LlmProviderAnthropic` | Anthropic Claude integration |
| `google` | `LlmProviderGoogle` | Google Gemini integration |
| `langchain` | `LlmProviderLangChain` | LangChain framework integration |
| `openai` | `LlmProviderOpenAi` | OpenAI integration |
| `pydantic_ai` | `LlmProviderPydanticAi` | Pydantic AI integration |
| `xai` | `LlmProviderXAi` | xAI Grok integration |

Sources: [memori/__init__.py:95-101]()

## Configuration Access

### Attribute: `config`

Type: `Config`

The configuration object containing all runtime settings and state. Key properties:

| Property | Type | Description |
|----------|------|-------------|
| `config.api_key` | `str \| None` | Memori API key from `MEMORI_API_KEY` environment variable |
| `config.enterprise` | `bool` | Enterprise mode from `MEMORI_ENTERPRISE` environment variable |
| `config.session_id` | `UUID` | Current session identifier |
| `config.entity_id` | `str \| None` | Current entity attribution |
| `config.process_id` | `str \| None` | Current process attribution |
| `config.storage` | `StorageManager` | Storage subsystem manager |
| `config.augmentation` | `AugmentationManager` | Augmentation subsystem manager |
| `config.embeddings` | `EmbeddingsConfig` | Embedding model configuration |
| `config.debug_truncate` | `bool` | Debug log truncation setting |

For complete configuration reference, see [Configuration](#10.4).

Sources: [memori/__init__.py:80-90](), [memori/_config.py]()

### Attribute: `augmentation`

Type: `AugmentationManager`

Direct access to the augmentation manager for advanced use cases. Key methods:

- `augmentation.wait(timeout)`: Wait for pending augmentation tasks to complete
- `augmentation.enqueue(input_data)`: Manually enqueue augmentation work

Sources: [memori/__init__.py:93](), [memori/memory/augmentation/_manager.py:34-211]()

## Component Interaction Diagram

```mermaid
graph TB
    subgraph "Memori Instance"
        M["Memori"]
        CFG["config: Config"]
        AUG["augmentation: AugmentationManager"]
        LLM["llm: LlmRegistry"]
    end
    
    subgraph "Configuration"
        STOR["config.storage: StorageManager"]
        AUGCFG["config.augmentation: AugmentationManager"]
        EMB["config.embeddings: EmbeddingsConfig"]
    end
    
    subgraph "Provider Registries"
        AGNO["agno: LlmProviderAgno"]
        ANTH["anthropic: LlmProviderAnthropic"]
        GOOG["google: LlmProviderGoogle"]
        LANG["langchain: LlmProviderLangChain"]
        OAI["openai: LlmProviderOpenAi"]
        PYD["pydantic_ai: LlmProviderPydanticAi"]
        XAI["xai: LlmProviderXAi"]
    end
    
    subgraph "External Components"
        RCALL["Recall"]
        EMBED["embed_texts"]
    end
    
    M --> CFG
    M --> AUG
    M --> LLM
    M --> AGNO
    M --> ANTH
    M --> GOOG
    M --> LANG
    M --> OAI
    M --> PYD
    M --> XAI
    
    CFG --> STOR
    CFG --> AUGCFG
    CFG --> EMB
    
    M -.recall().-> RCALL
    M -.embed_texts().-> EMBED
    
    RCALL --> CFG
    EMBED --> EMB
    
    AUG -.same instance.-> AUGCFG
```

Sources: [memori/__init__.py:72-171]()

## Initialization Attribute Summary

After `__init__` completes, a `Memori` instance has the following initialized attributes:

| Attribute | Initialized To | Description |
|-----------|----------------|-------------|
| `config` | `Config()` | Fresh configuration instance |
| `config.api_key` | `os.environ.get("MEMORI_API_KEY")` | API key for Advanced Augmentation |
| `config.enterprise` | `os.environ.get("MEMORI_ENTERPRISE") == "1"` | Enterprise mode flag |
| `config.session_id` | `uuid4()` | New session UUID |
| `config.debug_truncate` | `debug_truncate` parameter | Log truncation setting |
| `config.storage` | `StorageManager(config).start(conn)` | Storage subsystem |
| `config.augmentation` | `AugmentationManager(config).start(conn)` | Augmentation subsystem |
| `augmentation` | Reference to `config.augmentation` | Direct augmentation access |
| `llm` | `LlmRegistry(self)` | LLM registration interface |
| `agno` through `xai` | Provider-specific registries | Direct provider access |

Sources: [memori/__init__.py:73-101]()

## Method Chaining Pattern

Several methods return `self` to enable fluent method chaining:

```python
# Example pattern (referencing code, not new code)
mem = (Memori(conn=get_connection)
    .llm.register(client)
    .attribution(entity_id="user123", process_id="agent")
    .new_session())
```

Methods supporting chaining:
- `attribution(entity_id, process_id)`
- `new_session()`
- `set_session(id)`

Sources: [memori/__init__.py:113-138]()

## Environment Variable Dependencies

The `Memori` class reads the following environment variables during initialization:

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `MEMORI_API_KEY` | Advanced Augmentation API authentication | Set to `None` if not present |
| `MEMORI_ENTERPRISE` | Enable enterprise features | `False` (only `True` if value is `"1"`) |
| `MEMORI_COCKROACHDB_CONNECTION_STRING` | Default connection string | Used when `conn=None`, raises `RuntimeError` if missing |

Sources: [memori/__init__.py:81-110]()

## Error Handling

### RuntimeError Conditions

The `Memori` class raises `RuntimeError` in the following cases:

1. **Attribution Length Violation**: When `entity_id` or `process_id` exceeds 100 characters
   - Raised in: `attribution()` method
   - Source: [memori/__init__.py:117-124]()

2. **Missing Connection**: When `conn=None` and `MEMORI_COCKROACHDB_CONNECTION_STRING` is not set
   - Raised in: `_get_default_connection()` method
   - Source: [memori/__init__.py:108-111]()

### Exception Suppression

The `close()` method suppresses all exceptions during cleanup to prevent errors during resource release.

Sources: [memori/__init__.py:143-156]()

---

# Page: LLM Provider Adapters

# LLM Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document provides technical reference for the base classes and interfaces that enable Memori to wrap and intercept LLM provider SDKs. For integration guides showing how to use specific LLM providers, see [LLM Integrations](#4).

**Scope:** This page covers the abstract base classes (`BaseClient`, `BaseInvoke`, `BaseIterator`, `BaseLlmAdaptor`) and the provider-specific client implementations that handle registration, method interception, message injection, and response capture across different LLM providers.

---

## Architecture Overview

The adapter system consists of four primary base classes that work together to intercept LLM calls, inject context, and capture interactions:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        SDK["LLM SDK Client<br/>(OpenAI, Anthropic, etc)"]
    end
    
    subgraph "Memori Adapter Layer"
        Registry["LLM Registry"]
        
        subgraph "Base Classes"
            BaseClient["BaseClient<br/>Client Registration"]
            BaseInvoke["BaseInvoke<br/>Method Interception"]
            BaseIterator["BaseIterator<br/>Streaming Support"]
            BaseLlmAdaptor["BaseLlmAdaptor<br/>Message Formatting"]
        end
        
        subgraph "Concrete Implementations"
            OpenAiClient["OpenAi(BaseClient)"]
            AnthropicClient["Anthropic(BaseClient)"]
            GoogleClient["Google(BaseClient)"]
            XAiClient["XAi(BaseClient)"]
            LangChainClient["LangChain(BaseClient)"]
            AgnoClient["Agno(BaseClient)"]
            PydanticAiClient["PydanticAi(BaseClient)"]
        end
        
        subgraph "Invoke Wrappers"
            Invoke["Invoke<br/>Sync"]
            InvokeAsync["InvokeAsync<br/>Async"]
            InvokeStream["InvokeStream<br/>Sync Streaming"]
            InvokeAsyncStream["InvokeAsyncStream<br/>Async Streaming"]
        end
    end
    
    subgraph "Memory System"
        MemoryManager["MemoryManager"]
        Recall["Recall API"]
    end
    
    App -->|"mem.llm.register(client)"| Registry
    Registry --> OpenAiClient
    Registry --> AnthropicClient
    Registry --> GoogleClient
    
    OpenAiClient -->|"wraps methods"| BaseClient
    AnthropicClient --> BaseClient
    GoogleClient --> BaseClient
    
    BaseClient -->|"creates"| BaseInvoke
    BaseInvoke -->|"extends"| Invoke
    BaseInvoke -->|"extends"| InvokeAsync
    
    BaseIterator -->|"extends"| InvokeStream
    BaseIterator -->|"extends"| InvokeAsyncStream
    
    Invoke -->|"inject_recalled_facts()"| Recall
    Invoke -->|"handle_post_response()"| MemoryManager
    
    SDK -->|"intercepted by"| Invoke
```

**Sources:** [memori/llm/_base.py:66-124](), [memori/llm/_clients.py:34-715](), [memori/llm/_registry.py]()

---

## BaseClient

The `BaseClient` class is the abstract base for all provider-specific client wrappers. It handles the registration of LLM SDK clients and determines which wrapper classes to use.

### Class Definition

Located at [memori/llm/_base.py:66-124]()

```python
class BaseClient:
    def __init__(self, config: Config):
        self.config = config
        self.stream = False
```

### Key Methods

#### `register(*args, **kwargs)`

Abstract method that must be implemented by subclasses to wrap the specific LLM SDK client's methods. This method is called by the LLM Registry when `mem.llm.register()` is invoked.

**Implementation Pattern:**
1. Check if client has already been wrapped (`_memori_installed` flag)
2. Store original methods with backup attribute names
3. Replace methods with wrapped versions
4. Set `_memori_installed = True` to prevent double-wrapping

**Example Implementation:** [memori/llm/_clients.py:37-74]() (Anthropic)

```python
def register(self, client, _provider=None):
    if not hasattr(client, "_memori_installed"):
        client.beta._messages_create = client.beta.messages.create
        client._messages_create = client.messages.create
        
        self._wrap_method(
            client.beta.messages,
            "create",
            client.beta,
            "_messages_create",
            _provider,
            ATHROPIC_LLM_PROVIDER,
            client_version,
        )
        
        client._memori_installed = True
```

#### `_wrap_method(obj, method_name, backup_obj, backup_attr, provider, llm_provider, version, stream=False)`

Helper method that wraps a target method with the appropriate `Invoke` wrapper. Automatically detects whether the method is async and selects the correct wrapper class.

**Parameters:**
- `obj`: Object containing the method to wrap (e.g., `client.chat.completions`)
- `method_name`: Name of method to wrap (e.g., `'create'`)
- `backup_obj`: Object where original method is stored (e.g., `client.chat`)
- `backup_attr`: Name of backup attribute (e.g., `'_completions_create'`)
- `provider`: Framework provider name (e.g., `'openai'`, `'langchain'`)
- `llm_provider`: LLM provider name (e.g., `'openai'`, `'anthropic'`)
- `version`: Provider SDK version string
- `stream`: Whether to use streaming wrappers

**Async Detection Logic:** [memori/llm/_base.py:108-110]()

```python
is_async = inspect.iscoroutinefunction(original) or type(obj).__name__.startswith("Async")
```

The method selects from four wrapper classes:
- `Invoke`: Synchronous, non-streaming
- `InvokeAsync`: Asynchronous, non-streaming
- `InvokeStream`: Synchronous, streaming
- `InvokeAsyncStream`: Asynchronous, streaming

**Sources:** [memori/llm/_base.py:66-124]()

---

## Provider-Specific Client Implementations

### Implementation Summary Table

| Class | Provider | Module Pattern | Key Methods Wrapped |
|-------|----------|---------------|---------------------|
| `Anthropic` | Anthropic Claude | `anthropic.*` | `messages.create`, `beta.messages.create` |
| `Google` | Google Gemini | `google.generativeai.*`, `google.genai.*` | `models.generate_content`, `models.generate_content_stream` |
| `OpenAi` | OpenAI | `openai.*` | `chat.completions.create`, `beta.chat.completions.parse`, `responses.create` |
| `XAi` | xAI Grok | `xai.*` | `chat.create`, `chat.completions.create` |
| `LangChain` | LangChain Framework | N/A | `invoke`, `ainvoke`, `stream`, `astream` via underlying clients |
| `Agno` | Agno Framework | `agno.models.*` | Wraps underlying provider clients (OpenAI, Anthropic, Google, xAI) |
| `PydanticAi` | Pydantic AI | `pydantic_ai.*` | `chat.completions.create` |

### Client Registration Pattern

All client implementations follow the same registration pattern:

```mermaid
sequenceDiagram
    participant App as Application
    participant Memori as Memori Instance
    participant Registry as LLM Registry
    participant Client as Provider Client
    participant SDK as LLM SDK
    
    App->>Memori: mem.llm.register(sdk_client)
    Memori->>Registry: match client to handler
    Registry->>Client: instantiate client wrapper
    Client->>Client: check _memori_installed flag
    
    alt Not yet installed
        Client->>SDK: store original methods
        Client->>Client: _wrap_method(...)
        Client->>SDK: replace with Invoke wrapper
        Client->>SDK: set _memori_installed = True
    else Already installed
        Client->>Client: return early
    end
    
    Client-->>App: return self
```

### Anthropic Client

[memori/llm/_clients.py:34-74]()

**Registration Check:** Uses `lambda client: type(client).__module__.startswith("anthropic")` to match clients.

**Wrapped Methods:**
- `client.messages.create` → stored in `client._messages_create`
- `client.beta.messages.create` → stored in `client.beta._messages_create`

**Version Detection:** Extracts from `anthropic.__version__`

### Google Client

[memori/llm/_clients.py:77-159]()

**Registration Check:** Matches `google.generativeai`, `google.ai.generativelanguage`, or `google.genai` modules.

**Special Handling:**
- Sets `_uses_protobuf = True` flag for protobuf message handling
- Wraps both sync and async clients if available
- Handles streaming methods: `generate_content_stream`, `aio.models.generate_content_stream`

**Wrapped Methods:**
- `client.models.generate_content`
- `client.models.generate_content_stream`
- `client.aio.models.generate_content` (async)
- `client.aio.models.generate_content_stream` (async)

### OpenAI Client

[memori/llm/_clients.py:410-463]()

**Registration Check:** Matches `openai.*` module pattern.

**Platform Detection:** [memori/llm/_clients.py:401-408]()

```python
def _detect_platform(client):
    if hasattr(client, "base_url"):
        base_url = str(client.base_url).lower()
        if "nebius" in base_url:
            return "nebius"
    return None
```

**Wrapped Methods:**
- `client.chat.completions.create`
- `client.beta.chat.completions.parse`
- `client.responses.create` (if available)

**Version Capture:** Stores `client._version` in config

### xAI Client

[memori/llm/_clients.py:496-569]()

**Special Handling:** xAI has a unique two-step API where `client.chat.create()` returns a `Chat` object, and the actual API call happens on methods of that object.

**Two Registration Modes:**

1. **OpenAI-compatible mode** (if `client.chat.completions` exists):
   - Wraps `chat.completions.create` using standard pattern

2. **Native xAI mode** (otherwise):
   - Wraps `client.chat.create()` itself to return a wrapped `Chat` object
   - Uses `XAiWrappers` class to handle the two-step wrapping

### LangChain Client

[memori/llm/_clients.py:162-398]()

**Multi-Provider Support:** Wraps the underlying LLM clients used by LangChain:
- `ChatBedrock` → wraps `client.invoke_model`
- `ChatGoogleGenerativeAI` → wraps `client.generate_content`
- `ChatOpenAI` → wraps `client.chat.completions.create`
- `ChatVertexAI` → wraps `prediction_client.generate_content`

**Async Client Handling:** Separately wraps async clients when available (e.g., `async_client` for ChatOpenAI)

### Agno Client

[memori/llm/_clients.py:572-715]()

**Framework Wrapper Pattern:** Agno is a framework that abstracts over multiple providers. The Agno client implementation:

1. Extracts the underlying SDK client using `model.get_client()`
2. Wraps that client using the appropriate provider-specific wrapper
3. Wraps `get_client()` itself to ensure future client instances are also wrapped

**Supported Models:**
- `agno.models.openai.OpenAIChat` → uses `OpenAi` wrapper
- `agno.models.anthropic.Claude` → uses `Anthropic` wrapper
- `agno.models.google.Gemini` → uses `Google` wrapper
- `agno.models.xai.xAI` → uses `XAi` wrapper

### PydanticAi Client

[memori/llm/_clients.py:465-493]()

**Registration Check:** Matches `pydantic_ai.*` module pattern.

**Wrapped Method:** `client.chat.completions.create`

**Default Wrapper:** Uses `InvokeAsyncIterator` wrapper for async streaming support

**Sources:** [memori/llm/_clients.py:34-715]()

---

## BaseInvoke

The `BaseInvoke` class is the core interception mechanism that wraps LLM method calls. It handles:
- Pre-processing: Injecting recalled facts and conversation history
- Request/response capture
- Post-processing: Storing conversations and enqueueing augmentation

### Class Structure

[memori/llm/_base.py:126-930]()

```python
class BaseInvoke:
    def __init__(self, config: Config, method):
        self.config = config
        self._method = method
        self._uses_protobuf = False
        self._injected_message_count = 0
```

### Invocation Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Invoke as BaseInvoke.invoke()
    participant Recall as Recall API
    participant Driver as Storage Driver
    participant LLM as LLM Provider
    participant MemMgr as MemoryManager
    participant AugMgr as AugmentationManager
    
    App->>Invoke: call wrapped method(**kwargs)
    
    Note over Invoke: PRE-PROCESSING
    Invoke->>Invoke: configure_for_streaming_usage()
    Invoke->>Driver: read conversation history
    Driver-->>Invoke: previous messages
    Invoke->>Invoke: inject_conversation_messages()
    
    Invoke->>Recall: search_facts(user_query)
    Recall-->>Invoke: relevant facts
    Invoke->>Invoke: inject_recalled_facts()
    
    Note over Invoke: EXECUTION
    Invoke->>Invoke: record start_time
    Invoke->>LLM: call original method(**kwargs)
    LLM-->>Invoke: response
    Invoke->>Invoke: record end_time
    
    Note over Invoke: POST-PROCESSING
    Invoke->>Invoke: _format_payload()
    Invoke->>MemMgr: execute(payload)
    MemMgr->>Driver: store conversation & messages
    
    alt Augmentation enabled
        Invoke->>AugMgr: enqueue(AugmentationInput)
        Note over AugMgr: Async processing
    end
    
    Invoke-->>App: return response (unchanged)
```

**Sources:** [memori/llm/_base.py:126-930]()

### Key Methods

#### Configuration Methods

##### `set_client(framework_provider, llm_provider, provider_sdk_version)`

Sets provider metadata in the config. Called during wrapper creation.

[memori/llm/_base.py:801-805]()

##### `uses_protobuf()`

Marks the invoke wrapper to use protobuf serialization (for Google clients).

[memori/llm/_base.py:807-809]()

##### `configure_for_streaming_usage(kwargs: dict) -> dict`

For OpenAI and xAI, automatically adds `stream_options: {include_usage: True}` when streaming to ensure usage data is included in the final chunk.

[memori/llm/_base.py:161-178]()

#### Context Injection Methods

##### `inject_recalled_facts(kwargs: dict) -> dict`

Retrieves relevant facts from storage based on the user query and injects them into the request.

**Process:**
1. Extract user query from kwargs using `_extract_user_query()`
2. Search for relevant facts using `Recall.search_facts()`
3. Filter facts by `recall_relevance_threshold` (default 0.1)
4. Format facts with timestamps
5. Inject into appropriate location based on provider:
   - **Anthropic/Bedrock:** Append to `system` parameter
   - **Google:** Append to `system_instruction` (handles string/list/dict formats)
   - **OpenAI Responses API:** Append to `instructions`
   - **Standard messages:** Insert/extend system message at index 0

**Fact Format:** [memori/llm/_base.py:594-614]()

```
<memori_context>
Only use the relevant context if it is relevant to the user's query.
Relevant context about the user:
- {fact_content}. Stated at {timestamp}
- {fact_content}. Stated at {timestamp}
</memori_context>
```

[memori/llm/_base.py:616-690]()

##### `inject_conversation_messages(kwargs: dict) -> dict`

Retrieves previous messages from the current conversation and prepends them to the request to maintain context across turns.

**Process:**
1. Check if conversation_id exists in cache
2. Retrieve messages from `driver.conversation.messages.read()`
3. Format and prepend messages based on provider:
   - **OpenAI:** Directly prepend to `messages` array
   - **Anthropic/Bedrock:** Filter out system messages, then prepend
   - **xAI:** Convert to xAI message format using `user()` and `assistant()` functions
   - **Google:** Convert to contents format with `parts` and `role` fields
   - **OpenAI Responses API:** Convert to `input` list format

**Message Count Tracking:** Stores count in `_injected_message_count` for later exclusion from augmentation.

[memori/llm/_base.py:692-793]()

#### Response Processing Methods

##### `handle_post_response(kwargs, start_time, raw_response)`

Executed after receiving the LLM response. Handles storage and augmentation.

**Process:**
1. Extract model version from kwargs
2. Format payload with metadata
3. Execute `MemoryManager` to store conversation and messages
4. If augmentation enabled:
   - Get formatted messages using `LlmRegistry.adapter()`
   - Append assistant response
   - Strip injected messages and memori_context
   - Create `AugmentationInput` and enqueue

[memori/llm/_base.py:856-929]()

#### Helper Methods

##### `_extract_user_query(kwargs: dict) -> str`

Extracts the most recent user message from request kwargs. Handles multiple formats:
- Standard `messages` array (returns last user role message)
- OpenAI Responses API `input` (string or list)
- Google `contents` (string, list of strings, or list of dicts)
- Google protobuf `request` object

[memori/llm/_base.py:432-473]()

##### `_format_payload(client_provider, client_title, client_version, start_time, end_time, query, response) -> dict`

Creates standardized payload structure for storage:

```python
{
    "attribution": {
        "entity": {"id": entity_id},
        "process": {"id": process_id}
    },
    "conversation": {
        "client": {"provider": ..., "title": ..., "version": ...},
        "query": {...},
        "response": {...}
    },
    "meta": {
        "api": {"key": ...},
        "fnfg": {"exc": None, "status": "succeeded"},
        "sdk": {"client": "python", "version": ...}
    },
    "session": {"uuid": ...},
    "time": {"end": ..., "start": ...}
}
```

[memori/llm/_base.py:257-295]()

##### `_convert_to_json(obj, _seen=None)`

Recursively converts objects to JSON-serializable format. Handles:
- Native types (bool, int, float, str)
- Lists and dicts
- Objects with `model_dump()` (Pydantic models)
- Objects with `__dict__`

**Circular Reference Protection:** Uses `_seen` set to prevent infinite recursion.

[memori/llm/_base.py:180-220]()

##### `_safe_copy(obj)`

Safely copies objects, falling back to alternative methods if `deepcopy` fails due to unpicklable types (e.g., `_thread.RLock`).

[memori/llm/_base.py:297-337]()

##### `_format_response(raw_response)`

Formats raw response for serialization. Special handling for:
- Google protobuf objects (`_pb` attribute)
- Google genai format (candidates with content/parts)

[memori/llm/_base.py:339-378]()

**Sources:** [memori/llm/_base.py:126-930]()

---

## BaseIterator

The `BaseIterator` class handles streaming responses by wrapping iterators and async iterators returned by LLM SDK streaming methods.

### Class Structure

[memori/llm/_base.py:932-1055]()

```python
class BaseIterator:
    def __init__(self, config: Config, source_iterator):
        self.config = config
        self.source_iterator = source_iterator
        self.iterator = None
        self.raw_response: dict | list | None = None
```

### Streaming Architecture

```mermaid
graph LR
    subgraph "Sync Streaming"
        SyncApp["App Code"]
        InvokeStream["InvokeStream<br/>(BaseIterator)"]
        Iterator["Iterator<br/>__iter__/__next__"]
        SyncLLM["LLM Stream"]
    end
    
    subgraph "Async Streaming"
        AsyncApp["App Code"]
        InvokeAsyncStream["InvokeAsyncStream<br/>(BaseIterator)"]
        AsyncIterator["AsyncIterator<br/>__aiter__/__anext__"]
        AsyncLLM["LLM Async Stream"]
    end
    
    SyncApp -->|"for chunk in stream"| InvokeStream
    InvokeStream -->|"wraps"| Iterator
    Iterator -->|"yield chunk"| SyncLLM
    Iterator -->|"on StopIteration"| MemoryManager
    
    AsyncApp -->|"async for chunk"| InvokeAsyncStream
    InvokeAsyncStream -->|"wraps"| AsyncIterator
    AsyncIterator -->|"yield chunk"| AsyncLLM
    AsyncIterator -->|"on StopAsyncIteration"| MemoryManager2["MemoryManager"]
```

### Key Methods

##### `configure_invoke(invoke: BaseInvoke)`

Stores reference to the `BaseInvoke` instance for access to formatting and configuration methods.

[memori/llm/_base.py:939-941]()

##### `configure_request(kwargs, time_start)`

Stores request kwargs and start time for payload creation after stream completes.

[memori/llm/_base.py:943-946]()

##### `process_chunk(chunk)`

Processes each streamed chunk to accumulate the full response.

**Special Handling:**
- **OpenAI Responses API:** Detects `response.completed` event type and extracts full response
- **Protobuf Streaming:** Accumulates chunks in list format, converting protobuf to JSON
- **Standard Streaming:** Merges chunks using `merge_chunk()` utility

[memori/llm/_base.py:948-1055]()

### Concrete Implementations

#### Iterator (Synchronous)

[memori/llm/_iterator.py:57-92]()

**Key Methods:**
- `__iter__()`: Returns self
- `__next__()`: Yields chunks, on `StopIteration` calls `MemoryManager.execute()`
- `__enter__()/__exit__()`: Context manager support

#### AsyncIterator (Asynchronous)

[memori/llm/_iterator.py:17-55]()

**Key Methods:**
- `__aiter__()`: Returns self
- `__anext__()`: Async yields chunks, on `StopAsyncIteration` calls `MemoryManager.execute()`
- `__aenter__()/__aexit__()`: Async context manager support

**Sources:** [memori/llm/_base.py:932-1055](), [memori/llm/_iterator.py:1-93]()

---

## BaseLlmAdaptor

The `BaseLlmAdaptor` class provides an interface for extracting and formatting messages from captured payloads for use in augmentation processing.

### Class Structure

[memori/llm/_base.py:1058-1136]() (implied from test file patterns)

```python
class BaseLlmAdaptor:
    def get_formatted_query(self, payload: dict) -> list[dict]:
        """Extract and format query messages from payload."""
        raise NotImplementedError
    
    def get_formatted_response(self, payload: dict) -> list[dict]:
        """Extract and format response messages from payload."""
        raise NotImplementedError
    
    def _exclude_injected_messages(self, messages: list, payload: dict) -> list:
        """Remove messages that were injected by Memori."""
        count = payload.get("conversation", {}).get("query", {}).get("_memori_injected_count", 0)
        return messages[count:] if count > 0 else messages
```

### Adapter Pattern

```mermaid
graph TB
    subgraph "Adapter Registry"
        Registry["LLM Registry"]
    end
    
    subgraph "Base Adapter"
        BaseLlmAdaptor["BaseLlmAdaptor<br/>Abstract Interface"]
    end
    
    subgraph "Provider Adapters"
        OpenAIAdapter["OpenAI Adapter<br/>@register_adapter(llm_is_openai)"]
        AnthropicAdapter["Anthropic Adapter<br/>@register_adapter(llm_is_anthropic)"]
        GoogleAdapter["Google Adapter<br/>@register_adapter(llm_is_google)"]
        BedrockAdapter["Bedrock Adapter<br/>@register_adapter(llm_is_bedrock)"]
    end
    
    subgraph "Augmentation System"
        AugMgr["AugmentationManager"]
    end
    
    Registry -->|"lookup by provider"| OpenAIAdapter
    Registry --> AnthropicAdapter
    Registry --> GoogleAdapter
    Registry --> BedrockAdapter
    
    OpenAIAdapter --> BaseLlmAdaptor
    AnthropicAdapter --> BaseLlmAdaptor
    GoogleAdapter --> BaseLlmAdaptor
    BedrockAdapter --> BaseLlmAdaptor
    
    AugMgr -->|"adapter.get_formatted_query()"| Registry
    AugMgr -->|"adapter.get_formatted_response()"| Registry
```

### OpenAI Adapter Implementation

[memori/llm/adapters/openai/_adapter.py:16-180]()

#### `get_formatted_query(payload: dict) -> list[dict]`

Extracts query messages from the payload, handling three formats:

1. **OpenAI Responses API** (`input` or `instructions` present):
   - Extracts `instructions` as system message (strips `<memori_context>`)
   - Handles string `input` → converts to user message
   - Handles list `input` → processes role/content pairs
   - Handles nested content arrays (e.g., `[{type: "input_text", text: "..."}]`)

2. **Standard Messages API** (`messages` array):
   - Returns messages directly

**Injected Message Filtering:** Always calls `_exclude_injected_messages()` to remove history that was injected by Memori.

**Example Output:**
```python
[
    {"role": "system", "content": "You are helpful."},
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi there!"}
]
```

#### `get_formatted_response(payload: dict) -> list[dict]`

Extracts response content from the payload, handling two formats:

1. **OpenAI Responses API** (`output` or `output_text` present):
   - Processes `output` array, extracts messages with `type: "message"`
   - Extracts `output_text` or `refusal` from content items
   - Falls back to `output_text` field if no structured output

**Output Format:**
```python
[
    {"role": "assistant", "text": "response text", "type": "text"}
]
```

2. **Chat Completions API** (`choices` array):
   - **Non-streaming:** Extracts `message.content` from each choice
   - **Streaming:** Concatenates `delta.content` across all chunks

**Sources:** [memori/llm/adapters/openai/_adapter.py:16-180](), [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py:1-429]()

---

## Invoke Wrapper Implementations

### Class Hierarchy

```mermaid
classDiagram
    class BaseInvoke {
        +Config config
        +method _method
        +bool _uses_protobuf
        +int _injected_message_count
        +set_client()
        +inject_recalled_facts()
        +inject_conversation_messages()
        +handle_post_response()
    }
    
    class Invoke {
        +invoke(**kwargs)
    }
    
    class InvokeAsync {
        +async invoke(**kwargs)
    }
    
    class InvokeStream {
        +invoke(**kwargs) Iterator
    }
    
    class InvokeAsyncStream {
        +invoke(**kwargs) AsyncIterator
    }
    
    BaseInvoke <|-- Invoke : extends
    BaseInvoke <|-- InvokeAsync : extends
    BaseInvoke <|-- InvokeStream : extends
    BaseInvoke <|-- InvokeAsyncStream : extends
    
    Invoke --> MemoryManager : calls
    InvokeAsync --> MemoryManager : calls
    InvokeStream --> Iterator : returns
    InvokeAsyncStream --> AsyncIterator : returns
```

### Invoke (Synchronous)

**Location:** [memori/llm/_invoke.py]() (implied from imports in _base.py)

**invoke() Method Pattern:**

```python
def invoke(self, **kwargs):
    # 1. Pre-processing
    kwargs = self.configure_for_streaming_usage(kwargs)
    kwargs = self.inject_conversation_messages(kwargs)
    kwargs = self.inject_recalled_facts(kwargs)
    
    # 2. Execution
    start_time = time.time()
    response = self._method(**kwargs)
    
    # 3. Post-processing
    self.handle_post_response(kwargs, start_time, response)
    
    return response
```

### InvokeAsync (Asynchronous)

**Location:** [memori/llm/_invoke.py]() (implied)

**async invoke() Method Pattern:**

```python
async def invoke(self, **kwargs):
    # 1. Pre-processing (synchronous)
    kwargs = self.configure_for_streaming_usage(kwargs)
    kwargs = self.inject_conversation_messages(kwargs)
    kwargs = self.inject_recalled_facts(kwargs)
    
    # 2. Async execution
    start_time = time.time()
    response = await self._method(**kwargs)
    
    # 3. Post-processing (synchronous)
    self.handle_post_response(kwargs, start_time, response)
    
    return response
```

### InvokeStream (Synchronous Streaming)

**Location:** [memori/llm/_invoke.py]() (implied)

**invoke() Method Pattern:**

```python
def invoke(self, **kwargs):
    # 1. Pre-processing
    kwargs = self.configure_for_streaming_usage(kwargs)
    kwargs = self.inject_conversation_messages(kwargs)
    kwargs = self.inject_recalled_facts(kwargs)
    
    # 2. Get stream from original method
    start_time = time.time()
    stream = self._method(**kwargs)
    
    # 3. Wrap stream in Iterator
    iterator = Iterator(self.config, stream)
    iterator.configure_invoke(self)
    iterator.configure_request(kwargs, start_time)
    
    return iterator  # Post-processing happens in Iterator.__next__() on StopIteration
```

### InvokeAsyncStream (Asynchronous Streaming)

**Location:** [memori/llm/_invoke.py]() (implied)

**async invoke() Method Pattern:**

```python
async def invoke(self, **kwargs):
    # 1. Pre-processing
    kwargs = self.configure_for_streaming_usage(kwargs)
    kwargs = self.inject_conversation_messages(kwargs)
    kwargs = self.inject_recalled_facts(kwargs)
    
    # 2. Get async stream from original method
    start_time = time.time()
    stream = await self._method(**kwargs)
    
    # 3. Wrap stream in AsyncIterator
    iterator = AsyncIterator(self.config, stream)
    iterator.configure_invoke(self)
    iterator.configure_request(kwargs, start_time)
    
    return iterator  # Post-processing happens in AsyncIterator.__anext__() on StopAsyncIteration
```

**Sources:** [memori/llm/_base.py:99-123](), [memori/llm/_iterator.py:1-93](), [tests/llm/test_llm_base.py:196-276]()

---

## Method Wrapping Pattern Reference

### Double-Wrapping Prevention

All client implementations use the `_memori_installed` flag pattern:

```python
if not hasattr(client, "_memori_installed"):
    # Store original methods
    client._original_method = client.method
    
    # Replace with wrapper
    client.method = Invoke(config, client._original_method).invoke
    
    # Mark as installed
    client._memori_installed = True
```

This ensures idempotent registration - calling `mem.llm.register()` multiple times on the same client has no additional effect.

**Sources:** [memori/llm/_clients.py:42-43](), [memori/llm/_clients.py:87](), [tests/integration/providers/test_openai.py:49-61]()

### Backup Attribute Naming Convention

Original methods are stored with underscore prefix:
- `chat.completions.create` → `chat._completions_create`
- `messages.create` → `_messages_create`
- `generate_content` → `actual_generate_content`
- `invoke_model` → `_invoke_model`

**Sources:** [memori/llm/_clients.py:43-44](), [memori/llm/_clients.py:88]()

### Context Manager Preservation

Streaming wrappers preserve context manager behavior by delegating to source iterator:

**Iterator:** [memori/llm/_iterator.py:84-92]()
```python
def __enter__(self):
    if hasattr(self.source_iterator, "__enter__"):
        self.source_iterator.__enter__()
    return self

def __exit__(self, exc_type, exc, tb):
    if hasattr(self.source_iterator, "__exit__"):
        return self.source_iterator.__exit__(exc_type, exc, tb)
    return False
```

**AsyncIterator:** [memori/llm/_iterator.py:46-54]()
```python
async def __aenter__(self):
    if hasattr(self.source_iterator, "__aenter__"):
        await self.source_iterator.__aenter__()
    return self

async def __aexit__(self, exc_type, exc, tb):
    if hasattr(self.source_iterator, "__aexit__"):
        return await self.source_iterator.__aexit__(exc_type, exc, tb)
    return False
```

**Sources:** [memori/llm/_iterator.py:46-92]()

---

## Configuration and Provider Detection

### Provider Constants

Defined in [memori/llm/_constants.py]() (referenced in imports):

```python
# Framework providers
LANGCHAIN_FRAMEWORK_PROVIDER = "langchain"
AGNO_FRAMEWORK_PROVIDER = "agno"
PYDANTIC_AI_FRAMEWORK_PROVIDER = "pydantic_ai"

# LLM providers
OPENAI_LLM_PROVIDER = "openai"
ATHROPIC_LLM_PROVIDER = "anthropic"
GOOGLE_LLM_PROVIDER = "google"
XAI_LLM_PROVIDER = "xai"

# Framework-specific LLM providers
LANGCHAIN_OPENAI_LLM_PROVIDER = "chatOpenai"
LANGCHAIN_CHATBEDROCK_LLM_PROVIDER = "chatBedrock"
LANGCHAIN_CHATGOOGLEGENAI_LLM_PROVIDER = "chatGoogleGenai"
LANGCHAIN_CHATVERTEXAI_LLM_PROVIDER = "chatVertexai"
AGNO_GOOGLE_LLM_PROVIDER = "agno_google"
PYDANTIC_AI_OPENAI_LLM_PROVIDER = "pydantic_ai_openai"
```

### Provider Detection Utilities

[memori/llm/_utils.py]() (referenced in imports at [memori/llm/_base.py:27-38]()):

```python
def llm_is_openai(framework_provider, llm_provider) -> bool
def llm_is_anthropic(framework_provider, llm_provider) -> bool
def llm_is_google(framework_provider, llm_provider) -> bool
def llm_is_xai(framework_provider, llm_provider) -> bool
def llm_is_bedrock(framework_provider, llm_provider) -> bool

def provider_is_langchain(framework_provider) -> bool

def agno_is_openai(framework_provider, llm_provider) -> bool
def agno_is_anthropic(framework_provider, llm_provider) -> bool
def agno_is_google(framework_provider, llm_provider) -> bool
def agno_is_xai(framework_provider, llm_provider) -> bool
```

These utilities enable provider-specific behavior in `BaseInvoke` methods like `inject_recalled_facts()` and `inject_conversation_messages()`.

**Sources:** [memori/llm/_base.py:27-38](), [memori/llm/_constants.py:12-25]()

---

## Usage Examples

### Registering a Client

```python
from memori import Memori
from openai import OpenAI

client = OpenAI()
mem = Memori(conn=SessionLocal)

# Registration wraps the client
mem.llm.register(client)

# Now all calls are intercepted
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```

### Streaming Response

```python
stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)

# Iterator wrapper yields chunks normally
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
        
# Memory storage happens automatically on StopIteration
```

### Multi-Provider Framework (Agno)

```python
from memori import Memori
from agno.models.openai import OpenAIChat

model = OpenAIChat(id="gpt-4o-mini")
mem = Memori(conn=SessionLocal)

# Registers the underlying OpenAI client
mem.llm.register(openai_chat=model)

# All interactions captured
response = model.run("Hello")
```

**Sources:** [docs/features/llm.md:18-169](), [tests/integration/providers/test_openai.py:122-133]()

---

# Page: Storage Manager

# Storage Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memori/__init__.py](memori/__init__.py)
- [memori/llm/_xai_wrappers.py](memori/llm/_xai_wrappers.py)
- [memori/memory/augmentation/_db_writer.py](memori/memory/augmentation/_db_writer.py)
- [memori/memory/augmentation/_manager.py](memori/memory/augmentation/_manager.py)
- [memori/storage/_base.py](memori/storage/_base.py)
- [memori/storage/_registry.py](memori/storage/_registry.py)
- [memori/storage/drivers/mongodb/_driver.py](memori/storage/drivers/mongodb/_driver.py)
- [memori/storage/drivers/mysql/_driver.py](memori/storage/drivers/mysql/_driver.py)
- [memori/storage/drivers/oracle/_driver.py](memori/storage/drivers/oracle/_driver.py)
- [memori/storage/drivers/postgresql/_driver.py](memori/storage/drivers/postgresql/_driver.py)
- [memori/storage/drivers/sqlite/_driver.py](memori/storage/drivers/sqlite/_driver.py)
- [tests/llm/test_llm_xai_wrappers.py](tests/llm/test_llm_xai_wrappers.py)
- [tests/memory/augmentation/test_manager.py](tests/memory/augmentation/test_manager.py)
- [tests/memory/test_memory_augmentation_db_writer.py](tests/memory/test_memory_augmentation_db_writer.py)
- [tests/storage/test_connection_factory.py](tests/storage/test_connection_factory.py)

</details>



## Purpose and Scope

The Storage Manager provides a unified interface for database operations across multiple database backends in Memori. It manages connection lifecycle, transaction handling, and database-specific query execution through an adapter/driver architecture.

This document covers the `StorageManager` class, connection management, and the adapter/driver pattern. For information about database-specific setup and connection methods, see [Database Integrations](#5) and [Connection Methods](#5.5). For schema migrations, see [Database Management](#8.2).

**Sources:** [memori/__init__.py:90](), [memori/storage/_registry.py](), [memori/storage/_base.py]()

## System Architecture

The Storage Manager uses a three-tier architecture to abstract database operations:

```mermaid
graph TB
    subgraph "Application Layer"
        Memori["Memori Class"]
        MemoryManager["MemoryManager"]
        AugManager["AugmentationManager"]
        DbWriter["DbWriterRuntime"]
    end
    
    subgraph "Storage Manager Layer"
        StorageManager["StorageManager<br/>(memori/storage/__init__.py)"]
        Registry["Registry<br/>(memori/storage/_registry.py)"]
        ConnectionContext["connection_context()<br/>(memori/storage/_connection.py)"]
    end
    
    subgraph "Adapter Layer"
        BaseStorageAdapter["BaseStorageAdapter<br/>(memori/storage/_base.py)"]
        SQLAlchemyAdapter["SQLAlchemyAdapter"]
        DbapiAdapter["DbapiAdapter"]
        DjangoAdapter["DjangoAdapter"]
        MongoAdapter["MongoAdapter"]
    end
    
    subgraph "Driver Layer"
        PostgresDriver["PostgreSQL Driver<br/>(drivers/postgresql/_driver.py)"]
        MySQLDriver["MySQL Driver<br/>(drivers/mysql/_driver.py)"]
        MongoDriver["MongoDB Driver<br/>(drivers/mongodb/_driver.py)"]
        SQLiteDriver["SQLite Driver<br/>(drivers/sqlite/_driver.py)"]
        OracleDriver["Oracle Driver<br/>(drivers/oracle/_driver.py)"]
    end
    
    subgraph "Database Layer"
        PG["PostgreSQL / CockroachDB"]
        MySQL["MySQL / MariaDB"]
        Mongo["MongoDB"]
        SQLite["SQLite"]
        Oracle["Oracle"]
    end
    
    Memori --> StorageManager
    MemoryManager --> StorageManager
    AugManager --> ConnectionContext
    DbWriter --> ConnectionContext
    
    StorageManager --> Registry
    ConnectionContext --> Registry
    
    Registry --> BaseStorageAdapter
    BaseStorageAdapter --> SQLAlchemyAdapter
    BaseStorageAdapter --> DbapiAdapter
    BaseStorageAdapter --> DjangoAdapter
    BaseStorageAdapter --> MongoAdapter
    
    Registry --> PostgresDriver
    Registry --> MySQLDriver
    Registry --> MongoDriver
    Registry --> SQLiteDriver
    Registry --> OracleDriver
    
    SQLAlchemyAdapter --> PostgresDriver
    DbapiAdapter --> PostgresDriver
    DbapiAdapter --> MySQLDriver
    DbapiAdapter --> SQLiteDriver
    DbapiAdapter --> OracleDriver
    DjangoAdapter --> PostgresDriver
    MongoAdapter --> MongoDriver
    
    PostgresDriver --> PG
    MySQLDriver --> MySQL
    MongoDriver --> Mongo
    SQLiteDriver --> SQLite
    OracleDriver --> Oracle
```

**Sources:** [memori/__init__.py:90](), [memori/storage/_registry.py](), [memori/storage/_base.py]()

## Adapter/Driver Pattern

The Storage Manager separates concerns through two abstraction layers:

| Layer | Responsibility | Examples |
|-------|---------------|----------|
| **Adapter** | Connection protocol and query execution | SQLAlchemy, DB-API 2.0, Django ORM, PyMongo |
| **Driver** | Database-specific SQL/query generation and schema | PostgreSQL, MySQL, MongoDB, SQLite, Oracle |

```mermaid
graph LR
    subgraph "Adapter Responsibilities"
        A1["Connection Management"]
        A2["Execute Queries"]
        A3["Transaction Control"]
        A4["Cursor Management"]
    end
    
    subgraph "Driver Responsibilities"
        D1["Database Dialect"]
        D2["Table Operations"]
        D3["Schema Migrations"]
        D4["Type Conversions"]
    end
    
    Adapter["BaseStorageAdapter"] --> A1
    Adapter --> A2
    Adapter --> A3
    Adapter --> A4
    
    Driver["Driver Classes"] --> D1
    Driver --> D2
    Driver --> D3
    Driver --> D4
```

**Sources:** [memori/storage/_base.py:12-100](), [memori/storage/_registry.py:17-69]()

## Registry System

The `Registry` class matches incoming connections to the appropriate adapter and driver using matcher functions:

```mermaid
graph TB
    Connection["Connection<br/>Factory or Instance"]
    
    Registry["Registry.adapter()"]
    MatcherLoop["For each registered matcher..."]
    
    Match{"Matcher<br/>returns True?"}
    
    AdapterClass["Instantiate Adapter Class"]
    DriverLookup["Registry.driver()"]
    GetDialect["adapter.get_dialect()"]
    DriverClass["Instantiate Driver Class"]
    
    Connection --> Registry
    Registry --> MatcherLoop
    MatcherLoop --> Match
    Match -->|Yes| AdapterClass
    Match -->|No| MatcherLoop
    
    AdapterClass --> DriverLookup
    DriverLookup --> GetDialect
    GetDialect --> DriverClass
```

### Adapter Registration

Adapters are registered with matcher functions that inspect connection types:

```python
@Registry.register_adapter(lambda conn: hasattr(conn, "get_bind"))
class SQLAlchemyAdapter(BaseStorageAdapter):
    # SQLAlchemy Session detection
    pass

@Registry.register_adapter(lambda conn: hasattr(conn, "cursor") and hasattr(conn, "commit"))
class DbapiAdapter(BaseStorageAdapter):
    # DB-API 2.0 connection detection
    pass
```

### Driver Registration

Drivers are registered by dialect name:

```python
@Registry.register_driver("postgresql")
@Registry.register_driver("cockroachdb")
class Driver:
    # PostgreSQL-compatible driver
    pass

@Registry.register_driver("mysql")
@Registry.register_driver("mariadb")
class Driver:
    # MySQL-compatible driver
    pass
```

**Sources:** [memori/storage/_registry.py:17-69](), [memori/storage/drivers/postgresql/_driver.py:652-664](), [memori/storage/drivers/mysql/_driver.py:648-660]()

## Connection Management

### Connection Factories

The Storage Manager requires a callable that returns a database connection. This pattern supports connection pooling and lifecycle management:

```python
# Lambda returning a new connection
conn = lambda: psycopg.connect(connection_string)

# SQLAlchemy sessionmaker
from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)
conn = Session

# Connection pool
from psycopg_pool import ConnectionPool
pool = ConnectionPool(connection_string)
conn = pool.connection  # Returns context manager
```

**Sources:** [memori/__init__.py:103-111](), [memori/storage/_base.py:12-42]()

### Connection Lifecycle

The `BaseStorageAdapter` handles three connection patterns:

| Pattern | Detection | Cleanup Method |
|---------|-----------|----------------|
| **Direct Connection** | Connection object | `conn.close()` |
| **Release Tuple** | `(conn, release_fn)` | Call `release_fn()` |
| **Context Manager** | Has `__enter__`/`__exit__` | Call `__exit__(None, None, None)` |

```mermaid
graph TB
    Factory["Connection Factory Called"]
    
    CheckTuple{"Is result<br/>a tuple?"}
    CheckCM{"Has __enter__<br/>and __exit__?"}
    
    DirectConn["Store connection directly"]
    TuplePattern["Extract conn, release function"]
    CMPattern["Call __enter__()<br/>Store release function"]
    
    Factory --> CheckTuple
    CheckTuple -->|Yes| TuplePattern
    CheckTuple -->|No| CheckCM
    CheckCM -->|Yes| CMPattern
    CheckCM -->|No| DirectConn
    
    DirectConn --> Close["adapter.close() calls conn.close()"]
    TuplePattern --> Release["adapter.close() calls release_fn()"]
    CMPattern --> Exit["adapter.close() calls __exit__()"]
```

**Sources:** [memori/storage/_base.py:12-56](), [tests/storage/test_connection_factory.py:101-142]()

### Context Manager Support

The `connection_context()` function provides transactional scope for database operations:

```python
def connection_context(conn_factory):
    """Context manager that provides (conn, adapter, driver) tuple."""
    adapter = Registry().adapter(conn_factory)
    driver = Registry().driver(adapter)
    
    try:
        yield conn_factory(), adapter, driver
    finally:
        # Cleanup handled automatically
        pass
```

This is used extensively by the `DbWriterRuntime` for batch processing:

**Sources:** [memori/memory/augmentation/_db_writer.py:122-142](), [memori/memory/augmentation/_manager.py:126]()

## BaseStorageAdapter Interface

All storage adapters must implement this interface:

```mermaid
classDiagram
    class BaseStorageAdapter {
        +conn: Any
        +__init__(conn: Callable)
        +close()
        +commit()
        +execute(*args, **kwargs)
        +flush()
        +get_dialect() str
        +rollback()
        +_is_managed_resource(obj) bool
    }
    
    class SQLAlchemyAdapter {
        +get_dialect() str
        +execute(query, params)
        +commit()
        +flush()
        +rollback()
    }
    
    class DbapiAdapter {
        +get_dialect() str
        +execute(query, params)
        +commit()
        +rollback()
    }
    
    class MongoAdapter {
        +get_dialect() str
        +execute(collection, method, *args)
    }
    
    BaseStorageAdapter <|-- SQLAlchemyAdapter
    BaseStorageAdapter <|-- DbapiAdapter
    BaseStorageAdapter <|-- MongoAdapter
```

### Core Methods

| Method | Purpose | Implementation Varies By |
|--------|---------|-------------------------|
| `execute()` | Execute query or command | Adapter type (SQL vs NoSQL) |
| `commit()` | Commit current transaction | Database driver |
| `rollback()` | Rollback current transaction | Database driver |
| `flush()` | Flush pending operations | Adapter type (ORM vs raw) |
| `get_dialect()` | Return database dialect string | Connection metadata |
| `close()` | Release connection resources | Connection pattern |

**Sources:** [memori/storage/_base.py:86-100](), [tests/storage/test_connection_factory.py:6-142]()

## Database Drivers

Each driver implements database-specific operations for Memori's schema:

```mermaid
graph TB
    subgraph "Driver Classes"
        PostgreSQL["PostgreSQL Driver<br/>postgresql, cockroachdb"]
        MySQL["MySQL Driver<br/>mysql, mariadb"]
        MongoDB["MongoDB Driver<br/>mongodb"]
        SQLite["SQLite Driver<br/>sqlite"]
        Oracle["Oracle Driver<br/>oracle"]
    end
    
    subgraph "Driver Components"
        Conversation["Conversation<br/>create(), update(), read()"]
        ConversationMsg["ConversationMessage<br/>create()"]
        Entity["Entity<br/>create()"]
        EntityFact["EntityFact<br/>create(), get_embeddings()"]
        KnowledgeGraph["KnowledgeGraph<br/>create()"]
        Process["Process<br/>create()"]
        ProcessAttr["ProcessAttribute<br/>create()"]
        Session["Session<br/>create(), read()"]
        Schema["Schema / SchemaVersion<br/>create(), read(), delete()"]
    end
    
    PostgreSQL --> Conversation
    MySQL --> Conversation
    MongoDB --> Conversation
    SQLite --> Conversation
    Oracle --> Conversation
    
    Conversation --> ConversationMsg
    Conversation --> Entity
    Entity --> EntityFact
    Entity --> KnowledgeGraph
    Conversation --> Process
    Process --> ProcessAttr
    Conversation --> Session
    Conversation --> Schema
```

### Driver Table Operations

Each driver provides operations on Memori's core tables:

| Table | Operations | Purpose |
|-------|-----------|---------|
| `memori_conversation` | create, update, read, read_id_by_session_id | Conversation grouping |
| `memori_conversation_message` | create, read | Raw LLM messages |
| `memori_entity` | create | Entity records |
| `memori_entity_fact` | create, get_embeddings, get_facts_by_ids | Vectorized facts |
| `memori_knowledge_graph` | create | Semantic triples |
| `memori_process` | create | Process records |
| `memori_process_attribute` | create | Process skills/rules |
| `memori_session` | create, read | Session records |
| `memori_schema_version` | create, read, delete | Schema versioning |

**Sources:** [memori/storage/drivers/postgresql/_driver.py:31-675](), [memori/storage/drivers/mysql/_driver.py:32-671](), [memori/storage/drivers/mongodb/_driver.py:32-548]()

### Driver-Specific Behavior

Drivers handle database-specific syntax and behavior:

```mermaid
graph LR
    subgraph "PostgreSQL / CockroachDB"
        PG1["Parameterized: %s"]
        PG2["ON CONFLICT DO UPDATE"]
        PG3["requires_rollback_on_error: True"]
    end
    
    subgraph "MySQL / MariaDB"
        MY1["Parameterized: %s"]
        MY2["ON DUPLICATE KEY UPDATE"]
        MY3["requires_rollback_on_error: False"]
    end
    
    subgraph "SQLite"
        SQ1["Parameterized: ?"]
        SQ2["ON CONFLICT DO UPDATE"]
        SQ3["requires_rollback_on_error: False"]
    end
    
    subgraph "Oracle"
        OR1["Parameterized: :1, :2"]
        OR2["MERGE INTO ... USING"]
        OR3["requires_rollback_on_error: True"]
    end
    
    subgraph "MongoDB"
        MO1["Document-based queries"]
        MO2["find_one, update_one, insert_one"]
        MO3["requires_rollback_on_error: False"]
    end
```

**Key Differences:**

- **PostgreSQL/CockroachDB**: Aborts transaction on error, requires explicit `ROLLBACK`
- **MySQL/MariaDB**: Continues after errors, no rollback needed
- **SQLite**: Simpler transaction model, no rollback needed
- **Oracle**: Uses `MERGE` for upserts, requires rollback on error
- **MongoDB**: Document operations, different execution pattern

**Sources:** [memori/storage/drivers/postgresql/_driver.py:652-675](), [memori/storage/drivers/mysql/_driver.py:648-671](), [memori/storage/drivers/sqlite/_driver.py:605-627](), [memori/storage/drivers/oracle/_driver.py:614-636](), [memori/storage/drivers/mongodb/_driver.py:526-548]()

## Transaction Handling

The Storage Manager coordinates transactions across the system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Driver as Database Driver
    participant Adapter as Storage Adapter
    participant DB as Database
    
    App->>Driver: conversation.create(session_id)
    Driver->>Adapter: execute(INSERT query)
    Adapter->>DB: Execute SQL
    DB-->>Adapter: Result
    Adapter-->>Driver: Result
    Driver->>Adapter: commit()
    Adapter->>DB: COMMIT
    DB-->>Adapter: Success
    Adapter-->>Driver: Success
    Driver-->>App: conversation_id
    
    Note over Driver,DB: On Error (PostgreSQL)
    App->>Driver: entity.create(id)
    Driver->>Adapter: execute(INSERT query)
    Adapter->>DB: Execute SQL
    DB-->>Adapter: Error (constraint violation)
    Adapter->>Adapter: Check requires_rollback_on_error
    Adapter->>DB: ROLLBACK
    DB-->>Adapter: Transaction reset
    Adapter-->>Driver: Continue
```

### Error Handling and Rollback

The `requires_rollback_on_error` attribute controls error handling behavior:

```python
# PostgreSQL Driver
class Driver:
    requires_rollback_on_error = True  # Must ROLLBACK after error
    
# MySQL Driver  
class Driver:
    requires_rollback_on_error = False  # Can continue after error
```

This distinction is critical for the `DbWriterRuntime` batch processing:

**Sources:** [memori/storage/drivers/postgresql/_driver.py:659-664](), [memori/storage/drivers/mysql/_driver.py:655-660](), [memori/memory/augmentation/_db_writer.py:132-141]()

## Integration with Augmentation System

The Storage Manager integrates with the augmentation pipeline through two mechanisms:

### 1. Synchronous Operations (MemoryManager)

Direct database writes for conversation and message storage:

```mermaid
graph LR
    LLMCall["LLM API Call"]
    MemoryManager["MemoryManager.execute()"]
    StorageDriver["Driver.conversation.create()"]
    StorageDriver2["Driver.conversation.message.create()"]
    DB["Database"]
    
    LLMCall --> MemoryManager
    MemoryManager --> StorageDriver
    StorageDriver --> DB
    MemoryManager --> StorageDriver2
    StorageDriver2 --> DB
```

**Sources:** [memori/llm/_xai_wrappers.py:136]()

### 2. Asynchronous Operations (DbWriterRuntime)

Batched writes for augmentation results (facts, knowledge graph, process attributes):

```mermaid
sequenceDiagram
    participant Aug as AugmentationManager
    participant Writer as DbWriterRuntime
    participant Queue as Write Queue
    participant Thread as Writer Thread
    participant Ctx as connection_context()
    participant DB as Database
    
    Aug->>Writer: enqueue_write(WriteTask)
    Writer->>Queue: queue.put(task)
    
    Note over Thread: Background Thread Loop
    Thread->>Queue: Collect batch (up to 100 tasks)
    Thread->>Thread: Group by conn_factory
    
    loop For each factory
        Thread->>Ctx: Open connection context
        Ctx->>DB: Open connection
        
        loop For each task in batch
            Thread->>DB: task.execute(driver)
        end
        
        Thread->>DB: adapter.flush()
        Thread->>DB: adapter.commit()
        Ctx->>DB: Close connection
    end
```

### WriteTask Structure

The `WriteTask` class encapsulates deferred database operations:

```python
class WriteTask:
    def __init__(self, conn_factory, method_path, args, kwargs):
        self.conn_factory = conn_factory  # Connection factory
        self.method_path = "entity_fact.create"  # Dot-path to driver method
        self.args = (entity_id, facts, embeddings)
        self.kwargs = {}
    
    def execute(self, driver):
        # Resolves "entity_fact.create" to driver.entity_fact.create()
        method = self._resolve_method(driver, self.method_path)
        return method(*self.args, **self.kwargs)
```

**Sources:** [memori/memory/augmentation/_db_writer.py:22-51](), [memori/memory/augmentation/_manager.py:154-166](), [tests/memory/test_memory_augmentation_db_writer.py:8-25]()

### Batch Processing Configuration

The `DbWriterRuntime` is configured by the `AugmentationManager`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `db_writer_batch_size` | 100 | Max tasks per batch |
| `db_writer_batch_timeout` | 0.1s | Max wait time to collect batch |
| `db_writer_queue_size` | 1000 | Max queued tasks |

The writer thread collects tasks until either the batch size is reached or the timeout expires:

**Sources:** [memori/memory/augmentation/_manager.py:27-31](), [memori/memory/augmentation/_db_writer.py:145-157]()

## Storage Manager Initialization

The `StorageManager` is initialized in the `Memori` class constructor:

```python
class Memori:
    def __init__(self, conn: Callable[[], Any] | Any | None = None):
        self.config = Config()
        
        if conn is None:
            conn = self._get_default_connection()
        
        # Initialize StorageManager
        self.config.storage = StorageManager(self.config).start(conn)
        
        # AugmentationManager also uses the same connection
        self.config.augmentation = AugmentationManager(self.config).start(conn)
```

The `start()` method:
1. Accepts a connection factory or instance
2. Wraps non-callable connections in a lambda
3. Returns self for method chaining

**Sources:** [memori/__init__.py:87-92](), [memori/memory/augmentation/_manager.py:47-72]()

## Schema Management

Drivers provide schema migrations through the `migrations` attribute:

```python
@Registry.register_driver("postgresql")
class Driver:
    migrations = [
        migration_001_initial_schema,
        migration_002_add_embeddings,
        # ...
    ]
    
    def __init__(self, conn: BaseStorageAdapter):
        self.schema = Schema(conn)
```

The `Schema` and `SchemaVersion` classes track applied migrations:

```python
# Check current schema version
version = driver.schema.version.read()

# Apply migration
driver.schema.version.create(2)
```

**Sources:** [memori/storage/drivers/postgresql/_driver.py:652-675](), [memori/storage/drivers/postgresql/_driver.py:612-650]()

## Connection Release and Cleanup

The Storage Manager supports graceful shutdown through the `close()` method:

```python
class Memori:
    def close(self) -> None:
        """Close the underlying storage connection/session."""
        storage = getattr(self.config, "storage", None)
        adapter = getattr(storage, "adapter", None) if storage is not None else None
        if adapter is None:
            return
        try:
            adapter.close()
        except Exception:
            pass
    
    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
```

This ensures proper cleanup of:
- Database connections
- Connection pool resources
- SQLAlchemy sessions
- PyMongo client connections

**Sources:** [memori/__init__.py:143-162](), [memori/storage/_base.py:43-55]()

## Usage Examples

### Basic Initialization

```python
import psycopg
from memori import Memori

# With connection factory
conn = lambda: psycopg.connect("postgresql://...")
mem = Memori(conn=conn)

# With environment variable (default)
# MEMORI_COCKROACHDB_CONNECTION_STRING=postgresql://...
mem = Memori()  # Uses default connection
```

### Using Context Manager

```python
with Memori(conn=conn) as mem:
    mem.attribution(entity_id="user123")
    # ... use Memori
# Connection automatically closed
```

### Manual Connection Management

```python
mem = Memori(conn=conn)
try:
    # Use Memori
    mem.recall("user preferences")
finally:
    mem.close()  # Explicitly release connection
```

**Sources:** [memori/__init__.py:72-111](), [memori/__init__.py:143-162]()

---

# Page: Configuration

# Configuration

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
- [memori/_config.py](memori/_config.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)

</details>



This document describes Memori's configuration system, including environment variables, the `Config` object, connection management, and runtime configuration options. Configuration controls database connections, API authentication, attribution settings, and session management.

For information about database setup and schema building, see [Database Setup](#2.4). For details on the CLI commands that help with configuration, see [CLI Overview](#8.1).

---

## Overview

Memori's configuration system provides a unified interface for managing all runtime settings through a combination of environment variables, constructor parameters, and runtime API calls. The `Config` object is accessible via `mem.config` and serves as the central configuration hub.

**Sources:** [memori/__init__.py:18](), [memori/__init__.py:35-44]()

---

## Configuration Architecture

```mermaid
graph TB
    subgraph "Initialization"
        CONSTRUCTOR["Memori(conn=...)"]
        ENV_VARS["Environment Variables"]
    end
    
    subgraph "Config Object"
        CONFIG["Config()"]
        API_KEY["config.api_key"]
        ENTERPRISE["config.enterprise"]
        SESSION["config.session_id"]
        ENTITY["config.entity_id"]
        PROCESS["config.process_id"]
        STORAGE["config.storage"]
        AUGMENTATION["config.augmentation"]
    end
    
    subgraph "Runtime Configuration"
        ATTRIBUTION["mem.attribution()"]
        NEW_SESSION["mem.new_session()"]
        SET_SESSION["mem.set_session()"]
    end
    
    CONSTRUCTOR --> CONFIG
    ENV_VARS --> API_KEY
    ENV_VARS --> ENTERPRISE
    CONFIG --> SESSION
    
    ATTRIBUTION --> ENTITY
    ATTRIBUTION --> PROCESS
    
    NEW_SESSION --> SESSION
    SET_SESSION --> SESSION
    
    CONSTRUCTOR --> STORAGE
    CONSTRUCTOR --> AUGMENTATION
```

**Sources:** [memori/__init__.py:33-44](), [memori/__init__.py:63-88]()

---

## Environment Variables

Memori reads several environment variables at initialization to configure system behavior. These variables provide global settings that affect all Memori instances.

### MEMORI_API_KEY

**Purpose:** Authenticates with the Advanced Augmentation service for increased rate limits.

**Type:** String (API key)

**Default:** `None` (uses IP-based rate limiting)

**Usage:**
```bash
export MEMORI_API_KEY="your-api-key-here"
```

The API key is automatically read during `Memori` initialization and stored in `config.api_key`.

**Sources:** [memori/__init__.py:36](), [README.md:232-233]()

---

### MEMORI_ENTERPRISE

**Purpose:** Enables enterprise features when set to "1".

**Type:** String ("0" or "1")

**Default:** "0" (enterprise features disabled)

**Usage:**
```bash
export MEMORI_ENTERPRISE="1"
```

This flag is checked during initialization and converted to a boolean stored in `config.enterprise`.

**Sources:** [memori/__init__.py:37]()

---

### MEMORI_COCKROACHDB_CONNECTION_STRING

**Purpose:** Provides a default database connection when no `conn` parameter is passed to the `Memori` constructor.

**Type:** String (database connection URL)

**Default:** None (raises `RuntimeError` if no connection provided)

**Usage:**
```bash
export MEMORI_COCKROACHDB_CONNECTION_STRING="postgresql://user:pass@host:port/db"
```

When set, Memori creates a connection factory using `psycopg.connect()` with this string.

**Sources:** [memori/__init__.py:54-61]()

---

## Config Object

The `Config` object is instantiated during `Memori` initialization and is accessible via `mem.config`. It serves as the central registry for all configuration state.

```mermaid
classDiagram
    class Config {
        +str api_key
        +bool enterprise
        +UUID session_id
        +str entity_id
        +str process_id
        +StorageManager storage
        +AugmentationManager augmentation
        +reset_cache()
    }
    
    class Memori {
        +Config config
        +attribution()
        +new_session()
        +set_session()
    }
    
    class StorageManager {
        +build()
        +Connection conn
    }
    
    class AugmentationManager {
        +Connection conn
    }
    
    Memori --> Config
    Config --> StorageManager
    Config --> AugmentationManager
```

**Sources:** [memori/__init__.py:35-44]()

---

## Config Properties

### api_key

**Type:** `str | None`

**Description:** API key for Advanced Augmentation service. Automatically populated from `MEMORI_API_KEY` environment variable.

**Access:** `mem.config.api_key`

---

### enterprise

**Type:** `bool`

**Description:** Flag indicating whether enterprise features are enabled. Set via `MEMORI_ENTERPRISE` environment variable.

**Access:** `mem.config.enterprise`

---

### session_id

**Type:** `UUID`

**Description:** Unique identifier for the current conversation session. Auto-generated during initialization and can be modified via session management methods.

**Access:** `mem.config.session_id`

**Example:**
```python
current_session = mem.config.session_id
```

**Sources:** [memori/__init__.py:38](), [README.md:95](), [docs/getting-started/basic-usage.md:160]()

---

### entity_id

**Type:** `str | None`

**Description:** Identifier for the entity (person, place, or thing) to which memories are attributed. Set via `mem.attribution()`.

**Constraints:** Maximum 100 characters

**Access:** `mem.config.entity_id`

**Sources:** [memori/__init__.py:63-74]()

---

### process_id

**Type:** `str | None`

**Description:** Identifier for the process (agent, LLM interaction, or program) to which memories are attributed. Set via `mem.attribution()`.

**Constraints:** Maximum 100 characters

**Access:** `mem.config.process_id`

**Sources:** [memori/__init__.py:63-74]()

---

### storage

**Type:** `StorageManager`

**Description:** Manages database connections and schema operations. Initialized with the connection factory provided to the `Memori` constructor.

**Access:** `mem.config.storage`

**Key Method:** `build()` - Creates or updates database schema

**Sources:** [memori/__init__.py:43](), [README.md:117]()

---

### augmentation

**Type:** `AugmentationManager`

**Description:** Manages background augmentation processing including fact extraction and embedding generation.

**Access:** `mem.config.augmentation`

**Sources:** [memori/__init__.py:44]()

---

## Connection Configuration

Database connections are configured via the `conn` parameter passed to the `Memori` constructor. This parameter accepts either a connection factory callable or a direct connection object.

```mermaid
graph LR
    subgraph "Connection Factory Options"
        CALLABLE["Callable[[], Any]"]
        DIRECT["Direct Connection"]
        ENV["MEMORI_COCKROACHDB_<br/>CONNECTION_STRING"]
    end
    
    subgraph "Memori Initialization"
        CONSTRUCTOR["Memori(conn=...)"]
        DEFAULT["_get_default_connection()"]
    end
    
    subgraph "Managers"
        STORAGE["StorageManager(config)"]
        AUGMENTATION["AugmentationManager(config)"]
    end
    
    CALLABLE --> CONSTRUCTOR
    DIRECT --> CONSTRUCTOR
    ENV --> DEFAULT
    DEFAULT --> CONSTRUCTOR
    
    CONSTRUCTOR --> STORAGE
    CONSTRUCTOR --> AUGMENTATION
```

**Sources:** [memori/__init__.py:34](), [memori/__init__.py:40-44](), [memori/__init__.py:53-61]()

---

### Connection Factory Pattern

**Recommended:** Pass a callable that returns a new connection each time it's invoked.

**Example with SQLAlchemy:**
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///memori.db")
Session = sessionmaker(bind=engine)

mem = Memori(conn=Session)
```

**Example with DB API 2.0:**
```python
import psycopg

def connection_factory():
    return psycopg.connect("postgresql://user:pass@host/db")

mem = Memori(conn=connection_factory)
```

**Sources:** [README.md:144-148](), [docs/getting-started/basic-usage.md:87-91]()

---

### Default Connection via Environment Variable

If no `conn` parameter is provided, Memori attempts to use `MEMORI_COCKROACHDB_CONNECTION_STRING`:

```python
# No conn parameter provided
mem = Memori()  # Uses MEMORI_COCKROACHDB_CONNECTION_STRING
```

If neither `conn` nor the environment variable is set, a `RuntimeError` is raised:
> "No connection factory provided. Either pass 'conn' parameter or set MEMORI_COCKROACHDB_CONNECTION_STRING environment variable."

**Sources:** [memori/__init__.py:53-61]()

---

## Attribution Configuration

Attribution defines the context for memory creation by specifying who (entity) and what (process) is involved in LLM interactions. Attribution is required for Memori to create memories.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Memori as "Memori Instance"
    participant Config as "Config Object"
    
    App->>Memori: mem.attribution(entity_id, process_id)
    Memori->>Memori: Validate lengths (≤100 chars)
    Memori->>Config: config.entity_id = entity_id
    Memori->>Config: config.process_id = process_id
    Memori-->>App: Returns self
    
    Note over App,Config: Without attribution, no memories are created
```

**Sources:** [memori/__init__.py:63-79]()

---

### Setting Attribution

**Method:** `mem.attribution(entity_id=None, process_id=None)`

**Parameters:**
| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `entity_id` | `str \| None` | Identifier for person, place, or thing | Max 100 characters |
| `process_id` | `str \| None` | Identifier for agent, program, or interaction | Max 100 characters |

**Returns:** `self` (allows method chaining)

**Example:**
```python
mem.attribution(entity_id="user-123", process_id="my-ai-bot")
```

**Validation:** Both parameters are converted to strings and checked for length. A `RuntimeError` is raised if either exceeds 100 characters.

**Sources:** [memori/__init__.py:63-79](), [README.md:79](), [docs/getting-started/basic-usage.md:149-154]()

---

### Attribution Dimensions

| Dimension | Config Property | Scope | Example |
|-----------|----------------|-------|---------|
| **Entity** | `config.entity_id` | WHO - Person, place, or thing | `"user_123"`, `"customer_abc"` |
| **Process** | `config.process_id` | WHAT - Agent, program, or interaction | `"chatbot_v2"`, `"support_agent"` |
| **Session** | `config.session_id` | WHEN - Conversation group | Auto-generated UUID |

**Sources:** [README.md:203-207](), [docs/getting-started/basic-usage.md:39-44]()

---

## Session Configuration

Sessions group related LLM interactions together. Sessions are automatically managed but can be explicitly controlled when needed.

### Auto-Generated Sessions

By default, Memori generates a new session UUID during initialization:

```python
mem = Memori(conn=Session)
# config.session_id is automatically set to uuid4()
```

**Sources:** [memori/__init__.py:38]()

---

### Creating a New Session

**Method:** `mem.new_session()`

**Purpose:** Starts a new session and resets any cached data.

**Returns:** `self` (allows method chaining)

**Example:**
```python
mem.new_session()
# config.session_id is now a new UUID
```

**Side Effects:**
- Generates new `session_id` via `uuid4()`
- Calls `config.reset_cache()` to clear cached state

**Sources:** [memori/__init__.py:81-84](), [README.md:89]()

---

### Setting an Existing Session

**Method:** `mem.set_session(id)`

**Purpose:** Switches to a specific existing session.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | `UUID \| str` | Session identifier to switch to |

**Returns:** `self` (allows method chaining)

**Example:**
```python
# Save current session
session_id = mem.config.session_id

# Later, restore the session
mem.set_session(session_id)
```

**Sources:** [memori/__init__.py:86-88](), [README.md:95-100](), [docs/getting-started/basic-usage.md:166]()

---

## Storage Configuration

The storage configuration manages database schema creation and updates. The `config.storage` property provides access to the `StorageManager` instance.

### Building Database Schema

**Method:** `mem.config.storage.build()`

**Purpose:** Creates or updates the database schema with all required tables for Memori.

**Usage Pattern:**
```python
# One-time setup or after Memori updates
Memori(conn=db_session_factory).config.storage.build()
```

**When to Execute:**
- Once during initial setup
- After updating Memori to a new version
- Via CI/CD pipeline for automated deployments
- Before running tests in integration environments

**Tables Created:**
- `memori_entity` - Entity registry
- `memori_process` - Process registry
- `memori_session` - Session tracking
- `memori_conversation` - Conversation metadata
- `memori_conversation_message` - Individual messages
- `memori_entity_fact` - Extracted facts with embeddings
- `memori_process_attribute` - Process attributes
- `memori_subject`, `memori_predicate`, `memori_object` - Knowledge graph triples
- `memori_knowledge_graph` - Triple relationships

**Schema Migrations:** Automatic - schema updates are applied when `build()` is called with a new version.

**Sources:** [README.md:114-118](), [docs/getting-started/basic-usage.md:20-35](), [docs/advanced-augmentation.md:9-13]()

---

## Configuration Workflow

```mermaid
flowchart TD
    START["Application Start"]
    SET_ENV["Set Environment Variables<br/>(MEMORI_API_KEY, etc.)"]
    INIT["Initialize Memori<br/>mem = Memori(conn=factory)"]
    BUILD["Build Schema<br/>mem.config.storage.build()"]
    ATTRIB["Set Attribution<br/>mem.attribution(entity, process)"]
    REGISTER["Register LLM Client<br/>mem.openai.register(client)"]
    USE["Use LLM Client<br/>Memories Automatically Created"]
    SESSION_MGMT{"Need New<br/>Session?"}
    NEW_SESSION["mem.new_session()"]
    
    START --> SET_ENV
    SET_ENV --> INIT
    INIT --> BUILD
    BUILD --> ATTRIB
    ATTRIB --> REGISTER
    REGISTER --> USE
    USE --> SESSION_MGMT
    SESSION_MGMT -->|Yes| NEW_SESSION
    SESSION_MGMT -->|No| USE
    NEW_SESSION --> USE
```

**Sources:** [README.md:132-165](), [docs/getting-started/basic-usage.md:76-108]()

---

## Configuration Summary Table

| Configuration Aspect | Set Via | Access Via | Scope |
|---------------------|---------|------------|-------|
| API Key | `MEMORI_API_KEY` env var | `mem.config.api_key` | Global |
| Enterprise Mode | `MEMORI_ENTERPRISE` env var | `mem.config.enterprise` | Global |
| Default Connection | `MEMORI_COCKROACHDB_CONNECTION_STRING` env var | Constructor fallback | Global |
| Database Connection | `Memori(conn=...)` constructor | `mem.config.storage` | Instance |
| Entity ID | `mem.attribution(entity_id=...)` | `mem.config.entity_id` | Instance |
| Process ID | `mem.attribution(process_id=...)` | `mem.config.process_id` | Instance |
| Session ID | Auto-generated or `mem.set_session()` | `mem.config.session_id` | Instance |
| Schema | `mem.config.storage.build()` | Database tables | Persistent |

**Sources:** [memori/__init__.py:33-88](), [README.md:42-165]()

---

## Best Practices

### 1. Environment Variables for Deployment

Set environment variables in production deployment configurations rather than hardcoding them:

```bash
# Production environment
export MEMORI_API_KEY="prod-api-key"
export MEMORI_ENTERPRISE="1"
export MEMORI_COCKROACHDB_CONNECTION_STRING="postgresql://..."
```

---

### 2. Schema Management

Execute `config.storage.build()` as part of your deployment pipeline:

```python
# migrations.py or deployment script
from memori import Memori

def migrate_schema(conn_factory):
    """Run Memori schema migrations"""
    Memori(conn=conn_factory).config.storage.build()
```

---

### 3. Attribution Strategy

Set attribution once at the start of a user session or request:

```python
# At request/session start
def initialize_memori_for_user(user_id, app_name):
    mem = Memori(conn=db_factory)
    mem.attribution(entity_id=user_id, process_id=app_name)
    return mem
```

---

### 4. Session Boundaries

Call `mem.new_session()` at natural conversation boundaries:

```python
# When starting a new conversation topic
if user_starts_new_topic:
    mem.new_session()
```

**Sources:** [README.md:83-100](), [docs/getting-started/basic-usage.md:145-168]()

---

# Page: Network API and Error Handling

# Network API and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [memori/_config.py](memori/_config.py)
- [memori/_exceptions.py](memori/_exceptions.py)
- [memori/_network.py](memori/_network.py)
- [memori/memory/augmentation/augmentations/memori/_augmentation.py](memori/memory/augmentation/augmentations/memori/_augmentation.py)
- [tests/test_legacy_package_warning.py](tests/test_legacy_package_warning.py)
- [tests/test_network.py](tests/test_network.py)

</details>



This document describes the network communication layer between the Memori SDK and the Memori API service, including the `Api` class, retry logic, error handling, and exception hierarchy. The network layer is primarily used for advanced augmentation requests that extract facts and semantic triples from conversations.

For information about the augmentation process itself, see [Advanced Augmentation](#7.1). For configuration options affecting network behavior, see [Configuration](#10.4).

## Overview

The network layer is implemented in the `Api` class [memori/_network.py:34-316]() and provides both synchronous and asynchronous HTTP methods. The primary use case is sending conversation data to the Memori API's augmentation endpoint, which returns extracted facts, triples, and conversation summaries.

### Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `Api` | [memori/_network.py:34-316]() | Main HTTP client for Memori API communication |
| `_ApiRetryRecoverable` | [memori/_network.py:313-316]() | Custom retry strategy for recoverable 5xx errors |
| Exception hierarchy | [memori/_exceptions.py:15-51]() | Typed exceptions for different error scenarios |

Sources: [memori/_network.py:1-316](), [memori/_exceptions.py:1-72]()

## Api Class Architecture

The `Api` class handles all HTTP communication with the Memori API service, including URL routing, authentication, SSL certificate management, and automatic retries.

```mermaid
graph TB
    subgraph "Client Code"
        AugManager["AugmentationManager"]
        CLICommands["CLI Commands"]
    end
    
    subgraph "Api Class (memori/_network.py)"
        ApiInit["__init__(config: Config)"]
        AugAsync["augmentation_async(payload: dict)"]
        Post["post(route, json=None)"]
        PostAsync["post_async(route, json=None)"]
        Get["get(route)"]
        GetAsync["get_async(route)"]
        Patch["patch(route, json=None)"]
        Delete["delete(route)"]
        
        Headers["headers()"]
        Url["url(route)"]
        Session["__session()"]
        RequestAsync["__request_async(method, route, json)"]
    end
    
    subgraph "HTTP Adapters"
        RetryAdapter["_ApiRetryRecoverable"]
        HTTPAdapter["requests.HTTPAdapter"]
        AiohttpSession["aiohttp.ClientSession"]
    end
    
    subgraph "Memori API Service"
        AugEndpoint["/v1/sdk/augmentation"]
        OtherEndpoints["/v1/..."]
    end
    
    AugManager --> AugAsync
    CLICommands --> Get
    CLICommands --> Post
    CLICommands --> PostAsync
    
    AugAsync --> RequestAsync
    PostAsync --> RequestAsync
    GetAsync --> RequestAsync
    
    Post --> Session
    Get --> Session
    Patch --> Session
    Delete --> Session
    
    Session --> RetryAdapter
    RetryAdapter --> HTTPAdapter
    
    AugAsync --> AiohttpSession
    RequestAsync --> AiohttpSession
    
    AugAsync --> Headers
    Post --> Headers
    Get --> Headers
    
    AugAsync --> Url
    Post --> Url
    
    AugAsync --> AugEndpoint
    Post --> OtherEndpoints
```

Sources: [memori/_network.py:34-316](), [memori/memory/augmentation/augmentations/memori/_augmentation.py:127-152]()

### Initialization and Environment Detection

The `Api` class automatically selects the appropriate API endpoint and authentication key based on environment variables:

[memori/_network.py:35-53]()

| Environment | API Base URL | API Key |
|-------------|--------------|---------|
| Production (default) | `https://api.memorilabs.ai` | `96a7ea3e-11c2-428c-b9ae-5a168363dc80` |
| Test mode (`MEMORI_TEST_MODE=1`) | `https://staging-api.memorilabs.ai` | `c18b1022-7fe2-42af-ab01-b1f9139184f0` |
| Custom (`MEMORI_API_URL_BASE` set) | Custom URL | `c18b1022-7fe2-42af-ab01-b1f9139184f0` |

The URL construction follows this pattern: [memori/_network.py:309-310]()

```
{base_url}/v1/{route}
```

Sources: [memori/_network.py:35-53](), [memori/_network.py:309-310](), [tests/test_network.py:46-87]()

### Authentication

The API supports two authentication modes:

1. **Anonymous mode**: Uses only `X-Memori-API-Key` header (for basic operations with quota limits)
2. **Authenticated mode**: Adds `Authorization: Bearer {MEMORI_API_KEY}` header when `MEMORI_API_KEY` environment variable is set

[memori/_network.py:199-209]()

The `_is_anonymous()` method determines the current mode: [memori/_network.py:208-209]()

Sources: [memori/_network.py:199-209](), [tests/test_network.py:98-112](), [tests/test_network.py:659-666]()

## Augmentation Endpoint

The primary network operation is the augmentation request, which sends conversation data to the Memori API for fact extraction and semantic analysis.

```mermaid
sequenceDiagram
    participant AM as "AugmentationManager"
    participant Api as "Api.augmentation_async()"
    participant SSL as "SSL Context (certifi)"
    participant Session as "aiohttp.ClientSession"
    participant Memori as "Memori API /v1/sdk/augmentation"
    
    AM->>Api: augmentation_async(payload)
    Api->>Api: url('sdk/augmentation')
    Api->>Api: headers()
    Api->>SSL: create_default_context(cafile=certifi.where())
    
    Api->>Session: ClientSession(connector=TCPConnector(ssl=ssl_context))
    
    Session->>Memori: POST with payload
    Note over Session,Memori: timeout=30s
    
    alt Success (200)
        Memori-->>Session: JSON response with facts/triples
        Session-->>Api: response data
        Api-->>AM: dict with entity facts, triples, summary
    else Rate Limit (429) Anonymous
        Memori-->>Session: 429 status
        Session-->>Api: Read error message
        Api->>Api: QuotaExceededError
        Api-->>AM: raise QuotaExceededError
    else Rate Limit (429) Authenticated
        Memori-->>Session: 429 status
        Session-->>Api: Ignore rate limit
        Api-->>AM: return {}
    else Validation Error (422)
        Memori-->>Session: 422 status
        Session-->>Api: Read validation details
        Api->>Api: MemoriApiValidationError
        Api-->>AM: raise MemoriApiValidationError
    else Request Rejected (433)
        Memori-->>Session: 433 status
        Session-->>Api: Read rejection reason
        Api->>Api: MemoriApiRequestRejectedError
        Api-->>AM: raise MemoriApiRequestRejectedError
    else Other 4xx
        Memori-->>Session: 4xx status
        Session-->>Api: Read error message
        Api->>Api: MemoriApiClientError
        Api-->>AM: raise MemoriApiClientError
    else SSL Error
        Session->>Api: ssl.SSLError / aiohttp.ClientSSLError
        Api->>Api: MemoriApiError with helpful message
        Api-->>AM: raise MemoriApiError
    else Network/Timeout
        Session->>Api: ClientError / TimeoutError
        Api->>Api: MemoriApiError
        Api-->>AM: raise MemoriApiError
    end
```

Sources: [memori/_network.py:55-152](), [tests/test_network.py:233-313]()

### Augmentation Request Flow

The `augmentation_async()` method implements comprehensive error handling:

[memori/_network.py:55-152]()

**Key features:**
- Uses `aiohttp.ClientSession` with SSL context from `certifi`
- 30-second timeout per request
- Reads error payloads to extract helpful messages
- Different behavior for anonymous vs authenticated users on 429 errors
- Specific error types for 422 (validation), 433 (rejection), and other 4xx errors

Sources: [memori/_network.py:55-152](), [tests/test_network.py:425-657]()

## Retry Logic

The SDK implements two retry mechanisms: one for synchronous requests and one for asynchronous requests.

### Synchronous Retry (_ApiRetryRecoverable)

Synchronous HTTP methods use a custom `urllib3.Retry` subclass that retries only on 5xx server errors:

[memori/_network.py:313-316]()

This retry adapter is configured in the `__session()` method:

[memori/_network.py:292-307]()

**Configuration:**
- Retries: 5 attempts
- Backoff factor: 1 (exponential: 1s, 2s, 4s, 8s, 16s)
- Allowed methods: GET, PATCH, POST, PUT, DELETE
- Only retries on 500-599 status codes

Sources: [memori/_network.py:292-316](), [tests/test_network.py:32-44](), [tests/test_network.py:408-423]()

### Asynchronous Retry Logic

The `__request_async()` method implements manual retry logic with exponential backoff:

[memori/_network.py:211-290]()

```mermaid
graph TB
    Start["__request_async(method, route, json)"]
    Attempt["attempts = 0<br/>max_retries = 5<br/>backoff_factor = 1"]
    Request["aiohttp.ClientSession.request()"]
    Success["Return JSON response"]
    
    CheckStatus{"Status 5xx?"}
    CheckRetries{"attempts >= max_retries?"}
    Sleep["sleep = backoff_factor * 2^attempts<br/>await asyncio.sleep(sleep)"]
    Increment["attempts += 1"]
    RaiseError["Raise error"]
    
    CheckException{"Exception?"}
    CheckExceptionRetries{"attempts >= max_retries?"}
    
    Start --> Attempt
    Attempt --> Request
    Request --> CheckException
    
    CheckException -->|No exception| Success
    CheckException -->|ClientResponseError| CheckStatus
    CheckException -->|Other exception| CheckExceptionRetries
    
    CheckStatus -->|"Non-5xx (4xx, etc)"| RaiseError
    CheckStatus -->|"5xx"| CheckRetries
    
    CheckRetries -->|Yes| RaiseError
    CheckRetries -->|No| Sleep
    
    CheckExceptionRetries -->|Yes| RaiseError
    CheckExceptionRetries -->|No| Sleep
    
    Sleep --> Increment
    Increment --> Request
```

**Retry behavior:**
- Retries on 5xx server errors
- Retries on generic exceptions (network errors, timeouts)
- Does NOT retry on 4xx client errors
- Maximum 5 attempts
- Exponential backoff: 1s, 2s, 4s, 8s, 16s

Sources: [memori/_network.py:211-290](), [tests/test_network.py:142-230](), [tests/test_network.py:356-405]()

## Error Hierarchy

The SDK defines a specific exception hierarchy for API errors, allowing applications to handle different failure scenarios appropriately:

```mermaid
graph TB
    Exception["Exception"]
    
    QuotaError["QuotaExceededError"]
    MemoriApiError["MemoriApiError"]
    
    ClientError["MemoriApiClientError<br/>(status_code, message, details)"]
    
    ValidationError["MemoriApiValidationError<br/>(422)"]
    RejectedError["MemoriApiRequestRejectedError<br/>(433)"]
    
    Exception --> QuotaError
    Exception --> MemoriApiError
    
    MemoriApiError --> ClientError
    
    ClientError --> ValidationError
    ClientError --> RejectedError
    
    style QuotaError fill:#fff
    style MemoriApiError fill:#fff
    style ClientError fill:#fff
    style ValidationError fill:#fff
    style RejectedError fill:#fff
```

Sources: [memori/_exceptions.py:15-51]()

### Exception Classes

#### QuotaExceededError

Raised when anonymous users exceed their quota (HTTP 429):

[memori/_exceptions.py:15-24]()

**When raised:**
- Status code 429 in anonymous mode
- Message extracted from API response or default message displayed

**Default message:**
```
your IP address is over quota; register for an API key now: https://app.memorilabs.ai/signup
```

Sources: [memori/_exceptions.py:15-24](), [memori/_network.py:97-106](), [tests/test_network.py:425-509]()

#### MemoriApiError

Base exception for all Memori API errors:

[memori/_exceptions.py:27-28]()

**When raised:**
- SSL/TLS certificate errors (with helpful message about corporate proxies)
- Network timeouts
- Generic connection failures

Sources: [memori/_exceptions.py:27-28](), [memori/_network.py:140-152](), [tests/test_network.py:612-630]()

#### MemoriApiClientError

Base class for HTTP 4xx client errors, containing status code and details:

[memori/_exceptions.py:31-42]()

**Attributes:**
- `status_code`: HTTP status code (e.g., 400, 404)
- `message`: Human-readable error message
- `details`: Additional error details from API response

Sources: [memori/_exceptions.py:31-42](), [memori/_network.py:126-133](), [tests/test_network.py:586-609]()

#### MemoriApiValidationError

Raised for HTTP 422 validation errors:

[memori/_exceptions.py:45-46]()

**When raised:**
- Augmentation payload structure is invalid
- Required fields are missing
- Data types don't match expectations

Sources: [memori/_exceptions.py:45-46](), [memori/_network.py:108-115](), [tests/test_network.py:534-557]()

#### MemoriApiRequestRejectedError

Raised for HTTP 433 request rejection:

[memori/_exceptions.py:49-50]()

**When raised:**
- Request is rejected (status code 433)
- Often indicates SSL inspection or proxy issues
- API suggests contacting support@memorilabs.ai

Sources: [memori/_exceptions.py:49-50](), [memori/_network.py:117-124](), [tests/test_network.py:560-583]()

## HTTP Methods

The `Api` class provides both synchronous and asynchronous HTTP methods for different operations.

### Method Catalog

| Method | Sync/Async | Purpose | Retry Strategy |
|--------|------------|---------|----------------|
| `augmentation_async()` | Async | Send augmentation payload | None (single attempt) |
| `post()` | Sync | POST requests | `_ApiRetryRecoverable` |
| `post_async()` | Async | Async POST | Manual retry in `__request_async()` |
| `get()` | Sync | GET requests | `_ApiRetryRecoverable` |
| `get_async()` | Async | Async GET | Manual retry in `__request_async()` |
| `patch()` | Sync | PATCH requests | `_ApiRetryRecoverable` |
| `patch_async()` | Async | Async PATCH | Manual retry in `__request_async()` |
| `delete()` | Sync | DELETE requests | `_ApiRetryRecoverable` |

Sources: [memori/_network.py:154-197]()

### Synchronous Methods

Synchronous methods use `requests.Session` with the `_ApiRetryRecoverable` adapter:

[memori/_network.py:187-194]()

All synchronous methods follow this pattern:
1. Create session with retry adapter
2. Make HTTP request with headers
3. Call `raise_for_status()` to raise exceptions on errors
4. Return JSON response

Sources: [memori/_network.py:154-194](), [tests/test_network.py:114-140]()

### Asynchronous Methods

Asynchronous methods delegate to `__request_async()` which implements manual retry logic:

[memori/_network.py:196-197]()

The `__request_async()` method handles:
- Creating `aiohttp.ClientSession` for each request
- 30-second timeout
- Exponential backoff on 5xx errors and generic exceptions
- Maximum 5 retry attempts

Sources: [memori/_network.py:196-197](), [memori/_network.py:211-290]()

## SSL/TLS Certificate Handling

The augmentation endpoint uses `certifi` for SSL certificate verification to avoid certificate issues:

[memori/_network.py:58]()

```python
ssl_context = ssl.create_default_context(cafile=certifi.where())
```

This ensures the SDK works correctly even in environments with corporate SSL inspection or custom certificate authorities.

**Error handling:**

When SSL errors occur, the SDK raises `MemoriApiError` with a helpful message:

[memori/_network.py:140-146]()

```
Memori API request failed due to an SSL/TLS certificate error.
This is often caused by corporate proxies/SSL inspection.
Try updating your CA certificates and try again.
```

Sources: [memori/_network.py:58](), [memori/_network.py:140-146](), [tests/test_network.py:612-630]()

## Configuration

Network behavior can be configured through the `Config` class:

[memori/_config.py:76-82]()

| Configuration | Default | Purpose |
|---------------|---------|---------|
| `request_backoff_factor` | `1` | Base for exponential backoff |
| `request_num_backoff` | `5` | Maximum retry attempts |
| `request_secs_timeout` | `5` | Request timeout in seconds |
| `raise_final_request_attempt` | `True` | Raise exception on final retry |

Note: The actual retry configuration is hardcoded in the `Api` class and doesn't currently use these config values. The `__request_async()` method uses `max_retries=5` and `backoff_factor=1` directly [memori/_network.py:215-216]().

Sources: [memori/_config.py:76-82](), [memori/_network.py:215-216]()

## Usage Patterns

### From Augmentation Pipeline

The augmentation pipeline uses the API to extract facts:

[memori/memory/augmentation/augmentations/memori/_augmentation.py:127-152]()

```python
api = Api(self.config)
try:
    api_response = await api.augmentation_async(payload)
except QuotaExceededError:
    raise  # Re-raise quota errors
except Exception:
    # Log and continue without augmentation
    return ctx
```

### Error Handling Example

```python
from memori._network import Api
from memori._exceptions import (
    QuotaExceededError,
    MemoriApiValidationError,
    MemoriApiRequestRejectedError,
    MemoriApiClientError,
    MemoriApiError,
)

api = Api(config)

try:
    result = await api.augmentation_async(payload)
except QuotaExceededError as e:
    # User exceeded quota - prompt for API key registration
    print(f"Quota exceeded: {e}")
except MemoriApiValidationError as e:
    # Invalid payload structure
    print(f"Validation error {e.status_code}: {e}")
    print(f"Details: {e.details}")
except MemoriApiRequestRejectedError as e:
    # Request rejected (often SSL inspection)
    print(f"Request rejected: {e}")
    print("Check for corporate proxy/SSL inspection")
except MemoriApiClientError as e:
    # Other 4xx errors
    print(f"Client error {e.status_code}: {e}")
except MemoriApiError as e:
    # Network errors, SSL errors, timeouts
    print(f"Network error: {e}")
```

Sources: [memori/memory/augmentation/augmentations/memori/_augmentation.py:143-152](), [tests/test_network.py:425-657]()

## Testing

The network layer includes comprehensive test coverage:

| Test Category | Coverage |
|---------------|----------|
| Initialization | Environment detection, URL/key selection |
| URL construction | Route formatting |
| Authentication | Anonymous vs authenticated headers |
| Retry logic | 5xx retries, 4xx failures, max attempts |
| Error handling | All exception types, SSL errors |
| Quota enforcement | Anonymous 429, authenticated 429 |
| HTTP methods | POST, GET, PATCH, DELETE (sync and async) |

The test suite uses mocking to simulate various API responses and error conditions without making actual network calls.

Sources: [tests/test_network.py:1-667]()
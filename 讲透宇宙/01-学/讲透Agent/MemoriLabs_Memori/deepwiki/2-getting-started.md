<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 2 Getting Started · fetched 2026-11-13 -->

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


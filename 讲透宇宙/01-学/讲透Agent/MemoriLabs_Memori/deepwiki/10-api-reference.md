<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 10 API Reference · fetched 2026-11-13 -->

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


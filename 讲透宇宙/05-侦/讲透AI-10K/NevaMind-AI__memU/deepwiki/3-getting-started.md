<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 3 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This page guides you through installing MemU, setting up your first `MemoryService` instance, and running basic memory operations. By the end, you will have processed your first resource and retrieved relevant memories.

For detailed API documentation, see [Python SDK Reference](#4). For production deployment guidance, see [Server Deployment](#6).

---

## Prerequisites

Before starting, ensure you have:

| Requirement | Details |
|------------|---------|
| **Python Version** | Python 3.13 or higher [pyproject.toml:10-10]() |
| **API Key** | OpenAI API key (or compatible LLM provider) |
| **Optional: Database** | PostgreSQL with pgvector extension (for production) [pyproject.toml:70-70]() |

---

## Installation

MemU is distributed via PyPI as `memu-py`. It uses the `maturin` build system to integrate high-performance Rust components. For detailed installation instructions, see [Installation](#3.1).

**Quick Install:**

```bash
pip install memu-py
```

**Development Install:**

```bash
git clone https://github.com/NevaMind-AI/memU
cd memU
pip install -e .
```

Sources: [README.md:9-11](), [pyproject.toml:1-40]()

---

## Your First Memory Operation

This example demonstrates the complete MemU workflow: initialize the service, memorize a conversation, and retrieve relevant information.

### Step 1: Initialize MemoryService

The `MemoryService` class [src/memu/app/service.py:38]() is the primary interface for all MemU operations. It requires configuration objects that define LLM backends, storage, and processing behavior.

**Minimal Configuration (In-Memory):**

```python
from memu.app import MemoryService
import os

service = MemoryService(
    llm_profiles={"default": {"api_key": os.environ["OPENAI_API_KEY"]}},
    database_config={
        "metadata_store": {"provider": "inmemory"},
    },
)
```

This creates a service with:
- **In-memory storage**: No database required; data exists only during runtime.
- **Default LLM profile**: Uses OpenAI's API with the specified key.
- **Default configurations**: All other settings use built-in defaults defined in `LLMProfilesConfig` [src/memu/llm/config.py:73]() and `DatabaseConfig` [src/memu/database/config.py:64]().

```mermaid
graph TB
    ENV["Environment<br/>OPENAI_API_KEY"]
    
    INIT["MemoryService.__init__<br/>src/memu/app/service.py:53"]
    
    LLM["llm_profiles<br/>LLMProfilesConfig"]
    DB["database_config<br/>DatabaseConfig"]
    
    METADATA["metadata_store:<br/>InMemoryMetadataStore"]
    VECTOR["vector_index:<br/>BruteForceVectorIndex"]
    
    SERVICE["MemoryService<br/>instance"]
    
    ENV --> INIT
    LLM --> INIT
    DB --> INIT
    
    DB --> METADATA
    DB --> VECTOR
    
    INIT --> SERVICE
    
    SERVICE -.contains.-> METADATA
    SERVICE -.contains.-> VECTOR
```

**Diagram: MemoryService Initialization with In-Memory Backend**

Sources: [tests/test_inmemory.py:17-36](), [src/memu/app/service.py:53-110]()

### Step 2: Memorize a Resource

The `memorize()` method [src/memu/app/service.py:130]() processes a resource (conversation, document, image, etc.) and extracts structured memory items organized into categories.

```python
result = await service.memorize(
    resource_url="./conversations/chat_001.json",
    modality="conversation",
    user={"user_id": "alice"}
)

print(f"Extracted {len(result['items'])} memory items")
for category in result['categories']:
    print(f"  {category['name']}: {category['summary'][:80]}...")
```

**Parameters:**
- `resource_url`: File path or URL to the resource.
- `modality`: Resource type - `"conversation"`, `"document"`, `"image"`, `"video"`, or `"audio"`.
- `user`: Optional user scope for multi-tenancy.

**Returns:**
- `resource`: Stored `Resource` model [src/memu/database/models.py:101]().
- `items`: List of extracted `MemoryItem` models [src/memu/database/models.py:133]().
- `categories`: Updated `MemoryCategory` summaries [src/memu/database/models.py:178]().

```mermaid
graph LR
    INPUT["resource_url<br/>+ modality"]
    
    MEMORIZE["service.memorize()<br/>src/memu/app/service.py:130"]
    
    PIPELINE["Memorize Pipeline<br/>src/memu/workflow/pipeline_manager.py:46"]
    
    RESOURCE["Resource<br/>Layer 1"]
    ITEMS["Memory Items<br/>Layer 2"]
    CATEGORIES["Categories<br/>Layer 3"]
    
    INPUT --> MEMORIZE
    MEMORIZE --> PIPELINE
    
    PIPELINE --> RESOURCE
    PIPELINE --> ITEMS
    PIPELINE --> CATEGORIES
    
    RESOURCE -.Layer 1.-> STORE[("Storage<br/>DatabaseProtocol")]
    ITEMS -.Layer 2.-> STORE
    CATEGORIES -.Layer 3.-> STORE
```

**Diagram: Memorize Operation Flow**

Sources: [tests/test_inmemory.py:39-42](), [src/memu/app/service.py:130-167](), [README.md:43-76]()

### Step 3: Retrieve Relevant Memories

The `retrieve()` method [src/memu/app/service.py:169]() queries the memory system using natural language. It supports conversation context for intent prediction and query rewriting.

```python
queries = [
    {"role": "user", "content": {"text": "Tell me about preferences"}},
    {"role": "assistant", "content": {"text": "Sure, I'll tell you about their preferences"}},
    {"role": "user", "content": {"text": "What are they"}}
]

result = await service.retrieve(
    queries=queries,
    where={"user_id": "alice"}
)
```

**Key Features:**
- **Query Rewriting**: The last query ("What are they") is evolved using conversation context.
- **Tiered Retrieval**: Searches across categories → items → resources.
- **Scope Filtering**: `where={"user_id": "alice"}` filters by the `UserConfig` [src/memu/database/config.py:34]() scope.

**Dual Retrieval Methods:**

| Method | Speed | Semantic Depth | Use Case |
|--------|-------|----------------|----------|
| `"rag"` (default) | Fast | Medium | Standard RAG-based search |
| `"llm"` | Slower | Deep | Complex queries requiring LLM reasoning |

To switch methods:

```python
service.retrieve_config.method = "llm"  # Defined in RetrieveConfig
result = await service.retrieve(queries=queries, where={"user_id": "alice"})
```

Sources: [tests/test_inmemory.py:54-81](), [src/memu/app/service.py:169-214](), [README.md:147-175]()

---

## Complete Example

The following sequence illustrates the interaction between components during a standard lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant MemoryService as MemoryService (src/memu/app/service.py)
    participant MemorizePipeline as Memorize Pipeline (src/memu/workflow/pipeline_manager.py)
    participant Storage as Storage (src/memu/database/repository/)
    
    User->>MemoryService: memorize(resource_url, modality, user)
    MemoryService->>MemorizePipeline: execute workflow
    MemorizePipeline->>Storage: store Resource
    MemorizePipeline->>Storage: store MemoryItems
    MemorizePipeline->>Storage: update Categories
    MemorizePipeline-->>User: {resource, items, categories}
    
    User->>MemoryService: retrieve(queries, where)
    MemoryService->>Storage: vector search / LLM ranking
    MemoryService-->>User: {categories, items, resources}
```

**Diagram: Complete Memorize and Retrieve Sequence**

To run the in-memory test:

```bash
export OPENAI_API_KEY=your_api_key
python tests/test_inmemory.py
```

Sources: [tests/test_inmemory.py:1-89](), [README.md:108-145]()

---

## Storage Backends

MemU supports multiple backends via `database_config` [src/memu/database/config.py:64]():

### In-Memory Backend
Perfect for development and ephemeral agents. Uses `InMemoryMetadataStore` and `BruteForceVectorIndex`.

```python
database_config={"metadata_store": {"provider": "inmemory"}}
```

### PostgreSQL Backend
Production-grade persistence using `pgvector`. Requires the `postgres` extra [pyproject.toml:70]().

```python
database_config={
    "metadata_store": {
        "provider": "postgres",
        "dsn": "postgresql://user:pass@localhost:5432/memu"
    }
}
```

Sources: [tests/test_inmemory.py:32-34](), [pyproject.toml:70-70]()

---

## Configuration System Overview

MemU uses Pydantic-based configuration models to control system behavior. For details, see [Configuration Basics](#3.3).

| Config Object | Purpose |
|--------------|---------|
| `LLMProfilesConfig` | Manages multiple LLM backends (OpenAI, Grok, etc.) [src/memu/llm/config.py:73]() |
| `DatabaseConfig` | Configures metadata and vector storage providers [src/memu/database/config.py:64]() |
| `MemorizeConfig` | Defines extraction behavior and category thresholds [src/memu/app/config.py:30]() |
| `RetrieveConfig` | Controls retrieval methods and ranking [src/memu/app/config.py:107]() |

---

## Next Steps

Explore the detailed guides to customize your setup:

- [Installation](#3.1) — Dependency management and Python 3.13 setup.
- [Quick Start Guide](#3.2) — Practical code patterns and service initialization.
- [Configuration Basics](#3.3) — Deep dive into backends and LLM providers.

---


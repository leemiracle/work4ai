<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 5 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/reference/index.adoc](docs/modules/ROOT/pages/reference/index.adoc)

</details>



This page provides comprehensive API documentation for both the **neo4j-agent-memory** core library and the **Lenny's Memory demo application**. The core library API ([5.1](#5.1-core-library-api)) covers all public classes, methods, and configuration options for integrating agent memory into applications. The demo application API ([5.2](#5.2-demo-application-api)) documents the REST endpoints, request/response schemas, and streaming interfaces used by the full-stack demo.

For conceptual information about how the memory system works, see [Three-Layer Memory Architecture](#3.1). For configuration details and provider setup, see [Configuration System](#3.4). For usage patterns and examples, see [MemoryClient Interface](#3.2).

---

## Overview: API Entry Points

The following diagram maps the primary API entry points to their implementing classes:

```mermaid
graph TB
    subgraph "Core Library API"
        MC["MemoryClient"]
        STM["MemoryClient.short_term<br/>ShortTermMemory"]
        LTM["MemoryClient.long_term<br/>LongTermMemory"]
        RM["MemoryClient.reasoning<br/>ReasoningMemory"]
        Schema["MemoryClient.schema<br/>SchemaManager"]
    end
    
    subgraph "Configuration API"
        Settings["MemorySettings"]
        Neo4jCfg["Neo4jConfig"]
        EmbedCfg["EmbeddingConfig"]
        ExtractCfg["ExtractionConfig"]
        ResCfg["ResolutionConfig"]
    end
    
    subgraph "Data Models"
        Msg["Message"]
        Conv["Conversation"]
        Ent["Entity"]
        Pref["Preference"]
        Fact["Fact"]
        Trace["ReasoningTrace"]
        Tool["ToolCall"]
    end
    
    subgraph "Demo Application API"
        ChatEP["POST /chat"]
        ThreadsEP["GET/POST /threads"]
        MemoryEP["GET /memory/*"]
        LocationEP["GET /locations/*"]
    end
    
    MC --> STM
    MC --> LTM
    MC --> RM
    MC --> Schema
    
    Settings --> Neo4jCfg
    Settings --> EmbedCfg
    Settings --> ExtractCfg
    Settings --> ResCfg
    
    STM --> Msg
    STM --> Conv
    LTM --> Ent
    LTM --> Pref
    LTM --> Fact
    RM --> Trace
    RM --> Tool
    
    ChatEP -.uses.-> MC
    ThreadsEP -.uses.-> MC
    MemoryEP -.uses.-> MC
    LocationEP -.uses.-> MC
```

**Sources**: [src/neo4j_agent_memory/__init__.py:207-404](), [examples/lennys-memory/backend/src/api/schemas.py:1-220]()

---

## 5.1 Core Library API

The core library exposes a unified `MemoryClient` interface with three memory subsystems and comprehensive configuration options. For deep technical details, see [Core Library API](#5.1).

### MemoryClient Class

The main entry point for all memory operations. Acts as an async context manager that initializes connections, creates indexes, and manages memory subsystems.

#### Class Signature

```python
class MemoryClient:
    def __init__(
        self,
        settings: MemorySettings | None = None,
        *,
        embedder=None,
        extractor=None,
        resolver=None,
        geocoder=None,
        enrichment_provider=None,
    )
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `settings` | `MemorySettings \| None` | `None` | Configuration settings (uses defaults if not provided) |
| `embedder` | `Embedder \| None` | `None` | Optional embedder override for testing |
| `extractor` | `EntityExtractor \| None` | `None` | Optional extractor override for testing |
| `resolver` | `EntityResolver \| None` | `None` | Optional resolver override for testing |
| `geocoder` | `Geocoder \| None` | `None` | Optional geocoder override for testing |
| `enrichment_provider` | `EnrichmentProvider \| None` | `None` | Optional enrichment provider override for testing |

**Sources**: [src/neo4j_agent_memory/__init__.py:223-257]()

#### Lifecycle Methods

```mermaid
stateDiagram-v2
    [*] --> Disconnected: __init__()
    Disconnected --> Connecting: connect() or __aenter__()
    Connecting --> Connected: Schema setup complete
    Connected --> Connected: Memory operations
    Connected --> Disconnecting: close() or __aexit__()
    Disconnecting --> [*]: Cleanup complete
    
    note right of Connecting
        - Create Neo4j client
        - Setup indexes/constraints
        - Initialize embedder
        - Initialize extractor
        - Initialize resolver
        - Create memory instances
    end note
```

**Sources**: [src/neo4j_agent_memory/__init__.py:264-337]()

##### async connect()

Establishes database connection and initializes all memory subsystems.

```python
async def connect(self) -> None
```

**Raises**: `ConnectionError` if Neo4j connection fails, `SchemaError` if index creation fails.

**Sources**: [src/neo4j_agent_memory/__init__.py:273-327]()

##### async close()

Closes database connection and stops background services.

```python
async def close(self) -> None
```

**Sources**: [src/neo4j_agent_memory/__init__.py:328-337]()

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `is_connected` | `bool` | Whether client is connected to Neo4j |
| `short_term` | `ShortTermMemory` | Access short-term memory subsystem |
| `long_term` | `LongTermMemory` | Access long-term memory subsystem |
| `reasoning` | `ReasoningMemory` | Access reasoning memory subsystem |
| `schema` | `SchemaManager` | Access schema management operations |

**Sources**: [src/neo4j_agent_memory/__init__.py:339-402]()

#### Core Methods

##### async get_context()

Retrieves combined context from all memory types for LLM prompts.

```python
async def get_context(
    self,
    query: str,
    *,
    session_id: str | None = None,
    include_short_term: bool = True,
    include_long_term: bool = True,
    include_reasoning: bool = True,
    max_items: int = 10,
) -> str
```

**Sources**: [src/neo4j_agent_memory/__init__.py:404-458]()

---

### Configuration Classes

Configuration is organized into nested classes within `MemorySettings`. For a complete list of environment variables, see [Configuration System](#3.4).

#### MemorySettings

Main configuration class that loads from environment variables (prefixed with `NAM_`), `.env` files, or direct instantiation.

```python
class MemorySettings(BaseSettings):
    neo4j: Neo4jConfig
    embedding: EmbeddingConfig
    llm: LLMConfig
    schema_config: SchemaConfig
    extraction: ExtractionConfig
    resolution: ResolutionConfig
    memory: MemoryConfig
    search: SearchConfig
    geocoding: GeocodingConfig
    enrichment: EnrichmentConfig
```

**Sources**: [src/neo4j_agent_memory/config/settings.py:368-405]()

---

## 5.2 Demo Application API

The Lenny's Memory demo exposes a FastAPI-based REST API with Server-Sent Events for chat streaming. For complete endpoint schemas and WebSocket details, see [Demo Application API](#5.2).

### API Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser / Next.js App"]
    end
    
    subgraph "API Routes"
        ChatRoute["POST /chat<br/>SSE Streaming"]
        ThreadRoute["GET /threads<br/>POST /threads<br/>DELETE /threads/:id"]
        MemoryRoute["GET /memory/stats<br/>GET /memory/preferences<br/>GET /memory/entities"]
        GraphRoute["GET /memory/graph"]
        LocationRoute["GET /locations<br/>GET /locations/near<br/>GET /locations/path"]
        TraceRoute["GET /reasoning/traces<br/>GET /reasoning/tools"]
    end
    
    subgraph "Backend Services"
        Agent["PydanticAI Agent<br/>19 Tools"]
        MemClient["MemoryClient Instance"]
        AgentDeps["AgentDeps<br/>Context Provider"]
    end
    
    Browser --> ChatRoute
    Browser --> ThreadRoute
    Browser --> MemoryRoute
    Browser --> GraphRoute
    Browser --> LocationRoute
    Browser --> TraceRoute
    
    ChatRoute --> Agent
    ChatRoute --> AgentDeps
    ThreadRoute --> MemClient
    MemoryRoute --> MemClient
    GraphRoute --> MemClient
    LocationRoute --> MemClient
    TraceRoute --> MemClient
    
    Agent --> MemClient
    AgentDeps --> MemClient
```

**Sources**: [examples/lennys-memory/backend/src/api/]()

### Chat Endpoints

#### POST /chat

Sends a message and receives streaming response via Server-Sent Events.

**Request Body**:

```json
{
  "thread_id": "string",
  "message": "string",
  "memory_enabled": true
}
```

**Response**: Server-Sent Events stream with event types: `token`, `tool_call`, `tool_result`, `error`, and `done`.

**Sources**: [examples/lennys-memory/backend/src/api/schemas.py:18-27]()

---

### Request/Response Schema Summary

| Schema | Usage | Key Fields |
|--------|-------|------------|
| `ChatRequest` | POST /chat body | `thread_id`, `message`, `memory_enabled` |
| `ThreadSummary` | GET /threads response | `id`, `title`, `created_at`, `message_count` |
| `MemoryGraph` | GET /memory/graph response | `nodes`, `relationships` |
| `LocationEntity` | Location operations | `latitude`, `longitude`, `conversations` |

**Sources**: [examples/lennys-memory/backend/src/api/schemas.py:1-220]()

---


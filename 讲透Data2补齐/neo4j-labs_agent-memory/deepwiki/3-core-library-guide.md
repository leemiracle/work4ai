<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 3 Core Library Guide · fetched 2026-11-22 -->

# Core Library Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [uv.lock](uv.lock)

</details>



This page provides comprehensive documentation of the `neo4j-agent-memory` Python library's architecture, core components, and internal design. It covers how the library is structured, how components interact, and where key functionality is implemented.

For information about:
- Using the library in your application, see Getting Started ([Getting Started](#2))
- The conceptual memory architecture, see Three-Layer Memory Architecture ([Three-Layer Memory Architecture](#3.1))
- The demo application that showcases the library, see Demo Application ([Demo Application (Lenny's Memory)](#4))
- API reference documentation, see API Reference ([API Reference](#5))

---

## Package Architecture

The `neo4j-agent-memory` library implements a three-layer memory system backed by Neo4j. The architecture is organized into several key subsystems, updated in v0.3 to support pluggable providers for LLMs and embeddings.

```mermaid
graph TB
    subgraph "Public API Layer"
        MemoryClient["MemoryClient<br/>(src/neo4j_agent_memory/__init__.py)"]
        MemorySettings["MemorySettings<br/>(config/settings.py)"]
    end
    
    subgraph "Memory Types Layer"
        ShortTermMemory["ShortTermMemory<br/>(memory/short_term.py)"]
        LongTermMemory["LongTermMemory<br/>(memory/long_term.py)"]
        ReasoningMemory["ReasoningMemory<br/>(memory/reasoning.py)"]
        UserMemory["UserMemory (v0.2)<br/>(memory/users.py)"]
    end
    
    subgraph "Core Services Layer"
        LLMProvider["LLMProvider / EmbeddingProvider<br/>(llm/base.py)"]
        EntityExtractor["EntityExtractor<br/>(extraction/base.py)"]
        EntityResolver["EntityResolver<br/>(resolution/base.py)"]
        Geocoder["Geocoder<br/>(services/geocoder.py)"]
        EnrichmentService["BackgroundEnrichmentService<br/>(enrichment/background.py)"]
    end
    
    subgraph "Data Access Layer"
        Neo4jClient["Neo4jClient<br/>(graph/client.py)"]
        BufferedWriter["BufferedWriter (v0.2)<br/>(memory/buffered.py)"]
        SchemaManager["SchemaManager<br/>(graph/schema.py)"]
        Queries["Cypher Queries<br/>(graph/queries.py)"]
    end
    
    subgraph "Database"
        Neo4jDB[("Neo4j 5.x<br/>Graph Database")]
    end
    
    MemoryClient --> MemorySettings
    MemoryClient --> ShortTermMemory
    MemoryClient --> LongTermMemory
    MemoryClient --> ReasoningMemory
    MemoryClient --> UserMemory
    MemoryClient --> SchemaManager
    
    ShortTermMemory --> LLMProvider
    ShortTermMemory --> EntityExtractor
    LongTermMemory --> LLMProvider
    LongTermMemory --> EntityExtractor
    LongTermMemory --> EntityResolver
    LongTermMemory --> Geocoder
    LongTermMemory --> EnrichmentService
    ReasoningMemory --> LLMProvider
    
    ShortTermMemory --> Neo4jClient
    LongTermMemory --> Neo4jClient
    ReasoningMemory --> Neo4jClient
    MemoryClient --> BufferedWriter
    
    Neo4jClient --> Queries
    Neo4jClient --> Neo4jDB
```

**Sources:**
- [src/neo4j_agent_memory/__init__.py:192-208]()
- [CLAUDE.md:64-142]()
- [CHANGELOG.md:16-29]()

---

## Package Module Structure

The library is organized into the following module hierarchy:

| Module Path | Purpose | Key Classes/Functions |
|-------------|---------|----------------------|
| `src/neo4j_agent_memory/__init__.py` | Main entry point and public API exports | `MemoryClient`, `MemorySettings` |
| `config/settings.py` | Configuration classes using Pydantic | `MemorySettings`, `Neo4jConfig`, `EmbeddingConfig` |
| `llm/` | **New in v0.3**: Pluggable providers | `LLMProvider`, `EmbeddingProvider`, `from_provider()` |
| `memory/short_term.py` | Short-term memory implementation | `ShortTermMemory`, `Message`, `Conversation` |
| `memory/long_term.py` | Long-term memory implementation | `LongTermMemory`, `Entity`, `Preference`, `Fact` |
| `memory/reasoning.py` | Reasoning memory implementation | `ReasoningMemory`, `ReasoningTrace`, `ToolCall` |
| `extraction/pipeline.py` | Multi-stage entity extraction | `ExtractionPipeline`, `ExtractorBuilder` |
| `resolution/composite.py` | Entity resolution strategies | `CompositeResolver` |
| `graph/client.py` | Neo4j connection wrapper | `Neo4jClient` |
| `graph/schema.py` | Database schema management | `SchemaManager` |
| `graph/queries.py` | Centralized Cypher queries | Query constants (`CREATE_MESSAGE`, etc.) |
| `integrations/` | Framework-specific adapters | `langchain`, `pydantic_ai`, `llamaindex`, `crewai` |

**Sources:**
- [CLAUDE.md:64-142]()
- [src/neo4j_agent_memory/__init__.py:1-205]()
- [CHANGELOG.md:16-29]()

---

## MemoryClient: The Central Entry Point

The `MemoryClient` class is the primary interface. As of v0.3, it handles the resolution of pluggable providers and validates vector index dimensions during the connection phase.

```mermaid
graph LR
    subgraph "MemoryClient Lifecycle"
        Init["__init__<br/>(settings, overrides)"]
        Connect["connect()<br/>Resolve Providers<br/>Verify Schema<br/>Validate Dimensions"]
        Use["Use Properties:<br/>short_term<br/>long_term<br/>reasoning<br/>buffered<br/>users"]
        Close["close()<br/>Stop services<br/>Close connections"]
    end
    
    Init --> Connect
    Connect --> Use
    Use --> Close
    
    subgraph "Context Manager Support"
        Enter["__aenter__()"]
        Exit["__aexit__()"]
    end
    
    Enter --> Connect
    Exit --> Close
```

### MemoryClient Initialization Sequence

When `MemoryClient` is instantiated and connected, it now validates that the embedding model dimensions match the Neo4j vector index.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant MC as "MemoryClient"
    participant Provider as "LLM/Embedding Provider"
    participant NC as "Neo4jClient"
    participant SM as "SchemaManager"
    
    App->>MC: MemoryClient(settings)
    App->>MC: async with / connect()
    
    MC->>Provider: from_provider(settings.embedding)
    MC->>NC: connect()
    
    MC->>SM: validate_vector_index_dimensions(provider.dimensions)
    SM->>NC: CALL db.index.vector.listInterfaces()
    
    MC->>SM: setup_all()
    SM->>NC: CREATE VECTOR INDEX...
    
    MC-->>App: MemoryClient ready (ShortTerm, LongTerm, Reasoning initialized)
```

**Sources:**
- [src/neo4j_agent_memory/__init__.py:223-327]()
- [CHANGELOG.md:24-25]()
- [CLAUDE.md:152-160]()

---

## Memory Types: Three-Layer Architecture

The library implements three distinct memory types, plus specialized layers for multi-tenancy and buffered writes introduced in v0.2.

| Memory Type | Purpose | Node Types | Key Operations |
|-------------|---------|------------|----------------|
| **Short-Term** | Conversation history | `Conversation`, `Message` | `add_message()`, `get_conversation_summary()` |
| **Long-Term** | Knowledge Graph | `Entity`, `Preference`, `Fact` | `add_entity()`, `add_preference()`, `merge_duplicate_entities()` |
| **Reasoning** | Agent Decision Logic | `ReasoningTrace`, `ToolCall` | `start_trace()`, `record_tool_call()`, `complete_trace()` |
| **User (v0.2)** | Multi-tenant identity | `:User` | Scoping APIs via `user_identifier` |

### Memory Type Interaction Diagram

```mermaid
graph TB
    subgraph "User Message Flow"
        UserMsg["User Message:<br/>'I love Italian food'"]
    end
    
    subgraph "Short-Term Memory"
        AddMsg["add_message()"]
        STStore["Store Message Node"]
        Observer["MemoryObserver (v0.3)<br/>Reflection/Summarization"]
    end
    
    subgraph "Long-Term Memory"
        EntityStore["add_entity()"]
        PrefDetector["PreferenceDetector<br/>(Pattern-based)"]
        LinkEntity["Link Entity to Message<br/>MENTIONS relationship"]
    end
    
    subgraph "Reasoning Memory"
        StartTrace["start_trace()"]
        RecordTool["record_tool_call()"]
        Touched["TOUCHED (v0.2)<br/>Link Step to Entity"]
    end
    
    UserMsg --> AddMsg
    AddMsg --> STStore
    AddMsg --> PrefDetector
    PrefDetector --> EntityStore
    AddMsg --> Observer
    EntityStore --> LinkEntity
    LinkEntity --> STStore
    
    RecordTool --> Touched
    Touched --> EntityStore
```

For detailed information about each memory type, see:
- [Three-Layer Memory Architecture](#3.1)
- [Short-Term Memory](#3.1.1)
- [Long-Term Memory](#3.1.2)
- [Reasoning Memory](#3.1.3)

**Sources:**
- [src/neo4j_agent_memory/__init__.py:339-387]()
- [CHANGELOG.md:26-28]()
- [CLAUDE.md:152-160]()

---

## Pluggable Provider System (v0.3)

Starting in v0.3, the library moved away from fixed provider enums to a pluggable Protocol-based system.

| Provider Type | Protocol | Key Implementations |
|---------------|----------|---------------------|
| **LLM** | `LLMProvider` | `OpenAIProvider`, `AnthropicProvider`, `LiteLLMProvider` |
| **Embedding** | `EmbeddingProvider` | `OpenAIEmbeddingProvider`, `BedrockEmbeddingProvider`, `SentenceTransformersProvider` |
| **Structured**| `StructuredExtractor`| Providers supporting Pydantic outputs (OpenAI, Anthropic) |

### Provider Factory Pattern

```mermaid
graph TB
    subgraph "Configuration Input"
        String["'anthropic/claude-3-5-sonnet'"]
        Config["Legacy LLMConfig"]
        Instance["LiteLLMProvider(...)"]
    end
    
    subgraph "Factory: from_provider()"
        Native["Native Adapters<br/>(OpenAI, Anthropic, Bedrock)"]
        LiteLLM["LiteLLM Universal Fallback<br/>(100+ models)"]
    end
    
    String --> Native
    Config --> Native
    Instance --> MC["MemoryClient"]
    Native --> MC
    LiteLLM --> MC
```

**Sources:**
- [CHANGELOG.md:16-29]()
- [src/neo4j_agent_memory/config/settings.py:34-40]()

---

## Data Access Layer

Operations flow through the `Neo4jClient`, with v0.2 adding a `BufferedWriter` for fire-and-forget performance.

| Method | Purpose | Transaction Type |
|--------|---------|-----------------|
| `execute_write()` | Standard write | `WRITE` (ACID) |
| `buffered.submit()`| **New in v0.2**: Async write | Queued background drain |
| `execute_read()` | Standard read | `READ` |

### POLE+O Entity Type System

The library implements the POLE+O model for entity classification:

| Base Type | Purpose | Neo4j Labels |
|-----------|---------|--------------|
| `PERSON` | Individuals, aliases | `:Entity:Person` |
| `OBJECT` | Physical/digital items | `:Entity:Object` |
| `LOCATION` | Geographic areas | `:Entity:Location` |
| `EVENT` | Incidents, meetings | `:Entity:Event` |
| `ORGANIZATION` | Companies, groups | `:Entity:Organization` |

**Sources:**
- [CLAUDE.md:13-24]()
- [CHANGELOG.md:90-91]()

---

## Configuration System

Configuration is handled via `MemorySettings`, which supports environment variables with the `NAM_` prefix.

| Config Path | Environment Variable | Example |
|-------------|---------------------|---------|
| `neo4j.uri` | `NAM_NEO4J__URI` | `bolt://localhost:7687` |
| `llm` | `NAM_LLM` | `anthropic/claude-3-5-sonnet-latest` |
| `embedding` | `NAM_EMBEDDING` | `openai/text-embedding-3-small` |

For detailed configuration documentation, see [Configuration System](#3.4).

**Sources:**
- [src/neo4j_agent_memory/config/settings.py:1-406]()
- [CHANGELOG.md:25-26]()

---


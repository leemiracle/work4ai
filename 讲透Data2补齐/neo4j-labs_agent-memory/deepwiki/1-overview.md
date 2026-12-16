<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)
- [img/app-three-panel.png](img/app-three-panel.png)
- [img/extraction-pipeline.png](img/extraction-pipeline.png)
- [img/memory-architecture.png](img/memory-architecture.png)
- [img/memory-graph-model.png](img/memory-graph-model.png)
- [img/memory-types.png](img/memory-types.png)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to the `neo4j-agent-memory` repository, which contains two distinct components: a reusable Python library for AI agent memory management and a full-stack demo application that showcases the library's capabilities.

**Purpose and Scope**: This page introduces the repository structure, core concepts, and architectural patterns. For detailed usage of the library, see [Core Library Guide](#3). For the demo application architecture, see [Demo Application (Lenny's Memory)](#4). For API references, see [API Reference](#5).

---

## Repository Components

The repository is organized into two major components:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Core Library** | `src/neo4j_agent_memory/` | Reusable Python package providing graph-native memory for AI agents |
| **Demo Application** | `examples/lennys-memory/` | Full-stack application demonstrating the library with 299 podcast episodes |

Both components share Neo4j 5.x as their persistence layer, but can be deployed independently.

**Neo4j Labs Status**: This is an experimental project under active development. There are no SLAs or guarantees around backwards compatibility. Support is community-based via the [Neo4j Community Forum](https://community.neo4j.com).

Sources: [examples/lennys-memory/README.md:1-23](), [README.md:1-13](), [pyproject.toml:1-10]()

---

## Core Library Architecture

### Three-Layer Memory System

The `neo4j-agent-memory` library implements a three-layer memory architecture inspired by human cognition:

```mermaid
graph TB
    subgraph "MemoryClient Entry Point"
        MC["MemoryClient<br/>src/neo4j_agent_memory/__init__.py"]
    end
    
    subgraph "Short-Term Memory Layer"
        STM["ShortTermMemory<br/>memory/short_term.py"]
        Conversation["Conversation Model"]
        Message["Message Model"]
        STM --> Conversation
        STM --> Message
    end
    
    subgraph "Long-Term Memory Layer"
        LTM["LongTermMemory<br/>memory/long_term.py"]
        Entity["Entity Model<br/>POLE+O Types"]
        Preference["Preference Model"]
        Fact["Fact Model"]
        LTM --> Entity
        LTM --> Preference
        LTM --> Fact
    end
    
    subgraph "Reasoning Memory Layer"
        RM["ReasoningMemory<br/>memory/reasoning.py"]
        Trace["ReasoningTrace Model"]
        Step["ReasoningStep Model"]
        ToolCall["ToolCall Model"]
        RM --> Trace
        RM --> Step
        RM --> ToolCall
    end
    
    subgraph "Neo4j Database"
        Neo4j["Neo4j 5.x<br/>Graph + Vector + Spatial"]
    end
    
    MC --> STM
    MC --> LTM
    MC --> RM
    
    STM --> Neo4j
    LTM --> Neo4j
    RM --> Neo4j
```

**Memory Type Descriptions**:

| Memory Type | Code Class | Purpose | Key Operations |
|-------------|------------|---------|----------------|
| **Short-Term** | `ShortTermMemory` | Conversation history, episodic experiences | `add_message()`, `search_messages()`, `get_conversation()` |
| **Long-Term** | `LongTermMemory` | Entities, facts, user preferences | `add_entity()`, `add_preference()`, `add_fact()` |
| **Reasoning** | `ReasoningMemory` | Decision traces, tool usage patterns | `start_trace()`, `record_tool_call()`, `get_similar_traces()` |

Sources: [CLAUDE.md:7-12](), [src/neo4j_agent_memory/__init__.py:7-9](), [src/neo4j_agent_memory/__init__.py:181-188](), [src/neo4j_agent_memory/__init__.py:162-169](), [src/neo4j_agent_memory/__init__.py:170-180]()

---

### Core Services and Pipeline

The library provides specialized services that operate across memory types:

```mermaid
graph TB
    subgraph "Extraction Pipeline"
        EP["Pipeline<br/>extraction/pipeline.py"]
        S1["SpacyEntityExtractor<br/>extraction/spacy_extractor.py"]
        S2["GLiNEREntityExtractor<br/>extraction/gliner_extractor.py"]
        S3["LLMEntityExtractor<br/>extraction/llm_extractor.py"]
        
        EP --> S1
        EP --> S2
        EP --> S3
    end
    
    subgraph "Entity Resolution"
        ER["CompositeResolver<br/>resolution/composite.py"]
        Fuzzy["FuzzyResolver<br/>resolution/fuzzy.py"]
        Semantic["SemanticResolver<br/>resolution/long_term.py"]
        
        ER --> Fuzzy
        ER --> Semantic
    end
    
    subgraph "Enrichment Services"
        ES["BackgroundEnrichmentService<br/>enrichment/background.py"]
        Wiki["WikimediaProvider<br/>enrichment/wikimedia.py"]
        Diffbot["DiffbotProvider<br/>enrichment/diffbot.py"]
        
        ES --> Wiki
        ES --> Diffbot
    end
    
    subgraph "Supporting Services"
        Embedder["Embedder Protocol<br/>embeddings/base.py"]
        Geocoder["Geocoder Service<br/>services/geocoder.py"]
    end
    
    subgraph "Database Layer"
        Neo4jClient["Neo4jClient<br/>graph/client.py"]
        SchemaManager["SchemaManager<br/>graph/schema.py"]
        Queries["Cypher Queries<br/>graph/queries.py"]
        
        Neo4jClient --> SchemaManager
        Neo4jClient --> Queries
    end
    
    LTM["LongTermMemory"] --> EP
    LTM --> ER
    LTM --> ES
    LTM --> Embedder
    LTM --> Geocoder
    
    STM["ShortTermMemory"] --> EP
    STM --> Embedder
    
    RM["ReasoningMemory"] --> Embedder
    
    LTM --> Neo4jClient
    STM --> Neo4jClient
    RM --> Neo4jClient
```

**Service Descriptions**:

- **Pipeline**: Three-stage cascade (spaCy → GLiNER → LLM) for entity extraction with configurable merge strategies. [src/neo4j_agent_memory/extraction/pipeline.py]()
- **CompositeResolver**: Type-aware entity deduplication using fuzzy string matching and embedding similarity. [src/neo4j_agent_memory/resolution/composite.py]()
- **BackgroundEnrichmentService**: Asynchronous Wikipedia/Diffbot enrichment with rate limiting. [src/neo4j_agent_memory/enrichment/background.py]()
- **Geocoder**: Location entity geocoding via Nominatim or Google Maps API. [src/neo4j_agent_memory/services/geocoder.py]()
- **Neo4jClient**: Async wrapper around neo4j Python driver with connection pooling. [src/neo4j_agent_memory/graph/client.py]()

Sources: [CLAUDE.md:79-131](), [src/neo4j_agent_memory/extraction/pipeline.py](), [src/neo4j_agent_memory/resolution/composite.py](), [src/neo4j_agent_memory/enrichment/background.py]()

---

### POLE+O Data Model

Long-term memory uses the **POLE+O entity model** (Person, Object, Location, Event, Organization) for entity classification:

```mermaid
graph LR
    subgraph "Entity Base Type"
        Entity["Entity<br/>schema/models.py"]
    end
    
    subgraph "POLE+O Type System"
        Person["PERSON<br/>INDIVIDUAL, ALIAS, PERSONA"]
        Object["OBJECT<br/>VEHICLE, PHONE, DOCUMENT, DEVICE"]
        Location["LOCATION<br/>ADDRESS, CITY, REGION, COUNTRY"]
        Event["EVENT<br/>INCIDENT, MEETING, TRANSACTION"]
        Organization["ORGANIZATION<br/>COMPANY, NONPROFIT, GOVERNMENT"]
    end
    
    Entity --> Person
    Entity --> Object
    Entity --> Location
    Entity --> Event
    Entity --> Organization
```

**Type Mapping to Neo4j Labels**: Entity `type` and `subtype` are stored as uppercase properties but converted to PascalCase node labels in Neo4j (e.g., `:Person`, `:Vehicle`).

Sources: [CLAUDE.md:13-23](), [README.md:15]()

---

## Demo Application Architecture

### Lenny's Memory Overview

The demo application (`examples/lennys-memory/`) is a flagship AI chat agent that transforms 299 podcast episodes into a searchable knowledge graph:

```mermaid
graph TB
    subgraph "Frontend - Next.js 14"
        ChatUI["ChatContainer<br/>frontend/src/components/chat/"]
        MapView["MemoryMapView<br/>Leaflet Maps"]
        GraphView["GraphCard/EntityCard<br/>Neo4j NVL"]
        Sidebar["Sidebar<br/>Thread Management"]
    end
    
    subgraph "Backend - FastAPI"
        ChatRoute["POST /api/chat<br/>SSE Streaming"]
        ThreadsRoute["/api/threads/*"]
        MemoryRoute["/api/memory/*"]
        LocationsRoute["/api/locations/*"]
        
        Agent["PydanticAI Agent<br/>backend/agent.py"]
        Tools["19 Specialized Tools<br/>backend/tools/"]
        
        ChatRoute --> Agent
        Agent --> Tools
    end
    
    subgraph "Data Layer"
        MemoryClientInst["MemoryClient Instance<br/>get_memory_client"]
        DataLoader["load_transcripts.py<br/>scripts/"]
    end
    
    subgraph "Neo4j Storage"
        PodcastData["299 Episodes<br/>~50k Messages<br/>~10k Entities"]
    end
    
    ChatUI --> ChatRoute
    MapView --> LocationsRoute
    GraphView --> MemoryRoute
    Sidebar --> ThreadsRoute
    
    Agent --> MemoryClientInst
    Tools --> MemoryClientInst
    DataLoader --> MemoryClientInst
    
    MemoryClientInst --> PodcastData
```

**Key Features**:
- **19 Agent Tools**: Podcast search, entity queries, geospatial analysis, and personalization. [examples/lennys-memory/README.md:82-93]()
- **Real-time Streaming**: Server-Sent Events (SSE) for token-by-token streaming. [examples/lennys-memory/README.md:28-36]()
- **Interactive Visualizations**: Neo4j Visualization Library (NVL) for graphs, Leaflet for maps. [examples/lennys-memory/README.md:54-55]()
- **Entity Enrichment**: Wikipedia descriptions, images, and external links. [examples/lennys-memory/README.md:34]()

Sources: [examples/lennys-memory/README.md:41-61](), [examples/lennys-memory/README.md:82-93]()

---

## Configuration System

The library uses `MemorySettings` as the central configuration entry point, utilizing `pydantic-settings`:

```mermaid
graph TB
    subgraph "Configuration Classes"
        MS["MemorySettings<br/>config/settings.py"]
        
        Neo4jConf["Neo4jConfig<br/>uri, username, password"]
        EmbedConf["EmbeddingConfig<br/>provider, model, dimensions"]
        ExtractConf["ExtractionConfig<br/>pipeline stages, merge strategy"]
        ResolveConf["ResolutionConfig<br/>thresholds, strategies"]
        EnrichConf["EnrichmentConfig<br/>providers, rate limits"]
        SchemaConf["SchemaConfig<br/>entity types, subtypes"]
        
        MS --> Neo4jConf
        MS --> EmbedConf
        MS --> ExtractConf
        MS --> ResolveConf
        MS --> EnrichConf
        MS --> SchemaConf
    end
    
    subgraph "Instantiation"
        MC["MemoryClient"]
        MS --> MC
    end
```

**Configuration Shorthand (v0.3)**: `MemorySettings.embedding` and `MemorySettings.llm` now accept provider-string shorthands like `"anthropic/claude-3-5-sonnet-latest"` or `"openai/text-embedding-3-small"`. [README.md:29](), [CHANGELOG.md:12-24]()

Sources: [src/neo4j_agent_memory/__init__.py:51-68](), [src/neo4j_agent_memory/config/settings.py](), [CHANGELOG.md:34-38]()

---

## Technology Stack

### Core Library

| Layer | Technologies |
|-------|-------------|
| **Database** | Neo4j 5.x (vector indexes, spatial functions, APOC) |
| **LLM / Embeddings** | Native adapters for OpenAI, Anthropic, Bedrock, Vertex AI; LiteLLM fallback |
| **Entity Extraction** | spaCy, GLiNER, GLiREL |
| **Entity Resolution** | RapidFuzz, embedding similarity |
| **Geocoding** | Nominatim, Google Maps API |
| **Enrichment** | Wikipedia/Wikimedia API, Diffbot Knowledge Graph |
| **Observability** | OpenTelemetry, Opik |

Sources: [pyproject.toml:42-108](), [CHANGELOG.md:16-29]()

### Demo Application

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Next.js 14, Chakra UI v3, TypeScript |
| **Backend** | FastAPI, PydanticAI, neo4j-agent-memory |
| **Graph Viz** | Neo4j Visualization Library (NVL) |
| **Map Viz** | Leaflet, react-leaflet, Turf.js |

Sources: [examples/lennys-memory/README.md:48-61]()

---

## Key Capabilities

### Entity Extraction Pipeline

The library implements a **multi-stage extraction pipeline** (spaCy / GLiNER / LLM) to identify entities from unstructured text. [README.md:25](). It supports streaming extraction for long documents via `StreamingExtractor`. [examples/lennys-memory/README.md:70]()

### Entity Resolution and Deduplication

Long-term memory supports **entity resolution** with configurable strategies. It uses a three-threshold strategy (auto-merge, flag for review, create new) and `SAME_AS` relationships for human-in-the-loop deduplication. [docs/product-improvements.adoc:120]()

### Reasoning Memory

Records **reasoning traces** and tool usage patterns, allowing agents to learn from past decisions. [src/neo4j_agent_memory/__init__.py:9](). In v0.2, this includes `:TOUCHED` audit edges from reasoning steps to entities. [README.md:27](), [docs/product-improvements.adoc:95-98]()

---

## Quick Start Example

The following example demonstrates the `MemoryClient` entry point and all three memory types:

```python
import asyncio
from neo4j_agent_memory import MemoryClient, MemorySettings

async def main():
    settings = MemorySettings(
        neo4j={"uri": "bolt://localhost:7687", "password": "your-password"},
        llm="anthropic/claude-3-5-sonnet-latest",
        embedding="openai/text-embedding-3-small",
    )

    async with MemoryClient(settings) as memory:
        # Short-term: Store conversation message
        await memory.short_term.add_message(
            session_id="user-123", role="user",
            content="Hi, I'm John and I love Italian food!"
        )

        # Long-term: Build the knowledge graph
        await memory.long_term.add_entity("John", "PERSON")
        await memory.long_term.add_preference(
            category="food", preference="Loves Italian cuisine"
        )

        # Get combined context for an LLM prompt
        context = await memory.get_context(
            "What restaurant should I recommend?",
            session_id="user-123"
        )
        print(context)

asyncio.run(main())
```

Sources: [README.md:80-116](), [src/neo4j_agent_memory/__init__.py:12-38]()

---

## Framework Integrations

The library provides adapters for major AI frameworks:

- **LangChain**: Memory + retriever components. [src/neo4j_agent_memory/integrations/langchain/]()
- **Pydantic AI**: Dependency injection and tool sets. [src/neo4j_agent_memory/integrations/pydantic_ai/]()
- **LlamaIndex**: Native memory integration. [src/neo4j_agent_memory/integrations/llamaindex/]()
- **Google ADK**: `Neo4jMemoryService` for Google Agent Development Kit. [src/neo4j_agent_memory/integrations/google_adk/]()
- **MCP**: Model Context Protocol server with 16 tools. [src/neo4j_agent_memory/mcp/]()

Sources: [pyproject.toml:95-108](), [CLAUDE.md:132-143]()

---


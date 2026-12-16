# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/modules/ROOT/nav.adoc](docs/modules/ROOT/nav.adoc)
- [docs/modules/ROOT/pages/faq.adoc](docs/modules/ROOT/pages/faq.adoc)
- [docs/modules/ROOT/pages/getting-started.adoc](docs/modules/ROOT/pages/getting-started.adoc)
- [docs/modules/ROOT/pages/how-to/index.adoc](docs/modules/ROOT/pages/how-to/index.adoc)
- [docs/modules/ROOT/pages/how-to/running-without-an-llm.adoc](docs/modules/ROOT/pages/how-to/running-without-an-llm.adoc)
- [docs/modules/ROOT/pages/reference/configuration.adoc](docs/modules/ROOT/pages/reference/configuration.adoc)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [examples/no_llm/README.md](examples/no_llm/README.md)
- [examples/no_llm/main.py](examples/no_llm/main.py)
- [src/neo4j_agent_memory/config/settings.py](src/neo4j_agent_memory/config/settings.py)
- [tests/examples/test_no_llm_example.py](tests/examples/test_no_llm_example.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)
- [tests/integration/test_memory_client_no_llm.py](tests/integration/test_memory_client_no_llm.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



**Purpose and Scope**: This page guides you through installing the `neo4j-agent-memory` library, configuring your environment, and running the Lenny's Memory demo application. It details the setup process for both the core library and the full-stack showcase.

---

## Prerequisites

Before installing, ensure you have the following:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| **Python** | 3.10+ | Core library runtime [docs/modules/ROOT/pages/getting-started.adoc:21]() |
| **Neo4j** | 5.20+ | Backend graph database [docs/modules/ROOT/pages/getting-started.adoc:22]() |
| **uv** | Latest | Fast Python package manager (recommended) [.github/workflows/ci.yml:15-16]() |
| **Node.js** | 18+ | Demo frontend only |
| **OpenAI API Key** | - | Embeddings and LLM extraction (optional but recommended) [docs/modules/ROOT/pages/getting-started.adoc:23]() |

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:17-23](), [.github/workflows/ci.yml:15-22]()

---

## Installation Options

### Option 1: Library Only (For Integration)

Install the core package using `pip` or `uv`. The library is modular; you can install only what you need using "extras".

```bash
# Basic installation
pip install neo4j-agent-memory

# With OpenAI embeddings and entity extraction
pip install neo4j-agent-memory[openai]

# Full extraction pipeline (spaCy + GLiNER)
pip install neo4j-agent-memory[extraction]
python -m spacy download en_core_web_sm

# AWS support (Bedrock + Strands)
pip install neo4j-agent-memory[aws,strands]
```

**Available Package Extras:**

| Extra | Purpose |
|-------|---------|
| `openai` | OpenAI embeddings and LLM extraction [docs/modules/ROOT/pages/getting-started.adoc:44-46]() |
| `spacy` | Local statistical NER extraction [docs/modules/ROOT/pages/getting-started.adoc:48-50]() |
| `gliner` | Zero-shot NER extraction [docs/modules/ROOT/pages/getting-started.adoc:52-54]() |
| `sentence-transformers` | Local embeddings [docs/modules/ROOT/pages/getting-started.adoc:60-62]() |
| `vertex-ai` | Google Cloud embeddings [docs/modules/ROOT/pages/getting-started.adoc:76-78]() |
| `bedrock` | Amazon Bedrock embeddings [docs/modules/ROOT/pages/getting-started.adoc:80-82]() |
| `all` | All features including local models [docs/modules/ROOT/pages/getting-started.adoc:92-94]() |

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:27-104]()

---

## Environment Configuration

### Library Configuration Space

The library uses `MemorySettings` (built on Pydantic `BaseSettings`) to manage configuration. It supports environment variables with the `NAM_` prefix.

**Configuration Diagram: From NL Space to Code Entities**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["Environment Variables / .env"]
        UserDict["Python Dictionary Config"]
    end

    subgraph "Code Entity Space: Configuration Models"
        Settings["MemorySettings [src/neo4j_agent_memory/config/settings.py]"]
        Neo4jCfg["Neo4jConfig [src/neo4j_agent_memory/config/settings.py]"]
        EmbedCfg["EmbeddingConfig [src/neo4j_agent_memory/config/settings.py]"]
        ExtractCfg["ExtractionConfig [src/neo4j_agent_memory/config/settings.py]"]
    end

    UserEnv -->|"NAM_NEO4J__*"| Neo4jCfg
    UserEnv -->|"NAM_EMBEDDING__*"| EmbedCfg
    UserDict -->|"MemorySettings.from_dict()"| Settings
    
    Neo4jCfg --> Settings
    EmbedCfg --> Settings
    ExtractCfg --> Settings
    
    Settings --> Client["MemoryClient [src/neo4j_agent_memory/client.py]"]
```
**Sources:** [src/neo4j_agent_memory/config/settings.py:9-10](), [src/neo4j_agent_memory/config/settings.py:161-166](), [docs/modules/ROOT/pages/reference/configuration.adoc:13-38]()

### Key Settings

| Variable | Code Equivalent | Default |
|----------|-----------------|---------|
| `NAM_NEO4J__URI` | `Neo4jConfig.uri` | `bolt://localhost:7687` [src/neo4j_agent_memory/config/settings.py:79]() |
| `NAM_EMBEDDING__PROVIDER` | `EmbeddingConfig.provider` | `openai` [src/neo4j_agent_memory/config/settings.py:116]() |
| `NAM_EXTRACTION__EXTRACTOR_TYPE` | `ExtractionConfig.extractor_type` | `pipeline` [tests/unit/test_config.py:80]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:74-110](), [tests/unit/test_config.py:24-32]()

---

## Starting Neo4j

The system requires Neo4j 5.x (5.11+ recommended for vector indexes).

**Using Docker:**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  -e NEO4J_PLUGINS='["apoc"]' \
  neo4j:5.26-community
```
**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:108-118](), [docs/modules/ROOT/pages/faq.adoc:57]()

---

## Running the Demo (Lenny's Memory)

The demo application consists of a FastAPI backend and a Next.js frontend, pre-loaded with podcast transcripts.

### Data Ingestion
Use the provided script to load transcripts into the knowledge graph. This script handles multi-stage extraction and resume logic.

```bash
# From examples/lennys-memory/
uv run python scripts/load_transcripts.py --limit 5
```
**Key Script Features:**
- **Concurrency**: Parallel processing of transcripts [examples/lennys-memory/scripts/load_transcripts.py:6]()
- **Extraction**: Supports `GLiNEREntityExtractor` for domain-specific NER [examples/lennys-memory/scripts/load_transcripts.py:61-64]()
- **Schema Management**: Uses `SchemaManager` to initialize indexes [examples/lennys-memory/scripts/load_transcripts.py:55]()

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:1-68]()

### Application Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend["Next.js Frontend"]
    participant Backend["FastAPI [src/api/routes/threads.py]"]
    participant Memory["MemoryClient [src/neo4j_agent_memory/client.py]"]
    participant Neo4j[("Neo4j DB")]

    User->>Frontend: Send Message
    Frontend->>Backend: POST /threads/{thread_id}
    Backend->>Memory: short_term.add_message()
    Memory->>Neo4j: Cypher: MERGE (m:Message)
    Note over Memory: Entity Extraction Pipeline
    Memory->>Neo4j: MERGE (e:Entity)
    Backend-->>Frontend: SSE Stream (Response + Tools)
```
**Sources:** [examples/lennys-memory/backend/src/api/routes/threads.py:102-159](), [docs/modules/ROOT/pages/getting-started.adoc:159-185]()

---

## Basic Usage in Code

To use the library in your own application, initialize the `MemoryClient` using an async context manager.

```python
import asyncio
from neo4j_agent_memory import MemoryClient, MemorySettings
from pydantic import SecretStr

async def main():
    settings = MemorySettings(
        neo4j={"uri": "bolt://localhost:7687", "password": SecretStr("password")}
    )

    async with MemoryClient(settings) as memory:
        # 1. Short-Term Memory
        await memory.short_term.add_message(
            session_id="session-1", role="user", content="I love pizza"
        )

        # 2. Long-Term Memory (Automatic extraction)
        entities = await memory.long_term.search_entities(query="food")
        
        # 3. Context Retrieval
        context = await memory.get_context(query="recommendations", session_id="session-1")
        print(context)

asyncio.run(main())
```

**Key API Classes:**
- `MemoryClient`: Orchestrates all memory types [src/neo4j_agent_memory/client.py]().
- `ShortTermMemory`: Manages `Message` nodes and `SESSION` relationships [docs/modules/ROOT/pages/getting-started.adoc:159]().
- `LongTermMemory`: Manages `Entity`, `Preference`, and `Fact` nodes [docs/modules/ROOT/pages/getting-started.adoc:187]().

**Sources:** [docs/modules/ROOT/pages/getting-started.adoc:130-249](), [examples/basic_usage.py:116-160]()

---

# Page: Core Library Guide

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

# Page: Three-Layer Memory Architecture

# Three-Layer Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/modules/ROOT/pages/explanation/graph-architecture.adoc](docs/modules/ROOT/pages/explanation/graph-architecture.adoc)
- [docs/modules/ROOT/pages/explanation/memory-types.adoc](docs/modules/ROOT/pages/explanation/memory-types.adoc)
- [docs/modules/ROOT/pages/index.adoc](docs/modules/ROOT/pages/index.adoc)
- [docs/modules/ROOT/pages/reference/schemas.adoc](docs/modules/ROOT/pages/reference/schemas.adoc)
- [docs/modules/ROOT/pages/tutorials/conversation-memory.adoc](docs/modules/ROOT/pages/tutorials/conversation-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc](docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/index.adoc](docs/modules/ROOT/pages/tutorials/index.adoc)
- [docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc](docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page explains the conceptual foundation of the `neo4j-agent-memory` library's three-layer memory architecture. It covers the design rationale, the purpose of each memory type, and how they work together to provide comprehensive memory capabilities for AI agents.

For implementation details of each memory type, see:
- [Short-Term Memory](#3.1.1) — Conversation management and session handling.
- [Long-Term Memory](#3.1.2) — Entity storage, facts, and the knowledge graph.
- [Reasoning Memory](#3.1.3) — Reasoning traces and tool call tracking.

For the `MemoryClient` API that provides access to these memory types, see [MemoryClient Interface](#3.2).

## Architecture Overview

The `neo4j-agent-memory` library implements a three-layer memory architecture inspired by human cognitive memory systems [src/neo4j_agent_memory/__init__.py:1-11](). Each layer serves a distinct purpose and has different storage patterns, query behaviors, and lifecycle requirements.

```mermaid
graph TB
    subgraph "Application Layer"
        [Agent]
        [LLM]
    end
    
    subgraph "Memory Client API"
        MC["MemoryClient<br/>(src/neo4j_agent_memory/__init__.py:207)"]
    end
    
    subgraph "Memory Layer Implementation"
        STM["ShortTermMemory<br/>(src/neo4j_agent_memory/memory/short_term.py:259)"]
        LTM["LongTermMemory<br/>(src/neo4j_agent_memory/memory/long_term.py:286)"]
        RM["ReasoningMemory<br/>(src/neo4j_agent_memory/memory/reasoning.py:172)"]
    end
    
    subgraph "Data Models"
        STM_Models["Message<br/>Conversation"]
        LTM_Models["Entity<br/>Preference<br/>Fact"]
        RM_Models["ReasoningTrace<br/>ReasoningStep<br/>ToolCall"]
    end
    
    subgraph "Persistence Layer"
        Neo4j[("Neo4j Graph Database<br/>(src/neo4j_agent_memory/graph/client.py)")]
    end
    
    [Agent] --> MC
    [LLM] --> MC
    
    MC --> STM
    MC --> LTM
    MC --> RM
    
    STM --> STM_Models
    LTM --> LTM_Models
    RM --> RM_Models
    
    STM_Models --> Neo4j
    LTM_Models --> Neo4j
    RM_Models --> Neo4j
```

**Sources:** [src/neo4j_agent_memory/__init__.py:1-11](), [CLAUDE.md:7-12](), [README.md:17-22]()

## Memory Type Comparison

The three memory types differ in their purpose, content, and lifecycle [README.md:17-22]():

| Aspect | Short-Term Memory | Long-Term Memory | Reasoning Memory |
|--------|------------------|------------------|------------------|
| **Purpose** | Conversation context | Declarative knowledge | Decision history |
| **Primary Content** | Messages, conversations | Entities, preferences, facts | Traces, tool calls, steps |
| **Lifecycle** | Session-scoped | Persistent | Trace-scoped |
| **Search Pattern** | Recent history, semantic | Semantic + graph traversal | Similar tasks |
| **Neo4j Labels** | `:Conversation`, `:Message` | `:Entity`, `:Preference`, `:Fact` | `:ReasoningTrace`, `:ReasoningStep`, `:ToolCall` |
| **Class Location** | [src/neo4j_agent_memory/memory/short_term.py:259]() | [src/neo4j_agent_memory/memory/long_term.py:286]() | [src/neo4j_agent_memory/memory/reasoning.py:172]() |
| **Key Relationships** | `HAS_MESSAGE`, `NEXT_MESSAGE` | `SAME_AS`, `RELATED_TO`, `MENTIONS` | `HAS_STEP`, `USED_TOOL`, `INITIATED_BY` |

**Sources:** [CLAUDE.md:7-12](), [src/neo4j_agent_memory/__init__.py:220-222](), [README.md:17-22]()

## Short-Term Memory

### Purpose
Short-term memory stores **episodic context**—the conversation history and experiences within a session [src/neo4j_agent_memory/__init__.py:7](). It enables agents to maintain continuity within a thread and perform semantic search over recent interactions.

### Data Model
```mermaid
graph LR
    C["Conversation<br/>(src/neo4j_agent_memory/memory/short_term.py:114)"]
    M1["Message 1<br/>(src/neo4j_agent_memory/memory/short_term.py:34)"]
    M2["Message 2"]
    E1["Entity"]
    
    C -->|":HAS_MESSAGE"| M1
    C -->|":HAS_MESSAGE"| M2
    M1 -->|":NEXT_MESSAGE"| M2
    M1 -->|":MENTIONS"| E1
```

### Key Characteristics
- **Sequential linking**: Messages are chained using `NEXT_MESSAGE` relationships [src/neo4j_agent_memory/graph/queries.py]().
- **Vector search**: Each message can be embedded for semantic retrieval [src/neo4j_agent_memory/memory/short_term.py:34]().
- **Session management**: Conversations are grouped by `session_id` [src/neo4j_agent_memory/memory/short_term.py:259]().

For implementation details, see [Short-Term Memory](#3.1.1).

**Sources:** [src/neo4j_agent_memory/memory/short_term.py:34-259](), [CLAUDE.md:76-78]()

## Long-Term Memory

### Purpose
Long-term memory stores **declarative knowledge**—facts, user preferences, and entities that persist across sessions [src/neo4j_agent_memory/__init__.py:8](). It uses the **POLE+O** model (Person, Object, Location, Event, Organization) for structured classification [CLAUDE.md:13-21]().

### Data Model
```mermaid
graph TB
    E1["Entity:Person<br/>(src/neo4j_agent_memory/memory/long_term.py:27)"]
    E2["Entity:Organization"]
    P["Preference<br/>(src/neo4j_agent_memory/memory/long_term.py:121)"]
    F["Fact<br/>(src/neo4j_agent_memory/memory/long_term.py:145)"]
    
    E1 -->|":WORKS_AT"| E2
    E1 -->|":HAS_PREFERENCE"| P
    E1 -->|":KNOWS_FACT"| F
    E1 -->|":SAME_AS"| E1_Dup["Entity:Person"]
```

### POLE+O Data Model
The library implements the POLE+O model for entity classification [CLAUDE.md:13-21]():
- **PERSON**: Individuals, aliases, personas.
- **OBJECT**: Physical/digital items (vehicles, devices).
- **LOCATION**: Geographic areas, addresses.
- **EVENT**: Incidents, meetings, transactions.
- **ORGANIZATION**: Companies, non-profits.

For implementation details, see [Long-Term Memory](#3.1.2).

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:27-286](), [CLAUDE.md:13-24]()

## Reasoning Memory

### Purpose
Reasoning memory stores **procedural knowledge**—traces of how the agent reasoned through problems and which tools it used [src/neo4j_agent_memory/__init__.py:9](). It allows agents to learn from past decisions and similar task outcomes.

### Data Model
```mermaid
graph TB
    RT["ReasoningTrace<br/>(src/neo4j_agent_memory/memory/reasoning.py:100)"]
    RS["ReasoningStep<br/>(src/neo4j_agent_memory/memory/reasoning.py:65)"]
    TC["ToolCall<br/>(src/neo4j_agent_memory/memory/reasoning.py:38)"]
    M["Message"]
    
    RT -->|":HAS_STEP"| RS
    RS -->|":USED_TOOL"| TC
    RT -->|":INITIATED_BY"| M
    TC -->|":TOUCHED"| E["Entity"]
```

### Key Characteristics
- **Trace-based**: Records thoughts, actions, and observations [src/neo4j_agent_memory/memory/reasoning.py:172]().
- **Outcome-linked**: Associates reasoning paths with success or failure [src/neo4j_agent_memory/memory/reasoning.py:100]().
- **Audit Trails**: Uses `:TOUCHED` edges to track which entities were influenced by a reasoning step [README.md:27]().

For implementation details, see [Reasoning Memory](#3.1.3).

**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:38-172](), [README.md:27]()

## Memory Integration

### Unified Context Retrieval
The `MemoryClient` provides a unified `get_context()` method [src/neo4j_agent_memory/__init__.py:37]() that queries all three layers to provide a comprehensive prompt context for LLMs.

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant MC as "MemoryClient"
    participant STM as "ShortTermMemory"
    participant LTM as "LongTermMemory"
    participant RM as "ReasoningMemory"
    
    A->>MC: get_context(query, session_id)
    
    par Parallel Retrieval
        MC->>STM: get_recent_messages()
        MC->>LTM: search_entities()
        MC->>RM: search_similar_traces()
    end
    
    MC-->>A: Combined Context String
```

### Cross-Memory Relationships
The layers are connected in the graph via specific relationships [CLAUDE.md:98]():
- `MENTIONS`: Links a `Message` to an `Entity`.
- `INITIATED_BY`: Links a `ReasoningTrace` to the `Message` that triggered it.
- `TOUCHED`: Links a `ReasoningStep` to an `Entity` utilized during execution.

**Sources:** [src/neo4j_agent_memory/__init__.py:37](), [CLAUDE.md:152-160](), [README.md:27]()

---

# Page: Short-Term Memory

# Short-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/reference/api/short-term.adoc](docs/modules/ROOT/pages/reference/api/short-term.adoc)
- [examples/full-stack-chat-agent/backend/src/api/routes/chat.py](examples/full-stack-chat-agent/backend/src/api/routes/chat.py)
- [src/neo4j_agent_memory/graph/schema.py](src/neo4j_agent_memory/graph/schema.py)
- [src/neo4j_agent_memory/integrations/strands/tools.py](src/neo4j_agent_memory/integrations/strands/tools.py)
- [src/neo4j_agent_memory/llm/adapters/sentence_transformers.py](src/neo4j_agent_memory/llm/adapters/sentence_transformers.py)
- [src/neo4j_agent_memory/llm/factory.py](src/neo4j_agent_memory/llm/factory.py)
- [src/neo4j_agent_memory/memory/short_term.py](src/neo4j_agent_memory/memory/short_term.py)
- [tests/integration/test_short_term_memory.py](tests/integration/test_short_term_memory.py)
- [tests/unit/integrations/test_strands.py](tests/unit/integrations/test_strands.py)
- [tests/unit/llm/test_foundations.py](tests/unit/llm/test_foundations.py)
- [tests/unit/test_index_validate.py](tests/unit/test_index_validate.py)

</details>



**Purpose**: This document covers the Short-Term Memory subsystem, which manages conversation history and message storage in Neo4j Agent Memory. Short-term memory provides thread-based organization of messages, sequential linking, semantic search via embeddings, and session management.

**Scope**: This page focuses on conversation and message management. For knowledge graph storage (entities, preferences, facts), see [Long-Term Memory](#3.1.2). For reasoning traces and tool usage patterns, see [Reasoning Memory](#3.1.3). For the unified client interface that orchestrates all memory types, see [MemoryClient Interface](#3.2).

---

## Overview

Short-term memory implements ephemeral conversational context storage, inspired by working memory in human cognition. Messages are organized into conversations identified by `session_id`, with automatic sequential linking via `NEXT_MESSAGE` relationships to preserve temporal ordering. Each message can be enriched with vector embeddings for semantic search and linked to extracted entities for knowledge graph construction.

**Key capabilities:**
- **Session-based conversations**: Group messages by `session_id` for multi-turn dialogue [src/neo4j_agent_memory/memory/short_term.py:259-268]().
- **Sequential message linking**: `NEXT_MESSAGE` chain preserves ordering without relying solely on timestamps [src/neo4j_agent_memory/memory/short_term.py:741-762]().
- **Semantic search**: Vector similarity search across message content using managed indexes [src/neo4j_agent_memory/memory/short_term.py:623-698]().
- **Entity extraction**: Optional extraction and linking to long-term memory entities via `MENTIONS` relationships [src/neo4j_agent_memory/memory/short_term.py:848-963]().
- **Batch operations**: Optimized bulk loading for transcript/document ingestion [src/neo4j_agent_memory/memory/short_term.py:285-422]().
- **Conversation Summarization**: LLM-backed summarization to compress history [src/neo4j_agent_memory/memory/short_term.py:17-62]().

Sources: [src/neo4j_agent_memory/memory/short_term.py:1-16](), [src/neo4j_agent_memory/memory/short_term.py:259-278]()

---

## Data Models

### Message

The `Message` class represents a single message in a conversation thread. It is a Pydantic model used for both data transfer and internal logic.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique message identifier [src/neo4j_agent_memory/memory/short_term.py:202]() |
| `role` | `MessageRole` | Message role (user, assistant, system, tool) [src/neo4j_agent_memory/memory/short_term.py:204]() |
| `content` | `str` | Message text content [src/neo4j_agent_memory/memory/short_term.py:205]() |
| `embedding` | `list[float] \| None` | Vector embedding for semantic search [src/neo4j_agent_memory/memory/short_term.py:208]() |
| `metadata` | `dict[str, Any]` | Custom metadata (speaker, turn_index, etc.) [src/neo4j_agent_memory/memory/short_term.py:207]() |
| `created_at` | `datetime` | Message creation timestamp [src/neo4j_agent_memory/memory/short_term.py:206]() |

Sources: [src/neo4j_agent_memory/memory/short_term.py:201-209]()

### MessageRole

Enumeration of valid message roles:

```python
class MessageRole(str, Enum):
    USER = "user"          # User input
    ASSISTANT = "assistant" # Agent/LLM response
    SYSTEM = "system"       # System instructions
    TOOL = "tool"          # Tool execution results
```

Sources: [src/neo4j_agent_memory/memory/short_term.py:193-199]()

---

## Neo4j Graph Structure

### Graph Schema

The short-term memory layer relies on specific node labels and relationship types to maintain conversation integrity.

```mermaid
graph TB
    subgraph "Short-Term Memory Nodes"
        Conv["(Conversation)<br/>{id, session_id, title}"]
        Msg1["(Message)<br/>{id, role, content, embedding}"]
        Msg2["(Message)<br/>{id, role, content, embedding}"]
        Msg3["(Message)<br/>{id, role, content, embedding}"]
    end
    
    subgraph "Long-Term Memory Nodes"
        Entity["(Entity)<br/>{id, name, type}"]
    end
    
    Conv -->|"HAS_MESSAGE"| Msg1
    Conv -->|"HAS_MESSAGE"| Msg2
    Conv -->|"HAS_MESSAGE"| Msg3
    Conv -.->|"FIRST_MESSAGE"| Msg1
    Msg1 -->|"NEXT_MESSAGE"| Msg2
    Msg2 -->|"NEXT_MESSAGE"| Msg3
    Msg2 -.->|"MENTIONS"| Entity
```

**Relationship Types:**
- `HAS_MESSAGE`: Links a `Conversation` to all its constituent `Message` nodes [src/neo4j_agent_memory/graph/schema.py:86]().
- `FIRST_MESSAGE`: Points from `Conversation` to the chronologically first `Message` [docs/modules/ROOT/pages/reference/api/short-term.adoc:272]().
- `NEXT_MESSAGE`: Sequential chain linking `Message` nodes [src/neo4j_agent_memory/memory/short_term.py:741]().
- `MENTIONS`: Links `Message` nodes to `Entity` nodes in the Knowledge Graph [src/neo4j_agent_memory/memory/short_term.py:1031]().

Sources: [src/neo4j_agent_memory/graph/schema.py:84-112](), [docs/modules/ROOT/pages/reference/api/short-term.adoc:266-276]()

---

## Core Operations

### Adding Messages

#### Single Message: `add_message()`

```python
async def add_message(
    self,
    session_id: str,
    role: MessageRole | str,
    content: str,
    *,
    metadata: dict[str, Any] | None = None,
    extract_entities: bool = True,
    generate_embedding: bool = True,
    # ... other params
) -> Message:
```

This method creates a `Message` node, associates it with a `Conversation` (creating it if necessary), and handles optional enrichment like entity extraction and embedding generation [src/neo4j_agent_memory/memory/short_term.py:483-550]().

#### Batch Messages: `add_messages_batch()`

Optimized for high-throughput ingestion (e.g., loading historical transcripts).

```python
async def add_messages_batch(
    self,
    session_id: str,
    messages: list[dict[str, Any]],
    *,
    batch_size: int = 100,
    generate_embeddings: bool = True,
    extract_entities: bool = False,
) -> list[Message]:
```

This method groups messages into transactions and utilizes batch embedding generation if the provider supports it (e.g., `SentenceTransformersProvider` via `embed_batch`) [src/neo4j_agent_memory/memory/short_term.py:285-422](), [src/neo4j_agent_memory/llm/adapters/sentence_transformers.py:127-132]().

### Semantic Search

Semantic search is performed via `search_messages()`, which uses the Neo4j vector index `message_embedding_idx` [src/neo4j_agent_memory/graph/schema.py:136]().

```python
async def search_messages(
    self,
    query: str,
    *,
    session_id: str | None = None,
    limit: int = 10,
    threshold: float = 0.7,
    metadata_filters: dict[str, Any] | None = None,
) -> list[Message]:
```

The system supports MongoDB-style metadata filtering. Since metadata is stored as JSON strings in Neo4j, filters are converted into Cypher `CONTAINS` clauses or pre-parsed map comparisons depending on available Neo4j procedures [src/neo4j_agent_memory/memory/short_term.py:95-184]().

### Conversation Summarization

The `ShortTermMemory` class provides a `get_conversation_summary()` method that uses an LLM to condense history.

```python
def _llm_summarizer(
    provider: "LLMProvider",
    *,
    max_tokens: int = 500,
    temperature: float = 0.0,
) -> Callable[[str], Awaitable[str]]:
```

This internal helper constructs a summarization prompt and calls the `LLMProvider.complete()` method to generate a concise summary of the transcript [src/neo4j_agent_memory/memory/short_term.py:17-62]().

---

## Integration and Flow

### Message Storage Flow

This diagram bridges the Natural Language space (User Input) to the Code Entity space (Classes and Methods).

```mermaid
sequenceDiagram
    participant U as "User / Agent"
    participant MC as "MemoryClient"
    participant STM as "ShortTermMemory"
    participant EP as "EmbeddingProvider"
    participant NC as "Neo4jClient"

    U->>MC: add_message(session_id, role, content)
    MC->>STM: add_message(...)
    
    alt generate_embedding=True
        STM->>EP: embed_one(content)
        EP-->>STM: vector[float]
    end
    
    STM->>NC: execute_write(CREATE_MESSAGE_QUERY)
    Note over NC: Creates :Message node<br/>Links to :Conversation<br/>Sets NEXT_MESSAGE
    NC-->>STM: Result Record
    STM-->>MC: Message Object
    MC-->>U: Message Object
```

Sources: [src/neo4j_agent_memory/memory/short_term.py:483-550](), [src/neo4j_agent_memory/llm/factory.py:100-140]()

### Multi-Framework Tooling

Short-term memory capabilities are exposed to agents via various framework integrations, such as AWS Strands.

```mermaid
graph LR
    subgraph "Strands Integration Space"
        ST["strands.tool: search_context"]
        FC["_get_or_create_client"]
    end

    subgraph "Library Space"
        MC["MemoryClient"]
        STM["ShortTermMemory"]
        SM["search_messages"]
    end

    ST --> FC
    FC --> MC
    MC --> STM
    STM --> SM
```

In the Strands integration, `search_context` acts as a wrapper that invokes `client.short_term.search_messages()` to provide relevant conversational context to the agent [src/neo4j_agent_memory/integrations/strands/tools.py:157-203]().

---

## Performance Considerations

### Vector Index Validation
To prevent runtime failures during semantic search, the `SchemaManager` validates that existing Neo4j vector indexes match the dimensions of the configured `EmbeddingProvider` [src/neo4j_agent_memory/graph/schema.py:149-181]().

### Managed Indexes
| Index Name | Label | Property | Type |
|------------|-------|----------|------|
| `message_id` | `Message` | `id` | Constraint [src/neo4j_agent_memory/graph/schema.py:86]() |
| `message_timestamp_idx` | `Message` | `timestamp` | Range Index [src/neo4j_agent_memory/graph/schema.py:111]() |
| `message_embedding_idx` | `Message` | `embedding` | Vector Index [src/neo4j_agent_memory/graph/schema.py:136]() |

Sources: [src/neo4j_agent_memory/graph/schema.py:81-142](), [tests/unit/test_index_validate.py:80-95]()

---

# Page: Long-Term Memory

# Long-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/how-to/preferences.adoc](docs/modules/ROOT/pages/how-to/preferences.adoc)
- [docs/modules/ROOT/pages/reference/api/long-term.adoc](docs/modules/ROOT/pages/reference/api/long-term.adoc)
- [src/neo4j_agent_memory/graph/query_builder.py](src/neo4j_agent_memory/graph/query_builder.py)
- [src/neo4j_agent_memory/memory/long_term.py](src/neo4j_agent_memory/memory/long_term.py)
- [tests/integration/test_long_term_memory.py](tests/integration/test_long_term_memory.py)
- [tests/unit/test_glirel_extractor.py](tests/unit/test_glirel_extractor.py)
- [tests/unit/test_poleo_schema.py](tests/unit/test_poleo_schema.py)
- [tests/unit/test_query_builder.py](tests/unit/test_query_builder.py)

</details>



## Purpose and Scope

Long-Term Memory (`LongTermMemory`) stores persistent, declarative knowledge extracted from conversations and documents. It maintains entities, user preferences, factual statements, and relationships between entities as a knowledge graph in Neo4j. This enables agents to accumulate domain knowledge over time and personalize interactions based on learned preferences.

For conversation history and recent context, see [Short-Term Memory](#3.1.1). For tracking agent reasoning and decision patterns, see [Reasoning Memory](#3.1.3).

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1-323](), [src/neo4j_agent_memory/__init__.py:9-10]()

---

## Architecture Overview

The following diagram shows the main components of Long-Term Memory and how they interact with the Neo4j database:

```mermaid
graph TB
    LTM["LongTermMemory"]
    
    subgraph "Data Models"
        Entity["Entity<br/>POLE+O Model"]
        Preference["Preference<br/>Category-based"]
        Fact["Fact<br/>Triple"]
        Relationship["Relationship<br/>Typed Edge"]
    end
    
    subgraph "Services"
        Embedder["Embedder<br/>Semantic Search"]
        Extractor["EntityExtractor<br/>Multi-stage Pipeline"]
        Resolver["EntityResolver<br/>Deduplication"]
        Geocoder["Geocoder<br/>Location Coords"]
        Enrichment["EnrichmentService<br/>Wikipedia/Diffbot"]
    end
    
    subgraph "Neo4j Database"
        EntityNode[("(Entity) Nodes<br/>Dynamic Labels")]
        PrefNode[("(Preference) Nodes")]
        FactNode[("(Fact) Nodes")]
        RelEdge[("[:RELATED_TO] Edges")]
    end
    
    LTM --> Entity
    LTM --> Preference
    LTM --> Fact
    LTM --> Relationship
    
    LTM --> Embedder
    LTM --> Extractor
    LTM --> Resolver
    LTM --> Geocoder
    LTM --> Enrichment
    
    Entity --> EntityNode
    Preference --> PrefNode
    Fact --> FactNode
    Relationship --> RelEdge
    
    Resolver --> EntityNode
    Geocoder --> EntityNode
    Enrichment --> EntityNode
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:311-356](), [src/neo4j_agent_memory/__init__.py:109-116]()

---

## Data Models

### Entity Model

The `Entity` class represents a knowledge graph entity using the **POLE+O** data model (Person, Object, Location, Event, Organization). Each entity supports optional subtypes for finer classification.

```mermaid
classDiagram
    class Entity {
        +UUID id
        +str name
        +str canonical_name
        +str type
        +str subtype
        +str description
        +float confidence
        +list~str~ aliases
        +dict attributes
        +UUID source_id
        +list~float~ embedding
        +dict metadata
        +display_name() str
        +full_type() str
    }
    
    class EntityType {
        <<enumeration>>
        PERSON
        OBJECT
        LOCATION
        EVENT
        ORGANIZATION
    }
    
    Entity --> EntityType
```

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Original entity name as extracted |
| `canonical_name` | `str` | Resolved canonical form after deduplication |
| `type` | `str` | Base type (PERSON, OBJECT, LOCATION, EVENT, ORGANIZATION) |
| `subtype` | `str` | Optional subtype (e.g., VEHICLE for OBJECT, CITY for LOCATION) |
| `confidence` | `float` | Extraction/resolution confidence score (0.0-1.0) |
| `aliases` | `list[str]` | Alternative names from deduplication |
| `embedding` | `list[float]` | Semantic embedding vector for similarity search |

**Type String Format:**
- Simple: `"PERSON"`, `"LOCATION"`
- With subtype: `"OBJECT:VEHICLE"`, `"LOCATION:CITY"`

The `parse_entity_type()` function at [src/neo4j_agent_memory/memory/long_term.py:200-213]() handles parsing type strings into `(type, subtype)` tuples.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:216-267]()

---

### Preference Model

The `Preference` class stores user preferences organized by category, enabling personalization of agent responses.

```mermaid
classDiagram
    class Preference {
        +UUID id
        +str category
        +str preference
        +str context
        +float confidence
        +list~UUID~ linked_entities
        +list~float~ embedding
        +dict metadata
    }
```

**Example Preferences:**

| Category | Preference | Context |
|----------|------------|---------|
| `"food"` | `"Vegetarian, prefers Mediterranean"` | `"general"` |
| `"communication"` | `"Likes concise responses"` | `"chat interactions"` |
| `"location"` | `"Lives in San Francisco"` | `null` |

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:284-292]()

---

### Fact Model

The `Fact` class represents declarative knowledge as subject-predicate-object triples with temporal validity bounds.

```mermaid
classDiagram
    class Fact {
        +UUID id
        +str subject
        +str predicate
        +str object
        +float confidence
        +UUID source_id
        +datetime valid_from
        +datetime valid_until
        +list~float~ embedding
        +dict metadata
        +as_triple() tuple~str~
    }
```

**Example Facts:**

```python
fact = Fact(
    subject="Neo4j",
    predicate="is_type_of",
    object="graph database",
    confidence=1.0,
    valid_from=datetime(2010, 1, 1)
)
```

Facts enable temporal reasoning by tracking when knowledge is valid through `valid_from` and `valid_until` fields.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:294-308]()

---

### Relationship Model

The `Relationship` class connects entities with typed, temporal edges in the knowledge graph.

```mermaid
classDiagram
    class Relationship {
        +UUID id
        +UUID source_id
        +UUID target_id
        +str type
        +str description
        +float confidence
        +datetime valid_from
        +datetime valid_until
        +dict attributes
        +dict metadata
    }
```

**Example Relationships:**

```
(Entity:PERSON "Alice") -[WORKS_AT {valid_from: 2020-01-01}]-> (Entity:ORGANIZATION "Acme Corp")
(Entity:PERSON "Alice") -[KNOWS {confidence: 0.9}]-> (Entity:PERSON "Bob")
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:269-282]()

---

## POLE+O Entity Classification

The POLE+O model (Person, Object, Location, Event, Organization) is a standard adapted for knowledge graph construction. It provides a consistent taxonomy while allowing flexible subtypes.

```mermaid
graph TB
    POLEO["POLE+O Model"]
    
    P["PERSON<br/>Individuals, Personas"]
    O["OBJECT<br/>Physical/Digital Items"]
    L["LOCATION<br/>Geographic Places"]
    E["EVENT<br/>Incidents, Occurrences"]
    ORG["ORGANIZATION<br/>Companies, Groups"]
    
    POLEO --> P
    POLEO --> O
    POLEO --> L
    POLEO --> E
    POLEO --> ORG
    
    P --> P1["INDIVIDUAL, ALIAS, PERSONA"]
    O --> O1["VEHICLE, DOCUMENT,<br/>PHONE, SOFTWARE"]
    L --> L1["CITY, COUNTRY,<br/>ADDRESS, LANDMARK"]
    E --> E1["MEETING, TRANSACTION,<br/>INCIDENT, CRIME"]
    ORG --> ORG1["COMPANY, NONPROFIT,<br/>GOVERNMENT, GROUP"]
```

**Type Validation and Sanitization:**

The system uses `query_builder.py` to ensure labels are safe for Cypher injection and follow Neo4j conventions.

1. **Normalization:** `validate_entity_type` converts strings to PascalCase labels (e.g., `"PERSON"` -> `"Person"`) [src/neo4j_agent_memory/graph/query_builder.py:162-176]().
2. **Subtype Validation:** `validate_subtype` checks if a subtype is valid for a given POLE+O type (e.g., `"VEHICLE"` is valid for `"OBJECT"`) [src/neo4j_agent_memory/graph/query_builder.py:177-206]().
3. **Label Sanitization:** `sanitize_label` uses `VALID_LABEL_PATTERN` to ensure labels start with a letter and contain only alphanumeric characters/underscores [src/neo4j_agent_memory/graph/query_builder.py:107-133]().

**Dynamic Label Creation:**

When an entity is stored, `build_create_entity_query` constructs a Cypher query with dynamic labels:
- `PERSON` entity gets label `:Person`
- `OBJECT:VEHICLE` entity gets labels `:Object:Vehicle`

**Sources:** [src/neo4j_agent_memory/graph/query_builder.py:16-69](), [src/neo4j_agent_memory/graph/query_builder.py:76-133](), [src/neo4j_agent_memory/graph/query_builder.py:245-283]()

---

## Entity Storage and Management

### Adding Entities

The `add_entity()` method provides comprehensive entity creation with optional resolution, deduplication, geocoding, and enrichment:

```mermaid
sequenceDiagram
    participant App
    participant LTM as LongTermMemory
    participant Resolver
    participant Dedup as _check_for_duplicates
    participant Geocoder
    participant Neo4j
    participant Queue as EnrichmentQueue
    
    App->>LTM: add_entity("San Francisco", "LOCATION:CITY")
    
    LTM->>LTM: Validate and parse type
    
    alt resolve=True
        LTM->>Resolver: resolve("San Francisco", existing)
        Resolver-->>LTM: canonical_name, confidence
    end
    
    LTM->>LTM: Generate embedding
    
    alt deduplicate=True
        LTM->>Dedup: _check_for_duplicates()
        Dedup-->>Neo4j: Vector similarity search
        Neo4j-->>Dedup: Potential matches
        alt similarity >= auto_merge_threshold
            Dedup-->>LTM: auto-merge with existing
            LTM-->>App: Return existing entity
        else similarity >= flag_threshold
            Dedup-->>Neo4j: Create SAME_AS relationship
        end
    end
    
    alt type=LOCATION and geocode=True
        LTM->>Geocoder: geocode("San Francisco")
        Geocoder-->>LTM: (lat, lng)
        LTM->>LTM: Create Neo4j Point
    end
    
    LTM->>Neo4j: build_create_entity_query()
    
    alt enrich=True
        LTM->>Queue: Enqueue for background enrichment
    end
    
    LTM-->>App: Return Entity + DeduplicationResult
```

**Method Signature:**

```python
async def add_entity(
    self,
    name: str,
    entity_type: EntityType | str,
    *,
    subtype: str | None = None,
    description: str | None = None,
    aliases: list[str] | None = None,
    attributes: dict[str, Any] | None = None,
    resolve: bool = True,
    generate_embedding: bool = True,
    deduplicate: bool = True,
    geocode: bool = True,
    enrich: bool = True,
    coordinates: tuple[float, float] | None = None,
    metadata: dict[str, Any] | None = None,
) -> tuple[Entity, DeduplicationResult]
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:376-553]()

---

### Entity Resolution and Deduplication

The deduplication system uses a three-threshold strategy to handle duplicate entities automatically:

#### Deduplication Configuration

```python
@dataclass
class DeduplicationConfig:
    enabled: bool = True
    auto_merge_threshold: float = 0.95  # Auto-merge if similarity >= 0.95
    flag_threshold: float = 0.85        # Flag for review if >= 0.85
    use_fuzzy_matching: bool = True
    fuzzy_threshold: float = 0.9
    max_candidates: int = 10
    match_same_type_only: bool = True
```

#### Three-Threshold Strategy

```mermaid
graph LR
    NewEntity["New Entity<br/>'Tesla Model S'"]
    
    VectorSearch["Vector<br/>Similarity<br/>Search"]
    
    Decision{"Similarity<br/>Score?"}
    
    AutoMerge["Auto-Merge<br/>≥ 0.95<br/>Add as alias"]
    FlagReview["Flag for Review<br/>≥ 0.85<br/>Create SAME_AS<br/>status=pending"]
    CreateNew["Create New<br/>< 0.85<br/>Distinct entity"]
    
    NewEntity --> VectorSearch
    VectorSearch --> Decision
    Decision -->|">= 0.95"| AutoMerge
    Decision -->|">= 0.85"| FlagReview
    Decision -->|"< 0.85"| CreateNew
```

**Deduplication Result:**

The `DeduplicationResult` [src/neo4j_agent_memory/memory/long_term.py:64-83]() tracks the action taken: `none`, `merged`, or `flagged`.

**Implementation:**

The `_check_for_duplicates()` method at [src/neo4j_agent_memory/memory/long_term.py:832-932]() performs:

1. **Vector similarity search** using embeddings (cosine similarity).
2. **Optional fuzzy string matching** using RapidFuzz for name variations.
3. **Auto-merge** for high-confidence matches:
   - Returns existing entity.
   - Adds new name as alias via `_add_alias_to_entity()` [src/neo4j_agent_memory/memory/long_term.py:1123-1138]().
4. **Flag for review** for medium-confidence matches:
   - Creates `SAME_AS` relationship with `status: "pending"`.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:22-107](), [src/neo4j_agent_memory/memory/long_term.py:832-932]()

---

### Entity Enrichment

The enrichment system adds external knowledge from Wikipedia and Diffbot asynchronously.

**Background Service:**

The `BackgroundEnrichmentService` runs as an asyncio task, processing a queue of entity IDs with rate limiting [src/neo4j_agent_memory/memory/long_term.py:1140-1219]().

**Manual Enrichment:**

For batch enrichment of existing entities:

```python
# Enrich all unenriched entities
stats = await client.long_term.enrich_unenriched_entities(
    batch_size=10,
    rate_limit=0.5
)
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1140-1219]()

---

### Geocoding for Locations

Location entities can be automatically geocoded to add latitude/longitude coordinates as Neo4j `Point` properties.

**Usage:**

```python
# Automatic geocoding on entity creation
entity, _ = await client.long_term.add_entity(
    name="Golden Gate Bridge",
    entity_type="LOCATION",
    geocode=True
)
```

**Spatial Queries:**

The `search_locations_near` method [src/neo4j_agent_memory/memory/long_term.py:1366-1394]() enables finding entities within a specific radius using Neo4j's `point.distance` function.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1366-1394](), [src/neo4j_agent_memory/graph/queries.py]()

---

## Preference Management

Preferences enable personalization by tracking user likes, dislikes, and behavioral patterns.

### Adding Preferences

```python
async def add_preference(
    self,
    category: str,
    preference: str,
    *,
    context: str | None = None,
    confidence: float = 1.0,
    linked_entities: list[UUID] | None = None,
    generate_embedding: bool = True,
    metadata: dict[str, Any] | None = None,
) -> Preference
```

### Extracting Preferences

The `extract_and_store_preferences()` method [src/neo4j_agent_memory/memory/long_term.py:682-749]() uses an LLM to detect preferences in text and store them in the graph.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:555-749]()

---

## Fact Storage

Facts represent declarative knowledge as subject-predicate-object triples with temporal validity.

### Adding Facts

```python
async def add_fact(
    self,
    subject: str,
    predicate: str,
    object: str,
    *,
    confidence: float = 1.0,
    source_id: UUID | None = None,
    valid_from: datetime | None = None,
    valid_until: datetime | None = None,
    generate_embedding: bool = True,
    metadata: dict[str, Any] | None = None,
) -> Fact
```

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:751-830]()

---

## Search and Retrieval

Long-Term Memory supports multiple search strategies for retrieving relevant knowledge.

### Vector Similarity Search

The system uses `db.index.vector.queryNodes` to perform semantic search on entities, preferences, and facts [src/neo4j_agent_memory/memory/long_term.py:1221-1364]().

**Context Retrieval:**

The `get_context()` method [src/neo4j_agent_memory/memory/long_term.py:1440-1510]() provides a combined, formatted string of relevant entities, preferences, and facts for injection into LLM prompts.

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:1221-1364](), [src/neo4j_agent_memory/memory/long_term.py:1440-1510]()

---

# Page: Reasoning Memory

# Reasoning Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audit-trail/main.py](examples/audit-trail/main.py)
- [src/neo4j_agent_memory/extraction/factory.py](src/neo4j_agent_memory/extraction/factory.py)
- [src/neo4j_agent_memory/memory/buffered.py](src/neo4j_agent_memory/memory/buffered.py)
- [src/neo4j_agent_memory/memory/consolidation.py](src/neo4j_agent_memory/memory/consolidation.py)
- [src/neo4j_agent_memory/memory/eval.py](src/neo4j_agent_memory/memory/eval.py)
- [src/neo4j_agent_memory/memory/reasoning.py](src/neo4j_agent_memory/memory/reasoning.py)
- [src/neo4j_agent_memory/memory/users.py](src/neo4j_agent_memory/memory/users.py)
- [tests/integration/test_touched_edges.py](tests/integration/test_touched_edges.py)

</details>



Reasoning Memory captures an agent's decision-making process by recording reasoning traces, steps, and tool calls with performance metrics. This enables agents to learn from past interactions, identify successful problem-solving patterns, and provide an audit trail of how specific entities were "touched" during execution.

For information about conversation history and message storage, see [Short-Term Memory](#3.1.1). For entity and fact storage, see [Long-Term Memory](#3.1.2).

## Core Concepts

Reasoning Memory implements a hierarchical structure that mirrors the agent's cognitive process, linking high-level tasks to specific tool invocations and the entities they affect.

### Reasoning Hierarchy and Code Entity Mapping

The following diagram maps the conceptual reasoning flow to the specific Pydantic models and Neo4j labels used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Agent Task<br/>'Find healthcare clients'"]
        Thought["Internal Reasoning<br/>'Search for Anthem'"]
    end

    subgraph "Code Entity Space (ReasoningMemory)"
        RT["ReasoningTrace Class<br/>Label: :ReasoningTrace"]
        RS["ReasoningStep Class<br/>Label: :ReasoningStep"]
        TC["ToolCall Class<br/>Label: :ToolCall"]
        ENT["EntityRef Class<br/>Label: :Entity"]
    end

    Task -->|"Recorded by"| RT
    Thought -->|"Stored in"| RS
    RT -->|"HAS_STEP"| RS
    RS -->|"USES_TOOL"| TC
    TC -->|"TOUCHED (via HookContext)"| ENT
    RS -->|"TOUCHED"| ENT
```
**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:73-107](), [examples/audit-trail/main.py:78-107](), [src/neo4j_agent_memory/schema/models.py:1-50]()

### Data Models

| Class Name | Node Label | Purpose | Key Attributes |
| :--- | :--- | :--- | :--- |
| `ReasoningTrace` | `:ReasoningTrace` | Top-level container for a task execution. | `task`, `success`, `outcome`, `error_kind`, `task_embedding`. |
| `ReasoningStep` | `:ReasoningStep` | A single iteration of the think-act-observe cycle. | `thought`, `action`, `observation`, `step_number`. |
| `ToolCall` | `:ToolCall` | Details of a specific tool invocation. | `tool_name`, `arguments`, `result`, `duration_ms`, `status`. |
| `TraceOutcome` | N/A (Structured Data) | Encapsulates the final result of a trace. | `success`, `summary`, `error_kind`, `metrics`. |

**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:62-107](), [src/neo4j_agent_memory/schema/models.py:31-32]()

## Tool Call Tracking and Audit Trails

A key feature of the reasoning memory (introduced in v0.3) is the ability to track which entities were "touched" during a reasoning step. This creates a 1-hop audit trail between agent logic and the knowledge graph.

### The :TOUCHED Relationship

When a tool is called, the system can record relationships between the `ReasoningStep` and the `Entity` nodes it interacted with. This is handled via the `record_tool_call` method and its `touched_entities` parameter.

```python
await client.reasoning.record_tool_call(
    step.id,
    tool_name="recommend_team",
    arguments={"client_name": "Anthem"},
    touched_entities=[
        EntityRef(name="Anthem", type="Client"),
    ],
)
```
**Sources:** [examples/audit-trail/main.py:85-94](), [tests/integration/test_touched_edges.py:29-38]()

### Automated Inference with Hooks

The `ReasoningMemory` class supports observer hooks that fire after a tool call is persisted. This allows developers to implement domain-specific logic to infer which entities were touched based on the tool's result.

1.  **Register Hook**: Use the `@client.reasoning.on_tool_call_recorded` decorator.
2.  **Add Edges**: Use the `HookContext.add_touched_edge()` helper.

```mermaid
sequenceDiagram
    participant A as Agent Code
    participant R as ReasoningMemory
    participant H as ToolCallHook
    participant DB as Neo4j

    A->>R: record_tool_call(step_id, tool, result)
    R->>DB: CREATE (:ToolCall)
    R->>H: Trigger hook(tool_call, ctx)
    Note over H: infer_touched(result)
    H->>R: ctx.add_touched_edge(EntityRef)
    R->>DB: MERGE (step)-[:TOUCHED]->(entity)
```
**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:20-24](), [examples/audit-trail/main.py:59-67](), [tests/integration/test_touched_edges.py:78-82]()

## Learning from Past Interactions

Agents use reasoning memory to perform few-shot learning by retrieving successful traces of similar tasks.

### Semantic Task Retrieval
The `ReasoningTrace` stores a `task_embedding` generated from the task description [src/neo4j_agent_memory/memory/reasoning.py:101](). The `get_similar_traces` method performs a vector similarity search to find relevant past experiences.

### Structured Outcomes
The `TraceOutcome` model allows agents to categorize failures using the `error_kind` field (e.g., "timeout", "rate_limit"). This field is indexed in Neo4j, allowing the system to analyze failure patterns across many traces [tests/integration/test_touched_edges.py:130-146]().

## Implementation Details

### Performance and Buffering
For high-throughput environments, reasoning memory writes can be offloaded to a background drainer using `write_mode="buffered"`. This prevents database latency from blocking the agent's response path.

- **Class**: `BufferedWriter` [src/neo4j_agent_memory/memory/buffered.py:70]()
- **Usage**: `client.buffered.submit(query, params)` [src/neo4j_agent_memory/memory/buffered.py:111]()

### Consolidation and Hygiene
Reasoning traces can become long and fragmented. The `ConsolidationMemory` provides primitives to maintain memory health:
- `summarize_long_traces`: Identifies traces with many steps (default >20) that need LLM-generated summaries [src/neo4j_agent_memory/memory/consolidation.py:143-162]().

### Evaluation
The `EvalMemory` class includes an `audit` dimension that verifies "audit completeness." It checks if the `(:Entity)<-[:TOUCHED]-(:ReasoningStep)` paths in the graph cover the expected steps for a given entity [src/neo4j_agent_memory/memory/eval.py:109-140]().

**Sources:** [src/neo4j_agent_memory/memory/buffered.py:1-27](), [src/neo4j_agent_memory/memory/consolidation.py:1-23](), [src/neo4j_agent_memory/memory/eval.py:46-51]()

---

# Page: MemoryClient Interface

# MemoryClient Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/modules/ROOT/pages/how-to/create-context-graph-mcp.adoc](docs/modules/ROOT/pages/how-to/create-context-graph-mcp.adoc)
- [docs/modules/ROOT/pages/reference/mcp-tools.adoc](docs/modules/ROOT/pages/reference/mcp-tools.adoc)
- [docs/modules/ROOT/pages/tutorials/mcp-server.adoc](docs/modules/ROOT/pages/tutorials/mcp-server.adoc)
- [examples/lennys-memory/scripts/geocode_locations.py](examples/lennys-memory/scripts/geocode_locations.py)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [src/neo4j_agent_memory/core/__init__.py](src/neo4j_agent_memory/core/__init__.py)
- [src/neo4j_agent_memory/core/memory.py](src/neo4j_agent_memory/core/memory.py)
- [src/neo4j_agent_memory/embeddings/openai.py](src/neo4j_agent_memory/embeddings/openai.py)
- [src/neo4j_agent_memory/embeddings/sentence_transformers.py](src/neo4j_agent_memory/embeddings/sentence_transformers.py)
- [src/neo4j_agent_memory/graph/client.py](src/neo4j_agent_memory/graph/client.py)
- [src/neo4j_agent_memory/integration.py](src/neo4j_agent_memory/integration.py)
- [src/neo4j_agent_memory/mcp/_tools.py](src/neo4j_agent_memory/mcp/_tools.py)
- [tests/integration/test_memory_client.py](tests/integration/test_memory_client.py)
- [tests/unit/mcp/test_fastmcp_tools.py](tests/unit/mcp/test_fastmcp_tools.py)
- [tests/unit/test_integration.py](tests/unit/test_integration.py)
- [uv.lock](uv.lock)

</details>



This page documents the `MemoryClient` class, which serves as the main entry point for interacting with the neo4j-agent-memory library. The `MemoryClient` provides unified access to all three memory types (short-term, long-term, reasoning) and handles connection lifecycle management, configuration, and provider initialization.

For details on the individual memory types, see [Three-Layer Memory Architecture](#3.1). For configuration options, see [Configuration System](#3.4).

---

## Overview

The `MemoryClient` class is defined in [src/neo4j_agent_memory/__init__.py:194-235]() and acts as a facade over the three memory subsystems. It manages:

- **Connection lifecycle** - async context manager for Neo4j connections.
- **Memory type instances** - lazy initialization of `ShortTermMemory`, `LongTermMemory`, `ReasoningMemory`.
- **Provider initialization** - creates embedder, extractor, resolver, geocoder, and enrichment services from configuration.
- **Unified operations** - cross-memory search and context retrieval.
- **Schema management** - database index and constraint setup via `SchemaManager`.

**Sources:** [src/neo4j_agent_memory/__init__.py:194-235](), [src/neo4j_agent_memory/graph/client.py:19-25]()

---

## Class Signature and Initialization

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
    ):
```

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `settings` | `MemorySettings \| None` | Configuration object (uses defaults if not provided) [src/neo4j_agent_memory/config/settings.py:381-406]() |
| `embedder` | `EmbeddingProvider \| None` | Optional embedder override (for testing/customization) |
| `extractor` | `EntityExtractor \| None` | Optional extractor override |
| `resolver` | `EntityResolver \| None` | Optional resolver override |
| `geocoder` | `Geocoder \| None` | Optional geocoder override |
| `enrichment_provider` | `EnrichmentProvider` | Optional enrichment provider override |

The client stores these parameters but does not perform any connection or initialization until `connect()` is called (either explicitly or via async context manager).

**Sources:** [src/neo4j_agent_memory/__init__.py:12-38](), [src/neo4j_agent_memory/config/settings.py:381-406]()

---

## Lifecycle Management

### Connection Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MC as "MemoryClient"
    participant NC as "Neo4jClient"
    participant SM as "SchemaManager"
    participant Providers as "Providers<br/>(Embedder, Extractor, etc.)"
    participant Memory as "Memory Instances<br/>(STM, LTM, RM)"

    App->>MC: __init__(settings)
    Note over MC: Store settings,<br/>no connection yet

    App->>MC: __aenter__() or connect()
    MC->>NC: Neo4jClient(config)
    NC->>NC: connect()
    Note over NC: Establish Neo4j<br/>connection pool

    MC->>SM: SchemaManager(client)
    SM->>NC: setup_all()
    Note over SM: Create indexes,<br/>constraints

    MC->>Providers: _create_embedder()
    MC->>Providers: _create_extractor()
    MC->>Providers: _create_resolver()
    MC->>Providers: _create_geocoder()

    MC->>Memory: ShortTermMemory(client, embedder)
    MC->>Memory: LongTermMemory(client, embedder, resolver)
    MC->>Memory: ReasoningMemory(client, embedder)

    MC-->>App: return self

    App->>MC: Use memory operations...

    App->>MC: __aexit__() or close()
    MC->>NC: close()
    NC-->>MC: Connection closed
```
**Sources:** [src/neo4j_agent_memory/graph/client.py:41-70](), [src/neo4j_agent_memory/graph/schema.py:1-20]()

### Async Context Manager Pattern (Recommended)

The recommended pattern uses Python's async context manager protocol to ensure the `AsyncDriver` is properly closed.

```python
from neo4j_agent_memory import MemoryClient, MemorySettings
from pydantic import SecretStr

settings = MemorySettings(
    neo4j={"uri": "bolt://localhost:7687", "password": SecretStr("password")}
)

async with MemoryClient(settings) as client:
    # Client is now connected and ready
    await client.short_term.add_message(
        session_id="user-123",
        role="user",
        content="Hello!"
    )
    # Connection automatically closed on exit via __aexit__
```

**Sources:** [src/neo4j_agent_memory/__init__.py:19-38](), [src/neo4j_agent_memory/graph/client.py:77-84]()

### Manual Connection Management

For more control, you can manage the connection lifecycle explicitly:

```python
client = MemoryClient(settings)

try:
    await client.connect()  # Establish connection and verify connectivity
    # Use client...
finally:
    await client.close()    # Close driver and release resources
```

**Sources:** [src/neo4j_agent_memory/graph/client.py:41-75]()

---

## Memory Type Access

### Property-Based Access

The client exposes three memory instances via properties. These properties raise `NotConnectedError` if accessed before `connect()` is called.

```mermaid
graph LR
    MC["MemoryClient"]
    STM["short_term<br/>ShortTermMemory"]
    LTM["long_term<br/>LongTermMemory"]
    RM["reasoning<br/>ReasoningMemory"]
    Schema["schema<br/>SchemaManager"]

    MC -->|".short_term"| STM
    MC -->|".long_term"| LTM
    MC -->|".reasoning"| RM
    MC -->|".schema"| Schema

    STM -.->|"Manages"| Conv["Conversation<br/>Message"]
    LTM -.->|"Manages"| Entities["Entity<br/>Preference<br/>Fact"]
    RM -.->|"Manages"| Traces["ReasoningTrace<br/>ToolCall"]
```
**Sources:** [src/neo4j_agent_memory/__init__.py:5-9](), [src/neo4j_agent_memory/__init__.py:162-188]()

### Memory Subsystems

*   **Short-Term Memory (`.short_term`)**: Handles conversation history, message storage, and session info. [src/neo4j_agent_memory/memory/short_term.py:181-188]()
*   **Long-Term Memory (`.long_term`)**: Manages entities, facts, preferences, and relationships. [src/neo4j_agent_memory/memory/long_term.py:162-169]()
*   **Reasoning Memory (`.reasoning`)**: Tracks reasoning traces and tool usage patterns. [src/neo4j_agent_memory/memory/reasoning.py:170-180]()

---

## Unified Operations

### Cross-Memory Context Retrieval

The `get_context()` method searches across all three memory types and returns a formatted context string suitable for LLM prompts.

```python
context = await client.get_context(
    query="restaurant recommendation",
    session_id="user-123"
)
```

**Context Retrieval Flow:**

```mermaid
graph TD
    Query["get_context(query,<br/>session_id)"]
    
    Query --> STM["short_term search"]
    Query --> LTM["long_term search"]
    Query --> RM["reasoning search"]
    
    STM --> STM_Res["Conversation History"]
    LTM --> LTM_Res["Entities & Preferences"]
    RM --> RM_Res["Past Reasoning Traces"]
    
    STM_Res --> Format["Combine & Format"]
    LTM_Res --> Format
    RM_Res --> Format
    
    Format --> Output["LLM Context String"]
```
**Sources:** [src/neo4j_agent_memory/__init__.py:36-37](), [src/neo4j_agent_memory/integration.py:143-152]()

### Graph Export for Visualization

The client can export the memory state as a graph structure, useful for frontend visualizations like the one in the demo application.

| Model | Description | File |
|-------|-------------|------|
| `GraphNode` | Represents a node with labels and properties | [src/neo4j_agent_memory/__init__.py:82-88]() |
| `GraphRelationship` | Represents a relationship between nodes | [src/neo4j_agent_memory/__init__.py:90-98]() |
| `MemoryGraph` | Container for nodes, relationships, and metadata | [src/neo4j_agent_memory/__init__.py:100-111]() |

---

## Integration Layer

The `MemoryIntegration` class (found in [src/neo4j_agent_memory/integration.py:47-104]()) provides a high-level wrapper over `MemoryClient` for common operations, including automatic session management and background preference detection.

### Session Strategies
Available via `SessionStrategy` [src/neo4j_agent_memory/integration.py:34-45]():
- `PER_CONVERSATION`: New UUID per instance.
- `PER_DAY`: Format `{user_id}-YYYY-MM-DD`.
- `PERSISTENT`: Uses the `user_id` directly.

**Sources:** [src/neo4j_agent_memory/integration.py:34-45](), [src/neo4j_agent_memory/integration.py:154-178]()

---

## Configuration

### MemorySettings
The client is configured via `MemorySettings`, which aggregates configuration for all sub-components.

```mermaid
graph TD
    MS["MemorySettings"]
    
    MS --> Neo4j["neo4j<br/>Neo4jConfig"]
    MS --> Embed["embedding<br/>EmbeddingConfig"]
    MS --> LLM["llm<br/>LLMConfig"]
    MS --> Extract["extraction<br/>ExtractionConfig"]
    MS --> Geo["geocoding<br/>GeocodingConfig"]
    
    Neo4j -.-> NC["uri, username, password"]
    Embed -.-> EC["provider, model, dimensions"]
    Extract -.-> EX["extractor_type, stages"]
```
**Sources:** [src/neo4j_agent_memory/config/settings.py:15-68](), [src/neo4j_agent_memory/config/settings.py:381-406]()

### Database Client
The underlying `Neo4jClient` handles the raw `bolt` or `neo4j` protocol connections using the `AsyncGraphDatabase` driver.

- `execute_read`: For Cypher read queries. [src/neo4j_agent_memory/graph/client.py:102-126]()
- `execute_write`: For Cypher write queries. [src/neo4j_agent_memory/graph/client.py:128-152]()
- `vector_search`: Specialized method for `db.index.vector.queryNodes`. [src/neo4j_agent_memory/graph/client.py:154-198]()

**Sources:** [src/neo4j_agent_memory/graph/client.py:102-198]()

---

# Page: Entity Extraction and Processing

# Entity Extraction and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/images/diagrams/excalidraw/extraction-pipeline.excalidraw](docs/modules/ROOT/images/diagrams/excalidraw/extraction-pipeline.excalidraw)
- [docs/modules/ROOT/images/diagrams/excalidraw/graph-schema.excalidraw](docs/modules/ROOT/images/diagrams/excalidraw/graph-schema.excalidraw)
- [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc](docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc)
- [docs/modules/ROOT/pages/explanation/resolution-deduplication.adoc](docs/modules/ROOT/pages/explanation/resolution-deduplication.adoc)
- [docs/modules/ROOT/pages/how-to/batch-processing.adoc](docs/modules/ROOT/pages/how-to/batch-processing.adoc)
- [docs/modules/ROOT/pages/how-to/deduplication.adoc](docs/modules/ROOT/pages/how-to/deduplication.adoc)
- [docs/modules/ROOT/pages/how-to/entities.adoc](docs/modules/ROOT/pages/how-to/entities.adoc)
- [docs/modules/ROOT/pages/how-to/entity-extraction.adoc](docs/modules/ROOT/pages/how-to/entity-extraction.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/crewai.adoc](docs/modules/ROOT/pages/how-to/integrations/crewai.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/langchain.adoc](docs/modules/ROOT/pages/how-to/integrations/langchain.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/llamaindex.adoc](docs/modules/ROOT/pages/how-to/integrations/llamaindex.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/pydantic-ai.adoc](docs/modules/ROOT/pages/how-to/integrations/pydantic-ai.adoc)
- [docs/modules/ROOT/pages/how-to/messages.adoc](docs/modules/ROOT/pages/how-to/messages.adoc)
- [src/neo4j_agent_memory/cli/main.py](src/neo4j_agent_memory/cli/main.py)
- [src/neo4j_agent_memory/extraction/__init__.py](src/neo4j_agent_memory/extraction/__init__.py)
- [src/neo4j_agent_memory/extraction/gliner_extractor.py](src/neo4j_agent_memory/extraction/gliner_extractor.py)
- [src/neo4j_agent_memory/extraction/pipeline.py](src/neo4j_agent_memory/extraction/pipeline.py)
- [src/neo4j_agent_memory/extraction/streaming.py](src/neo4j_agent_memory/extraction/streaming.py)
- [src/neo4j_agent_memory/observability/base.py](src/neo4j_agent_memory/observability/base.py)
- [tests/integration/test_poleo_integration.py](tests/integration/test_poleo_integration.py)
- [tests/unit/mcp/test_mcp_cli.py](tests/unit/mcp/test_mcp_cli.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)
- [tests/unit/test_entity_deduplication.py](tests/unit/test_entity_deduplication.py)

</details>



## Purpose and Scope

This page provides an overview of the entity extraction and processing system in `neo4j-agent-memory`. The system transforms unstructured text into structured entity nodes stored in Neo4j, with automatic deduplication, enrichment, and relationship extraction.

For detailed information about specific subsystems:
- Multi-stage extraction pipeline configuration: see [Multi-Stage Extraction Pipeline](#3.3.1)
- Entity deduplication and resolution strategies: see [Entity Resolution and Deduplication](#3.3.2)
- Background enrichment and geocoding: see [Entity Enrichment and Geocoding](#3.3.3)

This page covers the overall architecture, data flow, and how the three subsystems work together to process entities from raw text to enriched graph nodes.

**Sources:** [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:1-123](), [src/neo4j_agent_memory/cli/main.py:1-244]()

---

## System Architecture

The entity extraction and processing system consists of four main stages that transform text into graph-native entity nodes.

```mermaid
graph TB
    subgraph "Input Space"
        Text["Raw Text Input"]
    end
    
    subgraph "Stage 1: Extraction Pipeline [extraction/pipeline.py]"
        Pipeline["ExtractionPipeline"]
        SpaCy["SpacyEntityExtractor"]
        GLiNER["GLiNEREntityExtractor"]
        LLM["LLMEntityExtractor"]
        Merge["MergeStrategy"]
        
        Pipeline --> SpaCy
        Pipeline --> GLiNER
        Pipeline --> LLM
        SpaCy --> Merge
        GLiNER --> Merge
        LLM --> Merge
    end
    
    subgraph "Stage 2: Resolution [memory/long_term.py]"
        Dedup["DeduplicationConfig"]
        Exact["Exact Match"]
        Fuzzy["Fuzzy Match"]
        Semantic["Semantic Similarity"]
        
        Dedup --> Exact
        Dedup --> Fuzzy
        Dedup --> Semantic
    end
    
    subgraph "Stage 3: Enrichment [enrichment/background.py]"
        Enrichment["BackgroundEnrichmentService"]
        Wiki["WikimediaProvider"]
        Geo["Geocoder"]
        
        Enrichment --> Wiki
        Enrichment --> Geo
    end
    
    subgraph "Stage 4: Storage [Neo4j Graph]"
        LTM["LongTermMemory"]
        Neo4j[("Neo4j Database<br/>:Entity nodes")]
        
        LTM --> Neo4j
    end
    
    Text --> Pipeline
    Merge --> Dedup
    Dedup --> LTM
    LTM --> Enrichment
    Enrichment --> Neo4j
```

**Diagram: Entity Processing Pipeline Architecture**

The system processes entities through four stages:

1. **Extraction**: Multi-stage pipeline extracts entities from text using `SpacyEntityExtractor`, `GLiNEREntityExtractor`, and `LLMEntityExtractor` [src/neo4j_agent_memory/extraction/pipeline.py:1-100]().
2. **Resolution**: Checks for duplicates using thresholds defined in `DeduplicationConfig` [src/neo4j_agent_memory/memory/long_term.py:22-62]().
3. **Enrichment**: Background service asynchronously enriches entities with Wikipedia data and geocodes locations [docs/modules/ROOT/pages/explanation/resolution-deduplication.adoc:1-50]().
4. **Storage**: `LongTermMemory` stores entities as Neo4j nodes with dynamic POLE+O type labels [src/neo4j_agent_memory/memory/long_term.py:800-1100]().

**Sources:** [src/neo4j_agent_memory/extraction/pipeline.py:1-100](), [src/neo4j_agent_memory/memory/long_term.py:22-62](), [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:18-123]()

---

## Data Flow

The following diagram shows how data flows from raw text to Neo4j entity nodes, including all intermediate transformations.

```mermaid
sequenceDiagram
    participant Text as "Message Content"
    participant STM as "ShortTermMemory.add_message()"
    participant Pipeline as "ExtractionPipeline"
    participant LTM as "LongTermMemory.add_entity()"
    participant Dedup as "DeduplicationConfig"
    participant Neo4j as "Neo4j Database"
    
    Text->>STM: add_message(extract_entities=True)
    STM->>Pipeline: extract(text)
    
    Note over Pipeline: spaCy pass (Fast)
    Note over Pipeline: GLiNER pass (Domain)
    Note over Pipeline: LLM pass (Refinement)
    
    Pipeline->>STM: ExtractionResult
    
    loop For each ExtractedEntity
        STM->>LTM: add_entity(name, type)
        LTM->>Dedup: check thresholds
        
        alt score >= auto_merge_threshold (0.95)
            LTM->>Neo4j: Merge with existing node
        else score >= flag_threshold (0.85)
            LTM->>Neo4j: Create SAME_AS relationship
        else score < 0.85
            LTM->>Neo4j: Create new :Entity node
        end
        
        LTM->>Neo4j: CREATE (msg)-[:MENTIONS]->(entity)
    end
    
    STM-->>Text: Success
```

**Diagram: Entity Processing Data Flow**

Key data transformations:

1. **Raw text → ExtractionResult**: Pipeline runs multiple extractors and merges results based on a `MergeStrategy` (e.g., `CONFIDENCE`, `UNION`, `INTERSECTION`) [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:123-189]().
2. **ExtractedEntity → Entity node**: `LongTermMemory.add_entity()` handles deduplication logic [src/neo4j_agent_memory/memory/long_term.py:800-1100]().
3. **Deduplication Thresholds**: Configurable via `DeduplicationConfig` to allow auto-merging, flagging, or creating new nodes [tests/unit/test_entity_deduplication.py:17-78]().

**Sources:** [src/neo4j_agent_memory/memory/long_term.py:22-123](), [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:123-189](), [tests/unit/test_entity_deduplication.py:82-129]()

---

## Component Overview

### Extraction Pipeline

The extraction pipeline implements a multi-stage cascade that balances speed, accuracy, and cost. It is often configured using the `ExtractorBuilder` or the `cli` [src/neo4j_agent_memory/cli/main.py:158-216]().

| Stage | Extractor Class | Speed | Best For |
|-------|----------------|-------|----------|
| 1 | `SpacyEntityExtractor` | Very Fast | High-volume, standard types |
| 2 | `GLiNEREntityExtractor` | Fast | Domain-specific, local deployment |
| 3 | `LLMEntityExtractor` | Slow | Complex text, high accuracy |

**Key classes:**
- `ExtractionPipeline`: [src/neo4j_agent_memory/extraction/pipeline.py]()
- `ExtractionResult`: Container for entities, relations, and preferences [tests/unit/test_cli.py:46-78]()
- `GLiNEREntityExtractor`: Zero-shot NER using transformer models [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:47-69]()

**Sources:** [docs/modules/ROOT/pages/how-to/entity-extraction.adoc:61-94](), [src/neo4j_agent_memory/cli/main.py:185-216]()

---

### Entity Resolution and Deduplication

Resolution prevents duplicate nodes in the context graph by comparing incoming entities against existing ones using string and vector similarity [tests/unit/test_entity_deduplication.py:182-205]().

The strategy uses a three-threshold approach defined in `DeduplicationConfig`:
- **Auto-merge**: High similarity (default 0.95) triggers an automatic merge [tests/unit/test_entity_deduplication.py:22-25]().
- **Flag**: Medium similarity (default 0.85) creates a `SAME_AS` relationship for manual review [tests/unit/test_entity_deduplication.py:26-26]().
- **New**: Low similarity creates a new entity node.

**Key classes:**
- `DeduplicationConfig`: [src/neo4j_agent_memory/memory/long_term.py:22-62]()
- `DeduplicationResult`: [tests/unit/test_entity_deduplication.py:79-129]()
- `DuplicateCandidate`: [tests/unit/test_entity_deduplication.py:157-180]()

**Sources:** [tests/unit/test_entity_deduplication.py:1-180](), [src/neo4j_agent_memory/memory/long_term.py:22-62]()

---

### Entity Enrichment

Enrichment adds external context (Wikipedia descriptions, coordinates) to entities in the background.

- **WikimediaProvider**: Fetches descriptions and image URLs [docs/modules/ROOT/pages/explanation/resolution-deduplication.adoc:1-50]().
- **Geocoder**: Converts location names into `point` properties for spatial queries in Neo4j.

**Sources:** [docs/modules/ROOT/pages/explanation/resolution-deduplication.adoc:1-50](), [examples/lennys-memory/README.md:399-434]()

---

## Storage and Relationships

Entities are stored with dynamic labels based on the POLE+O schema (Person, Organization, Location, Event + Object).

- **MENTIONS**: Links a `Message` to an `Entity` [docs/modules/ROOT/images/diagrams/excalidraw/graph-schema.excalidraw:86-86]().
- **SAME_AS**: Links two `Entity` nodes that may be duplicates [docs/modules/ROOT/images/diagrams/excalidraw/graph-schema.excalidraw:143-143]().
- **RELATED_TO**: Stores extracted relationships (e.g., `WORKS_AT`) [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:219-232]().

**Sources:** [docs/modules/ROOT/pages/explanation/extraction-pipeline.adoc:219-242](), [docs/modules/ROOT/images/diagrams/excalidraw/graph-schema.excalidraw:119-174]()

---

## Usage Example

### CLI Extraction
The system can be tested directly via the CLI:
```bash
neo4j-agent-memory extract "John works at Acme Corp" --extractor hybrid --format table
```
[src/neo4j_agent_memory/cli/main.py:1-9]()

### Programmatic Extraction
```python
from neo4j_agent_memory.extraction import GLiNEREntityExtractor

extractor = GLiNEREntityExtractor.for_poleo()
result = await extractor.extract("Jane Smith visited the Paris office.")

for entity in result.entities:
    print(f"Found {entity.name} of type {entity.type}")
```
[docs/modules/ROOT/pages/how-to/entity-extraction.adoc:23-47]()

**Sources:** [src/neo4j_agent_memory/cli/main.py:1-9](), [docs/modules/ROOT/pages/how-to/entity-extraction.adoc:23-47]()

---

# Page: Multi-Stage Extraction Pipeline

# Multi-Stage Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/domain-schemas/news_articles.py](examples/domain-schemas/news_articles.py)
- [examples/domain-schemas/podcast_transcripts.py](examples/domain-schemas/podcast_transcripts.py)
- [examples/domain-schemas/poleo_investigations.py](examples/domain-schemas/poleo_investigations.py)
- [examples/domain-schemas/scientific_papers.py](examples/domain-schemas/scientific_papers.py)
- [src/neo4j_agent_memory/cli/main.py](src/neo4j_agent_memory/cli/main.py)
- [src/neo4j_agent_memory/embeddings/__init__.py](src/neo4j_agent_memory/embeddings/__init__.py)
- [src/neo4j_agent_memory/extraction/__init__.py](src/neo4j_agent_memory/extraction/__init__.py)
- [src/neo4j_agent_memory/extraction/base.py](src/neo4j_agent_memory/extraction/base.py)
- [src/neo4j_agent_memory/extraction/gliner_extractor.py](src/neo4j_agent_memory/extraction/gliner_extractor.py)
- [src/neo4j_agent_memory/extraction/llm_extractor.py](src/neo4j_agent_memory/extraction/llm_extractor.py)
- [src/neo4j_agent_memory/extraction/pipeline.py](src/neo4j_agent_memory/extraction/pipeline.py)
- [src/neo4j_agent_memory/extraction/streaming.py](src/neo4j_agent_memory/extraction/streaming.py)
- [src/neo4j_agent_memory/observability/base.py](src/neo4j_agent_memory/observability/base.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_mcp_server_integration.py](tests/integration/test_mcp_server_integration.py)
- [tests/integration/test_poleo_integration.py](tests/integration/test_poleo_integration.py)
- [tests/unit/embeddings/test_bedrock.py](tests/unit/embeddings/test_bedrock.py)
- [tests/unit/mcp/test_mcp_cli.py](tests/unit/mcp/test_mcp_cli.py)
- [tests/unit/mcp/test_mcp_tools.py](tests/unit/mcp/test_mcp_tools.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)
- [tests/unit/test_entity_deduplication.py](tests/unit/test_entity_deduplication.py)

</details>



## Purpose and Scope

This document describes the multi-stage entity extraction pipeline that combines three complementary extraction techniques to achieve optimal accuracy while managing cost and latency. The pipeline uses a cascade architecture where spaCy provides fast baseline extraction, GLiNER adds zero-shot domain-specific extraction, and LLM fallback handles complex cases that earlier stages miss.

This page covers:
- The three-stage extraction architecture (spaCy → GLiNER → LLM)
- Merge strategies for combining results from multiple extractors
- Configuration options and pipeline customization
- Domain schemas for GLiNER
- Batch and streaming extraction modes
- Relationship extraction with GLiREL

For entity resolution and deduplication after extraction, see [Entity Resolution and Deduplication](#3.3.2). For background enrichment of extracted entities, see [Entity Enrichment and Geocoding](#3.3.3).

---

## Pipeline Architecture Overview

The extraction pipeline implements a three-stage cascade that balances speed, accuracy, and cost. Each stage has different characteristics and is optimized for specific use cases.

### Extraction Data Flow

```mermaid
graph TB
    Input["Input Text"]
    
    subgraph Stage1["Stage 1: spaCy NER"]
        SpacyExtractor["SpacyEntityExtractor"]
        SpacyModel["en_core_web_sm"]
        SpacyOutput["Fast extraction<br/>PERSON, ORG, GPE, DATE"]
        
        SpacyExtractor --> SpacyModel
        SpacyModel --> SpacyOutput
    end
    
    subgraph Stage2["Stage 2: GLiNER"]
        GLiNERExtractor["GLiNEREntityExtractor"]
        GLiNERModel["gliner_medium-v2.5"]
        DomainSchema["DomainSchema<br/>podcast, news, scientific, etc."]
        GLiNEROutput["Zero-shot extraction<br/>Custom types + descriptions"]
        
        GLiNERExtractor --> GLiNERModel
        GLiNERExtractor --> DomainSchema
        GLiNERModel --> GLiNEROutput
    end
    
    subgraph Stage3["Stage 3: LLM Fallback"]
        LLMExtractor["LLMEntityExtractor"]
        LLMModel["gpt-4o-mini"]
        LLMOutput["High accuracy<br/>Context-aware"]
        
        LLMExtractor --> LLMModel
        LLMModel --> LLMOutput
    end
    
    subgraph Merge["Merge Stage"]
        MergeStrategy["MergeStrategy<br/>confidence | union | intersection<br/>cascade | first_success"]
        FilterStopwords["is_valid_entity_name<br/>~200 excluded terms"]
        ValidateTypes["Validate Entity Types"]
        
        MergeStrategy --> FilterStopwords
        FilterStopwords --> ValidateTypes
    end
    
    Input --> Stage1
    SpacyOutput --> Stage2
    GLiNEROutput --> Stage3
    LLMOutput --> Merge
    ValidateTypes --> Output["ExtractionResult<br/>entities + relations"]
    
    FallbackEmpty["fallback_on_empty=True"]
    FallbackEmpty -.-> Stage2
    FallbackEmpty -.-> Stage3
```

**Sources:** [src/neo4j_agent_memory/extraction/pipeline.py:15-80](), [src/neo4j_agent_memory/extraction/base.py:233-264](), [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()

---

## Stage 1: spaCy Statistical NER

The first stage uses spaCy's pre-trained statistical models for fast, free entity extraction. This stage is optimized for common entity types and provides baseline coverage.

**Key Characteristics:**
- **Speed:** ~5ms per text segment
- **Cost:** Free (runs locally)
- **Types:** PERSON, ORG (organization), GPE (geopolitical entity), DATE, MONEY, etc.
- **Confidence:** Fixed confidence score (default 0.85)

**Implementation:**

The `SpacyEntityExtractor` class wraps spaCy's NLP pipeline. It is often the first component added to an `ExtractionPipeline` [src/neo4j_agent_memory/extraction/pipeline.py:35-42]().

| Component | Description |
|-----------|-------------|
| `SpacyEntityExtractor` | Main extractor implementation |
| `spacy_model` | Model selection (default: `en_core_web_sm`) |
| `spacy_confidence` | Default confidence score applied to all spaCy results |

**Entity Type Mapping:**

spaCy labels are mapped to the standard POLE+O types used by the library [src/neo4j_agent_memory/extraction/base.py:267-289]().

**Sources:** [src/neo4j_agent_memory/extraction/pipeline.py:35-42](), [src/neo4j_agent_memory/extraction/base.py:267-289]()

---

## Stage 2: GLiNER Zero-Shot NER

The second stage uses GLiNER2 (Generalist and Lightweight Named Entity Recognition), a transformer-based model that performs zero-shot extraction using entity type descriptions.

**Key Characteristics:**
- **Speed:** ~50ms per text segment
- **Cost:** Free (runs locally)
- **Types:** Arbitrary types with natural language descriptions via `DomainSchema` [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()
- **Confidence:** Per-entity confidence scores from the model

### GLiNER Component Architecture

```mermaid
graph LR
    Input["Text Input"]
    
    subgraph GLiNER_Entity_Space["GLiNEREntityExtractor"]
        LoadModel["DEFAULT_GLINER2_MODEL<br/>gliner_medium-v2.5"]
        LoadSchema["DomainSchema<br/>name, entity_types, relation_types"]
        RunInference["gliner.predict_entities"]
        ApplyThreshold["ExtractionResult<br/>confidence filter"]
    end
    
    Output["ExtractedEntity[]"]
    
    Input --> LoadModel
    LoadModel --> LoadSchema
    LoadSchema --> RunInference
    RunInference --> ApplyThreshold
    ApplyThreshold --> Output
```

**Configuration Options:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gliner_model` | `gliner-community/gliner_medium-v2.5` | Default GLiNER2 model [src/neo4j_agent_memory/extraction/gliner_extractor.py:57]() |
| `gliner_threshold` | `0.5` | Minimum confidence to include entity |
| `gliner_schema` | `None` | Domain schema name (e.g., "podcast", "medical") |

**Sources:** [src/neo4j_agent_memory/extraction/gliner_extractor.py:57-178](), [src/neo4j_agent_memory/extraction/gliner_extractor.py:66-79]()

---

## Stage 3: LLM Fallback Extraction

The third stage uses a Large Language Model for high-accuracy extraction when earlier stages are insufficient. This provides the best accuracy but has higher latency and cost.

**Key Characteristics:**
- **Speed:** ~500ms per text segment
- **Cost:** API costs (OpenAI/Anthropic)
- **Context-Aware:** Understands complex relationships and coreferences

**Implementation:**

The `LLMEntityExtractor` uses structured output from providers. It is configured via the `ExtractionConfig` [src/neo4j_agent_memory/cli/main.py:185-189]().

| Component | Description |
|-----------|-------------|
| `LLMEntityExtractor` | LLM-based extractor implementation |
| `llm_model` | Model selection (default: `gpt-4o-mini`) |

**Sources:** [src/neo4j_agent_memory/cli/main.py:185-189](), [tests/unit/test_cli.py:189-200]()

---

## Merge Strategies

When multiple extractors run on the same text, their results must be merged. The `ExtractionPipeline` supports several strategies to handle overlaps and contradictions.

**Strategy Comparison:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `confidence` | Keep highest confidence per entity | Default - best overall accuracy |
| `union` | Keep all unique entities from all stages | Maximum recall |
| `intersection` | Only entities found by multiple extractors | High precision |
| `cascade` | Use first extractor's results, fill gaps | Fast - stops at first success |
| `first_success` | Stop at first stage that returns results | Minimal processing |

**Implementation Details:**

- **Stopword Filtering:** The pipeline uses `is_valid_entity_name` to filter out ~200 common noise terms like "it", "the", "um", and generic nouns like "thing" [src/neo4j_agent_memory/extraction/base.py:10-221](), [src/neo4j_agent_memory/extraction/base.py:233-264]().
- **Validation:** Entities must meet `MIN_ENTITY_LENGTH` (2 characters) and not match `NUMERIC_PATTERN` or `INVALID_CHARS_PATTERN` [src/neo4j_agent_memory/extraction/base.py:223-231]().

**Sources:** [src/neo4j_agent_memory/extraction/base.py:10-264](), [src/neo4j_agent_memory/cli/main.py:113-144]()

---

## Building Custom Pipelines with ExtractorBuilder

The `ExtractorBuilder` provides a fluent API for constructing custom extraction pipelines without directly managing configuration objects [src/neo4j_agent_memory/cli/main.py:27]().

**Builder Methods:**

| Method | Description |
|--------|-------------|
| `with_spacy()` | Add spaCy stage |
| `with_gliner()` | Add GLiNER stage |
| `with_llm_fallback()` | Add LLM fallback stage |
| `with_merge_strategy()` | Set merge strategy (e.g., `confidence`) |
| `build()` | Construct the `ExtractionPipeline` |

**Sources:** [src/neo4j_agent_memory/cli/main.py:25-33](), [src/neo4j_agent_memory/cli/main.py:185-189]()

---

## Domain Schemas for GLiNER

GLiNER2 supports domain-specific schemas that improve extraction accuracy by providing natural language descriptions for entity types.

**Available Schemas [src/neo4j_agent_memory/extraction/gliner_extractor.py:82-178]():**

| Schema | Domain | Key Entity Types |
|--------|--------|------------------|
| `poleo` | Investigation | person, organization, location, event, object |
| `podcast` | Transcripts | person, company, product, concept, book, technology |
| `news` | Media | person, organization, location, event, date |
| `scientific` | Academic | author, institution, method, dataset, metric, tool |
| `medical` | Healthcare | disease, drug, symptom, procedure, body_part |

**Sources:** [src/neo4j_agent_memory/extraction/gliner_extractor.py:82-178]()

---

## Relationship Extraction

The pipeline supports relationship extraction, specifically through `ExtractedRelation` objects which link source and target entities with a specific type and confidence score [src/neo4j_agent_memory/extraction/base.py:303-315]().

### Relationship Data Model

```mermaid
classDiagram
    class ExtractionResult {
        +List~ExtractedEntity~ entities
        +List~ExtractedRelation~ relations
        +List~ExtractedPreference~ preferences
        +str source_text
    }
    class ExtractedRelation {
        +str source
        +str target
        +str relation_type
        +float confidence
        +dict attributes
    }
    ExtractionResult *-- ExtractedRelation
```

**Common POLE+O Relations:**
- `WORKS_AT`: Person → Organization
- `LOCATED_IN`: Organization/Person → Location
- `PARTICIPATED_IN`: Person → Event

**Sources:** [src/neo4j_agent_memory/extraction/base.py:303-315](), [tests/unit/test_cli.py:48-78](), [src/neo4j_agent_memory/cli/main.py:77-93]()

---

# Page: Entity Resolution and Deduplication

# Entity Resolution and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.test.yml](docker-compose.test.yml)
- [examples/entity_resolution.py](examples/entity_resolution.py)
- [src/neo4j_agent_memory/cli/main.py](src/neo4j_agent_memory/cli/main.py)
- [src/neo4j_agent_memory/extraction/__init__.py](src/neo4j_agent_memory/extraction/__init__.py)
- [src/neo4j_agent_memory/extraction/gliner_extractor.py](src/neo4j_agent_memory/extraction/gliner_extractor.py)
- [src/neo4j_agent_memory/extraction/pipeline.py](src/neo4j_agent_memory/extraction/pipeline.py)
- [src/neo4j_agent_memory/extraction/streaming.py](src/neo4j_agent_memory/extraction/streaming.py)
- [src/neo4j_agent_memory/graph/query_builder.py](src/neo4j_agent_memory/graph/query_builder.py)
- [src/neo4j_agent_memory/memory/long_term.py](src/neo4j_agent_memory/memory/long_term.py)
- [src/neo4j_agent_memory/observability/base.py](src/neo4j_agent_memory/observability/base.py)
- [tests/integration/test_long_term_memory.py](tests/integration/test_long_term_memory.py)
- [tests/integration/test_poleo_integration.py](tests/integration/test_poleo_integration.py)
- [tests/unit/mcp/test_mcp_cli.py](tests/unit/mcp/test_mcp_cli.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)
- [tests/unit/test_entity_deduplication.py](tests/unit/test_entity_deduplication.py)
- [tests/unit/test_glirel_extractor.py](tests/unit/test_glirel_extractor.py)
- [tests/unit/test_poleo_schema.py](tests/unit/test_poleo_schema.py)
- [tests/unit/test_query_builder.py](tests/unit/test_query_builder.py)

</details>



**Purpose**: This page documents the entity deduplication system that automatically detects and handles duplicate entities during ingestion. It covers the three-threshold strategy, configuration options, match types, and duplicate management workflows.

**Scope**: This page focuses on the deduplication logic that runs when entities are added to long-term memory. For information about the entity extraction pipeline that produces entities, see [Multi-Stage Extraction Pipeline](#3.3.1). For information about enriching entities with external data, see [Entity Enrichment and Geocoding](#3.3.3).

---

## Overview

The deduplication system prevents duplicate entities from cluttering the knowledge graph by identifying potential matches during entity ingestion. When adding an entity, the system compares it against existing entities using embedding similarity and optional fuzzy string matching. Based on configurable thresholds, entities are either:

1. **Auto-merged** (high similarity ≥ 0.95): The new name is added as an alias to the existing entity.
2. **Flagged for review** (medium similarity ≥ 0.85): A `SAME_AS` relationship is created for manual review.
3. **Created as new** (low similarity < 0.85): Treated as a distinct entity.

This approach balances automation with human oversight, automatically handling clear duplicates while flagging ambiguous cases.

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-62](), [src/neo4j_agent_memory/memory/long_term.py:65-83]()

---

## Deduplication Configuration

### DeduplicationConfig

The `DeduplicationConfig` dataclass in `src/neo4j_agent_memory/memory/long_term.py` controls all aspects of the deduplication process.

```python
@dataclass
class DeduplicationConfig:
    enabled: bool = True                    # Enable/disable deduplication
    auto_merge_threshold: float = 0.95     # Similarity for auto-merge
    flag_threshold: float = 0.85            # Similarity for flagging
    use_fuzzy_matching: bool = True        # Also check string similarity
    fuzzy_threshold: float = 0.9            # Fuzzy match threshold
    max_candidates: int = 10                # Max candidates to check
    match_same_type_only: bool = True      # Only match same entity type
```

**Key Configuration Options**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `enabled` | `True` | Master switch for deduplication |
| `auto_merge_threshold` | `0.95` | Minimum similarity (0-1) to automatically merge entities |
| `flag_threshold` | `0.85` | Minimum similarity to flag for review (must be ≤ `auto_merge_threshold`) |
| `use_fuzzy_matching` | `True` | Enable fuzzy string matching in addition to embeddings |
| `fuzzy_threshold` | `0.9` | Minimum fuzzy match ratio (0-1) |
| `max_candidates` | `10` | Maximum number of existing entities to compare against |
| `match_same_type_only` | `True` | Restrict matches to entities of the same type (e.g., PERSON vs PERSON) |

The configuration is validated on initialization in `__post_init__` to ensure `auto_merge_threshold >= flag_threshold` and all values are in valid ranges [0, 1].

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-62]()

---

## The Three-Threshold Strategy

### Threshold Behavior

The system utilizes a tiered logic based on the calculated similarity score.

"Threshold Decision Logic"
```mermaid
graph TB
    NewEntity["New Entity<br/>(name, type, embedding)"]
    Search["Vector Similarity Search<br/>max_candidates=10"]
    CheckType{"match_same_type_only?"}
    FilterType["Filter to same type"]
    CalcSim["Calculate Similarity<br/>(embedding + fuzzy)"]
    
    ThresholdCheck{"Similarity Score"}
    AutoMerge["Auto-Merge<br/>(≥ 0.95)"]
    Flag["Flag for Review<br/>(0.85-0.95)"]
    CreateNew["Create New Entity<br/>(< 0.85)"]
    
    AddAlias["Add name as alias<br/>to existing entity"]
    CreateSameAs["CREATE SAME_AS<br/>relationship"]
    CreateEntity["CREATE Entity node"]
    
    ReturnExisting["Return existing entity"]
    ReturnNew["Return new entity"]
    
    NewEntity --> Search
    Search --> CheckType
    CheckType -->|Yes| FilterType
    CheckType -->|No| CalcSim
    FilterType --> CalcSim
    CalcSim --> ThresholdCheck
    
    ThresholdCheck -->|"≥ 0.95"| AutoMerge
    ThresholdCheck -->|"0.85-0.95"| Flag
    ThresholdCheck -->|"< 0.85"| CreateNew
    
    AutoMerge --> AddAlias
    AddAlias --> ReturnExisting
    
    Flag --> CreateEntity
    CreateEntity --> CreateSameAs
    CreateSameAs --> ReturnNew
    
    CreateNew --> CreateEntity
    CreateEntity --> ReturnNew
```

1. **Auto-Merge (≥ 0.95)**: 
   - High confidence that entities are the same.
   - New name added as alias to existing entity.
   - Existing entity returned; no new node created.

2. **Flag for Review (0.85-0.95)**:
   - Moderate confidence of duplication.
   - New entity created.
   - `SAME_AS` relationship with `status="pending"` created.

3. **Create New (< 0.85)**:
   - Low confidence, likely distinct entities.
   - New entity created without flagging.

Sources: [src/neo4j_agent_memory/memory/long_term.py:42-49](), [src/neo4j_agent_memory/memory/long_term.py:65-83]()

---

## Match Types

The deduplication system uses two complementary matching strategies to identify duplicates:

### Embedding Similarity
Uses vector embeddings to measure semantic similarity between entity names. This is the primary matching strategy.
**Implementation**: Vector similarity search via Neo4j vector indexes using cosine distance.

### Fuzzy String Matching
Uses string similarity to catch simple typos and variations that embeddings might miss. Examples: "Airbnb" vs "AirBnB".
**Configuration**: Controlled by `use_fuzzy_matching` and `fuzzy_threshold` in `DeduplicationConfig`.

### Combined Scoring
When both strategies are enabled, the system uses the maximum score from either method:
`final_score = max(embedding_similarity, fuzzy_score)`

Sources: [src/neo4j_agent_memory/memory/long_term.py:45-48](), [src/neo4j_agent_memory/memory/long_term.py:74-82]()

---

## The Deduplication Flow

### Entity Addition with Deduplication

"Natural Language to Code Mapping: Entity Ingestion"
```mermaid
graph TB
    AddEntity["LongTermMemory.add_entity()"]
    CheckConfig{"deduplication.enabled?"}
    GenEmbed["Embedder.embed(name)"]
    
    CheckDupes["LongTermMemory._check_for_duplicates()"]
    VectorSearch["CALL db.index.vector.queryNodes"]
    TypeFilter{"match_same_type_only?"}
    
    FindBest["Select highest scoring candidate"]
    DecisionThreshold{"DeduplicationResult.action"}
    
    AutoMergeAction["action = 'merged'"]
    FlagAction["action = 'flagged'"]
    NoneAction["action = 'none'"]
    
    AddAlias["_add_alias_to_entity()"]
    CreateNode["build_create_entity_query()"]
    CreateSameAsRel["CREATE SAME_AS"]
    
    AddEntity --> CheckConfig
    CheckConfig -->|Yes| GenEmbed
    GenEmbed --> CheckDupes
    
    CheckDupes --> VectorSearch
    VectorSearch --> TypeFilter
    TypeFilter --> FindBest
    
    FindBest --> DecisionThreshold
    DecisionThreshold -->|"≥ auto_merge"| AutoMergeAction
    DecisionThreshold -->|"≥ flag"| FlagAction
    DecisionThreshold -->|"< flag"| NoneAction
    
    AutoMergeAction --> AddAlias
    FlagAction --> CreateNode
    NoneAction --> CreateNode
    CreateNode -->|flagged| CreateSameAsRel
```

### Code Entity Mapping

| Natural Language Concept | Code Entity | Location |
|-------------------------|-------------|----------|
| Deduplication Configuration | `DeduplicationConfig` | [src/neo4j_agent_memory/memory/long_term.py:23-62]() |
| Deduplication Result | `DeduplicationResult` | [src/neo4j_agent_memory/memory/long_term.py:65-83]() |
| Duplicate Candidate | `DuplicateCandidate` | [src/neo4j_agent_memory/memory/long_term.py:86-106]() |
| Add Entity with Dedup | `LongTermMemory.add_entity()` | [src/neo4j_agent_memory/memory/long_term.py:15-16]() |
| Query Construction | `build_create_entity_query` | [src/neo4j_agent_memory/graph/query_builder.py:207-231]() |

Sources: [src/neo4j_agent_memory/memory/long_term.py:23-106](), [src/neo4j_agent_memory/graph/query_builder.py:207-231]()

---

## SAME_AS Relationships

When entities are flagged for review, a `SAME_AS` relationship is created to track the potential duplicate.

### Relationship Schema

```cypher
(Entity {id: "uuid-1", name: "John Smith"})
-[:SAME_AS {
    confidence: 0.88,           // Similarity score
    match_type: "embedding",    // "embedding" | "fuzzy" | "both"
    status: "pending",          // "pending" | "confirmed" | "rejected"
    created_at: datetime()
}]->
(Entity {id: "uuid-2", name: "J. Smith"})
```

### Status Values

| Status | Meaning |
|--------|---------|
| `pending` | Initial state after flagging, awaiting manual review |
| `confirmed` | Human verified as duplicate; candidate for merging |
| `rejected` | Human verified as distinct |

Sources: [src/neo4j_agent_memory/memory/long_term.py:96-105]()

---

## Managing Duplicates

### Statistics and Monitoring

The `DeduplicationStats` dataclass provides aggregate statistics about the deduplication system.

| Field | Type | Description |
|-------|------|-------------|
| `total_entities` | `int` | Total number of entity nodes |
| `merged_entities` | `int` | Number of entities that were auto-merged |
| `same_as_relationships` | `int` | Total count of `SAME_AS` relationships |
| `pending_reviews` | `int` | Count of `SAME_AS` relationships with `status="pending"` |

Sources: [src/neo4j_agent_memory/memory/long_term.py:109-123]()

---

## Best Practices

1. **Threshold Tuning**: Start with default thresholds (0.95/0.85) and adjust based on the merge rate observed in `DeduplicationStats`.
2. **Entity Type Strategy**: Keep `match_same_type_only=True` (default) to prevent semantic collisions (e.g., "Apple" the company vs "Apple" the fruit).
3. **PascalCase Normalization**: The system automatically converts entity labels to PascalCase via `to_pascal_case` in the query builder to maintain Neo4j naming conventions.

Sources: [src/neo4j_agent_memory/graph/query_builder.py:76-104](), [src/neo4j_agent_memory/memory/long_term.py:48-48]()

---

# Page: Entity Enrichment and Geocoding

# Entity Enrichment and Geocoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/enrichment_example.py](examples/enrichment_example.py)
- [examples/google_cloud_integration/adk_memory_service.py](examples/google_cloud_integration/adk_memory_service.py)
- [examples/langchain_agent.py](examples/langchain_agent.py)
- [src/neo4j_agent_memory/enrichment/background.py](src/neo4j_agent_memory/enrichment/background.py)
- [src/neo4j_agent_memory/enrichment/factory.py](src/neo4j_agent_memory/enrichment/factory.py)
- [tests/examples/test_enrichment_example.py](tests/examples/test_enrichment_example.py)
- [tests/integration/test_location_queries.py](tests/integration/test_location_queries.py)

</details>



This document covers the background enrichment and geocoding subsystems that augment entities with external data after extraction. Entity enrichment adds descriptions, images, and external links from Wikipedia/Diffbot, while geocoding adds latitude/longitude coordinates to location entities for spatial queries.

**Scope**: This page focuses on post-extraction entity augmentation. For entity extraction itself, see [Multi-Stage Extraction Pipeline](3.3.1). For entity deduplication, see [Entity Resolution and Deduplication](3.3.2).

## Overview

The enrichment and geocoding systems run asynchronously after entity creation to avoid blocking the extraction pipeline. Both systems use rate-limited API calls and maintain their own queues to respect external service terms of service.

**Key Features**:
- Non-blocking background enrichment using `BackgroundEnrichmentService` [src/neo4j_agent_memory/enrichment/background.py:28-47]().
- Multiple provider support (Wikipedia/Wikidata, Diffbot) via `EnrichmentProvider` interface [src/neo4j_agent_memory/enrichment/base.py:16-20]().
- Configurable rate limiting and caching via `CachedEnrichmentProvider` [src/neo4j_agent_memory/enrichment/factory.py:126-145]().
- Automatic retry with exponential backoff [src/neo4j_agent_memory/enrichment/background.py:214-230]().
- Entity type filtering and confidence-based eligibility [src/neo4j_agent_memory/enrichment/background.py:147-165]().

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:28-47](), [src/neo4j_agent_memory/enrichment/factory.py:126-145](), [src/neo4j_agent_memory/enrichment/base.py:16-20]()

## Enrichment Architecture

### Component Diagram

The following diagram bridges the "Natural Language Space" (Entity names/types) to the "Code Entity Space" (Classes and Methods).

```mermaid
graph TB
    subgraph "Entity Creation Flow"
        AddEntity["LongTermMemory.add_entity()"]
        StoreEntity["Neo4jClient.execute_query()"]
        EnqueueCheck{"enrich=True?<br/>BackgroundEnrichmentService.is_running?"}
    end
    
    subgraph "BackgroundEnrichmentService"
        Queue["asyncio.PriorityQueue<br/>EnrichmentTask"]
        Worker["_worker_loop()"]
        RateLimiter["_process_task() + await sleep()"]
    end
    
    subgraph "Enrichment Providers"
        WikimediaProvider["WikimediaProvider"]
        DiffbotProvider["DiffbotProvider"]
        CachedProvider["CachedEnrichmentProvider"]
    end
    
    subgraph "Neo4j Storage"
        EntityNode["(:Entity)"]
        EnrichedProps["enriched_description<br/>wikipedia_url<br/>wikidata_id<br/>image_url<br/>enriched_at"]
    end
    
    AddEntity --> StoreEntity
    StoreEntity --> EnqueueCheck
    EnqueueCheck -->|Yes| Queue
    
    Queue --> Worker
    Worker --> CachedProvider
    CachedProvider --> WikimediaProvider
    CachedProvider --> DiffbotProvider
    
    WikimediaProvider --> EntityNode
    DiffbotProvider --> EntityNode
    
    EntityNode --> EnrichedProps
```

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:193-212](), [src/neo4j_agent_memory/enrichment/factory.py:126-145](), [src/neo4j_agent_memory/enrichment/background.py:83-85]()

### Background Service Lifecycle

The `BackgroundEnrichmentService` is managed as part of the `MemoryClient` lifecycle. It maintains an internal `asyncio.PriorityQueue` to ensure important entities are enriched first [src/neo4j_agent_memory/enrichment/background.py:83-85]().

```mermaid
sequenceDiagram
    participant Client as MemoryClient
    participant Service as BackgroundEnrichmentService
    participant Queue as asyncio.PriorityQueue
    participant Worker as _worker_loop
    participant Provider as EnrichmentProvider
    
    Client->>Service: start()
    Service->>Worker: asyncio.create_task()
    
    Note over Client,Worker: Service is now processing
    
    Client->>Service: enqueue(entity_id, name, type)
    Service->>Queue: put((-priority, EnrichmentTask))
    
    Worker->>Queue: get()
    Worker->>Service: _process_task(task)
    Service->>Provider: enrich(name, type)
    Provider-->>Service: EnrichmentResult
    Service->>Client: Update Neo4j properties
    
    Client->>Service: stop()
    Service->>Worker: cancel()
```

**Sources**: [src/neo4j_agent_memory/enrichment/background.py:90-121](), [src/neo4j_agent_memory/enrichment/background.py:123-191](), [src/neo4j_agent_memory/enrichment/background.py:193-212]()

### Enrichment Providers

#### WikimediaProvider
The `WikimediaProvider` is the primary free provider. It performs a multi-step enrichment:
1. Searches Wikipedia for the entity name [examples/enrichment_example.py:83-84]().
2. Retrieves the page summary and canonical URL [examples/enrichment_example.py:89-93]().
3. Attempts to resolve the Wikidata ID and associated images [examples/enrichment_example.py:94-97]().

**Sources**: [examples/enrichment_example.py:70-101](), [src/neo4j_agent_memory/enrichment/factory.py:28-51]()

#### DiffbotProvider
The `DiffbotProvider` utilizes the Diffbot Knowledge Graph. It requires an API key and provides more structured metadata, including importance scores and related entities [examples/enrichment_example.py:156-184]().

**Sources**: [examples/enrichment_example.py:156-184](), [src/neo4j_agent_memory/enrichment/factory.py:54-80]()

## Geocoding System

Geocoding transforms location names into spatial coordinates. In `neo4j-agent-memory`, geocoding is typically performed during the `add_entity` call for `LOCATION` types [tests/integration/test_location_queries.py:16-40]().

### Geocoding Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'London' (LOCATION)"]
    end

    subgraph "Code Entity Space"
        LTM["LongTermMemory.add_entity()"]
        Client["MemoryClient.get_locations()"]
    end

    subgraph "External Services"
        Nominatim["Nominatim API"]
        Google["Google Maps API"]
    end

    subgraph "Neo4j Spatial"
        Point["point({latitude: ..., longitude: ...})"]
        Index["Point Index"]
    end

    Input --> LTM
    LTM --> Nominatim
    LTM --> Google
    Nominatim --> Point
    Google --> Point
    Point --> Index
    Client --> Index
```

**Sources**: [tests/integration/test_location_queries.py:16-40](), [tests/integration/test_location_queries.py:122-138](), [tests/integration/test_location_queries.py:42-45]()

### Spatial Queries
Once geocoded, entities can be queried using spatial filters. The `MemoryClient.get_locations` method supports filtering by `has_coordinates` and `session_id` [tests/integration/test_location_queries.py:89-121]().

**Example Geocoding Integration**:
```python
# From tests/integration/test_location_queries.py:123-130
london, _ = await clean_memory_client.long_term.add_entity(
    name="London",
    entity_type=EntityType.LOCATION,
    subtype="CITY",
    coordinates=(51.5074, -0.1278),
    resolve=False,
    generate_embedding=False,
)
```

**Sources**: [tests/integration/test_location_queries.py:123-130](), [tests/integration/test_location_queries.py:152-160]()

## Configuration and Rate Limiting

### Enrichment Configuration
Enrichment is configured via `EnrichmentConfig` and `EnrichmentProvider` constants [tests/examples/test_enrichment_example.py:33-36]().

| Setting | Default | Purpose |
|---------|---------|---------|
| `rate_limit` | 0.5s | Minimum delay between requests to avoid API bans [src/neo4j_agent_memory/enrichment/factory.py:31](). |
| `ttl_hours` | 168 (1 wk) | Cache duration for `CachedEnrichmentProvider` [src/neo4j_agent_memory/enrichment/factory.py:144](). |
| `max_retries` | 3 | Number of attempts for transient errors [src/neo4j_agent_memory/enrichment/background.py:55](). |
| `min_confidence` | 0.7 | Only enrich entities with high extraction confidence [src/neo4j_agent_memory/enrichment/background.py:57](). |

**Sources**: [src/neo4j_agent_memory/enrichment/factory.py:31-51](), [src/neo4j_agent_memory/enrichment/background.py:49-60]()

### Caching and Composites
The system provides a `CompositeEnrichmentProvider` which allows for fallback logic (e.g., try Diffbot, then Wikipedia) [examples/enrichment_example.py:199-204]().

```python
# From examples/enrichment_example.py:209-212
base_provider = WikimediaProvider()
cached_provider = CachedEnrichmentProvider(
    base_provider,
    ttl_hours=24,
)
```

**Sources**: [examples/enrichment_example.py:207-212](), [src/neo4j_agent_memory/enrichment/factory.py:126-137]()

## Enrichment Status Handling

The `EnrichmentResult` object tracks the outcome of an enrichment attempt [src/neo4j_agent_memory/enrichment/base.py:18]().

| Status | Code Symbol | Meaning |
|--------|-------------|---------|
| Success | `EnrichmentStatus.SUCCESS` | Data retrieved and stored [examples/enrichment_example.py:86](). |
| Not Found | `EnrichmentStatus.NOT_FOUND` | No matching entry in external service [src/neo4j_agent_memory/enrichment/factory.py:201](). |
| Skipped | `EnrichmentStatus.SKIPPED` | Entity type not supported by provider [examples/enrichment_example.py:135](). |
| Error | `EnrichmentStatus.ERROR` | Network or API failure [examples/enrichment_example.py:100](). |

**Sources**: [examples/enrichment_example.py:84-101](), [src/neo4j_agent_memory/enrichment/factory.py:201-210](), [examples/enrichment_example.py:133-135]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/nav.adoc](docs/modules/ROOT/nav.adoc)
- [docs/modules/ROOT/pages/faq.adoc](docs/modules/ROOT/pages/faq.adoc)
- [docs/modules/ROOT/pages/getting-started.adoc](docs/modules/ROOT/pages/getting-started.adoc)
- [docs/modules/ROOT/pages/how-to/index.adoc](docs/modules/ROOT/pages/how-to/index.adoc)
- [docs/modules/ROOT/pages/how-to/multi-tenancy.adoc](docs/modules/ROOT/pages/how-to/multi-tenancy.adoc)
- [docs/modules/ROOT/pages/reference/configuration.adoc](docs/modules/ROOT/pages/reference/configuration.adoc)
- [src/neo4j_agent_memory/config/settings.py](src/neo4j_agent_memory/config/settings.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



This page documents the configuration system for the `neo4j-agent-memory` library. It covers the `MemorySettings` class, all configuration sub-classes, provider selection, and methods for configuring the library through code or environment variables.

For information about using the configured `MemoryClient`, see [MemoryClient Interface](). For details on specific extraction pipeline configuration, see [Multi-Stage Extraction Pipeline]().

---

## Overview

The configuration system is built on **Pydantic Settings** and provides a hierarchical structure for configuring all aspects of the memory system. Configuration can be provided through:

1.  **Direct instantiation** - Creating config objects in Python code.
2.  **Environment variables** - Using the `NAM_` prefix with nested keys.
3.  **`.env` files** - Automatically loaded by Pydantic Settings.
4.  **Dictionary conversion** - Using `MemorySettings.from_dict()`.

All configuration is validated at runtime using Pydantic's validation system, ensuring type safety and providing helpful error messages for invalid values. Starting in version 0.3, the system supports a pluggable provider protocol for LLMs and Embeddings, allowing for string shorthands or direct provider instance injection [docs/modules/ROOT/pages/reference/configuration.adoc:40-71]().

**Sources:** [src/neo4j_agent_memory/config/settings.py:1-406](), [docs/modules/ROOT/pages/reference/configuration.adoc:11-38]()

---

## Configuration Architecture

The following diagram shows the hierarchical structure of configuration classes and their relationships:

### Configuration Entity Space
```mermaid
graph TB
    MemorySettings["MemorySettings<br/>(BaseSettings)"]
    
    Neo4jConfig["Neo4jConfig<br/>Connection settings"]
    EmbeddingConfig["EmbeddingConfig<br/>Provider + model"]
    LLMConfig["LLMConfig<br/>Provider + model"]
    SchemaConfig["SchemaConfig<br/>Entity types"]
    ExtractionConfig["ExtractionConfig<br/>Pipeline stages"]
    ResolutionConfig["ResolutionConfig<br/>Deduplication"]
    MemoryConfig["MemoryConfig<br/>Behavior settings"]
    SearchConfig["SearchConfig<br/>Query settings"]
    GeocodingConfig["GeocodingConfig<br/>Location services"]
    EnrichmentConfig["EnrichmentConfig<br/>Background enrichment"]
    
    MemorySettings --> Neo4jConfig
    MemorySettings --> EmbeddingConfig
    MemorySettings --> LLMConfig
    MemorySettings --> SchemaConfig
    MemorySettings --> ExtractionConfig
    MemorySettings --> ResolutionConfig
    MemorySettings --> MemoryConfig
    MemorySettings --> SearchConfig
    MemorySettings --> GeocodingConfig
    MemorySettings --> EnrichmentConfig
    
    EmbeddingProvider["EmbeddingProvider<br/>OPENAI | ANTHROPIC | VERTEX_AI<br/>BEDROCK | SENTENCE_TRANSFORMERS"]
    LLMProvider["LLMProvider<br/>OPENAI | ANTHROPIC | CUSTOM"]
    ExtractorType["ExtractorType<br/>LLM | GLINER<br/>SPACY | PIPELINE"]
    ResolverStrategy["ResolverStrategy<br/>EXACT | FUZZY<br/>SEMANTIC | COMPOSITE"]
    GeocodingProvider["GeocodingProvider<br/>NOMINATIM | GOOGLE"]
    
    EmbeddingConfig -.uses.-> EmbeddingProvider
    LLMConfig -.uses.-> LLMProvider
    ExtractionConfig -.uses.-> ExtractorType
    ResolutionConfig -.uses.-> ResolverStrategy
    GeocodingConfig -.uses.-> GeocodingProvider
```

**Sources:** [src/neo4j_agent_memory/config/settings.py:18-71](), [src/neo4j_agent_memory/config/settings.py:368-406]()

---

## MemorySettings

The `MemorySettings` class is the root configuration object that aggregates all sub-configurations. It extends `pydantic_settings.BaseSettings` to support environment variable loading.

### Class Definition

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `neo4j` | `Neo4jConfig` | Required | Neo4j connection settings [src/neo4j_agent_memory/config/settings.py:372]() |
| `embedding` | `EmbeddingConfig \| str \| Any` | `OPENAI` | Embedding configuration or provider string [src/neo4j_agent_memory/config/settings.py:373]() |
| `llm` | `LLMConfig \| str \| Any \| None` | `OPENAI` | LLM configuration or provider string [src/neo4j_agent_memory/config/settings.py:374]() |
| `schema_config` | `SchemaConfig` | `POLEO` | Entity schema configuration [src/neo4j_agent_memory/config/settings.py:375]() |
| `extraction` | `ExtractionConfig` | `PIPELINE` | Extraction pipeline settings [src/neo4j_agent_memory/config/settings.py:376]() |
| `resolution` | `ResolutionConfig` | `COMPOSITE` | Entity resolution settings [src/neo4j_agent_memory/config/settings.py:377]() |
| `memory` | `MemoryConfig` | Defaults | Memory behavior settings [src/neo4j_agent_memory/config/settings.py:378]() |
| `search` | `SearchConfig` | Defaults | Search configuration [src/neo4j_agent_memory/config/settings.py:379]() |
| `geocoding` | `GeocodingConfig` | Defaults | Geocoding configuration [src/neo4j_agent_memory/config/settings.py:380]() |

### Environment Variable Configuration

The `MemorySettings` class is configured with the following Pydantic settings:

- **Environment prefix:** `NAM_` (Neo4j Agent Memory) [src/neo4j_agent_memory/config/settings.py:369]()
- **Nested delimiter:** `__` (double underscore) [src/neo4j_agent_memory/config/settings.py:369]()
- **Env file:** `.env` (automatically loaded) [src/neo4j_agent_memory/config/settings.py:11]()

**Example environment variable naming:**

```bash
# Top-level config: NAM_{field}
NAM_NEO4J__URI=bolt://localhost:7687

# Nested config: NAM_{parent}__{child}
NAM_EMBEDDING__PROVIDER=openai
NAM_EMBEDDING__MODEL=text-embedding-3-small

# Deeply nested: NAM_{parent}__{child}__{subchild}
NAM_EXTRACTION__ENABLE_SPACY=true
```

**Sources:** [src/neo4j_agent_memory/config/settings.py:368-406](), [docs/modules/ROOT/pages/reference/configuration.adoc:97-107]()

---

## Neo4j Configuration

The `Neo4jConfig` class configures the connection to the Neo4j database.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `uri` | `str` | `"bolt://localhost:7687"` | Neo4j connection URI [src/neo4j_agent_memory/config/settings.py:79]() |
| `username` | `str` | `"neo4j"` | Neo4j username [src/neo4j_agent_memory/config/settings.py:80]() |
| `password` | `SecretStr` | Required | Neo4j password [src/neo4j_agent_memory/config/settings.py:81]() |
| `database` | `str` | `"neo4j"` | Database name [src/neo4j_agent_memory/config/settings.py:82]() |
| `max_connection_pool_size` | `int` | `50` | Maximum concurrent connections [src/neo4j_agent_memory/config/settings.py:83]() |
| `max_connection_lifetime` | `int` | `300` | Lifetime of pooled connection in seconds [src/neo4j_agent_memory/config/settings.py:92]() |
| `keep_alive` | `bool` | `True` | Enable TCP keep-alive [src/neo4j_agent_memory/config/settings.py:105]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:74-109](), [tests/unit/test_config.py:24-32]()

---

## Embedding Configuration

The `EmbeddingConfig` class configures the embedding provider used for semantic search and similarity calculations.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `EmbeddingProvider` | `OPENAI` | Provider: `OPENAI`, `ANTHROPIC`, `SENTENCE_TRANSFORMERS`, `VERTEX_AI`, `BEDROCK` [src/neo4j_agent_memory/config/settings.py:116]() |
| `model` | `str` | `"text-embedding-3-small"` | Model name [src/neo4j_agent_memory/config/settings.py:119]() |
| `dimensions` | `int` | `1536` | Embedding vector dimensions [src/neo4j_agent_memory/config/settings.py:120]() |
| `api_key` | `SecretStr \| None` | `None` | API key [src/neo4j_agent_memory/config/settings.py:121]() |
| `device` | `str` | `"cpu"` | Device for local models (cpu/cuda) [src/neo4j_agent_memory/config/settings.py:124]() |
| `aws_region` | `str \| None` | `None` | AWS region for Bedrock [src/neo4j_agent_memory/config/settings.py:133]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:111-135](), [docs/modules/ROOT/pages/reference/configuration.adoc:189-247]()

---

## LLM Configuration

The `LLMConfig` class configures the LLM provider used for entity extraction.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `LLMProvider` | `OPENAI` | Provider: `OPENAI`, `ANTHROPIC`, `CUSTOM` [src/neo4j_agent_memory/config/settings.py:148]() |
| `model` | `str` | `"gpt-4o-mini"` | Model name [src/neo4j_agent_memory/config/settings.py:149]() |
| `temperature` | `float` | `0.0` | Sampling temperature [src/neo4j_agent_memory/config/settings.py:151]() |
| `max_tokens` | `int` | `4096` | Maximum tokens per request [src/neo4j_agent_memory/config/settings.py:152]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:137-154]()

---

## Schema Configuration

The `SchemaConfig` class defines the entity type schema for the knowledge graph.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model` | `SchemaModel` | `POLEO` | Schema model: `POLEO`, `LEGACY`, `CUSTOM` [src/neo4j_agent_memory/config/settings.py:164]() |
| `entity_types` | `list[str] \| None` | `None` | Custom entity types [src/neo4j_agent_memory/config/settings.py:165]() |
| `enable_subtypes` | `bool` | `True` | Support entity subtypes (e.g., `OBJECT:VEHICLE`) [src/neo4j_agent_memory/config/settings.py:168]() |
| `strict_types` | `bool` | `False` | Reject unknown entity types [src/neo4j_agent_memory/config/settings.py:169]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:155-173]()

---

## Extraction Configuration

The `ExtractionConfig` class controls the multi-stage entity extraction pipeline.

### Pipeline Flow

```mermaid
graph TB
    Input["Input Text"]
    
    ExtractorType{{"ExtractionConfig<br/>extractor_type"}}
    
    SpaCyStage["Stage 1: spaCy NER<br/>enable_spacy=true"]
    GLiNERStage["Stage 2: GLiNER<br/>enable_gliner=true"]
    LLMStage["Stage 3: LLM Fallback<br/>enable_llm_fallback=true"]
    
    MergeStrategy{{"Merge Strategy<br/>CONFIDENCE | UNION"}}
    
    Output["Extracted Entities"]
    
    Input --> ExtractorType
    ExtractorType -->|PIPELINE| SpaCyStage
    SpaCyStage -->|fallback_on_empty| GLiNERStage
    GLiNERStage -->|fallback_on_empty| LLMStage
    
    SpaCyStage --> MergeStrategy
    GLiNERStage --> MergeStrategy
    LLMStage --> MergeStrategy
    
    MergeStrategy --> Output
```

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `extractor_type` | `ExtractorType` | `PIPELINE` | `LLM`, `GLINER`, `SPACY`, `PIPELINE`, `NONE` [src/neo4j_agent_memory/config/settings.py:188]() |
| `enable_spacy` | `bool` | `True` | Enable spaCy in pipeline [src/neo4j_agent_memory/config/settings.py:192]() |
| `enable_gliner` | `bool` | `True` | Enable GLiNER in pipeline [src/neo4j_agent_memory/config/settings.py:193]() |
| `enable_llm_fallback` | `bool` | `True` | Enable LLM fallback [src/neo4j_agent_memory/config/settings.py:194]() |
| `merge_strategy` | `MergeStrategy` | `CONFIDENCE` | `UNION`, `INTERSECTION`, `CONFIDENCE`, `CASCADE` [src/neo4j_agent_memory/config/settings.py:195]() |
| `gliner_model` | `str` | `"gliner-community/gliner_medium-v2.5"` | GLiNER model name [src/neo4j_agent_memory/config/settings.py:202]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:175-224](), [tests/unit/test_config.py:75-87]()

---

## Resolution Configuration

The `ResolutionConfig` class controls entity resolution and deduplication strategies.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `strategy` | `ResolverStrategy` | `COMPOSITE` | Resolution strategy: `EXACT`, `FUZZY`, `SEMANTIC`, `COMPOSITE` [src/neo4j_agent_memory/config/settings.py:234]() |
| `fuzzy_threshold` | `float` | `0.85` | Fuzzy matching threshold [src/neo4j_agent_memory/config/settings.py:237]() |
| `semantic_threshold` | `float` | `0.8` | Semantic similarity threshold [src/neo4j_agent_memory/config/settings.py:238]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:226-243](), [tests/unit/test_config.py:103-110]()

---

## Geocoding Configuration

The `GeocodingConfig` class enables automatic geocoding of `LOCATION` entities.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | `bool` | `False` | Enable geocoding [src/neo4j_agent_memory/config/settings.py:281]() |
| `provider` | `GeocodingProvider` | `NOMINATIM` | Provider: `NOMINATIM`, `GOOGLE` [src/neo4j_agent_memory/config/settings.py:282]() |
| `api_key` | `SecretStr \| None` | `None` | API key (required for Google) [src/neo4j_agent_memory/config/settings.py:285]() |
| `rate_limit_per_second` | `float` | `1.0` | Rate limit (Nominatim requires ≤1) [src/neo4j_agent_memory/config/settings.py:287]() |

**Sources:** [src/neo4j_agent_memory/config/settings.py:276-291](), [tests/unit/test_config.py:125-135]()

---

## Data Flow: Config to Service

The following diagram maps configuration entities to the internal code services they initialize.

### Code Entity Space
```mermaid
graph LR
    subgraph "Configuration Space"
        MS["MemorySettings"]
        NC["Neo4jConfig"]
        EC["EmbeddingConfig"]
        EXC["ExtractionConfig"]
    end

    subgraph "Service Space"
        MC["MemoryClient"]
        NJC["Neo4jClient"]
        EMB["Embedder"]
        EXT["EntityExtractor"]
    end

    MS -->|initializes| MC
    NC -->|configures| NJC
    EC -->|configures| EMB
    EXC -->|configures| EXT
    
    MC --> NJC
    MC --> EMB
    MC --> EXT
```

**Sources:** [src/neo4j_agent_memory/__init__.py:223-327]()

---

## Complete Configuration Example

### Using Python Code
```python
from neo4j_agent_memory import MemorySettings, Neo4jConfig
from pydantic import SecretStr

settings = MemorySettings(
    neo4j=Neo4jConfig(
        uri="bolt://localhost:7687",
        username="neo4j",
        password=SecretStr("password")
    ),
    embedding="openai/text-embedding-3-small",
    extraction={"extractor_type": "pipeline", "enable_spacy": True}
)
```

### Using Environment Variables
```bash
NAM_NEO4J__URI=bolt://localhost:7687
NAM_NEO4J__PASSWORD=password
NAM_EMBEDDING__PROVIDER=openai
NAM_EXTRACTION__EXTRACTOR_TYPE=pipeline
```

**Sources:** [docs/modules/ROOT/pages/reference/configuration.adoc:50-55](), [tests/unit/test_config.py:164-194]()

---

# Page: Database Schema and Queries

# Database Schema and Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/reference/schema-objects.adoc](docs/modules/ROOT/pages/reference/schema-objects.adoc)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/vercel.json](docs/vercel.json)
- [examples/existing-graph/adopt.py](examples/existing-graph/adopt.py)
- [examples/existing-graph/memory_io.py](examples/existing-graph/memory_io.py)
- [examples/existing-graph/run.sh](examples/existing-graph/run.sh)
- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)
- [src/neo4j_agent_memory/schema/models.py](src/neo4j_agent_memory/schema/models.py)
- [src/neo4j_agent_memory/schema/persistence.py](src/neo4j_agent_memory/schema/persistence.py)
- [tests/integration/test_consolidation.py](tests/integration/test_consolidation.py)
- [tests/integration/test_eval_harness.py](tests/integration/test_eval_harness.py)
- [tests/integration/test_extraction_mode.py](tests/integration/test_extraction_mode.py)
- [tests/integration/test_multi_tenant_scoping.py](tests/integration/test_multi_tenant_scoping.py)
- [tests/integration/test_queries_neo4j.py](tests/integration/test_queries_neo4j.py)
- [tests/integration/test_users_and_preferences.py](tests/integration/test_users_and_preferences.py)
- [tests/unit/test_queries.py](tests/unit/test_queries.py)

</details>



This document describes the Neo4j graph database schema used by the `neo4j-agent-memory` library, including node types, relationships, properties, indexes, constraints, and Cypher query patterns. It covers how the schema is created, managed, and queried through the codebase.

For information about how to configure the Neo4j connection, see [Configuration System](#3.4). For details on how the three memory types (short-term, long-term, reasoning) use this schema, see [Three-Layer Memory Architecture](#3.1).

## Schema Overview

The Neo4j database schema implements the three-layer memory architecture through distinct node types and relationships. All schema operations are managed through key classes:

- `SchemaManager` in [docs/modules/ROOT/pages/reference/schema-objects.adoc:10-12]() - creates and manages indexes/constraints via `setup_all()`.
- `SchemaManager` in [src/neo4j_agent_memory/schema/persistence.py]() - persists entity schema configurations as nodes.

All Cypher queries are centralized in [src/neo4j_agent_memory/graph/queries.py]() for maintainability and consistency.

**Sources:** [docs/modules/ROOT/pages/reference/schema-objects.adoc:1-17](), [src/neo4j_agent_memory/graph/queries.py:1-100]()

## Node Types and Labels

### Core Node Types

The following node labels represent the primary data types stored in the graph. The library creates unique constraints on ID properties for these labels [docs/modules/ROOT/pages/reference/schema-objects.adoc:19-37]().

```mermaid
graph TB
    subgraph "Short-Term Memory"
        Conversation["Conversation"]
        Message["Message"]
    end
    
    subgraph "Long-Term Memory"
        Entity["Entity<br/>(dynamic type labels)"]
        Preference["Preference"]
        Fact["Fact"]
    end
    
    subgraph "Reasoning Memory"
        ReasoningTrace["ReasoningTrace"]
        ReasoningStep["ReasoningStep"]
        Tool["Tool"]
        ToolCall["ToolCall"]
    end
    
    subgraph "Multi-Tenancy"
        User["User"]
    end

    subgraph "Audit & Jobs"
        ConsolidationRun["ConsolidationRun"]
        MemoryReadAudit["MemoryReadAudit"]
    end
    
    User -->|"HAS_CONVERSATION"| Conversation
    User -->|"HAS_TRACE"| ReasoningTrace
    User -->|"HAS_PREFERENCE"| Preference
    Conversation -->|"FIRST_MESSAGE<br/>HAS_MESSAGE"| Message
    Message -->|"NEXT_MESSAGE"| Message
    Message -->|"MENTIONS"| Entity
    Preference -->|"APPLIES_TO"| Entity
    ReasoningTrace -->|"HAS_STEP"| ReasoningStep
    ReasoningStep -->|"USED_TOOL"| ToolCall
    ToolCall -->|"CALLS"| Tool
```

**Node Labels and Constraints:**

| Label | Purpose | Unique Property |
|-------|---------|-------------------|
| `Conversation` | Groups messages by session [docs/modules/ROOT/pages/reference/schema-objects.adoc:25-25]() | `id` |
| `Message` | Individual message in conversation [docs/modules/ROOT/pages/reference/schema-objects.adoc:26-26]() | `id` |
| `Entity` | Extracted entities (POLE+O) [docs/modules/ROOT/pages/reference/schema-objects.adoc:27-27]() | `id` |
| `Preference` | User preferences [docs/modules/ROOT/pages/reference/schema-objects.adoc:28-28]() | `id` |
| `Fact` | Declarative knowledge triples [docs/modules/ROOT/pages/reference/schema-objects.adoc:29-29]() | `id` |
| `ReasoningTrace` | Record of a reasoning task [docs/modules/ROOT/pages/reference/schema-objects.adoc:30-30]() | `id` |
| `ReasoningStep` | Individual step in reasoning [docs/modules/ROOT/pages/reference/schema-objects.adoc:31-31]() | `id` |
| `Tool` | Tool metadata (stats) [docs/modules/ROOT/pages/reference/schema-objects.adoc:32-32]() | `name` |
| `ToolCall` | Record of tool invocation [docs/modules/ROOT/pages/reference/schema-objects.adoc:33-33]() | `id` |
| `User` | Multi-tenancy identity [docs/modules/ROOT/pages/reference/schema-objects.adoc:34-34]() | `identifier` |

**Sources:** [docs/modules/ROOT/pages/reference/schema-objects.adoc:19-37](), [src/neo4j_agent_memory/schema/models.py:95-116]()

### Dynamic Entity Type Labels

Entity nodes receive additional PascalCase labels based on their `type` and `subtype`. The default schema follows the POLE+O model: **P**erson, **O**bject, **L**ocation, **E**vent, and **O**rganization [src/neo4j_agent_memory/schema/models.py:23-35]().

**Label Construction:**
- Base label is always `:Entity`.
- The `type` property (e.g., `PERSON`) is converted to a label (e.g., `:Person`).
- The `subtype` property (e.g., `VEHICLE`) is converted to a label (e.g., `:Vehicle`).
- Resulting node: `(:Entity:Person)` or `(:Entity:Object:Vehicle)`.

**Sources:** [src/neo4j_agent_memory/schema/models.py:1-35](), [src/neo4j_agent_memory/graph/queries.py:211-218]()

## Relationships

### Core Relationships

| Relationship | Direction | Purpose |
|--------------|-----------|---------|
| `HAS_CONVERSATION` | User → Conversation | Scopes conversation to a specific user [tests/integration/test_multi_tenant_scoping.py:72-74](). |
| `FIRST_MESSAGE` | Conversation → Message | Points to the start of a conversation chain [src/neo4j_agent_memory/graph/queries.py:21-21](). |
| `NEXT_MESSAGE` | Message → Message | Sequential link between chronological messages [src/neo4j_agent_memory/graph/queries.py:25-25](). |
| `MENTIONS` | Message → Entity | Links messages to extracted entities [tests/integration/test_extraction_mode.py:24-24](). |
| `APPLIES_TO` | Preference → Entity | Scopes a preference to specific entities [tests/integration/test_users_and_preferences.py:59-61](). |
| `SUPERSEDED_BY` | Preference → Preference | Temporal link for preference updates [tests/integration/test_users_and_preferences.py:85-85](). |
| `SAME_AS` | Entity → Entity | Used for entity resolution/deduplication [tests/integration/test_consolidation.py:73-73](). |

**Sources:** [src/neo4j_agent_memory/graph/queries.py:7-136](), [tests/integration/test_multi_tenant_scoping.py:70-79](), [tests/integration/test_users_and_preferences.py:46-109]()

## Indexes and Constraints

The `SchemaManager` creates indexes for performance and vector indexes for semantic search.

### Regular Indexes

| Name | Label | Property | Purpose |
|------|-------|----------|---------|
| `conversation_session_idx` | `Conversation` | `session_id` | Fast lookup by session [docs/modules/ROOT/pages/reference/schema-objects.adoc:47](). |
| `message_timestamp_idx` | `Message` | `timestamp` | Chronological ordering [docs/modules/ROOT/pages/reference/schema-objects.adoc:49](). |
| `entity_name_idx` | `Entity` | `name` | Lookup by display name [docs/modules/ROOT/pages/reference/schema-objects.adoc:52](). |
| `entity_canonical_idx` | `Entity` | `canonical_name` | Deduplicated name lookup [docs/modules/ROOT/pages/reference/schema-objects.adoc:53](). |

### Vector Indexes (Semantic Search)

Created with configurable dimensions (default 1536) [docs/modules/ROOT/pages/reference/schema-objects.adoc:65-66]().

| Name | Label | Property | Target |
|------|-------|----------|--------|
| `message_embedding_idx` | `Message` | `embedding` | Search conversation history [docs/modules/ROOT/pages/reference/schema-objects.adoc:76](). |
| `entity_embedding_idx` | `Entity` | `embedding` | Search extracted knowledge [docs/modules/ROOT/pages/reference/schema-objects.adoc:77](). |
| `preference_embedding_idx` | `Preference` | `embedding` | Search user preferences [docs/modules/ROOT/pages/reference/schema-objects.adoc:78](). |
| `step_embedding_idx` | `ReasoningStep` | `embedding` | Search reasoning thoughts [docs/modules/ROOT/pages/reference/schema-objects.adoc:81](). |

**Sources:** [docs/modules/ROOT/pages/reference/schema-objects.adoc:39-82]()

## Key Cypher Query Patterns

### Short-Term Memory: Sequential Linking
When a new message is created, the system uses a `FOREACH` pattern to maintain a linked list of messages within a conversation.

```cypher
// CREATE_MESSAGE logic
MATCH (c:Conversation {id: $conversation_id})
OPTIONAL MATCH (c)-[:HAS_MESSAGE]->(last:Message)
WHERE NOT (last)-[:NEXT_MESSAGE]->()
CREATE (m:Message { ... })
CREATE (c)-[:HAS_MESSAGE]->(m)
FOREACH (_ IN CASE WHEN last IS NOT NULL THEN [1] ELSE [] END |
    CREATE (last)-[:NEXT_MESSAGE]->(m)
)
FOREACH (_ IN CASE WHEN last IS NULL THEN [1] ELSE [] END |
    CREATE (c)-[:FIRST_MESSAGE]->(m)
)
```
**Sources:** [src/neo4j_agent_memory/graph/queries.py:60-81]()

### Long-Term Memory: Temporal Preferences
Preferences support bi-temporal versioning using `valid_from`, `valid_until`, and `SUPERSEDED_BY` relationships.

```cypher
// Supersede Logic
MATCH (old:Preference {id: $old_id})
MATCH (new:Preference {id: $new_id})
CREATE (old)-[:SUPERSEDED_BY]->(new)
SET old.valid_until = datetime()
```
**Sources:** [tests/integration/test_users_and_preferences.py:83-92]()

### Reasoning Memory: Step Search
Semantic search over reasoning steps allows agents to learn from past "thoughts."

```cypher
// SEARCH_STEPS_BY_EMBEDDING
CALL db.index.vector.queryNodes('step_embedding_idx', $limit, $embedding)
YIELD node AS step, score
MATCH (trace:ReasoningTrace)-[:HAS_STEP]->(step)
WHERE score >= $threshold
RETURN step, trace.task AS parent_task, score
```
**Sources:** [tests/integration/test_extraction_mode.py:102-115]()

## Natural Language to Code Entity Mapping

The following diagrams map conceptual memory operations to specific code entities and their database counterparts.

### Conversation and Search Flow
```mermaid
graph LR
    UserQuery["'What did Brian say?'"] -- "MemoryClient.short_term.search_messages()" --> SearchTool["src/agent/tools.py: search_podcast_content"]
    SearchTool -- "Cypher: SEARCH_MESSAGES_BY_EMBEDDING" --> VectorIdx["message_embedding_idx"]
    VectorIdx -- "Returns" --> MessageNode["(:Message {content, speaker})"]
```
**Sources:** [examples/lennys-memory/backend/src/agent/tools.py:58-89](), [src/neo4j_agent_memory/graph/queries.py:158-164]()

### Multi-Tenant Preference Flow
```mermaid
graph LR
    PrefInput["'I prefer Python'"] -- "MemoryClient.long_term.add_preference()" --> UserAPI["src/neo4j_agent_memory/schema/models.py: User"]
    UserAPI -- "Cypher: HAS_PREFERENCE" --> GraphStructure["(:User)-[:HAS_PREFERENCE]->(:Preference)"]
    GraphStructure -- "Scopes" --> Retrieval["get_preferences_for(user_id)"]
```
**Sources:** [tests/integration/test_users_and_preferences.py:46-55](), [src/neo4j_agent_memory/schema/models.py:95-116]()

## Maintenance Queries

### Schema Cleanup
The library provides an idempotent way to remove its schema objects without deleting data.

```python
# SchemaManager.drop_all()
# Removes all constraints and indexes starting with library prefixes
# (conversation_, message_, entity_, etc.)
async with MemoryClient(settings) as client:
    await client.schema.drop_all()
```
**Sources:** [docs/modules/ROOT/pages/reference/schema-objects.adoc:95-108]()

---

# Page: Demo Application (Lenny's Memory)

# Demo Application (Lenny's Memory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/domain-schemas/img/architecture.png](examples/domain-schemas/img/architecture.png)
- [examples/full-stack-chat-agent/backend/pyproject.toml](examples/full-stack-chat-agent/backend/pyproject.toml)
- [examples/full-stack-chat-agent/backend/railway.toml](examples/full-stack-chat-agent/backend/railway.toml)
- [examples/full-stack-chat-agent/backend/requirements.txt](examples/full-stack-chat-agent/backend/requirements.txt)
- [examples/full-stack-chat-agent/backend/src/memory/client.py](examples/full-stack-chat-agent/backend/src/memory/client.py)
- [examples/full-stack-chat-agent/img/architecture.png](examples/full-stack-chat-agent/img/architecture.png)
- [examples/lennys-memory/backend/pyproject.toml](examples/lennys-memory/backend/pyproject.toml)
- [examples/lennys-memory/backend/railway.toml](examples/lennys-memory/backend/railway.toml)
- [examples/lennys-memory/backend/requirements.txt](examples/lennys-memory/backend/requirements.txt)
- [examples/lennys-memory/img/architecture.png](examples/lennys-memory/img/architecture.png)
- [examples/microsoft_agent_retail_assistant/img/architecture.png](examples/microsoft_agent_retail_assistant/img/architecture.png)

</details>



**Purpose**: This document provides a comprehensive overview of the Lenny's Memory demo application, a full-stack production example that showcases the `neo4j-agent-memory` library's capabilities. It covers the application's architecture, tech stack, data model, and key features.

**Scope**: This page focuses on the overall demo application structure and how it demonstrates memory capabilities. For detailed subsystem documentation, see:
- **[Demo Architecture Overview](#4.1)** - System design, component interactions, and data flow
- **[Backend System](#4.2)** - FastAPI server, PydanticAI agent, tools, and API routes  
- **[Frontend Application](#4.3)** - Next.js UI, chat interface, and visualization components

For the core library itself (not the demo), see **[Core Library Guide](#3)**.

---

## What This Demo Demonstrates

Lenny's Memory is a flagship demonstration application that loads 299 episodes of Lenny's Podcast into a Neo4j knowledge graph and provides an AI chat agent with advanced memory capabilities.

**Key Demonstrations**:

| Memory Feature | Implementation |
|----------------|----------------|
| **Short-Term Memory** | Conversation history across sessions using `FIRST_MESSAGE` and `NEXT_MESSAGE` chains |
| **Long-Term Memory** | Knowledge graph of ~10k entities (people, companies, locations) with Wikipedia enrichment |
| **Reasoning Memory** | Tool call traces with performance metrics, enabling the agent to learn from past successes |
| **Entity Extraction** | Multi-stage pipeline (spaCy → GLiNER → LLM) with confidence-based merging |
| **Entity Resolution** | Three-threshold deduplication strategy (auto-merge, flag-for-review) |
| **Relationship Extraction** | GLiREL-based extraction stored as `RELATED_TO` relationships between entities |
| **Geospatial Queries** | Location entities with Neo4j `Point` coordinates for radius/bounding box search |
| **Background Enrichment** | Wikipedia/Wikimedia API integration with rate limiting and async processing |

**Production Patterns Showcased**:
- Server-Sent Events (SSE) for real-time streaming LLM responses
- Dynamic system prompt injection with memory context
- 19 specialized agent tools organized by category
- Inline tool result visualization with 7 card types (map, graph, entity, data, stats)
- Conversation-scoped graph/map views (filter by `session_id`)

Sources: [examples/lennys-memory/backend/pyproject.toml:1-20](), [examples/lennys-memory/backend/requirements.txt:1-17]()

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | FastAPI 0.115+ | REST API with async support, SSE streaming |
| **Agent** | PydanticAI | Type-safe agent with dependency injection |
| **Memory** | neo4j-agent-memory | Three-layer memory system (short/long/reasoning) |
| **Database** | Neo4j 5.x | Graph database with vector + spatial indexes |
| **LLM** | OpenAI GPT-4o | Agent reasoning and text generation |
| **Entity Extraction** | spaCy + GLiNER + LLM | Multi-stage extraction pipeline |
| **Entity Enrichment** | Wikipedia/Wikimedia API | Entity descriptions, images, URLs |
| **Frontend** | Next.js 14 | React framework with App Router |

Sources: [examples/lennys-memory/backend/pyproject.toml:7-19](), [examples/lennys-memory/backend/requirements.txt:1-17]()

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Neo4j 5.x (Local or Aura)
- OpenAI API Key

### Running Locally

```mermaid
graph TD
    Start["[Setup Environment]"] --> Install["[Install Dependencies]"]
    Install --> Config["[Configure .env]"]
    Config --> Load["[Load Transcripts]"]
    Load --> Backend["[Run FastAPI Backend]"]
    Backend --> Frontend["[Run Next.js Frontend]"]
    
    subgraph "Backend Setup"
    Install_PY["uv sync"]
    Run_PY["uvicorn src.main:app"]
    end
    
    subgraph "Frontend Setup"
    Install_JS["npm install"]
    Run_JS["npm run dev"]
    end
```

**Diagram: Local Development Workflow**

**Step-by-Step**:

1. **Install dependencies**: Use `uv` for the backend [examples/lennys-memory/backend/pyproject.toml:29-38]() and `npm` for the frontend.
2. **Configure environment**: Set `NEO4J_URI`, `NEO4J_PASSWORD`, and `OPENAI_API_KEY`.
3. **Run backend**: Start the FastAPI server [examples/lennys-memory/backend/railway.toml:2-2]().
4. **Run frontend**: Start the Next.js development server.

Sources: [examples/lennys-memory/backend/pyproject.toml:1-20](), [examples/lennys-memory/backend/railway.toml:1-3]()

---

## Data Architecture: Podcast Transcripts

### Session ID Convention

All podcast data uses a consistent `session_id` pattern for namespacing: `lenny-podcast-{guest-name-slug}`.

This convention enables:
- **Filtering agent tools** to podcast-only data.
- **Session listing** with prefix filters.

### Data Loading Pipeline

```mermaid
flowchart LR
    subgraph "Input Space"
    TXT["Transcript Files"]
    end
    
    subgraph "Code Entity Space"
    LoadScript["load_transcripts.py"]
    MemClient["MemoryClient"]
    ExtractPipe["MultiStageExtractor"]
    end
    
    subgraph "Database Space"
    Neo4j["Neo4j Graph"]
    end
    
    TXT --> LoadScript
    LoadScript --> MemClient
    MemClient --> ExtractPipe
    ExtractPipe --> Neo4j
```

**Diagram: Natural Language to Code Entity Mapping (Ingestion)**

**Key Implementation Details**:
- **Batch Processing**: Groups messages for efficient Neo4j insertion.
- **Entity Extraction**: Configured via `ExtractionConfig` using spaCy and GLiNER [examples/lennys-memory/backend/pyproject.toml:15-17]().

Sources: [examples/lennys-memory/backend/pyproject.toml:14-17](), [examples/full-stack-chat-agent/backend/src/memory/client.py:72-76]()

---

## Agent System Overview

### PydanticAI Agent Architecture

The demo utilizes `PydanticAI` to create a type-safe agent that interacts with the `neo4j-agent-memory` library.

```mermaid
flowchart TB
    subgraph "Frontend"
    UI["Chat UI"]
    end
    
    subgraph "Backend (FastAPI)"
    Main["src.main:app"]
    ChatRoute["/api/chat"]
    Agent["PydanticAI Agent"]
    end
    
    subgraph "Memory Library"
    MemClient["MemoryClient"]
    STM["ShortTermMemory"]
    LTM["LongTermMemory"]
    RM["ReasoningMemory"]
    end
    
    UI <--> ChatRoute
    ChatRoute --> Agent
    Agent --> MemClient
    MemClient --> STM
    MemClient --> LTM
    MemClient --> RM
```

**Diagram: System Component Interaction**

**Core Components**:
- **`MemoryClient`**: The primary entry point for managing memory [examples/full-stack-chat-agent/backend/src/memory/client.py:80-80]().
- **`MemoryIntegration`**: High-level wrapper for auto-extracting entities and preferences [examples/full-stack-chat-agent/backend/src/memory/client.py:88-94]().
- **SSE Streaming**: Responses are streamed to the frontend using `sse-starlette` [examples/lennys-memory/backend/pyproject.toml:12-12]().

Sources: [examples/full-stack-chat-agent/backend/src/memory/client.py:1-144](), [examples/lennys-memory/backend/pyproject.toml:9-12]()

---

## Tool Suite: 19 Specialized Tools

The agent is equipped with 19 tools categorized to handle different aspects of the podcast memory:

1.  **Podcast Content Search**: Semantic search across messages.
2.  **Entity Knowledge Graph**: Searching and retrieving entity context.
3.  **Geospatial Analysis**: Finding locations mentioned in episodes.
4.  **Memory & Reasoning**: Retrieving user preferences and past reasoning traces.

Sources: [examples/lennys-memory/backend/pyproject.toml:14-14]()

---

## Related Documentation

For more details on specific subsystems:

- **[Demo Architecture Overview](#4.1)** — High-level overview of the demo's architecture, tech stack, and how backend and frontend interact
- **[Backend System](#4.2)** — Overview of the FastAPI backend, agent system, and data processing components
- **[Frontend Application](#4.3)** — Overview of the Next.js frontend, component architecture, and user interface design

For the core library (not the demo):
- **[Core Library Guide](#3)** — Architecture, components, usage patterns
- **[MemoryClient Interface](#3.2)** — API reference for the library

---

# Page: Demo Architecture Overview

# Demo Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/full-stack-chat-agent/backend/Procfile](examples/full-stack-chat-agent/backend/Procfile)
- [examples/full-stack-chat-agent/backend/nixpacks.toml](examples/full-stack-chat-agent/backend/nixpacks.toml)
- [examples/full-stack-chat-agent/backend/src/config.py](examples/full-stack-chat-agent/backend/src/config.py)
- [examples/full-stack-chat-agent/backend/src/main.py](examples/full-stack-chat-agent/backend/src/main.py)
- [examples/lennys-memory/Makefile](examples/lennys-memory/Makefile)
- [examples/lennys-memory/backend/.env.example](examples/lennys-memory/backend/.env.example)
- [examples/lennys-memory/backend/Procfile](examples/lennys-memory/backend/Procfile)
- [examples/lennys-memory/backend/nixpacks.toml](examples/lennys-memory/backend/nixpacks.toml)
- [examples/lennys-memory/backend/src/config.py](examples/lennys-memory/backend/src/config.py)
- [examples/lennys-memory/backend/src/main.py](examples/lennys-memory/backend/src/main.py)
- [examples/lennys-memory/backend/src/memory/client.py](examples/lennys-memory/backend/src/memory/client.py)
- [examples/lennys-memory/backend/uv.lock](examples/lennys-memory/backend/uv.lock)
- [examples/lennys-memory/frontend/src/app/globals.css](examples/lennys-memory/frontend/src/app/globals.css)
- [examples/lennys-memory/frontend/src/components/chat/cards/index.ts](examples/lennys-memory/frontend/src/components/chat/cards/index.ts)
- [examples/lennys-memory/scripts/backfill_embeddings.py](examples/lennys-memory/scripts/backfill_embeddings.py)
- [examples/lennys-memory/scripts/backfill_relationships.py](examples/lennys-memory/scripts/backfill_relationships.py)
- [examples/lennys-memory/scripts/enrich_entities.py](examples/lennys-memory/scripts/enrich_entities.py)

</details>



## Purpose and Scope

This document describes the architecture of the **Lenny's Memory** demo application, a full-stack reference implementation showcasing the `neo4j-agent-memory` library. The demo is a conversational AI system that enables users to explore 299 Lenny's Podcast episodes through natural language queries, interactive visualizations, and an intelligent agent with 19 specialized tools.

This page covers the high-level system architecture, technology stack, component organization, and data flow patterns. For details on the core library's memory architecture, see [Three-Layer Memory Architecture](#3.1). For information on the agent's tool suite and reasoning capabilities, see [Agent System and Tools](#4.2.1). For frontend implementation details, see [Frontend Application](#4.3).

**Sources:** [examples/lennys-memory/README.md:1-906]()

---

## Technology Stack

The demo application uses a modern, production-ready technology stack:

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Backend API** | FastAPI | 0.100+ | Async REST API with SSE streaming |
| **Agent Framework** | PydanticAI | Latest | Type-safe agent with tool calling |
| **Memory Library** | neo4j-agent-memory | Latest | Three-layer graph memory system |
| **Frontend Framework** | Next.js | 14 | React-based SSR/CSR application |
| **UI Components** | Chakra UI | v3 | Component library and theming |
| **Graph Visualization** | Neo4j NVL | Latest | Interactive graph rendering |
| **Map Visualization** | Leaflet + react-leaflet | Latest | Geospatial mapping with Turf.js |
| **Database** | Neo4j | 5.x | Graph database with APOC plugin |
| **LLM Provider** | OpenAI / Anthropic | GPT-4o / Claude 3.5 | Chat completions and embeddings |
| **Entity Extraction** | spaCy + GLiNER2 | Latest | Multi-stage NER pipeline |
| **Entity Enrichment** | Wikipedia/Wikimedia API | - | Background entity enrichment |

**Sources:** [examples/lennys-memory/backend/uv.lock:16-26](), [examples/lennys-memory/backend/src/config.py:31-43](), [examples/lennys-memory/README.md:41-53]()

---

## High-Level Architecture

The application follows a three-tier architecture with clear separation between presentation, application logic, and data persistence:

```mermaid
graph TB
    subgraph "Presentation Tier (Next.js 14)"
        ChatUI["ChatContainer.tsx<br/>(SSE Stream Consumer)"]
        MapUI["MapCard.tsx<br/>(Leaflet Maps)"]
        GraphUI["GraphCard.tsx<br/>(Neo4j NVL)"]
        Sidebar["Sidebar.tsx<br/>(Thread Management)"]
    end
    
    subgraph "Application Tier (FastAPI)"
        ChatRoute["chat.py<br/>POST /api/chat"]
        ThreadRoute["threads.py<br/>CRUD Endpoints"]
        MemoryRoute["memory.py<br/>Query Endpoints"]
        Agent["get_podcast_agent()<br/>(PydanticAI)"]
        Tools["tools.py<br/>(19 Specialized Tools)"]
        AgentDeps["AgentDeps<br/>(MemoryDependency)"]
        
        ChatRoute --> Agent
        Agent --> Tools
        Agent --> AgentDeps
    end
    
    subgraph "Data Tier (Neo4j)"
        MemoryClient["MemoryClient<br/>(client.py)"]
        STM["ShortTermMemory"]
        LTM["LongTermMemory"]
        RM["ReasoningMemory"]
        Neo4jDB["Neo4j Database<br/>(bolt://localhost:7687)"]
        
        MemoryClient --> STM
        MemoryClient --> LTM
        MemoryClient --> RM
        STM --> Neo4jDB
        LTM --> Neo4jDB
        RM --> Neo4jDB
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API<br/>(GPT-4o + Embeddings)"]
        Wikipedia["Wikipedia API<br/>(Enrichment)"]
    end
    
    subgraph "Data Ingestion"
        LoadScript["load_transcripts.py<br/>(299 Episodes)"]
        EnrichScript["enrich_entities.py<br/>(Background)"]
    end
    
    ChatUI --> ChatRoute
    MapUI --> MemoryRoute
    GraphUI --> MemoryRoute
    Sidebar --> ThreadRoute
    
    Tools --> AgentDeps
    AgentDeps --> MemoryClient
    ThreadRoute --> MemoryClient
    MemoryRoute --> MemoryClient
    
    Agent --> OpenAI
    LoadScript --> Neo4jDB
    LoadScript --> OpenAI
    EnrichScript --> Neo4jDB
    EnrichScript --> Wikipedia
```

**Key architectural characteristics:**
- **Async throughout**: FastAPI async endpoints, async Neo4j driver, async React components.
- **Real-time streaming**: Server-Sent Events (SSE) for token-by-token responses and tool result updates [examples/lennys-memory/backend/src/main.py:73-75]().
- **Unified memory interface**: Single `MemoryClient` instance manages all Neo4j interactions [examples/lennys-memory/backend/src/memory/client.py:12-48]().
- **Type safety**: Pydantic models used for configuration and API schemas [examples/lennys-memory/backend/src/config.py:9-60]().

**Sources:** [examples/lennys-memory/backend/src/main.py:1-101](), [examples/lennys-memory/backend/src/memory/client.py:1-48](), [examples/lennys-memory/README.md:209-254]()

---

## Backend Component Structure

### FastAPI Server Organization

The backend is organized into distinct modules with clear responsibilities:

```mermaid
graph LR
    subgraph "API Layer (src/api/)"
        ChatRoute["chat.py<br/>POST /api/chat"]
        ThreadsRoute["threads.py<br/>Threads CRUD"]
        MemoryRoute["memory.py<br/>Memory queries"]
    end
    
    subgraph "Agent Layer (src/agent/)"
        AgentModule["agent.py<br/>get_podcast_agent()"]
        ToolsModule["tools.py<br/>19 tool functions"]
        DepsModule["dependencies.py<br/>AgentDeps"]
        
        AgentModule --> ToolsModule
        AgentModule --> DepsModule
    end
    
    subgraph "Infrastructure (src/)"
        Config["config.py<br/>Settings"]
        MemoryFactory["memory/client.py<br/>init_memory_client()"]
    end
    
    ChatRoute --> AgentModule
    AgentModule --> MemoryFactory
    ThreadsRoute --> MemoryFactory
    MemoryRoute --> MemoryFactory
    
    AgentModule --> Config
    MemoryFactory --> Config
```

**Key Lifecycle Management:**
- **Startup**: `init_memory_client()` is called in the FastAPI `lifespan` context to establish Neo4j connections [examples/lennys-memory/backend/src/main.py:32-49]().
- **Shutdown**: `close_memory_client()` ensures clean driver closure [examples/lennys-memory/backend/src/main.py:48-49]().
- **Health Checks**: The `/health` endpoint monitors `is_memory_connected()` status [examples/lennys-memory/backend/src/main.py:77-83]().

**Sources:** [examples/lennys-memory/backend/src/main.py:31-85](), [examples/lennys-memory/backend/src/config.py:1-65]()

---

### Agent System and Tool Categories

The PydanticAI agent is configured with 19 specialized tools. These tools are implemented in `src/agent/tools.py` and registered in `src/agent/agent.py`.

**Tool implementation pattern:** All tools follow a consistent pattern:
1. Accept `RunContext[AgentDeps]` as the first parameter to access the `MemoryClient` [examples/lennys-memory/backend/src/agent/agent.py:125-130]().
2. Filter data to podcast content (session IDs starting with `lenny-podcast-`).
3. Return structured JSON strings for the agent to parse.

**Example Categories:**
- **Podcast Content**: Semantic search across transcripts.
- **Entity Knowledge**: Queries for specific persons, companies, or concepts mentioned in episodes.
- **Geospatial**: Location search and proximity analysis.
- **Personalization**: User preference retrieval and similar past query lookup.

**Sources:** [examples/lennys-memory/backend/src/agent/agent.py:1-800](), [examples/lennys-memory/backend/tests/test_tools.py:1-100]()

---

## Frontend Component Structure

### Application Layout

The Next.js application uses a three-panel layout managed by Chakra UI.

```mermaid
graph TB
    subgraph "App Layout"
        RootLayout["layout.tsx"]
        AppLayout["AppLayout.tsx"]
    end
    
    subgraph "Chat Components"
        ChatContainer["ChatContainer.tsx"]
        MessageList["MessageList.tsx"]
        ChatInput["ChatInput.tsx"]
        ToolResultCard["ToolResultCard.tsx"]
    end
    
    subgraph "Visualization Registry"
        MapCard["MapCard.tsx"]
        GraphCard["GraphCard.tsx"]
        EntityCard["EntityCard.tsx"]
        DataCard["DataCard.tsx"]
    end
    
    ChatContainer --> ToolResultCard
    ToolResultCard --> MapCard
    ToolResultCard --> GraphCard
    ToolResultCard --> EntityCard
    ToolResultCard --> DataCard
```

**Tool Result Card System:**
The `ToolResultCard` acts as a smart selector, using `getCardTypeForTool` from the `toolCardRegistry` to determine which visualization to render based on the tool name [examples/lennys-memory/frontend/src/components/chat/cards/index.ts:42-51]().

| Tool Result Type | Component | Data Source |
|------------------|-----------|-------------|
| Locations/Paths | `MapCard` | Leaflet/Turf.js |
| Entities/Graph | `GraphCard` | Neo4j NVL |
| Search Results | `DataCard` | Table view |
| Entity Detail | `EntityCard` | Wikipedia enrichment |

**Sources:** [examples/lennys-memory/frontend/src/components/chat/cards/index.ts:1-52](), [examples/lennys-memory/README.md:63-77]()

---

## Data Ingestion and Post-Processing

The demo includes a suite of scripts for populating and enriching the knowledge graph.

```mermaid
graph TB
    subgraph "Primary Load"
        LoadScript["load_transcripts.py"]
        Transcripts["Transcript Data (.txt)"]
    end
    
    subgraph "Enrichment & Post-Processing"
        RelBackfill["backfill_relationships.py"]
        EmbedBackfill["backfill_embeddings.py"]
        Geocode["geocode_locations.py"]
        Enrich["enrich_entities.py"]
    end
    
    Transcripts --> LoadScript
    LoadScript --> Neo4j["Neo4j Graph"]
    
    Neo4j --> RelBackfill
    Neo4j --> EmbedBackfill
    Neo4j --> Geocode
    Neo4j --> Enrich
    
    RelBackfill --> Neo4j
    EmbedBackfill --> Neo4j
    Geocode --> Neo4j
    Enrich --> Neo4j
```

**Key Pipeline Steps:**
- **Transcript Loading**: Parses 299 text files, batches speaker turns into messages, and performs initial entity extraction [examples/lennys-memory/Makefile:57-71]().
- **Relationship Backfill**: Uses `GLiRELExtractor` to find `RELATED_TO` links between existing entities without requiring an LLM [examples/lennys-memory/scripts/backfill_relationships.py:2-16]().
- **Embedding Generation**: Generates vectors for entities to enable semantic search [examples/lennys-memory/scripts/backfill_embeddings.py:1-20]().
- **Geocoding**: Adds latitude/longitude to `Location` entities via Nominatim [examples/lennys-memory/Makefile:111-112]().
- **Wikipedia Enrichment**: Fetches descriptions and images from Wikimedia APIs [examples/lennys-memory/scripts/enrich_entities.py:1-20]().

**Sources:** [examples/lennys-memory/Makefile:1-158](), [examples/lennys-memory/scripts/backfill_relationships.py:1-167](), [examples/lennys-memory/scripts/enrich_entities.py:1-123]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)

</details>



## Purpose and Scope

This document provides an overview of the backend system for Lenny's Memory, a FastAPI-based server that powers the AI agent and manages podcast data. The backend orchestrates a PydanticAI agent with 19 specialized tools, integrates with the `neo4j-agent-memory` library, and exposes RESTful and Server-Sent Events (SSE) endpoints for the frontend.

**Related Pages:**
- For detailed coverage of the agent architecture and tool implementations, see [Agent System and Tools](#4.2.1)
- For API endpoint specifications and SSE streaming mechanics, see [API Routes and SSE Streaming](#4.2.2)
- For data loading and entity extraction workflows, see [Data Ingestion Pipeline](#4.2.3)
- For frontend implementation details, see [Frontend Application](#4.3)

## Architecture Overview

The backend is structured around three core layers: the HTTP interface (FastAPI), the agent orchestration layer (PydanticAI), and the data persistence layer (`MemoryClient` → Neo4j).

```mermaid
graph TB
    subgraph "HTTP Layer [FastAPI]"
        FastAPI["FastAPI App<br/>main.py"]
        ChatRoute["POST /chat<br/>src/api/routes/chat.py"]
        MemoryRoute["GET /memory/*<br/>src/api/routes/memory.py"]
        ThreadsRoute["GET/POST/DELETE /threads<br/>src/api/routes/threads.py"]
        LocationsRoute["GET /locations/*<br/>src/api/routes/locations.py"]
    end
    
    subgraph "Agent Layer [PydanticAI]"
        Agent["Agent Instance<br/>src/agent/agent.py:277"]
        AgentDeps["AgentDeps Class<br/>src/agent/dependencies.py:10"]
        SystemPrompt["SYSTEM_PROMPT<br/>src/agent/agent.py:50"]
        
        subgraph "19 Specialized Tools"
            PodcastTools["Podcast Search Tools<br/>search_podcast_content<br/>search_by_speaker"]
            EntityTools["Entity Tools<br/>search_entities<br/>get_entity_context"]
            LocationTools["Geospatial Tools<br/>search_locations<br/>find_locations_near"]
            ReasoningTools["Reasoning Tools<br/>learn_from_similar_task<br/>get_tool_usage_patterns"]
        end
    end
    
    subgraph "Data Layer [Library]"
        MemoryClient["MemoryClient<br/>src/memory/client.py"]
        ShortTerm["ShortTermMemory"]
        LongTerm["LongTermMemory"]
        Reasoning["ReasoningMemory"]
    end
    
    subgraph "Database [Neo4j]"
        Neo4j[("Neo4j 5.x<br/>Podcast Knowledge Graph")]
    end
    
    FastAPI --> ChatRoute
    FastAPI --> MemoryRoute
    FastAPI --> ThreadsRoute
    FastAPI --> LocationsRoute
    
    ChatRoute --> Agent
    MemoryRoute --> MemoryClient
    LocationsRoute --> MemoryClient
    
    Agent --> AgentDeps
    Agent --> SystemPrompt
    AgentDeps --> MemoryClient
    
    Agent --> PodcastTools
    Agent --> EntityTools
    Agent --> LocationTools
    Agent --> ReasoningTools
    
    PodcastTools --> ShortTerm
    EntityTools --> LongTerm
    LocationTools --> LongTerm
    ReasoningTools --> Reasoning
    
    MemoryClient --> ShortTerm
    MemoryClient --> LongTerm
    MemoryClient --> Reasoning
    
    ShortTerm --> Neo4j
    LongTerm --> Neo4j
    Reasoning --> Neo4j
```

**Sources:**
- [examples/lennys-memory/backend/src/agent/agent.py:1-288]()
- [examples/lennys-memory/backend/src/agent/tools.py:1-100]()
- [examples/lennys-memory/backend/src/api/routes/memory.py:1-50]()
- [examples/lennys-memory/backend/src/memory/client.py:1-50]()

## Core Components

### FastAPI Application Structure

The backend is organized into modules following FastAPI best practices:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Application Entry | `src/main.py` | FastAPI app initialization, CORS, and middleware |
| Agent Module | `src/agent/agent.py` | PydanticAI agent configuration and tool registration [src/agent/agent.py:1-10]() |
| Tool Implementations | `src/agent/tools.py` | 19 specialized tools for podcast exploration [src/agent/tools.py:1-40]() |
| Dependencies | `src/agent/dependencies.py` | `AgentDeps` class providing context to tools [src/agent/dependencies.py:10-40]() |
| Chat Route | `src/api/routes/chat.py` | SSE streaming endpoint for agent interactions |
| Memory Routes | `src/api/routes/memory.py` | Endpoints for traces, preferences, and entities [src/api/routes/memory.py:1-30]() |
| Schemas | `src/api/schemas.py` | Pydantic models for request/response validation [src/api/schemas.py:1-220]() |
| Memory Client | `src/memory/client.py` | Singleton `MemoryClient` factory |

**Sources:**
- [examples/lennys-memory/backend/src/agent/agent.py:1-10]()
- [examples/lennys-memory/backend/src/agent/tools.py:1-40]()
- [examples/lennys-memory/backend/src/api/routes/memory.py:1-30]()

### Memory Client Integration

The backend maintains a singleton `MemoryClient` instance initialized on startup and shared across requests.

```mermaid
graph LR
    Startup["Application Startup<br/>main.py"] --> Factory["get_memory_client()<br/>src/memory/client.py:5"]
    Factory --> MC["MemoryClient Instance<br/>(Cached)"]
    
    ChatRoute["POST /chat"] --> Factory
    MemoryRoute["GET /memory/*"] --> Factory
    AgentDeps["AgentDeps.client"] --> Factory
    
    MC --> STM["ShortTermMemory"]
    MC --> LTM["LongTermMemory"]
    MC --> RM["ReasoningMemory"]
    
    STM --> Queries["src/neo4j_agent_memory/graph/queries.py"]
    LTM --> Queries
    RM --> Queries
    
    Queries --> Neo4j[("Neo4j Database")]
```

The `get_memory_client()` function in [examples/lennys-memory/backend/src/memory/client.py:5]() uses an `lru_cache` to ensure only one client instance exists throughout the application lifecycle.

**Sources:**
- [examples/lennys-memory/backend/src/memory/client.py:1-50]()
- [src/neo4j_agent_memory/graph/queries.py:1-100]()

### Agent Dependencies Context

The `AgentDeps` class provides runtime context to all tools, encapsulating session state and memory access [examples/lennys-memory/backend/src/agent/dependencies.py:10-40](). This allows tools to access the shared `MemoryClient` instance and track session continuity.

**Sources:**
- [examples/lennys-memory/backend/src/agent/dependencies.py:10-50]()
- [examples/lennys-memory/backend/src/agent/agent.py:290-310]()

## Request Flow Architecture

### Chat Message Processing

The following sequence describes how a message flows through the system:

1. **Request**: Route parses `ChatRequest` [src/api/schemas.py:10-16]().
2. **History**: Fetches conversation messages from `ShortTermMemory`.
3. **Trace**: Creates a `ReasoningTrace` node via `ReasoningMemory`.
4. **Agent Execution**: Calls `agent.run_stream()` [src/agent/agent.py:350-400]().
5. **Tool Usage**: Agent invokes tools like `search_podcast_content` [src/agent/tools.py:58]().
6. **Streaming**: Tokens and tool results stream to client via SSE.
7. **Persistence**: Assistant response is saved to Neo4j.

**Sources:**
- [examples/lennys-memory/backend/src/api/routes/chat.py:50-150]()
- [examples/lennys-memory/backend/src/agent/agent.py:350-400]()
- [examples/lennys-memory/backend/src/agent/tools.py:58-116]()

### Tool Call Lifecycle

Each tool follows a pattern of checking the `AgentDeps.client`, executing a `MemoryClient` method (which uses Cypher queries from [src/neo4j_agent_memory/graph/queries.py]()), and processing results into JSON-serializable dictionaries for the agent [src/agent/tools.py:58-273]().

**Sources:**
- [examples/lennys-memory/backend/src/agent/tools.py:58-273]()
- [src/neo4j_agent_memory/graph/queries.py:158-164]()

## Database Integration

### Query Patterns

The backend utilizes standardized Cypher templates:

| Query Type | Library Method | Cypher Constant |
|------------|----------------|-----------------|
| Message Search | `short_term.search_messages()` | `SEARCH_MESSAGES_BY_EMBEDDING` [src/neo4j_agent_memory/graph/queries.py:158]() |
| Entity Lookup | `long_term.get_entity_by_name()` | `GET_ENTITY_BY_NAME` |
| Tool Stats | `reasoning.get_tool_stats()` | `GET_TOOL_STATS` [src/neo4j_agent_memory/graph/queries.py:497]() |

### Podcast Session Filtering

Podcast episodes are namespaced using a `lenny-podcast-*` prefix. Search tools like `search_by_speaker` [src/agent/tools.py:213-221]() and `get_episode_list` [src/agent/tools.py:339-347]() explicitly filter by this prefix to separate transcript data from user chat sessions.

**Sources:**
- [examples/lennys-memory/backend/src/agent/tools.py:88-89]()
- [examples/lennys-memory/backend/src/agent/tools.py:213-221]()
- [examples/lennys-memory/backend/src/agent/tools.py:339-347]()

## Testing Infrastructure

The backend includes unit tests in `examples/lennys-memory/backend/tests/test_tools.py` that verify:
- **Filter Verification**: Tools query only podcast sessions [test_tools.py:42-49]().
- **Error Handling**: Graceful degradation when the client is unavailable [test_tools.py:105-113]().
- **Data Format**: Truncation of long content [test_tools.py:75-86]().

**Sources:**
- [examples/lennys-memory/backend/tests/test_tools.py:1-700]()
- [examples/lennys-memory/backend/tests/test_tools.py:42-49]()

## Known Limitations and Workarounds

Several tool implementations require fallback to raw Cypher queries due to missing library APIs, such as `find_duplicate_entities` and `get_entity_provenance` [src/agent/tools.py:490-546](). These are documented as improvement suggestions in the repository [docs/LIBRARY_IMPROVEMENT_SUGGESTIONS.md:9-103]().

**Sources:**
- [docs/LIBRARY_IMPROVEMENT_SUGGESTIONS.md:9-103]()
- [examples/lennys-memory/backend/src/agent/tools.py:490-546]()

---

# Page: Agent System and Tools

# Agent System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)

</details>



This document describes the PydanticAI-based agent system that powers the Lenny's Memory demo application. It covers the agent's architecture, its 19 specialized tools organized into 6 categories, the dynamic system prompt that includes memory context, and the multi-step reasoning strategy that enables robust query handling.

For backend API routes that expose agent functionality, see [4.2.2](). For data ingestion that populates the knowledge the agent queries, see [4.2.3](). For the core memory library APIs that tools interact with, see [3.2]().

## Agent Architecture Overview

The agent system is built using [PydanticAI](https://ai.pydantic.dev/) with OpenAI's GPT-4o model. The architecture consists of three main components: the `Agent` instance, the `AgentDeps` dependency injection container, and 19 registered tool functions that access the `MemoryClient`.

Title: Agent Initialization and Data Flow
```mermaid
graph TB
    subgraph "Agent Initialization"
        GetAgent["get_podcast_agent()"]
        AgentInstance["Agent<AgentDeps, str>"]
        SystemPrompt["SYSTEM_PROMPT constant"]
        MemoryDecorator["@agent.system_prompt<br/>add_memory_context()"]
    end
    
    subgraph "Dependency Container"
        AgentDeps["AgentDeps"]
        MemClient["MemoryClient instance"]
        SessionID["session_id: str"]
        CurrentQuery["current_query: str"]
        MemEnabled["memory_enabled: bool"]
    end
    
    subgraph "Tool Registration"
        ToolDecorators["@agent.tool decorators"]
        Tool1["tool_search_podcast()"]
        Tool2["tool_search_entities()"]
        Tool3["tool_find_related_entities()"]
        ToolN["... 16 more tools"]
    end
    
    subgraph "Tool Implementation"
        ToolFuncs["tools.py functions"]
        SearchPodcast["search_podcast_content()"]
        SearchEntities["search_entities()"]
        GetContext["get_entity_context()"]
    end
    
    subgraph "Memory Access"
        STM["ShortTermMemory"]
        LTM["LongTermMemory"]
        RM["ReasoningMemory"]
    end
    
    GetAgent --> AgentInstance
    AgentInstance --> SystemPrompt
    AgentInstance --> MemoryDecorator
    AgentInstance --> ToolDecorators
    
    ToolDecorators --> Tool1
    ToolDecorators --> Tool2
    ToolDecorators --> Tool3
    ToolDecorators --> ToolN
    
    AgentDeps --> MemClient
    AgentDeps --> SessionID
    AgentDeps --> CurrentQuery
    AgentDeps --> MemEnabled
    
    Tool1 --> SearchPodcast
    Tool2 --> SearchEntities
    Tool3 --> GetContext
    
    SearchPodcast --> STM
    SearchEntities --> LTM
    GetContext --> LTM
    
    MemoryDecorator --> MemClient
```

**Agent Initialization Flow**

The `get_podcast_agent()` function creates a cached `Agent` instance with type parameters `Agent[AgentDeps, str]`, indicating it uses `AgentDeps` for dependency injection and returns `str` responses. The function:

1. Loads OpenAI API key from `MemorySettings` into environment [examples/lennys-memory/backend/src/agent/agent.py:276-280]()
2. Instantiates `Agent("openai:gpt-4o", deps_type=AgentDeps, system_prompt=SYSTEM_PROMPT)` [examples/lennys-memory/backend/src/agent/agent.py:281-285]()
3. Registers a dynamic system prompt decorator via `@agent.system_prompt` [examples/lennys-memory/backend/src/agent/agent.py:291-291]()
4. Registers 19 tool functions via `@agent.tool` decorators [examples/lennys-memory/backend/src/agent/agent.py:348-432]()

The `@lru_cache` decorator ensures the agent is instantiated only once per application lifecycle [examples/lennys-memory/backend/src/agent/agent.py:276-276]().

Sources: [examples/lennys-memory/backend/src/agent/agent.py:276-432](), [examples/lennys-memory/backend/src/agent/dependencies.py:10-25]()

## Agent Dependencies Container

The `AgentDeps` class provides dependency injection for tool functions, granting access to the `MemoryClient` and conversation context.

Title: Agent Dependency Mapping
```mermaid
classDiagram
    class AgentDeps {
        +MemoryClient client
        +str session_id
        +str current_query
        +bool memory_enabled
        +async get_context(query) str
    }
    
    class RunContext {
        +AgentDeps deps
    }
    
    class ToolFunction {
        +async tool_search_podcast(ctx, query, limit)
        +async tool_search_entities(ctx, query, type, limit)
    }
    
    RunContext --> AgentDeps : contains
    ToolFunction --> RunContext : receives as ctx parameter
    AgentDeps --> MemoryClient : references
```

**AgentDeps Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `client` | `MemoryClient \| None` | Singleton memory client instance for database access [examples/lennys-memory/backend/src/agent/dependencies.py:12-12]() |
| `session_id` | `str` | Current conversation session ID for context retrieval [examples/lennys-memory/backend/src/agent/dependencies.py:13-13]() |
| `current_query` | `str` | User's current query for similar trace lookup [examples/lennys-memory/backend/src/agent/dependencies.py:14-14]() |
| `memory_enabled` | `bool` | Flag to enable/disable memory context injection [examples/lennys-memory/backend/src/agent/dependencies.py:15-15]() |

The `get_context(query: str)` method provides a convenience wrapper that formats memory context by calling `client.get_context()` [examples/lennys-memory/backend/src/agent/dependencies.py:17-25]().

Sources: [examples/lennys-memory/backend/src/agent/dependencies.py:10-25]()

## Tool Organization and Categories

The agent exposes 19 tools organized into 6 functional categories. Each tool is registered via `@agent.tool` decorator and delegates to an implementation function in `tools.py`.

Title: Tool Categorization and Logic Mapping
```mermaid
graph LR
    subgraph "Podcast Search Tools"
        T1["tool_search_podcast"]
        T2["tool_search_by_speaker"]
        T3["tool_search_episode"]
        T4["tool_list_episodes"]
        T5["tool_list_speakers"]
        T6["tool_get_stats"]
    end
    
    subgraph "Entity Query Tools"
        T7["tool_search_entities"]
        T8["tool_get_entity_context"]
        T9["tool_find_related_entities"]
        T10["tool_get_top_entities"]
    end
    
    subgraph "Location Tools"
        T11["tool_search_locations"]
        T12["tool_find_locations_near"]
        T13["tool_get_episode_locations"]
        T14["tool_find_location_path"]
        T15["tool_get_location_clusters"]
        T16["tool_calculate_distances"]
    end
    
    subgraph "Reasoning Memory Tools"
        T17["tool_find_similar_queries"]
        T18["tool_learn_from_similar_task"]
        T19["tool_get_tool_patterns"]
    end
```

**Tool Registration Pattern**

Each tool follows this registration pattern:

```python
@agent.tool
async def tool_search_podcast(
    ctx: RunContext[AgentDeps],
    query: str,
    limit: int = 10,
) -> str:
    """Search podcast transcripts using semantic/vector search."""
    result = await search_podcast_content(ctx, query, limit)
    return json.dumps(result, default=str)
```
[examples/lennys-memory/backend/src/agent/agent.py:348-356]()

The decorator makes the function available to the LLM, which receives the docstring as the tool's description. All tools return JSON-encoded strings for structured data transfer.

Sources: [examples/lennys-memory/backend/src/agent/agent.py:348-432](), [examples/lennys-memory/backend/src/agent/tools.py:1-435]()

## Podcast Search Tools

These tools enable semantic search and browsing of the 299 podcast episodes loaded into memory.

**Tool Implementations and Memory Access**

| Tool | Implementation Function | Primary Memory API / Query |
|------|------------------------|-------------------|
| `tool_search_podcast` | `search_podcast_content()` | `ShortTermMemory.search_messages()` [examples/lennys-memory/backend/src/agent/tools.py:84-89]() |
| `tool_search_by_speaker` | `search_by_speaker()` | `ShortTermMemory.search_messages()` + Cypher [examples/lennys-memory/backend/src/agent/tools.py:160-272]() |
| `tool_search_episode` | `search_by_episode()` | `ShortTermMemory.search_messages()` + `get_conversation()` [examples/lennys-memory/backend/src/agent/tools.py:275-323]() |
| `tool_list_episodes` | `get_episode_list()` | Direct Cypher query [examples/lennys-memory/backend/src/agent/tools.py:326-360]() |
| `tool_list_speakers` | `get_speaker_list()` | Direct Cypher query [examples/lennys-memory/backend/src/agent/tools.py:363-411]() |
| `tool_get_stats` | `get_memory_stats()` | `MemoryClient.get_stats()` [examples/lennys-memory/backend/src/agent/tools.py:414-435]() |

**Podcast Session Filtering Pattern**

All podcast search tools filter results to podcast content only (excluding user chat messages) using the metadata filter pattern:

```python
messages = await ctx.deps.client.short_term.search_messages(
    query=query,
    limit=limit,
    threshold=0.5,
    metadata_filters={"source": "lenny_podcast"},  # Filter to podcast only
)
```
[examples/lennys-memory/backend/src/agent/tools.py:84-89]()

For tools using direct Cypher, the filter pattern `session_id STARTS WITH 'lenny-podcast-'` is used [examples/lennys-memory/backend/src/agent/tools.py:213-220]().

**Context Window Support**

The `search_podcast_content()` function supports a `context_messages` parameter (0-3) to include surrounding messages [examples/lennys-memory/backend/src/agent/tools.py:62-62](). It uses the `_get_message_context()` helper to traverse `NEXT_MESSAGE` relationships [examples/lennys-memory/backend/src/agent/tools.py:118-158]().

Sources: [examples/lennys-memory/backend/src/agent/tools.py:58-435](), [src/neo4j_agent_memory/graph/queries.py:7-164]()

## Entity Query Tools

These tools provide access to the long-term memory knowledge graph.

Title: Entity Search and Context Logic
```mermaid
graph TB
    subgraph "Entity Tool Flow"
        SearchEnt["tool_search_entities(query, type, limit)"]
        GetContext["tool_get_entity_context(entity_name)"]
        FindRelated["tool_find_related_entities(entity_name, limit)"]
    end
    
    subgraph "Implementation Layer"
        SearchImpl["search_entities()"]
        ContextImpl["get_entity_context()"]
        RelatedImpl["find_related_entities()"]
    end
    
    subgraph "Data Access Patterns"
        VectorSearch["Vector similarity<br/>entity_embedding_idx"]
        EntityLookup["get_entity_by_name()"]
        CypherCoOccur["Cypher: co-occurrence<br/>via MENTIONS"]
    end
    
    SearchEnt --> SearchImpl
    GetContext --> ContextImpl
    FindRelated --> RelatedImpl
    
    SearchImpl --> VectorSearch
    ContextImpl --> EntityLookup
    RelatedImpl --> CypherCoOccur
```

**Entity Context with Fuzzy Matching**

The `get_entity_context()` function demonstrates a multi-stage entity resolution strategy [examples/lennys-memory/backend/src/agent/tools.py:576-712]():

1. **Exact name match**: `get_entity_by_name(entity_name)` [examples/lennys-memory/backend/src/agent/tools.py:593-593]()
2. **Vector search fallback**: `search_entities(entity_name, limit=5, threshold=0.5)` [examples/lennys-memory/backend/src/agent/tools.py:614-614]()
3. **Case-insensitive Cypher search**: `WHERE toLower(e.name) CONTAINS toLower($name)` [examples/lennys-memory/backend/src/agent/tools.py:633-633]()

Sources: [examples/lennys-memory/backend/src/agent/tools.py:443-789](), [src/neo4j_agent_memory/graph/queries.py:211-385]()

## Reasoning Memory Tools

These tools enable learning from past successful interactions and tool usage patterns.

**Similar Query Lookup**

The `find_similar_past_queries()` function finds past reasoning traces with similar tasks using vector similarity on task embeddings:

```python
traces = await ctx.deps.client.reasoning.get_similar_traces(
    task=current_query,
    limit=limit,
    success_only=True,
)
```
[examples/lennys-memory/backend/src/agent/tools.py:1245-1249]()

**Few-Shot Learning from Similar Tasks**

The `learn_from_similar_task()` function retrieves full reasoning traces including all steps, thoughts, actions, and observations [examples/lennys-memory/backend/src/agent/tools.py:1255-1310]().

Sources: [examples/lennys-memory/backend/src/agent/tools.py:1220-1366](), [src/neo4j_agent_memory/graph/queries.py:440-515]()

## Dynamic System Prompt

The agent uses a multi-part system prompt that combines a static base prompt with dynamic memory context injected at runtime.

Title: Dynamic Prompt Construction
```mermaid
graph TB
    subgraph "Static Base Prompt"
        BasePrompt["SYSTEM_PROMPT constant<br/>3-layer memory explanation<br/>Tool selection guide"]
    end
    
    subgraph "Dynamic Context Injection"
        Decorator["@agent.system_prompt<br/>add_memory_context()"]
        GetMemoryContext["ctx.deps.get_context()"]
        GetPreferences["client.long_term.search_preferences()"]
        GetSimilarTraces["client.reasoning.get_similar_traces()"]
    end
    
    subgraph "Final Prompt"
        Combined["Base + Dynamic Context<br/>Sent to OpenAI GPT-4o"]
    end
    
    BasePrompt --> Combined
    Decorator --> GetMemoryContext
    Decorator --> GetPreferences
    Decorator --> GetSimilarTraces
    
    GetMemoryContext --> Combined
    GetPreferences --> Combined
    GetSimilarTraces --> Combined
```

**Dynamic Context Decorator**

The `add_memory_context()` function is registered via `@agent.system_prompt` decorator to inject runtime context before each agent invocation [examples/lennys-memory/backend/src/agent/agent.py:291-346](). It injects:
1. **Conversation Memory**: Recent messages and entities [examples/lennys-memory/backend/src/agent/agent.py:304-306]()
2. **User Preferences**: Stored user preferences [examples/lennys-memory/backend/src/agent/agent.py:309-313]()
3. **Relevant Past Interactions**: Similar successful reasoning traces [examples/lennys-memory/backend/src/agent/agent.py:316-322]()

Sources: [examples/lennys-memory/backend/src/agent/agent.py:50-346]()

## Multi-Step Reasoning Strategy

The system prompt embeds a comprehensive retry and multi-tool strategy that guides the agent to be persistent and thorough.

**Retry Pattern Hierarchy**

The prompt defines a 5-step retry pattern when tools return no results [examples/lennys-memory/backend/src/agent/agent.py:82-88]():
1. **Try broader search terms**: "company culture" → "culture"
2. **Try different tools**: `tool_search_by_speaker` → `tool_search_podcast`
3. **Verify entity exists**: Use `tool_search_entities`
4. **Search episode directly**: Use `tool_search_episode` with guest name only
5. **Use semantic search**: Rephrase queries for vector-based tools

**Mandatory Requirements**

The prompt enforces strict rules:
- **NEVER** give up after a single tool call returns no results [examples/lennys-memory/backend/src/agent/agent.py:80-80]()
- **MUST** try at least 2-3 different approaches before concluding no information exists [examples/lennys-memory/backend/src/agent/agent.py:99-99]()

Sources: [examples/lennys-memory/backend/src/agent/agent.py:78-218]()

---

# Page: API Routes and SSE Streaming

# API Routes and SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/backend/src/agent/dependencies.py](examples/lennys-memory/backend/src/agent/dependencies.py)
- [examples/lennys-memory/backend/src/api/routes/chat.py](examples/lennys-memory/backend/src/api/routes/chat.py)
- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx)
- [examples/lennys-memory/frontend/src/hooks/useThreads.ts](examples/lennys-memory/frontend/src/hooks/useThreads.ts)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)

</details>



## Purpose and Scope

This document covers the FastAPI HTTP endpoints and Server-Sent Events (SSE) streaming implementation in the Lenny's Memory demo backend. It describes the `/chat` endpoint's real-time streaming architecture, memory-related API routes, thread management, and request/response schemas. For information about the agent's tools and capabilities, see [Agent System and Tools](#4.2.1). For frontend consumption of these APIs, see [Chat Interface](#4.3.1).

---

## API Route Organization

The backend exposes primary route modules organized by domain concern:

**Route Organization**

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["main.py<br/>FastAPI app instance"]
    end
    
    subgraph "Route Modules"
        ChatRouter["chat.py<br/>router: APIRouter"]
        MemoryRouter["memory.py<br/>router: APIRouter"]
        ThreadsRouter["threads.py<br/>router: APIRouter"]
    end
    
    subgraph "Chat Endpoints"
        PostChat["POST /chat<br/>EventSourceResponse"]
    end
    
    subgraph "Memory Endpoints"
        GetTraces["GET /memory/traces<br/>list reasoning traces"]
        GetTrace["GET /memory/traces/{id}<br/>get trace with steps"]
        GetToolStats["GET /memory/tool-stats<br/>tool usage statistics"]
        GetSimilar["GET /memory/similar-traces<br/>find similar past traces"]
        GetContext["GET /memory/context<br/>memory context display"]
        GetGraph["GET /memory/graph<br/>graph visualization"]
        GetEntities["GET /entities<br/>list entities"]
        GetTopEntities["GET /entities/top<br/>most mentioned"]
        GetEntityContext["GET /entities/{name}/context<br/>entity details"]
        GetRelated["GET /entities/related/{name}<br/>co-occurring entities"]
        GetPreferences["GET /preferences<br/>list user preferences"]
        PostPreference["POST /preferences<br/>add preference"]
    end
    
    subgraph "Thread Endpoints"
        GetThreads["GET /threads<br/>list threads"]
        PostThread["POST /threads<br/>create thread"]
        GetThread["GET /threads/{id}<br/>get thread + messages"]
        DeleteThread["DELETE /threads/{id}<br/>delete thread"]
        PatchThread["PATCH /threads/{id}<br/>update title"]
    end
    
    App --> ChatRouter
    App --> MemoryRouter
    App --> ThreadsRouter
    
    ChatRouter --> PostChat
    MemoryRouter --> GetTraces
    MemoryRouter --> GetTrace
    MemoryRouter --> GetToolStats
    MemoryRouter --> GetSimilar
    MemoryRouter --> GetContext
    MemoryRouter --> GetGraph
    MemoryRouter --> GetEntities
    MemoryRouter --> GetTopEntities
    MemoryRouter --> GetEntityContext
    MemoryRouter --> GetRelated
    MemoryRouter --> GetPreferences
    MemoryRouter --> PostPreference
    
    ThreadsRouter --> GetThreads
    ThreadsRouter --> PostThread
    ThreadsRouter --> GetThread
    ThreadsRouter --> DeleteThread
    ThreadsRouter --> PatchThread
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:31-31](), [examples/lennys-memory/backend/src/api/routes/memory.py:27-27](), [examples/lennys-memory/backend/src/api/routes/threads.py:16-16]()

---

## Chat Endpoint and SSE Streaming

### Endpoint Specification

The `/chat` endpoint implements Server-Sent Events (SSE) streaming to provide real-time token-by-token responses with tool execution visibility.

| Property | Value |
|----------|-------|
| Method | `POST` |
| Path | `/chat` |
| Content-Type | Request: `application/json`<br/>Response: `text/event-stream` |
| Response Type | `EventSourceResponse` (SSE) |

**Request Schema** ([ChatRequest]):

```python
{
  "thread_id": str,           # conversation session ID
  "message": str,             # user's message
  "memory_enabled": bool      # default: True
}
```

**Response Events** (SSE stream):

| Event Type | Fields | Description |
|------------|--------|-------------|
| `token` | `content: str` | Single token from streaming LLM response |
| `tool_call` | `id: str`<br/>`name: str`<br/>`args: dict` | Agent invoked a tool with arguments |
| `tool_result` | `id: str`<br/>`name: str`<br/>`result: Any`<br/>`duration_ms: int` | Tool execution completed with result |
| `done` | `message_id: str`<br/>`trace_id: str` | Stream completed successfully |
| `error` | `message: str` | Error occurred during processing |

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:177-180](), [examples/lennys-memory/backend/src/api/schemas.py:10-16](), [examples/lennys-memory/frontend/src/lib/types.ts:69-105]()

---

### SSE Streaming Architecture

**Complete Chat Request Flow**

```mermaid
sequenceDiagram
    participant C as "Frontend<br/>streamChat()"
    participant API as "POST /chat<br/>router.post"
    participant Stream as "stream_chat_response()"
    participant Agent as "PydanticAI Agent<br/>run_stream()"
    participant Memory as "MemoryClient"
    participant Neo4j as "Neo4j Database"
    
    C->>API: POST /chat<br/>{thread_id, message}
    API->>Stream: EventSourceResponse(<br/>stream_chat_response())
    
    rect rgb(240, 240, 240)
        note over Stream,Memory: Pre-streaming Setup
        Stream->>Memory: get_conversation_history(<br/>session_id, limit=20)
        Memory->>Neo4j: MATCH conversation messages
        Neo4j-->>Memory: Past messages
        Memory-->>Stream: List[ModelRequest|ModelResponse]
        
        Stream->>Memory: short_term.add_message(<br/>USER, content)
        Memory->>Neo4j: CREATE Message node
        
        Stream->>Stream: extract_and_store_preferences()
        Stream->>Memory: long_term.add_preference() if detected
        
        Stream->>Memory: reasoning.start_trace(<br/>session_id, task)
        Memory->>Neo4j: CREATE ReasoningTrace
        Neo4j-->>Memory: trace_id
    end
    
    Stream->>Agent: run_stream(<br/>message, deps, message_history)
    
    loop Token Streaming
        Agent->>Agent: LLM generates token
        Agent-->>Stream: text delta
        Stream->>C: SSE: {"type":"token","content":"..."}
    end
    
    alt Tool Call Required
        Agent->>Agent: LLM requests tool
        Agent-->>Stream: ToolCallPart(name, args)
        Stream->>Memory: reasoning.add_step(<br/>thought, action)
        Memory->>Neo4j: CREATE ReasoningStep
        Stream->>C: SSE: {"type":"tool_call",<br/>"name":"...", "args":{...}}
        
        Agent->>Memory: Execute Tool (via AgentDeps)
        Memory->>Neo4j: Cypher query
        Neo4j-->>Memory: results
        Memory-->>Agent: tool result
        
        Agent-->>Stream: ToolReturnPart(result)
        Stream->>Memory: reasoning.record_tool_call(<br/>status, duration_ms)
        Memory->>Neo4j: CREATE ToolCall node
        Stream->>C: SSE: {"type":"tool_result",<br/>"result":{...}, "duration_ms":123}
    end
    
    Agent-->>Stream: final response
    Stream->>Memory: short_term.add_message(<br/>ASSISTANT, response)
    Stream->>Memory: reasoning.complete_trace(<br/>outcome, success=True)
    Memory->>Neo4j: UPDATE ReasoningTrace
    
    Stream->>C: SSE: {"type":"done",<br/>"trace_id":"..."}
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:177-398](), [examples/lennys-memory/frontend/src/lib/api.ts:237-263]()

---

### Streaming Implementation Details

**Message History Conversion**

The `get_conversation_history()` function converts Neo4j `Message` nodes to PydanticAI message format for context:

```python
# Converts to List[ModelRequest | ModelResponse]
# - MessageRole.USER -> ModelRequest with UserPromptPart
# - MessageRole.ASSISTANT -> ModelResponse with TextPart
```

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:79-118]()

**Tool Call Tracking**

Each tool invocation is tracked with timing and status:

```python
# Tool call flow:
# 1. ToolCallPart detected -> record start_time
# 2. Create ReasoningStep with thought/action
# 3. ToolReturnPart received -> calculate duration_ms
# 4. Record ToolCall with status (SUCCESS/ERROR)
# 5. Emit tool_result event with duration
```

The implementation uses a dictionary to track start times: `tool_call_start_times: dict[str, float]` maps `tool_call_id` to `time.time()` values.

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:190-357]()

**Preference Extraction**

The system automatically detects and stores user preferences from messages using `PREFERENCE_INDICATORS`:

| Category | Indicators |
|----------|------------|
| `format` | "format", "summary", "summaries", "bullet", "concise", "brief", "detailed" |
| `content` | "topic", "subject", "podcast", "episode", "guest" |
| `topics` | "product", "growth", "startup", "leadership", "career", "mental health" |
| `general` | All other preference indicators |

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:56-174]()

**Error Handling**

Errors during streaming are handled gracefully:
- Exceptions are caught and emitted as `{"type": "error", "message": "..."}` events.
- The reasoning trace is marked with `success=False` and includes error details.
- The stream terminates after the error event.

Sources: [examples/lennys-memory/backend/src/api/routes/chat.py:370-397]()

---

## Memory API Routes

### Reasoning Memory Endpoints

**List Reasoning Traces**

```
GET /memory/traces
Query Parameters:
  - thread_id: str | None          # filter by session
  - limit: int = 50                # max results
  - offset: int = 0                # pagination
  - success_only: bool | None      # filter by outcome
```

Uses the optimized `memory.reasoning.list_traces()` API for efficient listing with filtering and pagination.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:35-85]()

**Get Trace Details**

```
GET /memory/traces/{trace_id}
Returns: ReasoningTraceResponse with full steps and tool_calls
```

Returns complete trace including all `ReasoningStep` nodes and associated `ToolCall` nodes with their status and execution duration.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:88-144]()

**Tool Statistics**

```
GET /memory/tool-stats
Returns: list[ToolStatsResponse]
```

Returns aggregated statistics for each tool including success rate, average duration, and total call count using the `memory.reasoning.get_tool_stats()` API.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:147-175]()

**Find Similar Traces**

```
GET /memory/similar-traces
Query Parameters:
  - task: str                      # task description to find similar traces for
  - limit: int = 5                 # max results
  - success_only: bool = True      # only return successful traces
```

Uses vector similarity to find past successful reasoning traces that match the semantic intent of the provided task.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:178-215]()

---

### Entity and Knowledge Graph Endpoints

**Memory Context**

```
GET /memory/context
Query Parameters:
  - thread_id: str | None          # conversation scope
  - query: str | None              # semantic search query
```

Returns `MemoryContext` combining recent messages, relevant preferences, and entities mentioned in the conversation or matching the query.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:218-360]()

**List Entities**

```
GET /entities
Query Parameters:
  - type: str | None               # filter by PERSON, ORGANIZATION, etc.
  - query: str | None              # semantic search
```

Returns a list of entities matching filters or query, including Wikipedia enrichment data if available.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:440-478]()

**Top Entities**

```
GET /entities/top
Query Parameters:
  - entity_type: str | None        # filter by type
  - limit: int = 10                # max results
```

Returns most mentioned entities across all data sources, ordered by mention count.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:481-532]()

---

### Graph Visualization Endpoint

**Get Memory Graph**

```
GET /memory/graph
Query Parameters:
  - memory_types: str | None       # "short_term,long_term,reasoning"
  - session_id: str | None         # conversation filter
  - episode_session_ids: str | None # podcast sessions
  - limit: int = 1000              # max nodes
```

Returns `MemoryGraph` with `nodes` and `relationships`. If `session_id` is provided, it prioritizes the conversation chain and mentioned entities.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:684-820]()

---

## Thread Management Routes

Thread routes manage user conversation threads in-memory, distinct from podcast transcript sessions stored in Neo4j.

**Thread Storage Architecture**

```mermaid
graph LR
    subgraph "In-Memory Storage"
        ThreadDict["_threads: dict[str, dict]<br/>Thread metadata"]
    end
    
    subgraph "Neo4j Storage"
        ConvNodes["Conversation nodes<br/>session_id"]
        MsgNodes["Message nodes<br/>ShortTermMemory"]
    end
    
    subgraph "Thread Endpoints"
        ListThreads["GET /threads<br/>list_threads()"]
        CreateThread["POST /threads<br/>create_thread()"]
        GetThread["GET /threads/{id}<br/>get_thread()"]
        DeleteThread["DELETE /threads/{id}<br/>delete_thread()"]
    end
    
    CreateThread --> ThreadDict
    ListThreads --> ThreadDict
    GetThread --> ThreadDict
    GetThread --> ConvNodes
    DeleteThread --> ThreadDict
    DeleteThread --> MsgNodes
```

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:19-238]()

**List Threads**

```
GET /threads
```

Returns only user-created threads stored in the `_threads` dictionary to avoid loading all podcast data sessions.

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:45-73]()

**Get Thread**

```
GET /threads/{thread_id}
```

Checks `_threads` first, then falls back to Neo4j via `memory.short_term.get_conversation(thread_id)` to support viewing loaded transcripts.

Sources: [examples/lennys-memory/backend/src/api/routes/threads.py:102-159]()

---

## Request/Response Schemas

All API endpoints use Pydantic models for validation and serialization, defined in `schemas.py`.

**Core Schema Categories**

| Category | Primary Model | Purpose |
|----------|---------------|---------|
| Chat | `ChatRequest` | Request for `/chat` endpoint |
| Threads | `ThreadSummary` | Metadata for thread listing |
| Memory | `MemoryContext` | Combined context for UI display |
| Reasoning | `ReasoningTraceResponse` | Full execution trace for debugging |
| Graph | `MemoryGraph` | Nodes and edges for NVL visualization |
| Location | `LocationEntity` | Geocoded data for Map view |

Sources: [examples/lennys-memory/backend/src/api/schemas.py:1-220]()

---

## Performance Considerations

**Query Optimizations**

- **Tool Stats**: Uses pre-aggregated statistics on `Tool` nodes for fast retrieval via `memory.reasoning.get_tool_stats()`.
- **Thread Listing**: Limited to in-memory user threads to avoid scanning 300+ podcast sessions in Neo4j.
- **Graph Visualization**: Limits node count (default 1000) and allows filtering by memory type to maintain frontend performance.

Sources: [examples/lennys-memory/backend/src/api/routes/memory.py:147-175](), [examples/lennys-memory/backend/src/api/routes/threads.py:45-73](), [examples/lennys-memory/backend/src/api/routes/memory.py:684-820]()

---

# Page: Data Ingestion Pipeline

# Data Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/lennys-memory/Makefile](examples/lennys-memory/Makefile)
- [examples/lennys-memory/backend/src/api/routes/threads.py](examples/lennys-memory/backend/src/api/routes/threads.py)
- [examples/lennys-memory/backend/uv.lock](examples/lennys-memory/backend/uv.lock)
- [examples/lennys-memory/frontend/src/components/chat/cards/index.ts](examples/lennys-memory/frontend/src/components/chat/cards/index.ts)
- [examples/lennys-memory/scripts/backfill_embeddings.py](examples/lennys-memory/scripts/backfill_embeddings.py)
- [examples/lennys-memory/scripts/backfill_relationships.py](examples/lennys-memory/scripts/backfill_relationships.py)
- [examples/lennys-memory/scripts/enrich_entities.py](examples/lennys-memory/scripts/enrich_entities.py)
- [examples/lennys-memory/scripts/load_transcripts.py](examples/lennys-memory/scripts/load_transcripts.py)
- [tests/examples/test_no_phantom_methods.py](tests/examples/test_no_phantom_methods.py)

</details>



## Purpose and Scope

This document describes the data ingestion pipeline for Lenny's Memory demo application, which loads 299 podcast transcript files into the Neo4j graph database through the `neo4j-agent-memory` library. The pipeline handles transcript parsing, batch message insertion, entity extraction, relationship extraction, and post-processing enrichment.

For information about the agent system that queries this data, see [Agent System and Tools](#4.2.1). For details on the API endpoints that expose this data, see [API Routes and SSE Streaming](#4.2.2).

## Pipeline Architecture

The ingestion pipeline consists of three main stages:

```mermaid
graph TB
    subgraph "Stage 1: Transcript Loading"
        TranscriptFiles["Transcript Files<br/>data/*.txt"]
        ParseTranscript["parse_transcript()<br/>Parse speaker turns"]
        CreateSession["Session ID Generation<br/>lenny-podcast-{slug}"]
        BatchInsert["add_messages_batch()<br/>ShortTermMemory"]
        
        TranscriptFiles --> ParseTranscript
        ParseTranscript --> CreateSession
        CreateSession --> BatchInsert
    end
    
    subgraph "Stage 2: Entity Processing"
        ExtractEntities["ExtractionPipeline<br/>spaCy → GLiNER → LLM"]
        ExtractRelations["GLiREL<br/>Relationship Extraction"]
        StoreEntities["LongTermMemory<br/>add_entity()"]
        StoreRelations["RELATED_TO<br/>Relationships"]
        LinkMessages["MENTIONS<br/>Relationships"]
        
        BatchInsert --> ExtractEntities
        BatchInsert --> ExtractRelations
        ExtractEntities --> StoreEntities
        ExtractRelations --> StoreRelations
        StoreEntities --> LinkMessages
    end
    
    subgraph "Stage 3: Post-Processing"
        EnrichScript["enrich_entities.py<br/>Wikipedia/Wikimedia"]
        GeocodeScript["geocode_locations.py<br/>Nominatim/Google"]
        BackfillRel["backfill_relationships.py<br/>GLiREL Retrospective"]
        BackfillEmb["backfill_embeddings.py<br/>Vector Indexing"]
        
        StoreEntities --> EnrichScript
        StoreEntities --> GeocodeScript
        StoreEntities --> BackfillEmb
        StoreRelations --> BackfillRel
    end
    
    subgraph "Neo4j Database"
        Conversations["(Conversation)<br/>FIRST_MESSAGE chain"]
        Messages["(Message)<br/>NEXT_MESSAGE chain"]
        Entities["(Entity)<br/>POLE+O Labels"]
        Relations["RELATED_TO<br/>relation_type, confidence"]
    end
    
    BatchInsert --> Conversations
    BatchInsert --> Messages
    StoreEntities --> Entities
    LinkMessages --> Messages
    LinkMessages --> Entities
    StoreRelations --> Relations
    EnrichScript --> Entities
    GeocodeScript --> Entities
    BackfillEmb --> Entities
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:1-11]() [examples/lennys-memory/scripts/backfill_relationships.py:1-16]() [examples/lennys-memory/scripts/backfill_embeddings.py:1-9]() [examples/lennys-memory/scripts/enrich_entities.py:1-16]()

## Transcript File Format

Transcript files use a structured text format with speaker attribution and timestamps:

```
Speaker Name (HH:MM:SS):
Content of the speaker's turn...

(HH:MM:SS):
Continuation of same speaker...

Next Speaker (HH:MM:SS):
Different speaker's content...
```

The `parse_transcript()` function parses this format into `SpeakerTurn` objects:

| Field | Description | Example |
|-------|-------------|---------|
| `speaker` | Speaker name from file | `"Lenny"`, `"Brian Chesky"` |
| `timestamp` | Episode timestamp | `"01:23:45"` |
| `content` | Turn content | Multi-line text |
| `episode_guest` | Guest name from filename | `"Brian Chesky"` |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:359-419]()

## Main Loading Script: `load_transcripts.py`

### Core Functions

```mermaid
graph LR
    main["main()<br/>CLI Entry Point"]
    setup["setup_database_schema()<br/>Create indexes"]
    checkExisting["check_sessions_exist_batch()<br/>Resume capability"]
    loadTranscript["load_transcript()<br/>Process single file"]
    parseTranscript["parse_transcript()<br/>Extract turns"]
    batchInsert["add_messages_batch()<br/>Bulk insert"]
    
    main --> setup
    main --> checkExisting
    main --> loadTranscript
    loadTranscript --> parseTranscript
    loadTranscript --> batchInsert
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:471-563]()

### Loading Workflow

The `load_transcript()` function processes a single transcript file:

1. **Parse File**: Extract `SpeakerTurn` objects with `parse_transcript()` [examples/lennys-memory/scripts/load_transcripts.py:496-501]()
2. **Generate Session ID**: Create slug from filename (`lenny-podcast-{slugify(guest_name)}`) [examples/lennys-memory/scripts/load_transcripts.py:504-505]()
3. **Build Message Batch**: Convert turns to message dicts with metadata [examples/lennys-memory/scripts/load_transcripts.py:507-522]()
4. **Batch Insert**: Call `memory.short_term.add_messages_batch()` with retry logic [examples/lennys-memory/scripts/load_transcripts.py:540-561]()
5. **Progress Tracking**: Report progress via callback [examples/lennys-memory/scripts/load_transcripts.py:563]()

**Message Metadata Structure:**

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `episode_guest` | Guest identification | `"Brian Chesky"` |
| `speaker` | Speaker name | `"Lenny"` |
| `timestamp` | Episode time | `"01:23:45"` |
| `source` | Data source identifier | `"lenny_podcast"` |
| `turn_index` | Turn sequence number | `42` |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:507-522]()

### Concurrent Loading Strategy

The script processes multiple transcripts concurrently using `asyncio.Semaphore`:

```mermaid
graph TB
    Semaphore["asyncio.Semaphore(concurrency)<br/>Default: 3 concurrent"]
    Queue["Queue of Transcript Files"]
    Worker1["Worker 1<br/>load_transcript()"]
    Worker2["Worker 2<br/>load_transcript()"]
    Worker3["Worker 3<br/>load_transcript()"]
    Progress["ProgressBar<br/>Real-time ETA"]
    
    Queue --> Semaphore
    Semaphore --> Worker1
    Semaphore --> Worker2
    Semaphore --> Worker3
    Worker1 --> Progress
    Worker2 --> Progress
    Worker3 --> Progress
```

**Concurrency Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--concurrency` | 3 | Max parallel transcript loaders [examples/lennys-memory/scripts/load_transcripts.py:843]() |
| `--batch-size` | 100 | Messages per Neo4j batch [examples/lennys-memory/scripts/load_transcripts.py:840]() |
| `max_retries` | 3 | Retry attempts for failures [examples/lennys-memory/scripts/load_transcripts.py:493]() |

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:565-800]()

### Progress Tracking

The `ProgressBar` class provides real-time feedback with buffered logging to prevent display disruption [examples/lennys-memory/scripts/load_transcripts.py:100-110]().

```python
# From load_transcripts.py:226-325
class ProgressBar:
    def __init__(
        self,
        total: int,
        prefix: str = "",
        width: int = 30,
        show_eta: bool = True,
    )
    
    def update(self, current: int | None = None, suffix: str = "") -> None
    def finish(self, message: str = "") -> None
    def set_status(self, status: str) -> None
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:226-325]()

## Command-Line Options

### Ingestion Commands (Makefile)

The `Makefile` provides high-level aliases for the complex script arguments:

| Command | Action |
|---------|--------|
| `make load-sample` | Loads 5 sample transcripts [examples/lennys-memory/Makefile:57-60]() |
| `make load-full` | Loads all 299 transcripts [examples/lennys-memory/Makefile:63-65]() |
| `make load-fast` | Loads without entity extraction [examples/lennys-memory/Makefile:68-71]() |
| `make load-resume` | Skips already loaded transcripts [examples/lennys-memory/Makefile:74-77]() |
| `make extract-entities` | Runs extraction on existing sessions [examples/lennys-memory/Makefile:86-89]() |

**Sources:** [examples/lennys-memory/Makefile:56-90]()

### Resume Capability

The `--resume` flag uses `check_sessions_exist_batch()` to skip loaded transcripts:

```python
# From load_transcripts.py:436-468
async def check_sessions_exist_batch(
    memory: MemoryClient, 
    session_ids: list[str]
) -> set[str]:
    """Check which sessions exist via batch query."""
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:436-468]()

## Post-Processing Workflows

### 1. Entity Enrichment (`enrich_entities.py`)

Fetches descriptions, Wikipedia URLs, and images from Wikipedia/Wikimedia. It includes rate limiting (default 2 req/sec) to respect Wikimedia ToS [examples/lennys-memory/scripts/enrich_entities.py:11-16]().

| Feature | Implementation |
|---------|----------------|
| **Provider** | `WikimediaProvider` [examples/lennys-memory/scripts/enrich_entities.py:33]() |
| **Status** | `get_enrichment_status()` [examples/lennys-memory/scripts/enrich_entities.py:189-211]() |
| **Storage** | `update_entity_enrichment()` [examples/lennys-memory/scripts/enrich_entities.py:214-244]() |

**Sources:** [examples/lennys-memory/scripts/enrich_entities.py:18-244]()

### 2. Relationship Backfilling (`backfill_relationships.py`)

Extracts `RELATED_TO` relationships between existing entities using GLiREL. This is critical for building the knowledge graph structure after the initial flat message load [examples/lennys-memory/scripts/backfill_relationships.py:2-16]().

| Query Type | Cypher Implementation |
|------------|----------------------|
| **Source Messages** | `GET_MESSAGES_WITHOUT_RELATIONSHIPS` [examples/lennys-memory/scripts/backfill_relationships.py:116-139]() |
| **Stats** | `GET_RELATIONSHIP_STATS` [examples/lennys-memory/scripts/backfill_relationships.py:161-166]() |
| **Creation** | `CREATE_ENTITY_RELATION_BY_ID` [examples/lennys-memory/scripts/backfill_relationships.py:238]() |

**Sources:** [examples/lennys-memory/scripts/backfill_relationships.py:98-240]()

### 3. Embedding Backfill (`backfill_embeddings.py`)

Generates vector embeddings for entities to enable semantic search [examples/lennys-memory/scripts/backfill_embeddings.py:2-6]().

- **Text Source**: Combines `name` and `description` for the embedding vector [examples/lennys-memory/scripts/backfill_embeddings.py:138-140]().
- **Batching**: Processes in configurable batches (default 100) [examples/lennys-memory/scripts/backfill_embeddings.py:91]().
- **Update**: Uses `UPDATE_ENTITY_EMBEDDING` query [examples/lennys-memory/scripts/backfill_embeddings.py:146-149]().

**Sources:** [examples/lennys-memory/scripts/backfill_embeddings.py:89-175]()

## Error Handling and Retry Logic

The pipeline implements exponential backoff for Neo4j operations:

```python
# From load_transcripts.py:540-561
for attempt in range(max_retries):
    try:
        await memory.short_term.add_messages_batch(...)
        return stats
    except Exception as e:
        if attempt < max_retries - 1:
            wait_time = 2**attempt  # Exponential backoff
            await asyncio.sleep(wait_time)
```

**Sources:** [examples/lennys-memory/scripts/load_transcripts.py:540-561]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/frontend/package-lock.json](examples/lennys-memory/frontend/package-lock.json)
- [examples/lennys-memory/frontend/package.json](examples/lennys-memory/frontend/package.json)
- [examples/lennys-memory/frontend/public/favicon.svg](examples/lennys-memory/frontend/public/favicon.svg)
- [examples/lennys-memory/frontend/src/app/layout.tsx](examples/lennys-memory/frontend/src/app/layout.tsx)
- [examples/lennys-memory/frontend/src/app/page.tsx](examples/lennys-memory/frontend/src/app/page.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx](examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx)
- [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx](examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx)
- [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx](examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx)
- [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx](examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx)
- [examples/lennys-memory/frontend/src/components/ui/provider.tsx](examples/lennys-memory/frontend/src/components/ui/provider.tsx)
- [examples/lennys-memory/frontend/tsconfig.tsbuildinfo](examples/lennys-memory/frontend/tsconfig.tsbuildinfo)

</details>



## Purpose and Scope

This document provides an overview of the Next.js 14 frontend application that serves as the user interface for the Lenny's Memory demo. It covers the component architecture, routing structure, state management patterns, and integration with the FastAPI backend. For detailed information about specific UI subsystems, see:
- Chat interface implementation and SSE streaming: [Chat Interface](#4.3.1)
- Tool result visualizations (maps, graphs, data tables): [Visualization Components](#4.3.2)
- Layout structure and theming system: [Layout and Styling System](#4.3.3)

For backend API endpoints that this frontend consumes, see [API Routes and SSE Streaming](#4.2.2).

---

## Technology Stack

The frontend is built with the following technologies and libraries:

| Category | Technology | Purpose |
|----------|-----------|---------|
| Framework | Next.js 14.2 | React framework with App Router |
| UI Library | React 18.3 | Component library |
| Component Library | Chakra UI 3.2 | Design system and UI components |
| Styling | Emotion | CSS-in-JS styling |
| Icons | react-icons 5.3 | Icon library (Lucide icons) |
| Map Visualization | Leaflet 1.9.4 + react-leaflet 4.2.1 | Interactive maps |
| Graph Visualization | @neo4j-nvl/react 1.0.0 | Neo4j graph rendering |
| Markdown Rendering | react-markdown 9.0 | Agent response formatting |
| Analytics | @vercel/analytics 1.6.1 | Usage tracking |
| Geospatial | @turf/turf 7.0 | Location calculations |
| Theme Management | next-themes 0.4.0 | Dark/light mode support |

**Sources:** [examples/lennys-memory/frontend/package.json:11-31]()

---

## Application Architecture

### Component Hierarchy

The application follows a three-layer component architecture:

```mermaid
graph TB
    subgraph "App Layer"
        RootLayout["RootLayout<br/>layout.tsx<br/>Fonts + Provider"]
        HomePage["Home<br/>page.tsx<br/>Main Route"]
    end
    
    subgraph "Layout Components"
        AppLayout["AppLayout<br/>Sidebar + Main Area"]
        Sidebar["Sidebar<br/>Conversations + Quick Start"]
        MemoryPanel["MemoryContextPanel<br/>Agent Configuration"]
    end
    
    subgraph "Chat Components"
        ChatContainer["ChatContainer<br/>Messages + Input"]
        MessageList["MessageList<br/>Message Rendering"]
        PromptInput["PromptInput<br/>User Input Field"]
    end
    
    subgraph "Visualization Components"
        ToolCards["Tool Result Cards"]
        MapCard["MapCard<br/>Leaflet Maps"]
        GraphCard["GraphCard<br/>Neo4j NVL"]
        DataCard["DataCard<br/>Tabular Data"]
        EntityCard["EntityCard<br/>Wikipedia Panel"]
        StatsCard["StatsCard<br/>Metrics Grid"]
        MemoryGraphCard["MemoryGraphCard<br/>Vector + Graph"]
    end
    
    subgraph "Hooks Layer"
        useChat["useChat<br/>Message State + SSE"]
        useQuickStart["useQuickStart<br/>Suggestions"]
    end
    
    subgraph "Backend"
        FastAPI["FastAPI Server<br/>/chat, /threads, /memory"]
    end
    
    RootLayout --> HomePage
    HomePage --> AppLayout
    HomePage --> ChatContainer
    HomePage --> MemoryPanel
    
    AppLayout --> Sidebar
    
    ChatContainer --> MessageList
    ChatContainer --> PromptInput
    
    MessageList --> ToolCards
    ToolCards --> MapCard
    ToolCards --> GraphCard
    ToolCards --> DataCard
    ToolCards --> EntityCard
    ToolCards --> StatsCard
    ToolCards --> MemoryGraphCard
    
    HomePage --> useChat
    HomePage --> useQuickStart
    
    useChat --> FastAPI
    useQuickStart --> FastAPI
```

**Sources:** [examples/lennys-memory/frontend/src/app/page.tsx:1-87](), [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:34-275](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:64-263]()

---

## Page Structure and Routing

The application uses Next.js 14 App Router with a single-page architecture:

```mermaid
graph LR
    subgraph "Route Structure"
        Root["/"]
        
        subgraph "page.tsx"
            HomeComponent["Home Component"]
        end
        
        subgraph "layout.tsx"
            RootLayout["RootLayout<br/>HTML + Body"]
            Provider["Provider<br/>ChakraProvider + ThemeProvider"]
        end
    end
    
    subgraph "Global Configuration"
        Metadata["metadata<br/>title, description, icons"]
        Fonts["Google Fonts<br/>Syne, Public Sans, JetBrains Mono"]
        Analytics["Vercel Analytics"]
    end
    
    Root --> RootLayout
    RootLayout --> Provider
    Provider --> HomeComponent
    
    RootLayout --> Fonts
    RootLayout --> Metadata
    RootLayout --> Analytics
```

### Root Layout Configuration

The root layout establishes global configuration:

| Element | Implementation | Purpose |
|---------|---------------|---------|
| Fonts | `Syne` (headings) | Neo4j Labs brand font |
| Fonts | `Public_Sans` (body) | Body text font |
| Fonts | `JetBrains_Mono` (code) | Monospace font for code |
| Theme Provider | `next-themes` | Dark/light mode support |
| UI Provider | `ChakraProvider` with `neo4jLabsSystem` | Component styling system |
| Analytics | Vercel Analytics | Usage tracking |
| Hydration | `suppressHydrationWarning` | Prevents theme mismatch |

**Sources:** [examples/lennys-memory/frontend/src/app/layout.tsx:7-50](), [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-15]()

---

## Main Page Component Flow

The `page.tsx` component orchestrates the entire application:

```mermaid
sequenceDiagram
    participant User
    participant HomePage as "Home Component<br/>page.tsx"
    participant useChat as "useChat Hook"
    participant useQuickStart as "useQuickStart Hook"
    participant AppLayout
    participant ChatContainer
    participant MemoryPanel as "MemoryContextPanel"
    
    User->>HomePage: Load application
    HomePage->>useChat: Initialize chat state
    useChat-->>HomePage: {messages, isStreaming, sendMessage}
    
    HomePage->>useQuickStart: Fetch suggestions
    useQuickStart-->>HomePage: {suggestions, isLoading}
    
    HomePage->>AppLayout: Render with Sidebar
    AppLayout-->>User: Show conversations + quick start
    
    HomePage->>ChatContainer: Render messages
    ChatContainer-->>User: Show chat interface
    
    HomePage->>MemoryPanel: Render agent config
    MemoryPanel-->>User: Show tools + capabilities
    
    User->>HomePage: Select suggestion
    HomePage->>useChat: startNewConversation(message)
    useChat->>ChatContainer: Update messages
    ChatContainer-->>User: Display response
    
    User->>HomePage: Click mobile FAB
    HomePage->>MemoryPanel: setMobileConfigOpen(true)
    MemoryPanel-->>User: Show drawer
```

### State Management

The main page manages three types of state:

1. **Chat State** (via `useChat` hook):
   - `messages`: Array of conversation messages
   - `threadId`: Current conversation session ID
   - `isStreaming`: Server-Sent Events streaming status
   - `error`: Error message display
   - `sendMessage()`: Send user message
   - `startNewConversation()`: Reset conversation

2. **Quick Start State** (via `useQuickStart` hook):
   - `suggestions`: Array of previous conversation starters
   - `isLoading`: Loading indicator for suggestions

3. **UI State** (local component state):
   - `mobileConfigOpen`: Mobile drawer visibility for agent configuration

**Sources:** [examples/lennys-memory/frontend/src/app/page.tsx:13-86]()

---

## Core Components

### ChatContainer

The `ChatContainer` component is the central UI element that manages the chat experience:

```mermaid
graph TB
    subgraph "ChatContainer Props"
        messages["messages: Message[]"]
        isStreaming["isStreaming: boolean"]
        error["error: string | null"]
        onSendMessage["onSendMessage: (content) => void"]
    end
    
    subgraph "ChatContainer Layout"
        ErrorAlert["Error Display<br/>Alert with dismiss"]
        MessagesArea["Messages Area<br/>Scrollable container"]
        InputArea["Input Area<br/>Fixed bottom"]
    end
    
    subgraph "Empty State"
        WelcomeIcon["Brain Icon<br/>LuBrain"]
        WelcomeText["Ask about Lenny's Podcast"]
        SuggestedPrompts["6 Suggested Prompts<br/>2x3 or 2x2 grid"]
    end
    
    subgraph "Active State"
        MessageList["MessageList Component<br/>Renders all messages"]
    end
    
    subgraph "User Input"
        PromptInput["PromptInput Component<br/>Text area + send button"]
    end
    
    messages --> MessagesArea
    isStreaming --> MessagesArea
    error --> ErrorAlert
    
    MessagesArea --> EmptyCheck{messages.length == 0}
    EmptyCheck -->|Yes| WelcomeIcon
    EmptyCheck -->|Yes| WelcomeText
    EmptyCheck -->|Yes| SuggestedPrompts
    EmptyCheck -->|No| MessageList
    
    InputArea --> PromptInput
    PromptInput --> onSendMessage
```

#### Suggested Prompts

The component includes six pre-configured prompts that demonstrate different features:

| Prompt Title | Query | Showcases |
|--------------|-------|-----------|
| Explore a Topic | "Use memory graph search to explore..." | MemoryGraphCard (vector + graph) |
| Who is Brian Chesky? | "Tell me about Brian Chesky" | EntityCard (Wikipedia enrichment) |
| Top Companies | "What are the most mentioned companies..." | StatsCard (bar visualization) |
| Related Entities | "What entities are related to Airbnb?" | GraphCard (NVL visualization) |
| Speaker Quotes | "What did Brian Chesky say about..." | DataCard (transcript results) |
| Map View | "Show me locations mentioned..." | MapCard (geographic visualization) |

**Sources:** [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:21-263]()

### Sidebar

The `Sidebar` component provides navigation and conversation management:

```mermaid
graph TB
    subgraph "Sidebar Props"
        suggestions["suggestions: QuickStartSuggestion[]"]
        isLoading["isLoading: boolean"]
        onNewConversation["onNewConversation: () => void"]
        onSelectSuggestion["onSelectSuggestion: (suggestion) => void"]
        hasActiveConversation["hasActiveConversation: boolean"]
    end
    
    subgraph "Sidebar Sections"
        Header["Conversations Header<br/>LuMessageSquare icon"]
        NewButton["New Conversation Button<br/>Solid or Outline based on active state"]
        QuickStart["Quick Start Section<br/>LuSparkles icon"]
        Suggestions["Suggestion Cards<br/>Clickable list"]
        Footer["Branding Footer<br/>Neo4j + Lenny's links"]
    end
    
    subgraph "Loading State"
        Skeletons["5 Loading Skeletons<br/>60px height"]
    end
    
    subgraph "Empty State"
        EmptyMessage["No previous conversations yet"]
    end
    
    suggestions --> isLoadingCheck{isLoading}
    isLoadingCheck -->|Yes| Skeletons
    isLoadingCheck -->|No| lengthCheck{suggestions.length}
    lengthCheck -->|0| EmptyMessage
    lengthCheck -->|>0| Suggestions
    
    Suggestions --> onSelectSuggestion
    NewButton --> onNewConversation
```

#### Footer Links

The sidebar footer contains branding and resource links:

| Link | URL | Purpose |
|------|-----|---------|
| @neo4j-labs/agent-memory | github.com/neo4j-labs/agent-memory | Library repository |
| Neo4j | neo4j.com | Neo4j website |
| Lenny's Podcast | lennysnewsletter.com/podcast | Original podcast |

**Sources:** [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:53-275]()

---

## MemoryContextPanel

The `MemoryContextPanel` displays the agent's configuration and capabilities in an expandable accordion:

```mermaid
graph TB
    subgraph "Agent Configuration Display"
        Capabilities["Agent Capabilities Accordion<br/>4 capability cards"]
        Tools["Available Tools Accordion<br/>19 tools in 4 categories"]
        Cards["Tool Call Cards Accordion<br/>7 visualization card types"]
    end
    
    subgraph "Agent Capabilities"
        MultiStep["Multi-step Reasoning<br/>Plans complex queries"]
        ConvMemory["Conversation Memory<br/>Maintains thread context"]
        Preferences["Preference Learning<br/>Adapts to user settings"]
        KnowledgeGraph["Knowledge Graph<br/>Queries Neo4j entities"]
    end
    
    subgraph "Tool Categories"
        PodcastTools["Podcast Search (6)<br/>search_podcast, list_speakers, etc."]
        EntityTools["Entity Queries (4)<br/>search_entities, get_entity_context, etc."]
        LocationTools["Location Analysis (6)<br/>search_locations, find_locations_near, etc."]
        MemoryTools["Memory & Preferences (5)<br/>memory_graph_search, get_user_preferences, etc."]
    end
    
    subgraph "Visualization Cards"
        MapCard["MapCard - Leaflet maps"]
        DataCard["DataCard - Tables"]
        StatsCard["StatsCard - Metrics"]
        EntityCard["EntityCard - Wikipedia"]
        GraphCard["GraphCard - Neo4j NVL"]
        MemoryGraphCard["MemoryGraphCard - Vector + Graph"]
        RawJsonCard["RawJsonCard - Fallback JSON"]
    end
    
    Capabilities --> MultiStep
    Capabilities --> ConvMemory
    Capabilities --> Preferences
    Capabilities --> KnowledgeGraph
    
    Tools --> PodcastTools
    Tools --> EntityTools
    Tools --> LocationTools
    Tools --> MemoryTools
    
    Cards --> MapCard
    Cards --> DataCard
    Cards --> StatsCard
    Cards --> EntityCard
    Cards --> GraphCard
    Cards --> MemoryGraphCard
    Cards --> RawJsonCard
```

### Responsive Behavior

The `MemoryContextPanel` adapts to viewport size:

| Viewport | Presentation | Behavior |
|----------|--------------|----------|
| Desktop (`lg+`) | Fixed side panel | Always visible on right side |
| Mobile (`<lg`) | Bottom sheet drawer | Triggered by floating action button (FAB) |

The component uses `useBreakpointValue({ base: true, lg: false })` to detect mobile viewport and defaults to `false` during server-side rendering to avoid hydration mismatches.

**Sources:** [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:36-191](), [examples/lennys-memory/frontend/src/app/page.tsx:63-83]()

---

## Responsive Design Strategy

The frontend implements a mobile-first responsive design:

### Breakpoint System

Chakra UI breakpoints used throughout:

| Breakpoint | Min Width | Usage |
|-----------|-----------|-------|
| `base` | 0px | Mobile styles (default) |
| `md` | 768px | Tablets |
| `lg` | 1024px | Desktop |

### Touch Target Optimization

Mobile components use minimum touch target sizes:

```tsx
minH={{ base: "44px", md: "auto" }}  // Optimized for mobile touch
```

This pattern appears in:
- Sidebar conversation buttons [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:69]()
- Sidebar suggestion cards [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:107]()

### Responsive Grid Layouts

The `ChatContainer` adjusts suggested prompt grids:

```tsx
const promptColumns = useBreakpointValue({ base: 2, sm: 2, lg: 3 }) ?? 2;
```

**Sources:** [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:75-76](), [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:69]()

---

## Data Flow and API Integration

### Backend Communication Pattern

The frontend communicates with the FastAPI backend using two patterns:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Hook as "Custom Hook<br/>(useChat, useQuickStart)"
    participant Backend as "FastAPI Server"
    
    rect rgb(240, 240, 240)
        note right of Component: Pattern 1: Server-Sent Events (SSE)
        Component->>Hook: sendMessage(content)
        Hook->>Backend: POST /chat (streaming)
        Backend-->>Hook: SSE stream
        Hook-->>Component: Update message state (tokens/tool results)
    end
    
    rect rgb(245, 245, 245)
        note right of Component: Pattern 2: REST API
        Component->>Hook: Fetch suggestions
        Hook->>Backend: GET /threads/suggestions
        Backend-->>Hook: JSON response
        Hook-->>Component: Update suggestions state
    end
```

### Server-Sent Events (SSE) Event Types

The agent interaction streams events to the frontend:

| Event Type | Purpose | Component Action |
|-----------|---------|------------------|
| `token` | Text chunk | Append to current assistant message |
| `tool_result` | Data from tool | Add visualization card to message |
| `done` | Stream end | Finalize message state |

**Sources:** [examples/lennys-memory/frontend/src/app/page.tsx:14-22](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:56-70]()

---

## Performance Considerations

### Server-Side Rendering (SSR)

The application uses Next.js App Router with:

1. **Client Components**: Interactive components marked with `"use client"` directive.
2. **Default SSR**: Breakpoint values default to safe values during SSR to avoid hydration mismatches.

### Auto-Scroll Optimization

The `ChatContainer` implements automatic scrolling to the latest message:

```tsx
useEffect(() => {
  if (scrollRef.current) {
    scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }
}, [messages]);
```

**Sources:** [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:79-83](), [examples/lennys-memory/frontend/src/app/page.tsx:29]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/frontend/src/app/page.tsx](examples/lennys-memory/frontend/src/app/page.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx](examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx)
- [examples/lennys-memory/frontend/src/components/chat/Message.tsx](examples/lennys-memory/frontend/src/components/chat/Message.tsx)
- [examples/lennys-memory/frontend/src/components/chat/MessageList.tsx](examples/lennys-memory/frontend/src/components/chat/MessageList.tsx)
- [examples/lennys-memory/frontend/src/components/chat/PromptInput.tsx](examples/lennys-memory/frontend/src/components/chat/PromptInput.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx](examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx)
- [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx](examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx)
- [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx](examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx)
- [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx](examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx)
- [examples/lennys-memory/frontend/src/hooks/useChat.ts](examples/lennys-memory/frontend/src/hooks/useChat.ts)
- [examples/lennys-memory/frontend/src/hooks/useQuickStart.ts](examples/lennys-memory/frontend/src/hooks/useQuickStart.ts)
- [examples/lennys-memory/frontend/tsconfig.tsbuildinfo](examples/lennys-memory/frontend/tsconfig.tsbuildinfo)

</details>



This document describes the frontend chat interface components in the Lenny's Memory demo application, including the main chat container, Server-Sent Events (SSE) stream consumption, sidebar navigation, and memory context panel.

For information about visualization components (maps, graphs, entity cards), see [Visualization Components](#4.3.2). For layout and styling details, see [Layout and Styling System](#4.3.3). For backend API routes that power the chat interface, see [API Routes and SSE Streaming](#4.2.2).

---

## Component Architecture

The chat interface is composed of several React components orchestrated by the main `Home` page ([examples/lennys-memory/frontend/src/app/page.tsx:13]()). It utilizes a custom `useChat` hook to manage the lifecycle of conversations and streaming responses.

**Component Hierarchy**

```mermaid
graph TB
    Page["page.tsx (Home)"]
    AppLayout["AppLayout<br/>Shell with navigation"]
    ChatContainer["ChatContainer<br/>Main chat area"]
    Sidebar["Sidebar<br/>Thread management"]
    MemoryContext["MemoryContextPanel<br/>Agent context & help"]
    
    MessageList["MessageList<br/>Scrollable messages"]
    PromptInput["PromptInput<br/>Text input area"]
    Message["Message<br/>Individual role-based message"]
    ToolCallDisplay["ToolCallDisplay<br/>Tool execution UI"]
    
    Page --> AppLayout
    AppLayout --> Sidebar
    Page --> ChatContainer
    Page --> MemoryContext
    
    ChatContainer --> MessageList
    ChatContainer --> PromptInput
    MessageList --> Message
    Message --> ToolCallDisplay
```

**Sources:** [examples/lennys-memory/frontend/src/app/page.tsx:1-87](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:1-266]()

---

## ChatContainer Component

The `ChatContainer` ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:64]()) manages the core interaction area. It handles the "Empty State" by displaying suggested prompts and manages auto-scrolling as messages arrive.

**Key Features:**
- **Suggested Prompts**: A 2x2 or 2x3 grid of buttons (depending on screen size) that allows users to trigger pre-defined queries ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:21-54]()).
- **Auto-Scroll**: Uses a `useRef` and `useEffect` hook to ensure the scroll area stays at the bottom when the `messages` array updates ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:79-83]()).
- **Error Display**: Renders a dismissible `Alert` if an error occurs during API communication ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:88-107]()).

**Sources:** [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:64-107](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:152-208]()

---

## Message Handling and Tool Execution

Messages are rendered via the `Message` component ([examples/lennys-memory/frontend/src/components/chat/Message.tsx:14]()), which supports Markdown rendering for text and specialized UI for tool calls.

### ToolCallDisplay
When the agent executes a tool, the `ToolCallDisplay` component ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:92]()) provides:
1. **Status Indicators**: Shows `pending`, `success`, or `error` badges ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:157-159]()).
2. **Execution Timing**: Displays the `duration_ms` of the tool execution ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:160-164]()).
3. **Argument Previews**: Priority keys like `query`, `entity_name`, or `speaker` are extracted to show a compact summary in the header ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:32-80]()).
4. **Result Cards**: Invokes the `ToolResultCard` registry to render data-specific visualizations (e.g., Maps for location tools) ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:15]()).

**Sources:** [examples/lennys-memory/frontend/src/components/chat/Message.tsx:117-154](), [examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:32-164]()

---

## SSE Stream Consumption

The `useChat` hook ([examples/lennys-memory/frontend/src/hooks/useChat.ts:14]()) is responsible for consuming the Server-Sent Events (SSE) stream from the backend `streamChat` function.

**Data Flow: Stream Processing**

```mermaid
sequenceDiagram
    participant useChat["useChat.ts"]
    participant API["api.ts (streamChat)"]
    participant UI["React State (messages)"]

    useChat->>API: POST /api/chat
    loop For each SSEEvent
        API-->>useChat: { type, content/args/result }
        alt type == "token"
            useChat->>UI: Append content to current assistant message
        else type == "tool_call"
            useChat->>UI: Create new ToolCall entry with "pending" status
        else type == "tool_result"
            useChat->>UI: Update ToolCall with "success" and result data
        else type == "error"
            useChat->>UI: Set error state and stop streaming
        end
    end
```

**Implementation Details:**
- **Thread Management**: Automatically creates a new thread via `api.threads.create()` if `threadId` is not present ([examples/lennys-memory/frontend/src/hooks/useChat.ts:197-202]()).
- **Abort Signals**: Uses `AbortController` to cancel in-flight streams if a new message is sent or the conversation is reset ([examples/lennys-memory/frontend/src/hooks/useChat.ts:62-65]()).
- **Map-based Tracking**: Uses an internal `toolCallsMap` to update specific tool results by ID as they arrive asynchronously in the stream ([examples/lennys-memory/frontend/src/hooks/useChat.ts:92-149]()).

**Sources:** [examples/lennys-memory/frontend/src/hooks/useChat.ts:14-226]()

---

## Sidebar and Navigation

The `Sidebar` ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:34]()) provides conversation history and branding.

- **Thread Switching**: Users can select previous conversations from the `Quick Start` section ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:102-123]()).
- **New Conversation**: Resets the `messages` array and generates a new thread ID ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:63-73]()).
- **Responsive Layout**: On mobile, the sidebar is wrapped in a `Drawer` component ([examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:79-107]()).

**Sources:** [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:34-124](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:58-107]()

---

## Memory Context Panel

The `MemoryContextPanel` ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:186]()) acts as a reference guide for the agent's capabilities.

- **Agent Capabilities**: Explains the multi-stage memory architecture (Short-Term, Long-Term, Reasoning) ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:200-243]()).
- **Tool Catalog**: Lists all 19 tools available to the agent, categorized by domain (Podcast, Entities, Locations, Memory) ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:36-108]()).
- **Visualization Reference**: Describes which `ToolCallCard` (e.g., `MapCard`, `GraphCard`) is triggered by specific tool names ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:111-179]()).

**Sources:** [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:36-243]()

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/MemoryGraphCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/MemoryGraphCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts](examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts)
- [examples/lennys-memory/frontend/src/components/chat/cards/types.ts](examples/lennys-memory/frontend/src/components/chat/cards/types.ts)
- [examples/lennys-memory/frontend/src/components/layout/Footer.tsx](examples/lennys-memory/frontend/src/components/layout/Footer.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/components/ui/switch.tsx](examples/lennys-memory/frontend/src/components/ui/switch.tsx)
- [examples/lennys-memory/frontend/src/components/ui/tooltip.tsx](examples/lennys-memory/frontend/src/components/ui/tooltip.tsx)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)

</details>



## Purpose and Scope

This page documents the frontend visualization components that render tool call results in the Lenny's Memory demo application. When the agent invokes tools during conversation, results are displayed as interactive cards with specialized visualizations (maps, graphs, tables, knowledge panels). The system uses a registry pattern to automatically select appropriate card types based on tool names and result structure.

For information about the chat interface and message flow, see [Chat Interface](4.3.1). For backend API routes that produce the tool results, see [API Routes and SSE Streaming](4.2.2).

---

## Architecture Overview

### Card Selection and Rendering Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
    UserQuery["User Query: 'Where is Airbnb based?'"]
    AgentThought["Agent Thought: 'I need to find Airbnb location'"]
    end

    subgraph "Code Entity Space"
    ToolCall["ToolCall Object [types.ts]"]
    ToolResultCard["ToolResultCard Component [ToolResultCard.tsx]"]
    Registry["getCardTypeForTool() [toolCardRegistry.ts]"]
    Extractors["Data Extractors [toolCardRegistry.ts]"]
    
    MapCard["MapCard [MapCard.tsx]"]
    GraphCard["GraphCard [GraphCard.tsx]"]
    EntityCard["EntityCard [EntityCard.tsx]"]
    DataCard["DataCard [DataCard.tsx]"]
    StatsCard["StatsCard [StatsCard.tsx]"]
    MemoryGraphCard["MemoryGraphCard [MemoryGraphCard.tsx]"]
    RawJsonCard["RawJsonCard [RawJsonCard.tsx]"]
    end

    UserQuery --> AgentThought
    AgentThought --> ToolCall
    ToolCall --> ToolResultCard
    ToolResultCard --> Registry
    Registry --> Extractors
    
    Extractors --> MapCard
    Extractors --> GraphCard
    Extractors --> EntityCard
    Extractors --> DataCard
    Extractors --> StatsCard
    Extractors --> MemoryGraphCard
    Extractors --> RawJsonCard
```

**Flow**: The `ToolResultCard` component receives tool call data from the SSE stream, parses JSON if necessary, determines card type via registry lookup, extracts structured data using type-specific extractors, and renders the appropriate card component with expand/collapse support.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:37-199](), [examples/lennys-memory/frontend/src/lib/types.ts:5-12]()

---

## Card Type Registry System

### Tool Name to Card Type Mapping

The `getCardTypeForTool` function in `toolCardRegistry.ts` implements a rule-based classifier that maps tool names to card types:

```mermaid
graph TD
    ToolName["Tool Name String"]
    CheckLocation{{"name.includes('location', '_near', '_path', '_clusters')"}}
    CheckEntity{{"name.includes('entity_context', 'get_entity')"}}
    CheckRelated{{"name.includes('related_entities')"}}
    CheckMemoryGraph{{"name.includes('memory_graph_search')"}}
    CheckStats{{"name.includes('get_stats', 'top_entities', 'memory_stats')"}}
    CheckSearch{{"name.includes('search', 'list', 'preferences', 'similar')"}}
    
    HasLocationData{{"hasLocationData() [toolCardRegistry.ts]"}}
    HasEntityData{{"hasEntityData() [toolCardRegistry.ts]"}}
    
    MapCard["CardType: 'map'"]
    GraphCard["CardType: 'graph'"]
    EntityCard["CardType: 'entity'"]
    MemoryGraphCard["CardType: 'memory_graph'"]
    StatsCard["CardType: 'stats'"]
    DataCard["CardType: 'data'"]
    RawCard["CardType: 'raw'"]
    
    ToolName --> CheckLocation
    CheckLocation -->|Yes| HasLocationData
    HasLocationData -->|Yes| MapCard
    HasLocationData -->|No| CheckEntity
    
    CheckLocation -->|No| CheckEntity
    CheckEntity -->|Yes| HasEntityData
    HasEntityData -->|Yes| EntityCard
    HasEntityData -->|No| CheckRelated
    
    CheckEntity -->|No| CheckRelated
    CheckRelated -->|Yes| GraphCard
    CheckRelated -->|No| CheckMemoryGraph
    
    CheckMemoryGraph -->|Yes| MemoryGraphCard
    CheckMemoryGraph -->|No| CheckStats
    
    CheckStats -->|Yes| StatsCard
    CheckStats -->|No| CheckSearch
    
    CheckSearch -->|Yes| DataCard
    CheckSearch -->|No| RawCard
```

**CardType Enum**: `"map" | "graph" | "data" | "stats" | "entity" | "memory_graph" | "raw"`

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:22-80](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:11-18]()

---

## Data Extraction Pipeline

### Extractor Functions by Card Type

| Extractor Function | Input | Output | Purpose |
|-------------------|-------|--------|---------|
| `extractLocations()` | Tool result (array/path/clusters) | `LocationData[]` | Parse coordinates, names, descriptions |
| `extractPathNodes()` | Tool result with `nodes` array | `PathNode[]` | Extract path sequence for map lines |
| `extractGraphData()` | Tool result (entities/relations) | `{nodes[], relationships[]}` | Build graph visualization data |
| `extractStats()` | Tool result object | `StatItem[]` | Map numeric metrics to display format |
| `extractTableData()` | Array of objects | `{columns[], rows[], title}` | Auto-detect or map columns for table |
| `extractEntityData()` | Entity context object | `{entity, mentions[], relatedEntities[]}` | Parse knowledge panel structure |
| `extractMemoryGraphData()` | Memory graph result | `MemoryGraphSearchResult` | Combine nodes/rels/summary |

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:152-250](), [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:68-187]()

---

## Card Components

### 1. MapCard - Geographic Visualization

**Purpose**: Render location entities on an interactive map with path visualization.

**Key Features**:
- **Path Mode**: Visualizes shortest graph paths between locations using `Polyline` overlays.
- **Location Extraction**: Handles direct arrays, path results with `{nodes: [...]}` structure, and cluster results with `{clusters: [...]}`.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:152-231](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:62-73]()

---

### 2. GraphCard - Relationship Visualization

**Purpose**: Visualize entity relationships using Neo4j NVL (Network Visualization Library) with D3 force-directed layout.

**Component**: `GraphCard` with `InteractiveNvlWrapper` from `@neo4j-nvl/react`.

**Node Type Colors** (from `graphNodeColors` constant):

| Entity Type | Color Hex | Palette |
|------------|-----------|---------|
| PERSON | #DA7194 | Pink |
| ORGANIZATION | #F79767 | Orange |
| LOCATION | #68BDF6 | Blue |
| TOPIC/CONCEPT | #A4DD00 | Green |
| EVENT/EPISODE | #C990C0 | Purple |
| OBJECT | #57C7E3 | Cyan |
| Default | #8B5CF6 | Purple |

**Focus Node**: Nodes matching `focusNodeId` are rendered larger and marked as selected.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx:31-139](), [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:252-335]()

---

### 3. EntityCard - Knowledge Panel

**Purpose**: Display enriched entity information in a Wikipedia-style knowledge panel with image, description, and podcast mentions.

**Structure**:
- **Compact View**: 100px image, 3-line description, top 3 related entities.
- **Expanded View**: Full description, all related entities, and up to 10 podcast mentions.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx:104-237](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:210-217]()

---

### 4. DataCard - Table Visualization

**Purpose**: Display search results, entity lists, and structured data in a responsive table format.

**Column Auto-Detection**: `extractTableData()` provides tool-specific column mappings for tools like `search_podcast`, `list_episode`, and `preferences`.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx:61-199](), [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:430-527]()

---

### 5. StatsCard - Metrics Display

**Purpose**: Render numeric statistics as a grid of colored stat cards. It extracts items like `total_episodes`, `total_entities`, or top entity mention counts.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:337-428]()

---

### 6. MemoryGraphCard - Combined Visualization

**Purpose**: Display memory graph search results that combine vector similarity search with graph traversal, showing `Message` nodes connected to `Entity` nodes via `MENTIONS` or `EXTRACTED_FROM` relationships.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:632-727]()

---

### 7. RawJsonCard - Fallback Display

**Purpose**: Display tool results as formatted JSON when no specialized card type matches or data extraction fails.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:189-198]()

---

## Expand/Collapse System

### BaseCard Component Pattern

All card components extend `BaseCard` which provides consistent header actions and status badges.

```mermaid
graph LR
    subgraph "UI Component Space"
    BaseCard["BaseCard [BaseCard.tsx]"]
    CardHeader["Card.Header [Chakra UI]"]
    ExpandButton["IconButton [LuExpand/LuMinimize2]"]
    Dialog["DialogRoot [Chakra UI]"]
    end

    subgraph "Data Flow"
    ToolStatus["toolCall.status ('success', 'error', 'pending')"]
    Duration["toolCall.duration_ms"]
    end

    ToolStatus --> CardHeader
    Duration --> CardHeader
    BaseCard --> ExpandButton
    ExpandButton -->|onClick| Dialog
```

**BaseCardProps Interface**:
```typescript
interface BaseCardProps {
  toolCall: ToolCall;
  isExpanded?: boolean;
  onExpand?: () => void;
  onCollapse?: () => void;
  compactHeight?: number;
}
```

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx:38-131](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:23-34]()

---

## Integration with Backend

### SSE Event Types for Tool Visualization

The frontend consumes Server-Sent Events (SSE) that trigger tool visualization updates.

| Event Type | Interface | Description |
|------------|-----------|-------------|
| `tool_call` | `SSEToolCallEvent` | Triggers creation of a pending ToolCall card. |
| `tool_result` | `SSEToolResultEvent` | Updates card with result data and duration. |

Sources: [examples/lennys-memory/frontend/src/lib/types.ts:74-87](), [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:41-51]()

---

# Page: Layout and Styling System

# Layout and Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/frontend/package-lock.json](examples/lennys-memory/frontend/package-lock.json)
- [examples/lennys-memory/frontend/package.json](examples/lennys-memory/frontend/package.json)
- [examples/lennys-memory/frontend/public/favicon.svg](examples/lennys-memory/frontend/public/favicon.svg)
- [examples/lennys-memory/frontend/src/app/layout.tsx](examples/lennys-memory/frontend/src/app/layout.tsx)
- [examples/lennys-memory/frontend/src/app/page.tsx](examples/lennys-memory/frontend/src/app/page.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx](examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx)
- [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx](examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx)
- [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx](examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx)
- [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx](examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx)
- [examples/lennys-memory/frontend/src/components/ui/provider.tsx](examples/lennys-memory/frontend/src/components/ui/provider.tsx)
- [examples/lennys-memory/frontend/tsconfig.tsbuildinfo](examples/lennys-memory/frontend/tsconfig.tsbuildinfo)

</details>



This document describes the frontend styling architecture for Lenny's Memory demo application, including the Chakra UI v3 integration, custom typography system, responsive layout components, and Neo4j Labs theme configuration.

For documentation on specific UI visualization components (maps, graphs, cards), see [Visualization Components](4.3.2). For chat interface components, see [Chat Interface](4.3.1).

---

## Purpose and Scope

The layout and styling system provides the visual foundation for the demo application. It consists of:

1. **Chakra UI v3** integration with custom theme.
2. **Typography system** using Neo4j Labs fonts.
3. **Responsive layout components** with mobile/desktop adaptations.
4. **Theme provider** with dark mode support.
5. **Design tokens** for colors, spacing, and typography.
6. **Reusable component patterns** for consistent UI.

Sources: [examples/lennys-memory/frontend/package.json:11-31](), [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

---

## Architecture Overview

### Styling Stack Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        Pages["Page Components<br/>(app/page.tsx)"]
        Layout["Layout Components<br/>(AppLayout, Sidebar, Footer)"]
        Containers["Container Components<br/>(ChatContainer, MemoryContextPanel)"]
        UI["UI Components<br/>(Button, Modal, Card)"]
    end
    
    subgraph "Provider Layer"
        Provider["Provider Component<br/>src/components/ui/provider.tsx"]
        ChakraProvider["ChakraProvider<br/>value={neo4jLabsSystem}"]
        ThemeProvider["ThemeProvider<br/>next-themes"]
    end
    
    subgraph "Theme System"
        ThemeConfig["neo4jLabsSystem<br/>src/theme"]
        Tokens["Design Tokens<br/>colors, spacing, typography"]
        Breakpoints["Breakpoints<br/>base, sm, md, lg, xl"]
    end
    
    subgraph "Font System"
        RootLayout["layout.tsx<br/>Font Definitions"]
        Syne["Syne<br/>--font-syne<br/>Headings"]
        PublicSans["Public Sans<br/>--font-public-sans<br/>Body"]
        JetBrains["JetBrains Mono<br/>--font-jetbrains-mono<br/>Code"]
    end
    
    subgraph "External Libraries"
        ChakraUI["@chakra-ui/react<br/>v3.2.0"]
        Emotion["@emotion/react<br/>v11.13.0"]
        NextThemes["next-themes<br/>v0.4.0"]
        ReactIcons["react-icons<br/>v5.3.0"]
    end
    
    Pages --> Layout
    Layout --> Containers
    Containers --> UI
    
    UI --> Provider
    Provider --> ChakraProvider
    Provider --> ThemeProvider
    
    ChakraProvider --> ThemeConfig
    ThemeConfig --> Tokens
    ThemeConfig --> Breakpoints
    
    RootLayout --> Syne
    RootLayout --> PublicSans
    RootLayout --> JetBrains
    
    ChakraProvider --> ChakraUI
    ChakraProvider --> Emotion
    ThemeProvider --> NextThemes
    UI --> ReactIcons
```

Sources: [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16](), [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/package.json:11-32]()

---

## Component Library: Chakra UI v3

The application uses Chakra UI v3 as its component library, which provides a comprehensive set of accessible, composable components with built-in styling utilities.

### Provider Setup

The root provider configures both Chakra UI and theme support:

```typescript
// src/components/ui/provider.tsx
<ChakraProvider value={neo4jLabsSystem}>
  <ThemeProvider attribute="class" disableTransitionOnChange>
    {children}
  </ThemeProvider>
</ChakraProvider>
```

| Provider | Purpose | Configuration |
|----------|---------|---------------|
| `ChakraProvider` | Injects Chakra UI context and theme | `value={neo4jLabsSystem}` - custom theme object [examples/lennys-memory/frontend/src/components/ui/provider.tsx:9-9]() |
| `ThemeProvider` | Handles dark/light mode switching | `attribute="class"` - uses CSS classes for themes [examples/lennys-memory/frontend/src/components/ui/provider.tsx:10-10]() |

The `neo4jLabsSystem` is a custom theme configuration that extends Chakra's default theme with Neo4j Labs branding.

Sources: [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

### Chakra UI v3 Features Used

| Feature | Usage in Application | Example Components |
|---------|---------------------|-------------------|
| Layout primitives | `Flex`, `Box`, `Stack`, `HStack`, `SimpleGrid` | `AppLayout`, `Sidebar`, `ChatContainer` |
| Typography | `Text`, `Heading`, `Span` | All text content |
| Form controls | `Button`, `IconButton`, `CloseButton` | Chat input, action buttons |
| Overlay components | `Drawer`, `Portal`, `DialogRoot` | Mobile sidebar, welcome modal |
| Design tokens | `bg.canvas`, `border.subtle`, `fg.muted` | Semantic color references |
| Responsive props | `hideBelow="md"`, `hideFrom="md"` | Mobile/desktop visibility |
| Utility props | `px`, `py`, `gap`, `borderRadius` | Inline styling |

Sources: [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:1-236](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:1-110]()

---

## Typography System

### Font Loading and Configuration

The application uses three Google Fonts configured in the root layout:

```typescript
// src/app/layout.tsx
const syne = Syne({ subsets: ["latin"], variable: "--font-syne", display: "swap" });
const publicSans = Public_Sans({ subsets: ["latin"], variable: "--font-public-sans", display: "swap" });
const jetbrainsMono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-jetbrains-mono", display: "swap" });
```

### Typography Hierarchy

```mermaid
graph LR
    subgraph "Font Families"
        Syne["Syne<br/>CSS Var: --font-syne"]
        PublicSans["Public Sans<br/>CSS Var: --font-public-sans"]
        JetBrains["JetBrains Mono<br/>CSS Var: --font-jetbrains-mono"]
    end
    
    subgraph "Usage Contexts"
        Headings["Headings<br/>fontFamily='heading'"]
        Body["Body Text<br/>fontFamily='body'"]
        Code["Code Blocks<br/>fontFamily='mono'"]
        Brand["Brand Text<br/>Lenny's Memory"]
    end
    
    subgraph "Components"
        AppTitle["AppLayout Title<br/>fontFamily='heading'"]
        ModalTitle["WelcomeModal Title<br/>fontFamily='heading'"]
        DefaultText["Default Text<br/>Inherits body"]
        ChatMessages["Chat Messages<br/>Code snippets"]
    end
    
    Syne --> Headings
    PublicSans --> Body
    JetBrains --> Code
    
    Headings --> Brand
    Headings --> AppTitle
    Headings --> ModalTitle
    Body --> DefaultText
    Code --> ChatMessages
```

### Font Application Table

| Font Family | Variable | Primary Use | Example Components | Properties |
|-------------|----------|-------------|-------------------|------------|
| **Syne** | `--font-syne` | Headings, brand text | Logo, modal titles, section headers | `fontFamily="heading"` |
| **Public Sans** | `--font-public-sans` | Body text, UI elements | Paragraphs, buttons, labels | Default/inherited |
| **JetBrains Mono** | `--font-jetbrains-mono` | Code, monospace content | Tool result code blocks, IDs | `fontFamily="mono"` |

The fonts are applied to the `<body>` element via CSS variables:
[examples/lennys-memory/frontend/src/app/layout.tsx:42-44]()

Sources: [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:145-161]()

---

## Layout Components

### AppLayout Component Hierarchy

```mermaid
graph TB
    AppLayout["AppLayout<br/>Flex container h='100vh'"]
    
    subgraph Desktop["Desktop Sidebar (hideBelow='md')"]
        DesktopSidebar["Box w='280px'<br/>borderRightWidth='1px'"]
        SidebarContent1["Sidebar Component"]
    end
    
    subgraph Mobile["Mobile Drawer (hideFrom='md')"]
        DrawerRoot["Drawer.Root"]
        DrawerBackdrop["Drawer.Backdrop"]
        DrawerPositioner["Drawer.Positioner"]
        DrawerContent["Drawer.Content maxW='280px'"]
        SidebarContent2["Sidebar Component"]
    end
    
    subgraph MainStack["Stack flex='1'"]
        Header["Header Flex h='14'"]
        Content["Content Box flex='1'"]
        Footer["Footer Component"]
    end
    
    subgraph HeaderContent["Header Contents"]
        MobileMenu["Mobile Menu Button<br/>hideFrom='md'"]
        DesktopToggle["Desktop Toggle<br/>hideBelow='md'"]
        Logo["Logo + Title"]
        DesktopActions["Desktop Actions<br/>hideBelow='md'"]
        MobileActions["Mobile Actions<br/>hideFrom='md'"]
    end
    
    AppLayout --> Desktop
    AppLayout --> Mobile
    AppLayout --> MainStack
    
    Desktop --> DesktopSidebar
    DesktopSidebar --> SidebarContent1
    
    Mobile --> DrawerRoot
    DrawerRoot --> DrawerBackdrop
    DrawerRoot --> DrawerPositioner
    DrawerPositioner --> DrawerContent
    DrawerContent --> SidebarContent2
    
    MainStack --> Header
    MainStack --> Content
    MainStack --> Footer
    
    Header --> HeaderContent
    HeaderContent --> MobileMenu
    HeaderContent --> DesktopToggle
    HeaderContent --> Logo
    HeaderContent --> DesktopActions
    HeaderContent --> MobileActions
```

### Responsive Layout Strategy

The `AppLayout` component implements a dual-rendering strategy for mobile and desktop:

| Viewport | Sidebar Implementation | Trigger | State Management |
|----------|----------------------|---------|------------------|
| **Desktop** (`md` and up) | Persistent `Box` container | Toggle button sets `sidebarOpen` state | `useState(true)` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:49-49]() |
| **Mobile** (below `md`) | `Drawer` overlay | Hamburger menu sets `mobileMenuOpen` state | `useState(false)` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:50-50]() |

#### Breakpoint Detection

```typescript
const isMobile = useBreakpointValue({ base: true, md: false }) ?? false;
```
[examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:54-54]()

The `?? false` fallback prevents hydration mismatches during server-side rendering.

Sources: [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:32-235]()

---

## Responsive Design System

### Breakpoint Strategy

Chakra UI v3 provides built-in breakpoint utilities used throughout the app:

| Breakpoint | Value | Usage Pattern | Component Examples |
|------------|-------|---------------|-------------------|
| `base` | `0px` | Mobile-first default | `fontSize={{ base: "lg", md: "xl" }}` [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:135-135]() |
| `sm` | `640px` | Small tablets | `hideBelow="sm"` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:155-155]() |
| `md` | `768px` | Tablets/large phones | Primary mobile/desktop split |
| `lg` | `1024px` | Desktop | `columns={promptColumns}` logic [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:76-76]() |

### Memory Context Panel Adaptation

The `MemoryContextPanel` adapts its visibility and behavior based on the `isMobile` state derived from `useBreakpointValue`:

```typescript
// src/app/page.tsx
<MemoryContextPanel
  isVisible={isMobile ? mobileConfigOpen : true}
  onClose={() => setMobileConfigOpen(false)}
/>
```
[examples/lennys-memory/frontend/src/app/page.tsx:63-66]()

On mobile, it is hidden by default and toggled via a Floating Action Button (FAB) using the `LuBot` icon [examples/lennys-memory/frontend/src/app/page.tsx:69-83]().

Sources: [examples/lennys-memory/frontend/src/app/page.tsx:1-87](), [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:181-193]()

---

## Color System and Design Tokens

### Semantic Token Architecture

The application uses semantic tokens that adapt to light/dark modes:

| Token Category | Example Tokens | Usage |
|----------------|----------------|-------|
| **Backgrounds** | `bg.canvas`, `bg.panel`, `bg.muted` | Container backgrounds |
| **Foregrounds** | `fg.default`, `fg.muted` | Text colors |
| **Borders** | `border.subtle`, `border.emphasized` | Dividers, outlines |
| **Brand Colors** | `brand.500`, `brand.subtle` | Primary actions, accents |

### Memory Type Color Coding

Memory types are differentiated visually in the `WelcomeModal` and `MemoryContextPanel`:

| Memory Type | Background Token | Foreground Token | Icon |
|-------------|-----------------|------------------|------|
| **Short-Term** | `green.subtle` | `green.fg` | `LuMessageSquare` |
| **Long-Term** | `amber.subtle` | `amber.fg` | `LuDatabase` |
| **Reasoning** | `purple.subtle` | `purple.fg` | `LuSparkles` |

Sources: [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:138-200](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:57-64]()

---

## Component Patterns

### Modal Component Pattern

The `WelcomeModal` demonstrates the standard modal pattern using `DialogRoot`:

```typescript
<DialogRoot open={isOpen} onOpenChange={(e) => !e.open && handleClose()}>
  <Portal>
    <DialogBackdrop />
    <DialogPositioner>
      <DialogContent maxW={{ base: "95vw", sm: "500px" }}>
        <DialogHeader>
          <DialogTitle>...</DialogTitle>
          <DialogCloseTrigger asChild>
            <CloseButton size="sm" />
          </DialogCloseTrigger>
        </DialogHeader>
        <DialogBody>...</DialogBody>
      </DialogContent>
    </DialogPositioner>
  </Portal>
</DialogRoot>
```
[examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:103-122]()

### Quick Start Sidebar Pattern

The `Sidebar` component manages conversation history and quick start suggestions:

```typescript
// src/components/layout/Sidebar.tsx
<Stack flex="1" gap="1" overflowY="auto">
  {isLoading ? (
    <Skeleton height="60px" borderRadius="md" />
  ) : (
    suggestions.map((suggestion) => (
      <Box key={suggestion.id} onClick={() => handleSelectSuggestion(suggestion)}>
        <Text fontSize="sm">{suggestion.firstMessage}</Text>
      </Box>
    ))
  )}
</Stack>
```
[examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:89-124]()

Sources: [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:1-230](), [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:102-275]()

---

## Branding and Assets

### Favicon Design

The application uses a custom SVG favicon with Neo4j Labs branding:

| Element | Description | Color |
|---------|-------------|-------|
| **Background** | Circular gradient | `#4F46E5` to `#7C3AED` |
| **Graph edges** | Connection lines | `rgba(255,255,255,0.4)` |
| **Graph nodes** | Nodes in graph | White and light indigo (`#A5B4FC`) |
| **Center node** | Memory brain node | White with stroke |

Sources: [examples/lennys-memory/frontend/public/favicon.svg:1-23](), [examples/lennys-memory/frontend/src/app/layout.tsx:26-33]()

---

## Summary

The layout and styling system provides a robust foundation for the Lenny's Memory frontend:

1. **Chakra UI v3** provides accessible components and design tokens.
2. **Custom typography** using Neo4j Labs fonts (Syne, Public Sans, JetBrains Mono).
3. **Responsive layout** with dual mobile/desktop sidebar and drawer implementations.
4. **Semantic tokens** enable consistent theming with dark mode support.
5. **Branding consistency** through custom SVG assets and color palettes.

Sources: [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:1-236](), [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

---

# Page: API Reference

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

# Page: Core Library API

# Core Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/modules/ROOT/pages/reference/api/long-term.adoc](docs/modules/ROOT/pages/reference/api/long-term.adoc)
- [docs/modules/ROOT/pages/reference/api/short-term.adoc](docs/modules/ROOT/pages/reference/api/short-term.adoc)
- [docs/modules/ROOT/pages/reference/cli.adoc](docs/modules/ROOT/pages/reference/cli.adoc)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [uv.lock](uv.lock)

</details>



This page provides a complete API reference for the `neo4j-agent-memory` library. It documents all public classes, methods, data models, and configuration options available when building AI agents with graph-native memory.

For usage examples and integration patterns, see the [Demo Application (Lenny's Memory)](#4). For configuration guidance, see [Configuration System](#3.4). For database schema details, see [Database Schema and Queries](#3.5).

---

## Overview

The library exposes a single entry point (`MemoryClient`) that provides access to three memory subsystems, each with its own API surface. All memory operations are asynchronous and use Neo4j as the persistence layer.

### API Entity Space Mapping

The following diagram bridges the conceptual memory space with the specific code entities defined in the library.

```mermaid
graph TB
    subgraph "Public API Entry Point"
        MC["MemoryClient (src/neo4j_agent_memory/__init__.py)"]
    end
    
    subgraph "Memory Type APIs"
        STM["ShortTermMemory (src/neo4j_agent_memory/memory/short_term.py)"]
        LTM["LongTermMemory (src/neo4j_agent_memory/memory/long_term.py)"]
        RM["ReasoningMemory (src/neo4j_agent_memory/memory/reasoning.py)"]
    end
    
    subgraph "Data Models (Pydantic)"
        STM_Models["Message<br/>Conversation<br/>SessionInfo"]
        LTM_Models["Entity<br/>Preference<br/>Fact<br/>Relationship"]
        RM_Models["ReasoningTrace<br/>ReasoningStep<br/>ToolCall"]
    end
    
    subgraph "Configuration"
        Settings["MemorySettings (src/neo4j_agent_memory/config/settings.py)"]
        Configs["Neo4jConfig<br/>EmbeddingConfig<br/>LLMConfig"]
    end
    
    MC --> STM
    MC --> LTM
    MC --> RM
    
    STM --> STM_Models
    LTM --> LTM_Models
    RM --> RM_Models
    
    Settings --> Configs
    MC -.configured by.-> Settings
```

**Sources:** [src/neo4j_agent_memory/__init__.py:1-38](), [src/neo4j_agent_memory/__init__.py:192-240]()

---

## MemoryClient

The main client class for interacting with the memory system. Provides unified access to all memory types and handles connection lifecycle.

### Class Definition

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

### Lifecycle Management

| Method | Description | Returns |
|--------|-------------|---------|
| `connect()` | Connect to Neo4j and initialize memory stores. Runs `SchemaManager.validate_vector_index_dimensions`. | `None` |
| `close()` | Close Neo4j connection and stop background services. | `None` |
| `__aenter__()` | Async context manager entry. Calls `connect()`. | `MemoryClient` |
| `__aexit__()` | Async context manager exit. Calls `close()`. | `None` |

**Sources:** [src/neo4j_agent_memory/__init__.py:19-38](), [CHANGELOG.md:24-24]()

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `short_term` | `ShortTermMemory` | Access short-term memory API [src/neo4j_agent_memory/memory/short_term.py]() |
| `long_term` | `LongTermMemory` | Access long-term memory API [src/neo4j_agent_memory/memory/long_term.py]() |
| `reasoning` | `ReasoningMemory` | Access reasoning memory API [src/neo4j_agent_memory/memory/reasoning.py]() |

---

## ShortTermMemory API

Manages conversation history and message storage with temporal context.

### Core Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `add_message()` | `session_id: str`, `role: str`, `content: str`, `metadata: dict | None` | `Message` | Add a message to conversation |
| `get_messages()` | `session_id: str`, `limit: int = 50`, `before: datetime | None`, `after: datetime | None` | `list[Message]` | Retrieve messages from a session |
| `search_messages()` | `query: str`, `session_id: str | None`, `limit: int = 10` | `list[tuple[Message, float]]` | Semantic search across messages |
| `generate_summary()` | `session_id: str`, `max_messages: int = 50` | `ConversationSummary` | Generate an LLM summary of a conversation |

**Sources:** [docs/modules/ROOT/pages/reference/api/short-term.adoc:28-112](), [docs/modules/ROOT/pages/reference/api/short-term.adoc:231-241]()

---

## LongTermMemory API

Manages entities, preferences, facts, and relationships in the knowledge graph.

### Entity Management

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `add_entity()` | `name: str`, `entity_type: str`, `subtype: str | None`, `geocode: bool = False` | `tuple[Entity, DeduplicationResult]` | Add entity with optional geocoding and deduplication |
| `search_entities()` | `query: str`, `entity_types: list[str] | None`, `limit: int = 10` | `list[Entity]` | Semantic search for entities |
| `add_preference()` | `category: str`, `value: str`, `confidence: float = 0.5` | `Preference` | Add user preference |
| `add_fact()` | `subject: str`, `predicate: str`, `object: str` | `Fact` | Add declarative fact |

**Sources:** [docs/modules/ROOT/pages/reference/api/long-term.adoc:28-97](), [docs/modules/ROOT/pages/reference/api/long-term.adoc:173-185]()

---

## ReasoningMemory API

Tracks agent decision-making processes, tool usage, and tool call status.

### Trace Management

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `start_trace()` | `session_id: str`, `task: str` | `ReasoningTrace` | Start a new reasoning trace |
| `add_step()` | `trace_id: UUID | str`, `thought: str` | `ReasoningStep` | Add a reasoning step to a trace |
| `record_tool_call()` | `step_id: UUID | str`, `tool_name: str`, `arguments: dict`, `status: ToolCallStatus` | `ToolCall` | Record tool usage and outcome |

**Sources:** [src/neo4j_agent_memory/__init__.py:170-180]()

---

## Data Models

### System-to-Code Data Flow

This diagram illustrates how Natural Language inputs are transformed into specific Code Entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'I love Italian food'"]
        AgentAction["'Searching for restaurants'"]
    end

    subgraph "Code Entity Space"
        Msg["Message (src/neo4j_agent_memory/memory/short_term.py)"]
        Pref["Preference (src/neo4j_agent_memory/memory/long_term.py)"]
        TCall["ToolCall (src/neo4j_agent_memory/memory/reasoning.py)"]
    end

    UserMsg -- "add_message()" --> Msg
    UserMsg -- "add_preference()" --> Pref
    AgentAction -- "record_tool_call()" --> TCall
```

**Sources:** [src/neo4j_agent_memory/__init__.py:224-235]()

### Core Data Structures

| Class | Primary File | Description |
|-------|--------------|-------------|
| `Message` | `src/neo4j_agent_memory/memory/short_term.py` | Represents a single chat message with role, content, and timestamp. |
| `Entity` | `src/neo4j_agent_memory/memory/long_term.py` | Represents a POLE+O entity (Person, Object, Location, Event, Organization). |
| `ReasoningTrace` | `src/neo4j_agent_memory/memory/reasoning.py` | Represents a complete chain-of-thought for a specific task. |
| `GraphNode` | `src/neo4j_agent_memory/__init__.py` | A generic node structure for visualization exports. |

**Sources:** [src/neo4j_agent_memory/__init__.py:82-111](), [src/neo4j_agent_memory/__init__.py:162-188]()

---

## Configuration System

The configuration system has been updated in v0.3.0 to support pluggable providers.

### MemorySettings

| Field | Type | Description |
|-------|------|-------------|
| `neo4j` | `Neo4jConfig` | Connection details: URI, user, password. |
| `embedding` | `str | Provider | EmbeddingConfig` | The embedding model to use. Accepts provider strings like `"openai/text-embedding-3-small"`. |
| `llm` | `str | Provider | LLMConfig` | The LLM to use for extraction and summaries. |

### Provider Support (v0.3.0+)

The library supports native and LiteLLM adapters for multiple providers:
- **Native:** `OpenAIProvider`, `AnthropicProvider`, `BedrockProvider`, `VertexAIEmbeddingProvider`.
- **Universal:** `LiteLLMProvider` (covers 100+ providers like Groq, Mistral, Ollama).

**Sources:** [CHANGELOG.md:10-23](), [CHANGELOG.md:34-38]()

---

## Exception Hierarchy

All library exceptions inherit from `MemoryError`.

| Exception | Description |
|-----------|-------------|
| `ConfigurationError` | Raised when settings are invalid. |
| `ConnectionError` | Raised when Neo4j is unreachable. |
| `EmbeddingError` | Raised when embedding generation fails. |
| `ExtractionError` | Raised during entity extraction failures. |
| `EmbeddingDimensionMismatchError` | Raised if the configured model's dimensions don't match the Neo4j index. |

**Sources:** [src/neo4j_agent_memory/core/exceptions.py:69-78](), [CHANGELOG.md:24-24]()

---

# Page: Demo Application API

# Demo Application API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/agent/dependencies.py](examples/lennys-memory/backend/src/agent/dependencies.py)
- [examples/lennys-memory/backend/src/api/routes/chat.py](examples/lennys-memory/backend/src/api/routes/chat.py)
- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryMapView.tsx)
- [examples/lennys-memory/frontend/src/hooks/useThreads.ts](examples/lennys-memory/frontend/src/hooks/useThreads.ts)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the HTTP REST API and Server-Sent Events (SSE) streaming interface exposed by the Lenny's Memory demo application backend. It covers all available endpoints, request/response schemas, SSE event types, and integration patterns used to bridge the frontend React application with the Neo4j-backed agent memory system.

---

## API Overview

The demo application exposes a FastAPI backend with four main categories of endpoints:

| Category | Base Path | Purpose |
|----------|-----------|---------|
| **Chat** | `/chat` | SSE-streamed AI agent interactions with real-time tool call visibility. |
| **Threads** | `/threads` | CRUD operations for conversation threads and message history. |
| **Memory** | `/memory/*` | Query memory state (preferences, entities, reasoning traces, graph visualization). |
| **Locations** | `/locations/*` | Geospatial queries and pathfinding for location entities. |

**Sources:** [examples/lennys-memory/backend/src/api/routes/chat.py:31-31](), [examples/lennys-memory/backend/src/api/routes/memory.py:27-27](), [examples/lennys-memory/backend/src/api/routes/threads.py:22-22]()

---

## Chat API (SSE Streaming)

### POST /chat

Initiates an AI agent interaction with real-time streaming of response tokens, tool calls, and results.

**Endpoint:** `POST /chat`  
**Request Schema:** `ChatRequest`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `thread_id` | `string` | Yes | The conversation thread ID (UUID). |
| `message` | `string` | Yes | The user's prompt or message. |
| `memory_enabled` | `boolean` | No | Whether to utilize long-term/reasoning memory (default: `true`). |

**Response:** `EventSourceResponse` (Server-Sent Events)

**Sources:** [examples/lennys-memory/backend/src/api/routes/chat.py:400-419](), [examples/lennys-memory/backend/src/api/schemas.py:10-16]()

### SSE Event Types

The `/chat` endpoint streams JSON events. Each event contains a `type` field:

| Event Type | Description | Schema / Payload |
|------------|-------------|------------------|
| `token` | Individual text tokens from the LLM. | `{"type": "token", "content": "..."}` |
| `tool_call` | Emitted when the agent invokes a tool. | `{"type": "tool_call", "id": "...", "name": "...", "args": {...}}` |
| `tool_result` | Emitted when a tool execution completes. | `{"type": "tool_result", "id": "...", "result": ..., "duration_ms": ...}` |
| `done` | Signals completion of the stream. | `{"type": "done", "message_id": "...", "trace_id": "..."}` |
| `error` | Signals a processing error. | `{"type": "error", "message": "..."}` |

**Sources:** [examples/lennys-memory/frontend/src/lib/types.ts:69-105](), [examples/lennys-memory/backend/src/api/routes/chat.py:240-366]()

### Internal Chat Flow Diagram
This diagram illustrates the data flow from the `POST /chat` route to the underlying memory entities and agent dependencies.

```mermaid
sequenceDiagram
    participant Client as "Client (Next.js)"
    participant Route as "POST /chat (chat.py)"
    participant Deps as "AgentDeps (dependencies.py)"
    participant Memory as "MemoryClient (Library)"
    participant Agent as "get_podcast_agent (agent.py)"

    Client->>Route: ChatRequest(message, thread_id)
    
    rect rgb(240, 240, 240)
        Note over Route,Memory: Context Loading
        Route->>Memory: short_term.add_message(USER, content)
        Route->>Route: extract_and_store_preferences()
        Route->>Memory: reasoning.start_trace(task=message)
    end

    Route->>Deps: AgentDeps.create(memory, session_id, query)
    Route->>Agent: run_stream(message, deps=Deps)

    loop LLM Stream
        Agent-->>Route: ModelResponse (parts)
        Route-->>Client: SSE Event (token/tool_call)
    end

    Route->>Memory: short_term.add_message(ASSISTANT, content)
    Route->>Memory: reasoning.complete_trace(success=True)
    Route-->>Client: SSE Event (done)
```

**Sources:** [examples/lennys-memory/backend/src/api/routes/chat.py:177-398](), [examples/lennys-memory/backend/src/agent/dependencies.py:9-33]()

---

## Memory API

Endpoints for querying the specialized memory layers and visualization data.

### Reasoning Memory
*   **GET `/memory/traces`**: List reasoning traces. Supports `thread_id`, `limit`, and `success_only` filters.
*   **GET `/memory/traces/{trace_id}`**: Retrieve a specific trace including all `ReasoningStepResponse` and `ToolCallResponse` objects.
*   **GET `/memory/tool-stats`**: Returns `ToolStatsResponse` including `success_rate` and `avg_duration_ms` for every tool.
*   **GET `/memory/similar-traces`**: Finds past successful reasoning traces for a given task using vector similarity.

**Sources:** [examples/lennys-memory/backend/src/api/routes/memory.py:35-215]()

### Graph Visualization
*   **GET `/memory/graph`**: Returns a `MemoryGraph` containing `nodes` and `relationships` for the current session.
*   **GET `/memory/graph/neighbors/{node_id}`**: Returns a subgraph centered around a specific node.

**Sources:** [examples/lennys-memory/backend/src/api/routes/memory.py:255-334]()

---

## Location API (Geospatial)

The Location API provides data for the `MemoryMapView` component, allowing the agent to visualize geographical mentions in podcast episodes.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/locations` | `GET` | List `LocationEntity` objects with coordinates. |
| `/locations/nearby` | `GET` | Find locations within a `radius_km` of `lat`/`lon`. |
| `/locations/bounds` | `GET` | Find locations within a bounding box. |
| `/locations/path` | `GET` | Calculate the shortest path between two `Location` nodes in the graph. |
| `/locations/clusters`| `GET` | Get location clusters for heatmap visualization. |

**Sources:** [examples/lennys-memory/frontend/src/lib/api.ts:131-234](), [examples/lennys-memory/backend/src/api/schemas.py:205-220]()

---

## Thread Management API

Manages conversation sessions. Note that user-created threads are managed in-memory in the demo for simplicity, while podcast transcripts are persisted in Neo4j.

*   **GET `/threads`**: List all active `ThreadSummary` objects.
*   **POST `/threads`**: Create a new thread with an optional title.
*   **GET `/threads/{id}`**: Retrieve a `Thread` with its full `ChatMessage` history.
*   **DELETE `/threads/{id}`**: Remove a thread and its associated messages.
*   **PATCH `/threads/{id}`**: Update the thread title.

**Sources:** [examples/lennys-memory/backend/src/api/routes/threads.py:45-238](), [examples/lennys-memory/frontend/src/hooks/useThreads.ts:7-103]()

---

## Data Model Mapping

The following diagram bridges the Natural Language concepts (User, Message, Preference) to the specific Code Entities used in the API schemas.

```mermaid
classDiagram
    class ChatRequest {
        +string thread_id
        +string message
        +boolean memory_enabled
    }
    class ChatMessage {
        +string id
        +string role
        +string content
        +datetime timestamp
        +ToolCallInfo[] tool_calls
    }
    class ToolCallInfo {
        +string id
        +string name
        +dict args
        +any result
        +string status
    }
    class MemoryContext {
        +Preference[] preferences
        +Entity[] entities
        +string[] recent_topics
    }
    class ReasoningTraceResponse {
        +string id
        +string task
        +boolean success
        +ReasoningStepResponse[] steps
    }

    ChatRequest ..> ChatMessage : "Generates"
    ChatMessage "1" *-- "many" ToolCallInfo : "contains"
    MemoryContext "1" *-- "many" Preference : "aggregates"
    ReasoningTraceResponse "1" *-- "many" ReasoningStepResponse : "tracks"
```

**Sources:** [examples/lennys-memory/backend/src/api/schemas.py:10-185]()

---

## Internal Logic: Preference Extraction

The `/chat` route includes logic to automatically capture user preferences from natural language without explicit tool calls.

**Preference Indicators:**
The system monitors for keywords such as: `"i prefer"`, `"i like"`, `"i want"`, `"please use"`, `"avoid"`, and `"don't give me"`.

**Classification Categories:**
1.  **format**: Matches keywords like `"summary"`, `"bullet"`, `"concise"`.
2.  **content**: Matches keywords like `"topic"`, `"guest"`, `"episode"`.
3.  **topics**: Matches domain-specific keywords like `"growth"`, `"product"`, `"startup"`.

**Sources:** [examples/lennys-memory/backend/src/api/routes/chat.py:56-175]()

---

## Error Handling and Serialization

### `safe_serialize`
To ensure complex Neo4j objects and Pydantic models can be streamed via SSE, the backend uses a recursive `safe_serialize` function. It handles:
*   `uuid.UUID` to `str` conversion. [examples/lennys-memory/backend/src/api/routes/chat.py:41-42]()
*   `model_dump()` for Pydantic objects. [examples/lennys-memory/backend/src/api/routes/chat.py:47-48]()
*   Recursive dict/list cleaning. [examples/lennys-memory/backend/src/api/routes/chat.py:43-46]()

### API Timeouts
The frontend API client (`api.ts`) implements a default timeout of **10,000ms** (10 seconds) for all non-streaming requests using `AbortController`.

**Sources:** [examples/lennys-memory/frontend/src/lib/api.ts:16-55]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/modules/ROOT/images/diagrams/excalidraw/adk-memory-service.excalidraw](docs/modules/ROOT/images/diagrams/excalidraw/adk-memory-service.excalidraw)
- [docs/modules/ROOT/pages/explanation/framework-comparison.adoc](docs/modules/ROOT/pages/explanation/framework-comparison.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-bedrock-embeddings.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-bedrock-embeddings.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-hybrid-memory.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-hybrid-memory.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/index.adoc](docs/modules/ROOT/pages/how-to/integrations/index.adoc)
- [docs/modules/ROOT/pages/reference/environment-variables.adoc](docs/modules/ROOT/pages/reference/environment-variables.adoc)
- [docs/modules/ROOT/pages/tutorials/strands-agent-quickstart.adoc](docs/modules/ROOT/pages/tutorials/strands-agent-quickstart.adoc)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py](examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)

</details>



The `neo4j-agent-memory` library is designed to be framework-agnostic at its core, but it provides a robust suite of integrations to bridge the gap between popular AI agent frameworks and the Neo4j-backed memory architecture [README.md:25-26](). These integrations allow developers to add persistent, graph-native memory to existing agents with minimal code changes.

This page provides a high-level overview of the available integrations and the Model Context Protocol (MCP) server.

## Model Context Protocol (MCP) Server

The repository includes a built-in MCP server that allows any MCP-compatible AI assistant (such as Claude Desktop, Claude Code, or Cursor) to use Neo4j as a persistent memory backend [README.md:35-37]().

The server exposes 16 specialized tools across "core" and "extended" profiles, enabling agents to search context, manage entities, and track reasoning traces directly through the protocol [CLAUDE.md:101-102](). It supports multiple transport layers, including `stdio`, `SSE`, and `HTTP` [CLAUDE.md:101-101]().

For deployment options, tool definitions, and session strategies, see **[MCP Server](#6.1)**.

## Framework Adapters

Official adapters are provided for the most common Python-based agent frameworks. These adapters map framework-specific abstractions (like LangChain's `BaseChatMemory` or LlamaIndex's `BaseMemory`) to the `MemoryClient`'s three-layer architecture [docs/modules/ROOT/pages/how-to/integrations/index.adoc:7-8]().

### Supported Frameworks
*   **LangChain**: Provides `Neo4jAgentMemory` and `Neo4jMemoryRetriever` for chains and RAG pipelines [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:15-25]().
*   **PydanticAI**: Uses `MemoryDependency` for modern type-safe dependency injection and automatic reasoning trace recording [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:17-62]().
*   **LlamaIndex**: Offers `Neo4jLlamaIndexMemory` with native `TextNode` support for RAG applications [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:18-27]().
*   **CrewAI**: Enables shared memory across multi-agent systems via `Neo4jCrewMemory` [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:19-73]().
*   **OpenAI Agents SDK**: Provides `Neo4jOpenAIMemory` and OpenAI-format function tools [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:20-38]().
*   **AWS Strands**: Integrates via `context_graph_tools()` to provide Bedrock-powered agents with graph memory [docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc:67-75]().

For implementation details and quick-start examples for each framework, see **[Framework Integrations](#6.2)**.

## Cloud Ecosystem Integrations

### Google Cloud (ADK)
The Google Agent Development Kit (ADK) integration centers around the `Neo4jMemoryService` [docs/modules/ROOT/pages/how-to/integrations/google-cloud.adoc:144-146](). It is specifically designed to work with Vertex AI embeddings and provides seamless session ingestion from Google's agent framework [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py:57-64]().

For details on the `Neo4jMemoryService` and Vertex AI pipeline, see **[Google ADK Integration](#6.3)**.

### Microsoft Agent Framework
This integration provides `Neo4jMicrosoftMemory` and a specialized `Neo4jContextProvider` [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:214-219](). It uniquely leverages Neo4j's Graph Data Science (GDS) capabilities for advanced context retrieval, such as PageRank-based importance and similarity paths [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:51-58]().

For details on the `Neo4jChatMessageStore` and GDS-enhanced memory, see **[Microsoft Agent Framework Integration](#6.4)**.

## Integration Architecture

The following diagram illustrates how the `MemoryIntegration` convenience layer acts as a unified interface for various framework-specific adapters.

### Diagram: Framework Integration Flow
```mermaid
graph TD
    subgraph "Agent Framework Space"
        [LangChain_Agent] --> |"Neo4jAgentMemory"| MI["MemoryIntegration"]
        [PydanticAI_Agent] --> |"MemoryDependency"| MI
        [LlamaIndex_Agent] --> |"Neo4jLlamaIndexMemory"| MI
        [Strands_Agent] --> |"context_graph_tools"| MI
    end

    subgraph "Library Core Space"
        MI --> |"manages"| MC["MemoryClient"]
        MC --> |"writes"| STM["ShortTermMemory"]
        MC --> |"writes"| LTM["LongTermMemory"]
        MC --> |"writes"| RM["ReasoningMemory"]
    end

    subgraph "Data Entity Space"
        STM --> |"Cypher"| N_MSG[":Message"]
        LTM --> |"Cypher"| N_ENT[":Entity"]
        RM --> |"Cypher"| N_STEP[":ReasoningStep"]
    end
```
**Sources:** [src/neo4j_agent_memory/integration.py:1-20](), [src/neo4j_agent_memory/integrations/langchain/__init__.py:1-10](), [src/neo4j_agent_memory/integrations/pydantic_ai/__init__.py:1-10](), [CLAUDE.md:152-159]()

### Diagram: Google ADK Service Mapping
This diagram maps the Google ADK interface to the underlying library components used in the `FinancialMemoryService`.

```mermaid
graph LR
    subgraph "Natural Language / ADK Space"
        User["User Message"] --> ADK_S["Neo4jMemoryService"]
        ADK_S --> |"search_memory()"| Context["Context Window"]
    end

    subgraph "Code Entity Space"
        ADK_S --> |"wraps"| MC["MemoryClient"]
        MC --> |"uses"| VEP["VertexAIEmbeddingProvider"]
        MC --> |"config"| EC["ExtractionConfig"]
        ADK_S --> |"calls"| LTM["LongTermMemory.add_entity"]
    end
```
**Sources:** [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py:17-107](), [src/neo4j_agent_memory/integrations/google_adk/__init__.py:1-20]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/cloudrun/Dockerfile](deploy/cloudrun/Dockerfile)
- [deploy/mcpb/README.md](deploy/mcpb/README.md)
- [deploy/mcpb/manifest.json](deploy/mcpb/manifest.json)
- [docs/modules/ROOT/pages/how-to/create-context-graph-mcp.adoc](docs/modules/ROOT/pages/how-to/create-context-graph-mcp.adoc)
- [docs/modules/ROOT/pages/reference/mcp-tools.adoc](docs/modules/ROOT/pages/reference/mcp-tools.adoc)
- [docs/modules/ROOT/pages/tutorials/mcp-server.adoc](docs/modules/ROOT/pages/tutorials/mcp-server.adoc)
- [examples/google_cloud_integration/mcp_server_demo.py](examples/google_cloud_integration/mcp_server_demo.py)
- [src/neo4j_agent_memory/integration.py](src/neo4j_agent_memory/integration.py)
- [src/neo4j_agent_memory/mcp/__init__.py](src/neo4j_agent_memory/mcp/__init__.py)
- [src/neo4j_agent_memory/mcp/_common.py](src/neo4j_agent_memory/mcp/_common.py)
- [src/neo4j_agent_memory/mcp/_prompts.py](src/neo4j_agent_memory/mcp/_prompts.py)
- [src/neo4j_agent_memory/mcp/_resources.py](src/neo4j_agent_memory/mcp/_resources.py)
- [src/neo4j_agent_memory/mcp/_tools.py](src/neo4j_agent_memory/mcp/_tools.py)
- [src/neo4j_agent_memory/mcp/server.py](src/neo4j_agent_memory/mcp/server.py)
- [tests/examples/test_google_cloud_integration.py](tests/examples/test_google_cloud_integration.py)
- [tests/unit/mcp/conftest.py](tests/unit/mcp/conftest.py)
- [tests/unit/mcp/test_fastmcp_tools.py](tests/unit/mcp/test_fastmcp_tools.py)
- [tests/unit/mcp/test_mcp_prompts.py](tests/unit/mcp/test_mcp_prompts.py)
- [tests/unit/mcp/test_mcp_resources.py](tests/unit/mcp/test_mcp_resources.py)
- [tests/unit/mcp/test_mcp_server.py](tests/unit/mcp/test_mcp_server.py)
- [tests/unit/test_integration.py](tests/unit/test_integration.py)

</details>



The Model Context Protocol (MCP) server for Neo4j Agent Memory provides a standardized interface for AI platforms (like Claude Desktop, Cursor, or VS Code Copilot) to interact with the three-layer memory architecture. It exposes memory capabilities as tools, resources, and prompts using the `FastMCP` framework [src/neo4j_agent_memory/mcp/server.py:1-9]().

## Architecture and Data Flow

The MCP server acts as a bridge between the MCP-compliant client (the "Host") and the underlying `MemoryClient`. It uses `MemoryIntegration` to orchestrate high-level operations like automatic entity extraction and preference detection during message storage [src/neo4j_agent_memory/mcp/server.py:88-94]().

### MCP Server Components
The following diagram illustrates the relationship between the MCP server entities and the core library.

**MCP to Code Entity Mapping**
```mermaid
graph TD
    subgraph "MCP Space"
        Host["MCP Host (e.g. Claude Desktop)"]
        Tools["MCP Tools (memory_search, etc.)"]
        Resources["MCP Resources (memory://context/...)"]
        Prompts["MCP Prompts (memory-conversation)"]
    end

    subgraph "Code Entity Space (neo4j_agent_memory.mcp)"
        Server["create_mcp_server()"]
        Integration["MemoryIntegration"]
        Observer["MemoryObserver"]
        FastMCP["FastMCP Instance"]
    end

    subgraph "Core Library Space"
        Client["MemoryClient"]
        Neo4j["Neo4j Database"]
    end

    Host -- "JSON-RPC" --> FastMCP
    FastMCP -- "Registers" --> Tools
    FastMCP -- "Registers" --> Resources
    FastMCP -- "Registers" --> Prompts
    
    Server -- "Initializes" --> FastMCP
    Server -- "Lifespan Context" --> Integration
    Integration -- "Uses" --> Client
    Integration -- "Managed by" --> Observer
    Client -- "Cypher/Bolt" --> Neo4j
```
Sources: [src/neo4j_agent_memory/mcp/server.py:26-116](), [src/neo4j_agent_memory/integration.py:47-82]()

## Tool Profiles

The server supports two distinct tool profiles to balance capability with context window constraints:

| Profile | Tool Count | Description |
| :--- | :--- | :--- |
| **Core** | 6 | Essential read/write cycle: search, get context, store message, add entity/preference/fact. [src/neo4j_agent_memory/mcp/server.py:7](), [src/neo4j_agent_memory/mcp/_tools.py:84-86]() |
| **Extended** | 16 | Full surface: Includes conversation history, session listing, graph export, reasoning traces, and raw graph queries. [src/neo4j_agent_memory/mcp/server.py:8](), [src/neo4j_agent_memory/mcp/_tools.py:77-78]() |

### Core Tools Detail
- `memory_search`: Hybrid vector + graph search across all memory types [src/neo4j_agent_memory/mcp/_tools.py:88-117]().
- `memory_get_context`: Assembles conversation history and relevant long-term memories for LLM consumption [src/neo4j_agent_memory/mcp/_tools.py:120-152]().
- `memory_store_message`: Persists messages and triggers background extraction of entities and preferences [src/neo4j_agent_memory/mcp/_tools.py:155-181]().

Sources: [src/neo4j_agent_memory/mcp/_tools.py:69-181](), [tests/unit/mcp/test_fastmcp_tools.py:19-43]()

## Session Strategies

The server manages session identity through the `MemoryIntegration` layer, allowing different persistence models:

1.  **`per_conversation`**: Generates a new UUID for every instance. This is the default [src/neo4j_agent_memory/integration.py:37-38]().
2.  **`per_day`**: Resolves to `{user_id}-YYYY-MM-DD`, useful for daily logs [src/neo4j_agent_memory/integration.py:40-41]().
3.  **`persistent`**: Uses a single static `user_id` [src/neo4j_agent_memory/integration.py:43-44]().

Sources: [src/neo4j_agent_memory/integration.py:34-45](), [src/neo4j_agent_memory/integration.py:154-177]()

## Resources and Prompts

### Resources
Resources provide auto-injected context to the LLM via URI-like structures:
- `memory://context/{session_id}`: The primary resource for loading session context [src/neo4j_agent_memory/mcp/_resources.py:40-47]().
- `memory://entities`: A catalog of known entities in the graph [src/neo4j_agent_memory/mcp/_resources.py:70-76]().
- `memory://preferences`: A categorized list of user preferences [src/neo4j_agent_memory/mcp/_resources.py:98-104]().

### Prompts
Prompts serve as "slash commands" to guide the agent's behavior:
- `memory-conversation`: Instructs the agent to initialize memory and use tools during the chat [src/neo4j_agent_memory/mcp/_prompts.py:36-43]().
- `memory-reasoning`: A workflow for recording multi-step reasoning traces [src/neo4j_agent_memory/mcp/_prompts.py:72-79]().

Sources: [src/neo4j_agent_memory/mcp/_resources.py:25-143](), [src/neo4j_agent_memory/mcp/_prompts.py:21-129]()

## Deployment Options

### Cloud Run
The MCP server can be containerized and deployed to Google Cloud Run using the provided `Dockerfile`. It uses the `sse` (Server-Sent Events) transport for HTTP-based communication [deploy/cloudrun/Dockerfile:1-43]().

**Cloud Run Deployment Data Flow**
```mermaid
sequenceDiagram
    participant Host as MCP Host (SSE Client)
    participant LB as Cloud Run Load Balancer
    participant Server as mcp.server.run_server
    participant Integ as MemoryIntegration
    participant Neo4j as Neo4j Instance

    Host->>LB: POST /sse (Command)
    LB->>Server: Forward JSON-RPC
    Server->>Integ: Resolve Session/Extract
    Integ->>Neo4j: Cypher Query
    Neo4j-->>Integ: Graph Results
    Integ-->>Server: Formatted Result
    Server-->>Host: SSE Event (Result)
```
Sources: [deploy/cloudrun/Dockerfile:43](), [src/neo4j_agent_memory/mcp/server.py:26-106]()

### Claude Desktop Extension
To use the server locally with Claude Desktop, add the following to the `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "neo4j-memory": {
      "command": "uv",
      "args": [
        "--directory", "/path/to/agent-memory",
        "run", "neo4j-agent-memory", "mcp", "serve"
      ],
      "env": {
        "NEO4J_URI": "bolt://localhost:7687",
        "NEO4J_USER": "neo4j",
        "NEO4J_PASSWORD": "your-password"
      }
    }
  }
}
```
Sources: [src/neo4j_agent_memory/mcp/server.py:1-12](), [deploy/cloudrun/Dockerfile:7-12]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/enrichment_example.py](examples/enrichment_example.py)
- [examples/google_cloud_integration/adk_memory_service.py](examples/google_cloud_integration/adk_memory_service.py)
- [examples/langchain_agent.py](examples/langchain_agent.py)
- [src/neo4j_agent_memory/graph/schema.py](src/neo4j_agent_memory/graph/schema.py)
- [src/neo4j_agent_memory/integrations/base.py](src/neo4j_agent_memory/integrations/base.py)
- [src/neo4j_agent_memory/integrations/crewai/memory.py](src/neo4j_agent_memory/integrations/crewai/memory.py)
- [src/neo4j_agent_memory/integrations/langchain/memory.py](src/neo4j_agent_memory/integrations/langchain/memory.py)
- [src/neo4j_agent_memory/integrations/langchain/retriever.py](src/neo4j_agent_memory/integrations/langchain/retriever.py)
- [src/neo4j_agent_memory/integrations/llamaindex/memory.py](src/neo4j_agent_memory/integrations/llamaindex/memory.py)
- [src/neo4j_agent_memory/integrations/openai_agents/__init__.py](src/neo4j_agent_memory/integrations/openai_agents/__init__.py)
- [src/neo4j_agent_memory/integrations/openai_agents/memory.py](src/neo4j_agent_memory/integrations/openai_agents/memory.py)
- [src/neo4j_agent_memory/integrations/openai_agents/tracing.py](src/neo4j_agent_memory/integrations/openai_agents/tracing.py)
- [src/neo4j_agent_memory/integrations/pydantic_ai/memory.py](src/neo4j_agent_memory/integrations/pydantic_ai/memory.py)
- [src/neo4j_agent_memory/integrations/strands/tools.py](src/neo4j_agent_memory/integrations/strands/tools.py)
- [src/neo4j_agent_memory/llm/adapters/sentence_transformers.py](src/neo4j_agent_memory/llm/adapters/sentence_transformers.py)
- [src/neo4j_agent_memory/llm/factory.py](src/neo4j_agent_memory/llm/factory.py)
- [src/neo4j_agent_memory/memory/short_term.py](src/neo4j_agent_memory/memory/short_term.py)
- [src/neo4j_agent_memory/testing/mocks.py](src/neo4j_agent_memory/testing/mocks.py)
- [tests/examples/test_crewai_example.py](tests/examples/test_crewai_example.py)
- [tests/examples/test_enrichment_example.py](tests/examples/test_enrichment_example.py)
- [tests/examples/test_llamaindex_example.py](tests/examples/test_llamaindex_example.py)
- [tests/integration/test_crewai_integration.py](tests/integration/test_crewai_integration.py)
- [tests/integration/test_llamaindex_integration.py](tests/integration/test_llamaindex_integration.py)
- [tests/unit/integrations/test_strands.py](tests/unit/integrations/test_strands.py)
- [tests/unit/llm/test_foundations.py](tests/unit/llm/test_foundations.py)
- [tests/unit/test_index_validate.py](tests/unit/test_index_validate.py)
- [tests/unit/test_models.py](tests/unit/test_models.py)

</details>



This page documents the framework-specific adapters provided by the `neo4j-agent-memory` library. These integrations allow developers to plug Neo4j-backed agent memory into existing AI ecosystems like LangChain, LlamaIndex, CrewAI, Pydantic AI, OpenAI Agents, and AWS Strands with minimal boilerplate.

## Overview of Integration Architecture

The integration layer bridges framework-specific protocols (e.g., LangChain's `BaseChatMessageHistory` or LlamaIndex's `BaseMemory`) to the `MemoryClient` [src/neo4j_agent_memory/memory/short_term.py:1-10](). Most adapters follow a common pattern:
1.  **State Mapping**: Converting framework message objects (e.g., `ChatMessage`) to the internal Neo4j schema.
2.  **Context Injection**: Providing tools or retrievers that query the Context Graph during the agent's reasoning cycle.
3.  **Persistence**: Automatically saving conversation turns to the Short-Term memory layer.

### Framework to Code Entity Mapping

The following diagram maps external framework concepts to the specific implementation classes in the codebase.

"Framework to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language / Framework Space"
        LC["LangChain Chain/Agent"]
        LI["LlamaIndex Agent"]
        AWS["AWS Strands Agent"]
        OAI["OpenAI Agent"]
    end

    subgraph "Code Entity Space (neo4j-agent-memory)"
        LCM["Neo4jChatMessageHistory"]
        LIM["Neo4jLlamaIndexMemory"]
        STT["context_graph_tools"]
        OAM["Neo4jOpenAIMemory"]
        MC["MemoryClient"]
    end

    LC --> LCM
    LI --> LIM
    AWS --> STT
    OAI --> OAM

    LCM --> MC
    LIM --> MC
    STT --> MC
    OAM --> MC
```
Sources: [src/neo4j_agent_memory/integrations/llamaindex/memory.py:26-43](), [src/neo4j_agent_memory/integrations/strands/tools.py:1-22](), [src/neo4j_agent_memory/integrations/openai_agents/memory.py:19-44]()

---

## LlamaIndex Integration

The LlamaIndex integration provides a `Neo4jLlamaIndexMemory` class that inherits from LlamaIndex's `BaseMemory` [src/neo4j_agent_memory/integrations/llamaindex/memory.py:26-30]().

### Key Features
*   **Semantic Retrieval**: When `aget(input="...")` is called, the adapter performs a vector search across conversation history and entities [tests/integration/test_llamaindex_integration.py:99-125]().
*   **Role Mapping**: Handles conversion between `MessageRole.USER/ASSISTANT` and Neo4j roles [src/neo4j_agent_memory/integrations/llamaindex/memory.py:78-91]().
*   **MCP Support**: Includes specialized logic to extract text from Model Context Protocol (MCP) `CallToolResult` strings [src/neo4j_agent_memory/integrations/llamaindex/memory.py:128-149]().

### Data Flow: LlamaIndex Memory
```mermaid
sequenceDiagram
    participant Agent as LlamaIndex Agent
    participant Mem as Neo4jLlamaIndexMemory
    participant Client as MemoryClient
    participant DB as Neo4j Graph

    Agent->>Mem: put(ChatMessage)
    Mem->>Client: short_term.add_message()
    Client->>DB: MERGE (m:Message)
    Agent->>Mem: aget(input="query")
    Mem->>Client: get_context(query)
    Client->>DB: Vector Search (Short + Long Term)
    DB-->>Mem: Context Results
    Mem-->>Agent: List[ChatMessage]
```
Sources: [src/neo4j_agent_memory/integrations/llamaindex/memory.py:178-200](), [tests/integration/test_llamaindex_integration.py:74-97]()

---

## AWS Strands Integration

The Strands integration is designed for AWS Strands Agents. It provides a factory function `context_graph_tools` that returns a set of `@tool` decorated functions [src/neo4j_agent_memory/integrations/strands/tools.py:3-16]().

### Tool Implementation details
*   **Synchronous Wrapper**: Since Strands tools are often synchronous but `MemoryClient` is async, the integration uses `_run_async` with a `ThreadPoolExecutor` to bridge the two [src/neo4j_agent_memory/integrations/strands/tools.py:44-64]().
*   **Client Caching**: To prevent exhausting Neo4j connections, it maintains a module-level `_client_cache` keyed by connection URI [src/neo4j_agent_memory/integrations/strands/tools.py:35-36]().
*   **Search Context Tool**: Implements `search_context` which searches across messages, entities, and preferences simultaneously [src/neo4j_agent_memory/integrations/strands/tools.py:156-200]().

Sources: [src/neo4j_agent_memory/integrations/strands/tools.py:67-135](), [tests/unit/integrations/test_strands.py:152-176]()

---

## OpenAI Agents Integration

The `Neo4jOpenAIMemory` class provides persistent storage for the OpenAI Agents SDK [src/neo4j_agent_memory/integrations/openai_agents/memory.py:19-25]().

### Core Functions
*   **`save_message`**: Captures roles, content, and crucially, `tool_calls` and `tool_call_id` into the message metadata [src/neo4j_agent_memory/integrations/openai_agents/memory.py:112-148]().
*   **`get_conversation`**: Reconstructs the conversation in the specific OpenAI list-of-dicts format required by their API [src/neo4j_agent_memory/integrations/openai_agents/memory.py:150-191]().
*   **`get_context`**: A high-level helper that aggregates Short-Term, Long-Term, and Reasoning memory into a single system prompt string [src/neo4j_agent_memory/integrations/openai_agents/memory.py:79-110]().

Sources: [src/neo4j_agent_memory/integrations/openai_agents/memory.py:46-62](), [src/neo4j_agent_memory/integrations/openai_agents/memory.py:172-189]()

---

## LangChain and Other Integrations

### LangChain
The LangChain integration provides:
*   `Neo4jChatMessageHistory`: Implements `BaseChatMessageHistory` for storing and retrieving messages.
*   `Neo4jMemoryRetriever`: A specialized retriever for semantic search over the graph.

### Pydantic AI
The `PydanticAI` integration (used in the "Lenny's Memory" demo) leverages `MemoryClient` directly within agent tools to manage state and extract entities [src/neo4j_agent_memory/integrations/pydantic_ai/memory.py:1-20]().

### Implementation Summary Table

| Framework | Primary Class/Function | Key Dependency |
| :--- | :--- | :--- |
| **LlamaIndex** | `Neo4jLlamaIndexMemory` | `llama-index-core` |
| **AWS Strands** | `context_graph_tools` | `strands-agents` |
| **OpenAI Agents** | `Neo4jOpenAIMemory` | `openai` |
| **LangChain** | `Neo4jChatMessageHistory` | `langchain-core` |
| **Pydantic AI** | `MemoryClient` (Direct) | `pydantic-ai` |

Sources: [src/neo4j_agent_memory/integrations/llamaindex/memory.py:11-13](), [src/neo4j_agent_memory/integrations/strands/tools.py:148-154](), [src/neo4j_agent_memory/integrations/openai_agents/memory.py:16-18]()

---

# Page: Google ADK Integration

# Google ADK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/google_adk_demo/demo.py](examples/google_adk_demo/demo.py)
- [examples/google_cloud_integration/full_pipeline.py](examples/google_cloud_integration/full_pipeline.py)
- [src/neo4j_agent_memory/integrations/agentcore/hybrid.py](src/neo4j_agent_memory/integrations/agentcore/hybrid.py)
- [src/neo4j_agent_memory/integrations/agentcore/memory_provider.py](src/neo4j_agent_memory/integrations/agentcore/memory_provider.py)
- [src/neo4j_agent_memory/integrations/agentcore/types.py](src/neo4j_agent_memory/integrations/agentcore/types.py)
- [src/neo4j_agent_memory/integrations/google_adk/memory_service.py](src/neo4j_agent_memory/integrations/google_adk/memory_service.py)
- [src/neo4j_agent_memory/integrations/strands/config.py](src/neo4j_agent_memory/integrations/strands/config.py)
- [tests/integration/test_aws_integration.py](tests/integration/test_aws_integration.py)
- [tests/integration/test_google_adk_integration.py](tests/integration/test_google_adk_integration.py)
- [tests/unit/integrations/test_google_adk.py](tests/unit/integrations/test_google_adk.py)

</details>



The Google Agent Development Kit (ADK) integration provides a persistent memory backend for Google agents using Neo4j. It implements the `BaseMemoryService` interface, allowing Google Cloud developers to store session history, extract entities, and perform semantic searches across structured and unstructured memory within the Google Cloud ecosystem.

## Overview

The integration centers around the `Neo4jMemoryService` class, which bridges the Google ADK's expected memory interface with the `MemoryClient` of the `neo4j-agent-memory` library. This allows agents built with ADK to leverage the three-layer memory architecture (Short-Term, Long-Term, and Reasoning) while remaining compatible with Google’s agent standards.

### Key Capabilities
- **Session Persistence**: Automatic storage of ADK session messages into Neo4j [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:132-180]().
- **Hybrid Search**: Semantic search across messages, entities, and user preferences using a single query interface [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:182-255]().
- **Vertex AI Compatibility**: Native support for Google Vertex AI embeddings via the `VertexAIEmbedder` [examples/google_cloud_integration/full_pipeline.py:91-117]().

---

## Technical Implementation

### Data Flow: ADK to Neo4j

The following diagram illustrates how data flows from a Google ADK agent through the `Neo4jMemoryService` into the underlying storage layers.

**Google ADK Data Flow**
```mermaid
graph TD
    subgraph "Google ADK Space"
        ADK_Agent["ADK Agent"]
        ADK_Session["Session Object / Dict"]
    end

    subgraph "Integration Layer"
        NMS["Neo4jMemoryService"]
        Conv["message_to_memory_entry"]
        ConvEnt["entity_to_memory_entry"]
    end

    subgraph "Code Entity Space (neo4j-agent-memory)"
        MC["MemoryClient"]
        ST["ShortTermMemory"]
        LT["LongTermMemory"]
    end

    ADK_Agent -->|add_session_to_memory| NMS
    ADK_Session -->|extract_messages| NMS
    NMS -->|add_message| ST
    NMS -->|search_memory| MC
    MC -->|search_messages| ST
    MC -->|search_entities| LT
    MC -->|search_preferences| LT
    LT --> ConvEnt
    ST --> Conv
```
Sources: [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:62-105](), [src/neo4j_agent_memory/integrations/google_adk/types.py:47-54]()

### The Neo4jMemoryService Class

The `Neo4jMemoryService` is the primary entry point. It requires an initialized `MemoryClient` and can be configured to toggle specific memory features.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `user_id` | `str \| None` | Identifier for personalization and multi-tenancy [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:117](). |
| `include_entities` | `bool` | If True, search results include extracted entities [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:118](). |
| `include_preferences` | `bool` | If True, search results include user preferences [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:119](). |
| `extract_on_store` | `bool` | If True, triggers the extraction pipeline during session storage [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:120](). |

#### Session Ingestion
The `add_session_to_memory` method parses ADK session objects, iterates through messages, and commits them to the `ShortTermMemory` store [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:132-180](). If `extract_on_store` is enabled, the library's extraction pipeline is triggered to identify entities and facts immediately [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:174]().

#### Semantic Search
The `search_memory` method executes a hybrid search. It queries:
1. **Messages**: Vector search in `short_term.search_messages` [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:213-225]().
2. **Entities**: Vector + Graph search in `long_term.search_entities` [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:227-239]().
3. **Preferences**: Vector search in `long_term.search_preferences` [src/neo4j_agent_memory/integrations/google_adk/memory_service.py:241-253]().

Results are converted into ADK-compatible `MemoryEntry` objects [src/neo4j_agent_memory/integrations/google_adk/types.py:47-52]().

---

## Google Cloud Pipeline

The integration is designed to run within the Google Cloud ecosystem, utilizing Vertex AI for embeddings and potentially deploying as a service on Cloud Run.

### Vertex AI Embeddings
The `VertexAIEmbedder` provides native integration with Google's embedding models (e.g., `text-embedding-004`). It is configured via the `MemorySettings` object [examples/google_cloud_integration/full_pipeline.py:54-62]().

**Embedding Configuration Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Find research projects'"]
    end

    subgraph "Code Entity Space"
        VAI["VertexAIEmbedder"]
        MS["MemorySettings"]
        MC["MemoryClient"]
        NP["Neo4jConfig"]
    end

    subgraph "Google Cloud"
        Model["text-embedding-004"]
    end

    UserQuery --> MC
    MC --> MS
    MS --> VAI
    VAI -->|API Call| Model
    MS --> NP
```
Sources: [examples/google_cloud_integration/full_pipeline.py:54-78](), [examples/google_adk_demo/demo.py:26-33]()

### Implementation Example
A typical setup involves initializing the `MemoryClient` with Vertex AI settings and passing it to the `Neo4jMemoryService`.

```python
# snippet inspired by examples/google_adk_demo/demo.py
settings = MemorySettings(
    neo4j=Neo4jConfig(uri=uri, password=SecretStr(pwd)),
    embedding=from_provider("vertex_ai/text-embedding-004", project_id=project)
)

async with MemoryClient(settings) as client:
    memory_service = Neo4jMemoryService(
        memory_client=client,
        user_id="user-123"
    )
    # Store session
    await memory_service.add_session_to_memory(adk_session)
```
Sources: [examples/google_adk_demo/demo.py:40-73](), [examples/google_cloud_integration/full_pipeline.py:54-62]()

---

## Type Mapping and Conversions

The integration provides utility functions to map internal library models to ADK-compatible structures defined in `src/neo4j_agent_memory/integrations/google_adk/types.py`.

| Function | Input Type | Output Type | Role |
| :--- | :--- | :--- | :--- |
| `message_to_memory_entry` | `Message` | `MemoryEntry` | Converts short-term messages for search results [src/neo4j_agent_memory/integrations/google_adk/types.py:51](). |
| `entity_to_memory_entry` | `Entity` | `MemoryEntry` | Formats graph entities into text-based memories [src/neo4j_agent_memory/integrations/google_adk/types.py:50](). |
| `preference_to_memory_entry` | `Preference` | `MemoryEntry` | Converts learned user preferences [src/neo4j_agent_memory/integrations/google_adk/types.py:52](). |
| `session_message_from_dict` | `dict` | `SessionMessage` | Normalizes raw ADK input data [src/neo4j_agent_memory/integrations/google_adk/types.py:53](). |

Sources: [src/neo4j_agent_memory/integrations/google_adk/types.py:47-54](), [tests/unit/integrations/test_google_adk.py:44-103]()

---

# Page: Microsoft Agent Framework Integration

# Microsoft Agent Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/microsoft_agent_retail_assistant/backend/agent.py](examples/microsoft_agent_retail_assistant/backend/agent.py)
- [examples/microsoft_agent_retail_assistant/backend/main.py](examples/microsoft_agent_retail_assistant/backend/main.py)
- [examples/microsoft_agent_retail_assistant/backend/requirements.txt](examples/microsoft_agent_retail_assistant/backend/requirements.txt)
- [examples/microsoft_agent_retail_assistant/backend/tools/cart.py](examples/microsoft_agent_retail_assistant/backend/tools/cart.py)
- [examples/microsoft_agent_retail_assistant/backend/tools/inventory.py](examples/microsoft_agent_retail_assistant/backend/tools/inventory.py)
- [examples/microsoft_agent_retail_assistant/backend/tools/product_search.py](examples/microsoft_agent_retail_assistant/backend/tools/product_search.py)
- [examples/microsoft_agent_retail_assistant/backend/tools/recommendations.py](examples/microsoft_agent_retail_assistant/backend/tools/recommendations.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/__init__.py](src/neo4j_agent_memory/integrations/microsoft_agent/__init__.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py](src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py](src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/gds.py](src/neo4j_agent_memory/integrations/microsoft_agent/gds.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/memory.py](src/neo4j_agent_memory/integrations/microsoft_agent/memory.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/tools.py](src/neo4j_agent_memory/integrations/microsoft_agent/tools.py)
- [src/neo4j_agent_memory/integrations/microsoft_agent/tracing.py](src/neo4j_agent_memory/integrations/microsoft_agent/tracing.py)
- [tests/integration/test_microsoft_agent_integration.py](tests/integration/test_microsoft_agent_integration.py)
- [tests/unit/integrations/test_microsoft_agent.py](tests/unit/integrations/test_microsoft_agent.py)

</details>



This page documents the integration between the Neo4j Agent Memory library and the Microsoft Agent Framework. It details the specialized adapters that allow Neo4j to serve as a persistent short-term, long-term, and reasoning memory provider for Microsoft agents.

## Overview

The integration is built around the `agent-framework` package and provides three primary components:
1.  **`Neo4jContextProvider`**: A `BaseContextProvider` that injects memory context into agent runs.
2.  **`Neo4jChatMessageStore`**: A `BaseHistoryProvider` for persistent conversation storage.
3.  **`Neo4jMicrosoftMemory`**: A high-level wrapper providing agent-callable tools and unified memory access.

Sources: [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py:37-73](), [src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py:23-55]()

## Architecture and Data Flow

The integration follows the Microsoft Agent Framework's pipeline pattern, where providers are hooked into the `before_run` and `after_run` lifecycle events of an agent.

### System Architecture Diagram

This diagram illustrates how the Microsoft Agent Framework entities interact with the Neo4j-backed code entities.

```mermaid
graph TD
    subgraph "Microsoft Agent Framework Space"
        Agent["Agent (SupportsAgentRun)"]
        SContext["SessionContext"]
        ASession["AgentSession"]
    end

    subgraph "Neo4j Integration Space"
        NCP["Neo4jContextProvider"]
        NMS["Neo4jChatMessageStore"]
        NMM["Neo4jMicrosoftMemory"]
        MClient["MemoryClient"]
    end

    subgraph "Neo4j Database"
        GraphDB[("( ( Neo4j ) )")]
    end

    Agent -- "1. before_run()" --> NCP
    Agent -- "1. before_run()" --> NMS
    NCP -- "Query Context" --> MClient
    NMS -- "Load History" --> MClient
    MClient -- "Cypher/Vector" --> GraphDB

    NCP -- "Inject instructions" --> SContext
    NMS -- "Inject messages" --> SContext

    Agent -- "2. after_run()" --> NCP
    Agent -- "2. after_run()" --> NMS
    NCP -- "Extract Entities" --> MClient
    NMS -- "Save Messages" --> MClient
```
Sources: [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py:153-173](), [src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py:106-133]()

## Core Components

### Neo4jContextProvider
The `Neo4jContextProvider` is responsible for retrieving relevant information from the knowledge graph and injecting it into the agent's system prompt as "context instructions".

*   **`before_run`**: Extracts a query from the user's input messages and performs a multi-prong search across short-term, long-term, and reasoning memory. It formats these into a text block using a `context_template` [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py:153-180]().
*   **`after_run`**: If `extract_entities` is enabled, it processes the agent's response to identify and store new entities in the graph [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py:256-270]().
*   **Background Extraction**: Supports non-blocking entity extraction via an internal task queue to minimize latency for the end user [src/neo4j_agent_memory/integrations/microsoft_agent/context_provider.py:133-136]().

### Neo4jChatMessageStore
This component implements `BaseHistoryProvider` to handle the persistence of the conversation chain.

*   **Chronological Retrieval**: `get_messages` fetches the conversation history from Neo4j, maintaining the sequence of `NEXT_MESSAGE` relationships [src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py:106-133]().
*   **Metadata Handling**: It automatically extracts tool calls and function results from Microsoft `Message` objects and stores them as metadata in Neo4j [src/neo4j_agent_memory/integrations/microsoft_agent/chat_store.py:163-180]().

### Neo4jMicrosoftMemory and Tools
The `Neo4jMicrosoftMemory` class acts as a bridge, allowing agents to explicitly interact with their memory via tools.

| Tool Name | Functionality | Code Reference |
| :--- | :--- | :--- |
| `search_memory` | Vector search across messages, entities, and preferences. | [src/neo4j_agent_memory/integrations/microsoft_agent/tools.py:63-91]() |
| `remember_preference` | Explicitly saves a user preference (e.g., "I like Nike"). | [src/neo4j_agent_memory/integrations/microsoft_agent/tools.py:93-123]() |
| `recall_preferences` | Retrieves preferences filtered by topic or category. | [src/neo4j_agent_memory/integrations/microsoft_agent/tools.py:125-153]() |
| `search_knowledge` | Searches the knowledge graph for specific entity types. | [src/neo4j_agent_memory/integrations/microsoft_agent/tools.py:155-189]() |

## Graph Data Science (GDS) Integration
The integration supports `GDSConfig` to enhance context ranking using graph algorithms.

*   **PageRank**: Used to rank entities by centrality/importance within the retrieved context [src/neo4j_agent_memory/integrations/microsoft_agent/gds.py:158-184]().
*   **Fallback Logic**: If the GDS library is not installed on the Neo4j instance, the system automatically falls back to basic Cypher queries (e.g., degree-based ranking) to ensure functionality [src/neo4j_agent_memory/integrations/microsoft_agent/gds.py:123-156]().

Sources: [src/neo4j_agent_memory/integrations/microsoft_agent/gds.py:32-68]()

## Retail Assistant Example

The `examples/microsoft_agent_retail_assistant` demonstrates a full implementation of this integration for an e-commerce use case.

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant FastAPI as main.py
    participant Agent as agent.py
    participant NCP as Neo4jContextProvider
    participant Graph as Neo4j DB

    User->>FastAPI: POST /chat {message: "Looking for shoes"}
    FastAPI->>Agent: run_agent_stream()
    Agent->>NCP: before_run()
    NCP->>Graph: Vector search (Preferences/Entities)
    Graph-->>NCP: {pref: "Size 10", entity: "Running Shoes"}
    NCP->>Agent: Injected Context
    Agent->>Graph: search_products(query="shoes")
    Graph-->>Agent: [Product A, Product B]
    Agent-->>User: "I found these size 10 shoes..."
    Agent->>NCP: after_run()
    NCP->>Graph: add_message() & extract_entities()
```
Sources: [examples/microsoft_agent_retail_assistant/backend/main.py:141-173](), [examples/microsoft_agent_retail_assistant/backend/agent.py:80-137]()

### Key Features in Demo:
*   **Custom Product Tools**: Beyond standard memory tools, the assistant includes `search_products`, `get_product_details`, and `get_related_products` that use domain-specific Cypher queries [examples/microsoft_agent_retail_assistant/backend/agent.py:80-172]().
*   **Personalized Recommendations**: A recommendation engine that combines user preferences from long-term memory with session context (viewed products) and graph-based collaborative filtering [examples/microsoft_agent_retail_assistant/backend/tools/recommendations.py:14-42]().
*   **Cart Management**: Graph-backed shopping cart that persists across sessions using `Cart` nodes and `CONTAINS` relationships [examples/microsoft_agent_retail_assistant/backend/tools/cart.py:15-60]().

Sources: [examples/microsoft_agent_retail_assistant/backend/agent.py:34-56](), [examples/microsoft_agent_retail_assistant/backend/tools/product_search.py:14-87]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/audit-trail/README.md](examples/audit-trail/README.md)
- [examples/buffered-writes/README.md](examples/buffered-writes/README.md)
- [examples/financial-services-advisor/aws-financial-services-advisor/README.md](examples/financial-services-advisor/aws-financial-services-advisor/README.md)
- [examples/financial-services-advisor/google-cloud-financial-advisor/README.md](examples/financial-services-advisor/google-cloud-financial-advisor/README.md)

</details>



This page covers advanced usage patterns, performance optimization techniques, production deployment considerations, and known limitations of the `neo4j-agent-memory` library. For basic usage and API documentation, see the Core Library Guide ([#3]()). For configuration options, see Configuration System ([#3.4]()).

---

## 7.1 Performance Optimization

Performance optimization in `neo4j-agent-memory` focuses on four main areas: batching strategies, vector index configuration, query optimization, and caching patterns. For a deep dive, see [Performance Optimization](#7.1).

### Batching and Buffered Writes

The library provides high-throughput mechanisms to prevent blocking agent responses on database round-trips.

*   **Buffered Writes**: By setting `write_mode="buffered"`, Cypher writes are queued and executed by a background drain task [examples/buffered-writes/README.md:9-18](). This reduces user-visible latency significantly, often from hundreds of milliseconds to under 15ms [examples/buffered-writes/README.md:46-56]().
*   **Batch Message Loading**: `ShortTermMemory.add_messages_batch()` processes messages in configurable sizes (default 100) with automatic transaction management and sequential linking [src/neo4j_agent_memory/memory/short_term.py:285-422]().
*   **Batch Extraction**: `ExtractionPipeline.extract_batch()` processes multiple texts concurrently using a worker pool, improving throughput for ingestion pipelines [CLAUDE.md:695-711]().

### Vector Index Configuration

Vector indexes enable semantic search across all memory layers. Configuration affects both performance and accuracy.

| Index Name | Target Node/Property | Typical Latency |
|-----------|----------------------|-----------------|
| `message_embedding_idx` | `Message.embedding` | 20-50ms |
| `entity_embedding_idx` | `Entity.embedding` | 15-40ms |
| `task_embedding_idx` | `ReasoningTrace.task_embedding` | 25-60ms |

**Sources:** [src/neo4j_agent_memory/graph/schema.py:12-99](), [src/neo4j_agent_memory/graph/schema.py:144-163]()

---

## 7.2 Production Deployment

Deploying to production requires configuring Neo4j for scale, managing connections effectively, and setting up monitoring. For details, see [Production Deployment](#7.2).

### Infrastructure Mapping: Code to Cloud

The following diagram bridges the "Natural Language Space" of deployment requirements to the "Code Entity Space" of the library components.

**Deployment Architecture Mapping**
```mermaid
graph TD
    subgraph "Application Runtime"
        Client["MemoryClient [src/neo4j_agent_memory/client.py]"]
        Settings["MemorySettings [src/neo4j_agent_memory/config.py]"]
        Buffer["BufferedWriteManager [src/neo4j_agent_memory/graph/buffered_write.py]"]
    end

    subgraph "Connection Management"
        Driver["neo4j.AsyncDriver [src/neo4j_agent_memory/graph/client.py]"]
        Pool["Connection Pool [max_connection_pool_size]"]
    end

    subgraph "Neo4j Production Cluster"
        Leader["Leader (Writes)"]
        Follower["Followers (Reads)"]
        Schema["SchemaManager [src/neo4j_agent_memory/graph/schema.py]"]
    end

    Settings --> Client
    Client --> Buffer
    Client --> Driver
    Driver --> Pool
    Pool --> Leader
    Pool --> Follower
    Leader -.-> Schema
```
**Sources:** [src/neo4j_agent_memory/client.py:1-50](), [src/neo4j_agent_memory/graph/client.py:1-40](), [src/neo4j_agent_memory/graph/buffered_write.py:1-30]()

### Deployment Considerations
*   **Neo4j Version**: Requires Neo4j 5.11+ for vector index support [README.md:1-14]().
*   **Connection Pooling**: Configure `max_connection_pool_size` in `Neo4jConfig` to match your concurrent user load [CLAUDE.md:494-525]().
*   **Cloud Run**: The MCP server and demo apps are designed for containerized deployment on platforms like Google Cloud Run [examples/google_cloud_integration/README.md:99-102]().

---

## 7.3 Evaluation and Testing

To ensure memory quality and prevent regressions, the library includes a specialized evaluation framework. For details, see [Evaluation and Testing](#7.3).

### EvalHarness Framework
The `EvalHarness` allows developers to run regression tests against the memory graph using two primary case types:
*   **AuditCase**: Validates that specific reasoning traces correctly "touched" the expected entities [examples/audit-trail/README.md:18-21]().
*   **PreferenceCase**: Validates that the agent correctly recalled and applied user preferences [examples/eval-harness/README.md:75-79]().

**Memory Evaluation Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Suite["EvalSuite [examples/eval-harness/main.py]"]
        Harness["EvalHarness [src/neo4j_agent_memory/eval/harness.py]"]
        Report["EvalReport [src/neo4j_agent_memory/eval/models.py]"]
    end

    subgraph "Test Types"
        AC["AuditCase"]
        PC["PreferenceCase"]
    end

    Suite --> AC
    Suite --> PC
    AC --> Harness
    PC --> Harness
    Harness --> Report
```
**Sources:** [examples/eval-harness/README.md:75-79](), [examples/audit-trail/README.md:18-21]()

---

## 7.4 Known Issues and Workarounds

This section documents current limitations and the recommended paths for resolution. For the full list, see [Known Issues and Workarounds](#7.4).

### Key Limitations
*   **Message Deletion**: Standard deletion queries may leave orphaned sequential links. Use `DETACH DELETE` via direct Cypher for full cleanup [tests/integration/test_queries_neo4j.py:102-145]().
*   **Entity Resolution Race Conditions**: Concurrent creation of the same entity by different agents can occasionally lead to duplicates before the deduplication logic commits [src/neo4j_agent_memory/memory/long_term.py:1-500]().
*   **APOC Requirement**: MongoDB-style metadata filtering (e.g., `$in`, `$gt`) requires the APOC plugin to be installed on the Neo4j server [src/neo4j_agent_memory/memory/short_term.py:47-184]().

**Sources:** [tests/integration/test_queries_neo4j.py:102-145](), [src/neo4j_agent_memory/memory/short_term.py:47-184]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/audit-trail/README.md](examples/audit-trail/README.md)
- [examples/buffered-writes/README.md](examples/buffered-writes/README.md)
- [examples/buffered-writes/main.py](examples/buffered-writes/main.py)
- [examples/financial-services-advisor/aws-financial-services-advisor/README.md](examples/financial-services-advisor/aws-financial-services-advisor/README.md)
- [examples/financial-services-advisor/google-cloud-financial-advisor/README.md](examples/financial-services-advisor/google-cloud-financial-advisor/README.md)
- [tests/integration/test_buffered_writes.py](tests/integration/test_buffered_writes.py)
- [tests/unit/test_buffered_writer.py](tests/unit/test_buffered_writer.py)

</details>



This page documents performance optimization techniques for the `neo4j-agent-memory` library and its applications. It covers batching strategies, vector index configuration, query optimization patterns, and the "Buffered Write" system introduced to decouple agent responsiveness from database persistence.

## Overview

The memory system is designed to handle both high-throughput ingestion (e.g., loading 299 podcast episodes) and low-latency agent interactions. Performance optimization focuses on four key areas:

| Area | Key Techniques | Impact |
|------|----------------|--------|
| **Write Buffering** | Fire-and-forget API, background drain tasks | Eliminates Neo4j round-trip latency from the user path |
| **Batch Operations** | Transaction batching, bulk inserts, parallel processing | 10-100x throughput improvement for ingestion |
| **Vector Indexes** | Proper dimensionality, index configuration, cosine similarity | Sub-second semantic search |
| **Query Patterns** | Index-backed lookups, efficient traversals, metadata filtering | 5-50x faster queries |

---

## Buffered Writes (Fire-and-Forget)

The `Buffered-writes` feature allows the agent's response to the user to be returned immediately without waiting for Neo4j persistence to complete. This is critical for "typing-feel" chat UIs and streaming token responses [examples/buffered-writes/README.md:7-25]().

### Implementation and Data Flow

The `BufferedWriter` manages a background queue of Cypher writes. When `write_mode="buffered"` is enabled, calls to `submit` return immediately while a background task drains the queue [examples/buffered-writes/README.md:9-9]().

**Natural Language Space to Code Entity Space: Buffered Writes**

```mermaid
graph TB
    subgraph "Agent Runtime (User Path)"
        Agent["Agent Logic"]
        Client["MemoryClient"]
        Sub["client.buffered.submit(query, params)"]
    end

    subgraph "Background Persistence (System Path)"
        Writer["BufferedWriter [neo4j_agent_memory/memory/buffered.py]"]
        Queue["asyncio.Queue [max_pending]"]
        Drain["_drain_loop() Task"]
        Neo4j["Neo4jClient.execute_write()"]
    end

    Agent -->|1. Record Memory| Sub
    Sub -->|2. Put| Queue
    Sub -.->|3. Immediate Return| Agent
    Queue -->|4. Get| Drain
    Drain -->|5. Commit| Neo4j
    Drain -.->|6. Log Error| Err["client.write_errors"]
```

**Key Configuration:**
- `MemorySettings.memory.write_mode = "buffered"`: Enables the background writer [examples/buffered-writes/main.py:43-43]().
- `MemorySettings.memory.max_pending`: Bounds the queue size to apply back-pressure if the database cannot keep up [examples/buffered-writes/main.py:44-44]().
- `client.flush()`: Awaits all currently queued writes. Essential during shutdown or between bursts [examples/buffered-writes/README.md:22-22]().

**Performance Characteristics:**
In a simulated environment, 50 concurrent agent turns can return responses in ~12ms using buffering, compared to several hundred milliseconds if each turn blocked on a Neo4j round-trip [examples/buffered-writes/README.md:49-56]().

Sources: [examples/buffered-writes/README.md:1-73](), [examples/buffered-writes/main.py:30-104](), [tests/unit/test_buffered_writer.py:10-180]()

---

## Batching Strategies

### Message Batch Loading

The `ShortTermMemory.add_messages_batch()` method provides high-performance bulk message insertion, optimized for loading transcripts and conversation history [src/neo4j_agent_memory/memory/short_term.py:285-422]().

**Batch Loading Flow:**

```mermaid
graph TB
    Input["Input: messages[]<br/>batch_size=100"]
    
    subgraph "Batch Processing Loop"
        Split["Split into batches<br/>(100 messages each)"]
        PrepData["Prepare batch data<br/>- Generate UUIDs<br/>- Serialize metadata"]
        GenEmbed["Generate embeddings<br/>(batch API call)"]
        Insert["INSERT batch<br/>(single transaction)"]
        Link["Create NEXT_MESSAGE<br/>relationships"]
        Progress["Report progress"]
    end
    
    Output["Output: list[Message]"]
    
    Input --> Split
    Split --> PrepData
    PrepData --> GenEmbed
    GenEmbed --> Insert
    Insert --> Link
    Link --> Progress
    Progress --> Split
    Split --> Output
```

**Key Implementation Details:**
- **Transaction batching**: Each batch is a single transaction, reducing commit overhead [src/neo4j_agent_memory/memory/short_term.py:285-422]().
- **Batch embedding generation**: Calls `embedder.embed_batch()` once per batch instead of per-message [src/neo4j_agent_memory/memory/short_term.py:330-345]().
- **Sequential linking**: Creates `NEXT_MESSAGE` relationships efficiently by tracking the tail of the conversation [src/neo4j_agent_memory/memory/short_term.py:380-400]().

Sources: [src/neo4j_agent_memory/memory/short_term.py:285-422](), [examples/lennys-memory/scripts/load_transcripts.py:488-600]()

### Deferred Processing
For maximum throughput during initial load, expensive operations can be deferred:
1. **Embeddings**: Load messages with `generate_embeddings=False`, then call `generate_embeddings_batch()` later [src/neo4j_agent_memory/memory/short_term.py:424-481]().
2. **Entities**: Load messages first, then run `extract_entities_from_session()` as a background batch job [src/neo4j_agent_memory/memory/short_term.py:848-963]().

---

## Vector Index Configuration

Vector indexes enable sub-second semantic search across thousands of messages and entities.

### Index Creation and Management

The `SchemaManager` creates vector indexes during setup [src/neo4j_agent_memory/graph/schema.py:39-109]().

**Vector Index Parameters:**
| Property | Value | Rationale |
|----------|-------|-----------|
| **Dimensions** | 1536 | Default for OpenAI `text-embedding-3-small` |
| **Similarity** | `cosine` | Industry standard for text embeddings |
| **Labels** | `Message`, `Entity`, `Preference`, `Fact` | Searchable memory nodes |

**Index Creation Query Pattern:**
The library uses a specialized query builder to ensure indexes are created with correct dimensions [src/neo4j_agent_memory/graph/queries.py:232-252]():
```cypher
CREATE VECTOR INDEX message_embedding_idx IF NOT EXISTS
FOR (n:Message) ON (n.embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
}
```

Sources: [src/neo4j_agent_memory/graph/schema.py:87-109](), [src/neo4j_agent_memory/graph/queries.py:232-252]()

---

## Query Optimization

### One-Hop Audit Queries

A key performance feature for Reasoning Memory is the explicit `:TOUCHED` edge from `ReasoningStep` to `Entity`. This allows for fast "provenance" queries without scanning text [examples/audit-trail/README.md:9-21]().

**Code Entity Space: Audit Trace Implementation**

```mermaid
graph LR
    subgraph "Reasoning Logic"
        RTC["record_tool_call() [neo4j_agent_memory/memory/reasoning.py]"]
        Hook["@on_tool_call_recorded Hook"]
    end

    subgraph "Graph Schema"
        RS[":ReasoningStep"]
        E[":Entity"]
        T[":TOUCHED"]
    end

    RTC -->|1. Triggers| Hook
    Hook -->|2. Infers EntityRefs| RTC
    RTC -->|3. Creates| T
    T -.->|Connects| RS
    T -.->|Connects| E
```

**Optimized Audit Query:**
[examples/audit-trail/README.md:21-21]() demonstrates a single-hop query that avoids complex pathfinding:
```cypher
MATCH (e:Entity {name: 'Anthem'})<-[:TOUCHED]-(s:ReasoningStep)<-[:HAS_STEP]-(rt:ReasoningTrace)
RETURN rt.task, s.thought, rt.outcome
```

Sources: [examples/audit-trail/README.md:1-73](), [examples/audit-trail/main.py:1-60]()

### Index-Backed Metadata Filtering

Combining vector search with metadata filters requires careful query construction. The library uses a filter builder to create predicates that work with JSON string storage [src/neo4j_agent_memory/memory/short_term.py:47-112]().

**Optimization Tip**: Metadata filtering happens post-vector-search. To maintain performance, ensure the vector index retrieves a sufficient `limit` of candidates before the filter is applied [src/neo4j_agent_memory/memory/short_term.py:619-698]().

---

## Benchmarking and Monitoring

### Lenny's Memory Demo Benchmarks
Loading 299 podcast episodes (approx. 50,000 messages) with optimized settings [examples/lennys-memory/scripts/load_transcripts.py:488-600]():

| Phase | Records | Time | Throughput |
|-------|---------|------|------------|
| **Message Loading** | 49,734 | ~5m 20s | ~155 msg/sec |
| **Entity Extraction** | 9,847 | ~25m 0s | ~6.5 msg/sec |
| **Enrichment** | 9,847 | ~2h 30m | ~1.1 entity/sec (Rate Limited) |

### Performance Metrics Checklist
- **Latency**: Use `write_mode="buffered"` to keep user-visible latency < 20ms [examples/buffered-writes/README.md:49-56]().
- **Throughput**: Use `add_messages_batch()` for ingestion [src/neo4j_agent_memory/memory/short_term.py:285-422]().
- **Search**: Ensure `populationPercent` is 100% on vector indexes before querying [src/neo4j_agent_memory/graph/schema.py:214-240]().
- **Errors**: Monitor `client.write_errors` when using buffered mode [examples/buffered-writes/main.py:94-99]().

Sources: [examples/lennys-memory/scripts/load_transcripts.py:1-850](), [tests/integration/test_buffered_writes.py:49-101]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/cloudrun/Dockerfile](deploy/cloudrun/Dockerfile)
- [deploy/mcpb/README.md](deploy/mcpb/README.md)
- [deploy/mcpb/manifest.json](deploy/mcpb/manifest.json)
- [examples/full-stack-chat-agent/backend/Procfile](examples/full-stack-chat-agent/backend/Procfile)
- [examples/full-stack-chat-agent/backend/nixpacks.toml](examples/full-stack-chat-agent/backend/nixpacks.toml)
- [examples/lennys-memory/backend/Procfile](examples/lennys-memory/backend/Procfile)
- [examples/lennys-memory/backend/nixpacks.toml](examples/lennys-memory/backend/nixpacks.toml)

</details>



This guide covers deploying the `neo4j-agent-memory` library and applications built with it to production environments. It addresses infrastructure setup, configuration management, scaling strategies, monitoring, security, and operational best practices.

---

## Overview

Production deployment involves three primary components:

1.  **Neo4j Database**: The persistence layer for all memory types (short-term, long-term, reasoning).
2.  **Application Layer**: Your Python application using `MemoryClient`, the FastAPI backend, or the MCP Server.
3.  **External Services**: Optional LLM providers (OpenAI), enrichment services (Wikipedia, Diffbot), and geocoding APIs.

---

## Neo4j Production Setup

### Version Requirements

The library requires Neo4j 5.x or later with specific features enabled to support vector search and spatial data.

| Component | Requirement | Purpose |
| :--- | :--- | :--- |
| **Neo4j Version** | 5.20.0+ | Support for latest vector index features |
| **Plugins** | APOC | Advanced graph algorithms and utility functions |
| **Indexes** | Vector Indexes | Storing and searching embeddings for all memory types |
| **Spatial** | Point Type | Geocoding and location-based entity storage |

**Sources:** [deploy/mcpb/README.md:16-18](), [deploy/cloudrun/Dockerfile:9-11]()

### Schema Initialization

The library automatically creates required indexes and constraints on first connection via the `SchemaManager`. In production, ensure the database user has `CREATE INDEX` and `CREATE CONSTRAINT` permissions.

**Sources:** [deploy/mcpb/manifest.json:28-32](), [deploy/cloudrun/Dockerfile:43]()

---

## Deployment Architectures

### Cloud Run (Serverless MCP)

The repository provides a `Dockerfile` optimized for deploying the Model Context Protocol (MCP) server to Google Cloud Run. This provides a scalable, serverless endpoint for agent memory.

Title: Cloud Run Deployment Flow
```mermaid
graph TD
    subgraph "Client Space"
        Claude["Claude Desktop / Client"]
    end

    subgraph "Google Cloud Run"
        MCP_Server["MCP Server Instance<br/>(deploy/cloudrun/Dockerfile)"]
        CLI["neo4j-agent-memory CLI<br/>(mcp serve)"]
    end

    subgraph "Data Layer"
        Neo4j["Neo4j Database<br/>(Aura or Self-hosted)"]
        OpenAI["OpenAI API<br/>(Embeddings)"]
    end

    Claude -- "SSE Transport (Port 8080)" --> MCP_Server
    MCP_Server --> CLI
    CLI -- "Bolt Protocol" --> Neo4j
    CLI -- "HTTPS" --> OpenAI
```

**Dockerfile Configuration:**
The Dockerfile uses `python:3.11-slim` and installs the package with `[mcp,google]` extras. It runs the server using the `sse` transport on port 8080.

**Sources:** [deploy/cloudrun/Dockerfile:14-43]()

### Claude Desktop Extension (Local/Developer)

For local production use-cases (e.g., individual developer productivity), the MCP server can be integrated directly into Claude Desktop using the `uvx` runtime.

**Configuration (`claude_desktop_config.json`):**
```json
{
  "mcpServers": {
    "neo4j-agent-memory": {
      "command": "uvx",
      "args": [
        "neo4j-agent-memory[mcp]",
        "mcp",
        "serve",
        "--uri", "bolt://localhost:7687",
        "--password", "your-password"
      ],
      "env": {
        "OPENAI_API_KEY": "sk-..."
      }
    }
  }
}
```

**Sources:** [deploy/mcpb/README.md:28-48](), [deploy/mcpb/manifest.json:10-27]()

---

## Application Configuration

### Environment Variables

Production deployments rely on environment variables for sensitive credentials and infrastructure endpoints.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `NEO4J_URI` | Bolt URI for the database | `bolt://localhost:7687` |
| `NEO4J_USER` | Database username | `neo4j` |
| `NEO4J_PASSWORD` | Database password | **Required** |
| `OPENAI_API_KEY` | Key for embeddings and LLM extraction | Optional (if using OpenAI) |
| `PORT` | Port for the web/MCP server | `8080` (Cloud Run) / `8000` (FastAPI) |

**Sources:** [deploy/cloudrun/Dockerfile:38-40](), [deploy/mcpb/manifest.json:17-26](), [examples/lennys-memory/backend/nixpacks.toml:8]()

### Build Configuration (Nixpacks)

The demo applications (Lenny's Memory and Full-stack Chat Agent) use `nixpacks.toml` for deployment on platforms like Railway or Render.

Title: Application Build and Start Process
```mermaid
graph LR
    subgraph "Build Phase (nixpacks.toml)"
        Setup["Phase: Setup<br/>(python312)"]
        Install["Phase: Install<br/>(pip install -r requirements.txt)"]
    end

    subgraph "Runtime Phase (Procfile)"
        Start["Start Command<br/>(uvicorn src.main:app)"]
    end

    Setup --> Install
    Install --> Start
```

**Sources:** [examples/lennys-memory/backend/nixpacks.toml:1-8](), [examples/lennys-memory/backend/Procfile:1](), [examples/full-stack-chat-agent/backend/Procfile:1]()

---

## Scaling and Performance

### Connection Management

In production, ensure the `MemoryClient` is managed as an asynchronous context manager to ensure connection pooling is handled correctly. For high-concurrency environments (like a FastAPI backend), tune the connection pool size in the `Neo4jConfig`.

### Tool Profiles

The MCP server supports two tool profiles to balance agent capability with token overhead:
1.  **Core (6 tools)**: Essential read/write cycle (search, context, store message).
2.  **Extended (16 tools)**: Full surface including reasoning traces, entity management, and graph export.

**Sources:** [deploy/mcpb/README.md:52-74](), [deploy/mcpb/manifest.json:33-42]()

---

## Operational Checklist

### Security
- [ ] **Non-Root User**: Ensure the application runs as a non-privileged user (UID 1000).
- [ ] **Environment Secrets**: Use a secret manager for `NEO4J_PASSWORD` and `OPENAI_API_KEY`.
- [ ] **Network Isolation**: Restrict Neo4j Bolt port (7687) to the application's IP range.

### Monitoring
- [ ] **Health Checks**: Implement `/health` endpoints that verify Neo4j connectivity.
- [ ] **Logs**: Set `PYTHONUNBUFFERED=1` to ensure logs are streamed immediately to cloud logging services.

**Sources:** [deploy/cloudrun/Dockerfile:31-33](), [deploy/cloudrun/Dockerfile:40]()

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/ROOT/pages/configuration.adoc](docs/modules/ROOT/pages/configuration.adoc)
- [docs/modules/ROOT/pages/glossary.adoc](docs/modules/ROOT/pages/glossary.adoc)
- [docs/modules/ROOT/pages/how-to/adopt-existing-graph.adoc](docs/modules/ROOT/pages/how-to/adopt-existing-graph.adoc)
- [docs/modules/ROOT/pages/how-to/audit-reasoning.adoc](docs/modules/ROOT/pages/how-to/audit-reasoning.adoc)
- [docs/modules/ROOT/pages/how-to/buffered-writes.adoc](docs/modules/ROOT/pages/how-to/buffered-writes.adoc)
- [docs/modules/ROOT/pages/how-to/consolidation.adoc](docs/modules/ROOT/pages/how-to/consolidation.adoc)
- [docs/modules/ROOT/pages/how-to/evaluation.adoc](docs/modules/ROOT/pages/how-to/evaluation.adoc)
- [examples/eval-harness/main.py](examples/eval-harness/main.py)
- [src/neo4j_agent_memory/embeddings/__init__.py](src/neo4j_agent_memory/embeddings/__init__.py)
- [src/neo4j_agent_memory/extraction/base.py](src/neo4j_agent_memory/extraction/base.py)
- [src/neo4j_agent_memory/extraction/llm_extractor.py](src/neo4j_agent_memory/extraction/llm_extractor.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/docs/test_code_snippets.py](tests/docs/test_code_snippets.py)
- [tests/docs/utils/extract_code.py](tests/docs/utils/extract_code.py)
- [tests/examples/test_audit_trail_example.py](tests/examples/test_audit_trail_example.py)
- [tests/examples/test_buffered_writes_example.py](tests/examples/test_buffered_writes_example.py)
- [tests/examples/test_eval_harness_example.py](tests/examples/test_eval_harness_example.py)
- [tests/examples/test_existing_graph_example.py](tests/examples/test_existing_graph_example.py)
- [tests/integration/test_mcp_server_integration.py](tests/integration/test_mcp_server_integration.py)
- [tests/unit/embeddings/test_bedrock.py](tests/unit/embeddings/test_bedrock.py)
- [tests/unit/mcp/test_mcp_tools.py](tests/unit/mcp/test_mcp_tools.py)

</details>



The `neo4j-agent-memory` library provides a dedicated evaluation framework, the **EvalHarness**, designed for labeled regression testing of memory quality. It allows developers to measure the performance of the memory system across three primary dimensions: retrieval relevance, reasoning audit completeness, and preference fidelity.

## EvalHarness Framework

The EvalHarness is a scaffold for running domain-specific tests against a memory graph [docs/modules/ROOT/pages/how-to/evaluation.adoc:9-12](). It is designed to detect regressions caused by changes in extraction settings, deduplication thresholds, or schema modifications [docs/modules/ROOT/pages/how-to/evaluation.adoc:10-11]().

### Evaluation Dimensions and Metrics

The framework evaluates three specific dimensions using standard information retrieval metrics:

| Dimension | Metric | Implementation Logic |
| :--- | :--- | :--- |
| **Retrieval Relevance** | Recall@k | Measures if expected Entity IDs appear in the top `k` results of `search_entities` [docs/modules/ROOT/pages/how-to/evaluation.adoc:21-21](). |
| **Audit Completeness** | Recall | Measures if expected `ReasoningStep` nodes are correctly linked to an `Entity` via `TOUCHED` edges [docs/modules/ROOT/pages/how-to/evaluation.adoc:24-24](). |
| **Preference Fidelity** | F1 Score | Measures the harmonic mean of precision and recall for `active_only` preferences for a specific user [docs/modules/ROOT/pages/how-to/evaluation.adoc:27-28](). |

**Sources:** [docs/modules/ROOT/pages/how-to/evaluation.adoc:14-28](), [examples/eval-harness/main.py:90-103]()

### EvalHarness Data Flow

The following diagram illustrates how the `EvalSuite` interacts with the `MemoryClient` to produce an evaluation report.

**EvalHarness Execution Logic**
```mermaid
graph TD
    subgraph "Input Space"
        A["EvalSuite"] --> B["RetrievalCase"]
        A --> C["AuditCase"]
        A --> D["PreferenceCase"]
    end

    subgraph "Code Entity Space"
        E["MemoryClient.eval.run()"] -- "executes" --> F["EvalHarness"]
        F -- "queries" --> G["LongTermMemory.search_entities()"]
        F -- "queries" --> H["ReasoningMemory (Cypher: :TOUCHED)"]
        F -- "queries" --> I["LongTermMemory.get_preferences_for()"]
    end

    subgraph "Output Space"
        F --> J["DimensionReport"]
        J --> K["overall_score"]
        J --> L["details (per-case actual vs expected)"]
    end

    B -.-> G
    C -.-> H
    D -.-> I
```
**Sources:** [docs/modules/ROOT/pages/how-to/evaluation.adoc:34-70](), [examples/eval-harness/main.py:105-114](), [src/neo4j_agent_memory/memory/eval.py:23-27]() (implied)

## Test Case Types

The framework uses specialized Pydantic models to define expectations for different memory layers.

### AuditCase
Used to verify the "Reasoning Memory" by ensuring that specific tool calls or thoughts are correctly associated with entities in the graph.
*   **Key Fields**: `entity_id`, `expected_step_ids` [docs/modules/ROOT/pages/how-to/evaluation.adoc:52-56]().
*   **Logic**: It traverses the `(:Entity)<-[:TOUCHED]-(:ReasoningStep)` relationship [docs/modules/ROOT/pages/how-to/evaluation.adoc:24-24]().

### PreferenceCase
Used to verify "Long-Term Memory" regarding user-specific settings and preferences.
*   **Key Fields**: `user_identifier`, `expected_active_pref_ids` [docs/modules/ROOT/pages/how-to/evaluation.adoc:58-62]().
*   **Logic**: It checks the results of `client.long_term.get_preferences_for(user, active_only=True)` [docs/modules/ROOT/pages/how-to/evaluation.adoc:27-27]().

### RetrievalCase
Used to verify the vector search and entity retrieval performance.
*   **Key Fields**: `query`, `expected_entity_ids`, `k` [docs/modules/ROOT/pages/how-to/evaluation.adoc:45-49]().

**Sources:** [examples/eval-harness/main.py:23-27](), [docs/modules/ROOT/pages/how-to/evaluation.adoc:36-63]()

## Test Infrastructure

The repository employs a multi-tiered testing strategy, utilizing `pytest` and specialized fixtures to manage Neo4j dependencies.

### Neo4j Test Containers
Integration tests require a running Neo4j instance. The infrastructure automatically handles this via environment variables or Docker containers.
*   **`_get_testcontainer()`**: Initializes a `Neo4jContainer` (version 5.26-community) with the APOC plugin enabled [tests/conftest.py:39-59]().
*   **Auto-skipping**: The `pytest_collection_modifyitems` hook automatically skips integration tests if no Neo4j URI is found and Docker is unavailable [tests/conftest.py:86-118]().

### Mocking Components
For unit tests, the system provides deterministic mock components:
*   **`MockEmbedder`**: Generates "token-bag" embeddings using SHA-256 hashes of text tokens, allowing for vector-search testing without requiring a real LLM provider [tests/conftest.py:133-184]().
*   **`MockExtractor`**: A rule-based entity extractor for testing pipeline logic without LLM latency [tests/conftest.py:191-200]().

### Code Snippet Validation
A unique part of the test suite ensures that Python examples in the documentation (`.adoc` files) remain syntactically correct and use valid imports from `neo4j_agent_memory` [tests/docs/test_code_snippets.py:1-5]().

**Test Component Mapping**
```mermaid
graph LR
    subgraph "Testing Tools"
        T1["pytest"]
        T2["testcontainers[neo4j]"]
        T3["FastMCP Client"]
    end

    subgraph "Code Entities"
        C1["tests/conftest.py"]
        C2["MockEmbedder"]
        C3["TestSnippetSyntax"]
        C4["MemoryIntegration"]
    end

    T1 --> C1
    T2 --> C1
    C1 --> C2
    C3 -- "parses" --> D1["docs/*.adoc"]
    T3 -- "validates" --> C4
```
**Sources:** [tests/conftest.py:1-22](), [tests/docs/test_code_snippets.py:43-47](), [tests/integration/test_mcp_server_integration.py:21-34]()

## Extraction Benchmarks

While the EvalHarness focuses on retrieval and reasoning, the extraction system is tested through integration suites that validate:
1.  **Entity Resolution**: Testing thresholds for merging entities [tests/conftest.py:21-21]().
2.  **MCP Tool Integration**: Validating that the `memory_add_entity` and `memory_add_fact` tools correctly update the graph [tests/integration/test_mcp_server_integration.py:169-187]().
3.  **Schema Enforcement**: Ensuring that custom entity types (e.g., `PERSON`, `MOVIE`) are strictly followed during ingestion [tests/examples/test_existing_graph_example.py:77-85]().

**Sources:** [tests/integration/test_mcp_server_integration.py:82-102](), [tests/examples/test_existing_graph_example.py:77-85](), [tests/conftest.py:191-200]()

---

# Page: Known Issues and Workarounds

# Known Issues and Workarounds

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



This page documents known limitations, missing features, and technical workarounds in the `neo4j-agent-memory` library discovered during production use and demo development. These issues primarily stem from implementing the Lenny's Memory and Full-Stack Chat Agent examples, which exercise the library's three-layer memory architecture in real-world scenarios.

For general troubleshooting, see [Production Deployment](#7.2). For performance optimization strategies, see [Performance Optimization](#7.1).

---

## Issue Priority Overview

The library is production-ready for core memory storage and retrieval, but certain high-level management APIs are currently being implemented in the `v0.2` and `v0.3` branches.

| Priority | Issue | Workaround Available | Status |
|----------|-------|---------------------|--------|
| **HIGH** | Extracted Relations Lost | Post-processing script | Fixed in v0.2 |
| **HIGH** | APOC Dependency in Filters | String matching fallback | Partial fix |
| **HIGH** | Vector Index Dimension Mismatch | Manual index recreation | Fixed in v0.3 |
| **MEDIUM** | Session Listing Limited | Custom Cypher queries | Documented |
| **MEDIUM** | Conversation Summarization | External LLM integration | Workaround exists |
| **MEDIUM** | Entity Provenance No API | Raw Cypher queries | Documented |
| **LOW** | Relationship Type Warnings | Ignore or custom query | Cosmetic |

---

## 1. Extracted Relations Never Stored (CRITICAL BUG)

### Issue
The entity extraction pipeline (using `spaCy`, `GLiNER`, or `LLM`) extracts both entities AND relations from text. However, in `v0.1.x`, only entities were stored in Neo4j. Relations were silently discarded, resulting in a knowledge graph with `Message -[:MENTIONS]-> Entity` links but no `Entity -[:RELATED_TO]-> Entity` links.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'Brian Chesky founded Airbnb'"]
    end

    subgraph "Code Entity Space"
        Pipeline["Pipeline.extract()"]
        Result["ExtractionResult"]
        STM["ShortTermMemory._extract_and_link_entities()"]
        
        Input --> Pipeline
        Pipeline --> Result
        Result --> STM
    end

    subgraph "Neo4j Database"
        E1["(:Entity {name: 'Brian Chesky'})"]
        E2["(:Entity {name: 'Airbnb'})"]
        M["(:Message)"]
        RelLost["❌ FOUNDED relationship lost"]
        
        STM -->|CREATE| E1
        STM -->|CREATE| E2
        STM -->|MERGE| M
        M -->|MENTIONS| E1
        M -->|MENTIONS| E2
        E1 -.-> RelLost
    end

    style RelLost fill:#fee,stroke:#f88
```
**Diagram: Extraction Data Flow and Relationship Loss**

### Code Location
The issue was identified in the extraction-to-storage loop within `ShortTermMemory`:
[src/neo4j_agent_memory/memory/short_term.py:449-460]()

### Current Workaround
For users on `v0.1.x`, a post-processing script is required to re-extract relations and manually add them via `LongTermMemory.add_relationship()`.

**Sources:** [docs/product-improvements.adoc:43-46](), [src/neo4j_agent_memory/memory/short_term.py:449-460]()

---

## 2. APOC Dependency and Neo4j Aura Compatibility (HIGH PRIORITY)

### Issue
Metadata filtering in `search_messages()` and `search_entities()` originally relied on `apoc.convert.fromJsonMap()`. This function is not available in Neo4j Aura (managed cloud), leading to failures when applications attempted to filter by session metadata or entity properties.

### Status: Partially Fixed
The library now uses a native Cypher fallback that performs JSON string matching using `CONTAINS` for environments where APOC is missing.

```python
# Implementation in short_term.py
def _build_metadata_filter_clause_json(
    filters: dict[str, Any], 
    param_prefix: str = "mf", 
    metadata_prop: str = "m.metadata"
) -> tuple[str, dict[str, Any]]:
    # Build WHERE clause using JSON string CONTAINS.
    # Works without APOC by matching patterns like: "key": "value"
```

**Sources:** [src/neo4j_agent_memory/memory/short_term.py:47-113](), [docs/product-improvements.adoc:44-46]()

---

## 3. Vector Index Dimension Validation (HIGH PRIORITY)

### Issue
When switching embedding models (e.g., from `OpenAI` to `SentenceTransformers`), the vector index dimensions in Neo4j must match the model output. In `v0.1.x`, a mismatch would result in silent failures or internal Neo4j errors during search.

### Workaround (Fixed in v0.3)
The `MemoryClient.connect()` method now includes `SchemaManager.validate_vector_index_dimensions()`. If a mismatch is detected, it raises an `EmbeddingDimensionMismatchError`.

**Code Location:** [src/neo4j_agent_memory/graph/schema.py:144-164]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        Settings["MemorySettings(embedding='...')"]
        Client["MemoryClient.connect()"]
        Schema["SchemaManager.validate_vector_index_dimensions()"]
    end

    subgraph "Neo4j Database"
        Index["VECTOR INDEX 'message_embeddings'"]
        DimCheck{"Dimensions Match?"}
    end

    Settings --> Client
    Client --> Schema
    Schema -->|Query| Index
    Index --> DimCheck
    DimCheck -->|No| Error["EmbeddingDimensionMismatchError"]
    DimCheck -->|Yes| Success["Connection Established"]
```
**Diagram: Connection Lifecycle and Dimension Validation**

**Sources:** [CHANGELOG.md:24-24](), [src/neo4j_agent_memory/graph/schema.py:144-164]()

---

## 4. Session Listing and Namespacing (MEDIUM PRIORITY)

### Issue
`ShortTermMemory.list_sessions()` returns all `Conversation` nodes. In multi-agent or multi-user applications, there is no built-in API to filter sessions by a specific prefix (e.g., `user-123-*`) or retrieve rich metadata like message counts without a full fetch.

### Workaround
Applications should use the direct `Neo4jClient` to execute namespaced queries:

```python
# Custom namespacing workaround
query = """
MATCH (c:Conversation)
WHERE c.session_id STARTS WITH $prefix
RETURN c.session_id as id, c.created_at as created
ORDER BY c.created_at DESC
"""
results = await client._client.execute_read(query, {"prefix": "user-123-"})
```

**Sources:** [docs/product-improvements.adoc:34-36](), [src/neo4j_agent_memory/memory/short_term.py:766-816]()

---

## 5. Missing API Methods and Cypher Fallbacks

Several management features identified in `LIBRARY_IMPROVEMENT_SUGGESTIONS.md` (now `product-improvements.adoc`) lack high-level Python methods and require raw Cypher via `MemoryClient._client.execute_read/write`.

### 5.1 Entity Provenance Tracking
**Issue:** No method to trace an entity back to the specific message it was extracted from.
**Workaround:** Query the `MENTIONS` relationship created by the extraction pipeline.

```cypher
MATCH (e:Entity {name: $name})<-[:MENTIONS]-(m:Message)
RETURN m.content, m.timestamp, m.session_id
```

### 5.2 Tool Sequence Analysis
**Issue:** `ReasoningMemory.get_tool_stats()` provides aggregate counts but doesn't reveal common sequences (e.g., "Agent always calls `search_news` before `get_article`").
**Workaround:** Fetch `ReasoningStep` nodes for a trace and sort by `index`.

**Sources:** [docs/product-improvements.adoc:36-39](), [src/neo4j_agent_memory/memory/reasoning.py:170-180]()

---

## 6. Relationship Type Warnings (LOW PRIORITY)

### Issue
The library's graph visualization queries (used in `MemoryClient.get_context()`) often look for `RELATED_TO` relationships. If the database has no such relationships (common in new installs), Neo4j logs a warning: `The relationship type RELATED_TO does not exist in database`.

### Workaround
This is a cosmetic issue. It can be ignored, or users can manually create one dummy relationship to suppress the warning:
```cypher
MERGE (n:__InternalNode__) 
MERGE (m:__InternalNode__) 
MERGE (n)-[:RELATED_TO]->(m)
```

**Sources:** [docs/product-improvements.adoc:45-46]()

---

## 7. Technical Debt and Limitations

### 7.1 Async-Only Design
The library is strictly `asyncio`-based. There is no synchronous wrapper.
**Workaround:** In synchronous environments (like older scripts), use `asyncio.run()`.

### 7.2 Neo4j 5.x Requirements
Certain features like Vector Search and specific APOC-free JSON functions require Neo4j 5.11 or higher.
**Workaround:** Check Neo4j version via `CALL dbms.components()`.

**Sources:** [README.md:73-79](), [src/neo4j_agent_memory/graph/schema.py:144-164]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/modules/ROOT/nav.adoc](docs/modules/ROOT/nav.adoc)
- [docs/modules/ROOT/pages/explanation/graph-architecture.adoc](docs/modules/ROOT/pages/explanation/graph-architecture.adoc)
- [docs/modules/ROOT/pages/explanation/memory-types.adoc](docs/modules/ROOT/pages/explanation/memory-types.adoc)
- [docs/modules/ROOT/pages/faq.adoc](docs/modules/ROOT/pages/faq.adoc)
- [docs/modules/ROOT/pages/getting-started.adoc](docs/modules/ROOT/pages/getting-started.adoc)
- [docs/modules/ROOT/pages/how-to/index.adoc](docs/modules/ROOT/pages/how-to/index.adoc)
- [docs/modules/ROOT/pages/index.adoc](docs/modules/ROOT/pages/index.adoc)
- [docs/modules/ROOT/pages/reference/configuration.adoc](docs/modules/ROOT/pages/reference/configuration.adoc)
- [docs/modules/ROOT/pages/reference/schemas.adoc](docs/modules/ROOT/pages/reference/schemas.adoc)
- [docs/modules/ROOT/pages/tutorials/conversation-memory.adoc](docs/modules/ROOT/pages/tutorials/conversation-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc](docs/modules/ROOT/pages/tutorials/first-agent-memory.adoc)
- [docs/modules/ROOT/pages/tutorials/index.adoc](docs/modules/ROOT/pages/tutorials/index.adoc)
- [docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc](docs/modules/ROOT/pages/tutorials/knowledge-graph.adoc)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/google_cloud_integration/mcp_server_demo.py](examples/google_cloud_integration/mcp_server_demo.py)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)
- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [pyproject.toml](pyproject.toml)
- [src/neo4j_agent_memory/__init__.py](src/neo4j_agent_memory/__init__.py)
- [src/neo4j_agent_memory/config/settings.py](src/neo4j_agent_memory/config/settings.py)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)
- [src/neo4j_agent_memory/mcp/__init__.py](src/neo4j_agent_memory/mcp/__init__.py)
- [src/neo4j_agent_memory/mcp/server.py](src/neo4j_agent_memory/mcp/server.py)
- [tests/examples/test_google_cloud_integration.py](tests/examples/test_google_cloud_integration.py)
- [tests/unit/mcp/test_mcp_server.py](tests/unit/mcp/test_mcp_server.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for the core terminology, architectural concepts, and domain-specific jargon used within the `neo4j-agent-memory` codebase.

## Core Concepts

### Memory Types
The library implements a three-layer memory architecture to mimic human-like recall for AI agents [src/neo4j_agent_memory/__init__.py:7-9]().

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Short-Term Memory** | Handles conversation history, message ordering, and session-specific context [src/neo4j_agent_memory/memory/short_term.py:187-188](). | `ShortTermMemory` |
| **Long-Term Memory** | A persistent knowledge graph containing entities, facts, and user preferences [src/neo4j_agent_memory/memory/long_term.py:166-167](). | `LongTermMemory` |
| **Reasoning Memory** | Stores reasoning traces and tool usage patterns to help agents learn from past decisions [src/neo4j_agent_memory/memory/reasoning.py:172-173](). | `ReasoningMemory` |

### POLE+O Model
The conceptual data model for Long-Term Memory, defining the primary entity categories [CLAUDE.md:15-22]().

*   **P**erson: Individuals, aliases, or personas.
*   **O**bject: Physical or digital items (e.g., vehicles, documents).
*   **L**ocation: Geographic areas or specific addresses.
*   **E**vent: Incidents, meetings, or transactions.
*   **O**rganization: Companies, agencies, or non-profits.

**Sources:** [CLAUDE.md:15-22](), [src/neo4j_agent_memory/config/settings.py:59-59]()

---

## Technical Terms & Abbreviations

### Extraction Pipeline
A multi-stage process that identifies entities and relationships from unstructured text [src/neo4j_agent_memory/config/settings.py:182-182]().

*   **GLiNER**: Generalist Model for Information Extraction. Used for zero-shot Named Entity Recognition (NER) [src/neo4j_agent_memory/config/settings.py:41-41]().
*   **spaCy**: A library for advanced Natural Language Processing used for fast, rule-based NER [src/neo4j_agent_memory/config/settings.py:42-42]().
*   **LLM Extractor**: Uses Large Language Models (e.g., GPT-4o) to extract complex entities and relationships with high accuracy [src/neo4j_agent_memory/config/settings.py:40-40]().

### Entity Resolution
The process of determining if two extracted entities refer to the same real-world object to prevent graph duplication [src/neo4j_agent_memory/config/settings.py:64-71]().

*   **Composite Strategy**: A chained approach using exact matching, fuzzy string matching (via RapidFuzz), and semantic embedding similarity [src/neo4j_agent_memory/config/settings.py:70-70](), [tests/unit/test_config.py:107-110]().
*   **SAME_AS**: A relationship type used to link resolved entities before they are merged [src/neo4j_agent_memory/__init__.py:94-94]().

### MCP (Model Context Protocol)
An open standard that enables AI models to interact with external data sources and tools [src/neo4j_agent_memory/mcp/server.py:149-150]().
*   **Tool Profiles**: Sets of capabilities (e.g., `core` vs `extended`) exposed to the LLM [examples/lennys-memory/README.md:121-121]().

**Sources:** [src/neo4j_agent_memory/config/settings.py:40-71](), [src/neo4j_agent_memory/mcp/server.py:149-150](), [tests/unit/test_config.py:107-110]()

---

## Code Entity Space Mapping

The following diagrams map conceptual requirements to specific implementation classes and file locations.

### Memory System Architecture
This diagram bridges the conceptual "Memory Layers" to the `MemoryClient` implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'What did we talk about?'"] --> STM_C["Conversation History"]
        B["'Who is John Doe?'"] --> LTM_C["Knowledge Graph"]
        C["'How did you solve this?'"] --> RM_C["Reasoning Trace"]
    end

    subgraph "Code Entity Space (src/neo4j_agent_memory/)"
        MC["MemoryClient"] -- "manages" --> ST["ShortTermMemory"]
        MC -- "manages" --> LT["LongTermMemory"]
        MC -- "manages" --> RM["ReasoningMemory"]

        ST -- "stores" --> MSG["Message Class"]
        LT -- "stores" --> ENT["Entity Class"]
        RM -- "stores" --> RT["ReasoningTrace Class"]
    end

    STM_C -.-> ST
    LTM_C -.-> LT
    RM_C -.-> RM
```
**Sources:** [src/neo4j_agent_memory/__init__.py:192-235](), [src/neo4j_agent_memory/core/memory.py:79-80]()

### Entity Extraction Flow
This diagram maps the extraction pipeline from raw text to the configuration and extractor classes.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TEXT["Raw Transcript Text"]
    end

    subgraph "Code Entity Space (src/neo4j_agent_memory/extraction/)"
        EC["ExtractionConfig"] --> PIPE["PipelineExtractor"]
        PIPE --> SPACY["SpacyExtractor"]
        PIPE --> GLINER["GlinerExtractor"]
        PIPE --> LLM["LLMEntityExtractor"]
        
        PIPE -- "outputs" --> EX_ENT["ExtractedEntity"]
    end

    TEXT --> PIPE
```
**Sources:** [src/neo4j_agent_memory/config/settings.py:175-185](), [CLAUDE.md:79-86]()

---

## Database Schema Terms

| Term | Description | Cypher Label/Type |
| :--- | :--- | :--- |
| **Conversation** | The root node for a chat session [src/neo4j_agent_memory/graph/queries.py:30-31](). | `:Conversation` |
| **Message** | An individual turn in a conversation [src/neo4j_agent_memory/graph/queries.py:64-64](). | `:Message` |
| **Entity** | A POLE+O object extracted from text [src/neo4j_agent_memory/graph/queries.py:217-217](). | `:Entity` |
| **Preference** | A learned user likes/dislikes [src/neo4j_agent_memory/memory/long_term.py:167-167](). | `:Preference` |
| **Next Message** | Temporal link between messages [src/neo4j_agent_memory/graph/queries.py:74-74](). | `NEXT_MESSAGE` |
| **Mentions** | Link from a Message to an Entity [src/neo4j_agent_memory/graph/queries.py:168-168](). | `MENTIONS` |
| **Touched** | Link from a ReasoningStep to an Entity it accessed [docs/product-improvements.adoc:95-98](). | `TOUCHED` |

**Sources:** [src/neo4j_agent_memory/graph/queries.py:30-217](), [docs/product-improvements.adoc:95-98]()
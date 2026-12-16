<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 4 Demo Application (Lenny's Memory) · fetched 2026-11-22 -->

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


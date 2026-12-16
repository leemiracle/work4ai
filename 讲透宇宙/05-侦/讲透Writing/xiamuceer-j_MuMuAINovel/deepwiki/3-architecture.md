<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 3 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/app/database.py
- backend/app/main.py
- backend/app/models/__init__.py
- frontend/package.json

</details>



## Purpose and Scope

This document provides a comprehensive overview of the MuMuAINovel system architecture, describing the overall structure, component organization, and key architectural patterns that enable AI-powered novel creation. It explains how the frontend, backend, database, and external services interact to deliver the application's functionality.

For detailed information about specific architectural layers, see:
- Frontend structure and components: [Frontend Architecture](#3.2)
- Backend services and API design: [Backend Architecture](#3.3)
- Multi-user database isolation strategy: [Database Architecture](#3.4)
- Entity relationships and data schemas: [Data Model](#3.5)

For deployment and configuration details, see [Installation and Deployment](#2.1) and [Configuration](#2.2).

## System Overview

MuMuAINovel employs a three-tier architecture with strict separation between presentation (React SPA frontend), business logic (FastAPI backend with service layer), and data persistence (PostgreSQL for relational data). The system is designed for Docker Compose deployment with separate containers for application and database services, supporting 80-150 concurrent users with multi-tenant data isolation at the application layer.

### Technology Stack Summary

| Layer | Technologies | Key Files |
|-------|-------------|-----------|
| **Frontend** | React 18.3, TypeScript 5.9, Ant Design 5.27, Zustand 5.0, Axios | [frontend/package.json:12-30]() |
| **Backend** | FastAPI 0.109, SQLAlchemy 2.x (async), Python 3.11, asyncpg | [backend/app/main.py:1-69](), [README.md:6-7]() |
| **Database** | PostgreSQL 18 with connection pooling, SQLite support | [backend/app/database.py:1-143](), [README.md:219-268]() |
| **AI Services** | OpenAI SDK, Google Gemini, Anthropic Claude, httpx pooling | [backend/app/main.py:54-56](), [backend/.env.example:61-70]() |
| **Specialized Services** | PlotAnalyzer, MemoryService, MCP Registry, PromptService | [backend/app/main.py:15-16](), [backend/app/models/__init__.py:1-50]() |
| **Deployment** | Docker Compose (multi-container), uvicorn ASGI server | [README.md:176-204](), [backend/app/main.py:178-210]() |

Sources: [README.md:1-10](), [backend/.env.example:10-15](), [frontend/package.json:12-30](), [backend/app/main.py:144-177]()

## High-Level Architecture

The following diagram shows the major architectural layers and how they communicate:

### Diagram: System Layers and Communication Paths

```mermaid
graph TB
    subgraph Client["Client Layer"]
        Browser["Web Browser"]
        ReactApp["React Application<br/>frontend/package.json"]
    end
    
    subgraph Backend["Backend Container - FastAPI"]
        subgraph API["API Router Layer - app/api/"]
            AuthAPI["auth.py<br/>/api/auth"]
            ProjectAPI["projects.py<br/>/api/projects"]
            WizardAPI["wizard_stream.py<br/>/api/wizard-stream"]
            OutlineAPI["outlines.py<br/>/api/outlines"]
            ChapterAPI["chapters.py<br/>/api/chapters"]
            CharacterAPI["characters.py<br/>/api/characters"]
            SettingsAPI["settings.py<br/>/api/settings"]
            InspirationAPI["inspiration.py<br/>/api/inspiration"]
        end
        
        subgraph Services["Service Layer - app/services/"]
            AIService["ai_service.py<br/>AIService"]
            PromptService["prompt_service.py<br/>PromptService"]
            PlotAnalyzer["plot_analyzer.py<br/>PlotAnalyzer"]
            MemoryService["memory_service.py<br/>MemoryService"]
            MCPClient["mcp.py<br/>mcp_client"]
        end
        
        Database["database.py<br/>get_db()<br/>shared_postgres engine"]
    end
    
    subgraph Data["Data Layer - Docker Volumes"]
        PostgresDB[("PostgreSQL Container<br/>postgres:18-alpine<br/>Port 5432")]
        Covers["./storage/generated_covers"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        Claude["Anthropic Claude API"]
        LinuxDO["LinuxDO OAuth"]
    end
    
    Browser --> ReactApp
    ReactApp -->|"REST/SSE"| AuthAPI
    ReactApp -->|"REST/SSE"| ProjectAPI
    ReactApp -->|"SSE"| WizardAPI
    ReactApp -->|"REST/SSE"| OutlineAPI
    ReactApp -->|"REST/SSE"| ChapterAPI
    ReactApp -->|"REST"| CharacterAPI
    ReactApp -->|"REST"| SettingsAPI
    
    WizardAPI --> AIService
    OutlineAPI --> AIService
    ChapterAPI --> AIService
    ChapterAPI --> PlotAnalyzer
    InspirationAPI --> AIService
    
    AIService --> OpenAI
    AIService --> Gemini
    AIService --> Claude
    AIService --> MCPClient
    
    API --> Database
    Database --> PostgresDB
```

Sources: [backend/app/main.py:144-177](), [backend/app/database.py:46-143](), [backend/.env.example:61-78](), [README.md:219-268]()

## Key Architectural Patterns

### 1. Application-Level Multi-Tenant Data Isolation

The system uses a single shared PostgreSQL database with application-level data isolation. All queries automatically filter by `user_id` through SQLAlchemy, ensuring complete data separation between users.

**Shared Connection Pool Architecture:**
- Single `shared_postgres` engine serves all users in PostgreSQL mode [backend/app/database.py:57-59]().
- Connection pool configuration: `pool_size` (default 30), `max_overflow` (default 20) [backend/app/database.py:107-118]().
- `pool_pre_ping=True` validates connections before use [backend/app/database.py:100]().
- SQLite support includes WAL mode for better concurrency [backend/app/database.py:124-138]().

**User Isolation Mechanism:**
1. `AuthMiddleware` extracts `user_id` from session/token and sets `request.state.user_id` [backend/app/main.py:96]().
2. `get_db()` dependency reads `request.state.user_id` and injects it into session context [backend/app/database.py:151-154]().
3. All models include a `user_id` field for row-level isolation [backend/app/database.py:49]().

**Session Statistics and Monitoring:**
The system tracks connection health with `_session_stats` [backend/app/database.py:36-43]():
- `active`: Currently active sessions (warning threshold: >10) [backend/app/main.py:140]().
- `generator_exits`: SSE disconnections tracking [backend/app/database.py:177-178]().

Sources: [backend/app/database.py:1-190](), [backend/app/main.py:122-141](), [backend/.env.example:22-34]()

### 2. AI Provider Abstraction with MCP Integration

The `AIService` provides a unified interface for multiple AI providers, abstracting differences in API formats and streaming mechanisms.

**Provider Support:**
- **OpenAI**: Configured via `OPENAI_API_KEY` and `OPENAI_BASE_URL` [backend/.env.example:62-63]().
- **Google Gemini & Anthropic Claude**: Supported as mainstream models [README.md:69]().
- **MCP (Model Context Protocol)**: Integrated via `mcp_client` to allow AI to use external tools [backend/app/main.py:15, 52]().

**Resource Management:**
- `cleanup_http_clients()` ensures proper shutdown of AI connection pools [backend/app/main.py:55-56]().
- `lifespan` manager handles registration and cleanup of MCP status sync [backend/app/main.py:28-61]().

Sources: [backend/app/main.py:15-61](), [backend/.env.example:61-70](), [README.md:69-70]()

### 3. Server-Sent Events (SSE) for Real-Time Progress

All long-running AI generation operations (World Building, Chapter Generation, etc.) use SSE to stream progress updates to the client.

**Implementation Pattern:**
- `wizard_stream.router` handles multi-step project creation [backend/app/main.py:160]().
- `chapters.router` provides streaming chapter generation [backend/app/main.py:165]().
- `_session_stats` explicitly tracks `generator_exits` to handle SSE disconnects without leaking database connections [backend/app/database.py:177-185]().

Sources: [backend/app/main.py:160-165](), [backend/app/database.py:177-186]()

### Diagram: Request Flow Through Backend Stack

This diagram shows a typical AI generation request flowing through the backend, using actual code identifiers:

```mermaid
sequenceDiagram
    participant Client as "React Frontend<br/>axios client"
    participant Route as "chapters.py<br/>generate_chapter()"
    participant Auth as "auth_middleware.py<br/>AuthMiddleware"
    participant DB as "database.py<br/>get_db()"
    participant AI as "ai_service.py<br/>AIService"
    participant MCP as "mcp.py<br/>mcp_client"
    participant Postgres as "PostgreSQL<br/>mumuai_novel DB"
    
    Client->>Route: "POST /api/chapters/generate"
    Route->>Auth: "Process Request"
    Auth-->>Route: "Set request.state.user_id"
    
    Route->>DB: "get_db(request)"
    DB->>Postgres: "Checkout Connection"
    DB-->>Route: "AsyncSession"
    
    Route->>AI: "generate_text_stream()"
    AI->>MCP: "Check available tools"
    
    loop "Streaming"
        AI-->>Route: "Yield Content Chunk"
        Route-->>Client: "SSE Event"
    end
    
    Route->>Postgres: "UPDATE chapters SET content=..."
    Postgres-->>Route: "Commit"
    Route-->>Client: "SSE Done"
```

Sources: [backend/app/main.py:96](), [backend/app/database.py:146-165](), [backend/app/main.py:28-52](), [backend/app/database.py:173-186]()

## Scalability and Performance Characteristics

### Connection Management
The system is optimized for high concurrency by using `asyncpg` for asynchronous PostgreSQL communication and connection pooling [backend/app/database.py:86-118]().

### Hardware Requirements
- **Minimum**: 2 Core CPU, 2GB RAM [README.md:140-141]().
- **High Concurrency (80-150 users)**: 8 Core CPU, 16GB RAM [README.md:158-159]().
- **Embedding Storage**: Approximately 400MB disk space for models [README.md:164]().

### Deployment Structure
The application is containerized using Docker, with volumes for:
- `./logs`: Application logs [README.md:278]().
- `./storage/generated_covers`: AI-generated book covers [README.md:280]().
- `postgres_data`: Persistent relational data [README.md:229]().

Sources: [README.md:134-168](), [README.md:218-300](), [backend/app/database.py:86-118]()

## Summary

MuMuAINovel's architecture balances simplicity with production-grade features:
- **FastAPI** provides a high-performance asynchronous backend.
- **React & Ant Design** deliver a responsive, feature-rich writing interface.
- **SQLAlchemy** ensures data integrity and multi-user isolation.
- **SSE & MCP** enable sophisticated, real-time AI interactions.

The system is designed to be easily extensible, allowing developers to add new AI providers or specialized writing tools within the established service-oriented framework.

---


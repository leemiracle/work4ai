<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 4 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page provides a high-level overview of Parlant's system architecture, covering the major layers, components, and integration points. For detailed information about specific subsystems, see:
- Request processing pipeline: [Request Flow & Processing Pipeline](#4.1)
- AlphaEngine internals: [AlphaEngine Processing Loop](#4.2)
- Server initialization: [Server & Application Layer](#4.3)
- Data persistence: [Data Storage & Persistence](#4.4)

## Purpose and Scope

This document describes Parlant's overall system architecture—how the major layers interact, where different types of processing occur, and how data flows through the system. It focuses on structural organization rather than behavioral details like guideline matching or tool calling, which are covered in dedicated pages.

---

## High-Level Architecture

Parlant is organized into six major layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph "Client Interfaces"
        CLI["parlant CLI<br/>(client.py)"]
        WebUI["Chat Web UI<br/>(React + IndexedDB)"]
        SDK["Python SDK<br/>(sdk.py)"]
    end
    
    subgraph "API Gateway"
        FastAPI["FastAPI Application<br/>create_api_app"]
        Auth["AuthorizationPolicy"]
        Routers["API Routers<br/>(agents, sessions, guidelines, etc.)"]
    end
    
    subgraph "Application Facade"
        Application["Application"]
        AgentMod["AgentModule"]
        SessionMod["SessionModule"]
        GuidelineMod["GuidelineModule"]
        ToolMod["ServiceModule"]
        OtherMods["...other modules"]
    end
    
    subgraph "Core Engine"
        AlphaEngine["AlphaEngine"]
        GuidelineMatcher["GuidelineMatcher"]
        RelResolver["RelationalResolver"]
        ToolEventGen["ToolEventGenerator"]
        MsgGen["MessageGenerator /<br/>CannedResponseGenerator"]
    end
    
    subgraph "Tool Integration"
        PluginServer["PluginServer"]
        LocalToolService["LocalToolService"]
        OpenAPIClient["OpenAPIClient"]
        MCPToolServer["MCPToolServer"]
        ServiceRegistry["ServiceRegistry"]
    end
    
    subgraph "Data Persistence"
        EntityQueries["EntityQueries"]
        EntityCommands["EntityCommands"]
        Stores["12+ Domain Stores"]
        DocDB["DocumentDatabase<br/>(JSONFileDocumentDatabase)"]
        VectorDB["VectorDatabase<br/>(ChromaDB)"]
    end
    
    CLI -->|HTTP| FastAPI
    WebUI -->|HTTP/SSE| FastAPI
    SDK -->|Direct| Application
    
    FastAPI --> Auth
    Auth --> Routers
    Routers --> Application
    
    Application --> SessionMod
    SessionMod --> AlphaEngine
    
    AlphaEngine --> GuidelineMatcher
    AlphaEngine --> RelResolver
    AlphaEngine --> ToolEventGen
    AlphaEngine --> MsgGen
    
    ToolEventGen --> ServiceRegistry
    ServiceRegistry --> PluginServer
    ServiceRegistry --> LocalToolService
    ServiceRegistry --> OpenAPIClient
    ServiceRegistry --> MCPToolServer
    
    AlphaEngine --> EntityQueries
    AlphaEngine --> EntityCommands
    EntityQueries --> Stores
    EntityCommands --> Stores
    Stores --> DocDB
    Stores --> VectorDB
```

**Sources**: [src/parlant/bin/server.py:1-400](), [src/parlant/api/app.py:1-130](), [src/parlant/core/application.py:30-60](), [src/parlant/core/engines/alpha/engine.py:142-188]()

---

## Client Interfaces

Parlant provides three entry points for interacting with the system:

| Interface | Implementation | Use Case |
|-----------|---------------|----------|
| **Python SDK** | `parlant.sdk.Server` | Programmatic agent definition and control |
| **CLI Client** | `parlant` command | Command-line interaction and testing |
| **Web UI** | React app at `/chat` | Browser-based chat interface |

### Web UI
The web UI is a React application served from `/chat` that provides a chat interface. It uses:
- Server-Sent Events (SSE) for real-time message streaming.
- HTTP endpoints for entity management.

**Sources**: [src/parlant/api/app.py:171-177](), [src/parlant/api/app.py:63-65]()

---

## API Gateway Layer

The API gateway is implemented as a FastAPI application created by `create_api_app()` [src/parlant/api/app.py:108]():

```mermaid
graph LR
    Request["HTTP Request"] --> Middleware["Middleware Chain"]
    Middleware --> ContextVars["Context Variable<br/>Propagation"]
    ContextVars --> Cancellation["Cancellation<br/>Handling"]
    Cancellation --> TraceID["Trace ID<br/>Assignment"]
    TraceID --> Auth["Authorization<br/>Check"]
    Auth --> Router["Route Handler"]
    Router --> AppModule["Application<br/>Module"]
    AppModule --> Response["HTTP Response"]
```

### Key Components

**AuthorizationPolicy** (`src/parlant/api/authorization.py`)
- `DevelopmentAuthorizationPolicy`: Permissive policy for development [src/parlant/api/authorization.py:52]().
- `ProductionAuthorizationPolicy`: Enforces operation-based permissions [src/parlant/api/authorization.py:53]().

**API Routers** (in `src/parlant/api/`)
- `agents.py`: Agent CRUD operations [src/parlant/api/app.py:36]().
- `sessions.py`: Session management and event streaming [src/parlant/api/app.py:40]().
- `guidelines.py`: Guideline CRUD and relationship management [src/parlant/api/app.py:42]().
- `services.py`: Tool service registration [src/parlant/api/app.py:44]().

**Sources**: [src/parlant/api/app.py:108-210](), [src/parlant/bin/server.py:50-54]()

---

## Application Layer

The `Application` class [src/parlant/core/application.py:30]() serves as a facade over domain-specific modules:

```mermaid
graph TB
    Application["Application<br/>(application.py)"]
    
    Application --> AgentModule["AgentModule"]
    Application --> SessionModule["SessionModule"]
    Application --> GuidelineModule["GuidelineModule"]
    Application --> JourneyModule["JourneyModule"]
    Application --> ServiceModule["ServiceModule"]
    Application --> TagModule["TagModule"]
    Application --> CustomerModule["CustomerModule"]
    Application --> VariableModule["ContextVariableModule"]
    Application --> RelationshipModule["RelationshipModule"]
    Application --> GlossaryModule["GlossaryModule"]
    Application --> EvaluationModule["EvaluationModule"]
    Application --> CapabilityModule["CapabilityModule"]
    Application --> CannedResponseModule["CannedResponseModule"]
```

### Module Responsibilities

Each module encapsulates business logic for a specific domain. For example, `SessionModule` manages session lifecycles and triggers engine processing, while `GuidelineModule` handles guideline CRUD and associations [src/parlant/core/application.py:31-46]().

**Sources**: [src/parlant/core/application.py:1-60](), [src/parlant/core/app_modules/sessions.py:78]()

---

## Core Engine Layer

The core engine is responsible for processing customer messages and generating agent responses. The main component is `AlphaEngine` [src/parlant/core/engines/alpha/engine.py:142]():

```mermaid
graph TB
    subgraph "AlphaEngine Processing"
        Process["process()<br/>Main entry point"]
        LoadCtx["_load_context()<br/>Load agent, session, customer"]
        PrepIter["_run_preparation_iteration()<br/>Iterative processing"]
        MatchGL["GuidelineMatcher<br/>Match relevant guidelines"]
        ResolveRel["RelationalResolver<br/>Apply relationships"]
        ExecTools["ToolEventGenerator.execute_tool_calls()<br/>Execute tools"]
        GenMsg["MessageGenerator /<br/>CannedResponseGenerator<br/>Generate response"]
    end
    
    Process --> LoadCtx
    LoadCtx --> PrepIter
    PrepIter --> MatchGL
    MatchGL --> ResolveRel
    ResolveRel --> ExecTools
    ExecTools --> PrepIter
    PrepIter --> GenMsg
```

### AlphaEngine Subsystems

- **GuidelineMatcher**: Identifies relevant guidelines based on context [src/parlant/core/engines/alpha/engine.py:170]().
- **RelationalResolver**: Applies relationship rules like PRIORITY or DEPENDENCY [src/parlant/core/engines/alpha/engine.py:171]().
- **ToolEventGenerator**: Infers and executes tool calls [src/parlant/core/engines/alpha/engine.py:172]().
- **Message Generators**: `MessageGenerator` (fluid) [src/parlant/core/engines/alpha/engine.py:173]() and `CannedResponseGenerator` (template-based) [src/parlant/core/engines/alpha/engine.py:174]().

**Sources**: [src/parlant/core/engines/alpha/engine.py:142-200]()

---

## Data Persistence Layer

Parlant uses a repository pattern with centralized query and command interfaces [src/parlant/core/entity_cq.py:103]():

```mermaid
graph TB
    subgraph "Query/Command Interface"
        EntityQueries["EntityQueries"]
        EntityCommands["EntityCommands"]
    end
    
    subgraph "Domain Stores"
        AgentStore["AgentDocumentStore"]
        SessionStore["SessionDocumentStore"]
        GuidelineStore["GuidelineDocumentStore"]
        ContextVarStore["ContextVariableDocumentStore"]
        CustomerStore["CustomerDocumentStore"]
        TagStore["TagDocumentStore"]
        ToolAssocStore["GuidelineToolAssociationDocumentStore"]
    end
    
    subgraph "Storage Backends"
        DocDB["DocumentDatabase<br/>JSONFileDocumentDatabase"]
        VectorDB["VectorDatabase<br/>ChromaDB"]
    end
    
    EntityQueries --> AgentStore
    EntityQueries --> SessionStore
    EntityQueries --> GuidelineStore
    
    AgentStore --> DocDB
    SessionStore --> DocDB
    GuidelineStore --> DocDB
    
    GuidelineStore -.-> VectorDB
```

### Storage Architecture

- **DocumentDatabase**: Implementation `JSONFileDocumentDatabase` [tests/conftest.py:26]() stores structured data like `Agent` [src/parlant/core/agents.py:74]() and `Guideline` [src/parlant/core/guidelines.py:55]().
- **VectorDatabase**: Implementation `ChromaDB` (or `TransientVectorDatabase` [src/parlant/bin/server.py:49]()) handles semantic search.

**Sources**: [src/parlant/core/entity_cq.py:103](), [src/parlant/core/agents.py:158](), [src/parlant/core/guidelines.py:263](), [src/parlant/core/customers.py:150](), [src/parlant/core/context_variables.py:227]()

---

## Initialization Flow

Server startup is managed in `src/parlant/bin/server.py`. It uses `lagom.Container` [src/parlant/bin/server.py:26]() for dependency injection.

1. **Container Setup**: Configures singletons for `Logger`, `Tracer`, and `Meter` [src/parlant/bin/server.py:549-570]().
2. **Database Initialization**: Creates `DocumentDatabase` and `VectorDatabase` instances [src/parlant/bin/server.py:580-600]().
3. **Store Registration**: Registers domain stores like `AgentDocumentStore` and `GuidelineDocumentStore` [src/parlant/bin/server.py:600-650]().
4. **API App Creation**: Calls `create_api_app` to initialize the FastAPI instance [src/parlant/bin/server.py:700]().

**Sources**: [src/parlant/bin/server.py:549-750](), [src/parlant/api/app.py:108-132]()

---

## Summary

Parlant's architecture follows a layered design with clear separation of concerns:
- **API Gateway**: FastAPI-based HTTP interface.
- **Application Layer**: Domain modules (e.g., `AgentModule`, `SessionModule`) implementing business logic.
- **Engine Layer**: `AlphaEngine` orchestrating context loading, matching, and generation.
- **Persistence Layer**: Store abstractions (e.g., `AgentStore`) backed by `DocumentDatabase` and `VectorDatabase`.

For details, see [Request Flow & Processing Pipeline](#4.1).

---


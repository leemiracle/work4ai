<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/parlant/bin/client.py](src/parlant/bin/client.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/version.py](src/parlant/core/version.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)
- [uv.lock](uv.lock)

</details>



Parlant is a conversational AI governance framework that provides dynamic context engineering for customer-facing agents. This page introduces the system's architecture, core components, and operational flow. For detailed information about specific subsystems, refer to the linked sections below.

**Scope**: This page covers the high-level architecture, major components, and their interactions. For implementation details:
- Agent behavior specification → [Core Concepts](#3)
- Request processing mechanics → [System Architecture](#4)
- Behavioral systems → [Behavioral Systems](#5)
- Tool integration → [Tool & Service Integration](#6)
- Message generation → [Response Generation](#7)

---

## What is Parlant?

Parlant solves the conversational context engineering problem: getting the right context—no more, no less—into the LLM prompt at the right time. Traditional approaches fail at scale because system prompts become overloaded with instructions, or routing graphs become too brittle for natural interactions.

Parlant's approach: developers define behavioral rules, knowledge, and tools once using declarative constructs (Guidelines, Journeys, Tools). At runtime, the `AlphaEngine` narrows the context to what's immediately relevant for each conversational turn, ensuring the LLM stays focused and aligned.

**Use case**: Enterprise B2C and sensitive B2B interactions requiring consistency, compliance, and brand control.

**Sources**: [README.md:44-80](), [src/parlant/sdk.py:87-139]()

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        SDK["parlant.sdk<br/>(Python SDK)"]
        CLI["parlant CLI<br/>(Command-line client)"]
        WebUI["Chat Web UI<br/>(React + IndexedDB)"]
    end
    
    subgraph "API Layer"
        FastAPI["FastAPI Application<br/>create_api_app()"]
        Auth["AuthorizationPolicy<br/>BasicRateLimiter"]
        Routers["API Routers<br/>(agents, sessions, guidelines, tools)"]
    end
    
    subgraph "Application Layer"
        Application["Application Facade"]
        Modules["Domain Modules<br/>(SessionModule, GuidelineModule,<br/>AgentModule, ToolModule)"]
    end
    
    subgraph "Core Engine"
        AlphaEngine["AlphaEngine<br/>process()"]
        GuidelineMatcher["GuidelineMatcher"]
        RelationalResolver["RelationalResolver"]
        ToolCaller["ToolCaller"]
        MessageGen["MessageGenerator /<br/>CannedResponseGenerator"]
    end
    
    subgraph "Tool System"
        PluginServer["PluginServer<br/>(@tool decorator)"]
        ServiceRegistry["ServiceRegistry"]
        ToolBatcher["ToolCallBatcher"]
    end
    
    subgraph "Persistence"
        EntityQueries["EntityQueries"]
        Stores["12+ Domain Stores<br/>(AgentStore, SessionStore,<br/>GuidelineStore, JourneyStore,<br/>RelationshipStore, etc.)"]
        DocDB["DocumentDatabase<br/>(JSONFileDocumentDatabase)"]
        VectorDB["VectorDatabase<br/>(ChromaDB)"]
    end
    
    subgraph "External Services"
        NLP["NLPService<br/>(OpenAI/Anthropic/Emcie)"]
        SchemaGen["SchematicGenerator"]
    end
    
    SDK --> Application
    CLI --> FastAPI
    WebUI --> FastAPI
    
    FastAPI --> Auth
    Auth --> Routers
    Routers --> Application
    
    Application --> Modules
    Modules --> AlphaEngine
    
    AlphaEngine --> GuidelineMatcher
    AlphaEngine --> RelationalResolver
    AlphaEngine --> ToolCaller
    AlphaEngine --> MessageGen
    
    ToolCaller --> ToolBatcher
    ToolCaller --> ServiceRegistry
    ServiceRegistry --> PluginServer
    
    AlphaEngine --> EntityQueries
    EntityQueries --> Stores
    Stores --> DocDB
    Stores --> VectorDB
    
    MessageGen --> SchemaGen
    ToolCaller --> SchemaGen
    SchemaGen --> NLP
```

**Architecture layers**:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Entry Points** | Developer interfaces | `parlant.sdk.Server`, CLI client, React WebUI |
| **API Gateway** | HTTP/SSE interface | `create_api_app()`, `AuthorizationPolicy`, route handlers |
| **Application** | Orchestration facade | `_Application` class, domain modules |
| **Core Engine** | Behavioral processing | `AlphaEngine`, `GuidelineMatcher`, `RelationalResolver` |
| **Tools** | External capability integration | `PluginServer`, `ServiceRegistry`, `ToolCallBatcher` |
| **Persistence** | Data storage | `EntityQueries`, 12+ domain stores, databases |
| **External Services** | LLM & embeddings | `NLPService` implementations, `SchematicGenerator` |

**Sources**: [src/parlant/sdk.py:73-240](), [src/parlant/bin/client.py:36-78](), [pyproject.toml:66-70]()

---

## Core Behavioral Components

Parlant's runtime behavior is defined through declarative constructs. This diagram maps conceptual names to concrete code entities:

```mermaid
graph LR
    subgraph "Developer Defines (SDK)"
        Agent["Agent<br/>create_agent()"]
        Guideline["Guideline<br/>create_guideline()"]
        Journey["Journey<br/>create_journey()"]
        Tool["Tool<br/>@tool decorator"]
        Relationship["Relationship<br/>prioritize_over()<br/>depend_on()<br/>entail()"]
    end
    
    subgraph "Storage Layer"
        AgentStore["AgentStore<br/>(AgentDocumentStore)"]
        GuidelineStore["GuidelineStore<br/>(GuidelineDocumentStore)"]
        JourneyStore["JourneyStore<br/>(JourneyDocumentStore)"]
        RelStore["RelationshipStore<br/>(RelationshipDocumentStore)"]
        ServiceReg["ServiceRegistry<br/>(ServiceDocumentRegistry)"]
    end
    
    subgraph "Runtime Projection"
        GuidelineContent["GuidelineContent<br/>(condition, action)"]
        JourneyProj["JourneyGuidelineProjection<br/>project_journey_to_guidelines()"]
        ToolEntry["ToolEntry<br/>(ToolFunction + metadata)"]
    end
    
    subgraph "Engine Processing"
        EngineContext["EngineContext<br/>(interaction, variables)"]
        GuidelineMatch["GuidelineMatch<br/>(guideline, score, rationale)"]
        RelKinds["RelationshipKind<br/>(PRIORITY, DEPENDENCY,<br/>ENTAILMENT, REEVALUATION,<br/>DISAMBIGUATION)"]
    end
    
    Agent --> AgentStore
    Guideline --> GuidelineStore
    Journey --> JourneyStore
    Relationship --> RelStore
    Tool --> ServiceReg
    
    GuidelineStore --> GuidelineContent
    JourneyStore --> JourneyProj
    ServiceReg --> ToolEntry
    
    GuidelineContent --> EngineContext
    JourneyProj --> GuidelineMatch
    ToolEntry --> EngineContext
    RelStore --> RelKinds
```

**Component mapping**:

| Concept | SDK Interface | Storage | Runtime Form |
|---------|--------------|---------|--------------|
| **Agent** | `Server.create_agent()` | `AgentStore` | `Agent` (with `CompositionMode`) |
| **Guideline** | `Agent.create_guideline()` | `GuidelineStore` | `_GuidelineMatch` (condition-action pair) |
| **Journey** | `Agent.create_journey()` | `JourneyStore` | Projected to `Guideline[]` via `JourneyGuidelineProjection` |
| **Tool** | `@tool` decorator | `ServiceRegistry` | `Tool` entry with `ToolFunction` |
| **Relationship** | `prioritize_over()`, `depend_on()`, `entail()` | `RelationshipStore` | `RelationshipKind` enum values |

**Sources**: [src/parlant/sdk.py:88-227](), [src/parlant/core/engines/alpha/relational_resolver.py:47-56](), [tests/sdk/test_journeys.py:37-41](), [tests/sdk/test_guidelines.py:34-52]()

---

## Request Processing Flow

When a customer message arrives, the system executes a multi-phase processing pipeline:

```mermaid
flowchart TD
    Start["Customer Message"] --> SessionCreate["SessionStore.create_event()<br/>(EventKind.MESSAGE)"]
    SessionCreate --> Trigger["Background task triggered<br/>(if auto mode)"]
    
    Trigger --> LoadCtx["AlphaEngine._load_context()<br/>Load variables, glossary, capabilities"]
    
    LoadCtx --> Match["GuidelineMatcher.match()<br/>Match relevant guidelines"]
    
    Match --> Resolve["RelationalResolver.resolve()<br/>Apply DEPENDENCY, PRIORITY,<br/>ENTAILMENT relationships"]
    
    Resolve --> JourneyProj["JourneyGuidelineProjection<br/>Project active journeys to guidelines"]
    
    JourneyProj --> ToolPhase["ToolCaller.infer_tool_calls()<br/>Identify required tools"]
    
    ToolPhase --> ToolExec["ToolCallBatcher.execute()<br/>Call external services"]
    
    ToolExec --> ToolResults["ToolResult<br/>(data + transient guidelines)"]
    
    ToolResults --> Reeval{Reevaluation<br/>needed?}
    
    Reeval -->|Yes| Match
    Reeval -->|No| CompositionMode{Agent<br/>CompositionMode?}
    
    CompositionMode -->|FLUID| FluidGen["MessageGenerator.generate()<br/>Free-form LLM response"]
    
    CompositionMode -->|STRICT/COMPOSITED| CannedGen["CannedResponseGenerator.generate()<br/>Template selection"]
    
    FluidGen --> EmitMsg["SessionStore.emit_message_event()<br/>EventSource.AI_AGENT"]
    CannedGen --> EmitMsg
    
    EmitMsg --> SSE["SessionListener<br/>Server-Sent Events stream"]
    
    SSE --> Client["Client receives message"]
```

**Processing phases**:

1. **Context Loading**: Loads session variables, glossary terms, agent capabilities.
2. **Guideline Matching**: Scores guidelines by contextual relevance using `GuidelineMatcher`.
3. **Relationship Resolution**: Filters guidelines using dependency/priority rules via `RelationalResolver`.
4. **Tool Calling**: `ToolCaller` infers required tools, executes them, and collects `ToolResult` objects.
5. **Message Generation**: Uses either `MessageGenerator` (fluid) or `CannedResponseGenerator` (strict/composited).
6. **Event Emission**: Publishes message events via `SessionStore`, streamed to clients via SSE.

**Sources**: [src/parlant/sdk.py:128-196](), [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [CHANGELOG.md:18-25]()

---

## Data Persistence Architecture

Parlant uses a repository pattern with dual storage backends:

```mermaid
graph TB
    subgraph "Domain Stores"
        AgentStore["AgentStore<br/>(AgentDocumentStore)"]
        SessionStore["SessionStore<br/>(SessionDocumentStore)"]
        GuidelineStore["GuidelineStore<br/>(GuidelineDocumentStore)"]
        JourneyStore["JourneyStore<br/>(JourneyDocumentStore)"]
        RelStore["RelationshipStore<br/>(RelationshipDocumentStore)"]
        ContextVarStore["ContextVariableStore<br/>(ContextVariableDocumentStore)"]
        GlossaryStore["GlossaryStore<br/>(GlossaryVectorStore)"]
        CannedStore["CannedResponseStore<br/>(CannedResponseVectorStore)"]
    end
    
    subgraph "Storage Backends"
        DocDB["DocumentDatabase<br/>(JSONFileDocumentDatabase)"]
        VectorDB["VectorDatabase<br/>(ChromaDB)"]
    end
    
    AgentStore --> DocDB
    SessionStore --> DocDB
    GuidelineStore --> DocDB
    JourneyStore --> DocDB
    RelStore --> DocDB
    ContextVarStore --> DocDB
    
    GuidelineStore --> VectorDB
    GlossaryStore --> VectorDB
    JourneyStore --> VectorDB
    CannedStore --> VectorDB
```

**Storage strategy**:

| Data Type | Store | Backend |
|-----------|-------|---------|
| **Agents** | `AgentStore` | `JSONFileDocumentDatabase` |
| **Sessions** | `SessionStore` | `JSONFileDocumentDatabase` |
| **Guidelines** | `GuidelineStore` | JSON + VectorDB (Chroma) |
| **Journeys** | `JourneyStore` | JSON + VectorDB (Chroma) |
| **Relationships** | `RelationshipStore` | `JSONFileDocumentDatabase` |
| **Glossary** | `GlossaryStore` | `VectorDatabase` |

**Migration system**: Parlant includes `parlant-prepare-migration` to handle schema upgrades, such as the migration of journey `conditions` to `triggers`.

**Sources**: [src/parlant/sdk.py:73-227](), [pyproject.toml:69-72](), [CHANGELOG.md:18-18]()

---

## Tool Integration System

Parlant provides multiple methods for integrating external capabilities:

```mermaid
graph TB
    subgraph "Service Types"
        PluginServer["PluginServer<br/>(@tool decorator)"]
        OpenAPIClient["OpenAPIClient<br/>(REST APIs)"]
        MCPToolServer["MCPToolServer<br/>(MCP Protocol)"]
        LocalToolService["LocalToolService<br/>(Local Python)"]
    end
    
    subgraph "Execution"
        ServiceRegistry["ServiceRegistry"]
        ToolCaller["ToolCaller"]
        ToolBatcher["ToolCallBatcher"]
    end
    
    PluginServer --> ServiceRegistry
    OpenAPIClient --> ServiceRegistry
    MCPToolServer --> ServiceRegistry
    LocalToolService --> ServiceRegistry
    
    ServiceRegistry --> ToolCaller
    ToolCaller --> ToolBatcher
    ToolBatcher --> ToolResult["ToolResult<br/>(data + transient guidelines)"]
```

**Tool service types**:
- **PluginServer**: Python functions decorated with `@tool`.
- **OpenAPIClient**: External REST APIs with OpenAPI specifications.
- **MCPToolServer**: Model Context Protocol services.
- **LocalToolService**: In-process Python module imports.

**Sources**: [src/parlant/sdk.py:182-196](), [pyproject.toml:25-33](), [CHANGELOG.md:61-62]()

---

## Summary

Parlant's architecture separates concerns into distinct layers:
- **Client interfaces** (SDK, CLI, WebUI) provide declarative behavior definition.
- **Core engine** (`AlphaEngine`, `RelationalResolver`) executes the context engineering algorithm.
- **Persistence layer** manages state with dual storage backends.
- **External services** (`NLPService`) integrate LLMs from providers like OpenAI, Anthropic, and Gemini.

The system's key innovation is **dynamic context narrowing**: on each turn, it matches relevant guidelines, resolves relationships to filter the active set, calls required tools, and generates a response using only the focused context.

**Sources**: [README.md:123-133](), [src/parlant/sdk.py:230-236](), [pyproject.toml:76-109]()

---


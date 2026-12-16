# Page: Overview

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

# Page: Getting Started

# Getting Started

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



This page provides a quick-start guide for installing Parlant, creating your first agent, defining behavioral guidelines, and running the server to process conversational interactions. For detailed information about core concepts and terminology, see [Core Concepts](). For comprehensive architectural details, see [System Architecture]().

## Installation

Parlant requires Python 3.10 or later (up to 3.14). Install via pip:

```bash
pip install parlant
```

**Sources:** [pyproject.toml:11](), [README.md:84-85]()

### Python Version Requirements

The package is constrained to `>=3.10,<3.15` due to compatibility requirements with underlying dependencies including torch and triton.

**Sources:** [pyproject.toml:11]()

### Optional Extras

Parlant supports multiple NLP providers and storage backends through optional dependencies:

| Extra | Purpose | Install Command |
|-------|---------|----------------|
| `chroma` | ChromaDB vector database | `pip install parlant[chroma]` |
| `qdrant` | Qdrant vector database | `pip install parlant[qdrant]` |
| `anthropic` | Anthropic AI models | `pip install parlant[anthropic]` |
| `openai` | OpenAI models (included by default) | Base installation |
| `litellm` | Multi-provider LLM proxy | `pip install parlant[litellm]` |
| `gemini` | Google Gemini models | `pip install parlant[gemini]` |

**Sources:** [pyproject.toml:71-109]()

## Server Initialization

Parlant can be started in two ways: programmatically via the Python SDK or through the CLI server.

### Option 1: SDK Server (Recommended for Development)

The `parlant.sdk.Server` class provides an async context manager that initializes all required components:

```python
import parlant.sdk as p

async with p.Server() as server:
    # Server is running, create agents and interact
    agent = await server.create_agent(
        name="Customer Support",
        description="Handles customer inquiries"
    )
```

The `Server` class manages:
- Document database initialization ([JSONFileDocumentDatabase]())
- Vector database setup (ChromaDB or Qdrant)
- NLP service configuration ([NLPService]())
- FastAPI application lifecycle
- Background task orchestration

**Sources:** [src/parlant/sdk.py:2234-2327](), [README.md:90-94]()

### Option 2: CLI Server (Production)

For production deployments, use the `parlant-server` CLI:

```bash
parlant-server run --port 8080 --host 0.0.0.0
```

**Available CLI options:**

| Flag | Purpose | Default |
|------|---------|---------|
| `-p, --port` | Server port | 8080 |
| `--host` | Bind address | 127.0.0.1 |
| `--home` | Data directory | `~/.parlant` |
| `--migrate` | Auto-migrate schemas | False |

The CLI entry point is defined in [pyproject.toml:68]() as `parlant-server = "parlant.bin.server:main"`.

**Sources:** [pyproject.toml:68](), [src/parlant/bin/client.py:67-68]()

### Server Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        SDK["p.Server<br/>(parlant.sdk.Server)"]
        CLI["parlant-server<br/>(parlant.bin.server.main)"]
    end
    
    subgraph "Server Initialization"
        Container["lagom.Container<br/>(Dependency Injection)"]
    end
    
    subgraph "Core Services"
        FastAPI["FastAPI Application<br/>(src/parlant/sdk.py:2285)"]
        Application["Application Facade<br/>(parlant.core.application.Application)"]
        NLPService["NLPService<br/>(parlant.core.nlp.service.NLPService)"]
    end
    
    subgraph "Storage Layer"
        DocDB["JSONFileDocumentDatabase<br/>(parlant.adapters.db.json_file)"]
        VectorDB["VectorDatabase<br/>(Transient/Chroma/Qdrant)"]
    end
    
    SDK --> Container
    CLI --> Container
    Container --> FastAPI
    Container --> Application
    Container --> NLPService
    Container --> DocDB
    Container --> VectorDB
```

**Sources:** [src/parlant/sdk.py:2234-2327](), [src/parlant/sdk.py:70-90]()

## Creating Your First Agent

An `Agent` represents a conversational AI entity with a name, description, and behavioral configuration. Agents are created through the `Server.create_agent()` method:

```python
agent = await server.create_agent(
    name="Support Agent",
    description="Handles customer support for an airline",
    max_engine_iterations=3,
    composition_mode=p.CompositionMode.FLUID
)
```

**Agent Configuration Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | `str` | Agent identifier | Required |
| `description` | `str` | Agent purpose | Optional |
| `max_engine_iterations` | `int` | Max re-evaluation cycles | 2 |
| `composition_mode` | `CompositionMode` | Response strategy | FLUID |

The `composition_mode` determines message generation strategy:
- `FLUID`: Free-form LLM generation with revision loop [src/parlant/core/agents.py:94]().
- `STRICT`: Pre-approved template selection only [src/parlant/core/agents.py:94]().

**Sources:** [src/parlant/sdk.py:2349-2366](), [src/parlant/core/agents.py:94-96]()

## Defining Guidelines and Journeys

### Guidelines
Guidelines are condition-action pairs that define agent behavior. When the condition matches the conversation state, the action enters the LLM's context.

```python
guideline = await agent.create_guideline(
    condition="customer asks about flight delays",
    action="check delay status and provide specific flight information"
)
```

**Sources:** [src/parlant/sdk.py:2478-2517](), [README.md:105-109]()

### Journeys (SOPs)
Journeys represent structured Standard Operating Procedures (SOPs). Note that `conditions` were renamed to `triggers` to better reflect their role as activation signals [CHANGELOG.md:18]().

```python
journey = await agent.create_journey(
    title="Greeting the customer",
    triggers=["the customer greets you"],
    description="1. Offer the customer a Pepsi"
)
```

**Sources:** [tests/sdk/test_journeys.py:37-41](), [CHANGELOG.md:18]()

### Guideline Relationships
Guidelines can be prioritized or made dependent on each other. Relationships are resolved by the `RelationalResolver` [src/parlant/core/engines/alpha/relational_resolver.py:15-34]().

```python
await high_priority.prioritize_over(low_priority)
await step_2.depend_on(step_1)
```

**Sources:** [tests/sdk/test_guidelines.py:52](), [tests/sdk/test_guidelines.py:110]()

### Behavioral Configuration Diagram

```mermaid
graph TD
    Agent["Agent<br/>(parlant.core.agents.Agent)"]
    Guideline["Guideline<br/>(parlant.core.guidelines.Guideline)"]
    Journey["Journey<br/>(parlant.core.journeys.Journey)"]
    Relationship["Relationship<br/>(parlant.core.relationships.Relationship)"]
    
    Agent -->|owns| Guideline
    Agent -->|owns| Journey
    Guideline -->|source/target| Relationship
    Journey -->|source/target| Relationship
    
    RelResolver["RelationalResolver<br/>(src/parlant/core/engines/alpha/relational_resolver.py)"]
    RelResolver -->|evaluates| Relationship
```

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [src/parlant/sdk.py:3141-3162]()

## Starting a Conversation

Conversations occur within `Session` objects, which track interaction history between a customer and an agent.

### Creating a Session and Sending Messages

```python
customer = await server.create_customer(name="John Doe")
session = await agent.create_session(customer=customer)

response = await session.send_message(
    message="What's the status of flight AA123?"
)
print(response.text)
```

**Sources:** [src/parlant/sdk.py:2567-2595](), [src/parlant/sdk.py:2741-2789]()

## Complete Example

```python
import parlant.sdk as p

async def main():
    async with p.Server() as server:
        agent = await server.create_agent(name="Assistant")
        
        # Define behavior
        await agent.create_guideline(
            condition="customer greets you",
            action="greet them warmly"
        )
        
        # Create session and converse
        customer = await server.create_customer(name="Alice")
        session = await agent.create_session(customer=customer)
        
        response = await session.send_message("Hello!")
        print(f"Agent: {response.text}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

**Sources:** [README.md:87-119](), [tests/sdk/test_journeys.py:32-41]()

## NLP Provider Configuration

Parlant supports multiple NLP providers through environment variables or SDK configuration:

| Provider | Key Required | SDK Factory |
|----------|--------------|-------------|
| OpenAI | `OPENAI_API_KEY` | `p.NLPServices.openai` |
| Anthropic | `ANTHROPIC_API_KEY` | `p.NLPServices.anthropic` |
| Gemini | `GOOGLE_API_KEY` | `p.NLPServices.gemini` |
| Azure | `AZURE_OPENAI_API_KEY` | `p.NLPServices.azure` |

**Sources:** [src/parlant/sdk.py:312-538](), [pyproject.toml:76-109]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [src/parlant/api/journeys.py](src/parlant/api/journeys.py)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/app_modules/journeys.py](src/parlant/core/app_modules/journeys.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/journeys.py](src/parlant/core/journeys.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_journeys.py](tests/api/test_journeys.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



This page documents the fundamental entities and abstractions in the Parlant system. Understanding these concepts is essential for configuring agents, defining behavior, and integrating tools. For information about how these entities are persisted and migrated, see [Data Storage & Persistence](#4.4). For details on how agents process messages using these concepts, see [Request Flow & Processing Pipeline](#4.1).

## Entity Overview

Parlant's architecture centers on several core entity types that work together to define agent behavior and manage conversations. These entities are defined as dataclasses and TypedDicts in the `parlant.core` package and managed through store interfaces.

### Core Entity Relationships (Code-Level View)

```mermaid
graph TB
    Agent["@dataclass Agent<br/>src/parlant/core/agents.py:74"]
    Guideline["@dataclass Guideline<br/>src/parlant/core/guidelines.py:55"]
    Journey["@dataclass Journey<br/>src/parlant/core/journeys.py:88"]
    JourneyNode["@dataclass JourneyNode<br/>src/parlant/core/journeys.py:60"]
    JourneyEdge["@dataclass JourneyEdge<br/>src/parlant/core/journeys.py:75"]
    Session["@dataclass Session<br/>src/parlant/core/sessions.py:240"]
    Customer["@dataclass Customer<br/>src/parlant/core/customers.py:36"]
    Tool["@dataclass Tool<br/>src/parlant/core/tools.py"]
    ContextVariable["@dataclass ContextVariable<br/>src/parlant/core/context_variables.py"]
    Term["@dataclass Term<br/>src/parlant/core/glossary.py"]
    Tag["@dataclass Tag<br/>src/parlant/core/tags.py:37"]
    Relationship["@dataclass Relationship<br/>src/parlant/core/relationships.py"]
    Event["@dataclass Event<br/>src/parlant/core/sessions.py:113"]
    CannedResponse["@dataclass CannedResponse<br/>src/parlant/core/canned_responses.py"]
    
    Agent -->|"AgentStore.list_agents()"| Guideline
    Agent -->|"JourneyStore.list_journeys()"| Journey
    Agent -->|"ContextVariableStore"| ContextVariable
    Agent -->|"GlossaryStore"| Term
    Agent -->|"SessionStore.list_sessions()"| Session
    Agent -->|"CannedResponseStore"| CannedResponse
    
    Journey -->|"root_id: JourneyNodeId"| JourneyNode
    Journey -->|"triggers: Sequence[GuidelineId]"| Guideline
    JourneyNode -->|"JourneyStore.list_edges()"| JourneyEdge
    JourneyEdge -->|"condition: Optional[str]"| Guideline
    JourneyNode -->|"tools: Sequence[ToolId]"| Tool
    
    Guideline -->|"GuidelineToolAssociationStore"| Tool
    Guideline -->|"RelationshipStore"| Relationship
    
    Session -->|"customer_id: CustomerId"| Customer
    Session -->|"agent_id: AgentId"| Agent
    Session -->|"SessionStore.list_events()"| Event
    
    ContextVariable -->|"tool_id: ToolId"| Tool
    
    Tag -->|"tags: Sequence[TagId]"| Agent
    Tag -->|"tags: Sequence[TagId]"| Guideline
    Tag -->|"tags: Sequence[TagId]"| Journey
    Tag -->|"tags: Sequence[TagId]"| Customer
```

**Sources:** [src/parlant/core/agents.py:74-83](), [src/parlant/core/guidelines.py:55-66](), [src/parlant/core/journeys.py:60-101](), [src/parlant/core/sessions.py:113-125](), [src/parlant/core/sessions.py:240-251](), [src/parlant/core/customers.py:36-42](), [src/parlant/core/tags.py:37-41](), [src/parlant/core/relationships.py]()

### Entity Storage and Access Pattern

```mermaid
graph LR
    AgentStore["ABC AgentStore<br/>src/parlant/core/agents.py:86"]
    GuidelineStore["ABC GuidelineStore<br/>src/parlant/core/guidelines.py:95"]
    JourneyStore["ABC JourneyStore<br/>src/parlant/core/journeys.py:119"]
    SessionStore["ABC SessionStore<br/>src/parlant/core/sessions.py:282"]
    
    AgentDocStore["AgentDocumentStore<br/>src/parlant/core/agents.py:158"]
    GuidelineDocStore["GuidelineDocumentStore<br/>src/parlant/core/guidelines.py:266"]
    JourneyVecStore["JourneyVectorStore<br/>src/parlant/core/journeys.py:565"]
    SessionDocStore["SessionDocumentStore<br/>src/parlant/core/sessions.py:678"]
    
    DocDB["DocumentDatabase<br/>JSONFileDocumentDatabase"]
    VecDB["VectorDatabase<br/>ChromaDatabase"]
    
    AgentStore -->|"implements"| AgentDocStore
    GuidelineStore -->|"implements"| GuidelineDocStore
    JourneyStore -->|"implements"| JourneyVecStore
    SessionStore -->|"implements"| SessionDocStore
    
    AgentDocStore -->|"uses"| DocDB
    GuidelineDocStore -->|"uses"| DocDB
    SessionDocStore -->|"uses"| DocDB
    JourneyVecStore -->|"uses"| DocDB
    JourneyVecStore -->|"uses"| VecDB
```

**Sources:** [src/parlant/core/agents.py:86-137](), [src/parlant/core/guidelines.py:95-188](), [src/parlant/core/journeys.py:119-331](), [src/parlant/core/sessions.py:282-397](), [src/parlant/adapters/db/json_file.py](), [src/parlant/adapters/vector_db/chroma.py]()

## Agents

An `Agent` is the primary entity that orchestrates conversations. Each agent has configuration that controls its behavior and response generation strategy.

### Agent Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `AgentId` | Unique identifier |
| `name` | `str` | Human-readable name |
| `description` | `Optional[str]` | Agent's role and purpose |
| `creation_utc` | `datetime` | Creation timestamp |
| `max_engine_iterations` | `int` | Max preparation cycles per message |
| `composition_mode` | `CompositionMode` | Response generation strategy |
| `tags` | `Sequence[TagId]` | Tag associations |

### Composition Modes

Agents support multiple response generation strategies defined by the `CompositionMode` enum [src/parlant/core/agents.py:48-53]():

- **`FLUID`** - Pure LLM-based generation without templates.
- **`CANNED_FLUID`** - Template selection with LLM-generated field values.
- **`CANNED_COMPOSITED`** - Multiple templates composed into single response.
- **`CANNED_STRICT`** - Template-only responses without LLM generation.

The composition mode can be set at the agent level or overridden per guideline or journey node.

### Agent Store Interface

```mermaid
graph LR
    AgentStore["AgentStore<br/>(Abstract)"]
    AgentDocumentStore["AgentDocumentStore<br/>(Implementation)"]
    DocumentDB["DocumentDatabase"]
    AgentDoc["_AgentDocument<br/>(TypedDict)"]
    Agent["Agent<br/>(dataclass)"]
    
    AgentStore -->|"implemented by"| AgentDocumentStore
    AgentDocumentStore -->|"uses"| DocumentDB
    AgentDocumentStore -->|"serializes to"| AgentDoc
    AgentDocumentStore -->|"deserializes to"| Agent
    
    AgentDoc -->|"stored in"| DocumentDB
```

**Sources:** [src/parlant/core/agents.py:73-124](), [src/parlant/core/agents.py:144-256]()

## Guidelines

A `Guideline` defines a behavioral rule for the agent using a condition-action pattern. Guidelines are the primary mechanism for controlling agent behavior.

### Guideline Structure

```mermaid
graph TB
    Guideline["Guideline"]
    GuidelineContent["GuidelineContent"]
    Condition["condition: str"]
    Action["action: Optional[str]"]
    Description["description: Optional[str]"]
    Metadata["metadata: Mapping"]
    Criticality["criticality: Criticality"]
    
    Guideline -->|"contains"| GuidelineContent
    Guideline -->|"has"| Metadata
    Guideline -->|"has"| Criticality
    
    GuidelineContent -->|"has"| Condition
    GuidelineContent -->|"has"| Action
    GuidelineContent -->|"has"| Description
    
    Criticality -->|"LOW"| LowCrit["Low priority"]
    Criticality -->|"MEDIUM"| MedCrit["Default priority"]
    Criticality -->|"HIGH"| HighCrit["High priority"]
    Criticality -->|"CRITICAL"| CritCrit["Must be followed"]
```

### Guideline Types

Guidelines can be **observational** (condition only) or **actionable** (condition + action):

| Type | Condition | Action | Purpose |
|------|-----------|--------|---------|
| **Observational** | Present | `None` | Track state without taking action |
| **Actionable** | Present | Present | Trigger specific behavior |

**Example Observational Guideline:**
- Condition: "Customer expresses frustration"
- Action: None
- Purpose: Track emotional state for later use.

**Example Actionable Guideline:**
- Condition: "Customer asks for a refund"
- Action: "Check order status and process refund if eligible"
- Purpose: Execute specific workflow.

### Guideline Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `GuidelineId` | Unique identifier |
| `creation_utc` | `datetime` | Creation timestamp |
| `content` | `GuidelineContent` | Condition/action/description |
| `enabled` | `bool` | Whether guideline is active |
| `tags` | `Sequence[TagId]` | Tag associations |
| `metadata` | `Mapping[str, JSONSerializable]` | System-managed properties |
| `criticality` | `Criticality` | Priority level (LOW/MEDIUM/HIGH/CRITICAL) |
| `composition_mode` | `Optional[CompositionMode]` | Override agent's mode |

The `metadata` field stores system-generated properties like `continuous` (whether guideline applies repeatedly) and `customer_dependent_action_data` (whether action depends on customer input).

**Sources:** [src/parlant/core/guidelines.py:47-80](), [src/parlant/core/common.py]() (for Criticality enum)

## Journeys

A `Journey` represents a state machine that guides conversations through structured paths (SOPs). Journeys consist of nodes (states) connected by edges (transitions).

### Journey Architecture

```mermaid
graph TB
    Journey["Journey"]
    JourneyNode["JourneyNode"]
    JourneyEdge["JourneyEdge"]
    Trigger["Trigger<br/>(GuidelineId)"]
    Action["Action<br/>(Optional[str])"]
    Tool["Tool<br/>(ToolId)"]
    
    Journey -->|"has root"| JourneyNode
    Journey -->|"activated by"| Trigger
    JourneyNode -->|"has"| Action
    JourneyNode -->|"associates with"| Tool
    JourneyEdge -->|"connects"| JourneyNode
    JourneyEdge -->|"has optional"| Condition["condition: str"]
    
    JourneyNode -->|"source"| JourneyEdge
    JourneyEdge -->|"target"| JourneyNode
```

### Journey Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `JourneyId` | Unique identifier |
| `creation_utc` | `datetime` | Creation timestamp |
| `description` | `str` | Journey purpose |
| `triggers` | `Sequence[GuidelineId]` | Activation signal guidelines [src/parlant/core/journeys.py:92]() |
| `title` | `str` | Human-readable name |
| `root_id` | `JourneyNodeId` | Starting node |
| `tags` | `Sequence[TagId]` | Tag associations |
| `priority` | `int` | Relational priority weight |

Note: `conditions` were renamed to `triggers` in recent versions to better reflect their role as activation signals [CHANGELOG.md:18-18]().

### Journey Nodes

A `JourneyNode` represents a state in the conversation flow [src/parlant/core/journeys.py:60-68]():

| Property | Type | Description |
|----------|------|-------------|
| `id` | `JourneyNodeId` | Unique identifier |
| `action` | `Optional[str]` | What agent should do in this state |
| `tools` | `Sequence[ToolId]` | Associated tools to call |
| `composition_mode` | `Optional[CompositionMode]` | Override for this node |

### Journey Edges

A `JourneyEdge` represents a transition between nodes [src/parlant/core/journeys.py:75-81]():

| Property | Type | Description |
|----------|------|-------------|
| `source` | `JourneyNodeId` | Source node |
| `target` | `JourneyNodeId` | Target node |
| `condition` | `Optional[str]` | Natural language transition signal |

**Sources:** [src/parlant/core/journeys.py:59-99](), [src/parlant/core/journeys.py:117-298]()

## Sessions

A `Session` represents a conversation between an agent and a customer. Sessions contain a sequence of events that capture the interaction history.

### Session Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `SessionId` | Unique identifier |
| `customer_id` | `CustomerId` | Associated customer |
| `customer_data` | `Mapping[str, str]` | Customer metadata snapshot |

### Events

Events are the atomic units of session history stored sequentially in the session. The `Event` dataclass [src/parlant/core/sessions.py:113-138]():

| Property | Type | Description |
|----------|------|-------------|
| `id` | `EventId` | Unique identifier |
| `offset` | `int` | Sequential position in session (0-indexed) |
| `kind` | `EventKind` | Event type (MESSAGE, STATUS, TOOL, CUSTOM) |
| `source` | `EventSource` | CUSTOMER, AI_AGENT, HUMAN_AGENT, or SYSTEM |
| `data` | `JSONSerializable` | Payload varies by kind |

### Event Types and Data Structures

```mermaid
graph TB
    EventKind["enum EventKind<br/>src/parlant/core/sessions.py:96"]
    EventSource["enum EventSource<br/>src/parlant/core/sessions.py:74"]
    
    EventKind -->|"MESSAGE"| MessageData["TypedDict MessageEventData<br/>message: str<br/>participant: Participant<br/>flagged: bool"]
    EventKind -->|"STATUS"| StatusData["TypedDict StatusEventData<br/>status: SessionStatus<br/>data: JSONSerializable"]
    EventKind -->|"TOOL"| ToolData["TypedDict ToolEventData<br/>tool_calls: list[ToolCall]"]
    
    ToolData -->|"contains"| ToolCall["TypedDict ToolCall<br/>tool_id: str<br/>arguments: Mapping<br/>result: ToolResult"]
```

**Sources:** [src/parlant/core/sessions.py:74-138]()

## Tools

Tools are external functions that agents can invoke during conversations. Tools integrate with various service types.

### Tool Structure

```mermaid
graph TB
    Tool["Tool"]
    ToolId["ToolId"]
    ServiceName["service_name: str"]
    ToolName["tool_name: str"]
    Params["parameters: Sequence"]
    
    Tool -->|"identified by"| ToolId
    ToolId -->|"composite of"| ServiceName
    ToolId -->|"composite of"| ToolName
    
    Tool -->|"has"| Params
    Params -->|"each parameter"| ParamDesc["ToolParameterDescriptor"]
```

### Service Integration

Tools are provided by services registered in the `ServiceRegistry`:
- **PluginServer**: Uses the `@tool` decorator for Python-based logic.
- **OpenAPIClient**: Integrates with external REST APIs.
- **MCPToolServer**: Uses the Model Context Protocol.
- **LocalToolService**: For in-process tool implementations.

**Sources:** [src/parlant/core/services/tools/service_registry.py](), [src/parlant/sdk.py]()

## Context Variables

A `ContextVariable` dynamically updates agent context by calling a tool at specified intervals or based on freshness rules.

| Property | Type | Description |
|----------|------|-------------|
| `tool_id` | `ToolId` | Tool that provides the value |
| `freshness_rules` | `FreshnessRules` | Controls max staleness and update frequency |

**Sources:** [src/parlant/core/context_variables.py]()

## Relationships

Relationships connect entities (Guidelines, Journeys, Tags, Tools) to express behavioral logic like priority and dependency.

### Relationship Types [src/parlant/core/relationships.py]()

| Kind | Meaning |
|------|---------|
| `PRIORITY` | Source takes precedence over target. |
| `DEPENDENCY` | Source requires target to be matched/active. |
| `ENTAILMENT` | Source matching automatically activates target. |
| `DISAMBIGUATION` | Source helps choose between multiple targets. |
| `REEVALUATION` | Source is re-checked after target (usually a tool) finishes. |

The **Relational Resolver** [src/parlant/core/engines/alpha/relational_resolver.py:15-34]() processes these relationships in a loop until a stable set of active guidelines is reached.

**Sources:** [src/parlant/core/relationships.py:47-53](), [src/parlant/core/engines/alpha/relational_resolver.py:112-130]()

## Tags

Tags provide a flexible categorization mechanism. Parlant uses internal tag conventions for system associations [src/parlant/core/tags.py:42-77]():

- `Tag.for_agent_id(agent_id)` -> `"agent:{agent_id}"`
- `Tag.for_journey_id(journey_id)` -> `"journey:{journey_id}"`
- `Tag.for_journey_node_id(node_id)` -> `"journey_node:{node_id}"`

These tags allow relationships to target groups of entities (e.g., a guideline prioritizing over all guidelines in a specific journey).

**Sources:** [src/parlant/core/tags.py:37-77]()

## SDK Abstractions

The SDK provides high-level abstractions over these core entities, accessible through the `Server` class.

### SDK Entity Mapping

| Core Entity | SDK Class | Creation Method |
|-------------|-----------|-----------------|
| Agent | `p.Agent` | `server.create_agent()` |
| Guideline | `p.Guideline` | `agent.create_guideline()` |
| Journey | `p.Journey` | `agent.create_journey()` |
| Customer | `p.Customer` | `server.create_customer()` |

The SDK layer [src/parlant/sdk.py]() wraps the internal `Application` facade, providing a developer-friendly interface for declarative behavior specification.

**Sources:** [src/parlant/sdk.py:88-150](), [src/parlant/core/application.py]()

---

# Page: System Architecture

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

# Page: Request Flow & Processing Pipeline

# Request Flow & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/emission/event_buffer.py](src/parlant/core/emission/event_buffer.py)
- [src/parlant/core/emission/event_publisher.py](src/parlant/core/emission/event_publisher.py)
- [src/parlant/core/emissions.py](src/parlant/core/emissions.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/engines/alpha/engine_context.py](src/parlant/core/engines/alpha/engine_context.py)
- [src/parlant/core/engines/alpha/hooks.py](src/parlant/core/engines/alpha/hooks.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [src/parlant/core/tracer.py](src/parlant/core/tracer.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page describes the complete flow of requests through Parlant's system, from the initial client HTTP request through middleware processing, API routing, application modules, and engine execution. For details about the AlphaEngine's internal processing loop (guideline matching, tool calling, message generation), see [AlphaEngine Processing Loop](#4.2). For information about data storage and persistence mechanisms, see [Data Storage & Persistence](#4.4).

## Overview

Parlant processes requests through a layered architecture where each layer has distinct responsibilities:

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| **Client Layer** | CLI, Web UI, Python SDK | Request initiation |
| **API Gateway** | FastAPI application, middleware stack | HTTP handling, security, tracing |
| **Routing** | APIRouter instances | Endpoint definition and validation |
| **Application** | `Application` facade, domain modules | Business logic coordination |
| **Engine** | `AlphaEngine` | AI processing and response generation |
| **Persistence** | Stores, databases | Data storage and retrieval |

The system supports three types of client entry points that converge on the same processing pipeline: direct HTTP API calls, SDK method invocations, and CLI commands.

## High-Level Request Flow

**Request Flow: Client to Response**

```mermaid
graph TB
    Client["Client<br/>(HTTP/SDK/CLI)"]
    FastAPI["FastAPI App<br/>create_api_app()"]
    
    subgraph "Middleware Stack"
        CORS["CORS Middleware"]
        ContextVars["ContextVar Propagation"]
        Cancellation["Cancellation Handler"]
        Tracing["Tracer.span()<br/>add_trace_id()"]
        Auth["AuthorizationPolicy<br/>.authorize()"]
        RateLimit["RateLimiter<br/>.check_rate_limit()"]
        Metrics["Meter<br/>.measure()"]
    end
    
    Router["APIRouter<br/>(agents, sessions, etc.)"]
    AppFacade["Application"]
    
    subgraph "Domain Modules"
        SessionMod["SessionModule"]
        GuidelineMod["GuidelineModule"]
        AgentMod["AgentModule"]
    end
    
    Engine["AlphaEngine<br/>.process()"]
    Response["HTTP Response"]
    
    Client -->|"HTTP POST/GET/etc"| FastAPI
    FastAPI --> CORS
    CORS --> ContextVars
    ContextVars --> Cancellation
    Cancellation --> Tracing
    Tracing --> Auth
    Auth --> RateLimit
    RateLimit --> Metrics
    Metrics --> Router
    
    Router -->|"app.sessions.create()"| AppFacade
    AppFacade --> SessionMod
    AppFacade --> GuidelineMod
    AppFacade --> AgentMod
    
    SessionMod -->|"_trigger_engine()"| Engine
    Engine -->|"events"| SessionMod
    SessionMod --> Response
    Response --> Client
```

Sources: [src/parlant/api/app.py:108-200](), [src/parlant/bin/server.py:549-661]()

## API Gateway Layer

### Server Initialization

The server starts by initializing a dependency injection container that holds all system components. The `initialize_container` function in `server.py` registers core components like `AlphaEngine`, `NLPService`, and various stores.

```mermaid
graph TB
    Main["main()<br/>server.py"]
    SetupContainer["setup_container()"]
    InitContainer["initialize_container()"]
    CreateApp["create_api_app()"]
    
    subgraph "Container Configuration"
        Tracer["Tracer (Local/OpenTelemetry)"]
        Logger["Logger (File/WebSocket)"]
        Meter["Meter (Local/OpenTelemetry)"]
        NLP["NLPService (OpenAI/Anthropic/etc)"]
        Stores["12+ Domain Stores"]
        Engine["AlphaEngine"]
        Application["Application"]
    end
    
    Main --> SetupContainer
    SetupContainer --> Tracer
    SetupContainer --> Logger
    SetupContainer --> Meter
    
    SetupContainer --> InitContainer
    InitContainer --> NLP
    InitContainer --> Stores
    InitContainer --> Engine
    InitContainer --> Application
    
    InitContainer --> CreateApp
    CreateApp --> FastAPIApp["FastAPI Instance"]
```

The container setup uses the Singleton pattern for most services and supports dependency injection throughout the application.

Sources: [src/parlant/bin/server.py:549-663](), [src/parlant/bin/server.py:666-863]()

### FastAPI Application Creation

The `create_api_app()` function constructs the FastAPI application with middleware and routing:

```mermaid
graph LR
    CreateApp["create_api_app(container)"]
    
    subgraph "Setup Phase"
        ExtractDeps["Extract dependencies:<br/>Logger, Tracer, Meter,<br/>AuthorizationPolicy,<br/>Application"]
        ConfigApp["FastAPI(title, version)<br/>.configure_app()"]
    end
    
    subgraph "Middleware Registration"
        M1["@app.middleware(http)<br/>propagate_contextvars"]
        M2["@app.middleware(http)<br/>handle_cancellation"]
        M3["@app.middleware(http)<br/>add_trace_id"]
    end
    
    subgraph "Exception Handlers"
        H1["@app.exception_handler<br/>RateLimitExceededException"]
        H2["@app.exception_handler<br/>AuthorizationException"]
        H3["@app.exception_handler<br/>ItemNotFoundError"]
        H4["@app.exception_handler<br/>Exception"]
    end
    
    subgraph "Router Mounting"
        R1["app.include_router<br/>agents.create_router()"]
        R2["app.include_router<br/>sessions.create_router()"]
        R3["app.include_router<br/>guidelines.create_router()"]
        RMore["... 8 more routers"]
    end
    
    CreateApp --> ExtractDeps
    ExtractDeps --> ConfigApp
    ConfigApp --> M1
    M1 --> M2
    M2 --> M3
    M3 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> RMore
    RMore --> AppWrapper["AppWrapper(app)"]
```

Sources: [src/parlant/api/app.py:108-365]()

### Middleware Stack Processing

Each HTTP request passes through the middleware stack in order:

**Middleware Execution Order**

| Order | Middleware | File:Lines | Purpose |
|-------|-----------|------------|---------|
| 1 | CORS | [src/parlant/api/authorization.py:177-187]() | Cross-origin request handling (dev only) |
| 2 | ContextVar Propagation | [src/parlant/api/app.py:136-143]() | Propagate context variables into request task |
| 3 | Cancellation Handler | [src/parlant/api/app.py:145-153]() | Gracefully handle `asyncio.CancelledError` |
| 4 | Trace ID Assignment | [src/parlant/api/app.py:155-200]() | Create trace spans with OpenTelemetry |
| 5 | Authorization | [src/parlant/api/app.py:165-177]() | Check permissions via `AuthorizationPolicy` |
| 6 | Rate Limiting | [src/parlant/api/authorization.py:168-169]() | Enforce rate limits per operation |
| 7 | Metrics Collection | [src/parlant/api/app.py:194-199]() | Record request duration histograms |

Sources: [src/parlant/api/app.py:131-200](), [src/parlant/api/authorization.py:154-169]()

### Authorization & Rate Limiting

The authorization system uses policy objects that implement different strategies for development and production:

```mermaid
graph TB
    AuthPolicy["AuthorizationPolicy<br/>(abstract)"]
    DevPolicy["DevelopmentAuthorizationPolicy"]
    ProdPolicy["ProductionAuthorizationPolicy"]
    
    AuthPolicy -.implements.-> DevPolicy
    AuthPolicy -.implements.-> ProdPolicy
    
    subgraph "Authorization Flow"
        Authorize["authorize(request, operation)"]
        CheckPerm["check_permission()"]
        CheckRate["check_rate_limit()"]
        
        Authorize --> CheckPerm
        Authorize --> CheckRate
    end
    
    subgraph "Rate Limiter Types"
        MovingWindow["MovingWindowRateLimiter"]
        FixedWindow["FixedWindowRateLimiter"]
        SlidingWindow["SlidingWindowCounterRateLimiter"]
    end
    
    CheckRate --> MovingWindow
    CheckRate --> FixedWindow
    CheckRate --> SlidingWindow
    
    subgraph "Operations (Enum)"
        OpCreate["Operation.CREATE_GUEST_SESSION"]
        OpRead["Operation.READ_SESSION"]
        OpUpdate["Operation.UPDATE_SESSION"]
        OpMore["... 50+ operations"]
    end
    
    Authorize --> OpCreate
    Authorize --> OpRead
    Authorize --> OpUpdate
```

**Authorization Policy Implementations**

| Policy | Permission Check | Rate Limit | Use Case |
|--------|-----------------|------------|----------|
| `DevelopmentAuthorizationPolicy` | Always allows | No limits | Local development |
| `ProductionAuthorizationPolicy` | Token/API key required | Per-operation limits | Production deployment |

Sources: [src/parlant/api/authorization.py:154-203](), [src/parlant/bin/server.py:649-657]()

## Routing Layer

### Router Registration

FastAPI routers are created per domain and registered with the main application in `create_api_app`.

**Router to Module Mapping**

```mermaid
graph LR
    FastAPIApp["FastAPI App"]
    
    subgraph "API Routers"
        AgentRouter["agents.create_router()"]
        SessionRouter["sessions.create_router()"]
        GuidelineRouter["guidelines.create_router()"]
        JourneyRouter["journeys.create_router()"]
        ServiceRouter["services.create_router()"]
    end
    
    subgraph "Application Modules"
        AgentMod["app.agents<br/>AgentModule"]
        SessionMod["app.sessions<br/>SessionModule"]
        GuidelineMod["app.guidelines<br/>GuidelineModule"]
        JourneyMod["app.journeys<br/>JourneyModule"]
        ServiceMod["app.services<br/>ServiceModule"]
    end
    
    FastAPIApp --> AgentRouter
    FastAPIApp --> SessionRouter
    FastAPIApp --> GuidelineRouter
    FastAPIApp --> JourneyRouter
    FastAPIApp --> ServiceRouter
    
    AgentRouter -.calls.-> AgentMod
    SessionRouter -.calls.-> SessionMod
    GuidelineRouter -.calls.-> GuidelineMod
    JourneyRouter -.calls.-> JourneyMod
    ServiceRouter -.calls.-> ServiceMod
```

Sources: [src/parlant/api/app.py:34-48](), [src/parlant/api/app.py:251-365]()

### Endpoint Definition Pattern

Routers follow a consistent pattern using dependency injection and DTO validation. For instance, creating a session event:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Endpoint as "POST /sessions/{id}/events"
    participant SessionModule
    participant Engine
    participant DB as "SessionStore"

    Client->>FastAPI: POST /sessions/sess_123/events
    FastAPI->>Endpoint: Route to handler
    
    Endpoint->>SessionModule: create_event(session_id, params)
    
    SessionModule->>DB: create_event(source, kind, data)
    DB->>SessionModule: Event instance
    
    alt trigger_processing == True
        SessionModule->>Engine: process(context)
    end
    
    SessionModule->>Endpoint: Created event
    Endpoint->>Client: 201 Created
```

Sources: [src/parlant/api/sessions.py:701-806](), [src/parlant/core/app_modules/sessions.py:235-312]()

## Application Layer

### Application Facade Pattern

The `Application` class serves as a facade that exposes domain modules:

```mermaid
graph TB
    Application["Application"]
    
    subgraph "Domain Modules (Properties)"
        agents["agents: AgentModule"]
        sessions["sessions: SessionModule"]
        guidelines["guidelines: GuidelineModule"]
        relationships["relationships: RelationshipModule"]
        journeys["journeys: JourneyModule"]
        services["services: ServiceModule"]
        tags["tags: TagModule"]
        customers["customers: CustomerModule"]
        variables["variables: ContextVariableModule"]
        glossary["glossary: GlossaryModule"]
        evaluations["evaluations: EvaluationModule"]
        capabilities["capabilities: CapabilityModule"]
        canned_responses["canned_responses: CannedResponseModule"]
    end
    
    Application --> agents
    Application --> sessions
    Application --> guidelines
    Application --> relationships
    Application --> journeys
    Application --> services
    Application --> tags
    Application --> customers
    Application --> variables
    Application --> glossary
    Application --> evaluations
    Application --> capabilities
    Application --> canned_responses
```

Sources: [src/parlant/core/application.py:30-60]()

### Module Structure

Domain modules like `SessionModule` coordinate logic between stores and the engine.

**SessionModule Key Methods**

| Method | Purpose | Triggers Engine |
|--------|---------|----------------|
| `create()` | Create new session | Optional greeting |
| `add_event()` | Add event to session | Yes (if `trigger_processing=True`) |
| `utter()` | Force agent utterance | Yes (via `Engine.utter()`) |
| `read()` | Read session | No |
| `list()` | List sessions | No |

Sources: [src/parlant/core/app_modules/sessions.py:103-312]()

## Request Processing Flow: Complete Example

**End-to-End: POST Customer Message**

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Middleware"
    participant Router as "SessionRouter"
    participant SessionMod as "SessionModule"
    participant Store as "SessionStore"
    participant Engine as "AlphaEngine"

    Client->>FastAPI: POST /sessions/sess_123/events
    FastAPI->>Router: Validated Request
    Router->>SessionMod: add_event()
    SessionMod->>Store: create_event()
    
    SessionMod->>Engine: process(context)
    Engine->>Engine: _load_context()
    Engine->>Engine: _do_process()
    
    Note over Engine: AlphaEngine Processing Loop
    
    Engine->>SessionMod: emit_message_event()
    SessionMod->>Router: Event
    Router->>Client: 201 Created
```

Sources: [src/parlant/api/sessions.py:701-806](), [src/parlant/core/app_modules/sessions.py:235-312](), [src/parlant/core/engines/alpha/engine.py:190-213]()

## Background Task Processing

Session event processing happens asynchronously via `BackgroundTaskService`.

**Background Task Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> EventCreated
    EventCreated --> Queued: _trigger_engine()
    Queued --> Running: BackgroundTaskService.start()
    Running --> Processing: AlphaEngine.process()
    Processing --> Complete: emit_ready_event()
    Complete --> [*]
```

Sources: [src/parlant/core/app_modules/sessions.py:311-331](), [src/parlant/core/engines/alpha/engine.py:190-213]()

## Error Handling

Errors are handled at multiple layers with specific exception handlers in `create_api_app`.

**Exception Handler Chain**

| Exception Type | Status Code | Handler Location |
|---------------|-------------|------------------|
| `RateLimitExceededException` | 429 | [src/parlant/api/app.py:202-211]() |
| `AuthorizationException` | 403 | [src/parlant/api/app.py:213-222]() |
| `ItemNotFoundError` | 404 | [src/parlant/api/app.py:224-233]() |
| `Exception` (general) | 500 | [src/parlant/api/app.py:235-243]() |

Sources: [src/parlant/api/app.py:202-243]()

## Observability & Instrumentation

Requests are instrumented using the `Tracer` and `Meter` injected from the container.

**Instrumentation Points**

```mermaid
graph LR
    Request["HTTP Request"]
    subgraph "Tracer"
        RootSpan["Span: http.request"]
        EngineSpan["Span: process"]
    end
    subgraph "Meter"
        HTTPDuration["Histogram: httpreq"]
        EngineDuration["Histogram: eng.process"]
    end
    Request --> RootSpan
    RootSpan --> HTTPDuration
    RootSpan --> EngineSpan
    EngineSpan --> EngineDuration
```

Sources: [src/parlant/api/app.py:185-200](), [src/parlant/core/engines/alpha/engine.py:180-187]()

## Session Event Streaming

Clients can subscribe to real-time event streams using Server-Sent Events (SSE).

**SSE Event Streaming Architecture**

```mermaid
sequenceDiagram
    participant Client
    participant SSEEndpoint as "GET /sessions/{id}/events?sse=true"
    participant SessionListener
    participant Store as "SessionStore"

    Client->>SSEEndpoint: Open SSE
    SSEEndpoint->>Store: list_events()
    SSEEndpoint->>Client: Historical events
    
    loop While connected
        SessionListener->>SSEEndpoint: wait_for_more_events()
        Store->>SSEEndpoint: New events
        SSEEndpoint->>Client: Stream new events
    end
```

Sources: [src/parlant/api/sessions.py:1026-1150](), [src/parlant/core/app_modules/sessions.py:136-152]()

---

# Page: AlphaEngine Processing Loop

# AlphaEngine Processing Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/emission/event_buffer.py](src/parlant/core/emission/event_buffer.py)
- [src/parlant/core/emission/event_publisher.py](src/parlant/core/emission/event_publisher.py)
- [src/parlant/core/emissions.py](src/parlant/core/emissions.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/engines/alpha/engine_context.py](src/parlant/core/engines/alpha/engine_context.py)
- [src/parlant/core/engines/alpha/hooks.py](src/parlant/core/engines/alpha/hooks.py)
- [src/parlant/core/engines/alpha/optimization_policy.py](src/parlant/core/engines/alpha/optimization_policy.py)
- [src/parlant/core/tracer.py](src/parlant/core/tracer.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document provides a deep dive into the `AlphaEngine`'s internal processing mechanisms, including its preparation iteration loop, guideline matching, tool execution, and response generation phases. The AlphaEngine is Parlant's primary processing engine that orchestrates all AI-driven agent behaviors.

For information about the overall request flow from API to engine, see [Request Flow & Processing Pipeline](#4.1). For details on guideline matching strategies and batch types, see [Guideline Matching & Filtering](#7.4). For tool calling implementation details, see [Tool Calling System](#6.1).

## Overview

The `AlphaEngine` class ([src/parlant/core/engines/alpha/engine.py:142-1487]()) is the core processing engine that handles all agent interactions. It implements the `Engine` interface and coordinates multiple subsystems:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `GuidelineMatcher` | Matches guidelines to conversation context | `match_guidelines()` |
| `RelationalResolver` | Resolves guideline relationships | `resolve()` |
| `ToolEventGenerator` | Generates and executes tool calls | `generate_events()` |
| `MessageGenerator` | Generates fluid LLM-based responses | `generate_response()` |
| `CannedResponseGenerator` | Generates strict template responses | `generate_response()` |
| `EngineHooks` | Provides extension points | `call_on_*` methods |

**Processing Flow Diagram**

```mermaid
graph TB
    Entry["AlphaEngine.process(context, event_emitter)"]
    LoadCtx["AlphaEngine._load_context()"]
    DoProcess["AlphaEngine._do_process()"]
    Acknowledge["AlphaEngine._emit_acknowledgement_event()"]
    PrepLoop["Preparation Loop<br/>AlphaEngine._run_preparation_iteration()"]
    CheckReady{prepared_to_respond?}
    GenMessages["AlphaEngine._generate_messages()"]
    Ready["AlphaEngine._emit_ready_event()"]
    
    Entry --> LoadCtx
    LoadCtx --> DoProcess
    DoProcess --> Acknowledge
    Acknowledge --> PrepLoop
    PrepLoop --> CheckReady
    CheckReady -->|No| PrepLoop
    CheckReady -->|Yes| GenMessages
    GenMessages --> Ready
    
    PrepLoop -.->|Iteration 1| InitPrep["AlphaEngine._run_initial_preparation_iteration()"]
    PrepLoop -.->|Iteration 2+| AddlPrep["AlphaEngine._run_additional_preparation_iteration()"]
```

Sources: [src/parlant/core/engines/alpha/engine.py:190-376]()

## Context Loading

Before processing begins, the engine loads all relevant context from storage into an `EngineContext` object.

**Context Loading Architecture**

```mermaid
graph LR
    LoadContext["AlphaEngine._load_context()"]
    
    subgraph "EntityQueries (Code Entity Space)"
        ReadAgent["EntityQueries.read_agent(agent_id)"]
        ReadSession["EntityQueries.read_session(session_id)"]
        ReadCustomer["EntityQueries.read_customer(customer_id)"]
        LoadEvents["AlphaEngine._load_interaction_state()"]
    end
    
    subgraph "EngineContext (Data Object)"
        Agent["agent: Agent"]
        Session["session: Session"]
        Customer["customer: Customer"]
        Interaction["interaction: Interaction"]
        State["state: ResponseState"]
    end
    
    LoadContext --> ReadAgent
    LoadContext --> ReadSession
    LoadContext --> ReadCustomer
    LoadContext --> LoadEvents
    
    ReadAgent --> Agent
    ReadSession --> Session
    ReadCustomer --> Customer
    LoadEvents --> Interaction
    
    Agent --> State
    Session --> State
```

Sources: [src/parlant/core/engines/alpha/engine.py:408-458](), [src/parlant/core/engines/alpha/engine_context.py:174-206]()

The `EngineContext` ([src/parlant/core/engines/alpha/engine_context.py:174-206]()) contains:

- **Agent, Session, Customer entities** - Core domain objects
- **Interaction history** - All events in the session
- **ResponseState** - Accumulated state during processing ([src/parlant/core/engines/alpha/engine_context.py:138-172]()):
  - `context_variables` - Dynamic context values
  - `glossary_terms` - Relevant domain terms
  - `capabilities` - Agent capabilities
  - `iterations` - State from each preparation iteration
  - `ordinary_guideline_matches` - Matched guidelines without tools
  - `tool_enabled_guideline_matches` - Matched guidelines with tools
  - `journeys` - Active journey state machines
  - `tool_events` - Staged tool execution events
  - `tool_insights` - Missing/invalid tool data
  - `message_events` - Staged message events

## Main Processing Flow

The `_do_process()` method ([src/parlant/core/engines/alpha/engine.py:261-376]()) orchestrates the complete processing sequence:

**Processing Phases**

```mermaid
sequenceDiagram
    participant Engine as AlphaEngine
    participant Hooks as EngineHooks
    participant State as ResponseState
    participant Emitter as EventEmitter
    
    Engine->>Hooks: call_on_acknowledging()
    Hooks-->>Engine: EngineHookResult.CALL_NEXT
    Engine->>Emitter: emit_status_event(status="acknowledged")
    Engine->>Hooks: call_on_acknowledged()
    
    Engine->>Hooks: call_on_preparing()
    Engine->>Engine: _initialize_response_state()
    
    loop Until prepared_to_respond
        Engine->>Hooks: call_on_preparation_iteration_start()
        Engine->>Engine: _run_preparation_iteration()
        Engine->>State: Update iterations[]
        Engine->>Engine: _update_session_mode()
        Engine->>Hooks: call_on_preparation_iteration_end()
    end
    
    Engine->>Engine: _filter_problematic_tool_parameters()
    
    Engine->>Hooks: call_on_generating_messages()
    Engine->>Hooks: call guideline on_match handlers
    Engine->>Hooks: call journey on_match handlers
    Engine->>Engine: _generate_messages()
    Engine->>Emitter: emit_status_event(status="ready")
    Engine->>Hooks: call_on_messages_emitted()
    Engine->>Hooks: call guideline on_message handlers
    Engine->>Hooks: call journey on_message handlers
```

Sources: [src/parlant/core/engines/alpha/engine.py:261-376](), [src/parlant/core/engines/alpha/hooks.py:51-110]()

### Acknowledgement Phase

The engine first emits an acknowledgement event to signal that processing has begun:

```python
await self._emit_acknowledgement_event(context)
```

This creates a `STATUS` event with `status: "acknowledged"` via the `EventEmitter` ([src/parlant/core/engines/alpha/engine.py:854-861]()).

### Initialization Phase

The `_initialize_response_state()` method ([src/parlant/core/engines/alpha/engine.py:460-476]()) loads:

1. **Context variables** - Via `_load_context_variables()`, retrieving values for the session's customer ([src/parlant/core/engines/alpha/engine.py:1289-1323]())
2. **Glossary terms** - Via `_load_glossary_terms()`, using semantic search based on interaction history ([src/parlant/core/engines/alpha/engine.py:1325-1358]())
3. **Capabilities** - Via `_load_capabilities()`, finding relevant agent capabilities ([src/parlant/core/engines/alpha/engine.py:1360-1375]())

## Preparation Iterations

The preparation loop is the engine's core information-gathering mechanism. It runs iteratively until the agent has sufficient information to respond.

**Iteration Decision Logic**

```mermaid
graph TB
    Start["Start Iteration Loop"]
    CheckPrepared{prepared_to_respond?}
    CheckMaxIter{iterations ≥ max_engine_iterations?}
    RunIteration["AlphaEngine._run_preparation_iteration()"]
    MatchGuidelines["AlphaEngine._load_matched_guidelines_and_journeys()"]
    CallTools["AlphaEngine._call_tools()"]
    CheckNewInfo{New information from tools?}
    SetPrepared["prepared_to_respond = true"]
    UpdateMode["AlphaEngine._update_session_mode()"]
    
    Start --> CheckPrepared
    CheckPrepared -->|Yes| Exit["Exit Loop"]
    CheckPrepared -->|No| CheckMaxIter
    CheckMaxIter -->|Yes| SetPrepared
    CheckMaxIter -->|No| RunIteration
    RunIteration --> MatchGuidelines
    MatchGuidelines --> CallTools
    CallTools --> CheckNewInfo
    CheckNewInfo -->|Yes| UpdateMode
    CheckNewInfo -->|No| SetPrepared
    UpdateMode --> Start
    SetPrepared --> Exit
```

Sources: [src/parlant/core/engines/alpha/engine.py:280-303](), [src/parlant/core/engines/alpha/engine.py:477-514]()

### First Iteration

The `_run_initial_preparation_iteration()` method ([src/parlant/core/engines/alpha/engine.py:534-643]()) handles the first pass:

**Initial Iteration Flow**

```mermaid
graph TB
    Start["AlphaEngine._run_initial_preparation_iteration()"]
    Preamble["Await preamble_task"]
    Capture["ToolEventGenerator.create_preexecution_state()"]
    LoadMatches["AlphaEngine._load_matched_guidelines_and_journeys()"]
    UpdateGlossary["AlphaEngine._reload_glossary_terms()"]
    Distinguish["AlphaEngine._find_tool_enabled_guideline_matches()"]
    CallTools["AlphaEngine._call_tools()"]
    UpdateGlossary2["AlphaEngine._reload_glossary_terms()"]
    Return["Return IterationState"]
    
    Start --> Capture
    Capture --> LoadMatches
    LoadMatches --> Preamble
    Preamble -->|Bail?| Return
    Preamble -->|Continue| UpdateGlossary
    UpdateGlossary --> Distinguish
    Distinguish --> CallTools
    CallTools --> UpdateGlossary2
    UpdateGlossary2 --> Return
```

Sources: [src/parlant/core/engines/alpha/engine.py:534-643](), [src/parlant/core/engines/alpha/tool_event_generator.py:115-132]()

Key steps:

1. **Tool Preexecution State** - Capture the current state before matching via `ToolEventGenerator.create_preexecution_state()` ([src/parlant/core/engines/alpha/engine.py:563]())
2. **Guideline Matching** - Match relevant guidelines and journeys ([src/parlant/core/engines/alpha/engine.py:568-571]())
3. **Preamble Handling** - Optionally generate a preamble message via `_generate_preamble()` ([src/parlant/core/engines/alpha/engine.py:578-589]())
4. **Glossary Reloading** - Update terms based on matched guidelines ([src/parlant/core/engines/alpha/engine.py:593]())
5. **Tool/Ordinary Distinction** - Separate tool-enabled from ordinary guidelines ([src/parlant/core/engines/alpha/engine.py:597-607]())
6. **Tool Calling** - Infer and execute tool calls ([src/parlant/core/engines/alpha/engine.py:611-621]())
7. **Glossary Reloading Again** - Update terms based on tool results ([src/parlant/core/engines/alpha/engine.py:628]())

### Additional Iterations

Subsequent iterations use `_run_additional_preparation_iteration()` ([src/parlant/core/engines/alpha/engine.py:645-733]()), which:

1. Matches additional guidelines based on new information from tools
2. Distinguishes tool-enabled vs ordinary matches among newly matched guidelines only
3. Executes any new tool calls
4. Accumulates tool insights across iterations ([src/parlant/core/engines/alpha/engine.py:700-710]())

The key difference is that additional iterations only consider **newly matched guidelines** rather than re-evaluating all guidelines.

### Preparation Completion Criteria

The engine considers itself prepared when ([src/parlant/core/engines/alpha/engine.py:516-532]()):

1. **No new tools executed** - `result.state.executed_tools` is empty
2. **No journey nodes with tools matched** - No journey nodes requiring tool execution are active

Alternatively, preparation ends when `max_engine_iterations` is reached ([src/parlant/core/engines/alpha/engine.py:508-512]()).

## Guideline Matching Phase

Guideline matching happens within each preparation iteration via `_load_matched_guidelines_and_journeys()` ([src/parlant/core/engines/alpha/engine.py:1177-1287]()).

**Guideline Loading and Matching**

```mermaid
graph TB
    Start["AlphaEngine._load_matched_guidelines_and_journeys()"]
    
    subgraph "Load Candidates (EntityQueries)"
        FindJourneys["EntityQueries.find_journeys()"]
        SortJourneys["AlphaEngine._sort_journeys_by_contextual_relevance()"]
        FindGuidelines["EntityQueries.find_guidelines()"]
    end
    
    subgraph "Matching Process"
        BuildContext["Build GuidelineMatchingContext"]
        CallMatcher["GuidelineMatcher.match_guidelines()"]
        Resolve["RelationalResolver.resolve()"]
    end
    
    subgraph "Result"
        Result["_GuidelineAndJourneyMatchingResult"]
    end
    
    Start --> FindJourneys
    FindJourneys --> SortJourneys
    SortJourneys --> FindGuidelines
    FindGuidelines --> BuildContext
    BuildContext --> CallMatcher
    CallMatcher --> Resolve
    Resolve --> Result
```

Sources: [src/parlant/core/engines/alpha/engine.py:1177-1287](), [src/parlant/core/engines/alpha/relational_resolver.py:38-40]()

The matching process:

1. **Find Journeys** - Query all journeys relevant to the agent ([src/parlant/core/engines/alpha/engine.py:1203-1215]())
2. **Sort by Relevance** - Order journeys by semantic similarity to conversation ([src/parlant/core/engines/alpha/engine.py:1216-1219]())
3. **Find Guidelines** - Query guidelines for agent, journeys, and tags ([src/parlant/core/engines/alpha/engine.py:1222-1234]())
4. **Build Matching Context** - Create `GuidelineMatchingContext` with all relevant data ([src/parlant/core/engines/alpha/engine.py:1242-1260]())
5. **Match Guidelines** - Use `GuidelineMatcher.match_guidelines()` to evaluate each guideline ([src/parlant/core/engines/alpha/engine.py:1264]())
6. **Resolve Relationships** - Use `RelationalResolver.resolve()` to apply relationship logic ([src/parlant/core/engines/alpha/engine.py:1270-1274]())

The result includes:
- `matches_guidelines` - All guidelines matched by the matcher
- `resolved_guidelines` - Guidelines after relationship resolution (entailment, priority, etc.)
- `journeys` - Active journeys

## Tool Execution Phase

Tool execution happens via `_call_tools()` ([src/parlant/core/engines/alpha/engine.py:1449-1485]()), which delegates to the `ToolEventGenerator`.

**Tool Calling Architecture**

```mermaid
graph TB
    CallTools["AlphaEngine._call_tools()"]
    CheckTools{tool_enabled_guideline_matches not empty?}
    CreateState["ToolEventGenerator.create_preexecution_state()"]
    GenerateEvents["ToolEventGenerator.generate_events()"]
    
    subgraph "ToolEventGenerator (Application Logic)"
        InferCalls["ToolCaller.infer_tool_calls()"]
        ExecuteCalls["ToolCaller.execute_tool_calls()"]
        EmitEvents["EventEmitter.emit_tool_event()"]
    end
    
    subgraph "ToolCaller (Core Logic)"
        Batch["ToolCallBatcher.create_batches()"]
        GenerateSchema["SchematicGenerator.generate()"]
        Execute["ServiceRegistry.call_tool()"]
    end
    
    CallTools --> CheckTools
    CheckTools -->|No| Skip["Return None"]
    CheckTools -->|Yes| CreateState
    CreateState --> GenerateEvents
    GenerateEvents --> InferCalls
    InferCalls --> Batch
    Batch --> GenerateSchema
    GenerateSchema --> ExecuteCalls
    ExecuteCalls --> Execute
    Execute --> EmitEvents
    EmitEvents --> Return["Return ToolEventGenerationResult"]
```

Sources: [src/parlant/core/engines/alpha/engine.py:1449-1485](), [src/parlant/core/engines/alpha/tool_event_generator.py:134-211]()

### Tool Call Inference

The `ToolCaller.infer_tool_calls()` method:

1. **Batches Tools** - Groups tools by overlap characteristics (e.g., `OverlappingToolsBatchSchema`) ([src/parlant/bin/server.py:130-132]())
2. **Generates Schemas** - For each batch, generates LLM-structured output specifying which tools to call
3. **Evaluates Arguments** - Validates required parameters, enum values, and type constraints
4. **Tracks Insights** - Records `ToolInsights` (missing/invalid data) for later messaging ([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:54-60]())

### Tool Call Execution

The `ToolCaller.execute_tool_calls()` method:

1. **Resolves Services** - Looks up tool services via the `ServiceRegistry`
2. **Builds Context** - Creates `ToolContext` with agent, session, and customer IDs ([src/parlant/core/engines/alpha/engine_context.py:44]())
3. **Calls Tools** - Invokes each tool with validated arguments
4. **Handles Results** - Processes `ToolResult` outputs, including control directives ([src/parlant/core/engines/alpha/engine_context.py:44]())

If a tool result includes a mode change, the engine updates session mode via `_update_session_mode()` ([src/parlant/core/engines/alpha/engine.py:735-761]()).

## Response Generation Phase

Once prepared, the engine generates messages via `_generate_messages()` ([src/parlant/core/engines/alpha/engine.py:816-843]()).

**Message Generation Delegation**

```mermaid
graph LR
    GenMessages["AlphaEngine._generate_messages()"]
    GetComposer["AlphaEngine._get_message_composer()"]
    CheckMode{agent.composition_mode}
    
    subgraph "Fluid Mode (MessageGenerator)"
        FluidGen["MessageGenerator.generate_response()"]
        BuildPrompt["PromptBuilder._build_prompt()"]
        LLMGen["SchematicGenerator.generate(MessageSchema)"]
        EmitMessage["EventEmitter.emit_message_event()"]
    end
    
    subgraph "Canned Mode (CannedResponseGenerator)"
        CannedGen["CannedResponseGenerator.generate_response()"]
        SelectSignal["Select matching signal"]
        SelectResponse["Select canned response"]
        FillFields["CannedResponseFieldExtractor.extract()"]
    end
    
    GenMessages --> GetComposer
    GetComposer --> CheckMode
    CheckMode -->|FLUID| FluidGen
    CheckMode -->|CANNED_*| CannedGen
    FluidGen --> BuildPrompt
    BuildPrompt --> LLMGen
    LLMGen --> EmitMessage
    CannedGen --> SelectSignal
    SelectSignal --> SelectResponse
    SelectResponse --> FillFields
    FillFields --> EmitMessage
```

Sources: [src/parlant/core/engines/alpha/engine.py:816-843](), [src/parlant/core/engines/alpha/engine.py:1410-1426](), [src/parlant/core/engines/alpha/message_generator.py:131-301]()

The `_get_message_composer()` method ([src/parlant/core/engines/alpha/engine.py:1410-1426]()) returns:
- `MessageGenerator` for `CompositionMode.FLUID` ([src/parlant/core/agents.py:31]())
- `CannedResponseGenerator` for `CompositionMode.CANNED_STRICT`, `CANNED_COMPOSITED`, or `CANNED_FLUID`

### Fluid Message Generation

The `MessageGenerator` ([src/parlant/core/engines/alpha/message_generator.py:131-301]()):

1. **Builds Comprehensive Prompt** - Includes agent identity, guidelines, context variables, glossary, tool results, and missing data ([src/parlant/core/engines/alpha/message_generator.py:322-592]())
2. **Invokes LLM** - Via `SchematicGenerator.generate()` with a structured `MessageSchema`
3. **Revision Mechanism** - LLM iteratively revises the message to follow all guidelines ([src/parlant/core/engines/alpha/message_generator.py:415-487]())
4. **Emits Event** - Creates a `MESSAGE` event via the `EventEmitter`

### Canned Response Generation

The `CannedResponseGenerator` ([src/parlant/core/engines/alpha/canned_response_generator.py:133-141]()):

1. **Matches Signals** - Finds canned responses with matching signals
2. **Extracts Fields** - Uses `CannedResponseFieldExtractor` to extract values for template fields ([src/parlant/bin/server.py:135-136]())
3. **Fills Template** - Populates canned response template with extracted values
4. **Emits Event** - Creates a `MESSAGE` event

## State Management

The engine maintains state through the `ResponseState` object ([src/parlant/core/engines/alpha/engine_context.py:138-172]()).

**State Accumulation Through Processing**

| Phase | State Updates |
|-------|---------------|
| **Initialization** | `context_variables`, `glossary_terms`, `capabilities` populated |
| **Iteration 1** | `ordinary_guideline_matches`, `tool_enabled_guideline_matches`, `journeys`, `tool_events`, `tool_insights` populated |
| **Iteration 2+** | Additional matches added, tool insights accumulated, journey paths updated |
| **Response** | `message_events` populated |

The `IterationState` ([src/parlant/core/engines/alpha/engine_context.py:48-55]) records:
- `matched_guidelines` - Guidelines matched in this iteration
- `resolved_guidelines` - Guidelines after relationship resolution
- `tool_insights` - Missing/invalid data discovered
- `executed_tools` - Tool IDs that were called

Journey paths track the current position in each active journey's state machine. After each iteration, `_list_journey_paths()` ([src/parlant/core/engines/alpha/engine.py:1051-1088]()) updates paths based on matched journey node guidelines.

## Error Handling and Cancellation

The engine implements robust error handling and graceful cancellation.

**Error Handling Flow**

```mermaid
graph TB
    Process["AlphaEngine.process()"]
    DoProcess["AlphaEngine._do_process()"]
    TryCatch{Exception?}
    CheckCancel{CancelledError?}
    OnError["EngineHooks.call_on_error()"]
    EmitError["AlphaEngine._emit_error_event()"]
    EmitReady["AlphaEngine._emit_ready_event()"]
    Return["Return false"]
    
    Process --> DoProcess
    DoProcess --> TryCatch
    TryCatch -->|CancelledError| CheckCancel
    TryCatch -->|Exception| OnError
    TryCatch -->|BaseException| Critical["Log critical error<br/>Re-raise"]
    
    CheckCancel --> EmitCancel["AlphaEngine._emit_cancellation_event()"]
    EmitCancel --> EmitReady
    
    OnError -->|Hook allows| EmitError
    EmitError --> EmitReady
    EmitReady --> Return
```

Sources: [src/parlant/core/engines/alpha/engine.py:190-208](), [src/parlant/core/engines/alpha/engine.py:363-375]()

### Cancellation Handling

When `asyncio.CancelledError` is raised (typically due to a new customer message or server shutdown):

1. **Warning Logged** - `"Processing cancelled"` ([src/parlant/core/engines/alpha/engine.py:368]())
2. **Cancellation Event Emitted** - `status: "cancelled"` ([src/parlant/core/engines/alpha/engine.py:369]())
3. **Ready Event Emitted** - `status: "ready"` ([src/parlant/core/engines/alpha/engine.py:370]())
4. **Exception Re-raised** - Allows caller to handle ([src/parlant/core/engines/alpha/engine.py:371]())

### Uncancellable Sections

Critical sections use `async_utils.latched_shield()` ([src/parlant/core/engines/alpha/engine.py:361]()) to prevent cancellation during:

1. **Guideline Handler Execution** - `call_on_guideline_match_handlers()` ([src/parlant/core/engines/alpha/engine.py:322-324]())
2. **Journey Handler Execution** - `call_on_journey_match_handlers()` ([src/parlant/core/engines/alpha/engine.py:327]())
3. **Session Label Updates** - `_update_session_labels()` ([src/parlant/core/engines/alpha/engine.py:330]())
4. **Message Generation** - `_generate_messages()` ([src/parlant/core/engines/alpha/engine.py:335]())
5. **Ready Event Emission** - `_emit_ready_event()` ([src/parlant/core/engines/alpha/engine.py:338]())
6. **Agent State Recording** - `_add_agent_state()` ([src/parlant/core/engines/alpha/engine.py:340-349]())

## Hook System

The engine provides extensive extension points via `EngineHooks` ([src/parlant/core/engines/alpha/hooks.py:51-110]()).

**Hook Invocation Points**

| Hook | Timing | Payload |
|------|--------|---------|
| `on_acknowledging` | Before emitting acknowledgement | None |
| `on_preparing` | Before preparation loop | None |
| `on_preparation_iteration_start` | Before each iteration | None |
| `on_generating_messages` | Before message generation | None |
| `on_draft_generated` | After draft generation | `str` (draft) |
| `on_message_generated` | After final generation | `str` (message) |
| `on_error` | On runtime exception | `Exception` |

Sources: [src/parlant/core/engines/alpha/engine.py:265-272](), [src/parlant/core/engines/alpha/engine.py:301-302](), [src/parlant/core/engines/alpha/hooks.py:51-110]()

Hooks can:
- **Modify behavior** - Return `EngineHookResult.BAIL` to stop processing ([src/parlant/core/engines/alpha/hooks.py:33-41]())
- **Access context** - Read and modify `EngineContext`
- **Execute side effects** - Perform logging, metrics, or external calls

## Performance Optimization

The engine includes several optimization mechanisms:

### Perceived Performance Policy

The `PerceivedPerformancePolicyProvider` ([src/parlant/core/engines/alpha/perceived_performance_policy.py]()) controls the timing of status indicators:

- **Preamble Delay** - Time before showing initial acknowledgement ([src/parlant/core/engines/alpha/engine.py:773-775]())
- **Processing Indicator Delay** - Time before showing "Interpreting" status ([src/parlant/core/engines/alpha/engine.py:787-789]())
- **Extended Thinking Indicator** - Time before showing "Thinking" during long matches ([src/parlant/core/engines/alpha/engine.py:551-556]())

### Optimization Policy

The `OptimizationPolicy` ([src/parlant/core/engines/alpha/optimization_policy.py:6-63]()) controls:

- **Retry Temperatures** - Temperature escalation for failed LLM calls ([src/parlant/core/engines/alpha/optimization_policy.py:98-121]())
- **Batch Sizes** - Guideline matching batch sizes ([src/parlant/core/engines/alpha/optimization_policy.py:76-96]())
- **Embedding Cache** - Whether to use `BasicEmbeddingCache` ([src/parlant/core/engines/alpha/optimization_policy.py:68-73]())

### Metrics and Tracing

The engine records detailed telemetry:

```python
self._hist_engine_process_duration = self._meter.create_duration_histogram(
    name="eng.process",
    description="Duration of engine processing in milliseconds",
)
```

Sources: [src/parlant/core/engines/alpha/engine.py:180-187]()

Spans are created for:
- `"process"` - Overall processing ([src/parlant/core/engines/alpha/engine.py:190]())
- `"preparation_iteration_{n}"` - Each iteration ([src/parlant/core/engines/alpha/engine.py:482-485]())
- `"guideline_matcher"` - Guideline matching phase ([src/parlant/core/engines/alpha/engine.py:108]())
- `"tool_caller"` - Tool calling phase ([src/parlant/core/engines/alpha/engine.py:111]())
- `"message_generation"` - Response generation phase ([src/parlant/core/engines/alpha/engine.py:110]())

Sources: [src/parlant/core/engines/alpha/engine.py:107-111](), [src/parlant/core/engines/alpha/engine.py:180-187]()

---

# Page: Server & Application Layer

# Server & Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/bin/client.py](src/parlant/bin/client.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/background_tasks.py](src/parlant/core/background_tasks.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/version.py](src/parlant/core/version.py)
- [tests/conftest.py](tests/conftest.py)
- [uv.lock](uv.lock)

</details>



The Server & Application Layer encompasses the FastAPI-based HTTP server, Lagom dependency injection container, and the `Application` module coordinator. This layer orchestrates server lifecycle, request routing, middleware processing, background task scheduling, and authorization enforcement.

The server initialization follows a multi-phase bootstrap sequence defined in [src/parlant/bin/server.py](), creating and populating a `lagom.Container` instance that provides dependency injection for all system components.

## Server Initialization Architecture

The server bootstrap process is orchestrated by `main()` in [src/parlant/bin/server.py:813-900]() and involves three primary phases: container setup, dependency initialization, and ASGI application creation.

### Server Bootstrap Flow

```mermaid
graph TB
    main["main()<br/>parlant-server entrypoint"]
    params["StartupParameters<br/>host, port, nlp_service, modules"]
    start["start_parlant(params)<br/>async function"]
    
    setup["setup_container()<br/>AsyncExitStack context"]
    container["lagom.Container"]
    singletons["_define_singleton()<br/>_define_singleton_value()"]
    
    init["initialize_container(container)<br/>config phase"]
    nlp_init["NLP service initialization<br/>load_openai(), load_anthropic(), etc."]
    db_init["Database initialization<br/>JSONFileDocumentDatabase"]
    stores["Store initialization<br/>AgentDocumentStore, SessionDocumentStore"]
    
    modules["load_modules(container, modules)<br/>external module loading"]
    configure["module.configure_module(container)<br/>optional hook"]
    initialize["module.initialize_module(container)<br/>optional hook"]
    
    create_app["create_api_app(container)<br/>FastAPI factory"]
    fastapi["FastAPI(title='Parlant API')"]
    middleware["Middleware stack<br/>CORS, correlation, auth"]
    routes["Router registration<br/>agents, sessions, services, etc."]
    
    run["uvicorn.run(app, host, port)<br/>ASGI server"]
    
    main --> params
    params --> start
    start --> setup
    setup --> container
    container --> singletons
    singletons --> init
    init --> nlp_init
    init --> db_init
    init --> stores
    init --> modules
    modules --> configure
    modules --> initialize
    start --> create_app
    create_app --> fastapi
    fastapi --> middleware
    fastapi --> routes
    start --> run
```

**Sources:** [src/parlant/bin/server.py:813-900](), [src/parlant/bin/server.py:520-648](), [src/parlant/bin/server.py:651-789]()

## Dependency Injection Container Setup

The `setup_container()` function in [src/parlant/bin/server.py:520-648]() creates the base container and registers core services as singletons using `Singleton()` from Lagom.

### Container Registration Pattern

```mermaid
graph LR
    define_singleton["_define_singleton(container, Interface, Implementation)"]
    singleton_wrapper["container[Implementation] = Singleton(Implementation)"]
    interface_lambda["container[Interface] = lambda c: c[Implementation]"]
    
    define_value["_define_singleton_value(container, Interface, instance)"]
    store_instance["container[type(instance)] = instance"]
    interface_redirect["container[Interface] = lambda c: c[type(instance)]"]
    
    define_singleton --> singleton_wrapper
    singleton_wrapper --> interface_lambda
    define_value --> store_instance
    store_instance --> interface_redirect
```

Key singleton registrations in `setup_container()`:

| Interface | Implementation | Purpose |
|-----------|----------------|---------|
| `Tracer` | `LocalTracer` or `OpenTelemetryTracer` | Request tracing |
| `Logger` | `CompositeLogger([FileLogger, WebSocketLogger])` | Multi-target logging |
| `Meter` | `NullMeter` or `OpenTelemetryMeter` | Metrics collection |
| `BackgroundTaskService` | `BackgroundTaskService` | Async task execution |
| `IdGenerator` | `IdGenerator` | Unique ID generation |
| `EventEmitterFactory` | `EventPublisherFactory` | Event emission |
| `EngineHooks` | `EngineHooks()` | Engine lifecycle hooks |

**Sources:** [src/parlant/bin/server.py:520-648](), [src/parlant/bin/server.py:486-518]()

## Application Layer Initialization

The `initialize_container()` function in [src/parlant/bin/server.py:651-789]() populates the container with business logic components, data stores, and NLP services.

### Core Component Registration

```mermaid
graph TB
    init["initialize_container(container)"]
    
    subgraph "Data Layer"
        db["JSONFileDocumentDatabase<br/>or MongoDocumentDatabase"]
        vector_db["TransientVectorDatabase<br/>or ChromaVectorDatabase"]
        
        agent_store["AgentDocumentStore"]
        session_store["SessionDocumentStore"]
        guideline_store["GuidelineDocumentStore"]
        tag_store["TagDocumentStore"]
        customer_store["CustomerDocumentStore"]
        context_var_store["ContextVariableDocumentStore"]
        relationship_store["RelationshipDocumentStore"]
        evaluation_store["EvaluationDocumentStore"]
        service_registry["ServiceDocumentRegistry"]
    end
    
    subgraph "Business Logic"
        app_modules["Application Modules"]
        agent_module["AgentModule(agent_store, ...)"]
        session_module["SessionModule(session_store, engine, ...)"]
        guideline_module["GuidelineModule(guideline_store, ...)"]
        service_module["ServiceModule(service_registry, ...)"]
    end
    
    subgraph "Engine Components"
        engine["AlphaEngine"]
        guideline_matcher["GuidelineMatcher"]
        tool_caller["ToolCaller"]
        message_gen["MessageGenerator"]
        canned_gen["CannedResponseGenerator"]
    end
    
    subgraph "NLP Layer"
        nlp_service["NLPService (OpenAI/Anthropic/etc)"]
        embedder_factory["EmbedderFactory"]
        schematic_generators["SchematicGenerator instances"]
    end
    
    init --> db
    init --> vector_db
    
    db --> agent_store
    db --> session_store
    db --> guideline_store
    db --> tag_store
    db --> customer_store
    db --> context_var_store
    db --> relationship_store
    db --> evaluation_store
    db --> service_registry
    
    agent_store --> agent_module
    session_store --> session_module
    guideline_store --> guideline_module
    service_registry --> service_module
    
    agent_module --> app_modules
    session_module --> app_modules
    guideline_module --> app_modules
    service_module --> app_modules
    
    init --> nlp_service
    nlp_service --> embedder_factory
    nlp_service --> schematic_generators
    
    schematic_generators --> guideline_matcher
    schematic_generators --> tool_caller
    schematic_generators --> message_gen
    schematic_generators --> canned_gen
    
    guideline_matcher --> engine
    tool_caller --> engine
    message_gen --> engine
    canned_gen --> engine
    
    engine --> session_module
```

**Sources:** [src/parlant/bin/server.py:651-789]()

## FastAPI Application Creation

The `create_api_app()` function in [src/parlant/api/app.py:108-306]() constructs the FastAPI application with middleware stack, exception handlers, and route registration.

### ASGI Application Factory

```mermaid
sequenceDiagram
    participant Factory as create_api_app(container)
    participant FastAPI as FastAPI instance
    participant Middleware as Middleware registration
    participant Handlers as Exception handlers
    participant Routers as API routers
    
    Factory->>FastAPI: FastAPI(title="Parlant API", version=VERSION)
    
    FastAPI->>Middleware: @app.middleware("http") handle_cancellation
    FastAPI->>Middleware: CORSMiddleware(allow_origins=["*"])
    FastAPI->>Middleware: @app.middleware("http") add_trace_id
    
    FastAPI->>Handlers: @app.exception_handler(RateLimitExceededException)
    FastAPI->>Handlers: @app.exception_handler(AuthorizationException)
    FastAPI->>Handlers: @app.exception_handler(ItemNotFoundError)
    FastAPI->>Handlers: @app.exception_handler(Exception)
    
    Factory->>Routers: agents.create_router(policy, app)
    Factory->>Routers: sessions.create_router(policy, app)
    Factory->>Routers: services.create_router(policy, app)
    Factory->>Routers: guidelines.create_router(policy, app)
    Factory->>Routers: journeys.create_router(policy, app)
    Factory->>Routers: relationships.create_router(policy, app)
    Factory->>Routers: variables.create_router(policy, app)
    Factory->>Routers: glossary.create_router(policy, app)
    Factory->>Routers: tags.create_router(policy, app)
    Factory->>Routers: customers.create_router(policy, app)
    Factory->>Routers: evaluations.create_router(policy, app)
    Factory->>Routers: capabilities.create_router(policy, app)
    Factory->>Routers: canned_responses.create_router(policy, app)
    Factory->>Routers: logs.create_router(websocket_logger)
    
    FastAPI->>FastAPI: app.mount("/chat", StaticFiles)
    FastAPI->>FastAPI: @app.get("/") -> RedirectResponse("/chat")
    FastAPI->>FastAPI: @app.get("/healthz")
    
    Factory-->>Factory: return AppWrapper(app)
```

### Middleware Processing Order

Requests flow through middleware in registration order:

1. **`handle_cancellation`** [src/parlant/api/app.py:145-154]() - Catches `asyncio.CancelledError` and returns 503.
2. **`CORSMiddleware`** [src/parlant/api/app.py:284-290]() - Adds CORS headers for all origins.
3. **`add_trace_id`** [src/parlant/api/app.py:155-201]() - Assigns request ID, creates tracer span with attributes, and enforces initial authorization checks.

The `add_trace_id` middleware also enforces authorization policies:
- `/docs`, `/redoc`, `/openapi.json` → `Operation.ACCESS_API_DOCS` [src/parlant/api/app.py:160-170]()
- `/chat/*` → `Operation.ACCESS_INTEGRATED_UI` [src/parlant/api/app.py:171-177]()
- API endpoints → Checked per operation ID via `_resolve_operation_id` [src/parlant/api/app.py:179-182]()

**Sources:** [src/parlant/api/app.py:108-306](), [src/parlant/api/app.py:96-105]()

## Application Module Pattern

The `Application` class in [src/parlant/core/application.py:30-60]() aggregates business logic modules, each encapsulating domain operations.

### Module Structure

```mermaid
classDiagram
    class Application {
        +AgentModule agents
        +SessionModule sessions
        +ServiceModule services
        +GuidelineModule guidelines
        +ContextVariableModule variables
        +RelationshipModule relationships
        +JourneyModule journeys
        +GlossaryModule glossary
        +EvaluationModule evaluations
        +CapabilityModule capabilities
        +CannedResponseModule canned_responses
        +CustomerModule customers
        +TagModule tags
    }
    
    class SessionModule {
        -Logger logger
        -Meter meter
        -AgentStore agent_store
        -SessionStore session_store
        -CustomerStore customer_store
        -Engine engine
        -EventEmitterFactory event_emitter_factory
        -BackgroundTaskService background_tasks
        -NLPService nlp_service
        +create_session(agent_id, customer_id, title, metadata) Session
        +list_sessions(agent_id, customer_id, limit, cursor) SessionListingModel
        +read_session(session_id) Session
        +update_session(session_id, params) Session
        +delete_session(session_id) void
        +create_event(session_id, source, kind, message, data) Event
        +list_events(session_id, limit, offset) Sequence~Event~
        +process_session(session_id, moderation) Task
    }
    
    class AgentModule {
        -AgentStore agent_store
        -TagStore tag_store
        +create_agent(name, description, params) Agent
        +list_agents() Sequence~Agent~
        +read_agent(agent_id) Agent
        +update_agent(agent_id, params) Agent
        +delete_agent(agent_id) void
    }
    
    class GuidelineModule {
        -GuidelineStore guideline_store
        -RelationshipStore relationship_store
        -GuidelineToolAssociationStore association_store
        +create_guideline(content, tags, metadata) Guideline
        +read_guideline(guideline_id) GuidelineWithRelationshipsAndAssociations
        +update_guideline(guideline_id, params) GuidelineWithRelationshipsAndAssociations
        +list_guidelines(tag_id) Sequence~Guideline~
        +delete_guideline(guideline_id) void
    }
    
    Application --> SessionModule
    Application --> AgentModule
    Application --> GuidelineModule
```

Each module receives its dependencies via constructor injection from the container. For example, `Application` constructor in [src/parlant/core/application.py:31-46]() receives all core modules.

**Sources:** [src/parlant/core/application.py:30-60](), [src/parlant/core/app_modules/sessions.py:78]()

## Background Task Processing

The `BackgroundTaskService` in [src/parlant/core/background_tasks.py]() manages asynchronous operations that run independently of HTTP request lifecycles.

### Task Registration and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> TaskCreated: background_tasks.start(coro, tag)
    TaskCreated --> TaskRunning: asyncio.create_task()
    TaskRunning --> TaskCompleted: normal completion
    TaskRunning --> TaskCancelled: cancel_all() or __aexit__
    TaskRunning --> TaskFailed: exception raised
    TaskCompleted --> [*]
    TaskCancelled --> [*]
    TaskFailed --> [*]: logged and ignored
```

The background task service ensures that long-running processes, like the engine processing loop, do not block API responses. It handles task cleanup during server shutdown in `__aexit__` [src/parlant/core/background_tasks.py:38-51]().

**Sources:** [src/parlant/core/background_tasks.py:26-137]()

## Authorization Policy Integration

The `AuthorizationPolicy` interface defines operation-level access control enforced throughout the API layer.

### Policy Implementations

| Policy Class | Environment | Behavior |
|--------------|-------------|----------|
| `DevelopmentAuthorizationPolicy` | `PARLANT_ENV != "production"` | All operations allowed, no rate limiting. |
| `ProductionAuthorizationPolicy` | `PARLANT_ENV == "production"` | Enforces operation permissions and rate limits. |

The policy is registered in [src/parlant/bin/server.py:615-623]().

### Operation Authorization Flow

```mermaid
sequenceDiagram
    participant Request as HTTP Request
    participant Middleware as add_trace_id middleware
    participant Policy as AuthorizationPolicy
    participant RateLimiter as BasicRateLimiter
    participant Handler as API Handler
    
    Request->>Middleware: Incoming request
    Middleware->>Middleware: operation_id = route.operation_id
    
    alt /docs or /redoc
        Middleware->>Policy: authorize(Operation.ACCESS_API_DOCS)
    else /chat/*
        Middleware->>Policy: authorize(Operation.ACCESS_INTEGRATED_UI)
    else API endpoint
        Note over Middleware: Operation checked per handler
    end
    
    Policy->>Policy: check_permission(operation)
    
    alt Permission denied
        Policy-->>Middleware: raise AuthorizationException
        Middleware-->>Request: HTTP 403
    end
    
    Policy->>RateLimiter: check_rate_limit(operation, client_id)
    
    alt Rate limit exceeded
        RateLimiter-->>Policy: raise RateLimitExceededException
        Policy-->>Middleware: propagate exception
        Middleware-->>Request: HTTP 429
    end
    
    Middleware->>Handler: Forward request
    Handler-->>Request: HTTP 200 (success)
```

**Sources:** [src/parlant/api/app.py:155-201](), [src/parlant/bin/server.py:615-623](), [src/parlant/api/authorization.py:50-54]()

## External Module Loading

The server supports external modules that can inject custom behavior into the container and engine lifecycle. Modules are discovered from the configuration file or CLI parameters.

### Module Discovery and Lifecycle

The `load_modules()` function in [src/parlant/bin/server.py:417-444]() implements the module lifecycle:

```mermaid
sequenceDiagram
    participant Loader as load_modules(container, modules)
    participant Module as Imported Module
    participant Container as lagom.Container
    
    loop For each module_path
        Loader->>Module: importlib.import_module(module_path)
        
        opt Module has configure_module
            Loader->>Module: await configure_module(container.clone())
            Module-->>Loader: modified container
        end
        
        opt Module has initialize_module
            Note over Loader: Store initialize_module for later
        end
    end
    
    Note over Loader: Server starts
    
    loop For each initializer
        Loader->>Module: await initialize_module(container)
    end
```

**Sources:** [src/parlant/bin/server.py:417-444](), [src/parlant/bin/server.py:827-841]()

## Schematic Generator Registration

The container registers multiple `SchematicGenerator` instances for different NLP operations. These generators produce structured outputs from LLM calls using JSON Schema validation.

### Registered Schema Types

In [src/parlant/bin/server.py:714-771](), generators are registered for various schemas:

| Schema Type | Purpose | Hints |
|-------------|---------|-------|
| `GenericObservationalGuidelineMatchesSchema` | Match observational guidelines | `model_size: LARGE` |
| `GenericActionableGuidelineMatchesSchema` | Match actionable guidelines | `model_size: LARGE` |
| `DisambiguationGuidelineMatchesSchema` | Disambiguate conflicting guidelines | `model_size: LARGE` |
| `OverlappingToolsBatchSchema` | Generate overlapping tool calls | `model_size: LARGE` |
| `CannedResponseSelectionSchema` | Select canned responses | `model_size: SMALL` |
| `AgentIntentionProposerSchema` | Propose agent intentions | `model_size: LARGE` |

**Sources:** [src/parlant/bin/server.py:714-771]()

## Application Module Organization

The `Application` class serves as a coordinator that aggregates all business logic modules, providing a single access point for the API layer.

```mermaid
graph TB
    subgraph "Application Class"
        Application["Application<br/>src/parlant/core/application.py"]
    end
    
    subgraph "Business Modules"
        AgentModule["agents: AgentModule"]
        SessionModule["sessions: SessionModule"]
        ServiceModule["services: ServiceModule"]
        GuidelineModule["guidelines: GuidelineModule"]
        VariableModule["variables: ContextVariableModule"]
        RelationshipModule["relationships: RelationshipModule"]
        JourneyModule["journeys: JourneyModule"]
        GlossaryModule["glossary: GlossaryModule"]
        EvaluationModule["evaluations: EvaluationModule"]
        CapabilityModule["capabilities: CapabilityModule"]
        CannedResponseModule["canned_responses: CannedResponseModule"]
        CustomerModule["customers: CustomerModule"]
        TagModule["tags: TagModule"]
    end
    
    Application --> AgentModule
    Application --> SessionModule
    Application --> ServiceModule
    Application --> GuidelineModule
    Application --> VariableModule
    Application --> RelationshipModule
    Application --> JourneyModule
    Application --> GlossaryModule
    Application --> EvaluationModule
    Application --> CapabilityModule
    Application --> CannedResponseModule
    Application --> CustomerModule
    Application --> TagModule
```

**Sources:** [src/parlant/core/application.py:30-60](), [src/parlant/api/app.py:117]()

---

# Page: Data Storage & Persistence

# Data Storage & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters/vector_db/qdrant.md](docs/adapters/vector_db/qdrant.md)
- [mypy.ini](mypy.ini)
- [src/parlant/adapters/db/json_file.py](src/parlant/adapters/db/json_file.py)
- [src/parlant/adapters/db/mongo_db.py](src/parlant/adapters/db/mongo_db.py)
- [src/parlant/adapters/db/snowflake_db.py](src/parlant/adapters/db/snowflake_db.py)
- [src/parlant/adapters/db/transient.py](src/parlant/adapters/db/transient.py)
- [src/parlant/adapters/vector_db/chroma.py](src/parlant/adapters/vector_db/chroma.py)
- [src/parlant/adapters/vector_db/qdrant.py](src/parlant/adapters/vector_db/qdrant.py)
- [src/parlant/adapters/vector_db/transient.py](src/parlant/adapters/vector_db/transient.py)
- [src/parlant/core/entity_cq.py](src/parlant/core/entity_cq.py)
- [src/parlant/core/persistence/common.py](src/parlant/core/persistence/common.py)
- [src/parlant/core/persistence/document_database.py](src/parlant/core/persistence/document_database.py)
- [src/parlant/core/persistence/document_database_helper.py](src/parlant/core/persistence/document_database_helper.py)
- [src/parlant/core/persistence/vector_database.py](src/parlant/core/persistence/vector_database.py)
- [src/parlant/core/persistence/vector_database_helper.py](src/parlant/core/persistence/vector_database_helper.py)
- [tests/adapters/db/test_json_file.py](tests/adapters/db/test_json_file.py)
- [tests/adapters/db/test_mongodb.py](tests/adapters/db/test_mongodb.py)
- [tests/adapters/vector_db/test_qdrant.py](tests/adapters/vector_db/test_qdrant.py)
- [tests/adapters/vector_db/test_transient.py](tests/adapters/vector_db/test_transient.py)
- [tests/core/common/engines/alpha/steps/capabilities.py](tests/core/common/engines/alpha/steps/capabilities.py)
- [tests/core/common/engines/alpha/steps/guidelines.py](tests/core/common/engines/alpha/steps/guidelines.py)
- [tests/core/common/engines/alpha/steps/journeys.py](tests/core/common/engines/alpha/steps/journeys.py)
- [tests/core/stable/engines/alpha/features/baseline/capabilities.feature](tests/core/stable/engines/alpha/features/baseline/capabilities.feature)
- [tests/core/stable/engines/alpha/features/baseline/journeys.feature](tests/core/stable/engines/alpha/features/baseline/journeys.feature)
- [tests/core/stable/test_entity_cq.py](tests/core/stable/test_entity_cq.py)

</details>



This page documents Parlant's data persistence layer, which provides a unified interface for storing and retrieving all domain entities. The system uses a repository pattern with centralized query/command interfaces (`EntityQueries`/`EntityCommands`), 12+ specialized stores, dual-database storage (JSON files for structured data, ChromaDB/Qdrant for semantic search), and a comprehensive migration system for schema evolution.

---

## Architecture Overview

Parlant's persistence architecture separates concerns into three layers: a centralized query/command interface, domain-specific stores, and pluggable database implementations.

### Overall Persistence Architecture

```mermaid
graph TB
    subgraph "Query/Command Interface"
        EQ["EntityQueries"]
        EC["EntityCommands"]
    end
    
    subgraph "Domain Stores (12+ Stores)"
        AgentStore["AgentStore<br/>(AgentDocumentStore)"]
        SessionStore["SessionStore<br/>(SessionDocumentStore)"]
        GuidelineStore["GuidelineStore<br/>(GuidelineDocumentStore)"]
        JourneyStore["JourneyStore<br/>(JourneyVectorStore)"]
        GlossaryStore["GlossaryStore<br/>(GlossaryVectorStore)"]
        CannedStore["CannedResponseStore<br/>(CannedResponseVectorStore)"]
        CapabilityStore["CapabilityStore<br/>(CapabilityVectorStore)"]
        ContextVarStore["ContextVariableStore<br/>(ContextVariableDocumentStore)"]
        CustomerStore["CustomerStore<br/>(CustomerDocumentStore)"]
        RelationshipStore["RelationshipStore<br/>(RelationshipDocumentStore)"]
        ToolAssocStore["GuidelineToolAssociationStore<br/>(GuidelineToolAssociationDocumentStore)"]
    end
    
    subgraph "Database Implementations"
        DocDB["JSONFileDocumentDatabase<br/>(JSON files)"]
        VectorDB["ChromaDatabase / QdrantDatabase<br/>(Vector Collections)"]
        TransientDocDB["TransientDocumentDatabase<br/>(Testing)"]
        TransientVecDB["TransientVectorDatabase<br/>(Testing)"]
    end
    
    EQ --> AgentStore
    EQ --> SessionStore
    EQ --> GuidelineStore
    EQ --> JourneyStore
    EQ --> GlossaryStore
    EQ --> CannedStore
    EQ --> CapabilityStore
    EQ --> ContextVarStore
    EQ --> CustomerStore
    EQ --> RelationshipStore
    EQ --> ToolAssocStore
    
    EC --> SessionStore
    EC --> ContextVarStore
    
    AgentStore --> DocDB
    SessionStore --> DocDB
    GuidelineStore --> DocDB
    ContextVarStore --> DocDB
    CustomerStore --> DocDB
    RelationshipStore --> DocDB
    ToolAssocStore --> DocDB
    
    JourneyStore --> VectorDB
    GlossaryStore --> VectorDB
    CannedStore --> VectorDB
    CapabilityStore --> VectorDB
    
    AgentStore -.->|testing| TransientDocDB
    JourneyStore -.->|testing| TransientVecDB
```

**Sources**: [src/parlant/core/entity_cq.py:65-94](), [src/parlant/adapters/db/json_file.py:47-58](), [src/parlant/adapters/vector_db/chroma.py:51-69]()

---

## EntityQueries & EntityCommands Pattern

The `EntityQueries` and `EntityCommands` classes provide a centralized facade for all data access operations. This pattern abstracts the underlying store implementations and provides a consistent interface for the engine and application layers.

### EntityQueries Interface

`EntityQueries` aggregates read operations across all domain stores:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `read_agent(agent_id)` | `Agent` | Retrieves a single agent [src/parlant/core/entity_cq.py:100-104]() |
| `read_session(session_id)` | `Session` | Retrieves a single session [src/parlant/core/entity_cq.py:106-110]() |
| `find_guidelines_for_context(agent_id, journeys)` | `Sequence[Guideline]` | Returns guidelines applicable to an agent and active journeys [src/parlant/core/entity_cq.py:118-154]() |
| `find_journey_related_guidelines(journey)` | `Sequence[GuidelineId]` | Returns guidelines dependent on a journey [src/parlant/core/entity_cq.py:156-199]() |
| `find_canned_responses_for_context(...)` | `Sequence[CannedResponse]` | Returns relevant canned responses [src/parlant/core/entity_cq.py:255-296]() |

**Sources**: [src/parlant/core/entity_cq.py:65-308]()

### EntityCommands Interface

`EntityCommands` provides write operations, primarily for session and context variable updates:

| Method | Description |
|--------|-------------|
| `update_session(session_id, params)` | Updates session fields like agent states [src/parlant/core/entity_cq.py:311-320]() |
| `set_context_variable_value(...)` | Sets a context variable value [src/parlant/core/entity_cq.py:322-331]() |

**Sources**: [src/parlant/core/entity_cq.py:311-342]()

---

## Database Implementations

Parlant supports multiple database adapters, allowing for local file-based storage or remote database clusters.

### JSONFileDocumentDatabase

The default production document database stores data in JSON files. It uses a `ReaderWriterLock` to ensure thread safety during asynchronous I/O.

- **Storage**: Single JSON file containing multiple collections [src/parlant/adapters/db/json_file.py:53-64]().
- **Migration Support**: Includes a `load_documents_with_loader` method that handles document transformations and moves failed migrations to a `failed_migrations` collection [src/parlant/adapters/db/json_file.py:111-143]().

### Vector Databases (Chroma & Qdrant)

Vector databases handle semantic search for Journeys, Glossary terms, and Canned Responses.

- **ChromaDatabase**: Uses `chromadb.PersistentClient` for local vector storage [src/parlant/adapters/vector_db/chroma.py:71](). It maintains "unembedded" collections for metadata and "embedded" collections for vector search [src/parlant/adapters/vector_db/chroma.py:90-148]().
- **QdrantDatabase**: Provides a client for Qdrant, supporting complex `Where` filters converted to Qdrant's internal filter format [src/parlant/adapters/vector_db/qdrant.py:152-179](). It includes exponential backoff retry logic for network timeouts [src/parlant/adapters/vector_db/qdrant.py:57-109]().

### Transient Databases (Testing)

For unit and integration tests, Parlant uses `TransientDocumentDatabase` and `TransientVectorDatabase` (backed by `nano_vectordb`). These are entirely in-memory and require no disk setup [src/parlant/adapters/vector_db/transient.py:79-94]().

**Sources**: [src/parlant/adapters/db/json_file.py:47-68](), [src/parlant/adapters/vector_db/chroma.py:51-80](), [src/parlant/adapters/vector_db/qdrant.py:37-51](), [src/parlant/adapters/vector_db/transient.py:79-118]()

---

## Document Versioning & Migration

All documents in Parlant inherit from `BaseDocument`, which includes a `version` string [src/parlant/core/persistence/document_database.py:34-38]().

### Migration System Flow

Parlant uses a `DocumentStoreMigrationHelper` to manage schema transitions during store initialization.

```mermaid
graph LR
    Store["DomainStore.__aenter__"]
    Helper["DocumentStoreMigrationHelper"]
    Loader["_document_loader(doc)"]
    DB["DocumentDatabase"]

    Store --> Helper
    Helper --> DB
    DB -->|"get_collection"| Loader
    Loader -->|"v1 -> v2"| Transformed["Transformed Document"]
    Transformed --> DB
```

**Sources**: [tests/adapters/db/test_mongodb.py:93-121](), [src/parlant/adapters/db/json_file.py:111-143]()

### Migration Handling in Code
When a collection is retrieved, a `document_loader` is provided. If the document version is outdated, the loader transforms the dictionary to the current schema before the application sees it [tests/adapters/db/test_mongodb.py:93-109]().

---

## Domain Entity Mapping

The following diagram bridges the Natural Language concepts (like "Guidelines" or "Journeys") to their respective persistence entities in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Guideline["Guideline: 'Be polite'"]
        NL_Journey["Journey: 'Reset Password'"]
        NL_Term["Term: 'API Key'"]
    end

    subgraph "Code Entity Space"
        GuidelineClass["class Guideline<br/>(guidelines.py)"]
        JourneyClass["class Journey<br/>(journeys.py)"]
        TermClass["class Term<br/>(glossary.py)"]
    end

    subgraph "Persistence Space"
        G_Store["GuidelineStore<br/>(JSON: guidelines.json)"]
        J_Store["JourneyStore<br/>(Vector: journeys collection)"]
        T_Store["GlossaryStore<br/>(Vector: glossary collection)"]
    end

    NL_Guideline --> GuidelineClass
    NL_Journey --> JourneyClass
    NL_Term --> TermClass

    GuidelineClass --> G_Store
    JourneyClass --> J_Store
    TermClass --> T_Store
```

**Sources**: [src/parlant/core/guidelines.py:36-40](), [src/parlant/core/journeys.py:41-42](), [src/parlant/core/glossary.py:51](), [src/parlant/core/entity_cq.py:82-94]()

---

## Entity Storage Details

### Session & Event Storage
Sessions track the history of interactions. They contain `AgentState` objects which record `applied_guideline_ids` and `journey_paths` [tests/core/common/engines/alpha/steps/guidelines.py:148-167]().

### Journey Persistence
Journeys are stored with `triggers` (Guideline IDs) that determine when they activate [tests/core/common/engines/alpha/steps/journeys.py:59-65](). Journey nodes can have metadata such as `tool_running_only` or `customer_dependent_action_data` [tests/core/common/engines/alpha/steps/journeys.py:143-159](), [tests/core/common/engines/alpha/steps/journeys.py:190-200]().

### Guideline Tool Associations
Associations link specific guidelines to tools. These are stored in the `GuidelineToolAssociationStore` and queried via `EntityQueries` [src/parlant/core/entity_cq.py:88]().

**Sources**: [src/parlant/core/sessions.py:53-58](), [tests/core/common/engines/alpha/steps/journeys.py:22-33](), [src/parlant/core/entity_cq.py:47-50]()

---

# Page: Behavioral Systems

# Behavioral Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



Behavioral systems define and control how Parlant agents respond to customer interactions. This document provides an overview of the core behavioral mechanisms: **guidelines**, **journeys**, **relationships**, and **context** (variables and glossary). These systems work together to shape agent behavior through declarative rules, structured conversation flows, and dynamic contextual information.

For detailed information about each system, see:
- Guidelines & Relationships: [Guidelines & Relationship System](#5.1)
- Journeys: [Journey System](#5.2)
- Context Variables and Glossary: [Context Variables & Glossary](#5.3)

For information about how these systems are evaluated and executed during conversation processing, see [AlphaEngine Processing Loop](#4.2) and [Guideline Matching & Filtering](#7.4).

## Core Behavioral Mechanisms

### Guidelines

Guidelines are condition-action pairs that define agent behavior rules. Each guideline specifies when (`condition`) something is relevant and optionally what (`action`) the agent should do about it [src/parlant/core/guidelines.py:48-51](). Guidelines can be:

- **Observational**: Only track conditions without prescribing actions [src/parlant/core/guidelines.py:72-73]().
- **Actionable**: Specify both conditions and actions to take [src/parlant/core/guidelines.py:70-71]().
- **Journey-linked**: Associated with specific journey states via metadata [src/parlant/core/journey_guideline_projection.py:92-97]().

**Key Classes:**
- `Guideline` [src/parlant/core/guidelines.py:55-68]()
- `GuidelineContent` [src/parlant/core/guidelines.py:48-51]()
- `GuidelineStore` [src/parlant/core/guidelines.py:99-194]()

### Journeys

Journeys model multi-step conversation flows as adaptive state machines. Each journey defines:

- **Triggers**: Activation signals that start the journey [CHANGELOG.md:18]().
- **Nodes**: States in the conversation containing specific actions [src/parlant/core/journeys.py:60-70]().
- **Edges**: Transitions between nodes with conditional triggers [src/parlant/core/journeys.py:74-83]().

**Key Classes:**
- `Journey` [src/parlant/core/journeys.py:87-99]()
- `JourneyStore` [src/parlant/core/journeys.py:117-297]()
- `JourneyGuidelineProjection` [src/parlant/core/journey_guideline_projection.py:29-151]()

### Context Variables and Glossary

Context variables provide dynamic data that influences behavior, while glossary terms define domain-specific vocabulary:

- **Context Variables**: Named values scoped to a customer, tag, or global level [src/parlant/core/context_variables.py:49-57](). They can be manually set or automatically updated via tool results [src/parlant/core/context_variables.py:54]().
- **Glossary Terms**: Definitions of domain concepts with synonyms, used to enhance semantic understanding during guideline matching.

**Key Classes:**
- `ContextVariable` [src/parlant/core/context_variables.py:49-57]()
- `ContextVariableStore` [src/parlant/core/context_variables.py:77-158]()

Sources: [src/parlant/core/guidelines.py:1-194](), [src/parlant/core/journeys.py:1-297](), [src/parlant/core/context_variables.py:1-158](), [CHANGELOG.md:1-72]()

## Behavioral System Architecture

The diagram below bridges the natural language concepts to the underlying code entities and storage layers.

**Behavioral Entity Space Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Rule["Behavioral Rule"]
        NL_SOP["Standard Operating Procedure"]
        NL_Term["Domain Terminology"]
        NL_Data["Dynamic Context"]
    end

    subgraph "Code Entity Space (parlant.core)"
        Guideline["Guideline Class<br/>(guidelines.py)"]
        Journey["Journey Class<br/>(journeys.py)"]
        ContextVar["ContextVariable Class<br/>(context_variables.py)"]
        Term["Term Class<br/>(glossary.py)"]
        Relationship["Relationship Class<br/>(relationships.py)"]
    end

    subgraph "Persistence Layer (parlant.adapters.db)"
        GStore["GuidelineDocumentStore"]
        JStore["JourneyVectorStore"]
        CStore["ContextVariableDocumentStore"]
        RStore["RelationshipDocumentStore"]
    end

    NL_Rule --> Guideline
    NL_SOP --> Journey
    NL_Term --> Term
    NL_Data --> ContextVar

    Guideline --> GStore
    Journey --> JStore
    ContextVar --> CStore
    Relationship --> RStore
```

Sources: [src/parlant/core/guidelines.py:55-68](), [src/parlant/core/journeys.py:87-99](), [src/parlant/core/context_variables.py:49-57](), [src/parlant/core/relationships.py:171-179](), [src/parlant/sdk.py:73-125]()

## Relational Resolution

Parlant uses a `RelationalResolver` to handle interactions between matched guidelines and active journeys. It applies a multi-step algorithm to filter or add guidelines based on defined relationships [src/parlant/core/engines/alpha/relational_resolver.py:15-34]().

**Relationship Processing Flow**

```mermaid
graph TD
    subgraph "RelationalResolver.resolve()"
        Step1["1. Dependencies<br/>(Filter unmet depend_on)"]
        Step2["2. Relational Priority<br/>(Filter prioritize_over)"]
        Step3["3. Numerical Priority<br/>(Filter by .priority field)"]
        Step4["4. Entailment<br/>(Activate implied guidelines)"]
    end

    Input["Matched Guidelines<br/>& Active Journeys"] --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 -->|"Stable?"| Output["Resolved Guidelines<br/>for Generation"]
    Step4 -.->|"MAX_ITERATIONS"| Step1
```

**Relationship Types:**
- `PRIORITY`: One entity takes precedence over another [src/parlant/core/relationships.py:172]().
- `DEPENDENCY`: An entity is only active if its target is also active [src/parlant/core/relationships.py:172]().
- `ENTAILMENT`: Matching one guideline automatically activates another [src/parlant/core/relationships.py:172]().
- `REEVALUATION`: Triggers a new engine iteration after a specific tool runs [src/parlant/core/relationships.py:172]().
- `DISAMBIGUATION`: Helps resolve conflicts between multiple similar guidelines [src/parlant/core/relationships.py:172]().

Sources: [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [src/parlant/core/relationships.py:171-179](), [CHANGELOG.md:48-58]()

## Context Variable Resolution

Context variables follow a hierarchical resolution order to provide the most specific value for the current customer interaction.

**Context Variable Priority Levels**

| Priority | Scope | Key Format | Use Case |
|----------|-------|-----------|----------|
| 1 (Highest) | Customer-specific | `CustomerId` | Personal preferences or user-specific IDs |
| 2 | Tag-specific | `TagId` | Group-based rules (e.g., "Beta Users") |
| 3 (Lowest) | Global | `GLOBAL_KEY` | Default system-wide settings |

The `ContextVariableStore` manages these values, and they can be linked to specific tools via `tool_id` for automated updates [src/parlant/core/context_variables.py:54-88]().

Sources: [src/parlant/core/context_variables.py:49-88](), [src/parlant/core/customers.py:33-43]()

## Integration with Response Generation

The `AlphaEngine` aggregates all behavioral entities into the `PromptBuilder` to generate a response.

**Behavioral Input to AlphaEngine**

```mermaid
graph LR
    subgraph "Behavioral Context Loading"
        Match["GuidelineMatcher"]
        Resolve["RelationalResolver"]
        Project["JourneyGuidelineProjection"]
    end

    subgraph "Prompt Construction"
        PB["PromptBuilder"]
        G_Sec["Guideline Section"]
        J_Sec["Journey Section"]
        C_Sec["Context Section"]
    end

    Resolve -->|"Resolved Matches"| G_Sec
    Project -->|"Node Guidelines"| Match
    C_Sec -->|"Variables & Glossary"| PB
    
    G_Sec --> PB
    J_Sec --> PB
    PB -->|"Final Prompt"| LLM["SchematicGenerator"]
```

For details, see:
- [Guidelines & Relationship System](#5.1)
- [Journey System](#5.2)
- [Context Variables & Glossary](#5.3)

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:132](), [src/parlant/core/journey_guideline_projection.py:38-41](), [src/parlant/core/engines/alpha/relational_resolver.py:157-178]()

---

# Page: Guidelines & Relationship System

# Guidelines & Relationship System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/parlant/api/common.py](src/parlant/api/common.py)
- [src/parlant/api/guidelines.py](src/parlant/api/guidelines.py)
- [src/parlant/api/relationships.py](src/parlant/api/relationships.py)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/app_modules/guidelines.py](src/parlant/core/app_modules/guidelines.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/relationships.py](src/parlant/core/relationships.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_guidelines.py](tests/api/test_guidelines.py)
- [tests/api/test_relationships.py](tests/api/test_relationships.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/core/stable/test_relationships.py](tests/core/stable/test_relationships.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



## Purpose and Scope

This document describes the **Guideline System** and the **Relational Resolver**, which together form the core mechanism for defining, evaluating, and resolving behavioral rules in Parlant. Guidelines define conditions that trigger specific actions, while the relationship system handles conflicts, dependencies, and logical implications between them.

For information about how guidelines are executed within the processing pipeline, see [AlphaEngine Processing Loop](#4.2). For journey-based workflows, see [Journey System](#5.2).

## Guideline Entity Model

### Core Structure

A `Guideline` is a declarative rule that specifies how an agent should behave. It consists of condition-action content, metadata for engine tracking, and organizational tags.

```mermaid
graph TB
    Guideline["Guideline (class)"]
    GuidelineId["id: GuidelineId"]
    Content["content: GuidelineContent"]
    Enabled["enabled: bool"]
    Criticality["criticality: Criticality"]
    Tags["tags: Sequence[TagId]"]
    Metadata["metadata: Mapping[str, JSONSerializable]"]
    Priority["priority: int"]
    
    Condition["condition: str"]
    Action["action: str | None"]
    
    Guideline --> GuidelineId
    Guideline --> Content
    Guideline --> Enabled
    Guideline --> Criticality
    Guideline --> Tags
    Guideline --> Metadata
    Guideline --> Priority
    
    Content --> Condition
    Content --> Action
```

**Sources:** [src/parlant/core/guidelines.py:48-68](), [src/parlant/core/guidelines.py:246-270]()

| Component | Type | Description |
|-----------|------|-------------|
| `id` | `GuidelineId` | Unique identifier for the guideline |
| `content.condition` | `str` | Natural language description of when the guideline applies |
| `content.action` | `str \| None` | Natural language description of what action to take |
| `criticality` | `Criticality` | Priority level: `LOW`, `MEDIUM`, `HIGH` |
| `priority` | `int` | Numerical priority used for tie-breaking in the resolver |
| `composition_mode` | `CompositionMode` | Overrides the agent's default response style (Fluid vs Canned) |

### Guideline Types

Guidelines are categorized by their content and metadata:

1.  **Observational Guidelines** (`action` is `None`): Used to monitor conversation state (e.g., "the customer is frustrated"). [src/parlant/core/guidelines.py:72-73]()
2.  **Actionable Guidelines** (`action` is not `None`): Drive agent behavior when conditions are met. [src/parlant/core/guidelines.py:70-71]()
3.  **Journey Node Guidelines**: Generated dynamically from journey states, identified by `journey_node` metadata. [src/parlant/core/journey_guideline_projection.py:115-130]()

## Relationship System

The relationship system allows guidelines to interact with each other, tags, and tools. These relationships are stored in the `RelationshipStore` and resolved by the `RelationalResolver`. [src/parlant/core/relationships.py:47-60]()

### Relationship Types (`RelationshipKind`)

| Type | Description |
|------|-------------|
| `PRIORITY` | Source takes precedence over target. If both match, target is dropped. [src/parlant/core/relationships.py:172-179]() |
| `DEPENDENCY` | Source requires target to be active. If target is not matched, source is dropped. [src/parlant/core/relationships.py:172-179]() |
| `ENTAILMENT` | Source logically implies target. If source matches, target is automatically activated. [src/parlant/core/relationships.py:172-179]() |
| `REEVALUATION` | Source (guideline) should be reconsidered after target (tool) execution. [src/parlant/core/relationships.py:172-179]() |
| `DISAMBIGUATION` | Source clarifies ambiguity between multiple targets. [src/parlant/core/relationships.py:172-179]() |

**Sources:** [src/parlant/core/relationships.py:172-179](), [src/parlant/core/engines/alpha/relational_resolver.py:112-130]()

## RelationalResolver Algorithm

The `RelationalResolver` is responsible for taking a set of `GuidelineMatch` objects and filtering them based on the defined relationships. It iterates until the set of active guidelines stabilizes. [src/parlant/core/engines/alpha/relational_resolver.py:15-34]()

### Resolution Logic Flow

```mermaid
graph TD
    Start["Input: Matched Guidelines & Journeys"]
    Iterate["Iteration Loop (Max 10)"]
    
    DepStep["1. Dependencies: Filter guidelines with unmet targets"]
    PrioStep["2. Relational Priority: Filter deprioritized by higher-priority entities"]
    NumPrioStep["3. Numerical Priority: Tie-break using guideline.priority"]
    EntailStep["4. Entailment: Activate guidelines implied by matches"]
    
    Stable{"Stable or Max Iter?"}
    End["Output: Resolved Matches & Journeys"]
    
    Start --> Iterate
    Iterate --> DepStep
    DepStep --> PrioStep
    PrioStep --> NumPrioStep
    NumPrioStep --> EntailStep
    EntailStep --> Stable
    Stable -->|No| Iterate
    Stable -->|Yes| End
```

### Key Resolution Decisions (`ResolutionKind`)

The resolver tracks every decision in a `Resolution` object, providing traceability for why a guideline was included or dropped.

*   **`UNMET_DEPENDENCY_ALL`**: Dropped because a `depend_on()` target was not active. [src/parlant/core/engines/alpha/relational_resolver.py:118-119]()
*   **`UNMET_DEPENDENCY_ANY`**: Dropped because all targets in a `depend_on_any()` group were inactive. [src/parlant/core/engines/alpha/relational_resolver.py:121-122]()
*   **`DEPRIORITIZED`**: Dropped because a higher-priority entity (guideline, tag, or journey) took precedence. [src/parlant/core/engines/alpha/relational_resolver.py:124-126]()
*   **`ENTAILED`**: Added because it was implied by another matched guideline. [src/parlant/core/engines/alpha/relational_resolver.py:128-129]()

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:112-155](), [CHANGELOG.md:48-50]()

## Implementation Detail: Relationship Entities

Relationships can target various entity types using the `RelationshipEntity` wrapper.

```mermaid
classDiagram
    class RelationshipEntity {
        +RelationshipEntityId id
        +RelationshipEntityKind kind
    }
    class RelationshipEntityKind {
        <<enumeration>>
        GUIDELINE
        JOURNEY
        TOOL
        TAG_ALL
        TAG_ANY
    }
    RelationshipEntity --> RelationshipEntityKind
```

*   **`TAG_ALL`**: Represents an AND dependency on all guidelines with that tag. [CHANGELOG.md:51-53]()
*   **`TAG_ANY`**: Represents an OR dependency (at least one guideline with the tag must be active). [CHANGELOG.md:51-53]()

**Sources:** [src/parlant/core/relationships.py:172-179](), [CHANGELOG.md:45-53]()

## Data Flow: SDK to Code Entity Space

This diagram shows how natural language behavioral definitions in the SDK map to the internal system components.

```mermaid
graph LR
    subgraph "Natural Language Space (SDK)"
        SDK_G["agent.create_guideline()"]
        SDK_P["g1.prioritize_over(g2)"]
        SDK_D["g1.depend_on(g2)"]
    end

    subgraph "Code Entity Space (Core)"
        G_Store["GuidelineStore (Interface)"]
        R_Store["RelationshipStore (Interface)"]
        G_Doc["GuidelineDocumentStore (Impl)"]
        R_Doc["RelationshipDocumentStore (Impl)"]
        
        Resolver["RelationalResolver.resolve()"]
    end

    SDK_G --> G_Store
    SDK_P --> R_Store
    SDK_D --> R_Store
    
    G_Store --> G_Doc
    R_Store --> R_Doc
    
    G_Doc --> Resolver
    R_Doc --> Resolver
```

**Sources:** [src/parlant/sdk.py:853-993](), [src/parlant/core/guidelines.py:100-117](), [src/parlant/core/relationships.py:115-140](), [src/parlant/core/engines/alpha/relational_resolver.py:121-130]()

## API and Storage

Guidelines and Relationships are persisted in a `DocumentDatabase`.

### Guideline Storage
The `GuidelineDocumentStore` manages the `guidelines` collection. It handles versioning and migrations (e.g., from `v0.1.0` to `v0.7.0`). [src/parlant/core/guidelines.py:158-258]()

### Relationship Storage
The `RelationshipDocumentStore` manages the `relationships` collection. It allows listing relationships by `source_id`, `target_id`, or `kind`. [src/parlant/core/relationships.py:218-245]()

### API Endpoints
*   `POST /guidelines`: Creates a guideline. [src/parlant/api/guidelines.py:70-87]()
*   `PATCH /guidelines/{id}`: Updates metadata, tags, and tool associations. [src/parlant/api/guidelines.py:133-142]()
*   `GET /relationships`: Lists all active relationships. [src/parlant/api/relationships.py:35-50]()

**Sources:** [src/parlant/api/guidelines.py:1-250](), [src/parlant/core/guidelines.py:158-258](), [src/parlant/core/relationships.py:218-245]()

---

# Page: Journey System

# Journey System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/parlant/api/journeys.py](src/parlant/api/journeys.py)
- [src/parlant/core/app_modules/journeys.py](src/parlant/core/app_modules/journeys.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_backtrack_check.py](src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_backtrack_check.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_backtrack_node_selection.py](src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_backtrack_node_selection.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_next_step_selection.py](src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_next_step_selection.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_node_selection_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_node_selection_batch.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/entity_cq.py](src/parlant/core/entity_cq.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/journeys.py](src/parlant/core/journeys.py)
- [src/parlant/core/services/indexing/journey_reachable_nodes_evaluation.py](src/parlant/core/services/indexing/journey_reachable_nodes_evaluation.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_journeys.py](tests/api/test_journeys.py)
- [tests/core/common/engines/alpha/steps/capabilities.py](tests/core/common/engines/alpha/steps/capabilities.py)
- [tests/core/common/engines/alpha/steps/guidelines.py](tests/core/common/engines/alpha/steps/guidelines.py)
- [tests/core/common/engines/alpha/steps/journeys.py](tests/core/common/engines/alpha/steps/journeys.py)
- [tests/core/stable/engines/alpha/features/baseline/capabilities.feature](tests/core/stable/engines/alpha/features/baseline/capabilities.feature)
- [tests/core/stable/engines/alpha/features/baseline/journeys.feature](tests/core/stable/engines/alpha/features/baseline/journeys.feature)
- [tests/core/stable/engines/alpha/test_journey_node_selection.py](tests/core/stable/engines/alpha/test_journey_node_selection.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/core/stable/test_entity_cq.py](tests/core/stable/test_entity_cq.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



## Overview

The Journey System implements adaptive state machines for multi-turn Standard Operating Procedures (SOPs). Journeys define directed graphs of conversation steps (nodes) connected by conditional or unconditional transitions (edges). The system dynamically projects journey graphs into transient guidelines that participate in the standard guideline matching pipeline, enabling journeys to adapt to non-linear customer interactions while maintaining structured workflow guidance.

In recent versions, journey **activation conditions** have been renamed to **triggers** [CHANGELOG.md:18-18]().

---

## Core Data Model

### Journey Graph Structure

Journeys are stored as directed graphs with three entity types:

**Journey Graph Entities:**
```mermaid
graph TB
    J["Journey"]
    N1["JourneyNode"]
    N2["JourneyNode"]
    E["JourneyEdge"]
    
    J -->|"root_id: JourneyNodeId"| N1
    J -->|"triggers: Sequence[GuidelineId]"| CG["Trigger Guidelines"]
    N1 -->|"source"| E
    E -->|"target"| N2
    N1 -.->|"action: Optional[str]<br/>tools: Sequence[ToolId]<br/>metadata: Mapping"| N1
    E -.->|"condition: Optional[str]<br/>metadata: Mapping"| E
```

**Sources:** [src/parlant/core/journeys.py:59-98]()

| Class | Storage Location | Key Fields | ID Format |
|-------|------------------|------------|-----------|
| `Journey` | `JourneyStore.read_journey` | `id`, `root_id`, `triggers`, `title` | `JourneyId` (string) |
| `JourneyNode` | `JourneyStore.read_node` | `id`, `action`, `tools`, `metadata` | `JourneyNodeId` (string) |
| `JourneyEdge` | `JourneyStore.read_edge` | `id`, `source`, `target`, `condition` | `JourneyEdgeId` (string) |

**Sources:** [src/parlant/core/journeys.py:59-98](), [src/parlant/core/journeys.py:121-252]()

---

## Journey-Guideline Projection Mechanism

### JourneyGuidelineProjection

The `JourneyGuidelineProjection` class dynamically converts journey graphs into transient guidelines. This projection happens on every request where a journey is active, allowing journey nodes to participate in the standard guideline matching pipeline.

**Projection Process:**
```mermaid
graph TB
    subgraph Input["Input: Journey Graph"]
        JDoc["Journey<br/>(root_id, triggers)"]
        Nodes["JourneyNode[]<br/>(action, tools, metadata)"]
        Edges["JourneyEdge[]<br/>(source, target, condition)"]
    end
    
    subgraph Projection["JourneyGuidelineProjection.project_journey_to_guidelines()"]
        BFS["BFS Traversal<br/>from root_id"]
        Index["Assign index<br/>to each node"]
        Format["format_journey_node_guideline_id<br/>(node_id, edge_id)"]
        Build["Build Guideline<br/>with journey_node metadata"]
    end
    
    subgraph Output["Output: Transient Guidelines"]
        TG1["Guideline<br/>id='journey_node:n1:e1'<br/>metadata.journey_node.follow_ups"]
        TG2["Guideline<br/>id='journey_node:n2:e2'<br/>metadata.journey_node.index"]
    end
    
    JDoc --> BFS
    Nodes --> BFS
    Edges --> BFS
    
    BFS --> Index
    Index --> Format
    Format --> Build
    
    Build --> TG1
    Build --> TG2
```

**Sources:** [src/parlant/core/journey_guideline_projection.py:29-151](), [src/parlant/core/engines/alpha/guideline_matching/generic/common.py:116-118]()

### Projected Guideline Structure

Each journey node becomes a transient `Guideline`:

```python
# Created by JourneyGuidelineProjection
Guideline(
    id=format_journey_node_guideline_id(node.id, edge.id),  # "journey_node:n123:e456"
    content=GuidelineContent(
        condition=edge.condition or "",  # Edge condition (trigger), if any
        action=node.action,              # Node action
        description=node.description,
    ),
    tags=list(journey.tags),  # Journey's custom tags
    metadata={
        "journey_node": {
            "journey_id": journey_id,
            "index": "1",  # Traversal order
            "follow_ups": ["journey_node:next:edge_id"],  # Outgoing edges
            "labels": node.labels,
        }
    },
)
```

**Sources:** [src/parlant/core/journey_guideline_projection.py:59-110](), [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_next_step_selection.py:122-127]()

### Journey Trigger Guidelines

Journey activation uses persistent trigger guidelines stored in `GuidelineStore`:

**Trigger Guideline Creation:**
```mermaid
sequenceDiagram
    participant SDK as Agent.create_journey()
    participant JS as JourneyStore
    participant GS as GuidelineStore
    participant Eval as BehavioralChangeEvaluator
    
    SDK->>JS: create_journey(triggers=["str1", "str2"])
    
    loop For each trigger string
        JS->>GS: create_guideline(condition=str, action=None)
        GS->>Eval: evaluate properties
        Eval-->>GS: {continuous, customer_dependent_action_data}
        GS-->>JS: GuidelineId
        JS->>JS: Tag with Tag.for_journey_id(journey.id)
    end
    
    JS-->>SDK: Journey with triggers=[GuidelineId, ...]
```

**Sources:** [src/parlant/core/journeys.py:88-99](), [tests/sdk/test_journeys.py:79-102](), [tests/sdk/test_journeys.py:104-129]()

---

## Journey States and Transitions

### Creating States (Nodes)

Journey states are created via the SDK by transitioning from existing nodes:

```python
# Example from SDK
transition = await journey.initial_state.transition_to(
    chat_state="ask if customer wants breakfast"
)
```

**Sources:** [src/parlant/sdk.py:1069-1108](), [tests/sdk/test_journeys.py:183-189]()

### Tool States and Reevaluation

Tool states execute tools and trigger reevaluation:

```python
@tool
def check_balance(context: ToolContext) -> ToolResult:
    return ToolResult(data={"balance": 1000})

transition = await node.transition_to(
    tool_instruction="check customer account balance",
    tool_state=[check_balance]
)
```

This creates a `REEVALUATION` relationship: when the tool executes, the journey re-evaluates its current position.

**Sources:** [src/parlant/sdk.py:1100-1108](), [tests/sdk/test_journeys.py:160-172]()

---

## Journey Activation and Navigation

### AlphaEngine Journey Processing Pipeline

Journey processing integrates into the standard guideline matching flow:

**Journey Activation Flow:**
```mermaid
graph TB
    Msg["Customer Message"] --> Load["AlphaEngine._load_context()"]
    Load --> LoadJ["Load journeys with agent tags"]
    LoadJ --> MatchCond["GuidelineMatcher<br/>match trigger guidelines"]
    
    MatchCond -->|"Trigger matched"| ActJ["Active Journey identified"]
    ActJ --> Proj["JourneyGuidelineProjection<br/>.project_journey_to_guidelines()"]
    
    Proj --> TGLs["Transient Guidelines<br/>(journey nodes)"]
    TGLs --> Combine["Combine with regular guidelines"]
```

**Sources:** [src/parlant/core/entity_cq.py:118-154](), [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_node_selection_batch.py:1-40]()

### Adaptive Node Selection via JourneyNodeSelectionBatch

The `GenericJourneyNodeSelectionBatch` implements intelligent navigation. It can backtrack, stay at the current node, or advance based on conversation context.

**Node Selection Decision Tree:**
```mermaid
graph TB
    Batch["GenericJourneyNodeSelectionBatch.match()"] --> Back["JourneyBacktrackCheck"]
    
    Back -->|"backtrack_necessary=true"| BackSel["JourneyBacktrackNodeSelection"]
    Back -->|"backtrack_necessary=false"| NextSel["JourneyNextStepSelection"]
    
    BackSel --> LLM1["SchematicGenerator<br/>JourneyBacktrackNodeSelectionSchema"]
    NextSel --> LLM2["SchematicGenerator<br/>JourneyNextStepSelectionSchema"]
    
    LLM1 --> Result["GuidelineMatch[]"]
    LLM2 --> Result
```

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_node_selection_batch.py:84-250](), [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_backtrack_node_selection.py:23-26]()

### Node Selection Schemas

**JourneyNextStepSelectionSchema:**
```python
class JourneyNextStepSelectionSchema(DefaultBaseModel):
    journey_continues: bool
    current_step_completed_rationale: str
    current_step_completed: bool
    next_step_rationale: str
    applied_condition_id: str
```

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_next_step_selection.py:43-49]()

---

## Multi-Turn SOP Capabilities

### Non-Linear Navigation

Journeys are adaptive state machines. The system can:

| Feature | Implementation | Use Case |
|---------|---------------|----------|
| **Backtracking** | `JourneyBacktrackNodeSelection` | Customer changes mind about earlier choice [tests/core/stable/engines/alpha/features/baseline/journeys.feature:66-79]() |
| **State Skipping** | `JourneyReachableNodesEvaluator` | Customer volunteers information early [tests/core/stable/engines/alpha/features/baseline/journeys.feature:51-65]() |
| **Auto-Advancing** | Tool execution logic | Journey moves to next step after tool runs [CHANGELOG.md:61-62]() |

---

## Relationship System Integration

### Journey Relationships

Journeys participate in the relationship system via `Tag.for_journey_id()` tags. The `RelationalResolver` applies these relationships during resolution.

**Relationship Behavior:**

| Relationship | Effect on Journey |
|--------------|------------------|
| `PRIORITY` (J1 → J2) | J2's node guidelines are deprioritized [tests/core/stable/engines/alpha/test_relational_resolver.py:184-214]() |
| `DEPENDENCY` (G → J) | Guideline G only active if Journey J is active [tests/core/stable/engines/alpha/features/baseline/journeys.feature:94-104]() |
| `REEVALUATION` (J → Tool) | Journey re-evaluates after Tool execution [tests/sdk/test_journeys.py:160-176]() |

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:112-130](), [src/parlant/core/relationships.py:47-53]()

### Relational Resolver Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'I want to reset my password'"]
    end

    subgraph "Code Entity Space"
        GM["GuidelineMatcher"]
        RR["RelationalResolver"]
        JGP["JourneyGuidelineProjection"]
        RS["RelationshipStore"]
    end

    UserMsg --> GM
    GM -->|"Matched Triggers"| JGP
    JGP -->|"Transient Guidelines"| RR
    RS -->|"Relationships"| RR
    RR -->|"Final Matches"| Final["AlphaEngine Response Generation"]
```

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:15-34](), [src/parlant/core/entity_cq.py:118-154]()

---

## Summary

The Journey System provides:

1. **State Machine Structure:** Nodes and edges define conversation flows [src/parlant/core/journeys.py:59-85]().
2. **Dynamic Projection:** Converts graphs into guidelines on-the-fly [src/parlant/core/journey_guideline_projection.py:59-110]().
3. **Adaptive Navigation:** Handles backtracking and skipping via LLM evaluation [src/parlant/core/engines/alpha/guideline_matching/generic/journey/journey_node_selection_batch.py:84-250]().
4. **Relational Control:** Journeys interact with the priority and dependency system [src/parlant/core/engines/alpha/relational_resolver.py:112-130]().

---

# Page: Context Variables & Glossary

# Context Variables & Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/agents.py](src/parlant/api/agents.py)
- [src/parlant/api/context_variables.py](src/parlant/api/context_variables.py)
- [src/parlant/api/customers.py](src/parlant/api/customers.py)
- [src/parlant/api/glossary.py](src/parlant/api/glossary.py)
- [src/parlant/core/app_modules/glossary.py](src/parlant/core/app_modules/glossary.py)
- [src/parlant/core/glossary.py](src/parlant/core/glossary.py)
- [tests/adapters/db/test_chroma.py](tests/adapters/db/test_chroma.py)
- [tests/api/test_agents.py](tests/api/test_agents.py)
- [tests/api/test_context_variables.py](tests/api/test_context_variables.py)
- [tests/api/test_customers.py](tests/api/test_customers.py)
- [tests/api/test_glossary.py](tests/api/test_glossary.py)
- [tests/sdk/test_customers.py](tests/sdk/test_customers.py)
- [tests/sdk/test_glossary.py](tests/sdk/test_glossary.py)
- [tests/sdk/test_variables.py](tests/sdk/test_variables.py)

</details>



This page explains two key mechanisms for providing dynamic, domain-specific context to agents during conversation processing: **Context Variables** for structured data injection and **Glossary Terms** for semantic grounding in domain terminology.

For information about how context influences guideline behavior, see [Guidelines & Relationship System](). For journey-specific context, see [Journey System]().

---

## Overview

Context variables and glossary terms serve different but complementary purposes in Parlant's context engineering layer:

- **Context Variables**: Structured, scoped key-value data that provides runtime state to agents, tools, and message generators. Values are explicitly retrieved by key.
- **Glossary Terms**: Domain-specific terminology with semantic search capabilities that helps agents ground their responses in consistent language.

Both mechanisms support tag-based scoping (agent-specific, customer-specific, or global) and are loaded dynamically during engine processing based on the active agent and session context.

---

## Context Variables

### Data Model

Context variables consist of two primary entities: the variable definition and its stored values.

**Variable Definition** [src/parlant/core/context_variables.py:45-57]():

```python
ContextVariable
├── id: ContextVariableId
├── name: str
├── description: str
├── tags: Sequence[TagId]
├── freshness_rules: str | None
└── tool_id: ToolId | None
```

**Variable Values** [src/parlant/core/context_variables.py:80-84]():

```python
ContextVariableValue
├── variable_id: ContextVariableId
├── key: str (e.g., customer_id, tag_id)
├── value: JSONSerializable
├── creation_utc: datetime
└── update_utc: datetime
```

The `key` field determines the scope:
- Customer-scoped: `key = "customer:<customer_id>"` [src/parlant/core/entity_cq.py:221-221]()
- Tag-scoped: `key = "tag:<tag_id>"` [src/parlant/core/entity_cq.py:222-222]()
- Global: `key = "global"` [src/parlant/core/entity_cq.py:223-223]()

**Sources:** [src/parlant/core/context_variables.py:1-130](), [src/parlant/api/context_variables.py:126-142]()

---

### Scoping and Resolution

#### Context Variable Scoping Diagram

```mermaid
graph TB
    subgraph "Variable Definition Layer"
        VarDef["ContextVariable<br/>id, name, description"]
        VarDef --> Tags["tags: [tag1, tag2, ...]"]
    end
    
    subgraph "Value Storage Layer"
        Store["ContextVariableStore"]
        Store --> GlobalVal["key='global'<br/>value: {...}"]
        Store --> TagVal["key='tag:xyz'<br/>value: {...}"]
        Store --> CustVal["key='customer:abc'<br/>value: {...}"]
    end
    
    subgraph "Resolution at Runtime"
        Agent["Agent<br/>(has tags)"]
        Session["Session<br/>(has customer_id)"]
        
        Agent --> EntityQueries["EntityQueries.<br/>find_context_variables_for_context()"]
        Session --> EntityQueries
        
        EntityQueries --> FilterByTags["Filter variables by:<br/>- agent tags<br/>- global (empty tags)<br/>- agent's assigned tags"]
        FilterByTags --> LoadValues["For each variable,<br/>read_context_variable_value()"]
        
        LoadValues --> PriorityLookup["Priority order:<br/>1. customer:X<br/>2. tag:Y<br/>3. global"]
        PriorityLookup --> FinalValue["(ContextVariable,<br/>ContextVariableValue)"]
    end
    
    VarDef -.->|defines| Store
    Tags -.->|used in| FilterByTags
    Store -.->|queries| LoadValues
```

**Resolution Logic** [src/parlant/core/entity_cq.py:209-229]():

1. Find all variables matching agent scope (agent tags, global tags, or assigned agent tags) [src/parlant/core/entity_cq.py:209-215]()
2. For each variable, attempt to read value with priority:
   - Customer-specific key first [src/parlant/core/entity_cq.py:221-221]()
   - Tag-specific keys next [src/parlant/core/entity_cq.py:222-222]()
   - Global fallback [src/parlant/core/entity_cq.py:223-223]()

**Sources:** [src/parlant/core/entity_cq.py:209-236](), [src/parlant/core/context_variables.py:45-130]()

---

### Storage and Persistence

Context variables use a dual-storage approach within the `ContextVariableStore` [src/parlant/core/context_variables.py:146-187]():

| Component | Storage Type | Purpose |
|-----------|-------------|---------|
| Variable definitions | `ContextVariableDocumentStore` | JSON document store for metadata [src/parlant/core/context_variables.py:236-241]() |
| Variable values | Same document store | Separate collection for values [src/parlant/core/context_variables.py:242-247]() |
| Tag associations | `ContextVariableTagAssociationDocument` | Many-to-many variable-tag mapping [src/parlant/core/context_variables.py:248-253]() |

**Store Interface** [src/parlant/core/context_variables.py:86-144]():

Key methods:
- `create_variable()` - Define new variable [src/parlant/core/context_variables.py:87-95]()
- `update_variable()` - Modify metadata [src/parlant/core/context_variables.py:97-101]()
- `update_value()` - Set value for specific key (customer/tag/global) [src/parlant/core/context_variables.py:114-119]()
- `read_value()` - Retrieve value for specific key [src/parlant/core/context_variables.py:121-125]()
- `list_variables(tags)` - Find variables by tag filter [src/parlant/core/context_variables.py:107-109]()

**Sources:** [src/parlant/core/context_variables.py:86-187](), [src/parlant/api/context_variables.py:126-142]()

---

### Usage in Engine Processing

#### Context Variable Lifecycle in AlphaEngine

```mermaid
graph TB
    Start["AlphaEngine.process()"]
    Start --> LoadContext["_load_context()<br/>[engine.py:416-466]"]
    LoadContext --> InitResp["_initialize_response_state()<br/>[engine.py:468-484]"]
    
    InitResp --> LoadVars["_load_context_variables()<br/>[engine.py:1009-1026]"]
    LoadVars --> EntityQ["EntityQueries.<br/>find_context_variables_for_context()"]
    EntityQ --> ReadVals["For each variable:<br/>EntityQueries.<br/>read_context_variable_value()"]
    
    ReadVals --> StoreInState["context.state.context_variables =<br/>[(ContextVariable, ContextVariableValue), ...]"]
    
    StoreInState --> UsagePhases["Used Throughout Processing"]
    
    UsagePhases --> ToolCalling["ToolCallContext<br/>(context_variables)<br/>[tool_event_generator.py:137]"]
    UsagePhases --> PromptBuild["PromptBuilder<br/>(context_variables)<br/>[prompt_builder.py]"]
    UsagePhases --> Hooks["EngineHooks callbacks<br/>(access via context.state)"]
    
    ToolCalling --> ToolExec["Tools receive variables<br/>via ToolContext"]
    PromptBuild --> LLMPrompt["Variables included in<br/>system/user prompts"]
```

**Loading Phase** [src/parlant/core/engines/alpha/engine.py:1009-1026]():

The engine loads context variables during initialization and stores them as tuples in `ResponseState.context_variables` [src/parlant/core/engines/alpha/engine_context.py:88-88]():

```python
async def _load_context_variables(context):
    # Calls EntityQueries to resolve variables based on agent and customer context
    variables = await entity_queries.find_context_variables_for_context(agent.id)
    # ... resolution logic described above
```

**Usage in Tools** [src/parlant/core/engines/alpha/tool_event_generator.py:228-238]():

Tools receive context variables through `ToolCallContext` [src/parlant/core/engines/alpha/tool_event_generator.py:137-137]():

```python
ToolCallContext(
    agent=context.agent,
    session_id=context.session.id,
    customer_id=context.customer.id,
    context_variables=context.state.context_variables, # Available here
    # ...
)
```

**Sources:** [src/parlant/core/engines/alpha/engine.py:468-484](), [src/parlant/core/engines/alpha/engine.py:1009-1026](), [src/parlant/core/engines/alpha/tool_event_generator.py:92-116]()

---

### Context Variable Utilities

**JSON Serialization** [src/parlant/core/engines/alpha/utils.py:21-33]():

The `context_variables_to_json()` utility converts context variables to a prompt-friendly format:

```python
def context_variables_to_json(
    context_variables: Sequence[tuple[ContextVariable, ContextVariableValue]]
) -> dict[str, JSONSerializable]:
    """Converts context variables to flat JSON dict for prompts."""
    return {var.name: value.value for var, value in context_variables}
```

This is used extensively in prompt construction to inject structured data into LLM contexts.

**Sources:** [src/parlant/core/engines/alpha/utils.py:21-33]()

---

## Glossary Terms

### Data Model

Glossary terms provide semantic grounding for agent responses through domain-specific terminology.

**Term Structure** [src/parlant/core/glossary.py:49-56]():

```python
Term
├── id: TermId
├── creation_utc: datetime
├── name: str
├── description: str
├── synonyms: list[str]
└── tags: list[TagId]
```

Unlike context variables, glossary terms are **not** key-value pairs. They represent concepts with natural language descriptions that are semantically matched against conversation context.

**Sources:** [src/parlant/core/glossary.py:49-66](), [src/parlant/api/glossary.py:139-154]()

---

### Semantic Search and Storage

Glossary terms use vector database storage for semantic similarity matching via the `GlossaryVectorStore` [src/parlant/core/glossary.py:166-193]():

#### Glossary Storage Architecture

```mermaid
graph TB
    subgraph "GlossaryVectorStore"
        Store["GlossaryVectorStore<br/>[glossary.py:166]"]
        Store --> VectorDB["VectorDatabase<br/>(ChromaDB)"]
        Store --> DocDB["DocumentDatabase<br/>(JSON)"]
        
        VectorDB --> Embeddings["Term content embeddings<br/>name + description + synonyms"]
        DocDB --> Metadata["TermDocument<br/>+ TermTagAssociationDocument"]
    end
    
    subgraph "Search Flow"
        Query["Query: conversation context"]
        Query --> Embed["NLPService.get_embedder()"]
        Embed --> Vector["Query embedding"]
        Vector --> Search["VectorDB.search()<br/>similarity scoring"]
        Search --> Filter["Filter by tags<br/>(agent, global)"]
        Filter --> Ranked["Ranked relevant terms"]
    end
    
    subgraph "Usage"
        Ranked --> PromptBuilder["PromptBuilder<br/>includes in system prompt"]
        Ranked --> ToolContext["ToolCallContext<br/>available to tools"]
        PromptBuilder --> LLM["LLM uses terms<br/>for grounded responses"]
    end
```

**Key Methods** [src/parlant/core/glossary.py:74-133]():

- `create_term()` - Add new term, auto-embed [src/parlant/core/glossary.py:76-84]()
- `list_terms(tags)` - Filter by tag scope [src/parlant/core/glossary.py:100-103]()
- `find_relevant_terms(query, available_terms)` - Semantic search within scoped set [src/parlant/core/glossary.py:112-117]()

**Sources:** [src/parlant/core/glossary.py:74-133](), [tests/adapters/db/test_chroma.py:26-30]()

---

### Loading and Refresh Strategy

Glossary terms are loaded initially and **re-evaluated multiple times** during processing as new information becomes available:

**Initial Load** [src/parlant/core/engines/alpha/engine.py:477-480]():

```python
async def _initialize_response_state(context):
    glossary = await _load_glossary_terms(context)
    context.state.glossary_terms.update(glossary)
```

**Re-evaluation Points** [src/parlant/core/engines/alpha/engine.py:616-617](), [669-670](), [711-712]():

1. **After guideline matching** - New guidelines may reference domain terms.
2. **After tool execution** - Tool results may introduce new terminology.
3. **During additional iterations** - Iterative refinement of context.

**Loading Implementation** [src/parlant/core/engines/alpha/engine.py:1050-1065]():

```python
async def _load_glossary_terms(context):
    # Build query from interaction history (last 10 events)
    query = "\n".join(
        event.data.get("message", "") 
        for event in context.interaction.events[-10:] 
        if event.kind == EventKind.MESSAGE
    )
    
    return await entity_queries.find_glossary_terms_for_context(
        agent_id=context.agent.id,
        query=query
    )
```

**EntityQueries Implementation** [src/parlant/core/entity_cq.py:286-302]():

```python
async def find_glossary_terms_for_context(agent_id, query):
    # Gather terms from agent scope, global scope, and agent's tags
    agent_terms = await glossary_store.list_terms(tags=[Tag.for_agent_id(agent_id).id])
    global_terms = await glossary_store.list_terms(tags=[])
    # ...
    # Semantic search within the aggregated scoped set
    return await glossary_store.find_relevant_terms(query, list(all_terms))
```

**Sources:** [src/parlant/core/engines/alpha/engine.py:477-480](), [src/parlant/core/engines/alpha/engine.py:1050-1065](), [src/parlant/core/entity_cq.py:286-302]()

---

## API Endpoints

### Context Variables API

**Base Path:** `/context-variables` [src/parlant/api/context_variables.py:43]()

| Method | Endpoint | Operation | Description |
|--------|----------|-----------|-------------|
| POST | `/context-variables` | `create_variable` | Create definition [src/parlant/api/context_variables.py:270-281]() |
| GET | `/context-variables` | `list_variables` | List definitions [src/parlant/api/context_variables.py:321-332]() |
| GET | `/context-variables/{variable_id}` | `read_variable` | Get definition + values [src/parlant/api/context_variables.py:353-366]() |
| PATCH | `/context-variables/{variable_id}/values/{key}` | `update_value` | Set scoped value [src/parlant/api/context_variables.py:471-487]() |

**Sources:** [src/parlant/api/context_variables.py:270-515](), [tests/api/test_context_variables.py:41-59]()

### Glossary API

**Base Path:** `/terms` [src/parlant/api/glossary.py:29]()

| Method | Endpoint | Operation | Description |
|--------|----------|-----------|-------------|
| POST | `/terms` | `create_term` | Create term [src/parlant/api/glossary.py:216-231]() |
| GET | `/terms` | `list_terms` | List terms [src/parlant/api/glossary.py:269-281]() |
| PATCH | `/terms/{term_id}` | `update_term` | Update term content [src/parlant/api/glossary.py:328-343]() |

**Sources:** [src/parlant/api/glossary.py:216-390](), [tests/api/test_glossary.py:23-47]()

---

## Comparison: Context Variables vs. Glossary Terms

| Aspect | Context Variables | Glossary Terms |
|--------|------------------|----------------|
| **Data Type** | Structured key-value (JSON) | Natural language definitions |
| **Retrieval** | Explicit by key with scoping | Semantic search by relevance |
| **Storage** | Document database | Vector database + document |
| **Mutability** | Values frequently updated | Terms relatively static |
| **Primary Use** | Runtime state, configuration | Terminology grounding |

**Sources:** [src/parlant/core/context_variables.py](), [src/parlant/core/glossary.py](), [src/parlant/core/entity_cq.py]()

---

# Page: Tool & Service Integration

# Tool & Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/services/tools/mcp_service.py](src/parlant/core/services/tools/mcp_service.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/services/tools/service_registry.py](src/parlant/core/services/tools/service_registry.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [tests/core/stable/engines/alpha/test_mcp.py](tests/core/stable/engines/alpha/test_mcp.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_mcp_client.py](tests/core/stable/services/tools/test_mcp_client.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/stable/test_capability_vector_store.py](tests/core/stable/test_capability_vector_store.py)

</details>



## Purpose and Scope

This document provides an overview of Parlant's tool integration system, which enables agents to interact with external capabilities and workflows. Tools extend agent functionality by allowing them to query databases, call APIs, execute workflows, and perform actions beyond text generation.

This overview covers:
- The role of tools in the Parlant architecture
- Core tool abstractions and data structures
- High-level architecture of service integration
- How tools connect to the guideline system

For detailed information on specific topics:
- **Tool calling mechanics and execution flow**: See page [Tool Calling System](#6.1)
- **Specific service provider implementations**: See page [Service Types & Providers](#6.2)
- **Creating and implementing custom tools**: See page [Implementing Tool Services](#6.3)

## Role of Tools in Parlant

Tools serve as Parlant's integration layer with external systems. Unlike traditional LLM tool calling where tools are always available in the prompt, Parlant associates tools with specific guidelines. A tool becomes available only when its associated guideline matches the current conversational context.

This conditional availability prevents false-positive tool invocations and keeps the context focused. For example, a `book_flight` tool is only considered when a guideline about flight booking matches, rather than being permanently present in every prompt.

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:125-127]()
- [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:166-177]()

## System Architecture

### High-Level Architecture

The tool integration system consists of layers that separate concerns between definition, registration, discovery, and execution. Parlant supports multiple service types, including OpenAPI, SDK-based Plugins, and the Model Context Protocol (MCP).

```mermaid
graph TB
    subgraph "Definition Layer (Code Entity Space)"
        SDK["@tool Decorator<br/>plugins.py"]
        OpenAPI["OpenAPI Spec<br/>openapi.py"]
        MCP["MCP Protocol<br/>mcp_service.py"]
        Local["LocalToolService<br/>tools.py"]
    end
    
    subgraph "Service Layer"
        PluginServer["PluginServer<br/>FastAPI HTTP server"]
        PluginClient["PluginClient<br/>HTTP client"]
        OpenAPIClient["OpenAPIClient<br/>aiopenapi3 wrapper"]
        MCPToolClient["MCPToolClient<br/>mcp_service.py"]
        LocalToolService["LocalToolService<br/>in-process"]
    end
    
    subgraph "Registry Layer"
        ServiceRegistry["ServiceDocumentRegistry<br/>service_registry.py"]
        ToolService["ToolService<br/>abstract interface"]
    end
    
    subgraph "Execution Layer"
        ToolCaller["ToolCaller<br/>tool_caller.py"]
        ToolEventGenerator["ToolEventGenerator<br/>tool_event_generator.py"]
    end
    
    SDK --> PluginServer
    PluginServer --> PluginClient
    OpenAPI --> OpenAPIClient
    MCP --> MCPToolClient
    Local --> LocalToolService
    
    PluginClient -.implements.-> ToolService
    OpenAPIClient -.implements.-> ToolService
    MCPToolClient -.implements.-> ToolService
    LocalToolService -.implements.-> ToolService
    
    ToolService --> ServiceRegistry
    ServiceRegistry --> ToolCaller
    ToolCaller --> ToolEventGenerator
```

**Key architectural principles:**

1. **Decoupled definition from execution**: Tools can be defined via Python decorators, OpenAPI specs, or MCP protocol, but all execute through the same `ToolService` interface [src/parlant/core/tools.py:347-373]().
2. **Service registry pattern**: The `ServiceDocumentRegistry` provides unified discovery and persistence across heterogeneous service types [src/parlant/core/services/tools/service_registry.py:125-154]().
3. **Guideline-based activation**: Tools are associated with guidelines, ensuring they are only called when contextually relevant [src/parlant/core/engines/alpha/tool_event_generator.py:145-148]().

**Sources:**
- [src/parlant/core/tools.py:347-373]()
- [src/parlant/core/services/tools/plugins.py:510-530]()
- [src/parlant/core/services/tools/service_registry.py:125-154]()
- [src/parlant/core/services/tools/mcp_service.py:141-163]()

### Integration with Engine Processing

Tools integrate into the AlphaEngine's processing loop. The `ToolEventGenerator` manages the transition from matched guidelines to executed tool events.

```mermaid
graph LR
    Match["Guideline Match<br/>GuidelineMatch"]
    Resolve["Relationship Resolution<br/>RelationalResolver"]
    Infer["Tool Inference<br/>ToolCaller.infer_tool_calls"]
    Execute["Tool Execution<br/>ToolCaller.execute_tool_calls"]
    
    Match --> Resolve
    Resolve --> Infer
    Infer --> Execute
    Execute -.ToolResult.-> Resolve
```

When guidelines match:
1. `ToolEventGenerator` creates a `ToolPreexecutionState` [src/parlant/core/engines/alpha/tool_event_generator.py:92-116]().
2. `ToolCaller` infers which tools to call based on `tool_enabled_guideline_matches` [src/parlant/core/engines/alpha/tool_event_generator.py:137-148]().
3. Tools execute via `ToolCaller.execute_tool_calls`, returning `ToolResult` objects [src/parlant/core/engines/alpha/tool_event_generator.py:172-175]().
4. Tool results can inject `TransientGuideline` objects, potentially triggering behavior re-evaluation [src/parlant/core/tools.py:183-184]().

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:92-175]()
- [src/parlant/core/tools.py:183-184]()

## Core Abstractions

### Tool Schema

The `Tool` dataclass defines a tool's interface independently of its implementation:

```mermaid
graph TB
    Tool["Tool (Code Entity)<br/>src/parlant/core/tools.py:252"]
    
    Tool --> Name["name: str"]
    Tool --> Desc["description: str"]
    Tool --> Params["parameters: dict<br/>ToolParameterDescriptor"]
    Tool --> Req["required: list[str]"]
    Tool --> Conseq["consequential: bool"]
    Tool --> Overlap["overlap: ToolOverlap"]
```

The `parameters` dictionary maps parameter names to tuples containing a `ToolParameterDescriptor` (type info, enums, descriptions) and `ToolParameterOptions` (execution-specific settings).

**Sources:** [src/parlant/core/tools.py:252-282]()

### Tool Context

Every tool execution receives a `ToolContext` providing access to the current conversational context and allowing direct emissions to the session.

| Field / Method | Purpose |
|----------------|---------|
| `agent_id`, `session_id`, `customer_id` | Identifiers for the current context [src/parlant/core/tools.py:102-104]() |
| `emit_message(message)` | Directly send a message to the user [src/parlant/core/tools.py:110-114]() |
| `emit_status(status, data)` | Update the session status (e.g., "processing") [src/parlant/core/tools.py:117-124]() |
| `plugin_data` | Service-specific configuration data [src/parlant/core/tools.py:105]() |

**Sources:** [src/parlant/core/tools.py:83-131]()

### Tool Result

Tools return `ToolResult` objects containing data and control directives.

| Field | Purpose |
|-------|---------|
| `data` | Main output seen by the agent [src/parlant/core/tools.py:166-168]() |
| `metadata` | Frontend-only information, invisible to the agent [src/parlant/core/tools.py:169-172]() |
| `control` | Session mode (`auto`/`manual`) and result lifespan [src/parlant/core/tools.py:174-175]() |
| `guidelines` | `TransientGuideline` objects for dynamic behavior modification [src/parlant/core/tools.py:183-184]() |

**Sources:** [src/parlant/core/tools.py:162-201]()

## Service Types Overview

Parlant supports several tool integration methods via the `ToolService` interface.

### Service Type Comparison

| Service Type | Implementation Class | Protocol | Description |
|--------------|----------------------|----------|-------------|
| **SDK (Plugin)** | `PluginClient` | HTTP/REST | Python functions decorated with `@tool` [src/parlant/core/services/tools/plugins.py:814]() |
| **MCP** | `MCPToolClient` | MCP | Connects to Model Context Protocol servers [src/parlant/core/services/tools/mcp_service.py:141]() |
| **OpenAPI** | `OpenAPIClient` | REST | Generates tools from OpenAPI/Swagger specs [src/parlant/core/services/tools/openapi.py:53]() |
| **Local** | `LocalToolService` | In-process | Directly imports Python modules [src/parlant/core/tools.py:387]() |

For detailed information on each service type, see **page [Service Types & Providers](#6.2)**.

**Sources:**
- [src/parlant/core/services/tools/plugins.py:814]()
- [src/parlant/core/services/tools/mcp_service.py:141]()
- [src/parlant/core/services/tools/openapi.py:53]()
- [src/parlant/core/tools.py:387]()

## Tool Execution Flow

The `ToolCaller` manages the lifecycle of a tool call, from argument inference to execution.

1. **Batching**: Tools are grouped into `ToolCallBatch` objects based on their `ToolOverlap` strategy [tests/core/stable/engines/alpha/test_tool_caller.py:32-34]().
2. **Inference**: The engine uses an LLM to fill tool arguments based on the `interaction_history` and `ToolParameterDescriptor` [src/parlant/core/engines/alpha/tool_event_generator.py:151-153]().
3. **Validation**: Arguments are validated and normalized [src/parlant/core/services/tools/plugins.py:65-66]().
4. **Execution**: The `ToolService` invokes the underlying function or API [src/parlant/core/engines/alpha/tool_event_generator.py:172-175]().

For comprehensive details on the tool calling process, see **page [Tool Calling System](#6.1)**.

**Sources:**
- [src/parlant/core/engines/alpha/tool_event_generator.py:151-175]()
- [src/parlant/core/services/tools/plugins.py:65-66]()

## Implementing Custom Tools

The recommended way to implement tools is using the `@tool` decorator.

```python
from parlant.core.services.tools.plugins import tool
from parlant.core.tools import ToolContext, ToolResult

@tool
async def get_weather(context: ToolContext, city: str) -> ToolResult:
    """Provides the current weather for a city."""
    # Logic to fetch weather
    return ToolResult(data={"temp": 22, "unit": "Celsius"})
```

### Key Features
- **Type Safety**: Parlant infers schema from Python type hints [src/parlant/core/services/tools/plugins.py:154-180]().
- **Documentation**: Docstrings are used as tool descriptions for the LLM [src/parlant/core/services/tools/plugins.py:461-471]().
- **Transient Guidelines**: Tools can return logic that the agent must follow immediately after execution [src/parlant/core/tools.py:143-160]().

For a full guide on implementing tools, see **page [Implementing Tool Services](#6.3)**.

**Sources:**
- [src/parlant/core/services/tools/plugins.py:154-180]()
- [src/parlant/core/services/tools/plugins.py:461-471]()
- [src/parlant/core/tools.py:143-160]()

---

# Page: Tool Calling System

# Tool Calling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py](src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py)
- [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py](src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py)
- [src/parlant/core/engines/alpha/tool_calling/tool_caller.py](src/parlant/core/engines/alpha/tool_calling/tool_caller.py)
- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [tests/core/common/engines/alpha/steps/events.py](tests/core/common/engines/alpha/steps/events.py)
- [tests/core/common/engines/alpha/steps/tools.py](tests/core/common/engines/alpha/steps/tools.py)
- [tests/core/stable/engines/alpha/features/baseline/tools.feature](tests/core/stable/engines/alpha/features/baseline/tools.feature)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/unstable/engines/alpha/features/baseline/glossary.feature](tests/core/unstable/engines/alpha/features/baseline/glossary.feature)
- [tests/core/unstable/engines/alpha/features/baseline/tools.feature](tests/core/unstable/engines/alpha/features/baseline/tools.feature)
- [tests/tool_utilities.py](tests/tool_utilities.py)

</details>



This page describes how Parlant's AlphaEngine infers which tools to call based on matched guidelines and conversation context, how it validates tool arguments, and how it executes those calls. The `ToolCaller` class orchestrates batching strategies to handle tools with overlapping functionality, validates parameters using LLM-based reasoning, and provides detailed feedback about missing or invalid data.

For information about defining tools and implementing tool services, see [Implementing Tool Services](#6.3). For details on service types and providers, see [Service Types & Providers](#6.2).

---

## Overview of the Tool Calling Pipeline

The tool calling pipeline operates within AlphaEngine's processing loop. When guidelines associated with tools are matched, the system determines which tools should be called, with what arguments, and executes them to gather information or perform actions.

**Tool Calling Pipeline Architecture**

```mermaid
graph TB
    GuidelineMatching["GuidelineMatcher<br/>Matched Guidelines"]
    ToolCaller["ToolCaller<br/>infer_tool_calls()"]
    Batcher["ToolCallBatcher<br/>create_batches()"]
    
    subgraph BatchProcessing["Batch Processing"]
        SingleBatch["SingleToolBatch<br/>(Independent tools)"]
        OverlapBatch["OverlappingToolsBatch<br/>(Tools with shared functionality)"]
    end
    
    SchemaGen["SchematicGenerator<br/>LLM Inference"]
    
    subgraph Evaluation["Evaluation"]
        ArgValidation["Argument Validation<br/>ValidationStatus"]
        MissingData["MissingToolData Collection"]
        InvalidData["InvalidToolData Collection"]
    end
    
    Execution["ToolCaller<br/>execute_tool_calls()"]
    ServiceRegistry["ServiceRegistry<br/>Lookup & Call"]
    ToolResults["ToolCallResult[]<br/>Results with metadata"]
    
    GuidelineMatching --> ToolCaller
    ToolCaller --> Batcher
    Batcher --> SingleBatch
    Batcher --> OverlapBatch
    
    SingleBatch --> SchemaGen
    OverlapBatch --> SchemaGen
    
    SchemaGen --> ArgValidation
    ArgValidation --> MissingData
    ArgValidation --> InvalidData
    
    ArgValidation --> Execution
    Execution --> ServiceRegistry
    ServiceRegistry --> ToolResults
    
    ToolResults --> MessageGen["MessageGenerator<br/>(Response Phase)"]
```

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:160-173](), [src/parlant/core/engines/alpha/tool_event_generator.py:118-155](), [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:150-161]()

---

## Tool Call Inference Process

The `ToolCaller` class orchestrates the entire tool calling workflow. It receives a `ToolCallContext` containing the agent configuration, matched guidelines with associated tools, interaction history, and context variables.

### ToolCaller Core Methods

| Method | Purpose |
|--------|---------|
| `infer_tool_calls()` | Main entry point: creates batches, processes them, aggregates insights |
| `execute_tool_calls()` | Executes validated tool calls via service registry |
| `_run_tool()` | Individual tool execution with error handling |

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:174-188](), [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:312-329](), [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:251-310]()

### Tool Call Context Structure

The `ToolCallContext` dataclass ([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:126-136]()) contains:

- `agent`: Agent configuration and identity
- `session_id` / `customer_id`: Session context
- `context_variables`: Dynamic runtime state
- `interaction_history`: Recent events (messages, tool calls)
- `terms`: Glossary definitions
- `ordinary_guideline_matches`: Guidelines without tools
- `tool_enabled_guideline_matches`: Mapping of guidelines to their associated `ToolId`s
- `journeys`: Active journey states
- `staged_events`: Previously staged tool events in current iteration

### Inference Result

The inference process returns a `ToolCallInferenceResult` ([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:117-123]()) containing:

- `total_duration`: Time taken for all batch processing
- `batch_count`: Number of batches created
- `batch_generations`: LLM generation metadata for each batch
- `batches`: Lists of `ToolCall` objects per batch
- `insights`: Aggregated `ToolInsights` with evaluations, missing data, and invalid data

**Tool Calling Sequence Flow**

```mermaid
sequenceDiagram
    participant Engine as "ToolEventGenerator"
    participant TC as "ToolCaller"
    participant Batcher as "ToolCallBatcher"
    participant Batch as "ToolCallBatch"
    participant SG as "SchematicGenerator"
    participant SR as "ServiceRegistry"
    
    Engine->>TC: "infer_tool_calls(context)"
    TC->>TC: "Resolve tools from ServiceRegistry"
    TC->>Batcher: "create_batches(tools, context)"
    
    Batcher-->>TC: "List[ToolCallBatch]"
    
    loop "For each batch"
        TC->>Batch: "process()"
        Batch->>Batch: "Build prompt with context"
        Batch->>SG: "generate(prompt, schema)"
        SG-->>Batch: "Structured output (tool calls + reasoning)"
        Batch->>Batch: "Validate arguments"
        Batch->>Batch: "Collect missing/invalid data"
        Batch-->>TC: "ToolCallBatchResult"
    end
    
    TC-->>Engine: "ToolCallInferenceResult"
    
    Engine->>TC: "execute_tool_calls(tool_calls)"
    
    loop "For each tool call"
        TC->>SR: "read_tool_service(service_name)"
        SR-->>TC: "ToolService"
        TC->>SR: "call_tool(name, context, arguments)"
        SR-->>TC: "ToolResult"
    end
    
    TC-->>Engine: "List[ToolCallResult]"
```

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:190-249](), [src/parlant/core/engines/alpha/tool_event_generator.py:157-175]()

---

## Batching Strategies

Tools are categorized into batches based on their `ToolOverlap` property and relationship graph.

### Tool Overlap Categories

Tools are marked with one of three overlap modes:

| `ToolOverlap` | Behavior | Batch Type |
|---------------|----------|------------|
| `NONE` | Tool is always evaluated independently | `SingleToolBatch` |
| `ALWAYS` | Tool may reference other tools; evaluated with full context | `SingleToolBatch` (with reference tools) |
| `AUTO` | System checks for `OVERLAP` relationships; groups overlapping tools together | `OverlappingToolsBatch` |

**Sources:** [src/parlant/core/tools.py:59-67](), [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:151-157]()

---

## Single Tool Batch Processing

`SingleToolBatch` ([src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:150-725]()) handles tools that are evaluated independently or that may have dependencies but are processed one at a time.

### Optimization Paths

The batch implements two optimization strategies before falling back to full LLM inference:

#### Optimization 1: Auto-Approve Non-Consequential Tools Without Parameters

Non-consequential tools (read-only, no side effects) with no parameters are automatically approved if not already staged ([src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:200-230]()).

#### Optimization 2: Simplified Inference for Non-Consequential Tools With Parameters

Non-consequential tools with parameters use a simpler schema (`NonConsequentialToolBatchSchema`) that focuses on extracting argument values without deep reasoning about applicability ([src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:233-242]()).

### Consequential Tool Inference

For consequential tools (those with side effects), the batch constructs a comprehensive prompt including:

- **Agent identity** and description
- **Context variables** (dynamic state)
- **Glossary terms** (domain-specific definitions)
- **Interaction history** (adapted events)
- **Matched guidelines** with conditions/actions
- **Tool definition** with parameter descriptions
- **Staged tool calls** (to avoid duplication)
- **Examples** (shots) demonstrating correct inference

**Prompt Construction:** [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:580-724]()

### SingleToolBatchSchema Structure

The LLM generates structured output conforming to `SingleToolBatchSchema` ([src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:118-125]()):

```python
class SingleToolBatchSchema(DefaultBaseModel):
    last_customer_message: Optional[str]
    most_recent_customer_inquiry_or_need: Optional[str]
    most_recent_customer_inquiry_or_need_was_already_resolved: Optional[bool]
    name: str
    subtleties_to_be_aware_of: str
    tool_calls_for_candidate_tool: list[SingleToolBatchToolCallEvaluation]
```

### Argument Evaluation Structure

For each parameter, the LLM provides `SingleToolBatchArgumentEvaluation` ([src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:84-94]()):

- `parameter_name`: The parameter being evaluated
- `valid_invalid_or_missing`: Enum: `ValidationStatus.VALID` / `INVALID` / `MISSING`
- `value_as_string`: Extracted parameter value
- `evaluate_is_it_provided_by_an_acceptable_source`: Reasoning about source validity

**Sources:** [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:84-125]()

---

## Overlapping Tools Batch Processing

`OverlappingToolsBatch` ([src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:100-753]()) handles groups of tools that have overlapping functionality or shared parameters. The LLM evaluates all tools in the batch simultaneously and selects the best fit.

### Key Differences from Single Tool Batch

1. **Multiple tools in one prompt:** All overlapping tools are presented together.
2. **Comparative analysis:** The LLM explicitly compares tools and explains why one is preferred.
3. **Mutual exclusivity:** The system determines if an alternative tool should run instead of the current candidate ([src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:83]()).

### OverlappingToolsBatchSchema

The schema ([src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:88-93]()) includes:

```python
class OverlappingToolsBatchSchema(DefaultBaseModel):
    last_customer_message: Optional[str]
    most_recent_customer_inquiry_or_need: Optional[str]
    most_recent_customer_inquiry_or_need_was_already_resolved: Optional[bool]
    tools_evaluation: list[OverlappingToolsBatchToolEvaluation]
```

Each `OverlappingToolsBatchToolEvaluation` provides an `applicability_rationale` and a boolean `is_applicable` ([src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:80-84]()).

**Sources:** [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:72-93](), [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:120-146]()

---

## Argument Validation and Evaluation

After LLM inference produces structured output, the system validates arguments and collects insights about problematic data.

### Validation Pipeline

**Argument Validation Pipeline**

```mermaid
graph TD
    InferenceOutput["LLM Output:<br/>BatchSchema"]
    
    ExtractEvaluations["Extract<br/>ToolCallEvaluation[]"]
    
    CheckApplicable{"is_applicable &&<br/>!already_staged?"}
    
    ValidateValues["Validate argument values<br/>_validate_argument_value()"]
    
    CheckEnum{"Has enum<br/>constraint?"}
    ValidateEnum["Check value in enum"]
    MarkValid["Mark VALID"]
    MarkInvalid["Mark INVALID<br/>Add to invalid_data"]
    
    CheckRequired{"All required<br/>params valid?"}
    
    CollectMissing["Collect missing parameters<br/>Add to missing_data"]
    
    CreateToolCall["Create ToolCall<br/>with validated arguments"]
    MarkCannotRun["Mark evaluation:<br/>CANNOT_RUN"]
    MarkSkipped["Mark evaluation:<br/>DATA_ALREADY_IN_CONTEXT"]
    
    InferenceOutput --> ExtractEvaluations
    ExtractEvaluations --> CheckApplicable
    
    CheckApplicable -->|"Yes"| ValidateValues
    CheckApplicable -->|"No"| MarkSkipped
    
    ValidateValues --> CheckEnum
    CheckEnum -->|"Yes"| ValidateEnum
    CheckEnum -->|"No"| MarkValid
    
    ValidateEnum -->|"Valid"| MarkValid
    ValidateEnum -->|"Invalid"| MarkInvalid
    
    MarkValid --> CheckRequired
    MarkInvalid --> CheckRequired
    
    CheckRequired -->|"Yes"| CreateToolCall
    CheckRequired -->|"No"| CollectMissing
    CollectMissing --> MarkCannotRun
```

**Sources:** [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:355-524](), [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:236-350]()

### Missing and Invalid Data Collection

When parameters fail validation, the system creates structured feedback:

#### MissingToolData
([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:88-89]()):
- `parameter`: The missing field name.
- `significance`: Why this data is needed.
- `precedence`: Determines order of clarification questions.

#### InvalidToolData
([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:92-94]()):
- `invalid_value`: The value provided that failed validation.

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:78-94]()

---

## Tool Execution

After successful validation, the `ToolCaller` executes tool calls via the `ServiceRegistry`.

### Execution Flow

**Tool Execution Sequence**

```mermaid
sequenceDiagram
    participant TC as "ToolCaller"
    participant SR as "ServiceRegistry"
    participant TS as "ToolService"
    participant Tool as "Actual Tool Function"
    participant Engine as "ToolEventGenerator"
    
    TC->>TC: "execute_tool_calls(context, tool_calls)"
    
    loop "For each ToolCall"
        TC->>SR: "read_tool_service(service_name)"
        SR-->>TC: "ToolService instance"
        
        TC->>TS: "call_tool(tool_name, context, arguments)"
        
        TS->>TS: "Resolve tool function"
        TS->>Tool: "Execute with arguments"
        Tool-->>TS: "Return value"
        
        TS->>TS: "Wrap as ToolResult"
        TS-->>TC: "ToolResult"
        
        TC->>TC: "Create ToolCallResult"
    end
    
    TC-->>Engine: "List[ToolCallResult]"
```

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:312-329](), [src/parlant/core/engines/alpha/tool_event_generator.py:171-175]()

### Tool Result Structure

The `_run_tool()` method ([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:251-310]()) wraps execution results into a `ToolCallResult` which includes the `ToolResult` data, metadata, and control options like `lifespan` and `mode`.

### Error Handling

If a tool execution fails, the system catches the exception, logs it, and returns a `ToolResult` with error details in the metadata, ensuring the engine loop can continue ([src/parlant/core/engines/alpha/tool_calling/tool_caller.py:295-308]()).

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:251-310](), [src/parlant/core/tools.py:163-194]()

---

## Data Structures Summary

### Key Types

| Type | Module | Purpose |
|------|--------|---------|
| `ToolCaller` | [tool_caller.py:160-330]() | Main orchestrator for inference and execution |
| `ToolCallBatch` | [tool_caller.py:146-149]() | Abstract interface for batch processing |
| `SingleToolBatch` | [single_tool_batch.py:150-725]() | Batch processor for independent tools |
| `OverlappingToolsBatch` | [overlapping_tools_batch.py:100-753]() | Batch processor for overlapping tools |
| `ToolCallContext` | [tool_caller.py:126-137]() | Context passed to batches |
| `ToolCall` | [tool_caller.py:59-68]() | Represents a single tool call with arguments |
| `ToolCallResult` | [tool_caller.py:71-75]() | Execution result with wrapped `ToolResult` |
| `ToolInsights` | [tool_caller.py:109-114]() | Evaluations, missing data, and invalid data |

### Evaluation Enums

| Enum | Values | Meaning |
|------|--------|---------|
| `ToolCallEvaluation` | `NEEDS_TO_RUN` | Tool should be executed |
|  | `DATA_ALREADY_IN_CONTEXT` | Tool result already available |
|  | `CANNOT_RUN` | Missing or invalid parameters |
| `ValidationStatus` | `VALID`, `INVALID`, `MISSING` | Result of argument check |

**Sources:** [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:97-114](), [src/parlant/core/engines/alpha/tool_calling/single_tool_batch.py:58-62]()

---

# Page: Service Types & Providers

# Service Types & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/services.py](src/parlant/api/services.py)
- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/services/tools/mcp_service.py](src/parlant/core/services/tools/mcp_service.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/services/tools/service_registry.py](src/parlant/core/services/tools/service_registry.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/stable/engines/alpha/test_mcp.py](tests/core/stable/engines/alpha/test_mcp.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_mcp_client.py](tests/core/stable/services/tools/test_mcp_client.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/stable/test_capability_vector_store.py](tests/core/stable/test_capability_vector_store.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)

</details>



**Purpose**: This page documents the four types of tool services Parlant supports, their architecture, and how they integrate with the tool calling system. For information about how tools are called and executed by the engine, see [Tool Calling System](#6.1). For guidance on implementing tool functions, see [Implementing Tool Services](#6.3).

---

## Overview

Parlant's tool integration system is built on a provider abstraction that allows tools to be sourced from different types of services. All tool services implement the `ToolService` interface, providing a uniform API for listing, reading, resolving, and calling tools regardless of their underlying implementation.

The four supported service types are:

| Service Type | Purpose | Primary Use Case | Status |
|-------------|---------|------------------|---------|
| **SDK Services** | Tools defined with `@tool` decorator, hosted via HTTP | Remote tool services, plugin architecture | Active |
| **Local Services** | Tools loaded from local Python modules | In-process tool execution, development/testing | Active |
| **OpenAPI Services** | Tools exposed via OpenAPI 3.0 specifications | Legacy HTTP API integration | Deprecated |
| **MCP Services** | Tools using Model Context Protocol | MCP-compatible tool providers | Active |

Sources: [src/parlant/core/tools.py:44-55](), [src/parlant/core/services/tools/plugins.py:510-697](), [src/parlant/core/services/tools/openapi.py:53-92](), [src/parlant/core/services/tools/mcp_service.py:141-230]()

---

## The ToolService Interface

All tool services implement the abstract `ToolService` interface, which defines four core operations for tool management and execution.

### Tool Service Class Hierarchy

```mermaid
classDiagram
    class ToolService {
        <<interface>>
        +list_tools() Sequence~Tool~
        +read_tool(name) Tool
        +resolve_tool(name, context) Tool
        +call_tool(name, context, arguments) ToolResult
    }
    
    class PluginClient {
        +url: str
        +list_tools()
        +read_tool(name)
        +resolve_tool(name, context)
        +call_tool(name, context, arguments)
    }
    
    class LocalToolService {
        -_local_tools_by_name: dict[str, _LocalTool]
        +create_tool()
        +list_tools()
        +read_tool(name)
        +resolve_tool(name, context)
        +call_tool(name, context, arguments)
    }
    
    class OpenAPIClient {
        +server_url: str
        +openapi_json: str
        +list_tools()
        +read_tool(name)
        +resolve_tool(name, context)
        +call_tool(name, context, arguments)
    }
    
    class MCPToolClient {
        +url: str
        +port: int
        +list_tools()
        +read_tool(name)
        +resolve_tool(name, context)
        +call_tool(name, context, arguments)
    }
    
    ToolService <|.. PluginClient
    ToolService <|.. LocalToolService
    ToolService <|.. OpenAPIClient
    ToolService <|.. MCPToolClient
```

**Key Methods:**
- **`list_tools()`**: Returns all tools provided by the service [src/parlant/core/tools.py:350-353]().
- **`read_tool(name)`**: Retrieves a specific tool's metadata [src/parlant/core/tools.py:355-358]().
- **`resolve_tool(name, context)`**: Dynamically resolves tool metadata based on context (e.g., for dynamic enum generation) [src/parlant/core/tools.py:360-365]().
- **`call_tool(name, context, arguments)`**: Executes the tool with given arguments [src/parlant/core/tools.py:367-373]().

Sources: [src/parlant/core/tools.py:347-373](), [src/parlant/core/services/tools/plugins.py:699-850](), [src/parlant/core/services/tools/mcp_service.py:141-230]()

---

## SDK Services: PluginServer & PluginClient

SDK services use the `@tool` decorator pattern. Tools are Python functions hosted by a `PluginServer` and accessed remotely via `PluginClient`.

### SDK Service Data Flow

This diagram maps the natural language intent of "Calling a Plugin" to the specific code entities involved in the remote execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Analyze the sentiment of this text'"]
    end

    subgraph "Code Entity Space (Parlant Engine)"
        TC["ToolCaller [tool_caller.py]"]
        PC["PluginClient [plugins.py]"]
    end

    subgraph "Code Entity Space (Remote Service)"
        PS["PluginServer [plugins.py]"]
        TDE["ToolEntry [plugins.py]"]
        TF["ToolFunction [User Code]"]
    end

    UserIntent --> TC
    TC -->|"call_tool()"| PC
    PC -->|"HTTP POST /tools/{name}/call"| PS
    PS -->|"lookup"| TDE
    TDE -->|"execute"| TF
    TF -->|"return ToolResult"| PS
    PS --> PC
```

### The @tool Decorator

The `@tool` decorator transforms a Python function into a `ToolEntry` by introspecting its signature and generating tool metadata.

**Signature Requirements:**
- First parameter must be `context: ToolContext` [src/parlant/core/services/tools/plugins.py:81-118]().
- Return type must be `ToolResult` or `Awaitable[ToolResult]` [src/parlant/core/services/tools/plugins.py:84]().
- Parameters support type hints: `str`, `int`, `float`, `bool`, `date`, `datetime`, `list[T]`, `Enum`, `Optional[T]`.

**Generated Tool Object:**
- **name**: Function name or custom name [src/parlant/core/services/tools/plugins.py:131-132]().
- **description**: Docstring extracted via `inspect.getdoc` [src/parlant/core/services/tools/plugins.py:471]().
- **parameters**: Auto-generated via `_describe_parameters()` [src/parlant/core/services/tools/plugins.py:351-417]().
- **required**: Parameters without defaults identified by `_find_required_params()` [src/parlant/core/services/tools/plugins.py:419-423]().

Sources: [src/parlant/core/services/tools/plugins.py:154-237](), [src/parlant/core/services/tools/plugins.py:461-507]()

---

## Local Services: LocalToolService

`LocalToolService` executes tools in-process by dynamically importing Python modules and calling functions directly.

### Local Tool Resolution

```mermaid
sequenceDiagram
    participant Engine as AlphaEngine
    participant LTS as LocalToolService [tools.py]
    participant Module as UserModule [importlib]

    Engine->>LTS: call_tool(name, context, args)
    LTS->>LTS: _local_tools_by_name.get(name)
    LTS->>Module: import_module(module_path)
    LTS->>Module: getattr(module, name)
    LTS->>LTS: validate_tool_arguments()
    LTS->>Module: function(context, **args)
    Module-->>LTS: ToolResult
    LTS-->>Engine: ToolResult
```

### Execution Flow

When `call_tool()` is invoked:
1. **Lookup**: Retrieve `_LocalTool` from the internal registry [src/parlant/core/tools.py:508-511]().
2. **Import**: Dynamically load the module using `importlib.import_module` [src/parlant/core/tools.py:523-526]().
3. **Execute**: Call the function using `getattr` and normalize arguments [src/parlant/core/tools.py:533-549]().

Sources: [src/parlant/core/tools.py:490-572](), [tests/core/stable/engines/alpha/test_tool_caller.py:136-150]()

---

## MCP Services: MCPToolClient

Parlant supports the **Model Context Protocol (MCP)**, allowing integration with a wide variety of third-party tool servers.

### MCP Integration Architecture

```mermaid
graph LR
    subgraph "Parlant Process"
        MTC["MCPToolClient [mcp_service.py]"]
        SR["ServiceRegistry [service_registry.py]"]
    end

    subgraph "External MCP Server"
        MTS["MCP Server (e.g. FastMCP)"]
        MT["MCP Tool"]
    end

    SR -->|"manages"| MTC
    MTC -->|"MCP Protocol (SSE/HTTP)"| MTS
    MTS -->|"executes"| MT
```

### Key Implementation Details
- **Client**: `MCPToolClient` wraps the `fastmcp.client.Client` and manages the connection lifecycle [src/parlant/core/services/tools/mcp_service.py:141-175]().
- **Schema Mapping**: `mcp_tool_to_parlant_tool` converts MCP `inputSchema` to Parlant `ToolParameterDescriptor` [src/parlant/core/services/tools/mcp_service.py:233-278]().
- **Data Conversion**: `mcp_result_to_tool_result_data` extracts content from `CallToolResult` [src/parlant/core/services/tools/mcp_service.py:311-329]().

Sources: [src/parlant/core/services/tools/mcp_service.py:64-139](), [tests/core/stable/engines/alpha/test_mcp.py:24-35]()

---

## Service Registration

Services are registered and managed by the `ServiceDocumentRegistry`. This registry persists service configurations and manages the active instances of `ToolService`.

### Registration Parameters (DTOs)

| Service Kind | Parameter DTO | Key Fields |
|--------------|---------------|------------|
| **SDK** | `SDKServiceParamsDTO` | `url` [src/parlant/api/services.py:70-82]() |
| **OpenAPI** | `OpenAPIServiceParamsDTO` | `url`, `source` [src/parlant/api/services.py:101-114]() |
| **MCP** | `MCPServiceParamsDTO` | `url` [src/parlant/api/services.py:116-128]() |

### Service Lifecycle Management
The `ServiceDocumentRegistry` uses an `AsyncExitStack` to manage the lifecycle of active service clients [src/parlant/core/services/tools/service_registry.py:209-218](). When a service is registered via `update_tool_service`, it is instantiated and entered as an async context manager [src/parlant/core/services/tools/service_registry.py:280-305]().

Sources: [src/parlant/core/services/tools/service_registry.py:125-220](), [src/parlant/api/services.py:161-177]()

---

# Page: Implementing Tool Services

# Implementing Tool Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/healthcare.py](examples/healthcare.py)
- [examples/travel_voice_agent.py](examples/travel_voice_agent.py)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)

</details>



## Purpose and Scope

This document provides a technical guide for implementing tool services in Parlant. It covers the definition of tools using the `@tool` decorator, the structure of tool functions, parameter configuration via `ToolParameterOptions`, and the implementation of tool results including transient guidelines. Parlant tools serve as the bridge between the natural language reasoning of the AI agent and executable code entities.

---

## Tool Definition and Decorator

Tools are defined by decorating Python functions with the `@tool` decorator. This decorator extracts metadata from the function signature and docstrings to create a `Tool` object used by the engine for inference and execution.

### The @tool Decorator
The decorator accepts several optional parameters to control tool behavior:
- `name`: Overrides the default function name. [src/parlant/core/services/tools/plugins.py:131-132]()
- `consequential`: Indicates if the tool has significant side effects (e.g., making a payment). [src/parlant/core/services/tools/plugins.py:134-135]()
- `metadata`: Arbitrary JSON-serializable data for frontend or tracking use. [src/parlant/core/services/tools/plugins.py:137-138]()
- `overlap`: Controls how the tool is batched with others (defaults to `AUTO`). [src/parlant/core/services/tools/plugins.py:140-141]()

### Tool Function Signature
A valid `ToolFunction` must have `ToolContext` as its first argument and return a `ToolResult` (or an `Awaitable[ToolResult]`). [src/parlant/core/services/tools/plugins.py:81-118]()

```python
@tool
async def get_user_data(context: ToolContext, user_id: str) -> ToolResult:
    """Retrieves detailed profile information for a specific user."""
    # Implementation
    return ToolResult(data={"name": "John Doe", "email": "john@example.com"})
```

### Natural Language to Code Mapping
The following diagram illustrates how the AlphaEngine maps natural language requirements to specific code entities within a Tool Service.

**Diagram: Tool Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Check my lab results'"]
        GL["Guideline: 'When user asks for results, use get_lab_results'"]
    end

    subgraph "Code Entity Space (parlant.core.services.tools.plugins)"
        Match["AlphaEngine Matcher"]
        Registry["ServiceRegistry"]
        TFunc["@tool get_lab_results"]
        TEntry["ToolEntry (Class)"]
        TContext["ToolContext (Class)"]
    end

    UserReq --> GL
    GL --> Match
    Match --> Registry
    Registry --> TEntry
    TEntry -->|invokes| TFunc
    TFunc -->|receives| TContext
```
**Sources:** [src/parlant/core/services/tools/plugins.py:121-128](), [src/parlant/core/engines/alpha/tool_event_generator.py:64-90]()

---

## Tool Parameters and Options

Parlant uses Python type hints and `Annotated` metadata to define tool parameters.

### Supported Types
Parlant supports standard types including `str`, `int`, `float`, `bool`, `date`, `datetime`, and `list[T]`. [src/parlant/core/tools.py:59-60](), [src/parlant/core/services/tools/plugins.py:144-144]()

### ToolParameterOptions
The `ToolParameterOptions` class allows for detailed specification of how the LLM should treat each parameter. [src/parlant/core/tools.py:179-213]()

| Option | Description |
| :--- | :--- |
| `description` | Overrides or extends the parameter description for the LLM. |
| `choice_provider` | An async function that returns a list of valid strings for the parameter. |
| `source` | Hints where the value comes from (`any`, `context`, or `customer`). |
| `hidden` | If `True`, the LLM is not informed about this parameter (useful for context-only data). |
| `precedence` | Integer determining the order of questions if multiple parameters are missing. |

### Implementation Example
```python
@tool
async def schedule_appointment(
    context: ToolContext,
    appointment_time: datetime,
    department: Annotated[str, ToolParameterOptions(
        choice_provider=get_departments,
        description="The medical department for the visit"
    )]
) -> ToolResult:
    ...
```
**Sources:** [src/parlant/core/tools.py:179-213](), [src/parlant/core/services/tools/plugins.py:154-231]()

---

## Tool Results and Transient Guidelines

The `ToolResult` object is the standard output for all Parlant tools. It contains the data returned to the agent and instructions for the engine's next steps. [src/parlant/core/tools.py:163-185]()

### Result Components
- `data`: The primary payload considered by the agent for response generation. [src/parlant/core/tools.py:166-168]()
- `metadata`: Data not seen by the LLM, intended for the frontend. [src/parlant/core/tools.py:169-172]()
- `control`: Options like `lifespan` (session vs response) and session `mode`. [src/parlant/core/tools.py:174-175]()
- `guidelines`: A list of `TransientGuideline` objects. [src/parlant/core/tools.py:183-184]()

### Transient Guidelines
Tools can return guidelines that only apply to the current processing turn. This allows tools to dynamically steer agent behavior based on the data retrieved. [src/parlant/core/tools.py:143-161]()

```python
return ToolResult(
    data={"status": "overdue"},
    guidelines=[{
        "condition": "the account status is overdue",
        "action": "politely remind the customer about the pending balance",
        "priority": 1
    }]
)
```
**Sources:** [src/parlant/core/tools.py:143-194]()

---

## Data Flow: Tool Execution Lifecycle

The following diagram tracks the lifecycle of a tool call from the engine's perspective, bridging the gap between the `ToolCaller` logic and the `PluginServer` implementation.

**Diagram: Execution Data Flow**
```mermaid
sequenceDiagram
    participant AE as AlphaEngine
    participant TC as ToolCaller
    participant SR as ServiceRegistry
    participant PS as PluginServer (FastAPI)
    participant TF as ToolFunction

    AE->>TC: infer_tool_calls(context)
    TC->>SR: resolve_tool(tool_id)
    SR-->>TC: Tool definition
    TC->>TC: validate_tool_arguments()
    TC->>PS: POST /tools/{name}/calls
    PS->>PS: _engine_context_registry (lookup)
    PS->>TF: invoke function(ToolContext, **kwargs)
    TF-->>PS: ToolResult
    PS-->>TC: StreamingResponse (JSON chunks)
    TC-->>AE: ToolCallResult
```
**Sources:** [src/parlant/core/engines/alpha/tool_event_generator.py:157-176](), [src/parlant/core/services/tools/plugins.py:657-733](), [src/parlant/core/services/tools/service_registry.py:27-45]()

---

## Tool Context and Emission

Tools can interact with the session directly through the `ToolContext`. This allows for side effects like emitting status updates or intermediate messages before the final result is returned. [src/parlant/core/tools.py:83-101]()

### Emission Methods
- `emit_message(str)`: Sends a message to the customer immediately. [src/parlant/core/tools.py:110-114]()
- `emit_status(status, data)`: Updates the session status (e.g., "processing"). [src/parlant/core/tools.py:116-124]()
- `emit_custom(data)`: Emits a custom event for the frontend. [src/parlant/core/tools.py:126-129]()

### Example: Multi-step Tool
```python
@tool
async def long_running_task(context: ToolContext) -> ToolResult:
    await context.emit_status("processing", {"stage": "querying_db"})
    # ... logic ...
    await context.emit_message("I'm still working on that...")
    return ToolResult(data="Task Complete")
```
**Sources:** [src/parlant/core/tools.py:102-132]()

---

# Page: Response Generation

# Response Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/canned_response_generator.py](src/parlant/core/engines/alpha/canned_response_generator.py)
- [src/parlant/core/engines/alpha/message_event_composer.py](src/parlant/core/engines/alpha/message_event_composer.py)
- [src/parlant/core/engines/alpha/message_generator.py](src/parlant/core/engines/alpha/message_generator.py)
- [src/parlant/core/engines/alpha/prompt_builder.py](src/parlant/core/engines/alpha/prompt_builder.py)
- [tests/core/common/engines/alpha/steps/engines.py](tests/core/common/engines/alpha/steps/engines.py)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature)
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature)
- [tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature)

</details>



## Purpose and Scope

This page provides an overview of the response generation system in Parlant, which transforms conversation context and matched guidelines into agent messages. It covers the composition modes available, the architecture of message generation components, and the high-level flow from context to response events.

For detailed information about specific generation strategies, see:
- Fluid (LLM-based) message generation: [Fluid Message Generation](#7.1)
- Canned (template-based) response generation: [Canned Response System](#7.2)
- Prompt construction for LLM calls: [Prompt Construction](#7.3)
- Guideline matching and analysis: [Guideline Matching & Filtering](#7.4)

For information about the overall processing pipeline, see [AlphaEngine Processing Loop](#4.2).

Sources: Table of contents, system architecture diagrams

## Composition Modes

Parlant supports three composition modes that control how agents generate responses:

| Mode | Value | Description | Use Case |
|------|-------|-------------|----------|
| **Fluid** | `FLUID` | Pure LLM-based generation with no templates | Maximum flexibility, natural conversation flow |
| **Canned Strict** | `CANNED_STRICT` | Template-only responses, no LLM composition | Compliance-critical scenarios, exact wording control |
| **Canned Fluid** | `CANNED_FLUID` | Template selection with LLM-generated fields | Balance between control and flexibility |
| **Canned Composited** | `CANNED_COMPOSITED` | Hybrid: templates for structure, LLM for follow-ups | Complex multi-turn responses |

The composition mode can be set at two levels:
1. **Agent level** - Default mode for all responses: `Agent.composition_mode` [src/parlant/core/agents.py:35]()
2. **Guideline level** - Override for specific guidelines: `Guideline.composition_mode` [src/parlant/core/guidelines.py:50]()

When multiple guidelines with different composition modes match, the most restrictive mode takes precedence: `CANNED_STRICT` > `CANNED_COMPOSITED` > `CANNED_FLUID` > `FLUID`.

Sources: 
- [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()
- [src/parlant/core/agents.py:35]()
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature:5]()
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature:5]()

## Message Event Composer Architecture

The response generation system is built around the `MessageEventComposer` interface, which defines the contract for generating message events:

### Response Generation Class Hierarchy
```mermaid
classDiagram
    class MessageEventComposer {
        <<abstract>>
        +generate_preamble(context) Sequence~MessageEventComposition~
        +generate_response(context, latch) Sequence~MessageEventComposition~
    }
    
    class MessageGenerator {
        -logger: Logger
        -meter: Meter
        -tracer: Tracer
        -schematic_generator: SchematicGenerator~MessageSchema~
        +generate_preamble(context)
        +generate_response(context, latch)
    }
    
    class CannedResponseGenerator {
        -logger: Logger
        -meter: Meter
        -tracer: Tracer
        -canned_response_store: CannedResponseStore
        -message_generator: MessageGenerator
        +generate_preamble(context)
        +generate_response(context, latch)
    }
    
    class MessageEventComposition {
        +generation_info: Mapping~str, GenerationInfo~
        +events: Sequence~EmittedEvent~
    }
    
    MessageEventComposer <|-- MessageGenerator
    MessageEventComposer <|-- CannedResponseGenerator
    MessageEventComposer ..> MessageEventComposition : creates
    CannedResponseGenerator --> MessageGenerator : delegates to
```

### Key Components

**MessageEventComposer** [src/parlant/core/engines/alpha/message_event_composer.py:36-49]()
- Abstract base defining the interface for response generation.
- Two methods: `generate_preamble()` for quick acknowledgments, `generate_response()` for full responses.
- Returns `MessageEventComposition` containing generation metadata and event handles.

**MessageGenerator** [src/parlant/core/engines/alpha/message_generator.py:132-156]()
- Implements fluid (LLM-based) message generation.
- Uses `SchematicGenerator[MessageSchema]` [src/parlant/core/engines/alpha/message_generator.py:116-125]() to produce structured JSON responses.
- Implements revision loops with temperature-based retry logic.
- Preamble generation returns empty list (fluid mode doesn't use preambles) [src/parlant/core/engines/alpha/message_generator.py:162-166]().

**CannedResponseGenerator** [src/parlant/core/engines/alpha/canned_response_generator.py:489-534]()
- Implements template-based response generation.
- Selects appropriate templates from `CannedResponseStore` [src/parlant/core/canned_responses.py:59]().
- Can delegate to `MessageGenerator` for hybrid modes.
- Handles both preambles and full responses.

Sources:
- [src/parlant/core/engines/alpha/message_event_composer.py:1-49]()
- [src/parlant/core/engines/alpha/message_generator.py:132-184]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:489-534]()

## Generation Pipeline Overview

### Logic Flow: Context to Event
```mermaid
flowchart TB
    Context["EngineContext<br/>(state, guidelines, tools, history)"]
    
    ResolveMode["Resolve Composition Mode<br/>CannedResponseGenerator._resolve_composition_mode()"]
    
    FluidPath["Fluid Generation Path<br/>MessageGenerator"]
    CannedPath["Canned Generation Path<br/>CannedResponseGenerator"]
    
    BuildPrompt["Build Prompt<br/>PromptBuilder"]
    SelectTemplate["Select Template<br/>_select_canned_responses()"]
    
    GenerateLLM["Generate with LLM<br/>SchematicGenerator.generate()"]
    
    RevisionLoop["Revision Loop<br/>(up to 3 attempts)"]
    RenderTemplate["Render Template<br/>Jinja2 rendering"]
    
    EmitEvents["Emit Message Events<br/>EventEmitter.emit_message_event()"]
    
    RecordMetrics["Record Metrics<br/>ttfm, generation duration"]
    
    Return["Return MessageEventComposition"]
    
    Context --> ResolveMode
    
    ResolveMode -->|FLUID| FluidPath
    ResolveMode -->|CANNED_*| CannedPath
    
    FluidPath --> BuildPrompt
    BuildPrompt --> GenerateLLM
    GenerateLLM --> RevisionLoop
    RevisionLoop --> EmitEvents
    
    CannedPath --> SelectTemplate
    SelectTemplate --> RenderTemplate
    RenderTemplate --> EmitEvents
    
    CannedPath -.->|CANNED_COMPOSITED<br/>follow-up check| BuildPrompt
    
    EmitEvents --> RecordMetrics
    RecordMetrics --> Return
```

### Generation Flow Steps

1. **Context Loading**: `EngineContext` [src/parlant/core/engines/alpha/engine_context.py:43]() contains all data needed for generation (guidelines, tools, variables, history).
2. **Mode Resolution**: System determines effective composition mode from agent and guideline settings.
3. **Path Selection**: Routes to either fluid or canned generation based on mode.
4. **Generation**: 
   - **Fluid**: Constructs prompt via `PromptBuilder` [src/parlant/core/engines/alpha/prompt_builder.py:92]() → LLM generation → revision loop.
   - **Canned**: Template retrieval → field extraction → template rendering using Jinja2 [src/parlant/core/engines/alpha/canned_response_generator.py:24]().
5. **Event Emission**: Generated message(s) emitted as `MessageEventData` via `EventEmitter` [src/parlant/core/emissions.py:66]().
6. **Metadata Recording**: Generation info (model, tokens, duration) tracked for observability.

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:840-853]()
- [src/parlant/core/engines/alpha/message_generator.py:169-184]()
- [src/parlant/core/engines/alpha/prompt_builder.py:92-165]()

## Composition Mode Resolution

The system resolves the effective composition mode using a restrictiveness hierarchy:

### Mode Resolution Logic
```mermaid
flowchart TD
    Start["Check Agent.composition_mode"]
    
    AgentStrict{"Agent mode ==<br/>CANNED_STRICT?"}
    
    CheckGuidelines["Iterate matched guidelines<br/>check guideline.composition_mode"]
    
    TrackMostRestrictive["Track most restrictive:<br/>CANNED_STRICT (3) ><br/>CANNED_COMPOSITED (2) ><br/>CANNED_FLUID (1)"]
    
    DefaultToAgent["Default to<br/>agent.composition_mode"]
    
    ReturnMode["Return resolved mode"]
    
    Start --> AgentStrict
    AgentStrict -->|Yes| ReturnMode
    AgentStrict -->|No| CheckGuidelines
    CheckGuidelines --> TrackMostRestrictive
    TrackMostRestrictive -->|Found restrictive| ReturnMode
    TrackMostRestrictive -->|None found| DefaultToAgent
    DefaultToAgent --> ReturnMode
```

**Implementation**: `CannedResponseGenerator._resolve_composition_mode()` [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()

**Resolution Rules**:
1. If `agent.composition_mode == CANNED_STRICT`, return `CANNED_STRICT` immediately.
2. Iterate through all matched guidelines.
3. Track the most restrictive `composition_mode` found:
   - `CANNED_STRICT` overrides everything.
   - `CANNED_COMPOSITED` overrides `CANNED_FLUID`.
   - `CANNED_FLUID` is least restrictive of the canned modes.
4. If no guideline specifies a mode, default to `agent.composition_mode`.

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()
- [src/parlant/core/agents.py:35]()

## Preamble Generation

Preambles are brief acknowledgment messages sent immediately while the full response is being prepared. This improves perceived responsiveness.

### Preamble Types by Mode

| Composition Mode | Preamble Strategy | Implementation |
|------------------|-------------------|----------------|
| `FLUID` | No preamble | Returns empty list |
| `CANNED_FLUID` | LLM-selected from preset examples | Selects from `fluid_preamble_examples` |
| `CANNED_STRICT` | LLM-selected from tagged templates | Filters templates with `Tag.preamble()` |
| `CANNED_COMPOSITED` | Same as `CANNED_STRICT` | Uses tagged templates |

**Source**: `fluid_preamble_examples` [src/parlant/core/engines/alpha/canned_response_generator.py:531]()

### Preamble Generation Sequence
```mermaid
sequenceDiagram
    participant Engine as AlphaEngine
    participant CRG as CannedResponseGenerator
    participant LLM as SchematicGenerator
    participant Emitter as EventEmitter
    
    Engine->>CRG: generate_preamble(context)
    CRG->>CRG: _resolve_composition_mode()
    
    alt FLUID mode
        CRG->>LLM: Generate from fluid_preamble_examples
        LLM-->>CRG: {"preamble": "Got it."}
    else CANNED_STRICT mode
        CRG->>CRG: find_canned_responses_for_context()
        CRG->>CRG: Filter templates with Tag.preamble()
        CRG->>LLM: Select from rendered choices
        LLM-->>CRG: {"preamble": "Hello there!"}
    end
    
    CRG->>Emitter: emit_message_event(preamble)
    Emitter-->>CRG: Event handle
    CRG-->>Engine: [MessageEventComposition]
```

Sources:
- [src/parlant/core/engines/alpha/canned_response_generator.py:623-838]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:531]()

## Time to First Message (TTFM)

TTFM is the duration from receiving a customer message to emitting the first agent response. The system optimizes this through:

1. **Preamble Fast Path**: Emit acknowledgment immediately after guideline matching.
2. **Temperature-Based Retry Policy**: First attempt uses low temperature (0.1) for speed, increasing if needed. Policy: `OptimizationPolicy.get_message_generation_retry_temperatures()` [src/parlant/core/engines/alpha/optimization_policy.py:98-121]().
3. **Metrics Tracking**:
   ```python
   self._hist_ttfm_duration = self._meter.create_duration_histogram(
       "ttfm", description="Time to first message"
   )
   ```
   [src/parlant/core/engines/alpha/message_generator.py:154-156]()

Sources:
- [src/parlant/core/engines/alpha/message_generator.py:154-156]()
- [src/parlant/core/engines/alpha/optimization_policy.py:98-121]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:576-579]()

## Error Handling and Retry Logic

### Fluid Generation Retries

Fluid generation uses a tiered temperature approach for retries to balance consistency and creativity:

```python
generation_attempt_temperatures = (
    self._optimization_policy.get_message_generation_retry_temperatures()
) # [0.1, 0.3, 0.5]
```
[src/parlant/core/engines/alpha/message_generator.py:261-263]()

### Canned Generation Fallbacks

1. **No-Match Fallback**: If no templates match, use `NoMatchResponseProvider` [src/parlant/core/engines/alpha/canned_response_generator.py:85]().
2. **Default Template**: Uses `DEFAULT_NO_MATCH_CANREP` [src/parlant/core/engines/alpha/canned_response_generator.py:82]().
3. **MessageCompositionError**: Raised when all retry strategies are exhausted [src/parlant/core/engines/alpha/message_event_composer.py:31]().

Sources:
- [src/parlant/core/engines/alpha/message_generator.py:261-301]()
- [src/parlant/core/engines/alpha/canned_response_generator.py:81-98]()
- [src/parlant/core/engines/alpha/message_event_composer.py:31-33]()

---

# Page: Fluid Message Generation

# Fluid Message Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/message_event_composer.py](src/parlant/core/engines/alpha/message_event_composer.py)
- [src/parlant/core/engines/alpha/message_generator.py](src/parlant/core/engines/alpha/message_generator.py)
- [src/parlant/core/engines/alpha/prompt_builder.py](src/parlant/core/engines/alpha/prompt_builder.py)
- [src/parlant/core/shots.py](src/parlant/core/shots.py)
- [tests/core/common/engines/alpha/steps/engines.py](tests/core/common/engines/alpha/steps/engines.py)

</details>



## Purpose and Scope

This page describes the **fluid message generation** system, which uses LLM-based inference to create agent responses from scratch. Fluid generation is one of three composition modes (see [Canned Response System](#7.2) for template-based alternatives). This page covers the `MessageGenerator` class, its structured `MessageSchema`, the iterative revision loop mechanism, and how it integrates with `PromptBuilder` to ensure high-quality, instruction-adherent responses.

---

## Overview

Fluid message generation produces agent responses through iterative LLM-based refinement. Unlike canned responses that select and fill templates, fluid generation drafts messages from scratch, validates them against behavioral instructions (guidelines and insights), and revises them until they meet quality criteria or reach a maximum number of attempts.

**Key Characteristics:**
- **LLM-driven**: Uses `SchematicGenerator` to produce structured JSON responses [src/parlant/core/engines/alpha/message_generator.py:139]().
- **Iterative refinement**: Up to 5 revisions per message attempt [src/parlant/core/engines/alpha/message_generator.py:416]().
- **Instruction validation**: Checks adherence to guidelines and self-derived insights [src/parlant/core/engines/alpha/message_generator.py:91-106]().
- **Temperature retry**: Attempts generation at multiple temperatures (0.0, 0.3, 0.7) if validation fails [src/parlant/core/engines/alpha/message_generator.py:261-267]().
- **Anti-hallucination**: Validates facts and services are sourced from the prompt [src/parlant/core/engines/alpha/message_generator.py:80-90]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:131-302]()

---

## System Architecture

### Code Entity Space Mapping

The following diagram bridges the conceptual generation flow to the specific classes and methods in the codebase.

```mermaid
graph TB
    subgraph "Engine Loop (AlphaEngine)"
        AE["AlphaEngine.process()"]
    end

    subgraph "Message Generation Layer"
        MG["MessageGenerator"]
        MEC["MessageEventComposer (Interface)"]
        MSG["MessageSchema (Pydantic)"]
        RE["Revision (Pydantic)"]
    end

    subgraph "NLP Space"
        SG["SchematicGenerator[MessageSchema]"]
        PB["PromptBuilder"]
    end

    AE -->|calls| MG
    MEC <|-- MG
    MG -->|uses| SG
    MG -->|assembles| PB
    SG -->|returns| MSG
    MSG "1" *-- "many" RE

    style MG stroke-width:2px
    style MSG stroke-width:2px
```

**Core Components:**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `MessageGenerator` | Orchestrates fluid message generation and the revision loop | [src/parlant/core/engines/alpha/message_generator.py:131-145]() |
| `MessageSchema` | The Pydantic model defining the structured LLM output | [src/parlant/core/engines/alpha/message_generator.py:115-124]() |
| `Revision` | Nested model representing a single draft with validation flags | [src/parlant/core/engines/alpha/message_generator.py:91-106]() |
| `MessageEventComposer` | Base class defining the `generate_response` interface | [src/parlant/core/engines/alpha/message_event_composer.py:36-48]() |
| `PromptBuilder` | Utility for section-based prompt assembly | [src/parlant/core/engines/alpha/prompt_builder.py:92-98]() |

Sources: [src/parlant/core/engines/alpha/message_generator.py:115-145](), [src/parlant/core/engines/alpha/message_event_composer.py:36-48](), [src/parlant/core/engines/alpha/prompt_builder.py:92-98]()

---

## Message Schema and Revision Mechanism

### MessageSchema Structure

The `MessageSchema` defines the structured reasoning and output the LLM must produce. This structure forces the LLM to "think" before and during the drafting process.

```mermaid
classDiagram
    class MessageSchema {
        +Optional~str~ last_message_of_customer
        +Optional~bool~ produced_reply
        +Optional~str~ produced_reply_rationale
        +Optional~list[str]~ guidelines
        +Optional~ContextEvaluation~ context_evaluation
        +Optional~list[str]~ insights
        +Optional~list[InstructionEvaluation]~ evaluation_for_each_instruction
        +Optional~list[Revision]~ revisions
    }
    
    class ContextEvaluation {
        +Optional~str~ most_recent_customer_inquiries_or_needs
        +Optional~str~ topics_for_which_i_have_sufficient_information
        +Optional~bool~ should_i_tell_the_customer_i_cannot_help
    }
    
    class Revision {
        +int revision_number
        +str content
        +Optional~bool~ followed_all_instructions
        +Optional~bool~ all_facts_and_services_sourced_from_prompt
        +Optional~bool~ is_repeat_message
        +Optional~bool~ further_revisions_required
    }
    
    MessageSchema --> ContextEvaluation
    MessageSchema --> Revision
```

**Key Fields:**
- **`produced_reply`**: Boolean indicating if a response should be sent [src/parlant/core/engines/alpha/message_generator.py:117]().
- **`context_evaluation`**: LLM's assessment of customer needs and data sufficiency [src/parlant/core/engines/alpha/message_generator.py:64-77]().
- **`insights`**: Self-derived principles (up to 3) used to guide the response [src/parlant/core/engines/alpha/message_generator.py:121]().
- **`revisions`**: Iterative attempts to craft the message, each with its own quality gates [src/parlant/core/engines/alpha/message_generator.py:123]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:64-124]()

### Revision Loop Logic

The system uses a "Chain of Revision" approach. The LLM is instructed to generate up to 5 revisions within a single schematic generation call [src/parlant/core/engines/alpha/message_generator.py:416]().

**Validation Criteria:**
A revision is considered **acceptable** if:
1. `followed_all_instructions == true`, OR [src/parlant/core/engines/alpha/message_generator.py:756]()
2. `instructions_broken_only_due_to_prioritization == true`, OR [src/parlant/core/engines/alpha/message_generator.py:757]()
3. `instructions_broken_due_to_missing_data == true` [src/parlant/core/engines/alpha/message_generator.py:758]()

**AND** it meets strict quality gates:
- `is_repeat_message == false` (prevents conversational loops) [src/parlant/core/engines/alpha/message_generator.py:761]()
- `all_facts_and_services_sourced_from_prompt == true` (prevents hallucination) [src/parlant/core/engines/alpha/message_generator.py:762]()

**Selection Logic:** The `MessageGenerator` picks the **first** revision in the list that meets these criteria [src/parlant/core/engines/alpha/message_generator.py:754-766]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:416-486](), [src/parlant/core/engines/alpha/message_generator.py:749-783]()

---

## Generation Process Flow

### Prompt Construction

The `MessageGenerator` assembles a complex prompt using `PromptBuilder`. The assembly order is critical for context window optimization.

| Section Name | Purpose | Code Reference |
|--------------|---------|----------------|
| `AGENT_IDENTITY` | Defines the agent's persona | [src/parlant/core/engines/alpha/prompt_builder.py:61]() |
| `message-generator-task-description` | General behavioral rules (e.g., "Don't be overly polite") | [src/parlant/core/engines/alpha/message_generator.py:361-378]() |
| `message-generator-revision-mechanism` | Detailed instructions on how to use the revision loop | [src/parlant/core/engines/alpha/message_generator.py:414-486]() |
| `GUIDELINE_DESCRIPTIONS` | The actual guidelines matched for this turn | [src/parlant/core/engines/alpha/prompt_builder.py:66]() |
| `STAGED_EVENTS` | Results from tool calls that the agent must now report | [src/parlant/core/engines/alpha/prompt_builder.py:68]() |

Sources: [src/parlant/core/engines/alpha/message_generator.py:322-592](), [src/parlant/core/engines/alpha/prompt_builder.py:56-71]()

### Temperature Retry Strategy

If the LLM fails to produce an acceptable revision at `temperature=0.0`, the system retries with increasing randomness to find a creative path out of instruction conflicts.

1. **Attempt 1**: `temperature=0.0` (Deterministic/Strict)
2. **Attempt 2**: `temperature=0.3`
3. **Attempt 3**: `temperature=0.7` (Maximum creativity)

If all attempts fail, the system falls back to the last generated revision from the final attempt and logs a warning [src/parlant/core/engines/alpha/message_generator.py:291-301]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:261-301]()

---

## Instruction Adherence and Quality Gates

### Anti-Hallucination Gate
The LLM is required to perform a self-audit of every fact it includes in a response via the `FactualInformationEvaluation` model [src/parlant/core/engines/alpha/message_generator.py:80-85](). It must explicitly state the source of the information and confirm if that source was present in the current prompt.

### Repetition Gate
The `is_repeat_message` flag is set by the LLM if it detects it is saying the same thing as its previous message in the `INTERACTION_HISTORY` [src/parlant/core/engines/alpha/message_generator.py:99](). Revisions marked as repeats are rejected by the `MessageGenerator` [src/parlant/core/engines/alpha/message_generator.py:761]().

### Tool Data Integration
If a tool call failed or required more information, `MessageGenerator` adds specific sections to the prompt:
- `message-generator-missing-data-for-tools`: Lists parameters the agent needs to ask the customer for [src/parlant/core/engines/alpha/message_generator.py:526-544]().
- `message-generator-invalid-data-for-tools`: Details why previous input was rejected (e.g., validation errors) [src/parlant/core/engines/alpha/message_generator.py:546-563]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:79-106](), [src/parlant/core/engines/alpha/message_generator.py:526-563](), [src/parlant/core/engines/alpha/message_generator.py:749-783]()

---

## Performance Monitoring

The generation process is heavily instrumented to monitor quality and latency.

```mermaid
graph LR
    MG["MessageGenerator"] -->|Histogram| MGD["message_generation_duration"]
    MG -->|Histogram| TTFM["ttfm (Time to First Message)"]
    MG -->|Tracer| T["mg.ttfm Event"]
```

- **TTFM**: Measures the latency from the moment the processing context was created until the first message event is emitted [src/parlant/core/engines/alpha/message_generator.py:154-156]().
- **Generation Info**: Each message event is accompanied by `GenerationInfo`, containing token counts and model metadata from the `SchematicGenerator` [src/parlant/core/engines/alpha/message_event_composer.py:25-28]().

Sources: [src/parlant/core/engines/alpha/message_generator.py:147-156](), [src/parlant/core/engines/alpha/message_event_composer.py:25-28]()

---

# Page: Canned Response System

# Canned Response System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/canned_responses.py](src/parlant/api/canned_responses.py)
- [src/parlant/api/capabilities.py](src/parlant/api/capabilities.py)
- [src/parlant/core/canned_responses.py](src/parlant/core/canned_responses.py)
- [src/parlant/core/capabilities.py](src/parlant/core/capabilities.py)
- [src/parlant/core/common.py](src/parlant/core/common.py)
- [src/parlant/core/engines/alpha/canned_response_generator.py](src/parlant/core/engines/alpha/canned_response_generator.py)
- [tests/api/test_canned_responses.py](tests/api/test_canned_responses.py)
- [tests/api/test_capabilities.py](tests/api/test_capabilities.py)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature)
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature)
- [tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature)

</details>



## Purpose and Scope

This document describes the **Canned Response System**, which enables template-based message generation in Parlant. The system allows agents to select and render predefined response templates populated with dynamic field values extracted from conversation context, tool results, and LLM generation.

For information about LLM-based message generation without templates, see [Fluid Message Generation](#7.1). For details on prompt construction used by both systems, see [Prompt Construction](#7.3).

## Overview

The Canned Response System provides an alternative to fluid LLM-based generation by selecting from predefined templates and filling them with contextual data. This approach offers:

- **Consistency**: Responses follow approved templates.
- **Control**: Organizations can review and approve exact response text.
- **Hybrid flexibility**: Generative fields allow LLM-generated content within structured templates.
- **Performance**: Template selection is often faster and more predictable than full message generation.

The system is primarily implemented in `CannedResponseGenerator` [src/parlant/core/engines/alpha/canned_response_generator.py:489-529](), which implements the `MessageEventComposer` [src/parlant/core/engines/alpha/message_event_composer.py:48-59]() interface alongside `MessageGenerator`.

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:489-529](), [src/parlant/core/engines/alpha/message_event_composer.py:48-59]()

## Composition Modes

Agents can operate in three canned response composition modes defined in `CompositionMode` [src/parlant/core/agents.py:32-42]():

| Mode | Constant | Behavior |
|------|----------|----------|
| **Strict** | `CANNED_STRICT` | Only use predefined canned responses; fall back to no-match response if none applies. |
| **Fluid** | `CANNED_FLUID` | Select canned responses when available, but generate fluid responses if needed. |
| **Composited** | `CANNED_COMPOSITED` | Combine canned templates with LLM composition for enhanced flexibility. |

### Mode Resolution

The effective composition mode is determined by `CannedResponseGenerator._get_composition_mode` [src/parlant/core/engines/alpha/canned_response_generator.py:581-614](). It resolves the mode by checking both the agent configuration and matched guidelines:

1. If the agent's `message_composition_mode` is `CANNED_STRICT`, always use strict mode [src/parlant/core/engines/alpha/canned_response_generator.py:588-589]().
2. Otherwise, check all matched guidelines for composition mode specifications in their metadata [src/parlant/core/engines/alpha/canned_response_generator.py:591-605]().
3. Apply the most restrictive mode found (STRICT > COMPOSITED > FLUID) [src/parlant/core/engines/alpha/canned_response_generator.py:607-612]().

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:581-614](), [src/parlant/core/agents.py:32-42]()

### Composition Mode Resolution Flow

```mermaid
graph TD
    Start["Start Mode Resolution"] --> CheckAgent{"Agent mode = <br/>CANNED_STRICT?"}
    
    CheckAgent -->|"Yes"| ReturnStrict["Return CANNED_STRICT"]
    CheckAgent -->|"No"| CheckGuidelines["Check matched guidelines<br/>for composition_mode"]
    
    CheckGuidelines --> EvalRestrict["Evaluate restrictiveness:<br/>STRICT=3, COMPOSITED=2, FLUID=1"]
    
    EvalRestrict --> HasGuideline{"Guideline with<br/>canned mode?"}
    
    HasGuideline -->|"Yes"| ReturnMostRestrictive["Return most restrictive<br/>guideline mode"]
    HasGuideline -->|"No"| ReturnAgentDefault["Return agent's<br/>composition_mode"]
    
    ReturnStrict --> End["Effective Mode"]
    ReturnMostRestrictive --> End
    ReturnAgentDefault --> End
```

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:581-614]()

## Canned Response Templates

### Template Structure

Canned responses are stored as `CannedResponse` [src/parlant/core/canned_responses.py:71-98]() entities containing:
- **`id`**: Unique identifier (`CannedResponseId`).
- **`value`**: Template string with Jinja2 field placeholders (e.g., `"Hello {{std.customer.name}}"`) [src/parlant/core/canned_responses.py:92]().
- **`fields`**: Metadata about fields expected in the template [src/parlant/core/canned_responses.py:93]().
- **`tags`**: Classification tags (e.g., `Tag.preamble()`) [src/parlant/core/canned_responses.py:96]().

**Sources**: [src/parlant/core/canned_responses.py:71-98]()

### Template Storage and Discovery

Templates are retrieved using `EntityQueries.find_canned_responses_for_context()` [src/parlant/core/engines/alpha/canned_response_generator.py:863-875](), which filters by:
1. **Agent association**: Templates linked to the current agent.
2. **Journey association**: Templates relevant to active journeys.
3. **Guideline association**: Templates linked to matched guidelines.
4. **Tag filters**: Excluding/including specific tags (e.g., preamble vs. main responses).

Transient templates can also be provided by tool results via the `canned_responses` field in tool output [src/parlant/core/engines/alpha/canned_response_generator.py:883-911]().

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:854-928]()

## Field Extraction System

The `CannedResponseFieldExtractor` [src/parlant/core/engines/alpha/canned_response_generator.py:186-446]() populates template placeholders using four extraction methods:

### Standard Fields (`std`)

The `StandardFieldExtraction` [src/parlant/core/engines/alpha/canned_response_generator.py:196-235]() method provides context from the session state:

| Field Path | Description |
|------------|-------------|
| `std.customer.name` | Customer's name [src/parlant/core/engines/alpha/canned_response_generator.py:207](). |
| `std.agent.name` | Agent's name [src/parlant/core/engines/alpha/canned_response_generator.py:208](). |
| `std.variables.<var>` | Context variable value [src/parlant/core/engines/alpha/canned_response_generator.py:209-211](). |
| `std.missing_params` | Missing tool parameters [src/parlant/core/engines/alpha/canned_response_generator.py:212](). |
| `std.invalid_params` | Invalid tool parameters [src/parlant/core/engines/alpha/canned_response_generator.py:213](). |
| `std.glossary.<term>` | Glossary term definitions [src/parlant/core/engines/alpha/canned_response_generator.py:214-216](). |

### Tool-Based Fields

`ToolBasedFieldExtraction` [src/parlant/core/engines/alpha/canned_response_generator.py:237-266]() extracts fields from tool results via the `canned_response_fields` output property. It searches staged tool events first, then historical tool events in reverse order.

### Generative Fields (`generative`)

`GenerativeFieldExtraction` [src/parlant/core/engines/alpha/canned_response_generator.py:288-446]() uses the LLM to generate values for placeholders like `{{generative.field_name}}`. It uses `SchematicGenerator[CannedResponseFieldExtractionSchema]` [src/parlant/core/engines/alpha/canned_response_generator.py:313]() to produce structured output based on the entire conversation context and tool insights.

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:186-446]()

### Field Extraction Architecture

```mermaid
graph TB
    subgraph "Template Processing"
        Template["Canned Response Template<br/>{{std.customer.name}} {{tool.balance}}<br/>{{generative.recommendation}}"]
        ParseFields["Parse Jinja2 Template<br/>_get_response_template_fields()"]
        Template --> ParseFields
    end
    
    subgraph "Field Extraction Pipeline"
        Extractor["CannedResponseFieldExtractor"]
        
        Method1["StandardFieldExtraction<br/>std.* fields"]
        Method2["ToolBasedFieldExtraction<br/>tool result fields"]
        Method3["AdditionalFieldExtraction<br/>custom fields"]
        Method4["GenerativeFieldExtraction<br/>generative.* fields"]
        
        Extractor --> Method1
        Extractor --> Method2
        Extractor --> Method3
        Extractor --> Method4
    end
    
    subgraph "Data Sources"
        StdData["Session Context<br/>- Customer/Agent<br/>- Variables<br/>- Glossary"]
        ToolData["Tool Results<br/>canned_response_fields"]
        AddData["Additional Fields<br/>from context"]
        GenData["LLM Generation<br/>SchematicGenerator"]
        
        Method1 --> StdData
        Method2 --> ToolData
        Method3 --> AddData
        Method4 --> GenData
    end
    
    ParseFields --> Extractor
    StdData --> Render["Jinja2 Rendering<br/>Populated Template"]
    ToolData --> Render
    AddData --> Render
    GenData --> Render
```

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:186-487]()

## Response Generation Process

### Candidate Retrieval and Rendering

The generator retrieves candidates and filters them by field availability [src/parlant/core/engines/alpha/canned_response_generator.py:854-928](). For each candidate, it extracts required fields and renders the template using Jinja2 [src/parlant/core/engines/alpha/canned_response_generator.py:1039-1139]().

### Response Selection

Selection logic differs based on composition mode:
- **Strict Mode**: The generator may create a draft message [src/parlant/core/engines/alpha/canned_response_generator.py:1161-1188]() and then uses `SchematicGenerator[CannedResponseSelectionSchema]` [src/parlant/core/engines/alpha/canned_response_generator.py:1240]() to pick the best template ID from the rendered candidates.
- **Fluid/Composited Mode**: If no canned response is selected or appropriate, the system can fall back to fluid generation or recomposition [src/parlant/core/engines/alpha/canned_response_generator.py:1305-1335]().

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:1141-1347]()

### Follow-Up Generation

The system iterates to address unsatisfied guidelines using `_generate_follow_up_responses` [src/parlant/core/engines/alpha/canned_response_generator.py:1349-1589](). It uses `FollowUpCannedResponseSelectionSchema` [src/parlant/core/engines/alpha/canned_response_generator.py:122-129]() to determine if additional responses are required and which templates to use.

## Preamble Generation

Preambles are immediate acknowledgment messages. In strict mode, they are selected from `CannedResponse` entities tagged with `Tag.preamble()` [src/parlant/core/engines/alpha/canned_response_generator.py:643](). In fluid mode, they are generated using LLM instructions emphasizing brevity and lack of commitment [src/parlant/core/engines/alpha/canned_response_generator.py:734-762]().

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:623-838]()

## No-Match Handling

If no template is found in strict mode, the system uses a `NoMatchResponseProvider` [src/parlant/core/engines/alpha/canned_response_generator.py:85-91](). The default `BasicNoMatchResponseProvider` [src/parlant/core/engines/alpha/canned_response_generator.py:93-99]() returns: `"Not sure I understand. Could you please say that another way?"`.

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:81-101]()

## Performance Policies

Generation performance is monitored and controlled through:
- **Metrics**: Histograms for TTFM (Time to First Message) and various processing phases [src/parlant/core/engines/alpha/canned_response_generator.py:536-579]().
- **Optimization Policy**: Configures LLM retry temperatures for selection [src/parlant/core/engines/alpha/optimization_policy.py:98-121]().
- **Perceived Performance**: The `PerceivedPerformancePolicyProvider` [src/parlant/core/engines/alpha/perceived_performance_policy.py]() influences how and when preambles are emitted to improve user experience.

**Sources**: [src/parlant/core/engines/alpha/canned_response_generator.py:536-579](), [src/parlant/core/engines/alpha/optimization_policy.py:98-121]()

---

# Page: Prompt Construction

# Prompt Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/guideline_matching/generic/common.py](src/parlant/core/engines/alpha/guideline_matching/generic/common.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/disambiguation_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/disambiguation_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_low_criticality_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_low_criticality_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_customer_dependent_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_customer_dependent_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/response_analysis_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/response_analysis_batch.py)
- [src/parlant/core/engines/alpha/message_event_composer.py](src/parlant/core/engines/alpha/message_event_composer.py)
- [src/parlant/core/engines/alpha/message_generator.py](src/parlant/core/engines/alpha/message_generator.py)
- [src/parlant/core/engines/alpha/prompt_builder.py](src/parlant/core/engines/alpha/prompt_builder.py)
- [tests/core/common/engines/alpha/steps/engines.py](tests/core/common/engines/alpha/steps/engines.py)

</details>



The `PromptBuilder` class ([src/parlant/core/engines/alpha/prompt_builder.py:92-727]()) is the central component for assembling contextual prompts consumed by LLM-based subsystems throughout AlphaEngine. It provides a section-based architecture where each section represents a distinct aspect of conversation context (agent identity, guidelines, interaction history, tool results, etc.).

**Primary Consumers:**
- `MessageGenerator` ([src/parlant/core/engines/alpha/message_generator.py:131-784]()) - Constructs prompts for fluid message generation (page 7.1)
- `CannedResponseGenerator` ([src/parlant/core/engines/alpha/canned_response_generator.py]()) - Builds prompts for template selection, field extraction, and preamble generation (page 7.2)
- `ToolCaller` subsystem - Assembles prompts for tool parameter inference (page 6.1)
- `GuidelineMatcher` batches - Creates prompts for guideline relevance evaluation (page 7.4)

## Architecture Overview

`PromptBuilder` uses a section-based architecture where prompts are assembled from independent sections, each representing a distinct aspect of conversation context. Sections are stored in a dictionary mapping section names to `PromptSection` dataclasses containing templates, properties, and status indicators.

### Core Data Structures

**Diagram: PromptBuilder Core Structure**
```mermaid
classDiagram
    class PromptBuilder {
        +sections: dict[str | BuiltInSection, PromptSection]
        -_on_build: Optional[Callable[[str], None]]
        -_cached_results: set[str]
        -_modified: bool
        +__init__(on_build)
        +add_section(name, template, props, status) PromptBuilder
        +edit_section(name, editor_func) PromptBuilder
        +section_status(name) SectionStatus
        +build() str
        +props(keys) dict
    }
    
    class PromptSection {
        +template: str
        +props: dict[str, Any]
        +status: Optional[SectionStatus]
    }
    
    class BuiltInSection {
        <<enumeration>>
        AGENT_IDENTITY
        CUSTOMER_IDENTITY
        INTERACTION_HISTORY
        CONTEXT_VARIABLES
        GLOSSARY
        GUIDELINE_DESCRIPTIONS
        GUIDELINES
        STAGED_EVENTS
        JOURNEYS
        OBSERVATIONS
        CAPABILITIES
    }
    
    class SectionStatus {
        <<enumeration>>
        ACTIVE
        PASSIVE
        NONE
    }
    
    PromptBuilder "1" *-- "0..*" PromptSection
    PromptSection --> SectionStatus
    PromptBuilder ..> BuiltInSection : uses
```

**Key Implementation Details:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `PromptBuilder.__init__()` | Initializes empty sections dict, optional build callback | [src/parlant/core/engines/alpha/prompt_builder.py:93-99]() |
| `PromptSection` | Frozen dataclass storing template, props, status | [src/parlant/core/engines/alpha/prompt_builder.py:85-90]() |
| `BuiltInSection` enum | Predefined section types with auto-generated values | [src/parlant/core/engines/alpha/prompt_builder.py:56-72]() |
| `SectionStatus` enum | Section activity states (ACTIVE/PASSIVE/NONE) | [src/parlant/core/engines/alpha/prompt_builder.py:74-83]() |

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:56-99]()

### Build Process Flow

**Diagram: build() Method Execution**
```mermaid
sequenceDiagram
    participant Caller
    participant PB as "PromptBuilder"
    participant Buffer as "StringIO"
    participant Callback as "_on_build callback"
    
    Caller->>PB: build()
    PB->>Buffer: buffer = StringIO()
    
    loop for section_name, section in self.sections.items()
        PB->>PB: try: format template with props
        alt Success
            PB->>Buffer: buffer.write(section.template.format(**section.props))
            PB->>Buffer: buffer.write("\n\n")
        else Exception
            PB->>PB: raise ValueError(f"Error formatting section {section_name}...")
        end
    end
    
    PB->>Buffer: prompt = buffer.getvalue().strip()
    PB->>PB: _call_on_build(prompt)
    
    alt prompt in _cached_results
        PB->>PB: return (skip callback)
    else Not cached
        PB->>Callback: self._on_build(prompt)
        PB->>PB: _cached_results.add(prompt)
    end
    
    PB-->>Caller: return prompt
```

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:149-165](), [src/parlant/core/engines/alpha/prompt_builder.py:100-108]()

## Section-Based Architecture

Sections represent independent units of context combined during the `build()` operation. 

### SectionStatus Semantics

```mermaid
graph LR
    SectionStatus["SectionStatus enum<br/>[74-83]"] --> ACTIVE["ACTIVE"]
    SectionStatus --> PASSIVE["PASSIVE"]
    SectionStatus --> NONE["NONE"]
    
    ACTIVE --> active_meaning["Section has active information<br/>that must be considered"]
    PASSIVE --> passive_meaning["Section explicitly states<br/>information is absent"]
    NONE --> none_meaning["Section not included<br/>in prompt at all"]
```

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:74-83](), [src/parlant/core/engines/alpha/prompt_builder.py:85-90]()

### Built-In Section Types

`BuiltInSection` enum ([src/parlant/core/engines/alpha/prompt_builder.py:56-72]()) defines standardized section names:

| Section Name | Primary Method | Content Type |
|--------------|----------------|--------------|
| `AGENT_IDENTITY` | `add_agent_identity()` | Agent name, description |
| `CUSTOMER_IDENTITY` | `add_customer_identity()` | Customer name, session ID |
| `INTERACTION_HISTORY` | `add_interaction_history()` | JSON event list |
| `CONTEXT_VARIABLES` | `add_context_variables()` | JSON variable values |
| `GLOSSARY` | `add_glossary()` | Numbered term definitions |
| `GUIDELINE_DESCRIPTIONS` | `add_guidelines_for_message_generation()` | Formatted guideline list |
| `CAPABILITIES` | `add_capabilities_for_message_generation()` | Capability descriptions |
| `STAGED_EVENTS` | `add_staged_tool_events()` | JSON tool call results |

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:56-72]()

## Event Adaptation System

The static method `adapt_event()` ([src/parlant/core/engines/alpha/prompt_builder.py:202-250]()) converts `Event` or `EmittedEvent` objects into JSON strings. This handles special cases like flagged content and tool results.

### Event Adaptation Logic

**Diagram: adapt_event() Processing Flow**
```mermaid
graph TD
    Event["Event | EmittedEvent"] --> adapt_event["PromptBuilder.adapt_event(e)"]
    
    adapt_event --> event_kind{"e.kind"}
    
    event_kind -->|MESSAGE| message_path["cast(MessageEventData, e.data)"]
    event_kind -->|TOOL| tool_path["cast(ToolEventData, e.data)"]
    
    message_path --> flagged_check{"message_data['flagged']?"}
    flagged_check -->|True| censored["data = {censored: True}"]
    flagged_check -->|False| clean_msg["data = {message: text}"]
    
    tool_path --> extract_calls["Extract tool_calls list"]
    
    source_mapping["Map EventSource to string:<br/>CUSTOMER → 'user'<br/>AI_AGENT → 'ai_agent'"]
    
    build_json["json.dumps({...})"]
```

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:202-250]()

## Guideline Formatting Strategies

`PromptBuilder` provides specialized methods for formatting guidelines based on usage context.

### Message Generation Format

`add_guidelines_for_message_generation()` ([src/parlant/core/engines/alpha/prompt_builder.py:548-659]()) creates detailed guideline lists.

**Diagram: Guideline Formatting for Message Generation**
```mermaid
graph TD
    input["GuidelineMatch Sequence"] --> filter["Filter Actionable"]
    filter --> exclude["Exclude Criticality.LOW"]
    exclude --> separate["Separate Agent Intentions"]
    separate --> format["Format Condition + Action + Rationale"]
    format --> add_active["Add GUIDELINE_DESCRIPTIONS (ACTIVE)"]
```

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:548-659]()

### Low Criticality Guidelines

`add_low_criticality_guidelines()` ([src/parlant/core/engines/alpha/prompt_builder.py:661-697]()) formats `Criticality.LOW` guidelines as optional principles. These are added to a specific `"low-criticality-guidelines"` section.

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:661-697]()

## Practical Prompt Construction Examples

### MessageGenerator Prompt Construction

`MessageGenerator._build_prompt()` ([src/parlant/core/engines/alpha/message_generator.py:322-592]()) assembles the prompt for fluid generation.

**Diagram: MessageGenerator Prompt Assembly**
```mermaid
graph TD
    MG["MessageGenerator"] --> PB["PromptBuilder"]
    PB --> S1["General Instructions"]
    PB --> S2["Agent Identity"]
    PB --> S3["Customer Identity"]
    PB --> S4["Context Evaluation Examples"]
    PB --> S5["Interaction Context Header"]
    PB --> S6["Context Variables"]
    PB --> S7["Glossary"]
    PB --> S8["Capabilities"]
    PB --> S9["Guideline Descriptions"]
    PB --> S10["Interaction History"]
    PB --> S11["Tool Call Results"]
```

Sources: [src/parlant/core/engines/alpha/message_generator.py:322-592]()

### Guideline Matcher Prompt Construction

Guideline matching batches use `PromptBuilder` to evaluate relevance. For example, `GenericActionableGuidelineMatchingBatch._build_prompt()` ([src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py:184-211]()) assembles:
1. Interaction history ([src/parlant/core/engines/alpha/prompt_builder.py:354]())
2. Glossary terms ([src/parlant/core/engines/alpha/prompt_builder.py:403]())
3. Guidelines to evaluate ([src/parlant/core/engines/alpha/prompt_builder.py:167]())

Sources: [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py:184-211](), [src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py:184-211]()

## Advanced Features

### Section Editing

`edit_section()` ([src/parlant/core/engines/alpha/prompt_builder.py:185-193]()) enables post-construction modifications using a callback function.

### Property Serialization

The `_prop_to_dict()` method ([src/parlant/core/engines/alpha/prompt_builder.py:109-134]()) handles conversion of complex types including dataclasses and Pydantic models to JSON-serializable formats using a `CustomTypeAdapter`.

### Build Caching

`_call_on_build()` ([src/parlant/core/engines/alpha/prompt_builder.py:100-108]()) caches prompt results to avoid redundant logging or processing if the generated string hasn't changed.

Sources: [src/parlant/core/engines/alpha/prompt_builder.py:100-193]()

---

# Page: Guideline Matching & Filtering

# Guideline Matching & Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/core/engines/alpha/guideline_matching/generic/common.py](src/parlant/core/engines/alpha/guideline_matching/generic/common.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/disambiguation_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/disambiguation_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py](src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_low_criticality_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_low_criticality_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_customer_dependent_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_customer_dependent_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic/response_analysis_batch.py](src/parlant/core/engines/alpha/guideline_matching/generic/response_analysis_batch.py)
- [src/parlant/core/engines/alpha/guideline_matching/generic_guideline_matching_strategy_resolver.py](src/parlant/core/engines/alpha/guideline_matching/generic_guideline_matching_strategy_resolver.py)
- [src/parlant/core/engines/alpha/guideline_matching/guideline_match.py](src/parlant/core/engines/alpha/guideline_matching/guideline_match.py)
- [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py](src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py)
- [src/parlant/core/services/indexing/common.py](src/parlant/core/services/indexing/common.py)
- [src/parlant/core/services/indexing/customer_dependent_action_detector.py](src/parlant/core/services/indexing/customer_dependent_action_detector.py)
- [src/parlant/core/services/indexing/guideline_action_proposer.py](src/parlant/core/services/indexing/guideline_action_proposer.py)
- [src/parlant/core/services/indexing/guideline_agent_intention_proposer.py](src/parlant/core/services/indexing/guideline_agent_intention_proposer.py)
- [src/parlant/core/services/indexing/guideline_continuous_proposer.py](src/parlant/core/services/indexing/guideline_continuous_proposer.py)
- [src/parlant/core/services/indexing/relative_action_proposer.py](src/parlant/core/services/indexing/relative_action_proposer.py)
- [src/parlant/core/services/indexing/tool_running_action_detector.py](src/parlant/core/services/indexing/tool_running_action_detector.py)
- [tests/core/stable/engines/alpha/test_disambiguation_batch.py](tests/core/stable/engines/alpha/test_disambiguation_batch.py)
- [tests/core/stable/engines/alpha/test_guideline_matcher.py](tests/core/stable/engines/alpha/test_guideline_matcher.py)
- [tests/core/stable/services/indexing/test_agent_intention_proposer.py](tests/core/stable/services/indexing/test_agent_intention_proposer.py)
- [tests/core/stable/services/indexing/test_continuous_guideline_proposer.py](tests/core/stable/services/indexing/test_continuous_guideline_proposer.py)
- [tests/core/stable/services/indexing/test_guideline_action_proposer.py](tests/core/stable/services/indexing/test_guideline_action_proposer.py)
- [tests/core/stable/services/indexing/test_relative_action_step_proposer.py](tests/core/stable/services/indexing/test_relative_action_step_proposer.py)
- [tests/core/stable/test_journey_guideline_projection.py](tests/core/stable/test_journey_guideline_projection.py)
- [tests/core/unstable/engines/alpha/test_agent_intention_proposer.py](tests/core/unstable/engines/alpha/test_agent_intention_proposer.py)
- [tests/core/unstable/engines/alpha/test_disambiguation_batch.py](tests/core/unstable/engines/alpha/test_disambiguation_batch.py)
- [tests/core/unstable/engines/alpha/test_guideline_matcher.py](tests/core/unstable/engines/alpha/test_guideline_matcher.py)

</details>



The guideline matching system is responsible for determining which behavioral rules (guidelines) are contextually relevant to the current conversation state. This process acts as a dynamic context engineering layer, filtering thousands of potential rules down to a precise set of instructions that the agent must follow in its next response.

---

## GuidelineMatcher Architecture

The `GuidelineMatcher` is the central coordinator for the matching process. It does not perform matching directly but delegates to a `GuidelineMatchingStrategy` resolved for each guideline.

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:146-157]()

### Data Flow and Processing Loop

The matching process occurs within the `match_guidelines` method, which follows a specific sequence:
1. **Strategy Resolution**: For each input guideline, a strategy is resolved using the `GuidelineMatchingStrategyResolver` [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:220-222]().
2. **Batch Creation**: Guidelines are grouped by their resolved strategy, and each strategy creates `GuidelineMatchingBatch` objects [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:228-231]().
3. **Parallel Execution**: Batches are processed concurrently using `safe_gather` to optimize performance [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:236-241]().
4. **Transformation**: The results are passed back to the strategies for final transformations (e.g., creating transient guidelines for disambiguation) [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:252-255]().

**Diagram: Guideline Matching Pipeline**

```mermaid
flowchart TD
    Start["AlphaEngine calls match_guidelines()"] --> Resolve["GuidelineMatchingStrategyResolver.resolve()"]
    Resolve --> Group["Group Guidelines by Strategy Instance"]
    
    subgraph StrategyExecution["Strategy-Specific Processing"]
        Group --> CreateBatches["Strategy.create_matching_batches()"]
        CreateBatches --> ProcessBatches["Batch.process() (Parallel LLM Calls)"]
    end
    
    ProcessBatches --> Collect["Collect GuidelineMatch results"]
    Collect --> Transform["Strategy.transform_matches() (Disambiguation logic)"]
    Transform --> RelResolver["RelationalResolver.resolve_relationships()"]
    RelResolver --> End["Return GuidelineMatchingResult"]
```

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:197-268](), [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py:236-250]()

---

## Matching Strategies & Batch Types

Parlant uses specialized batches to evaluate different types of behavioral requirements. The `GenericGuidelineMatchingStrategy` categorizes guidelines into these batches to provide specific context to the LLM.

### 1. Observational Batch
Used for guidelines that describe a state or condition without a specific agent action (e.g., "The customer is frustrated"). The goal is to detect if the condition is met to inform downstream logic.
- **Implementation**: `GenericObservationalGuidelineMatchingBatch`
- **Logic**: Evaluates `condition` against `interaction_events`.
- **Sources**: [src/parlant/core/engines/alpha/guideline_matching/generic/observational_batch.py:77-102]()

### 2. Actionable Batch
The standard batch for guidelines that have a specific instruction for the agent.
- **Implementation**: `GenericActionableGuidelineMatchingBatch`
- **Logic**: Determines if the condition is met and if the action is currently applicable.
- **Sources**: [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py:71-97]()

### 3. Previously Applied Batches
These batches handle the "memory" of the agent's behavior. If a guideline was applied in the previous turn, the system checks if it should continue to be applied.
- **Standard**: `GenericPreviouslyAppliedActionableGuidelineMatchingBatch` checks if the condition is met again or if the action was successfully taken [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_batch.py:73-100]().
- **Customer-Dependent**: `GenericPreviouslyAppliedActionableCustomerDependentGuidelineMatchingBatch` handles cases where the action's success depends on a specific customer response [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_previously_applied_actionable_customer_dependent_batch.py:77-107]().

### 4. Disambiguation Batch
When multiple guidelines might apply to a vague user request, the `GenericDisambiguationGuidelineMatchingBatch` identifies the ambiguity and selects the correct target or requests clarification.
- **Trigger**: Activated when a guideline has a `DISAMBIGUATION` relationship to others [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py:149-156]().
- **Sources**: [src/parlant/core/engines/alpha/guideline_matching/generic/disambiguation_batch.py:84-104]()

---

## Contextual Relevance & Scoring

Guideline matching is not a binary filter; it involves a scoring mechanism (relevance scoring) and rationale generation.

### The GuidelineMatch Object
Every successful match produces a `GuidelineMatch` object containing:
- **Score**: A numeric value (typically 1-10) indicating the strength of the match [src/parlant/core/engines/alpha/guideline_matching/guideline_match.py:25-30]().
- **Rationale**: A natural language explanation of why the guideline was selected [src/parlant/core/engines/alpha/guideline_matching/guideline_match.py:31-31]().

### Integration with RelationalResolver
After initial matching, the `RelationalResolver` filters the results based on defined relationships:
- **Priority**: If Guideline A > Guideline B, and both match, B may be filtered out.
- **Dependency**: If A depends on B, A is only applied if B also matches.

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:257-261](), [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py:236-250]()

---

## Mapping Natural Language to Code Entities

The following diagram bridges the gap between the natural language guidelines defined by users and the internal code structures that process them.

**Diagram: From NL Guideline to Execution Batch**

```mermaid
flowchart LR
    subgraph NL_Space["Natural Language Space"]
        Condition["'If the user is angry'"]
        Action["'Apologize and offer a refund'"]
    end

    subgraph Entity_Space["Code Entity Space"]
        G["Guideline Object<br/>(parlant.core.guidelines.Guideline)"]
        GC["GuidelineContent<br/>(parlant.core.guidelines.GuidelineContent)"]
    end

    subgraph Processing_Space["Engine Processing Space"]
        GM["GuidelineMatcher<br/>(parlant.core.engines.alpha.guideline_matching.guideline_matcher.GuidelineMatcher)"]
        Strategy["GenericGuidelineMatchingStrategy<br/>(parlant.core.engines.alpha.guideline_matching.generic.generic_guideline_matching_strategy.GenericGuidelineMatchingStrategy)"]
        Batch["GenericActionableGuidelineMatchingBatch<br/>(parlant.core.engines.alpha.guideline_matching.generic.guideline_actionable_batch.GenericActionableGuidelineMatchingBatch)"]
    end

    Condition --> GC
    Action --> GC
    GC --> G
    G --> GM
    GM --> Strategy
    Strategy --> Batch
```

**Sources:** [src/parlant/core/guidelines.py:44-55](), [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:146-157](), [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py:71-81]()

---

## Response Analysis & Optimization

Once guidelines are matched, the system can perform a `ResponseAnalysis` to ensure the generated response (or planned tool calls) adheres to the matched guidelines.

### ResponseAnalysisBatch
This batch evaluates the "staged" events (messages or tool calls) against the matched guidelines before they are emitted to the user.
- **Context**: Includes `staged_tool_events` and `staged_message_events` [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:57-66]().
- **Output**: A set of `AnalyzedGuideline` objects that flag violations or confirm adherence [src/parlant/core/engines/alpha/guideline_matching/guideline_match.py:38-46]().

**Sources:** [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:128-132](), [src/parlant/core/engines/alpha/guideline_matching/generic/response_analysis_batch.py:54-72]()

### Optimization Policies
The system uses an `OptimizationPolicy` to dynamically adjust how batches are processed, including:
- **Retry Temperatures**: Different LLM temperatures for retrying failed matches [src/parlant/core/engines/alpha/guideline_matching/generic/guideline_actionable_batch.py:102-106]().
- **Batch Sizes**: Determining how many guidelines can be sent in a single LLM prompt based on token limits [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py:279-321]().

**Sources:** [src/parlant/core/engines/alpha/optimization_policy.py:21-40](), [src/parlant/core/engines/alpha/guideline_matching/generic/generic_guideline_matching_strategy.py:89-93]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/agents.py](src/parlant/api/agents.py)
- [src/parlant/api/common.py](src/parlant/api/common.py)
- [src/parlant/api/context_variables.py](src/parlant/api/context_variables.py)
- [src/parlant/api/customers.py](src/parlant/api/customers.py)
- [src/parlant/api/glossary.py](src/parlant/api/glossary.py)
- [src/parlant/api/guidelines.py](src/parlant/api/guidelines.py)
- [src/parlant/core/app_modules/guidelines.py](src/parlant/core/app_modules/guidelines.py)
- [tests/api/test_agents.py](tests/api/test_agents.py)
- [tests/api/test_context_variables.py](tests/api/test_context_variables.py)
- [tests/api/test_customers.py](tests/api/test_customers.py)
- [tests/api/test_glossary.py](tests/api/test_glossary.py)
- [tests/api/test_guidelines.py](tests/api/test_guidelines.py)

</details>



This page documents Parlant's REST API architecture, authorization system, and common patterns across all endpoints. The API is a FastAPI application exposing resource-based REST endpoints organized into primary groups.

For detailed endpoint specifications, see:
- [Entity Management APIs](#8.1) — Agents, Guidelines, Customers, Context Variables, Glossary, Tags
- [Sessions & Events API](#8.2) — Session lifecycle, event creation, and event polling
- [Services & Tools API](#8.3) — Tool service registration and discovery

## API Architecture

Parlant exposes a FastAPI-based REST API organized into endpoint groups by resource type. Each group follows consistent patterns for CRUD operations, authorization, and data transfer.

### Natural Language to Code Entity Mapping

The following diagram maps high-level conversational concepts to the specific code entities that handle them within the API layer.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        NL_Agent["'Agent Personality'"]
        NL_Rule["'Behavioral Rules'"]
        NL_Chat["'Conversation Session'"]
        NL_Tool["'External Capability'"]
    end

    subgraph "Code Entity Space (API Layer)"
        AgentRouter["agents.py<br/>create_router()"]
        GuidelineRouter["guidelines.py<br/>create_router()"]
        SessionRouter["sessions.py<br/>create_router()"]
        ServiceRouter["services.py<br/>create_router()"]
    end

    subgraph "Code Entity Space (Application Layer)"
        App["Application Facade<br/>src/parlant/core/application.py"]
        AgentMod["AgentModule<br/>app_modules/agents.py"]
        GuideMod["GuidelineModule<br/>app_modules/guidelines.py"]
        SessMod["SessionModule<br/>app_modules/sessions.py"]
        ServMod["ServiceRegistry<br/>services/tools/service_registry.py"]
    end

    NL_Agent --> AgentRouter
    NL_Rule --> GuidelineRouter
    NL_Chat --> SessionRouter
    NL_Tool --> ServiceRouter

    AgentRouter --> App
    GuidelineRouter --> App
    SessionRouter --> App
    ServiceRouter --> App

    App --> AgentMod
    App --> GuideMod
    App --> SessMod
    App --> ServMod
```

**Sources**: [src/parlant/api/agents.py:223-227](), [src/parlant/api/guidelines.py:410-415](), [src/parlant/core/application.py:1-50](), [src/parlant/core/app_modules/guidelines.py:59-70]()

## REST API Conventions

### Endpoint Structure

All endpoints follow a resource-based URL pattern. Each module defines an `API_GROUP` constant used for routing and documentation.

| Group | Base Path | Module | API_GROUP |
|-------|-----------|--------|-----------|
| Agents | `/agents` | `api/agents.py` | `"agents"` |
| Guidelines | `/guidelines` | `api/guidelines.py` | `"guidelines"` |
| Sessions | `/sessions` | `api/sessions.py` | `"sessions"` |
| Context Variables | `/context-variables` | `api/context_variables.py` | `"context-variables"` |
| Customers | `/customers` | `api/customers.py` | `"customers"` |
| Glossary | `/terms` | `api/glossary.py` | `"glossary"` |

**Sources**: [src/parlant/api/agents.py:37](), [src/parlant/api/guidelines.py:68](), [src/parlant/api/context_variables.py:43](), [src/parlant/api/customers.py:39](), [src/parlant/api/glossary.py:29]()

### HTTP Status Codes

Standard status codes used across all endpoints:
- `201 Created`: Resource created successfully (e.g., [src/parlant/api/agents.py:231]()).
- `200 OK`: Request successful for reads and updates (e.g., [src/parlant/api/guidelines.py:504]()).
- `204 No Content`: Successful deletion (e.g., [src/parlant/api/customers.py:381]()).
- `422 Unprocessable Content`: Validation error, such as duplicate IDs (e.g., [tests/api/test_guidelines.py:203]()).

## Authorization System

Parlant uses an `AuthorizationPolicy` to gate access to operations. Every router function requires this policy to be injected.

```mermaid
sequenceDiagram
    participant Client
    participant Router as "API Router (FastAPI)"
    participant Auth as "AuthorizationPolicy"
    participant App as "Application Facade"

    Client->>Router: POST /agents {name: "Haxon"}
    Router->>Auth: authorize(request, Operation.CREATE_AGENT)
    Note over Auth: Checks permissions
    Auth-->>Router: Authorized
    Router->>App: agents.create(name="Haxon")
    App-->>Router: Agent Object
    Router-->>Client: 201 Created (AgentDTO)
```

**Sources**: [src/parlant/api/authorization.py:32-115](), [src/parlant/api/agents.py:223-232](), [src/parlant/api/guidelines.py:410-415]()

## DTO Pattern & Conventions

Parlant uses Pydantic models (DTOs) for all request and response bodies, inheriting from `DefaultBaseModel` [src/parlant/core/common.py:48]().

### TypeAlias Annotations
Parlant uses `TypeAlias` with `Annotated` to provide reusable field definitions with rich OpenAPI metadata:

```python
AgentNameField: TypeAlias = Annotated[
    str,
    Field(
        description="The display name of the agent...",
        examples=["Haxon"],
        min_length=1,
        max_length=100,
    ),
]
```

**Sources**: [src/parlant/api/agents.py:48-56](), [src/parlant/api/guidelines.py:71-77](), [src/parlant/api/context_variables.py:62-69]()

### Common DTO Suffixes
| Suffix | Purpose | Example |
|--------|---------|---------|
| `DTO` | Response model | `AgentDTO` [src/parlant/api/agents.py:110]() |
| `CreationParamsDTO` | POST request body | `TermCreationParamsDTO` [src/parlant/api/glossary.py:92]() |
| `UpdateParamsDTO` | PATCH request body | `CustomerUpdateParamsDTO` [src/parlant/api/customers.py:260]() |
| `Path` | URL path parameter | `GuidelineIdPath` [src/parlant/api/guidelines.py:71]() |

## Pagination and Filtering

### Cursor-Based Pagination
For resources like Customers and Sessions, Parlant implements cursor-based pagination to handle large datasets efficiently.

```python
class PaginatedCustomersDTO(DefaultBaseModel):
    items: Sequence[CustomerDTO]
    total_count: int
    has_more: bool
    next_cursor: str | None = None
```

**Sources**: [src/parlant/api/customers.py:160-166](), [src/parlant/core/app_modules/common.py:29-30]()

### Filtering Patterns
List endpoints often support filtering via `TagId`.
- **Guidelines**: `GET /guidelines?tag_id=...` [src/parlant/api/guidelines.py:473]()
- **Glossary**: `GET /terms?tag_id=...` [src/parlant/api/glossary.py:201]()
- **Context Variables**: `GET /context-variables?tag_id=...` [src/parlant/api/context_variables.py:491]()

## Error Handling

Parlant maps core exceptions (like `ItemNotFoundError`) to standard HTTP responses within the API layer.

| Core Exception | HTTP Status | API Behavior |
|----------------|-------------|--------------|
| `ItemNotFoundError` | `404 Not Found` | Raised when a specific ID does not exist [src/parlant/api/guidelines.py:525-531](). |
| `ValueError` | `400 Bad Request` | Often used for invalid business logic transitions. |
| Pydantic `ValidationError` | `422 Unprocessable` | Automatically handled by FastAPI for DTO mismatches. |

**Sources**: [src/parlant/api/guidelines.py:525-531](), [tests/api/test_guidelines.py:203]()

---
For details on specific endpoints, see the child pages:
- [Entity Management APIs](#8.1)
- [Sessions & Events API](#8.2)
- [Services & Tools API](#8.3)

---

# Page: Entity Management APIs

# Entity Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/agents.py](src/parlant/api/agents.py)
- [src/parlant/api/canned_responses.py](src/parlant/api/canned_responses.py)
- [src/parlant/api/capabilities.py](src/parlant/api/capabilities.py)
- [src/parlant/api/common.py](src/parlant/api/common.py)
- [src/parlant/api/context_variables.py](src/parlant/api/context_variables.py)
- [src/parlant/api/customers.py](src/parlant/api/customers.py)
- [src/parlant/api/glossary.py](src/parlant/api/glossary.py)
- [src/parlant/api/guidelines.py](src/parlant/api/guidelines.py)
- [src/parlant/api/relationships.py](src/parlant/api/relationships.py)
- [src/parlant/api/tags.py](src/parlant/api/tags.py)
- [src/parlant/core/app_modules/guidelines.py](src/parlant/core/app_modules/guidelines.py)
- [src/parlant/core/app_modules/tags.py](src/parlant/core/app_modules/tags.py)
- [src/parlant/core/canned_responses.py](src/parlant/core/canned_responses.py)
- [src/parlant/core/capabilities.py](src/parlant/core/capabilities.py)
- [src/parlant/core/common.py](src/parlant/core/common.py)
- [src/parlant/core/relationships.py](src/parlant/core/relationships.py)
- [tests/api/test_agents.py](tests/api/test_agents.py)
- [tests/api/test_canned_responses.py](tests/api/test_canned_responses.py)
- [tests/api/test_capabilities.py](tests/api/test_capabilities.py)
- [tests/api/test_context_variables.py](tests/api/test_context_variables.py)
- [tests/api/test_customers.py](tests/api/test_customers.py)
- [tests/api/test_glossary.py](tests/api/test_glossary.py)
- [tests/api/test_guidelines.py](tests/api/test_guidelines.py)
- [tests/api/test_relationships.py](tests/api/test_relationships.py)
- [tests/api/test_tags.py](tests/api/test_tags.py)
- [tests/core/stable/test_relationships.py](tests/core/stable/test_relationships.py)

</details>



## Purpose and Scope

This page documents the REST API endpoints for creating, reading, updating, and deleting core entities in the Parlant system. These entities define agent behavior, organize data, and store configuration.

**Covered entities:**
- **Agents** - AI personalities with specific behavioral configurations
- **Guidelines** - Conditional rules that control agent behavior  
- **Customers** - End users who interact with agents
- **Context Variables** - Dynamic data available during conversations
- **Glossary Terms** - Domain-specific vocabulary definitions
- **Tags** - Labels for organizing and filtering entities
- **Capabilities** - Semantic signals for agent task relevance
- **Canned Responses** - Pre-defined templates for standardized agent output

For session management and event streaming APIs, see [Sessions & Events API](8.2).  
For service and tool integration APIs, see [Services & Tools API](8.3).

---

## Entity Relationship Overview

The following diagram shows how entities relate to each other and which support tagging:

```mermaid
graph TB
    Agent["Agent<br/>(AgentDTO)"]
    Guideline["Guideline<br/>(GuidelineDTO)"]
    Customer["Customer<br/>(CustomerDTO)"]
    ContextVar["Context Variable<br/>(ContextVariableDTO)"]
    Term["Glossary Term<br/>(TermDTO)"]
    Tag["Tag<br/>(TagDTO)"]
    Tool["Tool<br/>(ToolDTO)"]
    Capability["Capability<br/>(CapabilityDTO)"]
    CannedResponse["Canned Response<br/>(CannedResponseDTO)"]
    
    Agent -->|"tagged with"| Tag
    Guideline -->|"tagged with"| Tag
    Customer -->|"tagged with"| Tag
    ContextVar -->|"tagged with"| Tag
    Term -->|"tagged with"| Tag
    Capability -->|"tagged with"| Tag
    
    Guideline -->|"associated with"| Tool
    ContextVar -->|"fetched by"| Tool
    
    Guideline -->|"relates to"| Guideline
    Guideline -->|"relates to"| Tag
    Guideline -->|"uses"| CannedResponse
```

**Sources:** [src/parlant/api/agents.py:37-130](), [src/parlant/api/guidelines.py:68-109](), [src/parlant/api/customers.py:39-158](), [src/parlant/api/context_variables.py:43-228](), [src/parlant/api/glossary.py:29-154](), [src/parlant/api/tags.py:24-41](), [src/parlant/core/capabilities.py:50-60]()

---

## Common API Patterns

### Standard CRUD Operations

All entity APIs follow REST conventions:

| Method | Path Pattern | Operation | Returns |
|--------|-------------|-----------|---------|
| `POST` | `/{entity}` | Create new entity | 201 Created |
| `GET` | `/{entity}` | List all entities | 200 OK |
| `GET` | `/{entity}/{id}` | Read one entity | 200 OK |
| `PATCH` | `/{entity}/{id}` | Update entity | 200 OK |
| `DELETE` | `/{entity}/{id}` | Delete entity | 204 No Content |

### Request/Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI<br/>APIRouter"
    participant Auth as "AuthorizationPolicy"
    participant App as "Application"
    participant Store as "AgentStore"
    
    Client->>FastAPI: "POST /agents"
    FastAPI->>Auth: "authorize(Operation.CREATE_AGENT)"
    Auth-->>FastAPI: "authorized"
    FastAPI->>App: "agents.create()"
    App->>Store: "create_agent()"
    Store-->>App: Agent
    App-->>FastAPI: Agent
    FastAPI-->>Client: "AgentDTO (201)"
```

**Sources:** [src/parlant/api/agents.py:223-255](), [src/parlant/api/authorization.py:19-24]()

### DTO Pattern

APIs use Data Transfer Objects for type-safe request/response handling:

- **Creation params:** `{Entity}CreationParamsDTO` 
- **Update params:** `{Entity}UpdateParamsDTO`
- **Response:** `{Entity}DTO`

Example from agents API:
- `AgentCreationParamsDTO` [src/parlant/api/agents.py:142-168]()
- `AgentUpdateParamsDTO` [src/parlant/api/agents.py:204-221]()
- `AgentDTO` [src/parlant/api/agents.py:110-130]()

### Tag Support

Most entities support tag associations for organization and filtering:

**Creation with tags:**
```json
{
  "name": "entity_name",
  "tags": ["tag_id_1", "tag_id_2"]
}
```

**Adding/removing tags:**
```json
{
  "tags": {
    "add": ["new_tag"],
    "remove": ["old_tag"]
  }
}
```

**Filtering by tag:**
```
GET /guidelines?tag_id=sales_team
```

**Sources:** [src/parlant/api/agents.py:192-202](), [src/parlant/api/guidelines.py:180-190](), [src/parlant/api/customers.py:242-255]()

---

## Agents API

Agents represent AI personalities with specific behavioral configurations.

### Endpoints

| Method | Path | Operation ID | Description |
|--------|------|--------------|-------------|
| `POST` | `/agents` | `create_agent` | Create new agent |
| `GET` | `/agents` | `list_agents` | List all agents |
| `GET` | `/agents/{agent_id}` | `read_agent` | Get agent details |
| `PATCH` | `/agents/{agent_id}` | `update_agent` | Update agent |
| `DELETE` | `/agents/{agent_id}` | `delete_agent` | Delete agent |

### Composition Modes

Agents support different response generation strategies via `composition_mode`:

| Mode | Enum Value | Behavior |
|------|------------|----------|
| Fluid | `"fluid"` | LLM-based free-form generation |
| Strict Canned | `"strict_canned"` | Template-only responses |
| Canned Fluid | `"canned_fluid"` | Templates with LLM fallback |
| Composited Canned | `"composited_canned"` | Mix of templates and LLM content |

Default is `"fluid"`. [src/parlant/api/common.py:30-44]()

### Custom IDs

Agents can be created with custom identifiers for consistency across deployments:

```json
{
  "id": "my-support-agent",
  "name": "Support Agent"
}
```

The custom ID must be unique. [tests/api/test_agents.py:354-391]() (reference to standard test suite behavior).

**Sources:** [src/parlant/api/agents.py:1-222](), [src/parlant/api/common.py:30-73](), [tests/api/test_agents.py:26-146]()

---

## Guidelines API

Guidelines define conditional behaviors using condition-action pairs.

### Endpoints

| Method | Path | Operation ID | Description |
|--------|------|--------------|-------------|
| `POST` | `/guidelines` | `create_guideline` | Create guideline |
| `GET` | `/guidelines` | `list_guidelines` | List guidelines |
| `GET` | `/guidelines?tag_id={tag}` | `list_guidelines` | Filter by tag |
| `GET` | `/guidelines/{guideline_id}` | `read_guideline` | Get guideline with relationships |
| `PATCH` | `/guidelines/{guideline_id}` | `update_guideline` | Update guideline |
| `DELETE` | `/guidelines/{guideline_id}` | `delete_guideline` | Delete guideline |

### Criticality Levels

Guidelines have three criticality levels affecting execution priority:

| Level | Enum Value | Usage |
|-------|------------|-------|
| Low | `"low"` | Optional behaviors |
| Medium | `"medium"` | Standard behaviors (default) |
| High | `"high"` | Critical behaviors that must be followed |

Defined in [src/parlant/api/common.py:184-192]().

### Relationship Types

Guidelines can relate to other guidelines or tags via `RelationshipKind`:

| Type | Enum Value | Meaning |
|------|------------|---------|
| Entailment | `"entailment"` | If source applies, target must follow |
| Priority | `"priority"` | Source takes precedence over target |
| Dependency | `"dependency"` | Source requires target to be satisfied first |
| Disambiguation | `"disambiguation"` | Source clarifies when target applies |
| Reevaluation | `"reevaluation"` | Source triggers target to be checked again |

Defined in [src/parlant/core/relationships.py:22-26]().

### Tool Associations

Guidelines can be associated with tools for automatic invocation when conditions are met:

```json
{
  "tool_associations": {
    "add": [
      {
        "service_name": "pricing_service",
        "tool_name": "get_prices"
      }
    ]
  }
}
```

Associations are managed via the `GuidelineToolAssociationUpdateParamsDTO` [src/parlant/api/guidelines.py:133-141]().

**Sources:** [src/parlant/api/guidelines.py:1-250](), [src/parlant/api/common.py:151-221](), [tests/api/test_guidelines.py:67-173]()

---

## Customers API

Customers represent end users who interact with agents through sessions.

### Endpoints

| Method | Path | Operation ID | Description |
|--------|------|--------------|-------------|
| `POST` | `/customers` | `create_customer` | Create customer |
| `GET` | `/customers` | `list_customers` | List customers (with pagination) |
| `GET` | `/customers/{customer_id}` | `read_customer` | Get customer details |
| `PATCH` | `/customers/{customer_id}` | `update_customer` | Update customer |
| `DELETE` | `/customers/{customer_id}` | `delete_customer` | Delete customer |

### Metadata Management

Customer metadata stores arbitrary string key-value pairs:

```json
{
  "metadata": {
    "set": {
      "email": "customer@example.com",
      "tier": "premium"
    },
    "unset": ["old_tier"]
  }
}
```

The `set` operation adds or updates fields, while `unset` removes them. [src/parlant/api/customers.py:206-214]()

### Pagination

Customer listing supports cursor-based pagination:
- `limit`: Max items to return [src/parlant/api/customers.py:115-123]().
- `cursor`: Pagination cursor [src/parlant/api/customers.py:125-131]().
- `sort`: Sort direction (`asc`/`desc`) [src/parlant/api/customers.py:133-139]().

**Sources:** [src/parlant/api/customers.py:41-187](), [src/parlant/core/app_modules/customers.py:30-33]()

---

## Context Variables API

Context variables store dynamic data available during conversations.

### Freshness Rules

Variables can auto-update based on cron expressions in `freshness_rules`:

```json
{
  "name": "UserBalance",
  "freshness_rules": "0 8,20 * * *"
}
```

This variable will automatically refresh at 8:00 AM and 8:00 PM daily. [src/parlant/api/context_variables.py:46-51]()

### Key-Value Storage

Variables store separate values per customer or tag using string keys:

**Set value for key:**
```http
PUT /context-variables/{variable_id}/{key}
Content-Type: application/json

{
  "data": {
    "balance": 5000.50,
    "currency": "USD"
  }
}
```

The `data` field accepts any `JSONSerializableDTO`. [src/parlant/api/context_variables.py:153-160]()

**Sources:** [src/parlant/api/context_variables.py:1-262](), [tests/api/test_context_variables.py:41-129]()

---

## Glossary API

Glossary terms define domain-specific vocabulary and synonyms.

### Term Structure

```json
{
  "name": "Gas",
  "description": "A unit in Ethereum...",
  "synonyms": ["Transaction Fee", "Blockchain Fuel"],
  "tags": ["blockchain"]
}
```

Terms include a name, detailed description, and a sequence of synonyms used for semantic matching. [src/parlant/api/glossary.py:32-58]()

**Sources:** [src/parlant/api/glossary.py:1-209](), [src/parlant/core/glossary.py:26-27]()

---

## Tags API

Tags provide a flexible labeling system for organizing and filtering all entity types.

### Endpoints

| Method | Path | Operation ID | Description |
|--------|------|--------------|-------------|
| `POST` | `/tags` | `create_tag` | Create tag |
| `GET` | `/tags` | `list_tags` | List all tags |
| `GET` | `/tags/{tag_id}` | `read_tag` | Get tag details |
| `PATCH` | `/tags/{tag_id}` | `update_tag` | Update tag name |
| `DELETE` | `/tags/{tag_id}` | `delete_tag` | Delete tag |

**Sources:** [src/parlant/api/tags.py:85-233](), [src/parlant/core/tags.py:22-28]()

---

## Capabilities API

Capabilities define semantic signals that agents use to determine task relevance.

### Capability Structure

```mermaid
classDiagram
    class CapabilityDTO {
        +CapabilityId id
        +datetime creation_utc
        +string title
        +string description
        +string[] signals
        +TagId[] tags
    }
```

Capabilities include a list of `signals`—natural language strings that, when matched against user input or context, indicate the capability is relevant. [src/parlant/core/capabilities.py:50-60]()

**Sources:** [src/parlant/core/capabilities.py:47-60](), [src/parlant/api/capabilities.py:1-50]()

---

## Implementation Details

### ID Generation

Entities are identified by a `UniqueId`, typically generated using `nanoid` (size 10) or `uuid4`. [src/parlant/core/common.py:179-188]()

### Persistence Flow

The system uses a Document-based storage pattern:

```mermaid
sequenceDiagram
    participant App as "Application Module"
    participant Store as "EntityStore"
    participant DB as "DocumentDatabase"
    participant FS as "JSON Files"
    
    App->>Store: "create_entity(params)"
    Store->>Store: "generate_id()"
    Store->>DB: "collection.insert(document)"
    DB->>FS: "write to {collection}.json"
    FS-->>DB: "ack"
    DB-->>Store: "ack"
    Store-->>App: "Entity object"
```

**Sources:** [src/parlant/core/common.py:153-188](), [src/parlant/core/capabilities.py:166-230]()

### Error Handling

| Code | Detail | Cause |
|------|--------|-------|
| `404` | `ItemNotFoundError` | Item ID does not exist in store [src/parlant/core/common.py:142-148]() |
| `422` | `Validation Error` | Invalid cron, duplicate ID, or missing fields [src/parlant/api/context_variables.py:302-305]() |
| `403` | `Forbidden` | Authorization failure [src/parlant/api/authorization.py:19-24]() |

**Sources:** [src/parlant/core/common.py:142-148](), [src/parlant/api/context_variables.py:302-305]()

---

# Page: Sessions & Events API

# Sessions & Events API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/evaluations.py](src/parlant/api/evaluations.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [tests/api/test_evaluations.py](tests/api/test_evaluations.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)

</details>



This page documents the REST API endpoints for managing sessions and events in Parlant. These endpoints enable clients to create conversations, post messages, retrieve responses, and inspect agent behavior. For conceptual information about what sessions and events are, see [Core Concepts](#3). For details on how the engine processes events, see [AlphaEngine Processing Loop](#4.2).

---

## Overview

The Sessions & Events API provides the primary interface for conversational interactions. Key capabilities include:

- **Session Management**: CRUD operations for conversation sessions.
- **Event Operations**: Creating messages, retrieving responses, managing event lifecycle.
- **Event Polling**: Efficient mechanisms for clients to wait for new events via long-polling.
- **Inspection**: Detailed traces for debugging agent behavior, including guideline matching and tool calls.
- **Moderation**: Content filtering for customer messages using external providers like Lakera Guard.

All endpoints are defined in [src/parlant/api/sessions.py]() and use DTOs that map to core domain entities in [src/parlant/core/sessions.py]().

**Sources**: [src/parlant/api/sessions.py:1-2170](), [src/parlant/core/sessions.py:1-1200]()

---

## Session Lifecycle

### Session Entity Structure

A session represents an ongoing conversation between an agent and a customer. The core structure:

```mermaid
classDiagram
    class SessionDTO {
        +SessionId id
        +AgentId agent_id
        +CustomerId customer_id
        +datetime creation_utc
        +string title
        +SessionModeDTO mode
        +ConsumptionOffsetsDTO consumption_offsets
        +Mapping metadata
        +Set labels
    }
    
    class SessionModeDTO {
        <<enumeration>>
        AUTO
        MANUAL
    }
    
    class ConsumptionOffsetsDTO {
        +int client
    }
    
    SessionDTO --> SessionModeDTO
    SessionDTO --> ConsumptionOffsetsDTO
```

**Sources**: [src/parlant/api/sessions.py:219-234](), [src/parlant/core/sessions.py:250-261]()

### Creating Sessions

**Endpoint**: `POST /sessions`

Creates a new conversation session. If no `customer_id` is provided, a guest customer is automatically created.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `agent_id` | `AgentId` | Yes | The agent handling this session |
| `customer_id` | `CustomerId` | No | Customer ID (creates guest if omitted) |
| `title` | `string` | No | Descriptive title for the session |
| `metadata` | `Mapping` | No | Custom metadata key-value pairs |
| `labels` | `Set[string]` | No | Labels for categorization |

**Example Request**:
```json
{
  "agent_id": "ag_123xyz",
  "customer_id": "cust_123xy",
  "title": "Product inquiry session",
  "metadata": {"project": "demo", "priority": "high"},
  "labels": ["vip"]
}
```

**Query Parameters**:
- `allow_greeting` (boolean): If true, the agent sends an initial greeting without waiting for customer input.

**Sources**: [src/parlant/api/sessions.py:1311-1367](), [src/parlant/core/app_modules/sessions.py:180-203]()

### Reading and Listing Sessions

**Endpoint**: `GET /sessions/{session_id}`
Retrieves a single session by ID.

**Endpoint**: `GET /sessions`
Retrieves sessions with pagination (`limit`, `cursor`) and filtering (`agent_id`, `customer_id`, `labels`).

**Sources**: [src/parlant/api/sessions.py:1369-1427](), [src/parlant/core/app_modules/sessions.py:205-232]()

### Updating Sessions

**Endpoint**: `PATCH /sessions/{session_id}`

Updates session properties. All fields are optional.

| Field | Type | Description |
|-------|------|-------------|
| `title` | `string` | Update session title |
| `mode` | `SessionModeDTO` | Switch between auto/manual mode |
| `consumption_offsets` | `ConsumptionOffsetsDTO` | Update client's read position |
| `metadata` | `SessionMetadataUpdateParamsDTO` | Add/remove metadata |
| `labels` | `SessionLabelsUpdateParamsDTO` | Upsert/remove labels |

**Sources**: [src/parlant/api/sessions.py:1429-1470](), [src/parlant/core/app_modules/sessions.py:42-52]()

---

## Session Modes

Sessions operate in two modes that control automatic response behavior:

```mermaid
stateDiagram-v2
    [*] --> AUTO: Default
    AUTO --> MANUAL: Set mode=manual
    MANUAL --> AUTO: Set mode=auto
    
    state AUTO {
        [*] --> WaitingForCustomer
        WaitingForCustomer --> Processing: Customer event arrives
        Processing --> WaitingForCustomer: Response complete
    }
    
    state MANUAL {
        [*] --> HumanControlled
        note right of HumanControlled
            Events do not trigger
            automatic agent responses
        end note
    }
```

| Mode | Behavior |
|------|----------|
| `AUTO` | Customer events automatically trigger agent processing and responses. |
| `MANUAL` | Events are stored but do not trigger agent processing; human agents can post messages on behalf of the AI agent. |

**Sources**: [src/parlant/core/sessions.py:235-236](), [src/parlant/api/sessions.py:174-179]()

---

## Event Types & Structure

### Event Entity Model

Events are the fundamental units of interaction. Each event has:

```mermaid
classDiagram
    class EventDTO {
        +EventId id
        +EventSourceDTO source
        +EventKindDTO kind
        +int offset
        +datetime creation_utc
        +string trace_id
        +JSONSerializable data
        +Mapping metadata
        +bool deleted
    }
    
    class EventKindDTO {
        <<enumeration>>
        MESSAGE
        TOOL
        STATUS
        CUSTOM
    }
    
    class EventSourceDTO {
        <<enumeration>>
        CUSTOMER
        CUSTOMER_UI
        HUMAN_AGENT
        HUMAN_AGENT_ON_BEHALF_OF_AI_AGENT
        AI_AGENT
        SYSTEM
    }
    
    EventDTO --> EventKindDTO
    EventDTO --> EventSourceDTO
```

**Sources**: [src/parlant/api/sessions.py:406-422](), [src/parlant/core/sessions.py:114-126]()

### Event Kinds

#### MESSAGE Events
Represent textual messages. The `data` field contains `message`, `participant`, and optional `flagged`, `tags`, `canned_responses`, and `chunks` (for streaming).

**Sources**: [src/parlant/core/sessions.py:148-158](), [src/parlant/api/sessions.py:852-865]()

#### TOOL Events
Record tool/function executions. The `data` field contains `tool_calls`, including `arguments` and `result`. Results can include `control` options (mode/lifespan) and `guidelines` (transient guidelines).

**Sources**: [src/parlant/core/sessions.py:175-192](), [src/parlant/api/sessions.py:587-596]()

#### STATUS Events
Communicate agent processing state (e.g., `typing`, `processing`, `ready`).

**Sources**: [src/parlant/core/sessions.py:194-207](), [src/parlant/api/sessions.py:98-109]()

---

## Creating Events

### Customer Messages and Moderation

**Endpoint**: `POST /sessions/{session_id}/events`

When a customer message is posted, it can undergo moderation.

| Moderation Level | Behavior |
|------------------|----------|
| `none` | No moderation. |
| `auto` | Standard moderation. |
| `paranoid` | Uses `LakeraGuard` for jailbreak detection. |

**Processing Flow**:
```mermaid
sequenceDiagram
    participant C as Client
    participant API as POST /sessions/{id}/events
    participant SM as SessionModule
    participant MS as ModerationService
    participant Store as SessionStore
    participant Engine as AlphaEngine

    C->>API: "POST event (message)"
    API->>SM: "create_customer_message()"
    SM->>MS: "Moderate content"
    SM->>Store: "create_event()"
    
    alt Session mode = AUTO
        SM->>Engine: "dispatch_processing_task()"
        Note over Engine: "Asynchronous processing"
    end
    
    SM-->>API: "Event"
    API-->>C: "201 Created"
```

**Sources**: [src/parlant/api/sessions.py:1529-1653](), [src/parlant/core/app_modules/sessions.py:254-310](), [src/parlant/core/app_modules/sessions.py:93-100]()

---

## Retrieving and Polling Events

### Event Polling Mechanism

**Endpoint**: `GET /sessions/{session_id}/events`

Parlant supports efficient event retrieval using `min_offset` and `wait_for_data`.

| Parameter | Description |
|-----------|-------------|
| `min_offset` | Return only events with offset ≥ this value. |
| `wait_for_data` | Seconds to wait for new events (long-polling). |

**Sources**: [src/parlant/api/sessions.py:1772-1856](), [src/parlant/core/app_modules/sessions.py:136-179]()

### Event Streaming (SSE)

Clients can use the `GET /sessions/{session_id}/events` endpoint with an `Accept: text/event-stream` header to receive events as a Server-Sent Events stream.

**Sources**: [src/parlant/api/sessions.py:1806-1845]()

---

## Event Inspection

**Endpoint**: `GET /sessions/{session_id}/events/{event_id}/inspection`

Provides a deep dive into why an event occurred.

```mermaid
graph TD
    subgraph "Inspection Data"
        Prep["Preparation Iterations<br/>Guideline Matches<br/>Tool Calls"]
        Gen["Message Generations<br/>LLM Prompts<br/>Revisions"]
        Tools["Tool Execution Details"]
    end
    
    Event["Event ID"] --> Prep
    Event --> Gen
    Event --> Tools
```

**Sources**: [src/parlant/api/sessions.py:1984-2170](), [src/parlant/core/sessions.py:569-576]()

---

## Deleting Events (Rollback)

**Endpoint**: `DELETE /sessions/{session_id}/events?min_offset={offset}`

Deletes events from a specific offset. To maintain consistency, deletion must start at the beginning of a `trace_id`.

**Sources**: [src/parlant/api/sessions.py:1924-1982](), [src/parlant/core/app_modules/sessions.py:461-507]()

---

## Authorization

The `Operation` enum in `authorization.py` controls access to these endpoints.

| Operation | Default (Dev) | Description |
|-----------|---------------|-------------|
| `CREATE_CUSTOMER_EVENT` | Allow | Post a message as a customer. |
| `LIST_EVENTS` | Allow | Fetch session history. |
| `READ_EVENT_INSPECTION` | Allow | Debug agent logic. |
| `DELETE_EVENTS` | Allow | Rollback conversation. |

**Sources**: [src/parlant/api/authorization.py:102-122](), [src/parlant/api/authorization.py:176-203]()

---

# Page: Services & Tools API

# Services & Tools API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/services.py](src/parlant/api/services.py)
- [src/parlant/core/services/tools/mcp_service.py](src/parlant/core/services/tools/mcp_service.py)
- [src/parlant/core/services/tools/service_registry.py](src/parlant/core/services/tools/service_registry.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/stable/engines/alpha/test_mcp.py](tests/core/stable/engines/alpha/test_mcp.py)
- [tests/core/stable/services/tools/test_mcp_client.py](tests/core/stable/services/tools/test_mcp_client.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/core/stable/test_capability_vector_store.py](tests/core/stable/test_capability_vector_store.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)

</details>



The Services & Tools API provides endpoints for managing external tool service integrations and interacting with individual tools within the Parlant system. This API enables registration, configuration, and lifecycle management of three primary types of service integrations: SDK-based services, OpenAPI-based services, and MCP (Model Context Protocol) services. Each service exposes tools that can be discovered, resolved, and invoked by agents during conversation processing.

This page documents both service-level operations (creating, listing, deleting services) and tool-level operations (discovering, resolving, and invoking individual tools) managed by the `ServiceRegistry`.

**Sources:** [src/parlant/api/services.py:37-55](), [src/parlant/core/services/tools/service_registry.py:53-103]()

## Service Integration Types

Parlant supports three distinct service integration patterns. Services act as containers for tools, with each service type providing different capabilities and integration methods.

### Service Types and Implementation

The system maps API-level `ToolServiceKindDTO` values to specific `ToolService` implementations managed by the `ServiceDocumentRegistry`.

```mermaid
graph TB
    subgraph "API Service Kinds"
        SDK["ToolServiceKindDTO.SDK"]
        OpenAPI["ToolServiceKindDTO.OPENAPI"] 
        MCP["ToolServiceKindDTO.MCP"]
    end
    
    subgraph "Core Service Implementations"
        PluginClient["PluginClient<br/>(HTTP SDK Client)"]
        OpenAPIClient["OpenAPIClient<br/>(Spec Parser)"]
        MCPToolClient["MCPToolClient<br/>(MCP Protocol)"]
        LocalToolService["LocalToolService<br/>(In-process Python)"]
    end
    
    subgraph "Persistence & Registry"
        ServiceDocumentRegistry["ServiceDocumentRegistry<br/>(ServiceRegistry Interface)"]
        ToolServicesCollection["DocumentCollection[_ToolServiceDocument]"]
    end
    
    SDK --> PluginClient
    OpenAPI --> OpenAPIClient
    MCP --> MCPToolClient
    
    PluginClient --> ServiceDocumentRegistry
    OpenAPIClient --> ServiceDocumentRegistry
    MCPToolClient --> ServiceDocumentRegistry
    LocalToolService --> ServiceDocumentRegistry
    
    ServiceDocumentRegistry --> ToolServicesCollection
```

**Sources:** [src/parlant/api/services.py:40-55](), [src/parlant/core/services/tools/service_registry.py:125-154](), [src/parlant/core/services/tools/service_registry.py:215-225]()

### SDK Services (`PluginClient`)
SDK services implement the Parlant plugin protocol. The `PluginClient` communicates with a `PluginServer` that hosts tools decorated with `@tool`. This pattern supports bidirectional communication and streaming results.

**Configuration:** `SDKServiceParamsDTO` requires a `url` pointing to the service's base address [src/parlant/api/services.py:70-81]().

### OpenAPI Services (`OpenAPIClient`)
OpenAPI services integrate via OpenAPI 3.0 specifications. The `OpenAPIClient` parses the specification (from a URL or local file) to generate tool definitions [src/parlant/core/services/tools/openapi.py:37-55]().

**Configuration:** `OpenAPIServiceParamsDTO` requires a `url` (service base) and a `source` (path or URL to the JSON/YAML spec) [src/parlant/api/services.py:101-113]().

### MCP Services (`MCPToolClient`)
MCP services use the Model Context Protocol. The `MCPToolClient` manages connections to MCP servers, handling protocol-specific handshakes and tool listing [src/parlant/core/services/tools/mcp_service.py:141-163]().

**Configuration:** `MCPServiceParamsDTO` requires a `url` for the MCP endpoint [src/parlant/api/services.py:116-128]().

## Service Management Endpoints

The Services API exposes endpoints for lifecycle management, delegating to the `Application` facade which interacts with the `ServiceRegistry`.

```mermaid
graph LR
    subgraph "FastAPI Router (services.py)"
        PUT["PUT /services/{name}<br/>update_tool_service"]
        DELETE["DELETE /services/{name}<br/>delete_service"]
        LIST["GET /services<br/>list_tool_services"]
        READ["GET /services/{name}<br/>read_tool_service"]
    end
    
    subgraph "Application Facade"
        App["Application"]
    end
    
    subgraph "Core Registry Logic"
        SR["ServiceDocumentRegistry"]
        DB["DocumentDatabase"]
    end
    
    PUT --> App
    DELETE --> App
    LIST --> App
    READ --> App
    
    App --> SR
    SR --> DB
```

**Sources:** [src/parlant/api/services.py:299-515](), [src/parlant/core/services/tools/service_registry.py:125-154]()

### Service Creation and Updates
The `PUT /services/{name}` endpoint handles both creation and updates. It validates that the URL includes a scheme (`http://` or `https://`) and instantiates the appropriate client [src/parlant/api/services.py:330-345]().

### Service Persistence
The `ServiceDocumentRegistry` persists service configurations in a `DocumentCollection` named `tool_services` [src/parlant/core/services/tools/service_registry.py:198-202](). It uses a migration helper to handle schema versions (e.g., migrating from `0.1.0` to `0.2.0`) [src/parlant/core/services/tools/service_registry.py:168-188]().

### Tool Discovery
When a service is read via `GET /services/{name}`, the registry retrieves the running service instance and calls its `list_tools()` method to provide the full list of capabilities [src/parlant/api/services.py:448-468]().

## Data Models and Configuration

| DTO Class | Purpose | Key Fields |
|-----------|---------|------------|
| `ServiceDTO` | Service representation in API | `name`, `kind`, `url`, `tools` |
| `ServiceUpdateParamsDTO` | Request body for updates | `kind`, `sdk`, `openapi`, `mcp` |
| `SDKServiceParamsDTO` | SDK-specific config | `url` |
| `OpenAPIServiceParamsDTO` | OpenAPI-specific config | `url`, `source` |
| `MCPServiceParamsDTO` | MCP-specific config | `url` |

**Sources:** [src/parlant/api/services.py:161-177](), [src/parlant/api/services.py:195-217]()

## Implementation Details: `ServiceDocumentRegistry`

The `ServiceDocumentRegistry` is the central coordinator for all tool services.

### Initialization and Lifecycle
During `__aenter__`, the registry:
1. Initializes the `tool_services` collection [src/parlant/core/services/tools/service_registry.py:198-202]().
2. Loads all persisted service documents from the database [src/parlant/core/services/tools/service_registry.py:212]().
3. Deserializes and starts each service client (e.g., `PluginClient`, `MCPToolClient`), adding them to an `AsyncExitStack` for clean shutdown [src/parlant/core/services/tools/service_registry.py:215-225]().

### Tool Resolution
When the engine needs to execute a tool, it uses the registry to find the service by name and then calls `read_tool` or `call_tool` on that specific service instance [src/parlant/core/services/tools/service_registry.py:67-70]().

### NLP and Moderation Services
The registry also provides access to `NLPService` and `ModerationService` instances, which are typically provided via a provider function during registry initialization [src/parlant/core/services/tools/service_registry.py:134-147]().

**Sources:** [src/parlant/core/services/tools/service_registry.py:125-225](), [src/parlant/core/services/tools/service_registry.py:78-97]()

## Error Handling

The API and Registry implement specific error patterns:
* **422 Unprocessable Content:** Raised if the service URL is missing a scheme or if parameters for the specified `kind` are missing [src/parlant/api/services.py:330-345]().
* **404 Not Found:** Raised when attempting to read or delete a service that does not exist in the registry [src/parlant/api/services.py:442-446]().
* **ToolError:** Raised by specific clients (like `OpenAPIClient`) if tool arguments do not match the expected schema [tests/core/stable/services/tools/test_openapi.py:114-134]().

**Sources:** [src/parlant/api/services.py:442-446](), [src/parlant/core/tools.py:36-44]()

---

# Page: Client Interfaces

# Client Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This page provides an overview of the three primary ways to interact with a Parlant server: the Python SDK, the CLI client, and the Web UI. It details the architecture of these interfaces and how they bridge the gap between natural language agent definitions and the underlying code entities.

For detailed implementation guides, see the child pages:
- [Python SDK](#9.1) — Guide to using `parlant.sdk` for programmatic agent definition and declarative behavior specification.
- [CLI Client](#9.2) — Documentation for the `parlant` command-line tool for entity management and interactive sessions.
- [Web Chat UI](#9.3) — Details on the React-based chat interface for testing, message streaming, and log inspection.

## Client Interface Architecture

Parlant provides three distinct entry points that communicate with the server through different abstraction layers.

```mermaid
graph TB
    subgraph "Client Interfaces"
        CLI["CLI Client<br/>'parlant' command<br/>src/parlant/bin/client.py"]
        WebUI["Web Chat UI<br/>React Application<br/>src/parlant/api/chat/"]
        SDK["Python SDK<br/>'Server' class<br/>src/parlant/sdk.py"]
    end
    
    subgraph "Communication Layer"
        ParlantClient["ParlantClient<br/>(HTTP Library)"]
        HTTPX["httpx / fetch<br/>(Async HTTP)"]
        DirectAPI["Application Context<br/>(Direct Service Access)"]
    end
    
    subgraph "Parlant Server Space"
        FastAPI["FastAPI App<br/>src/parlant/api/app.py"]
        AppFacade["Application Facade<br/>src/parlant/core/application.py"]
        Container["Lagom Container<br/>(Dependency Injection)"]
    end
    
    CLI --> ParlantClient
    WebUI --> HTTPX
    SDK --> DirectAPI
    
    ParlantClient --> FastAPI
    HTTPX --> FastAPI
    DirectAPI --> AppFacade
    
    FastAPI --> AppFacade
    AppFacade --> Container
```
**Diagram: Client Interfaces and Communication Channels**

Sources: [src/parlant/sdk.py:68-90](), [src/parlant/bin/client.py:36-38](), [src/parlant/core/application.py:1-50]()

## Entry Points and Command Registration

Parlant registers several command-line entry points via `pyproject.toml` [pyproject.toml:66-70](). These tools allow developers to manage the server lifecycle and entity migrations directly from the shell.

| Entry Point | Module | Purpose |
|------------|--------|---------|
| `parlant` | `parlant.bin.client:main` | CLI for managing agents, guidelines, and sessions [src/parlant/bin/client.py:3345-3360]() |
| `parlant-server` | `parlant.bin.server:main` | Starts the Parlant FastAPI server [src/parlant/bin/server.py:640-660]() |
| `parlant-prepare-migration` | `parlant.bin.prepare_migration:main` | Handles database schema updates (e.g., journey triggers) [CHANGELOG.md:18-18]() |

Sources: [pyproject.toml:66-70](), [src/parlant/bin/client.py:1-50](), [CHANGELOG.md:18-18]()

## Python SDK Overview

The Python SDK (`parlant.sdk`) is the primary interface for programmatic agent development. It allows developers to define behavior using a declarative style that the `AlphaEngine` later translates into runtime logic.

### Bridging Natural Language to Code Entities

The SDK maps high-level concepts like "Guidelines" and "Journeys" to specific store entities and engine contexts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Guideline["'If customer is upset, apologize'"]
        NL_Journey["'Onboarding Flow'"]
        NL_Tool["'Check Balance'"]
    end

    subgraph "Code Entity Space (parlant.sdk)"
        SDK_Server["Server Class"]
        SDK_Agent["Agent Class"]
        SDK_Guideline["Guideline Class"]
        SDK_Journey["Journey Class"]
    end

    subgraph "Core Persistence Layer"
        G_Store["GuidelineStore"]
        J_Store["JourneyStore"]
        R_Store["RelationshipStore"]
    end

    NL_Guideline --> SDK_Guideline
    NL_Journey --> SDK_Journey
    NL_Tool --> SDK_Agent
    
    SDK_Guideline --> G_Store
    SDK_Journey --> J_Store
    SDK_Server --> SDK_Agent
    SDK_Guideline -- "prioritize_over()" --> R_Store
```
**Diagram: SDK Entity Mapping**

Key SDK components:
- **`Server`**: Manages the lifecycle of the Parlant instance and dependency injection container [src/parlant/sdk.py:2088-2150]().
- **`Agent`**: A programmatic handle for `AgentStore` entities, used to attach tools and create guidelines [src/parlant/sdk.py:2515-2550]().
- **`Guideline`**: Represents a behavioral rule; supports relational methods like `prioritize_over()` and `depend_on()` [src/parlant/sdk.py:898-1037]().
- **`Journey`**: Defines multi-turn SOPs, mapping to `JourneyStore` [src/parlant/sdk.py:1190-1250]().

Sources: [src/parlant/sdk.py:898-1037](), [src/parlant/sdk.py:2088-2150](), [src/parlant/sdk.py:2515-2550]()

## CLI Client Overview

The CLI client provides a functional interface for administrative tasks. It is built using the `Click` framework and communicates with the server via the `ParlantClient` [src/parlant/bin/client.py:36-38]().

The CLI organizes logic into the `Actions` class [src/parlant/bin/client.py:109-110](), which translates CLI flags into API calls:
- **Agent Management**: `create_agent`, `list_agents`, `update_agent` [src/parlant/bin/client.py:177-235]().
- **Behavioral Control**: `create_guideline`, `create_journey` [src/parlant/bin/client.py:300-500]().
- **Session Interaction**: `create_session`, `list_events` [src/parlant/bin/client.py:600-750]().

Sources: [src/parlant/bin/client.py:36-38](), [src/parlant/bin/client.py:109-235]()

## Web Chat UI Overview

The Web UI is a React application served by the Parlant server. It provides a visual interface for real-time interaction and deep inspection of the `AlphaEngine`'s decision-making process.

### Interface to Engine Logic

The Web UI visualizes the state of the engine during a session, specifically exposing entities resolved by the `RelationalResolver`.

```mermaid
graph TD
    subgraph "Web UI Components"
        SessionView["SessionView<br/>(src/parlant/api/chat/...)"]
        MessageBubble["MessageBubble"]
        InspectionPanel["Inspection Panel"]
    end

    subgraph "Engine State (AlphaEngine)"
        Matches["GuidelineMatches"]
        Resolutions["ResolutionDetails"]
        Events["Event Stream (SSE)"]
    end

    Events -- "Streaming" --> SessionView
    Matches -- "Display Rationale" --> MessageBubble
    Resolutions -- "Explain Filtering" --> InspectionPanel
```
**Diagram: Web UI and Engine State Integration**

Key Features:
- **SSE Connections**: Listens for `Event` objects (messages, tool calls, status updates) from the server [src/parlant/sdk.py:183-196]().
- **Inspection Tools**: Displays `UtteranceRationale` to show which guidelines were matched or deprioritized [src/parlant/sdk.py:128-131]().

Sources: [src/parlant/sdk.py:128-131](), [src/parlant/sdk.py:183-196](), [CHANGELOG.md:19-21]()

## Client Interface Comparison

| Feature | CLI Client | Web Chat UI | Python SDK |
|---------|-----------|-------------|------------|
| **Primary Goal** | Administration & Scripting | Manual Testing & Debugging | Programmatic Integration |
| **Communication** | REST API (ParlantClient) | REST API & SSE | Direct Service Calls (In-process) |
| **User Persona** | DevOps / Admins | Prompt Engineers / QA | Software Engineers |
| **Logic Definition**| Command flags | N/A (Interaction only) | Declarative Python Code |

Sources: [src/parlant/sdk.py:2088-2100](), [src/parlant/bin/client.py:36-38](), [CHANGELOG.md:18-19]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/parlant/adapters/nlp/emcie_service.py](src/parlant/adapters/nlp/emcie_service.py)
- [src/parlant/core/app_modules/glossary.py](src/parlant/core/app_modules/glossary.py)
- [src/parlant/core/engines/alpha/perceived_performance_policy.py](src/parlant/core/engines/alpha/perceived_performance_policy.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/health/event_loop_view.py](src/parlant/core/health/event_loop_view.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_agents.py](tests/sdk/test_agents.py)
- [tests/sdk/test_current_entities.py](tests/sdk/test_current_entities.py)
- [tests/sdk/test_customers.py](tests/sdk/test_customers.py)
- [tests/sdk/test_glossary.py](tests/sdk/test_glossary.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_retrievers.py](tests/sdk/test_retrievers.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)
- [tests/sdk/test_variables.py](tests/sdk/test_variables.py)
- [tests/sdk/utils.py](tests/sdk/utils.py)

</details>



## Purpose and Scope

The Python SDK (`parlant.sdk`) provides a programmatic interface for creating, configuring, and managing Parlant agents, guidelines, journeys, and tools. This SDK is the primary method for defining agent behavior in code rather than through the CLI or API. It serves as a declarative behavior specification layer that translates high-level Python definitions into the underlying core entities used by the Parlant engine.

**Sources:** [src/parlant/sdk.py:1-71](), [src/parlant/sdk.py:89-130]()

---

## Server Lifecycle Management

The `Server` class manages the Parlant server lifecycle and provides factory methods for creating behavioral entities. It initializes the dependency injection container and starts the FastAPI application.

### Starting the Server

```python
import parlant.sdk as p

async def main():
    async with p.Server() as server:
        # Server is running
        agent = await server.create_agent(name="Support")
        # Configure agent
    # Server automatically stops when exiting context
```

The `Server` acts as an async context manager, automatically starting the Parlant backend on entry and gracefully shutting it down on exit [src/parlant/sdk.py:1165-1200]().

### Server Configuration

```mermaid
graph LR
    User["User Code"]
    Server["p.Server()"]
    StartParams["StartupParameters"]
    Container["lagom.Container<br/>(DI Container)"]
    FastAPI["FastAPI Application"]
    DocDB["DocumentDatabase<br/>(JSON Files)"]
    VectorDB["VectorDatabase<br/>(ChromaDB/Transient)"]
    NLPService["NLPService<br/>(AI Provider)"]
    
    User --> Server
    Server --> StartParams
    Server --> Container
    Container --> FastAPI
    Container --> DocDB
    Container --> VectorDB
    Container --> NLPService
    
    StartParams --> |"home_dir<br/>port<br/>host"| Server
```

**Diagram: Server initialization flow**

Key configuration options passed to `Server`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `home_dir` | `Path \| None` | `parlant-data` | Directory for persistent storage [src/parlant/sdk.py:1169-1170]() |
| `port` | `int` | `8800` | HTTP server port [src/parlant/sdk.py:1171-1172]() |
| `host` | `str` | `localhost` | Server bind address [src/parlant/sdk.py:1173-1174]() |
| `nlp_service` | `NLPService \| Callable` | `NLPServices.emcie()` | AI provider configuration [src/parlant/sdk.py:1175-1176]() |
| `authorization_policy` | `AuthorizationPolicy` | `DevelopmentAuthorizationPolicy` | Authorization mode [src/parlant/sdk.py:1181-1182]() |

**Sources:** [src/parlant/sdk.py:1165-1247](), [src/parlant/api/authorization.py:76-85]()

---

## Agent Creation and Management

Agents are the primary entities in Parlant. Each agent represents a conversational AI with specific behavioral configuration.

### Creating Agents

```python
agent = await server.create_agent(
    name="CustomerSupport",
    description="Assists customers with product inquiries",
    composition_mode=p.CompositionMode.COMPOSITED,
    max_iterations=3,
    id="custom-agent-id",
)
```

### Agent Properties

```mermaid
graph TB
    Agent["Agent (parlant.sdk.Agent)"]
    Properties["Agent Properties"]
    Methods["Agent Methods"]
    
    Agent --> Properties
    Agent --> Methods
    
    Properties --> Name["name: str"]
    Properties --> Desc["description: str"]
    Properties --> Mode["composition_mode: CompositionMode"]
    Properties --> MaxIter["max_iterations: int"]
    Properties --> ID["id: AgentId"]
    
    Methods --> CreateGuideline["create_guideline()"]
    Methods --> CreateJourney["create_journey()"]
    Methods --> CreateVariable["create_variable()"]
    Methods --> AttachTool["attach_tool()"]
    Methods --> CreateCanrep["create_canned_response()"]
```

**Diagram: Agent structure and capabilities**

### Composition Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `FLUID` | Fully LLM-generated responses | Natural, adaptive conversations |
| `COMPOSITED` | LLM-generated with canned response templates | Balanced control and naturalness |
| `CANNED_STRICT` | Template-only responses | Maximum consistency and compliance |

**Sources:** [src/parlant/sdk.py:1248-1358](), [src/parlant/core/agents.py:90-96]()

---

## Guidelines

Guidelines define condition-action pairs. When a condition matches the conversation state, the associated action is taken.

### Creating Guidelines

```python
guideline = await agent.create_guideline(
    condition="Customer asks about pricing",
    action="Provide current pricing information",
    tools=[get_pricing],
    criticality=p.Criticality.HIGH,
    metadata={"category": "sales"},
)
```

### Guideline Lifecycle

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Agent as "Agent"
    participant GuidelineStore as "GuidelineStore"
    participant Evaluator as "BehavioralChangeEvaluator"
    participant Engine as "AlphaEngine"
    
    User->>Agent: create_guideline(condition, action)
    Agent->>GuidelineStore: create_guideline()
    GuidelineStore-->>Agent: Guideline
    
    Agent->>Evaluator: evaluate_guideline()
    Note over Evaluator: Generates metadata and criticality analysis
    Evaluator-->>Agent: Evaluation result
    
    Agent->>GuidelineStore: Update with metadata
    GuidelineStore-->>User: Guideline
```

**Diagram: Guideline creation and evaluation flow**

**Sources:** [src/parlant/sdk.py:1359-1515](), [src/parlant/core/guidelines.py:214-220](), [src/parlant/core/services/indexing/behavioral_change_evaluation.py:180-181]()

---

## Journeys

Journeys define multi-step conversational flows. In recent versions, `conditions` were renamed to `triggers` to better reflect their role as activation signals [CHANGELOG.md:18-18]().

### Creating Journeys

```python
journey = await agent.create_journey(
    title="Account Recovery",
    triggers=["Customer needs to reset password"],
    description="Guide customer through password reset",
)

# Add states and transitions
verify_state = await journey.initial_state.transition_to(
    chat_state="Verify customer identity"
)
```

### Journey Structure

```mermaid
graph TB
    Journey["Journey (parlant.sdk.Journey)"]
    InitialState["initial_state (JourneyState)"]
    Triggers["triggers: List[GuidelineId]"]
    Projection["JourneyGuidelineProjection"]
    
    Journey --> InitialState
    Journey --> Triggers
    InitialState --> Transitions["transitions"]
    Projection --> |"Transforms"| Journey
    Projection --> |"Produces"| Guidelines["List[Guideline]"]
```

**Diagram: Journey entity composition and projection**

**Sources:** [src/parlant/sdk.py:1516-1939](), [src/parlant/core/journeys.py:221-227](), [src/parlant/core/journey_guideline_projection.py:29-41]()

---

## Tool Integration

Tools extend agent capabilities by providing access to external functions.

### Defining and Attaching Tools

```python
@p.tool
async def get_account_balance(context: p.ToolContext, account_id: str) -> p.ToolResult:
    """Retrieve customer account balance."""
    return p.ToolResult(data={"balance": 100})

# Attach to agent
await agent.attach_tool(
    tool=get_account_balance,
    condition="Customer asks about balance"
)
```

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant Engine as "AlphaEngine"
    participant ToolCaller as "ToolCaller"
    participant PluginServer as "PluginServer"
    participant ToolFunc as "@tool function"
    
    Engine->>ToolCaller: generate_tool_events()
    ToolCaller->>PluginServer: call_tool(tool_id, args)
    PluginServer->>ToolFunc: Execute with ToolContext
    ToolFunc-->>PluginServer: ToolResult
    PluginServer-->>ToolCaller: Tool result
    ToolCaller-->>Engine: Tool events
```

**Diagram: Tool calling execution sequence**

**Sources:** [src/parlant/sdk.py:1940-2137](), [src/parlant/core/services/tools/plugins.py:18-21](), [tests/sdk/test_tools.py:28-56]()

---

## Relationships Between Entities

Relationships define connections like priority and dependency that influence matching [src/parlant/core/engines/alpha/relational_resolver.py:15-34]().

### Relationship Types

| Method | RelationshipKind | Effect |
|--------|------------------|--------|
| `prioritize_over()` | `PRIORITY` | Source excludes target if source matches [src/parlant/core/relationships.py:106-107]() |
| `depend_on()` | `DEPENDENCY` | Source only matches if target matches [src/parlant/core/relationships.py:118-119]() |
| `entail()` | `ENTAILMENT` | Target automatically matches if source matches [src/parlant/core/relationships.py:128-129]() |
| `disambiguate()` | `DISAMBIGUATION` | Asks customer to choose between targets [tests/sdk/test_guidelines.py:121-143]() |
| `reevaluate_after()` | `REEVALUATION` | Re-evaluates source after tool execution [tests/sdk/test_guidelines.py:160-183]() |

### Relationship Evaluation

The `RelationalResolver` iterates through these relationships until a stable set of matched guidelines is found [src/parlant/core/engines/alpha/relational_resolver.py:18-34]().

```mermaid
graph TD
    Matches["Initial Matches"] --> Deps["1. Resolve Dependencies"]
    Deps --> Priority["2. Relational Prioritization"]
    Priority --> NumPriority["3. Numerical Priority"]
    NumPriority --> Entailment["4. Entailment"]
    Entailment --> Stable{Stable?}
    Stable -->|No| Deps
    Stable -->|Yes| Final["Final Matches"]
```

**Diagram: Relational resolution pipeline**

**Sources:** [src/parlant/core/engines/alpha/relational_resolver.py:15-58](), [src/parlant/core/relationships.py:171-179](), [tests/sdk/test_guidelines.py:34-183]()

---

## NLP Service Configuration

The SDK supports multiple AI providers through the `NLPServices` factory [src/parlant/sdk.py:294-513]().

### Available Providers

- **OpenAI**: `NLPServices.openai`
- **Anthropic**: `NLPServices.anthropic`
- **Azure**: `NLPServices.azure`
- **Ollama**: `NLPServices.ollama`
- **Emcie**: `NLPServices.emcie` (Default) [src/parlant/adapters/nlp/emcie_service.py:78-82]()

**Sources:** [src/parlant/sdk.py:294-513](), [src/parlant/adapters/nlp/emcie_service.py:1-150]()

---

# Page: CLI Client

# CLI Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/parlant/api/services.py](src/parlant/api/services.py)
- [src/parlant/bin/client.py](src/parlant/bin/client.py)
- [src/parlant/core/version.py](src/parlant/core/version.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The CLI Client (`parlant`) is a command-line interface tool that provides user-friendly access to all Parlant server functionality. It is a thin wrapper around the REST API that enables developers and operators to manage agents, sessions, guidelines, tools, and other Parlant entities from the terminal.

This document covers the CLI client's architecture, command structure, and usage patterns. For information about the Python SDK for programmatic access, see [Python SDK](#9.1). For details about the underlying REST API, see [API Reference](#8).

---

## Architecture Overview

The CLI Client is built as a [click](https://click.palletsprojects.com/) application that communicates with the Parlant server via HTTP using the `parlant-client` Python package. It translates user commands into REST API calls and formats the responses for terminal display using the [rich](https://rich.readthedocs.io/) library.

### System Context

```mermaid
graph TB
    User["User<br/>(Terminal)"]
    CLI["parlant CLI<br/>src/parlant/bin/client.py"]
    Client["ParlantClient<br/>(parlant.client.ParlantClient)"]
    API["FastAPI Server<br/>(parlant.bin.server)"]
    
    User -->|"Commands"| CLI
    CLI -->|"Uses"| Client
    Client -->|"HTTP Requests"| API
    API -->|"JSON Responses"| Client
    Client -->|"Typed Objects"| CLI
    CLI -->|"Formatted Output"| User
```

**Sources:** [src/parlant/bin/client.py:36-80](), [pyproject.toml:64-68]()

### Component Structure

```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["main()<br/>parlant.bin.client:main"]
    end
    
    subgraph "Command Groups"
        AgentCmd["@cli.group('agent')"]
        SessionCmd["@cli.group('session')"]
        GuidelineCmd["@cli.group('guideline')"]
        ServiceCmd["@cli.group('service')"]
        VariableCmd["@cli.group('variable')"]
        GlossaryCmd["@cli.group('glossary')"]
        RelationshipCmd["@cli.group('relationship')"]
        JourneyCmd["@cli.group('journey')"]
        CustomerCmd["@cli.group('customer')"]
        CapabilityCmd["@cli.group('capability')"]
        CannedCmd["@cli.group('canned-response')"]
        TagCmd["@cli.group('tag')"]
        EventCmd["@cli.group('event')"]
    end
    
    subgraph "Actions Layer"
        Actions["Actions Class<br/>src/parlant/bin/client.py"]
    end
    
    subgraph "Client Layer"
        ParlantClient["ParlantClient<br/>parlant.client.ParlantClient"]
        APITypes["parlant.client.types<br/>DTOs"]
    end
    
    Main --> AgentCmd
    Main --> SessionCmd
    Main --> GuidelineCmd
    Main --> ServiceCmd
    Main --> VariableCmd
    Main --> GlossaryCmd
    Main --> RelationshipCmd
    Main --> JourneyCmd
    Main --> CustomerCmd
    Main --> CapabilityCmd
    Main --> CannedCmd
    Main --> TagCmd
    Main --> EventCmd
    
    AgentCmd --> Actions
    SessionCmd --> Actions
    GuidelineCmd --> Actions
    ServiceCmd --> Actions
    VariableCmd --> Actions
    GlossaryCmd --> Actions
    RelationshipCmd --> Actions
    JourneyCmd --> Actions
    CustomerCmd --> Actions
    CapabilityCmd --> Actions
    CannedCmd --> Actions
    TagCmd --> Actions
    EventCmd --> Actions
    
    Actions --> ParlantClient
    ParlantClient --> APITypes
```

**Sources:** [src/parlant/bin/client.py:109-152](), [src/parlant/bin/client.py:1883-1900]()

---

## Installation and Configuration

### Installation

The CLI is registered as a script named `parlant` in the project configuration:

```bash
pip install parlant
```

Or with `uv`:

```bash
uv run parlant
```

**Sources:** [pyproject.toml:66-67]()

### Server Configuration

By default, the CLI expects a server address. You can specify it using the `--server` flag:

```bash
parlant --server http://localhost:8080 agent list
```

**Sources:** [src/parlant/bin/client.py:1883-1900](), [tests/e2e/test_client_cli_via_api.py:41-49]()

---

## Command Structure

### Command Hierarchy

The CLI organizes commands into logical groups corresponding to Parlant entities:

| Command Group | Purpose | File Reference |
|--------------|---------|----------------|
| `agent` | Manage AI agents | [src/parlant/bin/client.py:177-235]() |
| `session` | Manage conversation sessions | [src/parlant/bin/client.py:267-323]() |
| `guideline` | Manage behavioral guidelines | [src/parlant/bin/client.py:411-512]() |
| `journey` | Manage conversation journeys | [src/parlant/bin/client.py:1330-1410]() |
| `service` | Manage tool services (SDK, OpenAPI, MCP) | [src/parlant/bin/client.py:1132-1206]() |
| `variable` | Manage context variables | [src/parlant/bin/client.py:793-875]() |
| `glossary` | Manage glossary terms | [src/parlant/bin/client.py:1255-1285]() |
| `relationship` | Manage guideline relationships | [src/parlant/bin/client.py:685-704]() |
| `customer` | Manage customer records | [src/parlant/bin/client.py:985-1035]() |
| `tag` | Manage tags | [src/parlant/bin/client.py:1550-1580]() |

**Sources:** [src/parlant/bin/client.py:109-1880]()

### Actions Class Methods

The `Actions` class provides the logic for each CLI command. Each method is a static method that uses an instance of `ParlantClient` (stored in `ctx.obj.client`).

```mermaid
graph LR
    subgraph "Actions Class Methods"
        CreateAgent["create_agent()"]
        UpdateAgent["update_agent()"]
        CreateGuideline["create_guideline()"]
        CreateSession["create_session()"]
        CreateService["create_service()"]
    end
    
    subgraph "ParlantClient API Methods"
        AgentsCreate["client.agents.create()"]
        AgentsUpdate["client.agents.update()"]
        GuidelinesCreate["client.guidelines.create()"]
        SessionsCreate["client.sessions.create()"]
        ServicesUpdate["client.services.update()"]
    end
    
    subgraph "REST API Endpoints"
        PostAgents["POST /agents"]
        PatchAgents["PATCH /agents/{id}"]
        PostGuidelines["POST /guidelines"]
        PostSessions["POST /sessions"]
        PutServices["PUT /services/{name}"]
    end
    
    CreateAgent --> AgentsCreate
    UpdateAgent --> AgentsUpdate
    CreateGuideline --> GuidelinesCreate
    CreateSession --> SessionsCreate
    CreateService --> ServicesUpdate
    
    AgentsCreate --> PostAgents
    AgentsUpdate --> PatchAgents
    GuidelinesCreate --> PostGuidelines
    SessionsCreate --> PostSessions
    ServicesUpdate --> PutServices
```

**Sources:** [src/parlant/bin/client.py:109-1880](), [src/parlant/api/services.py:37-178]()

---

## Common Operations

### Managing Agents

#### Creating an Agent

```bash
parlant agent create --name "Support Agent" \
    --description "Handles customer support inquiries" \
    --max-engine-iterations 5 \
    --composition-mode fluid
```

The `create_agent` method handles validation and calls `client.agents.create`.

**Sources:** [src/parlant/bin/client.py:177-193](), [tests/e2e/test_client_cli_via_api.py:68-96]()

#### Updating an Agent

```bash
parlant agent update <agent-id> \
    --name "Updated Name" \
    --composition-mode strict_canned
```

**Sources:** [src/parlant/bin/client.py:218-234](), [tests/e2e/test_client_cli_via_api.py:119-151]()

### Managing Guidelines

#### Creating a Guideline

Guidelines require a condition and an action. The CLI uses `client.guidelines.create`.

```bash
parlant guideline create \
    --condition "the customer greets you" \
    --action "greet them back with 'Hello'"
```

**Sources:** [src/parlant/bin/client.py:411-512](), [tests/e2e/test_client_cli_via_api.py:379-404]()

### Managing Tool Services

The CLI supports registering three types of services: SDK, OpenAPI, and MCP.

#### Registering an SDK Service
```bash
parlant service create-sdk my-service --url http://localhost:8091
```

#### Registering an OpenAPI Service
```bash
parlant service create-openapi weather-api \
    --url https://api.weather.com \
    --source https://api.weather.com/openapi.json
```

#### Registering an MCP Service
```bash
parlant service create-mcp mcp-service --url http://localhost:8093
```

**Sources:** [src/parlant/bin/client.py:1132-1206](), [src/parlant/api/services.py:40-128]()

---

## Interactive Session Mode

### Overview

The `session interact` command provides a real-time chat interface. It utilizes a WebSocket connection to stream events from the server.

### Implementation Details

The interactive mode uses `websocket.create_connection` to connect to the session stream.

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI interact command"]
    participant WS["WebSocket Connection"]
    participant Server["Parlant Server"]
    
    User->>CLI: "parlant session interact <id>"
    CLI->>WS: "create_connection(url)"
    WS->>Server: "Handshake"
    
    loop "Interactive Loop"
        User->>CLI: "Type message"
        CLI->>WS: "Send message event"
        WS->>Server: "Event data"
        Server->>WS: "Response events (SSE style)"
        WS->>CLI: "Receive data"
        CLI->>User: "Display formatted text"
    end
```

**Sources:** [src/parlant/bin/client.py:79](), [src/parlant/bin/client.py:2656-2850]()

---

## Output Formatting

### Rich Library Integration

The CLI uses the `rich` library for terminal formatting, including tables and progress bars.

```python
from rich.table import Table
from rich.progress import Progress
```

**Sources:** [src/parlant/bin/client.py:28-32]()

### Date/Time Formatting

Dates are reformatted for readability using `format_datetime`.

```python
def format_datetime(datetime_str: str) -> str:
    return datetime.fromisoformat(datetime_str).strftime("%Y-%m-%d %I:%M:%S %p %Z")
```

**Sources:** [src/parlant/bin/client.py:89-90]()

---

## Tag Resolution

The CLI provides a helper method `_fetch_tag_id` to resolve tag names or IDs, including special prefixes for agents and journeys.

```python
def _fetch_tag_id(ctx: click.Context, tag: str) -> str:
    if tag.startswith("agent:"):
        # Resolve agent ID
    if tag.startswith("journey:"):
        # Resolve journey ID
    # Otherwise resolve from client.tags.list()
```

**Sources:** [src/parlant/bin/client.py:111-137]()

---

## Testing

The CLI is tested using end-to-end tests that invoke the script via `asyncio.create_subprocess_exec`.

```python
async def run_cli(*args: str, address: str = SERVER_ADDRESS, **kwargs: Any) -> subprocess.Process:
    exec_args = ["uv", "run", "python", CLI_CLIENT_PATH.as_posix(), "--server", address] + list(args)
    return await asyncio.create_subprocess_exec(*exec_args, **kwargs)
```

**Sources:** [tests/e2e/test_client_cli_via_api.py:41-51](), [tests/e2e/test_utilities.py:56-57]()

---

# Page: Web Chat UI

# Web Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/chat/dist/index.html](src/parlant/api/chat/dist/index.html)
- [src/parlant/api/chat/manifest.webmanifest](src/parlant/api/chat/manifest.webmanifest)
- [src/parlant/api/chat/package-lock.json](src/parlant/api/chat/package-lock.json)
- [src/parlant/api/chat/package.json](src/parlant/api/chat/package.json)
- [src/parlant/api/chat/src/components/agents-list/agent-list.tsx](src/parlant/api/chat/src/components/agents-list/agent-list.tsx)
- [src/parlant/api/chat/src/components/chat-header/chat-header.tsx](src/parlant/api/chat/src/components/chat-header/chat-header.tsx)
- [src/parlant/api/chat/src/components/chatbot/chatbot.tsx](src/parlant/api/chat/src/components/chatbot/chatbot.tsx)
- [src/parlant/api/chat/src/components/error-boundary/error-boundary.tsx](src/parlant/api/chat/src/components/error-boundary/error-boundary.tsx)
- [src/parlant/api/chat/src/components/log-filters/log-filters.tsx](src/parlant/api/chat/src/components/log-filters/log-filters.tsx)
- [src/parlant/api/chat/src/components/message-details/empty-state.tsx](src/parlant/api/chat/src/components/message-details/empty-state.tsx)
- [src/parlant/api/chat/src/components/message-details/indexeddb-data.tsx](src/parlant/api/chat/src/components/message-details/indexeddb-data.tsx)
- [src/parlant/api/chat/src/components/message-details/message-details.tsx](src/parlant/api/chat/src/components/message-details/message-details.tsx)
- [src/parlant/api/chat/src/components/message/message.tsx](src/parlant/api/chat/src/components/message/message.tsx)
- [src/parlant/api/chat/src/components/session-list/session-list-item/session-list-item.tsx](src/parlant/api/chat/src/components/session-list/session-list-item/session-list-item.tsx)
- [src/parlant/api/chat/src/components/session-list/session-list.tsx](src/parlant/api/chat/src/components/session-list/session-list.tsx)
- [src/parlant/api/chat/src/components/session-view/session-view.tsx](src/parlant/api/chat/src/components/session-view/session-view.tsx)
- [src/parlant/api/chat/src/components/ui/custom/copy-text.tsx](src/parlant/api/chat/src/components/ui/custom/copy-text.tsx)
- [src/parlant/api/chat/src/hooks/useDialog.tsx](src/parlant/api/chat/src/hooks/useDialog.tsx)
- [src/parlant/api/chat/src/hooks/useFetch.tsx](src/parlant/api/chat/src/hooks/useFetch.tsx)
- [src/parlant/api/chat/src/lib/utils.ts](src/parlant/api/chat/src/lib/utils.ts)
- [src/parlant/api/chat/src/store.ts](src/parlant/api/chat/src/store.ts)
- [src/parlant/api/chat/src/utils/api.ts](src/parlant/api/chat/src/utils/api.ts)
- [src/parlant/api/chat/src/utils/interfaces.tsx](src/parlant/api/chat/src/utils/interfaces.tsx)
- [src/parlant/api/chat/src/utils/logs.ts](src/parlant/api/chat/src/utils/logs.ts)
- [src/parlant/api/chat/tailwind.config.js](src/parlant/api/chat/tailwind.config.js)
- [src/parlant/api/chat/tsconfig.app.tsbuildinfo](src/parlant/api/chat/tsconfig.app.tsbuildinfo)
- [src/parlant/api/chat/tsconfig.node.tsbuildinfo](src/parlant/api/chat/tsconfig.node.tsbuildinfo)

</details>



## Purpose and Scope

The Web Chat UI is a React-based web application that provides an interactive interface for conversing with Parlant agents. This document covers the frontend architecture, component structure, state management, and integration with the Parlant REST API. For information about the REST API endpoints used by this interface, see [Sessions & Events API](#8.2). For details on agent configuration and behavior, see [Core Concepts](#3).

The UI is built as a single-page application (SPA) using React, TypeScript, and Tailwind CSS. It is served as static assets from the FastAPI server at the `/chat` route and communicates with the backend via REST API calls.

---

## Application Structure

### Technology Stack

The web chat UI is built with the following technologies:

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| React 18 | UI framework | Component-based architecture with hooks [src/parlant/api/chat/package.json:36-37]() |
| TypeScript | Type safety | Strict typing for interfaces and components [src/parlant/api/chat/package.json:71]() |
| Vite | Build tool | Development server and production bundling [src/parlant/api/chat/package.json:49]() |
| Jotai | State management | Atomic state management with minimal boilerplate [src/parlant/api/chat/package.json:33]() |
| Tailwind CSS | Styling | Utility-first CSS with custom theme [src/parlant/api/chat/package.json:70]() |
| Radix UI | UI Primitives | Accessible UI components (Dialog, Select, etc.) [src/parlant/api/chat/package.json:21-28]() |

**Sources:** [src/parlant/api/chat/package.json:14-75]()

### Component Hierarchy

```mermaid
graph TB
    Root["Root (#root)"]
    App["App Component"]
    Chatbot["Chatbot"]
    
    subgraph "Left Panel"
        ChatHeader["ChatHeader"]
        SessionList["SessionList"]
    end
    
    subgraph "Main Content"
        SessionView["SessionView"]
        MessageList["Message[]"]
        MessageInput["Message Input + Controls"]
    end
    
    subgraph "Right Panel (Sliding)"
        MessageDetails["MessageDetails"]
        MessageLogs["MessageLogs"]
        FilterTabs["FilterTabs"]
        LogFilters["LogFilters"]
    end
    
    subgraph "Dialogs"
        AgentList["AgentList"]
        QuestionDialog["QuestionDialog"]
    end
    
    Root --> App
    App --> Chatbot
    Chatbot --> ChatHeader
    Chatbot --> SessionList
    Chatbot --> SessionView
    
    SessionView --> MessageList
    SessionView --> MessageInput
    SessionView --> MessageDetails
    
    MessageDetails --> MessageLogs
    MessageDetails --> FilterTabs
    MessageDetails --> LogFilters
    
    Chatbot --> AgentList
    Chatbot --> QuestionDialog
```

**Sources:** [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:17-102](), [src/parlant/api/chat/src/components/session-view/session-view.tsx:25-450]()

---

## State Management

### Jotai Atoms

The application uses Jotai for state management, with atoms defined in `store.ts`:

| Atom | Type | Purpose |
|------|------|---------|
| `agentsAtom` | `AgentInterface[]` | List of all available agents [src/parlant/api/chat/src/store.ts:6]() |
| `customersAtom` | `CustomerInterface[]` | List of all customers [src/parlant/api/chat/src/store.ts:7]() |
| `customerAtom` | `CustomerInterface \| null` | Currently selected customer [src/parlant/api/chat/src/store.ts:8]() |
| `agentAtom` | `AgentInterface \| null` | Currently selected agent [src/parlant/api/chat/src/store.ts:9]() |
| `sessionAtom` | `SessionInterface \| null` | Currently active session [src/parlant/api/chat/src/store.ts:10]() |
| `sessionsAtom` | `SessionInterface[]` | List of all sessions [src/parlant/api/chat/src/store.ts:12]() |
| `pendingMessageAtom` | `EventInterface` | Message being sent (optimistic UI) [src/parlant/api/chat/src/store.ts:13]() |
| `viewingMessageDetailsAtom` | `EventInterface \| null` | Message whose details are being viewed [src/parlant/api/chat/src/store.ts:31]() |

**Sources:** [src/parlant/api/chat/src/store.ts:6-39]()

### State Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Chatbot
    participant SessionView
    participant API as "REST API"
    participant Atoms as "Jotai Atoms"
    
    User->>Chatbot: Open application
    Chatbot->>API: Fetch agents, customers, sessions
    API-->>Atoms: Update agentsAtom, customersAtom, sessionsAtom
    
    User->>Chatbot: Select agent
    Chatbot->>Atoms: Update agentAtom
    Chatbot->>Atoms: Update sessionAtom (NEW_SESSION)
    
    User->>SessionView: Send message
    SessionView->>Atoms: Update pendingMessageAtom (optimistic)
    SessionView->>API: POST /sessions/{id}/events
    
    loop SSE Stream
        SessionView->>API: SSE /sessions/{id}/events
        API-->>SessionView: New EventSource message
        SessionView->>Atoms: Update messages
    end
    
    User->>SessionView: Click message details
    SessionView->>Atoms: Update viewingMessageDetailsAtom
```

**Sources:** [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:27-102](), [src/parlant/api/chat/src/components/session-view/session-view.tsx:77-124]()

---

## Core Components

### Chatbot Component

The `Chatbot` component is the main container that orchestrates the entire application layout.

**Key Responsibilities:**
- Renders the layout including `SessionsSection` and `SessionView` [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:78-83]().
- Manages the dialog system for agent selection via `AgentList` [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:64-68]().
- Handles page title updates based on session status [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:48-57]().

**Sources:** [src/parlant/api/chat/src/components/chatbot/chatbot.tsx:27-102]()

### SessionView Component

The `SessionView` component manages the active conversation interface.

**Key Responsibilities:**
- Implements SSE connection for real-time event streaming via `EventSource` [src/parlant/api/chat/src/components/session-view/session-view.tsx:77-124]().
- Manages local message state and scroll position [src/parlant/api/chat/src/components/session-view/session-view.tsx:26-37]().
- Provides message regeneration and resending logic [src/parlant/api/chat/src/components/session-view/session-view.tsx:134-170]().
- Handles message submission to the `/sessions/{id}/events` endpoint [src/parlant/api/chat/src/components/session-view/session-view.tsx:380-405]().

**Sources:** [src/parlant/api/chat/src/components/session-view/session-view.tsx:25-450]()

### Message Component

The `Message` component renders individual messages with contextual actions.

**Features:**
- Displays message bubbles via `MessageBubble` [src/parlant/api/chat/src/components/message/message.tsx:77]().
- Shows message editing interface `MessageEditing` when activated [src/parlant/api/chat/src/components/message/message.tsx:75]().
- Provides UI for applying edits or canceling [src/parlant/api/chat/src/components/message/message.tsx:46-59]().

**Sources:** [src/parlant/api/chat/src/components/message/message.tsx:1-86]()

### MessageDetails Component

The `MessageDetails` component provides detailed inspection of message processing.

**Key Features:**
- Displays trace ID and server error messages if present [src/parlant/api/chat/src/components/message-details/message-details.tsx:176-180]().
- Integrates with `getMessageLogs` to fetch processing logs from IndexedDB [src/parlant/api/chat/src/components/message-details/message-details.tsx:128-132]().
- Provides log filtering capabilities via `LogFilters` [src/parlant/api/chat/src/components/message-details/message-details.tsx:191]().

**Sources:** [src/parlant/api/chat/src/components/message-details/message-details.tsx:53-224]()

---

## Log Storage and Inspection

### IndexedDB Log System

The UI uses IndexedDB (database name "Parlant") to store and retrieve processing logs for individual messages.

```mermaid
graph TB
    subgraph "Browser Storage"
        IDB["IndexedDB: Parlant"]
        LogStore["Object Store: logs"]
    end

    subgraph "Log Flow"
        Engine["AlphaEngine Logs"]
        ChatLogs["handleChatLogs()"]
        GetLogs["getMessageLogs(trace_id)"]
    end

    Engine --> ChatLogs
    ChatLogs --> LogStore
    LogStore --> GetLogs
    GetLogs --> MessageDetails["MessageDetails UI"]
```

**Key Functions:**
- `handleChatLogs(log)`: Persists a log entry into the `logs` store, keyed by `trace_id` [src/parlant/api/chat/src/utils/logs.ts:125-145]().
- `getMessageLogs(trace_id)`: Retrieves all logs associated with a specific trace [src/parlant/api/chat/src/utils/logs.ts:147-149]().
- `getMessageLogsWithFilters(...)`: Applies client-side filtering by level, type, or content pattern [src/parlant/api/chat/src/utils/logs.ts:151-176]().

**Sources:** [src/parlant/api/chat/src/utils/logs.ts:1-215]()

### Log Filters

The `LogFilters` component allows users to narrow down logs by component and severity.

**Filter Types:**
- `GuidelineMatcher`: Logs related to rule matching [src/parlant/api/chat/src/components/log-filters/log-filters.tsx:19]().
- `MessageEventComposer`: Logs related to response generation [src/parlant/api/chat/src/components/log-filters/log-filters.tsx:24]().
- `ToolCaller`: Logs related to tool execution [src/parlant/api/chat/src/components/log-filters/log-filters.tsx:29]().

**Sources:** [src/parlant/api/chat/src/components/log-filters/log-filters.tsx:12-34]()

---

## SSE Connections

The application relies on Server-Sent Events (SSE) for real-time updates of session events.

**Connection Lifecycle:**
1. Connection opened on session change [src/parlant/api/chat/src/components/session-view/session-view.tsx:78]().
2. URL includes `sse=true` and `min_offset` to resume from the last known state [src/parlant/api/chat/src/components/session-view/session-view.tsx:94]().
3. `onmessage` handler parses incoming JSON events and updates `sseOffsetRef` to ensure no events are missed during reconnection [src/parlant/api/chat/src/components/session-view/session-view.tsx:98-109]().
4. `onerror` handler triggers a reconnection after a 1-second delay [src/parlant/api/chat/src/components/session-view/session-view.tsx:111-118]().

**Sources:** [src/parlant/api/chat/src/components/session-view/session-view.tsx:77-124]()

---

## Styling and Theme

The application uses Tailwind CSS for styling, with configurations defined in `tailwind.config.js`.

**Key Colors:**
- `green-main`: `#006E53` (Primary brand color) [src/parlant/api/chat/tailwind.config.js:29]()
- `green-light`: `#F5F9F7` (Background color) [src/parlant/api/chat/tailwind.config.js:31]()
- `blue-main`: `#1E00FF` [src/parlant/api/chat/tailwind.config.js:35]()

**Sources:** [src/parlant/api/chat/tailwind.config.js:1-104]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters/nlp/ollama.md](docs/adapters/nlp/ollama.md)
- [src/parlant/adapters/nlp/anthropic_service.py](src/parlant/adapters/nlp/anthropic_service.py)
- [src/parlant/adapters/nlp/aws_service.py](src/parlant/adapters/nlp/aws_service.py)
- [src/parlant/adapters/nlp/azure_service.py](src/parlant/adapters/nlp/azure_service.py)
- [src/parlant/adapters/nlp/cerebras_service.py](src/parlant/adapters/nlp/cerebras_service.py)
- [src/parlant/adapters/nlp/deepseek_service.py](src/parlant/adapters/nlp/deepseek_service.py)
- [src/parlant/adapters/nlp/gemini_service.py](src/parlant/adapters/nlp/gemini_service.py)
- [src/parlant/adapters/nlp/litellm_service.py](src/parlant/adapters/nlp/litellm_service.py)
- [src/parlant/adapters/nlp/ollama_service.py](src/parlant/adapters/nlp/ollama_service.py)
- [src/parlant/adapters/nlp/openai_service.py](src/parlant/adapters/nlp/openai_service.py)
- [src/parlant/adapters/nlp/snowflake_cortex_service.py](src/parlant/adapters/nlp/snowflake_cortex_service.py)
- [src/parlant/adapters/nlp/together_service.py](src/parlant/adapters/nlp/together_service.py)
- [src/parlant/adapters/nlp/vertex_service.py](src/parlant/adapters/nlp/vertex_service.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)

</details>



This page covers advanced integration points, security mechanisms, and operational concerns for production Parlant deployments. These topics are intended for platform engineers, DevOps teams, and developers who need to customize Parlant's infrastructure, secure LLM provider integrations, or implement production-grade security.

---

## Overview

Parlant's architecture provides several extension mechanisms and operational controls to bridge the gap between natural language requirements and code execution.

**Infrastructure & Extension:**
- **Dependency Injection Container** - Parlant uses the `lagom.Container` pattern to manage service lifecycles and allow implementation swapping.
- **NLP Service Abstraction** - A unified interface for integrating with diverse LLM providers like OpenAI, Anthropic, Gemini, and local models via Ollama.
- **Authorization Policies** - Pluggable security models that distinguish between development convenience and production hardening.

**Operational Concerns (covered in subsections):**
- **NLP Provider Integration ([NLP Provider Integration](#10.1))** - Details on `NLPService` [src/parlant/core/nlp/service.py:32-67](), `SchematicGenerator` [src/parlant/core/nlp/generation.py:101-140](), and provider-specific adapters.
- **Authorization & Security ([Authorization & Security](#10.2))** - Detailed look at `AuthorizationPolicy` [src/parlant/api/authorization.py:154-174](), operation-based permissions, and rate limiting.
- **Observability & Inspection ([Observability & Inspection](#10.3))** - OpenTelemetry integration, `Tracer` [src/parlant/core/tracer.py:30-45](), and `EngineHooks` for deep system inspection.

---

## NLP Provider Integration

Parlant abstracts LLM interactions through the `NLPService`. This allows the engine to remain provider-agnostic while utilizing advanced features like structured output (JSON mode) and tool calling across different vendors.

### Bridging Natural Language to Code Entities: NLP Space

The following diagram illustrates how high-level NLP requests are mapped to specific provider implementations in the codebase.

**NLP Provider Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / Prompt"]
        SchemaReq["Structured JSON Request"]
    end

    subgraph "Code Entity Space: Core Interfaces"
        NLPService["NLPService Interface<br/>src/parlant/core/nlp/service.py"]
        SchematicGen["SchematicGenerator[T]<br/>src/parlant/core/nlp/generation.py"]
    end

    subgraph "Code Entity Space: Adapters"
        OpenAI["OpenAISchematicGenerator<br/>src/parlant/adapters/nlp/openai_service.py"]
        Anthropic["AnthropicAISchematicGenerator<br/>src/parlant/adapters/nlp/anthropic_service.py"]
        Gemini["GeminiSchematicGenerator<br/>src/parlant/adapters/nlp/gemini_service.py"]
        Ollama["OllamaSchematicGenerator<br/>src/parlant/adapters/nlp/ollama_service.py"]
        LiteLLM["LiteLLMSchematicGenerator<br/>src/parlant/adapters/nlp/litellm_service.py"]
    end

    UserIntent --> NLPService
    SchemaReq --> SchematicGen
    NLPService --> OpenAI
    NLPService --> Anthropic
    NLPService --> Gemini
    NLPService --> Ollama
    NLPService --> LiteLLM
```
**Sources:** [src/parlant/core/nlp/service.py:32-67](), [src/parlant/adapters/nlp/openai_service.py:118-138](), [src/parlant/adapters/nlp/anthropic_service.py:79-91](), [src/parlant/adapters/nlp/gemini_service.py:89-102](), [src/parlant/adapters/nlp/ollama_service.py:152-172](), [src/parlant/adapters/nlp/litellm_service.py:79-101]()

For details on configuring specific providers or implementing a custom one, see [NLP Provider Integration](#10.1).

---

## Authorization & Security

Security in Parlant is handled by the `AuthorizationPolicy`, which intercepts API requests to check for permissions and enforce rate limits.

### Security Architecture

Parlant differentiates between environment types using `DevelopmentAuthorizationPolicy` [src/parlant/api/authorization.py:176-203]() and production-ready policies.

**Authorization Flow**
```mermaid
graph TD
    Request["Incoming FastAPI Request"]
    AuthPolicy["AuthorizationPolicy.authorize()<br/>src/parlant/api/authorization.py"]
    
    subgraph "Permission Check"
        OpEnum["Operation Enum<br/>(e.g., CREATE_AGENT, READ_SESSION)"]
        CheckPerm["check_permission()"]
    end
    
    subgraph "Traffic Control"
        RateLimiter["RateLimiter.check()<br/>src/parlant/api/authorization.py"]
        BasicRL["BasicRateLimiter<br/>(MovingWindow)"]
    end

    Request --> AuthPolicy
    AuthPolicy --> OpEnum
    OpEnum --> CheckPerm
    AuthPolicy --> RateLimiter
    RateLimiter --> BasicRL
```
**Sources:** [src/parlant/api/authorization.py:32-128](), [src/parlant/api/authorization.py:164-169](), [src/parlant/api/authorization.py:205-224]()

### Content Moderation
Parlant supports integration with external moderation services like Lakera Guard to prevent jailbreaks and ensure safety. This is typically configured within the `SessionModule` [src/parlant/core/app_modules/sessions.py:93-100]().

For details on setting up API keys, CORS, and rate limits, see [Authorization & Security](#10.2).

---

## Observability & Inspection

Maintaining reliability in production requires deep visibility into the agent's reasoning process and system health.

### Instrumentation Components

Parlant uses a combination of standard observability tools and custom inspection APIs:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Tracing** | `Tracer` [src/parlant/core/tracer.py:30-45]() | Track request flow across internal services and LLM calls. |
| **Metrics** | `Meter` [src/parlant/core/meter.py:25-39]() | Monitor token usage, latency, and tool execution success rates. |
| **Health** | `HealthReporter` [src/parlant/core/health.py:25-35]() | Report status of internal components and external dependencies. |
| **Hooks** | `EngineHooks` [src/parlant/core/engines/alpha/engine.py]() | Synchronous callbacks into the engine's processing loop for custom logic. |

### Event Inspection
The `SessionModule` provides methods to wait for specific event states, such as `wait_for_event_completion` [src/parlant/core/app_modules/sessions.py:154-164]() or `wait_for_new_streaming_chunks` [src/parlant/core/app_modules/sessions.py:166-178](), which are critical for building responsive, observable frontends.

For details on OpenTelemetry integration and using the inspection tools, see [Observability & Inspection](#10.3).

---

## Advanced Session Management

In production, sessions often require manual intervention or specific lifecycle controls.

- **Session Modes**: Sessions can be set to `AUTO` or `MANUAL` [src/parlant/core/sessions.py:235-236](). In manual mode, the AI agent will not automatically respond to new events, allowing human agents to take control.
- **Consumption Offsets**: The system tracks `ConsumptionOffsets` [src/parlant/api/sessions.py:123-130]() to ensure clients can resume event streams without missing or duplicating messages.
- **Metadata & Labels**: Sessions support arbitrary `metadata` [src/parlant/core/sessions.py:250-265]() and `labels` [src/parlant/core/app_modules/sessions.py:67-73]() for integration with downstream CRM or analytics systems.

**Sources:** [src/parlant/core/sessions.py:235-265](), [src/parlant/api/sessions.py:123-130](), [src/parlant/core/app_modules/sessions.py:67-73]()

---

# Page: NLP Provider Integration

# NLP Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters/nlp/ollama.md](docs/adapters/nlp/ollama.md)
- [docs/adapters/nlp/openrouter.md](docs/adapters/nlp/openrouter.md)
- [src/parlant/adapters/nlp/anthropic_service.py](src/parlant/adapters/nlp/anthropic_service.py)
- [src/parlant/adapters/nlp/aws_service.py](src/parlant/adapters/nlp/aws_service.py)
- [src/parlant/adapters/nlp/azure_service.py](src/parlant/adapters/nlp/azure_service.py)
- [src/parlant/adapters/nlp/cerebras_service.py](src/parlant/adapters/nlp/cerebras_service.py)
- [src/parlant/adapters/nlp/deepseek_service.py](src/parlant/adapters/nlp/deepseek_service.py)
- [src/parlant/adapters/nlp/fireworks_service.py](src/parlant/adapters/nlp/fireworks_service.py)
- [src/parlant/adapters/nlp/gemini_service.py](src/parlant/adapters/nlp/gemini_service.py)
- [src/parlant/adapters/nlp/hugging_face.py](src/parlant/adapters/nlp/hugging_face.py)
- [src/parlant/adapters/nlp/litellm_service.py](src/parlant/adapters/nlp/litellm_service.py)
- [src/parlant/adapters/nlp/mistral_service.py](src/parlant/adapters/nlp/mistral_service.py)
- [src/parlant/adapters/nlp/modelscope_service.py](src/parlant/adapters/nlp/modelscope_service.py)
- [src/parlant/adapters/nlp/ollama_service.py](src/parlant/adapters/nlp/ollama_service.py)
- [src/parlant/adapters/nlp/openai_service.py](src/parlant/adapters/nlp/openai_service.py)
- [src/parlant/adapters/nlp/openrouter_service.py](src/parlant/adapters/nlp/openrouter_service.py)
- [src/parlant/adapters/nlp/qwen_service.py](src/parlant/adapters/nlp/qwen_service.py)
- [src/parlant/adapters/nlp/snowflake_cortex_service.py](src/parlant/adapters/nlp/snowflake_cortex_service.py)
- [src/parlant/adapters/nlp/together_service.py](src/parlant/adapters/nlp/together_service.py)
- [src/parlant/adapters/nlp/vertex_service.py](src/parlant/adapters/nlp/vertex_service.py)
- [src/parlant/adapters/nlp/zhipu_service.py](src/parlant/adapters/nlp/zhipu_service.py)
- [src/parlant/api/health.py](src/parlant/api/health.py)
- [src/parlant/core/health/__init__.py](src/parlant/core/health/__init__.py)
- [src/parlant/core/health/nlp_view.py](src/parlant/core/health/nlp_view.py)
- [src/parlant/core/health/reporter.py](src/parlant/core/health/reporter.py)
- [src/parlant/core/nlp/embedding.py](src/parlant/core/nlp/embedding.py)
- [src/parlant/core/nlp/generation.py](src/parlant/core/nlp/generation.py)
- [tests/adapters/nlp/test_openrouter_service.py](tests/adapters/nlp/test_openrouter_service.py)
- [tests/adapters/nlp/test_zhipu_service.py](tests/adapters/nlp/test_zhipu_service.py)
- [tests/core/stable/nlp/test_generation.py](tests/core/stable/nlp/test_generation.py)
- [tests/core/stable/test_health_reporter.py](tests/core/stable/test_health_reporter.py)
- [tests/sdk/test_server.py](tests/sdk/test_server.py)

</details>



This document covers Parlant's NLP (Natural Language Processing) provider architecture, explaining how to configure and use different AI/LLM services. It details the `NLPService` abstraction, `SchematicGenerator`, supported providers, and custom provider implementation.

---

## NLP Service Architecture

Parlant abstracts AI provider interactions through the `NLPService` interface [src/parlant/core/nlp/service.py:61-67](), enabling support for 15+ providers including OpenAI, Anthropic, Google Gemini, and others. This abstraction allows switching providers without changing application code.

### Core Components Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        Engine["AlphaEngine"]
        Matcher["GuidelineMatcher"]
        ToolCaller["ToolCaller"]
        MsgGen["MessageGenerator"]
        CanRepGen["CannedResponseGenerator"]
    end
    
    subgraph "NLP Abstraction Layer"
        NLPService["NLPService<br/>(Interface)"]
        SchemaGen["BaseSchematicGenerator[T]<br/>Structured Output"]
        Embedder["Embedder<br/>Vector Embeddings"]
        StreamGen["StreamingTextGenerator<br/>Token Streaming"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIService"]
        Anthropic["AnthropicService"]
        Azure["AzureService"]
        Gemini["GeminiService"]
        Ollama["OllamaService"]
        Others["+ 10 more providers"]
    end
    
    subgraph "Configuration"
        Container["lagom.Container"]
        EnvVars["Environment Variables"]
        NLPServices["NLPServices<br/>Factory Class"]
    end
    
    Engine --> SchemaGen
    Matcher --> SchemaGen
    ToolCaller --> SchemaGen
    MsgGen --> SchemaGen
    CanRepGen --> SchemaGen
    
    Engine --> Embedder
    
    SchemaGen --> NLPService
    Embedder --> NLPService
    StreamGen --> NLPService
    
    NLPService -.implements.-> OpenAI
    NLPService -.implements.-> Anthropic
    NLPService -.implements.-> Azure
    NLPService -.implements.-> Gemini
    NLPService -.implements.-> Ollama
    NLPService -.implements.-> Others
    
    NLPServices --> Container
    Container --> NLPService
    EnvVars --> NLPServices
```

**Sources:**
- [src/parlant/core/nlp/service.py:61-67]()
- [src/parlant/core/nlp/generation.py:74-106]()
- [src/parlant/core/nlp/embedding.py:66-91]()

---

## NLPService Interface

The `NLPService` interface defines methods that all provider implementations must support:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_schematic_generator(schema, hints)` | `SchematicGenerator[T]` | Creates generator for structured JSON output matching schema `T` [src/parlant/core/nlp/service.py:126-130]() |
| `get_embedder(hints)` | `Embedder` | Creates embedder for vector similarity search [src/parlant/core/nlp/service.py:117-121]() |
| `get_streaming_text_generator(hints)` | `StreamingTextGenerator` | Creates generator for token-by-token streaming [src/parlant/core/nlp/service.py:132-136]() |

### SchematicGenerator

The `BaseSchematicGenerator[T]` [src/parlant/core/nlp/generation.py:236-333]() produces structured output conforming to Pydantic models. It is used extensively throughout the engine for deterministic behavior.

```mermaid
graph LR
    subgraph "Schema Examples"
        MessageSchema["MessageSchema<br/>src.parlant.core.engines.alpha.message_generator"]
        ToolSchema["SingleToolBatchSchema<br/>src.parlant.core.engines.alpha.tool_calling.single_tool_batch"]
        GuidelineSchema["GenericActionableGuidelineMatchesSchema<br/>src.parlant.core.engines.alpha.guideline_matching.generic.guideline_matcher"]
    end
    
    subgraph "BaseSchematicGenerator Operations"
        Generate["generate(prompt_builder)<br/>→ SchematicGenerationResult[T]"]
        DoGenerate["do_generate()<br/>(Provider Implementation)"]
        Retry["@policy retry logic"]
    end
    
    MessageSchema --> Generate
    ToolSchema --> Generate
    GuidelineSchema --> Generate
    
    Generate --> Retry
    Retry --> DoGenerate
```

**Sources:**
- [src/parlant/core/nlp/generation.py:236-333]()
- [src/parlant/adapters/nlp/openai_service.py:118-172]()
- [src/parlant/adapters/nlp/gemini_service.py:89-133]()

---

## Supported Providers

Parlant supports 15+ AI providers. Each provider requires specific environment variables for authentication:

| Provider | Class | Key Env Vars | Notes |
|----------|-------|--------------|-------|
| **OpenAI** | `OpenAIService` | `OPENAI_API_KEY` | Supports `strict` JSON mode [src/parlant/adapters/nlp/openai_service.py:197-205]() |
| **Anthropic** | `AnthropicService` | `ANTHROPIC_API_KEY` | Uses `jsonfinder` to extract JSON from text [src/parlant/adapters/nlp/anthropic_service.py:164-169]() |
| **Azure** | `AzureService` | `AZURE_OPENAI_API_KEY` | Supports `AsyncAzureOpenAI` client [src/parlant/adapters/nlp/azure_service.py:85-87]() |
| **Gemini** | `GeminiService` | `GEMINI_API_KEY` | Uses function calling for schema enforcement [src/parlant/adapters/nlp/gemini_service.py:145-156]() |
| **Ollama** | `OllamaService` | `OLLAMA_BASE_URL` | Local models; includes model verifier [src/parlant/adapters/nlp/ollama_service.py:77-136]() |
| **LiteLLM** | `LiteLLMService` | `LITELLM_PROVIDER_API_KEY` | Universal proxy support [src/parlant/adapters/nlp/litellm_service.py:128-140]() |
| **Vertex AI** | `VertexAIService` | `VERTEX_AI_PROJECT_ID` | Supports both Claude and Gemini models [src/parlant/adapters/nlp/vertex_service.py:117-124]() |
| **DeepSeek** | `DeepSeekService` | `DEEPSEEK_API_KEY` | OpenAI-compatible API implementation |
| **Cerebras** | `CerebrasService` | `CEREBRAS_API_KEY` | High-speed inference provider |
| **OpenRouter** | `OpenRouterService` | `OPENROUTER_API_KEY` | Graceful fallback if JSON mode is missing [src/parlant/adapters/nlp/openrouter_service.py:177-185]() |
| **Qwen** | `QwenService` | `DASHSCOPE_API_KEY` | Supports domestic/international regions [src/parlant/adapters/nlp/qwen_service.py:76-96]() |
| **Mistral** | `MistralService` | `MISTRAL_API_KEY` | Native Mistral API integration |

**Sources:**
- [src/parlant/adapters/nlp/openai_service.py]()
- [src/parlant/adapters/nlp/gemini_service.py]()
- [src/parlant/adapters/nlp/ollama_service.py]()
- [src/parlant/adapters/nlp/litellm_service.py]()
- [src/parlant/adapters/nlp/vertex_service.py]()
- [src/parlant/adapters/nlp/openrouter_service.py]()
- [src/parlant/adapters/nlp/qwen_service.py]()

---

## Structured Output Generation

### SchematicGenerator Implementation Details

Providers implement structured output using different strategies:

1.  **Native JSON Mode**: OpenAI and Azure use `response_format={"type": "json_object"}` [src/parlant/adapters/nlp/openai_service.py:228-232]().
2.  **Function Calling**: Gemini wraps the schema into a function declaration to force structured arguments [src/parlant/adapters/nlp/gemini_service.py:147-156]().
3.  **Prompt Instruction + Parsing**: Providers like Anthropic or OpenRouter (without JSON mode) use system instructions and `jsonfinder` to extract the JSON block from raw text [src/parlant/adapters/nlp/anthropic_service.py:164-173]().

### Metrics and Tracing

All generators use `record_llm_metrics` [src/parlant/adapters/nlp/common.py:100-116]() to track:
- `input_tokens` and `output_tokens` [src/parlant/adapters/nlp/openai_service.py:245-248]()
- `duration` of the request [src/parlant/core/nlp/generation_info.py:32-37]()
- `cached_input_tokens` where supported (e.g., OpenAI, Azure) [src/parlant/adapters/nlp/azure_service.py:180-182]()

**Sources:**
- [src/parlant/adapters/nlp/common.py:100-116]()
- [src/parlant/core/nlp/generation_info.py:32-37]()
- [src/parlant/adapters/nlp/openai_service.py:245-248]()

---

## Embeddings and Vector Representations

### BaseEmbedder and LRU Caching

The `BaseEmbedder` [src/parlant/core/nlp/embedding.py:96-258]() provides a built-in LRU cache to minimize redundant API calls.

- **Cache Mechanism**: Uses a two-tier lookup with text length and CRC32 checksum [src/parlant/core/nlp/embedding.py:130-163]().
- **Batching**: The `embed` method checks the cache for each text in a batch, only sending "misses" to the provider [src/parlant/core/nlp/embedding.py:197-217]().

### Local Embeddings (Hugging Face)

Parlant supports local embeddings via `HuggingFaceEmbedder` [src/parlant/adapters/nlp/hugging_face.py:117-166]():
- **Models**: Defaults to `jinaai/jina-embeddings-v2-base-en` [src/parlant/adapters/nlp/hugging_face.py:175]().
- **Hardware**: Automatically detects and uses `mps` (Mac), `cuda` (NVIDIA), or `cpu` [src/parlant/adapters/nlp/hugging_face.py:67-80]().

**Sources:**
- [src/parlant/core/nlp/embedding.py:96-258]()
- [src/parlant/adapters/nlp/hugging_face.py:117-182]()

---

## Advanced Integration Topics

### Fallback Strategy

The `FallbackSchematicGenerator` [src/parlant/core/nlp/generation.py:336-391]() allows chaining multiple generators. If the primary generator fails (e.g., due to rate limits or schema validation errors), it automatically tries the next one in the list.

### Custom Provider Implementation

To add a new provider, developers must:
1. Implement `EstimatingTokenizer` to approximate token counts [src/parlant/core/nlp/tokenization.py]().
2. Implement `BaseSchematicGenerator` for the specific API [src/parlant/core/nlp/generation.py:236-333]().
3. Implement `BaseEmbedder` if the provider offers embeddings [src/parlant/core/nlp/embedding.py:96-258]().
4. Register the new classes in a factory that implements `NLPService` [src/parlant/core/nlp/service.py:61-67]().

### Token Estimation

Since different providers use different tokenizers, Parlant uses `EstimatingTokenizer` [src/parlant/core/nlp/tokenization.py:22-26](). 
- **Tiktoken**: Used for OpenAI-compatible models [src/parlant/adapters/nlp/openai_service.py:101-115]().
- **Native APIs**: Gemini and Anthropic provide token counting endpoints [src/parlant/adapters/nlp/gemini_service.py:70-86]() [src/parlant/adapters/nlp/anthropic_service.py:64-76]().

**Sources:**
- [src/parlant/core/nlp/generation.py:336-391]()
- [src/parlant/core/nlp/tokenization.py]()
- [src/parlant/adapters/nlp/openai_service.py:101-115]()
- [src/parlant/adapters/nlp/gemini_service.py:70-86]()

---

# Page: Authorization & Security

# Authorization & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/adapters/nlp/lakera.py](src/parlant/adapters/nlp/lakera.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/nlp/moderation.py](src/parlant/core/nlp/moderation.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [tests/api/test_authorization.py](tests/api/test_authorization.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)

</details>



This document describes Parlant's authorization and security mechanisms, including operation-based permissions, rate limiting, and content moderation. The authorization system provides different policies for development and production environments, with extensible hooks for custom authentication and rate limiting strategies.

---

## Authorization Architecture

Parlant implements a policy-based authorization system where all API operations are protected by an `AuthorizationPolicy`. The system supports two built-in policies and allows custom implementations.

### Core Components

The authorization system is built around an abstract `AuthorizationPolicy` class that defines the contract for all authorization implementations:

**Authorization Hierarchy and Implementation**

```mermaid
classDiagram
    class AuthorizationPolicy {
        <<abstract>>
        +configure_app(app: FastAPI) FastAPI
        +check_permission(request: Request, operation: Operation) bool
        +check_rate_limit(request: Request, operation: Operation) bool
        +authorize(request: Request, operation: Operation) void
        +name: str
    }
    
    class DevelopmentAuthorizationPolicy {
        +configure_app(app: FastAPI) FastAPI
        +check_permission(request: Request, operation: Operation) bool
        +check_rate_limit(request: Request, operation: Operation) bool
        +name: "development"
    }
    
    class ProductionAuthorizationPolicy {
        +specific_limiters: dict[Operation, Callable]
        +default_limiter: RateLimiter
        +configure_app(app: FastAPI) FastAPI
        +check_permission(request: Request, operation: Operation) bool
        +check_rate_limit(request: Request, operation: Operation) bool
        +name: "production"
    }
    
    class RateLimiter {
        <<abstract>>
        +check(request: Request, operation: Operation) bool
    }
    
    class BasicRateLimiter {
        -rate_limit_item_per_operation: dict[Operation, RateLimitItem]
        -_limiter: MovingWindowRateLimiter
        -_default_rate_limit_item: RateLimitItem
        +check(request: Request, operation: Operation) bool
        -_build_key(request: Request, operation: Operation) str
        -_get_client_ip(request: Request) str
    }
    
    AuthorizationPolicy <|-- DevelopmentAuthorizationPolicy
    AuthorizationPolicy <|-- ProductionAuthorizationPolicy
    RateLimiter <|-- BasicRateLimiter
    ProductionAuthorizationPolicy --> BasicRateLimiter
    ProductionAuthorizationPolicy --> RateLimiter
```

**Sources:** [src/parlant/api/authorization.py:154-203](), [src/parlant/api/authorization.py:205-212](), [src/parlant/api/authorization.py:214-235]()

### Development Policy

`DevelopmentAuthorizationPolicy` provides unrestricted access for local development:

| Feature | Behavior |
|---------|----------|
| **Permission Checks** | All operations allowed (`check_permission` returns `True`) |
| **Rate Limiting** | Disabled (`check_rate_limit` returns `True`) |
| **CORS** | Allows all origins (`*`), credentials, methods, and headers |

**Sources:** [src/parlant/api/authorization.py:176-202]()

### Production Policy

`ProductionAuthorizationPolicy` implements restricted access suitable for production deployments:

| Feature | Behavior |
|---------|----------|
| **Permission Checks** | Whitelist-based (only specific operations allowed by default) |
| **Rate Limiting** | Enforced with configurable limits per operation via `BasicRateLimiter` |
| **CORS** | Configurable (default allows all, should be customized in `configure_app`) |
| **Extensibility** | Supports `specific_limiters` dictionary for custom logic per operation |

By default, the production policy only allows these operations without further logic:
- `Operation.READ_AGENT`
- `Operation.CREATE_GUEST_SESSION`
- `Operation.READ_SESSION`
- `Operation.LIST_EVENTS`
- `Operation.CREATE_CUSTOMER_EVENT`

**Sources:** [src/parlant/api/authorization.py:214-277]()

---

## Operation-Based Permissions

Every API action in Parlant is represented as an `Operation` enum value. This enables fine-grained access control and audit logging.

### Operation Categories

**Mapping Operations to System Entities**

```mermaid
graph TB
    subgraph "Agent Operations"
        A1["Operation.CREATE_AGENT"]
        A2["Operation.READ_AGENT"]
        A3["Operation.UPDATE_AGENT"]
        A4["Operation.DELETE_AGENT"]
    end
    
    subgraph "Session Operations"
        S1["Operation.CREATE_GUEST_SESSION"]
        S2["Operation.READ_SESSION"]
        S3["Operation.UPDATE_SESSION"]
        S4["Operation.DELETE_SESSIONS"]
    end
    
    subgraph "Event Operations"
        E1["Operation.CREATE_CUSTOMER_EVENT"]
        E2["Operation.CREATE_AGENT_EVENT"]
        E3["Operation.LIST_EVENTS"]
        E4["Operation.UPDATE_EVENT"]
    end
    
    subgraph "Behavioral/Guideline Operations"
        B1["Operation.CREATE_GUIDELINE"]
        B2["Operation.UPDATE_GUIDELINE"]
        B3["Operation.CREATE_RELATIONSHIP"]
        B4["Operation.CREATE_JOURNEY"]
    end
```

**Sources:** [src/parlant/api/authorization.py:32-128]()

### Permission Check Flow

Each API endpoint explicitly checks authorization before processing using `authorize()`, which triggers both permission and rate limit checks.

**Sequence of Authorization Enforcement**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "FastAPI Router"
    participant Policy as "AuthorizationPolicy"
    participant Handler as "Endpoint Handler"
    
    Client->>Router: HTTP Request
    Router->>Policy: authorize(request, operation)
    
    alt Permission Denied
        Policy-->>Router: raise AuthorizationException
        Router-->>Client: 403 Forbidden
    else Rate Limit Exceeded
        Policy-->>Router: raise RateLimitExceededException
        Router-->>Client: 429 Too Many Requests
    else Authorized
        Policy-->>Router: (No Exception)
        Router->>Handler: Process Request
        Handler-->>Client: HTTP Response
    end
```

Example implementation in `sessions.py`:
```python
await authorization_policy.authorize(
    request=request,
    operation=Operation.CREATE_GUEST_SESSION,
)
```

**Sources:** [src/parlant/api/sessions.py:1388-1391](), [src/parlant/api/authorization.py:164-169]()

---

## Rate Limiting

Parlant's rate limiting system protects against abuse by limiting request frequency per client IP and operation type using the `limits` library.

### Rate Limiter Architecture

`BasicRateLimiter` uses a `MovingWindowRateLimiter` with `MemoryStorage` to track hits.

**Rate Limiter Internal Data Flow**

```mermaid
graph LR
    Req["Incoming Request"] --> IP["_get_client_ip()"]
    IP --> Key["_build_key(IP, Operation)"]
    Key --> Hit["MovingWindowRateLimiter.hit()"]
    Hit --> Storage["MemoryStorage"]
    Hit --> Result["bool (Limit exceeded?)"]
```

**Sources:** [src/parlant/api/authorization.py:279-301]()

### Default Rate Limits

The `BasicRateLimiter` in `ProductionAuthorizationPolicy` configures these default limits:

| Operation | Limit |
|-----------|-------|
| `READ_AGENT` | 30 req/min |
| `CREATE_GUEST_SESSION` | 10 req/min |
| `READ_SESSION` | 30 req/min |
| `LIST_EVENTS` | 240 req/min |
| `CREATE_CUSTOMER_EVENT` | 30 req/min |
| Default (Unspecified) | 100 req/min |

**Sources:** [src/parlant/api/authorization.py:226-235]()

### Client IP Identification

Rate limits are enforced per client IP address, extracted from request headers in this priority order:
1. `x-forwarded-for` (first IP in list)
2. `x-real-ip`
3. `cf-connecting-ip`
4. `request.client.host` (fallback)

**Sources:** [src/parlant/api/authorization.py:302-331]()

---

## Content Moderation

Parlant provides a moderation framework to inspect customer inputs for safety and jailbreak attempts.

### Moderation Services

The system uses `ModerationService` abstractions to process messages before they reach the engine.

| Service | Description |
|---------|-------------|
| `NoModeration` | Default service that performs no checks. [src/parlant/core/nlp/moderation.py:90-96]() |
| `LakeraGuard` | Integration with Lakera.ai for detecting jailbreaks, hate speech, and violence. [src/parlant/adapters/nlp/lakera.py:31-93]() |

### LakeraGuard Implementation

`LakeraGuard` maps Lakera detector types to Parlant `ModerationTag` values:
- `moderated_content_crime` -> `illicit`
- `moderated_content_hate` -> `hate`
- `prompt_attack` -> `jailbreak`

**Sources:** [src/parlant/adapters/nlp/lakera.py:45-55](), [src/parlant/adapters/nlp/lakera.py:58-68]()

### Integration in Session Module

The `SessionModule` uses `ModerationService` during message processing. Users can configure moderation levels:
- `Moderation.AUTO`: Standard moderation.
- `Moderation.PARANOID`: Enables `LakeraGuard` for aggressive jailbreak detection. [src/parlant/core/app_modules/sessions.py:93-100]()

**Sources:** [src/parlant/core/app_modules/sessions.py:85-90](), [src/parlant/core/app_modules/sessions.py:306-335]()

---

## API Security Best Practices

1.  **Policy Selection**: Use `DevelopmentAuthorizationPolicy` only for local testing. In production, always use `ProductionAuthorizationPolicy` or a custom subclass.
2.  **CORS Restrictions**: Override `configure_app` in production to restrict `allow_origins` to your specific domain. [src/parlant/api/authorization.py:155-156]()
3.  **Operation Whitelisting**: Ensure sensitive operations like `DELETE_AGENT` or `UPDATE_GUIDELINE` are protected by custom permission logic in `check_permission`. [src/parlant/api/authorization.py:254-277]()
4.  **IP Spoofing**: When behind a proxy, ensure your server correctly handles `x-forwarded-for` to prevent rate-limit bypass. [src/parlant/api/authorization.py:302-315]()

**Sources:** [src/parlant/api/authorization.py:176-202](), [src/parlant/api/authorization.py:214-277]()

---

# Page: Observability & Inspection

# Observability & Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/adapters/loggers/opentelemetry.py](src/parlant/adapters/loggers/opentelemetry.py)
- [src/parlant/adapters/loggers/websocket.py](src/parlant/adapters/loggers/websocket.py)
- [src/parlant/adapters/meter/opentelemetry.py](src/parlant/adapters/meter/opentelemetry.py)
- [src/parlant/adapters/nlp/hugging_face.py](src/parlant/adapters/nlp/hugging_face.py)
- [src/parlant/adapters/tracing/opentelemetry.py](src/parlant/adapters/tracing/opentelemetry.py)
- [src/parlant/api/health.py](src/parlant/api/health.py)
- [src/parlant/core/emission/event_buffer.py](src/parlant/core/emission/event_buffer.py)
- [src/parlant/core/emission/event_publisher.py](src/parlant/core/emission/event_publisher.py)
- [src/parlant/core/emissions.py](src/parlant/core/emissions.py)
- [src/parlant/core/engines/alpha/engine_context.py](src/parlant/core/engines/alpha/engine_context.py)
- [src/parlant/core/engines/alpha/hooks.py](src/parlant/core/engines/alpha/hooks.py)
- [src/parlant/core/health/__init__.py](src/parlant/core/health/__init__.py)
- [src/parlant/core/health/nlp_view.py](src/parlant/core/health/nlp_view.py)
- [src/parlant/core/health/reporter.py](src/parlant/core/health/reporter.py)
- [src/parlant/core/meter.py](src/parlant/core/meter.py)
- [src/parlant/core/nlp/embedding.py](src/parlant/core/nlp/embedding.py)
- [src/parlant/core/nlp/generation.py](src/parlant/core/nlp/generation.py)
- [src/parlant/core/persistence/data_collection.py](src/parlant/core/persistence/data_collection.py)
- [src/parlant/core/tracer.py](src/parlant/core/tracer.py)
- [tests/api/test_websocket_logger.py](tests/api/test_websocket_logger.py)
- [tests/core/stable/nlp/test_generation.py](tests/core/stable/nlp/test_generation.py)
- [tests/core/stable/test_health_reporter.py](tests/core/stable/test_health_reporter.py)
- [tests/sdk/test_server.py](tests/sdk/test_server.py)

</details>



## Purpose and Scope

This page describes Parlant's observability and inspection infrastructure, which provides visibility into agent processing, tool execution, and LLM interactions. The system tracks execution traces, metrics, and detailed inspection data that can be retrieved for debugging, monitoring, and auditing purposes. It integrates with OpenTelemetry for industry-standard telemetry export while maintaining an internal event-based inspection API.

---

## System Overview

Parlant's observability system consists of three primary components working together to provide comprehensive visibility:

### Core Observability Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **Tracer** | Distributed tracing across operations | Span hierarchy, trace_id propagation, span attributes |
| **Meter** | Performance metrics collection | Duration histograms, operation counters |
| **Logger** | Structured logging with scope support | Hierarchical scopes, trace context integration |
| **HealthReporter** | Real-time system health monitoring | Latency tracking, error rates, status aggregation |

These components are injected throughout the system and used consistently to track operations from API ingress through event processing to response generation.

**Sources:** [src/parlant/core/tracer.py:1-45](), [src/parlant/core/meter.py:1-25](), [src/parlant/core/loggers.py:1-35](), [src/parlant/core/health/reporter.py:21-35]()

---

## Distributed Tracing

### Tracer Architecture

The `Tracer` interface provides distributed tracing capabilities. Every processing operation creates spans that form a hierarchical trace tree, enabling detailed analysis of execution flow and timing.

#### Span Hierarchy During Message Processing

```mermaid
graph TB
    subgraph "AlphaEngine.process"
        ProcessSpan["span: 'process'<br/>(session_id attribute)"]
        
        subgraph "Preparation Phase"
            PrepIter1["span: 'preparation_iteration_1'"]
            PrepIter2["span: 'preparation_iteration_2'"]
            PrepIterN["span: 'preparation_iteration_N'"]
            
            GM1["span: 'guideline_matcher'"]
            TC1["span: 'tool_caller'"]
            
            GM2["span: 'guideline_matcher'"]
            TC2["span: 'tool_caller'"]
        end
        
        subgraph "Response Phase"
            MsgGen["span: 'message_generation'"]
        end
    end
    
    ProcessSpan --> PrepIter1
    ProcessSpan --> PrepIter2
    ProcessSpan --> PrepIterN
    
    PrepIter1 --> GM1
    PrepIter1 --> TC1
    
    PrepIter2 --> GM2
    PrepIter2 --> TC2
    
    ProcessSpan --> MsgGen
```

**Span Name Constants in Code**

The engine defines standard span names as constants:
- `preparation_iteration_{iteration_number}` - Each iteration of data gathering
- `guideline_matcher` - Guideline matching operations
- `response_analysis` - Response analysis phase
- `message_generation` - Message generation operations
- `tool_caller` - Tool calling and execution

**Sources:** [src/parlant/core/tracer.py:15-45](), [src/parlant/core/persistence/data_collection.py:42-53]()

### Trace ID Propagation

Every event created in a session carries a `trace_id` that links it to the processing span that generated it. This enables correlation between input events, tool executions, and agent responses.

**Sources:** [src/parlant/core/engines/alpha/engine_context.py:67-75](), [src/parlant/core/engines/alpha/engine_context.py:183-185]()

---

## Metrics & Health Reporting

### Meter and Histogram System

The `Meter` interface provides metrics collection through duration histograms and counters. Each major operation creates a histogram to track timing distributions.

#### Key Metrics in NLP Operations

| Metric Name | Description | Measurement Point |
|-------------|-------------|-------------------|
| `embed` | Duration of embedding requests | `BaseEmbedder.embed()` |
| `stream` | Duration of streaming generation | `BaseStreamingTextGenerator.generate()` |
| `nlp.tokens` | Counter for tokens consumed | `BaseEmbedder` and `BaseSchematicGenerator` |

**Sources:** [src/parlant/core/nlp/embedding.py:118-121](), [src/parlant/core/nlp/generation.py:129-133](), [src/parlant/core/nlp/embedding.py:228-233]()

### HealthReporter

The `HealthReporter` tracks the operational status of the system by aggregating reports into views. It calculates `OverallHealth` (HEALTHY, DEGRADED, UNHEALTHY) based on configured thresholds.

- **NLPHealthView**: Specifically monitors LLM/Embedding latencies and success rates.
- **RollingCounter**: Used to calculate windowed averages for health checks.

**Sources:** [src/parlant/core/health/reporter.py:100-140](), [src/parlant/core/health/nlp_view.py:35-50](), [tests/core/stable/test_health_reporter.py:21-33]()

---

## Event Inspection System

The inspection system captures detailed execution data for each processing trace, storing it alongside events for later retrieval.

### Inspection Data Structure

```mermaid
graph TB
    InspectionDoc["_InspectionDocument"]
    
    subgraph "Preparation Data"
        PrepIter["_PreparationIterationDocument"]
        GuidelineMatches["guideline_matches: Sequence[GuidelineMatch]"]
        ToolCalls["tool_calls: Sequence[ToolCall]"]
        Terms["terms: Sequence[Term]"]
        ContextVars["context_variables: Sequence[ContextVariable]"]
        PrepGen["generations: _PreparationIterationGenerationsDocument"]
    end
    
    subgraph "Response Data"
        MsgGen["_MessageGenerationInspectionDocument"]
        Generations["generations: Sequence[_GenerationInfoDocument]"]
        Messages["messages: Sequence[str | None]"]
    end
    
    subgraph "Generation Details"
        GenInfo["_GenerationInfoDocument"]
        SchemaName["schema_name: str"]
        Model["model: str"]
        Duration["duration: float"]
        Usage["usage: _UsageInfoDocument"]
    end
    
    InspectionDoc --> PrepIter
    InspectionDoc --> MsgGen
    PrepIter --> PrepGen
    PrepGen --> GenInfo
    MsgGen --> Generations
    Generations --> GenInfo
```

**Sources:** [src/parlant/core/nlp/generation_info.py:15-40](), [src/parlant/core/engines/alpha/engine_context.py:48-55](), [src/parlant/core/engines/alpha/engine_context.py:138-154]()

---

## Custom Instrumentation & Hooks

### EngineHooks

`EngineHooks` allow developers to inject custom logic or instrumentation at specific points in the `AlphaEngine` lifecycle.

| Hook | When Called |
|------|-------------|
| `on_error` | When the engine encounters a runtime exception |
| `on_preparing` | Before starting preparation iterations |
| `on_draft_generated` | After a message draft is created |
| `on_guideline_selected` | When a specific guideline is matched for use |

**Sources:** [src/parlant/core/engines/alpha/hooks.py:51-110]()

### Data Collection

The `DataCollectingSchematicGenerator` is a wrapper that persists every prompt, completion, and usage statistic to the filesystem. This is useful for dataset creation and offline evaluation.

**Sources:** [src/parlant/core/persistence/data_collection.py:16-31](), [src/parlant/core/persistence/data_collection.py:57-64]()

---

## OpenTelemetry Integration

Parlant provides native adapters for OpenTelemetry (OTLP) to export logs, metrics, and traces.

### OTLP Adapters

- **OpenTelemetryMeter**: Exports duration histograms and counters via gRPC or HTTP.
- **OpenTelemetryLogger**: Wraps `structlog` to inject `trace_id` and `span_id` into log records and exports them via OTLP.
- **OpenTelemetryTracer**: (Implied by standard adapter pattern) Handles span lifecycle and propagation.

**Sources:** [src/parlant/adapters/meter/opentelemetry.py:69-111](), [src/parlant/adapters/loggers/opentelemetry.py:20-76](), [src/parlant/adapters/loggers/opentelemetry.py:95-129]()

### Log/Trace Correlation in Diagrams

The following diagram bridges the code entities responsible for telemetry with the resulting data flow.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Tracer["Tracer (parlant.core.tracer)"]
        OTEL_Logger["OpenTelemetryLogger (parlant.adapters.loggers)"]
        WS_Logger["WebSocketLogger (parlant.adapters.loggers)"]
        Engine["AlphaEngine (parlant.core.engines.alpha)"]
    end

    subgraph "Telemetry Space"
        TraceID["trace_id (UUID)"]
        SpanID["span_id (UUID)"]
        LogPayload["Log Message + Attributes"]
    end

    Tracer -- "provides" --> TraceID
    Tracer -- "provides" --> SpanID
    Engine -- "uses" --> Tracer
    OTEL_Logger -- "injects" --> TraceID
    OTEL_Logger -- "injects" --> SpanID
    WS_Logger -- "broadcasts" --> LogPayload
```

**Sources:** [src/parlant/adapters/loggers/opentelemetry.py:108-109](), [src/parlant/adapters/loggers/websocket.py:48-53]()

---

## Debugging Tools

### WebSocket Logger

The `WebSocketLogger` allows real-time log streaming to the Parlant Web UI. It enqueues logs and broadcasts them to active subscriptions, including the `trace_id` for UI-side correlation.

**Sources:** [src/parlant/adapters/loggers/websocket.py:34-60](), [src/parlant/adapters/loggers/websocket.py:98-130]()

### Healthz Endpoint

The `/healthz` endpoint provides a snapshot of system health, including the status of all registered `HealthView` instances.

**Sources:** [src/parlant/api/health.py:1-40](), [tests/sdk/test_server.py:89-95]()

---

## Inspection Flow

### From Generation to Storage

```mermaid
sequenceDiagram
    participant SG as SchematicGenerator
    participant DC as DataCollectingSchematicGenerator
    participant T as Tracer
    participant FS as FileSystem

    SG->>DC: generate(prompt)
    DC->>T: get_attribute("session_id")
    T-->>DC: "sess_123"
    DC->>SG: _wrapped_generator.generate()
    SG-->>DC: SchematicGenerationResult
    DC->>FS: write(prompt.txt, usage.txt)
    DC-->>SG: return result
```

**Sources:** [src/parlant/core/persistence/data_collection.py:38-55](), [src/parlant/core/persistence/data_collection.py:86-92]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [CLAUDE.md](CLAUDE.md)
- [scripts/ci/github_action_ubuntu_2404_free_space.sh](scripts/ci/github_action_ubuntu_2404_free_space.sh)
- [scripts/publish.py](scripts/publish.py)
- [scripts/version.py](scripts/version.py)
- [src/parlant/api/services.py](src/parlant/api/services.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)

</details>



This document provides an overview of Parlant's development and testing infrastructure, including the testing framework, development environment setup, and extension mechanisms. It serves as a guide for developers who want to contribute to Parlant or build custom extensions.

For detailed information on specific topics, see:
- Testing Framework implementation - [Testing Framework](#11.1)
- Development environment setup - [Development Environment](#11.2)
- Creating custom components - [Extension & Customization](#11.3)

## Development Architecture

Parlant provides a comprehensive development and testing infrastructure that supports multiple development workflows and testing strategies.

```mermaid
graph TB
    subgraph "Development Tools"
        CLI["parlant CLI<br/>client.py"]
        Server["parlant-server<br/>server.py"]
        MigrationTool["parlant-prepare-migration<br/>prepare_migration.py"]
        VersionTool["scripts/version.py"]
    end
    
    subgraph "Testing Framework"
        Behave["Behave/Gherkin<br/>Feature testing"]
        NLPTest["nlp_test<br/>LLM-as-a-Judge"]
        Utilities["test_utilities.py<br/>Fixtures & Helpers"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>Core components"]
        E2ETests["E2E Tests<br/>Server integration"]
        APITests["API Tests<br/>Endpoint validation"]
    end
    
    subgraph "Test Infrastructure"
        Fixtures["pytest fixtures<br/>conftest.py"]
        CachedGen["CachedSchematicGenerator<br/>Response caching"]
        JournalHooks["JournalingEngineHooks<br/>Context tracking"]
    end
    
    subgraph "Extension Points"
        Hooks["EngineHooks<br/>Lifecycle events"]
        Modules["External modules<br/>--module flag"]
        ToolServices["ToolService<br/>Custom integrations"]
    end
    
    CLI --> Server
    Server --> Hooks
    Server --> Modules
    
    Fixtures --> Utilities
    Utilities --> CachedGen
    Utilities --> JournalHooks
    
    UnitTests --> Fixtures
    E2ETests --> Fixtures
    APITests --> Fixtures
```

**Development Architecture Overview**

Sources: [src/parlant/bin/client.py:1-50](), [src/parlant/bin/server.py:1-100](), [tests/test_utilities.py:124-137](), [scripts/version.py:1-30]()

## Testing Framework

Parlant includes an integrated testing framework that often uses "LLM-as-a-Judge" assertions via `nlp_test` to validate agent behavior in natural language rather than exact string matching.

### Core Components

| Component | Purpose | Key Entity/Function |
|-----------|---------|-------------|
| **nlp_test** | LLM-based condition checking for assertions | `nlp_test()` [tests/test_utilities.py:178-227]() |
| **Engine Hooks** | Tracks engine state for validation | `JournalingEngineHooks` [tests/test_utilities.py:124-137]() |
| **Mock Servers** | Simulates external tool environments | `run_service_server`, `run_mcp_server` [tests/test_utilities.py:102-104]() |
| **Sync Awaiter** | Synchronous execution of async code in tests | `SyncAwaiter` [tests/test_utilities.py:115-121]() |

### Test Utilities

The test infrastructure provides several utilities to improve test performance and debugging:

| Utility | Purpose | Location |
|---------|---------|----------|
| `CachedSchematicGenerator` | Caches LLM responses to speed up test execution | [tests/test_utilities.py:239-312]() |
| `JournalingEngineHooks` | Tracks `EngineContext` per trace ID for debugging | [tests/test_utilities.py:124-137]() |
| `_TestLogger` | Capture logs during test execution | [tests/test_utilities.py:139-177]() |
| `create_agent` | Helper to bootstrap agents in tests | [tests/test_utilities.py:229-235]() |

Sources: [tests/test_utilities.py:115-312]()

## Test Types

Parlant supports multiple testing approaches, ranging from low-level unit tests to full system E2E tests.

### Unit & API Tests
API tests validate the REST layer using `httpx.AsyncClient`. They verify DTO transformations and error handling.

```python
# Example from tests/api/test_services.py
async def test_that_sdk_service_is_created(async_client: httpx.AsyncClient) -> None:
    response = await async_client.put(
        "/services/my_sdk_service",
        json={"kind": "sdk", "sdk": {"url": "https://example.com/sdk"}}
    )
    assert response.status_code == 200
```
Sources: [tests/api/test_services.py:35-57]()

### E2E Tests
End-to-end tests validate the complete system through the server and CLI, often testing persistence across restarts.

```mermaid
graph TB
    subgraph "Test Process"
        TestFunc["test_that_guidelines_are_loaded"]
        ServerProc["subprocess.Popen<br/>run_server()"]
    end
    
    subgraph "Verification"
        APIClient["API Helper"]
        NLPJudge["nlp_test()"]
    end
    
    TestFunc -->|Starts| ServerProc
    TestFunc -->|Queries| APIClient
    APIClient -->|Requests| ServerProc
    TestFunc -->|Validates| NLPJudge
```

**E2E Test Architecture**

Sources: [tests/e2e/test_server_cli.py:65-95](), [tests/e2e/test_utilities.py:95-170]()

## Development Environment

### Tooling
Parlant uses `uv` for package management and project orchestration.

- **Installation**: Managed via `scripts/install_packages.py`.
- **Versioning**: Controlled by `scripts/version.py`, which updates `pyproject.toml` and `src/parlant/core/version.py`. [scripts/version.py:72-85]()
- **Dev Container**: A pre-configured `.devcontainer/devcontainer.json` provides a consistent environment with `mypy`, `ruff`, and Python 3.10. [.devcontainer/devcontainer.json:12-32]()

### Server Configuration
The server can be started with custom modules to extend its functionality at runtime.

```bash
# Start server with a specific module
parlant-server run --module tests.modules.tech_store
```
Sources: [tests/e2e/test_server_cli.py:171-172](), [src/parlant/bin/server.py:1-100]()

## Extension Mechanisms

### Engine Hooks
Developers can intercept the `AlphaEngine` loop by implementing `EngineHooks`. The `JournalingEngineHooks` is a primary example used in testing to capture `EngineContext`.

Sources: [tests/test_utilities.py:124-137](), [src/parlant/core/engines/alpha/hooks.py:1-50]()

### Custom Tool Services
New tool integration types can be added by implementing the `ToolService` interface. Current implementations include:
- `PluginClient` (SDK/Native) [src/parlant/api/services.py:32]()
- `OpenAPIClient` [src/parlant/api/services.py:33]()
- `MCPToolClient` [src/parlant/api/services.py:31]()

### CI/CD Pipeline
Parlant uses GitHub Actions for automation:
- **Linting**: `ruff` and `mypy` checks on every PR. [.github/workflows/lint.yml:39-41]()
- **Docker**: Automated builds for `amd64` and `arm64` published to `ghcr.io`. [.github/workflows/docker-publish.yml:81-92]()
- **Publishing**: Managed via `scripts/publish.py` for both PyPI and Docker. [scripts/publish.py:49-112]()

Sources: [scripts/publish.py:1-113](), [.github/workflows/lint.yml:1-42]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/services.py](src/parlant/api/services.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/common/utils.py](tests/core/common/utils.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/stable/engines/alpha/features/baseline/conversation.feature](tests/core/stable/engines/alpha/features/baseline/conversation.feature)
- [tests/core/stable/engines/alpha/features/baseline/glossary.feature](tests/core/stable/engines/alpha/features/baseline/glossary.feature)
- [tests/core/stable/engines/alpha/features/baseline/supervision.feature](tests/core/stable/engines/alpha/features/baseline/supervision.feature)
- [tests/core/stable/engines/alpha/features/user_stories/conversation.feature](tests/core/stable/engines/alpha/features/user_stories/conversation.feature)
- [tests/core/stable/engines/alpha/test_baseline_scenarios.py](tests/core/stable/engines/alpha/test_baseline_scenarios.py)
- [tests/core/stable/engines/alpha/test_user_story_scenarios.py](tests/core/stable/engines/alpha/test_user_story_scenarios.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/core/unstable/engines/alpha/features/baseline/conversation.feature](tests/core/unstable/engines/alpha/features/baseline/conversation.feature)
- [tests/core/unstable/engines/alpha/features/baseline/supervision.feature](tests/core/unstable/engines/alpha/features/baseline/supervision.feature)
- [tests/core/unstable/engines/alpha/features/user_stories/conversation.feature](tests/core/unstable/engines/alpha/features/user_stories/conversation.feature)
- [tests/core/unstable/engines/alpha/test_baseline_scenarios.py](tests/core/unstable/engines/alpha/test_baseline_scenarios.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)

</details>



## Purpose and Scope

Parlant's testing framework provides a comprehensive infrastructure for validating system behavior through Behave-based feature tests, pytest-based unit tests, end-to-end tests, and API integration tests. The framework emphasizes declarative behavior specification through Gherkin scenarios, test result caching to minimize LLM API calls during development, and extensive utilities for simulating agent interactions, tool execution, and message generation.

For information about the development environment setup, see [Development Environment](). For extension points and customization hooks, see [Extension & Customization]().

---

## Test Organization Structure

Parlant organizes tests into distinct categories with specialized utilities and execution patterns for each layer of the system.

**Natural Language Space to Code Entity Space: Test Infrastructure**
```mermaid
graph TB
    subgraph "Test Categories"
        FeatureTests["Feature Tests (Behave)<br/>tests/core/*/engines/alpha/features/"]
        UnitTests["Unit Tests (pytest)<br/>tests/core/stable/"]
        E2ETests["End-to-End Tests<br/>tests/e2e/"]
        APITests["API Integration Tests<br/>tests/api/"]
    end
    
    subgraph "Test Infrastructure (Code Entities)"
        TestUtilities["tests/test_utilities.py<br/>Core test helpers"]
        ToolUtilities["tests/tool_utilities.py<br/>Tool function mocks"]
        StepDefinitions["tests/core/common/engines/alpha/steps/"]
        ContextOfTest["ContextOfTest class<br/>Test execution context"]
    end
    
    subgraph "Test Support Systems"
        CachedGenerator["CachedSchematicGenerator class<br/>LLM response caching"]
        JournalingHooks["JournalingEngineHooks class<br/>Engine context capture"]
        SyncAwaiter["SyncAwaiter class<br/>Async/sync bridge"]
        ServerMocks["Server Mocks<br/>PluginServer, OpenAPI, MCP"]
    end
    
    FeatureTests --> StepDefinitions
    FeatureTests --> ContextOfTest
    UnitTests --> TestUtilities
    E2ETests --> TestUtilities
    APITests --> TestUtilities
    
    StepDefinitions --> ToolUtilities
    StepDefinitions --> CachedGenerator
    ContextOfTest --> JournalingHooks
    ContextOfTest --> SyncAwaiter
    
    TestUtilities --> CachedGenerator
    TestUtilities --> ServerMocks
```

**Sources:** [tests/test_utilities.py:1-136](), [tests/e2e/test_utilities.py:1-65](), [tests/core/stable/engines/alpha/test_baseline_scenarios.py:17-34]()

---

## Behave-Based Feature Testing

Parlant uses Behave (pytest-bdd) to define agent behavior through Gherkin scenarios. These are categorized into `stable` and `unstable` directories to distinguish between reliable baselines and experimental behaviors.

### Feature Classification (Stable vs. Unstable)
Tests are organized by their stochastic reliability:
- **Stable:** Features that pass consistently with current LLM models. [tests/core/stable/engines/alpha/test_baseline_scenarios.py:36-56]()
- **Unstable:** Features that may exhibit non-deterministic failures due to LLM variance. [tests/core/unstable/engines/alpha/features/user_stories/conversation.feature:1-34]()

### Step Definition Architecture

**Natural Language Space to Code Entity Space: Gherkin Binding**
```mermaid
graph LR
    subgraph "Gherkin Step (Natural Language)"
        GivenStep["'Given a guideline {name}...'"]
        WhenStep["'When processing is triggered'"]
        ThenStep["'Then a message event is emitted'"]
    end
    
    subgraph "Step Definition (Python Code)"
        GuidelinesSteps["tests/core/common/engines/alpha/steps/guidelines.py<br/>@step decorator"]
        EventsSteps["tests/core/common/engines/alpha/steps/events.py<br/>@step decorator"]
        SessionsSteps["tests/core/common/engines/alpha/steps/sessions.py<br/>@step decorator"]
    end
    
    subgraph "Parlant Core Entities"
        GuidelineStore["GuidelineStore.create_guideline()"]
        Application["Application.sessions.trigger_processing()"]
        Event["Event class"]
    end
    
    GivenStep -.-> GuidelinesSteps
    WhenStep -.-> SessionsSteps
    ThenStep -.-> EventsSteps
    
    GuidelinesSteps --> GuidelineStore
    SessionsSteps --> Application
    EventsSteps --> Event
```

Step definitions use the `@step` decorator to bind Gherkin phrases to Python functions. Each step receives a `ContextOfTest` fixture containing the dependency injection container and event history.

**Sources:** [tests/core/stable/engines/alpha/features/baseline/conversation.feature:8-31](), [tests/core/stable/engines/alpha/test_baseline_scenarios.py:20-34](), [tests/core/unstable/engines/alpha/features/user_stories/conversation.feature:1-7]()

---

## Test Utilities & Fixtures

### Core Test Helpers

The framework provides specialized utilities for creating test data and executing operations.

| Function | File Path | Purpose |
|----------|-----------|---------|
| `nlp_test` | [tests/test_utilities.py:178-227]() | Uses `GPT_4o` to determine if a generated response matches a specific natural language condition. |
| `SyncAwaiter` | [tests/test_utilities.py:115-121]() | A wrapper that allows running async code within synchronous pytest-bdd step functions. |
| `JournalingEngineHooks` | [tests/test_utilities.py:123-136]() | Captures `EngineContext` during processing for post-test inspection of guideline matching and tool calls. |
| `run_server` | [tests/e2e/test_utilities.py:94-170]() | Subprocess wrapper for `parlant.bin.server` used in E2E tests. |

**Sources:** [tests/test_utilities.py:115-227](), [tests/e2e/test_utilities.py:94-170]()

### Schematic Generation Caching

To minimize LLM API costs and latency, Parlant uses a caching layer for `SchematicGenerator`.

```mermaid
graph TB
    subgraph "Inference Request"
        Gen["SchematicGenerator.generate()"]
    end
    
    subgraph "Caching Logic"
        CacheFile["schematic_generation_test_cache.json"]
        HashCalc["SHA256(prompt + hints)"]
        Lookup{"Cache Hit?"}
    end
    
    Gen --> HashCalc
    HashCalc --> Lookup
    Lookup -- "Yes" --> ReturnResult["Return SchematicGenerationResult"]
    Lookup -- "No" --> LLMCall["Call OpenAI/Anthropic API"]
    LLMCall --> SaveCache["Save to CacheFile"]
    SaveCache --> ReturnResult
```

The `GLOBAL_SCHEMATIC_GENERATION_CACHE_FILE` stores `SchematicGenerationResult` objects indexed by a hash of the prompt and inference hints.

**Sources:** [tests/test_utilities.py:99-100](), [tests/test_utilities.py:179-186]()

---

## Mocking Strategies

Parlant supports mocking external services to test tool integrations without real network dependencies.

### Service Mocks
The framework provides utilities to spin up ephemeral servers for different service kinds:
- **SDK Service:** `run_service_server` uses `PluginServer` to host `@tool` decorated functions. [tests/test_utilities.py:34]()
- **OpenAPI Service:** `run_openapi_server` hosts a FastAPI app with a generated OpenAPI spec. [tests/test_utilities.py:33]()
- **MCP Service:** `run_mcp_server` initializes an `MCPToolServer`. [tests/test_utilities.py:35]()

### CLI Mocking
E2E tests use `run_cli` to execute the Parlant CLI as a subprocess, communicating with a test server instance via the REST API.

```python
async def run_cli(*args: str, address: str = SERVER_ADDRESS, **kwargs: Any) -> subprocess.Process:
    exec_args = [
        "uv", "run", "python", CLI_CLIENT_PATH.as_posix(),
        "--server", address,
    ] + list(args)
    return await asyncio.create_subprocess_exec(*exec_args, **kwargs)
```

**Sources:** [tests/e2e/test_client_cli_via_api.py:41-51](), [tests/e2e/test_server_cli.py:123-147](), [tests/api/test_services.py:27-32]()

---

## API Integration Testing

API tests validate the `APIRouter` implementations in `parlant.api`. They use a `httpx.AsyncClient` to perform requests against the application.

**Key API Test Patterns:**
- **Service Creation:** Validates that SDK, OpenAPI, and MCP services can be registered and their tools discovered. [tests/api/test_services.py:35-57]()
- **Validation:** Ensures that invalid URLs (missing `http://` or `https://`) return `HTTP_422_UNPROCESSABLE_CONTENT`. [tests/api/test_services.py:59-74]()
- **Persistence:** E2E tests verify that guidelines, context variables, and services persist across server restarts. [tests/e2e/test_server_cli.py:65-95]()

**Sources:** [tests/api/test_services.py:1-200](), [tests/e2e/test_server_cli.py:65-170]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.githooks/prepare-commit-msg](.githooks/prepare-commit-msg)
- [.github/dco.yml](.github/dco.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DCO.md](DCO.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [scripts/ci/github_action_ubuntu_2404_free_space.sh](scripts/ci/github_action_ubuntu_2404_free_space.sh)
- [scripts/publish.py](scripts/publish.py)
- [scripts/version.py](scripts/version.py)
- [src/parlant/bin/client.py](src/parlant/bin/client.py)
- [src/parlant/bin/prepare_migration.py](src/parlant/bin/prepare_migration.py)
- [src/parlant/core/evaluations.py](src/parlant/core/evaluations.py)
- [src/parlant/core/services/indexing/behavioral_change_evaluation.py](src/parlant/core/services/indexing/behavioral_change_evaluation.py)
- [src/parlant/core/version.py](src/parlant/core/version.py)
- [uv.lock](uv.lock)

</details>



This page covers setting up a development environment for working on Parlant itself, running the development server, managing database migrations, and utilizing built-in development utilities.

## Installation and Setup

### Package Management with Poetry and uv

Parlant uses `pyproject.toml` to define its build system and dependencies. While compatible with standard `pip`, development workflows often utilize `Poetry` or `uv` for lockfile management and environment isolation.

- **uv**: Configured via `[tool.uv]` in `pyproject.toml`, providing fast dependency resolution and overrides for specific version conflicts [pyproject.toml:130-154]().
- **Poetry**: The project includes a `poetry.lock` file for reproducible environments [poetry.lock:1-13]().

### Python Version Requirements

Parlant requires Python 3.10 or higher. The upper bound is currently restricted to 3.15 to maintain compatibility with `torch` 2.8+ and `triton` dependencies [pyproject.toml:11]().

### Core and Optional Dependencies

Core dependencies include **FastAPI** for the API layer, **lagom** for dependency injection, and **OpenAI** as the primary NLP provider [pyproject.toml:12-64](). 

Optional features are grouped into extras:
| Extra | Purpose | Key Package |
|-------|---------|-------------|
| `chroma` | Vector storage | `chromadb>=1.1.1` [pyproject.toml:72]() |
| `mongo` | Document storage | `pymongo>=4.11.1` [pyproject.toml:74]() |
| `anthropic`| NLP Provider | `anthropic>=0.60.0` [pyproject.toml:76]() |
| `mcp` | Tool integration | `mcp>=1.23.0` [pyproject.toml:33]() |

**Sources:** [pyproject.toml:1-111]()

## Running the Development Server

The server entry point is `parlant.bin.server:main`, which is exposed as the `parlant-server` script [pyproject.toml:68]().

### Startup Flow and Container Setup

The server uses a `lagom.Container` to manage singletons and dependencies [src/parlant/bin/server.py:537-540]().

```mermaid
graph TD
    Main["parlant-server run"] --> Setup["setup_container()"]
    Setup --> Singleton["_define_singleton() registrations"]
    Singleton --> NLP["Load NLPService (e.g., load_openai)"]
    Singleton --> Stores["Initialize Stores (AgentStore, SessionStore, etc.)"]
    Stores --> FastAPI["create_api_app()"]
    FastAPI --> Uvicorn["uvicorn.run()"]
```
**Title:** Server Initialization Flow

Key singletons registered in the container include:
- `AgentStore`: Manages agent definitions [src/parlant/bin/server.py:596]().
- `SessionStore`: Manages active conversational sessions [src/parlant/bin/server.py:597]().
- `NLPService`: Abstracted LLM provider interface [src/parlant/bin/server.py:583]().

**Sources:** [src/parlant/bin/server.py:537-767]()

## Data Storage and Migration

### Persistence Layer

Parlant supports multiple database backends through the `DocumentDatabase` and `VectorDatabase` abstractions [src/parlant/bin/prepare_migration.py:137-141](). By default, it uses `JSONFileDocumentDatabase` for structured data and `ChromaDatabase` for vector embeddings [src/parlant/bin/prepare_migration.py:73-74]().

Data is typically stored in a directory defined by the `PARLANT_HOME` environment variable, defaulting to `parlant-data` [src/parlant/bin/prepare_migration.py:158-160]().

### Migration Workflow

When schema changes occur, the `parlant-prepare-migration` utility is used to upgrade existing data [pyproject.toml:69]().

```mermaid
graph LR
    subgraph "Migration Registry"
        Reg["register_migration()"]
    end
    
    subgraph "Execution"
        Prepare["parlant-prepare-migration"]
        Check["get_component_versions()"]
        Run["migrate_*() functions"]
    end

    Prepare --> Check
    Check --> Run
    Reg -.-> Run
```
**Title:** Migration System Architecture

The migration script handles:
- **Version Checkpoints**: Tracking `from_version` and `to_version` for specific components (e.g., guidelines, journeys) [src/parlant/bin/prepare_migration.py:176-184]().
- **Component Migrations**: Specific functions like `migrate_guidelines_0_1_0_to_0_3_0` handle data transformation [src/parlant/bin/prepare_migration.py:41]().
- **Database Abstraction**: The script is designed to accept generic `DocumentDatabase` and `VectorDatabase` types to support different backends [src/parlant/bin/prepare_migration.py:18-24]().

**Sources:** [src/parlant/bin/prepare_migration.py:15-201]()

## Local Tool Development

Parlant facilitates local tool development through several service types.

### Plugin Servers and MCP
Developers can create local tools using the `@tool` decorator. These can be served via:
- **PluginServer**: A dedicated FastAPI-based server for SDK services.
- **MCPToolServer**: Utilizing the Model Context Protocol (MCP) via `fastmcp` [pyproject.toml:25]().

### CLI for Tool Management
The `parlant` CLI client allows developers to inspect and manage tools and services locally [src/parlant/bin/client.py:139-152]().

| Command | Description |
|---------|-------------|
| `parlant service list` | Lists registered tool services [src/parlant/bin/client.py:614](). |
| `parlant tool list` | Lists tools available within a specific service [src/parlant/bin/client.py:643](). |

**Sources:** [src/parlant/bin/client.py:614-650](), [pyproject.toml:25-33]()

## Development Utilities

### Versioning Scripts
The repository includes a `scripts/version.py` utility to manage semver bumping across the codebase, including updating `src/parlant/core/version.py` and `pyproject.toml` [scripts/version.py:72-85]().

### Dev Container Support
A `.devcontainer` configuration is provided for VS Code, which automates environment setup using a Dockerfile and an initialization script `scripts/initialize_repo.py` [.devcontainer/devcontainer.json:1-10]().

**Sources:** [scripts/version.py:1-173](), [.devcontainer/devcontainer.json:1-53]()

---

# Page: Extension & Customization

# Extension & Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parlant/api/chat/dist/assets/index-CrGGfMHl.js](src/parlant/api/chat/dist/assets/index-CrGGfMHl.js)
- [src/parlant/api/chat/dist/assets/index-DIdtHchq.css](src/parlant/api/chat/dist/assets/index-DIdtHchq.css)
- [src/parlant/core/emission/event_buffer.py](src/parlant/core/emission/event_buffer.py)
- [src/parlant/core/emission/event_publisher.py](src/parlant/core/emission/event_publisher.py)
- [src/parlant/core/emissions.py](src/parlant/core/emissions.py)
- [src/parlant/core/engines/alpha/engine_context.py](src/parlant/core/engines/alpha/engine_context.py)
- [src/parlant/core/engines/alpha/guideline_matching/custom_guideline_matching_strategy.py](src/parlant/core/engines/alpha/guideline_matching/custom_guideline_matching_strategy.py)
- [src/parlant/core/engines/alpha/hooks.py](src/parlant/core/engines/alpha/hooks.py)
- [src/parlant/core/engines/alpha/planners.py](src/parlant/core/engines/alpha/planners.py)
- [src/parlant/core/engines/alpha/planning/__init__.py](src/parlant/core/engines/alpha/planning/__init__.py)
- [src/parlant/core/services/indexing/indexer.py](src/parlant/core/services/indexing/indexer.py)
- [src/parlant/core/tracer.py](src/parlant/core/tracer.py)
- [tests/core/stable/services/indexing/test_indexer.py](tests/core/stable/services/indexing/test_indexer.py)
- [tests/sdk/test_planners.py](tests/sdk/test_planners.py)

</details>



## Purpose and Scope

This document describes the mechanisms for extending Parlant's core functionality without modifying the framework itself. It covers the module system, dependency injection patterns, engine hooks, custom storage backends, custom NLP/tool services, and the implementation of custom planners and guideline matching strategies.

---

## Module System

Parlant's module system allows you to load external Python modules that can modify the framework's behavior at startup and runtime. Modules provide lifecycle hooks to configure dependency injection, initialize resources, and perform cleanup.

### Module Discovery and Loading

```mermaid
graph TB
    Start["Server Startup"]
    
    subgraph "Module Discovery"
        ConfigFile["parlant.toml<br/>[parlant]<br/>modules = ['module_1', 'module_2']"]
        CLIArgs["CLI Arguments<br/>--module flag"]
        GetModules["get_module_list_from_config()"]
    end
    
    subgraph "Module Loading"
        ImportModule["importlib.import_module()"]
        CheckHooks["Check for Hooks:<br/>- configure_module<br/>- initialize_module<br/>- shutdown_module"]
    end
    
    subgraph "Lifecycle Hooks"
        Configure["configure_module(container)<br/>→ returns new Container"]
        Initialize["initialize_module(container)<br/>→ setup resources"]
        Shutdown["shutdown_module()<br/>→ cleanup on exit"]
    end
    
    Start --> ConfigFile
    Start --> CLIArgs
    ConfigFile --> GetModules
    CLIArgs --> GetModules
    GetModules --> ImportModule
    ImportModule --> CheckHooks
    CheckHooks --> Configure
    Configure --> Initialize
    
    style Configure fill:none
    style Initialize fill:none
    style Shutdown fill:none
```

**Sources:** `[src/parlant/bin/server.py:362-401]()`

### Module Structure

A Parlant module is a Python module with optional lifecycle hook functions:

| Hook Function | Purpose | Arguments | Return Value |
|---------------|---------|-----------|--------------|
| `configure_module` | Modify dependency injection container | `container: Container` | `Container | None` |
| `initialize_module` | Initialize resources after container setup | `container: Container` | `None` |
| `shutdown_module` | Clean up resources on server shutdown | None | `None` |

**Sources:** `[src/parlant/bin/server.py:374-401]()`

---

## Dependency Injection via Container

Parlant uses the `lagom` dependency injection framework. The `Container` object manages singleton instances and their dependencies. Extension modules can override default implementations by registering new bindings.

### Container Setup Flow

```mermaid
graph TB
    subgraph "Base Container Setup"
        SetupContainer["setup_container()"]
        RegisterCore["Register Core Singletons:<br/>- BackgroundTaskService<br/>- ContextualCorrelator<br/>- Logger<br/>- IdGenerator"]
        RegisterPolicies["Register Default Policies:<br/>- EngineHooks<br/>- OptimizationPolicy"]
        RegisterEngine["Register Engine:<br/>- AlphaEngine<br/>- MessageGenerator<br/>- GuidelineMatcher"]
    end
    
    subgraph "Module Configuration"
        LoadModules["load_modules()"]
        CallConfigure["call configure_module()"]
        NewContainer["Module returns<br/>modified Container"]
    end
    
    subgraph "Initialization"
        InitContainer["initialize_container()"]
        CreateStores["Create Document/Vector Stores"]
        CallInitialize["call initialize_module()"]
    end
    
    SetupContainer --> RegisterCore
    RegisterCore --> RegisterPolicies
    RegisterPolicies --> RegisterEngine
    
    RegisterEngine --> LoadModules
    LoadModules --> CallConfigure
    CallConfigure --> NewContainer
    
    NewContainer --> InitContainer
    InitContainer --> CreateStores
    CreateStores --> CallInitialize
    
    style CallConfigure fill:none
    style NewContainer fill:none
    style CallInitialize fill:none
```

**Sources:** `[src/parlant/bin/server.py:437-543]()`, `[src/parlant/bin/server.py:546-789]()`, `[src/parlant/bin/server.py:813-858]()`

---

## Engine Hooks

The `EngineHooks` system allows you to intercept and modify the agent's behavior at various execution points. Hooks can observe `EngineContext`, modify payloads, or bail out of processing.

### Hook Architecture

The `EngineHooks` class `[src/parlant/core/engines/alpha/hooks.py:51-110]()` contains lists of `EngineHook` callables. An `EngineHook` takes an `EngineContext`, a payload (Any), and an optional `Exception` `[src/parlant/core/engines/alpha/hooks.py:44-47]()`.

```mermaid
graph TB
    subgraph "AlphaEngine Processing"
        OnPrep["on_preparing"]
        OnIterStart["on_preparation_iteration_start"]
        OnDraft["on_draft_generated"]
        OnMsgGen["on_message_generated"]
        OnError["on_error"]
    end
    
    subgraph "Hook Execution"
        HookCall["EngineHookResult"]
        CALL_NEXT["CALL_NEXT: Run next hook"]
        RESOLVE["RESOLVE: Stop chain"]
        BAIL["BAIL: Interrupt execution"]
    end

    OnPrep --> HookCall
    OnDraft --> HookCall
    OnError --> HookCall
    HookCall --> CALL_NEXT
    HookCall --> RESOLVE
    HookCall --> BAIL
```

**Key Hook Results:**
*   `CALL_NEXT`: Runs the next hook in the chain `[src/parlant/core/engines/alpha/hooks.py:27-28]()`.
*   `RESOLVE`: Returns without running subsequent hooks `[src/parlant/core/engines/alpha/hooks.py:30-31]()`.
*   `BAIL`: Interrupts the current happy-path execution (e.g., dropping a response or signaling preparation completion) `[src/parlant/core/engines/alpha/hooks.py:33-41]()`.

**Sources:** `[src/parlant/core/engines/alpha/hooks.py:26-47]()`, `[src/parlant/core/engines/alpha/hooks.py:51-110]()`

---

## Custom Planners

Planners allow you to customize the reasoning and execution flow of the `AlphaEngine`. A `Planner` creates a `Plan` for a specific `EngineContext` `[src/parlant/core/engines/alpha/planners.py:75-77]()`.

### Plan Lifecycle Methods

A `Plan` implementation can override several lifecycle methods:
*   `on_guidelines_matched`: Called after matching but before relational resolution `[src/parlant/core/engines/alpha/planners.py:43-49]()`.
*   `on_guidelines_resolved`: Called after relational resolution `[src/parlant/core/engines/alpha/planners.py:51-54]()`.
*   `on_tools_inferred`: Allows modifying inferred `ToolCall` objects before execution `[src/parlant/core/engines/alpha/planners.py:56-63]()`.
*   `on_tools_called`: Called after tool execution; can set `needs_additional_iteration` to `True` to trigger another engine cycle `[src/parlant/core/engines/alpha/planners.py:65-72]()`.

**Sources:** `[src/parlant/core/engines/alpha/planners.py:33-72]()`, `[src/parlant/core/engines/alpha/planners.py:115-182]()`

---

## Custom Guideline Matching

You can implement custom logic for determining if a guideline applies to the current context using the `CustomGuidelineMatchingStrategy`.

### Implementation Flow

1.  **Define a Matcher Function**: A callable that takes `GuidelineMatchingContext` and `Guideline`, returning a `GuidelineMatch` `[src/parlant/core/engines/alpha/guideline_matching/custom_guideline_matching_strategy.py:41-41]()`.
2.  **Strategy**: The `CustomGuidelineMatchingStrategy` filters guidelines and creates `CustomGuidelineMatchingBatch` objects for matching `[src/parlant/core/engines/alpha/guideline_matching/custom_guideline_matching_strategy.py:101-150]()`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GuidelineContent["Guideline.content:<br/>condition & action"]
    end

    subgraph "Code Entity Space"
        Matcher["Custom Matcher Function"]
        Batch["CustomGuidelineMatchingBatch"]
        Strategy["CustomGuidelineMatchingStrategy"]
        MatchResult["GuidelineMatch (score 0-10)"]
    end

    GuidelineContent --> Strategy
    Strategy --> Batch
    Batch --> Matcher
    Matcher --> MatchResult
```

**Sources:** `[src/parlant/core/engines/alpha/guideline_matching/custom_guideline_matching_strategy.py:36-150]()`

---

## Indexing Extension

The `Indexer` class provides a base for synchronizing Parlant's internal stores with external search or discovery systems.

### Indexer Workflow
The `Indexer.run()` method iterates through all core stores (`AgentStore`, `GuidelineStore`, `JourneyStore`, etc.) and builds an `IndexRequest` for every entity `[src/parlant/core/services/indexing/indexer.py:73-133]()`.

```mermaid
graph TD
    subgraph "Storage Entities"
        Agents["AgentStore"]
        Guidelines["GuidelineStore"]
        Journeys["JourneyStore"]
        Tools["ServiceRegistry"]
    end

    subgraph "Indexing Code"
        IndexerRun["Indexer.run()"]
        BuildReq["Indexer._build_request()"]
        IndexMethod["Indexer.index() (Abstract)"]
    end

    Agents --> IndexerRun
    Guidelines --> IndexerRun
    Tools --> IndexerRun
    IndexerRun --> BuildReq
    BuildReq --> IndexMethod
```

**Sources:** `[src/parlant/core/services/indexing/indexer.py:45-161]()`, `[tests/core/stable/services/indexing/test_indexer.py:42-72]()`

---

## Custom NLP Providers

Parlant supports multiple LLM providers through the `NLPService` interface. You can add support for new providers by implementing this interface and registering it.

### NLP Service Architecture

*   **SchematicGenerator**: Handles structured data generation (JSON schemas) `[src/parlant/core/nlp/service.py]`.
*   **Embedder**: Handles vector generation for glossary and journey matching `[src/parlant/core/nlp/service.py]`.

**Sources:** `[src/parlant/core/nlp/service.py]()`, `[src/parlant/bin/server.py:278-353]()`

---

## Custom Tool Services

Parlant supports SDK-based tools, OpenAPI, and MCP. To create a completely custom tool service type, implement the `ToolService` interface and register it via `ServiceRegistry.register_service()` `[src/parlant/core/services/tools/service_registry.py]()`.

### Tool Service Interface
*   `list_tools()`: Discovery of available capabilities.
*   `read_tool(name)`: Metadata and parameter definitions.
*   `call_tool(name, context, arguments)`: Execution logic.

**Sources:** `[src/parlant/core/services/tools/service_registry.py]()`, `[src/parlant/core/tools.py]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [src/parlant/api/app.py](src/parlant/api/app.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/bin/server.py](src/parlant/bin/server.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/application.py](src/parlant/core/application.py)
- [src/parlant/core/engines/alpha/canned_response_generator.py](src/parlant/core/engines/alpha/canned_response_generator.py)
- [src/parlant/core/engines/alpha/engine.py](src/parlant/core/engines/alpha/engine.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/engines/alpha/tool_event_generator.py](src/parlant/core/engines/alpha/tool_event_generator.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/services/tools/openapi.py](src/parlant/core/services/tools/openapi.py)
- [src/parlant/core/services/tools/plugins.py](src/parlant/core/services/tools/plugins.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [src/parlant/core/tools.py](src/parlant/core/tools.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature](tests/core/stable/engines/alpha/features/baseline/strict_canned_responses_capabilities.feature)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/core/stable/engines/alpha/test_tool_caller.py](tests/core/stable/engines/alpha/test_tool_caller.py)
- [tests/core/stable/services/tools/test_plugin_client.py](tests/core/stable/services/tools/test_plugin_client.py)
- [tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/fluid_canned_responses.feature)
- [tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature](tests/core/unstable/engines/alpha/features/baseline/strict_canned_responses.feature)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



This page provides technical definitions for domain-specific terminology and architectural concepts within the Parlant codebase. It serves as a reference for engineers to understand the underlying implementation and data flow of the framework.

## Core System Entities

### Agent
The primary behavioral unit in Parlant. An agent is defined by its `name`, `description`, and a collection of behavioral instructions (Guidelines and Journeys). In code, agents are managed via the `AgentStore` [src/parlant/core/agents.py:93-93]() and identified by an `AgentId`.
*   **Implementation**: Agents are persisted as documents in the `AgentDocumentStore` [src/parlant/core/agents.py:91-91]().
*   **Role**: Serves as the root container for session state, guidelines, and tool associations.

### Guideline
A declarative behavioral rule consisting of a `condition` (when to apply) and an `action` (what the agent should do).
*   **Implementation**: Represented by the `Guideline` class [src/parlant/core/guidelines.py:215-215]().
*   **Matching**: The `GuidelineMatcher` [src/parlant/core/engines/alpha/guideline_matching/guideline_matcher.py:88-88]() evaluates which guidelines are relevant to the current conversation turn.
*   **Transient Guidelines**: Short-lived rules returned by tools that apply only to the current response or session [src/parlant/core/sessions.py:167-173]().

### Journey
A structured Sequence of Operations (SOP) that guides the agent through a multi-turn process. Journeys use `triggers` to activate and `nodes` to represent specific states or steps [src/parlant/core/journeys.py:221-221]().
*   **JourneyGuidelineProjection**: A mechanism that transforms journey nodes and triggers into virtual guidelines so the engine can process them using the standard matching logic [src/parlant/core/journey_guideline_projection.py:145-145]().

### Session
A stateful interaction between a `Customer` and an `Agent`.
*   **Implementation**: Managed by the `SessionStore` [src/parlant/core/sessions.py:190-190]().
*   **Events**: Sessions are composed of an ordered sequence of `Event` objects [src/parlant/core/sessions.py:114-126]().
*   **Modes**: Sessions can be in `auto` (engine responds to events) or `manual` (engine waits for human intervention) mode [src/parlant/core/sessions.py:235-236]().

---

## Engine & Processing Jargon

### AlphaEngine
The default implementation of the `Engine` interface [src/parlant/core/engines/alpha/engine.py:142-142](). It orchestrates the "Turn Loop" which includes context loading, guideline matching, tool execution, and message generation.

### Relational Resolver
An algorithm that resolves conflicts and dependencies between matched guidelines based on five relationship types: `PRIORITY`, `DEPENDENCY`, `ENTAILMENT`, `REEVALUATION`, and `DISAMBIGUATION`.
*   **Implementation**: `RelationalResolver` [src/parlant/core/engines/alpha/relational_resolver.py:53-53]().
*   **Behavior**: It filters the initial set of "Matched" guidelines into a "Resolved" set that is logically consistent [src/parlant/core/engines/alpha/engine.py:53-53]().

### Tool Caller
The component responsible for inferring tool arguments from the conversation context, validating them, and executing the tool.
*   **Implementation**: `ToolCaller` [src/parlant/core/engines/alpha/tool_calling/tool_caller.py:54-54]().
*   **Batching**: Parlant can execute multiple tools in parallel using strategies like `OverlappingToolsBatch` [src/parlant/core/engines/alpha/tool_calling/overlapping_tools_batch.py:130-132]().

### Context Engineering
The process of dynamically narrowing down the vast set of agent rules (Guidelines/Journeys) and domain knowledge (Glossary/Variables) to the specific subset relevant to the current interaction turn.

---

## Technical Mapping: Natural Language to Code

The following diagrams illustrate how abstract conversational concepts map to specific classes and data structures within the Parlant engine.

### Entity Mapping Diagram
This diagram shows how a user-defined "Agent" and its "Rules" are transformed into engine-level inputs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRule["'When customer is angry, be extra polite'"]
        SOP["'1. Ask for Email, 2. Check Order'"]
    end

    subgraph "Code Entity Space"
        G["Guideline Class (guidelines.py)"]
        J["Journey Class (journeys.py)"]
        JGP["JourneyGuidelineProjection"]
        
        UserRule --> G
        SOP --> J
        J --> JGP
        
        G -->|"GuidelineContent"| GM["GuidelineMatcher"]
        JGP -->|"Virtual Guidelines"| GM
    end

    subgraph "Engine Space (AlphaEngine)"
        GM -->|"GuidelineMatch"| RR["RelationalResolver"]
        RR -->|"Resolved Guidelines"| MG["MessageGenerator"]
    end
```
**Sources**: [src/parlant/core/guidelines.py:215-220](), [src/parlant/core/journeys.py:221-227](), [src/parlant/core/journey_guideline_projection.py:145-145](), [src/parlant/core/engines/alpha/engine.py:142-161]().

### Request Flow Mapping
This diagram tracks a `customer_message` from the API layer through the engine components.

```mermaid
graph LR
    subgraph "API Layer (sessions.py)"
        Req["POST /sessions/{id}/events"]
        EventDTO["MessageEventData"]
    end

    subgraph "Application Layer (application.py)"
        App["Application.create_event()"]
    end

    subgraph "Engine Layer (AlphaEngine.py)"
        EC["EngineContext"]
        TC["ToolCaller"]
        MG["MessageGenerator"]
        
        Req --> EventDTO
        EventDTO --> App
        App -->|"trigger_background_processing"| EC
        EC --> TC
        TC --> MG
        MG -->|"emit_event"| EP["EventPublisher"]
    end
```
**Sources**: [src/parlant/api/sessions.py:40-56](), [src/parlant/core/application.py:60-60](), [src/parlant/core/engines/alpha/engine.py:190-200](), [src/parlant/core/engines/alpha/engine_context.py:40-45]().

---

## Infrastructure & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DTO** | Data Transfer Object. Used for API request/response serialization. | [src/parlant/api/common.py:27-27]() |
| **JSONFile DB** | A document database implementation that stores data in local JSON files. | [src/parlant/adapters/db/json_file.py:73-73]() |
| **Transient DB** | An in-memory database used for testing or short-lived data. | [src/parlant/adapters/db/transient.py:74-74]() |
| **NLP Service** | Abstraction for LLM providers (OpenAI, Anthropic, etc.) providing generation and embedding. | [src/parlant/core/nlp/service.py:235-235]() |
| **Schematic Generator** | A component that ensures LLM outputs adhere to a specific JSON schema. | [src/parlant/core/nlp/generation.py:163-167]() |
| **Container** | The Lagom Dependency Injection container used to manage service lifecycles. | [src/parlant/bin/server.py:26-26]() |
| **SSE** | Server-Sent Events. Used for streaming agent responses to the client. | [src/parlant/api/sessions.py:18-18]() |

**Sources**: [src/parlant/sdk.py:73-85](), [src/parlant/bin/server.py:26-40](), [src/parlant/core/nlp/service.py:230-236]().

---

## Glossary of Relationships

Parlant uses a specific relational algebra to determine guideline precedence:

1.  **PRIORITY**: One guideline explicitly overrides another.
2.  **DEPENDENCY**: A guideline only activates if its target (another guideline or tag) is also active.
3.  **ENTAILMENT**: If guideline A matches, guideline B is automatically considered matched.
4.  **REEVALUATION**: Used primarily with tools; indicates that a specific tool execution should trigger a re-run of the matching logic.
5.  **DISAMBIGUATION**: Logic used to choose between two highly similar guidelines that might otherwise conflict.

**Sources**: [src/parlant/core/relationships.py:172-179](), [src/parlant/core/engines/alpha/relational_resolver.py:53-53]().
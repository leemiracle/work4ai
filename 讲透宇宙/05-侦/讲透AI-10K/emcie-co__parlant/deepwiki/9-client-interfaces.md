<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 9 Client Interfaces · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 8 API Reference · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page LLM Configuration API · fetched 2026-11-12 -->

# LLM Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/llm_config.py
- backend/app/core/config.py

</details>



This document describes the LLM Configuration API in Arboris, which provides REST endpoints for users to manage their personal Large Language Model (LLM) settings. The API allows users to retrieve, update, and delete their LLM configuration, which controls how the backend interacts with LLM providers (such as OpenAI) on a per-user basis.

This page covers the API endpoints, request/response schemas, and the backend service flow for LLM configuration management.  
For information about global LLM and embedding configuration at the system level, see [Configuration Management](#4.1.1).  
For details on how LLMs are used in writing assistance, see [Writer API](#4.3.3).

---

## Purpose and Scope

- **Purpose:**  
  To document the REST API endpoints and backend logic for user-specific LLM configuration management in Arboris.

- **Scope:**  
  - API endpoints under `/api/llm-config`
  - Request and response schemas for LLM configuration
  - Service and dependency flow for LLM configuration
  - Relationship to other backend components

---

## High-Level Overview

The LLM Configuration API is implemented as a FastAPI router (`api/routers/llm_config.py`). It exposes endpoints for authenticated users to:

- Retrieve their current LLM configuration
- Create or update their LLM configuration
- Delete their LLM configuration

The API interacts with the `LLMConfigService` for business logic and uses dependency injection to access the current user and database session.

### Diagram: LLM Configuration API in Backend Router System

```mermaid
flowchart TD
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_llm_config_service)"| "LLMConfigService[services/llm_config_service.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_current_user)"| "UserInDB[schemas/user.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_session)"| "AsyncSession[db/session.py]"
    "LLMConfigService[services/llm_config_service.py]" -->|"DB access"| "AsyncSession[db/session.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Uses"| "LLMConfigCreate, LLMConfigRead[schemas/llm_config.py]"
```
Sources:  
[backend/app/api/routers/llm_config.py:1-55]()

---

## API Endpoints

The LLM Configuration API exposes the following endpoints under the `/api/llm-config` prefix. All endpoints require authentication.

| Method | Path                | Description                       | Request Body         | Response Model      | Status Codes      |
|--------|---------------------|-----------------------------------|----------------------|---------------------|-------------------|
| GET    | `/api/llm-config`   | Get current user's LLM config     | None                 | `LLMConfigRead`     | 200, 404          |
| PUT    | `/api/llm-config`   | Create or update LLM config       | `LLMConfigCreate`    | `LLMConfigRead`     | 200               |
| DELETE | `/api/llm-config`   | Delete current user's LLM config  | None                 | None                | 204, 404          |

### Endpoint Details

#### GET `/api/llm-config`

- Returns the current user's LLM configuration.
- If no configuration is set, returns 404.

#### PUT `/api/llm-config`

- Creates or updates the current user's LLM configuration.
- Accepts a payload matching the `LLMConfigCreate` schema.
- Returns the updated configuration.

#### DELETE `/api/llm-config`

- Deletes the current user's LLM configuration.
- Returns 204 No Content on success.
- Returns 404 if no configuration exists.

Sources:  
[backend/app/api/routers/llm_config.py:15-55]()

---

## Request and Response Schemas

The API uses the following Pydantic schemas for request and response validation:

- `LLMConfigCreate`: Used for creating or updating a configuration.
- `LLMConfigRead`: Used for reading a configuration.

These schemas are defined in `schemas/llm_config.py`.

| Schema           | Usage         | Description                                 |
|------------------|--------------|---------------------------------------------|
| LLMConfigCreate  | Request Body  | Fields required to create/update config     |
| LLMConfigRead    | Response      | Fields returned when reading config         |

Sources:  
[backend/app/api/routers/llm_config.py:8]()

---

## Dependency and Service Flow

The router uses FastAPI's dependency injection to obtain:

- The current authenticated user (`get_current_user`)
- The database session (`get_session`)
- The LLM configuration service (`LLMConfigService`)

The service layer (`LLMConfigService`) encapsulates all business logic for reading, upserting, and deleting user LLM configurations.

### Diagram: Dependency Injection and Service Flow

```mermaid
sequenceDiagram
    participant "Client"
    participant "APIRouter[api/routers/llm_config.py]"
    participant "LLMConfigService[services/llm_config_service.py]"
    participant "AsyncSession[db/session.py]"
    participant "UserInDB[schemas/user.py]"

    "Client"->>"APIRouter[api/routers/llm_config.py]": "GET/PUT/DELETE /api/llm-config"
    "APIRouter[api/routers/llm_config.py]"->>"UserInDB[schemas/user.py]": "Depends(get_current_user)"
    "APIRouter[api/routers/llm_config.py]"->>"AsyncSession[db/session.py]": "Depends(get_session)"
    "APIRouter[api/routers/llm_config.py]"->>"LLMConfigService[services/llm_config_service.py]": "get_llm_config_service(session)"
    "LLMConfigService[services/llm_config_service.py]"->>"AsyncSession[db/session.py]": "DB operations"
    "APIRouter[api/routers/llm_config.py]"-->>"Client": "Response (LLMConfigRead or status)"
```
Sources:  
[backend/app/api/routers/llm_config.py:18-55]()

---

## Error Handling

- If a user tries to read or delete a configuration that does not exist, the API returns a 404 error with a descriptive message.
- All endpoints require authentication; unauthenticated requests will be rejected by the dependency system.

Sources:  
[backend/app/api/routers/llm_config.py:27-31, 50-53]()

---

## Relationship to System Configuration

User-specific LLM configuration managed by this API is distinct from the global LLM and embedding settings defined in the system configuration (`core/config.py`, `Settings` class).  
- System-wide defaults (such as `OPENAI_API_KEY`, `OPENAI_MODEL_NAME`) are set via environment variables and loaded at startup.
- User-level overrides are managed via the LLM Configuration API.

For more on system configuration, see [Configuration Management](#4.1.1).

Sources:  
[backend/app/core/config.py:10-150]()

---

## Summary Table: Key Code Entities

| Entity                        | File Path                                 | Role                                      |
|-------------------------------|-------------------------------------------|-------------------------------------------|
| `APIRouter`                   | `api/routers/llm_config.py`               | Defines the LLM config API endpoints      |
| `LLMConfigService`            | `services/llm_config_service.py`          | Business logic for LLM config             |
| `LLMConfigCreate`, `LLMConfigRead` | `schemas/llm_config.py`                | Request/response schemas                  |
| `get_current_user`            | `core/dependencies.py`                    | Authenticated user dependency             |
| `get_session`                 | `db/session.py`                           | Database session dependency               |
| `Settings`                    | `core/config.py`                          | System-wide configuration                 |

Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---

## System Context Diagram: LLM Configuration API in the Arboris Backend

```mermaid
flowchart LR
    "User[Authenticated User]" -->|"HTTP (JWT)"| "APIRouter[api/routers/llm_config.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_llm_config_service)"| "LLMConfigService[services/llm_config_service.py]"
    "LLMConfigService[services/llm_config_service.py]" -->|"DB access"| "AsyncSession[db/session.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Depends(get_current_user)"| "UserInDB[schemas/user.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"Uses"| "LLMConfigCreate, LLMConfigRead[schemas/llm_config.py]"
    "APIRouter[api/routers/llm_config.py]" -->|"System config fallback"| "Settings[core/config.py]"
```
Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---

## Conclusion

The LLM Configuration API provides a user-facing interface for managing LLM settings in Arboris. It is implemented as a FastAPI router with clear separation of concerns, leveraging dependency injection and a service layer for maintainability. This API enables per-user customization of LLM provider settings, supporting flexible and secure AI-assisted writing workflows.

Sources:  
[backend/app/api/routers/llm_config.py:1-55](), [backend/app/core/config.py:10-150]()

---


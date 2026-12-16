<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Updates API · fetched 2026-11-12 -->

# Updates API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/updates.py

</details>



## Purpose and Scope

This document describes the Updates API subsystem in Arboris. The Updates API provides endpoints for retrieving system update logs and announcements, allowing clients (such as the frontend) to display recent changes or news to users. This documentation covers the API router, endpoint, service integration, and data flow for update logs.

For information about other API routers, such as authentication, novel management, or administrative endpoints, see:
- [Authentication API](#4.3.1)
- [Admin API](#4.3.4)

---

## Overview

The Updates API is implemented as a FastAPI router located at `backend/app/api/routers/updates.py`. It exposes a REST endpoint for fetching the latest update logs. The endpoint interacts with the `UpdateLogService` service class, which handles database access and business logic for update logs.

---

## System Context

The Updates API is part of the backend API router cluster. It is responsible for serving update log data to the frontend or other clients. The following diagram shows how the Updates API fits into the backend router system and how it interacts with other components.

#### Diagram: Updates API in Backend Router System

```mermaid
graph TD
    MainApp["main.py (FastAPI app)"]
    Routers["api/routers/"]
    UpdatesRouter["updates.py (APIRouter)"]
    UpdateLogService["UpdateLogService"]
    DBSession["get_session (db/session.py)"]
    UpdateLogModel["UpdateLog (models)"]
    UpdateLogSchema["UpdateLogRead (schemas/admin.py)"]

    MainApp --> Routers
    Routers --> UpdatesRouter
    UpdatesRouter --> UpdateLogService
    UpdatesRouter --> DBSession
    UpdateLogService --> UpdateLogModel
    UpdatesRouter --> UpdateLogSchema
```
Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## API Endpoint

The Updates API exposes a single endpoint for retrieving the latest update logs:

| Method | Path              | Description                        | Response Model           |
|--------|-------------------|------------------------------------|-------------------------|
| GET    | `/api/updates/latest` | Returns the latest update logs (limit 5) | `List[UpdateLogRead]`   |

- The endpoint is defined using FastAPI's `@router.get` decorator.
- The response model is a list of `UpdateLogRead` schema objects.
- The endpoint uses dependency injection to obtain an instance of `UpdateLogService`, which is responsible for fetching update logs from the database.

#### Diagram: Endpoint and Dependency Flow

```mermaid
flowchart TD
    Client["Client (Frontend or API Consumer)"]
    Endpoint["GET /api/updates/latest"]
    DependsService["Depends(get_update_log_service)"]
    UpdateLogService["UpdateLogService"]
    DBSession["AsyncSession (get_session)"]
    DB["Database"]

    Client --> Endpoint
    Endpoint --> DependsService
    DependsService --> UpdateLogService
    UpdateLogService --> DBSession
    DBSession --> DB
```
Sources:  
- [backend/app/api/routers/updates.py:10-23]()

---

## Code Entities and Data Flow

### Router Definition

- The router is defined as `APIRouter(prefix="/api/updates", tags=["Updates"])`.
- The endpoint `/latest` is registered with the router.

### Dependency Injection

- `get_update_log_service` is a dependency that provides an instance of `UpdateLogService` using an async database session.

### Endpoint Logic

- The endpoint `read_latest_updates` calls `UpdateLogService.list_logs(limit=5)` to fetch the latest 5 update logs.
- The results are validated and serialized using the `UpdateLogRead` schema.

#### Table: Key Code Entities

| Entity                        | Type         | Location                                 | Role                                      |
|-------------------------------|--------------|------------------------------------------|-------------------------------------------|
| `router`                      | APIRouter    | `api/routers/updates.py`                 | Defines the Updates API endpoints         |
| `get_update_log_service`      | function     | `api/routers/updates.py`                 | Provides `UpdateLogService` via DI        |
| `read_latest_updates`         | endpoint     | `api/routers/updates.py`                 | Handles GET `/latest` requests            |
| `UpdateLogService`            | class        | `services/update_log_service.py`         | Business logic for update logs            |
| `UpdateLogRead`               | Pydantic model | `schemas/admin.py`                      | Response schema for update logs           |
| `get_session`                 | function     | `db/session.py`                          | Provides async DB session                 |

Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## Natural Language to Code Entity Mapping

The following diagram maps the natural language concept of "fetching recent update logs" to the specific code entities involved in the process.

#### Diagram: "Fetch Recent Update Logs" - Natural Language to Code Mapping

```mermaid
graph LR
    "UserRequest[\"User requests latest updates\"]" --> "GETLatest[\"GET /api/updates/latest\"]"
    "GETLatest" --> "read_latest_updates[\"read_latest_updates (function)\"]"
    "read_latest_updates" --> "get_update_log_service[\"get_update_log_service (function)\"]"
    "get_update_log_service" --> "UpdateLogService[\"UpdateLogService (class)\"]"
    "UpdateLogService" --> "list_logs[\"list_logs (method)\"]"
    "list_logs" --> "DBSession[\"AsyncSession\"]"
    "DBSession" --> "UpdateLogModel[\"UpdateLog (DB Model)\"]"
    "read_latest_updates" --> "UpdateLogRead[\"UpdateLogRead (schema)\"]"
```
Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---

## Example Response Schema

The endpoint returns a list of `UpdateLogRead` objects. Each object typically contains fields such as:

| Field         | Type     | Description                |
|---------------|----------|----------------------------|
| `id`          | int      | Unique identifier          |
| `title`       | str      | Title of the update        |
| `content`     | str      | Content/description        |
| `created_at`  | datetime | Timestamp of the update    |

*Note: The exact schema is defined in `schemas/admin.py` as `UpdateLogRead`.*

Sources:  
- [backend/app/api/routers/updates.py:7]()
- [backend/app/api/routers/updates.py:17-22]()

---

## Summary

- The Updates API provides a single endpoint for retrieving the latest update logs.
- It uses FastAPI's dependency injection to manage service and database access.
- The endpoint is designed for frontend consumption to display recent system changes or announcements.
- All business logic is delegated to the `UpdateLogService`, ensuring separation of concerns.

Sources:  
- [backend/app/api/routers/updates.py:1-23]()

---


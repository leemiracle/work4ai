<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Admin API · fetched 2026-11-12 -->

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/admin.py
- backend/app/core/dependencies.py

</details>



This document describes the Admin API subsystem of Arboris, focusing on its purpose, endpoints, access control, and the main code entities that implement its functionality. The Admin API provides administrative capabilities for user management, system configuration, prompt management, statistics, and update logs. It is intended for use by users with administrator privileges.

For documentation on other API routers, such as user authentication or novel management, see [Authentication API](#4.3.1), [Novel Management API](#4.3.2), and [Writer API](#4.3.3).

---

## Purpose and Scope

The Admin API exposes REST endpoints under the `/api/admin` prefix. Its main responsibilities are:

- Managing users and their data
- Accessing and modifying system-wide configuration
- Managing prompts used for AI writing
- Viewing and editing update logs and announcements
- Retrieving system statistics
- Enforcing administrative access control

This document covers the API endpoints, their request/response schemas, and the main service and dependency patterns used in the implementation.

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()

---

## High-Level Structure

The Admin API is implemented as a FastAPI `APIRouter` in `backend/app/api/routers/admin.py`. It uses dependency injection to enforce admin-only access and delegates business logic to service classes.

### Diagram: Admin API Router and Service Layer

```mermaid
flowchart TD
    "APIRouter[/api/admin]" --> "Depends(get_current_admin)"
    "APIRouter[/api/admin]" --> "UserService"
    "APIRouter[/api/admin]" --> "NovelService"
    "APIRouter[/api/admin]" --> "PromptService"
    "APIRouter[/api/admin]" --> "ConfigService"
    "APIRouter[/api/admin]" --> "AdminSettingService"
    "APIRouter[/api/admin]" --> "UpdateLogService"
    "APIRouter[/api/admin]" --> "AuthService"
    "Depends(get_current_admin)" --> "get_current_user"
    "get_current_user" --> "UserRepository"
    "UserService" --> "db/session.py"
    "NovelService" --> "db/session.py"
    "PromptService" --> "db/session.py"
    "ConfigService" --> "db/session.py"
    "AdminSettingService" --> "db/session.py"
    "UpdateLogService" --> "db/session.py"
    "AuthService" --> "db/session.py"
```

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()  
[backend/app/core/dependencies.py:1-34]()

---

## Access Control

All Admin API endpoints require the caller to be an authenticated administrator. This is enforced by the `get_current_admin` dependency, which checks the user's `is_admin` flag.

- Dependency: `get_current_admin` ([backend/app/core/dependencies.py:30-34]())
- If the user is not an admin, a 403 Forbidden error is returned.

**Sources:**  
[backend/app/core/dependencies.py:30-34]()  
[backend/app/api/routers/admin.py:71,84,94,105,116,127,136,147,158,173,187,199,210,225,236,250,261,271,282,297,310,324,337]()

---

## Endpoint Overview

The following table summarizes the main endpoints provided by the Admin API.

| HTTP Method | Path                                         | Purpose                                 | Response Model           |
|-------------|----------------------------------------------|-----------------------------------------|-------------------------|
| GET         | /api/admin/stats                             | Get system statistics                   | `Statistics`            |
| GET         | /api/admin/users                             | List all users                          | `List[User]`            |
| GET         | /api/admin/novel-projects                    | List all novel projects                 | `List[AdminNovelSummary]`|
| GET         | /api/admin/novel-projects/{project_id}       | Get details of a novel project          | `NovelProject`          |
| GET         | /api/admin/novel-projects/{project_id}/sections/{section} | Get section data for a project | `NovelSectionResponse`   |
| GET         | /api/admin/novel-projects/{project_id}/chapters/{chapter_number} | Get chapter details | `Chapter`                |
| GET         | /api/admin/prompts                           | List all prompts                        | `List[PromptRead]`      |
| POST        | /api/admin/prompts                           | Create a new prompt                     | `PromptRead`            |
| GET         | /api/admin/prompts/{prompt_id}               | Get a prompt by ID                      | `PromptRead`            |
| PATCH       | /api/admin/prompts/{prompt_id}               | Update a prompt                         | `PromptRead`            |
| DELETE      | /api/admin/prompts/{prompt_id}               | Delete a prompt                         | None                    |
| GET         | /api/admin/update-logs                       | List update logs                        | `List[UpdateLogRead]`   |
| POST        | /api/admin/update-logs                       | Create an update log                    | `UpdateLogRead`         |
| DELETE      | /api/admin/update-logs/{log_id}              | Delete an update log                    | None                    |
| PATCH       | /api/admin/update-logs/{log_id}              | Update an update log                    | `UpdateLogRead`         |
| GET         | /api/admin/settings/daily-request-limit      | Get daily request limit                 | `DailyRequestLimit`     |
| PUT         | /api/admin/settings/daily-request-limit      | Set daily request limit                 | `DailyRequestLimit`     |
| GET         | /api/admin/system-configs                    | List system configs                     | `List[SystemConfigRead]`|
| GET         | /api/admin/system-configs/{key}              | Get a system config by key              | `SystemConfigRead`      |
| PUT         | /api/admin/system-configs/{key}              | Upsert a system config                  | `SystemConfigRead`      |
| PATCH       | /api/admin/system-configs/{key}              | Patch a system config                   | `SystemConfigRead`      |
| DELETE      | /api/admin/system-configs/{key}              | Delete a system config                  | None                    |
| POST        | /api/admin/password                          | Change admin password                   | None                    |

**Sources:**  
[backend/app/api/routers/admin.py:68-341]()

---

## Endpoint Details

### System Statistics

- **GET `/api/admin/stats`**  
  Returns the total number of novel projects, users, and API requests.
  - Response: `Statistics` schema

**Sources:**  
[backend/app/api/routers/admin.py:68-79]()

---

### User Management

- **GET `/api/admin/users`**  
  Returns a list of all users.
  - Response: `List[User]` schema

**Sources:**  
[backend/app/api/routers/admin.py:81-89]()

---

### Novel Project Management

- **GET `/api/admin/novel-projects`**  
  List all novel projects (summary view).
- **GET `/api/admin/novel-projects/{project_id}`**  
  Get details of a specific novel project.
- **GET `/api/admin/novel-projects/{project_id}/sections/{section}`**  
  Get data for a specific section of a novel project.
- **GET `/api/admin/novel-projects/{project_id}/chapters/{chapter_number}`**  
  Get details for a specific chapter.

**Sources:**  
[backend/app/api/routers/admin.py:91-131]()

---

### Prompt Management

- **GET `/api/admin/prompts`**  
  List all prompts.
- **POST `/api/admin/prompts`**  
  Create a new prompt.
- **GET `/api/admin/prompts/{prompt_id}`**  
  Get a prompt by ID.
- **PATCH `/api/admin/prompts/{prompt_id}`**  
  Update a prompt.
- **DELETE `/api/admin/prompts/{prompt_id}`**  
  Delete a prompt.

**Sources:**  
[backend/app/api/routers/admin.py:133-194]()

---

### Update Log Management

- **GET `/api/admin/update-logs`**  
  List all update logs.
- **POST `/api/admin/update-logs`**  
  Create a new update log.
- **DELETE `/api/admin/update-logs/{log_id}`**  
  Delete an update log.
- **PATCH `/api/admin/update-logs/{log_id}`**  
  Update an update log.

**Sources:**  
[backend/app/api/routers/admin.py:196-245]()

---

### System Settings and Configuration

- **GET `/api/admin/settings/daily-request-limit`**  
  Get the current daily API request limit.
- **PUT `/api/admin/settings/daily-request-limit`**  
  Set the daily API request limit.

- **GET `/api/admin/system-configs`**  
  List all system configuration entries.
- **GET `/api/admin/system-configs/{key}`**  
  Get a specific system configuration by key.
- **PUT `/api/admin/system-configs/{key}`**  
  Upsert (create or update) a system configuration.
- **PATCH `/api/admin/system-configs/{key}`**  
  Partially update a system configuration.
- **DELETE `/api/admin/system-configs/{key}`**  
  Delete a system configuration.

**Sources:**  
[backend/app/api/routers/admin.py:247-331]()

---

### Admin Password Management

- **POST `/api/admin/password`**  
  Change the password for the current admin user.

**Sources:**  
[backend/app/api/routers/admin.py:333-341]()

---

## Code Entity Mapping

The following diagram maps natural language admin operations to the main code entities (functions, classes, and files) that implement them.

### Diagram: Admin API Operations to Code Entities

```mermaid
graph TD
    "AdminAPI[Admin API Operation]" --> "read_statistics"
    "AdminAPI" --> "list_users"
    "AdminAPI" --> "list_novel_projects"
    "AdminAPI" --> "get_novel_project"
    "AdminAPI" --> "list_prompts"
    "AdminAPI" --> "create_prompt"
    "AdminAPI" --> "get_prompt"
    "AdminAPI" --> "update_prompt"
    "AdminAPI" --> "delete_prompt"
    "AdminAPI" --> "list_update_logs"
    "AdminAPI" --> "create_update_log"
    "AdminAPI" --> "delete_update_log"
    "AdminAPI" --> "update_update_log"
    "AdminAPI" --> "get_daily_limit"
    "AdminAPI" --> "update_daily_limit"
    "AdminAPI" --> "list_system_configs"
    "AdminAPI" --> "get_system_config"
    "AdminAPI" --> "upsert_system_config"
    "AdminAPI" --> "patch_system_config"
    "AdminAPI" --> "delete_system_config"
    "AdminAPI" --> "change_password"

    "read_statistics" -->|"backend/app/api/routers/admin.py:68-79"| "Statistics"
    "list_users" -->|"backend/app/api/routers/admin.py:81-89"| "UserService"
    "list_novel_projects" -->|"backend/app/api/routers/admin.py:91-99"| "NovelService"
    "get_novel_project" -->|"backend/app/api/routers/admin.py:101-109"| "NovelService"
    "list_prompts" -->|"backend/app/api/routers/admin.py:133-141"| "PromptService"
    "create_prompt" -->|"backend/app/api/routers/admin.py:143-151"| "PromptService"
    "get_prompt" -->|"backend/app/api/routers/admin.py:154-166"| "PromptService"
    "update_prompt" -->|"backend/app/api/routers/admin.py:168-181"| "PromptService"
    "delete_prompt" -->|"backend/app/api/routers/admin.py:183-194"| "PromptService"
    "list_update_logs" -->|"backend/app/api/routers/admin.py:196-204"| "UpdateLogService"
    "create_update_log" -->|"backend/app/api/routers/admin.py:206-219"| "UpdateLogService"
    "delete_update_log" -->|"backend/app/api/routers/admin.py:221-229"| "UpdateLogService"
    "update_update_log" -->|"backend/app/api/routers/admin.py:231-245"| "UpdateLogService"
    "get_daily_limit" -->|"backend/app/api/routers/admin.py:247-254"| "AdminSettingService"
    "update_daily_limit" -->|"backend/app/api/routers/admin.py:257-265"| "AdminSettingService"
    "list_system_configs" -->|"backend/app/api/routers/admin.py:268-275"| "ConfigService"
    "get_system_config" -->|"backend/app/api/routers/admin.py:278-289"| "ConfigService"
    "upsert_system_config" -->|"backend/app/api/routers/admin.py:292-303"| "ConfigService"
    "patch_system_config" -->|"backend/app/api/routers/admin.py:305-317"| "ConfigService"
    "delete_system_config" -->|"backend/app/api/routers/admin.py:320-330"| "ConfigService"
    "change_password" -->|"backend/app/api/routers/admin.py:333-341"| "AuthService"
```

**Sources:**  
[backend/app/api/routers/admin.py:68-341]()

---

## Dependency Injection and Access Enforcement

All endpoints use FastAPI's dependency injection to:

- Obtain a database session (`get_session`)
- Retrieve the current admin user (`get_current_admin`)
- Instantiate the appropriate service class (e.g., `UserService`, `PromptService`)

This pattern ensures that only authenticated admins can access these endpoints and that all business logic is encapsulated in service classes.

### Diagram: Dependency Flow for Admin Endpoints

```mermaid
flowchart TD
    "AdminEndpoint" --> "Depends(get_current_admin)"
    "AdminEndpoint" --> "Depends(get_session)"
    "Depends(get_current_admin)" --> "get_current_user"
    "get_current_user" --> "decode_access_token"
    "get_current_user" --> "UserRepository"
    "Depends(get_session)" --> "AsyncSession"
    "AdminEndpoint" --> "ServiceClass"
    "ServiceClass" --> "AsyncSession"
```

**Sources:**  
[backend/app/api/routers/admin.py:40-66]()  
[backend/app/core/dependencies.py:1-34]()

---

## Error Handling

- If a resource is not found (e.g., prompt, config), a 404 error is returned.
- If the user is not an admin, a 403 error is returned.
- All errors use FastAPI's `HTTPException`.

**Sources:**  
[backend/app/api/routers/admin.py:161-163,177-178,191-192,285-287,314-315,328-329]()  
[backend/app/core/dependencies.py:31-32]()

---

## Summary

The Admin API provides a comprehensive set of endpoints for system administration, all protected by strict access control. Its design leverages FastAPI's dependency injection and service layer patterns to ensure maintainability and security. All business logic is delegated to service classes, and all endpoints are documented with clear request and response schemas.

For further details on related systems, see:
- [Authentication API](#4.3.1)
- [Novel Management API](#4.3.2)
- [LLM Configuration API](#4.3.5)
- [Updates API](#4.3.6)

**Sources:**  
[backend/app/api/routers/admin.py:1-341]()  
[backend/app/core/dependencies.py:1-34]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Novel Management API · fetched 2026-11-12 -->

# Novel Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/novels.py
- backend/app/api/routers/writer.py

</details>



## Purpose and Scope

This document describes the REST API endpoints and backend logic for managing novel projects in Arboris. It covers the creation, retrieval, updating, and deletion of novel projects, as well as concept development and blueprint generation workflows. The focus is on the `/api/novels` API router and its associated service layer.

For endpoints related to chapter writing, version selection, and outline management, see [Writer API](#4.3.3). For user authentication endpoints, see [Authentication API](#4.3.1).

---

## System Overview

The Novel Management API is implemented as a FastAPI router in `backend/app/api/routers/novels.py`. It provides endpoints for:

- Creating and listing novel projects
- Retrieving and deleting projects
- Managing concept conversations with an LLM
- Generating, saving, and patching novel blueprints

The API is protected by authentication and operates on a per-user basis.

### Diagram: "Novel Management API" in Backend Context

```mermaid
flowchart TD
    subgraph "FastAPI App"
        A["main.py"]
        B["api/routers/novels.py (APIRouter)"]
        C["services/novel_service.py (NovelService)"]
        D["services/llm_service.py (LLMService)"]
        E["services/prompt_service.py (PromptService)"]
        F["schemas/novel.py"]
        G["db/session.py (get_session)"]
        H["core/dependencies.py (get_current_user)"]
    end
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    C --> G
    D --> G
    E --> G
```
Sources:  
- [backend/app/api/routers/novels.py:1-302]()
- [backend/app/services/novel_service.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/schemas/novel.py]()
- [backend/app/db/session.py]()
- [backend/app/core/dependencies.py]()

---

## API Endpoints

The following table summarizes the main endpoints provided by the Novel Management API:

| HTTP Method | Path                                         | Description                                      | Response Model                |
|-------------|----------------------------------------------|--------------------------------------------------|-------------------------------|
| POST        | `/api/novels`                               | Create a new novel project                       | `NovelProjectSchema`          |
| GET         | `/api/novels`                               | List all novel projects for the user             | `List[NovelProjectSummary]`   |
| GET         | `/api/novels/{project_id}`                  | Get details of a specific novel project          | `NovelProjectSchema`          |
| DELETE      | `/api/novels`                               | Delete one or more novel projects                | Status message                |
| GET         | `/api/novels/{project_id}/sections/{section}` | Get a specific section of a novel project        | `NovelSectionResponse`        |
| GET         | `/api/novels/{project_id}/chapters/{chapter_number}` | Get a specific chapter of a novel project | `ChapterSchema`               |
| POST        | `/api/novels/{project_id}/concept/converse` | Converse with the concept designer (LLM)         | `ConverseResponse`            |
| POST        | `/api/novels/{project_id}/blueprint/generate` | Generate a novel blueprint from conversation     | `BlueprintGenerationResponse` |
| POST        | `/api/novels/{project_id}/blueprint/save`   | Save or overwrite a novel blueprint              | `NovelProjectSchema`          |
| PATCH       | `/api/novels/{project_id}/blueprint`        | Patch (partially update) a novel blueprint       | `NovelProjectSchema`          |

Sources:  
- [backend/app/api/routers/novels.py:30-302]()

---

## Endpoint Details

### 1. Create a Novel Project

- **Route:** `POST /api/novels`
- **Description:** Create a new novel project for the authenticated user.
- **Request Body:** `title` (str), `initial_prompt` (str)
- **Response:** Full project schema

**Key Logic:**
- Uses `NovelService.create_project` to create a new project.
- Returns the serialized project schema.

Sources:  
- [backend/app/api/routers/novels.py:56-68]()

---

### 2. List User's Novel Projects

- **Route:** `GET /api/novels`
- **Description:** List all novel projects for the current user.
- **Response:** List of project summaries

**Key Logic:**
- Uses `NovelService.list_projects_for_user`.

Sources:  
- [backend/app/api/routers/novels.py:70-80]()

---

### 3. Retrieve a Novel Project

- **Route:** `GET /api/novels/{project_id}`
- **Description:** Get the full details of a specific novel project.
- **Response:** Full project schema

**Key Logic:**
- Uses `NovelService.get_project_schema`.

Sources:  
- [backend/app/api/routers/novels.py:82-91]()

---

### 4. Delete Novel Projects

- **Route:** `DELETE /api/novels`
- **Description:** Delete one or more novel projects by ID.
- **Request Body:** `project_ids` (list of str)
- **Response:** Status message

**Key Logic:**
- Uses `NovelService.delete_projects`.

Sources:  
- [backend/app/api/routers/novels.py:117-127]()

---

### 5. Get Novel Section

- **Route:** `GET /api/novels/{project_id}/sections/{section}`
- **Description:** Retrieve a specific section (e.g., world, characters) of a novel project.
- **Response:** Section data

**Key Logic:**
- Uses `NovelService.get_section_data`.

Sources:  
- [backend/app/api/routers/novels.py:93-103]()

---

### 6. Get Chapter

- **Route:** `GET /api/novels/{project_id}/chapters/{chapter_number}`
- **Description:** Retrieve a specific chapter of a novel project.
- **Response:** Chapter schema

**Key Logic:**
- Uses `NovelService.get_chapter_schema`.

Sources:  
- [backend/app/api/routers/novels.py:105-115]()

---

### 7. Concept Conversation (LLM-Assisted)

- **Route:** `POST /api/novels/{project_id}/concept/converse`
- **Description:** Converse with the concept designer (LLM) to develop the novel's concept and prepare for blueprint generation.
- **Request Body:** `ConverseRequest`
- **Response:** `ConverseResponse` (includes AI message, UI control, conversation state, completion flag)

**Key Logic:**
- Loads prompt via `PromptService.get_prompt("concept")`
- Calls `LLMService.get_llm_response` with conversation history
- Appends conversation records to the project

Sources:  
- [backend/app/api/routers/novels.py:129-191]()

---

### 8. Generate Blueprint

- **Route:** `POST /api/novels/{project_id}/blueprint/generate`
- **Description:** Generate a novel blueprint from the completed concept conversation.
- **Response:** `BlueprintGenerationResponse` (includes blueprint and AI message)

**Key Logic:**
- Formats conversation history for LLM input
- Loads prompt via `PromptService.get_prompt("screenwriting")`
- Calls `LLMService.get_llm_response`
- Saves the generated blueprint to the project

Sources:  
- [backend/app/api/routers/novels.py:193-262]()

---

### 9. Save Blueprint

- **Route:** `POST /api/novels/{project_id}/blueprint/save`
- **Description:** Save or overwrite the blueprint for a project (manual or external edits).
- **Request Body:** `Blueprint`
- **Response:** Updated project schema

**Key Logic:**
- Uses `NovelService.replace_blueprint` to save the blueprint.

Sources:  
- [backend/app/api/routers/novels.py:264-285]()

---

### 10. Patch Blueprint

- **Route:** `PATCH /api/novels/{project_id}/blueprint`
- **Description:** Partially update blueprint fields (e.g., tweak world or character details).
- **Request Body:** `BlueprintPatch`
- **Response:** Updated project schema

**Key Logic:**
- Uses `NovelService.patch_blueprint` for partial updates.

Sources:  
- [backend/app/api/routers/novels.py:287-302]()

---

## Data Flow: From User Request to Database

### Diagram: "Novel Project Lifecycle" (API, Service, and Data Flow)

```mermaid
sequenceDiagram
    participant "User"
    participant "Frontend"
    participant "APIRouter:/api/novels"
    participant "NovelService"
    participant "AsyncSession"
    participant "Database"

    "User"->>"Frontend": "Create Project" (title, prompt)
    "Frontend"->>"APIRouter:/api/novels": POST /api/novels
    "APIRouter:/api/novels"->>"NovelService": create_project(user_id, title, prompt)
    "NovelService"->>"AsyncSession": DB insert (NovelProject)
    "AsyncSession"->>"Database": SQL INSERT
    "Database"-->>"AsyncSession": Result
    "AsyncSession"-->>"NovelService": Commit
    "NovelService"-->>"APIRouter:/api/novels": Project object
    "APIRouter:/api/novels"-->>"Frontend": Project schema
    "Frontend"-->>"User": Project info
```
Sources:  
- [backend/app/api/routers/novels.py:56-68]()
- [backend/app/services/novel_service.py]()

---

## Bridging Natural Language and Code Entities

### Diagram: "Concept Conversation and Blueprint Generation" (LLM Integration)

```mermaid
flowchart TD
    subgraph "API Layer"
        A["POST /api/novels/{project_id}/concept/converse"]
        B["POST /api/novels/{project_id}/blueprint/generate"]
    end
    subgraph "Service Layer"
        C["NovelService"]
        D["PromptService"]
        E["LLMService"]
    end
    subgraph "Utility Layer"
        F["remove_think_tags"]
        G["unwrap_markdown_json"]
    end
    subgraph "Schema Layer"
        H["ConverseRequest"]
        I["ConverseResponse"]
        J["Blueprint"]
        K["BlueprintGenerationResponse"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    E --> F
    E --> G
    A --> H
    A --> I
    B --> J
    B --> K
```
Sources:  
- [backend/app/api/routers/novels.py:129-191]()
- [backend/app/api/routers/novels.py:193-262]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/utils/json_utils.py]()

---

## Error Handling

- All endpoints use FastAPI's `HTTPException` for error signaling.
- Common error cases include missing prompts, invalid JSON from LLM, missing or unauthorized projects, and malformed requests.
- Errors are logged using the standard Python `logging` module.

Sources:  
- [backend/app/api/routers/novels.py:50-54, 172-180, 208-232, 247-248, 282]()

---

## Related Systems

- For chapter writing, versioning, and outline management, see [Writer API](#4.3.3).
- For authentication and user management, see [Authentication API](#4.3.1).
- For administrative endpoints, see [Admin API](#4.3.4).

---

## Summary

The Novel Management API provides a structured set of endpoints for managing the lifecycle of novel projects, from initial creation and concept development to blueprint generation and project deletion. It integrates with LLMs for AI-assisted concept and blueprint workflows, and is designed for extensibility and robust error handling.

Sources:  
- [backend/app/api/routers/novels.py:1-302]()

---


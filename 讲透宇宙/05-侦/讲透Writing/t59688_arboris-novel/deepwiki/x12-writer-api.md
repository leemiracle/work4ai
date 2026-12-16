<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Writer API · fetched 2026-11-12 -->

# Writer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/novels.py
- backend/app/api/routers/writer.py

</details>



## Purpose and Scope

This document describes the **Writer API** subsystem of Arboris, which provides REST endpoints for AI-assisted novel writing operations. The Writer API covers chapter generation, version selection, evaluation, outline management, editing, and deletion of chapters within a novel project. It is implemented as a FastAPI router and is responsible for orchestrating interactions between the user, the LLM service, the vector store, and the database.

- For endpoints related to novel project creation, concept design, and blueprint management, see [Novel Management API](#4.3.2).
- For authentication and user management endpoints, see [Authentication API](#4.3.1).

---

## System Overview

The Writer API is implemented in `backend/app/api/routers/writer.py` as a FastAPI `APIRouter` with the prefix `/api/writer`. It exposes endpoints for chapter-level operations, including:

- Generating new chapter drafts using LLMs and retrieval-augmented generation (RAG)
- Selecting a preferred version among generated drafts
- Evaluating chapter drafts via LLM
- Generating and updating chapter outlines
- Editing and deleting chapters

The API interacts with several service classes, including `NovelService`, `LLMService`, `PromptService`, `VectorStoreService`, and `ChapterIngestionService`.

**Key Data Flow:**
- User requests are authenticated and authorized.
- The API coordinates with the database (via SQLAlchemy ORM) and external LLM/vector store services.
- Results are returned as structured schemas defined in `backend/app/schemas/novel.py`.

---

### Diagram: Writer API High-Level Data Flow

```mermaid
flowchart TD
    "User" -->|"HTTP POST/GET"| "APIRouter:/api/writer"
    "APIRouter:/api/writer" -->|"Depends(get_current_user)"| "UserInDB"
    "APIRouter:/api/writer" -->|"Depends(get_session)"| "AsyncSession"
    "APIRouter:/api/writer" -->|"NovelService, LLMService, PromptService, VectorStoreService"| "Service Layer"
    "Service Layer" -->|"SQLAlchemy ORM"| "models.novel"
    "Service Layer" -->|"LLM API"| "LLMService"
    "Service Layer" -->|"Vector DB"| "VectorStoreService"
    "Service Layer" -->|"Prompt Management"| "PromptService"
    "Service Layer" -->|"Chapter Ingestion"| "ChapterIngestionService"
    "Service Layer" -->|"Returns"| "schemas.novel"
```
Sources:  
- [backend/app/api/routers/writer.py:1-614]()
- [backend/app/schemas/novel.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/vector_store_service.py]()
- [backend/app/services/chapter_ingest_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/models/novel.py]()

---

## Endpoints and Operations

### 1. Generate Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/generate`

**Purpose:**  
Generates one or more draft versions of a chapter using the LLM, optionally with RAG context from the vector store.

**Key Steps:**
- Validates user ownership of the project.
- Retrieves the chapter outline and previous chapter summaries.
- Assembles a prompt with blueprint, context, and outline.
- Calls the LLM to generate multiple versions (configurable).
- Stores generated versions in the database.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:52-254]()

**Request Schema:**  
- `GenerateChapterRequest` (see `schemas/novel.py`)

**Response Schema:**  
- `NovelProjectSchema` (updated project state)

---

### 2. Select Chapter Version

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/select`

**Purpose:**  
Marks one of the generated chapter versions as the selected version for the chapter.

**Key Steps:**
- Validates user and chapter existence.
- Updates the selected version in the database.
- Generates a summary for the selected version using the LLM.
- Ingests the selected version into the vector store for future RAG.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:277-341]()

**Request Schema:**  
- `SelectVersionRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 3. Evaluate Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/evaluate`

**Purpose:**  
Uses the LLM to evaluate all generated versions of a chapter, providing feedback or scoring.

**Key Steps:**
- Validates user and chapter existence.
- Assembles evaluation prompt with blueprint and chapter versions.
- Calls the LLM for evaluation.
- Stores evaluation results.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:343-396]()

**Request Schema:**  
- `EvaluateChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 4. Generate Chapter Outline

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/outline`

**Purpose:**  
Generates outlines for a range of chapters using the LLM.

**Key Steps:**
- Validates user and project.
- Assembles prompt with blueprint and outline parameters.
- Calls the LLM to generate outlines.
- Updates or creates `ChapterOutline` records in the database.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:398-473]()

**Request Schema:**  
- `GenerateOutlineRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 5. Update Chapter Outline

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/update-outline`

**Purpose:**  
Updates the title and summary of a specific chapter outline.

**Key Steps:**
- Validates user and project.
- Updates or creates the `ChapterOutline` record.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:475-513]()

**Request Schema:**  
- `UpdateChapterOutlineRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 6. Delete Chapters

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/delete`

**Purpose:**  
Deletes one or more chapters from a project and removes their content from the vector store.

**Key Steps:**
- Validates user and chapter numbers.
- Deletes chapters from the database.
- Removes chapter content from the vector store if enabled.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:515-557]()

**Request Schema:**  
- `DeleteChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

### 7. Edit Chapter

**Endpoint:**  
`POST /api/writer/novels/{project_id}/chapters/edit`

**Purpose:**  
Edits the content of a selected chapter version and updates its summary and vector store entry.

**Key Steps:**
- Validates user and chapter existence.
- Updates the selected version's content.
- Regenerates summary using the LLM.
- Updates the vector store with the new content.

**Relevant Code:**  
- [backend/app/api/routers/writer.py:559-614]()

**Request Schema:**  
- `EditChapterRequest`

**Response Schema:**  
- `NovelProjectSchema`

---

## Diagram: Mapping Writer API Endpoints to Code Entities

```mermaid
graph TD
    "POST:/api/writer/novels/{project_id}/chapters/generate" -->|"generate_chapter"| "writer.py:generate_chapter"
    "POST:/api/writer/novels/{project_id}/chapters/select" -->|"select_chapter_version"| "writer.py:select_chapter_version"
    "POST:/api/writer/novels/{project_id}/chapters/evaluate" -->|"evaluate_chapter"| "writer.py:evaluate_chapter"
    "POST:/api/writer/novels/{project_id}/chapters/outline" -->|"generate_chapter_outline"| "writer.py:generate_chapter_outline"
    "POST:/api/writer/novels/{project_id}/chapters/update-outline" -->|"update_chapter_outline"| "writer.py:update_chapter_outline"
    "POST:/api/writer/novels/{project_id}/chapters/delete" -->|"delete_chapters"| "writer.py:delete_chapters"
    "POST:/api/writer/novels/{project_id}/chapters/edit" -->|"edit_chapter"| "writer.py:edit_chapter"
    "writer.py:generate_chapter" -->|"NovelService, LLMService, PromptService, VectorStoreService"| "Service Layer"
    "writer.py:select_chapter_version" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
    "writer.py:evaluate_chapter" -->|"NovelService, LLMService, PromptService"| "Service Layer"
    "writer.py:generate_chapter_outline" -->|"NovelService, LLMService, PromptService"| "Service Layer"
    "writer.py:update_chapter_outline" -->|"NovelService"| "Service Layer"
    "writer.py:delete_chapters" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
    "writer.py:edit_chapter" -->|"NovelService, LLMService, VectorStoreService, ChapterIngestionService"| "Service Layer"
```
Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Table: Writer API Endpoints Overview

| Endpoint Path                                             | Method | Handler Function             | Description                        | Request Schema              | Response Schema         |
|-----------------------------------------------------------|--------|------------------------------|-------------------------------------|-----------------------------|------------------------|
| /api/writer/novels/{project_id}/chapters/generate         | POST   | generate_chapter             | Generate chapter drafts             | GenerateChapterRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/select           | POST   | select_chapter_version        | Select a chapter version            | SelectVersionRequest        | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/evaluate         | POST   | evaluate_chapter              | Evaluate chapter versions           | EvaluateChapterRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/outline          | POST   | generate_chapter_outline      | Generate chapter outlines           | GenerateOutlineRequest      | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/update-outline   | POST   | update_chapter_outline        | Update a chapter outline            | UpdateChapterOutlineRequest | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/delete           | POST   | delete_chapters               | Delete chapters                     | DeleteChapterRequest        | NovelProjectSchema      |
| /api/writer/novels/{project_id}/chapters/edit             | POST   | edit_chapter                  | Edit chapter content                | EditChapterRequest          | NovelProjectSchema      |

Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Diagram: Writer API Service Interactions

```mermaid
sequenceDiagram
    participant "User"
    participant "APIRouter:/api/writer"
    participant "NovelService"
    participant "LLMService"
    participant "PromptService"
    participant "VectorStoreService"
    participant "ChapterIngestionService"
    participant "AsyncSession"
    participant "models.novel"

    "User"->>"APIRouter:/api/writer": "POST /novels/{project_id}/chapters/generate"
    "APIRouter:/api/writer"->>"NovelService": "ensure_project_owner, get_outline, etc."
    "APIRouter:/api/writer"->>"PromptService": "get_prompt"
    "APIRouter:/api/writer"->>"LLMService": "get_llm_response"
    "APIRouter:/api/writer"->>"VectorStoreService": "retrieve_for_generation (optional)"
    "APIRouter:/api/writer"->>"NovelService": "replace_chapter_versions"
    "APIRouter:/api/writer"->>"AsyncSession": "commit"
    "NovelService"->>"models.novel": "ORM operations"
    "VectorStoreService"->>"ChapterIngestionService": "ingest_chapter (on select/edit)"
```
Sources:  
- [backend/app/api/routers/writer.py:52-614]()

---

## Configuration and Versioning

- The number of chapter versions generated is configurable via the `writer.chapter_versions` system config key or the `WRITER_CHAPTER_VERSION_COUNT` environment variable.  
  See: [backend/app/api/routers/writer.py:256-275]()

---

## Error Handling

- All endpoints validate user ownership and input data.
- HTTP 404 is returned for missing chapters or outlines.
- HTTP 500 is returned for LLM or prompt failures.
- Vector store operations are optional and gracefully degrade if not enabled or if initialization fails.

---

## Related Systems

- **Novel Management API** ([#4.3.2](#4.3.2)): For project, blueprint, and concept-level operations.
- **LLM Service** ([#4.3.5](#4.3.5)): For LLM configuration and management.
- **Database Layer** ([#4.2](#4.2)): For ORM models and session management.

---

## Summary

The Writer API provides a comprehensive set of endpoints for AI-assisted chapter writing, version management, evaluation, and outline operations. It is tightly integrated with the LLM service, vector store, and database, and is designed for extensibility and robust error handling.

---

Sources:  
- [backend/app/api/routers/writer.py:1-614]()
- [backend/app/schemas/novel.py]()
- [backend/app/services/llm_service.py]()
- [backend/app/services/vector_store_service.py]()
- [backend/app/services/chapter_ingest_service.py]()
- [backend/app/services/prompt_service.py]()
- [backend/app/models/novel.py]()

---


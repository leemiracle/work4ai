<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 7 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/check-update/route.js](app/api/check-update/route.js)
- [app/api/llm/fetch-models/route.js](app/api/llm/fetch-models/route.js)
- [app/api/llm/model/route.js](app/api/llm/model/route.js)
- [app/api/llm/providers/route.js](app/api/llm/providers/route.js)
- [app/api/projects/route.js](app/api/projects/route.js)
- [constant/index.js](constant/index.js)
- [lib/api/chunk.js](lib/api/chunk.js)
- [lib/api/file.js](lib/api/file.js)
- [lib/api/index.js](lib/api/index.js)
- [lib/api/task.js](lib/api/task.js)
- [lib/file/file-process/check-file.js](lib/file/file-process/check-file.js)
- [lib/file/file-process/epub/index.js](lib/file/file-process/epub/index.js)
- [lib/file/file-process/get-content.js](lib/file/file-process/get-content.js)
- [lib/file/file-process/index.js](lib/file/file-process/index.js)
- [lib/file/file-process/utils.js](lib/file/file-process/utils.js)
- [lib/util/request.js](lib/util/request.js)

</details>



This document provides complete reference documentation for all backend API endpoints in Easy Dataset. The API is implemented using Next.js API Routes and follows RESTful conventions. All endpoints operate on project-scoped resources, with the project ID as a path parameter.

For information about the underlying database operations and data models, see [Database Schema](#3.2). For details on how the frontend consumes these APIs, see [Backend API Architecture](#3.4).

---

## API Architecture Overview

Easy Dataset's API is organized around projects and their resources. All API routes follow the pattern `/api/projects/[projectId]/{resource}` and use standard HTTP methods for CRUD operations.

### API Route Structure

```mermaid
graph TB
    subgraph "API Layer"
        BaseRoute["/api/projects/[projectId]"]
        
        SplitRoute["/files<br/>POST, GET, DELETE"]
        ChunksRoute["/chunks/[chunkId]"]
        QuestionsRoute["/chunks/[chunkId]/questions<br/>POST, GET"]
        GenQRoute["/generate-questions<br/>POST"]
        
        DatasetsRoute["/datasets<br/>GET, POST, PATCH, DELETE"]
        OptimizeRoute["/datasets/optimize<br/>POST"]
        TagsRoute["/datasets/tags<br/>GET"]
        EvaluateRoute["/datasets/evaluate<br/>POST"]
        MetadataRoute["/datasets/[datasetId]/metadata<br/>PATCH"]
        
        ExportRoute["/export<br/>POST"]
        ExportStreamRoute["/export-stream<br/>POST"]
        
        NavigateRoute["/datasets/navigate<br/>GET"]
    end
    
    subgraph "Service Layer"
        TextSplitter["lib/file/file-process"]
        QuestionService["services/questions.js"]
        DatasetService["services/datasets.js"]
        ExportService["services/export.js"]
    end
    
    subgraph "Data Layer"
        ChunksDB["lib/api/chunk.js"]
        QuestionsDB["lib/api/task.js"]
        DatasetsDB["db/datasets.js"]
        ProjectsDB["lib/db/projects.js"]
    end
    
    BaseRoute --> SplitRoute
    BaseRoute --> ChunksRoute
    ChunksRoute --> QuestionsRoute
    BaseRoute --> GenQRoute
    BaseRoute --> DatasetsRoute
    DatasetsRoute --> OptimizeRoute
    DatasetsRoute --> TagsRoute
    DatasetsRoute --> EvaluateRoute
    DatasetsRoute --> MetadataRoute
    BaseRoute --> ExportRoute
    BaseRoute --> ExportStreamRoute
    BaseRoute --> NavigateRoute
    
    SplitRoute --> TextSplitter
    QuestionsRoute --> QuestionService
    GenQRoute --> QuestionService
    DatasetsRoute --> DatasetService
    OptimizeRoute --> DatasetService
    EvaluateRoute --> DatasetService
    ExportRoute --> ExportService
    ExportStreamRoute --> ExportService
    
    TextSplitter --> ChunksDB
    QuestionService --> QuestionsDB
    DatasetService --> DatasetsDB
    ExportService --> DatasetsDB
    
    style BaseRoute fill:#f9f9f9
    style SplitRoute fill:#e8f5e9
    style DatasetsRoute fill:#fff3e0
    style ExportRoute fill:#e1f5ff
```

**Sources:** [app/api/projects/route.js:4-42](), [lib/api/file.js:13-67](), [lib/api/index.js:1-4]()

---

## Common Patterns

### Request Format

All POST and PATCH requests accept JSON payloads with `Content-Type: application/json`. For file uploads, `application/octet-stream` is used with metadata passed in headers like `x-file-name` [lib/api/file.js:13-23]().

### Response Format

Successful responses return JSON with status 200 (or 201 for creations). The structure varies by endpoint but typically includes:
- `data` or resource-specific fields for successful operations.
- `success: true` with confirmation message for mutations.

### Error Handling

Error responses use appropriate HTTP status codes with a JSON body. The `request` utility in `lib/util/request.js` standardizes error extraction from responses [lib/util/request.js:59-70]().

| Status Code | Meaning | Example Response |
|------------|---------|------------------|
| 400 | Bad Request | `{ "error": "Project name is required" }` |
| 401 | Unauthorized | `{ "error": "Invalid API key" }` |
| 404 | Not Found | `{ "error": "LLM provider not found" }` |
| 500 | Server Error | `{ "error": "Database query failed" }` |

**Sources:** [app/api/projects/route.js:7-13](), [app/api/llm/fetch-models/route.js:63-74](), [app/api/llm/model/route.js:13-15](), [lib/util/request.js:59-70]()

---

## Request/Response Flow

The following diagram illustrates the flow for creating a project and fetching available LLM models for configuration.

```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Route as "app/api/projects/route.js"
    participant LLMRoute as "app/api/llm/fetch-models/route.js"
    participant DB as "lib/db/projects.js"
    participant ModelDB as "lib/db/model-config.js"
    
    Client->>Route: POST /api/projects
    Route->>DB: isExistByName(name)
    DB-->>Route: boolean
    Route->>DB: createProject(data)
    DB-->>Route: newProject
    alt reuseConfigFrom provided
        Route->>ModelDB: getModelConfigByProjectId(oldId)
        ModelDB-->>Route: configs
        Route->>ModelDB: createInitModelConfig(newConfigs)
    end
    Route-->>Client: 201 Created

    Client->>LLMRoute: POST /api/llm/fetch-models
    LLMRoute->>LLMRoute: Determine URL (OpenAI vs Ollama)
    LLMRoute->>Client: formattedModels[]
```

**Sources:** [app/api/projects/route.js:4-32](), [app/api/llm/fetch-models/route.js:5-75]()

---

## Project Management APIs

For details, see [Project Management APIs](#7.5).

### GET /api/projects

Retrieve the list of all projects stored in the system [app/api/projects/route.js:34-42]().

### POST /api/projects

Create a new project. Supports copying model configurations from an existing project via `reuseConfigFrom` [app/api/projects/route.js:4-32]().

**Sources:** [app/api/projects/route.js:1-42]()

---

## LLM Configuration APIs

Endpoints for managing LLM providers and fetching available models.

### GET /api/llm/providers

Retrieve the list of supported LLM providers, sorted by priority [app/api/llm/providers/route.js:6-15]().

### POST /api/llm/fetch-models

Fetch the list of models directly from a provider's endpoint. It handles both OpenAI-compatible `/models` endpoints and Ollama's `/api/tags` endpoint [app/api/llm/fetch-models/route.js:5-75]().

### GET /api/llm/model?providerId=[id]

Retrieve models stored in the local database for a specific provider [app/api/llm/model/route.js:5-21]().

**Sources:** [app/api/llm/providers/route.js:6-15](), [app/api/llm/fetch-models/route.js:5-75](), [app/api/llm/model/route.js:5-21]()

---

## File & Processing APIs

For details, see [File & Text Processing APIs](#7.1).

### POST /api/projects/[projectId]/files

Uploads a file. The backend processes various formats including `.docx`, `.epub`, `.pdf`, `.md`, and `.txt` [lib/api/file.js:13-23](), [lib/file/file-process/get-content.js:9-49]().

### DELETE /api/projects/[projectId]/files

Deletes a file and optionally updates the domain tree [lib/api/file.js:33-47]().

**Sources:** [lib/api/file.js:1-67](), [lib/file/file-process/get-content.js:1-49]()

---

## System APIs

### GET /api/check-update

Checks for application updates by comparing the local `package.json` version with the latest release on GitHub (`ConardLi/easy-dataset`) [app/api/check-update/route.js:37-70]().

**Sources:** [app/api/check-update/route.js:1-87]()

---

## Detailed API Documentation

The following child pages provide exhaustive documentation for specific domains:

- **[File & Text Processing APIs](#7.1)**: Endpoints for file upload, text splitting, and chunk retrieval.
- **[Question APIs](#7.2)**: Endpoints for generating questions from chunks using LLMs.
- **[Dataset APIs](#7.3)**: Endpoints for answer generation, optimization, and dataset CRUD.
- **[Export APIs](#7.4)**: Endpoints for exporting to Alpaca, ShareGPT, and HuggingFace.
- **[Project Management APIs](#7.5)**: Comprehensive project and configuration management.
- **[Evaluation & Monitoring APIs](#7.6)**: Endpoints for scoring datasets and tracking LLM usage.

---

## Authentication and Authorization

**Note:** The current implementation does not include authentication middleware for the API routes. All API endpoints are accessible without credentials. Project access control should be implemented at the deployment level (e.g., through reverse proxy, VPN, or containerization).

**Sources:** [app/api/projects/route.js:4-42](), [lib/util/request.js:59-70]() (Absence of auth headers in standard request logic).

---


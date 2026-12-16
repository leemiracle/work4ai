<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/__init__.py
- controllers/chapter.py
- models/config.py
- models/novel.py
- models/video.py
- schemas/chapter.py
- schemas/config.py
- services/schema_compat.py
- services/video/__init__.py
- test/test_api/test_config_api.py
- test/test_services/test_ai_task_executor.py
- test/test_services/test_schema_compat.py
- web/components/Pagination.tsx

</details>



The NovelVids backend is built with Python and FastAPI, following a layered architecture to ensure modularity, maintainability, and scalability. This structure separates concerns, making it easier to develop, test, and understand different parts of the system.

The core layers of the backend include:

*   **API Routers**: Handle incoming HTTP requests, define API endpoints, and perform initial request validation.
*   **Controllers**: Implement the business logic, orchestrating interactions between services and models.
*   **Services**: Encapsulate specific business functionalities, often interacting with external systems or performing complex operations.
*   **Models**: Define the data structures and relationships, primarily using Tortoise ORM for database interaction.
*   **Schemas**: Utilize Pydantic for data validation and serialization/deserialization of request and response bodies.
*   **Utilities and Exceptions**: Provide common helper functions, enumerations, and custom exception handling.

This page provides a high-level overview of these components and their interactions. For detailed information on each layer, please refer to the linked child pages.

## Layered Architecture Overview

The backend follows a typical layered design, where requests flow from the API layer down to the data layer and responses flow back up.

```mermaid
graph TD
    A[Client Request] --> B(API Routers);
    B --> C(Controllers);
    C --> D(Services);
    D --> E(Models / ORM);
    E --> F[Database];
    F --> E;
    E --> D;
    D --> C;
    C --> B;
    B --> G[Client Response];

    subgraph Backend
        B; C; D; E;
    end
```
Sources: []

## API Layer & CRUD Conventions

The API layer is responsible for defining the HTTP endpoints and routing incoming requests to the appropriate controllers. FastAPI's `APIRouter` is used to organize endpoints by domain. For instance, `api/novel.py` handles novel-related requests, and `api/chapter.py` handles chapter-related requests. All routers are included in `api/__init__.py` under the `/api` prefix [api/__init__.py:20-32]().

The system adheres to CRUD (Create, Read, Update, Delete) conventions, often leveraging a `CRUDBase` utility for common database operations. This ensures consistency across the API. Pagination, response formatting, and exception handling are also standardized at this layer.

For details, see [API Layer & CRUD Conventions](#2.2).

```mermaid
graph TD
    subgraph "API Routers (api/)"
        novel_router["api/novel.py"]
        chapter_router["api/chapter.py"]
        scene_router["api/scene.py"]
        asset_router["api/asset.py"]
        config_router["api/config.py"]
        ai_task_router["api/ai_task.py"]
        file_router["api/file.py"]
        video_router["api/video.py"]
        media_library_router["api/media_library.py"]
        workbench_router["api/workbench.py"]
        billing_router["api/billing.py"]
        remake_router["api/remake.py"]
        creation_agent_router["api/creation_agent.py"]
    end

    api_router["api_router (api/__init__.py)"]
    api_router --- novel_router
    api_router --- chapter_router
    api_router --- scene_router
    api_router --- asset_router
    api_router --- config_router
    api_router --- ai_task_router
    api_router --- file_router
    api_router --- video_router
    api_router --- media_library_router
    api_router --- workbench_router
    api_router --- billing_router
    api_router --- remake_router
    api_router --- creation_agent_router

    style api_router fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [api/__init__.py:1-32]()

## Data Models & Schemas

The data layer defines how information is structured and stored. Tortoise ORM models, such as `Novel` [models/novel.py:11-99](), `Chapter` [controllers/chapter.py:7](), `Scene`, `Asset`, `AiTask` [models/ai_task.py:1-52](), and `AiModelConfig` [models/config.py:8-90](), represent the core entities in the database. These models include fields, relationships, and metadata.

Pydantic schemas, like `AiModelConfigProperties` [schemas/config.py:12-66]() and `ChapterCreate` [schemas/chapter.py:30-36](), are used for data validation and serialization. They ensure that data entering and leaving the API conforms to expected formats. The `schema_compat` service handles runtime database schema migrations for existing installations, adding new columns to tables like `ai_model_configs` [services/schema_compat.py:8-32]() and `novels` [services/schema_compat.py:114-142]() without requiring a full migration framework.

For details, see [Data Models & Schemas](#2.1).

```mermaid
graph TD
    subgraph "Pydantic Schemas (schemas/)"
        S_AiModelConfigProperties["schemas/config.py::AiModelConfigProperties"]
        S_AiModelConfigCreate["schemas/config.py::AiModelConfigCreate"]
        S_AiModelConfigOut["schemas/config.py::AiModelConfigOut"]
        S_ChapterCreate["schemas/chapter.py::ChapterCreate"]
        S_ChapterUpdate["schemas/chapter.py::ChapterUpdate"]
        S_ChapterPatch["schemas/chapter.py::ChapterPatch"]
    end

    subgraph "Tortoise ORM Models (models/)"
        M_AiModelConfig["models/config.py::AiModelConfig"]
        M_Novel["models/novel.py::Novel"]
        M_Chapter["models/chapter.py::Chapter"]
        M_AiTask["models/ai_task.py::AiTask"]
        M_Video["models/video.py::Video"]
    end

    subgraph "Schema Compatibility (services/schema_compat.py)"
        SC_ensure_creation_agent_schema["ensure_creation_agent_schema()"]
        SC_ensure_ai_model_config_schema["ensure_ai_model_config_schema()"]
        SC_ensure_novel_analysis_schema["ensure_novel_analysis_schema()"]
        SC_ensure_remake_schema["ensure_remake_schema()"]
    end

    S_AiModelConfigCreate -- "Validates/Serializes" --> M_AiModelConfig
    S_AiModelConfigOut -- "Serializes from" --> M_AiModelConfig
    S_ChapterCreate -- "Validates/Serializes" --> M_Chapter

    SC_ensure_ai_model_config_schema -- "Modifies table" --> M_AiModelConfig
    SC_ensure_novel_analysis_schema -- "Modifies table" --> M_Novel
    SC_ensure_remake_schema -- "Modifies tables" --> M_Novel
    SC_ensure_creation_agent_schema -- "Modifies tables" --> M_AiModelConfig

    M_AiModelConfig -- "Used by" --> S_AiModelConfigProperties
    M_Chapter -- "Used by" --> S_ChapterCreate
    M_Novel -- "Has many" --> M_Chapter
    M_Chapter -- "Has many" --> M_Video
    M_AiTask -- "References" --> M_AiModelConfig
```
Sources: [schemas/config.py:12-66](), [schemas/chapter.py:30-36](), [models/config.py:8-90](), [models/novel.py:11-99](), [models/chapter.py:7](), [models/ai_task.py:1-52](), [models/video.py:11-27](), [services/schema_compat.py:8-32](), [services/schema_compat.py:114-142]()

## Novel, Chapter & Scene Management

The `NovelController`, `ChapterController` [controllers/chapter.py:16-131](), and `SceneController` are central to managing the core content structure. These controllers handle operations like creating new projects, splitting novels into chapters, and managing individual scenes. They also ensure data integrity, such as updating `total_chapters` when a chapter is added or removed [controllers/chapter.py:34-38](). Metadata normalization and transactional writes for creation processes are also handled here.

For details, see [Novel, Chapter & Scene Management](#2.3).

## AI Task Executor

The `ai_task_executor` [services/ai_task_executor.py:10-15]() is a critical component for asynchronous AI operations. It manages the scheduling, execution, and status tracking of various AI tasks, such as `extraction` [controllers/chapter.py:70-113](), `storyboard` generation, and `video` generation. It uses a handler registry to dispatch tasks based on their `AiTaskTypeEnum` [utils/enums.py:1-10](), enforces concurrency limits, handles timeouts, and cleans up stale tasks on startup [services/ai_task_executor.py:180-224](). The executor also defines a polling contract for the frontend to retrieve task status updates.

For details, see [AI Task Executor](#2.4).

```mermaid
graph TD
    subgraph "AI Task Executor (services/ai_task_executor.py)"
        A[ai_task_executor.submit()] --> B{Register Handler?};
        B -- Yes --> C[Execute Handler];
        B -- No --> D[Mark Task Failed];
        C --> E[Update Task Status];
        C -- Timeout --> F[Mark Task Failed];
        C -- Exception --> F;
        G[cleanup_stale_tasks()] --> H{Stale Task?};
        H -- Yes --> I[Mark Task Failed];
    end

    subgraph "Controllers"
        ChapterController["controllers/chapter.py::ChapterController"]
    end

    subgraph "Models"
        AiTask["models/ai_task.py::AiTask"]
        AiModelConfig["models/config.py::AiModelConfig"]
    end

    ChapterController -- "Submits extraction task" --> A;
    C -- "Interacts with" --> AiModelConfig;
    E -- "Updates" --> AiTask;
    D -- "Updates" --> AiTask;
    F -- "Updates" --> AiTask;
    I -- "Updates" --> AiTask;
```
Sources: [services/ai_task_executor.py:10-15](), [controllers/chapter.py:70-113](), [utils/enums.py:1-10](), [services/ai_task_executor.py:180-224](), [models/ai_task.py:1-52](), [models/config.py:8-90]()

---

